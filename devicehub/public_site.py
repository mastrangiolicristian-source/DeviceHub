"""Configurazione pubblica unica per demo, assistenza e privacy.

Tutti i valori sono vuoti o spenti di default: finche' nome, dominio,
indirizzi e contenuti legali non sono reali il sistema fallisce in modo
chiuso. Non esistono indirizzi personali di fallback ne' riuso dell'SMTP
di report e allarmi. Questo modulo contiene solo configurazione pubblica:
nessun segreto o chiave di fornitore va salvato qui.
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


def _clean(value: str | None) -> str:
    return (value or "").strip()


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
            platform_name=_clean(os.getenv(ENV_PLATFORM_NAME)),
            public_domain=_clean(os.getenv(ENV_PUBLIC_DOMAIN)).lower(),
            demo_address=_clean(os.getenv(ENV_DEMO_ADDRESS)).lower(),
            support_address=_clean(os.getenv(ENV_SUPPORT_ADDRESS)).lower(),
            privacy_address=_clean(os.getenv(ENV_PRIVACY_ADDRESS)).lower(),
            demo_enabled=_bool_env(ENV_DEMO_FORM_ENABLED, False),
            demo_email_provider=_clean(os.getenv(ENV_DEMO_EMAIL_PROVIDER)),
            support_hours=_clean(os.getenv(ENV_SUPPORT_HOURS)),
            support_response_time=_clean(os.getenv(ENV_SUPPORT_RESPONSE_TIME)),
            privacy_controller=_clean(os.getenv(ENV_PRIVACY_CONTROLLER)),
            privacy_last_updated=_clean(os.getenv(ENV_PRIVACY_LAST_UPDATED)),
            privacy_content_approved=_bool_env(ENV_PRIVACY_CONTENT_APPROVED, False),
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
