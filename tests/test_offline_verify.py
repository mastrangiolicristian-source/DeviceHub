"""Esportazione dello snapshot e verifica offline con la sola chiave pubblica."""

from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "verify_snapshot.py"
IMEI = "352093086403655"


def build(tmp_path):
    settings = replace(
        Settings.from_env(), db_path=str(tmp_path / "offline.db"), session_secret="k"
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store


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


def export_document(client, store, tmp_path) -> Path:
    now = datetime.now(timezone.utc)
    month_end = now.replace(day=1) - timedelta(days=1)
    inside = month_end.replace(day=10, hour=9, minute=0, second=0, microsecond=0)
    ts = int(inside.timestamp() * 1000)
    store.save_records(
        IMEI, [record(ts, 1_000_000), record(ts + 3_600_000, 1_050_000)], 8
    )
    created = client.post(
        f"/esg/snapshot?month={month_end.strftime('%Y-%m')}"
    ).json()
    document = client.get(f"/esg/snapshots/{created['id']}/export").json()
    path = tmp_path / "snapshot.json"
    path.write_text(json.dumps(document))
    return path


def run(path: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(path), *extra],
        capture_output=True,
        text=True,
        check=False,
    )


def test_export_verifies_offline(tmp_path):
    client, store = build(tmp_path)
    path = export_document(client, store, tmp_path)

    result = run(path)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Impronta SHA-256: integra" in result.stdout
    assert "Firma Ed25519: valida" in result.stdout
    assert "VERIFICATO" in result.stdout


def test_tampered_export_fails(tmp_path):
    client, store = build(tmp_path)
    path = export_document(client, store, tmp_path)
    document = json.loads(path.read_text())
    payload = json.loads(document["payload"])
    payload["totals"]["km"] = payload["totals"]["km"] + 100
    document["payload"] = json.dumps(payload, sort_keys=True)
    path.write_text(json.dumps(document))

    result = run(path)

    assert result.returncode == 1
    assert "ALTERATA" in result.stdout
    assert "NON VERIFICATO" in result.stdout


def test_trusted_public_key_option(tmp_path):
    client, store = build(tmp_path)
    path = export_document(client, store, tmp_path)
    document = json.loads(path.read_text())

    trusted = tmp_path / "trusted.pem"
    trusted.write_text(document["snapshot"]["public_key"])
    result = run(path, "--public-key", str(trusted))
    assert result.returncode == 0, result.stdout
    assert "ok" in result.stdout

    other = Ed25519PrivateKey.generate().public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    other_path = tmp_path / "other.pem"
    other_path.write_bytes(other)
    result = run(path, "--public-key", str(other_path))
    assert result.returncode == 1
    assert "DIVERSA" in result.stdout


def test_export_requires_session(tmp_path):
    client, store = build(tmp_path)
    path = export_document(client, store, tmp_path)
    document = json.loads(path.read_text())
    snapshot_id = document["snapshot"]["id"]

    anonymous = TestClient(client.app)
    assert anonymous.get(f"/esg/snapshots/{snapshot_id}/export").status_code == 401
