# Módulo `micro-cloud-run`

Un bloque por micro. Crea su esqueleto en Cloud Run con privilegio mínimo:

| Recurso | Qué |
|---|---|
| `<nombre>-sa` | Cuenta de ejecución: logs, trazas y métricas; lectura de **sus** secretos; Pub/Sub y Cloud SQL si los usa. Sin admin ni roles primitivos |
| `<nombre>-ci` | Cuenta de despliegue: solo el repo del micro la usa, por Workload Identity (sin llaves JSON). `run.developer` sobre su servicio, `artifactregistry.writer` sobre su repositorio y Cloud Build |
| Servicio de Cloud Run | Ingress interno salvo `publico = true`; `roles/run.invoker` solo para `pueden_llamarme` |
| Artifact Registry | Repositorio `<nombre>` con tags inmutables, salvo que pases `repositorio_imagenes` (compartido) |
| Secret Manager | El secreto vacío y su lectura. El valor se carga aparte, nunca en Terraform |
| Pub/Sub | Suscripción `<nombre>-<tema>` por tema de `usa.pubsub`; `publisher` en los temas de `publica` |

```hcl
module "pagos" {
  source   = "../../modulos/micro-cloud-run"
  contexto = local.contexto

  nombre          = "pagos"
  repositorio     = "mi-org/pagos"
  pueden_llamarme = ["api-gateway", "facturacion"]
  publico         = false
  secretos        = ["pagos-proveedor-key", "pagos-database-url"]
  env_secretos    = { DATABASE_URL = "pagos-database-url" }
  env             = { LOG_LEVEL = "info", SERVICE_ENV = "dev" }
  usa             = { pubsub = ["pedidos-creados"], cloudsql = "principal" }
  http2           = true # gRPC
  puerto          = 50051
}
```

## Quién hace qué

- **Terraform (este repo)**: cuentas, IAM, quién llama a quién, secretos
  (referencias), red, escalado, variables de entorno, sondas, Pub/Sub, Cloud SQL
  y repositorio de imágenes. Todo cambio pasa por un PR/MR con `plan` y un
  `apply` aprobado por una persona.
- **CI del micro**: construye la imagen y la despliega con
  `gcloud run deploy <nombre> --image <imagen>`. Nada más: no toca IAM, ni
  ingress, ni escalado, ni variables.

Para que `plan` no revierta los deploys del CI, el servicio ignora
(`lifecycle.ignore_changes`) la imagen del contenedor y lo que gcloud escribe
en cada deploy: `client`, `client_version`, el nombre de la revisión y las
etiquetas y anotaciones de la revisión. Es el mismo criterio que el modo de
revisiones administradas de Cloud Foundation Fabric (`modules/cloud-run-v2`).
Si cambias el env o el escalado aquí, el `apply` crea una revisión nueva con la
**última imagen desplegada**.

## Llamadas entre micros

- `pueden_llamarme` acepta nombres de micros del mismo ambiente (se usa su
  cuenta `<nombre>-sa`) o emails de cuentas de servicio. El módulo rechaza
  `allUsers`, `allAuthenticatedUsers`, grupos y comodines.
- Un servicio interno solo recibe tráfico de la VPC. Quien lo llama tiene que
  salir por la VPC (`contexto.red`, salida `ALL_TRAFFIC`; internet sale por
  Cloud NAT, `red.tf`) y mandar un ID token con audience = URL del servicio.
- La cuenta de quien llama tiene que existir. Si los dos micros se crean en el
  mismo apply, agrega `depends_on = [module.<quien-llama>]` al bloque del
  servicio llamado.
- La autorización más fina (leer pero no crear) va en el código del micro, con
  los scopes o roles del token, y se documenta en su ficha.

## Primer apply y sondas

El servicio se crea con una imagen de relleno (`imagen_inicial`) que no
responde gRPC ni `/healthz`. Crea el micro sin `sonda`, espera el primer deploy
de su CI y agrega la sonda en otro PR.

## Pruebas

```bash
tofu init -backend=false && tofu test        # o terraform
```

`tests/micro-cloud-run.tftest.hcl` usa el proveedor simulado
(`mock_provider "google"`): no hace falta proyecto ni credenciales.
