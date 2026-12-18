# Catálogo de productos

## Qué resuelve

Encontrar el producto correcto entre muchos: ver, comparar de un vistazo,
filtrar por lo que importa a quien compra y agregar sin perder el lugar.

| Variante | Cuándo |
|---|---|
| Grilla con panel de filtros por facetas | Más de ~20 productos con atributos comparables |
| Filtros por para qué lo quiere el cliente | El atributo técnico no le dice nada (sol, mes, ocasión, porciones) |
| Grilla con compra rápida en la tarjeta | Productos sin variantes o de compra repetida |
| Navegación por un atributo de marca | Pocas categorías y una marca con personalidad (dulzor, picor, ocasión) |
| Lista simple por categoría | Menos de ~20 productos: sin filtros, con anclas por sección |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Plainsman Clays](https://www.plainsmanclays.com/products/clays/) | sobrio | Grilla con panel de facetas | Filtros en el idioma del cliente (tipo, rango mínimo–máximo, textura, «disponible en tienda»), orden, contador «1–24 de 39» y tarjetas con insignia, un dato clave y precio por unidad | [Awwwards](https://www.awwwards.com/sites/plainsman-clays) | 2026-12-17 |
| [Farmer Gracy](https://www.farmergracy.co.uk) | cálido | Filtros por características, en la URL | «Comprar por características» (sol, mes de floración, para corte); los filtros quedan en la URL y se pueden compartir; buscador en el hero | [Awwwards](https://www.awwwards.com/sites/farmer-gracy) | 2026-12-17 |
| [Maeve Chocolate](https://maevechocolate.com/collections/all) | expresivo | Facetas con conteos y compra rápida | Cabecera de color pleno con título ilustrado, facetas en pastillas de color con conteo (tipo, dieta), cantidad y «agregar» en la tarjeta, «Ver más» con «llevas 25 de 127», etiquetas de edición limitada e ilustraciones de marca. La portada cambia por campañas: tomar sólo el catálogo | [Lapa Ninja](https://www.lapa.ninja/post/maevechocolate) | 2026-12-17 |
| [SourBoys](https://sour.gg/pages/build) | expresivo | Pestañas por un atributo de marca | Convertir un atributo del producto (el nivel de acidez) en navegación con personalidad; en repostería sería dulzor u ocasión | [Awwwards](https://www.awwwards.com/sites/sour-boys) | 2026-12-17 |
| [Katjes Shop](https://shop.katjes.de/) | expresivo | Categorías en la barra y tarjetas que agregan directo | Tarjeta con marca, nombre, precio, botón de agregar y estado «agotado»; colecciones de campaña que le dan vida a la grilla | [Awwwards](https://www.awwwards.com/sites/katjes-shop) | 2026-12-17 |

## Antipatrones

- **Demasiado plano**: grilla de fotos recortadas sobre blanco, todas iguales,
  sin insignias, sin estado de existencias y sin nada que diga por qué elegir
  una u otra.
- Catálogo grande sin filtros ni orden: sólo tarjetas y rutas.
- Grilla llena de agotados o de «cargando precio…» sin alternativa
  (avísame, producto parecido).
- Filtros que se pierden al volver atrás o al recargar (no están en la URL).
- Precio de la tarjeta distinto al de la ficha.

## Cómo se arma con nuestros tokens

- Tarjeta: componente de tarjeta de vrb (`radius-card`, `shadow-card`), foto
  con proporción fija (sin saltos de layout), y CSS propio sólo para la grilla
  (`grid` con `--vrb-space-4` a `--vrb-space-6` de separación).
- Insignias («nuevo», «más vendido», «agotado») con el componente de badge y
  color semántico: `success`, `info`, `muted`; «agotado» nunca sólo con color.
- Sobrio: tarjetas sobre `--vrb-surface`, `brand` en el botón y el precio.
  Cálido: tinte de marca del tema en la tarjeta destacada o en la fila de
  categorías, foto con fondo de ambiente. Expresivo: una tarjeta grande
  (`grid-column: span 2`) de campaña cada N productos, fondo `brand` pleno en
  la barra de categorías.
- Filtros: chips o casillas de vrb; en 375, en un panel (`<dialog>`) con
  «Ver N resultados» como acción principal.

## Guías y CSS con soporte amplio

- Material 3, layouts canónicos (feed y list-detail):
  <https://m3.material.io/foundations/adaptive-design/canonical-layouts>
- Material 3, chips de filtro: <https://m3.material.io/components/chips/guidelines>
- Container queries — Baseline ampliamente disponible: la tarjeta se adapta a
  su columna, no al viewport:
  <https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_containment/Container_queries>
- `:has()` — Baseline ampliamente disponible: estilar la tarjeta agotada o el
  panel con filtros activos sin JS: <https://developer.mozilla.org/en-US/docs/Web/CSS/:has>
- View transitions del mismo documento — Baseline nuevo: animar el
  reordenamiento al filtrar, como mejora progresiva.
