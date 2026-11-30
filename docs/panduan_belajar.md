# Panduan Belajar: Mengerjakan Proyek Ini dari Nol

**Cara membaca**

- Setiap bab berisi: pertanyaan yang dijawab, yang dipelajari, cara mengerjakan, alasan pilihan, dan letaknya di proyek.
- Kode dapat dijalankan berurutan di satu notebook (kernel **Python (.venv gwr)**, notebook disimpan di folder `notebooks/`). Ketik ulang, jangan salin-tempel. Ubah angkanya dan lihat apa yang terjadi.
- Tanda **[tercatat]** berarti alasannya tertulis di laporan atau dokumen proyek. Tanda **[umum]** berarti alasan metodologis umum yang saya tambahkan, bukan catatan keputusan kelompok. Saat ditanya dosen, pahami dulu dan sepakati dengan kelompok.

| Waktu           | Baca                                                |
| --------------- | --------------------------------------------------- |
| 2 jam           | Bab 0, 6, 8, 9, 12                                  |
| 1 sampai 2 hari | Semua bab, tanpa mengerjakan latihan                |
| 2 minggu        | Semua bab, ketik ulang semua kode, kerjakan latihan |

---

## Bab 0. Peta besar

Semua langkah proyek ini menjawab satu rantai pertanyaan:

| Urutan | Pertanyaan                               | Alat                  | Bab   |
| ------ | ---------------------------------------- | --------------------- | ----- |
| 1      | Apa yang mau diketahui?                  | Rumusan masalah       | 1     |
| 2      | Datanya apa dan apakah bisa dipercaya?   | Audit data            | 2     |
| 3      | Protes ini terjadi di kabupaten mana?    | Spatial join          | 3     |
| 4      | Apa yang diprediksi (Y)?                 | Laju dan log          | 4     |
| 5      | Dengan apa (X)?                          | Teori dan VIF         | 5     |
| 6      | Apakah ada pola di peta?                 | Peta, Moran's I, LISA | 6, 7  |
| 7      | Bagaimana model biasa?                   | OLS                   | 8     |
| 8      | Apakah model spasial lebih cocok?        | GWR dan AICc          | 9, 10 |
| 9      | Apakah juga lebih baik pada daerah baru? | Validasi silang blok  | 11    |
| 10     | Apakah hasil tergantung pilihan kami?    | Uji ketahanan         | 12    |

Logika utamanya hanya tiga kalimat:

1. OLS menganggap hubungan X dan Y sama di seluruh Indonesia.
2. Residual OLS masih berpola di peta, jadi anggapan itu patut dicurigai.
3. GWR membolehkan hubungan berbeda tiap daerah, lalu kita periksa apakah fleksibilitas itu sepadan.

### Contoh kecil yang merangkum seluruh proyek

Empat kota berjajar dari barat ke timur:

| Kota | Wilayah | x | y |
| ---- | ------- | - | - |
| A    | barat   | 1 | 1 |
| B    | barat   | 2 | 2 |
| C    | timur   | 1 | 1 |
| D    | timur   | 2 | 0 |

- Di barat: x naik 1, y naik 1. Kemiringan **+1**.
- Di timur: x naik 1, y turun 1. Kemiringan **−1**.
- Semua digabung (OLS): kemiringan **0**. Seolah x tidak berpengaruh.

Itulah yang terjadi pada kepadatan penduduk: koefisien OLS 0,002, sedangkan GWR menemukan 145 wilayah positif dan 27 negatif (bersama banyak wilayah yang tidak signifikan).

```python
import numpy as np

x = np.array([1, 2, 1, 2.0])
y = np.array([1, 2, 1, 0.0])
D = np.column_stack([np.ones(4), x])          # kolom 1 = intersep

def wls(w):
    W = np.diag(w)
    return np.linalg.solve(D.T @ W @ D, D.T @ W @ y)

print("OLS  :", wls([1, 1, 1, 1]))            # kemiringan 0
print("Barat:", wls([1, 1, 0, 0]))            # kemiringan +1
print("Timur:", wls([0, 0, 1, 1]))            # kemiringan -1
```

Angka seperti `-3.3e-16` di keluaran adalah nol dengan galat pembulatan komputer.

Satu fungsi, hanya bobotnya yang berubah. **GWR adalah fungsi ini yang diulang 514 kali dengan bobot dari jarak.**

---

## Bab 1. Merumuskan masalah

**Pertanyaan:** apa yang dibandingkan dan kenapa?

**Cara mengerjakan.** Mulai dari topik (protes), lalu persempit dengan empat pertanyaan:

| Pertanyaan                    | Jawaban proyek                                         |
| ----------------------------- | ------------------------------------------------------ |
| Satu baris data mewakili apa? | Satu kabupaten/kota                                    |
| Apa yang dijelaskan?          | Laju protes                                            |
| Dengan apa?                   | Ciri wilayah (ekonomi, pendidikan, demografi, politik) |
| Dibandingkan bagaimana?       | Model non-spasial (OLS) dan spasial (GWR)              |

**Kenapa kabupaten/kota?** Provinsi hanya 38 baris, terlalu sedikit untuk 7 X dan model lokal. Kecamatan terlalu kecil, banyak bernilai nol, dan data X sulit didapat. Kabupaten/kota (514) adalah titik tengahnya. [umum]

**Kenapa OLS dan GWR, bukan Random Forest?** Tujuannya memahami hubungan, bukan hanya menebak. Keduanya juga pasangan yang adil: bentuknya sama, yang berbeda hanya boleh-tidaknya koefisien berubah menurut lokasi. [umum]

**Kenapa periode itu?** Dimulai 20 Oktober 2024, hari pelantikan Presiden Prabowo. [tercatat]

---

## Bab 2. Audit data

**Pertanyaan:** apakah datanya bersih, dan apa arti tiap barisnya?

**Yang dipelajari:** pandas dasar (`read_csv`, `value_counts`, `groupby`, `isna`, `duplicated`), dan membaca buku kode (*codebook*) sumber data.

```python
from pathlib import Path
import pandas as pd

ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "pyproject.toml").is_file())
acled = pd.read_csv(next((ROOT / "data/raw/acled").glob("*.csv")), low_memory=False)

print(acled.shape)
print(acled["event_type"].value_counts())
print("ID ganda:", acled["event_id_cnty"].duplicated().sum())
print("Koordinat kosong:", acled[["latitude", "longitude"]].isna().any(axis=1).sum())
print(pd.crosstab(acled["event_type"], acled["geo_precision"]))
```

**Temuan dan keputusan**

| Temuan                                                   | Keputusan                                                           | Alasan                                                                                    |
| -------------------------------------------------------- | ------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| 4.415 *Protests* dan 563 *Riots*                     | Ambil *Protests* dan *Violent demonstration* (246), total 4.661 | Keduanya aksi protes. *Mob violence* adalah main hakim sendiri atau bentrok. [tercatat] |
| `geo_precision` 1, 2, 3                                | Alokasi utama mensyaratkan presisi 1                                | Presisi 3 hanya sampai wilayah luas, jadi kabupatennya tidak pasti. [tercatat]            |
| `admin2` "Bandung" tidak membedakan Kota dan Kabupaten | Jangan pakai nama, pakai koordinat                                  | Nama ganda akan salah hitung. [tercatat]                                                  |

Perhatikan: 4.661 adalah jumlah **sebelum** syarat presisi. Setelah aturan alokasi, tersisa 4.526.

**Di proyek:** `notebooks/01_data_audit.ipynb`.

**Latihan:** hitung berapa persen *Riots* yang berupa *Violent demonstration*.

---

## Bab 3. Dari titik ke kabupaten: spatial join

**Pertanyaan:** titik (bujur, lintang) ini ada di poligon kabupaten mana?

**Yang dipelajari**

- **Geometri:** titik (kejadian) dan poligon (wilayah).
- **CRS** (sistem koordinat): `EPSG:4326` dalam derajat, untuk menyimpan posisi. `EPSG:6933` dalam meter dan menjaga luas, untuk menghitung luas. Menghitung luas langsung dari derajat adalah kesalahan klasik, karena panjang 1 derajat bujur berubah menurut lintang.
- **Spatial join:** menggabungkan tabel berdasarkan posisi, bukan berdasarkan kolom yang sama.

```python
import geopandas as gpd

g = gpd.read_file(ROOT / "data/processed/analysis_kabkota.gpkg", layer="kabkota")
g["bps_kabkota"] = g["bps_kabkota"].astype(str)
print(g.shape, g.crs)

protes = acled[(acled.event_type == "Protests") | (acled.sub_event_type == "Violent demonstration")]
titik = gpd.GeoDataFrame(
    protes, geometry=gpd.points_from_xy(protes.longitude, protes.latitude), crs="EPSG:4326")

gabung = gpd.sjoin(titik, g[["bps_kabkota", "nama_bps", "geometry"]], how="left", predicate="within")
print("Kandidat:", len(protes), "| jatuh di dalam poligon:", gabung.bps_kabkota.notna().sum())
print(gabung.nama_bps.value_counts().head())
```

Versi sederhana ini menerima semua titik di dalam poligon. Proyek memakai versi yang lebih ketat, yaitu membandingkan hasil titik dengan label ACLED dan presisinya. Ada empat tingkat:

| Kebijakan                      | Aturan ringkas                                          | Teralokasi      |
| ------------------------------ | ------------------------------------------------------- | --------------- |
| `conservative`               | Label dan titik cocok tepat satu, presisi 1             | 3.343           |
| `ambiguity_resolved`         | + nama ganda (kota/kabupaten) diselesaikan dengan titik | 4.179           |
| **`enhanced`** (utama) | + alias "Central Jakarta" = Jakarta Pusat               | **4.526** |
| `permissive`                 | + titik dengan label atau presisi meragukan             | 4.637           |

**Kenapa `enhanced`?** Aturan ketat membuang 347 kejadian Jakarta Pusat hanya karena nama Inggrisnya, padahal titiknya jelas. `permissive` memasukkan yang meragukan. `enhanced` berada di tengah, dan keempatnya diuji di Bab 12. [tercatat untuk aturan, umum untuk penilaian "tengah"]

**Sumber batas:** poligon resmi BIG edisi September 2023, dicocokkan ke kode BPS 2025 semester I. Kuncinya selalu **kode**, bukan nama.

**Di proyek:** `src/protest_analysis/spatial/allocate.py`, `docs/spatial_allocation.md`, `docs/boundaries.md`.

---

## Bab 4. Menentukan Y

**Pertanyaan:** angka apa yang diprediksi?

Jumlah protes mentah tidak adil, karena daerah berpenduduk besar hampir pasti punya lebih banyak protes. Maka:

$$
\text{laju}_i = 100.000 \times \frac{Y_i}{P_i}, \qquad y_i = \ln(1 + \text{laju}_i)
$$

| Langkah         | Masalah yang diselesaikan                          |
| --------------- | -------------------------------------------------- |
| Dibagi penduduk | Daerah besar vs kecil                              |
| Dikali 100.000  | Angka mudah dibaca                                 |
| $\ln$         | Sebaran sangat miring (median 0,76, maksimum 32,8) |
| $1+$          | 108 wilayah bernilai nol, dan $\ln 0$ tidak ada  |

```python
laju = g.y / g.penduduk * 1e5
y = np.log1p(laju).to_numpy()          # log1p(a) = ln(1 + a)
print("sama dengan kolom proyek:", np.allclose(y, g.log_laju))
print(f"kemiringan laju {laju.skew():.2f}, setelah log {pd.Series(y).skew():.2f}")

ska = g[g.bps_kabkota == "3372"].iloc[0]
print(ska.nama_bps, ska.y, ska.penduduk, round(ska.laju_per_100rb, 2), round(ska.log_laju, 3))
```

Hitung dengan tangan untuk Surakarta: $33 / 589.242 \times 100.000 = 5{,}60$, lalu $\ln(6{,}60) = 1{,}887$.

**Kenapa bukan Poisson?** Data jumlah biasanya dimodelkan Poisson, yang menganggap rata-rata = varians. Di sini dispersinya 10,21, padahal idealnya sekitar 1. Pilihan kelompok: log-laju agar OLS dan GWR Gaussian bisa dibandingkan pada skala yang sama, dan Negative Binomial sebagai pemeriksaan. [tercatat]

**Kelemahannya:** laju di daerah berpenduduk kecil mudah melonjak karena satu dua kejadian. Log mengurangi kemiringan, tetapi tidak menjamin residual normal.

**Di proyek:** `scripts/build_analysis_dataset.py`.

---

## Bab 5. Memilih X

**Pertanyaan:** faktor apa yang masuk, dan atas dasar apa?

**Cara mengerjakan:** teori dulu, baru data. Kalau mencoba puluhan variabel lalu memilih yang signifikan, kita bisa menemukan hubungan kebetulan.

| Teori                  | Gagasan                               | Variabel                                        |
| ---------------------- | ------------------------------------- | ----------------------------------------------- |
| Deprivasi relatif      | Orang protes karena kecewa            | `p_miskin`, `tpt`                           |
| Mobilisasi sumber daya | Protes perlu jaringan dan sumber daya | `log_kepadatan`, `rls`, `log_pengeluaran` |
| Youth bulge            | Banyak pemuda, banyak calon peserta   | `p_muda`                                      |
| Kesempatan politik     | Protes diarahkan ke pusat kekuasaan   | `ibukota_prov`                                |

Syarat tambahan: tersedia untuk 514 wilayah dan tahunnya dekat dengan 2024. Gini gugur karena tidak lengkap. IPM tidak dipakai karena berisi RLS dan pengeluaran. [tercatat]

### Multikolinearitas dan VIF

Kalau dua X hampir sama, model bingung membagi pengaruhnya. VIF mengukurnya: regresikan satu X terhadap X lain, lalu $\mathrm{VIF} = 1/(1-R^2)$. Nilai 1 berarti bebas, ambang yang dipakai di sini adalah 5.

```python
X = ["log_kepadatan", "ibukota_prov", "p_miskin", "tpt", "rls", "log_pengeluaran", "p_muda"]

def r2(D, t):
    b = np.linalg.lstsq(D, t, rcond=None)[0]
    return 1 - ((t - D @ b) ** 2).sum() / ((t - t.mean()) ** 2).sum()

for c in X:
    lain = np.column_stack([np.ones(len(g))] + [g[k] for k in X if k != c])
    print(f"{c:16s} VIF = {1 / (1 - r2(lain, g[c].to_numpy())):.2f}")
```

Terbesar 3,93 (`log_pengeluaran`).

### Standardisasi

$z = (x - \bar x)/s$. Setelah itu setiap X bersatuan "simpangan baku", sehingga koefisien RLS dan kepadatan bisa dibandingkan.

```python
Z = ((g[X] - g[X].mean()) / g[X].std(ddof=0)).to_numpy()
D = np.column_stack([np.ones(len(g)), Z])      # 514 x 8
print(D.shape)
```

**Di proyek:** `research/variable_selection/README.md`, `src/protest_analysis/config.py`.

---

## Bab 6. Membuat peta

**Pertanyaan:** bagaimana menampilkan data wilayah, dan kenapa bentuknya begitu?

**Choropleth** adalah peta dengan warna wilayah mengikuti nilai. Cara kerja GeoPandas: satu baris = satu poligon, lalu nilai diubah menjadi warna lewat *colormap*.

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(12, 5))
g.plot(column="log_laju", cmap="Blues", linewidth=0.1, edgecolor="white", legend=True,
       legend_kwds={"shrink": 0.6, "orientation": "horizontal"}, ax=ax)
ax.set_axis_off()
ax.set_title("Laju protes: ln(1 + laju per 100 ribu)", loc="left")
plt.show()
```

### Memilih bentuk gambar

Pilih dari pertanyaan, bukan dari selera:

| Pertanyaan                             | Bentuk                                 | Di proyek                   |
| -------------------------------------- | -------------------------------------- | --------------------------- |
| Berapa per bulan?                      | Batang menurut waktu                   | `01_monthly_counts.png`   |
| Di mana tinggi dan rendah?             | Choropleth, satu warna terang ke gelap | `06_map_y.png`            |
| Apakah pola X mirip?                   | Panel peta kecil                       | `06_maps_x.png`           |
| Di mana kelompoknya?                   | Peta kategori                          | `06_lisa.png`             |
| Di mana pengaruh positif atau negatif? | Choropleth dua warna, netral di nol    | `08_gwr_coefficients.png` |
| Angka persis untuk dibandingkan?       | Tabel                                  | OLS vs GWR                  |

### Memilih warna

| Jenis data                        | Skala                         | Kenapa                                      |
| --------------------------------- | ----------------------------- | ------------------------------------------- |
| Nilai dari kecil ke besar         | Satu warna (biru muda ke tua) | Mata membaca gelap = lebih banyak           |
| Ada titik nol penting (koefisien) | Dua warna, abu-abu di tengah  | Merah positif, biru negatif, nol netral     |
| Kategori (LISA)                   | Warna berbeda per kategori    | Merah = tinggi-tinggi, biru = rendah-rendah |
| Tidak signifikan                  | Abu-abu                       | Agar tidak terbaca sebagai pengaruh         |

Pada peta koefisien, batas warnanya dibuat simetris (`TwoSlopeNorm(0, -b, b)`). Kalau tidak, warna netral bisa jatuh bukan di nol dan peta menipu. Setiap panel punya batas sendiri, jadi **jangan membandingkan kepekatan warna antarpanel**.

**Kenapa memetakan log dan bukan laju mentah?** Dengan laju mentah, Jakarta Pusat (32,8) membuat hampir semua wilayah lain tampak sama pucatnya. [umum]

**Keterbatasan peta:** wilayah luas di Papua dan Kalimantan mendominasi mata, padahal kota kecil bisa lebih penting. Baca bersama angkanya.

**Di proyek:** `scripts/eda_spatial.py`, `scripts/model_gwr.py`.

---

## Bab 7. Apakah polanya nyata? Moran's I dan LISA

**Pertanyaan:** wilayah berdekatan memang mirip, atau hanya terlihat begitu?

### Langkah 1: siapa tetangga siapa

| Cara                | Aturan                   | Masalah                                         |
| ------------------- | ------------------------ | ----------------------------------------------- |
| Queen               | Berbagi batas atau sudut | 52 wilayah kepulauan tanpa tetangga             |
| **KNN k = 8** | 8 wilayah terdekat       | Tetangga bisa jauh, tetapi semua punya tetangga |

k = 8 adalah nilai terkecil dari 4, 6, 8, 10 yang membuat 514 wilayah terhubung dalam satu jaringan. [tercatat]

### Langkah 2: Moran's I

Idenya mirip korelasi: kalau saya di atas rata-rata, apakah tetangga saya juga? Dengan bobot yang dijumlahkan 1 per baris:

$$
I = \frac{\sum_i z_i \cdot (\text{rata-rata } z \text{ tetangga } i)}{\sum_i z_i^2}, \qquad z_i = y_i - \bar y
$$

Mendekati 0 berarti acak, positif berarti mengelompok, negatif berarti berselang-seling.

### Langkah 3: nilai p dengan mengacak

Acak nilai ke seluruh wilayah 999 kali. Kalau nilai asli jauh lebih besar dari hampir semua hasil acak, polanya sulit disebut kebetulan. Nilai p terkecil yang mungkin adalah $1/1000 = 0{,}001$.

```python
from scipy.spatial import cKDTree

P = g.to_crs(6933).representative_point()      # titik yang pasti di dalam poligon
XY = np.column_stack([P.x, P.y])
nb = cKDTree(XY).query(XY, k=9)[1][:, 1:]      # 9 terdekat, buang diri sendiri

def moran(v):
    z = v - v.mean()
    return (z * z[nb].mean(axis=1)).sum() / (z ** 2).sum()

rng = np.random.default_rng(2025)
I = moran(y)
acak = np.array([moran(rng.permutation(y)) for _ in range(999)])
print(f"I = {I:.4f}, p = {(1 + (acak >= I).sum()) / 1000:.3f}")
```

Hasilnya 0,154, sama dengan proyek. Proyek memakai pustaka `esda`, rumusnya sama.

### LISA

Moran's I memberi satu angka untuk seluruh Indonesia. LISA menghitungnya per wilayah:

| Kategori      | Saya   | Tetangga | Jumlah                            |
| ------------- | ------ | -------- | --------------------------------- |
| Tinggi-tinggi | tinggi | tinggi   | 37 (hampir semua Indonesia timur) |
| Rendah-rendah | rendah | rendah   | 34                                |
| Tinggi-rendah | tinggi | rendah   | 12                                |
| Rendah-tinggi | rendah | tinggi   | 16                                |

LISA di proyek bersifat eksploratif karena 514 uji dilakukan tanpa koreksi. [tercatat]

**Penting:** bobot KNN di sini **hanya** untuk Moran's I dan LISA. GWR memakai bobot lain (Bab 9).

---

## Bab 8. OLS

**Pertanyaan:** kalau hubungan dianggap sama di seluruh Indonesia, seperti apa hasilnya?

**Ide:** cari koefisien yang membuat jumlah kuadrat kesalahan sekecil mungkin.

$$
J(\boldsymbol\beta) = (\mathbf y - \mathbf X\boldsymbol\beta)^\top(\mathbf y - \mathbf X\boldsymbol\beta)
$$

Seperti mencari dasar mangkuk, turunannya harus nol:

$$
-2\mathbf X^\top(\mathbf y - \mathbf X\boldsymbol\beta) = 0 \;\Rightarrow\; \mathbf X^\top\mathbf X\hat{\boldsymbol\beta} = \mathbf X^\top\mathbf y \;\Rightarrow\; \hat{\boldsymbol\beta} = (\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\mathbf y
$$

**Kenapa kuadrat?** Agar kesalahan positif dan negatif tidak saling menghapus, kesalahan besar dihukum lebih berat, dan solusinya punya rumus langsung.

```python
b_ols = np.linalg.solve(D.T @ D, D.T @ y)
e_ols = y - D @ b_ols
rss = (e_ols ** 2).sum()
tss = ((y - y.mean()) ** 2).sum()
print("R2 =", round(1 - rss / tss, 4))
for n, b in zip(["const"] + X, b_ols):
    print(f"{n:16s} {b:8.4f}")
print("Moran residual =", round(moran(e_ols), 4))
```

**Cara membaca**

- **R² = 0,331:** 33,1% variasi y dijelaskan model.
- **RLS 0,185:** naik satu simpangan baku RLS berkaitan dengan y lebih tinggi 0,185, dengan X lain tetap. Ini asosiasi, bukan sebab-akibat.
- **Moran residual = 0,183:** kesalahan model masih mengelompok di peta. **Ini alasan utama mencoba GWR.**

**Pemeriksaan asumsi**

| Uji                   | Hasil                            | Tindakan              |
| --------------------- | -------------------------------- | --------------------- |
| Breusch-Pagan         | p < 0,001, varians tidak konstan | Galat baku robust HC3 |
| Jarque-Bera           | p < 0,001, residual tidak normal | Dicatat               |
| VIF, bilangan kondisi | 3,93 dan 4,33                    | Aman                  |

HC3 tidak mengubah koefisien, hanya galat baku dan nilai p. HC3 juga tidak memperbaiki masalah autokorelasi spasial.

**Di proyek:** `scripts/model_global.py`.

---

## Bab 9. GWR

**Pertanyaan:** bagaimana kalau setiap wilayah boleh punya koefisien sendiri?

### Langkah 1: jarak Haversine

Bumi bulat, jadi jarak dari derajat tidak bisa dihitung dengan Pythagoras biasa.

```python
pt = P.to_crs(4326)
lon, lat = pt.x.to_numpy(), pt.y.to_numpy()

def haversine(i, R=6371.0):
    la, lo, la0, lo0 = map(np.radians, (lat, lon, lat[i], lon[i]))
    h = np.sin((la - la0) / 2) ** 2 + np.cos(la0) * np.cos(la) * np.sin((lo - lo0) / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(h))

i = int(np.flatnonzero(g.bps_kabkota == "3372")[0])
d = haversine(i)
for j in np.argsort(d)[:4]:
    print(g.nama_bps[j], round(d[j], 1), "km")
```

### Langkah 2: jarak menjadi bobot

$$
w_{ij} = \left[1-(d_{ij}/b_i)^2\right]^2 \;\text{ jika } d_{ij} < b_i, \text{ selain itu } 0
$$

| Pilihan              | Alternatif       | Kenapa dipilih                                                                           |
| -------------------- | ---------------- | ---------------------------------------------------------------------------------------- |
| Bisquare             | Gaussian         | Yang jauh benar-benar nol, sehingga batas "lokal" jelas. [umum]                          |
| Adaptif (N tetangga) | Jarak tetap (km) | Jawa rapat, Papua renggang. Jarak tetap membuat sebagian wilayah kekurangan data. [umum] |
| Haversine            | Euclidean        | Koordinat lintang dan bujur, wilayah sangat luas. [umum]                                 |

```python
def bobot(d, N=300):
    b = np.sort(d)[N - 1] * 1.0000001          # konvensi mgwr, diri sendiri ikut dihitung
    return np.where(d < b, (1 - (d / b) ** 2) ** 2, 0.0), b

w, b = bobot(d)
print("bandwidth", round(b, 1), "km")
```

### Langkah 3: regresi terbobot

Rumusnya sama dengan OLS, hanya ditambah $\mathbf W_i$:

$$
\hat{\boldsymbol\beta}_i = (\mathbf X^\top\mathbf W_i\mathbf X)^{-1}\mathbf X^\top\mathbf W_i\mathbf y
$$

```python
def lokal(i, N=300):
    w, _ = bobot(haversine(i), N)
    A = D.T * w                                 # sama dengan D.T @ diag(w), lebih cepat
    inv = np.linalg.inv(A @ D)
    beta = inv @ A @ y
    s = D[i] @ inv @ A                          # baris ke-i matriks hat
    return beta, s

beta_ska, _ = lokal(i)
for n, a, c in zip(["const"] + X, b_ols, beta_ska):
    print(f"{n:16s} OLS {a:7.3f} | Surakarta {c:7.3f}")
```

### Langkah 4: ulangi 514 kali

```python
def gwr(N):
    hasil = [lokal(i, N) for i in range(len(g))]
    B = np.array([h[0] for h in hasil])
    S = np.array([h[1] for h in hasil])
    return B, S

B, S = gwr(300)
e_gwr = y - S @ y
print("R2 =", round(1 - (e_gwr ** 2).sum() / tss, 4))
print("tr(S) =", round(np.trace(S), 2))
print("Moran residual =", round(moran(e_gwr), 4))

import pandas as pd
ref = pd.read_csv(ROOT / "results/tables/08_gwr_local.csv")
print("koefisien sama dengan proyek:", np.allclose(B[:, 1], ref.b_log_kepadatan, atol=1e-6))
```

Di titik ini kamu sudah membuat GWR tanpa pustaka khusus, dan hasilnya sama dengan `mgwr`.

### Signifikansi lokal

Menguji 514 wilayah sekaligus pasti menghasilkan sebagian "signifikan" karena kebetulan. mgwr mengoreksi alpha menjadi **0,0138** (batas |t| sekitar 2,47). Wilayah yang tidak lolos berwarna abu-abu di peta. [tercatat]

**Di proyek:** `scripts/model_gwr.py`.

---

## Bab 10. Memilih bandwidth: AICc

**Pertanyaan:** kenapa 300 tetangga?

| N             | Akibat                   | Istilah ML               |
| ------------- | ------------------------ | ------------------------ |
| Terlalu kecil | Ikut menghafal kebetulan | Variance tinggi, overfit |
| Terlalu besar | Perbedaan lokal hilang   | Bias tinggi, underfit    |

R² tidak bisa dipakai, karena cenderung naik saat N mengecil. Kita perlu nilai yang juga menghukum kerumitan:

$$
\mathrm{AICc} = \underbrace{n\ln(\hat\sigma^2)}_{\text{kecocokan}} + n\ln(2\pi) + \underbrace{n\,\frac{n+\mathrm{tr}(\mathbf S)}{n-2-\mathrm{tr}(\mathbf S)}}_{\text{penalti}}
$$

Semakin kecil semakin baik. $\mathrm{tr}(\mathbf S)$ adalah jumlah parameter **efektif**: OLS tepat 8, GWR 29,06. GWR punya 514 × 8 angka koefisien, tetapi tetangga memakai data yang hampir sama, jadi kebebasannya jauh lebih sedikit.

```python
def aicc(rss, tr, n=len(y)):
    return n * np.log(rss / n) + n * np.log(2 * np.pi) + n * (n + tr) / (n - 2 - tr)

print("OLS", round(aicc(rss, 8), 1))
for N in [50, 100, 200, 300, 400, 513]:
    _, S = gwr(N)
    e = y - S @ y
    print(N, "tr(S)", round(np.trace(S), 1), "AICc", round(aicc((e ** 2).sum(), np.trace(S)), 1))
```

Hasil: OLS 947,3. Dari N = 50 (1007,3) turun ke 300 (880,9), lalu naik ke 513 (908,7).

**Jujurlah tentang ini**

- Kurvanya datar antara N = 150 dan 350 (sekitar 881 sampai 884), jadi 300 bukan angka istimewa.
- 300 dari 514 berarti "lokal" di sini bersifat regional.
- N = 513 belum sama dengan OLS, karena bobot tetap turun menurut jarak. OLS tercapai ketika semua bobot 1.

**Latihan:** gambar kurva AICc terhadap N. Grafik ini dipakai di slide 10.

---

## Bab 11. Menguji pada daerah yang belum dilihat

**Pertanyaan:** GWR lebih cocok pada data latih. Apakah juga lebih baik menebak daerah baru?

**Kenapa bukan k-fold acak?** Kalau Sukoharjo ada di data latih dan Surakarta di data uji, model mendapat "contekan" dari tetangga dekat. Ini berisiko membuat hasil terlalu optimistis. Maka dunia dibagi menjadi **blok geografis**. [tercatat untuk blok, umum untuk analogi]

| Rancangan             | Cara membagi                                  |
| --------------------- | --------------------------------------------- |
| Pita bujur            | 5 pita barat ke timur                         |
| Pita lintang          | 5 pita utara ke selatan                       |
| Bujur + buffer 100 km | Data latih dalam 100 km dari blok uji dibuang |

**Aturan penting:** standardisasi dan bandwidth hanya boleh dihitung dari data latih. Kalau data uji ikut, itu *data leakage*. Karena itu proyek memilih N lagi di dalam data latih (validasi silang bersarang).

Versi sederhana (N dikunci 200, satu rancangan pita bujur). Hasil gabungannya kebetulan sama sampai tiga desimal dengan laporan (0,656 dan 0,651), tetapi prosedurnya berbeda: proyek memilih N sendiri di setiap fold.

```python
urut = np.argsort(lon)
pred_o, pred_g = np.empty(len(y)), np.empty(len(y))
raw = g[X].to_numpy()
for uji in np.array_split(urut, 5):
    latih = np.setdiff1d(urut, uji)
    mu, sd = raw[latih].mean(0), raw[latih].std(0)       # hanya dari data latih
    Dt = np.column_stack([np.ones(len(y)), (raw - mu) / sd])
    bo = np.linalg.lstsq(Dt[latih], y[latih], rcond=None)[0]
    pred_o[uji] = Dt[uji] @ bo
    for j in uji:
        wj, _ = bobot(haversine(j)[latih], 200)
        A = Dt[latih].T * wj
        pred_g[j] = Dt[j] @ np.linalg.solve(A @ Dt[latih], A @ y[latih])

rmse = lambda p: np.sqrt(((y - p) ** 2).mean())
print(f"RMSE OLS {rmse(pred_o):.3f} | GWR {rmse(pred_g):.3f}")
```

Hasil versi lengkap di proyek:

| Rancangan      | OLS   | GWR   | Perubahan RMSE |
| -------------- | ----- | ----- | -------------- |
| Pita bujur     | 0,656 | 0,651 | −0,71%        |
| Pita lintang   | 0,623 | 0,610 | −2,13%        |
| Bujur + buffer | 0,654 | 0,633 | −3,24%        |

**Kesimpulan yang jujur:** konsisten, tetapi kecil. GWR menang di 10 dari 15 fold dan kalah di blok paling timur. GWR lebih berguna untuk memahami perbedaan daerah daripada untuk menebak.

**Di proyek:** `scripts/spatial_cv.py`.

---

## Bab 12. Uji ketahanan dan keterbatasan

**Pertanyaan:** kalau pilihan kami diganti, apakah kesimpulan berubah?

| Pilihan yang diganti                          | Hasil                                      |
| --------------------------------------------- | ------------------------------------------ |
| Empat kebijakan alokasi dan *Protests* saja | AICc GWR selalu lebih rendah dari OLS      |
| KNN k = 6                                     | Moran residual 0,208 (OLS) dan 0,095 (GWR) |
| Negative Binomial                             | Arah ibu kota, RLS, dan kemiskinan sama    |

Ada yang **berubah**, dan harus disebut: efek negatif kepadatan tidak muncul pada *Protests* saja.

**Keterbatasan:** asosiasi, bukan sebab-akibat. ACLED bergantung pada liputan media. Jumlah mahasiswa dan akses internet tidak tersedia. Hasil dapat berubah kalau unit wilayah diganti (MAUP). Residual GWR masih berautokorelasi (0,079; p = 0,001).

---

## Rencana belajar 2 minggu

| Hari  | Materi                      | Target                    |
| ----- | --------------------------- | ------------------------- |
| 1-2   | pandas, Bab 1-2             | Mengaudit ACLED sendiri   |
| 3-4   | GeoPandas, CRS, Bab 3 dan 6 | Membuat satu peta         |
| 5     | Bab 4-5                     | Menjelaskan Y dan VIF     |
| 6-7   | Bab 7                       | Menghitung Moran's I      |
| 8-9   | Aljabar matriks, Bab 8      | Menurunkan OLS di kertas  |
| 10-11 | Bab 9                       | Membuat GWR sendiri       |
| 12    | Bab 10                      | Menggambar kurva AICc     |
| 13    | Bab 11-12                   | Menjelaskan validasi blok |
| 14    | Pertanyaan di bawah         | Menjawab tanpa catatan    |

Prasyarat: perkalian dan invers matriks, turunan, rata-rata dan varians, nilai p.

## Uji diri: jawab tanpa melihat

1. Kenapa nama kabupaten tidak dipakai untuk menentukan lokasi?
2. Kenapa laju, kenapa log, kenapa +1?
3. Apa beda bobot KNN dan bobot GWR di proyek ini?
4. Apa arti Moran's I residual 0,183?
5. Apa satu-satunya perbedaan rumus OLS dan GWR?
6. Kenapa R² tidak dipakai memilih N?
7. Apa arti tr(S) = 29?
8. Kenapa validasi memakai blok geografis?
9. Kenapa koefisien kepadatan OLS hampir nol?
10. Apa kelemahan terbesar hasil ini?

<details>
<summary>Jawaban singkat</summary>

1. Nama ACLED tidak membedakan kota dan kabupaten bernama sama.
2. Adil terhadap jumlah penduduk, mengurangi kemiringan, menampung nilai nol.
3. KNN k = 8 untuk Moran's I dan LISA. Kernel bisquare N = 300 untuk regresi lokal.
4. Kesalahan OLS masih mengelompok secara spasial.
5. Matriks bobot W_i.
6. R² cenderung naik ketika model makin rumit.
7. Model setara sekitar 29 parameter efektif.
8. Agar daerah uji tidak dibantu tetangga dekat di data latih.
9. Pengaruh positif di satu wilayah dan negatif di wilayah lain saling menutupi.
10. Contoh jawaban: keunggulan di luar sampel kecil, dan hasilnya asosiasi.

</details>
