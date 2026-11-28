# Roadmap

Pemodelan Spasial Sebaran Aksi Protes di Indonesia Tahun 2024–2025:
Perbandingan Model Non-Spasial dan Model Spasial.

Kerjakan berurutan. Tahap 2 (literatur & variabel X) boleh berjalan paralel
dengan Tahap 1–3.

---

## Tahap 0 — Persiapan

- [x] Struktur repository
- [x] Git lokal
- [x] Ekstrak ACLED lokal dengan hash terverifikasi
- [x] Pasang Python 3.12 dan buat `venv`
- [x] Pasang pustaka: `pandas`, `geopandas`, `statsmodels`, `libpysal`, `esda`, `mgwr`, `matplotlib`

## Tahap 1 — Audit data ACLED

Notebook: `notebooks/01_data_audit.ipynb`

- [x] Periksa jumlah kejadian (4.978 = 4.415 *Protests* + 563 *Riots*)
- [x] Periksa rentang tanggal, koordinat, dan nilai hilang
- [x] Tinjau `geo_precision` dan `sub_event_type`
- [ ] **Putuskan:** kategori ACLED dan ambang `geo_precision` (menunggu kesepakatan kelompok)
  - Usulan Y utama: *Protests* + *Violent demonstration* (tanpa *Mob violence*), presisi 1
  - Uji sensitivitas: *Protests* saja, presisi 1 (definisi pipeline spasial saat ini)
  - Alasan: *Violent demonstration* tetap aksi protes (kelompok *Demonstrations* di ACLED);
    74 dari 246 kejadiannya terjadi pada Agustus 2025. Presisi 3 hanya sampai tingkat
    provinsi sehingga tidak dapat dialokasikan ke kab/kota.
  - Jika disetujui, alokasi spasial Tahap 4 perlu dijalankan ulang dengan kategori tambahan.

Temuan penting: `admin2` ACLED tidak membedakan kabupaten vs kota bernama sama
(mis. Bandung) → Tahap 4 wajib memakai spatial join.

## Tahap 2 — Literatur dan variabel penjelas (X)

- [x] Kumpulkan artikel rujukan (protes, GWR/GWPR) → `research/literature_review/literature_matrix.csv` (abstrak terverifikasi; teks lengkap belum dibaca)
- [x] Susun daftar kandidat X beserta dasar teorinya → `research/variable_selection/`
- [x] Cek ketersediaan setiap X di level kab/kota untuk tahun yang sesuai (2024, 514/514)
- [x] **Putuskan:** daftar X final dan tahun datanya (usulan, lihat tabel keputusan)

## Tahap 3 — Data spasial dan penduduk

- [x] Validasi BIG September 2023 terhadap master BPS 2025 semester I untuk 514 kabupaten/kota di 38 provinsi (Milestone 2A)
- [x] Ambil jumlah penduduk per kab/kota (Dukcapil Des 2024, Kepmendagri 300.2.2-2138/2025) → `data/processed/population_kabkota.csv`
- [x] Pastikan kode wilayah konsisten di semua file (bukan berdasarkan nama)
- [x] Dokumentasikan wilayah Papua pascapemekaran dan karantina fitur BIG dengan identitas belum pasti

## Tahap 4 — Spatial join dan agregasi

- [x] Uji titik-dalam-poligon dan rekonsiliasi 4.415 ID *Protests* (Milestone 2B)
- [x] Pisahkan enam titik di luar poligon utama dan 18 kejadian Jakarta - Unspecified
- [x] Bentuk empat Y berversi dengan nol untuk wilayah tanpa rekaman teralokasi menurut kebijakannya (Milestone 2C)
- [x] Simpan tabel 514 wilayah, ledger, daftar tinjauan dan rekonsiliasi di `data/processed/spatial_allocation/v2/Protests/`
- [ ] Kelompok mengesahkan definisi penelitian. Y utama sementara menggunakan `enhanced`. [Bukti dan skenario sensitivitas](docs/spatial_allocation.md)

## Tahap 5 — Diagnostik Y dan pemilihan pendekatan

- [x] Hitung proporsi wilayah dengan Y utama sementara nol (114/514, sekitar 22,18%)
- [x] Poisson dengan offset log(penduduk) → dispersi Pearson 9,79 dengan 7 X (31,85 tanpa X) → `results/tables/05_dispersion.csv`
- [x] **Putuskan pendekatan:** dispersi berat → Y = log(laju per 100 ribu + 1), OLS dan GWR; NegBin sebagai uji ketahanan

| Hasil | Pendekatan | Non-spasial | Spasial |
| --- | --- | --- | --- |
| Dispersi ringan (≈ 1–2) | Y = jumlah kejadian | Poisson | GWPR |
| Dispersi berat (≫ 2) | Y = log(laju + 1) | OLS | GWR |

## Tahap 6 — Kumpulkan X dan eksplorasi

- [x] Master 3C lokal mencakup 514 wilayah × 21 kolom, tiga indikator BPS dan empat Y. Skrip serta tes tersedia.
- [x] Baseline kelompok: unduh data X, gabungkan dengan Y berdasarkan kode wilayah → `data/processed/analysis_kabkota.{gpkg,csv}`
- [x] Tangani nilai hilang dan outlier (tidak ada nilai hilang; outlier adalah nilai asli, dipertahankan)
- [x] Cek multikolinearitas (korelasi, VIF): semua VIF < 5, maks 3,93 → `results/tables/06_vif.csv`
- [x] Peta sebaran Y dan X → `results/figures/06_map_y.png`, `06_maps_x.png`
- [x] Moran's I global (I = 0,151; p = 0,001) dan LISA untuk Y → `results/figures/06_lisa.png`
- [x] **Putuskan:** jenis matriks bobot spasial → KNN k=8 (Queen: 31–52 wilayah tanpa tetangga)

## Tahap 7 — Model non-spasial

- [x] Estimasi model global OLS (7 X; R² = 0,331; R² adj = 0,322; AICc = 931,10) → `results/tables/07_ols_*.csv`
- [x] Uji asumsi dan signifikansi koefisien: heteroskedastis (BP p < 0,001) → SE robust HC3; residual tidak normal (JB p < 0,001); kolinearitas rendah (condition number 4,33)
- [x] Moran's I pada residual = 0,184 (p = 0,001) → autokorelasi spasial tersisa, model spasial diperlukan

## Tahap 8 — Model spasial

- [x] Pilih kernel dan bandwidth: adaptive bisquare, AICc → 313 tetangga (dicek dengan profil AICc dan interval search)
- [x] Estimasi GWR (R² = 0,453; R² adj = 0,422; AICc = 870,10; Moran's I residual = 0,088) → `results/tables/08_*.csv`
- [x] Uji variabilitas spasial koefisien (Monte Carlo 100 iterasi): semua p ≤ 0,04
- [x] Peta koefisien lokal dan signifikansinya (alpha terkoreksi 0,0144) → `results/figures/08_gwr_coefficients.png`

## Tahap 9 — Perbandingan model

- [x] Bandingkan AICc, R², dan Moran's I residual → GWR lebih baik (ΔAICc = 61; R² 0,33 → 0,45; Moran residual 0,184 → 0,088) → `results/tables/08_model_comparison.csv`
- [ ] Interpretasi: di wilayah mana pengaruh X berbeda dan mengapa
- [x] Uji ketahanan (lampiran): NegBin global, KNN k=6, empat kebijakan Y → `results/tables/09_*.csv`; GWR unggul di semua skenario

## Tahap 10 — Penulisan dan finalisasi

- [ ] Tulis laporan: pendahuluan, metode, hasil, pembahasan, keterbatasan
- [ ] Pastikan notebook bisa dijalankan ulang dari awal
- [ ] Lengkapi README dan sumber data
- [ ] Pastikan data mentah ACLED tidak ikut ter-commit

---

## Keputusan penting

| Tahap | Keputusan | Status |
| --- | --- | --- |
| 1 | Kategori ACLED dan ambang `geo_precision` | terbuka; pipeline sementara memakai *Protests* presisi 1; usulan: *Protests* + *Violent demonstration* presisi 1 (sensitivitas: *Protests* saja) |
| 2 | Variabel X final dan tahun datanya | **diputuskan** (2024): `log_kepadatan`, `ibukota_prov`, `p_miskin`, `tpt`, `rls`, `log_pengeluaran`, `p_muda`; VIF maks 3,93 |
| 3 | Sumber batas wilayah dan sistem kode | BIG September 2023 dan master BPS 2025-I |
| 5 | Y = jumlah (GWPR) atau laju (GWR) | **diputuskan:** dispersi Pearson 9,79 ≫ 2 → Y = log(laju + 1), OLS + GWR |
| 6 | Jenis matriks bobot spasial | **diputuskan:** KNN k=8, satu komponen terhubung; sensitivitas k=6 |

## Rekonsiliasi
Keputusan di atas mengikuti alur analisis kelompok, termasuk pembaruan dispersi tujuh prediktor pada `697fc01`. Rekonsiliasi data menggunakan baseline historis `ec274e1`. Spesifikasi gabungan masih menunggu kesepakatan kelompok. Lihat [kontrak rekonsiliasi](docs/reconciliation.md).

### Validasi prediksi spasial

- [x] Memvalidasi OLS dan GWR Gaussian terhadap mgwr dan menjalankan lima fold geografis pada spesifikasi inti. [Validasi core_v1](docs/core_validation.md)
- [x] Menguji grid bandwidth hingga kapasitas latih internal, pita lintang, dan buffer 100 km untuk spesifikasi inti dan tujuh prediktor. Semua 514 kode memperoleh prediksi pada setiap rancangan. [Hasil gabungan dan per fold](docs/predictive_robustness.md)
