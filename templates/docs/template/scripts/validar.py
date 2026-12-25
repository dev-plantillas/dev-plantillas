#!/usr/bin/env python3
"""Valida el frontmatter de todos los documentos de contenido/.

    python scripts/validar.py

Comprueba:
  - el frontmatter de cada tipo contra su esquema (esquemas/<tipo>.schema.json);
  - nombres de carpeta/archivo coherentes con el frontmatter (id, repo, fecha, versión);
  - ids de issues y ADRs sin duplicar;
  - que todo repo mencionado (area, repos, servicios, depende_de, ...) tenga
    ficha en contenido/servicios/, y que los issues/ADRs referenciados existan;
  - que un issue `resuelto` tenga la sección «Verificación» completa;
  - que no haya enlaces simbólicos en contenido/ (MkDocs publicaría su destino);
  - que no cambie nada de la versión aprobada de un diseño que ya estaba aprobado
    en la rama base (DISENOS_BASE; si no está, origin/main local);
  - diseños: carpeta kebab con diseno.md, versiones v1, v2, ...; un diseño
    `aprobado` apunta a una versión que existe y tiene archivos; un issue que
    pasa a `en-curso` o `resuelto` sólo puede implementar diseños aprobados;
  - aviso si un diseño en revisión o aprobado no tiene `nivel_visual` o le
    faltan sus 3 referencias (docs/18 de dev-plantillas; /ux no avanza sin ellos);
  - documentos del cliente (contenido/cliente/, docs/17 de dev-plantillas): que
    los `rf` de los issues existan en requerimientos.md, que un issue en-curso o
    resuelto sólo cite RF con responsable y bloqueadores, y el formato de las
    pruebas T (aceptacion.md), los bloqueadores B (lanzamiento.md) y la
    factibilidad;
  - sólo si REGISTRO_E2E apunta al registro de la suite e2e (scripts/escenarios.py):
    que un issue `resuelto` no tenga escenarios CU-<id>-<n> sin test o que no
    estén en verde (✅) en el registro.

Cada problema sale como `archivo: campo: problema`. Exit 1 si hay alguno.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import jsonschema
import yaml
from jsonschema.exceptions import best_match

import escenarios

import comun
from comun import (
    CONTENIDO,
    ESQUEMAS,
    RAIZ,
    RE_ARCHIVO_ADR,
    RE_ARCHIVO_POSTMORTEM,
    RE_ARCHIVO_RELEASE,
    RE_CARPETA_ISSUE,
    RE_KEBAB,
    RE_VERSION_DISENO,
    Documento,
    archivos_version,
    cargar_documentos,
    carpetas_diseno,
    configurar_salida,
    separar_frontmatter,
    carpetas_issue,
    numero_carpeta,
    por_tipo,
    referencias_diseno,
)

TIPOS_JSON = {
    "string": "texto",
    "integer": "número entero",
    "array": "lista",
    "object": "mapa",
    "null": "null",
    "boolean": "true/false",
}


class Reporte:
    def __init__(self) -> None:
        self.errores: set[tuple[str, str, str]] = set()
        self.avisos: set[tuple[str, str, str]] = set()

    def error(self, archivo: str, campo: str, problema: str) -> None:
        self.errores.add((archivo, campo, problema))

    def aviso(self, archivo: str, campo: str, problema: str) -> None:
        self.avisos.add((archivo, campo, problema))


def _campo(error) -> str:
    ruta = [str(p) for p in error.absolute_path]
    if error.validator == "required":
        m = re.match(r"'(.+?)' is a required property", error.message)
        if m:
            ruta.append(m.group(1))
    elif error.validator == "additionalProperties" and isinstance(error.instance, dict):
        extras = sorted(set(error.instance) - set(error.schema.get("properties", {})))
        ruta.append(",".join(map(str, extras)))
    return ".".join(ruta) or "frontmatter"


def _problema(error, meta: dict) -> str:
    v, val = error.validator, error.validator_value
    inst = error.instance
    if v in ("oneOf", "anyOf") and error.context:
        return _problema(best_match(error.context), meta)
    if v == "required":
        msg = "falta (obligatorio)"
    elif v == "additionalProperties":
        permitidos = ", ".join(error.schema.get("properties", {}))
        msg = f"campo desconocido (¿error de tipeo? permitidos: {permitidos})"
    elif v == "enum":
        msg = f"valor {json.dumps(inst, ensure_ascii=False)} no permitido; opciones: {', '.join(map(str, val))}"
    elif v == "const":
        msg = f"tiene que ser {json.dumps(val, ensure_ascii=False)}"
    elif v == "type" and inst is None:
        msg = "vacío (null): falta el valor"
    elif v == "type":
        tipos = val if isinstance(val, list) else [val]
        msg = f"se esperaba {' o '.join(TIPOS_JSON.get(t, t) for t in tipos)}, no {json.dumps(inst, ensure_ascii=False)}"
    elif v == "pattern":
        if "[0-9]{4}-[0-9]{2}" in val:
            formato = "fecha absoluta AAAA-MM-DD"
        elif val.startswith("^[a-z][a-z0-9]*(-"):
            formato = "kebab-case (minúsculas, dígitos y guiones)"
        elif val.startswith("^RF"):
            formato = "RF y 2 o 3 dígitos, ej. RF03"
        else:
            formato = val
        msg = f"{json.dumps(inst, ensure_ascii=False)} no cumple el formato: {formato}"
    elif v == "minItems":
        msg = f"necesita al menos {val} elemento(s)"
    elif v == "minProperties":
        msg = "no puede estar vacío"
    elif v == "minLength":
        msg = "demasiado corto"
    elif v == "uniqueItems":
        msg = "tiene elementos repetidos"
    elif v == "minimum":
        msg = f"tiene que ser mayor o igual a {val}"
    else:
        msg = error.message
    # Reglas que dependen del estado (if/then/else del esquema).
    if {"then", "else"} & set(map(str, error.schema_path)) and "estado" in meta:
        msg += f" (con estado: {meta['estado']})"
    return msg


def validar_esquemas(docs: list[Documento], rep: Reporte) -> None:
    validadores = {}
    for d in docs:
        if d.error:
            rep.error(d.rel, "frontmatter", d.error)
            continue
        if d.tipo not in validadores:
            esquema = json.loads((ESQUEMAS / f"{d.tipo}.schema.json").read_text(encoding="utf-8"))
            validadores[d.tipo] = jsonschema.Draft202012Validator(esquema)
        for e in validadores[d.tipo].iter_errors(d.meta):
            rep.error(d.rel, _campo(e), _problema(e, d.meta))


def validar_nombres(docs: list[Documento], rep: Reporte) -> None:
    base_issues = CONTENIDO / "issues"
    if base_issues.is_dir():
        for p in sorted(base_issues.iterdir()):
            if p.is_file() and p.name != "index.md":
                rel = p.relative_to(RAIZ).as_posix()
                rep.error(rel, "ubicación", "los issues van en una carpeta: issues/<nnn>-<slug>/issue.md")
    for carpeta in carpetas_issue():
        rel = carpeta.relative_to(RAIZ).as_posix()
        if not RE_CARPETA_ISSUE.match(carpeta.name):
            rep.error(rel, "carpeta", "nombre inválido: <número de 3 dígitos>-<slug-kebab>, ej. 042-descuento-por-pedido")
        if not (carpeta / "issue.md").is_file():
            rep.error(rel, "issue.md", "falta: cada carpeta de issue tiene su issue.md (crear con make nuevo TIPO=issue)")

    base_disenos = CONTENIDO / "disenos"
    if base_disenos.is_dir():
        for p in sorted(base_disenos.iterdir()):
            if p.is_file() and p.name != "index.md":
                rel = p.relative_to(RAIZ).as_posix()
                rep.error(rel, "ubicación", "los diseños van en una carpeta: disenos/<slug>/diseno.md + v1/, v2/, ...")
    for carpeta in carpetas_diseno():
        rel = carpeta.relative_to(RAIZ).as_posix()
        if not RE_KEBAB.match(carpeta.name):
            rep.error(rel, "carpeta", "nombre inválido: <slug-kebab>, ej. detalle-de-pedido")
        if not (carpeta / "diseno.md").is_file():
            rep.error(rel, "diseno.md", "falta: cada carpeta de diseño tiene su diseno.md (crear con make nuevo TIPO=diseno)")
        for p in sorted(carpeta.iterdir()):
            if p.is_dir() and not RE_VERSION_DISENO.match(p.name):
                rep.error(
                    p.relative_to(RAIZ).as_posix(),
                    "carpeta",
                    "las versiones se llaman v1, v2, ...; lo demás va dentro de una versión",
                )

    for d in docs:
        if d.error:
            continue
        m = d.meta
        nombre = d.ruta.name
        if d.tipo in ("issue", "plan"):
            n = numero_carpeta(d.ruta.parent)
            campo = "id" if d.tipo == "issue" else "issue"
            if n is not None and isinstance(m.get(campo), int) and m[campo] != n:
                rep.error(d.rel, campo, f"es {m[campo]} pero la carpeta es del issue {n}")
        elif d.tipo == "adr":
            ma = RE_ARCHIVO_ADR.match(nombre)
            if not ma:
                rep.error(d.rel, "archivo", "nombre inválido: NNNN-<slug>.md, ej. 0007-rate-limit-en-redis.md")
            elif isinstance(m.get("id"), int) and int(ma.group(1)) != m["id"]:
                rep.error(d.rel, "id", f"es {m['id']} pero el archivo es el ADR {int(ma.group(1))}")
        elif d.tipo == "servicio":
            if m.get("repo") != d.ruta.stem:
                rep.error(d.rel, "repo", f"tiene que ser igual al nombre del archivo ({d.ruta.stem}): sin alias")
            if not RE_KEBAB.match(d.ruta.stem):
                rep.error(d.rel, "archivo", "el nombre del archivo es el nombre exacto del repo, en kebab-case")
        elif d.tipo == "runbook":
            if not RE_KEBAB.match(d.ruta.stem):
                rep.error(d.rel, "archivo", "nombre inválido: <slug-kebab>.md")
        elif d.tipo == "postmortem":
            mp = RE_ARCHIVO_POSTMORTEM.match(nombre)
            if not mp:
                rep.error(d.rel, "archivo", "nombre inválido: AAAA-MM-DD-<slug>.md")
            elif m.get("fecha") and mp.group(1) != m["fecha"]:
                rep.error(d.rel, "fecha", f"es {m['fecha']} pero el archivo dice {mp.group(1)}")
        elif d.tipo == "release":
            mr = RE_ARCHIVO_RELEASE.match(nombre)
            if not mr:
                rep.error(d.rel, "archivo", "nombre inválido: vX.Y.Z.md")
            elif m.get("version") and mr.group(1) != str(m["version"]):
                rep.error(d.rel, "version", f"es {m['version']} pero el archivo es v{mr.group(1)}")


def validar_enlaces_simbolicos(rep: Reporte) -> None:
    """MkDocs sigue los symlinks de docs_dir y publica lo que apuntan: uno que
    apunte fuera del repo (`~/.ssh/id_ed25519`, `/proc/self/environ`, un `.env`)
    sacaría archivos de la máquina o del runner del CI al sitio. En contenido/
    no se permiten."""
    for raiz, carpetas, archivos in os.walk(CONTENIDO):
        for nombre in carpetas + archivos:
            ruta = Path(raiz) / nombre
            if ruta.is_symlink():
                rep.error(
                    ruta.relative_to(RAIZ).as_posix(),
                    "archivo",
                    "enlace simbólico: MkDocs publicaría el archivo al que apunta; copiar el archivo real",
                )


def _git(*args: str) -> str | None:
    try:
        r = subprocess.run(
            ["git", "-c", "core.quotepath=off", "-C", str(RAIZ), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def _base_disenos(rep: Reporte) -> str | None:
    """Commit contra el que se comparan las versiones aprobadas.

    DISENOS_BASE (el CI la pone: rama destino del MR/PR, o el commit anterior en
    un push a main) o, si no está, origin/HEAD u origin/main locales, sin fetch.
    Se compara contra el merge-base, para no culpar a la rama de lo que cambió
    en main después de abrirla."""
    pedido = os.environ.get("DISENOS_BASE", "").strip()
    if pedido and set(pedido) == {"0"}:
        return None  # push que crea la rama: no hay commit anterior
    if _git("rev-parse", "--is-inside-work-tree") is None:
        return None
    candidatos = [pedido] if pedido else ["origin/HEAD", "origin/main", "origin/master"]
    for ref in candidatos:
        sha = (_git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}") or "").strip()
        if sha:
            return (_git("merge-base", sha, "HEAD") or sha).strip()
    if pedido:
        rep.error(
            "DISENOS_BASE",
            "base",
            f'"{pedido}" no existe en este clon (¿falta fetch-depth: 0 / GIT_DEPTH: 0 o el fetch de la rama destino?)',
        )
    return None


def validar_versiones_aprobadas(rep: Reporte) -> None:
    """Una versión aprobada no se edita: si en la base el diseño estaba aprobado,
    nada de su `version_aprobada` puede cambiar, borrarse ni agregarse."""
    base = _base_disenos(rep)
    if not base:
        return
    slugs = (_git("ls-tree", "-d", "--name-only", f"{base}:contenido/disenos") or "").split()
    for slug in slugs:
        crudo, _ = separar_frontmatter(_git("show", f"{base}:contenido/disenos/{slug}/diseno.md") or "")
        try:
            meta = yaml.safe_load(crudo or "") or {}
        except yaml.YAMLError:
            continue
        version = meta.get("version_aprobada") if isinstance(meta, dict) else None
        if meta.get("estado") != "aprobado" or not isinstance(version, str) or not RE_VERSION_DISENO.match(version):
            continue
        carpeta = f"contenido/disenos/{slug}/{version}/"
        cambiados = set((_git("diff", "--name-only", base, "--", carpeta) or "").split("\n"))
        cambiados |= set((_git("ls-files", "--others", "--exclude-standard", "--", carpeta) or "").split("\n"))
        for archivo in sorted(c for c in cambiados if c):
            rep.error(
                archivo,
                "version_aprobada",
                f"{slug} {version} está aprobada en la rama base y no se edita: los cambios van en una "
                f"versión nueva (v{int(version[1:]) + 1}/) y el diseño vuelve a en-revision",
            )


def validar_duplicados(docs: list[Documento], rep: Reporte) -> None:
    for tipo in ("issue", "adr"):
        vistos: dict[int, list[Documento]] = defaultdict(list)
        for d in por_tipo(docs, tipo):
            if isinstance(d.meta.get("id"), int):
                vistos[d.meta["id"]].append(d)
        for ident, lista in vistos.items():
            if len(lista) > 1:
                for d in lista:
                    otros = ", ".join(o.rel for o in lista if o is not d)
                    rep.error(d.rel, "id", f"{tipo} {ident} duplicado (también en {otros}); renumerar con make nuevo")


def _lista(valor) -> list:
    return valor if isinstance(valor, list) else []


def validar_referencias(docs: list[Documento], rep: Reporte) -> None:
    fichas = {d.meta.get("repo") for d in por_tipo(docs, "servicio")}
    issues = {d.meta.get("id") for d in por_tipo(docs, "issue")}
    adrs = {d.meta.get("id") for d in por_tipo(docs, "adr")}
    carpetas_disenos = {c.name for c in carpetas_diseno()}
    disenos = {d.ruta.parent.name: d for d in por_tipo(docs, "diseno")}

    def repo(d: Documento, campo: str, nombre) -> None:
        if isinstance(nombre, str) and nombre not in fichas:
            rep.error(
                d.rel,
                campo,
                f'"{nombre}" no tiene ficha en contenido/servicios/ '
                f'(¿nombre exacto del repo? si es nuevo: make nuevo TIPO=servicio TITULO={nombre})',
            )

    def ref(d: Documento, campo: str, valor, existentes: set, que: str) -> None:
        if isinstance(valor, int) and valor not in existentes:
            rep.error(d.rel, campo, f"{que} {valor} no existe")

    for d in docs:
        if d.error:
            continue
        m = d.meta
        if d.tipo == "issue":
            if m.get("area") is not None:
                repo(d, "area", m["area"])
            for r in _lista(m.get("repos")):
                repo(d, "repos", r)
            if m.get("area") and _lista(m.get("repos")) and m["area"] not in m["repos"]:
                rep.error(d.rel, "area", f'"{m["area"]}" (repo principal) tiene que estar también en repos')
            for i in _lista(m.get("relacionados")):
                ref(d, "relacionados", i, issues, "el issue")
                if i == m.get("id"):
                    rep.error(d.rel, "relacionados", "un issue no se relaciona consigo mismo")
            if m.get("estado") == "abierto" and not m.get("repos"):
                rep.aviso(d.rel, "repos", "vacío: completalo (en orden de ejecución) antes de pasar a en-curso")
            for slug in _lista(m.get("disenos")):
                diseno = disenos.get(slug) if isinstance(slug, str) else None
                if isinstance(slug, str) and slug not in carpetas_disenos:
                    rep.error(d.rel, "disenos", f'"{slug}" no existe en contenido/disenos/ (crear con make nuevo TIPO=diseno)')
                elif diseno is not None and m.get("estado") in ("en-curso", "resuelto") and diseno.meta.get("estado") != "aprobado":
                    rep.error(
                        d.rel,
                        "disenos",
                        f'"{slug}" está {diseno.meta.get("estado")}: un issue {m["estado"]} sólo implementa '
                        f"diseños aprobados (aprobarlo o sacarlo de disenos y volver el issue a abierto)",
                    )
        elif d.tipo == "plan":
            pass
        elif d.tipo == "diseno":
            for r in _lista(m.get("repos")):
                repo(d, "repos", r)
            version = m.get("version_aprobada")
            if m.get("estado") == "aprobado" and isinstance(version, str) and RE_VERSION_DISENO.match(version):
                carpeta = d.ruta.parent / version
                if not carpeta.is_dir():
                    rep.error(d.rel, "version_aprobada", f"{version} no existe: falta la carpeta {carpeta.relative_to(RAIZ).as_posix()}/")
                elif not archivos_version(carpeta):
                    rep.error(d.rel, "version_aprobada", f"{version} está vacía: no hay nada que programar")
        elif d.tipo == "adr":
            ref(d, "reemplaza", m.get("reemplaza"), adrs, "el ADR")
            ref(d, "reemplazado_por", m.get("reemplazado_por"), adrs, "el ADR")
        elif d.tipo == "servicio":
            for campo in ("depende_de", "consumido_por"):
                for r in _lista(m.get(campo)):
                    repo(d, campo, r)
                    if r == m.get("repo"):
                        rep.error(d.rel, campo, "un servicio no depende de sí mismo")
        elif d.tipo in ("runbook", "postmortem"):
            for r in _lista(m.get("servicios")):
                repo(d, "servicios", r)
            for i in _lista(m.get("issues")):
                ref(d, "issues", i, issues, "el issue")
        elif d.tipo == "release":
            servicios = m.get("servicios") if isinstance(m.get("servicios"), dict) else {}
            for r in servicios:
                repo(d, f"servicios.{r}", r)
            for i in _lista(m.get("issues")):
                ref(d, "issues", i, issues, "el issue")


def validar_nivel_visual(docs: list[Documento], rep: Reporte) -> None:
    """Nivel visual y referencias (docs/18 de dev-plantillas). Es aviso y no
    error para no romper los diseños aprobados antes de que existiera el campo;
    /ux es quien no avanza sin ellos."""
    for d in por_tipo(docs, "diseno"):
        if d.error or d.meta.get("estado") not in ("en-revision", "aprobado"):
            continue
        if not d.meta.get("nivel_visual"):
            rep.aviso(d.rel, "nivel_visual", "vacío: sobrio, calido o expresivo (docs/18 de dev-plantillas); /ux no avanza sin él")
        n = len(set(referencias_diseno(d.cuerpo)))
        if n < 3:
            rep.aviso(
                d.rel,
                "Referencias",
                f"tiene {n} de 3 referencias («- [Nombre](https://...) — patrón — qué se toma»); /ux no avanza sin ellas",
            )


def validar_cliente(docs: list[Documento], rep: Reporte) -> None:
    """Documentos del cliente: RF, pruebas T, bloqueadores B y factibilidad, y
    los `rf` de los issues (docs/17 de dev-plantillas)."""
    issues = por_tipo(docs, "issue")
    req = comun.requerimientos()
    rfs = {r.id: r for r in req}
    archivo_req = "contenido/cliente/requerimientos.md"

    for d in issues:
        citados = _lista(d.meta.get("rf"))
        if citados and not comun.hay_cliente():
            rep.error(d.rel, "rf", "este repo no tiene contenido/cliente/requerimientos.md (pregunta `cliente` de la plantilla)")
            continue
        for ident in citados:
            if not isinstance(ident, str):
                continue
            rf = rfs.get(ident)
            if rf is None:
                rep.error(d.rel, "rf", f'"{ident}" no existe en {archivo_req} (falta su sección «## {ident}. Título»)')
            elif d.meta.get("estado") in ("en-curso", "resuelto") and (
                comun.sin_dato(rf.responsable) or comun.sin_dato(rf.bloqueadores_texto)
            ):
                rep.error(
                    d.rel,
                    "rf",
                    f"{ident} no tiene responsable y bloqueadores (o «ninguno») en {archivo_req}: "
                    f"un issue {d.meta['estado']} sólo implementa RF que pasaron la puerta de requerimientos",
                )
    if not comun.hay_cliente():
        return

    pruebas = comun.filas_cliente("aceptacion.md", comun.RE_ID_T)
    bloqueadores = comun.filas_cliente("lanzamiento.md", comun.RE_ID_B)
    ids_b = {f.celda(0) for f in bloqueadores}

    def donde(f) -> str:
        return f"{f.archivo}:{f.linea}"

    def duplicados(elementos, nombre) -> None:
        vistos: dict[str, str] = {}
        for ident, lugar in elementos:
            if ident in vistos:
                rep.error(lugar, "id", f"{nombre} {ident} duplicado (también en {vistos[ident]})")
            else:
                vistos[ident] = lugar

    def rf_existentes(lugar: str, texto: str, obligatorio: bool) -> None:
        ids = comun.ids_de(texto, comun.RE_ID_RF)
        if obligatorio and not ids:
            rep.error(lugar, "RF", "sin RF: cada fila cita al menos un requerimiento (RF01, …)")
        for ident in ids:
            if ident not in rfs:
                rep.error(lugar, "RF", f'"{ident}" no existe en {archivo_req}')

    duplicados(((r.id, f"{r.archivo}:{r.linea}") for r in req), "requerimiento")
    for r in req:
        lugar = f"{r.archivo}:{r.linea}"
        if comun.sin_dato(r.responsable):
            rep.aviso(lugar, r.id, "sin «**Responsable:**»: completarlo antes de que un issue que lo cite pase a en-curso")
        if comun.sin_dato(r.bloqueadores_texto):
            rep.aviso(lugar, r.id, "sin «**Bloqueadores:**» (ids de lanzamiento.md o «ninguno»)")
        elif r.bloqueadores_texto.strip().lower().rstrip(".") != "ninguno":
            if not r.bloqueadores:
                rep.error(lugar, r.id, f'bloqueadores "{r.bloqueadores_texto}": escribir ids de lanzamiento.md (B01, B02) o «ninguno»')
            for b in r.bloqueadores:
                if b not in ids_b:
                    rep.error(lugar, r.id, f'el bloqueador "{b}" no existe en contenido/cliente/lanzamiento.md')

    # aceptacion.md: | T01 | RF | qué | estado | ejecutó | fecha | evidencia |
    duplicados(((f.celda(0), donde(f)) for f in pruebas), "la prueba")
    for f in pruebas:
        lugar, estado = donde(f), f.celda(3).strip("` ").lower()
        rf_existentes(lugar, f.celda(1), obligatorio=True)
        if estado not in comun.ESTADOS_PRUEBA:
            rep.error(lugar, f.celda(0), f'estado "{f.celda(3)}" no permitido; opciones: {", ".join(comun.ESTADOS_PRUEBA)}')
            continue
        if estado in ("aprobada", "falla", "excepcion"):
            if comun.sin_dato(f.celda(4)):
                rep.error(lugar, f.celda(0), f"{estado} sin quién la ejecutó (columna «Ejecutó»)")
            if not RE_FECHA.match(f.celda(5)):
                rep.error(lugar, f.celda(0), f"{estado} sin fecha AAAA-MM-DD (columna «Fecha»)")
        if estado in ("excepcion", "no-aplica") and comun.sin_dato(f.celda(6)):
            rep.error(lugar, f.celda(0), f"{estado} sin motivo (columna «Evidencia»)")

    # lanzamiento.md: | B01 | qué falta | responsable | antes de | estado | resuelto por | fecha |
    duplicados(((f.celda(0), donde(f)) for f in bloqueadores), "el bloqueador")
    for f in bloqueadores:
        lugar, estado = donde(f), f.celda(4).strip("` ").lower()
        if comun.sin_dato(f.celda(2)):
            rep.error(lugar, f.celda(0), "sin responsable: cada bloqueador lo resuelve alguien con nombre (o rol)")
        if estado not in comun.ESTADOS_BLOQUEADOR:
            rep.error(lugar, f.celda(0), f'estado "{f.celda(4)}" no permitido; opciones: {", ".join(comun.ESTADOS_BLOQUEADOR)}')
        elif estado == "resuelto":
            if comun.sin_dato(f.celda(5)):
                rep.error(lugar, f.celda(0), "resuelto sin quién lo resolvió (columna «Resuelto por»)")
            if not RE_FECHA.match(f.celda(6)):
                rep.error(lugar, f.celda(0), "resuelto sin fecha AAAA-MM-DD (columna «Fecha»)")

    # factibilidad.md: | función | RF | veredicto | condición | resuelve | versión mínima | prueba bloqueada | prototipo |
    for f in comun.filas_cliente("factibilidad.md", None):
        if len(f.celdas) < 8 or f.celda(0).lower() == "función" or comun.sin_dato(f.celda(0)):
            continue  # otras tablas, encabezado o fila de ejemplo vacía
        lugar, veredicto = donde(f), f.celda(2).strip("` ").lower()
        rf_existentes(lugar, f.celda(1), obligatorio=False)
        if veredicto not in comun.VEREDICTOS:
            rep.error(lugar, "veredicto", f'"{f.celda(2)}" no permitido; opciones: {", ".join(comun.VEREDICTOS)}')
        elif veredicto == "con-condicion":
            tipo = f.celda(3).split(":", 1)[0].strip("` ").lower()
            if tipo not in comun.TIPOS_CONDICION:
                rep.error(lugar, "condición", f'empieza con el tipo y «:»; tipos: {", ".join(comun.TIPOS_CONDICION)}')
            if comun.sin_dato(f.celda(4)):
                rep.error(lugar, "resuelve", "con-condicion sin quién la resuelve")
        elif veredicto == "no-viable" and comun.sin_dato(f.celda(7)):
            rep.error(lugar, "prototipo", "no-viable sin decir cómo quedó en el prototipo (quitada, marcada «Próximamente»…)")
        for t in comun.ids_de(f.celda(6), comun.RE_ID_T):
            if t not in {p.celda(0) for p in pruebas}:
                rep.error(lugar, "prueba bloqueada", f'"{t}" no existe en contenido/cliente/aceptacion.md')


RE_FECHA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RE_VERIFICACION = re.compile(r"^##\s+Verificaci[oó]n\b.*$", re.MULTILINE)


def seccion_verificacion_completa(cuerpo: str) -> bool:
    m = RE_VERIFICACION.search(cuerpo)
    if not m:
        return False
    resto = cuerpo[m.end() :]
    siguiente = re.search(r"^#{1,2}\s", resto, re.MULTILINE)
    texto = resto[: siguiente.start()] if siguiente else resto
    texto = re.sub(r"<!--.*?-->", "", texto, flags=re.DOTALL)
    return bool(texto.strip())


def validar_verificacion(docs: list[Documento], rep: Reporte) -> None:
    for d in por_tipo(docs, "issue"):
        if d.meta.get("estado") == "resuelto" and not seccion_verificacion_completa(d.cuerpo):
            rep.error(
                d.rel,
                "estado",
                "resuelto sin la sección «## Verificación» completa (fecha, comandos y commits; la escribe /verificar)",
            )


def validar_escenarios(docs: list[Documento], rep: Reporte) -> None:
    """Issue `resuelto` => cada escenario CU-<id>-<n> con test y en verde. Sólo con registro."""
    fuente = escenarios.origen()
    if not fuente:
        return
    try:
        reg = escenarios.cargar(fuente)
    except escenarios.ErrorRegistro as e:
        rep.error("REGISTRO_E2E", "registro", str(e))
        return
    for d in por_tipo(docs, "issue"):
        if d.meta.get("estado") != "resuelto":
            continue
        for c in escenarios.de_issue(d):
            est = escenarios.estado(reg, c)
            if est == escenarios.SIN_TEST:
                rep.error(d.rel, "estado", f"resuelto con el escenario {escenarios.nombre(c)} sin test en el registro e2e")
            elif est != "pasa":
                rep.error(
                    d.rel,
                    "estado",
                    f"resuelto con el escenario {escenarios.nombre(c)} {escenarios.icono(est)} {est} "
                    f"en el registro e2e (tiene que estar ✅)",
                )


def main() -> int:
    configurar_salida()
    docs = cargar_documentos()
    rep = Reporte()
    validar_esquemas(docs, rep)
    validar_nombres(docs, rep)
    validar_enlaces_simbolicos(rep)
    validar_versiones_aprobadas(rep)
    validar_duplicados(docs, rep)
    validar_referencias(docs, rep)
    validar_verificacion(docs, rep)
    validar_nivel_visual(docs, rep)
    validar_cliente(docs, rep)
    validar_escenarios(docs, rep)

    for archivo, campo, problema in sorted(rep.avisos):
        print(f"aviso: {archivo}: {campo}: {problema}")
    for archivo, campo, problema in sorted(rep.errores):
        print(f"{archivo}: {campo}: {problema}", file=sys.stderr)
    if rep.errores:
        print(f"\nvalidar: {len(rep.errores)} problema(s) en {len({e[0] for e in rep.errores})} archivo(s)", file=sys.stderr)
        return 1
    print(f"validar: OK ({len(docs)} documentos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
