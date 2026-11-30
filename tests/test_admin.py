"""Parametri ESG per mezzo, stato del blocco motore e pannello utenti."""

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


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "admin.db"),
        session_secret="k",
        environment="demo",
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    return TestClient(create_app(settings, store)), store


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


def test_per_vehicle_esg_overrides_fleet_defaults(tmp_path):
    client, store = build(tmp_path)
    midnight = (int(time.time() * 1000) // DAY_MS) * DAY_MS
    store.save_records(
        IMEI,
        [
            record(midnight - DAY_MS, 1_000_000),
            record(midnight - DAY_MS + 3_600_000, 1_100_000),
        ],
        8,
    )

    base = client.get("/esg?days=7").json()
    assert base["devices"][0]["params_source"] == "flotta"
    assert base["devices"][0]["fuel_l_per_100km"] == pytest.approx(8.0)
    assert base["totals"]["liters"] == pytest.approx(8.0)

    saved = client.post(
        f"/devices/{IMEI}/esg?fuel_l_per_100km=30&co2_kg_per_liter=2.0"
    )
    assert saved.status_code == 200

    data = client.get("/esg?days=7").json()
    row = data["devices"][0]
    assert row["params_source"] == "veicolo"
    assert row["fuel_l_per_100km"] == pytest.approx(30.0)
    # La modifica vale da adesso: i giorni gia' chiusi non si riscrivono.
    assert row["liters"] == pytest.approx(8.0)
    assert data["totals"]["co2_kg"] == pytest.approx(21.2)
    assert data["daily"][0]["co2_kg"] == pytest.approx(21.2)

    assert client.post(f"/devices/{IMEI}/esg").status_code == 200
    assert client.get("/esg?days=7").json()["devices"][0]["params_source"] == "flotta"


def test_esg_params_require_known_device(tmp_path):
    client, _ = build(tmp_path)

    assert client.post("/devices/000000000000000/esg?fuel_l_per_100km=10").status_code == 404
    assert client.post(f"/devices/{IMEI}/esg?fuel_l_per_100km=200").status_code == 422


def test_engine_block_state_is_exposed(tmp_path):
    client, store = build(tmp_path)
    store.save_records(IMEI, [record(int(time.time() * 1000), 0)], 8)

    device = client.get("/devices").json()["devices"][0]
    assert device["engine_blocked"] is False
    assert device["last_command"] is None

    store.record_command(IMEI, "BLOCK", "setdigout 11?", "tester", True, "OK")
    device = client.get("/devices").json()["devices"][0]
    assert device["engine_blocked"] is True
    assert device["last_command"]["action"] == "BLOCK"

    store.record_command(IMEI, "UNBLOCK", "setdigout 00?", "tester", True, "OK")
    assert client.get("/devices").json()["devices"][0]["engine_blocked"] is False


def test_refused_block_does_not_mark_engine_blocked(tmp_path):
    client, store = build(tmp_path)
    store.save_records(IMEI, [record(int(time.time() * 1000), 0)], 8)
    store.record_command(IMEI, "BLOCK", "-", "tester", False, "veicolo in movimento")

    device = client.get("/devices").json()["devices"][0]

    assert device["engine_blocked"] is False
    assert device["last_command"]["accepted"] is False


def test_users_panel_is_rendered(tmp_path):
    client, _ = build(tmp_path)

    page = client.get("/").text

    assert 'id="tab-users"' in page
    assert "users-body" in page
    assert "Nuovo utente" in page
    assert "Reset password" in page


def test_esg_table_has_parameter_control(tmp_path):
    client, _ = build(tmp_path)

    page = client.get("/").text

    assert "editEsgParams" in page
    assert "Parametri" in page


def test_admin_creates_user_and_user_must_change_password(tmp_path):
    client, store = build(tmp_path)
    store.create_user("admin", "password-admin-1", "admin")
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200

    created = client.post(
        "/users",
        json={
            "username": "alfa",
            "password": "password-alfa-1",
            "role": "manager",
            "tenant": "Alpha",
        },
    )
    assert created.status_code == 201

    alfa = [u for u in client.get("/users").json()["users"] if u["username"] == "alfa"][0]
    assert alfa["must_change"] == 1
    assert alfa["tenant_name"] == "Alpha"

    alfa_client = TestClient(client.app)
    assert alfa_client.post(
        "/auth/login", json={"username": "alfa", "password": "password-alfa-1"}
    ).status_code == 200
    assert alfa_client.get("/auth/me").json()["user"]["must_change"] == 1

    # Reset da amministratore: la sessione di alfa cade.
    assert client.post(
        "/users/alfa/password", json={"password": "password-nuova-1"}
    ).status_code == 200
    assert alfa_client.get("/devices").status_code == 401


def test_user_panel_actions_are_admin_only(tmp_path):
    client, store = build(tmp_path)
    store.create_user("admin", "password-admin-1", "admin")
    store.create_user("soc", "password-soc-1", "soc")
    assert client.post(
        "/auth/login", json={"username": "soc", "password": "password-soc-1"}
    ).status_code == 200

    assert client.get("/users").status_code == 403
    assert client.post(
        "/users/soc/password", json={"password": "password-nuova-1"}
    ).status_code == 403


def test_user_body_is_validated_before_anything_else(tmp_path):
    client, store = build(tmp_path)
    store.create_user("admin", "password-admin-1", "admin")
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200

    base = {"username": "beta", "password": "password-beta-1", "role": "manager"}
    # Ruolo fuori elenco, username corto e password corta: 422 dal modello.
    assert client.post("/users", json={**base, "role": "root"}).status_code == 422
    assert client.post("/users", json={**base, "username": "be"}).status_code == 422
    assert client.post("/users", json={**base, "password": "corta"}).status_code == 422
    # La vecchia forma con la password nella query string non e' piu' accettata.
    assert client.post(
        "/users?username=beta&password=password-beta-1&role=manager"
    ).status_code == 422
    assert client.post(
        "/users/beta/password?password=password-beta-2"
    ).status_code == 422

    assert client.post("/users", json=base).status_code == 201


def test_admin_updates_user_role_and_tenant(tmp_path):
    client, store = build(tmp_path)
    store.create_user("admin", "password-admin-1", "admin")
    store.create_user("alfa", "password-alfa-1", "viewer", full_name="Alfa")
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200

    saved = client.post(
        "/users/alfa/update",
        json={"role": "manager", "tenant": "Beta", "full_name": "Alfa B"},
    )
    assert saved.status_code == 200

    row = [u for u in client.get("/users").json()["users"] if u["username"] == "alfa"][0]
    assert row["role"] == "manager"
    assert row["tenant_name"] == "Beta"
    assert row["full_name"] == "Alfa B"

    # Il proprio ruolo non si cambia e i ruoli restano quelli previsti.
    assert client.post("/users/admin/update", json={"role": "manager"}).status_code == 400
    assert client.post("/users/alfa/update", json={"role": "root"}).status_code == 422


def test_admin_deletes_user_but_not_self(tmp_path):
    client, store = build(tmp_path)
    store.create_user("admin", "password-admin-1", "admin")
    store.create_user("alfa", "password-alfa-1", "viewer")
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200

    assert client.post("/users/alfa/delete").status_code == 200
    assert "alfa" not in {u["username"] for u in client.get("/users").json()["users"]}
    # Nessun autogol: il proprio account e gli inesistenti restano protetti.
    assert client.post("/users/admin/delete").status_code == 400
    assert client.post("/users/nessuno/delete").status_code == 404
