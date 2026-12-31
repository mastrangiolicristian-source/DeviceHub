"""Configurazione pubblica dormiente: demo, assistenza e privacy."""

from __future__ import annotations

import re
import sqlite3
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.demo_requests import (
    DemoDeliveryError,
    DemoHoneypotError,
    DemoRateLimitError,
    DemoRateLimiter,
    DemoUnavailableError,
    DemoValidationError,
    parse_demo_request,
    submit_demo_request,
)
from devicehub.public_pages import SUPPORT_BASE_TEXT
from devicehub.public_site import (
    DEFAULT_PLATFORM_NAME,
    DEFAULT_DEMO_ADDRESS,
    DEFAULT_PRIVACY_ADDRESS,
    DEFAULT_PUBLIC_DOMAIN,
    DEFAULT_SUPPORT_ADDRESS,
    ENV_DEMO_ADDRESS,
    ENV_DEMO_EMAIL_PROVIDER,
    ENV_DEMO_FORM_ENABLED,
    ENV_PLATFORM_NAME,
    ENV_PRIVACY_ADDRESS,
    ENV_PRIVACY_CONTENT_APPROVED,
    ENV_PRIVACY_CONTROLLER,
    ENV_PRIVACY_LAST_UPDATED,
    ENV_PUBLIC_DOMAIN,
    ENV_SUPPORT_ADDRESS,
    ENV_SUPPORT_HOURS,
    ENV_SUPPORT_RESPONSE_TIME,
    PublicSiteConfig,
)
from devicehub.store import TelemetryStore

DOMAIN = "azienda-esempio.test"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PUBLIC_ENV = (
    ENV_PLATFORM_NAME, ENV_PUBLIC_DOMAIN, ENV_DEMO_ADDRESS, ENV_SUPPORT_ADDRESS,
    ENV_PRIVACY_ADDRESS, ENV_DEMO_FORM_ENABLED, ENV_DEMO_EMAIL_PROVIDER,
    ENV_SUPPORT_HOURS, ENV_SUPPORT_RESPONSE_TIME, ENV_PRIVACY_CONTROLLER,
    ENV_PRIVACY_LAST_UPDATED, ENV_PRIVACY_CONTENT_APPROVED,
)
VALID_PAYLOAD = {
    "nome": "Mario Prova",
    "azienda": "Impresa Prova",
    "email": "mario.prova@azienda-esempio.test",
    "telefono": "+39 000 0000000",
    "mezzi": "6-20",
    "messaggio": "Vorrei vedere la demo.",
    "privacy": True,
    "website": "",
}


def full_config(**overrides) -> PublicSiteConfig:
    data = dict(
        platform_name="Piattaforma Esempio",
        public_domain=DOMAIN,
        demo_address=f"demo@{DOMAIN}",
        support_address=f"assistenza@{DOMAIN}",
        privacy_address=f"privacy@{DOMAIN}",
        demo_enabled=True,
        demo_email_provider="fornitore-transazionale-test",
        privacy_controller="Azienda Esempio S.r.l. (test)",
        privacy_last_updated="2026-12-29",
        privacy_content_approved=True,
    )
    data.update(overrides)
    return PublicSiteConfig(**data)


class FakeSender:
    def __init__(self, fail: bool = False) -> None:
        self.calls: list[tuple[object, str]] = []
        self.fail = fail

    def __call__(self, request, recipient: str) -> None:
        self.calls.append((request, recipient))
        if self.fail:
            raise RuntimeError("fornitore non disponibile")


def make_client(tmp_path, environment="production", public=None, name="public"):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / f"{name}.db"),
        environment=environment,
        session_secret="k",
        api_token="",
        admin_password="",
        demo_trigger_token="",
        public_site=public if public is not None else PublicSiteConfig(),
    )
    store = TelemetryStore(settings.db_path)
    app = create_app(settings, store)
    return TestClient(app), app


def db_counts(path: str) -> dict[str, int]:
    with sqlite3.connect(path) as conn:
        tables = [row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )]
        return {table: conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0] for table in tables}


def test_default_public_config_uses_real_beewing_identity_and_stays_closed(monkeypatch):
    for name in PUBLIC_ENV:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("DEVICEHUB_SMTP_HOST", "smtp.report.invalid")
    monkeypatch.setenv("DEVICEHUB_SMTP_USER", "report@azienda-esempio.test")
    monkeypatch.setenv("DEVICEHUB_ALERT_TO", "allarmi@azienda-esempio.test")
    cfg = PublicSiteConfig.from_env()
    assert cfg.platform_name == DEFAULT_PLATFORM_NAME == "BEEWING · GPS TRACKING"
    assert cfg.public_domain == DEFAULT_PUBLIC_DOMAIN == "beewing.it"
    assert cfg.demo_address == DEFAULT_DEMO_ADDRESS == "demo@beewing.it"
    assert cfg.support_address == DEFAULT_SUPPORT_ADDRESS == "assistenza@beewing.it"
    assert cfg.privacy_address == DEFAULT_PRIVACY_ADDRESS == "privacy@beewing.it"
    assert cfg.demo_enabled is False and cfg.demo_email_provider == ""
    assert cfg.support_hours == "" and cfg.support_response_time == ""
    assert cfg.privacy_controller == "" and cfg.privacy_last_updated == ""
    assert cfg.privacy_content_approved is False
    assert cfg.identity_ready is True
    assert cfg.support_ready is True
    assert cfg.privacy_ready is False  # manca approvazione legale
    assert cfg.demo_configured is False and cfg.demo_ready is False
    assert cfg.public_role_addresses() == ("assistenza@beewing.it",)
    assert Settings.from_env().public_site == cfg
    # La classe vuota resta disponibile per i test fail-closed.
    empty = PublicSiteConfig()
    assert empty.identity_ready is False
    assert empty.support_ready is False and empty.privacy_ready is False
    assert empty.demo_ready is False and empty.public_role_addresses() == ()


def test_explicit_empty_env_fails_closed(monkeypatch):
    for name in PUBLIC_ENV:
        monkeypatch.setenv(name, "")
    cfg = PublicSiteConfig.from_env()
    assert cfg.platform_name == "" and cfg.public_domain == ""
    assert cfg.support_address == "" and cfg.privacy_address == "" and cfg.demo_address == ""
    assert cfg.identity_ready is False
    assert cfg.support_ready is False and cfg.privacy_ready is False
    assert cfg.demo_ready is False and cfg.public_role_addresses() == ()


def test_public_env_loads_only_when_all_required_values_are_real(monkeypatch):
    for name in PUBLIC_ENV:
        monkeypatch.delenv(name, raising=False)
    # Il solo interruttore non basta: mancano nome, dominio, indirizzi, fornitore e privacy.
    monkeypatch.setenv(ENV_DEMO_FORM_ENABLED, "1")
    partial = PublicSiteConfig.from_env()
    assert partial.demo_enabled is True
    assert partial.demo_ready is False
    monkeypatch.setenv(ENV_PLATFORM_NAME, "Piattaforma Esempio")
    monkeypatch.setenv(ENV_PUBLIC_DOMAIN, DOMAIN)
    monkeypatch.setenv(ENV_DEMO_ADDRESS, f"demo@{DOMAIN}")
    monkeypatch.setenv(ENV_DEMO_EMAIL_PROVIDER, "fornitore-transazionale-test")
    no_privacy = PublicSiteConfig.from_env()
    assert no_privacy.demo_configured is True
    assert no_privacy.demo_ready is False  # privacy non pronta: fail closed
    monkeypatch.setenv(ENV_SUPPORT_ADDRESS, f"assistenza@{DOMAIN}")
    monkeypatch.setenv(ENV_PRIVACY_ADDRESS, f"privacy@{DOMAIN}")
    monkeypatch.setenv(ENV_PRIVACY_CONTROLLER, "Azienda Esempio S.r.l. (test)")
    monkeypatch.setenv(ENV_PRIVACY_LAST_UPDATED, "2026-12-29")
    monkeypatch.setenv(ENV_PRIVACY_CONTENT_APPROVED, "1")
    complete = PublicSiteConfig.from_env()
    assert complete.support_ready is True
    assert complete.privacy_ready is True
    assert complete.demo_ready is True
    assert complete.public_role_addresses() == (f"assistenza@{DOMAIN}", f"privacy@{DOMAIN}")


def test_empty_config_landing_and_login_have_no_links_no_network_and_no_demo(tmp_path, caplog):
    client, app = make_client(tmp_path)
    client.app.state.demo_sender = FakeSender()  # anche con sender, configurazione vuota: chiuso
    landing = client.get("/").text
    login = client.get("/login").text
    assert landing.count("Demo in preparazione") == 1
    assert "Richiedi una demo" not in landing
    assert "Richiedi la demo" not in landing
    assert "Vai alla demo" in landing
    assert "data-demo-state=\"disabled\"" in landing
    assert "Invio non ancora disponibile</button>" in landing
    assert "Questo modulo non invia ancora richieste." in landing
    assert "Nessun dato viene raccolto, inviato o salvato." in landing
    assert "fetch(" not in landing and "FormData" not in landing and "XMLHttpRequest" not in landing
    assert "/demo-richiesta" not in landing
    assert 'action="' not in landing and "mailto:" not in landing
    assert "/assistenza" not in landing and "/privacy" not in landing
    assert "Demo in preparazione" in login and "Richiedi una demo" not in login
    assert "/assistenza" not in login and "privacy" not in login.lower()
    assert "Verifica un report" in login and 'href="/verify"' in landing

    before = db_counts(str(tmp_path / "public.db"))
    response = client.post("/demo-richiesta", json=VALID_PAYLOAD)
    after = db_counts(str(tmp_path / "public.db"))
    assert response.status_code == 404
    assert app.state.demo_sender.calls == []
    assert before == after
    for value in ("Mario Prova", "Impresa Prova", "mario.prova@azienda-esempio.test", "+39 000 0000000"):
        assert value not in caplog.text


def test_draft_pages_are_visible_only_in_local_preview_and_not_published(tmp_path, caplog):
    prod, _ = make_client(tmp_path, name="prod")
    local, _ = make_client(tmp_path, environment="demo", name="local")
    assert prod.get("/assistenza").status_code == 404
    assert prod.get("/privacy").status_code == 404

    support = local.get("/assistenza")
    privacy = local.get("/privacy")
    assert support.status_code == 200 and privacy.status_code == 200
    assert support.headers.get("x-robots-tag") == "noindex, nofollow"
    assert privacy.headers.get("x-robots-tag") == "noindex, nofollow"
    assert 'name="robots" content="noindex, nofollow"' in support.text
    assert 'name="robots" content="noindex, nofollow"' in privacy.text
    assert "Bozza — non pubblicabile" in support.text
    assert "Bozza — non pubblicabile" in privacy.text
    for sentence in SUPPORT_BASE_TEXT:
        assert sentence in support.text
    for forbidden in ("24/7", "sempre presidiata", "numero telefonico", "orari di assistenza", "tempi di risposta"):
        if forbidden == "numero telefonico":
            assert "Nessun recapito, numero telefonico" in support.text
        else:
            assert forbidden.lower() not in support.text.lower()
    assert EMAIL_RE.findall(support.text) == []
    assert EMAIL_RE.findall(privacy.text) == []
    assert "Da configurare" in privacy.text and "Da definire" in privacy.text
    # Header mobile compatto: icona, nome breve e link su una riga senza a capo.
    for page in (support.text, privacy.text):
        assert '<span class="pub-brand-full">' in page
        assert '<span class="pub-brand-short">' in page
        assert '<span aria-hidden="true">← </span>Pagina iniziale' in page
        assert ".pub-header-inner { min-height:52px; flex-wrap:nowrap;" in page
        assert ".pub-brand-full { display:none; }" in page
        assert ".pub-brand-short { display:inline; }" in page

    # Le bozze non sono collegate da landing e login.
    landing = prod.get("/").text
    login = prod.get("/login").text
    assert "/assistenza" not in landing + login
    assert "/privacy" not in landing + login
    assert "privacy" not in login.lower()
    caplog.clear()
    assert "Mario Prova" not in caplog.text


def test_privacy_draft_has_all_required_sections_without_fake_legal_content(tmp_path):
    local, _ = make_client(tmp_path, environment="demo")
    html = local.get("/privacy").text

    for heading in (
        "Titolare del trattamento",
        "Finalità e basi giuridiche",
        "Categorie di dati trattati",
        "Tempi di conservazione",
        "Fornitori e responsabili del trattamento",
        "Diritti dell'interessato",
        "Cookie e strumenti di analisi",
        "Titolare e responsabile nella piattaforma",
        "Data di ultimo aggiornamento",
    ):
        assert heading in html
    for category in (
        "Contatti", "Dati aziendali", "Posizioni GPS", "Dati veicolo",
        "dati conducente", "Log applicativi", "audit", "report firmati",
    ):
        assert category.lower() in html.lower()
    for supplier in ("Hosting", "Posta transazionale", "mappe", "SMS", "antispam", "Turnstile"):
        assert supplier.lower() in html.lower()
    assert "titolare autonomo" in html and "responsabile" in html
    assert "cookie di profilazione" in html
    assert "Sito pubblico" in html and "Modulo demo" in html and "Piattaforma" in html
    # Nessun titolare, indirizzo o data inventati.
    assert "Azienda Esempio" not in html
    assert "ultimo aggiornamento</h2>\n<p>Da definire</p>" in html
    assert "Contenuto provvisorio" in html


def test_complete_simulated_config_links_pages_and_keeps_demo_closed_without_sender(tmp_path):
    cfg = full_config()
    client, app = make_client(tmp_path, public=cfg)
    landing = client.get("/").text
    login = client.get("/login").text
    # Config completa ma nessun fornitore collegato: il modulo resta spento.
    assert 'data-demo-state="disabled"' in landing
    assert "Richiedi una demo" not in landing
    assert "fetch(" not in landing
    assert "Invio non ancora disponibile</button>" in landing
    # Assistenza e Privacy sono pubblicabili e collegate; il modulo demo no.
    assert 'href="/assistenza"' in landing and 'href="/privacy"' in landing
    assert 'href="/assistenza"' in login and 'href="/privacy"' in login
    assert "Demo in preparazione" in login and "Richiedi una demo" not in login

    support = client.get("/assistenza")
    privacy = client.get("/privacy")
    assert support.status_code == 200 and "Bozza" not in support.text
    assert privacy.status_code == 200 and "Bozza" not in privacy.text
    assert f"mailto:assistenza@{DOMAIN}" in support.text
    assert f"assistenza@{DOMAIN}" in support.text
    for sentence in SUPPORT_BASE_TEXT:
        assert sentence in support.text
    assert "Orari di assistenza" not in support.text
    assert "Tempi di risposta" not in support.text
    assert f"mailto:privacy@{DOMAIN}" in privacy.text
    assert "Azienda Esempio S.r.l. (test)" in privacy.text
    assert "<p>2026-12-29</p>" in privacy.text
    assert "Piattaforma Esempio" in support.text and "Piattaforma Esempio" in privacy.text
    assert "noindex" not in support.text and "noindex" not in privacy.text

    # Orari e tempi compaiono solo se configurati.
    with_hours, _ = make_client(
        tmp_path, public=full_config(
            support_hours="Lun–Ven 9:00–18:00 (test)",
            support_response_time="Un giorno lavorativo (test)",
        ), name="hours",
    )
    page = with_hours.get("/assistenza").text
    assert "Lun–Ven 9:00–18:00 (test)" in page
    assert "Un giorno lavorativo (test)" in page

    # Con il fornitore simulato il modulo si attiva e mostra la CTA di richiesta.
    sender = FakeSender()
    app.state.demo_sender = sender
    active = client.get("/").text
    assert 'data-demo-state="active"' in active
    assert 'data-demo-address="demo@azienda-esempio.test"' in active
    assert "Richiedi la demo di cinque minuti" in active and "Richiedi una demo" in active
    assert 'id="demo-name" name="nome" type="text" autocomplete="name" placeholder="Nome e cognome" required>' in active
    assert '<button class="l-btn l-btn-primary" type="submit">Invia richiesta demo</button>' in active
    assert 'href="/privacy"' in active
    assert "fetch('/demo-richiesta'" in active
    assert "Richiesta inviata: conferma ricevuta dopo la consegna" in active
    assert "Invio non riuscito. Scrivici direttamente a " in active
    assert "Richiedi una demo" in client.get("/login").text


def test_real_beewing_default_support_privacy_draft_and_branding(tmp_path, monkeypatch):
    for name in PUBLIC_ENV:
        monkeypatch.delenv(name, raising=False)
    cfg = PublicSiteConfig.from_env()
    client, app = make_client(tmp_path, public=cfg, name="beewing-prod")
    local, _ = make_client(tmp_path, environment="demo", public=cfg, name="beewing-local")

    landing = client.get("/").text
    assert "BEEWING · GPS TRACKING" in landing
    assert "DeviceHub" not in landing
    assert '<link rel="canonical" href="https://beewing.it/">' in landing
    assert '<meta property="og:url" content="https://beewing.it/">' in landing
    assert '<meta property="og:site_name" content="BEEWING · GPS TRACKING">' in landing
    assert '<meta property="og:title" content="BEEWING · GPS TRACKING · Centrale operativa' in landing
    assert '<meta property="og:image" content="https://beewing.it/brand/beewing-logo-hero.png">' in landing
    assert '<meta property="og:image:width" content="2048">' in landing
    assert '<meta property="og:image:height" content="1152">' in landing
    assert '<meta property="og:image:alt" content="BEEWING · GPS TRACKING">' in landing
    assert 'src="/brand/beewing-logo-hero.png"' in landing
    assert 'src="/brand/beewing-logo-piatto-scuro.png"' in landing
    assert "Segnaposto" not in landing
    assert 'id="demo-form" novalidate data-demo-state="disabled"' in landing
    assert "Demo in preparazione" in landing
    assert "Invio non ancora disponibile" in landing
    assert "fetch(" not in landing and "/demo-richiesta" not in landing
    assert 'href="/assistenza"' in landing
    assert 'href="/privacy"' not in landing
    assert 'href="mailto:' not in landing
    for icon_link in (
        '<link rel="icon" href="/favicon.ico" sizes="any">',
        '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">',
        '<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
    ):
        assert icon_link in landing

    login = client.get("/login").text
    assert "BEEWING · GPS TRACKING" in login
    assert "DeviceHub" not in login
    assert 'href="/assistenza"' in login
    assert 'href="/privacy"' not in login
    assert "privacy" not in login.lower()

    support = client.get("/assistenza")
    assert support.status_code == 200
    assert "Bozza" not in support.text and "noindex" not in support.text
    for icon_link in (
        '<link rel="icon" href="/favicon.ico" sizes="any">',
        '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">',
        '<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
    ):
        assert icon_link in support.text
    assert '/brand/beewing-app-icon-192.png' in support.text
    assert 'href="mailto:assistenza@beewing.it"' in support.text
    assert "assistenza@beewing.it" in support.text
    assert "BEEWING · GPS TRACKING" in support.text
    for forbidden in ("24/7", "sempre presidiata", "telefono:", "tel:"):
        assert forbidden.lower() not in support.text.lower()
    assert "Orari di assistenza" not in support.text
    assert "Tempi di risposta" not in support.text
    assert "Cosa indicare nella richiesta" in support.text
    assert "Allarmi e sicurezza" in support.text

    # Privacy: mai pubblica in produzione, bozza locale con indirizzo reale ma
    # senza titolare, data o testo approvato inventati.
    assert client.get("/privacy").status_code == 404
    assert local.get("/privacy").status_code == 200
    privacy = local.get("/privacy").text
    assert "Bozza — non pubblicabile" in privacy
    assert "noindex, nofollow" in privacy
    assert 'href="mailto:privacy@beewing.it"' in privacy
    assert "privacy@beewing.it" in privacy
    assert "Da configurare" in privacy and "Da definire" in privacy
    assert "Contenuto provvisorio" in privacy
    assert "Azienda Esempio" not in privacy

    # Il modulo demo resta chiuso anche con indirizzi reali e sender fittizio:
    # manca il fornitore transazionale e la privacy non e' approvata.
    app.state.demo_sender = FakeSender()
    before = db_counts(str(tmp_path / "beewing-prod.db"))
    response = client.post("/demo-richiesta", json=VALID_PAYLOAD)
    assert response.status_code == 404
    assert app.state.demo_sender.calls == []
    assert db_counts(str(tmp_path / "beewing-prod.db")) == before

    # Icone e marchi approvati: file binari reali del pacchetto, non SVG
    # segnaposto; i nomi fuori elenco restano 404.
    assets = (
        ("/favicon.ico", "image/x-icon"),
        ("/favicon-16.png", "image/png"),
        ("/favicon-32.png", "image/png"),
        ("/apple-touch-icon.png", "image/png"),
        ("/brand/beewing-logo-hero.png", "image/png"),
        ("/brand/beewing-logo-piatto-scuro.png", "image/png"),
        ("/brand/beewing-app-icon-192.png", "image/png"),
        ("/brand/beewing-app-icon-512.png", "image/png"),
        ("/brand/beewing-app-icon-1024.png", "image/png"),
    )
    for path, media_type in assets:
        icon = client.get(path)
        assert icon.status_code == 200, path
        assert icon.headers["content-type"].startswith(media_type), path
        assert len(icon.content) > 100, path
        assert b"<svg" not in icon.content, path
        assert "Segnaposto" not in icon.text
        assert "public" in icon.headers.get("cache-control", "")
    assert client.get("/app-icon.svg").status_code == 404
    assert client.get("/brand/api.py").status_code == 404

    # Verifica report, controllo e dashboard usano il nuovo marchio pubblico;
    # il nome azienda/tenant esplicito resta invariato.
    verify = client.get("/verify").text
    assert "BEEWING · GPS TRACKING" in verify and "DeviceHub" not in verify
    assert "export di snapshot valido della piattaforma" in verify
    control = client.get("/controllo").text
    assert "BEEWING · GPS TRACKING" in control and "DeviceHub" not in control
    dashboard = local.get("/").text
    assert 'class="brand-product">BEEWING · GPS TRACKING' in dashboard
    assert '<div class="sub">BEEWING · GPS TRACKING</div>' in dashboard
    assert "- BEEWING · GPS TRACKING</title>" in dashboard
    assert "const PLATFORM_BRAND = &quot;BEEWING" not in dashboard  # JS usa json.dumps
    assert 'const PLATFORM_BRAND = "BEEWING · GPS TRACKING";' in dashboard
    assert 'src="/brand/beewing-app-icon-192.png"' in dashboard
    assert "Segnaposto logo BEEWING" not in dashboard
    assert "Segnaposto tecnico" not in dashboard
    assert "BEEWING · GPS TRACKING" in dashboard
    assert "X-DeviceHub" not in dashboard


def test_demo_service_validation_honeypot_delivery_and_rate_limit(caplog):
    cfg = full_config()
    sender = FakeSender()
    limiter = DemoRateLimiter(max_requests=2, window_seconds=3600)
    first = submit_demo_request(cfg, VALID_PAYLOAD, "client-a", sender, limiter, now=1000)
    assert first.full_name == "Mario Prova" and first.privacy_acknowledged is True
    submit_demo_request(cfg, VALID_PAYLOAD, "client-a", sender, limiter, now=1001)
    assert len(sender.calls) == 2
    assert all(recipient == f"demo@{DOMAIN}" for _, recipient in sender.calls)
    with pytest.raises(DemoRateLimitError):
        submit_demo_request(cfg, VALID_PAYLOAD, "client-a", sender, limiter, now=1002)
    assert len(sender.calls) == 2

    # Honeypot: nessun invio.
    honey = dict(VALID_PAYLOAD, website="http://spam.invalid")
    with pytest.raises(DemoHoneypotError):
        submit_demo_request(cfg, honey, "client-b", sender, limiter, now=1003)
    assert len(sender.calls) == 2

    invalid_cases = [
        {"nome": ""}, {"azienda": ""}, {"email": "non-valida"}, {"email": "x@y"},
        {"telefono": "abc"}, {"mezzi": "999"}, {"privacy": False},
        {"messaggio": "x" * 2001}, {"nome": 123}, None,
    ]
    for change in invalid_cases:
        payload = dict(VALID_PAYLOAD)
        if isinstance(change, dict):
            payload.update(change)
        else:
            payload = change
        with pytest.raises((DemoValidationError, DemoHoneypotError)):
            parse_demo_request(payload)
    with pytest.raises(DemoValidationError):
        submit_demo_request(cfg, {"nome": "", "azienda": "", "email": "", "mezzi": "", "privacy": False},
                            "client-c", sender, DemoRateLimiter(), now=1004)
    assert len(sender.calls) == 2

    # Configurazione incompleta: fail closed anche con sender presente.
    for broken in (
        full_config(demo_enabled=False),
        full_config(demo_email_provider=""),
        full_config(public_domain=""),
        full_config(demo_address="persona@gmail.com"),
        full_config(privacy_content_approved=False),
        full_config(privacy_controller=""),
    ):
        with pytest.raises(DemoUnavailableError):
            submit_demo_request(broken, VALID_PAYLOAD, "client-d", sender, DemoRateLimiter(), now=1005)
    with pytest.raises(DemoUnavailableError):
        submit_demo_request(cfg, VALID_PAYLOAD, "client-e", None, DemoRateLimiter(), now=1006)
    assert len(sender.calls) == 2
    for value in ("Mario Prova", "Impresa Prova", "mario.prova@azienda-esempio.test", "+39 000 0000000"):
        assert value not in caplog.text


def test_demo_delivery_error_and_api_never_confirm_false_success(tmp_path, caplog):
    cfg = full_config()
    with pytest.raises(DemoDeliveryError):
        submit_demo_request(cfg, VALID_PAYLOAD, "client-x", FakeSender(fail=True), DemoRateLimiter())

    client, app = make_client(tmp_path, public=cfg)
    client.app.state.demo_sender = FakeSender(fail=True)
    before = db_counts(str(tmp_path / "public.db"))
    failed = client.post("/demo-richiesta", json=VALID_PAYLOAD)
    assert failed.status_code == 502
    assert failed.json() == {"detail": "invio non riuscito"}
    assert "ok" not in failed.text
    assert db_counts(str(tmp_path / "public.db")) == before
    for value in ("Mario Prova", "Impresa Prova", "mario.prova@azienda-esempio.test", "+39 000 0000000"):
        assert value not in caplog.text

    sender = FakeSender()
    client.app.state.demo_sender = sender
    ok = client.post("/demo-richiesta", json=VALID_PAYLOAD)
    assert ok.status_code == 200 and ok.json() == {"status": "ok"}
    assert len(sender.calls) == 1
    assert sender.calls[0][1] == f"demo@{DOMAIN}"
    assert db_counts(str(tmp_path / "public.db")) == before
    for value in ("Mario Prova", "Impresa Prova", "mario.prova@azienda-esempio.test", "+39 000 0000000"):
        assert value not in caplog.text

    # Limite di frequenza anche a livello endpoint.
    client.app.state.demo_rate_limiter = DemoRateLimiter(max_requests=1, window_seconds=3600)
    assert client.post("/demo-richiesta", json=VALID_PAYLOAD).status_code == 200
    assert client.post("/demo-richiesta", json=VALID_PAYLOAD).status_code == 429
    assert len(sender.calls) == 2

    # Honeypot e validazione via API: nessun invio.
    client.app.state.demo_rate_limiter = DemoRateLimiter(max_requests=5, window_seconds=3600)
    assert client.post("/demo-richiesta", json=dict(VALID_PAYLOAD, website="bot")).status_code == 400
    assert client.post("/demo-richiesta", json=dict(VALID_PAYLOAD, email="x")).status_code == 400
    assert len(sender.calls) == 2


def test_demo_api_fails_closed_without_sender_or_config(tmp_path):
    complete_no_sender, _ = make_client(tmp_path, public=full_config(), name="nosender")
    assert complete_no_sender.post("/demo-richiesta", json=VALID_PAYLOAD).status_code == 503
    empty_with_sender, app = make_client(tmp_path, name="empty")
    app.state.demo_sender = FakeSender()
    assert empty_with_sender.post("/demo-richiesta", json=VALID_PAYLOAD).status_code == 404
    assert app.state.demo_sender.calls == []
