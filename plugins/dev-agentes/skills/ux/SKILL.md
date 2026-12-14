---
name: ux
description: Prepara una pantalla antes de programarla — quién la usa, qué tarea resuelve, los 5 estados (vacío, cargando, error, éxito, parcial), textos y qué tokens y componentes del design system usa — a partir del diseño aprobado. Usar antes de crear o cambiar una pantalla, vista, formulario o flujo de UI (web o Android), o cuando el usuario pide "pensá la UX", "¿cómo debería verse?".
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
issue), con: diseño y versión, quién/tarea, tabla de 5 estados, componentes y
tokens, y lo que falta definir. Termina con: «Al terminar, `/revisar-ux`».
