"""Regole di qualità visiva: icone outline, gerarchia, menu, target touch."""

from __future__ import annotations

import re
from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.icons import PATHS, icon
from devicehub.landing import LANDING_CSS
from devicehub.quality import QUALITY_CSS, QUALITY_LOGIN_CSS
from devicehub.store import TelemetryStore

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2728\u2699]")


def make_client(tmp_path, environment="demo"):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "quality.db"),
        environment=environment,
        session_secret="k",
        api_token="",
        admin_password="",
        demo_trigger_token="",
    )
    store = TelemetryStore(settings.db_path)
    return TestClient(create_app(settings, store)), store


def test_single_outline_icon_family_replaces_emoji_and_initials(tmp_path):
    for name in PATHS:
        svg = icon(name)
        assert 'viewBox="0 0 24 24"' in svg
        assert 'stroke-width="1.5"' in svg
        assert 'stroke-linecap="round"' in svg and 'stroke-linejoin="round"' in svg
        assert 'stroke="currentColor"' in svg
        assert 'class="ui-ico"' in svg
        assert 'aria-hidden="true"' in svg

    client, _ = make_client(tmp_path)
    pages = {
        "dashboard": client.get("/").text,
        "login": client.get("/login").text,
        "landing": client.get("/", follow_redirects=False).text,
    }
    # La landing in produzione e' pubblica; in demo la dashboard basta per il controllo.
    for page in pages.values():
        assert not EMOJI.search(page)
        assert "@@ICON:" not in page and "__THEME_ICON__" not in page

    dashboard = pages["dashboard"]
    assert dashboard.count('class="ui-ico') >= 40
    assert 'id="side-avatar" aria-hidden="true"><svg class="ui-ico' in dashboard
    assert "sideAvatar.textContent = initials" not in dashboard
    assert "const initials = displayName" not in dashboard
    assert "const AUDIO_ICON_ON = '<svg class=\"ui-ico\"" in dashboard
    assert "const AUDIO_ICON_OFF = '<svg class=\"ui-ico\"" in dashboard

    login = pages["login"]
    assert 'class="theme-fab"' in login
    assert 'class="ui-ico theme-icon"' in login
    assert "THEME_ICON_SUN" in login and "THEME_ICON_MOON" in login


def test_dashboard_puts_map_and_alerts_before_decorative_kpi(tmp_path):
    client, _ = make_client(tmp_path)
    page = client.get("/").text

    priority = page.index('class="dash-priority"')
    kpis = page.index('<div class="kpis">', priority)
    assert priority < kpis
    assert 'id="dash-soc-shortcut"' in page
    assert "dash-priority-primary" in page and "Apri mappa" in page
    assert "Centro allarmi SOC" in page
    # Il conteggio degli allarmi aggiorna anche il collegamento del cruscotto.
    assert "dashSocCount" in page
    assert "dashSocShortcut.hidden = tabIsHidden('tab-soc')" in page

    # KPI sobrie: niente micro-grafici, barre o gradienti decorativi sulla card.
    assert ".kpi.glass-card[data-tone]::after { display:none; }" in QUALITY_CSS
    assert ".kpi-spark,\n  html[data-skin=\"aurora\"] .kpi-meter { display:none !important; }" in QUALITY_CSS
    assert '.kpis .kpi[data-kpi="alerts"] { order:-1; }' in QUALITY_CSS
    assert "background-image:none" in QUALITY_CSS
    assert "min-height:44px" in QUALITY_CSS
    assert "prefers-reduced-transparency" in QUALITY_CSS


def test_progressive_disclosure_of_secondary_commands(tmp_path):
    client, _ = make_client(tmp_path)
    page = client.get("/").text

    quick = page.split('class="quick-controls"', 1)[1].split("</div>", 1)[0]
    menu = page.split('id="tools-menu"', 1)[1].split("</div>\n  </div>\n</header>", 1)[0]
    assert 'id="view-toggle"' in quick and 'id="theme-toggle"' in quick
    assert 'id="audio-toggle"' not in quick
    assert 'id="audio-toggle"' in menu and 'id="token"' in menu
    assert "tools-theme" in menu
    assert "changePassword()" in menu and "logout()" in menu

    assert ".topbar .tools-menu {" in QUALITY_CSS
    assert "display:none; position:absolute;" in QUALITY_CSS
    assert ".topbar .tools-toggle { display:inline-flex; }" in QUALITY_CSS
    assert "min-width:84px" in QUALITY_CSS
    assert ".topbar .quick-controls .theme-toggle { display:none; }" in QUALITY_CSS


def test_landing_and_login_hierarchy_and_mobile_fit(tmp_path):
    client, _ = make_client(tmp_path, environment="production")
    landing = client.get("/").text
    login = client.get("/login").text

    direct_header = re.search(
        r'<div class="landing-header-actions">.*?<details class="landing-menu">', landing, re.S
    ).group(0)
    assert 'class="l-btn l-btn-secondary"' in direct_header
    assert 'class="l-btn l-btn-primary"' not in direct_header
    assert landing.count('class="l-btn l-btn-primary" href="#demo"') >= 1
    assert "min-height: 44px" in LANDING_CSS
    assert "radial-gradient(900px 520px" not in LANDING_CSS
    # L'anteprima resta l'unica scena con velatura illustrativa.
    assert "Anteprima con dati dimostrativi." in landing

    assert login.count('class="ui-ico theme-icon"') >= 1
    # Le regole mobile della qualità vincono sulla vecchia scala ridotta.
    assert ".login-eyebrow { font-size:11px; }" in QUALITY_LOGIN_CSS
    assert "border-radius:32px !important" in QUALITY_LOGIN_CSS
    assert "min-height:48px" in QUALITY_LOGIN_CSS
    assert "min-height:44px" in QUALITY_LOGIN_CSS
    assert ".login-foot > span[aria-hidden=\"true\"] { display:none; }" in QUALITY_LOGIN_CSS


def test_accessible_tools_menu_and_audio_state(tmp_path):
    client, _ = make_client(tmp_path)
    page = client.get("/").text

    assert 'id="tools-toggle"' in page and 'aria-expanded="false"' in page
    assert "function toggleToolsMenu(event)" in page
    assert "toggle.setAttribute('aria-expanded', 'true')" in page
    assert "const first = menu.querySelector('input:not([disabled]), button:not([disabled])');" in page
    assert "function closeToolsMenu(restoreFocus)" in page
    assert "menu.contains(document.activeElement)" in page
    assert "toggle.focus()" in page
    assert "event.composedPath" in page
    assert "closeToolsMenu(true)" in page
    # Lo stato audio resta scritto per esteso e leggibile nel menu secondario.
    assert 'aria-label="Altri comandi"' in page
    assert '<span class="audio-label">Audio attivo</span>' in page
    assert "label.textContent = audioAlertsEnabled ? 'Audio attivo' : 'Audio spento';" in page
    assert "button.setAttribute('aria-pressed', audioAlertsEnabled ? 'true' : 'false');" in page
    assert "'Disattiva avvisi sonori e vocali'" in page
    assert "'Attiva avvisi sonori e vocali'" in page
    assert "iconHost.innerHTML = audioAlertsEnabled ? AUDIO_ICON_ON : AUDIO_ICON_OFF;" in page
    assert "html[data-skin=\"aurora\"] .topbar .tools-toggle:focus-visible," in QUALITY_CSS
    assert "html[data-skin=\"aurora\"] .topbar .tools-menu button:focus-visible," in QUALITY_CSS
    assert "html[data-skin=\"aurora\"] .topbar .tools-menu input:focus-visible" in QUALITY_CSS
    assert "html[data-skin=\"aurora\"] .topbar .tools-menu .audio-label { display:inline; }" in QUALITY_CSS


def test_mobile_critical_hud_is_compact_and_dismissible(tmp_path):
    client, _ = make_client(tmp_path)
    page = client.get("/").text

    assert 'id="emergency-hud" hidden aria-live="assertive" aria-label="Allarme critico"' in page
    assert 'class="eh-close"' in page and 'aria-label="Chiudi pannello"' in page
    assert "function dismissEmergencyHud()" in page
    assert "html[data-skin=\"aurora\"] .emergency-hud .eh-close" in QUALITY_CSS
    assert "width:44px; height:44px; padding:0; flex:0 0 44px;" in QUALITY_CSS
    # Su mobile l'HUD sta sopra la dock, compatto, senza coprire i comandi.
    assert "top:auto; bottom:104px; transform:translateX(-50%);" in QUALITY_CSS
    assert "width:calc(100vw - 16px); padding:12px 16px; border-radius:20px;" in QUALITY_CSS
    assert "html[data-skin=\"aurora\"] .emergency-hud .emergency-head { min-height:44px; }" in QUALITY_CSS
    assert "flex:0 0 auto; min-height:44px; padding:8px 12px; font-size:12px;" in QUALITY_CSS
    assert "scrollbar-width:none; -webkit-overflow-scrolling:touch;" in QUALITY_CSS


def test_spatial_search_and_marker_keyboard_selection(tmp_path):
    client, _ = make_client(tmp_path)
    page = client.get("/").text

    assert 'role="combobox" aria-autocomplete="list" aria-expanded="false"' in page
    assert 'aria-controls="map-search-results" autocomplete="off"' in page
    assert 'id="map-search-results" role="listbox"' in page
    assert "class: 'map-search-option' + (active ? ' active' : '')," in page
    assert "onclick: function () { mapSearchPick(device.imei); }" in page
    assert "input.setAttribute('aria-activedescendant'" in page
    assert "function mapSearchPick(imei)" in page
    assert "closeMapSearchResults();" in page and "selectVehicle(imei);" in page
    assert "function mapSearchKey(event)" in page
    assert "'ArrowDown'" in page and "'ArrowUp'" in page
    # Marker raggiungibili da tastiera e selezionabili con Invio o Spazio.
    assert "node.setAttribute('role', 'button');" in page
    assert "node.setAttribute('tabindex', '0');" in page
    assert "node.setAttribute('aria-label', 'Seleziona ' + (device ? vehicleLabel(device) : imei));" in page
    assert "event.key !== 'Enter' && event.key !== ' '" in page
    assert "if (current) selectVehicle(current);" in page
    assert "keyboard: true," in page
    assert "syncMarkerAccessibility();" in page
    assert "html[data-skin=\"aurora\"] .map-search-option {" in QUALITY_CSS
    assert "width:100%; min-height:44px; padding:8px 12px; text-align:left;" in QUALITY_CSS
    assert "html[data-skin=\"aurora\"] .gps-marker-host:focus-visible .gps-marker {" in QUALITY_CSS
    assert "box-shadow:0 0 0 3px var(--au-accent), 0 0 0 6px var(--au-surface), var(--au-shadow-lift);" in QUALITY_CSS


def test_contrast_aa_overrides_for_cta_and_login_glass(tmp_path):
    client, _ = make_client(tmp_path, environment="production")
    landing = client.get("/").text
    login = client.get("/login").text

    # La CTA rossa non eredita il navy del link generico: bianco su rosso (5.6:1).
    assert ".landing-body a.l-btn-primary," in LANDING_CSS
    assert ".landing-body a.l-btn-primary:hover { color: #FFFFFF; }" in LANDING_CSS
    assert "class=\"l-btn l-btn-primary\"" in landing
    # Login chiaro: lente piu' lattea con testo navy e campi chiari leggibili.
    assert "body:not(.dark) .card.glass-login-orb {" in QUALITY_LOGIN_CSS
    assert "background:rgba(247,250,255,.80) !important;" in QUALITY_LOGIN_CSS
    assert "color:#10213A !important; text-shadow:none !important;" in QUALITY_LOGIN_CSS
    assert "background:rgba(255,255,255,.90) !important;" in QUALITY_LOGIN_CSS
    assert "background:#172033 !important; background-image:none !important;" in QUALITY_LOGIN_CSS
    # Login notte: campo scuro con testo bianco, mai bianco su chiaro.
    assert "body.dark .card.glass-login-orb {" in QUALITY_LOGIN_CSS
    assert "background:rgba(13,20,34,.80) !important;" in QUALITY_LOGIN_CSS
    assert "background:rgba(6,12,24,.74) !important;" in QUALITY_LOGIN_CSS
    assert "background:rgba(13,20,34,.80) !important;" in login
    assert "rgba(6,12,24,.74) !important" in login
