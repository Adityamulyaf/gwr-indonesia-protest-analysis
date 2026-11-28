"""Nested geographic validation with prespecified grids, partitions and buffer."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.validate_core import blocks, design, haversine, local, metrics, ordered


def split(trainable, test, distances, buffer):
    train = np.setdiff1d(trainable, test)
    return train[distances[np.ix_(train, test)].min(axis=1) >= buffer]


def grid(limit, cfg):
    candidates = set(range(cfg["grid_min"], limit+1, cfg["grid_step"]))
    candidates.update(limit-delta for delta in cfg["upper_refinement"])
    return sorted(k for k in candidates if cfg["grid_min"] <= k <= limit)


def comparison(frame):
    row = {}
    for model in ["OLS","GWR"]:
        row.update({model+"_"+key:value for key,value in metrics(
            frame.observed.to_numpy(),frame[model].to_numpy()).items()})
    for key in ["mae","rmse"]:
        delta = row["GWR_"+key]-row["OLS_"+key]
        row["delta_"+key] = delta
        row["pct_"+key] = 100*delta/row["OLS_"+key]
    return row


def run():
    config = Path("research/predictive_robustness.json")
    cfg = json.loads(config.read_bytes())
    base = json.loads(Path(cfg["input_config"]).read_bytes())
    path = Path(base["input"])
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    if digest(path) != base["sha256"]:
        raise ValueError("Input hash mismatch")
    f = ordered(pd.read_csv(path,dtype={"bps_kabkota":str}))
    f["log_density_bps"] = np.log(f.population_bps_jun2024/f.area_km2)
    ids = np.arange(len(f))
    out = Path("data/processed/experiments")/cfg["version"]
    if out.exists():
        raise FileExistsError(out)
    records, summaries, tuning = [], [], []
    for spec,(pop,lon,lat,features) in cfg["specs"].items():
        xy = f[[lon,lat]].to_numpy()
        d = np.stack([haversine(point,xy) for point in xy])
        y = np.log1p(100000*f[base["count"]]/f[pop]).to_numpy()
        x = f[features].to_numpy()
        for name,(axis,buffer) in cfg["designs"].items():
            parts = []
            for fold,test in enumerate(blocks(ids,xy[:,axis],cfg["outer"]),1):
                train = split(ids,test,d,buffer)
                inner = [(split(train,val,d,buffer),val) for val in blocks(train,xy[:,axis],cfg["inner"])]
                limit = min(len(t) for t,v in inner)
                losses = {}
                for k in grid(limit,cfg):
                    errors = np.concatenate([local(x,y,d,t,v,k)[1]-y[v] for t,v in inner])
                    if np.isfinite(errors).all():
                        losses[k] = np.mean(errors**2)
                    tuning.append(dict(spec=spec,design=name,fold=fold,k=k,inner_limit=limit,
                                       valid=int(np.isfinite(errors).sum()),mse=losses.get(k)))
                if not losses:
                    raise ValueError(f"No feasible bandwidth: {spec}/{name}/{fold}")
                k = min(losses,key=losses.get)
                a,b = design(x,train,test)
                beta,_,rank,_ = np.linalg.lstsq(a,y[train],rcond=None)
                if rank != a.shape[1]:
                    raise ValueError("Singular OLS design")
                nearest = d[np.ix_(test,train)].min(axis=1)
                part = pd.DataFrame(dict(spec=spec,design=name,fold=fold,
                    code=f.bps_kabkota.iloc[test],observed=y[test],OLS=b@beta,
                    GWR=local(x,y,d,train,test,k)[1],nearest_train_km=nearest))
                parts.append(part)
                summaries.append(dict(spec=spec,design=name,fold=fold,n_train=len(train),k=k,
                    inner_limit=limit,min_km=nearest.min(),median_km=np.median(nearest),
                    max_km=nearest.max(),**comparison(part)))
            combined = pd.concat(parts)
            if len(combined)!=514 or not combined.code.is_unique:
                raise ValueError("OOF coverage mismatch")
            records.append(combined)
            summaries.append(dict(spec=spec,design=name,fold="pooled",**comparison(combined)))
            print(spec,name,flush=True)
    out.mkdir(parents=True)
    pd.concat(records).to_csv(out/"oof.csv",index=False)
    pd.DataFrame(summaries).to_csv(out/"metrics.csv",index=False)
    pd.DataFrame(tuning).to_csv(out/"inner_scores.csv",index=False)
    (out/"manifest.json").write_text(json.dumps({str(p):digest(p) for p in [
        path,config,Path(cfg["input_config"]),Path(__file__),Path("scripts/validate_core.py"),
        Path("src/protest_analysis/spatial/gaussian.py"),*sorted(out.glob("*.csv"))]},indent=2))


if __name__ == "__main__":
    run()
