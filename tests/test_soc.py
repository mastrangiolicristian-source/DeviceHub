"""Allarmi SOC: apertura da jamming, deduplica, presa in carico, audit."""

from __future__ import annotations

import asyncio
from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.ingest import IngestServer
from devicehub.simulator import make_record
from devicehub.store import TelemetryStore

IMEI = "352093086403655"


class FakeRecord:
    def __init__(
        self,
        io: dict,
        ts_ms: int = 1000,
        latitude: float = 42.0,
        longitude: float = 14.0,
        speed: float = 0.0,
    ) -> None:
        self.io = io
        self.timestamp_ms = ts_ms
        self.latitude = latitude
        self.longitude = longitude
        self.speed = speed


def build(tmp_path):
    settings = replace(
        Settings.from_env(), db_path=str(tmp_path / "soc.db"), session_secret="k"
    )
    store = TelemetryStore(settings.db_path)
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store, IngestServer(settings, store)))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store, settings


def test_jamming_opens_one_alert(tmp_path):
    _, store, settings = build(tmp_path)
    server = IngestServer(settings, store)

    asyncio.run(server._evaluate_alerts(IMEI, FakeRecord({249: 1})))
    asyncio.run(server._evaluate_alerts(IMEI, FakeRecord({249: 1})))

    alerts = store.alerts(open_only=True)
    assert len(alerts) == 1
    assert alerts[0]["kind"] == "JAMMING"
    assert alerts[0]["severity"] == "CRITICAL"
    assert alerts[0]["imei"] == IMEI


def test_jamming_alert_reopens_after_ack(tmp_path):
    _, store, _ = build(tmp_path)
    store.raise_alert(IMEI, "JAMMING", "CRITICAL", "primo", 1000)
    first = store.alerts()[0]
    assert store.acknowledge_alert(first["id"], "operatore") is True

    assert store.raise_alert(IMEI, "JAMMING", "CRITICAL", "secondo", 2000) is True
    assert len(store.alerts(open_only=True)) == 1


def test_alerts_api_and_ack(tmp_path):
    client, store, _ = build(tmp_path)
    store.save_records(IMEI, [make_record(42.3, 14.1, 0.0, 1000)], 8)
    store.raise_alert(IMEI, "JAMMING", "CRITICAL", "interferenza", 1000)

    payload = client.get("/alerts?open_only=true").json()
    assert payload["count"] == 1
    alert_id = payload["alerts"][0]["id"]

    ack = client.post(f"/alerts/{alert_id}/ack")
    assert ack.status_code == 200
    assert ack.json()["acknowledged_by"] == "admin"
    assert client.get("/alerts?open_only=true").json()["count"] == 0
    assert client.post(f"/alerts/{alert_id}/ack").status_code == 409
    assert client.post("/alerts/9999/ack").status_code == 404


def test_audit_endpoint_lists_commands(tmp_path):
    client, store, _ = build(tmp_path)
    store.save_records(IMEI, [make_record(42.3, 14.1, 0.0, 1000)], 8)
    store.record_command(IMEI, "BLOCK", "setdigout 11?", "operatore", True, "OK")

    payload = client.get("/commands").json()

    assert payload["count"] == 1
    assert payload["commands"][0]["requested_by"] == "operatore"
    assert payload["commands"][0]["command"] == "setdigout 11?"


def test_soc_tab_is_operational_not_pending(tmp_path):
    client, _, _ = build(tmp_path)

    page = client.get("/").text

    assert 'id="tab-soc"' in page
    assert "Prendi in carico" in page
    assert "Serve il modello allarmi" not in page
