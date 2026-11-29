# Protokol perbaikan metode pasca-feedback juri (dibekukan sebelum run, 2026-11-29)

Ditulis sebelum kode dijalankan pada data asli. Semua analisis eksploratif (tingkat bukti 3), tidak mengganti uji praregistrasi,
tidak mengubah artefak resmi yang sudah ada. Hasil dilaporkan apa pun arahnya. Sidik jari sha256 berkas ini dicatat di `RESULTS.md`.

Alasan: dua analisis D-181 punya kelemahan yang bisa diperbaiki secara berprinsip. (a) Dekomposisi varians memakai rerata kuadrat
tanpa bobot, sehingga derau cabai dan bawang menutupi semua komponen, lalu enam komoditas dipilih sesudah lebar interval terlihat
(pasca-hoc). (b) Bootstrap blok 13 minggu lebih pendek dari jendela estimator dan blok yang lebih panjang belum pernah diuji. Selain itu
kepekaan clustering belum mencakup normalisasi berbasis derau. Yang TIDAK dilakukan: mengganti normalisasi, linkage, atau interval resmi
dengan varian yang kebetulan lolos.

## P1. Dekomposisi varians hierarkis berbobot presisi (10 komoditas, menggantikan pilihan 6 komoditas)

- Data: `profiles` (driver e, h 4/8/12): β̂ nasional 10 komoditas; deviasi provinsi mentah δ̂ (`shrunk = False`), 337 sel.
- Varians derau per sel = varians estimasi lintas replikasi `placebo_stats` untuk sel itu (semua replikasi yang tersedia).
- σ²_komoditas = τ² REML antar 10 β̂ nasional dengan varians derau di atas (`stats.meta.reml_tau2`).
- σ²_provinsi dan σ²_interaksi = REML model acak bersilang pada δ̂ dengan efek tetap komoditas:
  Var(δ̂) = σ²_provinsi·ZZ' + σ²_interaksi·I + diag(derau). Sel yang berderau besar otomatis berbobot kecil.
- Null: estimator yang sama pada replikasi plasebo 0..198 (semua 10 komoditas ada), dengan varians derau yang sama.
- Laporan per h: estimasi, rerata dan p95 plasebo, p = (1 + #plasebo ≥ asli)/(1 + R), excess = max(asli − rerata plasebo, 0),
  porsi excess. Horizon utama h = 8. Komponen disebut terdeteksi bila p < 0,05. Tidak ada pemilihan subset komoditas.

## P2. Kepekaan panjang blok bootstrap

- Blok 13 minggu (resmi; replikasi 0..198 dari `boot_replicates`, sudah diverifikasi identik dengan rerun), 26, dan 52 minggu.
  B = 199 replikasi semua komoditas, RNG sama dengan bootstrap resmi (seed + 1601).
- Sel: β_e dan ω nasional pada h 4/8/12 (48 sel). Estimator = `national_profiles` yang sama dengan Task 1.
- Ukuran: rasio rerata replikasi / estimasi (boot_ratio; median lintas sel), rasio SD bootstrap / SD plasebo per sel (median),
  interval persentil, interval aturan resmi (yang lebih lebar dari ±1,96·SE dan persentil), jumlah sel yang intervalnya tidak memuat nol.
- Interval resmi praregistrasi TIDAK diganti. Panjang blok yang boot_ratio dan rasio SD-nya paling dekat 1 dilaporkan sebagai
  pembacaan kepekaan, bersama daftar klaim yang berubah.

## P3. Kepekaan normalisasi dan linkage clustering

- 3 normalisasi: z-score per kolom (resmi), satuan respons asli, skala derau (setiap kolom dibagi SD kolom itu di matriks plasebo)
  × 5 metode: Ward–Euclidean, average–Euclidean, complete–Euclidean, average–kosinus, complete–kosinus = 15 varian.
- Ambang p95 plasebo dihitung ulang per varian dengan prosedur yang sama (`replicate_feature_matrices`, 499 replikasi).
- p plasebo per varian + koreksi Holm atas 15 varian. Keputusan praregistrasi k = 1 tetap apa pun hasilnya.
