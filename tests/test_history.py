"""Test d'integrazione dell'endpoint storico percorsi."""

from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"


def record(timestamp_ms: int, latitude: float, longitude: float,
           angle: int = 0, speed: float = 30.0) -> AvlRecord:
    return AvlRecord(
        timestamp_ms=timestamp_ms, priority=1, longitude=longitude,
        latitude=latitude, altitude=100, angle=angle, satellites=9,
        speed=speed, event_id=239, io={1: 1, 239: 1},
    )


def build(tmp_path) -> tuple[TestClient, TelemetryStore]:
    settings = replace(
        Settings.from_env(), db_path=str(tmp_path / "history.db"), session_secret="k"
    )
    store = TelemetryStore(settings.db_path)
    store.register_device(IMEI, "127.0.0.1")
    store.activate(IMEI, "AB123CD", "FMC150")
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store


def test_history_date_timezone_order_rdp_and_empty(tmp_path):
    client, store = build(tmp_path)

    # 2026-05-09 22:00 UTC = 2026-05-10 00:00 in UTC+2.
    # Le righe vengono inserite fuori ordine di proposito.
    base = 1_778_364_000_000  # 2026-05-09T22:00:00Z
    rows = [
        record(base + 4 * 60_000, 45.0, 9.0004, speed=40),
        record(base + 60_000, 45.0, 9.0001, speed=30),
        record(base, 45.0, 9.0000, speed=20),
        record(base + 2 * 60_000, 45.0, 9.0002, speed=35),
        record(base + 3 * 60_000, 45.0, 9.0003, speed=60),
        record(base - 60_000, 45.0, 8.9999, speed=99),  # giorno locale precedente
    ]
    assert store.save_records(IMEI, rows, 8) == len(rows)

    response = client.get(
        f"/positions/{IMEI}/history",
        params={"date": "2026-05-10", "tz_offset": -120},
    )
    assert response.status_code == 200
    payload = response.json()

    assert payload["from_ms"] == base
    assert payload["raw_count"] == 5
    assert payload["count"] == 2  # punti collineari rimossi da RDP
    timestamps = [row["ts_ms"] for row in payload["positions"]]
    assert timestamps == [base, base + 4 * 60_000]
    assert payload["total_km"] > 0
    assert payload["max_speed_kmh"] == 60.0

    # Con offset 0 la mezzanotte e' UTC: la riga delle 21:59 entra nel giorno 9.
    utc_day = client.get(
        f"/positions/{IMEI}/history",
        params={"date": "2026-05-09", "tz_offset": 0},
    )
    assert utc_day.status_code == 200
    assert utc_day.json()["raw_count"] == 6

    empty = client.get(
        f"/positions/{IMEI}/history",
        params={"date": "2026-05-12", "tz_offset": -120},
    )
    assert empty.status_code == 200
    empty_payload = empty.json()
    assert empty_payload["raw_count"] == 0
    assert empty_payload["positions"] == []
    assert empty_payload["total_km"] == 0


def test_history_exports_gpx_and_kml_for_the_day(tmp_path):
    import xml.etree.ElementTree as ET

    client, store = build(tmp_path)
    base = 1_778_364_000_000
    store.save_records(
        IMEI,
        [
            record(base, 45.0, 9.0, speed=20),
            record(base + 60_000, 45.001, 9.001, speed=40),
            record(base + 120_000, 45.002, 9.002, speed=30),
        ],
        8,
    )
    params = {"date": "2026-05-10", "tz_offset": -120}

    gpx = client.get(
        f"/positions/{IMEI}/history/export", params={**params, "format": "gpx"}
    )
    assert gpx.status_code == 200
    assert gpx.headers["content-type"].startswith("application/gpx+xml")
    assert 'filename="352093086403655-2026-05-10.gpx"' in gpx.headers[
        "content-disposition"
    ]
    gpx_root = ET.fromstring(gpx.content)
    ns = {"g": "http://www.topografix.com/GPX/1/1"}
    points = gpx_root.findall(".//g:trkpt", ns)
    assert len(points) == 3
    assert points[1].attrib == {"lat": "45.0010000", "lon": "9.0010000"}
    assert points[1].findtext("g:speed", namespaces=ns) == "11.111"

    kml = client.get(
        f"/positions/{IMEI}/history/export", params={**params, "format": "kml"}
    )
    assert kml.status_code == 200
    assert kml.headers["content-type"].startswith(
        "application/vnd.google-earth.kml+xml"
    )
    kml_root = ET.fromstring(kml.content)
    assert kml_root.tag == "{http://www.opengis.net/kml/2.2}kml"
    coords = kml_root.findall(
        ".//{http://www.google.com/kml/ext/2.2}coord"
    )
    assert coords[1].text == "9.0010000 45.0010000 0"

    assert client.get(
        f"/positions/{IMEI}/history/export",
        params={**params, "format": "pdf"},
    ).status_code == 422
