"""Richieste demo dormienti: validazione, honeypot, limite e consegna.

Il modulo non usa il database operativo e non riusa l'SMTP di report e
allarmi. La consegna e' un callable iniettato: nei test e' simulata, in
produzione resta assente finche' non viene scelto un fornitore transazionale
separato. Nessun dato personale viene scritto nei log.
"""

from __future__ import annotations

import hashlib
import logging
import re
import time
from dataclasses import dataclass
from typing import Callable

from .public_site import PublicSiteConfig, valid_email

log = logging.getLogger("devicehub.demo")

FLEET_SIZES = ("1-5", "6-20", "21-50", "oltre-50")
PHONE_RE = re.compile(r"^[0-9+()./\-\s]{5,40}$")
DEFAULT_RATE_LIMIT = 5
DEFAULT_RATE_WINDOW_SECONDS = 3600


class DemoRequestError(Exception):
    """Errore generico della richiesta demo, senza dati personali."""


class DemoUnavailableError(DemoRequestError):
    """Configurazione incompleta, modulo spento o consegna non disponibile."""


class DemoValidationError(DemoRequestError):
    """Campi non validi o presa visione privacy mancante."""


class DemoHoneypotError(DemoRequestError):
    """Il campo trappola e' stato compilato."""


class DemoRateLimitError(DemoRequestError):
    """Troppe richieste dallo stesso client nella finestra."""


class DemoDeliveryError(DemoRequestError):
    """Il fornitore non ha consegnato il messaggio."""


@dataclass(frozen=True)
class DemoRequest:
    full_name: str
    company: str
    email: str
    phone: str
    fleet_size: str
    message: str
    privacy_acknowledged: bool


DeliverFn = Callable[[DemoRequest, str], None]


class DemoRateLimiter:
    """Limite in memoria per chiave hash: non conserva l'indirizzo IP."""

    def __init__(
        self,
        max_requests: int = DEFAULT_RATE_LIMIT,
        window_seconds: int = DEFAULT_RATE_WINDOW_SECONDS,
    ) -> None:
        self.max_requests = max(1, int(max_requests))
        self.window_seconds = max(1, int(window_seconds))
        self._hits: dict[str, list[float]] = {}

    @staticmethod
    def _key(client_key: str) -> str:
        return hashlib.sha256(("devicehub-demo:" + (client_key or "unknown")).encode()).hexdigest()

    def allow(self, client_key: str, now: float | None = None) -> bool:
        stamp = time.monotonic() if now is None else float(now)
        key = self._key(client_key)
        recent = [item for item in self._hits.get(key, []) if stamp - item < self.window_seconds]
        if len(recent) >= self.max_requests:
            self._hits[key] = recent
            return False
        recent.append(stamp)
        self._hits[key] = recent
        return True


def _text(payload: dict, field: str, max_length: int) -> str:
    value = payload.get(field, "")
    if value is None:
        return ""
    if not isinstance(value, str):
        raise DemoValidationError("formato non valido")
    value = value.strip()
    if len(value) > max_length:
        raise DemoValidationError("testo troppo lungo")
    return value


def parse_demo_request(payload: object) -> DemoRequest:
    """Valida il payload; non registra ne' restituisce dati sensibili."""
    if not isinstance(payload, dict):
        raise DemoValidationError("richiesta non valida")
    # Honeypot: un campo nascosto compilato indica un bot. Nessun invio.
    if str(payload.get("website") or "").strip():
        raise DemoHoneypotError("richiesta non valida")
    full_name = _text(payload, "nome", 120)
    company = _text(payload, "azienda", 160)
    email = _text(payload, "email", 254).lower()
    phone = _text(payload, "telefono", 40)
    fleet_size = _text(payload, "mezzi", 20)
    message = _text(payload, "messaggio", 2000)
    privacy_raw = payload.get("privacy")
    privacy_acknowledged = privacy_raw is True or str(privacy_raw).strip().lower() in (
        "1", "true", "on", "yes",
    )
    if len(full_name) < 2:
        raise DemoValidationError("nome e cognome obbligatori")
    if len(company) < 2:
        raise DemoValidationError("azienda obbligatoria")
    if not valid_email(email):
        raise DemoValidationError("e-mail di lavoro non valida")
    if phone and not PHONE_RE.fullmatch(phone):
        raise DemoValidationError("telefono non valido")
    if fleet_size not in FLEET_SIZES:
        raise DemoValidationError("numero indicativo di mezzi non valido")
    if not privacy_acknowledged:
        raise DemoValidationError("presa visione privacy obbligatoria")
    return DemoRequest(
        full_name=full_name,
        company=company,
        email=email,
        phone=phone,
        fleet_size=fleet_size,
        message=message,
        privacy_acknowledged=True,
    )


def submit_demo_request(
    config: PublicSiteConfig,
    payload: object,
    client_key: str,
    deliver: DeliverFn | None,
    limiter: DemoRateLimiter | None = None,
    now: float | None = None,
) -> DemoRequest:
    """Valida e consegna una richiesta demo; conferma solo dopo consegna.

    Se configurazione o consegna non sono complete il sistema fallisce in
    modo chiuso: nessuna chiamata al fornitore e nessun salvataggio.
    """
    if not config.demo_ready or deliver is None or not callable(deliver):
        raise DemoUnavailableError("modulo demo non attivo")
    active_limiter = limiter or DemoRateLimiter()
    if not active_limiter.allow(client_key, now):
        raise DemoRateLimitError("troppe richieste")
    request = parse_demo_request(payload)
    try:
        deliver(request, config.demo_address)
    except DemoDeliveryError:
        raise
    except Exception as exc:  # il dettaglio del fornitore non finisce nei log
        raise DemoDeliveryError("invio non riuscito") from exc
    log.info("richiesta demo consegnata")
    return request
