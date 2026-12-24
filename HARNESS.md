# HARNESS v3.0 — Marco iterable de verificación para `manning-mcp`

> Versión: **3.1.0** (2026-12-23) · Entorno fijado: Rattle `3237c14`, Bazel `9.3.1`, runner `ubuntu-24.04`.

Este documento vive en el repositorio para que **cualquier sesión** (humana, Gemini, Claude Code, Codex u OpenCode) retome con la verdad exacta, verifique sin atajos y **mejore el propio harness** según lo que ocurra en la práctica.

## 1. Arquitectura de memoria (una sola fuente por tipo de verdad)

| Archivo / Ruta | Rol único | Cuándo se actualiza |
|---|---|---|
| `AGENTS.md` | Contrato breve para agentes | Solo cuando se promueve una regla estable |
| `HARNESS.md` | Protocolo operativo y de evolución | Al subir versión del harness (`v3.x`) |
| `PROGRESO.md` | Foto actual verificada (`HEAD`, estado por módulo, compuertas) | Al cerrar cada incremento |
| `harness/BACKLOG.md` | Tareas activas por fase y deuda técnica | Al planificar, priorizar o cerrar ítems |
| `harness/LESSONS.md` | Registro `L-XXX` de errores reales y soluciones confirmadas | Cada vez que algo falla o enseña algo nuevo |
| `harness/METRICS.md` | Tiempos de CI, acciones, cache hits y salud de pruebas | Tras cada run relevante de Actions |
| `harness/ITERACIONES.md` | Bitácora de evolución del propio harness (`v2` → `v3.x`) | Al cerrar cada ciclo o ajustar reglas |
| `harness/adr/NNNN-*.md` | Decisiones de arquitectura o cambios de reglas | Al cambiar flujos, CI o políticas |
| `harness/scripts/check_harness.py` | Guardrail ejecutable sin dependencias externas | Al automatizar una regla repetida |
| `harness/scripts/servidor_local.py` | Compuerta G3-local: servidor en Rust estándar vs respuestas esperadas | Al cambiar cómo se traduce `.rt` a Rust |
| `CLAUDE.md` | Entrada para sesiones de Claude (importa `AGENTS.md`) | Al cambiar comandos o fases |
| `.github/workflows/harness-guard.yml` | CI rápido (~10 s) en cada push/PR | Al agregar nuevas verificaciones ligeras |
| `.github/ISSUE_TEMPLATE/*.yml` | Formularios nativos en GitHub para iterar | Cuando falte un campo útil de diagnóstico |

## 2. El Bucle de Iteración (6 pasos)

1. **Sync (Sincronizar):** leer `PROGRESO.md`, `harness/LESSONS.md`, `harness/BACKLOG.md` e Issues abiertos. Confirmar el commit `HEAD` real antes de suponer el estado.
2. **Scope (Acotar):** elegir **un único** incremento verificable con criterio de salida explícito (compuerta).
3. **Execute (Construir/Probar):** aplicar el cambio mínimo en `.rt`, `.antt`, `.rs` o infraestructura respetando `AGENTS.md`.
4. **Gate (Verificar con evidencia):**
   - Siempre: `python3 harness/scripts/check_harness.py` (CI `harness-guard.yml`).
   - Si cambia `hidraulica` o `json_rt`: objetivo mínimo en `rattle-verify.yml` (`.dev` primero para iterar goals, luego build completo sin axiomas).
   - Si cambia `servidor` o `pruebas`: primero G3-local (`python3 harness/scripts/servidor_local.py`), luego build `//servidor:servidor` + diff contra `pruebas/respuestas_esperadas.jsonl` en CI.
5. **Learn (Aprender):** añadir `L-XXX` en `harness/LESSONS.md` si hubo error de sintaxis, comportamiento inesperado de Rattle/AnTT o hallazgo operativo. Registrar tiempos y resultado en `harness/METRICS.md`.
6. **Evolve (Mejorar el Harness):** evaluar al final de la sesión:
   - *¿Qué me hizo perder tiempo?*
   - *¿Qué regla se repitió y debería volverse chequeo en `check_harness.py`?*
   - *¿Qué instrucción quedó obsoleta o ya sobra?*

## 3. Reglas de evolución (cómo evitar que el harness crezca mal)

- **Regla de 2 repeticiones:** una observación puntual vive en `LESSONS.md`. Si ocurre **2 veces**, se promueve a regla en `AGENTS.md` o a verificación automática en `harness/scripts/check_harness.py`.
- **Poda cada 5 iteraciones (o al cerrar etapa):** revisar `AGENTS.md` y `HARNESS.md` para eliminar instrucciones redundantes o ya cubiertas por CI.
- **Versionado semántico del Harness:**
  - `MAJOR` (ej. `v3` → `v4`): cambia la arquitectura de memoria, gates o flujo de ramas.
  - `MINOR` (ej. `v3.0` → `v3.1`): agrega plantilla, métrica, ADR o verificación automática.
  - `PATCH` (ej. `v3.0.0` → `v3.0.1`): aclara redacción o suma una lección menor.
- **Trazabilidad:** todo cambio estructural del harness se documenta en `harness/ITERACIONES.md` y, si afecta flujo de trabajo o CI, con un ADR en `harness/adr/`.

## 4. Niveles de compuerta (de más barata a más fuerte)

| Nivel | Comando / Workflow | Costo típico | Qué prueba |
|---|---|---|---|
| G0 — Higiene y guardrails | `harness-guard.yml` (`check_harness.py` + `modelo_referencia.py` + `rattle_targets.py --probar` + `servidor_local.py`) | ~30 s (est.) | Estructura del harness, ausencia de axiomas/`unproved` en código, validez de JSONL de respuestas y línea base matemática |
| G3L — Servidor en Rust estándar (local) | `python3 harness/scripts/servidor_local.py` | ~8 s | Que `servidor/` + `hidraulica` + `json_rt` (sin contratos) den exactamente `respuestas_esperadas.jsonl`. **No es prueba formal** |
| G1 — Iteración de goals | `rattle-verify.yml` con `*.dev` (opcional `--only`) | Variable | Sintaxis, tipos, nombres de goals y cierre incremental |
| G2 — Verificación formal | `rattle-verify.yml` sobre `//json_rt:json_rt` o `//hidraulica:hidraulica` | ~400 s en `hidraulica` | Contratos, teoremas y tipado sin axiomas en `build.log` |
| G3 — Extremo a extremo MCP | `rattle-verify.yml` sobre `//servidor:servidor` + `diff -u` | ~46 acciones | Binario `o3 = True` y coincidencia exacta de respuestas MCP |

## 5. Escalado y límites

- Máximo **3 intentos** sin avance medible en un mismo goal → registrar el bloqueo en `PROGRESO.md` y abrir Issue o pedir decisión humana.
- Si una tarea exige alterar `rattle-verify.yml`, leer primero el archivo completo antes de editarlo para no perder guardrails previos.
- Ninguna iteración puede ocultar fallos con `|| true`, comentarios engañosos ni eliminación de aserciones.
