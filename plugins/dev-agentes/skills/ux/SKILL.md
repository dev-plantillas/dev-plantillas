---
name: ux
description: Prepara cualquier pieza visual antes de hacerla — pantalla, sección de un sitio, landing, campaña, post, historia o carrusel de redes, volante o cartel. Fija nivel visual y 3 referencias reales, quién la ve y qué tiene que lograr, textos, los 5 estados si es una pantalla, y qué tokens y componentes del design system usa. Parte del diseño aprobado; si no hay y se pide explorar, sigue como borrador con nivel y referencias propuestos. Usar antes de crear o cambiar una pantalla, vista, formulario o flujo de UI (web o Android), antes de diseñar una campaña o una pieza de redes o impresa, también en un borrador rápido, o cuando el usuario pide "pensá la UX", "¿cómo debería verse?", "hacé un post para…", "una campaña de…", "un volante".
---

# /ux

Antes de escribir el primer componente de una pantalla, o de armar un post, una
campaña o un volante, deja por escrito qué tiene que resolver y cómo, **sin inventar nada visual**. Las reglas están en
`docs/16-diseno-y-ux.md` de dev-plantillas; el flujo de diseños, en `docs/06` ›
Diseño.

## 0. Qué pieza es y en qué modo

| Modo | Cuándo | Sin diseño aprobado, o sin nivel y referencias |
|---|---|---|
| **Implementar** | Se va a programar una pantalla o sección, o a producir la versión final de una pieza | Para y avisa (§1 y §1b) |
| **Borrador** | Se pide explorar, proponer o probar («hacé un post para…», «¿cómo se vería…?», una campaña nueva) | Sigue, con nivel y referencias propuestos por ti (§1d) |

Si no queda claro, es un borrador: no compromete nada. Un issue que pide
programar una pantalla sin diseño aprobado **no** se convierte en borrador para
esquivar la regla: para y avisa.

**Piezas que no son pantallas** (post, historia, carrusel, reel, portada,
volante, cartel): las fichas están en `docs/patrones/redes/`, y sus tamaños,
zonas seguras y reglas en el `README.md` de esa carpeta. Cambia esto:

- §3 (los 5 estados) es «n/a»; en su lugar, anota el tamaño de trabajo, la zona
  segura y dónde se publica o se imprime.
- §4: los colores y fuentes salen del tema del producto (kit de marca); no hay
  componentes `vrb-*`.
- §5: valen contraste AA y textos claros con un solo llamado a la acción.
  Precio, fecha, teléfono y vigencia son los que dio el cliente; el que falte
  queda como pendiente, no se inventa.
- Sin foto real del producto se deja un espacio marcado, nunca una imagen
  generada presentada como real (`docs/16` §10). Nada se publica desde una
  sesión.

Una **campaña** es un solo diseño con varias piezas: nivel, referencias y
mensaje se definen una vez y cada pieza anota su tamaño y su ficha.

## 1. Diseño aprobado (si no hay, se para)

- Busca en el issue (`disenos:` en el frontmatter de
  `docs/contenido/issues/<n>-*/issue.md`) el diseño que implementa y ábrelo en
  `docs/contenido/disenos/<slug>/diseno.md`.
- Sólo vale si `estado: aprobado`. Lee **sólo** la carpeta `version_aprobada`
  (`vN/`) y sus **Notas para implementar**. No abras borradores, otras versiones
  ni diseños descartados.
- Si no hay diseño aprobado para una pantalla nueva o un cambio visual: **para y
  avisa** («el issue no tiene diseño aprobado para X»). No propongas uno propio
  como si fuera el bueno. Si el usuario pide explorar, sigue como borrador
  (§1d), que alguien aprueba después.
- Cambios sin efecto visual (un texto de error, un estado de carga que falta)
  no necesitan diseño nuevo, pero sí los pasos 2 a 5.

## 1b. Nivel visual y 3 referencias (si faltan, se para)

Sin referencias el diseño se va a lo más seguro: fondo blanco, mucho aire y
nada de marca. Por eso cada diseño declara cuánta personalidad lleva y contra
qué se compara (`docs/18-patrones-de-diseno.md` de dev-plantillas).

- En el `diseno.md` del paso 1: `nivel_visual` en el frontmatter (`sobrio`,
  `calido` o `expresivo`) y **3 referencias** en `## Referencias`, una por
  línea: `- [Nombre](https://...) — patrón — qué se toma`. Lo comentado
  (`<!-- -->`) no cuenta. `make validar` del repo de docs avisa si faltan.
- Si falta el nivel o hay menos de 3 referencias: **para y avisa** («el diseño
  X no tiene nivel visual / tiene N de 3 referencias»). Puedes proponer, en la
  respuesta, un nivel y 3 referencias tomadas de las fichas de
  `docs/patrones/` de dev-plantillas que correspondan a la pantalla (hero,
  catálogo, ficha, carrito, formularios…), pero **no las escribes tú**: el
  `diseno.md` es de quien aprueba diseños (la sesión de un issue no puede
  tocar `disenos/`). Sigue cuando estén en el repo de docs. En modo borrador
  no se para: se proponen y se sigue (§1d).
- Con las referencias, anota de cada una **qué se toma** para esta pantalla
  (jerarquía, uso del color de marca, fotografía, tipografía, composición) y
  **cómo se arma con los tokens** del paso 4: lo que una referencia hace con un
  color, una fuente o un radio propio se traduce al tema del producto, nunca se
  copia como valor suelto.
- Revisa los **antipatrones** de la ficha del patrón, sobre todo «demasiado
  plano» (sin jerarquía, sin color de marca, sin fotografía): si el plan cae
  en uno, dilo y corrígelo antes de programar.

## 1c. Nivel cálido o expresivo: brief para `frontend-design`

Si `nivel_visual` es `calido` o `expresivo`, recomienda programar la pantalla
con la skill `frontend-design` (`docs/16` §9) y deja en el resultado (paso 6)
este brief, listo para pegar:

```text
Pantalla: <nombre> — diseño <slug> vN (aprobado). Nivel visual: <cálido|expresivo>.
Tokens: dirección de vrb <soft|editorial>; usa sólo --vrb-* y los alias del tema
(<tinte, fuente de títulos, colores plenos>). No inventes colores, fuentes, radios
ni sombras; si falta uno, dilo en vez de crearlo.
Referencias (toma la idea, no la pieza: ni textos, ni imágenes, ni código):
- <Nombre> (<url>) — <qué se toma>
- <Nombre> (<url>) — <qué se toma>
- <Nombre> (<url>) — <qué se toma>
Reglas (docs/16 §1–§4): 375 px primero, áreas táctiles de 44 px, contraste AA,
foco visible, los 5 estados de la tabla y textos en español claro con verbo.
```

- Si la skill no está disponible en la sesión, dilo y explica cómo se
  instala: la persona escribe `/plugin install frontend-design@claude-plugins-official`
  (tú no instalas plugins ni cambias la configuración). Sin ella, sigue con
  el mismo brief como guía.
- Con nivel `sobrio` no la recomiendes: ahí se busca orden, no personalidad
  extra.
- Lo que la skill proponga fuera del tema (un color, una fuente, un radio) se
  corrige antes del PR; `/revisar-ux` lo marca como hallazgo.

## 1d. Borrador: explorar sin diseño aprobado

Explorar no exige un diseño aprobado, pero sí dirección: sin nivel ni
referencias, el borrador sale genérico y hay que rehacerlo.

1. **Propón el nivel visual** con una línea de por qué. Si el producto ya tiene
   diseños aprobados, usa el mismo: una marca cálida en el sitio no es sobria en
   Instagram (`docs/18` §2b).
2. **Propón 3 referencias** de las fichas de `docs/patrones/` (o `redes/`) que
   correspondan a la pieza, con qué se toma de cada una y qué antipatrón de la
   ficha hay que evitar. Si no tienes acceso al catálogo, dilo; no inventes
   referencias ni enlaces.
3. **Sigue con los pasos 1c a 6** sin esperar respuesta. Marca nivel y
   referencias como «propuestos» y el resultado como **BORRADOR**.
4. **Dónde queda** (`docs/16` §7): si la sesión puede escribir en `disenos/` del
   repo de docs (plan o coordinación), `make nuevo TIPO=diseno` y la pieza en
   `v1/`, con `estado: borrador`. Si es la sesión de un issue, o no hay repo de
   docs, fuera del código del producto y con la ruta en la respuesta.
5. **Un borrador no se programa, no se publica y no lo apruebas tú.** Termina
   diciendo qué falta para aprobarlo y quién lo aprueba.

## 2. Quién y para qué

En tres líneas:

- **Quién** la usa (rol, en qué dispositivo y situación: en el celular entre
  clases, en escritorio con mucho volumen, manejando).
- **Qué tarea** resuelve, como verbo + objeto («registrar una entrega»), y cómo
  se sabe que la terminó.
- **Frecuencia y urgencia**: diaria o esporádica, con prisa o con calma. Define
  la densidad y qué va primero.

## 3. Los 5 estados

Una tabla con qué muestra la pantalla en cada uno (`docs/16` §3). Si el diseño
aprobado no lo dibuja, se resuelve con los componentes del design system y se
anota como pendiente de las **Notas para implementar**:

| Estado | Qué ve | Qué puede hacer | Componente |
|---|---|---|---|
| Vacío | … | … | … |
| Cargando | … | … | esqueleto `vrb-*` |
| Error | … | reintentar / corregir | … |
| Éxito | … | siguiente paso | … |
| Parcial | … | … | … |

## 4. Tokens y componentes

- **Web**: clases `vrb-*` y variables `--vrb-*` (catálogo en
  `node_modules/@vrojas1015/vrb/design-system/`; `tokens.json` tiene los usos y
  el contraste de cada color). El CSS propio sólo acomoda (grilla, separación,
  ancho) con `--vrb-space-*`. Ni un color, tamaño de letra, radio, sombra ni
  `z-index` literal.
- **Android**: `MaterialTheme` de `core/designsystem` y la escala de 4 dp; nada
  de `Color(0x…)` ni `dp` sueltos fuera del tema.
- Si falta un componente o un token: se pide en vrb (o en el designsystem) y se
  dice en el plan; no se crea uno local «mientras tanto».
- Lista los componentes que vas a usar y para qué. Si el diseño muestra algo que
  la base no tiene, señálalo antes de programar.

## 5. Reglas mínimas que esta pantalla tiene que cumplir

Repasa `docs/16` §2 y §4 contra el plan y anota cómo se cumple cada una:
primero celular (cómo se ve a 375 px y qué cambia arriba de 768), áreas
táctiles de 44 px (48 dp), contraste AA, foco y teclado, botones con verbo y
errores que dicen qué hacer. Para Android en auto, también §5.

## 6. Resultado

Un bloque corto en el plan del issue (`plan.md` o la respuesta, si no hay
issue), con: diseño y versión (o **BORRADOR**, con nivel y referencias
«propuestos»), nivel visual, las 3 referencias con qué se toma
de cada una, el brief para `frontend-design` si el nivel es cálido o
expresivo (§1c), quién/tarea, tabla de 5 estados (o tamaño y zona segura, si no es una pantalla), componentes y tokens, y lo que
falta definir. Termina con: «Al terminar, `/revisar-ux` (con el tablero de
comparación contra estas referencias)».
