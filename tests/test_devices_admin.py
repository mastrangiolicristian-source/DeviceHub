"""Modifica ed eliminazione dei mezzi, con isolamento per cliente."""

from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.simulator import make_record
from devicehub.store import TelemetryStore

IMEI = "352093086403655"
OTHER = "352093086403656"


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "devices.db"),
        session_secret="k",
        update_url="",
        update_dir="",
    )
    store = TelemetryStore(settings.db_path)
    alpha = store.ensure_tenant("Alpha")
    beta = store.ensure_tenant("Beta")
    store.create_user("admin", "password-admin-1", "admin")
    store.create_user("manager", "password-manager-1", "manager", alpha)
    store.create_user("viewer", "password-viewer-1", "viewer", alpha)
    store.register_device(IMEI)
    store.activate(IMEI, "AB-123-CD", "FMC150")
    store.set_device_tenant(IMEI, alpha)
    store.register_device(OTHER)
    store.activate(OTHER, "EF-456-GH", "FMC150")
    store.set_device_tenant(OTHER, beta)
    store.save_records(IMEI, [make_record(42.3, 14.1, 0.0, 1000)], 8)
    store.raise_alert(IMEI, "SOS", "HIGH", "test eliminazione", dedupe=False)
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store


def test_update_and_delete_device(tmp_path):
    client, store = build(tmp_path)

    updated = client.patch(
        f"/devices/{IMEI}",
        json={"plate": "ZZ-999-ZZ", "model": "FMC150", "note": "revisionato"},
    )
    assert updated.status_code == 200
    assert updated.json()["device"]["plate"] == "ZZ-999-ZZ"
    assert store.device(IMEI)["model"] == "FMC150"
    assert store.admin_actions()[0]["action"] == "device_update"

    deleted = client.delete(f"/devices/{IMEI}")
    assert deleted.status_code == 200
    assert deleted.json()["removed"] >= 1
    assert store.device(IMEI) is None
    with store._session() as conn:
        assert conn.execute(
            "SELECT COUNT(*) FROM positions WHERE imei = ?", (IMEI,)
        ).fetchone()[0] == 0
        assert conn.execute(
            "SELECT COUNT(*) FROM alerts WHERE imei = ?", (IMEI,)
        ).fetchone()[0] == 0
    assert store.admin_actions()[0]["action"] == "device_delete"

    # L'altro cliente resta intatto.
    assert store.device(OTHER) is not None
    assert client.delete(f"/devices/{IMEI}").status_code == 404


def test_validation_and_permissions(tmp_path):
    client, store = build(tmp_path)

    assert client.patch(
        f"/devices/{IMEI}", json={"plate": "X" * 25}
    ).status_code == 400
    assert client.patch("/devices/inesistente", json={"plate": "AA"}).status_code == 404

    client.post("/auth/login", json={"username": "manager", "password": "password-manager-1"})
    assert client.patch(f"/devices/{IMEI}", json={"plate": "AA-000-AA"}).status_code == 200
    # Il manager non tocca i mezzi di un altro cliente.
    assert client.patch(
        f"/devices/{OTHER}", json={"plate": "AA-000-AA"}
    ).status_code == 403
    assert client.delete(f"/devices/{OTHER}").status_code == 403

    client.post("/auth/login", json={"username": "viewer", "password": "password-viewer-1"})
    assert client.patch(f"/devices/{IMEI}", json={"plate": "BB-111-BB"}).status_code == 403
    assert client.delete(f"/devices/{IMEI}").status_code == 403
    assert store.device(IMEI) is not None
