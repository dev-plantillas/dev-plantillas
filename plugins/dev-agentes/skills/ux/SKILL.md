---
name: ux
description: Prepara una pantalla antes de programarla — quién la usa, qué tarea resuelve, los 5 estados (vacío, cargando, error, éxito, parcial), textos, qué toma de sus 3 referencias y qué tokens y componentes del design system usa — a partir del diseño aprobado con nivel visual y referencias. Usar antes de crear o cambiar una pantalla, vista, formulario o flujo de UI (web o Android), o cuando el usuario pide "pensá la UX", "¿cómo debería verse?".
---

# /ux

Antes de escribir el primer componente de una pantalla, deja por escrito qué
tiene que resolver y cómo, **sin inventar nada visual**. Las reglas están en
`docs/16-diseno-y-ux.md` de dev-plantillas; el flujo de diseños, en `docs/06` ›
Diseño.

## 1. Diseño aprobado (si no hay, se para)

- Busca en el issue (`disenos:` en el frontmatter de
  `docs/contenido/issues/<n>-*/issue.md`) el diseño que implementa y ábrelo en
  `docs/contenido/disenos/<slug>/diseno.md`.
- Sólo vale si `estado: aprobado`. Lee **sólo** la carpeta `version_aprobada`
  (`vN/`) y sus **Notas para implementar**. No abras borradores, otras versiones
  ni diseños descartados.
- Si no hay diseño aprobado para una pantalla nueva o un cambio visual: **para y
  avisa** («el issue no tiene diseño aprobado para X»). No propongas uno propio
  como si fuera el bueno; si el usuario quiere explorar, eso es un borrador
  (`docs/16` §7) que alguien aprueba después.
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
  tocar `disenos/`). Sigue cuando estén en el repo de docs.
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
issue), con: diseño y versión, nivel visual, las 3 referencias con qué se toma
de cada una, el brief para `frontend-design` si el nivel es cálido o
expresivo (§1c), quién/tarea, tabla de 5 estados, componentes y tokens, y lo que
falta definir. Termina con: «Al terminar, `/revisar-ux` (con el tablero de
comparación contra estas referencias)».
