# Arsitektur KAGAMI

Pipeline offline per tahap → artefak (Parquet/CSV/MD) → aplikasi Streamlit yang **hanya membaca** artefak.
Satu tahap = satu modul `kagami.pipelines.<tahap>` = satu notebook = satu perintah CLI.
Kontrak antar-tahap = registry artefak di [`src/utils/artifacts.py`](../src/utils/artifacts.py).
Bila kontrak berubah: ubah registry **dan** tabel §5, lalu `pytest` (tes wiring memeriksa keduanya).

## 1. Alur data

```mermaid
flowchart LR
  subgraph RAW[raw_dir · data mentah · tidak dikirim kecuali CC BY]
    J[JISDOR] ; P[PIHPS v2] ; PS[Pink Sheet] ; F[FRED Brent/DXY]
    FAO[FAOSTAT SUA] ; BPS[BPS/Comtrade impor] ; BAP[Bapanas] ; REG[regulasi manual] ; PADI[BPS padi/konsumsi]
  end
  RAW -->|nb00 · pipelines.stage0| S0[(panel · penggerak · harga dunia · referensi · MDE)]
  S0 -->|nb01 · pipelines.task1| T1[(profiles · boot · placebo · events · response_features)]
  T1 -->|nb02 · pipelines.task2| T2[(heterogeneity · clusters · coassign · planted_recovery)]
  T1 -->|nb03 · pipelines.task3| T3[(assoc)]
  S0 -->|nb04 · pipelines.task4| T4[(forecast_eval · ablation)]
  T1 & T4 -->|nb05 · pipelines.robustness| ROB[(robustness)]
  T2 & T3 & T4 & ROB --> APP[app/ Streamlit]
  S0 & T1 & T2 & T3 & T4 & ROB -.->|tracking: log run + evaluasi| LOG[(logs/)]
  LOG -.-> APP
```

Task 4 hanya butuh Tahap 0 → paralel dengan Task 1.

## 2. Struktur repo (D-026: berlapis)

```
configs/            params.yaml (angka analisis; DIBEKUKAN di G6) · commodities.yaml · sources.yaml (path relatif raw_dir)
                    · runtime.yaml (folder Drive tim, kredensial, folder kerja Colab; bukan parameter analisis)
data/raw/<sumber>/  snapshot mentah lokal (salinan dari/ke Drive tim, D-101), tidak pernah ditimpa; checksums.csv = hash;
                    _superseded/ = versi lama (tidak dipakai, tidak diunggah)
data/reference/     tabel buatan tim (CC BY 4.0): region_crosswalk, province_aliases, + hasil WP-07
data/interim/       antara, boleh dihapus (pihps_daily; `forecast_preds` ikut di-push ke Drive tim agar tahan sesi habis)
data/processed/     panel & penggerak mingguan
results/            keluaran analisis per tahap (dibaca app)
logs/               log pelacakan JSON (WP-36, D-137): runs/ · evaluations/ · errors/ · pipelines/ (satu file per run,
                    tidak pernah ditimpa; dibaca halaman pengembang app (KAGAMI_DEV=1); skema & matriks metrik: TRACKING.md)
notebooks/          00_stage0_data · 01_task1_profiles · 02_task2_patterns · 03_task3_association
                    04_task4_forecast · 05_robustness
src/                paket `kagami` (package-dir di pyproject, D-024)
  cli.py            entry point CLI; PIPELINE = urutan tahap
  utils/            config (lokasi kode/raw/out + yaml), env (runtime lokal/Kaggle/Colab), drive (sinkron Drive tim),
                    artifacts (registry),
                    io (write/read/require artefak), dates (week_start), todo (stub "WP-xx")
  data/             loaders ✔, snapshot ✔, download ✔, weekly ✔ (varian, agregasi, kelayakan),
                    drivers ✔ (penggerak, harga dunia; episode = WP-06), reference, panel (7 wilayah), qa
  features/         response (EB + fitur respons), clustering (matriks fitur), forecast (fitur as-of), price_dynamics (fitur dinamika harga, D-145)
  models/           local_projection, deviations, event_study, clustering (Ward, pilih k),
                    association (Kendall, meta-regresi, FE), forecasting (M0–M3)
  evaluation/       power (MDE), inference (bootstrap, plasebo), heterogeneity, stability, planted,
                    forecast_eval, robustness, regimes (E2), asymmetry (H2), calibration (inferensi nasional plasebo)
  stats/            mesin bersama ✔: regression (OLS cluster, NW, DM), resampling (block bootstrap,
                    circular shift), meta (DL, REML, EB, BH)
  pipelines/        stage0 · task1 · task2 · task3 · task4 · robustness (REQUIRES + run(cfg)) · package (zip juri, bundle)
  viz/              plots: grafik bersama notebook & app · style: palet, label, format angka, tata letak grafik
  tracking/         log eksekusi & evaluasi terpusat: schemas · metrics (berpenjaga) · lineage (sha256, run induk) ·
                    evaluators (per tahap) · assessment (penilaian vs acuan, D-140) · registry (spesifikasi tahap, graf
                    dependensi) · store (JSON, sinkron artefak, status tahap) · logger
                    (`@tracked` di setiap pipelines.<tahap>.run, `pipeline`, `evaluate_existing`)
app/                Home.py (router st.navigation, D-170/D-171/D-173/D-175) + pages/1..12 + common.py (hasil: 1 Ringkasan, 12 Cerita data (D-178), 10 Rupiah dari waktu ke waktu, 2 Respons harga, 11 Profil provinsi, 3 Perbedaan antarprovinsi, 4 Faktor penjelas, 9 Prediksi, 5 Simulasi rupiah; lampiran: 8 Data & metode (rumus LaTeX, daftar istilah), 6 Laporan lengkap; pengembang (KAGAMI_DEV=1): 7 Riwayat eksekusi membaca logs/)
tests/              config · loaders · stats · weekly · drivers · panel · local_projection · power · event_study · qa · robustness · heterogeneity · planted · forecast_eval · regimes · asymmetry · calibration · reference · deviations · inference · response · clustering · task2 · association · forecast · synthetic · app_data · package · task1 · runtime · notebooks · viz · app · wiring · claude_md · handoff · docs_sync · drive · download · tracking · direction · direction_tuned · neural · paper
docs/               dokumen ini + NOTEBOOKS, WORKPLAN, METHODS, DATASETS, DECISIONS, OPEN_ISSUES, PREREGISTRATION, SESSION_LOG,
                    PEMBAGIAN_TUGAS, HANDOFF + handoff/ (satu file per serah-terima)
  paper/            makalah lomba (WP-33, D-177, D-186): PDF final ekspor Google Docs (KAGAMI_Data_Mining_INDONERIS_2026.pdf, ikut zip),
                    draf LaTeX kagami_makalah.tex/.pdf (arsip, tidak ikut zip), revisi/ (catatan kerja, tidak ikut zip), figures/ (dibuat scripts/make_figures.py dari artefak,
                    scripts/capture_app.py dari app), RUJUKAN.md (verifikasi rujukan, U12), NASKAH_VIDEO.md
  audit/            laporan audit & eksperimen bertanggal (catatan sejarah); teks .md ikut zip juri (D-176)
```

Aturan lapisan: `data` → `features` → `models` → `evaluation`; `stats` & `utils` dipakai semua lapisan. Hanya
`pipelines` yang mengurutkan langkah dan memanggil `write_artifact`; `viz` hanya membaca artefak.

| Lapisan | Isi | Tidak boleh |
|---|---|---|
| `data` | baca mentah, bersihkan, agregasi, tabel referensi | estimasi model |
| `features` | turunan siap model (fitur respons, matriks clustering, fitur as-of) | membaca file mentah |
| `models` | estimator (LP, event study, clustering, asosiasi, peramalan) | menulis artefak |
| `evaluation` | inferensi, uji, metrik, robustness | menulis artefak |
| `pipelines` | urutan langkah + `require` input + `write_artifact` | logika analisis |
| `tracking` | log run, lineage, metrik evaluasi dari artefak yang sudah ditulis (WP-36) | mengubah artefak / hasil |

## 3. Runtime: lokal / Kaggle / Colab (D-027)

`Config` memisahkan tiga lokasi; `utils.env.init_runtime()` mengisinya per platform (langkah praktis: [NOTEBOOKS.md](NOTEBOOKS.md)).

| | root (kode) | raw_dir (mentah) | out_dir (tulis) | artifact_dirs (baca tambahan) |
|---|---|---|---|---|
| lokal | folder project | `data/raw` | folder project | – |
| Kaggle | dataset `kagami-code` | dataset `kagami-raw` bila dilampirkan, selain itu `/kaggle/temp/kagami_raw` (pull dari Drive) | `/kaggle/working` | (cadangan) output notebook lain yang ditambahkan sebagai input |
| Colab | `DRIVE_DIR` (project di Google Drive) | `DRIVE_DIR/data/raw` bila ada, selain itu `/content/kagami_raw` (pull dari Drive) | `/content/kagami_out` (`runtime.yaml`) | – |

- Tulis selalu ke `out_dir`; baca dari lokasi pertama yang memuat artefak: `out_dir` → `artifact_dirs` → `root`.
- **Pertukaran antar tahap/anggota lewat folder Drive tim** (https://drive.google.com/drive/folders/15T5ry1VIP_ZhzXqdVAwPLI4vfRySOx8D; D-100): notebook memanggil
  `utils.drive.pull(cfg, <tahap>.REQUIRES)` di awal dan `utils.drive.push(cfg, stages=...)` di akhir; lokal lewat
  `python -m kagami drive-pull/drive-push`. Struktur di Drive = path artefak relatif out_dir. Kredensial: Colab login
  interaktif; Kaggle Secret `KAGAMI_DRIVE_TOKEN`; lokal `~/.kagami/drive_token.json` (`drive-auth`).
- Override manual: env `KAGAMI_ROOT`, `KAGAMI_RAW_DIR`, `KAGAMI_OUT_DIR`, `KAGAMI_ARTIFACT_DIRS` (pemisah `os.pathsep`);
  `KAGAMI_TRACKING=0` mematikan log pelacakan.
- Log pelacakan ditulis ke `out_dir/logs/` dan ikut `drive.push` (`push_logs`); `drive.pull` juga menarik log (`pull_logs`)
  sehingga run induk dari Kaggle/Colab terbaca di lokal ([TRACKING.md](TRACKING.md)).
- Sel pertama setiap notebook (identik di semua notebook, dites) menemukan folder kode dan mendaftarkan `kagami`
  tanpa `pip install`; hanya dependensi yang hilang yang dipasang.

## 4. Perintah

| Perintah | Fungsi |
|---|---|
| `pip install -e ".[dev]"` | instal paket + pytest (sekali, lokal) |
| `python -m kagami status` | sumber mentah ada/tidak; artefak ada/belum + lokasi + WP produsen |
| `python -m kagami snapshot` | hash file mentah → `data/raw/checksums.csv` |
| `python -m kagami download [KEY ...]` | Tingkat C: unduh ulang sumber http, bandingkan hash; sumber manual → instruksi |
| `python -m kagami stage0` / `task1` / … / `robustness [--tier2]` | satu tahap (= notebook yang sama) |
| `python -m kagami task1 --blocks [26 52]` | EKSPLORATIF (D-182): kepekaan panjang blok bootstrap profil nasional (h kunci) → `block_sensitivity`; interval resmi tidak berubah |
| `python -m kagami task2 --extras` | EKSPLORATIF (D-182): dekomposisi varians berbobot presisi & kepekaan normalisasi × linkage clustering → `variance_decomposition`, `cluster_sensitivity`; artefak Task 2 resmi tidak berubah |
| `python -m kagami task4 --deep [PTST TSMX TSMX_fx TFM TFM_fx]` | EKSPLORATIF (D-142): model deep & foundation → `deep_preds`; butuh extra `[deep]` |
| `python -m kagami task4 --direction-tuned [C1t C2t]` | EKSPLORATIF (D-145): klasifier arah tuned (fitur dinamika harga + HGB Optuna) → `direction_tuned_preds`; uji resmi tidak berubah |
| `python -m kagami task4 --direction` | EKSPLORATIF (D-141): klasifier arah C1/C2 → `direction_preds`; uji resmi Task 4 tidak berubah |
| `python -m kagami all` | semua tahap berurutan (satu `pipeline_id` di log) |
| `python -m kagami evaluate [TAHAP/all ...]` | evaluasi artefak tahap yang sudah ada tanpa menjalankan ulang → `logs/` (WP-36) |
| `python -m kagami runs` | riwayat run tercatat + tahap yang inputnya berubah setelah run terakhir (hasil basi) |
| `python -m kagami bundle [--raw]` | `dist/kagami_code.zip` untuk Kaggle/Colab (+ `kagami_raw_PRIVATE.zip`) |
| `python -m kagami drive-pull [TAHAP/all ...]` | unduh artefak input tahap (atau semua) dari folder Drive tim ke out_dir |
| `python -m kagami drive-push TAHAP ...` | unggah artefak hasil tahap ke folder Drive tim |
| `python -m kagami drive-push-raw` | unggah semua data mentah + checksums ke `data/raw/` Drive tim (MD5 sama dilewati) |
| `python -m kagami drive-pull-raw` | unduh data mentah yang belum ada di raw_dir dari Drive tim (tidak menimpa) |
| `python -m kagami drive-auth --client-secret F` | buat token OAuth Drive (sekali per anggota; isi Kaggle Secret) |
| `python -m kagami package [--allow-missing]` | `dist/kagami_submission.zip` (juri) |
| `python -m kagami app` | Streamlit (Tingkat A) |
| `pytest` | seluruh tes (loader butuh data mentah; di-skip bila tidak ada) |

Stub yang belum diimplementasikan melempar `NotImplementedYet` dengan pesan `WP-xx ... docs/WORKPLAN.md`.

## 5. Registry artefak (kontrak)

| Artefak | Path (relatif out_dir) | Produsen | WP | Kirim | Kolom wajib |
|---|---|---|---|---|---|
| `checksums` | data/raw/checksums.csv | snapshot | WP-01 | ya | source, file, bytes, sha256, retrieved_at, recorded_at |
| `pihps_daily` | data/interim/pihps_daily.parquet | stage0 | WP-03 | tidak | date, province_id, commodity, variant, price |
| `panel_weekly` | data/processed/panel_weekly.parquet | stage0 | WP-03 | ya* | week, province_id, commodity, price, log_price, n_days, status |
| `eligibility` | results/stage0/eligibility.csv | stage0 | WP-04 | ya | province_id, commodity, missing_share, max_gap_weeks, min_year_coverage, eligible |
| `drivers_weekly` | data/processed/drivers_weekly.parquet | stage0 | WP-05 | ya | week, log_e, de, de_pos, de_neg, log_brent, db, log_dxy, d_dxy, month, idf_rel_week, episode |
| `world_prices_weekly` | data/processed/world_prices_weekly.parquet | stage0 | WP-05 | ya | week, commodity, log_w_usd, log_w_idr, dw, available_at |
| `episodes` | results/stage0/episodes.csv | stage0 | WP-06 | ya | episode_id, start_week, end_week, cum_dlog_e |
| `fx_variation` | results/stage0/fx_variation.csv | stage0 | WP-06 | ya | period, n_dep_weeks, n_app_weeks, mean_dep, mean_app, sd_de |
| `concordance` | data/reference/concordance.csv | stage0 | WP-07 | ya | commodity, pihps_name, variant, hs_codes, pinksheet, faostat_items, confidence |
| `exposure` | data/reference/exposure.csv | stage0 | WP-07 | ya | commodity, exposure_path, import_ratio_direct, imported_input_ordinal, world_price_link, source |
| `regulation` | data/reference/regulation.csv | stage0 | WP-07 | ya | commodity, instrument, zone, value_rp, start_date, end_date, regulation, verification |
| `province_features` | data/reference/province_features.csv | stage0 | WP-07 | ya | province_id, dist_hub_km, ln_dist_hub, rice_sufficiency, n_kota |
| `panel_weekly_region` | data/processed/panel_weekly_region.parquet | stage0 | WP-08 | ya | week, region, commodity, log_price_index, n_provinces |
| `mde` | results/stage0/mde.csv | stage0 | WP-09 | ya | commodity, level, horizon, mde_beta, mde_pt |
| `stage0_report` | results/stage0/stage0_report.md | stage0 | WP-10 | ya | (markdown) |
| `profiles` | results/task1/profiles.parquet | task1 | WP-13 | ya | level, unit, commodity, driver, horizon, estimate, se, ci_low, ci_high, n_weeks, shrunk |
| `boot_replicates` | results/task1/boot_replicates.parquet | task1 | WP-16 | ya | rep, level, unit, commodity, driver, horizon, estimate |
| `placebo_stats` | results/task1/placebo_stats.parquet | task1 | WP-16 | ya | rep, level, unit, commodity, driver, horizon, estimate |
| `block_sensitivity` | results/task1/block_sensitivity.csv | task1 | WP-16 | ya | block_weeks, commodity, driver, horizon, estimate, boot_mean, boot_ratio, sd_ratio, ci_low, ci_high, excludes_zero (EKSPLORATIF, D-182; `task1 --blocks`) |
| `events` | results/task1/events.parquet | task1 | WP-14 | ya | episode_id, level, unit, commodity, horizon, dlog_price, placebo_lo, placebo_hi, placebo_p |
| `response_features` | results/task1/response_features.parquet | task1 | WP-17 | ya | level, unit, commodity, R4, R8, R12, W4, W8, W12, PT8, t_half, A8 |
| `heterogeneity` | results/task2/heterogeneity.csv | task2 | WP-18 | ya | commodity, horizon, statistic, value, p_placebo, q_fdr |
| `cluster_selection` | results/task2/cluster_selection.csv | task2 | WP-19 | ya | k, silhouette, placebo_p95, accepted |
| `clusters` | results/task2/clusters.parquet | task2 | WP-20 | ya | province_id, method, k, cluster, jaccard, weak |
| `coassign` | results/task2/coassign.parquet | task2 | WP-20 | ya | province_i, province_j, share |
| `partition_compare` | results/task2/partition_compare.csv | task2 | WP-20 | ya | partition, ari, n_groups |
| `planted_recovery` | results/task2/planted_recovery.csv | task2 | WP-21 | ya | delta, k_true, recovery_rate, ari_mean |
| `variance_decomposition` | results/task2/variance_decomposition.csv | task2 | WP-18 | ya | horizon, component, estimate, placebo_mean, placebo_p95, p_placebo, excess, share_excess (EKSPLORATIF, D-182; `task2 --extras`) |
| `cluster_sensitivity` | results/task2/cluster_sensitivity.csv | task2 | WP-20 | ya | scaling, linkage, distance, k_best, silhouette_max, placebo_p95, p_placebo, p_holm, accepted (EKSPLORATIF, D-182; `task2 --extras`) |
| `assoc` | results/task3/assoc.csv | task3 | WP-22 | ya | level, feature, outcome, estimate, ci_low, ci_high, p_value, method, jackknife_min, jackknife_max |
| `regime_profiles` | results/task3/regime_profiles.csv | task3 | WP-22 | ya | commodity, regime_id, regime_start, regime_end, driver, horizon, estimate, ci_low, ci_high, n_weeks |
| `asymmetry` | results/task3/asymmetry.csv | task3 | WP-13 | ya | commodity, horizon, estimate, se, ci_low, ci_high, p_value, confirmatory, reject |
| `national_calibrated` | results/task3/national_calibrated.csv | task3 | WP-13 | ya | commodity, driver, horizon, estimate, se, ci_low, ci_high, p_value, q_fdr |
| `province_calibrated` | results/task3/province_calibrated.csv | task3 | WP-15 | ya | commodity, driver, horizon, unit, estimate, se, ci_low, ci_high, p_value, q_fdr |
| `forecast_preds` | data/interim/forecast_preds.parquet | task4 | WP-26 | tidak | origin, horizon, model, region, commodity, y_true, y_pred, large_move |
| `deep_preds` | data/interim/deep_preds.parquet | task4 | WP-36 | tidak | origin, horizon, model, region, commodity, y_true, y_pred, large_move (EKSPLORATIF, D-142: PTST, TSMX, TSMX_fx, TFM, TFM_fx; `task4 --deep`) |
| `direction_tuned_preds` | data/interim/direction_tuned_preds.parquet | task4 | WP-36 | tidak | origin, horizon, model, region, commodity, y_true, p_up, large_move (EKSPLORATIF, D-145: klasifier arah tuned C1t/C2t; `task4 --direction-tuned`) |
| `direction_preds` | data/interim/direction_preds.parquet | task4 | WP-36 | tidak | origin, horizon, model, region, commodity, y_true, p_up, large_move (EKSPLORATIF, D-141: klasifier arah C1/C2; `task4 --direction`) |
| `forecast_eval` | results/task4/forecast_eval.csv | task4 | WP-27 | ya | horizon, model, subset, commodity, region, mae, rmse, mae_ratio_vs_m1, rmse_ratio_vs_m1, dm_stat, dm_p, n_origins, n_nonoverlap |
| `ablation` | results/task4/ablation.csv | task4 | WP-27 | ya | horizon, commodity, region, mae_full, mae_without_fx, delta_mae |
| `robustness` | results/robustness.csv | robustness | WP-28 | ya | check_id, tier, commodity, horizon, estimate, ci_low, ci_high, baseline_estimate, note |
| `findings` | results/findings.md | report | WP-33 | ya | (markdown) |

\* `panel_weekly` dikirim karena izin BI mencakup redistribusi data turunan (U13, D-104). `pihps_daily` (harga harian per
varian) dan PIHPS mentah tetap tidak dikirim.
`drivers_weekly` punya kolom ekstra `e_filled`, `brent_filled`, `dxy_filled`; `world_prices_weekly` punya `month` (D-025).
`panel_weekly` juga punya kolom ekstra `cf_share` (status `carry_forward` = penanda, bukan filter — U22).

### Konvensi kolom
- `week`: Timestamp Senin awal minggu ISO (`utils.dates.week_start`). Semua join antar sumber memakai ini.
- `commodity`: id internal snake_case dari `configs/commodities.yaml` (bukan nama PIHPS).
- `province_id`: 1–34 (kerangka 34 provinsi lama, urutan PIHPS). `region`: 7 nilai di `region_crosswalk.csv`.
- `level` ∈ {national, region, province}; `unit` = `ALL` / nama wilayah / province_id.
- `driver` ∈ {e, w, e_pos, e_neg, PT}. Satuan respons: Δ log harga per 1 poin log penggerak.
- Harga dalam log natural; perubahan = selisih log (≈ proporsi).

## 6. Tingkat reproduksi (proposal §7.3)

| Tingkat | Input | Perintah | Catatan |
|---|---|---|---|
| A | `results/` yang dikirim | `python -m kagami app` | tanpa internet |
| B | `data/processed/` (termasuk `panel_weekly` provinsi) + `data/reference/` yang dikirim | `task1`–`task4`, `robustness` pada panel provinsi (dan versi wilayah) | lengkap tanpa unduh ulang (D-104) |
| C | unduh ulang mentah | `download` → `snapshot` → `all` | PIHPS diunduh juri sendiri lewat fitur resmi |

`pipelines.task1`, `task3`, `task4` otomatis memakai panel provinsi bila `panel_weekly` ada, selain itu versi wilayah.

## 7. Aturan teknis yang tidak boleh dilanggar
1. File mentah tidak pernah ditimpa/diedit. Snapshot baru = file baru + `snapshot`.
2. Angka analisis hanya dari `configs/params.yaml` / `commodities.yaml`. Tidak ada konstanta tersembunyi di modul.
3. Artefak ditulis hanya lewat `utils.io.write_artifact` dari `pipelines/`. App & notebook hanya membaca.
4. Logika analisis hanya di `src/`. Notebook = setup + `pipelines.<tahap>.run(cfg)` + visualisasi `viz`; simpan tanpa output.
5. Inferensi berbasis minggu: SE di-cluster per minggu; bootstrap/plasebo memakai satu indeks minggu bersama per replikasi.
6. Tidak ada split acak per baris (Task 4: menurut waktu dengan as-of join; jackknife: menurut kelompok).
7. Seed tunggal `params.seed`; setiap RNG dibuat `np.random.default_rng(cfg.seed + offset)` dengan offset terdokumentasi.
8. Data mentah tanpa hak redistribusi tidak masuk zip juri dan hanya boleh diunggah ke dataset Kaggle **privat** / Drive pribadi.
