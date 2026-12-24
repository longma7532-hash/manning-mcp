#!/usr/bin/env python3
"""Modelo de las secciones nuevas de `hidraulica` (Etapa 3).

W1: caudal trapezoidal en mL/s, igual que `caudal_trapecio` en Rattle.
  - compara con Manning en punto flotante;
  - con talud z = 0 compara con `caudal_entero` (rectangular, L/s) de modelo_referencia;
  - mide el máximo de cada intermedio, para las cotas de u64 y u128.

Unidades: base y tirante en mm, talud z en milésimas (H:V), pendiente en ppm,
n en diezmilésimas, caudal en mL/s. Áreas en 10⁻³ mm², perímetro en 10⁻⁶ mm.

Uso:
    python3 pruebas/modelo_secciones.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo_referencia import caudal_entero, raiz_cuadrada, raiz_cubica  # noqa: E402

U64 = 2**64
U128 = 2**128
maximos = {}


def anotar(nombre, valor):
    if valor > maximos.get(nombre, -1):
        maximos[nombre] = valor


# --- Trapecio (hidraulica/src/lib.rt: caudal_trapecio) ---

def caudal_trapecio(b, z, y, s, n):
    area = 1000 * b * y + z * y * y
    lado = (1_000_000 + z * z) * 1_000_000
    w = raiz_cuadrada(lado)
    perimetro = b * 1_000_000 + 2 * y * w
    num = area * area * 1_000_000_000_000
    radio2 = num // (perimetro * perimetro)
    c = raiz_cubica(radio2)
    r = raiz_cuadrada(s * 1_000_000)
    producto = area * c * r
    q = producto // (1_000_000_000 * n)
    for k, v in (("area", area), ("lado", lado), ("perimetro", perimetro), ("a*a*1e12", num),
                 ("p*p", perimetro * perimetro), ("radio2_e6", radio2), ("a*c*r", producto), ("q", q)):
        anotar(k, v)
    return q


def caudal_trapecio_flotante(b, z, y, s, n):
    """Manning clásico, en mL/s (b, y en mm; z en milésimas; s en ppm; n en diezmilésimas)."""
    bm, ym, zz, sm, nm = b / 1000, y / 1000, z / 1000, s / 1e6, n / 1e4
    a = bm * ym + zz * ym * ym
    p = bm + 2 * ym * math.sqrt(1 + zz * zz)
    return 1e6 * a * (a / p) ** (2 / 3) * math.sqrt(sm) / nm


def froude(area, ancho, radio2, s, n):
    """Froude en milésimas, igual que `froude` en Rattle: f = ⌊√(c²·r²·T / (9810·n²·A))⌋."""
    c = raiz_cubica(radio2)
    r = raiz_cuadrada(s * 1_000_000)
    num = c * c * r * r * ancho
    den = 9810 * n * n * area
    f2 = num // den
    anotar("froude num", num)
    anotar("froude f2", f2)
    return raiz_cuadrada(f2)


def froude_trapecio(b, z, y, s, n):
    area = 1000 * b * y + z * y * y
    ancho = 1000 * b + 2 * z * y
    w = raiz_cuadrada((1_000_000 + z * z) * 1_000_000)
    perimetro = b * 1_000_000 + 2 * y * w
    radio2 = (area * area * 1_000_000_000_000) // (perimetro * perimetro)
    if ancho > 2 * area:
        raise AssertionError("ancho > 2·area")
    return froude(area, ancho, radio2, s, n)


def froude_trapecio_flotante(b, z, y, s, n):
    bm, ym, zz, sm, nm = b / 1000, y / 1000, z / 1000, s / 1e6, n / 1e4
    a = bm * ym + zz * ym * ym
    p = bm + 2 * ym * math.sqrt(1 + zz * zz)
    t = bm + 2 * zz * ym
    v = (a / p) ** (2 / 3) * math.sqrt(sm) / nm
    return v / math.sqrt(9.81 * a / t)


def tirante_trapecio(b, z, s, n, t):
    """Menor tirante (mm) cuyo caudal (mL/s) llega a t, por bisección; None si ni 10 m alcanza."""
    if caudal_trapecio(b, z, 10_000, s, n) < t:
        return None
    bajo, alto = 0, 10_000
    while bajo + 1 < alto:
        medio = bajo + (alto - bajo) // 2
        if caudal_trapecio(b, z, medio, s, n) < t:
            bajo = medio
        else:
            alto = medio
    return alto


def main():
    fallos = 0
    random.seed(23)

    # 1. Extremos del rango: los intermedios caben.
    for b in (1, 20000):
        for z in (0, 10000):
            for y in (0, 1, 10000):
                for s in (1, 200000):
                    for n in (50, 500):
                        caudal_trapecio(b, z, y, s, n)
    if maximos["lado"] >= U64 or maximos["area"] >= U64 or maximos["perimetro"] >= U64:
        fallos += 1
        print("FALLA: un intermedio de u64 no cabe")
    if maximos["a*a*1e12"] >= U128 or maximos["a*c*r"] >= U128:
        fallos += 1
        print("FALLA: un intermedio de u128 no cabe")
    if maximos["radio2_e6"] > 10**14 or maximos["q"] >= U64:
        fallos += 1
        print("FALLA: radio2_e6 > 10^14 o q no cabe en u64")

    # 2. Talud 0: (mL/s) / 1000 = caudal rectangular en L/s.
    casos_z0 = 0
    for _ in range(60000):
        b = random.randint(1, 20000)
        y = random.randint(0, 10000)
        s = random.randint(1, 200000)
        n = random.randint(50, 500)
        casos_z0 += 1
        if caudal_trapecio(b, 0, y, s, n) // 1000 != caudal_entero(b, y, s, n):
            fallos += 1
            if fallos <= 5:
                print(f"FALLA z=0: b={b} y={y} s={s} n={n}")

    # 3. Error frente a Manning flotante (caudales de al menos 1 L/s).
    peor = 0.0
    casos_f = 0
    for _ in range(60000):
        b = random.randint(100, 20000)
        z = random.randint(0, 10000)
        y = random.randint(50, 10000)
        s = random.randint(10, 200000)
        n = random.randint(80, 500)
        exacto = caudal_trapecio_flotante(b, z, y, s, n)
        if exacto < 1000:
            continue
        casos_f += 1
        err = abs(caudal_trapecio(b, z, y, s, n) - exacto) / exacto
        peor = max(peor, err)
    if peor > 0.005:
        fallos += 1
        print(f"FALLA: error relativo {peor:.4%} > 0.5 %")

    # 4. Tirante: contrato EsTiranteTrapecio en casos al azar.
    casos_t = sin_sol = 0
    for _ in range(4000):
        b = random.randint(1, 20000)
        z = random.randint(0, 10000)
        s = random.randint(1, 200000)
        n = random.randint(50, 500)
        t = random.choice([1, random.randint(1, 10**6), random.randint(1, 10**9), random.randint(1, 4 * 10**11)])
        y = tirante_trapecio(b, z, s, n, t)
        casos_t += 1
        if y is None:
            sin_sol += 1
            ok = caudal_trapecio(b, z, 10_000, s, n) < t
        else:
            ok = 1 <= y <= 10_000 and caudal_trapecio(b, z, y, s, n) >= t and caudal_trapecio(b, z, y - 1, s, n) < t
        if not ok:
            fallos += 1
            if fallos <= 5:
                print(f"FALLA tirante: b={b} z={z} s={s} n={n} t={t} -> {y}")

    # 5. Froude: cotas en los extremos y error frente a flotante (Froude >= 0.1).
    for b in (1, 20000):
        for z in (0, 10000):
            for y in (1, 10000):
                for s in (1, 200000):
                    for n in (50, 500):
                        froude_trapecio(b, z, y, s, n)
    if maximos["froude num"] >= U128 or maximos["froude f2"] >= U64:
        fallos += 1
        print("FALLA: un intermedio de Froude no cabe")
    peor_f = 0.0
    casos_fr = 0
    for _ in range(60000):
        b = random.randint(100, 20000)
        z = random.randint(0, 10000)
        y = random.randint(50, 10000)
        s = random.randint(10, 200000)
        n = random.randint(80, 500)
        exacto = froude_trapecio_flotante(b, z, y, s, n) * 1000
        if exacto < 100:
            continue
        casos_fr += 1
        peor_f = max(peor_f, abs(froude_trapecio(b, z, y, s, n) - exacto) / exacto)
    if peor_f > 0.02:
        fallos += 1
        print(f"FALLA: error de Froude {peor_f:.4%} > 2 %")
    print(f"Froude: error máximo frente a flotante {peor_f:.4%} en {casos_fr} casos (Froude >= 0.1)")
    print(f"Tirante: {casos_t} casos cumplen EsTiranteTrapecio ({sin_sol} sin solución)")
    print(f"Trapecio: {casos_z0} casos con z=0 iguales al rectangular; "
          f"error máximo frente a flotante {peor:.4%} en {casos_f} casos (Q >= 1 L/s)")
    print("Máximos: " + ", ".join(f"{k}={v:.3e}" for k, v in maximos.items()))
    print(f"{fallos} fallos")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
