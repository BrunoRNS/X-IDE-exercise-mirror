# Continuation plan (todo graph)

Source of truth: `docs/OVERVIEW.md`. Repository docs stay in English;
the site UI stays pt-BR. No OBI PDF may be committed or published until the applicable
rights terms are confirmed; nothing here may assert a redistribution license.

Legend: `[ ]` todo, `[~]` running, `[x]` done, `[!]` blocked.

## Graph

```
P0 environment (venv)                         [x] parent
├── A1 discovery + rights statements          [~] agent:discovery
├── A2 detector research/implementation       [x] agent:detectors
├── A3 worker end-to-end validation           [x] agent:worker (58-1 and 59-1 measured)
└── A4 site QA                                [~] agent:site-qa
        A1 ──► B1 full scan of all PDFs       [~] agent:scan
        A2 ──► B1
        B1 ──► B2 reviewed manifests          [~] agent:manifests (2025 f1p2 pilot)
        B2 ──► C1 staged artifacts + verify   [ ] agent:artifacts
        A3, A4, C1 ──► C2 docs + final review [ ] parent
```

Hard rules for every agent:

- Work only inside `/save/X-IDE-exercise-mirror`; scope writes to your own files.
- Use `.venv/bin/python` (already created with `requirements.txt` installed).
- Never touch the pre-existing `xide-ogro-*` / `infra-*` containers.
- Never claim OBI content is MIT or redistributable.
- Append a timestamped entry to `docs/agent-reports/<your-name>.md` every ~5 minutes
  while working, and a final `Status:` line when done.

## Metadata standard (authoritative)

The `.xide` ZIP-comment JSON is defined by `schema/xide-exercise.schema.json`, built and
validated by `scripts/xide_metadata.py`, documented in `docs/METADATA.md`, with a full
example in `docs/metadata.example.json`.

- **No balloon color.**
- English only.
- 10 languages, canonical order: python, kotlin, java, cpp, c, csharp, rust, go, groovy,
  javascript. Kotlin is a `.kts` script (no `fun main`); C# uses Mono `class Program`.
- Exactly one project-authored solution code per language.
- `limits[].timeMs` is the per-language maximum (timeMax), integer ms, minimum 1000,
  defaults well spaced at 15000/30000/45000/60000 for slow/thermally throttled machines.
- Big-O, problem name, English problem-specific `recommentation` are required.
- Subtasks must be exercise-specific, at least two, concrete cases, points summing to 100.
- `scripts/scrape_obi.py` must call `xide_metadata.build_metadata()`; it must not
  hand-build metadata or reintroduce `balloon`.
