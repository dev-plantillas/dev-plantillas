# Red de los micros. Los servicios internos (ingress interno) solo reciben
# tráfico de la VPC: los micros salen por aquí (Direct VPC egress) para
# llamarse entre ellos, y a internet por Cloud NAT.

resource "google_compute_network" "principal" {
  count = var.crear_red ? 1 : 0

  name                    = "principal"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "principal" {
  count = var.crear_red ? 1 : 0

  name                     = "principal-${var.region}"
  region                   = var.region
  network                  = google_compute_network.principal[0].id
  ip_cidr_range            = var.rango_subred
  private_ip_google_access = true

  log_config {
    aggregation_interval = "INTERVAL_10_MIN"
    flow_sampling        = 0.5
    metadata             = "INCLUDE_ALL_METADATA"
  }
}

resource "google_compute_router" "principal" {
  count = var.crear_red ? 1 : 0

  name    = "principal-${var.region}"
  region  = var.region
  network = google_compute_network.principal[0].id
}

resource "google_compute_router_nat" "principal" {
  count = var.crear_red ? 1 : 0

  name                               = "principal-${var.region}"
  region                             = var.region
  router                             = google_compute_router.principal[0].name
  nat_ip_allocate_option             = "AUTO_ONLY"
  source_subnetwork_ip_ranges_to_nat = "ALL_SUBNETWORKS_ALL_IP_RANGES"

  log_config {
    enable = true
    filter = "ERRORS_ONLY"
  }
}
