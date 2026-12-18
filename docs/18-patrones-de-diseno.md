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
| Nivel visual | Sobrio, cálido o expresivo: qué hace cada uno con los tokens | §1 |
| `nivel_visual` y `## Referencias` en `diseno.md` | Lo declara quien aprueba el diseño; `make validar` avisa si falta | §3, plantilla `docs` |
| `/ux` | Para si el diseño no tiene nivel o le faltan referencias; anota qué se toma de cada una | `plugins/dev-agentes/skills/ux` §1b |
| `/revisar-ux` | Tablero: nuestras capturas de 375 y 1440 px al lado de las referencias, con calificaciones | `plugins/dev-agentes/skills/revisar-ux` §4b |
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

**Fuentes de referencias:**

| Fuente | Qué da | Acceso |
|---|---|---|
| [Land-book](https://land-book.com), [Lapa Ninja](https://www.lapa.ninja), [One Page Love](https://onepagelove.com), [Awwwards](https://www.awwwards.com) | Sitios en producción, por categoría | Gratis. Land-book y Lapa Ninja rechazan clientes automáticos: se miran en el navegador |
| [Godly](https://godly.website) | Sitios con mucho movimiento | Gratis; en dic. de 2026 `godly.website` redirige a recent.design |
| Mobbin y Refero | Pantallas de apps y flujos completos | Plan gratis limitado (sin flujos ni búsqueda completa); lo útil es de pago. Sólo si hay acceso: no se compra (fuera del alcance) |
| [Material 3](https://m3.material.io), [Apple HIG](https://developer.apple.com/design/human-interface-guidelines), [web.dev/Baseline](https://web.dev/baseline) | Guías de componentes y CSS con soporte amplio | Gratis |
| Envato Elements, ThemeForest | Inspiración | Ver §5: copiar una plantilla sólo con licencia |

Al elegir una referencia: que sea un sitio en producción (no un concepto: los
de Awwwards a veces lo son, y lo dicen en el pie), que cargue hoy, que no
muestre errores ni estados rotos, y de un giro o tamaño parecido al proyecto
cuando se pueda.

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
  `disenos/`.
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
| Permisos | Leer la web, escribir en `docs/patrones/` y `docs/18`, abrir un PR. Nada de merge ni de tocar otros archivos |
| Resultado | Un PR «docs(patrones): novedades del mes AAAA-MM» que revisa y fusiona una persona |

Lo que hace cada corrida:

1. **Referencias que caducaron**: corre `python
   scripts/comprobar-referencias.py`. Cada «caducada?» se abre a mano: si el
   sitio cerró, cambió de giro o ya no muestra lo que dice «Qué tomar», la
   reemplaza por otra de la misma variante y nivel; si sigue bien, actualiza
   la fecha de «Verificado».
2. **Patrones nuevos**: revisa lo publicado en el mes en Land-book, Lapa Ninja,
   One Page Love, Awwwards y Godly (y Mobbin y Refero sólo si hay acceso) y
   propone como máximo 5 referencias nuevas en las fichas donde haya menos de
   5 o donde una nueva sea claramente mejor, mezclando niveles. Si ve un patrón
   que el catálogo no cubre, lo propone en la descripción del PR, no crea la
   ficha.
3. **Cambios de las guías**: Material 3, Apple HIG y web.dev/Baseline. Anota
   en «Guías y CSS» de cada ficha las features que pasaron a Baseline
   (nuevo o ampliamente disponible) y que sirvan a ese patrón, con su fecha.
4. Agrega una entrada en «Novedades» (al final de este documento) con lo que
   cambió y por qué.
5. Respeta §5: ni una captura en el PR; sólo enlaces.

Prompt de la rutina (para pegarlo al crearla):

```text
Mantén vigente el catálogo de patrones de dev-plantillas (docs/18-patrones-de-diseno.md, §6).
1. Corre `python scripts/comprobar-referencias.py`; abre cada «caducada?» y reemplázala
   (misma variante y nivel) o actualiza su fecha de «Verificado».
2. Revisa lo nuevo del mes en Land-book, Lapa Ninja, One Page Love, Awwwards y Godly;
   propone hasta 5 referencias nuevas (sitios en producción, no conceptos) en las fichas
   de docs/patrones/ que lo necesiten, con el formato de docs/patrones/README.md.
3. Revisa novedades de Material 3, Apple HIG y web.dev/Baseline que sirvan a algún patrón.
4. Agrega la entrada del mes en «Novedades» de docs/18.
No subas capturas de terceros, no toques otros archivos y no hagas merge: abre un PR
«docs(patrones): novedades del mes AAAA-MM» con un resumen de qué cambió y por qué.
```

## 7. Piloto: dos-delicias

El primer proyecto que lo usa es dos-delicias: comparar el sitio actual con
el catálogo (tablero de §4 con referencias de hero, catálogo y ficha) y
alimentar el rediseño de su issue 027. El piloto lo lleva la sesión de ese
proyecto; lo que salga (criterios que faltan, referencias que no sirvieron) se
trae aquí como cambio a este documento o a las fichas.

## Novedades

- **2026-12**: primera versión del catálogo (10 fichas), con referencias
  verificadas entre el 2026-12-17 y el 2026-12-18.
