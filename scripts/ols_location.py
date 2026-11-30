"""Tahap 11b: OLS dengan variabel lokasi sebagai pembanding tambahan GWR (dalam sampel).

Output: results/tables/11_ols_location.csv

Run from the repo root: python -m scripts.ols_location
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

from scripts.model_gwr import aicc
from scripts.robustness import moran
from src.protest_analysis.config import X
from src.protest_analysis.spatial.weights import knn_weights

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"


def main():
    g = gpd.read_file(ROOT / "data/processed/analysis_kabkota.gpkg", layer="kabkota")
    points = g.to_crs(6933).representative_point().to_crs(4326)
    y, w, n = g.log_laju.values, knn_weights(g), len(g)
    base = np.column_stack([np.ones(n), ((g[X] - g[X].mean()) / g[X].std(ddof=0)).values])
    lonlat = np.column_stack([points.x, points.y])
    lonlat = (lonlat - lonlat.mean(0)) / lonlat.std(0)
    province = g.bps_provinsi.astype(int)
    island = (province // 10).replace({2: 1})  # 1-2 Sumatra, 3 Jawa, 5 Bali-NT, 6-9 lainnya
    dummies = lambda s: pd.get_dummies(s, drop_first=True).values.astype(float)
    extras = {"OLS": None, "OLS + bujur dan lintang": lonlat, "OLS + pulau": dummies(island),
              "OLS + provinsi": dummies(province)}
    tss, rows = ((y - y.mean()) ** 2).sum(), []
    for name, extra in extras.items():
        design = base if extra is None else np.column_stack([base, extra])
        beta, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
        if rank != design.shape[1]:
            raise ValueError(f"Desain singular: {name}")
        resid = y - design @ beta
        rss = (resid ** 2).sum()
        i, p = moran(resid, w)
        rows.append({"model": name, "parameter": rank, "R2": 1 - rss / tss, "AICc": aicc(rss, n, rank),
                     "moran_I_resid": i, "p_moran_resid": p})
    gwr = pd.read_csv(TABLES / "08_model_comparison.csv").set_index("model").loc["GWR"]
    rows.append({"model": "GWR", "parameter": gwr.tr_S, "R2": gwr.R2, "AICc": gwr.AICc,
                 "moran_I_resid": gwr.moran_I_resid, "p_moran_resid": gwr.p_moran_resid})
    out = pd.DataFrame(rows).round(4)
    out.to_csv(TABLES / "11_ols_location.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
