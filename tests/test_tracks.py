"""Test dello storico percorsi: RDP, soste, statistiche e confini giorno."""

from __future__ import annotations

from datetime import datetime, timezone

from devicehub.tracks import build_history, day_bounds, detect_stops, simplify


def row(ts_ms: int, lat: float, lon: float, speed: float = 20.0,
        angle: float = 0.0) -> dict:
    return {
        "imei": "352093086403655", "ts_ms": ts_ms, "latitude": lat,
        "longitude": lon, "speed": speed, "angle": angle, "ignition": 1,
    }


def test_rdp_rimuove_i_punti_collineari():
    base = 1_700_000_000_000
    points = [row(base + i * 60_000, 42.0, 14.0 + i * 0.0001) for i in range(6)]

    result = simplify(points, epsilon_m=8)

    assert len(result) == 2
    assert result[0]["ts_ms"] == base
    assert result[-1]["ts_ms"] == points[-1]["ts_ms"]


def test_rdp_conserva_una_curva():
    base = 1_700_000_000_000
    points = [row(base, 42.0, 14.0), row(base + 60_000, 42.0, 14.001),
              row(base + 120_000, 42.001, 14.001), row(base + 180_000, 42.001, 14.002)]

    result = simplify(points, epsilon_m=8)

    assert len(result) == len(points)


def test_soste_prolungate():
    base = 1_700_000_000_000
    points = [
        row(base, 42.0, 14.0, speed=30),
        row(base + 60_000, 42.0, 14.0, speed=0),
        row(base + 360_000, 42.0, 14.0, speed=0),
        row(base + 420_000, 42.0, 14.001, speed=30),
    ]

    stops = detect_stops(points, min_seconds=300)

    assert len(stops) == 1
    assert stops[0]["duration_s"] == 300


def test_statistiche_e_ordinate():
    base = 1_700_000_000_000
    points = [
        row(base + 60_000, 42.0, 14.001, speed=40),
        row(base, 42.0, 14.0, speed=10),
    ]

    history = build_history(points)

    assert history["raw_count"] == 2
    assert history["duration_s"] == 60
    assert history["max_speed_kmh"] == 40
    assert history["total_km"] > 0


def test_confini_giorno_con_offset_italiano():
    start_ms, end_ms = day_bounds("2026-01-02", tz_offset_minutes=-120)

    assert start_ms == int(datetime(2026, 1, 1, 22, tzinfo=timezone.utc).timestamp() * 1000)
    assert end_ms - start_ms == 86_400_000


def test_un_buco_temporale_interrompe_la_sosta():
    base = 1_700_000_000_000
    points = [
        row(base, 42.0, 14.0, speed=0),
        row(base + 360_000, 42.0, 14.0, speed=0),
        row(base + 7_200_000, 42.0, 14.001, speed=0),  # due ore dopo
    ]

    stops = detect_stops(points, min_seconds=300, max_gap_seconds=900)

    assert len(stops) == 1
    assert stops[0]["duration_s"] == 360
