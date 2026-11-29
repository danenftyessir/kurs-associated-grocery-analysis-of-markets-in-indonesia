"""Gambar 10 makalah versi Google Doc (Subbab 3.3.4): model prediksi Task 4 sebagai jaringan input -> model -> keluaran -> evaluasi.

Lapisan input = fitur pada origin t (`features.forecast.FEATURE_GROUPS`: base 7, fx 7, id 2; harga dunia as-of `available_at`).
Lapisan model = `models.forecasting.MODELS` dengan kelompok fitur `GROUPS_OF` (M0 tanpa fitur, M1 ridge base, M2 ridge base+fx,
M3 gradient boosting base+fx+id). Lapisan keluaran = ramalan y_h = p_{t+h} - p_t untuk `params.forecast.horizons`, satu model per
horizon, dilatih ulang di setiap origin rolling. Lapisan evaluasi = metrik & uji `evaluation.forecast_eval`. Tidak ada estimasi.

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

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.6, "text.color": INK, "pdf.fonttype": 42,
                     "mathtext.fontset": "dejavusans", "savefig.bbox": "tight", "savefig.pad_inches": 0.03})

# label pembaca untuk kolom FEATURE_GROUPS (urutan sama dengan kode)
FEATURES = {"base": [r"$\Delta p$ 1 minggu", r"$\Delta p$ 4 minggu", r"$\Delta p$ 8 minggu", "bulan", "minggu relatif Idulfitri",
                     r"$\Delta$Brent 1 minggu", r"$\Delta$Brent 4 minggu"],
            "fx": [r"$\Delta e$ 1 minggu", r"$\Delta e$ 4 minggu", r"$\Delta e$ 8 minggu", r"$\Delta w$ 1 minggu",
                   r"$\Delta w$ 4 minggu", r"$\Delta w$ 8 minggu", "penanda episode (real-time)"],
            "id": ["komoditas", "wilayah"]}
GROUP_NAMES = {"base": "Fitur dasar", "fx": "Fitur kurs &" + NL + "harga dunia", "id": "Identitas"}
MODELS = {"M0": "M0 tanpa perubahan", "M1": "M1 ridge", "M2": "M2 ridge", "M3": "M3 gradient boosting"}
GROUPS_OF = {"M0": (), "M1": ("base",), "M2": ("base", "fx"), "M3": ("base", "fx", "id")}
EVAL = ["MAE dan RMSE", "rasio MAE terhadap M1", "uji Diebold–Mariano (HAC)", "H5: M2 vs M1, grup impor" + NL + "langsung & input impor, Holm"]


def _node(ax, x, y, s=34):
    ax.scatter([x], [y], s=s, c=FILL, edgecolors=INK, linewidths=0.6, zorder=4)


def main() -> None:
    params = yaml.safe_load((ROOT / "configs" / "params.yaml").read_text(encoding="utf-8"))["forecast"]
    horizons = list(params["horizons"])
    XI, XM, XO, XE = 2.0, 4.6, 6.7, 7.9
    top, step, gap = 9.8, 0.46, 0.38
    yi, brackets, y = {}, [], top
    for g, labels in FEATURES.items():
        y0 = y
        for k, lab in enumerate(labels):
            yi[(g, k)] = (y, lab)
            y -= step
        brackets.append((g, y0, y + step))
        y -= gap
    bottom = y + gap
    mid = (top + bottom) / 2
    ym = dict(zip(MODELS, [mid + 2.7, mid + 0.9, mid - 0.9, mid - 2.7]))
    yo = dict(zip(horizons, [mid + 1.0, mid - 1.0]))
    ye = dict(zip(range(len(EVAL)), [mid + 2.7, mid + 0.9, mid - 0.9, mid - 2.7]))

    fig, ax = plt.subplots(figsize=(6.3, 5.4))
    ax.set_xlim(-0.6, 10.55)
    ax.set_ylim(bottom - 0.95, top + 0.95)
    ax.axis("off")

    # input -> model menurut GROUPS_OF; ridge = garis utuh, gradient boosting = putus-putus
    for (g, _), (y_in, _) in yi.items():
        for m, groups in GROUPS_OF.items():
            if g in groups:
                ls = (0, (4, 1.5)) if m == "M3" else "-"
                ax.plot([XI, XM], [y_in, ym[m]], color=INK, lw=0.45, ls=ls, alpha=0.75, zorder=2)
    # model -> keluaran (setiap model dilatih per horizon); keluaran -> evaluasi
    for m, y_m in ym.items():
        for h, y_o in yo.items():
            ax.plot([XM, XO], [y_m, y_o], color=INK, lw=0.7, zorder=2)
    for h, y_o in yo.items():
        for e, y_e in ye.items():
            ax.plot([XO, XE], [y_o, y_e], color=GREY, lw=0.55, zorder=2)

    for (g, k), (y_in, lab) in yi.items():
        _node(ax, XI, y_in)
        ax.text(XI - 0.18, y_in, lab, ha="right", va="center", fontsize=6.4)
    for g, y0, y1 in brackets:
        ax.plot([-0.05, -0.05], [y0 + 0.12, y1 - 0.12], color=GREY, lw=0.7)
        ax.text(-0.15, (y0 + y1) / 2, GROUP_NAMES[g], ha="right", va="center", fontsize=6.0, color=GREY, linespacing=1.1)
    for m, y_m in ym.items():
        _node(ax, XM, y_m, s=150)
        ax.text(XM, y_m + 0.3, MODELS[m], ha="center", va="bottom", fontsize=6.6, fontweight="bold", zorder=5,
                bbox=dict(fc="white", ec="none", pad=0.3))
    ax.text(XM, ym["M0"] - 0.32, "tanpa fitur (ramalan 0)", ha="center", va="top", fontsize=5.8, color=GREY, zorder=5,
            bbox=dict(fc="white", ec="none", pad=0.3))
    for h, y_o in yo.items():
        _node(ax, XO, y_o, s=150)
        ax.text(XO, y_o + 0.3, rf"$\hat y$, h = {h} minggu", ha="center", va="bottom", fontsize=6.6, zorder=5,
                bbox=dict(fc="white", ec="none", pad=0.3))
    for e, y_e in ye.items():
        _node(ax, XE, y_e, s=60)
        ax.text(XE + 0.17, y_e, EVAL[e], ha="left", va="center", fontsize=6.2, linespacing=1.1)

    for x, t, ha in ((XI + 0.1, f"Lapisan input{NL}(fitur pada origin t)", "right"), (XM, f"Lapisan model{NL}(dilatih tiap origin)", "center"),
                     (XO, rf"Keluaran{NL}$\hat y = p_{{t+h}} - p_t$", "center"), (XE - 0.1, f"Evaluasi{NL}rolling-origin", "left")):
        ax.text(x, top + 0.62, t, ha=ha, va="center", fontsize=6.9, fontweight="bold", linespacing=1.2)
    handles = [Line2D([], [], color=INK, lw=0.8, label="fitur → ridge (koefisien)"),
               Line2D([], [], color=INK, lw=0.8, ls=(0, (4, 1.5)), label="fitur → gradient boosting (pemisahan pohon)"),
               Line2D([], [], color=GREY, lw=0.8, label="ramalan → evaluasi")]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, -0.01), ncol=3, frameon=False, fontsize=6.0,
              handlelength=2.2, columnspacing=1.2)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "jaringan_task4.png", dpi=300)
    fig.savefig(OUT / "jaringan_task4.pdf")
    plt.close(fig)
    print(f"[figures] jaringan_task4.png/.pdf ({len(yi)} fitur, {len(MODELS)} model, {len(horizons)} horizon)")


if __name__ == "__main__":
    main()
