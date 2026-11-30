"""Attività, carburante, SOS, promemoria e manutenzione ricorrente."""

from __future__ import annotations

import asyncio
import time
from dataclasses import replace
from datetime import datetime, timezone

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.ingest import IngestServer
from devicehub.mailer import MailNotConfigured, send_alert
from devicehub.profiles import DeviceProfile
from devicehub.reminders import run_maintenance_reminders
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"


def record(
    ts_ms: int,
    latitude: float,
    longitude: float,
    speed: float,
    odometer_m: int,
    fuel: float,
    ignition: int = 1,
) -> AvlRecord:
    return AvlRecord(
        timestamp_ms=ts_ms,
        priority=1,
        longitude=longitude,
        latitude=latitude,
        altitude=100,
        angle=0,
        satellites=9,
        speed=speed,
        event_id=239,
        io={1: ignition, 239: ignition, 87: odometer_m, 84: int(fuel * 10)},
    )


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "extra.db"),
        session_secret="k",
        fuel_price_eur=2.0,
        idle_l_per_hour=2.0,
        fuel_theft_liters=15,
        sos_io_id=251,
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    now = int(time.time() * 1000) - 3_600_000
    points = [
        record(now, 42.0, 14.0, 0, 1_000_000, 80),
        record(now + 300_000, 42.001, 14.0, 30, 1_002_000, 79),
        record(now + 600_000, 42.002, 14.0, 40, 1_004_000, 78),
        record(now + 900_000, 42.002, 14.0, 0, 1_004_000, 60, ignition=0),
        record(now + 1_200_000, 42.002, 14.0, 0, 1_004_000, 40, ignition=0),
    ]
    store.save_records(IMEI, points, 8)
    store.activate(IMEI, "AB123CD", "FMC150")
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store, IngestServer(settings, store)))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store, settings


def test_activity_trips_and_stops(tmp_path):
    client, _, _ = build(tmp_path)

    payload = client.get(f"/activity/{IMEI}?hours=24").json()

    assert payload["counts"]["trips"] >= 1
    assert payload["counts"]["stops"] >= 1
    trip = payload["trips"][0]
    assert trip["distance_m"] >= 2000
    assert trip["max_speed"] >= 40
    assert trip["duration_min"] > 0
    stop = payload["stops"][0]
    assert stop["duration_min"] >= 5


def test_fuel_report_and_theft_detection(tmp_path):
    client, store, settings = build(tmp_path)

    month = datetime.now(timezone.utc).strftime("%Y-%m")
    report = client.get(f"/fuel/report?month={month}").json()

    assert report["totals"]["km"] >= 4
    item = report["items"][0]
    assert item["theft_suspected"] is True
    assert item["fuel_drop_liters"] >= 20
    assert item["cost_eur"] > 0

    created = store.evaluate_notifications(
        IMEI, 42.002, 14.0, 0, 0, int(time.time() * 1000), settings.fuel_theft_liters
    )
    assert "FUEL_THEFT" in created
    assert any(alert["kind"] == "FUEL_THEFT" for alert in store.alerts())

    export = client.get("/export/fuel?format=csv")
    assert export.status_code == 200
    assert "furto_sospetto" in export.content.decode("utf-8-sig")


def test_sos_button_opens_alert(tmp_path):
    _, store, settings = build(tmp_path)
    server = IngestServer(settings, store)

    class SosRecord:
        timestamp_ms = int(time.time() * 1000)
        latitude = 42.0
        longitude = 14.0
        speed = 0.0
        io = {251: 1}

    asyncio.run(server._evaluate_alerts(IMEI, SosRecord()))

    alerts = store.alerts(open_only=True)
    assert any(alert["kind"] == "SOS" for alert in alerts)
    sos = next(alert for alert in alerts if alert["kind"] == "SOS")
    assert "42.00000" in sos["detail"]


def test_recurring_maintenance_and_reminders(tmp_path):
    client, store, settings = build(tmp_path)
    created = client.post(
        "/maintenance",
        json={
            "imei": IMEI,
            "kind": "Tagliando",
            "due_date": "2020-01-01",
            "repeat_months": 6,
            "repeat_km": 1000,
        },
    ).json()

    completed = client.post(f"/maintenance/{created['id']}/complete").json()
    assert completed["next_id"] is not None
    items = client.get("/maintenance?open_only=true").json()["items"]
    assert len(items) == 1
    assert items[0]["repeat_km"] == 1000
    assert items[0]["repeat_months"] == 6

    due = run_maintenance_reminders(settings, store)
    assert due
    assert any(
        alert["kind"] == "MAINTENANCE_DUE" for alert in store.alerts(open_only=True)
    )
    assert run_maintenance_reminders(settings, store) == []


def test_alert_email_needs_configuration(tmp_path):
    _, _, settings = build(tmp_path)

    try:
        send_alert(settings, "prova", "corpo")
    except MailNotConfigured:
        pass
    else:  # pragma: no cover - la configurazione di test non ha SMTP
        raise AssertionError("senza SMTP l'invio deve fallire")
