# Pekerjaan terbuka — validasi prospektif

Isu lokal folder ini (PV-n). Isu proyek tetap di [`docs/OPEN_ISSUES.md`](../../OPEN_ISSUES.md) (U109, U110, U112).

| ID | Pekerjaan | Pemilik | Batas | Status |
|---|---|---|---|---|
| PV-1 | Commit `20261126_k4_risiko_material/hasil/k4_forward_preds.csv` (sha256 `eb1f10db…`, LF) + `k4_forward_manifest.json` apa adanya | Danen (git, `[HUMAN]`) | sebelum unduh snapshot yang memuat 2026-11-27 (≤ 2026-11-29) | 🟢 2026-11-27: commit `044873c` (09.53 WIB); isi = beku |
| PV-2 | Aturan maju K4 (protokol §5) + `scripts/k4_forward_eval.py` | Danen (keputusan) → agent | sama dengan PV-1 | 🟢 2026-11-27: disetujui Danen (D-167); evaluator ditulis, `--selftest` & `--check-test` lolos, hash di `hasil/pv_protocol_sha256.txt` |
| PV-2b | Commit `FORWARD_VALIDATION_PROTOCOL.md`, `scripts/k4_forward_eval.py`, `scripts/integrity_check.py`, `hasil/pv_protocol_sha256.txt` apa adanya. Sesudahnya `integrity_check.py` harus keluar 0 | Danen (git, `[HUMAN]`) | sebelum unduh snapshot yang memuat 2026-11-27 (≤ 2026-11-29) | 🟢 2026-11-27: commit `8c7677a` (10.28 WIB); `python -X utf8 scripts/integrity_check.py` keluar 0 (18.20 WIB). Tanpa `-X utf8`, keluaran ke pipa/berkas di Windows (cp1252) crash saat mencetak "→" (keluar 1) walaupun semua pemeriksaan lolos; skrip beku tidak diubah, instruksi memakai `-X utf8` (D-169) |
| PV-3 | (Opsional) skrip rincian deskriptif D-152/D-158 per komoditas/origin + confusion matrix, mengimpor `fw_eval.labels`/`fw_common` tanpa mengubahnya; beku + commit sebelum E1 | agent, bila diminta | sebelum E1 | 🟡 |
| PV-4 | Hash beku D-152/D-158 = byte CRLF; blob git LF. Evaluasi di checkout Windows ini (`core.autocrlf=true`) atau catat konversi CRLF | Danen | setiap putaran | 🟡 tercatat (INITIAL_AUDIT §2.2) |
| PV-5 | Putaran E1: unduh snapshot penuh ≥ 2026-11-29 00.00 WIB, integritas, revisi historis, `a_forward_eval.py` | agent + Danen (koneksi) | 2026-11-29 | 🟢 2026-11-29: dijalankan (snapshot `24b079be…`, 0 galat, 0 revisi historis); penanda interim di FORWARD_VALIDATION_RESULTS §E1 |
| PV-6 | Putaran E2 (semua h 4 lengkap): keputusan final h 4 | sama | 2026-12-20 | ⬜ |
| PV-7 | Putaran E3 (semua h 8 lengkap): keputusan final h 8 + ringkasan | sama | 2027-01-17 | ⬜ |
| PV-8 | Kirim permintaan data resmi SP2KP, Bapanas Proyeksi Neraca Pangan, Kementan luas tanam/EWS (DATA_ACQUISITION_REPORT §4) | Danen/Abi (`[HUMAN]`) | secepatnya; tidak menghalangi lomba | 🔴 (= U112) |
| PV-9 | U110 jendela revisi: uji kecocokan menunjukkan 0 revisi dalam 79 hari. Pengamatan H+1 langsung masih perlu, mis. unduh hari Sabtu lalu ulang hari Minggu pada putaran E1, dan bandingkan Jumat target | agent (E1) | 2026-11-29 | 🟡 2026-11-27: FAQ PIHPS resmi menyebut revisi "sampai dengan hari berikutnya" (tanpa menyebut hari kalender/hari kerja) → pengamatan E1 tetap perlu untuk data Jumat. 2026-11-29: snapshot E1 diunduh hari Minggu (tanpa unduhan Sabtu), jadi H+1 belum teramati langsung; revisi sesudah Minggu untuk 23–27 Nov dibandingkan di E2 (snapshot E2 vs E1, harga saja). Bukti tidak langsung 2026-11-29: snapshot beku diambil 2026-11-19 00.54 WIB (± 12 jam sesudah harga 18 Nov terbit); harga 17 & 18 Nov identik di snapshot E1 (0 berubah, 0 terisi belakangan) → satu pengamatan tanpa revisi di dalam jendela "hari berikutnya"; D-155 tetap |
| PV-10 | Commit `scripts/snapshot_check.py` (kelengkapan & revisi, tanpa label) dan `scripts/historical_context.py` (letak metrik di antara origin uji 2024+, deskriptif) apa adanya. Keduanya ditulis 2026-11-29 saat/sesudah E1, belum beku | Danen (git, `[HUMAN]`) | sebelum unduhan E2 (2026-12-20) | ⬜ |
| PV-11 | `integrity_check.py` (beku, tidak diubah) menulis `hasil/integrity_<tanggal>.json` dengan mode timpa: menjalankannya ulang pada hari putaran menimpa catatan pra-unduhan | prosedur setiap putaran | setiap putaran | 🟡 2026-11-29: jalankan sekali sebelum unduhan; bila perlu cek ulang, salin dulu berkas hari itu |

Dependensi manusia: PV-8 dan koneksi internet di setiap putaran (PV-2b selesai 2026-11-27). Agent tidak commit, tidak mengirim surat, tidak
login.

Catatan untuk PV-9: unduhan pengecekan revisi hari Sabtu hanya boleh dibuka sesudah unduhan Minggu dievaluasi, atau dipakai hanya untuk
perbandingan tanggal (tanpa label). Dengan begitu pilihan snapshot tidak dipengaruhi hasil.
