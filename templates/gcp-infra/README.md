# Plantilla `gcp-infra`

Plantilla [Copier](https://copier.readthedocs.io/) para el **repo de
infraestructura** de un proyecto de GCP: Terraform u OpenTofu (el mismo
código sirve para los dos), un directorio por ambiente con su propio proyecto y
su estado en GCS, el módulo `micro-cloud-run` (un bloque por micro, con
quién puede llamarlo) y CI en GitHub Actions o GitLab CI: plan en cada PR/MR y
apply solo desde main, en un environment protegido que exige la aprobación de
una persona. Autenticación con Workload Identity Federation, sin llaves JSON.

Guía: `docs/19-infraestructura-como-codigo.md` del repo de plantillas. Este
README y `copier.yml` no se copian al proyecto; el contenido vive en
`template/` (`_subdirectory`).

## Qué genera

```
<repo_name>/
├── ambientes/{dev,qa,prod}/        # main.tf, micros.tf, temas.tf, red.tf, backend.tf (gcs), terraform.tfvars
├── modulos/micro-cloud-run/        # módulo + tests/ (terraform test con proveedor simulado)
├── scripts/permisos.py             # chequeo de permisos y mapa de llamadas (mermaid) sobre el plan
├── scripts/test_permisos.py        # casos que pasan y que fallan
├── preparacion/preparar-proyecto.sh# preparación inicial (bucket, pool WIF, cuentas de infra); la corre una persona
├── .github/workflows/infra.yml | .gitlab-ci.yml (+ base común: gitleaks, título, plantilla de PR/MR)
├── .tflint.hcl, .trivyignore, Makefile
└── AGENTS.md, CLAUDE.md, .claude/settings.json (apply/destroy/import/state denegados), .copier-answers.yml
```

## Generar

```bash
copier copy --defaults \
  --data ci_provider=github --data org=mi-org --data herramienta=opentofu \
  --data proyecto_dev=mi-app-dev --data proyecto_qa=mi-app-qa --data proyecto_prod=mi-app-prod \
  <origen-de-la-plantilla> ./gcp-infra
cd gcp-infra && make verificar
```

| Pregunta | Default | Notas |
|---|---|---|
| `repo_name` | `gcp-infra` | |
| `ci_provider` | `gitlab` | `github` o `gitlab` |
| `org` | `mi-org` | El pool de WIF solo acepta repos de esta organización o grupo |
| `repo_path` | `<org>/<repo_name>` | Lo usa la cuenta `infra-apply` |
| `herramienta` | `opentofu` | `opentofu` o `terraform`: cambia el CI y el Makefile, no el código |
| `gcp_region` | `us-central1` | |
| `proyecto_dev/qa/prod` | `mi-proyecto-*` | Un proyecto por ambiente (distintos) |
| `pool_wif` | `ci-pool` | |

Las versiones fijas (OpenTofu, Terraform, provider de Google, tflint, trivy)
están en `copier.yml` como valores derivados: se suben ahí.

## Verificar un cambio a la plantilla

```bash
for ci in github gitlab; do
  copier copy --defaults --trust -d ci_provider=$ci templates/gcp-infra /tmp/infra-$ci
  (cd /tmp/infra-$ci && make verificar)
done
```

`make verificar` necesita `tofu` (o `terraform`), `tflint`, Docker (trivy) y
Python 3. El CI de este repo (`templates.yml`, job `gcp-infra`) corre lo mismo
con las dos herramientas.
