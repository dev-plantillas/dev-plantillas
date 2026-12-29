variable "proyecto" {
  description = "ID del proyecto de GCP del ambiente."
  type        = string
}

variable "region" {
  description = "Región de Cloud Run, Artifact Registry y la subred."
  type        = string
}

variable "ambiente" {
  description = "dev, qa o prod."
  type        = string

  validation {
    condition     = contains(["dev", "qa", "prod"], var.ambiente)
    error_message = "ambiente: dev, qa o prod."
  }
}

variable "pool_wif" {
  description = "ID del pool de Workload Identity que creó la preparación inicial."
  type        = string
}

variable "crear_red" {
  description = "Crea la VPC, la subred y Cloud NAT por los que salen los micros (necesario para llamar a servicios internos)."
  type        = bool
  default     = true
}

variable "rango_subred" {
  description = "Rango de la subred de los micros (Direct VPC egress usa IPs de aquí)."
  type        = string
  default     = "10.10.0.0/24"
}
