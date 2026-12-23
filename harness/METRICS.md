# METRICS — Salud y velocidad del ciclo de verificación

Registro factual de compuertas ejecutadas. Permite comprobar si cada mejora al harness realmente ahorra tiempo y mantiene cero deuda de axiomas.

| Fecha (UTC) | Commit | Target / Compuerta | Run / Evidencia | Tiempo | Acciones | Cache hits | Axiomas / `unproved` | Resultado | Notas |
|---|---|---|---|---:|---:|---:|---:|---|---|
| 2026-12-21 | Fase 0 | `tests/outside :program` (G0/setup) | `50736671236` | `459.388 s` (`9m 51s` job) | 59 | — | 0 | ✅ PASS (setup) | `push` falló luego por `inputs.target` vacío (`L-006`) |
| 2026-12-22 | `be76307` | `//hidraulica:hidraulica` (G2) | `50959110439` | `400.7 s` | 51 | 19 | 0 | ✅ PASS | `contracts`, `theorem` y `typing` cerrados |
| 2026-12-22 | `84ddd94` / `81971c8` | `//servidor:servidor` + `sesion.jsonl` (G3) | CI en `81971c8` | — | 46 | 19 | 0 | ✅ PASS | Binario `o3 = True`; 8/8 respuestas MCP idénticas |
| 2026-12-23 | `423c37f` | `//json_rt:json_rt` (G2) | pendiente de confirmar log | — | — | — | 0 en código | ⏳ Pendiente | Verificar si falta `Invariants.antt` |
| 2026-12-23 | v3.0 | `harness-guard.yml` (G0) | primer push HARNESS v3.0 | ~10 s (est.) | — | — | 0 | ⏳ Por ejecutar | Primer run automático de `check_harness.py` |

## Indicadores objetivo del Harness

- **Axiomas / `proved = False` / `--unproved` en `main`:** siempre `0`.
- **Tiempo de retroalimentación G0 (higiene + regresión matemática):** `< 30 s`.
- **Tiempo promedio de iteración sobre `json_rt`:** `< 120 s` una vez enrutado `rattle-verify.yml`.
- **Poda del harness:** cada `5` iteraciones o al cerrar cada etapa.
