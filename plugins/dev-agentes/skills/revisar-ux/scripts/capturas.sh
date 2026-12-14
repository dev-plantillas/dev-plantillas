#!/usr/bin/env bash
# Capturas a 375, 768 y 1440 px y axe (WCAG 2.1 AA) de una o más URLs.
#
#   bash capturas.sh --salida <dir> [--anchos 375,768,1440] <url> [url...]
#
# Instala playwright y @axe-core/playwright (versiones fijas) una sola vez en
# una carpeta de caché, fuera del proyecto: no cambia su package.json ni su
# lockfile. Chromium se baja con `playwright install chromium` si falta.
# Exit 0 = sin violaciones serias o críticas, 1 = las hay o alguna URL no cargó,
# 2 = error de uso o de instalación.
set -euo pipefail

PLAYWRIGHT_VERSION="1.64.0"      # la misma que la plantilla e2e-tests
AXE_VERSION="4.14.1"

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CACHE="${DEV_AGENTES_UX_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/dev-agentes/revisar-ux}"
MARCA="$CACHE/.instalado-$PLAYWRIGHT_VERSION-$AXE_VERSION"

command -v node >/dev/null || { echo "capturas: falta node (≥ 20)" >&2; exit 2; }

if [ ! -f "$MARCA" ]; then
  echo "capturas: instalando playwright@$PLAYWRIGHT_VERSION y @axe-core/playwright@$AXE_VERSION en $CACHE" >&2
  mkdir -p "$CACHE"
  printf '{ "private": true }\n' > "$CACHE/package.json"
  npm install --prefix "$CACHE" --no-audit --no-fund --silent \
    "playwright@$PLAYWRIGHT_VERSION" "@axe-core/playwright@$AXE_VERSION" >&2 \
    || { echo "capturas: falló npm install" >&2; exit 2; }
  (cd "$CACHE" && npx --no-install playwright install chromium >&2) \
    || { echo "capturas: falló playwright install chromium" >&2; exit 2; }
  touch "$MARCA"
fi

exec node "$DIR/capturas.mjs" --modulos "$CACHE" "$@"
