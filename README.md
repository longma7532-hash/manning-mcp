# manning-mcp

Servidor MCP con un núcleo hidráulico **verificado en Rattle**. Le da a Claude herramientas para canales rectangulares y trapezoidales y para tubos circulares por Manning:

| Herramienta | Entra | Sale |
|---|---|---|
| `caudal_canal_rectangular` | base (m), tirante (m), pendiente (m/m), n | Q en m³/s y L/s |
| `tirante_normal_rectangular` | base (m), pendiente (m/m), n, Q (m³/s) | tirante normal en m, al milímetro |
| `caudal_canal_trapezoidal` | base (m), talud z (H:V), tirante (m), pendiente (m/m), n | Q en m³/s al mL/s, Froude y régimen |
| `tirante_normal_trapezoidal` | base (m), talud z, pendiente (m/m), n, Q (m³/s) | tirante normal en m, al milímetro, con su Froude |
| `caudal_conducto_circular` | diámetro (m), tirante (m), pendiente (m/m), n | Q en m³/s al mL/s, Froude, régimen y llenado y/D |
| `tirante_normal_circular` | diámetro (m), pendiente (m/m), n, Q (m³/s) | tirante normal en m, al milímetro (hasta el 93 % del diámetro), con su Froude y su y/D |

> Rattle es una vista previa de investigación de Anthropic, solo para Linux x86-64, sin auditoría de seguridad. Este proyecto sirve para aprender y para la tesis, no para firmar un expediente técnico.

## Estructura

```
manning-mcp/
├── MODULE.bazel              ruta a tu clon de anthropics/rattle
├── .bazelrc, .bazelversion   Bazel 9.3.1, como el repo de Rattle
├── hidraulica/               NÚCLEO VERIFICADO (Rattle puro, #![total])
│   ├── src/lib.rt            código + contratos
│   ├── specs/Lib.antt        definiciones matemáticas (qué es "el caudal correcto")
│   └── proofs/
│       ├── Invariants.antt   invariantes y medidas de las 3 bisecciones
│       └── Lib.antt          táctica por defecto y lemas pendientes
├── json_rt/                  NÚMEROS DEL JSON (Rattle puro, #![total]): validar, leer y escribir
├── servidor/                 CAPA MCP (dialecto Rust: probada segura, sin spec)
│   └── src/
│       ├── main.rt           bucle stdin → stdout (`#![dialect(Rust)]`)
│       ├── mcp.rs            initialize, tools/list, tools/call, ping
│       └── json.rs           JSON mínimo; los números los trata json_rt
└── pruebas/
    ├── sesion.jsonl          mensajes de un cliente MCP (el último, JSON roto a propósito)
    ├── respuestas_esperadas.jsonl
    ├── probar.sh             compila y compara
    └── modelo_referencia.py  mismo cálculo en Python + error contra Manning flotante
```

## Qué garantiza cada parte

**`hidraulica`** (todo `#![total]`: no entra en pánico y siempre termina):

- `raiz_cuadrada(x)` y `raiz_cubica(x)` devuelven la mayor raíz entera que no se pasa (`r² ≤ x < (r+1)²`).
- `caudal_rectangular` devuelve exactamente `⌊A·c·s / (10⁹·n)⌋` en L/s, con `c = ⌊∛(R²·10⁶)⌋` y `s = ⌊√(S·10⁶)⌋`. Además está probado que no desborda.
- `tirante_normal` devuelve el **menor** tirante en mm con `Q(y) ≥ objetivo` y `Q(y−1) < objetivo`. La prueba no necesita que Q crezca con y: basta la invariante de la bisección.
- `calcular_caudal` y `calcular_tirante` son las versiones sin precondición: revisan rangos y devuelven `None` si algo está fuera.
- `caudal_circulo` (Etapa 3) suma el tubo en franjas horizontales de 1 mm, sin π ni arcocoseno. Lo demostrado es que el código cumple esa suma de franjas (`EsCirculo`) y que no desborda; cuánto se parece al círculo real se **mide** con `pruebas/modelo_secciones.py`: con tirante desde el 5 % del diámetro y Q ≥ 1 L/s, el error medido contra Manning flotante es de cerca de 0.3 % como máximo (0.09 % desde D = 300 mm).
- `tirante_circulo` busca el menor tirante que da el caudal pedido solo hasta el 93 % del diámetro (más arriba el tubo casi se llena y el caudal deja de crecer), y `calcular_froude_circulo` da el Froude con el espejo de la suma de franjas; con el tubo lleno no hay Froude. Medido contra el círculo real, con tirante del 5 % al 93 % del diámetro, el error del Froude es de cerca de 0.9 % como máximo.

**`servidor`**: Rattle prueba que no tiene comportamiento indefinido, pero no que el JSON se interprete bien. Para compensar: la anidación está limitada a 32 niveles (un desborde de pila mataría el proceso) y no entra ningún float.

### Por qué enteros y no `f64`

En Rattle, cada operación con floats obliga a probar que el resultado no es NaN, y la táctica automática no sabe de floats. Con enteros de punto fijo (mm, ppm, diezmilésimas de n), las pruebas son aritmética común y `R^(2/3)` sale de una raíz cúbica entera exacta.

El costo es el truncado a 1 L/s. En 20 000 canales al azar, el peor error contra Manning flotante es **1.03 % para Q ≥ 50 L/s** (caso base: 482 L/s contra 482.67 L/s).

## Unidades internas

| Magnitud | Unidad entera | 1 unidad = |
|---|---|---|
| base, tirante, diámetro | mm | 0.001 m |
| talud z | milésimas | 0.001 |
| pendiente | ppm | 0.000001 m/m |
| n | diezmilésimas | 0.0001 |
| caudal rectangular | L/s | 0.001 m³/s |
| caudal trapezoidal y circular | mL/s | 0.000001 m³/s |

Rangos: base 0.001–20 m, talud z 0–10, diámetro 0.1–10 m, tirante 0–10 m (en el tubo, hasta el diámetro), S 0.000001–0.2, n 0.005–0.05.

## Cómo compilar

Necesitas Linux x86-64 (en Windows, WSL2) y Bazel 9.3.1 (o Bazelisk).

```bash
git clone https://github.com/anthropics/rattle.git    # al lado de este proyecto
cd rattle/rattle && ./bootstrap.sh                     # sigue su README
cd ../../manning-mcp
bazel run //hidraulica:hidraulica.dev                  # prueba rápida e incremental
bazel build //servidor                                 # verificación completa
./pruebas/probar.sh
```

La primera compilación con `.dev` va a imprimir **objetivos abiertos**: es lo normal en Rattle. El flujo es leer cada objetivo y los hechos que imprime, y cerrarlos uno por uno (ver abajo). No te dejes tentar por `proved = False`: así el núcleo pierde la garantía.

## Conectarlo a Claude

Con Claude Code (Linux o WSL):

```bash
claude mcp add manning -- /ruta/a/manning-mcp/bazel-bin/servidor/servidor
```

Luego pregunta, por ejemplo: *"¿Qué caudal lleva un canal rectangular de 1.2 m de base, 0.6 m de tirante, pendiente 0.002 y n = 0.014?"*

## Etapa 1 (completada)

Todos los objetivos abiertos de `hidraulica` están cerrados sin axiomas ni `proved = False`:

1. **Unicidad de raíces**: `sqrt-unique` y `cbrt-unique` probados (`EsRaizCuadrada` y `EsRaizCubica` determinan la raíz de forma única).
2. **Monotonicidad y cota del radio**: `cube-mono` cerrado con `mul-le-mul` y `radio2-bound` cerrado con `div-le_of_le-mul` (ambos de `native.Nat`).
3. **Arranque de bisección**: `caudal-zero` probado para `Q(0) = 0`.
4. **Verificación completa en CI**: `//hidraulica:hidraulica`, `//servidor:servidor` y las 8 respuestas de `pruebas/sesion.jsonl` pasan en GitHub Actions (`ubuntu-24.04`).

Rattle trae una Agent Skill (`skills/rattle/SKILL.md`) pensada para que Claude cierre estos objetivos contigo.

## Hoja de ruta

- **Etapa 2** (en curso): los números ya los valida, lee y escribe `json_rt`, con contratos probados y conectado al servidor. Falta pasar el resto de `json.rs` a Rattle puro (`analizar` devuelve el árbol que describe la gramática): que textos, listas y objetos se lean bien todavía no está demostrado. Es la idea 12 de la lluvia de ideas.
- **Etapa 3**: sección trapezoidal y circular, número de Froude (como `F²·10⁶`, para no sacar raíces innecesarias).
- **Etapa 4**: reportar en mL/s para bajar el error de truncado en caudales chicos.
- Conectar con la tesis de HCanales: comparar sus resultados contra este núcleo probado.

## Estado

Verificado de punta a punta en GitHub Actions (`ubuntu-24.04`, Bazel 9.3.1, Rattle fijado en `3237c14`) sin axiomas en el código ni en `build.log`:

- **`//hidraulica:hidraulica`** (`main`, commit `be76307`, run `50959110439`): `contracts`, `theorem` y `typing` aprobados (`51` acciones, `19` *cache hits*, `400.7 s`). Es el target por defecto en cada `push` en `.github/workflows/rattle-verify.yml`.
- **`//servidor:servidor`** (`main`, commit `84ddd94`, revalidado en `81971c8`): `Checking the verdict of //servidor:servidor` aprobado y binario `bazel-bin/servidor/servidor` compilado con `o3 = True` (`46` acciones, `19` *cache hits*). Se renombró `servidor/src/main.rs` a `main.rt` con `#![dialect(Rust)]` por los atributos `#[unconfined]` y `#[partial]`.
- **Pruebas funcionales MCP** (`main`, commit `81971c8`): `./bazel-bin/servidor/servidor < pruebas/sesion.jsonl` comparado con `diff -u` contra `pruebas/respuestas_esperadas.jsonl` → `OK: las 8 respuestas coinciden.`
