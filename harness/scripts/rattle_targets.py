#!/usr/bin/env python3
"""Elige qué objetivos de Rattle verificar según los archivos cambiados (Fase C, L-008).

Lee rutas (una por línea) por stdin e imprime una lista JSON de objetivos Bazel, para usarla
como matriz en `.github/workflows/rattle-verify.yml`. Con `--todo` (o sin rutas legibles,
p. ej. el primer push de una rama) devuelve todos los objetivos.

Reglas (de más a menos costo):
  - `hidraulica/**`           -> //hidraulica:hidraulica y //servidor:servidor (el binario la enlaza)
  - `json_rt/**`              -> //json_rt:json_rt y //servidor:servidor (el binario la enlaza)
  - `servidor/**`, `pruebas/**` -> //servidor:servidor
  - `MODULE.bazel`, `.bazelrc`, `.bazelversion`, `rattle-verify.yml`, este script -> todos
  - cualquier otra ruta (docs, harness/, otros workflows) -> nada (basta G0)

Uso:
    git diff --name-only A B | python3 harness/scripts/rattle_targets.py
    python3 harness/scripts/rattle_targets.py --todo
    python3 harness/scripts/rattle_targets.py --probar   # autoprueba
"""
from __future__ import annotations

import json
import sys

HIDRAULICA = "//hidraulica:hidraulica"
JSON_RT = "//json_rt:json_rt"
SERVIDOR = "//servidor:servidor"
TODOS = [HIDRAULICA, JSON_RT, SERVIDOR]

GLOBALES = {
    "MODULE.bazel",
    ".bazelrc",
    ".bazelversion",
    ".github/workflows/rattle-verify.yml",
    "harness/scripts/rattle_targets.py",
}


def objetivos(rutas: list[str]) -> list[str]:
    elegidos: set[str] = set()
    for ruta in (r.strip() for r in rutas):
        if not ruta:
            continue
        if ruta in GLOBALES:
            return list(TODOS)
        if ruta.startswith("hidraulica/"):
            elegidos.update({HIDRAULICA, SERVIDOR})
        elif ruta.startswith("json_rt/"):
            elegidos.update({JSON_RT, SERVIDOR})
        elif ruta.startswith(("servidor/", "pruebas/")):
            elegidos.add(SERVIDOR)
    return [t for t in TODOS if t in elegidos]


def probar() -> int:
    casos = [
        ([], []),
        (["README.md", "harness/LESSONS.md", ".github/workflows/harness-guard.yml"], []),
        (["json_rt/src/lib.rt"], [JSON_RT, SERVIDOR]),
        (["json_rt/proofs/Invariants.antt", "PROGRESO.md"], [JSON_RT, SERVIDOR]),
        (["servidor/src/mcp.rs"], [SERVIDOR]),
        (["pruebas/sesion.jsonl"], [SERVIDOR]),
        (["hidraulica/proofs/Lib.antt"], [HIDRAULICA, SERVIDOR]),
        (["json_rt/src/lib.rt", "servidor/src/json.rs"], [JSON_RT, SERVIDOR]),
        (["README.md", "MODULE.bazel"], TODOS),
        ([".github/workflows/rattle-verify.yml"], TODOS),
        (["hidraulica-notas.md"], []),
    ]
    fallos = 0
    for entrada, esperado in casos:
        obtenido = objetivos(entrada)
        if obtenido != esperado:
            fallos += 1
            print(f"FALLA {entrada}: esperado {esperado}, obtenido {obtenido}")
    print(f"{len(casos) - fallos}/{len(casos)} casos OK")
    return 1 if fallos else 0


def main() -> int:
    if "--probar" in sys.argv[1:]:
        return probar()
    if "--todo" in sys.argv[1:]:
        print(json.dumps(TODOS))
        return 0
    print(json.dumps(objetivos(sys.stdin.read().splitlines())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
