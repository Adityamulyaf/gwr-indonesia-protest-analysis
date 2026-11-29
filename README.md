# Pemodelan Spasial Sebaran Aksi Protes di Indonesia Tahun 2024–2025

Proyek ini memodelkan sebaran aksi protes di kabupaten/kota di Indonesia
dan membandingkan **model non-spasial (OLS)** dengan **model spasial (GWR)** untuk
melihat apakah hubungan antara aksi protes dan faktor-faktor wilayah berbeda antar daerah.

- **Data kejadian:** ACLED, periode 20 Oktober 2024 – 16 November 2025
- **Unit analisis:** 514 kabupaten/kota
- **Y:** log(laju aksi protes per 100 ribu penduduk + 1). Kejadian ACLED *Protests* + *Violent demonstration* (tanpa *Mob violence*), kebijakan alokasi `enhanced` (versi `v2`): 4.526 dari 4.661 kejadian. *Protests* saja (4.283) dipakai sebagai uji sensitivitas
- **X:** kepadatan penduduk, ibu kota provinsi, % penduduk miskin, TPT, rata-rata lama sekolah, pengeluaran per kapita, % penduduk 15–24 tahun (2024). Teori dan referensi: [`research/variable_selection/`](research/variable_selection/README.md)
- **Status:** analisis Tahap 0–9 selesai (lihat [roadmap](roadmap.md)); laporan format IEEE di [`report/laporan.tex`](report/laporan.tex) (kompilasi bersama `report/IEEEtran.cls` dan gambar dari `results/figures/`).

> Data mentah dan data olahan tidak disertakan di repository ini. Semuanya dapat diunduh
> ulang dengan langkah di bawah, kecuali ekstrak ACLED yang harus diunduh sendiri dari ACLED.

## Menjalankan analisis lengkap

### 1. Environment

```powershell
python -m venv .venv                     # Python 3.12
.\.venv\Scripts\python.exe -m pip install -r requirements-spatial.txt ipykernel nbconvert
.\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name gwr-venv --display-name "Python (.venv gwr)"
```

### 2. Data yang perlu disiapkan sendiri

| Data | Cara | Lokasi |
| --- | --- | --- |
| Ekstrak ACLED Indonesia, 20 Okt 2024 – 16 Nov 2025 | Unduh dari [ACLED](https://acleddata.com/) (perlu akun) | `data/raw/acled/*.csv` |
| Key BPS WebAPI | Daftar gratis di [webapi.bps.go.id/developer](https://webapi.bps.go.id/developer/), salin `.env.example` ke `.env`, isi `BPS_API_KEY=` | `.env` (diabaikan Git) |

Data lain diunduh otomatis: batas BIG, master BPS, indikator BPS, dan penduduk Dukcapil
(`db/wilayah_penduduk.sql` dari [cahyadsn/wilayah](https://github.com/cahyadsn/wilayah), lisensi MIT,
sesuai Kepmendagri 300.2.2-2138/2025).

### 3. Jalankan

Buka `notebooks/02_analisis_spasial.ipynb` dengan kernel **Python (.venv gwr)** dan jalankan
semua sel, atau dari terminal:

```powershell
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace `
    --ExecutePreprocessor.kernel_name=gwr-venv --ExecutePreprocessor.timeout=3600 `
    notebooks/02_analisis_spasial.ipynb
```

Notebook mengunduh batas BIG (±600 MB) dan master BPS bila belum ada, lalu menjalankan
script di `scripts/` secara berurutan. Hasil ditulis ke `results/tables/` dan `results/figures/`.

| Script | Isi |
| --- | --- |
| `download_spatial_sources` | Master kode BPS 2025-I (SIG BPS) dan batas kab/kota BIG Sep 2023 |
| `prepare_big_sep2023`, `quarantine_big_slivers` | Validasi dan perbaikan batas (lihat `docs/boundaries.md`) |
| `prepare_population` | Penduduk Dukcapil Des 2024, dicocokkan ke kode BPS lewat kode PUM |
| `src.protest_analysis.spatial.allocate` | Alokasi kejadian ke kab/kota; Y utama dengan `--sub-event-type "Violent demonstration"` |
| `prepare_bps_indicators` | IPM, RLS, pengeluaran per kapita, % miskin, TPT, kelompok umur (BPS WebAPI, 2024) |
| `build_analysis_dataset` | Gabungan Y, penduduk, dan X per kode BPS |
| `eda_spatial` | VIF, perbandingan bobot spasial, Moran's I, LISA, peta |
| `model_global` | OLS dengan SE robust HC3 dan diagnostik |
| `model_gwr` | GWR adaptive bisquare (AICc), peta koefisien lokal, uji variabilitas (`--variability N`) |
| `robustness` | Negative Binomial, KNN k=6, empat kebijakan alokasi, *Protests* saja |
| `spatial_cv` | Validasi silang spasial lima blok OLS vs GWR (pita bujur, pita lintang, buffer 100 km) |

Spesifikasi model (daftar X, seed) ada di `src/protest_analysis/config.py`.

Worktree rekonsiliasi mempertemukan master 3C dengan input yang diperoleh ulang dan hasil model kelompok pada `ec274e1`. Tabel silang, asal data, batas verifikasi, dan spesifikasi sementara dijelaskan dalam [catatan rekonsiliasi](docs/reconciliation.md).

## Mereproduksi tabel regional

### Master penelitian Milestone 3C

Dari root repository dengan masukan lokal 2A, 2C dan 3B tersedia, jalankan:

```powershell
$env:PATH = (Resolve-Path .venv/gwr-project/Lib/site-packages/pyogrio.libs).Path + ';' + $env:PATH
.\.venv\gwr-project\Scripts\python.exe -m src.protest_analysis.data.integrate
.\.venv\gwr-project\Scripts\python.exe -m unittest discover -s tests -v
```

Direktori lokal `data/processed/model_dataset/v1/` memuat master.csv (514 × 21), dictionary.csv, manifest.json dan validation.json. Baca kode wilayah sebagai teks. Proses mencocokkan kode, nama dan induk dengan master SIG BPS, memeriksa hash sumber, serta mempertahankan jumlah dan satuan asli. Untuk peta poligon, hubungkan master ke layer BIG yang sudah tersedia melalui bps_kabkota.

Centroid seluruh poligon dan titik interior dihitung dalam EPSG:6933, proyeksi luas setara dengan satu kerangka nasional. Titik utama memakai point-on-surface dari komponen dengan luas terbesar untuk memperoleh titik interior yang konsisten pada wilayah kepulauan. Kedua pasangan koordinat dikembalikan ke EPSG:4326 dalam urutan bujur, lintang. Dari 514 wilayah, 264 memiliki lebih dari satu komponen dan 36 centroid jatuh di luar interior. Daftarnya tersedia di validation.json. Identifikasi laut memerlukan masker daratan/perairan. Lokasi utama adalah wakil geometri; lokasi penduduk, pusat pemerintahan dan pulau berpenduduk terbesar dapat berbeda. EPSG:6933 digunakan untuk konstruksi titik, sedangkan pemilihan metrik jarak GWR merupakan keputusan tersendiri.

### Keluaran alokasi Milestone 2C

Dari root repo, gunakan interpreter proyek dan ekstrak yang lolos pemeriksaan SHA-256 Milestone 1. Batas BIG September 2023, master BPS 2025 semester I, serta laporan validasi lokal diperlukan. Petunjuk dan sumber tersedia di [persiapan batas](docs/boundaries.md).

```powershell
$csv = 'data/raw/acled/ACLED Data_2026-11-16_event_date_from_2024-10-20_event_date_to_2025-11-16.csv'
.\.venv\gwr-project\Scripts\python.exe -m src.protest_analysis.spatial.allocate --input "$csv"
.\.venv\gwr-project\Scripts\python.exe -m unittest discover -s tests -v
```

Sesuaikan `$csv` dengan lokasi ekstrak. Tabel `data/processed/spatial_allocation/v2/Protests/regional_counts.csv` menyandingkan empat definisi Y. Gunakan ledger lokal dan ringkasan JSON untuk menelusuri setiap perbedaan. [Aturan, hasil, dan keterbatasan alokasi](docs/spatial_allocation.md)

## Menjalankan audit Milestone 1

Gunakan Python 3.11+ dengan pandas 2.0+ dari root repository. Roadmap menargetkan Python 3.12.
Taruh ekstrak UTF-8 CSV di `data/raw/acled/`. Perintah PowerShell untuk ekstrak yang disebut paket awal adalah

```powershell
$csv = 'data/raw/acled/ACLED Data_2026-11-16_event_date_from_2024-10-20_event_date_to_2025-11-16.csv'
python -m src.protest_analysis.data.audit_acled --input "$csv" --reference "../gwr_acled_milestone1/output/audit_summary.json"
python -m unittest discover -s tests -v
```

Sesuaikan nama CSV dengan berkas lokal. Argumen `--reference` bersifat opsional dan membaca JSON
dari paket awal. Kode keluar 0 berarti audit berhasil dan, jika dibandingkan, SHA-256 serta
tujuh ukuran referensi cocok. Kode 1 berarti audit gagal. Kode 2 ketika membandingkan hasil
berarti file atau metrik berbeda. Hasil audit aktual tetap tersedia untuk menelusuri selisih.

### Alur dan keluaran

1. `data/load.py` di bawah `src/protest_analysis/` memuat CSV sebagai teks dan mencatat SHA-256.
2. `data/validate.py` memeriksa sepuluh kolom wajib dari skrip awal, ID, negara, tanggal, kategori,
   koordinat, label administrasi, serta distribusi presisi. Spasi tepi dibersihkan dalam memori.
   Tanggal numerik non-ISO memakai urutan hari/bulan/tahun. Baris di luar periode dan kategori
   selain Protests tetap masuk ringkasan. Koordinat wajib numerik dengan lintang di [-90, 90]
   dan bujur di [-180, 180].
3. `data/preprocess.py` menghitung baris Protests untuk setiap pasangan label dengan admin2 terisi.
   Admin1 kosong dipertahankan sebagai kelompok tersendiri dan ditandai. Daftar tinjauan memakai
   gabungan kondisi admin2 kosong, presisi selain 1 (termasuk kosong), admin1 kosong, atau koordinat
   tidak valid. Dua kondisi terakhir memperluas pemeriksaan paket awal. Satu baris dapat memiliki
   beberapa tanda dan muncul sekali dalam daftar. Sebagian baris tinjauan juga masuk rekap.
4. `data/audit_acled.py` menulis `audit_summary.json`, `AUDIT_README.md`,
   `provisional_acled_admin2_counts_NOT_MODEL_READY.csv`, dan `protest_location_review.csv`
   di `data/interim/acled_audit/`. Masukan dan keluaran default diabaikan oleh Git. Untuk menyimpan
   beberapa pelaksanaan, gunakan direktori berbeda di bawah `data/interim/` dengan `--output`.

### Membaca angka audit

Satu baris merupakan satu rekaman kejadian. ID teks `event_id_cnty` digunakan untuk memeriksa
keunikan. Dua baris dengan ID sama menghasilkan dua baris terdampak duplikasi. ID kosong
dilaporkan tersendiri. Audit tidak membuang baris duplikat secara otomatis.

Untuk pasangan label wilayah, hitungan sementara adalah jumlah baris berkategori Protests yang
memiliki pasangan itu. Jumlah seluruh hitungan ditambah Protests tanpa admin2 harus sama dengan
jumlah seluruh baris Protests. Rekap ini hanya mencakup label yang muncul dalam ekstrak.
Milestone 2A–2C menggunakan daftar induk BPS dan spatial join untuk menghitung Y,
termasuk wilayah dengan nol rekaman teralokasi.

Paket awal melaporkan 4.978 rekaman (4.415 Protests dan 563 Riots), nol baris dengan ID kosong
atau duplikat, 18 admin2 kosong, 77 Protests berpresisi 2/3, dan 95 Protests dalam daftar tinjauan.
Angka ini merupakan **referensi untuk ekstrak dengan hash yang tercatat di paket**.
Gunakan hasil pelaksanaan lokal untuk menyatakan bahwa angka tersebut telah direproduksi.
