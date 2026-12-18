#!/usr/bin/env python3
"""Genera los índices de contenido/_generado/ a partir del frontmatter.

    python scripts/generar.py              # escribe los archivos
    python scripts/generar.py --comprobar  # no escribe; exit 1 si están desactualizados

Archivos: issues-por-estado.md, issues-por-repo.md, disenos.md, adr.md,
servicios.md y rollout.md; con contenido/cliente/, además trazabilidad.md
(RF → issues → pruebas → bloqueadores → estado; docs/17 de dev-plantillas). La salida es determinista (orden estable, sin fecha de generación):
el CI corre `make generar` + `git diff --exit-code` y falla si alguien editó un
generado a mano o se olvidó de regenerar.

Con REGISTRO_E2E (registro de la suite e2e; ver scripts/escenarios.py) además
escribe escenarios.md: estado por escenario. Ese archivo es una foto de otro
repo, cambia en cada corrida y está en .gitignore: `--comprobar` lo ignora y,
sin REGISTRO_E2E, no se genera (y si quedó uno viejo, se borra).

Lee sólo documentos con frontmatter válido; los inválidos los reporta
`make validar`.
"""

from __future__ import annotations

import argparse
import html
import re
import sys

import comun
import escenarios
from comun import (
    CONTENIDO,
    ESTADOS_ABIERTOS,
    ESTADOS_DISENO,
    GENERADO,
    PRIORIDADES,
    RAIZ,
    Documento,
    cargar_documentos,
    configurar_salida,
    por_tipo,
    version_tupla,
    versiones_diseno,
)

RESUELTOS_RECIENTES = 20
VACIO = "—"


# ----------------------------------------------------------------- formato


def encabezado(titulo: str, descripcion: str) -> list[str]:
    return [
        "<!-- Archivo generado por scripts/generar.py: no editar. Regenerar con `make generar`. -->",
        "",
        f"# {titulo}",
        "",
        f"> **Archivo generado: no editar.** {descripcion} Se regenera con `make generar`.",
        "",
    ]


def celda(valor) -> str:
    """Texto del frontmatter dentro de una tabla. Se escapa el HTML: MkDocs pasa
    el HTML crudo tal cual al sitio, y un `titulo` o `aprobado_por` con
    `<img onerror=…>` sería un XSS para todo el que lea el índice."""
    if valor is None or valor == "" or valor == []:
        return VACIO
    if isinstance(valor, list):
        valor = ", ".join(str(v) for v in valor)
    texto = html.escape(str(valor), quote=False)
    return texto.replace("|", "\\|").replace("\n", " ").strip()


def tabla(columnas: list[str], filas: list[list[str]]) -> list[str]:
    salida = ["| " + " | ".join(columnas) + " |", "|" + "---|" * len(columnas)]
    salida += ["| " + " | ".join(f) + " |" for f in filas]
    return salida + [""]


def enlace_issue(d: Documento) -> str:
    return f"[{d.meta['id']:03d}](../{d.rel_contenido})"


def enlace_adr(d: Documento) -> str:
    return f"[{d.meta['id']:04d}](../{d.rel_contenido})"


def orden_prioridad(d: Documento) -> tuple:
    p = d.meta.get("prioridad")
    return (PRIORIDADES.index(p) if p in PRIORIDADES else len(PRIORIDADES), d.meta["id"])


class Contexto:
    def __init__(self, docs: list[Documento]) -> None:
        def con_id(tipo: str) -> list[Documento]:
            return sorted(
                (d for d in por_tipo(docs, tipo) if isinstance(d.meta.get("id"), int)),
                key=lambda d: d.meta["id"],
            )

        self.issues = con_id("issue")
        self.adrs = con_id("adr")
        self.servicios = sorted(
            (d for d in por_tipo(docs, "servicio") if isinstance(d.meta.get("repo"), str)),
            key=lambda d: d.meta["repo"],
        )
        self.releases = sorted(
            (d for d in por_tipo(docs, "release") if isinstance(d.meta.get("servicios"), dict)),
            key=lambda d: (str(d.meta.get("fecha", "")), version_tupla(d.meta.get("version"))),
        )
        self.fichas = {d.meta["repo"]: d for d in self.servicios}
        self.disenos = sorted(por_tipo(docs, "diseno"), key=lambda d: d.ruta.parent.name)

    def repo(self, nombre: str) -> str:
        ficha = self.fichas.get(nombre)
        return f"[{celda(nombre)}](../{ficha.rel_contenido})" if ficha else celda(nombre)

    def repos(self, nombres, sep: str = ", ") -> str:
        nombres = nombres if isinstance(nombres, list) else []
        return sep.join(self.repo(r) for r in nombres) or VACIO


# ----------------------------------------------------------------- archivos


def issues_por_estado(ctx: Contexto) -> str:
    salida = encabezado(
        "Issues por estado",
        "Sale del frontmatter de `issues/<n>-<slug>/issue.md`.",
    )
    conteo = {e: sum(1 for d in ctx.issues if d.meta.get("estado") == e) for e in
              ("abierto", "en-curso", "bloqueado", "resuelto", "descartado")}
    salida += [
        f"Total: {len(ctx.issues)} · " + " · ".join(f"{e}: {n}" for e, n in conteo.items()),
        "",
    ]
    secciones = (("Abiertos", "abierto"), ("En curso", "en-curso"), ("Bloqueados", "bloqueado"))
    for titulo, estado in secciones:
        lista = sorted((d for d in ctx.issues if d.meta.get("estado") == estado), key=orden_prioridad)
        salida += [f"## {titulo} ({len(lista)})", ""]
        if not lista:
            salida += ["_Ninguno._", ""]
            continue
        salida += tabla(
            ["#", "Título", "Prioridad", "Tipo", "Área", "Repos (en orden)", "Creado"],
            [
                [
                    enlace_issue(d),
                    celda(d.meta.get("titulo")),
                    celda(d.meta.get("prioridad")),
                    celda(d.meta.get("tipo")),
                    ctx.repo(d.meta["area"]) if d.meta.get("area") else VACIO,
                    ctx.repos(d.meta.get("repos"), " → "),
                    celda(d.meta.get("creado")),
                ]
                for d in lista
            ],
        )
    resueltos = sorted(
        (d for d in ctx.issues if d.meta.get("estado") == "resuelto"),
        key=lambda d: (str(d.meta.get("resuelto") or ""), d.meta["id"]),
        reverse=True,
    )[:RESUELTOS_RECIENTES]
    salida += [f"## Resueltos recientes (últimos {RESUELTOS_RECIENTES})", ""]
    if not resueltos:
        salida += ["_Ninguno._", ""]
    else:
        salida += tabla(
            ["#", "Título", "Tipo", "Repos", "Resuelto"],
            [
                [
                    enlace_issue(d),
                    celda(d.meta.get("titulo")),
                    celda(d.meta.get("tipo")),
                    ctx.repos(d.meta.get("repos")),
                    celda(d.meta.get("resuelto")),
                ]
                for d in resueltos
            ],
        )
    return "\n".join(salida)


def issues_por_repo(ctx: Contexto) -> str:
    salida = encabezado(
        "Issues abiertos por repo",
        "Para cada repo, los issues abiertos, en curso o bloqueados que lo tocan, "
        "con su lugar en el orden de ejecución del issue.",
    )
    abiertos = [d for d in ctx.issues if d.meta.get("estado") in ESTADOS_ABIERTOS]
    nombres = set(ctx.fichas)
    for d in abiertos:
        nombres.update(r for r in d.meta.get("repos") or [] if isinstance(r, str))
    if not nombres:
        return "\n".join(salida + ["_Todavía no hay fichas de servicios._", ""])
    for nombre in sorted(nombres):
        lista = sorted((d for d in abiertos if nombre in (d.meta.get("repos") or [])), key=orden_prioridad)
        salida += [f"## {nombre}", ""]
        if nombre in ctx.fichas:
            salida += [f"Ficha: {ctx.repo(nombre)}", ""]
        if not lista:
            salida += ["_Sin issues abiertos._", ""]
            continue
        filas = []
        for d in lista:
            repos = d.meta["repos"]
            filas.append(
                [
                    enlace_issue(d),
                    celda(d.meta.get("titulo")),
                    celda(d.meta.get("estado")),
                    celda(d.meta.get("prioridad")),
                    f"{repos.index(nombre) + 1} de {len(repos)}",
                ]
            )
        salida += tabla(["#", "Título", "Estado", "Prioridad", "Paso"], filas)
    return "\n".join(salida)


def disenos(ctx: Contexto) -> str:
    salida = encabezado(
        "Diseños",
        "Sale del frontmatter de `disenos/<slug>/diseno.md`. **Sólo se programa la "
        "versión aprobada de un diseño aprobado**; borradores, diseños en revisión y "
        "descartados no son referencia para implementar.",
    )
    if not ctx.disenos:
        return "\n".join(salida + ["_Todavía no hay diseños._", ""])
    usos: dict[str, list[Documento]] = {}
    for i in ctx.issues:
        for slug in i.meta.get("disenos") or []:
            usos.setdefault(slug, []).append(i)
    conteo = {e: sum(1 for d in ctx.disenos if d.meta.get("estado") == e) for e in ESTADOS_DISENO}
    salida += [f"Total: {len(ctx.disenos)} · " + " · ".join(f"{e}: {n}" for e, n in conteo.items()), ""]
    titulos = {"aprobado": "Aprobados", "en-revision": "En revisión", "borrador": "Borradores", "descartado": "Descartados"}
    for estado in ("aprobado", "en-revision", "borrador", "descartado"):
        lista = [d for d in ctx.disenos if d.meta.get("estado") == estado]
        salida += [f"## {titulos[estado]} ({len(lista)})", ""]
        if not lista:
            salida += ["_Ninguno._", ""]
            continue
        filas = []
        for d in lista:
            slug = d.ruta.parent.name
            version = d.meta.get("version_aprobada")
            filas.append(
                [
                    f"[{celda(d.meta.get('titulo'))}](../{d.rel_contenido})",
                    f"`{slug}`",
                    f"**{version}**" if version else VACIO,
                    celda(versiones_diseno(CONTENIDO / "disenos" / slug)),
                    celda(d.meta.get("nivel_visual")),
                    ctx.repos(d.meta.get("repos")),
                    ", ".join(enlace_issue(i) for i in usos.get(slug, [])) or VACIO,
                    celda(f"{d.meta.get('aprobado')} ({d.meta.get('aprobado_por')})" if d.meta.get("aprobado") else None),
                ]
            )
        salida += tabla(["Diseño", "Carpeta", "Se programa", "Versiones", "Nivel visual", "Repos", "Issues", "Aprobado"], filas)
    return "\n".join(salida)


def adr(ctx: Contexto) -> str:
    salida = encabezado(
        "Decisiones de arquitectura (ADR)",
        "Sale del frontmatter de `adr/NNNN-<titulo>.md`.",
    )
    if not ctx.adrs:
        return "\n".join(salida + ["_Todavía no hay ADRs._", ""])
    por_id = {d.meta["id"]: d for d in ctx.adrs}

    def ref(n) -> str:
        return enlace_adr(por_id[n]) if n in por_id else celda(n)

    salida += tabla(
        ["#", "Título", "Estado", "Fecha", "Reemplaza", "Reemplazado por"],
        [
            [
                enlace_adr(d),
                celda(d.meta.get("titulo")),
                celda(d.meta.get("estado")),
                celda(d.meta.get("fecha")),
                ref(d.meta.get("reemplaza")),
                ref(d.meta.get("reemplazado_por")),
            ]
            for d in ctx.adrs
        ],
    )
    return "\n".join(salida)


def _nodo(repo: str) -> str:
    return "s_" + repo.replace("-", "_")


def servicios(ctx: Contexto) -> str:
    salida = encabezado(
        "Mapa de servicios",
        "Sale de las fichas de `servicios/<repo>.md` (`depende_de` y `consumido_por`).",
    )
    if not ctx.servicios:
        return "\n".join(salida + ["_Todavía no hay fichas de servicios._", ""])
    salida += tabla(
        ["Repo", "Tipo", "Estado", "Dueño", "Depende de", "Consumido por", "Plantilla"],
        [
            [
                ctx.repo(d.meta["repo"]),
                celda(d.meta.get("tipo")),
                celda(d.meta.get("estado")),
                celda(d.meta.get("dueño")),
                ctx.repos(d.meta.get("depende_de")),
                ctx.repos(d.meta.get("consumido_por")),
                celda(d.meta.get("plantilla")),
            ]
            for d in ctx.servicios
        ],
    )
    # A --> B: A depende de B (o B es consumido por A).
    aristas: set[tuple[str, str]] = set()
    nodos: dict[str, str] = {}
    for d in ctx.servicios:
        repo = d.meta["repo"]
        estado = d.meta.get("estado")
        nodos[repo] = repo if estado in (None, "activo") else f"{repo} ({estado})"
        for dep in d.meta.get("depende_de") or []:
            aristas.add((repo, dep))
        for consumidor in d.meta.get("consumido_por") or []:
            aristas.add((consumidor, repo))
    for a, b in aristas:
        nodos.setdefault(a, a)
        nodos.setdefault(b, b)
    salida += [
        "## Dependencias",
        "",
        "Una flecha `A --> B` significa «A depende de B».",
        "",
        "```mermaid",
        "graph LR",
    ]
    salida += [f'  {_nodo(r)}["{etiqueta}"]' for r, etiqueta in sorted(nodos.items())]
    salida += [f"  {_nodo(a)} --> {_nodo(b)}" for a, b in sorted(aristas)]
    salida += ["```", ""]
    return "\n".join(salida)


def rollout(ctx: Contexto) -> str:
    salida = encabezado(
        "Rollout",
        "Qué versión de cada servicio está en QA y en prod, según la última release "
        "(por fecha y versión) que lo menciona en `releases/vX.Y.Z.md`.",
    )
    if not ctx.releases:
        return "\n".join(salida + ["_Todavía no hay releases._", ""])
    actual: dict[str, dict[str, tuple[str, Documento]]] = {}
    for rel in ctx.releases:  # ya en orden cronológico: la última gana
        for repo, versiones in sorted(rel.meta["servicios"].items()):
            for amb in ("qa", "prod"):
                v = (versiones or {}).get(amb)
                if v:
                    actual.setdefault(repo, {})[amb] = (str(v), rel)

    def cel(repo: str, amb: str) -> str:
        if amb not in actual.get(repo, {}):
            return VACIO
        v, rel = actual[repo][amb]
        return f"{celda(v)} ([v{rel.meta['version']}](../{rel.rel_contenido}))"

    repos = sorted(set(ctx.fichas) | set(actual))
    salida += ["## Versiones desplegadas", ""]
    salida += tabla(["Servicio", "QA (release)", "Prod (release)"], [[ctx.repo(r), cel(r, "qa"), cel(r, "prod")] for r in repos])
    salida += ["## Releases", ""]
    salida += tabla(
        ["Versión", "Fecha", "Servicios", "Issues"],
        [
            [
                f"[v{rel.meta['version']}](../{rel.rel_contenido})",
                celda(rel.meta.get("fecha")),
                ctx.repos(sorted(rel.meta["servicios"])),
                ", ".join(f"{i:03d}" for i in sorted(rel.meta.get("issues") or []) if isinstance(i, int)) or VACIO,
            ]
            for rel in reversed(ctx.releases)
        ],
    )
    return "\n".join(salida)


def pagina_escenarios(ctx: Contexto, reg: escenarios.Registro) -> str:
    salida = encabezado(
        "Estado de los escenarios (e2e)",
        "Sale del registro de la suite e2e (`REGISTRO_E2E`) y de los escenarios "
        "`CU-<issue>-<n>` de cada issue. No se versiona: se regenera en cada build.",
    )
    corrida = reg.datos.get("corrida") or {}
    resumen = reg.datos.get("resumen") or {}
    enlace = corrida.get("enlace")
    salida += [
        f"Ambiente: **{celda(reg.datos.get('ambiente'))}** · corrida {celda(corrida.get('id'))} · "
        f"{celda(corrida.get('inicio'))}" + (f" · [reporte]({enlace})" if enlace else ""),
        "",
        "✅ pasa · ❌ falla · ⚠️ inestable (cuarentena) · 🔧 pendiente o sin test",
        "",
        f"Tests: {resumen.get('tests', 0)} · ✅ {resumen.get('pasa', 0)} · ❌ {resumen.get('falla', 0)} · "
        f"⚠️ {resumen.get('inestable', 0)} · 🔧 {resumen.get('pendiente', 0)} · "
        f"tasa de inestables: {float(resumen.get('tasa_inestables', 0)):.1%}",
        "",
    ]
    filas = []
    en_issues: set[tuple[int, int]] = set()
    for d in ctx.issues:
        for c in escenarios.de_issue(d):
            en_issues.add(c)
            est = escenarios.estado(reg, c)
            entrada = reg.por_clave.get(c) or {}
            tests = entrada.get("tests") or []
            filas.append(
                [
                    escenarios.nombre(c),
                    f"{escenarios.icono(est)} {'sin test' if est == escenarios.SIN_TEST else est}",
                    f"{enlace_issue(d)} {celda(d.meta.get('titulo'))}",
                    celda(d.meta.get("estado")),
                    celda(sorted({str(t.get('proyecto')) for t in tests if isinstance(t, dict)})),
                    f"[ver]({entrada['enlace']})" if entrada.get("enlace") else VACIO,
                ]
            )
    salida += ["## Por issue", ""]
    if filas:
        salida += tabla(["Escenario", "Estado", "Issue", "Estado del issue", "Proyectos", "Reporte"], filas)
    else:
        salida += ["_Ningún issue tiene escenarios `CU-<issue>-<n>` todavía._", ""]
    huerfanos = sorted(c for c in reg.por_clave if c not in en_issues)
    salida += ["## En el registro sin issue", ""]
    if huerfanos:
        salida += [
            "Escenarios con test que no aparecen en ningún issue (¿etiqueta mal escrita o issue sin escenarios?).",
            "",
        ]
        salida += tabla(
            ["Escenario (etiqueta)", "Estado"],
            [[celda(reg.ids[c]), f"{escenarios.icono(reg.por_clave[c]['estado'])} {reg.por_clave[c]['estado']}"] for c in huerfanos],
        )
    else:
        salida += ["_Ninguno._", ""]
    return "\n".join(salida)


ESCENARIOS = "escenarios.md"

# ------------------------------------------------------- trazabilidad


def plano(texto: str) -> str:
    """Celda de un documento del cliente sin enlaces Markdown: `[texto](destino)`
    es relativo a cliente/ y desde _generado/ quedaría roto."""
    return re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", texto or "")


def estado_rf(issues: list[Documento], pruebas: list, pendientes: list[str]) -> str:
    """Estado de un RF en la matriz (docs/17 › Trazabilidad). Un bloqueador
    pendiente manda sobre lo demás: sin resolverlo, no se lanza."""
    if pendientes:
        return "bloqueado: " + ", ".join(pendientes)
    if pruebas and all(f.celda(3).strip("` ").lower() in comun.PRUEBA_CERRADA for f in pruebas):
        return "aceptado"
    if issues and all(d.meta.get("estado") == "resuelto" for d in issues):
        return "en QA"
    if any(d.meta.get("estado") in ("en-curso", "bloqueado", "resuelto") for d in issues):
        return "en desarrollo"
    return "pendiente"


def trazabilidad(ctx: Contexto) -> str:
    salida = encabezado(
        "Trazabilidad: RF → issues → pruebas",
        "Sale de `cliente/requerimientos.md` (RF), del campo `rf` de los issues, de "
        "`cliente/aceptacion.md` (pruebas T), de `cliente/lanzamiento.md` (bloqueadores B) "
        "y de `cliente/factibilidad.md`.",
    )
    req = comun.requerimientos()
    pruebas = comun.filas_cliente("aceptacion.md", comun.RE_ID_T)
    bloqueadores = {f.celda(0): f for f in comun.filas_cliente("lanzamiento.md", comun.RE_ID_B)}
    factibilidad = [
        f for f in comun.filas_cliente("factibilidad.md", None)
        if len(f.celdas) >= 8 and f.celda(0).lower() != "función" and not comun.sin_dato(f.celda(0))
    ]
    vivos = [d for d in ctx.issues if d.meta.get("estado") != "descartado"]

    def estado_b(b: str) -> str:
        f = bloqueadores.get(b)
        return f.celda(4).strip("` ").lower() if f else "no existe"

    filas, estados = [], {}
    for r in req:
        issues = [d for d in vivos if r.id in (d.meta.get("rf") or [])]
        suyas = [f for f in pruebas if r.id in comun.ids_de(f.celda(1), comun.RE_ID_RF)]
        pendientes = [b for b in r.bloqueadores if estado_b(b) != "resuelto"]
        veredictos = []
        for f in factibilidad:
            v = f.celda(2).strip("` ").lower()
            if r.id in comun.ids_de(f.celda(1), comun.RE_ID_RF) and v not in veredictos:
                veredictos.append(v)
        estados[r.id] = estado_rf(issues, suyas, pendientes)
        filas.append(
            [
                f"[{celda(r.id)}](../cliente/requerimientos.md)",
                celda(plano(r.titulo)),
                VACIO if comun.sin_dato(r.responsable) else celda(plano(r.responsable)),
                ", ".join(f"{enlace_issue(d)} {celda(d.meta.get('estado'))}" for d in issues) or VACIO,
                ", ".join(f"{celda(f.celda(0))} {celda(f.celda(3))}" for f in suyas) or VACIO,
                ", ".join(f"{celda(b)} {celda(estado_b(b))}" for b in r.bloqueadores) or VACIO,
                celda(veredictos),
                f"**{celda(estados[r.id])}**",
            ]
        )

    salida += ["## ¿Qué falta para lanzar?", ""]
    if not req:
        salida += ["_Todavía no hay requerimientos en `cliente/requerimientos.md`._", ""]
    else:
        aceptados = sum(1 for e in estados.values() if e == "aceptado")
        salida += [f"Requerimientos aceptados: {aceptados} de {len(req)}.", ""]
    abiertos_b = [f for f in bloqueadores.values() if f.celda(4).strip("` ").lower() != "resuelto"]
    salida += [f"### Bloqueadores pendientes ({len(abiertos_b)})", ""]
    salida += (
        tabla(
            ["Bloqueador", "Qué falta", "Responsable", "Antes de"],
            [[celda(plano(f.celda(i))) for i in range(4)] for f in abiertos_b],
        )
        if abiertos_b else ["_Ninguno._", ""]
    )
    abiertas_t = [f for f in pruebas if f.celda(3).strip("` ").lower() not in comun.PRUEBA_CERRADA]
    salida += [f"### Pruebas de aceptación sin cerrar ({len(abiertas_t)})", ""]
    salida += (
        tabla(
            ["Prueba", "RF", "Estado"],
            [[celda(f.celda(0)), celda(f.celda(1)), celda(f.celda(3))] for f in abiertas_t],
        )
        if abiertas_t else ["_Ninguna._", ""]
    )
    incompletos = [r for r in req if comun.sin_dato(r.responsable) or comun.sin_dato(r.bloqueadores_texto)]
    salida += [f"### Requerimientos sin responsable o sin bloqueadores ({len(incompletos)})", ""]
    salida += [f"- {celda(r.id)} {celda(plano(r.titulo))}" for r in incompletos] + [""] if incompletos else ["_Ninguno._", ""]

    salida += ["## Matriz", ""]
    if filas:
        salida += tabla(
            ["RF", "Requerimiento", "Responsable", "Issues", "Pruebas", "Bloqueadores", "Factibilidad", "Estado"],
            filas,
        )
    else:
        salida += ["_Sin requerimientos._", ""]
    sin_rf = sorted(
        {x for d in vivos for x in (d.meta.get("rf") or []) if isinstance(x, str)} - {r.id for r in req}
    )
    if sin_rf:
        salida += ["Citados por issues pero sin sección en `requerimientos.md`: " + ", ".join(sin_rf) + ".", ""]
    salida += [
        "Estados: **pendiente** (ningún issue empezó) · **en desarrollo** (algún issue empezó y no "
        "todos están resueltos) · **en QA** (issues resueltos, faltan pruebas) · **aceptado** (todas "
        "sus pruebas aprobadas, con excepción o no aplican) · **bloqueado** (un bloqueador pendiente; "
        "manda sobre los demás).",
        "",
    ]
    return "\n".join(salida)


GENERADORES = {
    "issues-por-estado.md": issues_por_estado,
    "issues-por-repo.md": issues_por_repo,
    "disenos.md": disenos,
    "adr.md": adr,
    "servicios.md": servicios,
    "rollout.md": rollout,
}


def main() -> int:
    configurar_salida()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--comprobar", action="store_true", help="no escribe; exit 1 si hay diferencias")
    args = parser.parse_args()

    ctx = Contexto(cargar_documentos())
    nuevos = {nombre: gen(ctx).rstrip("\n") + "\n" for nombre, gen in GENERADORES.items()}
    if comun.hay_cliente():
        nuevos["trazabilidad.md"] = trazabilidad(ctx).rstrip("\n") + "\n"
    fuente = escenarios.origen()
    if fuente and not args.comprobar:
        try:
            reg = escenarios.cargar(fuente)
        except escenarios.ErrorRegistro as e:
            print(f"generar: REGISTRO_E2E: {e}", file=sys.stderr)
            return 1
        nuevos[ESCENARIOS] = pagina_escenarios(ctx, reg).rstrip("\n") + "\n"
    # escenarios.md no se versiona: --comprobar no lo cuenta como sobrante.
    sobrantes = (
        sorted(
            p
            for p in GENERADO.glob("*.md")
            if p.name not in nuevos and not (args.comprobar and p.name == ESCENARIOS)
        )
        if GENERADO.is_dir()
        else []
    )

    distintos = []
    for nombre, texto in nuevos.items():
        ruta = GENERADO / nombre
        previo = ruta.read_text(encoding="utf-8") if ruta.is_file() else None
        if previo != texto:
            distintos.append(ruta)
            if not args.comprobar:
                GENERADO.mkdir(parents=True, exist_ok=True)
                ruta.write_text(texto, encoding="utf-8", newline="\n")
    if not args.comprobar:
        for p in sobrantes:
            p.unlink()

    cambios = [p.relative_to(RAIZ).as_posix() for p in distintos + sobrantes]
    if args.comprobar:
        if cambios:
            print("generar: desactualizado (correr `make generar` y commitear):", *cambios, sep="\n  ", file=sys.stderr)
            return 1
        print("generar: al día")
        return 0
    print("generar: " + (f"{len(cambios)} archivo(s) actualizado(s): " + ", ".join(cambios) if cambios else "sin cambios"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
