#!/usr/bin/env python3
"""Import public OBI exam PDFs and create independent .xide study packages.

Requirements: pip install requests beautifulsoup4 pypdf
Page ranges are declared in a manifest to avoid publishing whole booklets or
cutting statements incorrectly. See docs/IMPORT.md.
"""
from __future__ import annotations
import argparse, hashlib, json, re, sys, zipfile
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import xide_metadata  # noqa: E402  (canonical .xide metadata)

BASE = "https://olimpiada.ic.unicamp.br"
HEADERS = {"User-Agent": "X-IDE-Exercise-Mirror/1.0 (community study index; see repository README)"}
BIG_O_VALUES = set(xide_metadata.BIGO_VALUES)

def get(url: str) -> requests.Response:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != urlparse(BASE).hostname or parsed.username or parsed.password:
        raise ValueError(f"URL is not on the official OBI HTTPS host: {url}")
    response = requests.get(url, headers=HEADERS, timeout=(10, 90))
    response.raise_for_status()
    return response

def discover(year: int) -> list[dict]:
    """Crawl official year/phase pages and collect linked OBI PDFs."""
    root_page = f"{BASE}/passadas/OBI{year}/"
    queue, visited, sources = [(root_page, 0)], set(), []
    while queue:
        page_url, depth = queue.pop(0)
        if page_url in visited:
            continue
        visited.add(page_url)
        soup = BeautifulSoup(get(page_url).text, "html.parser")
        for anchor in soup.select("a[href]"):
            href = urljoin(page_url, anchor["href"])
            if urlparse(href).netloc != urlparse(BASE).netloc:
                continue
            label = " ".join(anchor.get_text(" ", strip=True).split())
            if re.search(r"\.pdf(?:$|\?)", href, re.I):
                sources.append({"label": label or Path(href.split("?")[0]).name, "url": href, "sourcePage": page_url})
            elif depth < 2 and f"OBI{year}" in href and href.startswith(BASE):
                queue.append((href, depth + 1))
    unique = {source["url"]: source for source in sources}
    return list(unique.values())

# Layout 1 (programming booklets, observed 2008-2025): each task starts at the
# top of a page with a title line followed by a "Nome do arquivo:" heading. Older
# booklets (2008-2014) spell the heading "Nome do arquivo fonte:".
PROGRAMMING_HEADING_RE = re.compile(
    r"(?im)^[ \t]*Nome[ \t]+do[ \t]+arquivo(?:[ \t]+fonte)?[ \t]*:"
)
# Layout 2 (Iniciação booklets): multiple-choice questions headed "Questão N".
# The 2017 PDF extracts accents as separate glyphs ("Quest˜ ao 1."), hence the
# loose token between "Quest" and the question number.
MULTIPLE_CHOICE_HEADING_RE = re.compile(
    r"(?im)^[ \t]*Quest\S{0,10}[ \t]+(?:\S+[ \t]+)?\d{1,3}\b"
)
# Running headers contain the year/phase/level; a page number may be glued on.
HEADER_NOISE_RE = re.compile(
    r"OBI[ \t]*20\d\d|Fase[ \t]+\d|N[ií]vel[ \t]+\w+|Modalidade|Olimp[ií]ada[ \t]+Brasileira",
    re.I,
)
# OBI2023 Phase 3 booklets put an author credit between the title and the
# "Nome do arquivo" heading ("Autor: ..." / "Autores: ...").
CREDIT_LINE_RE = re.compile(r"^Aut(?:or|ora|ores|oras)\s*:", re.I)
# Section labels that are never task titles if a layout puts them above the heading.
GENERIC_TASK_LABELS = {"tarefa", "problema", "exercício", "exercicio", "questão", "questao"}


class UnsupportedLayoutError(ValueError):
    """A recognized OBI layout whose tasks cannot be expressed as page ranges."""


def _page_text(page) -> str:
    # OBI PDFs use a private glyph code for the ``fi`` ligature. Python treats
    # that control byte as a line break, so normalize it before splitting lines.
    return (page.extract_text() or "").replace("\x1c", "fi")


def _title_before(text: str, marker_start: int, page_number: int) -> str:
    """Return the nearest line above a heading, ignoring running headers and noise."""
    candidates = []
    for line in (line.strip() for line in text[:marker_start].splitlines()):
        if not line:
            continue
        if HEADER_NOISE_RE.search(line):
            continue
        if CREDIT_LINE_RE.search(line):
            continue
        if line.casefold() in GENERIC_TASK_LABELS:
            continue
        if line.endswith(":"):
            continue
        if re.fullmatch(r"[\d\s.,;:/\\|–—-]+", line):
            continue
        candidates.append(line)
    if not candidates:
        raise ValueError(f"Could not determine task title on PDF page {page_number}")
    return re.sub(r"\s+", " ", candidates[-1]).strip(" -–—")


def detect_programming_tasks(reader: PdfReader) -> list[dict] | None:
    """Detect programming tasks from the 'Nome do arquivo[: fonte]:' heading.

    Returns None when the booklet has no such heading, so the caller can try the
    next layout. Raises when a single page holds more than one heading, because
    the 1-based inclusive page-range contract cannot isolate those tasks.
    """
    starts = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = _page_text(page)
        markers = list(PROGRAMMING_HEADING_RE.finditer(text))
        if not markers:
            continue
        if len(markers) > 1:
            raise UnsupportedLayoutError(
                f"PDF page {page_number} contains {len(markers)} 'Nome do arquivo' headings; "
                "a single page range cannot isolate them"
            )
        marker = markers[0]
        starts.append({"title": _title_before(text, marker.start(), page_number), "startPage": page_number})
    if not starts:
        return None
    tasks = []
    for index, task in enumerate(starts):
        end_page = (starts[index + 1]["startPage"] - 1) if index + 1 < len(starts) else len(reader.pages)
        if end_page < task["startPage"]:
            raise ValueError(f"Invalid detected page range for {task['title']}")
        tasks.append({**task, "endPage": end_page})
    return tasks


def detect_multiple_choice_questions(reader: PdfReader) -> list[dict] | None:
    """Recognize the Iniciação multiple-choice layout and count its questions.

    Returns per-page question counts, or None. This layout is recognized but not
    converted into task ranges: several questions share a page, so page-based
    extraction would include neighbouring questions.
    """
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        count = len(MULTIPLE_CHOICE_HEADING_RE.findall(_page_text(page)))
        if count:
            pages.append({"page": page_number, "count": count})
    return pages or None


def classify_pdf(reader: PdfReader) -> dict:
    """Identify the booklet layout and return detected programming tasks."""
    tasks = detect_programming_tasks(reader)
    if tasks is not None:
        return {"layout": "programming-nome-arquivo", "tasks": tasks}
    questions = detect_multiple_choice_questions(reader)
    if questions is not None:
        return {"layout": "multiple-choice-questao", "questionPages": questions}
    return {"layout": "unknown", "tasks": []}


def find_tasks(reader: PdfReader) -> list[dict]:
    """Detect importable tasks for a supported layout.

    The output contract is ``[{"title", "startPage", "endPage"}]`` with 1-based,
    inclusive physical PDF pages. Recognized layouts that cannot satisfy it raise
    ``UnsupportedLayoutError``; unknown layouts raise ``ValueError``.
    """
    classified = classify_pdf(reader)
    if classified["layout"] == "programming-nome-arquivo":
        return classified["tasks"]
    if classified["layout"] == "multiple-choice-questao":
        total = sum(entry["count"] for entry in classified["questionPages"])
        raise UnsupportedLayoutError(
            f"multiple-choice (Iniciação) layout detected with {total} 'Questão' headings; "
            "several questions share each page, so no single-exercise page range can be emitted"
        )
    raise ValueError(
        "No supported OBI task heading found; expected 'Nome do arquivo:' (2008-2025 programming) "
        "or 'Nome do arquivo fonte:' (2008-2014 programming)"
    )

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, required=True, help="OBI year, for example 2025")
    parser.add_argument("--discover-only", action="store_true", help="scrape the official page and save discovered sources")
    parser.add_argument("--scan-pdf", help="scan an official OBI PDF URL and print detected task titles and page ranges")
    parser.add_argument("--manifest", type=Path, help="JSON manifest with exercises and page ranges (1-based, inclusive)")
    parser.add_argument("--output", type=Path, default=ROOT / "public" / "exercises")
    args = parser.parse_args()
    if args.scan_pdf:
        if not args.scan_pdf.startswith("https://olimpiada.ic.unicamp.br/"):
            parser.error("--scan-pdf must point to an HTTPS PDF hosted by the official OBI domain")
        from io import BytesIO
        reader = PdfReader(BytesIO(get(args.scan_pdf).content))
        try:
            scanned = find_tasks(reader)
        except UnsupportedLayoutError as error:
            # Keep the JSON output contract (a list) while making the reason
            # explicit on stderr and using exit code 2 for recognized-unsupported.
            print(json.dumps([], ensure_ascii=False, indent=2))
            print(f"Unsupported layout: {error}", file=sys.stderr)
            return 2
        print(json.dumps(scanned, ensure_ascii=False, indent=2))
        return 0
    if args.discover_only:
        sources = discover(args.year)
        target = ROOT / "data" / f"obi-{args.year}-sources.json"
        target.write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Found {len(sources)} PDFs; sources saved to {target.relative_to(ROOT)}")
        return 0
    if not args.manifest:
        parser.error("provide --manifest, --scan-pdf, or --discover-only")
    manifest_path = args.manifest.resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, list):
        raise ValueError("Manifest must contain a JSON array")
    output_root = args.output.resolve()
    try:
        output_root.relative_to((ROOT / "public").resolve())
    except ValueError:
        raise ValueError("Output directory must be inside the repository's public directory") from None
    catalog = []
    seen_ids: set[str] = set()
    source_cache = {}
    for item in manifest:
        if not isinstance(item, dict):
            raise ValueError("Each manifest entry must be a JSON object")
        required = ("id", "title", "year", "modality", "level", "phase", "sourcePdf", "sourcePage",
                    "startPage", "endPage", "bigo", "recommentation", "exampleCodes", "subtasks")
        missing = [key for key in required if key not in item]
        if missing:
            raise ValueError(f"{item.get('id', '?')}: missing fields {', '.join(missing)}")
        if not isinstance(item["id"], str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,99}", item["id"]):
            raise ValueError("Exercise IDs must contain 1–100 ASCII letters, digits, underscores, or hyphens")
        if item["id"] in seen_ids:
            raise ValueError(f"{item['id']}: duplicate exercise id in the manifest")
        seen_ids.add(item["id"])
        if not isinstance(item["title"], str) or not item["title"].strip():
            raise ValueError(f"{item['id']}: title must be a non-empty string")
        if int(item["year"]) != args.year or int(item["startPage"]) < 1 or int(item["endPage"]) < int(item["startPage"]):
            raise ValueError(f"{item['id']}: invalid year or page range")
        if item["bigo"] not in BIG_O_VALUES:
            raise ValueError(f"{item['id']}: bigo must be one of {', '.join(sorted(BIG_O_VALUES))}")
        if not item["sourcePage"].startswith(BASE + "/"):
            raise ValueError(f"{item['id']}: sourcePage must be an HTTPS OBI page")
        source_url = item["sourcePdf"]
        if source_url not in source_cache:
            source_cache[source_url] = get(source_url).content
        from io import BytesIO
        source_bytes = source_cache[source_url]
        if b"%PDF-" not in source_bytes[:1024]:
            raise ValueError(f"{item['id']}: official source URL did not return a PDF")
        reader = PdfReader(BytesIO(source_bytes))
        if int(item["endPage"]) > len(reader.pages):
            raise ValueError(f"{item['id']}: PDF has {len(reader.pages)} pages")
        detected = find_tasks(reader)
        matching = [task for task in detected if task["startPage"] == int(item["startPage"]) and task["endPage"] == int(item["endPage"])]
        if len(matching) != 1 or re.sub(r"\s+", " ", matching[0]["title"]).casefold() != re.sub(r"\s+", " ", item["title"]).casefold():
            raise ValueError(f"{item['id']}: page range/title does not match exactly one detected OBI task; detected candidates: {json.dumps(detected, ensure_ascii=False)}")
        limits = item.get("limits")
        writer = PdfWriter()
        for index in range(int(item["startPage"])-1, int(item["endPage"])):
            writer.add_page(reader.pages[index])
        directory = output_root / str(args.year) / item["id"]
        directory.mkdir(parents=True, exist_ok=True)
        pdf_name = xide_metadata.STATEMENT_FILE
        pdf_path = directory / pdf_name
        with pdf_path.open("wb") as file:
            writer.write(file)
        pdf_hash = sha256(pdf_path)
        metadata = xide_metadata.build_metadata(
            title=item["title"],
            bigo=item["bigo"],
            recommentation=item["recommentation"],
            example_codes=item["exampleCodes"],
            examples=item.get("examples", []),
            limits=limits,
            subtasks=item["subtasks"],
            ai_instructions=item.get("aiInstructions", xide_metadata.AI_INSTRUCTIONS),
            statement_sha256=pdf_hash,
            statement_page_count=int(item["endPage"]) - int(item["startPage"]) + 1,
            source_start_page=int(item["startPage"]),
            source_end_page=int(item["endPage"]),
            source_pdf_url=source_url,
            source_page_url=item["sourcePage"],
        )
        package = directory / f"{item['id']}.xide"
        with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.write(pdf_path, arcname=pdf_name)
            archive.comment = xide_metadata.canonical_json(metadata).encode("utf-8")
        digest = sha256(package)
        checksum_path = directory / f"{item['id']}.xide.sha256"
        checksum_path.write_text(f"{digest}  {package.name}\n", encoding="ascii")
        # Relative links also work when this repository is published at /<repo>/ on Pages.
        rel = lambda p: p.relative_to(ROOT / "public").as_posix()
        catalog.append({"id": item["id"], "title": item["title"], "year": args.year,
                        "modality": item["modality"], "phase": item["phase"], "level": item.get("level", ""),
                        "sourcePage": item["sourcePage"], "pdf": rel(pdf_path),
                        "package": rel(package), "sha256": rel(checksum_path)})
        print(f"Created {package} ({digest})")
    (ROOT / "data" / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    js = "// Generated by scripts/scrape_obi.py\nwindow.XIDE_CATALOG = " + json.dumps(catalog, ensure_ascii=False, indent=2) + ";\n"
    (ROOT / "assets" / "js" / "catalog.js").write_text(js, encoding="utf-8")
    print(f"Catalogue updated ({len(catalog)} items). Files under public/exercises contain third-party PDFs.")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (requests.RequestException, ValueError, zipfile.BadZipFile) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1)
