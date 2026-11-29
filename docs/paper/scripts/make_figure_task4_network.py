"""Gambar 10 makalah versi Google Doc (Subbab 3.3.4): model prediksi Task 4 sebagai jaringan berlapis, dari fitur sampai uji.

Tujuh lapis, semuanya langkah yang benar-benar dijalankan kode (tidak ada lapisan tersembunyi buatan):
1. fitur pada origin t (`features.forecast.FEATURE_GROUPS`: base 7, fx 7, id 2; harga dunia as-of `available_at`);
2. praproses (`models.forecasting.fit_predict`): ridge = isi median latih + standardisasi z-score; M3 = kode kategori komoditas/wilayah
   (nilai kosong ditangani HGB);
3. bagian dalam model: ridge = pemilihan α lewat CV berurut waktu (`_ridge_alpha`, 3 lipatan, jeda h minggu, α dari
   `params.forecast.ridge_alphas`); M3 = ansambel pohon (`params.forecast.hgb`: max_iter pohon, max_leaf_nodes daun, learning rate);
4. Σ per model = ramalan M0 (nol), M1, M2, M3;
5. horizon `params.forecast.horizons`;
6. subset origin (`evaluation.forecast_eval`): semua origin, origin pergerakan kurs besar (|Δe 4 mgg| > p`large_move_pct` latih),
   studi kasus 2026;
7. metrik & uji: MAE/RMSE, rasio vs M1, DM HAC, ablasi fitur kurs, H5 Holm.

Keluaran: `docs/paper/figures/jaringan_task4.png` (300 dpi) dan `.pdf`.
Jalankan dari root project:  python docs/paper/scripts/make_figure_task4_network.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import yaml  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "paper" / "figures"
INK, GREY, FILL = "#222222", "#6b6b6b", "#cfe3ef"
NL = chr(10)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.2, "text.color": INK, "pdf.fonttype": 42,
                     "mathtext.fontset": "dejavusans", "savefig.bbox": "tight", "savefig.pad_inches": 0.03})

FEATURES = {"base": [r"$\Delta p$ 1 minggu", r"$\Delta p$ 4 minggu", r"$\Delta p$ 8 minggu", "bulan", "minggu relatif Idulfitri",
                     r"$\Delta$Brent 1 minggu", r"$\Delta$Brent 4 minggu"],
            "fx": [r"$\Delta e$ 1 minggu", r"$\Delta e$ 4 minggu", r"$\Delta e$ 8 minggu", r"$\Delta w$ 1 minggu",
                   r"$\Delta w$ 4 minggu", r"$\Delta w$ 8 minggu", "penanda episode"],
            "id": ["komoditas", "wilayah"]}
GROUP_NAMES = {"base": "Fitur" + NL + "dasar", "fx": "Fitur kurs" + NL + "& harga" + NL + "dunia", "id": "Identitas"}


def _node(ax, x, y, s=30):
    ax.scatter([x], [y], s=s, c=FILL, edgecolors=INK, linewidths=0.6, zorder=4)


def _label(ax, x, y, text, dy=0.2, size=5.7, weight="normal", va="bottom"):
    ax.text(x, y + dy if va == "bottom" else y - dy, text, ha="center", va=va, fontsize=size, fontweight=weight,
            linespacing=1.05, zorder=6, bbox=dict(fc="white", ec="none", pad=0.25))


def _line(ax, a, b, lw=0.45, color=INK, ls="-", alpha=0.8, z=2):
    ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, alpha=alpha, zorder=z)


def main() -> None:
    params = yaml.safe_load((ROOT / "configs" / "params.yaml").read_text(encoding="utf-8"))["forecast"]
    hgb, horizons = params["hgb"], list(params["horizons"])
    alphas = "; ".join(f"{a:g}".replace(".", ",") for a in params["ridge_alphas"])
    XI, XP, XT, XS, XH, XE, XM = 1.55, 3.05, 4.5, 5.9, 7.05, 8.15, 9.2

    # lapis 1: fitur
    top, step, gap = 10.0, 0.44, 0.34
    yi, brackets, y = {}, [], top
    for g, labels in FEATURES.items():
        y0 = y
        for k, lab in enumerate(labels):
            yi[(g, k)] = (y, lab)
            y -= step
        brackets.append((g, y0, y + step))
        y -= gap
    bottom = y + gap

    # baris model
    ym = {"M0": 9.55, "M1": 8.05, "M2": 6.35, "M3": 3.4}
    trees = [4.75, 4.05, 3.35, 2.65, 1.95]
    yh = {horizons[0]: 7.3, horizons[1]: 4.6}
    ye = {"all": 7.9, "large": 6.0, "case": 4.0}
    metrics = ["MAE dan RMSE", "rasio MAE terhadap M1", "uji Diebold–Mariano" + NL + "(HAC, koreksi HLN)",
               "ablasi: MAE tanpa fitur" + NL + "kurs − MAE M2", "H5: M2 vs M1, h = 8," + NL + "kurs besar, 2 jalur, Holm"]
    yk = dict(zip(range(5), [9.0, 7.75, 6.3, 4.85, 3.4]))

    fig, ax = plt.subplots(figsize=(6.3, 6.1))
    ax.set_xlim(-1.05, 11.25)
    ax.set_ylim(bottom - 0.9, top + 1.05)
    ax.axis("off")

    # garis fitur -> praproses / pohon
    for (g, _), (y_in, _) in yi.items():
        if g == "base":
            _line(ax, (XI, y_in), (XP, ym["M1"]))
        if g in ("base", "fx"):
            _line(ax, (XI, y_in), (XP, ym["M2"]))
            for yt in trees:
                _line(ax, (XI, y_in), (XT, yt), lw=0.25, ls=(0, (3, 1.5)), color=GREY, alpha=0.6, z=1)
        if g == "id":
            _line(ax, (XI, y_in), (XP, ym["M3"]), ls=(0, (3, 1.5)))
    # ridge: praproses -> CV α -> Σ ; M3: kode kategori -> pohon -> Σ
    for m in ("M1", "M2"):
        _line(ax, (XP, ym[m]), (XT, ym[m]), lw=0.8)
        _line(ax, (XT, ym[m]), (XS, ym[m]), lw=0.8)
    for yt in trees:
        _line(ax, (XP, ym["M3"]), (XT, yt), ls=(0, (3, 1.5)))
        _line(ax, (XT, yt), (XS, ym["M3"]), lw=0.6, ls=(0, (3, 1.5)))
    # Σ -> horizon -> subset -> metrik
    for m, y_m in ym.items():
        for h, y_h in yh.items():
            _line(ax, (XS, y_m), (XH, y_h), lw=0.6)
    for y_h in yh.values():
        for y_e in ye.values():
            _line(ax, (XH, y_h), (XE, y_e), lw=0.55, color=GREY)
    links = {0: ("all", "large", "case"), 1: ("all", "large", "case"), 2: ("all", "large"), 3: ("all", "large"), 4: ("large",)}
    for k, subs in links.items():
        for s in subs:
            _line(ax, (XE, ye[s]), (XM, yk[k]), lw=0.5, color=GREY)

    # simpul & label
    for (g, k), (y_in, lab) in yi.items():
        _node(ax, XI, y_in, s=26)
        ax.text(XI - 0.15, y_in, lab, ha="right", va="center", fontsize=5.9)
    for g, y0, y1 in brackets:
        ax.plot([-0.45, -0.45], [y0 + 0.12, y1 - 0.12], color=GREY, lw=0.7)
        ax.text(-0.55, (y0 + y1) / 2, GROUP_NAMES[g], ha="right", va="center", fontsize=5.6, color=GREY, linespacing=1.05)
    for m in ("M1", "M2"):
        _node(ax, XP, ym[m], s=60)
        _label(ax, XP, ym[m], "isi median" + NL + "+ z-score", size=5.4)
        _node(ax, XT, ym[m], s=60)
        _label(ax, XT, ym[m], "α ∈ {" + alphas + "}" + NL + "CV waktu, 3 lipatan", size=5.2, va="top")
    _node(ax, XP, ym["M3"], s=60)
    _label(ax, XP, ym["M3"], "kode kategori" + NL + "komoditas, wilayah", dy=0.2, va="top")
    tree_labels = ["pohon 1", "pohon 2", "pohon 3", "⋮", f"pohon {hgb['max_iter']}"]
    for yt, lab in zip(trees, tree_labels):
        _node(ax, XT, yt, s=44)
        ax.text(XT + 0.17, yt, lab, ha="left", va="center", fontsize=5.6, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.2))
    _label(ax, XT + 0.2, trees[0], f"ansambel {hgb['max_iter']} pohon," + NL + f"≤ {hgb['max_leaf_nodes']} daun, laju {str(hgb['learning_rate']).replace('.', ',')}",
           dy=0.22, size=5.2)
    names = {"M0": "M0 tanpa perubahan" + NL + "(ramalan 0)", "M1": "M1 ridge", "M2": "M2 ridge", "M3": "M3 gradient" + NL + "boosting"}
    for m, y_m in ym.items():
        _node(ax, XS, y_m, s=120)
        ax.text(XS, y_m, "Σ", ha="center", va="center", fontsize=6.4, zorder=5)
        _label(ax, XS, y_m, names[m], dy=0.24, weight="bold", size=5.9)
    for h, y_h in yh.items():
        _node(ax, XH, y_h, s=110)
        _label(ax, XH, y_h, rf"$\hat y$, h = {h}" + NL + "minggu", dy=0.24)
    sub_names = {"all": "semua origin", "large": f"origin kurs besar" + NL + f"(> p{params['large_move_pct']} latih)",
                 "case": "studi kasus" + NL + "2026"}
    for s, y_e in ye.items():
        _node(ax, XE, y_e, s=60)
        _label(ax, XE, y_e, sub_names[s], dy=0.2)
    for k, y_k in yk.items():
        _node(ax, XM, y_k, s=50)
        ax.text(XM + 0.15, y_k, metrics[k], ha="left", va="center", fontsize=5.8, linespacing=1.05)

    heads = [(XI - 0.4, "Fitur pada" + NL + "origin t"), (XP, "Pra-" + NL + "proses"), (XT, "Bagian" + NL + "dalam model"),
             (XS, "Ramalan" + NL + "per model"), (XH, "Horizon"), (XE, "Subset" + NL + "origin"), (XM + 0.55, "Metrik" + NL + "& uji")]
    for x, t in heads:
        ax.text(x, top + 0.7, t, ha="center", va="center", fontsize=6.0, fontweight="bold", linespacing=1.1)
    handles = [Line2D([], [], color=INK, lw=0.8, label="jalur ridge (M1, M2)"),
               Line2D([], [], color=INK, lw=0.8, ls=(0, (3, 1.5)), label="jalur gradient boosting (M3)"),
               Line2D([], [], color=GREY, lw=0.8, label="evaluasi rolling-origin")]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, -0.01), ncol=3, frameon=False, fontsize=5.9,
              handlelength=2.2, columnspacing=1.2)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "jaringan_task4.png", dpi=300)
    fig.savefig(OUT / "jaringan_task4.pdf")
    plt.close(fig)
    print(f"[figures] jaringan_task4.png/.pdf ({len(yi)} fitur, 7 lapis)")


if __name__ == "__main__":
    main()
