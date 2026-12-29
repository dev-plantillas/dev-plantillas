#!/usr/bin/env python3
"""Chequeo de permisos y mapa de llamadas a partir del plan.

Lee el plan en JSON (`tofu show -json plan.tfplan > plan.json`, igual con
terraform) y revisa el estado que va a quedar, no solo lo que cambia:

  python3 scripts/permisos.py chequear plan.json   # exit 1 si algo viola las reglas
  python3 scripts/permisos.py mapa plan.json       # quién llama a quién (mermaid)

Reglas (docs/19 de dev-plantillas):
  1. allUsers / allAuthenticatedUsers solo en un servicio de Cloud Run con la
     etiqueta publico = "true"; y solo un servicio público puede tener ingress
     abierto o el chequeo de IAM apagado (invoker_iam_disabled).
  2. Ningún rol primitivo (owner, editor, viewer) a nadie. Las cuentas de
     ejecución (las que corren un servicio, o <nombre>-sa) no reciben roles de
     admin ni serviceAccountUser / serviceAccountTokenCreator de proyecto.
  3. Sin comodines: ni en roles, ni en miembros, ni un principalSet de todo el
     pool de Workload Identity.

Sin dependencias fuera de la biblioteca estándar.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field

PUBLICOS = {"allUsers", "allAuthenticatedUsers"}
PRIMITIVOS = {"roles/owner", "roles/editor", "roles/viewer"}
ESCALADA = {"roles/iam.serviceAccountUser", "roles/iam.serviceAccountTokenCreator"}
TIPOS_RUN = ("google_cloud_run_v2_service", "google_cloud_run_service")
RE_IAM = re.compile(r"_iam_(member|binding|policy)$")
RE_SA_EJECUCION = re.compile(r"^serviceAccount:([a-z0-9-]+)-sa@[a-z0-9-]+\.iam\.gserviceaccount\.com$")
RE_POOL_ENTERO = re.compile(r"^principalSet://iam\.googleapis\.com/projects/[^/]+/locations/global/workloadIdentityPools/[^/]+/\*$")


@dataclass
class Recurso:
    direccion: str
    tipo: str
    valores: dict


@dataclass
class Permiso:
    direccion: str
    tipo: str
    rol: str | None
    miembro: str | None
    destino: dict = field(default_factory=dict)


def recursos(plan: dict) -> list[Recurso]:
    """Todos los recursos administrados del estado planeado (con módulos hijos)."""
    salida: list[Recurso] = []

    def recorrer(modulo: dict) -> None:
        for r in modulo.get("resources", []):
            if r.get("mode", "managed") == "managed":
                salida.append(Recurso(r["address"], r["type"], r.get("values") or {}))
        for hijo in modulo.get("child_modules", []):
            recorrer(hijo)

    recorrer(plan.get("planned_values", {}).get("root_module", {}))
    return salida


def permisos(rs: list[Recurso]) -> list[Permiso]:
    """Cada par (rol, miembro) de los recursos *_iam_member/_binding/_policy."""
    salida: list[Permiso] = []
    for r in rs:
        if not RE_IAM.search(r.tipo):
            continue
        v = r.valores
        if r.tipo.endswith("_iam_policy"):
            try:
                politica = json.loads(v.get("policy_data") or "{}")
            except json.JSONDecodeError:
                politica = {}
            for b in politica.get("bindings", []):
                for m in b.get("members", []):
                    salida.append(Permiso(r.direccion, r.tipo, b.get("role"), m, v))
            if v.get("policy_data") is None:
                salida.append(Permiso(r.direccion, r.tipo, None, None, v))
            continue
        miembros = v.get("members") if r.tipo.endswith("_iam_binding") else [v.get("member")]
        for m in miembros or [None]:
            salida.append(Permiso(r.direccion, r.tipo, v.get("role"), m, v))
    return salida


def es_publico(valores: dict) -> bool:
    return str((valores.get("labels") or {}).get("publico", "")).lower() == "true"


def servicios(rs: list[Recurso]) -> dict[str, dict]:
    """Servicios de Cloud Run por nombre."""
    return {r.valores.get("name"): r.valores for r in rs if r.tipo in TIPOS_RUN and r.valores.get("name")}


def cuentas_ejecucion(rs: list[Recurso]) -> set[str]:
    cuentas: set[str] = set()
    for r in rs:
        if r.tipo == "google_cloud_run_v2_service":
            for t in r.valores.get("template") or []:
                if t.get("service_account"):
                    cuentas.add(f"serviceAccount:{t['service_account']}")
        elif r.tipo == "google_cloud_run_service":
            for t in r.valores.get("template") or []:
                for s in t.get("spec") or []:
                    if s.get("service_account_name"):
                        cuentas.add(f"serviceAccount:{s['service_account_name']}")
    return cuentas


def es_ejecucion(miembro: str, cuentas: set[str]) -> bool:
    return miembro in cuentas or bool(RE_SA_EJECUCION.match(miembro))


def chequear(plan: dict) -> tuple[list[str], list[str]]:
    """Devuelve (errores, avisos)."""
    rs = recursos(plan)
    svcs = servicios(rs)
    cuentas = cuentas_ejecucion(rs)
    errores: list[str] = []
    avisos: list[str] = []

    # Regla 1b: ingress abierto o IAM apagado solo en servicios públicos.
    for r in rs:
        if r.tipo == "google_cloud_run_v2_service" and not es_publico(r.valores):
            if r.valores.get("ingress") in (None, "INGRESS_TRAFFIC_ALL"):
                errores.append(f"{r.direccion}: ingress abierto en un servicio no público (publico = false).")
            if r.valores.get("invoker_iam_disabled"):
                errores.append(f"{r.direccion}: invoker_iam_disabled en un servicio no público.")
        elif r.tipo == "google_cloud_run_service" and not es_publico(r.valores):
            for meta in r.valores.get("metadata") or []:
                if (meta.get("annotations") or {}).get("run.googleapis.com/ingress", "all") == "all":
                    errores.append(f"{r.direccion}: ingress abierto en un servicio no público.")

    for p in permisos(rs):
        if p.rol is None or p.miembro is None:
            avisos.append(f"{p.direccion}: rol o miembro desconocido en el plan; no se pudo revisar.")
            continue

        # Regla 3: comodines.
        if "*" in p.rol:
            errores.append(f"{p.direccion}: comodín en el rol {p.rol!r}.")
        if RE_POOL_ENTERO.match(p.miembro):
            errores.append(f"{p.direccion}: {p.miembro!r} abre el pool entero; limítalo a un repo (attribute.repository/<org>/<repo>).")
        elif "*" in p.miembro:
            errores.append(f"{p.direccion}: comodín en el miembro {p.miembro!r}.")

        # Regla 1: acceso público.
        if p.miembro in PUBLICOS:
            servicio = svcs.get(p.destino.get("name") or p.destino.get("service"))
            es_run = p.tipo.startswith(("google_cloud_run_v2_service_iam", "google_cloud_run_service_iam"))
            if not (es_run and servicio is not None and es_publico(servicio)):
                errores.append(f"{p.direccion}: {p.miembro} en un recurso que no es un servicio público.")

        # Regla 2: roles primitivos y admin.
        if p.rol in PRIMITIVOS:
            errores.append(f"{p.direccion}: rol primitivo {p.rol} para {p.miembro}.")
        elif es_ejecucion(p.miembro, cuentas):
            if "admin" in p.rol.lower():
                errores.append(f"{p.direccion}: rol de admin {p.rol} para la cuenta de ejecución {p.miembro}.")
            elif p.rol in ESCALADA and p.tipo.startswith(("google_project_iam", "google_folder_iam", "google_organization_iam")):
                errores.append(f"{p.direccion}: {p.rol} de proyecto para la cuenta de ejecución {p.miembro} (puede hacerse pasar por otras cuentas).")

    return errores, avisos


def nombre_micro(miembro: str) -> str:
    m = RE_SA_EJECUCION.match(miembro)
    if m:
        return m.group(1)
    return miembro.split(":", 1)[-1].split("@", 1)[0]


def nodo(nombre: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", nombre)


def mapa(plan: dict) -> str:
    """Diagrama mermaid: quién llama a quién, y quién publica o consume cada tema."""
    rs = recursos(plan)
    svcs = servicios(rs)
    lineas = ["```mermaid", "flowchart LR"]
    for nombre, v in sorted(svcs.items()):
        etiqueta = f"{nombre} (público)" if es_publico(v) else nombre
        lineas.append(f'  {nodo(nombre)}["{etiqueta}"]')
    if any(es_publico(v) for v in svcs.values()):
        lineas.append('  internet(("internet"))')
        for nombre, v in sorted(svcs.items()):
            if es_publico(v):
                lineas.append(f"  internet --> {nodo(nombre)}")

    flechas: set[str] = set()
    suscripciones = {r.valores.get("name"): r.valores.get("topic", "") for r in rs if r.tipo == "google_pubsub_subscription"}
    for p in permisos(rs):
        if not p.miembro or not p.rol:
            continue
        quien = nodo(nombre_micro(p.miembro))
        if p.rol == "roles/run.invoker" and p.tipo.startswith(("google_cloud_run_v2_service_iam", "google_cloud_run_service_iam")):
            destino = p.destino.get("name") or p.destino.get("service")
            if destino:
                flechas.add(f"  {quien} -->|llama| {nodo(destino)}")
        elif p.rol == "roles/pubsub.publisher" and p.tipo == "google_pubsub_topic_iam_member":
            tema = str(p.destino.get("topic", "")).rsplit("/", 1)[-1]
            flechas.add(f'  {quien} -.->|publica| t_{nodo(tema)}[/"{tema}"/]')
        elif p.rol == "roles/pubsub.subscriber" and p.tipo == "google_pubsub_subscription_iam_member":
            sub = str(p.destino.get("subscription", "")).rsplit("/", 1)[-1]
            tema = str(suscripciones.get(sub, sub)).rsplit("/", 1)[-1]
            flechas.add(f'  t_{nodo(tema)}[/"{tema}"/] -.->|consume| {quien}')
    lineas += sorted(flechas)
    lineas.append("```")
    return "\n".join(lineas) + "\n"


def main(argv: list[str]) -> int:
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8", errors="replace")
    if len(argv) != 3 or argv[1] not in ("chequear", "mapa"):
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[2], encoding="utf-8") as f:
        plan = json.load(f)
    if argv[1] == "mapa":
        sys.stdout.write(mapa(plan))
        return 0
    errores, avisos = chequear(plan)
    for a in avisos:
        print(f"aviso: {a}", file=sys.stderr)
    for e in errores:
        print(f"error: {e}", file=sys.stderr)
    if errores:
        print(f"\n{len(errores)} permiso(s) fuera de las reglas (docs/19).", file=sys.stderr)
        return 1
    print("Permisos dentro de las reglas.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
