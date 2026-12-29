## Infraestructura

- [ ] `make verificar` (fmt, validate, tests de módulos, tflint, trivy y pruebas del chequeo) pasa
- [ ] Revisé el plan de cada ambiente en el comentario del CI: nada se borra ni se reemplaza sin querer
- [ ] El mapa de quién llama a quién es el esperado; no hay permisos nuevos sin motivo
- [ ] No hay valores de secretos en el código (solo referencias)
- [ ] Si agrega un micro: su repo tiene `infra: gcp-infra` y sus variables del CI salen de los outputs
