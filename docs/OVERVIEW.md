# Project overview — X-IDE Exercise Mirror

This document records what is implemented, verified, generated, and still out of scope.
The previous software-engineering handoff has been replaced by this overview.

## 1. Delivered

### Frontend (pt-BR, static, GitHub Pages-ready)

- Single-page static site at `index.html`, CSS at `assets/css/site.css`, JS at `assets/js/app.js`, generated catalogue at `assets/js/catalog.js` + `data/catalog.json`, project logo at `assets/img/xide-logo.png`.
- Search by **name** plus matching on year, phase, modality, and level.
- Separate filters: **year**, **level**, **modality**; shared filter bar; live re-render; empty state; keyboard shortcut `/`; source attribution; responsive layout; accessibility basics.
- Per-exercise actions: **preview PDF.js**, **download PDF**, **download `.xide`**, **download `.sha256`**, **official OBI source link**.
- PDF viewer at `assets/pdfjs/viewer.html`, `assets/js/pdf-viewer.js`, `assets/css/pdf-viewer.css`; local Mozilla PDF.js in `assets/vendor/pdfjs/` (`pdf.min.mjs`, `pdf.worker.min.mjs`, `LICENSE`); same-origin PDFs only; no cross-origin PDF viewer dependency.
- No balloon color in `.xide` metadata; no OBI authorship claim.

### `.xide` package format

- ZIP containing **exactly one** PDF member: `statement.pdf`.
- Metadata is **not** a ZIP member; it is a **UTF-8 JSON ZIP comment**.
- JSON Schema: `schema/xide-exercise.schema.json`.
- Builder + validator: `scripts/xide_metadata.py`.
- Canonical example: `docs/metadata.example.json`.
- Full metadata reference: `docs/METADATA.md`.
- Detached checksum `<id>.xide.sha256`: `<sha256-of-xide>  <id>.xide`.
- Extracted preview `statement.pdf`.
- Artifact + catalogue checker: `scripts/verify_artifacts.py`.

### Required `.xide` JSON metadata

Top-level keys: `format`, `formatVersion`, `generator`, `xide`, `problem`, `statement`, `source`, `licenses`, `project`.

- `format`: `xide-exercise-archive`; `formatVersion`: `1.0.0`.
- `generator`: project name + version; `xide`: X-IDE repo + `develop`.
- `problem.title`: exercise name.
- `problem.bigo`: `n1`, `logn`, `n`, `nlogn`, `ne2`, `ne3`.
- `problem.recommentation`: **English**, exercise-specific AI/learner recommendation.
- `problem.pdf`: `statement.pdf`.
- `problem.examples`: X-IDE `{input, output}` pairs; empty until source + rights reviewed; not MIT if copied from OBI.
- `problem.limits`: exactly **10** languages, canonical order `python`, `kotlin`, `java`, `cpp`, `c`, `csharp`, `rust`, `go`, `groovy`, `javascript`.
- **Time max per language** (`timeMax`): `limits[].timeMs`, integer ms, **minimum 1000**, X-IDE max 60000; defaults well spaced at **15000 / 30000 / 45000 / 60000** (C/C++/Go/Rust 1x, Java/JavaScript/Python/C# 2x, Groovy 3x, Kotlin 4x, 15000 base); intended for slow/thermally throttled machines; not official OBI limits.
- `problem.exampleCodes`: exactly **10** original solutions, one per language. **Kotlin is `.kts` script; no `fun main`.** **C# uses Mono `class Program` with `static void Main()`.**
- `project.aiInstructions`: English; project-authored; MIT; per-exercise override allowed.
- `project.subtasks`: **exercise-specific**, not OBI tests; `fictional: true` because project-authored; at least **3** subtasks (recommended **5**); `points` integers summing to **100**; at least **2** cases per subtask (recommended **6**); cases are `{input, expectedOutput}`.
- **No `notices`. No `balloon`. No `xideSubtasks`. No `attribution`. No old flat metadata.**
- `statement.sha256`, `statement.pageCount`, `statement.sourcePages.start/end`; `source.creator`, `source.pdfUrl`, `source.pageUrl`; `licenses.statement`, `licenses.examples`, `licenses.subtasks`, `licenses.aiInstructions`.

### OBI importer and scanner

- `scripts/scrape_obi.py`: OBI-only HTTPS host guard; discovery; scan; explicit inclusive physical page-range manifest; re-scan; reject anything not matching exactly one detected task; extract only reviewed single-exercise pages; package `.xide`, `statement.pdf`, `.xide.sha256`; regenerate catalogue; use `xide_metadata.build_metadata(...)`.
- Required manifest per exercise: `id`, `title`, `year`, `modality`, `level`, `phase`, `sourcePdf`, `sourcePage`, `startPage`, `endPage`, `bigo`, `recommentation`, `exampleCodes`, `subtasks`; optional `examples`, `limits`, `aiInstructions`. No balloon. Duplicate IDs rejected.
- `docs/IMPORT.md`: usage + supported layouts + integrity checks.
- Supported detection:
  - Programming `Nome do arquivo:` (2008–2025 patterns).
  - `Nome do arquivo fonte:`.
  - `Autor:` / `Autores:` credit lines before `Nome do arquivo:`.
  - `fi` ligature repair; accent/noise/header filtering.
- Recognized but not convertible: Iniciação multiple-choice `Questão N`; unknown layouts; answer keys; anything not safely isolated.
- `scripts/check_detectors.py`: 12-case self-check. Last run **12 passed, 0 failed, 0 skipped**.
- `scripts/scan_all.py`, `scripts/build_inventory.py`, `scripts/build_scan_report.py`.

## 2. Scan scope and results (initial version)

Scope is **OBI 2020–2025 only**. Other years were not done; future versions may add them. No full-catalogue claim for all OBI history or all rights-cleared content.

- PDFs discovered **201**; scanned **200**; errors **0**; **1 ignored 404**; no other not-scanned.
- Programming booklets **89**; detected tasks **346**.
- Multiple-choice booklets **57**; questions counted **1348**; not convertible without separate cropping/review.
- Unknown-layout PDFs **54**; nothing guessed.
- Range checks **0** problems among detected programming tasks.
- Ignored source: `ProvaOBI2020_f3pu.pdf` returns **404** on the OBI server. User can supply it manually; any `404` is skipped, not counted as a project failure.
- Detected tasks are **not** yet all packaged as `.xide`. A complete release requires, per exercise, reviewed page range + correct Big-O + English recommendation + original 10-language solutions + exercise-specific verified subtasks.
- Outputs: `data/scans/2020…2025/`, `docs/SCAN-REPORT.md`, `docs/scan-summary.json`, `docs/INVENTORY.md`, `docs/inventory.json`.

## 3. Local pilot artifact

- `public/exercises/2025/obi2025-f1p2-festa-junina/`:
  - `obi2025-f1p2-festa-junina.xide`
  - `statement.pdf`
  - `obi2025-f1p2-festa-junina.xide.sha256`
- Source task **Festa Junina**, OBI 2025 Programming Level 2 Phase 1, physical pages **3–4**; exercise content attributed to OBI; no OBI authorship claimed.
- Metadata checked; **5 subtasks × 6 cases**; **10 solutions**; all 10 languages.
- **All solution cases passed**: **30 cases per language × 10 languages**; no claim that OBI tests were used.
- `verify_artifacts`: **29 checks passed**; `sha256sum -c`: **OK**.
- Catalogue currently contains **1 local pilot item**; nothing was committed or pushed. Keep or clear the pilot before publishing according to rights.

## 4. Worker validation (X-IDE `develop`)

- Pinned `luisotavio13/xide-submit:develop-58-1`, digest `sha256:c9f8320d2c62f6b72de938309f6f8442e2d7edb9b82edf1caa40b36b0d2d3089`, revision `2caa744c…`, **14 commits behind**; `--check-toolchains` OK; real submissions on old shape.
- `luisotavio13/xide-submit:develop-59-1`, digest `sha256:c248e701fdb1ba949bf9b6c9d5f81a53c681931bec53cd8032c41833d0f7346b`, revision `2d2601271049…`, **current head tested**; `--check-toolchains` OK.
- Real `/submit` tests: Python, C++, Java, wrong answer, timeout; `ACCEPTED`, `WRONG_ANSWER`, `TIME_LIMIT_EXCEEDED`; measured wall-clock/compile/execution observations; worker startup **1.505 s**.
- `59-1` response has per-subtask `subtaskResults` + verdict; worker layer does **not** add `submissionId`, `codeReview*`. Old `58-1` response is `{subtasks,passed}` incompatible with `59-1`.
- `59-1` Kotlin is script; C# uses Mono; language ids verified.
- Reusable `scripts/worker-selftest.sh`; `docs/WORKER-VALIDATION.md`.
- Pre-existing `xide-ogro-*`, `infra-*` containers untouched; all test containers/networks/temp files removed.
- `docs/XIDE-UPSTREAM.md`: revision + contract drift.

## 5. DevOps / GitHub Pages

- `.github/workflows/pages.yml`:
  - `on.push.branches: [main]`, `workflow_dispatch`.
  - `actions/checkout@v4`, `actions/configure-pages@v5`, `actions/upload-pages-artifact@v3`, `actions/deploy-pages@v4`.
  - artifact `path: .`, `contents: read`, `pages: write`, `id-token: write`, concurrency, `pages` environment.
  - No scraper, Docker worker, secrets, or OBI downloads in deployment; it publishes committed repo content.
- Site uses **relative** paths and works at repository subpaths; `public/exercises/...` resolved under `public/`.
- `.gitignore` does not exclude `.github`, `assets`, `data`, `docs`, `public`, `schema`, `scripts`, `index.html`.
- Publish: review rights + diff + generated `.xide`/`.sha256`, commit, push `main`, Pages source **GitHub Actions**. `workflow_dispatch` is also available. Nothing published/pushed in this task.

## 6. Verification performed

```sh
.venv/bin/python -m py_compile scripts/*.py
.venv/bin/python scripts/check_detectors.py
.venv/bin/python scripts/verify_artifacts.py
.venv/bin/python scripts/xide_metadata.py --validate docs/metadata.example.json
(cd public/exercises/2025/obi2025-f1p2-festa-junina && sha256sum -c obi2025-f1p2-festa-junina.xide.sha256)
node --check assets/js/app.js
node --check assets/js/pdf-viewer.js
```

Browser E2E (headless Chromium, local server), **all checks passed**:

- catalogue + rendering; name, year, level, modality filters; no-results; keyboard `/`.
- PDF download + bytes; `.xide` download; `.sha256` download + matching digest.
- `.xide` exactly `['statement.pdf']`; comment parses + `validate_metadata` returns no errors; PDF extracted + valid `%PDF`; ZIP comment excludes `notices`, `balloon`, etc.
- PDF.js opens; `Página 1 de N`; canvas non-empty pixels; canvas shown; no page JS/console errors.
- Mobile viewport no horizontal overflow.

(One ad-hoc test harness had lowercase `'true'` vs Python `True` and checked the wrong PDF.js status element; artifact checks with `xide_metadata.validate_metadata`, `verify_artifacts`, `sha256sum`, and a corrected E2E passed.)

## 7. Rights + attribution

- OBI and responsible institutions retain copyrighted rights; **no authorship, ownership, or copyright claim** is made over OBI material.
- **No explicit OBI rights/license statement was found** on scanned pages; no copying authorization was granted; no external verification is needed in this version; **nothing is published** in this task.
- OBI supports projects related to teaching, like this mirror; independence; not affiliation/endorsement.
- Project-authored examples, solutions, subtasks, AI instructions are **MIT**; site/docs remain under project licenses; OBI content is not relabelled MIT.
- `licenses.statement`, `licenses.examples`, `licenses.subtasks`, `licenses.aiInstructions`, `source`, and UI notices preserve this.

## 8. Not done / future versions

- Other years (outside **2020–2025**) and not-yet-processed modalities/phases.
- Convert **346** detected programming tasks and **1348** multiple-choice questions into reviewed exercises; only one verified pilot `.xide`.
- Author + verify 10 original solutions + exercise-specific subtasks + Big-O + recommendation for each exercise.
- Full human check that no cover/instructions/neighbor content intrude; correct first/last pages; titles; level/modality/phase.
- Separate multiple-choice / Iniciação page-level extractor; answer-key reconciliation; unknown-layout detectors.
- Rights confirmation from OBI before publication; decide whether local pilot `public/` artifacts remain or are cleared.
- Recover ignored `404` PDFs if supplied; rescan; package.
- Large-scale scan automation scheduling; cache revalidation; source checksum inventory.
- Final repo review + commit + push + GitHub Pages publication.

## 9. Map

```text
index.html
assets/css/site.css
assets/js/app.js
assets/js/catalog.js
assets/js/pdf-viewer.js
assets/pdfjs/
assets/vendor/pdfjs/
assets/img/
data/catalog.json
data/obi-<year>-sources.json       # 2020-2025 discovered sources
data/scans/<year>/                 # per-PDF + summary
docs/METADATA.md
docs/metadata.example.json
docs/IMPORT.md
docs/SCAN-REPORT.md
docs/scan-summary.json
docs/INVENTORY.md
docs/inventory.json
docs/WORKER-VALIDATION.md
docs/XIDE-UPSTREAM.md
docs/agent-reports/                # agent logs + 5-minute changelog
schema/xide-exercise.schema.json
scripts/scrape_obi.py
scripts/xide_metadata.py
scripts/verify_artifacts.py
scripts/check_detectors.py
scripts/scan_all.py
scripts/build_inventory.py
scripts/build_scan_report.py
scripts/worker-selftest.sh
scripts/site_check.*               # if present
.github/workflows/pages.yml
```
