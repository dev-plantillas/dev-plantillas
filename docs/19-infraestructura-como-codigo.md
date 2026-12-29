# Infraestructura como código (Terraform u OpenTofu)

**Decisión (Victor, 2026-12-25):** la infraestructura de GCP de cada proyecto
se declara en código, en un repo `gcp-infra` por proyecto. Nadie la cambia
desde la consola. Cada cambio pasa por un PR/MR con su `plan` y lo aplica el
CI después de que una persona lo aprueba.

Antes, cada micro nuevo en Cloud Run pedía correr a mano los comandos `gcloud`
de su `docs/ci-cd-setup.md` (cuentas de servicio, IAM, Workload Identity,
Artifact Registry, secretos), y no quedaba registro de quién podía llamar a
quién. Ahora eso es un bloque por micro.

| Pieza | Dónde |
|---|---|
| Plantilla del repo de infraestructura | `templates/gcp-infra/` |
| Módulo de un micro | `modulos/micro-cloud-run/` del repo generado |
| Opción en los micros | `infra` de `go-grpc-service` y `api-gateway` (`gcloud` o `gcp-infra`) |
| Permisos de los agentes | `templates/_base/claude-settings.json` |

## 1. El repo `gcp-infra`

```
ambientes/{dev,qa,prod}/   un directorio por ambiente = un proyecto de GCP, con su estado
modulos/micro-cloud-run/   el esqueleto de un micro (+ tests/ con proveedor simulado)
scripts/permisos.py        chequeo de permisos y mapa de llamadas sobre el plan
preparacion/               preparación inicial por proyecto (la corre una persona)
```

- **Un ambiente, un proyecto.** dev, qa y prod viven en proyectos distintos.
  Así un servicio se llama igual en todos, los permisos de un ambiente no tocan
  otro y un apply de dev no puede romper prod.
- **Estado remoto en GCS.** Bucket `<proyecto>-tfstate` con versionado, acceso
  uniforme y sin acceso público, prefijo `ambientes/<ambiente>`. El backend
  `gcs` bloquea el estado con un objeto `.tflock`: dos apply no se pisan.
- **Generar:** `copier copy` de la plantilla con `ci_provider` (GitHub o
  GitLab), `org`, `herramienta` y los tres proyectos (README de la plantilla).

## 2. Terraform u OpenTofu

El código sirve igual para las dos herramientas. No usa nada propio de una
sola: ni bloque `cloud`, ni funciones de proveedor, ni variables efímeras, ni
bloques `import`/`removed` permanentes. Los módulos piden `>= 1.9.0`.

- **El CI usa OpenTofu por defecto** (licencia MPL, de la Linux Foundation). La
  opción `herramienta=terraform` cambia el binario del CI y del Makefile, no el
  código.
- **Versiones fijas** en `copier.yml` de la plantilla: OpenTofu 1.13.13,
  Terraform 1.17.3, provider `hashicorp/google` 8.12.0 (fijo en `versions.tf`),
  tflint 0.66.0 con el ruleset de Google 0.41.0 y trivy 0.77.0. Las acciones
  de GitHub van fijadas por SHA. Se suben con `copier update` o Renovate.
- El `.terraform.lock.hcl` de cada ambiente se commitea. Es distinto en
  Terraform y en OpenTofu (registros distintos), así que se genera con la
  herramienta del CI.

## 3. Preparación inicial (la única vez con la consola)

Una vez por ambiente, quien administra el proyecto (Victor) corre
`preparacion/preparar-proyecto.sh <ambiente>` con sus credenciales:

- habilita las APIs y crea los buckets del estado y de Cloud Build;
- crea el pool de Workload Identity `ci-pool` con dos proveedores, GitHub y
  GitLab. Los dos solo aceptan repos de la organización y mapean el repo a
  `attribute.repository`, así un mismo `principalSet` sirve para los dos;
- crea `infra-plan`, de solo lectura, para los PR/MR del repo `gcp-infra`;
- crea `infra-apply`. Solo la usa un job que corre en el environment protegido
  del ambiente: está atada a `attribute.repo_env = <repo>:<ambiente>`, y en
  GitLab cuenta solo un environment protegido. Puede dar roles de proyecto,
  pero una condición de IAM la limita a los roles que dan los módulos.

Al final imprime las variables del CI. Ni un agente ni el CI corren este
script.

## 4. CI: plan en cada PR/MR, apply con aprobación

| Momento | Qué corre |
|---|---|
| PR/MR | `fmt -check`, `validate` de módulos y ambientes, `terraform test` de los módulos (proveedor simulado), `tflint`, trivy y las pruebas del chequeo de permisos. Por ambiente: `plan` con `infra-plan`, chequeo de permisos y mapa de llamadas. El resultado va en un comentario (GitHub) o en una nota y el widget del MR (GitLab) |
| main | `plan` por ambiente y, en el environment protegido de cada ambiente (dev, después qa, después prod), `apply` **del mismo plan** con `infra-apply` |

- **GitHub:** environments `dev`, `qa` y `prod` con *Required reviewers*. Se
  aprueba desde la app de GitHub en el teléfono.
- **GitLab:** jobs manuales `aplicar:<ambiente>` en environments protegidos
  (*Allowed to deploy* y, con Premium, *Approval rules*). Se aprueba desde la
  web de GitLab en el teléfono.
- **Sin llaves JSON:** OIDC del CI → Workload Identity → cuenta de servicio.
- Nadie corre `apply` desde su máquina.

## 5. El módulo `micro-cloud-run`

Un bloque por micro y por ambiente:

```hcl
module "pagos" {
  source   = "../../modulos/micro-cloud-run"
  contexto = local.contexto

  nombre          = "pagos"
  repositorio     = "mi-org/pagos"
  pueden_llamarme = ["api-gateway", "facturacion"]
  publico         = false
  secretos        = ["pagos-proveedor-key"]
  usa             = { pubsub = ["pedidos-creados"], cloudsql = "principal" }
}
```

Crea:

- la cuenta de ejecución `<nombre>-sa`, con privilegio mínimo: logs, trazas,
  métricas, lectura de sus secretos, Pub/Sub y Cloud SQL si los usa;
- la cuenta de despliegue `<nombre>-ci`. Solo el repo del micro la usa, por
  Workload Identity. Tiene `run.developer` sobre **su** servicio,
  `artifactregistry.writer` sobre su repositorio y Cloud Build, que corre como
  ella;
- el servicio de Cloud Run (recursos v2: `google_cloud_run_v2_service`,
  `google_cloud_run_v2_service_iam_member`);
- su repositorio de Artifact Registry con tags inmutables, salvo que use uno
  compartido;
- sus secretos vacíos y su lectura. El valor se carga con
  `gcloud secrets versions add`, nunca en Terraform;
- opcionalmente, sus suscripciones de Pub/Sub, `publisher` en los temas donde
  publica, y el acceso a Cloud SQL.

### Quién hace qué: Terraform y el CI del micro

| Terraform (`gcp-infra`) | CI del micro |
|---|---|
| Cuentas, IAM, quién puede llamar, secretos (referencias), red, escalado, variables de entorno, sondas, Pub/Sub, Cloud SQL, repositorio de imágenes | Construye la imagen (Cloud Build) y la despliega: `gcloud run deploy <servicio> --image <imagen>`. Nada más |

Para que `plan` no revierta los deploys del CI, el servicio ignora
(`lifecycle.ignore_changes`) la imagen del contenedor y lo que gcloud escribe
en cada deploy: `client`, `client_version`, el nombre de la revisión y las
etiquetas y anotaciones de la revisión. Es el criterio del modo de revisiones
administradas de Cloud Foundation Fabric (`modules/cloud-run-v2`, que ignora
`client`, `client_version` y la anotación `operation-id`). Si cambias el env o
el escalado en `gcp-infra`, el apply crea una revisión nueva con la última
imagen desplegada. La versión de la imagen viaja en ella
(`OTEL_RESOURCE_ATTRIBUTES` como argumento de build), porque el deploy solo
cambia la imagen.

El servicio se crea con una imagen de relleno que no responde gRPC ni
`/healthz`. La sonda se agrega en un PR posterior al primer deploy.

## 6. Permisos entre micros

- **`pueden_llamarme`** da `roles/run.invoker` sobre el servicio solo a las
  cuentas que llaman: nombres de micros del mismo ambiente (`<nombre>-sa`) o
  emails de cuentas de servicio. La validación del módulo rechaza `allUsers`,
  `allAuthenticatedUsers`, grupos y comodines.
- **Ingress interno** salvo `publico = true`, que es solo para el gateway: ese
  ingress queda abierto y sin IAM al invocar, porque la autenticación la hace
  él, y no usa `allUsers`. Un servicio interno solo recibe tráfico de la VPC,
  así que quien lo llama sale por la VPC (`red.tf`: VPC, subred y Cloud NAT;
  salida `ALL_TRAFFIC`) con un ID token cuyo audience es la URL del servicio.
- **Mapa de quién llama a quién:** `scripts/permisos.py mapa` lo arma en
  mermaid a partir del plan (invocadores, publicadores y suscriptores de cada
  tema). Va en el comentario de cada PR/MR.
- **Chequeo en el CI:** `scripts/permisos.py chequear` revisa el estado
  planeado y rechaza:
  - `allUsers` o `allAuthenticatedUsers` fuera de un servicio público, e
    ingress abierto o IAM apagado en un servicio no público;
  - roles primitivos (owner, editor, viewer) para cualquiera, y roles de
    admin o `serviceAccountUser`/`serviceAccountTokenCreator` de proyecto para
    las cuentas de ejecución;
  - comodines en roles o miembros, y un `principalSet` de todo el pool.

  Sus pruebas (`scripts/test_permisos.py`) tienen casos que pasan y casos que
  fallan.
- **La autorización fina** (leer pero no crear) va en el código del micro, con
  los scopes o roles del token, y se documenta en su ficha.

## 7. Los micros: opción `infra`

`go-grpc-service` y `api-gateway` con `deploy_target=cloud-run` preguntan
`infra`:

| `infra` | Qué genera |
|---|---|
| `gcloud` (default; los proyectos ya generados no cambian con `copier update`) | Como hasta ahora: `cloudrun.<env>.yaml`, `scripts/setup_cloud_run*.sh` y `gcloud run services replace` |
| `gcp-infra` | Sin `cloudrun.<env>.yaml` ni scripts de setup. El CI hace `gcloud builds submit --service-account=<micro>-ci` y `gcloud run deploy --image`. `docs/ci-cd-setup.md` trae el bloque listo para pegar en `gcp-infra` y las variables del CI por ambiente |

Para proyectos nuevos en Google, `gcp-infra`.

### Crear un micro

Al crear un micro con `infra=gcp-infra`, la sesión del issue abre **dos**
PR/MR:

1. el del repo del micro, generado con copier;
2. el de `gcp-infra`, con el bloque de su `docs/ci-cd-setup.md` en
   `ambientes/<ambiente>/micros.tf` de cada ambiente donde corre, el
   `pueden_llamarme` de los servicios que va a llamar y un `output` con sus
   `variables_ci`.

El micro no se puede desplegar hasta que se aplica el segundo. Después del
apply, los valores de `tofu output <micro>` van a las variables del CI del
micro, por ambiente.

## 8. Migrar un micro de `gcloud` a `gcp-infra`

Esto es una guía. Cada proyecto se migra en su propio issue, con Victor: la
migración importa infraestructura que ya existe, y `import` está fuera del
alcance de los agentes (§9).

Con `infra=gcloud`, qa y prod comparten un proyecto (`<micro>-qa` y `<micro>`).
Con `gcp-infra`, cada ambiente es otro proyecto. Por eso:

1. **Preparar los proyectos.** Prod se queda en el proyecto actual. Para dev y
   qa se crean proyectos nuevos (lo hace Victor). Se corre la preparación
   inicial en los tres.
2. **qa (proyecto nuevo):** PR en `gcp-infra` con el bloque del micro. Las
   variables y secretos que tenía `cloudrun.qa.yaml` pasan a `env` y
   `env_secretos`, y los secretos se recargan con
   `gcloud secrets versions add`. Se aplica, se apunta el CI del micro a qa
   (variables por ambiente) y se prueba con un tag `qa-v*`.
3. **prod (proyecto actual):** los recursos ya existen, así que se importan.
   Hay que mantener los nombres: `id_cuenta_ejecucion = "<micro>-sa"`, que es
   el default, el servicio `<micro>` y `repositorio_imagenes = "<repo actual>"`
   si el repositorio no se llamaba como el micro. El PR lleva bloques
   `import { to = module.<micro>.google_cloud_run_v2_service.servicio, id = "projects/<p>/locations/<r>/services/<micro>" }`
   (y los de la cuenta, el repositorio y los secretos). El `plan` del CI tiene
   que mostrar **solo importaciones y cambios esperados**: ingress interno y
   IAM de invocador. Cuidado con el ingress. Con `gcloud` era abierto con IAM
   y pasa a interno, así que quien lo llama tiene que salir por la VPC antes
   del apply. Después del apply, otro PR borra los bloques `import`.
4. **El micro:**
   `copier update --defaults --vcs-ref=:current: --data infra=gcp-infra` en una
   rama. Desaparecen `cloudrun.<env>.yaml` y los scripts de setup, y cambia el
   deploy. Las variables del CI pasan a ser por ambiente: `GCP_PROJECT` y
   `GCP_DEPLOYER_SA` = `<micro>-ci`, que sale de los outputs.
5. **Limpieza:** la cuenta `ci-deployer` compartida y sus roles de proyecto
   (`run.admin`, `storage.admin`) se quitan cuando ningún micro los usa. El
   servicio `<micro>-qa` del proyecto de prod se borra a mano, después de
   validar qa en su proyecto nuevo.

## 9. Permisos de los agentes

En `templates/_base/claude-settings.json`, que llega a todas las plantillas:

| | Comandos (`terraform` y `tofu`) |
|---|---|
| Permitidos | `fmt`, `validate`, `init -backend=false`, `-chdir=modulos/*` init/validate, y `init`, `validate` y `plan` con `-chdir=ambientes/dev`; `tflint` |
| Denegados | `apply`, `destroy`, `import`, `state rm`, `state mv`, `state push` y `force-unlock`, con o sin `-chdir` |

`gcp-infra` además deniega `make apply`, `gcloud … add-iam-policy-binding`,
`set-iam-policy`, `delete` y los scripts de `preparacion/`. El `apply` solo lo
hace el CI, después de la aprobación de una persona. Un agente no usa
credenciales reales de gcloud. `plan` contra dev solo corre si la persona le da
credenciales de lectura.

## 10. Verificación de la plantilla

El job `gcp-infra` de `templates.yml` genera la plantilla con GitHub y con
GitLab, y con OpenTofu y con Terraform. Sobre cada una corre `fmt -check`,
`validate`, `terraform test` (proveedor simulado), `tflint`, trivy y las
pruebas del chequeo de permisos. Los jobs de `go-grpc-service` y `api-gateway`
generan también `infra=gcp-infra` con GitHub y GitLab, y compilan y prueban el
resultado.

## Fuera de alcance

- Crear proyectos de GCP reales o correr `apply` contra cualquier ambiente: lo
  hace Victor o el CI.
- Migrar la infraestructura que ya existe (`import`): un issue por proyecto
  (§8).
- El servidor de agentes, 1Password y los deploys aprobados desde el teléfono:
  issue aparte.
