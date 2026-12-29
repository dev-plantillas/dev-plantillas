# Reel o TikTok de producto

## Qué resuelve

Que alguien que va pasando el dedo **se detenga, entienda qué es y sepa dónde
comprarlo**, casi siempre sin sonido. Se decide en los primeros 2 segundos: si
el producto no aparece ahí, el resto del video no existe.

| Variante | Cuándo |
|---|---|
| Producto en acción (se usa, se corta, se sirve) | Comida y objetos: el producto se vende por cómo se ve o qué hace |
| Detrás de cámaras / oficio | El cómo se hace es parte de la compra (panadería, taller) |
| Producto como personaje | Marca con humor propio; nivel expresivo |
| Persona que lo usa y lo cuenta | Belleza, servicios: la prueba es la cara de alguien real |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Scrub Daddy](https://www.tiktok.com/@scrubdaddy) | expresivo | Producto como personaje | La esponja tiene cara y aparece en el primer cuadro de cada video, a cuadro completo y sobre colores saturados; los videos fijados presentan la marca y luego cada video es una situación distinta con el mismo protagonista | directo | 2026-12-25 |
| [Crumbl](https://www.tiktok.com/@crumbl) | cálido | Producto en acción, en macro | Acercamientos al producto que llenan el 9:16 (el relleno, el corte, la cobertura) desde el primer segundo; listas de reproducción por tema («Behind The Scenes», «Dessert Highlights») para que el perfil funcione como menú | directo | 2026-12-25 |
| [Glossier](https://www.tiktok.com/@glossier) | sobrio | Persona que lo usa, más empaque | Paleta corta (rosa pálido, blanco) que se repite en todos los cuadros: se reconoce la marca sin logo; manos y caras reales aplicando el producto; listas por formato («Unboxings», «Reading Reviews») | directo | 2026-12-25 |

Para ver qué funciona en el giro del cliente: [TikTok Creative Center, Top Ads](https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en)
con región México y la industria del proyecto, y la [Biblioteca de anuncios de Meta](https://www.facebook.com/ads/library/)
(`docs/18` §2).

## Antipatrones

- **Demasiado plano**: logo sobre fondo liso durante los primeros segundos, o
  una presentación de diapositivas de fotos fijas con música de catálogo; sin
  producto en movimiento, sin color de marca, sin persona.
- Gancho tardío: «Hola, somos…» antes de mostrar el producto.
- Sin subtítulos: la mayoría lo ve sin sonido.
- Texto, precio o logo en la franja inferior o en el borde derecho: lo tapan
  la descripción y los botones (zona segura, `README.md`).
- Video horizontal recortado a 9:16, con el producto cortado o pixelado.
- Imagen o video generado con IA presentado como el producto real
  (`docs/16` §10).
- Audio en tendencia con derechos que la cuenta de empresa no puede usar (en
  cuentas de empresa sólo la biblioteca comercial de cada red).

## Cómo se arma con nuestros tokens

| Nivel | Fondo y color | Tipografía en pantalla | Imagen | Cierre |
|---|---|---|---|---|
| Sobrio | Foto real; color de marca sólo en subtítulos o en el cuadro final | Subtítulos en la fuente de texto del tema, `brand-fg` sobre una banda `brand` o blanco con sombra | Producto y manos, luz natural | Cuadro final con logo y dónde comprar, 1 s |
| Cálido | Fondos con el tinte de marca (alias `--marca-superficie` del tema) detrás del producto | Gancho en la fuente de títulos, 2 a 4 palabras | Macro del producto, oficio, lugar | Cuadro final con tinte de fondo y la acción («Pide por WhatsApp») |
| Expresivo | `brand` pleno o colores saturados del tema como escenografía | Títulos grandes, mayúsculas o peso alto, con movimiento | El producto como personaje, cortes rápidos | Logo grande y la acción en `brand` / `brand-fg` |

- Todo el texto dentro de la zona segura de 9:16 (`README.md`): en 1080 × 1920,
  entre 269 px de arriba y 672 px de abajo, a 65 px de los lados.
- Subtítulos de 2 líneas como máximo, de 5 a 10 palabras por segundo, con el
  contraste de `docs/16` §2 sobre cualquier cuadro (banda o velo, no texto
  suelto sobre la foto).
- Los colores y la fuente salen del kit de marca (`README.md`), nunca
  copiados de la referencia.

## Tamaños, zonas seguras y guías

- 9:16, 1080 × 1920; zona segura 14 % arriba, 35 % abajo, 6 % a los lados
  (Meta) y el simulador de TikTok: ver `README.md`.
- TikTok, buenas prácticas creativas: <https://ads.tiktok.com/help/article/creative-best-practices?lang=en>
  — propuesta en los primeros 3 s, vertical, con sonido.
- Meta, guía de anuncios de Reels: <https://www.facebook.com/business/ads-guide/update/video/instagram-reels>
  — subtítulos recomendados.
