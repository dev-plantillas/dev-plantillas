# Estados vacíos y de error

## Qué resuelve

Que la pantalla diga **qué pasó y qué hacer** cuando no hay nada, cuando algo
falló o cuando la página no existe (`docs/16` §3). Es donde más se nota si una
marca está viva: un buen vacío o una buena 404 también venden.

| Variante | Cuándo |
|---|---|
| Primer uso (vacío con acción para empezar) | Lista o panel que todavía no tiene datos |
| Búsqueda o filtro sin resultados | Hay datos, pero no coinciden: decirlo y ofrecer cambiar la búsqueda |
| 404 con salidas útiles | Enlace roto o URL mal escrita |
| 404 como pieza de marca | Sitios de consumo con voz propia |
| Cargando con esqueleto | Mientras llegan los datos (uno de los 5 estados) |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Milk Bar, 404](https://milkbarstore.com/pagina-que-no-existe) | sobrio | 404 con salidas útiles | Icono, «404» grande, mensaje amable y cuatro enlaces a lo más buscado (inicio, cuenta, contacto, postres), sin perder la navegación | directo | 2026-12-18 |
| [Airbnb, 404](https://www.airbnb.com/404) | cálido | 404 con ilustración | Una ilustración que cuenta la situación con humor ligero, el código de error visible para soporte y una lista de enlaces útiles | directo | 2026-12-18 |
| [Graza, 404](https://www.graza.co/pagina-que-no-existe) | expresivo | 404 como pieza de marca | Fondo de marca a pantalla completa, ilustración propia, texto con la voz de la marca y un solo botón para volver | directo | 2026-12-18 |
| [Tony's Chocolonely, 404](https://tonyschocolonely.com/pagina-que-no-existe) | expresivo | 404 de cartel | Tipografía de marca a escala de cartel y una microanimación del producto (hay que respetar `prefers-reduced-motion`). No tomar los avisos que la tapan al cargar | directo | 2026-12-18 |
| [Mercury, demo](https://demo.mercury.com/transactions) | sobrio | Cargando con esqueleto | Filas esqueleto con las columnas reales y el resumen ya visible mientras carga | directo | 2026-12-18 |

## Antipatrones

- **Demasiado plano**: «No hay datos» en gris en medio de un rectángulo blanco,
  sin explicación, sin acción y sin ilustración.
- Mismo mensaje para «todavía no hay nada» y «el filtro no encontró nada».
- Una 404 que quita la navegación y el pie (callejón sin salida) o que
  responde con estado 200.
- Humor en errores graves (pago rechazado, datos perdidos): el tono juguetón
  es para momentos de bajo riesgo.
- «Error 500» o «Algo salió mal» sin decir qué hacer.

## Cómo se arma con nuestros tokens

- Componente de estado vacío de vrb (si falta, se pide a vrb): ilustración o
  icono, título corto (~5 palabras), una línea de explicación y **una** acción
  primaria; en búsqueda sin resultados, la acción es cambiar la búsqueda.
- Error: `danger` sólo en el icono y el borde, el texto en `--vrb-fg`; el
  botón dice qué hace («Reintentar», «Volver al carrito»).
- 404: conserva cabecera y pie, ofrece 3 o 4 destinos y la búsqueda; el
  servidor responde 404.
- Sobrio: icono y texto sobre `--vrb-surface`. Cálido: ilustración de la
  marca y tinte del tema detrás. Expresivo: pantalla completa en `brand` con
  `brand-fg`, título a 48 px o más con la fuente de títulos.
- Ilustraciones propias o con licencia, nunca generadas presentadas como
  propias del producto (`docs/16` §10).

## Guías y CSS con soporte amplio

- Carbon, estados vacíos: <https://www.carbondesignsystem.com/building-blocks/core/patterns/empty-states>
  — primer uso, confirmación de una acción y errores.
- GitLab Pajamas, estados vacíos: <https://design.gitlab.com/patterns/empty-states/>
  — tipos (sin contenido, falta configurar, sin resultados) y anatomía: título
  corto, descripción y un solo botón primario.
- Atlassian, mensajes de estado vacío: <https://atlassian.design/foundations/content/designing-messages/empty-state>
  — el tono según el tamaño de la acción.
- Shopify Polaris, estado vacío: <https://shopify.dev/docs/api/app-home/latest/web-components/feedback-and-status-indicators/empty-state>
- `:has()` — Baseline ampliamente disponible: mostrar el vacío sin JS
  (`.lista:not(:has(li))`).
- `prefers-reduced-motion` — Baseline ampliamente disponible: apagar la
  animación de la 404.
