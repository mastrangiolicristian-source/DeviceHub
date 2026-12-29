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
  html[data-skin="aurora"] body.spatial-mode .spatial-action,
  html[data-skin="aurora"] body.spatial-mode .spatial-exit {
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

  @media (max-width:720px) {
    html[data-skin="aurora"] .kpi.glass-card[data-tone] { padding:16px; }
    html[data-skin="aurora"] .dash-priority { padding:16px; }
    html[data-skin="aurora"] .dash-title { font-size:28px; }
    html[data-skin="aurora"] .topbar .tools-menu {
      width:min(300px, calc(100vw - 24px));
    }
  }
  @media (max-width:480px) {
    html[data-skin="aurora"] .topbar .brand-mark { display:none; }
    html[data-skin="aurora"] .topbar .brand h1 { font-size:16px; }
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
  @media (max-width:640px) {
    /* HUD compatto sopra la dock: non copre topbar, priorità, dock o chiusura. */
    html[data-skin="aurora"] .emergency-hud {
      top:auto; bottom:104px; transform:translateX(-50%);
      width:calc(100vw - 16px); padding:12px 16px; border-radius:20px;
      border-left:3px solid var(--au-bad);
    }
    html[data-skin="aurora"] .emergency-hud .emergency-head { min-height:44px; }
    html[data-skin="aurora"] .emergency-hud .emergency-kicker { font-size:11px; letter-spacing:.08em; }
    html[data-skin="aurora"] .emergency-hud strong { margin-top:0; font-size:18px; }
    html[data-skin="aurora"] .emergency-hud .emergency-detail { font-size:12px; line-height:1.35; }
    html[data-skin="aurora"] .emergency-hud .emergency-actions {
      margin-top:8px; flex-wrap:nowrap; overflow-x:auto; gap:8px;
      scrollbar-width:none; -webkit-overflow-scrolling:touch;
    }
    html[data-skin="aurora"] .emergency-hud .emergency-actions::-webkit-scrollbar { display:none; }
    html[data-skin="aurora"] .emergency-hud .emergency-actions button {
      flex:0 0 auto; min-height:44px; padding:8px 12px; font-size:12px;
      white-space:nowrap; border-radius:12px;
    }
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
