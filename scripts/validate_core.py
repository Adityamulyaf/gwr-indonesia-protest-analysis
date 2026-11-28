"""Run the frozen regional Gaussian experiment from the repository root."""
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from mgwr.gwr import GWR
from src.protest_analysis.spatial.gaussian import aicc, bisquare, haversine, ordered, weighted


def blocks(ids, longitude, count):
    return np.array_split(ids[np.argsort(longitude[ids],kind="stable")],count)


def design(x, tr, te):
    sd = x[tr].std(axis=0)
    if (sd == 0).any():
        raise ValueError("Constant training feature")
    def transform(ids):
        return np.column_stack([np.ones(len(ids)),(x[ids]-x[tr].mean(axis=0))/sd])
    return transform(tr),transform(te)


def local(x,y,d,tr,te,k):
    train,test = design(x,tr,te)
    fits = []
    for i,row in zip(te,test):
        try:
            fits.append(weighted(train,y[tr],row,bisquare(d[i,tr],k)))
        except ValueError:
            fits.append((np.full(train.shape[1],np.nan),np.nan,np.full(len(tr),np.nan),np.inf))
    return tuple(map(np.asarray,zip(*fits)))


def metrics(y,p):
    ok = np.isfinite(p)
    err = p[ok]-y[ok]
    tss = np.sum((y[ok]-y[ok].mean())**2) if ok.any() else 0
    return dict(n_test=len(y),coverage=int(ok.sum()),mae=np.abs(err).mean() if ok.any() else np.nan,
                rmse=np.sqrt(np.mean(err**2)) if ok.any() else np.nan,
                r2=1-err@err/tss if tss else np.nan,
                rate_mae=np.mean(np.abs(np.expm1(p[ok])-np.expm1(y[ok]))) if ok.any() else np.nan,
                negative_rate=int((p[ok]<0).sum()))


def main():
    cfg = json.loads(Path("research/core_experiment.json").read_text())
    path = Path(cfg["input"])
    if sha256(path.read_bytes()).hexdigest()!=cfg["sha256"]:
        raise ValueError("Input hash mismatch")
    f = ordered(pd.read_csv(path,dtype={"bps_kabkota":str}))
    ids = np.arange(len(f))
    xy = f[cfg["coordinates"]].to_numpy()
    y = np.log1p(100000*f[cfg["count"]]/f[cfg["population"]]).to_numpy()
    x = f[cfg["predictors"]].to_numpy()
    d = np.stack([haversine(p,xy) for p in xy])
    tr_x,_ = design(x,ids,ids)
    grid = cfg["bandwidth_candidates"]
    scores = []
    for k in grid:
        _,pred,s,_ = local(x,y,d,ids,ids,k)
        scores.append(aicc(np.sum((y-pred)**2),len(y),s.trace()))
    best = grid[int(np.nanargmin(scores))]
    coef,pred,s,cond = local(x,y,d,ids,ids,best)
    prod = GWR(xy,y[:,None],tr_x[:,1:],best,fixed=False,spherical=True,n_jobs=1,hat_matrix=True).fit()
    for a,b in [(coef,prod.params),(pred,prod.predy.ravel()),(s,prod.S),(min(scores),prod.aicc)]:
        np.testing.assert_allclose(a,b,rtol=1e-8,atol=1e-9)
    ols = np.linalg.lstsq(tr_x,y,rcond=None)[0]
    neighbour_d = d.copy()
    np.fill_diagonal(neighbour_d,np.inf)
    neighbors = np.argsort(neighbour_d,axis=1,kind="stable")[:,:cfg["moran_knn"]]
    full = []
    for model,p,trace in [("OLS",tr_x@ols,tr_x.shape[1]),("GWR",pred,s.trace())]:
        r = y-p
        z = r-r.mean()
        full.append(dict(model=model,**metrics(y,p),rss=r@r,trace=trace,
                         aicc=aicc(r@r,len(y),trace),moran=z@z[neighbors].mean(axis=1)/(z@z),
                         bandwidth=best if model=="GWR" else None))
    out = Path("data/processed/experiments")/cfg["version"]
    out.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(full).to_csv(out/"in_sample.csv",index=False)
    params = pd.DataFrame(coef,columns=["intercept",*cfg["predictors"]])
    params.insert(0,"bps_kabkota",f.bps_kabkota)
    params["condition_number"] = cond
    params["leverage"] = np.diag(s)
    params["prediction"] = pred
    params["residual"] = y-pred
    params.to_csv(out/"local_coefficients.csv",index=False)
    pd.DataFrame({"term":["intercept",*cfg["predictors"]],"ols":ols}).to_csv(out/"ols.csv",index=False)
    folds = blocks(ids,xy[:,0],cfg["outer_folds"])
    oof = pd.DataFrame({"bps_kabkota":f.bps_kabkota,"observed":y})
    rows = []
    for fold,te in enumerate(folds,1):
        tr = np.setdiff1d(ids,te)
        oof.loc[te,"fold"] = fold
        oof.loc[te,"nearest_train_km"] = d[np.ix_(te,tr)].min(axis=1)
        for model in ("OLS","GWR"):
            start = perf_counter()
            k = None
            if model=="OLS":
                a,b = design(x,tr,te)
                p = b@np.linalg.lstsq(a,y[tr],rcond=None)[0]
            else:
                losses = {}
                inner = blocks(tr,xy[:,0],cfg["inner_folds"])
                for k0 in grid:
                    if k0 > len(tr)-max(map(len,inner)):
                        continue
                    errors = []
                    for validation in inner:
                        training = np.setdiff1d(tr,validation)
                        prediction = local(x,y,d,training,validation,k0)[1]
                        errors.extend(prediction-y[validation])
                    if np.isfinite(errors).all():
                        losses[k0] = np.mean(np.square(errors))
                if not losses:
                    raise ValueError(f"No feasible bandwidth for fold {fold}")
                k = min(losses,key=losses.get)
                p = local(x,y,d,tr,te,k)[1]
            oof.loc[te,model] = p
            rows.append(dict(model=model,fold=fold,n_train=len(tr),bandwidth=k,
                             **metrics(y[te],p),seconds=perf_counter()-start))
    for model in ("OLS","GWR"):
        rows.append(dict(model=model,fold="pooled",**metrics(y,oof[model].to_numpy()),
                         seconds=sum(r["seconds"] for r in rows if r["model"]==model)))
    oof.to_csv(out/"oof.csv",index=False)
    pd.DataFrame(rows).to_csv(out/"cv.csv",index=False)


if __name__ == "__main__":
    main()
