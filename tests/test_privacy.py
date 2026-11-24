"""Modalita' privacy GDPR: coordinate oscurate, km e CAN conservati."""

from __future__ import annotations

import asyncio
import time
from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.ingest import IngestServer
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"


def _record(ts_ms: int, odometer_m: int, speed: float = 20.0) -> AvlRecord:
    return AvlRecord(
        timestamp_ms=ts_ms,
        priority=1,
        longitude=14.0,
        latitude=42.0,
        altitude=100,
        angle=0,
        satellites=9,
        speed=speed,
        event_id=239,
        io={1: 1, 239: 1, 87: odometer_m, 84: 400},
    )


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "privacy.db"),
        session_secret="k",
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    store.save_records(IMEI, [_record(int(time.time() * 1000) - 600_000, 15_500)], 8)
    store.activate(IMEI, "AB123CD", "FMC150")
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store, settings


def test_api_toggle_and_masking_keep_odometer(tmp_path):
    client, store, _ = build(tmp_path)

    response = client.post(f"/devices/{IMEI}/privacy?enabled=true")
    assert response.status_code == 200
    assert response.json()["privacy_mode"] is True
    assert store.privacy_enabled(IMEI) is True
    assert store.admin_actions()[0]["action"] == "privacy_mode"

    store.save_records(IMEI, [_record(int(time.time() * 1000), 16_900)], 8)
    latest = store.positions(IMEI, 1)[0]
    assert latest["latitude"] is None
    assert latest["longitude"] is None
    assert latest["odometer_m"] == 16_900

    # La ricostruzione dei tragitti non deve rompersi senza coordinate.
    report = store.activity(IMEI, int(time.time() * 1000) - 3_600_000)
    assert report["trips"]

    device = store.devices()[0]
    assert device["privacy_mode"] == 1
    assert device["latitude"] is None
    assert device["longitude"] is None
    assert device["odometer_m"] == 16_900

    off = client.post(f"/devices/{IMEI}/privacy?enabled=false")
    assert off.status_code == 200
    assert store.privacy_enabled(IMEI) is False


def test_privacy_masks_previous_position_in_device_list(tmp_path):
    client, store, _ = build(tmp_path)

    assert store.devices()[0]["latitude"] is not None
    assert client.post(f"/devices/{IMEI}/privacy?enabled=true").status_code == 200

    device = store.devices()[0]
    # La privacy non lascia visibile l'ultima posizione salvata prima del cambio.
    assert device["latitude"] is None
    assert device["longitude"] is None
    assert device["odometer_m"] == 15_500


def test_sos_keeps_position_in_alert(tmp_path):
    _, store, settings = build(tmp_path)
    assert store.set_privacy_mode(IMEI, True, "admin")
    record = _record(int(time.time() * 1000), 17_000)
    record.io[settings.sos_io_id] = 1
    store.save_records(IMEI, [record], 8)

    server = IngestServer(settings, store)
    asyncio.run(server._evaluate_alerts(IMEI, record, True))

    alerts = store.alerts(limit=5)
    sos = next(item for item in alerts if item["kind"] == "SOS")
    assert sos["latitude"] == 42.0
    assert sos["longitude"] == 14.0
    assert store.positions(IMEI, 1)[0]["latitude"] is None
