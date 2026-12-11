#!/usr/bin/env python3
"""Repeatable detector self-check against known official OBI booklet PDFs.

Runs the layout dispatch in ``scrape_obi.py`` and compares the detected titles and
1-based inclusive page ranges with expectations that were verified by reading the
extracted text of each start/end page. The fixture is embedded JSON so this file
stays self-contained; every URL is on the official OBI HTTPS host.

Network failures are reported as SKIP and do not fail the run. A reachable PDF
that detects differently is a FAIL and makes the command exit non-zero.

Usage:
    .venv/bin/python scripts/check_detectors.py
    .venv/bin/python scripts/check_detectors.py --quiet
"""
from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path

import requests
from pypdf import PdfReader
from pypdf.errors import PdfReadError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import scrape_obi  # noqa: E402

# Regression fixture. ``tasks`` is the exact expected detector output (title and
# physical PDF pages). Pre-2011 PDFs can extract accents as separate glyphs; such
# cases are regression expectations, not editorial spellings of task titles.
# ``questions`` is the number of "Questão N" headings for the recognized
# multiple-choice (Iniciação) layout, which is not convertible to page ranges.
CASES = json.loads(
    r"""
[
  {
    "name": "2025 Programming Level 2 Phase 1 (baseline)",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2025/provas/ProvaOBI2025_f1p2.pdf",
    "layout": "programming-nome-arquivo",
    "tasks": [
      {"title": "Festa Junina", "startPage": 3, "endPage": 4},
      {"title": "Dieta", "startPage": 5, "endPage": 6},
      {"title": "Cafeteria", "startPage": 7, "endPage": 9},
      {"title": "Gráfico de Barras", "startPage": 10, "endPage": 11}
    ]
  },
  {
    "name": "2025 Programming Level 1 Phase 1",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2025/provas/ProvaOBI2025_f1p1.pdf",
    "layout": "programming-nome-arquivo",
    "tasks": [
      {"title": "Pizzaria", "startPage": 3, "endPage": 4},
      {"title": "Café com Leite", "startPage": 5, "endPage": 6},
      {"title": "Fila", "startPage": 7, "endPage": 8}
    ]
  },
  {
    "name": "2025 Programming Level 2 Phase 2",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2025/provas/ProvaOBI2025_f2p2.pdf",
    "layout": "programming-nome-arquivo",
    "tasks": [
      {"title": "Placar do Jogo", "startPage": 3, "endPage": 5},
      {"title": "Mania de Ímpar", "startPage": 6, "endPage": 7},
      {"title": "Um Desafio Muito Distinto", "startPage": 8, "endPage": 10},
      {"title": "Feira de Artesanato", "startPage": 11, "endPage": 13}
    ]
  },
  {
    "name": "2024 Programming Level 2 Phase 1",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2024/provas/ProvaOBI2024_f1p2.pdf",
    "layout": "programming-nome-arquivo",
    "tasks": [
      {"title": "Ogro", "startPage": 3, "endPage": 4},
      {"title": "Relógio", "startPage": 5, "endPage": 6},
      {"title": "Concurso", "startPage": 7, "endPage": 8},
      {"title": "Jogo da Vida", "startPage": 9, "endPage": 11}
    ]
  },
  {
    "name": "2023 Programming Level 2 Phase 1",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2023/provas/ProvaOBI2023_f1p2.pdf",
    "layout": "programming-nome-arquivo",
    "tasks": [
      {"title": "Contas a pagar", "startPage": 3, "endPage": 4},
      {"title": "Leilão", "startPage": 5, "endPage": 6},
      {"title": "Estoque", "startPage": 7, "endPage": 8},
      {"title": "Toupeira", "startPage": 9, "endPage": 11}
    ]
  },
  {
    "name": "2021 Programming Level 2 Phase 1",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2021/provas/ProvaOBI2021_f1p2.pdf",
    "layout": "programming-nome-arquivo",
    "tasks": [
      {"title": "Idade de Camila", "startPage": 3, "endPage": 3},
      {"title": "Zero para cancelar", "startPage": 4, "endPage": 5},
      {"title": "Tempo de resposta", "startPage": 6, "endPage": 7},
      {"title": "Cifra da Nlogônia", "startPage": 8, "endPage": 9}
    ]
  },
  {
    "name": "2014 Programming Level 2 Phase 1 (Nome do arquivo fonte)",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2014/provas/ProvaOBI2014_f1p2.pdf",
    "layout": "programming-nome-arquivo",
    "tasks": [
      {"title": "Copa do Mundo", "startPage": 3, "endPage": 4},
      {"title": "Língua do P", "startPage": 5, "endPage": 5},
      {"title": "PacMan", "startPage": 6, "endPage": 7},
      {"title": "Fechadura", "startPage": 8, "endPage": 8},
      {"title": "Matriz Escada", "startPage": 9, "endPage": 10}
    ]
  },
  {
    "name": "2023 Programming Level 2 Phase 3 (author credit above heading)",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2023/provas/ProvaOBI2023_f3p2.pdf",
    "layout": "programming-nome-arquivo",
    "tasks": [
      {"title": "Pirâmide", "startPage": 3, "endPage": 4},
      {"title": "Transportes", "startPage": 5, "endPage": 8},
      {"title": "Oficina Mecânica", "startPage": 9, "endPage": 11},
      {"title": "Trio de Bonecas", "startPage": 12, "endPage": 13},
      {"title": "Fast-Food", "startPage": 14, "endPage": 15}
    ]
  },
  {
    "name": "2025 Competição Feminina Programming Level 2",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2025/provas/ProvaOBI2025_cfp2.pdf",
    "layout": "programming-nome-arquivo",
    "tasks": [
      {"title": "Copa do Mundo", "startPage": 3, "endPage": 4},
      {"title": "Doces da Estela", "startPage": 5, "endPage": 6},
      {"title": "Fotografando Prédios", "startPage": 7, "endPage": 8},
      {"title": "Jogo do Castelo de Blocos", "startPage": 9, "endPage": 10},
      {"title": "Fila na Cantina", "startPage": 11, "endPage": 12}
    ]
  },
  {
    "name": "2025 Iniciação Level 2 Phase 1 (multiple choice, unsupported)",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2025/provas/ProvaOBI2025_f1i2.pdf",
    "layout": "multiple-choice-questao",
    "questions": 15
  },
  {
    "name": "2020 Iniciação Level 2 Phase 1 (multiple choice, unsupported)",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2020/provas/ProvaOBI2020_f1i2.pdf",
    "layout": "multiple-choice-questao",
    "questions": 15
  },
  {
    "name": "2017 Iniciação Level 2 Phase 1 (degraded accents, unsupported)",
    "url": "https://olimpiada.ic.unicamp.br/static/extras/obi2017/provas/ProvaOBI2017_f1i2.pdf",
    "layout": "multiple-choice-questao",
    "questions": 15
  }
]
"""
)


def normalize_title(value: str) -> str:
    return " ".join(value.split()).casefold()


def normalized(tasks: list[dict]) -> list[tuple[str, int, int]]:
    return [
        (normalize_title(task["title"]), int(task["startPage"]), int(task["endPage"]))
        for task in tasks
    ]


def run_case(case: dict) -> tuple[str, str]:
    """Return (status, detail). status is PASS, FAIL, or SKIP."""
    try:
        content = scrape_obi.get(case["url"]).content
        reader = PdfReader(io.BytesIO(content))
    except (requests.RequestException, ValueError, OSError, PdfReadError) as error:
        return "SKIP", f"network/URL unavailable: {error}"

    classified = scrape_obi.classify_pdf(reader)
    if classified["layout"] != case["layout"]:
        return "FAIL", f"layout {classified['layout']!r} != expected {case['layout']!r}"

    if case["layout"] == "multiple-choice-questao":
        actual_questions = sum(entry["count"] for entry in classified["questionPages"])
        if actual_questions != case["questions"]:
            return "FAIL", f"question count {actual_questions} != expected {case['questions']}"
        try:
            scrape_obi.find_tasks(reader)
        except scrape_obi.UnsupportedLayoutError:
            return "PASS", f"multiple-choice recognized, {actual_questions} questions, no page ranges emitted"
        except ValueError as error:
            return "FAIL", f"expected UnsupportedLayoutError, got ValueError: {error}"
        return "FAIL", "multiple-choice layout returned page ranges; importer safety check is missing"

    actual = normalized(classified["tasks"])
    expected = normalized(case["tasks"])
    if actual != expected:
        return "FAIL", f"detected {json.dumps(classified['tasks'], ensure_ascii=False)}"
    return "PASS", f"{len(actual)} tasks, layout {classified['layout']}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quiet", action="store_true", help="only print failures and the summary")
    args = parser.parse_args()

    passed = failed = skipped = 0
    for case in CASES:
        status, detail = run_case(case)
        if status == "PASS":
            passed += 1
        elif status == "FAIL":
            failed += 1
        else:
            skipped += 1
        if not args.quiet or status != "PASS":
            print(f"{status:4s} {case['name']}: {detail}")
    print(f"\n{passed} passed, {failed} failed, {skipped} skipped (of {len(CASES)} cases)")
    if skipped:
        print("Skipped cases were unreachable; they were not verified in this run.")
    if passed == 0 and skipped:
        print("No case could be downloaded; treating this as a network skip, not a detector failure.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
