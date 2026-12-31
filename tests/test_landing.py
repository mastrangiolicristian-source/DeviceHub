"""Landing pubblica, accesso, verifica report e vista spaziale opzionale."""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.landing import LANDING_CSS, LANDING_PALETTE, PAGE as LANDING_PAGE
from devicehub.spatial import SPATIAL_CSS, SPATIAL_JS, SPATIAL_RAIL
from devicehub.store import TelemetryStore
from devicehub.version import __version__

NODE = shutil.which("node")
WHITE = "#FFFFFF"


def make_client(tmp_path, environment="production", **overrides):
    defaults = {
        "environment": environment,
        "session_secret": "k",
        "api_token": "",
        "admin_password": "",
        "demo_trigger_token": "",
    }
    defaults.update(overrides)
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "landing.db"),
        **defaults,
    )
    store = TelemetryStore(settings.db_path)
    return TestClient(create_app(settings, store)), store


def _luminance(color: str) -> float:
    value = color.lstrip("#")
    red, green, blue = (int(value[index:index + 2], 16) / 255 for index in (0, 2, 4))

    def linear(channel: float) -> float:
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4

    return 0.2126 * linear(red) + 0.7152 * linear(green) + 0.0722 * linear(blue)


def contrast(foreground: str, background: str) -> float:
    first, second = _luminance(foreground), _luminance(background)
    lighter, darker = max(first, second), min(first, second)
    return (lighter + 0.05) / (darker + 0.05)


def test_production_root_shows_public_landing(tmp_path):
    client, _ = make_client(tmp_path)

    response = client.get("/", follow_redirects=False)

    assert response.status_code == 200
    page = response.text
    assert 'class="landing-body"' in page
    assert 'lang="it"' in page
    assert 'href="/login"' in page and "Accedi" in page
    assert 'href="/verify"' in page and "Verifica report" in page
    # Testi richiesti, senza riscritture.
    assert "BEEWING · GPS TRACKING" in page
    assert "DeviceHub" not in page
    assert "Centrale operativa per mezzi d’opera e cantieri" in page
    assert "Se un mezzo si muove fuori orario, lo sai subito." in page
    assert "Non un altro puntino sulla mappa" in page
    assert "Demo in preparazione" in page
    assert "Richiedi la demo di cinque minuti" not in page
    assert "Richiedi una demo" not in page
    assert "Tracker Teltonika" in page and "Privacy GDPR" in page
    assert "Anteprima con dati dimostrativi." in page
    assert "Tre prove, non cento funzioni" in page
    assert "Perché non è il solito GPS?" in page
    assert "Pacchetti chiari, senza sorprese" in page
    assert "Proviamolo su un mezzo, non su un depliant." in page
    for amount in ("Da 1 a 5 mezzi", "Da 6 a 20 mezzi", "Da 21 a 50 mezzi", "Oltre 50 mezzi"):
        assert amount in page
    assert "Nessun dato" in page
    # Nessun claim su funzioni incomplete o certificazioni non possedute.
    for forbidden in (
        "video", "tachigrafo", "logistica avanzata", "chat conducente",
        "routing tablet", "voce live", "esg certificato",
    ):
        assert forbidden not in page.lower(), forbidden
    # Canonical e Open Graph solo con dominio e testi reali approvati.
    assert '<link rel="canonical" href="https://beewing.it/">' in page
    assert '<meta property="og:url" content="https://beewing.it/">' in page
    assert '<meta property="og:site_name" content="BEEWING · GPS TRACKING">' in page
    assert '<meta property="og:title" content="BEEWING · GPS TRACKING · Centrale operativa' in page
    assert '<meta property="og:image" content="https://beewing.it/brand/beewing-logo-hero.png">' in page
    assert '<meta property="og:image:alt" content="BEEWING · GPS TRACKING">' in page
    assert 'src="/brand/beewing-logo-hero.png"' in page
    assert 'src="/brand/beewing-logo-piatto-scuro.png"' in page
    assert "Segnaposto" not in page
    assert 'name="description"' in page and "BEEWING · GPS TRACKING" in page


def test_production_root_uses_landing_without_real_data_or_external_assets(tmp_path):
    client, _ = make_client(tmp_path)

    page = client.get("/").text

    # Nessun asset esterno: l'unico URL assoluto e' il dominio reale per
    # canonical/Open Graph. Nessun endpoint o contatto inventato.
    assert "http://" not in page
    page_without_domain = page.replace("https://beewing.it/", "")
    assert "https://" not in page_without_domain
    assert "mailto:" not in page
    assert "action=" not in page
    assert "fetch(" not in page
    assert '<form class="demo-form" id="demo-form" novalidate data-demo-state="disabled">' in page
    assert 'href="tel:' not in page and "whatsapp" not in page.lower()
    # Assistenza e' pubblica col canale reale; Privacy resta non pubblicata.
    assert 'href="/assistenza"' in page and 'href="/privacy"' not in page
    assert '<link rel="icon" href="/favicon.ico" sizes="any">' in page
    assert '<link rel="apple-touch-icon" href="/apple-touch-icon.png">' in page
    assert 'href="/favicon-32.png"' in page and 'href="/favicon-16.png"' in page


def test_demo_form_is_honest_and_does_not_send(tmp_path):
    client, _ = make_client(tmp_path)

    page = client.get("/").text

    # Finché il canale demo non esiste, i campi sono disattivati: nessuno
    # inserisce recapiti che non possono partire.
    assert page.count("Demo in preparazione") == 1
    assert "<h3>La demo non è ancora attiva</h3>" in page
    assert "Il canale di richiesta demo non è ancora attivo." in page
    assert "Nessun dato viene raccolto, inviato o salvato." in page
    assert "Questo modulo non invia ancora richieste." in page
    assert "non invia ancora" in page.lower()
    assert "event.preventDefault();" in page
    assert "FormData" not in page and "XMLHttpRequest" not in page
    assert 'id="demo-name" name="nome" type="text"' in page and "Nome e cognome" in page
    assert 'id="demo-company" name="azienda" type="text"' in page and "Azienda" in page
    assert 'id="demo-email" name="email" type="email"' in page and "E-mail di lavoro" in page
    assert 'id="demo-phone" name="telefono" type="tel"' in page and "facoltativo" in page
    assert 'id="demo-fleet" name="mezzi" required disabled>' in page
    assert "Numero indicativo di mezzi" in page
    assert 'id="demo-message" name="messaggio" rows="3"' in page and "Messaggio" in page
    assert 'id="demo-privacy" name="privacy" type="checkbox" required disabled>' in page
    assert 'id="demo-website" name="website" type="text" tabindex="-1"' in page
    # La struttura resta pronta per l'attivazione, ma campi e pulsante sono spenti.
    assert page.count("required disabled>") == 5
    assert page.count(" disabled>") >= 8
    assert _form_card(page).count('disabled') >= 9
    assert '<button class="l-btn l-btn-primary" type="submit" disabled aria-disabled="true">Invio non ancora disponibile</button>' in page
    assert "Richiedi la demo</button>" not in page
    assert "Demo in preparazione</button>" not in page
    assert "fetch(" not in page and "http://" not in _form_card(page) and "https://" not in _form_card(page)


def test_production_root_with_session_still_shows_dashboard(tmp_path):
    client, store = make_client(tmp_path)
    store.create_user("admin", "password-admin-1", "admin")
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200

    page = client.get("/", follow_redirects=False)

    assert page.status_code == 200
    assert 'id="tab-map"' in page.text
    assert 'class="landing-body"' not in page.text
    assert 'data-skin="aurora"' in page.text
    assert client.get("/auth/me").status_code == 200


def test_demo_open_mode_keeps_dashboard_on_root(tmp_path):
    client, _ = make_client(tmp_path, environment="demo")

    response = client.get("/", follow_redirects=False)

    assert response.status_code == 200
    assert 'id="tab-map"' in response.text
    assert 'class="landing-body"' not in response.text


def _form_card(page: str) -> str:
    return page.split('<div class="demo-form-card">', 1)[1].split("</section>", 1)[0]


def test_landing_css_is_accessible_responsive_and_static():
    assert "@keyframes" not in LANDING_CSS
    assert "prefers-reduced-motion" in LANDING_CSS
    assert "prefers-reduced-transparency" in LANDING_CSS
    assert ":focus-visible" in LANDING_CSS
    assert "min-height: 48px" in LANDING_CSS
    assert "@media (max-width: 640px)" in LANDING_CSS
    assert "width: var(--l-wrap)" in LANDING_CSS
    # Le note tecniche pubbliche restano fuori dalla landing.
    assert "login-build" not in LANDING_PAGE
    assert "__" not in LANDING_PAGE


def test_landing_palette_contrast():
    for foreground, background in (
        ("ink", "bg"), ("ink", "surface"), ("ink", "surface_alt"), ("ink", "silver"),
        ("muted", "bg"), ("muted", "surface"), ("muted", "silver"),
        ("navy_ink", "navy"), ("navy_ink", "navy_deep"), ("navy_muted", "navy"),
        ("accent_ink", "accent"), ("accent_ink", "accent_hover"),
        ("accent_ink", "accent_soft"), ("accent_ink", "surface"),
        ("ok", "surface"), ("ok", "ok_soft"),
        ("bad", "surface"), ("bad", "bad_soft"),
        ("blue", "surface"), ("blue", "silver"),
    ):
        ratio = contrast(LANDING_PALETTE[foreground], LANDING_PALETTE[background])
        assert ratio >= 4.5, f"{foreground} su {background} = {ratio:.2f}:1"
    # Il giallo BEEWING non si usa come testo su chiaro; porta testo blu notte.
    assert contrast(WHITE, LANDING_PALETTE["accent"]) < 3
    # Bordi dei campi e controlli grafici: almeno 3:1.
    for background in ("surface", "bg"):
        ratio = contrast(LANDING_PALETTE["line_strong"], LANDING_PALETTE[background])
        assert ratio >= 3, f"line_strong su {background} = {ratio:.2f}:1"


def test_landing_has_no_duplicate_ids_and_valid_script(tmp_path):
    client, _ = make_client(tmp_path)
    page = client.get("/").text

    ids = re.findall(r'id="([A-Za-z0-9_-]+)"', page)
    assert {value for value in ids if ids.count(value) > 1} == set()
    if NODE:
        code = "\n".join(re.findall(r"<script>(.*?)</script>", page, re.S))
        script = tmp_path / "landing.js"
        script.write_text(code, encoding="utf-8")
        result = subprocess.run([NODE, "--check", str(script)], capture_output=True, text=True)
        assert result.returncode == 0, result.stderr


def test_spatial_view_is_optional_classic_is_default_and_reuses_actions(tmp_path):
    client, _ = make_client(tmp_path, environment="demo")

    page = client.get("/").text

    # Default classico: il body non parte in modalita' spaziale e non c'e'
    # una nuova preferenza salvata.
    assert "<body>" in page
    assert "spatial-mode" not in page.split("<body>", 1)[1].split(">", 1)[0]
    assert "dh_view" not in page
    assert "localStorage.setItem('dh_spatial" not in page
    # Controlli di ingresso e uscita.
    assert 'id="view-toggle"' in page and "Vista spaziale" in page
    assert 'id="side-view-toggle"' in page
    # Un solo comando di uscita: il toggle in topbar. Niente "Vista classica"
    # duplicata nell'intestazione spaziale.
    assert 'id="spatial-exit"' not in page
    assert 'class="spatial-exit"' not in page
    assert "const compact = window.matchMedia && window.matchMedia('(max-width: 640px)').matches;" in page
    assert "active ? (compact ? 'Classica' : 'Vista classica') : (compact ? 'Spaziale' : 'Vista spaziale')" in page
    assert "view-toggle-label { display: inline; }" in SPATIAL_CSS
    assert "function setViewMode(mode)" in page
    assert "function toggleViewMode()" in page
    assert "function spatialOpen(tabId)" in page
    # Icone circolari richieste, con etichette testuali (non solo colore).
    for tab, label in (
        ("tab-dashboard", "Dashboard"), ("tab-map", "Mappa"), ("tab-fleet", "Flotta"),
        ("tab-soc", "SOC"), ("tab-maintenance", "Manutenzione"),
        ("tab-missions", "Missioni"), ("tab-esg", "Report"),
    ):
        marker = f'data-spatial-tab="{tab}"'
        assert marker in page
        chunk = page.split(marker, 1)[1].split("</button>", 1)[0]
        assert label in chunk
    assert page.count('class="spatial-orb"') == 7
    # Finestra SOC, mappa, scheda mezzo e replay riusano gli elementi esistenti.
    assert 'id="spatial-soc"' in page
    assert "function renderSpatialSoc()" in page
    assert "ackAlert(alert.id);" in page
    assert page.count("function ackAlert(") == 1
    assert "replaySelected();" in page
    assert "showTab('tab-map'" in page
    assert page.count("function showTab(") == 1
    assert page.count("/engine_block?block=") == 1
    assert "toggleSelectedEngine" in page
    assert "syncSpatialUi();" in page
    assert "button.hidden = tabIsHidden(tabId);" in page
    assert "socAvailable" in page
    # Su mobile la griglia lascia il posto a una colonna leggibile.
    assert "flex-direction: column" in SPATIAL_CSS
    assert "min-height: 44px" in SPATIAL_CSS
    assert "@media (prefers-reduced-motion: reduce)" in SPATIAL_CSS
    assert "@media (prefers-reduced-transparency: reduce)" in SPATIAL_CSS


def test_spatial_rail_hides_tabs_not_allowed_for_manager(tmp_path):
    client, store = make_client(tmp_path)
    tenant = store.ensure_tenant("Cantiere Alfa")
    store.create_user("capo", "password-capo-1", "manager", tenant_id=tenant)
    assert client.post(
        "/auth/login", json={"username": "capo", "password": "password-capo-1"}
    ).status_code == 200

    page = client.get("/").text

    # I moduli opzionali sono spenti: la scheda e' gia' nascosta nel primo HTML
    # e lo script della vista spaziale applica la stessa visibilita' alle icone.
    assert re.search(r'<section id="tab-soc"[^>]*hidden', page)
    assert re.search(r'<section id="tab-missions"[^>]*hidden', page)
    assert "function syncSpatialUi()" in page
    assert "button.hidden = tabIsHidden(tabId);" in page
    assert 'id="spatial-soc"' in page


def test_landing_css_and_spatial_css_have_no_template_placeholders():
    for text in (LANDING_CSS, SPATIAL_CSS, SPATIAL_JS, SPATIAL_RAIL):
        assert "__SPATIAL_" not in text
        assert "__LANDING_" not in text
    assert f"v{__version__}" not in LANDING_PAGE
