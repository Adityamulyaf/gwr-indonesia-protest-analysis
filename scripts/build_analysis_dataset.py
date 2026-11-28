"""Join Y (spatial allocation v2), population, and X into one kab/kota analysis table.

Inputs (all keyed by 4-digit BPS code, never by name):
- data/processed/spatial_allocation/v2/{Y_MAIN}/regional_counts.csv (Y utama)
- data/processed/spatial_allocation/v2/{Y_SENSITIVITY}/regional_counts.csv (sensitivitas)
- data/processed/population_kabkota.csv
- data/processed/bps_indicators_kabkota.csv
- research/variable_selection/ibukota_provinsi.csv
- data/spatial/big_sep2023/kabkota_analysis.gpkg (geometry, area)

Outputs: data/processed/analysis_kabkota.{gpkg,csv}

Run from the repo root: python -m scripts.build_analysis_dataset
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

from src.protest_analysis.config import Y_MAIN, Y_SENSITIVITY

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data/processed"
CODE = {"bps_kabkota": str}


def main():
    geo = gpd.read_file(ROOT / "data/spatial/big_sep2023/kabkota_analysis.gpkg", layer="kabkota")
    geo = geo[["bps_kabkota", "bps_provinsi", "nama_bps", "geometry"]]
    # Equal-area projection for area; the analysis layer differs from the source by ~0.05 km2 in total.
    geo["luas_km2"] = geo.to_crs(6933).area / 1e6

    y = pd.read_csv(P / f"spatial_allocation/v2/{Y_MAIN}/regional_counts.csv", dtype=CODE)
    y = y[["bps_kabkota"] + [c for c in y.columns if c.startswith("y_")]]
    alt = pd.read_csv(P / f"spatial_allocation/v2/{Y_SENSITIVITY}/regional_counts.csv", dtype=CODE)
    y = y.merge(alt[["bps_kabkota", "y_enhanced"]].rename(columns={"y_enhanced": "y_protests_only"}),
                on="bps_kabkota", validate="one_to_one")
    pop = pd.read_csv(P / "population_kabkota.csv", dtype=CODE)[["bps_kabkota", "penduduk"]]
    bps = pd.read_csv(P / "bps_indicators_kabkota.csv", dtype=CODE).drop(columns=["nama_bps", "bps_provinsi"])
    capitals = pd.read_csv(ROOT / "research/variable_selection/ibukota_provinsi.csv", dtype=CODE)

    data = geo
    for part in (y, pop, bps):
        data = data.merge(part, on="bps_kabkota", how="left", validate="one_to_one")
    data["ibukota_prov"] = data.bps_kabkota.isin(capitals.bps_kabkota).astype(int)
    data["kepadatan"] = data.penduduk / data.luas_km2
    data["log_kepadatan"] = np.log(data.kepadatan)
    data["log_pengeluaran"] = np.log(data.pengeluaran_kapita)
    data["log_penduduk"] = np.log(data.penduduk)
    data["y"] = data.y_enhanced
    data["laju_per_100rb"] = data.y / data.penduduk * 1e5
    data["log_laju"] = np.log1p(data.laju_per_100rb)

    if len(data) != 514 or data.drop(columns="geometry").isna().any().any():
        raise ValueError("Dataset analisis tidak lengkap")
    if data.ibukota_prov.sum() != 38:
        raise ValueError("Jumlah ibu kota provinsi bukan 38")
    data = data.sort_values("bps_kabkota").reset_index(drop=True)
    data.to_file(P / "analysis_kabkota.gpkg", layer="kabkota", driver="GPKG")
    data.drop(columns="geometry").to_csv(P / "analysis_kabkota.csv", index=False)
    print(f"{len(data)} kab/kota, Y total {data.y.sum()}, nol {int((data.y == 0).sum())}")


if __name__ == "__main__":
    main()
