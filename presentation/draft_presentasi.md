# Draf Presentasi dan Speaker Notes

Pendamping `slide/slide_presentasi.pdf` (16 slide utama, 1 pembatas, 3 cadangan). Nomor di sini sama dengan nomor slide di PDF.

Setiap slide berisi:

- **Di slide:** apa yang dilihat audiens
- **Speaker notes:** naskah yang diucapkan. Boleh diubah ke gaya bicara sendiri, asal angka dan maksudnya tetap.
- **Tunjuk:** bagian yang ditunjuk saat bicara
- **Hati-hati:** kalimat yang mudah salah

| Penyaji | Slide | Bagian | Perkiraan menit |
|---|---|---|---|
| 1 | 1-4 | Masalah, pola di peta, data | 2,5 sampai 3 |
| 2 | 5-7 | Variabel, OLS, GWR | 2 sampai 2,5 |
| 3 | 8-10 | Bobot, contoh hitung, bandwidth | 2 sampai 2,5 |
| 4 | 11-13 | AICc, hasil, koefisien lokal | 2 sampai 2,5 |
| 5 | 14-16 | Validasi, ketahanan, kesimpulan | 2 sampai 2,5 |

Pembagian penyaji ini usulan, dan diubah dari draf sebelumnya supaya lebih merata. Naskahnya sekitar 1.200 kata, kira-kira 10 sampai 12 menit termasuk jeda dan menunjuk slide. Latih sekali dengan stopwatch. Kalau waktunya lebih panjang, tambah penjelasan di slide 7, 9, dan 13.

**Benang merah:** OLS memakai satu set koefisien untuk seluruh Indonesia, GWR memakai satu set untuk tiap wilayah. Apakah fleksibilitas tambahan itu sepadan?

---

## Slide 1. Judul

**Di slide:** judul, subjudul, nama anggota, institusi.

**Speaker notes**

> Selamat pagi Bapak/Ibu dan teman-teman. Kami akan mempresentasikan pemodelan spasial sebaran aksi protes di Indonesia. Intinya kami membandingkan dua model. Pertama, OLS, yang menganggap hubungan antarvariabel sama di seluruh Indonesia. Kedua, GWR, yang membolehkan hubungan itu berbeda di tiap wilayah. Pertanyaannya, apakah model yang lebih rumit itu memang sepadan?

**Hati-hati:** sesuaikan salam dengan waktu presentasi, lalu sebutkan nama penyaji.

---

## Slide 2. Apakah faktor protes sama di semua daerah?

**Di slide:** peta laju (`results/figures/06_map_y.png`), angka 4.526, 514, 347, 108.

**Speaker notes**

> Ini peta laju protes per 100 ribu penduduk, dari 20 Oktober 2024 sampai 16 November 2025. Makin gelap warnanya, makin tinggi lajunya. Ada 4.526 kejadian di 514 kabupaten dan kota. Sebarannya timpang. Jakarta Pusat saja mencatat 347 kejadian, sedangkan 108 wilayah tidak memiliki kejadian yang teralokasi. Dalam periode ini ada dua gelombang besar, yaitu "Indonesia Gelap" pada Februari 2025 dan protes pada akhir Agustus 2025. Yang ingin kami ketahui, apakah faktor yang berkaitan dengan protes di Jawa sama dengan di Papua?

**Tunjuk:** warna gelap di Indonesia timur. Sebutkan bahwa Jakarta Pusat punya laju tertinggi (32,8), tetapi hampir tidak terlihat karena wilayahnya kecil.

**Hati-hati:** skala peta adalah ln(1 + laju), jadi angka 3,5 di legenda bukan 3,5 kejadian. Nol berarti tidak ada kejadian yang tercatat, belum tentu tidak ada protes.

---

## Slide 3. Laju protes mengelompok secara spasial

**Di slide:** peta LISA (`results/figures/06_lisa.png`), Moran's I 0,154, 37 tinggi-tinggi, 34 rendah-rendah.

**Speaker notes**

> Apakah pola di peta tadi nyata, atau hanya kebetulan? Kami mengujinya dengan Moran's I. Nilainya 0,154 dengan p 0,001. Artinya, wilayah yang berdekatan cenderung memiliki laju yang mirip. Untuk mengetahui letaknya, kami memakai LISA. Merah berarti wilayah tinggi yang tetangganya juga tinggi, ada 37, hampir semuanya di Indonesia timur. Biru tua berarti wilayah rendah dengan tetangga rendah, ada 34, di Kalimantan, Sumatra, dan Bali-Nusa Tenggara. Jadi datanya tidak bisa begitu saja dianggap saling bebas.

**Tunjuk:** merah di Papua, Maluku, dan Sulawesi, lalu biru tua di Kalimantan.

**Hati-hati:** jangan bilang "karena itu OLS salah". Bukti yang lebih langsung ada di residual OLS (slide 6). LISA di sini eksploratif, tanpa koreksi uji berganda.

---

## Slide 4. Dari titik kejadian ke data latih

**Di slide:** alur 4.661 → spatial join → 4.526 → 514 × 7, rumus Y.

**Speaker notes**

> Datanya dari ACLED, berupa titik koordinat. Ada 4.661 kejadian protes damai dan demonstrasi dengan kekerasan. Setiap titik kami cocokkan ke batas kabupaten dari Badan Informasi Geospasial, lalu kami periksa label wilayah dan presisi lokasinya. Hasilnya 4.526 kejadian teralokasi. Untuk target, kami tidak memakai jumlah mentah, karena wilayah berpenduduk besar hampir pasti lebih tinggi. Jadi jumlahnya dibagi penduduk, lalu dilogaritma karena sebarannya sangat miring. Angka satu ditambahkan karena ada 108 wilayah bernilai nol. Poisson kurang cocok, karena dispersinya 10,21, padahal idealnya sekitar satu.

**Tunjuk:** kotak alur dari kiri ke kanan, lalu bagian rumus satu per satu.

**Hati-hati:** 4.661 adalah jumlah sebelum syarat presisi. Nama wilayah tidak dipakai sendirian, karena ACLED tidak membedakan kota dan kabupaten bernama sama.

**Transisi ke Penyaji 2:** "Target sudah jelas. Sekarang, apa saja variabel penjelasnya?"

---

## Slide 5. Tujuh variabel X dipilih dari teori

**Di slide:** tabel teori, gagasan, dan variabel. VIF maksimum 3,93.

**Speaker notes**

> Variabel kami pilih dari teori, bukan dengan mencoba semua variabel lalu mengambil yang signifikan. Ada empat kelompok. Kesempatan politik, diwakili status ibu kota provinsi. Mobilisasi sumber daya, diwakili kepadatan, lama sekolah, dan pengeluaran. Keluhan ekonomi, diwakili kemiskinan dan pengangguran. Terakhir youth bulge, yaitu proporsi penduduk muda. VIF tertinggi 3,93, di bawah ambang lima, jadi antarvariabel tidak terlalu tumpang tindih. Semua X distandardisasi supaya koefisiennya bisa dibandingkan.

**Hati-hati:** IPM tidak dipakai karena memuat lama sekolah dan pengeluaran. Gini dan akses internet tidak tersedia lengkap.

---

## Slide 6. OLS: satu set koefisien untuk seluruh Indonesia

**Di slide:** tiga langkah rumus OLS, R² 0,331, AICc 947,3, Moran's I residual 0,183.

**Speaker notes**

> Model pertama, OLS. Idenya mencari koefisien yang membuat jumlah kuadrat kesalahan paling kecil. Turunannya dibuat nol, lalu kita mendapat solusi langsung seperti di kotak kuning. Perhatikan, hasilnya hanya satu set, delapan parameter, untuk seluruh Indonesia. R kuadratnya 0,331, artinya sekitar sepertiga variasi laju dijelaskan model. Yang penting adalah kotak terakhir. Moran's I residualnya 0,183 dan signifikan. Kesalahan model masih mengelompok di peta, jadi ada pola spasial yang belum tertangkap. Itu alasan kami mencoba GWR.

**Tunjuk:** tiga kotak rumus dari kiri ke kanan, lalu angka 0,183.

**Hati-hati:** yang signifikan di OLS adalah ibu kota provinsi (0,319), RLS (0,185), dan kemiskinan (0,154), dengan galat baku robust HC3.

---

## Slide 7. GWR: satu set koefisien untuk tiap wilayah

**Di slide:** rumus OLS dan GWR, ilustrasi empat kota.

**Speaker notes**

> Sekarang bandingkan dua rumus ini. Hampir sama, yang berbeda hanya W, yaitu bobot. Saat menghitung untuk satu wilayah, data dari wilayah dekat diberi bobot besar, yang jauh bobotnya kecil atau nol. Ini diulang 514 kali. Kenapa perlu? Lihat ilustrasi di kanan. Di barat, kalau x naik, y naik. Di timur, kalau x naik, y turun. Kalau digabung jadi satu garis, hasilnya datar, seolah x tidak berpengaruh. Padahal ada dua pengaruh yang berlawanan. Kalau semua bobot bernilai satu, GWR kembali menjadi OLS.

**Tunjuk:** huruf W di kotak kuning, lalu garis datar di kiri dan dua garis berwarna di kanan.

**Hati-hati:** empat kota itu ilustrasi buatan, bukan data kami.

**Transisi ke Penyaji 3:** "Lalu dari mana bobot itu berasal?"

---

## Slide 8. Bobot berasal dari jarak: kernel adaptive bisquare

**Di slide:** rumus kernel dan kurva bobot.

**Speaker notes**

> Bobot dihitung dari jarak dengan kernel bisquare. Lihat kurvanya. Di jarak nol, bobotnya satu. Makin jauh, bobotnya turun. Begitu jaraknya mencapai bandwidth, bobotnya nol, jadi wilayah itu tidak ikut dihitung. Jaraknya memakai Haversine, karena bumi melengkung. Kami memakai versi adaptif. Yang ditetapkan adalah jumlah tetangganya, bukan jaraknya dalam kilometer. Di Jawa yang wilayahnya rapat, jangkauannya lebih pendek. Di Papua yang renggang, jangkauannya lebih jauh.

**Tunjuk:** titik 0, titik 0,5 (bobot 0,56), dan titik 1 di kurva.

**Hati-hati:** bobot ini berbeda dari KNN k = 8. KNN hanya untuk Moran's I dan LISA.

---

## Slide 9. Contoh hitung: Kota Surakarta

**Di slide:** tabel jarak dan bobot, hitungan Kota Metro, koefisien OLS dan Surakarta.

**Speaker notes**

> Supaya konkret, kita hitung untuk Surakarta. Dengan 300 tetangga, bandwidth-nya sekitar 1.252 kilometer. Sukoharjo yang hanya 15 kilometer bobotnya hampir satu. Kota Metro di Lampung, 667 kilometer, bobotnya sekitar 0,51, hitungannya ada di kotak kuning. Batu Bara di luar bandwidth, jadi nol. Dengan bobot itu, koefisien lama sekolah di Surakarta menjadi 0,232, lebih besar dari OLS yang 0,185. Sebaliknya, pengaruh ibu kota provinsi lebih kecil, 0,246 dibanding 0,319.

**Tunjuk:** baris Kota Metro yang kuning, lalu tabel koefisien.

**Hati-hati:** kepadatan di Surakarta (0,151) tidak signifikan. Satu contoh ini menunjukkan cara kerja, bukan bukti GWR lebih baik. Bandwidth 1.252 km berarti "lokal" di sini sebenarnya berskala regional.

---

## Slide 10. Bandwidth adalah hyperparameter

**Di slide:** kurva AICc, tabel N, tr(S), R², AICc.

**Speaker notes**

> Kenapa 300 tetangga? Jumlah tetangga adalah hyperparameter, perannya mirip k pada KNN. Kalau terlalu kecil, model ikut menghafal kebetulan, atau overfit. Kalau terlalu besar, perbedaan lokalnya hilang. Lihat N sama dengan 50. R kuadratnya paling tinggi, 0,689, tetapi AICc-nya 1.007, bahkan lebih buruk dari OLS. Jadi R kuadrat tidak bisa dipakai memilih N. Kami memakai AICc, dan minimumnya di 300. Kami akui kurvanya cukup datar dari 150 sampai 350, jadi 300 bukan satu-satunya pilihan yang masuk akal.

**Tunjuk:** baris N = 50, lalu titik kuning di kurva.

**Hati-hati:** N = 513 belum sama dengan OLS, karena bobot bisquare tetap turun menurut jarak. N = 50 ada di tabel, tetapi kurvanya mulai dari N = 75.

**Transisi ke Penyaji 4:** "Lalu bagaimana AICc menghukum model yang terlalu rumit?"

---

## Slide 11. AICc menimbang kecocokan dan kerumitan

**Di slide:** rumus AICc dan rincian OLS, GWR, selisih.

**Speaker notes**

> AICc punya tiga bagian. Pertama kecocokan, kedua konstanta yang sama untuk kedua model, ketiga penalti kerumitan. Makin kecil AICc, makin baik. Kerumitan diukur dengan trace S, yaitu jumlah parameter efektif. OLS delapan, GWR sekitar 29. Bukan 514 kali delapan, karena wilayah yang berdekatan memakai data yang hampir sama. Lihat baris kuning. Kecocokan GWR membaik 112, penaltinya bertambah 45,6. Selisih bersihnya turun 66,4. Jadi setelah dihukum pun, GWR masih lebih baik.

**Tunjuk:** tiga suku rumus, lalu baris Selisih dari kiri ke kanan.

---

## Slide 12. Dalam sampel, GWR lebih cocok

**Di slide:** tabel R², R² terkoreksi, AICc, Moran's I residual.

**Speaker notes**

> Ini ringkasannya di dalam sampel. R kuadrat naik dari 0,331 menjadi 0,462. R kuadrat terkoreksi juga naik, dan AICc turun. Moran's I residual turun dari 0,183 menjadi 0,079, lebih dari separuh. Tetapi nilai 0,079 itu masih signifikan. Artinya masih ada proses spasial yang belum tertangkap, misalnya penularan aksi antarwilayah atau variabel yang datanya belum ada.

**Hati-hati:** ucapkan "berkurang", jangan "hilang". Penularan dan variabel lain itu dugaan, belum diuji.

---

## Slide 13. Koefisien global menyembunyikan pola lokal

**Di slide:** dua panel dari `results/figures/08_gwr_coefficients.png`, tabel jumlah wilayah signifikan.

**Speaker notes**

> Ini temuan yang paling menarik. Merah berarti pengaruh positif, biru negatif, abu-abu tidak signifikan. Di kiri, kepadatan penduduk. Koefisien OLS-nya hanya 0,002, seolah tidak berpengaruh. Padahal GWR menunjukkan pengaruh positif di 145 wilayah, di Kalimantan, Sulawesi, Bali-Nusa Tenggara, dan sebagian Jawa, serta negatif di 27 wilayah, di Papua dan Maluku. Ini persis ilustrasi empat kota tadi. Di kanan, penduduk muda. Tidak signifikan di OLS, tetapi positif di 213 wilayah, dan tidak ada yang di Jawa maupun Sumatra. Yang paling konsisten adalah ibu kota provinsi, signifikan di semua 514 wilayah. Sebaliknya, kemiskinan signifikan secara global, tetapi tidak di satu wilayah pun setelah koreksi.

**Tunjuk:** merah di Kalimantan dan Sulawesi, biru di Papua, lalu kolom Kepadatan.

**Hati-hati:** efek negatif kepadatan tidak muncul kalau hanya memakai *Protests*. Skala warna kedua panel berbeda, jadi kepekatannya tidak bisa dibandingkan. Semua ini asosiasi, bukan sebab-akibat.

**Transisi ke Penyaji 5:** "Dalam sampel GWR unggul. Bagaimana di wilayah yang belum pernah dilihat model?"

---

## Slide 14. Di luar sampel, keunggulan GWR kecil

**Di slide:** grafik RMSE, 0,71% sampai 3,24%, 10 dari 15 fold.

**Speaker notes**

> Model yang fleksibel wajar lebih cocok pada data latihnya, jadi kami uji di luar sampel. Kami tidak memakai k-fold acak, karena tetangga dekat wilayah uji bisa ikut ada di data latih. Kami membagi Indonesia menjadi lima blok geografis dengan tiga rancangan. Standardisasi dan bandwidth hanya dihitung dari data latih. Hasilnya, GWR lebih baik di ketiga rancangan, tetapi RMSE-nya hanya turun 0,71 sampai 3,24 persen. GWR menang di 10 dari 15 fold. Di blok paling timur, GWR kalah, 1,014 dibanding 0,940 pada rancangan pita bujur. Jadi keunggulannya ada, tetapi kecil.

**Tunjuk:** pasangan batang yang hampir sama panjang.

**Hati-hati:** kami tidak menjalankan k-fold acak, jadi jangan sebut seberapa besar selisihnya. RMSE dihitung pada skala log-laju, bukan jumlah kejadian.

---

## Slide 15. Apakah hasil bergantung pada pilihan kami?

**Di slide:** tabel AICc lima definisi Y, uji lain, keterbatasan.

**Speaker notes**

> Kami memeriksa apakah kesimpulan berubah kalau pilihan kami diganti. Kami mencoba lima definisi Y, dari yang paling ketat sampai paling longgar, dan protes damai saja. AICc GWR selalu lebih rendah dari OLS. Negative Binomial memberi arah yang sama untuk ibu kota, lama sekolah, dan kemiskinan. Keterbatasannya, hasil ini asosiasi, bukan sebab-akibat. ACLED bergantung pada liputan media. Laju di wilayah berpenduduk kecil mudah melonjak karena beberapa kejadian saja. Hasil juga bisa berubah kalau unit wilayahnya diganti.

**Tunjuk:** dua kolom AICc, lalu kotak Keterbatasan.

**Hati-hati:** AICc hanya dibandingkan dalam satu baris (OLS dan GWR), jangan antarbaris, karena Y-nya berbeda. "Semua hasil sama" juga tidak tepat, karena arah kepadatan berubah (lihat slide 13).

---

## Slide 16. Kesimpulan

**Di slide:** empat kesimpulan dan saran lanjutan.

**Speaker notes**

> Kembali ke pertanyaan awal, apakah faktor protes sama di semua daerah? Jawaban kami, tidak semuanya. Ibu kota provinsi konsisten di mana-mana, tetapi kepadatan dan penduduk muda bergantung wilayah. GWR lebih cocok dalam sampel, AICc turun 66,4. Di luar sampel, RMSE hanya turun 0,71 sampai 3,24 persen. Jadi apakah fleksibilitasnya sepadan? Untuk memahami perbedaan antarwilayah, ya. Untuk prediksi, keunggulannya kecil. Langkah berikutnya adalah Multiscale GWR, model hitungan lokal, serta data mahasiswa dan akses internet. Terima kasih.

---

# Slide cadangan

## Slide 17. Pembatas

Tidak perlu ditampilkan kecuali ada pertanyaan.

## Slide 18. Turunan GWR

**Dipakai saat ditanya:** "Dari mana rumus GWR?"

> GWR meminimalkan kuadrat kesalahan yang dikalikan bobot. Turunannya dibuat nol, lalu diselesaikan untuk beta. Caranya sama dengan OLS, hanya ada W. Syaratnya, matriks berbobotnya harus bisa dibalik. Bilangan kondisi lokal maksimum kami 7,11, jadi aman.

## Slide 19. Haversine dan Moran's I

**Dipakai saat ditanya:** "Bagaimana menghitung jarak atau Moran's I?"

> Haversine menghitung jarak terpendek di permukaan bumi dari lintang dan bujur. Moran's I mirip korelasi antara nilai suatu wilayah dan rata-rata tetangganya. Tetangganya memakai KNN k sama dengan 8, nilai terkecil yang kami uji yang menghubungkan 514 wilayah. Queen tidak dipakai karena 52 wilayah kepulauan tidak punya tetangga.

## Slide 20. Asumsi OLS dan metrik validasi

**Dipakai saat ditanya:** "Apakah asumsi OLS terpenuhi?"

> Tidak semuanya. Residual tidak normal dan variansnya tidak konstan. Untuk varians yang tidak konstan, kami memakai galat baku robust HC3. HC3 tidak memperbaiki autokorelasi spasial. Kolinearitasnya rendah, dengan bilangan kondisi 4,33.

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

**Sumber angka:** `results/tables/05` sampai `10` dan laporan. Contoh hitung Surakarta (slide 9), hasil AICc per N selain N terpilih (slide 10), dan rincian suku AICc (slide 11) dihitung dari model yang sama, tetapi **belum ada di laporan**.
