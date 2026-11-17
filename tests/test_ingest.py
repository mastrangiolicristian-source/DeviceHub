"""Test del piano di provisioning e della catena TCP completa."""

from __future__ import annotations

import asyncio
from dataclasses import replace

import pytest

from devicehub.config import Settings
from devicehub.ingest import IngestServer
from devicehub.provisioning import teltonika_plan
from devicehub.simulator import simulate
from devicehub.store import TelemetryStore
from devicehub.teltonika import CODEC_8E, encode_imei_handshake


def test_provisioning_commands():
    plan = teltonika_plan(
        imei="352093086403655",
        host="gps.example.com",
        port=5027,
        apn="internet.m2m",
        codec=CODEC_8E,
    )
    commands = plan.sms_commands

    assert "setparam 2001:internet.m2m" in commands
    assert "setparam 2004:gps.example.com" in commands
    assert "setparam 2005:5027" in commands
    assert "setparam 2006:0" in commands
    assert "setparam 113:1" in commands
    assert plan.as_dict()["codec"] == "8E"
    assert "getinfo" in plan.as_text()


def test_provisioning_rejects_invalid_imei():
    with pytest.raises(ValueError, match="IMEI"):
        teltonika_plan(imei="abc", host="h", port=1, apn="a")


def test_whitelist_rejects_unknown_then_accepts_activated(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "whitelist.db"),
        tcp_host="127.0.0.1",
        tcp_port=0,
        idle_timeout=5.0,
        allow_unknown_devices=False,
        reject_unknown_devices=True,
    )
    store = TelemetryStore(settings.db_path)
    imei = "352093086403655"

    async def verdict() -> bytes:
        server = await IngestServer(settings, store).start()
        try:
            reader, writer = await asyncio.open_connection("127.0.0.1", server.port)
            writer.write(encode_imei_handshake(imei))
            await writer.drain()
            answer = await reader.readexactly(1)
            writer.close()
            await writer.wait_closed()
            return answer
        finally:
            await server.close()

    # Primo contatto: IMEI sconosciuto -> rifiutato, ma registrato come pending.
    assert asyncio.run(verdict()) == b"\x00"
    assert store.devices()[0]["status"] == "pending"

    # Dopo l'abilitazione esplicita il device viene accettato.
    assert store.activate(imei, plate="AB123CD", model="FMC150") is True
    assert asyncio.run(verdict()) == b"\x01"


def test_end_to_end_device_sends_two_positions(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "e2e.db"),
        tcp_host="127.0.0.1",
        tcp_port=0,
        idle_timeout=5.0,
    )
    store = TelemetryStore(settings.db_path)

    async def scenario() -> None:
        server = await IngestServer(settings, store).start()
        try:
            await simulate(
                "127.0.0.1",
                server.port,
                "352093086403655",
                interval=0,
                packets=2,
            )
        finally:
            await server.close()

    asyncio.run(scenario())

    rows = store.positions("352093086403655")
    assert len(rows) == 2
    assert all(row["satellites"] == 9 for row in rows)
    assert store.devices()[0]["status"] == "pending"
