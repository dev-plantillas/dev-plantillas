# Compatible con Terraform y OpenTofu: nada propio de una sola herramienta
# (sin bloques `cloud`, sin funciones de proveedor, sin tipos efímeros).
terraform {
  required_version = ">= 1.9.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 8.0, < 9.0"
    }
  }
}
