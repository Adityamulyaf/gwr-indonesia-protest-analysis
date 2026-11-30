"""Flowchart proyek. python flowchart.py <font400.woff2> <font700.woff2> <keluaran.html>"""
import sys
from pathlib import Path

W, H = 1300, 2070
BLUE, YELLOW, DEEP, INK, PALE, LINE = "#29a9dc", "#fedc1c", "#0f6f99", "#102a38", "#eaf6fb", "#3d5662"
e = []


def text(x, y, lines, size=17, gap=23):
    """Baris pertama tebal; baris berawalan '~' kecil (nama skrip)."""
    y0 = y - (len(lines) - 1) * gap / 2
    for k, s in enumerate(lines):
        kecil = s.startswith("~")
        w, f, c = (700, size, INK) if k == 0 or s.endswith('?') and len(s) < 18 else ((400, 14, INK) if kecil else (400, size - 1, INK))
        e.append(f'<text x="{x}" y="{y0 + k * gap + 6}" font-weight="{w}" font-size="{f}" fill="{c}" text-anchor="middle">{s.lstrip("~")}</text>')


def box(x, y, w, h, lines, fill=PALE, kind="rect"):
    l, r, t, b = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    st = f'fill="{fill}" stroke="{DEEP}" stroke-width="2"'
    if kind == "data":
        e.append(f'<polygon points="{l + 18},{t} {r + 8},{t} {r - 18},{b} {l - 8},{b}" {st}/>')
    elif kind == "pill":
        e.append(f'<rect x="{l}" y="{t}" width="{w}" height="{h}" rx="{h / 2}" {st}/>')
    elif kind == "dia":
        e.append(f'<polygon points="{x},{t} {r},{y} {x},{b} {l},{y}" {st}/>')
    elif kind == "off":
        e.append(f'<rect x="{l}" y="{t}" width="{w}" height="{h}" fill="#fff" stroke="{LINE}" stroke-width="2" stroke-dasharray="7 5"/>')
    else:
        e.append(f'<rect x="{l}" y="{t}" width="{w}" height="{h}" {st}/>')
    text(x, y, lines)


def arrow(*p, dash=False):
    d = "M" + " L".join(f"{a},{b}" for a, b in p)
    e.append(f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="2.4" marker-end="url(#a)"{" stroke-dasharray=\"7 5\"" if dash else ""}/>')


def lab(x, y, s):
    e.append(f'<text x="{x}" y="{y}" font-weight="700" font-size="16" fill="{DEEP}">{s}</text>')


C = [195, 505, 815, 1115]
M = 650
e.append(f'<text x="{M}" y="58" font-weight="700" font-size="32" fill="{DEEP}" text-anchor="middle">Alur Pengerjaan Proyek OLS vs GWR</text>')

box(M, 118, 620, 60, ["Rumusan masalah dan studi literatur", "Apakah hubungan X dan protes sama di semua wilayah?"], YELLOW, "pill")
for c in C:
    arrow((M, 148), (M, 172), (c, 172), (c, 196))
S = [["ACLED", "4.978 titik kejadian"], ["BIG + master BPS", "batas dan kode wilayah"], ["Dukcapil", "penduduk Des 2024"],
     ["BPS + status ibu kota", "kandidat X"]]
for c, s in zip(C, S):
    box(c, 235, 244, 74, s, "#fff", "data")
    arrow((c, 272), (c, 310))
Q = [["Audit data", "pilih Protests dan", "Violent demonstration: 4.661", "~01_data_audit.ipynb"],
     ["Rapikan batas", "548 bentuk menjadi", "514 kabupaten/kota", "~prepare_big_sep2023.py"],
     ["Cocokkan kode", "kode PUM ke kode BPS", "~prepare_population.py"],
     ["Pilih X dari teori", "7 variabel, lengkap 514", "~prepare_bps_indicators.py"]]
for c, s in zip(C, Q):
    box(c, 365, 262, 108, s)
arrow((C[0], 419), (C[0], 470))
arrow((C[1], 419), (C[1], 470))
box(350, 516, 570, 90, ["Spatial join dan aturan alokasi (enhanced)", "titik ke poligon, presisi 1: 4.526 kejadian", "~spatial/allocate.py"], BLUE)
arrow((350, 561), (350, 612))
arrow((C[2], 419), (C[2], 612))
arrow((C[3], 419), (C[3], 612))
box(M, 657, 1190, 88, ["Gabungkan semua lewat kode BPS", "514 baris: jumlah kejadian, penduduk, 7 X, dan bentuk wilayah", "~build_analysis_dataset.py"], BLUE)
arrow((M, 701), (M, 738))

box(M, 815, 470, 154, ["Dispersi Poisson jauh", "di atas 1?", "(hasil: 10,21)"], YELLOW, "dia")
arrow((885, 815), (985, 815), dash=True)
lab(905, 805, "Tidak")
box(1110, 815, 250, 74, ["Poisson dan GWPR", "(tidak ditempuh)"], "#fff", "off")
arrow((M, 892), (M, 936))
lab(M + 12, 920, "Ya")
box(M, 971, 620, 70, ["Y = ln(1 + laju per 100 ribu penduduk)", "Negative Binomial disimpan untuk uji ketahanan"])
arrow((M, 1006), (M, 1044))
box(M, 1092, 620, 96, ["Eksplorasi", "VIF, peta, Moran's I (0,154), LISA; bobot KNN k = 8", "~eda_spatial.py"])
arrow((M, 1140), (M, 1178))
box(M, 1226, 620, 96, ["Model non-spasial: OLS", "R² 0,331; AICc 947,3; uji asumsi; galat baku HC3", "~model_global.py"], BLUE)
arrow((M, 1274), (M, 1312))

box(M, 1390, 470, 156, ["Residual OLS berpola", "secara spasial?", "(Moran's I 0,183)"], YELLOW, "dia")
arrow((885, 1390), (985, 1390), dash=True)
lab(905, 1380, "Tidak")
box(1110, 1390, 250, 74, ["OLS dianggap cukup", "(tidak ditempuh)"], "#fff", "off")
arrow((M, 1468), (M, 1512))
lab(M + 12, 1496, "Ya")
box(M, 1570, 620, 116, ["Model spasial: GWR", "kernel adaptive bisquare, N = 300 dari AICc", "R² 0,462; AICc 880,9; Moran's I residual 0,079", "~model_gwr.py"], BLUE)

arrow((M, 1628), (M, 1650), (235, 1650), (235, 1682))
arrow((M, 1628), (M, 1682))
arrow((M, 1628), (M, 1650), (1065, 1650), (1065, 1682))
V = [(235, ["Perbandingan dalam sampel", "R², AICc, Moran's I residual", "GWR lebih cocok", "~model_gwr.py"]),
     (M, ["Validasi silang spasial", "5 blok, 3 rancangan", "RMSE turun 0,71% - 3,24%", "~spatial_cv.py"]),
     (1065, ["Uji ketahanan", "5 definisi Y, KNN k = 6,", "Negative Binomial", "~robustness.py"])]
for x, s in V:
    box(x, 1738, 370, 112, s)
    arrow((x, 1794), (x, 1824), (M, 1824), (M, 1850)) if x != M else arrow((x, 1794), (x, 1850))
box(M, 1893, 860, 84, ["Kesimpulan", "GWR lebih tepat untuk memahami perbedaan antarwilayah;", "keunggulannya untuk prediksi kecil"], YELLOW)
arrow((M, 1935), (M, 1966))
box(M, 1996, 520, 56, ["Laporan IEEE, slide, dan pengumpulan"], YELLOW, "pill")

f4, f7, out = sys.argv[1:]
font = "".join(f'@font-face{{font-family:Montserrat;font-weight:{w};src:url("{Path(f).resolve().as_uri()}")}}' for w, f in ((400, f4), (700, f7)))
Path(out).write_text(f'''<!doctype html><html lang="id"><meta charset="utf-8"><title>Alur Pengerjaan Proyek</title>
<style>{font}@page{{size:{W}px {H}px;margin:0}}*{{margin:0}}body{{background:#fff;-webkit-print-color-adjust:exact}}svg{{display:block}}text{{font-family:Montserrat}}</style>
<svg width="{W}" height="{H - 2}" viewBox="0 0 {W} {H - 2}"><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{LINE}"/></marker></defs>{"".join(e)}</svg></html>''', encoding="utf-8")
