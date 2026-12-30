"""Test della pagina di controllo e degli endpoint che usa."""

from __future__ import annotations

import re
from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.ingest import DeviceOffline
from devicehub.simulator import make_record
from devicehub.store import TelemetryStore
from devicehub.version import __version__

IMEI = "352093086403655"


class FakeIngest:
    """Ingestione finta: registra i comandi e risponde sempre OK."""

    def __init__(self) -> None:
        self.commands: list[str] = []

    def is_connected(self, imei: str) -> bool:
        return True

    async def send_command(self, imei: str, text: str, timeout: float = 10.0) -> str:
        self.commands.append(text)
        return "OK:" + text


class DownIngest:
    """Ingestione con device non connesso: il comando non e' recapitabile."""

    def is_connected(self, imei: str) -> bool:
        return False

    async def send_command(self, imei: str, text: str, timeout: float = 10.0) -> str:
        raise DeviceOffline(imei)


def make_client(tmp_path, ingest=None, **overrides):
    defaults = {"environment": "demo"}
    defaults.update(overrides)
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "web.db"),
        **defaults,
    )
    store = TelemetryStore(settings.db_path)
    return TestClient(create_app(settings, store, ingest)), store


def test_health_reports_served_commit(tmp_path, monkeypatch):
    """Il commit servito arriva da env a build time: si vede cosa e' online."""
    monkeypatch.setenv("DEVICEHUB_COMMIT", "fed299b")
    client, _ = make_client(tmp_path)

    body = client.get("/health").json()

    assert body["status"] == "ok"
    assert body["commit"] == "fed299b"


def test_health_commit_is_unknown_without_env(tmp_path, monkeypatch):
    """Senza variabile il campo resta presente e vale `unknown`."""
    for name in ("DEVICEHUB_COMMIT", "GIT_COMMIT", "RENDER_GIT_COMMIT", "COMMIT_SHA"):
        monkeypatch.delenv(name, raising=False)
    client, _ = make_client(tmp_path)

    assert client.get("/health").json()["commit"] == "unknown"


def test_dashboard_hides_build_version_and_commit(tmp_path, monkeypatch):
    """L'interfaccia operativa non mostra versione o commit tecnici."""
    full = "fb3e242cadd41c27a144a02579768470340df166"
    monkeypatch.setenv("DEVICEHUB_COMMIT", full)
    client, _ = make_client(tmp_path)

    page = client.get("/").text

    assert 'id="brand-build"' not in page
    assert 'class="brand-commit"' not in page
    assert "fb3e242" not in page
    assert f"v{__version__}" not in page
    assert "BEEWING · GPS TRACKING" in page


def test_dashboard_hides_unknown_commit_without_env(tmp_path, monkeypatch):
    """Senza variabile non compare `unknown` nella dashboard."""
    for name in ("DEVICEHUB_COMMIT", "GIT_COMMIT", "RENDER_GIT_COMMIT", "COMMIT_SHA"):
        monkeypatch.delenv(name, raising=False)
    client, _ = make_client(tmp_path)

    page = client.get("/").text

    assert "unknown</span>" not in page
    assert 'id="brand-build"' not in page
    assert 'class="brand-commit"' not in page


def test_control_page_is_rendered(tmp_path):
    client, _ = make_client(tmp_path, public_host="gps.test.it", apn="m2m.apn")

    response = client.get("/controllo")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "Controllo flotta" in response.text
    assert "__PUBLIC_HOST__" not in response.text
    assert "gps.test.it" in response.text
    assert "m2m.apn" in response.text


def test_map_telemetry_bar(tmp_path):
    """Barra inferiore della mappa: freccia, velocita', soglia, ricerca,
    quattro filtri e pulsante Dettagli, senza id duplicati."""
    client, _ = make_client(tmp_path)

    html = client.get("/").text
    bar = html.split('id="map-telemetry"')[1].split(
        '<div class="map-glass map-controls">'
    )[0]

    assert 'aria-label="Telemetria del mezzo selezionato"' in bar
    # Freccia di direzione, ruotata via JS sulla posa del mezzo.
    assert 'id="mt-heading"' in bar
    assert "<svg" in bar.split('id="mt-heading"')[1].split("</span>")[0]
    # Velocita' e soglia della regola, nascosta finche' non arriva il dato.
    assert 'id="mt-speed"' in bar
    assert 'id="mt-limit" hidden' in bar
    assert 'Soglia della regola di allarme velocità' in bar
    # Ricerca con contatore.
    assert 'id="map-search"' in bar
    assert 'aria-label="Cerca mezzo"' in bar
    assert 'id="map-device-count"' in bar
    # Quattro filtri rapidi, tutti con stato accessibile e contatore live.
    for key in ("all", "moving", "stopped", "alarm"):
        marker = 'data-filter="' + key + '"'
        assert marker in bar
        assert 'aria-pressed=' in bar.split(marker)[1].split(">")[0]
        assert 'data-filter-count="' + key + '"' in bar
    assert bar.count('data-filter=') == 4
    assert "function mapFilterCounts()" in html
    assert "function renderMapFilterCounts()" in html
    assert "function deviceMatchesMapFilter(device, key)" in html
    # Su schermo stretto Dettagli apre la scheda del mezzo.
    assert 'id="mt-details"' in bar
    assert 'aria-controls="vehicle-card"' in bar
    assert "function toggleMapDetails()" in html
    # Le funzioni che tengono barra e marker sincronizzati.
    assert "function renderMapTelemetry()" in html
    assert "function setMapFilter(key)" in html

    ids = re.findall(r'id="([A-Za-z0-9_-]+)"', html)
    duplicates = {value for value in ids if ids.count(value) > 1}
    assert duplicates == set()


def test_dashboard_is_rendered(tmp_path):
    client, _ = make_client(tmp_path, company="Flotta Test SRL", public_host="gps.test.it")

    response = client.get("/")

    assert response.status_code == 200
    assert "Flotta Test SRL" in response.text
    for tab in ("tab-dashboard", "tab-map", "tab-fleet", "tab-census", "tab-esg",
                "tab-maintenance", "tab-dossier", "tab-soc", "tab-video",
                "tab-logistics", "tab-missions", "tab-compliance", "tab-branding"):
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
    assert 'class="brand-product">BEEWING · GPS TRACKING' in response.text
    assert 'class="brand-badge">FLEETHUD' not in response.text
    assert 'id="brand-build"' not in response.text
    assert f'v{__version__}' not in response.text
    assert f'versione {__version__}' not in response.text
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


def test_login_redirects_immediately_without_animations(tmp_path):
    client, _ = make_client(tmp_path)

    page = client.get("/login").text

    assert "@keyframes loginEntrance" not in page
    assert "@keyframes loginExit" not in page
    assert ".card.is-exiting" not in page
    assert "animationend" not in page
    assert "window.location.href = target" in page


def test_login_is_circular_liquid_glass(tmp_path):
    """La pagina di accesso resta un cerchio di vetro traslucido con rifrazione."""
    client, _ = make_client(tmp_path)

    page = client.get("/login").text

    assert 'class="card glass-login-orb"' in page
    assert "border-radius:50%" in page
    assert "backdrop-filter:var(--lg-blur)" in page
    assert 'id="lg-refract"' in page
    assert 'class="theme-fab"' in page


def test_login_has_bright_ambient_scene_and_true_glass(tmp_path):
    """Login 1.6.0: sfondo ambientale luminoso e lente bianca traslucida."""
    client, _ = make_client(tmp_path)

    page = client.get("/login").text

    assert 'class="login-ambient"' in page
    assert 'class="login-scene"' in page
    assert 'viewBox="0 0 1600 1000"' in page
    assert "background:rgba(255, 255, 255, 0.14)" in page
    assert "backdrop-filter:blur(22px) saturate(140%)" in page
    assert "border:1px solid rgba(255, 255, 255, 0.35)" in page
    assert "box-shadow:" in page
    # Cerchio tutto in uno: niente anello interno che crea un doppio bordo.
    assert ".card.glass-login-orb::after" not in page
    # Il topic predefinito e' giorno: il vetro luminoso si vede senza toggle.
    assert "localStorage.getItem('dh_theme')==='dark'" in page
    assert "localStorage.getItem('dh_theme')!=='light'" not in page


def test_topbar_status_dot_and_clock_are_not_hidden_by_css(tmp_path):
    """Il pallino di stato e l'orologio restano visibili; su mobile resta il pallino."""
    client, _ = make_client(tmp_path)

    page = client.get("/").text
    assert 'id="sync-pill"' in page
    assert 'id="sync-clock"' in page
    assert 'id="vertical-badge" class="status-indicator"' in page
    assert "dot.style.display = 'inline-block';" in page
    assert "fleet.setAttribute('data-tooltip', tooltip);" in page
    # Il contenitore centrale non deve piu' essere nascosto da nessuna regola.
    assert re.search(r"\.topbar-center\s*\{[^}]*display\s*:\s*flex", page)
    assert not re.search(r"\.topbar-center\s*\{[^}]*display\s*:\s*none", page)
    # La regola base dell'orologio lo mostra e il pallino ha il suo indicatore.
    clock_rule = re.search(r"\.sync-clock\s*\{([^}]*)\}", page)
    assert clock_rule is not None
    assert "display:inline-flex" in clock_rule.group(1)
    assert "display:none" not in clock_rule.group(1)
    assert ".topbar .status-indicator::after" in page
    # Orologio e pallino nella pillola compatta; i separatori e il ruolo no.
    assert ".topbar-center .sync-date," in page
    assert ".topbar-center .sync-clock { display:none; }" in page
    assert ".topbar-center .has-tooltip:hover::after" in page
    # Sotto 1180px resta solo il pallino, senza overflow.
    narrow = page.split("@media (max-width:1180px)", 1)[1].split("@media", 1)[0]
    assert ".topbar-center { flex:0 0 auto; }" in narrow
    assert ".topbar-center .sync-clock { display:none; }" in narrow
    assert "padding:5px" in narrow


def test_dashboard_has_light_and_dark_liquid_glass(tmp_path):
    """Dashboard: tema giorno luminoso e tema notte con gli stessi token."""
    client, _ = make_client(tmp_path)

    page = client.get("/").text

    assert 'class="kpi glass-card"' in page
    assert "--lg-fill:rgba(255,255,255,.78)" in page
    assert "--lg-fill:rgba(32,35,44,.56)" in page
    assert "body.dark" in page
    assert "background-clip:padding-box, border-box" in page
    assert 'id="theme-toggle"' in page
    # Icona sole/luna centrata nel pulsante circolare, in entrambi i temi.
    assert "THEME_ICON_SUN" in page
    assert "THEME_ICON_MOON" in page
    assert ".theme-icon" in page
    assert "align-items:center" in page
    assert "justify-content:center" in page


def test_dashboard_v16_kpi_cards_micro_charts_and_themes(tmp_path):
    """Cruscotto 1.6.0: KPI colorate con micro-grafici, barre e temi netti."""
    client, _ = make_client(tmp_path)

    page = client.get("/").text

    assert 'class="dash-intro"' in page
    assert 'class="dash-title"' in page
    for tone in ("emerald", "teal", "coral", "amber", "lime", "rose", "crimson"):
        assert f'data-tone="{tone}"' in page
    assert page.count('class="kpi-spark"') == 7
    assert page.count('class="kpi-meter"') == 7
    assert page.count('class="spark-line"') == 7
    assert 'class="spark-fill"' in page
    assert "linear-gradient(135deg, var(--kpi-a) 0%, var(--kpi-b) 100%)" in page
    assert "body.dark .kpi.glass-card[data-tone=\"emerald\"]" in page
    # Giorno Ice Fog e notte profonda #0B0D10 / #111318.
    assert "background-color:#F4F6F9" in page
    assert "background-color:#0B0D10" in page
    assert "--surface-solid:#111318" in page
    # Sidebar persistente su desktop e dock nascosta fuori dagli schermi stretti.
    assert "@media (min-width:1101px)" in page
    assert "position:sticky" in page
    assert ".dock { display:none; }" in page
    # Le barre KPI seguono i dati reali.
    assert "function setKpiProgress(key, value, total)" in page
    assert "setKpiProgress('online', online, total);" in page
    # Anche il cruscotto parte in tema giorno se non c'e' una scelta salvata.
    assert "localStorage.getItem('dh_theme')==='dark'" in page
    assert "localStorage.getItem('dh_theme')!=='light'" not in page


def test_login_hides_version_and_commit(tmp_path, monkeypatch):
    """La pagina pubblica di accesso non mostra versione, hash o commit."""
    full = "fb3e242cadd41c27a144a02579768470340df166"
    monkeypatch.setenv("DEVICEHUB_COMMIT", full)
    client, _ = make_client(tmp_path)

    page = client.get("/login").text

    assert 'id="login-build"' not in page
    assert 'class="login-commit"' not in page
    assert f"v{__version__}" not in page
    assert "fb3e242" not in page
    assert full not in page
    assert "__VERSION__" not in page
    assert "__SHORT_COMMIT__" not in page


def test_login_hides_technical_details_without_env(tmp_path, monkeypatch):
    """Senza variabile il login resta pulito: nessun `unknown` tecnico."""
    for name in ("DEVICEHUB_COMMIT", "GIT_COMMIT", "RENDER_GIT_COMMIT", "COMMIT_SHA"):
        monkeypatch.delenv(name, raising=False)
    client, _ = make_client(tmp_path)

    page = client.get("/login").text

    assert 'id="login-build"' not in page
    assert "login-commit" not in page
    assert "unknown" not in page


def test_login_presentation_and_links(tmp_path):
    """Etichetta coerente col login reale, Ricordami spento, link reali."""
    client, _ = make_client(tmp_path)

    page = client.get("/login").text

    assert '<label for="username">Nome utente</label>' in page
    assert "E-mail o nome utente" not in page
    assert '<input id="remember" type="checkbox">' in page
    assert 'id="remember" type="checkbox" checked' not in page
    assert 'href="/verify"' in page
    assert 'href="/#demo"' in page
    assert "Demo in preparazione" in page
    assert "Richiedi una demo" not in page
    assert "privacy" not in page.lower()
    # Assistenza e' pubblica col canale reale; Privacy resta fuori dal login.
    assert 'href="/assistenza"' in page
    assert 'href="/privacy"' not in page
    assert "/auth/login" in page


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


def test_devices_batch_last_command_is_per_device(tmp_path):
    client, store = make_client(tmp_path)
    second = "352093086403656"
    store.save_records(IMEI, [make_record(42.3169, 14.0810, 0.0, 1000)], 8)
    store.save_records(second, [make_record(42.3170, 14.0811, 0.0, 1000)], 8)
    store.record_command(IMEI, "BLOCK", "setdigout 1?", "ui", True, "OK")
    store.record_command(second, "UNBLOCK", "setdigout 0?", "ui", True, "OK")

    payload = client.get("/devices").json()
    by_imei = {item["imei"]: item for item in payload["devices"]}

    assert by_imei[IMEI]["engine_blocked"] is True
    assert by_imei[IMEI]["last_command"]["action"] == "BLOCK"
    assert by_imei[second]["engine_blocked"] is False
    assert by_imei[second]["last_command"]["action"] == "UNBLOCK"


def test_dashboard_refresh_and_map_optimizations_are_wired(tmp_path):
    client, _ = make_client(tmp_path)

    page = client.get("/").text

    # Refresh unico e non sovrapposto: flotta e allarmi in parallelo, nessun
    # polling quando la scheda del browser e' nascosta.
    assert "Promise.allSettled([" in page
    assert "if (refreshInFlight) return refreshInFlight;" in page
    assert "if (document.hidden) return;" in page
    # Allarmi e manutenzione condivisi e deduplicati tra refresh, mappa,
    # verticale e pannello trasporti pesanti.
    assert "function fetchOpenAlerts(force)" in page
    assert "function fetchOpenMaintenance(force)" in page
    assert "openAlertsPromise" in page
    assert "openAlertsFetchedAt" in page
    assert "renderVerticalDashboard(openAlerts)" in page
    # Zone e configurazione verticale riusate passando tra le schede.
    assert "function loadGeofences(force)" in page
    assert "geofencesFetchedAt" in page
    assert "loadGeofences(true)" in page
    assert "function loadSolution(force)" in page
    assert "solutionLoadedAt" in page
    # Solo le viste visibili vengono ridisegnate; la mappa aggiorna i marker
    # in modo incrementale e Google segue il trascinamento con un solo frame.
    assert "function activeTabId()" in page
    assert "function renderDashboardView()" in page
    assert "marker._popupHtml !== popupHtml" in page
    assert "marker._heading !== heading" in page
    assert "function scheduleGoogleViewSync()" in page
    assert "map.on('move zoom', scheduleGoogleViewSync);" in page
    assert "if (googleMapType === next)" in page
    # Salvataggio branding e upload aggiornano lo stato dalla risposta,
    # senza una seconda GET di verifica.
    assert "function applyBranding(data)" in page
    save_block = page.split("async function saveBranding()", 1)[1].split(
        "async function uploadBrandLogo()", 1
    )[0]
    assert "applyBranding(data);" in save_block
    assert "loadBranding();" not in save_block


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


def test_dashboard_has_engine_block_buttons_and_outcome(tmp_path):
    """Pulsanti di blocco/sblocco nella scheda mezzo e nella tabella, con
    conferma previa, endpoint corretto ed esito esplicito per l'operatore."""
    client, _ = make_client(tmp_path)

    page = client.get("/").text

    # Scheda del mezzo selezionato: il testo segue lo stato del veicolo.
    assert 'id="vd-engine" class="danger" onclick="toggleSelectedEngine()"' in page
    assert "Blocca motore" in page
    assert "Sblocca motore" in page
    assert "function toggleSelectedEngine()" in page
    # Tabella flotta: un pulsante per riga, mai due stati insieme.
    assert "function actionButtons(device, compact)" in page
    assert "text: 'Blocca'" in page
    assert "text: 'Sblocca'" in page
    assert "engineBlock(device.imei, true, null, this)" in page
    assert "engineBlock(device.imei, false, null, this)" in page
    # Conferma prima dell'invio: il blocco non parte con un solo clic.
    assert "'Bloccare il motore?'" in page
    assert "'Sbloccare il motore?'" in page
    assert 'Il blocco viene rifiutato se il veicolo risulta in movimento.' in page
    # Endpoint dell'API gia' pronto, con l'operatore per l'audit.
    assert "/engine_block?block=' + block + '&requested_by=dashboard'" in page
    # Esiti mostrati in pagina: inviato, offline, rifiutato, errore.
    assert "Risposta del device: " in page
    assert "Nessuna connessione: comando non inviato" in page
    assert "Dispositivo offline: comando non recapitato" in page
    assert "Comando rifiutato: " in page
    assert "non riuscito. " in page
    # Il comando non va in coda: senza rete non parte e non dice "in coda".
    assert "data.status === 'queued'" not in page
    assert "in coda: parte quando" not in page


def test_engine_block_two_outputs_only_touches_dout1(tmp_path):
    """FMC150 QJIB0: blocco e sblocco agiscono solo su DOUT1."""
    ingest = FakeIngest()
    client, store = make_client(tmp_path, ingest=ingest, douts=2)
    store.save_records(IMEI, [make_record(42.3169, 14.0810, 0.0, 1000)], 8)

    block = client.post(f"/devices/{IMEI}/engine_block?block=true&requested_by=ui")
    assert block.status_code == 200
    assert block.json()["command"] == "setdigout 1?"
    assert block.json()["device_response"] == "OK:setdigout 1?"
    assert block.json()["blocked"] is True

    unblock = client.post(f"/devices/{IMEI}/engine_block?block=false&requested_by=ui")
    assert unblock.status_code == 200
    assert unblock.json()["command"] == "setdigout 0?"
    assert unblock.json()["blocked"] is False

    # DOUT2 (sirena) resta invariata: il secondo digit e' sempre "?".
    assert ingest.commands == ["setdigout 1?", "setdigout 0?"]

    device = client.get("/devices").json()["devices"][0]
    assert device["engine_blocked"] is False

    audit = store.commands(IMEI)
    assert {row["command"] for row in audit} == {"setdigout 1?", "setdigout 0?"}
    assert all(row["accepted"] == 1 for row in audit)


def test_engine_block_reports_offline_device(tmp_path):
    """Device non connesso: 409 con motivo leggibile, nulla di recapitato."""
    client, store = make_client(tmp_path, ingest=DownIngest(), douts=2)
    store.save_records(IMEI, [make_record(42.3169, 14.0810, 0.0, 1000)], 8)

    response = client.post(f"/devices/{IMEI}/engine_block?block=true&requested_by=ui")

    assert response.status_code == 409
    assert "non connesso" in response.json()["detail"]

    audit = store.commands(IMEI)
    assert audit[0]["accepted"] == 0
    assert "non connesso" in audit[0]["detail"]
    assert client.get("/devices").json()["devices"][0]["engine_blocked"] is False


def test_provisioning_text_uses_public_host(tmp_path):
    client, _ = make_client(tmp_path, public_host="gps.test.it", apn="m2m.apn")

    response = client.get(f"/provisioning/{IMEI}/sms.txt")

    assert response.status_code == 200
    assert "setparam 2004:gps.test.it" in response.text
    assert "setparam 2001:m2m.apn" in response.text


def test_activate_unknown_imei_returns_404(tmp_path):
    client, _ = make_client(tmp_path)

    assert client.post("/devices/000/activate").status_code == 404
