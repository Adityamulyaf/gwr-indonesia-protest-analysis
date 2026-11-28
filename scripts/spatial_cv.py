"""Tahap 9b: spatial block cross-validation of OLS vs GWR on the analysis dataset.

Reuses the nested geographic validation of scripts/predictive_robustness.py (same
designs, outer/inner folds, bandwidth grid and buffer from research/predictive_robustness.json),
but reads data/processed/analysis_kabkota.gpkg so the response, X and representative
points are exactly those of the main OLS/GWR models.

Responses: Y utama (Protests + Violent demonstration) and Protests only (sensitivity).

Outputs: results/tables/10_spatial_cv_metrics.csv (per fold and pooled),
         results/tables/10_spatial_cv_oof.csv (out-of-fold predictions per kab/kota).

Run from the repo root: python -m scripts.spatial_cv
"""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

from scripts.predictive_robustness import comparison, grid, split
from scripts.validate_core import blocks, design, local
from src.protest_analysis.config import X
from src.protest_analysis.spatial.gaussian import haversine

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"
RESPONSES = {"utama": "y", "protests_only": "y_protests_only"}


def main():
    cfg = json.loads((ROOT / "research/predictive_robustness.json").read_text())
    g = gpd.read_file(ROOT / "data/processed/analysis_kabkota.gpkg", layer="kabkota")
    g = g.sort_values("bps_kabkota").reset_index(drop=True)
    # Same representative points as model_gwr (EPSG:6933 interior point, back to lon/lat).
    xy = np.array([p.coords[0] for p in g.to_crs(6933).representative_point().to_crs(4326)])
    d = np.stack([haversine(point, xy) for point in xy])
    x = g[X].to_numpy()
    ids = np.arange(len(g))

    records, summaries = [], []
    for spec, column in RESPONSES.items():
        y = np.log1p(100000 * g[column] / g.penduduk).to_numpy()
        for name, (axis, buffer) in cfg["designs"].items():
            parts = []
            for fold, test in enumerate(blocks(ids, xy[:, axis], cfg["outer"]), 1):
                train = split(ids, test, d, buffer)
                inner = [(split(train, val, d, buffer), val) for val in blocks(train, xy[:, axis], cfg["inner"])]
                limit = min(len(t) for t, _ in inner)
                losses = {}
                for k in grid(limit, cfg):
                    errors = np.concatenate([local(x, y, d, t, v, k)[1] - y[v] for t, v in inner])
                    if np.isfinite(errors).all():
                        losses[k] = np.mean(errors ** 2)
                if not losses:
                    raise ValueError(f"Tidak ada bandwidth layak: {spec}/{name}/{fold}")
                k = min(losses, key=losses.get)
                a, b = design(x, train, test)
                beta, _, rank, _ = np.linalg.lstsq(a, y[train], rcond=None)
                if rank != a.shape[1]:
                    raise ValueError("Desain OLS singular")
                nearest = d[np.ix_(test, train)].min(axis=1)
                part = pd.DataFrame(dict(spec=spec, design=name, fold=fold, bps_kabkota=g.bps_kabkota.iloc[test],
                                         observed=y[test], OLS=b @ beta, GWR=local(x, y, d, train, test, k)[1],
                                         nearest_train_km=nearest))
                parts.append(part)
                summaries.append(dict(spec=spec, design=name, fold=fold, n_train=len(train), n_test=len(test),
                                      k=k, inner_limit=limit, median_km=np.median(nearest),
                                      max_km=nearest.max(), **comparison(part)))
            combined = pd.concat(parts)
            if len(combined) != len(g) or not combined.bps_kabkota.is_unique:
                raise ValueError("Cakupan out-of-fold tidak lengkap")
            records.append(combined)
            summaries.append(dict(spec=spec, design=name, fold="pooled", **comparison(combined)))
            print(spec, name, flush=True)

    metrics = pd.DataFrame(summaries)
    metrics.round(4).to_csv(TABLES / "10_spatial_cv_metrics.csv", index=False)
    pd.concat(records).round(6).to_csv(TABLES / "10_spatial_cv_oof.csv", index=False)
    pooled = metrics[metrics.fold == "pooled"]
    print(pooled[["spec", "design", "OLS_rmse", "GWR_rmse", "pct_rmse", "OLS_mae", "GWR_mae", "pct_mae",
                  "OLS_r2", "GWR_r2"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
