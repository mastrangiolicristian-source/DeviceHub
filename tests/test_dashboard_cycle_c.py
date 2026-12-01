"""Regressioni del Ciclo C: rifiniture della palette e movimento ridotto."""

from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.store import TelemetryStore


def dashboard_page(tmp_path) -> str:
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "cycle-c.db"),
        environment="demo",
        company="Flotta Test SRL",
    )
    store = TelemetryStore(settings.db_path)
    client = TestClient(create_app(settings, store))
    response = client.get("/")
    assert response.status_code == 200
    return response.text


def test_palette_highlights_match_and_counts_results(tmp_path):
    page = dashboard_page(tmp_path)

    assert "function commandHighlight(text, term)" in page
    assert "class: 'command-hit'" in page
    assert 'id="command-count"' in page
    assert 'aria-live="polite"' in page
    assert "commandHighlight(vehicleLabel(device), term)" in page
    assert "commandHighlight(device.imei, term)" in page
    assert "commandResults.length + (commandResults.length === 1 ? ' risultato' : ' risultati')" in page
    assert ".command-hit" in page
    assert ".command-count" in page


def test_palette_traps_keyboard_focus(tmp_path):
    page = dashboard_page(tmp_path)

    assert "event.key !== 'Tab'" in page
    assert "node.offsetParent !== null" in page
    assert "last.focus();" in page
    assert "first.focus();" in page


def test_reduced_motion_disables_shimmer_and_alarm_pulse(tmp_path):
    page = dashboard_page(tmp_path)

    assert ".skeleton-glass, .kpi .value.skeleton-value, .kpi.card-alert-active" in page
    assert "prefers-reduced-motion:reduce" in page
