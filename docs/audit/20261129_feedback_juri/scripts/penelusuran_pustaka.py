"""Penelusuran pustaka terstruktur (2026-11-29) untuk mendukung klaim "sejauh penelusuran kami" di makalah.

Basis data: OpenAlex (api.openalex.org, mencakup Crossref termasuk jurnal Indonesia ber-DOI). 10 kueri tetap (Inggris dan
Indonesia), 200 hasil teratas per kueri menurut relevansi, terbit 2010 ke atas. Penyaringan otomatis pada judul + abstrak:
(kurs) DAN (pangan/komoditas) DAN (Indonesia/provinsi/regional). Judul yang lolos ditinjau manual (lihat RESULTS.md).

Jalankan dari root project:  python -X utf8 docs/audit/20261129_feedback_juri/scripts/penelusuran_pustaka.py
"""

from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "hasil"
QUERIES = [
    "exchange rate pass-through food prices Indonesia",
    "exchange rate pass-through retail food prices province",
    "rupiah depreciation food prices regional Indonesia",
    "local projections food prices exchange rate",
    "heterogeneous exchange rate pass-through commodities regions",
    "clustering provinces Indonesia food prices",
    "food price forecasting Indonesia machine learning",
    "pass-through nilai tukar harga pangan",
    "nilai tukar rupiah harga pangan provinsi",
    "harga pangan strategis PIHPS",
]
FX = re.compile(r"exchange rate|pass[- ]through|nilai tukar|\bkurs\b|rupiah|depreciat|depresiasi", re.I)
FOOD = re.compile(r"food|pangan|rice|beras|commodit|komoditas|chili|cabai|sugar|gula|cooking oil|minyak goreng|"
                  r"poultry|ayam|onion|bawang|egg|telur", re.I)
REG = re.compile(r"indonesia|province|provinsi|regional|daerah|kabupaten|district", re.I)


def _abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    pos = sorted((i, w) for w, idx in inv.items() for i in idx)
    return " ".join(w for _, w in pos)


def fetch(query: str) -> list[dict]:
    params = {"search": query, "filter": "from_publication_date:2010-01-01", "per-page": "200",
              "select": "id,doi,title,publication_year,abstract_inverted_index,primary_location,type"}
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "kagami-literature-check"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))["results"]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    seen, rows, per_query = {}, [], []
    for q in QUERIES:
        res = fetch(q)
        per_query.append({"query": q, "n_results": len(res)})
        for w in res:
            wid = w["id"]
            if wid in seen:
                continue
            title = w.get("title") or ""
            text = title + " " + _abstract(w.get("abstract_inverted_index"))
            src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
            rec = {"id": wid, "doi": w.get("doi"), "year": w.get("publication_year"), "title": title, "source": src,
                   "query": q, "fx": bool(FX.search(text)), "food": bool(FOOD.search(text)),
                   "region": bool(REG.search(text))}
            rec["screen_pass"] = rec["fx"] and rec["food"] and rec["region"]
            seen[wid] = rec
            rows.append(rec)
        time.sleep(1.0)
    (OUT / "penelusuran_openalex.json").write_text(json.dumps({"date": "2026-11-29", "queries": per_query,
                                                               "records": rows}, indent=1, ensure_ascii=False),
                                                  encoding="utf-8")
    passed = [r for r in rows if r["screen_pass"]]
    print(f"[pustaka] {sum(q['n_results'] for q in per_query)} hasil, {len(rows)} unik, {len(passed)} lolos saring")
    for r in sorted(passed, key=lambda r: (r["year"] or 0), reverse=True):
        print(f"- {r['year']} | {r['title'][:150]} | {r['source']} | {r['doi']}")


if __name__ == "__main__":
    main()
