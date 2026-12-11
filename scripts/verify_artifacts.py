#!/usr/bin/env python3
"""Verify generated .xide packages, checksums, and catalogue consistency.

Read-only: never modifies generated files. Exits 1 on any failed check.
Usage:
  python scripts/verify_artifacts.py                 # verify whatever exists
  python scripts/verify_artifacts.py --expect-empty  # fail if catalogue is populated
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
sys.path.insert(0, str(ROOT / "scripts"))
import xide_metadata  # noqa: E402  (same-repo helper module)

failures: list[str] = []
checks = 0


def check(condition: bool, message: str) -> None:
    global checks
    checks += 1
    if not condition:
        failures.append(message)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_package(package: Path) -> None:
    rel = package.relative_to(ROOT)
    try:
        with zipfile.ZipFile(package) as archive:
            names = archive.namelist()
            check(names == ["statement.pdf"], f"{rel}: ZIP entries must be exactly ['statement.pdf'], got {names}")
            comment = archive.comment
            check(bool(comment), f"{rel}: ZIP comment is empty")
            if not comment:
                return
            try:
                metadata = json.loads(comment.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as error:
                failures.append(f"{rel}: ZIP comment is not UTF-8 JSON: {error}")
                return
    except (zipfile.BadZipFile, OSError) as error:
        failures.append(f"{rel}: not a readable ZIP: {error}")
        return

    for error in xide_metadata.validate_metadata(metadata):
        failures.append(f"{rel}: {error}")
    if not isinstance(metadata, dict):
        return

    check(metadata.get("format") == xide_metadata.FORMAT,
          f"{rel}: unexpected format {metadata.get('format')!r}")
    licenses = metadata.get("licenses") or {}
    check("Proprietary" in str(licenses.get("statement", "")),
          f"{rel}: statement license must not claim openness")
    check(str(licenses.get("subtasks", "")) == "MIT",
          f"{rel}: project subtasks must stay MIT")

    statement = package.parent / "statement.pdf"
    check(statement.is_file(), f"{rel}: statement.pdf next to the package is missing")
    if statement.is_file():
        statement_meta = metadata.get("statement") or {}
        check(sha256(statement) == statement_meta.get("sha256"),
              f"{rel}: metadata.statement.sha256 does not match statement.pdf")
        try:
            from pypdf import PdfReader  # optional, available in the project venv
            page_count = len(PdfReader(str(statement)).pages)
            check(page_count == statement_meta.get("pageCount"),
                  f"{rel}: metadata.statement.pageCount={statement_meta.get('pageCount')} but the PDF has {page_count} page(s)")
        except ImportError:
            pass

    checksum_file = package.with_suffix(".xide.sha256")
    check(checksum_file.is_file(), f"{rel}: .xide.sha256 is missing")
    if checksum_file.is_file():
        line = checksum_file.read_text(encoding="ascii").strip()
        parts = line.split()
        check(len(parts) == 2 and parts[1] == package.name,
              f"{rel}: checksum line must be '<hash>  {package.name}', got {line!r}")
        if parts:
            check(parts[0] == sha256(package), f"{rel}: checksum file does not match the archive")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expect-empty", action="store_true", help="require an empty catalogue and no packages")
    args = parser.parse_args()

    packages = sorted(PUBLIC.glob("exercises/*/*/*.xide")) if PUBLIC.is_dir() else []
    catalog_path = ROOT / "data" / "catalog.json"
    catalog_js_path = ROOT / "assets" / "js" / "catalog.js"
    catalog: list[dict] = []
    if catalog_path.is_file():
        try:
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            failures.append(f"data/catalog.json is not valid JSON: {error}")
    else:
        failures.append("data/catalog.json is missing")
    check(isinstance(catalog, list), "data/catalog.json must contain a JSON array")

    js_text = catalog_js_path.read_text(encoding="utf-8") if catalog_js_path.is_file() else ""
    check("window.XIDE_CATALOG" in js_text, "assets/js/catalog.js does not define window.XIDE_CATALOG")
    try:
        js_json = json.loads(js_text.split("=", 1)[1].rstrip().rstrip(";")) if "=" in js_text else None
        check(js_json == catalog, "assets/js/catalog.js does not match data/catalog.json")
    except json.JSONDecodeError:
        failures.append("assets/js/catalog.js does not embed valid JSON")

    if args.expect_empty:
        check(catalog == [], f"--expect-empty: catalogue has {len(catalog)} item(s)")
        check(not packages, f"--expect-empty: found {len(packages)} package(s) under public/exercises")

    ids = [item.get("id") for item in catalog if isinstance(item, dict)]
    check(len(ids) == len(set(ids)), f"catalogue has duplicate ids: {ids}")
    for item in catalog:
        if not isinstance(item, dict):
            failures.append(f"catalogue entry is not an object: {item!r}")
            continue
        item_id = item.get("id", "?")
        for key in ("title", "year", "modality", "phase", "sourcePage", "pdf", "package", "sha256"):
            check(key in item, f"catalogue {item_id}: missing '{key}'")
        for key in ("pdf", "package", "sha256"):
            value = item.get(key)
            if isinstance(value, str):
                check((ROOT / "public" / value).is_file(), f"catalogue {item_id}: public/{value} is missing")
                check(not value.startswith("/"), f"catalogue {item_id}: {key} must be a relative path")

    for package in packages:
        verify_package(package)

    if failures:
        print(f"FAILED: {len(failures)} problem(s) in {checks} checks", file=sys.stderr)
        for failure in failures:
            print(f" - {failure}", file=sys.stderr)
        return 1
    print(f"OK: {checks} checks passed; {len(catalog)} catalogue item(s), {len(packages)} package(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
