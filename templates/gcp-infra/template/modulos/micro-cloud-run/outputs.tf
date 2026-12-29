output "servicio" {
  description = "Nombre del servicio de Cloud Run (igual en todos los ambientes: cada ambiente es otro proyecto)."
  value       = google_cloud_run_v2_service.servicio.name
}

output "url" {
  description = "URL del servicio (los internos solo responden desde la VPC y con ID token)."
  value       = google_cloud_run_v2_service.servicio.uri
}

output "cuenta_ejecucion" {
  description = "Email de la cuenta con la que corre el servicio."
  value       = local.email_ejecucion
}

output "cuenta_despliegue" {
  description = "Email de la cuenta que usa el CI del micro (GCP_DEPLOYER_SA)."
  value       = local.email_despliegue
}

output "repositorio_imagenes" {
  description = "Ruta del repositorio de imágenes en Artifact Registry."
  value       = "${local.region}-docker.pkg.dev/${local.proyecto}/${local.repo_imagenes}"
}

output "variables_ci" {
  description = "Variables que el CI del micro necesita para este ambiente (no son secretos)."
  value = {
    GCP_PROJECT     = local.proyecto
    GCP_DEPLOYER_SA = local.email_despliegue
    REGION          = local.region
    REPO_NAME       = local.repo_imagenes
  }
}
