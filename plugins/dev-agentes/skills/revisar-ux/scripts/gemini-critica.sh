#!/usr/bin/env bash
# Crítica independiente de Gemini sobre capturas de pantalla (paso opcional de
# /revisar-ux). No recibe la opinión de Claude: sólo las imágenes y el contexto
# de la pantalla (quién la usa y qué tarea resuelve).
#
#   bash gemini-critica.sh --contexto "<quién y para qué>" --salida <archivo.md> <captura.png> [...]
#
# Las capturas tienen que tener SÓLO datos de prueba o de QA (docs/16 §6).
# Gemini corre en modo `plan` (sólo lectura: no edita ni ejecuta nada) dentro
# de la carpeta de las capturas, que se confía sólo para esta ejecución.
#
# Exit 0 = crítica escrita en --salida · 3 = se salta el paso (sin gemini, sin
# credencial válida o falló la llamada; el motivo va en una línea SKIP) ·
# 2 = error de uso.
set -uo pipefail

CONTEXTO="" SALIDA="" IMAGENES=()
while [ $# -gt 0 ]; do
  case "$1" in
    --contexto) CONTEXTO="$2"; shift 2 ;;
    --salida) SALIDA="$2"; shift 2 ;;
    --*) echo "gemini-critica: opción desconocida $1" >&2; exit 2 ;;
    *) IMAGENES+=("$1"); shift ;;
  esac
done
[ -n "$SALIDA" ] && [ ${#IMAGENES[@]} -gt 0 ] || {
  echo "uso: gemini-critica.sh --contexto \"...\" --salida <archivo.md> <captura.png> [...]" >&2; exit 2; }

if [ "${DEV_AGENTES_NO_GEMINI:-}" = "1" ]; then echo "SKIP gemini: DEV_AGENTES_NO_GEMINI=1"; exit 3; fi
GEMINI="${GEMINI_BIN:-gemini}"
command -v "$GEMINI" >/dev/null || { echo "SKIP gemini: no está en el PATH"; exit 3; }

# Todas las capturas en una carpeta: Gemini sólo lee archivos de su workspace.
CARPETA="$(cd "$(dirname "${IMAGENES[0]}")" && pwd)"
REFS=""
for img in "${IMAGENES[@]}"; do
  [ -f "$img" ] || { echo "gemini-critica: no existe $img" >&2; exit 2; }
  [ "$(cd "$(dirname "$img")" && pwd)" = "$CARPETA" ] || {
    echo "gemini-critica: todas las capturas tienen que estar en la misma carpeta" >&2; exit 2; }
  REFS="$REFS @$(basename "$img")"
done

PROMPT="Eres un revisor de diseño de interfaces y de usabilidad. Revisa estas capturas de una misma pantalla en distintos anchos (el número del archivo es el ancho en px).
Contexto de la pantalla: ${CONTEXTO:-sin contexto}.
Los datos que ves son ficticios: no los comentes.
Da una crítica independiente y concreta, en español, con este formato Markdown:
1. **Lo más grave** (máximo 5 puntos, cada uno con la captura y la zona donde se ve).
2. **Heurísticas de Nielsen**: sólo las que se incumplen, con el número de la heurística.
3. **Accesibilidad visual**: contraste, tamaño de texto, áreas táctiles (mínimo 44 px), foco, orden de lectura.
4. **Responsive**: qué se rompe o se desperdicia en cada ancho.
5. **Jerarquía visual y textos**: si la acción principal se distingue, si los botones dicen qué hacen.
No propongas un rediseño completo: sólo hallazgos con su arreglo puntual.
Imágenes:$REFS"

LOG="$(mktemp)"
trap 'rm -f "$LOG"' EXIT
if (cd "$CARPETA" && "$GEMINI" --skip-trust --approval-mode plan -o text ${GEMINI_MODELO:+-m "$GEMINI_MODELO"} -p "$PROMPT") >"$LOG" 2>&1 \
   && [ -s "$LOG" ] && ! grep -qiE 'critical error|no longer supported|please set an auth method' "$LOG"; then
  # Quita los avisos del CLI que no son parte de la respuesta.
  grep -vE '^(Ripgrep is not available|Loaded cached credentials|Approval mode overridden)' "$LOG" > "$SALIDA"
  echo "OK gemini: crítica en $SALIDA"
  exit 0
fi
MOTIVO="$(grep -iE 'error|not supported|auth|quota|denied' "$LOG" | head -1 | cut -c1-200)"
echo "SKIP gemini: falló la llamada (${MOTIVO:-sin salida}). Revisa la credencial: GEMINI_API_KEY de pago o Vertex AI (docs/16 §6)"
exit 3
