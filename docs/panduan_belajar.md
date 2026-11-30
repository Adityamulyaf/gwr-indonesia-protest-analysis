# Panduan Belajar: Mengerjakan Proyek Ini dari Nol

**Cara membaca**

- Setiap bab berisi: pertanyaan yang dijawab, yang dipelajari, cara mengerjakan, alasan pilihan, dan letaknya di proyek.
- Bab 1 sampai 11 punya bagian **Tanya jawab** di akhir, berisi pertanyaan yang muncul saat belajar.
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

### Tanya jawab

**Apakah proyek ini memprediksi jumlah demo suatu kabupaten?**

Bukan itu tujuan utamanya. Tujuannya memahami faktor apa yang berkaitan dengan laju protes, dan apakah kaitannya berbeda antarwilayah. Model tetap menghasilkan tebakan $\hat y_i$, tetapi tebakan itu dipakai untuk menilai model (residual, RMSE, R²).

Tebakan dalam sampel untuk Surakarta, diubah kembali dari skala log:

$$
\widehat{\text{laju}} = e^{\hat y}-1, \qquad \widehat{\text{jumlah}} \approx \widehat{\text{laju}} \times \frac{P}{100.000}
$$

| | $y$ | Laju | Perkiraan jumlah protes |
| --- | --- | --- | --- |
| Asli | 1,887 | 5,60 | 33 |
| GWR | 1,198 | 2,31 | sekitar 14 |
| OLS | 0,899 | 1,46 | sekitar 9 |

Pengubahan balik ini kasar dan bisa bias, karena rata-rata di skala log tidak sama dengan rata-rata di skala asli. Model ini juga tidak meramalkan **masa depan**: datanya satu potong waktu, tanpa urutan waktu.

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

### Tanya jawab

**Apa maksud ambang `geo_precision` = 1?**

Kode ACLED untuk seberapa yakin letak kejadian. Ambang 1 berarti hanya kode 1 yang boleh masuk Y utama. Ini kode, bukan jarak dalam km.

| Kode | Artinya | Jumlah dari 4.661 | Masuk Y utama |
| --- | --- | --- | --- |
| 1 | Lokasi spesifik, misalnya kota atau desa | 4.582 | 4.526 |
| 2 | Sekitar lokasi atau bagian wilayah | 64 | 0 |
| 3 | Hanya wilayah luas, misalnya provinsi | 15 | 0 |

Kejadian berkode 3 tetap diberi satu titik koordinat. Kalau yang diketahui hanya "Jawa Timur" dan titiknya diletakkan di Surabaya, spatial join akan menghitungnya sebagai protes Surabaya, padahal belum tentu.

Presisi 1 adalah syarat perlu, tetapi belum cukup: 56 kejadian berkode 1 tetap tidak masuk karena label atau titiknya bermasalah. Presisi 1 juga bukan alamat persis, karena 347 kejadian Jakarta Pusat tercatat dengan lokasi yang sama.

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

### Tanya jawab

**Apa itu CRS dan dapat dari mana?**

CRS (*Coordinate Reference System*) adalah aturan membaca angka koordinat. Tanpa CRS, angka koordinat seperti "harga 50" tanpa tahu rupiah atau dolar. EPSG adalah daftar nomor baku CRS, bisa dicari di [epsg.io](https://epsg.io).

| CRS | Satuan | Titik Surakarta di ACLED | Dipakai untuk |
| --- | --- | --- | --- |
| EPSG:4326 | derajat (bujur, lintang) | (110,832; −7,5561) | Posisi, spatial join, peta |
| EPSG:6933 | meter | (10.693.767; −961.239) | Luas, titik wakil, KNN |

- Batas BIG sudah membawa CRS 4326. CSV ACLED hanya angka, jadi kita yang memberi tahu: `crs="EPSG:4326"`.
- 6933 kita pilih karena menjaga luas. Mengubahnya cukup `.to_crs(6933)`, dan tempatnya tetap sama.
- Urutannya selalu (bujur, lintang). Kedua data yang digabung harus ber-CRS sama.

```python
kota = g[g.bps_kabkota == "3372"]
print("luas dalam derajat persegi:", round(kota.area.iloc[0], 4))             # tidak bermakna
print("luas dalam km2:", round(kota.to_crs(6933).area.iloc[0] / 1e6, 1))      # 46,7
```

**Apa isi data BIG?**

Batas wilayah resmi, bukan data protes atau ekonomi. Mentahnya 548 bentuk. Setiap bentuk punya keterangan (nama, provinsi, kode PUM, luas) dan geometri berupa titik-titik batas. Sebanyak 520 bentuk digabung menjadi 514 wilayah, dan 28 dipisahkan karena identitasnya belum pasti. Kode BPS di data mentah kosong, jadi dicocokkan lewat kode PUM: `33.72` menjadi `3372`.

**Satu MultiPolygon itu satu kabupaten/kota?**

Ya, setelah diolah: 1 baris = 1 kabupaten/kota = 1 MultiPolygon. MultiPolygon adalah kumpulan Polygon yang dianggap satu wilayah, misalnya kabupaten berpulau-pulau. Dari 514 wilayah, 264 punya lebih dari satu bagian. Di data mentah, satu kabupaten bisa terpecah menjadi beberapa bentuk.

**Apa maksud empat kebijakan?**

Setiap kejadian punya dua petunjuk: titik dan label. Empat kebijakan adalah empat tingkat kelonggaran menerima kejadian. Tiap tingkat menerima semua dari tingkat sebelumnya.

| Tingkat | Tambahan yang diterima | Contoh | Tambahan | Total |
| --- | --- | --- | --- | --- |
| `conservative` | Titik dan label cocok tanpa keraguan | Makassar, hanya ada satu | | 3.343 |
| `ambiguity_resolved` | Label ambigu diselesaikan oleh titik | "Bandung": 85 ke Kota, 8 ke Kabupaten | 836 | 4.179 |
| **`enhanced`** | Alias terverifikasi | "Central Jakarta" = Jakarta Pusat | 347 | **4.526** |
| `permissive` | Yang meragukan | Presisi 2 atau 3 (74), label tidak dikenali (29), label bertentangan (7), label ambigu (1) | 111 | 4.637 |
| Tidak diterima | | "Jakarta - Unspecified" (18), di luar poligon (6) | 24 | 4.661 |

Dua tingkat pertama membuat Jakarta Pusat nol protes. `permissive` menerima lokasi yang kurang pasti. `enhanced` berada di antaranya.

Kelemahannya, alias yang diverifikasi hanya Jakarta Pusat. Nama Inggris lain, misalnya "North Central Timor", masih masuk kelompok meragukan.

**Kenapa ACLED dan BPS harus disinkronkan?**

Supaya Y dan X di setiap baris berasal dari wilayah yang sama. Kalau protes Kota Bandung dipasangkan dengan RLS Kabupaten Bandung, model belajar hubungan yang salah tanpa ada pesan error.

```text
ACLED (titik) --jatuh di poligon--> BIG (bentuk + kode BPS) --kode sama--> BPS (X)
                                                            --kode sama--> Dukcapil (penduduk)
```

BIG menjadi jembatan: titik ACLED tidak punya kode BPS, tetapi poligonnya punya. Nama tidak dipakai karena bahasanya bisa berbeda (Central Jakarta), bisa dipakai dua wilayah (Bandung), bisa berubah (North Mamuju menjadi Pasangkayu), dan ejaannya bisa berbeda.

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

### Tanya jawab

**Apa arti simbol-simbolnya?**

| Simbol | Artinya | Surakarta | Nama kolom |
| --- | --- | --- | --- |
| $i$ | Penanda wilayah, 1 sampai 514 | Surakarta | |
| $Y_i$ (besar) | Jumlah kejadian protes | 33 | `y` |
| $P_i$ | Jumlah penduduk | 589.242 | `penduduk` |
| $\text{laju}_i$ | Kejadian per 100 ribu penduduk | 5,60 | `laju_per_100rb` |
| $y_i$ (kecil) | Target model | 1,887 | `log_laju` |

Hati-hati: kolom bernama `y` berisi $Y_i$ besar. Target model ada di `log_laju`.

**Apa maksud laju?**

Jumlah protes dibandingkan jumlah penduduk. Contoh buatan:

| | Kota A | Kota B |
| --- | --- | --- |
| Jumlah protes | 50 | 20 |
| Penduduk | 5.000.000 | 200.000 |
| Laju per 100 ribu | 1 | **10** |

Laju di sini bukan kecepatan, bukan per tahun (periodenya sekitar 13 bulan), bukan jumlah peserta, dan bukan peluang seseorang ikut protes. Di wilayah berpenduduk 25 ribu, satu kejadian saja sudah menghasilkan laju 4.

**Kenapa ln?**

Karena laju sangat timpang, dan OLS mengkuadratkan kesalahan. Wilayah yang meleset 20 menyumbang 400, sedangkan yang meleset 1 hanya menyumbang 1. Logaritma merapatkan angka besar tanpa mengubah urutan:

| Laju | $\ln(1+\text{laju})$ |
| --- | --- |
| 0 | 0 |
| 0,76 (median) | 0,57 |
| 2,04 (rata-rata) | 1,11 |
| 5,60 (Surakarta) | 1,89 |
| 32,82 (Jakarta Pusat) | 3,52 |

Sebelumnya Jakarta Pusat 43 kali median, sesudahnya sekitar 6 kali. Kemencengan turun dari 3,79 menjadi 1,11, jadi masih miring.

**Kenapa ditambah 1?**

$$
\ln(0) \text{ tidak terdefinisi}, \qquad \ln(1+0) = \ln(1) = 0
$$

Ada 108 wilayah bernilai nol. Dengan tambah 1, nol tetap nol dan wilayahnya tidak dibuang. Angka 1 adalah pilihan, dan hasil bisa sedikit berubah kalau diganti.

**Kalau protesnya 0, apakah bisa dibagi penduduk?**

Bisa. Nol dibagi angka selain nol hasilnya nol. Yang tidak boleh adalah dibagi nol.

$$
\frac{0}{96.812} = 0 \;\text{ (boleh)}, \qquad \frac{96.812}{0} \;\text{ (tidak terdefinisi)}
$$

Untuk Kab. Simeulue dengan 0 protes:

$$
\text{laju} = \frac{100.000 \times 0}{96.812} = 0, \qquad y = \ln(1+0) = 0
$$

Penduduk terkecil adalah Kab. Supiori (27.965), jadi tidak ada pembagian dengan nol. Nilai 0 berarti tidak ada kejadian yang tercatat dan teralokasi, belum tentu tidak ada protes.

**Apa itu Poisson?**

Distribusi untuk data jumlah kejadian (0, 1, 2, ...). Regresi Poisson menebak jumlah itu dari X, dengan syarat:

$$
\text{varians} = \text{rata-rata}
$$

Data kita jauh lebih menyebar: rata-rata 8,8 dan varians 436,7, sebelum X dan penduduk diperhitungkan.

**10,21 dari mana?**

Dari dispersi Pearson, yaitu seberapa besar penyimpangan data dibanding yang diizinkan Poisson.

$$
\text{dispersi} = \frac{1}{n-p}\sum_{i=1}^{n}\frac{(Y_i-\hat\mu_i)^2}{\hat\mu_i}
$$

$\hat\mu_i$ adalah jumlah protes tebakan Poisson, $n = 514$ wilayah, dan $p = 8$ parameter (7 X dan intersep).

Langkah 1: jalankan regresi Poisson dengan 7 X dan *offset* $\ln(P_i)$.

Langkah 2: hitung penyimpangan tiap wilayah. Surakarta, asli 33 dan tebakan 11,14:

$$
\frac{(33-11{,}14)^2}{11{,}14} \approx 42{,}9
$$

Langkah 3: jumlahkan semua wilayah, hasilnya 5.168,3.

Langkah 4: bagi derajat bebas.

$$
\frac{5.168{,}3}{514-8} = \frac{5.168{,}3}{506} = 10{,}21
$$

| Dispersi | Artinya |
| --- | --- |
| Sekitar 1 | Poisson cocok |
| Jauh di atas 1 | Overdispersi, galat baku Poisson terlalu kecil |
| Di bawah 1 | Data kurang menyebar |

Jakarta Pusat menyumbang paling besar (1.132,5). Kalau sumbangannya dikeluarkan dari jumlahan, dispersinya masih sekitar 8 (hitungan kasar, model tidak dijalankan ulang). Tanpa X, dispersinya 33,37. Kodenya ada di akhir Bab 5, karena memerlukan X. Nilai proyek ada di `results/tables/05_dispersion.csv`.

**Kalau diringkas satu paragraf, kenapa Poisson tidak cocok?**

Poisson tidak cocok karena dispersinya sangat besar, yaitu 10,21, padahal idealnya sekitar 1. Poisson mensyaratkan varians sama dengan rata-rata, sedangkan jumlah protes kita menyebar sekitar 10 kali lebih besar dari yang diizinkan, bahkan setelah 7 X dan jumlah penduduk diperhitungkan. Akibatnya galat baku Poisson terlalu kecil, sehingga variabel bisa terlihat signifikan padahal belum tentu. Karena itu kami memakai ln(1 + laju) untuk OLS dan GWR, lalu memakai Negative Binomial sebagai uji ketahanan.

Yang terlalu besar adalah **sebarannya**, bukan jumlah protesnya. Data dengan angka besar tetap bisa cocok dengan Poisson kalau variansnya sebanding dengan rata-ratanya.

**Varians itu apa dan dipengaruhi apa?**

Varians mengukur seberapa jauh data menyebar dari rata-ratanya:

$$
s^2 = \frac{1}{n-1}\sum_{i=1}^{n}(Y_i-\bar Y)^2
$$

Contoh buatan, keduanya punya rata-rata 5:

| Data | Selisih dari rata-rata | Dikuadratkan | Jumlah | Varians (dibagi $3-1$) |
| --- | --- | --- | --- | --- |
| 4, 5, 6 | −1, 0, 1 | 1, 0, 1 | 2 | 1 |
| 0, 0, 15 | −5, −5, 10 | 25, 25, 100 | 150 | 75 |

Yang memengaruhi:

- **Jarak dari rata-rata.** Makin jauh, makin besar.
- **Nilai ekstrem.** Selisihnya dikuadratkan, jadi satu nilai yang sangat jauh berpengaruh besar.
- **Satuan.** Kalau semua angka dikali 10, variansnya dikali 100.

Menambah angka yang sama ke semua data tidak mengubah varians. Jumlah data juga tidak otomatis memperbesarnya, karena sudah dibagi $n-1$.

Di data kita, rata-rata 8,8 dan varians 436,7 (simpangan baku $\sqrt{436{,}7} \approx 20{,}9$). Jakarta Pusat sendiri menyumbang sekitar 51% dari jumlah kuadrat selisih:

$$
\frac{(347-8{,}8)^2}{436{,}7 \times 513} \approx 0{,}51
$$

Kalau Jakarta Pusat dikeluarkan, variansnya 213,7 dengan rata-rata 8,1, jadi masih jauh lebih besar dari rata-ratanya. Perbandingan ini belum memperhitungkan X dan penduduk. Yang sudah memperhitungkannya adalah dispersi 10,21.

**Kenapa Jakarta Pusat menyumbang 51%? Selisih apa?**

Selisih antara jumlah protes wilayah itu dan rata-rata 514 wilayah (8,8). Selisih ini dikuadratkan, lalu dijumlahkan untuk semua wilayah. Totalnya sekitar 224.011.

| Wilayah | Protes | Selisih dari 8,8 | Selisih kuadrat | Porsi dari total |
| --- | --- | --- | --- | --- |
| Kota Adm. Jakarta Pusat | 347 | 338,2 | 114.375,6 | 51,06% |
| Kota Makassar | 130 | 121,2 | 14.688,1 | 6,56% |
| Kota Adm. Jakarta Selatan | 124 | 115,2 | 13.269,8 | 5,92% |
| Kab. Simeulue | 0 | −8,8 | 77,5 | 0,03% |
| Kota Surakarta | 33 | 24,2 | 585,4 | 0,26% |

$$
rac{(347-8{,}8)^2}{224.011} pprox 0{,}51
$$

Jakarta Pusat hanya 1 dari 514 wilayah dan memuat sekitar 7,7% kejadian (347 dari 4.526), tetapi porsinya 51% karena selisihnya dikuadratkan. Selisih yang 10 kali lebih besar berpengaruh 100 kali lebih besar.

**8,8 dari mana?**

Rata-rata jumlah protes per kabupaten/kota, yaitu total kejadian dibagi jumlah wilayah:

$$
\bar Y = \frac{\sum_i Y_i}{n} = \frac{4.526}{514} \approx 8{,}805
$$

108 wilayah bernilai nol ikut dihitung. Mediannya hanya 3, karena beberapa wilayah yang sangat tinggi menarik rata-rata ke atas. Angka ini adalah jumlah kejadian, berbeda dari rata-rata laju (2,04 per 100 ribu).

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

Kalau dua X hampir sama, model bingung membagi pengaruhnya. VIF (*Variance Inflation Factor*, faktor inflasi varians) mengukurnya: regresikan satu X terhadap X lain, lalu $\mathrm{VIF} = 1/(1-R^2)$. Nilai 1 berarti bebas, ambang yang dipakai di sini adalah 5.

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

### Tanya jawab

**Data X diambil dari mana?**

Lengkapnya di [sumber_data.md](sumber_data.md). Lima dari tujuh X berasal dari BPS WebAPI: `p_miskin` (tabel 621), `tpt` (2824), `rls` (415), `log_pengeluaran` (416), dan `p_muda` (2790). `log_kepadatan` dari Dukcapil dan BIG, `ibukota_prov` dari daftar kelompok.

**Bagaimana tahu nomor tabel BPS?**

Lewat katalog API: topik, lalu nomor tabel, lalu kode tahun, lalu data. Awalan alamatnya `https://webapi.bps.go.id/v1/api/list/`, akhirannya `/key/{kunci}/`.

| Mau tahu | Bagian tengah alamat | Contoh hasil |
| --- | --- | --- |
| Topik | `model/subject/lang/ind/domain/0000` | 23 = Kemiskinan dan Ketimpangan |
| Tabel dalam topik | `model/var/lang/ind/domain/0000/subject/23` | 621 = Persentase Penduduk Miskin |
| Kode tahun | `model/th/lang/ind/domain/0000/var/621` | 124 = 2024 (kode + 1900) |
| Kategori | `model/turvar/lang/ind/domain/0000/var/2824` | 585 = Jumlah |
| Wilayah | `model/vervar/lang/ind/domain/0000/var/621` | 1101 = Simeulue |
| Data | `model/data/lang/ind/domain/0000/var/621/th/124` | Semua angka |

Katalog berisi 10 baris per halaman. Tambahkan `/page/2` sebelum `/key/` untuk halaman berikutnya. Angka ada di `datacontent`, dengan kunci gabungan:

```text
3372    621     0          124     0            -> 8,31 (kemiskinan Surakarta 2024)
wilayah tabel   kategori   tahun   turunan tahun
```

**Kunci API itu apa?**

Kode rahasia yang dipakai BPS untuk mengenali peminta data, seperti kartu anggota perpustakaan. Daftar gratis di [webapi.bps.go.id/developer](https://webapi.bps.go.id/developer/), lalu simpan di `.env` sebagai `BPS_API_KEY=...`. Di alamat, yang ditulis adalah kodenya, bukan tulisan `BPS_API_KEY`. Jangan dibagikan atau diunggah ke GitHub.

**Kode dispersi Poisson (lanjutan Bab 4)**

```python
import statsmodels.api as sm

pois = sm.GLM(g.y.to_numpy(), D, family=sm.families.Poisson(),
              offset=np.log(g.penduduk.to_numpy())).fit()
bagian = (g.y.to_numpy() - pois.mu) ** 2 / pois.mu
print("jumlah penyimpangan", round(bagian.sum(), 1))
print("dispersi", round(bagian.sum() / (len(g) - 8), 2))
```

**Multikolinearitas dan VIF itu apa, buat apa?**

Multikolinearitas adalah keadaan ketika satu X bisa ditebak dari X lain, jadi informasinya tumpang tindih. Contohnya memasukkan tinggi badan dalam cm dan dalam inci sekaligus: model tidak tahu pengaruhnya milik yang mana.

Akibatnya koefisien tidak stabil dan galat bakunya membesar, sehingga variabel yang berpengaruh bisa terlihat tidak signifikan. Tebakan y-nya sendiri bisa tetap baik. Jadi masalah utamanya ada pada penafsiran koefisien, padahal itu tujuan kita.

VIF (*Variance Inflation Factor*) mengukurnya. Untuk setiap X, regresikan X itu terhadap enam X lainnya, ambil R²-nya, lalu hitung:

$$
\mathrm{VIF}_k = \frac{1}{1-R_k^2}
$$

| $R_k^2$ | VIF | Artinya |
| --- | --- | --- |
| 0 | 1 | Tidak bisa ditebak dari X lain |
| 0,5 | 2 | Setengah variasinya bisa ditebak |
| 0,8 | 5 | Ambang yang dipakai di sini |
| 0,9 | 10 | Tumpang tindih kuat |
| 1 | tak hingga | Salinan sempurna, OLS tidak punya solusi tunggal |

VIF tertinggi kita adalah `log_pengeluaran`:

$$
R^2 = 1-\frac{1}{3{,}93} \approx 0{,}746, \qquad \sqrt{3{,}93} \approx 1{,}98
$$

Artinya sekitar 74,6% variasinya bisa dijelaskan enam X lain, dan galat bakunya sekitar 2 kali lebih besar dibanding kalau tidak tumpang tindih. Masih di bawah ambang 5, tetapi bukan berarti tanpa tumpang tindih. Ambang 5 adalah kebiasaan, ada juga yang memakai 10.

VIF hanya membandingkan X dengan X lain. Y tidak ikut, jadi VIF tidak mengukur apakah X berpengaruh. VIF ini juga global. Pada GWR, kolinearitas bisa berbeda tiap wilayah, dan bilangan kondisi lokal maksimum kita 7,11 (tidak ada yang di atas 30).

**R² itu apa?**

Porsi variasi yang dijelaskan model, dibanding menebak semua data dengan rata-ratanya:

$$
R^2 = 1-\frac{\mathrm{RSS}}{\mathrm{TSS}}, \qquad \mathrm{RSS}=\sum_i(y_i-\hat y_i)^2, \qquad \mathrm{TSS}=\sum_i(y_i-\bar y)^2
$$

Contoh buatan dengan x = 1, 2, 3 dan rata-rata y = 3. Garis OLS-nya $\hat y = -2 + 2{,}5x$:

| x | y asli | Tebakan OLS | (asli − tebakan)² | (asli − rata-rata)² |
| --- | --- | --- | --- | --- |
| 1 | 1 | 0,5 | 0,25 | 4 |
| 2 | 2 | 3 | 1 | 1 |
| 3 | 6 | 5,5 | 0,25 | 9 |
| Jumlah | | | RSS = 1,5 | TSS = 14 |

$$
R^2 = 1-\frac{1{,}5}{14} \approx 0{,}893
$$

Pada model kita TSS = 274,2:

$$
R^2_{\mathrm{OLS}} = 1-\frac{183{,}4}{274{,}2} \approx 0{,}331, \qquad R^2_{\mathrm{GWR}} = 1-\frac{147{,}5}{274{,}2} \approx 0{,}462
$$

Pada data latih, R² OLS dengan intersep antara 0 dan 1. Di luar sampel R² bisa negatif, artinya lebih buruk daripada menebak rata-rata. R² tinggi tidak membuktikan sebab-akibat, dan cenderung naik saat model makin rumit, jadi kita juga memakai R² terkoreksi dan AICc.

R² pada VIF memakai rumus yang sama, tetapi yang ditebak adalah satu X dari X lain, bukan y. R² model tinggi berarti cocok, sedangkan R² pada VIF tinggi berarti tumpang tindih.

**R² pada VIF itu apa?**

$R_k^2$ adalah R² dari regresi **satu X terhadap enam X lainnya**. Y (laju protes) tidak ikut. Untuk pengeluaran, yang ditebak adalah pengeluaran, penebaknya enam X lain:

$$
\text{pengeluaran}_i = a_0 + a_1\,\text{kepadatan}_i + a_2\,\text{ibu kota}_i + a_3\,\text{miskin}_i + a_4\,\text{TPT}_i + a_5\,\text{RLS}_i + a_6\,\text{pemuda}_i + u_i
$$

R² regresi itu 0,746, lalu dimasukkan ke rumus VIF:

$$
\mathrm{VIF} = \frac{1}{1-0{,}7455} \approx 3{,}93
$$

Regresi seperti ini dilakukan tujuh kali, sekali untuk tiap X:

| X yang ditebak | $R_k^2$ | VIF | Galat baku membesar ($\sqrt{\mathrm{VIF}}$) |
| --- | --- | --- | --- |
| `log_pengeluaran` (Pengeluaran) | 0,746 | 3,93 | 1,98 kali |
| `p_miskin` (Kemiskinan) | 0,556 | 2,25 | 1,50 kali |
| `rls` (RLS) | 0,547 | 2,21 | 1,49 kali |
| `log_kepadatan` (Kepadatan) | 0,478 | 1,92 | 1,38 kali |
| `tpt` (TPT) | 0,331 | 1,49 | 1,22 kali |
| `p_muda` (Penduduk muda) | 0,237 | 1,31 | 1,14 kali |
| `ibukota_prov` (Ibu kota) | 0,199 | 1,25 | 1,12 kali |

Nama *Variance Inflation Factor* (faktor inflasi varians) berasal dari kolom VIF: berapa kali **varians koefisien** membesar karena X tumpang tindih. VIF 3,93 berarti varians koefisiennya 3,93 kali lebih besar, dan galat bakunya (akar varians) 1,98 kali lebih besar. Varians di sini adalah varians koefisien, bukan varians jumlah protes di Bab 4.

| | Yang ditebak | Penebak | Kalau R² tinggi |
| --- | --- | --- | --- |
| R² model | y (log-laju) | 7 X | Model cocok |
| R² VIF | Satu X | 6 X lain | Tumpang tindih |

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

### Tanya jawab

**Bagaimana peta bisa berwarna?**

Seperti buku mewarnai: geometri adalah garisnya, data menentukan warnanya.

Langkah 1: satu baris = satu wilayah, dengan kolom angka dan `geometry`.

Langkah 2: angka diubah ke skala 0 sampai 1. Untuk Surakarta, nilai terkecil 0 dan terbesar 3,521:

$$
\frac{1{,}887-0}{3{,}521-0} \approx 0{,}54
$$

Langkah 3: angka 0,54 dicari warnanya di *colormap*.

Langkah 4: poligon diisi warna itu, lalu diulang untuk 514 wilayah.

Langkah 2 sampai 4 dikerjakan otomatis oleh `column=` dan `cmap=` di GeoPandas.

| Alat | Tugas |
| --- | --- |
| Batas BIG | Bentuk wilayah |
| pandas | Menggabungkan angka lewat kode BPS |
| GeoPandas | Membaca bentuk dan menggambar |
| Matplotlib | Gradasi, legenda, simpan PNG |
| `esda` / `mgwr` | Menghitung LISA / koefisien, bukan menggambar |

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

### Tanya jawab

**Selain Moran dan LISA ada apa lagi?**

| Ukuran | Jenis | Menjawab |
| --- | --- | --- |
| Geary's C | Global | Seperti Moran, dihitung dari selisih antartetangga. Sekitar 1 acak, di bawah 1 mengelompok |
| Getis-Ord General G | Global | Yang mengelompok nilai tinggi atau rendah? |
| Join count | Global | Apakah kategori ya/tidak mengelompok? |
| Semivariogram | Global | Sampai jarak berapa kemiripan bertahan? |
| Getis-Ord Gi\* | Lokal | Di mana *hot spot* dan *cold spot*? |
| Local Geary | Lokal | Di mana wilayah yang mirip atau berbeda dari tetangganya? |

LISA sebenarnya nama keluarga ukuran lokal. Yang kita pakai adalah Local Moran. Alasannya [umum]: berpasangan dengan Moran's I, cocok untuk data kontinu, dan menunjukkan wilayah yang berbeda dari tetangganya (tinggi-rendah dan rendah-tinggi).

Moran dan LISA mendeteksi pola, sedangkan OLS dan GWR memodelkan hubungan X dan Y. Alternatif GWR adalah SAR, SEM, atau Multiscale GWR.

**Versi paling mudah: siswa di kelas**

Bayangkan siswa duduk di kelas, dan kita tahu nilai ujiannya.

- **Moran's I** bertanya: apakah siswa yang duduk berdekatan nilainya mirip? Jawabannya satu angka untuk seluruh kelas.
- **LISA** bertanya: di kursi mana kelompoknya? Jawabannya satu label untuk tiap siswa.

| Label LISA | Saya | Teman di sekitar |
| --- | --- | --- |
| Tinggi-tinggi | nilai tinggi | nilainya tinggi juga |
| Rendah-rendah | nilai rendah | nilainya rendah juga |
| Tinggi-rendah | nilai tinggi | nilainya rendah |
| Rendah-tinggi | nilai rendah | nilainya tinggi |
| Tidak signifikan | | polanya belum cukup kuat |

Nilai p: suruh semua siswa bertukar kursi secara acak 999 kali. Kalau kursi acak tidak pernah sekelompok itu, pengelompokan aslinya sulit disebut kebetulan.

Ganti siswa menjadi kabupaten/kota, nilai ujian menjadi laju protes (log), dan teman sekitar menjadi 8 wilayah terdekat. Itulah Bab 7.

**Nilai p dan 999 pengacakan itu maksudnya apa?**

Pertanyaannya: kalau letak sebenarnya tidak berpengaruh, seberapa sering kita tetap mendapat angka setinggi 0,154 hanya karena kebetulan?

1. Simpan Moran's I asli: 0,154.
2. Kocok nilai log-laju ke 514 wilayah secara acak. Nilainya tetap, letaknya yang berubah. Misalnya nilai Sorong pindah ke Kediri.
3. Hitung Moran's I dari letak acak itu.
4. Ulangi 999 kali, lalu hitung berapa kali hasilnya mencapai 0,154 atau lebih.

Hasilnya 0 kali. Hasil acak hanya antara −0,061 dan 0,057.

$$
p = \frac{\text{berapa kali hasil acak} \ge \text{asli} + 1}{999+1} = \frac{0+1}{1000} = 0{,}001
$$

Angka +1 mewakili susunan aslinya sendiri. Makin kecil p, makin sulit pola itu dijelaskan hanya oleh kebetulan. Batas yang lazim adalah 0,05. Nilai p bukan peluang bahwa polanya kebetulan, dan tidak mengukur seberapa kuat polanya (itu tugas nilai I).

**Apa maksud "sulit disebut kebetulan"?**

Ya, artinya ada bukti kuat bahwa polanya memang ada: wilayah berdekatan cenderung punya laju protes yang mirip. Kata "sulit" dipakai karena statistik memberi bukti, bukan kepastian 100%.

Hasil ini memberi tahu **ada** pola, tetapi bukan **kenapa** polanya ada. Penyebabnya bisa kondisi wilayah yang mirip, aksi yang menular, isu yang sama, atau cara data dicatat.

Kalau p besar, kesimpulannya "belum ada cukup bukti pola", bukan "terbukti tidak ada pola".

**Cara membaca label LISA (tinggi-tinggi, tinggi-rendah, dan seterusnya)**

Kata **pertama** adalah wilayah itu sendiri, kata **kedua** adalah rata-rata 8 tetangganya. "Tinggi" berarti di atas rata-rata nasional log-laju (0,772), "rendah" berarti di bawahnya.

| Label | Wilayah itu | Tetangganya | Warna di peta | Jumlah | Artinya |
| --- | --- | --- | --- | --- | --- |
| Tinggi-tinggi | tinggi | tinggi | Merah | 37 | Kelompok laju tinggi |
| Rendah-rendah | rendah | rendah | Biru | 34 | Kelompok laju rendah |
| Tinggi-rendah | tinggi | rendah | Oranye | 12 | Tinggi sendirian di antara yang rendah |
| Rendah-tinggi | rendah | tinggi | Biru muda | 16 | Rendah sendirian di antara yang tinggi |
| Tidak signifikan | | | Abu-abu | 415 | Belum cukup bukti (p LISA ≥ 0,05) |

Dua label pertama adalah kelompok, dua berikutnya adalah wilayah yang berbeda dari sekitarnya. "Tinggi" dan "rendah" dibandingkan dengan rata-rata, jadi tinggi belum tentu banyak jumlah kejadiannya.

**Setelah tahu ada pengelompokan, lalu apa?**

Pengelompokan adalah petunjuk untuk langkah berikutnya. Label LISA tidak dimasukkan ke OLS atau GWR.

| Akibat | Langkah berikutnya | Bab |
| --- | --- | --- |
| Data antarwilayah mungkin tidak saling bebas | Jalankan OLS, lalu cek apakah residualnya masih berpola | 8 |
| Residual OLS masih berpola (0,183) | Coba model spasial, GWR, lalu cek residualnya (0,079) | 9 |
| Tetangga mirip, jadi bisa "membocorkan" jawaban | Validasi silang memakai blok geografis, bukan acak | 11 |
| Klaster tinggi ada di Papua, Maluku, dan Sulawesi | Bahan pembahasan: kenapa di sana? | 12 |

Pengelompokan Y sendiri belum berarti OLS gagal. Kalau X juga mengelompok dan bisa menjelaskannya, residual OLS akan acak. Karena itu residualnya harus diperiksa.

**Penjelasan Bab 7 dari nol**

Pertanyaannya satu: apakah wilayah yang berdekatan punya nilai yang mirip? Langkahnya tentukan tetangga, hitung kemiripan (Moran's I), cek apakah itu kebetulan (nilai p), lalu cari letaknya (LISA).

*Langkah 1, tetangga.* Empat kota berjajar, tetangganya yang bersebelahan:

```text
A --- B --- C --- D
```

Pada data asli, tetangga setiap wilayah adalah 8 wilayah terdekat (KNN k = 8). Contoh tetangga Kota Sorong: Kab. Sorong, Sorong Selatan, Tambrauw, Maybrat, Raja Ampat, Pegunungan Arfak, Manokwari, dan Teluk Bintuni.

*Langkah 2, Moran's I.* Nilai A = 10, B = 8, C = 2, D = 0, dengan rata-rata 5:

| Kota | Nilai | $z$ (nilai − 5) | Rata-rata $z$ tetangga | $z$ × tetangga | $z^2$ |
| --- | --- | --- | --- | --- | --- |
| A | 10 | 5 | 3 (B) | 15 | 25 |
| B | 8 | 3 | 1 (A dan C) | 3 | 9 |
| C | 2 | −3 | −1 (B dan D) | 3 | 9 |
| D | 0 | −5 | −3 (C) | 15 | 25 |
| Jumlah | | | | 36 | 68 |

$$
I = \frac{36}{68} \approx 0{,}53
$$

Hasil kali positif berarti saya dan tetangga sama-sama di atas atau sama-sama di bawah rata-rata. Kalau nilainya diselang-seling menjadi 10, 0, 8, 2:

$$
I = \frac{-66}{68} \approx -0{,}97
$$

Angkanya sama, yang berubah hanya letaknya.

*Langkah 3, nilai p.* Acak letak nilainya berkali-kali. Pada empat kota ada 24 susunan, dan hanya 2 yang menghasilkan $I \ge 0{,}53$, jadi $p = 2/24 \approx 0{,}083$. Pada data kita, 999 pengacakan hanya menghasilkan I antara −0,061 dan 0,057, sedangkan nilai aslinya 0,154. Tidak ada hasil acak yang menyamainya:

$$
p = \frac{0+1}{999+1} = 0{,}001
$$

*Langkah 4, LISA.* Bandingkan nilai tiap wilayah dan rata-rata tetangganya dengan rata-rata nasional log-laju (0,772):

| Wilayah | Nilai | Rata-rata tetangga | Kategori |
| --- | --- | --- | --- |
| Kota Sorong | 3,24 (tinggi) | 2,10 (tinggi) | Tinggi-tinggi |
| Kab. Kuantan Singingi | 0,00 (rendah) | 0,03 (rendah) | Rendah-rendah |
| Kota Palangkaraya | 2,64 (tinggi) | 0,20 (rendah) | Tinggi-rendah |
| Kab. Halmahera Tengah | 0,00 (rendah) | 1,91 (tinggi) | Rendah-tinggi |
| Jakarta Pusat | 3,52 (tertinggi) | 0,73 (dekat rata-rata) | Tidak signifikan |

Jakarta Pusat punya nilai tertinggi, tetapi bukan klaster, karena LISA menilai wilayah **bersama tetangganya**. Kategori hanya diberikan kalau p LISA di bawah 0,05, sehingga 415 wilayah lainnya masuk "tidak signifikan".

| | Moran's I | LISA |
| --- | --- | --- |
| Menjawab | Apakah ada pengelompokan? | Di mana? |
| Hasil | Satu angka | Satu kategori tiap wilayah |

```python
def moran_kecil(v):
    z = np.array(v, float) - np.mean(v)
    tetangga = [[1], [0, 2], [1, 3], [2]]
    return sum(z[k] * z[tetangga[k]].mean() for k in range(4)) / (z ** 2).sum()

print("mengelompok  :", round(moran_kecil([10, 8, 2, 0]), 2))
print("selang-seling:", round(moran_kecil([10, 0, 8, 2]), 2))
```

**Apakah Moran's I dan LISA bagian dari prosedur GWR?**

Bukan. Keduanya alat pemeriksaan (diagnostik) di sekitar model. GWR tetap bisa dihitung tanpa keduanya, dan hasil Moran's I maupun LISA tidak masuk ke rumus GWR.

| Tahap | Alat | Bagian rumus GWR? |
| --- | --- | --- |
| Melihat pola Y | Moran's I, LISA (Bab 7) | Bukan |
| Memeriksa residual OLS | Moran's I (Bab 8) | Bukan |
| Jarak, kernel, bandwidth AICc, regresi lokal | Bab 9 dan 10 | **Ya** |
| Memeriksa residual GWR | Moran's I | Bukan |

Pemeriksaan ini lazim dilakukan karena membantu menjawab apakah model spasial layak dicoba, dan apakah pola spasialnya berkurang sesudahnya.

Moran's I mengukur **autokorelasi** (nilai yang berdekatan mirip), sedangkan GWR menangani **heterogenitas** (pengaruh X berbeda antarwilayah). Keduanya bisa berkaitan, tetapi tidak sama. Autokorelasi Y atau residual tidak otomatis membuktikan GWR diperlukan. Model yang langsung menangani ketergantungan antartetangga adalah SAR (*Spatial Lag*) dan SEM (*Spatial Error*). Bukti yang lebih langsung untuk heterogenitas adalah perbandingan AICc OLS dan GWR serta uji variasi koefisien (Monte Carlo).

**Apakah KNN butuh centroid?**

KNN butuh **satu titik per wilayah** supaya jarak bisa dihitung, tetapi titiknya tidak harus centroid. Proyek memakai *representative point*, yaitu titik yang pasti berada di dalam wilayah.

| | Centroid | Representative point (dipakai) |
| --- | --- | --- |
| Arti | Titik pusat luas | Titik yang dijamin di dalam poligon |
| Kelemahan | Bisa jatuh di laut atau wilayah lain | Belum tentu di tengah |
| Jatuh di luar wilayahnya | 36 dari 514 | 0 dari 514 |

Contoh yang centroid-nya jatuh di luar: Nias Selatan, Kepulauan Mentawai, dan Bintan.

Langkahnya: ubah ke EPSG:6933, ambil representative point, hitung jarak lurus, lalu ambil 8 wilayah terdekat (`src/protest_analysis/spatial/weights.py`). GWR memakai titik yang sama, tetapi diubah ke bujur-lintang dan jaraknya Haversine.

Uji cepat (tidak ada di laporan): dengan centroid, rata-rata 7,5 dari 8 tetangga tetap sama, dan Moran's I menjadi 0,153 (representative point 0,154).

KNN berbeda dari K-Means. K-Means mencari centroid kelompok dan membagi data menjadi k kelompok. KNN di sini hanya mencari k tetangga terdekat, tanpa centroid kelompok. KNN di sini juga bukan model klasifikasi.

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

### Tanya jawab

**Apa maksud residual OLS?**

Kesalahan tebakan OLS di tiap wilayah:

$$
e_i = y_i - \hat y_i
$$

Untuk Surakarta:

$$
e = 1{,}887 - 0{,}899 = 0{,}988
$$

Positif berarti model menebak terlalu rendah, negatif berarti terlalu tinggi.

```python
print("asli", round(y[ska.name], 3), "| tebakan", round((D @ b_ols)[ska.name], 3),
      "| residual", round(e_ols[ska.name], 3))
```

**Apa maksud "masih berpola di peta"?**

```text
Acak:      +  -  +  -  -  +  -  +      tidak ada pola
Berpola:   +  +  +  +  -  -  -  -      kesalahannya mengelompok
```

Buktinya Moran's I residual 0,183. Nilai 0,154 di Bab 7 adalah Moran's I dari data protesnya, bukan dari kesalahan OLS. Residual yang berpola belum membuktikan pengaruh X berbeda antarwilayah. Penyebab lain bisa variabel penting yang belum ada atau protes yang menular ke tetangga.

**Apakah polanya hilang kalau lokasi dijadikan variabel X?**

Bisa berkurang, tergantung bentuknya. Uji cepat ini **tidak ada di laporan**, hanya dalam sampel, dan belum divalidasi silang:

| Model | Parameter (GWR: efektif) | R² | AICc | Moran's I residual |
| --- | --- | --- | --- | --- |
| OLS biasa | 8 | 0,331 | 947,3 | 0,183 |
| + bujur dan lintang | 10 | 0,397 | 898,1 | 0,146 |
| + pulau | 14 | 0,433 | 875,2 | 0,114 |
| + provinsi | 45 | 0,562 | 813,1 | −0,037 |
| GWR | 29,06 | 0,462 | 880,9 | 0,079 |

Pulau dan provinsi hanya membedakan **tingkat dasar** (intersep). GWR juga membedakan **pengaruh X**. Karena AICc OLS + pulau dan OLS + provinsi lebih rendah daripada GWR, klaim yang aman adalah "GWR lebih cocok daripada **OLS biasa** dengan 7 X yang sama", bukan "GWR model terbaik".

**Kalau Moran's I residual 0,183, lalu kenapa?**

Artinya kesalahan OLS tidak acak: wilayah yang ditebak terlalu rendah cenderung berdekatan dengan yang terlalu rendah, begitu pula sebaliknya. Akibatnya:

1. **Ada informasi lokasi yang belum tertangkap.** Residual (0,183) bahkan lebih mengelompok daripada Y sendiri (0,154), jadi 7 X belum menjelaskan pola spasialnya.
2. **Galat baku dan nilai p OLS kurang bisa dipercaya.** OLS menganggap kesalahan antarwilayah saling bebas. Kalau autokorelasinya positif, galat baku biasanya terlalu kecil. HC3 tidak memperbaiki ini.
3. **Ada alasan mencoba model spasial.** Setelah GWR, nilainya 0,079 (p = 0,001), jadi berkurang tetapi belum hilang.

Angka ini tidak membuktikan bahwa OLS tidak berguna, GWR pasti benar, atau pengaruh X pasti berbeda antarwilayah. Penyebabnya bisa juga variabel yang belum ada atau protes yang menular.

**Idealnya Moran's I residual berapa?**

Mendekati 0 dan tidak signifikan (p di atas 0,05). Tepatnya, nilai harapan kalau letaknya acak adalah:

$$
E[I] = \frac{-1}{n-1} = \frac{-1}{513} \approx -0{,}002
$$

| Model | Moran's I residual | p | Dibanding ideal |
| --- | --- | --- | --- |
| Ideal | sekitar 0 | > 0,05 | |
| OLS | 0,183 | 0,001 | Jauh |
| GWR | 0,079 | 0,001 | Lebih dekat, belum tercapai |

Nilai negatif yang besar juga tidak ideal, karena kesalahannya berselang-seling. Tidak ada satu ambang angka yang berlaku umum, jadi lihat nilai I dan p bersama. Sebagai gambaran, 999 pengacakan Y di Bab 7 berada antara −0,061 dan 0,057.

Yang idealnya mendekati 0 ada dua: residual tiap wilayah (tebakan tepat) dan Moran's I residual (kesalahan tidak berpola). Residual boleh besar, asalkan letaknya acak.

**Apa hubungan 0,154 dan 0,183?**

Alat ukurnya sama (Moran's I, KNN k = 8), yang diukur berbeda.

| Moran's I | Yang diukur | Pertanyaan |
| --- | --- | --- |
| 0,154 | Laju protes (y) | Apakah protesnya mengelompok? |
| 0,183 | Residual OLS | Setelah 7 X dipakai, apakah sisanya masih mengelompok? |
| 0,079 | Residual GWR | Setelah GWR dipakai, apakah sisanya masih mengelompok? |

Kalau 7 X menjelaskan pola spasialnya, angka residual akan turun mendekati 0. Ternyata tidak turun. Keduanya tidak bisa dikurangkan, misalnya "0,183 − 0,154 = pola baru".

Residual bisa lebih mengelompok daripada y, karena X bisa menjelaskan bagian y yang **tidak** berpola, sehingga sisanya justru lebih berpola. Uji cepat (tidak ada di laporan) dengan OLS satu X menunjukkan arah itu: residual dari RLS saja 0,266 dan dari ibu kota provinsi saja 0,206, keduanya di atas 0,154. Dugaannya, OLS memaksakan satu pengaruh RLS untuk seluruh Indonesia, padahal di Indonesia timur polanya berbeda.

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

### Tanya jawab

**Haversine itu apa?**

Rumus jarak terpendek antara dua titik di permukaan bumi yang melengkung, dari lintang ($\phi$) dan bujur ($\lambda$) dalam radian:

$$
h = \sin^2\!\left(\frac{\phi_2-\phi_1}{2}\right) + \cos\phi_1\cos\phi_2\,\sin^2\!\left(\frac{\lambda_2-\lambda_1}{2}\right), \qquad d = 2R\arcsin\sqrt{h}
$$

$R = 6.371$ km adalah jari-jari bumi. Contoh Surakarta (110,823; −7,559) ke Kota Metro (105,310; −5,117):

$$
h \approx 0{,}002737, \qquad d = 2 \times 6.371 \times \arcsin\sqrt{0{,}002737} \approx 666{,}9 \text{ km}
$$

Pythagoras langsung dari koordinat menghasilkan 6,03 **derajat**, bukan km. Panjang 1 derajat bujur juga berubah menurut lintang: sekitar 111,2 km di khatulistiwa, 109,2 km di lintang 11, dan 55,6 km di lintang 60. Di Indonesia bedanya kecil, tetapi Haversine langsung memberi km dan memperhitungkan lengkung bumi.

Jarak dihitung antara titik wakil wilayah, dalam garis lurus di permukaan bumi, bukan jarak jalan. Di proyek, Haversine dipakai GWR untuk menghitung bobot. KNN untuk Moran's I memakai jarak pada EPSG:6933, bukan Haversine. Pada `mgwr` pilihan ini adalah `spherical=True`.

**Haversine langkah demi langkah**

Surakarta: bujur 110,8227, lintang −7,5586. Kota Metro: bujur 105,3103, lintang −5,1166.

| Langkah | Hitungan | Hasil |
| --- | --- | --- |
| 1. Selisih lintang | −5,1166 − (−7,5586) | 2,4419° = 0,042620 rad |
| 2. Selisih bujur | 105,3103 − 110,8227 | −5,5124° = −0,096209 rad |
| 3. Bagian lintang | $\sin^2(0{,}042620/2)$ | 0,000454 |
| 4. Bagian bujur | $\sin^2(-0{,}096209/2)$ | 0,002312 |
| 5. Cosinus | $\cos(-7{,}5586°)\times\cos(-5{,}1166°)$ | 0,9913 × 0,9960 = 0,9874 |
| 6. $h$ | $0{,}000454 + 0{,}9874\times0{,}002312$ | 0,002737 |
| 7. Sudut | $2\arcsin\sqrt{0{,}002737}$ | 0,10468 rad |
| 8. Jarak | $6.371\times0{,}10468$ | 666,9 km |

Derajat diubah ke radian dengan dikali $\pi/180$. Langkah 5 menyesuaikan panjang derajat bujur, yang mengecil saat menjauhi khatulistiwa. Langkah 7 memberi sudut antara kedua titik dari pusat bumi, dan langkah 8 mengubahnya menjadi panjang busur.

**Bagaimana cara memberi bobot?**

Contoh untuk Surakarta:

1. Hitung jarak Surakarta ke semua 514 wilayah (Haversine).
2. Urutkan dari yang terdekat. Surakarta sendiri (0 km) adalah urutan ke-1.
3. Ambil jarak urutan ke-300. Itulah bandwidth: $b \approx 1.251{,}7$ km.
4. Ubah tiap jarak menjadi bobot:

$$
w = \begin{cases}\left[1-(d/b)^2\right]^2 & d<b\ 0 & d\ge b\end{cases}
$$

| Wilayah | $d$ (km) | $d/b$ | Bobot |
| --- | --- | --- | --- |
| Surakarta | 0 | 0 | 1 |
| Sukoharjo | 14,7 | 0,0117 | 0,9997 |
| Lamongan | 173,1 | 0,1383 | 0,9621 |
| Kota Metro | 666,9 | 0,5328 | 0,5128 |
| Sumba Timur | 1.056,6 | 0,8441 | 0,0826 |
| Batu Bara | 1.736,3 | 1,3872 | 0 |

5. Susun 514 bobot itu di diagonal matriks $\mathbf W_i$, lalu jalankan regresi terbobot.
6. Ulangi dari awal untuk wilayah lain. Setiap wilayah punya bandwidth dan bobotnya sendiri.

Bobot mengalikan **kuadrat kesalahan**, bukan jumlah protesnya: $\sum_j w_{ij}(y_j-\hat y_j)^2$. Kesalahan di wilayah berbobot besar lebih diperhatikan saat mencari koefisien.

Bobot tidak dipilih manual. Yang dipilih adalah bentuk kernel (bisquare) dan N (300, dari AICc).

**Koefisien Surakarta lebih besar atau lebih kecil dari OLS, artinya apa?**

Koefisien menunjukkan seberapa kuat suatu X berkaitan dengan y, dengan X lain tetap. Koefisien lokal yang lebih besar berarti kaitannya **lebih kuat di sekitar Surakarta** daripada rata-rata nasional, bukan berarti modelnya lebih bagus.

| X | OLS (nasional) | Sekitar Surakarta | Arah | Interval 95% kasar (GWR) |
| --- | --- | --- | --- | --- |
| RLS | 0,185 | 0,232 | Lebih kuat | 0,091 sampai 0,373 |
| Ibu kota provinsi | 0,319 | 0,246 | Lebih lemah | 0,157 sampai 0,336 |

Satu simpangan baku RLS adalah 1,61 tahun. Di sekitar Surakarta, wilayah yang RLS-nya lebih tinggi 1,61 tahun berkaitan dengan y lebih tinggi 0,232:

$$
e^{0{,}232} \approx 1{,}26 \;\text{(GWR)}, \qquad e^{0{,}185} \approx 1{,}20 \;\text{(OLS)}
$$

Artinya $(1+\text{laju})$ diperkirakan sekitar 26% lebih tinggi menurut GWR dan 20% menurut OLS. Yang naik adalah $(1+\text{laju})$, bukan laju langsung.

Interval GWR pada tabel masih mencakup nilai OLS, jadi untuk Surakarta saja perbedaannya **belum jelas secara statistik**. Interval ini dihitung dari koefisien $\pm 1{,}96$ galat baku, tanpa koreksi uji berganda dan tanpa memperhitungkan ketidakpastian OLS. Variasi koefisien secara keseluruhan diuji dengan Monte Carlo (100 iterasi).

Koefisien lokal berasal dari 300 wilayah terdekat dengan bobot jarak, bukan dari data Surakarta saja. Surakarta juga bukan ibu kota provinsi: 0,246 adalah perbedaan terkait status ibu kota di wilayah sekitarnya. Semuanya asosiasi, bukan sebab-akibat.

**Output GWR itu apa? Positif dan negatif per wilayah?**

Output utamanya adalah **koefisien tiap variabel di tiap wilayah**: 514 wilayah × 8 koefisien (intersep dan 7 X). Positif atau negatif hanya tandanya. Koefisien juga punya besar dan signifikansi.

| Yang dibaca | Contoh kepadatan di Surakarta |
| --- | --- |
| Tanda | Positif: makin padat, y cenderung makin tinggi |
| Besar | 0,151 |
| Signifikansi | Tidak signifikan, jadi abu-abu di peta |

Output lain untuk tiap wilayah: tebakan $\hat y_i$, residual, nilai t, dan R² lokal. Output untuk seluruh model: bandwidth, R², AICc, dan $\mathrm{tr}(\mathbf S)$. Tersimpan di `results/tables/08_gwr_local.csv` dan `08_model_comparison.csv`.

Tebakan Surakarta memakai koefisien lokalnya: $\hat y = \mathbf x^\top\hat{\boldsymbol\beta} \approx 1{,}198$, sedangkan nilai aslinya 1,887.

Positif berarti X dan protes cenderung naik bersama, bukan berarti protes di wilayah itu tinggi. Satu wilayah bisa punya koefisien positif untuk satu X dan negatif untuk X lain.

**Jadi output GWR adalah parameter tiap kabupaten/kota?**

Ya. Setiap kabupaten/kota mendapat 8 parameter (koefisien) sendiri, jadi ada $514 \times 8 = 4.112$ angka. OLS hanya punya 8.

| Istilah | Artinya | Di GWR kita |
| --- | --- | --- |
| Parameter | Dihitung model dari data | $\hat{\boldsymbol\beta}_i$: 8 angka tiap wilayah |
| Hyperparameter | Dipilih sebelum koefisien dihitung | N = 300 (dari AICc), kernel bisquare |
| Parameter efektif | Kerumitan sebenarnya, $\mathrm{tr}(\mathbf S)$ | 29,06, bukan 4.112, karena wilayah berdekatan berbagi data |

Parameter wilayah $i$ dihitung dari wilayah itu dan tetangganya dengan bobot jarak, bukan dari satu baris data wilayah itu saja. Satu baris tidak cukup untuk menghitung 8 parameter.

**Bagaimana membaca rumus OLS dan GWR di slide 7?**

$$
\hat{\boldsymbol\beta}=(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\mathbf y, \qquad \hat{\boldsymbol\beta}_i=(\mathbf X^\top\mathbf W_i\mathbf X)^{-1}\mathbf X^\top\mathbf W_i\mathbf y
$$

Dibaca: "beta topi sama dengan X transpos X, invers, dikali X transpos y". Untuk GWR: "beta topi i sama dengan X transpos W i X, invers, dikali X transpos W i y".

| Simbol | Dibaca | Artinya | Ukuran |
| --- | --- | --- | --- |
| $\hat{\boldsymbol\beta}$ | beta topi | Koefisien hasil estimasi | 8 × 1 |
| $\mathbf X$ | X | Tabel X, kolom pertama berisi 1 (intersep) | 514 × 8 |
| $\mathbf X^\top$ | X transpos | X yang baris dan kolomnya ditukar | 8 × 514 |
| $(\cdot)^{-1}$ | invers | "Pembagian" untuk matriks | 8 × 8 |
| $\mathbf y$ | y | Log-laju semua wilayah | 514 × 1 |
| $\mathbf W_i$ | W i | Bobot untuk wilayah $i$, di diagonal | 514 × 514 |

Contoh empat kota di Bab 0, dengan $\mathbf y=(1,2,1,0)^\top$ dan x = 1, 2, 1, 2:

$$
\mathbf X=\begin{bmatrix}1&1\1&2\1&1\1&2\end{bmatrix}, \quad
\mathbf X^\top\mathbf X=\begin{bmatrix}4&6\6&10\end{bmatrix}, \quad
\mathbf X^\top\mathbf y=\begin{bmatrix}4\6\end{bmatrix}
$$

$$
\hat{\boldsymbol\beta}=\frac14\begin{bmatrix}10&-6\-6&4\end{bmatrix}\begin{bmatrix}4\6\end{bmatrix}=\begin{bmatrix}1\0\end{bmatrix}
\quad\text{(intersep 1, kemiringan 0)}
$$

Untuk barat, bobotnya 1, 1, 0, 0:

$$
\mathbf X^\top\mathbf W\mathbf X=\begin{bmatrix}2&3\3&5\end{bmatrix}, \quad
\mathbf X^\top\mathbf W\mathbf y=\begin{bmatrix}3\5\end{bmatrix}, \quad
\hat{\boldsymbol\beta}=\begin{bmatrix}5&-3\-3&2\end{bmatrix}\begin{bmatrix}3\5\end{bmatrix}=\begin{bmatrix}0\1\end{bmatrix}
\quad\text{(kemiringan +1)}
$$

**Kenapa bisquare?**

Alasan metodologis [umum]; dokumen proyek tidak mencatat perbandingan antarkernel:

1. Wilayah di luar bandwidth berbobot tepat nol, sehingga jelas data mana yang dipakai.
2. Bobot turun mulus sampai nol, tidak putus mendadak.
3. Cocok dengan bandwidth adaptif: tepat sekitar N wilayah terdekat yang dipakai.
4. Umum dipakai dan merupakan pilihan bawaan `mgwr`.

| Kernel | Bobot menjadi nol? |
| --- | --- |
| Bisquare | Ya, di luar bandwidth |
| Gaussian | Tidak pernah tepat nol |
| Exponential | Tidak pernah tepat nol |

Uji cepat (**tidak ada di laporan**), semuanya adaptif dan bandwidth dipilih dengan AICc:

| Kernel | N | tr(S) | R² | AICc | Kepadatan + / − |
| --- | --- | --- | --- | --- | --- |
| **Bisquare** | 300 | 29,06 | 0,462 | 880,9 | 145 / 27 |
| Gaussian | 62 | 40,03 | 0,489 | 879,9 | 119 / 17 |
| Exponential | 58 | 49,91 | 0,515 | 877,1 | 98 / 9 |

N antarkernel tidak bisa dibandingkan langsung. Bisquare **bukan** yang AICc-nya terendah, tetapi selisihnya kecil (1,1 dan 3,9) dibanding selisih GWR dan OLS (66,4). Kesimpulan bahwa GWR lebih cocok daripada OLS dan kepadatan berbalik arah tetap sama, tetapi jumlah wilayah signifikannya berubah.

**Perbandingan koefisien OLS dan GWR untuk 514 wilayah**

Analisis tambahan dari masukan, belum ada di laporan (`scripts/compare_coefficients.py`). Untuk tiap wilayah dan X, koefisien GWR dibandingkan dengan satu koefisien OLS. "Di luar interval" berarti nilai OLS tidak masuk interval koefisien GWR (koefisien ± 2,472 × galat baku, alpha terkoreksi).

| X | OLS | GWR minimum sampai maksimum | GWR di atas / di bawah OLS | Di luar interval: GWR lebih tinggi / lebih rendah | Letak |
| --- | --- | --- | --- | --- | --- |
| Kepadatan | 0,002 | −0,180 sampai 0,336 | 351 / 163 | 141 / 31 | Lebih tinggi: Sulawesi, Kalimantan, Bali-NT, Jawa. Lebih rendah: Papua, Maluku |
| Ibu kota | 0,319 | 0,176 sampai 0,423 | 86 / 428 | 0 / 117 | Sumatra |
| Miskin | 0,154 | −0,100 sampai 0,172 | 84 / 430 | 0 / 139 | Sulawesi, Papua, Bali-NT, Maluku |
| TPT | 0,055 | −0,041 sampai 0,202 | 251 / 263 | 0 / 0 | Tidak ada |
| RLS | 0,185 | −0,038 sampai 0,277 | 271 / 243 | 0 / 54 | Papua, Maluku |
| Pengeluaran | −0,002 | −0,199 sampai 0,159 | 258 / 256 | 0 / 0 | Tidak ada |
| Pemuda | 0,038 | −0,028 sampai 0,240 | 375 / 139 | 132 / 0 | Sulawesi, Kalimantan, Maluku |

Sebanyak 358 wilayah punya minimal satu koefisien yang berbeda dari OLS, dan 156 wilayah tidak punya. Untuk tebakan, GWR lebih dekat ke nilai asli di 310 wilayah dalam sampel, dan di 283 sampai 293 wilayah di luar sampel.

![Sebaran koefisien](../results/figures/11_ols_vs_gwr_distribution.png)

Batasannya: OLS diperlakukan sebagai angka tetap, sehingga ini deskriptif dan bukan uji formal. Berbeda dari OLS juga tidak sama dengan signifikan (berbeda dari nol). Contohnya kemiskinan: 139 wilayah berbeda dari OLS, tetapi tidak satu pun berbeda dari nol.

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

### Tanya jawab

**AICc itu apa?**

*Corrected Akaike Information Criterion* (kriteria informasi Akaike terkoreksi). Akaike adalah nama penemunya, Hirotugu Akaike. Fungsinya memilih model: cocok dengan data, tetapi tidak lebih rumit dari yang perlu.

| Bagian | Kalau model makin rumit |
| --- | --- |
| Kecocokan, $n\ln(\mathrm{RSS}/n)$ | Cenderung turun (membaik) |
| Konstanta, $n\ln(2\pi)$ | Tetap |
| Penalti, $n\,\frac{n+\mathrm{tr}(\mathbf S)}{n-2-\mathrm{tr}(\mathbf S)}$ | Naik |

Huruf c berarti *corrected*: penaltinya dikoreksi supaya lebih berat ketika parameter banyak dibanding jumlah data.

| N | Kecocokan (R²) | Kerumitan (tr(S)) | AICc |
| --- | --- | --- | --- |
| 50 | 0,689, paling cocok | 160,31, paling rumit | 1007,3 |
| **300** | 0,462 | 29,06 | **880,9** |
| OLS | 0,331 | 8 | 947,3 |

Cara membaca: makin kecil makin baik, nilainya tidak punya arti sendiri, dan hanya boleh dibandingkan pada data dan Y yang sama. Sebagai patokan umum, selisih di bawah 2 dianggap setara dan di atas 10 dianggap jelas. Selisih OLS dan GWR kita 66,4. Selisih N = 300 (880,9) dan N = 250 (882,8) hanya 1,9, jadi keduanya hampir setara.

AICc dihitung dari data latih, jadi tidak menggantikan validasi silang. AICc rendah juga tidak berarti modelnya benar, hanya lebih baik di antara yang dibandingkan.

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

### Tanya jawab

**Metrik evaluasinya apa saja?**

| Metrik | Menjawab | Bagus kalau | OLS | GWR |
| --- | --- | --- | --- | --- |
| R² | Berapa variasi yang dijelaskan? | Tinggi | 0,331 | 0,462 |
| R² terkoreksi | Sama, dengan memperhitungkan jumlah parameter | Tinggi | 0,322 | 0,430 |
| AICc | Cocok, tetapi tidak terlalu rumit? | Rendah | 947,3 | 880,9 |
| Moran's I residual | Kesalahannya masih mengelompok? | Dekat 0 | 0,183 | 0,079 |
| RMSE (luar sampel) | Rata-rata meleset, yang besar dihukum lebih berat | Rendah | 0,656 / 0,623 / 0,654 | 0,651 / 0,610 / 0,633 |
| MAE (luar sampel) | Rata-rata meleset | Rendah | 0,505 / 0,485 / 0,505 | 0,487 / 0,473 / 0,482 |
| R² OOF (luar sampel) | Seperti R², pada data yang tidak dilatih | Tinggi | 0,194 / 0,272 / 0,198 | 0,205 / 0,302 / 0,249 |

Tiga angka di luar sampel berurutan: pita bujur, pita lintang, bujur + buffer 100 km.

$$
\mathrm{RMSE}=\sqrt{\frac1n\sum_i(y_i-\hat y_i)^2}, \qquad \mathrm{MAE}=\frac1n\sum_i|y_i-\hat y_i|
$$

Contoh kesalahan 1, 1, dan 4: $\mathrm{MAE}=(1+1+4)/3=2$ dan $\mathrm{RMSE}=\sqrt{(1+1+16)/3}\approx 2{,}45$. RMSE lebih besar karena kesalahan 4 dikuadratkan. Satuan RMSE dan MAE adalah log-laju, bukan jumlah protes.

Akurasi, presisi, recall, dan F1 tidak dipakai karena itu untuk klasifikasi, sedangkan ini regresi. VIF, dispersi, Breusch-Pagan, dan Jarque-Bera adalah pemeriksaan data atau asumsi, bukan metrik untuk membandingkan model.

**Bagaimana menghitung tiap metrik, dan mengukur apa?**

Bahan: $n = 514$; jumlah kuadrat terhadap rata-rata $\mathrm{TSS} = 274{,}24$; jumlah kuadrat kesalahan $\mathrm{RSS}_{\mathrm{OLS}} = 183{,}40$ dan $\mathrm{RSS}_{\mathrm{GWR}} = 147{,}48$; parameter efektif 8 dan 29,06.

*1. R².* Porsi variasi yang dijelaskan, dibanding menebak rata-rata.

$$
R^2 = 1-\frac{\mathrm{RSS}}{\mathrm{TSS}}: \qquad 1-\frac{183{,}40}{274{,}24}=0{,}331, \qquad 1-\frac{147{,}48}{274{,}24}=0{,}462
$$

*2. R² terkoreksi.* R² yang memperhitungkan banyaknya parameter.

$$
R^2_{\mathrm{adj}} = 1-\frac{\mathrm{RSS}/\mathrm{df}}{\mathrm{TSS}/(n-1)}
$$

$$
\text{OLS: } 1-\frac{183{,}40/506}{274{,}24/513}=0{,}322, \qquad \text{GWR: } 1-\frac{147{,}48/483{,}94}{274{,}24/513}=0{,}430
$$

Derajat bebas OLS adalah $514-8=506$. `mgwr` memakai $n-\mathrm{tr}(\mathbf S)-1 = 483{,}94$. Konvensinya sedikit berbeda, tetapi pengaruhnya kecil (GWR menjadi 0,431 kalau memakai $n-\mathrm{tr}(\mathbf S)$).

*3. AICc.* Kecocokan ditambah penalti kerumitan. Yang dibandingkan adalah selisihnya pada Y yang sama.

$$
\mathrm{AICc}=n\ln\frac{\mathrm{RSS}}{n}+n\ln(2\pi)+n\,\frac{n+\mathrm{tr}(\mathbf S)}{n-2-\mathrm{tr}(\mathbf S)}
$$

$$
\text{OLS: } -529{,}7+944{,}7+532{,}4 \approx 947{,}3, \qquad \text{GWR: } -641{,}7+944{,}7+578{,}0 \approx 880{,}9
$$

Suku-sukunya dibulatkan, jadi jumlahnya bisa berbeda 0,1.

*4. Moran's I residual.* Apakah kesalahan mengelompok di peta. Rumusnya seperti Bab 7, dengan $e_i$ residual:

$$
I=\frac{\sum_i e_i\cdot(\text{rata-rata } e \text{ dari 8 tetangga})}{\sum_i e_i^2}
$$

Ini berlaku karena residual OLS berata-rata nol. Untuk GWR, residual dikurangi rata-ratanya dulu.

*5 sampai 7, luar sampel.* Contoh rancangan bujur + buffer 100 km. Jumlah kuadrat kesalahan 220,06 (OLS) dan 206,03 (GWR), jumlah kesalahan mutlak 259,5 dan 247,8.

$$
\mathrm{RMSE}: \quad \sqrt{\frac{220{,}06}{514}}=0{,}654, \qquad \sqrt{\frac{206{,}03}{514}}=0{,}633
$$

$$
\mathrm{MAE}: \quad \frac{259{,}5}{514}=0{,}505, \qquad \frac{247{,}8}{514}=0{,}482
$$

$$
R^2_{\mathrm{OOF}}: \quad 1-\frac{220{,}06}{274{,}24}=0{,}198, \qquad 1-\frac{206{,}03}{274{,}24}=0{,}249
$$

RMSE mengukur besar kesalahan dengan hukuman lebih berat untuk kesalahan besar, MAE mengukur rata-rata kesalahan tanpa hukuman itu, dan R² OOF mengukur porsi variasi yang dijelaskan pada data yang tidak dilatih.

**Galat per kota: OLS dibanding GWR**

Galat satu wilayah adalah $|y_i-\hat y_i|$ pada skala log-laju. Contoh dalam sampel:

| Kota | Asli | Tebakan OLS | Tebakan GWR | Galat OLS | Galat GWR | Lebih dekat |
| --- | --- | --- | --- | --- | --- | --- |
| Surakarta | 1,887 | 0,899 | 1,198 | 0,988 | 0,690 | GWR |
| Medan | 1,562 | 2,266 | 1,840 | 0,703 | 0,278 | GWR |
| Kota Sorong | 3,238 | 2,449 | 2,848 | 0,789 | 0,389 | GWR |
| Jakarta Pusat | 3,521 | 2,122 | 2,066 | 1,399 | 1,455 | OLS |
| Makassar | 2,279 | 2,284 | 2,677 | 0,005 | 0,398 | OLS |
| Merauke | 1,928 | 1,910 | 2,715 | 0,018 | 0,787 | OLS |

Rata-rata galat per kawasan (MAE), dan berapa wilayah yang GWR-nya lebih dekat:

| Kawasan | n | Dalam sampel OLS / GWR | GWR lebih dekat | Luar sampel OLS / GWR | GWR lebih dekat |
| --- | --- | --- | --- | --- | --- |
| Sumatra | 154 | 0,446 / 0,372 | 100 | 0,483 / 0,418 | 99 |
| Jawa | 119 | 0,319 / 0,320 | 57 | 0,342 / 0,344 | 58 |
| Bali-Nusa Tenggara | 41 | 0,432 / 0,409 | 24 | 0,425 / 0,452 | 21 |
| Kalimantan | 56 | 0,369 / 0,301 | 38 | 0,408 / 0,345 | 36 |
| Sulawesi | 81 | 0,526 / 0,495 | 46 | 0,535 / 0,523 | 39 |
| Maluku | 21 | 0,896 / 0,783 | 12 | 0,967 / 0,854 | 15 |
| Papua | 42 | 0,774 / 0,674 | 33 | 0,965 / 1,053 | 15 |
| Semua | 514 | 0,465 / 0,416 | 310 | 0,505 / 0,482 | 283 |

Luar sampel adalah rancangan bujur + buffer 100 km. GWR paling membantu di Sumatra dan Kalimantan, hampir sama di Jawa, dan kalah di Papua dan Bali-Nusa Tenggara di luar sampel. Galat terbesar kedua model ada di Maluku dan Papua. Semua wilayah ada di `results/tables/11_ols_vs_gwr_errors.csv`. Analisis tambahan, belum ada di laporan.

**Kenapa tabel koefisien (slide 23) tidak punya nilai Y asli?**

Karena isinya koefisien, bukan tebakan. Y asli adalah laju protes yang teramati, sedangkan koefisien "asli" tidak pernah teramati. OLS dan GWR sama-sama memperkirakannya. Yang punya nilai asli untuk dibandingkan adalah **tebakan**.

| Yang dibandingkan | Punya nilai asli? | Cara menilai |
| --- | --- | --- |
| Koefisien (slide 23) | Tidak | OLS terhadap GWR |
| Tebakan y (slide 13) | Ya | Galat terhadap y asli |

Rata-rata y asli dan tebakan per kawasan ada di `results/tables/11_ols_vs_gwr_errors.csv` (bisa dihitung per kawasan).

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
