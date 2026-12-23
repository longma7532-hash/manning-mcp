# BACKLOG — Sprint activo y evolución del Harness

> Prioridades vivas de `longma7532-hash/manning-mcp`. Mover ítems a `PROGRESO.md` solo cuando exista evidencia de compuerta.

## Fase A — Verdad, memoria e higiene

- [x] Actualizar `PROGRESO.md` al estado real (`HEAD 423c37f` + HARNESS v3.0).
- [x] Instalar estructura iterable del harness en GitHub (`AGENTS.md`, `HARNESS.md`, `harness/`, plantillas y `harness-guard.yml`).
- [x] Revisar log real del run de `json_rt`: `.dev` falló por falta de `Invariants.antt` (run `51253708442`); tras `d0a3124`, `//json_rt:json_rt` verde (run `51254881201`). Ver `L-011`.
- [x] Corregir comentario `src/main.rs` → `src/main.rt` en `servidor/BUILD.bazel` (`8629b9e`).
- [ ] Decidir y eliminar (si se aprueba) la rama ya fusionada `fase1-unproved` (`8ac9220`, fusionada en PR #1).

## Fase A2 — Compuerta G0 rota

- [x] `harness-guard.yml` estaba vacío y fallaba en cada push: workflow real + chequeo en `check_harness.py` (`L-010`, rama `harness/claude-md-g0`).
- [x] `CLAUDE.md` para sesiones de Claude (rama `harness/claude-md-g0`).
- [x] Compuerta G3-local en Rust estándar (`harness/scripts/servidor_local.py`, `L-012`).
- [x] Correr `harness-guard.yml` en CI y registrar el primer run verde en `METRICS.md` (PR #2).

## Fase B — `json_rt` Capa A (Rattle puro, `#![total]`)

- [x] Etiquetar los 3 `while` en `json_rt/src/lib.rt` (`'dig_ent`, `'dig_frac`, `'dig_exp`) — nombres confirmados en la salida de `51253708442` (`numero_valido.dig_ent`, etc.).
- [x] Crear `json_rt/proofs/Invariants.antt` con invariante `now.i ≤ length now.b` y medida `length now.b - now.i` (`d0a3124`).
- [x] Ampliar `default_tactic` / lemas en `json_rt/proofs/Lib.antt`: no hizo falta, `auto` cerró todo.
- [x] Pasar `bazel build //json_rt:json_rt` sin axiomas ni `proved = False` (run `51254881201`).
- [ ] Definir `EsNumeroJson` y `ensures` en `numero_valido`; luego portar `escalar()` y `decimal()` con contrato de redondeo.
  - Plan sugerido (cada paso necesita un run de `.dev` en CI; no se puede verificar sin Rattle):
    1. En `json_rt/specs/Lib.antt`, definir el reconocedor por partes: `Digitos xs i j` (todos los bytes de `[i, j)` son cifras), `ParteEntera`, `ParteFrac`, `ParteExp`, y `EsNumeroJson xs` como existencia de cortes `0 ≤ a ≤ b ≤ c ≤ length xs` que cumplen cada parte.
    2. ✅ `ensures` débil y útil: `result ≡ true → specs.TerminaEnCifra b.now` (no vacío y último byte cifra). Verde en G2, run `51357351494` (rama `proof/json-rt-termina-en-cifra`).
    3. Fortalecer las invariantes de `'dig_ent`/`'dig_frac`/`'dig_exp` con `Digitos b.now i-initial now.i` y subir al `↔` completo.
    4. Solo entonces enlazar `//json_rt` en `servidor/BUILD.bazel` y reemplazar `numero_valido` de `servidor/src/json.rs`.

## Fase C — Integración MCP y CI

- [x] Inspeccionar completo `.github/workflows/rattle-verify.yml` y enrutar el target por carpeta modificada: job `plan` + matriz con `harness/scripts/rattle_targets.py` (rama `harness/ci-por-carpeta`; autoprueba 11/11, actionlint ✅). El guardrail anti-axiomas ahora cubre también `json_rt/`.
- [x] Push solo de docs no lanza `verify` (run `51356277210`: `plan` 5 s, `verify` omitido).
- [x] Un push en `json_rt/` lanza solo `//json_rt:json_rt` (run `51402240090`, verde).
- [ ] Enlazar `//json_rt` en `servidor/BUILD.bazel` y migrar `servidor/src/json.rs`.
- [x] Revisar negociación de `protocolVersion` y tipo/validación de `id` en `servidor/src/mcp.rs`; añadir casos de borde (rama `fix/mcp-protocolo-id`, 18 respuestas, G3-local ✅).
- [x] Correr G3 en CI (`target=//servidor:servidor`) sobre `fix/mcp-protocolo-id`: run `51354154359`, 18/18.
- [x] Herramienta desconocida o `tools/call` sin `name` → error JSON-RPC `-32602` (decidido por Marko; rama `fix/correcciones-32602`, 20 respuestas).

## Fase D — Meta-mejoras del Harness (iteración continua)

- [ ] Automatizar en `harness/scripts/check_harness.py` la validación de comentarios obsoletos (ej. referencias a `main.rs`) cuando deje de aparecer la mención histórica.
- [ ] Revisar `harness/LESSONS.md` y `AGENTS.md` al cerrar la Fase B para aplicar la regla de poda (promover patrones repetidos ≥ 2 veces y retirar ruido).
- [ ] Evaluar script opcional en CI que extraiga y resuma automáticamente la sección de goals abiertos de `build.log` en `$GITHUB_STEP_SUMMARY`.
