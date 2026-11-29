# Hasil validasi prospektif

Satu entri per putaran yang **benar-benar dijalankan**, terbaru di atas. Aturan dan prosedur: [FORWARD_VALIDATION_PROTOCOL.md](FORWARD_VALIDATION_PROTOCOL.md).
Angka di sini adalah evaluasi prospektif pada origin mingguan yang tumpang tindih, deskriptif, dan tidak digabung dengan test 2024+.

## Ringkasan status per keluarga

| Keluarga | Pembanding | h 4 | h 8 | Diperbarui |
|---|---|---|---|---|
| D-152 `IW_NAT` | base (C1-tuned) | interim (1/4 origin): KONSISTEN, Δ macro F1 +0,021 | interim (1/8 origin): KONSISTEN, Δ +0,001 | 2026-11-29 |
| D-158 `FR_REF`, `FR_CITY` | base | interim (1/4): `FR_REF` KONSISTEN +0,035; `FR_CITY` KONSISTEN +0,060 | interim (1/8): `FR_REF` KONSISTEN +0,016; `FR_CITY` TIDAK_TERBUKTI −0,005 | 2026-11-29 |
| D-164 K4-E80 | B-C1t, B-CLIMS | interim (1/4): NOT_PROVEN, ΔAP −0,091 | interim (1/8): NOT_PROVEN, ΔAP −0,069 | 2026-11-29 |
| C1-tuned (`base`) | – (deskriptif, tanpa aturan beku) | macro F1 0,672; akurasi 0,672 vs kelas mayoritas 0,570 | macro F1 0,635; akurasi 0,644 vs 0,525 | 2026-11-29 |

Belum ada GAGAL_MAJU / FAILED_FORWARD dan belum ada INTEGRITY_FAILED. Semua penanda di atas interim (1 origin per horizon), bukan
konfirmasi. Keputusan final h 4 di E2 (2026-12-20), h 8 di E3 (2027-01-17).

---

## Putaran E1 — 2026-11-29 (snapshot s.d. 2026-11-27; interim)

**STATUS:** COMPLETE (interim, 1 origin per horizon)

**SUMMARY:**
- Origin bertarget sesuai jadwal §1: h 4 = 2026-10-26 dan h 8 = 2026-09-28, keduanya dengan minggu target 2026-11-23..27.
- Langkah yang dijalankan: integritas, unduh snapshot penuh, kelengkapan minggu target, revisi historis, lalu `a_forward_eval.py`,
  `fw_eval.py`, dan `k4_forward_eval.py`. Tidak ada prediksi yang dibuat ulang. Aturan, label, dan evaluator tidak diubah.
- Rincian per komoditas, per origin, dan confusion matrix untuk D-152/D-158 tidak dibuat, karena tidak ada skrip deskriptif yang dibekukan
  sebelum E1 (PV-3). Rincian per komoditas K4 berasal dari evaluator beku K4.

**EVIDENCE:**
- Integritas: [`hasil/integrity_2026-11-29.json`](hasil/integrity_2026-11-29.json), dijalankan dengan `python -X utf8` sebelum unduhan.
  Semua pemeriksaan wajib lolos: sha256 prediksi D-152/D-158/D-164 = manifest = commit beku, dan evaluator beku sama dengan HEAD.
- Snapshot: `data/raw/bi_pihps/forward/pihps_pasar_tradisional_harian_2017-2026_retrieved_2026-11-29.zip`
  - sha256 `24b079be6c36847234e61e8212523148f79b3c21ec75badde3a58c9b9382baa5`, 1,8 MB, rentang 2017-03-01..2026-11-27.
  - Unduhan mulai 2026-11-29 02.47 WIB, `retrieved_at` 2026-11-28T20:16:11Z (03.16 WIB). Keduanya sesudah batas Minggu 00.00 WIB.
  - 3.978 permintaan, 0 galat (`ERRORS.json` kosong).
  - Tidak di-track git (`data/raw/*`) dan tidak didaftarkan di `configs/sources.yaml`.
- Kelengkapan & revisi: [`hasil/snapshot_check_2026-11-27.json`](hasil/snapshot_check_2026-11-27.json) dari
  [`scripts/snapshot_check.py`](scripts/snapshot_check.py). Skrip ini ditulis 2026-11-29 saat unduhan berjalan dan hanya membaca cakupan
  tanggal serta harga, tanpa label. Sebelum dipakai, skrip diuji pada snapshot beku vs dirinya sendiri (0 revisi).
- Keluaran evaluator (tidak diubah sesudah ditulis):
  - [`a_forward_eval_2026-11-27_metrics.csv`](../jalur_a_macro_f1/hasil/a_forward_eval_2026-11-27_metrics.csv) dan
    [`_paired.csv`](../jalur_a_macro_f1/hasil/a_forward_eval_2026-11-27_paired.csv)
  - [`forward_eval_metrics_2026-11-27.csv`](../20261125_iw_validasi/hasil/forward_eval_metrics_2026-11-27.csv) dan
    [`forward_eval_paired_2026-11-27.csv`](../20261125_iw_validasi/hasil/forward_eval_paired_2026-11-27.csv)
  - `hasil/k4_forward_eval_2026-11-27_{ranking,probability,paired,per_commodity,per_origin}.csv` dan
    [`k4_forward_eval_2026-11-27_decision.json`](hasil/k4_forward_eval_2026-11-27_decision.json)

**VERIFICATION:**
- Kelengkapan minggu target, dalam seri provinsi × komoditas dari 340: Senin–Jumat terisi 328 / 328 / 328 / 338 / 328. Median 8 minggu
  sebelumnya pada hari yang sama: 338.
  - Seri kosong: Kepulauan Riau pada Senin, Selasa, dan Jumat (juga kosong 16 dan 19 Nov), serta Kalimantan Barat pada Rabu.
  - Aceh dan Sumatera Barat memang tanpa cabai rawit sepanjang periode (seri tidak layak).
  - Jumat tidak kosong massal, jadi putaran tidak ditunda.
- Revisi historis 2017-03-29..2026-11-18:
  - Varian representatif: 800.642 harga identik, 0 berubah, 0 hilang, 0 baru.
  - Semua 31 item: 2.451.168 harga identik. Tidak ada revisi di minggu origin maju.
- Hash prediksi dan evaluator diverifikasi oleh evaluator sendiri (tidak berhenti). K4 tidak mencetak catatan beda ujung baris.
- Cek silang `base` D-152 = D-158: 4.056 baris, maks |Δ p_up| 0. Macro F1 `base` sama di `a_forward_eval` dan `fw_eval` (0,6723 / 0,6348).

Metrik D-152 / D-158 (1 origin; n = baris dengan y ≠ 0):

| h | Model | macro F1 | MCC | ROC-AUC | Brier | ECE | Porsi naik aktual / prediksi | macro F1 kuintil kecil | n |
|---|---|---|---|---|---|---|---|---|---|
| 4 | base | 0,672 | 0,383 | 0,765 | 0,213 | 0,134 | 0,430 / 0,595 | 0,474 | 284 |
| 4 | `IW_NAT` | 0,694 | 0,420 | 0,783 | 0,203 | 0,120 | 0,430 / 0,581 | 0,524 | 284 |
| 4 | `FR_REF` | 0,708 | 0,446 | 0,785 | 0,200 | 0,113 | 0,430 / 0,574 | 0,538 | 284 |
| 4 | `FR_CITY` | 0,732 | 0,478 | 0,793 | 0,192 | 0,102 | 0,430 / 0,528 | 0,524 | 284 |
| 8 | base | 0,635 | 0,327 | 0,755 | 0,225 | 0,166 | 0,475 / 0,680 | 0,459 | 303 |
| 8 | `IW_NAT` | 0,635 | 0,362 | 0,776 | 0,224 | 0,185 | 0,475 / 0,726 | 0,398 | 303 |
| 8 | `FR_REF` | 0,651 | 0,385 | 0,788 | 0,218 | 0,171 | 0,475 / 0,713 | 0,398 | 303 |
| 8 | `FR_CITY` | 0,630 | 0,344 | 0,786 | 0,221 | 0,186 | 0,475 / 0,720 | 0,429 | 303 |

Selisih vs base (interval bootstrap kluster provinsi, 34 kluster; deskriptif):

| h | Kandidat | Δ macro F1 | Δ ROC-AUC | Δ Brier | Porsi prediksi berubah | Penanda beku |
|---|---|---|---|---|---|---|
| 4 | `IW_NAT` | +0,021 (−0,010..0,052) | +0,018 (0,000..0,035) | −0,010 (−0,016..−0,003) | 0,070 | KONSISTEN |
| 4 | `FR_REF` | +0,035 (0,004..0,068) | +0,021 (0,004..0,038) | −0,013 (−0,019..−0,007) | 0,070 | KONSISTEN |
| 4 | `FR_CITY` | +0,060 (0,015..0,104) | +0,028 (0,009..0,047) | −0,021 (−0,028..−0,013) | 0,116 | KONSISTEN |
| 8 | `IW_NAT` | +0,001 (−0,035..0,034) | +0,021 (0,002..0,038) | −0,001 (−0,007..0,005) | 0,073 | KONSISTEN |
| 8 | `FR_REF` | +0,016 (−0,014..0,047) | +0,033 (0,014..0,051) | −0,007 (−0,013..−0,001) | 0,079 | KONSISTEN |
| 8 | `FR_CITY` | −0,005 (−0,034..0,023) | +0,030 (0,014..0,046) | −0,004 (−0,009..0,002) | 0,073 | TIDAK_TERBUKTI |

- Bootstrap blok origin `fw_eval` (D-152): dengan 1 origin interval runtuh ke titik (+0,021 / +0,001), ditandai `descriptive_only`.
- Interval kluster provinsi hanya menggambarkan variasi antarprovinsi pada satu minggu target, bukan ketidakpastian antarwaktu.
- C1-tuned (deskriptif): akurasi 0,672 vs kelas mayoritas (turun) 0,570 pada h 4, dan 0,644 vs 0,525 pada h 8. Nilai test historis 0,677 /
  0,680 hanya acuan skala, bukan pembanding. Base memprediksi naik pada 60% / 68% baris, sedangkan yang benar-benar naik 43% / 48%. Bias
  naik yang sama dengan drift komoditas diatur 2024+ (D-148) juga muncul di origin ini.

K4 (1 origin; n = 338 baris, termasuk y = 0; semua target lengkap teramati, jadi universe "all" = "observed_only"):

| h | Skor | AP | ROC-AUC | Presisi@2 | Recall@2 | Kasus positif |
|---|---|---|---|---|---|---|
| 4 | K4-E80 | 0,117 | 0,768 | 0,088 | 0,46 | 13 |
| 4 | B-C1t | 0,208 | 0,788 | 0,088 | 0,46 | 13 |
| 4 | B-CLIM | 0,123 | 0,831 | 0,147 | 0,77 | 13 |
| 4 | B-CLIMS | 0,055 | 0,566 | 0,015 | 0,08 | 13 |
| 8 | K4-E80 | 0,066 | 0,753 | 0,059 | 0,40 | 10 |
| 8 | B-C1t | 0,135 | 0,752 | 0,103 | 0,70 | 10 |
| 8 | B-CLIM | 0,073 | 0,787 | 0,074 | 0,50 | 10 |
| 8 | B-CLIMS | 0,034 | 0,487 | 0,000 | 0,00 | 10 |

- ΔAP K4-E80 − B-C1t: −0,091 (−0,264..−0,007) pada h 4 dan −0,069 (−0,283..0,010) pada h 8. Keduanya di atas ambang gagal −0,14.
- ΔAP K4-E80 − B-CLIMS: +0,062 (0,025..0,161) dan +0,032 (0,007..0,094).
- Laju dasar komoditas (B-CLIM) memberi AP sedikit di atas K4-E80 di kedua horizon pada origin ini. Ini konsisten dengan catatan D-164
  bahwa pembanding laju-dasar komoditas wajib dilaporkan.
- Peluang: laju kejadian 3,8% / 3,0%, sedangkan rerata peluang K4-E80 terkalibrasi 10,3% / 12,3%. Brier skill vs B-CLIM −0,007 / −0,085,
  dan semua skor peluang berada di bawah klimatologi pada origin ini. ECE K4-E80 terkalibrasi 0,065 / 0,093.
- Kasus positif terkumpul di gula pasir (6 / 4) dan beras (4 / 4), keduanya komoditas diatur. AP per komoditas berderau (0–6 kasus).

Konteks historis (ditambahkan 2026-11-29 sesudah evaluasi; deskriptif, bukan aturan keputusan): letak E1 di antara origin periode uji 2024+
(37 origin h 4, 36 origin h 8), dari [`scripts/historical_context.py`](scripts/historical_context.py) →
[`hasil/historical_context_2026-11-27.csv`](hasil/historical_context_2026-11-27.csv).

| h | Ukuran | E1 | Uji 2024+ p10 / median / p90 | Persentil E1 |
|---|---|---|---|---|
| 4 | macro F1 C1-tuned | 0,672 | 0,545 / 0,623 / 0,769 | 0,70 |
| 4 | bias naik C1-tuned (porsi prediksi naik − aktual) | +0,166 | −0,145 / +0,040 / +0,217 | 0,86 |
| 4 | ΔAP K4-E80 − C1-tuned | −0,091 | −0,079 / +0,011 / +0,196 | 0,08 |
| 4 | laju kenaikan material | 0,038 | 0,024 / 0,077 / 0,187 | 0,19 |
| 8 | macro F1 C1-tuned | 0,635 | 0,543 / 0,643 / 0,715 | 0,47 |
| 8 | bias naik C1-tuned | +0,205 | −0,175 / +0,069 / +0,254 | 0,81 |
| 8 | ΔAP K4-E80 − C1-tuned | −0,069 | −0,116 / +0,024 / +0,161 | 0,14 |
| 8 | laju kenaikan material | 0,030 | 0,013 / 0,080 / 0,166 | 0,17 |

- C1-tuned berada dalam rentang biasa. Bias naik di ekor atas tetapi bukan hal baru: 16% / 28% origin uji punya bias ≥ +0,15 (drift
  komoditas diatur 2024+, D-148; perbaikan fitur kebijakan dan kalibrasi temporal tidak lolos dev, D-148/D-149).
- K4-E80 di ekor bawah tetapi belum di luar sejarah: 5% / 8% origin uji punya ΔAP < −0,14. Pada origin uji yang sama sepinya (laju ≤ 6%,
  17 / 15 origin), K4 tidak sistematis kalah (median ΔAP +0,009 / +0,021). Yang informatif adalah apakah E2 kembali di ekor bawah.
- Tidak ada temuan yang menuntut perubahan model, ambang, atau evaluator (dan protokol §3.7 melarangnya).

Bukti tambahan U110 (jendela revisi): snapshot beku diambil 2026-11-18T17:54:58Z (2026-11-19 00.54 WIB, `MANIFEST.csv`), sekitar 12 jam
sesudah harga 18 Nov terbit pukul 13.00 WIB. Di snapshot E1 harga 17 dan 18 Nov identik (1.032 dan 1.034 harga semua item, 0 berubah, 0
terisi belakangan; `snapshot_check_2026-11-27.json`). Ini satu pengamatan: harga yang masih berada dalam jendela "sampai dengan hari
berikutnya" tidak direvisi. Aturan konservatif `available_at` Minggu 00.00 (D-155) tidak diubah.

**DECISION:** Penanda interim (n origin = 1):
- D-152 `IW_NAT`: KONSISTEN pada h 4 dan h 8.
- D-158: `FR_REF` KONSISTEN pada h 4 dan h 8; `FR_CITY` KONSISTEN pada h 4, TIDAK_TERBUKTI pada h 8.
- K4-E80: NOT_PROVEN pada h 4 dan h 8.

Tidak ada GAGAL_MAJU / FAILED_FORWARD dan tidak ada INTEGRITY_FAILED. KONSISTEN berarti tidak bertentangan dengan keuntungan test, bukan
konfirmasi (§4). Status operasional K4 tetap BLOCKED (U109).

**BLOCKERS:** tidak ada. PV-9 (pengamatan revisi H+1) belum selesai: snapshot ini diunduh hari Minggu dan tidak ada unduhan Sabtu.
Revisi harga minggu 23–27 Nov sesudah hari Minggu dapat diamati di E2 dengan membandingkan tanggal tersebut di snapshot E2 vs E1
(perbandingan harga saja, tanpa label). Sebelum unduhan E2: commit `scripts/snapshot_check.py` dan `scripts/historical_context.py`
(PV-10). Jangan menjalankan ulang `integrity_check.py` pada hari putaran sesudah unduhan dimulai, karena berkas `integrity_<tanggal>.json`
hari itu akan tertimpa (PV-11).

**NEXT ACTION:** putaran opsional mingguan 2026-12-06 / 12-13; E2 Minggu **2026-12-20** (semua origin h 4 lengkap, keputusan final h 4);
E3 Minggu **2027-01-17** (keputusan final h 8).

## Putaran 0b — 2026-11-27 10.20 WIB (pembekuan evaluator K4; tanpa evaluasi)

**STATUS:** PARTIAL (evaluator beku dan teruji; commit menunggu Danen)

**SUMMARY:**
- Versi beku K4 sudah di-commit (`044873c`, 09.53 WIB).
- Aturan maju K4 disetujui (D-167). `scripts/k4_forward_eval.py` sudah ditulis dan diuji, lalu hash-nya dibekukan.

**EVIDENCE:**
- [`hasil/pv_protocol_sha256.txt`](hasil/pv_protocol_sha256.txt), frozen_at 2026-11-27 03.22 UTC.
- `integrity_check.py`: D-152/D-158/D-164 lolos. Kegagalan yang tersisa hanya tiga berkas beku baru yang belum di-commit.

**VERIFICATION:**
- `--selftest` lolos.
- `--check-test` (baca-saja, origin test historis):
  - y panel = `fw_eval.labels`: 315.520/315.520 baris.
  - z_e80 / z_a80 = pipeline K4: 24.616/24.616.
  - AP/ROC-AUC/presisi@K1–3/V2-setara = `k4_test_ranking.csv` (≤ 5e-6).
- Toleransi ujung baris: salinan CRLF diterima, salinan dengan satu digit diubah ditolak.
- Jalan penuh pada snapshot 2026-11-18: 0 origin lengkap → ditunda.

**DECISION:** Belum ada keputusan validasi.

**BLOCKERS:** tidak ada dari sisi pembekuan: PV-2b di-commit `8c7677a` (2026-11-27 10.28 WIB), `integrity_check.py` keluar 0
(18.20 WIB, dijalankan dengan `python -X utf8`). Snapshot paling cepat 2026-11-29.

**NEXT ACTION:** E1 pada 2026-11-29.

## Putaran 0 — 2026-11-27 (audit pra-target; tanpa evaluasi)

**STATUS:** BLOCKED (tidak ada evaluasi; belum ada target lengkap)

**SUMMARY:**
- Integritas ketiga pembekuan diaudit, evaluator beku diuji, dan mekanisme unduh PIHPS eceran diuji pada jendela yang tidak memuat target.
- Tidak ada label maju yang dihitung atau dilihat.
- Snapshot yang ada berakhir 2026-11-18. Target pertama membutuhkan data s.d. Jumat 2026-11-27 (`a_forward_audit.json`: 0 target siap).

**EVIDENCE:**
- [`hasil/integrity_2026-11-27.json`](hasil/integrity_2026-11-27.json):
  - D-152 `28651b2b…` = manifest = HEAD `ca53742` (CRLF).
  - D-158 `7586eaed…` = manifest = HEAD `ec6dd19` (CRLF).
  - K4 `eb1f10db…` = manifest, tetapi ≠ HEAD `3095ae0` (`1b5c84cb…`), dan manifest tidak di-track.
- Evaluator:
  - `fw_eval.py` `1949795c…` = manifest D-152.
  - `a_forward_eval.py` `e7e69221…` dan `fw_common.py` `46c72d83…` = `a_protocol_sha256.txt`.
- [`hasil/compat_pihps_pt1_2026-11-27.json`](hasil/compat_pihps_pt1_2026-11-27.json): 19.103 / 19.103 harga identik pada 2026-09-01..11-18,
  zip uji `cbc59e29…`.

**VERIFICATION:**
- `fw_eval.py --selftest`: 156.400 / 155.040 baris, 0 beda dari `y_4`/`y_8` resmi.
- `pytest docs/audit/jalur_a_macro_f1/tests/test_forward_eval.py`: 7 lolos.
- Rekonstruksi pembekuan K4 di memori: sha256 = berkas beku.

**DECISION:** Belum ada keputusan validasi (BLOCKED, menunggu target). Tidak ada INTEGRITY_FAILED: isi semua berkas beku terbukti sesuai
manifest. Kekurangan K4 adalah bukti waktu (commit), bukan isi.

**BLOCKERS:**
1. Commit versi beku K4 + manifest (`[HUMAN]`).
2. Persetujuan dan pembekuan evaluator + aturan maju K4 (protokol §5).
3. Snapshot yang memuat 2026-11-27, paling cepat Minggu 2026-11-29.

**NEXT ACTION:**
1. Danen commit K4 dan memutuskan draf §5 sebelum 2026-11-29.
2. Putaran E1 pada **2026-11-29** (origin 10-26 h 4 dan 09-28 h 8).

<!-- Template putaran berikutnya:
## Putaran E<n> — YYYY-MM-DD (snapshot s.d. YYYY-MM-DD)
**STATUS:** COMPLETE / PARTIAL / BLOCKED / FAILED
**SUMMARY:** origin bertarget per horizon; apa yang dijalankan.
**EVIDENCE:** sha256 snapshot + retrieved_at + galat; integrity_<tgl>.json; berkas a_forward_eval_<tgl>_{metrics,paired}.csv; revisi historis.
**VERIFICATION:** integrity exit 0; kelengkapan Jumat; cek silang base D-152 = D-158.
Tabel metrik per horizon × model: macro F1, F1/presisi/recall naik & turun, MCC, ROC-AUC, Brier, ECE, porsi naik aktual/prediksi, macro F1 kuintil kecil, n, n_origin.
Tabel selisih vs base: Δ macro F1 (interval kluster provinsi; interval blok origin fw_eval), Δ AUC, Δ Brier, flip_share, penanda beku.
Analisis galat: per komoditas, per origin (origin 2026-11-16 terpisah), confusion matrix (deskriptif).
**DECISION:** penanda beku per keluarga × horizon (interim / final).
**BLOCKERS:** ...
**NEXT ACTION:** ... (tanggal)
-->
