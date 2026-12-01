"""Invio del report mensile per email e endpoint dedicato."""

from __future__ import annotations

import base64
import json
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.mailer import build_report_message, report_url
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"


def record(ts_ms: int, odometer_m: int) -> AvlRecord:
    return AvlRecord(
        timestamp_ms=ts_ms,
        priority=1,
        longitude=14.0809,
        latitude=42.3169,
        altitude=110,
        angle=0,
        satellites=9,
        speed=0.0,
        event_id=239,
        io={1: 1, 239: 1, 87: odometer_m},
    )


def build(tmp_path, **overrides):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "mail.db"),
        session_secret="k",
        **overrides,
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store, settings


def make_snapshot(client, store) -> int:
    now = datetime.now(timezone.utc)
    month_end = now.replace(day=1) - timedelta(days=1)
    inside = month_end.replace(day=10, hour=9, minute=0, second=0, microsecond=0)
    ts = int(inside.timestamp() * 1000)
    store.save_records(IMEI, [record(ts, 1_000_000), record(ts + 600_000, 1_020_000)], 8)
    created = client.post(
        f"/esg/snapshot?month={month_end.strftime('%Y-%m')}"
    ).json()
    return created["id"]


def test_message_has_link_subject_and_fingerprint(tmp_path):
    _, _, settings = build(
        tmp_path,
        company="Acme Flotte",
        public_base_url="https://api.example.it",
        report_from="report@example.it",
    )

    message = build_report_message(
        settings,
        {
            "id": 7,
            "period": "2026-10",
            "created_at": "2026-11-01T08:00:00+00:00",
            "digest": "abc123",
            "fingerprint": "efa108e3",
        },
        ["cliente@example.it"],
    )

    assert message["Subject"] == "Report mensile flotta 2026-10 - Acme Flotte"
    assert message["To"] == "cliente@example.it"
    body = message.get_body(preferencelist=("plain",)).get_content()
    assert "https://api.example.it/report/7" in body
    assert "abc123" in body
    assert "efa108e3" in body


def test_report_url_falls_back_to_local_api(tmp_path):
    _, _, settings = build(tmp_path, public_base_url="")

    assert report_url(settings, 3) == f"http://{settings.api_host}:{settings.api_port}/report/3"


def test_send_endpoint_uses_configured_recipients(tmp_path, monkeypatch):
    client, store, _ = build(
        tmp_path,
        smtp_host="smtp.example.it",
        report_from="report@example.it",
        report_recipients="cliente@example.it",
        public_base_url="https://api.example.it",
    )
    snapshot_id = make_snapshot(client, store)
    sent = {}

    def fake_send(settings, snapshot, recipients=None, url=None, attachment=None, display_name=None):
        sent["snapshot"] = snapshot
        sent["recipients"] = recipients
        sent["url"] = url
        return recipients

    monkeypatch.setattr("devicehub.api.send_report", fake_send)

    response = client.post(f"/esg/snapshots/{snapshot_id}/send")

    assert response.status_code == 200
    assert response.json()["recipients"] == ["cliente@example.it"]
    assert sent["snapshot"]["id"] == snapshot_id
    actions = client.get("/audit/admin").json()["actions"]
    assert actions[0]["action"] == "esg_report_sent"
    assert "cliente@example.it" in actions[0]["detail"]


def test_send_endpoint_accepts_explicit_recipients(tmp_path, monkeypatch):
    client, store, _ = build(
        tmp_path, smtp_host="smtp.example.it", report_from="report@example.it"
    )
    snapshot_id = make_snapshot(client, store)
    sent = {}

    def fake_send(settings, snapshot, recipients=None, url=None, attachment=None, display_name=None):
        sent["recipients"] = recipients
        sent["url"] = url
        return recipients

    monkeypatch.setattr("devicehub.api.send_report", fake_send)

    response = client.post(
        f"/esg/snapshots/{snapshot_id}/send?to=uno@example.it,due@example.it"
    )

    assert response.status_code == 200
    assert sent["recipients"] == ["uno@example.it", "due@example.it"]


def test_send_endpoint_rejects_invalid_address(tmp_path):
    client, store, _ = build(
        tmp_path, smtp_host="smtp.example.it", report_from="report@example.it"
    )
    snapshot_id = make_snapshot(client, store)

    response = client.post(f"/esg/snapshots/{snapshot_id}/send?to=non-un-indirizzo")

    assert response.status_code == 400
    assert "non validi" in response.json()["detail"]


def test_send_endpoint_503_without_smtp(tmp_path, monkeypatch):
    client, store, _ = build(tmp_path, report_recipients="cliente@example.it")
    snapshot_id = make_snapshot(client, store)

    response = client.post(f"/esg/snapshots/{snapshot_id}/send")

    assert response.status_code == 503
    assert "DEVICEHUB_SMTP_HOST" in response.json()["detail"]


def test_send_endpoint_is_for_admin_and_manager(tmp_path):
    client, store, _ = build(
        tmp_path, smtp_host="smtp.example.it", report_from="report@example.it"
    )
    store.create_user("spettatore", "password-viewer-1", "viewer")
    snapshot_id = make_snapshot(client, store)

    viewer = TestClient(client.app)
    assert viewer.post(
        "/auth/login", json={"username": "spettatore", "password": "password-viewer-1"}
    ).status_code == 200
    assert viewer.post(f"/esg/snapshots/{snapshot_id}/send").status_code == 403
