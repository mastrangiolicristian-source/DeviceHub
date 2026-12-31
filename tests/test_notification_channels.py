"""Alias della configurazione demo e outbox dei canali email/SMS/voce."""

from __future__ import annotations

import asyncio
import time
from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.ingest import IngestServer
from devicehub.notifications import (
    DEFAULT_SMS_TEMPLATE,
    _render,
    dispatch_email,
    dispatch_sms,
    dispatch_voice,
)
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"


def demo_settings(tmp_path, **overrides) -> Settings:
    values = {
        "db_path": str(tmp_path / "channels.db"),
        "alert_cooldown_minutes": 0,
        "app_name": "FreeBuff Fleet & Security",
        "demo_mode": True,
        "smtp_enabled": True,
        "smtp_mode": "local_preview",
        "smtp_host": "127.0.0.1",
        "smtp_port": 1,
        "smtp_starttls": False,
        "report_from": "alert@freebuff.it",
        "mail_from_name": "FreeBuff Alert Center",
        "alert_emails": "",
        "sms_enabled": True,
        "sms_mode": "simulated",
        "sms_provider": "twilio",
        "sms_to": "+393331234567",
        "voice_enabled": True,
        "voice_mode": "simulated",
        "voice_provider": "twilio_voice",
    }
    values.update(overrides)
    return replace(Settings.from_env(), **values)


def demo_store(settings: Settings) -> TelemetryStore:
    store = TelemetryStore(settings.db_path)
    store.register_device(IMEI, "127.0.0.1")
    store.activate(IMEI, "DEMO-01", "FMC150")
    return store


def test_configuration_aliases_and_sender_name(monkeypatch):
    monkeypatch.setenv("APP_NAME", "FreeBuff Fleet & Security")
    monkeypatch.setenv("ENVIRONMENT", "demo")
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("DEMO_TRIGGER_TOKEN", "demo-segreto")
    monkeypatch.setenv("SMTP_ENABLED", "true")
    monkeypatch.setenv("SMTP_MODE", "local_preview")
    monkeypatch.setenv("SMTP_HOST", "127.0.0.1")
    monkeypatch.setenv("SMTP_PORT", "1025")
    monkeypatch.setenv("SMTP_FROM", "FreeBuff Alert Center <alert@freebuff.it>")
    monkeypatch.setenv("SMS_ENABLED", "true")
    monkeypatch.setenv("SMS_MODE", "simulated")
    monkeypatch.setenv("SMS_PROVIDER", "twilio")
    monkeypatch.setenv("SMS_SENDER_ID", "FreeBuff")
    monkeypatch.setenv("VOICE_ENABLED", "true")
    monkeypatch.setenv("VOICE_MODE", "simulated")
    monkeypatch.setenv("VOICE_PROVIDER", "twilio_voice")
    monkeypatch.setenv("VOICE_LANGUAGE", "it-IT")

    settings = Settings.from_env()

    assert settings.app_name == "FreeBuff Fleet & Security"
    assert settings.company == "FreeBuff Fleet & Security"
    assert settings.environment == "demo"
    assert settings.demo_mode is True
    assert settings.demo_trigger_token == "demo-segreto"
    assert settings.smtp_mode == "local_preview"
    assert settings.smtp_starttls is False
    assert settings.report_from == "alert@freebuff.it"
    assert settings.mail_from_name == "FreeBuff Alert Center"
    assert settings.sms_mode == "simulated"
    assert settings.sms_provider == "twilio"
    assert settings.sms_from == "FreeBuff"
    assert settings.voice_enabled is True
    assert settings.voice_mode == "simulated"
    assert settings.voice_provider == "twilio_voice"
    assert settings.voice_language == "it-IT"


def test_template_rendering_uses_alert_context():
    text = _render(
        DEFAULT_SMS_TEMPLATE,
        {
            "app_name": "FreeBuff",
            "plate": "DEMO-01",
            "alarm_type": "SOS",
            "time": "17/11/2026 10:00",
            "maps_link": "https://maps.example/1",
        },
    )

    assert "FreeBuff ALERT" in text
    assert "DEMO-01" in text
    assert "SOS" in text
    assert "https://maps.example/1" in text
    assert "{{" not in text


def test_simulated_channels_go_to_outbox(tmp_path):
    settings = demo_settings(tmp_path)
    store = demo_store(settings)
    details = [{"kind": "SOS", "detail": "Pulsante SOS premuto"}]

    email = dispatch_email(
        store, settings, IMEI, ["SOS", "GEOFENCE_ENTER"], details, 42.1, 14.2, 1700000000000
    )
    sms = dispatch_sms(
        store, settings, IMEI, ["SOS", "GEOFENCE_ENTER"], 42.1, 14.2, 1700000000000
    )
    voice = dispatch_voice(
        store, settings, IMEI, ["SOS", "GEOFENCE_ENTER"], 42.1, 14.2, 1700000000000
    )

    assert email["status"] == "preview"
    assert sms["status"] == "simulated"
    assert voice["status"] == "simulated"
    rows = store.notification_outbox()
    assert {row["channel"] for row in rows} == {"email", "sms", "voice"}
    assert all(row["imei"] == IMEI for row in rows)
    voice_row = next(row for row in rows if row["channel"] == "voice")
    assert "SOS" in voice_row["body"]
    assert "GEOFENCE_ENTER" not in voice_row["body"]


def test_preview_email_respects_cooldown(tmp_path):
    settings = demo_settings(tmp_path, alert_cooldown_minutes=10)
    store = demo_store(settings)

    first = dispatch_email(
        store, settings, IMEI, ["JAMMING"], [], 42.1, 14.2, 1700000000000
    )
    second = dispatch_email(
        store, settings, IMEI, ["JAMMING"], [], 42.1, 14.2, 1700000001000
    )

    # L'anteprima locale e' una consegna registrata: il cooldown vale come per
    # gli SMS simulati e l'outbox non accumula lo stesso allarme.
    assert first["status"] == "preview"
    assert second is None
    assert len(store.notification_outbox()) == 1


def test_voice_skips_non_critical_alerts(tmp_path):
    settings = demo_settings(tmp_path)
    store = demo_store(settings)

    result = dispatch_voice(
        store, settings, IMEI, ["SPEED", "GEOFENCE_ENTER"], 42.1, 14.2, 1700000000000
    )

    assert result is None
    assert store.notification_outbox() == []


def test_demo_trigger_endpoint_opens_alert_and_dispatches(tmp_path):
    settings = demo_settings(tmp_path)
    store = demo_store(settings)
    client = TestClient(create_app(settings, store))

    response = client.post(
        "/api/v1/demo/trigger-alarm",
        json={
            "plate": "DEMO-01",
            "alarm_type": "SOS_PANIC_BUTTON",
            "severity": "CRITICAL",
            "lat": 41.9028,
            "lng": 12.4964,
            "speed_kmh": 0,
            "channels": ["email", "sms", "voice_tts"],
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "success"
    assert payload["alarm_type"] == "SOS"
    assert payload["plate"] == "DEMO-01"
    assert {item["channel"] for item in payload["outbox"]} == {
        "email",
        "sms",
        "voice",
    }
    assert store.alerts()[0]["kind"] == "SOS"
    assert store.alerts()[0]["detail"] == "Premuto a 41.90280, 12.49640 · 0 km/h"
    assert "SOS_PANIC_BUTTON" not in store.alerts()[0]["detail"]
    assert len(store.notification_outbox()) == 3


def test_demo_trigger_theft_detail_is_operational_italian(tmp_path):
    settings = demo_settings(tmp_path)
    store = demo_store(settings)
    client = TestClient(create_app(settings, store))

    response = client.post(
        "/api/v1/demo/trigger-alarm",
        json={"plate": "DEMO-01", "alarm_type": "THEFT", "channels": ["sms"]},
    )

    assert response.status_code == 200
    alert = store.alerts()[0]
    assert alert["kind"] == "THEFT"
    assert alert["detail"].startswith("Rilevato in movimento a ")
    assert "THEFT" not in alert["detail"]


def test_demo_trigger_requires_configured_token(tmp_path):
    settings = demo_settings(tmp_path, demo_trigger_token="demo-segreto")
    store = demo_store(settings)
    client = TestClient(create_app(settings, store))
    payload = {"plate": "DEMO-01", "channels": ["sms"]}

    missing = client.post("/api/v1/demo/trigger-alarm", json=payload)
    wrong = client.post(
        "/api/v1/demo/trigger-alarm",
        json=payload,
        headers={"X-Demo-Token": "sbagliato"},
    )
    accepted = client.post(
        "/api/v1/demo/trigger-alarm",
        json=payload,
        headers={"X-Demo-Token": "demo-segreto"},
    )
    bearer = client.post(
        "/api/v1/demo/trigger-alarm",
        json=payload,
        headers={"Authorization": "Bearer demo-segreto"},
    )

    assert missing.status_code == 401
    assert wrong.status_code == 401
    assert accepted.status_code == 200
    assert bearer.status_code == 200


def test_demo_trigger_is_disabled_outside_demo(tmp_path):
    settings = demo_settings(tmp_path, demo_mode=False)
    store = demo_store(settings)
    client = TestClient(create_app(settings, store))

    response = client.post(
        "/api/v1/demo/trigger-alarm", json={"plate": "DEMO-01"}
    )

    assert response.status_code == 404


def test_demo_trigger_rejects_unknown_plate(tmp_path):
    settings = demo_settings(tmp_path)
    store = demo_store(settings)
    client = TestClient(create_app(settings, store))

    response = client.post(
        "/api/v1/demo/trigger-alarm", json={"plate": "AA-001-BB"}
    )

    assert response.status_code == 404
    assert "DEMO-01" in response.json()["detail"]


def test_ingest_dispatch_records_outbox(tmp_path):
    settings = demo_settings(tmp_path)
    store = demo_store(settings)
    record = AvlRecord(
        timestamp_ms=int(time.time() * 1000),
        priority=1,
        longitude=14.2,
        latitude=42.1,
        altitude=100,
        angle=0,
        satellites=9,
        speed=0.0,
        event_id=239,
        io={1: 1, 239: 1, 251: 1, 66: 12400, 67: 4000},
    )

    asyncio.run(IngestServer(settings, store)._evaluate_alerts(IMEI, record))

    rows = store.notification_outbox()
    assert {row["channel"] for row in rows} == {"email", "sms", "voice"}
    assert all(row["status"] in {"preview", "simulated"} for row in rows)
    assert store.alerts()[0]["kind"] == "SOS"
