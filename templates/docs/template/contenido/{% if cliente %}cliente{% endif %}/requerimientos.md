# Requerimientos funcionales

Fase 4. Un requerimiento por sección, con id `RF01`, `RF02`… que no se reutiliza
(si uno se descarta, queda con «Descartado» y su motivo). Los issues los citan
en `rf: [RF01]` y `make validar` comprueba que existan.

**Puerta:** cada RF tiene **Responsable** y **Bloqueadores** (ids de
[lanzamiento](lanzamiento.md), o `ninguno`). Un issue que cita un RF incompleto
no puede pasar a `en-curso`.

Formato de cada uno (los campos en negrita los lee `make validar`):

```markdown
## RF01. Título corto

Qué tiene que hacer el sistema, en palabras del cliente. Qué NO hace.

- **Responsable:** Cliente
- **Bloqueadores:** B02, B05
```

## RF01. Título del primer requerimiento

<!-- Reemplazar este ejemplo por el primer requerimiento real. Qué tiene que
     hacer el sistema, reglas, límites y qué no hace. Las pruebas de aceptación
     que lo cubren van en aceptacion.md con este id en la columna RF. -->

- **Responsable:** por definir
- **Bloqueadores:** por definir

## Control de cambios

| Versión | Fecha | Cambio | Aprobó |
|---|---|---|---|
| 0.1 | <!-- AAAA-MM-DD --> | Primera versión | <!-- rol --> |
