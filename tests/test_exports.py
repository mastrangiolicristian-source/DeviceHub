"""Export CSV e XLSX."""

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


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "export.db"),
        session_secret="k",
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    record = AvlRecord(
        timestamp_ms=int(time.time() * 1000),
        priority=1,
        longitude=14.0,
        latitude=42.0,
        altitude=100,
        angle=0,
        satellites=9,
        speed=12.0,
        event_id=239,
        io={1: 1, 239: 1, 87: 15_500, 84: 400},
    )
    store.save_records(IMEI, [record], 8)
    store.activate(IMEI, "AB123CD", "FMC150")
    store.raise_alert(IMEI, "JAMMING", "CRITICAL", "prova")
    store.create_user("admin", "password-admin-1", "admin")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store


def test_devices_csv_and_xlsx(tmp_path):
    client, _ = build(tmp_path)

    csv_response = client.get("/export/devices?format=csv")
    assert csv_response.status_code == 200
    assert csv_response.headers["content-type"].startswith("text/csv")
    text = csv_response.content.decode("utf-8-sig")
    assert text.splitlines()[0].startswith("mezzo;imei;cliente")
    assert IMEI in text
    assert "AB123CD" in text

    xlsx_response = client.get("/export/devices?format=xlsx")
    assert xlsx_response.status_code == 200
    assert xlsx_response.content[:2] == b"PK"
    assert "spreadsheetml" in xlsx_response.headers["content-type"]


def test_positions_export(tmp_path):
    client, _ = build(tmp_path)

    response = client.get(f"/export/positions?format=csv&imei={IMEI}&hours=24")
    assert response.status_code == 200
    text = response.content.decode("utf-8-sig")
    assert "timestamp_ms;latitudine;longitudine" in text
    assert "42.0" in text

    assert client.get("/export/positions?format=csv").status_code == 400
    assert client.get("/export/positions?format=csv&imei=999").status_code == 404


def test_maintenance_and_alerts_export(tmp_path):
    client, _ = build(tmp_path)
    client.post(
        "/maintenance",
        json={"imei": IMEI, "kind": "Tagliando", "due_date": "2027-01-01"},
    )

    maintenance = client.get("/export/maintenance?format=csv").content.decode(
        "utf-8-sig"
    )
    assert "Tagliando" in maintenance
    assert "pianificato" in maintenance

    alerts = client.get("/export/alerts?format=xlsx")
    assert alerts.status_code == 200
    assert alerts.content[:2] == b"PK"

    assert client.get("/export/altro?format=csv").status_code == 404
    assert client.get("/export/devices?format=pdf").status_code == 422
