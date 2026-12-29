# Patrones de diseño: catálogo vivo, nivel visual y comparación

`docs/16` dice qué reglas cumple una pantalla para ser **correcta**
(contraste, áreas táctiles, estados, textos). Este documento cubre lo que esas
reglas no ven: que la pantalla tenga **personalidad** y esté a la altura de lo
que hoy se hace bien.

**Problema.** Los diseños que generamos salían demasiado minimalistas: fondo
blanco, mucho espacio y nada de marca. Pasa porque se diseña sin referencias y
el modelo (o la persona con prisa) se va a lo más seguro.

**Principio.** Ninguna pantalla se diseña ni se revisa sin referencias reales.
Cada diseño declara **cuánta personalidad lleva** (nivel visual) y **contra qué
se compara** (3 referencias), y la revisión lo compara de verdad, lado a lado.

```
catálogo (docs/patrones)  →  diseno.md: nivel visual + 3 referencias  →  /ux (no avanza sin ellos)
                                                                          →  programar
                                                                          →  /revisar-ux: tablero de comparación → PR/MR
rutina mensual (§6): referencias vigentes, patrones nuevos, cambios de las guías → PR que revisa una persona
```

| Pieza | Qué hace | Dónde |
|---|---|---|
| Catálogo de patrones | Una ficha por patrón: qué resuelve, de 3 a 5 referencias reales, antipatrones y cómo se arma con nuestros tokens | §2, `docs/patrones/` |
| Fichas de redes | La misma ficha para contenido de redes y volantes, con tamaños y zonas seguras | §2b, `docs/patrones/redes/` |
| Fuentes de consulta | Dónde buscar referencias por tipo (web, apps, estilo, redes) y dónde pedir crítica | §2a |
| Nivel visual | Sobrio, cálido o expresivo: qué hace cada uno con los tokens | §1 |
| `nivel_visual` y `## Referencias` en `diseno.md` | Lo declara quien aprueba el diseño; `make validar` avisa si falta | §3, plantilla `docs` |
| `/ux` | Para si el diseño no tiene nivel o le faltan referencias (en un borrador los propone, §3); anota qué se toma de cada una | `plugins/dev-agentes/skills/ux` §1b |
| `/revisar-ux` | Tablero: nuestras capturas de 375 y 1440 px al lado de las referencias, con calificaciones | `plugins/dev-agentes/skills/revisar-ux` §4b |
| `frontend-design` en `/ux` | Con nivel cálido o expresivo, `/ux` la recomienda con un brief cerrado | `docs/16` §9 |
| Rutina mensual | Propuesta documentada; la crea Victor | §6 |

## 1. Nivel visual

Un producto declara uno de tres niveles. No es un tema ni una dirección de vrb
(`soft` o `editorial`, `docs/16` §1): la dirección fija radios, alturas y
sombras; el nivel fija **cuánto color de marca, fotografía y escala
tipográfica** usa la pantalla. Cualquier nivel se puede combinar con cualquier
dirección.

| Nivel | Para qué producto | Color de marca | Fotografía | Tipografía | Composición y movimiento |
|---|---|---|---|---|---|
| **Sobrio** | Paneles, herramientas internas, servicios profesionales, sitios institucionales | En la acción principal, acentos y estados; superficies neutras **con** `surface` y `muted` para agrupar (no todo sobre `bg`) | Al menos una imagen real en la portada y en las fichas | Escala hasta 36 px; jerarquía por peso y tamaño | Grilla regular; movimiento sólo para informar |
| **Cálido** | Comercio chico, comida, servicios a personas, marcas con historia | Tintes de la marca como fondo de secciones (alias del tema con `color-mix()`), acción en marca plena | Real y protagonista: producto, oficio, lugar | Fuente de títulos con carácter (del tema) hasta 48 px | Bloques que alternan fondo; alguna imagen a sangre |
| **Expresivo** | Lanzamientos, productos de consumo con personalidad fuerte, campañas | Bloques de color pleno, fondos oscuros o saturados | Recortada, ilustración propia, mundo de marca | 48 px o más, mayúsculas o pesos altos | Asimetría, elementos que rompen la grilla, movimiento con propósito (siempre con `prefers-reduced-motion`) |

- **Ninguno es «plano».** Un sobrio bien hecho tiene jerarquía, imagen y marca;
  lo que no tiene es ruido. «Demasiado plano» es un antipatrón en los tres
  niveles (§2).
- **El nivel sale de los tokens del tema**, no de la pantalla: el tinte, la
  fuente de títulos y los colores plenos se definen como alias de `--vrb-*` en
  el tema del producto (`docs/16` §1), y los componentes los leen. Si un nivel
  pide un token que vrb no trae, se agrega a vrb.
- **Contraste igual en los tres** (`docs/16` §2): un fondo de marca pleno
  necesita su `brand-fg`, y el texto sobre foto, un velo o una zona lisa.
- En Android el nivel se expresa con el `ColorScheme` y la `Typography` del
  tema (`primaryContainer` para los tintes, `displayLarge` para títulos).

## 2. Catálogo de patrones

Una ficha por patrón en [`docs/patrones/`](patrones/README.md):

| Patrón | Ficha |
|---|---|
| Hero / portada | [hero.md](patrones/hero.md) |
| Catálogo de productos | [catalogo.md](patrones/catalogo.md) |
| Ficha de producto | [ficha-de-producto.md](patrones/ficha-de-producto.md) |
| Carrito y checkout | [carrito-y-checkout.md](patrones/carrito-y-checkout.md) |
| Formularios | [formularios.md](patrones/formularios.md) |
| Panel y tablas | [panel-y-tablas.md](patrones/panel-y-tablas.md) |
| Navegación móvil | [navegacion-movil.md](patrones/navegacion-movil.md) |
| Estados vacíos y de error | [estados-vacios-y-error.md](patrones/estados-vacios-y-error.md) |
| Testimonios y confianza | [testimonios-y-confianza.md](patrones/testimonios-y-confianza.md) |
| Pie de página | [pie-de-pagina.md](patrones/pie-de-pagina.md) |

Cada ficha tiene:

- **Qué resuelve**, y cuándo usar cada variante.
- **De 3 a 5 referencias reales**: enlace, nivel, variante, qué tomar de cada
  una, en qué galería se encontró y la fecha en que se verificó. La captura es
  interna (§5).
- **Antipatrones**, siempre con «demasiado plano»: sin jerarquía, sin color de
  marca, sin fotografía.
- **Cómo se arma con nuestros tokens** (`docs/16` §1), por nivel.
- **Guías y CSS con soporte amplio**: Material 3, Apple HIG y lo que
  web.dev/Baseline ya da por disponible.

`python scripts/comprobar-referencias.py` revisa el formato de las fichas y
que cada referencia siga cargando (`--sin-red`: sólo el formato).

Dónde buscar referencias: §2a.

Al elegir una referencia: que sea un sitio en producción (no un concepto: los
de Awwwards a veces lo son, y lo dicen en el pie), que cargue hoy, que no
muestre errores ni estados rotos, y de un giro o tamaño parecido al proyecto
cuando se pueda.

## 2a. Fuentes de consulta

Por tipo de trabajo. «Acceso» dice lo que se sabe hoy; nada de pago se compra
desde una sesión (sólo si ya hay acceso).

**Web y tiendas**

| Fuente | Para qué | Acceso |
|---|---|---|
| [Land-book](https://land-book.com), [Lapa Ninja](https://www.lapa.ninja), [One Page Love](https://onepagelove.com), [Awwwards](https://www.awwwards.com), [Siteinspire](https://www.siteinspire.com) | Sitios en producción, por categoría | Gratis. Land-book y Lapa Ninja rechazan clientes automáticos: se miran en el navegador |
| [Godly](https://godly.website) | Sitios con mucho movimiento | Gratis; en dic. de 2026 `godly.website` redirige a recent.design |
| [Baymard Institute](https://baymard.com) | Carrito, checkout, ficha de producto y búsqueda en tiendas: investigación con usuarios | Artículos gratis; la base completa de guías es de pago |
| [NN/g](https://www.nngroup.com), [Laws of UX](https://lawsofux.com), [Smashing Magazine](https://www.smashingmagazine.com), [web.dev](https://web.dev) | Fundamentos y técnicas: usabilidad, patrones, CSS y rendimiento | Gratis |
| [Material 3](https://m3.material.io), [Apple HIG](https://developer.apple.com/design/human-interface-guidelines), [web.dev/Baseline](https://web.dev/baseline) | Guías de componentes y CSS con soporte amplio | Gratis |
| Envato Elements, ThemeForest | Inspiración | Ver §5: copiar una plantilla sólo con licencia |

**Apps y paneles**

| Fuente | Para qué | Acceso |
|---|---|---|
| [Mobbin](https://mobbin.com), [Refero](https://refero.design) | Pantallas de apps y flujos completos | Plan gratis limitado (sin flujos ni búsqueda completa); lo útil es de pago |
| [Page Flows](https://pageflows.com) | Flujos grabados de apps (registro, pago, alta) | De pago |

**Estilo**

| Fuente | Para qué |
|---|---|
| [Pinterest](https://www.pinterest.com), [Savee](https://savee.com), [Cosmos](https://www.cosmos.so), [Are.na](https://www.are.na) | Moodboards del proyecto (fase 2 de `docs/17`); un tablero por proyecto, privado si tiene material del cliente |
| [Fonts In Use](https://fontsinuse.com), [Typewolf](https://www.typewolf.com) | Tipografía en uso real: qué fuente, en qué pieza y con qué combina |
| [Realtime Colors](https://www.realtimecolors.com), [Coolors](https://coolors.co) | Probar una paleta sobre una página de ejemplo; el resultado se pasa a tokens del tema (`docs/16` §1), con su contraste |
| [The Dieline](https://thedieline.com), [BP&O](https://bpando.org), [Brand New](https://www.underconsideration.com/brandnew/) | Empaque, identidad y marca |

**Redes**

| Fuente | Para qué | Acceso |
|---|---|---|
| [Biblioteca de anuncios de Meta](https://www.facebook.com/ads/library/) | Anuncios activos de la competencia en Facebook e Instagram: país (México), palabra clave o anunciante, plataforma y tipo de medio | Gratis y sin cuenta. **No filtra por industria**: se busca por el giro como palabra clave («panadería», «pastelería») o por los competidores conocidos |
| [TikTok Creative Center](https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en) | Anuncios destacados (Top Ads) por región, **industria**, objetivo y periodo; tendencias de audios, hashtags y creadores | Gratis; la lista se ve sin cuenta y México está disponible. Algunos detalles piden iniciar sesión |
| Panel profesional de Instagram | Audios en tendencia (en la app, cuenta profesional del cliente) | Lo mira el cliente o quien administra su cuenta; nosotros no entramos a cuentas de clientes |
| Plantillas de [CapCut](https://www.capcut.com) y [Canva](https://www.canva.com) | Formatos de video y piezas que se están usando; se les pone el kit de marca (`docs/patrones/redes/README.md`) | Gratis con límites |
| Resúmenes de tendencias de [Later](https://later.com/blog/) y [Hootsuite](https://blog.hootsuite.com) | Qué formatos y audios están creciendo cada mes | Gratis |

**Comunidades para pedir crítica**

| Dónde | Notas |
|---|---|
| Reddit: [r/web_design](https://www.reddit.com/r/web_design/), [r/UI_Design](https://www.reddit.com/r/UI_Design/), [r/userexperience](https://www.reddit.com/r/userexperience/), [r/design_critiques](https://www.reddit.com/r/design_critiques/) | Cada una tiene reglas de publicación; se leen antes. Reddit bloquea los clientes automáticos: los nombres se revisan en el navegador antes de publicar |
| [Figma Community](https://www.figma.com/community), [Dribbble](https://dribbble.com), [Behance](https://www.behance.net), [Layers.to](https://layers.to) | Crítica de diseñadores; también sirven como galería |
| En español: [Domestika](https://www.domestika.org), [Crehana](https://www.crehana.com), [Platzi](https://platzi.com) | Comunidades de sus cursos |

**Regla: nunca se sube a una comunidad pública un diseño con datos de un
cliente o de la empresa sin permiso.** Para pedir crítica se usa una versión
con datos ficticios: nombre, logo, fotos, precios, textos y direcciones
inventados, y sin capturas de sistemas internos. Si el diseño es
reconocible aunque se cambien los datos (un rediseño de un sitio público), se
pide permiso al cliente y a Victor antes.

## 2b. Fichas de contenido para redes

Segunda familia del catálogo, en
[`docs/patrones/redes/`](patrones/redes/README.md), con el mismo formato que
las de §2. El `README.md` de la familia tiene los **tamaños y zonas seguras**
de cada red (revisados en las páginas oficiales) y las reglas comunes: la de
`docs/16` §10 (una imagen generada con IA no se presenta como producto real),
capturas sólo internas y nada se publica desde una sesión.

| Pieza | Ficha |
|---|---|
| Reel o TikTok de producto | [reel-de-producto.md](patrones/redes/reel-de-producto.md) |
| Carrusel de menú o catálogo | [carrusel-de-menu.md](patrones/redes/carrusel-de-menu.md) |
| Anuncio de temporada o promoción | [anuncio-de-temporada.md](patrones/redes/anuncio-de-temporada.md) |
| Historia con llamado a la acción | [historia-con-llamado.md](patrones/redes/historia-con-llamado.md) |
| Portada y perfil de página | [portada-y-perfil.md](patrones/redes/portada-y-perfil.md) |
| Volante o cartel imprimible | [volante-imprimible.md](patrones/redes/volante-imprimible.md) |

El nivel visual del proyecto (§1) vale también para sus redes: una marca cálida
en el sitio no es sobria en Instagram. `comprobar-referencias.py` revisa estas
fichas igual que las otras, pero Instagram y Facebook responden aunque la
publicación ya no exista: la rutina (§6) las abre en el navegador.

## 3. Nivel visual y referencias en el proyecto

En el repo de docs del proyecto (plantilla `docs`), cada `diseno.md` lleva:

```yaml
nivel_visual: calido     # sobrio | calido | expresivo
```

```markdown
## Referencias

- [Madie](https://madie.es) — hero — titular corto con la nota ★ pegada y foto de producto que rota
- [Farmer Gracy](https://www.farmergracy.co.uk) — catálogo — filtros por para qué lo quiere el cliente
- [Nettie's Bees](https://www.nettiesbees.com/products/raw-honey) — ficha — cómo se compra sin envío
```

- **Quién los elige:** quien prepara el prototipo (fase 2 de `docs/17`), del
  catálogo o de una galería, y quedan aprobados con el diseño (`docs/06`). Las
  3 referencias son del proyecto, aunque cada una cubra un patrón distinto.
- `make validar` avisa (no falla, para no romper diseños aprobados antes de
  este campo) si un diseño en revisión o aprobado no tiene nivel o tiene menos
  de 3 referencias. Un nivel que no sea uno de los tres sí es error.
- **`/ux` no avanza sin ellos** (§1b de la skill): para, avisa y puede proponer
  candidatos del catálogo, pero no los escribe; la sesión de un issue no toca
  `disenos/`. **Excepción: un borrador** (se pide explorar una pantalla, una
  campaña o una pieza de redes sin diseño aprobado): `/ux` propone nivel y
  referencias y sigue (§1d de la skill); se aprueban junto con el diseño.
- El nivel aparece en la página del diseño y en `_generado/disenos.md`.

## 4. Tablero de comparación

`/revisar-ux` (§4b de la skill) corre `scripts/tablero.sh` con las capturas de
la pantalla y el `diseno.md`:

- Captura la primera pantalla de cada referencia a 375 y 1440 px y la pone al
  lado de la nuestra (`tablero.html`, y una imagen por ancho para mirarla).
- Quien revisa califica de 1 a 5, contra el nivel declarado, **impacto
  visual**, **jerarquía**, **marca** y **legibilidad**, de la nuestra y de
  cada referencia. Un criterio en que las referencias promedian 2 puntos o más
  por encima de la nuestra queda marcado como brecha (⚠️) y es un hallazgo.
- Al PR/MR va `tablero.md`: la tabla de calificaciones con **enlaces** a las
  referencias y las notas. Las capturas de las referencias no (§5).

## 5. Capturas de terceros y licencias

- **Las capturas de sitios de terceros son referencia interna.** No se
  versionan (este repo es público y los de docs de proyecto se publican como
  sitio), no se adjuntan a un PR/MR, no se mandan a Gemini ni a otra IA
  externa y no se usan en prototipos que vea el cliente. Viven en la máquina de
  quien las toma (`~/.cache/dev-agentes/…` o la carpeta de salida de
  `/revisar-ux`, fuera del repo).
- **Las fichas sólo enlazan** y describen con palabras propias qué tomar.
- **Se toma la idea, no la pieza**: la jerarquía, el uso del color, el tipo de
  fotografía, la composición. Nunca textos, fotos, ilustraciones, logos ni
  código de la referencia.
- **Envato Elements y ThemeForest** sirven como inspiración. Copiar una
  plantilla (su HTML, CSS, imágenes o fuentes) sólo se vale con una licencia
  vigente que cubra ese uso y ese cliente, registrada en el proyecto; sin
  licencia, es una referencia más.
- Las fuentes tipográficas de una referencia no se copian: el tema del
  producto usa fuentes con licencia para web (`docs/16` §1).

## 6. Actualización mensual (propuesta)

**No está creada.** La crea Victor cuando la autorice (rutina programada de
Claude Code en la nube, `/schedule`). Esto es lo que haría:

| Campo | Propuesta |
|---|---|
| Cuándo | El día 1 de cada mes, 9:00 (America/Mexico_City): `0 9 1 * *`. No `0 9 1-7 * 1`: en cron, día del mes y día de la semana se suman (correría cada lunes) |
| Repo | `dev-plantillas/dev-plantillas`, rama `docs/novedades-patrones-AAAA-MM` |
| Permisos | Leer la web, escribir en `docs/patrones/` (también `redes/`) y `docs/18`, abrir un PR. Nada de merge ni de tocar otros archivos |
| Giros | Los de los proyectos activos, de una lista en el prompt que Victor mantiene (hoy: panadería y repostería, comida, comercio chico) |
| Resultado | Un PR «docs(patrones): novedades del mes AAAA-MM» que revisa y fusiona una persona |

Lo que hace cada corrida:

1. **Referencias que caducaron**: corre `python
   scripts/comprobar-referencias.py`. Cada «caducada?» se abre a mano: si el
   sitio cerró, cambió de giro o ya no muestra lo que dice «Qué tomar», la
   reemplaza por otra de la misma variante y nivel; si sigue bien, actualiza
   la fecha de «Verificado». Las referencias de `redes/` se abren siempre en
   el navegador: Instagram y Facebook responden aunque ya no existan.
2. **Patrones nuevos**: revisa lo publicado en el mes en Land-book, Lapa Ninja,
   One Page Love, Awwwards y Godly (y Mobbin y Refero sólo si hay acceso) y
   propone como máximo 5 referencias nuevas en las fichas donde haya menos de
   5 o donde una nueva sea claramente mejor, mezclando niveles. Si ve un patrón
   que el catálogo no cubre, lo propone en la descripción del PR, no crea la
   ficha.
3. **Redes, por giro**: para cada giro de los proyectos activos, busca en la
   [Biblioteca de anuncios de Meta](https://www.facebook.com/ads/library/)
   (país México, anuncios activos, el giro como palabra clave: no tiene filtro
   por industria) y en [TikTok Creative
   Center](https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en)
   (Top Ads, región México, la industria más cercana, últimos 30 días). Anota
   en la descripción del PR qué formatos se repiten (gancho, duración, texto en
   pantalla, promociones) y, si un ejemplo es claramente mejor que una
   referencia de `docs/patrones/redes/`, lo propone ahí. Un anuncio no es una
   referencia estable (deja de estar activo): se propone la cuenta de la marca,
   no el enlace al anuncio.
4. **Cambios de las guías**: Material 3, Apple HIG y web.dev/Baseline. Anota
   en «Guías y CSS» de cada ficha las features que pasaron a Baseline
   (nuevo o ampliamente disponible) y que sirvan a ese patrón, con su fecha.
   Para `redes/`, revisa los tamaños y zonas seguras de su `README.md` contra
   las páginas oficiales que enlaza.
5. Agrega una entrada en «Novedades» (al final de este documento) con lo que
   cambió y por qué.
6. Respeta §5: ni una captura en el PR; sólo enlaces.

Prompt de la rutina (para pegarlo al crearla):

```text
Mantén vigente el catálogo de patrones de dev-plantillas (docs/18-patrones-de-diseno.md, §6).
1. Corre `python scripts/comprobar-referencias.py`; abre cada «caducada?» y reemplázala
   (misma variante y nivel) o actualiza su fecha de «Verificado».
   Las de docs/patrones/redes/ ábrelas en el navegador aunque el script diga que cargan.
2. Revisa lo nuevo del mes en Land-book, Lapa Ninja, One Page Love, Awwwards y Godly;
   propone hasta 5 referencias nuevas (sitios en producción, no conceptos) en las fichas
   de docs/patrones/ que lo necesiten, con el formato de docs/patrones/README.md.
3. Para cada giro activo (<lista de giros>), revisa la Biblioteca de anuncios de Meta
   (México, activos, el giro como palabra clave) y TikTok Creative Center (Top Ads, México,
   la industria más cercana, 30 días). Resume en el PR los formatos que se repiten y propone
   cuentas de marca (no enlaces a anuncios) para docs/patrones/redes/ si mejoran una ficha.
4. Revisa novedades de Material 3, Apple HIG y web.dev/Baseline que sirvan a algún patrón,
   y los tamaños y zonas seguras de docs/patrones/redes/README.md contra sus fuentes.
5. Agrega la entrada del mes en «Novedades» de docs/18.
No subas capturas de terceros, no toques otros archivos y no hagas merge: abre un PR
«docs(patrones): novedades del mes AAAA-MM» con un resumen de qué cambió y por qué.
```

## 7. Piloto: dos-delicias

El primer proyecto que lo usa es dos-delicias: comparar el sitio actual con
el catálogo (tablero de §4 con referencias de hero, catálogo y ficha) y
alimentar el rediseño de su issue 027. El piloto lo lleva la sesión de ese
proyecto; lo que salga (criterios que faltan, referencias que no sirvieron) se
trae aquí como cambio a este documento o a las fichas.

Segundo piloto (issue #64): las fichas de `redes/` aplicadas al contenido de
temporada de dos-delicias (anuncio de temporada, carrusel de menú e historia
con llamado), con su nivel visual y su kit de marca. También lo lleva la
sesión de dos-delicias; desde este repo no se toca el suyo.

## Novedades

- **2026-12**: primera versión del catálogo (10 fichas), con referencias
  verificadas entre el 2026-12-17 y el 2026-12-18.
- **2026-12-25**: fuentes de consulta por tipo y comunidades para pedir crítica
  (§2a); familia de fichas de redes con 6 fichas, tamaños y zonas seguras
  (§2b); la rutina revisa también Meta Ad Library y TikTok Creative Center por
  giro (§6); `/ux` recomienda `frontend-design` con nivel cálido o expresivo
  (`docs/16` §9).
