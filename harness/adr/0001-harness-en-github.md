# ADR 0001 — Alojar el Harness en GitHub como sistema iterable

- **Estado:** Aceptado
- **Fecha:** 2026-12-23
- **Contexto:** Hasta ahora las reglas de trabajo del proyecto (`HARNESS v2` / `v2.1`) vivían en prompts o checklists fuera del repositorio. Esto generaba pérdida de contexto entre sesiones, desfase en `PROGRESO.md` y falta de memoria acumulada sobre errores específicos de Rattle `3237c14` y AnTT.
- **Decisión:**
  1. Versionar el protocolo directamente en `main` (`AGENTS.md`, `HARNESS.md` y `harness/`).
  2. Separar la memoria por responsabilidad única (`PROGRESO` = presente, `BACKLOG` = futuro, `LESSONS` = errores confirmados, `METRICS` = números reales, `ITERACIONES` = evolución del harness, `adr/` = decisiones).
  3. Añadir una compuerta **G0** independiente y rápida (`harness-guard.yml` + `check_harness.py`) sin modificar `rattle-verify.yml` hasta inspeccionar este último íntegro.
  4. Habilitar Issue Forms y PR Template nativos en `.github/` para que cada mejora al código o al propio harness siga un flujo trazable.
- **Consecuencias:**
  - *Positivas:* cualquier agente o colaborador arranca alineado en segundos; el harness mejora con evidencia (regla de 2 repeticiones + poda cada 5 iteraciones); `G0` protege contra regresiones en ~10 s.
  - *Costos / riesgos:* mantener archivos actualizados requiere disciplina al cerrar cada incremento; se mitiga con el PR template y `check_harness.py`.
- **Alternativa descartada:** guardar todo en un solo archivo gigante `HARNESS.md`. Se descartó porque mezcla estado efímero con reglas estables y dispara el consumo de contexto.
