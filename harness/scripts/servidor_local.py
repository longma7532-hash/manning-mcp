#!/usr/bin/env python3
"""Compuerta G3-local del HARNESS: el servidor MCP en Rust estándar, sin Rattle.

Traduce el código a Rust estándar en un directorio temporal:
  - `hidraulica/src/lib.rt` y `json_rt/src/lib.rt`: quita `#![targets]`, `#![total]`, cláusulas
    `requires`/`ensures` y `prove! { ... };` (el cuerpo de las funciones queda idéntico).
  - `servidor/src/main.rt`: quita `#![dialect(Rust)]`, `#[unconfined]` y `#[partial]`.
  - `servidor/src/mcp.rs` y `json.rs`: se copian tal cual.
Compila con `rustc` (con `overflow-checks` activados, para que un desborde que Rattle habría
rechazado aquí sea un pánico visible), corre `pruebas/sesion.jsonl` y compara byte a byte con
`pruebas/respuestas_esperadas.jsonl`.

NO es una prueba formal: solo acelera la iteración en `servidor/` y `pruebas/`. La verdad final
sigue siendo `rattle-verify.yml` (G2/G3) en CI.

Uso:
    python3 harness/scripts/servidor_local.py            # diff contra respuestas_esperadas
    python3 harness/scripts/servidor_local.py --mostrar  # además imprime las respuestas obtenidas
"""
from __future__ import annotations

import difflib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

CRATES = ("hidraulica", "json_rt")  # crates de Rattle puro que enlaza el servidor

ATRIBUTOS_RATTLE = re.compile(r"^\s*#!?\[(targets|total|dialect|unconfined|partial)\b.*\]\s*$")
CONTRATO = re.compile(r"^[ \t]*(prove!|requires\b|ensures\b)[^{\n]*\{", re.MULTILINE)
RESTO = re.compile(r"\bprove!|\b(requires|ensures)\b")


def quitar_contratos(texto: str, origen: str) -> str:
    """Quita `requires`/`ensures` y `prove! { ... };`, de una o varias líneas, contando llaves.

    Conserva los saltos de línea para que los errores de rustc apunten a la línea del `.rt`.
    """
    salida: list[str] = []
    pos = 0
    while m := CONTRATO.search(texto, pos):
        n = texto.count("\n", 0, m.start(1)) + 1
        fin, abiertas = m.end(), 1
        while abiertas:
            if fin == len(texto):
                raise SystemExit(f"{origen}:{n}: contrato de Rattle con llaves sin cerrar")
            abiertas += {"{": 1, "}": -1}.get(texto[fin], 0)
            fin += 1
        fin_linea = texto.find("\n", fin)
        fin_linea = len(texto) if fin_linea == -1 else fin_linea
        cola = texto[fin:fin_linea].strip()
        if cola != (";" if m.group(1) == "prove!" else ""):
            raise SystemExit(f"{origen}:{n}: construcción de Rattle no reconocida: sigue {cola!r}")
        salida += [texto[pos:m.start()], "\n" * texto.count("\n", m.start(), fin_linea)]
        pos = fin_linea
    return "".join(salida) + texto[pos:]


def a_rust(texto: str, origen: str) -> str:
    salida: list[str] = []
    for n, linea in enumerate(quitar_contratos(texto, origen).splitlines(), start=1):
        if ATRIBUTOS_RATTLE.match(linea):
            linea = ""
        if RESTO.search(linea.split("//", 1)[0]):
            raise SystemExit(f"{origen}:{n}: construcción de Rattle no reconocida: {linea.strip()}")
        salida.append(linea)
    return "\n".join(salida) + "\n"


def correr(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print(f"FALLÓ: {' '.join(cmd)}\n{r.stdout}{r.stderr}", file=sys.stderr)
        raise SystemExit(1)
    return r


def main() -> int:
    if shutil.which("rustc") is None:
        print("FALLÓ G3-local: no hay rustc en el PATH (instala Rust estable).", file=sys.stderr)
        return 1
    mostrar = "--mostrar" in sys.argv[1:]
    with tempfile.TemporaryDirectory(prefix="manning-local-") as tmp:
        t = Path(tmp)
        for crate in CRATES:
            ruta = f"{crate}/src/lib.rt"
            (t / f"{crate}.rs").write_text(a_rust((ROOT / ruta).read_text(encoding="utf-8"), ruta))
        (t / "main.rs").write_text(
            a_rust((ROOT / "servidor/src/main.rt").read_text(encoding="utf-8"), "servidor/src/main.rt")
        )
        for nombre in ("mcp.rs", "json.rs"):
            shutil.copy(ROOT / "servidor/src" / nombre, t / nombre)

        comunes = ["--edition", "2021", "-O", "-C", "overflow-checks=on"]
        externos: list[str] = []
        for crate in CRATES:
            correr(["rustc", *comunes, "--crate-type", "lib", "--crate-name", crate,
                    f"{crate}.rs", "-o", f"lib{crate}.rlib"], cwd=t)
            externos += ["--extern", f"{crate}=lib{crate}.rlib"]
        correr(["rustc", *comunes, "--crate-name", "servidor", "main.rs", *externos,
                "-o", "servidor"], cwd=t)

        entrada = (ROOT / "pruebas/sesion.jsonl").read_text(encoding="utf-8")
        r = subprocess.run([str(t / "servidor")], input=entrada, capture_output=True, text=True,
                           timeout=60)
        if r.returncode != 0:
            print(f"FALLÓ G3-local: el servidor terminó con código {r.returncode}\n{r.stderr}",
                  file=sys.stderr)
            return 1
        obtenidas = r.stdout
        esperadas = (ROOT / "pruebas/respuestas_esperadas.jsonl").read_text(encoding="utf-8")
        if mostrar:
            print(obtenidas, end="")
        if obtenidas != esperadas:
            sys.stdout.writelines(difflib.unified_diff(
                esperadas.splitlines(keepends=True), obtenidas.splitlines(keepends=True),
                "pruebas/respuestas_esperadas.jsonl", "servidor (Rust estándar)"))
            print("FALLÓ G3-local: las respuestas no coinciden.", file=sys.stderr)
            return 1
        n = len([ln for ln in esperadas.splitlines() if ln.strip()])
        print(f"OK G3-local: las {n} respuestas coinciden (Rust estándar, sin pruebas formales).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
