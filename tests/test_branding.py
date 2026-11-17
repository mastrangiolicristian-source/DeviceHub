"""Branding del report: nome, colore, logo e isolamento per cliente."""

from __future__ import annotations

import base64
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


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
    defaults = {"db_path": str(tmp_path / "brand.db"), "session_secret": "k"}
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


def test_default_branding(tmp_path):
    client, _, settings = build(tmp_path)

    data = client.get("/branding").json()

    assert data["display_name"] == settings.company
    assert data["primary_color"] == "#0e7490"
    assert data["has_logo"] is False


def test_update_branding_changes_pdf_and_is_audited(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    before = client.get(f"/esg/snapshots/{snapshot_id}/pdf").content

    response = client.post(
        "/branding",
        json={"display_name": "Acme Flotte", "primary_color": "#B91C1C"},
    )

    assert response.status_code == 200
    assert response.json()["primary_color"] == "#b91c1c"
    data = client.get("/branding").json()
    assert data["display_name"] == "Acme Flotte"
    after = client.get(f"/esg/snapshots/{snapshot_id}/pdf").content
    assert after != before
    actions = client.get("/audit/admin").json()["actions"]
    assert actions[0]["action"] == "branding_update"
    assert "b91c1c" in actions[0]["detail"]


def test_invalid_colour_is_rejected(tmp_path):
    client, _, _ = build(tmp_path)

    response = client.post(
        "/branding", json={"display_name": "X", "primary_color": "rosso"}
    )

    assert response.status_code == 400
    assert "colore" in response.json()["detail"]


def test_logo_upload_and_removal(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot_id = snapshot(client, store)
    before = client.get(f"/esg/snapshots/{snapshot_id}/pdf").content

    uploaded = client.post(
        "/branding/logo", content=PNG, headers={"Content-Type": "image/png"}
    )

    assert uploaded.status_code == 200
    assert client.get("/branding").json()["has_logo"] is True
    with_logo = client.get(f"/esg/snapshots/{snapshot_id}/pdf").content
    assert with_logo[:4] == b"%PDF"
    assert len(with_logo) > len(before)

    removed = client.delete("/branding/logo")
    assert removed.status_code == 200
    assert client.get("/branding").json()["has_logo"] is False


def test_logo_validation(tmp_path):
    client, _, _ = build(tmp_path)

    wrong_type = client.post(
        "/branding/logo", content=PNG, headers={"Content-Type": "text/plain"}
    )
    assert wrong_type.status_code == 400

    wrong_content = client.post(
        "/branding/logo", content=b"non un png", headers={"Content-Type": "image/png"}
    )
    assert wrong_content.status_code == 400

    too_big = client.post(
        "/branding/logo",
        content=b"x" * (513 * 1024),
        headers={"Content-Type": "image/png"},
    )
    assert too_big.status_code == 413


def test_viewer_cannot_change_branding(tmp_path):
    client, store, _ = build(tmp_path)
    store.create_user("spettatore", "password-viewer-1", "viewer")
    viewer = TestClient(client.app)
    assert viewer.post(
        "/auth/login", json={"username": "spettatore", "password": "password-viewer-1"}
    ).status_code == 200

    assert viewer.post("/branding", json={"display_name": "X"}).status_code == 403
    assert viewer.post(
        "/branding/logo", content=PNG, headers={"Content-Type": "image/png"}
    ).status_code == 403
    assert viewer.delete("/branding/logo").status_code == 403


def test_preview_uses_unsaved_values(tmp_path):
    client, store, settings = build(tmp_path)
    snapshot(client, store)

    plain = client.get("/branding/preview.pdf")
    assert plain.status_code == 200
    assert plain.headers["content-type"].startswith("application/pdf")
    assert plain.content[:4] == b"%PDF"

    custom = client.get(
        "/branding/preview.pdf?display_name=Anteprima%20Rossi&primary_color=%23b91c1c"
    )
    assert custom.status_code == 200
    assert custom.content != plain.content
    assert client.get("/branding").json()["display_name"] == settings.company


def test_preview_needs_a_snapshot(tmp_path):
    client, _, _ = build(tmp_path)

    response = client.get("/branding/preview.pdf")

    assert response.status_code == 404
    assert "snapshot" in response.json()["detail"]


def test_preview_rejects_invalid_colour(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot(client, store)

    assert client.get(
        "/branding/preview.pdf?primary_color=rosso"
    ).status_code == 400


def test_viewer_cannot_preview(tmp_path):
    client, store, _ = build(tmp_path)
    snapshot(client, store)
    store.create_user("occhio", "password-viewer-1", "viewer")
    viewer = TestClient(client.app)
    assert viewer.post(
        "/auth/login", json={"username": "occhio", "password": "password-viewer-1"}
    ).status_code == 200

    assert viewer.get("/branding/preview.pdf").status_code == 403


def test_branding_is_per_tenant(tmp_path):
    client, store, settings = build(tmp_path)
    tenant_id = store.ensure_tenant("Cliente Due")
    store.create_user("capo", "password-capo-1", "manager", tenant_id)
    manager = TestClient(client.app)
    assert manager.post(
        "/auth/login", json={"username": "capo", "password": "password-capo-1"}
    ).status_code == 200

    assert manager.get("/branding").json()["display_name"] == settings.company
    assert manager.post(
        "/branding",
        json={"display_name": "Cliente Due Trasporti", "primary_color": "#065f46"},
    ).status_code == 200

    assert manager.get("/branding").json()["display_name"] == "Cliente Due Trasporti"
    assert client.get("/branding").json()["display_name"] == settings.company
