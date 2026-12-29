# Carrusel de menú o catálogo

## Qué resuelve

Mostrar **varios productos con su nombre (y precio, si aplica) en una sola
publicación** que se puede guardar y compartir. La primera pieza decide si
alguien desliza; las siguientes tienen que poder leerse solas, porque se
comparten sueltas.

| Variante | Cuándo |
|---|---|
| Portada + una pieza por producto, misma composición | Menú corto o lanzamiento (4 a 8 productos) |
| Menú de la semana o de temporada | Oferta que cambia seguido; se repite el formato cada vez |
| Catálogo por foto, datos en la descripción | Producto muy visual (pasteles, piezas únicas); los datos se piden por mensaje |
| Tabla de precios | Muchos productos; sólo si se lee en el celular sin hacer zoom |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [sweetgreen, «The Pawnee Wraps Department»](https://www.instagram.com/sweetgreen/p/DgfWQR_FDay/) | expresivo | Portada + una pieza por producto | Portada con el nombre de la edición y «Meet the wraps lineup →» invitando a deslizar; cada pieza repite la misma toma del producto, el nombre en mayúsculas arriba y una pastilla del color de marca, y sólo cambia el fondo: el sistema se reconoce de una pieza a otra | directo | 2026-12-25 |
| [Panadería Rosetta, pasteles de temporada](https://www.instagram.com/panaderiarosetta/p/DhTVETQkbUk/) | cálido | Catálogo por foto, datos en la descripción | Cinco fotos sin texto encima, con luz baja y fondos de tela: la foto vende sola; la descripción dice que siguen tomando pedidos y da el teléfono. Panadería real de la Ciudad de México | directo | 2026-12-25 |
| [Crumbl](https://www.instagram.com/crumbl/) | expresivo | Menú de la semana | Cada semana una publicación «Weekly Menu» con las fechas de vigencia en grande, y destacadas fijas «This Week» y «Value Menu»: el menú vive en el perfil, no se pierde en el feed | directo | 2026-12-25 |

## Antipatrones

- **Demasiado plano**: una foto del menú impreso, o texto negro sobre blanco
  con la lista de productos; sin foto de producto, sin color de marca.
- Portada que no dice qué hay adentro ni invita a deslizar.
- Cada pieza con una composición distinta (cambia el encuadre, la fuente, el
  lugar del precio): parece otra marca en cada pieza.
- Letra del precio o del nombre ilegible en el celular (menos de unos 40 px en
  una pieza de 1080 de ancho) o pegada al borde.
- Precio en el carrusel distinto al del local o al de la tienda en línea.
- Fotos generadas con IA o de banco presentadas como el producto
  (`docs/16` §10).

## Cómo se arma con nuestros tokens

| Nivel | Fondo | Texto | Foto | Sistema entre piezas |
|---|---|---|---|---|
| Sobrio | `surface` o `muted` del tema, liso | Nombre en la fuente de títulos a tamaño medio; precio con peso, no con color | Producto recortado o sobre fondo neutro, misma toma en todas | Misma retícula; el color de marca sólo en un detalle repetido (pastilla, línea) |
| Cálido | Tinte de marca (`--marca-superficie`) o la foto a sangre | Fuente de títulos del tema; datos en la descripción si la foto es la protagonista | Real, con ambiente (mesa, manos, lugar) | Misma luz y encuadre; la portada con el nombre de la colección |
| Expresivo | `brand` pleno o colores saturados del tema que cambian por pieza | Mayúsculas o peso alto, grande | Producto recortado que se sale del bloque | Una plantilla fija (posición del nombre, pastilla, producto) y un solo elemento variable |

- Pieza de 1080 × 1440 (3:4): es lo que muestra la cuadrícula del perfil sin
  recortar (`README.md`). Margen interior de al menos 65 px.
- La plantilla se arma una vez en Canva o Figma con el kit de marca y se
  duplica por producto; el menú de la semana es la misma plantilla con datos
  nuevos.
- Precios y nombres salen de la misma fuente que la tienda o el menú del local,
  no se reescriben a mano.

## Tamaños, zonas seguras y guías

- Instagram: de 1.91:1 a 3:4, 1080 de ancho; hasta 20 piezas por carrusel. Ver
  `README.md`.
- Ayuda de Instagram, tamaños de foto: <https://help.instagram.com/1631821640426723>
- Anuncio de carrusel: Meta pide 4:5 en el feed
  (<https://www.facebook.com/business/ads-guide/update/image/instagram-feed>).
