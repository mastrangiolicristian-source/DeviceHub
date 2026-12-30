"""Configurazione pubblica unica per demo, assistenza e privacy.

I dati reali approvati (nome, dominio, indirizzi di ruolo) sono i default del
progetto. Le variabili d'ambiente dedicate possono sovrascriverli; un valore
esplicito vuoto resta vuoto e fa fallire in modo chiuso le proprieta' che lo
richiedono. Demo, privacy e contenuti legali restano spenti finche' non sono
completamente configurati e approvati. Non esistono indirizzi personali di
fallback ne' riuso dell'SMTP di report e allarmi. Questo modulo contiene solo
configurazione pubblica: nessun segreto o chiave di fornitore va salvato qui.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass

DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$"
)
EMAIL_RE = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
)

# Dati pubblici reali approvati per questo giro. Non sono segreti.
DEFAULT_PLATFORM_NAME = "BEEWING · GPS TRACKING"
DEFAULT_PUBLIC_DOMAIN = "beewing.it"
DEFAULT_DEMO_ADDRESS = "demo@beewing.it"
DEFAULT_SUPPORT_ADDRESS = "assistenza@beewing.it"
DEFAULT_PRIVACY_ADDRESS = "privacy@beewing.it"
DEFAULT_PRIVACY_CONTROLLER = ""
DEFAULT_PRIVACY_LAST_UPDATED = ""

# Nomi delle variabili dedicate alla configurazione pubblica. I segreti di
# un eventuale fornitore transazionale restano fuori da questo modulo.
ENV_PLATFORM_NAME = "DEVICEHUB_PUBLIC_PLATFORM_NAME"
ENV_PUBLIC_DOMAIN = "DEVICEHUB_PUBLIC_DOMAIN"
ENV_DEMO_ADDRESS = "DEVICEHUB_DEMO_ADDRESS"
ENV_SUPPORT_ADDRESS = "DEVICEHUB_SUPPORT_ADDRESS"
ENV_PRIVACY_ADDRESS = "DEVICEHUB_PRIVACY_ADDRESS"
ENV_DEMO_FORM_ENABLED = "DEVICEHUB_DEMO_FORM_ENABLED"
ENV_DEMO_EMAIL_PROVIDER = "DEVICEHUB_DEMO_EMAIL_PROVIDER"
ENV_SUPPORT_HOURS = "DEVICEHUB_SUPPORT_HOURS"
ENV_SUPPORT_RESPONSE_TIME = "DEVICEHUB_SUPPORT_RESPONSE_TIME"
ENV_PRIVACY_CONTROLLER = "DEVICEHUB_PRIVACY_CONTROLLER"
ENV_PRIVACY_LAST_UPDATED = "DEVICEHUB_PRIVACY_LAST_UPDATED"
ENV_PRIVACY_CONTENT_APPROVED = "DEVICEHUB_PRIVACY_CONTENT_APPROVED"

# Segnaposto tecnico per favicon/app icon: l'asset master piatto BEEWING non
# e' ancora nel repository. Non e' il logo e non va usato come tale in
# pubblicazione; sostituire l'asset quando sara' fornito.
PLACEHOLDER_ICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" '
    'role="img" aria-label="Segnaposto tecnico icona BEEWING">'
    '<title>Segnaposto tecnico icona: asset BEEWING non disponibile</title>'
    '<rect x="4" y="4" width="56" height="56" rx="12" fill="#E2E8F0" '
    'stroke="#64748B" stroke-width="2" stroke-dasharray="5 4"/>'
    '<rect x="19" y="21" width="26" height="22" rx="3" fill="none" '
    'stroke="#64748B" stroke-width="2"/>'
    '<circle cx="27" cy="28" r="2.5" fill="#64748B"/>'
    '<path d="M21 39l7-7 5 5 4-3 6 5" fill="none" stroke="#64748B" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    "</svg>"
)


def _clean(value: str | None) -> str:
    return (value or "").strip()


def _env_or_default(name: str, default: str) -> str:
    """Usa il default reale solo se la variabile non e' impostata.

    Una variabile impostata a stringa vuota resta vuota: serve per spegnere
    esplicitamente un canale e verificare il comportamento fail-closed.
    """
    raw = os.getenv(name)
    if raw is None:
        return default
    return _clean(raw)


def _bool_env(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def valid_domain(value: str) -> bool:
    return bool(value and DOMAIN_RE.fullmatch(value.strip().lower()))


def valid_email(value: str) -> bool:
    return bool(value and len(value) <= 254 and EMAIL_RE.fullmatch(value.strip()))


def role_address(role: str, domain: str) -> str:
    """Indirizzo di ruolo atteso, per esempio demo@dominio reale."""
    if not valid_domain(domain):
        return ""
    return f"{role}@{domain.strip().lower()}"


def brand_name(config: "PublicSiteConfig") -> str:
    """Nome pubblico da mostrare, senza ricadere sul vecchio nome provvisorio."""
    return _clean(config.platform_name) or DEFAULT_PLATFORM_NAME


@dataclass(frozen=True)
class PublicSiteConfig:
    """Valori pubblici, tutti vuoti/spenti salvo configurazione esplicita."""

    platform_name: str = ""
    public_domain: str = ""
    demo_address: str = ""
    support_address: str = ""
    privacy_address: str = ""
    demo_enabled: bool = False
    demo_email_provider: str = ""
    support_hours: str = ""
    support_response_time: str = ""
    privacy_controller: str = ""
    privacy_last_updated: str = ""
    privacy_content_approved: bool = False

    @classmethod
    def from_env(cls) -> "PublicSiteConfig":
        return cls(
            platform_name=_env_or_default(ENV_PLATFORM_NAME, DEFAULT_PLATFORM_NAME),
            public_domain=_env_or_default(
                ENV_PUBLIC_DOMAIN, DEFAULT_PUBLIC_DOMAIN
            ).lower(),
            demo_address=_env_or_default(
                ENV_DEMO_ADDRESS, DEFAULT_DEMO_ADDRESS
            ).lower(),
            support_address=_env_or_default(
                ENV_SUPPORT_ADDRESS, DEFAULT_SUPPORT_ADDRESS
            ).lower(),
            privacy_address=_env_or_default(
                ENV_PRIVACY_ADDRESS, DEFAULT_PRIVACY_ADDRESS
            ).lower(),
            demo_enabled=_bool_env(ENV_DEMO_FORM_ENABLED, False),
            demo_email_provider=_clean(os.getenv(ENV_DEMO_EMAIL_PROVIDER)),
            support_hours=_clean(os.getenv(ENV_SUPPORT_HOURS)),
            support_response_time=_clean(os.getenv(ENV_SUPPORT_RESPONSE_TIME)),
            privacy_controller=_clean(
                os.getenv(ENV_PRIVACY_CONTROLLER, DEFAULT_PRIVACY_CONTROLLER)
            ),
            privacy_last_updated=_clean(
                os.getenv(ENV_PRIVACY_LAST_UPDATED, DEFAULT_PRIVACY_LAST_UPDATED)
            ),
            privacy_content_approved=_bool_env(
                ENV_PRIVACY_CONTENT_APPROVED, False
            ),
        )

    @property
    def identity_ready(self) -> bool:
        return bool(self.platform_name and valid_domain(self.public_domain))

    @property
    def support_configured(self) -> bool:
        """Assistenza pronta solo con nome, dominio e indirizzo di ruolo reali."""
        expected = role_address("assistenza", self.public_domain)
        return bool(
            self.identity_ready
            and expected
            and self.support_address == expected
            and valid_email(self.support_address)
        )

    @property
    def support_ready(self) -> bool:
        return self.support_configured

    @property
    def privacy_ready(self) -> bool:
        expected = role_address("privacy", self.public_domain)
        return bool(
            self.identity_ready
            and expected
            and self.privacy_address == expected
            and valid_email(self.privacy_address)
            and self.privacy_controller
            and self.privacy_last_updated
            and self.privacy_content_approved
        )

    @property
    def demo_configured(self) -> bool:
        expected = role_address("demo", self.public_domain)
        return bool(
            self.identity_ready
            and expected
            and self.demo_address == expected
            and valid_email(self.demo_address)
            and self.demo_email_provider
        )

    @property
    def demo_ready(self) -> bool:
        """Modulo demo attivo solo con tutti i valori reali e privacy pronta."""
        return bool(self.demo_enabled and self.demo_configured and self.privacy_ready)

    def public_role_addresses(self) -> tuple[str, ...]:
        """Indirizzi pubblicabili: solo quelli di pagine pronte e reali."""
        values: list[str] = []
        if self.support_ready:
            values.append(self.support_address)
        if self.privacy_ready:
            values.append(self.privacy_address)
        return tuple(values)
