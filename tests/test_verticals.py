"""Catalogo verticali: unicità, stati validi e migrazione del vecchio id."""

from __future__ import annotations

from dataclasses import replace

from devicehub.config import Settings
from devicehub.store import TelemetryStore
from devicehub.verticals import STATUS_LABELS, VERTICALS, VERTICAL_IDS


def test_catalog_is_unique_and_merged():
    ids = [item["id"] for item in VERTICALS]
    assert len(ids) == len(set(ids))
    assert ids == list(dict.fromkeys(ids))
    assert "trasporti" not in ids
    assert "trasporti_pesanti" in ids
    assert VERTICAL_IDS == set(ids)
    assert len(VERTICALS) == 13


def test_functions_are_unique_and_classified():
    for vertical in VERTICALS:
        functions = vertical["functions"]
        assert functions, vertical["id"]
        fids = [item["id"] for item in functions]
        assert len(fids) == len(set(fids)), vertical["id"]
        for item in functions:
            assert item["status"] in STATUS_LABELS, (vertical["id"], item["id"])
            assert item["label"]
            if item["status"] == "partial":
                assert item["note"], (vertical["id"], item["id"])


def test_every_vertical_has_realtime_and_maps():
    for vertical in VERTICALS:
        fids = {item["id"] for item in vertical["functions"]}
        assert {"realtime", "maps"} <= fids, vertical["id"]


def test_heavy_transport_is_specific():
    heavy = next(v for v in VERTICALS if v["id"] == "trasporti_pesanti")
    fids = {item["id"] for item in heavy["functions"]}
    assert {"trailers", "cargo", "savings", "safety"} <= fids
    statuses = {item["id"]: item["status"] for item in heavy["functions"]}
    assert statuses["tachograph"] == "hardware"
    assert statuses["dashcam"] == "hardware"
    assert statuses["realtime"] == "live"


def test_old_vertical_id_is_migrated(tmp_path):
    settings = replace(Settings.from_env(), db_path=str(tmp_path / "migrate.db"))
    store = TelemetryStore(settings.db_path)
    with store._session() as conn:
        conn.execute(
            "INSERT INTO tenant_solutions (tenant_key, vertical, connectivity, maps)"
            " VALUES ('Cliente', 'trasporti', '4g', 'osm')"
        )

    reopened = TelemetryStore(settings.db_path)
    assert reopened.tenant_solution("Cliente")["vertical"] == "trasporti_pesanti"
