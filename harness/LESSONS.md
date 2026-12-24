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
- **Acción:** Mantener **G0** (`harness-guard.yml`, ~10 s) separado de `rattle-verify.yml` y enrutar `rattle-verify.yml` por carpeta modificada (`harness/scripts/rattle_targets.py`, rama `harness/ci-por-carpeta`).

### L-009 — No sobrescribir un workflow existente sin leerlo completo
- **Contexto:** Creación de HARNESS v3.0 (2026-12-23).
- **Hallazgo:** Al trabajar vía APIs que solo muestran diffs parciales, reescribir `.github/workflows/rattle-verify.yml` a ciegas podría borrar guardrails o pasos de subida de artefactos.
- **Acción:** Inspeccionar el archivo íntegro antes de refactorizarlo; mientras tanto, añadir workflows nuevos en archivos independientes (`harness-guard.yml`).

### L-010 — Un workflow vacío falla en cada push y `st_size == 0` no lo detecta
- **Contexto:** `.github/workflows/harness-guard.yml` (commit `88b7f26`); runs de `harness-guard` en `88b7f26`…`d0a3124`, todos `failure` mientras `rattle-verify` salía verde.
- **Hallazgo:** El archivo quedó con un solo salto de línea (1 byte). GitHub lo marca como workflow inválido y falla en cada push, y `check_harness.py` lo daba por bueno porque solo revisaba `st_size == 0` y además no listaba ese workflow como obligatorio.
- **Acción:** `check_harness.py` exige `harness-guard.yml`, rechaza archivos solo con espacios y workflows sin `jobs:`. Tras crear un workflow, mirar que su primer run aparezca con el nombre del `name:` (no con la ruta del archivo, que es señal de YAML inválido).
- **¿Promover?:** Ya automatizado en `check_harness.py`.

### L-011 — `.dev` lista los goals sin `Invariants.antt`; con las 3 invariantes `json_rt` cierra solo con `auto`
- **Contexto:** run `51253708442` (`//json_rt:json_rt.dev`, `63fd6a1`) y run `51254881201` (`//json_rt:json_rt`, `d0a3124`).
- **Hallazgo:** Sin `proofs/Invariants.antt`, `.dev` reporta `numero_valido has goals that proofs/ doesn't answer` (`dig_ent-init`, `-preserved`, `-smaller`, `in_bounds-b-*`, `overflow_add-i-*`, igual para `dig_frac` y `dig_exp`). Con invariante `i ≤ length b ∧ n ≡ length b` y medida `length b - i` por bucle, el resto lo cierra `auto` y el build completo pasa (`556.6 s`, 51 acciones, 19 cache hits, sin axiomas en `build.log`).
- **Acción:** Para bucles que avanzan un índice sobre un slice, empezar por esa invariante y esa medida antes de escribir lemas.
- **¿Promover?:** No (1ª vez).

### L-012 — Probar el servidor en Rust estándar antes de gastar un run de Rattle
- **Contexto:** `harness/scripts/servidor_local.py` (2026-12-23).
- **Hallazgo:** Quitando contratos, `prove!` y atributos de Rattle, `hidraulica` y `servidor` compilan con `rustc` estable y reproducen byte a byte las 8 respuestas verificadas en CI (`81971c8`). Tarda ~8 s contra ~10 min de G3.
- **Acción:** Iterar `servidor/` y `pruebas/` con G3-local; usar G3 en CI solo para cerrar. G3-local no reemplaza a G3: Rattle puede rechazar construcciones que `rustc` acepta.
- **¿Promover?:** Sí, como compuerta en `HARNESS.md` §4 y comando en `AGENTS.md` §5.

### L-013 — Iterar pruebas con `[skip ci]` + `workflow_dispatch`, y enriquecer invariantes con `i-initial`
- **Contexto:** rama `proof/json-rt-termina-en-cifra` (runs `51356713176` y `51357351494`).
- **Hallazgo:** Un push con `[skip ci]` en el mensaje no lanza `rattle-verify` ni `harness-guard`; luego se corre `.dev` a mano (~1.5 min con descarga) y solo al final el build completo (~10 min). En el contrato, el registro `now` de cada bucle trae `i-initial`, y con `EsCifraEn b i-initial × (i-initial ≤ i) × (i-initial < i → EsCifraEn b (i - 1))` `auto` cerró `TerminaEnCifra` sin lemas.
- **Acción:** Para iterar goals, commit con `[skip ci]` y `workflow_dispatch` de `.dev`; el último commit de la rama, sin `[skip ci]`. Usar `i-initial` para hablar de lo que el bucle ya recorrió.
- **¿Promover?:** No (1ª vez).

### L-014 — Una caché de Actions con nombre fijo queda congelada con lo que tuvo el primer run
- **Contexto:** `rattle-verify.yml`; caché `bazel-rattle-3237c14-Linux`, guardada por el run `50956993836` (`.dev`).
- **Hallazgo:** GitHub no actualiza una caché existente (`Cache hit occurred on the primary key ..., not saving cache`). La guardó un `.dev`, sin los teoremas de `core` y `std`, así que cada run los rehacía (~8 de ~10 min). Con una caché guardada tras `//servidor:servidor` completo, los jobs bajan de 7–11 min a menos de 2 (runs `51402610645` y `51404925518`).
- **Acción:** Guardar la caché solo tras un build completo; si debe cambiar su contenido, cambiarle el nombre. Si se cancelan runs de una rama, elegir objetivos contra `main` y no contra el push anterior: si no, un push solo de docs deja en verde código sin verificar.
- **¿Promover?:** No (1ª vez).

### L-015 — Un corte de red en las descargas de CI parece un fallo de prueba; y `A && B` no detiene el script si falla `A`
- **Contexto:** run `51466277465` (PR #9), paso "Clonar Rattle fijado + Bazelisk + binario build/rattle".
- **Hallazgo:** `curl: (35) Recv failure: Connection reset by peer` tumbó `//json_rt:json_rt` antes de llegar a Rattle; repetido sin cambios, pasó. En todos los runs revisados, además, `fatal: couldn't find remote ref 3237c14`: GitHub no acepta un SHA corto en `fetch`, y con `bash -e` una falla a la izquierda de `&&` no detiene el script, así que se usaba la última versión de Rattle. No afectó ningún resultado: `3237c14` sigue siendo su único commit.
- **Acción:** Ante un job rojo, mirar primero qué paso falló; si no llegó a "Ejecutar verificación o build", no es la prueba. Descargar con reintentos y fijar dependencias con el SHA completo, un comando por línea.
- **¿Promover?:** No (1ª vez).

### L-016 — Un `prove!` por etapa deja que el tactic encuentre los cortes; y Rattle corre fuera de Actions
- **Contexto:** `numero_valido` con `ensures gramatica` (Fase B, B2), rama `proof/json-rt-esnumerojson-ida`.
- **Hallazgo:** `EsNumeroJson` es una existencia de cortes. Con `prove! { (a : ℕ) × specs.Signo b.now a × specs.ParteEntera b.now a i }` donde se juntan los `if`, `auto` halló los testigos solo; quedó un único goal, el del `return`, que se contesta dando los cortes desde `known.prove-2`. Además, donde el proxy bloquea `bcr.bazel.build`, sirve el mismo registro en GitHub: `common --registry=https://raw.githubusercontent.com/bazelbuild/bazel-central-registry/main`, con el binario de Bazel de sus releases. La primera compilación tarda ~2 min y cada `.dev` siguiente, 1–3 s (en CI, ~1.5 min).
- **Acción:** Iterar `.dev` en local y usar CI para el veredicto. Partir una propiedad con existencias en un `prove!` por etapa. Al cerrar, romper el código a propósito y comprobar que la prueba lo rechaza.
- **¿Promover?:** No (1ª vez).

### L-017 — Una rama a la vez, con una sola base común con `main`
- **Contexto:** PR #4 y #5 se fusionaron en ramas apiladas, no en `main`, y hubo que llevarlos con el PR #6; B4a (`proof/json-rt-escalar`) se hizo ya con la regla.
- **Hallazgo:** Un PR cuya base es otra rama abierta se fusiona allí y no llega a `main`. Con una rama nueva desde `main` actualizado, `git merge-base --all origin/main HEAD` da un solo commit y el PR muestra solo su cambio.
- **Acción:** Una rama a la vez, creada desde `origin/main` recién traído. Antes de cada push, `git merge-base --all origin/main HEAD` debe dar un solo commit. PROGRESO, BACKLOG, METRICS y LESSONS se tocan desde una sola rama a la vez.
- **¿Promover?:** No (1ª vez).

### L-018 — `valor` debe decir también cuándo se permite `Some`
- **Contexto:** W6 (PR #21), `calcular_froude_circulo` en `hidraulica/src/lib.rt`.
- **Hallazgo:** al cambiar `tirante_mm >= diametro_mm` por `>` a propósito, `.dev` pasó: con el tubo lleno el código daba `Some(0)`, que cumple `EsFroudeCirculo`, y `fuera` solo habla de `None`.
- **Acción:** si un caso debe dar `None`, pon su condición dentro de `valor` (aquí `(1 ≤ tirante_mm) × (tirante_mm < diametro_mm)`), y prueba el error `>=` → `>` en cada límite.
- **¿Promover?:** No (1ª vez).

---

## Plantilla para nuevas lecciones

```markdown
### L-0XX — Título corto y accionable
- **Contexto:** archivo(s), commit o run URL.
- **Hallazgo:** qué ocurrió exactamente (sin adornos; ideal citar línea literal del error).
- **Acción:** regla concreta para la próxima vez.
- **¿Promover?:** No (1ª vez) / Sí → `AGENTS.md` o `check_harness.py` (≥ 2 repeticiones).
```
