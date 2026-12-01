"""Allarme accensione fuori orario: transizione, fascia del cliente, dedupe."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"
ZONE = ZoneInfo("Europe/Rome")
WORKDAY = [{"days": [0, 1, 2, 3, 4], "start": "08:00", "end": "18:00"}]


def stamp(year: int, month: int, day: int, hour: int, minute: int = 0) -> int:
    return int(
        datetime(year, month, day, hour, minute, tzinfo=ZONE).timestamp() * 1000
    )


def record(ts_ms: int, ignition: int, odometer_m: int = 1000) -> AvlRecord:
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
        io={1: ignition, 239: ignition, 87: odometer_m},
    )


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "hours.db"),
        session_secret="k",
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store


def set_hours(client, enabled: bool = True, schedule=None, timezone_name="Europe/Rome"):
    return client.post(
        "/work-hours",
        json={
            "enabled": enabled,
            "schedule": WORKDAY if schedule is None else schedule,
            "timezone": timezone_name,
        },
    )


def test_ignition_outside_hours_opens_alert(tmp_path):
    client, store = build(tmp_path)
    assert set_hours(client).status_code == 200

    store.save_records(IMEI, [record(stamp(2026, 11, 24, 12), 0)], 8)
    kinds = store.evaluate_notifications(
        IMEI, 42.0, 14.0, 0.0, 1, stamp(2026, 11, 24, 22)
    )

    assert kinds == ["IGNITION_OUT_OF_HOURS"]
    alert = store.alerts()[0]
    assert alert["kind"] == "IGNITION_OUT_OF_HOURS"
    assert alert["severity"] == "HIGH"
    assert "22:00" in alert["detail"]


def test_ignition_inside_hours_is_quiet(tmp_path):
    client, store = build(tmp_path)
    assert set_hours(client).status_code == 200

    store.save_records(IMEI, [record(stamp(2026, 11, 24, 12), 0)], 8)
    assert (
        store.evaluate_notifications(IMEI, 42.0, 14.0, 0.0, 1, stamp(2026, 11, 24, 13))
        == []
    )
    assert store.alerts() == []


def test_no_alert_without_rule_or_previous_record(tmp_path):
    client, store = build(tmp_path)

    # Regola non configurata: nessun allarme, nemmeno di notte.
    store.save_records(IMEI, [record(stamp(2026, 11, 24, 12), 0)], 8)
    assert (
        store.evaluate_notifications(IMEI, 42.0, 14.0, 0.0, 1, stamp(2026, 11, 24, 23))
        == []
    )

    assert set_hours(client).status_code == 200
    # Primo contatto: senza record precedente non c'e' transizione.
    assert (
        store.evaluate_notifications(
            "999999999999999", 42.0, 14.0, 0.0, 1, stamp(2026, 11, 24, 23)
        )
        == []
    )
    assert store.alerts() == []


def test_repeated_start_is_deduplicated_until_ack(tmp_path):
    client, store = build(tmp_path)
    assert set_hours(client).status_code == 200

    store.save_records(IMEI, [record(stamp(2026, 11, 24, 12), 0)], 8)
    first = store.evaluate_notifications(
        IMEI, 42.0, 14.0, 0.0, 1, stamp(2026, 11, 24, 22)
    )
    assert first == ["IGNITION_OUT_OF_HOURS"]

    # Motore spento e riacceso nella stessa notte: l'allarme e' ancora aperto,
    # quindi non si duplica.
    store.save_records(IMEI, [record(stamp(2026, 11, 24, 23), 0)], 8)
    again = store.evaluate_notifications(
        IMEI, 42.0, 14.0, 0.0, 1, stamp(2026, 11, 24, 23, 30)
    )

    assert again == []
    assert len(store.alerts()) == 1


def test_work_hours_validation_and_tenant_fallback(tmp_path):
    client, store = build(tmp_path)

    assert set_hours(client, schedule=[]).status_code == 400
    assert (
        client.post(
            "/work-hours",
            json={
                "enabled": True,
                "schedule": [{"days": [0], "start": "25:00", "end": "08:00"}],
            },
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/work-hours",
            json={
                "enabled": True,
                "schedule": WORKDAY,
                "timezone": "Non/Esiste",
            },
        ).status_code
        == 400
    )

    # Disattivata: la fascia puo' restare vuota.
    off = client.post("/work-hours", json={"enabled": False, "schedule": []})
    assert off.status_code == 200
    assert store.work_hours("")["enabled"] is False

    # Un cliente senza configurazione propria eredita la fascia globale.
    assert set_hours(client).status_code == 200
    inherited = store.work_hours("42")
    assert inherited["enabled"] is True
    assert inherited["schedule"] == [
        {"days": [0, 1, 2, 3, 4], "start": "08:00", "end": "18:00"}
    ]
