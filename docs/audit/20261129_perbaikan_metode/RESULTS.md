# Perbaikan metode pasca-feedback juri: hasil (2026-11-29, D-182)

Catatan bertanggal (Danen, dengan agent). Danen meminta perbaikan project untuk normalisasi dan bagian yang "tidak lolos" atau bisa
dioptimasi dari analisis D-181. Kami tidak mengganti metode praregistrasi dengan varian yang kebetulan lolos (misalnya clustering
satuan asli + kosinus + average), karena itu p-hacking dan meruntuhkan kontrol null yang menjadi kekuatan makalah. Yang dilakukan:
memperbaiki tiga analisis secara berprinsip, dengan spesifikasi dibekukan sebelum run di `PROTOKOL.md`
(sha256 `534c441c2a5c95b52a2bbeabccb3c81df882dd9bec4caef4327354f3b299ac83`, 2026-11-29 12.05 WIB), lalu melaporkan hasil apa adanya.

Ketiganya kini bagian dari project, tidak hanya skrip audit: fungsi di `src/evaluation/`, perintah CLI, artefak terdaftar (`ship`), tes.

| Perintah | Artefak | Waktu (12 inti) | Log run |
|---|---|---|---|
| `python -m kagami task2 --extras` | `variance_decomposition`, `cluster_sensitivity` | 6,5 menit | `logs/runs/task2-20261129T051105Z-b3bb09.json` |
| `python -m kagami task1 --blocks` | `block_sensitivity` | 3,6 menit | `logs/runs/task1-20261129T051731Z-22dca5.json` |

sha256 artefak: `variance_decomposition` `85d38c21…`, `cluster_sensitivity` `0c02c5d3…`, `block_sensitivity` `b865baa4…`.
Artefak resmi lama (39) tidak berubah.

## P1. Dekomposisi varians berbobot presisi, 10 komoditas

Menggantikan dekomposisi D-181 (rerata kuadrat tanpa bobot, enam komoditas dipilih sesudah lebar interval terlihat). Varians derau tiap
sel = varians estimasi sel itu lintas replikasi plasebo. σ²_komoditas = τ² REML antar β̂_e nasional; σ²_provinsi dan σ²_interaksi = REML
model acak bersilang pada δ̂ provinsi mentah dengan efek tetap komoditas (`heterogeneity.crossed_reml`). Null = estimator sama pada 199
replikasi plasebo yang memuat semua komoditas.

| h | Komponen | σ² asli | Rerata plasebo | p95 plasebo | p plasebo | Porsi excess |
|---|---|---|---|---|---|---|
| 4 | komoditas | 0,170 | 0,005 | 0,028 | 0,005 | 93% |
| 4 | provinsi | 0,0001 | 0,0007 | 0,004 | 0,48 | 0% |
| 4 | interaksi | 0,014 | 0,001 | 0,006 | 0,005 | 7% |
| 8 | komoditas | 0,229 | 0,011 | 0,075 | 0,010 | 96% |
| 8 | provinsi | 0,004 | 0,001 | 0,004 | 0,050 | 1% |
| 8 | interaksi | 0,007 | 0,002 | 0,010 | 0,090 | 2% |
| 12 | komoditas | 0,000 | 0,019 | 0,108 | 1,00 | – |
| 12 | provinsi | 0,001 | 0,001 | 0,004 | 0,27 | – |
| 12 | interaksi | 0,002 | 0,003 | 0,018 | 0,27 | – |

Bacaan: dengan seluruh 10 komoditas dan tanpa pemilihan subset, variasi respons 4 dan 8 minggu di atas plasebo hampir seluruhnya
antarkomoditas. Komponen provinsi umum tidak terdeteksi (h 8 p 0,050, tepat di batas, tidak memenuhi p < 0,05); interaksi terdeteksi pada
h 4 (sejalan dengan heterogenitas telur dan daging ayam). Pada h 12 tidak ada komponen di atas plasebo, sejalan dengan respons nasional
h 12 yang hampir semuanya tidak terdeteksi. Resolusi p = 1/200 karena R = 199.

## P2. Kepekaan panjang blok bootstrap

Blok 13 minggu (resmi, replikasi 0..198 `boot_replicates`; rerun dengan RNG sama identik sampai 1,6e-12), 26, dan 52 minggu; B = 199.
48 sel nasional (β_e 10 komoditas, ω 6 komoditas, h 4/8/12).

| Blok | Median boot_ratio (semua sel) | h 4 / 8 / 12 | Median SD bootstrap / SD plasebo | Sel interval aturan tidak memuat nol |
|---|---|---|---|---|
| 13 | 0,43 | 0,58 / 0,31 / 0,30 | 1,11 | 3: daging ayam e h4; minyak goreng ω h4, ω h12 |
| 26 | 0,61 | 0,62 / 0,53 / 0,63 | 1,08 | 4: daging ayam e h8; minyak goreng ω h4, h8, h12 |
| 52 | 0,65 | 0,68 / 0,59 / 0,62 | 0,98 | 4: sama dengan blok 26 |

Sel kunci (interval aturan resmi): daging ayam β_e(8) −1,67: blok 13 −2,62..0,14, blok 26 −2,66..−0,09, blok 52 −2,62..−0,08; daging ayam
β_e(4) −1,16: −1,87..−0,01 → −1,96..0,26 → −1,86..0,16; minyak goreng ω(8) 0,21: −0,02..0,36 → 0,06..0,35 → 0,05..0,34; gula β_e(4) 0,69:
memuat nol di ketiga blok.

Bacaan: blok yang lebih panjang dari jendela estimator mengurangi penyusutan replikasi ke nol, tetapi tidak menghapusnya (median 0,65 pada
blok 52; median dipengaruhi sel dengan estimasi mendekati nol: untuk 9 sel dengan |t| > 1,96 mediannya 0,71 / 0,78 / 0,80). Sebaran bootstrap sudah mendekati sebaran sampling di
bawah null di semua blok. Klaim yang tahan pada blok panjang: minyak goreng ω pada h 4, 8, 12 dan daging ayam β_e(8). Daging ayam β_e(4) yang
tepat di batas pada blok 13 tidak bertahan, dan gula β_e(4) (terdeteksi hanya oleh kalibrasi plasebo, tidak tahan Tier 1) tidak didukung.
Interval resmi praregistrasi tetap dipakai sebagai hasil utama; kalibrasi plasebo (ukuran 4,4%, D-168) tetap analisis kepekaan utama.

## P3. Kepekaan normalisasi × linkage clustering

15 varian (z-score, satuan respons, skala derau plasebo × Ward/average/complete-Euclidean, average/complete-kosinus), ambang p95 dari 499
matriks plasebo yang diproses sama, Holm atas 15 varian. Varian resmi (z-score, Ward) = `cluster_selection` (0,184 vs 0,196, p 0,078).

| Normalisasi | Lolos ambang | p plasebo terkecil | Holm terkecil |
|---|---|---|---|
| z-score (resmi) | 0 dari 5 | 0,078 (Ward) | 1,00 |
| satuan respons | 1 dari 5 (average, kosinus: 0,725 vs 0,698) | 0,026 | 0,39 |
| skala derau | 0 dari 5 | 0,20 | 1,00 |

Bacaan: tidak ada varian yang lolos setelah koreksi multiplisitas; normalisasi berbasis derau (yang paling berprinsip karena menimbang
fitur menurut presisinya) tidak menemukan struktur. Varian satuan asli yang lolos tanpa koreksi memisahkan enam provinsi timur karena
deviasi daging ayam (D-181 §3). k = 1 tetap.

## Yang berubah di makalah Google Docs

Abstrak, 4.4 (15 varian, Holm), 5.3 (dekomposisi berbobot 10 komoditas menggantikan versi enam komoditas), 5.5 (kepekaan panjang blok),
6.1 (RQ2), Tabel 24 dan Tabel 28 (sisa risiko dan peta jalan bootstrap). Struktur bab dan angka resmi tidak berubah.
