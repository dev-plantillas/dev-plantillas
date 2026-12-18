# Ciclo de un proyecto: de la idea a la entrega

Las demás guías cubren el tramo **issue → código → MR/PR** (`docs/03`, `docs/12`,
`docs/16`). Esta cubre el proyecto completo, también lo que pasa **antes** del
primer issue y **después** del último merge: qué pide el cliente, qué se puede
construir, cómo valida el cliente lo entregado y qué tiene que estar resuelto
para lanzar.

**Principio:** el trabajo avanza por **fases**, y cada fase termina en una
**puerta**. Una puerta es una condición que alguien con nombre da por cumplida.
Sin la puerta no se pasa a la fase siguiente. «El CI está en verde» es la puerta
de una sola fase (desarrollo), no la del proyecto.

```
1 Descubrimiento → 2 Prototipo ⇄ 3 Factibilidad → 4 Requerimientos → 5 Desarrollo → 6 Aceptación → 7 Lanzamiento → 8 Entrega
```

El prototipo (2) y la factibilidad (3) van juntos: el cliente aprueba el
prototipo **después** de ver qué funciones se pueden construir.

## Por qué

Caso real (2026-12): un sitio salió a producción con supuestos nuestros: pago al
recoger, cupo por día, catálogo de ejemplo y un punto de entrega de relleno
publicado. Después el cliente entregó su paquete completo: cuestionario,
requerimientos numerados, políticas, catálogo y 25 pruebas con bloqueadores.
El paquete cambió pagos, capacidad, estados y textos. También pedía no captar
datos personales sin aviso de privacidad, y el sitio en vivo ya lo hacía.
Además, el prototipo pedía cosas que contradecían los documentos del cliente y
otras que no se podían cumplir sin decisiones suyas.

Con este ciclo, cada uno de esos problemas para en una puerta:

| Problema | Puerta que lo detiene |
|---|---|
| Supuestos nuestros en lugar de respuestas del cliente | 1. El cliente confirma el cuestionario |
| Prototipo que promete lo que no se puede construir | 3. Nada «no viable» queda sin marcar en el prototipo aprobado |
| Funciones sin dueño ni pendientes visibles | 4. Cada RF tiene responsable y bloqueadores |
| «Terminado» = CI en verde | 6. El cliente ejecuta sus pruebas |
| Datos personales sin aviso, relleno publicado | 7. Checklist de lanzamiento |

## Quién decide

| Rol | Quién es | Qué decide |
|---|---|---|
| **Cliente** | Quien encarga el sistema; puede ser más de una persona, con una que firma | Qué necesita, el prototipo, los RF, la aceptación de sus pruebas y los bloqueadores operativos (direcciones, fotos, precios) |
| **Victor** | Responsable técnico del proyecto | Factibilidad, arquitectura, el plan de issues, la revisión del código y la puerta de lanzamiento (tag `prod-v*`) |
| **Asesor** | Asesoría legal, fiscal o sanitaria que contrata el cliente o el proyecto | Aviso de privacidad, términos, cancelaciones, reembolsos y normativa del giro |

Ningún agente pasa una puerta. Un agente puede preparar la evidencia (la tabla
de factibilidad, la matriz, el resultado de las pruebas), pero la decisión la
registra una persona, con su nombre y la fecha.

## Las fases

| Fase | Qué se produce | Puerta | Decide |
|---|---|---|---|
| **1. Descubrimiento** | Cuestionario del cliente contestado: quién usa el sistema, cómo opera hoy, qué datos maneja, qué ya tiene (marca, fotos, textos) | El cliente confirma las respuestas | Cliente |
| **2. Prototipo** | Diseño navegable (Claude Design, Stitch, Figma), con textos reales y sin fotos generadas presentadas como reales (`docs/16` §7) | El cliente aprueba **sabiendo qué es factible** (fase 3) | Cliente; Victor lo registra como `aprobado` (`docs/06`) |
| **3. Factibilidad** | Cada función del prototipo, clasificada como **viable**, **viable con condición** o **no viable ahora**, con su alternativa (`/factibilidad`) | Ninguna función «no viable» queda en el prototipo aprobado sin marcar | Victor; el asesor, en las condiciones legales |
| **4. Requerimientos** | RF numerados, catálogo maestro, políticas, pruebas de aceptación del cliente (T01…) y bloqueadores (B01…) | Cada RF tiene responsable y bloqueadores (o «ninguno») | Cliente firma; Victor revisa |
| **5. Desarrollo** | Issues que citan sus RF (`rf:` en el frontmatter); el flujo de siempre: worktree, `/ux`, `/verificar`, `/revisar-ux` | CI en verde y revisión | Victor |
| **6. Aceptación** | El cliente ejecuta sus pruebas T en QA con datos ficticios; evidencia por prueba | Todas las T aplicables en verde, o con excepción firmada | Cliente |
| **7. Lanzamiento** | Checklist (§7): aviso de privacidad publicado si hay datos personales, sin datos de ejemplo, bloqueadores legales y operativos resueltos | El responsable de cada bloqueador lo da por resuelto | Cada responsable; Victor hace el tag |
| **8. Entrega y operación** | Manual corto para el cliente (panel, qué hacer si…), quién da soporte y cómo pide cambios | El cliente opera solo una semana sin bloqueos | Cliente |

### 1. Descubrimiento

Se usa `contenido/cliente/cuestionario.md` del repo de docs (plantilla `docs`,
pregunta `cliente`). Las preguntas cubren operación, entregas, catálogo,
precios, pagos, datos personales, textos e imágenes. El cliente contesta con sus
palabras. Lo que no sabe queda como **pendiente** con responsable, no como un
supuesto nuestro.

- Lo que el sistema no puede saber sin el cliente (precios, horarios,
  direcciones, políticas) **no se inventa**. Si hace falta un valor para avanzar,
  se usa un marcador evidente (`[Dirección]`), y la prueba del CI
  (`docs/12` §9) impide publicarlo.
- La puerta queda registrada en el cuestionario: «Confirmado por <nombre>,
  <fecha>».

### 2. Prototipo

Las reglas de `docs/16` aplican desde el primer borrador:

- Textos reales del cliente, no *lorem ipsum* ni frases inventadas que después
  nadie revisa.
- **Nivel visual y 3 referencias** antes del primer borrador (`docs/18` §3):
  se eligen del catálogo de patrones, se le muestran al cliente junto con el
  prototipo y quedan en el `diseno.md`. Sin ellos el prototipo sale plano y
  `/ux` no deja programarlo.
- Las imágenes generadas se marcan como **referencia** y no se publican como
  producto (`docs/16` §7).
- Si el cliente trae sus propios prompts de diseño, se traducen a los tokens del
  design system. No se ejecutan tal cual.

El prototipo vive en `contenido/disenos/<slug>/vN/` (`docs/06`), en `borrador`
o `en-revision` hasta pasar la fase 3.

### 3. Factibilidad

Antes de que el cliente apruebe el prototipo, cada función que muestra se
clasifica en `contenido/cliente/factibilidad.md`:

| Veredicto | Significa |
|---|---|
| **Viable** | Se construye con lo que hay, en el plazo y el costo previstos |
| **Viable con condición** | Se puede, pero depende de algo que no controla el equipo (tipos abajo). No se programa hasta resolver la condición, o se programa su **versión mínima** |
| **No viable ahora** | No se puede en este alcance o plazo, choca con otro requisito o no se debe hacer mientras falte algo legal. Se marca y se propone una alternativa |

Cada condición tiene un **tipo**, porque cada tipo se resuelve con alguien
distinto:

| Tipo de condición | Quién la resuelve | Ejemplo |
|---|---|---|
| **Legal** | Asesor | Cancelaciones con retención de parte del anticipo: programarlo es trivial, pero no se programa sin validación jurídica y sin plazo de devolución |
| **Regla de negocio** | Cliente | Capacidad semanal compartida: falta definir cuánto consume una venta suelta y qué pasa con las cotizaciones pendientes. Sin la regla no se puede escribir la prueba de aceptación |
| **Costo o tercero** | Cliente (dinero) o el proveedor | Notificaciones automáticas por WhatsApp: costo por mensaje y aprobación de la API. Versión mínima: enlace manual `wa.me` con el mensaje armado |
| **Técnica** | Victor | Una integración sin API pública, o un volumen que pide otra arquitectura |

Ejemplo de **no viable ahora**: un campo libre de «consideraciones de salud».
Son datos sensibles: piden un consentimiento específico con un mecanismo legal
todavía sin validar. Lo correcto es no recabar el campo hasta resolverlo, aunque
el prototipo lo muestre.

Por cada función se anota: veredicto, tipo de condición, quién la resuelve y
antes de qué fase, **versión mínima viable** (lo que sí se puede lanzar sin la
condición) y qué **prueba de aceptación** queda bloqueada mientras tanto.

- Las condiciones pasan a la fase 4 como bloqueadores (B…) con su responsable.
- Las **contradicciones** entre el prototipo y los documentos del cliente se
  listan aparte (por ejemplo, el prototipo cobra el 100% y los documentos piden
  un anticipo del 60%). Mientras el cliente no diga otra cosa, mandan los
  documentos.
- `/factibilidad` (plugin `dev-agentes`) prepara la tabla: lee el prototipo y
  los RF, clasifica y propone alternativas. Victor la revisa y la completa.
- **Puerta:** el prototipo que el cliente aprueba no tiene ninguna función «no
  viable ahora» sin marcar. Se quita del prototipo o se marca visiblemente
  («Próximamente», «Se cotiza aparte»).

### 4. Requerimientos

Plantillas en `contenido/cliente/`:

| Archivo | Qué es |
|---|---|
| `requerimientos.md` | Un `## RF01. Título` por requerimiento, con descripción, **Responsable** y **Bloqueadores** (`B01, B03` o `ninguno`) |
| `catalogo.md` | Catálogo maestro: productos, variantes, precios, presentaciones y lo que falta validar |
| `politicas-y-privacidad.md` | Términos, cancelaciones, aviso de privacidad y consentimientos, en borrador para el asesor |
| `aceptacion.md` | Pruebas del cliente: `T01…`, cada una con sus RF, estado y evidencia |
| `lanzamiento.md` | Bloqueadores `B01…` con responsable, condición («antes de captar datos», «antes de vender») y estado |

- **Puerta:** cada RF tiene un responsable y sus bloqueadores (o «ninguno»).
  `make validar` no deja pasar a `en-curso` un issue que cita un RF sin
  responsable.
- Los documentos del cliente se versionan (control de cambios al final de cada
  uno). Un cambio de alcance después de la puerta es una versión nueva del RF,
  con la fecha y quién la aprobó, no una edición silenciosa.

### 5. Desarrollo

El flujo de `docs/03`, con un campo más: el issue cita los RF que implementa.

```yaml
rf: [RF03, RF06]   # requerimientos de contenido/cliente/requerimientos.md
```

`make validar` comprueba que cada RF exista. Un issue sin `rf` es válido
(deuda, infraestructura), pero toda función que el cliente ve sale de un RF.

### 6. Aceptación

El cliente (o alguien que él designa) ejecuta sus pruebas T en **QA**, con
**datos ficticios**, y deja la evidencia en `aceptacion.md`: resultado, fecha,
quién la ejecutó y una captura o un enlace.

| Estado de una T | Significa |
|---|---|
| `pendiente` | No se ejecutó |
| `aprobada` | El cliente la ejecutó y pasa |
| `falla` | No pasa: se abre un issue `bug` que cita el RF |
| `excepcion` | No pasa, pero el cliente acepta lanzar así; firma y motivo en la fila |
| `no-aplica` | Fuera del alcance de este lanzamiento (con motivo) |

**Puerta:** todas las T aplicables están `aprobada` o `excepcion`. Las pruebas
automáticas (`docs/12`) no reemplazan esta fase: comprueban lo que se programó,
y la aceptación comprueba que es lo que el cliente pidió.

### 7. Lanzamiento

El checklist de `lanzamiento.md`. Mínimo, en todo proyecto:

- [ ] **Aviso de privacidad publicado** antes de captar cualquier dato personal
      en producción, con consentimientos **sin premarcar** (`docs/12` §9).
- [ ] **Sin datos de ejemplo ni marcadores de relleno** en el contenido
      publicado (`[Dirección]`, `[Punto de entrega 2]`, productos de prueba): la
      prueba del CI (`docs/12` §9) en verde.
- [ ] Bloqueadores legales resueltos por el asesor (términos, cancelaciones,
      reembolsos, identidad legal).
- [ ] Bloqueadores operativos resueltos por el cliente (direcciones, horarios,
      fotos autorizadas, precios definitivos).
- [ ] Bloqueadores técnicos resueltos por Victor (dominio, respaldos, accesos,
      monitoreo: `docs/14`).
- [ ] Aceptación completa (fase 6).

**Puerta:** cada bloqueador lo da por resuelto **su responsable**, con fecha.
Después Victor hace el tag `prod-v*`. Si un bloqueador no se resuelve a tiempo
para una fecha comercial, **no se lanza esa función**: se apaga o se deja fuera,
no se lanza por presión de calendario.

### 8. Entrega y operación

- **Manual corto** para el cliente, en sus palabras: cómo usar el panel, qué
  hacer si un pedido falla, cómo cambiar un precio o una foto. Va en
  `contenido/cliente/` o en un runbook (`docs/06`).
- **Soporte:** quién atiende, por qué canal, en qué horario y qué es urgente.
- **Cambios:** el cliente los pide por un canal acordado, y cada uno entra como
  RF nuevo o versión de uno existente. De ahí sale un issue que vuelve a la
  fase 5.
- **Puerta:** el cliente opera solo durante una semana sin bloqueos. Entonces el
  proyecto pasa a operación y los cambios siguen el ciclo corto (RF → issue →
  aceptación).

## Trazabilidad: RF → issue → prueba → estado

La matriz es una página **generada** del repo de docs
(`_generado/trazabilidad.md`, `make generar`). Nadie la edita a mano: sale de
los RF de `requerimientos.md`, de los `rf` de los issues, de las T de
`aceptacion.md`, de los B de `lanzamiento.md` y de `factibilidad.md`. Arriba
resume qué falta para lanzar: bloqueadores pendientes, pruebas sin cerrar y RF
sin responsable.

| RF | Issues | Pruebas | Bloqueadores | Factibilidad | Estado |
|---|---|---|---|---|---|
| RF03 Compra | 012 resuelto, 015 en-curso | T05 aprobada, T10 pendiente | — | viable | en desarrollo |
| RF06 Pagos | 018 resuelto | T13 aprobada, T14 aprobada | B02 pendiente | con-condicion | bloqueado: B02 |

| Estado | Cuándo |
|---|---|
| `pendiente` | Ningún issue empezó |
| `en desarrollo` | Algún issue empezó (en curso, bloqueado o resuelto) y no todos están resueltos |
| `en QA` | Todos sus issues están resueltos y falta la aceptación de alguna T |
| `aceptado` | Todas sus T están `aprobada`, `excepcion` o `no-aplica` |
| `bloqueado: B…` | Tiene un bloqueador pendiente (manda sobre los demás estados) |

Sirve para contestar «¿qué falta para lanzar?» sin adivinar, y para que el
cliente vea qué funciones del prototipo quedaron fuera y por qué (en
`factibilidad.md`).

## Fuera de esta guía

- Perfiles por giro (por ejemplo, negocio de comida: alérgenos, conservación,
  envases): se agregan cuando un segundo proyecto los necesite.
- Contratos, cotizaciones y facturación con el cliente.
