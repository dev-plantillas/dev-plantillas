# Lanzamiento

Fase 7. Los **bloqueadores**: lo que tiene que estar resuelto antes de lanzar,
cada uno con su responsable y con el momento en que bloquea («antes de captar
datos», «antes de vender», «antes de publicar fotos»). Los RF los citan en su
campo **Bloqueadores**.

**Puerta:** cada bloqueador lo pasa a `resuelto` **su responsable**, con fecha.
Después se hace el tag de producción. Si un bloqueador no se resuelve a tiempo
para una fecha comercial, esa función no se lanza: se apaga o se deja fuera.

`resuelto` lleva quién lo resolvió y la fecha; `make validar` lo exige.

| Bloqueador | Qué falta | Responsable | Antes de | Estado | Resuelto por | Fecha |
|---|---|---|---|---|---|---|
| B01 | Aviso de privacidad validado y publicado, enlazado desde cada formulario que capta datos | Asesor | Captar datos personales en producción | pendiente | | |
| B02 | Consentimientos sin premarcar y guardados con su versión en cada pedido (`docs/12` §9) | Victor | Captar datos personales en producción | pendiente | | |
| B03 | Sin datos de ejemplo ni marcadores de relleno en lo publicado: la prueba del CI en verde (`docs/12` §9) | Victor | Publicar | pendiente | | |
| B04 | Términos, cancelaciones y reembolsos validados | Asesor | Vender | pendiente | | |
| B05 | Datos operativos definitivos: direcciones, horarios, precios y canal de atención | Cliente | Vender | pendiente | | |
| B06 | Fotos y testimonios autorizados (sin imágenes generadas presentadas como reales, sin marcas registradas) | Cliente | Publicar esos contenidos | pendiente | | |
| B07 | Infraestructura lista: dominio, respaldos, accesos por rol, monitoreo | Victor | Operar | pendiente | | |
| B08 | Pruebas de aceptación completas ([aceptación](aceptacion.md)) | Cliente | Lanzar | pendiente | | |

## Control de cambios

| Versión | Fecha | Cambio | Aprobó |
|---|---|---|---|
| 0.1 | <!-- AAAA-MM-DD --> | Primera versión | <!-- rol --> |
