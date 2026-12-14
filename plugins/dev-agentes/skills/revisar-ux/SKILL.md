---
name: revisar-ux
description: Revisa la UI cambiada antes del MR/PR — capturas con Playwright a 375, 768 y 1440 px, axe (WCAG 2.1 AA), áreas táctiles, desborde, los 5 estados, heurísticas de Nielsen y, si gemini está disponible, una crítica independiente — y deja capturas y hallazgos en el PR/MR. Usar al terminar una pantalla o cambio visual, antes de abrir el MR/PR, o cuando el usuario pide "revisá la UX", "¿se ve bien en celular?".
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
  (`version_aprobada` de `docs/contenido/disenos/<slug>/`), si hay.
- Levanta el front si no está arriba (`npm start`, `npm run dev`, `npm run
  preview`) y arma la lista de URLs. Incluye, si se pueden forzar con una ruta o
  un parámetro del mock, las URLs de los estados vacío, error y parcial.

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
- Escribe `<pagina>-<ancho>.png` (página completa), `axe.json` y `resumen.md`
  (tabla lista para el PR). Imprime `RESULT PASS|FAIL`: FAIL = violaciones
  serias o críticas de axe, o una URL que no cargó.
- `--anchos 320,375,768,1024,1440` si el diseño tiene más cortes.

## 3. Mira las capturas

Abre **cada** PNG (con Read) y revisa, en este orden:

1. **Contra el diseño aprobado**: misma estructura, jerarquía y componentes.
   Las diferencias se listan, aunque parezcan mejoras.
2. **Responsive**: a 375 px la acción principal se ve sin buscarla y nada se
   corta ni se encima; a 768 y 1440 el espacio se aprovecha (sin líneas de texto
   de 150 caracteres ni tarjetas estiradas).
3. **Los 5 estados** (`docs/16` §3): cuáles capturaste, cuáles faltan y si cada
   uno dice qué pasó y qué hacer.
4. **Textos** (`docs/16` §4): botones con verbo, errores que dicen qué hacer,
   un solo trato (tú o usted).
5. **Tokens**: en el diff, ningún color, tamaño, radio, sombra ni `z-index`
   literal fuera de `--vrb-*` (o del tema en Android).
6. **Foco y teclado**: si cambió un formulario o un diálogo, recórrelo con Tab
   en el navegador (orden, foco visible, Escape cierra, el foco vuelve).

## 4. Heurísticas de Nielsen

Para cada una, ✅ o el hallazgo concreto con captura y zona. No rellenes: si no
aplica, «n/a».

1. Visibilidad del estado del sistema · 2. Relación con el mundo real (palabras
del usuario) · 3. Control y libertad (deshacer, cancelar, volver) · 4.
Consistencia y estándares · 5. Prevención de errores · 6. Reconocer antes que
recordar · 7. Flexibilidad y eficiencia · 8. Diseño estético y minimalista · 9.
Ayudar a reconocer, diagnosticar y recuperarse de errores · 10. Ayuda y
documentación.

## 5. Crítica independiente de Gemini (opcional)

Sólo si las capturas tienen datos de prueba (§0). **Escribe tu revisión (§3 y
§4) antes** y no se la pases: Gemini recibe sólo las imágenes y el contexto de
la pantalla (quién la usa, qué tarea).

```bash
bash "<directorio de esta skill>/scripts/gemini-critica.sh" \
  --contexto "<quién la usa y qué tarea resuelve>" \
  --salida <dir>/gemini.md <dir>/*.png
```

- `SKIP` (exit 3): no hay `gemini`, la credencial no sirve o falló la llamada.
  La revisión sigue sin este paso; en el PR se anota la línea `SKIP` tal cual.
  El login personal de Gemini CLI ya no sirve sin interfaz: hace falta
  `GEMINI_API_KEY` de pago o Vertex AI en el entorno (`docs/16` §6). No pidas
  ni escribas claves en el repo.
- `OK`: compara su crítica con la tuya. Lo que coincide sube de prioridad; lo
  que sólo vio Gemini lo verificas en la captura antes de tomarlo; lo que no se
  sostiene, se descarta con una línea de por qué.
- `DEV_AGENTES_NO_GEMINI=1` desactiva el paso.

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

**Gemini:** <resumen de 3 a 5 líneas y qué se tomó> | `SKIP gemini: …`
```

- **Capturas en el PR**: GitHub y GitLab no aceptan imágenes por la API de la
  descripción. Opciones, en orden: subirlas a mano al comentario (se arrastran
  al editor; avisa al usuario con las rutas completas de los PNG), o, si el
  proyecto lo acepta, versionarlas en `docs/` del PR. Nunca a un servicio
  externo de imágenes.
- Si hay ❌, ofrece arreglarlos y vuelve a correr la revisión; no los escondas
  en ⚠️.
