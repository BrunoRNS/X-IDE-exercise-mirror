# Discovery agent report

Agent: `discovery` — official OBI PDF inventory (A1 in `docs/agent-reports/PLAN.md`).
Scope: `data/obi-*-sources.json`, `docs/INVENTORY.md`, `docs/inventory.json`, this file.
No exercise artifacts are generated; no rights claim is made.

## 02:04 UTC — started

Read `SOFTWARE-ENGINEERING-NEXT-STEPS.md` (Steps 2 and 5) and `docs/agent-reports/PLAN.md`.
Reviewed `scripts/scrape_obi.py` (discovery crawls `https://olimpiada.ic.unicamp.br/passadas/OBI<Y>/`
to depth 2, following same-host links containing `OBI<Y>`). Next: fetch the official
historical index `https://olimpiada.ic.unicamp.br/passadas/` and record year pages.

## 02:20 UTC — index, per-year discovery, cross-check, URL verification

- Fetched `https://olimpiada.ic.unicamp.br/passadas/`: 27 year pages linked (OBI1999–OBI2025).
- Ran `scripts/scrape_obi.py --year <Y> --discover-only` for every listed year. 26 years produced
  `data/obi-<Y>-sources.json`; **OBI2018 returns HTTP 404** (index links it, page is an error page).
- Independent full-depth BFS cross-check of every year page: PDF URL sets are identical to the
  crawler output for all 26 years (0 missing, 0 extra). Counts: 395 PDF links total.
- HEAD/GET verification of all 395 unique PDF URLs: 394 return HTTP 200 with a `%PDF-` header;
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".
