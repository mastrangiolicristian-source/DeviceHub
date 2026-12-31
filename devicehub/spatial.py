"""Presentazione spaziale opzionale della dashboard.

Livello di sola presentazione: riusa mappa, marker, scheda mezzo, replay,
allarmi SOC e azioni gia' presenti nella dashboard. La vista classica resta
il comportamento predefinito e la scelta non viene salvata.
"""

from __future__ import annotations

SPATIAL_CSS = """
  /* ===== Vista spaziale: livello di presentazione opzionale ===== */
  .spatial-bar, .spatial-rail, #spatial-soc { display: none; }
  .view-toggle { white-space: nowrap; }
  .view-toggle svg { width: 16px; height: 16px; display: block; }
  .view-toggle-label { line-height: 1; }
  .side-view-nav { margin-top: 2px; }

  html[data-skin="aurora"] body.spatial-mode {
    background: var(--au-bg);
  }
  html[data-skin="aurora"] body.spatial-mode main {
    margin: 14px auto 0; padding: 0; max-width: none;
  }
  html[data-skin="aurora"] body.spatial-mode #tab-map.active {
    display: grid;
    grid-template-columns: 106px minmax(0, 1fr) 340px;
    grid-template-rows: auto minmax(0, 1fr) auto;
    gap: 16px 18px;
    padding: 0 18px 18px;
    max-width: none;
  }
  html[data-skin="aurora"] body.spatial-mode #tab-map.active.spatial-no-soc,
  html[data-skin="aurora"] body.spatial-mode.spatial-no-soc #tab-map.active {
    grid-template-columns: 106px minmax(0, 1fr);
  }
  html[data-skin="aurora"] body.spatial-mode #tab-map > .spatial-bar {
    grid-column: 1 / -1; grid-row: 1;
    display: flex; align-items: center; justify-content: space-between;
    flex-wrap: wrap; gap: 10px 16px;
    padding: 12px 16px; border-radius: 22px;
    background: var(--au-surface);
    border: 1px solid var(--au-line);
    box-shadow: var(--au-shadow);
    color: var(--au-text);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-bar-title {
    display: flex; flex-direction: column; gap: 2px; min-width: 0;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-kicker {
    font-size: 10.5px; font-weight: 800; letter-spacing: .12em;
    text-transform: uppercase; color: var(--au-muted);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-bar-title strong {
    font-size: 17px; line-height: 1.2; letter-spacing: -.02em;
    color: var(--au-text);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-bar-actions {
    display: flex; align-items: center; flex-wrap: wrap; gap: 8px;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-action {
    display: inline-flex; align-items: center; justify-content: center; gap: 8px;
    min-height: 44px; padding: 9px 16px; border-radius: 999px;
    font: inherit; font-size: 13px; font-weight: 800; cursor: pointer;
    border: 1px solid var(--au-line);
    background: var(--au-control); color: var(--au-text);
    box-shadow: none;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-action:hover {
    background: var(--au-control-hover); color: var(--au-text);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-action svg {
    width: 16px; height: 16px; display: block; flex: 0 0 auto;
  }
  html[data-skin="aurora"] body.spatial-mode #tab-map > .spatial-rail {
    grid-column: 1; grid-row: 2;
    display: flex; flex-direction: column; align-items: center; gap: 8px;
    align-self: start; position: sticky; top: 86px;
    padding: 12px 6px; border-radius: 26px;
    background: var(--au-surface);
    border: 1px solid var(--au-line);
    box-shadow: var(--au-shadow);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-orb {
    width: 100%; display: flex; flex-direction: column; align-items: center; gap: 5px;
    padding: 5px 2px; border: 0; border-radius: 18px;
    background: transparent; color: var(--au-text);
    font: inherit; font-size: 10px; font-weight: 750; line-height: 1.15;
    text-align: center; cursor: pointer;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-orb[hidden] { display: none; }
  html[data-skin="aurora"] body.spatial-mode .spatial-orb .orb {
    width: 46px; height: 46px; border-radius: 50%;
    display: grid; place-items: center; flex: 0 0 46px;
    background: var(--au-surface-2); color: var(--au-text);
    border: 1px solid var(--au-line);
    box-shadow: var(--au-shadow);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-orb svg {
    width: 21px; height: 21px; display: block;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-orb:hover .orb,
  html[data-skin="aurora"] body.spatial-mode .spatial-orb:focus-visible .orb {
    background: var(--au-control-hover); border-color: var(--au-accent-line);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-orb[aria-current="page"] .orb {
    background: var(--au-control); color: var(--au-accent);
    border-color: var(--au-accent);
    box-shadow: 0 0 0 3px var(--au-accent-soft), var(--au-shadow-lift);
  }
  html[data-skin="aurora"] body.spatial-mode #tab-map > .map-shell {
    grid-column: 2; grid-row: 2;
    width: auto; margin: 0;
    height: calc(100vh - 368px); min-height: 500px;
    border-radius: 30px;
    background: var(--au-surface-2);
    border: 1px solid var(--au-line);
    box-shadow: 0 28px 64px -28px rgba(16,24,40,.34), var(--au-shadow-lift);
  }
  html[data-skin="aurora"] body.spatial-mode #map,
  html[data-skin="aurora"] body.spatial-mode .leaflet-container {
    border-radius: 28px;
  }
  html[data-skin="aurora"] body.spatial-mode #tab-map.spatial-no-soc .map-shell {
    grid-column: 2;
  }
  html[data-skin="aurora"] body.spatial-mode #tab-map > #spatial-soc {
    grid-column: 3; grid-row: 2;
    display: flex; flex-direction: column; gap: 12px;
    align-self: start; max-height: calc(100vh - 320px);
    overflow: hidden; padding: 16px 16px 14px; border-radius: 26px;
    background: var(--au-surface); color: var(--au-text);
    border: 1px solid var(--au-line);
    box-shadow: var(--au-shadow-lift);
  }
  html[data-skin="aurora"] body.spatial-mode #spatial-soc[hidden] { display: none !important; }
  html[data-skin="aurora"] body.spatial-mode #tab-map.spatial-no-soc > #spatial-soc {
    display: none !important;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-head {
    display: flex; align-items: flex-start; justify-content: space-between;
    gap: 10px;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-head h2 {
    margin: 2px 0 0; font-size: 18px; line-height: 1.2;
    letter-spacing: -.02em; color: var(--au-text);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-live {
    display: inline-flex; align-items: center; gap: 6px; flex: 0 0 auto;
    padding: 4px 9px; border-radius: 999px;
    background: var(--au-surface-2); border: 1px solid var(--au-line);
    font-size: 10px; font-weight: 800; letter-spacing: .06em;
    text-transform: uppercase; color: var(--au-muted); white-space: nowrap;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-dot {
    width: 8px; height: 8px; border-radius: 50%; flex: 0 0 auto;
    background: var(--au-bad);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-summary {
    display: flex; align-items: baseline; gap: 8px;
    padding: 12px 14px; border-radius: 16px;
    background: var(--au-surface-2); border: 1px solid var(--au-line-soft);
    font-size: 12px; font-weight: 700; color: var(--au-muted);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-summary strong {
    font-size: 28px; line-height: 1; letter-spacing: -.03em; color: var(--au-text);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-summary.bad strong { color: var(--au-bad); }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-list {
    display: flex; flex-direction: column; gap: 10px;
    flex: 1 1 auto; min-height: 0; overflow-y: auto; overflow-x: hidden;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-head,
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-summary,
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-empty,
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-open,
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-note {
    flex: 0 0 auto;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-card {
    padding: 12px; border-radius: 16px;
    background: var(--au-surface-2);
    border: 1px solid var(--au-line-soft);
    border-left: 4px solid var(--au-line);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-card.critical {
    border-left-color: var(--au-bad);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-top {
    display: flex; align-items: center; justify-content: space-between;
    gap: 8px; margin-bottom: 5px;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-plate {
    font-size: 13px; font-weight: 800; color: var(--au-text);
    overflow-wrap: anywhere;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-kind {
    font-size: 12.5px; font-weight: 750; color: var(--au-text);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-detail {
    margin-top: 2px; font-size: 11.5px; line-height: 1.45; color: var(--au-muted);
    overflow-wrap: anywhere;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-foot {
    display: flex; align-items: center; justify-content: space-between;
    flex-wrap: wrap; gap: 8px; margin-top: 9px;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-time {
    font-size: 10.5px; font-weight: 700; color: var(--au-muted);
    font-variant-numeric: tabular-nums;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-ack,
  html[data-skin="aurora"] body.spatial-mode .spatial-more,
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-open {
    min-height: 36px; padding: 6px 12px; border-radius: 10px;
    border: 1px solid var(--au-line); background: var(--au-control);
    color: var(--au-accent); font: inherit; font-size: 11.5px;
    font-weight: 800; cursor: pointer;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-ack:hover,
  html[data-skin="aurora"] body.spatial-mode .spatial-more:hover,
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-open:hover {
    background: var(--au-control-hover);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-open { align-self: flex-start; }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-empty {
    padding: 12px 14px; border-radius: 14px;
    background: var(--au-surface-2); border: 1px solid var(--au-line-soft);
    font-size: 12.5px; color: var(--au-muted);
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-note {
    margin: 0; font-size: 11px; line-height: 1.5; color: var(--au-muted);
  }
  html[data-skin="aurora"] body.spatial-mode #tab-map > .map-under {
    grid-column: 2 / -1; grid-row: 3;
    max-width: none; width: auto; margin: 0; padding: 0;
  }
  html[data-skin="aurora"] body.spatial-mode #tab-map.spatial-no-soc > .map-under {
    grid-column: 2;
  }
  html[data-skin="aurora"] body.spatial-mode #vehicle-card.map-glass {
    right: 16px; bottom: 134px; width: 320px; padding: 12px 14px 14px;
    max-height: calc(100% - 150px);
    background: var(--au-surface) !important;
    backdrop-filter: none !important; -webkit-backdrop-filter: none !important;
    border-radius: 26px;
    box-shadow: 0 26px 60px -20px rgba(16,24,40,.34), var(--au-shadow-lift);
  }
  html[data-skin="aurora"] body.spatial-mode .map-telemetry {
    border-radius: 22px;
    box-shadow: 0 22px 50px -20px rgba(16,24,40,.30), var(--au-shadow);
  }
  /* Il nome del mezzo nella barra inferiore non si schiaccia a una sigla:
     spazio minimo garantito e ritorno a capo per targhe lunghe. */
  html[data-skin="aurora"] body.spatial-mode .map-telemetry .mt-vehicle {
    flex: 0 1 230px; min-width: 132px;
  }
  html[data-skin="aurora"] body.spatial-mode .map-telemetry .mt-ident strong,
  html[data-skin="aurora"] body.spatial-mode .map-telemetry .mt-ident span {
    white-space: normal; overflow: visible; text-overflow: clip;
    overflow-wrap: anywhere; line-height: 1.2;
  }
  /* Scheda mezzo compatta in spaziale: tutte le azioni restano visibili
     sopra la barra telemetria, senza tagliare l'ultima riga di pulsanti. */
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-grid,
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-ops {
    gap: 6px; margin-top: 8px;
  }
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-grid div,
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-ops div {
    padding: 6px 8px;
  }
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-address {
    margin-top: 6px; padding: 7px 9px;
  }
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-actions {
    margin-top: 6px; gap: 6px;
  }
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-actions button {
    min-height: 34px; padding: 5px 8px;
  }
  /* La scheda mezzo lascia libera la barra telemetria e i suoi pulsanti. */
  html[data-skin="aurora"] body.spatial-mode .playback-panel {
    bottom: 22px; width: min(760px, calc(100% - 72px));
    border-radius: 26px;
    box-shadow: 0 30px 70px -22px rgba(16,24,40,.42), 0 12px 30px rgba(16,24,40,.16);
  }
  html[data-skin="aurora"] body.spatial-mode .map-controls {
    border-radius: 22px; max-width: calc(100% - 32px);
    padding: 8px 10px; gap: 8px;
    box-shadow: 0 22px 50px -24px rgba(16,24,40,.30), var(--au-shadow);
  }
  /* La nota tecnica lunga creava una riga vuota nella barra: in spaziale
     resta solo la riga compatta dei comandi. */
  html[data-skin="aurora"] body.spatial-mode .map-controls #map-note { display:none; }
  /* La mappa resta centrale: la lista dispositivi classica lascia spazio ai
     marker cliccabili; la lista completa resta nella scheda Flotta e in classica. */
  html[data-skin="aurora"] body.spatial-mode .device-sidebar {
    display: none;
  }

  @media (min-width: 1001px) {
    /* Su desktop la telemetria ha due righe: mezzo e ricerca con contatore
       sopra, filtri sotto. Ogni controllo resta intero, senza sovrapporsi. */
    html[data-skin="aurora"] body.spatial-mode .map-telemetry {
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(220px, 280px);
      grid-template-areas: "main search" "filters filters";
      align-items: center; gap: 8px 12px; padding: 10px 14px;
    }
    html[data-skin="aurora"] body.spatial-mode .map-telemetry .mt-main {
      grid-area: main; min-width: 0;
    }
    html[data-skin="aurora"] body.spatial-mode .map-telemetry .mt-search {
      grid-area: search; width: 100%; min-width: 0; padding: 5px 10px;
    }
    html[data-skin="aurora"] body.spatial-mode .map-telemetry .mt-search input {
      flex: 1 1 auto; width: auto; min-width: 0;
    }
    html[data-skin="aurora"] body.spatial-mode .map-telemetry .map-count {
      flex: 0 0 auto;
    }
    html[data-skin="aurora"] body.spatial-mode .map-telemetry .mt-filters {
      grid-area: filters; flex-wrap: wrap; overflow: visible;
    }
    html[data-skin="aurora"] body.spatial-mode .map-search-results {
      left: auto; right: 14px; width: min(320px, calc(100% - 28px));
    }
  }
  @media (max-width: 1000px) {
    /* La topbar resta l'unico comando di uscita, con etichetta visibile. */
    .view-toggle { width: auto; min-width: 44px; height: 44px; min-height: 44px; padding: 0 12px !important; gap: 6px; }
    .view-toggle-label { display: inline; }
    html[data-skin="aurora"] body.spatial-mode #tab-map.active,
    html[data-skin="aurora"] body.spatial-mode #tab-map.active.spatial-no-soc {
      display: flex; flex-direction: column; gap: 10px;
      padding: 0 10px 100px;
    }
    html[data-skin="aurora"] body.spatial-mode #tab-map > .spatial-bar {
      order: 1; width: 100%; padding: 8px 12px; border-radius: 16px;
      gap: 8px; align-items: center; flex-wrap: nowrap;
    }
    html[data-skin="aurora"] body.spatial-mode .spatial-kicker { display: none; }
    html[data-skin="aurora"] body.spatial-mode .spatial-bar-title { flex: 1 1 auto; }
    html[data-skin="aurora"] body.spatial-mode .spatial-bar-title strong { font-size: 14px; line-height: 1.25; }
    html[data-skin="aurora"] body.spatial-mode .spatial-bar-actions { width: auto; margin-left: auto; }
    html[data-skin="aurora"] body.spatial-mode .spatial-action { flex: 0 0 auto; padding: 7px 12px; }
    /* La mappa viene prima della rail: il contenuto principale arriva subito. */
    html[data-skin="aurora"] body.spatial-mode #tab-map > .map-shell {
      order: 2; width: 100%; grid-column: auto; grid-row: auto;
      height: 440px !important; min-height: 440px;
      border-radius: 24px;
    }
    html[data-skin="aurora"] body.spatial-mode #tab-map > .spatial-rail {
      order: 3; width: 100%; grid-column: auto; grid-row: auto;
      position: static; flex-direction: row; align-items: stretch;
      gap: 8px; padding: 8px; border-radius: 18px;
      overflow-x: auto; overflow-y: hidden;
      scrollbar-width: none; -webkit-overflow-scrolling: touch;
      scroll-snap-type: x proximity;
      -webkit-mask-image: linear-gradient(to right, #000 calc(100% - 30px), transparent);
      mask-image: linear-gradient(to right, #000 calc(100% - 30px), transparent);
    }
    html[data-skin="aurora"] body.spatial-mode .spatial-rail::-webkit-scrollbar { display: none; }
    html[data-skin="aurora"] body.spatial-mode .spatial-orb {
      flex: 0 0 70px; min-height: 66px; padding: 4px 2px;
      font-size: 10px; line-height: 1.15; gap: 4px; scroll-snap-align: start;
    }
    html[data-skin="aurora"] body.spatial-mode .spatial-orb .orb {
      width: 38px; height: 38px; flex: 0 0 38px;
    }
    html[data-skin="aurora"] body.spatial-mode .spatial-orb svg { width: 18px; height: 18px; }
    html[data-skin="aurora"] body.spatial-mode #tab-map > #spatial-soc {
      order: 4; width: 100%; grid-column: auto; grid-row: auto;
      max-height: none; overflow: visible; border-radius: 22px;
      padding: 14px;
    }
    html[data-skin="aurora"] body.spatial-mode .spatial-soc-list {
      flex: none; overflow: visible;
    }
    html[data-skin="aurora"] body.spatial-mode .map-telemetry .mt-search input {
      flex: 1 1 auto; width: auto; min-width: 0;
    }
    html[data-skin="aurora"] body.spatial-mode .map-telemetry .map-count {
      flex: 0 0 auto;
    }
    html[data-skin="aurora"] body.spatial-mode #tab-map > .map-under {
      order: 5; width: 100%; grid-column: auto; grid-row: auto;
      padding: 0;
    }
    html[data-skin="aurora"] body.spatial-mode .spatial-ack,
    html[data-skin="aurora"] body.spatial-mode .spatial-more,
    html[data-skin="aurora"] body.spatial-mode .spatial-soc-open {
      min-height: 44px; font-size: 12.5px;
    }
    html[data-skin="aurora"] body.spatial-mode .spatial-alert-card { padding: 14px; }
    html[data-skin="aurora"] body.spatial-mode .spatial-alert-kind { font-size: 14px; }
    html[data-skin="aurora"] body.spatial-mode .spatial-alert-detail { font-size: 13px; }
    html[data-skin="aurora"] body.spatial-mode .spatial-alert-plate { font-size: 14.5px; }
    html[data-skin="aurora"] body.spatial-mode .spatial-alert-time { font-size: 12px; }
    html[data-skin="aurora"] body.spatial-mode .playback-panel {
      left: 12px; right: 12px; bottom: 12px; width: auto;
      transform: none; border-radius: 20px;
    }
    html[data-skin="aurora"] body.spatial-mode #vehicle-card.map-glass {
      left: 12px; right: 12px; bottom: 164px; width: auto;
      max-height: calc(100% - 172px); padding: 12px 14px;
      border-radius: 22px;
    }
  }
  @media (max-width: 640px) {
    html[data-skin="aurora"] body.spatial-mode #tab-map > .map-shell {
      height: 460px !important; min-height: 460px;
    }
    html[data-skin="aurora"] body.spatial-mode #vehicle-card.map-glass {
      left: 8px; right: 8px; bottom: 148px; padding: 10px 12px;
      max-height: calc(100% - 156px); border-radius: 18px;
    }
    /* Su telefono la scheda aperta resta compatta: etichette e valori su una
       riga, azioni basse e tutte visibili sopra la barra telemetria. */
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-head { min-height: 34px; }
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-plate { font-size: 19px; }
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-grid,
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-ops {
      grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 4px; margin-top: 6px;
    }
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-grid div,
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-ops div {
      padding: 5px 6px;
    }
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-grid span,
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-ops span {
      font-size: 8.5px; line-height: 1.15; letter-spacing: .04em;
      white-space: nowrap; overflow: visible; text-overflow: clip;
    }
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-grid strong,
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-ops strong {
      margin-top: 1px; font-size: 11px; line-height: 1.2;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-actions { margin-top: 4px; }
    html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-actions button {
      min-height: 32px; padding: 4px 8px; font-size: 10px;
    }
    html[data-skin="aurora"] body.spatial-mode .spatial-soc-summary strong { font-size: 24px; }
    /* Filtri rapidi compatti: tutte e quattro le etichette restano intere. */
    html[data-skin="aurora"] body.spatial-mode .map-telemetry .mt-filters {
      gap: 4px; overflow: visible;
    }
    html[data-skin="aurora"] body.spatial-mode .map-telemetry .mt-chip {
      min-height: 28px; padding: 3px 7px; font-size: 9px; gap: 4px;
    }
    html[data-skin="aurora"] body.spatial-mode .map-telemetry .mt-chip-count {
      min-width: 16px; padding: 0 4px; font-size: 8.5px;
    }
  }
  @media (prefers-reduced-motion: reduce) {
    html[data-skin="aurora"] body.spatial-mode *,
    html[data-skin="aurora"] body.spatial-mode *::before,
    html[data-skin="aurora"] body.spatial-mode *::after {
      animation: none !important; transition: none !important; scroll-behavior: auto !important;
    }
  }
  @media (prefers-reduced-transparency: reduce) {
    html[data-skin="aurora"] body.spatial-mode .spatial-bar,
    html[data-skin="aurora"] body.spatial-mode .spatial-rail,
    html[data-skin="aurora"] body.spatial-mode #spatial-soc,
    html[data-skin="aurora"] body.spatial-mode #vehicle-card,
    html[data-skin="aurora"] body.spatial-mode .playback-panel,
    html[data-skin="aurora"] body.spatial-mode .map-telemetry,
    html[data-skin="aurora"] body.spatial-mode .device-sidebar,
    html[data-skin="aurora"] body.spatial-mode .map-controls {
      backdrop-filter: none !important; -webkit-backdrop-filter: none !important;
      background-color: var(--au-surface) !important;
    }
  }
"""

SPATIAL_BAR = """
    <div class="spatial-bar" id="spatial-bar">
      <div class="spatial-bar-title">
        <span class="spatial-kicker">Centrale operativa · Vista spaziale</span>
        <strong>Mappa, allarmi e mezzo selezionato</strong>
      </div>
      <div class="spatial-bar-actions">
        <button type="button" class="spatial-action" onclick="spatialReplay()">
          <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M8 5v14l11-7z"/></svg>
          Replay
        </button>
      </div>
    </div>
"""

SPATIAL_RAIL = """
    <nav class="spatial-rail" id="spatial-rail" aria-label="Navigazione vista spaziale">
      <button type="button" class="spatial-orb" data-spatial-tab="tab-dashboard" onclick="spatialOpen('tab-dashboard')">
        <span class="orb" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg></span>
        <span>Dashboard</span>
      </button>
      <button type="button" class="spatial-orb" data-spatial-tab="tab-map" aria-current="page" onclick="spatialOpen('tab-map')">
        <span class="orb" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-5.4 7-11a7 7 0 1 0-14 0c0 5.6 7 11 7 11Z"/><circle cx="12" cy="10" r="2.4"/></svg></span>
        <span>Mappa</span>
      </button>
      <button type="button" class="spatial-orb" data-spatial-tab="tab-fleet" onclick="spatialOpen('tab-fleet')">
        <span class="orb" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7h11v9H3zM14 10h4l3 3v3h-7z"/><circle cx="7" cy="18" r="2"/><circle cx="18" cy="18" r="2"/></svg></span>
        <span>Flotta</span>
      </button>
      <button type="button" class="spatial-orb" data-spatial-tab="tab-soc" onclick="spatialOpen('tab-soc')">
        <span class="orb" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l9 16H3z"/><path d="M12 9v5"/><circle cx="12" cy="17" r="1"/></svg></span>
        <span>SOC</span>
      </button>
      <button type="button" class="spatial-orb" data-spatial-tab="tab-maintenance" onclick="spatialOpen('tab-maintenance')">
        <span class="orb" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 6.5a4 4 0 0 0 5 5L11 20l-4 1 1-4z"/><path d="M14.5 6.5l2-2a4 4 0 0 1 3 3l-2 2"/></svg></span>
        <span>Manutenzione</span>
      </button>
      <button type="button" class="spatial-orb" data-spatial-tab="tab-missions" onclick="spatialOpen('tab-missions')">
        <span class="orb" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h5a3 3 0 0 0 3-3V9M4 12h4"/></svg></span>
        <span>Missioni</span>
      </button>
      <button type="button" class="spatial-orb" data-spatial-tab="tab-esg" onclick="spatialOpen('tab-esg')">
        <span class="orb" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/></svg></span>
        <span>Report</span>
      </button>
    </nav>
"""

SPATIAL_SOC = """
      <aside class="spatial-window" id="spatial-soc" aria-label="Centro allarmi SOC">
        <div class="spatial-soc-head">
          <div>
            <span class="spatial-kicker">Centro allarmi</span>
            <h2>Centro allarmi SOC</h2>
          </div>
          <span class="spatial-soc-live"><span class="spatial-soc-dot" aria-hidden="true"></span>In diretta</span>
        </div>
        <div class="spatial-soc-summary" id="spatial-soc-summary">
          <strong id="spatial-soc-count">0</strong><span>allarmi aperti</span>
        </div>
        <div class="spatial-soc-list" id="spatial-soc-list"></div>
        <div class="spatial-soc-empty" id="spatial-soc-empty">Nessun allarme aperto.</div>
        <button type="button" class="spatial-soc-open" onclick="spatialOpen('tab-soc')">Apri centro allarmi e audit</button>
        <p class="spatial-soc-note">Dati live dal centro allarmi. La presa in carico registra l’operatore e finisce nel registro delle azioni.</p>
      </aside>
"""

SPATIAL_JS = r"""
// ===== Vista spaziale: presentazione alternativa, classica predefinita =====
// Nessuna nuova persistenza: a ogni caricamento si parte dalla vista classica.
function spatialModeActive() {
  return document.body.classList.contains('spatial-mode');
}

function syncSpatialUi() {
  const active = spatialModeActive();
  const toggle = document.getElementById('view-toggle');
  if (toggle) {
    toggle.setAttribute('aria-pressed', active ? 'true' : 'false');
    const compact = window.matchMedia && window.matchMedia('(max-width: 640px)').matches;
    const label = active ? (compact ? 'Classica' : 'Vista classica') : (compact ? 'Spaziale' : 'Vista spaziale');
    toggle.title = active ? 'Torna alla vista classica' : 'Apri la vista spaziale';
    toggle.setAttribute('aria-label', active ? 'Torna alla vista classica' : 'Apri la vista spaziale');
    const text = toggle.querySelector('.view-toggle-label');
    if (text) text.textContent = label;
  }
  const sideButton = document.getElementById('side-view-toggle');
  if (sideButton) {
    sideButton.setAttribute('aria-pressed', active ? 'true' : 'false');
    const sideLabel = document.getElementById('side-view-toggle-label');
    if (sideLabel) sideLabel.textContent = active ? 'Vista classica' : 'Vista spaziale';
    sideButton.title = active ? 'Torna alla vista classica' : 'Apri la vista spaziale';
  }
  document.querySelectorAll('[data-spatial-tab]').forEach(function (button) {
    const tabId = button.getAttribute('data-spatial-tab');
    button.hidden = tabIsHidden(tabId);
    button.setAttribute('aria-current', tabId === 'tab-map' ? 'page' : 'false');
  });
  // Scheda mezzo: in spaziale mostra la zona breve, in classica l'indirizzo completo.
  document.querySelectorAll('.vehicle-address .vd-classic-only').forEach(function (node) {
    node.hidden = active;
  });
  document.querySelectorAll('.vehicle-address .vd-spatial-only').forEach(function (node) {
    node.hidden = !active;
  });
  const socAvailable = !tabIsHidden('tab-soc');
  const socWindow = document.getElementById('spatial-soc');
  if (socWindow) socWindow.hidden = !socAvailable;
  document.body.classList.toggle('spatial-no-soc', !socAvailable);
  if (!socAvailable) {
    const list = document.getElementById('spatial-soc-list');
    if (list) list.textContent = '';
    const count = document.getElementById('spatial-soc-count');
    if (count) count.textContent = '0';
    const empty = document.getElementById('spatial-soc-empty');
    if (empty) empty.hidden = false;
  }
  if (typeof renderMapSearchResults === 'function') renderMapSearchResults();
}

function setViewMode(mode) {
  const wantsSpatial = mode === 'spatial';
  if (wantsSpatial) {
    if (tabIsHidden('tab-map')) return;
    document.body.classList.add('spatial-mode');
    const mapButton = document.querySelector('.dock [data-tab="tab-map"]') ||
      document.querySelector('.side-nav [data-tab="tab-map"]');
    showTab('tab-map', mapButton);
    syncSpatialUi();
    if (!tabIsHidden('tab-soc')) {
      loadAlerts();
    } else {
      renderSpatialSoc();
    }
    renderSpatialSoc();
    syncMapControlsPosition();
    if (map) {
      requestAnimationFrame(function () { if (map) map.invalidateSize(); });
      setTimeout(function () { if (map) map.invalidateSize(); }, 180);
    }
    ensureGoogleMap();
    return;
  }
  document.body.classList.remove('spatial-mode');
  document.body.classList.remove('spatial-no-soc');
  const mapButton = document.querySelector('.dock [data-tab="tab-map"]') ||
    document.querySelector('.side-nav [data-tab="tab-map"]');
  showTab('tab-map', mapButton);
  syncSpatialUi();
  syncMapControlsPosition();
  if (map) {
    requestAnimationFrame(function () { if (map) map.invalidateSize(); });
    setTimeout(function () { if (map) map.invalidateSize(); }, 180);
  }
}

function toggleViewMode() {
  setViewMode(spatialModeActive() ? 'classic' : 'spatial');
}

function spatialOpen(tabId) {
  if (tabId === 'tab-map' && spatialModeActive()) {
    const mapButton = document.querySelector('.dock [data-tab="tab-map"]') ||
      document.querySelector('.side-nav [data-tab="tab-map"]');
    showTab('tab-map', mapButton);
    return;
  }
  const button = document.querySelector('.dock [data-tab="' + tabId + '"]') ||
    document.querySelector('.side-nav [data-tab="' + tabId + '"]');
  const ok = showTab(tabId, button);
  if (!ok) {
    toast('Sezione non disponibile per il tuo profilo', 'bad');
  }
}

function spatialReplay() {
  if (!selectedImei) {
    toast('Seleziona un mezzo sulla mappa per il replay', 'bad');
    return;
  }
  replaySelected();
}

function renderSpatialSoc() {
  const list = document.getElementById('spatial-soc-list');
  if (!list) return;
  const empty = document.getElementById('spatial-soc-empty');
  const count = document.getElementById('spatial-soc-count');
  const summary = document.getElementById('spatial-soc-summary');
  const available = !tabIsHidden('tab-soc');
  const socWindow = document.getElementById('spatial-soc');
  if (socWindow) socWindow.hidden = !available;
  document.body.classList.toggle('spatial-no-soc', !available);
  if (!available) {
    list.textContent = '';
    if (count) count.textContent = '0';
    if (summary) summary.classList.remove('bad');
    if (empty) empty.hidden = false;
    return;
  }
  const openSoc = (Array.isArray(socAlerts) ? socAlerts : []).filter(function (alert) {
    return !alert.acknowledged_at;
  });
  const openCache = (Array.isArray(openAlertsCache) ? openAlertsCache : []).filter(function (alert) {
    return !alert.acknowledged_at;
  });
  const alerts = openSoc.length ? openSoc : openCache;
  if (count) count.textContent = alerts.length;
  if (summary) summary.classList.toggle('bad', alerts.length > 0);
  list.textContent = '';
  const visible = alerts.slice(0, 4);
  visible.forEach(function (alert) {
    const card = el('article', {
      class: 'spatial-alert-card' + (socIsCritical(alert) ? ' critical' : '')
    });
    card.appendChild(el('div', { class: 'spatial-alert-top' }, [
      el('span', { class: 'spatial-alert-plate', text: alert.plate || alert.imei || 'Mezzo' }),
      socSeverityBadge(alert)
    ]));
    card.appendChild(el('div', { class: 'spatial-alert-kind', text: alertKindLabel(alert.kind) }));
    if (alert.detail) {
      card.appendChild(el('div', { class: 'spatial-alert-detail', text: alert.detail }));
    }
    const foot = el('div', { class: 'spatial-alert-foot' });
    const stamp = String(alert.created_at || '').replace('T', ' ').slice(0, 16);
    foot.appendChild(el('span', { class: 'spatial-alert-time', text: stamp || '—' }));
    foot.appendChild(el('button', {
      type: 'button', class: 'spatial-ack', text: 'Prendi in carico',
      onclick: function () { ackAlert(alert.id); }
    }));
    card.appendChild(foot);
    list.appendChild(card);
  });
  if (alerts.length > visible.length) {
    list.appendChild(el('button', {
      type: 'button', class: 'spatial-more',
      text: 'Vedi tutti gli allarmi (' + alerts.length + ')',
      onclick: function () { spatialOpen('tab-soc'); }
    }));
  }
  if (empty) empty.hidden = alerts.length > 0;
}

syncSpatialUi();
renderSpatialSoc();
"""
