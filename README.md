# Replication package: Real-Time IoT Temperature Monitoring in Critical Environments: A Survey

This repository contains everything needed to repeat and check the literature search and selection of the survey
*"Real-Time IoT Temperature Monitoring in Critical Environments: A Survey"* (J. Nabão, Polytechnic University of Coimbra, 2026).

## Contents

| Path | What it contains |
|---|---|
| `scripts/01_search_openalex.py` | Runs the 32 keyword queries against the OpenAlex API and keeps the 25 most relevant records of each query. |
| `scripts/02_screening_summary.py` | Joins the screening decisions and prints the PRISMA counts reported in Fig. 1 of the paper. |
| `data/queries.csv` | The 32 queries: exact request URL, retrieval date, total hits and records kept. |
| `data/raw/qNN.json` | Raw OpenAlex responses, as retrieved on 16 December 2026. |
| `data/records_all.csv` | The 800 retrieved records (one row per query hit, with rank). |
| `data/records_unique.csv` | The 732 unique records after removing duplicates by DOI, with the queries that found each one. |
| `data/sources.json`, `data/scopus_status.json` | Venue metadata from OpenAlex and the Scopus status of each venue (used for EC2). |
| `data/screening.csv` | **Decision for every one of the 732 records** (INCLUDED, EXCLUDED with criterion, BACKGROUND), with a short reason. |
| `data/included.csv` | The 86 studies of the survey (23 surveys, 63 primary studies) and the 22 background studies cited in Section IV, with their source. |
| `data/extraction_primary.csv` | Data extracted from the 63 primary studies (domain, device, communication, processing, main result) and the five quality attributes of Table V. |
| `data/extraction_surveys.csv` | Data extracted from the 23 previous surveys (Table I). |

## Search

- Catalogue: [OpenAlex](https://openalex.org) (`/works?search=`), filter `type:article|review`, `has_doi:true`, publication date from 2019-01-01 (2024-01-01 for Q28–Q32) to 2026-12-31.
- The 25 most relevant records of each query (OpenAlex relevance ranking) were screened: 32 × 25 = 800 records, 732 unique.
- First run: 2 December 2026. Second run (reported in the paper and stored here): 16 December 2026.
- Complementary search: web search restricted to `ieeexplore.ieee.org` (2 studies added: baghel2024, putrada2021).
- OpenAlex ranks by relevance and its index grows every day, so running `01_search_openalex.py` later will return a slightly different set. The raw responses in `data/raw/` are the exact records that were screened.

## Selection criteria

Inclusion: IC1 published Jan 2019 – Dec 2026; IC2 English; IC3 peer-reviewed journal article or conference paper with a DOI; IC4 IoT system, component or technique for temperature monitoring in a critical domain (pharmaceutical/vaccine cold chain, healthcare, food cold chain and logistics, data centers and critical infrastructure).

Exclusion: EC1 preprint, thesis or repository deposit; EC2 venue without active coverage in Scopus according to the [Scopus Source List](https://www.elsevier.com/products/scopus/content/content-policy-and-selection) of November 2026 (matched by ISSN); EC3 duplicate or extended version; EC4 no abstract or insufficient information; EC5 temperature only a secondary variable.

Studies that address only an enabling technology (communication, edge processing, energy, security) were set aside as background and are not part of the analyzed sample.

Resulting counts: 800 records → 68 duplicates → 732 screened → 539 excluded (IC4 220, EC2 209, EC5 41, EC4 37, EC1 29, EC3 3), 111 background, 82 included + 4 from other sources = **86 studies**.

## How to reproduce

```bash
python3 scripts/01_search_openalex.py     # optional: re-runs the search (overwrites data/raw and records_*.csv)
python3 scripts/02_screening_summary.py   # rebuilds data/screening.csv and prints the counts
```

Only the Python 3 standard library is needed.

## Notes

- Screening was done on title, abstract and venue. An AI assistant (Claude, Anthropic) proposed a first decision for each record; the venue criterion (EC2) was then applied automatically from the Scopus list, and the candidate studies were checked against their abstracts. The author is responsible for every decision, and the paper's acknowledgment discloses the use of AI.
- The Scopus Source List itself is not redistributed here; download it from Elsevier at the link above.

## License

Data: CC BY 4.0. Scripts: MIT.
