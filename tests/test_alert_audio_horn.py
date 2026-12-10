"""Avvisi audio/vocali in dashboard e impulso clacson sul FMC150."""

from __future__ import annotations

import asyncio
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from devicehub.api import (
    create_app,
    horn_pulse,
    retry_pending_horns,
    stop_horn,
)
from devicehub.codec12 import horn_command
from devicehub.config import Settings
from devicehub.ingest import DeviceOffline
from devicehub.simulator import make_record
from devicehub.store import TelemetryStore

IMEI = "352093086403655"


class FakeIngest:
    """Ingestione finta: registra i comandi e risponde sempre OK."""

    def __init__(self) -> None:
        self.commands: list[str] = []

    async def send_command(self, imei: str, text: str, timeout: float = 10.0) -> str:
        self.commands.append(text)
        return "OK:" + text


class DownIngest:
    async def send_command(self, imei: str, text: str, timeout: float = 10.0) -> str:
        raise DeviceOffline("device offline")


def build(tmp_path, ingest=None, login: bool = True, **overrides):
    defaults = {"environment": "demo"}
    defaults.update(overrides)
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "horn.db"),
        session_secret="k",
        **defaults,
    )
    store = TelemetryStore(settings.db_path)
    store.create_user("admin", "password-admin-1", "admin")
    store.save_records(IMEI, [make_record(42.3169, 14.0810, 0.0, 1000)], 8)
    client = TestClient(create_app(settings, store, ingest))
    if login:
        response = client.post(
            "/auth/login",
            json={"username": "admin", "password": "password-admin-1"},
        )
        assert response.status_code == 200
    return client, store, settings


def test_horn_command_grammar():
    assert horn_command(3, on=True) == "setdigout ??1"
    assert horn_command(3, on=False) == "setdigout ??0"
    assert horn_command(4, on=True) == "setdigout ??1?"
    assert horn_command(3, on=True, ignition_off=True) == "setigndigout ??1"

    with pytest.raises(ValueError):
        horn_command(1)


def test_horn_command_two_outputs_pulses_dout2():
    # FMC150 QJIB0: sirena su DOUT2, il blocco su DOUT1 resta invariato.
    assert horn_command(2, on=True) == "setdigout ?1"
    assert horn_command(2, on=False) == "setdigout ?0"
    assert horn_command(2, on=True, ignition_off=True) == "setigndigout ?1"
    assert horn_command() == "setdigout ?1"
    assert "3" not in horn_command(2)


def test_two_outputs_is_the_default(monkeypatch):
    monkeypatch.delenv("DEVICEHUB_DOUTS", raising=False)

    assert Settings.from_env().douts == 2


def test_horn_endpoint_pulses_and_logs_audit(tmp_path):
    ingest = FakeIngest()
    client, store, _ = build(tmp_path, ingest, douts=3)

    response = client.post(f"/devices/{IMEI}/horn?seconds=0&requested_by=dashboard")

    assert response.status_code == 200
    payload = response.json()
    assert payload["command"] == "setdigout ??1"
    assert payload["pulse_seconds"] == 0
    assert ingest.commands == ["setdigout ??1", "setdigout ??0"]

    audit = store.commands(IMEI)
    assert [row["action"] for row in audit] == ["HORN_OFF", "HORN"]
    assert all(row["accepted"] for row in audit)
    assert audit[1]["requested_by"] == "dashboard"
    # Lo spegnimento riuscito chiude anche lo stato persistito.
    assert store.horn_pending(10**15) == []


def test_horn_uses_dout2_on_two_outputs(tmp_path):
    ingest = FakeIngest()
    client, store, _ = build(tmp_path, ingest, douts=2)

    response = client.post(f"/devices/{IMEI}/horn?seconds=0")

    assert response.status_code == 200
    assert response.json()["command"] == "setdigout ?1"
    assert ingest.commands == ["setdigout ?1", "setdigout ?0"]
    assert all("3" not in command for command in ingest.commands)
    assert store.horn_pending(10**15) == []


def test_horn_without_ingest_is_unavailable(tmp_path):
    client, store, _ = build(tmp_path, None)

    response = client.post(f"/devices/{IMEI}/horn")

    assert response.status_code == 503
    assert store.commands(IMEI) == []


def test_horn_sends_ignition_variant_when_engine_off(tmp_path):
    ingest = FakeIngest()
    client, store, _ = build(tmp_path, ingest, douts=3)
    store.save_records(IMEI, [make_record(42.3169, 14.0810, 0.0, 1001, ignition=0)], 8)

    response = client.post(f"/devices/{IMEI}/horn?seconds=0")

    assert response.status_code == 200
    assert ingest.commands == ["setigndigout ??1", "setigndigout ??0"]


def test_stop_horn_records_offline_failure(tmp_path):
    store = TelemetryStore(tmp_path / "offline.db")

    ok = asyncio.run(stop_horn(DownIngest(), store, IMEI, 3))

    assert ok is False
    row = store.commands(IMEI)[0]
    assert row["action"] == "HORN_OFF"
    assert row["accepted"] == 0
    assert "offline" in row["detail"]


def test_horn_send_failure_keeps_pending_for_watchdog(tmp_path):
    client, store, _ = build(tmp_path, DownIngest(), douts=3)

    response = client.post(f"/devices/{IMEI}/horn")

    assert response.status_code == 409
    pending = store.horn_pending(10**15)
    assert [row["imei"] for row in pending] == [IMEI]


def test_horn_retry_can_wait_for_scheduled_pulse(tmp_path):
    store = TelemetryStore(tmp_path / "grace.db")
    store.mark_horn_on(IMEI, 1_000, retry_ms=20_000)

    assert store.horn_pending(15_000) == []
    assert [row["imei"] for row in store.horn_pending(25_000)] == [IMEI]


def test_siren_is_reset_after_restart(tmp_path):
    """Un riavvio riprende lo stato su SQLite e spegne la sirena."""
    store = TelemetryStore(tmp_path / "restart.db")
    store.mark_horn_on(IMEI, 1_000)
    ingest = FakeIngest()

    retried = asyncio.run(retry_pending_horns(store, ingest, 3, now_ms=5_000))

    assert retried == [IMEI]
    assert ingest.commands == ["setdigout ??0"]
    assert store.horn_pending(10**15) == []
    assert store.commands(IMEI)[0]["action"] == "HORN_OFF"


def test_failed_off_is_retried_with_backoff(tmp_path):
    store = TelemetryStore(tmp_path / "retry.db")
    store.mark_horn_on(IMEI, 1_000, ignition_off=True)

    assert asyncio.run(retry_pending_horns(store, DownIngest(), 3, now_ms=5_000)) == [
        IMEI
    ]
    pending = store.horn_pending(10**15)
    assert len(pending) == 1
    assert pending[0]["attempts"] == 1
    assert pending[0]["ignition_off"] == 1

    # Prima del backoff il watchdog non insiste sul device offline.
    assert asyncio.run(retry_pending_horns(store, DownIngest(), 3, now_ms=6_000)) == []

    # Quando torna il momento il reset parte e chiude lo stato pendente.
    ingest = FakeIngest()
    assert asyncio.run(retry_pending_horns(store, ingest, 3, now_ms=10**15)) == [IMEI]
    assert ingest.commands == ["setigndigout ??0"]
    assert store.horn_pending(10**15) == []


def test_two_dout_state_is_reset_on_dout2(tmp_path):
    store = TelemetryStore(tmp_path / "twodout.db")
    store.mark_horn_on(IMEI, 1_000)
    ingest = FakeIngest()

    assert asyncio.run(retry_pending_horns(store, ingest, 2, now_ms=5_000)) == [IMEI]

    assert ingest.commands == ["setdigout ?0"]
    assert store.horn_pending(10**15) == []
    assert store.commands(IMEI)[0]["accepted"] == 1


def test_one_dout_state_is_dropped_without_loop(tmp_path):
    store = TelemetryStore(tmp_path / "onedout.db")
    store.mark_horn_on(IMEI, 1_000)

    assert asyncio.run(retry_pending_horns(store, FakeIngest(), 1, now_ms=5_000)) == [
        IMEI
    ]

    assert store.horn_pending(10**15) == []
    assert store.commands(IMEI)[0]["accepted"] == 0


def test_horn_pulse_waits_then_switches_off(tmp_path):
    store = TelemetryStore(tmp_path / "pulse.db")
    ingest = FakeIngest()

    asyncio.run(horn_pulse(ingest, store, IMEI, 3, 0))

    assert ingest.commands == ["setdigout ??0"]


def test_horn_seconds_env_is_clamped(monkeypatch):
    monkeypatch.setenv("DEVICEHUB_HORN_SECONDS", "120")
    assert Settings.from_env().horn_seconds == 60.0

    monkeypatch.setenv("DEVICEHUB_HORN_SECONDS", "0")
    assert Settings.from_env().horn_seconds == 1.0


def test_dashboard_exposes_audio_voice_and_horn(tmp_path):
    client, _, _ = build(tmp_path, FakeIngest(), login=False)

    page = client.get("/").text

    # Web Audio e Web Speech API, toggle dell'operatore e conferme vocali.
    for needle in (
        "AudioContext",
        "speechSynthesis",
        "toggleAudioAlerts",
        "announceNewAlerts",
        "announceCommand",
        "Blocco motore attivato",
        "Blocco motore disattivato",
        # Uscita sirena (DOUT2 o DOUT3): HUD, scheda mezzo e chiamata.
        "emergencyHorn",
        "hornSelected",
        "/horn?requested_by=dashboard",
        "Clacson",
    ):
        assert needle in page, needle
