# Volante o cartel imprimible

## Qué resuelve

Que alguien que pasa a 2 o 3 metros **lea el mensaje principal sin acercarse**
y, si le interesa, se lleve cómo contactar. Es la pieza que llega a quien no
sigue la cuenta: la colonia, la escuela, el mostrador.

| Variante | Cuándo |
|---|---|
| Titular enorme + datos abajo | Cartel en la calle o en un tablero: se lee de lejos |
| Volante de mano con menú o precios | Se reparte o se deja en el mostrador; se lee de cerca |
| Evento o apertura con fecha | Inauguración, venta especial, temporada |
| Con tiras desprendibles o código QR | Tablero comunitario: la gente se lleva el contacto |

## Referencias

| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [«Help bring Taco home!»](https://fontsinuse.com/uses/16842/help-bring-taco-home-flyer) | expresivo | Titular enorme + tiras desprendibles | Cuatro palabras en mayúsculas que ocupan dos tercios del cartel, a dos tintas (amarillo y negro); foto real abajo y tiras con el teléfono para llevarse: se entiende desde la acera | [Fonts In Use](https://fontsinuse.com/search?terms=flyer) | 2026-12-25 |
| [Cartel de apertura de una tienda temporal](https://fontsinuse.com/uses/60951/pop-up-store-opening-poster) | cálido | Evento o apertura con fecha | Una sola tinta (rojo) impresa en risografía: barata y con carácter; la fecha de apertura en un recuadro, los días en letra manuscrita y un sello «open everyday» | [Fonts In Use](https://fontsinuse.com/search?terms=opening+poster) | 2026-12-25 |
| [«Soft Drinks»](https://fontsinuse.com/uses/59599/soft-drinks-flyer) | cálido | Evento con fecha | Dos tintas, siluetas como única imagen y la fecha y hora arriba a la izquierda, donde se empieza a leer; el nombre del evento girado a lo largo del borde | [Fonts In Use](https://fontsinuse.com/search?terms=flyer) | 2026-12-25 |

## Antipatrones

- **Demasiado plano**: hoja carta con texto negro centrado en una fuente del
  sistema, sin imagen, sin color de marca; o al contrario, diez tipografías y
  todo el texto del mismo tamaño.
- Más de un mensaje principal; datos de contacto en letra chica o sin
  forma de contacto.
- Texto o logo pegados al corte: sin margen de seguridad la imprenta lo
  corta.
- Fondo a sangre sin rebase: queda un filo blanco al cortar.
- Imágenes de redes (72 ppp, RGB) mandadas a imprimir: salen pixeladas y con
  otros colores.
- Código QR sin probar, o que apunta a un enlace que caduca.
- Foto generada con IA presentada como el producto o el lugar (`docs/16`
  §10).

## Cómo se arma con nuestros tokens

| Nivel | Fondo | Tipografía | Imagen | Contacto |
|---|---|---|---|---|
| Sobrio | Blanco o `surface` del tema; `brand` en una franja | Fuente de títulos del tema, jerarquía de 3 tamaños | Una foto real del producto | Teléfono o QR grande, abajo |
| Cálido | Tinte de marca a sangre (convertido a CMYK) | Fuente de títulos con carácter, grande | Foto real protagonista o una sola tinta | Sello o banda con `brand` |
| Expresivo | `brand` pleno, o una o dos tintas planas | Titular que ocupa medio cartel | Producto recortado, ilustración propia o siluetas | Tiras desprendibles o QR enorme |

- Los colores del tema están en sRGB: para imprimir se convierten a CMYK con
  el perfil que pida la imprenta y se pide una prueba impresa; un `brand` muy
  saturado (verdes, naranjas fluorescentes) cambia al imprimir.
- Titular legible a 3 m: unos 3 cm de altura de letra en carta.
- Imprimir a una o dos tintas (risografía, serigrafía) es más barato y en el
  nivel cálido o expresivo da carácter: se eligen tintas cercanas a `brand`.
- Contraste de `docs/16` §2 también en papel: texto sobre foto con velo o zona
  lisa.

## Tamaños, zonas seguras y guías

- Carta 21.6 × 27.9 cm, media carta 14 × 21.6 cm, A4 21 × 29.7 cm, A5
  14.8 × 21 cm.
- Rebase de 3 mm por lado, margen de seguridad de 3 mm, CMYK, fotos a 300 dpi
  al tamaño final, PDF con las fuentes incrustadas. Cada imprenta tiene su
  ficha (`README.md`): se confirma antes de mandar.
- `canvas-design` (Anthropic) para explorar la composición: ver `docs/16` §9.
