"""Zone geografiche e regole di notifica."""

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


def record(ts_ms: int, odometer_m: int = 1000) -> AvlRecord:
    return AvlRecord(
        timestamp_ms=ts_ms,
        priority=1,
        longitude=14.0,
        latitude=42.0,
        altitude=100,
        angle=0,
        satellites=9,
        speed=0.0,
        event_id=239,
        io={1: 1, 239: 1, 87: odometer_m},
    )


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "geo.db"),
        session_secret="k",
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    store.save_records(IMEI, [record(int(time.time() * 1000))], 8)
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store


def test_enter_and_exit_generate_alerts(tmp_path):
    client, store = build(tmp_path)
    created = client.post(
        "/geofences",
        json={"name": "Deposito", "latitude": 42.0, "longitude": 14.0, "radius_m": 500},
    )
    assert created.status_code == 200
    zone_id = created.json()["id"]
    assert client.get("/geofences").json()["count"] == 1

    now = int(time.time() * 1000)
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 0, 1, now) == []
    assert store.evaluate_notifications(IMEI, 42.02, 14.0, 0, 1, now + 1000) == [
        "GEOFENCE_EXIT"
    ]
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 0, 1, now + 2000) == [
        "GEOFENCE_ENTER"
    ]

    kinds = [item["kind"] for item in client.get("/alerts").json()["alerts"]]
    assert "GEOFENCE_EXIT" in kinds
    assert "GEOFENCE_ENTER" in kinds

    assert client.delete(f"/geofences/{zone_id}").status_code == 200
    assert client.get("/geofences").json()["count"] == 0


def test_speed_and_theft_rules(tmp_path):
    client, store = build(tmp_path)
    assert client.post(
        "/alert-rules", json={"kind": "speed", "threshold": 50, "enabled": True}
    ).status_code == 200
    assert client.post(
        "/alert-rules", json={"kind": "theft", "threshold": 5, "enabled": True}
    ).status_code == 200
    rules = client.get("/alert-rules").json()["rules"]
    assert rules["speed"]["threshold"] == 50.0

    now = int(time.time() * 1000)
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 80, 1, now) == ["SPEED"]
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 80, 1, now + 1000) == []
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 12, 0, now + 2000) == [
        "THEFT"
    ]

    kinds = [item["kind"] for item in client.get("/alerts").json()["alerts"]]
    assert kinds.count("SPEED") == 1
    assert kinds.count("THEFT") == 1


def test_geofence_validation(tmp_path):
    client, _ = build(tmp_path)

    assert client.post(
        "/geofences",
        json={"name": "X", "latitude": 95, "longitude": 14, "radius_m": 500},
    ).status_code == 400
    assert client.post(
        "/geofences",
        json={"name": "X", "latitude": 42, "longitude": 14, "radius_m": 10},
    ).status_code == 400
    assert client.post(
        "/geofences", json={"name": "", "latitude": 42, "longitude": 14}
    ).status_code == 400
    assert client.post(
        "/geofences",
        json={"name": "X", "latitude": 42, "longitude": 14, "radius_m": 500},
    ).status_code == 200
    assert client.post(
        "/alert-rules", json={"kind": "altro", "threshold": 10}
    ).status_code == 400


def test_geofences_are_per_tenant(tmp_path):
    client, store = build(tmp_path)
    client.post(
        "/geofences",
        json={"name": "Globale", "latitude": 42.0, "longitude": 14.0, "radius_m": 500},
    )
    tenant_id = store.ensure_tenant("Cliente Due")
    store.create_user("capo", "password-capo-1", "manager", tenant_id)
    manager = TestClient(client.app)
    assert manager.post(
        "/auth/login", json={"username": "capo", "password": "password-capo-1"}
    ).status_code == 200

    assert manager.get("/geofences").json()["count"] == 0
    zone_id = client.get("/geofences").json()["geofences"][0]["id"]
    assert manager.delete(f"/geofences/{zone_id}").status_code == 404
    assert manager.get("/alert-rules").status_code == 200
