# AGENTS.md — Contrato operativo para agentes y colaboradores

Este repositorio (`longma7532-hash/manning-mcp`) vive bajo **HARNESS v3.0** (`HARNESS.md`), un marco verificable e iterable diseñado para evolucionar con evidencia real.

## 1. Lectura obligatoria antes de editar

1. `PROGRESO.md` — estado actual verificado, commit base y bloqueos.
2. `harness/LESSONS.md` — lecciones aprendidas de Rattle `3237c14`, AnTT y CI (no repetir errores ya resueltos).
3. `harness/BACKLOG.md` — sprint activo y prioridades.
4. Solo los archivos del módulo que vas a tocar (`hidraulica/`, `json_rt/`, `servidor/` o `pruebas/`).

## 2. Reglas inquebrantables

- **Prohibido hacer trampa en pruebas formales:** nunca uses `proved = False`, `--unproved`, `axiom` ni `postulate` en código ni en `.antt`.
- **Prohibido debilitar contratos:** no aflojes `ensures` ni endurezcas `requires` solo para que compile; corrige la implementación, la invariante o el lema.
- **No adivines nombres del compilador:** copia nombres de goals, bucles (`loop-*`) y etiquetas directamente de la salida real de Rattle/AnTT.
- **Verdad ante todo:** distingue siempre entre compilación verificada en CI, prueba funcional y conjetura pendiente. No marques nada como cerrado sin compuerta verde (run URL, salida o test).
- **Cambios mínimos y atómicos:** no modifiques módulos ya cerrados (`hidraulica/` o `rattle-verify.yml`) salvo que el objetivo del sprint lo exija explícitamente.

## 3. Ciclo de cada iteración

1. Elegir **un** objetivo concreto de `harness/BACKLOG.md` o de un Issue abierto.
2. Trabajar en rama dedicada (`feat/`, `fix/`, `proof/` o `harness/`) cuando el cambio toque código verificado o CI.
3. Ejecutar la compuerta mínima correspondiente (`python3 harness/scripts/check_harness.py` siempre; `servidor_local.py` si cambia `servidor/` o `pruebas/`; `rattle-verify.yml` o `pruebas/probar.sh` cuando cambie código `.rt`/`.antt`/`.rs`).
4. Registrar el resultado real en `PROGRESO.md` y métricas en `harness/METRICS.md`.
5. Si apareció un fallo nuevo, fricción o truco confirmado, documentar `L-XXX` en `harness/LESSONS.md`.
6. Si un patrón se repitió ≥ 2 veces, proponer mejora al propio harness en `harness/ITERACIONES.md` o mediante un Issue con la plantilla **Mejora al Harness** (o ADR en `harness/adr/`).

## 4. Condiciones de parada

Detente y pide decisión humana si:
- Un mismo objetivo falla **3 intentos consecutivos** sin reducir goals ni aclarar el error.
- Cerrar un goal exige cambiar la especificación matemática pública (`specs/Lib.antt`).
- No existe salida real de CI/compilador para confirmar un nombre o comportamiento de Rattle.

## 5. Verificación local rápida (sin Bazel)

```bash
python3 harness/scripts/check_harness.py
python3 pruebas/modelo_referencia.py
python3 harness/scripts/servidor_local.py   # G3-local: requiere rustc; no es prueba formal
```
