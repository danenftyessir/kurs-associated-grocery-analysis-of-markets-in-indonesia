"""Gambar 9 makalah versi Google Doc (Bab 3.3): model proyeksi lokal (Task 1) digambar sebagai jaringan input -> bobot -> keluaran.

Lapisan input = regresor minggu t dalam `models.local_projection.build_design` (L = `params.lp.lags`): blok kurs Δe_t..Δe_{t-L},
blok harga dunia Δw_t..Δw_{t-L} (hanya komoditas berpadanan), lag harga sendiri Δp_{t-1}..Δp_{t-L}, Brent Δb_t..Δb_{t-4}, dummy minggu
relatif Idulfitri dan bulan, serta efek tetap seri α (seperti bias). Lapisan keluaran = y^(h) = p_{t+h} - p_{t-1} untuk h di
`params.lp.horizons`; setiap simpul keluaran adalah satu regresi OLS terpisah (aktivasi identitas, tanpa lapisan tersembunyi).
Bobot garis Δe_t -> y^(h) adalah β(h) dan Δw_t -> y^(h) adalah ω(h), yaitu respons kumulatif pada Gambar 10 dan 11.
Tidak ada estimasi; nilai bobot tidak digambar.

Keluaran: `docs/paper/figures/jaringan_lp.png` (300 dpi) dan `.pdf`.
Jalankan dari root project:  python docs/paper/scripts/make_figure_lp_network.py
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

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.6, "text.color": INK, "pdf.fonttype": 42,
                     "mathtext.fontset": "dejavusans", "savefig.bbox": "tight", "savefig.pad_inches": 0.03})


def _lag(sym: str, k: int) -> str:
    return rf"$\Delta {sym}_{{t}}$" if k == 0 else rf"$\Delta {sym}_{{t-{k}}}$"


def main() -> None:
    params = yaml.safe_load((ROOT / "configs" / "params.yaml").read_text(encoding="utf-8"))
    L = int(params["lp"]["lags"])
    horizons = list(params["lp"]["horizons"])
    groups = [("Kurs", [("de", k, _lag("e", k)) for k in range(L + 1)]),
              ("Harga dunia dalam rupiah" + chr(10) + "(6 komoditas berpadanan)", [("dw", k, _lag("w", k)) for k in range(L + 1)]),
              ("Lag harga sendiri", [("dp", k, _lag("p", k)) for k in range(1, L + 1)]),
              ("Minyak Brent (kontrol)", [("db", k, _lag("b", k)) for k in range(5)]),
              ("Kalender (dummy)", [("idf", 0, "Idulfitri (11)"), ("month", 0, "Bulan (11)")]),
              ("Efek tetap", [("alpha", 0, r"$\alpha_{i}$ seri (bias)")])]

    fig, ax = plt.subplots(figsize=(6.3, 5.9))
    XI, XO = 2.35, 7.0
    top, gap, step = 10.6, 0.32, 0.43
    ys, y, brackets = {}, top, []
    for name, items in groups:
        y0 = y
        for key in items:
            ys[key] = y
            y -= step
        brackets.append((name, y0, y + step))
        y -= gap
    bottom = y + gap
    yo = {h: top - i * (top - bottom) / (len(horizons) - 1) for i, h in enumerate(horizons)}
    ax.set_xlim(-0.5, 9.7)
    ax.set_ylim(bottom - 0.95, top + 0.95)
    ax.axis("off")

    # garis: semua input ke semua keluaran; Δe_t (β) dan Δw_t (ω) ditebalkan
    for key, yi in ys.items():
        for h, yh in yo.items():
            if key[:2] == ("de", 0):
                ax.plot([XI, XO], [yi, yh], color=INK, lw=0.8, zorder=2)
            elif key[:2] == ("dw", 0):
                ax.plot([XI, XO], [yi, yh], color=INK, lw=0.7, ls=(0, (4, 1.5)), zorder=2)
            else:
                ax.plot([XI, XO], [yi, yh], color="#9a9a9a", lw=0.22, alpha=0.6, zorder=1)

    # simpul input & label
    for key, yi in ys.items():
        ax.scatter([XI], [yi], s=34, c=FILL, edgecolors=INK, linewidths=0.6, zorder=4)
        ax.text(XI - 0.2, yi, key[2], ha="right", va="center", fontsize=6.6)
    for name, y0, y1 in brackets:
        ax.plot([0.55, 0.55], [y0 + 0.1, y1 - 0.1], color=GREY, lw=0.7)
        ax.text(0.45, (y0 + y1) / 2, name, ha="right", va="center", fontsize=6.0, color=GREY, linespacing=1.1)
    # simpul keluaran: Σ (kombinasi linear, aktivasi identitas)
    for h, yh in yo.items():
        ax.scatter([XO], [yh], s=120, c=FILL, edgecolors=INK, linewidths=0.7, zorder=4)
        ax.text(XO, yh, "Σ", ha="center", va="center", fontsize=7.0, zorder=5)
        ax.text(XO + 0.32, yh, rf"$y^{{({h})}}$", ha="left", va="center", fontsize=6.8)
        ax.text(XO + 0.95, yh, f"h = {h}", ha="left", va="center", fontsize=6.0, color=GREY)

    # label bobot pada garis yang ditebalkan
    for key, lab in ((("de", 0), r"bobot $\beta(h)$"), (("dw", 0), r"bobot $\omega(h)$")):
        yi = next(v for k, v in ys.items() if k[:2] == key)
        yh = yo[horizons[len(horizons) // 2]]
        t = 0.3
        ax.text(XI + t * (XO - XI), yi + t * (yh - yi) + 0.12, lab, ha="center", va="bottom", fontsize=6.6, zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.4))

    nl = chr(10)
    for x, t, ha in ((XI + 0.15, f"Lapisan input{nl}(regresor minggu t)", "right"),
                     ((XI + XO) / 2 + 0.2, f"Bobot{nl}(koefisien OLS)", "center"),
                     (XO - 0.25, rf"Lapisan keluaran{nl}$y^{{(h)}} = p_{{t+h}} - p_{{t-1}}$", "left")):
        ax.text(x, top + 0.62, t, ha=ha, va="center", fontsize=6.9, fontweight="bold", linespacing=1.2)
    handles = [Line2D([], [], color=INK, lw=0.8, label=r"$\Delta e_t \rightarrow y^{(h)}$: $\beta(h)$, respons kurs"),
               Line2D([], [], color=INK, lw=0.7, ls=(0, (4, 1.5)), label=r"$\Delta w_t \rightarrow y^{(h)}$: $\omega(h)$, respons harga dunia"),
               Line2D([], [], color="#9a9a9a", lw=0.6, label="bobot lag & kontrol")]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, -0.01), ncol=3, frameon=False, fontsize=6.0,
              handlelength=2.2, columnspacing=1.2)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "jaringan_lp.png", dpi=300)
    fig.savefig(OUT / "jaringan_lp.pdf")
    plt.close(fig)
    print(f"[figures] jaringan_lp.png/.pdf ({len(ys)} input x {len(yo)} keluaran)")


if __name__ == "__main__":
    main()
