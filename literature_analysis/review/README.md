# Literature search (2026-12-12)

Reproducible search behind `docs/literature_review.md`.

- `seeds.json`: 66 seed papers (P1–P44 of `docs/references.md` and 22 key papers).
- `queries.json`: 46 keyword searches.
- `s2.py`, `oa.py`: small clients for the Semantic Scholar and OpenAlex APIs (no key needed; Semantic Scholar is rate limited, so a run takes about 40 minutes).
- `run2.py`: for every seed, the exact Semantic Scholar match, then OpenAlex `cites:` (up to 800 citing papers) and the referenced works; then the keyword searches. Output: `g2.jsonl`.
- `merge.py`: merges and de-duplicates by title and scores relevance. The score is keywords (bitstream, configuration, frame, compress, floorplan, relocat, …) plus 2 × the number of seeds the paper is linked to. Output: `all.csv`.
- `corpus.csv`: the 1,135 records with score ≥ 8, out of 4,329 unique records (title, year, venue, DOI, citations, how it was found).

The 360 records with score ≥ 12 were screened by title and about 90 by abstract. Which papers were read, and what they report, is in `docs/literature_review.md` and `docs/references.md` §9 (P45–P89).
