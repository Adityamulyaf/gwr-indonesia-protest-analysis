# Draf Presentasi dan Speaker Notes

Pendamping `slide/slide_presentasi.pdf` (17 slide utama, 1 pembatas, 5 cadangan). Nomor di sini sama dengan nomor slide di PDF.

Setiap slide berisi:

- **Di slide:** apa yang dilihat audiens
- **Speaker notes:** naskah yang diucapkan. Boleh diubah ke gaya bicara sendiri, asal angka dan maksudnya tetap.
- **Tunjuk:** bagian yang ditunjuk saat bicara
- **Hati-hati:** kalimat yang mudah salah

| Penyaji | Slide | Bagian | Perkiraan menit |
|---|---|---|---|
| 1 | 1-4 | Masalah, pola di peta, data | 2 sampai 2,5 |
| 2 | 5-7 | Variabel, OLS, GWR | 1,5 sampai 2 |
| 3 | 8-10 | Bobot, contoh hitung, bandwidth | 1,5 sampai 2 |
| 4 | 11-13 | AICc, hasil, tebakan per kawasan | 1,5 sampai 2 |
| 5 | 14-17 | Peta, validasi, ketahanan, kesimpulan | 2 sampai 2,5 |

Pembagian penyaji ini usulan, dan diubah dari draf sebelumnya supaya lebih merata. Naskahnya sekitar 1.040 kata, kira-kira 8,5 sampai 11 menit termasuk jeda dan menunjuk slide. Latih sekali dengan stopwatch. Kalau waktunya lebih panjang, tambah penjelasan di slide 7, 9, 13, dan 14.

**Benang merah:** OLS memakai satu set koefisien untuk seluruh Indonesia, GWR memakai satu set untuk tiap wilayah. Apakah fleksibilitas tambahan itu sepadan?

---

## Slide 1. Judul

**Di slide:** judul, subjudul, nama anggota, institusi.

**Speaker notes**

> Selamat pagi Bapak/Ibu dan teman-teman. Kami membahas sebaran aksi protes di Indonesia.
>
> Kami membandingkan dua model. OLS memakai satu aturan untuk seluruh Indonesia. GWR membuat aturan yang berbeda untuk tiap wilayah.
>
> Pertanyaannya sederhana: apakah model yang lebih rumit itu sepadan?

**Hati-hati:** sesuaikan salam dengan waktu presentasi, lalu sebutkan nama penyaji.

---

## Slide 2. Apakah faktor protes sama di semua daerah?

**Di slide:** peta laju (`results/figures/06_map_y.png`), angka 4.526, 514, 347, 108.

**Speaker notes**

> Ini peta laju protes, yaitu jumlah protes per 100 ribu penduduk. Makin gelap, makin tinggi.
>
> Ada 4.526 kejadian di 514 kabupaten dan kota, dari Oktober 2024 sampai November 2025. Sebarannya tidak merata. Jakarta Pusat mencatat 347 kejadian, sedangkan 108 wilayah tidak punya kejadian yang tercatat di data kami.
>
> Jadi, apakah faktor yang berkaitan dengan protes di Jawa sama dengan di Papua?

**Tunjuk:** warna gelap di Indonesia timur. Sebutkan bahwa Jakarta Pusat punya laju tertinggi (32,8), tetapi hampir tidak terlihat karena wilayahnya kecil.

**Hati-hati:** skala peta adalah ln(1 + laju), jadi angka 3,5 di legenda bukan 3,5 kejadian. Nol berarti tidak ada kejadian yang tercatat, belum tentu tidak ada protes.

---

## Slide 3. Laju protes mengelompok secara spasial

**Di slide:** peta LISA (`results/figures/06_lisa.png`), Moran's I 0,154, 37 tinggi-tinggi, 34 rendah-rendah.

**Speaker notes**

> Apakah wilayah yang berdekatan punya laju protes yang mirip? Kami mengeceknya dengan Moran's I. Hasilnya 0,154 dan signifikan. Jadi ya, cenderung mirip, walaupun tidak sangat kuat.
>
> Lalu kelompoknya di mana? Itu dijawab LISA. Merah berarti wilayahnya tinggi dan tetangganya juga tinggi. Ada 37, hampir semuanya di Indonesia timur. Biru tua berarti wilayahnya rendah dan tetangganya juga rendah. Ada 34.

**Tunjuk:** merah di Papua, Maluku, dan Sulawesi, lalu biru tua di Kalimantan.

**Hati-hati:** jangan bilang "karena itu OLS salah". Bukti yang lebih langsung ada di residual OLS (slide 6). LISA di sini eksploratif, tanpa koreksi uji berganda.

---

## Slide 4. Dari titik kejadian ke data latih

**Di slide:** alur 4.661 → spatial join → 4.526 → 514 × 7, rumus Y.

**Speaker notes**

> Data protes berasal dari ACLED, berupa titik di peta. Kami cek setiap titik jatuh di kabupaten mana, dan apakah lokasinya jelas. Dari 4.661 kejadian, 4.526 bisa dipakai.
>
> Yang kami tebak bukan jumlah protes, karena wilayah berpenduduk besar wajar lebih banyak. Jadi jumlahnya dibagi penduduk. Lalu dilogaritma, supaya nilai yang sangat tinggi tidak terlalu mendominasi. Ditambah satu, karena logaritma nol tidak ada.
>
> Model Poisson tidak kami jadikan model utama, karena sebaran datanya sekitar 10 kali lebih besar dari yang diizinkan.

**Tunjuk:** kotak alur dari kiri ke kanan, lalu bagian rumus satu per satu.

**Hati-hati:** 4.661 adalah jumlah sebelum syarat presisi. Nama wilayah tidak dipakai sendirian, karena ACLED tidak membedakan kota dan kabupaten bernama sama.

**Transisi ke Penyaji 2:** "Target sudah jelas. Sekarang, apa saja variabel penjelasnya?"

---

## Slide 5. Tujuh variabel X dipilih dari teori

**Di slide:** tabel teori, gagasan, dan variabel. VIF maksimum 3,93.

**Speaker notes**

> Ada tujuh variabel X. Semuanya dipilih dari teori, bukan dicoba-coba.
>
> Ibu kota provinsi, karena protes mengarah ke pusat kekuasaan. Kepadatan, lama sekolah, dan pengeluaran, karena aksi butuh sumber daya. Kemiskinan dan pengangguran, karena kekecewaan ekonomi. Terakhir, proporsi penduduk muda.
>
> Kami juga mengecek apakah variabelnya tumpang tindih, dengan VIF. Yang tertinggi 3,93, masih di bawah batas 5.

**Hati-hati:** IPM tidak dipakai karena memuat lama sekolah dan pengeluaran. Gini dan akses internet tidak tersedia lengkap.

---

## Slide 6. OLS: satu set koefisien untuk seluruh Indonesia

**Di slide:** tiga langkah rumus OLS, R² 0,331, AICc 947,3, Moran's I residual 0,183.

**Speaker notes**

> Model pertama, OLS. Caranya mencari garis dengan kesalahan paling kecil. Rumus akhirnya ada di kotak kuning.
>
> Hasilnya satu set koefisien untuk seluruh Indonesia. Model ini menjelaskan sekitar 33 persen variasi data.
>
> Yang penting, lihat angka 0,183. Itu Moran's I dari kesalahan model. Idealnya sekitar nol. Artinya kesalahan OLS masih mengelompok menurut lokasi, jadi kami mencoba model spasial.

**Tunjuk:** tiga kotak rumus dari kiri ke kanan, lalu angka 0,183.

**Hati-hati:** yang signifikan di OLS adalah ibu kota provinsi (0,319), RLS (0,185), dan kemiskinan (0,154), dengan galat baku robust HC3.

---

## Slide 7. GWR: satu set koefisien untuk tiap wilayah

**Di slide:** rumus OLS dan GWR, ilustrasi empat kota.

**Speaker notes**

> Sekarang GWR. Lihat kedua rumus ini. Bedanya hanya huruf W, yaitu bobot. Wilayah yang dekat lebih didengar, yang jauh sedikit atau diabaikan. Ini diulang untuk 514 wilayah.
>
> Kenapa perlu? Lihat gambar di kanan. Di barat garisnya naik, di timur garisnya turun. Kalau digabung, hasilnya datar, seolah tidak ada pengaruh. Padahal ada dua pengaruh yang berlawanan.

**Tunjuk:** huruf W di kotak kuning, lalu garis datar di kiri dan dua garis berwarna di kanan.

**Hati-hati:** empat kota itu ilustrasi buatan, bukan data kami.

**Transisi ke Penyaji 3:** "Lalu dari mana bobot itu berasal?"

---

## Slide 8. Bobot berasal dari jarak: kernel adaptive bisquare

**Di slide:** rumus kernel dan kurva bobot.

**Speaker notes**

> Dari mana bobotnya? Dari jarak. Jarak nol bobotnya satu. Makin jauh, makin kecil. Setelah melewati batas, bobotnya nol. Batas itu disebut bandwidth.
>
> Batasnya tidak ditentukan dalam kilometer, tetapi dari jumlah tetangga. Jadi di daerah yang rapat jangkauannya pendek, dan di daerah yang renggang jangkauannya panjang.

**Tunjuk:** titik 0, titik 0,5 (bobot 0,56), dan titik 1 di kurva.

**Hati-hati:** bobot ini berbeda dari KNN k = 8. KNN hanya untuk Moran's I dan LISA.

---

## Slide 9. Contoh hitung: Kota Surakarta

**Di slide:** tabel jarak dan bobot, hitungan Kota Metro, koefisien OLS dan Surakarta.

**Speaker notes**

> Contohnya Surakarta. Dengan 300 tetangga, batasnya sekitar 1.252 kilometer.
>
> Sukoharjo sangat dekat, bobotnya hampir satu. Kota Metro di Lampung, 667 kilometer, bobotnya sekitar setengah. Batu Bara di Sumatra Utara melewati batas, jadi nol.
>
> Hasilnya, di sekitar Surakarta, kaitan lama sekolah dengan protes cenderung lebih kuat daripada pola nasional, 0,232 dibanding 0,185. Kaitan ibu kota provinsi cenderung lebih lemah. Ini hanya contoh cara kerjanya, karena untuk satu wilayah ini perbedaannya belum jelas secara statistik.

**Tunjuk:** baris Kota Metro yang kuning, lalu tabel koefisien.

**Hati-hati:** kepadatan di Surakarta (0,151) tidak signifikan. Interval 95% kasar koefisien RLS (0,091 sampai 0,373) dan ibu kota (0,157 sampai 0,336) masih mencakup nilai OLS, jadi jangan bilang Surakarta "terbukti berbeda". Kota Metro adalah nama kota di Lampung. Bandwidth 1.252 km berarti "lokal" di sini sebenarnya berskala regional.

---

## Slide 10. Bandwidth adalah hyperparameter

**Di slide:** kurva AICc, tabel N, tr(S), R², AICc.

**Speaker notes**

> Kenapa 300 tetangga? Kalau terlalu sedikit, model menghafal kebetulan. Kalau terlalu banyak, perbedaan antarwilayah hilang.
>
> Contohnya N sama dengan 50. R kuadratnya paling tinggi di tabel ini, tetapi AICc-nya malah lebih buruk daripada OLS. Jadi kami memilih dengan AICc, dan yang terbaik 300.
>
> Kurvanya cukup datar dari 150 sampai 350, jadi 300 bukan satu-satunya pilihan yang masuk akal.

**Tunjuk:** baris N = 50, lalu titik kuning di kurva.

**Hati-hati:** N = 513 belum sama dengan OLS, karena bobot bisquare tetap turun menurut jarak. N = 50 ada di tabel, tetapi kurvanya mulai dari N = 75.

**Transisi ke Penyaji 4:** "Lalu bagaimana AICc menghukum model yang terlalu rumit?"

---

## Slide 11. AICc menimbang kecocokan dan kerumitan

**Di slide:** rumus AICc dan rincian OLS, GWR, selisih.

**Speaker notes**

> AICc seperti nilai yang punya denda. Model yang lebih cocok nilainya membaik, tetapi model yang rumit kena denda. Makin kecil, makin baik.
>
> Kerumitan OLS delapan, GWR sekitar 29. Lihat baris kuning. Kecocokan GWR membaik 112, dendanya bertambah 45,6. Hasil akhirnya turun 66,4. Jadi setelah didenda pun, GWR masih lebih baik daripada OLS.

**Tunjuk:** tiga suku rumus, lalu baris Selisih dari kiri ke kanan.

---

## Slide 12. Dalam sampel, GWR lebih cocok

**Di slide:** tabel R², R² terkoreksi, AICc, Moran's I residual.

**Speaker notes**

> Ini ringkasannya pada data yang dipakai melatih model. R kuadrat naik dari 0,331 menjadi 0,462. AICc turun.
>
> Kesalahan yang mengelompok juga berkurang, dari 0,183 menjadi 0,079. Tetapi belum hilang, karena masih signifikan. Artinya masih ada pola spasial yang belum tertangkap.

**Hati-hati:** ucapkan "berkurang", jangan "hilang". Penularan dan variabel lain itu dugaan, belum diuji.

---

## Slide 13. Rata-rata tebakan GWR lebih dekat ke Y asli

**Di slide:** grafik dan tabel Y asli, tebakan OLS, tebakan GWR, dan galat di tujuh kawasan.

**Speaker notes**

> Sekarang kita bandingkan tebakan kedua model dengan data aslinya. Garis hitam adalah Y asli. Titik abu-abu tebakan OLS, titik biru tebakan GWR. Makin dekat ke garis hitam, makin baik.
>
> Rata-rata tebakan GWR lebih dekat di semua kawasan. OLS menebak terlalu rendah di Maluku dan Papua, dan terlalu tinggi di Sumatra dan Kalimantan.
>
> Kalau dilihat dari galat tiap wilayah, GWR lebih kecil di enam kawasan, dan hampir sama di Jawa. Ini pada data latih. Untuk wilayah baru, hasilnya ada di slide validasi.

**Tunjuk:** baris Maluku dan Papua, yang jarak titik abu-abunya paling jauh dari garis hitam.

**Hati-hati:** rata-rata tebakan bisa saling menutupi antara yang terlalu tinggi dan terlalu rendah, jadi lihat juga galatnya. Ini dalam sampel. Di luar sampel, galat GWR lebih besar di Papua dan Bali-Nusa Tenggara (slide 15). Analisis ini belum ada di laporan.

**Transisi ke Penyaji 5:** "Kenapa tebakannya berbeda? Karena koefisiennya berbeda."

---

## Slide 14. Koefisien global menyembunyikan pola lokal

**Di slide:** dua panel dari `results/figures/08_gwr_coefficients.png`, tabel jumlah wilayah signifikan.

**Speaker notes**

> Ini temuan utama kami. Dari 514 wilayah, 358 punya minimal satu koefisien yang berbeda dari OLS. Di Jawa hanya 9 dari 119.
>
> Merah berarti positif, biru negatif, abu-abu tidak signifikan.
>
> Lihat kepadatan penduduk di kiri. Di OLS hanya 0,002, seolah tidak berpengaruh. Di GWR, hubungannya positif di 145 wilayah dan negatif di 27 wilayah, yaitu di Papua dan Maluku. Mirip gambar dua garis tadi.
>
> Di kanan, penduduk muda. Di OLS tidak signifikan, di GWR positif di 213 wilayah, dan tidak ada yang di Jawa atau Sumatra.
>
> Yang konsisten hanya ibu kota provinsi, signifikan di semua 514 wilayah.

**Tunjuk:** merah di Kalimantan dan Sulawesi, biru di Papua, lalu kolom Kepadatan.

**Hati-hati:** efek negatif kepadatan tidak muncul kalau hanya memakai *Protests*. Skala warna kedua panel berbeda, jadi kepekatannya tidak bisa dibandingkan. Semua ini asosiasi, bukan sebab-akibat.

---

## Slide 15. Di luar sampel, keunggulan GWR kecil

**Di slide:** grafik RMSE, 0,71% sampai 3,24%, 10 dari 15 fold.

**Speaker notes**

> Tadi GWR unggul pada data latih. Bagaimana pada wilayah yang belum pernah dilihat?
>
> Kami membagi Indonesia menjadi lima blok. Satu blok disembunyikan, model dilatih di empat blok lain, lalu menebak blok yang disembunyikan. Kami memakai blok supaya tetangga dekat tidak menjadi contekan.
>
> Hasilnya GWR lebih baik, tetapi kesalahannya hanya turun 0,71 sampai 3,24 persen. Menang di 10 dari 15 percobaan. GWR lebih baik di Sumatra dan Kalimantan, hampir sama di Jawa, dan kalah di Papua dan Bali-Nusa Tenggara. Jadi keunggulannya ada, tetapi kecil.

**Tunjuk:** pasangan batang yang hampir sama panjang.

**Hati-hati:** galat per kawasan adalah MAE rancangan bujur + buffer 100 km. Kami tidak menjalankan k-fold acak, jadi jangan sebut seberapa besar selisihnya. RMSE dihitung pada skala log-laju, bukan jumlah kejadian.

---

## Slide 16. Apakah hasil bergantung pada pilihan kami?

**Di slide:** tabel AICc lima definisi Y, uji lain, keterbatasan.

**Speaker notes**

> Apakah kesimpulan berubah kalau pilihan kami diganti? Kami mencoba lima cara menghitung Y. AICc GWR selalu lebih rendah daripada OLS.
>
> Model lain, Negative Binomial, juga memberi arah yang sama untuk ibu kota, lama sekolah, dan kemiskinan.
>
> Keterbatasannya, ini hubungan, bukan sebab-akibat. Data ACLED bergantung pada pemberitaan. Di wilayah berpenduduk kecil, beberapa kejadian saja sudah membuat laju tinggi. Hasil juga bisa berubah kalau unit wilayahnya diganti.

**Tunjuk:** dua kolom AICc, lalu kotak Keterbatasan.

**Hati-hati:** AICc hanya dibandingkan dalam satu baris (OLS dan GWR), jangan antarbaris, karena Y-nya berbeda. "Semua hasil sama" juga tidak tepat, karena arah kepadatan berubah (lihat slide 14).

---

## Slide 17. Kesimpulan

**Di slide:** empat kesimpulan dan saran lanjutan.

**Speaker notes**

> Kembali ke pertanyaan awal: apakah faktor protes sama di semua daerah? Tidak semuanya. Ibu kota provinsi konsisten, tetapi kepadatan dan penduduk muda bergantung wilayah.
>
> Apakah GWR sepadan dibanding OLS? Untuk memahami perbedaan antarwilayah, ya. Untuk menebak, keunggulannya kecil.
>
> Terima kasih.

**Hati-hati:** sebut "dibanding OLS biasa", jangan "GWR model terbaik". Saran lanjutan cukup ditunjuk di slide.

---

# Slide cadangan

## Slide 18. Pembatas

Tidak perlu ditampilkan kecuali ada pertanyaan.

## Slide 19. Turunan GWR

**Dipakai saat ditanya:** "Dari mana rumus GWR?"

> Caranya sama dengan OLS: cari koefisien dengan kesalahan paling kecil. Bedanya, kesalahan dikalikan bobot dulu. Turunannya dibuat nol, lalu diselesaikan. Hasilnya rumus di kotak kuning.

## Slide 20. Haversine dan Moran's I

**Dipakai saat ditanya:** "Bagaimana menghitung jarak atau Moran's I?"

> Haversine menghitung jarak di permukaan bumi yang melengkung. Moran's I mengecek apakah nilai suatu wilayah mirip dengan rata-rata tetangganya.
>
> Tetangganya 8 wilayah terdekat. Cara yang memakai batas bersentuhan tidak kami pakai, karena 52 wilayah kepulauan jadi tidak punya tetangga.

## Slide 21. Asumsi OLS dan metrik validasi

**Dipakai saat ditanya:** "Apakah asumsi OLS terpenuhi?"

> Tidak semua asumsi OLS terpenuhi. Kesalahannya tidak normal dan sebarannya tidak konstan. Untuk sebaran yang tidak konstan, kami memakai galat baku HC3. Tetapi HC3 tidak memperbaiki kesalahan yang mengelompok menurut lokasi.

## Slide 22. OLS dengan variabel lokasi

**Dipakai saat ditanya:** "Kalau lokasinya dimasukkan ke OLS, apakah GWR masih perlu?"

> OLS yang diberi pulau atau provinsi memang punya AICc lebih rendah daripada GWR. Jadi kami tidak mengatakan GWR model terbaik. Tetapi pulau dan provinsi hanya membedakan tingkat dasar, sedangkan GWR menunjukkan pengaruh X yang berbeda antarwilayah, dan itu tujuan kami. Uji ini masih dalam sampel dan belum divalidasi silang.

## Slide 23. Koefisien OLS dan GWR per kawasan

**Dipakai saat ditanya:** "Koefisien OLS dan GWR dibandingkan per wilayah bagaimana?"

> Kolom OLS hanya punya satu angka untuk seluruh Indonesia. Kolom lainnya adalah GWR, berbeda tiap kawasan. Biru berarti jelas lebih tinggi dari OLS, kuning jelas lebih rendah. Putih berarti satu angka OLS masih masuk akal untuk kawasan itu. Di Jawa semuanya putih, jadi OLS cukup mewakili Jawa, tetapi kurang mewakili Indonesia timur.

**Hati-hati:** angka GWR adalah median kawasan, bukan nilai satu kota. Warna berarti berbeda dari OLS, bukan signifikan. Contohnya kemiskinan berwarna kuning di empat kawasan, tetapi tidak signifikan di wilayah mana pun. Putih bukan berarti angkanya sama, tetapi bedanya belum jelas di sebagian besar wilayah kawasan itu. Ini deskriptif dan belum ada di laporan.

---

# Latihan tanya jawab (tidak ada di PDF)

| Pertanyaan | Jawaban singkat |
|---|---|
| Kenapa bukan Random Forest? | Fokusnya membandingkan model non-spasial dan spasial yang koefisiennya dapat diinterpretasi. |
| Kenapa OLS, bukan Poisson? | Dispersi 10,21. Negative Binomial dipakai sebagai uji ketahanan. |
| Apakah GWR overfit? | AICc sudah memberi penalti. Di luar sampel keunggulannya mengecil, tetapi RMSE gabungan tetap lebih rendah. |
| Kenapa N = 300, bukan 50? | N = 50 memberi R² 0,689, tetapi AICc 1.007,3, lebih buruk daripada OLS (947,3). |
| Apakah GWR menghilangkan autokorelasi? | Tidak. Moran's I residual turun dari 0,183 ke 0,079 dan masih signifikan. |
| Kenapa GWR kalah di timur? | Blok uji jauh dari data latih (median 672 km pada pita bujur), sehingga koefisien lokal harus diekstrapolasi. Ini dugaan, belum diuji. |
| Kenapa kemiskinan signifikan global, tetapi tidak lokal? | Mungkin efeknya lemah dan tersebar. Koreksi uji berganda (alpha 0,0138) juga membuat uji lokal lebih ketat. |
| Apakah koefisien benar-benar berbeda antarwilayah? | Uji Monte Carlo 100 iterasi memberi p ≤ 0,03 untuk semua variabel. Karena iterasinya sedikit, kami perlakukan sebagai indikasi. |
| Selain Moran's I dan LISA? | Ada Geary's C dan Getis-Ord Gi*. Moran dan Local Moran dipilih karena berpasangan dan cocok untuk data kontinu. |
| Batas wilayah dari mana? | BIG edisi 7 September 2023, dicocokkan ke kode BPS 2025 semester I. |

**Sumber angka:** `results/tables/05` sampai `10` dan laporan. Contoh hitung Surakarta (slide 9), hasil AICc per N selain N terpilih (slide 10), rincian suku AICc (slide 11), tebakan dan galat per kawasan (slide 13 dan 15), serta perbandingan koefisien dan OLS + lokasi (slide 14, 22, dan 23, `results/tables/11_*.csv`) dihitung dari model yang sama, tetapi **belum ada di laporan**.
