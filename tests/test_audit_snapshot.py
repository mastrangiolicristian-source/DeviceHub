"""Audit amministrativo e snapshot ESG mensili sigillati."""

from __future__ import annotations

import time
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"


def build(tmp_path):
    settings = replace(
        Settings.from_env(), db_path=str(tmp_path / "snap.db"), session_secret="k"
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    store.create_user("admin", "password-admin-1", "admin")
    store.create_user("capo", "password-capo-1", "manager")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store


def previous_month() -> tuple[str, int]:
    now = datetime.now(timezone.utc)
    month_end = now.replace(day=1) - timedelta(days=1)
    period = month_end.strftime("%Y-%m")
    inside = month_end.replace(day=10, hour=9, minute=0, second=0, microsecond=0)
    return period, int(inside.timestamp() * 1000)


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


def test_snapshot_freezes_the_month(tmp_path):
    client, store = build(tmp_path)
    period, ts = previous_month()
    store.save_records(
        IMEI, [record(ts, 1_000_000), record(ts + 3_600_000, 1_050_000)], 8
    )

    created = client.post(f"/esg/snapshot?month={period}")

    assert created.status_code == 200
    data = created.json()
    assert data["period"] == period
    assert len(data["digest"]) == 64

    opened = client.get(f"/esg/snapshots/{data['id']}").json()
    assert opened["verified"] is True
    assert opened["report"]["totals"]["km"] == pytest.approx(50.0)
    assert opened["report"]["totals"]["liters"] == pytest.approx(4.0)
    assert opened["report"]["period"] == period

    # Il mese e' chiuso una volta sola.
    assert client.post(f"/esg/snapshot?month={period}").status_code == 409

    listed = client.get("/esg/snapshots").json()
    assert listed["count"] == 1
    assert listed["snapshots"][0]["period"] == period


def test_snapshot_survives_later_param_changes(tmp_path):
    client, store = build(tmp_path)
    period, ts = previous_month()
    store.save_records(
        IMEI, [record(ts, 1_000_000), record(ts + 3_600_000, 1_050_000)], 8
    )
    snapshot_id = client.post(f"/esg/snapshot?month={period}").json()["id"]
    before = client.get(f"/esg/snapshots/{snapshot_id}").json()["report"]

    client.post(f"/devices/{IMEI}/esg?fuel_l_per_100km=20&co2_kg_per_liter=3")

    after = client.get(f"/esg/snapshots/{snapshot_id}").json()["report"]
    assert after == before
    assert after["totals"]["liters"] == pytest.approx(4.0)


def test_snapshot_digest_detects_tampering(tmp_path):
    client, store = build(tmp_path)
    period, ts = previous_month()
    store.save_records(
        IMEI, [record(ts, 1_000_000), record(ts + 3_600_000, 1_010_000)], 8
    )
    snapshot_id = client.post(f"/esg/snapshot?month={period}").json()["id"]

    with store._session() as conn:
        conn.execute(
            "UPDATE esg_snapshots SET payload = ? WHERE id = ?",
            ('{"totals": {"km": 999}}', snapshot_id),
        )

    data = client.get(f"/esg/snapshots/{snapshot_id}").json()
    assert data["verified"] is False


def test_snapshot_rejects_future_months_and_non_admins(tmp_path):
    client, _ = build(tmp_path)
    future = (datetime.now(timezone.utc).replace(day=1) + timedelta(days=40)).strftime(
        "%Y-%m"
    )
    assert client.post(f"/esg/snapshot?month={future}").status_code == 400
    assert client.post("/esg/snapshot?month=2026-13").status_code == 400

    capo = TestClient(client.app)
    assert capo.post(
        "/auth/login", json={"username": "capo", "password": "password-capo-1"}
    ).status_code == 200
    assert capo.post("/esg/snapshot").status_code == 403
    assert capo.get("/audit/admin").status_code == 403


def test_admin_actions_are_recorded(tmp_path):
    client, store = build(tmp_path)

    client.post(
        "/users",
        json={
            "username": "gamma",
            "password": "password-gamma-1",
            "role": "viewer",
            "tenant": "Gamma",
        },
    )
    client.post("/users/gamma/password", json={"password": "password-gamma-2"})
    client.post("/users/gamma/unlock")
    client.post("/users/gamma/active?active=false")

    actions = client.get("/audit/admin").json()["actions"]
    names = [item["action"] for item in actions]

    assert names[:4] == [
        "user_deactivate",
        "user_unlock",
        "password_reset",
        "user_create",
    ]
    assert all(item["actor"] == "admin" for item in actions)
    assert actions[3]["target"] == "gamma"


def test_esg_param_change_is_audited(tmp_path):
    client, store = build(tmp_path)
    store.save_records(
        IMEI, [record(int(time.time() * 1000), 0)], 8
    )

    client.post(f"/devices/{IMEI}/esg?fuel_l_per_100km=9.5")

    actions = client.get("/audit/admin").json()["actions"]
    entry = actions[0]
    assert entry["action"] == "esg_params"
    assert entry["target"] == IMEI
    assert "9.5" in entry["detail"]


def test_dashboard_contains_snapshot_and_audit_panels(tmp_path):
    client, _ = build(tmp_path)

    page = client.get("/").text

    assert "snap-body" in page
    assert "admin-audit-body" in page
    assert "createSnapshot" in page
    assert "loadAdminActions" in page
