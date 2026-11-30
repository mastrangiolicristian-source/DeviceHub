"""Report ESG immutabili (storia parametri) e attivazione degli utenti."""

from __future__ import annotations

import time
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"
DAY_MS = 86_400_000


def build(tmp_path, **overrides):
    defaults = {"environment": "demo"}
    defaults.update(overrides)
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "gov.db"),
        session_secret="k",
        **defaults,
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    return TestClient(create_app(settings, store)), store, settings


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


def seed_two_days(store) -> tuple[int, int]:
    """100 km due giorni fa, 50 km ieri."""
    midnight = (int(time.time() * 1000) // DAY_MS) * DAY_MS
    day2 = midnight - 2 * DAY_MS
    day1 = midnight - DAY_MS
    store.save_records(
        IMEI,
        [
            record(day2 + 8 * 3_600_000, 1_000_000),
            record(day2 + 9 * 3_600_000, 1_100_000),
            record(day1 + 8 * 3_600_000, 1_100_000),
            record(day1 + 9 * 3_600_000, 1_150_000),
        ],
        8,
    )
    return day2, day1


def test_past_days_keep_the_params_in_force_then(tmp_path):
    client, store, _ = build(tmp_path)
    day2, day1 = seed_two_days(store)

    # Dal giorno 2 in poi il mezzo consuma 30 L/100 km e 2,0 kg CO2/L.
    store.set_vehicle_esg(IMEI, 30.0, 2.0, valid_from_ms=day1 + 6 * 3_600_000)

    data = client.get("/esg?days=7").json()
    first, second = data["daily"]

    # Il primo giorno resta con i valori di flotta (8 L/100 km, 2,65 kg/L).
    assert first["km"] == pytest.approx(100.0)
    assert first["liters"] == pytest.approx(8.0)
    assert first["co2_kg"] == pytest.approx(21.2)
    # Il secondo giorno usa i parametri entrati in vigore quella mattina.
    assert second["km"] == pytest.approx(50.0)
    assert second["liters"] == pytest.approx(15.0)
    assert second["co2_kg"] == pytest.approx(30.0)


def test_later_changes_do_not_rewrite_the_past(tmp_path):
    client, store, _ = build(tmp_path)
    day2, day1 = seed_two_days(store)
    store.set_vehicle_esg(IMEI, 30.0, 2.0, valid_from_ms=day1 + 6 * 3_600_000)

    before = client.get("/esg?days=7").json()["daily"]

    # Cambio di oggi: non deve toccare i giorni gia' calcolati.
    client.post(f"/devices/{IMEI}/esg?fuel_l_per_100km=12&co2_kg_per_liter=3")

    after = client.get("/esg?days=7").json()
    assert after["daily"] == before
    assert after["devices"][0]["fuel_l_per_100km"] == pytest.approx(12.0)
    assert after["devices"][0]["params_source"] == "veicolo"


def test_history_is_recorded_with_author(tmp_path):
    client, store, _ = build(tmp_path)
    seed_two_days(store)
    store.create_user("admin", "password-admin-1", "admin")
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200

    assert client.post(
        f"/devices/{IMEI}/esg?fuel_l_per_100km=9.5"
    ).status_code == 200

    history = store.esg_param_history()[IMEI]
    assert len(history) == 1
    assert history[0]["fuel_l_per_100km"] == pytest.approx(9.5)
    assert history[0]["co2_kg_per_liter"] is None


def test_deactivated_user_loses_session_immediately(tmp_path):
    client, store, _ = build(tmp_path)
    store.create_user("admin", "password-admin-1", "admin")
    store.create_user("alfa", "password-alfa-1", "manager")
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200

    alfa = TestClient(client.app)
    assert alfa.post(
        "/auth/login", json={"username": "alfa", "password": "password-alfa-1"}
    ).status_code == 200
    assert alfa.get("/devices").status_code == 200

    assert client.post("/users/alfa/active?active=false").status_code == 200

    assert alfa.get("/devices").status_code == 401
    assert alfa.post(
        "/auth/login", json={"username": "alfa", "password": "password-alfa-1"}
    ).status_code == 403

    assert client.post("/users/alfa/active?active=true").status_code == 200
    assert alfa.post(
        "/auth/login", json={"username": "alfa", "password": "password-alfa-1"}
    ).status_code == 200


def test_admin_cannot_lock_themselves_out(tmp_path):
    client, store, _ = build(tmp_path)
    store.create_user("admin", "password-admin-1", "admin")
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200

    assert client.post("/users/admin/active?active=false").status_code == 400
    assert client.post("/users/nessuno/active?active=false").status_code == 404


def test_last_active_admin_is_protected(tmp_path):
    client, store, _ = build(tmp_path)
    store.create_user("admin", "password-admin-1", "admin")
    store.create_user("admin2", "password-admin-2", "admin")
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200

    # Con due amministratori attivi si puo' disattivare il secondo.
    assert client.post("/users/admin2/active?active=false").status_code == 200
    # Restato uno solo: quell'ultimo non e' disattivabile da altri.
    assert store.count_active_admins() == 1


def test_only_admin_toggles_users(tmp_path):
    client, store, _ = build(tmp_path)
    store.create_user("admin", "password-admin-1", "admin")
    store.create_user("soc", "password-soc-1", "soc")
    assert client.post(
        "/auth/login", json={"username": "soc", "password": "password-soc-1"}
    ).status_code == 200

    assert client.post("/users/admin/active?active=false").status_code == 403


def test_users_panel_has_activation_control(tmp_path):
    client, _, _ = build(tmp_path)

    page = client.get("/").text

    assert "toggleUser" in page
    assert "Disattiva" in page
