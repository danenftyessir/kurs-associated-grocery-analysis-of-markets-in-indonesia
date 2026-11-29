"""Analisis tambahan untuk tanggapan feedback juri (2026-11-29). EKSPLORATIF, pasca-praregistrasi (tingkat bukti 3).

Hanya membaca artefak resmi (results/); tidak menulis ke results/. Keluaran ke docs/audit/20261129_feedback_juri/hasil/.

1. Dekomposisi varians respons provinsi B_ir = beta_i + delta_ir (driver e, h 4/8/12) menjadi komponen komoditas,
   provinsi, dan interaksi; setiap komponen dibandingkan dengan nilainya pada 499 replikasi plasebo geser-melingkar
   (placebo_stats), sehingga derau estimasi dikoreksi secara empiris.
2. Kepekaan pemilihan k terhadap linkage (Ward, average, complete), jarak (Euclidean, kosinus), dan normalisasi
   (z-score per kolom, satuan respons); ambang p95 plasebo dihitung ulang dengan prosedur yang sama untuk setiap varian.
3. Bacaan berdampingan interval resmi vs terkalibrasi plasebo (national_calibrated, 48 sel nasional e & w).
4. Daging ayam: studi peristiwa per episode dan cek ketahanan Tier 1 untuk beta_e(8).

Jalankan dari root project:  python -X utf8 docs/audit/20261129_feedback_juri/scripts/analisis_tambahan.py
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.metrics import silhouette_score

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parents[1] / "hasil"
spec = importlib.util.spec_from_file_location("kagami", ROOT / "src" / "__init__.py",
                                              submodule_search_locations=[str(ROOT / "src")])
mod = importlib.util.module_from_spec(spec)
sys.modules["kagami"] = mod
spec.loader.exec_module(mod)

from kagami.features.clustering import feature_matrix, replicate_feature_matrices  # noqa: E402
from kagami.utils.config import get_config  # noqa: E402

KS = [2, 3, 4, 5, 6]


# --------------------------------------------------------------------------- 1. dekomposisi varians
def _components(nat: pd.Series, dev: pd.DataFrame) -> dict[str, float]:
    """nat: beta_i per komoditas; dev: matriks delta (provinsi x komoditas, NaN boleh). B_ir = beta_i + delta_ir.

    Dekomposisi dua arah tanpa replikasi pada B (rerata kuadrat per sel): komoditas = var antar beta_i (rerata
    provinsi delta = 0), provinsi = var rerata delta antar komoditas, interaksi = sisa."""
    coms = [c for c in nat.index if c in dev.columns]
    B = dev[coms].add(nat[coms], axis=1)
    mu = np.nanmean(B.to_numpy())
    a = B.mean(axis=0) - mu                      # efek komoditas
    b = B.sub(B.mean(axis=0), axis=1).mean(axis=1)   # efek provinsi (rerata deviasi)
    resid = B.sub(B.mean(axis=0), axis=1).sub(b, axis=0)
    return {"commodity": float(np.mean(a ** 2)), "province": float(np.mean(b ** 2)),
            "interaction": float(np.nanmean(resid.to_numpy() ** 2))}


def decomposition(cfg, profiles: pd.DataFrame, placebo: pd.DataFrame, horizons=(4, 8, 12),
                  commodity_sets: dict[str, list[str]] | None = None) -> pd.DataFrame:
    rows = []
    for h in horizons:
        nat = profiles[(profiles.level == "national") & (profiles.driver == "e") & (profiles.horizon == h)]
        nat = nat.set_index("commodity")["estimate"]
        prov = profiles[(profiles.level == "province") & (profiles.driver == "e") & (profiles.horizon == h)
                        & (~profiles.shrunk.astype(bool))]
        dev = prov.pivot_table(index="unit", columns="commodity", values="estimate")
        pn = placebo[(placebo.level == "national") & (placebo.driver == "e") & (placebo.horizon == h)]
        pp = placebo[(placebo.level == "province") & (placebo.driver == "e") & (placebo.horizon == h)]
        pn_g = dict(tuple(pn.groupby("rep")))
        pp_g = dict(tuple(pp.groupby("rep")))
        for name, coms in (commodity_sets or {"semua": list(nat.index)}).items():
            obs = _components(nat[coms], dev[coms])
            null = []
            for rep in sorted(pp_g):
                if rep not in pn_g:
                    continue
                n_r = pn_g[rep].set_index("commodity")["estimate"]
                d_r = pp_g[rep].pivot_table(index="unit", columns="commodity", values="estimate")
                cs = [c for c in coms if c in n_r.index and c in d_r.columns]
                null.append(_components(n_r[cs], d_r[cs]))
            null = pd.DataFrame(null)
            for comp in ("commodity", "province", "interaction"):
                z = null[comp].to_numpy()
                rows.append({"horizon": h, "set": name, "component": comp, "observed": obs[comp],
                             "placebo_mean": float(z.mean()), "placebo_p95": float(np.percentile(z, 95)),
                             "excess": max(obs[comp] - float(z.mean()), 0.0),
                             "ratio_to_placebo": obs[comp] / float(z.mean()),
                             "p_placebo": (1 + int((z >= obs[comp]).sum())) / (1 + len(z)), "n_placebo": len(z)})
    out = pd.DataFrame(rows)
    tot = out.groupby(["horizon", "set"])["excess"].transform("sum")
    out["share_excess"] = np.where(tot > 0, out["excess"] / tot, np.nan)
    tot_obs = out.groupby(["horizon", "set"])["observed"].transform("sum")
    out["share_observed"] = out["observed"] / tot_obs
    return out


# --------------------------------------------------------------------------- 2. kepekaan clustering
def _zscore(X: np.ndarray) -> np.ndarray:
    X = np.asarray(X, float)
    sd = X.std(axis=0, ddof=0)
    sd[sd == 0] = 1.0
    return (X - X.mean(axis=0)) / sd


def _labels(X: np.ndarray, k: int, method: str, metric: str) -> np.ndarray:
    return fcluster(linkage(X, method=method, metric=metric), t=k, criterion="maxclust")


def _best(X: np.ndarray, method: str, metric: str) -> tuple[int, float]:
    best_k, best_s = 1, -np.inf
    for k in KS:
        lab = _labels(X, k, method, metric)
        if len(np.unique(lab)) < 2:
            continue
        s = float(silhouette_score(X, lab, metric=metric))
        if s > best_s:
            best_k, best_s = k, s
    return (best_k, best_s) if np.isfinite(best_s) else (1, np.nan)


def clustering_sensitivity(cfg, response_features: pd.DataFrame, placebo: pd.DataFrame) -> pd.DataFrame:
    X_raw = feature_matrix(cfg, response_features, standardize=False).to_numpy()
    P_raw = replicate_feature_matrices(cfg, placebo, standardize=False)
    variants = [("ward", "euclidean"), ("average", "euclidean"), ("complete", "euclidean"),
                ("average", "cosine"), ("complete", "cosine")]
    rows = []
    for scale in ("zscore", "satuan respons"):
        f = _zscore if scale == "zscore" else (lambda A: np.asarray(A, float))
        X = f(X_raw)                     # semua kolom ikut, sama dengan task2.run (kolom konstan = 0 setelah z-score)
        P = [f(A) for A in P_raw]
        for method, metric in variants:
            if metric == "cosine":           # kosinus tak terdefinisi untuk vektor nol
                X_ok = np.linalg.norm(X, axis=1) > 0
                if not X_ok.all():
                    continue
            k_star, s_star = _best(X, method, metric)
            null = np.array([_best(A, method, metric)[1] for A in P])
            p95 = float(np.nanpercentile(null, 95))
            rows.append({"scaling": scale, "linkage": method, "distance": metric, "k_best": k_star,
                         "silhouette_max": s_star, "placebo_p95": p95,
                         "p_placebo": (1 + int(np.sum(null >= s_star))) / (1 + np.isfinite(null).sum()),
                         "accepted": bool(s_star > p95)})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- 3. resmi vs terkalibrasi
def side_by_side(cfg, profiles: pd.DataFrame) -> pd.DataFrame:
    cal = pd.read_csv(ROOT / "results" / "task3" / "national_calibrated.csv")
    cal = cal[cal.driver.isin(["e", "w"])].copy()
    cal["official_excludes_zero"] = (cal.ci_prereg_low > 0) | (cal.ci_prereg_high < 0)
    cal["calibrated_excludes_zero"] = cal["ci_excludes_zero"].astype(bool)
    def cls(r):
        if r.official_excludes_zero and r.calibrated_excludes_zero:
            return "keduanya"
        if r.calibrated_excludes_zero:
            return "hanya terkalibrasi"
        if r.official_excludes_zero:
            return "hanya resmi"
        return "tidak keduanya"
    cal["status"] = cal.apply(cls, axis=1)
    return cal[["commodity", "driver", "horizon", "estimate", "ci_prereg_low", "ci_prereg_high", "ci_low", "ci_high",
                "p_value", "q_fdr", "status"]].sort_values(["status", "commodity", "driver", "horizon"])


# --------------------------------------------------------------------------- 4. daging ayam
def chicken(cfg) -> dict:
    ev = pd.read_parquet(ROOT / "results" / "task1" / "events.parquet")
    nat = ev[(ev.level == "national") & (ev.commodity == "daging_ayam") & (ev.horizon == 8)].copy()
    nat["outside"] = np.where(nat.dlog_price > nat.placebo_hi, "naik",
                              np.where(nat.dlog_price < nat.placebo_lo, "turun", "di dalam"))
    epi = pd.read_parquet(ROOT / "data" / "processed" / "drivers_weekly.parquet") if False else None  # noqa: F841
    rob = pd.read_csv(ROOT / "results" / "robustness.csv")
    r = rob[(rob.commodity == "daging_ayam") & (rob.driver == "e") & (rob.horizon == 8)]
    return {"events_h8": nat[["episode_id", "dlog_price", "placebo_lo", "placebo_hi", "placebo_p", "outside"]]
            .round(4).to_dict("records"),
            "robustness_e8": r[["check_id", "tier", "variant", "estimate", "ci_low", "ci_high", "baseline_estimate"]]
            .round(3).to_dict("records")}


def main() -> None:
    cfg = get_config()
    OUT.mkdir(parents=True, exist_ok=True)
    profiles = pd.read_parquet(ROOT / "results" / "task1" / "profiles.parquet")
    placebo = pd.read_parquet(ROOT / "results" / "task1" / "placebo_stats.parquet")
    rf = pd.read_parquet(ROOT / "results" / "task1" / "response_features.parquet")
    coms = list(cfg.commodities)
    sets = {"semua": coms,
            "tanpa cabai & bawang": [c for c in coms if c not in ("cabai_merah", "cabai_rawit", "bawang_merah",
                                                                    "bawang_putih")]}
    dec = decomposition(cfg, profiles, placebo, commodity_sets=sets)
    dec.to_csv(OUT / "dekomposisi_varians.csv", index=False)
    print("[dekomposisi]\n", dec.round(4).to_string())
    sbs = side_by_side(cfg, profiles)
    sbs.to_csv(OUT / "resmi_vs_terkalibrasi.csv", index=False)
    print("[resmi vs terkalibrasi]\n", sbs.round(3).to_string())
    print(sbs.status.value_counts())
    ch = chicken(cfg)
    (OUT / "daging_ayam.json").write_text(json.dumps(ch, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print("[daging ayam]", json.dumps(ch, indent=1, ensure_ascii=False, default=str))
    sens = clustering_sensitivity(cfg, rf, placebo)
    sens.to_csv(OUT / "kepekaan_clustering.csv", index=False)
    print("[clustering]\n", sens.round(4).to_string())


if __name__ == "__main__":
    main()
