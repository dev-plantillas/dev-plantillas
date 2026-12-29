"""Pruebas del chequeo de permisos: casos que pasan y casos que fallan.

  python3 -m unittest discover -s scripts -p 'test_*.py'
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import permisos  # noqa: E402

PROYECTO = "demo-dev"


def sa(nombre: str) -> str:
    return f"{nombre}@{PROYECTO}.iam.gserviceaccount.com"


def servicio(nombre: str, publico: bool = False, **extra) -> dict:
    valores = {
        "name": nombre,
        "labels": {"publico": "true" if publico else "false"},
        "ingress": "INGRESS_TRAFFIC_ALL" if publico else "INGRESS_TRAFFIC_INTERNAL_ONLY",
        "invoker_iam_disabled": publico,
        "template": [{"service_account": sa(f"{nombre}-sa")}],
    }
    valores.update(extra)
    return {"address": f"module.{nombre}.google_cloud_run_v2_service.servicio", "mode": "managed",
            "type": "google_cloud_run_v2_service", "values": valores}


def iam(tipo: str, rol: str, miembro: str, direccion: str = "", **destino) -> dict:
    return {"address": direccion or f"{tipo}.x", "mode": "managed", "type": tipo,
            "values": {"role": rol, "member": miembro, **destino}}


def invocador(servicio_: str, quien: str) -> dict:
    return iam("google_cloud_run_v2_service_iam_member", "roles/run.invoker",
               f"serviceAccount:{sa(quien + '-sa')}", f"module.{servicio_}.invocador[{quien}]", name=servicio_)


def plan(*recursos: dict, hijos: bool = True) -> dict:
    if hijos:
        return {"planned_values": {"root_module": {"child_modules": [{"resources": list(recursos)}]}}}
    return {"planned_values": {"root_module": {"resources": list(recursos)}}}


def plan_valido() -> dict:
    return plan(
        servicio("api-gateway", publico=True),
        servicio("pagos"),
        servicio("facturacion"),
        invocador("pagos", "api-gateway"),
        invocador("pagos", "facturacion"),
        iam("google_project_iam_member", "roles/logging.logWriter", f"serviceAccount:{sa('pagos-sa')}", project=PROYECTO),
        iam("google_project_iam_member", "roles/cloudsql.client", f"serviceAccount:{sa('pagos-sa')}", project=PROYECTO),
        iam("google_project_iam_member", "roles/cloudbuild.builds.editor", f"serviceAccount:{sa('pagos-ci')}", project=PROYECTO),
        iam("google_secret_manager_secret_iam_member", "roles/secretmanager.secretAccessor",
            f"serviceAccount:{sa('pagos-sa')}", secret_id="pagos-proveedor-key"),
        iam("google_service_account_iam_member", "roles/iam.workloadIdentityUser",
            "principalSet://iam.googleapis.com/projects/1/locations/global/workloadIdentityPools/ci-pool/attribute.repository/mi-org/pagos",
            service_account_id=f"projects/{PROYECTO}/serviceAccounts/{sa('pagos-ci')}"),
        iam("google_service_account_iam_member", "roles/iam.serviceAccountUser",
            f"serviceAccount:{sa('pagos-ci')}", service_account_id=f"projects/{PROYECTO}/serviceAccounts/{sa('pagos-sa')}"),
        iam("google_pubsub_topic_iam_member", "roles/pubsub.publisher", f"serviceAccount:{sa('pagos-sa')}", topic="pagos-confirmados"),
        {"address": "module.facturacion.google_pubsub_subscription.suscripcion[\"pagos-confirmados\"]", "mode": "managed",
         "type": "google_pubsub_subscription",
         "values": {"name": "facturacion-pagos-confirmados", "topic": f"projects/{PROYECTO}/topics/pagos-confirmados"}},
        iam("google_pubsub_subscription_iam_member", "roles/pubsub.subscriber", f"serviceAccount:{sa('facturacion-sa')}",
            subscription="facturacion-pagos-confirmados"),
    )


class Pasan(unittest.TestCase):
    def test_plan_valido(self):
        errores, avisos = permisos.chequear(plan_valido())
        self.assertEqual(errores, [])
        self.assertEqual(avisos, [])

    def test_plan_vacio(self):
        self.assertEqual(permisos.chequear({}), ([], []))

    def test_allusers_en_servicio_publico(self):
        p = plan(servicio("api-gateway", publico=True),
                 iam("google_cloud_run_v2_service_iam_member", "roles/run.invoker", "allUsers", name="api-gateway"))
        self.assertEqual(permisos.chequear(p)[0], [])

    def test_admin_para_cuenta_que_no_es_de_ejecucion(self):
        # La cuenta que aplica (preparación inicial) sí tiene roles de admin.
        p = plan(iam("google_project_iam_member", "roles/run.admin", f"serviceAccount:{sa('infra-apply')}"))
        self.assertEqual(permisos.chequear(p)[0], [])

    def test_recursos_en_la_raiz(self):
        p = plan(servicio("pagos"), invocador("pagos", "api-gateway"), hijos=False)
        self.assertEqual(permisos.chequear(p)[0], [])


class Fallan(unittest.TestCase):
    def assertFalla(self, p: dict, texto: str):
        errores, _ = permisos.chequear(p)
        self.assertTrue(any(texto in e for e in errores), f"se esperaba {texto!r} en {errores}")

    def test_allusers_en_servicio_no_publico(self):
        p = plan(servicio("pagos"),
                 iam("google_cloud_run_v2_service_iam_member", "roles/run.invoker", "allUsers", name="pagos"))
        self.assertFalla(p, "allUsers en un recurso que no es un servicio público")

    def test_allauthenticatedusers_en_servicio_no_publico(self):
        p = plan(servicio("pagos"),
                 iam("google_cloud_run_v2_service_iam_binding", "roles/run.invoker", "", name="pagos"))
        p["planned_values"]["root_module"]["child_modules"][0]["resources"][1]["values"]["members"] = [
            "allAuthenticatedUsers"]
        self.assertFalla(p, "allAuthenticatedUsers en un recurso que no es un servicio público")

    def test_allusers_en_otro_recurso(self):
        p = plan(iam("google_storage_bucket_iam_member", "roles/storage.objectViewer", "allUsers", bucket="b"))
        self.assertFalla(p, "allUsers")

    def test_allusers_en_politica_completa(self):
        politica = json.dumps({"bindings": [{"role": "roles/run.invoker", "members": ["allUsers"]}]})
        p = plan(servicio("pagos"), {"address": "google_cloud_run_v2_service_iam_policy.p", "mode": "managed",
                                     "type": "google_cloud_run_v2_service_iam_policy",
                                     "values": {"name": "pagos", "policy_data": politica}})
        self.assertFalla(p, "allUsers")

    def test_ingress_abierto_en_servicio_no_publico(self):
        p = plan(servicio("pagos", ingress="INGRESS_TRAFFIC_ALL"))
        self.assertFalla(p, "ingress abierto")

    def test_iam_apagado_en_servicio_no_publico(self):
        p = plan(servicio("pagos", invoker_iam_disabled=True))
        self.assertFalla(p, "invoker_iam_disabled")

    def test_rol_owner(self):
        self.assertFalla(plan(iam("google_project_iam_member", "roles/owner", "user:alguien@ejemplo.com")), "rol primitivo")

    def test_rol_editor_a_cuenta_de_ejecucion(self):
        self.assertFalla(plan(iam("google_project_iam_member", "roles/editor", f"serviceAccount:{sa('pagos-sa')}")),
                         "rol primitivo")

    def test_rol_viewer(self):
        self.assertFalla(plan(iam("google_project_iam_member", "roles/viewer", f"serviceAccount:{sa('x-ci')}")),
                         "rol primitivo")

    def test_admin_a_cuenta_de_ejecucion_por_convencion(self):
        self.assertFalla(plan(iam("google_project_iam_member", "roles/storage.admin", f"serviceAccount:{sa('pagos-sa')}")),
                         "rol de admin")

    def test_admin_a_cuenta_que_corre_un_servicio(self):
        p = plan(servicio("pagos", template=[{"service_account": sa("cuenta-propia")}]),
                 iam("google_project_iam_member", "roles/run.admin", f"serviceAccount:{sa('cuenta-propia')}"))
        self.assertFalla(p, "rol de admin")

    def test_admin_con_mayusculas(self):
        self.assertFalla(plan(iam("google_project_iam_member", "roles/iam.serviceAccountAdmin",
                                  f"serviceAccount:{sa('pagos-sa')}")), "rol de admin")

    def test_token_creator_de_proyecto_a_cuenta_de_ejecucion(self):
        self.assertFalla(plan(iam("google_project_iam_member", "roles/iam.serviceAccountTokenCreator",
                                  f"serviceAccount:{sa('pagos-sa')}")), "puede hacerse pasar")

    def test_comodin_en_rol(self):
        self.assertFalla(plan(iam("google_project_iam_member", "roles/run.*", f"serviceAccount:{sa('x-ci')}")), "comodín en el rol")

    def test_comodin_en_miembro(self):
        self.assertFalla(plan(iam("google_project_iam_member", "roles/logging.logWriter",
                                  f"serviceAccount:*@{PROYECTO}.iam.gserviceaccount.com")), "comodín en el miembro")

    def test_pool_entero(self):
        self.assertFalla(plan(iam("google_service_account_iam_member", "roles/iam.workloadIdentityUser",
                                  "principalSet://iam.googleapis.com/projects/1/locations/global/workloadIdentityPools/ci-pool/*",
                                  service_account_id="x")), "abre el pool entero")

    def test_cloud_run_v1_ingress_abierto(self):
        p = plan({"address": "google_cloud_run_service.viejo", "mode": "managed", "type": "google_cloud_run_service",
                  "values": {"name": "viejo", "metadata": [{"annotations": {}}], "template": []}})
        self.assertFalla(p, "ingress abierto")


class Avisos(unittest.TestCase):
    def test_miembro_desconocido(self):
        errores, avisos = permisos.chequear(plan(iam("google_project_iam_member", "roles/logging.logWriter", None)))
        self.assertEqual(errores, [])
        self.assertEqual(len(avisos), 1)


class Mapa(unittest.TestCase):
    def test_llamadas_y_temas(self):
        texto = permisos.mapa(plan_valido())
        self.assertIn("flowchart LR", texto)
        self.assertIn("internet --> api_gateway", texto)
        self.assertIn("api_gateway -->|llama| pagos", texto)
        self.assertIn("facturacion -->|llama| pagos", texto)
        self.assertIn('pagos -.->|publica| t_pagos_confirmados[/"pagos-confirmados"/]', texto)
        self.assertIn('t_pagos_confirmados[/"pagos-confirmados"/] -.->|consume| facturacion', texto)

    def test_sin_servicios(self):
        self.assertEqual(permisos.mapa({}), "```mermaid\nflowchart LR\n```\n")


if __name__ == "__main__":
    unittest.main()
