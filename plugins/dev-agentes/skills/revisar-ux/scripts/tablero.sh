#!/usr/bin/env bash
# Tablero de comparación (docs/18 de dev-plantillas): nuestras capturas de 375
# y 1440 px al lado de las referencias del proyecto, y las calificaciones de
# impacto visual, jerarquía, marca y legibilidad.
#
#   bash tablero.sh --salida <dir> --nuestras <dir de capturas.sh> \
#        (--diseno <diseno.md> | --ref "Nombre|https://..." ...) \
#        [--calificaciones <json>] [--recapturar]
#
# Las capturas de las referencias son de sitios de terceros: quedan en
# <salida>/referencias/ como material interno y no se publican (ni al PR ni a
# Gemini). Al PR va tablero.md, que sólo enlaza las referencias.
# Exit 0 = tablero completo, 1 = alguna referencia no cargó o faltan capturas
# nuestras, 2 = error de uso o de instalación.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
QUIEN=tablero
# shellcheck source=instalar.sh
source "$DIR/instalar.sh"

exec node "$DIR/tablero.mjs" --modulos "$CACHE" "$@"
