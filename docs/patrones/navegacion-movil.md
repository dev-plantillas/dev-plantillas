# Navegación móvil

## Qué resuelve

Llegar a cualquier parte con el pulgar en 375 px, sin que el menú esconda lo
que más se busca (comprar, el horario, el carrito) detrás de tres toques.

| Variante | Cuándo |
|---|---|
| Barra inferior de 3 a 5 destinos | App o sitio que se usa seguido, con pocos destinos de primer nivel |
| Menú a pantalla completa con acordeones | Sitio con varias secciones y subniveles |
| Menú con la información del local | Negocio con tienda física: horario, dirección y WhatsApp a un toque |
| Menú con productos estrella | Catálogo corto: la foto del producto ya es navegación |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Stripe](https://stripe.com/) | sobrio | Pantalla completa con acordeones | Filas que se abren con un chevron claro, separadores finos y las dos acciones fijas abajo, donde llega el pulgar | directo | 2026-12-18 |
| [Airbnb](https://www.airbnb.com/) | sobrio | Barra inferior | Tres destinos con icono **y** etiqueta, el activo en color de marca; en una tienda chica: Inicio, Menú, Carrito, Cuenta. No tomar el aviso promocional que tapa la página al cargar | directo | 2026-12-18 |
| [Levain Bakery](https://levainbakery.com/) | cálido | Pantalla completa con tipografía grande | Fondo crema, enlaces en tipografía enorme de color de marca, un elemento destacado de temporada con ilustración y «comprar galletas» fijo abajo dentro del menú | directo | 2026-12-18 |
| [Madie](https://madie.es/) | expresivo | Menú con la información del local | Capa de color de marca con tres enlaces gigantes y, en el mismo menú, contacto (Instagram, WhatsApp, correo), dirección, horario y selector de idioma | [One Page Love](https://onepagelove.com/madie) | 2026-12-18 |
| [Graza](https://www.graza.co/) | expresivo | Menú con productos estrella | Cajón a pantalla completa en el color de la marca con la sección de tienda mostrando tarjetas con foto del producto | directo | 2026-12-18 |

## Antipatrones

- **Demasiado plano**: la hamburguesa abre una lista blanca de enlaces de 16
  px, sin jerarquía, sin un acento de marca y sin acción principal.
- Barra inferior con iconos sin etiqueta o con más de 5 destinos.
- Un aviso promocional o un «descarga la app» que tapa la navegación al cargar.
- Menú que no atrapa el foco, no cierra con Escape o deja desplazar la página
  de atrás.
- En un negocio local, horario y dirección sólo en el pie.

## Cómo se arma con nuestros tokens

- Cajón o pantalla completa: diálogo de vrb (`z-modal`, `radius-overlay`),
  foco atrapado y devuelto al botón que lo abrió (`docs/16` §2), fondo
  bloqueado con `inert`.
- Barra inferior: alto mínimo de 56 px (48 dp en Android), cada destino con
  icono y etiqueta, activo con `--vrb-brand` y además un indicador de forma;
  margen inferior con `env(safe-area-inset-bottom)`.
- Sobrio: menú sobre `--vrb-surface`, enlaces a 18–20 px, la acción principal
  `brand` fija abajo. Cálido: fondo con tinte de marca del tema y enlaces a 30
  px con la fuente de títulos. Expresivo: fondo `brand` pleno con `brand-fg`,
  enlaces a 36–48 px, fotos de producto o información del local en el menú.
- Los acordeones del menú con `<details>` de vrb; el botón del menú con nombre
  accesible («Abrir menú») y `aria-expanded`.

## Guías y CSS con soporte amplio

- Material 3, barra de navegación: <https://m3.material.io/components/navigation-bar/guidelines>
- Material 3, cajón de navegación: <https://m3.material.io/components/navigation-drawer/guidelines>
- Apple HIG, barras de pestañas: <https://developer.apple.com/design/human-interface-guidelines/tab-bars>
  — la barra es para navegar, no para acciones; siempre visible; etiquetas de
  una palabra; evitar la pestaña «Más».
- `<dialog>`, `inert`, `env(safe-area-inset-*)` y unidades `dvh`/`svh` —
  Baseline ampliamente disponible.
- `popover` y `@starting-style` — Baseline nuevo: animar la entrada del menú,
  con `prefers-reduced-motion`.
