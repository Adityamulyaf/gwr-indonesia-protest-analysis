"""Tahap 11: perbandingan koefisien OLS (satu per variabel) dan GWR (514 per variabel).

Interval lokal = koefisien GWR +/- t kritis terkoreksi x galat baku lokal. OLS diperlakukan
sebagai angka tetap, jadi perbandingan ini deskriptif dan bukan uji formal.

Outputs: results/tables/11_ols_vs_gwr_coefficients.csv (514 baris, semua variabel),
         results/tables/11_ols_vs_gwr_summary.csv (ringkasan per variabel),
         results/tables/11_ols_vs_gwr_errors.csv (galat tebakan per wilayah),
         results/figures/11_ols_vs_gwr_distribution.png, 11_ols_vs_gwr_maps.png

Run from the repo root: python -m scripts.compare_coefficients
"""
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from matplotlib.lines import Line2D
from matplotlib.colors import TwoSlopeNorm
from mgwr.gwr import GWR

from scripts.model_gwr import DIV, NS
from src.protest_analysis.config import LABELS, SEED, X

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"
FIGURES = ROOT / "results/figures"
INK, INK2 = "#191919", "#666666"


def main():
    g = gpd.read_file(ROOT / "data/processed/analysis_kabkota.gpkg", layer="kabkota")
    points = g.to_crs(6933).representative_point().to_crs(4326)
    coords = np.column_stack([points.x, points.y])
    y = g.log_laju.values.reshape(-1, 1)
    Xs = ((g[X] - g[X].mean()) / g[X].std(ddof=0)).values
    bw = float(pd.read_csv(TABLES / "08_gwr_meta.csv", index_col=0).loc["bandwidth_neighbours", "nilai"])
    res = GWR(coords, y, Xs, bw, kernel="bisquare", fixed=False, spherical=True).fit()
    ols = sm.OLS(y.ravel(), sm.add_constant(Xs)).fit()
    hc3 = ols.get_robustcov_results(cov_type="HC3")
    tcrit = res.critical_tval()
    significant = res.filter_tvals() != 0

    table = g[["bps_kabkota", "nama_bps", "bps_provinsi"]].copy()
    rows = []
    for i, name in enumerate(X, 1):
        b, se, o = res.params[:, i], res.bse[:, i], ols.params[i]
        differs = np.abs(b - o) > tcrit * se
        table[f"{name}_ols"], table[f"{name}_gwr"] = o, b
        table[f"{name}_selisih"] = b - o
        table[f"{name}_se_gwr"], table[f"{name}_gwr_signifikan"] = se, significant[:, i]
        table[f"{name}_ols_di_luar_interval"] = differs
        rows.append({"variabel": name, "ols": o, "ols_p_hc3": hc3.pvalues[i], "gwr_min": b.min(),
                     "gwr_median": np.median(b), "gwr_max": b.max(),
                     "n_gwr_di_atas_ols": int((b > o).sum()), "n_gwr_di_bawah_ols": int((b < o).sum()),
                     "n_tanda_berlawanan": int((np.sign(b) != np.sign(o)).sum()),
                     "n_di_luar_interval_atas": int((differs & (b > o)).sum()),
                     "n_di_luar_interval_bawah": int((differs & (b < o)).sum())})
    summary = pd.DataFrame(rows)
    table.round(4).to_csv(TABLES / "11_ols_vs_gwr_coefficients.csv", index=False)
    summary.round(4).to_csv(TABLES / "11_ols_vs_gwr_summary.csv", index=False)

    errors = g[["bps_kabkota", "nama_bps", "bps_provinsi"]].assign(
        y=y.ravel(), pred_ols=ols.fittedvalues, pred_gwr=res.predy.ravel())
    errors["galat_ols"] = (errors.y - errors.pred_ols).abs()
    errors["galat_gwr"] = (errors.y - errors.pred_gwr).abs()
    errors["gwr_lebih_dekat"] = errors.galat_gwr < errors.galat_ols
    oof = pd.read_csv(TABLES / "10_spatial_cv_oof.csv", dtype={"bps_kabkota": str})
    for design, part in oof[oof.spec == "utama"].groupby("design"):
        closer = (part.observed - part.GWR).abs() < (part.observed - part.OLS).abs()
        errors[f"gwr_lebih_dekat_{design}"] = errors.bps_kabkota.astype(str).map(
            pd.Series(closer.values, index=part.bps_kabkota))
    errors.round(4).to_csv(TABLES / "11_ols_vs_gwr_errors.csv", index=False)

    # Distribution: one dot per region, OLS as diamond with its HC3 interval.
    rng = np.random.default_rng(SEED)
    fig, ax = plt.subplots(figsize=(11, 6.2))
    for k, name in enumerate(X):
        i = k + 1
        b, sig = res.params[:, i], significant[:, i]
        jitter = k + rng.uniform(-0.28, 0.28, len(b))
        ax.scatter(b[~sig], jitter[~sig], s=11, color="#bdbdbd", linewidth=0)
        ax.scatter(b[sig], jitter[sig], s=11, color="#1757ac", linewidth=0)
        lo, hi = hc3.conf_int()[i]
        ax.plot([lo, hi], [k, k], color="#dc3c3d", lw=2.5, zorder=3)
        ax.plot(ols.params[i], k, "D", ms=9, color="#dc3c3d", mec="white", mew=1.4, zorder=4)
    ax.axvline(0, color="#999999", lw=1)
    ax.set_yticks(range(len(X)), [LABELS[n] for n in X])
    ax.invert_yaxis()
    ax.set_xlabel("Koefisien (X distandardisasi)", color=INK2)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color="#ececec", lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(handles=[Line2D([], [], marker="D", color="#dc3c3d", lw=2.5, mec="white", ms=9, label="OLS dan interval 95% HC3"),
                       Line2D([], [], marker="o", color="#1757ac", lw=0, ms=6, label="GWR per wilayah, signifikan"),
                       Line2D([], [], marker="o", color="#bdbdbd", lw=0, ms=6, label="GWR per wilayah, tidak signifikan")],
              loc="upper center", bbox_to_anchor=(0.4, 1.1), ncol=3, frameon=False, fontsize=10, labelcolor=INK)
    fig.savefig(FIGURES / "11_ols_vs_gwr_distribution.png", dpi=200, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)

    # Maps: GWR minus OLS, one shared scale because X is standardized.
    bound = max(float(table[f"{n}_selisih"].abs().max()) for n in X)
    norm = TwoSlopeNorm(0, -bound, bound)
    fig, axes = plt.subplots(4, 2, figsize=(13, 11.5))
    for ax, name in zip(axes.flat, X):
        frame = g.assign(d=table[f"{name}_selisih"], beda=table[f"{name}_ols_di_luar_interval"])
        frame.plot(color=NS, linewidth=0.1, edgecolor="#ffffff", ax=ax)
        if frame.beda.any():
            frame[frame.beda].plot(column="d", cmap=DIV, norm=norm, linewidth=0.1, edgecolor="#ffffff", ax=ax)
        ax.set_axis_off()
        ax.set_title(f"{LABELS[name]}: OLS {summary.set_index('variabel').ols[name]:.3f}, "
                     f"di luar interval {int(frame.beda.sum())}", loc="left", fontsize=10, color=INK)
    axes.flat[-1].set_axis_off()
    cax = axes.flat[-1].inset_axes([0.15, 0.5, 0.7, 0.09])
    fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=DIV), cax=cax, orientation="horizontal",
                 label="Koefisien GWR dikurangi OLS")
    fig.suptitle("Abu-abu: nilai OLS masih di dalam interval GWR (alpha terkoreksi). Merah: GWR di atas OLS, "
                 "biru: GWR di bawah OLS.", x=0.01, ha="left", fontsize=10, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    fig.savefig(FIGURES / "11_ols_vs_gwr_maps.png", dpi=200, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)

    print(f"t kritis {tcrit:.3f}")
    print(summary.round(3).to_string(index=False))
    print(errors.filter(like="gwr_lebih_dekat").sum().to_string())


if __name__ == "__main__":
    main()
