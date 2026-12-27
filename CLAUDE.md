# CLAUDE.md — manning-mcp

Guía para cualquier sesión de Claude (Claude Code, Claude Duet u otra) que trabaje en este repositorio.
El contrato operativo completo está en `AGENTS.md` y el protocolo en `HARNESS.md`; este archivo los
resume y añade lo práctico (comandos verificados, qué se puede probar sin Rattle). Si algo aquí
contradice a `AGENTS.md`, manda `AGENTS.md`.

@AGENTS.md

## Qué es

Servidor MCP (stdio, JSON-RPC 2.0) con seis herramientas por Manning, un caudal y un tirante normal por sección:

- Rectangular: `caudal_canal_rectangular` y `tirante_normal_rectangular` (caudal al L/s).
- Trapezoidal: `caudal_canal_trapezoidal` y `tirante_normal_trapezoidal` (al mL/s, con Froude y régimen).
- Tubo circular: `caudal_conducto_circular` y `tirante_normal_circular` (al mL/s, con Froude, régimen y
  llenado y/D; el tirante se busca hasta el 93 % del diámetro).

El cálculo vive en un núcleo **verificado
formalmente con Rattle** (`#![total]`, contratos `requires`/`ensures` probados en AnTT). Todo es
aritmética entera de punto fijo: mm, ppm, diezmilésimas de n, L/s o mL/s. No entra ningún `f64`.

Es un proyecto para aprender y para la tesis (comparar contra HCanales/Mcanales), no para firmar
expedientes. Dueño del repo: `longma7532-hash`; colaborador: Marko.

## Mapa del código

| Ruta | Qué es | Garantía |
|---|---|---|
| `hidraulica/src/lib.rt` | Núcleo: raíces enteras, `caudal_rectangular`, `tirante_normal`, `calcular_*` | Rattle puro, contratos probados (Etapa 1 CERRADA) |
| `hidraulica/specs/Lib.antt` | Definiciones matemáticas públicas (`EsCaudal`, `EsTiranteNormal`, ...) | **No cambiar** sin decisión humana (`AGENTS.md` §4) |
| `hidraulica/proofs/` | Invariantes de bisección y lemas | Cerrado |
| `json_rt/` | Números del JSON: `numero_valido`, `escalar`, `decimal`, `es_cifra*`; lo enlaza el servidor | Rattle puro, contratos probados |
| `servidor/src/main.rt` | Bucle stdin→stdout, `#![dialect(Rust)]`, `#[unconfined] #[partial]` | Sin UB (Rattle), sin spec |
| `servidor/src/mcp.rs`, `json.rs` | Protocolo MCP y JSON mínimo (los números, en `json_rt`) | Sin UB; correctitud por pruebas de sesión |
| `pruebas/sesion.jsonl` → `respuestas_esperadas.jsonl` | Sesión MCP de referencia (la última línea es JSON roto a propósito) | Diff exacto en G3 |
| `pruebas/modelo_referencia.py` | Mismo cálculo en Python + error contra Manning flotante | Línea base matemática |
| `harness/` | Memoria del proyecto: BACKLOG, LESSONS, METRICS, ITERACIONES, ADR, scripts | — |

## Comandos verificados

Rápidos, sin Rattle ni Bazel (corren en cualquier máquina con Python 3 y Rust estable):

```bash
python3 harness/scripts/check_harness.py     # G0: estructura, cero axiomas/unproved, JSONL
python3 pruebas/modelo_referencia.py         # línea base: 482 L/s, yn = 500 mm, error ≤ 1.031 %
python3 harness/scripts/servidor_local.py    # G3-local: servidor en Rust estándar vs respuestas_esperadas
python3 pruebas/modelo_numero_json.py        # EsNumeroJson (spec) = numero_valido = RFC 8259, hasta 6 bytes
```

`servidor_local.py` traduce `hidraulica/src/lib.rt`, `json_rt/src/lib.rt` y `servidor/` a Rust estándar (quita contratos,
`prove!` y atributos de Rattle), compila con `rustc` y compara la sesión de prueba. **No prueba
nada formal**: sirve para iterar en `servidor/` y en los casos de `pruebas/` en segundos. La
verdad final sigue siendo G2/G3 en CI.

Con Rattle (Linux x86-64, Bazel 9.3.1, Rattle fijado en `3237c14`; compilar Rattle desde fuente
toma 4–6 h con 12 núcleos y 32 GiB, así que en la práctica se usa CI):

```bash
bazel run //hidraulica:hidraulica.dev        # G1: goals abiertos, iterar pruebas
bazel build //hidraulica:hidraulica          # G2 (~1.5 min en CI con caché)
bazel build //json_rt:json_rt                # G2 (~1.5 min en CI con caché)
bazel build //servidor && ./pruebas/probar.sh   # G3: binario + diff contra respuestas_esperadas.jsonl
```

En GitHub Actions: `rattle-verify.yml` (manual con `workflow_dispatch` y entrada `target`; en cada
push verifica solo lo que cambió —el push en `main`, la rama completa contra `main` en las demás—, según `harness/scripts/rattle_targets.py`) y
`harness-guard.yml` (G0, en cada push y PR). El log de cada objetivo queda como artefacto
`rattle-log-<objetivo>`.

## Fases y estado

La fuente de verdad del estado es `PROGRESO.md`; las tareas, `harness/BACKLOG.md`. Resumen:

- **Fase 0** (entorno, binario, CI): cerrada.
- **Etapa 1** `hidraulica`: cerrada sin axiomas.
- **Servidor MCP** `//servidor:servidor`: verificado; todas las respuestas de `pruebas/` coinciden.
- **Fase A** (verdad, memoria, higiene del harness) → **Fase B** (`json_rt` Capa A: `numero_valido`
  verificado, luego `EsNumeroJson` + `escalar`/`decimal` con contrato) → **Fase C** (integración
  MCP, CI por carpeta, casos borde) → **Fase D** (meta-mejoras del harness).
- Hoja de ruta posterior (README): Etapa 3 trapezoidal/circular + Froude, Etapa 4 mL/s.

## Cómo trabajar aquí

1. Lee `PROGRESO.md`, `harness/LESSONS.md` y `harness/BACKLOG.md` antes de editar.
2. Un objetivo por iteración, en rama `feat/`, `fix/`, `proof/` o `harness/`, con PR contra `main`.
   No reescribas la historia de `main`.
3. Compuertas: G0 siempre; G3-local si tocas `servidor/`, `json_rt/` o `pruebas/`; G1/G2 en CI si tocas `.rt`
   o `.antt`; G3 en CI antes de dar por cerrado un cambio del servidor.
4. Registra el resultado real (run ID, tiempo, acciones) en `PROGRESO.md` y `harness/METRICS.md`;
   cualquier fallo nuevo es una lección `L-XXX` en `harness/LESSONS.md`.
5. Nunca `proved = False`, `--unproved`, `axiom` ni `postulate`; nunca debilites un `ensures`.
6. Los nombres de goals (`loop-*`, `known.*`, `*-goal`) se copian de la salida real de Rattle
   (artefacto `rattle-log` del run), no se adivinan.
7. Cualquier cambio en `respuestas_esperadas.jsonl` debe venir de una decisión explícita sobre el
   comportamiento, nunca de copiar la salida nueva para que el diff pase.

## Convenciones

- Código, comentarios, commits y docs en español. Commits con prefijo de módulo:
  `json_rt: ...`, `servidor: ...`, `harness: ...`, `proof(hidraulica): ...`.
- Rattle puro: funciones libres pequeñas con su propio `ensures` (L-004); predicados sobre slices
  con `length`/`get_elem?` sobre `b.now` (L-005); `default_tactic` arriba en `proofs/Lib.antt` (L-001).
- Servidor: solo construcciones de Rust que ya compilan en el dialecto (match sobre `&str`,
  `String`, `Vec`, `Option`); nada de floats, recursión acotada por `PROFUNDIDAD_MAX`.
- La salida de herramientas MCP usa ASCII sin tildes en los textos de resultado (así están las
  respuestas esperadas); los mensajes de error JSON-RPC sí llevan tildes.
