# Makalah KAGAMI (WP-33)

Makalah yang dikumpulkan adalah versi **Google Docs** (D-181), diekspor ke PDF sebagai
**`KAGAMI_Data_Mining_INDONERIS_2026.pdf`** di folder ini. Berkas itu ikut zip juri (D-186). `kagami_makalah.tex`/`.pdf` adalah draf
LaTeX 28 November (21 halaman) yang tidak direvisi sesudah D-181. Draf ini tetap di repo sebagai arsip dan dijaga `tests/test_paper.py`,
tetapi tidak ikut zip agar juri tidak menerima dua makalah dengan angka berbeda.

| Berkas | Isi |
|---|---|
| `KAGAMI_Data_Mining_INDONERIS_2026.pdf` | makalah yang dikumpulkan (ekspor PDF Google Docs; ditaruh tim sesudah revisi terakhir) |
| `kagami_makalah.tex`, `kagami_makalah.pdf` | draf LaTeX 28 November (arsip, tidak ikut zip) |
| `figures/*.pdf`, `figures/*.png` | gambar; dibuat ulang dari artefak atau dari app yang berjalan, tidak digambar tangan |
| `scripts/make_figures.py` | gambar draf LaTeX dari artefak resmi (`results/`, `data/processed/`, hasil analisis red flag) |
| `scripts/capture_app.py` | tangkapan layar app untuk draf LaTeX (Chrome + Playwright) |
| `scripts/make_figures_bab45.py` | PNG Bab 4–5 versi Google Doc (`figures/bab45/`, indeks di `figures/bab45/README.md`); opsi `--junit` untuk matriks pengujian |
| `scripts/capture_app_bab45.py` | PNG tangkapan layar app untuk Bab 4 (`figures/bab45/b4_08_app_*.png`) |
| `scripts/make_figure_use_case.py` | diagram use case versi Google Doc (Subbab 5.7): UML hitam-putih, 4 aktor (Analis TPID, Masyarakat & jurnalis, Peneliti, Pengelola KAGAMI) × 11 use case fungsional dengan «include»/«extend» → `figures/use_case.png`/`.pdf` (D-183, D-185) |
| `scripts/make_figure_eksposur.py` | Gambar 8 versi Google Doc (Bab 3.3): diagram Sankey penggerak (kurs, harga dunia dalam rupiah) → 4 jalur paparan → 10 komoditas, satu pita per pasangan dalam spesifikasi, dari `configs/commodities.yaml` + `data/reference/exposure.csv` → `figures/jaringan_eksposur.png`/`.pdf` (D-181, D-187) |
| `scripts/make_figure_lp_network.py` | Gambar 9 versi Google Doc (Bab 3.3): proyeksi lokal Task 1 sebagai jaringan input (22 regresor `build_design`) → bobot β(h)/ω(h) → 13 keluaran Σ y⁽ʰ⁾, dari `configs/params.yaml` (`lp.lags`, `lp.horizons`) → `figures/jaringan_lp.png`/`.pdf` (D-187) |
| `scripts/make_figure_task4_network.py` | Gambar 10 versi Google Doc (Subbab 3.3.4): model prediksi Task 4 sebagai jaringan tujuh lapis: 16 fitur (`FEATURE_GROUPS`) → praproses → CV α ridge / ansambel pohon HGB → Σ M0–M3 → horizon 4/8 → subset origin → metrik & uji (MAE, DM, ablasi, H5) → `figures/jaringan_task4.png`/`.pdf` (D-188, D-189) |
| `scripts/make_figure_kasus_2026.py` | studi kasus episode pelemahan rupiah Mei–Juli 2026 (Subbab 5.7, Gambar 30): perubahan harga 8 minggu dari `events` vs rentang yang konsisten dengan kurs (rumus Tabel 25, PT(8) resmi) → `figures/kasus_2026.png`/`.pdf`/`.csv` (D-186) |
| `RUJUKAN.md` | verifikasi 55 rujukan draf LaTeX + 3 rujukan Boxology versi Google Docs (Crossref, arXiv, OpenAlex, halaman resmi, teks lengkap) dan rujukan proposal yang tidak dikutip |
| `NASKAH_VIDEO.md` | naskah video demo (tugas `[HUMAN]`) |
| `revisi/` | catatan kerja tim untuk revisi Google Doc (teks Cari → Ganti, tidak ikut zip) |

## Membangun ulang gambar

Dari root project:

```powershell
python docs/paper/scripts/make_figures_bab45.py
```

```powershell
python docs/paper/scripts/make_figure_kasus_2026.py
```

Skrip lain dijalankan dengan cara yang sama. Skrip tangkapan layar butuh app berjalan di port 8511
(`python -m streamlit run app/Home.py --server.port 8511`); lewati bila tampilan app tidak berubah.

Draf LaTeX dikompilasi dari folder `docs/paper` dua kali (kali kedua untuk nomor gambar dan tabel):

```powershell
pdflatex --disable-installer -interaction=nonstopmode kagami_makalah.tex
```

Catatan MiKTeX di mesin Danen: pemasangan paket otomatis disetel "tanya dulu", sehingga paket yang belum terpasang memunculkan dialog
dan kompilasi menggantung. Opsi `--disable-installer` membuat kompilasi gagal cepat sebagai gantinya.

## Sebelum dikumpulkan (`[HUMAN]`)

- Terapkan `revisi/REVISI_MAKALAH_29NOV.md` di Google Doc: sampul (subjudul, afiliasi "Institut Teknologi Bandung", nama lomba di
  header, lisensi foto), koreksi angka, jawaban pertanyaan pemandu, dan studi kasus 2026 dengan Gambar 30.
- Baca ulang seluruh isi sebagai tim. Draf disusun dengan bantuan agent dari `results/findings.md` dan artefak resmi; putuskan
  apakah penggunaan bantuan AI perlu dinyatakan.
- Ekspor PDF ke `docs/paper/KAGAMI_Data_Mining_INDONERIS_2026.pdf`, periksa setiap halaman, lalu bangun ulang zip juri dengan
  `python -m kagami package`.
- Bila ada angka yang diubah, ubah juga di `results/findings.md` agar makalah, app, dan laporan tetap sama.

## Penjaga otomatis

`tests/test_paper.py` memeriksa draf LaTeX: bagian wajib juknis, kecocokan sitasi dengan daftar pustaka, rambu klaim, angka utama
yang sama dengan `results/findings.md`, serta keberadaan PDF dan semua gambar yang dirujuk. `tests/test_package.py` memastikan PDF
final ikut zip juri dan draf LaTeX tidak.
