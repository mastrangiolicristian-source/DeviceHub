"""Moduli opzionali per cliente: tachigrafo, ESG e SOC.

Copre il ciclo completo: default spento, richiesta del cliente, attivazione
dell'amministratore, audit, sblocco delle rotte del modulo e 403 per chi non
puo' attivare i moduli da solo.
"""

from __future__ import annotations

import sqlite3
from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.profiles import DeviceProfile
from devicehub.store import (
    TelemetryStore,
    create_module_request,
    get_tenant_modules,
    init_module_tables,
    list_module_requests,
    set_module_request_status,
    set_tenant_modules,
)

OFF = {"tachigrafo": False, "esg": False, "soc": False}


def test_tenant_modules_lifecycle():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    init_module_tables(conn)

    # 1. Default: tutti i moduli opzionali sono disattivi
    initial = get_tenant_modules(conn, "ClienteAlpha")
    assert initial == {"tachigrafo": False, "esg": False, "soc": False}

    # 2. Il cliente invia una richiesta per tachigrafo ed esg
    req = create_module_request(
        conn,
        tenant="ClienteAlpha",
        requested_by="admin_alpha",
        requested_modules=["tachigrafo", "esg", "modulo_inesistente"],
        notes="Richiesta attivazione da contratto",
    )
    assert req["modules"] == ["tachigrafo", "esg"]
    assert req["status"] == "pending"

    requests = list_module_requests(conn, tenant="ClienteAlpha")
    assert len(requests) == 1
    assert requests[0]["notes"] == "Richiesta attivazione da contratto"

    # La richiesta non attiva niente da sola.
    assert get_tenant_modules(conn, "ClienteAlpha") == OFF

    # 3. L'amministratore della piattaforma spunta solo esg e soc
    updated = set_tenant_modules(
        conn,
        tenant="ClienteAlpha",
        modules={"esg": True, "soc": True},
        updated_by="superadmin",
    )
    assert updated == {"tachigrafo": False, "esg": True, "soc": True}

    # 4. Disattivazione successiva di un modulo
    updated_after = set_tenant_modules(
        conn,
        tenant="ClienteAlpha",
        modules={"soc": False},
        updated_by="superadmin",
    )
    assert updated_after == {"tachigrafo": False, "esg": True, "soc": False}

    # Lo stato di una richiesta si chiude senza toccare i moduli.
    assert set_module_request_status(conn, req["id"], "approved") is True
    assert list_module_requests(conn, status="pending") == []
    assert list_module_requests(conn, tenant="AltroCliente") == []


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "modules.db"),
        session_secret="k",
        environment="demo",
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    return TestClient(create_app(settings, store)), store


def seed(store) -> None:
    store.create_user("admin", "password-admin-1", "admin")
    tenant = store.ensure_tenant("ClienteAlpha")
    store.create_user("alfa", "password-alfa-1", "manager", tenant_id=tenant)
    store.create_user("beta", "password-beta-1", "viewer")


def login(client: TestClient, username: str, password: str) -> None:
    response = client.post(
        "/auth/login", json={"username": username, "password": password}
    )
    assert response.status_code == 200


def test_module_flow_through_api(tmp_path):
    client, store = build(tmp_path)
    seed(store)
    admin = TestClient(client.app)
    alfa = TestClient(client.app)
    login(admin, "admin", "password-admin-1")
    login(alfa, "alfa", "password-alfa-1")

    # 1. Modulo spento: la rotta del modulo risponde 403.
    blocked = alfa.get("/esg")
    assert blocked.status_code == 403
    assert "non attivo" in blocked.json()["detail"]

    mine = alfa.get("/my/modules").json()
    assert mine["tenant"] == "ClienteAlpha"
    assert mine["modules"] == OFF
    assert mine["requests"] == []

    # 2. Il cliente puo' solo chiedere: la richiesta nasce pending.
    requested = alfa.post(
        "/my/modules/request",
        json={"modules": ["tachigrafo", "esg", "boh"], "notes": "Da contratto"},
    )
    assert requested.status_code == 201
    body = requested.json()
    assert body["modules"] == ["tachigrafo", "esg"]
    assert body["status"] == "pending"
    assert body["requested_by"] == "alfa"

    # Il modulo resta spento finche' l'amministratore non lo attiva.
    mine = alfa.get("/my/modules").json()
    assert mine["modules"] == OFF
    assert len(mine["requests"]) == 1
    assert alfa.get("/esg").status_code == 403

    # 3. L'amministratore vede le richieste e attiva solo ESG.
    listed = admin.get("/admin/module-requests").json()
    assert listed["count"] == 1
    assert listed["requests"][0]["notes"] == "Da contratto"
    assert listed["requests"][0]["tenant"] == "ClienteAlpha"

    state = admin.get("/admin/tenants/ClienteAlpha/modules").json()
    assert state["tenant"] == "ClienteAlpha"
    assert state["modules"] == OFF

    saved = admin.put(
        "/admin/tenants/ClienteAlpha/modules",
        json={"modules": {"esg": True}},
    )
    assert saved.status_code == 200
    assert saved.json()["modules"] == {"tachigrafo": False, "esg": True, "soc": False}

    # L'attivazione finisce nell'audit amministrativo.
    actions = admin.get("/audit/admin").json()["actions"]
    assert actions[0]["action"] == "tenant_modules"
    assert actions[0]["actor"] == "admin"
    assert actions[0]["target"] == "ClienteAlpha"
    assert "esg=on" in actions[0]["detail"]

    # 4. La rotta del modulo si sblocca solo per il cliente abilitato.
    assert alfa.get("/esg").status_code == 200
    assert alfa.get("/esg/snapshots").status_code == 200
    assert alfa.get("/my/modules").json()["modules"]["esg"] is True

    # L'id numerico del cliente e' accettato come riferimento.
    tenant_id = store.tenants()[0]["id"]
    by_id = admin.get(f"/admin/tenants/{tenant_id}/modules").json()
    assert by_id["tenant"] == "ClienteAlpha"

    # 5. Disattivazione: il modulo torna a rispondere 403.
    turned_off = admin.put(
        "/admin/tenants/ClienteAlpha/modules",
        json={"modules": {"esg": False}},
    )
    assert turned_off.json()["modules"] == OFF
    assert alfa.get("/esg").status_code == 403


def test_module_admin_endpoints_are_admin_only(tmp_path):
    client, store = build(tmp_path)
    seed(store)
    admin = TestClient(client.app)
    alfa = TestClient(client.app)
    beta = TestClient(client.app)
    login(admin, "admin", "password-admin-1")
    login(alfa, "alfa", "password-alfa-1")
    login(beta, "beta", "password-beta-1")

    assert alfa.get("/admin/tenants/ClienteAlpha/modules").status_code == 403
    assert alfa.put(
        "/admin/tenants/ClienteAlpha/modules", json={"modules": {"soc": True}}
    ).status_code == 403
    assert alfa.get("/admin/module-requests").status_code == 403

    # Nessun cliente associato: nessuna richiesta possibile.
    assert beta.get("/my/modules").json()["tenant"] is None
    assert beta.post(
        "/my/modules/request", json={"modules": ["esg"]}
    ).status_code == 400
    assert beta.get("/esg").status_code == 403

    # Cliente inesistente e valori non validi.
    assert admin.get("/admin/tenants/Nonexistent/modules").status_code == 404
    assert admin.put(
        "/admin/tenants/ClienteAlpha/modules", json={"modules": {"boh": True}}
    ).status_code == 422
    assert admin.put(
        "/admin/tenants/ClienteAlpha/modules", json={"modules": {"esg": "si"}}
    ).status_code == 422
    assert admin.put(
        "/admin/tenants/ClienteAlpha/modules", json={"modules": {}}
    ).status_code == 422

    assert alfa.post("/my/modules/request", json={"modules": []}).status_code == 422
    assert alfa.post(
        "/my/modules/request", json={"modules": ["sconosciuto"]}
    ).status_code == 422
    assert alfa.post("/my/modules/request", json={}).status_code == 422

    # Anche una richiesta ripetuta non attiva il modulo, ma non si accoda due volte.
    assert alfa.post(
        "/my/modules/request", json={"modules": ["soc"]}
    ).status_code == 201
    duplicate = alfa.post("/my/modules/request", json={"modules": ["soc"]})
    assert duplicate.status_code == 409
    assert "attesa" in duplicate.json()["detail"]
    assert admin.get("/admin/module-requests?status=pending").json()["count"] == 1
    assert store.tenant_modules("ClienteAlpha") == OFF

    # La decisione su una richiesta e' riservata all'amministratore.
    request_id = admin.get("/admin/module-requests").json()["requests"][0]["id"]
    assert alfa.post(
        f"/admin/module-requests/{request_id}/decision",
        json={"status": "approved"},
    ).status_code == 403
    assert alfa.get("/admin/module-requests").status_code == 403


def test_module_request_decision(tmp_path):
    client, store = build(tmp_path)
    seed(store)
    admin = TestClient(client.app)
    alfa = TestClient(client.app)
    login(admin, "admin", "password-admin-1")
    login(alfa, "alfa", "password-alfa-1")

    requested = alfa.post(
        "/my/modules/request",
        json={"modules": ["tachigrafo", "soc"], "notes": "serve il tachigrafo"},
    ).json()
    # ESG attivato a mano: l'approvazione deve aggiungere solo i moduli richiesti.
    admin.put(
        "/admin/tenants/ClienteAlpha/modules",
        json={"modules": {"esg": True}},
    )

    approved = admin.post(
        f"/admin/module-requests/{requested['id']}/decision",
        json={"status": "approved"},
    )
    assert approved.status_code == 200
    body = approved.json()
    assert body["request"]["status"] == "approved"
    assert body["modules"] == {"tachigrafo": True, "esg": True, "soc": True}
    assert store.tenant_modules("ClienteAlpha")["tachigrafo"] is True
    assert alfa.get("/my/modules").json()["modules"]["soc"] is True

    actions = admin.get("/audit/admin").json()["actions"]
    assert actions[0]["action"] == "module_request_approved"
    assert actions[0]["actor"] == "admin"
    assert actions[0]["target"] == "ClienteAlpha"
    assert f"id={requested['id']}" in actions[0]["detail"]

    # Una richiesta gia' chiusa non si decide di nuovo.
    again = admin.post(
        f"/admin/module-requests/{requested['id']}/decision",
        json={"status": "rejected"},
    )
    assert again.status_code == 409

    # Un modulo attivo non si richiede piu'.
    active = alfa.post("/my/modules/request", json={"modules": ["soc"]})
    assert active.status_code == 409
    assert "gia' attivi" in active.json()["detail"]

    # Rifiuto: la richiesta si chiude e i moduli restano spenti.
    admin.put(
        "/admin/tenants/ClienteAlpha/modules", json={"modules": {"soc": False}}
    )
    second = alfa.post("/my/modules/request", json={"modules": ["soc"]})
    assert second.status_code == 201
    rejected = admin.post(
        f"/admin/module-requests/{second.json()['id']}/decision",
        json={"status": "rejected"},
    )
    assert rejected.status_code == 200
    assert rejected.json()["request"]["status"] == "rejected"
    assert rejected.json()["modules"]["soc"] is False
    assert alfa.get("/my/modules").json()["modules"]["soc"] is False
    assert admin.get("/audit/admin").json()["actions"][0]["action"] == (
        "module_request_rejected"
    )

    # Dopo un rifiuto il cliente puo' richiedere di nuovo lo stesso modulo.
    assert alfa.post(
        "/my/modules/request", json={"modules": ["soc"]}
    ).status_code == 201

    # Validazione della decisione.
    assert admin.post(
        "/admin/module-requests/999/decision", json={"status": "approved"}
    ).status_code == 404
    assert admin.post(
        "/admin/module-requests/1/decision", json={"status": "boh"}
    ).status_code == 422


def test_module_request_duplicates(tmp_path):
    client, store = build(tmp_path)
    seed(store)
    admin = TestClient(client.app)
    alfa = TestClient(client.app)
    login(admin, "admin", "password-admin-1")
    login(alfa, "alfa", "password-alfa-1")

    assert alfa.post(
        "/my/modules/request", json={"modules": ["tachigrafo"]}
    ).status_code == 201

    # Un modulo gia' in attesa non si accoda una seconda volta.
    overlap = alfa.post(
        "/my/modules/request", json={"modules": ["tachigrafo", "soc"]}
    )
    assert overlap.status_code == 409
    assert "Tachigrafo" in overlap.json()["detail"]

    # Un modulo diverso invece si puo' chiedere.
    assert alfa.post(
        "/my/modules/request", json={"modules": ["soc"]}
    ).status_code == 201

    # Le richieste rifiutate non bloccano una nuova richiesta.
    pending = admin.get("/admin/module-requests?status=pending").json()["requests"]
    assert len(pending) == 2
    for item in pending:
        if "tachigrafo" in item["modules"]:
            assert admin.post(
                f"/admin/module-requests/{item['id']}/decision",
                json={"status": "rejected"},
            ).status_code == 200
    assert alfa.post(
        "/my/modules/request", json={"modules": ["tachigrafo"]}
    ).status_code == 201
