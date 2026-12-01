"""Pacchetti e verticali per cliente."""

from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.store import TelemetryStore


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "solutions.db"),
        session_secret="k",
    )
    store = TelemetryStore(settings.db_path)
    store.create_user("admin", "password-admin-1", "admin")
    tenant = store.ensure_tenant("Cliente Due")
    store.create_user("manager", "password-manager-1", "manager")
    with store._session() as conn:
        conn.execute(
            "UPDATE users SET tenant_id = ? WHERE username = 'manager'", (tenant,)
        )
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store, tenant


def test_defaults_and_save(tmp_path):
    client, _, _ = build(tmp_path)

    payload = client.get("/solutions").json()
    assert payload["vertical"] == "trasporti_pesanti"
    assert len(payload["vertical_details"]) >= 10
    assert "bus" in payload["verticals"]
    saved = client.post(
        "/solutions",
        json={"vertical": "bus", "connectivity": "swiss_global", "maps": "swiss"},
    )
    assert saved.status_code == 200
    payload = client.get("/solutions").json()
    assert payload["vertical"] == "bus"
    assert payload["connectivity"] == "swiss_global"
    assert payload["maps"] == "swiss"


def test_invalid_values_and_manager_scope(tmp_path):
    client, store, tenant = build(tmp_path)

    assert client.post(
        "/solutions",
        json={"vertical": "spazio", "connectivity": "4g", "maps": "osm"},
    ).status_code == 400

    manager = TestClient(client.app)
    assert manager.post(
        "/auth/login", json={"username": "manager", "password": "password-manager-1"}
    ).status_code == 200
    assert manager.post(
        "/solutions",
        json={"vertical": "agricoltura", "connectivity": "4g", "maps": "osm"},
    ).status_code == 200
    # Il manager ha salvato solo per il proprio cliente.
    assert store.tenant_solution(str(tenant))["vertical"] == "agricoltura"
    assert store.tenant_solution("")["vertical"] == "trasporti_pesanti"
