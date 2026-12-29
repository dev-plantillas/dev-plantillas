#!/usr/bin/env python3
"""Comprueba el CI de un proyecto generado (lo corre templates.yml).

  python3 scripts/comprobar-ci-generado.py <dir> <gcloud|gcp-infra|gcp-infra-repo>

- Los workflows de GitHub y el .gitlab-ci.yml son YAML válido y no quedó
  Jinja sin renderizar.
- gcp-infra (micro): no hay cloudrun.<env>.yaml; el CI construye como la cuenta
  de despliegue y despliega solo la imagen (gcloud run deploy --image), igual
  que scripts/rollback.sh.
- gcloud (micro en Cloud Run): sigue el deploy con cloudrun.<env>.yaml.
- gcp-infra-repo: el repo de infraestructura tiene plan y un apply en un
  environment (protegido).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

JINJA = re.compile(r"(?<!\$)\{\{|\{%|%\}")


def fallar(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[2] not in ("gcloud", "gcp-infra", "gcp-infra-repo"):
        print(__doc__, file=sys.stderr)
        return 2
    raiz, modo = Path(sys.argv[1]), sys.argv[2]
    ci = sorted((raiz / ".github" / "workflows").glob("*.yml")) + [p for p in [raiz / ".gitlab-ci.yml"] if p.exists()]
    if not ci:
        fallar("no hay CI generado")
    textos = {}
    for p in ci:
        texto = p.read_text(encoding="utf-8")
        try:
            yaml.safe_load(texto)
        except yaml.YAMLError as e:
            fallar(f"{p}: YAML inválido: {e}")
        for n, linea in enumerate(texto.splitlines(), 1):
            if JINJA.search(linea):
                fallar(f"{p}:{n}: Jinja sin renderizar: {linea.strip()}")
        textos[p.name] = texto
    todo = "\n".join(textos.values())
    rollback = raiz / "scripts" / "rollback.sh"

    if modo == "gcp-infra":
        if list(raiz.glob("cloudrun.*.yaml")):
            fallar("con infra=gcp-infra no tiene que haber cloudrun.<env>.yaml")
        for esperado in ("gcloud run deploy", "--service-account=", "--image="):
            if esperado not in todo:
                fallar(f"el CI no tiene {esperado!r}")
        if "services replace" in todo:
            fallar("con infra=gcp-infra el CI no usa gcloud run services replace")
        if not rollback.exists() or "gcloud run deploy" not in rollback.read_text(encoding="utf-8"):
            fallar("scripts/rollback.sh tiene que redesplegar con gcloud run deploy --image")
    elif modo == "gcloud" and (raiz / "cloudrun.qa.yaml").exists():
        if "services replace" not in todo:
            fallar("con infra=gcloud el CI despliega con cloudrun.<env>.yaml (services replace)")
    elif modo == "gcp-infra-repo":
        if not re.search(r"\bplan\b", todo) or not re.search(r"\bapply\b", todo):
            fallar("el CI de gcp-infra tiene que tener plan y apply")
        if "environment" not in todo:
            fallar("el apply tiene que correr en un environment protegido")
    print(f"CI generado OK ({modo}): {', '.join(textos)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
