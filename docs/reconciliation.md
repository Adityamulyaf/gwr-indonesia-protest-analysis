# Rekonsiliasi master 3C dan baseline kelompok

Snapshot lokal `9ed16c7` menyimpan kode, tes dan dokumentasi 3A–3C. Baseline model, notebook, tabel dan gambar kelompok tetap dapat diacu melalui `ec274e1`. Worktree rekonsiliasi menyimpan hasil baru di `data/processed/reconciliation/v2/`. Versi v1 merupakan hasil antara saat IPM masih kosong. Status identitas historis input kelompok masih terbuka.

## Reproduksi

Jalankan dari worktree rekonsiliasi. Argumen pertama menunjuk ke cadangan yang berisi subdirektori `data/` dengan master 3C, master SIG BPS, dan GeoPackage BIG. Direktori input perolehan ulang adalah `data/raw/reconciliation/`. Berkas sumber hanya dibaca. Untuk edisi berbeda, gunakan `--raw` dan `--out` dengan direktori terpisah.

```powershell
$venv = (Resolve-Path ../gwr-indonesia-protest-analysis/.venv/gwr-project).Path
$env:PATH = "$venv/Lib/site-packages/pyogrio.libs;" + $env:PATH
$env:PYTHONPATH = (Resolve-Path src).Path
& "$venv/Scripts/python.exe" -B -m scripts.reconcile_dataset ../backup_3C_9ed16c7
& "$venv/Scripts/python.exe" -B -m unittest discover -s tests
```

`crosswalk.csv` memakai kode BPS empat digit sebagai kunci. `validation.json` memuat SHA-256 tiap input dan CSV akhir, sumber BPS, kategori tabel, tahun data, pembaruan yang dicatat BPS, kelengkapan dan selisih hasil. Reproduksi dari snapshot yang sama menghasilkan CSV identik. Jika input kelompok asli tersedia kelak, simpan sebagai edisi baru dan bandingkan nilai per kode beserta hash masing-masing format.

## Data dan satuan

| Kolom atau kelompok | Arti dan verifikasi |
|---|---|
| Empat kolom `y_*` | Hitungan Protests selama 20 Oktober 2024–16 November 2025 dari master lokal. Total konservatif 3.165, ambiguitas terselesaikan 3.953, enhanced 4.283, permisif 4.391. Untuk enhanced, kode dan nilai cocok pada 514 baris tabel LISA kelompok. Tiga skenario lain dapat dibandingkan pada tingkat total dengan `09_robustness_models.csv`. |
| `population_bps_jun2024`, `population_dukcapil_des2024` | Jiwa. Proyeksi BPS pertengahan tahun dan registrasi Dukcapil semester II memiliki metode dan tanggal acuan berbeda. Selisih D−B disimpan per kode. |
| `poverty_pct_2024_publication`, `poverty_pct_2024_web` | Persen penduduk miskin, Maret 2024. Publikasi BPS dalam master 3C dan perolehan ulang variabel 621 memberikan nilai yang sama untuk 514 kode. |
| `rls_2023`, `rls_2024` | Tahun sekolah. Tahun ukur dipisahkan. RLS 2024 menggunakan var 415, kategori 0. |
| `tpt_pct_2024`, `youth_pct_2024` | Persen angkatan kerja menganggur (Agustus, var 2824 kategori 585), serta persen penduduk berumur 15–24 (var 2790, kategori 27 dan 28 dibagi total kategori 23). Depok 3276 memiliki TPT 6,27%. |
| `expenditure_2024_thousand_rp`, `ipm_2024` | Pengeluaran per kapita disesuaikan dalam ribu rupiah/orang/tahun (var 416) dan indeks IPM seri var 413 (Simeulue 69,01). Identitas seri penting saat membandingkan IPM dengan publikasi lain. |
| `area_km2`, `log_kepadatan`, `log_pengeluaran`, `ibukota_prov` | Luas geometri di EPSG:6933, log natural jiwa Dukcapil/km², log natural pengeluaran dalam satuan sumber, serta 38 indikator ibu kota bernilai satu. Untuk sensitivitas populasi yang mengubah kepadatan, hitung ulang kepadatan dari sumber yang dipilih. |
| Koordinat, laju, kualitas | Dua pasang titik WGS84 (bujur, lintang), perpindahan geodesik WGS84 dalam km, centroid dan flag multipolygon. Laju diterbitkan dan laju direkonstruksi dalam kejadian per 100.000 penduduk selama periode pengamatan. Status promosi dan hitungan kandidat diwarisi dari 3C. |

Kunci, nama kabupaten/kota dan provinsi induk cocok dengan master, geometri dan tabel LISA. Penulisan nama antarinstansi dapat berbeda, misalnya kode 1277. Pencocokan Dukcapil mengikuti kode PUM dalam relasi SIG BPS. Setiap kode PUM memiliki satu pasangan dan jumlah pria ditambah wanita sama dengan jumlah penduduk. Tabel silang berisi 514 baris × 40 kolom, 38 provinsi, tanpa nilai hilang.

Enam tabel BPS diperoleh kembali dari situs publik pada 28 November 2026 melalui `node scripts/download_bps_population.mjs --reconciliation`. Lima respons pemilih tahun dan satu halaman IPM dengan data tersemat diarsipkan secara lokal. JSON mencatat URL dan tanggal akses tiap tabel. Jejak kode tersedia pada [tabel IPM BPS](https://www.bps.go.id/id/statistics-table/2/NDEzIzI%3D/-metode-baru--indeks-pembangunan-manusia--ipm-.html).

SQL Dukcapil yang dibaca sebagai teks berasal dari salinan komunitas pada revisi `51994c566f7fe1f02331bc9ffdedd0552aa4a43c`. Simpan byte asli ke `dukcapil/wilayah_penduduk.sql` dan metadata URL, revisi, SHA-256, serta waktu akses ke `dukcapil/provenance.json`. Header mengacu ke Kepmendagri 2138/2025. Agregasi menurut prefiks PUM menghasilkan Gorontalo 1.250.960 dan Papua Barat Daya 623.186, sesuai lampiran awal. Pada lampiran perubahan 2430/2025 kedua angka menjadi 1.250.560 dan 631.166. Total nasional pada kedua dokumen adalah 284.973.643. Gunakan label edisi awal untuk salinan ini. [SQL pada revisi tetap](https://github.com/cahyadsn/wilayah/blob/51994c566f7fe1f02331bc9ffdedd0552aa4a43c/db/wilayah_penduduk.sql) · [Lampiran awal](https://data.blitarkab.go.id/public/assets/upload/pdf/regulasi/Keputusan_Menteri_Dalam_Negeri_Nomor_300.2.2-2138_Tahun_2025.pdf) · [Lampiran perubahan](https://jdih.sumutprov.go.id/assets/reg/1753776905441_KEPMEN_NOMOR_300222430_TAHUN_2025.pdf).

## Bukti kesesuaian dan batas verifikasi

- Populasi BPS 281.603.799 dan Dukcapil 284.973.643 jiwa. Dukcapil lebih tinggi di 336 wilayah dan lebih rendah di 178 wilayah. Selisih ekstrem terdapat di Depok (−152.723) dan Jakarta Timur (+144.407). Perbedaan dua sumber tersebut mencampur perbedaan metode dan periode.
- Seluruh laju enhanced cocok dengan tabel LISA pada toleransi absolut 10⁻¹⁰. Pada 400 wilayah dengan Y positif, laju menguji penyebut. Pada 114 wilayah lainnya, setiap penyebut positif memberikan laju nol.
- Tujuh X pada konfigurasi model kelompok cocok dengan seluruh statistik deskriptif publikasi kelompok sampai batas pembulatan tiga desimal. Kesamaan statistik agregat belum mengidentifikasi nilai historis per baris. Arsip WebAPI asli, tabel input analisis dan manifest dari mesin kelompok belum tersedia.
- Dengan geometri lokal dan algoritme GWR kelompok, 13 titik bergeser lebih dari satu meter dibanding titik 3C. Pergeseran maksimum 211,445 km terdapat pada Raja Ampat (9201). Kedua cara memakai EPSG:6933 untuk membentuk titik. 3C mengambil titik interior pada komponen terbesar, sedangkan GWR kelompok memakai geometri utuh. Koordinat remote dalam CSV merupakan hasil rekonstruksi.
- Matriks gabungan berisi 21 karya dan 15 kandidat. McCarthy–Zald memiliki DOI sama pada dua daftar. TPT dan kemiskinan memiliki definisi sepadan. Tahun RLS dan rasio Gini, serta sumber dan transformasi kepadatan dipertahankan terpisah. Baseline eksperimen tetap terdokumentasi di roadmap.

## Spesifikasi sementara untuk dibahas kelompok

1. Gunakan `y_enhanced` dan penduduk BPS Juni 2024. Untuk membandingkan OLS dan GWR Gaussian, gunakan respons identik zᵢ = ln(1 + 100.000 Yᵢ/Pᵢ). Laju mencakup seluruh jendela observasi. Model inti menggunakan kemiskinan Maret 2024 dan RLS 2023. Populasi berperan sebagai penyebut. Nyatakan hubungan sebagai asosiasi lintas wilayah.
2. Gunakan RLS 2024 sebagai pengganti RLS 2023 untuk sensitivitas periode. Model diperluas dapat menguji TPT, status ibu kota, kepadatan, pengeluaran dan proporsi usia muda. Tetapkan spesifikasi sebelum membandingkan performa. Evaluasi redundansi RLS, pengeluaran, dan IPM serta kolinearitas lokal. Ubah kebijakan Y, populasi, dan pilihan titik satu faktor per pembandingan. Untuk sensitivitas penyebut murni, tahan matriks X tetap.
3. Ambil satu tabel titik yang diurutkan menurut kode BPS dengan titik interior komponen terbesar dari 3C. Gunakan bujur/lintang dan jarak lingkaran besar dengan radius bumi serta aturan ikatan yang sama untuk KNN, GWR, blok dan buffer. EPSG:6933 digunakan untuk luas. Simpan urutan kode beserta matriks bobot dan uji apakah kedekatan lintas laut masuk akal.
4. Validasi matematika pada pekerjaan selanjutnya. Uji jumlah baris bobot Moran terstandardisasi = 1, diagonal nol, dan keselarasan urutan residual. Cocokkan hasil OLS dengan solusi kuadrat terkecil dan residual; cek GWR pada lokasi i dengan regresi berbobot Wᵢ, rank, kondisi lokal, RSS dan tr(S). Bandingkan AICc hanya pada keluarga, respons dan sampel yang sama. Untuk sensitivitas hitungan NB2 gunakan log μᵢ = log Pᵢ + Xᵢβ dan Var(Yᵢ) = μᵢ + αμᵢ². Laporkan satuan offset dan perbedaan skala hasil.
5. Pisahkan kecocokan dalam sampel (R², RSS, AICc dan Moran residual) dari kemampuan prediksi. Pratetapkan blok geografis dari koordinat, simpan penugasan fold per kode, dan pakai fold luar yang identik untuk OLS/GWR. Gunakan validasi blok dalam data latih untuk memilih bandwidth. Estimasikan standardisasi dan koefisien hanya pada wilayah latih. Prediksi GWR di titik uji dari tetangga latih, catat wilayah dengan tetangga kurang atau ekstrapolasi. Laporkan cakupan, MAE dan RMSE per fold dan gabungan pada respons yang sama, lalu periksa sensitivitas ukuran blok, buffer spasial dan wilayah kepulauan. Belum ada estimasi ulang atau skor validasi silang pada tahap ini.
