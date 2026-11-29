"""Dekomposisi heterogenitas vs plasebo (WP-18) -- gerbang G-het. docs/METHODS.md §M2.1."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.linalg import LinAlgError, cho_factor, cho_solve
from scipy.optimize import minimize

from kagami.stats.meta import bh_fdr, dersimonian_laird, reml_tau2
from kagami.utils.config import Config

HET_STATISTICS = ("Q", "tau2", "I2")
PRIMARY_STATISTIC = "Q"          # H0-Het (PREREGISTRATION): Q per komoditas vs plasebo, BH antar komoditas
HETEROGENEITY_COLUMNS = ["commodity", "horizon", "statistic", "value", "p_placebo", "q_fdr"]
DECOMP_COMPONENTS = ("commodity", "province", "interaction")
DECOMP_COLUMNS = ["horizon", "component", "estimate", "placebo_mean", "placebo_p95", "p_placebo", "excess",
                  "share_excess", "n_placebo", "n_commodities", "n_cells"]


def _deviations(profiles: pd.DataFrame, horizon: int, driver: str) -> pd.DataFrame:
    d = profiles.loc[(profiles["level"] == "province") & (profiles["horizon"] == horizon)
                     & (profiles["driver"] == driver)]
    if "shrunk" in d.columns:
        d = d.loc[~d["shrunk"].astype(bool)]
    if "se" not in d.columns:
        raise KeyError("baris deviasi provinsi butuh kolom 'se' (SE cluster minggu) untuk Q/τ²; "
                       "placebo_stats provinsi wajib membawa 'se' (WP-16)")
    return d


def heterogeneity_stats(profiles: pd.DataFrame, horizon: int = 8, driver: str = "e") -> pd.DataFrame:
    """WP-18. Per komoditas dari δ(i,r,h) TANPA susut: Q, tau2, I2 (stats.meta.dersimonian_laird);
    lintas komoditas: rho_bar = rerata korelasi Pearson vektor deviasi provinsi antar pasangan komoditas
    (provinsi yang ada di kedua komoditas; pasangan dengan < 3 provinsi bersama dilewati).

    Input : baris level='province' (unit = province_id), driver, horizon, estimate, se (+ shrunk bila ada → hanya False).
            Bisa dipakai pada profiles asli maupun satu replikasi placebo_stats (yang harus membawa 'se').
    Output: commodity ('ALL' untuk rho_bar), horizon, statistic ∈ {Q, tau2, tau2_reml, I2, rho_bar}, value, n_provinces.
    tau2_reml = τ² REML (stats.meta.reml_tau2) berdampingan dengan τ² DL (WP-17; uji H0-Het tetap memakai Q).
    """
    d = _deviations(profiles, horizon, driver)
    rows = []
    for com, g in d.groupby("commodity", sort=True):
        est, var = g["estimate"].to_numpy(float), g["se"].to_numpy(float) ** 2
        r = dersimonian_laird(est, var)
        for stat, val in (("Q", r.Q), ("tau2", r.tau2), ("tau2_reml", reml_tau2(est, var)), ("I2", r.I2)):
            rows.append({"commodity": com, "horizon": horizon, "statistic": stat, "value": val,
                         "n_provinces": r.k})
    W = d.pivot_table(index="unit", columns="commodity", values="estimate", aggfunc="first")
    cors = []
    cols = list(W.columns)
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            pair = W[[cols[i], cols[j]]].dropna()
            if len(pair) >= 3 and pair.std().gt(0).all():
                cors.append(np.corrcoef(pair.iloc[:, 0], pair.iloc[:, 1])[0, 1])
    rows.append({"commodity": "ALL", "horizon": horizon, "statistic": "rho_bar",
                 "value": float(np.mean(cors)) if cors else np.nan, "n_provinces": int(W.shape[0])})
    return pd.DataFrame(rows, columns=["commodity", "horizon", "statistic", "value", "n_provinces"])


def placebo_pvalues(cfg: Config, observed: pd.DataFrame, placebo: pd.DataFrame) -> pd.DataFrame:
    """WP-18. p_placebo = (1 + #{plasebo >= aktual}) / (1 + R) per (komoditas, horizon, statistik), satu sisi atas;
    q_fdr = BH antar komoditas per statistik (H0-Het memakai statistik Q, params.inference.fdr_q).

    observed: keluaran heterogeneity_stats pada data asli; placebo: keluaran yang sama per replikasi + kolom rep.
    R = jumlah replikasi plasebo dengan nilai terhingga untuk sel itu (dilaporkan di kolom n_placebo).
    Output: artefak 'heterogeneity' (+ n_provinces, n_placebo, reject = q_fdr <= fdr_q untuk statistik Q).
    """
    key = ["commodity", "horizon", "statistic"]
    null = placebo[key + ["value"]].rename(columns={"value": "null"})
    m = observed.merge(null, on=key, how="left")
    m["ge"] = (m["null"] >= m["value"]) & np.isfinite(m["null"])
    m["fin"] = np.isfinite(m["null"])
    agg = m.groupby(key, sort=False).agg(n_ge=("ge", "sum"), n_placebo=("fin", "sum")).reset_index()
    out = observed.merge(agg, on=key, how="left")
    out["n_placebo"] = out["n_placebo"].fillna(0).astype(int)
    out["p_placebo"] = np.where(out["n_placebo"] > 0, (1 + out["n_ge"]) / (1 + out["n_placebo"]), np.nan)
    out.loc[~np.isfinite(out["value"]), "p_placebo"] = np.nan
    out["q_fdr"] = np.nan
    for stat, g in out.groupby("statistic"):
        ok = g["p_placebo"].notna()
        if ok.any():
            out.loc[g.index[ok], "q_fdr"] = bh_fdr(g.loc[ok, "p_placebo"].to_numpy())
    fdr_q = float(cfg.params["inference"]["fdr_q"])
    out["reject"] = (out["statistic"] == PRIMARY_STATISTIC) & (out["q_fdr"] <= fdr_q)
    extra = [c for c in ("n_provinces", "n_placebo", "reject") if c in out.columns]
    return out[HETEROGENEITY_COLUMNS + extra]


def crossed_reml(y: np.ndarray, fixed: np.ndarray, random: np.ndarray, noise: np.ndarray) -> tuple[float, float]:
    """D-182. REML (σ²_acak, σ²_sisa) untuk y = Xβ + Zb + c + e: X = dummy kelompok `fixed` (efek tetap), b ~ N(0, σ²_acak)
    per kelompok `random` (bersilang dengan `fixed`), c ~ N(0, σ²_sisa) per sel (interaksi), Var(e) = diag(noise) diketahui.

    Sel berderau besar otomatis berbobot kecil (Var(y) = σ²_acak·ZZ' + σ²_sisa·I + diag(noise)). Optimasi L-BFGS-B dengan batas
    bawah 0 dari tiga titik awal; baris dengan y/noise tidak terhingga dibuang."""
    y, noise = np.asarray(y, float), np.asarray(noise, float)
    ok = np.isfinite(y) & np.isfinite(noise) & (noise > 0)
    y, noise = y[ok], noise[ok]
    fx, rx = pd.factorize(np.asarray(fixed)[ok])[0], pd.factorize(np.asarray(random)[ok])[0]
    n = len(y)
    X = np.zeros((n, fx.max() + 1))
    X[np.arange(n), fx] = 1.0
    Z = np.zeros((n, rx.max() + 1))
    Z[np.arange(n), rx] = 1.0
    ZZ = Z @ Z.T

    def nll(theta: np.ndarray) -> float:
        V = theta[0] * ZZ + np.diag(theta[1] + noise)
        try:
            cV = cho_factor(V, lower=True)
            cX = cho_factor(X.T @ cho_solve(cV, X), lower=True)
        except LinAlgError:
            return 1e300
        beta = cho_solve(cX, X.T @ cho_solve(cV, y))
        r = y - X @ beta
        return float(np.log(np.diag(cV[0])).sum() + np.log(np.diag(cX[0])).sum() + 0.5 * r @ cho_solve(cV, r))

    scale = max(float(np.var(y)), 1e-12)
    best = None
    for start in ((0.1 * scale, 0.1 * scale), (0.01 * scale, 0.5 * scale), (0.5 * scale, 0.01 * scale)):
        res = minimize(nll, np.array(start), method="L-BFGS-B", bounds=[(0.0, None), (0.0, None)])
        if best is None or res.fun < best.fun:
            best = res
    return float(best.x[0]), float(best.x[1])


def _decomp_components(nat: pd.Series, nat_var: pd.Series, dev: pd.DataFrame, dev_var: pd.Series) -> dict[str, float]:
    """σ² komoditas (τ² REML antar β̂ nasional) dan σ² provinsi & interaksi (REML bersilang pada δ̂ provinsi)."""
    coms = [c for c in nat.index if c in nat_var.index and np.isfinite(nat.get(c, np.nan))]
    out = {"commodity": reml_tau2(nat[coms].to_numpy(), nat_var[coms].to_numpy())}
    d = dev[dev["commodity"].isin(coms)]
    v = dev_var.reindex(pd.MultiIndex.from_frame(d[["commodity", "unit"]])).to_numpy()
    out["province"], out["interaction"] = crossed_reml(d["estimate"].to_numpy(), d["commodity"].to_numpy(),
                                                       d["unit"].to_numpy(), v)
    return out


def _decomp_rows(level: str, df: pd.DataFrame, driver: str, horizons: tuple[int, ...]) -> pd.DataFrame:
    d = df[(df["level"] == level) & (df["driver"] == driver) & (df["horizon"].isin(horizons))].copy()
    if "shrunk" in d.columns:
        d = d[~d["shrunk"].astype(bool)]
    d["unit"] = d["unit"].astype(str)
    return d


def variance_decomposition(profiles: pd.DataFrame, placebo: pd.DataFrame, horizons: tuple[int, ...] = (4, 8, 12),
                           driver: str = "e") -> pd.DataFrame:
    """EKSPLORATIF (D-182). Dekomposisi varians respons provinsi B_ir = β_i + δ_ir menjadi komponen komoditas, provinsi
    (sama untuk semua komoditas), dan interaksi komoditas × provinsi, berbobot presisi, semua komoditas (tanpa subset).

    Varians derau tiap sel = varians estimasi sel itu lintas replikasi `placebo_stats`. σ²_commodity = τ² REML antar β̂ nasional;
    σ²_province, σ²_interaction = `crossed_reml` pada δ̂ provinsi mentah (`shrunk = False`) dengan efek tetap komoditas. Null = estimator
    yang sama pada setiap replikasi plasebo yang memuat semua komoditas (varians derau sama). p = (1 + #null ≥ asli)/(1 + R),
    excess = max(asli − rerata null, 0), share_excess = porsi excess per horizon. -> artefak `variance_decomposition`.
    """
    nat, prov = _decomp_rows("national", profiles, driver, horizons), _decomp_rows("province", profiles, driver, horizons)
    pn, pp = _decomp_rows("national", placebo, driver, horizons), _decomp_rows("province", placebo, driver, horizons)
    rows = []
    for h in horizons:
        nat_h = nat[nat["horizon"] == h].set_index("commodity")["estimate"]
        pn_h, pp_h = pn[pn["horizon"] == h], pp[pp["horizon"] == h]
        nat_var = pn_h.groupby("commodity")["estimate"].var()
        dev_var = pp_h.groupby(["commodity", "unit"])["estimate"].var()
        coms = [c for c in nat_h.index if c in nat_var.index]
        dev = prov[(prov["horizon"] == h) & prov["commodity"].isin(coms)][["commodity", "unit", "estimate"]]
        obs = _decomp_components(nat_h[coms], nat_var, dev, dev_var)
        reps = sorted(set.intersection(*[set(pn_h.loc[pn_h["commodity"] == c, "rep"]) for c in coms]))
        pn_g, pp_g = dict(tuple(pn_h.groupby("rep"))), dict(tuple(pp_h.groupby("rep")))
        null = pd.DataFrame([_decomp_components(pn_g[r].set_index("commodity")["estimate"], nat_var,
                                                pp_g[r][pp_g[r]["commodity"].isin(coms)][["commodity", "unit", "estimate"]],
                                                dev_var) for r in reps if r in pp_g])
        for comp in DECOMP_COMPONENTS:
            z = null[comp].to_numpy(float)
            rows.append({"horizon": h, "component": comp, "estimate": obs[comp], "placebo_mean": float(z.mean()),
                         "placebo_p95": float(np.percentile(z, 95)),
                         "p_placebo": (1 + int((z >= obs[comp]).sum())) / (1 + len(z)),
                         "excess": max(obs[comp] - float(z.mean()), 0.0), "n_placebo": len(z),
                         "n_commodities": len(coms), "n_cells": len(dev)})
    out = pd.DataFrame(rows)
    tot = out.groupby("horizon")["excess"].transform("sum")
    out["share_excess"] = np.where(tot > 0, out["excess"] / tot, np.nan)
    return out[DECOMP_COLUMNS]
