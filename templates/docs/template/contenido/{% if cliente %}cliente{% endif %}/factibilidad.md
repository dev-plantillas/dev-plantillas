# Factibilidad

Fase 3. Cada función del prototipo (y cada RF) con su **veredicto**, antes de
que el cliente apruebe el prototipo. La prepara `/factibilidad` (plugin
`dev-agentes`); la revisa y la completa una persona.

| Veredicto | Significa |
|---|---|
| `viable` | Se construye con lo que hay, en el plazo y el costo previstos |
| `con-condicion` | Depende de algo que no controla el equipo; no se programa hasta resolverlo, o se programa la versión mínima |
| `no-viable` | No ahora: fuera de alcance o de plazo, choca con otro requisito o no se debe hacer mientras falte algo legal |

Tipo de condición (al principio de la columna «Condición», seguido de `:` y el
detalle): `legal` (asesor) · `regla-de-negocio` (cliente) · `costo-o-tercero`
(dinero o un proveedor) · `tecnica` (Victor).

**Puerta:** ninguna función `no-viable` queda en el prototipo aprobado sin
marcar: la columna «Prototipo» dice cómo quedó (`quitada`, `marcada «Próximamente»`…).

## Funciones

| Función | RF | Veredicto | Condición | Resuelve | Versión mínima | Prueba bloqueada | Prototipo |
|---|---|---|---|---|---|---|---|
| <!-- Ejemplo: Avisos automáticos por WhatsApp --> | <!-- RF01 --> | <!-- con-condicion --> | <!-- costo-o-tercero: costo por mensaje y aprobación de la API --> | <!-- Cliente --> | <!-- Enlace wa.me con el mensaje armado --> | <!-- T01 --> | <!-- se muestra con la versión mínima --> |

## Contradicciones

Lo que el prototipo, una presentación o un prompt de diseño piden y choca con
los documentos del cliente. Mientras el cliente no diga otra cosa, **mandan los
documentos**.

| Tema | Prototipo dice | Documentos dicen | Decisión | Quién decidió y cuándo |
|---|---|---|---|---|
| <!-- Pago --> | <!-- 100% al aprobar --> | <!-- 60% de anticipo --> | <!-- pendiente --> | <!-- --> |

## Control de cambios

| Versión | Fecha | Cambio | Revisó |
|---|---|---|---|
| 0.1 | <!-- AAAA-MM-DD --> | Primera versión | <!-- rol --> |
