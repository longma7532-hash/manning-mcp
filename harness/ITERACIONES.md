# ITERACIONES — Evolución del propio Harness

Este archivo registra **cómo mejora el harness con el uso real** (meta-iteraciones).

## v2.0 (2026-12-21) — Base inicial fuera del repo

- **Qué funcionó:** bitácora `PROGRESO.md`, guardrail anti-axiomas en `rattle-verify.yml` y binario reproducible fijado en `3237c14`.
- **Fricciones detectadas:**
  - Las instrucciones del harness vivían fuera de GitHub (dependían de pegarlas en cada chat).
  - `PROGRESO.md` quedó desfasado en Fase 0 mientras `main` avanzaba hasta `423c37f`.
  - No existía un registro único de lecciones técnicas (`L-XXX`) ni una compuerta rápida separada de `400 s`.

## v2.1 (2026-12-23) — Checklist de Sprint `json_rt`

- **Qué se definió:** separación en Fase A (Verdad y memoria), Fase B (`json_rt` Capa A) y Fase C (Integración y CI).
- **Fricción detectada:** seguía viviendo como checklist efímero de una conversación en vez de artefacto versionado y reutilizable en GitHub.

## v3.0.0 (2026-12-23) — Harness nativo e iterable en GitHub

- **Cambio:** migración completa a archivos versionados (`AGENTS.md`, `HARNESS.md`, `harness/*`), formularios nativos de Issues, plantilla de PR, script `check_harness.py` y workflow rápido `.github/workflows/harness-guard.yml`.
- **Por qué (ver ADR):** `harness/adr/0001-harness-en-github.md`.
- **Métrica esperada:**
  - Retomar una sesión nueva sin repetir contexto manual.
  - Retroalimentación G0 en segundos antes de gastar `400 s` en Rattle.
  - Cero drift de documentación y captura sistemática de lecciones (`L-XXX`).
- **Próxima revisión (v3.1.0):** al cerrar `//json_rt:json_rt` Capa A y enrutar `rattle-verify.yml` por ruta modificada.

## v3.1.0 (2026-12-23) — G0 real, G3-local y CLAUDE.md
- **Disparador:** `harness-guard.yml` llevaba 9 runs en rojo sin que nadie lo notara (`L-010`), y cada cambio del servidor costaba ~10 min de CI para saber si el diff de respuestas seguía igual.
- **Cambio en el harness:** workflow G0 real; `check_harness.py` rechaza workflows vacíos o sin `jobs:`; nueva compuerta G3-local (`harness/scripts/servidor_local.py`); `CLAUDE.md` que importa `AGENTS.md`.
- **Evidencia:** rama `harness/claude-md-g0` (G0 y G3-local en verde en local; falta el primer run en CI).
- **Impacto esperado / medido:** G3-local ~8 s frente a ~10 min de G3 para iterar el servidor; G0 vuelve a servir como alarma.

---

## Plantilla para registrar la siguiente iteración (`v3.x`)

```markdown
## v3.X.Y (YYYY-MM-DD) — Título del ajuste
- **Disparador:** qué fricción real o repetición (≥ 2 veces) motivó el cambio.
- **Cambio en el harness:** archivos actualizados / reglas añadidas o podadas / chequeo nuevo.
- **Evidencia:** Issue, PR, commit o run URL.
- **Impacto esperado / medido:** tiempo ahorrado, errores evitados o pasos eliminados.
```
