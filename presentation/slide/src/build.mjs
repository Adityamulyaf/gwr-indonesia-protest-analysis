// Membuat slide.html. Perlu paket npm: katex, @fontsource/montserrat.
// node build.mjs <folder node_modules> <keluaran.html>, lalu cetak ke PDF dengan Chrome headless.
import { createRequire } from "node:module";
import { pathToFileURL, fileURLToPath } from "node:url";
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";

const [mods, out] = process.argv.slice(2);
const katex = createRequire(path.join(mods, "x.js"))("katex");
const url = (p) => pathToFileURL(p).href;
const here = path.dirname(fileURLToPath(import.meta.url));
const img = (n) => url(path.join(here, "img", n));
const paper = (n) => url(path.join(here, "../../../results/figures", n));
const R = String.raw;
const D = (t) => katex.renderToString(t, { displayMode: true, throwOnError: true });
const m = (t) => katex.renderToString(t, { throwOnError: true });

const slides = [];
let no = 0;
const add = (judul, isi, kelas = "") => {
  no += 1;
  slides.push(`<section class="${kelas}"><i class="bar"></i><h2>${judul}</h2><div class="body">${isi}</div><b class="no">${no}</b></section>`);
};
const raw = (isi, kelas) => { no += 1; slides.push(`<section class="${kelas}"><i class="bar"></i>${isi}<b class="no">${no}</b></section>`); };

// 1
raw(`<div class="cover"><p class="mk">Proyek Machine Learning</p>
<h1>Pemodelan Spasial Sebaran Aksi Protes di Indonesia 2024-2025</h1>
<p class="sub">Perbandingan Model Non-Spasial dan Model Spasial</p>
<div class="team"><span>Firizqi Aditya Mulya (L0124016)</span><span>Fathoni Nugraho (L0124055)</span><span>Devan Huda Fadhilah (L0124095)</span><span>Rifa Arya Purbadi (L0124118)</span><span>Rhefa Alea Davendra (L0123120)</span></div>
<p class="inst">Informatika, Universitas Sebelas Maret</p></div>`, "title");

// 2
add("Apakah faktor protes sama di semua daerah?", `
<figure class="map"><img src="${paper("06_map_y.png")}"><figcaption>Skala respons: ln(1 + laju per 100 ribu penduduk)</figcaption></figure>
<div class="stats"><p><b>4.526</b> kejadian</p><p><b>514</b> kabupaten/kota</p><p><b>347</b> di Jakarta Pusat</p><p><b>108</b> wilayah nol kejadian</p></div>`);

// 3
add("Laju protes mengelompok secara spasial", `
<figure class="map"><img src="${paper("06_lisa.png")}"><figcaption>Klaster LISA, KNN k = 8, p &lt; 0,05, bersifat eksploratif</figcaption></figure>
<div class="stats"><p><b>0,154</b> Moran's I (p = 0,001)</p><p><b>37</b> tinggi-tinggi, terbanyak di timur</p><p><b>34</b> rendah-rendah</p></div>`);

// 4
add("Dari titik kejadian ke data latih", `
<div class="flow"><div><b>4.661</b>kejadian ACLED: Protests dan Violent demonstration</div><div><b>Spatial join</b>titik ke batas BIG, presisi lokasi 1</div><div><b>4.526</b>kejadian teralokasi ke kabupaten/kota</div><div><b>514 × 7</b>wilayah dan<br>variabel X</div></div>
<div class="two"><div class="panel y">${D(R`y_i = \ln\left(1 + \frac{100.000\,Y_i}{P_i}\right)`)}<p>${m("Y_i")}: jumlah kejadian, ${m("P_i")}: penduduk</p></div>
<ul><li><b>Dibagi penduduk</b> agar wilayah besar tidak otomatis tinggi</li><li><b>Logaritma</b> mengurangi kemencengan</li><li><b>Ditambah 1</b> karena 108 wilayah nol</li><li>Dispersi Poisson <b>10,21</b>, jauh di atas 1</li></ul></div>`);

// 5
add("Tujuh variabel X dipilih dari teori", `
<table class="big"><thead><tr><th>Teori</th><th>Gagasan</th><th>Variabel</th></tr></thead><tbody>
<tr><td>Kesempatan politik</td><td>Protes mengarah ke pusat kekuasaan</td><td>Ibu kota provinsi</td></tr>
<tr><td>Mobilisasi sumber daya</td><td>Aksi perlu jaringan dan kemampuan</td><td>Kepadatan, rata-rata lama sekolah (RLS), pengeluaran</td></tr>
<tr><td>Deprivasi relatif dan keluhan</td><td>Aksi muncul dari kekecewaan ekonomi</td><td>% penduduk miskin, pengangguran terbuka (TPT)</td></tr>
<tr><td><em>Youth bulge</em></td><td>Banyak pemuda, banyak calon peserta</td><td>% penduduk 15-24 tahun</td></tr></tbody></table>
<p class="note">VIF maksimum <b>3,93</b> (ambang 5). X distandardisasi agar koefisien dapat dibandingkan.</p>`);

// 6
add("OLS: satu set koefisien untuk seluruh Indonesia", `
<div class="steps"><div class="panel"><p>Minimalkan kuadrat galat</p>${D(R`\min_{\boldsymbol\beta}\;\lVert \mathbf y-\mathbf X\boldsymbol\beta\rVert^2`)}</div><div class="panel"><p>Turunan sama dengan nol</p>${D(R`-2\mathbf X^\top(\mathbf y-\mathbf X\boldsymbol\beta)=\mathbf 0`)}</div><div class="panel y"><p>Solusi</p>${D(R`\hat{\boldsymbol\beta}=(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\mathbf y`)}</div></div>
<div class="stats row"><p><b>0,331</b> R²</p><p><b>947,3</b> AICc</p><p><b>8</b> parameter</p><p class="hot"><b>0,183</b> Moran's I residual (p = 0,001)</p></div>
<p class="note">Galat OLS masih mengelompok di peta, jadi pola spasial belum tertangkap.</p>`);

// 7
add("GWR: satu set koefisien untuk tiap wilayah", `
<div class="two"><div><div class="panel"><p>OLS</p>${D(R`\hat{\boldsymbol\beta}=(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\mathbf y`)}</div>
<div class="panel y"><p>GWR di wilayah ${m("i")}</p>${D(R`\hat{\boldsymbol\beta}_i=(\mathbf X^\top\mathbf W_i\mathbf X)^{-1}\mathbf X^\top\mathbf W_i\mathbf y`)}</div>
<ul><li>${m(R`\mathbf W_i`)}: bobot kedekatan ke wilayah ${m("i")}</li><li>Diulang untuk <b>514</b> wilayah</li><li>Jika ${m(R`\mathbf W_i=\mathbf I`)}, GWR menjadi OLS</li></ul></div>
<figure><img src="${img("contoh.svg")}"><figcaption>Ilustrasi empat kota: dua arah yang berlawanan menjadi 0 jika digabung</figcaption></figure></div>`);

// 8
add("Bobot berasal dari jarak: kernel adaptive bisquare", `
<div class="two"><div><div class="panel y">${D(R`w_{ij}=\begin{cases}\left[1-(d_{ij}/b_i)^2\right]^2 & d_{ij}<b_i\\[4pt] 0 & \text{lainnya}\end{cases}`)}</div>
<ul><li>${m("d_{ij}")}: jarak lingkaran besar (Haversine)</li><li>${m("b_i")}: jarak urutan ke-${m("N")} dari wilayah ${m("i")}</li><li><b>Adaptif:</b> ${m("b_i")} kecil di daerah rapat, besar di daerah renggang</li></ul></div>
<figure><img src="${img("kernel.svg")}"></figure></div>`);

// 9
add("Contoh hitung: Kota Surakarta", `
<div class="two"><div><table><thead><tr><th>Wilayah</th><th class="r">Jarak (km)</th><th class="r">Bobot</th></tr></thead><tbody>
<tr><td>Surakarta</td><td class="r">0,0</td><td class="r">1,0000</td></tr><tr><td>Sukoharjo</td><td class="r">14,7</td><td class="r">0,9997</td></tr><tr><td>Lamongan</td><td class="r">173,1</td><td class="r">0,9621</td></tr><tr class="hl"><td>Kota Metro</td><td class="r">666,9</td><td class="r">0,5128</td></tr><tr><td>Sumba Timur</td><td class="r">1.056,6</td><td class="r">0,0826</td></tr><tr><td>Batu Bara</td><td class="r">1.736,3</td><td class="r">0</td></tr></tbody></table></div>
<div><div class="panel y"><p>Kota Metro, ${m("N=300")}, ${m(R`b_i=1.251{,}7`)} km</p>${D(R`\left[1-\left(\tfrac{666{,}9}{1.251{,}7}\right)^2\right]^2\approx 0{,}513`)}</div>
<table><thead><tr><th>Koefisien</th><th class="r">OLS</th><th class="r">Surakarta</th></tr></thead><tbody><tr><td>RLS</td><td class="r">0,185</td><td class="r"><b>0,232</b></td></tr><tr><td>Ibu kota provinsi</td><td class="r">0,319</td><td class="r"><b>0,246</b></td></tr><tr><td>Kepadatan</td><td class="r">0,002</td><td class="r">0,151</td></tr></tbody></table><p class="cap">Kolom Surakarta: tebal berarti signifikan lokal. X terstandar.</p></div></div>`);

// 10
add("Bandwidth adalah hyperparameter", `
<div class="two"><figure><img src="${img("aicc.svg")}"></figure>
<div><table><thead><tr><th class="r">N</th><th class="r">tr(S)</th><th class="r">R²</th><th class="r">AICc</th></tr></thead><tbody><tr><td class="r">50</td><td class="r">160,31</td><td class="r">0,689</td><td class="r">1.007,3</td></tr><tr><td class="r">100</td><td class="r">85,94</td><td class="r">0,578</td><td class="r">901,7</td></tr><tr class="hl"><td class="r">300</td><td class="r">29,06</td><td class="r">0,462</td><td class="r">880,9</td></tr><tr><td class="r">513</td><td class="r">12,76</td><td class="r">0,392</td><td class="r">908,7</td></tr></tbody></table>
<ul><li><b>N kecil:</b> variance tinggi, rawan overfit</li><li><b>N besar:</b> bias tinggi, pola lokal hilang</li><li>Kurva datar di N = 150 sampai 350</li></ul></div></div>`);

// 11
add("AICc menimbang kecocokan dan kerumitan", `
<div class="panel y wide">${D(R`\mathrm{AICc}=n\ln(\hat\sigma^2)+n\ln(2\pi)+n\,\frac{n+\mathrm{tr}(\mathbf S)}{n-2-\mathrm{tr}(\mathbf S)}`)}</div>
<table class="big"><thead><tr><th></th><th class="r">Kecocokan</th><th class="r">Konstanta</th><th class="r">Penalti</th><th class="r">AICc</th></tr></thead><tbody><tr><td>OLS, tr(S) = 8</td><td class="r">−529,7</td><td class="r">944,7</td><td class="r">532,4</td><td class="r">947,3</td></tr><tr><td>GWR, tr(S) = 29,06</td><td class="r">−641,7</td><td class="r">944,7</td><td class="r">578,0</td><td class="r"><b>880,9</b></td></tr><tr class="hl"><td>Selisih</td><td class="r">−112,0</td><td class="r">0</td><td class="r">+45,6</td><td class="r"><b>−66,4</b></td></tr></tbody></table>
<p class="note">${m(R`\mathrm{tr}(\mathbf S)`)} adalah jumlah parameter efektif, dengan ${m(R`\hat{\mathbf y}=\mathbf S\mathbf y`)}. Perbaikan kecocokan melebihi tambahan penalti.</p>`);

// 12
add("Dalam sampel, GWR lebih cocok", `
<table class="huge"><thead><tr><th></th><th class="r">OLS</th><th class="r">GWR</th></tr></thead><tbody><tr><td>R²</td><td class="r">0,331</td><td class="r"><b>0,462</b></td></tr><tr><td>R² terkoreksi</td><td class="r">0,322</td><td class="r"><b>0,430</b></td></tr><tr><td>AICc</td><td class="r">947,3</td><td class="r"><b>880,9</b></td></tr><tr><td>Moran's I residual</td><td class="r">0,183</td><td class="r"><b>0,079</b></td></tr></tbody></table>
<p class="note">Autokorelasi residual berkurang lebih dari separuh, tetapi <b>masih signifikan</b> (p = 0,001).</p>`);

// 13
const ya = JSON.parse(readFileSync(path.join(here, "img", "y_asli.json"), "utf-8"));
add("Rata-rata tebakan GWR lebih dekat ke Y asli", `
<div class="two"><figure><img src="${img("y_asli.svg")}"></figure>
<div><table class="ya"><thead><tr><th>Kawasan</th><th class="r">Y asli</th><th class="r">OLS</th><th class="r">GWR</th><th class="r">Galat OLS</th><th class="r">Galat GWR</th></tr></thead><tbody>
${ya.map((b) => `<tr><td>${b.k}</td>${b.v.map((x, i) => `<td class="r${i === 0 ? " ols" : i === 2 ? " tebal" : ""}">${x}</td>`).join("")}</tr>`).join("")}</tbody></table>
<p class="cap">Y asli, OLS, dan GWR: rata-rata log-laju. Galat: rata-rata |asli − tebakan| tiap wilayah. Dalam sampel.</p></div></div>`);

// 14
add("Koefisien global menyembunyikan pola lokal", `
<div class="two maps"><figure><figcaption>Koefisien OLS <b>0,002</b>, tidak signifikan</figcaption><img src="${img("gwr_kepadatan.png")}"></figure><figure><figcaption>Koefisien OLS <b>0,038</b>, tidak signifikan</figcaption><img src="${img("gwr_pemuda.png")}"></figure></div>
<table class="tight"><thead><tr><th>Wilayah signifikan di GWR</th><th class="r">Ibu kota</th><th class="r">RLS</th><th class="r">Pemuda</th><th class="r">Kepadatan</th><th class="r">TPT</th><th class="r">Miskin</th><th class="r">Pengeluaran</th></tr></thead><tbody><tr><td>Positif</td><td class="r">514</td><td class="r">306</td><td class="r">213</td><td class="r">145</td><td class="r">127</td><td class="r">0</td><td class="r">0</td></tr><tr><td>Negatif</td><td class="r">0</td><td class="r">0</td><td class="r">0</td><td class="r">27</td><td class="r">0</td><td class="r">0</td><td class="r">0</td></tr></tbody></table>
<p class="cap">Merah positif, biru negatif, abu-abu tidak signifikan. Efek negatif kepadatan (Papua 23, Maluku 4) tidak muncul jika hanya memakai Protests.</p>`);

// 15
add("Di luar sampel, keunggulan GWR kecil", `
<div class="two"><figure><img src="${img("cv.svg")}"></figure>
<div><div class="stats col"><p><b>0,71% - 3,24%</b> penurunan RMSE gabungan</p><p><b>10 dari 15</b> fold dimenangkan GWR</p></div>
<ul><li>Lima blok geografis, tiga rancangan</li><li>Standardisasi dan bandwidth hanya dari data latih</li><li>Galat GWR lebih kecil di Sumatra, Kalimantan, dan Maluku; lebih besar di Papua dan Bali-NT (buffer 100 km)</li></ul></div></div>`);

// 16
add("Apakah hasil bergantung pada pilihan kami?", `
<div class="two"><table><thead><tr><th>Definisi Y</th><th class="r">AICc OLS</th><th class="r">AICc GWR</th></tr></thead><tbody><tr><td>conservative</td><td class="r">1.011,9</td><td class="r"><b>956,3</b></td></tr><tr><td>ambiguity_resolved</td><td class="r">953,3</td><td class="r"><b>883,3</b></td></tr><tr class="hl"><td>enhanced (utama)</td><td class="r">947,3</td><td class="r"><b>880,9</b></td></tr><tr><td>permissive</td><td class="r">950,9</td><td class="r"><b>875,0</b></td></tr><tr><td>Protests saja</td><td class="r">931,1</td><td class="r"><b>870,1</b></td></tr></tbody></table>
<div><ul><li><b>Negative Binomial:</b> arah ibu kota, RLS, dan kemiskinan sama</li><li><b>KNN k = 6:</b> Moran residual 0,208 (OLS) dan 0,095 (GWR)</li></ul>
<div class="panel"><p><b>Keterbatasan</b></p><ul><li>Asosiasi, bukan sebab-akibat</li><li>ACLED bergantung pada liputan media</li><li>Laju tidak stabil di penduduk kecil</li><li>Bergantung pada unit wilayah (MAUP)</li></ul></div></div></div>`);

// 17
add("Kesimpulan", `<ol><li>Laju protes mengelompok secara spasial, dan OLS menyisakan pola itu di residual.</li><li>GWR lebih cocok dalam sampel: AICc turun <b>66,4</b>.</li><li>Di luar sampel, RMSE hanya turun <b>0,71%</b> sampai <b>3,24%</b>.</li><li>GWR lebih tepat untuk <b>memahami perbedaan antarwilayah</b> daripada memprediksi.</li></ol>
<p class="note">Lanjutan: Multiscale GWR, model hitungan lokal, data mahasiswa dan akses internet.</p>`, "solid");

// Cadangan
raw(`<div class="div"><h1>Slide cadangan</h1></div>`, "yellow");
add("Cadangan: turunan GWR", `<div class="stack"><div class="panel">${D(R`J_i=(\mathbf y-\mathbf X\boldsymbol\beta_i)^\top\mathbf W_i(\mathbf y-\mathbf X\boldsymbol\beta_i)`)}</div><div class="panel">${D(R`\nabla J_i=-2\mathbf X^\top\mathbf W_i(\mathbf y-\mathbf X\boldsymbol\beta_i)=\mathbf 0`)}</div><div class="panel y">${D(R`\hat{\boldsymbol\beta}_i=(\mathbf X^\top\mathbf W_i\mathbf X)^{-1}\mathbf X^\top\mathbf W_i\mathbf y`)}</div></div><p class="note">Syarat: desain berbobot berperingkat penuh. Bilangan kondisi lokal maksimum 7,11.</p>`);
add("Cadangan: Haversine dan Moran's I", `<div class="stack"><div class="panel">${D(R`h_{ij}=\sin^2\!\tfrac{\phi_j-\phi_i}{2}+\cos\phi_i\cos\phi_j\sin^2\!\tfrac{\lambda_j-\lambda_i}{2},\qquad d_{ij}=2R\arcsin\sqrt{h_{ij}}`)}</div><div class="panel y">${D(R`I=\frac{n}{A_0}\,\frac{\sum_i\sum_j a_{ij}z_iz_j}{\sum_i z_i^2},\qquad z_i=y_i-\bar y,\quad A_0=\sum_i\sum_j a_{ij}`)}</div></div><p class="note">Bobot KNN k = 8 dipakai untuk Moran's I dan LISA, bukan untuk GWR. Pada Queen, 52 wilayah tidak punya tetangga.</p>`);
add("Cadangan: asumsi OLS dan metrik validasi", `<table><thead><tr><th>Pemeriksaan</th><th>Hasil</th><th>Tindakan</th></tr></thead><tbody><tr><td>Breusch-Pagan</td><td>p &lt; 0,001, heteroskedastis</td><td>Galat baku robust HC3</td></tr><tr><td>Jarque-Bera</td><td>p &lt; 0,001, tidak normal</td><td>Dicatat</td></tr><tr><td>Bilangan kondisi</td><td>4,33</td><td>Kolinearitas rendah</td></tr></tbody></table>
<div class="panel">${D(R`\mathrm{RMSE}=\sqrt{\tfrac1n\sum_i(y_i-\hat y_i^{\,\mathrm{OOF}})^2},\qquad R^2_{\mathrm{OOF}}=1-\frac{\sum_i(y_i-\hat y_i^{\,\mathrm{OOF}})^2}{\sum_i(y_i-\bar y)^2}`)}</div>
<p class="note">MAE OLS / GWR: bujur 0,505 / 0,487; lintang 0,485 / 0,473; buffer 0,505 / 0,482.</p>`);
add("Cadangan: bagaimana jika lokasi dimasukkan ke OLS?", `<table class="big"><thead><tr><th>Model</th><th class="r">Parameter</th><th class="r">R²</th><th class="r">AICc</th><th class="r">Moran's I residual</th></tr></thead><tbody>
<tr><td>OLS</td><td class="r">8</td><td class="r">0,331</td><td class="r">947,3</td><td class="r">0,183</td></tr><tr><td>OLS + bujur dan lintang</td><td class="r">10</td><td class="r">0,397</td><td class="r">898,1</td><td class="r">0,146</td></tr><tr class="hl"><td>GWR</td><td class="r">29,06 (efektif)</td><td class="r">0,462</td><td class="r">880,9</td><td class="r">0,079</td></tr><tr><td>OLS + pulau</td><td class="r">14</td><td class="r">0,433</td><td class="r">875,2</td><td class="r">0,114</td></tr><tr><td>OLS + provinsi</td><td class="r">45</td><td class="r">0,562</td><td class="r">813,1</td><td class="r">−0,037</td></tr></tbody></table>
<p class="note">Pulau dan provinsi hanya membedakan <b>tingkat dasar</b>. GWR juga membedakan <b>pengaruh X</b>. Uji tambahan dalam sampel, belum divalidasi silang.</p>`);
const kw = JSON.parse(readFileSync(path.join(here, "img", "kawasan.json"), "utf-8"));
add("Cadangan: koefisien OLS dan GWR per kawasan", `
<table class="kw"><thead><tr><th>Koefisien</th><th class="r">OLS</th>${kw.kolom.map((k) => `<th class="r">${k}</th>`).join("")}</tr></thead><tbody>
${kw.baris.map((b) => `<tr><td>${b.nama}</td><td class="r ols">${b.ols}</td>${b.sel.map((s) => `<td class="r ${s.c}">${s.v}</td>`).join("")}</tr>`).join("")}</tbody></table>
<p class="kunci"><span class="naik">GWR lebih tinggi dari OLS</span><span class="turun">GWR lebih rendah dari OLS</span><span class="sama">Belum jelas berbeda</span></p>
<p class="cap">Sel: median koefisien GWR. Berwarna jika lebih dari separuh wilayah di kawasan itu berbeda dari OLS (nilai OLS di luar interval GWR, alpha terkoreksi). Deskriptif, X terstandar.</p>`);

const fs = [400, 600, 700, 800].map((w) => `@font-face{font-family:Montserrat;font-weight:${w};src:url("${url(path.join(mods, `node_modules/@fontsource/montserrat/files/montserrat-latin-${w}-normal.woff2`))}")}`).join("");
const css = `${fs}
@page{size:1280px 720px;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Montserrat;color:#102a38;font-size:25px;line-height:1.38;-webkit-print-color-adjust:exact}
section{width:1280px;height:720px;position:relative;overflow:hidden;background:#fff;padding:44px 60px 40px 84px;page-break-after:always;display:flex;flex-direction:column}
section:last-child{page-break-after:auto}
.bar{position:absolute;left:0;top:0;width:32px;height:100%;background:#29a9dc}.bar::before{content:"";position:absolute;left:0;top:0;width:32px;height:50%;background:#fedc1c}
.no{position:absolute;right:28px;bottom:16px;font-size:17px;font-weight:600;color:#3d5662}
h2{font-size:40px;line-height:1.15;font-weight:800;color:#0f6f99;margin-bottom:10px}
.body{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;gap:24px;margin-bottom:22px}
.body>.map,.body>.stats{flex:none}
.map img{display:block;width:1120px;height:422px;object-fit:contain;margin:0 auto}
figcaption{font-size:18px;color:#3d5662;text-align:center}
figure img{display:block;max-width:100%}
.stats{display:flex;gap:14px}.stats p{flex:1;background:#29a9dc;padding:10px 18px;font-size:20px;line-height:1.25;font-weight:600}.stats b{display:block;font-size:36px;font-weight:800;line-height:1.2}
.stats p.hot{background:#fedc1c;flex:1.5}.stats.col{flex-direction:column;margin-bottom:18px}.stats.col p:last-child{background:#fedc1c}
.two{display:grid;grid-template-columns:1fr 1fr;gap:36px;align-items:center}
.panel{background:#eaf6fb;padding:14px 22px;margin:0}.panel.y{background:#fedc1c}.panel>p{font-weight:600;font-size:22px}.two>div>.panel{margin-bottom:18px}
.katex{font-size:1.18em}.katex-display>.katex{font-size:1.45em}.katex-display{margin:8px 0}
ul,ol{padding-left:28px}li{margin:7px 0}li::marker{color:#0f6f99;font-weight:800}
.flow{display:grid;grid-template-columns:repeat(4,1fr);gap:34px}.flow div{background:#29a9dc;padding:18px 18px;font-size:21px;line-height:1.3;font-weight:600;position:relative}.flow div b{display:block;font-size:27px;font-weight:800;margin-bottom:4px}
.flow div:not(:last-child)::after{content:"";position:absolute;right:-27px;top:50%;margin-top:-14px;border:14px solid transparent;border-left:18px solid #fedc1c;border-right:0}
.steps{display:grid;grid-template-columns:1fr 1.05fr 1.1fr;gap:18px}.steps .katex-display>.katex{font-size:1.22em}.steps .panel{padding:20px 20px 24px}
table{border-collapse:collapse;width:100%;font-size:23px}thead tr{background:#0f6f99}th{color:#fff;text-align:left;padding:9px 14px;font-weight:700}td{padding:8px 14px;border-bottom:2px solid #d5e4eb}.r{text-align:right;font-variant-numeric:tabular-nums}tr.hl{background:#fedc1c}
table.big{font-size:23px}table.big td{padding:13px 14px}table.huge{font-size:36px}table.huge td{padding:15px 18px}table.tight{font-size:19px}table.tight td,table.tight th{padding:5px 10px}
.note{border:0;background:#eaf6fb;padding:12px 20px}.cap{font-size:18px;color:#3d5662;margin-top:8px}
.two>div>ul+.panel{margin-top:16px}table.ya{font-size:20px}table.ya th,table.ya td{padding:8px 9px}table.ya th{font-size:16px;line-height:1.15}.tebak,td.tebal{font-weight:800}table.kw{font-size:23px}table.kw th,table.kw td{padding:8px 12px}table.kw th{font-size:19px}td.ols{background:#eaf6fb;font-weight:800}.naik{background:#29a9dc}.turun{background:#fedc1c}td.naik,td.turun{font-weight:700}.kunci{display:flex;gap:14px;font-size:20px;font-weight:600}.kunci span{padding:5px 16px}.kunci .sama{border:2px solid #d5e4eb}.two.maps{gap:20px}.maps figcaption{text-align:left;margin-bottom:4px}
.stack{display:flex;flex-direction:column;gap:18px}.wide{text-align:center}
.title{justify-content:center}.title .bar{width:54px}.title .bar::before{width:54px}.cover{padding:0 40px 0 24px}.mk{font-weight:700;font-size:24px;color:#3d5662}
h1{font-size:56px;line-height:1.12;font-weight:800;color:#0f6f99;margin:14px 0 20px}.sub{display:inline-block;background:#fedc1c;padding:8px 16px;font-size:26px;font-weight:700}
.team{display:grid;grid-template-columns:repeat(2,max-content);gap:6px 46px;margin-top:44px;font-size:21px;font-weight:600}.inst{margin-top:22px;font-size:20px;color:#3d5662}.title .no{display:none}
.solid{background:#29a9dc}.solid h2{color:#102a38;font-size:46px}.solid .bar{background:#fedc1c}.solid ol{font-size:32px;font-weight:600}.solid li{margin:15px 0;padding-left:8px}.solid li::marker{color:#102a38}.solid .note{background:#fedc1c}.solid .no{color:#102a38}
.yellow{background:#fedc1c;justify-content:center}.yellow .bar,.yellow .bar::before{background:#29a9dc}.yellow h1{color:#102a38}`;
writeFileSync(out, `<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Pemodelan Spasial Sebaran Aksi Protes di Indonesia 2024-2025</title><link rel="stylesheet" href="${url(path.join(mods, "node_modules/katex/dist/katex.min.css"))}"><style>${css}</style></head><body>${slides.join("")}</body></html>`);
console.log(no, "slide");
