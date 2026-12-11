# site-qa report

Scope: verify and repair the empty/populated catalogue behaviour, search and
filters, accessibility, responsiveness, attribution, and preview/download
wiring. The catalogue stays empty; no OBI content is added or published.

## 02:05 UTC — Started review

Read `SOFTWARE-ENGINEERING-NEXT-STEPS.md` (Step 8), `docs/PROJECT-STRUCTURE.md`,
`docs/agent-reports/PLAN.md`, `index.html`, `assets/js/app.js`,
`assets/js/catalog.js`, `assets/css/site.css`, `data/catalog.json`,
`scripts/scrape_obi.py`, `docs/IMPORT.md`, and `.github/workflows/pages.yml`.

Initial suspects to verify: catalogue paths are generated relative to
`public/` while the site is served from the repository root; the PDF.js viewer
is on `mozilla.github.io` and receives a site-origin `file=` URL.

## 02:10 UTC — Static and HTTP checks

- `node --check assets/js/app.js` and `assets/js/catalog.js`: OK.
- `python3 -m http.server 8000 --directory .`: `/`, CSS, both scripts,
  `data/catalog.json`, and the logo all returned `200` with expected types.
- Parsed `index.html`/`viewer.html`: no duplicate IDs, no missing local refs, no
  root-absolute `href`/`src`/CSS `url()` paths.
- `html-validate` found only style-level issues (lowercase doctype, missing
  `type="button"`, an anchor with `target`/`rel` but no `href`).

## 02:15 UTC — Populated throwaway catalogue

Copied the repository to `/tmp/opencode/qa-populated`, added a manifest under
`/tmp/opencode`, and ran the importer with four real OBI 2025 tasks. Files were
written only under `/tmp/opencode/qa-populated/public`. The repository's real
`data/catalog.json` still contains `[]`.

Confirmed with Playwright against a real Chromium: cards rendered, title/year/
phase/modality/level search worked, year and modality filters were separate,
the empty state was correct, and `/` focused search.

Confirmed defects:
- Every generated `.xide` and `.sha256` link resolved to `/exercises/...`
  (missing `public/`) and returned `404` at both the root and a project subpath.
- The hosted PDF.js viewer failed with CORS/loopback errors; console and page
  errors were raised and the PDF did not render.

## 02:20 UTC — Repairs

- `assets/js/app.js`: resolve catalogue paths below `public/`, reject traversal,
  keep the subpath-safe origin check, add accent-insensitive search, generate
  accessible labels for card actions, and forward viewer close messages.
- Added a self-hosted PDF.js preview: `assets/pdfjs/viewer.html`,
  `assets/js/pdf-viewer.js`, `assets/css/pdf-viewer.css`, and vendored
  `pdf.min.mjs` + `pdf.worker.min.mjs` (PDF.js 4.10.38, Apache-2.0 LICENSE).
  The viewer only loads PDFs below `/public/` and same-origin.
- `index.html`: removed duplicate live-region announcements from `#results`,
  corrected the viewer attribution text, added the missing link/button
  attributes, fixed the H1 text-separation issue, and mentioned "nível" in the
  search placeholder.
- `assets/css/site.css`: stacked the two filter selects at mobile widths so
  their labels are no longer clipped.
- Added `scripts/site_check.mjs` for JS syntax, local reference, duplicate-ID,
  root-absolute-path, and generated-catalogue artifact checks.

## 02:25 UTC — Verification

- Playwright 1.56.1 with cached Chromium 1208, served at root and at
  `/X-IDE-exercise-mirror/`: no console errors, no page errors, no failed
  requests, and all 12 card links returned `200` with
  `application/octet-stream`/`text/html` as appropriate.
- Viewer rendered page 1 of 2, next/arrow navigation, zoom to 120%, Escape
  close (including from inside the iframe), close button, backdrop click, and
  focus return to the preview button all worked.
- `.xide` and `.sha256` downloads fired with the expected filenames; the
  downloaded archive's SHA-256 matched the downloaded checksum file.
- Synthetic multi-year/multi-modality fixture (browser route only, not written
  to the repo): separate year and modality filters, combined filtering, phase
  and level search, missing-package state, invalid-source state, and traversal
  rejection all behaved correctly.
- Responsive checks at 1280, 900, 850, 800, 601, 600, 480, 390, and 320 px: no
  horizontal overflow; grids switched 3/2/1; mobile filter selects were full
  width; viewer had no overflow at 800/600/390/320 px.
- Axe-core 4.10.2 (WCAG 2.1 A/AA tags): no violations for the populated page,
  the empty page, or the viewer iframe.
- `node scripts/site_check.mjs`: OK for the empty repository and the populated
  temporary copy. A negative test (temporarily removing one generated PDF)
  correctly failed with a missing-artifact error.
- `html-validate` on both HTML files: clean.

## 02:26 UTC — GitHub Pages and documentation observations

- Pages workflow YAML parses; `permissions`, `configure-pages`,
  `upload-pages-artifact`, and `deploy-pages` wiring are correct. It publishes
  the repository on `main`/manual dispatch and does not scrape. The repository
  Pages source must still be set to GitHub Actions in repository settings.
- It uploads `path: .`, so `docs/`, `scripts/`, and any committed `public/`
  files are published; not broken, but generated PDFs must only be committed
  after rights review.
- Out of scope, unchanged documentation mismatches: `docs/IMPORT.md` and
  `docs/PROJECT-STRUCTURE.md` say the archive entry is `enunciado.pdf`, while
  the importer writes `statement.pdf`; `docs/IMPORT.md` mentions a 2000 ms
  default while the importer uses a 15,000 ms base.
- No OBI PDF, exercise card, or catalogue data was added to the repository.

Status: done
