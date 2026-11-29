# KAGAMI (Kurs-Associated Grocery Analysis of Markets in Indonesia)

Kagami (鏡) berarti cermin dalam bahasa Jepang. Kami mengukur sejauh mana harga pangan eceran di Indonesia mencerminkan
pergerakan rupiah, dan apakah pantulan itu lebih ditentukan oleh komoditasnya atau oleh lokasinya.

Repositori ini berisi kode, dataset turunan, artefak hasil, aplikasi web, dan dokumentasi KAGAMI untuk Lomba Data Mining
INDONERIS 2026 (tema *Realizing Impactful Innovation through Creative and Sustainable Technology*). Makalah dikumpulkan terpisah
sebagai PDF. Aplikasi daring: https://kagami.streamlit.app.

| Anggota                         | Peran                                                                                                                   |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| Danendra Shafi Athallah (ketua) | Tahap 0 (data dan penggerak), estimator nasional, event study, MDE, uji heterogenitas, Kendall, evaluasi Diebold–Mariano, robustness, pelacakan eksekusi |
| Ardell Aghna Mahendra           | Tabel referensi, deviasi provinsi, bootstrap dan plasebo, penyusutan EB, clustering, meta-regresi, model Task 4 (termasuk run Task 1 dan Task 4 di Kaggle) |
| M. Abizzar Gamadrian            | Naskah makalah dan praregistrasi, data manual, audit klaim, administrasi                                                |

Sejak 23 November 2026 Danendra mengambil alih pekerjaan yang tersisa di ketiga jalur, termasuk aplikasi dan paket juri. Pembagian
awal dan pengalihannya tercatat di [docs/PEMBAGIAN_TUGAS.md](docs/PEMBAGIAN_TUGAS.md).

Semua hasil KAGAMI bersifat asosiasional. Kami tidak meramal kurs, tidak mengamati rantai pasok, dan tidak mengklaim hubungan
sebab-akibat. Jika respons suatu komoditas tidak terdeteksi, kami melaporkannya sebagai batas atas kepekaan. KAGAMI adalah
prototipe riset untuk mendukung keputusan dan belum diuji bersama staf TPID.

## Daftar isi

1. [Ringkasan](#1-ringkasan)
2. [Hasil utama](#2-hasil-utama)
3. [Latar belakang dan kebaruan](#3-latar-belakang-dan-kebaruan)
4. [Pertanyaan penelitian dan hipotesis](#4-pertanyaan-penelitian-dan-hipotesis)
5. [Data](#5-data)
6. [Alur sistem](#6-alur-sistem)
7. [Metode](#7-metode)
8. [Model yang digunakan](#8-model-yang-digunakan)
9. [Matriks evaluasi](#9-matriks-evaluasi)
10. [Aplikasi untuk analis](#10-aplikasi-untuk-analis)
11. [Cara menjalankan (untuk juri)](#11-cara-menjalankan-untuk-juri)
12. [Struktur repositori](#12-struktur-repositori)
13. [Batasan dan cara menulis hasil](#13-batasan-dan-cara-menulis-hasil)
14. [Hak data dan lisensi](#14-hak-data-dan-lisensi)
15. [Dokumentasi lanjutan](#15-dokumentasi-lanjutan)

## 1. Ringkasan

Rerata mingguan kurs JISDOR naik dari Rp13.480 per dolar AS pada awal 2018 menjadi Rp18.255 pada pertengahan November 2026,
artinya rupiah melemah sekitar 35%. Bukti agregat menunjukkan penerusan kurs ke harga pangan Indonesia yang lemah. Angka nasional
yang mendekati nol bisa berarti memang tidak ada respons, tetapi bisa juga menyembunyikan komoditas atau provinsi yang peka.

Kami membangun panel mingguan harga eceran 10 komoditas pangan di 34 provinsi (157.760 sel, 2018–2026) dari data turunan PIHPS
Bank Indonesia, memasangkannya dengan dua penggerak, yaitu kurs IDR/USD (JISDOR) dan harga dunia padanan dalam rupiah, lalu
menjalankan empat analisis:

| Task | Pertanyaan                                                                                                        | Teknik utama                                                                                                                          |
| ---- | ----------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | Seberapa besar dan cepat harga nasional, wilayah, dan provinsi merespons kurs dan harga dunia dalam 0–12 minggu? | Local projections, event study, bootstrap blok bersama, plasebo geser-melingkar, penyusutan empirical Bayes                           |
| 2    | Apakah respons antarprovinsi berbeda nyata, dan apakah provinsi membentuk kelompok yang stabil?                   | Statistik Q, τ², I² terhadap plasebo dengan FDR; Ward dan silhouette terhadap plasebo; stabilitas bootstrap; uji struktur tertanam |
| 3    | Apakah respons berbeda saat rupiah melemah dan menguat, dan karakteristik apa yang berasosiasi dengan perbedaannya? | Uji Wald asimetri, Kendall τ-b dengan permutasi eksak, meta-regresi efek acak, panel efek tetap                                     |
| 4    | Apakah informasi kurs memperbaiki prediksi perubahan harga 4 dan 8 minggu ke depan?                               | Evaluasi rolling-origin as-of, ridge dan gradient boosting, uji Diebold–Mariano, ablation                                            |

Proyek ini mengikuti CRISP-DM: kebutuhan TPID dirumuskan menjadi lima pertanyaan penelitian, data dipahami lewat kelengkapan
seri, episode kurs, dan daya uji, lalu dimodelkan, dievaluasi terhadap plasebo dan struktur tertanam, dan disajikan sebagai
aplikasi web serta paket yang dapat dijalankan ulang.

Kami membekukan hipotesis, parameter, varian komoditas, dan aturan keputusan pada 20 November 2026 pukul 23.29 WIB, sebelum satu
pun koefisien respons dilihat (praregistrasi G6; hash konfigurasi di [docs/PREREGISTRATION.md](docs/PREREGISTRATION.md)). Setiap
perubahan sesudahnya kami catat sebagai deviasi praregistrasi di [docs/DECISIONS.md](docs/DECISIONS.md).

## 2. Hasil utama

Setiap hasil termasuk salah satu dari tiga tingkat bukti. Tingkat 1 adalah uji praregistrasi dengan interval resmi (yang lebih
lebar antara $\pm 1{,}96\cdot SE$ cluster minggu dan persentil bootstrap blok 13 minggu). Tingkat 2 adalah analisis kepekaan
inferensi yang ditambahkan sesudah praregistrasi, yaitu interval terkalibrasi plasebo. Tingkat 3 adalah eksplorasi yang tidak
menguji hipotesis. Angka di bawah berasal dari artefak di `results/`; uraian lengkapnya di [results/findings.md](results/findings.md).

### 2.1 Jawaban per pertanyaan

| Pertanyaan | Hasil | Tingkat |
| --- | --- | --- |
| RQ1 respons nasional | Respons terhadap kurs sebagian besar tidak terdeteksi; pada h = 8 semua interval resmi memuat nol. Asosiasi paling konsisten ada pada minyak goreng dan harga sawit dunia dalam rupiah: $\omega(4)$ = 0,16 (0,02..0,28), $\omega(12)$ = 0,31 (0,02..0,47). Untuk beras, PT(8) di atas 0,11 dapat dikesampingkan, untuk daging sapi di atas 0,13 | 1 |
| RQ2 perbedaan antarprovinsi | Heterogenitas di atas plasebo hanya pada telur ayam (q 0,040) dan daging ayam (q 0,050, tepat di ambang). Provinsi tidak membentuk kelompok: silhouette Ward maksimum 0,184 di bawah persentil 95 plasebo 0,196, jadi k = 1. Struktur 2–3 kelompok seimbang dengan selisih respons 0,2 per fitur ditemukan kembali pada 99,5% dan 96,5% replikasi | 1 |
| RQ2 komoditas atau lokasi | Dekomposisi varians berbobot presisi atas 10 komoditas: komponen komoditas mencakup 93% dan 96% variasi di atas plasebo pada h = 4 dan 8; komponen provinsi umum 0% dan 1% (tidak terdeteksi); interaksi komoditas × provinsi 7% dan 2%. Lokasi berperan sebagai perbedaan khusus per komoditas, bukan tipe provinsi yang peka untuk semua komoditas | 3 |
| RQ3 asimetri | Tidak terdeteksi. Uji konfirmatori untuk beras, −0,14 (−0,58..0,47), p Wald 0,49, dan daging sapi, −0,26 (−0,88..0,21), p 0,089, tidak menolak hipotesis nol | 1 |
| RQ4 karakteristik | Di antara 10 komoditas, rasio impor langsung tidak berasosiasi monoton dengan PT(8): $\tau_b$ −0,045, p eksak 0,93. Keterpencilan provinsi pada h = 4: 0,007 (−0,022..0,033), p satu sisi 0,80, jadi H3 tidak didukung | 1 |
| RQ5 nilai prediktif | Pada 76 dan 75 origin 2021–2026, fitur kurs dan harga dunia tidak menurunkan MAE. Rasio M2/M1 1,009 dan 1,013 dengan DM −2,70 dan −2,29: M2 sedikit kurang akurat (p dua sisi 0,009 dan 0,025; p satu sisi untuk keunggulan M2 0,996 dan 0,987). H5 tidak didukung | 1 |

Respons harga daging ayam terhadap kurs bertanda negatif, $\beta_e(8)$ = −1,67 (−2,61..0,05), berlawanan dengan jalur biaya
pakan. Tanda ini terkumpul pada dua episode (Juli–Oktober 2018 dan Maret–Mei 2020) dan melemah tanpa periode COVID, sehingga
kami tidak menafsirkannya sebagai penerusan biaya.

### 2.2 Batas atas dalam Rupiah

Hasil nol tetap berguna bila diterjemahkan ke Rupiah. Tabel berikut adalah skenario bersyarat dari pola historis, bukan ramalan:
perubahan harga eceran nasional 8 minggu sesudah rupiah melemah 5%, dihitung sebagai $\exp(PT(8)\ln 1{,}05) - 1$ terhadap median
harga antarprovinsi 8 minggu sampai 16 November 2026, dengan interval resmi.

| Komoditas | Harga acuan (Rp) | Perubahan harga | Dalam Rupiah | Batas atas berguna? |
| --- | --- | --- | --- | --- |
| Beras (kg) | 16.392 | +0,02% (−1,04..+0,55%) | +3 (−170..+89) | ya |
| Daging sapi (kg) | 150.525 | +0,06% (−0,58..+0,62%) | +91 (−872..+938) | ya |
| Daging ayam (kg) | 38.260 | −5,99% (−8,31..+0,25%) | −2.294 (−3.178..+95) | ya |
| Minyak goreng (liter) | 23.140 | −0,85% (−2,41..+1,42%) | −196 (−557..+328) | ya |
| Telur ayam (kg) | 29.462 | −1,95% (−4,69..+1,82%) | −575 (−1.383..+537) | ya |
| Gula pasir (kg) | 19.372 | +2,47% (−1,19..+4,65%) | +479 (−231..+900) | sedang |
| Bawang putih (kg) | 36.784 | −2,47% (−8,29..+7,83%) | −910 (−3.051..+2.881) | tidak |
| Bawang merah (kg) | 37.942 | −2,97% (−8,97..+11,95%) | −1.125 (−3.404..+4.532) | tidak |
| Cabai merah (kg) | 79.642 | +5,19% (−10,22..+18,91%) | +4.133 (−8.143..+15.061) | tidak |
| Cabai rawit (kg) | 89.660 | +2,84% (−18,44..+16,09%) | +2.545 (−16.532..+14.424) | tidak |

Contoh pemakaian pada pelemahan rupiah 2026: antara 11 Mei dan 13 Juli 2026 (minggu sebelum episode Mei–Juli sampai 8 minggu
sesudah awalnya) rupiah melemah 3,3%. Harga beras naik 1,6% atau Rp247 per kg, sedangkan perubahan yang konsisten dengan asosiasi
kurs historis berada pada rentang −Rp110 sampai +Rp58 per kg. Paling sedikit Rp189 per kg karena itu perlu ditelusuri ke faktor
lain seperti pasokan, musim, atau kebijakan. Kenaikan daging sapi, bawang putih, dan minyak goreng juga melampaui rentangnya,
sedangkan semua perubahan masih sebesar fluktuasi biasa di luar episode (skrip `docs/paper/scripts/make_figure_kasus_2026.py`,
Gambar 30 makalah). Angka ini batas statistik, bukan ambang intervensi kebijakan. Untuk minyak goreng, kenaikan harga
sawit dunia dalam rupiah sebesar 10% berasosiasi dengan kenaikan harga kemasan 1,5% (0,2..2,7%) pada h = 4, sehingga harga sawit
dunia dalam rupiah lebih layak dipantau daripada kurs.

### 2.3 Kualitas inferensi dan ketahanan

- Galat baku cluster per minggu terlalu sempit: di bawah plasebo, $|t| > 1{,}96$ muncul pada 8,8% replikasi, bukan 5%. Interval
  terkalibrasi plasebo menurunkan positif palsu per sel menjadi 4,4% (tingkat 2). Dari 48 sel nasional, 3 tidak memuat nol menurut
  kedua metode, 4 hanya menurut kalibrasi, dan tidak ada yang hanya menurut interval resmi.
- Bootstrap blok 13 minggu menarik replikasi ke arah nol karena lebih pendek dari jendela estimator. Dengan blok 26 dan 52 minggu,
  median rasio replikasi terhadap estimasi naik dari 0,43 menjadi 0,61 dan 0,65. Klaim yang tahan di blok panjang: minyak goreng
  $\omega$ pada h = 4, 8, 12 dan daging ayam $\beta_e(8)$.
- Estimasi utama berada di dalam interval cek pada 366 dari 382 sel Tier 1 dan 191 dari 193 sel Tier 2. Keputusan k = 1 bertahan
  pada 15 kombinasi normalisasi × linkage × jarak (tidak ada yang lolos setelah koreksi Holm).
- Studi peristiwa: 19 dari 360 sel nasional yang teramati (5,3%) punya p plasebo di bawah 0,05, setara dengan kebetulan.

### 2.4 Eksplorasi Task 4 (tingkat 3)

Di luar praregistrasi kami mencoba model deep learning, foundation model, dan klasifikasi arah harga. Periode uji 2024 ke atas
sudah dipakai berulang, jadi angka ini bukan validasi independen.

- TimesFM 3.0 tanpa pelatihan pada data kami menurunkan MAE terhadap M1 menjadi 0,935 (h = 4) dan 0,895 (h = 8). Data pralatihnya
  tidak diketahui dan mungkin memuat harga pangan Indonesia, sehingga angka ini kami perlakukan sebagai batas atas. PatchTST dan
  TSMixer tidak berbeda nyata dari M1. Fitur kurs tidak menambah akurasi pada keluarga model mana pun.
- Klasifier arah gradient boosting berfitur dinamika harga tanpa kurs (C1-tuned) mencapai F1 makro 0,677 dan 0,680 pada periode
  uji, dibanding TimesFM 0,618 dan 0,621. Kesalahan terkumpul pada perubahan kecil (di bawah dua kelipatan Rp50) dan komoditas yang
  harganya diatur.
- Daftar pantau dua komoditas per provinsi per minggu memuat kenaikan harga material dengan presisi 0,18 (0,13..0,23) pada h = 4 dan
  0,16 (0,11..0,21) pada h = 8, sekitar dua kali laju-dasar 0,09. Ini belum layak untuk intervensi otomatis.
- Kami mengaudit 28 sumber tambahan (harga grosir dan produsen PIHPS, 110 kota PIHPS, cuaca NASA POWER, prakiraan CFSv2, berita
  GDELT, stok jagung pakan, data pasokan Kemendag dan Bapanas). Tidak ada yang memperbaiki model di origin pengembangan atau dapat
  diakses dengan riwayat yang cukup. Setiap varian, termasuk yang gagal, tercatat di
  [docs/eksperimen_registry.csv](docs/eksperimen_registry.csv).

### 2.5 Validasi prospektif

Prediksi maju untuk origin 28 September–16 November 2026 kami bekukan dan commit ke git sebelum targetnya teramati. Putaran
interim pertama (29 November 2026, satu origin per horizon) tidak menemukan kegagalan besar. Putaran berikutnya dijadwalkan
20 Desember 2026 dan 17 Januari 2027. Hasil interim tidak masuk `results/`, aplikasi, maupun makalah; rinciannya di
[docs/audit/20261127_prospective_validation/FORWARD_VALIDATION_RESULTS.md](docs/audit/20261127_prospective_validation/FORWARD_VALIDATION_RESULTS.md).

## 3. Latar belakang dan kebaruan

### 3.1 Jalur transmisi

Kami memilih komoditas berdasarkan cara kurs bisa mencapai harga eceran:

| Jalur              | Komoditas                                    | Mekanisme                                 |
| ------------------ | -------------------------------------------- | ----------------------------------------- |
| Impor langsung     | Bawang putih, gula pasir, daging sapi, beras | Biaya impor naik saat rupiah melemah (rasio impor bawang putih 0,93, gula 0,37, daging sapi 0,29) |
| Input impor        | Daging ayam, telur ayam                      | Jagung dan bungkil kedelai untuk pakan    |
| Paritas ekspor     | Minyak goreng                                | Harga sawit dunia dalam rupiah            |
| Domestik (kontrol) | Bawang merah, cabai merah, cabai rawit       | Diproduksi dan dikonsumsi di dalam negeri |

Jalur input impor dan paritas ekspor bergerak lewat harga dunia. Karena itu kami menambahkan penggerak kedua, $w$, yaitu harga
dunia padanan yang dikonversi ke rupiah.

### 3.2 Nilai bagi pengguna

Kami merancang KAGAMI untuk Tim Pengendalian Inflasi Daerah (TPID) dan analis harga di pemerintah daerah atau kantor perwakilan
Bank Indonesia. Proyek ini mendukung ketahanan harga pangan, khususnya target SDG 2.c tentang berfungsinya pasar pangan dan akses
tepat waktu pada informasi pasar.

| Pertanyaan analis                                                                               | Jawaban dari KAGAMI                                                                                         |
| ----------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Komoditas mana yang historisnya paling peka terhadap rupiah?                                    | Kurva respons 0–12 minggu per komoditas dengan interval 95%                                                |
| Apakah wilayah saya berbeda dari rata-rata nasional?                                            | Profil 7 wilayah dan deviasi provinsi yang ditarik ke arah angka nasional, beserta uji apakah perbedaannya melebihi derau |
| Kapan responsnya muncul?                                                                        | Horizon setengah-respons $t_{1/2}$ dan profil per minggu                                                  |
| Jika rupiah melemah 1%, 3%, atau 5%, berapa pergerakan harga yang sejalan dengan pola historis? | Penjelajah skenario bersyarat $\exp(PT(h)\ln(1 + x/100)) - 1$ dalam persen dan Rupiah, berlabel "bukan ramalan" |
| Apakah memantau kurs membantu memperkirakan harga?                                              | Galat prediksi dengan dan tanpa fitur kurs dalam evaluasi pseudo-real-time                                  |

Kami membedakan tiga tingkat manfaat. Manfaat potensial, yaitu kerangka yang masuk akal bagi TPID, sudah ditunjukkan. Manfaat
operasional didukung bukti awal: aplikasi berjalan daring dan fungsinya diuji otomatis. Manfaat terverifikasi belum ada karena
kebutuhan pengguna (ambang kenaikan yang penting, kapasitas pemantauan, toleransi alarm palsu) belum divalidasi bersama TPID.
Panduan wawancaranya ada di [docs/PANDUAN_WAWANCARA_TPID.md](docs/PANDUAN_WAWANCARA_TPID.md).

### 3.3 Posisi dan kebaruan

Studi penerusan kurs di Indonesia umumnya bekerja pada indeks harga nasional. Unuvar (2026) menemukan estimasi Indonesia terendah
di antara 17 negara berkembang (−0,012, galat baku 0,150). Studi data mining harga pangan Indonesia mengelompokkan atau meramal
deret harga tanpa kurs, dan menilai klaster dengan indeks internal tanpa pembanding null. Penelusuran terstruktur di OpenAlex pada
29 November 2026 (10 kueri, 1.822 judul unik, 43 ditelaah) tidak menemukan studi yang mengestimasi respons harga eceran per
komoditas dan per provinsi terhadap kurs. Sejauh penelusuran kami, studi terdekat adalah Unuvar (2026) di tingkat negara dan
Persada dkk. (2026) untuk heterogenitas harga beras antarprovinsi terhadap kebijakan.

KAGAMI menawarkan tiga kebaruan. Pertama, dataset turunan yang memadukan harga eceran mingguan 10 komoditas × 34 provinsi dengan
kurs, harga dunia dalam rupiah, rasio impor, dan regulasi HET/HAP bertanggal, dengan status pengamatan per sel dan tanggal
ketersediaan per penggerak. Kedua, profil respons per seri menjadi objek data mining, dan setiap pola (heterogenitas, klaster,
nilai prediktif) diuji terhadap null eksplisit dengan hipotesis yang dipraregistrasi. Ketiga, hasil, termasuk hasil nol,
diterjemahkan menjadi batas atas dalam Rupiah per kilogram atau liter dan disajikan lewat aplikasi web. Kebaruannya ada pada
perumusan masalah dan integrasi, bukan algoritma baru.

## 4. Pertanyaan penelitian dan hipotesis

| Kode | Pertanyaan                                                                                                                                     | Task  |
| ---- | ---------------------------------------------------------------------------------------------------------------------------------------------- | ----- |
| RQ1  | Seberapa besar dan cepat harga eceran 10 komoditas bergerak bersama IDR/USD dan harga dunia rupiah, dan apakah berbeda menurut jalur eksposur? | 1, 3a |
| RQ2  | Berapa porsi variasi respons yang berasal dari komoditas dibanding provinsi, dan apakah provinsi membentuk kelompok stabil?                    | 1, 2  |
| RQ3  | Apakah respons terhadap depresiasi berbeda dari respons terhadap apresiasi, dan berapa selisih terkecil yang dapat kami deteksi?               | 1, 3  |
| RQ4  | Karakteristik terukur apa yang berasosiasi dengan perbedaan respons?                                                                           | 3     |
| RQ5  | Apakah fitur kurs dan harga dunia memperbaiki prediksi perubahan harga 4 dan 8 minggu out-of-sample?                                           | 4     |

Rincian hipotesis yang kami bekukan di G6 ada di [docs/PREREGISTRATION.md](docs/PREREGISTRATION.md). Kolom terakhir adalah
keputusannya.

| Kode   | Hipotesis                                                                                                            | Uji                                                                       | Jenis                                                                           | Keputusan |
| ------ | -------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------- | --------- |
| H0-Het | Pada minimal satu komoditas, variasi respons antarprovinsi pada h = 8 lebih besar dari derau ($\tau^2 > 0$)        | Q terhadap distribusi plasebo; FDR Benjamini–Hochberg antar 10 komoditas | Konfirmatori                                                                    | Ditolak untuk telur ayam dan daging ayam |
| H2     | Respons terhadap depresiasi berbeda dari respons terhadap apresiasi                                                  | Wald $\beta^+(8)=\beta^-(8)$, SE cluster minggu                         | Konfirmatori untuk beras dan daging sapi (MDE ≤ 0,5); deskriptif untuk lainnya | Tidak ditolak |
| H3     | Provinsi yang lebih terpencil merespons lebih kecil pada h = 4                                                       | Meta-regresi efek acak, satu arah                                         | Konfirmatori (waktu)                                                            | Tidak didukung |
| H5     | Untuk jalur impor langsung dan input impor, fitur kurs menurunkan MAE h = 8 pada origin dengan pergerakan kurs besar | Rasio MAE dan Diebold–Mariano HAC, koreksi Holm                          | Konfirmatori untuk grup fokus                                                   | Tidak didukung (rasio 1,11 dan 1,12, p Holm 1,0; 8 origin) |
| E1     | Komoditas impor langsung punya PT(8) lebih besar daripada komoditas domestik                                         | Kendall τ-b, permutasi eksak (10! permutasi)                             | Deskriptif                                                                      | Tidak terdeteksi |
| E2     | Respons di sekitar perubahan HET/HAP berbeda                                                                         | LP nasional per rezim HET/HAP, forest plot                                | Eksploratif                                                                     | Tidak ada perbedaan yang tahan koreksi (q minimum 0,145) |
| E3     | Komoditas yang harganya lebih sering berubah merespons lebih cepat                                                   | Kovariat meta-regresi                                                     | Eksploratif                                                                     | Tidak terdeteksi |

Pada gerbang G-power, MDE PT(8) minyak goreng (0,465) berada di bawah ambang 0,5, sehingga local projections tetap menjadi
analisis utama. MDE asimetri memenuhi syarat konfirmatori hanya untuk beras (0,44) dan daging sapi (0,32).

## 5. Data

### 5.1 Sumber utama

| Sumber                  | Isi                                                  | Cakupan            | Peran                                | Mentah dikirim |
| ----------------------- | ---------------------------------------------------- | ------------------ | ------------------------------------ | -------------- |
| PIHPS (Bank Indonesia)  | Harga eceran harian pasar tradisional, 34 provinsi   | 2017-03 .. 2026-11 | Outcome                              | tidak |
| JISDOR (Bank Indonesia) | Kurs IDR/USD harian                                  | 2013-05 .. 2026-11 | Penggerak 1                          | tidak |
| World Bank Pink Sheet   | Harga komoditas dunia bulanan (USD), rilis 3 November 2026 | 1960 .. 2026-10    | Penggerak 2                          | ya (CC BY 4.0) |
| FRED                    | Brent (kontrol), indeks dolar luas (robustness)      | 2013 .. 2026-11    | Kontrol                              | ya |
| FAOSTAT SUA             | Produksi, impor, ekspor                              | 2010 .. 2023       | Rasio impor                          | ya (CC BY 4.0) |
| BPS, UN Comtrade        | Impor HS8 bulanan                                    | 2017 .. 2026-09    | Rasio impor bawang putih, cek silang | tidak |
| Bapanas                 | Panel harga bulanan, riwayat HET/HAP                 | 2022 .. 2026       | Cek bias, robustness, regulasi       | tidak |
| BPS, Kementan           | Produksi padi, konsumsi beras, penduduk, produksi hortikultura | 2020 .. 2025 | Karakteristik provinsi          | tidak |
| Tabel buatan tim        | Regulasi HET/HAP, jarak ke hub, konkordansi HS, kota sampel PIHPS | statis | Referensi                          | ya |

Sumber opsional untuk eksplorasi Task 4 (harga grosir, produsen, dan 110 kota PIHPS; cuaca NASA POWER; stok jagung SIJAGUNG;
Comtrade 2023 untuk QA konkordansi) terdaftar di [configs/sources.yaml](configs/sources.yaml) tetapi tidak dipakai analisis
praregistrasi. Format, keanehan, dan asal setiap file ada di [docs/DATASETS.md](docs/DATASETS.md).

### 5.2 Komoditas dan varian representatif

| Komoditas     | Varian PIHPS      | Peran              | Jalur          | Padanan harga dunia          |
| ------------- | ----------------- | ------------------ | -------------- | ---------------------------- |
| Beras         | Kualitas Medium I | lainnya            | impor langsung | Rice, Thai 5%                |
| Bawang putih  | Ukuran Sedang     | fokus              | impor langsung | –                           |
| Gula pasir    | Lokal             | fokus              | impor langsung | Sugar, world                 |
| Minyak goreng | Kemasan Bermerk 1 | fokus              | paritas ekspor | Palm oil                     |
| Daging ayam   | Ras Segar         | fokus (grup pakan) | input impor    | 0,6 Maize + 0,4 Soybean meal |
| Telur ayam    | Ras Segar         | fokus (grup pakan) | input impor    | 0,6 Maize + 0,4 Soybean meal |
| Daging sapi   | Kualitas 1        | fokus              | impor langsung | Beef                         |
| Bawang merah  | Ukuran Sedang     | kontrol            | domestik       | –                           |
| Cabai merah   | Keriting          | kontrol            | domestik       | –                           |
| Cabai rawit   | Merah             | kontrol            | domestik       | –                           |

### 5.3 Dataset turunan yang kami bangun

Panel provinsi mingguan berisi 34 provinsi × 10 komoditas × 464 minggu ISO (2018-01-01 sampai 2026-11-16), atau 157.760 sel
dengan 8 kolom. Dari 340 seri, 337 lolos kriteria kelayakan; tiga seri cabai rawit (Aceh, Sumatra Barat, Kepulauan Riau) gagal.
Tabel penggerak mingguan berisi 516 minggu × 15 kolom. Kami juga membentuk panel 7 wilayah (Sumatra, Jawa, Bali–Nusa Tenggara,
Kalimantan, Sulawesi, Maluku, Papua) dalam bentuk indeks log relatif terhadap minggu pertama, dan mengidentifikasi 13 episode
depresiasi (61 minggu) antara 2018 dan 2026, dengan episode terbesar pada Maret–Mei 2020.

Dibanding mengunduh PIHPS dan JISDOR sendiri, dataset ini menambahkan seri mingguan dengan varian yang konsisten (termasuk perbaikan
pengelompokan varian yang ditaruh PIHPS di akhir berkas), status pengamatan per sel, harga dunia dalam rupiah dengan tanggal
ketersediaan, episode depresiasi, riwayat HET/HAP bertanggal dengan status verifikasi, serta kontrak kolom dan checksum sha256.
Separuh sel (49,2%) berupa rangkaian harga identik, terutama pada komoditas yang diatur (beras 92%, daging sapi 90%, minyak goreng
87%, gula 85%). Isi, praproses, hak, dan keterbatasan dataset ini dirangkum dalam format *datasheet* di
[docs/DATASHEET.md](docs/DATASHEET.md).

## 6. Alur sistem

```mermaid
flowchart LR
    subgraph S0["Tahap 0: data"]
        R[("Data mentah<br/>PIHPS, JISDOR, Pink Sheet,<br/>FAOSTAT, BPS, Bapanas")] --> W["Panel mingguan<br/>+ kelayakan"]
        R --> D["Penggerak Δe, Δw<br/>+ episode"]
        R --> T["Tabel referensi<br/>eksposur, regulasi,<br/>fitur provinsi"]
        W --> M["MDE<br/>(sebelum melihat β)"]
        D --> M
    end
    subgraph T1["Task 1: profil respons"]
        LP["Local projections<br/>nasional & wilayah"] --> DEV["Deviasi provinsi δ"]
        DEV --> BOOT["Bootstrap blok<br/>+ plasebo"]
        BOOT --> EB["Penyusutan EB<br/>+ fitur respons"]
        ES["Event study<br/>vs 499 plasebo"]
    end
    subgraph T2["Task 2: pola regional"]
        HET["Q, τ², I² vs plasebo"] --> CL["Ward + silhouette<br/>vs plasebo"] --> STB["Stabilitas<br/>& struktur tertanam"]
    end
    subgraph T3["Task 3: asimetri & asosiasi"]
        ASY["Wald β⁺ = β⁻"]
        KEN["Kendall τ-b eksak"]
        MR["Meta-regresi<br/>efek acak"]
    end
    subgraph T4["Task 4: prediksi"]
        F["Fitur as-of"] --> MOD["M0–M3<br/>rolling-origin"] --> DM["MAE, Diebold–Mariano,<br/>ablation"]
    end
    W --> LP
    D --> LP
    W --> ES
    EB --> HET
    EB --> KEN
    LP --> ASY
    T --> KEN
    BOOT --> MR
    T --> MR
    W --> F
    D --> F
    LP --> ROB["Robustness<br/>Tier 1, Tier 2, validasi"]
    DM --> ROB
    EB --> APP["Aplikasi Streamlit<br/>9 halaman hasil + 2 lampiran"]
    STB --> APP
    MR --> APP
    DM --> APP
    ROB --> APP
```

Setiap kotak menulis artefak dengan kontrak kolom tetap; ada 42 artefak, dan kontraknya di
[src/utils/artifacts.py](src/utils/artifacts.py) dengan salinan tabel di [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Setiap tahap
punya satu modul `kagami.pipelines.<tahap>`, satu perintah CLI, dan satu notebook. Setiap eksekusi tercatat di `logs/` bersama
sidik jari sha256 masukan dan keluarannya ([docs/TRACKING.md](docs/TRACKING.md)). Aplikasi hanya membaca artefak dan tidak
menjalankan estimasi apa pun.

Kode tersusun berlapis: `utils`, `stats` (mesin statistik numpy/scipy yang kami tulis sendiri), `data`, `features`, `models`,
`evaluation`, lalu `pipelines`; `tracking` mencatat eksekusi, dan app serta notebook memakai `viz`. Semua angka analisis, seperti
ambang, horizon, jumlah replikasi, dan tanggal, tersimpan di [configs/params.yaml](configs/params.yaml).

## 7. Metode

Notasi: komoditas $i$, provinsi $r$, minggu ISO $t$, horizon $h = 0,\dots,12$. Semua harga memakai log natural. Rumus lengkap
dan detail implementasi ada di [docs/METHODS.md](docs/METHODS.md).

### 7.1 Tahap 0: panel, penggerak, dan daya deteksi

#### Agregasi mingguan

Harga mingguan adalah rerata harga pada hari yang teramati:

$$
p_{i,r,t} = \log\Big(\tfrac{1}{|D_t|}\textstyle\sum_{d \in D_t} P_{i,r,d}\Big)
$$

dengan $D_t$ himpunan hari teramati dalam minggu $t$. Kami memberi setiap sel status `observed`, `carry_forward` (rangkaian harga
identik), `short`, atau `missing` sebagai penanda, dan tidak menghapus maupun menginterpolasi nilai apa pun.

#### Kelayakan seri

Kami menganggap sebuah seri layak bila porsi minggu `missing` paling banyak 0,20, tidak ada celah lebih dari 8 minggu
berturut-turut, dan setiap tahun kalender terisi minimal 70%.

#### Penggerak kurs

$e_t$ adalah rerata log JISDOR harian dalam minggu $t$, dan $\Delta e_t = e_t - e_{t-1}$. Untuk uji asimetri kami memisahkan
$\Delta e_t^+ = \max(\Delta e_t, 0)$ dan $\Delta e_t^- = \min(\Delta e_t, 0)$.

#### Harga dunia dalam rupiah

Kami membentuk harga dunia komoditas $i$ sebagai komposit seri Pink Sheet $k$ dengan bobot $\omega_k$. Contohnya, harga pakan
memakai 0,6 jagung dan 0,4 bungkil kedelai.

$$
w_{i,t} = \sum_k \omega_k \log P^{\text{USD}}_{k,m(t)} + \bar e_{m(t)}
$$

$m(t)$ adalah bulan dari minggu $t$, dan $\bar e_m$ adalah rerata log JISDOR pada bulan itu. Harga dunia hanya terbit bulanan,
sehingga $\Delta w$ berubah sebulan sekali sementara $\Delta e$ berubah setiap minggu. Perbedaan frekuensi ini mencegah
keduanya kolinear sempurna.

#### Episode depresiasi

Minggu $t$ memicu episode bila $\sum_{s=t-7}^{t} \Delta e_s \ge 0{,}03$. Kami menggabungkan pemicu yang berjarak paling jauh
8 minggu menjadi satu episode.

#### Daya deteksi (MDE)

Kami menghitung MDE sebelum melihat estimasi β. Dengan tingkat signifikansi 5% dan daya 80%:

$$
\text{MDE}_\beta(h) = (z_{0{,}975} + z_{0{,}80})\thinspace \text{SE}_\beta(h) \approx 2{,}80\thinspace \text{SE}_\beta(h), \qquad
\text{MDE}_{PT}(h) = \frac{\text{MDE}_\beta(h)}{\gamma(h)}
$$

$\text{SE}_\beta$ berasal dari bentuk skor di bawah $H_0$, memakai residual LP tanpa kurs dan cluster per minggu. Pada gerbang
G-power, kami memakai angka ini untuk memutuskan apakah LP tetap menjadi analisis utama dan apakah H2 kami uji secara konfirmatori.

### 7.2 Task 1: profil respons

#### Local projections

Kami memakai local projections (Jordà, 2005) dengan lag augmentation untuk setiap komoditas dan horizon:

$$
y^{(h)}_{i,r,t} = \alpha_{i,r,h} + \beta_{i,h}\thinspace \Delta e_t + \omega_{i,h}\thinspace \Delta w_{i,t}
+ \sum_{l=1}^{L}\big(\phi_{l}\thinspace \Delta p_{i,r,t-l} + \psi_{l}\thinspace \Delta e_{t-l} + \chi_{l}\thinspace \Delta w_{i,t-l}\big)
+ \sum_{l=0}^{4}\pi_{l}\thinspace \Delta b_{t-l} + S_{i,h}(t) + u_{i,r,t+h}
$$

$y^{(h)}_{i,r,t} = p_{i,r,t+h} - p_{i,r,t-1}$ adalah perubahan harga kumulatif, dengan $L = 4$ lag (2 dan 8 untuk robustness).
$\alpha_{i,r,h}$ menangkap efek tetap tiap seri lewat within-transform. $\Delta b$ adalah perubahan log harga Brent, dan $S(t)$
berisi dummy bulan serta dummy minggu relatif Idulfitri dari −6 sampai +4. Cara membaca $\beta_{i,h}$: kenaikan 1% IDR/USD
berasosiasi dengan perubahan harga sebesar $\beta_{i,h}$% setelah $h$ minggu. Dibanding VAR atau ARDL, local projections memberi
respons per horizon tanpa membebankan struktur dinamika dan tanpa asumsi kointegrasi, serta mudah diperluas ke ratusan seri.

#### Galat baku cluster per minggu (CR1)

Kurs hanya bervariasi antarminggu, jadi kami melakukan inferensi per minggu:

$$
\hat V = c\thinspace (X^\top X)^{-1}\Big(\sum_{g=1}^{G} X_g^\top \hat u_g \hat u_g^\top X_g\Big)(X^\top X)^{-1},\qquad
c = \frac{G}{G-1}\cdot\frac{n-1}{n-k}
$$

dengan $g$ menunjuk minggu. Kami melaporkan jumlah observasi efektif sebagai jumlah minggu.

#### Rasio pass-through

$\gamma(h)$ adalah respons kumulatif kurs terhadap guncangannya sendiri ($e_{t+h} - e_{t-1}$ pada $\Delta e_t$); nilainya 1,44,
1,32, dan 1,03 pada h = 4, 8, 12. Rasio pass-through mengukur perubahan harga per 1% depresiasi yang masih bertahan sampai
minggu $h$:

$$
PT_i(h) = \frac{\beta_{i,h}}{\gamma(h)}
$$

Interval PT kami ambil dari persentil bootstrap.

#### Asimetri (H2)

Kami mengganti $\beta\thinspace \Delta e_t$ dengan $\beta^+\Delta e_t^+ + \beta^-\Delta e_t^-$, lalu menguji $\beta^+(8) = \beta^-(8)$
dengan statistik Wald (SE cluster minggu), disertai persentil bootstrap dan p plasebo sebagai pembanding.

#### Event study

Untuk setiap episode yang mulai di minggu $s$, kami menghitung perubahan harga $p_{s+h} - p_{s-1}$ untuk $h = 0..12$ dan
membandingkannya dengan 499 jendela plasebo yang awalnya kami ambil dari minggu di luar episode. Jika $N_{\ge}$ adalah banyaknya
jendela plasebo yang nilai mutlaknya paling sedikit sama dengan nilai mutlak perubahan aktual, p-value-nya adalah

$$
p\text{-value} = \frac{1 + N_{\ge}}{1 + 499}
$$

#### Deviasi provinsi

Kami menghapus guncangan nasional dengan mengurangkan rerata lintas provinsi,
$\tilde p_{i,r,t} = p_{i,r,t} - \frac{1}{|R_t|}\sum_{r'} p_{i,r',t}$, lalu mengestimasi spesifikasi LP yang sama pada
$\tilde p$ untuk setiap provinsi. Hasilnya adalah $\delta_{i,r,h}$ dengan $\sum_r \delta_{i,r,h} = 0$. Respons sebuah provinsi
sama dengan respons nasional ditambah $\delta$.

#### Inferensi bersama

Kami menjalankan moving-block bootstrap dengan blok 13 minggu dan B = 499 (199 untuk komoditas non-fokus). Pada setiap replikasi,
satu vektor indeks minggu berlaku untuk harga dan penggerak di semua seri, sehingga korelasi antarprovinsi, antarkomoditas, dan
antarhorizon ikut terbawa.

Untuk distribusi null, kami menggeser $\Delta e$ dan $\Delta w$ sejauh $s \in [52, T-52]$ minggu terhadap harga sebanyak R = 499
kali. Pergeseran ini memutus hubungan kurs dan harga tetapi mempertahankan dinamika masing-masing deret.

Interval resmi yang kami laporkan adalah yang lebih lebar di antara $\pm 1{,}96\thinspace \text{SE}$ cluster dan persentil bootstrap
2,5–97,5. Sebagai analisis kepekaan sesudah praregistrasi, kami menambahkan interval terkalibrasi plasebo
($\pm \text{crit}\cdot SE$ dengan crit dari sebaran $|t^*|$ plasebo, p = maks(p plasebo, p normal), q Benjamini–Hochberg) untuk sel
nasional dan provinsi, serta mengulang bootstrap dengan blok 26 dan 52 minggu.

#### Penyusutan empirical Bayes

Untuk setiap kombinasi komoditas, penggerak, dan horizon, kami mengestimasi varians antarprovinsi $\tau^2$ dengan
DerSimonian–Laird (REML sebagai cek), lalu menarik setiap deviasi ke arah rerata:

$$
\hat\delta^{EB}_r = \mu + \frac{\tau^2}{\tau^2 + s_r^2}\thinspace (\hat\delta_r - \mu)
$$

Provinsi dengan estimasi yang bising ($s_r^2$ besar) tertarik lebih kuat ke rerata. Jika $\tau^2 = 0$, semua provinsi bernilai
sama dengan rerata, dan kami mencatatnya sebagai temuan.

#### Fitur respons

Untuk setiap unit kami menghitung R4, R8, R12 (respons kurs kumulatif), W4, W8, W12 (respons harga dunia), PT8, $t_{1/2}$
(horizon pertama saat respons mencapai 50% dari maksimum), dan A8 = $\beta^+(8) - \beta^-(8)$.

### 7.3 Task 2: peran lokasi

#### Heterogenitas (H0-Het)

Untuk setiap komoditas pada $h = 8$, dengan bobot $v_r = 1/s_r^2$:

$$
Q = \sum_r v_r(\hat\delta_r - \hat\mu)^2,\qquad
\tau^2_{DL} = \max\Big(0,\ \frac{Q - (k-1)}{\sum v_r - \sum v_r^2/\sum v_r}\Big),\qquad
I^2 = \max\Big(0,\ \frac{Q-(k-1)}{Q}\Big)
$$

Lintas komoditas, kami menghitung $\bar\rho$, rerata korelasi vektor deviasi provinsi untuk setiap pasangan komoditas. Kami
membandingkan setiap statistik dengan distribusinya pada 499 replikasi plasebo memakai p satu sisi
$(1 + N_{\ge})/(1 + R)$, dengan $N_{\ge}$ = banyaknya replikasi plasebo yang statistiknya paling sedikit sama dengan nilai aktual.
Setelah itu kami mengoreksinya dengan FDR Benjamini–Hochberg (q ≤ 0,05) antar 10 komoditas.

#### Clustering provinsi

Kami menyusun matriks 34 provinsi × fitur, berisi R dan W pada h = 4, 8, 12 untuk komoditas fokus yang sudah ditarik ke arah
angka nasional. Setelah z-score per kolom, kami mengelompokkan provinsi dengan Ward (Euclidean) dan menghitung silhouette untuk
$k \in \lbrace 2,\dots,6 \rbrace$:

$$
s(j) = \frac{b(j) - a(j)}{\max\lbrace a(j), b(j)\rbrace}
$$

Kami menerima struktur klaster hanya jika silhouette maksimum data asli melampaui persentil 95 silhouette maksimum dari matriks
plasebo yang diproses dengan langkah yang sama. Jika tidak, kami menetapkan $k = 1$ dan menulis "tidak ada struktur regional yang
terdeteksi". Sebagai kepekaan, kami mengulang aturan ini pada 15 kombinasi normalisasi (z-score, satuan respons, skala derau
plasebo) × linkage dan jarak, dengan koreksi Holm.

#### Stabilitas

Kami mengukur kesepakatan Ward dengan K-Means (n_init = 50) memakai Adjusted Rand Index. Kami juga mengulang Ward pada setiap
replikasi bootstrap untuk membentuk matriks ko-asignasi dan Jaccard maksimum per klaster, $J(A,B) = |A\cap B| / |A \cup B|$.
Klaster dengan $J < 0{,}6$ kami tandai sebagai pola lemah. Terakhir, kami membandingkan partisi dengan zona HET beras, Jawa dan
luar Jawa, serta 7 wilayah.

#### Uji struktur tertanam

Uji ini mengukur batas deteksi. Kami mengambil deviasi plasebo mentah yang realistis, membagi provinsi secara acak ke $k_{true}$
kelompok, lalu menggeser setiap kelompok hingga selisih RMS per fitur antar kelompok sama dengan
$\delta \in \lbrace 0{,}1,\dots,0{,}5 \rbrace$. Matriks itu lalu melewati penyusutan dan z-score yang sama dengan data asli, dan
kami menghitung $\text{recovery} = P(k\ \text{terpilih} = k_{true} \wedge \text{ARI} \ge 0{,}8)$. Batas deteksi adalah $\delta$
terkecil dengan recovery minimal 0,8. Angka ini membuat hasil $k = 1$ bisa dibaca sebagai "struktur dengan selisih ≥ δ akan
terdeteksi".

#### Dekomposisi varians (eksploratif)

Untuk menjawab pertanyaan pemandu lebih langsung, kami memecah variasi respons provinsi menjadi komponen komoditas, komponen
provinsi yang sama untuk semua komoditas, dan interaksi komoditas × provinsi. Komponen diestimasi dengan REML model acak bersilang
berbobot presisi (varians derau tiap sel dari sebaran plasebonya), lalu setiap komponen dibandingkan dengan nilainya pada 199
replikasi plasebo. Spesifikasinya dibekukan sebelum dijalankan ([protokol](docs/audit/20261129_perbaikan_metode/PROTOKOL.md)).

### 7.4 Task 3: asimetri dan karakteristik yang berasosiasi

#### 3a. Kendall τ-b level komoditas (E1)

Kami mengaitkan PT(8) nasional dengan rasio impor langsung:

$$
\text{rasio impor}_i = \frac{\text{impor}_i}{\text{produksi}_i + \text{impor}_i - \text{ekspor}_i}\quad\text{(rerata 2018–2023, FAOSTAT SUA)}
$$

FAOSTAT tidak memuat bawang putih kering, jadi untuk bawang putih kami memakai impor BPS dan Comtrade serta produksi ATAP.
Karena hanya ada 10 komoditas, kami menghitung p-value secara eksak atas seluruh $10! = 3.628.800$ permutasi dan menambahkan
analisis leave-one-commodity-out. Kesimpulan uji ini berlaku untuk 10 komoditas yang kami amati.

#### 3b. Meta-regresi efek acak (H3)

Kami meregresikan deviasi provinsi pada paling banyak 3 fitur yang sudah kami praregistrasi:

$$
\hat\delta_{i,r,h} = b_0 + \sum_{k} b_k Z_k(r) + u_r + \varepsilon_r,\qquad u_r \sim N(0,\tau^2),\ \varepsilon_r \sim N(0, s_r^2)
$$

$Z_1$ adalah keterpencilan, $\ln(1 + \text{jarak km ke hub terdekat})$, dengan Jakarta, Surabaya, dan Makassar sebagai hub dan
jarak great-circle sebagai ukuran. $Z_2$ adalah kecukupan produksi beras, dan $Z_3$ adalah jumlah kota sampel PIHPS. Kami
melaporkan interval yang lebih lebar di antara bootstrap blok mingguan dan SE cluster provinsi CR2, p yang konsisten dengan
interval itu beserta q Benjamini–Hochberg, ditambah jackknife per provinsi.

#### 3c. Panel efek tetap

Kami mengestimasi interaksi $\Delta e_t \times Z(r)$ dengan efek tetap komoditas × minggu, sehingga koefisiennya hanya
teridentifikasi dari perbedaan antarprovinsi.

#### E2. Profil respons per rezim HET/HAP

Kami membagi periode setiap komoditas menjadi rezim, yaitu selang di antara tanggal penetapan atau perubahan harga acuan konsumen
(HET, HAP) yang terverifikasi di tabel regulasi tim. Di setiap rezim kami mengestimasi ulang LP nasional pada h = 4, 8, dan 12, hanya
dengan observasi yang seluruh jendela datanya $[t-(L+1),\ t+h]$ berada di dalam rezim itu. Galat baku cluster pada rezim pendek terlalu
sempit, sehingga intervalnya kami kalibrasi dengan plasebo geser-melingkar. Batas rezim bisa bertepatan dengan peristiwa lain, seperti
lonjakan harga pangan dunia 2022, sehingga perbedaan antarrezim tidak kami atribusikan ke regulasi.

### 7.5 Task 4: nilai prediktif informasi kurs

Targetnya adalah $y_{t}^{(h)} = p_{t+h} - p_t$ untuk $h \in \lbrace 4, 8 \rbrace$ minggu. Koefisien Task 1 tidak dipakai sebagai
fitur karena diestimasi dari seluruh periode.

Kami memakai desain rolling-origin yang meniru kondisi nyata. Origin jatuh setiap 4 minggu sejak 2021-01-04 (76 origin untuk h = 4,
75 untuk h = 8). Pada origin $o$, kami melatih model hanya dengan baris yang memenuhi $t + h \le o$, artinya outcome-nya sudah
terealisasi saat itu. Kami menggabungkan harga dunia secara as-of: nilai bulan $m$ baru boleh dipakai mulai hari kerja kedua bulan
$m+1$, dan data impor BPS memakai jeda 45 hari. Penanda episode juga dihitung real-time, hanya dari kurs sampai origin. Kami tidak
membagi data secara acak per baris. Uji kebocoran yang mengubah atau menghapus semua data sesudah origin, pada setiap origin, tidak
mengubah satu pun fitur atau target yang dipakai.

Origin diberi label Senin minggu ISO, tetapi harga eceran dan kurs minggu itu memakai pengamatan sampai Jumat. Karena itu
prediksi secara konseptual dibuat sesudah minggu origin lengkap dan jendela revisi PIHPS (H+1) lewat, yaitu Minggu 00.00. Harga
dunia hanya dipakai bila tanggal ketersediaannya paling lambat Senin minggu origin, sehingga lebih konservatif daripada waktu
keputusan itu.

| Model   | Isi                                                                                    |
| ------- | -------------------------------------------------------------------------------------- |
| M0      | Prediksi nol (tanpa perubahan)                                                         |
| M1      | Ridge dengan lag $\Delta p$ (1/4/8 minggu), bulan, Idulfitri, Brent                  |
| M2      | M1 ditambah perubahan $\Delta e$ dan $\Delta w$ (1/4/8 minggu) dan penanda episode |
| M3      | HistGradientBoosting (300 iterasi, learning rate 0,05, 31 daun) dengan fitur M2 ditambah identitas komoditas dan wilayah |
| M2_nofx | M2 tanpa fitur kurs, untuk ablation                                                    |

Ridge meminimalkan $\lVert y - Xb\rVert^2 + \alpha\lVert b\rVert^2$, dan kami memilih $\alpha \in \lbrace 0{,}1; 1; 10; 100 \rbrace$
lewat validasi berbasis waktu di data latih. Nilai kosong diisi median data latih, dan standardisasi serta ambang pergerakan kurs
besar dihitung dari data latih origin itu.

Kami menghitung MAE, RMSE, dan rasionya terhadap M1, baik untuk semua origin maupun untuk origin dengan pergerakan kurs 4 minggu
di atas persentil 80 data latih. Uji Diebold–Mariano kami jalankan pada selisih MAE per origin,
$d_o = \text{MAE}_{M1,o} - \text{MAE}_{M2,o}$, dengan koreksi Harvey–Leybourne–Newbold:

$$
DM = \frac{\bar d}{\sqrt{\widehat{LRV}_{HAC}(d)/n}}\cdot\sqrt{\frac{n + 1 - 2h + h(h-1)/n}{n}}
$$

$DM > 0$ berarti M2 lebih akurat dari M1 dan $DM < 0$ berarti kurang akurat, jadi kami selalu melaporkan p-value bersama tanda
statistiknya: p dua sisi yang kecil dengan $DM < 0$ berarti M2 nyata lebih buruk. Untuk H5, kami mengoreksi p-value dua jalur
dengan metode Holm. Kami selalu melaporkan jumlah origin dan jumlah origin yang tidak tumpang tindih.

Eksplorasi sesudah praregistrasi memakai rolling-origin dan baris uji yang sama: klasifier arah HistGradientBoosting (C1 tanpa
kurs, C2 dengan kurs, C1-tuned dengan fitur dinamika harga dan hyperparameter yang dipilih hanya pada origin dengan target sampai
2023), PatchTST, TSMixer, dan TimesFM 3.0 tanpa pelatihan. Alur eksperimennya (kartu 8 komponen, layar Data Understanding sebelum
modeling) ada di [docs/EKSPERIMEN.md](docs/EKSPERIMEN.md).

### 7.6 Robustness dan validasi

Cek Tier 1 wajib kami jalankan: h 8 dibanding 12; lag 2, 4, dan 8; sub-periode sebelum dan sesudah perubahan metode JISDOR
pada 2021-04-05; sampel tanpa Maret–Juni 2020 dan tanpa bulan dengan perubahan Brent ekstrem; dekomposisi
$\Delta e = a + b\thinspace \Delta\text{DXY} + \varepsilon$ menjadi komponen dolar global dan komponen khas rupiah; serta frekuensi bulanan.

Cek Tier 2: varian harga lain dalam komoditas yang sama (termasuk minyak goreng curah) dan komposit pakan alternatif, harga pada
hari teramati terakhir, urutan jalur eksposur ordinal, keterpencilan alternatif, dan Panel Harga Bapanas sebagai outcome alternatif.

Untuk validasi V4, kami membandingkan respons yang diimplikasikan LP dengan kelebihan respons di atas median plasebo per episode.
Validasi V2 berupa studi kasus episode depresiasi 2026.

## 8. Model yang digunakan

| Model atau teknik                               | Kegunaan                           | Implementasi                                                    | Alasan                                                                               |
| ----------------------------------------------- | ---------------------------------- | --------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| Local projections + OLS, SE cluster minggu      | Respons kumulatif 0–12 minggu     | `kagami.models.local_projection`, `kagami.stats.regression` | Tahan terhadap salah spesifikasi dinamika; asimetri dan efek tetap mudah ditambahkan |
| Event study + jendela plasebo                   | Cek per episode tanpa model        | `kagami.models.event_study`                                   | Tidak memakai asumsi linear LP                                                       |
| Moving-block bootstrap, plasebo geser-melingkar | Interval dan distribusi null       | `kagami.evaluation.inference`, `kagami.stats.resampling`    | Menjaga korelasi waktu dan lintas seri                                               |
| Kalibrasi plasebo                               | Interval kepekaan inferensi        | `kagami.evaluation.calibration`                               | SE cluster minggu terbukti terlalu sempit di bawah null                              |
| DerSimonian–Laird, REML, empirical Bayes       | Heterogenitas dan penyusutan       | `kagami.stats.meta`, `kagami.features.response`             | Memisahkan variasi nyata dari derau estimasi                                         |
| REML model acak bersilang                       | Dekomposisi varians komoditas vs provinsi (eksploratif) | `kagami.evaluation.heterogeneity`              | Sel berderau besar berbobot kecil tanpa harus dikeluarkan                            |
| Ward, K-Means, silhouette, ARI, Jaccard         | Perbedaan antarprovinsi            | `kagami.models.clustering`, `kagami.evaluation.stability`   | Kami menilai klaster terhadap plasebo dan stabilitasnya                              |
| Kendall τ-b permutasi eksak                    | Asosiasi level komoditas (N = 10)  | `kagami.models.association`                                   | Cocok untuk sampel sangat kecil dan bebas asumsi distribusi                          |
| Meta-regresi efek acak                          | Karakteristik provinsi             | `kagami.models.association`                                   | Memperhitungkan ketidakpastian tiap deviasi                                          |
| Ridge, HistGradientBoosting                     | Prediksi Task 4                    | `kagami.models.forecasting` (scikit-learn)                    | Membandingkan model linear yang kuat dengan model nonlinear                          |
| Klasifier arah HistGradientBoosting             | Arah naik/turun (eksploratif)      | `kagami.models.direction`                                     | Menguji apakah arah lebih mudah diprediksi daripada besaran                          |
| PatchTST, TSMixer, TimesFM 3.0                  | Model deep dan foundation (eksploratif) | `kagami.models.neural` (torch, timesfm)                  | Pembanding modern untuk model resmi                                                  |
| Diebold–Mariano HAC + HLN, Holm, BH            | Perbedaan akurasi dan uji berganda | `kagami.stats.regression`, `kagami.stats.meta`              | Standar evaluasi prediksi dan kontrol multiplisitas                                  |

Kami menulis mesin statistik sendiri dengan numpy dan scipy, tanpa statsmodels, dan mengujinya terhadap jawaban yang sudah
diketahui di `tests/test_stats.py`.

## 9. Matriks evaluasi

| Aspek              | Ukuran                                                         | Ambang atau aturan                                               |
| ------------------ | -------------------------------------------------------------- | ---------------------------------------------------------------- |
| Kekuatan uji       | MDE β dan PT pada h 4/8/12                                    | MDE PT(8) ≤ 0,5 berarti uji konfirmatori; di atasnya deskriptif |
| Ketepatan estimasi | Interval 95% (yang lebih lebar dari SE cluster dan bootstrap)  | Terdeteksi bila interval tidak memuat nol; selain itu batas atas |
| Ukuran uji         | Positif palsu per sel di bawah null plasebo                    | Mendekati 5%                                                     |
| Heterogenitas      | Q, τ², I², ρ̄ terhadap plasebo                            | q BH ≤ 0,05                                                     |
| Struktur regional  | Silhouette terhadap p95 plasebo, ARI, Jaccard                  | Terima bila s* > p95; Jaccard < 0,6 berarti lemah                |
| Batas deteksi      | Recovery struktur tertanam                                     | δ terkecil dengan recovery ≥ 0,8                               |
| Asosiasi           | τ-b, p eksak, jackknife; koefisien meta-regresi dan interval  | H3 didukung bila koefisien jarak h = 4 negatif dengan p satu sisi < 0,05 |
| Prediksi           | MAE, RMSE, rasio terhadap M1, DM HAC, ablation                 | H5: p Holm < 0,05 untuk keunggulan M2                           |
| Arah (eksploratif) | F1 makro, presisi daftar pantau terhadap laju-dasar            | Dipilih di origin pengembangan; periode uji dibuka sekali        |
| Robustness         | Porsi sel yang estimasi utamanya masuk interval cek alternatif | Dilaporkan per cek                                               |

## 10. Aplikasi untuk analis

Aplikasi Streamlit kami punya sembilan halaman hasil dan dua halaman lampiran, dikelompokkan di menu samping. Setiap halaman
hasil menjawab satu pertanyaan dan dibuka dengan jawabannya dalam bahasa pembaca; notasi statistik dan kode internal hanya ada di
lampiran dan di expander teknis. Aplikasi ini hanya membaca artefak hasil: tidak ada login, tidak ada unggahan data pengguna,
dan tidak ada estimasi saat dijalankan. Versi daring: https://kagami.streamlit.app (membaca artefak hasil yang ikut di repo). Titik
masuk [app/Home.py](app/Home.py) hanya memasang menu; isi halaman ada di `app/pages/`.

| Bagian | Halaman | Isi |
| --- | --- | --- |
| Hasil penelitian | Ringkasan | Kalimat pembuka dalam Rupiah per kg (batas atas kenaikan harga beras untuk rupiah melemah 5%), grafik batas perubahan harga 10 komoditas, lima pertanyaan penelitian beserta jawabannya (dihitung dari artefak), cara menguji, status prototipe |
| | Cerita data | Peta petak heksagon 34 provinsi: harga terkini vs selisih respons terhadap rupiah per komoditas, peta kecil 10 komoditas (abu-abu bila perbedaan antarprovinsi tidak terdeteksi), matriks 13 episode pelemahan rupiah × 10 komoditas |
| | Rupiah dari waktu ke waktu | Lini masa kurs JISDOR 2018–2026 dengan 13 episode pelemahan, kipas episode per komoditas (perubahan harga setelah tiap episode di atas pita 499 jendela tanpa episode), kipas semua komoditas |
| | Respons harga | Satu kurva respons (nasional atau 7 wilayah, terhadap kurs atau harga dunia) dalam % per 1% dengan kalimat cara membaca; tab semua komoditas, saat melemah vs menguat, peta provinsi, episode pelemahan |
| | Profil provinsi | Label harga 10 komoditas per provinsi (harga terkini, perubahan setahun, rentang Rupiah untuk rupiah melemah 1/3/5%), tren harga dibanding median 34 provinsi, kelengkapan data, deviasi provinsi yang lolos koreksi |
| | Perbedaan antarprovinsi | Komoditas dengan respons berbeda antarprovinsi (dibanding kebetulan), pengelompokan provinsi vs ambang plasebo, batas deteksi |
| | Faktor penjelas | Jalur impor dan korelasi peringkat dengan penerusan kurs, karakteristik provinsi (meta-regresi), respons per periode HET/HAP |
| | Prediksi | Perubahan galat prediksi 4 dan 8 minggu setelah kurs ditambahkan, uji Diebold–Mariano dengan arah, komoditas impor saat kurs bergerak besar |
| | Simulasi rupiah | $\Delta \text{harga} = \exp(PT(h)\ln(1 + x/100)) - 1$ untuk $x \in \lbrace 1, 3, 5 \rbrace$ persen, dalam persen dan Rupiah per kg (rumus dan harga acuan sama dengan tabel batas Rupiah di temuan), label "skenario bersyarat, bukan ramalan" |
| Lampiran | Data & metode | Sumber data, langkah pengolahan dengan rumus model, kelengkapan seri, pemeriksaan kualitas data, efek terkecil yang dapat dideteksi (MDE), daftar istilah bersimbol, reproduksi |
| | Laporan lengkap | `results/findings.md` untuk pembaca teknis, dalam tab (ringkasan, per pertanyaan, ketahanan & batas, data, eksplorasi), notasi dirender sebagai rumus, + grafik ketahanan |

Halaman Riwayat eksekusi (log `logs/`, perbandingan run, alur pipeline) adalah alat pengembang dan hanya tampil di menu bila
aplikasi dijalankan dengan env `KAGAMI_DEV=1`. Riwayat yang sama bisa dibaca dengan `python -m kagami runs`.

Setiap grafik mencantumkan sumber, satuan, periode, rentang 95%, dan label "asosiasi historis, bukan sebab-akibat". Jika rentang
sebuah respons memuat nol, aplikasi menyebutnya "tidak terdeteksi".

## 11. Cara menjalankan (untuk juri)

### 11.1 Prasyarat

Anda membutuhkan Python 3.10 atau lebih baru (kami mengembangkan dengan 3.13). Instalasi akan memasang numpy, pandas, scipy,
scikit-learn, pyarrow, openpyxl, pyyaml, joblib, streamlit, dan plotly.

### 11.2 Instalasi

Dari folder hasil ekstrak zip, jalankan:

```powershell
pip install -e ".[dev]"
```

Untuk melihat sumber data dan artefak yang tersedia:

```powershell
python -m kagami status
```

### 11.3 Tiga tingkat reproduksi

| Tingkat | Tujuan                           | Yang dibutuhkan                                                                | Perintah                                                                            |
| ------- | -------------------------------- | ------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------- |
| A       | Melihat semua hasil              | Zip ini saja, tanpa internet                                                   | `python -m kagami app`                                                            |
| B       | Menjalankan ulang analisis       | Data turunan di dalam zip (panel provinsi dan wilayah, penggerak, harga dunia) | `python -m kagami task1` → `task4` → `task2` → `task3` → `robustness` |
| C       | Membangun ulang dari data mentah | Data mentah dari sumber resmi, sebagian harus diunduh manual                   | `python -m kagami download` → `snapshot` → `stage0`, lalu Tingkat B         |

Untuk Tingkat A, cukup jalankan:

```powershell
python -m kagami app
```

Aplikasi akan terbuka di browser, biasanya di http://localhost:8501. Versi daringnya ada di https://kagami.streamlit.app. Bila
aplikasi daring sedang tidak dikunjungi beberapa waktu, Streamlit Community Cloud menampilkan layar tidur. Klik tombol untuk
membangunkannya dan tunggu sekitar satu menit, atau jalankan perintah di atas untuk versi lokal yang isinya sama.

Untuk Tingkat B, jalankan perintah berikut berurutan. Task 2, Task 3, dan robustness memakai output Task 1, dan robustness juga
memakai output Task 4.

```powershell
python -m kagami task1
```

```powershell
python -m kagami task4
```

```powershell
python -m kagami task2
```

```powershell
python -m kagami task3
```

```powershell
python -m kagami robustness
```

Task 1 paling lama: sekitar 7 detik per replikasi bootstrap atau plasebo, atau 1,5–2 jam di laptop untuk B = R = 499. Run penuh
semua tahap sekitar 1,9 jam. Task 2 dan Task 4 juga berat. Jika ingin, Anda bisa menjalankan pipeline yang sama lewat notebook di
[notebooks/](notebooks/) di Kaggle atau Colab; langkahnya ada di [docs/NOTEBOOKS.md](docs/NOTEBOOKS.md).

Tingkat C memerlukan data mentah yang tidak boleh kami redistribusikan (lihat bagian 14). Perintah `python -m kagami download`
mengunduh sumber yang tersedia daring dan menampilkan instruksi untuk sumber manual. Anda dapat mencocokkan keaslian file dengan
`data/raw/checksums.csv`.

### 11.4 Analisis tambahan (bukan uji praregistrasi)

Kepekaan metode sesudah praregistrasi (artefak resmi tidak berubah): dekomposisi varians berbobot presisi dan kepekaan
normalisasi × linkage clustering, lalu kepekaan panjang blok bootstrap. Keduanya sekitar 5 menit dengan 12 inti; laporannya di
[docs/audit/20261129_perbaikan_metode/RESULTS.md](docs/audit/20261129_perbaikan_metode/RESULTS.md).

```powershell
python -m kagami task2 --extras
```

```powershell
python -m kagami task1 --blocks
```

Klasifier arah perubahan harga dengan rolling-origin yang sama dengan Task 4: C1 dan C2, lalu versi tuned C1t dan C2t
(laporan [docs/audit/20261124_task4_optimasi_arah.md](docs/audit/20261124_task4_optimasi_arah.md)).

```powershell
python -m kagami task4 --direction
```

```powershell
python -m kagami task4 --direction-tuned
```

Model deep learning dan foundation model: PatchTST, TSMixer, dan TimesFM 3.0. Butuh `pip install -e ".[deep]"`; TimesFM mengunduh
bobot 1,32 GB (lisensi non-komersial) saat pertama dijalankan. Di CPU sekitar 2 jam.

```powershell
python -m kagami task4 --deep
```

Replikasi seed untuk PatchTST dan TSMixer (origin dan jadwal refit sama, seed berbeda), misalnya seed ke-2 dan ke-3:

```powershell
python -m kagami task4 --deep PTST_r2 PTST_r3 TSMX_r2 TSMX_r3 TSMX_fx_r2 TSMX_fx_r3
```

Hasil analisis ini tercatat di log evaluasi (`python -m kagami runs`, atau halaman pengembang Riwayat eksekusi dengan
`KAGAMI_DEV=1`).

### 11.5 Pengujian

```powershell
python -m pytest -q
```

Tes kami memeriksa mesin statistik terhadap jawaban yang diketahui, estimator pada data sintetis dengan parameter tertanam,
pencegahan kebocoran di Task 4 pada setiap origin, kontrak artefak, aplikasi (termasuk kesamaan angka aplikasi dengan laporan
temuan), paket juri, lineage sha256, dan kesesuaian dokumen dengan kode. Tes yang memerlukan data mentah otomatis dilewati jika
data mentah tidak ada. Seluruh suite memakan sekitar 8–9 menit bila data mentah tersedia.

### 11.6 Perintah lain

| Perintah                                | Fungsi                                                                 |
| --------------------------------------- | ---------------------------------------------------------------------- |
| `python -m kagami all`                | Menjalankan semua tahap berurutan (butuh data mentah untuk `stage0`) |
| `python -m kagami robustness --tier2` | Robustness termasuk Tier 2 (butuh data mentah)                         |
| `python -m kagami evaluate all`       | Mengevaluasi artefak yang ada tanpa menjalankan ulang; log ke `logs/` |
| `python -m kagami runs`               | Riwayat eksekusi tercatat dan tahap yang inputnya berubah setelah run terakhir |
| `python -m kagami package`            | Membangun zip juri `dist/kagami_submission.zip`                      |
| `python -m kagami bundle --raw`       | Membuat bundel kode, plus data mentah privat, untuk Kaggle atau Colab  |
| `python -m kagami drive-pull all`     | Mengambil artefak dari folder Drive tim (khusus anggota tim)           |

## 12. Struktur repositori

```
datmin/
├── README.md            dokumen ini
├── CLAUDE.md            buku pegangan operasional untuk sesi agent (status, aturan, inventaris fungsi)
├── pyproject.toml       dependensi dan paket `kagami` (isi paket ada di folder src/)
├── configs/             params.yaml (semua angka analisis, beku sejak G6), commodities.yaml, sources.yaml, runtime.yaml
├── data/
│   ├── raw/             data mentah per sumber (tidak dikirim bila tanpa hak redistribusi) + checksums.csv
│   ├── reference/       tabel buatan tim: wilayah, alias provinsi, heksagon, konkordansi, eksposur, regulasi, fitur provinsi, geometri peta
│   └── processed/       panel mingguan provinsi dan 7 wilayah, penggerak, harga dunia (data turunan)
├── results/             42 artefak hasil Tahap 0, Task 1–4, robustness, dan findings.md
├── logs/                log eksekusi dan evaluasi per run (JSON, tidak pernah ditimpa)
├── src/                 paket kagami: utils, stats, data, features, models, evaluation, pipelines, tracking, viz, cli
├── notebooks/           00_stage0_data sampai 05_robustness (satu per tahap; lokal, Kaggle, Colab)
├── app/                 aplikasi Streamlit (9 halaman hasil + 2 lampiran; Riwayat eksekusi hanya dengan KAGAMI_DEV=1)
├── tests/               tes pytest
└── docs/                metode, dataset, datasheet, arsitektur, praregistrasi, keputusan, isu terbuka, rencana kerja
    ├── paper/           sumber LaTeX makalah, skrip gambar dari artefak, verifikasi rujukan, naskah video
    └── audit/           laporan audit, eksperimen, dan validasi prospektif bertanggal yang dirujuk results/findings.md
```

## 13. Batasan dan cara menulis hasil

KAGAMI tidak dapat menjawab pertanyaan tentang biaya pengadaan importir, market power, mata uang invoice, siklus persediaan,
rantai distributor, atau efek kausal kurs.

| Aspek | Keterbatasan | Mitigasi | Sisa risiko |
| --- | --- | --- | --- |
| Data | Jendela revisi PIHPS tidak diketahui pasti; data per pasar tidak tersedia; separuh sel berupa rangkaian harga identik yang tidak membedakan harga tetap dari harga hari sebelumnya | Status per sel (tidak dipakai menyaring); waktu keputusan ditetapkan konservatif | Evaluasi hanya pseudo-real-time |
| Fitur | Tidak ada data stok dan pasokan; proksi provinsi kasar | 28 sumber tambahan diaudit; tidak ada yang lolos | Lonjakan harga sulit diprediksi |
| Metode | Hasil asosiasional; satu episode besar (2020) berpengaruh; kurs nasional hanya bervariasi antarminggu, jadi informasinya sebanyak sekitar 460 minggu | Cek ketahanan, sampel tanpa periode COVID, inferensi per minggu | Tanda daging ayam belum dapat dijelaskan |
| Inferensi | Interval resmi terlalu lebar, SE cluster minggu terlalu sempit | Kalibrasi plasebo dan blok bootstrap panjang sebagai kepekaan | Penyusutan bootstrap berkurang tetapi tidak hilang |
| Struktur regional | Batas deteksi hanya berlaku untuk bentuk yang diuji (2–3 kelompok berukuran hampir sama); uji level komoditas hanya 10 pengamatan | Kepekaan 15 kombinasi clustering; E1 diperlakukan deskriptif | Struktur bentuk lain belum diuji |
| Evaluasi | Periode uji eksploratif dipakai berulang; TimesFM mungkin pernah melihat data | Koreksi uji berganda; prediksi maju dibekukan | Bukti bersih menunggu validasi prospektif |
| Pengguna | Kebutuhan TPID belum divalidasi | Panduan wawancara disiapkan; status prototipe disebut di aplikasi | Manfaat belum terverifikasi |

Kami menulis hasil di makalah, aplikasi, dan temuan dengan aturan berikut:

| Hindari                                                     | Tulis                                                                                                                                                                                 |
| ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| "Pelemahan rupiah menyebabkan harga X naik"                 | "Kenaikan IDR/USD berasosiasi dengan kenaikan harga X sebesar … (interval …), setelah mengendalikan …"                                                                             |
| "KAGAMI memprediksi kenaikan harga"                         | "Skenario bersyarat berdasarkan pola historis"                                                                                                                                        |
| "Komoditas impor lebih rentan"                              | "Di antara 10 komoditas yang diamati, komoditas A dan B menunjukkan PT(8) lebih besar"                                                                                                |
| "Provinsi terbagi menjadi k tipe kepekaan" (tanpa uji null) | "Provinsi membentuk k kelompok yang lolos uji plasebo dengan stabilitas Jaccard …" atau "tidak ada struktur regional yang terdeteksi; struktur dengan selisih ≥ … akan terdeteksi" |
| "Tidak ada pengaruh kurs"                                   | "Pengaruh di atas X dapat dikesampingkan pada horizon 8 minggu"                                                                                                                       |
| "DM p = 0,009" tanpa arah                                   | "DM = −2,70: M2 kurang akurat dari M1 (p dua sisi 0,009)"                                                                                                                             |
| "Sistem peringatan dini"                                    | "Prototipe riset dan analitik pendukung keputusan"                                                                                                                                    |
| "Dataset kami" (untuk PIHPS)                                | "Dataset turunan kami yang dibangun dari PIHPS (Bank Indonesia)"                                                                                                                      |

## 14. Hak data dan lisensi

Kami tidak menyertakan data mentah PIHPS dan JISDOR (Bank Indonesia), BPS, Bapanas, maupun UN Comtrade. Zip ini berisi skrip
unduh, checksum (`data/raw/checksums.csv`), dan keluaran turunan.

Panel mingguan per provinsi adalah dataset turunan kami yang dibangun dari PIHPS (Bank Indonesia). Kami menyertakannya atas izin
Bank Indonesia, yang mencakup redistribusi data turunan.

Pink Sheet (Bank Dunia) dan FAOSTAT berlisensi CC BY 4.0, NASA POWER terbuka dengan atribusi, dan data FRED mengikuti ketentuan
FRED. Tabel buatan tim di `data/reference/` (termasuk tata letak heksagon `province_hex.csv`) kami rilis dengan lisensi CC BY 4.0,
kecuali geometri peta `data/reference/indonesia_provinces.geojson`: © OpenStreetMap contributors, ODbL 1.0, via geoBoundaries
(disederhanakan tim). Bobot TimesFM 3.0 tidak ikut paket dan berlisensi non-komersial. Rincian per sumber ada di
[docs/DATASETS.md](docs/DATASETS.md).

## 15. Dokumentasi lanjutan

| Dokumen                                             | Isi                                                |
| --------------------------------------------------- | -------------------------------------------------- |
| [results/findings.md](results/findings.md)           | Laporan temuan lengkap menurut tiga tingkat bukti (juga di app, Laporan lengkap) |
| [docs/paper/README.md](docs/paper/README.md)         | Sumber makalah, skrip gambar, dan cara membangunnya ulang |
| [docs/paper/RUJUKAN.md](docs/paper/RUJUKAN.md)       | Verifikasi setiap rujukan makalah                  |
| [docs/paper/NASKAH_VIDEO.md](docs/paper/NASKAH_VIDEO.md) | Naskah video demo                              |
| [docs/PROJECT_OVERVIEW.md](docs/PROJECT_OVERVIEW.md) | Ringkasan desain penelitian                        |
| [docs/METHODS.md](docs/METHODS.md)                   | Spesifikasi metode dan rumus lengkap               |
| [docs/DATASETS.md](docs/DATASETS.md)                 | Sumber data, format, keanehan, hak data            |
| [docs/DATASHEET.md](docs/DATASHEET.md)               | Datasheet dataset turunan (isi, praproses, hak)    |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)         | Arsitektur kode, kontrak artefak, cara menjalankan |
| [docs/TRACKING.md](docs/TRACKING.md)                 | Log eksekusi dan evaluasi, lineage sha256          |
| [docs/EKSPERIMEN.md](docs/EKSPERIMEN.md)             | Alur eksperimen eksploratif Task 4 (CRISP-DM, kartu, aturan evaluasi) |
| [docs/NOTEBOOKS.md](docs/NOTEBOOKS.md)               | Menjalankan tahap berat di Kaggle atau Colab       |
| [docs/PREREGISTRATION.md](docs/PREREGISTRATION.md)   | Hipotesis dan aturan keputusan yang dibekukan      |
| [docs/DECISIONS.md](docs/DECISIONS.md)               | Log keputusan dan deviasi praregistrasi            |
| [docs/OPEN_ISSUES.md](docs/OPEN_ISSUES.md)           | Isu terbuka dan risiko                             |
| [docs/PANDUAN_WAWANCARA_TPID.md](docs/PANDUAN_WAWANCARA_TPID.md) | Panduan validasi kebutuhan pengguna TPID |
| [docs/WORKPLAN.md](docs/WORKPLAN.md)                 | Rencana kerja dan status                           |
| [docs/PEMBAGIAN_TUGAS.md](docs/PEMBAGIAN_TUGAS.md)   | Pembagian tugas tim                                |
| [docs/HANDOFF.md](docs/HANDOFF.md)                   | Format serah-terima antar anggota                  |
