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
from devicehub.spatial import SPATIAL_CSS, SPATIAL_JS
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
    assert 'id="tools-menu" tabindex="-1"' in page
    assert "function toggleToolsMenu(event)" in page
    assert "toggle.setAttribute('aria-expanded', 'true')" in page
    # All'apertura il fuoco non finisce nel campo token: va al pannello solo
    # se l'apertura arriva da tastiera; mouse e tocco non forzano il focus.
    assert "if (!event || event.detail === 0) menu.focus();" in page
    assert "menu.querySelector('input:not([disabled])" not in page
    assert "function closeToolsMenu(restoreFocus)" in page
    assert "const focusInside" not in page
    # Il focus torna al pulsante solo per Escape o chiusura esplicita.
    assert "if (toggle && restoreFocus) toggle.focus();" in page
    assert "event.composedPath" in page
    assert "closeToolsMenu(true)" in page
    # Clic esterno: chiusura senza ripristinare il focus.
    outside = page.split("document.addEventListener('click', function (event) {", 1)[1].split("// Scorciatoie globali", 1)[0]
    assert "closeToolsMenu();" in outside
    assert "closeToolsMenu(true)" not in outside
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
    assert "html[data-skin=\"aurora\"] .topbar .tools-menu:focus-visible {" in QUALITY_CSS
    assert "html[data-skin=\"aurora\"] .topbar .tools-menu .audio-label { display:inline; }" in QUALITY_CSS
    # Salva solido e coerente con la palette BEEWING, non un gradiente.
    assert "background:var(--au-accent); background-image:none; color:var(--au-accent-ink);" in QUALITY_CSS
    assert "border:1px solid var(--au-accent); box-shadow:none; filter:none;" in QUALITY_CSS
    # Testi dei comandi mai tagliati nello spazio stretto del menu mobile.
    assert "padding:8px 6px; font-size:12.5px; white-space:nowrap; overflow:visible;" in QUALITY_CSS


def test_mobile_critical_hud_is_compact_and_dismissible(tmp_path):
    client, _ = make_client(tmp_path)
    page = client.get("/").text

    assert 'id="emergency-hud" hidden aria-live="assertive" aria-label="Allarme critico"' in page
    assert 'class="eh-close"' in page and 'aria-label="Chiudi pannello"' in page
    assert "function dismissEmergencyHud()" in page
    assert "html[data-skin=\"aurora\"] .emergency-hud .eh-close" in QUALITY_CSS
    assert "width:44px; height:44px; padding:0; flex:0 0 44px;" in QUALITY_CSS
    # L'HUD sta nel flusso sotto la topbar: riserva spazio e non copre
    # titolo, KPI, filtri o dock. Su desktop diventa una barra compatta.
    assert "position:relative !important; top:auto !important; left:auto !important; right:auto !important;" in QUALITY_CSS
    assert "bottom:auto !important; transform:none !important; z-index:auto;" in QUALITY_CSS
    assert "width:min(760px, calc(100% - 32px)); margin:12px auto 0;" in QUALITY_CSS
    assert "display:grid; grid-template-columns:auto minmax(0,1fr) auto; align-items:center;" in QUALITY_CSS
    assert "width:calc(100% - 20px); margin:10px auto 0; padding:10px 14px; border-radius:18px;" in QUALITY_CSS
    assert "html[data-skin=\"aurora\"] .emergency-hud .emergency-head { min-height:44px; }" in QUALITY_CSS
    assert "display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:4px;" in QUALITY_CSS
    assert "width:100%; min-height:44px; padding:6px 4px; font-size:10.5px;" in QUALITY_CSS
    assert "bottom:104px" not in QUALITY_CSS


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

    # La CTA gialla non eredita il navy del link generico: testo blu notte AA.
    assert ".landing-body a.l-btn-primary," in LANDING_CSS
    assert ".landing-body a.l-btn-primary:hover { color: var(--l-accent-ink); }" in LANDING_CSS
    assert "--l-accent-ink: #0A1F44;" in LANDING_CSS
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
    assert '<div class="login-eyebrow">Accesso</div>' in login
    assert '>Login<' not in login


def test_final_visual_refinements_status_rail_toolbar_and_zone(tmp_path):
    client, _ = make_client(tmp_path)
    dashboard = client.get("/").text

    # "Parziale" lascia spazio a un dato comprensibile: 2/3 online.
    assert "online + '/' + total + ' online'" in dashboard
    assert "'Parziale'" not in dashboard
    # Rail desktop piu' larga e etichetta Manutenzione non tagliata.
    assert "grid-template-columns: 106px minmax(0, 1fr) 340px;" in SPATIAL_CSS
    assert "font-size:10px; line-height:1.2; letter-spacing:-.01em;" in QUALITY_CSS
    assert "body.spatial-mode .map-controls #map-note { display:none; }" in SPATIAL_CSS
    # Scheda mezzo: zona breve in spaziale, indirizzo completo in classica.
    assert 'class="vehicle-address">' in dashboard
    assert '<span class="vd-classic-only">Indirizzo attuale</span>' in dashboard
    assert '<span class="vd-spatial-only" hidden>Zona</span>' in dashboard
    assert '<strong id="vd-zone" class="vd-spatial-only" hidden>' in dashboard
    assert "function shortZoneFromAddress(data)" in dashboard
    assert "html[data-skin=\"aurora\"] body.spatial-mode #vehicle-card .vehicle-address .vd-classic-only { display:none; }" in QUALITY_CSS
    assert "html[data-skin=\"aurora\"] body.spatial-mode #vehicle-card .vehicle-address .vd-spatial-only { display:block; }" in QUALITY_CSS
    assert "html[data-skin=\"aurora\"] body:not(.spatial-mode) #vehicle-card .vehicle-address .vd-spatial-only { display:none; }" in QUALITY_CSS
    assert "node.hidden = active;" in SPATIAL_JS
    assert "node.hidden = !active;" in SPATIAL_JS


def test_visual_review_cleanups_and_demo_form_state(tmp_path):
    client, _ = make_client(tmp_path, environment="production")
    landing = client.get("/").text
    login = client.get("/login").text
    dashboard = make_client(tmp_path, environment="demo")[0].get("/").text

    # Niente versione, commit o "unknown" nell'interfaccia operativa.
    assert 'id="brand-build"' not in dashboard
    assert 'class="brand-tip' not in dashboard
    assert 'class="brand-badge"' not in dashboard
    assert "FLEETHUD" not in dashboard
    assert 'class="brand-product">BEEWING · GPS TRACKING' in dashboard
    assert '<div class="sub">BEEWING · GPS TRACKING</div>' in dashboard
    assert "<title>" in dashboard and "- BEEWING · GPS TRACKING</title>" in dashboard
    assert 'href="/favicon.ico"' in dashboard and 'href="/apple-touch-icon.png"' in dashboard
    assert 'href="/favicon-32.png"' in dashboard and 'href="/favicon-16.png"' in dashboard
    assert 'const PLATFORM_BRAND = "BEEWING · GPS TRACKING";' in dashboard
    assert "function syncBrandChip()" in dashboard
    assert "html[data-skin=\"aurora\"] .topbar .brand-product[hidden] { display:none !important; }" in QUALITY_CSS
    # Badge SOC in italiano: le etichette visibili non usano HIGH/CRITICAL.
    assert "CRITICAL: 'Critica', HIGH: 'Alta', MEDIUM: 'Media', LOW: 'Bassa', INFO: 'Informativa'" in dashboard
    assert "return SOC_SEVERITY_LABELS[severity] || 'Non classificata';" in dashboard
    assert "text: socSeverityLabel(alert)" in dashboard
    # Scheda mezzo in vista spaziale: spazio sotto per i pulsanti e nome
    # mezzo non troncato a una sigla.
    assert "right: 16px; bottom: 134px; width: 320px; padding: 12px 14px 14px;" in SPATIAL_CSS
    assert "max-height: calc(100% - 150px);" in SPATIAL_CSS
    assert "height: 460px !important; min-height: 460px;" in SPATIAL_CSS
    assert "html[data-skin=\"aurora\"] body.spatial-mode #vehicle-card .vehicle-actions { margin-top: 4px; }" in SPATIAL_CSS
    assert "flex: 0 1 230px; min-width: 132px;" in SPATIAL_CSS
    assert "html[data-skin=\"aurora\"] body.spatial-mode .map-telemetry .mt-ident strong," in SPATIAL_CSS
    assert "overflow-wrap: anywhere; line-height: 1.2;" in SPATIAL_CSS
    assert "left: 12px; right: 12px; bottom: 164px; width: auto;" in SPATIAL_CSS
    assert "left: 8px; right: 8px; bottom: 148px; padding: 10px 12px;" in SPATIAL_CSS
    # Marchi approvati: app icon nel segno quadrato, logo del tenant
    # prioritario quando caricato; niente segnaposto.
    assert 'html[data-skin="aurora"] .brand-mark.has-logo .brand-default-logo' in dashboard
    assert 'html[data-skin="aurora"] .brand-mark.has-logo .brand-default-logo {\n    display:none;\n  }' in dashboard
    assert 'class="brand-default-logo" src="/brand/beewing-app-icon-192.png"' in dashboard
    assert 'class="login-logo"' in login
    assert 'src="/brand/beewing-logo-piatto-scuro.png" alt="BEEWING · GPS TRACKING"' in login
    assert "Segnaposto logo BEEWING" not in dashboard
    assert "Segnaposto tecnico" not in dashboard
    assert "Segnaposto logo BEEWING" not in landing and "Segnaposto logo BEEWING" not in login
    assert "Segnaposto tecnico" not in landing and "Segnaposto tecnico" not in login
    assert "- Fleet VisionOS" not in dashboard
    assert "unknown</span>" not in dashboard and "v1.9.0" not in dashboard
    # KPI senza percentuali o badge decorativi; mappa contrastata; marker 44px.
    assert "html[data-skin=\"aurora\"] .kpi.glass-card .kpi-tag { display:none !important; }" in QUALITY_CSS
    assert "filter:contrast(1.2) saturate(1.06) brightness(.93);" in QUALITY_CSS
    assert "html[data-skin=\"aurora\"] .gps-marker-host .gps-marker { width:44px; height:44px; }" in QUALITY_CSS
    assert "iconSize: [44, 44], iconAnchor: [22, 22], popupAnchor: [0, -22]" in dashboard
    # Sidebar senza marchio duplicato su desktop; un solo comando Vista classica.
    assert "html[data-skin=\"aurora\"] body:not(.spatial-mode) .sidebar .brand { display:none; }" in QUALITY_CSS
    assert 'id="spatial-exit"' not in dashboard
    assert 'class="spatial-exit"' not in dashboard
    assert "active ? (compact ? 'Classica' : 'Vista classica') : (compact ? 'Spaziale' : 'Vista spaziale')" in dashboard
    assert "view-toggle-label { display: inline; }" in SPATIAL_CSS
    # Mappa spaziale: export nascosto, mappa prima della rail su mobile.
    assert "html[data-skin=\"aurora\"] body.spatial-mode #tab-map > .map-under { display:none !important; }" in QUALITY_CSS
    assert "order: 2; width: 100%; grid-column: auto; grid-row: auto;" in dashboard
    assert "mask-image: linear-gradient(to right, #000 calc(100% - 30px), transparent);" in dashboard
    # IMEI mascherato nelle superfici di selezione e nella scheda mezzo.
    assert "function maskImei(value)" in dashboard
    assert "(device.model || 'Tracker') + ' · IMEI ' + maskImei(device.imei)" in dashboard
    assert "text: maskImei(device.imei) + ' · ' + status.label" in dashboard
    # Modulo demo disattivato: nessun recapito può essere digitato o inviato.
    assert landing.count("Demo in preparazione") == 1
    assert "<h3>La demo non è ancora attiva</h3>" in landing
    assert "Questo modulo non invia ancora richieste." in landing
    assert "required disabled>" in landing
    assert '<select id="demo-fleet" name="mezzi" required disabled>' in landing
    assert '<button class="l-btn l-btn-primary" type="submit" disabled aria-disabled="true">Invio non ancora disponibile</button>' in landing
    assert "Richiedi la demo</button>" not in landing
    assert "event.preventDefault();" in landing
    assert "FormData" not in landing and "XMLHttpRequest" not in landing
    # Nome pubblico nuovo ovunque nelle pagine pubbliche.
    assert "BEEWING · GPS TRACKING" in landing and "DeviceHub" not in landing
    assert "BEEWING · GPS TRACKING" in login and "DeviceHub" not in login
    assert "Nessun dato viene raccolto, inviato o salvato." in landing
    # Login: etichetta italiana.
    assert '<div class="login-eyebrow">Accesso</div>' in login


def test_screenshot_refinements_login_spatial_labels_demo_kpi_and_header(tmp_path):
    prod, _ = make_client(tmp_path, environment="production")
    login = prod.get("/login").text
    demo, _ = make_client(tmp_path, environment="demo")
    dashboard = demo.get("/").text

    # Login su navy del marchio, con il logo approvato che tiene BEEWING su
    # una riga e GPS TRACKING sotto, senza scenario tramonto.
    assert 'src="/brand/beewing-logo-piatto-scuro.png" alt="BEEWING · GPS TRACKING"' in login
    assert "#FF9A62" not in login and "#FFD08A" not in login
    assert "linear-gradient(135deg,#06152E 0%,#0A1F44 52%,#0D3166 100%)" in login
    assert "width:220px; max-width:100%; height:auto;" in login
    assert '.login-logo { width:230px; }' in login

    # Etichette scheda mezzo brevi: nessun troncamento su mobile.
    assert '<span>Segnale</span>' in dashboard
    assert '<span>Distanza</span>' in dashboard
    assert '<span>Carburante</span>' in dashboard
    assert 'Ultimo segnale' not in dashboard
    assert 'Distanza residua' not in dashboard
    assert 'Carburante / carico' not in dashboard

    # La telemetria spaziale desktop ha due righe: ricerca con contatore
    # sopra, filtri sotto; il pannello SOC scorre solo negli allarmi.
    assert 'grid-template-areas: "main search" "filters filters";' in SPATIAL_CSS
    assert 'minmax(220px, 280px)' in SPATIAL_CSS
    assert "flex: 1 1 auto; min-height: 0; overflow-y: auto; overflow-x: hidden;" in SPATIAL_CSS
    assert "max-height: calc(100vh - 320px);" in SPATIAL_CSS
    assert "overflow: hidden; padding: 16px 16px 14px; border-radius: 26px;" in SPATIAL_CSS
    assert "white-space: nowrap; overflow: visible; text-overflow: clip;" in SPATIAL_CSS

    # KPI e velocita': solo i tracker connessi contano come in movimento o
    # con motore acceso; un mezzo offline non mostra una velocita' vecchia.
    assert "d.connected && (d.speed || 0) > 1" in dashboard
    assert "d.connected && Number(d.ignition) > 0" in dashboard
    assert "const speed = device.connected ? Math.round(Number(device.speed) || 0) : 0;" in dashboard
    assert "speedValue.textContent = device.connected ? speed : '—';" in dashboard
    assert "device.connected ? Math.round(device.speed || 0) + ' km/h' : '—'" in dashboard

    # Etichette allarme operative in italiano, senza codici tecnici in primo piano.
    assert "SOS: 'Pulsante SOS'," in dashboard
    assert "THEFT: 'Movimento a motore spento'," in dashboard
    assert "const criticalLabel = alertKindLabel(critical.kind);" in dashboard
    assert "criticalDetail.toLowerCase().indexOf(criticalLabel.toLowerCase()) === 0" in dashboard
    assert "return ALERT_KIND_LABELS[code] || 'Allarme';" in dashboard

    # Padding finale mobile: il dock non copre le ultime card.
    assert "padding-bottom: calc(132px + env(safe-area-inset-bottom, 0px));" in QUALITY_CSS
