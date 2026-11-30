"""Gambar untuk slide. Jalankan dari root repo:
.venv/Scripts/python.exe presentation/slide/src/figures.py <folder_font_ttf>
"""
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.image
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).parent / "img"
OUT.mkdir(exist_ok=True)
for f in Path(sys.argv[1]).glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": "Montserrat", "font.size": 17, "text.color": "#102a38",
                     "axes.edgecolor": "#8fa3ad", "axes.labelcolor": "#102a38", "xtick.color": "#3d5662",
                     "ytick.color": "#3d5662", "axes.spines.top": False, "axes.spines.right": False})
BLUE, YELLOW, DEEP, INK, GRAY = "#29a9dc", "#fedc1c", "#0f6f99", "#102a38", "#e3e8eb"
T = ROOT / "results/tables"


def koma(v, d=1):
    return f"{v:.{d}f}".replace(".", ",")


# Dua panel dari gambar paper, dipotong tanpa mengubah isinya
gwr = matplotlib.image.imread(ROOT / "results/figures/08_gwr_coefficients.png")
for nama, (atas, bawah) in {"kepadatan": (95, 705), "pemuda": (1960, 2570)}.items():
    plt.imsave(OUT / f"gwr_{nama}.png", gwr[atas:bawah, 1300:2530].copy(order="C"))

# Kernel
fig, ax = plt.subplots(figsize=(7.2, 5.4))
r = np.linspace(0, 1.25, 400)
ax.plot(r, np.where(r < 1, (1 - r ** 2) ** 2, 0), color=DEEP, lw=3.5)
for a in (0, 0.25, 0.5, 0.75, 1):
    v = (1 - a * a) ** 2
    ax.plot(a, v, "o", ms=11, color=YELLOW, mec=INK, mew=1.5, zorder=3, clip_on=False)
    ax.annotate(koma(v, 2) if 0 < a < 1 else koma(v, 0), (a, v), xytext=(12, 8), textcoords="offset points", fontweight="bold")
ax.set_xlabel("jarak dibagi bandwidth (d / b)")
ax.set_ylabel("bobot w")
ax.set_ylim(-0.02, 1.1)
ax.set_xticks([0, 0.25, 0.5, 0.75, 1, 1.25], ["0", "0,25", "0,5", "0,75", "1", "1,25"])
ax.set_yticks([0, 0.5, 1], ["0", "0,5", "1"])
fig.tight_layout()
fig.savefig(OUT / "kernel.svg")
plt.close(fig)

# Kurva AICc (mgwr)
from mgwr.gwr import GWR  # noqa: E402
sys.path.insert(0, str(ROOT))
from src.protest_analysis.config import X  # noqa: E402
asli = gpd.read_file(ROOT / "data/processed/analysis_kabkota.gpkg", layer="kabkota")
P = asli.to_crs(6933).representative_point().to_crs(4326)
xy = np.column_stack([P.x, P.y])
y = asli.log_laju.values.reshape(-1, 1)
Z = ((asli[X] - asli[X].mean()) / asli[X].std(ddof=0)).values
N = [75, 100, 125, 150, 175, 200, 225, 250, 275, 300, 325, 350, 375, 400, 425, 450, 475, 513]
a = [GWR(xy, y, Z, k, kernel="bisquare", fixed=False, spherical=True).fit().aicc for k in N]
print(dict(zip(N, np.round(a, 1))))
fig, ax = plt.subplots(figsize=(7.2, 5.4))
ax.axhline(947.32, color="#8fa3ad", lw=2, ls=(0, (5, 4)))
ax.text(513, 949.5, "OLS 947,3", ha="right", fontweight="bold", color="#3d5662")
ax.plot(N, a, color=DEEP, lw=3.5)
m = N.index(300)
ax.plot(300, a[m], "o", ms=14, color=YELLOW, mec=INK, mew=1.8, zorder=3)
ax.annotate(f"N = 300\nAICc {koma(a[m])}", (300, a[m]), xytext=(0, 24), textcoords="offset points", ha="center", fontweight="bold")
ax.set_xlabel("jumlah tetangga N")
ax.set_ylabel("AICc (makin kecil makin baik)")
ax.set_ylim(872, 962)
fig.tight_layout()
fig.savefig(OUT / "aicc.svg")
plt.close(fig)

# Contoh empat kota
fig, axes = plt.subplots(1, 2, figsize=(8.2, 5.2), sharey=True)
for ax, judul in zip(axes, ["Satu garis (OLS)", "Per wilayah (GWR)"]):
    ax.plot([1, 2], [1, 2], "o", ms=11, color=DEEP, zorder=4)
    ax.plot([1, 2], [1, 0], "s", ms=20, color=YELLOW, mec=INK, mew=1.4, zorder=2)
    ax.set_title(judul, loc="left", fontsize=18, fontweight="bold")
    ax.set_xlim(0.7, 3.0)
    ax.set_ylim(-0.4, 2.45)
    ax.set_xticks([1, 2])
    ax.set_yticks([0, 1, 2])
    ax.set_xlabel("x")
axes[0].set_ylabel("y")
axes[0].plot([0.8, 2.2], [1, 1], color=INK, lw=3)
axes[0].text(2.2, 1.12, "0", fontweight="bold", fontsize=20)
axes[1].plot([1, 2], [1, 2], color=DEEP, lw=3.5)
axes[1].plot([1, 2], [1, 0], color="#a87800", lw=3.5)
axes[1].text(2.16, 1.93, "barat +1", fontweight="bold", fontsize=16)
axes[1].text(2.16, -0.06, "timur −1", fontweight="bold", fontsize=16)
fig.tight_layout()
fig.savefig(OUT / "contoh.svg")
plt.close(fig)

# Validasi silang: RMSE
m = pd.read_csv(T / "10_spatial_cv_metrics.csv")
m = m[(m.spec == "utama") & (m.fold == "pooled")].set_index("design")
nama = {"longitude": "Pita bujur", "latitude": "Pita lintang", "longitude_buffer100": "Bujur + buffer\n100 km"}
fig, ax = plt.subplots(figsize=(7.6, 5.4))
for i, (k, lab) in enumerate(nama.items()):
    o, w = m.loc[k, "OLS_rmse"], m.loc[k, "GWR_rmse"]
    ax.barh(i - 0.19, o, 0.34, color=GRAY)
    ax.barh(i + 0.19, w, 0.34, color=BLUE)
    ax.text(o + 0.008, i - 0.19, "OLS " + koma(o, 3), va="center")
    ax.text(w + 0.008, i + 0.19, "GWR " + koma(w, 3), va="center", fontweight="bold")
ax.set_yticks(range(3), list(nama.values()))
ax.invert_yaxis()
ax.set_xlim(0, 0.95)
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.set_title("RMSE gabungan (makin kecil makin baik)", loc="left", fontsize=17)
fig.tight_layout()
fig.savefig(OUT / "cv.svg")
plt.close(fig)

# Tabel koefisien per kawasan untuk slide 13: median GWR, ditandai jika lebih dari separuh wilayah berbeda dari OLS
import json  # noqa: E402
co = pd.read_csv(T / "11_ols_vs_gwr_coefficients.csv")
kawasan = {1: "Sumatra", 2: "Sumatra", 3: "Jawa", 5: "Bali-NT", 6: "Kalimantan", 7: "Sulawesi", 8: "Maluku", 9: "Papua"}
co["k"] = (co.bps_provinsi // 10).map(kawasan)
urut = list(dict.fromkeys(kawasan.values()))
label = {"ibukota_prov": "Ibu kota", "rls": "RLS", "p_muda": "Pemuda", "log_kepadatan": "Kepadatan", "tpt": "TPT",
         "p_miskin": "Miskin", "log_pengeluaran": "Pengeluaran"}
angka = lambda v: koma(0.0 if abs(v) < 0.005 else v, 2).replace("-", "−")
baris = []
for v, nama in label.items():
    o, sel = co[v + "_ols"].iloc[0], []
    for k in urut:
        d = co[co.k == k]
        m, beda = d[v + "_gwr"].median(), d[v + "_ols_di_luar_interval"].mean() > 0.5
        sel.append({"v": angka(m), "c": ("naik" if m > o else "turun") if beda else ""})
    baris.append({"nama": nama, "ols": angka(o), "sel": sel})
(OUT / "kawasan.json").write_text(json.dumps({"kolom": urut, "baris": baris}, ensure_ascii=False, indent=1), encoding="utf-8")

# Y asli, tebakan OLS, dan tebakan GWR per kawasan (dalam sampel)
er = pd.read_csv(T / "11_ols_vs_gwr_errors.csv")
er["k"] = (er.bps_provinsi // 10).map(kawasan)
rr = er.groupby("k")[["y", "pred_ols", "pred_gwr", "galat_ols", "galat_gwr"]].mean().sort_values("y", ascending=False)
fig, ax = plt.subplots(figsize=(8.6, 6.3))
for i, (nama, r) in enumerate(rr.iterrows()):
    ax.plot([r.pred_ols, r.pred_gwr], [i, i], color="#d5dee2", lw=3, zorder=1)
    ax.plot([r.y, r.y], [i - 0.3, i + 0.3], color=INK, lw=4, zorder=2)
    ax.plot(r.pred_ols, i, "o", ms=14, color="#9fb0b8", zorder=3)
    ax.plot(r.pred_gwr, i, "o", ms=14, color=BLUE, zorder=4)
ax.set_yticks(range(len(rr)), rr.index)
ax.invert_yaxis()
ax.set_xlim(0.45, 1.45)
ax.set_xticks([0.6, 0.8, 1.0, 1.2, 1.4], ["0,6", "0,8", "1,0", "1,2", "1,4"])
ax.set_xlabel("rata-rata y (log-laju)")
ax.spines["left"].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.grid(axis="x", color="#e9eef0")
ax.set_axisbelow(True)
ax.legend(handles=[Line2D([], [], marker="|", color=INK, lw=0, ms=19, mew=4, label="Y asli"),
                   Line2D([], [], marker="o", color="#9fb0b8", lw=0, ms=12, label="tebakan OLS"),
                   Line2D([], [], marker="o", color=BLUE, lw=0, ms=12, label="tebakan GWR")],
          loc="lower center", bbox_to_anchor=(0.42, 1.0), ncol=3, frameon=False, handletextpad=0.2, columnspacing=1.2)
fig.tight_layout()
fig.savefig(OUT / "y_asli.svg")
plt.close(fig)
(OUT / "y_asli.json").write_text(json.dumps(
    [{"k": k, "v": [koma(x, 2) for x in r]} for k, r in rr.iterrows()], ensure_ascii=False, indent=1), encoding="utf-8")

for nm, rss, tr in [("OLS", 183.3995, 8), ("GWR", 147.4823, 29.0639)]:
    k = 514
    print(nm, "kecocokan", round(k * np.log(rss / k), 1), "konstanta", round(k * np.log(2 * np.pi), 1),
          "penalti", round(k * (k + tr) / (k - 2 - tr), 1))
