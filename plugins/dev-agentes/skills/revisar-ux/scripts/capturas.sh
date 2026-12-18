#!/usr/bin/env bash
# Capturas a 375, 768 y 1440 px y axe (WCAG 2.1 AA) de una o más URLs.
#
#   bash capturas.sh --salida <dir> [--anchos 375,768,1440] <url> [url...]
#
# Instala playwright y @axe-core/playwright una sola vez en una carpeta de
# caché, fuera del proyecto (instalar.sh).
# Exit 0 = sin violaciones serias o críticas, 1 = las hay o alguna URL no cargó,
# 2 = error de uso o de instalación.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
QUIEN=capturas
# shellcheck source=instalar.sh
source "$DIR/instalar.sh"

exec node "$DIR/capturas.mjs" --modulos "$CACHE" "$@"
