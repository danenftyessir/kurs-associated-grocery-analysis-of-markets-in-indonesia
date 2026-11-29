"""Studi kasus episode pelemahan rupiah 2026 (makalah versi Google Doc, Subbab 5.7, D-186). Tidak ada estimasi baru.

Skrip hanya membaca artefak resmi yang dibekukan:
- `episodes`       : tanggal episode depresiasi (dipilih episode terakhir yang hasil 8 minggunya sudah teramati),
- `drivers_weekly` : kurs JISDOR mingguan (besar pelemahan rupiah pada jendela yang sama dengan perubahan harga),
- `events`         : perubahan log harga nasional p(s+8) − p(s−1) per episode dan rentang 95% jendela tanpa episode,
- `profiles`       : PT(8) nasional dengan interval resmi praregistrasi,
- `panel_weekly`   : median harga antarprovinsi pada minggu sebelum episode (untuk mengubah persen ke Rupiah).

Rentang yang konsisten dengan asosiasi kurs memakai rumus skenario yang sama dengan Tabel 25 makalah dan tabel batas Rupiah
`results/findings.md`, yaitu `viz.plots.scenario_change`: 100·(exp(PT(8)·ln(1 + x/100)) − 1), dengan x = pelemahan rupiah
dari minggu sebelum episode sampai 8 minggu sesudah awal episode. Ini skenario bersyarat dari pola historis, bukan ramalan dan
bukan dekomposisi sebab-akibat: perubahan di luar rentang hanya berarti tidak konsisten dengan asosiasi kurs historis.

Jalankan dari root project:  python docs/paper/scripts/make_figure_kasus_2026.py
Keluaran: docs/paper/figures/kasus_2026.png (300 dpi), kasus_2026.pdf, dan kasus_2026.csv (angka untuk teks makalah).
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "paper" / "figures"

spec = importlib.util.spec_from_file_location("kagami", ROOT / "src" / "__init__.py",
                                              submodule_search_locations=[str(ROOT / "src")])
mod = importlib.util.module_from_spec(spec)
sys.modules["kagami"] = mod
spec.loader.exec_module(mod)

from kagami.utils.config import Config  # noqa: E402
from kagami.utils.io import read_artifact  # noqa: E402
from kagami.viz.plots import scenario_change  # noqa: E402
from kagami.viz.style import BLUE, ORANGE  # noqa: E402

CFG = Config(root=ROOT)
H = 8
NAMES = {"beras": "Beras", "bawang_putih": "Bawang putih", "gula_pasir": "Gula pasir", "daging_sapi": "Daging sapi",
         "daging_ayam": "Daging ayam", "telur_ayam": "Telur ayam", "minyak_goreng": "Minyak goreng",
         "bawang_merah": "Bawang merah", "cabai_merah": "Cabai merah", "cabai_rawit": "Cabai rawit"}
UNIT = {"minyak_goreng": "liter"}
MONTHS = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November",
          "Desember"]
DARK, GREY, BAND = "#2c2c2a", "#5f5e5a", "#d6d4cd"
MINUS = "−"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7.5, "axes.titlesize": 7.8, "axes.labelsize": 7.5,
    "xtick.labelsize": 6.8, "ytick.labelsize": 7.0, "legend.fontsize": 6.8, "axes.spines.top": False,
    "axes.spines.right": False, "axes.spines.left": False, "axes.edgecolor": GREY, "axes.linewidth": 0.6,
    "xtick.major.width": 0.6, "ytick.major.width": 0, "text.color": DARK, "axes.labelcolor": DARK,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.04, "pdf.fonttype": 42,
})


def _num(v: float, dec: int = 1, sign: bool = False) -> str:
    """Angka format Indonesia: desimal koma, ribuan titik, minus tipografis."""
    s = f"{abs(v):,.{dec}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return (MINUS if v < 0 else ("+" if sign and v > 0 else "")) + s


def _rp(v: float) -> str:
    return (MINUS if v < 0 else "+") + "Rp" + _num(abs(round(v)), 0)


def _date(ts: pd.Timestamp) -> str:
    return f"{ts.day} {MONTHS[ts.month - 1]} {ts.year}"


def case_table() -> tuple[pd.DataFrame, dict]:
    """Tabel per komoditas untuk episode 2026 terakhir yang hasil 8 minggunya sudah teramati."""
    ep = read_artifact(CFG, "episodes")
    ev = read_artifact(CFG, "events")
    prof = read_artifact(CFG, "profiles")
    drv = read_artifact(CFG, "drivers_weekly")
    pan = read_artifact(CFG, "panel_weekly")

    ep["start_week"] = pd.to_datetime(ep["start_week"])
    nat = ev[(ev["level"] == "national") & (ev["horizon"] == H)]
    observed = set(nat.loc[nat["dlog_price"].notna(), "episode_id"])
    freeze_year = pd.Timestamp(str(CFG.params["period"]["freeze"])).year
    cand = ep[(ep["start_week"].dt.year == freeze_year) & ep["episode_id"].isin(observed)]
    if cand.empty:
        raise SystemExit(f"tidak ada episode {freeze_year} dengan hasil {H} minggu yang sudah teramati")
    row = cand.sort_values("start_week").iloc[-1]
    s = row["start_week"]
    pre, post = s - pd.Timedelta(weeks=1), s + pd.Timedelta(weeks=H)

    e = drv.assign(week=pd.to_datetime(drv["week"])).set_index("week")["log_e"]
    x_pct = 100.0 * np.expm1(e[post] - e[pre])                  # pelemahan rupiah pada jendela yang sama
    jisdor = (float(np.exp(e[pre])), float(np.exp(e[post])))

    pt = prof[(prof["level"] == "national") & (prof["unit"].astype(str) == "ALL") & (prof["driver"] == "PT")
              & (prof["horizon"] == H)].set_index("commodity")
    pan = pan.assign(week=pd.to_datetime(pan["week"]))
    base = pan[(pan["week"] == pre) & pan["price"].notna()].groupby("commodity")["price"].median()
    sel = nat[nat["episode_id"] == row["episode_id"]].set_index("commodity")

    rows = []
    for c in NAMES:
        if c not in sel.index or c not in pt.index:
            continue
        actual = 100.0 * float(np.expm1(sel.loc[c, "dlog_price"]))
        lo, hi = scenario_change(pt.loc[c, "ci_low"], x_pct), scenario_change(pt.loc[c, "ci_high"], x_pct)
        mid = scenario_change(pt.loc[c, "estimate"], x_pct)
        b = float(base[c])
        status = "di atas rentang" if actual > hi else ("di bawah rentang" if actual < lo else "di dalam rentang")
        beyond = actual - hi if actual > hi else (actual - lo if actual < lo else 0.0)
        rows.append({
            "commodity": c, "label": NAMES[c], "unit": UNIT.get(c, "kg"), "base_price": b,
            "actual_pct": actual, "actual_rp": actual / 100 * b,
            "fx_mid_pct": mid, "fx_lo_pct": lo, "fx_hi_pct": hi, "fx_lo_rp": lo / 100 * b, "fx_hi_rp": hi / 100 * b,
            "status": status, "beyond_pct": beyond, "beyond_rp": beyond / 100 * b,
            "placebo_lo_pct": 100.0 * float(np.expm1(sel.loc[c, "placebo_lo"])),
            "placebo_hi_pct": 100.0 * float(np.expm1(sel.loc[c, "placebo_hi"])),
            "placebo_p": float(sel.loc[c, "placebo_p"]),
        })
    tab = pd.DataFrame(rows)
    tab["width"] = tab["fx_hi_pct"] - tab["fx_lo_pct"]
    meta = {"episode_id": int(row["episode_id"]), "start": s, "end": pd.Timestamp(row["end_week"]), "pre": pre,
            "post": post, "x_pct": float(x_pct), "jisdor_pre": jisdor[0], "jisdor_post": jisdor[1]}
    return tab.sort_values("width").reset_index(drop=True), meta


def figure(tab: pd.DataFrame, meta: dict) -> plt.Figure:
    n = len(tab)
    fig, ax = plt.subplots(figsize=(6.3, 0.30 * n + 1.35))
    y = np.arange(n)[::-1]
    for yi, r in zip(y, tab.itertuples()):
        ax.barh(yi, r.fx_hi_pct - r.fx_lo_pct, left=r.fx_lo_pct, height=0.46, color=BAND, edgecolor="none", zorder=1)
        color = BLUE if r.status == "di dalam rentang" else ORANGE
        ax.plot(r.actual_pct, yi, "o", ms=6.2, color=color, markeredgecolor="white", markeredgewidth=1.1, zorder=3)
    ax.axvline(0, color=GREY, lw=0.6, zorder=0)
    ax.set_yticks(y, [f"{r.label} ({r.unit})" for r in tab.itertuples()])
    ax.tick_params(axis="y", length=0, pad=4)
    lo = min(tab["fx_lo_pct"].min(), tab["actual_pct"].min())
    hi = max(tab["fx_hi_pct"].max(), tab["actual_pct"].max())
    ax.set_xlim(np.floor(lo / 5) * 5 - 1, np.ceil(hi / 5) * 5 + 1)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: _num(v, 0, sign=True) + "%"))
    ax.grid(axis="x", color="#e7e5df", lw=0.5, zorder=0)
    ax.set_xlabel(f"perubahan harga eceran nasional {H} minggu (%)")

    # dua kolom Rupiah di kanan: perubahan aktual dan rentang yang konsisten dengan kurs (label langsung, tinta teks)
    tx1, tx2 = 1.03, 1.20
    for x0, head in ((tx1, "Aktual"), (tx2, "Rentang konsisten dengan kurs")):
        ax.annotate(head, (x0, 1.0), xycoords="axes fraction", xytext=(0, 3), textcoords="offset points", ha="left",
                    va="bottom", fontsize=6.8, color=GREY, fontweight="bold")
    for yi, r in zip(y, tab.itertuples()):
        ax.annotate(_rp(r.actual_rp), (tx1, yi), xycoords=("axes fraction", "data"), ha="left", va="center",
                    fontsize=6.8, color=DARK, fontweight="bold" if r.status != "di dalam rentang" else "normal")
        ax.annotate(f"{_rp(r.fx_lo_rp)}..{_rp(r.fx_hi_rp)}", (tx2, yi), xycoords=("axes fraction", "data"), ha="left",
                    va="center", fontsize=6.8, color=DARK)
    ax.set_ylim(-0.6, n - 0.4)

    # judul & subjudul di atas kepala kolom (offset titik, tidak bergantung tinggi gambar)
    title = (f"Episode pelemahan rupiah {MONTHS[meta['start'].month - 1]}–{MONTHS[meta['end'].month - 1]} "
             f"{meta['start'].year}")
    sub = (f"Antara {_date(meta['pre'])} dan {_date(meta['post'])}, rupiah melemah {_num(meta['x_pct'], 1)}% "
           f"(Rp{_num(meta['jisdor_pre'], 0)} → Rp{_num(meta['jisdor_post'], 0)} per dolar AS).\n"
           "Rupiah per kg atau liter dihitung dari median harga antarprovinsi pada minggu sebelum episode.")
    ax.annotate(sub, (0, 1.0), xycoords="axes fraction", xytext=(0, 16), textcoords="offset points", ha="left",
                va="bottom", fontsize=6.8, color=GREY, linespacing=1.3)
    ax.annotate(title, (0, 1.0), xycoords="axes fraction", xytext=(0, 42), textcoords="offset points", ha="left",
                va="bottom", fontsize=8.4, fontweight="bold", color=DARK)

    handles = [Patch(facecolor=BAND, edgecolor="none", label="rentang 95% yang konsisten dengan asosiasi kurs historis"),
               Line2D([], [], marker="o", ls="", ms=6, color=BLUE, markeredgecolor="white", label="aktual, di dalam rentang"),
               Line2D([], [], marker="o", ls="", ms=6, color=ORANGE, markeredgecolor="white",
                      label="aktual, di luar rentang")]
    h_pt = ax.get_position().height * fig.get_figheight() * 72          # tinggi sumbu dalam titik: legenda di bawah label x
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.0, -40 / h_pt), ncol=3, frameon=False,
              handletextpad=0.4, columnspacing=1.2, borderaxespad=0)
    ax.annotate("Skenario bersyarat dari pola historis, bukan ramalan. Asosiasi historis, bukan sebab-akibat. "
                "Sumber: dataset turunan PIHPS dan JISDOR (Bank Indonesia), artefak KAGAMI.", (0, 0),
                xycoords="axes fraction", xytext=(0, -60), textcoords="offset points", ha="left", va="top",
                fontsize=6.2, color=GREY)
    return fig


def main() -> None:
    tab, meta = case_table()
    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["commodity", "label", "unit", "base_price", "actual_pct", "actual_rp", "fx_mid_pct", "fx_lo_pct", "fx_hi_pct",
            "fx_lo_rp", "fx_hi_rp", "status", "beyond_pct", "beyond_rp", "placebo_lo_pct", "placebo_hi_pct", "placebo_p"]
    out = tab[cols].copy()
    out.insert(0, "episode_id", meta["episode_id"])
    out.insert(1, "window", f"{meta['pre'].date()}..{meta['post'].date()}")
    out.insert(2, "rupiah_weaken_pct", round(meta["x_pct"], 4))
    out.round(4).to_csv(OUT / "kasus_2026.csv", index=False, lineterminator="\n")
    fig = figure(tab, meta)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"kasus_2026.{ext}", dpi=300)
    plt.close(fig)
    print(f"[kasus_2026] episode {meta['episode_id']} ({meta['start'].date()}..{meta['end'].date()}), jendela "
          f"{meta['pre'].date()}..{meta['post'].date()}, rupiah melemah {meta['x_pct']:.2f}% "
          f"(Rp{meta['jisdor_pre']:,.0f} -> Rp{meta['jisdor_post']:,.0f})")
    show = tab[["label", "base_price", "actual_pct", "actual_rp", "fx_lo_pct", "fx_hi_pct", "fx_lo_rp", "fx_hi_rp",
                "status", "beyond_rp", "placebo_p"]]
    print(show.round(2).to_string(index=False))
    print(f"[kasus_2026] -> {OUT / 'kasus_2026.png'} (.pdf, .csv)")


if __name__ == "__main__":
    main()
