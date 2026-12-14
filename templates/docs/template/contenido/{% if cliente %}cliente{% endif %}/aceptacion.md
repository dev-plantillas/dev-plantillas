# Pruebas de aceptación del cliente

Fase 6. Las escribe el cliente (con ayuda) en la fase 4 y las **ejecuta él** en
QA, con **datos ficticios**. No reemplazan las pruebas automáticas (`CU-…` de
los issues): comprueban que lo construido es lo que pidió.

| Estado | Significa |
|---|---|
| `pendiente` | No se ejecutó |
| `aprobada` | Se ejecutó y pasa |
| `falla` | No pasa: se abre un issue `bug` que cita el RF |
| `excepcion` | No pasa, pero el cliente acepta lanzar así (motivo en «Evidencia») |
| `no-aplica` | Fuera de este lanzamiento (motivo en «Evidencia») |

`aprobada`, `falla` y `excepcion` llevan quién la ejecutó y la fecha; `make
validar` lo exige.

**Puerta:** todas las pruebas están `aprobada`, `excepcion` o `no-aplica`.

| Prueba | RF | Qué se comprueba | Estado | Ejecutó | Fecha | Evidencia |
|---|---|---|---|---|---|---|
| T01 | RF01 | <!-- Dado …, cuando …, entonces … --> | pendiente | | | |

## Control de cambios

| Versión | Fecha | Cambio | Aprobó |
|---|---|---|---|
| 0.1 | <!-- AAAA-MM-DD --> | Primera versión | <!-- rol --> |
