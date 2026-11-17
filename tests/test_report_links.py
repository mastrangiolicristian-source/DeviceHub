"""Link con token per il report: creazione, scadenza, revoca e pagina."""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.links import resolve
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"
NODE = shutil.which("node")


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
        "db_path": str(tmp_path / "links.db"),
        "session_secret": "k",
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
    created = client.post(
        f"/esg/snapshot?month={month_end.strftime('%Y-%m')}"
    ).json()
    return created["id"]


def token_of(url: str) -> str:
    return url.rsplit("/", 1)[-1]


def test_link_opens_without_account(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)

    link = client.post(f"/esg/snapshots/{snapshot_id}/link?hours=48").json()

    assert link["url"].startswith("https://api.example.it/r/")
    assert link["expires_at"]

    anonymous = TestClient(client.app)
    data = anonymous.get(f"/public/report/{token_of(link['url'])}")
    assert data.status_code == 200
    body = data.json()
    assert body["digest_ok"] is True
    assert body["signature_ok"] is True
    assert body["snapshot"]["period"]

    page = anonymous.get(f"/r/{token_of(link['url'])}")
    assert page.status_code == 200
    assert token_of(link["url"]) in page.text
    assert "/public/report/" in page.text

    actions = client.get("/audit/admin").json()["actions"]
    assert actions[0]["action"] == "report_link"


def test_link_uses_request_host_when_public_url_missing(tmp_path):
    client, store, _ = build(tmp_path, public_base_url="")
    snapshot_id = snapshot(client, store)

    link = client.post(f"/esg/snapshots/{snapshot_id}/link").json()

    assert link["url"].startswith("http://testserver/r/")


def test_expired_link_is_refused(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    link = client.post(f"/esg/snapshots/{snapshot_id}/link?hours=1").json()

    with store._session() as conn:
        conn.execute(
            "UPDATE report_tokens SET expires_at = ?",
            ("2000-01-01T00:00:00+00:00",),
        )

    anonymous = TestClient(client.app)
    assert anonymous.get(f"/public/report/{token_of(link['url'])}").status_code == 404
    assert anonymous.get(f"/r/{token_of(link['url'])}").status_code == 404


def test_revoked_link_is_refused(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    link = client.post(f"/esg/snapshots/{snapshot_id}/link").json()

    revoked = client.post(f"/esg/snapshots/{snapshot_id}/link/revoke").json()

    assert revoked["revoked"] == 1
    anonymous = TestClient(client.app)
    assert anonymous.get(f"/public/report/{token_of(link['url'])}").status_code == 404


def test_unknown_token_is_refused(tmp_path):
    client, _, _ = build(tmp_path)

    anonymous = TestClient(client.app)
    assert anonymous.get("/public/report/inesistente").status_code == 404
    page = anonymous.get("/r/inesistente")
    assert page.status_code == 404
    assert "Link non valido o scaduto" in page.text


def test_link_requires_manager_or_admin(tmp_path):
    client, store, _ = build(tmp_path)
    store.create_user("spettatore", "password-viewer-1", "viewer")
    snapshot_id = snapshot(client, store)

    viewer = TestClient(client.app)
    assert viewer.post(
        "/auth/login", json={"username": "spettatore", "password": "password-viewer-1"}
    ).status_code == 200
    assert viewer.post(f"/esg/snapshots/{snapshot_id}/link").status_code == 403
    assert viewer.post(f"/esg/snapshots/{snapshot_id}/link/revoke").status_code == 403


def test_send_email_uses_token_link(tmp_path, monkeypatch):
    client, store, _ = build(
        tmp_path,
        smtp_host="smtp.example.it",
        report_from="report@example.it",
        report_recipients="cliente@example.it",
    )
    snapshot_id = snapshot(client, store)
    captured = {}

    def fake_send(settings, snapshot, recipients=None, url=None, attachment=None, display_name=None):
        captured["url"] = url
        return recipients

    monkeypatch.setattr("devicehub.api.send_report", fake_send)

    response = client.post(f"/esg/snapshots/{snapshot_id}/send")

    assert response.status_code == 200
    assert "/r/" in response.json()["link"]
    assert captured["url"] == response.json()["link"]
    assert resolve(store, token_of(captured["url"])) is not None


def test_links_list_shows_usage_and_single_revoke(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    first = client.post(f"/esg/snapshots/{snapshot_id}/link").json()
    second = client.post(f"/esg/snapshots/{snapshot_id}/link").json()
    first_token = token_of(first["url"])
    second_token = token_of(second["url"])

    guest = TestClient(client.app)
    assert guest.get(f"/public/report/{first_token}").status_code == 200

    listing = client.get(f"/esg/snapshots/{snapshot_id}/links").json()
    assert listing["count"] == 2
    used = [link for link in listing["links"] if link["used_count"] == 1]
    assert len(used) == 1
    assert used[0]["last_used_at"]
    assert all(link["expired"] is False for link in listing["links"])

    revoked = client.post(
        f"/esg/snapshots/{snapshot_id}/link/revoke?token_hash={used[0]['token_hash']}"
    ).json()
    assert revoked["revoked"] == 1
    assert guest.get(f"/public/report/{first_token}").status_code == 404
    assert guest.get(f"/public/report/{second_token}").status_code == 200


def test_links_list_is_for_managers(tmp_path):
    client, store, _ = build(tmp_path)
    store.create_user("spettatore", "password-viewer-1", "viewer")
    snapshot_id = snapshot(client, store)

    viewer = TestClient(client.app)
    assert viewer.post(
        "/auth/login", json={"username": "spettatore", "password": "password-viewer-1"}
    ).status_code == 200
    assert viewer.get(f"/esg/snapshots/{snapshot_id}/links").status_code == 403


def test_token_page_script_syntax(tmp_path):
    if NODE is None:
        pytest.skip("node non disponibile")
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    link = client.post(f"/esg/snapshots/{snapshot_id}/link").json()
    html = TestClient(client.app).get(f"/r/{token_of(link['url'])}").text
    code = "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))
    script = tmp_path / "token.js"
    script.write_text(code, encoding="utf-8")
    result = subprocess.run([NODE, "--check", str(script)], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
