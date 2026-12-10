"""Test del canale comandi (Codec 12) e della guardia sul blocco motore."""

from __future__ import annotations

import asyncio
import struct
import time
from dataclasses import replace

import pytest

from devicehub.codec12 import (
    CODEC_12,
    TYPE_COMMAND,
    TYPE_RESPONSE,
    block_allowed,
    encode_command,
    encode_response,
    parse_frame,
    relay_command,
)
from devicehub.config import Settings
from devicehub.ingest import DeviceOffline, IngestServer
from devicehub.simulator import make_record
from devicehub.store import TelemetryStore
from devicehub.teltonika import CODEC_8E, encode_avl_packet, encode_imei_handshake

IMEI = "352093086403655"


def test_command_frame_layout():
    frame = encode_command("getinfo")
    length = struct.unpack(">I", frame[4:8])[0]

    assert frame[:4] == b"\x00\x00\x00\x00"
    assert frame[8] == CODEC_12
    assert frame[9] == 0x01
    assert frame[10] == TYPE_COMMAND
    # lunghezza = codec + qty1 + tipo + size + payload + qty2 (senza CRC)
    assert length == len(frame) - 12

    message, consumed = parse_frame(frame)
    assert consumed == len(frame)
    assert message.type == TYPE_COMMAND
    assert message.text == "getinfo"
    assert message.crc_ok


def test_response_round_trip():
    message, _ = parse_frame(encode_response("DOUT1:ON Timeout:INFINITY"))

    assert message.is_response
    assert message.text == "DOUT1:ON Timeout:INFINITY"
    assert message.crc_ok


def test_bad_crc_is_reported():
    frame = bytearray(encode_command("getinfo"))
    frame[-1] ^= 0xFF

    message, _ = parse_frame(bytes(frame))
    assert message.crc_ok is False


def test_relay_command_grammar():
    assert relay_command(dout_count=3, on=True) == "setdigout 11?"
    assert relay_command(dout_count=3, on=False) == "setdigout 00?"
    assert relay_command(dout_count=3, on=True, ignition_off=True) == "setigndigout 11?"

    with pytest.raises(ValueError):
        relay_command(dout_count=1)


def test_relay_command_two_outputs_skips_dout2():
    # FMC150 QJIB0: blocco su DOUT1, sirena su DOUT2 (lasciata invariata).
    assert relay_command(dout_count=2, on=True) == "setdigout 1?"
    assert relay_command(dout_count=2, on=False) == "setdigout 0?"
    assert relay_command(dout_count=2, on=True, ignition_off=True) == "setigndigout 1?"
    assert relay_command() == "setdigout 1?"
    assert "3" not in relay_command(dout_count=2)


def test_block_guard_refuses_moving_vehicle():
    assert block_allowed(None) == (
        False,
        "nessuna posizione ricevuta: stato del veicolo sconosciuto",
    )

    allowed, reason = block_allowed({"speed": 42.0})
    assert allowed is False
    assert "in movimento" in reason

    assert block_allowed({"speed": 0.0})[0] is True
    assert block_allowed({"speed": 0.8})[0] is True


def test_block_guard_refuses_stale_fix():
    now_ms = int(time.time() * 1000)

    allowed, reason = block_allowed({"speed": 0.0, "ts_ms": now_ms - 121_000})
    assert allowed is False
    assert "fix GPS" in reason

    assert block_allowed({"speed": 0.0, "ts_ms": now_ms - 5_000})[0] is True


def test_command_audit_records_refusals(tmp_path):
    store = TelemetryStore(tmp_path / "audit.db")

    store.record_command(IMEI, "BLOCK", "setdigout 11?", "tester", True, "ok")
    store.record_command(IMEI, "BLOCK", "-", "tester", False, "veicolo in movimento")

    rows = store.commands(IMEI)
    assert [row["accepted"] for row in rows] == [0, 1]  # il piu' recente per primo
    assert rows[0]["detail"] == "veicolo in movimento"


def test_command_to_offline_device(tmp_path):
    settings = replace(Settings.from_env(), db_path=str(tmp_path / "offline.db"))
    server = IngestServer(settings, TelemetryStore(settings.db_path))

    with pytest.raises(DeviceOffline):
        asyncio.run(server.send_command(IMEI, "getinfo"))


async def _fake_device(reader, writer, seen: list[str], ready) -> None:
    writer.write(encode_imei_handshake(IMEI))
    await writer.drain()
    assert await reader.readexactly(1) == b"\x01"

    writer.write(
        encode_avl_packet([make_record(42.3169, 14.0810, 0.0, 0)], codec_id=CODEC_8E)
    )
    await writer.drain()
    await reader.readexactly(4)  # ACK del pacchetto AVL
    ready.set()

    header = await reader.readexactly(8)
    length = struct.unpack(">I", header[4:])[0]
    body = await reader.readexactly(length + 4)
    message, _ = parse_frame(header + body)

    seen.append(message.text)
    writer.write(encode_response(f"OK:{message.text}"))
    await writer.drain()


def test_command_round_trip(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "commands.db"),
        tcp_host="127.0.0.1",
        tcp_port=0,
        idle_timeout=5.0,
    )
    store = TelemetryStore(settings.db_path)

    async def scenario():
        server = await IngestServer(settings, store).start()
        try:
            reader, writer = await asyncio.open_connection("127.0.0.1", server.port)
            seen: list[str] = []
            ready = asyncio.Event()
            device = asyncio.create_task(_fake_device(reader, writer, seen, ready))

            for _ in range(200):
                if server.is_connected(IMEI):
                    break
                await asyncio.sleep(0.01)
            await asyncio.wait_for(ready.wait(), 5)

            response = await server.send_command(IMEI, relay_command(3, True))
            await asyncio.wait_for(device, 5)
            writer.close()
            await writer.wait_closed()
            return response, seen
        finally:
            await server.close()

    response, seen = asyncio.run(scenario())

    assert seen == ["setdigout 11?"]
    assert response == "OK:setdigout 11?"


async def _device_drops_after_command(
    reader, writer, ready, seen: list[bool]
) -> None:
    """Legge il comando e chiude il socket senza rispondere."""
    writer.write(encode_imei_handshake(IMEI))
    await writer.drain()
    assert await reader.readexactly(1) == b"\x01"

    writer.write(
        encode_avl_packet([make_record(42.3169, 14.0810, 0.0, 0)], codec_id=CODEC_8E)
    )
    await writer.drain()
    await reader.readexactly(4)  # ACK del pacchetto AVL
    ready.set()

    header = await reader.readexactly(8)
    length = struct.unpack(">I", header[4:])[0]
    await reader.readexactly(length + 4)
    seen.append(True)
    writer.close()
    await writer.wait_closed()


def test_pending_command_fails_fast_on_disconnect(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "disconnect.db"),
        tcp_host="127.0.0.1",
        tcp_port=0,
        idle_timeout=5.0,
    )
    store = TelemetryStore(settings.db_path)

    async def scenario():
        server = await IngestServer(settings, store).start()
        try:
            reader, writer = await asyncio.open_connection("127.0.0.1", server.port)
            ready = asyncio.Event()
            seen: list[bool] = []
            device = asyncio.create_task(
                _device_drops_after_command(reader, writer, ready, seen)
            )

            for _ in range(200):
                if server.is_connected(IMEI):
                    break
                await asyncio.sleep(0.01)
            await asyncio.wait_for(ready.wait(), 5)

            started = time.monotonic()
            with pytest.raises(DeviceOffline):
                await server.send_command(IMEI, "getinfo", timeout=15)
            elapsed = time.monotonic() - started
            await asyncio.wait_for(device, 5)
            return elapsed, seen
        finally:
            await server.close()

    elapsed, seen = asyncio.run(scenario())

    assert seen == [True]
    assert elapsed < 5
