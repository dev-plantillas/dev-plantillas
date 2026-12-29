# Un bloque por micro (modulos/micro-cloud-run/README.md). Al crear un micro, su
# sesión abre un PR/MR aquí con el bloque que trae su docs/ci-cd-setup.md.
# El mapa de quién llama a quién sale de estos bloques en cada PR/MR.
#
# module "pagos" {
#   source   = "../../modulos/micro-cloud-run"
#   contexto = local.contexto
#
#   nombre          = "pagos"
#   repositorio     = "mi-org/pagos"
#   pueden_llamarme = ["api-gateway", "facturacion"]
#   secretos        = ["pagos-proveedor-key"]
#   usa             = { pubsub = ["pedidos-creados"], cloudsql = "principal" }
#
#   depends_on = [google_pubsub_topic.tema]
# }
#
# output "pagos" {
#   description = "Variables del CI de pagos en este ambiente."
#   value       = module.pagos.variables_ci
# }
