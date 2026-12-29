"""Pagina pubblica di verifica di uno snapshot esportato."""

from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.store import TelemetryStore


def client_for(tmp_path) -> TestClient:
    settings = replace(
        Settings.from_env(), db_path=str(tmp_path / "verify.db"), session_secret="k"
    )
    return TestClient(create_app(settings, TelemetryStore(settings.db_path)))


def test_verify_page_is_public(tmp_path):
    page = client_for(tmp_path).get("/verify")

    assert page.status_code == 200
    assert "Verifica un report" in page.text
    assert "Verifica di uno snapshot" not in page.text
    assert "__COMPANY__" not in page.text
    assert "Come funziona" in page.text
    assert "Carica il file del report" in page.text
    for element in ("file", "trusted", "digest-line", "signature-line", "key-line", "verdict"):
        assert f'id="{element}"' in page.text


def test_verify_page_works_without_session(tmp_path):
    client = client_for(tmp_path)
    assert client.post("/auth/logout").status_code in (200, 204, 401)
    assert client.get("/verify").status_code == 200


def test_login_page_links_the_verifier(tmp_path):
    page = client_for(tmp_path).get("/login").text

    assert 'href="/verify"' in page
    assert "Verifica un report" in page
    assert 'href="/#demo"' in page


def test_verify_script_exposes_checker(tmp_path):
    page = client_for(tmp_path).get("/verify").text

    assert "window.__verifySnapshot" in page
    assert "devicehub-esg-snapshot/1" in page


def test_body_carries_the_background_class_from_the_server(tmp_path):
    """Lo sfondo aziendale arriva con l'HTML: nessun lampo senza foto."""
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "bg.db"),
        session_secret="k",
        custom_bg_image="https://cdn.example.it/sfondo.jpg",
    )
    page = TestClient(create_app(settings, TelemetryStore(settings.db_path))).get("/verify").text

    assert '<body class="has-custom-bg"' in page
    assert "--custom-bg-image" in page


def test_body_has_no_background_class_without_an_image(tmp_path):
    page = client_for(tmp_path).get("/verify").text

    assert "<body>" in page
    assert 'class="has-custom-bg"' not in page


def test_unsafe_background_value_is_ignored(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "bg2.db"),
        session_secret="k",
        custom_bg_image='url(x);background:red"',
    )
    page = TestClient(create_app(settings, TelemetryStore(settings.db_path))).get("/verify").text

    assert "<body>" in page


def test_background_url_accepts_real_image_locations():
    """Assoluti, protocollo-relativi, percorsi statici e data:image passano."""
    from devicehub.theme import custom_bg_attrs

    for value in (
        "https://cdn.example.it/sfondo.jpg?a=1&b=2",
        "http://10.0.0.5:8000/img/sfondo.png",
        "//cdn.example.it/sfondo.avif",
        "/statici/sfondo.jpg",
        "statici/sfondo.webp",
        "data:image/png;base64,iVBORw0KGgo=",
    ):
        attrs = custom_bg_attrs(value)
        assert 'class="has-custom-bg"' in attrs, value
        assert value.replace("&", "&amp;") in attrs, value


def test_background_url_rejects_non_image_values():
    from devicehub.theme import custom_bg_attrs

    for value in (
        "javascript:alert(1)",
        "file:///etc/passwd",
        "data:text/html;base64,PHNjcmlwdD4=",
        "https://",
        "url(x);background:red",
        "   ",
    ):
        assert custom_bg_attrs(value) == "", value
