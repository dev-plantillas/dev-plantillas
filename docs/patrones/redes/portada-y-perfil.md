# Portada y perfil de página (Facebook, Instagram, TikTok)

## Qué resuelve

Que quien llega al perfil sepa **en un vistazo qué es, dónde está y cómo se
pide**, y que la marca se reconozca igual en Facebook, Instagram, TikTok y el
sitio. Es el «hero» de cada red.

| Variante | Cuándo |
|---|---|
| Portada de producto (Facebook) | Comida y objetos: la portada es la vitrina |
| Cuadrícula como sistema (Instagram) | Se publica seguido y se quiere que el perfil se vea ordenado |
| Perfil con listas o destacadas como menú | Muchas cosas que consultar: menú, pedidos, ubicación |
| Foto de perfil con logo | Siempre; el logo tiene que leerse a 40 px |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Panadería Rosetta en Facebook](https://www.facebook.com/panaderiarosetta) | cálido | Portada de producto | Portada con un acercamiento de piezas de pan sobre mármol, sin texto encima; el logo en un círculo crema; en «Detalles» los horarios, la dirección y el sitio, que es lo que se busca en Facebook | directo | 2026-12-25 |
| [Aesop en Instagram](https://www.instagram.com/aesop/) | sobrio | Foto de perfil con logo y destacadas | El logotipo blanco centrado en un círculo negro, legible a cualquier tamaño; destacadas con portadas fotográficas por tema (temporada, tiendas, ritual) y una cuadrícula de fotografía documental sin texto | directo | 2026-12-25 |
| [sweetgreen en Instagram](https://www.instagram.com/sweetgreen/) | cálido | Cuadrícula como sistema | Monograma «sg» blanco sobre el verde de marca como foto de perfil; la cuadrícula alterna fotos de platillos con piezas de verde pleno con texto, así el color de marca aparece sin que todo sea anuncio | directo | 2026-12-25 |
| [Crumbl en TikTok](https://www.tiktok.com/@crumbl) | expresivo | Perfil con listas como menú | Logotipo en un círculo rosa de marca, videos fijados arriba y listas de reproducción por tema («Our Story», «Behind The Scenes», «Dessert Highlights»): el perfil de TikTok se recorre como un sitio | directo | 2026-12-25 |

## Antipatrones

- **Demasiado plano**: portada de banco de imágenes o de un color liso, foto
  de perfil con el logo completo y diminuto; sin producto, sin color de marca.
- Texto importante (teléfono, eslogan) en la portada de Facebook: el recorte
  cambia entre computadora (16:9) y celular (2.4:1), y la foto de perfil tapa
  la esquina inferior izquierda en el celular.
- Logo distinto en cada red, o con el fondo de otro color en cada una.
- Biografía sin cómo pedir ni dónde (enlace, WhatsApp, zona de entrega).
- Cuadrícula de Instagram armada en cuadrado: desde 2025 se recorta a 3:4 y el
  texto de los bordes se pierde.
- Fotos del local con personas que no autorizaron su imagen, o la dirección de
  una casa particular (`docs/16` §10).

## Cómo se arma con nuestros tokens

| Nivel | Foto de perfil | Portada (Facebook) | Cuadrícula (Instagram) | TikTok |
|---|---|---|---|---|
| Sobrio | Logotipo o monograma en `brand-fg` sobre `brand`, o en `fg` sobre `bg` | Foto real del producto o el lugar, sin texto | Fotografía con una luz y paleta constantes | Videos fijados que presentan la marca |
| Cálido | Logo sobre el tinte de marca | Producto o lugar con calidez; la marca se reconoce por la foto | Fotos alternadas con piezas en tinte de marca | Listas por tema con portadas en el tinte |
| Expresivo | Logo en `brand` pleno, grande dentro del círculo | Composición con color pleno y producto recortado | Plantillas de color pleno que forman un patrón en la cuadrícula | Portadas de video con el mismo marco de color |

- El mismo archivo de foto de perfil en las tres redes y como ícono del sitio:
  sale del logo del tema del producto.
- Portada de Facebook: se sube a 851 × 315 o más (Facebook recomienda ese
  tamaño), con lo importante en el centro, dentro del recorte 2.4:1 del
  celular y lejos de la esquina inferior izquierda; se revisa en las dos
  vistas antes de dejarla.
- La biografía y los «Detalles» repiten lo que dice el pie de página del sitio
  (`docs/patrones/pie-de-pagina.md`): horarios, cómo pedir, zona.

## Tamaños, zonas seguras y guías

- Portada de Facebook: 16:9 en computadora, 2.4:1 en celular, mínimo
  400 × 150, recomendado 851 × 315 en JPG sRGB
  (<https://www.facebook.com/help/125379114252045>).
- Cuadrícula de Instagram 3:4, publicación de hasta 1080 × 1440
  (<https://help.instagram.com/1631821640426723>).
- Foto de perfil: ninguna red publica hoy un tamaño oficial; ver `README.md`.
