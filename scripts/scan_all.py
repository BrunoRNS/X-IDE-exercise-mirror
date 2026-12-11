#!/usr/bin/env python3
"""Scan discovered OBI PDFs for one year, writing per-PDF results + summary.

Usage: python scripts/scan_all.py --year 2025
Outputs data/scans/<year>/<slug>.json and data/scans/<year>/summary.json
"""
from __future__ import annotations
import argparse, json, re, sys, time
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from scrape_obi import classify_pdf  # noqa: E402
from pypdf import PdfReader  # noqa: E402

HEADERS = {"User-Agent": "X-IDE-Exercise-Mirror/1.0 (community study index)"}
OFFICIAL = "https://olimpiada.ic.unicamp.br/"


def slug(url: str) -> str:
    name = url.split("?")[0].rstrip("/").split("/")[-1]
    name = re.sub(r"\.pdf$", "", name, flags=re.I)
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name) or "document"


def fetch(url: str, session, retries: int = 3) -> bytes:
    last = None
    for attempt in range(retries):
        try:
            response = session.get(url, timeout=(10, 90))
            response.raise_for_status()
            return response.content
        except Exception as error:  # noqa: BLE001
            last = error
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(str(last))


def scan_pdf(url: str, session) -> dict:
    payload = fetch(url, session)
    if b"%PDF-" not in payload[:1024]:
        raise ValueError("URL did not return a PDF")
    reader = PdfReader(BytesIO(payload))
    info = classify_pdf(reader)
    out: dict = {
        "url": url,
        "pageCount": len(reader.pages),
        "layout": info["layout"],
    }
    if info["layout"] == "programming-nome-arquivo":
        tasks = info["tasks"]
        out["tasks"] = tasks
        out["convertible"] = True
        out["rangeChecks"] = range_checks(tasks, len(reader.pages))
    elif info["layout"] == "multiple-choice-questao":
        pages = info.get("questionPages", [])
        out["questionCount"] = sum(int(p.get("count", 0)) for p in pages)
        out["questionPages"] = pages
        out["convertible"] = False
    else:
        out["convertible"] = False
    return out


def range_checks(tasks: list[dict], page_count: int) -> list[str]:
    problems = []
    prev_end = 0
    for task in tasks:
        if task["endPage"] > page_count or task["startPage"] < 1:
            problems.append(f"{task['title']}: range outside PDF")
        if task["startPage"] <= prev_end:
            problems.append(f"{task['title']}: overlaps previous task")
        prev_end = task["endPage"]
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--limit", type=int, default=0, help="stop after N PDFs (0 = all)")
    args = parser.parse_args()

    year = args.year
    sources_path = ROOT / "data" / f"obi-{year}-sources.json"
    if not sources_path.is_file():
        print(f"missing {sources_path}", file=sys.stderr)
        return 1
    sources = json.loads(sources_path.read_text(encoding="utf-8"))
    out_dir = ROOT / "data" / "scans" / str(year)
    out_dir.mkdir(parents=True, exist_ok=True)

    import requests
    session = requests.Session()
    session.headers.update(HEADERS)

    seen: set[str] = set()
    results = []
    scanned = 0
    for source in sources:
        url = source.get("url") or ""
        if not url.startswith(OFFICIAL) or url in seen:
            continue
        seen.add(url)
        label = source.get("label", "")
        source_page = source.get("sourcePage", "")
        entry: dict = {"year": year, "label": label, "url": url, "sourcePage": source_page,
                       "slug": slug(url)}
        try:
            scan = scan_pdf(url, session)
            entry.update(scan)
            entry["status"] = "scanned"
        except Exception as error:  # noqa: BLE001
            message = str(error)[:800]
            if "404" in message or "Not Found" in message:
                entry["status"] = "ignored"
                entry["ignoredReason"] = "Source returned 404 on the OBI server; skipped."
                entry["error"] = message
            else:
                entry["status"] = "error"
                entry["error"] = message
        (out_dir / f"{entry['slug']}.json").write_text(
            json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        results.append(entry)
        scanned += 1
        print(f"[{scanned}] {entry['status']} {entry['slug']} {entry.get('layout', '')} {len(entry.get('tasks', []))}", flush=True)
        if args.limit and scanned >= args.limit:
            break
        time.sleep(0.3)

    summary = summarize(year, results, total_sources=len(sources))
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def summarize(year: int, results: list[dict], total_sources: int) -> dict:
    scanned = [r for r in results if r.get("status") == "scanned"]
    errors = [r for r in results if r.get("status") == "error"]
    ignored = [r for r in results if r.get("status") == "ignored"]
    programming = [r for r in scanned if r.get("layout") == "programming-nome-arquivo"]
    multi = [r for r in scanned if r.get("layout") == "multiple-choice-questao"]
    unknown = [r for r in scanned if r.get("layout") == "unknown"]
    tasks = sum(len(r.get("tasks", [])) for r in programming)
    return {
        "year": year,
        "totalSources": total_sources,
        "scanned": len(scanned),
        "errors": len(errors),
        "ignored": len(ignored),
        "programmingBooklets": len(programming),
        "multipleChoiceBooklets": len(multi),
        "unknownLayout": len(unknown),
        "tasksDetected": tasks,
        "multipleChoiceQuestions": sum(r.get("questionCount", 0) for r in multi),
        "rangeCheckProblems": [c for r in programming for c in r.get("rangeChecks", [])],
        "failedUrls": [{"url": r.get("url"), "error": r.get("error", "")} for r in errors],
        "ignoredUrls": [{"url": r.get("url"), "reason": r.get("ignoredReason", "404 source unavailable")} for r in ignored],
        "notScanned": max(0, total_sources - len(results)),
    }


if __name__ == "__main__":
    raise SystemExit(main())
