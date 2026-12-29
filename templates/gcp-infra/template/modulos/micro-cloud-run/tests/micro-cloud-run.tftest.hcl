# Pruebas del módulo con el proveedor simulado: no hacen falta credenciales ni
# un proyecto de GCP. `tofu test` / `terraform test` desde modulos/micro-cloud-run.

mock_provider "google" {}

variables {
  contexto = {
    proyecto = "demo-dev"
    region   = "us-central1"
    ambiente = "dev"
    pool_wif = "projects/123456789/locations/global/workloadIdentityPools/ci-pool"
  }
  nombre      = "pagos"
  repositorio = "mi-org/pagos"
}

run "interno_por_defecto" {
  command = plan

  variables {
    pueden_llamarme = ["api-gateway", "facturacion"]
  }

  assert {
    condition     = google_cloud_run_v2_service.servicio.ingress == "INGRESS_TRAFFIC_INTERNAL_ONLY"
    error_message = "Un micro no público tiene que tener ingress interno."
  }
  assert {
    condition     = google_cloud_run_v2_service.servicio.invoker_iam_disabled == false
    error_message = "Un micro no público tiene que exigir IAM para invocarlo."
  }
  assert {
    condition     = google_cloud_run_v2_service.servicio.labels["publico"] == "false"
    error_message = "La etiqueta publico la lee el chequeo de permisos."
  }
  assert {
    condition = toset(keys(google_cloud_run_v2_service_iam_member.invocador)) == toset([
      "serviceAccount:api-gateway-sa@demo-dev.iam.gserviceaccount.com",
      "serviceAccount:facturacion-sa@demo-dev.iam.gserviceaccount.com",
    ])
    error_message = "run.invoker solo para las cuentas de pueden_llamarme."
  }
  assert {
    condition     = alltrue([for m in google_cloud_run_v2_service_iam_member.invocador : m.role == "roles/run.invoker"])
    error_message = "pueden_llamarme da roles/run.invoker y nada más."
  }
  assert {
    condition     = google_cloud_run_v2_service.servicio.template[0].service_account == "pagos-sa@demo-dev.iam.gserviceaccount.com"
    error_message = "El servicio corre con <nombre>-sa."
  }
  assert {
    condition     = google_service_account_iam_member.wif_despliegue.member == "principalSet://iam.googleapis.com/projects/123456789/locations/global/workloadIdentityPools/ci-pool/attribute.repository/mi-org/pagos"
    error_message = "Solo el repo del micro usa la cuenta de despliegue."
  }
  assert {
    condition     = length(google_artifact_registry_repository.imagenes) == 1
    error_message = "Sin repositorio compartido, el módulo crea uno propio."
  }
  assert {
    condition     = google_cloud_run_v2_service_iam_member.despliegue.role == "roles/run.developer"
    error_message = "El CI del micro despliega con run.developer sobre su servicio."
  }
}

run "sin_llamadores_no_hay_invocadores" {
  command = plan

  assert {
    condition     = length(google_cloud_run_v2_service_iam_member.invocador) == 0
    error_message = "Sin pueden_llamarme nadie puede invocar el servicio."
  }
}

run "gateway_publico" {
  command = plan

  variables {
    nombre  = "api-gateway"
    publico = true
  }

  assert {
    condition     = google_cloud_run_v2_service.servicio.ingress == "INGRESS_TRAFFIC_ALL"
    error_message = "El gateway recibe tráfico de internet."
  }
  assert {
    condition     = google_cloud_run_v2_service.servicio.invoker_iam_disabled == true
    error_message = "El gateway no exige IAM (la auth la hace él): sin allUsers."
  }
}

run "secretos_pubsub_y_cloudsql" {
  command = plan

  variables {
    secretos     = ["pagos-proveedor-key", "pagos-database-url"]
    env_secretos = { DATABASE_URL = "pagos-database-url" }
    env          = { LOG_LEVEL = "info" }
    usa          = { pubsub = ["pedidos-creados"], cloudsql = "principal" }
    publica      = ["pagos-confirmados"]
    http2        = true
    puerto       = 50051
  }

  assert {
    condition     = length(google_secret_manager_secret_iam_member.lectura) == 2
    error_message = "Lectura sobre cada secreto propio."
  }
  assert {
    condition     = alltrue([for m in google_secret_manager_secret_iam_member.lectura : m.role == "roles/secretmanager.secretAccessor" && m.member == "serviceAccount:pagos-sa@demo-dev.iam.gserviceaccount.com"])
    error_message = "Solo la cuenta de ejecución lee los secretos, y solo los lee."
  }
  assert {
    condition     = length(google_cloud_run_v2_service.servicio.template[0].volumes[0].cloud_sql_instance[0].instances) == 1 && contains(google_cloud_run_v2_service.servicio.template[0].volumes[0].cloud_sql_instance[0].instances, "demo-dev:us-central1:principal")
    error_message = "cloudsql por nombre se completa con proyecto y región."
  }
  assert {
    condition     = contains(keys(google_project_iam_member.ejecucion), "roles/cloudsql.client")
    error_message = "Usar Cloud SQL da roles/cloudsql.client."
  }
  assert {
    condition     = google_pubsub_subscription.suscripcion["pedidos-creados"].name == "pagos-pedidos-creados"
    error_message = "La suscripción se llama <micro>-<tema>."
  }
  assert {
    condition     = google_pubsub_topic_iam_member.publica["pagos-confirmados"].role == "roles/pubsub.publisher"
    error_message = "publica da publisher sobre el tema."
  }
  assert {
    condition     = google_cloud_run_v2_service.servicio.template[0].containers[0].ports[0].name == "h2c"
    error_message = "http2 = true habla h2c (gRPC)."
  }
}

run "roles_sin_admin_ni_primitivos" {
  command = plan

  variables {
    usa = { cloudsql = "otro-proyecto:us-east1:base" }
  }

  assert {
    condition = alltrue([
      for r in concat(keys(google_project_iam_member.ejecucion), keys(google_project_iam_member.despliegue)) :
      !contains(["roles/owner", "roles/editor", "roles/viewer"], r) && !strcontains(lower(r), "admin")
    ])
    error_message = "Las cuentas del micro no reciben roles primitivos ni de admin."
  }
  assert {
    condition     = length(google_cloud_run_v2_service.servicio.template[0].volumes[0].cloud_sql_instance[0].instances) == 1 && contains(google_cloud_run_v2_service.servicio.template[0].volumes[0].cloud_sql_instance[0].instances, "otro-proyecto:us-east1:base")
    error_message = "cloudsql con proyecto:región:instancia se usa tal cual."
  }
}

run "repositorio_compartido" {
  command = plan

  variables {
    repositorio_imagenes = "imagenes"
  }

  assert {
    condition     = length(google_artifact_registry_repository.imagenes) == 0
    error_message = "Con repositorio compartido no se crea uno propio."
  }
  assert {
    condition     = google_artifact_registry_repository_iam_member.despliegue_escribe.repository == "imagenes"
    error_message = "El CI escribe en el repositorio compartido."
  }
}

run "con_red_sale_por_vpc" {
  command = plan

  variables {
    contexto = {
      proyecto = "demo-dev"
      region   = "us-central1"
      ambiente = "dev"
      pool_wif = "projects/123456789/locations/global/workloadIdentityPools/ci-pool"
      red      = { red = "principal", subred = "principal-us-central1" }
    }
  }

  assert {
    condition     = google_cloud_run_v2_service.servicio.template[0].vpc_access[0].egress == "ALL_TRAFFIC"
    error_message = "Con red, el micro sale por la VPC para llegar a los servicios internos."
  }
}

run "rechaza_allusers" {
  command = plan

  variables {
    pueden_llamarme = ["allUsers"]
  }

  expect_failures = [var.pueden_llamarme]
}

run "rechaza_allauthenticatedusers" {
  command = plan

  variables {
    pueden_llamarme = ["allAuthenticatedUsers"]
  }

  expect_failures = [var.pueden_llamarme]
}

run "rechaza_comodines" {
  command = plan

  variables {
    pueden_llamarme = ["*@demo-dev.iam.gserviceaccount.com"]
  }

  expect_failures = [var.pueden_llamarme]
}

run "rechaza_repositorio_con_comodin" {
  command = plan

  variables {
    repositorio = "mi-org/*"
  }

  expect_failures = [var.repositorio]
}

run "rechaza_secreto_ajeno" {
  command = plan

  variables {
    secretos     = ["pagos-proveedor-key"]
    env_secretos = { CLAVE = "facturacion-key" }
  }

  expect_failures = [google_cloud_run_v2_service.servicio]
}

run "rechaza_nombre_largo" {
  command = plan

  variables {
    nombre = "un-nombre-demasiado-largo-para-sa"
  }

  expect_failures = [var.nombre]
}
