# Roadmap

Pemodelan Spasial Sebaran Aksi Protes di Indonesia Tahun 2024–2025:
Perbandingan Model Non-Spasial dan Model Spasial.

Kerjakan berurutan. Tahap 2 (literatur & variabel X) boleh berjalan paralel
dengan Tahap 1–3.

---

## Tahap 0 — Persiapan

- [X] Struktur repository
- [X] Git lokal
- [X] Ekstrak ACLED lokal dengan hash terverifikasi
- [X] Pasang Python 3.12 dan buat `venv`
- [X] Pasang pustaka: `pandas`, `geopandas`, `statsmodels`, `libpysal`, `esda`, `mgwr`, `matplotlib`

## Tahap 1 — Audit data ACLED

Notebook: `notebooks/01_data_audit.ipynb`

- [X] Periksa jumlah kejadian (4.978 = 4.415 *Protests* + 563 *Riots*)
- [X] Periksa rentang tanggal, koordinat, dan nilai hilang
- [X] Tinjau `geo_precision` dan `sub_event_type`
- [X] **Putuskan:** kategori ACLED dan ambang `geo_precision`
  - Y utama: *Protests* + *Violent demonstration* (tanpa *Mob violence*), presisi 1
  - Uji sensitivitas: *Protests* saja, presisi 1
  - Alasan: *Violent demonstration* tetap aksi protes (kelompok *Demonstrations* di ACLED);
    74 dari 246 kejadiannya terjadi pada Agustus 2025. Presisi 3 hanya sampai tingkat
    provinsi sehingga tidak dapat dialokasikan ke kab/kota.
  - Alokasi Tahap 4 dijalankan dengan `--sub-event-type "Violent demonstration"` (4.661 kejadian).

Temuan penting: `admin2` ACLED tidak membedakan kabupaten vs kota bernama sama
(mis. Bandung) → Tahap 4 wajib memakai spatial join.

## Tahap 2 — Literatur dan variabel penjelas (X)

- [X] Kumpulkan artikel rujukan (protes, GWR/GWPR) → `research/literature_review/literature_matrix.csv` (abstrak terverifikasi; teks lengkap belum dibaca)
- [X] Susun daftar kandidat X beserta dasar teorinya → `research/variable_selection/`
- [X] Cek ketersediaan setiap X di level kab/kota untuk tahun yang sesuai (2024, 514/514)
- [X] **Putuskan:** daftar X final dan tahun datanya (usulan, lihat tabel keputusan)

## Tahap 3 — Data spasial dan penduduk

- [X] Validasi BIG September 2023 terhadap master BPS 2025 semester I untuk 514 kabupaten/kota di 38 provinsi (Milestone 2A)
- [X] Ambil jumlah penduduk per kab/kota (Dukcapil Des 2024, Kepmendagri 300.2.2-2138/2025) → `data/processed/population_kabkota.csv`
- [X] Pastikan kode wilayah konsisten di semua file (bukan berdasarkan nama)
- [X] Dokumentasikan wilayah Papua pascapemekaran dan karantina fitur BIG dengan identitas belum pasti

## Tahap 4 — Spatial join dan agregasi

- [X] Uji titik-dalam-poligon dan rekonsiliasi 4.415 ID *Protests* (Milestone 2B)
- [X] Pisahkan enam titik di luar poligon utama dan 18 kejadian Jakarta - Unspecified
- [X] Bentuk empat Y berversi dengan nol untuk wilayah tanpa rekaman teralokasi menurut kebijakannya (Milestone 2C)
- [X] Simpan tabel 514 wilayah, ledger, daftar tinjauan dan rekonsiliasi di `data/processed/spatial_allocation/v2/Protests/`
- [X] Alokasi Y utama *Protests* + *Violent demonstration* → `data/processed/spatial_allocation/v2/Protests_Violent_demonstration/` (`enhanced`: 4.526 teralokasi, termasuk 243 dari 246 *Violent demonstration*)
- [X] Kebijakan utama `enhanced`. [Bukti dan skenario sensitivitas](docs/spatial_allocation.md)

## Tahap 5 — Diagnostik Y dan pemilihan pendekatan

- [X] Hitung proporsi wilayah dengan Y utama sementara nol (108/514, sekitar 21,0%)
- [X] Poisson dengan offset log(penduduk) → dispersi Pearson 10,21 dengan 7 X (33,37 tanpa X) → `results/tables/05_dispersion.csv`
- [X] **Putuskan pendekatan:** dispersi berat → Y = log(laju per 100 ribu + 1), OLS dan GWR; NegBin sebagai uji ketahanan

| Hasil                     | Pendekatan          | Non-spasial | Spasial |
| ------------------------- | ------------------- | ----------- | ------- |
| Dispersi ringan (≈ 1–2) | Y = jumlah kejadian | Poisson     | GWPR    |
| Dispersi berat (≫ 2)     | Y = log(laju + 1)   | OLS         | GWR     |

## Tahap 6 — Kumpulkan X dan eksplorasi

- [X] Master 3C lokal mencakup 514 wilayah × 21 kolom, tiga indikator BPS dan empat Y. Skrip serta tes tersedia.
- [X] Baseline kelompok: unduh data X, gabungkan dengan Y berdasarkan kode wilayah → `data/processed/analysis_kabkota.{gpkg,csv}`
- [X] Tangani nilai hilang dan outlier (tidak ada nilai hilang; outlier adalah nilai asli, dipertahankan)
- [X] Cek multikolinearitas (korelasi, VIF): semua VIF < 5, maks 3,93 → `results/tables/06_vif.csv`
- [X] Peta sebaran Y dan X → `results/figures/06_map_y.png`, `06_maps_x.png`
- [X] Moran's I global (I = 0,154; p = 0,001) dan LISA untuk Y → `results/figures/06_lisa.png`
- [X] **Putuskan:** jenis matriks bobot spasial → KNN k=8 (Queen: 31–52 wilayah tanpa tetangga)

## Tahap 7 — Model non-spasial

- [X] Estimasi model global OLS (7 X; R² = 0,331; R² adj = 0,322; AICc = 947,32) → `results/tables/07_ols_*.csv`
- [X] Uji asumsi dan signifikansi koefisien: heteroskedastis (BP p < 0,001) → SE robust HC3; residual tidak normal (JB p < 0,001); kolinearitas rendah (condition number 4,33)
- [X] Moran's I pada residual = 0,183 (p = 0,001) → autokorelasi spasial tersisa, model spasial diperlukan

## Tahap 8 — Model spasial

- [X] Pilih kernel dan bandwidth: adaptive bisquare, AICc → 300 tetangga (dicek dengan interval search)
- [X] Estimasi GWR (R² = 0,462; R² adj = 0,430; AICc = 880,93; Moran's I residual = 0,079) → `results/tables/08_*.csv`
- [X] Uji variabilitas spasial koefisien (Monte Carlo 100 iterasi): semua p ≤ 0,03
- [X] Peta koefisien lokal dan signifikansinya (alpha terkoreksi 0,0138) → `results/figures/08_gwr_coefficients.png`

## Tahap 9 — Perbandingan model

- [X] Bandingkan AICc, R², dan Moran's I residual → GWR lebih baik (ΔAICc = 66; R² 0,33 → 0,46; Moran residual 0,183 → 0,079) → `results/tables/08_model_comparison.csv`
- [X] Interpretasi: di wilayah mana pengaruh X berbeda dan mengapa → draf laporan Bagian V
- [X] Uji ketahanan (lampiran): NegBin global, KNN k=6, empat kebijakan alokasi, *Protests* saja → `results/tables/09_*.csv`; GWR unggul di semua skenario

## Tahap 10 — Penulisan dan finalisasi

- [X] Tulis laporan: pendahuluan, metode, hasil, pembahasan, keterbatasan → `report/laporan.tex` (format IEEE)
- [X] Pastikan notebook bisa dijalankan ulang dari awal
- [X] Lengkapi README dan sumber data
- [X] Pastikan data mentah ACLED tidak ikut ter-commit

---

## Keputusan penting

| Tahap | Keputusan                                   | Status                                                                                                                                           |
| ----- | ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1     | Kategori ACLED dan ambang `geo_precision` | **diputuskan:** *Protests* + *Violent demonstration* presisi 1 (sensitivitas: *Protests* saja)                                       |
| 2     | Variabel X final dan tahun datanya          | **diputuskan** (2024): `log_kepadatan`, `ibukota_prov`, `p_miskin`, `tpt`, `rls`, `log_pengeluaran`, `p_muda`; VIF maks 3,93 |
| 3     | Sumber batas wilayah dan sistem kode        | BIG September 2023 dan master BPS 2025-I                                                                                                         |
| 5     | Y = jumlah (GWPR) atau laju (GWR)           | **diputuskan:** dispersi Pearson 10,21 ≫ 2 → Y = log(laju + 1), OLS + GWR                                                                |
| 6     | Jenis matriks bobot spasial                 | **diputuskan:** KNN k=8, satu komponen terhubung; sensitivitas k=6                                                                         |

## Rekonsiliasi

Keputusan di atas mengikuti alur analisis kelompok, termasuk pembaruan dispersi tujuh prediktor pada `697fc01`. Rekonsiliasi data menggunakan baseline historis `ec274e1`. Spesifikasi gabungan masih menunggu kesepakatan kelompok. Lihat [kontrak rekonsiliasi](docs/reconciliation.md).

### Validasi prediksi spasial

- [X] Memvalidasi OLS dan GWR Gaussian terhadap mgwr dan menjalankan lima fold geografis pada spesifikasi inti. [Validasi core_v1](docs/core_validation.md)
- [X] Menguji grid bandwidth hingga kapasitas latih internal, pita lintang, dan buffer 100 km untuk spesifikasi inti dan tujuh prediktor. Semua 514 kode memperoleh prediksi pada setiap rancangan. [Hasil gabungan dan per fold](docs/predictive_robustness.md)
- [X] Validasi silang spasial pada Y utama (*Protests* + *Violent demonstration*) dengan prosedur yang sama → `scripts/spatial_cv.py`, `results/tables/10_spatial_cv_*.csv`. GWR unggul di ketiga rancangan (RMSE turun 0,71–3,24%). Versi *Protests* saja mereproduksi persis angka `seven_group` di atas.
