# PROGRESO — manning-mcp (HARNESS v3.0)

## Sesión 2026-12-23 — Instalación de HARNESS v3.0 iterable

- **Estado general:**
  - **Fase 0 (Entorno, binario y CI):** CERRADA (`run 50736671236`, `9m 51s`, verde).
  - **Etapa 1 (`//hidraulica:hidraulica`):** CERRADA (`be76307`, `run 50959110439`, `400.7 s`, `51` acciones, `19` cache hits; `contracts`, `theorem` y `typing` aprobados sin axiomas ni `proved = False`).
  - **Servidor MCP (`//servidor:servidor`):** VERIFICADO (`84ddd94`, revalidado en `81971c8`, `46` acciones, `19` cache hits, binario `o3 = True`; `diff -u pruebas/respuestas_esperadas.jsonl /tmp/respuestas.jsonl` → `OK: las 8 respuestas coinciden.`).
  - **Etapa 2 (`//json_rt:json_rt`, Capa A):** EN CURSO (base en `49fbff7` y `423c37f`).
- **Repositorio:** https://github.com/longma7532-hash/manning-mcp
- **Commit de código previo al harness v3.0:** `423c37f` (`json_rt: use AnTT length/get_elem? via specs.EsCifraEn in es_cifra_en ensures`)
- **Ramas existentes:** `main` (activa), `fase1-unproved` (`8ac9220`, ya fusionada en PR #1 — pendiente decisión de limpieza).

### Hecho en esta sesión

- Creada la arquitectura **HARNESS v3.0** versionada e iterable directamente en GitHub:
  - `AGENTS.md` y `HARNESS.md` (reglas estables, bucle de 6 pasos y criterios de evolución/poda).
  - `harness/BACKLOG.md`, `harness/LESSONS.md` (`L-001` a `L-009` extraídas de commits reales), `harness/METRICS.md`, `harness/ITERACIONES.md` y `harness/adr/0001-harness-en-github.md`.
  - `harness/scripts/check_harness.py` y `.github/workflows/harness-guard.yml` (compuerta **G0** de ~10 s sin tocar `rattle-verify.yml`).
  - Plantillas nativas de GitHub: `.github/pull_request_template.md` y `.github/ISSUE_TEMPLATE/` (`iteracion-sprint.yml`, `mejora-harness.yml`, `leccion-aprendida.yml`).
- Actualizada esta bitácora desde el registro antiguo de Fase 0 al estado real (`423c37f`).

### Línea base matemática (`python3 pruebas/modelo_referencia.py`)

- Caso base: `482 L/s` (flotante `482.67 L/s`)
- Tirante normal para `482 L/s`: `500 mm`
- Peor error relativo (`Q >= 50 L/s`): `1.031 %`

### Objetivos abiertos / Pendientes reales

1. Confirmar en el ZIP/log real de CI el resultado de `//json_rt:json_rt` tras `423c37f` (si falló por falta de `Invariants.antt`, etiquetas de `while` u otro goal).
2. Completar Capa A de `json_rt`: etiquetas `'dig_ent`, `'dig_frac`, `'dig_exp` en `json_rt/src/lib.rt`, crear `json_rt/proofs/Invariants.antt` y ampliar `default_tactic` en `json_rt/proofs/Lib.antt` si hace falta.
3. Corregir comentario obsoleto `src/main.rs` → `src/main.rt` en `servidor/BUILD.bazel`.
4. Inspeccionar completo `.github/workflows/rattle-verify.yml` y añadir enrutamiento por carpeta modificada para evitar correr `400 s` de `hidraulica` al tocar solo `json_rt` o `harness/`.
5. Revisar `protocolVersion`, validación de `id` en `servidor/src/mcp.rs` y ampliar casos borde en `pruebas/sesion.jsonl`.

### Bloqueos / decisiones humanas pendientes

- Confirmar si deseas eliminar la rama ya fusionada `fase1-unproved`.
- Compartir el log/ZIP de `//json_rt:json_rt` (post `423c37f`) si hubo fallo en Actions para añadir la lección exacta `L-010` y cerrar los goals con nombres verificados.
