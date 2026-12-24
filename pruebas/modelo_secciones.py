#!/usr/bin/env python3
"""Modelo de las secciones nuevas de `hidraulica` (Etapa 3).

W1: caudal trapezoidal en mL/s, igual que `caudal_trapecio` en Rattle.
  - compara con Manning en punto flotante;
  - con talud z = 0 compara con `caudal_entero` (rectangular, L/s) de modelo_referencia;
  - mide el máximo de cada intermedio, para las cotas de u64 y u128.
W2 y W3: tirante y Froude del trapecio.
W5: caudal del tubo circular por franjas de 1 mm, igual que `caudal_circulo`.
W6: tirante (hasta el 93 % de D) y Froude del tubo, igual que `tirante_circulo` y
  `calcular_froude_circulo`.
  Rattle demuestra que el código cumple la suma de franjas; aquí se MIDE cuánto se
  parece al círculo real (Manning flotante con el ángulo central).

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


# --- Círculo (hidraulica/src/lib.rt: seccion_circulo, caudal_circulo) ---

def secciones_circulo(d):
    """Lista de (a, p, t) para y = 0..d, sumando franjas de 1 mm como `seccion_circulo`.
    Revisa en cada franja las cotas de los `prove!` y del invariante."""
    a = p = t = 0
    filas = [(0, 0, 0)]
    for k in range(d):
        xw = (2 * k + 1) * (2 * d - (2 * k + 1)) * 1_000_000
        xt = 4 * (k + 1) * (d - (k + 1)) * 1_000_000
        w = raiz_cuadrada(xw)
        t1 = raiz_cuadrada(xt)
        dt = t1 - t if t1 >= t else t - t1
        l = raiz_cuadrada(4_000_000 + dt * dt)
        if not (1000 <= w <= 1000 * d and t1 <= 1000 * d and 2000 <= l <= 2000 + dt):
            raise AssertionError(f"cota de franja rota: d={d} k={k}")
        a, p, t = a + w, p + l, t1
        y = k + 1
        if not (1000 * y <= a <= 1000 * d * y and 2000 * y <= p <= 2000 * y + 1000 * d * y and t <= 1000 * d):
            raise AssertionError(f"invariante roto: d={d} y={y}")
        for nombre, v in (("circ arg raiz", max(xw, xt, 4_000_000 + dt * dt)), ("circ a", a), ("circ p", p)):
            anotar(nombre, v)
        filas.append((a, p, t))
    return filas


def caudal_circulo_de(a, p, y, s, n):
    radio2 = 0 if y == 0 else (a * a * 1_000_000) // (p * p)
    c = raiz_cubica(radio2)
    r = raiz_cuadrada(s * 1_000_000)
    producto = a * c * r
    q = producto // (1_000_000_000 * n)
    for nombre, v in (("circ radio2_e6", radio2), ("circ a*c*r", producto), ("circ q", q)):
        anotar(nombre, v)
    return q


def caudal_circulo(d, y, s, n):
    a, p, _ = secciones_circulo(d)[y]
    return caudal_circulo_de(a, p, y, s, n)


def caudal_circulo_flotante(d, y, s, n):
    """Manning clásico con el ángulo central θ, en mL/s (d, y en mm; s en ppm; n en diezmilésimas)."""
    dm, ym, sm, nm = d / 1000, y / 1000, s / 1e6, n / 1e4
    th = 2 * math.acos(1 - 2 * ym / dm)
    a = dm * dm / 8 * (th - math.sin(th))
    p = dm * th / 2
    return 1e6 * a * (a / p) ** (2 / 3) * math.sqrt(sm) / nm


def tirante_circulo(d, s, n, t, filas):
    """Menor tirante (mm) cuyo caudal llega a t, por bisección hasta el 93 % de D; None si no llega."""
    tope = 93 * d // 100

    def q(y):
        return caudal_circulo_de(filas[y][0], filas[y][1], y, s, n)

    if q(tope) < t:
        return None
    bajo, alto = 0, tope
    while bajo + 1 < alto:
        medio = bajo + (alto - bajo) // 2
        if q(medio) < t:
            bajo = medio
        else:
            alto = medio
    return alto


def froude_circulo(d, y, s, n, filas):
    """Froude en milésimas, igual que `calcular_froude_circulo` (1 <= y < d)."""
    a, p, t = filas[y]
    radio2 = (a * a * 1_000_000) // (p * p)
    c = raiz_cubica(radio2)
    r = raiz_cuadrada(s * 1_000_000)
    num = c * c * r * r * t
    f2 = num // (9810 * n * n * a)
    anotar("circ froude num", num)
    anotar("circ froude f2", f2)
    return raiz_cuadrada(f2)


def froude_circulo_flotante(d, y, s, n):
    dm, ym, sm, nm = d / 1000, y / 1000, s / 1e6, n / 1e4
    th = 2 * math.acos(1 - 2 * ym / dm)
    a = dm * dm / 8 * (th - math.sin(th))
    p = dm * th / 2
    t = dm * math.sin(th / 2)
    v = (a / p) ** (2 / 3) * math.sqrt(sm) / nm
    return v / math.sqrt(9.81 * a / t)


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
    # 6. Círculo: cotas, extremos y error frente al círculo real (Q >= 1 L/s).
    tablas = {d: secciones_circulo(d) for d in (100, 150, 200, 300, 450, 600, 1000, 2000, 5000, 10000)}
    for d in (100, 10000):
        for y in (0, 1, d // 2, d):
            for s_ in (1, 200000):
                for n_ in (50, 500):
                    a, p, _ = tablas[d][y]
                    caudal_circulo_de(a, p, y, s_, n_)
    if (maximos["circ arg raiz"] >= U64 or maximos["circ radio2_e6"] > 25 * 10**12
            or maximos["circ a*c*r"] >= U128 or maximos["circ q"] >= U64):
        fallos += 1
        print("FALLA: un intermedio del círculo no cabe")
    if any(caudal_circulo_de(*tablas[d][0][:2], 0, 1000, 130) != 0 for d in tablas):
        fallos += 1
        print("FALLA: con tirante 0 el caudal no es 0")
    peor_c = {}
    casos_c = 0
    for d, filas in tablas.items():
        for _ in range(400):
            y = random.randint(max(1, d * 5 // 100), d)
            s_ = random.randint(10, 200000)
            n_ = random.randint(80, 500)
            exacto = caudal_circulo_flotante(d, y, s_, n_)
            if exacto < 1000:
                continue
            casos_c += 1
            a, p, _ = filas[y]
            err = abs(caudal_circulo_de(a, p, y, s_, n_) - exacto) / exacto
            peor_c[d] = max(peor_c.get(d, 0.0), err)
    peor_todo = max(peor_c.values())
    if peor_todo > 0.005:
        fallos += 1
        print(f"FALLA: error del círculo {peor_todo:.4%} > 0.5 %")
    # 7. Tirante circular: contrato EsTiranteCirculo en casos al azar.
    casos_tc = sin_sol_c = 0
    for d, filas in tablas.items():
        for _ in range(300):
            s_ = random.randint(1, 200000)
            n_ = random.randint(50, 500)
            t = random.choice([1, random.randint(1, 10**5), random.randint(1, 10**8), random.randint(1, 2 * 10**10)])
            y = tirante_circulo(d, s_, n_, t, filas)
            tope = 93 * d // 100
            casos_tc += 1

            def qc(yy):
                return caudal_circulo_de(filas[yy][0], filas[yy][1], yy, s_, n_)

            if y is None:
                sin_sol_c += 1
                ok = qc(tope) < t
            else:
                ok = 1 <= y <= tope and qc(y) >= t and qc(y - 1) < t
            if not ok:
                fallos += 1
                if fallos <= 5:
                    print(f"FALLA tirante circular: d={d} s={s_} n={n_} t={t} -> {y}")

    # 8. Froude circular: cotas en los extremos y error frente a flotante (Froude >= 0.1).
    for d in (100, 10000):
        for y in (1, d // 2, d - 1):
            for s_ in (1, 200000):
                for n_ in (50, 500):
                    froude_circulo(d, y, s_, n_, tablas[d])
    if maximos["circ froude num"] >= U128 or maximos["circ froude f2"] >= U64:
        fallos += 1
        print("FALLA: un intermedio del Froude circular no cabe")
    peor_fc = 0.0
    casos_fc = 0
    for d, filas in tablas.items():
        for _ in range(400):
            y = random.randint(max(1, d * 5 // 100), 93 * d // 100)
            s_ = random.randint(10, 200000)
            n_ = random.randint(80, 500)
            exacto = froude_circulo_flotante(d, y, s_, n_) * 1000
            if exacto < 100:
                continue
            casos_fc += 1
            peor_fc = max(peor_fc, abs(froude_circulo(d, y, s_, n_, filas) - exacto) / exacto)
    if peor_fc > 0.02:
        fallos += 1
        print(f"FALLA: error del Froude circular {peor_fc:.4%} > 2 %")
    print(f"Tirante circular: {casos_tc} casos cumplen EsTiranteCirculo ({sin_sol_c} sin solución)")
    print(f"Froude circular: error máximo frente a flotante {peor_fc:.4%} en {casos_fc} casos "
          f"(y de 5 % a 93 % de D, Froude >= 0.1)")
    print(f"Círculo: error máximo frente al círculo real {peor_todo:.4%} en {casos_c} casos "
          f"(y >= 5 % de D, Q >= 1 L/s); por diámetro: "
          + ", ".join(f"D={d}: {e:.3%}" for d, e in sorted(peor_c.items())))
    print(f"Froude: error máximo frente a flotante {peor_f:.4%} en {casos_fr} casos (Froude >= 0.1)")
    print(f"Tirante: {casos_t} casos cumplen EsTiranteTrapecio ({sin_sol} sin solución)")
    print(f"Trapecio: {casos_z0} casos con z=0 iguales al rectangular; "
          f"error máximo frente a flotante {peor:.4%} en {casos_f} casos (Q >= 1 L/s)")
    print("Máximos: " + ", ".join(f"{k}={v:.3e}" for k, v in maximos.items()))
    print(f"{fallos} fallos")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
