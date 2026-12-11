# Project structure

The site is split by responsibility. The root `index.html` contains semantic layout and references dedicated style and script modules.

## Modules

- `assets/css/site.css`: responsive styles and layout.
- `assets/js/app.js`: search, filters, cards, and PDF.js viewer integration.
- `assets/js/catalog.js`: generated browser catalogue; do not edit by hand.
- `assets/img/xide-logo.png`: X-IDE logo copied from the X-IDE `develop` repository. The mark remains owned by its owner and is used for identification only.
- `data/catalog.json`: generated source catalogue.
- `data/obi-<year>-sources.json`: official PDF links discovered by the scraper.
- `scripts/scrape_obi.py`: official-page discovery, PDF page extraction, `.xide` packaging, and SHA-256 generation.
- `public/exercises/<year>/<id>/`: generated exercise PDF, `.xide`, and checksum. These are build outputs containing third-party material and are not included initially.
- `.github/workflows/pages.yml`: GitHub Pages deployment.

## Data flow

The Python scraper discovers PDF links from an official OBI year page. A curator maps each exercise to its source PDF and inclusive printed PDF page range in a JSON manifest. The script downloads that OBI PDF over HTTPS, extracts only the specified pages, writes one PDF beside the archive, creates an archive with one PDF member and a JSON ZIP comment, writes a detached SHA-256, and refreshes the static catalogue. The browser consumes the catalogue; it does not scrape OBI when a visitor loads the page.

## `.xide` archive contract

The `.xide` extension is a project-defined ZIP convention. The archive contains exactly `enunciado.pdf`; metadata is stored in the ZIP comment (`ZipFile.comment`) as UTF-8 JSON, not as another file entry. Metadata includes the documented X-IDE problem fields visible in `develop`, source and rights attribution, the PDF hash, and `xideSubtasks`. Subtasks are fictional examples authored by this repository under MIT and explicitly marked fictional. Blank input/output placeholders are not official examples or judging tests.

The current public X-IDE source documents PDF-backed problems and fields such as title, balloon color, Big-O, recommendation/restriction, code examples, input/output examples, and language time limits. It does not document this ZIP-comment format or a subtask import format. Treat the archive as a study/interchange package until X-IDE documents or implements an importer.
