 

<!--
DRAF LAPORAN (Markdown). Struktur mengikuti template IEEE Conference (dua kolom):
judul, penulis, abstrak, Index Terms, bagian bernomor romawi, subbagian huruf,
tabel "TABEL I" dengan judul di atas, gambar "Gbr. 1" dengan keterangan di bawah,
dan referensi bernomor [n] sesuai urutan kutipan.
Penanda [TODO] = perlu isian kelompok sebelum dipindah ke LaTeX/Word.
Semua angka diambil dari results/tables/ (Y utama: Protests + Violent demonstration)
dan docs/predictive_robustness.md (validasi silang, masih Y Protests saja).
-->

# Pemodelan Spasial Sebaran Aksi Protes di Indonesia Tahun 2024–2025: Perbandingan Model Non-Spasial dan Model Spasial

**[TODO: Nama lengkap penulis 1]**, **[Penulis 2]**, **[Penulis 3]**, **[Penulis 4]**, **[Penulis 5]**, **[Penulis 6]**
*[TODO: Program Studi, Fakultas, Universitas, Kota, Indonesia]*
*[TODO: email penulis korespondensi]*

---

***Abstrak*:** Aksi protes di Indonesia tidak tersebar merata antarwilayah, tetapi faktor yang berkaitan dengan sebarannya jarang dikaji pada tingkat kabupaten/kota dengan memperhitungkan heterogenitas spasial. Penelitian ini memodelkan laju aksi protes di 514 kabupaten/kota selama tahun pertama pemerintahan baru (20 Oktober 2024 – 16 November 2025) menggunakan 4.526 kejadian demonstrasi damai dan demonstrasi dengan kekerasan dari ACLED yang dialokasikan ke batas wilayah resmi. Variabel penjelas dipilih berdasarkan teori deprivasi relatif, mobilisasi sumber daya, struktur kesempatan politik, dan *youth bulge*. Model non-spasial Ordinary Least Squares (OLS) dibandingkan dengan Geographically Weighted Regression (GWR). Laju protes mengelompok secara spasial (Moran's I = 0,154; p = 0,001) dengan klaster tinggi di Indonesia timur. OLS menjelaskan 33,1% variasi dan menyisakan autokorelasi residual (I = 0,183). GWR menaikkan R² menjadi 0,462, menurunkan AICc sebesar 66,4, dan memangkas autokorelasi residual menjadi 0,079. Status ibu kota provinsi berpengaruh positif di seluruh wilayah, sedangkan pendidikan, proporsi penduduk muda, kepadatan, dan pengangguran hanya signifikan di wilayah tertentu; kepadatan bahkan berbalik arah antara Indonesia tengah dan Papua. Validasi silang spasial lima blok menunjukkan GWR juga memberikan galat prediksi lebih rendah daripada OLS, meskipun selisihnya kecil. [TODO: perbarui kalimat validasi silang dengan angka Y utama setelah CV dijalankan ulang.] Hasil ini menunjukkan bahwa hubungan antara karakteristik wilayah dan protes bersifat tidak stasioner secara spasial.

***Index Terms*:** aksi protes, ACLED, geographically weighted regression, heterogenitas spasial, autokorelasi spasial, validasi silang spasial, Indonesia

---

## I. PENDAHULUAN

Periode Oktober 2024 sampai November 2025 ditandai gelombang aksi protes di berbagai daerah di Indonesia, antara lain aksi "Indonesia Gelap" pada awal 2025 dan gelombang aksi Agustus–September 2025 [TODO: sumber berita/laporan]. Data ACLED mencatat 4.415 demonstrasi damai (*Protests*) dan 246 demonstrasi dengan kekerasan (*Violent demonstration*) pada periode tersebut. Kejadian ini tidak tersebar merata: Jakarta Pusat mencatat 347 kejadian, sementara 108 kabupaten/kota tidak mencatat satu pun.

Pertanyaan tentang mengapa protes lebih sering terjadi di suatu daerah dapat dijawab dengan beberapa teori. Teori deprivasi relatif menekankan keluhan akibat kesenjangan antara harapan dan kondisi ekonomi [1], teori mobilisasi sumber daya menekankan kapasitas untuk mengorganisasi aksi [2], dan struktur kesempatan politik menekankan keberadaan sasaran institusional [3]. Model regresi global seperti OLS mengasumsikan bahwa hubungan tersebut sama di seluruh wilayah. Untuk negara kepulauan dengan keragaman sosial, ekonomi, dan politik sebesar Indonesia, asumsi ini patut dipertanyakan. Geographically Weighted Regression (GWR) [4], [5] melonggarkan asumsi tersebut dengan mengestimasi koefisien untuk setiap lokasi.

Penelitian ini bertujuan untuk:

1. memetakan sebaran laju protes per kabupaten/kota dan menguji autokorelasi spasialnya;
2. mengidentifikasi faktor wilayah yang berasosiasi dengan laju protes menggunakan OLS;
3. menguji apakah hubungan tersebut bervariasi antarwilayah menggunakan GWR; dan
4. membandingkan kedua model berdasarkan kecocokan dalam sampel dan kemampuan prediksi di luar sampel melalui validasi silang spasial.

Kontribusi penelitian ini adalah (a) dataset laju protes tingkat kabupaten/kota yang dialokasikan secara spasial ke batas resmi BIG dan kode BPS 2025, dengan aturan alokasi yang terdokumentasi; (b) perbandingan OLS dan GWR yang tidak hanya memakai ukuran dalam sampel, tetapi juga validasi silang berbasis blok geografis.

## II. TINJAUAN PUSTAKA

### A. Teori Penyebab Protes

**Deprivasi relatif dan keluhan ekonomi.** Gurr [1] berpendapat bahwa kesenjangan antara harapan dan kemampuan memenuhi harapan memicu ketidakpuasan yang dapat berujung pada aksi kolektif. Kurer dkk. [6] menemukan bahwa keluhan ekonomi objektif berhubungan dengan partisipasi protes. Brancati [7] menunjukkan bahwa kondisi ekonomi yang memburuk mendorong munculnya protes prodemokrasi. Di Indonesia, Barron dkk. [8] dan Tadjoeddin [9] menemukan kaitan antara kemiskinan, pembangunan ekonomi, dan konflik lokal, sedangkan Tadjoeddin dkk. [10] mengaitkan ketimpangan regional dengan konflik vertikal. Teori ini mendasari variabel persentase penduduk miskin dan tingkat pengangguran terbuka.

**Mobilisasi sumber daya.** McCarthy dan Zald [2] menekankan bahwa keluhan saja tidak cukup; aksi memerlukan sumber daya dan organisasi. Konsentrasi penduduk perkotaan menurunkan biaya koordinasi dan memperbesar potensi perlawanan [11]. Dalton dkk. [12] menunjukkan bahwa pendidikan dan pembangunan meningkatkan kecenderungan protes. McAdam [13] memperkenalkan konsep ketersediaan biografis: individu tanpa ikatan kerja lebih mudah terlibat. Teori ini mendasari variabel kepadatan penduduk, rata-rata lama sekolah, dan pengeluaran per kapita.

**Struktur kesempatan politik.** Eisinger [3] berpendapat bahwa protes diarahkan pada institusi dan pejabat yang dapat dijangkau. Ibu kota provinsi menjadi tempat kedudukan gubernur dan DPRD provinsi sehingga menjadi sasaran aksi.

***Youth bulge*.** Urdal [14] menemukan bahwa proporsi penduduk muda yang besar berhubungan dengan risiko kekerasan politik, karena kelompok ini memiliki ongkos peluang rendah untuk terlibat dalam aksi. Proporsi penduduk 15–24 tahun juga menjadi proksi kasar populasi pelajar dan mahasiswa yang dominan dalam protes 2025.

### B. Geographically Weighted Regression

GWR [4], [5] memperluas regresi linear dengan membiarkan koefisien berubah menurut lokasi. Koefisien di lokasi *i* diestimasi dengan kuadrat terkecil berbobot, dengan bobot yang menurun seiring jarak dari *i*. GWR telah dipakai untuk kajian sosial di tingkat kabupaten/kota di Indonesia, misalnya kerawanan kriminalitas di Sumatra dengan prediktor rata-rata lama sekolah, kepadatan penduduk, dan pengangguran [15]. Untuk data hitungan tersedia varian Geographically Weighted Poisson Regression [16]. Data kejadian ACLED [17] telah luas dipakai dalam studi konflik dan protes, tetapi pemodelan spasial lokal protes di Indonesia pada tingkat kabupaten/kota masih jarang. [TODO: tambah 1–2 studi GWR/protes terkait bila ada]

## III. DATA DAN METODE

### A. Unit Analisis dan Variabel Respons

Unit analisis adalah 514 kabupaten/kota menurut kode BPS 2025 semester I (38 provinsi). Batas wilayah memakai layer BIG edisi 7 September 2023 yang dipadankan dengan kode BPS melalui kode PUM.

Data kejadian berasal dari ACLED [17] untuk Indonesia, 20 Oktober 2024 sampai 16 November 2025 (4.978 kejadian: 4.415 *Protests* dan 563 *Riots*). Dalam klasifikasi ACLED, demonstrasi terdiri atas *Protests* (damai) dan *Violent demonstration* (massa melakukan kekerasan atau perusakan); keduanya adalah aksi protes. Sub-kategori *Riots* lainnya, *Mob violence* (main hakim sendiri dan bentrok antarkelompok), bukan aksi protes dan dikeluarkan. Y utama dengan demikian mencakup 4.661 kejadian *Protests* dan *Violent demonstration*. Definisi ini ditetapkan sebelum pemodelan; *Protests* saja dianalisis sebagai uji sensitivitas.

Setiap kejadian dialokasikan ke kabupaten/kota dengan uji titik-dalam-poligon dan dicocokkan dengan label wilayah ACLED. Empat kebijakan alokasi disusun (Tabel I). Kebijakan utama adalah *enhanced*, yang mengalokasikan 4.526 kejadian (97,1%), termasuk 243 dari 246 *Violent demonstration*; 111 kejadian masih memerlukan tinjauan dan 24 tidak teralokasi.

**TABEL I**
**Kebijakan Alokasi Kejadian ke Kabupaten/Kota**

| Kebijakan | Aturan ringkas | Kejadian teralokasi | Wilayah nol |
| --- | --- | ---: | ---: |
| *conservative* | Label provinsi dan kab/kota sesuai titik, presisi 1 | 3.343 | 157 |
| *ambiguity_resolved* | + titik tunggal dalam himpunan label pada provinsi sama | 4.179 | 109 |
| ***enhanced*** (utama) | + alias terverifikasi (Jakarta Pusat) | **4.526** | **108** |
| *permissive* | + kandidat dengan presisi atau label meragukan | 4.637 | 93 |

Jumlah penduduk memakai data Dukcapil Desember 2024 (Kepmendagri 300.2.2-2138/2025). Karena jumlah kejadian sangat overdispersi (dispersi Pearson model Poisson dengan offset dan seluruh X = 10,21), respons dimodelkan sebagai

$$
y_i = \ln\left(1 + \frac{100\,000\,Y_i}{P_i}\right),
$$

dengan $Y_i$ jumlah kejadian dan $P_i$ jumlah penduduk. Model Negative Binomial dengan offset $\ln P_i$ dipakai sebagai uji ketahanan.

### B. Variabel Penjelas

Tujuh variabel penjelas dipilih berdasarkan teori pada Bagian II dan ketersediaan data lengkap untuk 514 wilayah (Tabel II). Semua data BPS diambil melalui WebAPI BPS untuk tahun data 2024. Indeks Pembangunan Manusia tidak dipakai karena merupakan gabungan RLS dan pengeluaran. Rasio Gini dan akses internet tidak tersedia lengkap pada tingkat kabupaten/kota.

**TABEL II**
**Variabel Penjelas, Sumber, dan Dasar Teori**

| Variabel | Definisi | Sumber (2024) | Teori | Arah dugaan |
| --- | --- | --- | --- | --- |
| `log_kepadatan` | ln(penduduk/km²) | Dukcapil; luas poligon BIG | Mobilisasi sumber daya [2], [11] | + |
| `ibukota_prov` | 1 jika memuat ibu kota provinsi | Status 2025 | Kesempatan politik [3] | + |
| `p_miskin` | % penduduk miskin (Maret) | BPS var 621 | Deprivasi relatif [1], [6], [8] | +/− |
| `tpt` | Tingkat pengangguran terbuka (Agustus), % | BPS var 2824 | Keluhan ekonomi, ketersediaan biografis [6], [7], [13] | + |
| `rls` | Rata-rata lama sekolah, tahun | BPS var 415 | Mobilisasi sumber daya [12] | + |
| `log_pengeluaran` | ln(pengeluaran per kapita disesuaikan) | BPS var 416 | Sumber daya vs kesulitan ekonomi [7], [12] | +/− |
| `p_muda` | % penduduk 15–24 tahun | BPS var 2790 | *Youth bulge* [14] | + |

Seluruh nilai X diukur sebelum atau pada awal periode kejadian, sehingga tidak dipengaruhi oleh protes yang dimodelkan. Faktor inflasi varians (VIF) maksimum adalah 3,93 (`log_pengeluaran`), di bawah ambang 5.

### C. Matriks Bobot Spasial dan Autokorelasi

Bobot *Queen contiguity* tidak sesuai untuk negara kepulauan: 52 wilayah tidak memiliki tetangga. Penelitian ini memakai *k-nearest neighbours* dengan k = 8, nilai k terkecil yang menghubungkan seluruh 514 wilayah dalam satu komponen, dihitung dari titik representatif poligon pada proyeksi luas sama EPSG:6933 dan distandardisasi baris. Autokorelasi global diuji dengan Moran's I [18] dan pola lokal dengan LISA [19], masing-masing dengan 999 permutasi.

### D. Model Global (OLS)

$$
y_i = \beta_0 + \sum_{k=1}^{7} \beta_k x_{ik} + \varepsilon_i .
$$

Karena uji Breusch–Pagan menunjukkan heteroskedastisitas, signifikansi koefisien memakai galat baku robust HC3 [20]. Autokorelasi residual diuji dengan Moran's I.

### E. Geographically Weighted Regression

$$
y_i = \beta_0(u_i,v_i) + \sum_{k=1}^{7} \beta_k(u_i,v_i)\, x_{ik} + \varepsilon_i ,
$$

dengan $(u_i,v_i)$ koordinat lokasi *i*. Koefisien lokal diestimasi dengan

$$
\hat{\boldsymbol\beta}(i) = \left(\mathbf{X}^\top \mathbf{W}_i \mathbf{X}\right)^{-1} \mathbf{X}^\top \mathbf{W}_i \mathbf{y},
$$

dengan $\mathbf{W}_i$ matriks diagonal bobot kernel *adaptive bisquare*

$$
w_{ij} = \begin{cases} \left[1 - (d_{ij}/b_i)^2\right]^2 & d_{ij} < b_i \\ 0 & \text{lainnya,} \end{cases}
$$

$d_{ij}$ jarak lingkaran besar, dan $b_i$ jarak ke tetangga ke-*N* dari lokasi *i*. Jumlah tetangga *N* dipilih dengan meminimalkan AICc [21]:

$$
\mathrm{AICc} = n \ln(\hat\sigma^2) + n\ln(2\pi) + n\,\frac{n + \mathrm{tr}(\mathbf{S})}{n - 2 - \mathrm{tr}(\mathbf{S})},
$$

dengan $\mathbf{S}$ matriks *hat*. X distandardisasi agar koefisien lokal dapat dibandingkan. Signifikansi lokal memakai alpha yang dikoreksi untuk uji berganda [22]. Variasi spasial tiap koefisien diuji dengan uji Monte Carlo 100 iterasi. Estimasi memakai pustaka mgwr 2.2.1 [23].

### F. Evaluasi dan Uji Ketahanan

Kecocokan dalam sampel dibandingkan dengan R², R² terkoreksi, AICc, dan Moran's I residual. Karena ukuran ini dapat menguntungkan model yang lebih fleksibel, kemampuan prediksi diuji dengan validasi silang spasial berbasis blok [24]: 514 wilayah dibagi menjadi lima blok geografis berukuran sama dengan tiga rancangan, yaitu (1) pita bujur (barat–timur), (2) pita lintang (utara–selatan), dan (3) pita bujur dengan buffer 100 km yang mengeluarkan data latih di dekat wilayah uji. Di setiap fold, standardisasi, pemilihan bandwidth (validasi silang internal empat blok), dan estimasi koefisien hanya memakai wilayah latih. OLS dan GWR dievaluasi pada fold yang identik dengan RMSE, MAE, dan R² *out-of-fold* pada skala respons.

Uji ketahanan mencakup: (a) model Negative Binomial dengan offset penduduk; (b) bobot KNN k = 6; (c) keempat kebijakan alokasi pada Tabel I; dan (d) Y tanpa *Violent demonstration* (*Protests* saja).

## IV. HASIL

### A. Statistik Deskriptif dan Autokorelasi Spasial

Rata-rata jumlah kejadian per kabupaten/kota adalah 8,8 (median 3, maksimum 347 di Jakarta Pusat), dan 108 wilayah (21,0%) bernilai nol. Laju rata-rata adalah 2,04 kejadian per 100 ribu penduduk (median 0,76). Laju tertinggi terdapat di Jakarta Pusat (32,8), Kota Sorong (24,5), Kota Jayapura (24,2), Kota Palopo (19,1), dan Kota Ambon (16,4). Jumlah kejadian bulanan memuncak pada Agustus (409) dan September 2025 (547).

Laju protes berautokorelasi spasial positif (Moran's I = 0,154; z = 7,55; p = 0,001). LISA (Gbr. 2) mengidentifikasi 37 wilayah tinggi-tinggi, hampir seluruhnya di Indonesia timur (Papua 14, Sulawesi 12, Maluku 10, dan Kota Bogor), serta 34 wilayah rendah-rendah di Kalimantan (16), Sumatra (15), dan Bali–Nusa Tenggara (3). Terdapat pula 12 wilayah tinggi-rendah dan 16 rendah-tinggi.

![Gbr. 1](../results/figures/06_map_y.png)
*Gbr. 1. Laju aksi protes per 100 ribu penduduk per kabupaten/kota, 20 Oktober 2024 – 16 November 2025.*

![Gbr. 2](../results/figures/06_lisa.png)
*Gbr. 2. Klaster LISA laju protes (KNN k = 8, 999 permutasi, p < 0,05).*

### B. Model Global (OLS)

OLS menjelaskan 33,1% variasi laju protes (R² terkoreksi 0,322; F = 35,8; p < 0,001). Tiga variabel signifikan pada α = 0,05 (Tabel III). Kabupaten/kota yang memuat ibu kota provinsi memiliki log-laju 1,22 lebih tinggi. Setiap tambahan satu tahun rata-rata lama sekolah berasosiasi dengan kenaikan log-laju 0,115, dan setiap tambahan satu poin persen penduduk miskin dengan kenaikan 0,022. TPT signifikan pada taraf 10% (p = 0,083). Kepadatan, pengeluaran per kapita, dan proporsi penduduk muda tidak signifikan secara global.

**TABEL III**
**Koefisien OLS (Galat Baku HC3)**

| Variabel | Koefisien | GB HC3 | p | Koef. terstandar |
| --- | ---: | ---: | ---: | ---: |
| Konstanta | −1,017 | 2,338 | 0,664 | 0,772 |
| `log_kepadatan` | 0,001 | 0,022 | 0,954 | 0,002 |
| `ibukota_prov` | **1,218** | 0,120 | <0,001 | 0,319 |
| `p_miskin` | **0,022** | 0,007 | 0,002 | 0,154 |
| `tpt` | 0,028 | 0,016 | 0,083 | 0,055 |
| `rls` | **0,115** | 0,028 | <0,001 | 0,185 |
| `log_pengeluaran` | −0,008 | 0,248 | 0,975 | −0,002 |
| `p_muda` | 0,024 | 0,023 | 0,292 | 0,038 |

Diagnostik menunjukkan residual heteroskedastis (Breusch–Pagan = 64,9; p < 0,001) dan tidak normal (Jarque–Bera = 55,6; p < 0,001). Bilangan kondisi 4,33 menandakan multikolinearitas tidak bermasalah. Residual masih berautokorelasi spasial (Moran's I = 0,183; p = 0,001), sehingga asumsi independensi galat dilanggar dan terdapat pola spasial yang tidak ditangkap model global.

### C. Geographically Weighted Regression

Bandwidth optimal adalah 300 tetangga (58% dari seluruh wilayah), yang menunjukkan variasi koefisien berskala regional, bukan sangat lokal. R² lokal berkisar 0,37–0,58, tertinggi di Kalimantan dan Jawa (median 0,53 dan 0,50) dan terendah di Bali–Nusa Tenggara, Maluku, dan Papua (median 0,39–0,40). Bilangan kondisi lokal maksimum 7,11, jauh di bawah ambang 30, sehingga tidak ada masalah kolinearitas lokal. Ringkasan koefisien lokal terstandar disajikan pada Tabel IV dan petanya pada Gbr. 3.

**TABEL IV**
**Ringkasan Koefisien Lokal GWR (X Terstandar, *N* = 300)**

| Variabel | Min | Median | Maks | Signifikan (+) | Signifikan (−) | p variabilitas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Konstanta | 0,502 | 0,731 | 0,970 | 514 | 0 | <0,01 |
| `log_kepadatan` | −0,180 | 0,142 | 0,336 | 145 | 27 | <0,01 |
| `ibukota_prov` | 0,176 | 0,245 | 0,423 | 514 | 0 | 0,01 |
| `p_miskin` | −0,100 | 0,072 | 0,172 | 0 | 0 | 0,03 |
| `tpt` | −0,041 | 0,052 | 0,202 | 127 | 0 | <0,01 |
| `rls` | −0,038 | 0,189 | 0,278 | 306 | 0 | 0,01 |
| `log_pengeluaran` | −0,199 | −0,001 | 0,159 | 0 | 0 | 0,01 |
| `p_muda` | −0,029 | 0,101 | 0,240 | 213 | 0 | <0,01 |

*Signifikansi lokal pada alpha terkoreksi 0,0138 (|t| > 2,47). p variabilitas dari uji Monte Carlo 100 iterasi.*

Pola utama koefisien lokal adalah sebagai berikut.

- **Ibu kota provinsi** signifikan positif di seluruh 514 wilayah, dengan efek terbesar di Papua (median 0,42) dan Maluku (0,40) dan terkecil di Sumatra (0,18).
- **Rata-rata lama sekolah** signifikan positif di 306 wilayah di Sumatra (94), Jawa (86), Sulawesi (53), Kalimantan (41), dan Bali–Nusa Tenggara (31), tetapi tidak signifikan di Maluku dan Papua (median mendekati nol).
- **Proporsi penduduk muda**, yang tidak signifikan secara global, signifikan positif di 213 wilayah, seluruhnya di Sulawesi (81), Kalimantan (41), Papua (41), Bali–Nusa Tenggara (29), dan Maluku (21); tidak ada di Jawa dan Sumatra.
- **Kepadatan penduduk** berbalik arah antarwilayah: signifikan positif di 145 wilayah di Sulawesi (58), Kalimantan (47), Bali–Nusa Tenggara (29), dan Jawa (11), tetapi signifikan negatif di 27 wilayah di Papua (23) dan Maluku (4). Inilah alasan koefisien globalnya mendekati nol.
- **TPT** signifikan positif di 127 wilayah, terutama di Sumatra (59), Papua (42), dan Maluku (20).
- **Persentase penduduk miskin** dan **pengeluaran per kapita** tidak signifikan di wilayah mana pun setelah koreksi uji berganda.

Uji variabilitas menolak hipotesis koefisien konstan untuk seluruh variabel (p ≤ 0,03). Nilai p dihitung dari 100 iterasi sehingga resolusinya 0,01; untuk `p_miskin` (p = 0,03) bukti variasinya paling lemah.

![Gbr. 3](../results/figures/08_gwr_coefficients.png)
*Gbr. 3. Koefisien lokal GWR (X terstandar). Wilayah tidak signifikan pada alpha terkoreksi ditampilkan pudar.*

### D. Perbandingan Model

GWR mengungguli OLS pada seluruh ukuran dalam sampel (Tabel V). Penurunan AICc sebesar 66,4 jauh melampaui ambang 3 yang lazim dipakai untuk menyatakan perbedaan bermakna. Autokorelasi residual turun lebih dari separuh, tetapi masih signifikan (I = 0,079; p = 0,001).

**TABEL V**
**Perbandingan OLS dan GWR (Dalam Sampel)**

| Model | tr(S) | R² | R² terkoreksi | AICc | RSS | Moran's I residual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| OLS | 8,0 | 0,331 | 0,322 | 947,32 | 183,40 | 0,183 (p = 0,001) |
| GWR | 29,1 | 0,462 | 0,430 | 880,93 | 147,48 | 0,079 (p = 0,001) |

Hasil validasi silang spasial disajikan pada Tabel VI. GWR memberikan RMSE dan MAE gabungan lebih rendah daripada OLS pada ketiga rancangan blok. Penurunan RMSE berkisar 0,76–3,39% dan penurunan MAE 1,81–4,69%. Keunggulan terbesar justru muncul pada rancangan dengan buffer 100 km, sehingga keunggulan GWR tidak semata berasal dari kebocoran informasi tetangga dekat. Namun GWR tidak selalu unggul di setiap fold: pada pita bujur paling timur (Maluku–Papua), RMSE GWR lebih tinggi (0,988 vs 0,921). Pada fold ini, median jarak wilayah uji ke wilayah latih terdekat mencapai 672 km. R² *out-of-fold* kedua model rendah (0,20–0,29), yang menunjukkan bahwa sebagian besar variasi laju protes belum dijelaskan oleh tujuh variabel struktural ini.

**TABEL VI**
**Validasi Silang Spasial Lima Blok (Gabungan *Out-of-Fold*, n = 514)**

| Rancangan blok | RMSE OLS / GWR | Δ RMSE | MAE OLS / GWR | Δ MAE | R² OLS / GWR |
| --- | --- | ---: | --- | ---: | --- |
| Pita bujur | 0,642 / 0,637 | −0,76% | 0,493 / 0,475 | −3,62% | 0,203 / 0,215 |
| Pita lintang | 0,613 / 0,604 | −1,44% | 0,477 / 0,468 | −1,81% | 0,272 / 0,293 |
| Pita bujur + buffer 100 km | 0,640 / 0,619 | −3,39% | 0,493 / 0,470 | −4,69% | 0,206 / 0,259 |

*[TODO: angka Tabel VI dan paragraf di atasnya masih memakai Y Protests saja (`docs/predictive_robustness.md`, spesifikasi `seven_group`). Validasi silang perlu dijalankan ulang pada Y utama (Protests + Violent demonstration), lalu tabel dan teks diperbarui.]*

### E. Uji Ketahanan

Model Negative Binomial (α = 0,868; p < 0,001) mengonfirmasi arah utama OLS: ibu kota provinsi (IRR per simpangan baku 1,49), RLS (1,68), dan kemiskinan (1,36) signifikan positif (p < 0,001). Berbeda dengan OLS, proporsi penduduk muda juga signifikan (IRR 1,16; p = 0,005). Kepadatan, TPT, dan pengeluaran tetap tidak signifikan.

GWR memberikan AICc lebih rendah daripada OLS pada seluruh skenario (Tabel VII). Tanpa *Violent demonstration* (*Protests* saja), hasil hampir identik: R² OLS 0,331 dan GWR 0,453, dengan jumlah wilayah signifikan per variabel hampir sama. Satu-satunya perbedaan penting adalah kepadatan: tanpa *Violent demonstration*, kepadatan hanya signifikan positif (143 wilayah) dan tidak ada wilayah signifikan negatif. Efek negatif kepadatan di Papua dengan demikian berasal dari demonstrasi dengan kekerasan di wilayah berpenduduk jarang. Pada kebijakan *conservative*, yang membuang 1.183 kejadian termasuk seluruh 347 kejadian Jakarta Pusat, koefisien kepadatan menjadi negatif pada OLS (p = 0,030) dan bertanda campuran pada GWR (54 wilayah positif, 61 negatif), dan autokorelasi residual GWR tidak lagi signifikan (I = 0,016; p = 0,177). Kesimpulan tentang kepadatan dengan demikian sensitif terhadap definisi Y, sedangkan kesimpulan tentang ibu kota provinsi dan RLS bertahan pada seluruh skenario.

**TABEL VII**
**Uji Ketahanan Definisi dan Kebijakan Y (KNN k = 8)**

| Skenario Y | Total Y | R² OLS | AICc OLS | Bandwidth GWR | R² GWR | AICc GWR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| *conservative* | 3.343 | 0,187 | 1011,87 | 207 | 0,373 | 956,29 |
| *ambiguity_resolved* | 4.179 | 0,306 | 953,29 | 313 | 0,442 | 883,26 |
| ***enhanced*** (utama) | **4.526** | **0,331** | **947,32** | **300** | **0,462** | **880,93** |
| *permissive* | 4.637 | 0,325 | 950,89 | 308 | 0,466 | 875,02 |
| *Protests* saja (*enhanced*) | 4.283 | 0,331 | 931,10 | 313 | 0,453 | 870,10 |

*Dengan KNN k = 6, hasil OLS dan GWR identik (bobot hanya dipakai untuk Moran's I); Moran's I residual 0,208 (OLS) dan 0,095 (GWR).*

## V. PEMBAHASAN

**Kesempatan politik sebagai faktor paling konsisten.** Status ibu kota provinsi adalah satu-satunya variabel yang signifikan di seluruh wilayah dan pada semua spesifikasi. Hal ini sesuai dengan struktur kesempatan politik [3]: protes diarahkan ke tempat kedudukan pemerintah daerah. Efek yang lebih besar di Papua dan Maluku dapat dijelaskan oleh pemusatan institusi, media, dan perguruan tinggi di kota ibu kota pada wilayah dengan jaringan transportasi terbatas, sehingga aksi lebih terkonsentrasi di satu kota.

**Sumber daya lebih menonjol daripada keluhan.** RLS berasosiasi positif dengan protes di sebagian besar Indonesia bagian barat dan tengah, sejalan dengan model sumber daya [2], [12]. Sebaliknya, kemiskinan signifikan secara global (OLS dan Negative Binomial) tetapi tidak signifikan secara lokal. Hal ini menunjukkan bahwa efek kemiskinan bersifat lemah dan tersebar: cukup untuk terdeteksi dengan seluruh sampel, tetapi tidak cukup kuat pada subsampel lokal setelah koreksi uji berganda. Dukungan terhadap teori deprivasi relatif dengan demikian terbatas. Hal ini sesuai dengan argumen bahwa kemiskinan objektif berbeda dari deprivasi relatif yang dirasakan [1].

***Youth bulge* sebagai fenomena regional.** Proporsi penduduk muda tidak signifikan dalam OLS, tetapi signifikan di 213 wilayah di Indonesia tengah dan timur dan signifikan dalam Negative Binomial. Model global menyembunyikan hubungan ini karena efeknya mendekati nol di Jawa dan Sumatra. Ini adalah contoh langsung heterogenitas spasial yang menjadi alasan penggunaan GWR.

**Kepadatan berbalik arah.** Di Sulawesi, Kalimantan, dan Bali–Nusa Tenggara, wilayah yang lebih padat mencatat laju protes lebih tinggi, sesuai teori mobilisasi sumber daya [2], [11]. Di Papua hubungannya terbalik: wilayah berpenduduk jarang justru mencatat laju lebih tinggi. Hal ini sejalan dengan temuan Tadjoeddin [9] bahwa permusuhan elektoral di Indonesia lebih tinggi di daerah yang kurang urban. Uji ketahanan menunjukkan efek negatif ini hanya muncul ketika demonstrasi dengan kekerasan dimasukkan, sehingga kemungkinan mencerminkan karakter aksi di Papua yang berbeda dari wilayah lain. Temuan ini juga menunjukkan bahwa koefisien global yang mendekati nol dapat menyembunyikan dua hubungan yang berlawanan. [TODO: diskusi konteks isu Papua dengan sumber]

**Klaster Indonesia timur.** Klaster tinggi-tinggi di Papua, Maluku, dan Sulawesi menunjukkan bahwa laju protes per penduduk di wilayah ini tinggi meskipun jumlah absolutnya lebih kecil dibandingkan Jawa. Sebagian dapat berasal dari isu lokal yang khas, dan sebagian dari efek penyebut penduduk yang kecil. [TODO: diskusi konteks isu daerah dengan sumber]

**Nilai tambah GWR.** Dalam sampel, GWR jelas lebih baik. Di luar sampel, keunggulannya konsisten tetapi kecil, dan GWR bisa lebih buruk ketika harus memprediksi wilayah yang jauh dari data latih. Implikasinya, GWR lebih tepat diposisikan sebagai alat untuk memahami variasi hubungan antarwilayah daripada alat prediksi. Autokorelasi residual GWR yang masih signifikan menunjukkan adanya proses spasial yang belum dimodelkan, misalnya difusi protes antarwilayah atau variabel yang belum tersedia seperti jumlah mahasiswa dan akses internet.

### Keterbatasan

1. **Desain lintas wilayah.** Hasil adalah asosiasi, bukan hubungan sebab-akibat, dan tidak boleh diartikan pada tingkat individu (*ecological fallacy*).
2. **Data kejadian.** ACLED bergantung pada liputan media sehingga dapat bias ke wilayah dengan liputan lebih baik; 135 kejadian (2,9%) tidak masuk Y utama.
3. **Penggabungan kategori.** Demonstrasi damai dan dengan kekerasan digabung dalam satu Y. Jumlah demonstrasi dengan kekerasan (243) terlalu sedikit untuk dimodelkan terpisah dengan GWR, padahal mekanismenya dapat berbeda.
4. **Ketidakcocokan waktu.** Batas BIG 2023, X 2024, dan kejadian 2024–2025; pemekaran dan perubahan batas dapat memengaruhi alokasi di dekat batas.
5. **Variabel terbatas.** Jumlah mahasiswa, akses internet, dan ketimpangan tidak tersedia lengkap; `p_muda` hanya proksi kasar.
6. **Respons log-laju.** Transformasi log(1 + laju) memudahkan model Gaussian tetapi memberi bobot berlebih pada wilayah berpenduduk kecil.
7. **MAUP.** Hasil dapat berubah bila unit analisis diganti (misalnya provinsi atau kecamatan).

## VI. KESIMPULAN

Laju aksi protes di 514 kabupaten/kota Indonesia selama 20 Oktober 2024 – 16 November 2025 mengelompok secara spasial dengan klaster tinggi di Indonesia timur. OLS menunjukkan bahwa status ibu kota provinsi, rata-rata lama sekolah, dan persentase penduduk miskin berasosiasi positif dengan laju protes, tetapi model ini menyisakan autokorelasi spasial pada residual. GWR memberikan kecocokan lebih baik (R² 0,462 vs 0,331; AICc turun 66,4) dan mengungkap bahwa pengaruh pendidikan, proporsi penduduk muda, kepadatan, dan pengangguran hanya berlaku di wilayah tertentu, bahkan kepadatan berbalik arah di Papua, sedangkan status ibu kota provinsi berpengaruh di seluruh wilayah. Validasi silang spasial mengonfirmasi bahwa GWR juga memprediksi sedikit lebih baik di luar sampel. Dengan demikian, model spasial lebih tepat untuk memodelkan sebaran protes di Indonesia, terutama untuk memahami perbedaan faktor pendorong antarwilayah.

Penelitian lanjutan dapat (a) memakai Multiscale GWR agar setiap variabel memiliki bandwidth sendiri; (b) memakai GWPR atau Negative Binomial lokal untuk data hitungan; (c) menambah variabel jumlah mahasiswa, akses internet, dan isu lokal; serta (d) memperluas periode ke 2015–2025 dengan Geographically and Temporally Weighted Regression untuk melihat perubahan pola dari waktu ke waktu.

## UCAPAN TERIMA KASIH

[TODO: opsional. ACLED (data kejadian), BPS (WebAPI), BIG (batas wilayah).]

## REFERENSI

<!-- Format IEEE. Semua referensi tercatat di research/literature_review/literature_matrix.csv beserta status verifikasinya. -->

[1] T. R. Gurr, *Why Men Rebel*. Princeton, NJ, USA: Princeton Univ. Press, 1970.

[2] J. D. McCarthy and M. N. Zald, "Resource mobilization and social movements: A partial theory," *Amer. J. Sociol.*, vol. 82, no. 6, pp. 1212–1241, 1977, doi: 10.1086/226464.

[3] P. K. Eisinger, "The conditions of protest behavior in American cities," *Amer. Political Sci. Rev.*, vol. 67, no. 1, pp. 11–28, 1973.

[4] C. Brunsdon, A. S. Fotheringham, and M. E. Charlton, "Geographically weighted regression: A method for exploring spatial nonstationarity," *Geogr. Anal.*, vol. 28, no. 4, pp. 281–298, 1996, doi: 10.1111/j.1538-4632.1996.tb00936.x.

[5] A. S. Fotheringham, C. Brunsdon, and M. Charlton, *Geographically Weighted Regression: The Analysis of Spatially Varying Relationships*. Chichester, U.K.: Wiley, 2002.

[6] T. Kurer, S. Häusermann, B. Wüest, and M. Enggist, "Economic grievances and political protest," *Eur. J. Political Res.*, vol. 58, no. 3, pp. 866–892, 2019, doi: 10.1111/1475-6765.12318.

[7] D. Brancati, "Pocketbook protests: Explaining the emergence of pro-democracy protests worldwide," *Comparative Political Stud.*, vol. 47, no. 11, pp. 1503–1530, 2014, doi: 10.1177/0010414013512603.

[8] P. Barron, K. Kaiser, and M. Pradhan, "Understanding variations in local conflict: Evidence and implications from Indonesia," *World Develop.*, vol. 37, no. 3, pp. 698–713, 2009.

[9] M. Z. Tadjoeddin, "Electoral conflict and the maturity of local democracy in Indonesia: Testing the modernisation hypothesis," *J. Asia Pacific Economy*, vol. 17, no. 3, pp. 476–497, 2012, doi: 10.1080/13547860.2012.694705.

[10] M. Z. Tadjoeddin, W. I. Suharyo, and S. Mishra, "Regional disparity and vertical conflict in Indonesia," *J. Asia Pacific Economy*, vol. 6, no. 3, pp. 283–304, 2001, doi: 10.1080/13547860120097368.

[11] J. Wallace, "Cities, redistribution, and authoritarian regime survival," *J. Politics*, vol. 75, no. 3, pp. 632–645, 2013, doi: 10.1017/S0022381613000340.

[12] R. J. Dalton, A. Van Sickle, and S. Weldon, "The individual–institutional nexus of protest behaviour," *Brit. J. Political Sci.*, vol. 40, no. 1, pp. 51–73, 2010, doi: 10.1017/S000712340999038X.

[13] D. McAdam, "Recruitment to high-risk activism: The case of Freedom Summer," *Amer. J. Sociol.*, vol. 92, no. 1, pp. 64–90, 1986, doi: 10.1086/228463.

[14] H. Urdal, "A clash of generations? Youth bulges and political violence," *Int. Stud. Quart.*, vol. 50, no. 3, pp. 607–630, 2006.

[15] I. S. K. Ilma and H. Usman, "Pendekatan analisis spasial untuk mengkaji kerawanan kriminalitas di Pulau Sumatra tahun 2022," *J. Kependudukan Indonesia*, vol. 19, no. 1, pp. 55–68, 2024, doi: 10.55981/jki.2024.5044.

[16] T. Nakaya, A. S. Fotheringham, C. Brunsdon, and M. Charlton, "Geographically weighted Poisson regression for disease association mapping," *Statist. Med.*, vol. 24, no. 17, pp. 2695–2717, 2005, doi: 10.1002/sim.2129.

[17] C. Raleigh, A. Linke, H. Hegre, and J. Karlsen, "Introducing ACLED: An armed conflict location and event dataset," *J. Peace Res.*, vol. 47, no. 5, pp. 651–660, 2010, doi: 10.1177/0022343310378914.

[18] P. A. P. Moran, "Notes on continuous stochastic phenomena," *Biometrika*, vol. 37, no. 1/2, pp. 17–23, 1950, doi: 10.1093/biomet/37.1-2.17.

[19] L. Anselin, "Local indicators of spatial association: LISA," *Geogr. Anal.*, vol. 27, no. 2, pp. 93–115, 1995, doi: 10.1111/j.1538-4632.1995.tb00338.x.

[20] J. S. Long and L. H. Ervin, "Using heteroscedasticity consistent standard errors in the linear regression model," *Amer. Statistician*, vol. 54, no. 3, pp. 217–224, 2000, doi: 10.2307/2685594.

[21] C. M. Hurvich, J. S. Simonoff, and C.-L. Tsai, "Smoothing parameter selection in nonparametric regression using an improved Akaike information criterion," *J. Roy. Statist. Soc. B*, vol. 60, no. 2, pp. 271–293, 1998, doi: 10.1111/1467-9868.00125.

[22] A. R. da Silva and A. S. Fotheringham, "The multiple testing issue in geographically weighted regression," *Geogr. Anal.*, vol. 48, no. 3, pp. 233–247, 2016, doi: 10.1111/gean.12084.

[23] T. M. Oshan, Z. Li, W. Kang, L. J. Wolf, and A. S. Fotheringham, "mgwr: A Python implementation of multiscale geographically weighted regression for investigating process spatial heterogeneity and scale," *ISPRS Int. J. Geo-Inf.*, vol. 8, no. 6, p. 269, 2019, doi: 10.3390/ijgi8060269.

[24] D. R. Roberts *et al.*, "Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure," *Ecography*, vol. 40, no. 8, pp. 913–929, 2017, doi: 10.1111/ecog.02881.

[TODO: sumber data sebagai referensi: ACLED (tanggal unduh), BPS WebAPI, BIG, Kepmendagri 300.2.2-2138/2025.]
