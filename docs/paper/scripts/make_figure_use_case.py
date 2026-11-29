"""Diagram use case KAGAMI (Gambar 28 makalah versi Google Doc, Subbab 5.7): empat aktor dan kegunaan fungsional sistem.

Notasi UML hitam-putih: aktor stick figure, use case elips, batas sistem persegi, relasi «include» (garis putus-putus dari use case
dasar ke use case yang selalu dijalankan) dan «extend» (garis putus-putus dari use case opsional ke use case dasar).
Isi diagram mengikuti halaman app (`app/Home.py`) dan paket proyek; tidak ada data atau estimasi.
Keluaran: `docs/paper/figures/use_case.png` (300 dpi) dan `.pdf`.

Jalankan dari root project:  python docs/paper/scripts/make_figure_use_case.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "paper" / "figures"
INK = "#000000"
NL = chr(10)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.4, "text.color": INK, "pdf.fonttype": 42,
                     "savefig.bbox": "tight", "savefig.pad_inches": 0.03})

MAIN = [("U1", "Melihat ringkasan temuan"),
        ("U2", "Melihat respons harga terhadap rupiah"),
        ("U3", "Mensimulasikan pelemahan rupiah"),
        ("U4", "Melihat profil harga provinsi"),
        ("U5", "Membandingkan kepekaan antarprovinsi"),
        ("U6", "Melihat lini masa rupiah"),
        ("U7", "Melihat faktor penjelas & prediksi"),
        ("U8", "Membaca laporan, data & metode"),
        ("U9", "Mengunduh dataset & datasheet"),
        ("U10", "Mereproduksi hasil analisis"),
        ("U11", "Memperbarui data & menerbitkan hasil")]
SIDE = {"A": ("Melihat rentang 95%" + NL + "& rincian teknis", 10.85),
        "B": ("Memilih komoditas" + NL + "& wilayah", 9.55),
        "C": ("Menghitung batas" + NL + "perubahan dalam Rupiah", 8.2),
        "D": ("Melihat rincian" + NL + "satu episode", 6.95)}
INCLUDE = [("U2", "B"), ("U3", "B"), ("U3", "C"), ("U11", "E")]
EXTEND = [("A", "U2"), ("D", "U6")]
ACTORS = {"TPID": ("Analis TPID" + NL + "(pemda &" + NL + "KPw BI)", 0.75, 8.55, ["U1", "U2", "U3", "U4", "U5", "U6", "U7"]),
          "PUB": ("Masyarakat" + NL + "& jurnalis", 0.75, 5.4, ["U1", "U3", "U6", "U8"]),
          "RES": ("Peneliti", 12.65, 3.75, ["U7", "U8", "U9", "U10"]),
          "OPS": ("Pengelola" + NL + "KAGAMI", 12.65, 1.55, ["U11"])}


def _stick(ax, x, y, label, s=0.34, left=False):
    kw = dict(color=INK, lw=0.9, zorder=4)
    ax.add_patch(plt.Circle((x, y + 1.55 * s), 0.28 * s, fc="white", ec=INK, lw=0.9, zorder=4))
    ax.plot([x, x], [y + 1.27 * s, y + 0.45 * s], **kw)
    ax.plot([x - 0.5 * s, x + 0.5 * s], [y + 1.0 * s, y + 1.0 * s], **kw)
    ax.plot([x, x - 0.4 * s], [y + 0.45 * s, y], **kw)
    ax.plot([x, x + 0.4 * s], [y + 0.45 * s, y], **kw)
    if left:   # label di kiri figur agar tidak dilintasi garis ke use case
        ax.text(x - 0.32, y + 0.55, label, ha="right", va="center", fontsize=6.4, fontweight="bold", linespacing=1.15,
                zorder=4)
    else:
        ax.text(x, y - 0.12, label, ha="center", va="top", fontsize=6.4, fontweight="bold", linespacing=1.15, zorder=4)


def _dashed(ax, p0, p1, label):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=7, ls=(0, (3, 2)), color=INK, lw=0.7,
                                 shrinkA=0, shrinkB=0, zorder=3))
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    ax.text(mx, my, label, ha="center", va="center", fontsize=5.4, zorder=5,
            bbox=dict(fc="white", ec="none", pad=0.25))


def main() -> None:
    fig, ax = plt.subplots(figsize=(6.3, 6.0))
    ax.set_xlim(-1.1, 13.5)
    ax.set_ylim(0.0, 12.15)
    ax.axis("off")
    cx, ew, eh, step = 4.72, 5.3, 0.6, 0.83
    sx, sw, sh = 10.12, 3.25, 0.8
    pos = {}
    y = 10.75
    for code, _ in MAIN:
        pos[code] = (cx, y)
        y -= step
    pos["E"] = (cx, pos["U11"][1] - 1.0)
    for code, (_, ys) in SIDE.items():
        pos[code] = (sx, ys)

    ax.add_patch(Rectangle((1.85, pos["E"][1] - 0.6), 10.05, 11.95 - (pos["E"][1] - 0.6), fc="none", ec=INK, lw=1.0,
                           zorder=1))
    ax.text(6.87, 11.68, "Sistem KAGAMI", ha="center", va="center", fontsize=7.4, fontweight="bold")

    def edge_point(code, toward):
        (x, yc), (tx, ty) = pos[code], toward
        w, h = (sw, sh) if code in SIDE else (ew, eh)
        if code == "E":
            w = 3.2
        dx, dy = tx - x, ty - yc
        t = 1.0 / ((dx / (w / 2)) ** 2 + (dy / (h / 2)) ** 2) ** 0.5
        return x + dx * t, yc + dy * t

    for key, (label, xa, ya, links) in ACTORS.items():
        _stick(ax, xa, ya, label, left=xa < 6)
        anchor = (xa + (0.3 if xa < 6 else -0.3), ya + 0.34)
        for code in links:
            side = pos[code][0] - ew / 2 if xa < 6 else pos[code][0] + ew / 2
            ax.plot(*zip(anchor, (side, pos[code][1])), color=INK, lw=0.6, zorder=2)

    for code, label in MAIN:
        ax.add_patch(Ellipse(pos[code], ew, eh, fc="white", ec=INK, lw=0.8, zorder=3))
        ax.text(*pos[code], label, ha="center", va="center", fontsize=5.75, zorder=4)
    ax.add_patch(Ellipse(pos["E"], 3.2, eh, fc="white", ec=INK, lw=0.8, zorder=3))
    ax.text(*pos["E"], "Memeriksa kualitas data", ha="center", va="center", fontsize=5.75, zorder=4)
    for code, (label, _) in SIDE.items():
        ax.add_patch(Ellipse(pos[code], sw, sh, fc="white", ec=INK, lw=0.8, zorder=3))
        ax.text(*pos[code], label, ha="center", va="center", fontsize=5.6, linespacing=1.1, zorder=4)

    for base, inc in INCLUDE:
        _dashed(ax, edge_point(base, pos[inc]), edge_point(inc, pos[base]), "«include»")
    for ext, base in EXTEND:
        _dashed(ax, edge_point(ext, pos[base]), edge_point(base, pos[ext]), "«extend»")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "use_case.png", dpi=300)
    fig.savefig(OUT / "use_case.pdf")
    plt.close(fig)
    print("[figures] use_case.png/.pdf")


if __name__ == "__main__":
    main()
