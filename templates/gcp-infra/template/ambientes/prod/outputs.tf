output "numero_proyecto" {
  description = "Número del proyecto (va en GCP_WIF_PROVIDER / GCP_WIF_AUD de los micros)."
  value       = data.google_project.este.number
}

output "pool_wif" {
  description = "Nombre completo del pool de Workload Identity."
  value       = local.contexto.pool_wif
}
