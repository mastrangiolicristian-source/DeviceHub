"""Login a sessione e isolamento dei dati per cliente."""

from __future__ import annotations

import time
from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.__main__ import seed_admin
from devicehub.api import create_app
from devicehub.auth import COOKIE_NAME, read_session, sign_session
from devicehub.config import Settings
from devicehub.simulator import make_record
from devicehub.store import TelemetryStore

IMEI_A = "352093086403655"
IMEI_B = "352093086403656"


def build(tmp_path, **overrides):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "auth.db"),
        session_secret="chiave-di-prova",
        **overrides,
    )
    store = TelemetryStore(settings.db_path)
    alpha = store.ensure_tenant("Alpha")
    beta = store.ensure_tenant("Beta")
    store.create_user("admin", "password-admin-1", "admin", None, "Amministratore")
    store.create_user("alfa", "password-alfa-2", "manager", alpha, "Operatore Alpha")
    store.create_user("beta", "password-beta-3", "manager", beta, "Operatore Beta")
    return TestClient(create_app(settings, store)), store, alpha, beta


def login(client, username, password, headers=None):
    return client.post(
        "/auth/login",
        json={"username": username, "password": password},
        headers=headers,
    )


def test_api_requires_login_when_users_exist(tmp_path):
    client, *_ = build(tmp_path)

    response = client.get("/devices")

    assert response.status_code == 401


def test_wrong_password_is_rejected(tmp_path):
    client, *_ = build(tmp_path)

    assert login(client, "admin", "sbagliata").status_code == 401
    assert login(client, "inesistente", "password-admin-1").status_code == 401
    assert client.get("/devices").status_code == 401


def test_remember_controls_whether_the_cookie_survives_the_browser(tmp_path):
    client, *_ = build(tmp_path)

    # Senza scelta esplicita il comportamento resta quello storico: persistente.
    remembered = login(client, "admin", "password-admin-1")
    assert remembered.status_code == 200
    assert "max-age=" in remembered.headers["set-cookie"].lower()

    session_only = client.post(
        "/auth/login",
        json={
            "username": "admin",
            "password": "password-admin-1",
            "remember": False,
        },
    )
    assert session_only.status_code == 200
    assert "max-age=" not in session_only.headers["set-cookie"].lower()


def test_renewal_keeps_the_remember_choice(tmp_path):
    client, store, *_ = build(tmp_path)

    def renewed_cookie(remember: bool) -> str:
        response = client.post(
            "/auth/login",
            json={
                "username": "admin",
                "password": "password-admin-1",
                "remember": remember,
            },
        )
        assert response.status_code == 200
        user = store.get_user("admin")
        # Token gia' oltre la meta' della durata: la richiesta successiva entra
        # nel ramo di rinnovo del middleware.
        token = sign_session(
            {
                "sub": user["username"],
                "role": user["role"],
                "tid": user["tenant_id"],
                "pv": user.get("password_version"),
                "rmb": remember,
            },
            "chiave-di-prova",
            60,
        )
        client.cookies.set(COOKIE_NAME, token)
        renewed = client.get("/devices")
        assert renewed.status_code == 200
        return renewed.headers.get("set-cookie", "")

    # Con Ricordami il rinnovo conserva la scadenza; senza, il cookie resta di
    # sessione e non deve tornare persistente al primo rinnovo.
    assert "max-age=" in renewed_cookie(True).lower()
    assert "max-age=" not in renewed_cookie(False).lower()


def test_login_is_rate_limited_per_address(tmp_path):
    client, *_ = build(tmp_path, login_ip_attempt_limit=3, login_ip_block_minutes=15)
    blocked_ip = {"X-Real-IP": "203.0.113.7"}

    assert login(client, "inesistente", "x", blocked_ip).status_code == 401
    assert login(client, "inesistente", "x", blocked_ip).status_code == 401
    assert login(client, "inesistente", "x", blocked_ip).status_code == 429
    # Da qui l'indirizzo e' bloccato anche con le credenziali giuste.
    assert login(client, "admin", "password-admin-1", blocked_ip).status_code == 429

    # Un altro indirizzo non eredita il blocco.
    other_ip = {"X-Real-IP": "198.51.100.4"}
    assert login(client, "admin", "password-admin-1", other_ip).status_code == 200


def test_successful_login_clears_the_address_failures(tmp_path):
    client, *_ = build(tmp_path, login_ip_attempt_limit=2, login_ip_block_minutes=15)
    headers = {"X-Real-IP": "203.0.113.8"}

    assert login(client, "inesistente", "x", headers).status_code == 401
    assert login(client, "admin", "password-admin-1", headers).status_code == 200
    assert login(client, "inesistente", "x", headers).status_code == 401
    assert login(client, "inesistente", "x", headers).status_code == 429


def test_login_creates_session(tmp_path):
    client, *_ = build(tmp_path)

    response = login(client, "admin", "password-admin-1")

    assert response.status_code == 200
    assert response.json()["user"]["role"] == "admin"
    assert "password_hash" not in response.json()["user"]
    assert client.cookies.get("dh_session")
    assert client.get("/auth/me").json()["user"]["username"] == "admin"
    assert client.get("/devices").status_code == 200


def test_session_cookie_is_preview_safe(tmp_path):
    client, *_ = build(tmp_path)

    plain = login(client, "admin", "password-admin-1")
    cookie = plain.headers.get("set-cookie", "")
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "Secure" not in cookie

    secure_client = TestClient(client.app, base_url="https://testserver")
    secure = login(secure_client, "admin", "password-admin-1")
    cookie = secure.headers.get("set-cookie", "")
    assert "SameSite=none" in cookie
    assert "Secure" in cookie

    # La preview in iframe puo' arrivare al backend in HTTP: l'host la
    # riconosce e usa comunque un cookie di terze parti.
    preview = TestClient(client.app, base_url="http://pv-demo.style.dev")
    preview_resp = login(preview, "admin", "password-admin-1")
    cookie = preview_resp.headers.get("set-cookie", "")
    assert "SameSite=none" in cookie
    assert "Secure" in cookie


def test_logout_closes_session(tmp_path):
    client, *_ = build(tmp_path)
    login(client, "admin", "password-admin-1")

    client.post("/auth/logout")

    assert client.get("/devices").status_code == 401


def test_session_renews_while_in_use(tmp_path):
    client, *_ = build(tmp_path)
    login(client, "admin", "password-admin-1")
    assert "set-cookie" not in client.get("/auth/me").headers

    # Sessione a meta' durata: la richiesta successiva rinnova il cookie,
    # cosi' la dashboard aperta non cade con "sessione scaduta".
    payload = read_session(client.cookies.get("dh_session"), "chiave-di-prova")
    payload.pop("exp", None)
    client.cookies.clear()
    client.cookies.set("dh_session", sign_session(payload, "chiave-di-prova", 30))

    response = client.get("/auth/me")

    assert response.status_code == 200
    header = response.headers["set-cookie"]
    token = header.split("dh_session=", 1)[1].split(";", 1)[0]
    renewed = read_session(token, "chiave-di-prova")
    assert renewed["exp"] - int(time.time()) > 11 * 3600


def test_forged_cookie_is_rejected(tmp_path):
    client, *_ = build(tmp_path)

    client.cookies.set("dh_session", "Nzgw.0000000000000000000000000000000000000000000000000000000000000000")

    assert client.get("/devices").status_code == 401


def test_tenant_isolation(tmp_path):
    client, store, alpha, beta = build(tmp_path)
    store.save_records(IMEI_A, [make_record(42.3, 14.1, 0.0, 1000)], 8)
    store.save_records(IMEI_B, [make_record(45.4, 9.1, 0.0, 1000)], 8)
    store.set_device_tenant(IMEI_A, alpha)
    store.set_device_tenant(IMEI_B, beta)

    login(client, "alfa", "password-alfa-2")
    devices = client.get("/devices").json()

    assert devices["count"] == 1
    assert devices["devices"][0]["imei"] == IMEI_A
    assert devices["devices"][0]["tenant_name"] == "Alpha"
    # Nessuna posizione, nessun comando, nessun allarme del cliente estraneo.
    assert client.get(f"/positions/{IMEI_B}").status_code == 403
    assert client.post(f"/devices/{IMEI_B}/engine_block?block=false").status_code == 403
    assert client.post(f"/devices/{IMEI_B}/activate").status_code == 403

    client.cookies.clear()
    login(client, "admin", "password-admin-1")
    assert client.get("/devices").json()["count"] == 2


def test_only_admin_manages_users(tmp_path):
    client, *_ = build(tmp_path)
    login(client, "alfa", "password-alfa-2")

    assert client.get("/users").status_code == 403
    assert client.post(
        "/users",
        json={"username": "beta", "password": "password-lunga", "role": "admin"},
    ).status_code == 403

    client.cookies.clear()
    login(client, "admin", "password-admin-1")
    created = client.post(
        "/users",
        json={
            "username": "gamma",
            "password": "password-gamma",
            "role": "soc",
            "tenant": "Gamma",
        },
    )
    assert created.status_code == 201
    assert client.post(
        "/users",
        json={"username": "gamma", "password": "password-gamma", "role": "soc"},
    ).status_code == 409
    assert client.post(
        "/users",
        json={"username": "delta", "password": "corta", "role": "viewer"},
    ).status_code == 422

    listed = client.get("/users").json()
    assert {row["username"] for row in listed["users"]} >= {"admin", "alfa", "gamma"}


def test_open_mode_until_first_user(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "open.db"),
        session_secret="k",
        environment="demo",
    )
    store = TelemetryStore(settings.db_path)
    client = TestClient(create_app(settings, store))

    assert client.get("/health").json()["auth"] == "open"
    assert client.get("/devices").status_code == 200

    store.create_user("admin", "password-admin-1", "admin")

    assert client.get("/health").json()["auth"] == "required"
    assert client.get("/devices").status_code == 401


def test_production_requires_login_even_without_users(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "prod-open.db"),
        session_secret="k",
        environment="production",
        api_token="",
        admin_password="",
    )
    store = TelemetryStore(settings.db_path)
    client = TestClient(create_app(settings, store))

    assert client.get("/health").json()["auth"] == "required"
    assert client.get("/devices").status_code == 401
    # La rotta pubblica mostra la landing, non un redirect immediato.
    page = client.get("/", follow_redirects=False)
    assert page.status_code == 200
    assert 'class="landing-body"' in page.text
    assert 'href="/login"' in page.text
    assert client.get("/login").status_code == 200


def test_seed_admin_from_environment(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "seed.db"),
        admin_password="password-ambiente-1",
        admin_tenant="Cliente Uno",
        session_secret="k",
    )
    store = TelemetryStore(settings.db_path)

    seed_admin(settings, store)
    seed_admin(settings, store)

    assert store.count_users() == 1
    user = store.get_user("admin")
    assert user["role"] == "admin"
    assert user["tenant_name"] == "Cliente Uno"

    client = TestClient(create_app(settings, store))
    assert login(client, "admin", "password-ambiente-1").status_code == 200


def test_no_admin_password_leaves_login_disabled(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "noadmin.db"),
        admin_password="",
        session_secret="k",
    )
    store = TelemetryStore(settings.db_path)

    seed_admin(settings, store)

    assert store.count_users() == 0
