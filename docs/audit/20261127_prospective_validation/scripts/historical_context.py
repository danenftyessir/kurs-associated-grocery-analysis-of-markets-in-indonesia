"""Validasi prospektif: letak metrik satu putaran maju di antara origin periode uji 2024+ (DESKRIPTIF, bukan aturan keputusan).

Tidak mengubah prediksi, ambang, label, atau evaluator beku. Hanya membaca:
- `data/interim/direction_tuned_preds.parquet` (C1t = C1-tuned, origin ≥ 2024-01-01, baris y ≠ 0, naik bila p_up ≥ 0,5,
  aturan yang sama dengan kolom pred_up prediksi maju);
- `docs/audit/20261126_k4_risiko_material/hasil/k4_test_per_origin.csv` (AP per origin K4-E80 dan C1-tuned);
- keluaran evaluator beku putaran itu (`a_forward_eval_<tag>_metrics.csv`, `k4_forward_eval_<tag>_ranking.csv`).

Pemakaian (dari root project):
  python -X utf8 docs/audit/20261127_prospective_validation/scripts/historical_context.py --tag 2026-11-27
→ hasil/historical_context_<tag>.csv
"""
from __future__ import annotations

import argparse
import os

import pandas as pd
from sklearn.metrics import f1_score

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "hasil")
AUD = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(AUD, "..", ".."))
TEST_START = "2024-01-01"


def c1t_per_origin() -> pd.DataFrame:
    d = pd.read_parquet(os.path.join(ROOT, "data", "interim", "direction_tuned_preds.parquet"))
    d = d[(d.model == "C1t") & (d.origin >= TEST_START) & d.y_true.notna() & (d.y_true != 0)]
    rows = []
    for (h, o), g in d.groupby(["horizon", "origin"]):
        yt, yp = (g.y_true > 0).astype(int), (g.p_up >= 0.5).astype(int)
        rows.append({"horizon": h, "origin": o, "macro_f1": f1_score(yt, yp, average="macro"),
                     "up_bias": yp.mean() - yt.mean()})
    return pd.DataFrame(rows)


def k4_per_origin() -> pd.DataFrame:
    k = pd.read_csv(os.path.join(AUD, "20261126_k4_risiko_material", "hasil", "k4_test_per_origin.csv"))
    return k.assign(d_ap=k.ap_k4_e80 - k.ap_c1t)[["horizon", "origin", "d_ap", "base_rate"]]


def forward_values(tag: str) -> dict:
    met = pd.read_csv(os.path.join(AUD, "jalur_a_macro_f1", "hasil", f"a_forward_eval_{tag}_metrics.csv"))
    base = met[met.model == "base"].set_index("horizon")
    rk = pd.read_csv(os.path.join(HERE, "..", "hasil", f"k4_forward_eval_{tag}_ranking.csv"))
    rk = rk[(rk.rows == "all") & (rk.target == "z_e80")]
    ap = rk.pivot(index="horizon", columns="score", values="ap")
    br = rk.groupby("horizon").base_rate.first()
    out = {}
    for h in base.index:
        out[(h, "macro_f1")] = base.loc[h, "macro_f1"]
        out[(h, "up_bias")] = base.loc[h, "share_up_pred"] - base.loc[h, "share_up_true"]
        out[(h, "d_ap")] = ap.loc[h, "k4_e80"] - ap.loc[h, "c1t"]
        out[(h, "base_rate")] = br.loc[h]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True, help="tanggal data terakhir putaran (nama berkas keluaran evaluator)")
    a = ap.parse_args()
    fw = forward_values(a.tag)
    hist = {"macro_f1": c1t_per_origin(), "up_bias": c1t_per_origin(), "d_ap": k4_per_origin(),
            "base_rate": k4_per_origin()}
    rows = []
    for (h, metric), value in sorted(fw.items()):
        g = hist[metric]
        s = g.loc[g.horizon == h, metric]
        rows.append({"horizon": h, "metric": metric, "forward": round(float(value), 4), "n_origin_test": len(s),
                     "test_p10": round(s.quantile(0.1), 4), "test_median": round(s.median(), 4),
                     "test_p90": round(s.quantile(0.9), 4), "percentile": round(float((s <= value).mean()), 2)})
    res = pd.DataFrame(rows)
    path = os.path.join(OUT, f"historical_context_{a.tag}.csv")
    if os.path.exists(path):
        raise SystemExit(f"{path} sudah ada; tidak menimpa")
    res.to_csv(path, index=False, lineterminator="\n")
    print(res.to_string(index=False))
    print(f"→ {os.path.relpath(path)}")


if __name__ == "__main__":
    main()
