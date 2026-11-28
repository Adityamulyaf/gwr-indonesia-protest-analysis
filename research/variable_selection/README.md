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

- Jumlah perguruan tinggi/mahasiswa dan akses internet: relevan untuk protes 2025 yang digerakkan mahasiswa, tetapi tidak tersedia di BPS untuk level kab/kota. `p_muda` dipakai sebagai proksi kasar; dicatat sebagai keterbatasan.
- `ipm`: gabungan `rls` dan pengeluaran, jadi kolinear bila dipakai bersama; disimpan sebagai alternatif.
- `gini`: tidak tersedia secara nasional di level kab/kota.

Rincian definisi, satuan, dan sumber data ada di `variable_candidates.csv`.
Daftar pustaka lengkap ada di `../literature_review/literature_matrix.csv`.
