# Cómo documentar

Reglas de este repo. Valen igual para personas y agentes.

## Qué va acá y qué junto al código

**Si cambia junto con el código, vive en el repo del código.** Si cruza repos,
vive acá.

| Junto al código (cada repo) | Este repo |
|---|---|
| `README.md`, `AGENTS.md`, `docs/` de uso y deploy, `CHANGELOG.md` | Issues, diseños, ADRs, arquitectura, fichas de servicios, runbooks, postmortems, casos de uso, releases |

La ficha de un servicio es corta y **enlaza** al README del repo; no lo duplica.

## Reglas

1. **Un archivo por unidad.** Cada issue, ADR, runbook o release es su propio
   archivo. Nadie edita archivos compartidos.
2. **Los índices se generan.** `contenido/_generado/` lo escribe
   `make generar` a partir del frontmatter. Editarlo a mano rompe el CI.
3. **El nombre del archivo es el nombre del repo.** Sin alias: si el repo es
   `api-gateway`, la ficha es `servicios/api-gateway.md` y en `repos:` se
   escribe `api-gateway`.
4. **Se crea con `make nuevo`**, nunca copiando archivos: toma el número
   siguiente (mirando también el remoto) y deja el frontmatter válido.
5. **Fechas absolutas** (`2026-10-09`), nunca «ayer» ni «la semana pasada».
6. **Enlaces Markdown estándar y relativos** (`[texto](../adr/0001-x.md)`), no
   `[[wikilinks]]`: funcionan en el sitio, en GitHub/GitLab y en Obsidian.
7. **Nada de secretos** ni datos personales: van en Secret Manager o en las
   variables del CI.
8. Nombres de carpeta y archivo en minúsculas y `kebab-case`. Issues con 3
   dígitos (`042-descuentos`), ADRs con 4 (`0007-rate-limit`).

## Comandos

| Comando | Qué hace |
|---|---|
| `make nuevo TIPO=issue TITULO="..." [REPOS=a,b] [PRIORIDAD=alta] [CLASE=bug]` | Crea `issues/<nnn>-<slug>/issue.md` |
| `make nuevo TIPO=plan ISSUE=42` | Crea `plan.md` en la carpeta del issue y lo enlaza |
| `make nuevo TIPO=diseno TITULO="..." [REPOS=front]` | Crea `disenos/<slug>/diseno.md` y `v1/` |
| `make nuevo TIPO=adr TITULO="..."` | Crea `adr/<nnnn>-<slug>.md` |
| `make nuevo TIPO=runbook TITULO="..." REPOS=a` | Crea `runbooks/<slug>.md` |
| `make nuevo TIPO=postmortem TITULO="..." REPOS=a` | Crea `postmortems/<fecha>-<slug>.md` |
| `make nuevo TIPO=release VERSION=1.4.0 [REPOS=a,b]` | Crea `releases/v1.4.0.md` |
| `make nuevo TIPO=servicio TITULO=<repo>` | Crea `servicios/<repo>.md` |
| `make validar` | Frontmatter (esquemas, ids, fichas) + markdownlint |
| `make generar` | Regenera `_generado/` |
| `make servir` | Sitio en <http://localhost:8000> |
| `make construir` | `mkdocs build --strict` (un enlace roto falla) |

## Issues

Carpeta `issues/<nnn>-<slug>/` con `issue.md` (qué y por qué) y, si hace falta,
`plan.md` (el cómo, o el prompt para el agente). Evidencia adicional (capturas,
logs) puede ir en la misma carpeta.

| Campo | Valores |
|---|---|
| `estado` | `abierto` · `en-curso` · `bloqueado` · `resuelto` · `descartado` |
| `tipo` | `feature` · `bug` · `deuda` · `investigacion` |
| `prioridad` | `alta` · `media` · `baja` |
| `area` | Repo principal (nombre exacto, con ficha) |
| `repos` | Repos que toca, **en orden de ejecución** (ej. protos → servicio → api-gateway → front) |
| `resuelto` | `null` hasta que se resuelve; después la fecha |
| `relacionados` | Números de otros issues |
| `disenos` | (opcional) Diseños que implementa: carpetas de `disenos/`, aprobados |
| `rf` | (opcional) Requerimientos del cliente que implementa (`RF03`), si el repo tiene `cliente/` |

Para pasar a `en-curso`, `area` y `repos` tienen que estar completos. Para pasar
a `resuelto`, la sección **Verificación** tiene que tener fecha, comandos y
commits (la escribe `/verificar`). Si el issue tiene `disenos`, para pasar a
`en-curso` todos tienen que estar aprobados. Si el issue tiene `rf`, cada RF
tiene que existir en `cliente/requerimientos.md` y, para pasar a `en-curso`,
tener **Responsable** y **Bloqueadores**.

## Diseños

Un diseño por pantalla o flujo: `disenos/<slug>/diseno.md` más una carpeta por
versión (`v1/`, `v2/`…) con los archivos **locales** (HTML, PNG, SVG). Nada de
enlaces a herramientas externas como fuente de verdad: lo que se programa está
versionado en este repo.

| Campo | Valores |
|---|---|
| `estado` | `borrador` · `en-revision` · `aprobado` · `descartado` |
| `repos` | Repos de front que lo implementan (nombre exacto, con ficha) |
| `nivel_visual` | `sobrio` · `calido` · `expresivo`: cuánta personalidad visual lleva (color de marca, fotografía, tipografía). Va con 3 referencias en la sección `## Referencias` |
| `version_aprobada` | `null` hasta que se aprueba; después la carpeta que se programa (`v2`) |
| `aprobado_por` / `aprobado` | Quién y cuándo (fecha absoluta); `null` si no está aprobado |

**Regla: si no está aprobado, no se programa.** Y de un diseño aprobado sólo
se programa su `version_aprobada`: las otras versiones son historia, no
referencia. Así un agente nunca elige entre variantes ni implementa una
exploración que nadie autorizó.

- El issue que lo implementa lo nombra en `disenos: [<slug>]`. `make validar`
  falla si un issue `en-curso` o `resuelto` apunta a un diseño que no está
  aprobado, o si la versión aprobada no existe o está vacía.
- Una versión aprobada no se edita. Si hay cambios, se crea `v3/`, el diseño
  vuelve a `en-revision` (con `version_aprobada`, `aprobado_por` y `aprobado`
  en `null`) y se aprueba otra vez. `make validar` lo comprueba contra la rama
  principal (en el CI, contra la rama destino del MR): tocar un archivo de la
  versión aprobada falla.
- Las exploraciones que no van se pasan a `descartado`; no se borran.
- **Nivel visual y 3 referencias** (`docs/18` de dev-plantillas): en
  `## Referencias`, una por línea, `- [Nombre](https://...) — patrón — qué se
  toma`, elegidas del catálogo de patrones de dev-plantillas o de una galería.
  Sólo el enlace: las capturas de sitios de terceros no se guardan en este
  repo. `make validar` avisa si un diseño en revisión o aprobado no los tiene,
  y `/ux` no deja programarlo.
- Quien aprueba cambia `estado`, `version_aprobada`, `aprobado_por` y
  `aprobado` en un MR propio (`docs(diseno): aprobar <slug> v2`), no dentro
  del MR de un issue. `CODEOWNERS` asigna `contenido/disenos/` a quien aprueba
  diseños; con la revisión de code owners obligatoria, nadie más puede aprobar.
- **Datos ficticios siempre** en capturas y prototipos (gitleaks no lee
  imágenes), y prototipos **autocontenidos**: sin scripts, fuentes ni
  analítica de terceros.
- Sin enlaces simbólicos: `make validar` y el build los rechazan, porque MkDocs
  publicaría el archivo al que apuntan.
- En el sitio, los archivos de `vN/` se sirven en sandbox (origen opaco): un
  prototipo no puede leer la documentación ni sus cookies.

## ADRs

Un ADR `aceptado` no se edita. Si la decisión cambia, se escribe uno nuevo con
`reemplaza: <n>` y al viejo se le pone `estado: reemplazado` y
`reemplazado_por: <nuevo>` (único cambio permitido).

## Releases y rollout

Cada release es `releases/vX.Y.Z.md`, con `servicios:` = repo → versión en QA y
en prod. El [rollout](../_generado/rollout.md) se genera de ahí: no hay un
archivo de estado compartido que actualizar.

## Validación (CI)

| Paso | Falla si |
|---|---|
| `make validar` | Falta un campo, valor fuera de la lista, id duplicado, repo sin ficha, `resuelto` sin Verificación, issue en curso con un diseño sin aprobar, versión aprobada editada, symlink, estilo Markdown |
| `make generar` + `git diff --exit-code` | `_generado/` desactualizado o editado a mano |
| `make construir` | Enlace interno roto |
| lychee (sólo rama principal) | Enlace externo roto |

## Cliente

Sólo en proyectos para un cliente (pregunta `cliente` de la plantilla):
`cliente/` reúne lo que el cliente pide, decide y acepta, según el ciclo de un
proyecto (`docs/17` de dev-plantillas). No lleva frontmatter: lo lee o lo
escribe el cliente. Lo que se cruza con los issues sigue un formato fijo, que
valida `make validar`:

| Documento | Formato | Qué valida |
|---|---|---|
| `requerimientos.md` | `## RF01. Título` + `- **Responsable:** …` + `- **Bloqueadores:** B01, B02` o `ninguno` | Ids sin repetir; bloqueadores que existen; un issue `en-curso` sólo con RF completos |
| `aceptacion.md` | Tabla: Prueba · RF · Qué se comprueba · Estado · Ejecutó · Fecha · Evidencia | Estados `pendiente`, `aprobada`, `falla`, `excepcion` y `no-aplica`; RF que existen; quién y cuándo, si se ejecutó; motivo, si es excepción o no aplica |
| `lanzamiento.md` | Tabla: Bloqueador · Qué falta · Responsable · Antes de · Estado · Resuelto por · Fecha | Responsable siempre; `resuelto` con quién y fecha |
| `factibilidad.md` | Tabla: Función · RF · Veredicto · Condición · Resuelve · Versión mínima · Prueba bloqueada · Prototipo | Veredicto `viable`, `con-condicion` o `no-viable`; la condición empieza con su tipo (`legal:`, `regla-de-negocio:`, `costo-o-tercero:` o `tecnica:`); un `no-viable` dice cómo quedó en el prototipo |

`make generar` cruza todo en `_generado/trazabilidad.md` (menú Cliente ›
Trazabilidad): por RF, sus
issues, pruebas, bloqueadores, factibilidad y estado (pendiente, en
desarrollo, en QA, aceptado o bloqueado), y arriba «¿qué falta para lanzar?».

Lo que se lee como comentario HTML (`<!-- … -->`) o como bloque de código no
cuenta: son instrucciones y ejemplos de la plantilla.
