# Upstream X-IDE reference and drift

Tracked upstream: <https://github.com/BrunoRNS/X-IDE> (`develop`).

## Pinned state used by this repository

| Item | Value |
| --- | --- |
| Worker image | `luisotavio13/xide-submit:develop-58-1` |
| Image revision label | `2caa744c17108f31084d4b27b7f725b6e6968738` |
| Image digest | `sha256:c9f8320d2c62f...` (see `docs/WORKER-VALIDATION.md` for the full digest) |
| Image created | 2026-12-09 22:00 UTC |

The generated `.xide` metadata links to `https://github.com/BrunoRNS/X-IDE/tree/develop`,
which resolves to whatever is current, not to the pinned revision.

## Drift observed on 2026-12-10

- `develop` head: `2d2601271049` (merge of PR #35, "feature-add-view-submission"),
  14 commits ahead of `2caa744`.
- No Docker Hub tag existed for the new head when checked (`sha-2d2601271049`,
  `develop-59-1`, `latest` all returned 404). A new CD workflow
  (`.github/workflows/cd.yml`) now builds and publishes on `develop` pushes, so a new
  tag is expected eventually.

## What changed and who is affected

- **`/submit` response (worker validation):** the response now carries `verdict`,
  per-subtask `subtaskResults` (`{passed, verdict, failedCase, message}`), and the
  server-side response adds `submissionId`, `codeReviewPassed`, `codeReviewError`.
  Verdict enum: `ACCEPTED`, `WRONG_ANSWER`, `TIME_LIMIT_EXCEEDED`, `RUNTIME_ERROR`,
  `COMPILATION_ERROR`, `OUTPUT_LIMIT_EXCEEDED`.
- **`/submit` request (worker validation):** `SubmitRequest(language, fileName, code,
  subtasks, timeoutMs, memoryMb)`; `Subtask(timeoutMs, memoryMb, cases)` where the
  timeout is one execution-time budget shared across the subtask's cases.
- **Configuration (docs and limits):** confirmed defaults are
  `SUBMIT_DEFAULT_TIMEOUT_MS=5000`, `SUBMIT_MAX_TIMEOUT_MS=60000`,
  `SUBMIT_COMPILE_TIMEOUT_MS=30000`. Language factors are unchanged (C/C++/Go/Rust 1x,
  Java/JavaScript/Python 2x, Groovy 3x, Kotlin 4x). C# was added to the worker factor
  map; it is not part of this project's nine-language metadata.
- **Importer metadata (`scripts/scrape_obi.py`):** the problem fields consumed by
  `develop` did not change in this delta, so the generated JSON is still valid. The
  `xideReference` URL keeps pointing at a moving branch by design; the pinned image
  revision is the authoritative reference for worker behaviour.
- **Not affected:** the website shell, catalogue format, OBI discovery, and PDF
  detection.

## Rule

Do not claim this repository validates the current `develop` head. State the revision
and image tag that were actually tested, and re-check tags before publishing new worker
results.
