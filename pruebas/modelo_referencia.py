"""Modelo de referencia del núcleo `hidraulica`.

Repite el cálculo entero de src/lib.rt y lo compara con Manning en punto
flotante, para ver cuánto se pierde por truncar. Uso:

    python3 pruebas/modelo_referencia.py
"""

import math
import random


def raiz_cuadrada(x: int) -> int:
    return math.isqrt(x)


def raiz_cubica(x: int) -> int:
    bajo, alto = 0, 1 << 22
    while bajo + 1 < alto:
        medio = (bajo + alto) // 2
        if medio**3 <= x:
            bajo = medio
        else:
            alto = medio
    return bajo


def caudal_entero(b_mm: int, y_mm: int, s_ppm: int, n_e4: int) -> int:
    """Caudal en L/s, igual que caudal_rectangular en Rattle."""
    area = b_mm * y_mm
    perimetro = b_mm + 2 * y_mm
    radio2_e6 = (area * area * 1_000_000) // (perimetro * perimetro)
    assert radio2_e6 <= 10**14
    c = raiz_cubica(radio2_e6)
    s = raiz_cuadrada(s_ppm * 1_000_000)
    producto = area * c * s
    assert producto < 2**64, "debería caber holgado"
    return producto // (1_000_000_000 * n_e4)


def caudal_flotante(b: float, y: float, s: float, n: float) -> float:
    """Manning clásico, en L/s."""
    a = b * y
    r = a / (b + 2 * y)
    return 1000 * a * r ** (2 / 3) * math.sqrt(s) / n


def tirante_entero(b_mm: int, s_ppm: int, n_e4: int, q_ls: int):
    if caudal_entero(b_mm, 10_000, s_ppm, n_e4) < q_ls:
        return None
    bajo, alto = 0, 10_000
    while bajo + 1 < alto:
        medio = (bajo + alto) // 2
        if caudal_entero(b_mm, medio, s_ppm, n_e4) < q_ls:
            bajo = medio
        else:
            alto = medio
    return alto


if __name__ == "__main__":
    # Caso de la sesión de prueba: b = 1 m, y = 0.5 m, S = 0.001, n = 0.013
    q = caudal_entero(1000, 500, 1000, 130)
    print(f"Caso base: entero {q} L/s, flotante {caudal_flotante(1, 0.5, 0.001, 0.013):.2f} L/s")
    print(f"Tirante normal para 482 L/s: {tirante_entero(1000, 1000, 130, 482)} mm")

    # Error relativo en 20 000 canales al azar dentro del rango de diseño.
    random.seed(7)
    peor = 0.0
    for _ in range(20_000):
        b = random.randint(200, 20_000)
        y = random.randint(100, 10_000)
        s = random.randint(100, 200_000)
        n = random.randint(100, 500)
        exacto = caudal_flotante(b / 1000, y / 1000, s / 1e6, n / 1e4)
        if exacto < 50:  # en caudales chicos el truncado a 1 L/s pesa más
            continue
        error = abs(caudal_entero(b, y, s, n) - exacto) / exacto
        peor = max(peor, error)
    print(f"Peor error relativo (Q >= 50 L/s): {100 * peor:.3f} %")
