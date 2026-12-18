# Panel y tablas

## Qué resuelve

Que quien administra vea de un vistazo **qué importa hoy** (un número, una
tendencia, lo que está mal) y llegue al detalle en una tabla que se filtra,
ordena y recorre sin perderse.

| Variante | Cuándo |
|---|---|
| Fila de indicadores + gráfica + tablas con pestañas | Panel de resumen: pocas métricas que se miran a diario |
| Resumen encima de una tabla con filtros y vistas guardadas | Operación: pedidos, pagos, inscripciones; filtros que se repiten |
| Barra lateral agrupada por secciones | Más de ~6 destinos en el admin |
| Tabla con proporción dentro de la fila | Listas «top N» donde importa el peso relativo |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Plausible, panel público](https://plausible.io/plausible.io) | sobrio | Indicadores + gráfica + tablas con pestañas | Seis indicadores con su variación en %, una gráfica de área, y tablas con una barra de fondo en cada fila que muestra la proporción; pestañas dentro de cada tarjeta en vez de más tablas | directo | 2026-12-18 |
| [Umami, panel compartido](https://cloud.umami.is/analytics/eu/share/LGazGOecbDtaIwDr/umami.is) | sobrio | Barra lateral por secciones | Menú lateral agrupado por intención (tráfico, comportamiento, crecimiento), variación en una pastilla con color **y** flecha, selector de rango con flechas | directo | 2026-12-18 |
| [Mercury, demo](https://demo.mercury.com/transactions) | sobrio | Resumen sobre la tabla, filtros y vistas guardadas | El total que importa encima de la tabla (entradas, salidas, neto), chips de filtro, exportar, vistas guardadas y filas esqueleto con las columnas reales mientras carga | directo | 2026-12-18 |
| [Simple Analytics, panel público](https://dashboard.simpleanalytics.com/simpleanalytics.com) | cálido | Panel con color de marca | Franja superior de color, cifras grandes con tipografía con carácter y anotaciones de eventos sobre la gráfica: un admin con personalidad que sigue siendo legible | directo | 2026-12-18 |
| [Linear](https://linear.app/) | expresivo | Producto en tema oscuro | Jerarquía por contraste y peso tipográfico en vez de bordes, chips de estado y prioridad compactos, barra lateral densa (es la vista de producto de su portada, no la app en vivo) | directo | 2026-12-18 |

## Antipatrones

- **Demasiado plano**: tarjetas blancas sobre fondo blanco con borde gris de 1
  px y todas las cifras con el mismo peso; ningún dato protagonista ni un
  color de estado.
- Spinner a pantalla completa en vez de filas esqueleto: la tabla salta al
  llegar los datos (`docs/16` §3).
- Más de 5 acciones visibles en la barra de la tabla, y acciones por fila que
  siguen activas durante una selección múltiple.
- Variación indicada sólo con color (verde o rojo) sin flecha ni signo.
- Tabla vacía sin explicación ni acción (ver
  [estados vacíos](estados-vacios-y-error.md)).

## Cómo se arma con nuestros tokens

- Indicadores: tarjeta de vrb con la cifra a 30–36 px y la etiqueta en
  `--vrb-muted-fg`; la variación con `success` o `danger` **más** flecha y
  signo. Alinear las tarjetas con `subgrid`.
- Tabla de vrb: cabecera fija (`position: sticky`, `z-sticky`), densidad con la
  escala de espacio (`space-2` a `space-4` de alto de celda), números
  alineados a la derecha con cifras tabulares.
- Barra de proporción dentro de la fila: fondo con un alias del tema
  (`color-mix()` de `--vrb-brand` al 15 %), no un color suelto.
- Sobrio: todo neutro, `brand` sólo en lo seleccionado y en la acción
  principal; agrupa con `surface` y `muted`, no con más bordes. Cálido: la
  cabecera del panel con el color de marca y cifras con la fuente de títulos
  del tema. Expresivo: tema oscuro del producto, jerarquía por contraste.
- Carga: el esqueleto de vrb con la forma de las columnas reales.

## Guías y CSS con soporte amplio

- Carbon, tabla de datos: <https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines>
  — alturas de fila, máximo 5 acciones en la barra, barra de acciones en lote,
  esqueleto en vez de spinner.
- Shopify Polaris, tabla: <https://shopify.dev/docs/api/app-home/latest/web-components/layout-and-structure/table>
  — la tabla muestra su propio estado vacío.
- GOV.UK, tabla: <https://design-system.service.gov.uk/components/table/>
- Apple HIG, gráficas: <https://developer.apple.com/design/human-interface-guidelines/charts>
  — una gráfica efectiva resalta pocas piezas clave.
- `position: sticky` y container queries — Baseline ampliamente disponible.
- Subgrid — Baseline ampliamente disponible (mar. 2026): alinear tarjetas de
  indicadores: <https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout/Subgrid>
- `content-visibility` — Baseline nuevo (sep. 2025): tablas largas.
