"""Rotazione della chiave di firma e conservazione delle chiavi pubbliche."""

from __future__ import annotations

import os
import time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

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
        Settings.from_env(), db_path=str(tmp_path / "keys.db"), session_secret="k"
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
    return client, store, settings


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


def seed_previous_month(store) -> str:
    now = datetime.now(timezone.utc)
    month_end = now.replace(day=1) - timedelta(days=1)
    inside = month_end.replace(day=10, hour=9, minute=0, second=0, microsecond=0)
    ts = int(inside.timestamp() * 1000)
    store.save_records(IMEI, [record(ts, 1_000_000), record(ts + 3_600_000, 1_050_000)], 8)
    return month_end.strftime("%Y-%m")


def seed_current_month(store) -> str:
    ts = int(time.time() * 1000) - 60_000
    store.save_records(IMEI, [record(ts, 2_000_000), record(ts + 30_000, 2_010_000)], 8)
    return datetime.now(timezone.utc).strftime("%Y-%m")


def test_key_is_registered_at_startup(tmp_path):
    client, store, _ = build(tmp_path)

    keys = client.get("/esg/signing-keys").json()["keys"]

    assert len(keys) == 1
    assert keys[0]["active"] == 1
    assert keys[0]["created_by"] is None
    assert keys[0]["snapshots"] == 0


def test_rotation_keeps_closed_snapshots_verifiable(tmp_path):
    client, store, _ = build(tmp_path)
    old_fp = client.get("/esg/public-key").json()["fingerprint"]
    first_month = seed_previous_month(store)
    first = client.post(f"/esg/snapshot?month={first_month}").json()["id"]

    rotated = client.post("/esg/signing-key/rotate").json()

    assert rotated["previous"] == old_fp
    assert rotated["fingerprint"] != old_fp

    second_month = seed_current_month(store)
    second = client.post(f"/esg/snapshot?month={second_month}").json()["id"]

    first_detail = client.get(f"/esg/snapshots/{first}").json()
    second_detail = client.get(f"/esg/snapshots/{second}").json()

    assert first_detail["signature_ok"] is True
    assert first_detail["snapshot"]["fingerprint"] == old_fp
    assert second_detail["signature_ok"] is True
    assert second_detail["snapshot"]["fingerprint"] == rotated["fingerprint"]

    keys = client.get("/esg/signing-keys").json()["keys"]
    assert len(keys) == 2
    active = [key for key in keys if key["active"] == 1]
    retired = [key for key in keys if key["active"] == 0]
    assert len(active) == 1 and len(retired) == 1
    assert active[0]["fingerprint"] == rotated["fingerprint"]
    assert retired[0]["snapshots"] == 1
    assert retired[0]["retired_at"] is not None


@pytest.mark.skipif(
    os.name == "nt", reason="I permessi POSIX 600 non si applicano su Windows"
)
def test_rotation_archives_previous_private_key(tmp_path):
    client, _, settings = build(tmp_path)
    key_file = Path(settings.db_path).with_name("esg-signing-key.pem")
    before = key_file.read_text()

    rotated = client.post("/esg/signing-key/rotate").json()

    archive = Path(rotated["archived_to"])
    assert archive.exists()
    assert archive.read_text() == before
    assert oct(archive.stat().st_mode)[-3:] == "600"
    assert key_file.read_text() != before


def test_rotation_is_admin_only(tmp_path):
    client, store, _ = build(tmp_path)
    capo = TestClient(client.app)
    assert capo.post(
        "/auth/login", json={"username": "capo", "password": "password-capo-1"}
    ).status_code == 200

    assert capo.post("/esg/signing-key/rotate").status_code == 403
    assert capo.get("/esg/signing-keys").status_code == 403


def test_rotation_is_audited(tmp_path):
    client, store, _ = build(tmp_path)
    rotated = client.post("/esg/signing-key/rotate").json()

    actions = client.get("/audit/admin").json()["actions"]

    assert actions[0]["action"] == "signing_key_rotate"
    assert actions[0]["target"] == rotated["fingerprint"]
    assert actions[0]["actor"] == "admin"


def test_legacy_snapshots_get_fingerprint_backfilled(tmp_path):
    client, store, settings = build(tmp_path)
    month = seed_previous_month(store)
    snapshot_id = client.post(f"/esg/snapshot?month={month}").json()["id"]
    with store._session() as conn:
        conn.execute(
            "UPDATE esg_snapshots SET key_fingerprint = NULL WHERE id = ?",
            (snapshot_id,),
        )

    fresh_store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    restarted = TestClient(create_app(settings, fresh_store))
    assert restarted.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200

    detail = restarted.get(f"/esg/snapshots/{snapshot_id}").json()
    assert detail["signature_ok"] is True
    keys = restarted.get("/esg/signing-keys").json()["keys"]
    assert sum(key["snapshots"] for key in keys) == 1


def test_dashboard_has_key_panel(tmp_path):
    client, _, _ = build(tmp_path)

    page = client.get("/").text

    assert "keys-body" in page
    assert "rotateKey" in page
    assert "Ruota chiave" in page
