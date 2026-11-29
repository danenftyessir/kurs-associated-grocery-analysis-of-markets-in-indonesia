"""Gambar jaringan eksposur kurs (Gambar 8 makalah versi Google Doc, Bab 3.3) dari tabel referensi KAGAMI. Tidak ada estimasi baru.

Gaya polos ala diagram jaringan saraf: empat lapis simpul lingkaran seragam dan garis hitam tipis.
Lapis 1 penggerak mentah (JISDOR, Brent, enam seri Pink Sheet USD) -> lapis 2 penggerak dalam model (Δe, Δe⁺, Δe⁻,
harga dunia dalam rupiah w, Δ Brent) -> lapis 3 sepuluh komoditas menurut jalur paparan -> lapis 4 seri provinsi yang layak.

Masukan: `configs/commodities.yaml` (jalur paparan, padanan Pink Sheet & bobot pakan), `data/reference/exposure.csv`
(rasio impor langsung), `data/reference/province_hex.csv` & `region_crosswalk.csv` (nama & wilayah provinsi),
`results/stage0/eligibility.csv` (seri layak; cabai rawit 31 provinsi).
Keluaran: `docs/paper/figures/jaringan_eksposur.png` (300 dpi) dan `.pdf`.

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

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "paper" / "figures"
INK, GREY, FILL = "#222222", "#6b6b6b", "#cfe3ef"
NAMES = {"bawang_putih": "Bawang putih", "gula_pasir": "Gula pasir", "daging_sapi": "Daging sapi", "beras": "Beras",
         "daging_ayam": "Daging ayam", "telur_ayam": "Telur ayam", "minyak_goreng": "Minyak goreng",
         "bawang_merah": "Bawang merah", "cabai_merah": "Cabai merah", "cabai_rawit": "Cabai rawit"}
PATH_NAMES = {"direct_import": "impor langsung", "imported_input": "input impor (pakan)",
              "export_parity": "paritas ekspor", "domestic": "domestik (kontrol)"}
# seri Pink Sheet -> (label simpul mentah, kunci simpul w)
WORLD = {"Sugar, world": ("Gula dunia", "w_gula"), "Beef": ("Daging sapi dunia", "w_sapi"),
         "Rice, Thai 5%": ("Beras Thai 5%", "w_beras"), "Maize": ("Jagung", "w_pakan"),
         "Soybean meal": ("Bungkil kedelai", "w_pakan"), "Palm oil": ("Minyak sawit", "w_sawit")}
W_LABELS = {"w_gula": "w gula", "w_sapi": "w daging sapi", "w_beras": "w beras", "w_pakan": "w pakan",
            "w_sawit": "w minyak sawit"}
PROV_FULL = {"Bkl": "Bengkulu", "Lpg": "Lampung", "Gtlo": "Gorontalo"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.5, "text.color": INK, "pdf.fonttype": 42,
                     "savefig.bbox": "tight", "savefig.pad_inches": 0.03})


def _num(v: float) -> str:
    return f"{v:.2f}".replace(".", ",")


def _spread(n: int, top: float, bot: float) -> list[float]:
    return [top - i * (top - bot) / (n - 1) for i in range(n)] if n > 1 else [(top + bot) / 2]


def _node(ax, x, y, r=0.075):
    ax.add_patch(plt.Circle((x, y), r, fc=FILL, ec=INK, lw=0.55, zorder=4))


def _edge(ax, a, b, lw=0.45, color=INK, alpha=0.85, ls="-", z=2):
    ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, alpha=alpha, ls=ls, zorder=z, solid_capstyle="round")


def main() -> None:
    com = yaml.safe_load((ROOT / "configs" / "commodities.yaml").read_text(encoding="utf-8"))
    exp = pd.read_csv(ROOT / "data" / "reference" / "exposure.csv").set_index("commodity")
    hexes = pd.read_csv(ROOT / "data" / "reference" / "province_hex.csv").set_index("province_id")
    regions = pd.read_csv(ROOT / "data" / "reference" / "region_crosswalk.csv").set_index("province_id")["region"]
    elig = pd.read_csv(ROOT / "results" / "stage0" / "eligibility.csv")
    elig = elig[elig["eligible"].astype(bool)]
    order = list(NAMES)
    top, bot = 5.05, 0.25
    XA, XB, XC, XD = 0.95, 2.2, 3.55, 5.0

    # lapis 3: komoditas berkelompok menurut jalur, label jalur di celah antarkelompok
    ys, group_y, y, prev = {}, {}, top - 0.2, None
    for c in order:
        path = com[c]["exposure_path"]
        if path != prev:
            if prev is not None:
                y -= 0.1
            group_y[path] = y
            y -= 0.5
        ys[c] = y
        y -= 0.42
        prev = path
    scale = (ys[order[0]] - bot) / (ys[order[0]] - min(ys.values()))
    ys = {c: ys[order[0]] - (ys[order[0]] - v) * scale for c, v in ys.items()}
    group_y = {p: ys[order[0]] - (ys[order[0]] - v) * scale for p, v in group_y.items()}

    # lapis 1 & 2
    a_keys = ["jisdor", "Sugar, world", "Beef", "Rice, Thai 5%", "Maize", "Soybean meal", "Palm oil", "brent"]
    a_lab = {"jisdor": "Kurs JISDOR (Rp/USD)", "brent": "Minyak Brent (kontrol)"} | {k: v[0] for k, v in WORLD.items()}
    ya = dict(zip(a_keys, _spread(len(a_keys), top - 0.15, bot + 0.1)))
    b_keys = ["de", "de_pos", "de_neg", "w_gula", "w_sapi", "w_beras", "w_pakan", "w_sawit", "db"]
    b_lab = {"de": "Δe", "de_pos": "Δe⁺", "de_neg": "Δe⁻", "db": "Δ Brent"} | W_LABELS
    yb = dict(zip(b_keys, _spread(len(b_keys), top - 0.15, bot + 0.1)))
    # lapis 4: provinsi menurut id (barat ke timur)
    pids = list(hexes.index)
    yd = dict(zip(pids, _spread(len(pids), top - 0.05, bot - 0.05)))

    fig, ax = plt.subplots(figsize=(6.3, 5.5))
    ax.set_xlim(-0.55, 6.55)
    ax.set_ylim(-0.55, 5.6)
    ax.axis("off")
    nl = chr(10)
    for x, t in ((XA, f"Penggerak{nl}mentah"), (XB, f"Penggerak{nl}dalam model"), (XC, f"Komoditas{nl}(nasional)"),
                 (XD, f"Seri{nl}provinsi")):
        ax.text(x, 5.45, t, ha="center", va="center", fontsize=6.8, fontweight="bold", linespacing=1.1)

    # garis lapis 1 -> 2
    for k in ("de", "de_pos", "de_neg") + tuple(W_LABELS):
        _edge(ax, (XA, ya["jisdor"]), (XB, yb[k]))
    weights = {s: w for c in order for s, w in com[c]["pinksheet"].items()}
    for s, (_, wk) in WORLD.items():
        _edge(ax, (XA, ya[s]), (XB, yb[wk]), lw=0.45 + 0.6 * weights[s])
        if weights[s] < 1:
            mx, my = XA + 0.62 * (XB - XA), ya[s] + 0.62 * (yb[wk] - ya[s])
            ax.text(mx, my + 0.05, _num(weights[s]).rstrip("0"), ha="center", va="bottom", fontsize=5.4, color=GREY,
                    zorder=5, bbox=dict(fc="white", ec="none", pad=0.4))
    _edge(ax, (XA, ya["brent"]), (XB, yb["db"]), ls=(0, (3, 2)), color=GREY)

    # garis lapis 2 -> 3: semua komoditas pada kurs (Δe tebal ∝ rasio impor) dan Brent; w hanya untuk padanannya
    for c in order:
        r = float(exp.loc[c, "import_ratio_direct"])
        _edge(ax, (XB, yb["de"]), (XC, ys[c]), lw=0.4 + 2.4 * r)
        _edge(ax, (XB, yb["de_pos"]), (XC, ys[c]), lw=0.3, alpha=0.55)
        _edge(ax, (XB, yb["de_neg"]), (XC, ys[c]), lw=0.3, alpha=0.55)
        _edge(ax, (XB, yb["db"]), (XC, ys[c]), lw=0.35, color=GREY, alpha=0.7, ls=(0, (3, 2)))
        for s in com[c]["pinksheet"]:
            _edge(ax, (XB, yb[WORLD[s][1]]), (XC, ys[c]), lw=0.9)

    # garis lapis 3 -> 4: seri provinsi yang layak
    for c in order:
        for pid in elig.loc[elig["commodity"] == c, "province_id"]:
            _edge(ax, (XC, ys[c]), (XD, yd[int(pid)]), lw=0.22, color="#555555", alpha=0.45, z=1)

    # simpul & label
    for k in a_keys:
        _node(ax, XA, ya[k])
        ax.text(XA - 0.13, ya[k], a_lab[k], ha="right", va="center", fontsize=6.3)
    for k in b_keys:
        _node(ax, XB, yb[k])
        ax.text(XB, yb[k] + 0.1, b_lab[k], ha="center", va="bottom", fontsize=5.9, zorder=5,
                bbox=dict(fc="white", ec="none", pad=0.3))
    for c in order:
        _node(ax, XC, ys[c], r=0.072)
        r = float(exp.loc[c, "import_ratio_direct"])
        imp = f"impor {_num(r)}" if r >= 0.005 else "impor ≈ 0"
        ax.text(XC, ys[c] + 0.125, f"{NAMES[c]} ({imp})", ha="center", va="bottom", fontsize=5.8, zorder=5,
                bbox=dict(fc="white", ec="none", pad=0.3))
    for path, gy in group_y.items():
        ax.text(XC, gy + 0.03, PATH_NAMES[path].upper(), ha="center", va="center", fontsize=5.3, color=GREY,
                zorder=5, bbox=dict(fc="white", ec="none", pad=0.4))
    for pid in pids:
        _node(ax, XD, yd[pid], r=0.045)
        lab = hexes.loc[pid, "label"]
        ax.text(XD + 0.08, yd[pid], PROV_FULL.get(lab, lab), ha="left", va="center", fontsize=4.9)
    # wilayah di kanan provinsi
    for reg in dict.fromkeys(regions.loc[pids]):
        members = [p for p in pids if regions[p] == reg]
        y0, y1 = yd[members[0]] + 0.04, yd[members[-1]] - 0.04
        ax.plot([5.72, 5.72], [y0, y1], color=GREY, lw=0.6)
        ax.text(5.78, (y0 + y1) / 2, reg, ha="left", va="center", fontsize=5.6, color=GREY)

    n_series = len(elig)
    handles = [Line2D([], [], color=INK, lw=2.2, label="Δe → komoditas (tebal ∝ rasio impor langsung)"),
               Line2D([], [], color=INK, lw=0.9, label="harga dunia dalam rupiah (w) → komoditas berpadanan"),
               Line2D([], [], color=GREY, lw=0.8, ls=(0, (3, 2)), label="Brent sebagai kontrol"),
               Line2D([], [], color="#555555", lw=0.6, alpha=0.6, label=f"komoditas → {n_series} seri provinsi yang layak")]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.0, 0.065), ncol=2, frameon=False, fontsize=5.9,
              handlelength=2.6, columnspacing=1.4)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "jaringan_eksposur.png", dpi=300)
    fig.savefig(OUT / "jaringan_eksposur.pdf")
    plt.close(fig)
    print(f"[figures] jaringan_eksposur.png/.pdf ({n_series} seri provinsi)")


if __name__ == "__main__":
    main()
