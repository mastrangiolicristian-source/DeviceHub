"""Moduli opzionali per cliente: tachigrafo, ESG, SOC, video, rifornimenti e
sicurezza, con verticale, pacchetto e mezzi posseduti dall'impresa.

Copre il ciclo completo: default spento, richiesta del cliente, attivazione
dell'amministratore, audit, sblocco delle rotte del modulo, 403 per chi non
puo' attivare i moduli da solo, pre-selezione per verticale e salvataggio
del profilo cliente.
"""

from __future__ import annotations

import re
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
    get_tenant_profile,
    init_module_tables,
    list_module_requests,
    set_module_request_status,
    set_tenant_modules,
)

OFF = {
    "tachigrafo": False,
    "esg": False,
    "soc": False,
    "video": False,
    "rifornimenti": False,
    "sicurezza": False,
    "missioni": False,
}

ALL_MODULES = [
    "tachigrafo",
    "esg",
    "soc",
    "video",
    "rifornimenti",
    "sicurezza",
    "missioni",
]


def test_tenant_modules_lifecycle():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    init_module_tables(conn)

    # 1. Default: tutti i moduli opzionali sono disattivi
    initial = get_tenant_modules(conn, "ClienteAlpha")
    assert initial == OFF

    # 2. Il cliente invia una richiesta per tutti e sei i moduli
    req = create_module_request(
        conn,
        tenant="ClienteAlpha",
        requested_by="admin_alpha",
        requested_modules=ALL_MODULES + ["modulo_inesistente"],
        notes="Richiesta attivazione da contratto",
    )
    assert req["modules"] == ALL_MODULES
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
    assert updated == {**OFF, "esg": True, "soc": True}

    # 4. Disattivazione successiva di un modulo
    updated_after = set_tenant_modules(
        conn,
        tenant="ClienteAlpha",
        modules={"soc": False},
        updated_by="superadmin",
    )
    assert updated_after == {**OFF, "esg": True}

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
    store.create_user("cliente", "password-cliente-1", "viewer", tenant_id=tenant)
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
    cliente = TestClient(client.app)
    login(admin, "admin", "password-admin-1")
    login(alfa, "alfa", "password-alfa-1")
    login(cliente, "cliente", "password-cliente-1")

    # 1. Modulo spento: la rotta del modulo risponde 403.
    blocked = alfa.get("/esg")
    assert blocked.status_code == 403
    assert "non attivo" in blocked.json()["detail"]

    mine = alfa.get("/my/modules").json()
    assert mine["tenant"] == "ClienteAlpha"
    assert mine["modules"] == OFF
    assert mine["requests"] == []

    # 2. Il cliente puo' solo chiedere: la richiesta nasce pending.
    requested = cliente.post(
        "/my/modules/request",
        json={"modules": ["tachigrafo", "esg", "boh"], "notes": "Da contratto"},
    )
    assert requested.status_code == 201
    body = requested.json()
    assert body["modules"] == ["tachigrafo", "esg"]
    assert body["status"] == "pending"
    assert body["requested_by"] == "cliente"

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
    assert saved.json()["modules"] == {**OFF, "esg": True}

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


def test_manager_disabled_sections_hidden_and_blocked(tmp_path):
    """Il Manager non vede le sezioni disattivate e non puo' aprirle via API."""
    client, store = build(tmp_path)
    seed(store)
    admin = TestClient(client.app)
    alfa = TestClient(client.app)
    login(admin, "admin", "password-admin-1")
    login(alfa, "alfa", "password-alfa-1")

    module_tabs = (
        "tab-esg", "tab-soc", "tab-video", "tab-logistics",
        "tab-compliance", "tab-safety", "tab-missions",
    )
    page = alfa.get("/").text
    for tab in module_tabs:
        section = page.split(f'<section id="{tab}"', 1)[1].split(">", 1)[0]
        assert " hidden" in section
        buttons = re.findall(
            rf'<button[^>]*data-tab="{re.escape(tab)}"[^>]*>', page
        )
        assert buttons
        for tag in buttons:
            assert " hidden" in tag or 'style="display:none"' in tag
    # Nessun pannello di modulo disattivo o invito alla richiesta.
    assert "Richiedi attivazione" not in page
    assert "Modulo ESG non attivo" not in page
    assert "Modulo Missioni non attivo" not in page
    # Le schede admin restano nascoste al Manager.
    for tab in ("tab-system", "tab-users"):
        section = page.split(f'<section id="{tab}"', 1)[1].split(">", 1)[0]
        assert " hidden" in section

    # L'amministratore continua a vedere tutte le schede.
    admin_page = admin.get("/").text
    for tab in module_tabs:
        section = admin_page.split(f'<section id="{tab}"', 1)[1].split(">", 1)[0]
        assert " hidden" not in section

    # Accesso diretto alle API dei moduli spenti: sempre 403.
    assert alfa.get("/esg").status_code == 403
    assert alfa.get("/missions").status_code == 403
    assert alfa.get("/safety/checks").status_code == 403
    assert alfa.get("/fuel/report").status_code == 403

    # Attivando ESG e Sicurezza compaiono solo le relative schede.
    saved = admin.put(
        "/admin/tenants/ClienteAlpha/modules",
        json={"modules": {"esg": True, "sicurezza": True}},
    )
    assert saved.status_code == 200
    page = alfa.get("/").text
    for tab in ("tab-esg", "tab-safety"):
        section = page.split(f'<section id="{tab}"', 1)[1].split(">", 1)[0]
        assert " hidden" not in section
    for tab in ("tab-soc", "tab-video", "tab-logistics", "tab-compliance", "tab-missions"):
        section = page.split(f'<section id="{tab}"', 1)[1].split(">", 1)[0]
        assert " hidden" in section
    assert alfa.get("/esg").status_code == 200
    assert alfa.get("/safety/checks").status_code == 200
    assert alfa.get("/missions").status_code == 403
    assert alfa.get("/fuel/report").status_code == 403

    # La navigazione JS rifiuta le schede nascoste e non mostra CTA.
    assert "function tabIsHidden(id)" in page
    assert "function applyModuleVisibility(payload)" in page
    assert "function setTabVisible(id, visible)" in page
    assert "openModulesRequest" not in page


def test_manager_cannot_request_module_activation(tmp_path):
    """Il Manager non puo' creare richieste di attivazione moduli."""
    client, store = build(tmp_path)
    seed(store)
    admin = TestClient(client.app)
    alfa = TestClient(client.app)
    cliente = TestClient(client.app)
    login(admin, "admin", "password-admin-1")
    login(alfa, "alfa", "password-alfa-1")
    login(cliente, "cliente", "password-cliente-1")

    denied = alfa.post(
        "/my/modules/request",
        json={"modules": ["esg", "soc"], "notes": "Richiesta manager"},
    )
    assert denied.status_code == 403
    assert "Manager" in denied.json()["detail"]
    # Anche un corpo non valido resta 403: il ruolo viene controllato prima.
    assert alfa.post("/my/modules/request", json={}).status_code == 403
    assert store.module_requests(tenant="ClienteAlpha") == []
    actions = admin.get("/audit/admin").json()["actions"]
    assert not any(item["action"] == "module_request" for item in actions)

    # I profili cliente/tenant abilitati continuano a poter richiedere.
    allowed = cliente.post(
        "/my/modules/request", json={"modules": ["esg"]}
    )
    assert allowed.status_code == 201
    assert allowed.json()["status"] == "pending"
    assert allowed.json()["requested_by"] == "cliente"
    assert len(store.module_requests(tenant="ClienteAlpha")) == 1


def test_module_admin_endpoints_are_admin_only(tmp_path):
    client, store = build(tmp_path)
    seed(store)
    admin = TestClient(client.app)
    alfa = TestClient(client.app)
    cliente = TestClient(client.app)
    beta = TestClient(client.app)
    login(admin, "admin", "password-admin-1")
    login(alfa, "alfa", "password-alfa-1")
    login(cliente, "cliente", "password-cliente-1")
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

    assert alfa.post(
        "/my/modules/request", json={"modules": ["soc"]}
    ).status_code == 403
    assert cliente.post("/my/modules/request", json={"modules": []}).status_code == 422
    assert cliente.post(
        "/my/modules/request", json={"modules": ["sconosciuto"]}
    ).status_code == 422
    assert cliente.post("/my/modules/request", json={}).status_code == 422

    # Anche una richiesta ripetuta non attiva il modulo, ma non si accoda due volte.
    assert cliente.post(
        "/my/modules/request", json={"modules": ["soc"]}
    ).status_code == 201
    duplicate = cliente.post("/my/modules/request", json={"modules": ["soc"]})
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
    cliente = TestClient(client.app)
    login(admin, "admin", "password-admin-1")
    login(alfa, "alfa", "password-alfa-1")
    login(cliente, "cliente", "password-cliente-1")

    requested = cliente.post(
        "/my/modules/request",
        json={
            "modules": ["tachigrafo", "soc", "video", "sicurezza"],
            "notes": "serve il tachigrafo",
        },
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
    assert body["modules"] == {
        **OFF,
        "tachigrafo": True,
        "esg": True,
        "soc": True,
        "video": True,
        "sicurezza": True,
    }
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
    active = cliente.post("/my/modules/request", json={"modules": ["soc"]})
    assert active.status_code == 409
    assert "gia' attivi" in active.json()["detail"]

    # Rifiuto: la richiesta si chiude e i moduli restano spenti.
    admin.put(
        "/admin/tenants/ClienteAlpha/modules", json={"modules": {"soc": False}}
    )
    second = cliente.post("/my/modules/request", json={"modules": ["soc"]})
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
    assert cliente.post(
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
    cliente = TestClient(client.app)
    login(admin, "admin", "password-admin-1")
    login(cliente, "cliente", "password-cliente-1")

    assert cliente.post(
        "/my/modules/request", json={"modules": ["tachigrafo"]}
    ).status_code == 201

    # Un modulo gia' in attesa non si accoda una seconda volta.
    overlap = cliente.post(
        "/my/modules/request", json={"modules": ["tachigrafo", "soc"]}
    )
    assert overlap.status_code == 409
    assert "Tachigrafo" in overlap.json()["detail"]

    # Un modulo diverso invece si puo' chiedere.
    assert cliente.post(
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
    assert cliente.post(
        "/my/modules/request", json={"modules": ["tachigrafo"]}
    ).status_code == 201


def test_tenant_profile_vertical_and_package(tmp_path):
    """Verticale, pacchetto e mezzi per cliente, con pre-selezione moduli."""
    client, store = build(tmp_path)
    seed(store)
    admin = TestClient(client.app)
    alfa = TestClient(client.app)
    login(admin, "admin", "password-admin-1")
    login(alfa, "alfa", "password-alfa-1")

    state = admin.get("/admin/tenants/ClienteAlpha/modules").json()
    assert state["profile"] == {
        "tenant": "ClienteAlpha", "vertical": None, "package": None,
        "vehicle_types": [],
    }
    assert [item["id"] for item in state["verticals"]] == [
        "trasporto_pesante",
        "bus_passeggeri",
        "furgoni_consegne",
        "mezzi_opera",
        "auto_aziendali",
        "altro",
    ]
    assert [item["id"] for item in state["packages"]] == [
        "start", "pro", "enterprise", "su_misura",
    ]
    assert [item["id"] for item in state["vehicle_type_options"]] == [
        "mezzi_pesanti",
        "furgoni",
        "imbarcazioni",
        "bus_passeggeri",
        "macchine_operatrici",
        "auto_moto_altro",
    ]
    # Pre-selezione guidata lato admin: i consigli sono solo un punto di partenza.
    assert state["suggestions"]["trasporto_pesante"] == [
        "tachigrafo", "rifornimenti",
    ]
    assert state["suggestions"]["bus_passeggeri"] == ["video", "sicurezza"]
    assert state["suggestions"]["altro"] == []

    # Salvataggio congiunto: moduli, verticale e pacchetto.
    saved = admin.put(
        "/admin/tenants/ClienteAlpha/modules",
        json={
            "modules": {
                "tachigrafo": True, "video": True, "rifornimenti": True,
            },
            "vertical": "trasporto_pesante",
            "package": "pro",
            "vehicle_types": ["mezzi_pesanti", "furgoni", "mezzi_pesanti"],
        },
    )
    assert saved.status_code == 200
    body = saved.json()
    assert body["modules"] == {
        **OFF, "tachigrafo": True, "video": True, "rifornimenti": True,
    }
    assert body["profile"]["vertical"] == "trasporto_pesante"
    assert body["profile"]["package"] == "pro"
    assert store.tenant_profile("ClienteAlpha") == {
        "tenant": "ClienteAlpha",
        "vertical": "trasporto_pesante",
        "package": "pro",
        "vehicle_types": ["mezzi_pesanti", "furgoni"],
    }

    # La scelta finisce nell'audit insieme ai moduli.
    actions = admin.get("/audit/admin").json()["actions"]
    assert actions[0]["action"] == "tenant_modules"
    assert "verticale=trasporto_pesante" in actions[0]["detail"]
    assert "pacchetto=pro" in actions[0]["detail"]
    assert "mezzi=mezzi_pesanti,furgoni" in actions[0]["detail"]

    # Il cliente vede il profilo nella scheda Soluzioni.
    mine = alfa.get("/my/modules").json()
    assert mine["profile"]["vertical"] == "trasporto_pesante"
    assert mine["profile"]["package"] == "pro"
    assert mine["vertical_label"] == "Trasporti pesanti"
    assert mine["package_label"] == "Pro"
    assert mine["profile"]["vehicle_types"] == ["mezzi_pesanti", "furgoni"]
    assert mine["vehicle_type_labels"] == ["Mezzi pesanti", "Furgoni"]
    assert mine["module_keys"] == ALL_MODULES

    # Solo il pacchetto cambia, senza toccare i moduli gia' attivi.
    profile_only = admin.put(
        "/admin/tenants/ClienteAlpha/modules", json={"package": "enterprise"}
    )
    assert profile_only.status_code == 200
    assert profile_only.json()["profile"]["vertical"] == "trasporto_pesante"
    assert profile_only.json()["profile"]["package"] == "enterprise"
    assert profile_only.json()["profile"]["vehicle_types"] == [
        "mezzi_pesanti", "furgoni",
    ]
    assert profile_only.json()["modules"]["tachigrafo"] is True

    # Valori fuori elenco rifiutati senza cambiare nulla.
    assert admin.put(
        "/admin/tenants/ClienteAlpha/modules",
        json={"vertical": "settore_inventato"},
    ).status_code == 422
    assert admin.put(
        "/admin/tenants/ClienteAlpha/modules", json={"package": "gold"}
    ).status_code == 422
    assert admin.put(
        "/admin/tenants/ClienteAlpha/modules",
        json={"vehicle_types": ["aerei"]},
    ).status_code == 422
    assert admin.put(
        "/admin/tenants/ClienteAlpha/modules",
        json={"vehicle_types": "furgoni"},
    ).status_code == 422
    assert store.tenant_profile("ClienteAlpha")["package"] == "enterprise"
    assert store.tenant_profile("ClienteAlpha")["vehicle_types"] == [
        "mezzi_pesanti", "furgoni",
    ]

    # Solo i mezzi cambiano; una lista vuota li toglie tutti.
    vehicles_only = admin.put(
        "/admin/tenants/ClienteAlpha/modules",
        json={"vehicle_types": ["imbarcazioni", "auto_moto_altro"]},
    )
    assert vehicles_only.status_code == 200
    assert vehicles_only.json()["profile"]["vehicle_types"] == [
        "imbarcazioni", "auto_moto_altro",
    ]
    assert vehicles_only.json()["profile"]["vertical"] == "trasporto_pesante"
    cleared = admin.put(
        "/admin/tenants/ClienteAlpha/modules", json={"vehicle_types": []}
    )
    assert cleared.status_code == 200
    assert cleared.json()["profile"]["vehicle_types"] == []

    # Retrocompatibile: il vecchio corpo senza la chiave "modules".
    admin.put(
        "/admin/tenants/ClienteAlpha/modules",
        json={"vehicle_types": ["imbarcazioni"]},
    )
    legacy = admin.put(
        "/admin/tenants/ClienteAlpha/modules", json={"esg": True}
    )
    assert legacy.status_code == 200
    assert legacy.json()["modules"]["esg"] is True
    assert legacy.json()["profile"]["package"] == "enterprise"
    assert legacy.json()["profile"]["vehicle_types"] == ["imbarcazioni"]

    # Un database creato prima dei mezzi riceve la colonna all'avvio.
    old = sqlite3.connect(tmp_path / "legacy.db")
    old.row_factory = sqlite3.Row
    old.execute(
        "CREATE TABLE tenant_profiles (tenant TEXT PRIMARY KEY,"
        " vertical TEXT, package TEXT, updated_at TEXT NOT NULL,"
        " updated_by TEXT)"
    )
    old.execute(
        "INSERT INTO tenant_profiles VALUES ('Vecchio', 'altro', 'start',"
        " '2026-01-01T00:00:00+00:00', 'admin')"
    )
    old.commit()
    init_module_tables(old)
    profile = get_tenant_profile(old, "Vecchio")
    assert profile["vehicle_types"] == []
    assert profile["vertical"] == "altro"
    old.close()
