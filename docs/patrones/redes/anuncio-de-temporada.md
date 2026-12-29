# Anuncio de temporada o promoción

## Qué resuelve

Avisar **qué hay de nuevo o de oferta, hasta cuándo y cómo se pide**, con una
identidad de temporada que se nota pero que sigue siendo la marca. Sirve igual
para una publicación orgánica que para un anuncio pagado.

| Variante | Cuándo |
|---|---|
| Producto de temporada como protagonista | Rosca, pan de muerto, regalos: el producto ya trae la temporada |
| Campaña con nombre y serie de piezas | Varias semanas de temporada; se publica en partes |
| Promoción con fecha límite | Descuento o pedido anticipado: la fecha manda |
| Personaje o mascota de temporada | Marca grande o con humor propio; nivel expresivo |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Blue Bottle Coffee, «A season of gathering»](https://www.instagram.com/bluebottle/reel/DfSmEVSvZPj/) | sobrio | Campaña con nombre y serie | Fondo oscuro, producto iluminado y texto en columnas cortas: la temporada se dice con el nombre de la campaña, no con adornos navideños; forma un tríptico fijado en el perfil junto con «A season of» y «Welcome» | directo | 2026-12-25 |
| [Aesop, publicación de fiestas](https://www.instagram.com/aesop/p/DhVLMorCqrQ/) | sobrio | Campaña con nombre y serie | Carrusel de fotos y video documentales (mandarinas, viajes, regalos en manos) sin texto encima; la temporada la pone la fotografía y una línea en la descripción | directo | 2026-12-25 |
| [Panadería Rosetta](https://www.instagram.com/panaderiarosetta/) | cálido | Producto de temporada | En diciembre la cuadrícula entera es temporada (panettone envuelto, casa de jengibre, pasteles con vela), con la misma luz cálida y fondos de tela: la marca no cambia, cambia el producto | directo | 2026-12-25 |
| [Starbucks](https://www.instagram.com/starbucks/) | expresivo | Personaje de temporada | La mercancía de temporada (osos, vasos) convertida en personajes y videos cortos, con rojo de temporada y bebidas en macro; textos grandes de 2 o 3 palabras | directo | 2026-12-25 |

Para ver qué anuncia la competencia esta temporada: [Biblioteca de anuncios de
Meta](https://www.facebook.com/ads/library/) con país México y el giro como
palabra clave (no tiene filtro por industria), y [TikTok Creative
Center](https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en)
por industria (`docs/18` §2).

## Antipatrones

- **Demasiado plano**: plantilla navideña genérica (copos, rojo y verde,
  tipografía script) que podría ser de cualquier negocio; sin foto del
  producto, sin color ni fuente de la marca.
- Sin fecha límite, o con la fecha en letra chica: la promoción no empuja.
- Promoción en la pieza distinta a la del local o a la de la tienda.
- Lleno de texto (condiciones, horarios, todos los productos) en una sola
  pieza: lo que no cabe va en la descripción o en una segunda pieza.
- Imagen generada con IA del producto de temporada antes de que exista
  (`docs/16` §10): se espera la foto real o se anuncia sin foto del producto.
- Texto en la franja inferior de un reel o historia (zona segura,
  `README.md`).

## Cómo se arma con nuestros tokens

| Nivel | Fondo | Tipografía | Imagen | Promoción y fecha |
|---|---|---|---|---|
| Sobrio | `surface` u oscuro del tema; la temporada en un solo acento | Fuente de títulos del tema, tamaño medio, mucha jerarquía | Producto o ambiente real, una sola foto | Fecha y acción en texto, `brand` sólo en la acción |
| Cálido | Tinte de marca con un color de temporada **agregado al tema** (alias, no valor suelto) | Fuente de títulos con carácter, grande | Producto de temporada real, protagonista | Fecha en un sello o banda con `brand` / `brand-fg` |
| Expresivo | `brand` pleno o el color de temporada saturado | 48 px o más en la pieza, mayúsculas | Producto recortado, personaje o mascota de la marca | Fecha enorme; la oferta es el titular |

- El color de temporada entra al tema del producto como un alias con nombre
  (`--temporada-acento`) y se quita al terminar, igual que en el sitio: así el
  sitio, las redes y el volante usan el mismo color.
- La misma campaña en tres tamaños: 9:16 (reel e historia), 3:4 (feed) y, si
  hay volante, carta o media carta (ver `volante-imprimible.md`).

## Tamaños, zonas seguras y guías

- Ver `README.md` (9:16 con zona segura 14/35/6; feed 3:4).
- Meta, guía de anuncios: <https://www.facebook.com/business/ads-guide/update/image/instagram-feed>
- TikTok, buenas prácticas creativas: <https://ads.tiktok.com/help/article/creative-best-practices?lang=en>
