"""ESG: chilometri dall'odometro CAN e stima dichiarata delle emissioni."""

from __future__ import annotations

import time
from dataclasses import replace
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.esg import month_window, previous_period
from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

IMEI = "352093086403655"
IMEI_NO_CAN = "352093086403656"
DAY_MS = 86_400_000


def build(tmp_path):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "esg.db"),
        session_secret="k",
        environment="demo",
    )
    store = TelemetryStore(
        settings.db_path, DeviceProfile.from_file("profiles/fmc150.json")
    )
    return TestClient(create_app(settings, store)), store, settings


def record(ts_ms: int, odometer_m: int | None) -> AvlRecord:
    io = {1: 1, 239: 1}
    if odometer_m is not None:
        io[87] = odometer_m
    return AvlRecord(
        timestamp_ms=ts_ms,
        priority=1,
        longitude=14.0809,
        latitude=42.3169,
        altitude=120,
        angle=0,
        satellites=9,
        speed=0.0,
        event_id=239,
        io=io,
    )


def test_month_window_uses_the_client_timezone():
    now = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)

    since_ms, until_ms, period = month_window("2026-11", now, "Europe/Rome")

    assert period == "2026-11"
    # Novembre locale: 31 ottobre 23:00 UTC -> 30 novembre 22:59:59.999 UTC.
    assert datetime.fromtimestamp(since_ms / 1000, timezone.utc) == datetime(
        2026, 10, 31, 23, 0, tzinfo=timezone.utc
    )
    assert datetime.fromtimestamp(until_ms / 1000, timezone.utc) == datetime(
        2026, 11, 30, 22, 59, 59, 999_000, tzinfo=timezone.utc
    )


def test_month_window_follows_daylight_saving():
    now = datetime(2026, 4, 2, tzinfo=timezone.utc)

    since_ms, until_ms, _ = month_window("2026-03", now, "Europe/Rome")

    # Inizio a CET (+1), fine a CEST (+2): un offset fisso sbaglierebbe uno dei due.
    assert datetime.fromtimestamp(since_ms / 1000, timezone.utc) == datetime(
        2026, 2, 28, 23, 0, tzinfo=timezone.utc
    )
    assert datetime.fromtimestamp(until_ms / 1000, timezone.utc) == datetime(
        2026, 3, 31, 21, 59, 59, 999_000, tzinfo=timezone.utc
    )


def test_previous_period_uses_the_local_month():
    # A Roma e' gia' il 1° dicembre, in UTC e' ancora il 30 novembre.
    now = datetime(2026, 11, 30, 23, 30, tzinfo=timezone.utc)

    assert previous_period(now, "Europe/Rome") == "2026-11"


def test_esg_estimates_from_odometer(tmp_path):
    client, store, _ = build(tmp_path)
    midnight = (int(time.time() * 1000) // DAY_MS) * DAY_MS
    store.save_records(
        IMEI,
        [
            record(midnight - 2 * DAY_MS + 6 * 3_600_000, 1_000_000),
            record(midnight - 2 * DAY_MS + 7 * 3_600_000, 1_050_000),
            record(midnight - DAY_MS + 6 * 3_600_000, 1_050_000),
            record(midnight - DAY_MS + 7 * 3_600_000, 1_130_000),
        ],
        8,
    )

    data = client.get("/esg?days=30").json()

    # 50 km il primo giorno + 80 km il secondo.
    assert data["totals"]["km"] == pytest.approx(130.0)
    assert data["totals"]["liters"] == pytest.approx(10.4)
    assert data["totals"]["co2_kg"] == pytest.approx(27.56)
    assert data["totals"]["grams_per_km"] == pytest.approx(212.0, rel=1e-3)
    assert data["assumptions"]["fuel_l_per_100km"] == pytest.approx(8.0)
    assert data["assumptions"]["co2_kg_per_liter"] == pytest.approx(2.65)
    assert data["devices"][0]["imei"] == IMEI
    assert data["devices"][0]["km"] == pytest.approx(130.0)
    assert [point["km"] for point in data["daily"]] == [50.0, 80.0]


def test_device_without_can_is_declared_not_zeroed(tmp_path):
    client, store, _ = build(tmp_path)
    now = int(time.time() * 1000)
    store.save_records(IMEI_NO_CAN, [record(now - 60_000, None)], 8)

    data = client.get("/esg?days=30").json()

    assert data["devices"] == []
    assert data["totals"]["km"] == 0
    assert data["devices_without_data"] == [IMEI_NO_CAN]


def test_esg_respects_tenant_scope(tmp_path):
    _, store, _ = build(tmp_path)
    midnight = (int(time.time() * 1000) // DAY_MS) * DAY_MS
    store.save_records(
        IMEI, [record(midnight - DAY_MS, 1_000_000), record(midnight - DAY_MS + 3_600_000, 1_020_000)], 8
    )
    alpha = store.ensure_tenant("Alpha")
    beta = store.ensure_tenant("Beta")
    store.set_device_tenant(IMEI, alpha)
    since = midnight - 7 * DAY_MS

    assert len(store.esg_daily(since, alpha)) == 1
    assert store.esg_daily(since, beta) == []


def test_esg_tab_is_operational(tmp_path):
    client, _, _ = build(tmp_path)

    page = client.get("/").text

    assert 'id="tab-esg"' in page
    assert "esg-km" in page
    assert "CO2 per km" in page
    assert "Serve il calcolo delle emissioni" not in page


def test_esg_requires_login_when_users_exist(tmp_path):
    client, store, _ = build(tmp_path)
    store.create_user("admin", "password-admin-1", "admin")

    assert client.get("/esg?days=7").status_code == 401
