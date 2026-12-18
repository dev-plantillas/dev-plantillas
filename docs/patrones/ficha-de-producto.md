# Ficha de producto

## Qué resuelve

Decidir la compra sin salir de la página: cómo es, cuánto cuesta cada opción,
cómo llega o se recoge, y por qué confiar.

| Variante | Cuándo |
|---|---|
| Ficha técnica con tabla de especificaciones | Compra informada: atributos que se comparan |
| Ficha educativa con pestañas | Producto que necesita instrucciones (cuidado, conservación, alérgenos) |
| Fotos de uso y beneficios en números | Producto de consumo; la foto de estudio no basta |
| Ficha sin envío (retiro o pedido por mensaje) | Negocio que vende en local, por WhatsApp o por encargo |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Plainsman Clays, M340](https://www.plainsmanclays.com/product/m340/) | sobrio | Ficha técnica | Galería con miniaturas y zoom, tabla de especificaciones, precios por volumen, «encuentra una tienda» y relacionados con su diferencia en una línea | [Awwwards](https://www.awwwards.com/sites/plainsman-clays) | 2026-12-17 |
| [Farmer Gracy, Dahlia 'Sojo'](https://www.farmergracy.co.uk/products/dahlia-sojo-tubers-uk) | cálido | Ficha educativa con pestañas | Etiquetas «nuevo» y «deluxe», variantes con el ahorro explícito, entrega y umbral de envío junto al botón, pestañas Resumen / Guía / Especificaciones e iconos de atributos (en repostería: alérgenos, porciones, conservación) | [Awwwards](https://www.awwwards.com/sites/farmer-gracy) | 2026-12-17 |
| [Dialed Coffee, Original Black](https://www.dialedcoffee.com/products/dialed-original-black) | expresivo | Fotos de uso y beneficios en números | Producto en uso, no sólo en estudio; beneficios en cifras grandes; resumen de reseñas con número; el incentivo («dos o más, envío gratis») junto a la acción | [Awwwards](https://www.awwwards.com/sites/dialed-coffee-company) | 2026-12-17 |
| [Nettie's Bees, Raw Honey](https://www.nettiesbees.com/products/raw-honey) | cálido | Ficha sin envío | Dice con claridad cómo se compra (lugar, horario, formas de pago) en vez de fingir un carrito; «Pregunta por este producto» como acción secundaria; origen y temporada como contenido | [Awwwards](https://www.awwwards.com/sites/netties-bees) | 2026-12-17 |

## Antipatrones

- **Demasiado plano**: una foto sobre blanco, título, precio y botón, sin
  contexto de uso, atributos ni nada que dé confianza.
- Estados contradictorios: «Comprar» activo junto a «agotado»; precio con la
  moneda repetida o a medio cargar.
- Precio de la ficha distinto al del listado.
- Galería sin `alt` o con el `alt` igual al nombre del archivo.
- Información clave (alérgenos, tiempo de entrega, si es por encargo) sólo en
  el pie o en los términos.

## Cómo se arma con nuestros tokens

- Dos columnas desde 768 px (galería | decisión) y una en 375, con la acción
  principal visible sin desplazar o fija abajo (`z-sticky`).
- Precio con la escala grande (24–30 px) y `--vrb-fg`; ahorro o promoción con
  `success`, nunca sólo con color.
- Pestañas, acordeón y tabla de vrb para la información secundaria; iconos de
  atributos con nombre accesible.
- Sobrio: galería sobre `--vrb-surface`, todo lo demás neutro y `brand` sólo en
  la acción. Cálido: fondo con tinte de marca del tema detrás de la galería,
  foto de ambiente como primera imagen. Expresivo: cifras de beneficio a 36–48
  px con la fuente de títulos del tema, bloque de color pleno para las reseñas.
- Ficha sin envío: la acción principal dice lo que pasa («Pedir por WhatsApp»,
  «Apartar para recoger»), `docs/16` §4.

## Guías y CSS con soporte amplio

- Apple HIG, Apple Pay (compra rápida desde la ficha):
  <https://developer.apple.com/design/human-interface-guidelines/apple-pay>
- Material 3, carrusel (galería destacada):
  <https://m3.material.io/components/carousel/guidelines>
- `<dialog>` — Baseline ampliamente disponible: zoom de la galería:
  <https://developer.mozilla.org/en-US/docs/Web/HTML/Element/dialog>
- `popover` — Baseline nuevo (ene. 2025): alérgenos, tabla de porciones o
  detalle de envío sin librería: <https://developer.mozilla.org/en-US/docs/Web/API/Popover_API>
- Anchor positioning — Baseline nuevo (dic. 2026): tooltips anclados a un
  atributo, con alternativa para navegadores anteriores.
