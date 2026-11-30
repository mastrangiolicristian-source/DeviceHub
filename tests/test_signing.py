"""Firma Ed25519 degli snapshot e report mensile stampabile."""

from __future__ import annotations

import base64
import os
import stat
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest
from cryptography.hazmat.primitives import serialization
from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.profiles import DeviceProfile
from devicehub.signing import load_or_create_private_key
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"


def test_signing_key_is_private(tmp_path):
    path = tmp_path / "key.pem"
    load_or_create_private_key(str(path))
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    path.chmod(0o644)
    load_or_create_private_key(str(path))
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


def build(tmp_path):
    settings = replace(
        Settings.from_env(), db_path=str(tmp_path / "sign.db"), session_secret="k"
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


def make_snapshot(client, store) -> int:
    period, ts = previous_month()
    store.save_records(
        IMEI, [record(ts, 1_000_000), record(ts + 3_600_000, 1_050_000)], 8
    )
    created = client.post(f"/esg/snapshot?month={period}")
    assert created.status_code == 200
    return created.json()["id"]


def test_snapshot_is_signed_and_verifiable(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = make_snapshot(client, store)

    data = client.get(f"/esg/snapshots/{snapshot_id}").json()

    assert data["digest_ok"] is True
    assert data["signature_ok"] is True
    assert data["verified"] is True
    assert data["snapshot"]["fingerprint"]

    # Verifica indipendente, con la sola chiave pubblica.
    public = serialization.load_pem_public_key(
        data["snapshot"]["public_key"].encode()
    )
    payload = client.get(f"/esg/snapshots/{snapshot_id}").json()  # stessa vista
    public.verify(
        base64.b64decode(data["snapshot"]["signature"]),
        _canonical(store, snapshot_id).encode(),
    )


def _canonical(store, snapshot_id: int) -> str:
    return store.esg_snapshot(snapshot_id)["payload"]


def test_tampered_payload_breaks_digest_and_signature(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = make_snapshot(client, store)

    with store._session() as conn:
        conn.execute(
            "UPDATE esg_snapshots SET payload = ? WHERE id = ?",
            ('{"totals": {"km": 1}}', snapshot_id),
        )

    data = client.get(f"/esg/snapshots/{snapshot_id}").json()

    assert data["digest_ok"] is False
    assert data["signature_ok"] is False
    assert data["verified"] is False


def test_tampered_signature_is_detected(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = make_snapshot(client, store)

    with store._session() as conn:
        conn.execute(
            "UPDATE esg_snapshots SET signature = ? WHERE id = ?",
            (base64.b64encode(b"x" * 64).decode(), snapshot_id),
        )

    data = client.get(f"/esg/snapshots/{snapshot_id}").json()

    assert data["digest_ok"] is True
    assert data["signature_ok"] is False


def test_public_key_endpoint_matches_snapshot_key(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = make_snapshot(client, store)

    key = client.get("/esg/public-key").json()
    snapshot = client.get(f"/esg/snapshots/{snapshot_id}").json()["snapshot"]

    assert "BEGIN PUBLIC KEY" in key["public_key"]
    assert key["public_key"] == snapshot["public_key"]
    assert key["fingerprint"] == snapshot["fingerprint"]


@pytest.mark.skipif(
    os.name == "nt", reason="I permessi POSIX 600 non si applicano su Windows"
)
def test_private_key_file_is_created_owner_only(tmp_path):
    client, _, settings = build(tmp_path)
    key_file = tmp_path / "sign.db"

    path = key_file.with_name("esg-signing-key.pem")

    assert path.exists()
    assert oct(path.stat().st_mode)[-3:] == "600"
    assert "PRIVATE KEY" in path.read_text()


def test_report_page_renders_for_snapshot(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = make_snapshot(client, store)

    page = client.get(f"/report/{snapshot_id}")

    assert page.status_code == 200
    assert "Report mensile congelato" in page.text
    assert f"const SNAPSHOT_ID = {snapshot_id};" in page.text
    assert "kpi-co2" in page.text
    assert "__SNAPSHOT_ID__" not in page.text
