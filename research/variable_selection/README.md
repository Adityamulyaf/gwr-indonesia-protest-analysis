# Kerangka teori dan pemilihan variabel X

Variabel penjelas dipilih dari empat pendekatan dalam studi gerakan sosial.
Setiap variabel harus (1) punya dasar teori, (2) tersedia untuk 514 kab/kota,
dan (3) berasal dari tahun yang sama atau mendekati periode protes (2024).

| Pendekatan teori | Gagasan inti | Variabel | Referensi |
| --- | --- | --- | --- |
| **Grievance / deprivasi relatif** | Protes muncul dari keluhan, yaitu kesenjangan antara harapan dan kondisi ekonomi yang dialami | `p_miskin`, `tpt` | Gurr (1970); Kurer dkk. (2019); Brancati (2014) |
| **Mobilisasi sumber daya** | Keluhan saja tidak cukup; protes butuh sumber daya, jaringan, dan kemudahan koordinasi | `log_kepadatan`, `rls`, `log_pengeluaran` | McCarthy & Zald (1977); Dalton dkk. (2010); Wallace (2013) |
| **Demografi / youth bulge** | Kelompok muda yang besar menambah orang yang punya waktu dan alasan untuk ikut aksi | `p_muda` | Urdal (2006) |
| **Struktur kesempatan politik** | Protes diarahkan ke tempat dan institusi yang membuat keputusan | `ibukota_prov` | Eisinger (1973) |

`tpt` juga terkait konsep *ketersediaan biografis* (McAdam 1986): orang tanpa
ikatan kerja lebih tersedia untuk ikut aksi. Konsep ini berasal dari studi tingkat
individu, sehingga di level kab/kota dipakai sebagai dasar konsep, bukan bukti langsung.

## Ketegangan antarteori yang diuji

Teori grievance memperkirakan wilayah **miskin** lebih banyak protes, sedangkan
teori sumber daya memperkirakan wilayah **maju dan terdidik** lebih banyak protes.
Karena itu arah `p_miskin` dan `log_pengeluaran` ditulis `+/-`. Model global
menunjukkan arah rata-rata, sedangkan GWR menguji apakah arah itu **berbeda
antarwilayah**. Ini motivasi utama memakai model spasial.

## Variabel yang tidak dipakai

- Jumlah perguruan tinggi/mahasiswa dan akses internet: relevan untuk protes 2025 yang digerakkan mahasiswa, tetapi belum terverifikasi lengkap pada 514 kab/kota untuk spesifikasi ini. `p_muda` dipakai sebagai proksi kasar; dicatat sebagai keterbatasan.
- `ipm`: gabungan `rls` dan pengeluaran, jadi kolinear bila dipakai bersama; disimpan sebagai alternatif.
- `gini`: tidak tersedia secara nasional di level kab/kota.

Rincian definisi, satuan, dan sumber data ada di `variable_candidates.csv`.
Daftar pustaka lengkap ada di `../literature_review/literature_matrix.csv`.


# Milestone 3A — Pemilihan indikator dan kelayakan data

## Hasil akuisisi Milestone 3B, 28 November 2026

Tabel lokal `data/processed/indicators/v1/X.csv` berisi 514 identitas dan **514 observasi lengkap** untuk tiga indikator inti. Setiap provinsi memiliki nilai sebanyak jumlah wilayah dalam master, termasuk enam wilayah Jakarta dan 42 wilayah pada enam provinsi Papua. Jumlah kode asing setelah rekonsiliasi, kode hilang, duplikat, nilai di luar rentang, dan nilai kosong semuanya nol. Bagian 3A di bawah merupakan catatan feasibility sebelum akuisisi.

| Kolom | Wilayah valid | Mean | Median | SD sampel | Minimum | Maksimum |
|---|---:|---:|---:|---:|---:|---:|
| population_2024 (jiwa) | 514 | 547.867,31 | 298.719 | 648.960,57 | 24.527 | 5.682.303 |
| poverty_pct_2024 (%) | 514 | 11,17 | 9,32 | 7,07 | 2,23 | 41,42 |
| mean_years_schooling_2023 (tahun) | 514 | 8,65 | 8,53 | 1,61 | 1,71 | 13,04 |

Setiap wilayah berbobot satu pada ringkasan ini. Populasi adalah 142.188.647 laki-laki ditambah 139.415.152 perempuan, total 281.603.799 jiwa. Masing-masing komponen sama dengan total nasional yang disajikan sumber. Pemilih tahun BPS perlu dioperasikan secara eksplisit. Kedua tabel nasional menyebut proyeksi SP2020, menyediakan angka bulat, dan mencatat tanggal pembaruan pada Agustus 2026. Tanggal rilis pertama tabel tidak tercantum. Seri ini merupakan data retrospektif. Juni 2024 dikonfirmasi pada pembanding BPS Simeulue, dengan komponen 50.550 dan 48.083 jiwa, sesuai kedua tabel nasional. [Tabel laki-laki](https://www.bps.go.id/id/statistics-table/2/Mjc5MSMy/jumlah-penduduk-laki-laki-menurut-kabupaten-kota-dan-kelompok-umur.html) · [Tabel perempuan](https://www.bps.go.id/id/statistics-table/2/Mjc5MiMy/jumlah-penduduk-perempuan-menurut-kabupaten-kota-dan-kelompok-umur.html)

**Rekonsiliasi sumber.** Setiap tabel penduduk memuat 579 entri wilayah, terdiri dari 39 agregat, 514 kode aktif dan 26 kode lama Papua. Semua 26 nilai per jenis kelamin dicocokkan dengan kode baru melalui nama, jenis wilayah, dan provinsi induk sebelum pemekaran. Nilai yang bersesuaian identik. Kedua representasi tersimpan dalam `population_source_rows.csv`. Penjumlahan hanya memakai kode aktif. Kode BPS harus dibaca sebagai teks. Nilai sumber sudah dalam jiwa sehingga penghitungan tidak memerlukan pembulatan atau perkalian dengan 1.000.

**Ekstraksi PDF.** Tabel 2 kemiskinan (halaman berkas 23–40) memuat 514 daerah dan 38 subtotal provinsi di bawah kelompoknya. Lampiran 2 IPM (halaman berkas 162–177) memuat 514 daerah, 34 induk lama di atas kelompok dan satu total nasional. Tata letak biasa menggeser beberapa kolom. Gunakan Xpdf 4.06 dengan opsi `-table -nodiag -enc UTF-8`. Baris bersambung diperiksa pada nama Penukal Abab Lematang Ilir, Pangkajene dan Kepulauan, Ogan Komering Ulu Selatan, serta tiga wilayah Bolaang Mongondow. Dua referensi independen 3A cocok, Kabupaten Bogor 7,05% dan Kota Bogor 10,64 tahun. Nilai mentah, nama sumber, nomor halaman, provinsi sumber dan kode tujuan disimpan per baris. RLS dari induk lama Papua Barat dan Papua dicocokkan ke keluarga provinsi penerus hanya jika nama kabupaten/kota cocok secara unik. Kamus alias eksplisit ada dalam modul. [Kemiskinan Maret 2024](https://www.bps.go.id/id/publication/2024/11/29/d2848c3990f081182125a416/data-dan-informasi-kemiskinan-kabupaten-kota-tahun-2024.html) · [IPM 2023](https://www.bps.go.id/id/publication/2024/05/13/8f77e73a66a6f484c655985a/indeks-pembangunan-manusia-2023.html)

**Evaluasi TPT.** Publikasi nasional Sakernas Agustus 2024 diterbitkan 9 Desember 2024. Desain surveinya mendukung estimasi kabupaten/kota. Pemeriksaan publikasi menemukan penyajian nasional/provinsi tanpa tabel nilai TPT untuk 514 kode. Berkas evaluasi lokal `data/raw/indicators/bps_3b/sakernas.pdf` memiliki SHA-256 `7860c2362681108126223890e5c27c91c2f43fbd0a93062faac80a139215181e`. Sumber pembanding Jawa Barat untuk Kota Depok memberi 6,27%. Akuisisi nasional TPT memerlukan harmonisasi publikasi provinsi atau tabel resmi nasional lain. TPT tetap kandidat tambahan. [Sakernas Agustus 2024](https://www.bps.go.id/id/publication/2024/12/09/6f1fd1036968c8a28e4cfe26/keadaan-angkatan-kerja-di-indonesia-agustus-2024.html)

### Reproduksi dari root repository

Untuk membangun ulang dari arsip lokal yang tersedia, jalankan perintah modul indikator dan pengujian. Untuk akuisisi awal, jalankan dua perintah pertama terlebih dahulu. Skrip penduduk menggunakan Node.js 24 dan Microsoft Edge headless untuk memilih 2024 di halaman publik. PDF diperoleh dari tautan unduh saat ini pada katalog resmi. Proses menggunakan program yang sudah terpasang.

```powershell
$python = '.\.venv\gwr-project\Scripts\python.exe'
& $python -m scripts.download_bps_publications
node scripts/download_bps_population.mjs
& $python -m src.protest_analysis.data.indicators
$env:PATH = (Resolve-Path .venv/gwr-project/Lib/site-packages/pyogrio.libs).Path + ';' + $env:PATH
& $python -m unittest discover -s tests -v
```

Semua keluaran berada di `data/processed/indicators/v1/`. Gunakan `manifest.json` untuk URL, satuan, periode, tanggal, ketentuan kutipan dan SHA-256. `dictionary.csv` mendefinisikan kolom, `validation.json` memuat statistik dan rekonsiliasi, `province_valid.csv` memuat cakupan tiap provinsi, dan `missing.csv` memuat daftar masalah nilai kosong (hanya header pada edisi ini). Tiga CSV bernama sesuai indikator menyimpan hasil per sumber. Untuk penduduk, tabel tambahan menyimpan komponen dan kode lama. X disimpan terpisah dari Y.

## Keputusan kerja

Gunakan dua prediktor substantif awal, persentase penduduk miskin Maret 2024 dan rata-rata lama sekolah (RLS) 2023. Keduanya mewakili mekanisme berbeda, tekanan ekonomi dan kapasitas mobilisasi. Tambahkan TPT Agustus 2024 sebagai prediktor ketiga bila cakupan, presisi dan variasi lokalnya cukup. Perlakukan penduduk sebagai paparan tersendiri. Seleksi ini mendahului pemeriksaan hubungan dengan Y. Semua arah dalam matriks adalah hipotesis asosiasi antardaerah. Satu demonstrasi dapat melibatkan penduduk dari beberapa kabupaten.

Grievance menekankan kesulitan material. Deprivasi relatif menekankan jarak yang dirasakan antara harapan dan keadaan atau perbandingan dengan kelompok rujukan. Daerah dengan P0 tinggi belum tentu menunjukkan deprivasi relatif tinggi. Mobilisasi sumber daya menjelaskan mengapa keluhan dapat berujung berbeda ketika jaringan, waktu, pendidikan, dan biaya berpartisipasi berbeda. Peluang politik menjelaskan pentingnya akses ke institusi atau kehadiran pusat pemerintahan. Kedudukan ibu kota dapat menjadi perancu, terutama Jakarta Pusat. Delapan indikator ekonomi ini tidak mengukur keterbukaan institusi secara langsung. Kerangka paparan menerangkan mengapa dua wilayah dengan peluang mobilisasi per penduduk serupa dapat menghasilkan jumlah kejadian berbeda. [Matriks literatur dan batas transfer bukti](../literature_review/literature_matrix.csv)

## Bukti BPS per 28 November 2026

Matriks kandidat memisahkan publikasi nasional, contoh tabel provinsi, dan desain survei. Halaman katalog BPS pusat muncul di indeks, tetapi beberapa permintaan membuka halaman langsung mendapat HTTP 403. Dokumen PDF resmi di web-api BPS dapat dibaca untuk contoh di bawah. Gunakan judul, tahun, dan nomor tabel untuk menemukan kembali dokumen jika tautan unduh dinamis berubah. Tidak ada ekspor XLSX nasional yang sudah diuji. Cakupan, kode pada berkas asli, duplikasi, missing, dan konsistensi satuan belum diperiksa untuk 514 wilayah pada satu pun indikator. [Matriks delapan kandidat](variable_candidates.csv)

| Sumber dan periode | Sampel atau bukti yang diperiksa | Implikasi ekstraksi |
|---|---|---|
| Kemiskinan, Maret 2024 | Publikasi nasional memuat tabel 2 menurut kabupaten/kota. Tabel pembanding Jawa Barat memberi Kabupaten Bogor 7,05%. [PDF nasional](https://web-api.bps.go.id/download.php?f=SJYmlQB0EaiQKRtZ37AsO3k1eEZGdEhkS1hoV2hVU0FDNDJNaUg0SWpGYVRmNVlJZTNhL1gxSFZYNXJidjJJbWZzQm82NVRpZDJreXRSR2pSajBHYU9xNXBBMzBTSjR0VmN5MTc0QkZqOFF5bzZ1UWNGVVJXYWxJTzhtNkZCM2hDdkdlQ2Npc29rMlhtK3Z5dzV6WlJBM3lWanNmM2krZlZPY0x1WGE3TmpDVDNnUDc3Y1NOdGcxOWY5ZWpVUlVoL2ttdWp2eWxXTFkwc1hKTnFBU2UrQktaT2I1WE1wK2ZZOCtEWk92K2JPb2trYUZ2SlY5a3VoN2VvY1NQMWRwTnFyeGIrSkFRcWc1cGNvNFNFeXY5YWRweHFiTUVRczMrTHZnTHM1Z0dyYjRHd0Q2R0QxS3RUbjhURE5JPQ%3D%3D) dan [tabel pembanding](https://jabar.bps.go.id/id/statistics-table/3/UkVkWGJVZFNWakl6VWxKVFQwWjVWeTlSZDNabVFUMDkjMw%3D%3D/number-and-percentage-of-poor-people-by-regency-municipality-in-jawa-barat-province--2024.html?year=2024) | Ambil kolom persen, pisahkan kota dan kabupaten bernama sama. Kunci master Kabupaten Bogor adalah 3201. |
| RLS, 2023 | Tabel 13.8 untuk Jawa Barat menampilkan Kota Bogor 10,64 tahun. [PDF BPS](https://web-api.bps.go.id/download.php?f=8dQAuktFhC7uqsxFmPBFalpMM2o2UGFmN2gxV1h5MkNWOXcycTJjUmlDMWZ5dTIrV3FXRHhrV0Vpam1YR1dvN2tsd05zSE0rNi9uV1lIRDdUTk1iTWpnOFF1ZWhCeVZ2NXdtOWhldlQ0SUNzaUtRaXYzNko2NGdGcWNDSlBTS0NLTnhwWXZ4TDRrc21IYXpqSE9OTlBHLzdhcWdaWlVqaGo1V3pNQ2xKNG84V0dUNUxVdlVBcFNKMU9ENnJ2MVltMkZyQVcwUUtWK050TjVnM2gyaUdFOWplUWlJZkRNN1BHSzE2bDdDZkNaTmRGaENKS3F3VTNDWjFyaUkzbG1tNWlybElhQ081YlRxV0ZMNjg%3D) | Padanan master Kota Bogor adalah 3271. Awalan nomor baris dalam PDF bukan kode empat digit. |
| TPT, Agustus 2024 | Tabel TPAK, TPT, formal dan informal mencatat Kota Depok 6,27% pada kolom TPT. [PDF Sakernas Jawa Barat](https://web-api.bps.go.id/download.php?f=Oxbos7HpXz8uM00gNGpA4kNVVGlGR3hvY2s2QVJJcm1IMXk4VnExbWp1MzMyZ0t0L0Q0cmtWWXEwTi9OSi9ka0FQamVJcjJyWWYvYXROVDFxNTFKNnVHK2w2Sk9VRnlwQXRlc2Y1ME1wNlNsRHIwVjhUanZzYzhzSEtaN3FRcVZ0S3ExSHFiT3lpQk5NU3F2MjNBSEFWSzkvSk5qSS9rTmx2VlNSeThIbFJ0bzY2cDZsWFBqbUwwYXJIS0d3WHdzZ05RYUJyTURXSW1tQmhETUorNHVSOTRVNEZaRXo1OWRxYjNBakViS3Z1dGdZQTZtUzdYcHVRRzB2elFNbSt2cGRIcXhiVTZ3WG9salJuQkF5QWcyMUdkTTRXL1pFdThqVVNSb1hzRHB5eVRWbWswS3IzcE53MXo3ZnZ4Rm9IZU1XNjFBQWV1OG9TUFlWa1BV) | Kode master 3276. Ambil total laki-laki dan perempuan dengan penyebut angkatan kerja. |
| PDRB per kapita, 2023 | Publikasi nasional mencakup PDRB kabupaten/kota 2019–2023 dan informasi per kapita. [PDF nasional](https://web-api.bps.go.id/download.php?f=X+gA5OMPHtZYlzpdd+JJyytIclBMV245bkxiVkM4YS9ubDFtaTVhaVpyOHRvVW9saHRmOUpzZGY0MjdxWDRVaVpFb2VwOWJsTUxNd1dNb3dQd1ZBSUlVKzQwT2FrSWVQZ1l2R0lvKzUvZlFGQzc1bis2bm1XOGcwRENRc0g5WGdVZCtwYlk0Rlc4NVZrN0lDVjZvS3NMVnphYytSLzd6MHVOcjFVZDl2UXpVVkk5N1RKUXVHbnRRcXBwUFNsRzhpZ3FCU0dzVHZMUVFlZWtBNEhIRmpzdUxuRXZhUHNGdnc5cFZ5RUlXQVFxMmJ5RWtNRUs0aDNTeDVNd1lnN052RnkzMkFlVlc3bUZoUXFCakFMaTFSM0gzWHNBeGdrYjVKOElPMG5rMGxpbGdvNUtmRUtGUHJVTDJLRnlBPQ%3D%3D) | Periksa judul dan satuan kolom. Pisahkan ADHB dari ADHK 2010 dan periksa status angka revisi. |

Ketiga identitas pada sampel dicocokkan ke master SIG BPS lokal. Pencocokan memakai jenis dan nama wilayah dalam provinsi. Angka 2023 mendahului observasi pertama, dengan biaya berupa jeda pengukuran. Susenas Maret dan Sakernas Agustus 2024 juga mendahului 20 Oktober 2024 meski publikasi nasionalnya terbit setelah tanggal tersebut. Keduanya dapat dipakai untuk asosiasi retrospektif. Untuk simulasi prediksi pada tanggal awal, gunakan hanya edisi yang sudah tersedia saat itu. PDRB kalender 2024 mencakup sebagian periode Y. Proyeksi penduduk 2024 harus memiliki edisi dan tanggal acuan yang jelas.

Publikasi elektronik bertanda air tersedia gratis dan data yang didiseminasikan dapat dikutip dengan mencantumkan sumber. Simpan berkas sumber secara lokal bersama metadata perolehan. Periksa syarat tiap produk sebelum mendistribusikan ulang, khususnya bila menggunakan layanan berbeda dari publikasi agregat terbuka. [Layanan diseminasi BPS](https://ppid.bps.go.id/app/konten/0000/Layanan-BPS.html)

## Tiga cara memperlakukan paparan

Misalkan N_i adalah penduduk positif, Y_i jumlah demonstrasi tercatat dalam jendela waktu yang sama, dan X_i vektor indikator. Penduduk merupakan pendekatan untuk populasi yang terpapar, sedangkan lokasi demonstrasi dapat menjadi tujuan komuter atau aksi tingkat nasional.

1. **Jumlah dengan penduduk sebagai prediktor.** Dalam model hitungan, log E[Y_i] = a + b log N_i + X_i c. Elastisitas b diestimasi. Dalam OLS/GWR dengan Y mentah, E[Y_i] = a + b log N_i + X_i c adalah model aditif dengan satuan perubahan jumlah kejadian. Koefisien b pada persamaan aditif bukan elastisitas. Periksa heteroskedastisitas dan kemungkinan prediksi negatif.
2. **Laju per 100.000.** R_i = 100.000 Y_i / N_i untuk seluruh periode observasi. Bila Y_i mengikuti Poisson dengan mean N_i lambda_i, varians R_i adalah 100.000² lambda_i / N_i. Satu kejadian lebih berpengaruh pada laju wilayah kecil. OLS/GWR terhadap laju perlu memeriksa varians residual dan pengaruh wilayah kecil. Laju ini per periode studi, belum disetahunkan.
3. **Offset.** log E[Y_i] = log N_i + a + X_i c, sehingga penggandaan penduduk menggandakan mean pada X tetap. Koefisien log N_i ditetapkan satu. exp(c_j) adalah rasio laju untuk kenaikan satu satuan X_j pada X lain tetap. Pada GWPR koefisien substantif dapat bergantung pada lokasi dan offset yang sama tetap dipakai. Jangan sekaligus memasukkan penduduk sebagai prediktor bebas tanpa hipotesis penyimpangan dari proporsionalitas.

Bandingkan global dan lokal pada definisi Y, transformasi, baris wilayah, fitur, paparan dan pembagian blok spasial yang sama. Untuk membandingkan hasil lintas skala, kembalikan prediksi ke satuan yang sama. Periksa dispersi, nol, residual spasial, ukuran sampel efektif dan kolinearitas lokal sebelum memilih keluarga, kernel atau bandwidth. Bandwidth dan transformasi perlu ditentukan dari data latih jika tujuan evaluasi prediktif. Simpan skenario tanpa alias Jakarta Pusat untuk menilai pengaruh konsentrasi 330 kejadian.

## Urutan pengumpulan 3B

1. Ambil P0 dari tabel nasional, RLS dari lampiran komponen IPM atau tabel BPS provinsi, dan penduduk dari satu seri proyeksi. Rekam penerbit, tabel, halaman, edisi, periode ukur, tanggal terbit, satuan, URL, waktu akses, SHA-256 dan catatan kaki. Jika TPT layak, tambahkan tabel Sakernas Agustus per provinsi. Simpan masukan di direktori lokal yang diabaikan Git.
2. Susun satu baris per indikator, tahun dan kode. Pertahankan label asli, simbol kosong dan alasan missing. Pisahkan subtotal, kota dan kabupaten. Periksa Jakarta dan seluruh provinsi Papua pascapemekaran. Gunakan padanan resmi jika kode berbeda. Tahan baris ambigu untuk verifikasi manual.
3. Untuk setiap indikator, laporkan jumlah baris asli, kode unik valid, duplikat, kode ekstra, kode master tanpa pasangan, nilai kosong dan distribusi missing per provinsi. Uji persen 0–100, Gini 0–1, penduduk positif dan konsistensi satuan. Pisahkan tanda statistik yang dirahasiakan atau kurang andal dari nol. Jika tersedia catat RSE/galat baku. Gabungkan ke empat kolom Y melalui master dengan validasi satu-ke-satu dan laporkan sampel bersama untuk perbandingan.
4. Bila P0 atau RLS tidak lengkap, coba gelombang lebih awal yang seragam untuk semua wilayah sebelum mengganti konstruk. Pertimbangkan TPT sebagai alternatif tekanan ekonomi atau akses internet sebagai alternatif kapasitas koordinasi, dengan hipotesis tersendiri. Bila TPT kurang andal cukup gunakan dua prediktor. PDRB per kapita dan kepadatan adalah alternatif konteks ekonomi/perkotaan. Gini menunggu bukti presisi dan cakupan. Hindari mengisi kabupaten dengan rerata provinsi.
5. Bekukan daftar kandidat, alasan seleksi dan sampel sebelum melihat hubungan dengan Y. Periksa korelasi antar-X serta kondisi matriks desain dalam lingkungan spasial. Korelasi ini menguji redundansi, bukan menentukan teori. Keputusan kelompok tentang kategori demonstrasi dapat berjalan paralel karena periode, kunci wilayah dan sumber X sudah ditentukan.
