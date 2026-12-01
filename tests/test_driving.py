"""Stile di guida e identificazione autista."""

from __future__ import annotations

import time
from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.driving import ACCEL, BRAKE, analyse, detect
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"


def test_detect_thresholds():
    assert detect(20, 0, 50, 2000) == ACCEL
    assert detect(60, 0, 30, 2000) == BRAKE
    assert detect(20, 0, 25, 2000) is None
    assert detect(20, 0, 90, 30000) is None


def test_analyse_score_and_driver():
    records = [
        {"imei": IMEI, "ts_ms": 0, "speed": 20, "io": {10: "A1"}, "plate": "AB123"},
        {"imei": IMEI, "ts_ms": 2000, "speed": 60, "io": {10: "A1"}, "plate": "AB123"},
        {"imei": IMEI, "ts_ms": 4000, "speed": 20, "io": {10: "A1"}, "plate": "AB123"},
    ]
    result = analyse(records, driver_io_id=10, driver_names={"A1": "Mario"})

    assert result["count"] == 2
    assert result["accel"] == 1
    assert result["brake"] == 1
    assert result["events"][0]["kind"] == BRAKE
    assert result["drivers"][0]["name"] == "Mario"
    assert result["drivers"][0]["score"] == 92


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "drive.db"),
        session_secret="k",
        driver_io_id=10,
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    now = int(time.time() * 1000)
    base = {
        "priority": 1,
        "longitude": 14.0,
        "latitude": 42.0,
        "altitude": 100,
        "angle": 0,
        "satellites": 9,
        "event_id": 239,
        "io": {1: 1, 239: 1, 10: "A1"},
    }
    store.save_records(
        IMEI,
        [
            AvlRecord(timestamp_ms=now - 4000, speed=20.0, **base),
            AvlRecord(timestamp_ms=now - 2000, speed=60.0, **base),
        ],
        8,
    )
    store.activate(IMEI, "AB123CD", "FMC150")
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store


def test_api_driver_and_events(tmp_path):
    client, _ = build(tmp_path)

    created = client.post("/drivers", json={"name": "Mario", "badge": "A1"})
    assert created.status_code == 200
    assert client.get("/drivers").json()["drivers"][0]["name"] == "Mario"

    payload = client.get("/driving?hours=1").json()
    assert payload["count"] == 1
    assert payload["accel"] == 1
    assert payload["drivers"][0]["name"] == "Mario"
    assert payload["events"][0]["plate"] == "AB123CD"
