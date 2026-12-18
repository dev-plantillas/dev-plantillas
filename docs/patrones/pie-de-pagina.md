# Pie de página

## Qué resuelve

Cerrar la página con lo que alguien busca al llegar al fondo: cómo contactar,
dónde y cuándo, los legales y una última razón para quedarse (suscribirse,
seguir en redes). En un negocio local, el pie es el «visítanos».

| Variante | Cuándo |
|---|---|
| Columnas de enlaces + región e idioma | Sitio grande o con varios países |
| Pie «visítanos»: mapa, horario y pedidos | Negocio con local físico |
| Misión + suscripción + columnas | Marca de consumo con relato |
| Firma de marca a todo el ancho | Nivel expresivo: el nombre como cierre |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Stripe](https://stripe.com/) | sobrio | Columnas + región e idioma | Cuatro columnas con separadores finos, suscripción y selector de país e idioma: la estructura base que luego se calienta | directo | 2026-12-18 |
| [Fishwife](https://eatfishwife.com/) | cálido | Misión + suscripción + columnas | Un sello ilustrado de la marca, suscripción en pastilla, una frase de misión en serif grande, cuatro columnas y una franja final de color con los legales | [Lapa Ninja](https://www.lapa.ninja/post/eatfishwife-2/) | 2026-12-18 |
| [Madie](https://madie.es/) | cálido | Pie «visítanos» | Pie en el color de la marca con un mapa estilizado en esos colores y «abrir en Mapas», tarjeta con horario por día, teléfono, correo de pedidos y redes; el mejor modelo para un negocio chico | [One Page Love](https://onepagelove.com/madie) | 2026-12-18 |
| [Càphê Roasters](https://capheroasters.com/) | expresivo | Firma a todo el ancho | Fondo de color sólido con dirección y horario, enlaces en mayúsculas gruesas y el nombre de la marca a todo el ancho como cierre | [Lapa Ninja](https://www.lapa.ninja/post/caphe-roasters/) | 2026-12-18 |
| [Tony's Chocolonely](https://tonyschocolonely.com/) | expresivo | Voz de marca hasta el final | Un titular de cartel en el pie, suscripción con texto propio, columnas y los sellos de certificación ahí mismo | directo | 2026-12-18 |

## Antipatrones

- **Demasiado plano**: pie gris claro con cuatro columnas de enlaces de 14 px
  y «© 2026», igual a cualquier plantilla.
- En un negocio local, dirección, horario y WhatsApp escondidos detrás de
  «Contacto».
- Datos de relleno publicados («[Dirección]», «Punto de entrega 2»): la prueba
  del CI los detiene (`docs/17` §7).
- Aviso de privacidad o términos que faltan cuando el sitio pide datos.
- Pies pesados: listas enormes (todos los países del selector) en el HTML de
  cada página.

## Cómo se arma con nuestros tokens

- Grilla con CSS propio y `--vrb-space-*`; en 375 las columnas pasan a
  acordeones (`<details name="pie">`) o a una sola columna, con enlaces de 44
  px de alto (`docs/16` §2).
- Horario con `<time>` y formato `es-MX` (`docs/16` §4); teléfono y WhatsApp
  como enlaces `tel:` y `https://wa.me/`.
- Mapa: imagen estática estilizada con enlace a la app de mapas (sin iframe de
  terceros que rastree; `docs/16` §7 para lo externo).
- Sobrio: `--vrb-surface` y texto `--vrb-muted-fg` con contraste comprobado.
  Cálido: fondo con tinte o con el color de marca del tema y `brand-fg`, frase
  de misión con la fuente de títulos. Expresivo: `brand` pleno y el nombre de
  la marca a todo el ancho (`font-size` con `clamp()` y unidades de
  contenedor).

## Guías y CSS con soporte amplio

- GOV.UK, pie de página: <https://design-system.service.gov.uk/components/footer/>
  — pie sobrio y accesible de referencia.
- Grid y container queries — Baseline ampliamente disponible: columnas que se
  reacomodan según el ancho del pie:
  <https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_containment/Container_queries>
- `<details name>` — Baseline nuevo (sep. 2024): acordeones exclusivos del pie
  en celular: <https://developer.mozilla.org/en-US/docs/Web/HTML/Element/details>
