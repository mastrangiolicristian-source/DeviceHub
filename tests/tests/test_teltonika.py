"""Test del decoder Teltonika sui pacchetti di esempio del wiki ufficiale."""

from __future__ import annotations

import pytest

from devicehub.teltonika import (
    CODEC_8,
    CODEC_8E,
    AvlRecord,
    ProtocolError,
    crc16_ibm,
    encode_avl_packet,
    encode_imei_handshake,
    parse_avl_packet,
    parse_imei_handshake,
)

# Pacchetto Codec 8 con un record, copiato dal wiki Teltonika (Codec > Codec 8).
CODEC8_SINGLE = bytes.fromhex(
    "00000000" "00000036" "08" "01"
    "0000016B40D8EA30" "01"
    "00000000" "00000000" "0000" "0000" "00" "0000"
    "01" "05" "02" "1503" "0101" "01" "425E0F"
    "01" "F10000601A" "01" "4E0000000000000000"
    "01" "0000C7CF"
)

# Due record nello stesso pacchetto: il secondo accende DIN1.
CODEC8_MULTI = bytes.fromhex(
    "00000000" "00000043" "08" "02"
    "0000016B40D57B48" "01" "00000000" "00000000" "0000" "0000" "00" "0000"
    "01" "01" "01" "0100" "00" "00" "00"
    "0000016B40D5C198" "01" "00000000" "00000000" "0000" "0000" "00" "0000"
    "01" "01" "01" "0101" "00" "00" "00"
    "02" "0000252C"
)

# Codec 8 Extended: ID e conteggi a 2 byte, blocco NX vuoto, odometro e ICCID.
CODEC8E_SINGLE = bytes.fromhex(
    "00000000" "0000004A" "8E" "01"
    "0000016B412CEE00" "01" "00000000" "00000000" "0000" "0000" "00" "0000"
    "0001" "0005"
    "0001" "000101"
    "0001" "0011001D"
    "0001" "0010015E2C88"
    "0002" "000B000000003544C87A" "000E000000001DD7E06A"
    "0000"
    "01" "00002994"
)


def test_codec8_single_record():
    packet, consumed = parse_avl_packet(CODEC8_SINGLE)

    assert consumed == len(CODEC8_SINGLE)
    assert packet.codec_id == CODEC_8
    assert packet.crc_ok, f"CRC atteso {packet.crc_received:04X}, calcolato {packet.crc_computed:04X}"
    assert len(packet.records) == 1

    record = packet.records[0]
    assert record.timestamp_ms == 0x0000016B40D8EA30
    assert record.latitude == 0.0
    assert record.longitude == 0.0
    assert record.speed == 0.0
    assert record.satellites == 0
    assert record.event_id == 1
    assert record.io == {21: 3, 1: 1, 66: 0x5E0F, 241: 0x601A, 78: 0}


def test_codec8_two_records():
    packet, _ = parse_avl_packet(CODEC8_MULTI)

    assert packet.crc_ok
    assert [record.io[1] for record in packet.records] == [0, 1]
    assert packet.records[0].timestamp_ms < packet.records[1].timestamp_ms


def test_codec8_extended():
    packet, consumed = parse_avl_packet(CODEC8E_SINGLE)

    assert consumed == len(CODEC8E_SINGLE)
    assert packet.codec_id == CODEC_8E
    assert packet.crc_ok
    record = packet.records[0]
    assert record.io == {
        1: 1,
        17: 0x1D,
        16: 0x015E2C88,
        11: 0x3544C87A,
        14: 0x1DD7E06A,
    }
    assert record.event_id == 1


def test_encoder_round_trip_codec8():
    record = AvlRecord(
        timestamp_ms=1_700_000_000_000,
        priority=1,
        longitude=14.080997,
        latitude=42.316909,
        altitude=250,
        angle=90,
        satellites=9,
        speed=72.0,
        event_id=239,
        io={1: 1, 66: 12_150, 16: 1_234_567},
    )
    packet, consumed = parse_avl_packet(encode_avl_packet([record], codec_id=CODEC_8))

    assert packet.crc_ok
    assert consumed == len(encode_avl_packet([record]))
    decoded = packet.records[0]
    assert decoded.timestamp_ms == record.timestamp_ms
    assert decoded.latitude == pytest.approx(record.latitude, abs=1e-6)
    assert decoded.longitude == pytest.approx(record.longitude, abs=1e-6)
    assert decoded.speed == 72.0
    assert decoded.io == record.io


def test_encoder_round_trip_codec8_extended():
    record = AvlRecord(
        timestamp_ms=1_700_000_500_000,
        priority=2,
        longitude=-0.1276,
        latitude=51.5072,
        altitude=10,
        angle=180,
        satellites=12,
        speed=0.0,
        event_id=240,
        io={1: 0, 16: 42_000, 239: 0},
    )
    packet, _ = parse_avl_packet(encode_avl_packet([record], codec_id=CODEC_8E))

    assert packet.crc_ok
    assert packet.codec_id == CODEC_8E
    decoded = packet.records[0]
    assert decoded.latitude == pytest.approx(51.5072, abs=1e-6)
    assert decoded.longitude == pytest.approx(-0.1276, abs=1e-6)
    assert decoded.io == record.io


def test_imei_handshake():
    raw = encode_imei_handshake("352093086403655")
    assert raw[:2] == b"\x00\x0f"
    imei, consumed = parse_imei_handshake(raw)
    assert imei == "352093086403655"
    assert consumed == 17


def test_crc_matches_published_value():
    # Il campo dati del pacchetto Codec 8 termina prima del CRC.
    data_field = CODEC8_SINGLE[8:-4]
    assert crc16_ibm(data_field) == 0xC7CF


def test_truncated_packet_is_rejected():
    with pytest.raises(ProtocolError, match="troncato|incompleto|header"):
        parse_avl_packet(CODEC8_SINGLE[:-6])


def test_bad_preamble_is_rejected():
    with pytest.raises(ProtocolError, match="preambolo"):
        parse_avl_packet(b"\xde\xad\xbe\xef" + CODEC8_SINGLE[4:])


def test_unsupported_codec_is_rejected():
    # Codec 16 (0x10) non e' supportato da questo servizio.
    packet = bytearray(CODEC8_SINGLE)
    packet[8] = 0x10
    with pytest.raises(ProtocolError, match="codec"):
        parse_avl_packet(bytes(packet))
