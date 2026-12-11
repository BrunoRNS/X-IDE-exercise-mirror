# Importing OBI exercises

The scraper uses the official OBI previous-years area for discovery: <https://olimpiada.ic.unicamp.br/passadas/>. It does not scrape on each visitor's browser request. The generated catalogue preserves official page and PDF links for attribution.

OBI PDFs may be complete exam booklets containing multiple tasks. A page interval must be reviewed against the source PDF and written in the manifest. The importer never guesses task boundaries. Confirm that the applicable OBI terms allow publication before publishing extracted PDFs or archives on a public GitHub Pages site. The files remain subject to OBI and responsible institutions' rights; project licenses do not relicense them.

## Requirements

Python 3.10 or newer and:

```sh
python -m pip install requests beautifulsoup4 pypdf
```

Or install the supported dependency ranges from the repository file:

```sh
python -m pip install -r requirements.txt
```

## Discover source PDFs

```sh
python scripts/scrape_obi.py --year 2025 --discover-only
```

The command writes `data/obi-2025-sources.json`. Review the labels and links. Discovery may return no individual PDFs when the official year page only links to phase pages; inspect those pages and record the actual official PDF URL in the exercise manifest.

Scan an official exam PDF to extract candidate task titles and physical PDF page ranges:

```sh
python scripts/scrape_obi.py --year 2025 --scan-pdf 'https://olimpiada.ic.unicamp.br/static/extras/obi2025/provas/ProvaOBI2025_f1p2.pdf'
```

Review its output against the PDF before using a candidate. During packaging, the importer scans again and rejects a range/title that does not match exactly one detected task. If a PDF uses a different layout or text extraction fails, the safe behavior is an error; extend the scanner for that layout instead of bypassing the check.

### Supported layouts

The scanner dispatches to explicit layout detectors in `scripts/scrape_obi.py` and keeps the
`[{"title", "startPage", "endPage"}]` contract, with 1-based inclusive physical PDF pages.

| Layout | Signature | Status |
| --- | --- | --- |
| Programming booklets, 2008–2025 | A running header, then a task title line, then `Nome do arquivo:` with the expected source filenames. | Supported. |
| Programming booklets, 2008–2014 | Same, but the heading reads `Nome do arquivo fonte:`. | Supported by the same detector (optional `fonte`). |
| Programming booklets, OBI2023 Phase 3 | The task title is followed by `Autor:`/`Autores:` before `Nome do arquivo:`. | Supported; credit lines are skipped so the title is not the author. |
| Iniciação booklets | Multiple-choice questions headed `Questão N`; several questions share each page. | Recognized but **not** convertible to page ranges. `--scan-pdf` prints `[]`, explains why on stderr, and exits 2. |
| Unrecognized/failed extraction | No supported heading, or several task headings on one page. | Error, exit 1. The importer also refuses to package it. |

A programming task is assumed to start at the top of the page that contains its heading. The
title is the nearest line above the heading after dropping running headers, pure page numbers,
`Autor:`/`Autores:` credits, colon-terminated labels, and generic labels such as `Tarefa` or
`Problema`. Page ranges run from
a task's heading page to the page before the next heading, so the last task ends on the PDF's
final page.

`--scan-pdf` exit codes: `0` for a supported layout, `2` for a recognized but unsupported
layout, and `1` for an unknown layout or download error.

### Detector self-check

Run the repeatable regression check before trusting a new year or layout:

```sh
.venv/bin/python scripts/check_detectors.py
```

It downloads a small embedded set of official PDFs and compares detected titles and page ranges
with verified expectations, including the known-good OBI2025 Programming Level 2 Phase 1
booklet (Festa Junina 3–4, Dieta 5–6, Cafeteria 7–9, Gráfico de Barras 10–11) and the older
`Nome do arquivo fonte:` layout. Multiple-choice cases assert that no page ranges are emitted.
Unreachable URLs are reported as `SKIP` and do not fail the run; a reachable mismatch is a
`FAIL` and exits non-zero. Use `--quiet` to print only failures and the summary.

### Known limitations that still need human review

- **Iniciação cannot use page-range extraction.** Each page usually contains two to six
  questions, so extracting the whole page would include neighbouring questions. Supporting
  those exercises requires page-region cropping or a different artifact format, not a manifest
  page range.
- **A task that starts mid-page is rejected.** If more than one `Nome do arquivo` heading
  appears on a page, the detector raises instead of guessing which range would be correct.
- **Pre-2011 font encodings can mangle accents.** For example, OBI2008 extracts a title as
  `Avi˜ ao` and OBI2009 as `Ca¸ cadores de Mitos`. The importer compares the manifest title with
  the detector's extracted text, so a human-corrected official spelling may be rejected; review
  these booklets manually and keep the extracted form only if it is acceptable, or improve text
  extraction with a font-aware dependency.
- **Trailing pages are not classified.** The last task always ends on the PDF's final page. The
  sampled 2008–2025 `Prova*` booklets end on task content, but a booklet with an appended answer
  key or blank page would need an explicit trim rule and human review.
- **The scanner does not infer year, phase, modality, or level.** Those manifest fields still
  come from the official source page and a reviewer.
- **The scanner does not verify visual boundaries.** Multi-column and figure-heavy pages still
  need a human to confirm that the extracted page range contains one complete task and no
  neighbouring task or cover/instruction page.

## Prepare a reviewed manifest

Use one object per exercise. `startPage` and `endPage` are 1-based PDF page numbers, inclusive. `sourcePdf` must be an HTTPS URL on the official OBI host. Example:

```json
[
  {
    "id": "obi2025-f1p2-example",
    "title": "Title checked against the official PDF",
    "year": 2025,
    "modality": "Programming",
    "level": "Level 2",
    "phase": "Phase 1",
    "sourcePdf": "https://olimpiada.ic.unicamp.br/static/extras/obi2025/provas/ProvaOBI2025_f1p2.pdf",
    "sourcePage": "https://olimpiada.ic.unicamp.br/passadas/OBI2025/",
    "startPage": 6,
    "endPage": 8,
    "bigo": "n",
    "examples": []
  }
]
```

The sample page interval and title are illustrative; verify exact exercise boundaries before use. `bigo` must use an X-IDE value: `n1`, `logn`, `n`, `nlogn`, `ne2`, or `ne3`. If `limits` is omitted, the importer writes a 2000 ms preparation default for all nine languages supported by X-IDE (`python`, `kotlin`, `java`, `cpp`, `c`, `rust`, `go`, `groovy`, `javascript`). You can supply per-language `{ "lang": "python", "timeMs": 2000 }` records instead, but the list must contain every supported language exactly once. The importer labels these X-IDE preparation limits, not official OBI limits; OBI PDFs do not establish language-specific runtime limits for all nine languages. Tune them for the exercise and runtime. Only include input/output examples if properly sourced and labeled. Never invent or imply OBI judging cases.

## Generate and verify

```sh
python scripts/scrape_obi.py --year 2025 --manifest data/obi-2025-manifest.json
```

For each exercise, output is written under `public/exercises/<year>/<id>/`:

- `<id>.xide`: ZIP with exactly one `enunciado.pdf` entry; JSON metadata is stored in the ZIP comment.
- `<id>.xide.sha256`: SHA-256 digest and archive filename.
- `enunciado.pdf`: extracted PDF, independently viewable/downloadable.

The catalogue is refreshed in `data/catalog.json` and `assets/js/catalog.js`. Verify an archive and inspect its comment with Python:

```python
import zipfile
with zipfile.ZipFile("task.xide") as archive:
    print(archive.namelist())       # exactly ['enunciado.pdf']
    print(archive.comment.decode()) # JSON metadata
```

On Linux, verify the detached checksum with `sha256sum -c task.xide.sha256`. Publish only content whose redistribution terms allow it. GitHub Pages publishes committed files; the workflow does not run the scraper or fetch OBI content automatically.
