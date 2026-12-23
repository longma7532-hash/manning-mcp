#!/usr/bin/env python3
"""Compuerta G0 del HARNESS v3.0 para manning-mcp (sin dependencias externas).

Valida:
1. Presencia y contenido no vacío (ni solo espacios) de los archivos clave del harness;
   los workflows deben declarar `jobs:` (L-010).
2. Ausencia de atajos prohibidos en código (.rt, .antt, .rs, BUILD.bazel):
   `proved = False`, `--unproved`, `unproved`, `axiom`, `postulate`
   (elimina comentarios de línea //, -- y # antes de inspeccionar).
3. Integridad de IDs `L-XXX` en `harness/LESSONS.md` (sin duplicados).
4. Validez JSONL de `pruebas/respuestas_esperadas.jsonl` y presencia de `pruebas/sesion.jsonl`
   (la última línea de sesion.jsonl es deliberadamente inválida para probar -32700).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

REQUIRED_FILES = [
    "AGENTS.md",
    "HARNESS.md",
    "PROGRESO.md",
    "harness/BACKLOG.md",
    "harness/LESSONS.md",
    "harness/METRICS.md",
    "harness/ITERACIONES.md",
    "harness/adr/0001-harness-en-github.md",
    ".github/pull_request_template.md",
    ".github/ISSUE_TEMPLATE/iteracion-sprint.yml",
    ".github/ISSUE_TEMPLATE/mejora-harness.yml",
    ".github/ISSUE_TEMPLATE/leccion-aprendida.yml",
    ".github/workflows/rattle-verify.yml",
    ".github/workflows/harness-guard.yml",
    "pruebas/sesion.jsonl",
    "pruebas/respuestas_esperadas.jsonl",
]

CODE_DIRS = ["hidraulica", "json_rt", "servidor"]
CODE_EXTS = {".rt", ".antt", ".rs"}
BUILD_NAME = "BUILD.bazel"

FORBIDDEN_PATTERNS = [
    (re.compile(r"\bproved\s*=\s*[Ff]alse\b"), "proved = False"),
    (re.compile(r"\bunproved\b"), "unproved"),
    (re.compile(r"\baxiom\b"), "axiom"),
    (re.compile(r"\bpostulate\b"), "postulate"),
]


def strip_line_comment(path: Path, line: str) -> str:
    if path.suffix in {".rt", ".rs"}:
        return line.split("//", 1)[0]
    if path.suffix == ".antt":
        return line.split("--", 1)[0]
    if path.name == BUILD_NAME:
        return line.split("#", 1)[0]
    return line


def check_required_files(errors: list[str]) -> None:
    for rel in REQUIRED_FILES:
        p = ROOT / rel
        if not p.is_file():
            errors.append(f"Falta archivo obligatorio del harness: {rel}")
        elif not p.read_text(encoding="utf-8").strip():
            # L-010: un workflow con solo un salto de línea pesa 1 byte y GitHub lo rechaza.
            errors.append(f"Archivo obligatorio vacío (o solo espacios): {rel}")
        elif rel.startswith(".github/workflows/") and not re.search(r"^jobs:", p.read_text(encoding="utf-8"), flags=re.M):
            errors.append(f"Workflow sin bloque 'jobs:': {rel}")


def check_forbidden_tokens(errors: list[str]) -> int:
    scanned = 0
    for dirname in CODE_DIRS:
        base = ROOT / dirname
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file():
                continue
            if p.suffix not in CODE_EXTS and p.name != BUILD_NAME:
                continue
            scanned += 1
            text = p.read_text(encoding="utf-8")
            for lineno, raw in enumerate(text.splitlines(), start=1):
                code = strip_line_comment(p, raw)
                for pattern, label in FORBIDDEN_PATTERNS:
                    if pattern.search(code):
                        rel = p.relative_to(ROOT)
                        errors.append(
                            f"Atajo prohibido '{label}' en {rel}:{lineno}: {raw.strip()}"
                        )
    return scanned


def check_lessons_ids(errors: list[str]) -> int:
    lessons = ROOT / "harness/LESSONS.md"
    if not lessons.is_file():
        return 0
    ids = re.findall(r"^###\s+(L-\d{3})\b", lessons.read_text(encoding="utf-8"), flags=re.M)
    if not ids:
        errors.append("harness/LESSONS.md no contiene lecciones con formato '### L-XXX'.")
    seen: set[str] = set()
    for lid in ids:
        if lid in seen:
            errors.append(f"ID de lección duplicado en harness/LESSONS.md: {lid}")
        seen.add(lid)
    return len(ids)


def check_jsonl(errors: list[str]) -> int:
    expected = ROOT / "pruebas/respuestas_esperadas.jsonl"
    if not expected.is_file():
        return 0
    count = 0
    for lineno, raw in enumerate(expected.read_text(encoding="utf-8").splitlines(), start=1):
        if not raw.strip():
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"JSON inválido en pruebas/respuestas_esperadas.jsonl:{lineno}: {exc}")
            continue
        if obj.get("jsonrpc") != "2.0":
            errors.append(
                f"Falta jsonrpc='2.0' en pruebas/respuestas_esperadas.jsonl:{lineno}"
            )
        count += 1
    if count == 0:
        errors.append("pruebas/respuestas_esperadas.jsonl no tiene casos de respuesta.")

    sesion = ROOT / "pruebas/sesion.jsonl"
    if sesion.is_file():
        lines = [ln for ln in sesion.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if len(lines) < count:
            errors.append(
                f"pruebas/sesion.jsonl ({len(lines)} líneas) tiene menos entradas que respuestas_esperadas.jsonl ({count})."
            )
    return count


def main() -> int:
    errors: list[str] = []
    check_required_files(errors)
    scanned = check_forbidden_tokens(errors)
    lesson_count = check_lessons_ids(errors)
    expected_count = check_jsonl(errors)

    if errors:
        print("FALLÓ HARNESS G0:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"OK HARNESS G0: {len(REQUIRED_FILES)} archivos base, "
        f"{scanned} archivos de código sin axiomas/unproved, "
        f"{lesson_count} lecciones únicas, {expected_count} respuestas MCP JSONL válidas."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
