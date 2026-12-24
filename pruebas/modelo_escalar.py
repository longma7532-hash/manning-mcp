#!/usr/bin/env python3
"""Modelo de `escalar` (Fase B, B4a): especificación `Escalado` contra el código.

Traduce a Python, punto por punto:
  - la especificación de json_rt/specs/Lib.antt (`EsDecimal`, `ValorCifras`, `Numerador`,
    `Redondeo`, `Escalado`), con el tope 2^64 como parámetro `tope`;
  - `escalar` de json_rt/src/lib.rt (cifra a cifra, con el mismo tope);
  - `escalar` viejo de servidor/src/json.rs (solo con el tope real, 2^64).

Comprueba los dos contratos de `escalar`:
  valor:   Some r  ->  existe p con EsDecimal b p  y  r = Escalado b p d
  rechazo: None y d <= 19  ->  para todo p con EsDecimal b p,  tope <= Escalado b p d
y además que el código nuevo da lo mismo que el viejo con tope 2^64.

Los topes pequeños (100, 256, 1000) ejercitan la frontera del desborde con cadenas cortas.

Uso:
    python3 pruebas/modelo_escalar.py        # cadenas de hasta 5 bytes, decimales 0..4
    python3 pruebas/modelo_escalar.py 6      # hasta 6 bytes
"""
import itertools
import sys

ALFABETO = b"0159.x"
TOPE_REAL = 2**64


def cifra(x):
    return x is not None and 48 <= x <= 57


def byte(xs, k):
    return xs[k] if 0 <= k < len(xs) else None


# --- Especificación (json_rt/specs/Lib.antt) ---

def digitos(xs, i, j):
    return i <= j <= len(xs) and all(cifra(byte(xs, k)) for k in range(i, j))


def valor_cifras(leido, xs):
    for x in xs:
        leido = leido * 10 + (x - 48)
    return leido


def es_decimal(xs, p):
    if not digitos(xs, 0, p):
        return False
    return (p == len(xs) and 0 < p) or (byte(xs, p) == 46 and 1 < len(xs) and digitos(xs, p + 1, len(xs)))


def numerador(xs, p):
    return valor_cifras(valor_cifras(0, xs[:p]), xs[p + 1:])


def redondeo(num, cifras, decimales):
    return (2 * num * 10**decimales + 10**cifras) // (2 * 10**cifras)


def escalado(xs, p, decimales):
    return redondeo(numerador(xs, p), max(len(xs) - (p + 1), 0), decimales)


# --- Código nuevo (json_rt/src/lib.rt) ---

def escalar(b, decimales, tope=TOPE_REAL):
    maximo = tope - 1
    if decimales > 19:
        return None
    n, i = len(b), 0
    entero = 0
    while i < n and cifra(b[i]):
        if entero > maximo:
            return None
        entero = entero * 10 + (b[i] - 48)
        i += 1
    if entero > maximo:
        return None
    p = i
    fraccion, leidas, siguiente = 0, 0, 0
    if i < n and b[i] == 46:
        i += 1
        while i < n and cifra(b[i]):
            d = b[i] - 48
            if leidas < decimales:
                fraccion = fraccion * 10 + d
                leidas += 1
            elif leidas == decimales:
                siguiente = d
                leidas += 1
            i += 1
    if i != n or n == 0 or (n == 1 and p == 0):
        return None
    usadas = min(leidas, decimales)
    while usadas < decimales:
        fraccion *= 10
        usadas += 1
    total = entero * 10**decimales + fraccion + (1 if siguiente >= 5 else 0)
    if total > maximo:
        return None
    return total


# --- Código viejo (servidor/src/json.rs), sin el trim() ---

def escalar_viejo(b, decimales):
    if not b:
        return None
    entero = fraccion = cifras_fraccion = siguiente = 0
    en_fraccion = vio_cifra = False
    for x in b:
        if x == 46:
            if en_fraccion:
                return None
            en_fraccion = True
        elif cifra(x):
            vio_cifra = True
            d = x - 48
            if not en_fraccion:
                entero = entero * 10 + d
                if entero >= TOPE_REAL:
                    return None
            elif cifras_fraccion < decimales:
                fraccion = fraccion * 10 + d
                cifras_fraccion += 1
            elif cifras_fraccion == decimales:
                siguiente = d
                cifras_fraccion += 1
        else:
            return None
    if not vio_cifra:
        return None
    usadas = min(cifras_fraccion, decimales)
    while usadas < decimales:
        fraccion *= 10
        usadas += 1
    if 10**decimales >= TOPE_REAL:
        return None
    total = entero * 10**decimales
    if total >= TOPE_REAL:
        return None
    total += fraccion
    if total >= TOPE_REAL:
        return None
    if siguiente >= 5:
        total += 1
        if total >= TOPE_REAL:
            return None
    return total


def revisar(xs, d, tope):
    """Devuelve una descripción del fallo, o None si los contratos se cumplen."""
    r = escalar(xs, d, tope)
    cortes = [p for p in range(len(xs) + 1) if es_decimal(xs, p)]
    if r is not None:
        if not any(r == escalado(xs, p, d) for p in cortes):
            return f"valor: {r} no es Escalado"
    elif d <= 19:
        for p in cortes:
            if escalado(xs, p, d) < tope:
                return f"rechazo: None pero Escalado = {escalado(xs, p, d)} < {tope}"
    return None


def main():
    largo = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    casos = fallos = 0
    fijos = [  # del plan: (texto, decimales, esperado)
        (b".5", 3, 500), (b"5.", 3, 5000), (b"007", 3, 7000),
        (b".", 3, None), (b"", 3, None), (b"+1", 3, None), (b"-1", 3, None), (b"-0", 3, None),
        (b"1e3", 3, None), (b"1.2.3", 3, None), (b"1", 20, None),
        (b"18446744073709551.6154", 3, 2**64 - 1), (b"18446744073709551.6155", 3, None),
        (b"0.0005", 3, 1), (b"0.0004999", 3, 0), (b"1.25", 1, 13), (b"18446744073709551615", 0, 2**64 - 1),
        (b"18446744073709551616", 0, None), (b"1", 19, 10**19), (b"2", 19, None),
    ]
    for texto, d, esperado in fijos:
        casos += 1
        xs = list(texto)
        if escalar(xs, d) != esperado or revisar(xs, d, TOPE_REAL):
            fallos += 1
            print(f"FIJO {texto!r} d={d}: {escalar(xs, d)} (esperado {esperado}) {revisar(xs, d, TOPE_REAL) or ''}")
    for tope in (TOPE_REAL, 100, 256, 1000):
        for n in range(largo + 1):
            for t in itertools.product(ALFABETO, repeat=n):
                xs = list(t)
                for d in range(5):
                    casos += 1
                    falla = revisar(xs, d, tope)
                    if tope == TOPE_REAL and escalar(xs, d) != escalar_viejo(xs, d):
                        falla = f"distinto del viejo: {escalar(xs, d)} vs {escalar_viejo(xs, d)}"
                    if falla:
                        fallos += 1
                        if fallos <= 8:
                            print(f"FALLA {bytes(t)!r} d={d} tope={tope}: {falla}")
    print(f"{casos} casos (hasta {largo} bytes, topes 2^64, 100, 256, 1000), {fallos} fallos")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
