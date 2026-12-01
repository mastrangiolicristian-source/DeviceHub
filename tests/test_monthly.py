"""Chiusura mensile automatica: creazione, invio e pianificazione."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone

from devicehub.config import Settings
from devicehub.monthly import run_monthly, seconds_until_next
from devicehub.profiles import DeviceProfile
from devicehub.signing import load_or_create_private_key
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"


def seed(store) -> str:
    now = datetime.now(timezone.utc)
    month_end = now.replace(day=1) - timedelta(days=1)
    inside = month_end.replace(day=10, hour=9, minute=0, second=0, microsecond=0)
    ts = int(inside.timestamp() * 1000)
    store.save_records(
        IMEI,
        [
            AvlRecord(
                timestamp_ms=ts,
                priority=1,
                longitude=14.0809,
                latitude=42.3169,
                altitude=110,
                angle=0,
                satellites=9,
                speed=0.0,
                event_id=239,
                io={1: 1, 239: 1, 87: 1_000_000},
            ),
            AvlRecord(
                timestamp_ms=ts + 3_600_000,
                priority=1,
                longitude=14.0815,
                latitude=42.3172,
                altitude=110,
                angle=0,
                satellites=9,
                speed=0.0,
                event_id=239,
                io={1: 1, 239: 1, 87: 1_050_000},
            ),
        ],
        8,
    )
    return month_end.strftime("%Y-%m")


def build(tmp_path, **overrides):
    defaults = {
        "db_path": str(tmp_path / "monthly.db"),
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
    key = load_or_create_private_key(str(tmp_path / "signing.pem"))
    return settings, store, key


def test_run_monthly_creates_and_sends_with_link(tmp_path, monkeypatch):
    settings, store, key = build(tmp_path)
    month = seed(store)
    captured = {}

    def fake_send(settings, snapshot, recipients=None, url=None, attachment=None, display_name=None):
        captured["recipients"] = recipients
        captured["url"] = url
        captured["snapshot"] = snapshot
        captured["attachment"] = attachment
        return recipients

    monkeypatch.setattr("devicehub.monthly.send_report", fake_send)

    result = run_monthly(settings, store, key)

    assert result["status"] == "created"
    assert result["period"] == month
    assert captured["recipients"] == ["cliente@example.it"]
    assert "/r/" in captured["url"]
    assert captured["snapshot"]["period"] == month
    filename, data = captured["attachment"]
    assert filename == f"report-{month}.pdf"
    assert data[:4] == b"%PDF"
    snapshot = store.esg_snapshot(result["id"])
    assert snapshot["signature"]
    assert snapshot["key_fingerprint"] == result["fingerprint"]


def test_run_monthly_does_not_duplicate_or_resend(tmp_path, monkeypatch):
    settings, store, key = build(tmp_path)
    seed(store)
    calls = []

    def fake_send(settings, snapshot, recipients=None, url=None, attachment=None, display_name=None):
        calls.append(snapshot["id"])
        return recipients

    monkeypatch.setattr("devicehub.monthly.send_report", fake_send)

    first = run_monthly(settings, store, key)
    second = run_monthly(settings, store, key)

    assert first["status"] == "created"
    assert second["status"] == "exists"
    assert len(calls) == 1


def test_run_monthly_without_smtp_only_closes(tmp_path):
    settings, store, key = build(tmp_path, smtp_host="")
    seed(store)

    result = run_monthly(settings, store, key)

    assert result["status"] == "created"
    assert result["email"] == "non configurata"


def test_run_monthly_can_skip_email(tmp_path):
    settings, store, key = build(tmp_path, monthly_email=False)
    seed(store)

    result = run_monthly(settings, store, key)

    assert result["status"] == "created"
    assert result["email"] == "disattivata"


def test_seconds_until_next_run():
    now = datetime(2026, 11, 11, 10, 0, tzinfo=timezone.utc)

    assert seconds_until_next(3, now) == 17 * 3600
    assert seconds_until_next(12, now) == 2 * 3600
    assert seconds_until_next(10, now) == 24 * 3600


def test_closed_snapshot_carries_same_payload_shape(tmp_path):
    settings, store, key = build(tmp_path)
    month = seed(store)

    result = run_monthly(settings, store, key)

    import json

    payload = json.loads(store.esg_snapshot(result["id"])["payload"])
    assert payload["period"] == month
    assert "totals" in payload
    assert "devices" in payload
    assert "daily" in payload
