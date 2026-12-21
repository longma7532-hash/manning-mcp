# PROGRESO — manning-mcp (HARNESS v2)

## Sesión 2026-12-21 00:15
Fase actual: 0 — Entorno, binario y CI gratis (repo público creado y archivos subidos; compuerta pendiente de `build-rattle.tar.zst`)
Repositorio: https://github.com/longma7532-hash/manning-mcp
Run de GitHub Actions: pendiente (falta configurar `RATTLE_BUILD_URL`)
Hecho:
- Creado repositorio público `longma7532-hash/manning-mcp` y subidos los archivos del proyecto, `.github/workflows/rattle-verify.yml` y esta bitácora.
- Confirmado `MODULE.bazel` con `local_path_override(..., path = "../rattle/rattle")` y `.bazelversion` en `9.3.1`.
- Guardrail local anti-axiomas / anti-`unproved` en verde.
- Ejecutado `python3 pruebas/modelo_referencia.py` para verificar la línea base matemática:
  - Caso base: `482 L/s` (flotante `482.67 L/s`)
  - Tirante normal para `482 L/s`: `500 mm`
  - Peor error relativo (`Q >= 50 L/s`): `1.031 %`
- Auditoría estática previa para Fase 1 (sin modificar código todavía):
  - Ya listos: `#![targets("x86_64-linux")]` y `#![total]` en `hidraulica/src/lib.rt`, `abbrev pub` en `hidraulica/specs/Lib.antt`, `o3 = True` en `servidor/BUILD.bazel`.
  - Pendientes para la pasada de Fase 1:
    - `servidor/src/main.rs`: añadir `#[unconfined] #[partial]` a `fn main()`.
    - `servidor/src/json.rs`: reemplazar closure `es_cifra` por función libre `fn es_cifra(b: u8) -> bool`.
    - Revisar `char::from_u32`, `encode_utf8`, `checked_mul`, `concat!` (`mcp.rs`) y `Stdin::read_line` (`main.rs`).
    - Completar imports del preludio en `hidraulica/specs/Lib.antt` si el compilador lo exige.
    - Revisar `¬`, `↔` y `prove! { radio2_e6 ≤ 100000000000000 }` en `hidraulica/src/lib.rt`.
    - Verificar nombres generados de `Invariants.antt` (`raiz_cuadrada-given`, `loop-bajo`, etc.).
Objetivos abiertos: ninguno todavía (Rattle/Bazel aún no se ejecuta en Actions)
Compuerta:
```text
$ python3 pruebas/modelo_referencia.py
Caso base: entero 482 L/s, flotante 482.67 L/s
Tirante normal para 482 L/s: 500 mm
Peor error relativo (Q >= 50 L/s): 1.031 %
```
Compuerta pendiente de Fase 0: `bazel build :program` en `rattle/rattle/tests/outside` = 0 y primer run en verde en GitHub Actions dentro de 14 GB SSD.
Siguiente paso:
1. Configurar la variable/secreto `RATTLE_BUILD_URL` (URL accesible de `build-rattle.tar.zst` < 2 GB, commit `3237c14`) y opcionalmente `RATTLE_BUILD_SHA256` (por defecto `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`).
2. Relanzar `rattle-verify.yml` en GitHub Actions y pegar la salida real de la compuerta aquí.
3. Pasar a Fase 1 en rama `fase1-unproved`.
Bloqueos / decisiones humanas pendientes:
- **Condición de parada (sección 6):** no existe aún una copia verificada de `build-rattle.tar.zst` (< 2 GB, commit `3237c14`) accesible para el workflow.
