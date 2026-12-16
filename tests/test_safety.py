"""Sicurezza sul lavoro: controlli, non conformità, isolamento."""

from __future__ import annotations

import time
from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "safety.db"),
        session_secret="k",
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    record = AvlRecord(
        timestamp_ms=int(time.time() * 1000),
        priority=1,
        longitude=14.0,
        latitude=42.0,
        altitude=100,
        angle=0,
        satellites=9,
        speed=0.0,
        event_id=239,
        io={1: 1, 239: 1, 87: 1000},
    )
    store.save_records(IMEI, [record], 8)
    store.activate(IMEI, "AB123CD", "FMC150")
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store


def test_compliant_and_non_compliant_checks(tmp_path):
    client, store = build(tmp_path)

    created = client.post(
        "/safety/checks",
        json={"imei": IMEI, "kind": "Cinture", "compliant": True, "note": "ok"},
    )
    assert created.status_code == 200
    assert created.json()["compliant"] is True

    failed = client.post(
        "/safety/checks",
        json={
            "imei": IMEI,
            "kind": "Carico e masse",
            "compliant": False,
            "note": "carico oltre la sagoma",
        },
    )
    assert failed.status_code == 200
    alerts = store.alerts(open_only=True)
    assert any(alert["kind"] == "SAFETY" for alert in alerts)

    payload = client.get("/safety/checks").json()
    assert payload["count"] == 2
    assert payload["summary"] == {
        "total": 2,
        "compliant": 1,
        "non_compliant": 1,
    }
    assert payload["checks"][0]["plate"] == "AB123CD"


def test_safety_validation_and_roles(tmp_path):
    client, store = build(tmp_path)

    assert client.post(
        "/safety/checks", json={"imei": IMEI, "kind": ""}
    ).status_code == 400
    assert client.post(
        "/safety/checks", json={"imei": "000", "kind": "Cinture"}
    ).status_code == 404

    store.save_tenant_modules("", {"sicurezza": True})
    store.create_user("occhio", "password-viewer-1", "viewer")
    viewer = TestClient(client.app)
    assert viewer.post(
        "/auth/login", json={"username": "occhio", "password": "password-viewer-1"}
    ).status_code == 200
    assert viewer.get("/safety/checks").status_code == 200
    assert viewer.post(
        "/safety/checks", json={"imei": IMEI, "kind": "Cinture"}
    ).status_code == 403


def test_safety_is_per_tenant(tmp_path):
    client, store = build(tmp_path)
    client.post(
        "/safety/checks",
        json={"imei": IMEI, "kind": "Documenti", "compliant": True},
    )
    tenant_id = store.ensure_tenant("Cliente Due")
    store.save_tenant_modules("Cliente Due", {"sicurezza": True})
    store.create_user("capo", "password-capo-1", "manager", tenant_id)
    manager = TestClient(client.app)
    assert manager.post(
        "/auth/login", json={"username": "capo", "password": "password-capo-1"}
    ).status_code == 200

    assert manager.get("/safety/checks").json()["count"] == 0
    assert manager.post(
        "/safety/checks", json={"imei": IMEI, "kind": "Cinture"}
    ).status_code == 403
