"""Test di persistenza e del ponte verso la tabella vehicles della dashboard."""

from __future__ import annotations

import os
import sqlite3
import stat
import threading
import time

from devicehub.profiles import DeviceProfile
from devicehub.store import TelemetryStore
from devicehub.teltonika import AvlRecord

def test_database_and_sidecars_are_private(tmp_path):
    db = tmp_path / "private.db"
    store = TelemetryStore(str(db), DeviceProfile("default"))
    os.chmod(db, 0o644)  # database installato o ripristinato a mano
    store = TelemetryStore(str(db), DeviceProfile("default"))
    conn = store._connect()
    try:
        assert stat.S_IMODE(db.stat().st_mode) == 0o600
        for suffix in ("-wal", "-shm"):
            sidecar = tmp_path / f"private.db{suffix}"
            if sidecar.exists():
                assert stat.S_IMODE(sidecar.stat().st_mode) == 0o600
    finally:
        conn.close()


VEHICLES_DDL = """
CREATE TABLE vehicles (
    device_imei     TEXT PRIMARY KEY,
    plate           TEXT,
    tenant_company  TEXT,
    latitude        REAL DEFAULT 0,
    longitude       REAL DEFAULT 0,
    battery_voltage REAL DEFAULT 0,
    total_km        REAL DEFAULT 0,
    can_rpm         INTEGER DEFAULT 0,
    engine_temp     REAL DEFAULT 0,
    can_fuel_liters REAL DEFAULT 0,
    engine_hours    REAL DEFAULT 0,
    health_status   TEXT DEFAULT 'In Attesa Dati GPS',
    status          TEXT DEFAULT 'active'
)
"""


def make_record(ts_ms: int = 1_700_000_000_000) -> AvlRecord:
    return AvlRecord(
        timestamp_ms=ts_ms,
        priority=1,
        longitude=14.080997,
        latitude=42.316909,
        altitude=250,
        angle=0,
        satellites=9,
        speed=50.0,
        event_id=1,
        io={1: 1, 239: 1, 16: 50_000, 66: 12_100, 80: 1_450, 81: 63.5},
    )


def test_connections_are_configured_for_concurrent_writes(tmp_path):
    store = TelemetryStore(str(tmp_path / "concorrenza.db"))
    conn = store._connect()
    try:
        assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert conn.execute("PRAGMA synchronous").fetchone()[0] == 1  # NORMAL
        assert conn.execute("PRAGMA busy_timeout").fetchone()[0] == 30_000
    finally:
        conn.close()


def test_writer_waits_for_the_lock_instead_of_failing(tmp_path):
    store = TelemetryStore(str(tmp_path / "lock.db"))
    # check_same_thread=False: il lock va rilasciato dal timer, in un altro
    # thread rispetto a quello che ha aperto la connessione.
    first = sqlite3.connect(store.db_path, check_same_thread=False)
    first.execute("BEGIN IMMEDIATE")
    first.execute("INSERT INTO tenants (name, created_at) VALUES ('serrato', 'adesso')")
    # Il lock viene rilasciato dopo mezzo secondo: la seconda scrittura deve
    # attendere il busy_timeout, non fallire con "database is locked".
    timer = threading.Timer(0.5, first.commit)
    timer.start()
    try:
        assert store.ensure_tenant("dopo-il-lock") > 0
    finally:
        timer.cancel()
        first.close()


def test_prune_positions_removes_only_old_records(tmp_path):
    store = TelemetryStore(str(tmp_path / "retention.db"))
    imei = "352093086403655"
    now_ms = int(time.time() * 1000)
    old_ms = now_ms - 100 * 86_400_000
    store.save_records(imei, [make_record(old_ms), make_record(old_ms + 60_000)], 8)
    store.save_records(imei, [make_record(now_ms)], 8)

    # Un lotto per volta: la cancellazione resta breve anche su archivi grandi.
    removed = store.prune_positions(90, batch_size=1)

    assert removed == 2
    assert [row["ts_ms"] for row in store.positions(imei)] == [now_ms]
    assert store.prune_positions(0) == 0


def test_store_persists_and_dedupes(tmp_path):
    store = TelemetryStore(tmp_path / "telemetry.db")
    record = make_record()

    assert store.save_records("352093086403655", [record], 8) == 1
    assert store.save_records("352093086403655", [record], 8) == 0  # (imei, ts_ms) unico

    rows = store.positions("352093086403655")
    assert len(rows) == 1
    assert rows[0]["latitude"] == 42.316909
    assert rows[0]["ignition"] == 1
    assert rows[0]["odometer_m"] == 50_000


def test_store_bridges_into_vehicles_table(tmp_path):
    db_path = tmp_path / "fleet.db"
    with sqlite3.connect(db_path) as conn:
        conn.execute(VEHICLES_DDL)
        conn.execute(
            "INSERT INTO vehicles (device_imei, plate) VALUES (?, ?)",
            ("352093086403655", "AB123CD"),
        )

    profile = DeviceProfile(
        "test",
        io_map={1: "ignition", 16: "odometer_m", 66: "external_voltage_mv",
                80: "can_rpm", 81: "can_fuel_liters"},
    )
    store = TelemetryStore(db_path, profile)
    store.save_records("352093086403655", [make_record()], 8)

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM vehicles WHERE device_imei = ?", ("352093086403655",)
        ).fetchone()

    assert row["plate"] == "AB123CD"
    assert row["latitude"] == 42.316909
    assert row["longitude"] == 14.080997
    assert row["battery_voltage"] == 12.1
    assert row["total_km"] == 50.0
    assert row["can_rpm"] == 1450
    assert row["can_fuel_liters"] == 63.5
    assert row["health_status"] == "Telemetria GPS ricevuta"


def test_can_values_are_persisted_and_exposed(tmp_path):
    from pathlib import Path

    store = TelemetryStore(
        tmp_path / "can.db",
        DeviceProfile.from_file(Path(__file__).resolve().parents[1] / "profiles" / "fmc150.json"),
    )
    record = make_record()
    record.io.update({84: 845, 89: 54, 115: 890, 102: 123_456})

    store.save_records("352093086403655", [record], 0x8E)

    device = store.devices()[0]
    assert device["can_fuel_liters"] == 84.5
    assert device["can_fuel_pct"] == 54.0
    assert device["engine_temp"] == 89.0
    assert device["engine_hours"] == 2057.6
    assert store.positions("352093086403655")[0]["can_fuel_pct"] == 54.0


def test_store_without_vehicles_table_does_not_fail(tmp_path):
    store = TelemetryStore(tmp_path / "standalone.db")
    assert store.save_records("352093086403655", [make_record()], 8) == 1


def test_activate_device(tmp_path):
    store = TelemetryStore(tmp_path / "devices.db")
    assert store.register_device("352093086403655", "10.0.0.5") is True
    assert store.register_device("352093086403655", "10.0.0.5") is False
    assert store.activate("352093086403655", plate="AB123CD", model="FMB920") is True

    device = store.devices()[0]
    assert device["status"] == "active"
    assert device["plate"] == "AB123CD"
    assert device["model"] == "FMB920"
