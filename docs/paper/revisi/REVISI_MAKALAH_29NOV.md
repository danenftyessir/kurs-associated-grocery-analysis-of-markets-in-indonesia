# Revisi makalah Google Docs sebelum ekspor PDF (29 November 2026, D-186)

Catatan kerja tim, tidak ikut zip juri. Dokumen: https://docs.google.com/document/d/13xbg6PNh_HceRN_-Vp12Mq0R1-ZwvG0r/edit

Semua angka di bawah sudah dicocokkan dengan artefak resmi (`profiles`, `heterogeneity`, `variance_decomposition`,
`province_calibrated`, `forecast_eval`, `events`, `episodes`, `drivers_weekly`, `panel_weekly`, `world_prices_weekly`).
Setiap teks **Cari** diambil persis dari makalah versi 29 November pukul 18.05 WIB (Gambar 1–29, Tabel 1–28, sesudah Gambar 9
rincian Task 4 disisipkan) dan muncul tepat satu kali, jadi aman dipakai di Edit → Cari dan ganti (Ctrl+H). Dokumen sedang
diedit bersamaan oleh anggota lain, jadi bila sebuah teks Cari tidak ditemukan, periksa dulu apakah kalimatnya sudah diubah.
Kerjakan berurutan, lalu ekspor PDF (bagian E).

**Status 29 November 18.30 WIB:** bagian C (C1–C9), D (D1–D9, termasuk paragraf D5), dan Gambar 30 beserta keterangannya
**sudah diterapkan** di Google Doc lewat Chrome (akun Danen). Teks dokumen sesudahnya dibandingkan dengan versi 18.05: hasilnya
sama persis dengan 17 penggantian + 2 sel Tabel 19 + keterangan Gambar 30, setiap teks baru muncul tepat sekali, nomor Gambar 1–30
dan Tabel 1–28 berurutan. Yang tersisa untuk tim: bagian A (sampul dan banner header berupa gambar, harus diedit di berkas
desain) dan bagian E (ekspor PDF, `python -m kagami package`, akses dokumen).

## A. Sampul dan header (gambar, diedit di berkas desain sampul)

1. **Subjudul** "Mapping Exchange Rate Dynamics, Commodity Price Forecasting, and Supply Chain Mitigation" bertentangan dengan
   Subbab 1.3 (KAGAMI tidak mengamati rantai pasok) dan dengan hasil Task 4 (kurs tidak memperbaiki prediksi). Usul:
   "Mapping the Exchange-Rate Sensitivity of Retail Food Prices across Commodities and Provinces".
2. **Afiliasi**: tambahkan "Institut Teknologi Bandung" di bawah tiga nama anggota.
3. **Header halaman** "Indonesia Data Science Research Competition" tidak sama dengan nama di juknis. Ganti dengan
   "Lomba Data Mining INDONERIS 2026". Banner ini berupa gambar di setiap halaman, jadi diganti dari berkas desainnya.
4. **Foto sampul**: juknis 6g melarang materi yang melanggar hak cipta, dan 6l memberi panitia hak mendiskualifikasi. Pastikan
   foto pelabuhan dan gedung berlisensi (misalnya elemen pustaka Canva atau foto sendiri). Logo Bank Indonesia di foto gedung
   bisa terbaca sebagai dukungan resmi BI, jadi sebaiknya diganti foto netral (pasar atau bahan pangan).

## B. Komentar dan gambar yang sedang direvisi

Pada pukul 18.05 komentar "revisi" di Gambar 8 sudah ditutup, Gambar 8 sudah diganti menjadi jaringan komputasi Task 1–3, dan
Gambar 9 baru (rincian Task 4) sudah disisipkan oleh editor lain. Sebelum ekspor, pastikan tidak ada komentar terbuka lain
(ikon komentar di kanan atas). Komentar tidak tercetak di PDF, tetapi tetap terlihat oleh siapa pun yang membuka tautan dokumen.

## C. Koreksi angka dan istilah

| No. | Bagian | Cari | Ganti dengan | Alasan |
|---|---|---|---|---|
| C1 | Abstrak | Rupiah melemah sekitar 35% sejak 2018, sedangkan bukti agregat menunjukkan penerusan kurs ke harga pangan Indonesia yang lemah. | Sejak 2018 rupiah melemah dari Rp13.480 menjadi Rp18.255 per dolar AS, sedangkan bukti agregat menunjukkan penerusan kurs ke harga pangan Indonesia yang lemah. | Kurs Rp per dolar naik 35,4%, tetapi nilai rupiah turun 26,2%. Menyebut levelnya menghindari tafsir ganda |
| C2 | 1.1 | atau melemah sekitar 35% [1]. | atau naik 35% (nilai rupiah dalam dolar turun sekitar 26%) [1]. | sama dengan C1 |
| C3 | 3.3.1 | kira-kira sama dengan persen perubahan harga eceran untuk setiap 1% pelemahan rupiah. | kira-kira sama dengan persen perubahan harga eceran untuk setiap 1% pelemahan rupiah. Di seluruh makalah, rupiah melemah x% berarti harga satu dolar AS dalam rupiah naik x%. | definisi sekali untuk skenario 5% dan studi kasus |
| C4 | 3.3.5 | log 114 keputusan bertanggal | log lebih dari 110 keputusan bertanggal | log keputusan kini 119 entri dan bisa bertambah |
| C5 | 4.6 | 1,11 untuk jalur impor langsung dan 1,12 untuk input impor | 1,11 untuk jalur impor langsung maupun input impor | 1,1148 dibulatkan dua kali; seharusnya 1,11 |
| C6 | 5.1 | gula 0,85, dan minyak goreng 0,89 | gula 0,84, dan minyak goreng 0,88 | 0,8445 dan 0,8849 dibulatkan dua kali |
| C7 | 5.3 | komponen provinsi umum 1% (p 0,050, tepat di batas sehingga tidak terdeteksi) | komponen provinsi umum 1% (p 0,050, tidak terdeteksi menurut aturan yang dibekukan, yaitu p < 0,05) | daging ayam q 0,050 di Bab 4 disebut ditolak (aturan q ≤ 0,05). Menyebut aturannya mencegah kesan standar ganda |
| C8 | 4.8 | 443 tes lolos tanpa kegagalan | 445 tes lolos tanpa kegagalan | run penuh 29 November (selesai 18.17 WIB) sesudah dua tes beranda baru: 445 lolos, 0 gagal |
| C9 | Tabel 19 | (sunting sel langsung, karena "443" dan "52" tidak unik) | baris "Aplikasi dan visualisasi": 52 → 54; baris "Total": 443 → 445 | dua tes baru ada di `tests/test_app_data.py` (kelompok app & visualisasi) |

## D. Tambahan insight

| No. | Bagian | Cari | Ganti dengan |
|---|---|---|---|
| D1 | Abstrak | Dekomposisi varians berbobot presisi atas 10 komoditas menempatkan lebih dari 90% variasi respons 4 dan 8 minggu di atas plasebo pada perbedaan antarkomoditas (analisis eksploratif). | Dalam sampel ini, kepekaan lebih ditentukan oleh komoditas daripada lokasi: dekomposisi varians berbobot presisi atas 10 komoditas menempatkan lebih dari 90% variasi respons 4 dan 8 minggu di atas plasebo pada perbedaan antarkomoditas (analisis eksploratif). |
| D2 | Abstrak | kenaikan harga beras 8 minggu yang konsisten dengan asosiasi kurs paling banyak Rp89 per kilogram. | kenaikan harga beras 8 minggu yang konsisten dengan asosiasi kurs paling banyak Rp89 per kilogram. Pada episode pelemahan Mei–Juli 2026, harga beras naik Rp247 per kilogram dalam 8 minggu, sedangkan bagian yang konsisten dengan asosiasi kurs paling banyak Rp58. |
| D3 | 4.4 | serta gula di Kalimantan Barat dan Kalimantan Tengah. | serta gula di Kalimantan Barat dan Kalimantan Tengah. Deviasi daging ayam di ketiga provinsi itu positif (+1,6 sampai +2,4 pada h = 4 dan 8), sehingga titik estimasi responsnya berbalik positif (+0,5 sampai +0,7), berlawanan dengan arah nasional. |
| D4 | 4.8 | yang hanya membaca artefak dan tidak melakukan estimasi saat dijalankan. | yang hanya membaca artefak dan tidak melakukan estimasi saat dijalankan. Kode, dataset turunan, artefak, dan dokumentasi tersedia di https://github.com/danenftyessir/kurs-associated-grocery-analysis-of-markets-in-indonesia serta di paket proyek, dan aplikasi yang sama dapat dijalankan lokal dari paket proyek. |
| D5 | 5.7 | Sebagai contoh, misalkan harga beras naik Rp500 per kilogram dalam 8 minggu setelah rupiah melemah 5%. Bagian yang konsisten dengan asosiasi kurs historis paling banyak sekitar Rp89 per kilogram, sedangkan bagian yang tidak dijelaskan asosiasi itu perlu ditelusuri ke faktor lain seperti pasokan, musim, kebijakan, atau faktor yang tidak teramati. | (paragraf D5 di bawah) |
| D6 | 6.1 | Capaian setiap tujuan pada Bab 1 dirangkum pada Tabel 27. | Jawaban atas pertanyaan pemandu: dalam data ini kepekaan harga pangan eceran terhadap rupiah lebih ditentukan oleh komoditasnya daripada lokasinya. Provinsi tidak membentuk kelompok kepekaan menurut uji praregistrasi, perbedaan antarprovinsi di atas plasebo hanya terdeteksi pada 2 dari 10 komoditas, dan dekomposisi eksploratif menempatkan 93–96% variasi di atas plasebo pada perbedaan antarkomoditas. Capaian setiap tujuan pada Bab 1 dirangkum pada Tabel 27. |
| D7 | 6.1 | paling banyak Rp89 sampai Rp938 per kilogram atau liter. | paling banyak Rp89 sampai Rp938 per kilogram atau liter. Pada episode Mei–Juli 2026, sebagian besar kenaikan harga beras, daging sapi, minyak goreng, dan bawang putih berada di luar bagian yang konsisten dengan asosiasi kurs historis. |
| D8 | 6.2 | Profil nasional dapat menjadi titik awal di semua provinsi, kecuali untuk telur dan daging ayam. | Profil nasional dapat menjadi titik awal di semua provinsi, kecuali untuk telur dan daging ayam. Untuk daging ayam di Maluku, Papua, dan Kepulauan Riau, titik estimasi responsnya bahkan berlawanan arah dengan nasional. |
| D9 | Tabel 26 | heterogen hanya telur dan daging ayam; k = 1 | heterogen hanya telur dan daging ayam; k = 1; komoditas 93–96% variasi di atas plasebo (eksploratif) |

### Paragraf D5 (Subbab 5.7, menggantikan contoh hipotetis Rp500)

Kerangka ini dapat langsung dipakai pada pelemahan rupiah 2026 (Gambar 30). Dari minggu sebelum episode Mei–Juli 2026 sampai
8 minggu sesudah awalnya (11 Mei–13 Juli 2026), rupiah melemah 3,3%, dari Rp17.475 menjadi Rp18.056 per dolar AS. Dalam jendela
yang sama harga beras naik 1,6% atau Rp247 per kilogram, sedangkan perubahan yang konsisten dengan asosiasi kurs historis berada
pada rentang −Rp110 sampai +Rp58. Jadi, paling sedikit Rp189 per kilogram dari kenaikan itu perlu ditelusuri ke faktor lain
seperti pasokan, musim, atau kebijakan. Pola yang sama terlihat pada daging sapi (naik Rp2.836 per kilogram, batas atas Rp626),
bawang putih (naik Rp5.002, batas atas Rp1.982), dan minyak goreng (naik Rp326 per liter, batas atas Rp223). Kenaikan minyak
goreng juga tidak sejalan dengan harga sawit dunia dalam rupiah, yang justru turun 0,6% pada periode itu. Sebaliknya, harga
telur, bawang merah, dan cabai turun lebih dalam daripada rentang tersebut, sedangkan perubahan harga gula dan daging ayam berada
di dalamnya. Semua perubahan itu masih berada di dalam rentang 95% perubahan pada jendela tanpa episode. Artinya, harga selama
episode ini bergerak sebesar fluktuasi biasa, dan sebagian besar pergerakannya berada di luar bagian yang konsisten dengan
asosiasi kurs historis.

### Gambar 30 (sisipkan tepat sesudah keterangan Gambar 29, diagram use case)

Cari: `sedangkan «extend» menandai langkah opsional.` (akhir keterangan Gambar 29), lalu sisipkan baris baru sesudahnya berisi
gambar `docs/paper/figures/kasus_2026.png` (lebar sama dengan gambar lain) dan keterangan:

> Gambar 30. Episode pelemahan rupiah Mei–Juli 2026: perubahan harga eceran nasional 8 minggu (titik) dibandingkan rentang 95%
> yang konsisten dengan asosiasi kurs historis (batang abu-abu). Rentang dihitung dengan rumus Tabel 25 untuk pelemahan 3,3% pada
> jendela yang sama, dan nilai Rupiah dari median harga antarprovinsi pada minggu sebelum episode. Sumber: diolah dari artefak
> KAGAMI.

Gambar 30 diletakkan sesudah Gambar 29 agar nomor gambar lain tidak berubah (Gambar 29 sudah dirujuk lebih dulu di Subbab 1.2).
Angka lengkap per komoditas ada di `docs/paper/figures/kasus_2026.csv`. Gambar dan CSV dibuat ulang dengan
`python docs/paper/scripts/make_figure_kasus_2026.py`.

## E. Ekspor dan pemeriksaan akhir

1. Setelah A–D, periksa daftar isi di panel kiri dan nomor gambar 1–30 serta tabel 1–28 berurutan.
2. File → Download → Dokumen PDF. Simpan sebagai `docs/paper/KAGAMI_Data_Mining_INDONERIS_2026.pdf`.
3. Buka PDF dan periksa setiap halaman: persamaan (gambar) tampil, tabel tidak terpotong janggal, gambar tidak melewati margin,
   dan tidak ada sisa komentar.
4. Bangun ulang paket juri dari root project: `python -m kagami package`. PDF final otomatis ikut zip, sedangkan draf LaTeX
   (`kagami_makalah.pdf` dan `.tex`) tidak ikut.
5. Ubah akses dokumen Google Docs menjadi "Pelihat". Saat ini siapa pun yang memegang tautannya dapat mengedit tanpa login.
6. Tautan Drive untuk PDF, zip, dan video di formulir: "Siapa saja yang memiliki link dapat melihat".
