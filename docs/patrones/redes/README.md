# Fichas de contenido para redes

Segunda familia del catálogo (`docs/18-patrones-de-diseno.md` §2b). Mismo
formato que las fichas de pantallas (`docs/patrones/README.md`): qué resuelve,
de 3 a 5 referencias reales, antipatrones y cómo se arma con los tokens de la
marca. La última sección cambia: en vez de «Guías y CSS» lleva **tamaños, zonas
seguras y guías** de cada red.

| Ficha | Pieza |
|---|---|
| [reel-de-producto.md](reel-de-producto.md) | Reel o TikTok de producto |
| [carrusel-de-menu.md](carrusel-de-menu.md) | Carrusel de menú o catálogo |
| [anuncio-de-temporada.md](anuncio-de-temporada.md) | Anuncio de temporada o promoción |
| [historia-con-llamado.md](historia-con-llamado.md) | Historia con llamado a la acción |
| [portada-y-perfil.md](portada-y-perfil.md) | Portada y perfil de página (Facebook, Instagram, TikTok) |
| [volante-imprimible.md](volante-imprimible.md) | Volante o cartel imprimible |

## Reglas de toda la familia

- **Referencias**: cuentas o publicaciones de marcas reales, abiertas en el
  navegador el día de «Verificado». Una cuenta (perfil) dura más que una
  publicación suelta; se enlaza la publicación sólo cuando el ejemplo es esa
  pieza. Las historias desaparecen en 24 h: se enlaza la cuenta y se describen
  sus **destacadas**.
- **`comprobar-referencias.py` ve menos aquí.** Instagram y Facebook responden
  200 aunque la cuenta o la publicación ya no exista, y TikTok a veces pide
  verificación: el script sólo detecta dominios caídos o vendidos. La rutina
  mensual (`docs/18` §6) abre estas referencias en el navegador.
- **Capturas sólo internas** (`docs/18` §5), igual que en las pantallas: ni en
  el repo, ni en un PR/MR, ni en Gemini, ni en una pieza que vea el cliente.
- **Imágenes generadas con IA** (`docs/16` §10): son referencia, no producto.
  Ninguna pieza publicada presenta una imagen generada como foto del producto,
  del platillo o del lugar. En un borrador para el cliente llevan la marca
  «Imagen de referencia».
- **Nada se publica desde una sesión.** Las piezas se entregan como archivo o
  plantilla (Canva, CapCut, Figma); publicar en redes lo hace el cliente o
  quien él autorice.
- **Fotos de personas**: sólo con su permiso, y nada que identifique la
  vivienda o la ubicación privada del cliente (`docs/16` §10).

## Tamaños y zonas seguras

Revisado el 2026-12-25 en las páginas oficiales enlazadas. Donde la red no
publica un número, se dice y se da la convención.

| Pieza | Tamaño de trabajo | Proporción | Zona segura | Fuente |
|---|---|---|---|---|
| Reel de Instagram o Facebook, historia | 1080 × 1920 (anuncios: 1440 × 2560 recomendado) | 9:16 | Libre de texto, logos y producto clave: **14 % arriba, 35 % abajo y 6 % a cada lado** (en 1080 × 1920: 269 px arriba, 672 abajo, 65 a los lados) | Meta, guía de anuncios: [Reels de Instagram](https://www.facebook.com/business/ads-guide/update/video/instagram-reels), [historias de Instagram](https://www.facebook.com/business/ads-guide/update/video/instagram-story), [historias de Facebook](https://www.facebook.com/business/ads-guide/update/video/facebook-story). Para publicaciones orgánicas Meta no da cifra: usamos la misma |
| Video de TikTok | 1080 × 1920 (mínimo oficial 540 × 960) | 9:16 | **Sin porcentaje fijo**: depende del largo del texto de la publicación y de los botones. TikTok da plantillas descargables y un [simulador](https://ads.tiktok.com/standalone-preview/home); usamos la de Meta (14/35/6) como mínimo y se prueba en el simulador | [Especificaciones de video](https://ads.tiktok.com/help/article/video-ads-specifications?lang=en) |
| Publicación y carrusel de Instagram | **1080 × 1440** (vertical máximo) | De 1.91:1 a 3:4 | La cuadrícula del perfil recorta al centro en 3:4 desde ene. de 2025; un carrusel admite hasta 20 piezas (anuncio de Instagram, ago. de 2024, citado por prensa; no hay página de ayuda) | [Ayuda de Instagram](https://help.instagram.com/1631821640426723). Anuncio en el feed: 4:5, 1440 × 1800 ([Meta](https://www.facebook.com/business/ads-guide/update/image/instagram-feed)) |
| Portada de página de Facebook | Subir 851 × 315 o más (mínimo 400 × 150), JPG sRGB de menos de 100 KB | Se ve 16:9 en computadora y **2.4:1 en celular** | Lo importante al centro: el recorte cambia por dispositivo y la foto de perfil tapa unos 40 px abajo a la izquierda en el celular | [Ayuda de Facebook](https://www.facebook.com/help/125379114252045) |
| Foto de perfil (Instagram, Facebook, TikTok) | Cuadrada, 400 × 400 o más | 1:1, se muestra en círculo | El logo dentro del círculo inscrito, con aire; legible a 40 px | Ninguna de las tres publica hoy un tamaño oficial para cuentas normales (las cifras que circulan, 320, 176 o 200 px, son de terceros) |
| Volante o cartel | Carta (21.6 × 27.9 cm), media carta (14 × 21.6 cm), A4 (21 × 29.7 cm) o A5 (14.8 × 21 cm) | — | **Rebase de 3 mm** por lado y **margen de seguridad de 3 mm** hacia dentro; CMYK; fotos a 300 dpi al tamaño final. Cada imprenta tiene su ficha: se confirma antes de mandar ([Saxoprint](https://www.saxoprint.co.uk/service-help/artwork-instructions) pide 2 mm, [MOO](https://www.moo.com/es-us/flyers/design-guidelines) unos 2 mm) | Fichas técnicas de las imprentas |

**Texto en video** (TikTok, [buenas prácticas](https://ads.tiktok.com/help/article/creative-best-practices?lang=en)):
el gancho va al principio (TikTok pide la propuesta en los primeros 3 s y el
gancho en los primeros 6; nuestra regla es más estricta: producto y gancho en
los primeros 2 s), con sonido, y si hay texto en pantalla, de 5 a 10 palabras
por segundo.

## Herramientas para armar las piezas

- **Canva** y **CapCut** (plantillas): se parte de una plantilla y se le pone
  el kit de marca del cliente (abajo). Una plantilla tal cual, con sus colores
  y fuentes, es el equivalente en redes de «demasiado plano».
- **Kit de marca**: los colores y fuentes salen del tema del producto
  (`docs/16` §1), no de la referencia. De `tokens.json` (o el `_tokens.scss`
  del tema) se pasan a Canva los valores de `brand`, `brand-fg`, `surface`,
  `muted`, el tinte del nivel cálido y la fuente de títulos. La fuente tiene
  que tener licencia para ese uso (las de Google Fonts sirven; una comercial
  con licencia sólo web, no).
- **Contraste igual que en pantalla** (`docs/16` §2): texto sobre foto con velo
  o zona lisa, y `brand-fg` sobre `brand`.
- `canvas-design` de Anthropic para volantes y carteles: ver `docs/16` §9.
