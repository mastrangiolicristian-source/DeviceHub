"""Zone geografiche e regole di notifica."""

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


def record(ts_ms: int, odometer_m: int = 1000) -> AvlRecord:
    return AvlRecord(
        timestamp_ms=ts_ms,
        priority=1,
        longitude=14.0,
        latitude=42.0,
        altitude=100,
        angle=0,
        satellites=9,
        speed=0.0,
        event_id=239,
        io={1: 1, 239: 1, 87: odometer_m},
    )


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "geo.db"),
        session_secret="k",
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    store.save_records(IMEI, [record(int(time.time() * 1000))], 8)
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store


def test_geofence_drawing_ui_has_vertices_and_circle(tmp_path):
    client, _ = build(tmp_path)

    page = client.get("/").text

    # Disegno diretto su Leaflet/OSM, senza embed Google durante i vertici.
    assert 'id="g_draw_undo"' in page
    assert "Annulla vertice" in page
    assert "geofence-drawing" in page
    assert "undoGeofencePoint" in page
    assert "removeGeofencePoint" in page
    assert "forceGeofenceMapView" in page
    assert "!geofenceDrawing" in page
    assert 'id="map-geofence-actions"' in page
    assert "map-draw-actions" in page
    # Cerchio disegnato con centro e bordo, coordinate riportate nel form.
    assert "geofenceCircle" in page
    assert "writeGeofenceCircleFields" in page
    assert "Clicca il centro del cerchio" in page
    assert 'id="g_draw_summary"' in page
    assert 'id="g_geometry"' in page
    assert "geofenceGeometryText" in page
    assert "writeGeofenceGeometryField" in page
    assert "coordinate riportate nel form" in page
    assert "output=embed" not in page
    # Annulla vertice toglie l'ultimo punto e ridisegna cerchio, linea o poligono.
    assert "function undoGeofencePoint()" in page
    assert "removeGeofencePoint(geofenceDraft.length - 1);" in page
    assert "geofenceDraft.splice(at, 1);" in page
    assert "shape === 'polygon'" in page
    assert "shape === 'line'" in page
    assert "shape === 'circle'" in page


def test_enter_and_exit_generate_alerts(tmp_path):
    client, store = build(tmp_path)
    created = client.post(
        "/geofences",
        json={"name": "Deposito", "latitude": 42.0, "longitude": 14.0, "radius_m": 500},
    )
    assert created.status_code == 200
    zone_id = created.json()["id"]
    assert client.get("/geofences").json()["count"] == 1

    now = int(time.time() * 1000)
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 0, 1, now) == []
    assert store.evaluate_notifications(IMEI, 42.02, 14.0, 0, 1, now + 1000) == [
        "GEOFENCE_EXIT"
    ]
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 0, 1, now + 2000) == [
        "GEOFENCE_ENTER"
    ]

    kinds = [item["kind"] for item in client.get("/alerts").json()["alerts"]]
    assert "GEOFENCE_EXIT" in kinds
    assert "GEOFENCE_ENTER" in kinds

    assert client.delete(f"/geofences/{zone_id}").status_code == 200
    assert client.get("/geofences").json()["count"] == 0


def test_speed_and_theft_rules(tmp_path):
    client, store = build(tmp_path)
    assert client.post(
        "/alert-rules", json={"kind": "speed", "threshold": 50, "enabled": True}
    ).status_code == 200
    assert client.post(
        "/alert-rules", json={"kind": "theft", "threshold": 5, "enabled": True}
    ).status_code == 200
    rules = client.get("/alert-rules").json()["rules"]
    assert rules["speed"]["threshold"] == 50.0

    now = int(time.time() * 1000)
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 80, 1, now) == ["SPEED"]
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 80, 1, now + 1000) == []
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 12, 0, now + 2000) == [
        "THEFT"
    ]

    kinds = [item["kind"] for item in client.get("/alerts").json()["alerts"]]
    assert kinds.count("SPEED") == 1
    assert kinds.count("THEFT") == 1


def test_geofence_validation(tmp_path):
    client, _ = build(tmp_path)

    assert client.post(
        "/geofences",
        json={"name": "X", "latitude": 95, "longitude": 14, "radius_m": 500},
    ).status_code == 400
    assert client.post(
        "/geofences",
        json={"name": "X", "latitude": 42, "longitude": 14, "radius_m": 10},
    ).status_code == 400
    assert client.post(
        "/geofences", json={"name": "", "latitude": 42, "longitude": 14}
    ).status_code == 400
    assert client.post(
        "/geofences",
        json={"name": "X", "latitude": 42, "longitude": 14, "radius_m": 500},
    ).status_code == 200
    assert client.post(
        "/alert-rules", json={"kind": "altro", "threshold": 10}
    ).status_code == 400


def test_geofences_are_per_tenant(tmp_path):
    client, store = build(tmp_path)
    client.post(
        "/geofences",
        json={"name": "Globale", "latitude": 42.0, "longitude": 14.0, "radius_m": 500},
    )
    tenant_id = store.ensure_tenant("Cliente Due")
    store.create_user("capo", "password-capo-1", "manager", tenant_id)
    manager = TestClient(client.app)
    assert manager.post(
        "/auth/login", json={"username": "capo", "password": "password-capo-1"}
    ).status_code == 200

    assert manager.get("/geofences").json()["count"] == 0
    zone_id = client.get("/geofences").json()["geofences"][0]["id"]
    assert manager.delete(f"/geofences/{zone_id}").status_code == 404
    assert manager.get("/alert-rules").status_code == 200


def test_polygon_enter_exit_and_line_crossing(tmp_path):
    client, store = build(tmp_path)
    polygon = [
        [41.99, 13.99], [41.99, 14.01], [42.01, 14.01], [42.01, 13.99]
    ]
    created = client.post(
        "/geofences",
        json={"name": "Cantiere Nord", "shape": "polygon", "geometry": polygon},
    )
    assert created.status_code == 200
    assert created.json()["shape"] == "polygon"
    zone = client.get("/geofences").json()["geofences"][0]
    assert zone["shape"] == "polygon"
    assert zone["geometry"] == polygon

    now = int(time.time() * 1000)
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 0, 1, now) == []
    assert store.evaluate_notifications(IMEI, 42.02, 14.0, 0, 1, now + 1000) == [
        "GEOFENCE_EXIT"
    ]
    assert store.evaluate_notifications(IMEI, 42.0, 14.0, 0, 1, now + 2000) == [
        "GEOFENCE_ENTER"
    ]
    assert store.evaluate_notifications(IMEI, 42.02, 14.0, 0, 1, now + 2500) == [
        "GEOFENCE_EXIT"
    ]


def test_line_crossing_creates_geofence_cross(tmp_path):
    client, store = build(tmp_path)
    created = client.post(
        "/geofences",
        json={
            "name": "Confine Est",
            "shape": "line",
            "geometry": [[41.99, 14.0], [42.01, 14.0]],
        },
    )
    assert created.status_code == 200
    now = int(time.time() * 1000)
    assert store.evaluate_notifications(IMEI, 42.0, 13.98, 0, 1, now) == []
    assert store.evaluate_notifications(IMEI, 42.0, 14.02, 0, 1, now + 1000) == [
        "GEOFENCE_CROSS"
    ]


def test_schedule_only_alerts_during_closed_hours(tmp_path):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    client, store = build(tmp_path)
    monday_noon = int(
        datetime(2026, 5, 11, 12, 0, tzinfo=ZoneInfo("Europe/Rome")).timestamp()
        * 1000
    )
    client.post(
        "/geofences",
        json={
            "name": "Cantiere notte",
            "shape": "polygon",
            "geometry": [[41.99, 13.99], [41.99, 14.01], [42.01, 14.01], [42.01, 13.99]],
            "timezone": "Europe/Rome",
            "schedule": [{"days": [0, 1, 2, 3, 4], "start": "18:00", "end": "08:00"}],
        },
    )

    # Ingresso a mezzogiorno: lo stato cambia, ma la finestra non e' attiva.
    assert store.evaluate_notifications(
        IMEI, 42.0, 14.0, 0, 1, monday_noon
    ) == []
    # Uscita alle 19:00: dentro la fascia di chiusura, quindi allarme.
    assert store.evaluate_notifications(
        IMEI, 42.02, 14.0, 0, 1, monday_noon + 7 * 3_600_000
    ) == ["GEOFENCE_EXIT"]


def test_bad_polygon_and_schedule_are_rejected(tmp_path):
    client, _ = build(tmp_path)

    assert client.post(
        "/geofences",
        json={"name": "Troppo pochi", "shape": "polygon", "geometry": [[42, 14], [42, 14.1]]},
    ).status_code == 400
    assert client.post(
        "/geofences",
        json={
            "name": "Orario errato",
            "shape": "polygon",
            "geometry": [[42, 14], [42, 14.1], [42.1, 14.1]],
            "schedule": [{"days": [0], "start": "25:00", "end": "08:00"}],
        },
    ).status_code == 400
    assert client.post(
        "/geofences",
        json={"name": "Fuso errato", "shape": "circle", "latitude": 42, "longitude": 14,
              "radius_m": 100, "timezone": "Non/Esiste"},
    ).status_code == 400


def test_external_power_cut_is_critical(tmp_path):
    client, store = build(tmp_path)
    first = record(1_700_000_000_000)
    first.io.update({66: 12_400, 67: 4_000})
    second = record(1_700_000_060_000)
    second.io.update({66: 0, 67: 3_900})
    store.save_records(IMEI, [first], 8)
    store.save_records(IMEI, [second], 8)

    assert store.detect_power_cut(
        IMEI, second.io, second.timestamp_ms
    ) is True
    alerts = client.get("/alerts").json()["alerts"]
    unplug = [item for item in alerts if item["kind"] == "UNPLUG"]
    assert len(unplug) == 1
    assert unplug[0]["severity"] == "CRITICAL"
    assert "12.4 V" in unplug[0]["detail"]
    detail = store.alert_details(IMEI, ["UNPLUG"], second.timestamp_ms)
    assert detail and "0.0 V" in detail[0]["detail"]


def test_external_voltage_without_previous_is_ignored(tmp_path):
    _, store = build(tmp_path)
    current = record(1_700_000_000_000)
    current.io.update({66: 0, 67: 3_900})
    assert store.detect_power_cut(IMEI, current.io, current.timestamp_ms) is False


def test_schedule_active_handles_night_and_weekend():
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from devicehub.geofence import schedule_active

    schedule = [
        {"days": [0, 1, 2, 3, 4], "start": "18:00", "end": "08:00"},
        {"days": [5, 6], "start": "00:00", "end": "24:00"},
    ]
    zone = ZoneInfo("Europe/Rome")
    assert schedule_active(
        schedule, int(datetime(2026, 5, 11, 12, tzinfo=zone).timestamp() * 1000)
    ) is False
    assert schedule_active(
        schedule, int(datetime(2026, 5, 11, 19, tzinfo=zone).timestamp() * 1000)
    ) is True
    assert schedule_active(
        schedule, int(datetime(2026, 5, 16, 12, tzinfo=zone).timestamp() * 1000)
    ) is True
    assert schedule_active(
        schedule, int(datetime(2026, 5, 17, 7, tzinfo=zone).timestamp() * 1000)
    ) is True
