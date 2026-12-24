# PROGRESO — manning-mcp (HARNESS v3.1)

## Estado actual (2026-12-24)

- **`main`:** `fc7dba5`. Fusionados los PR #2 a #14: B1–B4 de la Fase B cerrados.
- **Rama `feat/servidor-json-rt` (B5):** el servidor usa `json_rt` para validar, leer y escribir números, y `servidor/src/json.rs` ya no tiene copias de ese código.
  - Las 20 respuestas anteriores no cambian. Hay 9 casos nuevos (29 en total): textos `"2."`, `".5"` y con espacios, redondeo justo en la mitad y debajo, acarreo, exponente, negativo, dos puntos y el límite de `u64`. Sus respuestas se calcularon aparte y el servidor anterior ya las daba.
  - Código viejo contra `json_rt`: 9 034 773 comparaciones, 0 diferencias. 9 errores puestos a propósito, los 9 detectados por `servidor_local.py`.
- **Módulos:** `hidraulica` CERRADO; `json_rt` (números) CERRADO: `numero_valido` acepta exactamente los números de la RFC 8259, `escalar` redondea a la mitad hacia arriba o rechaza, `decimal` escribe el valor exacto.
- **Qué no está demostrado:** que `json.rs` lea bien textos, listas y objetos; ahí Rattle solo prueba que no hay comportamiento indefinido.
- **Etapa 3 (aprobada por Marko, 2026-12-24):** W1 fusionado (PR #16): `caudal_trapecio` en mL/s, probado contra `EsCaudalTrapecio`, y con talud 0 da exactamente el caudal rectangular.
- **W2 fusionado (PR #17):** `tirante_trapecio` da el menor tirante cuyo caudal llega al objetivo, o `None` si ni con 10 m se llega.
- **W3 fusionado (PR #18):** `froude` da el número de Froude en milésimas a partir del área, el espejo de agua y el radio; `calcular_froude_trapecio` lo aplica al trapecio.
- **W4 fusionado (PR #19):** el servidor ofrece `caudal_canal_trapezoidal` y `tirante_normal_trapezoidal`, con Froude y régimen; 37 respuestas en `pruebas/`, las 8 nuevas calculadas aparte con `modelo_secciones.py`.
- **W5 fusionado (PR #20):** `caudal_circulo` da el caudal de un tubo de 100 mm a 10 m, sumando franjas de 1 mm; probado contra la suma de franjas. Frente al círculo real, el error medido es de cerca de 0.3 % como máximo.
- **W6 fusionado (PR #21):** `tirante_circulo` (hasta el 93 % del diámetro) y `calcular_froude_circulo`, probados; el Froude difiere a lo más 0.86 % del círculo real.
- **W7 en la rama `feat/servidor-circular`:** el servidor ofrece `caudal_conducto_circular` y `tirante_normal_circular`; 51 respuestas en `pruebas/`, las 14 nuevas calculadas aparte con `modelo_secciones.py`, con los bordes de Froude 0.979, 0.980, 1.020 y 1.021.
- **Siguiente:** W8 (cierre y tabla para HCanales) en `harness/BACKLOG.md`, cuando W7 esté en `main`.


## Sesión 2026-12-23 (tarde) — Claude: G0 real, CLAUDE.md y G3-local (historial; todo fusionado)

- **Base:** `main` en `d0a3124`.
- **Fase B, `numero_valido`:** CERRADO en CI. `//json_rt:json_rt` verde en run `51254881201` (`d0a3124`, `556.6 s`, 51 acciones, 19 cache hits, sin axiomas en `build.log`). El `.dev` anterior (run `51253708442`) mostraba los goals de los 3 bucles sin respuesta (`L-011`).
- **G0 (`harness-guard.yml`):** estaba ROTO en `main`: el archivo tenía 1 byte y fallaba en cada push desde `88b7f26` (`L-010`). Corregido en la rama `harness/claude-md-g0`.
- **Hecho en la rama `harness/claude-md-g0`** (sin fusionar):
  - `harness-guard.yml` real (corre `check_harness.py` y `modelo_referencia.py`).
  - `check_harness.py`: exige `harness-guard.yml`, rechaza archivos solo con espacios y workflows sin `jobs:`.
  - `harness/scripts/servidor_local.py` (G3-local): 8/8 respuestas en Rust estándar (`L-012`).
  - `CLAUDE.md`, HARNESS v3.1.0.
- **Compuertas de esta rama:** G0 local ✅, G3-local ✅. Falta el run de `harness-guard.yml` en CI.
- **Rama `fix/mcp-protocolo-id`** (encima de la anterior, sin fusionar): `initialize` solo devuelve versiones que soportamos (`2025-06-18`, `2024-11-05`; `2025-03-26` no, porque obliga a recibir lotes: corregido en `f4d7c3c`); `id` que no es texto ni número, falta de `jsonrpc: "2.0"` o un lote → `-32600`. 10 casos nuevos en `pruebas/` (18 respuestas), dos de ellos contra Manning conocido: `b=2 m, y=1 m, S=0.0005, n=0.015` → `1877 L/s` (flotante `1878.18`, error `0.06 %`) y `yn = 1.001 m` para `1.878 m³/s` (flotante `0.99993 m`). G3-local ✅ 18/18; fuzz local 12 002 mensajes, 0 respuestas inválidas. G3 en CI ✅ (run `51354154359`, antes de `f4d7c3c`; se repite al empujar `harness/ci-por-carpeta`).
- **Rama `harness/ci-por-carpeta`** (encima de la anterior, sin fusionar): `rattle-verify.yml` con job `plan` que elige objetivos por carpeta cambiada (`harness/scripts/rattle_targets.py`) y job `verify` en matriz; manual sigue usando `inputs.target`. Docs/harness → no corre Rattle; `hidraulica/` → `hidraulica` + `servidor`; `json_rt/` → `json_rt`; `servidor/`/`pruebas/` → `servidor`; `MODULE.bazel` o el propio workflow → todo. Artefactos: `rattle-log-<objetivo>`. Autoprueba 11/11 y actionlint ✅; en Actions, el primer push (rama nueva) corrió los 3 objetivos en paralelo, verdes (run `51353959200`).
- **Push:** la Claude GitHub App ya está instalada en el repo; las 3 ramas están arriba como PR #2 → #3 → #4 (apilados, sin fusionar).
- **Fase B, contrato de `numero_valido`:** rama `proof/json-rt-termina-en-cifra` (encima de #4). `numero_valido` ahora asegura `TerminaEnCifra b.now`: lo que acepta no está vacío y termina en cifra. `.dev` sin goals abiertos al primer intento (run `51356713176`) y build completo verde (run `51357351494`, `608.7 s`, sin axiomas). Siguiente: paso 3 del plan en `BACKLOG.md` (invariante `Digitos` y el `↔` con `EsNumeroJson`).
- **CI de los PR:** `harness-guard` verde en las tres ramas (primer G0 verde desde `88b7f26`). G3 de `fix/mcp-protocolo-id`: run `51354154359`, `OK: las 18 respuestas coinciden.` con el binario de Rattle. Matriz de `harness/ci-por-carpeta`: run `51353959200`, los 3 objetivos verdes en paralelo.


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

1. ~~Confirmar el resultado de `//json_rt:json_rt`~~ → verde en run `51254881201` (ver sesión de la tarde).
2. ~~Completar Capa A de `json_rt` (etiquetas + `Invariants.antt`)~~ → hecho en `63fd6a1` y `d0a3124`.
3. ~~Corregir comentario `src/main.rs` → `src/main.rt`~~ → hecho en `8629b9e`.
4. Inspeccionar completo `.github/workflows/rattle-verify.yml` y añadir enrutamiento por carpeta modificada para evitar correr `400 s` de `hidraulica` al tocar solo `json_rt` o `harness/`.
5. Revisar `protocolVersion`, validación de `id` en `servidor/src/mcp.rs` y ampliar casos borde en `pruebas/sesion.jsonl`.

### Bloqueos / decisiones humanas pendientes

- Confirmar si deseas eliminar la rama ya fusionada `fase1-unproved`.
- Compartir el log/ZIP de `//json_rt:json_rt` (post `423c37f`) si hubo fallo en Actions para añadir la lección exacta `L-010` y cerrar los goals con nombres verificados.
