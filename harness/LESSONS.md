# LESSONS — Memoria técnica verificada (`manning-mcp`)

Cada lección (`L-XXX`) nace de un hecho real del repositorio (commit, log o run de CI). Cuando un patrón se repite ≥ 2 veces, se promueve a `AGENTS.md` o a `harness/scripts/check_harness.py`.

---

### L-001 — Posición de `default_tactic` en `Lib.antt`
- **Contexto:** `hidraulica/proofs/Lib.antt` (commit `b4e49ed`).
- **Hallazgo:** La línea `pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic` debe ir en el bloque superior de imports del módulo, no al final después de los lemas.
- **Acción:** Al crear o ampliar `proofs/Lib.antt` en `json_rt` u otro crate, colocar `default_tactic` arriba junto a los `from ... use ...`.

### L-002 — Lemas de `native.Nat` vencen a cadenas largas de `grind`
- **Contexto:** `hidraulica/proofs/Lib.antt` (commit `be76307`).
- **Hallazgo:** `cube-mono` se simplifica a `mul-le-mul (sq-mono a b h) h`, y `radio2-bound` cierra más limpio con `div-le_of_le-mul (p * p) num-le` que encadenando pasos con `grind`.
- **Acción:** Antes de escribir bloques largos de `grind`, revisar si `native.Nat` ya trae el lema directo.

### L-003 — `main.rt` con `#![dialect(Rust)]` para `#[unconfined]` y `#[partial]`
- **Contexto:** `servidor/src/main.rt` (commits `62aefcd`, `55d617a`, `84ddd94`).
- **Hallazgo:** El bucle stdio del servidor usa `#[unconfined]` y `#[partial]` en `fn main()`, lo que requirió renombrar `main.rs` → `main.rt` con `#![dialect(Rust)]`.
- **Acción:** Actualizar cualquier referencia residual a `main.rs` (como el comentario en `servidor/BUILD.bazel`) y no asumir que archivos Rust puros aceptan atributos de efecto de Rattle sin dialecto declarado.

### L-004 — Extraer closures locales a funciones libres
- **Contexto:** `servidor/src/json.rs` (commit `62aefcd`) y `json_rt/src/lib.rt` (commit `49fbff7`).
- **Hallazgo:** El closure `es_cifra` se extrajo a `fn es_cifra(b: u8) -> bool` y `fn es_cifra_en(b: &[u8], i: usize) -> bool` para facilitar migración y contratos en Rattle puro.
- **Acción:** En código `#![total]`, preferir funciones libres pequeñas con contratos propios (`ensures`) reutilizables por la táctica.

### L-005 — Especificaciones sobre slices usan `length` y `get_elem?` en `b.now`
- **Contexto:** `json_rt/specs/Lib.antt` y `json_rt/src/lib.rt` (commit `423c37f`).
- **Hallazgo:** Indexar `b[i]` directo dentro de `ensures` no encaja con el modelo AnTT del slice; se reemplazó por `specs.EsCifraEn b.now i` usando `RattleGenerated.Prelude.length` y `native.List.get_elem?`.
- **Acción:** Modelar predicados sobre `&[u8]` en `specs/Lib.antt` sobre `List ℕ` con `Option ℕ` (`None = ⊥`) y pasar `b.now`.

### L-006 — En `workflow_dispatch` vs `push`, `inputs.target` puede llegar vacío
- **Contexto:** `.github/workflows/rattle-verify.yml` (commits `88498b6`, `3e6af23`, `1f514b6`).
- **Hallazgo:** En eventos `push`, `inputs.target` llega vacío y causó `ERROR: invalid target name ''` en Fase 0.
- **Acción:** Todo workflow con `inputs` y disparador `push` debe definir fallback explícito (`TARGET="${{ inputs.target || '...' }}"`) y `set -o pipefail`.

### L-007 — Nunca adivinar nombres de goals o bucles en Rattle/AnTT
- **Contexto:** `hidraulica/proofs/Invariants.antt` y `hidraulica/proofs/Lib.antt` (`8ac9220`).
- **Hallazgo:** Los nombres generados de `known.*` y `*-goal` deben copiarse literalmente de la salida del compilador; un nombre mal supuesto (`known.loop-bajo-test.is` vs omitir `known.`) rompe la prueba.
- **Acción:** Correr primero `.dev` o leer `build.log` y copiar textualmente el tipo del goal y los campos de `known`.

### L-008 — Separar compuertas rápidas de la verificación de `400 s`
- **Contexto:** `run 50959110439` (`//hidraulica:hidraulica`: `400.7 s` con `19` cache hits).
- **Hallazgo:** Ejecutar `hidraulica` por defecto cuando solo cambian docs, el harness o `json_rt` ralentiza innecesariamente la iteración.
- **Acción:** Mantener **G0** (`harness-guard.yml`, ~10 s) separado de `rattle-verify.yml` y enrutar `rattle-verify.yml` por carpeta modificada (pendiente en Fase C).

### L-009 — No sobrescribir un workflow existente sin leerlo completo
- **Contexto:** Creación de HARNESS v3.0 (2026-12-23).
- **Hallazgo:** Al trabajar vía APIs que solo muestran diffs parciales, reescribir `.github/workflows/rattle-verify.yml` a ciegas podría borrar guardrails o pasos de subida de artefactos.
- **Acción:** Inspeccionar el archivo íntegro antes de refactorizarlo; mientras tanto, añadir workflows nuevos en archivos independientes (`harness-guard.yml`).

---

## Plantilla para nuevas lecciones

```markdown
### L-0XX — Título corto y accionable
- **Contexto:** archivo(s), commit o run URL.
- **Hallazgo:** qué ocurrió exactamente (sin adornos; ideal citar línea literal del error).
- **Acción:** regla concreta para la próxima vez.
- **¿Promover?:** No (1ª vez) / Sí → `AGENTS.md` o `check_harness.py` (≥ 2 repeticiones).
```
