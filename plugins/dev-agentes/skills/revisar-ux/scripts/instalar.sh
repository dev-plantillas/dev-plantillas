#!/usr/bin/env bash
# Instala playwright y @axe-core/playwright (versiones fijas) una sola vez en
# una carpeta de caché, fuera del proyecto: no cambia su package.json ni su
# lockfile. Chromium se baja con `playwright install chromium` si falta.
# Lo usan capturas.sh y tablero.sh con `source`; deja la carpeta en $CACHE.
# Sale con 2 si falta node o falla la instalación.

PLAYWRIGHT_VERSION="1.64.0"      # la misma que la plantilla e2e-tests
AXE_VERSION="4.14.1"

CACHE="${DEV_AGENTES_UX_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/dev-agentes/revisar-ux}"
MARCA="$CACHE/.instalado-$PLAYWRIGHT_VERSION-$AXE_VERSION"
QUIEN="${QUIEN:-revisar-ux}"

command -v node >/dev/null || { echo "$QUIEN: falta node (≥ 20)" >&2; exit 2; }

if [ ! -f "$MARCA" ]; then
  echo "$QUIEN: instalando playwright@$PLAYWRIGHT_VERSION y @axe-core/playwright@$AXE_VERSION en $CACHE" >&2
  mkdir -p "$CACHE"
  printf '{ "private": true }\n' > "$CACHE/package.json"
  npm install --prefix "$CACHE" --no-audit --no-fund --silent \
    "playwright@$PLAYWRIGHT_VERSION" "@axe-core/playwright@$AXE_VERSION" >&2 \
    || { echo "$QUIEN: falló npm install" >&2; exit 2; }
  (cd "$CACHE" && npx --no-install playwright install chromium >&2) \
    || { echo "$QUIEN: falló playwright install chromium" >&2; exit 2; }
  touch "$MARCA"
fi
