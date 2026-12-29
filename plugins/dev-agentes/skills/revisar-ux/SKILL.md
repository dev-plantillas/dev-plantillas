---
name: revisar-ux
description: Revisa cualquier pieza visual antes del MR/PR o de entregarla — pantalla, sección de un sitio, landing, campaña, post, historia o carrusel de redes, volante o cartel. Capturas con Playwright a 375, 768 y 1440 px, axe (WCAG 2.1 AA), áreas táctiles, desborde, los 5 estados, heurísticas de Nielsen, tablero de comparación contra las 3 referencias del diseño y, si gemini está disponible, una crítica independiente; en redes e impresos, tamaño, zona segura y legibilidad. Deja calificaciones y hallazgos en el PR/MR o en la respuesta. Usar al terminar una pantalla, sección o cambio visual, antes de abrir el MR/PR, antes de entregar una campaña, un post o un volante (también en borrador), o cuando el usuario pide "revisá la UX", "¿se ve bien en celular?", "¿cómo quedó el post?".
---

# /revisar-ux

Revisa con criterios (`docs/16-diseno-y-ux.md` de dev-plantillas), no a ojo. Lo
medible lo mide un script; tu trabajo es mirar las capturas y juzgar lo que el
script no ve. Nunca digas que algo pasa sin haber visto su resultado.

## 0. Datos de prueba, siempre

Las capturas se toman con **datos ficticios o de QA**: el servidor local con el
API simulado (los e2e de `angular-app` usan `page.route`), el ambiente de QA o
datos semilla. Si la pantalla muestra datos reales de alumnos, escuelas o
clientes, **no la captures**: cambia a datos de prueba o para y avisa. Las
capturas van al PR y, si aplica, a Gemini.

## 1. Qué revisar

- Las pantallas que cambió el issue (rutas del diff) y su diseño aprobado
  (`version_aprobada` de `docs/contenido/disenos/<slug>/`), si hay. Un borrador
  se compara con el nivel y las referencias que propuso `/ux`.
- Levanta el front si no está arriba (`npm start`, `npm run dev`, `npm run
  preview`) y arma la lista de URLs. Incluye, si se pueden forzar con una ruta o
  un parámetro del mock, las URLs de los estados vacío, error y parcial.

## 1b. Si no es una pantalla: post, historia, carrusel, volante o cartel

Se revisa la pieza exportada (PNG; un PDF se pasa antes a PNG), contra su ficha
y la tabla de tamaños de `docs/patrones/redes/` de dev-plantillas:

1. **Envuélvela en una página**, una por pieza, fuera del repo, para usar los
   mismos scripts:

   ```html
   <!doctype html><html lang="es"><meta charset="utf-8"><title>post-1</title>
   <meta name="viewport" content="width=device-width">
   <body style="margin:0"><main><h1 style="position:absolute;opacity:0">post-1</h1>
   <img src="post-1.png" alt="post-1" style="display:block;margin:auto;max-width:100%;max-height:100vh"></main>
   ```

   Pásale a `capturas.sh` (§2) la URL `file:///…/post-1.html`: la captura de 375
   px muestra cómo se ve en un celular. El tablero (§4b) y Gemini (§5)
   funcionan igual con esa salida.
2. **axe no ve el texto dentro de una imagen**: un PASS ahí no dice nada del
   contraste. Mídelo con los colores de texto y fondo de la pieza; si se armó en
   HTML, corre además `capturas.sh` sobre ese HTML con `--anchos <ancho de la
   pieza>`. Sobre una foto, el texto necesita velo o zona lisa.
3. **Mira y anota**: tamaño y proporción correctos, nada importante fuera de la
   zona segura, texto legible a 375 px, un solo llamado a la acción, y precio,
   fecha, teléfono y vigencia iguales a los que dio el cliente. En un impreso,
   también rebase, margen de seguridad, CMYK y 300 dpi.
4. **No aplican** áreas táctiles, los 5 estados ni foco y teclado: «n/a». De
   Nielsen (§4), sólo 2, 4, 6 y 8. Las imágenes (§3, punto 7) y el tablero
   (§4b) sí.
5. Muchas referencias de redes piden iniciar sesión y su captura sale con ese
   aviso: míralas en el navegador antes de calificarlas, o déjalas sin calificar
   y dilo.
6. Sin PR/MR, el reporte (§6) va en la respuesta. Si es un **borrador**, dilo
   arriba: revisado no quiere decir aprobado.

## 2. Capturas, axe, áreas táctiles y desborde

```bash
bash "<directorio de esta skill>/scripts/capturas.sh" --salida <dir> <url> [url...]
```

- `<dir>`: fuera del repo o ignorado por git (p. ej. el scratchpad o
  `.revisar-ux/`), salvo que el proyecto versione las capturas.
- La primera vez instala `playwright` y `@axe-core/playwright` en
  `~/.cache/dev-agentes/revisar-ux` (no toca el `package.json` del proyecto) y
  baja Chromium. Si falla la instalación, repórtalo; no instales otra cosa sin
  preguntar.
- Escribe, por página y ancho: `<pagina>-<ancho>.png` (página completa),
  `<pagina>-<ancho>-pantalla.png` (primera pantalla, del alto del viewport) y,
  si la página mide más de dos pantallas, `<pagina>-<ancho>-corte-N.png`
  (cortes de 1500 px). Además `axe.json` y `resumen.md` (tabla lista para el
  PR). Imprime `RESULT PASS|FAIL` con cuántas capturas salieron, cuántas no
  cargaron y cuántas violaciones serias o críticas hay: FAIL = alguna de esas
  violaciones o una URL que no cargó. «0 de N capturas» = el servidor no está
  arriba o la URL está mal: arréglalo antes de seguir.
- **Áreas táctiles** en `resumen.md`, una línea por componente (lo que se
  repite en cada página y ancho, como la cabecera y el pie, sale una vez con
  «en todas las capturas»): controles de menos de 44 px (⚠️), enlaces en línea
  fuera de una frase (migas, menús) que no cumplen WCAG 2.5.8 —menos de 24 px
  sin 24 px de espacio— (⚠️) y enlaces en línea que cumplen 2.5.8 pero miden
  menos de 44 px (recomendación, no bloquea). No cuentan lo oculto o fuera de la
  página (un skip link hasta recibir foco) ni los enlaces dentro de una frase;
  un campo con `<label>` se mide con su label. Son avisos: no cambian el exit.
- `--anchos 320,375,768,1024,1440` si el diseño tiene más cortes.

## 3. Mira las capturas

Qué abrir (con Read): una captura completa de una página larga se reduce
hasta no leerse (5.500 px de alto quedan en ~170 px de ancho).

| Para | Abre |
|---|---|
| Lo que se ve al entrar: jerarquía, acción principal, textos | `-pantalla.png` de cada ancho |
| El resto de una página larga | sus `-corte-N.png`, empezando por 375 px |
| Una página corta (no hay cortes) | la completa `<pagina>-<ancho>.png` |
| Estructura general, sólo como mapa | la completa, sabiendo que no se lee el texto |

Revisa, en este orden:

1. **Contra el diseño aprobado**: misma estructura, jerarquía y componentes.
   Las diferencias se listan, aunque parezcan mejoras.
2. **Responsive**: a 375 px la acción principal se ve sin buscarla y nada se
   corta ni se encima; a 768 y 1440 el espacio se aprovecha (sin líneas de texto
   de 150 caracteres ni tarjetas estiradas).
3. **Los 5 estados** (`docs/16` §3): cuáles capturaste, cuáles faltan y si cada
   uno dice qué pasó y qué hacer. En un **sitio estático de contenido** (blog,
   landing, portafolio, sin datos que carguen ni formularios): «estados n/a;
   revisa la 404» — captura la 404 y comprueba que diga qué pasó y lleve a
   algún lado. Un formulario de contacto sí tiene error y éxito.
4. **Textos** (`docs/16` §4): botones con verbo, errores que dicen qué hacer,
   un solo trato (tú o usted).
5. **Tokens**: en el diff, ningún color, tamaño, radio, sombra ni `z-index`
   literal fuera de `--vrb-*` (o del tema en Android).
6. **Foco y teclado**: si cambió un formulario o un diálogo, recórrelo con Tab
   en el navegador (orden, foco visible, Escape cierra, el foco vuelve).
7. **Imágenes** (`docs/16` §10): una imagen generada que se muestra como foto
   del producto o del lugar es un hallazgo; también una marca registrada o un
   personaje con derechos en una foto publicada. Si no sabes si es real,
   pregúntalo en el reporte en vez de suponerlo.

## 4. Heurísticas de Nielsen

Para cada una, ✅ o el hallazgo concreto con captura y zona. No rellenes: si no
aplica, «n/a». En un sitio de contenido sin formularios, la 5 (prevenir
errores) y la 9 (recuperarse de errores) suelen ser n/a salvo por la 404 y la
búsqueda; dilo así en vez de inventar un hallazgo.

1. Visibilidad del estado del sistema · 2. Relación con el mundo real (palabras
del usuario) · 3. Control y libertad (deshacer, cancelar, volver) · 4.
Consistencia y estándares · 5. Prevención de errores · 6. Reconocer antes que
recordar · 7. Flexibilidad y eficiencia · 8. Diseño estético y minimalista · 9.
Ayudar a reconocer, diagnosticar y recuperarse de errores · 10. Ayuda y
documentación.

## 4b. Tablero de comparación contra las referencias

Las reglas de §3 y §4 dicen si la pantalla es correcta, no si tiene el nivel
visual que se pidió. Para eso se compara con las 3 referencias del diseño
(`nivel_visual` y `## Referencias` del `diseno.md`, `docs/18` de
dev-plantillas):

```bash
bash "<directorio de esta skill>/scripts/tablero.sh" --salida <dir>/tablero \
  --nuestras <dir> --diseno <docs>/contenido/disenos/<slug>/diseno.md
```

- `--nuestras` es la carpeta de §2: toma las `-pantalla.png` de 375 y 1440 px.
  Captura la primera pantalla de cada referencia en los mismos anchos (en
  `<dir>/tablero/referencias/`; se reutilizan, `--recapturar` las renueva) y
  escribe `tablero.html` (todo junto), `tablero-375.png` y `tablero-1440.png`
  (nuestra a la izquierda, con borde azul, y las referencias al lado) y
  `tablero.md`. Sin diseño con referencias, `--ref "Nombre|https://..."`
  (repetible; así se pasan las propuestas de un borrador, `/ux` §1d); sin
  ninguna referencia sale con 2: el diseño no está listo (`/ux` §1b).
- **Mira `tablero-375.png` y `tablero-1440.png`** con Read y califica de 1 a 5
  nuestra pantalla y cada referencia en cuatro criterios:

  | Criterio | Qué mira | 1 | 5 |
  |---|---|---|---|
  | `impacto` | Qué tan memorable es la primera pantalla | Plana: fondo blanco, texto y un botón | Se reconoce y se recuerda |
  | `jerarquia` | Si se sabe qué leer primero y qué hacer | Todo pesa igual | Un foco claro y una acción principal |
  | `marca` | Color, tipografía y fotografía del producto | Genérica, podría ser de cualquiera | Inconfundible, coherente con el nivel visual |
  | `legibilidad` | Leer y escanear sin esfuerzo (lo medible ya lo dijo axe) | Cuesta leer | Se lee de un vistazo |

  Califica contra el **nivel visual** del diseño: un `sobrio` no pierde puntos
  por no ser expresivo, pero tampoco puede quedar plano.
- Escribe las notas en un JSON y vuelve a correr con `--calificaciones`:

  ```json
  { "nuestra": {"impacto": 2, "jerarquia": 3, "marca": 2, "legibilidad": 4},
    "referencias": {"https://ref-a.example": {"impacto": 5, "jerarquia": 4, "marca": 5, "legibilidad": 4}},
    "notas": ["Demasiado plano: sin fotografía ni color de marca en la primera pantalla (docs/patrones/hero.md)"] }
  ```

  Las claves de `referencias` son las URL tal cual están en el `diseno.md`.
  `tablero.md` marca ⚠️ cada criterio en que las referencias promedian 2 puntos
  o más por encima de la nuestra: es un hallazgo (⚠️), con qué tomar de la
  referencia que mejor sale, no algo que se esconde.
- **Las capturas de las referencias son de terceros: material interno.** No se
  suben al PR/MR, no se versionan y no se mandan a Gemini; al PR va sólo
  `tablero.md`, que enlaza las referencias.

## 5. Crítica independiente de Gemini (opcional)

Sólo si las capturas tienen datos de prueba (§0). **Escribe tu revisión (§3,
§4 y §4b) antes** y no se la pases: Gemini recibe sólo las imágenes y el contexto de
la pantalla.

```bash
bash "<directorio de esta skill>/scripts/gemini-critica.sh" \
  --contexto "<quién la usa, qué tarea resuelve y qué es interactivo>" \
  --salida <dir>/gemini.md <dir>/*-pantalla.png <dir>/*-375-corte-*.png
```

- **Contexto**: además de quién y para qué, di **qué es interactivo y qué no**
  («los chips de categoría son etiquetas, no filtros»; «"Pedir" abre
  WhatsApp»). Gemini sólo ve imágenes: sin eso marca como defecto un chip que
  no se puede tocar.
- **Qué mandar**: las `-pantalla.png` de cada ancho y, si la página es larga,
  sus cortes de 375 px. El script agrupa por página (el prefijo de
  `<pagina>-<ancho>-…png`) y hace **una llamada por página**, así que puedes
  pasar varias páginas de una vez sin que se mezclen. No mandes las completas
  de páginas largas (Gemini también las reduce) y no pases de ~12 imágenes
  por página. El prompt le explica que `-pantalla` es sólo la primera pantalla
  y que los cortes siguen la página, para que no dé por faltante lo que está
  más abajo. Tarda ~40 s a 1 min por página.
- **Salida**: la primera línea de `gemini.md` dice modelo, versión del CLI,
  fecha y cuántas páginas salieron; después, una sección `## <pagina>` con los
  mismos cinco encabezados `###` (sin el preámbulo del modelo ni los avisos del
  CLI). Si falló una página, su sección dice `SKIP` y el resto sirve.
- `SKIP` (exit 3): no hay `gemini` o `node`, la credencial no sirve o fallaron
  todas las llamadas. La revisión sigue sin este paso; en el PR se anota la
  línea `SKIP` tal cual. Las causas habituales (login personal, proyecto sin
  saldo, sesión de herdr con variables viejas) están en `docs/16` §6. No pidas
  ni escribas claves en el repo.
- `OK`: compara su crítica con la tuya.
  - **Contraste y áreas táctiles** los mide axe y `capturas.sh` sobre el HTML,
    no Gemini desde una imagen reducida (el prompt se lo pide, pero a veces lo
    hace igual): un problema de contraste o de área táctil que marca Gemini sin
    violación de axe ni aviso en `resumen.md` **se descarta**.
  - Lo que coincide con tu revisión sube de prioridad; lo que sólo vio Gemini
    lo verificas en la captura antes de tomarlo; lo que no se sostiene (algo
    «ausente» que está en un corte, un elemento que el contexto dice que no es
    interactivo) se descarta con una línea de por qué.
- `DEV_AGENTES_NO_GEMINI=1` desactiva el paso; `GEMINI_MODELO` elige el modelo.

## 6. Reporte en el PR/MR

Agrega (o reemplaza, si ya existe) en la descripción del PR/MR una sección:

```markdown
## Revisión de UX — <AAAA-MM-DD>

<tabla de resumen.md>

**Capturas:** 375 · 768 · 1440 de cada pantalla (adjuntas abajo)

**Hallazgos** (los ❌ se arreglan antes de pedir revisión)
- ❌ … (captura, zona, regla de docs/16 o heurística)
- ⚠️ …

**Estados:** vacío ✅ · cargando ✅ · error ⚠️ sin captura · éxito ✅ · parcial n/a

**Nielsen:** 1 ✅ · 2 ✅ · 3 ⚠️ … · …

<contenido de tablero.md: calificaciones contra las 3 referencias, con sus brechas>

**Gemini:** <resumen de 3 a 5 líneas y qué se tomó> | `SKIP gemini: …`
```

- **Capturas en el PR**: GitHub y GitLab no aceptan imágenes por la API de la
  descripción, y un PR con rutas locales (`C:/…/inicio-375.png`) no le sirve a
  quien revisa. Opciones, en orden:
  1. Si el proyecto acepta versionarlas: **sólo las `-pantalla.png` de 375 px**
     (la vista que más se rompe), en una carpeta del PR (p. ej.
     `docs/revisiones/<n>/`), enlazadas desde la descripción con su ruta en el
     repo. No versiones las completas ni los cortes: pesan y envejecen.
  2. Si no: pídele al usuario que las adjunte arrastrándolas al editor del PR,
     con la lista de rutas completas de los PNG que conviene subir (las
     `-pantalla.png` y los cortes con hallazgos).
  3. Mientras no estén adjuntas, la sección dice «capturas pendientes de
     adjuntar» en vez de rutas locales.

  Nunca a un servicio externo de imágenes.
- Si hay ❌, ofrece arreglarlos y vuelve a correr la revisión; no los escondas
  en ⚠️.
