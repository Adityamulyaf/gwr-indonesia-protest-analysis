# Validasi model inti v1

Eksperimen menggunakan usulan master v2, dengan respons log1p(100000 × y_enhanced / penduduk BPS Juni 2024), kemiskinan Maret 2024 dan RLS 2023. Satu unit koefisien menyatakan perubahan prediksi log-laju untuk kenaikan satu simpangan baku prediktor ketika prediktor lain tetap. Acuan tujuh prediktor tersimpan pada ec274e1. Hasil baru menggunakan input rekonsiliasi dan spesifikasi tersendiri.

## Contoh hitung manual

Untuk x = (0, 1, 2), y = (1, 2, 4) dan intersep, persamaan normal OLS adalah 3a + 3b = 7 dan 3a + 5b = 10. Maka b = 3/2, a = 5/6. Prediksi pada x = 1 adalah 7/3 dan residual −1/3. Jumlah kuadrat residual adalah 1/6. Dengan W diagonal (1,1,0), hanya dua titik pertama berkontribusi sehingga a = b = 1.

Untuk contoh GWR dengan intersep saja, ambil tiga titik pada jarak 0, 1, 2 km dari lokasi prediksi. Bandwidth 2 km memberi bobot bisquare (1, 9/16, 0). Intersep lokal sekaligus prediksi adalah (1 + 2 × 9/16)/(1 + 9/16) = 34/25 = 1,36. Dalam kode, radius tetangga ke-k dikalikan 1,0000001 sesuai mgwr. Tetangga tepat di radius nominal mendapat bobot positif yang sangat kecil.

Untuk beberapa prediktor, minimalkan jumlah wᵢⱼ(yⱼ−xⱼβᵢ)² dengan least squares pada √Wᵢ X dan √Wᵢ y. Wᵢ direpresentasikan dengan vektor diagonal. Rank dan rasio singular value terbesar terhadap terkecil dihitung pada desain berbobot. Setiap baris S memetakan seluruh y latih ke satu prediksi. Pada titik latih, ŷ = Sy. Dengan n observasi, t = tr(S), AICc Gaussian = n log(2π RSS/n) + n(n+t)/(n−2−t). Tes membandingkan koefisien, prediksi, S, trace, RSS, R² dan AICc dengan mgwr 2.2.1 pada toleransi absolut 10⁻⁹ dan relatif 10⁻⁸. Pemeriksaan di dataset penuh mendahului prediksi silang.

## Reproduksi

Dari root worktree, gunakan Python 3.12.16 environment proyek dengan mgwr 2.2.1 serta constraints requirements-spatial.txt. Konfigurasi dan SHA-256 CSV ada di research/core_experiment.json.

```powershell
$v = (Resolve-Path ../gwr-indonesia-protest-analysis/.venv/gwr-project).Path
$env:PATH = "$v/Lib/site-packages/pyogrio.libs;" + $env:PATH
$env:PYTHONPATH = (Resolve-Path src).Path
& "$v/Scripts/python.exe" -m unittest discover -s tests
& "$v/Scripts/python.exe" -m scripts.validate_core
```

Direktori lokal data/processed/experiments/core_v1 menyimpan in_sample.csv, ols.csv, local_coefficients.csv, cv.csv dan oof.csv. oof.csv menyimpan kode, fold, respons observasi, kedua prediksi dan jarak ke wilayah latih terdekat. Perintah menulis ulang keluaran eksperimen ini. Waktu komputasi CV mencakup standardisasi, tuning dan prediksi setiap model setelah matriks jarak bersama tersedia.

## Desain dan keterbatasan

Titik interior komponen terbesar diurutkan menurut bujur, dengan kode BPS sebagai pemecah seri. Lima pita bujur berurutan memiliki jumlah wilayah seimbang. Pembagian mencakup 514 kode, masing-masing sekali sebagai uji. Jarak Haversine memakai radius 6.371 km. Moran residual memakai delapan tetangga terdekat, diagonal nol dan bobot 1/8. Statistik Moran dilaporkan secara deskriptif.

Bandwidth penuh dipilih berdasarkan AICc pada grid yang dibekukan. Di dalam setiap fold luar, wilayah latih dibagi kembali menjadi empat pita. Pemilihan k meminimalkan MSE validasi dalam gabungan dengan cakupan penuh; kandidat lebih besar dari set latih internal terkecil disisihkan. Statistik standardisasi dihitung ulang di setiap set latih internal dan eksternal. Prediksi lokal memakai desain dan respons latih serta jarak dari titik uji. Rank yang tidak penuh menghasilkan prediksi hilang dan mengurangi cakupan. Setiap kandidat yang gagal pada validasi internal gugur.

Median jarak uji ke tetangga latih terdekat per fold adalah 447, 220, 175, 257 dan 672 km. Tidak ada buffer minimum yang dipaksakan. Fold kelima mencapai jarak 2.046 km. Kelima fold memilih 256 tetangga, batas atas grid yang layak untuk validasi internal. Eksperimen mendatang dapat memperhalus grid ke arah batas ukuran latih, menggeser orientasi blok atau menambahkan buffer. Angka CV mengukur transfer ke pita geografis pada periode yang sama. Lima blok tunggal belum memberikan ukuran presisi selisih performa.

RMSE, MAE dan R² utama dihitung pada skala log-laju. R² setiap fold menggunakan rerata observasi uji fold itu sebagai acuan deskriptif. R² gabungan memakai rerata seluruh observasi. Evaluasi laju menerapkan expm1 pada prediksi secara langsung. Karena transformasi nonlinear, nilai itu belum mengoreksi bias untuk rerata laju. Prediksi negatif dipertahankan dan dihitung. Koefisien lokal bersifat deskriptif dan dapat mencerminkan heterogenitas, ketidakpastian alokasi, atau perbedaan pelaporan kejadian.
