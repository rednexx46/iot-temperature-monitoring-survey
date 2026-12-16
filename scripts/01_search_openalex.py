#!/usr/bin/env python3
"""Re-runs the 32 keyword queries of the survey against the OpenAlex API.

For each query it stores the 25 most relevant records (OpenAlex relevance
ranking) in data/raw/qNN.json and writes data/records_all.csv (800 rows,
one per query hit) and data/records_unique.csv (deduplicated by DOI).

Usage:  python3 scripts/01_search_openalex.py
Only the Python standard library is required.
"""
import csv, json, os, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
RAW = os.path.join(DATA, "raw")
END = "2026-12-31"           # IC1: publications up to December 2026
PER_QUERY = 25               # records screened per query

QUERIES = [
    ("IoT cold chain food logistics temperature monitoring", "2019-01-01"),
    ("IoT temperature monitoring pharmaceutical storage", "2019-01-01"),
    ("IoT temperature monitoring cold chain vaccine", "2019-01-01"),
    ("cold chain monitoring Internet of Things review", "2019-01-01"),
    ("RFID temperature sensing cold chain", "2019-01-01"),
    ("BLE temperature sensor logger cold chain", "2019-01-01"),
    ("server room temperature monitoring IoT", "2019-01-01"),
    ("hospital IoT monitoring temperature humidity", "2019-01-01"),
    ("IoT body temperature monitoring healthcare", "2019-01-01"),
    ("data center IoT environmental monitoring sensors", "2019-01-01"),
    ("data center thermal monitoring wireless sensor network", "2019-01-01"),
    ("IoT energy harvesting wireless sensor node temperature", "2019-01-01"),
    ("LoRaWAN temperature monitoring", "2019-01-01"),
    ("ESP32 MQTT temperature monitoring", "2019-01-01"),
    ("edge computing anomaly detection temperature sensor IoT", "2019-01-01"),
    ("blood bank refrigerator temperature monitoring IoT", "2019-01-01"),
    ("real-time temperature monitoring system Internet of Things", "2019-01-01"),
    ("MQTT CoAP performance comparison IoT", "2019-01-01"),
    ("NB-IoT temperature monitoring", "2019-01-01"),
    ("LPWAN LoRa NB-IoT Sigfox comparison", "2019-01-01"),
    ("data center thermal management machine learning temperature prediction", "2019-01-01"),
    ("digital twin cold chain temperature", "2019-01-01"),
    ("low-cost temperature sensor calibration IoT accuracy", "2019-01-01"),
    ("ESP-MESH Wi-Fi mesh network IoT sensor", "2019-01-01"),
    ("TinyML microcontroller edge inference sensor", "2019-01-01"),
    ("IoT security constrained devices survey lightweight", "2019-01-01"),
    ("power transformer temperature monitoring IoT", "2019-01-01"),
    ("IoT temperature monitoring system", "2024-01-01"),
    ("vaccine refrigerator remote temperature monitoring", "2024-01-01"),
    ("data center temperature monitoring IoT sensors", "2024-01-01"),
    ("cold chain IoT temperature sensor real-time", "2024-01-01"),
    ("IoT temperature humidity monitoring LoRa ESP32", "2024-01-01"),
]


def abstract(inv):
    if not inv:
        return ""
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in pos)


def fetch(q, start):
    flt = (f"from_publication_date:{start},to_publication_date:{END},"
           "type:article|review,has_doi:true")
    url = ("https://api.openalex.org/works?" +
           urllib.parse.urlencode({"search": q, "filter": flt,
                                   "per-page": PER_QUERY}))
    req = urllib.request.Request(url, headers={"User-Agent": "survey-replication/1.0"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return url, json.load(r)
        except Exception as e:  # retry on transient errors
            time.sleep(3 * (attempt + 1))
            err = e
    raise err


def main():
    os.makedirs(RAW, exist_ok=True)
    rows = []
    for i, (q, start) in enumerate(QUERIES, 1):
        url, js = fetch(q, start)
        js["_request_url"] = url
        js["_retrieved"] = time.strftime("%Y-%m-%d")
        with open(os.path.join(RAW, f"q{i:02d}.json"), "w") as f:
            json.dump(js, f, indent=1)
        total = js["meta"]["count"]
        for rank, w in enumerate(js["results"], 1):
            rows.append({
                "query_id": f"Q{i:02d}", "query": q, "from_date": start,
                "query_total_hits": total, "rank": rank,
                "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower(),
                "openalex_id": w["id"].rsplit("/", 1)[-1],
                "title": w.get("display_name") or "",
                "year": w.get("publication_year"),
                "type": w.get("type"),
                "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "",
                "abstract": abstract(w.get("abstract_inverted_index")),
            })
        print(f"Q{i:02d} hits={total:>7} kept={len(js['results'])}  {q}")
        time.sleep(0.3)
    cols = list(rows[0].keys())
    with open(os.path.join(DATA, "records_all.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
    seen, uniq = {}, []
    for r in rows:
        key = r["doi"] or r["openalex_id"]
        if key in seen:
            seen[key]["found_by"] += ";" + r["query_id"]
            continue
        r2 = {k: r[k] for k in ("doi", "openalex_id", "title", "year", "type", "venue", "abstract")}
        r2["found_by"] = r["query_id"]
        seen[key] = r2; uniq.append(r2)
    with open(os.path.join(DATA, "records_unique.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(uniq[0].keys())); w.writeheader(); w.writerows(uniq)
    print(f"records={len(rows)} unique={len(uniq)}")


if __name__ == "__main__":
    main()
