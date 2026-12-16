"""Missioni, timeline tappe, ETA/distanza e override manuale."""

from __future__ import annotations

import time
from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"


def record(ts_ms: int, latitude: float, longitude: float, speed: float = 30.0) -> AvlRecord:
    return AvlRecord(
        timestamp_ms=ts_ms,
        priority=1,
        longitude=longitude,
        latitude=latitude,
        altitude=100,
        angle=0,
        satellites=9,
        speed=speed,
        event_id=239,
        io={1: 1, 239: 1, 87: 1000, 84: 845, 89: 68},
    )


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "missions.db"),
        session_secret="k",
        environment="demo",
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    now = int(time.time() * 1000)
    store.save_records(IMEI, [record(now, 42.0, 14.0)], 8)
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store, now


def create_mission(client, zone_id=None):
    stop = {"name": "Scarico Nord", "planned_at": "2026-12-16T14:30"}
    if zone_id is not None:
        stop["geofence_id"] = zone_id
    else:
        stop["latitude"] = 42.01
        stop["longitude"] = 14.0
    return client.post(
        "/missions",
        json={
            "imei": IMEI,
            "name": "Consegne del giorno",
            "stops": [
                stop,
                {"name": "Rientro", "latitude": 42.02, "longitude": 14.0},
            ],
        },
    )


def test_devices_list_uses_batch_next_stop_query(tmp_path, monkeypatch):
    client, store, _ = build(tmp_path)
    assert create_mission(client).status_code == 201

    # La lista flotta non deve piu' interrogare le missioni mezzo per mezzo.
    def fail_per_device(*args, **kwargs):
        raise AssertionError("query N+1 per dispositivo")

    monkeypatch.setattr(store, "last_command", fail_per_device)
    monkeypatch.setattr(store, "next_mission_stop", fail_per_device)
    payload = client.get("/devices").json()

    assert payload["count"] == 1
    device = payload["devices"][0]
    assert device["next_stop"]["stop_name"] == "Scarico Nord"
    assert device["distance_remaining_km"] > 0
    assert device["eta_minutes"] >= 1
    assert device["last_command"] is None


def test_mission_timeline_follows_geofence_and_manual_override(tmp_path):
    client, store, now = build(tmp_path)
    zone = client.post(
        "/geofences",
        json={"name": "Cliente Nord", "latitude": 42.01, "longitude": 14.0, "radius_m": 300},
    )
    assert zone.status_code == 200
    zone_id = zone.json()["id"]

    created = create_mission(client, zone_id)
    assert created.status_code == 201
    mission = created.json()["mission"]
    mission_id = mission["id"]
    assert mission["total_stops"] == 2
    assert [stop["status"] for stop in mission["stops"]] == [
        "in_progress",
        "scheduled",
    ]
    assert mission["stops"][0]["geofence_name"] == "Cliente Nord"

    # La prossima tappa arriva a /devices con distanza ed ETA lato server.
    device = client.get("/devices").json()["devices"][0]
    assert device["next_stop"]["seq"] == 1
    assert device["next_stop"]["stop_name"] == "Scarico Nord"
    assert device["distance_remaining_km"] is not None
    assert device["distance_remaining_km"] > 0
    assert device["eta_minutes"] is not None
    assert device["eta_minutes"] >= 1
    assert device["can_fuel_pct"] == 68.0
    assert device["can_fuel_liters"] == 84.5

    # Ingresso e uscita dal geofence aggiornano arrivo, partenza e stato.
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 0, 1, now + 1000) == []
    assert store.evaluate_notifications(IMEI, 42.01, 14.0, 0, 1, now + 2000) == [
        "GEOFENCE_ENTER"
    ]
    inside = client.get("/missions").json()["missions"][0]
    assert inside["stops"][0]["arrived_at"] is not None
    assert inside["stops"][0]["status"] == "in_progress"

    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 0, 1, now + 3000) == [
        "GEOFENCE_EXIT"
    ]
    left = client.get("/missions").json()["missions"][0]
    assert left["stops"][0]["departed_at"] is not None
    assert left["stops"][0]["status"] == "completed"
    assert left["stops"][1]["status"] == "in_progress"
    assert left["current_seq"] == 2
    device = client.get("/devices").json()["devices"][0]
    assert device["next_stop"]["seq"] == 2

    # Override manuale: prevale sullo stato automatico e si puo' azzerare.
    second_stop_id = left["stops"][1]["id"]
    patched = client.patch(
        f"/missions/{mission_id}/stops/{second_stop_id}",
        json={"status_override": "completed"},
    )
    assert patched.status_code == 200
    done = patched.json()["mission"]
    assert done["stops"][1]["status"] == "completed"
    assert done["stops"][1]["status_source"] == "override"
    assert done["completed_stops"] == 2
    assert client.get("/devices").json()["devices"][0]["next_stop"] is None

    reset = client.patch(
        f"/missions/{mission_id}/stops/{second_stop_id}",
        json={"status_override": None},
    )
    assert reset.status_code == 200
    assert reset.json()["mission"]["stops"][1]["status"] == "in_progress"

    assert client.patch(
        f"/missions/{mission_id}/stops/{second_stop_id}",
        json={"status_override": "boh"},
    ).status_code == 400
    assert client.delete(f"/missions/{mission_id}").status_code == 200
    assert client.get("/missions").json()["count"] == 0


def test_mission_validation_and_module_gate(tmp_path):
    client, store, _ = build(tmp_path)
    assert client.post(
        "/missions",
        json={"imei": IMEI, "name": "Senza tappe", "stops": []},
    ).status_code == 400
    assert client.post(
        "/missions",
        json={
            "imei": IMEI,
            "name": "Coordinate rotte",
            "stops": [{"name": "X", "latitude": 999, "longitude": 14}],
        },
    ).status_code == 400

    tenant = store.ensure_tenant("ClienteAlpha")
    store.create_user("alfa", "password-alfa-1", "manager", tenant_id=tenant)
    manager = TestClient(client.app)
    assert manager.post(
        "/auth/login", json={"username": "alfa", "password": "password-alfa-1"}
    ).status_code == 200
    assert manager.get("/missions").status_code == 403

    admin = TestClient(client.app)
    assert admin.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    assert admin.put(
        "/admin/tenants/ClienteAlpha/modules",
        json={"modules": {"missioni": True}},
    ).status_code == 200
    assert manager.get("/missions").status_code == 200

    # Un manager vede solo le missioni del proprio cliente.
    store.set_device_tenant(IMEI, tenant)
    created = create_mission(manager)
    assert created.status_code == 201
    assert manager.get("/missions").json()["count"] == 1
    assert admin.get("/missions").json()["count"] == 0


def test_dashboard_has_operational_card_and_missions_tab(tmp_path):
    client, _, _ = build(tmp_path)
    page = client.get("/").text

    for marker in (
        'id="vd-eta"',
        'id="vd-distance"',
        'id="vd-fuel"',
        'id="vd-mission"',
        'id="vd-mission-text"',
        'id="tab-missions"',
        'id="side-missions"',
        'id="dock-missions"',
        'id="missions-list"',
        'id="mission-stops"',
        'id="req-missioni"',
        'id="module-missioni"',
    ):
        assert marker in page
    assert "function openMissionsTab()" in page
    assert "function loadMissions()" in page
    assert "function overrideMissionStop(" in page
    assert "function setMissionTabEnabled(" in page
    assert "function formatMissionTime(" in page
    assert "Tappa ' + nextStop.seq + '/' + nextStop.total" in page
    assert "renderMapFilterCounts();" in page
    assert "function applyModuleVisibility(payload)" in page
    assert "function setTabVisible(id, visible)" in page
    assert "function tabIsHidden(id)" in page
    assert "loadMyModules();" in page


def test_release_workflow_publishes_assets():
    from pathlib import Path

    workflow = Path(".github/workflows/release.yml").read_text(encoding="utf-8")
    assert "release:" in workflow
    assert "types: [published]" in workflow
    assert "workflow_dispatch:" in workflow
    assert "contents: write" in workflow
    assert "python-version: \"3.12\"" in workflow
    assert "node-version: \"22\"" in workflow
    assert "pytest -q" in workflow
    assert "devicehub/version.py" in workflow
    assert "./scripts/build-release.sh" in workflow
    assert "RELEASE_PACKAGE_URL" in workflow
    assert "devicehub-release.zip" in workflow
    assert "devicehub-release.zip.sha256" in workflow
    assert "manifest.json" in workflow
    assert "gh release upload" in workflow
