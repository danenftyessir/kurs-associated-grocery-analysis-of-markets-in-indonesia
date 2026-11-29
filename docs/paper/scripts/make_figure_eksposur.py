"""Gambar 8 makalah versi Google Doc (Bab 3.3): diagram Sankey jaringan eksposur kurs. Tidak ada estimasi baru.

Setiap pita = satu pasangan (penggerak, komoditas) yang masuk spesifikasi: kurs JISDOR ke semua 10 komoditas, harga dunia dalam rupiah
(w) hanya ke enam komoditas yang berpadanan Pink Sheet. Pita mengalir dari penggerak -> jalur paparan -> komoditas, satu satuan lebar per
pasangan, sehingga tinggi simpul = jumlah penggerak yang menjangkaunya. Rasio impor langsung ditulis di samping komoditas.

Masukan: `configs/commodities.yaml` (jalur paparan, padanan Pink Sheet), `data/reference/exposure.csv` (rasio impor langsung).
Keluaran: `docs/paper/figures/jaringan_eksposur.png` (300 dpi) dan `.pdf`.

Jalankan dari root project:  python docs/paper/scripts/make_figure_eksposur.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "paper" / "figures"
INK, GREY = "#222222", "#6b6b6b"
COLORS = {"kurs": "#4f78a8", "w": "#d9a35f"}
NAMES = {"bawang_putih": "Bawang putih", "gula_pasir": "Gula pasir", "daging_sapi": "Daging sapi", "beras": "Beras",
         "daging_ayam": "Daging ayam", "telur_ayam": "Telur ayam", "minyak_goreng": "Minyak goreng",
         "bawang_merah": "Bawang merah", "cabai_merah": "Cabai merah", "cabai_rawit": "Cabai rawit"}
PATHS = {"direct_import": "Impor langsung", "imported_input": "Input impor (pakan)", "export_parity": "Paritas ekspor",
         "domestic": "Domestik (kontrol)"}
DRIVERS = {"kurs": "Kurs JISDOR" + chr(10) + "(Rp per USD)", "w": "Harga dunia padanan" + chr(10) + "dalam rupiah (w)"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.8, "text.color": INK, "pdf.fonttype": 42,
                     "savefig.bbox": "tight", "savefig.pad_inches": 0.03})


def _num(v: float) -> str:
    return f"{v:.2f}".replace(".", ",")


def _band(ax, x0, y0, x1, y1, h, color):
    """Pita bezier dari (x0, y0..y0-h) ke (x1, y1..y1-h)."""
    t = np.linspace(0, 1, 60)
    s = 3 * t ** 2 - 2 * t ** 3
    xs = x0 + (x1 - x0) * t
    top = y0 + (y1 - y0) * s
    ax.fill_between(xs, top - h, top, color=color, alpha=0.55, lw=0, zorder=1)


def _stack(keys_sizes, top, gap, unit):
    """Posisi atas tiap simpul bertumpuk dari atas ke bawah."""
    pos, y = {}, top
    for k, n in keys_sizes:
        pos[k] = y
        y -= n * unit + gap
    return pos


def main() -> None:
    com = yaml.safe_load((ROOT / "configs" / "commodities.yaml").read_text(encoding="utf-8"))
    exp = pd.read_csv(ROOT / "data" / "reference" / "exposure.csv").set_index("commodity")
    order = list(NAMES)
    strands = [(d, c) for c in order for d in ("kurs", "w") if d == "kurs" or com[c]["pinksheet"]]
    path_of = {c: com[c]["exposure_path"] for c in order}
    unit, XL, XM, XR, W = 0.27, 0.0, 3.2, 6.4, 0.16

    n_drv = {d: sum(1 for s in strands if s[0] == d) for d in DRIVERS}
    n_path = {p: sum(1 for s in strands if path_of[s[1]] == p) for p in PATHS}
    n_com = {c: sum(1 for s in strands if s[1] == c) for c in order}
    total = len(strands)
    top = 5.0
    left = _stack([(d, n_drv[d]) for d in DRIVERS], top - 0.35, 0.9, unit)
    mid = _stack([(p, n_path[p]) for p in PATHS], top, 0.38, unit)
    right = _stack([(c, n_com[c]) for c in order], top, 0.12, unit)

    fig, ax = plt.subplots(figsize=(6.3, 4.4))
    ax.set_xlim(-1.75, 9.55)
    ax.set_ylim(top - total * unit - 9 * 0.12 - 0.75, top + 0.68)
    ax.axis("off")

    # urutan pita: kiri & tengah-masuk menurut penggerak lalu komoditas; tengah-keluar & kanan menurut komoditas lalu penggerak
    def offsets(groups, keyfn, sortfn):
        out = {}
        for g in groups:
            members = sorted([s for s in strands if keyfn(s) == g], key=sortfn)
            for i, s in enumerate(members):
                out[s] = i * unit
        return out

    oL = offsets(DRIVERS, lambda s: s[0], lambda s: order.index(s[1]))
    oM_in = offsets(PATHS, lambda s: path_of[s[1]], lambda s: (s[0] != "kurs", order.index(s[1])))
    oM_out = offsets(PATHS, lambda s: path_of[s[1]], lambda s: (order.index(s[1]), s[0] != "kurs"))
    oR = offsets(order, lambda s: s[1], lambda s: s[0] != "kurs")
    for s in strands:
        d, c = s
        p = path_of[c]
        _band(ax, XL + W, left[d] - oL[s], XM, mid[p] - oM_in[s], unit, COLORS[d])
        _band(ax, XM + W, mid[p] - oM_out[s], XR, right[c] - oR[s], unit, COLORS[d])

    for d in DRIVERS:
        ax.add_patch(Rectangle((XL, left[d] - n_drv[d] * unit), W, n_drv[d] * unit, fc=INK, ec="none", zorder=3))
        ax.text(XL - 0.1, left[d] - n_drv[d] * unit / 2 + 0.12, DRIVERS[d], ha="right", va="center", fontsize=6.9,
                fontweight="bold", linespacing=1.15)
        ax.text(XL - 0.1, left[d] - n_drv[d] * unit / 2 - 0.36, f"ke {n_drv[d]} komoditas", ha="right", va="center",
                fontsize=6.0, color=GREY)
    for p in PATHS:
        ax.add_patch(Rectangle((XM, mid[p] - n_path[p] * unit), W, n_path[p] * unit, fc=INK, ec="none", zorder=3))
        ax.text(XM + W / 2, mid[p] + 0.05, PATHS[p], ha="center", va="bottom", fontsize=6.6, fontweight="bold",
                zorder=4, bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.85))
    for c in order:
        ax.add_patch(Rectangle((XR, right[c] - n_com[c] * unit), W, n_com[c] * unit, fc=INK, ec="none", zorder=3))
        r = float(exp.loc[c, "import_ratio_direct"])
        imp = f"impor {_num(r)}" if r >= 0.005 else "impor ≈ 0"
        y = right[c] - n_com[c] * unit / 2
        ax.text(XR + W + 0.1, y, NAMES[c], ha="left", va="center", fontsize=6.7)
        ax.text(XR + W + 1.75, y, imp, ha="left", va="center", fontsize=6.1, color=GREY)

    for x, t in ((XL + W / 2, "Penggerak"), (XM + W / 2, "Jalur paparan"), (XR + W / 2, "Komoditas eceran (PIHPS)")):
        ax.text(x, top + 0.56, t, ha="center", va="center", fontsize=7.0, fontweight="bold", color=GREY)
    handles = [Patch(fc=COLORS["kurs"], alpha=0.55, label="kurs JISDOR (semua komoditas)"),
               Patch(fc=COLORS["w"], alpha=0.55, label="harga dunia dalam rupiah (enam komoditas berpadanan)")]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, -0.02), ncol=2, frameon=False, fontsize=6.2,
              handlelength=1.6, columnspacing=1.6)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "jaringan_eksposur.png", dpi=300)
    fig.savefig(OUT / "jaringan_eksposur.pdf")
    plt.close(fig)
    print(f"[figures] jaringan_eksposur.png/.pdf ({total} pita)")


if __name__ == "__main__":
    main()
