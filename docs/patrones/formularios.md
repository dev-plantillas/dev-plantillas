# Formularios

## Qué resuelve

Pedir datos o decisiones con el menor esfuerzo: elegir en vez de escribir,
saber cuánto falta, entender cada error y no perder nada al equivocarse.

| Variante | Cuándo |
|---|---|
| Varios pasos con tarjetas de imagen y resumen | Decisiones que se entienden mejor viendo (tipo, tamaño, sabor) |
| Configurador (cantidades por pieza) | Armar una caja o un pedido de varias piezas |
| Cotización por opciones con rangos | Pedidos para eventos o empresas: rangos en vez de texto libre |
| Búsqueda como formulario principal | Catálogo grande; el buscador es la puerta de entrada |
| Formulario corto en una pantalla | Contacto, suscripción, datos de envío |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [WatchHouse, suscripción](https://watchhouse.com/pages/subscription-builder) | sobrio | Varios pasos con tarjetas de imagen | Preguntas en lenguaje natural («¿para quién es?», «¿cómo lo preparas?»), elección única con tarjetas grandes en vez de selects, resumen vivo con subtotal y extras al final | [Land-book](https://land-book.com/websites/53343-watchhouse-modern-coffee) | 2026-12-17 |
| [SourBoys, arma tu caja](https://sour.gg/pages/build) | expresivo | Configurador | Botones − / + por pieza, pestañas de filtro, un indicador temático que da retroalimentación lúdica y un atajo («llena la caja con 4, 8 u 11») para quien no quiere elegir | [Awwwards](https://www.awwwards.com/sites/sour-boys) | 2026-12-17 |
| [Dialed for Teams](https://www.dialedcoffee.com/dialed-for-teams) | expresivo | Cotización por opciones | Cuatro preguntas obligatorias, todas de opción con rangos (tamaño, volumen, frecuencia), y un mensaje de éxito que dice qué pasa después y cuándo | [Awwwards](https://www.awwwards.com/sites/dialed-coffee-company) | 2026-12-17 |
| [Farmer Gracy](https://www.farmergracy.co.uk) | cálido | Búsqueda protagonista | El buscador en el hero, con un texto de ayuda que enseña qué se puede buscar | [Awwwards](https://www.awwwards.com/sites/farmer-gracy) | 2026-12-17 |

## Antipatrones

- **Demasiado plano**: campos grises idénticos con el placeholder como única
  etiqueta, sin agrupar y sin una sola elección visual.
- Mensajes de error o de éxito que se ven al cargar la página (están en el
  HTML y el CSS no los oculta).
- Varios pasos sin indicador de progreso («paso 3 de 9»).
- Texto libre donde hay pocas respuestas posibles (tamaño del equipo, número
  de invitados).
- Validar sólo al enviar y borrar lo escrito al fallar (`docs/16` §3).

## Cómo se arma con nuestros tokens

- Campos, grupos y mensajes de vrb: etiqueta visible siempre, ayuda debajo, el
  error reemplaza a la ayuda en el mismo lugar (sin saltos), con `danger` y
  texto que dice qué hacer (`docs/16` §4).
- Separación `gap-fields` (24) entre campos y `gap-section` entre bloques.
- Tarjetas de elección: radio accesible con su `label` como tarjeta (el área
  táctil es la tarjeta entera, `docs/16` §2), estado elegido con borde `brand`
  y marca, no sólo color.
- Sobrio: tarjetas con `--vrb-surface` y borde. Cálido: foto en cada tarjeta y
  resumen con tinte de marca del tema. Expresivo: el resumen o el indicador de
  progreso con color pleno y cifras grandes.
- Progreso: «Paso 2 de 4» en texto, además de la barra.

## Guías y CSS con soporte amplio

- Material 3, campos de texto: <https://m3.material.io/components/text-fields/guidelines>
  — el error reemplaza al texto de apoyo y dice cómo corregir.
- Apple HIG, ingreso de datos: <https://developer.apple.com/design/human-interface-guidelines/entering-data>
  — ofrecer opciones en vez de pedir texto, dejar claros los obligatorios.
- `:user-valid` / `:user-invalid` — Baseline ampliamente disponible: mostrar el
  error sólo después de que la persona tocó el campo:
  <https://developer.mozilla.org/en-US/docs/Web/CSS/:user-invalid>
- `field-sizing: content` — Baseline nuevo (jun. 2026): el área de la
  dedicatoria crece con el texto:
  <https://developer.mozilla.org/en-US/docs/Web/CSS/field-sizing>
- `:has()` — Baseline ampliamente disponible: estilar el grupo con error.
