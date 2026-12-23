# BACKLOG — Sprint activo y evolución del Harness

> Prioridades vivas de `longma7532-hash/manning-mcp`. Mover ítems a `PROGRESO.md` solo cuando exista evidencia de compuerta.

## Fase A — Verdad, memoria e higiene

- [x] Actualizar `PROGRESO.md` al estado real (`HEAD 423c37f` + HARNESS v3.0).
- [x] Instalar estructura iterable del harness en GitHub (`AGENTS.md`, `HARNESS.md`, `harness/`, plantillas y `harness-guard.yml`).
- [ ] Revisar log real de `verify/6_Ejecutar verificación o build.txt` del run de `json_rt` (confirmar si falló por falta de `Invariants.antt` u otro goal).
- [ ] Corregir comentario `src/main.rs` → `src/main.rt` en `servidor/BUILD.bazel`.
- [ ] Decidir y eliminar (si se aprueba) la rama ya fusionada `fase1-unproved` (`8ac9220`, fusionada en PR #1).

## Fase B — `json_rt` Capa A (Rattle puro, `#![total]`)

- [ ] Etiquetar los 3 `while` en `json_rt/src/lib.rt` (`'dig_ent`, `'dig_frac`, `'dig_exp`) — verificar nombres exactos contra salida real de Rattle.
- [ ] Crear `json_rt/proofs/Invariants.antt` con invariante `now.i ≤ length now.b` y medida `length now.b - now.i`.
- [ ] Ampliar `default_tactic` / lemas en `json_rt/proofs/Lib.antt` según lo que exija el compilador (ej. lemas de `List`).
- [ ] Pasar `bazel build //json_rt:json_rt` sin axiomas ni `proved = False`.
- [ ] Definir `EsNumeroJson` y `ensures` en `numero_valido`; luego portar `escalar()` y `decimal()` con contrato de redondeo.

## Fase C — Integración MCP y CI

- [ ] Inspeccionar completo `.github/workflows/rattle-verify.yml` y enrutar el target por carpeta modificada (evitar `400 s` de `hidraulica` al tocar solo `json_rt` o `harness/`).
- [ ] Enlazar `//json_rt` en `servidor/BUILD.bazel` y migrar `servidor/src/json.rs`.
- [ ] Revisar negociación de `protocolVersion` y tipo/validación de `id` en `servidor/src/mcp.rs`; añadir casos de borde a `pruebas/sesion.jsonl` y `pruebas/respuestas_esperadas.jsonl`.

## Fase D — Meta-mejoras del Harness (iteración continua)

- [ ] Automatizar en `harness/scripts/check_harness.py` la validación de comentarios obsoletos (ej. referencias a `main.rs`) cuando deje de aparecer la mención histórica.
- [ ] Revisar `harness/LESSONS.md` y `AGENTS.md` al cerrar la Fase B para aplicar la regla de poda (promover patrones repetidos ≥ 2 veces y retirar ruido).
- [ ] Evaluar script opcional en CI que extraiga y resuma automáticamente la sección de goals abiertos de `build.log` en `$GITHUB_STEP_SUMMARY`.
