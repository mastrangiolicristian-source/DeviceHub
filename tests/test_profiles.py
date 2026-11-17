"""Test del profilo FMC150 sugli AVL ID documentati da Teltonika."""

from __future__ import annotations

from pathlib import Path

from devicehub.profiles import DeviceProfile
from devicehub.teltonika import AvlRecord

PROFILE_PATH = Path(__file__).resolve().parents[1] / "profiles" / "fmc150.json"


def test_profile_file_loads_and_maps_fuel():
    profile = DeviceProfile.from_file(PROFILE_PATH)

    assert profile.name == "teltonika-fmc150"
    assert profile.io_map[84] == "can_fuel_liters"
    assert profile.divisors["can_fuel_liters"] == 10

    record = AvlRecord(
        timestamp_ms=1_700_000_000_000,
        priority=1,
        longitude=14.080997,
        latitude=42.316909,
        altitude=250,
        angle=0,
        satellites=10,
        speed=48.0,
        event_id=239,
        io={
            1: 1,
            239: 1,
            66: 12_150,
            84: 845,      # 84,5 litri (multiplier 0,1)
            89: 54,       # 54 %
            87: 1_234_567,  # metri
            115: 890,     # 89,0 °C
            102: 123_456,  # minuti -> 2057,6 ore
        },
    )
    normalized = profile.normalize(record)

    assert normalized["ignition"] == 1
    assert normalized["battery_voltage"] == 12.15
    assert normalized["can_fuel_liters"] == 84.5
    assert normalized["fuel_level_pct"] == 54.0
    assert normalized["engine_temp"] == 89.0
    assert normalized["odometer_m"] == 1_234_567
    assert normalized["engine_hours"] == 2057.6
    assert normalized["speed"] == 48.0


def test_unknown_can_ids_do_not_break_normalization():
    profile = DeviceProfile.from_file(PROFILE_PATH)
    record = AvlRecord(
        timestamp_ms=1,
        priority=1,
        longitude=0.0,
        latitude=0.0,
        altitude=0,
        angle=0,
        satellites=0,
        speed=0.0,
        event_id=0,
        io={1130: 900, 2052: 42},
    )

    normalized = profile.normalize(record)

    assert normalized["can_rpm"] is None
    assert normalized["can_fuel_liters"] is None
