# manning-mcp

Servidor MCP con un núcleo hidráulico **verificado en Rattle**. Le da a Claude dos herramientas para canales rectangulares por Manning:

| Herramienta | Entra | Sale |
|---|---|---|
| `caudal_canal_rectangular` | base (m), tirante (m), pendiente (m/m), n | Q en m³/s y L/s |
| `tirante_normal_rectangular` | base (m), pendiente (m/m), n, Q (m³/s) | tirante normal en m, al milímetro |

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
├── servidor/                 CAPA MCP (dialecto Rust: probada segura, sin spec)
│   └── src/
│       ├── main.rs           bucle stdin → stdout
│       ├── mcp.rs            initialize, tools/list, tools/call, ping
│       └── json.rs           JSON mínimo, números → enteros de punto fijo
└── pruebas/
    ├── sesion.jsonl          8 mensajes de un cliente MCP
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

**`servidor`**: Rattle prueba que no tiene comportamiento indefinido, pero no que el JSON se interprete bien. Para compensar: la anidación está limitada a 32 niveles (un desborde de pila mataría el proceso) y no entra ningún float.

### Por qué enteros y no `f64`

En Rattle, cada operación con floats obliga a probar que el resultado no es NaN, y la táctica automática no sabe de floats. Con enteros de punto fijo (mm, ppm, diezmilésimas de n), las pruebas son aritmética común y `R^(2/3)` sale de una raíz cúbica entera exacta.

El costo es el truncado a 1 L/s. En 20 000 canales al azar, el peor error contra Manning flotante es **1.03 % para Q ≥ 50 L/s** (caso base: 482 L/s contra 482.67 L/s).

## Unidades internas

| Magnitud | Unidad entera | 1 unidad = |
|---|---|---|
| base, tirante | mm | 0.001 m |
| pendiente | ppm | 0.000001 m/m |
| n | diezmilésimas | 0.0001 |
| caudal | L/s | 0.001 m³/s |

Rangos: base 0.001–20 m, tirante 0–10 m, S 0.000001–0.2, n 0.005–0.05.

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

## Qué falta probar (etapa 1)

1. **Unicidad de raíces**: `EsRaizCuadrada x r → EsRaizCuadrada x r' → r ≡ r'`, y lo mismo para la cúbica. Con eso `EsCaudal` es una función y la invariante de `tirante_normal` pasa de una vuelta a la siguiente.
2. **Cota del radio**: `(by)²·10⁶ / (b+2y)² ≤ y²·10⁶ ≤ 10¹⁴`, para el `prove!` de `caudal_rectangular`.
3. **Q(0) = 0**, para arrancar la bisección del tirante.
4. Revisar los nombres que genera el compilador (`loop-bajo`, `raiz_cuadrada-given`, etc.): si alguno difiere, copiarlo de la salida.

Rattle trae una Agent Skill (`skills/rattle/SKILL.md`) pensada para que Claude cierre estos objetivos contigo.

## Hoja de ruta

- **Etapa 2**: pasar `json.rs` a Rattle puro con contrato (`analizar` devuelve el árbol que describe la gramática). Es la idea 12 de la lluvia de ideas.
- **Etapa 3**: sección trapezoidal y circular, número de Froude (como `F²·10⁶`, para no sacar raíces innecesarias).
- **Etapa 4**: reportar en mL/s para bajar el error de truncado en caudales chicos.
- Conectar con la tesis de HCanales: comparar sus resultados contra este núcleo probado.

## Estado

Escrito contra el repo de Rattle del 17 de diciembre de 2026. **Todavía no se compiló con Rattle.** Lo que sí se probó: una copia en Rust estándar del mismo código compila sin avisos, la sesión de prueba da las respuestas de `respuestas_esperadas.jsonl`, y 12 000 mensajes mal formados recibieron todos una respuesta JSON válida, sin una sola caída.
