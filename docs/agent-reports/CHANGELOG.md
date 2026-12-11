
## 2026-12-11 02:08 UTC

### discovery
## 02:04 UTC — started

Read `SOFTWARE-ENGINEERING-NEXT-STEPS.md` (Steps 2 and 5) and `docs/agent-reports/PLAN.md`.
Reviewed `scripts/scrape_obi.py` (discovery crawls `https://olimpiada.ic.unicamp.br/passadas/OBI<Y>/`
to depth 2, following same-host links containing `OBI<Y>`). Next: fetch the official
historical index `https://olimpiada.ic.unicamp.br/passadas/` and record year pages.

### site-qa
- Catalogue entries store asset paths relative to `public/` (`exercises/...`),
  while the site is served from the repository root (`/index.html`). This looks
  like a broken download/preview path.
- The PDF.js preview points at `https://mozilla.github.io/pdf.js/web/viewer.html`
  with a local/site-origin `file=` URL, which is cross-origin from the viewer.
- Empty state, filters, and accessibility need runtime checks.

### worker
  - `xide-ogro-submit-1` (`xide-worker:all`, healthy)
  - `xide-ogro-full-server-1` (`xide-server:local`)
  - `xide-ogro-mysql-1` (`xide-database:local`, healthy)
  - `infra-mysql-1` (`xide-database:local`, healthy)
- Started `docker pull luisotavio13/xide-submit:develop-58-1` in the background.
- No prior `docs/agent-reports/*.md` other than `PLAN.md`.

## 2026-12-11 02:13 UTC

### detectors
- Known-good baseline remains OBI2025 `f1p2`: Festa Junina 3-4, Dieta 5-6,
  Cafeteria 7-9, Gráfico de Barras 10-11.
- Downloaded sample PDFs to `/tmp/opencode/detectors/pdfs/` and began scanning
  across years/modalities. Found immediately: OBI2025 Iniciação uses a
  multiple-choice `Questão N` layout (no `Nome do arquivo:`), so the current
  detector returns `[]`.

### discovery
## 02:04 UTC — started

Read `SOFTWARE-ENGINEERING-NEXT-STEPS.md` (Steps 2 and 5) and `docs/agent-reports/PLAN.md`.
Reviewed `scripts/scrape_obi.py` (discovery crawls `https://olimpiada.ic.unicamp.br/passadas/OBI<Y>/`
to depth 2, following same-host links containing `OBI<Y>`). Next: fetch the official
historical index `https://olimpiada.ic.unicamp.br/passadas/` and record year pages.

### site-qa
- Catalogue entries store asset paths relative to `public/` (`exercises/...`),
  while the site is served from the repository root (`/index.html`). This looks
  like a broken download/preview path.
- The PDF.js preview points at `https://mozilla.github.io/pdf.js/web/viewer.html`
  with a local/site-origin `file=` URL, which is cross-origin from the viewer.
- Empty state, filters, and accessibility need runtime checks.

### worker
  exposes a measured execution time; `/submit` discards `ProcessOutcome.durationMs`.
- Runtime privileges needed (from read-only inspect of `xide-ogro-submit-1`):
  `CAP_NET_ADMIN`, `CAP_SYS_ADMIN`, `seccomp=unconfined`, `apparmor=unconfined`.
- Image has Python 3.12 + `websockets` 10.4, so a disposable protocol mock is feasible.
- Created isolated network `xide-validate-net` (172.28.0.0/24). No pre-existing
  container touched.

## 2026-12-11 02:18 UTC

### detectors
- Known-good baseline remains OBI2025 `f1p2`: Festa Junina 3-4, Dieta 5-6,
  Cafeteria 7-9, Gráfico de Barras 10-11.
- Downloaded sample PDFs to `/tmp/opencode/detectors/pdfs/` and began scanning
  across years/modalities. Found immediately: OBI2025 Iniciação uses a
  multiple-choice `Questão N` layout (no `Nome do arquivo:`), so the current
  detector returns `[]`.

### discovery
## 02:04 UTC — started

Read `SOFTWARE-ENGINEERING-NEXT-STEPS.md` (Steps 2 and 5) and `docs/agent-reports/PLAN.md`.
Reviewed `scripts/scrape_obi.py` (discovery crawls `https://olimpiada.ic.unicamp.br/passadas/OBI<Y>/`
to depth 2, following same-host links containing `OBI<Y>`). Next: fetch the official
historical index `https://olimpiada.ic.unicamp.br/passadas/` and record year pages.

### site-qa
- Catalogue entries store asset paths relative to `public/` (`exercises/...`),
  while the site is served from the repository root (`/index.html`). This looks
  like a broken download/preview path.
- The PDF.js preview points at `https://mozilla.github.io/pdf.js/web/viewer.html`
  with a local/site-origin `file=` URL, which is cross-origin from the viewer.
- Empty state, filters, and accessibility need runtime checks.

### worker
  Java runs `java -jar simpleide-resource.jar Main.java` (combined compile+run)
  ~880–916 ms per case, no separate javac phase.
- Worker startup (container start → WebSocket connected) measured 1.505 s.
- Docker Hub re-check at 02:16:30Z: **new tag `develop-59-1` appeared**
  (digest `sha256:c248e701…`, published 02:14:59Z) for head `2d26012…`.
  Not switching silently: will pull and test it as a separate, labelled run.

## 2026-12-11 02:23 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
## 02:04 UTC — started

Read `SOFTWARE-ENGINEERING-NEXT-STEPS.md` (Steps 2 and 5) and `docs/agent-reports/PLAN.md`.
Reviewed `scripts/scrape_obi.py` (discovery crawls `https://olimpiada.ic.unicamp.br/passadas/OBI<Y>/`
to depth 2, following same-host links containing `OBI<Y>`). Next: fetch the official
historical index `https://olimpiada.ic.unicamp.br/passadas/` and record year pages.

### site-qa
- Catalogue entries store asset paths relative to `public/` (`exercises/...`),
  while the site is served from the repository root (`/index.html`). This looks
  like a broken download/preview path.
- The PDF.js preview points at `https://mozilla.github.io/pdf.js/web/viewer.html`
  with a local/site-origin `file=` URL, which is cross-origin from the viewer.
- Empty state, filters, and accessibility need runtime checks.

### worker
- Wrote `scripts/worker-selftest.sh` (unique names, `--rm`, own network, refuses to
  reuse names, never references `xide-ogro-*`/`infra-*`).
- Removed the throwaway network and temp files; no validation containers remain.
- Pre-existing containers still up and unchanged.

Status: done

## 2026-12-11 02:28 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 02:33 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 02:38 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 02:43 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 02:48 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 02:53 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 02:58 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:03 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:08 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:13 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:18 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:23 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:28 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:33 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### PROGRESS
| 2020 | 55 | 0 | 0 | 0 | 0% | ausente |
| 2021 | 64 | 0 | 0 | 0 | 0% | ausente |
| 2022 | 46 | 0 | 0 | 0 | 0% | ausente |
| 2023 | 57 | 0 | 0 | 0 | 0% | ausente |
| 2024 | 64 | 0 | 0 | 0 | 0% | ausente |
| 2025 | 60 | 1 | 0 | 0 | 2% | ausente |

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:38 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### PROGRESS
| `package-2024` | 2024 | 64 | 0 | 0 | 0 | 0% | n/d | ausente |
| `package-2025` | 2025 | 60 | 1 | 0 | 0 | 2% | n/d | ausente |

**Total `.xide` do pipeline por ano:** 1 / 346 convertíveis.

**`.xide` reais no repositório:** 1 (inclui piloto `Festa Junina`; catálogo atual mesclado se `merge_catalogue` for rodado).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:43 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### PROGRESS
| `package-2024` | 2024 | 64 | 0 | 0 | 0 | 0% | n/d | ausente |
| `package-2025` | 2025 | 60 | 1 | 0 | 0 | 2% | n/d | ausente |

**Total `.xide` do pipeline por ano:** 1 / 346 convertíveis.

**`.xide` reais no repositório:** 1 (inclui piloto `Festa Junina`; catálogo atual mesclado se `merge_catalogue` for rodado).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:48 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### PROGRESS
| `package-2024` | 2024 | 64 | 0 | 0 | 0 | 0% | n/d | ausente |
| `package-2025` | 2025 | 60 | 4 | 0 | 0 | 7% | n/d | ausente |

**Total `.xide` do pipeline por ano:** 4 / 346 convertíveis.

**`.xide` reais no repositório:** 4 (inclui piloto `Festa Junina`; catálogo mesclado se `merge_catalogue` for rodado).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:53 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### PROGRESS
| `package-2024` | 2024 | 64 | 0 | 0 | 0 | 0% | n/d | ausente |
| `package-2025` | 2025 | 60 | 4 | 0 | 0 | 7% | n/d | ausente |

**Total `.xide` do pipeline por ano:** 4 / 346 convertíveis.

**`.xide` reais no repositório:** 4 (inclui piloto `Festa Junina`; catálogo mesclado se `merge_catalogue` for rodado).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done

## 2026-12-11 03:58 UTC

### detectors
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done

### discovery
  `https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f3pu.pdf` returns 404.
- Rights search: no copyright/licence/terms/redistribution statement found on the official site
  (14 pages checked); `docs/inventory.json` records status `unresolved`.
- Sampled booklet covers to validate modality/level/phase; found naming differences (site
  `Fase 1/2/3` vs cover `Fase Local/Estadual/Nacional`), 2016–2017 `pu` booklets titled
  "Modalidade Universitária", and `ProvaOBI2024_f3ps.pdf` whose cover says "Nível 2".

### manifests
- Downloaded the booklet to `/tmp/opencode/pdf/booklet.pdf` and read the extracted
  statements and constraints on PDF pages 3–11.
- Verified local toolchains: Python 3.12, Node 24, GCC/G++ 13, Java 21, Go 1.22,
  rustc 1.94, kotlinc 2.4, Groovy 6, mcs/mono.
- Planned Big-O: Festa Junina n1, Dieta n, Cafeteria n1, Gráfico de Barras ne2
  (grid output is Θ(N·H), worst case quadratic because N and Xi are both ≤ 100).

### PROGRESS
| `package-2024` | 2024 | 64 | 0 | 0 | 0 | 0% | n/d | ausente |
| `package-2025` | 2025 | 60 | 4 | 0 | 0 | 7% | n/d | ausente |

**Total `.xide` do pipeline por ano:** 4 / 346 convertíveis.

**`.xide` reais no repositório:** 4 (inclui piloto `Festa Junina`; catálogo mesclado se `merge_catalogue` for rodado).

### scan-2020
- `docs/agent-reports/scan-2020.md` (this report; appended entry, timestamped
  2026-12-11T02:42:31Z)
- No other files were edited. (Harmless `fontTools` pypdf warnings about
  embedded fonts were printed to stderr; they do not affect layout detection.)

Status: done

### scan-2021
- `data/scans/2021/summary.json` (aggregate shown above)
- `docs/agent-reports/scan-2021.md` (this report)

No other files were edited.

Status: done

### scan-2022

Only the 12 `programming-nome-arquivo` booklets are `convertible: true`
(46 tasks). No source type in `obi-2022-sources.json` was rejected as unsupported;
everything listed was scanned.

Status: done

### scan-2023
- Per-PDF records: `data/scans/2023/<slug>.json`
- Machine-readable totals: `data/scans/2023/summary.json`
- Source inventory: `data/obi-2023-sources.json`
- Scanner: `scripts/scan_all.py` (unmodified); classifier `scripts/scrape_obi.py` (unmodified)

Status: done

### scan-2024
- `GabaritoOBI2024_f1i1.pdf` re-downloaded and text-extracted read-only to
  confirm `unknown` content (answer key: `# <title>` lines, `N. X` answers;
  15 answers matching `questionCount: 15` on the matching `ProvaOBI2024_f1i1`
  booklet).

Status: done

### scan-2025
- Per-PDF: `data/scans/2025/<slug>.json` (33)
- Summary: `data/scans/2025/summary.json` (1)
- Evidence source: `data/obi-2025-sources.json`
- Scanner (unmodified): `scripts/scan_all.py`, `scripts/scrape_obi.py`

Status: done

### site-qa
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done

### worker
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done
