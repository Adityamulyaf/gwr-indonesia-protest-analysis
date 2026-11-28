"""Tahap 8: GWR (adaptive bisquare, AICc bandwidth) on log(laju + 1).

X is standardized (mean 0, sd 1) so local coefficients are comparable across
variables and with the standardized OLS. Coordinates are lon/lat of representative
points with great-circle distances (spherical=True).

Run from the repo root: python -m scripts.model_gwr [--variability N]
"""
import argparse
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from esda.moran import Moran
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from mgwr.gwr import GWR
from mgwr.sel_bw import Sel_BW

from src.protest_analysis.config import LABELS, SEED, X
from src.protest_analysis.spatial.weights import knn_weights

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"
FIGURES = ROOT / "results/figures"
# Diverging pair from the dataviz reference palette: blue <-> red, gray midpoint.
DIV = LinearSegmentedColormap.from_list("div", ["#1757ac", "#519ced", "#efefef", "#f18a59", "#dc3c3d"])
NS = "#d9d9d9"


def aicc(rss, n, trace):
    """GWR4/mgwr AICc; trace = k for OLS, tr(S) for GWR."""
    sigma = np.sqrt(rss / n)
    return 2 * n * np.log(sigma) + n * np.log(2 * np.pi) + n * (n + trace) / (n - 2 - trace)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--variability", type=int, default=0, help="iterasi uji Monte Carlo (0 = lewati)")
    args = parser.parse_args()
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)

    g = gpd.read_file(ROOT / "data/processed/analysis_kabkota.gpkg", layer="kabkota")
    points = g.to_crs(6933).representative_point().to_crs(4326)
    coords = np.column_stack([points.x, points.y])
    y = g.log_laju.values.reshape(-1, 1)
    Xs = ((g[X] - g[X].mean()) / g[X].std(ddof=0)).values

    selector = Sel_BW(coords, y, Xs, kernel="bisquare", fixed=False, spherical=True)
    bw = selector.search(criterion="AICc")
    res = GWR(coords, y, Xs, bw, kernel="bisquare", fixed=False, spherical=True).fit()

    # Global OLS on the same standardized design, same AICc formula.
    design = np.column_stack([np.ones(len(y)), Xs])
    beta, *_ = np.linalg.lstsq(design, y, rcond=None)
    rss_ols = float(((y - design @ beta) ** 2).sum())
    tss = float(((y - y.mean()) ** 2).sum())
    w = knn_weights(g)
    np.random.seed(SEED)
    moran_ols = Moran((y - design @ beta).ravel(), w, permutations=999)
    np.random.seed(SEED)
    moran_gwr = Moran(res.resid_response.ravel(), w, permutations=999)
    compare = pd.DataFrame([
        {"model": "OLS global", "bandwidth": None, "tr_S": design.shape[1], "R2": 1 - rss_ols / tss,
         "R2_adj": 1 - (rss_ols / (len(y) - design.shape[1])) / (tss / (len(y) - 1)),
         "AICc": aicc(rss_ols, len(y), design.shape[1]), "RSS": rss_ols,
         "moran_I_resid": moran_ols.I, "p_moran_resid": moran_ols.p_sim},
        {"model": "GWR", "bandwidth": bw, "tr_S": res.tr_S, "R2": res.R2, "R2_adj": res.adj_R2,
         "AICc": res.aicc, "RSS": res.resid_ss,
         "moran_I_resid": moran_gwr.I, "p_moran_resid": moran_gwr.p_sim}])
    compare.round(4).to_csv(TABLES / "08_model_comparison.csv", index=False)

    names = ["const"] + X
    params = pd.DataFrame(res.params, columns=names)
    tvals = pd.DataFrame(res.filter_tvals(), columns=names)  # 0 where not significant (corrected alpha)
    local = g[["bps_kabkota", "nama_bps", "bps_provinsi"]].copy()
    for name in names:
        local[f"b_{name}"] = params[name]
        local[f"t_{name}"] = res.tvalues[:, names.index(name)]
        local[f"sig_{name}"] = tvals[name].ne(0)
    local["local_R2"] = res.localR2.ravel()
    local["condition_number"] = res.local_collinearity()[2].ravel()
    local.to_csv(TABLES / "08_gwr_local.csv", index=False)

    summary = []
    for name in names:
        b = params[name]
        sig = local[f"sig_{name}"]
        summary.append({"variabel": name, "min": b.min(), "q1": b.quantile(.25), "median": b.median(),
                        "q3": b.quantile(.75), "max": b.max(), "n_sig": int(sig.sum()),
                        "n_sig_positif": int((sig & (b > 0)).sum()), "n_sig_negatif": int((sig & (b < 0)).sum())})
    pd.DataFrame(summary).round(4).to_csv(TABLES / "08_gwr_summary.csv", index=False)
    meta = {"bandwidth_neighbours": bw, "adj_alpha": res.adj_alpha[1], "critical_t": res.critical_tval(),
            "local_condition_number_max": float(local.condition_number.max()),
            "local_condition_number_gt30": int((local.condition_number > 30).sum())}
    pd.Series(meta).to_csv(TABLES / "08_gwr_meta.csv", header=["nilai"])

    if args.variability:
        np.random.seed(SEED)
        p = res.spatial_variability(selector, args.variability)
        pd.DataFrame({"variabel": names, "p_value": p}).to_csv(TABLES / "08_gwr_variability.csv", index=False)
        print(pd.DataFrame({"variabel": names, "p_value": p}).to_string(index=False))

    rows_n = -(-len(names) // 2)
    fig, axes = plt.subplots(rows_n, 2, figsize=(13, 3.3 * rows_n))
    for ax in axes.flat[len(names):]:
        ax.set_axis_off()
    for ax, name in zip(axes.flat, names):
        frame = g.assign(b=params[name], sig=local[f"sig_{name}"])
        frame.plot(color=NS, linewidth=0.1, edgecolor="#ffffff", ax=ax)
        if frame.sig.any():
            bound = float(np.abs(frame.loc[frame.sig, "b"]).max())
            frame[frame.sig].plot(column="b", cmap=DIV, norm=TwoSlopeNorm(0, -bound, bound), linewidth=0.1,
                                  edgecolor="#ffffff", ax=ax, legend=True,
                                  legend_kwds={"shrink": 0.6, "orientation": "horizontal", "pad": 0.02})
        ax.set_axis_off()
        ax.set_title(f"{LABELS[name]} — signifikan di {int(frame.sig.sum())} kab/kota", loc="left",
                     fontsize=10, color="#191919")
    fig.suptitle("Koefisien lokal GWR. Abu-abu: tidak signifikan (alpha terkoreksi uji berganda); "
                 "biru negatif, merah positif; X distandardisasi.", x=0.01, ha="left", fontsize=10, color="#666666")
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    fig.savefig(FIGURES / "08_gwr_coefficients.png", dpi=200, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)

    print(compare.round(4).to_string(index=False))
    print(pd.DataFrame(summary).round(3).to_string(index=False))
    print(pd.Series(meta).to_string())


if __name__ == "__main__":
    main()
