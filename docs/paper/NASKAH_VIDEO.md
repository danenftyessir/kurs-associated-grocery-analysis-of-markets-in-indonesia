# Naskah video demo KAGAMI (tugas `[HUMAN]`)

Durasi sasaran 6–7 menit. Video wajib dikumpulkan bersama makalah dan zip (juknis §2e). Naskah ini mengikuti rambu klaim
proyek: asosiasi historis, bukan sebab-akibat. Hasil nol dibaca sebagai batas atas, dan KAGAMI adalah prototipe riset, bukan
sistem peringatan dini. Versi 29 November 2026 (D-186) membuka video dengan jawaban pertanyaan pemandu dan memakai episode
pelemahan rupiah Mei–Juli 2026 sebagai contoh nyata.

## Persiapan

- Rekam **sesudah** perubahan beranda 29 November di-push, supaya bagian "Komoditas atau lokasi?" tampil di app daring
  https://kagami.streamlit.app. Cara lain yang tidak bergantung jaringan: `python -m kagami app` dari folder proyek.
- Layar 1920×1080, zoom browser 100%, tutup tab dan notifikasi lain. Bila app daring menampilkan layar tidur, klik tombol untuk
  membangunkannya dan tunggu sampai beranda terbuka sebelum merekam.
- Perekam layar: Xbox Game Bar (Win + G) atau OBS. Rekam suara terpisah bila mikrofon laptop berisik.
- Siapkan gambar `docs/paper/figures/kasus_2026.png` (Gambar 29 makalah) untuk adegan 4, dan terminal di folder hasil ekstrak zip
  juri untuk adegan 9 (opsional, 20 detik).

## Adegan

| # | Waktu | Layar | Narasi (bacakan bebas, isi tetap) |
|---|---|---|---|
| 1 | 0:00–0:40 | Beranda, kalimat judul lalu gulir ke bagian "Komoditas atau lokasi?" | "Sepanjang 2026 rupiah melemah sampai sekitar Rp18.250 per dolar. Pertanyaan TPID sederhana: harga pangan mana yang ikut naik, di mana, dan berapa besar? KAGAMI, dari bahasa Jepang *kagami* yang berarti cermin, memeriksa sejauh mana harga pangan eceran mencerminkan rupiah, dan apakah yang menentukan adalah komoditasnya atau lokasinya. Jawaban singkat kami: komoditasnya. Lebih dari 90% variasi kepekaan yang melampaui kebetulan berasal dari perbedaan antarkomoditas." |
| 2 | 0:40–1:20 | Lampiran → Data & metode, bagian sumber dan pengolahan | "Kami membangun dataset turunan dari PIHPS Bank Indonesia: harga eceran mingguan 10 komoditas di 34 provinsi, 2018 sampai 2026, dengan status setiap minggu. Panel ini kami padukan dengan kurs JISDOR, harga dunia Pink Sheet dalam rupiah, dan riwayat HET/HAP. Hipotesis kami bekukan dalam praregistrasi sebelum hasil dilihat, dan setiap pola kami bandingkan dengan ratusan versi data yang urutan waktu kursnya digeser." |
| 3 | 1:20–2:05 | Beranda, grafik batas perubahan harga, lalu Simulasi rupiah: beras, rupiah melemah 5%, minggu ke-8 | "Hasil utamanya berupa batas dalam Rupiah. Bila rupiah melemah 5%, pola 2018–2026 menunjukkan harga beras naik paling banyak Rp89 per kilogram dalam 8 minggu. Untuk beras, minyak goreng, daging ayam, telur, dan daging sapi, batasnya cukup sempit untuk dipakai TPID." |
| 4 | 2:05–3:05 | Rupiah dari waktu ke waktu: lini masa kurs, pilih episode Mei–Juli 2026; lalu tampilkan Gambar 29 makalah | "Batas ini bisa langsung dipakai pada pelemahan rupiah 2026. Antara 11 Mei dan 13 Juli rupiah melemah 3,3%. Harga beras naik Rp247 per kilogram, padahal yang sejalan dengan pola kurs historis paling banyak Rp58. Jadi paling sedikit Rp189 perlu ditelusuri ke pasokan, musim, atau kebijakan. Hal serupa terjadi pada daging sapi, bawang putih, dan minyak goreng, sementara cabai dan telur justru turun lebih dalam. Semua perubahan itu masih sebesar fluktuasi biasa, dan sebagian besar tidak sejalan dengan kurs." |
| 5 | 3:05–3:55 | Respons harga: Komoditas = Minyak goreng, "Dibandingkan dengan" = harga dunia; lalu tab "Semua komoditas" | "Asosiasi paling konsisten ada pada minyak goreng dan harga sawit dunia dalam rupiah: kenaikan 10% berasosiasi dengan kenaikan harga minyak goreng sekitar 1,5% dalam 4 minggu. Untuk minyak goreng, yang lebih layak dipantau adalah harga sawit dunia dalam rupiah, bukan kurs itu sendiri." |
| 6 | 3:55–4:50 | Perbedaan antarprovinsi: peta, lalu grafik batas deteksi; Cerita data: peta heksagon daging ayam | "Bagaimana dengan lokasi? Perbedaan antarprovinsi yang melampaui kebetulan hanya muncul pada telur dan daging ayam, dan provinsi tidak membentuk kelompok kepekaan. Untuk daging ayam, Maluku, Papua, dan Kepulauan Riau bahkan berlawanan arah dengan angka nasional. Uji struktur buatan menunjukkan dua atau tiga kelompok seimbang dengan selisih respons 0,2 akan terdeteksi, jadi struktur seperti itu dapat dikesampingkan." |
| 7 | 4:50–5:30 | Prediksi: rasio galat per komoditas | "Apakah kurs membantu memprediksi harga 4 dan 8 minggu ke depan? Dalam evaluasi rolling-origin pada 76 titik waktu, menambahkan kurs justru sedikit menambah galat. Riwayat harga sendiri lebih informatif. Kurs lebih tepat dipakai untuk memeriksa kenaikan yang sudah terjadi, seperti pada episode 2026 tadi." |
| 8 | 5:30–6:00 | Lampiran → Laporan lengkap, bagian tiga tingkat bukti | "Setiap angka kami beri tingkat bukti: uji yang dibekukan sejak awal, analisis kepekaan sesudahnya, dan eksplorasi. Hasil nol tidak kami sembunyikan. Kami menuliskannya sebagai batas atas." |
| 9 | 6:00–6:30 | Terminal: `python -m kagami status`, lalu `python -m pytest -q tests/test_app.py` (potong bagian menunggu) | "Semua hasil dapat dijalankan ulang. Paket proyek berisi kode, dataset turunan, artefak hasil, dan log eksekusi. Juri dapat membuka app dari hasil, menjalankan ulang semua tahap dari data turunan, atau mengunduh ulang data mentah." |
| 10 | 6:30–6:50 | Kembali ke beranda | "KAGAMI adalah prototipe riset untuk mendukung keputusan, bukan sistem peringatan dini. Langkah berikutnya: memvalidasi kebutuhan TPID dan menambah data pasokan. Terima kasih." |

## Hal yang perlu dihindari

- Kata "menyebabkan", "memprediksi kenaikan harga", "sistem peringatan dini", atau "penelitian pertama".
- "Kurs naik" (ambigu). Ucapkan "rupiah melemah".
- Menyebut angka tanpa batasnya. "±" untuk "sekitar" juga dihindari, jadi ucapkan "sekitar".
- Menampilkan data mentah PIHPS atau halaman Riwayat eksekusi (alat pengembang).
