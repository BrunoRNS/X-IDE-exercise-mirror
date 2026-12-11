# X-IDE Exercise Mirror

An independent, Portuguese-language catalogue for finding Brazilian Informatics Olympiad (OBI) exercises and preparing study packages for the X-IDE ecosystem. The interface is a small static site intended for GitHub Pages.

## Rights and attribution

OBI exercise statements and PDFs remain copyrighted material of the Olimpíada Brasileira de Informática (OBI) and the institutions responsible for them. This project does not claim authorship, ownership, or a redistribution license for any copyright-reserved OBI material. No explicit redistribution license was found, and no copying authorization was granted by OBI; nothing here takes OBI authorship. OBI supports projects related to teaching, like this mirror. Every catalogue item links to the official OBI source. This version keeps generated artifacts local; nothing is published. The repository is independent and is not affiliated with or endorsed by OBI or X-IDE.

The website and its documentation are offered under **Creative Commons Attribution-NoDerivatives 4.0 International (CC BY-ND 4.0)**; see [LICENSE](LICENSE). Original examples, AI-use instructions, and illustrative subtasks authored by this project are separately offered under the **MIT License**; see [LICENSE-MIT](LICENSE-MIT). These project licenses do not apply to OBI content or X-IDE marks and assets.

## Coverage in this version

This initial version of the mirror covers **OBI exercises from 2020 through 2025 only**.
Discovery/scan artifacts for those years are built incrementally; earlier years (and any
not-yet-processed modalities/phases in 2020–2025) are **not scanned or included in this
version**. Other years were not done yet; support for additional years is planned for
future versions. Rights for publishing OBI content must still be confirmed.

## What the site provides

- Search and filter by title, year, phase, level, and modality.
- A PDF.js preview for same-origin PDFs produced by the importer, plus a direct source link.
- `.xide` study archives: ZIP files containing exactly one PDF entry. The archive comment contains UTF-8 JSON metadata; it is not a second ZIP entry.
- A detached `.sha256` file for each generated `.xide` archive.
- An OBI source scraper and page-range importer. PDF page ranges are explicit in a manifest so a complete exam booklet is never silently presented as a single exercise.
- A PDF task-boundary scanner that recognizes OBI's `Nome do arquivo:` heading and verifies the selected title and page range match exactly one detected task.

The project-specific ZIP wrapper is an interchange convention, **not a documented native X-IDE import format**. The metadata follows the problem fields found in X-IDE's `develop` branch (title, balloon, Big-O, recommendation/restriction, code examples, input/output examples, per-language limits, and PDF) and adds clearly labeled fictional subtasks. Consult [X-IDE develop](https://github.com/BrunoRNS/X-IDE/tree/develop) for the current application model. No claim is made that X-IDE automatically opens this archive.

## Run locally

The site is static: serve the repository root with any local HTTP server, for example `python3 -m http.server 8000`, then visit `http://localhost:8000`.

To publish, enable **Settings → Pages → Build and deployment → GitHub Actions**. The workflow in `.github/workflows/pages.yml` publishes the repository on pushes to `main` and manual runs. Do not commit third-party PDFs unless their redistribution is authorized.

## Import OBI material

See [docs/IMPORT.md](docs/IMPORT.md) for discovery, PDF scanning, page-range manifests, generated files, and integrity checks. The scraper reads public OBI pages and downloads PDFs only when explicitly run. This repository starts with an empty catalogue; no OBI statement has been copied into it.

## Project map

See [docs/PROJECT-STRUCTURE.md](docs/PROJECT-STRUCTURE.md) for the module layout and data flow.
