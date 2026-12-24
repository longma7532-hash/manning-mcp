#!/usr/bin/env python3
"""Modelo de `EsNumeroJson` (json_rt/specs/Lib.antt) contra `numero_valido` y la RFC 8259.

Traduce a Python, punto por punto, la definición con cortes de `EsNumeroJson`, la
implementación de `numero_valido` (json_rt/src/lib.rt) y la expresión regular de la RFC,
y comprueba que las tres coinciden en todas las cadenas de hasta LARGO bytes sobre un
alfabeto que incluye cada byte que la gramática distingue y uno ajeno ('x').

Sirve para no gastar runs de Rattle probando una especificación equivocada.

Uso:
    python3 pruebas/modelo_numero_json.py         # hasta 6 bytes (~600 000 cadenas, segundos)
    python3 pruebas/modelo_numero_json.py 7       # hasta 7 bytes (~5,4 millones)
"""
import itertools
import re
import sys

ALFABETO = b"-+.eE019x"


def cifra(x):
    return x is not None and 48 <= x <= 57


def byte(xs, k):
    return xs[k] if 0 <= k < len(xs) else None


# --- EsNumeroJson, igual que en json_rt/specs/Lib.antt ---

def digitos(xs, i, j):
    return i <= j <= len(xs) and all(cifra(byte(xs, k)) for k in range(i, j))


def signo(xs, a):
    return a == 0 or (a == 1 and byte(xs, 0) == 45)


def parte_entera(xs, a, b):
    return (b == a + 1 and byte(xs, a) == 48) or (a < b and byte(xs, a) != 48 and digitos(xs, a, b))


def parte_frac(xs, b, c):
    return c == b or (byte(xs, b) == 46 and b + 1 < c and digitos(xs, b + 1, c))


def parte_exp(xs, c, d):
    if d == c:
        return True
    if byte(xs, c) not in (101, 69):
        return False
    for e in range(c + 1, d + 1):
        if (e == c + 1 or (e == c + 2 and byte(xs, c + 1) in (43, 45))) and e < d and digitos(xs, e, d):
            return True
    return False


def es_numero_json(xs):
    n = len(xs)
    return any(
        signo(xs, a) and parte_entera(xs, a, b) and parte_frac(xs, b, c) and parte_exp(xs, c, n)
        for a in range(n + 1)
        for b in range(a, n + 1)
        for c in range(b, n + 1)
    )


# --- numero_valido, igual que en json_rt/src/lib.rt ---

def numero_valido(b):
    i, n = 0, len(b)
    if i < n and b[i] == 45:
        i += 1
    if not (i < n and cifra(b[i])):
        return False
    if b[i] == 48:
        i += 1
    else:
        while i < n and cifra(b[i]):
            i += 1
    if i < n and b[i] == 46:
        i += 1
        if not (i < n and cifra(b[i])):
            return False
        while i < n and cifra(b[i]):
            i += 1
    if i < n and b[i] in (101, 69):
        i += 1
        if i < n and b[i] in (43, 45):
            i += 1
        if not (i < n and cifra(b[i])):
            return False
        while i < n and cifra(b[i]):
            i += 1
    return i == n


RFC = re.compile(r"-?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?\Z")


def main():
    largo = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    total = diferencias = 0
    for n in range(largo + 1):
        for t in itertools.product(ALFABETO, repeat=n):
            xs = list(t)
            a, b, c = es_numero_json(xs), numero_valido(xs), bool(RFC.match(bytes(t).decode()))
            total += 1
            if not (a == b == c):
                diferencias += 1
                if diferencias <= 5:
                    print(f"DIFERENCIA {bytes(t)!r}: spec={a} codigo={b} rfc={c}")
    print(f"{total} cadenas de hasta {largo} bytes, {diferencias} diferencias")
    return 1 if diferencias else 0


if __name__ == "__main__":
    sys.exit(main())
