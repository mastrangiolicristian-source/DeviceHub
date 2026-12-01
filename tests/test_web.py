"""Test della pagina di controllo e degli endpoint che usa."""

from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.simulator import make_record
from devicehub.store import TelemetryStore
from devicehub.version import __version__

IMEI = "352093086403655"


def make_client(tmp_path, **overrides):
    defaults = {"environment": "demo"}
    defaults.update(overrides)
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "web.db"),
        **defaults,
    )
    store = TelemetryStore(settings.db_path)
    return TestClient(create_app(settings, store)), store


def test_control_page_is_rendered(tmp_path):
    client, _ = make_client(tmp_path, public_host="gps.test.it", apn="m2m.apn")

    response = client.get("/controllo")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "Controllo flotta" in response.text
    assert "__PUBLIC_HOST__" not in response.text
    assert "gps.test.it" in response.text
    assert "m2m.apn" in response.text


def test_dashboard_is_rendered(tmp_path):
    client, _ = make_client(tmp_path, company="Flotta Test SRL", public_host="gps.test.it")

    response = client.get("/")

    assert response.status_code == 200
    assert "Flotta Test SRL" in response.text
    for tab in ("tab-dashboard", "tab-map", "tab-fleet", "tab-census", "tab-esg",
                "tab-maintenance", "tab-dossier", "tab-soc", "tab-video",
                "tab-logistics", "tab-compliance", "tab-branding"):
        assert tab in response.text
    assert "__COMPANY__" not in response.text
    assert "__PENDING_TABS__" not in response.text
    # Intestazione dinamica del branding e logo opzionale.
    assert 'id="brand-title"' in response.text
    assert 'id="brand-logo-top"' in response.text
    assert "loadBrandingHeader" in response.text
    # Topbar in tre blocchi: brand, pillola stato e comandi.
    assert 'class="topbar-left"' in response.text
    assert 'class="topbar-center"' in response.text
    assert 'class="topbar-right"' in response.text
    assert 'class="brand-product">DeviceHub' in response.text
    assert 'class="brand-badge">FLEETHUD' in response.text
    assert f'versione {__version__}' in response.text
    assert 'id="fleet-status-text"' in response.text
    assert 'id="status-role"' in response.text
    assert 'id="vertical-badge" class="status-indicator"' in response.text
    assert "updateFleetStatusDot" in response.text
    assert "getElementById('status-role')" in response.text
    # Salva resta il comando in evidenza; Esci e' l'azione distruttiva.
    assert 'class="token-group"' in response.text
    assert 'class="topbar-sep"' in response.text
    assert 'class="action-group"' in response.text
    assert 'button class="ok"' in response.text
    assert 'button class="danger"' in response.text
    # Toast globali e preferenze locali protette da try/catch.
    assert 'id="toast-stack"' in response.text
    assert "function showToast(message, type)" in response.text
    assert "TOAST_AUTO_CLOSE_MS = 3500" in response.text
    assert "@keyframes toastIn" in response.text
    assert "@keyframes toastOut" in response.text
    assert "event.animationName !== 'toastOut'" in response.text
    assert "showToast('Token API salvato', 'success')" in response.text
    assert "'Dati aggiornati'," in response.text
    assert "showToast('Password aggiornata" in response.text
    assert "dh_last_view" in response.text
    assert "dh_playback_prefs" in response.text
    assert "function readUserPref" in response.text
    assert "function writeUserPref" in response.text
    # Mappa unica: Google Maps JavaScript API sopra OSM di riserva silenziosa.
    assert 'const GOOGLE_MAPS_KEY = "";' in response.text
    assert "maps.googleapis.com/maps/api/js" in response.text
    assert "new google.maps.Map" in response.text
    assert "new google.maps.TrafficLayer" in response.text
    assert "setGoogleMapType('satellite')" in response.text
    assert 'id="map-type-satellite"' in response.text
    assert 'id="map-traffic"' in response.text
    assert "gmaps-frame" not in response.text
    assert "maps/embed/v1/place" not in response.text
    assert "map-fallback" not in response.text
    # Waze usa le ultime coordinate valide del mezzo selezionato.
    assert 'id="vd-waze"' in response.text
    assert "https://waze.com/ul?ll=" in response.text
    assert "&navigate=yes" in response.text
    assert "function openSelectedWaze" in response.text


def test_login_exit_animation_uses_animationend(tmp_path):
    client, _ = make_client(tmp_path)

    page = client.get("/login").text

    assert "@keyframes loginEntrance" in page
    assert "@keyframes loginExit" in page
    assert ".card.is-exiting" in page
    assert "animation:loginExit .25s" in page
    assert "loginForm.classList.add('is-exiting')" in page
    assert "event.animationName !== 'loginExit'" in page
    assert "removeEventListener('animationend', onExit)" in page
    assert "window.location.href = target" in page


def test_map_panel_links_follow_selected_vehicle(tmp_path):
    client, _ = make_client(tmp_path)

    page = client.get("/").text

    for link_id in ("gmaps-link", "street-link"):
        marker = '<a id="%s"' % link_id
        assert marker in page
        start = page.index(marker)
        tag = page[start:page.index(">", start)]
        # Niente segnaposto: i link restano inerti finche' non c'e' un mezzo.
        assert 'href="#"' not in tag
        assert 'aria-disabled="true"' in tag
    assert "function maps3dUrl" in page
    assert "https://www.google.com/maps?q=" in page
    assert "function updateMapLinks" in page
    card = page.split("function renderVehicleCard()", 1)[1].split("\nfunction ", 1)[0]
    assert "updateMapLinks();" in card


def test_dashboard_exposes_google_maps_key(tmp_path):
    client, _ = make_client(tmp_path, google_maps_key="chiave-test")

    page = client.get("/").text

    assert 'const GOOGLE_MAPS_KEY = "chiave-test";' in page
    assert "encodeURIComponent(GOOGLE_MAPS_KEY)" in page


def test_google_maps_key_is_read_from_env(monkeypatch):
    monkeypatch.setenv("DEVICEHUB_GOOGLE_MAPS_KEY", "chiave-env")

    assert Settings.from_env().google_maps_key == "chiave-env"


def test_devices_require_token(tmp_path):
    client, _ = make_client(tmp_path, api_token="s3gr3t0")

    assert client.get("/devices").status_code == 401
    assert client.get("/devices", headers={"X-Api-Key": "sbagliato"}).status_code == 401
    assert client.get("/devices", headers={"X-Api-Key": "s3gr3t0"}).status_code == 200


def test_devices_report_offline_without_ingest(tmp_path):
    client, store = make_client(tmp_path)
    store.save_records(IMEI, [make_record(42.3169, 14.0810, 0.0, 1000)], 8)

    payload = client.get("/devices").json()

    assert payload["count"] == 1
    device = payload["devices"][0]
    assert device["connected"] is False
    assert device["latitude"] == 42.3169
    assert device["status"] == "pending"


def test_engine_block_refuses_moving_vehicle(tmp_path):
    client, store = make_client(tmp_path)
    store.save_records(IMEI, [make_record(42.3169, 14.0810, 47.0, 1000)], 8)

    response = client.post(f"/devices/{IMEI}/engine_block?block=true&requested_by=ui")

    assert response.status_code == 409
    assert "in movimento" in response.json()["detail"]

    audit = store.commands(IMEI)
    assert audit[0]["accepted"] == 0
    assert "in movimento" in audit[0]["detail"]


def test_engine_block_without_ingest_is_unavailable(tmp_path):
    client, store = make_client(tmp_path)
    store.save_records(IMEI, [make_record(42.3169, 14.0810, 0.0, 1000)], 8)

    response = client.post(f"/devices/{IMEI}/engine_block?block=true")

    assert response.status_code == 503


def test_provisioning_text_uses_public_host(tmp_path):
    client, _ = make_client(tmp_path, public_host="gps.test.it", apn="m2m.apn")

    response = client.get(f"/provisioning/{IMEI}/sms.txt")

    assert response.status_code == 200
    assert "setparam 2004:gps.test.it" in response.text
    assert "setparam 2001:m2m.apn" in response.text


def test_activate_unknown_imei_returns_404(tmp_path):
    client, _ = make_client(tmp_path)

    assert client.post("/devices/000/activate").status_code == 404
