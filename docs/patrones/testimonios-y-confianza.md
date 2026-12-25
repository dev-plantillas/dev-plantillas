# Testimonios y confianza

## Qué resuelve

Dar razones verificables para confiar antes de comprar o contratar: quién más
lo usa, qué dicen y qué garantía hay. Lo que no se puede verificar resta.

| Variante | Cuándo |
|---|---|
| Calificación pública en el hero (Google, la plataforma) | Negocio local con reseñas reales |
| Una cita de prensa grande + logos de medios | La marca salió en medios reconocidos |
| Cifras verificables y casos con nombre | B2B, servicios profesionales, paneles |
| Conteo de reseñas + garantía junto a la compra | Producto de consumo con muchas reseñas |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Madie](https://madie.es/) | cálido | Calificación pública en el hero | El sello de Google con 4,9 ★ y el número de reseñas sobre la foto del producto, en la primera pantalla; vale más que testimonios escritos por la marca. Que enlace a la ficha real | [One Page Love](https://onepagelove.com/madie) | 2026-12-18 |
| [Brightland](https://brightland.co/) | cálido | Una cita grande + logos de medios | Banda de color con una sola cita de prensa en serif grande y una fila de logos de medios en tono apagado para que no compitan con el producto | directo | 2026-12-18 |
| [Fishwife](https://eatfishwife.com/) | cálido | Carrusel de prensa con pausa | Logos de prensa cerca del hero, sobre fondo crema; el carrusel tiene flechas, puntos y botón de pausa | [Lapa Ninja](https://www.lapa.ninja/post/eatfishwife-2/) | 2026-12-18 |
| [Stripe](https://stripe.com/) | sobrio | Cifras y casos con nombre | Confianza con cifras verificables (disponibilidad, clientes conocidos) y casos de cliente con nombre, en vez de citas anónimas | directo | 2026-12-18 |
| [Magic Spoon](https://magicspoon.com/) | expresivo | Conteo de reseñas + garantía | El número de reseñas en la barra de aviso, un carrusel de citas largas y el sello de garantía junto al botón de compra | directo | 2026-12-18 |

## Antipatrones

- **Demasiado plano**: tres tarjetas blancas iguales con avatar genérico,
  cinco estrellas y «¡Excelente servicio!», sin nombre real ni fuente.
- Testimonios inventados o de personas que no autorizaron su nombre y foto
  (`docs/16` §10; los datos personales siguen `docs/17` §7).
- Carrusel o franja de logos que avanza sola y no se puede pausar.
- Sellos o garantías sin enlace a sus condiciones; un conteo de reseñas que no
  enlaza a la fuente.

## Cómo se arma con nuestros tokens

- Calificación: componente de vrb con estrellas que tengan texto accesible
  («4,9 de 5, 102 reseñas»), enlazado a la fuente; junto al título del hero o
  de la ficha.
- Cita: `blockquote` con la fuente de títulos del tema a 24–30 px,
  `text-wrap: balance`, el nombre y la fuente debajo en `--vrb-muted-fg`.
- Logos de medios en monocromo (`--vrb-muted-fg` vía `filter` o versiones en
  un solo tono), del mismo alto, con `alt` con el nombre del medio.
- Sobrio: cifras grandes y casos con nombre sobre `--vrb-surface`. Cálido:
  banda con tinte de marca del tema y una sola cita grande. Expresivo: banda
  `brand` plena, conteo de reseñas a 36–48 px y el sello de garantía junto a la
  acción.
- Carrusel: `scroll-snap`, con botón de pausa si avanza solo y sin avance
  automático con `prefers-reduced-motion`.

## Guías y CSS con soporte amplio

- Ni Material 3 ni Apple HIG tienen un componente de testimonios; aplican las
  reglas de contenido de `docs/16` §4 y §10.
- WCAG 2.2.2, pausar, detener, ocultar (carruseles que avanzan solos):
  <https://www.w3.org/WAI/WCAG21/Understanding/pause-stop-hide.html>
- Scroll snap — Baseline ampliamente disponible: carrusel sin JS:
  <https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_scroll_snap>
- `text-wrap: balance` — Baseline ampliamente disponible: citas grandes.
- `text-wrap: pretty` — todavía limitado: no depender de él.
