# Carrito y checkout

## Qué resuelve

Confirmar qué se compra, cuánto cuesta todo (envío incluido) y pagar sin
sorpresas, con lo mínimo de pasos y sin perder lo que la persona ya escribió.

| Variante | Cuándo |
|---|---|
| Carrito lateral (cajón) | Se sigue comprando después de agregar; la tienda tiene pocas páginas |
| Página de carrito | Carritos largos, notas o fechas de entrega que necesitan espacio |
| Armar una caja con resumen vivo | Cajas o paquetes de N piezas (surtidos, cajas de regalo) |
| Carrito con suscripción | Compra repetida con descuento por frecuencia |
| Checkout alojado (Shopify, Mercado Pago, Stripe) | Casi siempre: el pago lo pone el proveedor; nuestro diseño cubre carrito, datos previos y confirmación |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [SourBoys, arma tu caja](https://sour.gg/pages/build) | expresivo | Caja con resumen vivo | Total que se actualiza solo, escalones visibles (envío gratis desde N piezas, piezas de regalo), carrito vacío con acción útil y aviso con «Deshacer» | [Awwwards](https://www.awwwards.com/sites/sour-boys) | 2026-12-17 |
| [Maeve Chocolate](https://maevechocolate.com/) | cálido | Cajón con nota del pedido | Barra de progreso hacia el envío gratis, campo de nota del pedido (dedicatorias), el monto en el botón de pagar y «envío e impuestos se calculan al pagar» | [Lapa Ninja](https://www.lapa.ninja/post/maevechocolate) | 2026-12-17 |
| [Katjes Shop](https://shop.katjes.de/) | expresivo | Cajón con costos explícitos | Contador, barra de envío gratis, subtotal y costo de envío antes del checkout, y los medios de pago a la vista | [Awwwards](https://www.awwwards.com/sites/katjes-shop) | 2026-12-17 |
| [Dialed Coffee](https://www.dialedcoffee.com/) | expresivo | Carrito con suscripción | La línea suscrita con el precio tachado y la frecuencia («cada 4 semanas») y el mensaje del umbral de envío | [Awwwards](https://www.awwwards.com/sites/dialed-coffee-company) | 2026-12-17 |
| [WatchHouse](https://watchhouse.com/cart) | sobrio | Página de carrito | Carrito vacío con salida clara («Tu carrito está vacío» y «Seguir comprando» al catálogo) | [Land-book](https://land-book.com/websites/53343-watchhouse-modern-coffee) | 2026-12-17 |

Los pasos de pago (dirección, envío, tarjeta) casi siempre son del proveedor;
para lo que sí diseñamos, la guía de Apple Pay de abajo.

## Antipatrones

- **Demasiado plano**: una tabla de líneas y un «Pagar» gris, sin umbral de
  envío, sin nota del pedido y sin el total en el botón.
- Estados incoherentes: «tu carrito está vacío» mientras el resumen muestra
  piezas y total.
- Botón de pagar que no lleva a ningún lado o monedas mezcladas entre carrito,
  checkout y términos.
- Pedir crear cuenta antes de comprar.
- Costo de envío que aparece recién en el último paso.

## Cómo se arma con nuestros tokens

- Cajón: el diálogo lateral de vrb (`z-overlay`, `shadow-overlay`,
  `radius-overlay`), que atrapa el foco y lo devuelve al cerrar (`docs/16` §2).
- Barra de progreso al envío gratis con `--vrb-brand` sobre `--vrb-muted`, con
  el texto («te faltan $120 para envío gratis») además de la barra.
- Botón de pagar con verbo y monto («Pagar $480»), `brand` pleno; en 375, fijo
  abajo (`z-sticky`).
- Nota del pedido y fecha de entrega **antes** del pago, como campos normales
  de vrb (ver [formularios](formularios.md)).
- Sobrio: todo neutro salvo la barra y el botón. Cálido: cabecera del cajón con
  tinte de marca del tema y miniaturas con fondo de ambiente. Expresivo:
  escalones de regalo como tarjetas de color pleno, aviso de «agregado» con la
  ilustración de la marca.

## Guías y CSS con soporte amplio

- Apple HIG, Apple Pay: <https://developer.apple.com/design/human-interface-guidelines/apple-pay>
  — no exigir cuenta antes de comprar, pedir los datos opcionales (dedicatoria,
  local de retiro) antes de empezar a pagar, y mostrar confirmación.
- `<dialog>` — Baseline ampliamente disponible: cajón accesible:
  <https://developer.mozilla.org/en-US/docs/Web/HTML/Element/dialog>
- `popover` — Baseline nuevo: detalle del envío o de una promoción.
- View transitions del mismo documento — Baseline nuevo: abrir el cajón, como
  mejora progresiva.
