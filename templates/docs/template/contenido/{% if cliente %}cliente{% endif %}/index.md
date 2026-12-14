# Cliente

Lo que el cliente pide, decide y acepta. Sigue el ciclo de un proyecto
(`docs/17` de dev-plantillas): cada fase termina en una **puerta** que da por
cumplida una persona con nombre, nunca un agente.

| Fase | Documento | Puerta |
|---|---|---|
| 1. Descubrimiento | [Cuestionario](cuestionario.md) | El cliente confirma las respuestas |
| 2–3. Prototipo y factibilidad | [Factibilidad](factibilidad.md) + diseños en `disenos/` | El cliente aprueba el prototipo sabiendo qué es factible; nada «no viable» sin marcar |
| 4. Requerimientos | [Requerimientos](requerimientos.md), [Catálogo](catalogo.md), [Políticas y privacidad](politicas-y-privacidad.md) | Cada RF tiene responsable y bloqueadores |
| 5. Desarrollo | Issues con `rf: [RF01, …]` | CI en verde y revisión |
| 6. Aceptación | [Aceptación](aceptacion.md) | Todas las T aplicables aprobadas o con excepción firmada |
| 7. Lanzamiento | [Lanzamiento](lanzamiento.md) | Cada bloqueador resuelto por su responsable |
| 8. Entrega | Manual del cliente (un runbook o una página acá) | El cliente opera solo una semana sin bloqueos |

**¿Qué falta para lanzar?** Lo dice la [matriz de trazabilidad](../_generado/trazabilidad.md):
RF → issues → pruebas → bloqueadores → estado. Se genera con `make generar`; no
se edita a mano.

Reglas:

- Mandan los documentos del cliente. Si el prototipo, una presentación o un
  prompt de diseño los contradice, se anota en
  [Factibilidad](factibilidad.md#contradicciones) y se le pregunta al cliente.
- Nada de datos reales en este repo: sin nombres de personas, domicilios ni
  teléfonos. El responsable de un RF o de un bloqueador se nombra por su rol
  («Cliente», «Asesor legal», «Victor»).
- Cada documento tiene su **control de cambios** al final. Un cambio después de
  la puerta es una versión nueva, con fecha y quién la aprobó.
