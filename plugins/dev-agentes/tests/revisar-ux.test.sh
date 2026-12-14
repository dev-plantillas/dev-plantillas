#!/usr/bin/env bash
# Prueba de los scripts de /revisar-ux sobre tests/ux/pagina-prueba.html, que
# tiene errores a propósito. Necesita node y red la primera vez (instala
# playwright y Chromium en la caché de capturas.sh).
set -uo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL="$AQUI/../skills/revisar-ux/scripts"
SALIDA="$(mktemp -d)"
trap 'rm -rf "$SALIDA"' EXIT
fallos=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fallos=$((fallos + 1)); fi; }

PAGINA="$AQUI/ux/pagina-prueba.html"
command -v cygpath >/dev/null && PAGINA="$(cygpath -m "$PAGINA")"
URL="file://$([ "${PAGINA:0:1}" = / ] || echo /)$PAGINA"

bash "$SKILL/capturas.sh" --salida "$SALIDA" "$URL" > "$SALIDA/log.txt" 2>&1
codigo=$?
check "capturas: exit 1 con violaciones serias"  '[ "$codigo" = 1 ]'
for a in 375 768 1440; do
  check "capturas: PNG a $a px"                   "[ -s '$SALIDA/pagina-prueba-$a.png' ]"
done
check "axe: botón sin nombre"                     "grep -q button-name '$SALIDA/resumen.md'"
check "axe: contraste"                            "grep -q color-contrast '$SALIDA/resumen.md'"
check "desborde a 375 px"                         "grep -q '| 375 | .*❌ [0-9]*px' '$SALIDA/resumen.md'"
check "sin desborde a 1440 px"                    "grep -qE '\| 1440 \| [^|]*\| ✅ \|' '$SALIDA/resumen.md'"
check "área táctil de 24 px"                      "grep -q 'button.icono. «» 24×44' '$SALIDA/resumen.md'"
check "primera pantalla a 375 px"                 "[ -s '$SALIDA/pagina-prueba-375-pantalla.png' ]"
check "cortes de una página larga"                "[ -s '$SALIDA/pagina-prueba-375-corte-1.png' ] && [ -s '$SALIDA/pagina-prueba-375-corte-2.png' ]"
R="$SALIDA/resumen.md"
check "2.5.8: paginación pegada → aviso"          "sed -n '/no cumplen WCAG 2.5.8/,/cumplen 2.5.8 pero/p' '$R' | grep -q 'nav\[Páginas\] a. «1»'"
check "2.5.8: migas espaciadas → recomendación"   "sed -n '/cumplen 2.5.8 pero/,\$p' '$R' | grep -q 'nav\[Migas\] a. «Inicio»'"
check "deduplica: una línea por componente"       "[ \"\$(grep -c 'button.icono' '$R')\" = 1 ] && grep -q 'en todas las capturas' '$R'"
check "no cuenta el skip link oculto"             "! grep -q 'Saltar' '$R'"
check "radio invisible: mide su label"            "! grep -q 'Todos los pedidos' '$R'"
check "no cuenta enlaces dentro de una frase"     "! grep -q 'reembolsos' '$R'"
node "$SKILL/capturas.mjs" --salida "$SALIDA" 2>/dev/null; codigo=$?
check "uso: sin URLs → exit 2"                    '[ "$codigo" = 2 ]'

# Gemini: sin el binario, el paso se salta con exit 3 y una línea SKIP.
salida="$(GEMINI_BIN=gemini-que-no-existe bash "$SKILL/gemini-critica.sh" --salida "$SALIDA/g.md" "$SALIDA/pagina-prueba-375.png")"; codigo=$?
check "gemini: sin binario → SKIP, exit 3"        '[ "$codigo" = 3 ] && [[ "$salida" == "SKIP gemini: no está en el PATH" ]]'
salida="$(DEV_AGENTES_NO_GEMINI=1 bash "$SKILL/gemini-critica.sh" --salida "$SALIDA/g.md" "$SALIDA/pagina-prueba-375.png")"; codigo=$?
check "gemini: DEV_AGENTES_NO_GEMINI=1 → SKIP"    '[ "$codigo" = 3 ] && [[ "$salida" == SKIP* ]]'
bash "$SKILL/gemini-critica.sh" --salida "$SALIDA/g.md" 2>/dev/null; codigo=$?
check "gemini: sin capturas → exit 2"             '[ "$codigo" = 2 ]'

[ "$fallos" = 0 ] || { echo "--- log de capturas"; cat "$SALIDA/log.txt"; }
echo "$fallos fallos"
exit $((fallos > 0))
