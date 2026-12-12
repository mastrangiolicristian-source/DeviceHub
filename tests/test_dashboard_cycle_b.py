"""Regressioni del Ciclo B: scorciatoie, palette, skeleton e tooltip."""

from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.store import TelemetryStore
from devicehub.version import __version__


def dashboard_page(tmp_path) -> str:
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "cycle-b.db"),
        environment="demo",
        company="Flotta Test SRL",
    )
    store = TelemetryStore(settings.db_path)
    client = TestClient(create_app(settings, store))
    response = client.get("/")
    assert response.status_code == 200
    return response.text


def test_command_palette_and_global_shortcuts(tmp_path):
    page = dashboard_page(tmp_path)

    assert 'id="command-palette"' in page
    assert 'role="dialog"' in page
    assert 'id="command-input"' in page
    assert 'role="combobox"' in page
    assert 'id="command-results"' in page
    assert 'role="listbox"' in page
    assert "function openCommandPalette()" in page
    assert "function closeCommandPalette()" in page
    assert "function commandPick(imei)" in page
    assert "String(event.key).toLowerCase() === 'k'" in page
    assert "event.metaKey" in page
    assert "event.key === 'ArrowDown'" in page
    assert "event.key === 'ArrowUp'" in page
    assert "event.key === 'Enter'" in page
    assert "modalCancel();" in page
    assert "closeToolsMenu();" in page
    assert "toggleSidebar(false);" in page
    assert "refresh(true);" in page


def test_skeleton_covers_cards_table_and_list(tmp_path):
    page = dashboard_page(tmp_path)

    assert "function skeletonTable(tbody, rows, columns)" in page
    assert "function showSkeleton()" in page
    assert "function clearSkeleton()" in page
    assert "skeleton-value" in page
    assert "skeleton-device" in page
    assert "@keyframes shimmerGlass" in page
    assert "document.querySelectorAll('.kpi .value')" in page
    assert "document.getElementById('fleet-body'), 4, 5" in page
    assert "document.getElementById('device-list')" in page


def test_status_tooltips_expose_ping_latency_and_tcp(tmp_path):
    page = dashboard_page(tmp_path)

    assert 'id="fleet-status" tabindex="0"' in page
    assert 'data-tooltip="Stato flotta in aggiornamento"' in page
    assert 'class="brand-tip has-tooltip"' in page
    assert f"FLEETHUD &middot; DeviceHub {__version__}" in page
    assert 'class="brand-build" id="brand-build"' in page
    assert 'data-tcp-port="' in page
    assert "function fleetLastPing()" in page
    assert "lastApiLatencyMs" in page
    assert "Latenza API: " in page
    assert "Ultimo ping: " in page
    assert "Socket TCP: " in page
    assert "fleet.setAttribute('data-tooltip', tooltip)" in page
    assert ".has-tooltip::after" in page
