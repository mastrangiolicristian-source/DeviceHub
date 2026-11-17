"""Configurazione da variabili d'ambiente, con default sicuri per lo sviluppo."""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from .auth import random_secret


def _bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


@dataclass(frozen=True)
class Settings:
    db_path: str
    tcp_host: str
    tcp_port: int
    api_host: str
    api_port: int
    api_token: str
    allow_unknown_devices: bool
    reject_unknown_devices: bool
    log_io: bool
    profile_path: str | None
    idle_timeout: float
    public_host: str
    public_port: int
    apn: str
    codec: int
    douts: int
    company: str
    admin_password: str = ""
    admin_tenant: str = "Default"
    session_secret: str = field(default_factory=random_secret)
    session_ttl_hours: int = 12
    max_login_attempts: int = 5
    lock_minutes: int = 15
    co2_kg_per_liter: float = 2.65
    fuel_l_per_100km: float = 8.0
    signing_key_path: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_starttls: bool = True
    report_from: str = ""
    report_recipients: str = ""
    public_base_url: str = ""
    monthly_auto: bool = False
    monthly_hour: int = 3
    monthly_email: bool = True
    link_hours: int = 72
    link_max_uses: int = 25
    link_attempt_limit: int = 10
    link_block_minutes: int = 15
    alert_emails: str = ""
    fuel_price_eur: float = 1.75
    idle_l_per_hour: float = 2.0
    fuel_theft_liters: float = 15.0
    unplug_enabled: bool = True
    unplug_min_voltage: float = 8.0
    unplug_drop_voltage: float = 3.0
    sos_io_id: int = 251
    sms_url: str = ""
    sms_token: str = ""
    sms_to: str = ""
    sms_from: str = ""
    sms_retries: int = 2
    sms_receipt_token: str = ""
    alert_cooldown_minutes: int = 10
    webhook_url: str = ""
    webhook_secret: str = ""
    webhook_retries: int = 2
    webhook_max_attempts: int = 20
    webhook_max_pending: int = 1000
    driver_io_id: int = 0
    harsh_accel_kmh_s: float = 8.0
    harsh_brake_kmh_s: float = 10.0

    @classmethod
    def from_env(cls) -> "Settings":
        api_token = os.getenv("DEVICEHUB_API_TOKEN", "")
        codec = int(os.getenv("DEVICEHUB_CODEC", "142"), 0)
        # Un solo interruttore: rifiutare gli IMEI non abilitati implica non
        # accettare quelli sconosciuti, senza dipendere da una seconda variabile.
        reject_unknown = _bool("DEVICEHUB_REJECT_UNKNOWN", False)
        allow_unknown = not reject_unknown
        # Senza token l'API resta in ascolto solo su loopback.
        api_host = os.getenv("DEVICEHUB_API_HOST", "127.0.0.1" if not api_token else "0.0.0.0")
        public_host = os.getenv("DEVICEHUB_PUBLIC_HOST", "127.0.0.1")
        return cls(
            db_path=os.getenv("DEVICEHUB_DB", "devicehub.db"),
            tcp_host=os.getenv("DEVICEHUB_TCP_HOST", "0.0.0.0"),
            tcp_port=int(os.getenv("DEVICEHUB_TCP_PORT", "5027")),
            api_host=api_host,
            api_port=int(os.getenv("DEVICEHUB_API_PORT", "8010")),
            api_token=api_token,
            allow_unknown_devices=allow_unknown,
            reject_unknown_devices=reject_unknown,
            log_io=_bool("DEVICEHUB_LOG_IO", False),
            profile_path=os.getenv("DEVICEHUB_PROFILE") or None,
            idle_timeout=float(os.getenv("DEVICEHUB_IDLE_TIMEOUT", "120")),
            public_host=public_host,
            public_port=int(os.getenv("DEVICEHUB_PUBLIC_PORT", "5027")),
            apn=os.getenv("DEVICEHUB_APN", ""),
            codec=codec,
            # FMC150 QKIB0: 3 uscite (2 relè + sirena). QJIB0: 2.
            douts=int(os.getenv("DEVICEHUB_DOUTS", "3")),
            company=os.getenv("DEVICEHUB_COMPANY", "CM FleetHUD VisionOS"),
            # Solo per il primo avvio: crea l'amministratore. Mai in un file.
            admin_password=os.getenv("DEVICEHUB_ADMIN_PASSWORD", ""),
            admin_tenant=os.getenv("DEVICEHUB_ADMIN_TENANT", "Default"),
            session_secret=os.getenv("DEVICEHUB_SESSION_SECRET") or random_secret(),
            session_ttl_hours=int(os.getenv("DEVICEHUB_SESSION_TTL_HOURS", "12")),
            max_login_attempts=int(os.getenv("DEVICEHUB_MAX_LOGIN_ATTEMPTS", "5")),
            lock_minutes=int(os.getenv("DEVICEHUB_LOCK_MINUTES", "15")),
            # Fattori dichiarati per la stima ESG (gasolio su veicolo commerciale).
            co2_kg_per_liter=float(os.getenv("DEVICEHUB_CO2_KG_PER_LITER", "2.65")),
            fuel_l_per_100km=float(os.getenv("DEVICEHUB_FUEL_L_PER_100KM", "8.0")),
            # Chiave privata Ed25519 per firmare gli snapshot ESG.
            signing_key_path=os.getenv("DEVICEHUB_SIGNING_KEY", ""),
            # Invio del report mensile: SMTP del cliente, spento se assente.
            smtp_host=os.getenv("DEVICEHUB_SMTP_HOST", ""),
            smtp_port=int(os.getenv("DEVICEHUB_SMTP_PORT", "587")),
            smtp_user=os.getenv("DEVICEHUB_SMTP_USER", ""),
            smtp_password=os.getenv("DEVICEHUB_SMTP_PASSWORD", ""),
            smtp_starttls=_bool("DEVICEHUB_SMTP_STARTTLS", True),
            report_from=os.getenv("DEVICEHUB_REPORT_FROM", ""),
            report_recipients=os.getenv("DEVICEHUB_REPORT_TO", ""),
            # Indirizzo pubblico per i link nelle email (es. https://api.esempio.it).
            public_base_url=os.getenv("DEVICEHUB_PUBLIC_URL", ""),
            # Chiusura mensile automatica e link per il cliente.
            monthly_auto=_bool("DEVICEHUB_MONTHLY_AUTO", False),
            monthly_hour=int(os.getenv("DEVICEHUB_MONTHLY_HOUR", "3")),
            monthly_email=_bool("DEVICEHUB_MONTHLY_EMAIL", True),
            link_hours=int(os.getenv("DEVICEHUB_LINK_HOURS", "72")),
            link_max_uses=int(os.getenv("DEVICEHUB_LINK_MAX_USES", "25")),
            link_attempt_limit=int(
                os.getenv("DEVICEHUB_LINK_ATTEMPT_LIMIT", "10")
            ),
            link_block_minutes=int(
                os.getenv("DEVICEHUB_LINK_BLOCK_MINUTES", "15")
            ),
            # Destinatari degli allarmi (geofence, velocita', furto, SOS).
            alert_emails=os.getenv("DEVICEHUB_ALERT_TO", ""),
            fuel_price_eur=float(os.getenv("DEVICEHUB_FUEL_PRICE_EUR", "1.75")),
            idle_l_per_hour=float(os.getenv("DEVICEHUB_IDLE_L_PER_HOUR", "2.0")),
            fuel_theft_liters=float(
                os.getenv("DEVICEHUB_FUEL_THEFT_LITERS", "15")
            ),
            # Taglio alimentazione esterna: tensione esterna (AVL 66) in calo.
            unplug_enabled=_bool("DEVICEHUB_UNPLUG_ENABLED", True),
            unplug_min_voltage=float(
                os.getenv("DEVICEHUB_UNPLUG_MIN_VOLTAGE", "8.0")
            ),
            unplug_drop_voltage=float(
                os.getenv("DEVICEHUB_UNPLUG_DROP_VOLTAGE", "3.0")
            ),
            # AVL ID del pulsante SOS: va confermato sul dispositivo.
            sos_io_id=int(os.getenv("DEVICEHUB_SOS_IO_ID", "251")),
            # Gateway SMS HTTP generico: URL che accetta POST JSON.
            sms_url=os.getenv("DEVICEHUB_SMS_URL", ""),
            sms_token=os.getenv("DEVICEHUB_SMS_TOKEN", ""),
            sms_to=os.getenv("DEVICEHUB_SMS_TO", ""),
            sms_from=os.getenv("DEVICEHUB_SMS_FROM", ""),
            sms_retries=int(os.getenv("DEVICEHUB_SMS_RETRIES", "2")),
            sms_receipt_token=os.getenv("DEVICEHUB_SMS_RECEIPT_TOKEN", ""),
            alert_cooldown_minutes=int(
                os.getenv("DEVICEHUB_ALERT_COOLDOWN_MINUTES", "10")
            ),
            webhook_url=os.getenv("DEVICEHUB_WEBHOOK_URL", ""),
            webhook_secret=os.getenv("DEVICEHUB_WEBHOOK_SECRET", ""),
            webhook_retries=int(os.getenv("DEVICEHUB_WEBHOOK_RETRIES", "2")),
            webhook_max_attempts=int(
                os.getenv("DEVICEHUB_WEBHOOK_MAX_ATTEMPTS", "20")
            ),
            webhook_max_pending=int(
                os.getenv("DEVICEHUB_WEBHOOK_MAX_PENDING", "1000")
            ),
            driver_io_id=int(os.getenv("DEVICEHUB_DRIVER_IO_ID", "0")),
            harsh_accel_kmh_s=float(
                os.getenv("DEVICEHUB_HARSH_ACCEL_KMH_S", "8")
            ),
            harsh_brake_kmh_s=float(
                os.getenv("DEVICEHUB_HARSH_BRAKE_KMH_S", "10")
            ),
        )
