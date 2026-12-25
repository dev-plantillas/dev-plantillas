# Historia con llamado a la acción

## Qué resuelve

Llevar a alguien **de mirar a hacer algo** (pedir, escribir, reservar, ver el
menú) en una pieza que dura 24 horas, y dejar lo que sirve siempre en
**destacadas** que funcionan como un menú fijo del perfil.

| Variante | Cuándo |
|---|---|
| Historia con enlace o sticker | Pedido en línea, WhatsApp, reservación |
| Serie corta (3 a 5 historias) | Novedad o promoción que necesita contexto |
| Destacadas como menú del perfil | Información que se consulta siempre: menú, precios, cómo pedir, ubicación |
| Encuesta o pregunta | Elegir el sabor de la semana, juntar opiniones |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Blue Bottle Coffee](https://www.instagram.com/bluebottle/) | sobrio | Destacadas como menú | Una destacada por bebida («Espresso» y las demás): el perfil se recorre como una carta; portadas fotográficas con la misma paleta oscura | directo | 2026-12-25 |
| [Glossier](https://www.instagram.com/glossier/) | cálido | Destacadas por campaña | Destacadas por campaña o producto («Holiday», «Pink Capsule», «Solo») con portadas fotográficas en la paleta rosa: la historia de cada lanzamiento sigue disponible después de 24 h | directo | 2026-12-25 |
| [Crumbl](https://www.instagram.com/crumbl/) | expresivo | Destacadas como menú | Portadas ilustradas con un solo dibujo cada una («This Week», «Value Menu», «Start Here»): se leen a tamaño miniatura y dicen qué hay adentro; «Start Here» explica cómo pedir | directo | 2026-12-25 |

## Antipatrones

- **Demasiado plano**: texto blanco sobre un color liso de la app, sin foto,
  sin marca; o una captura de pantalla de otra publicación.
- Llamado a la acción sin enlace o sin decir cómo («Pídelo ya» y nada más).
- Sticker, enlace o texto en la franja superior (nombre de la cuenta, barra
  de progreso) o en el 35 % inferior (respuesta y botones): zona segura en
  `README.md`.
- Más de una acción por historia.
- Destacadas con portadas de la primera historia que se subió (caras
  recortadas, texto cortado): no se lee qué hay en cada una.
- Datos de contacto personales de quien atiende el negocio, o la ubicación de
  una casa particular (`docs/16` §10).

## Cómo se arma con nuestros tokens

| Nivel | Fondo | Texto | Acción | Portadas de destacadas |
|---|---|---|---|---|
| Sobrio | Foto real o `surface` del tema | Fuente de texto del tema, una frase | Sticker de enlace con la acción en verbo; nada más compite | Foto del producto o del lugar, misma luz |
| Cálido | Tinte de marca (`--marca-superficie`) o foto a sangre con velo | Fuente de títulos con carácter | Banda `brand` con `brand-fg` sobre el sticker | Tinte de marca con un ícono o foto recortada |
| Expresivo | `brand` pleno o colores saturados del tema | Grande, mayúsculas, con movimiento | La acción es lo más grande de la pieza | Ilustración propia, un dibujo por destacada |

- Todo dentro de la zona segura 9:16 (`README.md`). La acción va en el tercio
  central, a la altura del pulgar.
- El texto de la acción sigue `docs/16` §4: verbo + objeto («Pide tu rosca»,
  «Escríbenos por WhatsApp»).
- Portadas de destacadas: 1080 × 1920 con el motivo centrado en un círculo de
  unos 400 px; se arman en una sola plantilla con el kit de marca.

## Tamaños, zonas seguras y guías

- 9:16, 1080 × 1920; 14 % arriba, 35 % abajo, 6 % a los lados (`README.md`).
- Meta, historias de Instagram: <https://www.facebook.com/business/ads-guide/update/video/instagram-story>
- Meta, historias de Facebook: <https://www.facebook.com/business/ads-guide/update/video/facebook-story>
