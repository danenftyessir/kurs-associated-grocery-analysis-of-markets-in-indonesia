# Tanggapan feedback juri pada makalah (2026-11-29, D-181)

Catatan bertanggal (Danen, dengan agent). Danen memberi penilaian gaya juri pada makalah versi Google Docs
(`Template_Makalah_Data_Mining_INDONERIS_2026.docx`): keaslian 17/20, kebaruan dataset 13/15, ketepatan metode 7/10, manfaat 15/20,
lima perhatian (4.1–4.5), dan 12 pertanyaan juri. Permintaan: tambahkan grafik jaringan eksposur di Bab 3.3 dan perbaiki makalah
menurut feedback **tanpa menambah bab atau subbab**. Keputusan Danen dalam sesi: dokumen dibaca lewat editor tanpa mengunduh docx,
gambar disisipkan lewat Chrome, revisi ditulis langsung (bukan mode saran), dan analisis baru boleh ditambahkan sebagai eksplorasi
pasca-praregistrasi (tingkat bukti 3) tanpa mengubah `results/`.

Semua analisis di bawah hanya membaca artefak resmi. Skrip: `scripts/analisis_tambahan.py`, `scripts/penelusuran_pustaka.py`;
keluaran mentah di `hasil/`. Grafik: `docs/paper/scripts/make_figure_eksposur.py` → `docs/paper/figures/jaringan_eksposur.png`.

## 1. Perubahan pada makalah Google Docs

Semua perubahan ditambahkan di belakang kalimat jangkar yang unik lewat Cari & Ganti, sehingga format paragraf asli tetap. Verifikasi
sesudah edit: ke-29 potongan teks baru muncul tepat satu kali, dan Gambar 1–27 masing-masing muncul dua kali (keterangan dan rujukan).

| Lokasi | Perubahan | Poin feedback |
|---|---|---|
| Abstrak | satu kalimat hasil dekomposisi eksploratif | 4.1, pertanyaan pemandu |
| 1.2 Manfaat | manfaat bagi TPID ditandai potensial, aplikasi belum diuji bersama staf TPID | Manfaat, 4.3 |
| Bab 2 pengantar | prosedur penelusuran terstruktur OpenAlex (kueri, jumlah, saringan) | Keaslian (klaim "belum ada") |
| Tabel 3 catatan | kriteria simbol ●/◐/○ dan pernyataan bahwa matriks adalah penilaian tim | Keaslian (transparansi matriks) |
| 2.7 akhir | kebaruan = perumusan masalah dan integrasi, bukan algoritma baru | Keaslian, pertanyaan 1 |
| 3.2 pengantar | lima hal yang tidak didapat dari PIHPS + JISDOR mentah | Kebaruan dataset |
| 3.2.1 | rangkaian harga identik sebagai karakteristik data (FAQ PIHPS, tick Rp50, harga diatur) | Kebaruan dataset 3, pertanyaan 8 |
| 3.2.1 | aturan penyelarasan frekuensi, uji frekuensi bulanan (47/48), uji kebocoran as-of | Kebaruan dataset 2 |
| 3.3 pengantar + **Gambar 8** | jaringan eksposur (grafik baru) dan perannya di setiap task; Gambar 8–26 lama dinomori ulang 9–27 | permintaan Danen |
| 3.3.1 | alasan proyeksi lokal dibanding ARDL/NARDL dan VAR | pertanyaan 2 |
| 3.3.2 | cara plasebo clustering dibentuk (pergeseran sama untuk semua provinsi, seluruh pipeline diulang) | Metode masalah 2, pertanyaan 4 |
| 3.3.4 | semua pilihan data di dalam origin; DM pada rerata per origin, HAC untuk tumpang tindih | Metode masalah 3, pertanyaan 6 |
| 3.3.5 | jejak pengerjaan tim yang dapat diperiksa di paket | Keaslian (bukti karya tim) |
| 4.3 | studi peristiwa: 19 dari 360 sel teramati (5,3%), bukan 4,9% dari 390 | 4.5 |
| 4.4 | kepekaan linkage/jarak/normalisasi clustering | Metode masalah 2, pertanyaan 3 |
| 4.7 | kestabilan terhadap data baru; prediksi maju belum menjadi bukti | 4.4, pertanyaan 12 |
| 4.8 | "delapan" → "sembilan" halaman hasil; tiga tingkat reproduksi, gladi folder kosong | 4.5, pertanyaan 10 |
| 5.3 | mekanisme tanda negatif daging ayam (per episode, Tier 1, jalur pakan) | Metode masalah 4, pertanyaan 9 |
| 5.3 | dekomposisi varians komoditas, provinsi, interaksi terhadap plasebo | 4.1 |
| 5.5 | bacaan berdampingan resmi vs terkalibrasi; alasan interval resmi tetap utama; blok 13 minggu | Metode masalah 1, 4.2 |
| 5.7 | Rp89 bukan ambang intervensi; tiga tingkat manfaat | Manfaat, 4.3, pertanyaan 7 & 11 |
| 3.1 + Tabel 26 | rincian 35 vs 39 artefak dan keadaan lineage akhir | 4.5 |
| 6.1 (RQ2) | hasil dekomposisi eksploratif | 4.1 |
| Tabel 28 | uji kegunaan bersama TPID (jangka pendek); dekomposisi hierarkis (jangka menengah) | 4.3 |

Tidak diubah: struktur bab dan subbab, semua angka hasil resmi, `results/`, dan makalah LaTeX lokal (`kagami_makalah.tex`).

## 2. Dekomposisi varians respons provinsi (eksploratif)

Catatan kemudian (2026-11-29, D-182): bagian ini digantikan dekomposisi berbobot presisi atas 10 komoditas tanpa pemilihan subset
(`docs/audit/20261129_perbaikan_metode/RESULTS.md` §P1). Tabel di bawah dipertahankan sebagai jejak.

Respons provinsi B_ir = β_i (nasional) + δ_ir (deviasi mentah, `profiles`, driver e) dipecah dua arah menjadi komponen komoditas
(rerata kuadrat efek komoditas), provinsi (rerata deviasi lintas komoditas), dan interaksi. Setiap komponen dibandingkan dengan nilainya
pada 499 replikasi `placebo_stats` (derau estimasi di bawah null). `excess` = teramati − rerata plasebo; porsi = excess / Σ excess.

| h | Himpunan | Komponen | Teramati | Rerata plasebo | Rasio | p plasebo | Porsi excess |
|---|---|---|---|---|---|---|---|
| 4 | 6 komoditas presisi | komoditas | 0,305 | 0,056 | 5,47 | 0,002 | 71% |
| 4 | 6 komoditas presisi | provinsi | 0,033 | 0,017 | 1,95 | 0,052 | 5% |
| 4 | 6 komoditas presisi | interaksi | 0,152 | 0,065 | 2,34 | 0,004 | 25% |
| 8 | 6 komoditas presisi | komoditas | 0,509 | 0,091 | 5,58 | 0,002 | 75% |
| 8 | 6 komoditas presisi | provinsi | 0,054 | 0,022 | 2,39 | 0,024 | 6% |
| 8 | 6 komoditas presisi | interaksi | 0,190 | 0,082 | 2,31 | 0,012 | 19% |
| 12 | 6 komoditas presisi | semua | | | 0,84–1,23 | ≥ 0,31 | – |
| 4/8/12 | 10 komoditas | semua | | | | ≥ 0,08 | tidak ada yang > p95 plasebo |

Enam komoditas presisi = beras, gula, daging sapi, daging ayam, telur, minyak goreng (tanpa cabai dan bawang). Pemilihan ini dibuat
sesudah lebar interval terlihat, sehingga hasilnya eksploratif. Bacaan: variasi di atas plasebo terutama antarkomoditas; lokasi
berperan sebagai perbedaan khusus per komoditas (interaksi), bukan tipe provinsi umum. Konsisten dengan k = 1 dan H0-Het yang hanya
ditolak untuk telur dan daging ayam. Data lengkap: `hasil/dekomposisi_varians.csv`.

## 3. Kepekaan pemilihan k (eksploratif)

Catatan kemudian (2026-11-29, D-182): diperluas menjadi 15 varian (+ normalisasi skala derau) dengan koreksi Holm, masuk pipeline
(`docs/audit/20261129_perbaikan_metode/RESULTS.md` §P3).

Matriks fitur dan 499 matriks plasebo dibangun dengan fungsi resmi (`feature_matrix`, `replicate_feature_matrices`); ambang p95 dihitung
ulang dengan prosedur yang sama untuk setiap varian. Varian resmi (Ward, Euclidean, z-score) mereplikasi `cluster_selection` persis.

| Normalisasi | Linkage | Jarak | k terbaik | Silhouette maks | p95 plasebo | p plasebo | Lolos |
|---|---|---|---|---|---|---|---|
| z-score | Ward | Euclidean | 3 | 0,184 | 0,196 | 0,078 | tidak (resmi) |
| z-score | average | Euclidean | 3 | 0,174 | 0,282 | 0,704 | tidak |
| z-score | complete | Euclidean | 3 | 0,160 | 0,235 | 0,282 | tidak |
| z-score | average | kosinus | 2 | 0,269 | 0,299 | 0,192 | tidak |
| z-score | complete | kosinus | 6 | 0,258 | 0,288 | 0,146 | tidak |
| satuan respons | Ward | Euclidean | 2 | 0,446 | 0,490 | 0,128 | tidak |
| satuan respons | average | Euclidean | 2 | 0,446 | 0,512 | 0,144 | tidak |
| satuan respons | complete | Euclidean | 2 | 0,446 | 0,486 | 0,106 | tidak |
| satuan respons | average | kosinus | 2 | 0,725 | 0,698 | 0,026 | ya (Bonferroni ×10 = 0,26) |
| satuan respons | complete | kosinus | 2 | 0,690 | 0,694 | 0,064 | tidak |

Varian yang lolos memisahkan 6 provinsi (Kepulauan Riau, Sulawesi Utara, Sulawesi Tenggara, Maluku, Maluku Utara, Papua) dari 28;
fitur bervariansi terbesar dalam satuan asli adalah R4/R8 daging ayam, jadi pemisahan ini adalah pola deviasi daging ayam yang sudah
dilaporkan (deviasi lolos BH global), bukan tipe kepekaan lintas komoditas. Data: `hasil/kepekaan_clustering.csv`.

## 4. Interval resmi vs terkalibrasi plasebo (48 sel nasional, e & w, h 4/8/12)

| Status | Jumlah | Sel |
|---|---|---|
| tidak memuat nol di kedua metode | 3 | daging ayam e h4; minyak goreng w h4, w h12 |
| hanya terkalibrasi | 4 | daging ayam e h8 (q 0,058); gula e h4 (q 0,024, tidak tahan Tier 1); minyak goreng w h8 (q 0,024); telur w h8 (q 0,19) |
| hanya resmi | 0 | – |
| tidak keduanya | 41 | – |

Data: `hasil/resmi_vs_terkalibrasi.csv` (dari `national_calibrated`).

## 5. Daging ayam

Studi peristiwa nasional h = 8 (`events`): penurunan di luar rentang plasebo pada episode 3 (Juli–Oktober 2018, −0,161 log, p 0,008) dan
episode 4 (Maret–Mei 2020, −0,125 log, p 0,024); episode 1 (Maret 2018) naik di luar rentang (+0,123, p 0,04); sembilan episode lain di
dalam rentang; episode 13 belum teramati. Tier 1 β_e(8) (baseline −1,67): L = 2 −1,67, L = 8 −1,28 (−2,19..−0,38), sebelum April 2021
−1,71 (−2,81..−0,60), sesudah −0,97 (−2,32..0,37), tanpa Mar–Jun 2020 & Brent ekstrem −0,96 (−2,05..0,14), bulanan −0,60 (−1,33..0,13);
Tier 2 varian pakan dan observasi terakhir −1,57..−1,79 (interval tidak memuat nol), outcome Bapanas bulanan −0,38 (−1,72..0,96).
Data: `hasil/daging_ayam.json`.

## 6. Penelusuran pustaka terstruktur

OpenAlex (api.openalex.org), 29 November 2026, terbit ≥ 2010, 200 hasil teratas per kueri menurut relevansi. Kueri:

1. exchange rate pass-through food prices Indonesia
2. exchange rate pass-through retail food prices province
3. rupiah depreciation food prices regional Indonesia
4. local projections food prices exchange rate
5. heterogeneous exchange rate pass-through commodities regions
6. clustering provinces Indonesia food prices
7. food price forecasting Indonesia machine learning
8. pass-through nilai tukar harga pangan (142 hasil)
9. nilai tukar rupiah harga pangan provinsi
10. harga pangan strategis PIHPS

Hasil: 1.942 rekaman, 1.822 unik. Saring otomatis judul + abstrak (kurs ∧ pangan/komoditas ∧ Indonesia/wilayah): 241. Saring judul
(kurs/pass-through ∧ harga/pangan, tanpa "nilai tukar petani/nelayan", saham, ekspor): 43, ditelaah dengan abstraknya. Hanya 6 dari 43
menyebut provinsi/daerah di abstrak, dan semuanya bukan respons harga eceran per komoditas × provinsi terhadap kurs (kemiskinan 4 negara
ASEAN, inflasi Jawa Barat, UMKM, nilai tukar petani, Bangladesh, rumah tangga Balikpapan). Studi nasional terdekat yang baru ditemukan:
dampak kurs pada stabilitas harga komoditas impor (2025), harga beras dan kurs (2024), guncangan kurs dan ketahanan pangan VECM (2026),
semuanya agregat nasional. Daftar 43 judul dan DOI: `hasil/penelusuran_saring_judul.json`; semua rekaman: `hasil/penelusuran_openalex.json`.

Batas: satu basis data (OpenAlex), saring otomatis berbasis kata kunci, telaah judul dan abstrak oleh satu penelaah; bukan tinjauan
sistematis PRISMA. Makalah tetap menyebut kajiannya tematik.

## 7. Audit angka

- Studi peristiwa: 390 sel nasional (10 × 13 episode × h 4/8/12), 360 dengan hasil teramati, 19 dengan p plasebo < 0,05 → 5,3%
  (makalah lama 4,9% memakai penyebut 390).
- Reproduksi: run 24 November = 35 artefak (17 identik byte, 16 selisih ≤ 3,5e-11, checksums beda `recorded_at`, findings manual).
  Registri kini 39; empat ditambahkan sesudahnya (`direction_preds`, `direction_tuned_preds`, `deep_preds`, `province_calibrated`).
  `tracking.store.artifact_sync` 2026-11-29: 32 sinkron sha256 dengan run eksekusi terakhir, 5 Task 1 hanya dievaluasi, checksums tidak
  sinkron (waktu pencatatan), findings tanpa log.
- App: router `app/Home.py` berisi 9 halaman hasil + 2 lampiran (makalah lama menulis delapan).
- Tabel 13–16 makalah cocok dengan `profiles`, `heterogeneity`, `asymmetry`, `forecast_eval`.
