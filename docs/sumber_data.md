# Sumber Data

Ringkasan sumber semua data model utama: Y, 7 X, penduduk, dan batas wilayah. Unit analisisnya 514 kabupaten/kota, dan semua tabel digabung lewat **kode BPS 4 digit**, bukan nama.

## Ringkasan

| Data                     | Sumber                                  | Periode                        | Diambil                      | Dipakai untuk              |
| ------------------------ | --------------------------------------- | ------------------------------ | ---------------------------- | -------------------------- |
| Kejadian protes          | ACLED                                   | 20 Okt 2024 sampai 16 Nov 2025 | 16 Nov 2026                  | Y                          |
| Penduduk                 | Dukcapil, Kepmendagri 300.2.2-2138/2025 | Des 2024                       | 28 Nov 2026                  | Y dan kepadatan            |
| Batas wilayah            | BIG                                     | Edisi 7 Sep 2023               | 28 Nov 2026                  | Alokasi, luas, jarak, peta |
| Master kode wilayah      | SIG BPS                                 | Semester I 2025                | Lihat `docs/boundaries.md` | Kunci penggabungan         |
| 5 indikator X            | BPS WebAPI                              | 2024                           | 28 Nov 2026                  | X                          |
| Status ibu kota provinsi | Daftar kelompok                         | 2025                           |                              | X                          |

Tanggal pengambilan penduduk dan indikator BPS dibaca dari waktu berkas lokal.

## Y: laju protes

| Hal        | Keterangan                                                                          |
| ---------- | ----------------------------------------------------------------------------------- |
| Sumber     | [ACLED](https://acleddata.com), perlu akun                                           |
| Isi        | 4.978 kejadian: 4.415 *Protests* dan 563 *Riots*                                |
| Dipakai    | *Protests* dan *Violent demonstration* (246): 4.661                             |
| Teralokasi | 4.526 dengan kebijakan `enhanced`, presisi lokasi 1                               |
| Rumus      | `log_laju` = ln(1 + jumlah kejadian / penduduk × 100.000)                        |
| Skrip      | `src/protest_analysis/spatial/allocate.py`, `scripts/build_analysis_dataset.py` |
| Rincian    | [spatial_allocation.md](spatial_allocation.md)                                       |

## X: tujuh variabel

| Variabel            | Definisi                                              | Sumber                                               | Nomor tabel                    | Waktu                 |
| ------------------- | ----------------------------------------------------- | ---------------------------------------------------- | ------------------------------ | --------------------- |
| `p_miskin`        | Persentase penduduk miskin (P0)                       | BPS, Susenas                                         | 621                            | Mar 2024              |
| `tpt`             | Tingkat pengangguran terbuka, laki-laki dan perempuan | BPS, Sakernas                                        | 2824 (kategori 585, Jumlah)    | Agu 2024              |
| `rls`             | Rata-rata lama sekolah, penduduk 25+ tahun            | BPS, komponen IPM                                    | 415                            | 2024                  |
| `log_pengeluaran` | ln(pengeluaran per kapita disesuaikan)                | BPS, komponen IPM                                    | 416                            | 2024                  |
| `p_muda`          | Penduduk 15-24 tahun / total × 100                   | BPS, proyeksi SP2020                                 | 2790 (kategori 27, 28, dan 23) | 2024                  |
| `log_kepadatan`   | ln(penduduk / luas km²)                              | Dukcapil dan BIG                                     |                                | Des 2024 dan Sep 2023 |
| `ibukota_prov`    | 1 jika memuat ibu kota provinsi                       | `research/variable_selection/ibukota_provinsi.csv` |                                | 2025                  |

Semua lengkap untuk 514 wilayah, tanpa nilai kosong.

### Rentang nilai sebelum logaritma

| Data                   | Satuan                  | Minimum                    | Maksimum                 | Rata-rata antarwilayah |
| ---------------------- | ----------------------- | -------------------------- | ------------------------ | ---------------------- |
| Penduduk miskin        | %                       | 2,23 (Kab. Badung)         | 41,42 (Kab. Intan Jaya)  | 11,17                  |
| TPT                    | %                       | 0,00 (Kab. Puncak)         | 11,44 (Kota Ambon)       | 4,12                   |
| RLS                    | tahun                   | 1,92 (Kab. Nduga)          | 13,10 (Kota Banda Aceh)  | 8,74                   |
| Pengeluaran per kapita | ribu rupiah/orang/tahun | 4.597 (Kab. Nduga)         | 25.573 (Jakarta Selatan) | 11.435                 |
| Penduduk 15-24 tahun   | %                       | 12,31 (Kab. Tolikara)      | 21,60 (Kab. Nias Utara)  | 16,33                  |
| Kepadatan              | jiwa/km²               | 1,46 (Kab. Mamberamo Raya) | 22.228 (Jakarta Pusat)   | 1.145                  |

### Cara mengambil data BPS

Data diambil dari [webapi.bps.go.id](https://webapi.bps.go.id) oleh `scripts/prepare_bps_indicators.py`. Pola alamatnya:

```text
https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/{nomor tabel}/th/124/key/{kunci}/
```

- `domain/0000` = BPS pusat, `th/124` = tahun 2024.
- Kunci dibaca dari `.env` dan tidak disimpan di repo. Daftar gratis di webapi.bps.go.id/developer.
- Respons mentah disimpan di `data/raw/indicators/bps_webapi/var_{nomor}_th_2024.json`.
- IPM (tabel 413) ikut diunduh, tetapi tidak dipakai sebagai X karena memuat RLS dan pengeluaran.

### Catatan per variabel

- **`log_kepadatan`:** luas dihitung dari poligon BIG pada proyeksi EPSG:6933, bukan luas resmi.
- **`p_muda`:** memakai penduduk proyeksi BPS sebagai pembagi, sedangkan laju dan kepadatan memakai penduduk Dukcapil.
- **`tpt`:** Kab. Puncak bernilai 0,00. Nilai ini ada di respons BPS dan bukan hasil pengisian kami.
- **`ibukota_prov`:** 38 baris. DKI Jakarta diwakili Jakarta Pusat, Kalimantan Selatan Banjarbaru (UU 8/2022), dan Maluku Utara Tidore Kepulauan (Sofifi).

## Penduduk

| Hal        | Keterangan                                                                                           |
| ---------- | ---------------------------------------------------------------------------------------------------- |
| Rujukan    | Kepmendagri 300.2.2-2138 Tahun 2025, data Dukcapil Desember 2024                                     |
| Berkas     | `db/wilayah_penduduk.sql` dari [cahyadsn/wilayah](https://github.com/cahyadsn/wilayah), lisensi MIT |
| Isi        | 514 wilayah, total 284.973.643 jiwa                                                                  |
| Pencocokan | Kode PUM Kemendagri ke kode BPS lewat master SIG BPS                                                 |
| Skrip      | `scripts/prepare_population.py`                                                                    |

Berkas yang dipakai adalah salinan pihak ketiga, bukan unduhan langsung dari Kemendagri.

## Batas dan kode wilayah

| Hal     | Batas                                                                                                      | Master kode                                 |
| ------- | ---------------------------------------------------------------------------------------------------------- | ------------------------------------------- |
| Sumber  | [BIG](https://geoservices.big.go.id/rbi/rest/services/BATASWILAYAH/Administrasi_AR_KabKota_50K/MapServer/0) | [SIG BPS](https://sig.bps.go.id/kode-relasi) |
| Edisi   | 7 September 2023, `TASWIL5000020230907KABKOTA`                                                           | BPS semester I 2025, PUM 2025               |
| Isi     | 548 bentuk: 520 digabung menjadi 514 wilayah, 28 dipisahkan                                                | 514 kode, 38 provinsi                       |
| Skrip   | `download_spatial_sources.py`, `prepare_big_sep2023.py`, `quarantine_big_slivers.py`                 | `download_spatial_sources.py`             |
| Rincian | [boundaries.md](boundaries.md)                                                                              | [boundaries.md](boundaries.md)               |

## Letak berkas

| Berkas                                                  | Isi                                                      | Di Git |
| ------------------------------------------------------- | -------------------------------------------------------- | ------ |
| `data/raw/acled/`                                     | Ekstrak ACLED                                            | Tidak  |
| `data/raw/indicators/bps_webapi/`                     | Respons BPS                                              | Tidak  |
| `data/raw/indicators/kemendagri_2025/`                | Penduduk                                                 | Tidak  |
| `data/processed/bps_indicators_kabkota.{csv,json}`    | Indikator, nomor tabel, hash, data hilang                | Tidak  |
| `data/processed/population_kabkota.{csv,json}`        | Penduduk dan asalnya                                     | Tidak  |
| `data/processed/analysis_kabkota.{csv,gpkg}`          | Dataset akhir 514 wilayah                                | Tidak  |
| `research/variable_selection/variable_candidates.csv` | Definisi dan teori; 7 baris pertama adalah X model utama | Ya     |
| `research/variable_selection/ibukota_provinsi.csv`    | Daftar ibu kota provinsi                                 | Ya     |

Data ACLED tunduk pada syarat penggunaan ACLED dan tidak diunggah ke repo publik.
