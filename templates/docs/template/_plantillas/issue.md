---
id: __ID__
titulo: __TITULO__
estado: abierto
tipo: __CLASE__
prioridad: __PRIORIDAD__
area: __AREA__
repos: __REPOS__
creado: __FECHA__
resuelto: null
relacionados: []
disenos: []            # diseños de contenido/disenos/ que implementa: tienen que estar aprobados
rf: []                 # requerimientos del cliente que implementa (RF01…): contenido/cliente/requerimientos.md
---

# __TITULO_TEXTO__

## Contexto

<!-- Qué pasa hoy y por qué importa. Datos concretos: rutas, comandos, ids, mediciones con fecha. -->

## Comportamiento esperado

<!-- Qué tiene que pasar cuando esté resuelto, visto desde quien lo usa. -->

## Criterios de aceptación

<!-- Escenarios con id: - **CU-__ID__-1** Dado …, cuando …, entonces … (el test e2e lleva @CU-__ID__-1). -->

- [ ] <!-- Verificable: un test, un comando, una respuesta HTTP concreta. -->

## Repos y orden

<!-- Uno por línea, en el mismo orden que `repos` del frontmatter, con qué cambia en cada uno.
     Orden típico: protos → servicio → api-gateway → front. -->

1. `repo`: qué cambia.

## Notas

<!-- plan: make nuevo TIPO=plan ISSUE=<n> lo enlaza acá -->

## Verificación

<!-- La escribe /verificar: fecha absoluta, comandos, resultado y commits.
     Sin esta sección completa el issue no puede pasar a `resuelto`. -->
