"""PDF del report: generazione, download con sessione e con token, allegato."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.mailer import build_report_message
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
    defaults = {
        "db_path": str(tmp_path / "pdf.db"),
        "session_secret": "k",
        "report_from": "report@example.it",
        "smtp_host": "smtp.example.it",
        "report_recipients": "cliente@example.it",
        "public_base_url": "https://api.example.it",
    }
    defaults.update(overrides)
    settings = replace(Settings.from_env(), **defaults)
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store, settings


def snapshot(client, store) -> int:
    now = datetime.now(timezone.utc)
    month_end = now.replace(day=1) - timedelta(days=1)
    inside = month_end.replace(day=10, hour=9, minute=0, second=0, microsecond=0)
    ts = int(inside.timestamp() * 1000)
    store.save_records(IMEI, [record(ts, 1_000_000), record(ts + 600_000, 1_020_000)], 8)
    return client.post(f"/esg/snapshot?month={month_end.strftime('%Y-%m')}").json()["id"]


def token_of(url: str) -> str:
    return url.rsplit("/", 1)[-1]


def assert_pdf(response) -> None:
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content[:4] == b"%PDF"
    assert b"%%EOF" in response.content[-32:]
    assert "attachment" in response.headers["content-disposition"]


def test_pdf_download_with_session(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)

    response = client.get(f"/esg/snapshots/{snapshot_id}/pdf")

    assert_pdf(response)
    assert ".pdf" in response.headers["content-disposition"]


def test_pdf_requires_session(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)

    assert TestClient(client.app).get(
        f"/esg/snapshots/{snapshot_id}/pdf"
    ).status_code == 401


def test_token_pdf_is_public_until_revoked(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    link = client.post(f"/esg/snapshots/{snapshot_id}/link").json()
    token = token_of(link["url"])
    guest = TestClient(client.app)

    assert_pdf(guest.get(f"/public/report/{token}/pdf"))

    client.post(f"/esg/snapshots/{snapshot_id}/link/revoke")
    assert guest.get(f"/public/report/{token}/pdf").status_code == 404


def test_message_carries_pdf_attachment(tmp_path):
    _, _, settings = build(tmp_path)
    message = build_report_message(
        settings,
        {
            "id": 3,
            "period": "2026-10",
            "created_at": "2026-11-01T08:00:00+00:00",
            "digest": "abc",
            "fingerprint": "efa",
        },
        ["cliente@example.it"],
        attachment=("report-2026-10.pdf", b"%PDF-1.4\n%%EOF\n"),
    )

    attachments = [
        part for part in message.walk()
        if part.get_content_type() == "application/pdf"
    ]
    assert len(attachments) == 1
    assert attachments[0].get_filename() == "report-2026-10.pdf"
    assert attachments[0].get_payload(decode=True).startswith(b"%PDF")


def test_email_send_attaches_pdf(tmp_path, monkeypatch):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    captured = {}

    def fake_send(settings, snapshot, recipients=None, url=None, attachment=None, display_name=None):
        captured["attachment"] = attachment
        return recipients

    monkeypatch.setattr("devicehub.api.send_report", fake_send)

    response = client.post(f"/esg/snapshots/{snapshot_id}/send")

    assert response.status_code == 200
    filename, data = captured["attachment"]
    assert filename.startswith("report-") and filename.endswith(".pdf")
    assert data[:4] == b"%PDF"
