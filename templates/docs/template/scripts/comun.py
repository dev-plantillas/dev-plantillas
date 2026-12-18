"""Utilidades compartidas por nuevo.py, validar.py, generar.py y el hook de MkDocs.

Sólo stdlib + PyYAML. Las rutas se devuelven relativas a la raíz del repo y con
barras `/`, para que los mensajes y los archivos generados sean iguales en
Windows y en Linux.
"""

from __future__ import annotations

import datetime as _dt
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
CONTENIDO = RAIZ / "contenido"
ESQUEMAS = RAIZ / "esquemas"
PLANTILLAS = RAIZ / "_plantillas"
GENERADO = CONTENIDO / "_generado"

# kebab-case: el nombre de los repos, carpetas y archivos.
RE_KEBAB = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
RE_CARPETA_ISSUE = re.compile(r"^(\d{3,})-([a-z0-9]+(?:-[a-z0-9]+)*)$")
RE_ARCHIVO_ADR = re.compile(r"^(\d{4,})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
RE_ARCHIVO_POSTMORTEM = re.compile(r"^(\d{4}-\d{2}-\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
RE_ARCHIVO_RELEASE = re.compile(r"^v(\d+\.\d+\.\d+)\.md$")
RE_VERSION_DISENO = re.compile(r"^v([1-9][0-9]*)$")

# Orden de presentación (y de validación) de cada lista de valores.
ESTADOS_ISSUE = ["abierto", "en-curso", "bloqueado", "resuelto", "descartado"]
ESTADOS_ABIERTOS = ["abierto", "en-curso", "bloqueado"]
PRIORIDADES = ["alta", "media", "baja"]
ESTADOS_DISENO = ["borrador", "en-revision", "aprobado", "descartado"]


@dataclass
class Documento:
    """Un archivo Markdown de contenido/ con su frontmatter ya parseado."""

    tipo: str  # issue | plan | diseno | adr | servicio | runbook | postmortem | release
    ruta: Path  # absoluta
    meta: dict = field(default_factory=dict)
    cuerpo: str = ""
    error: str | None = None  # error al leer el frontmatter

    @property
    def rel(self) -> str:
        """Ruta relativa a la raíz del repo, con `/` (para mensajes)."""
        return self.ruta.relative_to(RAIZ).as_posix()

    @property
    def rel_contenido(self) -> str:
        """Ruta relativa a contenido/ (para enlaces del sitio)."""
        return self.ruta.relative_to(CONTENIDO).as_posix()


def _fechas_a_texto(valor):
    """YAML convierte 2026-10-09 en date; el esquema trabaja con texto."""
    if isinstance(valor, (_dt.date, _dt.datetime)):
        return valor.isoformat()[:10]
    if isinstance(valor, dict):
        return {k: _fechas_a_texto(v) for k, v in valor.items()}
    if isinstance(valor, list):
        return [_fechas_a_texto(v) for v in valor]
    return valor


def separar_frontmatter(texto: str) -> tuple[str | None, str]:
    """Devuelve (yaml del frontmatter o None, cuerpo)."""
    texto = texto.lstrip("﻿")
    if not texto.startswith("---"):
        return None, texto
    lineas = texto.splitlines(keepends=True)
    if lineas[0].strip() != "---":
        return None, texto
    for i in range(1, len(lineas)):
        if lineas[i].strip() == "---":
            return "".join(lineas[1:i]), "".join(lineas[i + 1 :])
    return None, texto


def leer_documento(tipo: str, ruta: Path) -> Documento:
    doc = Documento(tipo=tipo, ruta=ruta)
    try:
        texto = ruta.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        doc.error = "el archivo no está en UTF-8"
        return doc
    crudo, doc.cuerpo = separar_frontmatter(texto)
    if crudo is None:
        doc.error = "falta el frontmatter (bloque --- ... --- al principio)"
        return doc
    try:
        meta = yaml.safe_load(crudo)
    except yaml.YAMLError as e:
        marca = getattr(e, "problem_mark", None)
        linea = f" (línea {marca.line + 2})" if marca else ""
        doc.error = f"YAML inválido{linea}: {getattr(e, 'problem', e)}"
        return doc
    if not isinstance(meta, dict):
        doc.error = "el frontmatter tiene que ser un mapa clave: valor"
        return doc
    doc.meta = _fechas_a_texto(meta)
    return doc


def _md(carpeta: Path) -> list[Path]:
    """Los .md de una carpeta (sin index.md), en orden estable."""
    if not carpeta.is_dir():
        return []
    return sorted(
        (p for p in carpeta.glob("*.md") if p.name != "index.md"),
        key=lambda p: p.name,
    )


def carpetas_issue() -> list[Path]:
    base = CONTENIDO / "issues"
    if not base.is_dir():
        return []
    return sorted((p for p in base.iterdir() if p.is_dir()), key=lambda p: p.name)


def carpetas_diseno() -> list[Path]:
    base = CONTENIDO / "disenos"
    if not base.is_dir():
        return []
    return sorted((p for p in base.iterdir() if p.is_dir()), key=lambda p: p.name)


def versiones_diseno(carpeta: Path) -> list[str]:
    """Las carpetas v1, v2, ... de un diseño, en orden numérico."""
    nombres = [p.name for p in carpeta.iterdir() if p.is_dir() and RE_VERSION_DISENO.match(p.name)]
    return sorted(nombres, key=lambda n: int(n[1:]))


RE_COMENTARIO_HTML = re.compile(r"<!--.*?-->", re.S)
RE_REFERENCIA = re.compile(r"^\s*[-*] \[[^\]]+\]\((https?://[^)\s]+)\)", re.M)


def referencias_diseno(cuerpo: str) -> list[str]:
    """URLs de la sección «## Referencias» de un diseno.md (docs/18 de
    dev-plantillas): una por línea, `- [Nombre](https://...) — patrón — qué se
    toma`. No cuenta lo que está dentro de comentarios HTML (el ejemplo de la
    plantilla)."""
    texto = RE_COMENTARIO_HTML.sub("", cuerpo)
    m = re.search(r"^## Referencias[ \t]*\n(.*?)(?=^## |\Z)", texto, re.M | re.S)
    return RE_REFERENCIA.findall(m.group(1)) if m else []


def archivos_version(carpeta: Path) -> list[Path]:
    """Archivos de una versión (sin ocultos como .gitkeep), en orden estable."""
    if not carpeta.is_dir():
        return []
    return sorted(
        (p for p in carpeta.rglob("*") if p.is_file() and not p.name.startswith(".")),
        key=lambda p: p.relative_to(carpeta).as_posix(),
    )


def cargar_documentos() -> list[Documento]:
    """Todos los documentos con frontmatter de contenido/, en orden estable."""
    docs: list[Documento] = []
    for carpeta in carpetas_issue():
        for nombre, tipo in (("issue.md", "issue"), ("plan.md", "plan")):
            if (carpeta / nombre).is_file():
                docs.append(leer_documento(tipo, carpeta / nombre))
    for carpeta in carpetas_diseno():
        if (carpeta / "diseno.md").is_file():
            docs.append(leer_documento("diseno", carpeta / "diseno.md"))
    for tipo, sub in (
        ("adr", "adr"),
        ("servicio", "servicios"),
        ("runbook", "runbooks"),
        ("postmortem", "postmortems"),
        ("release", "releases"),
    ):
        docs.extend(leer_documento(tipo, p) for p in _md(CONTENIDO / sub))
    return docs


def por_tipo(docs: list[Documento], tipo: str) -> list[Documento]:
    return [d for d in docs if d.tipo == tipo and d.error is None]


def numero_carpeta(carpeta: Path) -> int | None:
    m = re.match(r"^(\d+)-", carpeta.name)
    return int(m.group(1)) if m else None


def version_tupla(v: str) -> tuple:
    """'v1.10.0' -> (1, 10, 0) para ordenar versiones."""
    partes = re.findall(r"\d+", str(v or ""))[:3]
    return tuple(int(p) for p in partes) + (0,) * (3 - len(partes))


def titulo_markdown(ruta: Path) -> str:
    """`titulo` del frontmatter, o el primer `# H1`, o el nombre del archivo."""
    crudo, cuerpo = separar_frontmatter(ruta.read_text(encoding="utf-8"))
    if crudo:
        try:
            meta = yaml.safe_load(crudo) or {}
            if isinstance(meta, dict) and meta.get("titulo"):
                return str(meta["titulo"])
        except yaml.YAMLError:
            pass
    for linea in cuerpo.splitlines():
        if linea.startswith("# "):
            return linea[2:].strip()
    return ruta.stem


def configurar_salida() -> None:
    """UTF-8 en stdout/stderr también en consolas de Windows y en pipes."""
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


# ------------------------------------------------- documentos del cliente
#
# contenido/cliente/ (pregunta `cliente` de la plantilla; docs/17 de
# dev-plantillas) no lleva frontmatter: lo escribe o lo revisa el cliente. Lo
# que se valida y se cruza (RF, pruebas T, bloqueadores B, factibilidad) sigue
# un formato fijo y simple:
#   requerimientos.md  `## RF01. Título` + `- **Responsable:** …` + `- **Bloqueadores:** B01, B02 | ninguno`
#   aceptacion.md      filas de tabla `| T01 | RF01, RF03 | qué | estado | ejecutó | fecha | evidencia |`
#   lanzamiento.md     filas de tabla `| B01 | qué falta | responsable | antes de | estado | resuelto por | fecha |`
#   factibilidad.md    filas de tabla `| función | RF | veredicto | condición | resuelve | versión mínima | prueba bloqueada | prototipo |`

CLIENTE = CONTENIDO / "cliente"
RE_ID_RF = re.compile(r"^RF\d{2,3}$")
RE_ID_T = re.compile(r"^T\d{2,3}$")
RE_ID_B = re.compile(r"^B\d{2,3}$")
RE_TITULO_RF = re.compile(r"^##\s+(RF\d{2,3})\b[.:)]?\s*(.*?)\s*$", re.MULTILINE)
RE_CAMPO_RF = re.compile(r"^\s*[-*]?\s*\*\*(Responsable|Bloqueadores):?\*\*:?\s*(.*?)\s*$", re.MULTILINE | re.IGNORECASE)
RE_COMENTARIO = re.compile(r"<!--.*?-->", re.DOTALL)
RE_BLOQUE_CODIGO = re.compile(r"^(```|~~~).*?^\1[ \t]*$", re.DOTALL | re.MULTILINE)
RE_IDS = re.compile(r"\b(?:RF|T|B)\d{2,3}\b")

ESTADOS_PRUEBA = ["pendiente", "aprobada", "falla", "excepcion", "no-aplica"]
PRUEBA_CERRADA = {"aprobada", "excepcion", "no-aplica"}  # cuentan para la puerta de aceptación
ESTADOS_BLOQUEADOR = ["pendiente", "resuelto"]
VEREDICTOS = ["viable", "con-condicion", "no-viable"]
TIPOS_CONDICION = ["legal", "regla-de-negocio", "costo-o-tercero", "tecnica"]
# Texto de relleno que cuenta como «sin completar» en un campo del cliente.
RE_SIN_DATO = re.compile(r"^(|-|—|\?|<.*>|\[.*\]|por definir|pendiente|tbd|todo)$", re.IGNORECASE)


@dataclass
class Fila:
    """Una fila de tabla de un documento del cliente."""

    archivo: str  # relativo a la raíz, con /
    linea: int
    celdas: list[str]

    def celda(self, i: int) -> str:
        return self.celdas[i] if i < len(self.celdas) else ""


@dataclass
class Requerimiento:
    id: str
    titulo: str
    archivo: str
    linea: int
    responsable: str = ""
    bloqueadores_texto: str = ""

    @property
    def bloqueadores(self) -> list[str]:
        return ids_de(self.bloqueadores_texto, RE_ID_B)


def sin_dato(texto: str) -> bool:
    return bool(RE_SIN_DATO.match(texto.strip()))


def ids_de(texto: str, patron: re.Pattern) -> list[str]:
    """`RF01, RF03` -> ['RF01', 'RF03'] (en orden, sin repetir), sólo los de `patron`."""
    vistos: list[str] = []
    for t in RE_IDS.findall(texto or ""):
        if patron.match(t) and t not in vistos:
            vistos.append(t)
    return vistos


def _texto_cliente(nombre: str) -> tuple[str, str] | None:
    ruta = CLIENTE / nombre
    if not ruta.is_file():
        return None
    texto = ruta.read_text(encoding="utf-8")
    # Los comentarios HTML son instrucciones de la plantilla: no cuentan, pero
    # se conservan los saltos de línea para que los números de línea sigan bien.
    texto = RE_COMENTARIO.sub(lambda m: "\n" * m.group(0).count("\n"), texto)
    # Los bloques de código son ejemplos de formato: tampoco cuentan.
    texto = RE_BLOQUE_CODIGO.sub(lambda m: "\n" * m.group(0).count("\n"), texto)
    return ruta.relative_to(RAIZ).as_posix(), texto


def _celdas(linea: str) -> list[str]:
    """`| a | b \\| c |` -> ['a', 'b | c']."""
    cuerpo = linea.strip()
    cuerpo = cuerpo[1:] if cuerpo.startswith("|") else cuerpo
    cuerpo = cuerpo[:-1] if cuerpo.endswith("|") and not cuerpo.endswith("\\|") else cuerpo
    partes = re.split(r"(?<!\\)\|", cuerpo)
    return [p.strip().replace("\\|", "|") for p in partes]


def filas_cliente(nombre: str, patron_id: re.Pattern | None) -> list[Fila]:
    """Filas de tabla de contenido/cliente/<nombre> cuya primera celda cumple
    `patron_id` (o, sin patrón, todas las que no son encabezado ni separador)."""
    leido = _texto_cliente(nombre)
    if leido is None:
        return []
    archivo, texto = leido
    filas = []
    for n, linea in enumerate(texto.splitlines(), start=1):
        if not linea.lstrip().startswith("|"):
            continue
        celdas = _celdas(linea)
        if not celdas or re.fullmatch(r"[\s:|-]*", linea.strip().replace("|", "")):
            continue
        primera = celdas[0].strip("*` ")
        if patron_id is not None and not patron_id.match(primera):
            continue
        celdas[0] = primera
        filas.append(Fila(archivo, n, celdas))
    return filas


def requerimientos() -> list[Requerimiento]:
    leido = _texto_cliente("requerimientos.md")
    if leido is None:
        return []
    archivo, texto = leido
    titulos = list(RE_TITULO_RF.finditer(texto))
    lista = []
    for i, m in enumerate(titulos):
        fin = titulos[i + 1].start() if i + 1 < len(titulos) else len(texto)
        siguiente = re.search(r"^#{1,2}\s", texto[m.end() : fin], re.MULTILINE)
        seccion = texto[m.end() : m.end() + siguiente.start()] if siguiente else texto[m.end() : fin]
        rf = Requerimiento(m.group(1), m.group(2), archivo, texto.count("\n", 0, m.start()) + 1)
        for campo in RE_CAMPO_RF.finditer(seccion):
            if campo.group(1).lower() == "responsable":
                rf.responsable = campo.group(2)
            else:
                rf.bloqueadores_texto = campo.group(2)
        lista.append(rf)
    return lista


def hay_cliente() -> bool:
    return CLIENTE.is_dir()
