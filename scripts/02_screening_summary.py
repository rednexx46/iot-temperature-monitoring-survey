#!/usr/bin/env python3
"""Builds data/screening.csv from the screening decisions and prints the PRISMA counts.

Inputs: data/records_unique.csv, data/decisions_raw.csv (title/abstract screening,
one row per record), data/sources.json (OpenAlex venue ISSNs), data/scopus_status.json
(venue status in the Scopus Source List, November 2026), data/included.csv.
"""
import csv, json, os
from collections import Counter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
rec = {r["doi"]: r for r in csv.DictReader(open(os.path.join(D, "records_unique.csv")))}
raw = {r["doi"]: r for r in csv.DictReader(open(os.path.join(D, "decisions_raw.csv")))}
inc = {r["doi"]: r for r in csv.DictReader(open(os.path.join(D, "included.csv")))}
scop = json.load(open(os.path.join(D, "scopus_status.json")))
rows = []
for doi, r in rec.items():
    st = scop.get(doi, {"status": "NOT", "scopus_title": ""})
    if doi in inc:
        dec, code, why = inc[doi]["role"], "", inc[doi]["category"]
    else:
        d = raw[doi]
        dec, code, why = d["decision"], d["code"], d["reason"]
    rows.append({"doi": doi, "title": r["title"], "year": r["year"], "venue": r["venue"],
                 "found_by": r["found_by"], "scopus_status": st["status"],
                 "decision": dec, "criterion": code, "note": why})
with open(os.path.join(D, "screening.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, list(rows[0].keys())); w.writeheader(); w.writerows(rows)
c = Counter(r["decision"] for r in rows)
print("unique records screened:", len(rows))
for k, v in sorted(c.items()): print(f"  {k}: {v}")
print("exclusion reasons:", dict(Counter(r["criterion"] for r in rows if r["decision"] == "EXCLUDED")))
