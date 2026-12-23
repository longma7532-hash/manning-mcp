## Resumen del cambio

- **Módulo / área:** `hidraulica` / `json_rt` / `servidor` / `pruebas` / `harness`
- **Issue relacionado:**

### Checklist de compuertas (HARNESS v3.0)

- [ ] `python3 harness/scripts/check_harness.py` en verde (G0).
- [ ] Cero `proved = False`, `--unproved`, `axiom` o `postulate` añadidos.
- [ ] No se debilitaron `ensures` ni se endurecieron `requires` para ocultar fallos.
- [ ] Si cambió `.rt` / `.antt` / `.rs`, se adjuntó run URL / salida real de `rattle-verify.yml` o `probar.sh`.
- [ ] `PROGRESO.md` y `harness/METRICS.md` reflejan el resultado real.

## Aprendizaje e iteración del harness

- [ ] ¿Surgió una lección nueva? (`L-XXX` añadida a `harness/LESSONS.md`, o no aplicó).
- [ ] ¿Este cambio detectó fricción en el harness que convenga ajustar en `HARNESS.md` / `harness/ITERACIONES.md`?

### Evidencia de verificación

```text
Pegar aquí run URL, resumen de build.log o salida de diff -u.
```
