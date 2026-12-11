#!/usr/bin/env python3
"""Canonical metadata for the `.xide` study package (ZIP comment JSON).

The package contains exactly one entry, `statement.pdf`. Its UTF-8 ZIP comment is the
JSON produced by `build_metadata()` and must validate against
`schema/xide-exercise.schema.json`.

This module is the single source of truth for key order, types, enums, defaults and
notices. Do not hand-build the metadata dictionary anywhere else.

Usage:
  python scripts/xide_metadata.py --example            # print the canonical example
  python scripts/xide_metadata.py --validate FILE      # validate a metadata JSON file
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FORMAT = "xide-exercise-archive"
FORMAT_VERSION = "1.0.0"
GENERATOR_NAME = "X-IDE Exercise Mirror"
GENERATOR_VERSION = "1.0.0"
XIDE_REPOSITORY = "https://github.com/BrunoRNS/X-IDE"
XIDE_REFERENCE = "develop"
STATEMENT_FILE = "statement.pdf"

LANGUAGES = ["python", "kotlin", "java", "cpp", "c", "csharp", "rust", "go", "groovy", "javascript"]
LANGUAGE_FACTORS = {
    "c": 1, "cpp": 1, "go": 1, "rust": 1,
    "java": 2, "javascript": 2, "python": 2, "csharp": 2,
    "groovy": 3, "kotlin": 4,
}
DEFAULT_BASE_TIMEOUT_MS = 15_000
MAX_TIMEOUT_MS = 60_000
BIGO_VALUES = ["n1", "logn", "n", "nlogn", "ne2", "ne3"]

OBI_CREATOR = "Brazilian Olympiad in Informatics (OBI)"
OBI_PDF_PREFIX = "https://olimpiada.ic.unicamp.br/"

STATEMENT_LICENSE = (
    "Proprietary. All copyrighted rights remain with the Brazilian Olympiad in Informatics (OBI) "
    "and the responsible institutions. No authorship or ownership is claimed. No explicit "
    "redistribution license was found; no copying authorization was granted by OBI."
)
EXAMPLES_LICENSE = (
    "Project-authored solution examples (exampleCodes) and subtasks are MIT. Examples copied "
    "or adapted from an OBI PDF are NOT MIT and remain subject to OBI's terms; leave the "
    "input/output examples empty until reviewed."
)
AI_INSTRUCTIONS = (
    "You are a supportive programming tutor. Help the learner understand the statement and "
    "develop their own solution through concise questions, hints, and explanations. Do not "
    "claim fictional subtasks are official tests. This is for practice only: do not assist "
    "during any contest or assessment whose rules prohibit AI use. MIT License."
)
# No `notices` block in metadata by design (kept out of the JSON).
TOP_LEVEL_KEYS = [
    "format", "formatVersion", "generator", "xide", "problem",
    "statement", "source", "licenses", "project",
]
PROBLEM_KEYS = ["title", "bigo", "recommentation", "exampleCodes", "examples", "limits", "pdf"]
HEX_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def default_limits(base_ms: int = DEFAULT_BASE_TIMEOUT_MS) -> list[dict]:
    """X-IDE's language multipliers applied to a fictional, generous base."""
    return [
        {"lang": lang, "timeMs": min(base_ms * LANGUAGE_FACTORS[lang], MAX_TIMEOUT_MS)}
        for lang in LANGUAGES
    ]


def normalize_limits(entries: list[dict] | None) -> list[dict]:
    """Validate and reorder limits to the canonical language order."""
    entries = default_limits() if entries is None else entries
    if not isinstance(entries, list) or len(entries) != len(LANGUAGES):
        raise ValueError(f"limits must list all {len(LANGUAGES)} languages exactly once")
    by_lang: dict[str, int] = {}
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"lang", "timeMs"}:
            raise ValueError("each limit must be an object with exactly lang and timeMs")
        lang = entry["lang"]
        if lang not in LANGUAGES or lang in by_lang:
            raise ValueError(f"invalid or duplicate language limit: {lang!r}")
        value = entry["timeMs"]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{lang}: timeMs must be an integer")
        if value < 1000 or value > MAX_TIMEOUT_MS or value % 100:
            raise ValueError(f"{lang}: timeMs must be a whole 100 ms increment from 1000 to {MAX_TIMEOUT_MS}")
        by_lang[lang] = value
    if set(by_lang) != set(LANGUAGES):
        raise ValueError(f"limits must cover: {', '.join(LANGUAGES)}")
    return [{"lang": lang, "timeMs": by_lang[lang]} for lang in LANGUAGES]


def normalize_example_codes(entries: list[dict] | None) -> list[dict]:
    """Require exactly one non-empty solution example per X-IDE language."""
    entries = [] if entries is None else entries
    if not isinstance(entries, list) or len(entries) != len(LANGUAGES):
        raise ValueError(f"exampleCodes must contain exactly {len(LANGUAGES)} entries, one per language")
    by_lang: dict[str, str] = {}
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"lang", "code"}:
            raise ValueError("each example code must be an object with exactly lang and code")
        lang = entry["lang"]
        if lang not in LANGUAGES or lang in by_lang:
            raise ValueError(f"invalid or duplicate example language: {lang!r}")
        if not isinstance(entry["code"], str) or not entry["code"].strip():
            raise ValueError(f"{lang}: solution code must be a non-empty string")
        by_lang[lang] = entry["code"]
    if set(by_lang) != set(LANGUAGES):
        raise ValueError(f"exampleCodes must cover: {', '.join(LANGUAGES)}")
    return [{"lang": lang, "code": by_lang[lang]} for lang in LANGUAGES]


def normalize_examples(entries: list[dict] | None) -> list[dict]:
    entries = [] if entries is None else entries
    if not isinstance(entries, list):
        raise ValueError("examples must be a list")
    result = []
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"input", "output"}:
            raise ValueError("each example must be an object with exactly input and output")
        if not isinstance(entry["input"], str) or not isinstance(entry["output"], str):
            raise ValueError("example input/output must be strings")
        result.append({"input": entry["input"], "output": entry["output"]})
    return result


def normalize_subtasks(entries: list[dict] | None) -> list[dict]:
    if entries is None:
        raise ValueError("subtasks are required: author exercise-specific subtasks")
    if not isinstance(entries, list) or len(entries) < 3:
        raise ValueError("subtasks must contain at least three exercise-specific entries (recommended: 5)")
    result = []
    total_points = 0
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"name", "points", "fictional", "cases"}:
            raise ValueError("each subtask needs exactly name, points, fictional, cases")
        if not isinstance(entry["name"], str) or not entry["name"].strip():
            raise ValueError("subtask name must be a non-empty string")
        points = entry["points"]
        if isinstance(points, bool) or not isinstance(points, int) or not 1 <= points <= 100:
            raise ValueError("subtask points must be an integer from 1 to 100")
        total_points += points
        if entry["fictional"] is not True:
            raise ValueError("project subtasks must be marked fictional: true")
        cases = entry["cases"]
        if not isinstance(cases, list) or len(cases) < 2:
            raise ValueError("each subtask needs at least two input/output test cases (recommended: 6)")
        normalized_cases = []
        for case in cases:
            if not isinstance(case, dict) or set(case) != {"input", "expectedOutput"}:
                raise ValueError("each case needs exactly input and expectedOutput")
            if not isinstance(case["input"], str) or not isinstance(case["expectedOutput"], str):
                raise ValueError("case input/expectedOutput must be strings")
            if not case["expectedOutput"]:
                raise ValueError("case expectedOutput must not be empty")
            normalized_cases.append({"input": case["input"], "expectedOutput": case["expectedOutput"]})
        result.append({"name": entry["name"].strip(), "points": points, "fictional": True,
                       "cases": normalized_cases})
    if total_points != 100:
        raise ValueError(f"subtask points must sum to 100, got {total_points}")
    return result


def build_metadata(
    *,
    title: str,
    bigo: str,
    recommentation: str,
    example_codes: list[dict],
    subtasks: list[dict],
    statement_sha256: str,
    statement_page_count: int,
    source_start_page: int,
    source_end_page: int,
    source_pdf_url: str,
    source_page_url: str,
    examples: list[dict] | None = None,
    limits: list[dict] | None = None,
    ai_instructions: str = AI_INSTRUCTIONS,
) -> dict:
    """Build the canonical metadata object with a fixed, documented key order.

    Required by design: problem name (title), Big-O, an English AI recommendation,
    one solution example per language, and exercise-specific subtasks.
    """
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title must be a non-empty string")
    if bigo not in BIGO_VALUES:
        raise ValueError(f"bigo must be one of: {', '.join(BIGO_VALUES)}")
    if not isinstance(recommentation, str) or not recommentation.strip():
        raise ValueError("recommentation must be a non-empty English string")
    if not isinstance(statement_sha256, str) or not HEX_SHA256.fullmatch(statement_sha256):
        raise ValueError("statement_sha256 must be 64 lowercase hexadecimal characters")
    if not isinstance(statement_page_count, int) or statement_page_count < 1:
        raise ValueError("statement_page_count must be a positive integer")
    if not (isinstance(source_start_page, int) and isinstance(source_end_page, int)
            and 1 <= source_start_page <= source_end_page):
        raise ValueError("source pages must be integers with 1 <= start <= end")
    if statement_page_count != source_end_page - source_start_page + 1:
        raise ValueError("statement_page_count must equal end - start + 1")
    for name, url in (("source_pdf_url", source_pdf_url), ("source_page_url", source_page_url)):
        if not isinstance(url, str) or not url.startswith(OBI_PDF_PREFIX):
            raise ValueError(f"{name} must be an HTTPS URL on {OBI_PDF_PREFIX}")
    if not isinstance(ai_instructions, str) or not ai_instructions.strip():
        raise ValueError("ai_instructions must be a non-empty string")

    return {
        "format": FORMAT,
        "formatVersion": FORMAT_VERSION,
        "generator": {"name": GENERATOR_NAME, "version": GENERATOR_VERSION},
        "xide": {"repository": XIDE_REPOSITORY, "reference": XIDE_REFERENCE},
        "problem": {
            "title": title.strip(),
            "bigo": bigo,
            "recommentation": recommentation.strip(),
            "exampleCodes": normalize_example_codes(example_codes),
            "examples": normalize_examples(examples),
            "limits": normalize_limits(limits),
            "pdf": STATEMENT_FILE,
        },
        "statement": {
            "sha256": statement_sha256,
            "pageCount": statement_page_count,
            "sourcePages": {"start": source_start_page, "end": source_end_page},
        },
        "source": {
            "creator": OBI_CREATOR,
            "pdfUrl": source_pdf_url,
            "pageUrl": source_page_url,
        },
        "licenses": {
            "statement": STATEMENT_LICENSE,
            "examples": EXAMPLES_LICENSE,
            "subtasks": "MIT",
            "aiInstructions": "MIT",
        },
        "project": {
            "aiInstructions": ai_instructions,
            "subtasks": normalize_subtasks(subtasks),
        },
    }


def canonical_json(metadata: dict) -> str:
    """Compact, deterministic UTF-8-ready JSON used as the ZIP comment."""
    return json.dumps(metadata, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def _require_keys(obj: object, keys: list[str], path: str, errors: list[str]) -> bool:
    if not isinstance(obj, dict):
        errors.append(f"{path}: must be an object")
        return False
    actual = set(obj)
    missing = [key for key in keys if key not in actual]
    extra = sorted(actual - set(keys))
    if missing:
        errors.append(f"{path}: missing keys {missing}")
    if extra:
        errors.append(f"{path}: unexpected keys {extra}")
    return not missing and not extra


def validate_metadata(metadata: object) -> list[str]:
    """Validate a metadata object without third-party dependencies."""
    errors: list[str] = []
    if not _require_keys(metadata, TOP_LEVEL_KEYS, "$", errors):
        return errors
    assert isinstance(metadata, dict)
    if metadata["format"] != FORMAT:
        errors.append(f"$.format: must be {FORMAT!r}")
    if metadata["formatVersion"] != FORMAT_VERSION:
        errors.append(f"$.formatVersion: must be {FORMAT_VERSION!r}")
    if _require_keys(metadata["generator"], ["name", "version"], "$.generator", errors):
        if metadata["generator"]["name"] != GENERATOR_NAME:
            errors.append(f"$.generator.name: must be {GENERATOR_NAME!r}")
    if _require_keys(metadata["xide"], ["repository", "reference"], "$.xide", errors):
        if metadata["xide"] != {"repository": XIDE_REPOSITORY, "reference": XIDE_REFERENCE}:
            errors.append("$.xide: must point at the X-IDE develop reference")

    problem = metadata["problem"]
    if _require_keys(problem, PROBLEM_KEYS, "$.problem", errors):
        if not isinstance(problem["title"], str) or not problem["title"].strip():
            errors.append("$.problem.title: must be a non-empty string")
        if problem["bigo"] not in BIGO_VALUES:
            errors.append(f"$.problem.bigo: unsupported value {problem['bigo']!r}")
        if problem["pdf"] != STATEMENT_FILE:
            errors.append(f"$.problem.pdf: must be {STATEMENT_FILE!r}")
        if not isinstance(problem["recommentation"], str) or not problem["recommentation"].strip():
            errors.append("$.problem.recommentation: must be a non-empty string")
        try:
            normalize_example_codes(problem["exampleCodes"])
        except ValueError as error:
            errors.append(f"$.problem.exampleCodes: {error}")
        try:
            normalize_examples(problem["examples"])
        except ValueError as error:
            errors.append(f"$.problem.examples: {error}")
        try:
            limited = normalize_limits(problem["limits"])
            if limited != problem["limits"]:
                errors.append("$.problem.limits: must be in canonical language order")
        except ValueError as error:
            errors.append(f"$.problem.limits: {error}")

    statement = metadata["statement"]
    if _require_keys(statement, ["sha256", "pageCount", "sourcePages"], "$.statement", errors):
        if not isinstance(statement["sha256"], str) or not HEX_SHA256.fullmatch(statement["sha256"]):
            errors.append("$.statement.sha256: must be 64 lowercase hexadecimal characters")
        pages = statement["sourcePages"]
        if _require_keys(pages, ["start", "end"], "$.statement.sourcePages", errors):
            start, end = pages["start"], pages["end"]
            if not (isinstance(start, int) and isinstance(end, int) and 1 <= start <= end):
                errors.append("$.statement.sourcePages: require integers 1 <= start <= end")
            elif statement["pageCount"] != end - start + 1:
                errors.append("$.statement.pageCount: must equal end - start + 1")

    source = metadata["source"]
    if _require_keys(source, ["creator", "pdfUrl", "pageUrl"], "$.source", errors):
        if source["creator"] != OBI_CREATOR:
            errors.append(f"$.source.creator: must be {OBI_CREATOR!r}")
        for key in ("pdfUrl", "pageUrl"):
            if not isinstance(source[key], str) or not source[key].startswith(OBI_PDF_PREFIX):
                errors.append(f"$.source.{key}: must start with {OBI_PDF_PREFIX}")

    licenses = metadata["licenses"]
    if _require_keys(licenses, ["statement", "examples", "subtasks", "aiInstructions"], "$.licenses", errors):
        if licenses["subtasks"] != "MIT":
            errors.append("$.licenses.subtasks: must be 'MIT'")
        if licenses["aiInstructions"] != "MIT":
            errors.append("$.licenses.aiInstructions: must be 'MIT'")

    project = metadata["project"]
    if _require_keys(project, ["aiInstructions", "subtasks"], "$.project", errors):
        try:
            normalize_subtasks(project["subtasks"])
        except ValueError as error:
            errors.append(f"$.project.subtasks: {error}")

    return errors


def example_metadata() -> dict:
    """A complete, valid example used in the docs and tests (Festa Junina, OBI 2025)."""
    return build_metadata(
        title="Festa Junina",
        bigo="n1",
        recommentation=(
            "O(1): the shortest route is twice the distance between the two extreme positions. "
            "Compare the three coordinates instead of simulating the trips."
        ),
        example_codes=[
            {"lang": "python", "code":
             "e, s, l = (int(input()) for _ in range(3))\n"
             "print(2 * (max(e, s, l) - min(e, s, l)))\n"},
            {"lang": "kotlin", "code":
             "val (e, s, l) = List(3) { readLine()!!.trim().toInt() }\n"
             "println(2 * (maxOf(e, s, l) - minOf(e, s, l)))\n"},
            {"lang": "java", "code":
             "import java.util.Scanner;\n\n"
             "public class Main {\n"
             "    public static void main(String[] args) {\n"
             "        Scanner in = new Scanner(System.in);\n"
             "        int e = in.nextInt(), s = in.nextInt(), l = in.nextInt();\n"
             "        System.out.println(2 * (Math.max(e, Math.max(s, l)) - Math.min(e, Math.min(s, l))));\n"
             "    }\n"
             "}\n"},
            {"lang": "cpp", "code":
             "#include <algorithm>\n#include <iostream>\n\n"
             "int main() {\n"
             "    int e, s, l;\n"
             "    std::cin >> e >> s >> l;\n"
             "    std::cout << 2 * (std::max({e, s, l}) - std::min({e, s, l})) << '\\n';\n"
             "    return 0;\n"
             "}\n"},
            {"lang": "c", "code":
             "#include <stdio.h>\n\n"
             "int main(void) {\n"
             "    int e, s, l;\n"
             "    if (scanf(\"%d %d %d\", &e, &s, &l) != 3) return 0;\n"
             "    int lo = e < s ? e : s;\n"
             "    if (l < lo) lo = l;\n"
             "    int hi = e > s ? e : s;\n"
             "    if (l > hi) hi = l;\n"
             "    printf(\"%d\\n\", 2 * (hi - lo));\n"
             "    return 0;\n"
             "}\n"},
            {"lang": "csharp", "code":
             "using System;\n\n"
             "class Program {\n"
             "    static void Main() {\n"
             "        int e = int.Parse(Console.ReadLine());\n"
             "        int s = int.Parse(Console.ReadLine());\n"
             "        int l = int.Parse(Console.ReadLine());\n"
             "        Console.WriteLine(2 * (Math.Max(e, Math.Max(s, l)) - Math.Min(e, Math.Min(s, l))));\n"
             "    }\n"
             "}\n"},
            {"lang": "rust", "code":
             "use std::io::{self, Read};\n\n"
             "fn main() {\n"
             "    let mut input = String::new();\n"
             "    io::stdin().read_to_string(&mut input).unwrap();\n"
             "    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();\n"
             "    let lo = *v.iter().min().unwrap();\n"
             "    let hi = *v.iter().max().unwrap();\n"
             "    println!(\"{}\", 2 * (hi - lo));\n"
             "}\n"},
            {"lang": "go", "code":
             "package main\n\nimport \"fmt\"\n\n"
             "func main() {\n"
             "    var e, s, l int\n"
             "    fmt.Scan(&e, &s, &l)\n"
             "    lo, hi := e, e\n"
             "    for _, v := range []int{s, l} {\n"
             "        if v < lo { lo = v }\n"
             "        if v > hi { hi = v }\n"
             "    }\n"
             "    fmt.Println(2 * (hi - lo))\n"
             "}\n"},
            {"lang": "groovy", "code":
             "def (e, s, l) = System.in.withReader { it.readLines().take(3)*.trim()*.toInteger() }\n"
             "println 2 * ([e, s, l].max() - [e, s, l].min())\n"},
            {"lang": "javascript", "code":
             "const fs = require(\"fs\");\n"
             "const [e, s, l] = fs.readFileSync(0, \"utf8\").trim().split(/\\s+/).map(Number);\n"
             "console.log(2 * (Math.max(e, s, l) - Math.min(e, s, l)));\n"},
        ],
        subtasks=[
                    {
                                "name": "School at one end of the street",
                                "points": 20,
                                "fictional": True,
                                "cases": [
                                            {
                                                        "input": "10\n5\n13\n",
                                                        "expectedOutput": "16\n"
                                            },
                                            {
                                                        "input": "4\n25\n17\n",
                                                        "expectedOutput": "42\n"
                                            },
                                            {
                                                        "input": "1\n2\n3\n",
                                                        "expectedOutput": "4\n"
                                            },
                                            {
                                                        "input": "3\n2\n1\n",
                                                        "expectedOutput": "4\n"
                                            },
                                            {
                                                        "input": "10\n0\n5\n",
                                                        "expectedOutput": "20\n"
                                            },
                                            {
                                                        "input": "50\n20\n80\n",
                                                        "expectedOutput": "120\n"
                                            }
                                ]
                    },
                    {
                                "name": "School between the market and the shop",
                                "points": 20,
                                "fictional": True,
                                "cases": [
                                            {
                                                        "input": "5\n1\n9\n",
                                                        "expectedOutput": "16\n"
                                            },
                                            {
                                                        "input": "8\n3\n10\n",
                                                        "expectedOutput": "14\n"
                                            },
                                            {
                                                        "input": "5\n10\n1\n",
                                                        "expectedOutput": "18\n"
                                            },
                                            {
                                                        "input": "9\n1\n5\n",
                                                        "expectedOutput": "16\n"
                                            },
                                            {
                                                        "input": "500\n100\n900\n",
                                                        "expectedOutput": "1600\n"
                                            },
                                            {
                                                        "input": "15\n5\n10\n",
                                                        "expectedOutput": "20\n"
                                            }
                                ]
                    },
                    {
                                "name": "Minimum and maximum coordinates",
                                "points": 20,
                                "fictional": True,
                                "cases": [
                                            {
                                                        "input": "0\n1000\n500\n",
                                                        "expectedOutput": "2000\n"
                                            },
                                            {
                                                        "input": "1000\n0\n1\n",
                                                        "expectedOutput": "2000\n"
                                            },
                                            {
                                                        "input": "0\n1\n1000\n",
                                                        "expectedOutput": "2000\n"
                                            },
                                            {
                                                        "input": "1000\n999\n0\n",
                                                        "expectedOutput": "2000\n"
                                            },
                                            {
                                                        "input": "0\n500\n1000\n",
                                                        "expectedOutput": "2000\n"
                                            },
                                            {
                                                        "input": "250\n0\n1000\n",
                                                        "expectedOutput": "2000\n"
                                            }
                                ]
                    },
                    {
                                "name": "Adjacent positions",
                                "points": 20,
                                "fictional": True,
                                "cases": [
                                            {
                                                        "input": "2\n1\n3\n",
                                                        "expectedOutput": "4\n"
                                            },
                                            {
                                                        "input": "7\n9\n8\n",
                                                        "expectedOutput": "4\n"
                                            },
                                            {
                                                        "input": "1\n3\n2\n",
                                                        "expectedOutput": "4\n"
                                            },
                                            {
                                                        "input": "9\n7\n8\n",
                                                        "expectedOutput": "4\n"
                                            },
                                            {
                                                        "input": "100\n101\n99\n",
                                                        "expectedOutput": "4\n"
                                            },
                                            {
                                                        "input": "0\n2\n1\n",
                                                        "expectedOutput": "4\n"
                                            }
                                ]
                    },
                    {
                                "name": "General case",
                                "points": 20,
                                "fictional": True,
                                "cases": [
                                            {
                                                        "input": "0\n1000\n999\n",
                                                        "expectedOutput": "2000\n"
                                            },
                                            {
                                                        "input": "100\n200\n150\n",
                                                        "expectedOutput": "200\n"
                                            },
                                            {
                                                        "input": "10\n30\n20\n",
                                                        "expectedOutput": "40\n"
                                            },
                                            {
                                                        "input": "300\n100\n200\n",
                                                        "expectedOutput": "400\n"
                                            },
                                            {
                                                        "input": "7\n42\n13\n",
                                                        "expectedOutput": "70\n"
                                            },
                                            {
                                                        "input": "999\n1\n500\n",
                                                        "expectedOutput": "1996\n"
                                            }
                                ]
                    }
        ],
        statement_sha256="0" * 64,
        statement_page_count=2,
        source_start_page=3,
        source_end_page=4,
        source_pdf_url="https://olimpiada.ic.unicamp.br/static/extras/obi2025/provas/ProvaOBI2025_f1p2.pdf",
        source_page_url="https://olimpiada.ic.unicamp.br/passadas/OBI2025/",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--example", action="store_true", help="print the canonical example metadata")
    group.add_argument("--validate", type=Path, help="validate a JSON file containing metadata")
    args = parser.parse_args()

    if args.example:
        metadata = example_metadata()
        errors = validate_metadata(metadata)
        if errors:
            for error in errors:
                print(error, file=sys.stderr)
            return 1
        print(json.dumps(metadata, ensure_ascii=False, indent=2))
        return 0

    try:
        metadata = json.loads(args.validate.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    errors = validate_metadata(metadata)
    if errors:
        print(f"{args.validate}: {len(errors)} problem(s)", file=sys.stderr)
        for error in errors:
            print(f" - {error}", file=sys.stderr)
        return 1
    print(f"{args.validate}: valid {FORMAT} {FORMAT_VERSION}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
