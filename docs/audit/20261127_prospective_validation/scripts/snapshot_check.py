"""Validasi prospektif, protokol §3 langkah 3–4: kelengkapan minggu target dan revisi historis snapshot PIHPS eceran baru.

Tidak menghitung atau melihat label. Kelengkapan = jumlah seri provinsi × komoditas (varian representatif) yang punya harga pada
setiap hari minggu target, dibandingkan dengan hari yang sama pada 8 minggu sebelumnya. Revisi = harga snapshot baru vs snapshot beku
`pihps` pada seluruh periode bersama (2017-03-01..2026-11-18); tanggal sesudah 2026-11-18 tidak dibandingkan (tidak ada di snapshot beku).

Pemakaian (dari root project):
  python -X utf8 docs/audit/20261127_prospective_validation/scripts/snapshot_check.py <zip baru> --target-week 2026-11-23
→ hasil/snapshot_check_<tanggal data terakhir>.json
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import types
import zipfile

spec = importlib.util.spec_from_file_location("kagami", "src/__init__.py", submodule_search_locations=["src"])
mod = importlib.util.module_from_spec(spec)
sys.modules["kagami"] = mod
spec.loader.exec_module(mod)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from kagami.data.loaders import load_pihps  # noqa: E402
from kagami.data.weekly import select_variants  # noqa: E402
from kagami.utils.config import get_config  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "hasil")
FROZEN_LAST = pd.Timestamp("2026-11-18")
ORIGIN_WEEKS = (pd.Timestamp("2026-09-28"), pd.Timestamp("2026-11-22"))


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def daily(cfg, path: str) -> pd.DataFrame:
    shim = types.SimpleNamespace(source_path=lambda key: path)
    raw = load_pihps(shim, "pihps")
    return raw, select_variants(cfg, raw)


def coverage(d: pd.DataFrame, week: pd.Timestamp, n_series: int) -> dict:
    out = {}
    for k in range(5):
        day = week + pd.Timedelta(days=k)
        prev = [day - pd.Timedelta(weeks=j) for j in range(1, 9)]
        n = int(d.loc[d.date == day, ["province_id", "commodity"]].drop_duplicates().shape[0])
        ref = [int(d.loc[d.date == p, ["province_id", "commodity"]].drop_duplicates().shape[0]) for p in prev]
        per_comm = d.loc[d.date == day].groupby("commodity").province_id.nunique().to_dict()
        out[day.strftime("%Y-%m-%d")] = {"n_series": n, "share": round(n / n_series, 4),
                                         "median_prev_8w_same_weekday": float(np.median(ref)), "prev_8w": ref,
                                         "provinces_per_commodity": {c: int(v) for c, v in per_comm.items()}}
    return out


def revisions(old: pd.DataFrame, new: pd.DataFrame, keys: list[str]) -> dict:
    # baris tanpa harga dibuang: harga yang hilang / muncul tercatat sebagai only_old / only_new, bukan "berubah"
    old = old[old.price.notna() & (old.price > 0)].drop_duplicates(keys)
    new = new[new.price.notna() & (new.price > 0)].drop_duplicates(keys)
    lo = max(old.date.min(), new.date.min())
    o = old[(old.date >= lo) & (old.date <= FROZEN_LAST)]
    n = new[(new.date >= lo) & (new.date <= FROZEN_LAST)]
    m = o[keys + ["price"]].merge(n[keys + ["price"]], on=keys, how="outer", suffixes=("_old", "_new"), indicator=True)
    both = m[m["_merge"] == "both"]
    diff = both[~np.isclose(both.price_old, both.price_new)]
    only_old = m[m["_merge"] == "left_only"]
    only_new = m[m["_merge"] == "right_only"]
    in_origin = lambda x: x[(x.date >= ORIGIN_WEEKS[0]) & (x.date <= ORIGIN_WEEKS[1])]  # noqa: E731
    month = lambda x: x.date.dt.strftime("%Y-%m").value_counts().sort_index().to_dict()  # noqa: E731
    by = "commodity" if "commodity" in keys else "item"
    return {"window": [lo.strftime("%Y-%m-%d"), FROZEN_LAST.strftime("%Y-%m-%d")], "rows_both": int(len(both)),
            "rows_equal": int(len(both) - len(diff)), "rows_changed": int(len(diff)),
            "rows_only_old": int(len(only_old)), "rows_only_new": int(len(only_new)),
            "changed_by_month": month(diff), "changed_by_" + by: diff[by].value_counts().to_dict(),
            "only_old_by_month": month(only_old), "only_new_by_month": month(only_new),
            "changed_in_origin_weeks": int(len(in_origin(diff))),
            "only_old_in_origin_weeks": int(len(in_origin(only_old))),
            "only_new_in_origin_weeks": int(len(in_origin(only_new))),
            "max_abs_rel_change": float((diff.price_new / diff.price_old - 1).abs().max()) if len(diff) else 0.0,
            "examples_changed": diff.sort_values("date").tail(10).astype(str).to_dict("records")}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--target-week", required=True, help="Senin minggu target terakhir yang diperiksa kelengkapannya")
    a = ap.parse_args()
    cfg = get_config()
    old_raw, old = daily(cfg, str(cfg.source_path("pihps")))
    new_raw, new = daily(cfg, a.zip)
    with zipfile.ZipFile(a.zip) as z:
        names = set(z.namelist())
        errors = json.loads(z.read("ERRORS.json")) if "ERRORS.json" in names else None
        manifest = pd.read_csv(z.open("MANIFEST.csv")) if "MANIFEST.csv" in names else pd.DataFrame()
    last = new.date.max()
    week = pd.Timestamp(a.target_week)
    n_series = len(cfg.commodity_ids()) * 34
    res = {
        "zip": os.path.relpath(a.zip).replace("\\", "/"), "zip_sha256": sha256(a.zip),
        "retrieved_at": sorted(manifest["retrieved_at"].unique().tolist()) if "retrieved_at" in manifest else None,
        "fetch_errors": None if errors is None else len(errors),
        "n_requests": int(manifest["n_requests"].sum()) if "n_requests" in manifest else None, "last_date": last.strftime("%Y-%m-%d"),
        "frozen_last_date_compared": FROZEN_LAST.strftime("%Y-%m-%d"), "n_series_grid": n_series,
        "coverage_target_week": coverage(new, week, n_series),
        "revisions_representative": revisions(old, new, ["date", "province_id", "commodity"]),
        "revisions_all_items": revisions(old_raw, new_raw, ["date", "province_id", "level", "item"]),
    }
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"snapshot_check_{last.date()}.json")
    if os.path.exists(path):
        raise SystemExit(f"{path} sudah ada; tidak menimpa")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False, default=str)
    cov = res["coverage_target_week"]
    for day, c in cov.items():
        print(f"{day}: {c['n_series']}/{n_series} seri (median 8 minggu sebelumnya {c['median_prev_8w_same_weekday']:.0f})")
    for k in ("revisions_representative", "revisions_all_items"):
        r = res[k]
        print(f"{k}: bersama {r['rows_both']}, berubah {r['rows_changed']}, hanya lama {r['rows_only_old']}, "
              f"hanya baru {r['rows_only_new']}, berubah di minggu origin {r['changed_in_origin_weeks']}")
    print(f"→ {os.path.relpath(path)}")


if __name__ == "__main__":
    main()
