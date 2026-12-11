#!/usr/bin/env python3
"""Build docs/INVENTORY.md + docs/inventory.json for OBI years 2020-2025.

Merges discovered sources (data/obi-<year>-sources.json) with scan results
(data/scans/<year>/<slug>.json) when present. Rights status remains explicit.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from scan_all import slug, OFFICIAL  # noqa: E402

YEARS = list(range(2020, 2026))

def slugify(url): return slug(url)

def main() -> int:
    rows = []
    for year in YEARS:
        sources_path = ROOT / "data" / f"obi-{year}-sources.json"
        sources = json.loads(sources_path.read_text(encoding="utf-8")) if sources_path.is_file() else []
        scan_dir = ROOT / "data" / "scans" / str(year)
        seen = set()
        for source in sources:
            url = source.get("url") or ""
            if not url.startswith(OFFICIAL) or url in seen:
                continue
            seen.add(url)
            s = slugify(url)
            scan_path = scan_dir / f"{s}.json"
            scan = json.loads(scan_path.read_text(encoding="utf-8")) if scan_path.is_file() else None
            if scan is None:
                scan_status = "not scanned"
                layout = None
                tasks = None
            elif scan.get("status") == "ignored":
                scan_status = "ignored (404 source unavailable on OBI server)"
                layout = None
                tasks = None
            elif scan.get("status") == "error":
                scan_status = "error"
                layout = None
                tasks = None
            elif scan.get("layout") == "programming-nome-arquivo":
                scan_status = f"scanned: {len(scan.get('tasks', []))} task(s)"
                layout = scan.get("layout")
                tasks = len(scan.get("tasks", []))
            elif scan.get("layout") == "multiple-choice-questao":
                scan_status = f"scanned: multiple-choice ({scan.get('questionCount', '?')} questions), not convertible"
                layout = scan.get("layout")
                tasks = None
            else:
                scan_status = "scanned: unknown layout"
                layout = scan.get("layout")
                tasks = None
            # best-effort modality/phase/level from label + url
            text = (source.get("label", "") + " " + url).lower()
            modality = "Iniciação" if "iniciacao" in text or "inicia" in text else (
                "Programming" if "prova" in text else None)
            phase = None
            m = re.search(r"f(\d)\b", url.lower())
            if m:
                phase = f"Phase {m.group(1)}"
            elif "f1" in url.lower(): phase = "Phase 1"
            rows.append({
                "year": year,
                "pdfLabel": source.get("label", ""),
                "pdfUrl": url,
                "sourcePage": source.get("sourcePage", ""),
                "modality": modality,
                "phase": phase,
                "scanStatus": scan_status,
                "scanLayout": layout,
                "taskCount": tasks,
                "manifestStatus": "none",
                "rightsStatus": "no explicit OBI license; no authorship claimed; local artifacts in this version; nothing published",
                "slug": s,
            })
    per_year = {str(y): sum(1 for r in rows if r["year"] == y) for y in YEARS}
    totals = {
        "scopeYears": f"{YEARS[0]}-{YEARS[-1]}",
        "pdfs": len(rows),
        "scanned": sum(1 for r in rows if r["scanStatus"].startswith("scanned")),
        "programmingBooklets": sum(1 for r in rows if r.get("scanLayout") == "programming-nome-arquivo"),
        "tasksDetected": sum(r["taskCount"] or 0 for r in rows),
        "multipleChoice": sum(1 for r in rows if r.get("scanLayout") == "multiple-choice-questao"),
        "otherYearsIncluded": False,
    }
    inventory = {"scope": {"years": YEARS, "note": "Other years are not in this version; planned for future versions."},
                 "totals": totals, "pdfs": rows}
    (ROOT / "docs" / "inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = ["# Inventory (OBI 2020–2025)", "",
             "Scope: this initial version covers **OBI 2020–2025 only**; other years were not done and are planned for future versions.",
             "Source PDFs are listed when discoverable on official pages. Rights are not confirmed; nothing here grants OBI permission.",
             "", "## Totals", ""]
    lines += [f"- PDFs discovered: {totals['pdfs']}", f"- Scanned: {totals['scanned']}",
              f"- Programming booklets: {totals['programmingBooklets']}", f"- Tasks detected: {totals['tasksDetected']}",
              f"- Multiple-choice booklets: {totals['multipleChoice']}", ""]
    for year in YEARS:
        year_rows = [r for r in rows if r["year"] == year]
        lines += [f"## {year} ({len(year_rows)} PDFs)", ""]
        lines += ["| PDF | Source page | Modality | Phase | Scan | Manifest | Rights |", "| --- | --- | --- | --- | --- | --- | --- |"]
        for r in year_rows[:400]:
            lines.append("| {pdfLabel} [link]({pdfUrl}) | {sourcePage} | {modality} | {phase} | {scanStatus} | {manifestStatus} | {rightsStatus} |".format(
                pdfLabel=(r["pdfLabel"] or slugify(r["pdfUrl"])).replace("|", "\\|"),
                pdfUrl=r["pdfUrl"], sourcePage=r["sourcePage"],
                modality=r["modality"] or "?", phase=r["phase"] or "?",
                scanStatus=r["scanStatus"], manifestStatus=r["manifestStatus"], rightsStatus=r["rightsStatus"]))
        lines.append("")
    lines += ["## Checklist schema", "",
              "year · phase · modality · level · official PDF URL · source page · scan status · manifest status · rights status",
              "", "## Rights", "",
              "OBI and responsible institutions hold copyrighted rights. No explicit rights page was found on scanned OBI pages. No authorship or ownership is claimed. OBI supports teaching-related projects. Artifacts are kept local in this version; nothing is published. No need to verify separately."]
    (ROOT / "docs" / "INVENTORY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(totals, indent=2))
    print("per year:", per_year)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
