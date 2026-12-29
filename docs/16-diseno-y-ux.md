# Diseño y UX

Cómo se asegura que una pantalla sea **buena**, no sólo que sea la aprobada.
Que además tenga personalidad, y no se quede en fondo blanco y mucho aire, lo
cubre `docs/18` (patrones, nivel visual y comparación con referencias).
`06-documentacion.md` › Diseño decide **qué** diseño se programa (si no está
aprobado, no se programa); este documento fija con qué base visual se diseña,
qué reglas mínimas cumple cualquier pantalla y cómo se revisa antes del MR/PR.

```
diseño (borrador → aprobado, docs/06)  →  /ux  →  programar  →  /revisar-ux  →  MR/PR
         ↑            nivel visual y 3 referencias (docs/18)          tablero contra las referencias
     exploración con Gemini/Stitch (§7): sólo entra como vN de un borrador
```

| Pieza | Qué hace | Dónde |
|---|---|---|
| Tokens base y temas | Una sola escala de espacio, tipo, radio, sombra y color semántico; cada producto es un tema encima | §1 |
| Reglas mínimas | Contraste, áreas táctiles, primero celular, 5 estados, textos | §2 a §4 |
| Patrones y nivel visual | Catálogo de patrones con referencias reales; cada diseño declara su nivel visual y 3 referencias | `docs/18`, `docs/patrones/` |
| `/ux` | Antes de cualquier pieza visual (pantalla, sección, campaña, post, historia, volante): nivel visual y referencias (si faltan, para; si se pide explorar, los propone y sigue como borrador, §7), quién, qué tarea, 5 estados, qué tokens y componentes; con nivel cálido o expresivo, el brief para `frontend-design` | `plugins/dev-agentes/skills/ux`, §9 |
| `/revisar-ux` | Antes del MR/PR o de entregar la pieza: capturas a 375, 768 y 1440 px, axe, heurísticas de Nielsen, tablero de comparación contra las referencias (`docs/18` §4) y, si hay, crítica independiente de Gemini | `plugins/dev-agentes/skills/revisar-ux` |
| CI | axe en los e2e de `angular-app`; Lighthouse de accesibilidad ≥ 95 en `astro-site` | §8 |

## 1. Tokens base: cada producto es un tema encima

Nadie inventa colores, tamaños ni sombras en una pantalla. Hay **una base** con
nombres semánticos y cada producto la ajusta con un tema (marca, radios,
densidad); los componentes sólo leen los tokens.

**En web la base es vrb** (`@vrojas1015/vrb`, `docs/07` › Design system). Su
fuente de verdad es `design-system/tokens.json` del paquete: lo que sigue es el
resumen para diseñar, no una copia que haya que mantener.

| Familia | Tokens (`--vrb-*`) | Regla |
|---|---|---|
| Espacio | `space-1` 4 px · `space-2` 8 · `space-3` 12 · `space-4` 16 · `space-5` 20 · `space-6` 24 · `space-8` 32 · `space-10` 40 · `space-12` 48 · `space-16` 64 | Múltiplos de 4. Entre campos 24, entre bloques de formulario 32, entre secciones 48 (`gap-fields`, `gap-section`) |
| Tipografía | IBM Plex Sans (texto) y Plex Mono (marca, código). Escala: 12 · 14 · 16 · 18 · 20 · 24 · 30 · 36 · 48 | Texto corrido 16 px en celular (nunca menos de 14 en contenido); un `h1` por pantalla; máximo ~70 caracteres por línea |
| Radio | `radius-control`, `radius-button`, `radius-card`, `radius-badge`, `radius-overlay` | Los fija la dirección visual del tema, no la pantalla |
| Sombra | `shadow-card`, `shadow-raise`, `shadow-overlay` | Sutiles: el sistema se apoya en bordes. Más sombra = más arriba (tarjeta < menú < diálogo) |
| Color semántico | `bg`, `fg`, `surface`, `muted` / `muted-fg`, `border`, `input`, `brand` / `brand-fg`, `accent`, `danger` / `danger-fg`, `success`, `warning`, `info` | Por función, nunca por tono (`danger`, no «rojo»). Claro y oscuro definidos para cada uno |
| Movimiento | `duration-fast`, `duration` (180 ms), `duration-slow`, `ease`, `ease-out` | Con `prefers-reduced-motion: reduce` no hay animación que no sea necesaria |
| Capas | `z-sticky`, `z-dropdown`, `z-overlay`, `z-modal`, `z-toast` | Nunca un `z-index` numérico suelto |

**Temas.** Un tema cambia valores, no nombres:

- **Dirección visual** de vrb: `data-vrb-direction="soft"` (Suave, por
  defecto) o `"editorial"` en `<html>` o en un contenedor. Cambia radios,
  altura de controles, superficies y sombras; los componentes no preguntan cuál
  está activa.
- **Marca del producto**: `brand`, logo y colores de dominio (p. ej. estados de
  un pedido) van en el proyecto como alias de `--vrb-*` (`_tokens.scss` en
  Angular, `global.css` en Astro), nunca como valores sueltos en un componente.
- Lo que la base no trae (un componente, un token) se agrega a vrb (PR y
  versión nueva) y el proyecto sube la dependencia (`docs/07`).

**En Android la base es Material 3 con los mismos nombres semánticos.**
`core/designsystem` (`docs/09`) define `ColorScheme`, `Typography` y `Shapes`
desde los tokens del producto: `primary`/`onPrimary` ↔ `brand`/`brand-fg`,
`error` ↔ `danger`, `surface`/`onSurface` ↔ `surface`/`fg`, y la escala de
espacio de 4 dp. El tema de fábrica de la plantilla (índigo de ejemplo y color
dinámico) se reemplaza por el del producto antes de la primera pantalla real;
el color dinámico sólo se deja si el producto lo decide.

**Contraste ya medido.** `tokens.json` anota el contraste de cada par
(`foreground` ≈ 18:1, `brand` como texto 5,2:1 en claro). Dos trampas
documentadas ahí: `muted-fg` sobre `muted` baja a ≈ 4,3:1 (no usar texto chico
apagado sobre fondo apagado) y `warning` no se usa como color de texto (≈ 2:1).

## 2. Reglas mínimas (toda pantalla)

| Regla | Mínimo | Cómo se comprueba |
|---|---|---|
| **Contraste** WCAG 2.1 AA | Texto 4,5:1 (3:1 si es ≥ 24 px, o ≥ 18,66 px en negrita); iconos, bordes de campos y foco 3:1 | axe (`color-contrast`) en `/revisar-ux` y en los e2e |
| **Áreas táctiles** | 44 × 44 px en web (WCAG 2.5.5) y 48 × 48 dp en Android, con 8 px entre una y otra. Si el control se ve más chico, el área se agranda con padding o un pseudo-elemento | `capturas.sh` lista los controles visibles menores a 44 px (un campo se mide con su `<label>`). Los enlaces en línea fuera de una frase (migas, menús) se miden con WCAG 2.5.8: menos de 24 px sin 24 px de espacio es aviso, y entre 24 y 44 px, recomendación. Los enlaces dentro de una frase están exentos. En Android, el chequeo de accesibilidad de Compose |
| **Primero celular** | Se diseña y se programa a 375 px y se expande; sin desborde horizontal en 320–1440 px; la acción principal alcanzable con el pulgar | `capturas.sh` mide el desborde en cada ancho |
| **Foco y teclado** | Todo se usa con teclado, en orden de lectura, con foco visible (`ring`); un diálogo atrapa el foco y lo devuelve al cerrar | Revisión manual en `/revisar-ux` |
| **Semántica** | HTML semántico, un `h1`, jerarquía de encabezados, `label` en cada campo, `alt` en imágenes con contenido, nombre accesible en botones de sólo icono | axe |
| **Movimiento** | Respeta `prefers-reduced-motion`; nada parpadea más de 3 veces por segundo | Capturas con `reducedMotion: reduce` |
| **Los 5 estados** | §3 | `/ux` los define; `/revisar-ux` los captura |
| **Textos** | §4 | `/revisar-ux` |

**Excepción de vrb conocida:** la dirección Suave usa controles de 42 px de
alto (`--vrb-control-h`), 2 px menos que el mínimo. Mientras vrb no lo suba, en
pantallas táctiles el área se completa con padding; está anotado para vrb.

## 3. Los 5 estados

Toda vista que muestra datos o recibe una acción define y programa **los cinco**
antes de darse por terminada. El diseño aprobado puede no dibujarlos todos: lo
que falte va en **Notas para implementar** del `diseno.md` (`docs/06`).

| Estado | Qué muestra | Errores típicos |
|---|---|---|
| **Vacío** | Por qué no hay nada y la acción para empezar («Todavía no hay pedidos. Crear pedido») | Tabla vacía sin explicación; mismo mensaje para «no hay datos» y «el filtro no encontró nada» |
| **Cargando** | Esqueleto con la forma del contenido (no un spinner a pantalla completa); si tarda más de ~10 s, decirlo | Saltos de layout al llegar los datos (CLS); botón que se puede pulsar dos veces |
| **Error** | Qué pasó, en palabras del usuario, y qué hacer (reintentar, corregir el campo, contactar); el error de un campo junto al campo | «Error 500», «Algo salió mal» sin salida; perder lo que el usuario escribió |
| **Éxito** | Confirmación breve y el siguiente paso; en acciones destructivas, deshacer cuando se pueda | Toast que desaparece antes de leerse; no saber si se guardó |
| **Parcial** | Lo que sí llegó, marcando lo que falta o falló (una sección con error, una lista paginada, sin conexión con datos en caché) | Todo o nada: una sección que falla tumba la pantalla |

## 4. Textos en español claro

- **Botones con verbo** que diga qué pasa: «Guardar cambios», «Crear pedido»,
  «Eliminar alumno». Nunca «Aceptar», «OK», «Enviar» cuando hay algo más
  preciso. El botón de un diálogo repite el verbo de la pregunta.
- **Errores que dicen qué hacer**: «Escribe un correo con @, por ejemplo
  ana@ejemplo.com», no «Formato inválido». Sin culpar («Ingresaste mal…») y sin
  códigos técnicos a la vista.
- Frases cortas, tuteo o usted según el producto (uno solo en toda la app),
  sentence case (sólo la primera mayúscula), números y fechas con el formato de
  la región (`es-MX`: 1,250.50 · 13 dic 2026).
- Sin jerga interna («sincronizar entidad», «registro»): las palabras del
  usuario. Los textos viven en el archivo de i18n o `strings.xml`, no sueltos.

## 5. Android y automotriz: distracción al manejar

Además de §2 (con 48 dp), para apps que se usan en movimiento:

| Regla | Origen |
|---|---|
| Ninguna tarea necesita más de **2 s por mirada** ni más de **12 s en total** de mirar la pantalla | NHTSA, guías de distracción visual-manual (2013) |
| Con el vehículo en marcha: sin teclado ni texto libre, sin video, sin desplazamientos largos (listas cortas y limitadas), sin animaciones que no informen | Android for Cars, calidad de apps (*Driver distraction*) |
| Objetivos táctiles mucho más grandes que en el teléfono (76 × 76 dp en Android Automotive), texto grande y alto contraste, con tema oscuro de noche: los valores exactos, en la guía de diseño de autos | Android for Cars, guías de diseño |
| La voz y los controles físicos son la vía principal; la pantalla confirma | Android for Cars |
| En Android Auto y Android Automotive OS se usan las **plantillas de la Car App Library**: imponen los límites (número de elementos, pasos) y son requisito de publicación | developer.android.com/training/cars |
| Notificaciones breves y accionables con un toque; nada que exija leer un párrafo | Android for Cars |

La revisión de una pantalla de auto agrega a `/revisar-ux` el conteo de pasos y
de miradas de cada tarea principal.

## 6. Datos y cuentas al usar IA externa

Aplica a Gemini, Stitch y cualquier IA fuera de Claude Code:

- **Sólo datos de prueba o de QA** en capturas, prototipos y prompts. Nunca
  datos reales de alumnos, escuelas, clientes ni usuarios (nombres, correos,
  calificaciones, pedidos). Si la pantalla sólo tiene sentido con datos reales,
  no se manda.
- **Cuenta de pago o de empresa** para proyectos de clientes y para Round: el
  nivel gratuito de Gemini puede usar lo que se le manda para entrenar y
  revisarlo personas. Opciones: `GEMINI_API_KEY` de un proyecto de AI Studio con
  facturación activa, o Vertex AI (`GOOGLE_GENAI_USE_VERTEXAI=true` y
  `GOOGLE_CLOUD_PROJECT`).
- **Claves y logins fuera del repo**: variables de entorno o 1Password, nunca
  en `.env` versionado, en `settings.json` del repo ni en un `.mcp.json`.
- **El login personal de Gemini CLI no sirve para el modo sin interfaz**: con
  `oauth-personal` (Code Assist para personas), `gemini -p` responde «This client
  is no longer supported for Gemini Code Assist for individuals» (probado con
  Gemini CLI 0.73.0 el 2026-12-13). Hace falta una de las dos credenciales de
  arriba; sin ella, `/revisar-ux` se salta el paso de Gemini y lo dice.

### Configurar Gemini CLI con `GEMINI_API_KEY`

Lo que falló en el primer piloto de `/revisar-ux` (2026-12-13):

1. **El tipo de autenticación manda sobre la variable.** Si
   `~/.gemini/settings.json` tiene `security.auth.selectedType:
   "oauth-personal"`, la CLI usa el login personal y falla («client no longer
   supported») aunque `GEMINI_API_KEY` esté en el entorno. Hay que cambiarlo a
   `gemini-api-key` (o elegir «Use Gemini API key» con `/auth` en la CLI
   interactiva):

   ```json
   { "security": { "auth": { "selectedType": "gemini-api-key" } } }
   ```

   La clave va en la variable de entorno, no en ese archivo.
2. **La clave necesita un proyecto con saldo o facturación.** Si no, la API
   responde **402** (Payment Required) y `/revisar-ux` lo anota como `SKIP`.
   Actívala en el proyecto de AI Studio o de GCP dueño de la clave.
3. **En herdr, reinicia el servidor después de crear o cambiar la clave.** Las
   sesiones heredan las variables del **servidor** de herdr, no de la terminal
   donde abres la sesión: corre `herdr server stop` y luego `herdr`. Para
   comprobarlo dentro de una sesión: `[ -n "$GEMINI_API_KEY" ] && echo ok`
   (nunca imprimas la clave).

Prueba rápida, sin imágenes: `gemini -p "Responde sólo: hola"` tiene que
responder `hola`.

## 7. Explorar con Gemini y Stitch: sólo borradores

Gemini y Stitch sirven para explorar rápido (variantes, una primera propuesta
desde un boceto), no para decidir:

- `/ux` hace lo mismo sin herramientas externas: si no hay diseño aprobado y se
  pide explorar, propone nivel visual y 3 referencias y entrega un borrador
  (§1d de la skill). Vale también para campañas, redes y volantes.
- Lo que generen entra como una versión nueva (`vN/`) de un diseño en
  `borrador` del repo `docs` (`make nuevo TIPO=diseno …`), con el HTML exportado
  y una captura PNG, y en **Versiones** del `diseno.md` se anota que salió de
  Stitch o Gemini y con qué prompt. Sigue el flujo de `docs/06`: **no se
  programa hasta que una persona lo aprueba**.
- El HTML exportado se limpia antes de guardarlo: sin scripts, fuentes ni
  analítica de terceros (los prototipos son autocontenidos, `docs/06`), y se
  reescribe con los tokens del producto: lo que Stitch inventa (colores,
  fuentes, radios) no se programa tal cual.
- **Stitch** (Google Labs, stitch.withgoogle.com) genera pantallas desde texto o
  imagen y exporta HTML, imagen y Figma. Para usarlo desde la terminal, la
  extensión de Gemini CLI (`gemini extensions install
  https://github.com/gemini-cli-extensions/stitch`) con clave de Stitch o con
  un proyecto de GCP. Se instala en la máquina de cada persona, no en el repo.
- El **servidor MCP de Stitch no entra a ningún `.mcp.json`** de las plantillas
  ni de un proyecto sin pasar por `docs/15` (revisión del servidor, permisos,
  datos que recibe) y sin el OK de Victor.

## 8. CI

| Dónde | Qué | Umbral |
|---|---|---|
| `angular-app`: `e2e/accesibilidad.spec.ts` | axe (WCAG 2.1 A y AA) sobre la lista y el detalle de la feature de ejemplo, a 375 y 1440 px, con el API simulado | Cero violaciones serias o críticas |
| `astro-site`: Lighthouse CI (`lighthouserc.json`) | Categoría de accesibilidad en las páginas clave | ≥ 95 (ya existía, `docs/07` §7) |
| `e2e-tests` | Las pruebas de UI contra QA pueden agregar `@axe-core/playwright` con el mismo patrón | Por proyecto |

Siguientes pasos: correr los e2e de `angular-app` en el CI de la plantilla y en
el de los proyectos generados, y Lighthouse de accesibilidad para las apps.

## 9. Skills de terceros: `frontend-design`, `canvas-design`, `brand-guidelines` y `webapp-testing`

**`frontend-design`** (Anthropic, `claude-plugins-official`, Apache-2.0): una
skill de instrucciones (~2.000 tokens al activarse) que empuja a una identidad
visual propia y a evitar las estéticas genéricas de la IA. Es una capa de
**gusto**, no de corrección: no revisa contraste, estados ni textos.

**Antes no la usábamos** porque, sin un brief que fijara la dirección,
improvisaba tipografías y paletas nuevas: justo lo que §1 prohíbe en una
pantalla. **Ahora el proyecto fija la dirección**: cada `diseno.md` declara
`nivel_visual` y 3 referencias (`docs/18` §3), y el tema del producto tiene sus
tokens. Con eso la skill recibe un brief cerrado y su sesgo hacia lo
distintivo trabaja a favor, contra el «demasiado plano».

**Cuándo:** `/ux` la recomienda cuando `nivel_visual` es **cálido** o
**expresivo** (§1c de la skill). En **sobrio** no hace falta: ahí lo que se
busca es orden, y la skill tiende a añadir personalidad que el nivel no pide.

**El brief** (lo arma `/ux` y se pega al pedirle la pantalla):

1. **Tokens del tema**: la dirección de vrb (`soft` o `editorial`), los
   `--vrb-*` y los alias del tema del producto (tinte, fuente de títulos,
   colores plenos). «No inventes colores, fuentes, radios ni sombras: usa
   estos; si falta uno, dilo.»
2. **Nivel visual** y qué hace con los tokens (`docs/18` §1).
3. **Las 3 referencias** con qué se toma de cada una (sólo enlaces y
   palabras: ni capturas ni código de la referencia, `docs/18` §5).
4. **Las reglas de §1 a §4**: tokens sin valores sueltos, reglas mínimas
   (375 px primero, 44 px, contraste AA, foco), los 5 estados y textos en
   español claro.

Lo que proponga la skill pasa por `/revisar-ux` como cualquier pantalla; un
color o una fuente fuera del tema es un hallazgo, no una mejora.

**Instalarla** (la instala la persona, no una sesión; no va en las plantillas
porque cada quien la activa cuando la necesita):

```
/plugin install frontend-design@claude-plugins-official
```

**`canvas-design`** (Anthropic, `anthropics/skills`, Apache-2.0): crea piezas
estáticas originales (carteles, gráficos) en dos pasos: escribe una
«filosofía de diseño» y la expresa en un PNG o PDF con poco texto.
**Decisión: no se adopta para volantes y carteles de clientes; sólo para
explorar.** Está pensada para arte con poco texto y su propia dirección,
mientras que un volante de cliente necesita los datos exactos (precio, fecha,
teléfono), los colores y fuentes del tema, rebase y CMYK
(`docs/patrones/redes/volante-imprimible.md`), y que lo edite el cliente o
la imprenta. Las piezas finales se arman en Canva o Figma con el kit de
marca. `canvas-design` sirve en la fase 2 (`docs/17`) para probar
composiciones de un cartel antes de armarlo, como borrador (§7), y sólo con
imágenes que cumplan §10.

**`brand-guidelines`** (Anthropic, `anthropics/skills`, Apache-2.0): aplica la
marca **de Anthropic** (colores, tipografías y cómo se usan) a documentos y
presentaciones. **Decisión: no se instala, pero su estructura es el molde
para una skill de marca por cliente cuando un cliente la necesite** (muchas
piezas fuera del sitio: redes, presentaciones, documentos). El molde:

| Sección de `brand-guidelines` | En la skill de un cliente |
|---|---|
| Descripción con las palabras que la activan | «marca de <cliente>», «redes de <cliente>», «volante de <cliente>» |
| Colores: neutros y acentos con su valor | Los tokens del tema del producto (`tokens.json`): `brand`, `brand-fg`, `surface`, `muted`, alias de nivel. Se generan del tema, no se copian a mano |
| Tipografía: títulos, texto y respaldo | Fuente de títulos y de texto del tema, con su licencia y la fuente de respaldo |
| Cómo se aplica (jerarquía, color de texto según el fondo, acentos) | Nivel visual (`docs/18` §1), contraste de §2 y las fichas de `docs/patrones/redes/` |
| Detalles técnicos | Dónde están los archivos de marca del cliente, perfil CMYK para imprimir, kit de Canva |

Vive en el repo de docs del cliente (no en dev-plantillas), la aprueba quien
aprueba diseños y se actualiza cuando cambia el tema. No se crea hasta que un
cliente la necesite: el primer candidato es el piloto de redes de dos-delicias
(`docs/18` §7).

**`webapp-testing`** (Anthropic, `anthropics/skills`): Playwright en Python para
probar apps locales (levanta el servidor, captura, lee la consola). `/revisar-ux`
no lo necesita: usa Playwright con Node, igual que `e2e-tests`, y axe. Puede
servir para depurar una pantalla a mano.

## 10. Material del cliente: fotos, imágenes generadas y prompts

Lo que el cliente entrega (fotos, imágenes, presentaciones con prompts de
diseño) entra en la fase de prototipo (`docs/17` §2) y se revisa antes de usarse:

| Material | Regla |
|---|---|
| **Imágenes generadas con IA** (del cliente, de Stitch, de Gemini o nuestras) | Son **referencia**, no producto. En el prototipo llevan una marca visible («Imagen de referencia»), y en el `diseno.md` se anota cuáles son. No se publican como foto del producto ni del lugar: en su lugar va la foto real, o un espacio vacío con el texto del pendiente hasta tenerla. Si no se sabe si una imagen es real, se le pregunta al cliente y, mientras tanto, se trata como generada |
| **Fotos del cliente** | Antes de publicarlas se revisa que no muestren **marcas registradas ni personajes con derechos** (en el producto, el empaque, el fondo o un letrero), ni personas que no autorizaron su imagen, ni datos que identifiquen la vivienda o la ubicación privada del cliente. Lo que no pasa, no se publica sin una decisión registrada (Victor y, si hace falta, el asesor) |
| **Prompts de diseño del cliente** («fondo crema #F8F5EB, título en serif, mosaico de 5 fotos») | **No se ejecutan tal cual.** Se traducen a la base del producto: cada color, tipografía o radio se mapea a un token del tema (`--vrb-*`, §1) y lo que no existe se agrega al tema, no como valor suelto. Lo que el prompt pide y choca con los documentos del cliente o con §2 (contraste, áreas táctiles) se anota en la factibilidad (`docs/17` §3), no se resuelve en silencio |

`/revisar-ux` lo revisa en cada pantalla (punto 7 de sus chequeos): una
portada con imágenes generadas presentadas como reales es un hallazgo, no un
detalle de estilo.

## Referencias

- WCAG 2.1: <https://www.w3.org/TR/WCAG21/> · axe-core: <https://github.com/dequelabs/axe-core>
- Heurísticas de Nielsen: <https://www.nngroup.com/articles/ten-usability-heuristics/>
- Android for Cars, calidad: <https://developer.android.com/docs/quality-guidelines/car-app-quality>
- NHTSA, Visual-Manual Driver Distraction Guidelines (2013)
- Mejorar el diseño frontend con skills: <https://claude.com/blog/improving-frontend-design-through-skills>
- `frontend-design`: <https://github.com/anthropics/claude-plugins-official/tree/main/plugins/frontend-design>
- `canvas-design` y `brand-guidelines`: <https://github.com/anthropics/skills/tree/main/skills>
- Revisión con capturas en tres anchos: <https://github.com/AslanMazhidov/design-review-skill>
- Stitch: <https://developers.googleblog.com/stitch-a-new-way-to-design-uis/> · <https://github.com/gemini-cli-extensions/stitch>
