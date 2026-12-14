#!/usr/bin/env bash
# Crítica independiente de Gemini sobre capturas de pantalla (paso opcional de
# /revisar-ux). No recibe la opinión de Claude: sólo las imágenes y el contexto
# de la pantalla (quién la usa, qué tarea resuelve y qué es interactivo).
#
#   bash gemini-critica.sh --contexto "<quién, para qué, qué es interactivo>" --salida <archivo.md> <captura.png> [...]
#
# Agrupa las capturas por página (el prefijo antes de -<ancho>[-pantalla|-corte-N].png,
# como las nombra capturas.sh) y hace una llamada por página: Gemini nunca mezcla
# páginas distintas. --salida queda con una línea de cabecera (modelo y versión
# del CLI) y una sección «## <página>» por página.
#
# Las capturas tienen que tener SÓLO datos de prueba o de QA (docs/16 §6).
# Gemini corre en modo `plan` (sólo lectura: no edita ni ejecuta nada) dentro
# de la carpeta de las capturas, que se confía sólo para esta ejecución.
#
# Exit 0 = crítica escrita en --salida (si falló alguna página, su sección dice
# SKIP) · 3 = se salta el paso (sin gemini, sin node, sin credencial válida o
# fallaron todas las llamadas; el motivo va en una línea SKIP) · 2 = error de uso.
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

# Todas las capturas en una carpeta: Gemini sólo lee archivos de su workspace.
CARPETA="$(cd "$(dirname "${IMAGENES[0]}")" 2>/dev/null && pwd)"
for img in "${IMAGENES[@]}"; do
  [ -f "$img" ] || { echo "gemini-critica: no existe $img" >&2; exit 2; }
  [ "$(cd "$(dirname "$img")" && pwd)" = "$CARPETA" ] || {
    echo "gemini-critica: todas las capturas tienen que estar en la misma carpeta" >&2; exit 2; }
done

if [ "${DEV_AGENTES_NO_GEMINI:-}" = "1" ]; then echo "SKIP gemini: DEV_AGENTES_NO_GEMINI=1"; exit 3; fi
GEMINI="${GEMINI_BIN:-gemini}"
command -v "$GEMINI" >/dev/null || { echo "SKIP gemini: no está en el PATH"; exit 3; }
# Una ruta relativa deja de servir al entrar en la carpeta de las capturas.
case "$GEMINI" in /*) ;; */*) GEMINI="$(cd "$(dirname "$GEMINI")" && pwd)/$(basename "$GEMINI")" ;; esac
command -v node >/dev/null || { echo "SKIP gemini: falta node para leer la respuesta"; exit 3; }

# Página de una captura: inicio-375-pantalla.png → inicio; otro nombre → sin .png.
pagina() {
  local b; b="$(basename "$1")"
  local p; p="$(printf '%s' "$b" | sed -E 's/-[0-9]+(-pantalla|-corte-[0-9]+)?\.png$//')"
  [ "$p" = "$b" ] && p="${b%.*}"
  printf '%s' "$p"
}
PAGINAS=()
for img in "${IMAGENES[@]}"; do
  p="$(pagina "$img")" ya=0
  for q in "${PAGINAS[@]+"${PAGINAS[@]}"}"; do [ "$q" = "$p" ] && ya=1; done
  [ "$ya" = 1 ] || PAGINAS+=("$p")
done

prompt() { # $1 = página, $2 = referencias @archivo
  cat <<EOF
Eres un revisor de diseño de interfaces y de usabilidad. Revisa las capturas de UNA página web, «$1», en distintos anchos (el número del archivo es el ancho en px).
Contexto: ${CONTEXTO:-sin contexto}.
Cómo leer los archivos:
- <página>-<ancho>-pantalla.png es sólo la primera pantalla (lo que se ve al entrar, del alto de la ventana) de una página que puede seguir más abajo. Que algo no se vea ahí no significa que falte: no lo reportes como ausente.
- <página>-<ancho>-corte-N.png son tramos sucesivos de 1500 px de la página completa, de arriba abajo.
- <página>-<ancho>.png es la página completa, quizá reducida.
Lo que NO debes juzgar:
- El contraste de color y el tamaño de las áreas táctiles ya los midieron axe y un script sobre el HTML. No los juzgues desde la imagen: las capturas pueden estar reducidas y darías falsos positivos.
- No sabes qué es interactivo más allá de lo que diga el contexto. No des por hecho que un chip, etiqueta o tarjeta es (o debería ser) un botón; si importa, plantéalo como duda.
- Los datos que ves son ficticios: no los comentes.
Da una crítica independiente y concreta, en español. Empieza directamente con el primer encabezado, sin saludo, preámbulo ni despedida, y usa exactamente estos cinco encabezados:
### 1. Lo más grave
(máximo 5 puntos, cada uno con la captura y la zona donde se ve)
### 2. Heurísticas de Nielsen
(sólo las que se incumplen, con el número de la heurística)
### 3. Accesibilidad visual
(tamaño de texto, foco visible, orden de lectura; no contraste ni áreas táctiles)
### 4. Responsive
(qué se rompe o se desperdicia en cada ancho)
### 5. Jerarquía visual y textos
(si la acción principal se distingue, si los botones dicen qué hacen)
Si una sección no tiene hallazgos, escribe «Sin hallazgos.». No propongas un rediseño completo: sólo hallazgos con su arreglo puntual.
Imágenes:$2
EOF
}

# Saca de la salida JSON del CLI la respuesta y el modelo principal (el de más
# tokens). Escribe la respuesta en $2 y el modelo en $3.
leer_json() {
  node - "$1" "$2" "$3" <<'JS'
const fs = require('fs');
const [entrada, resp, modelo] = process.argv.slice(2);
const txt = fs.readFileSync(entrada, 'utf8');
const ini = txt.indexOf('{');
if (ini < 0) process.exit(1);
let j;
try { j = JSON.parse(txt.slice(ini)); } catch { process.exit(1); }
if (j.error || typeof j.response !== 'string' || !j.response.trim()) process.exit(1);
const modelos = Object.entries(j.stats?.models ?? {});
modelos.sort((a, b) => (b[1].tokens?.total ?? 0) - (a[1].tokens?.total ?? 0));
fs.writeFileSync(resp, j.response);
fs.writeFileSync(modelo, modelos[0]?.[0] ?? 'modelo desconocido');
JS
}

# Formato estable: sin preámbulo antes de «1.», los cinco encabezados como ###,
# los demás como ####, una línea en blanco antes y después de cada encabezado,
# sin espacios al final ni líneas en blanco repetidas.
normalizar() {
  tr -d '\r' | awk '
    BEGIN { empezo = 0; blanco = 0 }
    !empezo && /^(#+[ \t]*)?(\*\*)?1[.)][ \t]/ { empezo = 1 }
    !empezo { previo[++np] = $0; next }
    {
      sub(/[ \t]+$/, "")
      if ($0 ~ /^\*\*[1-5][.)][^*]+\*\*:?$/) { gsub(/\*\*/, ""); sub(/:$/, ""); $0 = "### " $0 }
      else if ($0 ~ /^#+[ \t]*(\*\*)?[1-5][.)][ \t]/) { sub(/^#+[ \t]*/, ""); gsub(/\*\*/, ""); $0 = "### " $0 }
      else if ($0 ~ /^#+[ \t]/) { sub(/^#+/, "####") }
      titulo = ($0 ~ /^#+ /)
      if ($0 == "") { if (blanco || n == 0) next; blanco = 1; linea[++n] = $0; next }
      if ((titulo || trasTitulo) && n > 0 && !blanco) linea[++n] = ""
      blanco = 0; trasTitulo = titulo
      linea[++n] = $0
    }
    END {
      if (!empezo) for (i = 1; i <= np; i++) { sub(/[ \t]+$/, "", previo[i]); linea[++n] = previo[i] }
      while (n > 0 && linea[n] == "") n--
      for (i = 1; i <= n; i++) print linea[i]
    }'
}

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
VERSION="$("$GEMINI" --version 2>/dev/null | tr -d '\r' | tail -1)"
MODELOS="" OKS=0 MOTIVO=""
: > "$TMP/secciones.md"
for p in "${PAGINAS[@]}"; do
  REFS="" LISTA=""
  for img in "${IMAGENES[@]}"; do
    [ "$(pagina "$img")" = "$p" ] || continue
    REFS="$REFS @$(basename "$img")"; LISTA="$LISTA${LISTA:+, }$(basename "$img")"
  done
  LOG="$TMP/log" ERR="$TMP/err"
  {
    printf '\n## %s\n\nCapturas: %s\n\n' "$p" "$LISTA"
    if (cd "$CARPETA" && "$GEMINI" --skip-trust --approval-mode plan -o json ${GEMINI_MODELO:+-m "$GEMINI_MODELO"} \
          -p "$(prompt "$p" "$REFS")") >"$LOG" 2>"$ERR" \
       && leer_json "$LOG" "$TMP/resp" "$TMP/modelo"; then
      normalizar < "$TMP/resp"
      m="$(cat "$TMP/modelo")"
      case " $MODELOS " in *" $m "*) ;; *) MODELOS="$MODELOS${MODELOS:+ }$m" ;; esac
      OKS=$((OKS + 1))
      echo "OK gemini: $p" >&2
    else
      M="$(cat "$LOG" "$ERR" | grep -iE 'error|not supported|auth|quota|denied|402|billing|payment' | head -1 \
           | sed -E 's/.*"message": *"([^"]*)".*/\1/' | cut -c1-200)"
      MOTIVO="${MOTIVO:-${M:-sin salida}}"
      echo "SKIP gemini: falló la llamada para $p (${M:-sin salida})"
      echo "SKIP gemini: $p (${M:-sin salida})" >&2
    fi
  } >> "$TMP/secciones.md"
done

if [ "$OKS" = 0 ]; then
  echo "SKIP gemini: falló la llamada (${MOTIVO}). Revisa la credencial: GEMINI_API_KEY de un proyecto con facturación y security.auth.selectedType gemini-api-key, o Vertex AI (docs/16 §6)"
  exit 3
fi
MODELOS="${MODELOS// /, }"
{
  printf 'Gemini: %s · Gemini CLI %s · %s · %s de %s páginas\n' \
    "$MODELOS" "${VERSION:-desconocida}" "$(date +%Y-%m-%d)" "$OKS" "${#PAGINAS[@]}"
  cat "$TMP/secciones.md"
} > "$SALIDA"
echo "OK gemini: crítica de $OKS de ${#PAGINAS[@]} páginas en $SALIDA"
exit 0
