"""Regole di qualità visiva per dashboard classica, spaziale e login.

Solo presentazione: nessuna modifica a API, dati, ruoli, tenant, allarmi,
report o audit. I token semantici sono quelli del tema Aurora.
"""

from __future__ import annotations

QUALITY_CSS = """
  /* ===== Qualità visiva: gerarchia, icone, colore, spaziatura, tipografia ===== */
  html[data-skin="aurora"] .ui-ico {
    display:block; width:18px; height:18px; flex:0 0 auto;
  }
  html[data-skin="aurora"] .topbar .glass-button,
  html[data-skin="aurora"] .topbar .menu-toggle,
  html[data-skin="aurora"] .topbar .tools-toggle {
    min-width:44px; min-height:44px;
  }
  html[data-skin="aurora"] .topbar .view-toggle {
    display:inline-flex; align-items:center; gap:8px; padding:0 16px;
  }
  html[data-skin="aurora"] .topbar .view-toggle .ui-ico { width:18px; height:18px; }
  html[data-skin="aurora"] .topbar .theme-toggle,
  html[data-skin="aurora"] .topbar .tools-toggle {
    width:44px; height:44px; padding:0; align-items:center; justify-content:center;
  }
  html[data-skin="aurora"] .topbar .tools-audio {
    display:inline-flex; align-items:center; gap:8px; padding:0 12px;
  }
  html[data-skin="aurora"] .topbar .tools-audio .ui-ico { width:18px; height:18px; }
  html[data-skin="aurora"] .topbar .tools-toggle { display:inline-flex; }

  /* Disclosure progressiva: token, aggiorna, password ed esci stanno nel menu. */
  html[data-skin="aurora"] .topbar .tools-menu {
    display:none; position:absolute; top:calc(100% + 8px); right:0; z-index:950;
    width:min(320px, calc(100vw - 32px)); padding:16px;
    flex-direction:column; align-items:stretch; gap:12px;
    background:var(--au-surface); background-image:none;
    border:1px solid var(--au-line); border-radius:16px;
    box-shadow:var(--au-shadow-lift);
    backdrop-filter:blur(16px) saturate(130%);
    -webkit-backdrop-filter:blur(16px) saturate(130%);
  }
  html[data-skin="aurora"] .topbar .tools-menu.open { display:flex; }
  html[data-skin="aurora"] .topbar .tools-menu .topbar-sep { display:none; }
  html[data-skin="aurora"] .topbar .tools-menu .token-group {
    display:flex; flex-direction:row; gap:8px;
  }
  html[data-skin="aurora"] .topbar .tools-menu .token-group input {
    width:auto; flex:1 1 auto; min-width:0; min-height:44px;
    background:var(--au-surface-2); color:var(--au-text);
    border:1px solid var(--au-line); border-radius:12px;
  }
  html[data-skin="aurora"] .topbar .tools-menu .token-group button {
    width:auto; flex:0 0 auto; min-width:84px;
  }
  html[data-skin="aurora"] .topbar .tools-menu .action-group {
    display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:8px;
  }
  html[data-skin="aurora"] .topbar .tools-menu button {
    width:100%; min-height:44px; justify-content:center; padding:8px 12px;
    font-size:13px; border-radius:12px;
  }
  html[data-skin="aurora"] .topbar .tools-menu .tools-audio {
    width:100%; min-height:44px; padding:8px 12px; gap:8px;
    background:var(--au-surface-2); color:var(--au-text);
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .topbar .tools-menu .audio-label { display:inline; }
  html[data-skin="aurora"] .topbar .tools-menu .tools-theme { display:none; }
  html[data-skin="aurora"] .topbar .tools-menu .tools-theme .ui-ico { width:18px; height:18px; }
  html[data-skin="aurora"] .topbar .tools-toggle:focus-visible,
  html[data-skin="aurora"] .topbar .tools-menu button:focus-visible,
  html[data-skin="aurora"] .topbar .tools-menu input:focus-visible {
    outline:2px solid var(--au-accent); outline-offset:2px;
  }

  /* Navigazione: icone outline, target 44 px, spaziatura a 8 punti. */
  html[data-skin="aurora"] .sidebar { padding:16px; gap:8px; }
  html[data-skin="aurora"] .side-user {
    padding:12px; gap:12px; border-radius:16px;
  }
  html[data-skin="aurora"] .side-avatar {
    width:40px; height:40px; flex:0 0 40px;
    background:var(--au-surface-2); color:var(--au-text);
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .side-avatar .ui-ico { width:20px; height:20px; }
  html[data-skin="aurora"] .side-nav { gap:4px; }
  html[data-skin="aurora"] .side-nav button,
  html[data-skin="aurora"] .side-status {
    min-height:44px; padding:8px 12px; gap:12px;
    font-size:14px; line-height:1.3;
  }
  html[data-skin="aurora"] .side-nav .ico,
  html[data-skin="aurora"] .dock .ico {
    display:inline-flex; align-items:center; justify-content:center;
    width:24px; height:24px; flex:0 0 24px; font-size:0; filter:none;
  }
  html[data-skin="aurora"] .side-nav .ico .ui-ico { width:18px; height:18px; }
  html[data-skin="aurora"] .dock .ico .ui-ico { width:20px; height:20px; }
  html[data-skin="aurora"] .side-group-title {
    padding:16px 8px 4px; font-size:11px; letter-spacing:.08em;
  }
  html[data-skin="aurora"] .side-close {
    width:44px; height:44px; padding:0; align-items:center; justify-content:center;
  }
  html[data-skin="aurora"] .dock { padding:8px; gap:4px; border-radius:24px; }
  html[data-skin="aurora"] .dock button {
    min-width:64px; min-height:56px; padding:8px; gap:4px;
    font-size:12px; line-height:1.2; border-radius:16px;
  }

  /* Cruscotto: prima mappa e allarmi, poi KPI sobrie e dati secondari. */
  html[data-skin="aurora"] .dash-intro { margin-bottom:24px; }
  html[data-skin="aurora"] .dash-title {
    font-size:32px; line-height:1.15; letter-spacing:-.03em;
  }
  html[data-skin="aurora"] .dash-sub { font-size:16px; line-height:1.5; }
  html[data-skin="aurora"] .dash-kicker,
  html[data-skin="aurora"] .dash-live { font-size:12px; }
  html[data-skin="aurora"] .dash-priority {
    display:flex; align-items:center; justify-content:space-between;
    flex-wrap:wrap; gap:16px 24px; margin:0 0 24px; padding:24px;
    border-radius:24px; background:var(--au-surface);
    border:1px solid var(--au-line); box-shadow:var(--au-shadow);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .dash-priority-copy {
    display:flex; flex-direction:column; gap:4px; min-width:0; flex:1 1 280px;
  }
  html[data-skin="aurora"] .dash-priority-title {
    font-size:20px; line-height:1.25; font-weight:700; color:var(--au-text);
  }
  html[data-skin="aurora"] .dash-priority-sub {
    font-size:14px; line-height:1.5; color:var(--au-muted);
  }
  html[data-skin="aurora"] .dash-priority-actions {
    display:flex; flex-wrap:wrap; gap:8px;
  }
  html[data-skin="aurora"] .dash-priority-actions button {
    display:inline-flex; align-items:center; justify-content:center; gap:8px;
    min-height:44px; padding:12px 16px; border-radius:999px;
    font-size:14px; font-weight:700; box-shadow:none;
  }
  html[data-skin="aurora"] .dash-priority-primary {
    background:var(--au-text); color:var(--au-bg); border:1px solid var(--au-text);
  }
  html[data-skin="aurora"] .dash-priority-primary:hover {
    background:var(--au-text); color:var(--au-bg); opacity:.92;
  }
  html[data-skin="aurora"] .dash-priority-secondary {
    background:var(--au-surface); color:var(--au-text);
    border:1px solid var(--au-line);
  }
  html[data-skin="aurora"] .dash-priority-secondary[hidden] { display:none; }
  html[data-skin="aurora"] .dash-priority-secondary .count {
    padding:0 8px; border-radius:999px; background:var(--au-surface-2);
    font-size:12px; font-weight:700;
  }
  html[data-skin="aurora"] .dash-priority-actions .ui-ico { width:18px; height:18px; }
  html[data-skin="aurora"] #vehicle-card::before {
    background:var(--au-accent);
  }
  html[data-skin="aurora"] #vehicle-card .vehicle-actions button.ok,
  html[data-skin="aurora"] #vehicle-card .vehicle-actions button.ok:hover {
    background-color:var(--au-accent); background-image:none;
    color:#FFFFFF; border-color:var(--au-accent); box-shadow:none;
  }
  html[data-skin="aurora"] .kpis { gap:16px; }
  html[data-skin="aurora"] .kpi.glass-card[data-tone] {
    min-height:0; padding:24px; border-radius:24px;
    border-color:var(--au-line);
  }
  html[data-skin="aurora"] .kpi.glass-card[data-tone]::after { display:none; }
  html[data-skin="aurora"] .kpi.glass-card[data-tone]:not(.card-alert-active):hover {
    border-color:var(--au-line);
  }
  html[data-skin="aurora"] .kpi-head { margin-bottom:16px; gap:8px; }
  html[data-skin="aurora"] .kpi.glass-card[data-tone] .kpi-icon {
    width:40px; height:40px; flex:0 0 40px; border-radius:12px;
    background:var(--au-surface-2); color:var(--au-muted);
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .kpi.glass-card[data-tone] .kpi-icon svg {
    width:20px; height:20px;
  }
  html[data-skin="aurora"] .kpi.glass-card[data-kpi="online"] .kpi-icon { color:var(--au-ok); }
  html[data-skin="aurora"] .kpi.glass-card[data-kpi="pending"] .kpi-icon { color:var(--au-warn); }
  html[data-skin="aurora"] .kpi.glass-card[data-kpi="alerts"] .kpi-icon { color:var(--au-bad); }
  html[data-skin="aurora"] .kpi.glass-card[data-tone] .label {
    color:var(--au-muted) !important; font-size:12px; font-weight:600;
    letter-spacing:.02em; text-transform:none;
  }
  html[data-skin="aurora"] .kpi.glass-card[data-tone] .value {
    font-size:32px; line-height:1.1; letter-spacing:-.03em;
    margin:8px 0 0; font-weight:700;
  }
  html[data-skin="aurora"] .kpi.glass-card[data-tone] .kpi-tag {
    font-size:11px; font-weight:600; letter-spacing:0; text-transform:none;
    padding:4px 8px;
  }
  html[data-skin="aurora"] .kpi-spark,
  html[data-skin="aurora"] .kpi-meter { display:none !important; }
  html[data-skin="aurora"] .kpis .kpi[data-kpi="alerts"] { order:-1; }
  html[data-skin="aurora"] .kpi.glass-card[data-tone="crimson"].card-alert-active {
    border-color:var(--au-bad);
    box-shadow:0 0 0 1px var(--au-bad), var(--au-shadow);
  }
  html[data-skin="aurora"] .kpi.glass-card[data-tone="crimson"].card-alert-active .kpi-icon {
    background:var(--au-surface-2); color:var(--au-bad); border-color:var(--au-bad);
  }

  /* Ricerca mezzo nella vista spaziale: risultati sopra la barra telemetria. */
  html[data-skin="aurora"] .mt-search:focus-within {
    outline:2px solid var(--au-accent); outline-offset:2px;
  }
  html[data-skin="aurora"] body:not(.spatial-mode) .map-search-results { display:none !important; }
  html[data-skin="aurora"] body.spatial-mode .map-search-results {
    position:absolute; left:0; bottom:calc(100% + 8px); z-index:20;
    width:min(320px, calc(100vw - 48px)); max-height:264px; overflow:auto;
    display:flex; flex-direction:column; gap:4px; padding:8px;
    background:var(--au-surface); color:var(--au-text);
    border:1px solid var(--au-line); border-radius:16px;
    box-shadow:var(--au-shadow-lift);
    backdrop-filter:blur(16px) saturate(130%);
    -webkit-backdrop-filter:blur(16px) saturate(130%);
  }
  html[data-skin="aurora"] .map-search-results[hidden] { display:none !important; }
  html[data-skin="aurora"] .map-search-option {
    display:flex; flex-direction:column; align-items:flex-start; gap:2px;
    width:100%; min-height:44px; padding:8px 12px; text-align:left;
    background:transparent; color:var(--au-text); border:1px solid transparent;
    border-radius:12px; box-shadow:none; font-size:13px; font-weight:600;
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .map-search-option small { font-size:12px; font-weight:400; color:var(--au-muted); }
  html[data-skin="aurora"] .map-search-option.active,
  html[data-skin="aurora"] .map-search-option:hover {
    background:var(--au-surface-2); border-color:var(--au-line); transform:none;
  }
  html[data-skin="aurora"] .map-search-option:focus-visible {
    outline:2px solid var(--au-accent); outline-offset:2px;
  }
  html[data-skin="aurora"] .map-search-empty {
    padding:12px; font-size:12px; color:var(--au-muted);
  }

  /* Marker GPS: anello di focus visibile e selezione da tastiera. */
  html[data-skin="aurora"] .gps-marker-host:focus { outline:none; }
  html[data-skin="aurora"] .gps-marker-host:focus-visible .gps-marker {
    box-shadow:0 0 0 3px var(--au-accent), 0 0 0 6px var(--au-surface), var(--au-shadow-lift);
  }

  /* Vista spaziale: stessa scala tipografica e target touch da 44 px. */
  html[data-skin="aurora"] body.spatial-mode .spatial-bar { padding:16px; gap:12px 16px; }
  html[data-skin="aurora"] body.spatial-mode .spatial-action {
    min-height:44px; padding:8px 16px; font-size:13px;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-kicker { font-size:11px; letter-spacing:.08em; }
  html[data-skin="aurora"] body.spatial-mode .spatial-bar-title strong { font-size:18px; }
  html[data-skin="aurora"] body.spatial-mode .spatial-orb { font-size:11px; gap:4px; }
  html[data-skin="aurora"] body.spatial-mode .spatial-orb .orb {
    width:48px; height:48px; flex:0 0 48px;
  }
  html[data-skin="aurora"] body.spatial-mode #tab-map > #spatial-soc {
    gap:16px; padding:16px;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-card { padding:16px; }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-kind { font-size:14px; }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-detail { font-size:13px; line-height:1.45; }
  html[data-skin="aurora"] body.spatial-mode .spatial-alert-time { font-size:12px; }
  html[data-skin="aurora"] body.spatial-mode .spatial-ack,
  html[data-skin="aurora"] body.spatial-mode .spatial-more,
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-open {
    min-height:44px; padding:8px 12px; font-size:12px; border-radius:12px;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-soc-note {
    font-size:12px; line-height:1.5;
  }
  @media (min-width:1001px) {
    html[data-skin="aurora"] body.spatial-mode #tab-map.active {
      grid-template-columns:104px minmax(0,1fr) 340px;
      gap:16px; padding:0 16px 16px;
    }
    html[data-skin="aurora"] body.spatial-mode #tab-map.active.spatial-no-soc {
      grid-template-columns:104px minmax(0,1fr);
    }
    html[data-skin="aurora"] body.spatial-mode #tab-map > .spatial-rail {
      padding:16px 8px; gap:8px;
    }
    html[data-skin="aurora"] body.spatial-mode .spatial-orb span {
      white-space:nowrap;
    }
    html[data-skin="aurora"] body.spatial-mode .spatial-soc-head .spatial-kicker {
      display:none;
    }
    html[data-skin="aurora"] body.spatial-mode .spatial-soc-head h2 {
      margin-top:0; font-size:16px; white-space:nowrap;
    }
  }
  @media (min-width:1101px) {
    html[data-skin="aurora"] body.spatial-mode .sidebar { display:none; }
  }

  /* Su desktop largo il marchio pubblico BEEWING resta visibile accanto al
     nome azienda/tenant, che non viene modificato. */
  @media (min-width:1281px) {
    html[data-skin="aurora"] .topbar .brand-product {
      display:inline-flex; align-items:center;
    }
  }
  html[data-skin="aurora"] .topbar .brand-product[hidden] { display:none !important; }
  @media (max-width:720px) {
    html[data-skin="aurora"] .kpi.glass-card[data-tone] { padding:16px; }
    html[data-skin="aurora"] .dash-priority { padding:16px; }
    html[data-skin="aurora"] .dash-title { font-size:28px; }
    html[data-skin="aurora"] .topbar .tools-menu {
      width:min(300px, calc(100vw - 24px));
    }
  }
  @media (max-width:640px) {
    /* Il dock fisso non copre l'ultima card quando lo scorrimento arriva in fondo. */
    html[data-skin="aurora"] body {
      padding-bottom: calc(132px + env(safe-area-inset-bottom, 0px));
    }
  }
  @media (max-width:480px) {
    html[data-skin="aurora"] .topbar .brand-mark { display:none; }
    html[data-skin="aurora"] .topbar { gap:6px; }
    html[data-skin="aurora"] .topbar-left { gap:6px; }
    html[data-skin="aurora"] .topbar .brand-text {
      flex-direction:column; align-items:flex-start; gap:1px;
    }
    html[data-skin="aurora"] .topbar .brand h1 {
      font-size:12px; line-height:1.12; letter-spacing:0;
      white-space:normal; overflow:visible; text-overflow:clip;
    }
    html[data-skin="aurora"] .topbar .brand-product {
      display:inline-flex; align-items:center;
      padding:0 6px; font-size:7.5px; line-height:1.35; letter-spacing:.04em;
    }
    html[data-skin="aurora"] .topbar .view-toggle { padding:0 9px !important; gap:5px; font-size:12px; }
    html[data-skin="aurora"] .topbar .view-toggle .ui-ico { width:16px; height:16px; }
    /* Sugli schermi stretti il tema passa nel menu comandi: la topbar
       lascia spazio al nome dell'azienda senza troncarlo. */
    html[data-skin="aurora"] .topbar .quick-controls .theme-toggle { display:none; }
    html[data-skin="aurora"] .topbar .tools-menu .tools-theme {
      display:inline-flex; align-items:center; justify-content:center; gap:8px;
    }
  }

  html[data-skin="aurora"] .emergency-hud .eh-close {
    width:44px; height:44px; padding:0; flex:0 0 44px;
    display:inline-flex; align-items:center; justify-content:center;
  }

  /* ===== Ritocchi dalla revisione visiva PR #2 ===== */
  /* KPI senza percentuali o badge decorativi. */
  html[data-skin="aurora"] .kpi.glass-card .kpi-tag { display:none !important; }
  /* La sidebar non ripete il marchio già presente nella topbar. */
  html[data-skin="aurora"] .side-view-nav { display:none !important; }
  @media (min-width:1101px) {
    html[data-skin="aurora"] body:not(.spatial-mode) .sidebar .brand { display:none; }
  }
  /* Lo stato flotta ha un'etichetta sul desktop; su mobile niente pallino muto. */
  @media (min-width:1181px) {
    html[data-skin="aurora"] .topbar .fleet-status { gap:6px; }
    html[data-skin="aurora"] .topbar .fleet-status-text { display:inline; color:var(--au-muted); }
  }
  @media (max-width:900px) {
    html[data-skin="aurora"] .topbar .topbar-center .status-pill { display:none !important; }
  }
  /* Menu comandi: focus sul pannello, Salva solido, testi mai tagliati. */
  html[data-skin="aurora"] .topbar .tools-menu:focus { outline:none; }
  html[data-skin="aurora"] .topbar .tools-menu:focus-visible {
    outline:2px solid var(--au-accent); outline-offset:2px;
  }
  html[data-skin="aurora"] .topbar .tools-menu .token-group button.ok,
  html[data-skin="aurora"] .topbar .tools-menu .token-group button.ok:hover {
    background:var(--au-accent); background-image:none; color:var(--au-accent-ink);
    border:1px solid var(--au-accent); box-shadow:none; filter:none;
  }
  html[data-skin="aurora"] .topbar .tools-menu .action-group button {
    padding:8px 6px; font-size:12.5px; white-space:nowrap; overflow:visible;
  }
  /* Mappa più leggibile e marker più grandi. */
  html[data-skin="aurora"] body:not(.dark) .leaflet-tile-pane {
    filter:contrast(1.2) saturate(1.06) brightness(.93);
  }
  html[data-skin="aurora"] .gps-marker-host .gps-marker { width:44px; height:44px; }
  html[data-skin="aurora"] .gps-marker-host .gps-marker svg.gps-arrow { width:20px; height:20px; }
  /* HUD nel flusso sotto la topbar: riserva spazio e non copre più
     titolo, KPI, filtri, rail o dock. Su desktop è una barra compatta. */
  html[data-skin="aurora"] .emergency-hud {
    position:relative !important; top:auto !important; left:auto !important; right:auto !important;
    bottom:auto !important; transform:none !important; z-index:auto;
    width:min(760px, calc(100% - 32px)); margin:12px auto 0;
    padding:10px 16px; border-radius:20px;
  }
  @media (min-width:641px) {
    html[data-skin="aurora"] .emergency-hud {
      display:grid; grid-template-columns:auto minmax(0,1fr) auto; align-items:center;
      gap:4px 12px;
    }
    html[data-skin="aurora"] .emergency-hud .emergency-head { display:contents; }
    html[data-skin="aurora"] .emergency-hud .emergency-kicker { grid-column:1; grid-row:1; }
    html[data-skin="aurora"] .emergency-hud strong { grid-column:2; grid-row:1; margin:0; font-size:18px; line-height:1.2; }
    html[data-skin="aurora"] .emergency-hud .eh-close { grid-column:3; grid-row:1 / span 2; align-self:center; }
    html[data-skin="aurora"] .emergency-hud .emergency-detail { grid-column:1 / 3; grid-row:2; margin:0; }
    html[data-skin="aurora"] .emergency-hud .emergency-actions {
      grid-column:1 / -1; grid-row:3; margin:6px 0 0; flex-wrap:wrap; gap:8px;
    }
    html[data-skin="aurora"] .emergency-hud .emergency-actions button { min-height:44px; }
  }
  @media (max-width:640px) {
    html[data-skin="aurora"] .emergency-hud {
      width:calc(100% - 20px); margin:10px auto 0; padding:10px 14px; border-radius:18px;
      border-left:3px solid var(--au-bad);
    }
    html[data-skin="aurora"] .emergency-hud .emergency-head { min-height:44px; }
    html[data-skin="aurora"] .emergency-hud .emergency-kicker { font-size:11px; letter-spacing:.08em; }
    html[data-skin="aurora"] .emergency-hud strong { margin-top:0; font-size:18px; }
    html[data-skin="aurora"] .emergency-hud .emergency-detail { font-size:12px; line-height:1.35; }
    /* Quattro azioni in una riga: testi su due righe, nessun comando tagliato. */
    html[data-skin="aurora"] .emergency-hud .emergency-actions {
      margin-top:8px; display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:4px;
      overflow:visible;
    }
    html[data-skin="aurora"] .emergency-hud .emergency-actions button {
      width:100%; min-height:44px; padding:6px 4px; font-size:10.5px;
      line-height:1.15; white-space:normal; border-radius:12px;
    }
  }
  /* Vista spaziale: niente barra export sotto la mappa, scheda mezzo più
     leggibile, comandi mappa secondari fuori dalla barra mobile. */
  html[data-skin="aurora"] body.spatial-mode #tab-map > .map-under { display:none !important; }
  html[data-skin="aurora"] body.spatial-mode #vehicle-card.map-glass { width:340px; }
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-grid span,
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-ops span { font-size:10.5px; }
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-grid strong,
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-ops strong { font-size:13px; }
  html[data-skin="aurora"] #vehicle-card .vehicle-address strong {
    display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden;
  }
  /* In spaziale la scheda mostra una zona breve; l'indirizzo completo resta
     nella vista classica, senza perdere il dato operativo. */
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-address .vd-classic-only { display:none; }
  html[data-skin="aurora"] body.spatial-mode #vehicle-card .vehicle-address .vd-spatial-only { display:block; }
  html[data-skin="aurora"] body:not(.spatial-mode) #vehicle-card .vehicle-address .vd-spatial-only { display:none; }
  html[data-skin="aurora"] body.spatial-mode #vehicle-card #vd-zone {
    -webkit-line-clamp:1; font-size:13px;
  }
  html[data-skin="aurora"] body.spatial-mode .spatial-orb { font-size:10px; line-height:1.2; letter-spacing:-.01em; }
  html[data-skin="aurora"] body.spatial-mode .spatial-orb > span:last-child { white-space:nowrap; }
  @media (max-width:1000px) {
    html[data-skin="aurora"] body.spatial-mode .spatial-orb { font-size:10px; line-height:1.15; }
    html[data-skin="aurora"] body.spatial-mode .spatial-orb .orb { width:38px; height:38px; flex:0 0 38px; }
    html[data-skin="aurora"] body.spatial-mode .spatial-orb svg { width:18px; height:18px; }
    html[data-skin="aurora"] body.spatial-mode #vehicle-card.map-glass { width:auto; }
    html[data-skin="aurora"] body.spatial-mode .map-controls #gmaps-link,
    html[data-skin="aurora"] body.spatial-mode .map-controls #street-link { display:none !important; }
  }

  @media (prefers-reduced-transparency: reduce) {
    html[data-skin="aurora"] .topbar .tools-menu,
    html[data-skin="aurora"] body.spatial-mode .map-search-results {
      backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
      background:var(--au-surface) !important;
    }
  }
"""


QUALITY_LOGIN_CSS = """
  /* ===== Qualità visiva login: gerarchia, testi, target touch ===== */
  .theme-fab {
    width:48px; height:48px; border-radius:16px; top:16px; right:16px;
  }
  .theme-fab .theme-icon { width:20px; height:20px; }
  .login-eyebrow {
    font-size:11px; letter-spacing:.16em; line-height:1.3;
  }
  .card.glass-login-orb h1 { font-size:24px; line-height:1.2; }
  .login-orb-head .sub { font-size:13px; line-height:1.4; margin-top:8px; }
  .login-field { margin-top:16px; }
  .login-orb-inner label {
    font-size:12px; font-weight:600; letter-spacing:.04em;
    text-transform:none; margin-bottom:8px;
  }
  .login-orb-inner input[type="text"],
  .login-orb-inner input[type="password"] {
    min-height:48px; padding:12px 16px; font-size:15px; border-radius:16px;
  }
  .login-orb-inner .login-secret input,
  .card.glass-login-orb .login-orb-inner .login-secret input { padding-right:52px; }
  .card .login-secret-toggle {
    width:44px; height:44px; right:2px;
  }
  .login-remember { margin-top:16px; }
  .login-orb-inner .login-switch {
    min-height:44px; padding:8px; gap:12px; font-size:13px;
  }
  .card.glass-login-orb .login-submit {
    min-height:48px; margin-top:16px; padding:12px 24px; font-size:15px;
  }
  #error { font-size:13px; line-height:1.45; margin-top:8px; }
  .login-foot {
    display:flex; flex-wrap:wrap; align-items:center; justify-content:center;
    gap:0 8px; margin-top:16px; font-size:12px; line-height:1.5;
  }
  .login-foot > span[aria-hidden="true"] { display:none; }
  .login-foot a {
    display:inline-flex; align-items:center; min-height:44px; padding:0 4px;
  }

  /* Contrasto AA sul vetro: in chiaro la lente e' piu' lattea con testo navy;
     di notte i campi sono scuri con testo bianco (niente bianco su chiaro). */
  body:not(.dark) .card.glass-login-orb {
    background:rgba(247,250,255,.80) !important;
    border-color:rgba(255,255,255,.78) !important;
    color:#10213A !important;
  }
  body:not(.dark) .card.glass-login-orb .login-orb-inner {
    color:#10213A !important; text-shadow:none !important;
  }
  body:not(.dark) .card.glass-login-orb h1 {
    color:#10213A !important; text-shadow:none !important;
  }
  body:not(.dark) .card.glass-login-orb .login-orb-head .sub,
  body:not(.dark) .card.glass-login-orb .login-eyebrow,
  body:not(.dark) .card.glass-login-orb .login-orb-inner label {
    color:#2B405C !important; text-shadow:none !important;
  }
  body:not(.dark) .card.glass-login-orb .login-orb-inner input[type="text"],
  body:not(.dark) .card.glass-login-orb .login-orb-inner input[type="password"] {
    background:rgba(255,255,255,.90) !important;
    color:#10213A !important; -webkit-text-fill-color:#10213A !important;
    border:1px solid rgba(16,33,58,.34) !important;
    box-shadow:inset 0 1px 2px rgba(16,33,58,.08) !important;
    backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
  }
  body:not(.dark) .card.glass-login-orb .login-orb-inner input::placeholder {
    color:#4A5B72 !important; opacity:1;
  }
  body:not(.dark) .card.glass-login-orb .login-orb-inner input:focus {
    border-color:#10213A !important;
    box-shadow:0 0 0 3px rgba(16,33,58,.18) !important;
  }
  body:not(.dark) .card.glass-login-orb .login-orb-inner input:-webkit-autofill {
    -webkit-text-fill-color:#10213A !important;
  }
  body:not(.dark) .card.glass-login-orb .login-secret-toggle,
  body:not(.dark) .card.glass-login-orb .login-secret-toggle:hover {
    background:transparent !important; color:#10213A !important;
  }
  body:not(.dark) .card.glass-login-orb .login-secret-toggle:hover {
    background:rgba(16,33,58,.08) !important;
  }
  body:not(.dark) .card.glass-login-orb .login-switch {
    color:#10213A !important; text-shadow:none !important;
  }
  body:not(.dark) .card.glass-login-orb .login-switch-track {
    background:rgba(16,33,58,.18) !important;
    border:1px solid rgba(16,33,58,.45) !important;
    box-shadow:inset 0 1px 2px rgba(16,33,58,.18) !important;
  }
  body:not(.dark) .card.glass-login-orb .login-switch-knob {
    background:#FFFFFF !important; box-shadow:0 1px 3px rgba(16,33,58,.35) !important;
  }
  body:not(.dark) .card.glass-login-orb .login-switch input:checked + .login-switch-track {
    background:#10213A !important; border-color:#10213A !important;
  }
  body:not(.dark) .card.glass-login-orb .login-switch input:checked + .login-switch-track .login-switch-knob {
    background:#FFFFFF !important;
  }
  body:not(.dark) .card.glass-login-orb .login-submit {
    background:#172033 !important; background-image:none !important;
    color:#FFFFFF !important; border:1px solid #172033 !important;
    box-shadow:0 10px 24px rgba(16,33,58,.24) !important;
  }
  body:not(.dark) .card.glass-login-orb .login-submit:hover {
    background:#24324B !important;
  }
  body:not(.dark) .card.glass-login-orb .login-foot a {
    color:#10213A !important; text-decoration-color:rgba(16,33,58,.45);
  }
  body:not(.dark) .card.glass-login-orb #error { color:#9F121B !important; }
  body.dark .card.glass-login-orb {
    background:rgba(13,20,34,.80) !important;
  }
  body.dark .card.glass-login-orb .login-orb-inner input[type="text"],
  body.dark .card.glass-login-orb .login-orb-inner input[type="password"] {
    background:rgba(6,12,24,.74) !important;
    color:#FFFFFF !important; -webkit-text-fill-color:#FFFFFF !important;
    border:1px solid rgba(255,255,255,.46) !important;
    box-shadow:inset 0 1px 2px rgba(0,0,0,.32) !important;
    backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
  }
  body.dark .card.glass-login-orb .login-orb-inner input::placeholder {
    color:rgba(255,255,255,.78) !important; opacity:1;
  }
  body.dark .card.glass-login-orb .login-orb-inner input:-webkit-autofill {
    -webkit-text-fill-color:#FFFFFF !important;
  }
  /* Il nome pubblico BEEWING e' piu' lungo del vecchio marchio: sul disco
     desktop il contenuto resta dentro la corda del cerchio con margini
     leggermente piu' stretti e un diametro appena maggiore. */
  @media (min-width:441px) {
    .card.glass-login-orb {
      width:min(540px, calc(100vw - 32px), calc(100svh - 48px));
    }
    .login-orb-inner { max-width:330px; }
    .card.glass-login-orb h1 { font-size:23px; line-height:1.15; margin-top:4px; }
    .login-orb-head .sub { margin-top:4px; }
    .login-field { margin-top:10px; }
    .login-orb-inner label { margin-bottom:5px; }
    .login-remember { margin-top:8px; }
    .card.glass-login-orb .login-submit { margin-top:10px; }
    .login-foot { margin-top:4px; }
  }
  @media (max-width:440px) {
    /* Su mobile il vetro resta una scheda sospesa, ma non un cerchio che
       taglia il contenuto: i campi e i link restano dentro la superficie. */
    .card.glass-login-orb {
      width:100% !important; max-width:420px !important;
      aspect-ratio:auto !important; height:auto !important; min-height:0 !important;
      border-radius:32px !important; padding:24px 20px !important;
    }
    .login-orb-inner { max-width:none; width:100%; }
    .login-orb-head .sub { display:block; }
    .login-eyebrow { font-size:11px; }
    .card.glass-login-orb h1 { font-size:24px; margin-top:0; }
    .login-logo { width:230px; }
    .login-orb-head .sub { font-size:13px; margin-top:8px; }
    .login-field { margin-top:16px; }
    .login-remember { margin-top:16px; }
    .login-orb-inner input[type="text"],
    .login-orb-inner input[type="password"] { padding:12px 16px; font-size:16px; }
    .card.glass-login-orb .login-submit {
      margin-top:16px; padding:12px 24px; font-size:15px;
    }
    .login-foot { margin-top:8px; font-size:12px; }
  }
"""
