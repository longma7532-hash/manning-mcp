# METRICS — Salud y velocidad del ciclo de verificación

Registro factual de compuertas ejecutadas. Permite comprobar si cada mejora al harness realmente ahorra tiempo y mantiene cero deuda de axiomas.

| Fecha (UTC) | Commit | Target / Compuerta | Run / Evidencia | Tiempo | Acciones | Cache hits | Axiomas / `unproved` | Resultado | Notas |
|---|---|---|---|---:|---:|---:|---:|---|---|
| 2026-12-21 | Fase 0 | `tests/outside :program` (G0/setup) | `50736671236` | `459.388 s` (`9m 51s` job) | 59 | — | 0 | ✅ PASS (setup) | `push` falló luego por `inputs.target` vacío (`L-006`) |
| 2026-12-22 | `be76307` | `//hidraulica:hidraulica` (G2) | `50959110439` | `400.7 s` | 51 | 19 | 0 | ✅ PASS | `contracts`, `theorem` y `typing` cerrados |
| 2026-12-22 | `84ddd94` / `81971c8` | `//servidor:servidor` + `sesion.jsonl` (G3) | CI en `81971c8` | — | 46 | 19 | 0 | ✅ PASS | Binario `o3 = True`; 8/8 respuestas MCP idénticas |
| 2026-12-23 | `63fd6a1` | `//json_rt:json_rt.dev` (G1) | `51253708442` | `34.2 s` | 6 | — | 0 | ❌ FAIL (esperado) | Goals de `numero_valido` sin `Invariants.antt` (`L-011`) |
| 2026-12-23 | `d0a3124` | `//json_rt:json_rt` (G2) | `51254881201` | `556.6 s` | 51 | 19 | 0 | ✅ PASS | Capa A `numero_valido` cerrada solo con `auto` + invariantes |
| 2026-12-23 | `88b7f26`…`d0a3124` | `harness-guard.yml` (G0) | `51254794275` y anteriores | — | — | — | 0 | ❌ FAIL | Workflow vacío de 1 byte (`L-010`); corregido en rama `harness/claude-md-g0` |
| 2026-12-23 | `harness/claude-md-g0` | `check_harness.py` + G3-local (local) | `servidor_local.py` | `~8 s` | — | — | 0 | ✅ PASS (local) | 8/8 respuestas en Rust estándar; pendiente correr en CI |
| 2026-12-23 | PR #2, #3, #4 | `harness-guard.yml` (G0) | `51353958571`, `51353959191` y otros | `5–9 s` | — | — | 0 | ✅ PASS | Primer G0 verde desde `88b7f26`; incluye G3-local en el runner |
| 2026-12-23 | `fix/mcp-protocolo-id` (PR #3) | `//servidor:servidor` + 18 respuestas (G3) | `51354154359` | `432.7 s` | 46 | 19 | 0 | ✅ PASS | `OK: las 18 respuestas coinciden.` con el binario de Rattle |
| 2026-12-23 | `harness/ci-por-carpeta` (PR #4) | matriz `hidraulica` + `json_rt` + `servidor` | `51353959200` | `~8 min` en paralelo | — | — | 0 | ✅ PASS | Rama nueva → plan eligió los 3; antes eran ~21 min en serie |
| 2026-12-23 | `harness/ci-por-carpeta` (PR #4) | push solo de docs | `51356277210` | `5 s` | — | — | 0 | ✅ PASS | `plan` → `[]`, `verify` omitido |
| 2026-12-23 | `proof/json-rt-termina-en-cifra` | `//json_rt:json_rt.dev` (G1) | `51356713176` | `31.6 s` | 6 | — | 0 | ✅ PASS | `json_rt passes its trial`: sin goals abiertos en el 1er intento |
| 2026-12-23 | `proof/json-rt-termina-en-cifra` | `//json_rt:json_rt` (G2) | `51357351494` | `608.7 s` | 51 | 19 | 0 | ✅ PASS | `numero_valido` asegura `TerminaEnCifra` |
| 2026-12-23 | `harness/cache-rattle` | matriz de los 3, caché vieja | `51402610645` | jobs: `10m41s` servidor, `6m48s` json_rt, `9m00s` hidraulica | 46–51 | 19 | 0 | ✅ PASS | Guardó la caché `completa` (~2.2 GB) |
| 2026-12-23 | `harness/cache-rattle` | los 3, caché completa | `51404919370`, `51404925518`, `51404930316` | jobs: `1m49s` servidor, `1m41s` json_rt, `1m19s` hidraulica | — | 47–53 | 0 | ✅ PASS | `json_rt` sí verificó su código; en los otros dos también salió de la caché |

## Indicadores objetivo del Harness

- **Axiomas / `proved = False` / `--unproved` en `main`:** siempre `0`.
- **Tiempo de retroalimentación G0 (higiene + regresión matemática):** `< 30 s`.
- **Tiempo promedio de iteración sobre `json_rt`:** `< 120 s` una vez enrutado `rattle-verify.yml`.
- **Poda del harness:** cada `5` iteraciones o al cerrar cada etapa.

## Fase B — `EsNumeroJson`

| Fecha (UTC) | Rama | Target / Compuerta | Run | Tiempo | Acciones | Cache hits | Axiomas | Resultado | Notas |
|---|---|---|---|---:|---:|---:|---:|---|---|
| 2026-12-23 | `proof/json-rt-esnumerojson-spec` | `//json_rt:json_rt.dev` (G1) | `51465350603` | — | — | — | 0 | ✅ PASS | B1: specs nuevas sin goals |
| 2026-12-23 | `proof/json-rt-esnumerojson-spec` | `//json_rt:json_rt` (G2) | `51465695250` | `35.8 s` | 23 | 47 | 0 | ✅ PASS | B1: `EsNumeroJson` tipa; caché completa |
| 2026-12-23 | `proof/json-rt-esnumerojson-ida` | `//json_rt:json_rt.dev` (G1, local) | — | `2.6 s` | — | — | 0 | ✅ PASS | B2: `result ≡ true → EsNumeroJson`; 6 errores puestos a propósito en el código, los 6 rechazados |
| 2026-12-23 | `proof/json-rt-esnumerojson-equiv` | `//json_rt:json_rt.dev` (G1, local) | — | `1.8 s` | — | — | 0 | ✅ PASS | B3: `↔` completo; 11 errores puestos a propósito en el código, los 11 rechazados |
| 2026-12-24 | `proof/json-rt-escalar` | `//json_rt:json_rt.dev` (G1, local) | — | `2.5 s` | — | — | 0 | ✅ PASS | B4a: `escalar` con `valor` y `rechazo`; 9 errores puestos a propósito en el código, los 9 rechazados |
| 2026-12-24 | `proof/json-rt-escalar` | `//json_rt:json_rt` (G2, local) | — | `5 min 55 s` | — | — | 0 | ✅ PASS | B4a: build completo en local, sin caché previa |
| 2026-12-24 | `proof/json-rt-decimal` | `//json_rt:json_rt.dev` (G1, local) | — | `2.5 s` | — | — | 0 | ✅ PASS | B4b: `decimal` con su contrato; 12 errores puestos a propósito en el código, los 12 rechazados |
| 2026-12-24 | `proof/json-rt-decimal` | `//json_rt:json_rt` (G2, local) | — | `19.9 s` | 9 | 42 | 0 | ✅ PASS | B4b: build completo en local |
| 2026-12-24 | `feat/servidor-json-rt` | `servidor_local.py` (G3-local) | — | — | — | — | 0 | ✅ PASS | B5: 29/29 respuestas con `json_rt` enlazado; código viejo contra nuevo, 9 034 773 comparaciones y 0 diferencias; 9 errores puestos a propósito, los 9 detectados |
| 2026-12-24 | `proof/hidraulica-caudal-trapecio` | `//hidraulica:hidraulica.dev` (G1, local) | — | — | — | — | 0 | ✅ PASS | W1: caudal trapezoidal y teorema z = 0; 5 errores puestos a propósito en el código, los 5 rechazados |
| 2026-12-24 | `proof/hidraulica-caudal-trapecio` | `//hidraulica:hidraulica` (G2, local) | — | `17.3 s` | — | — | 0 | ✅ PASS | W1: build completo en local |
| 2026-12-24 | `proof/hidraulica-tirante-trapecio` | `//hidraulica:hidraulica.dev` (G1, local) | — | — | — | — | 0 | ✅ PASS | W2: tirante trapezoidal; 5 errores puestos a propósito en el código, los 5 rechazados |
| 2026-12-24 | `proof/hidraulica-froude-trapecio` | `//hidraulica:hidraulica.dev` (G1, local) | — | — | — | — | 0 | ✅ PASS | W3: Froude trapezoidal; 5 errores puestos a propósito en el código, los 5 rechazados |
| 2026-12-24 | `feat/servidor-trapecio` | `servidor_local.py` (G3-local) | — | — | — | — | 0 | ✅ PASS | W4: 37/37 respuestas; de las 29 anteriores solo cambia la id 2 (`tools/list`); 5 errores puestos a propósito en `mcp.rs`, los 5 detectados |
| 2026-12-24 | `proof/hidraulica-circulo` | `hidraulica.dev` + `bazel build //hidraulica` (local) | — | — | — | — | 0 | ✅ PASS | W5: 6 goals respondidos (3 cotas de raíces en la franja, cota de R, desborde y cast del caudal); 5 errores puestos a propósito, los 5 rechazados por un goal; modelo: 0.26 % frente al círculo real |
| 2026-12-24 | `proof/hidraulica-tirante-circulo` | `hidraulica.dev` + `bazel build //hidraulica` (local) | — | — | — | — | 0 | ✅ PASS | W6: 7 goals respondidos y `circulo-unique` por inducción, al primer intento; 6 errores puestos a propósito, los 6 rechazados por un goal; tirante con D = 10 m en 11 ms; Froude 0.86 % frente al círculo real |
| 2026-12-24 | `proof/hidraulica-tirante-circulo` | `//hidraulica:hidraulica.dev` (G1, local) | — | — | — | — | 0 | ✅ PASS | W6, revisión: `valor` del Froude exige 1 ≤ tirante < D (L-018); antes, aceptar el tubo lleno no se detectaba y ahora sí; 7 700 casos iguales a un modelo aparte |
| 2026-12-24 | `feat/servidor-circular` | `servidor_local.py` (G3-local) | — | — | — | — | 0 | ✅ PASS | W7: 51/51 respuestas; de las 37 anteriores solo cambia la id 2 (`tools/list`); 4 800 consultas al azar iguales a un modelo aparte; 8 errores puestos a propósito en `mcp.rs`, los 8 detectados |
