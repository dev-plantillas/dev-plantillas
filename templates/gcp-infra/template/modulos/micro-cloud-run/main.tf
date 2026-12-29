# Módulo micro-cloud-run: el esqueleto de un micro en Cloud Run.
#
# División del trabajo (docs/19 de dev-plantillas):
#   - Terraform (este módulo, repo gcp-infra): cuentas de servicio, IAM, quién
#     puede llamar a quién, acceso a secretos, red, escalado, variables de
#     entorno, sondas, Pub/Sub, Cloud SQL y repositorio de imágenes.
#   - CI del micro: construye la imagen y la despliega con
#     `gcloud run deploy <servicio> --image <imagen>`. Cada deploy es una
#     revisión nueva con el mismo esqueleto.
# Para que `plan` no revierta la imagen que desplegó el CI, el servicio ignora
# la imagen y lo que gcloud escribe en cada deploy (client, client_version,
# nombre de la revisión, etiquetas y anotaciones de la revisión). Mismo enfoque
# que el modo de revisiones administradas de Cloud Foundation Fabric
# (modules/cloud-run-v2), que ignora client, client_version y la anotación
# operation-id.
#
# Los emails de las cuentas se arman como texto (no con la salida del recurso)
# para que se conozcan en `plan`: el chequeo de permisos y el mapa de llamadas
# (scripts/permisos.py) leen el plan y necesitan ver quién recibe cada rol.

locals {
  proyecto = var.contexto.proyecto
  region   = var.contexto.region
  sufijo   = "iam.gserviceaccount.com"

  id_ejecucion       = coalesce(var.id_cuenta_ejecucion, "${var.nombre}-sa")
  id_despliegue      = "${var.nombre}-ci"
  email_ejecucion    = "${local.id_ejecucion}@${local.proyecto}.${local.sufijo}"
  email_despliegue   = "${local.id_despliegue}@${local.proyecto}.${local.sufijo}"
  miembro_ejecucion  = "serviceAccount:${local.email_ejecucion}"
  miembro_despliegue = "serviceAccount:${local.email_despliegue}"
  ruta_ejecucion     = "projects/${local.proyecto}/serviceAccounts/${local.email_ejecucion}"
  ruta_despliegue    = "projects/${local.proyecto}/serviceAccounts/${local.email_despliegue}"

  # El pool mapea el repo a attribute.repository para GitHub y para GitLab
  # (preparacion/preparar-proyecto.sh): un solo principalSet sirve a los dos.
  principal_repo = "principalSet://iam.googleapis.com/${var.contexto.pool_wif}/attribute.repository/${var.repositorio}"

  llamadores = toset([
    for q in var.pueden_llamarme :
    strcontains(q, "@") ? "serviceAccount:${q}" : "serviceAccount:${q}-sa@${local.proyecto}.${local.sufijo}"
  ])

  crear_repo_imagenes = var.repositorio_imagenes == null
  repo_imagenes       = local.crear_repo_imagenes ? var.nombre : var.repositorio_imagenes
  bucket_builds       = coalesce(var.contexto.bucket_builds, "${local.proyecto}_cloudbuild")

  cloudsql = var.usa.cloudsql == null ? null : (
    strcontains(var.usa.cloudsql, ":") ? var.usa.cloudsql : "${local.proyecto}:${local.region}:${var.usa.cloudsql}"
  )

  # Roles de proyecto de la cuenta de ejecución: telemetría y, si usa Cloud
  # SQL, el conector. Nada de admin ni roles primitivos (lo rechaza el chequeo).
  roles_ejecucion = toset(concat(
    ["roles/logging.logWriter", "roles/cloudtrace.agent", "roles/monitoring.metricWriter"],
    local.cloudsql == null ? [] : ["roles/cloudsql.client"],
  ))

  # La cuenta de despliegue lanza Cloud Build corriendo como ella misma
  # (gcloud builds submit --service-account) y escribe sus logs.
  roles_despliegue = toset(["roles/cloudbuild.builds.editor", "roles/logging.logWriter"])

  etiquetas = merge(var.etiquetas, {
    micro          = var.nombre
    ambiente       = var.contexto.ambiente
    publico        = tostring(var.publico)
    gestionado-por = "terraform"
  })
}

# -----------------------------------------------------------------------------
# Cuentas de servicio
# -----------------------------------------------------------------------------

resource "google_service_account" "ejecucion" {
  project      = local.proyecto
  account_id   = local.id_ejecucion
  display_name = "${var.nombre}: ejecución en Cloud Run"
  description  = "Corre el servicio ${var.nombre}. Privilegio mínimo; administrada por gcp-infra."
}

resource "google_service_account" "despliegue" {
  project      = local.proyecto
  account_id   = local.id_despliegue
  display_name = "${var.nombre}: despliegue desde CI"
  description  = "La usa el CI de ${var.repositorio} por Workload Identity. Administrada por gcp-infra."
}

resource "google_project_iam_member" "ejecucion" {
  for_each = local.roles_ejecucion

  project    = local.proyecto
  role       = each.value
  member     = local.miembro_ejecucion
  depends_on = [google_service_account.ejecucion]
}

resource "google_project_iam_member" "despliegue" {
  for_each = local.roles_despliegue

  project    = local.proyecto
  role       = each.value
  member     = local.miembro_despliegue
  depends_on = [google_service_account.despliegue]
}

# Solo el repo del micro puede usar la cuenta de despliegue (sin llaves JSON).
resource "google_service_account_iam_member" "wif_despliegue" {
  service_account_id = local.ruta_despliegue
  role               = "roles/iam.workloadIdentityUser"
  member             = local.principal_repo
  depends_on         = [google_service_account.despliegue]
}

# El deploy crea revisiones que corren como la cuenta de ejecución.
resource "google_service_account_iam_member" "despliegue_usa_ejecucion" {
  service_account_id = local.ruta_ejecucion
  role               = "roles/iam.serviceAccountUser"
  member             = local.miembro_despliegue
  depends_on         = [google_service_account.ejecucion, google_service_account.despliegue]
}

# Cloud Build corre como la cuenta de despliegue.
resource "google_service_account_iam_member" "despliegue_se_usa" {
  service_account_id = local.ruta_despliegue
  role               = "roles/iam.serviceAccountUser"
  member             = local.miembro_despliegue
  depends_on         = [google_service_account.despliegue]
}

resource "google_storage_bucket_iam_member" "despliegue_fuentes" {
  bucket     = local.bucket_builds
  role       = "roles/storage.objectUser"
  member     = local.miembro_despliegue
  depends_on = [google_service_account.despliegue]
}

# -----------------------------------------------------------------------------
# Artifact Registry
# -----------------------------------------------------------------------------

resource "google_artifact_registry_repository" "imagenes" {
  count = local.crear_repo_imagenes ? 1 : 0

  project       = local.proyecto
  location      = local.region
  repository_id = var.nombre
  format        = "DOCKER"
  description   = "Imágenes de ${var.nombre}. Las publica su CI."
  labels        = local.etiquetas

  docker_config {
    # El tag de la imagen es el tag de git (qa-v1.2.3): no se reescribe.
    immutable_tags = true
  }
}

resource "google_artifact_registry_repository_iam_member" "despliegue_escribe" {
  project    = local.proyecto
  location   = local.region
  repository = local.crear_repo_imagenes ? google_artifact_registry_repository.imagenes[0].repository_id : local.repo_imagenes
  role       = "roles/artifactregistry.writer"
  member     = local.miembro_despliegue
  depends_on = [google_service_account.despliegue]
}

# -----------------------------------------------------------------------------
# Secretos: el contenedor del secreto, nunca el valor
# -----------------------------------------------------------------------------

resource "google_secret_manager_secret" "secreto" {
  for_each = toset(var.secretos)

  project   = local.proyecto
  secret_id = each.value
  labels    = local.etiquetas

  replication {
    auto {}
  }
}

resource "google_secret_manager_secret_iam_member" "lectura" {
  for_each = google_secret_manager_secret.secreto

  project    = local.proyecto
  secret_id  = each.value.secret_id
  role       = "roles/secretmanager.secretAccessor"
  member     = local.miembro_ejecucion
  depends_on = [google_service_account.ejecucion]
}

# -----------------------------------------------------------------------------
# Pub/Sub
# -----------------------------------------------------------------------------

resource "google_pubsub_topic_iam_member" "publica" {
  for_each = toset(var.publica)

  project    = local.proyecto
  topic      = each.value
  role       = "roles/pubsub.publisher"
  member     = local.miembro_ejecucion
  depends_on = [google_service_account.ejecucion]
}

resource "google_pubsub_subscription" "suscripcion" {
  for_each = toset(var.usa.pubsub)

  project = local.proyecto
  name    = "${var.nombre}-${each.value}"
  topic   = "projects/${local.proyecto}/topics/${each.value}"
  labels  = local.etiquetas

  ack_deadline_seconds       = 30
  message_retention_duration = "604800s"

  expiration_policy {
    ttl = "" # no vence por inactividad
  }
}

resource "google_pubsub_subscription_iam_member" "consume" {
  for_each = google_pubsub_subscription.suscripcion

  project      = local.proyecto
  subscription = each.value.name
  role         = "roles/pubsub.subscriber"
  member       = local.miembro_ejecucion
  depends_on   = [google_service_account.ejecucion]
}

# -----------------------------------------------------------------------------
# Servicio de Cloud Run
# -----------------------------------------------------------------------------

resource "google_cloud_run_v2_service" "servicio" {
  project             = local.proyecto
  location            = local.region
  name                = var.nombre
  labels              = local.etiquetas
  deletion_protection = var.proteccion_borrado

  # Interno salvo el gateway. Los servicios internos solo reciben tráfico de la
  # VPC: quien los llama sale por la VPC (contexto.red) y presenta un ID token
  # de una cuenta con roles/run.invoker (pueden_llamarme).
  ingress              = var.publico ? "INGRESS_TRAFFIC_ALL" : "INGRESS_TRAFFIC_INTERNAL_ONLY"
  invoker_iam_disabled = var.publico

  template {
    service_account                  = local.email_ejecucion
    timeout                          = var.timeout
    max_instance_request_concurrency = var.concurrencia

    scaling {
      min_instance_count = var.escalado.min
      max_instance_count = var.escalado.max
    }

    dynamic "vpc_access" {
      for_each = var.contexto.red == null ? [] : [var.contexto.red]
      content {
        egress = var.salida_vpc
        network_interfaces {
          network    = vpc_access.value.red
          subnetwork = vpc_access.value.subred
        }
      }
    }

    dynamic "volumes" {
      for_each = local.cloudsql == null ? [] : [local.cloudsql]
      content {
        name = "cloudsql"
        cloud_sql_instance {
          instances = [volumes.value]
        }
      }
    }

    containers {
      image = var.imagen_inicial

      ports {
        name           = var.http2 ? "h2c" : "http1"
        container_port = var.puerto
      }

      resources {
        limits = {
          cpu    = var.cpu
          memory = var.memoria
        }
      }

      dynamic "env" {
        for_each = var.env
        content {
          name  = env.key
          value = env.value
        }
      }

      dynamic "env" {
        for_each = var.env_secretos
        content {
          name = env.key
          value_source {
            secret_key_ref {
              secret  = try(google_secret_manager_secret.secreto[env.value].secret_id, env.value)
              version = "latest"
            }
          }
        }
      }

      dynamic "volume_mounts" {
        for_each = local.cloudsql == null ? [] : ["cloudsql"]
        content {
          name       = "cloudsql"
          mount_path = "/cloudsql"
        }
      }

      dynamic "startup_probe" {
        for_each = var.sonda == null ? [] : [var.sonda]
        content {
          initial_delay_seconds = 0
          period_seconds        = 5
          failure_threshold     = 10
          timeout_seconds       = 3

          dynamic "grpc" {
            for_each = startup_probe.value.tipo == "grpc" ? [1] : []
            content {
              port = var.puerto
            }
          }
          dynamic "http_get" {
            for_each = startup_probe.value.tipo == "http" ? [1] : []
            content {
              path = startup_probe.value.ruta
              port = var.puerto
            }
          }
          dynamic "tcp_socket" {
            for_each = startup_probe.value.tipo == "tcp" ? [1] : []
            content {
              port = var.puerto
            }
          }
        }
      }

      dynamic "liveness_probe" {
        for_each = var.sonda == null || try(var.sonda.tipo, "") == "tcp" ? [] : [var.sonda]
        content {
          period_seconds    = 30
          failure_threshold = 3
          timeout_seconds   = 3

          dynamic "grpc" {
            for_each = liveness_probe.value.tipo == "grpc" ? [1] : []
            content {
              port = var.puerto
            }
          }
          dynamic "http_get" {
            for_each = liveness_probe.value.tipo == "http" ? [1] : []
            content {
              path = liveness_probe.value.ruta
              port = var.puerto
            }
          }
        }
      }
    }
  }

  lifecycle {
    # Lo escribe el CI del micro en cada deploy (gcloud run deploy --image).
    ignore_changes = [
      client,
      client_version,
      template[0].revision,
      template[0].labels,
      template[0].annotations,
      template[0].containers[0].image,
    ]

    precondition {
      condition     = alltrue([for s in values(var.env_secretos) : contains(var.secretos, s)])
      error_message = "env_secretos: cada secreto tiene que estar en `secretos` (el micro solo lee los suyos)."
    }

    precondition {
      condition     = length(setintersection(keys(var.env), keys(var.env_secretos))) == 0
      error_message = "Una variable no puede estar a la vez en env y en env_secretos."
    }
  }

  depends_on = [
    google_service_account.ejecucion,
    google_secret_manager_secret_iam_member.lectura,
    google_project_iam_member.ejecucion,
  ]
}

# Quién puede llamar a este servicio: solo las cuentas de pueden_llamarme.
resource "google_cloud_run_v2_service_iam_member" "invocador" {
  for_each = local.llamadores

  project  = local.proyecto
  location = local.region
  name     = google_cloud_run_v2_service.servicio.name
  role     = "roles/run.invoker"
  member   = each.value
}

# El CI del micro despliega revisiones nuevas en ESTE servicio y en ningún otro.
resource "google_cloud_run_v2_service_iam_member" "despliegue" {
  project    = local.proyecto
  location   = local.region
  name       = google_cloud_run_v2_service.servicio.name
  role       = "roles/run.developer"
  member     = local.miembro_despliegue
  depends_on = [google_service_account.despliegue]
}
