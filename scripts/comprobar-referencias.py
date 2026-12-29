#!/usr/bin/env python3
"""Comprueba que las referencias del catálogo de patrones sigan vivas.

Lee las tablas «## Referencias» de docs/patrones/**/*.md (docs/18; también las
familias en subcarpetas, como docs/patrones/redes/) y pide cada
enlace. Una referencia que ya no carga, o que redirige a otro dominio (el sitio
se vendió, cerró o se volvió otra cosa), sale como candidata a caducar: la
rutina mensual (docs/18 §6) la revisa a mano y la cambia en su PR.

  python scripts/comprobar-referencias.py              # todas las fichas
  python scripts/comprobar-referencias.py hero.md      # sólo esas
  python scripts/comprobar-referencias.py redes/reel-de-producto.md
  python scripts/comprobar-referencias.py --sin-red    # sólo el formato de las fichas

Exit 0 = todas cargan (y el formato está bien), 1 = alguna no, 2 = error de uso.
Sólo stdlib.
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

RAIZ = Path(__file__).resolve().parent.parent
PATRONES = RAIZ / "docs" / "patrones"
# Una fila de la tabla de referencias: | [Nombre](https://...) | nivel | ... | AAAA-MM-DD |
RE_FILA = re.compile(r"^\|\s*\[([^\]]+)\]\((https?://[^)\s]+)\)\s*\|(.*)\|\s*$")
RE_FECHA = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
NIVELES = {"sobrio", "cálido", "expresivo"}
AGENTE = "Mozilla/5.0 (compatible; dev-plantillas-referencias/1.0)"


def referencias(ficha: Path) -> tuple[list[dict], list[str]]:
    """Referencias de la sección «## Referencias» y los problemas de formato."""
    texto = ficha.read_text(encoding="utf-8")
    m = re.search(r"^## Referencias[^\n]*\n(.*?)(?=^## |\Z)", texto, re.M | re.S)
    if not m:
        return [], ["sin sección «## Referencias»"]
    refs, problemas = [], []
    for linea in m.group(1).splitlines():
        f = RE_FILA.match(linea.strip())
        if not f:
            continue
        celdas = [c.strip() for c in f.group(3).split("|")]
        ref = {"nombre": f.group(1), "url": f.group(2), "nivel": celdas[0] if celdas else ""}
        if ref["nivel"] not in NIVELES:
            problemas.append(f"{ref['nombre']}: nivel «{ref['nivel']}» (sobrio, cálido o expresivo)")
        if not RE_FECHA.search(celdas[-1] if celdas else ""):
            problemas.append(f"{ref['nombre']}: sin fecha de verificación AAAA-MM-DD en la última columna")
        refs.append(ref)
    if not 3 <= len(refs) <= 5:
        problemas.append(f"tiene {len(refs)} referencias (de 3 a 5)")
    return refs, problemas


def dominio(url: str) -> str:
    host = urlparse(url).hostname or ""
    return host.removeprefix("www.")


def es_404(url: str) -> bool:
    ruta = urlparse(url).path.rstrip("/")
    return ruta.endswith("/404") or "no-existe" in ruta


def pedir(url: str) -> str | None:
    """None si carga en el mismo dominio; si no, el motivo."""
    req = urllib.request.Request(url, headers={"User-Agent": AGENTE, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            final = r.geturl()
    except urllib.error.HTTPError as e:
        # Las referencias de una página 404 (ficha de estados vacíos) se piden
        # a propósito en una ruta que no existe: ahí el 404 es lo esperado.
        if e.code == 404 and es_404(url):
            return None
        # Algunos sitios rechazan clientes que no son navegador (403, 429): no es que hayan caducado.
        if e.code in (401, 403, 429):
            return None
        return f"HTTP {e.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return f"no responde ({getattr(e, 'reason', e)})"
    if es_404(url):
        return "la página 404 de referencia ya no responde 404"
    if dominio(final) != dominio(url) and not dominio(final).endswith("." + dominio(url)):
        return f"redirige a otro dominio: {final}"
    return None


def nombre(ficha: Path) -> str:
    """Ruta de la ficha dentro de docs/patrones (redes/reel-de-producto.md)."""
    try:
        return ficha.resolve().relative_to(PATRONES).as_posix()
    except ValueError:
        return ficha.name


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("fichas", nargs="*", help="fichas de docs/patrones (por defecto, todas)")
    ap.add_argument("--sin-red", action="store_true", help="sólo revisa el formato de las fichas")
    args = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    fichas = [PATRONES / f for f in args.fichas] or sorted(
        p for p in PATRONES.rglob("*.md") if p.name != "README.md"
    )
    if not fichas:
        print(f"comprobar-referencias: no hay fichas en {PATRONES}", file=sys.stderr)
        return 2
    fallos = 0
    todas: list[tuple[Path, dict]] = []
    for ficha in fichas:
        if not ficha.is_file():
            print(f"comprobar-referencias: no existe {ficha}", file=sys.stderr)
            return 2
        refs, problemas = referencias(ficha)
        for p in problemas:
            print(f"formato: {nombre(ficha)}: {p}")
            fallos += 1
        todas += [(ficha, r) for r in refs]
    if not args.sin_red:
        with ThreadPoolExecutor(max_workers=8) as ex:
            for (ficha, r), motivo in zip(todas, ex.map(lambda fr: pedir(fr[1]["url"]), todas)):
                if motivo:
                    print(f"caducada?: {nombre(ficha)}: {r['nombre']} ({r['url']}): {motivo}")
                    fallos += 1
    print(f"RESULT {'OK' if not fallos else 'FAIL'} {len(todas)} referencias en {len(fichas)} fichas · {fallos} problemas")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
