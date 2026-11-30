"""Ciclo di vita delle password: cambio, reset, blocco e invalidazione sessioni."""

from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.store import TelemetryStore


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "pw.db"),
        session_secret="chiave-di-prova",
        max_login_attempts=3,
        lock_minutes=15,
    )
    store = TelemetryStore(settings.db_path)
    store.create_user("admin", "password-admin-1", "admin")
    store.create_user("mario", "password-mario-1", "manager", must_change=True)
    return TestClient(create_app(settings, store)), store, settings


def login(client, username, password):
    return client.post("/auth/login", json={"username": username, "password": password})


def test_account_locks_after_max_attempts(tmp_path):
    client, store, _ = build(tmp_path)

    first = login(client, "mario", "sbagliata")
    assert first.status_code == 401
    assert "2 tentativi rimasti" in first.json()["detail"]
    assert login(client, "mario", "sbagliata").status_code == 401
    assert login(client, "mario", "sbagliata").status_code == 429

    # Anche la password giusta e' rifiutata finche' il blocco e' attivo.
    assert login(client, "mario", "password-mario-1").status_code == 429
    assert store.get_user("mario")["locked_until"] is not None


def test_success_resets_failed_counter(tmp_path):
    client, store, _ = build(tmp_path)
    login(client, "mario", "sbagliata")
    login(client, "mario", "sbagliata")

    assert login(client, "mario", "password-mario-1").status_code == 200

    assert store.get_user("mario")["failed_attempts"] == 0
    assert login(client, "mario", "sbagliata").status_code == 401


def test_unlock_restores_access(tmp_path):
    client, store, _ = build(tmp_path)
    login(client, "mario", "sbagliata")
    login(client, "mario", "sbagliata")
    login(client, "mario", "sbagliata")

    assert store.unlock("mario") is True
    assert login(client, "mario", "password-mario-1").status_code == 200


def test_user_changes_own_password(tmp_path):
    client, store, _ = build(tmp_path)
    assert login(client, "mario", "password-mario-1").status_code == 200

    response = client.post(
        "/auth/password",
        json={"current": "password-mario-1", "new": "password-nuova-99"},
    )

    assert response.status_code == 200
    assert response.json()["user"]["must_change"] == 0
    # La sessione in corso e' rinnovata, non interrotta.
    assert client.get("/devices").status_code == 200

    client.cookies.clear()
    assert login(client, "mario", "password-mario-1").status_code == 401
    assert login(client, "mario", "password-nuova-99").status_code == 200


def test_change_password_validations(tmp_path):
    client, *_ = build(tmp_path)
    login(client, "mario", "password-mario-1")

    wrong = client.post(
        "/auth/password", json={"current": "errata", "new": "password-nuova-99"}
    )
    assert wrong.status_code == 401

    short = client.post(
        "/auth/password", json={"current": "password-mario-1", "new": "corta"}
    )
    assert short.status_code == 400

    same = client.post(
        "/auth/password",
        json={"current": "password-mario-1", "new": "password-mario-1"},
    )
    assert same.status_code == 400


def test_admin_reset_invalidates_old_sessions(tmp_path):
    client, store, _ = build(tmp_path)
    assert login(client, "mario", "password-mario-1").status_code == 200
    assert client.get("/devices").status_code == 200

    admin = TestClient(client.app)
    assert login(admin, "admin", "password-admin-1").status_code == 200
    reset = admin.post("/users/mario/password", json={"password": "password-reset-9"})

    assert reset.status_code == 200
    assert reset.json()["must_change"] is True
    assert store.get_user("mario")["must_change"] == 1
    # Il cookie emesso prima del reset non vale piu'.
    assert client.get("/devices").status_code == 401


def test_only_admin_resets_passwords(tmp_path):
    client, _, _ = build(tmp_path)
    login(client, "mario", "password-mario-1")

    assert client.post(
        "/users/admin/password", json={"password": "password-hack-9"}
    ).status_code == 403
    assert client.post("/users/admin/unlock").status_code == 403


def test_reset_unknown_user_and_short_password(tmp_path):
    client, *_ = build(tmp_path)
    login(client, "admin", "password-admin-1")

    assert client.post(
        "/users/nessuno/password", json={"password": "password-lunga-1"}
    ).status_code == 404
    assert client.post(
        "/users/mario/password", json={"password": "corta"}
    ).status_code == 422


def test_seeded_admin_must_change_password(tmp_path):
    from devicehub.__main__ import seed_admin

    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "seed.db"),
        admin_password="password-ambiente-1",
        admin_tenant="Cliente Uno",
        session_secret="k",
    )
    store = TelemetryStore(settings.db_path)

    seed_admin(settings, store)

    assert store.get_user("admin")["must_change"] == 1
