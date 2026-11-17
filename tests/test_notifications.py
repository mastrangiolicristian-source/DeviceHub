"""Destinatari per tenant, throttling e ricevute SMS."""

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


def build(tmp_path, **overrides):
    defaults = {
        "db_path": str(tmp_path / "notify.db"),
        "session_secret": "k",
        "sms_receipt_token": "receipt-segreto",
        "alert_cooldown_minutes": 10,
    }
    defaults.update(overrides)
    settings = replace(Settings.from_env(), **defaults)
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
    return client, store, settings


def test_tenant_recipients_are_saved_and_resolved(tmp_path):
    client, store, _ = build(tmp_path)
    tenant_id = store.ensure_tenant("Cliente Due")
    store.set_device_tenant(IMEI, tenant_id)

    response = client.post(
        "/notifications",
        json={"emails": "centrale@cliente.it", "phones": "+393331234567"},
    )

    assert response.status_code == 200
    targets = store.notification_targets(IMEI)
    assert targets["emails"] == "centrale@cliente.it"
    assert targets["phones"] == "+393331234567"
    assert targets["tenant_key"] == str(tenant_id)
    assert client.get("/notifications").json()["phones"] == "+393331234567"


def test_notification_settings_validation_and_scope(tmp_path):
    client, store, _ = build(tmp_path)
    assert client.post(
        "/notifications", json={"emails": "non-una-email", "phones": ""}
    ).status_code == 400
    assert client.post(
        "/notifications", json={"emails": "", "phones": "abc"}
    ).status_code == 400

    store.create_user("occhio", "password-viewer-1", "viewer")
    viewer = TestClient(client.app)
    assert viewer.post(
        "/auth/login", json={"username": "occhio", "password": "password-viewer-1"}
    ).status_code == 200
    assert viewer.get("/notifications").status_code == 200
    assert viewer.post(
        "/notifications", json={"emails": "x@y.it"}
    ).status_code == 403


def test_dispatch_throttling(tmp_path):
    _, store, _ = build(tmp_path)

    assert store.can_dispatch(IMEI, "SPEED", "email", 10) is True
    # Un invio fallito non viene marcato: il canale resta libero.
    assert store.can_dispatch(IMEI, "SPEED", "email", 10) is True
    store.mark_dispatched(IMEI, "SPEED", "email")
    assert store.can_dispatch(IMEI, "SPEED", "email", 10) is False
    assert store.can_dispatch(IMEI, "SPEED", "sms", 10) is True
    assert store.can_dispatch(IMEI, "THEFT", "email", 10) is True


def test_outbox_is_tenant_scoped_and_does_not_expose_tokens(tmp_path):
    client, store, _ = build(tmp_path, sms_token="token-segreto")
    store.record_notification_outbox(
        imei=IMEI,
        channel="sms",
        provider="twilio",
        mode="simulated",
        recipients="+39333",
        subject=None,
        body="Allarme SOS",
        status="simulated",
    )
    admin = client.get("/notifications/outbox")
    assert admin.status_code == 200
    assert admin.json()["items"][0]["body"] == "Allarme SOS"
    assert "token-segreto" not in admin.text
    channels = client.get("/notifications").json()["channels"]
    assert "token-segreto" not in str(channels)

    tenant_id = store.ensure_tenant("Cliente Outbox")
    store.set_device_tenant(IMEI, tenant_id)
    store.record_notification_outbox(
        imei=IMEI,
        channel="voice",
        provider="twilio_voice",
        mode="simulated",
        recipients="+39333",
        subject=None,
        body="Chiamata simulata",
        status="simulated",
    )
    store.create_user("outbox.manager", "password-manager-1", "manager", tenant_id)
    manager = TestClient(client.app)
    assert manager.post(
        "/auth/login",
        json={"username": "outbox.manager", "password": "password-manager-1"},
    ).status_code == 200
    visible = manager.get("/notifications/outbox").json()["items"]
    assert len(visible) == 1
    assert visible[0]["channel"] == "voice"

    store.create_user("outbox.viewer", "password-viewer-1", "viewer", tenant_id)
    viewer = TestClient(client.app)
    assert viewer.post(
        "/auth/login",
        json={"username": "outbox.viewer", "password": "password-viewer-1"},
    ).status_code == 200
    assert viewer.get("/notifications/outbox").status_code == 403


def test_sms_receipt_webhook(tmp_path):
    client, _, _ = build(tmp_path)

    unauthorized = client.post("/sms/receipts", json={"id": "m1", "status": "delivered"})
    assert unauthorized.status_code == 403

    accepted = client.post(
        "/sms/receipts",
        json={"id": "m1", "to": "+39333", "status": "delivered"},
        headers={"X-Receipt-Token": "receipt-segreto"},
    )
    assert accepted.status_code == 200
    receipts = client.get("/sms/receipts").json()["receipts"]
    assert receipts[0]["provider_id"] == "m1"
    assert receipts[0]["status"] == "delivered"


def test_receipts_disabled_without_token(tmp_path):
    client, _, _ = build(tmp_path, sms_receipt_token="")

    response = client.post(
        "/sms/receipts", json={"id": "m1"}, headers={"X-Receipt-Token": ""}
    )

    assert response.status_code == 503
