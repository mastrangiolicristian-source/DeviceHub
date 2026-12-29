"""Veste Aurora (prototipo 2027): contrasto AA, UI statica e griglia mobile.

La veste e' il tema predefinito dell'app (``data-skin="aurora"``); il vecchio
collegamento al tema classico non esiste piu'.
I colori stanno in ``AURORA_PALETTE`` / ``AURORA_GRADIENTS`` / ``AURORA_TONES``:
questi test calcolano il rapporto WCAG sugli stessi valori usati dal CSS.
"""

from __future__ import annotations

import re
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.store import TelemetryStore
from devicehub.theme import (
    AURORA_CSS,
    AURORA_GRADIENTS,
    AURORA_PALETTE,
    AURORA_TONES,
    DASHBOARD_CSS,
    _aurora_gradient,
)

WHITE = "#FFFFFF"
AA_TEXT = 4.5
AA_GRAPHIC = 3.0
MODES = ("day", "night")


def _luminance(color: str) -> float:
    value = color.lstrip("#")
    red, green, blue = (int(value[index:index + 2], 16) / 255 for index in (0, 2, 4))

    def linear(channel: float) -> float:
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4

    return 0.2126 * linear(red) + 0.7152 * linear(green) + 0.0722 * linear(blue)


def contrast(foreground: str, background: str) -> float:
    first, second = _luminance(foreground), _luminance(background)
    lighter, darker = max(first, second), min(first, second)
    return (lighter + 0.05) / (darker + 0.05)


TEXT_PAIRS = [
    ("text", "bg"), ("text", "surface"), ("text", "surface_2"), ("text", "control"),
    ("muted", "bg"), ("muted", "surface"), ("muted", "surface_2"),
    ("accent", "bg"), ("accent", "surface"), ("accent", "surface_2"), ("accent", "control"),
    ("accent_ink", "accent"),
    ("ok", "surface"), ("ok", "surface_2"),
    ("warn", "surface"), ("warn", "surface_2"),
    ("bad", "surface"), ("bad", "surface_2"),
    ("pill_text", "pill_bg"), ("chip_text", "chip_bg"),
    ("ok", "pill_bg"), ("warn", "pill_bg"), ("bad", "pill_bg"),
    ("accent", "pill_bg"), ("muted", "pill_bg"),
]

def _blend(rgba: str, background: str) -> str:
    """Compone un rgba() su un colore pieno e restituisce l'hex risultante."""
    match = re.match(r"rgba\((\d+),\s*(\d+),\s*(\d+),\s*([\d.]+)\)", rgba)
    assert match, rgba
    red, green, blue, alpha = (float(part) for part in match.groups())
    base = background.lstrip("#")
    channels = [int(base[index:index + 2], 16) for index in (0, 2, 4)]
    mixed = [round(alpha * fg + (1 - alpha) * bg) for fg, bg in zip((red, green, blue), channels)]
    return "#" + "".join(f"{value:02X}" for value in mixed)


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize(("foreground", "background"), TEXT_PAIRS)
def test_aurora_text_contrast_aa(mode, foreground, background):
    """Testi, etichette e stati restano sopra 4,5:1 sia in Notte sia in Giorno."""
    palette = AURORA_PALETTE[mode]
    ratio = contrast(palette[foreground], palette[background])
    assert ratio >= AA_TEXT, f"{mode}: {foreground} su {background} = {ratio:.2f}:1"


def test_aurora_white_text_on_gradients_is_aa():
    """Ogni fermata sotto testo bianco (capsule, badge, pulsanti) supera 4,5:1."""
    stops = list(AURORA_GRADIENTS["fill"]) + list(AURORA_GRADIENTS["in_progress"])
    for tone in AURORA_TONES.values():
        stops += [tone["a"], tone["b"]]
    for stop in stops:
        ratio = contrast(WHITE, stop)
        assert ratio >= AA_TEXT, f"bianco su {stop} = {ratio:.2f}:1"


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("background", ["surface", "surface_2", "pill_bg"])
def test_aurora_accent_on_soft_tint_is_aa(mode, background):
    """Voce attiva, capsule e chip: accento su tinta d'accento composita."""
    palette = AURORA_PALETTE[mode]
    tinted = _blend(palette["accent_soft"], palette[background])
    ratio = contrast(palette["accent"], tinted)
    assert ratio >= AA_TEXT, f"{mode}: accento su tinta {background} = {ratio:.2f}:1"


@pytest.mark.parametrize("mode", MODES)
def test_aurora_graphics_and_field_borders_contrast(mode):
    """Barre, grafici e bordi dei campi si distinguono sopra 3:1."""
    palette = AURORA_PALETTE[mode]
    for stop in AURORA_GRADIENTS["vivid"]:
        assert contrast(stop, palette["surface"]) >= AA_GRAPHIC, f"{mode}: grafica {stop}"
    if mode == "night":
        assert contrast(palette["field_line"], palette["field"]) >= AA_GRAPHIC
        assert contrast(palette["field_line"], palette["surface_2"]) >= AA_GRAPHIC
        for tone in AURORA_TONES.values():
            assert contrast(tone["night_line"], palette["surface"]) >= AA_GRAPHIC
    else:
        assert contrast(palette["field_line"], palette["field"]) >= AA_GRAPHIC
        assert contrast(palette["field_line"], palette["surface_2"]) >= AA_GRAPHIC
        for tone in AURORA_TONES.values():
            assert contrast(tone["day_line"], palette["surface"]) >= AA_GRAPHIC


def test_aurora_css_is_static():
    """Niente animazioni, niente sfocature, niente movimenti: gradienti fissi."""
    assert "@keyframes" not in AURORA_CSS
    # Le uniche dichiarazioni di animazione ammesse sono "none": spengono
    # pulse, shimmer e ripple che arrivano dal tema precedente.
    animations = re.findall(r"\banimation(?:-[a-z-]+)?\s*:\s*([^;}]+)", AURORA_CSS)
    assert animations, "atteso almeno un animation:none"
    assert set(animations) == {"none"}
    assert "infinite" not in AURORA_CSS
    assert "backdrop-filter:blur" not in AURORA_CSS
    assert "backdrop-filter:var(" not in AURORA_CSS
    assert "backdrop-filter:none" in AURORA_CSS
    for moving in ("translateY", "scale(", "rotate(", "brightness("):
        assert moving not in AURORA_CSS


def test_aurora_css_scopes_kpi_vehicle_card_missions_and_mobile_grid():
    """La veste copre KPI, scheda mezzo, missioni e la griglia compatta a 390 px."""
    for selector in (
        'html[data-skin="aurora"] body {',
        'html[data-skin="aurora"] body.dark {',
        'html[data-skin="aurora"] .kpi.glass-card[data-tone]',
        'html[data-skin="aurora"] .kpi.glass-card:not([data-tone])',
        'html[data-skin="aurora"] #vehicle-card.map-glass',
        'html[data-skin="aurora"] #tab-missions .panel',
        'html[data-skin="aurora"] #tab-missions .mission-badge',
        'html[data-skin="aurora"] #tab-missions .mission-stop-actions button.active',
        # Giro 2: shell e pannelli di tutte le schede.
        'html[data-skin="aurora"] .topbar {',
        'html[data-skin="aurora"] .sidebar {',
        'html[data-skin="aurora"] .dock {',
        'html[data-skin="aurora"] .panel,',
        'html[data-skin="aurora"] .glass-panel,',
        'html[data-skin="aurora"] tbody tr:hover {',
        'html[data-skin="aurora"] .badge.warn {',
        'html[data-skin="aurora"] .chip.live {',
        'html[data-skin="aurora"] .modal-card,',
        'html[data-skin="aurora"] .side-results {',
        'html[data-skin="aurora"] .sidebar > * { flex:0 0 auto; }',
        'html[data-skin="aurora"] .glass-upload-wrapper {',
        'html[data-skin="aurora"] .switch input:checked + .slider',
        # Giro 3: finestre, palette comandi, toast, popup della mappa.
        'html[data-skin="aurora"] .modal,',
        'html[data-skin="aurora"] .command-palette {',
        'html[data-skin="aurora"] .command-head input {',
        'html[data-skin="aurora"] .command-item:hover,',
        'html[data-skin="aurora"] .toast-item.success .toast-icon {',
        'html[data-skin="aurora"] .leaflet-popup-content-wrapper,',
        'html[data-skin="aurora"] .leaflet-control-attribution {',
        'html[data-skin="aurora"] body.dark .map-shell,',
        'html[data-skin="aurora"] body.dark #map,',
        'html[data-skin="aurora"] body.dark .leaflet-container {',
    ):
        assert selector in AURORA_CSS
    assert _aurora_gradient("fill", "120deg") in AURORA_CSS
    assert _aurora_gradient("vivid", "90deg") in AURORA_CSS
    assert "@media (max-width:640px)" in AURORA_CSS
    mobile = AURORA_CSS.split("@media (max-width:640px)", 1)[1]
    assert "grid-template-columns:repeat(2, minmax(0, 1fr))" in mobile
    assert "min-height:126px" in mobile


def test_map_attribution_and_palette_hints_are_never_cut():
    """Attribuzione e zoom non finiscono sotto la scheda mezzo e la palette
    mobile mostra tutte le scorciatoie, compresa «Invio apri»."""
    assert not re.search(r"\.command-foot\s+span:nth-child\(2\)", DASHBOARD_CSS)
    assert ".command-foot { gap:6px 10px; padding:8px 12px; font-size:9.5px; flex-wrap:wrap; }" in DASHBOARD_CSS
    assert ".map-shell .leaflet-top.leaflet-left { top:18px; left:16px; }" in DASHBOARD_CSS
    assert ".map-shell .leaflet-top.leaflet-left .leaflet-control-zoom.leaflet-bar {" in DASHBOARD_CSS
    assert "display:flex; margin:8px 0 0 0; border-radius:12px;" in DASHBOARD_CSS
    settings = replace(
        Settings.from_env(),
        db_path="/tmp/devicehub-aurora-test.db",
        environment="demo",
    )
    store = TelemetryStore(settings.db_path)
    page = TestClient(create_app(settings, store)).get("/").text
    assert "function syncMapControlsPosition()" in page
    assert "mapIsNarrow() ? 'bottomright' : 'topleft'" in page
    assert "mapZoomControl.setPosition(position)" in page


def test_aurora_css_has_no_duplicate_dark_variants():
    """La veste non ripete lo stesso selettore in versione chiara e scura."""
    section = AURORA_CSS.split('/* ===== Veste "Aurora"', 1)[1]
    assert "body:not(.dark)" not in section
    for block in re.findall(r"([^{}]+)\{", section):
        cleaned = re.sub(r"/\*.*?\*/", "", block, flags=re.S)
        selectors = [re.sub(r"\s+", " ", s.strip()) for s in cleaned.split(",")]
        selectors = [s for s in selectors if s.startswith('html[data-skin="aurora"]')]
        for selector in selectors:
            if selector.startswith('html[data-skin="aurora"] body.dark '):
                plain = 'html[data-skin="aurora"] ' + selector.split("body.dark ", 1)[1]
                assert plain not in selectors, selector


def test_aurora_skin_is_default_and_classic_link_is_gone():
    """La dashboard parte in Aurora; ?skin=default non riporta al tema classico."""
    settings = replace(
        Settings.from_env(),
        db_path="/tmp/devicehub-aurora-test.db",
        environment="demo",
    )
    store = TelemetryStore(settings.db_path)
    client = TestClient(create_app(settings, store))

    page = client.get("/").text

    assert '<html lang="it" data-skin="aurora">' in page  # predefinito nel markup
    assert "document.documentElement.setAttribute('data-skin','aurora')" in page
    assert "localStorage.getItem('dh_theme')==='dark'" in page  # toggle esistente resta
    # Nessun riferimento al tema classico o a una scelta salvata di skin:
    # la vecchia chiave viene solo ripulita, mai letta ne' scritta.
    assert "localStorage.getItem('dh_skin')" not in page
    assert "setItem('dh_skin'" not in page
    assert "removeItem('dh_skin')" in page
    assert "skin=default" not in page
    assert "dhSkin" not in page
    # I vecchi link con ?skin=... vengono ripuliti e restano su Aurora.
    assert "URLSearchParams(location.search).has('skin')" in page
    assert "searchParams.delete('skin')" in page
    legacy = client.get("/?skin=default").text
    assert legacy == page
    assert '<html lang="it" data-skin="aurora">' in legacy
    assert "skin=default" not in legacy
