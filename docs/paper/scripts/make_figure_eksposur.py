"""Gambar jaringan eksposur kurs (Bab 3.3 makalah) dari tabel referensi KAGAMI. Tidak ada estimasi baru.

Masukan: `configs/commodities.yaml` (jalur eksposur, padanan Pink Sheet & bobot pakan) dan `data/reference/exposure.csv`
(rasio impor langsung, keluaran WP-07). Keluaran: `docs/paper/figures/jaringan_eksposur.png` (300 dpi) dan `.pdf`.

Jalankan dari root project:  python docs/paper/scripts/make_figure_eksposur.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "paper" / "figures"
DARK, GREY, LIGHT = "#2c2c2a", "#5f5e5a", "#b4b2ab"
PATH_COLORS = {"direct_import": "#2a78d6", "imported_input": "#eb6834", "export_parity": "#1baf7a", "domestic": "#898781"}
PATH_NAMES = {"direct_import": "Impor langsung", "imported_input": "Input impor (pakan)",
              "export_parity": "Paritas ekspor", "domestic": "Domestik (kontrol)"}
NAMES = {"bawang_putih": "Bawang putih", "gula_pasir": "Gula pasir", "daging_sapi": "Daging sapi", "beras": "Beras",
         "daging_ayam": "Daging ayam", "telur_ayam": "Telur ayam", "minyak_goreng": "Minyak goreng",
         "bawang_merah": "Bawang merah", "cabai_merah": "Cabai merah", "cabai_rawit": "Cabai rawit"}
WORLD_NAMES = {"Sugar, world": "Gula dunia", "Beef": "Daging sapi dunia", "Rice, Thai 5%": "Beras Thai 5%",
               "Maize": "Jagung", "Soybean meal": "Bungkil kedelai", "Palm oil": "Minyak sawit"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "text.color": DARK, "pdf.fonttype": 42,
                     "savefig.bbox": "tight", "savefig.pad_inches": 0.03})


def _num(v: float) -> str:
    return f"{v:.2f}".replace(".", ",")


def _box(ax, x, y, text, w, h, face, edge, weight="normal", size=7.3, color=DARK):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.18",
                                fc=face, ec=edge, lw=0.9, zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, fontweight=weight, color=color, zorder=4)


def main() -> None:
    com = yaml.safe_load((ROOT / "configs" / "commodities.yaml").read_text(encoding="utf-8"))
    exp = pd.read_csv(ROOT / "data" / "reference" / "exposure.csv").set_index("commodity")
    order = list(NAMES)
    # posisi tegak komoditas: kelompok jalur dipisah celah
    ys, y = {}, 10.0
    prev = None
    for c in order:
        path = com[c]["exposure_path"]
        if prev is not None and path != prev:
            y -= 0.45
        ys[c] = y
        y -= 1.0
        prev = path
    world = []
    for c in order:
        for s in com[c]["pinksheet"]:
            if s not in world:
                world.append(s)
    # harga dunia di samping komoditas pertama yang memakainya; pakan: jagung & bungkil di antara ayam & telur
    wy = {"Sugar, world": ys["gula_pasir"], "Beef": ys["daging_sapi"], "Rice, Thai 5%": ys["beras"],
          "Maize": ys["daging_ayam"] + 0.15, "Soybean meal": ys["telur_ayam"] - 0.15, "Palm oil": ys["minyak_goreng"]}

    fig, ax = plt.subplots(figsize=(6.3, 4.0))
    ax.set_xlim(-0.2, 11.75)
    ax.set_ylim(min(ys.values()) - 1.75, 11.7)
    ax.axis("off")
    XK, XW, XC = 0.95, 4.3, 7.85             # kolom: kurs, harga dunia dalam rupiah, komoditas eceran
    WK, WW, WC, H = 1.95, 2.4, 2.2, 0.66
    yk = 10.45

    for x, t in ((XK, "Penggerak"), (XW, "Harga dunia × kurs (w)"), (XC, "Harga eceran PIHPS")):
        ax.text(x, 11.5, t, ha="center", va="center", fontsize=7.4, fontweight="bold", color=GREY)

    # pita kelompok jalur di kolom komoditas + rasio impor + label kelompok di kanan
    for path in PATH_NAMES:
        members = [c for c in order if com[c]["exposure_path"] == path]
        top, bot = ys[members[0]] + 0.5, ys[members[-1]] - 0.5
        ax.add_patch(FancyBboxPatch((XC - WC / 2 - 0.12, bot + 0.04), WC + 1.35, top - bot - 0.08,
                                    boxstyle="round,pad=0,rounding_size=0.15", fc=PATH_COLORS[path], ec="none",
                                    alpha=0.10, zorder=1))
        ax.text(XC + WC / 2 + 1.4, (top + bot) / 2, PATH_NAMES[path].replace(" (", "\n("), ha="left",
                va="center", fontsize=6.9, color=PATH_COLORS[path], fontweight="bold")
    for c in order:
        r = float(exp.loc[c, "import_ratio_direct"])
        txt = f"impor {_num(r)}" if r >= 0.005 else "impor ≈ 0"
        ax.text(XC + WC / 2 + 0.12, ys[c], txt, ha="left", va="center", fontsize=6.2, color=GREY)

    # kurs -> harga dunia (konversi ke rupiah)
    ax.plot([XK, XK], [yk - 0.45, min(wy.values())], color=LIGHT, lw=0.8, zorder=2, solid_capstyle="butt")
    for s in world:
        ax.annotate("", xy=(XW - WW / 2, wy[s]), xytext=(XK, wy[s]), zorder=2,
                    arrowprops=dict(arrowstyle="-|>,head_length=0.3,head_width=0.15", lw=0.8, color=LIGHT,
                                    shrinkA=0, shrinkB=1))
    ax.text(XK + 0.12, yk - 0.95, "harga USD × kurs bulanan", ha="left", va="center", fontsize=6.2, color=GREY)

    # kurs -> komoditas impor langsung (tebal ∝ rasio impor), lengkung di atas kolom harga dunia
    x0, x1 = XK + WK / 2, XC - WC / 2
    rad = {"bawang_putih": -0.05, "gula_pasir": -0.2, "daging_sapi": -0.3, "beras": -0.36}
    for c in order:
        if com[c]["exposure_path"] != "direct_import":
            continue
        r = float(exp.loc[c, "import_ratio_direct"])
        ax.annotate("", xy=(x1, ys[c] + 0.12), xytext=(x0, yk), zorder=2,
                    arrowprops=dict(arrowstyle="-|>,head_length=0.35,head_width=0.18", lw=0.7 + 5.0 * r,
                                    color=PATH_COLORS["direct_import"], alpha=0.85, shrinkA=0, shrinkB=1,
                                    connectionstyle=f"arc3,rad={rad[c]}"))

    # harga dunia -> komoditas (omega); tebal ∝ bobot komposit
    for c in order:
        for s, wgt in com[c]["pinksheet"].items():
            path = com[c]["exposure_path"]
            ys_end = ys[c] - (0.12 if path == "direct_import" else 0.0)
            ax.annotate("", xy=(x1, ys_end), xytext=(XW + WW / 2, wy[s]), zorder=2,
                        arrowprops=dict(arrowstyle="-|>,head_length=0.35,head_width=0.18", lw=0.6 + 1.8 * wgt,
                                        color=PATH_COLORS[path], shrinkA=0, shrinkB=1))

    # simpul
    _box(ax, XK, yk, "Kurs JISDOR\n(Rp per USD)", WK, 1.0, "#e8f1fc", "#1c5cab", weight="bold")
    weights = {s: w for c in order for s, w in com[c]["pinksheet"].items() if w < 1}
    for s in world:
        if s in weights:
            _box(ax, XW, wy[s], f"{WORLD_NAMES[s]}" + chr(10) + f"bobot pakan {_num(weights[s]).rstrip('0')}", WW, 0.98,
                 "white", GREY)
        else:
            _box(ax, XW, wy[s], WORLD_NAMES[s], WW, H, "white", GREY)
    for c in order:
        _box(ax, XC, ys[c], NAMES[c], WC, H, "white", PATH_COLORS[com[c]["exposure_path"]], weight="bold")

    handles = [Line2D([], [], color=PATH_COLORS["direct_import"], lw=3.0, label="Kurs → komoditas impor langsung (tebal ∝ rasio impor)"),
               Line2D([], [], color=PATH_COLORS["imported_input"], lw=1.6, label="Harga dunia dalam rupiah → komoditas (ω)"),
               Line2D([], [], color=LIGHT, lw=0.9, label="Konversi harga dunia USD ke rupiah")]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(-0.01, 0.075), ncol=2, frameon=False,
              fontsize=6.3, handlelength=2.4, columnspacing=1.2)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "jaringan_eksposur.png", dpi=300)
    fig.savefig(OUT / "jaringan_eksposur.pdf")
    plt.close(fig)
    print("[figures] jaringan_eksposur.png/.pdf")


if __name__ == "__main__":
    main()
