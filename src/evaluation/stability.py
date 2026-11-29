"""Stabilitas klaster: K-Means ARI, ko-asignasi bootstrap, Jaccard per klaster (WP-20). docs/METHODS.md §M2.4."""

from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

from kagami.models.clustering import ward_labels
from kagami.stats.meta import holm
from kagami.utils.config import Config

CLUSTER_COLUMNS = ["province_id", "method", "k", "cluster", "jaccard", "weak"]


def kmeans_agreement(cfg: Config, X: np.ndarray, ward: np.ndarray, k: int) -> tuple[np.ndarray, float]:
    """WP-20. KMeans(k-means++, n_init=50, random_state=cfg.seed); ARI vs Ward (sklearn.metrics).

    k = 1 -> semua label 0 dan ARI = 1 (partisi trivial identik). n_init = params.clustering.kmeans_restarts.
    """
    X = np.asarray(X, float)
    if k <= 1:
        return np.zeros(len(X), dtype=int), 1.0
    km = KMeans(n_clusters=k, init="k-means++", n_init=int(cfg.params["clustering"]["kmeans_restarts"]),
                random_state=cfg.seed).fit(X)
    return km.labels_, float(adjusted_rand_score(ward, km.labels_))


def _jaccard_max(members: np.ndarray, labels: np.ndarray) -> float:
    """Jaccard maksimum antara himpunan `members` (boolean) dan setiap klaster pada `labels` (Hennig 2007)."""
    best = 0.0
    for c in np.unique(labels):
        other = labels == c
        union = (members | other).sum()
        best = max(best, (members & other).sum() / union if union else 0.0)
    return best


def bootstrap_stability(cfg: Config, X_boot: list[np.ndarray], ward: np.ndarray, k: int,
                        ids: Sequence[int] | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """WP-20. Klaster ulang tiap replikasi bootstrap Task 1 -> matriks ko-asignasi (artefak 'coassign')
    dan Jaccard maksimum per klaster asli (Hennig 2007); jaccard < 0.6 -> weak=True (artefak 'clusters').

    X_boot: matriks fitur (provinsi x fitur, terstandardisasi) per replikasi; Ward diulang dengan k yang sama.
    coassign: semua pasangan (province_i, province_j) termasuk diagonal, share = porsi replikasi yang menempatkan
    keduanya dalam klaster yang sama. clusters: satu baris per provinsi (method='ward'), cluster = 'K1', 'K2', ...
    (label netral menurut kemunculan pertama), jaccard = rerata atas replikasi dari Jaccard maksimum klaster asli
    provinsi itu, weak = jaccard < params.clustering.jaccard_weak. ids = province_id tiap baris (default 1..n).
    """
    n = len(ward)
    ids = list(range(1, n + 1)) if ids is None else list(ids)
    same = np.zeros((n, n))
    jac = {c: [] for c in np.unique(ward)}
    for Xb in X_boot:
        lab = ward_labels(np.asarray(Xb, float), k)
        same += lab[:, None] == lab[None, :]
        for c in jac:
            jac[c].append(_jaccard_max(ward == c, lab))
    share = same / max(len(X_boot), 1)
    coassign = pd.DataFrame({"province_i": np.repeat(ids, n), "province_j": np.tile(ids, n), "share": share.ravel()})
    weak_below = float(cfg.params["clustering"]["jaccard_weak"])
    stab = {c: float(np.mean(v)) if v else np.nan for c, v in jac.items()}
    clusters = pd.DataFrame({
        "province_id": ids, "method": "ward", "k": k, "cluster": [f"K{int(c) + 1}" for c in ward],
        "jaccard": [stab[c] for c in ward]})
    clusters["weak"] = clusters["jaccard"] < weak_below
    return coassign, clusters[CLUSTER_COLUMNS]


def _ari_row(name: str, labels: pd.Series, groups: pd.Series) -> dict:
    g = groups.reindex(labels.index)
    ok = g.notna()
    ari = float(adjusted_rand_score(labels[ok], g[ok])) if ok.sum() > 1 else np.nan
    return {"partition": name, "ari": ari, "n_groups": int(g[ok].nunique())}


def compare_partitions(cfg: Config, labels: pd.Series, n_kota: pd.Series | None = None) -> pd.DataFrame:
    """WP-20. Interpretasi: ARI klaster vs zona HET beras, Jawa vs luar Jawa, kuantil n_kota
    (cek artefak desain sampling). Label klaster netral K1, K2, ...
    -> artefak 'partition_compare' (partition, ari, n_groups).

    labels: label klaster (index = province_id). n_kota (opsional, index = province_id): jumlah kota sampel PIHPS;
    dibagi menjadi tiga kelompok kuantil (rank-based); tanpa n_kota (U15) baris itu dilewati. Tambahan: 7 wilayah.
    Klaster tunggal (k = 1) -> ari = NaN ("tidak berlaku"), bukan 0 yang terbaca "tidak cocok" (U106).
    """
    reg = cfg.regions.set_index("province_id")
    rows = [_ari_row("het_zone_beras", labels, reg["het_zone_beras"]),
            _ari_row("java_vs_outside", labels, reg["java"]),
            _ari_row("region_7", labels, reg["region"])]
    if n_kota is not None and n_kota.notna().sum() >= 3:
        tercile = pd.qcut(n_kota.rank(method="first"), 3, labels=False)
        rows.append(_ari_row("n_kota_tercile", labels, tercile))
    out = pd.DataFrame(rows, columns=["partition", "ari", "n_groups"])
    if labels.nunique(dropna=True) < 2:
        out["ari"] = np.nan
    return out


SENSITIVITY_SCALINGS = ("zscore", "raw", "noise")          # D-182: z-score resmi, satuan respons, skala derau plasebo
SENSITIVITY_METHODS = (("ward", "euclidean"), ("average", "euclidean"), ("complete", "euclidean"),
                       ("average", "cosine"), ("complete", "cosine"))
SENSITIVITY_COLUMNS = ["scaling", "linkage", "distance", "k_best", "silhouette_max", "placebo_p95", "p_placebo",
                       "p_holm", "accepted", "n_placebo"]


def _zscore_cols(X: np.ndarray) -> np.ndarray:
    sd = X.std(axis=0)
    return np.where(sd > 0, (X - X.mean(axis=0)) / np.where(sd > 0, sd, 1.0), 0.0)


def _best_k(X: np.ndarray, ks: Sequence[int], method: str, metric: str) -> tuple[int, float]:
    if metric == "cosine" and (np.linalg.norm(X, axis=1) == 0).any():
        return 1, np.nan                                   # kosinus tak terdefinisi untuk vektor nol
    Z = linkage(X, method=method, metric=metric)
    best_k, best_s = 1, -np.inf
    for k in ks:
        if k < 2 or k >= len(X):
            continue
        lab = fcluster(Z, t=k, criterion="maxclust")
        if len(np.unique(lab)) < 2:
            continue
        sc = float(silhouette_score(X, lab, metric=metric))
        if sc > best_s:
            best_k, best_s = k, sc
    return (best_k, best_s) if np.isfinite(best_s) else (1, np.nan)


def linkage_sensitivity(cfg: Config, X_raw: np.ndarray, placebo_raw: list[np.ndarray]) -> pd.DataFrame:
    """EKSPLORATIF (D-182). Kepekaan pemilihan k terhadap normalisasi × linkage/jarak; keputusan praregistrasi k tetap dari
    `models.clustering.select_k` (Ward, Euclidean, z-score).

    X_raw / placebo_raw = matriks fitur dalam satuan respons (`feature_matrix(..., standardize=False)`,
    `replicate_feature_matrices(..., standardize=False)`). Normalisasi: zscore (per kolom per matriks, sama dengan resmi), raw, noise
    (setiap kolom dibagi SD kolom itu di seluruh matriks plasebo, sama untuk asli & plasebo). Metode: SENSITIVITY_METHODS.
    Untuk tiap varian: silhouette maksimum atas k ∈ params.clustering.k_range (k ≥ 2), ambang persentil
    params.clustering.silhouette_placebo_pct dari silhouette maksimum tiap matriks plasebo yang diproses sama, p plasebo
    (1 + #null ≥ asli)/(1 + R), Holm atas semua varian. -> artefak `cluster_sensitivity`.
    """
    p = cfg.params["clustering"]
    ks = [int(k) for k in p["k_range"] if int(k) >= 2]
    pct = float(p["silhouette_placebo_pct"])
    X_raw = np.asarray(X_raw, float)
    P_raw = [np.asarray(A, float) for A in placebo_raw]
    sd = np.vstack(P_raw).std(axis=0)
    sd = np.where(sd > 0, sd, 1.0)
    scale = {"zscore": _zscore_cols, "raw": lambda A: A, "noise": lambda A: A / sd}
    rows = []
    for name in SENSITIVITY_SCALINGS:
        f = scale[name]
        X, P = f(X_raw), [f(A) for A in P_raw]
        for method, metric in SENSITIVITY_METHODS:
            k_star, s_star = _best_k(X, ks, method, metric)
            null = np.array([_best_k(A, ks, method, metric)[1] for A in P])
            fin = np.isfinite(null)
            p95 = float(np.percentile(null[fin], pct)) if fin.any() else np.nan
            pv = (1 + int((null[fin] >= s_star).sum())) / (1 + int(fin.sum())) if fin.any() and np.isfinite(s_star) \
                else np.nan
            rows.append({"scaling": name, "linkage": method, "distance": metric, "k_best": k_star,
                         "silhouette_max": s_star, "placebo_p95": p95, "p_placebo": pv,
                         "accepted": bool(np.isfinite(s_star) and np.isfinite(p95) and s_star > p95),
                         "n_placebo": int(fin.sum())})
    out = pd.DataFrame(rows)
    out["p_holm"] = holm(out["p_placebo"].to_numpy(float))
    return out[SENSITIVITY_COLUMNS]
