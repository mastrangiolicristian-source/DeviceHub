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


def test_logo_is_served_privately_for_topbar(tmp_path):
    client, _, _ = build(tmp_path)

    assert client.get("/branding/logo").status_code == 404
    client.post("/branding/logo", content=PNG, headers={"Content-Type": "image/png"})

    response = client.get("/branding/logo")

    assert response.status_code == 200
    assert response.content == PNG
    assert response.headers["content-type"].startswith("image/png")
    assert "no-store" in response.headers.get("cache-control", "")
    client.delete("/branding/logo")
    assert client.get("/branding/logo").status_code == 404


def test_demo_first_run_branding_saves_without_session(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "first-run.db"),
        session_secret="k",
        environment="demo",
        api_token="",
        admin_password="",
    )
    store = TelemetryStore(settings.db_path)
    client = TestClient(create_app(settings, store))

    assert client.get("/health").json()["auth"] == "open"
    saved = client.post("/branding", json={"display_name": "Cristian"})
    assert saved.status_code == 200
    assert client.get("/branding").json()["display_name"] == "Cristian"
    page = client.get("/").text
    assert 'id="brand-title"' in page
    assert "loadBrandingHeader" in page


def test_branding_mutations_return_full_state_for_ui(tmp_path):
    client, _, settings = build(tmp_path)

    saved = client.post(
        "/branding",
        json={"display_name": "Acme Flotte", "primary_color": "#B91C1C"},
    ).json()
    assert saved["display_name"] == "Acme Flotte"
    assert saved["has_logo"] is False
    assert saved["bg_mode"] == "default"
    assert "bg_url" in saved

    uploaded = client.post(
        "/branding/logo", content=PNG, headers={"Content-Type": "image/png"}
    ).json()
    assert uploaded["status"] == "success"
    assert uploaded["has_logo"] is True
    assert uploaded["logo_mime"] == "image/png"
    assert uploaded["display_name"] == "Acme Flotte"
    assert uploaded["primary_color"] == "#b91c1c"
    assert "bg_url" in uploaded

    removed = client.delete("/branding/logo").json()
    assert removed["has_logo"] is False
    assert removed["display_name"] == "Acme Flotte"

    background = client.post(
        "/branding/background", json={"url": "https://example.com/sfondo.jpg"}
    ).json()
    assert background["bg_mode"] == "custom"
    assert background["bg_image"] == "https://example.com/sfondo.jpg"
    assert background["has_saved_bg"] is True
    assert background["display_name"] == "Acme Flotte"
    assert background["has_logo"] is False

    cleared = client.post(
        "/branding/background", json={"mode": "none"}
    ).json()
    assert cleared["bg_mode"] == "none"
    assert cleared["bg_url"] == ""
    assert cleared["bg_image"] == "https://example.com/sfondo.jpg"
    assert cleared["display_name"] == "Acme Flotte"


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


def login_as(app, username: str, password: str) -> TestClient:
    client = TestClient(app)
    assert client.post(
        "/auth/login", json={"username": username, "password": password}
    ).status_code == 200
    return client


def body_tag(page: str) -> str:
    return page.split("<body", 1)[1].split(">", 1)[0]


def test_background_is_per_tenant_and_rendered_by_the_server(tmp_path):
    client, store, _ = build(tmp_path)
    tenant_id = store.ensure_tenant("Cliente Sfondo")
    store.create_user("capo", "password-capo-1", "manager", tenant_id)
    manager = login_as(client.app, "capo", "password-capo-1")

    saved = manager.post("/branding/background", json={"url": "/statici/cliente.jpg"})

    assert saved.status_code == 200
    assert saved.json()["bg_image"] == "/statici/cliente.jpg"
    page = manager.get("/").text
    assert 'class="has-custom-bg"' in body_tag(page)
    assert "/statici/cliente.jpg" in body_tag(page)
    # l'amministratore (tenant globale) non vede lo sfondo del cliente
    assert "cliente.jpg" not in client.get("/").text
    # ne' la pagina pubblica senza sessione
    assert "cliente.jpg" not in client.get("/verify").text
    # il cliente lo vede anche su /verify con la sua sessione
    assert "/statici/cliente.jpg" in body_tag(manager.get("/verify").text)


def test_uploaded_background_is_served_with_a_signature(tmp_path):
    client, store, _ = build(tmp_path)

    uploaded = client.post(
        "/branding/background/file", content=PNG, headers={"Content-Type": "image/png"}
    )

    assert uploaded.status_code == 200
    url = uploaded.json()["bg_url"]
    assert url.startswith("/bg/0/")
    served = TestClient(client.app).get(url)
    assert served.status_code == 200
    assert served.content == PNG
    assert served.headers["content-type"] == "image/png"
    assert url in client.get("/").text
    assert client.get("/bg/0/00000000000000000000.png").status_code == 404

    removed = client.delete("/branding/background")
    assert removed.status_code == 200
    assert 'class="has-custom-bg"' not in body_tag(client.get("/").text)


def test_background_validation_and_roles(tmp_path):
    client, store, _ = build(tmp_path)

    assert client.post(
        "/branding/background", json={"url": "javascript:alert(1)"}
    ).status_code == 400
    assert client.post(
        "/branding/background/file", content=b"x" * 10,
        headers={"Content-Type": "text/plain"},
    ).status_code == 400
    assert client.post(
        "/branding/background/file", content=b"x" * (1537 * 1024),
        headers={"Content-Type": "image/png"},
    ).status_code == 413

    store.create_user("occhio", "password-viewer-1", "viewer")
    viewer = login_as(client.app, "occhio", "password-viewer-1")
    assert viewer.post("/branding/background", json={"url": "/x.jpg"}).status_code == 403
    assert viewer.post(
        "/branding/background/file", content=PNG, headers={"Content-Type": "image/png"}
    ).status_code == 403
    assert viewer.delete("/branding/background").status_code == 403


def test_report_page_uses_the_snapshot_tenant_background(tmp_path):
    client, store, _ = build(tmp_path)
    store.set_tenant_background(
        "5", "custom", url="https://cdn.example.it/cinque.jpg", updated_by="admin"
    )
    tenant_snapshot = store.save_esg_snapshot(
        "2026-03", "5", "{}", "d", None, None, None, "admin"
    )
    global_snapshot = store.save_esg_snapshot(
        "2026-04", "", "{}", "d2", None, None, None, "admin"
    )

    tenant_page = client.get(f"/report/{tenant_snapshot}").text
    global_page = client.get(f"/report/{global_snapshot}").text

    assert 'class="has-custom-bg"' in body_tag(tenant_page)
    assert "cinque.jpg" in body_tag(tenant_page)
    assert 'class="has-custom-bg"' not in body_tag(global_page)


def test_server_default_applies_until_the_tenant_sets_its_own(tmp_path):
    client, store, _ = build(tmp_path, custom_bg_image="/statici/rete.jpg")
    tenant_id = store.ensure_tenant("Con Sfondo")
    store.create_user("capo2", "password-capo-1", "manager", tenant_id)
    manager = login_as(client.app, "capo2", "password-capo-1")

    assert "/statici/rete.jpg" in body_tag(client.get("/").text)
    assert "/statici/rete.jpg" in body_tag(manager.get("/").text)

    manager.post("/branding/background", json={"url": "/statici/mio.jpg"})

    assert "/statici/mio.jpg" in body_tag(manager.get("/").text)
    assert "/statici/rete.jpg" in body_tag(client.get("/").text)


def test_upload_and_url_override_each_other(tmp_path):
    """La precedenza e' dell'ultimo salvataggio, in entrambe le direzioni."""
    client, _, _ = build(tmp_path)

    client.post("/branding/background", json={"url": "https://cdn.example.it/uno.jpg"})
    uploaded = client.post(
        "/branding/background/file", content=PNG, headers={"Content-Type": "image/png"}
    ).json()
    data = client.get("/branding").json()
    assert data["bg_mode"] == "custom"
    assert data["has_bg_file"] is True
    assert data["bg_image"] == ""
    assert data["bg_url"] == uploaded["bg_url"]
    assert "uno.jpg" not in client.get("/").text

    client.post("/branding/background", json={"url": "https://cdn.example.it/due.jpg"})
    data = client.get("/branding").json()
    assert data["bg_mode"] == "custom"
    assert data["has_bg_file"] is False
    assert data["bg_image"] == "https://cdn.example.it/due.jpg"
    assert data["bg_url"] == "https://cdn.example.it/due.jpg"
    assert "due.jpg" in body_tag(client.get("/").text)
    # il file precedente non e' piu' servibile: l'URL l'ha scavalcato
    assert client.get(uploaded["bg_url"]).status_code == 404


def test_tenant_can_choose_no_background_even_with_server_default(tmp_path):
    client, store, _ = build(tmp_path, custom_bg_image="/statici/rete.jpg")
    tenant_id = store.ensure_tenant("Senza Sfondo")
    store.create_user("capo3", "password-capo-1", "manager", tenant_id)
    manager = login_as(client.app, "capo3", "password-capo-1")

    # senza scelte: eredita il predefinito del server
    assert "/statici/rete.jpg" in body_tag(manager.get("/").text)

    assert manager.post(
        "/branding/background", json={"mode": "none"}
    ).status_code == 200
    page = manager.get("/").text
    assert 'class="has-custom-bg"' not in body_tag(page)
    assert "rete.jpg" not in page
    assert 'class="has-custom-bg"' not in body_tag(manager.get("/verify").text)
    assert manager.get("/branding").json()["bg_mode"] == "none"
    # gli altri tenant non sono toccati
    assert "/statici/rete.jpg" in body_tag(client.get("/").text)

    # si torna al predefinito, e poi di nuovo a nessuno
    manager.post("/branding/background", json={"mode": "default"})
    assert manager.get("/branding").json()["bg_mode"] == "default"
    assert "/statici/rete.jpg" in body_tag(manager.get("/").text)


def test_background_mode_validation(tmp_path):
    client, _, _ = build(tmp_path)

    assert client.post(
        "/branding/background", json={"mode": "spento"}
    ).status_code == 400
    assert client.post(
        "/branding/background", json={"mode": "custom"}
    ).status_code == 400


def test_none_keeps_the_saved_url_and_restores_it_without_retyping(tmp_path):
    client, _, _ = build(tmp_path)
    client.post("/branding/background", json={"url": "/statici/mio.jpg"})

    assert client.post(
        "/branding/background", json={"mode": "none"}
    ).json()["has_saved_bg"] is True

    page = client.get("/").text
    assert 'class="has-custom-bg"' not in body_tag(page)
    assert "/statici/mio.jpg" not in page
    saved = client.get("/branding").json()
    assert saved["bg_mode"] == "none"
    assert saved["bg_image"] == "/statici/mio.jpg"
    assert saved["has_saved_bg"] is True
    assert saved["bg_url"] == ""

    restored = client.post("/branding/background", json={"mode": "custom"}).json()
    assert restored["bg_mode"] == "custom"
    assert restored["bg_image"] == "/statici/mio.jpg"
    assert "/statici/mio.jpg" in body_tag(client.get("/").text)


def test_none_keeps_the_uploaded_file_and_restores_it_without_a_new_upload(tmp_path):
    client, _, _ = build(tmp_path)
    original = client.post(
        "/branding/background/file", content=PNG, headers={"Content-Type": "image/png"}
    ).json()["bg_url"]

    client.post("/branding/background", json={"mode": "none"})
    saved = client.get("/branding").json()
    assert saved["has_bg_file"] is True
    assert saved["bg_url"] == ""
    assert 'class="has-custom-bg"' not in body_tag(client.get("/").text)

    restored = client.post("/branding/background", json={"mode": "custom"}).json()
    # firma sul contenuto: la modalita' cambia, l'URL no
    assert restored["bg_url"] == original
    assert restored["has_saved_bg"] is True
    served = TestClient(client.app).get(restored["bg_url"])
    assert served.status_code == 200
    assert served.content == PNG
    assert restored["bg_url"] in body_tag(client.get("/").text)


def test_reactivation_needs_a_saved_background(tmp_path):
    client, store, _ = build(tmp_path)
    tenant_id = store.ensure_tenant("Senza Salvataggio")
    store.create_user("capo6", "password-capo-1", "manager", tenant_id)
    manager = login_as(client.app, "capo6", "password-capo-1")

    response = manager.post("/branding/background", json={"mode": "custom"})

    assert response.status_code == 400
    assert manager.get("/branding").json()["bg_mode"] == "default"
    assert 'class="has-custom-bg"' not in body_tag(manager.get("/").text)


def test_report_and_token_link_stay_clean_while_the_background_is_off(tmp_path):
    client, store, _ = build(
        tmp_path,
        custom_bg_image="/statici/rete.jpg",
        public_base_url="https://api.example.it",
    )
    tenant_id = store.ensure_tenant("Cliente Spento")
    store.create_user("capo7", "password-capo-1", "manager", tenant_id)
    manager = login_as(client.app, "capo7", "password-capo-1")
    uploaded = manager.post(
        "/branding/background/file", content=PNG, headers={"Content-Type": "image/png"}
    ).json()
    background = uploaded["bg_url"]
    snapshot_id = store.save_esg_snapshot(
        "2026-06", str(tenant_id), "{}", "d", None, None, None, "admin"
    )
    link = manager.post(f"/esg/snapshots/{snapshot_id}/link?hours=48").json()
    token = link["url"].rsplit("/", 1)[-1]
    anonymous = TestClient(client.app)
    report = f"/report/{snapshot_id}"
    token_page = f"/r/{token}"

    # a sfondo acceso il tenant lo vede su report e link, non serve la sessione
    assert background in body_tag(manager.get(report).text)
    assert background in body_tag(anonymous.get(token_page).text)

    assert manager.post("/branding/background", json={"mode": "none"}).status_code == 200

    for page in (
        manager.get(report).text,
        anonymous.get(report).text,
        anonymous.get(token_page).text,
        manager.get(token_page).text,
    ):
        tag = body_tag(page)
        assert 'class="has-custom-bg"' not in tag
        assert "--custom-bg-image" not in tag
        assert background not in page
        assert "rete.jpg" not in page  # nessuna risalita al predefinito del server

    # disattivato ma non cancellato: il file resta e si riattiva da solo
    saved = manager.get("/branding").json()
    assert saved["bg_mode"] == "none"
    assert saved["has_saved_bg"] is True
    assert saved["has_bg_file"] is True
    assert saved["bg_url"] == ""

    restored = manager.post("/branding/background", json={"mode": "custom"}).json()
    assert restored["bg_mode"] == "custom"
    assert TestClient(client.app).get(restored["bg_url"]).content == PNG
    assert restored["bg_url"] in body_tag(manager.get(report).text)
    assert restored["bg_url"] in body_tag(anonymous.get(token_page).text)

    # 'default' scala al globale su report e link, ignorando il file salvato
    manager.post("/branding/background", json={"mode": "default"})
    for page in (manager.get(report).text, anonymous.get(token_page).text):
        assert "/statici/rete.jpg" in body_tag(page)
        assert restored["bg_url"] not in page

    # di nuovo 'custom': il file salvato torna attivo, senza nuovo upload
    again = manager.post("/branding/background", json={"mode": "custom"}).json()
    assert again["bg_url"] == restored["bg_url"]
    assert TestClient(client.app).get(again["bg_url"]).content == PNG
    assert again["bg_url"] in body_tag(manager.get(report).text)
    assert again["bg_url"] in body_tag(anonymous.get(token_page).text)


def test_background_modes_have_no_grey_zones(tmp_path):
    """default, custom e none non si sovrappongono mai nel risultato."""
    client, _, _ = build(tmp_path, custom_bg_image="/statici/rete.jpg")

    # default: fallback globale finche' il cliente non sceglie
    assert "/statici/rete.jpg" in body_tag(client.get("/").text)

    client.post("/branding/background", json={"url": "/statici/mio.jpg"})
    tag = body_tag(client.get("/").text)
    assert "/statici/mio.jpg" in tag and "rete.jpg" not in tag

    # none: vuoto anche se l'URL resta salvato, senza fallback al server
    client.post("/branding/background", json={"mode": "none"})
    page = client.get("/").text
    assert 'class="has-custom-bg"' not in body_tag(page)
    assert "mio.jpg" not in page and "rete.jpg" not in page

    # default esplicito: torna il globale, non il contenuto del cliente
    client.post("/branding/background", json={"mode": "default"})
    page = client.get("/").text
    assert "/statici/rete.jpg" in body_tag(page)
    assert "mio.jpg" not in page

    # custom: torna il contenuto del cliente, senza risalire al globale
    client.post("/branding/background", json={"mode": "custom"})
    tag = body_tag(client.get("/").text)
    assert "/statici/mio.jpg" in tag and "rete.jpg" not in tag


def test_uploaded_background_is_unreachable_while_mode_is_off(tmp_path):
    """La route /bg serve l'immagine solo mentre la modalita' e' custom."""
    client, _, _ = build(tmp_path)
    url = client.post(
        "/branding/background/file", content=PNG, headers={"Content-Type": "image/png"}
    ).json()["bg_url"]
    anonymous = TestClient(client.app)
    served = anonymous.get(url)
    assert served.status_code == 200
    assert served.content == PNG
    cache = served.headers["cache-control"]
    assert "private" in cache
    assert "max-age=0" in cache
    assert "must-revalidate" in cache
    assert "public" not in cache

    client.post("/branding/background", json={"mode": "none"})
    assert anonymous.get(url).status_code == 404
    page = client.get("/").text
    assert 'class="has-custom-bg"' not in body_tag(page)
    assert url not in page
    assert client.get("/branding").json()["has_bg_file"] is True  # resta salvato

    client.post("/branding/background", json={"mode": "default"})
    assert anonymous.get(url).status_code == 404

    # riattivazione: stessa firma, immagine di nuovo servita
    assert client.post(
        "/branding/background", json={"mode": "custom"}
    ).json()["bg_url"] == url
    assert anonymous.get(url).content == PNG

    # stesso file ricaricato: firma identica, nessuna invalidazione di cache
    again = client.post(
        "/branding/background/file", content=PNG, headers={"Content-Type": "image/png"}
    ).json()
    assert again["bg_url"] == url

    # contenuto diverso: firma diversa, vecchio URL irraggiungibile
    different = client.post(
        "/branding/background/file",
        content=PNG + b"x",
        headers={"Content-Type": "image/png"},
    ).json()
    assert different["bg_url"] != url
    assert anonymous.get(different["bg_url"]).status_code == 200
    assert anonymous.get(url).status_code == 404


def test_uploaded_background_etag_and_304(tmp_path):
    """ETag sul contenuto: 304 al refresh, 404 se lo sfondo e' spento."""
    client, _, _ = build(tmp_path)
    url = client.post(
        "/branding/background/file", content=PNG, headers={"Content-Type": "image/png"}
    ).json()["bg_url"]
    anonymous = TestClient(client.app)

    first = anonymous.get(url)
    assert first.status_code == 200
    assert first.content == PNG
    etag = first.headers["etag"]
    assert etag.startswith('"') and etag.endswith('"')
    assert first.headers["cache-control"] == "private, max-age=0, must-revalidate"

    cached = anonymous.get(url, headers={"If-None-Match": etag})
    assert cached.status_code == 304
    assert cached.content == b""
    assert cached.headers["etag"] == etag

    assert anonymous.get(url, headers={"If-None-Match": '"altro"'}).status_code == 200

    # contenuto nuovo: ETag nuovo, e il conditional nuovo torna 304
    moved = client.post(
        "/branding/background/file",
        content=PNG + b"x",
        headers={"Content-Type": "image/png"},
    ).json()
    fresh = anonymous.get(moved["bg_url"], headers={"If-None-Match": etag})
    assert fresh.status_code == 200
    new_etag = fresh.headers["etag"]
    assert new_etag != etag
    assert anonymous.get(
        moved["bg_url"], headers={"If-None-Match": new_etag}
    ).status_code == 304

    # la modalita' vince sull'ETag: spento resta 404 anche col conditional giusto
    client.post("/branding/background", json={"mode": "none"})
    assert anonymous.get(
        moved["bg_url"], headers={"If-None-Match": new_etag}
    ).status_code == 404
    client.post("/branding/background", json={"mode": "default"})
    assert anonymous.get(
        moved["bg_url"], headers={"If-None-Match": new_etag}
    ).status_code == 404

    # riaccendendo, ETag invariato (contenuto identico) e 304 di nuovo possibile
    client.post("/branding/background", json={"mode": "custom"})
    back = anonymous.get(moved["bg_url"], headers={"If-None-Match": new_etag})
    assert back.status_code == 304
    assert back.headers["etag"] == new_etag


def test_logo_uploaded_as_form_data(tmp_path):
    client, _, _ = build(tmp_path)

    response = client.post(
        "/branding/logo", files={"file": ("logo.png", PNG, "image/png")}
    )

    assert response.status_code == 200
    assert client.get("/branding").json()["has_logo"] is True
