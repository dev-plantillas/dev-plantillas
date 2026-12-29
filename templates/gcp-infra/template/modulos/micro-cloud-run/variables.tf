variable "contexto" {
  description = <<-EOT
    Datos del ambiente, iguales para todos los micros (local.contexto del
    ambiente): proyecto, región, nombre del ambiente, pool de Workload Identity
    (projects/<número>/locations/global/workloadIdentityPools/<pool>), bucket de
    Cloud Build y red para la salida por VPC (null = sin VPC).
  EOT
  type = object({
    proyecto      = string
    region        = string
    ambiente      = string
    pool_wif      = string
    bucket_builds = optional(string)
    red = optional(object({
      red    = string
      subred = string
    }))
  })

  validation {
    condition     = can(regex("^projects/[0-9]+/locations/global/workloadIdentityPools/[a-z0-9-]+$", var.contexto.pool_wif))
    error_message = "pool_wif: projects/<número>/locations/global/workloadIdentityPools/<pool> (número, no ID del proyecto)."
  }
}

variable "nombre" {
  description = "Nombre del micro: servicio de Cloud Run, repositorio de imágenes y prefijo de sus cuentas de servicio."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{0,25}[a-z0-9]$", var.nombre))
    error_message = "nombre: minúsculas, dígitos y guiones, 2 a 27 caracteres; empieza con letra y no termina en guion (la cuenta <nombre>-sa no puede pasar de 30)."
  }
}

variable "repositorio" {
  description = "Repo del micro en GitHub o GitLab (org/repo o grupo/subgrupo/repo). Solo ese repo puede usar la cuenta de despliegue por Workload Identity."
  type        = string

  validation {
    condition     = can(regex("^[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+)+$", var.repositorio)) && !strcontains(var.repositorio, "*")
    error_message = "repositorio: org/repo, sin comodines."
  }
}

variable "publico" {
  description = "true solo para el gateway: ingress abierto y sin chequeo de IAM al invocar. El resto es interno."
  type        = bool
  default     = false
}

variable "pueden_llamarme" {
  description = <<-EOT
    Quién puede invocar el servicio (roles/run.invoker sobre este servicio y
    nada más). Nombre de otro micro del mismo ambiente (se usa su cuenta
    <nombre>-sa) o email de una cuenta de servicio (p. ej. la de Cloud
    Scheduler). Nunca allUsers, allAuthenticatedUsers ni comodines.
  EOT
  type        = list(string)
  default     = []

  validation {
    condition = alltrue([
      for q in var.pueden_llamarme :
      can(regex("^[a-z][a-z0-9-]{0,25}[a-z0-9]$", q)) || can(regex("^[a-z0-9-]+@[a-z0-9-]+\\.iam\\.gserviceaccount\\.com$", q))
    ])
    error_message = "pueden_llamarme: nombres de micros o emails de cuentas de servicio (…@….iam.gserviceaccount.com). Sin allUsers, allAuthenticatedUsers, grupos ni comodines."
  }
}

variable "secretos" {
  description = "Secretos de Secret Manager del micro. El módulo crea el secreto vacío y da lectura solo a la cuenta de ejecución; el valor se carga aparte (gcloud secrets versions add), nunca en Terraform."
  type        = list(string)
  default     = []

  validation {
    condition     = alltrue([for s in var.secretos : can(regex("^[A-Za-z0-9_-]{1,255}$", s))])
    error_message = "secretos: IDs de Secret Manager (letras, dígitos, _ y -)."
  }
}

variable "env" {
  description = "Variables de entorno sin secretos (las que antes iban en cloudrun.<env>.yaml)."
  type        = map(string)
  default     = {}
}

variable "env_secretos" {
  description = "Variable de entorno => secreto de `secretos` (versión latest). Ej.: { DATABASE_URL = \"pagos-database-url\" }."
  type        = map(string)
  default     = {}
}

variable "usa" {
  description = <<-EOT
    Recursos de otros que usa el micro:
    - pubsub: temas a los que se suscribe (crea la suscripción <nombre>-<tema> y le da subscriber);
    - cloudsql: instancia de Cloud SQL (nombre en el mismo proyecto y región, o proyecto:región:instancia).
  EOT
  type = object({
    pubsub   = optional(list(string), [])
    cloudsql = optional(string)
  })
  default = {}
}

variable "publica" {
  description = "Temas de Pub/Sub en los que publica (roles/pubsub.publisher sobre cada tema). Los temas se declaran en temas.tf del ambiente."
  type        = list(string)
  default     = []
}

variable "puerto" {
  description = "Puerto del contenedor."
  type        = number
  default     = 8080
}

variable "http2" {
  description = "true para gRPC: Cloud Run habla h2c con el contenedor."
  type        = bool
  default     = false
}

variable "sonda" {
  description = <<-EOT
    Sonda de arranque y de vida. null = la de Cloud Run por defecto (TCP al
    puerto). grpc usa grpc.health.v1; http hace GET a `ruta`.
    Ojo: el primer apply crea el servicio con la imagen de relleno, que no
    responde gRPC ni `ruta`. Agrega la sonda después del primer deploy del micro.
  EOT
  type = object({
    tipo = string
    ruta = optional(string, "/healthz")
  })
  default = null

  validation {
    condition     = var.sonda == null || contains(["grpc", "http", "tcp"], try(var.sonda.tipo, ""))
    error_message = "sonda.tipo: grpc, http o tcp."
  }
}

variable "escalado" {
  description = "Instancias mínimas y máximas."
  type = object({
    min = optional(number, 0)
    max = optional(number, 5)
  })
  default = {}

  validation {
    condition     = var.escalado.min >= 0 && var.escalado.max >= 1 && var.escalado.min <= var.escalado.max
    error_message = "escalado: 0 <= min <= max y max >= 1."
  }
}

variable "cpu" {
  description = "Límite de CPU del contenedor."
  type        = string
  default     = "1"
}

variable "memoria" {
  description = "Límite de memoria del contenedor."
  type        = string
  default     = "512Mi"
}

variable "concurrencia" {
  description = "Pedidos simultáneos por instancia (null = default de Cloud Run)."
  type        = number
  default     = null
}

variable "timeout" {
  description = "Tiempo máximo por pedido."
  type        = string
  default     = "300s"
}

variable "salida_vpc" {
  description = "Con contexto.red: ALL_TRAFFIC (necesario para llamar a servicios internos; internet sale por Cloud NAT) o PRIVATE_RANGES_ONLY."
  type        = string
  default     = "ALL_TRAFFIC"

  validation {
    condition     = contains(["ALL_TRAFFIC", "PRIVATE_RANGES_ONLY"], var.salida_vpc)
    error_message = "salida_vpc: ALL_TRAFFIC o PRIVATE_RANGES_ONLY."
  }
}

variable "repositorio_imagenes" {
  description = "Repositorio de Artifact Registry compartido. null = el módulo crea uno propio con el nombre del micro."
  type        = string
  default     = null
}

variable "id_cuenta_ejecucion" {
  description = "ID de la cuenta de servicio con la que corre el servicio. null = <nombre>-sa (la misma que creaba docs/ci-cd-setup.md, para migrar sin cambiar de cuenta)."
  type        = string
  default     = null
}

variable "imagen_inicial" {
  description = "Imagen con la que se crea el servicio. Después la cambia el CI del micro y Terraform no la toca (ignore_changes)."
  type        = string
  default     = "us-docker.pkg.dev/cloudrun/container/hello"
}

variable "proteccion_borrado" {
  description = "Impide que un apply borre el servicio. Bajarlo a false es un cambio a propósito, en su propio PR."
  type        = bool
  default     = true
}

variable "etiquetas" {
  description = "Etiquetas extra para el servicio."
  type        = map(string)
  default     = {}
}
