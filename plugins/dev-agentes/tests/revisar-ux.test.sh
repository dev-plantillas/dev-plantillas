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

# Servidor caído: el resumen no inventa capturas ni violaciones.
salida="$(bash "$SKILL/capturas.sh" --salida "$SALIDA/caido" http://127.0.0.1:59999/ http://127.0.0.1:59999/otra 2>&1)"; codigo=$?
check "servidor caído: exit 1"                    '[ "$codigo" = 1 ]'
check "servidor caído: 0 de 6 capturas · 6 sin cargar" "grep -q 'RESULT FAIL 0 de 6 capturas · 6 sin cargar (2 URLs) · 0 violaciones' <<<\"\$salida\""
check "servidor caído: sugiere revisar el servidor" "grep -q '¿está arriba el servidor?' <<<\"\$salida\""
check "con capturas: no cuenta URLs sin cargar"   "grep -q 'RESULT FAIL 3 de 3 capturas · [1-9][0-9]* violaciones' '$SALIDA/log.txt'"

# Gemini con un binario falso (tests/fake-gemini): agrupa por página, prompt y salida.
FG="$AQUI/fake-gemini/gemini"
G="$SALIDA/g"; mkdir -p "$G"
for f in inicio-375-pantalla inicio-1440-pantalla inicio-375-corte-1 blog_post-375-pantalla; do echo x > "$G/$f.png"; done
export FAKE_GEMINI_LOG="$SALIDA/gemini.log"
salida="$(GEMINI_BIN="$FG" bash "$SKILL/gemini-critica.sh" --contexto "QA; los chips no son interactivos" --salida "$G/gemini.md" "$G"/*.png 2>/dev/null)"; codigo=$?
GM="$G/gemini.md"; GL="$FAKE_GEMINI_LOG"
check "gemini: OK, exit 0"                        '[ "$codigo" = 0 ] && [[ "$salida" == "OK gemini: crítica de 2 de 2 páginas"* ]]'
check "gemini: una llamada por página"            "[ \"\$(grep -c '^=== llamada' '$GL')\" = 2 ]"
check "gemini: no mezcla páginas en una llamada"  "grep '^Imágenes:' '$GL' | grep -q '^Imágenes: @blog_post-375-pantalla.png\$' && grep '^Imágenes:' '$GL' | grep 'inicio-375-corte-1' | grep -vq blog_post"
check "gemini: prompt dice que axe midió contraste y áreas táctiles" "grep -q 'contraste de color y el tamaño de las áreas táctiles ya los midieron axe' '$GL'"
check "gemini: prompt avisa que -pantalla es sólo la primera pantalla" "grep -q 'pantalla.png es sólo la primera pantalla' '$GL' && grep -q 'no lo reportes como ausente' '$GL'"
check "gemini: prompt explica los cortes"         "grep -q 'corte-N.png son tramos sucesivos' '$GL'"
check "gemini: prompt no supone qué es interactivo" "grep -q 'No sabes qué es interactivo' '$GL' && grep -q 'los chips no son interactivos' '$GL'"
check "gemini: 1.ª línea con modelo y versión del CLI" "head -1 '$GM' | grep -q '^Gemini: gemini-pro-falso · Gemini CLI 0.99.0 · [0-9-]* · 2 de 2 páginas\$'"
check "gemini: una sección por página"            "grep -q '^## inicio\$' '$GM' && grep -q '^## blog_post\$' '$GM'"
check "gemini: sin preámbulo"                     "! grep -q 'Aquí tienes' '$GM'"
check "gemini: sin avisos del CLI"                "! grep -q 'Ripgrep' '$GM'"
check "gemini: los 5 encabezados como ###"        "[ \"\$(grep -cE '^### [1-5]\\. ' '$GM')\" = 10 ] && ! grep -qE '^(#|##) [0-9]|^\\*\\*[0-9]' '$GM'"
check "gemini: otros encabezados como ####"       "grep -q '^#### Detalle\$' '$GM'"
check "gemini: sin espacios al final ni blancos dobles" "! grep -q ' \$' '$GM' && ! awk 'p==\"\" && \$0==\"\" && NR>1 {f=1} {p=\$0} END {exit !f}' '$GM'"
salida="$(FAKE_GEMINI_MODO=falla-«blog_post» GEMINI_BIN="$FG" bash "$SKILL/gemini-critica.sh" --salida "$G/g2.md" "$G"/*.png 2>/dev/null)"; codigo=$?
check "gemini: falla una página → exit 0 y su sección dice SKIP" '[ "$codigo" = 0 ] && sed -n "/^## blog_post/,\$p" "$G/g2.md" | grep -q "^SKIP gemini: falló la llamada para blog_post (\[API Error: 402"'
check "gemini: cabecera cuenta 1 de 2 páginas"    "head -1 '$G/g2.md' | grep -q '1 de 2 páginas'"
rm -f "$G/g3.md"
salida="$(FAKE_GEMINI_MODO=falla GEMINI_BIN="$FG" bash "$SKILL/gemini-critica.sh" --salida "$G/g3.md" "$G"/*.png 2>/dev/null)"; codigo=$?
check "gemini: fallan todas → SKIP, exit 3, sin .md" '[ "$codigo" = 3 ] && [[ "$salida" == *"SKIP gemini: falló la llamada (["*"402"* ]] && [ ! -e "$G/g3.md" ]'
check "gemini: el SKIP apunta a gemini-api-key"   '[[ "$salida" == *"gemini-api-key"* ]]'

# Tablero de comparación (docs/18): nuestras capturas al lado de las referencias.
REF="$AQUI/ux/referencia.html"
command -v cygpath >/dev/null && REF="$(cygpath -m "$REF")"
REF="file://$([ "${REF:0:1}" = / ] || echo /)$REF"
T="$SALIDA/tablero"; mkdir -p "$T"
sed "s#@@REF@@#$REF#g" "$AQUI/ux/diseno-prueba.md" > "$T/diseno.md"
salida="$(bash "$SKILL/tablero.sh" --salida "$T/out" --nuestras "$SALIDA" --diseno "$T/diseno.md" 2>&1)"; codigo=$?
check "tablero: exit 0 con todo"                   '[ "$codigo" = 0 ] && grep -q "RESULT OK 1 páginas nuestras · 2 de 2 referencias" <<<"$salida"'
check "tablero: avisa menos de 3 referencias"      'grep -q "menos de 3 referencias" <<<"$salida"'
check "tablero: pide calificar"                    'grep -q "sin calificar" <<<"$salida"'
check "tablero: no cuenta la comentada ni la repetida" '! grep -q "no-debe-contarse" "$T/out/tablero.html" && [ "$(ls "$T/out/referencias" | wc -l)" = 4 ]'
check "tablero: referencias a 375 y 1440"          '[ -s "$T/out/referencias/referencia-a-375.png" ] && [ -s "$T/out/referencias/referencia-b-1440.png" ]'
check "tablero: copia nuestras capturas"           '[ -s "$T/out/nuestras/pagina-prueba-375-pantalla.png" ] && [ -s "$T/out/nuestras/pagina-prueba-1440-pantalla.png" ]'
check "tablero: html con nivel visual y aviso"     'grep -q "<strong>calido</strong>" "$T/out/tablero.html" && grep -q "no se publican" "$T/out/tablero.html"'
check "tablero: una imagen por ancho"              '[ -s "$T/out/tablero-375.png" ] && [ -s "$T/out/tablero-1440.png" ] && ! ls "$T/out"/.tablero-* >/dev/null 2>&1'
check "tablero.md: sin imágenes, con enlaces"      '! grep -q "!\[" "$T/out/tablero.md" && grep -q "\[Referencia A\](file://" "$T/out/tablero.md"'
cat > "$T/calif.json" <<JSON
{ "nuestra": {"impacto": 2, "jerarquia": 3, "marca": 2, "legibilidad": 4},
  "referencias": {"$REF": {"impacto": 5, "jerarquia": 4, "marca": 5, "legibilidad": 4},
                  "$REF?b": {"impacto": 4, "jerarquia": 4, "marca": 4, "legibilidad": 5}},
  "notas": ["Demasiado plano: sin foto en la primera pantalla"] }
JSON
salida="$(bash "$SKILL/tablero.sh" --salida "$T/out" --nuestras "$SALIDA" --diseno "$T/diseno.md" --calificaciones "$T/calif.json" 2>&1)"; codigo=$?
TM="$T/out/tablero.md"
check "tablero: con calificaciones, exit 0"        '[ "$codigo" = 0 ] && ! grep -q "sin calificar" <<<"$salida"'
check "tablero.md: brecha de impacto marcada"      'grep -q "^| Impacto visual | 2 | 5 | 4 | 4,5 | ⚠️ |$" "$TM"'
check "tablero.md: sin brecha en legibilidad"      'grep -q "^| Legibilidad | 4 | 4 | 5 | 4,5 |  |$" "$TM"'
check "tablero.md: notas"                          'grep -q "^- Demasiado plano" "$TM"'
echo '{"nuestra": {"impacto": 7}}' > "$T/mal.json"
bash "$SKILL/tablero.sh" --salida "$T/out" --nuestras "$SALIDA" --diseno "$T/diseno.md" --calificaciones "$T/mal.json" >/dev/null 2>&1; codigo=$?
check "tablero: nota fuera de 1 a 5 → exit 2"     '[ "$codigo" = 2 ]'
printf -- '---\nnivel_visual: null\n---\n## Referencias\n' > "$T/sin.md"
salida="$(bash "$SKILL/tablero.sh" --salida "$T/out2" --nuestras "$SALIDA" --diseno "$T/sin.md" 2>&1)"; codigo=$?
check "tablero: sin referencias → exit 2 y docs/18" '[ "$codigo" = 2 ] && grep -q "docs/18" <<<"$salida"'
salida="$(bash "$SKILL/tablero.sh" --salida "$T/out3" --nuestras "$SALIDA" --ref "Caída|http://127.0.0.1:59999/" 2>&1)"; codigo=$?
check "tablero: referencia caída → exit 1, dice cuál" '[ "$codigo" = 1 ] && grep -q "RESULT INCOMPLETO" <<<"$salida" && grep -q "no cargó Caída" <<<"$salida"'

# Lo que el piloto pidió documentar (skill §5 y docs/16 §6).
SK="$AQUI/../skills/revisar-ux/SKILL.md"; D16="$AQUI/../../../docs/16-diseno-y-ux.md"
check "skill: contraste de Gemini sin axe se descarta" "grep -q 'violación de axe ni aviso en .resumen.md. \\*\\*se descarta' '$SK'"
check "skill: --contexto dice qué es interactivo"  "grep -q 'qué es interactivo y qué no' '$SK'"
check "skill: una llamada por página"              "grep -q 'una llamada por página' '$SK'"
check "docs/16: selectedType gemini-api-key"       "grep -q 'oauth-personal' '$D16' && grep -q '\"selectedType\": \"gemini-api-key\"' '$D16'"
check "docs/16: 402 sin saldo"                     "grep -q '402' '$D16'"
check "docs/16: herdr server stop"                 "grep -q 'herdr server stop' '$D16'"
# Catálogo de patrones (docs/18): /ux exige nivel y referencias; el tablero no publica capturas de terceros.
SU="$AQUI/../skills/ux/SKILL.md"; D18="$AQUI/../../../docs/18-patrones-de-diseno.md"
check "skill ux: para sin nivel visual ni 3 referencias" "grep -q 'Si falta el nivel o hay menos de 3 referencias: \*\*para y avisa' '$SU'"
# Piezas que no son pantallas y borradores (#69).
for s in "$SU" "$SK"; do
  d="$(grep -m1 '^description:' "$s")"; d="${d#description: }"; n="$(basename "$(dirname "$s")")"
  check "skill $n: la descripción cubre secciones, campañas, redes y volantes" 'grep -q "sección" <<<"$d" && grep -q "campaña" <<<"$d" && grep -q "post" <<<"$d" && grep -q "historia" <<<"$d" && grep -q "volante" <<<"$d"'
  check "skill $n: descripción de 1024 caracteres o menos" '[ "$(printf %s "$d" | node -e "let s=\"\";process.stdin.on(\"data\",c=>s+=c).on(\"end\",()=>console.log([...s].length))")" -le 1024 ]'
done
check "skill ux: explorar sin diseño aprobado → borrador" "grep -q '^## 1d. Borrador' '$SU' && grep -q 'Un borrador no se programa, no se publica y no lo apruebas tú' '$SU'"
check "base común: CLAUDE.md nombra las skills por fase" 'for k in factibilidad ux frontend-design verificar revisar-ux nueva-sesion esperando; do grep -q "$k" "$AQUI/../../../templates/_base/CLAUDE.md" || { false; break; }; done'
check "skill revisar-ux: tablero con calificaciones" "grep -q 'tablero.sh' '$SK' && grep -q -- '--calificaciones' '$SK'"
check "skill revisar-ux: capturas de terceros internas" "grep -q 'no se mandan a Gemini' '$SK'"
check "docs/18: existe y define los tres niveles"  "[ -f '$D18' ] && grep -q 'sobrio' '$D18' && grep -q 'calido' '$D18' && grep -q 'expresivo' '$D18'"
check "docs/patrones: una ficha por patrón (10)"   "[ \"\$(ls '$AQUI/../../../docs/patrones/'*.md | grep -vc README)\" = 10 ]"
check "docs/patrones/redes: seis fichas de redes"  "[ \"\$(ls '$AQUI/../../../docs/patrones/redes/'*.md | grep -vc README)\" = 6 ]"
check "docs/patrones/redes: zona segura 14/35/6 y regla de IA" "grep -q '14 % arriba, 35 % abajo y 6 % a cada lado' '$AQUI/../../../docs/patrones/redes/README.md' && grep -q 'docs/16. §10' '$AQUI/../../../docs/patrones/redes/README.md'"
check "skill ux: frontend-design sólo en cálido o expresivo" "grep -q 'Si .nivel_visual. es .calido. o .expresivo.' '$SU' && grep -q 'plugin install frontend-design@claude-plugins-official' '$SU'"
check "docs/18: rutina revisa Meta Ad Library y TikTok Creative Center" "grep -q 'Biblioteca de anuncios de Meta' '$D18' && grep -q 'TikTok Creative Center' '$D18'"

[ "$fallos" = 0 ] || { echo "--- log de capturas"; cat "$SALIDA/log.txt"; }
echo "$fallos fallos"
exit $((fallos > 0))
