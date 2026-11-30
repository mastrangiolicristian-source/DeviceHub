"""Assegnazione autista e rimorchio: ruoli, tenant e persistenza."""

from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.store import TelemetryStore

IMEI = "352093086409999"


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "assignments.db"),
        session_secret="assign-secret",
    )
    store = TelemetryStore(settings.db_path)
    store.create_user("admin", "password-admin-1", "admin")
    tenant = store.ensure_tenant("Cliente A")
    other = store.ensure_tenant("Cliente B")
    store.create_user("manager", "password-manager-1", "manager")
    store.create_user("viewer", "password-viewer-1", "viewer")
    with store._session() as conn:
        conn.execute(
            "UPDATE users SET tenant_id = ? WHERE username IN ('manager','viewer')",
            (tenant,),
        )
    store.register_device(IMEI, "127.0.0.1")
    store.activate(IMEI, "AA-001", "FMC150")
    store.set_device_tenant(IMEI, tenant)
    store.add_driver("Mario Rossi", "A1", tenant)
    store.add_driver("Altro Cliente", "B9", other)
    return settings, store, TestClient(create_app(settings, store))


def login(client, username, password):
    response = client.post(
        "/auth/login", json={"username": username, "password": password}
    )
    assert response.status_code == 200


def test_admin_assigns_driver_and_trailer(tmp_path):
    _, store, client = build(tmp_path)
    login(client, "admin", "password-admin-1")

    response = client.post(f"/devices/{IMEI}/driver", json={"badge": "A1"})
    assert response.status_code == 200
    response = client.post(
        f"/devices/{IMEI}/trailer",
        json={"plate": "TR-10", "type": "Semirimorchio"},
    )
    assert response.status_code == 200

    device = next(item for item in store.devices() if item["imei"] == IMEI)
    assert device["driver_badge"] == "A1"
    assert device["driver_name"] == "Mario Rossi"
    assert device["trailer_plate"] == "TR-10"
    assert device["trailer_type"] == "Semirimorchio"


def test_unknown_badge_is_rejected(tmp_path):
    _, _, client = build(tmp_path)
    login(client, "admin", "password-admin-1")

    assert client.post(
        f"/devices/{IMEI}/driver", json={"badge": "NOPE"}
    ).status_code == 400


def test_manager_scope_and_viewer_forbidden(tmp_path):
    _, store, client = build(tmp_path)
    login(client, "manager", "password-manager-1")
    assert client.post(
        f"/devices/{IMEI}/driver", json={"badge": "A1"}
    ).status_code == 200
    assert client.post(
        "/devices/000000000000000/driver", json={"badge": "A1"}
    ).status_code == 404

    viewer = TestClient(client.app)
    login(viewer, "viewer", "password-viewer-1")
    assert viewer.post(
        f"/devices/{IMEI}/driver", json={"badge": "A1"}
    ).status_code == 403
    assert viewer.post(
        f"/devices/{IMEI}/trailer", json={"plate": "TR-1"}
    ).status_code == 403
    device = next(item for item in store.devices() if item["imei"] == IMEI)
    assert device["driver_badge"] == "A1"
