#!/usr/bin/env python3
"""Modelo de `decimal` (Fase B, B4b): especificación contra el código.

Traduce a Python:
  - el contrato de `decimal` en json_rt/src/lib.rt, con `EsDecimal`, `Numerador` y
    `SinCerosIzquierda` de json_rt/specs/Lib.antt;
  - `decimal` de json_rt/src/lib.rt (bucle a bucle);
  - `decimal` viejo de servidor/src/json.rs (que entra en pánico con decimales >= 20).

Comprueba, para cada valor y decimales probados, que la salida cumple el contrato y que
coincide con la vieja cuando la vieja no entra en pánico.

Uso:
    python3 pruebas/modelo_decimal.py
"""
import random
import sys

U64 = 2**64 - 1


def cifra(x):
    return x is not None and 48 <= x <= 57


def byte(xs, k):
    return xs[k] if 0 <= k < len(xs) else None


def digitos(xs, i, j):
    return i <= j <= len(xs) and all(cifra(byte(xs, k)) for k in range(i, j))


def es_decimal(xs, p):
    if not digitos(xs, 0, p):
        return False
    sin_punto = p == len(xs) and 0 < p
    con_punto = byte(xs, p) == 46 and 1 < len(xs) and digitos(xs, p + 1, len(xs))
    return sin_punto or con_punto


def valor_cifras(leido, xs):
    for x in xs:
        leido = leido * 10 + max(x - 48, 0)
    return leido


def numerador(xs, p):
    return valor_cifras(valor_cifras(0, xs[:p]), xs[p + 1:])


def contrato(valor, d, xs):
    """Devuelve None si se cumple; si no, el motivo."""
    candidatos = [p for p in range(len(xs) + 1) if es_decimal(xs, p)]
    for p in candidatos:
        if numerador(xs, p) != valor:
            continue
        if 0 < d and len(xs) != p + 1 + d:
            continue
        if d == 0 and p != len(xs):
            continue
        if 1 < p and byte(xs, 0) == 48:
            continue
        return None
    return f"sin p que cumpla (candidatos {candidatos})"


# --- Código nuevo (json_rt/src/lib.rt) ---

def decimal(valor, decimales):
    v = valor
    q, r = 0, v
    if decimales <= 19:
        escala, k = 1, 0
        while k < decimales:
            escala, k = escala * 10, k + 1
        q, r = v // escala, v % escala
    s = []
    j, pot = 1, 1
    while pot * 10 <= q:
        pot, j = pot * 10, j + 1
    while j > 0:
        c = (q // pot) % 10
        s.append(48 + c)
        pot, j = pot // 10, j - 1
    if decimales > 0:
        s.append(46)
        m = decimales
        while m > 20:
            s.append(48)
            m -= 1
        pot, k = 1, 1
        while k < m:
            pot, k = pot * 10, k + 1
        while m > 0:
            c = (r // pot) % 10
            s.append(48 + c)
            pot, m = pot // 10, m - 1
    return s


# --- Código viejo (servidor/src/json.rs) ---

def decimal_viejo(valor, decimales):
    escala = 10 ** decimales
    if escala > U64:
        return None  # pánico por desborde en Rust
    s = str(valor // escala)
    if decimales > 0:
        resto = str(valor % escala)
        s += "." + "0" * (decimales - len(resto)) + resto
    return list(s.encode())


def main():
    valores = set(range(0, 1200)) | {U64, U64 - 1, 10**19, 10**19 - 1, 2**63, 18446744073709551000}
    random.seed(17)
    valores |= {random.randrange(U64 + 1) for _ in range(3000)}
    valores |= {10**k + e for k in range(20) for e in (-1, 0, 1) if 0 <= 10**k + e <= U64}
    casos = fallos = 0
    for valor in sorted(valores):
        for d in list(range(0, 24)) + [40, 45]:
            casos += 1
            xs = decimal(valor, d)
            falla = contrato(valor, d, xs)
            viejo = decimal_viejo(valor, d)
            if falla is None and viejo is not None and viejo != xs:
                falla = f"distinto del viejo: {bytes(xs)!r} vs {bytes(viejo)!r}"
            if falla:
                fallos += 1
                if fallos <= 8:
                    print(f"FALLA valor={valor} d={d}: {bytes(xs)!r} {falla}")
    fijos = [(1250, 3, b"1.250"), (5, 3, b"0.005"), (0, 0, b"0"), (0, 2, b"0.00"),
             (U64, 0, b"18446744073709551615"), (7, 20, b"0.00000000000000000007")]
    for valor, d, esperado in fijos:
        casos += 1
        if bytes(decimal(valor, d)) != esperado:
            fallos += 1
            print(f"FIJO valor={valor} d={d}: {bytes(decimal(valor, d))!r} (esperado {esperado!r})")
    print(f"{casos} casos (decimales 0..23, 40 y 45), {fallos} fallos")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
