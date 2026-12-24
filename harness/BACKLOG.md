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
- [x] Definir `EsNumeroJson` y `ensures` en `numero_valido`; luego portar `escalar()` y `decimal()` con contrato de redondeo.
  - Plan aprobado por Marko (2026-12-23), un PR por paso con base `main`:
    - [x] B0. `ensures` débil: `result ≡ true → specs.TerminaEnCifra b.now`. Fusionado (PR #5 vía #6).
    - [x] B1. `json_rt/specs/Lib.antt`: `ByteEs`, `Digitos`, `Signo`, `ParteEntera`, `ParteFrac`, `ParteExp` y `EsNumeroJson` (cortes `a ≤ b ≤ c ≤ length xs`), sin cambiar definiciones existentes. `pruebas/modelo_numero_json.py`: coincide con `numero_valido` y la RFC 8259 en 5 380 840 cadenas de hasta 7 bytes. G2 verde (run `51465695250`). Rama `proof/json-rt-esnumerojson-spec`.
    - [x] B2. `ensures gramatica`: `result ≡ true → specs.EsNumeroJson b.now` (se conserva `TerminaEnCifra`). Los tres bucles recuerdan que todo `[i-initial, i)` son cifras; dos `prove!` en el código fijan los cortes y `proofs/Lib.antt` agrega el exponente. Rama `proof/json-rt-esnumerojson-ida`.
    - [x] B3. `ensures gramatica` sube a `(result ≡ true) ↔ specs.EsNumeroJson b.now`. Dos `prove!` más dicen que cualquier otra lectura de `b` como número tiene los mismos cortes. Rama `proof/json-rt-esnumerojson-equiv`.
    - [x] B4. Portar `escalar()` y `decimal()` a `json_rt` con contrato de redondeo.
        - [x] B4a. `escalar` con `ensures valor` y `ensures rechazo` (`Escalado`, redondeo a la mitad hacia arriba); modelo `pruebas/modelo_escalar.py` en harness-guard.
        - [x] B4b. `decimal` con su contrato (`EsDecimal`, `Numerador`, largo exacto, `SinCerosIzquierda`); modelo `pruebas/modelo_decimal.py` en harness-guard.
    - [x] B5. `//json_rt` enlazado en `servidor/BUILD.bazel`; `json.rs` ya no tiene copias de `es_cifra*`, `numero_valido`, `escalar` ni `decimal`. `rattle_targets.py` verifica también `//servidor:servidor` ante cambios en `json_rt/`, `servidor_local.py` compila `json_rt` y hay 9 casos nuevos en `pruebas/` (29 respuestas). Rama `feat/servidor-json-rt`.
- [ ] Resto de `json.rs` (textos, listas, objetos: `analizar`) en Rattle puro con contrato. Sin plan todavía; lo decide Marko.

## Fase E — Etapa 3: trapecio, círculo y Froude

Plan aprobado por Marko (2026-12-24), un PR por paso con base `main`; lo nuevo da el caudal en mL/s.

- [x] W1. `caudal_trapecio` y `calcular_caudal_trapecio` (`EsCaudalTrapecio`, cláusulas `valor` y `fuera`); teorema de control `trapecio-z0-rectangular` (con z = 0, mL/s ÷ 1000 = caudal rectangular). Modelo `pruebas/modelo_secciones.py` en harness-guard. Rama `proof/hidraulica-caudal-trapecio` (PR #16).
- [x] W2. `tirante_trapecio` y `calcular_tirante_trapecio` (`EsTiranteTrapecio`, cláusulas `valor` y `sin_solucion`), misma bisección que `tirante_normal`. Rama `proof/hidraulica-tirante-trapecio` (PR #17).
- [x] W3. `froude` (común a toda sección: `EsFroude`) y `calcular_froude_trapecio` (`EsFroudeTrapecio`, cláusulas `valor` y `fuera`, con 1 ≤ tirante). Rama `proof/hidraulica-froude-trapecio` (PR #18).
- [x] W4. Herramientas `caudal_canal_trapezoidal` y `tirante_normal_trapezoidal` al final de `tools/list` (Q con 6 decimales, Froude con 3 y régimen). `sesion.jsonl` id 13 usa ahora `caudal_canal_parabolico` como herramienta desconocida. 8 casos nuevos (37 respuestas); de las 29 anteriores solo cambia la id 2. Rama `feat/servidor-trapecio` (PR #19).
- [x] W5. `seccion_circulo` suma franjas de 1 mm (área, perímetro y espejo) y `caudal_circulo` / `calcular_caudal_circulo` dan el caudal en mL/s, probados contra `EsCirculo` y `EsCaudalCirculo`; con tirante 0 da 0 sin dividir. Diámetro 100 mm a 10 m. Rama `proof/hidraulica-circulo` (PR #20).
- [x] W6. `tirante_circulo` / `calcular_tirante_circulo` (bisección hasta el 93 % de D) y `calcular_froude_circulo` (1 ≤ y < D), probados contra `EsTiranteCirculo` y `EsFroudeCirculo`; `circulo-unique` por inducción en el tirante. Tarda 11 ms con D = 10 m. Rama `proof/hidraulica-tirante-circulo` (PR #21).
- [x] W7. Herramientas `caudal_conducto_circular` y `tirante_normal_circular` al final de `tools/list` (con y/D en % y "Sin Froude (tubo lleno)"). 14 casos nuevos (51 respuestas), entre ellos Froude 0.979, 0.980, 1.020 y 1.021, pedidos por Marko; de las 37 anteriores solo cambia la id 2. `CLAUDE.md` lista las seis herramientas. Rama `feat/servidor-circular`.
- [ ] W8. Cierre y tabla para HCanales.

## Fase C — Integración MCP y CI

- [x] Inspeccionar completo `.github/workflows/rattle-verify.yml` y enrutar el target por carpeta modificada: job `plan` + matriz con `harness/scripts/rattle_targets.py` (rama `harness/ci-por-carpeta`; autoprueba 11/11, actionlint ✅). El guardrail anti-axiomas ahora cubre también `json_rt/`.
- [x] Push solo de docs no lanza `verify` (run `51356277210`: `plan` 5 s, `verify` omitido).
- [x] Un push en `json_rt/` lanza solo `//json_rt:json_rt` (run `51402240090`, verde).
- [x] Enlazar `//json_rt` en `servidor/BUILD.bazel` y migrar los números de `servidor/src/json.rs` (B5).
- [x] Revisar negociación de `protocolVersion` y tipo/validación de `id` en `servidor/src/mcp.rs`; añadir casos de borde (rama `fix/mcp-protocolo-id`, 18 respuestas, G3-local ✅).
- [x] Correr G3 en CI (`target=//servidor:servidor`) sobre `fix/mcp-protocolo-id`: run `51354154359`, 18/18.
- [x] Herramienta desconocida o `tools/call` sin `name` → error JSON-RPC `-32602` (decidido por Marko; rama `fix/correcciones-32602`, 20 respuestas).

## Fase D — Meta-mejoras del Harness (iteración continua)

- [ ] Automatizar en `harness/scripts/check_harness.py` la validación de comentarios obsoletos (ej. referencias a `main.rs`) cuando deje de aparecer la mención histórica.
- [ ] Revisar `harness/LESSONS.md` y `AGENTS.md` al cerrar la Fase B para aplicar la regla de poda (promover patrones repetidos ≥ 2 veces y retirar ruido).
- [ ] Evaluar script opcional en CI que extraiga y resuma automáticamente la sección de goals abiertos de `build.log` en `$GITHUB_STEP_SUMMARY`.
