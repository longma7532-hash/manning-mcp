# PROGRESO — manning-mcp (HARNESS v2)

## Sesión 2026-12-21 00:50
Fase actual: 1 — Que compile (Fase 0 **CERRADA**)
Repositorio: https://github.com/longma7532-hash/manning-mcp
Run de GitHub Actions (Fase 0): https://github.com/longma7532-hash/manning-mcp/actions/runs/50736671236 (9m 51s, verde)
Hecho:
- **Fase 0 completada**:
  - Guardrail anti-axiomas / anti-`unproved` en `main`: verde.
  - Clon fijado de `anthropics/rattle` (`3237c14`) + Bazelisk (`9.3.1`).
  - Binario reproducible `rattle-3237c1496-x86_64-linux.tar.zst` (34 MB) descargado y verificado por SHA-256 (`05c736b843a8db2713e532f3c047bb35ba4d3f7d05e24341dc5c36dc4b74af8d` comprimido, `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` ejecutable `build/rattle`).
  - Smoke test `bazel build :program` en `../rattle/rattle/tests/outside`: **OK** (59 acciones, 459.388s).
  - Nota operativa: el paso siguiente falló porque en eventos `push` `inputs.target` llega vacío (`ERROR: invalid target name ''`). Se recomienda fijar `TARGET="${{ inputs.target || '//hidraulica:hidraulica.dev' }}"` y `set -o pipefail` en `rattle-verify.yml`.
- Línea base matemática (`python3 pruebas/modelo_referencia.py`):
  - Caso base: `482 L/s` (flotante `482.67 L/s`)
  - Tirante normal para `482 L/s`: `500 mm`
  - Peor error relativo (`Q >= 50 L/s`): `1.031 %`
Objetivos abiertos: ninguno todavía (iniciando Fase 1)
Compuerta (Fase 0):
```text
INFO: Found 1 target...
Target //:program up-to-date:
  bazel-bin/program
INFO: Elapsed time: 459.388s, Critical Path: 260.59s
INFO: 59 processes: 5 internal, 54 processwrapper-sandbox.
INFO: Build completed successfully, 59 total actions
```
Siguiente paso:
1. En rama `fase1-unproved`: aplicar la pasada previa de Fase 1 (`#[unconfined] #[partial]` en `main`, extraer closure `es_cifra` en `json.rs`, revisar imports/sintaxis).
2. Ajustar `rattle-verify.yml` con `TARGET` por defecto y `set -o pipefail` (opcional: saltar `tests/outside` cuando se especifique `inputs.target`).
3. Disparar `rattle-verify.yml` con `workflow_dispatch` sobre `//hidraulica:hidraulica.dev` y leer los errores reales de sintaxis/tipos/invariantes.
Bloqueos / decisiones humanas pendientes: ninguno.
