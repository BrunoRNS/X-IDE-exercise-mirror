# Detectors agent report

Agent: `detectors` — A2 in `docs/agent-reports/PLAN.md`. Goal: make task detection
reliable across OBI booklet layouts, without weakening the importer's exact
title/page-range verification in `scripts/scrape_obi.py:main()`.

Scope: `scripts/scrape_obi.py`, `scripts/check_detectors.py`, `docs/IMPORT.md`,
this file, and `/tmp/opencode` scratch data. No data manifests, catalogue, site
assets, README, or handoff are edited. No OBI content is committed; downloaded
PDFs stay in `/tmp/opencode/detectors/pdfs/`.

## 02:10 UTC — started, current detector understood

- Read the handoff (Step 3), `docs/agent-reports/PLAN.md`, `scripts/scrape_obi.py`,
  and `docs/IMPORT.md`.
- Current `find_tasks()` scans every page for a line beginning
  `Nome do arquivo:` (case-insensitive, after replacing the `\x1c` glyph with `fi`),
  takes the last non-header line before it as the title, and assigns ranges
  `startPage .. next_start-1`, with the last task ending on the final page.
- Known-good baseline remains OBI2025 `f1p2`: Festa Junina 3-4, Dieta 5-6,
  Cafeteria 7-9, Gráfico de Barras 10-11.
- Downloaded sample PDFs to `/tmp/opencode/detectors/pdfs/` and began scanning
  across years/modalities. Found immediately: OBI2025 Iniciação uses a
  multiple-choice `Questão N` layout (no `Nome do arquivo:`), so the current
  detector returns `[]`.

## 02:12 UTC — explicit layout dispatch implemented

- Replaced the single regex in `find_tasks()` with an ordered dispatch:
  - `detect_programming_tasks()`: `Nome do arquivo[: fonte]:` heading, title from
    the nearest clean line above it (drops running headers, pure page numbers,
    colon-terminated labels, and generic `Tarefa`/`Problema` labels).
  - `detect_multiple_choice_questions()`: recognizes `Questão N` headings,
    including the 2017 broken-accent form (`Quest˜ ao 1.`), and counts them per
    page.
  - `classify_pdf()`: returns the layout name plus tasks or per-page question
    counts.
- `find_tasks()` keeps the `[{title,startPage,endPage}]` contract. A recognized
  multiple-choice booklet raises `UnsupportedLayoutError` instead of emitting
  overlapping page ranges; unknown layouts raise `ValueError`.
- `--scan-pdf` keeps the JSON-list contract: supported layout exits 0,
  recognized-unsupported prints `[]` plus the reason on stderr and exits 2,
  unknown layout/download error exits 1. The official-host guard is unchanged.
- `main()` still re-scans and requires the manifest title/range to match exactly
  one detected task; that verification was not weakened.

## 02:15 UTC — self-check and documentation

- Added `scripts/check_detectors.py`. It contains an embedded JSON fixture of
  official OBI HTTPS PDFs with verified titles/pages, runs the real dispatch, and
  reports PASS/FAIL/SKIP. Unreachable URLs are SKIP and do not fail; reachable
  mismatches exit non-zero. A simulated-offline run produced only SKIPs and
  exit 0; a deliberately wrong expectation produced FAIL and exit 1.
- Updated `docs/IMPORT.md` with the supported layout table, exit codes, the
  self-check command, and the human-review limitations.
- Initial run: 11/11 cases passed (baseline, 2025 f1p1/f2p2, 2024, 2023, 2021,
  2014 `Nome do arquivo fonte`, 2025 CF, and three Iniciação booklets).

## 02:20 UTC — broader survey and OBI2023 author-credit fix

- Crawled whole years and ran the detector over every `ProvaOBI*` booklet:
  - 2025: 24 booklets; all programming booklets detected, all Iniciação/MC
    booklets classified multiple-choice (15/20/30/40/50 questions by level).
  - 2024: 25 booklets; same split, all programming detected.
  - 2023: 21 booklets; all programming and CF detected.
  - 2008–2022 sample of `f2p2`/`f3p2`: all programming booklets detected; the
    corresponding `f2i2`/`f3i2` booklets all classified multiple-choice.
- Found a real title bug: OBI2023 Phase 3 places `Autor:`/`Autores:` between the
  title and `Nome do arquivo:`, so the detector returned the author as the
  title. Added `CREDIT_LINE_RE` to skip those lines. Re-verified OBI2023
  f3p2/f3pj/f3p1/f3ps titles (Pirâmide, Transportes, Oficina Mecânica, Trio de
  Bonecas, Fast-Food, Cabo de guerra, Tesouro, Metrônibus, Dominó Nlogônico).
- Added the OBI2023 f3p2 case to the self-check. Final run: 12/12 passed,
  0 failed, 0 skipped.
- Confirmed the pre-2010 first tasks are genuine: OBI2008 f1p2 page 2 is titled
  `OBI` and OBI2009 f1p2 page 2 is titled `Notas da Prova`, both with real
  statements and `Nome do arquivo fonte:` headings.

## 02:21 UTC — metadata spec note and status

- The new canonical metadata spec (`schema/xide-exercise.schema.json`,
  `scripts/xide_metadata.py`, `docs/metadata.example.json`) was read.
- **`scripts/scrape_obi.py` still contains the legacy hand-built metadata block
  and `fake_subtasks()`.** It was intentionally left untouched because replacing
  it requires per-exercise artifact content (10 non-empty `exampleCodes`,
  exercise-specific subtasks summing to 100, Big-O, English `recommentation`)
  that belongs to the artifact phase, not detector work. It must be rewired in
  the next phase to `xide_metadata.build_metadata(...)`; the old shape includes a
  `balloon` field, a 9-language list (missing `csharp`), `formatVersion` `"1.0"`,
  and generic placeholder subtasks, all forbidden by the new spec. Do not ship a
  package until that rewiring is done.
- No data manifest, catalogue, site asset, README, or handoff was edited.
- Verified the detector-only changes with `py_compile` and the 12-case self-check.

Remaining limitations (documented in `docs/IMPORT.md`): Iniciação/MC booklets
cannot be represented as single-exercise page ranges and need human cropping;
mid-page task starts are rejected; pre-2011 font encodings can mangle accents;
trailing answer-key/blank pages are not auto-trimmed; year/phase/level and visual
boundaries still need human confirmation.

Status: done
