"""Tahap 6: descriptive statistics, VIF, spatial weights choice, Moran's I, LISA, maps.

Run from the repo root: python -m scripts.eda_spatial
"""
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from esda.moran import Moran, Moran_Local
from libpysal.weights import Queen, fuzzy_contiguity
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
from statsmodels.stats.outliers_influence import variance_inflation_factor

from src.protest_analysis.config import LABELS, SEED, X
from src.protest_analysis.spatial.weights import knn_weights

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"
FIGURES = ROOT / "results/figures"
# Reference palette (dataviz skill): sequential blue ramp 100 -> 700; LISA set validated.
SEQ = LinearSegmentedColormap.from_list("seq_blue", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
LISA = {"Tinggi-Tinggi": "#ec4647", "Rendah-Rendah": "#257de0", "Tinggi-Rendah": "#f47230",
        "Rendah-Tinggi": "#6aabf1", "Tidak signifikan": "#efefef"}
INK, INK2 = "#191919", "#666666"


def style(ax, title):
    ax.set_axis_off()
    ax.set_title(title, loc="left", fontsize=10, color=INK)


def choropleth(ax, frame, column, title):
    frame.plot(column=column, cmap=SEQ, linewidth=0.1, edgecolor="#ffffff", ax=ax, legend=True,
               legend_kwds={"shrink": 0.6, "orientation": "horizontal", "pad": 0.02})
    style(ax, title)


def main():
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    g = gpd.read_file(ROOT / "data/processed/analysis_kabkota.gpkg", layer="kabkota")
    y = g.log_laju.values

    # Descriptive statistics, correlation, VIF
    g[["y", "laju_per_100rb", "log_laju"] + X].describe().T.round(3).to_csv(TABLES / "06_descriptive.csv")
    g[["log_laju"] + X].corr().round(3).to_csv(TABLES / "06_correlation.csv")
    design = sm.add_constant(g[X])
    pd.Series({c: variance_inflation_factor(design.values, i) for i, c in enumerate(design.columns)
               if c != "const"}, name="VIF").round(3).to_csv(TABLES / "06_vif.csv")

    # Spatial weights comparison (Moran's I on log_laju)
    rows = []
    source = gpd.read_file(ROOT / "data/spatial/big_sep2023/kabkota_bps.gpkg", layer="kabkota")
    queen = Queen.from_dataframe(source, use_index=False)
    fuzzy = fuzzy_contiguity(source.to_crs(6933), buffering=True, buffer=50)
    rows.append(("Queen", len(queen.islands), queen.n_components, None, None))
    rows.append(("Queen fuzzy 50 m", len(fuzzy.islands), fuzzy.n_components, None, None))
    np.random.seed(SEED)
    for k in (4, 6, 8, 10):
        w = knn_weights(g, k=k)
        m = Moran(y, w, permutations=999)
        rows.append((f"KNN k={k}", len(w.islands), w.n_components, m.I, m.p_sim))
    pd.DataFrame(rows, columns=["bobot", "tanpa_tetangga", "komponen", "moran_I_log_laju", "p_sim"]) \
        .round(4).to_csv(TABLES / "06_weights_moran.csv", index=False)

    # Global Moran's I for Y and X with the chosen weights
    np.random.seed(SEED)
    w = knn_weights(g)
    rows = []
    for column in ["log_laju"] + X:
        m = Moran(g[column].values, w, permutations=999)
        rows.append((column, m.I, m.EI, m.z_sim, m.p_sim))
    pd.DataFrame(rows, columns=["variabel", "I", "E[I]", "z_sim", "p_sim"]).round(4) \
        .to_csv(TABLES / "06_moran_global.csv", index=False)

    # LISA
    np.random.seed(SEED)
    local = Moran_Local(y, w, permutations=999, seed=SEED)
    quadrant = pd.Series(local.q).map({1: "Tinggi-Tinggi", 2: "Rendah-Tinggi", 3: "Rendah-Rendah", 4: "Tinggi-Rendah"})
    g["lisa"] = np.where(local.p_sim < 0.05, quadrant, "Tidak signifikan")
    g["lisa_I"], g["lisa_p"] = local.Is, local.p_sim
    g[["bps_kabkota", "nama_bps", "bps_provinsi", "y", "laju_per_100rb", "lisa", "lisa_I", "lisa_p"]] \
        .sort_values(["lisa", "lisa_p"]).to_csv(TABLES / "06_lisa.csv", index=False)

    # Maps
    fig, ax = plt.subplots(figsize=(12, 5.2))
    choropleth(ax, g, "log_laju", "Laju protes per kab/kota, Okt 2024–Nov 2025 — log(laju per 100 ribu penduduk + 1)")
    fig.savefig(FIGURES / "06_map_y.png", dpi=200, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)

    rows_n = -(-len(X) // 2)
    fig, axes = plt.subplots(rows_n, 2, figsize=(13, 3.4 * rows_n))
    for ax in axes.flat[len(X):]:
        ax.set_axis_off()
    for ax, column in zip(axes.flat, X):
        if column == "ibukota_prov":
            g.plot(color="#efefef", linewidth=0.1, edgecolor="#ffffff", ax=ax)
            g[g.ibukota_prov == 1].plot(color="#1b64be", linewidth=0.1, edgecolor="#ffffff", ax=ax)
            ax.legend(handles=[Patch(color="#1b64be", label="Ibu kota provinsi (38)")], loc="lower left",
                      frameon=False, fontsize=8, labelcolor=INK2)
            style(ax, LABELS[column])
        else:
            choropleth(ax, g, column, LABELS[column])
    fig.tight_layout()
    fig.savefig(FIGURES / "06_maps_x.png", dpi=200, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(12, 5.2))
    g.plot(color=g.lisa.map(LISA), linewidth=0.15, edgecolor="#bdbdbd", ax=ax)
    counts = g.lisa.value_counts()
    ax.legend(handles=[Patch(facecolor=c, edgecolor="#bdbdbd", label=f"{k} ({counts.get(k, 0)})") for k, c in LISA.items()],
              loc="lower left", frameon=False, fontsize=9, labelcolor=INK2)
    style(ax, "Klaster LISA laju protes (KNN k=8, p < 0,05, 999 permutasi)")
    fig.savefig(FIGURES / "06_lisa.png", dpi=200, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)
    print(pd.read_csv(TABLES / "06_weights_moran.csv").to_string(index=False))
    print(pd.read_csv(TABLES / "06_moran_global.csv").to_string(index=False))
    print(counts.to_string())


if __name__ == "__main__":
    main()
