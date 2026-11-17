"""Protezione dei link: limite di aperture e blocco per indirizzo."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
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
        "db_path": str(tmp_path / "guard.db"),
        "session_secret": "k",
        "link_attempt_limit": 3,
        "link_block_minutes": 15,
        "link_max_uses": 25,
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


def test_max_uses_is_enforced(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    link = client.post(
        f"/esg/snapshots/{snapshot_id}/link?max_uses=1"
    ).json()
    token = token_of(link["url"])
    guest = TestClient(client.app)

    assert link["max_uses"] == 1
    assert guest.get(f"/public/report/{token}").status_code == 200
    assert guest.get(f"/public/report/{token}").status_code == 410
    page = guest.get(f"/r/{token}")
    assert page.status_code == 410
    assert "massimo di aperture" in page.text

    listed = client.get(f"/esg/snapshots/{snapshot_id}/links").json()["links"][0]
    assert listed["used_count"] == 1
    assert listed["max_uses"] == 1


def test_repeated_invalid_tokens_block_the_address(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    valid = client.post(f"/esg/snapshots/{snapshot_id}/link").json()
    guest = TestClient(client.app)

    assert guest.get("/public/report/inesistente-1").status_code == 404
    assert guest.get("/public/report/inesistente-2").status_code == 404
    assert guest.get("/public/report/inesistente-3").status_code == 429
    assert guest.get(f"/public/report/{token_of(valid['url'])}").status_code == 429
    assert guest.get(f"/r/{token_of(valid['url'])}").status_code == 429


def test_forwarded_ip_is_used_behind_a_proxy(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    link = client.post(f"/esg/snapshots/{snapshot_id}/link").json()
    guest = TestClient(client.app)
    bad = {"X-Real-IP": "203.0.113.7"}
    other = {"X-Real-IP": "198.51.100.9"}

    assert guest.get("/public/report/nope-1", headers=bad).status_code == 404
    assert guest.get("/public/report/nope-2", headers=bad).status_code == 404
    assert guest.get("/public/report/nope-3", headers=bad).status_code == 429
    assert guest.get(f"/public/report/{token_of(link['url'])}", headers=other).status_code == 200


def test_admin_can_unblock_an_address(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    link = client.post(f"/esg/snapshots/{snapshot_id}/link").json()
    guest = TestClient(client.app)
    blocked = {"X-Real-IP": "203.0.113.9"}

    for token in ("n1", "n2", "n3"):
        guest.get(f"/public/report/{token}", headers=blocked)
    assert guest.get(
        f"/public/report/{token_of(link['url'])}", headers=blocked
    ).status_code == 429

    listed = client.get("/links/blocked").json()
    entry = [item for item in listed["blocks"] if item["ip"] == "203.0.113.9"][0]
    assert entry["blocked"] is True
    assert entry["failures"] == 3

    assert client.post("/links/unblock?ip=203.0.113.9").status_code == 200
    assert client.get("/links/blocked").json()["count"] == 0
    assert guest.get(
        f"/public/report/{token_of(link['url'])}", headers=blocked
    ).status_code == 200
    actions = client.get("/audit/admin").json()["actions"]
    assert actions[0]["action"] == "link_unblock"
    assert actions[0]["target"] == "203.0.113.9"


def test_only_admin_can_list_or_unblock(tmp_path):
    client, store, _ = build(tmp_path)
    store.create_user("capo", "password-capo-1", "manager")
    manager = TestClient(client.app)
    assert manager.post(
        "/auth/login", json={"username": "capo", "password": "password-capo-1"}
    ).status_code == 200

    assert manager.get("/links/blocked").status_code == 403
    assert manager.post("/links/unblock?ip=1.2.3.4").status_code == 403


def test_success_clears_the_failure_counter(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    link = client.post(f"/esg/snapshots/{snapshot_id}/link").json()
    guest = TestClient(client.app)

    assert guest.get("/public/report/inesistente-a").status_code == 404
    assert guest.get("/public/report/inesistente-b").status_code == 404
    assert guest.get(f"/public/report/{token_of(link['url'])}").status_code == 200
    assert guest.get("/public/report/inesistente-c").status_code == 404
    assert guest.get("/public/report/inesistente-d").status_code == 404
    assert guest.get("/public/report/inesistente-e").status_code == 429
