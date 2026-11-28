# Ketahanan prediksi antarwilayah

## Metode

Eksperimen predictive_v1 memakai crosswalk 514 wilayah dengan SHA-256 c35c0057e3d710ba785358d9eb7586f754f69b7e0b122b3295fbd4af523a11d4. Respons utama adalah log1p(100000 × y_enhanced / penduduk). Konfigurasi dibekukan sebelum evaluasi. Semua rancangan dilaporkan.

- **core** memakai penduduk BPS Juni 2024, kemiskinan Maret 2024, RLS 2023, dan titik interior komponen terbesar.
- **seven_matched** menambahkan log kepadatan dengan penduduk BPS, ibu kota provinsi, TPT, log pengeluaran dan persentase pemuda. Target, dua prediktor awal, tahun, titik, dan partisi identik dengan core. Bandingkan pasangan ini untuk menilai perluasan X.
- **seven_group** memakai input perolehan ulang untuk konfigurasi kelompok: penduduk dan kepadatan Dukcapil Desember 2024, kemiskinan tabel web, RLS 2024, ibu kota provinsi, TPT, log pengeluaran dan persentase pemuda. Titik mengikuti algoritme kelompok pada geometri utuh. Fold mengikuti koordinat spesifikasi ini. Identitas byte snapshot historis belum diketahui.

Pita bujur menguji transfer barat–timur. Pita lintang menguji arah utara–selatan menggunakan prosedur jumlah anggota seimbang yang sama. Pita lintang dapat memasukkan pulau-pulau berjauhan ke blok yang sama. Rancangan ketiga mempertahankan pita bujur dan mengeluarkan semua data latih berjarak kurang dari **100 km** dari titik uji mana pun. Jarak tetap ini dipilih sebelum evaluasi sebagai uji sensitivitas terhadap tetangga dekat. Buffer juga berlaku di dalam setiap pemisahan internal. Kedekatan dihitung dari titik wakil menggunakan Haversine dengan radius 6.371 km, tanpa memperhitungkan jaringan transportasi.

Lima fold luar dipakai bersama oleh kedua model di dalam setiap spesifikasi. Empat fold internal geografis dibentuk ulang dari wilayah latih luar. Standardisasi hanya memakai baris latih pemisahan terkait. Untuk tiap fold luar, L adalah ukuran latih internal terkecil sesudah buffer. Grid diskret mencakup 32, 48, 64, ... hingga L, ditambah L−8, L−4, L−2, L−1 dan L. Pemilihan k meminimalkan MSE internal gabungan pada kandidat dengan cakupan penuh. Seri persis memakai k terkecil. Koefisien di titik uji dihitung ulang dengan data latih luar dan k terpilih.

k menghitung tetangga pada himpunan latih, dari titik prediksi yang terpisah. Radius kernel adalah jarak ke tetangga ke-k × 1,0000001. Titik dekat radius memiliki bobot sangat kecil. Bahkan saat k = L, bobot bisquare tetap bervariasi. L mencakup seluruh sampel latih pada pemisahan internal terkecil dan kurang dari ukuran latih luar. Pencarian di bawah batas atas berupa grid, sehingga optimum di antara kandidat belum diuji. Bandwidth 64 dari fit penuh core_v1 tetap menjadi catatan kecocokan dalam sampel.

R² gabungan memakai rerata seluruh observasi; R² fold menggunakan rerata fold. Delta adalah GWR dikurangi OLS. Persentase relatif membagi delta dengan metrik OLS. Laju balik dihitung dengan expm1 tanpa clipping dan tanpa koreksi bias rerata. Jumlah prediksi negatif disertakan. Hasil mengukur transfer ruang pada periode yang sama dan tidak menguji signifikansi selisih.

## Reproduksi

Dari root worktree gunakan environment Python 3.12.16 yang sama dengan core_v1.

```powershell
$v = (Resolve-Path ../gwr-indonesia-protest-analysis/.venv/gwr-project).Path
$env:PATH = "$v/Lib/site-packages/pyogrio.libs;" + $env:PATH
$env:PYTHONPATH = (Resolve-Path src).Path
$env:OPENBLAS_NUM_THREADS = '1'
& "$v/Scripts/python.exe" -m unittest discover -s tests
& "$v/Scripts/python.exe" -m scripts.predictive_robustness
```

Gunakan worktree dengan direktori keluaran predictive_v1 belum ada. Skrip menolak menimpa hasil. Konfigurasi ada di research/predictive_robustness.json. Di data/processed/experiments/predictive_v1, metrics.csv berisi hasil per fold dan gabungan, inner_scores.csv menyimpan semua kandidat dan skor internal, oof.csv berisi penugasan fold, kedua prediksi dan jarak per kode. Manifest menyimpan hash input, konfigurasi, implementasi dan keluaran CSV.

## Ringkasan untuk makalah

Pada sembilan kombinasi spesifikasi dan rancangan blok, GWR memberikan RMSE dan MAE gabungan lebih rendah daripada OLS. Penurunan RMSE relatif berkisar 0,76–3,60%. Pada spesifikasi inti, penurunan bertahan pada pita bujur (2,78%), pita lintang (3,53%) dan pita bujur dengan buffer 100 km (2,70%). Seluruh 514 wilayah memperoleh prediksi pada setiap kombinasi. Fold menggunakan wilayah yang sama berulang kali antar-rancangan, sehingga sembilan hasil tersebut tidak independen. Untuk target dan titik yang identik, penambahan lima prediktor juga menurunkan RMSE OOF kedua model di ketiga rancangan.

## Hasil gabungan

| Spesifikasi | Blok | RMSE O/G | Δ RMSE (%) | MAE O/G | Δ MAE (%) | R² O/G | Laju negatif O/G |
|---|---|---|---|---|---|---|---|
| core | longitude | 0.690 / 0.671 | -0.019 (-2.78%) | 0.527 / 0.509 | -0.017 (-3.25%) | 0.083 / 0.133 | 12 / 15 |
| core | latitude | 0.681 / 0.657 | -0.024 (-3.53%) | 0.524 / 0.509 | -0.015 (-2.95%) | 0.108 / 0.170 | 8 / 8 |
| core | longitude_buffer100 | 0.691 / 0.672 | -0.019 (-2.70%) | 0.528 / 0.513 | -0.015 (-2.93%) | 0.082 / 0.131 | 11 / 14 |
| seven_matched | longitude | 0.642 / 0.635 | -0.007 (-1.11%) | 0.494 / 0.476 | -0.017 (-3.53%) | 0.206 / 0.224 | 5 / 19 |
| seven_matched | latitude | 0.615 / 0.607 | -0.009 (-1.39%) | 0.478 / 0.471 | -0.007 (-1.50%) | 0.272 / 0.292 | 1 / 1 |
| seven_matched | longitude_buffer100 | 0.641 / 0.618 | -0.023 (-3.60%) | 0.495 / 0.472 | -0.022 (-4.52%) | 0.208 / 0.264 | 5 / 14 |
| seven_group | longitude | 0.642 / 0.637 | -0.005 (-0.76%) | 0.493 / 0.475 | -0.018 (-3.62%) | 0.203 / 0.215 | 5 / 20 |
| seven_group | latitude | 0.613 / 0.604 | -0.009 (-1.44%) | 0.477 / 0.468 | -0.009 (-1.81%) | 0.272 / 0.293 | 1 / 1 |
| seven_group | longitude_buffer100 | 0.640 / 0.619 | -0.022 (-3.39%) | 0.493 / 0.470 | -0.023 (-4.69%) | 0.206 / 0.259 | 5 / 12 |

## Hasil per fold

O/G menyatakan OLS dan GWR. Jarak adalah minimum, median dan maksimum jarak titik uji ke wilayah latih terdekat dalam km. Cakupan kedua model sama dengan ukuran uji di setiap baris.

| Spesifikasi | Blok | Fold | Latih/uji | k/L | Jarak km | MAE O/G | RMSE O/G | R² O/G |
|---|---|---:|---|---|---|---|---|---|
| core | longitude | 1 | 411/103 | 304/308 | 41.6 / 446.7 / 1060.3 | 0.505 / 0.455 | 0.608 / 0.557 | -0.052 / 0.118 |
| core | longitude | 2 | 411/103 | 272/308 | 25.3 / 219.6 / 425.3 | 0.407 / 0.395 | 0.528 / 0.536 | 0.187 / 0.164 |
| core | longitude | 3 | 411/103 | 256/308 | 18.1 / 174.9 / 377.3 | 0.343 / 0.342 | 0.452 / 0.450 | 0.384 / 0.389 |
| core | longitude | 4 | 411/103 | 208/308 | 18.1 / 256.9 / 541.7 | 0.536 / 0.523 | 0.696 / 0.671 | 0.055 / 0.121 |
| core | longitude | 5 | 412/102 | 301/309 | 30.1 / 671.9 / 2045.8 | 0.846 / 0.836 | 1.025 / 1.004 | -0.139 / -0.091 |
| core | latitude | 1 | 411/103 | 128/308 | 25.2 / 104.3 / 569.5 | 0.411 / 0.375 | 0.537 / 0.501 | 0.199 / 0.302 |
| core | latitude | 2 | 411/103 | 112/308 | 25.2 / 94.0 / 319.9 | 0.440 / 0.482 | 0.586 / 0.627 | 0.114 / -0.016 |
| core | latitude | 3 | 411/103 | 192/308 | 28.8 / 120.2 / 278.0 | 0.615 / 0.575 | 0.784 / 0.737 | 0.065 / 0.173 |
| core | latitude | 4 | 411/103 | 224/308 | 29.8 / 132.7 / 339.3 | 0.634 / 0.612 | 0.816 / 0.772 | 0.134 / 0.225 |
| core | latitude | 5 | 412/102 | 144/309 | 29.8 / 251.4 / 795.5 | 0.520 / 0.498 | 0.635 / 0.609 | -0.004 / 0.078 |
| core | longitude_buffer100 | 1 | 403/103 | 273/277 | 105.4 / 476.2 / 1100.1 | 0.508 / 0.456 | 0.612 / 0.558 | -0.067 / 0.115 |
| core | longitude_buffer100 | 2 | 386/103 | 266/266 | 102.1 / 298.4 / 494.8 | 0.408 / 0.394 | 0.528 / 0.534 | 0.186 / 0.167 |
| core | longitude_buffer100 | 3 | 385/103 | 208/269 | 116.1 / 280.7 / 462.7 | 0.348 / 0.364 | 0.455 / 0.475 | 0.375 / 0.317 |
| core | longitude_buffer100 | 4 | 388/103 | 192/273 | 109.3 / 339.3 / 542.0 | 0.538 / 0.519 | 0.697 / 0.667 | 0.051 / 0.131 |
| core | longitude_buffer100 | 5 | 404/102 | 277/277 | 109.3 / 715.3 / 2073.7 | 0.843 / 0.834 | 1.021 / 0.997 | -0.129 / -0.077 |
| seven_matched | longitude | 1 | 411/103 | 307/308 | 41.6 / 446.7 / 1060.3 | 0.512 / 0.456 | 0.602 / 0.543 | -0.031 / 0.162 |
| seven_matched | longitude | 2 | 411/103 | 272/308 | 25.3 / 219.6 / 425.3 | 0.390 / 0.374 | 0.472 / 0.474 | 0.351 / 0.344 |
| seven_matched | longitude | 3 | 411/103 | 224/308 | 18.1 / 174.9 / 377.3 | 0.340 / 0.316 | 0.467 / 0.434 | 0.341 / 0.431 |
| seven_matched | longitude | 4 | 411/103 | 192/308 | 18.1 / 256.9 / 541.7 | 0.502 / 0.461 | 0.651 / 0.606 | 0.174 / 0.282 |
| seven_matched | longitude | 5 | 412/102 | 208/309 | 30.1 / 671.9 / 2045.8 | 0.727 / 0.777 | 0.916 / 0.972 | 0.092 / -0.023 |
| seven_matched | latitude | 1 | 411/103 | 240/308 | 25.2 / 104.3 / 569.5 | 0.389 / 0.395 | 0.518 / 0.525 | 0.253 / 0.233 |
| seven_matched | latitude | 2 | 411/103 | 192/308 | 25.2 / 94.0 / 319.9 | 0.416 / 0.486 | 0.542 / 0.622 | 0.241 / 0.001 |
| seven_matched | latitude | 3 | 411/103 | 308/308 | 28.8 / 120.2 / 278.0 | 0.540 / 0.498 | 0.673 / 0.638 | 0.312 / 0.380 |
| seven_matched | latitude | 4 | 411/103 | 308/308 | 29.8 / 132.7 / 339.3 | 0.565 / 0.521 | 0.720 / 0.669 | 0.326 / 0.418 |
| seven_matched | latitude | 5 | 412/102 | 272/309 | 29.8 / 251.4 / 795.5 | 0.480 / 0.454 | 0.598 / 0.566 | 0.109 / 0.203 |
| seven_matched | longitude_buffer100 | 1 | 403/103 | 277/277 | 105.4 / 476.2 / 1100.1 | 0.515 / 0.454 | 0.606 / 0.541 | -0.043 / 0.167 |
| seven_matched | longitude_buffer100 | 2 | 386/103 | 266/266 | 102.1 / 298.4 / 494.8 | 0.393 / 0.376 | 0.475 / 0.473 | 0.343 / 0.349 |
| seven_matched | longitude_buffer100 | 3 | 385/103 | 192/269 | 116.1 / 280.7 / 462.7 | 0.340 / 0.334 | 0.466 / 0.436 | 0.345 / 0.426 |
| seven_matched | longitude_buffer100 | 4 | 388/103 | 176/273 | 109.3 / 339.3 / 542.0 | 0.502 / 0.446 | 0.650 / 0.586 | 0.176 / 0.329 |
| seven_matched | longitude_buffer100 | 5 | 404/102 | 277/277 | 109.3 / 715.3 / 2073.7 | 0.726 / 0.754 | 0.910 / 0.930 | 0.102 / 0.063 |
| seven_group | longitude | 1 | 411/103 | 307/308 | 41.6 / 446.7 / 1060.3 | 0.508 / 0.456 | 0.600 / 0.541 | -0.047 / 0.149 |
| seven_group | longitude | 2 | 411/103 | 272/308 | 25.3 / 219.6 / 425.3 | 0.388 / 0.369 | 0.469 / 0.469 | 0.349 / 0.348 |
| seven_group | longitude | 3 | 411/103 | 224/308 | 18.1 / 174.9 / 385.6 | 0.335 / 0.313 | 0.460 / 0.430 | 0.341 / 0.424 |
| seven_group | longitude | 4 | 411/103 | 192/308 | 18.1 / 266.3 / 541.7 | 0.502 / 0.458 | 0.651 / 0.601 | 0.171 / 0.294 |
| seven_group | longitude | 5 | 412/102 | 208/309 | 30.1 / 671.9 / 2045.8 | 0.734 / 0.782 | 0.921 / 0.988 | 0.085 / -0.051 |
| seven_group | latitude | 1 | 411/103 | 256/308 | 21.9 / 104.3 / 569.5 | 0.386 / 0.389 | 0.512 / 0.521 | 0.266 / 0.241 |
| seven_group | latitude | 2 | 411/103 | 192/308 | 21.9 / 94.0 / 268.2 | 0.414 / 0.480 | 0.540 / 0.616 | 0.229 / -0.004 |
| seven_group | latitude | 3 | 411/103 | 308/308 | 28.8 / 120.2 / 259.0 | 0.544 / 0.506 | 0.681 / 0.647 | 0.302 / 0.369 |
| seven_group | latitude | 4 | 411/103 | 308/308 | 29.8 / 133.0 / 302.0 | 0.565 / 0.518 | 0.716 / 0.665 | 0.331 / 0.423 |
| seven_group | latitude | 5 | 412/102 | 272/309 | 29.8 / 220.1 / 736.2 | 0.474 / 0.447 | 0.590 / 0.559 | 0.115 / 0.206 |
| seven_group | longitude_buffer100 | 1 | 403/103 | 277/277 | 105.4 / 476.2 / 1100.1 | 0.511 / 0.453 | 0.603 / 0.538 | -0.059 / 0.156 |
| seven_group | longitude_buffer100 | 2 | 386/103 | 268/268 | 102.1 / 298.4 / 494.8 | 0.390 / 0.371 | 0.471 / 0.467 | 0.341 / 0.354 |
| seven_group | longitude_buffer100 | 3 | 385/103 | 176/271 | 116.1 / 280.7 / 465.7 | 0.335 / 0.331 | 0.460 / 0.434 | 0.343 / 0.413 |
| seven_group | longitude_buffer100 | 4 | 389/103 | 176/274 | 109.3 / 312.6 / 541.7 | 0.502 / 0.440 | 0.650 / 0.578 | 0.173 / 0.346 |
| seven_group | longitude_buffer100 | 5 | 405/102 | 273/277 | 109.3 / 715.3 / 2062.6 | 0.731 / 0.759 | 0.914 / 0.942 | 0.100 / 0.043 |

## Pembaruan: Y utama Protests + Violent demonstration

Hasil di atas memakai Y *Protests* saja. Validasi silang pada Y utama dijalankan dengan prosedur yang sama (fungsi `split`, `grid`, `blocks`, `design`, `local` dari `predictive_robustness.py` dan `validate_core.py`) melalui `scripts/spatial_cv.py`, langsung pada `data/processed/analysis_kabkota.gpkg`. Untuk Y *Protests* saja, skrip itu mereproduksi persis angka `seven_group`. Hasil: `results/tables/10_spatial_cv_metrics.csv`.

| Blok | RMSE O/G | Delta RMSE (%) | MAE O/G | Delta MAE (%) | R2 O/G |
|---|---|---|---|---|---|
| longitude | 0.656 / 0.651 | -0.71 | 0.505 / 0.487 | -3.60 | 0.194 / 0.205 |
| latitude | 0.623 / 0.610 | -2.13 | 0.485 / 0.473 | -2.42 | 0.272 / 0.302 |
| longitude_buffer100 | 0.654 / 0.633 | -3.24 | 0.505 / 0.482 | -4.50 | 0.198 / 0.249 |
