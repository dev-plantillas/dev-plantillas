# Temas de Pub/Sub del ambiente. Los micros publican (publica = [...]) o se
# suscriben (usa = { pubsub = [...] }) por nombre; el tema vive aquí para que
# exista antes que sus suscripciones (depends_on = [google_pubsub_topic.tema]
# en el bloque del micro).
locals {
  temas = [
    # "pedidos-creados",
  ]
}

resource "google_pubsub_topic" "tema" {
  for_each = toset(local.temas)

  name                       = each.value
  message_retention_duration = "86400s"
}
