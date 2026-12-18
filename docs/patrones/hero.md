# Hero / portada

## Qué resuelve

La primera pantalla dice en segundos **qué es, para quién y qué hacer ahora**.
Es donde más se nota un diseño plano: si al entrar sólo hay un título sobre
blanco, la marca no existe.

| Variante | Cuándo |
|---|---|
| Foto de producto protagonista | Comida, objetos: el producto se vende por cómo se ve |
| Foto del oficio o del lugar | El relato (quién lo hace, dónde) es parte de la compra |
| Concepto o mundo ilustrado | Marca con personalidad fuerte; nivel expresivo |
| Bloques divididos (tienda / local, o temporada) | Tienda y locales físicos; la portada cambia por temporada sin rediseñar |
| Buscador protagonista | Catálogo grande en el que la gente llega sabiendo qué quiere |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Madie](https://madie.es) | cálido | Foto de producto que rota, con prueba social junto al titular | Foto de producto a sangre sobre fondo oscuro, titular corto en mayúsculas que mezcla contorno y relleno, la nota ★ de Google pegada al titular y dos acciones con jerarquía clara (botón rosa de marca «Encuentra tu favorita», enlace «Sobre el café»). Negocio chico real, en tres idiomas | [One Page Love](https://onepagelove.com/madie) | 2026-12-17 |
| [Nettie's Bees](https://www.nettiesbees.com/) | cálido | Mitad texto, mitad foto documental del oficio | Fondo crema con textura, título serif enorme y la foto de la apicultora con el panal ocupando media pantalla: la marca se cuenta sin más texto; «comprar» (color de marca) y «quiénes somos» (borde) lado a lado | [Awwwards](https://www.awwwards.com/sites/netties-bees) | 2026-12-17 |
| [Heist](https://www.heist.co/) | expresivo | Concepto narrativo a ancho completo | Un concepto de marca en una frase (serif condensada), el logotipo gigante en palo seco que abraza la foto del producto y un degradado azul saturado en vez de blanco; barra de urgencia arriba («pide antes del viernes») | [Land-book](https://land-book.com/design/ecommerce) | 2026-12-17 |
| [SourBoys](https://sour.gg/) | expresivo | Mundo ilustrado con compra desde el hero | Un fondo ilustrado propio, prueba social con número, la acción de compra en el hero y la regla de envío gratis visible arriba | [Awwwards](https://www.awwwards.com/sites/sour-boys) | 2026-12-17 |
| [WatchHouse](https://watchhouse.com/) | sobrio | Dos bloques divididos a sangre | Sobrio sin quedar vacío: dos fotos de ambiente a sangre con titular serif encima separan la tienda de los locales; paleta crema y negro, el color lo pone la fotografía | [Land-book](https://land-book.com/websites/53343-watchhouse-modern-coffee) | 2026-12-17 |

## Antipatrones

- **Demasiado plano**: fondo blanco, un titular genérico («Bienvenidos a…») y
  un botón, sin foto del producto, sin color de marca y sin ninguna prueba de
  que existe gente detrás.
- **Precio del hero distinto al de la ficha** (una promoción que se olvidó de
  actualizar): rompe la confianza en el primer clic.
- **Errores técnicos a la vista** («token inválido», un bloque de Instagram
  roto): peor que no tener el bloque.
- Carrusel automático como única forma de ver el mensaje, sin pausa y sin
  respetar `prefers-reduced-motion`.
- Imagen generada presentada como foto del producto o del lugar (`docs/16`
  §10).

## Cómo se arma con nuestros tokens

| Nivel | Fondo | Tipografía | Imagen | Acción |
|---|---|---|---|---|
| Sobrio | `--vrb-surface` o `--vrb-muted` para separar el hero del resto, no `--vrb-bg` liso | Título a 36 px (30 en 375) | Al menos una foto o ilustración del producto | `brand` sólo en la acción principal |
| Cálido | Tinte de marca: alias del tema (p. ej. `--marca-superficie: color-mix(in oklab, var(--vrb-brand) 12%, var(--vrb-bg))`) | Título a 48 px con la fuente de títulos del tema | Foto real protagonista, a sangre en 375 | Primaria `brand`, secundaria con borde |
| Expresivo | `--vrb-brand` pleno o fondo oscuro del tema | 48 px o más, mayúsculas o peso alto; `text-wrap: balance` | Foto recortada o ilustración propia que se sale de la grilla | Contraste fuerte; sello o dato de prueba social junto a la acción |

- Espacios con `--vrb-space-*`: `space-12` a `space-16` arriba y abajo del
  hero en escritorio, `space-8` en 375.
- La prueba social (★, «+2.000 pedidos») va con `--vrb-muted-fg` sólo si el
  contraste lo permite sobre el fondo elegido (`docs/16` §1, trampa de
  `muted-fg` sobre `muted`).
- La fuente de títulos, el tinte y el color pleno son **del tema del producto**
  (`_tokens.scss` o `global.css`), nunca valores sueltos en el componente.

## Guías y CSS con soporte amplio

- Apple HIG, Layout: <https://developer.apple.com/design/human-interface-guidelines/layout>
  — ordenar por importancia relativa, agrupar con espacio y contenedores.
- Apple HIG, Color: <https://developer.apple.com/design/human-interface-guidelines/color>
  — el color de marca como acento, reservado para la acción principal.
- `text-wrap: balance` — Baseline ampliamente disponible (títulos de dos líneas
  parejas): <https://developer.mozilla.org/en-US/docs/Web/CSS/text-wrap-style>
- `color-mix()` — Baseline ampliamente disponible (tintes de la marca en el
  tema): <https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/color-mix>
- Animaciones por scroll y view transitions entre documentos — Baseline nuevo
  (oct. y dic. de 2026): sólo como mejora progresiva y con
  `prefers-reduced-motion`.
