"""Manutenzione: pianificazione, stato di scadenza, completamento."""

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
        db_path=str(tmp_path / "maint.db"),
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
        io={1: 1, 239: 1, 87: 12_000},
    )
    store.save_records(IMEI, [record], 8)
    store.activate(IMEI, "AB123CD", "FMC150")
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store


def test_plan_and_complete(tmp_path):
    client, _ = build(tmp_path)
    created = client.post(
        "/maintenance",
        json={
            "imei": IMEI,
            "kind": "Tagliando",
            "due_date": "2020-01-01",
            "note": "olio e filtri",
        },
    )
    assert created.status_code == 200
    item_id = created.json()["id"]

    listed = client.get("/maintenance").json()["items"]
    assert len(listed) == 1
    assert listed[0]["status"] == "overdue"
    assert listed[0]["plate"] == "AB123CD"
    assert listed[0]["odometer_km"] == 12.0

    assert client.post(f"/maintenance/{item_id}/complete").status_code == 200
    done = client.get("/maintenance").json()["items"][0]
    assert done["status"] == "completed"
    assert done["completed_by"] == "admin"
    assert client.get("/maintenance?open_only=true").json()["count"] == 0
    assert client.post(f"/maintenance/{item_id}/complete").status_code == 404


def test_odometer_deadline(tmp_path):
    client, _ = build(tmp_path)
    client.post(
        "/maintenance",
        json={"imei": IMEI, "kind": "Gomme", "due_odometer_km": 5},
    )
    item = client.get("/maintenance").json()["items"][0]
    assert item["status"] == "overdue"


def test_needs_a_deadline_and_a_known_device(tmp_path):
    client, _ = build(tmp_path)
    assert client.post(
        "/maintenance", json={"imei": IMEI, "kind": "Tagliando"}
    ).status_code == 400
    assert client.post(
        "/maintenance",
        json={"imei": "000000000000000", "kind": "Tagliando", "due_date": "2027-01-01"},
    ).status_code == 404
    assert client.post(
        "/maintenance",
        json={"imei": IMEI, "kind": "Tagliando", "due_date": "domani"},
    ).status_code == 400


def test_maintenance_is_per_tenant(tmp_path):
    client, store = build(tmp_path)
    tenant_id = store.ensure_tenant("Cliente Due")
    store.create_user("capo", "password-capo-1", "manager", tenant_id)
    manager = TestClient(client.app)
    assert manager.post(
        "/auth/login", json={"username": "capo", "password": "password-capo-1"}
    ).status_code == 200

    assert manager.get("/maintenance").json()["count"] == 0
    assert manager.post(
        "/maintenance",
        json={"imei": IMEI, "kind": "Tagliando", "due_date": "2027-01-01"},
    ).status_code == 403
    assert manager.get(f"/maintenance?imei={IMEI}").status_code == 403
