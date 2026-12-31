"""Dashboard unificata, erede del design VisionOS.

Serve il pannello operativo: KPI, tabella flotta, mappa, censimento con
provisioning, e le schede dei moduli non ancora collegati dichiarate come tali.
Nessun dato finto: quello che non c'e' viene detto, non simulato.
"""

from __future__ import annotations

import html
import json
import re

from .config import Settings
from .icons import ICONS, icon
from .public_site import brand_name
from .quality import QUALITY_CSS
from .spatial import SPATIAL_BAR, SPATIAL_CSS, SPATIAL_JS, SPATIAL_RAIL, SPATIAL_SOC
from .theme import DASHBOARD_CSS, THEME_JS, with_custom_bg, with_glass_filter
from .version import __version__, build_commit, short_commit

PAGE = """<!DOCTYPE html>
<html lang="it" data-skin="aurora">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__COMPANY__ - __PLATFORM_BRAND__</title>
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
<script>try{if(localStorage.getItem('dh_theme')==='dark')document.body.classList.add('dark');localStorage.removeItem('dh_skin');document.documentElement.setAttribute('data-skin','aurora');if(new URLSearchParams(location.search).has('skin')){var u=new URL(location.href);u.searchParams.delete('skin');history.replaceState(null,'',u.pathname+u.search+u.hash);}}catch(e){}</script>
<div class="app-shell">
<aside class="sidebar" id="sidebar" aria-label="Navigazione, profilo e controlli">
  <div class="brand">
    <div class="brand-mark" aria-hidden="true" title="BEEWING · GPS TRACKING">
      <img class="brand-default-logo" src="/brand/beewing-app-icon-192.png" alt="">
    </div>
    <div>
      <h1>__COMPANY__</h1>
      <div class="sub">__PLATFORM_BRAND__</div>
    </div>
    <button class="side-close" onclick="toggleSidebar(false)" aria-label="Chiudi navigazione">&times;</button>
  </div>

  <div class="sidebar-search">
    <input id="side-search" placeholder="Cerca dispositivi..." autocomplete="off"
           aria-label="Ricerca rapida dispositivi"
           oninput="renderSideResults(this.value)" onkeydown="sideSearchKey(event)">
    <div class="side-results" id="side-results"></div>
  </div>

  <div class="side-user">
    <div class="side-avatar" id="side-avatar" aria-hidden="true">@@ICON:user@@</div>
    <div>
      <h4 id="side-name">&mdash;</h4>
      <p id="side-role">&mdash;</p>
    </div>
  </div>

  <div class="side-group-title">Navigazione</div>
  <div class="side-nav">
    <button class="active" data-tab="tab-dashboard" onclick="showTab('tab-dashboard', this)"><span class="ico" aria-hidden="true">@@ICON:dashboard@@</span>Dashboard</button>
    <button data-tab="tab-map" onclick="showTab('tab-map', this)"><span class="ico" aria-hidden="true">@@ICON:map@@</span>Mappa</button>
    <button data-tab="tab-fleet" onclick="showTab('tab-fleet', this)"><span class="ico" aria-hidden="true">@@ICON:fleet@@</span>Flotta<span class="count" id="side-fleet-count">0</span></button>
    <button data-tab="tab-census" onclick="showTab('tab-census', this)"><span class="ico" aria-hidden="true">@@ICON:census@@</span>Censimento</button>
    <button data-tab="tab-soc" onclick="showTab('tab-soc', this)"><span class="ico" aria-hidden="true">@@ICON:soc@@</span>Centro SOC<span class="count" id="side-soc-count">0</span></button>
    <button data-tab="tab-esg" onclick="showTab('tab-esg', this)"><span class="ico" aria-hidden="true">@@ICON:report@@</span>Report ESG</button>
    <button data-tab="tab-maintenance" onclick="showTab('tab-maintenance', this)"><span class="ico" aria-hidden="true">@@ICON:maintenance@@</span>Manutenzione</button>
    <button data-tab="tab-guida" onclick="showTab('tab-guida', this)"><span class="ico" aria-hidden="true">@@ICON:driving@@</span>Stile di guida</button>
    <button data-tab="tab-safety" onclick="showTab('tab-safety', this)"><span class="ico" aria-hidden="true">@@ICON:safety@@</span>Sicurezza</button>
    <button data-tab="tab-soluzioni" onclick="showTab('tab-soluzioni', this)"><span class="ico" aria-hidden="true">@@ICON:solutions@@</span>Soluzioni</button>
    <button data-tab="tab-branding" onclick="showTab('tab-branding', this)"><span class="ico" aria-hidden="true">@@ICON:branding@@</span>Branding</button>
    <button data-tab="tab-system" id="side-system" style="display:none" onclick="showTab('tab-system', this)"><span class="ico" aria-hidden="true">@@ICON:system@@</span>Sistema</button>
    <button data-tab="tab-users" id="side-users" style="display:none" onclick="showTab('tab-users', this)"><span class="ico" aria-hidden="true">@@ICON:users@@</span>Utenti</button>
  </div>
  <div class="side-nav side-view-nav">
    <button type="button" id="side-view-toggle" onclick="toggleViewMode()" aria-pressed="false" title="Apri la vista spaziale"><span class="ico" aria-hidden="true">@@ICON:spatial@@</span><span id="side-view-toggle-label">Vista spaziale</span></button>
  </div>

  <div class="side-group-title">Controlli di sicurezza</div>
  <div class="side-nav">
    <div class="side-toggle-row">
      <div>Blocco motore<small id="side-engine-note">nessun mezzo selezionato</small></div>
      <label class="switch"><input id="side-engine" type="checkbox" disabled onchange="sideEngineToggle(this)"><span class="slider"></span></label>
    </div>
    <div class="side-toggle-row">
      <div>Modalità privacy<small id="side-privacy-note">nessun mezzo selezionato</small></div>
      <label class="switch"><input id="side-privacy" type="checkbox" disabled onchange="sidePrivacyToggle(this)"><span class="slider"></span></label>
    </div>
    <div class="side-status">Sicurezza WAL<span class="badge on" title="WAL e busy_timeout 30 s su ogni connessione">attiva</span></div>
    <div class="side-status">Ingestione TCP<span class="badge on">__TCP_PORT__</span></div>
  </div>

  <div class="side-group-title">Moduli dichiarati</div>
  <div class="side-nav">
    <button data-tab="tab-dossier" onclick="showTab('tab-dossier', this)"><span class="ico" aria-hidden="true">@@ICON:dossier@@</span>Fascicolo</button>
    <button data-tab="tab-video" onclick="showTab('tab-video', this)"><span class="ico" aria-hidden="true">@@ICON:video@@</span>Video</button>
    <button data-tab="tab-logistics" onclick="showTab('tab-logistics', this)"><span class="ico" aria-hidden="true">@@ICON:logistics@@</span>Logistica</button>
    <button data-tab="tab-missions" id="side-missions" style="display:none" onclick="showTab('tab-missions', this)"><span class="ico" aria-hidden="true">@@ICON:missions@@</span>Missioni</button>
    <button data-tab="tab-compliance" onclick="showTab('tab-compliance', this)"><span class="ico" aria-hidden="true">@@ICON:compliance@@</span>Tachigrafo</button>
  </div>
</aside>
<div id="side-scrim" onclick="toggleSidebar(false)"></div>

<div class="workspace">
<header class="topbar">
  <div class="topbar-left" data-tcp-port="__TCP_PORT__" title="__PLATFORM_BRAND__">
    <button class="menu-toggle" onclick="toggleSidebar()" aria-label="Apri navigazione"><span class="ico" aria-hidden="true">@@ICON:menu@@</span></button>
    <div class="brand">
      <div class="brand-mark" aria-hidden="true" title="BEEWING · GPS TRACKING">
        <img class="brand-default-logo" src="/brand/beewing-app-icon-192.png" alt="">
        <img id="brand-logo-top" alt="" hidden>
      </div>
      <div class="brand-text">
        <h1 id="brand-title">__COMPANY__</h1>
        <span class="brand-product">__PLATFORM_BRAND__</span>
      </div>
    </div>
    <span id="who" class="sr-only">&nbsp;</span>
  </div>
  <div class="topbar-center">
    <div class="status-pill" id="sync-pill" title="Data e ora correnti">
      <span class="sync-clock" id="sync-clock"><span class="sync-date" id="sync-date">--/--/---- - </span><span class="sync-time" id="sync-time">--:--:--</span></span>
      <span class="status-divider" aria-hidden="true"></span>
      <span class="fleet-status has-tooltip" id="fleet-status" tabindex="0" data-tooltip="Stato flotta in aggiornamento">
        <span id="vertical-badge" class="status-indicator" role="status" aria-label="Stato flotta"></span>
        <span class="fleet-status-text" id="fleet-status-text">In attesa</span>
      </span>
      <span class="status-divider" aria-hidden="true"></span>
      <span class="status-role" id="status-role">&mdash;</span>
    </div>
  </div>
  <div class="topbar-right">
    <div class="quick-controls">
      <button class="view-toggle glass-button" id="view-toggle" type="button" onclick="toggleViewMode()" aria-pressed="false" title="Apri la vista spaziale" aria-label="Apri la vista spaziale">
        <span class="ico" aria-hidden="true">@@ICON:view@@</span>
        <span class="view-toggle-label">Vista spaziale</span>
      </button>
      <button class="theme-toggle glass-button" id="theme-toggle" onclick="toggleTheme()" title="Tema notturno" aria-label="Cambia tema">@@ICON:moon-theme@@</button>
    </div>
    <button class="tools-toggle glass-button" id="tools-toggle" onclick="toggleToolsMenu(event)" aria-label="Altri comandi" aria-expanded="false" aria-controls="tools-menu"><span class="ico" aria-hidden="true">@@ICON:more@@</span></button>
    <div class="tools-menu" id="tools-menu" tabindex="-1">
      <div class="token-group">
        <label class="sr-only" for="token">Token API</label>
        <input id="token" type="password" placeholder="token API" autocomplete="off">
        <button class="ok" onclick="closeToolsMenu();saveToken()">Salva</button>
      </div>
      <button type="button" class="tools-audio glass-button" id="audio-toggle" onclick="toggleAudioAlerts()" aria-pressed="true" title="Avvisi sonori e vocali"><span class="ico audio-icon" aria-hidden="true">@@ICON:bell@@</span><span class="audio-label">Audio attivo</span></button>
      <button type="button" class="tools-theme glass-button" onclick="toggleTheme()"><span class="ico" aria-hidden="true">@@ICON:moon@@</span><span>Cambia tema</span></button>
      <span class="topbar-sep" aria-hidden="true"></span>
      <div class="action-group">
        <button onclick="closeToolsMenu();refresh(true)">Aggiorna</button>
        <button onclick="closeToolsMenu();changePassword()">Password</button>
        <button class="danger" onclick="closeToolsMenu();logout()">Esci</button>
      </div>
    </div>
  </div>
</header>

<div id="offline-banner" style="display:none;margin:10px 18px;padding:8px 12px;border-radius:10px;background:#fef3c7;color:#92400e;font-size:12.5px;border:1px solid #fde68a"></div>

<aside class="emergency-hud" id="emergency-hud" hidden aria-live="assertive" aria-label="Allarme critico">
  <div class="emergency-head">
    <span class="emergency-kicker">Allarme critico</span>
    <button class="eh-close" onclick="dismissEmergencyHud()" aria-label="Chiudi pannello">&times;</button>
  </div>
  <strong id="eh-vehicle">&mdash;</strong>
  <span class="emergency-detail" id="eh-detail">&mdash;</span>
  <div class="row emergency-actions">
    <button class="danger" onclick="emergencyBlock()">Blocca motore</button>
    <button id="eh-horn" onclick="emergencyHorn()">Clacson</button>
    <button id="eh-street" onclick="emergencyStreetView()">Street View</button>
    <button onclick="emergencyTrack()">Tracciato</button>
  </div>
</aside>

<main>
  <section id="tab-dashboard" class="tab active" data-view="dashboard">
    <div class="tab-inner">
      <div class="dash-intro">
        <div>
          <span class="dash-kicker">Panoramica flotta</span>
          <h2 class="dash-title">Cruscotto operativo</h2>
          <p class="dash-sub">Telemetria, mezzi e allarmi in tempo reale.</p>
        </div>
        <span class="dash-live"><span class="dash-live-dot" aria-hidden="true"></span>Aggiornamento live</span>
      </div>
      <div class="dash-priority" role="group" aria-label="Azioni prioritarie">
        <div class="dash-priority-copy">
          <span class="dash-kicker">Priorità operativa</span>
          <strong class="dash-priority-title">Mappa e allarmi critici</strong>
          <span class="dash-priority-sub">Apri la mappa per mezzi e cantieri, oppure il Centro SOC per la presa in carico degli allarmi.</span>
        </div>
        <div class="dash-priority-actions">
          <button type="button" class="dash-priority-primary" onclick="showTab('tab-map', document.querySelector('.side-nav [data-tab=tab-map]'))"><span class="ico" aria-hidden="true">@@ICON:map@@</span>Apri mappa</button>
          <button type="button" class="dash-priority-secondary" id="dash-soc-shortcut" onclick="showTab('tab-soc', document.querySelector('.side-nav [data-tab=tab-soc]'))"><span class="ico" aria-hidden="true">@@ICON:soc@@</span>Centro allarmi SOC <span class="count" id="dash-soc-count">0</span></button>
        </div>
      </div>
      <div class="kpis">
        <div class="kpi glass-card" data-tone="emerald" data-kpi="fleet">
          <div class="kpi-head"><span class="kpi-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7h11v9H3zM14 10h4l3 3v3h-7z"/><circle cx="7" cy="18" r="2"/><circle cx="18" cy="18" r="2"/></svg></span><span class="kpi-tag" id="kpi-fleet-trend">flotta</span></div>
          <div class="label">Mezzi</div>
          <div class="value" id="kpi-fleet">0</div>
          <svg class="kpi-spark" viewBox="0 0 120 30" preserveAspectRatio="none" aria-hidden="true"><path class="spark-fill" d="M0 25 C12 23 16 12 28 15 S44 24 58 18 78 8 94 14 110 19 120 8 L120 30 L0 30 Z"/><path class="spark-line" d="M0 25 C12 23 16 12 28 15 S44 24 58 18 78 8 94 14 110 19 120 8"/></svg>
          <div class="kpi-meter" aria-hidden="true"><span class="kpi-meter-fill" id="kpi-fleet-bar"></span></div>
        </div>
        <div class="kpi glass-card" data-tone="teal" data-kpi="online">
          <div class="kpi-head"><span class="kpi-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10a12 12 0 0 1 16 0M7 14a8 8 0 0 1 10 0M10 18a4 4 0 0 1 4 0"/><circle cx="12" cy="21" r="1"/></svg></span><span class="kpi-tag" id="kpi-online-trend">online</span></div>
          <div class="label">Online</div>
          <div class="value" id="kpi-online">0</div>
          <svg class="kpi-spark" viewBox="0 0 120 30" preserveAspectRatio="none" aria-hidden="true"><path class="spark-fill" d="M0 24 C10 21 18 19 30 14 S50 20 64 16 82 7 98 12 112 17 120 9 L120 30 L0 30 Z"/><path class="spark-line" d="M0 24 C10 21 18 19 30 14 S50 20 64 16 82 7 98 12 112 17 120 9"/></svg>
          <div class="kpi-meter" aria-hidden="true"><span class="kpi-meter-fill" id="kpi-online-bar"></span></div>
        </div>
        <div class="kpi glass-card" data-tone="coral" data-kpi="moving">
          <div class="kpi-head"><span class="kpi-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17l6-6 4 4 7-8"/><path d="M15 7h5v5"/></svg></span><span class="kpi-tag" id="kpi-moving-trend">in moto</span></div>
          <div class="label">In movimento</div>
          <div class="value" id="kpi-moving">0</div>
          <svg class="kpi-spark" viewBox="0 0 120 30" preserveAspectRatio="none" aria-hidden="true"><path class="spark-fill" d="M0 27 C12 20 22 25 34 17 S52 10 66 15 86 23 100 12 114 6 120 8 L120 30 L0 30 Z"/><path class="spark-line" d="M0 27 C12 20 22 25 34 17 S52 10 66 15 86 23 100 12 114 6 120 8"/></svg>
          <div class="kpi-meter" aria-hidden="true"><span class="kpi-meter-fill" id="kpi-moving-bar"></span></div>
        </div>
        <div class="kpi glass-card" data-tone="amber" data-kpi="pending">
          <div class="kpi-head"><span class="kpi-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg></span><span class="kpi-tag" id="kpi-pending-trend">da fare</span></div>
          <div class="label">Da abilitare</div>
          <div class="value" id="kpi-pending">0</div>
          <svg class="kpi-spark" viewBox="0 0 120 30" preserveAspectRatio="none" aria-hidden="true"><path class="spark-fill" d="M0 22 C14 24 20 16 32 17 S50 25 64 18 82 9 98 13 114 19 120 12 L120 30 L0 30 Z"/><path class="spark-line" d="M0 22 C14 24 20 16 32 17 S50 25 64 18 82 9 98 13 114 19 120 12"/></svg>
          <div class="kpi-meter" aria-hidden="true"><span class="kpi-meter-fill" id="kpi-pending-bar"></span></div>
        </div>
        <div class="kpi glass-card" data-tone="lime" data-kpi="engines">
          <div class="kpi-head"><span class="kpi-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v8"/><path d="M7 6a8 8 0 1 0 10 0"/></svg></span><span class="kpi-tag" id="kpi-engines-trend">accesi</span></div>
          <div class="label">Motori in marcia</div>
          <div class="value" id="kpi-engines">0</div>
          <svg class="kpi-spark" viewBox="0 0 120 30" preserveAspectRatio="none" aria-hidden="true"><path class="spark-fill" d="M0 26 C12 18 24 24 38 16 S56 8 70 14 88 20 102 13 116 8 120 10 L120 30 L0 30 Z"/><path class="spark-line" d="M0 26 C12 18 24 24 38 16 S56 8 70 14 88 20 102 13 116 8 120 10"/></svg>
          <div class="kpi-meter" aria-hidden="true"><span class="kpi-meter-fill" id="kpi-engines-bar"></span></div>
        </div>
        <div class="kpi glass-card" data-tone="rose" data-kpi="blocks">
          <div class="kpi-head"><span class="kpi-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="10" width="14" height="10" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg></span><span class="kpi-tag" id="kpi-blocks-trend">sicurezza</span></div>
          <div class="label">Blocchi attivi</div>
          <div class="value" id="kpi-blocks">0</div>
          <svg class="kpi-spark" viewBox="0 0 120 30" preserveAspectRatio="none" aria-hidden="true"><path class="spark-fill" d="M0 23 C10 25 20 19 32 20 S48 12 60 16 76 24 92 17 108 11 120 14 L120 30 L0 30 Z"/><path class="spark-line" d="M0 23 C10 25 20 19 32 20 S48 12 60 16 76 24 92 17 108 11 120 14"/></svg>
          <div class="kpi-meter" aria-hidden="true"><span class="kpi-meter-fill" id="kpi-blocks-bar"></span></div>
        </div>
        <div class="kpi glass-card" data-tone="crimson" data-kpi="alerts">
          <div class="kpi-head"><span class="kpi-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l9 16H3z"/><path d="M12 9v5"/><circle cx="12" cy="17" r="1"/></svg></span><span class="kpi-tag" id="kpi-alerts-trend">ok</span></div>
          <div class="label">Allarmi aperti</div>
          <div class="value" id="kpi-alerts">0</div>
          <svg class="kpi-spark" viewBox="0 0 120 30" preserveAspectRatio="none" aria-hidden="true"><path class="spark-fill" d="M0 25 C12 20 20 26 32 21 S48 10 62 14 78 23 94 15 108 7 120 11 L120 30 L0 30 Z"/><path class="spark-line" d="M0 25 C12 20 20 26 32 21 S48 10 62 14 78 23 94 15 108 7 120 11"/></svg>
          <div class="kpi-meter" aria-hidden="true"><span class="kpi-meter-fill" id="kpi-alerts-bar"></span></div>
        </div>
      </div>

      <div class="panel" id="vertical-panel" style="display:none">
        <div class="row" style="justify-content:space-between">
          <h2 id="vertical-title" style="margin:0">Vista verticale</h2>
          <span class="sub" id="vertical-note"></span>
        </div>
        <div class="chips" id="vertical-functions"></div>
        <div id="heavy-panel" style="display:none;margin-top:16px">
          <h2 style="font-size:15px;margin:0 0 8px">Mezzi pesanti in servizio</h2>
          <div class="row" style="margin-bottom:10px">
            <select id="assign-device" onchange="prefillAssignment()" style="min-width:180px"></select>
            <select id="assign-driver" style="min-width:180px">
              <option value="">Nessun autista</option>
            </select>
            <input id="assign-trailer" placeholder="Rimorchio" style="width:120px">
            <input id="assign-trailer-type" placeholder="Tipo" style="width:140px">
            <button class="ok" onclick="saveAssignment()">Assegna</button>
          </div>
          <div class="scroll"><table>
            <thead><tr><th>Mezzo</th><th>Autista</th><th>Rimorchio</th><th>Stato</th><th>Velocita</th><th>Km</th><th>Allarmi</th></tr></thead>
            <tbody id="heavy-body"></tbody>
          </table></div>
        </div>
        <div class="kpis" style="margin-top:10px">
          <div class="kpi glass-card"><div class="label">Mezzi</div><div class="value" id="v-fleet">0</div></div>
          <div class="kpi glass-card"><div class="label">Online</div><div class="value" id="v-online" style="color:var(--ok)">0</div></div>
          <div class="kpi glass-card"><div class="label">Km totali</div><div class="value" id="v-km">0</div></div>
          <div class="kpi glass-card"><div class="label" id="v-moving-label">In movimento</div><div class="value" id="v-moving">0</div></div>
          <div class="kpi glass-card"><div class="label">Tasso utilizzo</div><div class="value" id="v-util">0%</div></div>
          <div class="kpi glass-card"><div class="label">Allarmi aperti</div><div class="value" id="v-alerts" style="color:var(--bad)">0</div></div>
          <div class="kpi glass-card"><div class="label">Scadenze manutenzione</div><div class="value" id="v-due">0</div></div>
        </div>
      </div>

      <div class="grid2">
        <div class="panel">
          <h2>Andamento velocita</h2>
          <canvas id="speedChart" height="150"></canvas>
        </div>
        <div class="panel">
          <h2>Km percorsi per mezzo</h2>
          <canvas id="kmChart" height="150"></canvas>
        </div>
      </div>

      <div class="panel">
        <h2>Flotta in tempo reale</h2>
        <div class="scroll"><table>
          <thead><tr><th>Mezzo</th><th>IMEI</th><th>Stato</th><th>Link</th><th>Velocita</th>
          <th>Carburante</th><th>Temp</th><th>RPM</th><th>Km</th><th>Comandi</th></tr></thead>
          <tbody id="fleet-body"></tbody>
        </table></div>
      </div>
    </div>
  </section>

  <section id="tab-map" class="tab">
__SPATIAL_BAR____SPATIAL_RAIL__
    <div class="map-shell">
      <div id="google-map" class="google-map" aria-hidden="true"></div>
      <div id="map"></div>
      <div id="map-geofence-actions" class="map-glass map-draw-actions" style="display:none"
           role="group" aria-label="Disegno area">
        <span id="g_draw_count" class="sub"></span>
        <button id="g_draw_undo" onclick="undoGeofencePoint()" disabled>Annulla vertice</button>
        <button class="ok" onclick="createGeofence()">Salva area</button>
        <button onclick="cancelGeofenceDrawing()">Annulla area</button>
      </div>
      <aside class="map-glass device-sidebar">
        <div class="map-side-head">
          <span>Dispositivi</span>
          <span class="muted" id="map-side-sub">flotta</span>
        </div>
        <div id="device-list" class="device-list"></div>
      </aside>
      <aside class="map-glass vehicle-card collapsed" id="vehicle-card">
        <div class="vehicle-head" id="vehicle-head" onclick="toggleVehicleCard()">
          <div class="vehicle-ident">
            <div class="vehicle-plate" id="vd-plate">—</div>
            <div class="vehicle-model" id="vd-model">Seleziona un mezzo</div>
          </div>
          <span id="vd-status" class="status-pill offline">—</span>
          <button type="button" class="vehicle-collapse" id="vehicle-collapse"
                  onclick="toggleVehicleCard(event)" aria-expanded="true"
                  aria-controls="vehicle-detail" aria-label="Comprimi scheda mezzo"
                  title="Comprimi scheda mezzo"><span aria-hidden="true"></span></button>
          <button type="button" class="vehicle-close" id="vehicle-close"
                  onclick="closeVehicleCard(event)" aria-label="Chiudi scheda mezzo"
                  title="Chiudi scheda mezzo">&times;</button>
        </div>
        <div class="vehicle-detail" id="vehicle-detail">
        <div class="vehicle-grid">
          <div><span>Velocità</span><strong id="vd-speed">—</strong></div>
          <div><span>Batteria</span><strong id="vd-battery">—</strong></div>
          <div><span>Segnale</span><strong id="vd-signal">—</strong></div>
        </div>
        <div class="vehicle-ops" aria-label="Dati operativi del mezzo">
          <div><span>ETA</span><strong id="vd-eta">—</strong></div>
          <div><span>Distanza</span><strong id="vd-distance">—</strong></div>
          <div><span>Carburante</span><strong id="vd-fuel">—</strong></div>
        </div>
        <div class="vehicle-mission" id="vd-mission" hidden>
          <span id="vd-mission-text">—</span>
          <button type="button" class="vehicle-mission-link" onclick="openMissionsTab()">Missioni</button>
        </div>
        <div class="vehicle-address">
          <span class="vd-classic-only">Indirizzo attuale</span>
          <span class="vd-spatial-only" hidden>Zona</span>
          <strong id="vd-address" class="vd-classic-only">—</strong>
          <strong id="vd-zone" class="vd-spatial-only" hidden>—</strong>
        </div>
        <div class="row vehicle-actions">
          <button id="vd-follow" class="ok" onclick="toggleFollow()">Segui sulla mappa</button>
          <button onclick="replaySelected()">Visualizza Storico</button>
        </div>
        <div class="row vehicle-actions">
          <button id="vd-street" onclick="openSelectedStreetView()">Street View</button>
          <button id="vd-waze" onclick="openSelectedWaze()">Naviga con Waze</button>
        </div>
        <div class="row vehicle-actions">
          <button id="vd-engine" class="danger" onclick="toggleSelectedEngine()">Blocca motore</button>
          <button id="vd-horn" onclick="hornSelected()">Clacson</button>
        </div>
        <div class="row vehicle-actions" id="vd-manage" hidden>
          <button onclick="editSelectedDevice()">Modifica mezzo</button>
          <button class="danger" onclick="deleteSelectedDevice()">Elimina mezzo</button>
        </div>
        </div>
      </aside>
      <div class="map-glass map-telemetry" id="map-telemetry" role="region"
           aria-label="Telemetria del mezzo selezionato">
        <div class="mt-main">
          <div class="mt-vehicle">
            <span class="mt-heading" id="mt-heading" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="18" height="18"><path d="M12 3 L19 20 L12 16.2 L5 20 Z"/></svg>
            </span>
            <div class="mt-ident">
              <strong id="mt-plate">—</strong>
              <span id="mt-status">Seleziona un mezzo</span>
            </div>
          </div>
          <div class="mt-speed" id="mt-speed-box">
            <strong id="mt-speed">0</strong>
            <span class="mt-unit">km/h</span>
            <span class="mt-limit" id="mt-limit" hidden
                  title="Soglia della regola di allarme velocità (non il limite stradale)">Soglia 90</span>
          </div>
          <button type="button" class="mt-details" id="mt-details"
                  aria-expanded="false" aria-controls="vehicle-card"
                  onclick="toggleMapDetails()">Dettagli</button>
        </div>
        <label class="mt-search" for="map-search">
          <span class="search-icon" aria-hidden="true"></span>
          <input id="map-search" placeholder="Cerca targa, modello o IMEI"
                 aria-label="Cerca mezzo" enterkeyhint="search"
                 role="combobox" aria-autocomplete="list" aria-expanded="false"
                 aria-controls="map-search-results" autocomplete="off"
                 oninput="onMapSearchInput()" onkeydown="mapSearchKey(event)">
          <span id="map-device-count" class="map-count">0</span>
        </label>
        <div class="map-search-results" id="map-search-results" role="listbox"
             aria-label="Mezzi trovati" hidden></div>
        <div class="mt-filters" role="group" aria-label="Filtri rapidi flotta">
          <button type="button" class="mt-chip active" data-filter="all"
                  aria-pressed="true" onclick="setMapFilter('all')">Tutti <span class="mt-chip-count" data-filter-count="all">0</span></button>
          <button type="button" class="mt-chip" data-filter="moving"
                  aria-pressed="false" onclick="setMapFilter('moving')">In movimento <span class="mt-chip-count" data-filter-count="moving">0</span></button>
          <button type="button" class="mt-chip" data-filter="stopped"
                  aria-pressed="false" onclick="setMapFilter('stopped')">Fermi <span class="mt-chip-count" data-filter-count="stopped">0</span></button>
          <button type="button" class="mt-chip" data-filter="alarm"
                  aria-pressed="false" onclick="setMapFilter('alarm')">Allarmi <span class="mt-chip-count" data-filter-count="alarm">0</span></button>
        </div>
      </div>
      <div class="map-glass map-controls">
        <button type="button" id="map-center" onclick="centerSelected()">Centra</button>
        <button onclick="clearTrack()">Pulisci traccia</button>
        <span id="map-type-switch" class="map-type-switch" role="group"
              aria-label="Tipo di mappa" style="display:none">
          <button type="button" id="map-type-map" class="active"
                  onclick="setGoogleMapType('roadmap')">Mappa</button>
          <button type="button" id="map-type-satellite"
                  onclick="setGoogleMapType('satellite')">Satellite</button>
        </span>
        <button type="button" id="map-traffic" style="display:none"
                title="Traffico in tempo reale" aria-pressed="false"
                onclick="toggleGoogleTraffic()">Traffico</button>
        <a id="gmaps-link" target="_blank" rel="noopener" class="disabled"
           aria-disabled="true" tabindex="-1">Apri 3D</a>
        <a id="street-link" target="_blank" rel="noopener" class="disabled"
           aria-disabled="true" tabindex="-1">Street View</a>
        <span id="map-note" role="status">Marker GPS animati · ultimo record per tracker</span>
      </div>
      <section class="map-glass playback-panel glass-panel" id="playback-panel" aria-label="Player storico percorsi" hidden>
        <div class="playback-head">
          <div class="playback-ident">
            <span>Storico percorsi</span>
            <strong id="pb-vehicle">—</strong>
          </div>
          <div class="playback-kpis">
            <div><span>Km totali</span><strong id="pb-total-km">—</strong></div>
            <div><span>Durata viaggio</span><strong id="pb-duration">—</strong></div>
            <div><span>Velocità max</span><strong id="pb-max-speed">—</strong></div>
          </div>
          <button class="playback-exit" onclick="exitHistory()">Esci dallo storico</button>
        </div>
        <div class="playback-main">
          <button id="pb-play" class="playback-play" onclick="togglePlayback()" aria-label="Avvia riproduzione">▶</button>
          <div class="playback-speed glass-pill" role="group" aria-label="Velocità di riproduzione">
            <button data-speed="1" class="active" onclick="setPlaybackSpeed(1)">1x</button>
            <button data-speed="2" onclick="setPlaybackSpeed(2)">2x</button>
            <button data-speed="5" onclick="setPlaybackSpeed(5)">5x</button>
            <button data-speed="10" onclick="setPlaybackSpeed(10)">10x</button>
          </div>
          <div class="playback-live">
            <strong id="pb-clock">--:--:--</strong>
            <span id="pb-current-speed">0 km/h</span>
          </div>
        </div>
        <input id="pb-slider" class="playback-slider" type="range" min="0" max="1000" step="1" value="0"
               aria-label="Posizione temporale" oninput="seekPlayback(this.value)">
        <div class="playback-foot">
          <div class="playback-dates glass-pill" role="group" aria-label="Giorno dello storico">
            <button data-range="today" class="active" onclick="setHistoryDate('today')">Oggi</button>
            <button data-range="yesterday" onclick="setHistoryDate('yesterday')">Ieri</button>
            <label>Data specifica <input id="pb-date" type="date" onchange="setHistoryDate('custom', this.value)"></label>
            <button class="tiny" onclick="exportHistory('gpx')">GPX</button>
            <button class="tiny" onclick="exportHistory('kml')">KML</button>
          </div>
          <span id="pb-points">—</span>
        </div>
      </section>
    </div>
__SPATIAL_SOC__
    <div class="tab-inner map-under">
      <div class="panel">
        <div class="row" style="margin-top:0">
          <input id="export-imei" placeholder="IMEI" style="width:190px">
          <input id="export-hours" type="number" min="1" max="2160" value="24"
                 style="width:80px" title="ore di storico">
          <button onclick="exportPositions('csv')">Posizioni CSV</button>
          <button onclick="exportPositions('xlsx')">Posizioni XLSX</button>
          <span class="sub">ore di storico da esportare</span>
        </div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Attività recenti</h2>
          <div class="row">
            <select id="activity-imei" style="min-width:210px"></select>
            <input id="activity-hours" type="number" min="1" max="360" value="24"
                   style="width:80px" title="ore">
            <button onclick="loadActivity()">Carica</button>
            <button onclick="exportTrips('xlsx')" title="Scarica i tragitti di tutta la flotta">Tragitti XLSX</button>
          </div>
        </div>
        <div class="row" style="margin-top:10px">
          <div class="kpi glass-card"><div class="label">Tragitti</div><div class="value" id="activity-trips">0</div></div>
          <div class="kpi glass-card"><div class="label">Soste</div><div class="value" id="activity-stops">0</div></div>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Tipo</th><th>Inizio</th><th>Fine</th><th>Durata</th>
          <th>Km</th><th>Velocita max</th></tr></thead>
          <tbody id="activity-body"></tbody>
        </table></div>
        <div class="empty" id="activity-empty" style="display:none">
          Nessun tragitto nelle ore indicate.
        </div>
      </div>
    </div>
  </section>

  <section id="tab-fleet" class="tab">
    <div class="tab-inner">
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Gestione flotta</h2>
          <div class="row">
            <button onclick="exportDataset('devices', 'csv')">CSV</button>
            <button onclick="exportDataset('devices', 'xlsx')">XLSX</button>
          </div>
        </div>
        <div class="scroll"><table>
          <thead><tr><th>Mezzo</th><th>IMEI</th><th>Stato</th><th>Link</th><th>Velocita</th>
          <th>Igni</th><th>Km</th><th>Comandi</th></tr></thead>
          <tbody id="fleet-full-body"></tbody>
        </table></div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Costi e carburante</h2>
          <div class="row">
            <input id="fuel-month" type="month">
            <button onclick="loadFuel()">Aggiorna</button>
            <button onclick="exportDataset('fuel', 'csv')">CSV</button>
            <button onclick="exportDataset('fuel', 'xlsx')">XLSX</button>
          </div>
        </div>
        <div class="row" style="margin-top:10px">
          <div class="kpi glass-card"><div class="label">Km</div><div class="value" id="fuel-km">0</div></div>
          <div class="kpi glass-card"><div class="label">Litri stimati</div><div class="value" id="fuel-liters">0</div></div>
          <div class="kpi glass-card"><div class="label">Costo</div><div class="value" id="fuel-cost">0</div></div>
          <div class="kpi glass-card"><div class="label">Cali anomali</div><div class="value" id="fuel-drops">0</div></div>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Mezzo</th><th>Km</th><th>Consumo</th><th>Litri</th><th>Costo</th>
          <th>Minimo (h)</th><th>Cali (L)</th></tr></thead>
          <tbody id="fuel-body"></tbody>
        </table></div>
        <div class="sub" style="margin-top:8px">
          Stima dichiarata: consumo per mezzo o di flotta e ore di minimo; il
          costo usa il prezzo configurato. I cali a motore spento sono sospetti.
        </div>
      </div>
    </div>
  </section>

  <section id="tab-census" class="tab">
    <div class="tab-inner">
      <div class="panel">
        <h2>Censimento dispositivi</h2>
        <div class="scroll"><table>
          <thead><tr><th>IMEI</th><th>Stato</th><th>Modello</th><th>Targa</th>
          <th>Primo contatto</th><th>Ultimo contatto</th><th>Azioni</th></tr></thead>
          <tbody id="census-body"></tbody>
        </table></div>
      </div>
      <div class="panel">
        <h2>Provisioning</h2>
        <div class="row">
          <input id="p_imei" placeholder="IMEI" style="width:180px">
          <input id="p_host" value="__PUBLIC_HOST__" placeholder="host" style="width:200px">
          <input id="p_port" value="__PUBLIC_PORT__" placeholder="porta" style="width:76px">
          <input id="p_apn" value="__APN__" placeholder="APN" style="width:190px">
          <button onclick="loadProvisioning()">Genera comandi</button>
          <button onclick="copyProvisioning()">Copia</button>
        </div>
        <pre id="prov"></pre>
      </div>
    </div>
  </section>

  <section id="tab-esg" class="tab">
    <div class="tab-inner">
      <div class="report-quick" id="report-quick" hidden>
        <div class="report-quick-label">Ultimo report <strong id="report-quick-period">&mdash;</strong></div>
        <div class="report-quick-actions">
          <button class="ok" onclick="openLatestSnapshotReport()">Apri report</button>
          <button onclick="downloadLatestSnapshotPdf()">Scarica PDF</button>
        </div>
      </div>
      <div class="kpis">
        <div class="kpi glass-card"><div class="label">Km nel periodo</div><div class="value" id="esg-km">0</div></div>
        <div class="kpi glass-card"><div class="label">Litri stimati</div><div class="value" id="esg-liters">0</div></div>
        <div class="kpi glass-card"><div class="label">CO2 (kg)</div><div class="value" id="esg-co2" style="color:var(--warn)">0</div></div>
        <div class="kpi glass-card"><div class="label">CO2 per km</div><div class="value" id="esg-perkm">0</div></div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Emissioni per periodo</h2>
          <div class="row">
            <select id="esg-days" onchange="loadEsg()">
              <option value="7">7 giorni</option>
              <option value="30" selected>30 giorni</option>
              <option value="90">90 giorni</option>
            </select>
            <button onclick="loadEsg()">Aggiorna</button>
          </div>
        </div>
        <canvas id="esgChart" height="150"></canvas>
        <div class="sub" id="esg-note" style="margin-top:10px"></div>
      </div>
      <div class="panel">
        <h2>Dettaglio per mezzo</h2>
        <div class="scroll"><table>
          <thead><tr><th>Mezzo</th><th>IMEI</th><th>Km</th><th>Litri stimati</th>
          <th>CO2 kg</th><th>g/km</th><th>Giorni con dati</th><th>Parametri</th></tr></thead>
          <tbody id="esg-body"></tbody>
        </table></div>
        <div class="empty" id="esg-empty" style="display:none">Nessun chilometraggio CAN nel periodo.</div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Snapshot mensili</h2>
          <div class="row">
            <input id="snap-month" placeholder="YYYY-MM" style="width:110px">
            <button onclick="createSnapshot()">Chiudi mese</button>
            <button onclick="loadSnapshots()">Aggiorna</button>
          </div>
        </div>
        <div class="scroll" style="margin-top:10px"><table id="snap-table" class="table-cards">
          <thead><tr><th>Periodo</th><th>Creato</th><th>Da</th><th>Impronta</th><th>Report</th></tr></thead>
          <tbody id="snap-body"></tbody>
        </table></div>
        <div class="sub" id="snap-note" style="margin-top:8px"></div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Chiavi di firma</h2>
          <div class="row">
            <button onclick="loadKeys()">Aggiorna</button>
            <button class="danger" id="rotate-key" style="display:none" onclick="rotateKey()">Ruota chiave</button>
          </div>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Impronta</th><th>Creata</th><th>Da</th><th>Stato</th>
          <th>Snapshot</th></tr></thead>
          <tbody id="keys-body"></tbody>
        </table></div>
        <div class="sub" style="margin-top:8px">
          Gli snapshot chiusi restano verificabili con la chiave che li ha firmati.
        </div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Link dei report</h2>
          <div class="row">
            <input id="link-hours" type="number" min="1" max="720" value="72"
                   style="width:90px" title="ore di validita">
            <input id="link-max" type="number" min="1" max="1000" value="25"
                   style="width:80px" title="aperture massime">
            <button onclick="createLinkForSelected()">Crea link</button>
            <button onclick="loadLinks()">Aggiorna</button>
          </div>
        </div>
        <div class="row" style="margin-top:10px">
          <label class="sub" for="link-snapshot">Snapshot</label>
          <select id="link-snapshot" onchange="loadLinks()" style="min-width:220px"></select>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Creato</th><th>Scade</th><th>Da</th><th>Aperture</th>
          <th>Stato</th><th></th></tr></thead>
          <tbody id="link-body"></tbody>
        </table></div>
        <div class="sub" style="margin-top:8px">
          Chi apre il link vede il solo report, fino alla scadenza o alla revoca.
        </div>
      </div>
    </div>
  </section>

  <section id="tab-maintenance" class="tab">
    <div class="tab-inner">
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Interventi e scadenze</h2>
          <div class="row">
            <button onclick="loadMaintenance()">Aggiorna</button>
            <button onclick="exportDataset('maintenance', 'csv')">CSV</button>
            <button onclick="exportDataset('maintenance', 'xlsx')">XLSX</button>
          </div>
        </div>
        <div class="row" style="margin-top:10px">
          <select id="m_imei" style="min-width:210px"></select>
          <select id="m_kind">
            <option>Tagliando</option><option>Gomme</option><option>Revisione</option>
            <option>Riparazione</option><option>Altro</option>
          </select>
          <input id="m_due_date" type="date" title="scadenza">
          <input id="m_due_km" type="number" min="0" placeholder="km" style="width:100px">
          <input id="m_note" placeholder="nota" style="width:170px">
          <input id="m_repeat_km" type="number" min="1" placeholder="ripeti km" style="width:110px">
          <input id="m_repeat_months" type="number" min="1" max="120" placeholder="ripeti mesi"
                 style="width:115px">
          <button class="ok" onclick="createMaintenance()">Pianifica</button>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Mezzo</th><th>Tipo</th><th>Scadenza</th><th>Km previsti</th>
          <th>Note</th><th>Ripete</th><th>Stato</th><th></th></tr></thead>
          <tbody id="maint-body"></tbody>
        </table></div>
        <div class="empty" id="maint-empty" style="display:none">Nessun intervento pianificato.</div>
        <div class="sub" style="margin-top:8px">
          Scadenza a data o a chilometraggio: "scaduto" compare quando una
          delle due e' superata. Il completamento resta nello storico.
        </div>
      </div>
    </div>
  </section>

  <section id="tab-soluzioni" class="tab">
    <div class="tab-inner">
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Pacchetto e verticale</h2>
          <div class="row">
            <select id="sol-vertical">
              <option value="trasporti">Trasporti e logistica</option>
            </select>
            <select id="sol-connectivity">
              <option value="4g">Connettività 4G</option>
              <option value="2g">Connettività 2G</option>
              <option value="swiss_global">Svizzera + mappe globali</option>
            </select>
            <select id="sol-maps">
              <option value="osm">Mappe OpenStreetMap</option>
              <option value="google">Mappe Google</option>
              <option value="swiss">Mappe Svizzera</option>
            </select>
            <button class="ok" onclick="saveSolution()">Salva</button>
          </div>
        </div>
        <div class="sub" style="margin-top:8px">
          La scelta vale per il cliente dell'utente e viene usata come riferimento
          in demo e provisioning. Connettività e mappe non cambiano il SIM o il
          dispositivo installato: restano dati di configurazione del servizio.
        </div>
      </div>
      <div class="panel">
        <h2>Servizi della piattaforma</h2>
        <div class="sub" id="sol-status" style="white-space:pre-line;margin-top:6px"></div>
      </div>
      <div class="panel">
        <h2>Moduli opzionali</h2>
        <div class="sub" id="my-contract" style="margin-top:6px">Contratto: verticale e pacchetto non ancora configurati.</div>
        <div class="sub" id="my-vehicle-types" style="margin-top:4px">Mezzi posseduti: non indicati.</div>
        <div class="sub" id="my-modules-status" style="margin-top:6px">Lettura dei moduli in corso.</div>
        <div class="row" style="margin-top:10px" id="my-modules-form">
          <label class="sub"><input type="checkbox" id="req-tachigrafo"> tachigrafo</label>
          <label class="sub"><input type="checkbox" id="req-esg"> report ESG</label>
          <label class="sub"><input type="checkbox" id="req-soc"> centro SOC</label>
          <label class="sub"><input type="checkbox" id="req-video"> video</label>
          <label class="sub"><input type="checkbox" id="req-rifornimenti"> rifornimenti</label>
          <label class="sub"><input type="checkbox" id="req-sicurezza"> sicurezza</label>
          <label class="sub"><input type="checkbox" id="req-missioni"> missioni e consegne</label>
          <input id="req-notes" placeholder="nota per l'amministratore (facoltativa)" style="width:260px">
          <button class="ok" onclick="requestModules()">Invia richiesta</button>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Moduli richiesti</th><th>Nota</th><th>Stato</th><th>Quando</th></tr></thead>
          <tbody id="my-module-requests"></tbody>
        </table></div>
        <div class="sub" style="margin-top:8px">
          La richiesta non attiva nulla: viene registrata e l'amministratore
          della piattaforma decide se abilitare il modulo. Finche' resta spento,
          le funzioni del modulo rispondono con un permesso negato.
        </div>
      </div>
    </div>
  </section>

  <section id="tab-guida" class="tab">
    <div class="tab-inner">
      <div class="kpis">
        <div class="kpi glass-card"><div class="label">Eventi 24h</div><div class="value" id="driving-events">0</div></div>
        <div class="kpi glass-card"><div class="label">Accelerazioni</div><div class="value" id="driving-accel" style="color:var(--warn)">0</div></div>
        <div class="kpi glass-card"><div class="label">Frenate</div><div class="value" id="driving-brake" style="color:var(--bad)">0</div></div>
        <div class="kpi glass-card"><div class="label">Punteggio migliore</div><div class="value" id="driving-score">—</div></div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Stile di guida</h2>
          <div class="row">
            <input id="driver-name" placeholder="nome autista" style="width:150px">
            <input id="driver-badge" placeholder="badge iButton" style="width:130px">
            <select id="driver-tenant" style="display:none;width:150px"></select>
            <button class="ok" onclick="addDriver()">Aggiungi</button>
            <button onclick="loadDriving()">Aggiorna</button>
          </div>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Quando</th><th>Mezzo</th><th>Autista</th><th>Evento</th>
          <th>Velocità</th></tr></thead>
          <tbody id="driving-body"></tbody>
        </table></div>
        <div class="empty" id="driving-empty" style="display:none">Nessun evento brusco nelle ultime 24 ore.</div>
        <div class="sub" id="driving-drivers" style="margin-top:8px"></div>
        <div class="sub" style="margin-top:8px">
          Frenate e accelerazioni sono calcolate dalle variazioni di velocità
          delle posizioni registrate, con soglie configurabili. L'autista
          arriva dal badge iButton se `DEVICEHUB_DRIVER_IO_ID` è impostato.
        </div>
      </div>
    </div>
  </section>

  <section id="tab-safety" class="tab">
    <div class="tab-inner">
      <div class="kpis">
        <div class="kpi glass-card"><div class="label">Controlli</div><div class="value" id="safety-total">0</div></div>
        <div class="kpi glass-card"><div class="label">Conformi</div><div class="value" id="safety-ok" style="color:var(--ok)">0</div></div>
        <div class="kpi glass-card"><div class="label">Non conformi</div><div class="value" id="safety-bad" style="color:var(--bad)">0</div></div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Sicurezza sul lavoro</h2>
          <button onclick="loadSafety()">Aggiorna</button>
        </div>
        <div class="row" style="margin-top:10px">
          <select id="s_imei" style="min-width:210px"></select>
          <select id="s_kind">
            <option>Cinture</option><option>Limiti di velocita</option>
            <option>Carico e masse</option><option>Documenti</option>
            <option>Dispositivi di protezione</option><option>Altro</option>
          </select>
          <label class="sub"><input type="checkbox" id="s_compliant" checked> conforme</label>
          <input id="s_note" placeholder="nota" style="width:230px">
          <button class="ok" onclick="createSafetyCheck()">Registra</button>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Quando</th><th>Mezzo</th><th>Controllo</th><th>Esito</th>
          <th>Nota</th><th>Operatore</th></tr></thead>
          <tbody id="safety-body"></tbody>
        </table></div>
        <div class="empty" id="safety-empty" style="display:none">Nessun controllo registrato.</div>
        <div class="sub" style="margin-top:8px">
          Una non conformita apre un allarme SAFETY nella scheda SOC. Il
          controllo e' una registrazione operatore, non una lettura del mezzo.
        </div>
      </div>
    </div>
  </section>

  <section id="tab-branding" class="tab">
    <div class="tab-inner">
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Branding del report</h2>
          <div class="row">
            <button onclick="loadBranding()">Aggiorna</button>
            <button onclick="previewBrandingPdf()">Anteprima PDF</button>
            <button class="ok" onclick="saveBranding()">Salva</button>
          </div>
        </div>
        <div class="row" style="margin-top:10px">
          <label class="sub" for="brand-name">Nome</label>
          <input id="brand-name" placeholder="nome mostrato nel PDF" style="width:240px">
          <label class="sub" for="brand-color">Colore</label>
          <input id="brand-color" type="color" value="#0e7490"
                 style="width:60px;height:34px;padding:2px">
        </div>
        <div class="row" style="margin-top:10px">
          <input id="brand-logo" type="file" accept="image/png,image/jpeg"
                 aria-label="Logo aziendale (PNG o JPEG, fino a 512 KB)">
          <button onclick="uploadBrandLogo()">Carica logo</button>
          <button class="danger" onclick="removeBrandLogo()">Rimuovi logo</button>
          <span class="sub" id="brand-logo-note"></span>
        </div>
        <div class="sub" style="margin-top:8px">
          Logo fino a 512 KB (PNG o JPEG). Nome, colore e logo valgono per il
          cliente dell'utente e finiscono nel PDF del report. L'anteprima usa
          nome e colore scritti nei campi, anche se non ancora salvati.
        </div>
        <div class="row" style="margin-top:16px">
          <label class="sub" for="brand-bg-url">Sfondo</label>
          <input id="brand-bg-url" placeholder="https://... oppure /statici/sfondo.jpg"
                 style="width:300px" oninput="previewBrandBackground(this.value.trim())">
          <button onclick="saveBrandBackground()">Salva URL</button>
        </div>
        <div class="row" style="margin-top:8px">
          <input id="brand-bg-file" type="file" accept="image/png,image/jpeg,image/webp"
                 aria-label="Immagine di sfondo (PNG, JPEG o WebP)">
          <button onclick="uploadBrandBackground()">Carica sfondo</button>
          <button onclick="setBrandBackgroundMode('default')">Usa predefinito</button>
          <button class="danger" onclick="setBrandBackgroundMode('none')">Nessuno sfondo</button>
          <button id="brand-bg-restore" style="display:none"
                  onclick="reactivateBrandBackground()">Riattiva sfondo</button>
          <span class="sub" id="brand-bg-note"></span>
        </div>
        <div class="bg-preview" id="brand-bg-preview">
          <span class="bg-preview-chip">Anteprima sfondo</span>
        </div>
        <div class="sub" style="margin-top:6px">
          Sfondo della dashboard, del report e della pagina di verifica del
          cliente: un URL (http, percorso statico o data:image) oppure
          un'immagine PNG, JPEG o WebP fino a 1,5 MB. "Usa predefinito"
          eredita lo sfondo del server; "Nessuno sfondo" lascia il tema pulito.
        </div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Destinatari allarmi</h2>
          <div class="row">
            <button onclick="loadNotificationSettings()">Aggiorna</button>
            <button class="ok" onclick="saveNotificationSettings()">Salva</button>
          </div>
        </div>
        <div class="row" style="margin-top:10px">
          <label class="sub" for="notify-emails">Email</label>
          <input id="notify-emails" placeholder="uno@cliente.it, due@cliente.it"
                 style="width:330px">
        </div>
        <div class="row" style="margin-top:8px">
          <label class="sub" for="notify-phones">SMS</label>
          <input id="notify-phones" placeholder="+39333..., +39334..."
                 style="width:330px">
        </div>
        <div class="sub" id="notify-channels" style="margin-top:8px"></div>
        <div class="sub" style="margin-top:8px">
          Se vuoti valgono i destinatari globali. Valgono solo per gli allarmi
          del cliente dell'utente; ogni canale ha un intervallo minimo tra due
          messaggi per lo stesso allarme. In demo l'email usa l'anteprima
          locale e SMS/voce restano nell'outbox senza traffico esterno.
        </div>
      </div>
    </div>
  </section>

  <section id="tab-soc" class="tab">
    <div class="tab-inner">
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Allarmi</h2>
          <div class="row">
            <label class="sub"><input type="checkbox" id="soc-open" checked onchange="loadAlerts()"> solo aperti</label>
            <button onclick="exportDataset('alerts', 'csv')">CSV</button>
            <button onclick="exportDataset('alerts', 'xlsx')">XLSX</button>
            <button onclick="loadAlerts()">Aggiorna</button>
          </div>
        </div>
        <div class="soc-filters glass-pill" id="soc-filters" role="group" aria-label="Filtri rapidi allarmi">
          <button type="button" class="soc-chip active" data-soc-filter="all" aria-pressed="true"
                  onclick="setSocFilter('all')">Tutti <span class="soc-chip-count" data-soc-count="all">0</span></button>
          <button type="button" class="soc-chip" data-soc-filter="critical" aria-pressed="false"
                  onclick="setSocFilter('critical')">Critici <span class="soc-chip-count" data-soc-count="critical">0</span></button>
          <button type="button" class="soc-chip" data-soc-filter="sos" aria-pressed="false"
                  onclick="setSocFilter('sos')">SOS <span class="soc-chip-count" data-soc-count="sos">0</span></button>
          <button type="button" class="soc-chip" data-soc-filter="jamming" aria-pressed="false"
                  onclick="setSocFilter('jamming')">Jamming <span class="soc-chip-count" data-soc-count="jamming">0</span></button>
          <button type="button" class="soc-chip" data-soc-filter="hours" aria-pressed="false"
                  onclick="setSocFilter('hours')">Fuori orario <span class="soc-chip-count" data-soc-count="hours">0</span></button>
        </div>
        <div class="scroll" style="margin-top:4px"><table id="soc-table" class="table-cards">
          <thead><tr><th>#</th><th>Ora</th><th>Mezzo</th><th>Tipo</th><th>Gravita</th>
          <th>Dettaglio</th><th>Presa in carico</th></tr></thead>
          <tbody id="soc-body"></tbody>
        </table></div>
        <div class="empty" id="soc-empty" hidden>Nessun allarme aperto.</div>
      </div>
      <div class="panel">
        <h2>Audit comandi</h2>
        <div class="scroll"><table>
          <thead><tr><th>Ora</th><th>IMEI</th><th>Azione</th><th>Comando</th>
          <th>Esito</th><th>Operatore</th></tr></thead>
          <tbody id="audit-body"></tbody>
        </table></div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Outbox notifiche</h2>
          <button onclick="loadNotificationOutbox()">Aggiorna</button>
        </div>
        <div class="sub" id="outbox-channels" style="margin-top:8px"></div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Ora</th><th>Canale</th><th>Stato</th><th>Destinatari</th>
          <th>Messaggio</th></tr></thead>
          <tbody id="outbox-body"></tbody>
        </table></div>
        <div class="empty" id="outbox-empty" style="display:none">
          Nessuna notifica: l'outbox si popola al primo allarme.
        </div>
        <div class="sub" style="margin-top:8px">
          In demo l'email viene inviata a Mailpit/MailHog se disponibile, oppure
          resta in anteprima; SMS e voce simulati restano qui senza consumare
          credito e senza chiamare numeri reali.
        </div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Zone (geofence)</h2>
          <button onclick="loadGeofences(true)">Aggiorna</button>
        </div>
        <div class="row" style="margin-top:10px">
          <select id="g_shape" onchange="updateGeofenceShape()" title="tipo di recinto">
            <option value="circle">Cerchio</option>
            <option value="polygon">Poligono area</option>
            <option value="line">Linea di confine</option>
          </select>
          <input id="g_name" placeholder="nome zona" style="width:170px">
          <span id="g_circle_fields" class="row">
            <input id="g_lat" type="number" step="0.000001" placeholder="latitudine" style="width:130px">
            <input id="g_lon" type="number" step="0.000001" placeholder="longitudine" style="width:130px">
            <input id="g_radius" type="number" min="25" max="50000" value="500"
                   style="width:90px" title="raggio in metri">
            <button onclick="geofenceFromMap()">Dal centro mappa</button>
          </span>
          <label class="sub"><input type="checkbox" id="g_click"> clic sulla mappa</label>
        </div>
        <div class="row" style="margin-top:10px">
          <button id="g_draw_start" onclick="startGeofenceDrawing()">Disegna sulla mappa</button>
          <button id="g_draw_finish" onclick="finishGeofenceDrawing()" disabled>Chiudi disegno</button>
          <button id="g_draw_cancel" onclick="cancelGeofenceDrawing()" disabled>Annulla</button>
          <span id="g_draw_hint" class="sub">Per il poligono servono almeno 3 punti; per la linea 2.</span>
        </div>
        <div class="row" style="margin-top:6px">
          <span id="g_draw_summary" class="sub"></span>
        </div>
        <div class="row" style="margin-top:6px">
          <textarea id="g_geometry" class="sub" readonly rows="2"
                    title="Coordinate riportate dal disegno sulla mappa"
                    placeholder="Le coordinate disegnate compaiono qui."
                    style="flex:1; min-width:240px; resize:vertical; font-family:ui-monospace,monospace"></textarea>
        </div>
        <div class="row" style="margin-top:10px">
          <label class="sub"><input type="checkbox" id="g_schedule"> fasce orarie</label>
          <label class="sub"><input type="checkbox" id="g_weekdays" checked> Lun–Ven</label>
          <label class="sub"><input type="checkbox" id="g_weekend"> weekend intero</label>
          <label class="sub">dalle <input id="g_from" type="time" value="18:00" style="width:100px"></label>
          <label class="sub">alle <input id="g_to" type="time" value="08:00" style="width:100px"></label>
          <select id="g_tz" title="fuso orario del cantiere">
            <option value="Europe/Rome">Europe/Rome</option>
            <option value="Europe/Zurich">Europe/Zurich</option>
            <option value="UTC">UTC</option>
          </select>
          <button class="ok" onclick="createGeofence()">Crea</button>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Nome</th><th>Tipo</th><th>Geometria</th><th>Allarmi attivi</th><th></th></tr></thead>
          <tbody id="geo-body"></tbody>
        </table></div>
        <div class="empty" id="geo-empty" style="display:none">Nessuna zona definita.</div>
        <div class="sub" style="margin-top:8px">
          Ingresso, uscita e attraversamento generano un allarme in questa scheda,
          via email e webhook. Le fasce orarie limitano gli allarmi alla chiusura
          del cantiere; senza fasce la zona e' sempre attiva. Le zone senza
          cliente valgono per tutti i mezzi; quelle di un cliente solo per i suoi.
        </div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Regole di notifica</h2>
          <button class="ok" onclick="saveAlertRules()">Salva</button>
        </div>
        <div class="row" style="margin-top:10px">
          <label class="sub"><input type="checkbox" id="rule-speed-on"> velocita oltre</label>
          <input id="rule-speed" type="number" min="1" max="300" value="90" style="width:80px"> km/h
          <label class="sub"><input type="checkbox" id="rule-theft-on"> furto oltre</label>
          <input id="rule-theft" type="number" min="1" max="200" value="5" style="width:70px"> km/h a motore spento
        </div>
        <div class="row" style="margin-top:10px">
          <label class="sub"><input type="checkbox" id="hours-on"> accensione fuori orario</label>
          <label class="sub"><input type="checkbox" id="hours-weekdays" checked> Lun–Ven</label>
          <label class="sub"><input type="checkbox" id="hours-weekend"> weekend</label>
          <label class="sub">dalle <input id="hours-from" type="time" value="08:00" style="width:100px"></label>
          <label class="sub">alle <input id="hours-to" type="time" value="18:00" style="width:100px"></label>
          <select id="hours-tz" title="fuso orario della fascia lavorativa">
            <option value="Europe/Rome">Europe/Rome</option>
            <option value="Europe/Zurich">Europe/Zurich</option>
            <option value="UTC">UTC</option>
          </select>
          <button class="ok" onclick="saveWorkHours()">Salva fascia</button>
        </div>
        <div class="sub" style="margin-top:8px">
          Il furto e' un'euristica: movimento con accensione spenta oltre la
          soglia. Le regole valgono per il cliente e aprono un allarme; i canali
          configurati (email, SMS, voce) lo notificano secondo l'outbox.
        </div>
      </div>
    </div>
  </section>

  <section id="tab-system" class="tab">
    <div class="tab-inner">
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Aggiornamenti piattaforma</h2>
          <div class="row">
            <button onclick="loadUpdates()">Aggiorna</button>
            <button class="ok" onclick="checkUpdates()">Verifica aggiornamenti</button>
          </div>
        </div>
        <div class="sub" style="margin-top:10px" id="update-status">
          Apri la verifica per leggere il canale di rilascio configurato.
        </div>
        <div class="sub" id="update-notes" style="white-space:pre-line;margin-top:6px"></div>
        <div class="row" style="margin-top:12px">
          <button class="danger" id="update-apply" style="display:none"
                  onclick="applyUpdate()">Aggiorna piattaforma</button>
        </div>
      </div>
      <div class="panel">
        <h2>Versione e configurazione</h2>
        <div class="sub" id="update-info" style="white-space:pre-line;margin-top:6px"></div>
        <div class="sub" style="margin-top:10px">
          Il pacchetto deve contenere la cartella `devicehub/` ed essere indicato
          da un manifest con versione e SHA-256. L'aggiornamento non tocca
          database, `.env` e archivio; dopo l'installazione il servizio si
          riavvia e la pagina si ricarica.
        </div>
      </div>
    </div>
  </section>

  <section id="tab-users" class="tab">
    <div class="tab-inner">
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Utenti e clienti</h2>
          <button onclick="loadUsers()">Aggiorna</button>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Utente</th><th>Nome</th><th>Cliente</th><th>Ruolo</th>
          <th>Stato</th><th>Ultimo accesso</th><th>Azioni</th></tr></thead>
          <tbody id="users-body"></tbody>
        </table></div>
        <div class="empty" id="users-empty" style="display:none">Nessun utente.</div>
      </div>
      <div class="panel" id="user-edit-panel" style="display:none">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Modifica utente <code id="ue-username"></code></h2>
          <button onclick="cancelUserEdit()">Chiudi</button>
        </div>
        <div class="row" style="margin-top:10px">
          <input id="ue_name" placeholder="nome e cognome" style="width:220px">
          <select id="ue_role">
            <option value="manager">manager</option>
            <option value="soc">soc</option>
            <option value="viewer">viewer</option>
            <option value="admin">admin</option>
          </select>
          <input id="ue_tenant" placeholder="cliente (vuoto = nessuno)" style="width:230px">
          <button class="ok" onclick="saveUserEdit()">Salva modifica</button>
        </div>
        <div class="sub" style="margin-top:8px">
          Il cliente decide quali mezzi vede l'utente: cambiarlo richiede un
          nuovo accesso. Non puoi cambiare il tuo ruolo ne' restare senza un
          amministratore attivo.
        </div>
      </div>
      <div class="panel">
        <h2>Nuovo utente</h2>
        <div class="row">
          <input id="u_username" placeholder="utente" style="width:150px">
          <input id="u_name" placeholder="nome e cognome" style="width:190px">
          <input id="u_password" type="password" placeholder="password (min 10)" style="width:190px">
          <select id="u_role">
            <option value="manager">manager</option>
            <option value="soc">soc</option>
            <option value="viewer">viewer</option>
            <option value="admin">admin</option>
          </select>
          <input id="u_tenant" placeholder="cliente (es. Trasporti Rossi)" style="width:210px">
          <button class="ok" onclick="createUser()">Crea</button>
        </div>
        <div class="sub" style="margin-top:10px">
          Chi crea un utente gli impone il cambio password al primo accesso.
          Un utente senza cliente vede solo i mezzi senza cliente assegnato.
        </div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Moduli opzionali dei clienti</h2>
          <button onclick="loadModuleAdmin()">Aggiorna</button>
        </div>
        <div class="row" style="margin-top:10px">
          <select id="module-tenant" onchange="loadTenantModules()"
                  aria-label="Cliente dei moduli"></select>
          <select id="module-vertical" onchange="applyModuleSuggestions()"
                  aria-label="Verticale del cliente"></select>
          <select id="module-package" aria-label="Pacchetto del cliente"></select>
        </div>
        <div class="row" style="margin-top:8px" id="module-checks">
          <label class="sub"><input type="checkbox" id="module-tachigrafo" data-module="tachigrafo"> tachigrafo</label>
          <label class="sub"><input type="checkbox" id="module-esg" data-module="esg"> report ESG</label>
          <label class="sub"><input type="checkbox" id="module-soc" data-module="soc"> centro SOC</label>
          <label class="sub"><input type="checkbox" id="module-video" data-module="video"> video</label>
          <label class="sub"><input type="checkbox" id="module-rifornimenti" data-module="rifornimenti"> rifornimenti</label>
          <label class="sub"><input type="checkbox" id="module-sicurezza" data-module="sicurezza"> sicurezza</label>
          <label class="sub"><input type="checkbox" id="module-missioni" data-module="missioni"> missioni e consegne</label>
          <button class="ok" onclick="saveTenantModules()">Salva cliente</button>
        </div>
        <div class="row" style="margin-top:8px" id="vehicle-checks">
          <label class="sub"><input type="checkbox" id="vehicle-mezzi_pesanti" data-vehicle="mezzi_pesanti"> mezzi pesanti</label>
          <label class="sub"><input type="checkbox" id="vehicle-furgoni" data-vehicle="furgoni"> furgoni</label>
          <label class="sub"><input type="checkbox" id="vehicle-imbarcazioni" data-vehicle="imbarcazioni"> barche / imbarcazioni</label>
          <label class="sub"><input type="checkbox" id="vehicle-bus_passeggeri" data-vehicle="bus_passeggeri"> bus / trasporto persone</label>
          <label class="sub"><input type="checkbox" id="vehicle-macchine_operatrici" data-vehicle="macchine_operatrici"> macchine operatrici / movimento terra</label>
          <label class="sub"><input type="checkbox" id="vehicle-auto_moto_altro" data-vehicle="auto_moto_altro"> auto / moto / altro</label>
        </div>
        <div class="sub" style="margin-top:8px">
          I moduli sono spenti finche' non vengono attivati qui: il cliente puo'
          solo inviare una richiesta. La manutenzione ordinaria resta nel
          pacchetto base. Scegliendo un verticale vengono pre-spuntati i moduli
          consigliati per quel settore, ma restano modificabili prima di salvare.
          Ogni modifica resta nell'audit amministrativo con autore e momento.
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Cliente</th><th>Richiesto da</th><th>Moduli</th>
          <th>Nota</th><th>Stato</th><th>Quando</th><th>Decisione</th></tr></thead>
          <tbody id="module-requests-body"></tbody>
        </table></div>
        <div class="empty" id="module-requests-empty" style="display:none">Nessuna richiesta.</div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Azioni amministrative</h2>
          <button onclick="loadAdminActions()">Aggiorna</button>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Quando</th><th>Chi</th><th>Azione</th><th>Oggetto</th>
          <th>Dettaglio</th></tr></thead>
          <tbody id="admin-audit-body"></tbody>
        </table></div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between">
          <h2 style="margin:0">Indirizzi bloccati dai link</h2>
          <button onclick="loadLinkBlocks()">Aggiorna</button>
        </div>
        <div class="scroll" style="margin-top:10px"><table>
          <thead><tr><th>Indirizzo</th><th>Tentativi</th><th>Primo</th>
          <th>Bloccato fino</th><th>Stato</th></tr></thead>
          <tbody id="blocks-body"></tbody>
        </table></div>
        <div class="empty" id="blocks-empty" style="display:none">Nessun indirizzo bloccato.</div>
        <div class="sub" style="margin-top:8px">
          Lo sblocco vale subito: tentativi e blocco ripartono da zero. Utile
          quando un cliente condiviso dietro NAT resta chiuso fuori.
        </div>
      </div>
    </div>
  </section>

  <section id="tab-missions" class="tab" data-view="operative">
    <div class="tab-inner">
      <div id="missions-content">
        <div class="panel">
          <div class="row" style="justify-content:space-between">
            <h2 style="margin:0">Missioni e tappe</h2>
            <button type="button" onclick="loadMissions()">Aggiorna</button>
          </div>
          <div class="sub" style="margin-top:6px">
            Timeline delle tappe con stato da attraversamenti geofence e storico;
            l'override manuale prevale. ETA e distanza restano informative, senza routing stradale.
          </div>
          <div class="mission-form-grid">
            <label class="sub" for="mission-imei">Mezzo</label>
            <select id="mission-imei"></select>
            <label class="sub" for="mission-name">Nome missione</label>
            <input id="mission-name" placeholder="Consegne del giorno">
            <label class="sub" for="mission-start">Partenza prevista</label>
            <input id="mission-start" type="datetime-local">
            <label class="sub" for="mission-notes">Note</label>
            <input id="mission-notes" placeholder="facoltative">
          </div>
          <div id="mission-stops" class="mission-stops"></div>
          <div class="row" style="margin-top:8px">
            <button type="button" onclick="addMissionStopRow()">Aggiungi tappa</button>
            <button type="button" class="ok" onclick="createMission()">Crea missione</button>
          </div>
        </div>
        <div class="panel">
          <h2>Timeline missioni</h2>
          <div id="missions-list" class="missions-list"></div>
          <div class="empty" id="missions-empty" style="display:none">Nessuna missione registrata.</div>
        </div>
      </div>
    </div>
  </section>

  __PENDING_TABS__

  <div class="panel">
    <h2>Log</h2>
    <div id="log">pronto.</div>
  </div>
</main>
</div>
</div>

<nav class="dock" aria-label="Navigazione principale">
  <button class="active" data-tab="tab-dashboard" onclick="showTab('tab-dashboard', this)"><span class="ico" aria-hidden="true">@@ICON:dashboard@@</span>Dashboard</button>
  <button data-tab="tab-map" onclick="showTab('tab-map', this)"><span class="ico" aria-hidden="true">@@ICON:map@@</span>Mappa</button>
  <button data-tab="tab-fleet" onclick="showTab('tab-fleet', this)"><span class="ico" aria-hidden="true">@@ICON:fleet@@</span>Flotta</button>
  <button data-tab="tab-census" onclick="showTab('tab-census', this)"><span class="ico" aria-hidden="true">@@ICON:census@@</span>Censimento</button>
  <button data-tab="tab-esg" onclick="showTab('tab-esg', this)"><span class="ico" aria-hidden="true">@@ICON:report@@</span>ESG</button>
  <button data-tab="tab-maintenance" onclick="showTab('tab-maintenance', this)"><span class="ico" aria-hidden="true">@@ICON:maintenance@@</span>Manutenzione</button>
  <button data-tab="tab-dossier" onclick="showTab('tab-dossier', this)"><span class="ico" aria-hidden="true">@@ICON:dossier@@</span>Fascicolo</button>
  <button data-tab="tab-soc" onclick="showTab('tab-soc', this)"><span class="ico" aria-hidden="true">@@ICON:soc@@</span>SOC</button>
  <button data-tab="tab-video" onclick="showTab('tab-video', this)"><span class="ico" aria-hidden="true">@@ICON:video@@</span>Video</button>
  <button data-tab="tab-logistics" onclick="showTab('tab-logistics', this)"><span class="ico" aria-hidden="true">@@ICON:logistics@@</span>Logistica</button>
  <button data-tab="tab-missions" id="dock-missions" style="display:none" onclick="showTab('tab-missions', this)"><span class="ico" aria-hidden="true">@@ICON:missions@@</span>Missioni</button>
  <button data-tab="tab-compliance" onclick="showTab('tab-compliance', this)"><span class="ico" aria-hidden="true">@@ICON:compliance@@</span>Tachigrafo</button>
  <button data-tab="tab-branding" onclick="showTab('tab-branding', this)"><span class="ico" aria-hidden="true">@@ICON:branding@@</span>Branding</button>
  <button data-tab="tab-guida" onclick="showTab('tab-guida', this)"><span class="ico" aria-hidden="true">@@ICON:driving@@</span>Guida</button>
  <button data-tab="tab-soluzioni" onclick="showTab('tab-soluzioni', this)"><span class="ico" aria-hidden="true">@@ICON:solutions@@</span>Soluzioni</button>
  <button data-tab="tab-safety" onclick="showTab('tab-safety', this)"><span class="ico" aria-hidden="true">@@ICON:safety@@</span>Sicurezza</button>
  <button data-tab="tab-system" id="dock-system" style="display:none" onclick="showTab('tab-system', this)"><span class="ico" aria-hidden="true">@@ICON:system@@</span>Sistema</button>
  <button data-tab="tab-users" id="dock-users" style="display:none" onclick="showTab('tab-users', this)"><span class="ico" aria-hidden="true">@@ICON:users@@</span>Utenti</button>
</nav>
<div id="toast-stack" class="toast-stack" role="region" aria-label="Notifiche" aria-live="polite"></div>
<div id="command-palette" class="command-palette" role="dialog" aria-modal="true"
     aria-labelledby="command-title" aria-hidden="true">
  <div class="command-card glass-modal" role="document">
    <div class="command-head">
      <span class="command-kbd" aria-hidden="true">⌘K</span>
      <h2 id="command-title" class="sr-only">Cerca un mezzo</h2>
      <input id="command-input" type="text" role="combobox" autocomplete="off"
             spellcheck="false" aria-autocomplete="list" aria-expanded="false"
             aria-controls="command-results" aria-activedescendant=""
             placeholder="Cerca per targa, modello o IMEI…">
      <button type="button" class="command-close" onclick="closeCommandPalette()"
              aria-label="Chiudi ricerca">&times;</button>
    </div>
    <div id="command-results" class="command-results" role="listbox" aria-label="Mezzi trovati"></div>
    <div class="command-foot">
      <span aria-hidden="true"><kbd>↑</kbd><kbd>↓</kbd> naviga</span>
      <span aria-hidden="true"><kbd>Invio</kbd> apri</span>
      <span aria-hidden="true"><kbd>Esc</kbd> chiudi</span>
      <span id="command-count" class="command-count" role="status" aria-live="polite">0 risultati</span>
    </div>
  </div>
</div>
<div id="modal" class="modal">
  <div class="modal-card glass-modal">
    <h3 id="modal-title"></h3>
    <div id="modal-body" class="sub"></div>
    <input id="modal-input" style="display:none;width:100%;margin-top:10px">
    <div class="row" style="justify-content:flex-end;margin-top:16px">
      <button onclick="modalCancel()">Annulla</button>
      <button class="ok" id="modal-ok" onclick="modalConfirm()">Conferma</button>
    </div>
  </div>
</div>

<script>
const TOKEN_KEY = 'devicehub_token';
// Chiave Google Maps JavaScript API configurata sul server (vuota = OSM).
const GOOGLE_MAPS_KEY = __GOOGLE_MAPS_KEY__;
let devices = [];
let lastApiLatencyMs = null;
let commandResults = [];
let commandIndex = 0;
let commandReturnFocus = null;
let map = null;
let mapZoomControl = null;
let baseLayer = null;
let googleMap = null;
let googleTrafficLayer = null;
let googleMapsPromise = null;
let googleMapFailed = false;
let googleMapEnabled = false;
let googleMapType = 'roadmap';
let googleSyncFrame = 0;
let googleSyncCenter = null;
let googleSyncZoom = null;
let markers = {};
let track = null;
let geofences = [];
let geofenceLayer = null;
let geofencesFetchedAt = 0;
let geofencesPromise = null;
let geofenceDraftLayer = null;
let geofenceDraft = [];
let geofenceCircle = null;
let geofenceDrawing = false;
let playback = {
  active: false, imei: null, date: null, points: [], stats: null,
  stops: [], playing: false, progress: 0, speed: 1, raf: 0,
  lastFrame: 0, request: 0, layers: null, marker: null,
  line: null, casing: null
};
const LAST_VIEW_KEY = 'dh_last_view';
const PLAYBACK_PREFS_KEY = 'dh_playback_prefs';
const RESTORABLE_TABS = [
  'tab-dashboard', 'tab-map', 'tab-fleet', 'tab-census', 'tab-soc', 'tab-esg',
  'tab-maintenance', 'tab-dossier', 'tab-video', 'tab-logistics',
  'tab-missions', 'tab-compliance', 'tab-branding', 'tab-guida',
  'tab-soluzioni', 'tab-safety'
];

// Preferenze locali: ogni accesso e' protetto, cosi' la navigazione privata
// restrittiva non interrompe la dashboard.
function readUserPref(key) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : null;
  } catch (error) { return null; }
}

function writeUserPref(key, value) {
  try { localStorage.setItem(key, JSON.stringify(value)); } catch (error) {}
}

function savedPlaybackPrefs() {
  const prefs = readUserPref(PLAYBACK_PREFS_KEY);
  return prefs && typeof prefs === 'object' ? prefs : {};
}

function restoreUserPreferences() {
  const view = readUserPref(LAST_VIEW_KEY);
  if (typeof view === 'string' && RESTORABLE_TABS.indexOf(view) !== -1 &&
      document.getElementById(view) && !tabIsHidden(view)) {
    showTab(view, document.querySelector('.dock [data-tab="' + view + '"]'));
  }
  const prefs = savedPlaybackPrefs();
  const speed = Number(prefs.speed);
  if ([1, 2, 5, 10].indexOf(speed) !== -1) setPlaybackSpeed(speed);
  if (prefs.kind === 'today') markPlaybackDate('today', localDay(0));
  else if (prefs.kind === 'yesterday') markPlaybackDate('yesterday', localDay(-1));
  else if (prefs.kind === 'custom' && /^\\d{4}-\\d{2}-\\d{2}$/.test(String(prefs.date || ''))) {
    markPlaybackDate('custom', prefs.date);
  }
}

let selectedImei = null;
let followImei = null;
let mapFilter = 'all';
let mapSpeedLimit = 90;
let mapSpeedLimitEnabled = false;
let mapSpeedLimitLoaded = false;
let currentUpdate = null;
let addressToken = 0;
const addressCache = {};
const zoneCache = {};
let mapAlertImeis = new Set();
let openAlertsCache = [];
let openAlertsFetchedAt = 0;
let openAlertsPromise = null;
let openMaintenanceCache = [];
let openMaintenanceFetchedAt = 0;
let openMaintenancePromise = null;
let refreshInFlight = null;
let solutionLoadedAt = 0;
let solutionPromise = null;
let dashboardDirty = false;
let fleetDirty = false;
let censusDirty = false;
let emergencyAlert = null;
let dismissedEmergencyAlert = null;
let charts = { speed: null, km: null };
let provisioningText = '';

function el(tag, props, children) {
  const node = document.createElement(tag);
  Object.entries(props || {}).forEach(function (entry) {
    const key = entry[0], value = entry[1];
    if (key === 'text') node.textContent = value;
    else if (key === 'class') node.className = value;
    else if (key.startsWith('on')) node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value);
  });
  [].concat(children || []).forEach(function (child) { if (child) node.appendChild(child); });
  return node;
}

function log(message, kind) {
  const box = document.getElementById('log');
  if (box.textContent === 'pronto.') box.textContent = '';
  box.appendChild(el('div', { class: kind || '', text: '[' + new Date().toLocaleTimeString('it-IT') + '] ' + message }));
  box.scrollTop = box.scrollHeight;
}

function saveToken() {
  const value = document.getElementById('token').value.trim();
  try {
    if (value) {
      localStorage.setItem(TOKEN_KEY, value);
      log('token salvato', 'okv');
      showToast('Token API salvato', 'success');
    } else {
      localStorage.removeItem(TOKEN_KEY);
      log('token rimosso');
      showToast('Token API rimosso', 'info');
    }
  } catch (error) {
    showToast('Token API non salvato: archivio locale non disponibile', 'error');
  }
  document.getElementById('token').value = '';
  refresh(true);
}

// Su telefono i comandi di servizio stanno in un menu a tendina: la topbar
// resta una riga con brand, orologio e pulsante dei comandi.
function toggleToolsMenu(event) {
  if (event) event.stopPropagation();
  const menu = document.getElementById('tools-menu');
  const toggle = document.getElementById('tools-toggle');
  if (!menu || !toggle) return;
  if (menu.classList.contains('open')) {
    closeToolsMenu(true);
    return;
  }
  menu.classList.add('open');
  toggle.setAttribute('aria-expanded', 'true');
  // Da tastiera il focus va al pannello comandi, mai subito al campo token.
  // Da mouse o tocco il focus resta dov'era; il token si raggiunge con Tab.
  if (!event || event.detail === 0) menu.focus();
}

function closeToolsMenu(restoreFocus) {
  const menu = document.getElementById('tools-menu');
  const toggle = document.getElementById('tools-toggle');
  if (!menu || !menu.classList.contains('open')) return;
  menu.classList.remove('open');
  if (toggle) toggle.setAttribute('aria-expanded', 'false');
  // Il focus torna al pulsante solo per Escape o chiusura esplicita dal
  // pulsante. Un clic esterno lascia il focus sulla destinazione scelta.
  if (toggle && restoreFocus) toggle.focus();
}

document.addEventListener('click', function (event) {
  const menu = document.getElementById('tools-menu');
  const toggle = document.getElementById('tools-toggle');
  if (!menu || !menu.classList.contains('open')) return;
  const path = typeof event.composedPath === 'function' ? event.composedPath() : [];
  if (menu.contains(event.target) || path.indexOf(menu) !== -1 ||
      (toggle && (toggle.contains(event.target) || path.indexOf(toggle) !== -1))) return;
  closeToolsMenu();
});

// Scorciatoie globali: Ctrl/Cmd+K apre la ricerca, R aggiorna i dati,
// Esc chiude nell'ordine l'elemento attivo piu' superficiale.
document.addEventListener('keydown', function (event) {
  const palette = document.getElementById('command-palette');
  const paletteOpen = !!palette && palette.classList.contains('open');
  if ((event.ctrlKey || event.metaKey) && !event.altKey &&
      String(event.key).toLowerCase() === 'k') {
    event.preventDefault();
    if (paletteOpen) closeCommandPalette();
    else openCommandPalette();
    return;
  }
  if (event.key === 'Escape') {
    if (paletteOpen) {
      event.preventDefault();
      closeCommandPalette();
      return;
    }
    const modal = document.getElementById('modal');
    if (modal && modal.classList.contains('open')) {
      event.preventDefault();
      modalCancel();
      return;
    }
    const menu = document.getElementById('tools-menu');
    if (menu && menu.classList.contains('open')) {
      event.preventDefault();
      closeToolsMenu(true);
      return;
    }
    const sidebar = document.getElementById('sidebar');
    if (sidebar && sidebar.classList.contains('open')) {
      toggleSidebar(false);
      return;
    }
    return;
  }
  if (String(event.key).toLowerCase() !== 'r' || event.ctrlKey || event.metaKey ||
      event.altKey || event.shiftKey) return;
  const target = event.target;
  if (target && target.closest &&
      target.closest('input, textarea, select, [contenteditable="true"]')) return;
  if (paletteOpen) return;
  const modal = document.getElementById('modal');
  if (modal && modal.classList.contains('open')) return;
  event.preventDefault();
  refresh(true);
});

// Avvisi dell'operatore: bip con la Web Audio API e messaggio con la Web
// Speech API, senza dipendenze esterne. Lo stato vale per il browser e per
// tutta la dashboard; il toggle sta nel menu dei comandi.
const AUDIO_KEY = 'dh_audio_alerts';
const ALERT_VOICE_LABELS = {
  SOS: 'SOS',
  JAMMING: 'disturbo GPS o GSM',
  UNPLUG: 'taglio alimentazione',
  THEFT: 'movimento a motore spento',
  FUEL_THEFT: 'calo carburante',
  IGNITION_OUT_OF_HOURS: 'accensione fuori orario',
  GEOFENCE_CROSS: 'attraversamento del confine',
  GEOFENCE_ENTER: 'ingresso nell area',
  GEOFENCE_EXIT: 'uscita dall area'
};
let audioAlertsEnabled = true;
try {
  if (localStorage.getItem(AUDIO_KEY) === '0') audioAlertsEnabled = false;
} catch (error) {}
let audioContext = null;
let announcedAlertId = null;
const AUDIO_ICON_ON = '@@ICON:bell@@';
const AUDIO_ICON_OFF = '@@ICON:bell-off@@';

function updateAudioToggle() {
  const button = document.getElementById('audio-toggle');
  if (!button) return;
  // Icona outline e etichetta restano in span e si aggiornano sul posto:
  // il menu non perde il nodo cliccato e resta aperto dopo il cambio stato.
  let iconHost = button.querySelector('.audio-icon');
  if (!iconHost) {
    iconHost = document.createElement('span');
    iconHost.className = 'ico audio-icon';
    iconHost.setAttribute('aria-hidden', 'true');
    button.insertBefore(iconHost, button.firstChild);
  }
  iconHost.innerHTML = audioAlertsEnabled ? AUDIO_ICON_ON : AUDIO_ICON_OFF;
  let label = button.querySelector('.audio-label');
  if (!label) {
    label = document.createElement('span');
    label.className = 'audio-label';
    button.appendChild(label);
  }
  label.textContent = audioAlertsEnabled ? 'Audio attivo' : 'Audio spento';
  button.setAttribute('aria-pressed', audioAlertsEnabled ? 'true' : 'false');
  button.setAttribute('aria-label', audioAlertsEnabled
    ? 'Disattiva avvisi sonori e vocali'
    : 'Attiva avvisi sonori e vocali');
  button.title = audioAlertsEnabled
    ? 'Avvisi sonori e vocali attivi: clic per silenziarli'
    : 'Avvisi sonori e vocali spenti: clic per riattivarli';
}

function ensureAudioContext() {
  const Ctor = window.AudioContext || window.webkitAudioContext;
  if (!Ctor) return null;
  if (!audioContext) audioContext = new Ctor();
  if (audioContext.state === 'suspended') {
    audioContext.resume().catch(function () {});
  }
  return audioContext;
}

function playToneSequence(frequencies) {
  const context = ensureAudioContext();
  if (!context) return;
  frequencies.forEach(function (frequency, index) {
    const oscillator = context.createOscillator();
    const gain = context.createGain();
    const start = context.currentTime + index * 0.24;
    oscillator.type = 'square';
    oscillator.frequency.value = frequency;
    gain.gain.setValueAtTime(0.0001, start);
    gain.gain.exponentialRampToValueAtTime(0.2, start + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, start + 0.19);
    oscillator.connect(gain);
    gain.connect(context.destination);
    oscillator.start(start);
    oscillator.stop(start + 0.2);
  });
}

function playAlertTone(severity) {
  if (!audioAlertsEnabled) return;
  playToneSequence(String(severity || '').toUpperCase() === 'CRITICAL'
    ? [880, 660, 880] : [660, 880]);
}

function playConfirmTone() {
  if (!audioAlertsEnabled) return;
  playToneSequence([520, 780]);
}

function cancelSpeech() {
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
}

function speakText(text) {
  if (!audioAlertsEnabled || !text || !('speechSynthesis' in window)) return;
  try {
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'it-IT';
    utterance.rate = 1;
    utterance.pitch = 1;
    window.speechSynthesis.speak(utterance);
  } catch (error) {}
}

function toggleAudioAlerts() {
  audioAlertsEnabled = !audioAlertsEnabled;
  try { localStorage.setItem(AUDIO_KEY, audioAlertsEnabled ? '1' : '0'); }
  catch (error) {}
  updateAudioToggle();
  if (audioAlertsEnabled) {
    playConfirmTone();
    speakText('Avvisi sonori e vocali attivi');
  } else {
    cancelSpeech();
  }
}

// Un allarme e' nuovo solo se il suo id supera quello gia' visto: al primo
// caricamento gli allarmi storici restano muti, poi CRITICAL e HIGH suonano.
function announceNewAlerts(alerts) {
  const list = (alerts || []).filter(function (alert) {
    return !alert.acknowledged_at;
  });
  const maxId = list.reduce(function (max, alert) {
    return Math.max(max, Number(alert.id) || 0);
  }, 0);
  if (announcedAlertId === null) { announcedAlertId = maxId; return; }
  const fresh = list.filter(function (alert) {
    const severity = String(alert.severity || '').toUpperCase();
    return (Number(alert.id) || 0) > announcedAlertId &&
      (severity === 'CRITICAL' || severity === 'HIGH');
  }).sort(function (a, b) {
    return (Number(a.id) || 0) - (Number(b.id) || 0);
  });
  announcedAlertId = Math.max(announcedAlertId, maxId);
  if (!fresh.length) return;
  cancelSpeech();
  fresh.slice(-3).forEach(function (alert) {
    const device = devices.find(function (item) { return item.imei === alert.imei; });
    const plate = device ? vehicleLabel(device)
      : (alert.plate || alert.imei || 'mezzo sconosciuto');
    const label = ALERT_VOICE_LABELS[alert.kind] ||
      String(alert.kind || 'allarme').toLowerCase();
    const severity = String(alert.severity || '').toUpperCase();
    playAlertTone(severity);
    speakText((severity === 'CRITICAL' ? 'Allarme critico ' : 'Allarme ') +
      label + ' rilevato sul mezzo ' + plate);
  });
}

// Conferma vocale dei comandi accettati (blocco motore, clacson).
function announceCommand(text, imei) {
  const device = devices.find(function (item) { return item.imei === imei; });
  const plate = device ? vehicleLabel(device) : imei;
  playConfirmTone();
  cancelSpeech();
  speakText(text + ' sul mezzo ' + plate);
}

const QUEUE_KEY = 'dh_pending_ops';

function readQueue() {
  try { return JSON.parse(localStorage.getItem(QUEUE_KEY) || '[]'); }
  catch (error) { return []; }
}

function updateOfflineBanner() {
  const box = document.getElementById('offline-banner');
  if (!box) return;
  const pending = readQueue().length;
  box.style.display = (navigator.onLine && !pending) ? 'none' : 'block';
  box.textContent = navigator.onLine
    ? pending + ' operazioni in attesa di invio: sincronizzazione automatica'
    : 'Offline: le nuove inserzioni restano sul dispositivo e partiranno al ritorno della connessione';
}

function writeQueue(items) {
  localStorage.setItem(QUEUE_KEY, JSON.stringify(items));
  updateOfflineBanner();
}

async function flushQueue() {
  if (!navigator.onLine) { updateOfflineBanner(); return; }
  const items = readQueue();
  if (!items.length) return;
  const remaining = [];
  let sent = 0;
  for (const item of items) {
    try {
      const headers = { 'Content-Type': 'application/json' };
      const token = localStorage.getItem(TOKEN_KEY);
      if (token) headers['X-Api-Key'] = token;
      const response = await fetch(item.path, {
        method: item.method, headers: headers, body: item.body
      });
      if (response.ok) { sent += 1; }
      else { remaining.push(item); }
    } catch (error) { remaining.push(item); }
  }
  writeQueue(remaining);
  if (sent) {
    toast(sent + ' operazioni sincronizzate', 'okv');
    refresh();
  }
}

function enqueue(path, method, body) {
  const items = readQueue();
  items.push({ path: path, method: method, body: body, at: Date.now() });
  writeQueue(items);
}

async function api(path, options) {
  const opts = options || {};
  const headers = Object.assign({}, opts.headers || {});
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) headers['X-Api-Key'] = token;
  if (opts.body) headers['Content-Type'] = 'application/json';
  const method = (opts.method || 'GET').toUpperCase();
  const queueable = method !== 'GET' && typeof opts.body === 'string' &&
    !path.startsWith('/auth/');
  if (queueable && !navigator.onLine) {
    enqueue(path, method, opts.body);
    return {
      ok: true, status: 202,
      json: async function () { return { status: 'queued' }; }
    };
  }
  const response = await fetch(path, Object.assign({}, opts, { headers: headers }));
  if (response.status === 401) {
    const error = new Error('sessione scaduta');
    error.status = 401;
    if (!window.__loginRedirect) {
      window.__loginRedirect = true;
      const next = window.location.pathname + window.location.search;
      window.location.href = '/login?next=' + encodeURIComponent(next);
    }
    throw error;
  }
  if (!response.ok) {
    let detail = 'HTTP ' + response.status;
    try { const body = await response.json(); if (body.detail) detail = body.detail; } catch (e) {}
    const error = new Error(detail);
    error.status = response.status;
    throw error;
  }
  return response;
}

function tabIsHidden(id) {
  const section = document.getElementById(id);
  if (!section) return true;
  if (section.hidden || section.style.display === 'none') return true;
  const buttons = document.querySelectorAll('[data-tab="' + id + '"]');
  if (buttons.length) {
    return Array.from(buttons).every(function (button) {
      return button.hidden || button.style.display === 'none';
    });
  }
  return false;
}

function showTab(id, button) {
  const target = document.getElementById(id);
  if (!target || tabIsHidden(id)) {
    if (id !== 'tab-dashboard') {
      const fallback = document.getElementById('tab-dashboard');
      if (fallback && !fallback.classList.contains('active')) {
        showTab('tab-dashboard', document.querySelector('.dock [data-tab="tab-dashboard"]'));
      }
    }
    return false;
  }
  // Le altre schede riaprono la presentazione classica; solo la mappa resta
  // nella vista spaziale finche' l'operatore non sceglie Vista classica.
  if (id !== 'tab-map' && document.body.classList.contains('spatial-mode')) {
    document.body.classList.remove('spatial-mode');
    document.body.classList.remove('spatial-no-soc');
    syncSpatialUi();
  }
  document.querySelectorAll('.tab').forEach(function (tab) { tab.classList.remove('active'); });
  document.querySelectorAll('.dock button, .side-nav button').forEach(function (item) { item.classList.remove('active'); });
  target.classList.add('active');
  if (button) {
    button.classList.add('active');
    if (button.offsetParent !== null) {
      button.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' });
    }
  }
  const sideButton = document.querySelector('.side-nav [data-tab="' + id + '"]');
  if (sideButton) sideButton.classList.add('active');
  const sideBox = document.getElementById('side-results');
  if (sideBox) { sideBox.classList.remove('open'); }
  toggleSidebar(false);
  document.body.classList.toggle('map-mode', id === 'tab-map');
  writeUserPref(LAST_VIEW_KEY, id);
  if (id === 'tab-dashboard') {
    if (dashboardDirty) renderDashboardView();
  }
  if (id === 'tab-map') {
    ensureMap(); renderMapMarkers(); fillActivityDevices(); renderMapPanels();
    renderMapFilterCounts(); loadMapAlerts(); loadGeofences();
    loadMapSpeedLimit();
    syncMapDetailsButton();
    // La scheda era display:none: Leaflet va riallineato alla nuova altezza.
    if (map) map.invalidateSize();
    requestAnimationFrame(function () { if (map) map.invalidateSize(); });
    setTimeout(function () { if (map) map.invalidateSize(); }, 180);
    ensureGoogleMap();
  }
  if (id === 'tab-fleet') {
    if (fleetDirty) {
      renderFleet(document.getElementById('fleet-full-body'), false);
      fleetDirty = false;
    }
    loadFuel();
  }
  if (id === 'tab-census') {
    if (censusDirty) {
      renderCensus();
      censusDirty = false;
    }
  }
  if (id === 'tab-soc') { loadAlerts(); loadAudit(); loadNotificationOutbox(); loadGeofences(); loadAlertRules(); loadWorkHours(); }
  if (id === 'tab-maintenance') { fillMaintenanceDevices(); loadMaintenance(); }
  if (id === 'tab-safety') { loadSafety(); }
  if (id === 'tab-guida') { loadDriving(); }
  if (id === 'tab-soluzioni') { loadSolution(); loadMyModules(); }
  if (id === 'tab-missions') { loadMissions(); }
  if (id === 'tab-esg') { loadEsg(); loadSnapshots(); loadKeys(); }
  if (id === 'tab-branding') { loadBranding(); loadNotificationSettings(); }
  if (id === 'tab-system') { loadUpdates(); }
  if (id === 'tab-users') { loadUsers(); loadAdminActions(); loadLinkBlocks(); loadModuleAdmin(); }
  return true;
}

function renderSideResults(term) {
  const box = document.getElementById('side-results');
  if (!box) return;
  const query = String(term || '').trim().toLowerCase();
  box.textContent = '';
  if (!query) { box.classList.remove('open'); return; }
  const matches = devices.filter(function (device) {
    return [device.plate, device.model, device.imei]
      .join(' ').toLowerCase().indexOf(query) >= 0;
  }).slice(0, 7);
  if (!matches.length) {
    box.appendChild(el('div', { class: 'side-empty', text: 'Nessun dispositivo trovato.' }));
  }
  matches.forEach(function (device) {
    const button = el('button', { type: 'button' }, [
      el('span', { text: vehicleLabel(device) }),
      el('small', { text: maskImei(device.imei) + (device.connected ? ' \\u00b7 online' : ' \\u00b7 offline') })
    ]);
    button.addEventListener('click', function () { sideSearchPick(device.imei); });
    box.appendChild(button);
  });
  box.classList.add('open');
}

function sideSearchKey(event) {
  if (event.key === 'Escape') {
    event.target.value = '';
    const box = document.getElementById('side-results');
    if (box) box.classList.remove('open');
    return;
  }
  if (event.key !== 'Enter') return;
  const first = document.querySelector('#side-results button');
  if (first) first.click();
}

function sideSearchPick(imei) {
  showTab('tab-map', document.querySelector('.dock [data-tab="tab-map"]'));
  selectVehicle(imei);
  const sideInput = document.getElementById('side-search');
  if (sideInput) sideInput.value = '';
  const sideBox = document.getElementById('side-results');
  if (sideBox) { sideBox.classList.remove('open'); sideBox.textContent = ''; }
  const mapInput = document.getElementById('map-search');
  if (mapInput) mapInput.value = '';
  renderDeviceSidebar();
}

__THEME_JS__
function initGlassProximity() {
  if (!window.matchMedia || !window.matchMedia('(pointer:fine)').matches) return;
  let frame = 0;
  let pointerX = 0;
  let pointerY = 0;
  document.addEventListener('pointermove', function (event) {
    pointerX = event.clientX;
    pointerY = event.clientY;
    if (frame) return;
    frame = requestAnimationFrame(function () {
      frame = 0;
      document.querySelectorAll('.map-shell .map-glass').forEach(function (panel) {
        const rect = panel.getBoundingClientRect();
        const dx = Math.max(rect.left - pointerX, 0, pointerX - rect.right);
        const dy = Math.max(rect.top - pointerY, 0, pointerY - rect.bottom);
        panel.classList.toggle('glass-dim', Math.hypot(dx, dy) > 120);
      });
    });
  }, { passive: true });
}

function toggleSidebar(force) {
  const side = document.getElementById('sidebar');
  if (!side) return;
  const open = typeof force === 'boolean' ? force : !side.classList.contains('open');
  side.classList.toggle('open', open);
  const scrim = document.getElementById('side-scrim');
  if (scrim) scrim.classList.toggle('open', open);
  document.body.classList.toggle('side-lock', open && window.innerWidth <= 1100);
}

function syncSidebar() {
  const fleetCount = document.getElementById('side-fleet-count');
  if (fleetCount) fleetCount.textContent = devices.length;
  const toggle = document.getElementById('side-engine');
  const note = document.getElementById('side-engine-note');
  if (!toggle || !note) return;
  const device = selectedImei
    ? devices.find(function (item) { return item.imei === selectedImei; })
    : null;
  toggle.disabled = !device;
  toggle.checked = !!(device && device.engine_blocked);
  note.textContent = device
    ? vehicleLabel(device) + (device.engine_blocked ? ' \\u00b7 bloccato' : '')
    : 'nessun mezzo selezionato';
  const privacy = document.getElementById('side-privacy');
  const privacyNote = document.getElementById('side-privacy-note');
  if (privacy && privacyNote) {
    privacy.disabled = !device || !canManageFleet();
    privacy.checked = !!(device && device.privacy_mode);
    privacyNote.textContent = device
      ? vehicleLabel(device) + (device.privacy_mode ? ' · coordinate oscurate' : '')
      : 'nessun mezzo selezionato';
  }
}

function sideEngineToggle(input) {
  if (!selectedImei) { input.checked = false; return; }
  engineBlock(selectedImei, input.checked, input);
}

async function sidePrivacyToggle(input) {
  if (!selectedImei) { input.checked = false; return; }
  const imei = selectedImei;
  const enabled = input.checked;
  const proceed = await askConfirm(
    enabled ? 'Attivare la modalità privacy?' : 'Disattivare la modalità privacy?',
    enabled
      ? 'Le posizioni vengono salvate senza coordinate; odometro e dati CAN restano registrati. Il pulsante SOS conserva la posizione nel record di allarme.'
      : 'Il mezzo torna a registrare le coordinate di ogni posizione.',
    enabled ? 'Attiva' : 'Disattiva'
  );
  if (!proceed) { input.checked = !enabled; return; }
  try {
    await api('/devices/' + encodeURIComponent(imei) + '/privacy?enabled=' + enabled,
      { method: 'POST' });
    toast(enabled ? 'Modalità privacy attiva' : 'Modalità privacy disattivata', 'okv');
    refresh();
  } catch (error) {
    input.checked = !enabled;
    toast('Privacy: ' + error.message, 'bad');
  }
}

function addBaseLayer() {
  if (!map) return;
  if (baseLayer) map.removeLayer(baseLayer);
  const provider = solutionConfig && solutionConfig.maps;
  let url = 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}';
  let attribution = 'Tiles © Esri — Esri, DeLorme, NAVTEQ';
  if (provider === 'swiss') {
    url = 'https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-farbe/default/current/3857/{z}/{x}/{y}.jpeg';
    attribution = 'swisstopo';
  }
  baseLayer = L.tileLayer(url, { attribution: attribution, maxZoom: 16 }).addTo(map);
}

// Attribuzione e zoom stanno in alto a sinistra sul desktop, dove la scheda
// mezzo non li copre; su schermo stretto restano in basso a destra, sopra la
// barra del mezzo.
function syncMapControlsPosition() {
  const position = mapIsNarrow() ? 'bottomright' : 'topleft';
  const attribution = map && map.attributionControl;
  if (attribution && attribution.setPosition) attribution.setPosition(position);
  if (mapZoomControl && mapZoomControl.setPosition) mapZoomControl.setPosition(position);
}

function ensureMap() {
  if (map) return;
  map = L.map('map', { zoomControl: false }).setView([42.5, 12.5], 6);
  mapZoomControl = L.control.zoom({ position: 'bottomright' }).addTo(map);
  syncMapControlsPosition();
  map.on('click', function (event) {
    // Tap fuori dalla scheda: su telefono la scheda aperta si ricompatta.
    if (mapIsNarrow()) setVehicleCardCollapsed(true);
    if (geofenceDrawing) {
      addGeofencePoint(event.latlng);
      return;
    }
    const pick = document.getElementById('g_click');
    if (!pick || !pick.checked) return;
    document.getElementById('g_lat').value = event.latlng.lat.toFixed(6);
    document.getElementById('g_lon').value = event.latlng.lng.toFixed(6);
    toast('Punto preso dalla mappa', 'okv');
  });
  addBaseLayer();
  renderGeofenceLayers();
}

function fmt(value, digits) {
  if (value === null || value === undefined) return '\\u2014';
  return Number(value).toFixed(digits === undefined ? 1 : digits);
}

function vehicleLabel(device) {
  return device.plate || device.model || device.imei;
}

function maskImei(value) {
  const raw = String(value || '');
  if (raw.length < 8) return raw;
  return raw.slice(0, 4) + ' •••• ' + raw.slice(-4);
}

function activeTabId() {
  const active = document.querySelector('.tab.active');
  return active && active.id ? active.id : 'tab-dashboard';
}

function renderDashboardView() {
  if (solutionConfig) renderHeavyPanel(openAlertsCache);
  renderFleet(document.getElementById('fleet-body'), true);
  renderCharts();
  renderVerticalDashboard(openAlertsCache);
  dashboardDirty = false;
}

function renderAll(openAlertList) {
  renderKpis();
  const active = activeTabId();
  // Ridisegna solo le tabelle visibili: le altre vengono aggiornate
  // all'apertura della scheda, senza costi nascosti a ogni refresh.
  if (active === 'tab-dashboard') {
    if (solutionConfig) renderHeavyPanel(openAlertList || openAlertsCache);
    renderFleet(document.getElementById('fleet-body'), true);
    renderCharts();
    dashboardDirty = false;
  } else {
    dashboardDirty = true;
  }
  if (active === 'tab-fleet') {
    renderFleet(document.getElementById('fleet-full-body'), false);
    fleetDirty = false;
  } else {
    fleetDirty = true;
  }
  if (active === 'tab-census') {
    renderCensus();
    censusDirty = false;
  } else {
    censusDirty = true;
  }
  if (active === 'tab-maintenance') fillMaintenanceDevices();
  if (active === 'tab-safety') fillSafetyDevices();
  if (active === 'tab-map') {
    fillActivityDevices();
    renderMapMarkers();
    renderMapPanels();
    renderMapFilterCounts();
  }
}

function setKpiProgress(key, value, total) {
  const bar = document.getElementById('kpi-' + key + '-bar');
  const trend = document.getElementById('kpi-' + key + '-trend');
  const pct = total > 0 ? Math.max(0, Math.min(100, Math.round(value / total * 100))) : 0;
  if (bar) bar.style.width = pct + '%';
  if (trend && total > 0) trend.textContent = pct + '%';
}

function renderKpis() {
  clearSkeleton();
  const online = devices.filter(function (d) { return d.connected; }).length;
  // Solo un tracker connesso ha una velocita' e un'accensione attuali:
  // l'ultimo record di un mezzo offline non conta come movimento o motore acceso.
  const moving = devices.filter(function (d) { return d.connected && (d.speed || 0) > 1; }).length;
  const pending = devices.filter(function (d) { return d.status !== 'active'; }).length;
  const engines = devices.filter(function (d) { return d.connected && Number(d.ignition) > 0; }).length;
  const blocks = devices.filter(function (d) { return d.engine_blocked; }).length;
  const total = devices.length;
  document.getElementById('kpi-fleet').textContent = total;
  document.getElementById('kpi-online').textContent = online;
  document.getElementById('kpi-moving').textContent = moving;
  document.getElementById('kpi-pending').textContent = pending;
  document.getElementById('kpi-engines').textContent = engines;
  document.getElementById('kpi-blocks').textContent = blocks;
  setKpiProgress('fleet', total, total);
  setKpiProgress('online', online, total);
  setKpiProgress('moving', moving, total);
  setKpiProgress('pending', pending, total);
  setKpiProgress('engines', engines, total);
  setKpiProgress('blocks', blocks, total);
  syncSidebar();
}

function statusBadge(device) {
  if (device.status !== 'active') return el('span', { class: 'badge warn', text: 'da abilitare' });
  return el('span', { class: 'badge on', text: 'abilitato' });
}

function devicePing(device) {
  if (!device || !device.last_seen) return 'nessun ping';
  const raw = String(device.last_seen).replace('T', ' ');
  return raw.length >= 19 ? raw.slice(11, 19) : raw;
}

function linkBadge(device) {
  return el('span', {
    class: 'badge ' + (device.connected ? 'on' : 'off'),
    text: device.connected ? 'online' : 'offline',
    title: (device.connected ? 'Online' : 'Offline') + ' · ultimo ping ' + devicePing(device)
  });
}

function actionButtons(device, compact) {
  const wrap = el('div', { class: 'row' });
  const blocked = !!device.engine_blocked;
  wrap.appendChild(el('span', {
    class: 'badge ' + (blocked ? 'warn' : 'on'),
    text: blocked ? 'motore bloccato' : 'motore libero'
  }));
  if (blocked) {
    wrap.appendChild(el('button', {
      class: 'ok tiny', text: 'Sblocca',
      onclick: function () { engineBlock(device.imei, false, null, this); }
    }));
  } else {
    wrap.appendChild(el('button', {
      class: 'danger tiny', text: 'Blocca',
      onclick: function () { engineBlock(device.imei, true, null, this); }
    }));
  }
  wrap.appendChild(el('button', {
    class: 'tiny', text: 'Replay',
    onclick: function () { replay(device.imei); }
  }));
  if (canManageFleet()) {
    wrap.appendChild(el('button', {
      class: 'tiny', text: 'Modifica',
      onclick: function () { editDevice(device.imei); }
    }));
    wrap.appendChild(el('button', {
      class: 'danger tiny', text: 'Elimina',
      onclick: function () { deleteDevice(device.imei); }
    }));
  }
  if (!compact) {
    wrap.appendChild(el('button', {
      class: 'tiny', text: 'SMS',
      onclick: function () {
        document.getElementById('p_imei').value = device.imei;
        loadProvisioning();
        showTab('tab-census', document.querySelector('[data-tab="tab-census"]'));
      }
    }));
  }
  return wrap;
}

function skeletonTable(tbody, rows, columns) {
  if (!tbody || tbody.children.length) return;
  const widths = ['52%', '78%', '64%', '84%', '46%', '70%'];
  for (let i = 0; i < rows; i += 1) {
    const tr = el('tr', { class: 'skeleton-row' });
    for (let c = 0; c < columns; c += 1) {
      tr.appendChild(el('td', { colspan: String(Math.max(1, Math.floor(10 / columns))) }, [
        el('div', {
          class: 'skeleton-glass',
          style: 'height:14px;width:' + widths[c % widths.length]
        })
      ]));
    }
    tbody.appendChild(tr);
  }
}

function showSkeleton() {
  // Card, tabella e lista partono con la stessa geometria dei dati reali,
  // cosi' il primo render non fa saltare il layout.
  document.querySelectorAll('.kpi .value').forEach(function (node) {
    if (!node.textContent.trim() || node.textContent.trim() === '0') {
      node.classList.add('skeleton-value');
    }
  });
  skeletonTable(document.getElementById('fleet-body'), 4, 5);
  skeletonTable(document.getElementById('fleet-full-body'), 4, 5);
  skeletonTable(document.getElementById('census-body'), 3, 5);
  const list = document.getElementById('device-list');
  if (list && !list.children.length) {
    for (let j = 0; j < 4; j += 1) {
      const item = el('div', { class: 'skeleton-device' }, [
        el('div', { class: 'skeleton-glass',
          style: 'width:28px;height:28px;border-radius:50%;flex:0 0 28px' }),
        el('div', { class: 'skeleton-lines' }, [
          el('div', { class: 'skeleton-glass', style: 'height:11px;width:58%' }),
          el('div', { class: 'skeleton-glass', style: 'height:9px;width:36%' })
        ])
      ]);
      list.appendChild(item);
    }
  }
}

function clearSkeleton() {
  document.querySelectorAll('.skeleton-value').forEach(function (node) {
    node.classList.remove('skeleton-value');
  });
}

function renderFleet(tbody, compact) {
  if (!tbody) return;
  tbody.textContent = '';
  if (!devices.length) {
    tbody.appendChild(el('tr', {}, [el('td', { colspan: compact ? '10' : '8', class: 'empty',
      text: 'Nessun dispositivo: collega un tracker o avvia il simulatore.' })]));
    return;
  }
  devices.forEach(function (device) {
    const cells = [
      el('td', {}, [el('strong', { text: vehicleLabel(device) })]),
      el('td', {}, [el('code', { text: device.imei })]),
      el('td', {}, [statusBadge(device)]),
      el('td', {}, [linkBadge(device)]),
      el('td', { text: !device.connected || device.speed === null || device.speed === undefined ? '\\u2014' : fmt(device.speed, 0) + ' km/h' })
    ];
    if (compact) {
      const fuel = device.can_fuel_liters === null || device.can_fuel_liters === undefined ? null : fmt(device.can_fuel_liters) + ' L';
      const fuelPct = device.can_fuel_pct === null || device.can_fuel_pct === undefined ? null : fmt(device.can_fuel_pct, 0) + '%';
      cells.push(el('td', { text: fuel === null && fuelPct === null ? '\u2014' : [fuel, fuelPct].filter(Boolean).join(' \u00b7 ') }));
      cells.push(el('td', { text: device.engine_temp === null || device.engine_temp === undefined ? '\\u2014' : fmt(device.engine_temp) + ' \\u00b0C' }));
      cells.push(el('td', { text: device.can_rpm === null || device.can_rpm === undefined ? '\\u2014' : fmt(device.can_rpm, 0) }));
      cells.push(el('td', { text: device.odometer_m === null || device.odometer_m === undefined ? '\\u2014' : fmt(device.odometer_m / 1000) + ' km' }));
    } else {
      cells.push(el('td', { text: !device.connected || device.ignition === null || device.ignition === undefined ? '\\u2014' : (device.ignition ? 'acceso' : 'spento') }));
      cells.push(el('td', { text: device.odometer_m === null || device.odometer_m === undefined ? '\\u2014' : fmt(device.odometer_m / 1000) + ' km' }));
    }
    cells.push(el('td', {}, [actionButtons(device, compact)]));
    tbody.appendChild(el('tr', {}, cells));
  });
}

function canManageFleet() {
  return !!currentUser && (currentUser.role === 'admin' || currentUser.role === 'manager');
}

async function editDevice(imei) {
  const device = devices.find(function (item) { return item.imei === imei; });
  if (!device) return;
  const plate = await askText('Modifica mezzo', 'Targa del mezzo (vuoto = nessuna)',
    device.plate || '', 'Avanti');
  if (plate === null) return;
  const model = await askText('Modifica mezzo', 'Modello del dispositivo',
    device.model || '', 'Salva');
  if (model === null) return;
  try {
    await api('/devices/' + encodeURIComponent(imei), {
      method: 'PATCH',
      body: JSON.stringify({ plate: plate, model: model })
    });
    toast('Mezzo aggiornato', 'okv');
    refresh();
  } catch (error) {
    if (error.status === 401) return;
    toast('Modifica mezzo: ' + error.message, 'bad');
  }
}

async function deleteDevice(imei) {
  const device = devices.find(function (item) { return item.imei === imei; });
  const label = device ? vehicleLabel(device) : imei;
  const proceed = await askConfirm(
    'Eliminare il mezzo?',
    label + ' (' + imei + '). Elimina definitivamente il record e i dati collegati: ' +
    'storico posizioni, allarmi, comandi, manutenzione, controlli di sicurezza e notifiche. ' +
    'L\u2019operazione non si pu\u00f2 annullare. Se il tracker \u00e8 ancora online, al prossimo ' +
    'invio il mezzo ricompare come "da abilitare".',
    'Elimina'
  );
  if (!proceed) return;
  try {
    await api('/devices/' + encodeURIComponent(imei), { method: 'DELETE' });
    if (selectedImei === imei) {
      selectedImei = null;
      document.getElementById('vd-plate').textContent = '\u2014';
      document.getElementById('vd-model').textContent = 'Seleziona un mezzo';
      const manage = document.getElementById('vd-manage');
      if (manage) manage.hidden = true;
    }
    if (followImei === imei) followImei = null;
    toast('Mezzo eliminato', 'okv');
    refresh();
  } catch (error) {
    if (error.status === 401) return;
    toast('Eliminazione: ' + error.message, 'bad');
  }
}

function renderCensus() {
  const tbody = document.getElementById('census-body');
  if (!tbody) return;
  tbody.textContent = '';
  if (!devices.length) {
    tbody.appendChild(el('tr', {}, [el('td', { colspan: '7', class: 'empty',
      text: 'Nessun IMEI ricevuto.' })]));
    return;
  }
  devices.forEach(function (device) {
    const actions = el('div', { class: 'row' });
    if (device.status !== 'active') {
      actions.appendChild(el('button', { class: 'ok tiny', text: 'Abilita',
        onclick: function () { activate(device.imei); } }));
    }
    actions.appendChild(el('button', { class: 'tiny', text: 'SMS',
      onclick: function () {
        document.getElementById('p_imei').value = device.imei;
        loadProvisioning();
      } }));
    tbody.appendChild(el('tr', {}, [
      el('td', {}, [el('code', { text: device.imei })]),
      el('td', {}, [statusBadge(device)]),
      el('td', { text: device.model || '\\u2014' }),
      el('td', { text: device.plate || '\\u2014' }),
      el('td', { class: 'muted', text: device.first_seen ? String(device.first_seen).replace('T', ' ') : '\\u2014' }),
      el('td', { class: 'muted', text: device.last_seen ? String(device.last_seen).replace('T', ' ') : '\\u2014' }),
      el('td', {}, [actions])
    ]));
  });
}

function hasCoordinates(lat, lon) {
  return lat !== null && lat !== undefined && lon !== null && lon !== undefined &&
    Number.isFinite(Number(lat)) && Number.isFinite(Number(lon));
}

function streetViewUrl(lat, lon) {
  return 'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=' +
    encodeURIComponent(lat) + ',' + encodeURIComponent(lon);
}

function maps3dUrl(lat, lon) {
  return 'https://www.google.com/maps?q=' + encodeURIComponent(lat) + ',' +
    encodeURIComponent(lon);
}

// I link fissi della barra mappa seguono il mezzo selezionato: senza
// coordinate restano inerti invece di puntare a "#".
function updateMapLinks() {
  const device = devices.find(function (item) { return item.imei === selectedImei; });
  const available = !!device && hasCoordinates(device.latitude, device.longitude);
  const targets = [
    ['gmaps-link', available ? maps3dUrl(device.latitude, device.longitude) : '',
      'Apri Google Maps 3D'],
    ['street-link', available ? streetViewUrl(device.latitude, device.longitude) : '',
      'Apri Google Street View']
  ];
  targets.forEach(function (target) {
    const link = document.getElementById(target[0]);
    if (!link) return;
    if (target[1]) {
      link.href = target[1];
      link.classList.remove('disabled');
      link.removeAttribute('aria-disabled');
      link.removeAttribute('tabindex');
      link.title = target[2];
    } else {
      link.removeAttribute('href');
      link.classList.add('disabled');
      link.setAttribute('aria-disabled', 'true');
      link.setAttribute('tabindex', '-1');
      link.title = 'Coordinate non disponibili o oscurate dalla modalità privacy';
    }
  });
}

function openStreetView(lat, lon) {
  if (!hasCoordinates(lat, lon)) {
    toast('Posizione non disponibile o oscurata dalla modalità privacy', 'bad');
    return false;
  }
  window.open(streetViewUrl(lat, lon), '_blank', 'noopener');
  return true;
}

function openSelectedStreetView() {
  const device = devices.find(function (item) { return item.imei === selectedImei; });
  if (device) openStreetView(device.latitude, device.longitude);
}

function wazeUrl(lat, lon) {
  return 'https://waze.com/ul?ll=' + encodeURIComponent(lat) + ',' +
    encodeURIComponent(lon) + '&navigate=yes';
}

function openSelectedWaze() {
  const device = devices.find(function (item) { return item.imei === selectedImei; });
  if (!device) return;
  if (!hasCoordinates(device.latitude, device.longitude)) {
    toast('Posizione non disponibile o oscurata dalla modalità privacy', 'bad');
    return;
  }
  window.open(wazeUrl(device.latitude, device.longitude), '_blank', 'noopener');
}

function updateEmergencyHud(alerts) {
  announceNewAlerts(alerts);
  const hud = document.getElementById('emergency-hud');
  if (!hud) return;
  const critical = (alerts || []).filter(function (alert) {
    if (alert.acknowledged_at) return false;
    const severity = String(alert.severity || '').toUpperCase();
    return severity === 'CRITICAL' || alert.kind === 'SOS' || alert.kind === 'THEFT';
  })[0];
  if (!critical) {
    emergencyAlert = null;
    dismissedEmergencyAlert = null;
    hud.hidden = true;
    return;
  }
  if (dismissedEmergencyAlert === critical.id) { hud.hidden = true; return; }
  emergencyAlert = critical;
  const device = devices.find(function (item) { return item.imei === critical.imei; });
  document.getElementById('eh-vehicle').textContent =
    device ? vehicleLabel(device) : (critical.plate || critical.imei || 'Mezzo');
  const criticalLabel = alertKindLabel(critical.kind);
  const criticalDetail = critical.detail || 'nessun dettaglio';
  const criticalText = criticalDetail.toLowerCase().indexOf(criticalLabel.toLowerCase()) === 0
    ? criticalDetail : criticalLabel + ' · ' + criticalDetail;
  document.getElementById('eh-detail').textContent =
    criticalText +
    (critical.created_at ? ' · ' + String(critical.created_at).replace('T', ' ').slice(0, 16) : '');
  const street = document.getElementById('eh-street');
  if (street) {
    const lat = hasCoordinates(critical.latitude, critical.longitude)
      ? critical.latitude : (device ? device.latitude : null);
    const lon = hasCoordinates(critical.latitude, critical.longitude)
      ? critical.longitude : (device ? device.longitude : null);
    street.disabled = !hasCoordinates(lat, lon);
    street.title = street.disabled ? 'Coordinate non disponibili' : 'Apri Google Street View';
  }
  hud.hidden = false;
}

function dismissEmergencyHud() {
  if (emergencyAlert) dismissedEmergencyAlert = emergencyAlert.id;
  const hud = document.getElementById('emergency-hud');
  if (hud) hud.hidden = true;
}

function emergencyBlock() {
  if (emergencyAlert) engineBlock(emergencyAlert.imei, true);
}

function emergencyHorn() {
  if (emergencyAlert) horn(emergencyAlert.imei);
}

function emergencyStreetView() {
  if (!emergencyAlert) return;
  const device = devices.find(function (item) { return item.imei === emergencyAlert.imei; });
  const lat = hasCoordinates(emergencyAlert.latitude, emergencyAlert.longitude)
    ? emergencyAlert.latitude : (device ? device.latitude : null);
  const lon = hasCoordinates(emergencyAlert.latitude, emergencyAlert.longitude)
    ? emergencyAlert.longitude : (device ? device.longitude : null);
  openStreetView(lat, lon);
}

function emergencyTrack() {
  if (!emergencyAlert) return;
  const imei = emergencyAlert.imei;
  showTab('tab-map', document.querySelector('.dock [data-tab="tab-map"]'));
  selectVehicle(imei);
  setTimeout(function () { selectVehicle(imei); replaySelected(); }, 220);
}

function mapPopup(device) {
  const lat = device.latitude;
  const lon = device.longitude;
  const head = '<b>' + vehicleLabel(device) + '</b><br>IMEI: ' + maskImei(device.imei);
  if (!hasCoordinates(lat, lon)) {
    return head + '<br><span class="muted">Posizione non disponibile (privacy)</span>';
  }
  return head + '<br>' +
    '<a href="' + maps3dUrl(lat, lon) + '" target="_blank" rel="noopener">Google Maps 3D</a> · ' +
    '<a href="' + streetViewUrl(lat, lon) +
    '" target="_blank" rel="noopener">Street View</a>';
}

const STATUS_COLORS = {
  moving: '#34D399', stopped: '#FBBF24', alarm: '#FB7185', offline: '#64748B'
};

function deviceStatus(device) {
  if (!device.connected) return { key: 'offline', label: 'Offline' };
  if (mapAlertImeis.has(String(device.imei))) return { key: 'alarm', label: 'Allarme' };
  if ((device.speed || 0) > 1) return { key: 'moving', label: 'In movimento' };
  return { key: 'stopped', label: 'Fermo' };
}

function markerHtml(device, status) {
  const heading = Number(device.angle || 0);
  const color = STATUS_COLORS[status.key];
  return '<div class="gps-marker' + (device.imei === selectedImei ? ' selected' : '') +
    '" style="--state:' + color + '">' +
    '<span class="gps-ping"></span>' +
    '<svg class="gps-arrow" viewBox="0 0 24 24" aria-hidden="true" ' +
    'style="transform:rotate(' + heading + 'deg)">' +
    '<path d="M12 3 L19 20 L12 16.2 L5 20 Z"/></svg></div>';
}

function markerIcon(device, status) {
  return L.divIcon({
    className: 'gps-marker-host', html: markerHtml(device, status),
    iconSize: [44, 44], iconAnchor: [22, 22], popupAnchor: [0, -22]
  });
}

function updateMarkerSelection() {
  Object.keys(markers).forEach(function (imei) {
    const marker = markers[imei];
    const selected = imei === selectedImei;
    if (marker._selected === selected) return;
    const node = marker.getElement();
    if (!node) return;
    const shell = node.querySelector('.gps-marker');
    if (shell) shell.classList.toggle('selected', selected);
    marker._selected = selected;
  });
}

function syncMarkerAccessibility() {
  Object.keys(markers).forEach(function (imei) {
    const marker = markers[imei];
    const node = marker.getElement();
    if (!node) return;
    const device = devices.find(function (item) { return item.imei === imei; });
    node.dataset.imei = imei;
    node.setAttribute('role', 'button');
    node.setAttribute('tabindex', '0');
    node.setAttribute('aria-label', 'Seleziona ' + (device ? vehicleLabel(device) : imei));
    if (node._dhMarkerKey) return;
    node._dhMarkerKey = true;
    node.addEventListener('keydown', function (event) {
      if (event.key !== 'Enter' && event.key !== ' ') return;
      event.preventDefault();
      event.stopPropagation();
      const current = node.dataset.imei;
      if (current) selectVehicle(current);
    });
  });
}

function renderMapMarkers() {
  if (!map || playback.active) return;
  const mapSection = document.getElementById('tab-map');
  if (mapSection && !mapSection.classList.contains('active')) return;
  devices.forEach(function (device) {
    if (!matchesMapFilter(device)) {
      if (markers[device.imei]) {
        map.removeLayer(markers[device.imei]);
        delete markers[device.imei];
      }
      return;
    }
    if (device.latitude === null || device.latitude === undefined) {
      if (markers[device.imei]) {
        map.removeLayer(markers[device.imei]);
        delete markers[device.imei];
      }
      return;
    }
    const point = [device.latitude, device.longitude];
    const status = deviceStatus(device);
    const color = STATUS_COLORS[status.key];
    const heading = Number(device.angle || 0);
    let marker = markers[device.imei];
    const popupHtml = mapPopup(device);
    if (!marker) {
      marker = L.marker(point, {
        icon: markerIcon(device, status), riseOnHover: true, keyboard: true,
        title: vehicleLabel(device), alt: vehicleLabel(device)
      }).addTo(map).bindPopup(popupHtml);
      marker._statusKey = status.key;
      marker._popupHtml = popupHtml;
      marker._heading = heading;
      marker._selected = device.imei === selectedImei;
      marker._color = color;
      marker.on('click', function () { selectVehicle(device.imei); });
      markers[device.imei] = marker;
    } else {
      const current = marker.getLatLng();
      if (current.lat !== point[0] || current.lng !== point[1]) {
        marker.setLatLng(point);
      }
      if (marker._popupHtml !== popupHtml) {
        marker.setPopupContent(popupHtml);
        marker._popupHtml = popupHtml;
      }
      if (marker._statusKey !== status.key) {
        marker.setIcon(markerIcon(device, status));
        marker._statusKey = status.key;
        marker._selected = device.imei === selectedImei;
        marker._heading = heading;
        marker._color = color;
      } else {
        const node = marker.getElement();
        const arrow = node && node.querySelector('.gps-arrow');
        if (arrow && marker._heading !== heading) {
          arrow.style.transform = 'rotate(' + heading + 'deg)';
          marker._heading = heading;
        }
        const shell = node && node.querySelector('.gps-marker');
        if (shell && marker._color !== color) {
          shell.style.setProperty('--state', color);
          marker._color = color;
        }
      }
    }
  });
  updateMarkerSelection();
  syncMarkerAccessibility();
  if (followImei) {
    const followed = devices.find(function (d) { return d.imei === followImei; });
    if (followed && followed.latitude !== null && followed.latitude !== undefined) {
      map.panTo([followed.latitude, followed.longitude], { animate: true, duration: .7 });
    }
  }
  if (devices.length && !map.trackFitted) {
    const points = devices.filter(function (d) { return d.latitude !== null && d.latitude !== undefined; })
                          .map(function (d) { return [d.latitude, d.longitude]; });
    if (points.length) { map.fitBounds(points, { padding: [40, 40], maxZoom: 15 }); map.trackFitted = true; }
  }
}

function updateFollowButton(device) {
  const button = document.getElementById('vd-follow');
  if (!button) return;
  const active = followImei === device.imei;
  button.classList.toggle('active', active);
  button.setAttribute('aria-pressed', active ? 'true' : 'false');
  button.textContent = active ? 'Segui attivo' : 'Segui sulla mappa';
}

function toggleFollow() {
  const device = devices.find(function (item) { return item.imei === selectedImei; });
  if (!device) return;
  followImei = followImei === device.imei ? null : device.imei;
  updateFollowButton(device);
  if (followImei && device.latitude !== null && device.latitude !== undefined) {
    ensureMap();
    map.flyTo([device.latitude, device.longitude], Math.max(map.getZoom(), 16), { duration: .8 });
  }
  toast(followImei ? 'Mappa agganciata al veicolo' : 'Segui disattivato', followImei ? 'okv' : '');
}

function shortZoneFromAddress(data) {
  const a = (data && data.address) || {};
  const town = a.city || a.town || a.village || a.municipality || '';
  const area = a.suburb || a.neighbourhood || a.quarter || a.hamlet || '';
  const region = a.state || a.region || '';
  let zone = '';
  if (area && town && area.toLowerCase() !== town.toLowerCase()) zone = area + ' · ' + town;
  else zone = town || area;
  if (region && zone.toLowerCase().indexOf(region.toLowerCase()) < 0) {
    zone = zone ? zone + ' · ' + region : region;
  }
  if (!zone && data && data.display_name) {
    zone = data.display_name.split(',').slice(0, 2).join(',').trim();
  }
  return zone;
}

function loadVehicleAddress(device) {
  const box = document.getElementById('vd-address');
  const zoneBox = document.getElementById('vd-zone');
  if (!box) return;
  if (device.latitude === null || device.latitude === undefined) {
    box.textContent = 'Posizione non disponibile';
    if (zoneBox) zoneBox.textContent = 'Posizione non disponibile';
    return;
  }
  const fallback = Number(device.latitude).toFixed(5) + ', ' + Number(device.longitude).toFixed(5);
  box.textContent = fallback;
  if (zoneBox) zoneBox.textContent = fallback;
  const key = Number(device.latitude).toFixed(4) + ',' + Number(device.longitude).toFixed(4);
  if (addressCache[key]) {
    box.textContent = addressCache[key];
    if (zoneBox) zoneBox.textContent = zoneCache[key] || fallback;
    return;
  }
  const token = ++addressToken;
  fetch('https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=18&addressdetails=1&accept-language=it' +
        '&lat=' + encodeURIComponent(device.latitude) + '&lon=' + encodeURIComponent(device.longitude),
        { headers: { 'Accept': 'application/json' } })
    .then(function (response) { return response.ok ? response.json() : null; })
    .then(function (data) {
      if (token !== addressToken || selectedImei !== device.imei) return;
      if (data && data.display_name) {
        addressCache[key] = data.display_name;
        zoneCache[key] = shortZoneFromAddress(data);
        box.textContent = data.display_name;
        if (zoneBox) zoneBox.textContent = zoneCache[key] || fallback;
      }
    })
    .catch(function () { /* resta il fallback con le coordinate */ });
}

// Scheda mezzo: su schermo stretto si comprime in una barra (targa e stato)
// per lasciare la mappa libera; su desktop resta sempre aperta. Lo stato e'
// una sola classe, .collapsed, applicata qui e letta soltanto dal CSS.
function mapIsNarrow() {
  return !!(window.matchMedia && window.matchMedia('(max-width: 900px)').matches);
}

function setVehicleCardCollapsed(collapsed) {
  const card = document.getElementById('vehicle-card');
  if (!card) return;
  card.classList.toggle('collapsed', !!collapsed);
  // Riaprire o tornare al desktop annulla anche la chiusura totale.
  if (!collapsed) card.classList.remove('closed');
  syncMapDetailsButton();
  const toggle = document.getElementById('vehicle-collapse');
  if (!toggle) return;
  toggle.setAttribute('aria-expanded', collapsed ? 'false' : 'true');
  const label = collapsed ? 'Espandi scheda mezzo' : 'Comprimi scheda mezzo';
  toggle.setAttribute('aria-label', label);
  toggle.title = label;
}

// Su schermo stretto i dettagli del mezzo si aprono dalla barra inferiore:
// il pulsante resta allineato allo stato della scheda.
function syncMapDetailsButton() {
  const button = document.getElementById('mt-details');
  const card = document.getElementById('vehicle-card');
  if (!button || !card) return;
  const open = !card.classList.contains('collapsed') && !card.classList.contains('closed');
  button.setAttribute('aria-expanded', open ? 'true' : 'false');
  button.textContent = open ? 'Chiudi' : 'Dettagli';
}

function toggleMapDetails() {
  const card = document.getElementById('vehicle-card');
  if (!card || !mapIsNarrow()) return;
  const open = card.classList.contains('collapsed') || card.classList.contains('closed');
  setVehicleCardCollapsed(!open);
  if (open) card.classList.remove('closed');
  syncMapDetailsButton();
}

function toggleVehicleCard(event) {
  if (event && event.stopPropagation) event.stopPropagation();
  if (!mapIsNarrow()) return;
  const card = document.getElementById('vehicle-card');
  if (!card) return;
  setVehicleCardCollapsed(!card.classList.contains('collapsed'));
}

// Chiusura totale su telefono: la barra sparisce e torna solo quando si
// riseleziona un mezzo (tap sull'elenco o sul marker).
function closeVehicleCard(event) {
  if (event && event.stopPropagation) event.stopPropagation();
  if (!mapIsNarrow()) return;
  const card = document.getElementById('vehicle-card');
  if (!card) return;
  setVehicleCardCollapsed(true);
  card.classList.add('closed');
}

// Lo stato parte compresso anche nell'HTML: qui si allinea alla larghezza
// prima del primo paint, cosi' il desktop non vede mai la barra.
let vehicleCardNarrow = mapIsNarrow();
setVehicleCardCollapsed(vehicleCardNarrow);

function renderVehicleCard() {
  updateMapLinks();
  const device = devices.find(function (item) { return item.imei === selectedImei; });
  if (!device) return;
  const status = deviceStatus(device);
  document.getElementById('vd-plate').textContent = vehicleLabel(device);
  document.getElementById('vd-model').textContent = (device.model || 'Tracker') + ' · IMEI ' + maskImei(device.imei) +
    (device.privacy_mode ? ' · privacy attiva' : '');
  const pill = document.getElementById('vd-status');
  pill.textContent = status.label;
  pill.className = 'status-pill ' + status.key;
  document.getElementById('vd-speed').textContent = device.connected
    ? Math.round(device.speed || 0) + ' km/h' : '—';
  const engineButton = document.getElementById('vd-engine');
  if (engineButton) {
    engineButton.textContent = device.engine_blocked ? 'Sblocca motore' : 'Blocca motore';
    engineButton.className = device.engine_blocked ? 'ok' : 'danger';
  }
  const battery = device.battery_voltage;
  document.getElementById('vd-battery').textContent =
    battery !== null && battery !== undefined && battery !== ''
      ? Number(battery).toFixed(1).replace('.', ',') + ' V' : '—';
  let signal = '—';
  if (device.ts_ms) {
    signal = new Date(device.ts_ms).toLocaleString('it-IT', {
      day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit'
    });
  } else if (device.last_seen) {
    signal = String(device.last_seen).replace('T', ' ').slice(0, 16);
  }
  document.getElementById('vd-signal').textContent = signal;
  const nextStop = device.next_stop || null;
  const eta = document.getElementById('vd-eta');
  if (eta) {
    eta.textContent = nextStop && device.eta_minutes !== null &&
      device.eta_minutes !== undefined ? device.eta_minutes + ' min' : '—';
  }
  const distance = document.getElementById('vd-distance');
  if (distance) {
    distance.textContent = nextStop && device.distance_remaining_km !== null &&
      device.distance_remaining_km !== undefined
      ? Number(device.distance_remaining_km).toFixed(1).replace('.', ',') + ' km'
      : '—';
  }
  const fuel = document.getElementById('vd-fuel');
  if (fuel) {
    let fuelText = '—';
    if (device.can_fuel_pct !== null && device.can_fuel_pct !== undefined && device.can_fuel_pct !== '') {
      fuelText = Math.round(Number(device.can_fuel_pct)) + '%';
    } else if (device.can_fuel_liters !== null && device.can_fuel_liters !== undefined && device.can_fuel_liters !== '') {
      fuelText = Number(device.can_fuel_liters).toFixed(1).replace('.', ',') + ' L';
    }
    fuel.textContent = fuelText;
    fuel.title = device.can_fuel_liters !== null && device.can_fuel_liters !== undefined
      ? Number(device.can_fuel_liters).toFixed(1).replace('.', ',') + ' L' : '';
  }
  const missionRow = document.getElementById('vd-mission');
  const missionText = document.getElementById('vd-mission-text');
  if (missionRow && missionText) {
    if (nextStop) {
      missionText.textContent = 'Tappa ' + nextStop.seq + '/' + nextStop.total +
        ' · ' + nextStop.stop_name + ' · ' + formatMissionTime(nextStop.planned_at);
      missionRow.hidden = false;
    } else {
      missionText.textContent = '—';
      missionRow.hidden = true;
    }
  }
  const manage = document.getElementById('vd-manage');
  if (manage) manage.hidden = !canManageFleet();
  updateFollowButton(device);
  renderMapTelemetry();
  loadVehicleAddress(device);
  const street = document.getElementById('vd-street');
  if (street) {
    const available = hasCoordinates(device.latitude, device.longitude);
    street.disabled = !available;
    street.textContent = available ? 'Street View' : 'Posizione protetta';
    street.title = available
      ? 'Apri Google Street View'
      : 'Coordinate non disponibili o oscurate dalla modalità privacy';
  }
}

function editSelectedDevice() {
  if (selectedImei) editDevice(selectedImei);
}

function deleteSelectedDevice() {
  if (selectedImei) deleteDevice(selectedImei);
}

function deviceMatchesMapFilter(device, key) {
  if (key === 'moving') return device.connected && (device.speed || 0) > 1;
  if (key === 'stopped') return device.connected && (device.speed || 0) <= 1;
  if (key === 'alarm') return mapAlertImeis.has(String(device.imei));
  return true;
}

function matchesMapFilter(device) {
  return deviceMatchesMapFilter(device, mapFilter);
}

function mapFilterCounts() {
  const counts = { all: devices.length, moving: 0, stopped: 0, alarm: 0 };
  devices.forEach(function (device) {
    ['moving', 'stopped', 'alarm'].forEach(function (key) {
      if (deviceMatchesMapFilter(device, key)) counts[key] += 1;
    });
  });
  return counts;
}

function renderMapFilterCounts() {
  const counts = mapFilterCounts();
  document.querySelectorAll('.mt-filters .mt-chip').forEach(function (chip) {
    const key = chip.getAttribute('data-filter');
    const node = chip.querySelector('.mt-chip-count');
    if (node) node.textContent = counts[key] || 0;
  });
}

function setMapFilter(key) {
  mapFilter = ['all', 'moving', 'stopped', 'alarm'].indexOf(key) === -1 ? 'all' : key;
  document.querySelectorAll('.mt-filters .mt-chip').forEach(function (chip) {
    const active = chip.getAttribute('data-filter') === mapFilter;
    chip.classList.toggle('active', active);
    chip.setAttribute('aria-pressed', active ? 'true' : 'false');
  });
  renderDeviceSidebar();
  renderMapMarkers();
}

// Velocità e direzione del mezzo selezionato nella barra inferiore. Il
// limite e' la soglia della regola "velocita oltre" del tenant: se la regola
// e' spenta la barra mostra solo la velocita'.
function renderMapTelemetry() {
  const plate = document.getElementById('mt-plate');
  if (!plate) return;
  const status = document.getElementById('mt-status');
  const speedValue = document.getElementById('mt-speed');
  const speedBox = document.getElementById('mt-speed-box');
  const limit = document.getElementById('mt-limit');
  const heading = document.getElementById('mt-heading');
  const arrow = heading && heading.querySelector('svg');
  const device = devices.find(function (item) { return item.imei === selectedImei; });
  if (limit) limit.hidden = !mapSpeedLimitEnabled;
  if (!device) {
    plate.textContent = 'Nessun mezzo';
    status.textContent = 'Seleziona un mezzo dalla mappa';
    speedValue.textContent = '0';
    speedBox.classList.remove('over');
    if (arrow) arrow.style.transform = 'rotate(0deg)';
    return;
  }
  const state = deviceStatus(device);
  plate.textContent = vehicleLabel(device);
  status.textContent = state.label + ' · ' + (device.model || 'Tracker');
  const speed = device.connected ? Math.round(Number(device.speed) || 0) : 0;
  speedValue.textContent = device.connected ? speed : '—';
  if (limit) limit.textContent = 'Soglia ' + mapSpeedLimit;
  speedBox.classList.toggle('over', mapSpeedLimitEnabled && speed > mapSpeedLimit);
  if (arrow) arrow.style.transform = 'rotate(' + (Number(device.angle) || 0) + 'deg)';
}

async function loadMapSpeedLimit() {
  if (mapSpeedLimitLoaded) return;
  try {
    const payload = await (await api('/alert-rules')).json();
    const rule = payload && payload.rules && payload.rules.speed;
    const threshold = Number(rule && rule.threshold);
    if (threshold >= 1 && threshold <= 300) mapSpeedLimit = Math.round(threshold);
    mapSpeedLimitEnabled = Boolean(rule && rule.enabled);
    mapSpeedLimitLoaded = true;
  } catch (error) { /* si resta sulla sola velocita' */ }
  renderMapTelemetry();
}

function mapSearchQuery() {
  const input = document.getElementById('map-search');
  return ((input && input.value) || '').toLowerCase().trim();
}

function mapSearchMatches() {
  const query = mapSearchQuery();
  return devices.filter(function (device) {
    if (playback.active && device.imei !== playback.imei) return false;
    if (!matchesMapFilter(device)) return false;
    return !query || [device.plate, device.model, device.imei, device.driver_name]
      .join(' ').toLowerCase().indexOf(query) !== -1;
  });
}

let mapSearchIndex = 0;

function closeMapSearchResults() {
  const box = document.getElementById('map-search-results');
  const input = document.getElementById('map-search');
  if (box) { box.hidden = true; box.textContent = ''; }
  if (input) {
    input.setAttribute('aria-expanded', 'false');
    input.removeAttribute('aria-activedescendant');
  }
  mapSearchIndex = 0;
}

function renderMapSearchResults() {
  const box = document.getElementById('map-search-results');
  const input = document.getElementById('map-search');
  if (!box || !input) return;
  const spatial = typeof spatialModeActive === 'function' && spatialModeActive();
  if (!spatial || !mapSearchQuery()) {
    closeMapSearchResults();
    return;
  }
  const matches = mapSearchMatches().slice(0, 8);
  if (mapSearchIndex >= matches.length) mapSearchIndex = 0;
  box.textContent = '';
  if (!matches.length) {
    box.appendChild(el('div', { class: 'map-search-empty', text: 'Nessun mezzo trovato.' }));
  } else {
    matches.forEach(function (device, index) {
      const status = deviceStatus(device);
      const active = index === mapSearchIndex;
      const option = el('button', {
        type: 'button',
        class: 'map-search-option' + (active ? ' active' : ''),
        id: 'map-search-option-' + index,
        onclick: function () { mapSearchPick(device.imei); }
      }, [
        el('strong', { text: vehicleLabel(device) }),
        el('small', { text: maskImei(device.imei) + ' · ' + status.label })
      ]);
      option.setAttribute('role', 'option');
      option.setAttribute('aria-selected', active ? 'true' : 'false');
      box.appendChild(option);
    });
  }
  box.hidden = false;
  input.setAttribute('aria-expanded', 'true');
  input.setAttribute('aria-activedescendant', matches.length ? 'map-search-option-' + mapSearchIndex : '');
}

function onMapSearchInput() {
  mapSearchIndex = 0;
  renderDeviceSidebar();
  renderMapSearchResults();
}

function mapSearchPick(imei) {
  const input = document.getElementById('map-search');
  if (input) input.value = '';
  closeMapSearchResults();
  selectVehicle(imei);
  renderDeviceSidebar();
  if (input) input.focus();
}

function mapSearchKey(event) {
  if (event.key === 'Escape') {
    const box = document.getElementById('map-search-results');
    if (box && !box.hidden) {
      event.preventDefault();
      event.stopPropagation();
      closeMapSearchResults();
    }
    return;
  }
  const spatial = typeof spatialModeActive === 'function' && spatialModeActive();
  if (!spatial) {
    if (event.key !== 'Enter') return;
    const first = document.querySelector('#device-list .device-item');
    if (first) { event.preventDefault(); first.click(); }
    return;
  }
  const matches = mapSearchMatches().slice(0, 8);
  if (!matches.length) return;
  if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    event.preventDefault();
    mapSearchIndex = (mapSearchIndex + (event.key === 'ArrowDown' ? 1 : -1) + matches.length) % matches.length;
    renderMapSearchResults();
    const option = document.getElementById('map-search-option-' + mapSearchIndex);
    if (option && option.scrollIntoView) option.scrollIntoView({ block: 'nearest' });
    return;
  }
  if (event.key === 'Enter') {
    event.preventDefault();
    mapSearchPick(matches[Math.max(0, Math.min(mapSearchIndex, matches.length - 1))].imei);
  }
}

function renderDeviceSidebar() {
  const list = document.getElementById('device-list');
  if (!list) return;
  const filtered = mapSearchMatches();
  list.innerHTML = '';
  filtered.forEach(function (device) {
    const status = deviceStatus(device);
    const item = el('button', {
      class: 'device-item' + (device.imei === selectedImei ? ' selected' : ''),
      onclick: function () { selectVehicle(device.imei); }
    }, [
      el('span', { class: 'status-dot ' + status.key,
        title: status.label + ' · ultimo ping ' + devicePing(device) }),
      el('span', { class: 'device-main' }, [
        el('strong', { text: vehicleLabel(device) }),
        el('small', { text: maskImei(device.imei) })
      ]),
      el('span', { class: 'status-text ' + status.key, text: status.label })
    ]);
    list.appendChild(item);
  });
  if (!filtered.length) {
    list.appendChild(el('div', { class: 'map-empty', text: 'Nessun dispositivo trovato' }));
  }
  const count = document.getElementById('map-device-count');
  if (count) count.textContent = filtered.length + ' / ' + devices.length;
  const sub = document.getElementById('map-side-sub');
  if (sub) sub.textContent = devices.filter(function (d) { return d.connected; }).length + ' online';
  renderMapFilterCounts();
}

function renderMapPanels() {
  if (!devices.length) return;
  if (!selectedImei || !devices.some(function (d) { return d.imei === selectedImei; })) {
    selectedImei = devices[0].imei;
  }
  renderDeviceSidebar();
  renderVehicleCard();
}

function renderAlertSummary(alerts) {
  const list = alerts || [];
  const open = list.length;
  const kpiAlerts = document.getElementById('kpi-alerts');
  if (kpiAlerts) {
    kpiAlerts.classList.remove('skeleton-value');
    kpiAlerts.textContent = open;
    const alertCard = kpiAlerts.closest('.kpi');
    if (alertCard) alertCard.classList.toggle('card-alert-active', open > 0);
    const alertBar = document.getElementById('kpi-alerts-bar');
    if (alertBar) alertBar.style.width = (open > 0 ? Math.min(100, 25 + open * 15) : 0) + '%';
    const alertTrend = document.getElementById('kpi-alerts-trend');
    if (alertTrend) alertTrend.textContent = open > 0 ? open + ' aperti' : 'ok';
  }
  const sideSoc = document.getElementById('side-soc-count');
  if (sideSoc) sideSoc.textContent = open;
  const dashSocCount = document.getElementById('dash-soc-count');
  if (dashSocCount) dashSocCount.textContent = open;
  updateEmergencyHud(list);
  if (typeof renderSpatialSoc === 'function') renderSpatialSoc();
}

function cacheOpenAlerts(alerts) {
  openAlertsCache = Array.isArray(alerts) ? alerts : [];
  openAlertsFetchedAt = Date.now();
  mapAlertImeis = new Set(openAlertsCache.map(function (alert) {
    return String(alert.imei || alert.device_imei || alert.device_id || '');
  }));
  renderAlertSummary(openAlertsCache);
  return openAlertsCache;
}

async function fetchOpenAlerts(force) {
  if (!force && openAlertsFetchedAt && Date.now() - openAlertsFetchedAt < 15000) {
    return openAlertsCache;
  }
  if (openAlertsPromise) return openAlertsPromise;
  openAlertsPromise = api('/alerts?open_only=true&limit=200')
    .then(function (response) { return response.json(); })
    .then(function (payload) {
      const alerts = cacheOpenAlerts(payload.alerts || []);
      openAlertsPromise = null;
      return alerts;
    }, function (error) {
      openAlertsPromise = null;
      throw error;
    });
  return openAlertsPromise;
}

async function fetchOpenMaintenance(force) {
  if (!force && openMaintenanceFetchedAt &&
      Date.now() - openMaintenanceFetchedAt < 15000) {
    return openMaintenanceCache;
  }
  if (openMaintenancePromise) return openMaintenancePromise;
  openMaintenancePromise = api('/maintenance?open_only=true')
    .then(function (response) { return response.json(); })
    .then(function (payload) {
      openMaintenanceCache = payload.items || payload.maintenance || [];
      openMaintenanceFetchedAt = Date.now();
      openMaintenancePromise = null;
      return openMaintenanceCache;
    }, function (error) {
      openMaintenancePromise = null;
      throw error;
    });
  return openMaintenancePromise;
}

async function loadMapAlerts(force) {
  try {
    const alerts = await fetchOpenAlerts(force);
    renderAlertSummary(alerts);
    renderMapMarkers();
    renderMapPanels();
    renderMapFilterCounts();
  } catch (error) { /* gli stati restano quelli della telemetria */ }
}

function selectVehicle(imei) {
  selectedImei = imei;
  // Su telefono la scheda torna visibile ma compatta; sul desktop resta
  // aperta come prima.
  if (mapIsNarrow()) {
    setVehicleCardCollapsed(true);
    const card = document.getElementById('vehicle-card');
    if (card) card.classList.remove('closed');
  }
  renderDeviceSidebar();
  renderVehicleCard();
  updateMarkerSelection();
  const device = devices.find(function (item) { return item.imei === imei; });
  const exportInput = document.getElementById('export-imei');
  if (exportInput) exportInput.value = imei;
  const activity = document.getElementById('activity-imei');
  if (activity && device) activity.value = imei;
  syncSidebar();
  if (map && device && device.latitude !== null && device.latitude !== undefined &&
      device.longitude !== null && device.longitude !== undefined &&
      Number.isFinite(Number(device.latitude)) && Number.isFinite(Number(device.longitude))) {
    const fly = function () {
      if (map) map.flyTo([device.latitude, device.longitude], Math.max(map.getZoom(), 15), {
        duration: .7
      });
    };
    if (map.getSize().x > 0) fly();
    else setTimeout(function () { if (map) { map.invalidateSize(); fly(); } }, 250);
  }
}

// Command palette: ricerca immediata tra targa, modello e IMEI. Il focus
// resta nell'input e le frecce spostano la selezione nell'elenco.
function commandMatches(term) {
  const query = String(term || '').trim().toLowerCase();
  return devices.filter(function (device) {
    const haystack = [vehicleLabel(device), device.plate, device.model, device.imei]
      .filter(Boolean).join(' ').toLowerCase();
    return !query || haystack.indexOf(query) !== -1;
  }).slice(0, 8);
}

function setCommandIndex(next, scroll) {
  if (!commandResults.length) { commandIndex = 0; return; }
  commandIndex = Math.max(0, Math.min(commandResults.length - 1, Number(next) || 0));
  document.querySelectorAll('.command-item').forEach(function (node, index) {
    const active = index === commandIndex;
    node.classList.toggle('active', active);
    node.setAttribute('aria-selected', active ? 'true' : 'false');
    if (active && scroll) node.scrollIntoView({ block: 'nearest' });
  });
  const input = document.getElementById('command-input');
  if (input) {
    input.setAttribute('aria-activedescendant',
      commandResults[commandIndex] ? 'command-option-' + commandIndex : '');
  }
}

// Evidenzia il termine cercato senza innerHTML: ogni occorrenza diventa un
// <mark>, cosi' targa, modello e IMEI restano leggibili a colpo d'occhio.
function commandHighlight(text, term) {
  const raw = String(text || '');
  const needle = String(term || '').trim().toLowerCase();
  if (!needle) return document.createTextNode(raw);
  const lower = raw.toLowerCase();
  const fragment = document.createDocumentFragment();
  let cursor = 0;
  let hit = lower.indexOf(needle);
  while (hit !== -1) {
    if (hit > cursor) fragment.appendChild(document.createTextNode(raw.slice(cursor, hit)));
    fragment.appendChild(el('mark', {
      class: 'command-hit',
      text: raw.slice(hit, hit + needle.length)
    }));
    cursor = hit + needle.length;
    hit = lower.indexOf(needle, cursor);
  }
  if (!fragment.childNodes.length) return document.createTextNode(raw);
  if (cursor < raw.length) fragment.appendChild(document.createTextNode(raw.slice(cursor)));
  return fragment;
}

function renderCommandResults() {
  const input = document.getElementById('command-input');
  const box = document.getElementById('command-results');
  if (!input || !box) return;
  const term = input.value.trim();
  commandResults = commandMatches(term);
  commandIndex = 0;
  box.textContent = '';
  const count = document.getElementById('command-count');
  if (count) {
    count.textContent = commandResults.length
      ? commandResults.length + (commandResults.length === 1 ? ' risultato' : ' risultati')
      : 'Nessun risultato';
  }
  if (!commandResults.length) {
    box.appendChild(el('div', { class: 'command-empty',
      text: term ? 'Nessun mezzo trovato per “' + term + '”.'
        : 'Nessun mezzo disponibile.' }));
    input.setAttribute('aria-activedescendant', '');
    return;
  }
  commandResults.forEach(function (device, index) {
    const status = deviceStatus(device);
    const item = el('button', {
      type: 'button', id: 'command-option-' + index, role: 'option',
      class: 'command-item' + (index === 0 ? ' active' : ''),
      'aria-selected': index === 0 ? 'true' : 'false'
    }, [
      el('span', { class: 'status-dot ' + status.key, 'aria-hidden': 'true' }),
      el('span', { class: 'command-main' }, [
        el('strong', {}, [commandHighlight(vehicleLabel(device), term)]),
        el('small', {}, [commandHighlight(device.imei, term)])
      ]),
      el('span', { class: 'command-state ' + status.key, text: status.label })
    ]);
    item.addEventListener('click', function () { commandPick(device.imei); });
    item.addEventListener('mouseenter', function () { setCommandIndex(index, false); });
    box.appendChild(item);
  });
  setCommandIndex(0, false);
}

function openCommandPalette() {
  const palette = document.getElementById('command-palette');
  const modal = document.getElementById('modal');
  if (!palette || (modal && modal.classList.contains('open'))) return;
  commandReturnFocus = document.activeElement;
  closeToolsMenu();
  toggleSidebar(false);
  const input = document.getElementById('command-input');
  if (input) input.value = '';
  renderCommandResults();
  palette.classList.add('open');
  palette.setAttribute('aria-hidden', 'false');
  if (input) input.setAttribute('aria-expanded', 'true');
  document.body.classList.add('command-open');
  if (input) setTimeout(function () { input.focus(); input.select(); }, 0);
}

function closeCommandPalette() {
  const palette = document.getElementById('command-palette');
  if (!palette || !palette.classList.contains('open')) return;
  palette.classList.remove('open');
  palette.setAttribute('aria-hidden', 'true');
  const input = document.getElementById('command-input');
  if (input) {
    input.setAttribute('aria-expanded', 'false');
    input.setAttribute('aria-activedescendant', '');
  }
  document.body.classList.remove('command-open');
  const previous = commandReturnFocus;
  commandReturnFocus = null;
  if (previous && typeof previous.focus === 'function') {
    try { previous.focus({ preventScroll: true }); } catch (error) {}
  }
}

function commandPick(imei) {
  const device = devices.find(function (item) { return item.imei === imei; });
  closeCommandPalette();
  showTab('tab-map', document.querySelector('.dock [data-tab="tab-map"]'));
  selectVehicle(imei);
  if (device) log('command palette: ' + vehicleLabel(device), 'okv');
}

const commandInput = document.getElementById('command-input');
if (commandInput) {
  commandInput.addEventListener('input', renderCommandResults);
  commandInput.addEventListener('keydown', function (event) {
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      event.preventDefault();
      if (!commandResults.length) return;
      const delta = event.key === 'ArrowDown' ? 1 : -1;
      setCommandIndex((commandIndex + delta + commandResults.length) % commandResults.length, true);
      return;
    }
    if (event.key === 'Enter') {
      event.preventDefault();
      if (commandResults[commandIndex]) commandPick(commandResults[commandIndex].imei);
      return;
    }
    if (event.key === 'Escape') {
      event.preventDefault();
      event.stopPropagation();
      closeCommandPalette();
    }
  });
}
const commandPalette = document.getElementById('command-palette');
if (commandPalette) {
  commandPalette.addEventListener('click', function (event) {
    if (event.target === commandPalette) closeCommandPalette();
  });
  // Il dialogo e' modale: Tab resta dentro palette (input, chiudi, risultati)
  // invece di finire sui controlli coperti dallo sfondo.
  commandPalette.addEventListener('keydown', function (event) {
    if (event.key !== 'Tab' || !commandPalette.classList.contains('open')) return;
    const nodes = commandPalette.querySelectorAll(
      'input, button, [href], select, textarea, [tabindex]:not([tabindex="-1"])'
    );
    const focusable = Array.prototype.filter.call(nodes, function (node) {
      return !node.disabled && node.offsetParent !== null;
    });
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (event.shiftKey && (document.activeElement === first || document.activeElement === commandPalette)) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });
}

function centerSelected() {
  const device = devices.find(function (item) { return item.imei === selectedImei; });
  if (!device || device.latitude === null || device.latitude === undefined) return;
  ensureMap();
  map.flyTo([device.latitude, device.longitude], 16, { duration: .7 });
}

function replaySelected() {
  if (selectedImei) replay(selectedImei);
}

// I grafici leggono i token del tema: serie, tacche e griglia seguono
// l'accento attivo (Laser Lemon di notte, Forest Code di giorno).
function cssToken(name, fallback) {
  const value = getComputedStyle(document.body).getPropertyValue(name).trim();
  return value || fallback;
}

function accentRgba(alpha) {
  const hex = cssToken('--accent', '#B4501A').replace('#', '');
  const full = hex.length === 3
    ? hex.split('').map(function (part) { return part + part; }).join('')
    : hex;
  const value = parseInt(full, 16);
  return 'rgba(' + ((value >> 16) & 255) + ',' + ((value >> 8) & 255) + ',' + (value & 255) + ',' + alpha + ')';
}

function chartTheme() {
  return {
    accent: cssToken('--accent', '#B4501A'),
    fill: accentRgba(.72),
    faint: accentRgba(.12),
    tick: cssToken('--muted', 'rgba(16,52,42,.66)'),
    grid: cssToken('--line', 'rgba(120,72,40,.16)')
  };
}

function chartScales(theme, maxTicks) {
  const ticks = { color: theme.tick };
  if (maxTicks) ticks.maxTicksLimit = maxTicks;
  const grid = { color: theme.grid };
  return { x: { ticks: ticks, grid: grid }, y: { ticks: { color: theme.tick }, grid: grid } };
}

// Sfumatura verticale per barre e riempimenti: parte dal colore d'accento e
// scende verso il trasparente, cosi' i grafici restano vividi sul vetro in
// entrambi i temi senza introdurre colori fuori dal marchio. La funzione e'
// "scriptable": Chart.js la richiama a ogni disegno, quando chartArea esiste,
// e riceve cosi' anche i ridimensionamenti e i cambi di tema.
function chartFill(context, from, to) {
  const chart = context.chart;
  const area = chart && chart.chartArea;
  if (!area || !chart.ctx) return from;
  const gradient = chart.ctx.createLinearGradient(0, area.top, 0, area.bottom);
  gradient.addColorStop(0, from);
  gradient.addColorStop(1, to);
  return gradient;
}

// Richiamata dall'evento dh:theme: un solo giro di update per tutti i grafici.
function rethemeCharts() {
  if (typeof Chart === 'undefined') return;
  const theme = chartTheme();
  if (charts.km) {
    charts.km.data.datasets[0].backgroundColor = function (context) { return chartFill(context, theme.accent, theme.faint); };
    charts.km.options.scales = chartScales(theme);
    charts.km.update();
  }
  if (charts.speed) {
    const dataset = charts.speed.data.datasets[0];
    dataset.borderColor = theme.accent;
    dataset.backgroundColor = function (context) { return chartFill(context, accentRgba(.4), accentRgba(0)); };
    dataset.pointBackgroundColor = theme.accent;
    charts.speed.options.plugins.legend.labels.color = theme.tick;
    charts.speed.options.scales = chartScales(theme, 6);
    charts.speed.update();
  }
  if (esgChart) {
    esgChart.data.datasets[0].backgroundColor = function (context) { return chartFill(context, theme.accent, theme.faint); };
    esgChart.data.datasets[0].hoverBackgroundColor = theme.accent;
    esgChart.options.plugins.legend.labels.color = theme.tick;
    esgChart.options.scales = chartScales(theme, 10);
    esgChart.update();
  }
}

document.addEventListener('dh:theme', rethemeCharts);

async function renderCharts() {
  if (typeof Chart === 'undefined') return;
  const theme = chartTheme();
  const kmData = devices.map(function (d) { return d.odometer_m ? d.odometer_m / 1000 : 0; });
  const kmLabels = devices.map(vehicleLabel);

  if (!charts.km) {
    charts.km = new Chart(document.getElementById('kmChart'), {
      type: 'bar',
      data: { labels: kmLabels, datasets: [{ label: 'km', data: kmData,
        backgroundColor: function (context) { return chartFill(context, theme.accent, theme.faint); },
        hoverBackgroundColor: theme.accent, borderRadius: 8 }] },
      options: { plugins: { legend: { display: false } },
        scales: chartScales(theme) }
    });
  } else {
    charts.km.data.labels = kmLabels;
    charts.km.data.datasets[0].data = kmData;
    charts.km.update();
  }

  if (!devices.length) return;
  try {
    const response = await api('/positions/' + encodeURIComponent(devices[0].imei) + '?limit=24');
    const payload = await response.json();
    const rows = payload.positions.slice().reverse();
    const values = rows.map(function (row) { return row.speed || 0; });
    const labels = rows.map(function (row) { return new Date(row.ts_ms).toLocaleTimeString('it-IT'); });
    if (!charts.speed) {
      charts.speed = new Chart(document.getElementById('speedChart'), {
        type: 'line',
        data: { labels: labels, datasets: [{ label: vehicleLabel(devices[0]), data: values,
          borderColor: theme.accent,
          backgroundColor: function (context) { return chartFill(context, accentRgba(.4), accentRgba(0)); },
          pointBackgroundColor: theme.accent, fill: true, tension: .35 }] },
        options: { plugins: { legend: { labels: { color: theme.tick } } },
          scales: chartScales(theme, 6) }
      });
    } else {
      charts.speed.data.labels = labels;
      charts.speed.data.datasets[0].data = values;
      charts.speed.data.datasets[0].label = vehicleLabel(devices[0]);
      charts.speed.update();
    }
  } catch (error) {
    log('grafico velocita: ' + error.message, 'err');
  }
}

// Indicatore in testata: data e ora corrente, piu' la freschezza dei dati.
let lastSyncAt = null;
let lastSyncError = false;

function syncTwo(value) {
  return String(value).padStart(2, '0');
}

function syncStamp(date) {
  return syncTwo(date.getHours()) + ':' + syncTwo(date.getMinutes()) + ':' +
    syncTwo(date.getSeconds());
}

function renderSyncState(now) {
  // Data e ora restano separate: su telefono il CSS nasconde la data e
  // lascia l'orologio, mentre il tooltip conserva la data completa.
  const date = document.getElementById('sync-date');
  if (date) {
    date.textContent = syncTwo(now.getDate()) + '/' + syncTwo(now.getMonth() + 1) + '/' +
      now.getFullYear() + ' - ';
  }
  const time = document.getElementById('sync-time');
  if (time) time.textContent = syncStamp(now);
  const pill = document.getElementById('sync-pill');
  if (!pill) return;
  pill.classList.remove('ok', 'warn', 'bad');
  let state;
  if (!lastSyncAt) {
    pill.classList.add(lastSyncError ? 'bad' : 'warn');
    state = lastSyncError
      ? 'Aggiornamento non riuscito'
      : 'In attesa del primo aggiornamento';
  } else {
    const stamp = syncStamp(lastSyncAt);
    if (lastSyncError) {
      pill.classList.add('bad');
      state = 'Tentativo non riuscito \u00b7 dati ' + stamp;
    } else if (now.getTime() - lastSyncAt.getTime() > 90000) {
      pill.classList.add('warn');
      state = 'Ultimo aggiornamento ' + stamp;
    } else {
      pill.classList.add('ok');
      state = 'Sincronizzato \u00b7 ' + stamp;
    }
  }
  // L'etichetta resta solo nel tooltip e per gli screen reader.
  const fullDate = syncTwo(now.getDate()) + '/' + syncTwo(now.getMonth() + 1) + '/' +
    now.getFullYear() + ' - ' + syncStamp(now);
  pill.title = fullDate + ' \u00b7 ' + state;
  pill.setAttribute('aria-label', fullDate + ' \u00b7 ' + state);
}

function tickClock() {
  renderSyncState(new Date());
}

function markSync(ok) {
  lastSyncError = !ok;
  if (ok) lastSyncAt = new Date();
  renderSyncState(new Date());
}

async function refresh(feedback) {
  if (refreshInFlight) return refreshInFlight;
  refreshInFlight = (async function () {
    let failed = false;
    const started = performance.now();
    // Flotta e allarmi viaggiano in parallelo; il refresh non si sovrappone
    // a una richiesta ancora in corso.
    const results = await Promise.allSettled([
      api('/devices').then(function (response) { return response.json(); }),
      fetchOpenAlerts(true)
    ]);
    const devicesResult = results[0];
    const alertsResult = results[1];
    const openAlerts = alertsResult.status === 'fulfilled' ? alertsResult.value : null;
    if (devicesResult.status === 'fulfilled') {
      const payload = devicesResult.value;
      lastApiLatencyMs = Math.round(performance.now() - started);
      devices = payload.devices || [];
      const palette = document.getElementById('command-palette');
      if (palette && palette.classList.contains('open')) renderCommandResults();
      renderAll(openAlerts);
      renderVerticalDashboard(openAlerts);
      updateFleetStatusDot();
      markSync(true);
    } else {
      failed = true;
      const reason = devicesResult.reason || {};
      log('lettura dispositivi: ' + (reason.message || reason), 'err');
      markSync(false);
    }
    if (alertsResult.status === 'rejected') {
      failed = true;
      const reason = alertsResult.reason || {};
      log('lettura allarmi: ' + (reason.message || reason), 'err');
    }
    if (feedback) {
      showToast(failed ? 'Aggiornamento non riuscito' : 'Dati aggiornati',
        failed ? 'error' : 'success');
    }
  })();
  try { return await refreshInFlight; } finally { refreshInFlight = null; }
}

async function engineBlock(imei, block, input, button) {
  const proceed = await askConfirm(
    block ? 'Bloccare il motore?' : 'Sbloccare il motore?',
    'Mezzo ' + imei + '. Il blocco viene rifiutato se il veicolo risulta in movimento.',
    block ? 'Blocca' : 'Sblocca'
  );
  if (!proceed) {
    if (input) input.checked = !block;
    return;
  }
  // Senza rete il comando non parte e non va in coda: un blocco motore
  // recapitato in ritardo e' pericoloso. L'operatore riprova a rete tornata.
  if (!navigator.onLine) {
    if (input) input.checked = !block;
    const offline = 'Nessuna connessione: comando non inviato. Riprova quando la rete torna.';
    log((block ? 'BLOCCO ' : 'SBLOCCO ') + imei + ': ' + offline, 'err');
    toast((block ? 'Blocco' : 'Sblocco') + ' non inviato. ' + offline, 'bad');
    return;
  }
  try {
    const response = await api('/devices/' + encodeURIComponent(imei) +
      '/engine_block?block=' + block + '&requested_by=dashboard', { method: 'POST' });
    const data = await response.json();
    log((block ? 'BLOCCO ' : 'SBLOCCO ') + imei + ': ' + data.command + ' -> ' + data.device_response, 'okv');
    toast((block ? 'Motore bloccato. Risposta del device: ' : 'Motore sbloccato. Risposta del device: ') + data.device_response, 'okv');
    announceCommand(block ? 'Blocco motore attivato' : 'Blocco motore disattivato', imei);
    loadAudit();
    // Il pulsante mostra "✓ Completato" prima che il refresh ridisegni la riga.
    if (button) { triggerActionFeedback(button); setTimeout(refresh, 2000); }
    else { refresh(); }
  } catch (error) {
    if (input) input.checked = !block;
    const detail = error && error.message ? error.message : 'errore sconosciuto';
    let outcome = detail;
    if (/non connesso/i.test(detail)) {
      outcome = 'Dispositivo offline: comando non recapitato. ' + detail;
    } else if (error && error.status === 409) {
      outcome = 'Comando rifiutato: ' + detail;
    } else if (error && error.status === 504) {
      outcome = 'Dispositivo non risponde: ' + detail;
    }
    log((block ? 'BLOCCO ' : 'SBLOCCO ') + imei + ': ' + detail, 'err');
    toast((block ? 'Blocco' : 'Sblocco') + ' non riuscito. ' + outcome, 'bad');
  }
}

async function horn(imei, button) {
  const device = devices.find(function (item) { return item.imei === imei; });
  const plate = device ? vehicleLabel(device) : imei;
  const proceed = await askConfirm(
    'Attivare il clacson?',
    'Mezzo ' + plate + '. La sirena suona per pochi secondi; i relè del blocco motore restano invariati.',
    'Attiva'
  );
  if (!proceed) return;
  try {
    const response = await api('/devices/' + encodeURIComponent(imei) +
      '/horn?requested_by=dashboard', { method: 'POST' });
    const data = await response.json();
    const seconds = Math.round(Number(data.pulse_seconds) || 0);
    log('CLACSON ' + imei + ': ' + data.command + ' -> ' + data.device_response, 'okv');
    toast('Clacson attivato' + (seconds > 0 ? ' per ' + seconds + 's' : '') +
      '. Risposta del device: ' + data.device_response, 'okv');
    announceCommand('Clacson attivato', imei);
    if (button) triggerActionFeedback(button);
    loadAudit();
  } catch (error) {
    log('CLACSON ' + imei + ': ' + error.message, 'err');
    toast('Clacson non attivato: ' + error.message, 'bad');
  }
}

function hornSelected() {
  if (selectedImei) horn(selectedImei);
}

function toggleSelectedEngine() {
  const device = devices.find(function (item) { return item.imei === selectedImei; });
  if (device) engineBlock(device.imei, !device.engine_blocked);
}

async function activate(imei) {
  const plate = await askText('Abilita dispositivo', 'Targa del mezzo per ' + imei, '', 'Avanti');
  if (plate === null) return;
  const model = await askText('Modello', 'Modello del dispositivo', 'FMC150', 'Abilita');
  if (model === null) return;
  try {
    await api('/devices/' + encodeURIComponent(imei) + '/activate?plate=' +
      encodeURIComponent(plate) + '&model=' + encodeURIComponent(model), { method: 'POST' });
    log('dispositivo ' + imei + ' abilitato', 'okv');
    refresh();
  } catch (error) {
    log('abilitazione ' + imei + ': ' + error.message, 'err');
  }
}

async function replay(imei) {
  await openHistory(imei, 'today');
}

function replaySelected() {
  if (selectedImei) openHistory(selectedImei, 'today');
}

function localDay(offset) {
  const value = new Date();
  value.setDate(value.getDate() + offset);
  const month = String(value.getMonth() + 1).padStart(2, '0');
  const day = String(value.getDate()).padStart(2, '0');
  return value.getFullYear() + '-' + month + '-' + day;
}

function formatDuration(seconds) {
  const total = Math.max(0, Math.round(Number(seconds) || 0));
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  return hours ? hours + 'h ' + minutes + 'm' : minutes + ' min';
}

function formatClock(ms) {
  return new Date(ms).toLocaleTimeString('it-IT', {
    hour: '2-digit', minute: '2-digit', second: '2-digit'
  });
}

function playbackIcon(angle) {
  return L.divIcon({
    className: 'gps-marker-host',
    html: '<div class="gps-marker selected" style="--state:#38BDF8">' +
      '<span class="gps-ping"></span>' +
      '<svg class="gps-arrow" viewBox="0 0 24 24" aria-hidden="true" ' +
      'style="transform:rotate(' + Number(angle || 0) + 'deg)">' +
      '<path d="M12 3 L19 20 L12 16.2 L5 20 Z"/></svg></div>',
    iconSize: [38, 38], iconAnchor: [19, 19]
  });
}

function setPlaybackButton() {
  const button = document.getElementById('pb-play');
  if (!button) return;
  button.textContent = playback.playing ? '❚❚' : '▶';
  button.setAttribute('aria-label', playback.playing ? 'Metti in pausa' : 'Avvia riproduzione');
}

function cancelPlaybackFrame() {
  if (playback.raf) cancelAnimationFrame(playback.raf);
  playback.raf = 0;
}

function markPlaybackDate(kind, date) {
  document.querySelectorAll('.playback-dates [data-range]').forEach(function (button) {
    button.classList.toggle('active', button.getAttribute('data-range') === kind);
  });
  const input = document.getElementById('pb-date');
  if (input) input.value = date;
  const prefs = savedPlaybackPrefs();
  prefs.kind = kind;
  prefs.date = date;
  prefs.speed = playback.speed || prefs.speed || 1;
  writeUserPref(PLAYBACK_PREFS_KEY, prefs);
}

function clearPlaybackLayers() {
  if (playback.layers && map) { map.removeLayer(playback.layers); }
  if (playback.marker && map) { map.removeLayer(playback.marker); }
  playback.layers = null;
  playback.marker = null;
  playback.line = null;
  playback.casing = null;
  if (track && map) { map.removeLayer(track); track = null; }
}

function hideLiveMarkers() {
  if (!map) return;
  Object.keys(markers).forEach(function (imei) {
    if (map.hasLayer(markers[imei])) map.removeLayer(markers[imei]);
  });
}

function restoreLiveMarkers() {
  if (!map) return;
  Object.keys(markers).forEach(function (imei) {
    if (!map.hasLayer(markers[imei])) markers[imei].addTo(map);
  });
}

// Inquadra il tragitto lasciando libero il pannello dello storico (250 px in
// basso). map.stop() annulla un flyTo ancora in corso, che altrimenti
// riprenderebbe il sopravvento; invalidateSize evita di calcolare lo zoom su
// una misura del contenitore non aggiornata dopo un cambio scheda.
function fitPlaybackRoute() {
  if (!playback.line || !map || !map.hasLayer(playback.line)) return;
  const bounds = playback.line.getBounds();
  if (!bounds.isValid()) return;
  map.stop();
  map.invalidateSize({ pan: false });
  // animate:false evita che una zoom-animation in corso (flyTo appena
  // interrotto) sovrascriva il fit appena impostato.
  map.fitBounds(bounds, {
    paddingTopLeft: [50, 50], paddingBottomRight: [50, 250], maxZoom: 15,
    animate: false
  });
}

function drawPlaybackRoute() {
  clearPlaybackLayers();
  const points = playback.points;
  if (!points.length || !map) return;
  const group = L.layerGroup().addTo(map);
  playback.layers = group;
  const latlngs = points.map(function (row) {
    return [Number(row.latitude), Number(row.longitude)];
  });

  if (latlngs.length >= 2) {
    // Doppia linea: il bordo chiaro sotto stacca il tracciato dai tile, la
    // linea in accento resta leggibile anche sui fondi più chiari.
    playback.casing = L.polyline(latlngs, {
      color: '#FFFFFF', weight: 6, opacity: 0.9,
      lineCap: 'round', lineJoin: 'round'
    }).addTo(group);
    playback.line = L.polyline(latlngs, {
      color: '#C85A17', weight: 4, opacity: 1.0,
      lineCap: 'round', lineJoin: 'round'
    }).addTo(group);
  }

  playback.stops.forEach(function (stop) {
    const dot = L.circleMarker([Number(stop.latitude), Number(stop.longitude)], {
      radius: 4.5, color: '#FBBF24', weight: 1.5,
      fillColor: '#FBBF24', fillOpacity: 1, className: 'history-stop'
    });
    dot.bindPopup('Sosta prolungata · ' + formatDuration(stop.duration_s));
    group.addLayer(dot);
  });

  const first = points[0];
  playback.marker = L.marker([Number(first.latitude), Number(first.longitude)], {
    icon: playbackIcon(Number(first.angle || 0)), zIndexOffset: 1000
  }).addTo(map);

  if (playback.line) {
    fitPlaybackRoute();
  } else {
    map.setView([Number(first.latitude), Number(first.longitude)], 15);
  }
}

function playbackPointAt(progress) {
  const points = playback.points;
  if (!points.length) return null;
  const firstMs = Number(points[0].ts_ms);
  const lastMs = Number(points[points.length - 1].ts_ms);
  const span = Math.max(1, lastMs - firstMs);
  const target = firstMs + Math.max(0, Math.min(1, progress)) * span;
  let low = 0, high = points.length - 1;
  while (low < high) {
    const middle = Math.ceil((low + high) / 2);
    if (Number(points[middle].ts_ms) <= target) low = middle;
    else high = middle - 1;
  }
  const start = points[low];
  const end = points[Math.min(low + 1, points.length - 1)];
  const segment = Math.max(1, Number(end.ts_ms) - Number(start.ts_ms));
  const fraction = Math.max(0, Math.min(1, (target - Number(start.ts_ms)) / segment));
  const startAngle = Number(start.angle || 0);
  const endAngle = Number(end.angle || startAngle);
  let deltaAngle = ((endAngle - startAngle + 540) % 360) - 180;
  const startSpeed = Number(start.speed || 0);
  return {
    latitude: Number(start.latitude) + (Number(end.latitude) - Number(start.latitude)) * fraction,
    longitude: Number(start.longitude) + (Number(end.longitude) - Number(start.longitude)) * fraction,
    angle: startAngle + deltaAngle * fraction,
    speed: startSpeed + (Number(end.speed || 0) - startSpeed) * fraction,
    ts_ms: target
  };
}

function applyPlaybackProgress(progress) {
  if (!playback.active) return;
  playback.progress = Math.max(0, Math.min(1, progress));
  const point = playbackPointAt(playback.progress);
  if (!point) return;
  if (playback.marker) {
    playback.marker.setLatLng([point.latitude, point.longitude]);
    const node = playback.marker.getElement();
    const arrow = node && node.querySelector('.gps-arrow');
    if (arrow) arrow.style.transform = 'rotate(' + point.angle + 'deg)';
  }
  const clock = document.getElementById('pb-clock');
  if (clock) clock.textContent = formatClock(point.ts_ms);
  const speed = document.getElementById('pb-current-speed');
  if (speed) speed.textContent = Math.round(point.speed) + ' km/h';
  const slider = document.getElementById('pb-slider');
  if (slider) {
    slider.value = String(Math.round(playback.progress * 1000));
    slider.style.setProperty('--progress', (playback.progress * 100).toFixed(1) + '%');
  }
}

function playbackStep(now) {
  if (!playback.playing || !playback.active) return;
  const elapsed = Math.max(0, now - playback.lastFrame);
  playback.lastFrame = now;
  // 1x riproduce l'intero percorso in circa 30 secondi.
  const next = playback.progress + (elapsed / 30000) * playback.speed;
  if (next >= 1) {
    playback.progress = 1;
    playback.playing = false;
    setPlaybackButton();
    applyPlaybackProgress(1);
    return;
  }
  applyPlaybackProgress(next);
  playback.raf = requestAnimationFrame(playbackStep);
}

function togglePlayback() {
  if (!playback.active || !playback.points.length) return;
  if (playback.playing) {
    playback.playing = false;
    cancelPlaybackFrame();
    setPlaybackButton();
    return;
  }
  if (playback.progress >= .999) playback.progress = 0;
  playback.playing = true;
  playback.lastFrame = performance.now();
  setPlaybackButton();
  playback.raf = requestAnimationFrame(playbackStep);
}

function seekPlayback(value) {
  if (!playback.active) return;
  playback.playing = false;
  cancelPlaybackFrame();
  setPlaybackButton();
  applyPlaybackProgress(Number(value) / 1000);
}

function setPlaybackSpeed(value) {
  playback.speed = Number(value) || 1;
  document.querySelectorAll('.playback-speed [data-speed]').forEach(function (button) {
    button.classList.toggle('active', Number(button.getAttribute('data-speed')) === playback.speed);
  });
  playback.lastFrame = performance.now();
  const prefs = savedPlaybackPrefs();
  prefs.speed = playback.speed;
  writeUserPref(PLAYBACK_PREFS_KEY, prefs);
}

function updatePlaybackSummary(data) {
  const device = devices.find(function (item) { return item.imei === playback.imei; });
  const total = document.getElementById('pb-total-km');
  const duration = document.getElementById('pb-duration');
  const maximum = document.getElementById('pb-max-speed');
  if (total) total.textContent = Number(data.total_km || 0).toLocaleString('it-IT', {
    minimumFractionDigits: 1, maximumFractionDigits: 1
  }) + ' km';
  if (duration) duration.textContent = formatDuration(data.duration_s);
  if (maximum) maximum.textContent = Math.round(Number(data.max_speed_kmh || 0)) + ' km/h';
  const vehicle = document.getElementById('pb-vehicle');
  if (vehicle) vehicle.textContent = device ? vehicleLabel(device) : (playback.imei || '—');
  const points = document.getElementById('pb-points');
  if (points) points.textContent = data.raw_count
    ? data.raw_count + ' posizioni · ' + data.count + ' punti RDP'
    : 'Nessuna posizione per questa data';
}

async function loadHistoryDate(date) {
  if (!playback.active || !playback.imei) return;
  const request = ++playback.request;
  const imei = playback.imei;
  playback.date = date;
  playback.playing = false;
  playback.progress = 0;
  cancelPlaybackFrame();
  setPlaybackButton();
  clearPlaybackLayers();
  hideLiveMarkers();
  const panel = document.getElementById('playback-panel');
  if (panel) panel.hidden = false;
  document.body.classList.add('history-mode');
  document.getElementById('pb-date').value = date;
  document.getElementById('pb-points').textContent = 'Caricamento…';
  const play = document.getElementById('pb-play');
  if (play) play.disabled = true;
  try {
    const query = new URLSearchParams({
      date: date, tz_offset: String(new Date().getTimezoneOffset())
    });
    const response = await api('/positions/' + encodeURIComponent(imei) + '/history?' + query.toString());
    const data = await response.json();
    if (request !== playback.request || !playback.active || playback.imei !== imei) return;
    playback.points = (data.positions || []).filter(function (row) {
      return row.latitude !== null && row.latitude !== undefined &&
             row.longitude !== null && row.longitude !== undefined;
    });
    playback.stops = data.stops || [];
    playback.stats = data;
    updatePlaybackSummary(data);
    drawPlaybackRoute();
    if (playback.points.length) {
      applyPlaybackProgress(0);
    } else {
      document.getElementById('pb-clock').textContent = '--:--:--';
      document.getElementById('pb-current-speed').textContent = '0 km/h';
      const emptySlider = document.getElementById('pb-slider');
      if (emptySlider) {
        emptySlider.value = '0';
        emptySlider.style.setProperty('--progress', '0%');
        emptySlider.disabled = true;
      }
      setPlaybackButton();
    }
    if (play) play.disabled = !playback.points.length;
    const slider = document.getElementById('pb-slider');
    if (slider) slider.disabled = !playback.points.length;
  } catch (error) {
    if (request !== playback.request || !playback.active) return;
    clearPlaybackLayers();
    playback.points = [];
    document.getElementById('pb-points').textContent = 'Errore: ' + error.message;
    toast('Storico ' + imei + ': ' + error.message, 'err');
  }
}

async function openHistory(imei, range) {
  if (!imei) return;
  ensureMap();
  // Lo storico prende il controllo della vista: niente fit automatico della
  // flotta al primo "Esci" e niente flyTo che vinca sul fit del percorso.
  map.trackFitted = true;
  map.stop();
  selectedImei = imei;
  playback.active = true;
  playback.imei = imei;
  const prefs = savedPlaybackPrefs();
  const savedSpeed = [1, 2, 5, 10].indexOf(Number(prefs.speed)) !== -1
    ? Number(prefs.speed) : 1;
  playback.speed = savedSpeed;
  playback.progress = 0;
  playback.playing = false;
  document.querySelectorAll('.playback-speed [data-speed]').forEach(function (button) {
    button.classList.toggle('active', Number(button.getAttribute('data-speed')) === savedSpeed);
  });
  document.body.classList.add('history-mode');
  const panel = document.getElementById('playback-panel');
  if (panel) panel.hidden = false;
  let date = range === 'yesterday' ? localDay(-1)
    : (range && /^\\d{4}-\\d{2}-\\d{2}$/.test(range) ? range : localDay(0));
  let kind = range === 'yesterday' ? 'yesterday' : (range && /^\\d{4}/.test(range) ? 'custom' : 'today');
  // All'apertura riprendiamo l'ultimo filtro scelto dall'utente, se il
  // chiamante non ne impone uno diverso da "oggi".
  if ((!range || range === 'today') && prefs.kind === 'yesterday') {
    kind = 'yesterday'; date = localDay(-1);
  } else if ((!range || range === 'today') && prefs.kind === 'custom' &&
             /^\\d{4}-\\d{2}-\\d{2}$/.test(String(prefs.date || ''))) {
    kind = 'custom'; date = prefs.date;
  }
  markPlaybackDate(kind, date);
  showTab('tab-map', document.querySelector('[data-tab="tab-map"]'));
  renderVehicleCard();
  renderDeviceSidebar();
  updateMarkerSelection();
  await loadHistoryDate(date);
}

function setHistoryDate(kind, value) {
  if (!playback.active) return;
  const date = kind === 'today' ? localDay(0)
    : kind === 'yesterday' ? localDay(-1) : value;
  if (!date) return;
  markPlaybackDate(kind, date);
  loadHistoryDate(date);
}

function exitHistory() {
  playback.active = false;
  playback.playing = false;
  
  cancelPlaybackFrame();
  clearPlaybackLayers();
  playback.points = [];
  playback.stops = [];
  playback.progress = 0;
  document.body.classList.remove('history-mode');
  const panel = document.getElementById('playback-panel');
  if (panel) panel.hidden = true;
  renderMapMarkers();
  restoreLiveMarkers();
  renderDeviceSidebar();
  if (playback.imei) selectVehicle(playback.imei);
}

function clearTrack() {
  if (playback.active) { exitHistory(); return; }
  clearPlaybackLayers();
}

async function loadProvisioning() {
  const imei = document.getElementById('p_imei').value.trim();
  if (!/^\\d{14,16}$/.test(imei)) { log('IMEI non valido: attese 14-16 cifre', 'err'); return; }
  const query = new URLSearchParams({
    host: document.getElementById('p_host').value.trim(),
    port: document.getElementById('p_port').value.trim(),
    apn: document.getElementById('p_apn').value.trim()
  });
  try {
    const response = await api('/provisioning/' + encodeURIComponent(imei) + '/sms.txt?' + query.toString());
    provisioningText = await response.text();
    const pre = document.getElementById('prov');
    pre.textContent = provisioningText;
    pre.style.display = 'block';
    log('comandi generati per ' + imei, 'okv');
  } catch (error) {
    log('provisioning ' + imei + ': ' + error.message, 'err');
  }
}

async function copyProvisioning() {
  if (!provisioningText) { log('nessun comando da copiare', 'err'); return; }
  try { await navigator.clipboard.writeText(provisioningText); log('comandi copiati', 'okv'); }
  catch (error) { log('copia non riuscita', 'err'); }
}

async function checkAuth() {
  try {
    const response = await api('/auth/me');
    const payload = await response.json();
    const who = document.getElementById('who');
    const user = payload.user;
    currentUser = user;
    const dockUsers = document.getElementById('dock-users');
    if (dockUsers) dockUsers.style.display = user.role === 'admin' ? '' : 'none';
    const dockSystem = document.getElementById('dock-system');
    if (dockSystem) dockSystem.style.display = user.role === 'admin' ? '' : 'none';
    const sideUsers = document.getElementById('side-users');
    if (sideUsers) sideUsers.style.display = user.role === 'admin' ? '' : 'none';
    const sideSystem = document.getElementById('side-system');
    if (sideSystem) sideSystem.style.display = user.role === 'admin' ? '' : 'none';
    const displayName = user.full_name || user.username;
    const sideName = document.getElementById('side-name');
    if (sideName) sideName.textContent = displayName;
    const sideRole = document.getElementById('side-role');
    if (sideRole) {
      const roleLabel = user.role === 'admin' ? 'Amministratore'
        : (user.role === 'manager' ? 'Manager flotta' : 'Vista flotta');
      sideRole.textContent = roleLabel +
        (user.tenant_name ? ' \\u00b7 ' + user.tenant_name : '');
    }
    const statusRole = document.getElementById('status-role');
    if (statusRole) {
      statusRole.textContent = user.role === 'admin' ? 'Admin'
        : (user.role === 'manager' ? 'Manager' : 'Vista');
    }
    who.textContent = (user.full_name || user.username) +
      (user.tenant_name ? ' \\u00b7 ' + user.tenant_name : '') +
      (payload.auth === 'open' ? ' \\u00b7 primo avvio senza login' : '');
  } catch (error) {
    if (error.status === 401) { window.location.href = '/login'; return; }
    log('sessione: ' + error.message, 'err');
  }
}

async function logout() {
  try { await fetch('/auth/logout', { method: 'POST' }); } catch (error) {}
  window.location.href = '/login';
}

const ALERT_KIND_LABELS = {
  SOS: 'Pulsante SOS',
  JAMMING: 'Disturbo GPS/GSM',
  UNPLUG: 'Taglio alimentazione',
  THEFT: 'Movimento a motore spento',
  FUEL_THEFT: 'Calo carburante',
  SPEED: 'Velocità',
  GEOFENCE_ENTER: 'Ingresso zona',
  GEOFENCE_EXIT: 'Uscita zona',
  GEOFENCE_CROSS: 'Attraversamento confine',
  IGNITION_OUT_OF_HOURS: 'Accensione fuori orario',
  HARSH_ACCEL: 'Accelerazione brusca',
  HARSH_BRAKE: 'Frenata brusca',
  SAFETY: 'Non conformità sicurezza',
  MAINTENANCE_DUE: 'Manutenzione scaduta'
};

function alertKindLabel(kind) {
  const code = String(kind || '');
  return ALERT_KIND_LABELS[code] || 'Allarme';
}

const ALERT_POSITION_KINDS = [
  'SOS', 'SPEED', 'THEFT', 'FUEL_THEFT', 'JAMMING', 'UNPLUG',
  'GEOFENCE_ENTER', 'GEOFENCE_EXIT', 'GEOFENCE_CROSS', 'IGNITION_OUT_OF_HOURS'
];

function alertPosition(alert) {
  // L'allarme conserva la posizione solo per SOS: per gli altri vale l'ultima
  // posizione nota del mezzo, che in modalita' privacy e' NULL.
  if (hasCoordinates(alert.latitude, alert.longitude)) {
    return { lat: alert.latitude, lon: alert.longitude, privacy: false };
  }
  const device = devices.find(function (item) { return item.imei === alert.imei; });
  // Con la privacy attiva non si usa nessuna coordinata del mezzo, nemmeno
  // quella precedente al cambio: la riga resta senza link.
  if (device && device.privacy_mode) return { lat: null, lon: null, privacy: true };
  if (device && hasCoordinates(device.latitude, device.longitude)) {
    return { lat: device.latitude, lon: device.longitude, privacy: false };
  }
  return { lat: null, lon: null, privacy: false };
}

// SOC: gli allarmi restano in memoria cosi' i filtri rapidi non richiedono
// una nuova chiamata; il server viene interrogato solo da loadAlerts().
const SOC_CRITICAL_KINDS = [
  'SOS', 'JAMMING', 'THEFT', 'UNPLUG', 'FUEL_THEFT', 'IGNITION_OUT_OF_HOURS'
];

const SOC_FILTERS = {
  all: function () { return true; },
  critical: function (alert) { return socIsCritical(alert); },
  sos: function (alert) { return alert.kind === 'SOS'; },
  jamming: function (alert) { return alert.kind === 'JAMMING'; },
  hours: function (alert) { return alert.kind === 'IGNITION_OUT_OF_HOURS'; }
};

const SOC_SEVERITY_CLASS = { CRITICAL: 'bad', HIGH: 'warn', MEDIUM: 'warn', LOW: 'off', INFO: 'off' };
// Le etichette visibili sono in italiano; i valori API restano invariati.
const SOC_SEVERITY_LABELS = {
  CRITICAL: 'Critica', HIGH: 'Alta', MEDIUM: 'Media', LOW: 'Bassa', INFO: 'Informativa'
};

let socAlerts = [];
let socFilter = 'all';

function socIsCritical(alert) {
  if (String(alert.severity || '').toUpperCase() === 'CRITICAL') return true;
  return SOC_CRITICAL_KINDS.indexOf(String(alert.kind || '')) !== -1;
}

function socSeverityLabel(alert) {
  const severity = String(alert.severity || '').toUpperCase() || 'INFO';
  return SOC_SEVERITY_LABELS[severity] || 'Non classificata';
}

function socSeverityBadge(alert) {
  const severity = String(alert.severity || '').toUpperCase() || 'INFO';
  return el('span', { class: 'badge ' + (SOC_SEVERITY_CLASS[severity] || 'off'),
                      text: socSeverityLabel(alert) });
}

function setSocFilter(key) {
  socFilter = SOC_FILTERS[key] ? key : 'all';
  document.querySelectorAll('[data-soc-filter]').forEach(function (chip) {
    const active = chip.getAttribute('data-soc-filter') === socFilter;
    chip.classList.toggle('active', active);
    chip.setAttribute('aria-pressed', active ? 'true' : 'false');
  });
  renderSocAlerts();
}

function renderSocAlerts() {
  const body = document.getElementById('soc-body');
  if (!body) return;
  body.textContent = '';
  document.querySelectorAll('[data-soc-count]').forEach(function (node) {
    const test = SOC_FILTERS[node.getAttribute('data-soc-count')] || SOC_FILTERS.all;
    node.textContent = socAlerts.filter(test).length;
  });
  const alerts = socAlerts.filter(SOC_FILTERS[socFilter] || SOC_FILTERS.all);
  alerts.forEach(function (alert) {
    const position = alertPosition(alert);
    const health = alert.acknowledged_at
      ? el('span', { class: 'muted', text: alert.acknowledged_by || 'preso in carico' })
      : el('button', { class: 'ok tiny soc-ack', text: 'Prendi in carico',
                      onclick: function () { ackAlert(alert.id); } });
    body.appendChild(el('tr', {}, [
      el('td', { class: 'muted', 'data-label': '#', text: '#' + alert.id }),
      el('td', { class: 'muted', 'data-label': 'Ora', text: String(alert.created_at || '').replace('T', ' ') }),
      el('td', { 'data-label': 'Mezzo', text: alert.plate || alert.imei }),
      el('td', { 'data-label': 'Tipo', text: alertKindLabel(alert.kind) }),
      el('td', { 'data-label': 'Gravita' }, [socSeverityBadge(alert)]),
      el('td', { 'data-label': 'Dettaglio', text: alert.detail || '' }),
      el('td', { class: 'cell-actions', 'data-label': 'Presa in carico' }, [
        el('div', { class: 'row actions-grid' }, [
          health,
          hasCoordinates(position.lat, position.lon)
            ? el('a', { class: 'tiny', href: streetViewUrl(position.lat, position.lon),
                        target: '_blank', rel: 'noopener', text: 'Street View' })
            : ALERT_POSITION_KINDS.indexOf(alert.kind) !== -1
              ? el('span', { class: 'muted', text: position.privacy
                  ? 'posizione oscurata (privacy)' : 'posizione non disponibile' })
              : ''
        ])
      ])
    ]));
  });
  const empty = document.getElementById('soc-empty');
  if (empty) {
    empty.hidden = alerts.length > 0;
    if (alerts.length === 0) {
      const openOnly = document.getElementById('soc-open').checked;
      empty.textContent = socAlerts.length
        ? 'Nessun allarme con questo filtro.'
        : (openOnly ? 'Nessun allarme aperto.' : 'Nessun allarme.');
    }
  }
  renderSpatialSoc();
}

async function loadAlerts() {
  const openOnly = document.getElementById('soc-open').checked;
  try {
    const response = await api('/alerts?open_only=' + openOnly + '&limit=100');
    const payload = await response.json();
    socAlerts = payload.alerts || [];
    const openAlertsCount = socAlerts.filter(function (alert) {
      return !alert.acknowledged_at;
    }).length;
    const sideSoc = document.getElementById('side-soc-count');
    if (sideSoc) sideSoc.textContent = openAlertsCount;
    const dashSocCount = document.getElementById('dash-soc-count');
    if (dashSocCount) dashSocCount.textContent = openAlertsCount;
    renderSocAlerts();
  } catch (error) {
    log('allarmi: ' + error.message, 'err');
  }
}

async function ackAlert(id) {
  try {
    await api('/alerts/' + id + '/ack', { method: 'POST' });
    openAlertsFetchedAt = 0;
    log('allarme #' + id + ' preso in carico', 'okv');
    loadAlerts();
    loadAudit();
  } catch (error) {
    log('presa in carico #' + id + ': ' + error.message, 'err');
  }
}

async function loadAudit() {
  try {
    const response = await api('/commands?limit=50');
    const payload = await response.json();
    const body = document.getElementById('audit-body');
    body.textContent = '';
    payload.commands.forEach(function (item) {
      body.appendChild(el('tr', {}, [
        el('td', { class: 'muted', text: String(item.created_at || '').replace('T', ' ') }),
        el('td', {}, [el('code', { text: item.imei })]),
        el('td', { text: item.action }),
        el('td', {}, [el('code', { text: item.command })]),
        el('td', {}, [el('span', { class: 'badge ' + (item.accepted ? 'on' : 'warn'),
                                  text: item.accepted ? 'ok' : 'rifiutato' })]),
        el('td', { class: 'muted', text: item.requested_by || '' })
      ]));
    });
  } catch (error) {
    log('audit: ' + error.message, 'err');
  }
}

function channelSummary(channels) {
  channels = channels || {};
  const email = channels.email || {};
  const sms = channels.sms || {};
  const voice = channels.voice || {};
  function state(item, label, extra) {
    if (!item.enabled) return label + ': spento';
    return label + ': ' + (item.mode || 'live') +
      (item.configured === false ? ' (da configurare)' : '') +
      (extra ? ' · ' + extra : '');
  }
  return [
    state(email, 'Email', email.from || ''),
    state(sms, 'SMS', sms.provider || ''),
    state(voice, 'Voce', voice.provider || '')
  ].join(' · ');
}

async function loadNotificationOutbox() {
  const body = document.getElementById('outbox-body');
  if (!body) return;
  try {
    const response = await api('/notifications/outbox?limit=100');
    const payload = await response.json();
    const summary = document.getElementById('outbox-channels');
    if (summary) summary.textContent = channelSummary(payload.channels);
    body.textContent = '';
    payload.items.forEach(function (item) {
      const status = item.status || 'unknown';
      const badge = status === 'sent' || status === 'simulated' ? 'on'
        : status === 'preview' ? 'warn' : 'off';
      const channel = item.channel === 'email' ? 'Email'
        : item.channel === 'voice' ? 'Voce' : 'SMS';
      const message = item.subject
        ? item.subject + ' — ' + item.body
        : item.body;
      body.appendChild(el('tr', {}, [
        el('td', { class: 'muted', text: String(item.created_at || '').replace('T', ' ') }),
        el('td', { text: channel + (item.provider ? ' / ' + item.provider : '') }),
        el('td', {}, [el('span', { class: 'badge ' + badge, text: status })]),
        el('td', { text: item.recipients || '' }),
        el('td', { style: 'white-space:pre-wrap;max-width:420px',
                   title: (item.detail || '') + ' — ' + (message || ''),
                   text: String(message || '').slice(0, 220) +
                         (String(message || '').length > 220 ? '…' : '') })
      ]));
    });
    const empty = document.getElementById('outbox-empty');
    if (empty) empty.style.display = payload.count ? 'none' : 'block';
  } catch (error) {
    log('outbox: ' + error.message, 'err');
  }
}

async function changePassword() {
  const current = await askText('Cambio password', 'Password attuale', '', 'Avanti');
  if (!current) return;
  const next = await askText('Cambio password', 'Nuova password (almeno 10 caratteri)', '', 'Aggiorna');
  if (!next) return;
  try {
    await api('/auth/password', {
      method: 'POST',
      body: JSON.stringify({ current: current, new: next })
    });
    log('password aggiornata', 'okv');
    showToast('Password aggiornata: la sessione resta valida', 'success');
    checkAuth();
  } catch (error) {
    log('password: ' + error.message, 'err');
    showToast('Password non aggiornata: ' + error.message, 'error');
  }
}

let esgChart = null;

// Modulo non attivo: per un profilo non amministratore la scheda sparisce
// senza pannelli di avviso ne' richieste di attivazione.
function setEsgModuleOff(off) {
  if (!off) return;
  if (currentUser && currentUser.role !== 'admin') {
    setTabVisible('tab-esg', false);
    const active = document.querySelector('.tab.active');
    if (active && active.id === 'tab-esg') {
      showTab('tab-dashboard', document.querySelector('.dock [data-tab="tab-dashboard"]'));
    }
  }
}

async function loadEsg() {
  const days = document.getElementById('esg-days').value;
  try {
    const response = await api('/esg?days=' + days);
    const data = await response.json();
    setEsgModuleOff(false);
    document.getElementById('esg-km').textContent = fmt(data.totals.km, 1);
    document.getElementById('esg-liters').textContent = fmt(data.totals.liters, 1);
    document.getElementById('esg-co2').textContent = fmt(data.totals.co2_kg, 1);
    document.getElementById('esg-perkm').textContent = fmt(data.totals.grams_per_km, 0) + ' g';
    document.getElementById('esg-note').textContent =
      'Stima su ' + fmt(data.assumptions.fuel_l_per_100km, 1) + ' L/100 km e ' +
      fmt(data.assumptions.co2_kg_per_liter, 2) + ' kg CO2/L; distanza da odometro CAN.' +
      ' Indicatore dichiarato, non un report certificato.';
    const body = document.getElementById('esg-body');
    body.textContent = '';
    data.devices.forEach(function (row) {
      body.appendChild(el('tr', {}, [
        el('td', { text: row.plate || row.imei }),
        el('td', {}, [el('code', { text: row.imei })]),
        el('td', { text: fmt(row.km, 1) }),
        el('td', { text: fmt(row.liters, 1) }),
        el('td', { text: fmt(row.co2_kg, 1) }),
        el('td', { text: fmt(row.grams_per_km, 0) }),
        el('td', { text: String(row.days) }),
        el('td', {}, [
          el('span', { class: 'badge ' + (row.params_source === 'veicolo' ? 'on' : 'off'),
                       text: row.params_source === 'veicolo' ? 'propri' : 'flotta' }),
          el('button', { class: 'tiny', text: 'Imposta',
            onclick: function () {
              editEsgParams(row.imei, row.fuel_l_per_100km, row.co2_kg_per_liter);
            } })
        ])
      ]));
    });
    document.getElementById('esg-empty').style.display = data.devices.length ? 'none' : 'block';
    const labels = data.daily.map(function (point) { return point.date.slice(5); });
    const values = data.daily.map(function (point) { return point.co2_kg; });
    const theme = chartTheme();
    if (!esgChart) {
      esgChart = new Chart(document.getElementById('esgChart'), {
        type: 'bar',
        data: { labels: labels, datasets: [{ label: 'CO2 kg', data: values,
          backgroundColor: function (context) { return chartFill(context, theme.accent, theme.faint); },
          hoverBackgroundColor: theme.accent,
          borderRadius: 10, borderSkipped: false }] },
        options: { plugins: { legend: { labels: { color: theme.tick } } },
          scales: chartScales(theme, 10) }
      });
    } else {
      esgChart.data.labels = labels;
      esgChart.data.datasets[0].data = values;
      esgChart.update();
    }
    log('ESG ' + days + ' giorni: ' + fmt(data.totals.km, 1) + ' km, ' +
        fmt(data.totals.co2_kg, 1) + ' kg CO2', 'okv');
  } catch (error) {
    if (error.status === 403) {
      setEsgModuleOff(true);
      log('ESG: modulo non attivo per il cliente', '');
      return;
    }
    log('ESG: ' + error.message, 'err');
  }
}

let currentUser = null;
const TOAST_AUTO_CLOSE_MS = 3500;

// Notifica globale: stack in basso a destra, chiusura automatica o al clic.
// L'uscita e' rimossa dal DOM solo quando toastOut termina davvero.
function showToast(message, type) {
  const stack = document.getElementById('toast-stack');
  if (!stack) return null;
  const kind = (type === 'success' || type === 'error' || type === 'info') ? type : 'info';
  const item = el('div', { class: 'toast-item ' + kind, role: 'status', tabindex: '0' });
  const icon = el('span', {
    class: 'toast-icon', 'aria-hidden': 'true',
    text: kind === 'success' ? '✓' : (kind === 'error' ? '!' : 'i')
  });
  const text = el('span', { class: 'toast-text', text: String(message) });
  item.appendChild(icon);
  item.appendChild(text);
  let timer = null;
  function remove(event) {
    if (event && (event.target !== item || event.animationName !== 'toastOut')) return;
    item.removeEventListener('animationend', remove);
    if (item.parentNode) item.parentNode.removeChild(item);
  }
  function dismiss() {
    if (item.classList.contains('out')) return;
    item.classList.add('out');
    if (timer) { clearTimeout(timer); timer = null; }
  }
  item.addEventListener('animationend', remove);
  item.addEventListener('click', dismiss);
  item.addEventListener('keydown', function (event) {
    if (event.key === 'Enter' || event.key === ' ' || event.key === 'Escape') {
      event.preventDefault();
      dismiss();
    }
  });
  stack.appendChild(item);
  timer = setTimeout(dismiss, TOAST_AUTO_CLOSE_MS);
  return item;
}

// Compatibilita' con i messaggi esistenti: okv -> success, bad/err -> error.
function toast(message, kind) {
  showToast(message, kind === 'okv' ? 'success'
    : (kind === 'bad' || kind === 'err' ? 'error' : 'info'));
}

async function editEsgParams(imei, fuel, factor) {
  const fuelText = await askText('Parametri ESG', 'Consumo in L/100 km per ' + imei +
    ' (vuoto = valore di flotta)', String(fuel), 'Avanti');
  if (fuelText === null) return;
  const factorText = await askText('Parametri ESG', 'Fattore CO2 in kg per litro' +
    ' (vuoto = valore di flotta)', String(factor), 'Salva');
  if (factorText === null) return;
  const query = new URLSearchParams();
  if (fuelText.trim()) query.set('fuel_l_per_100km', fuelText.trim());
  if (factorText.trim()) query.set('co2_kg_per_liter', factorText.trim());
  try {
    await api('/devices/' + encodeURIComponent(imei) + '/esg?' + query.toString(),
              { method: 'POST' });
    toast('Parametri ESG aggiornati per ' + imei, 'okv');
    loadEsg();
  } catch (error) {
    toast('Parametri ESG: ' + error.message, 'bad');
  }
}

let usersCache = [];
let editingUser = null;

async function loadUsers() {
  try {
    const response = await api('/users');
    const payload = await response.json();
    usersCache = payload.users;
    const body = document.getElementById('users-body');
    body.textContent = '';
    payload.users.forEach(function (user) {
      const actions = el('div', { class: 'row' });
      actions.appendChild(el('button', {
        class: 'tiny', text: 'Modifica',
        onclick: function () { editUser(user.username); }
      }));
      actions.appendChild(el('button', {
        class: 'tiny', text: 'Reset password',
        onclick: function () { resetPassword(user.username); }
      }));
      if (user.locked_until) {
        actions.appendChild(el('button', {
          class: 'ok tiny', text: 'Sblocca',
          onclick: function () { unlockUser(user.username); }
        }));
      }
      actions.appendChild(el('button', {
        class: user.active ? 'danger tiny' : 'ok tiny',
        text: user.active ? 'Disattiva' : 'Attiva',
        onclick: function () { toggleUser(user.username, !user.active); }
      }));
      actions.appendChild(el('button', {
        class: 'danger tiny', text: 'Cancella',
        onclick: function () { deleteUser(user.username); }
      }));
      let state;
      if (user.locked_until) state = el('span', { class: 'badge warn', text: 'bloccato' });
      else if (user.must_change) state = el('span', { class: 'badge warn', text: 'cambio password' });
      else state = el('span', { class: 'badge ' + (user.active ? 'on' : 'off'),
                                text: user.active ? 'attivo' : 'disattivato' });
      body.appendChild(el('tr', {}, [
        el('td', {}, [el('code', { text: user.username })]),
        el('td', { text: user.full_name || '\\u2014' }),
        el('td', { text: user.tenant_name || '\\u2014' }),
        el('td', { text: user.role }),
        el('td', {}, [state]),
        el('td', { class: 'muted', text: user.last_login_at
          ? String(user.last_login_at).replace('T', ' ') : '\\u2014' }),
        el('td', {}, [actions])
      ]));
    });
    document.getElementById('users-empty').style.display = payload.count ? 'none' : 'block';
  } catch (error) {
    log('utenti: ' + error.message, 'err');
    toast('Utenti: ' + error.message, 'bad');
  }
}

function editUser(username) {
  const target = usersCache.find(function (item) { return item.username === username; });
  if (!target) return;
  editingUser = username;
  document.getElementById('ue-username').textContent = username;
  document.getElementById('ue_name').value = target.full_name || '';
  document.getElementById('ue_role').value = target.role;
  document.getElementById('ue_tenant').value = target.tenant_name || '';
  document.getElementById('user-edit-panel').style.display = '';
  document.getElementById('ue_name').focus();
}

function cancelUserEdit() {
  editingUser = null;
  document.getElementById('user-edit-panel').style.display = 'none';
}

async function saveUserEdit() {
  if (!editingUser) return;
  const body = {
    role: document.getElementById('ue_role').value,
    tenant: document.getElementById('ue_tenant').value.trim() || null,
    full_name: document.getElementById('ue_name').value.trim() || null
  };
  try {
    await api('/users/' + encodeURIComponent(editingUser) + '/update', {
      method: 'POST', body: JSON.stringify(body)
    });
    toast('Utente ' + editingUser + ' aggiornato', 'okv');
    cancelUserEdit();
    loadUsers();
  } catch (error) {
    toast('Modifica: ' + error.message, 'bad');
  }
}

async function deleteUser(username) {
  const proceed = await askConfirm(
    'Cancellare utente?',
    username + ": l'account viene rimosso e le sessioni aperte cadono. I mezzi restano assegnati al cliente.",
    'Cancella'
  );
  if (!proceed) return;
  try {
    await api('/users/' + encodeURIComponent(username) + '/delete', { method: 'POST' });
    toast('Utente ' + username + ' cancellato', 'okv');
    if (editingUser === username) cancelUserEdit();
    loadUsers();
  } catch (error) {
    toast('Cancellazione: ' + error.message, 'bad');
  }
}

async function createUser() {
  const username = document.getElementById('u_username').value.trim();
  const password = document.getElementById('u_password').value;
  const role = document.getElementById('u_role').value;
  const tenant = document.getElementById('u_tenant').value.trim();
  const fullName = document.getElementById('u_name').value.trim();
  if (!username) { toast('Serve un nome utente', 'bad'); return; }
  if (password.length < 10) {
    toast('La password deve avere almeno 10 caratteri', 'bad');
    return;
  }
  const body = { username: username, password: password, role: role };
  if (tenant) body.tenant = tenant;
  if (fullName) body.full_name = fullName;
  try {
    await api('/users', { method: 'POST', body: JSON.stringify(body) });
    document.getElementById('u_username').value = '';
    document.getElementById('u_password').value = '';
    document.getElementById('u_name').value = '';
    toast('Utente ' + username + ' creato', 'okv');
    loadUsers();
  } catch (error) {
    toast('Creazione: ' + error.message, 'bad');
  }
}

async function resetPassword(username) {
  const password = await askText(
    'Reimposta password',
    'Nuova password per ' + username + ' (almeno 10 caratteri)',
    '',
    'Reimposta'
  );
  if (!password) return;
  try {
    await api('/users/' + encodeURIComponent(username) + '/password', {
      method: 'POST', body: JSON.stringify({ password: password })
    });
    toast('Password di ' + username + ' reimpostata: cambio obbligatorio', 'okv');
    loadUsers();
  } catch (error) {
    toast('Reset: ' + error.message, 'bad');
  }
}

async function unlockUser(username) {
  try {
    await api('/users/' + encodeURIComponent(username) + '/unlock', { method: 'POST' });
    toast(username + ' sbloccato', 'okv');
    loadUsers();
  } catch (error) {
    toast('Sblocco: ' + error.message, 'bad');
  }
}

async function toggleUser(username, active) {
  const proceed = await askConfirm(
    active ? 'Riattivare utente?' : 'Disattivare utente?',
    username + (active ? '' : '. Le sessioni aperte cadono subito.'),
    active ? 'Riattiva' : 'Disattiva'
  );
  if (!proceed) return;
  try {
    await api('/users/' + encodeURIComponent(username) + '/active?active=' + active,
              { method: 'POST' });
    toast(username + (active ? ' riattivato' : ' disattivato'), 'okv');
    loadUsers();
  } catch (error) {
    toast('Utente: ' + error.message, 'bad');
  }
}

async function loadModuleAdmin() {
  await loadModuleRequests();
  try {
    const payload = await (await api('/tenants')).json();
    const select = document.getElementById('module-tenant');
    const current = select.value;
    const tenants = payload.tenants || [];
    select.textContent = '';
    tenants.forEach(function (tenant) {
      select.appendChild(el('option', { value: tenant.name, text: tenant.name }));
    });
    if (current && tenants.some(function (item) { return item.name === current; })) {
      select.value = current;
    }
    select.disabled = !tenants.length;
    if (select.value) loadTenantModules();
  } catch (error) {
    toast('Clienti per i moduli: ' + error.message, 'bad');
  }
}

let moduleSuggestions = {};

function fillModuleSelect(select, items, placeholder) {
  if (!select || select.options.length > 1) return;
  select.textContent = '';
  select.appendChild(el('option', { value: '', text: placeholder }));
  items.forEach(function (item) {
    select.appendChild(el('option', { value: item.id, text: item.label }));
  });
}

// Pre-selezione guidata: scegliendo il verticale si spuntano i moduli
// consigliati per quel settore. Le altre spunte restano come sono, cosi'
// l'amministratore puo' correggerle prima di salvare.
function applyModuleSuggestions() {
  const select = document.getElementById('module-vertical');
  if (!select) return;
  (moduleSuggestions[select.value] || []).forEach(function (key) {
    const box = document.getElementById('module-' + key);
    if (box) box.checked = true;
  });
}

async function loadTenantModules() {
  const name = document.getElementById('module-tenant').value;
  if (!name) return;
  try {
    const payload = await (await api(
      '/admin/tenants/' + encodeURIComponent(name) + '/modules'
    )).json();
    moduleSuggestions = payload.suggestions || {};
    const profile = payload.profile || {};
    const vertical = document.getElementById('module-vertical');
    const pack = document.getElementById('module-package');
    fillModuleSelect(vertical, payload.verticals || [], 'Verticale (non impostato)');
    fillModuleSelect(pack, payload.packages || [], 'Pacchetto (non impostato)');
    if (vertical) vertical.value = profile.vertical || '';
    if (pack) pack.value = profile.package || '';
    (payload.module_keys || []).forEach(function (key) {
      const box = document.getElementById('module-' + key);
      if (box) box.checked = !!payload.modules[key];
    });
    document.querySelectorAll('#vehicle-checks input[data-vehicle]').forEach(function (box) {
      box.checked = (profile.vehicle_types || [])
        .indexOf(box.getAttribute('data-vehicle')) !== -1;
    });
  } catch (error) {
    toast('Scheda cliente: ' + error.message, 'bad');
  }
}

async function saveTenantModules() {
  const name = document.getElementById('module-tenant').value;
  if (!name) { toast('Scegli un cliente', 'bad'); return; }
  const modules = {};
  document.querySelectorAll('#module-checks input[data-module]').forEach(function (box) {
    modules[box.getAttribute('data-module')] = box.checked;
  });
  const vertical = document.getElementById('module-vertical');
  const pack = document.getElementById('module-package');
  const vehicleTypes = [];
  document.querySelectorAll('#vehicle-checks input[data-vehicle]').forEach(function (box) {
    if (box.checked) vehicleTypes.push(box.getAttribute('data-vehicle'));
  });
  const payload = { modules: modules, vehicle_types: vehicleTypes };
  if (vertical && vertical.value) payload.vertical = vertical.value;
  if (pack && pack.value) payload.package = pack.value;
  try {
    await api('/admin/tenants/' + encodeURIComponent(name) + '/modules', {
      method: 'PUT', body: JSON.stringify(payload)
    });
    toast('Scheda di ' + name + ' aggiornata', 'okv');
    loadModuleRequests();
    loadAdminActions();
  } catch (error) {
    toast('Moduli: ' + error.message, 'bad');
  }
}

async function loadModuleRequests() {
  try {
    const payload = await (await api('/admin/module-requests')).json();
    const body = document.getElementById('module-requests-body');
    body.textContent = '';
    payload.requests.forEach(function (request) {
      const actions = el('td', {});
      if (request.status === 'pending') {
        actions.appendChild(el('div', { class: 'row' }, [
          el('button', { class: 'ok tiny', text: 'Approva',
            onclick: function () { decideModuleRequest(request.id, 'approved'); } }),
          el('button', { class: 'danger tiny', text: 'Rifiuta',
            onclick: function () { decideModuleRequest(request.id, 'rejected'); } })
        ]));
      } else {
        actions.appendChild(el('span', { class: 'muted', text: '\u2014' }));
      }
      const tone = request.status === 'pending' ? 'warn'
        : (request.status === 'approved' ? 'on' : 'off');
      body.appendChild(el('tr', {}, [
        el('td', { text: request.tenant }),
        el('td', { text: request.requested_by || '\u2014' }),
        el('td', { text: (request.modules || []).join(', ') || '\u2014' }),
        el('td', { text: request.notes || '\u2014' }),
        el('td', {}, [el('span', { class: 'badge ' + tone, text: request.status })]),
        el('td', { class: 'muted', text: String(request.created_at || '').replace('T', ' ') }),
        actions
      ]));
    });
    document.getElementById('module-requests-empty').style.display =
      payload.count ? 'none' : 'block';
  } catch (error) {
    toast('Richieste moduli: ' + error.message, 'bad');
  }
}

async function decideModuleRequest(id, status) {
  const approved = status === 'approved';
  const proceed = await askConfirm(
    approved ? 'Approvare la richiesta?' : 'Rifiutare la richiesta?',
    approved
      ? 'I moduli richiesti vengono attivati subito per il cliente e la decisione resta nell audit amministrativo.'
      : "I moduli restano spenti e il cliente puo' inviare una nuova richiesta.",
    approved ? 'Approva' : 'Rifiuta'
  );
  if (!proceed) return;
  try {
    const response = await api('/admin/module-requests/' + id + '/decision', {
      method: 'POST', body: JSON.stringify({ status: status })
    });
    const data = await response.json();
    toast('Richiesta ' + (approved ? 'approvata' : 'rifiutata') +
      ' per ' + data.tenant, 'okv');
    loadModuleRequests();
    const select = document.getElementById('module-tenant');
    if (select && select.value === data.tenant) loadTenantModules();
  } catch (error) {
    toast('Decisione moduli: ' + error.message, 'bad');
  }
}

async function createSnapshot() {
  const month = document.getElementById('snap-month').value.trim();
  if (month && !/^\\d{4}-\\d{2}$/.test(month)) {
    toast('Mese nel formato YYYY-MM', 'bad');
    return;
  }
  const query = month ? '?month=' + encodeURIComponent(month) : '';
  try {
    const response = await api('/esg/snapshot' + query, { method: 'POST' });
    const data = await response.json();
    toast('Snapshot ' + data.period + ' creato e sigillato', 'okv');
    loadSnapshots();
  } catch (error) {
    toast('Snapshot: ' + error.message, 'bad');
  }
}

// Ultimo report chiuso: la barra rapida resta a portata di pollice su mobile.
let latestSnapshot = null;

function openLatestSnapshotReport() {
  if (!latestSnapshot) return;
  window.open('/report/' + latestSnapshot.id, '_blank', 'noopener');
}

function downloadLatestSnapshotPdf() {
  if (!latestSnapshot) return;
  window.open('/esg/snapshots/' + latestSnapshot.id + '/pdf', '_blank', 'noopener');
}

async function loadSnapshots() {
  try {
    const response = await api('/esg/snapshots');
    const payload = await response.json();
    const body = document.getElementById('snap-body');
    body.textContent = '';
    // "Ultimo report" e' il periodo piu' recente, indipendente dall'ordine
    // restituito dall'API: a parita' di periodo vince l'id piu' alto.
    const latest = payload.snapshots.reduce(function (best, snap) {
      if (!best) return snap;
      const period = String(snap.period || '');
      const bestPeriod = String(best.period || '');
      if (period > bestPeriod) return snap;
      if (period === bestPeriod && Number(snap.id) > Number(best.id)) return snap;
      return best;
    }, null);
    latestSnapshot = latest;
    const quick = document.getElementById('report-quick');
    if (quick) quick.hidden = !latest;
    const quickPeriod = document.getElementById('report-quick-period');
    if (quickPeriod) quickPeriod.textContent = latest ? latest.period : '\\u2014';
    payload.snapshots.forEach(function (snap) {
      const label = 'report ' + snap.period;
      body.appendChild(el('tr', {}, [
        el('td', { 'data-label': 'Periodo', text: snap.period }),
        el('td', { class: 'muted', 'data-label': 'Creato', text: String(snap.created_at || '').replace('T', ' ') }),
        el('td', { class: 'muted', 'data-label': 'Da', text: snap.created_by || '\\u2014' }),
        el('td', { 'data-label': 'Impronta' }, [el('code', { text: snap.digest.slice(0, 12) + '...' })]),
        el('td', { class: 'cell-actions', 'data-label': 'Report' }, [
          el('div', { class: 'row actions-grid' }, [
            el('button', { class: 'tiny snap-action', text: 'Apri report',
              title: 'Apri il ' + label, 'aria-label': 'Apri il ' + label,
              onclick: function () { window.open('/report/' + snap.id, '_blank', 'noopener'); } }),
            el('button', { class: 'tiny snap-action', text: 'Scarica PDF',
              title: 'Scarica il PDF del ' + label, 'aria-label': 'Scarica il PDF del ' + label,
              onclick: function () { window.open('/esg/snapshots/' + snap.id + '/pdf', '_blank', 'noopener'); } }),
            el('button', { class: 'tiny snap-action', text: 'Verifica',
              onclick: function () { openSnapshot(snap.id); } }),
            el('button', { class: 'tiny snap-action', text: 'Crea link',
              onclick: function () { createReportLink(snap.id); } }),
            el('button', { class: 'tiny snap-action', text: 'Invia',
              onclick: function () { sendReport(snap.id); } })
          ])
        ])
      ]));
    });
    document.getElementById('snap-note').textContent = payload.count
      ? 'Lo snapshot congela i numeri del mese: non viene ricalcolato.'
      : 'Nessuno snapshot: chiudi un mese per congelarne i numeri.';
    fillLinkSnapshots(payload.snapshots);
    loadLinks();
  } catch (error) {
    if (error.status === 403) { setEsgModuleOff(true); return; }
    toast('Snapshot: ' + error.message, 'bad');
  }
}

async function openSnapshot(id) {
  try {
    const response = await api('/esg/snapshots/' + id);
    const data = await response.json();
    const totals = data.report.totals;
    const state = data.signature_ok ? 'firma valida'
      : (data.digest_ok ? 'non firmato' : 'impronta alterata');
    toast('Mese ' + data.snapshot.period + ': ' + fmt(totals.km, 1) + ' km, ' +
          fmt(totals.co2_kg, 1) + ' kg CO2. ' + state,
          data.signature_ok ? 'okv' : (data.digest_ok ? '' : 'bad'));
  } catch (error) {
    toast('Snapshot: ' + error.message, 'bad');
  }
}

async function loadKeys() {
  const rotate = document.getElementById('rotate-key');
  const isAdmin = currentUser && currentUser.role === 'admin';
  if (rotate) rotate.style.display = isAdmin ? '' : 'none';
  if (!isAdmin) return;
  try {
    const response = await api('/esg/signing-keys');
    const payload = await response.json();
    const body = document.getElementById('keys-body');
    body.textContent = '';
    payload.keys.forEach(function (key) {
      body.appendChild(el('tr', {}, [
        el('td', {}, [el('code', { text: key.fingerprint })]),
        el('td', { class: 'muted', text: String(key.created_at || '').replace('T', ' ') }),
        el('td', { text: key.created_by || 'setup' }),
        el('td', {}, [el('span', { class: 'badge ' + (key.active ? 'on' : 'off'),
                                  text: key.active ? 'attiva' : 'ritirata' })]),
        el('td', { text: String(key.snapshots || 0) })
      ]));
    });
  } catch (error) {
    toast('Chiavi: ' + error.message, 'bad');
  }
}

async function rotateKey() {
  const proceed = await askConfirm(
    'Ruotare la chiave di firma?',
    'Gli snapshot gia chiusi restano verificabili con la chiave che li ha firmati. La chiave precedente viene archiviata.',
    'Ruota'
  );
  if (!proceed) return;
  try {
    const response = await api('/esg/signing-key/rotate', { method: 'POST' });
    const data = await response.json();
    toast('Nuova chiave attiva: ' + data.fingerprint, 'okv');
    loadKeys();
  } catch (error) {
    toast('Rotazione: ' + error.message, 'bad');
  }
}

const DEFAULT_DOC_TITLE = document.title;
const PLATFORM_BRAND = __PLATFORM_BRAND_JS__;

// Se il nome azienda/tenant coincide col marchio di piattaforma, il chip
// prodotto non si ripete accanto all'h1. Il nome del tenant non cambia.
function syncBrandChip() {
  const title = document.getElementById('brand-title');
  const chip = document.querySelector('.topbar .brand-product');
  if (!title || !chip) return;
  const same = title.textContent.trim().toLowerCase() === PLATFORM_BRAND.trim().toLowerCase();
  chip.hidden = same;
}

// Nome e logo del Branding valgono anche per l'intestazione, non solo per il
// PDF: la topbar e il titolo della scheda si aggiornano appena arrivano i dati.
function applyBrandingHeader(data) {
  const name = data && data.display_name ? String(data.display_name).trim() : '';
  const title = document.getElementById('brand-title');
  if (title && name) title.textContent = name;
  syncBrandChip();
  document.title = name ? name + ' - ' + PLATFORM_BRAND : DEFAULT_DOC_TITLE;
  const logo = document.getElementById('brand-logo-top');
  if (!logo) return;
  const mark = logo.parentElement;
  if (data && data.has_logo) {
    logo.src = '/branding/logo?v=' + Date.now();
    logo.hidden = false;
    if (mark) mark.classList.add('has-logo');
  } else {
    logo.hidden = true;
    logo.removeAttribute('src');
    if (mark) mark.classList.remove('has-logo');
  }
}

async function loadBrandingHeader() {
  try {
    const data = await (await api('/branding')).json();
    applyBrandingHeader(data);
  } catch (error) { /* la topbar resta sul nome predefinito */ }
}

function applyBranding(data) {
  if (!data) return;
  applyBrandingHeader(data);
  const note = document.getElementById('brand-logo-note');
  const nameInput = document.getElementById('brand-name');
  const colorInput = document.getElementById('brand-color');
  if (nameInput) nameInput.value = data.display_name || '';
  if (colorInput) colorInput.value = data.primary_color || '#0e7490';
  if (note) {
    note.textContent = data.has_logo
      ? 'logo caricato (' + data.logo_mime + ')' : 'nessun logo';
  }
  const bgInput = document.getElementById('brand-bg-url');
  if (bgInput) bgInput.value = data.bg_mode === 'custom' ? (data.bg_image || '') : '';
  const bgNote = document.getElementById('brand-bg-note');
  if (bgNote) {
    if (data.bg_mode === 'none') {
      bgNote.textContent = data.has_saved_bg
        ? 'nessuno sfondo; quello salvato resta e si riattiva'
        : 'nessuno sfondo, scelto dal cliente';
    } else if (data.has_bg_file) bgNote.textContent = 'immagine caricata';
    else if (data.bg_image) bgNote.textContent = 'URL salvato';
    else if (data.bg_default) bgNote.textContent = 'predefinito del server';
    else bgNote.textContent = 'nessuno sfondo';
  }
  const bgRestore = document.getElementById('brand-bg-restore');
  if (bgRestore) {
    bgRestore.style.display = data.has_saved_bg && data.bg_mode !== 'custom' ? '' : 'none';
  }
  previewBrandBackground(data.bg_url || '');
}

async function loadBranding() {
  try {
    const response = await api('/branding');
    applyBranding(await response.json());
  } catch (error) {
    toast('Branding: ' + error.message, 'bad');
  }
}

async function saveBranding() {
  const name = document.getElementById('brand-name').value.trim();
  const color = document.getElementById('brand-color').value.trim();
  try {
    const response = await api('/branding', {
      method: 'POST',
      body: JSON.stringify({ display_name: name, primary_color: color })
    });
    const data = await response.json();
    // Un logo scelto ma non ancora caricato viene inviato con lo stesso Salva.
    const input = document.getElementById('brand-logo');
    if (input && input.files && input.files[0]) {
      await uploadBrandLogo();
      return;
    }
    applyBranding(data);
    toast('Branding salvato', 'okv');
  } catch (error) {
    toast('Branding: ' + error.message, 'bad');
  }
}

async function uploadBrandLogo() {
  const input = document.getElementById('brand-logo');
  const file = input && input.files && input.files[0];
  if (!file) { toast('Scegli un file PNG o JPEG', 'bad'); return; }
  if (file.size > 512 * 1024) { toast('Logo troppo grande: massimo 512 KB', 'bad'); return; }
  // La pillola di vetro segue il caricamento reale: XHR espone upload.onprogress.
  const upload = window.GlassUpload ? GlassUpload.forInput(input) : null;
  try {
    const form = new FormData();
    form.append('file', file, file.name || 'logo');
    let data;
    if (upload) {
      data = await upload.send('/branding/logo', { method: 'POST', body: form });
      upload.succeed('Logo caricato');
    } else {
      const response = await fetch('/branding/logo', { method: 'POST', body: form });
      if (!response.ok) {
        let detail = 'HTTP ' + response.status;
        try { const body = await response.json(); if (body.detail) detail = body.detail; } catch (e) {}
        throw new Error(detail);
      }
      data = await response.json();
    }
    input.value = '';
    applyBranding(data);
    toast('Logo caricato', 'okv');
  } catch (error) {
    if (upload) upload.fail('Logo non caricato');
    toast('Logo: ' + error.message, 'bad');
  }
}

async function removeBrandLogo() {
  const proceed = await askConfirm(
    'Rimuovere il logo?',
    'Il PDF del report tornera senza logo, con il solo nome.',
    'Rimuovi'
  );
  if (!proceed) return;
  try {
    const response = await api('/branding/logo', { method: 'DELETE' });
    applyBranding(await response.json());
    toast('Logo rimosso', 'okv');
  } catch (error) {
    toast('Logo: ' + error.message, 'bad');
  }
}

function previewBrandBackground(url) {
  const box = document.getElementById('brand-bg-preview');
  if (!box) return;
  if (url) box.style.setProperty('--bg-preview-image', 'url("' + url + '")');
  else box.style.removeProperty('--bg-preview-image');
}

async function saveBrandBackground() {
  const input = document.getElementById('brand-bg-url');
  const url = input ? input.value.trim() : '';
  try {
    const response = await api('/branding/background', {
      method: 'POST',
      body: JSON.stringify({ url: url })
    });
    const data = await response.json();
    toast(url ? 'Sfondo salvato' : 'Sfondo rimosso', 'okv');
    applyBranding(data);
  } catch (error) {
    toast('Sfondo: ' + error.message, 'bad');
  }
}

async function uploadBrandBackground() {
  const input = document.getElementById('brand-bg-file');
  const file = input && input.files && input.files[0];
  if (!file) { toast('Scegli un PNG, JPEG o WebP', 'bad'); return; }
  if (file.size > 1.5 * 1024 * 1024) { toast('Immagine troppo grande: massimo 1,5 MB', 'bad'); return; }
  const upload = window.GlassUpload ? GlassUpload.forInput(input) : null;
  try {
    let data;
    if (upload) {
      data = await upload.send('/branding/background/file', {
        method: 'POST',
        headers: { 'Content-Type': file.type || 'application/octet-stream' },
        body: file
      });
      upload.succeed('Sfondo caricato');
    } else {
      const response = await fetch('/branding/background/file', {
        method: 'POST',
        headers: { 'Content-Type': file.type || 'application/octet-stream' },
        body: file
      });
      if (!response.ok) {
        let detail = 'HTTP ' + response.status;
        try { const body = await response.json(); if (body.detail) detail = body.detail; } catch (e) {}
        throw new Error(detail);
      }
      data = await response.json();
    }
    input.value = '';
    toast('Sfondo caricato', 'okv');
    applyBranding(data);
  } catch (error) {
    if (upload) upload.fail('Sfondo non caricato');
    toast('Sfondo: ' + error.message, 'bad');
  }
}

async function reactivateBrandBackground() {
  try {
    const response = await api('/branding/background', {
      method: 'POST',
      body: JSON.stringify({ mode: 'custom' })
    });
    applyBranding(await response.json());
    toast('Sfondo riattivato', 'okv');
  } catch (error) {
    toast('Sfondo: ' + error.message, 'bad');
  }
}

async function setBrandBackgroundMode(mode) {
  const none = mode === 'none';
  const proceed = await askConfirm(
    none ? 'Togliere lo sfondo?' : 'Usare il predefinito del server?',
    none
      ? 'Dashboard, report e verifica del cliente tornano al tema pulito, senza foto ne velo.'
      : 'Il cliente eredita lo sfondo configurato sul server, se presente.',
    none ? 'Togli' : 'Usa predefinito'
  );
  if (!proceed) return;
  try {
    const response = await api('/branding/background', {
      method: 'POST',
      body: JSON.stringify({ mode: mode })
    });
    const data = await response.json();
    applyBranding(data);
    toast(none ? 'Sfondo tolto' : 'Sfondo predefinito', 'okv');
  } catch (error) {
    toast('Sfondo: ' + error.message, 'bad');
  }
}

async function loadNotificationSettings() {
  if (!currentUser || (currentUser.role !== 'admin' && currentUser.role !== 'manager')) return;
  try {
    const response = await api('/notifications');
    const data = await response.json();
    document.getElementById('notify-emails').value = data.emails || '';
    document.getElementById('notify-phones').value = data.phones || '';
    const channels = document.getElementById('notify-channels');
    if (channels) channels.textContent = channelSummary(data.channels);
  } catch (error) {
    toast('Destinatari: ' + error.message, 'bad');
  }
}

async function saveNotificationSettings() {
  const emails = document.getElementById('notify-emails').value.trim();
  const phones = document.getElementById('notify-phones').value.trim();
  try {
    await api('/notifications', { method: 'POST', body: JSON.stringify({
      emails: emails, phones: phones }) });
    toast('Destinatari salvati', 'okv');
    loadNotificationSettings();
  } catch (error) {
    toast('Destinatari: ' + error.message, 'bad');
  }
}

function previewBrandingPdf() {
  const query = new URLSearchParams();
  const name = document.getElementById('brand-name').value.trim();
  const color = document.getElementById('brand-color').value.trim();
  if (name) query.set('display_name', name);
  if (color) query.set('primary_color', color);
  const suffix = query.toString() ? '?' + query.toString() : '';
  window.open('/branding/preview.pdf' + suffix, '_blank');
}

async function loadLinkBlocks() {
  const body = document.getElementById('blocks-body');
  const empty = document.getElementById('blocks-empty');
  if (!body || !currentUser || currentUser.role !== 'admin') return;
  try {
    const response = await api('/links/blocked');
    const payload = await response.json();
    body.textContent = '';
    payload.blocks.forEach(function (item) {
      const state = item.blocked ? 'bloccato' : 'in osservazione';
      body.appendChild(el('tr', {}, [
        el('td', { text: item.ip }),
        el('td', { text: String(item.failures) }),
        el('td', { class: 'muted', text: String(item.first_at || '').replace('T', ' ') }),
        el('td', { class: 'muted', text: item.blocked_until
          ? String(item.blocked_until).replace('T', ' ') : '\\u2014' }),
        el('td', {}, [
          el('span', { class: 'badge ' + (item.blocked ? 'off' : 'on'), text: state }),
          el('button', { class: 'tiny', text: 'Sblocca',
            onclick: function () { unblockIp(item.ip); } })
        ])
      ]));
    });
    if (empty) empty.style.display = payload.blocks.length ? 'none' : 'block';
  } catch (error) {
    toast('Blocchi: ' + error.message, 'bad');
  }
}

async function unblockIp(ip) {
  const proceed = await askConfirm(
    'Sbloccare ' + ip + '?',
    'Tentativi e blocco vengono azzerati subito.',
    'Sblocca'
  );
  if (!proceed) return;
  try {
    await api('/links/unblock?ip=' + encodeURIComponent(ip), { method: 'POST' });
    toast('Indirizzo sbloccato', 'okv');
    loadLinkBlocks();
  } catch (error) {
    toast('Sblocco: ' + error.message, 'bad');
  }
}

function exportDataset(dataset, format) {
  window.location = '/export/' + dataset + '?format=' + format;
}

function exportTrips(format) {
  const hours = Number(document.getElementById('activity-hours').value || 24);
  window.location = '/export/trips?format=' + format + '&hours=' + hours;
}

function exportPositions(format) {
  const imei = document.getElementById('export-imei').value.trim();
  const hours = Number(document.getElementById('export-hours').value || 24);
  if (!imei) { toast("Indica l'IMEI da esportare", 'bad'); return; }
  window.location = '/export/positions?format=' + format + '&imei=' +
    encodeURIComponent(imei) + '&hours=' + hours;
}

function exportHistory(format) {
  if (!playback.active || !playback.imei) {
    toast('Apri prima uno storico dalla mappa', 'bad');
    return;
  }
  const dateInput = document.getElementById('pb-date');
  const date = (dateInput && dateInput.value) || localDay(0);
  const query = new URLSearchParams({
    date: date,
    tz_offset: String(new Date().getTimezoneOffset()),
    format: format
  });
  window.location = '/positions/' + encodeURIComponent(playback.imei) +
    '/history/export?' + query.toString();
}

function geofenceShapeLabel(shape) {
  return shape === 'polygon' ? 'Poligono'
    : shape === 'line' ? 'Linea di confine' : 'Cerchio';
}

function geofenceScheduleText(schedule) {
  if (!Array.isArray(schedule) || !schedule.length) return 'Sempre attivo';
  const labels = ['Lun', 'Mar', 'Mer', 'Gio', 'Ven', 'Sab', 'Dom'];
  return schedule.map(function (window) {
    const days = (window.days || []).slice().sort(function (a, b) { return a - b; });
    let dayText = days.map(function (day) { return labels[day] || '?'; }).join(', ');
    if (days.length === 7) dayText = 'Tutti i giorni';
    else if (days.length === 5 && days[0] === 0 && days[4] === 4) dayText = 'Lun–Ven';
    else if (days.length === 2 && days[0] === 5 && days[1] === 6) dayText = 'Sab–Dom';
    return dayText + ' ' + window.start + '–' + (window.end === '24:00' ? '24' : window.end);
  }).join(' · ');
}

function renderGeofenceLayers() {
  if (!map) return;
  if (geofenceLayer) map.removeLayer(geofenceLayer);
  geofenceLayer = L.layerGroup().addTo(map);
  geofences.forEach(function (zone) {
    const shape = zone.shape || 'circle';
    const style = {
      color: '#38bdf8', weight: 2, opacity: .9, fillColor: '#38bdf8',
      fillOpacity: shape === 'line' ? 0 : .10,
      dashArray: shape === 'line' ? '8 6' : null
    };
    let layer = null;
    if (shape === 'polygon') {
      layer = L.polygon((zone.geometry || []).map(function (point) {
        return [Number(point[0]), Number(point[1])];
      }), style);
    } else if (shape === 'line') {
      layer = L.polyline((zone.geometry || []).map(function (point) {
        return [Number(point[0]), Number(point[1])];
      }), style);
    } else {
      layer = L.circle([Number(zone.latitude), Number(zone.longitude)], {
        radius: Number(zone.radius_m || 0), color: style.color, weight: style.weight,
        fillColor: style.fillColor, fillOpacity: style.fillOpacity
      });
    }
    if (layer) layer.bindTooltip(zone.name, { sticky: true }).addTo(geofenceLayer);
  });
}

function geofenceVertexMarker(point, index, label) {
  const marker = L.circleMarker(point, {
    radius: 6, color: '#fbbf24', fillColor: '#fbbf24', fillOpacity: 1,
    bubblingMouseEvents: false
  });
  marker.bindTooltip(label || ('Vertice ' + (index + 1) + ' · clic per rimuovere'));
  marker.on('click', function (event) {
    L.DomEvent.stopPropagation(event);
    removeGeofencePoint(index);
  });
  return marker;
}

function geofenceRadius(value) {
  const radius = Number(value);
  if (!isFinite(radius)) return 500;
  return Math.max(25, Math.min(50000, Math.round(radius)));
}

function writeGeofenceCircleFields(center, radius) {
  const lat = document.getElementById('g_lat');
  const lon = document.getElementById('g_lon');
  const rad = document.getElementById('g_radius');
  if (lat) lat.value = Number(center[0]).toFixed(7);
  if (lon) lon.value = Number(center[1]).toFixed(7);
  if (rad) rad.value = String(geofenceRadius(radius));
}

function drawGeofenceDraft() {
  if (!map) return;
  if (!geofenceDraftLayer) geofenceDraftLayer = L.layerGroup().addTo(map);
  geofenceDraftLayer.clearLayers();
  if (!geofenceDraft.length) return;
  const shape = document.getElementById('g_shape').value;
  const style = { color: '#fbbf24', weight: 3, dashArray: '7 5', fillOpacity: .08 };
  if (shape === 'circle') {
    if (!geofenceCircle) return;
    L.circle(geofenceCircle.center, {
      radius: geofenceCircle.radius, color: style.color, weight: style.weight,
      dashArray: style.dashArray, fillColor: style.color, fillOpacity: .12
    }).addTo(geofenceDraftLayer);
    geofenceVertexMarker(geofenceCircle.center, 0,
      'Centro · clic per annullare').addTo(geofenceDraftLayer);
    if (geofenceDraft.length > 1) {
      geofenceVertexMarker(geofenceDraft[1], 1,
        'Bordo · clic per annullare').addTo(geofenceDraftLayer);
    }
    return;
  }
  const points = geofenceDraft.map(function (point) { return [point[0], point[1]]; });
  if (shape === 'polygon' && points.length >= 3) {
    L.polygon(points, style).addTo(geofenceDraftLayer);
  } else if (points.length >= 2) {
    L.polyline(points, style).addTo(geofenceDraftLayer);
  }
  geofenceDraft.forEach(function (point, index) {
    geofenceVertexMarker(point, index).addTo(geofenceDraftLayer);
  });
}

function geofenceGeometryText() {
  const shape = document.getElementById('g_shape').value;
  if (shape === 'circle') {
    let center = geofenceCircle ? geofenceCircle.center : null;
    let radius = geofenceCircle ? geofenceCircle.radius : null;
    if (!center) {
      const lat = Number(document.getElementById('g_lat').value);
      const lon = Number(document.getElementById('g_lon').value);
      if (isFinite(lat) && isFinite(lon) && document.getElementById('g_lat').value !== '' &&
          document.getElementById('g_lon').value !== '') {
        center = [lat, lon];
        radius = Number(document.getElementById('g_radius').value || 500);
      }
    }
    if (center) {
      return 'Centro ' + center[0].toFixed(6) + ', ' + center[1].toFixed(6) +
        ' · raggio ' + radius + ' m';
    }
    return '';
  }
  if (!geofenceDraft.length) return '';
  const label = shape === 'polygon' ? 'Poligono' : 'Linea';
  return label + ' · ' + geofenceDraft.length + ' punti\\n' +
    geofenceDraft.map(function (point) {
      return point[0].toFixed(7) + ', ' + point[1].toFixed(7);
    }).join('\\n');
}

function writeGeofenceGeometryField() {
  const field = document.getElementById('g_geometry');
  if (field) field.value = geofenceGeometryText();
}

function updateGeofenceSummary() {
  const box = document.getElementById('g_draw_summary');
  if (!box) return;
  if (!geofenceDraft.length) {
    box.textContent = '';
    writeGeofenceGeometryField();
    return;
  }
  const shape = document.getElementById('g_shape').value;
  if (shape === 'circle' && geofenceCircle) {
    box.textContent = 'Centro ' + geofenceCircle.center[0].toFixed(6) + ', ' +
      geofenceCircle.center[1].toFixed(6) + ' · raggio ' + geofenceCircle.radius + ' m';
    writeGeofenceGeometryField();
    return;
  }
  const shown = geofenceDraft.slice(0, 8).map(function (point) {
    return point[0].toFixed(6) + ', ' + point[1].toFixed(6);
  });
  const more = geofenceDraft.length > shown.length
    ? ' · +' + (geofenceDraft.length - shown.length) + ' altri' : '';
  box.textContent = geofenceDraft.length + ' punti: ' + shown.join(' · ') + more;
  writeGeofenceGeometryField();
}

function addGeofencePoint(latlng) {
  if (!geofenceDrawing) return;
  const shape = document.getElementById('g_shape').value;
  const point = [Number(latlng.lat.toFixed(7)), Number(latlng.lng.toFixed(7))];
  const hint = document.getElementById('g_draw_hint');
  if (shape === 'circle') {
    if (!geofenceCircle) {
      geofenceCircle = {
        center: point,
        radius: geofenceRadius(document.getElementById('g_radius').value)
      };
      geofenceDraft = [point];
      writeGeofenceCircleFields(point, geofenceCircle.radius);
      if (hint) hint.textContent = 'Clicca un punto sul bordo per definire il raggio.';
    } else {
      const distance = map.distance(
        L.latLng(geofenceCircle.center[0], geofenceCircle.center[1]), latlng);
      geofenceCircle.radius = geofenceRadius(distance);
      geofenceDraft = [geofenceCircle.center, point];
      writeGeofenceCircleFields(geofenceCircle.center, geofenceCircle.radius);
      geofenceDrawing = false;
      if (hint) {
        hint.textContent = 'Raggio ' + geofenceCircle.radius + ' m: premi Salva area.';
      }
    }
    drawGeofenceDraft();
    updateGeofenceDrawingButtons();
    updateGeofenceSummary();
    return;
  }
  geofenceDraft.push(point);
  drawGeofenceDraft();
  updateGeofenceDrawingButtons();
  updateGeofenceSummary();
  if (hint) hint.textContent = geofenceDraft.length + ' punti: continua a cliccare la mappa.';
}

function removeGeofencePoint(index) {
  const shape = document.getElementById('g_shape').value;
  const hint = document.getElementById('g_draw_hint');
  if (shape === 'circle') {
    if (geofenceDraft.length > 1 && geofenceCircle) {
      geofenceDraft = [geofenceCircle.center];
      geofenceCircle.radius = geofenceRadius(document.getElementById('g_radius').value);
      writeGeofenceCircleFields(geofenceCircle.center, geofenceCircle.radius);
      geofenceDrawing = true;
      if (hint) hint.textContent = 'Clicca di nuovo il bordo per ridisegnare il raggio.';
    } else {
      geofenceDraft = [];
      geofenceCircle = null;
      geofenceDrawing = true;
      ['g_lat', 'g_lon'].forEach(function (id) {
        const input = document.getElementById(id);
        if (input) input.value = '';
      });
      if (hint) hint.textContent = 'Clicca il centro del cerchio.';
    }
    drawGeofenceDraft();
    updateGeofenceDrawingButtons();
    updateGeofenceSummary();
    return;
  }
  if (!geofenceDraft.length) return;
  const at = index < 0 || index >= geofenceDraft.length
    ? geofenceDraft.length - 1 : index;
  geofenceDraft.splice(at, 1);
  geofenceDrawing = true;
  drawGeofenceDraft();
  updateGeofenceDrawingButtons();
  updateGeofenceSummary();
  if (hint) {
    hint.textContent = geofenceDraft.length
      ? geofenceDraft.length + ' punti: continua a cliccare la mappa.'
      : 'Clicca sulla mappa per aggiungere il primo punto.';
  }
}

function undoGeofencePoint() {
  if (!geofenceDraft.length) return;
  removeGeofencePoint(geofenceDraft.length - 1);
}

function updateGeofenceDrawingButtons() {
  const shape = document.getElementById('g_shape').value;
  const start = document.getElementById('g_draw_start');
  const finish = document.getElementById('g_draw_finish');
  const cancel = document.getElementById('g_draw_cancel');
  const undo = document.getElementById('g_draw_undo');
  if (start) start.disabled = geofenceDrawing;
  if (finish) finish.disabled = shape === 'circle' ? true : !geofenceDrawing;
  if (cancel) cancel.disabled = !geofenceDrawing && !geofenceDraft.length;
  if (undo) undo.disabled = !geofenceDraft.length;
  const count = document.getElementById('g_draw_count');
  if (count) {
    count.textContent = shape === 'circle'
      ? (geofenceDraft.length ? 'cerchio pronto' : '0 punti')
      : geofenceDraft.length + ' punti';
  }
  const actions = document.getElementById('map-geofence-actions');
  if (actions) actions.style.display =
    (geofenceDrawing || geofenceDraft.length) ? 'flex' : 'none';
}

function clearGeofenceDraft() {
  geofenceDraft = [];
  geofenceCircle = null;
  geofenceDrawing = false;
  document.body.classList.remove('geofence-drawing');
  if (geofenceDraftLayer) geofenceDraftLayer.clearLayers();
  updateGeofenceDrawingButtons();
  updateGeofenceSummary();
  const hint = document.getElementById('g_draw_hint');
  if (hint) {
    const shape = document.getElementById('g_shape').value;
    hint.textContent = shape === 'circle'
      ? 'Clicca “Disegna sulla mappa”, poi il centro e un punto sul bordo.'
      : 'Per il poligono servono almeno 3 punti; per la linea 2.';
  }
}

function updateGeofenceShape() {
  const shape = document.getElementById('g_shape').value;
  const circle = document.getElementById('g_circle_fields');
  if (circle) circle.style.display = shape === 'circle' ? 'flex' : 'none';
  clearGeofenceDraft();
  const hint = document.getElementById('g_draw_hint');
  if (hint) {
    hint.textContent = shape === 'circle'
      ? 'Clicca “Disegna sulla mappa”, poi il centro e un punto sul bordo.'
      : 'Scegli “Disegna sulla mappa”, poi clicca i vertici.';
  }
}

function forceGeofenceMapView() {
  ensureMap();
  // Google JS e l'overlay Leaflet restano attivi: il disegno non cambia base.
  if (googleMap) syncGoogleView();
  if (map) setTimeout(function () { map.invalidateSize(); }, 120);
}

function startGeofenceDrawing() {
  if (!document.getElementById('g_name').value.trim()) {
    toast('Scrivi il nome della zona prima di disegnare', 'bad');
    return;
  }
  ensureMap();
  clearGeofenceDraft();
  geofenceDrawing = true;
  document.body.classList.add('geofence-drawing');
  showTab('tab-map', document.querySelector('[data-tab="tab-map"]'));
  // Marker e disegno vivono sull'overlay interattivo, con Google o OSM sotto.
  forceGeofenceMapView();
  // Su telefono la scheda SOC puo' essere scorsa in basso: la mappa e i suoi
  // comandi devono tornare visibili subito.
  window.scrollTo(0, 0);
  const shape = document.getElementById('g_shape').value;
  drawGeofenceDraft();
  updateGeofenceDrawingButtons();
  updateGeofenceSummary();
  const hint = document.getElementById('g_draw_hint');
  if (hint) {
    hint.textContent = shape === 'circle'
      ? 'Clicca il centro del cerchio sulla mappa.'
      : 'Clicca sulla mappa per aggiungere i punti.';
  }
}

function finishGeofenceDrawing() {
  const shape = document.getElementById('g_shape').value;
  if (shape === 'circle') {
    if (!geofenceCircle) { toast('Clicca prima il centro del cerchio', 'bad'); return; }
    geofenceDrawing = false;
    updateGeofenceDrawingButtons();
    const hint = document.getElementById('g_draw_hint');
    if (hint) hint.textContent = 'Cerchio pronto: premi Salva area.';
    return;
  }
  const minimum = shape === 'polygon' ? 3 : 2;
  if (geofenceDraft.length < minimum) {
    toast(shape === 'polygon' ? 'Servono almeno 3 vertici' : 'Servono almeno 2 punti', 'bad');
    return;
  }
  geofenceDrawing = false;
  updateGeofenceDrawingButtons();
  const hint = document.getElementById('g_draw_hint');
  if (hint) hint.textContent = geofenceDraft.length + ' punti pronti: premi Salva area.';
}

function cancelGeofenceDrawing() {
  clearGeofenceDraft();
  if (document.getElementById('tab-map').classList.contains('active')) {
    showTab('tab-soc', document.querySelector('[data-tab="tab-soc"]'));
  }
}

function buildGeofenceSchedule() {
  if (!document.getElementById('g_schedule').checked) return [];
  const from = document.getElementById('g_from').value;
  const to = document.getElementById('g_to').value;
  const weekdays = document.getElementById('g_weekdays').checked;
  const weekend = document.getElementById('g_weekend').checked;
  if (!weekdays && !weekend) throw new Error('Seleziona almeno un giorno');
  if (!from || !to) throw new Error('Indica ora di inizio e fine');
  const windows = [];
  if (weekdays) windows.push({ days: [0, 1, 2, 3, 4], start: from, end: to });
  if (weekend) windows.push({ days: [5, 6], start: '00:00', end: '24:00' });
  return windows;
}

async function loadGeofences(force) {
  const body = document.getElementById('geo-body');
  const empty = document.getElementById('geo-empty');
  if (!body) return;
  // Passando tra mappa e SOC entro pochi secondi si riusano le zone gia'
  // caricate; il pulsante Aggiorna e le modifiche forzano la richiesta.
  if (!force && geofencesFetchedAt && Date.now() - geofencesFetchedAt < 30000) {
    renderGeofenceLayers();
    return;
  }
  if (geofencesPromise) return geofencesPromise;
  geofencesPromise = (async function () {
    try {
      const response = await api('/geofences');
      const payload = await response.json();
      geofences = payload.geofences || [];
      geofencesFetchedAt = Date.now();
      body.textContent = '';
      geofences.forEach(function (zone) {
        const shape = zone.shape || 'circle';
        const count = (zone.geometry || []).length;
        const geometry = shape === 'circle'
          ? Number(zone.latitude).toFixed(4) + ', ' + Number(zone.longitude).toFixed(4) +
            ' · ' + Number(zone.radius_m) + ' m'
          : count + (shape === 'polygon' ? ' vertici' : ' punti');
        body.appendChild(el('tr', {}, [
          el('td', { text: zone.name }),
          el('td', { text: geofenceShapeLabel(shape) }),
          el('td', { class: 'muted', text: geometry }),
          el('td', { class: 'muted', text: geofenceScheduleText(zone.schedule) }),
          el('td', {}, [el('button', { class: 'tiny danger', text: 'Elimina',
            onclick: function () { deleteGeofence(zone.id); } })])
        ]));
      });
      if (empty) empty.style.display = geofences.length ? 'none' : 'block';
      renderGeofenceLayers();
    } catch (error) {
      toast('Zone: ' + error.message, 'bad');
    } finally {
      geofencesPromise = null;
    }
  })();
  return geofencesPromise;
}

async function createGeofence() {
  const name = document.getElementById('g_name').value.trim();
  const shape = document.getElementById('g_shape').value;
  if (!name) { toast('Nome zona mancante', 'bad'); return; }
  let schedule;
  try { schedule = buildGeofenceSchedule(); }
  catch (error) { toast(error.message, 'bad'); return; }
  const payload = {
    name: name, shape: shape, schedule: schedule,
    timezone: document.getElementById('g_tz').value
  };
  if (shape === 'circle') {
    const latitude = Number(document.getElementById('g_lat').value);
    const longitude = Number(document.getElementById('g_lon').value);
    const radius = Number(document.getElementById('g_radius').value || 500);
    if (!isFinite(latitude) || !isFinite(longitude)) {
      toast('Coordinate non valide', 'bad'); return;
    }
    payload.latitude = latitude;
    payload.longitude = longitude;
    payload.radius_m = radius;
  } else {
    const minimum = shape === 'polygon' ? 3 : 2;
    if (geofenceDraft.length < minimum) {
      toast('Disegna prima almeno ' + minimum + ' punti sulla mappa', 'bad');
      return;
    }
    payload.geometry = geofenceDraft.slice();
  }
  const savedGeometry = geofenceGeometryText();
  try {
    await api('/geofences', { method: 'POST', body: JSON.stringify(payload) });
    toast('Zona creata: coordinate riportate nel form', 'okv');
    clearGeofenceDraft();
    const geometryField = document.getElementById('g_geometry');
    if (geometryField) geometryField.value = savedGeometry;
    document.getElementById('g_name').value = '';
    await loadGeofences(true);
    if (document.getElementById('tab-map').classList.contains('active')) {
      showTab('tab-soc', document.querySelector('[data-tab="tab-soc"]'));
    }
  } catch (error) {
    toast('Zona: ' + error.message, 'bad');
  }
}

async function deleteGeofence(id) {
  const proceed = await askConfirm(
    'Eliminare la zona?',
    'Non verranno piu generati allarmi di ingresso, uscita o attraversamento per questa zona.',
    'Elimina'
  );
  if (!proceed) return;
  try {
    await api('/geofences/' + id, { method: 'DELETE' });
    toast('Zona eliminata', 'okv');
    await loadGeofences(true);
  } catch (error) {
    toast('Zona: ' + error.message, 'bad');
  }
}

async function loadAlertRules() {
  if (!currentUser || (currentUser.role !== 'admin' && currentUser.role !== 'manager')) return;
  try {
    const response = await api('/alert-rules');
    const payload = await response.json();
    const speed = payload.rules.speed || {};
    const theft = payload.rules.theft || {};
    document.getElementById('rule-speed').value = speed.threshold || 90;
    document.getElementById('rule-speed-on').checked = Boolean(speed.enabled);
    document.getElementById('rule-theft').value = theft.threshold || 5;
    document.getElementById('rule-theft-on').checked = Boolean(theft.enabled);
  } catch (error) {
    toast('Regole: ' + error.message, 'bad');
  }
}

async function saveAlertRules() {
  const rules = [
    { kind: 'speed', threshold: Number(document.getElementById('rule-speed').value),
      enabled: document.getElementById('rule-speed-on').checked },
    { kind: 'theft', threshold: Number(document.getElementById('rule-theft').value),
      enabled: document.getElementById('rule-theft-on').checked }
  ];
  try {
    for (const rule of rules) {
      await api('/alert-rules', { method: 'POST', body: JSON.stringify(rule) });
    }
    toast('Regole salvate', 'okv');
    loadAlertRules();
  } catch (error) {
    toast('Regole: ' + error.message, 'bad');
  }
}

async function loadWorkHours() {
  if (!currentUser || (currentUser.role !== 'admin' && currentUser.role !== 'manager')) return;
  try {
    const response = await api('/work-hours');
    const payload = await response.json();
    const hours = payload.work_hours || {};
    document.getElementById('hours-on').checked = Boolean(hours.enabled);
    document.getElementById('hours-tz').value = hours.timezone || 'Europe/Rome';
    const windows = hours.schedule || [];
    const weekdays = windows.find(function (w) { return (w.days || []).indexOf(0) !== -1; });
    const weekend = windows.find(function (w) { return (w.days || []).indexOf(5) !== -1; });
    document.getElementById('hours-weekdays').checked = Boolean(weekdays);
    document.getElementById('hours-weekend').checked = Boolean(weekend);
    if (weekdays) {
      document.getElementById('hours-from').value = weekdays.start;
      document.getElementById('hours-to').value =
        weekdays.end === '24:00' ? '00:00' : weekdays.end;
    }
  } catch (error) {
    toast('Fascia lavorativa: ' + error.message, 'bad');
  }
}

function workHoursSchedule() {
  const weekdays = document.getElementById('hours-weekdays').checked;
  const weekend = document.getElementById('hours-weekend').checked;
  const from = document.getElementById('hours-from').value;
  const to = document.getElementById('hours-to').value;
  if (!weekdays && !weekend) throw new Error('Seleziona almeno un giorno');
  if (!from || !to) throw new Error('Indica ora di inizio e fine');
  const windows = [];
  if (weekdays) windows.push({ days: [0, 1, 2, 3, 4], start: from, end: to });
  if (weekend) windows.push({ days: [5, 6], start: from, end: to });
  return windows;
}

async function saveWorkHours() {
  const enabled = document.getElementById('hours-on').checked;
  let schedule = [];
  if (enabled) {
    try { schedule = workHoursSchedule(); }
    catch (error) { toast(error.message, 'bad'); return; }
  }
  try {
    await api('/work-hours', { method: 'POST', body: JSON.stringify({
      enabled: enabled,
      schedule: schedule,
      timezone: document.getElementById('hours-tz').value
    }) });
    toast('Fascia lavorativa salvata', 'okv');
    loadWorkHours();
  } catch (error) {
    toast('Fascia lavorativa: ' + error.message, 'bad');
  }
}

function fillSafetyDevices() {
  const select = document.getElementById('s_imei');
  if (!select) return;
  const current = select.value;
  select.textContent = '';
  devices.forEach(function (device) {
    const option = document.createElement('option');
    option.value = device.imei;
    option.textContent = vehicleLabel(device) + ' - ' + device.imei;
    select.appendChild(option);
  });
  if (current) select.value = current;
}

let solutionConfig = null;

async function renderVerticalDashboard(openAlerts) {
  const panel = document.getElementById('vertical-panel');
  if (!panel || !solutionConfig || typeof devices === 'undefined') return;
  const total = devices.length;
  const online = devices.filter(function (device) { return device.connected; }).length;
  const moving = devices.filter(function (device) { return device.connected && (device.speed || 0) > 1; }).length;
  const km = devices.reduce(function (sum, device) {
    return sum + (device.odometer_m ? device.odometer_m / 1000 : 0);
  }, 0);
  document.getElementById('v-fleet').textContent = total;
  document.getElementById('v-online').textContent = online;
  document.getElementById('v-moving').textContent = moving;
  document.getElementById('v-util').textContent =
    (total ? Math.round((moving / total) * 100) : 0) + '%';
  document.getElementById('v-km').textContent = Math.round(km).toLocaleString('it-IT');
  const results = await Promise.allSettled([
    Array.isArray(openAlerts) ? Promise.resolve(openAlerts) : fetchOpenAlerts(false),
    fetchOpenMaintenance(false)
  ]);
  if (results[0].status === 'fulfilled') {
    document.getElementById('v-alerts').textContent = results[0].value.length;
  }
  if (results[1].status === 'fulfilled') {
    const due = results[1].value.filter(function (item) {
      return ['due', 'overdue', 'scaduto'].indexOf(item.status) !== -1;
    }).length;
    document.getElementById('v-due').textContent = due;
  }
}

let assignmentDrivers = null;

async function fillAssignmentSelectors() {
  const select = document.getElementById('assign-device');
  if (!select) return;
  if (!devices || !devices.length) return;
  const current = select.value;
  select.innerHTML = '';
  devices.forEach(function (device) {
    const option = document.createElement('option');
    option.value = device.imei;
    option.textContent = vehicleLabel(device) + ' · ' + device.imei;
    select.appendChild(option);
  });
  if (current) select.value = current;
  if (!assignmentDrivers) {
    try {
      const data = await (await api('/drivers')).json();
      assignmentDrivers = data.drivers || [];
    } catch (error) { assignmentDrivers = []; }
  }
  const badgeSelect = document.getElementById('assign-driver');
  if (!badgeSelect) return;
  const selected = badgeSelect.value;
  badgeSelect.innerHTML = '<option value="">Nessun autista</option>';
  assignmentDrivers.forEach(function (driver) {
    const option = document.createElement('option');
    option.value = driver.badge;
    option.textContent = driver.name + ' (' + driver.badge + ')';
    badgeSelect.appendChild(option);
  });
  badgeSelect.value = selected;
  prefillAssignment();
}

function prefillAssignment() {
  const imei = document.getElementById('assign-device').value;
  const device = (devices || []).find(function (item) { return item.imei === imei; });
  if (!device) return;
  document.getElementById('assign-driver').value = device.driver_badge || '';
  document.getElementById('assign-trailer').value = device.trailer_plate || '';
  document.getElementById('assign-trailer-type').value = device.trailer_type || '';
}

async function saveAssignment() {
  const imei = document.getElementById('assign-device').value;
  if (!imei) { toast('Seleziona un mezzo', 'bad'); return; }
  const badge = document.getElementById('assign-driver').value;
  const plate = document.getElementById('assign-trailer').value.trim();
  const kind = document.getElementById('assign-trailer-type').value.trim();
  try {
    await api('/devices/' + encodeURIComponent(imei) + '/driver', {
      method: 'POST', body: JSON.stringify({ badge: badge })
    });
    await api('/devices/' + encodeURIComponent(imei) + '/trailer', {
      method: 'POST', body: JSON.stringify({ plate: plate, type: kind })
    });
    toast('Assegnazione salvata', 'ok');
    await refresh();
  } catch (error) {
    toast('Assegnazione: ' + error.message, 'bad');
  }
}

async function renderHeavyPanel(openAlerts) {
  const panel = document.getElementById('heavy-panel');
  if (!panel) return;
  const show = solutionConfig && solutionConfig.vertical === 'trasporti_pesanti';
  panel.style.display = show ? 'block' : 'none';
  if (!show || typeof devices === 'undefined') return;
  await fillAssignmentSelectors();
  let alerts = [];
  if (Array.isArray(openAlerts)) {
    alerts = openAlerts;
  } else {
    try {
      alerts = await fetchOpenAlerts(false);
    } catch (error) { /* tabella senza conteggi */ }
  }
  const counts = {};
  alerts.forEach(function (alert) {
    const key = String(alert.imei || alert.device_imei || alert.device_id || '');
    counts[key] = (counts[key] || 0) + 1;
  });
  const body = document.getElementById('heavy-body');
  if (!body) return;
  body.innerHTML = '';
  devices.forEach(function (device) {
    const row = document.createElement('tr');
    [vehicleLabel(device),
      device.driver_name
        ? device.driver_name + ' (' + device.driver_badge + ')'
        : (device.driver_badge || '—'),
      device.trailer_plate
        ? device.trailer_plate + (device.trailer_type ? ' · ' + device.trailer_type : '')
        : '—',
      device.connected ? 'Online' : 'Offline',
      device.connected ? Math.round(device.speed || 0) + ' km/h' : '—',
      Math.round((device.odometer_m || 0) / 1000).toLocaleString('it-IT') + ' km',
      counts[String(device.imei)] || 0].forEach(function (value) {
      const cell = document.createElement('td');
      cell.textContent = String(value);
      row.appendChild(cell);
    });
    body.appendChild(row);
  });
}

function mapProviderNote() {
  if (googleMapEnabled) return 'Google Maps · Mappa/Satellite · traffico opzionale';
  if (solutionConfig && solutionConfig.maps === 'swiss') {
    return 'Mappe SwissTopo; tracce e marker sulla mappa';
  }
  return 'Marker GPS animati · ultimo record per tracker';
}

function setMapNote(text) {
  const note = document.getElementById('map-note');
  if (!note) return;
  note.textContent = text;
}

function updateGoogleMapControls() {
  const typeSwitch = document.getElementById('map-type-switch');
  const traffic = document.getElementById('map-traffic');
  const mapButton = document.getElementById('map-type-map');
  const satelliteButton = document.getElementById('map-type-satellite');
  if (typeSwitch) typeSwitch.style.display = googleMapEnabled ? 'inline-flex' : 'none';
  if (traffic) {
    traffic.style.display = googleMapEnabled ? '' : 'none';
    const on = !!(googleTrafficLayer && googleTrafficLayer.getMap());
    traffic.classList.toggle('active', on);
    traffic.setAttribute('aria-pressed', on ? 'true' : 'false');
  }
  if (mapButton) mapButton.classList.toggle('active', googleMapType === 'roadmap');
  if (satelliteButton) satelliteButton.classList.toggle('active', googleMapType === 'satellite');
}

function setGoogleMapType(type) {
  if (!googleMap) return;
  const next = type === 'satellite' ? 'satellite' : 'roadmap';
  if (googleMapType === next) { updateGoogleMapControls(); return; }
  googleMapType = next;
  googleMap.setMapTypeId(googleMapType);
  updateGoogleMapControls();
}

function toggleGoogleTraffic() {
  if (!googleMap || !googleTrafficLayer) return;
  googleTrafficLayer.setMap(googleTrafficLayer.getMap() ? null : googleMap);
  updateGoogleMapControls();
}

function syncGoogleView() {
  if (!googleMap || !map) return;
  const center = map.getCenter();
  if (!googleSyncCenter ||
      Math.abs(googleSyncCenter.lat - center.lat) > 1e-7 ||
      Math.abs(googleSyncCenter.lng - center.lng) > 1e-7) {
    googleMap.setCenter({ lat: center.lat, lng: center.lng });
    googleSyncCenter = { lat: center.lat, lng: center.lng };
  }
  const zoom = Math.round(map.getZoom());
  if (googleSyncZoom !== zoom) {
    googleMap.setZoom(zoom);
    googleSyncZoom = zoom;
  }
}

function scheduleGoogleViewSync() {
  if (googleSyncFrame) return;
  googleSyncFrame = requestAnimationFrame(function () {
    googleSyncFrame = 0;
    syncGoogleView();
  });
}

function enableGoogleBase() {
  if (!map || googleMapEnabled || typeof google === 'undefined' || !google.maps) return;
  const host = document.getElementById('google-map');
  if (!host) return;
  const center = map.getCenter();
  googleMap = new google.maps.Map(host, {
    center: { lat: center.lat, lng: center.lng },
    zoom: Math.round(map.getZoom()),
    mapTypeId: googleMapType,
    disableDefaultUI: true,
    gestureHandling: 'none',
    draggable: false,
    scrollwheel: false,
    disableDoubleClickZoom: true,
    keyboardShortcuts: false,
    clickableIcons: false,
    streetViewControl: false,
    fullscreenControl: false,
    mapTypeControl: false,
    zoomControl: false,
    // Stesso fondo della shell: nessun lampo scuro mentre caricano le tile.
    backgroundColor: document.body.classList.contains('dark') ? '#0B0E14' : '#e8eef8'
  });
  googleTrafficLayer = new google.maps.TrafficLayer();
  googleSyncCenter = null;
  googleSyncZoom = null;
  if (googleMapFailed) {
    // La chiave e' stata rifiutata mentre l'API si inizializzava.
    disableGoogleBase();
    return;
  }
  // Rimossa la tile OSM, Leaflet non ha piu' il limite di zoom del layer:
  // senza questo la base Google resterebbe bloccata a zoom 16.
  map.setMaxZoom(20);
  googleMapEnabled = true;
  document.body.classList.add('maps-google');
  // La base OSM sparisce: restano solo marker, tracce e disegno Leaflet.
  if (baseLayer) { map.removeLayer(baseLayer); baseLayer = null; }
  if (!map._googleSync) {
    map.on('move zoom', scheduleGoogleViewSync);
    // La scheda mappa passa da display:none a visibile: Google non osserva il
    // contenitore, quindi il resize di Leaflet va inoltrato alla mappa.
    map.on('resize', function () {
      if (googleMap) google.maps.event.trigger(googleMap, 'resize');
    });
    map._googleSync = true;
  }
  syncGoogleView();
  updateGoogleMapControls();
  setMapNote(mapProviderNote());
}

function disableGoogleBase() {
  if (googleSyncFrame) { cancelAnimationFrame(googleSyncFrame); googleSyncFrame = 0; }
  googleSyncCenter = null;
  googleSyncZoom = null;
  if (googleTrafficLayer) { googleTrafficLayer.setMap(null); googleTrafficLayer = null; }
  googleMap = null;
  googleMapEnabled = false;
  document.body.classList.remove('maps-google');
  const host = document.getElementById('google-map');
  if (host) host.innerHTML = '';
  updateGoogleMapControls();
  if (map) {
    addBaseLayer();
    // La base OSM si ferma a zoom 16: se Google era piu' vicino, si rientra.
    if (map.getZoom() > map.getMaxZoom()) map.setZoom(map.getMaxZoom());
    map.invalidateSize();
  }
  setMapNote(mapProviderNote());
}

function loadGoogleMaps() {
  if (googleMapsPromise) return googleMapsPromise;
  googleMapsPromise = new Promise(function (resolve, reject) {
    let settled = false;
    const timer = setTimeout(function () {
      if (settled) return;
      settled = true;
      reject(new Error('Google Maps: timeout'));
    }, 6000);
    const done = function () {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      resolve();
    };
    const fail = function () {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      reject(new Error('Google Maps: caricamento fallito'));
    };
    window.__devicehubGoogleReady = done;
    window.gm_authFailure = function () {
      googleMapFailed = true;
      if (googleMapEnabled) disableGoogleBase();
    };
    const script = document.createElement('script');
    script.src = 'https://maps.googleapis.com/maps/api/js?key=' +
      encodeURIComponent(GOOGLE_MAPS_KEY) +
      '&loading=async&language=it&callback=__devicehubGoogleReady';
    script.async = true;
    script.defer = true;
    script.onerror = fail;
    document.head.appendChild(script);
  });
  return googleMapsPromise;
}

function ensureGoogleMap() {
  if (!GOOGLE_MAPS_KEY || googleMapEnabled || googleMapFailed) return;
  if (solutionConfig && solutionConfig.maps === 'swiss') return;
  ensureMap();
  loadGoogleMaps().then(function () {
    if (googleMapFailed || googleMapEnabled || !map) return;
    enableGoogleBase();
  }).catch(function () {
    // Fallback silenzioso: OSM resta la base operativa, senza banner.
    googleMapFailed = true;
    disableGoogleBase();
  });
}

function applySolution(data) {
  solutionConfig = data;
  const details = {};
  (data.vertical_details || []).forEach(function (item) {
    details[item.id] = item;
  });
  const current = details[data.vertical] || {};
  const labels = {};
  const notes = {};
  (data.vertical_details || []).forEach(function (item) {
    labels[item.id] = item.label;
    notes[item.id] = item.note;
  });
  const movingLabels = {
    trasporti_pesanti: 'In movimento', bus: 'In servizio', rifiuti: 'In raccolta',
    corrieri: 'In consegna', noleggio: 'Noleggiati', macchine_operatrici: 'In uso',
    sgombero_neve: 'In intervento', moto_bici: 'In movimento',
    imbarcazioni: 'In navigazione', persone: 'In movimento',
    trasporti: 'In movimento'
  };
  data.vertical_label = labels[data.vertical] || data.vertical;
  updateFleetStatusDot();
  const panel = document.getElementById('vertical-panel');
  if (panel) {
    panel.style.display = 'block';
    document.getElementById('vertical-title').textContent =
      labels[data.vertical] || data.vertical;
    document.getElementById('vertical-note').textContent = notes[data.vertical] || '';
    const box = document.getElementById('vertical-functions');
    if (box) {
      box.innerHTML = '';
      (current.functions || []).forEach(function (fn) {
        const chip = document.createElement('span');
        chip.className = 'chip ' + fn.status;
        chip.textContent = fn.label;
        chip.title = (fn.note || '') + ' (' + fn.status + ')';
        box.appendChild(chip);
      });
    }
  }
  if (map && !googleMapEnabled) addBaseLayer();
  if (GOOGLE_MAPS_KEY && data.maps !== 'swiss') {
    // La chiave abilita la base Google; senza chiave o su errore la dashboard
    // resta su OSM senza mostrare alcun avviso.
    if (document.getElementById('tab-map').classList.contains('active')) {
      ensureGoogleMap();
    }
    setMapNote(mapProviderNote());
  } else {
    if (googleMapEnabled) disableGoogleBase();
    updateGoogleMapControls();
    setMapNote(mapProviderNote());
  }
  const movingLabel = document.getElementById('v-moving-label');
  if (movingLabel) {
    movingLabel.textContent = movingLabels[data.vertical] || 'In uso';
  }
  renderVerticalDashboard();
  renderHeavyPanel();
}

// Indicatore compatto in topbar: solo pallino, il testo (verticale,
// connettività e mezzi online) resta nel tooltip e per gli screen reader.
function fleetLastPing() {
  let latest = null;
  (typeof devices !== 'undefined' ? devices : []).forEach(function (device) {
    if (!device || !device.last_seen) return;
    if (!latest || String(device.last_seen) > String(latest)) latest = device.last_seen;
  });
  if (!latest) return '—';
  const raw = String(latest).replace('T', ' ');
  return raw.length >= 19 ? raw.slice(11, 19) : raw;
}

function updateFleetStatusDot() {
  const dot = document.getElementById('vertical-badge');
  if (!dot) return;
  const config = solutionConfig || {};
  const label = config.vertical_label || config.vertical || 'Flotta';
  const connectivity = config.connectivity ? config.connectivity.toUpperCase() : '';
  const total = typeof devices !== 'undefined' ? devices.length : 0;
  const online = typeof devices !== 'undefined'
    ? devices.filter(function (device) { return device.connected; }).length : 0;
  let state = '';
  if (total && online === total) state = 'ok';
  else if (online > 0) state = 'warn';
  else if (total) state = 'bad';
  dot.className = 'status-indicator' + (state ? ' ' + state : '');
  const labelNode = document.getElementById('fleet-status-text');
  if (labelNode) {
    labelNode.textContent = !total ? 'In attesa'
      : (online === total ? 'Online' : (online > 0 ? online + '/' + total + ' online' : 'Offline'));
  }
  const parts = [label];
  if (connectivity) parts.push(connectivity);
  parts.push(total ? online + '/' + total + ' mezzi online' : 'in attesa di mezzi');
  const text = parts.join(' · ');
  const topbar = document.querySelector('.topbar-left');
  const tcpPort = topbar && topbar.dataset ? topbar.dataset.tcpPort : '';
  const latency = lastApiLatencyMs === null ? '—' : lastApiLatencyMs + ' ms';
  const tooltip = [
    label + (connectivity ? ' · ' + connectivity : ''),
    total ? online + '/' + total + ' mezzi online' : 'in attesa di mezzi',
    'Ultimo ping: ' + fleetLastPing(),
    'Latenza API: ' + latency,
    'Socket TCP: ' + (tcpPort ? tcpPort + ' configurato' : 'non configurato'),
    'Rete: ' + (navigator.onLine ? 'online' : 'offline')
  ].join('\\n');
  dot.setAttribute('aria-label', text);
  dot.style.display = 'inline-block';
  const fleet = document.getElementById('fleet-status');
  if (fleet) {
    fleet.setAttribute('data-tooltip', tooltip);
    fleet.setAttribute('aria-label', text);
  }
}

window.addEventListener('online', function () { updateFleetStatusDot(); });
window.addEventListener('offline', function () { updateFleetStatusDot(); });

let missions = [];
let missionTabEnabled = false;

const MODULE_TABS = {
  esg: 'tab-esg',
  soc: 'tab-soc',
  video: 'tab-video',
  tachigrafo: 'tab-compliance',
  rifornimenti: 'tab-logistics',
  sicurezza: 'tab-safety',
  missioni: 'tab-missions'
};

function setTabVisible(id, visible) {
  const section = document.getElementById(id);
  if (section) {
    section.hidden = !visible;
    section.style.display = visible ? '' : 'none';
  }
  document.querySelectorAll('[data-tab="' + id + '"]').forEach(function (button) {
    button.hidden = !visible;
    button.style.display = visible ? '' : 'none';
  });
}

function setMissionTabEnabled(enabled) {
  missionTabEnabled = !!enabled;
  setTabVisible('tab-missions', missionTabEnabled);
}

function applyModuleVisibility(payload) {
  const isAdmin = payload.role === 'admin';
  const modules = payload.modules || {};
  Object.keys(MODULE_TABS).forEach(function (key) {
    setTabVisible(MODULE_TABS[key], isAdmin || !!modules[key]);
  });
  setTabVisible('tab-system', isAdmin);
  setTabVisible('tab-users', isAdmin);
  setTabVisible('tab-branding', isAdmin || payload.role === 'manager');
  const form = document.getElementById('my-modules-form');
  if (form) {
    form.style.display = (payload.tenant && payload.role !== 'manager') ? '' : 'none';
  }
  const active = document.querySelector('.tab.active');
  const dashSocShortcut = document.getElementById('dash-soc-shortcut');
  if (dashSocShortcut) dashSocShortcut.hidden = tabIsHidden('tab-soc');
  if (active && tabIsHidden(active.id)) {
    showTab('tab-dashboard', document.querySelector('.dock [data-tab="tab-dashboard"]'));
  }
  syncSpatialUi();
}

function openMissionsTab() {
  const button = document.querySelector('.dock [data-tab="tab-missions"]') ||
    document.querySelector('.side-nav [data-tab="tab-missions"]');
  showTab('tab-missions', button);
}

function missionStatusLabel(status) {
  return {
    completed: 'Completata', in_progress: 'In corso', scheduled: 'Programmata',
    active: 'Attiva', cancelled: 'Annullata'
  }[status] || status || '—';
}

function formatMissionTime(value) {
  if (!value) return '—';
  const raw = String(value).replace('T', ' ');
  const match = raw.match(/(\\d{2}:\\d{2})/);
  return match ? match[1] : raw;
}

function fillMissionDevices() {
  const select = document.getElementById('mission-imei');
  if (!select) return;
  const current = select.value;
  select.innerHTML = '';
  devices.forEach(function (device) {
    const option = document.createElement('option');
    option.value = device.imei;
    option.textContent = vehicleLabel(device) + ' · ' + device.imei;
    select.appendChild(option);
  });
  if (current && devices.some(function (d) { return d.imei === current; })) {
    select.value = current;
  }
}

function missionGeofenceSelect() {
  const select = el('select', {
    class: 'mission-stop-geofence', 'aria-label': 'Geofence della tappa'
  });
  select.appendChild(el('option', { value: '', text: 'Coordinate manuali' }));
  geofences.forEach(function (zone) {
    select.appendChild(el('option', { value: String(zone.id), text: zone.name }));
  });
  return select;
}

function addMissionStopRow(stop) {
  const box = document.getElementById('mission-stops');
  if (!box) return;
  const row = el('div', { class: 'mission-stop-row' });
  const name = el('input', {
    class: 'mission-stop-name', placeholder: 'Nome tappa', 'aria-label': 'Nome tappa'
  });
  const geofence = missionGeofenceSelect();
  const lat = el('input', {
    class: 'mission-stop-lat', placeholder: 'Latitudine',
    'aria-label': 'Latitudine tappa', inputmode: 'decimal'
  });
  const lon = el('input', {
    class: 'mission-stop-lon', placeholder: 'Longitudine',
    'aria-label': 'Longitudine tappa', inputmode: 'decimal'
  });
  const planned = el('input', {
    class: 'mission-stop-planned', type: 'datetime-local',
    'aria-label': 'Orario previsto tappa'
  });
  const remove = el('button', {
    type: 'button', class: 'mission-stop-remove danger', text: 'Rimuovi'
  });
  remove.addEventListener('click', function () { row.remove(); });
  geofence.addEventListener('change', function () {
    const manual = !geofence.value;
    lat.disabled = !manual;
    lon.disabled = !manual;
  });
  if (stop) {
    name.value = stop.name || '';
    if (stop.geofence_id) geofence.value = String(stop.geofence_id);
    if (stop.latitude !== null && stop.latitude !== undefined) lat.value = stop.latitude;
    if (stop.longitude !== null && stop.longitude !== undefined) lon.value = stop.longitude;
    if (stop.planned_at) planned.value = String(stop.planned_at).slice(0, 16);
  }
  const manual = !geofence.value;
  lat.disabled = !manual;
  lon.disabled = !manual;
  row.appendChild(name);
  row.appendChild(geofence);
  row.appendChild(lat);
  row.appendChild(lon);
  row.appendChild(planned);
  row.appendChild(remove);
  box.appendChild(row);
}

async function createMission() {
  const imei = document.getElementById('mission-imei').value;
  const name = document.getElementById('mission-name').value.trim();
  if (!imei) { toast('Scegli un mezzo', 'bad'); return; }
  if (!name) { toast('Nome missione mancante', 'bad'); return; }
  const rows = Array.from(document.querySelectorAll('#mission-stops .mission-stop-row'));
  if (!rows.length) { toast('Aggiungi almeno una tappa', 'bad'); return; }
  const stops = [];
  for (let i = 0; i < rows.length; i += 1) {
    const row = rows[i];
    const stopName = row.querySelector('.mission-stop-name').value.trim();
    if (!stopName) { toast('Nome tappa mancante', 'bad'); return; }
    const geofenceId = row.querySelector('.mission-stop-geofence').value;
    const stop = { name: stopName };
    if (geofenceId) {
      stop.geofence_id = Number(geofenceId);
    } else {
      const lat = Number(row.querySelector('.mission-stop-lat').value);
      const lon = Number(row.querySelector('.mission-stop-lon').value);
      if (!isFinite(lat) || !isFinite(lon)) {
        toast('Coordinate tappa non valide', 'bad'); return;
      }
      stop.latitude = lat;
      stop.longitude = lon;
    }
    const planned = row.querySelector('.mission-stop-planned').value;
    if (planned) stop.planned_at = planned;
    stops.push(stop);
  }
  try {
    await api('/missions', {
      method: 'POST',
      body: JSON.stringify({
        imei: imei, name: name, stops: stops,
        planned_start: document.getElementById('mission-start').value || null,
        notes: document.getElementById('mission-notes').value.trim() || null
      })
    });
    toast('Missione creata', 'okv');
    document.getElementById('mission-name').value = '';
    document.getElementById('mission-start').value = '';
    document.getElementById('mission-notes').value = '';
    document.getElementById('mission-stops').innerHTML = '';
    addMissionStopRow();
    loadMissions();
    refresh();
  } catch (error) {
    toast('Missione: ' + error.message, 'bad');
  }
}

function renderMissions() {
  const list = document.getElementById('missions-list');
  const empty = document.getElementById('missions-empty');
  if (!list) return;
  list.innerHTML = '';
  if (!missions.length) {
    if (empty) empty.style.display = 'block';
    return;
  }
  if (empty) empty.style.display = 'none';
  missions.forEach(function (mission) {
    const card = el('div', { class: 'mission-card' });
    const head = el('div', { class: 'mission-card-head' });
    const ident = el('div', {});
    ident.appendChild(el('strong', { text: mission.name }));
    const progress = mission.current_seq
      ? 'Tappa ' + mission.current_seq + '/' + mission.total_stops
      : mission.completed_stops + '/' + mission.total_stops + ' completate';
    ident.appendChild(el('div', {
      class: 'mission-card-meta',
      text: (mission.vehicle_label || mission.imei) + ' · ' + progress
    }));
    head.appendChild(ident);
    const actions = el('div', { class: 'row' });
    actions.appendChild(el('span', {
      class: 'mission-badge ' + mission.status,
      text: missionStatusLabel(mission.status)
    }));
    const del = el('button', { type: 'button', class: 'tiny danger', text: 'Elimina' });
    del.addEventListener('click', function () { deleteMission(mission.id); });
    actions.appendChild(del);
    head.appendChild(actions);
    card.appendChild(head);
    const timeline = el('ol', { class: 'mission-timeline' });
    (mission.stops || []).forEach(function (stop) {
      const item = el('li', { class: 'mission-stop' });
      item.appendChild(el('span', { class: 'mission-stop-dot ' + stop.status }));
      const body = el('div', { class: 'mission-stop-body' });
      body.appendChild(el('strong', { text: stop.seq + '. ' + stop.name }));
      const parts = [];
      if (stop.planned_at) parts.push('prevista ' + formatMissionTime(stop.planned_at));
      if (stop.arrived_at) parts.push('arrivo ' + formatMissionTime(stop.arrived_at));
      if (stop.departed_at) parts.push('partenza ' + formatMissionTime(stop.departed_at));
      if (stop.geofence_name) parts.push(stop.geofence_name);
      body.appendChild(el('small', {
        text: parts.length ? parts.join(' · ') : 'orario non indicato'
      }));
      item.appendChild(body);
      const stopActions = el('div', { class: 'mission-stop-actions' });
      [['completed', 'Completa'], ['in_progress', 'In corso'], ['scheduled', 'Programma']]
        .forEach(function (pair) {
          const btn = el('button', { type: 'button', text: pair[1] });
          if (stop.status_override === pair[0]) btn.classList.add('active');
          btn.addEventListener('click', function () {
            overrideMissionStop(mission.id, stop.id, pair[0]);
          });
          stopActions.appendChild(btn);
        });
      if (stop.status_override) {
        const auto = el('button', { type: 'button', text: 'Auto' });
        auto.addEventListener('click', function () {
          overrideMissionStop(mission.id, stop.id, null);
        });
        stopActions.appendChild(auto);
      }
      item.appendChild(stopActions);
      timeline.appendChild(item);
    });
    card.appendChild(timeline);
    list.appendChild(card);
  });
}

async function overrideMissionStop(missionId, stopId, status) {
  try {
    await api('/missions/' + missionId + '/stops/' + stopId, {
      method: 'PATCH', body: JSON.stringify({ status_override: status })
    });
    toast('Stato tappa aggiornato', 'okv');
    loadMissions();
    refresh();
  } catch (error) {
    toast('Tappa: ' + error.message, 'bad');
  }
}

async function deleteMission(missionId) {
  const ok = await askConfirm(
    'Eliminare la missione?',
    'La timeline e le tappe collegate vengono rimosse.',
    'Elimina'
  );
  if (!ok) return;
  try {
    await api('/missions/' + missionId, { method: 'DELETE' });
    toast('Missione eliminata', 'okv');
    loadMissions();
    refresh();
  } catch (error) {
    toast('Missione: ' + error.message, 'bad');
  }
}

async function loadMissions() {
  const content = document.getElementById('missions-content');
  try {
    const payload = await (await api('/missions')).json();
    missions = payload.missions || [];
    try {
      const zones = await (await api('/geofences')).json();
      geofences = zones.geofences || [];
    } catch (error) { /* il form usa le coordinate manuali */ }
    if (content) content.style.display = '';
    fillMissionDevices();
    const box = document.getElementById('mission-stops');
    if (box && !box.children.length) addMissionStopRow();
    renderMissions();
  } catch (error) {
    if (error.status === 403) {
      if (currentUser && currentUser.role !== 'admin') {
        setTabVisible('tab-missions', false);
        const active = document.querySelector('.tab.active');
        if (active && active.id === 'tab-missions') {
          showTab('tab-dashboard', document.querySelector('.dock [data-tab="tab-dashboard"]'));
        }
      }
      return;
    }
    toast('Missioni: ' + error.message, 'bad');
  }
}

async function loadMyModules() {
  try {
    const payload = await (await api('/my/modules')).json();
    applyModuleVisibility(payload);
    const labels = payload.labels || {};
    const keys = payload.module_keys || [];
    const nameOf = function (key) { return labels[key] || key; };
    const profile = payload.profile || {};
    const contract = document.getElementById('my-contract');
    if (contract) {
      const verticalLabel = payload.vertical_label;
      const packageLabel = payload.package_label;
      contract.textContent = (verticalLabel || packageLabel)
        ? 'Contratto · Verticale: ' + (verticalLabel || 'non configurato') +
          ' · Pacchetto: ' + (packageLabel || 'non configurato')
        : 'Contratto: verticale e pacchetto non ancora configurati.';
    }
    const vehicleLine = document.getElementById('my-vehicle-types');
    if (vehicleLine) {
      const kinds = payload.vehicle_type_labels || [];
      vehicleLine.textContent = 'Mezzi posseduti: '
        + (kinds.length ? kinds.join(', ') : 'non indicati') + '.';
    }
    const active = keys.filter(function (key) { return payload.modules[key]; });
    const inactive = keys.filter(function (key) { return !payload.modules[key]; });
    const parts = [];
    parts.push(active.length
      ? 'Attivi: ' + active.map(nameOf).join(', ') + '.'
      : 'Nessun modulo opzionale attivo.');
    if (inactive.length) {
      parts.push('Da attivare: ' + inactive.map(nameOf).join(', ') + '.');
    }
    if (!payload.tenant) {
      parts.push('I moduli valgono per il cliente associato all utente.');
    }
    document.getElementById('my-modules-status').textContent = parts.join(' ');
    document.getElementById('my-modules-form').style.display =
      (payload.tenant && payload.role !== 'manager') ? '' : 'none';
    keys.forEach(function (key) {
      const box = document.getElementById('req-' + key);
      if (!box) return;
      const enabled = !!payload.modules[key];
      box.checked = false;
      box.disabled = enabled;
      const label = box.closest('label');
      if (label) label.style.opacity = enabled ? '.45' : '';
    });
    renderMyModuleRequests(payload.requests || []);
  } catch (error) {
    toast('Moduli: ' + error.message, 'bad');
  }
}

function renderMyModuleRequests(requests) {
  const body = document.getElementById('my-module-requests');
  if (!body) return;
  body.textContent = '';
  if (!requests.length) {
    body.appendChild(el('tr', {}, [el('td', {
      colspan: '4', class: 'muted', text: 'Nessuna richiesta inviata.'
    })]));
    return;
  }
  requests.forEach(function (request) {
    body.appendChild(el('tr', {}, [
      el('td', { text: (request.modules || []).join(', ') || '\u2014' }),
      el('td', { text: request.notes || '\u2014' }),
      el('td', {}, [el('span', { class: 'badge warn', text: request.status })]),
      el('td', { class: 'muted', text: String(request.created_at || '').replace('T', ' ') })
    ]));
  });
}

async function requestModules() {
  if (currentUser && currentUser.role === 'manager') {
    toast('I moduli sono gestiti dall amministratore', 'bad');
    return;
  }
  const modules = [];
  ['tachigrafo', 'esg', 'soc', 'video', 'rifornimenti', 'sicurezza', 'missioni']
    .forEach(function (key) {
    const box = document.getElementById('req-' + key);
    if (box && box.checked && !box.disabled) modules.push(key);
  });
  if (!modules.length) {
    toast('Scegli almeno un modulo da richiedere', 'bad');
    return;
  }
  const notes = document.getElementById('req-notes').value.trim();
  try {
    await api('/my/modules/request', {
      method: 'POST', body: JSON.stringify({ modules: modules, notes: notes || null })
    });
    document.getElementById('req-notes').value = '';
    toast("Richiesta inviata: attende l'approvazione", 'okv');
    loadMyModules();
  } catch (error) {
    toast('Richiesta moduli: ' + error.message,
          error.status === 409 ? '' : 'bad');
    if (error.status === 409) loadMyModules();
  }
}

async function loadSolution(force) {
  // La configurazione verticale cambia raramente: si riusa per 30 secondi
  // evitando una GET a ogni passaggio sulla scheda Soluzioni.
  if (!force && solutionConfig && Date.now() - solutionLoadedAt < 30000) {
    return solutionConfig;
  }
  if (solutionPromise) return solutionPromise;
  solutionPromise = (async function () {
    try {
      const data = await (await api('/solutions')).json();
      const select = document.getElementById('sol-vertical');
      if (select && data.vertical_details) {
        select.innerHTML = '';
        data.vertical_details.forEach(function (item) {
          const option = document.createElement('option');
          option.value = item.id;
          option.textContent = item.label;
          select.appendChild(option);
        });
      }
      applySolution(data);
      solutionLoadedAt = Date.now();
      document.getElementById('sol-vertical').value = data.vertical;
      document.getElementById('sol-connectivity').value = data.connectivity;
      document.getElementById('sol-maps').value = data.maps;
      const current = (data.vertical_details || []).find(function (item) {
        return item.id === data.vertical;
      });
      document.getElementById('sol-status').textContent = [
        'Verticale: ' + (current ? current.label : data.vertical),
        'Funzioni: verde attivo, arancio parziale, blu hardware, grigio da sviluppare.',
        '',
        'Attivi nel software: localizzazione e storico, geofence e allarmi,',
        'report PDF/ESG archiviabili, blocco motore, manutenzione, carburante,',
        'anti-jammer, stile di guida e identificazione autista.',
        '',
        'Da abilitare con hardware/servizio: tachigrafo digitale, dashcam,',
        'sensori aggiuntivi, SIM 4G e copertura Svizzera.',
        '',
        'La verticale selezionata non cambia i dati raccolti: imposta il',
        'riferimento di pacchetto per demo e configurazione.'
      ].join(String.fromCharCode(10));
      return data;
    } catch (error) {
      toast('Soluzioni: ' + error.message, 'bad');
      return null;
    } finally {
      solutionPromise = null;
    }
  })();
  return solutionPromise;
}

async function saveSolution() {
  try {
    await api('/solutions', {
      method: 'POST',
      body: JSON.stringify({
        vertical: document.getElementById('sol-vertical').value,
        connectivity: document.getElementById('sol-connectivity').value,
        maps: document.getElementById('sol-maps').value
      })
    });
    toast('Pacchetto salvato', 'okv');
    loadSolution(true);
  } catch (error) {
    if (error.status === 401) return;
    toast('Pacchetto: ' + error.message, 'bad');
  }
}

async function loadDriving() {
  const body = document.getElementById('driving-body');
  if (!body) return;
  if (currentUser && currentUser.role === 'admin') {
    const select = document.getElementById('driver-tenant');
    select.style.display = '';
    if (!select.options.length) {
      try {
        const tenants = await (await api('/tenants')).json();
        tenants.tenants.forEach(function (tenant) {
          const option = document.createElement('option');
          option.value = tenant.id;
          option.textContent = tenant.name;
          select.appendChild(option);
        });
      } catch (error) { /* la lista autisti resta utilizzabile */ }
    }
  }
  try {
    const data = await (await api('/driving?hours=24')).json();
    document.getElementById('driving-events').textContent = data.count;
    document.getElementById('driving-accel').textContent = data.accel;
    document.getElementById('driving-brake').textContent = data.brake;
    document.getElementById('driving-score').textContent =
      data.drivers.length ? data.drivers[0].score : '—';
    body.textContent = '';
    data.events.forEach(function (event) {
      const tr = document.createElement('tr');
      const values = [
        new Date(event.ts_ms).toLocaleString('it-IT'),
        event.plate || event.imei,
        event.driver || '—',
        event.kind === 'HARSH_BRAKE' ? 'Frenata' : 'Accelerazione',
        event.speed_before + ' → ' + event.speed_after + ' km/h'
      ];
      values.forEach(function (value) {
        const cell = document.createElement('td');
        cell.textContent = value;
        tr.appendChild(cell);
      });
      body.appendChild(tr);
    });
    document.getElementById('driving-empty').style.display =
      data.events.length ? 'none' : 'block';
    document.getElementById('driving-drivers').textContent = data.drivers.length
      ? data.drivers.map(function (driver) {
          return driver.name + ' (' + driver.events + ' eventi, punteggio ' +
            driver.score + ')';
        }).join(' · ')
      : 'Nessun autista identificato: aggiungi un badge o configura ID IO.';
  } catch (error) {
    toast('Guida: ' + error.message, 'bad');
  }
}

async function addDriver() {
  const name = document.getElementById('driver-name').value.trim();
  const badge = document.getElementById('driver-badge').value.trim();
  const tenantSelect = document.getElementById('driver-tenant');
  const tenantId = tenantSelect.value ? Number(tenantSelect.value) : null;
  try {
    await api('/drivers', {
      method: 'POST',
      body: JSON.stringify({ name: name, badge: badge, tenant_id: tenantId })
    });
    toast('Autista salvato', 'okv');
    loadDriving();
  } catch (error) {
    toast('Autista: ' + error.message, 'bad');
  }
}

async function loadSafety() {
  fillSafetyDevices();
  const body = document.getElementById('safety-body');
  const empty = document.getElementById('safety-empty');
  if (!body) return;
  try {
    const response = await api('/safety/checks');
    const payload = await response.json();
    body.textContent = '';
    payload.checks.forEach(function (check) {
      body.appendChild(el('tr', {}, [
        el('td', { class: 'muted', text: String(check.checked_at || '').replace('T', ' ') }),
        el('td', { text: check.plate || check.imei }),
        el('td', { text: check.kind }),
        el('td', {}, [el('span', {
          class: 'badge ' + (check.compliant ? 'on' : 'off'),
          text: check.compliant ? 'conforme' : 'non conforme' })]),
        el('td', { class: 'muted', text: check.note || '\u2014' }),
        el('td', { class: 'muted', text: check.checked_by || '' })
      ]));
    });
    document.getElementById('safety-total').textContent = payload.summary.total;
    document.getElementById('safety-ok').textContent = payload.summary.compliant;
    document.getElementById('safety-bad').textContent = payload.summary.non_compliant;
    if (empty) empty.style.display = payload.checks.length ? 'none' : 'block';
  } catch (error) {
    toast('Sicurezza: ' + error.message, 'bad');
  }
}

async function createSafetyCheck() {
  const imei = document.getElementById('s_imei').value;
  if (!imei) { toast('Nessun mezzo selezionato', 'bad'); return; }
  const note = document.getElementById('s_note').value.trim();
  try {
    await api('/safety/checks', { method: 'POST', body: JSON.stringify({
      imei: imei,
      kind: document.getElementById('s_kind').value,
      compliant: document.getElementById('s_compliant').checked,
      note: note || null }) });
    toast('Controllo registrato', 'okv');
    document.getElementById('s_note').value = '';
    loadSafety();
  } catch (error) {
    toast('Sicurezza: ' + error.message, 'bad');
  }
}

function fillActivityDevices() {
  const select = document.getElementById('activity-imei');
  if (!select) return;
  const current = select.value;
  select.textContent = '';
  devices.forEach(function (device) {
    const option = document.createElement('option');
    option.value = device.imei;
    option.textContent = vehicleLabel(device) + ' - ' + device.imei;
    select.appendChild(option);
  });
  if (current) select.value = current;
}

function formatStamp(ms) {
  if (!ms) return '\u2014';
  return new Date(ms).toLocaleString('it-IT');
}

async function loadActivity() {
  const select = document.getElementById('activity-imei');
  if (!select) return;
  fillActivityDevices();
  const imei = select.value;
  const hours = Number(document.getElementById('activity-hours').value || 24);
  if (!imei) { toast('Nessun mezzo disponibile', 'bad'); return; }
  const body = document.getElementById('activity-body');
  const empty = document.getElementById('activity-empty');
  try {
    const response = await api('/activity/' + encodeURIComponent(imei) + '?hours=' + hours);
    const payload = await response.json();
    body.textContent = '';
    payload.trips.forEach(function (trip) {
      body.appendChild(el('tr', {}, [
        el('td', { text: 'tragitto' }),
        el('td', { class: 'muted', text: formatStamp(trip.start_ms) }),
        el('td', { class: 'muted', text: formatStamp(trip.end_ms) }),
        el('td', { text: fmt(trip.duration_min, 0) + ' min' }),
        el('td', { text: fmt((trip.distance_m || 0) / 1000, 1) + ' km' }),
        el('td', { text: fmt(trip.max_speed, 0) + ' km/h' })
      ]));
    });
    payload.stops.forEach(function (stop) {
      body.appendChild(el('tr', {}, [
        el('td', { text: 'sosta' }),
        el('td', { class: 'muted', text: formatStamp(stop.start_ms) }),
        el('td', { class: 'muted', text: formatStamp(stop.end_ms) }),
        el('td', { text: fmt(stop.duration_min, 0) + ' min' }),
        el('td', { class: 'muted', text: '\u2014' }),
        el('td', { class: 'muted', text: '\u2014' })
      ]));
    });
    document.getElementById('activity-trips').textContent = payload.counts.trips;
    document.getElementById('activity-stops').textContent = payload.counts.stops;
    if (empty) empty.style.display = body.children.length ? 'none' : 'block';
  } catch (error) {
    toast('Attivita: ' + error.message, 'bad');
  }
}

async function loadFuel() {
  const monthInput = document.getElementById('fuel-month');
  const body = document.getElementById('fuel-body');
  if (!body) return;
  if (monthInput && !monthInput.value) {
    const now = new Date();
    monthInput.value = now.getFullYear() + '-' + String(now.getMonth() + 1).padStart(2, '0');
  }
  const suffix = monthInput && monthInput.value ? '?month=' + monthInput.value : '';
  try {
    const response = await api('/fuel/report' + suffix);
    const payload = await response.json();
    body.textContent = '';
    payload.items.forEach(function (item) {
      body.appendChild(el('tr', {}, [
        el('td', { text: item.plate || item.imei }),
        el('td', { text: fmt(item.km, 1) }),
        el('td', { class: 'muted', text: fmt(item.consumption_l_per_100km, 1) + ' L/100' }),
        el('td', { text: fmt(item.liters, 1) }),
        el('td', { text: '\u20ac ' + fmt(item.cost_eur, 2) }),
        el('td', { text: fmt(item.idle_hours, 1) }),
        el('td', { class: item.theft_suspected ? 'badge off' : 'muted',
          text: item.fuel_drop_liters ? fmt(item.fuel_drop_liters, 1) + ' L' : '\u2014' })
      ]));
    });
    document.getElementById('fuel-km').textContent = fmt(payload.totals.km, 1);
    document.getElementById('fuel-liters').textContent = fmt(payload.totals.liters, 1);
    document.getElementById('fuel-cost').textContent = '\u20ac ' + fmt(payload.totals.cost_eur, 2);
    document.getElementById('fuel-drops').textContent = fmt(payload.totals.fuel_drop_liters, 1) + ' L';
  } catch (error) {
    toast('Carburante: ' + error.message, 'bad');
  }
}

function geofenceFromMap() {
  ensureMap();
  const center = map.getCenter();
  document.getElementById('g_lat').value = center.lat.toFixed(6);
  document.getElementById('g_lon').value = center.lng.toFixed(6);
  toast('Coordinate prese dal centro mappa', 'okv');
}

function fillMaintenanceDevices() {
  const select = document.getElementById('m_imei');
  if (!select) return;
  const current = select.value;
  select.textContent = '';
  devices.forEach(function (device) {
    const option = document.createElement('option');
    option.value = device.imei;
    option.textContent = vehicleLabel(device) + ' - ' + device.imei;
    select.appendChild(option);
  });
  if (current) select.value = current;
}

function maintenanceState(item) {
  if (item.completed_at) return { cls: 'off', text: 'completato' };
  if (item.status === 'overdue') return { cls: 'bad', text: 'scaduto' };
  if (item.due_date) {
    const due = new Date(item.due_date + 'T00:00:00');
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const days = Math.round((due - today) / 86400000);
    if (days >= 0 && days <= 30) {
      return { cls: 'warn', text: days === 0 ? 'scade oggi' : 'tra ' + days + ' g' };
    }
  }
  if (item.due_odometer_km && item.odometer_km !== null &&
      item.odometer_km !== undefined) {
    const left = item.due_odometer_km - item.odometer_km;
    if (left > 0 && left <= 1000) {
      return { cls: 'warn', text: 'tra ' + Math.round(left) + ' km' };
    }
  }
  return { cls: 'on', text: 'pianificato' };
}

async function loadMaintenance() {
  const body = document.getElementById('maint-body');
  const empty = document.getElementById('maint-empty');
  if (!body) return;
  fillMaintenanceDevices();
  try {
    const response = await api('/maintenance?open_only=false');
    const payload = await response.json();
    body.textContent = '';
    payload.items.forEach(function (item) {
      const state = maintenanceState(item);
      const cells = [
        el('td', { text: item.plate || item.imei }),
        el('td', { text: item.kind }),
        el('td', { class: 'muted', text: item.due_date || '\u2014' }),
        el('td', { class: 'muted', text: item.due_odometer_km ? String(item.due_odometer_km) + ' km' : '\u2014' }),
        el('td', { class: 'muted', text: item.note || '' }),
        el('td', { class: 'muted', text: [
          item.repeat_km ? 'ogni ' + item.repeat_km + ' km' : '',
          item.repeat_months ? 'ogni ' + item.repeat_months + ' mesi' : ''
        ].filter(Boolean).join(' · ') || '\u2014' }),
        el('td', {}, [el('span', { class: 'badge ' + state.cls, text: state.text })])
      ];
      if (!item.completed_at) {
        cells.push(el('td', {}, [el('button', { class: 'tiny ok', text: 'Completa',
          onclick: function () { completeMaintenance(item.id); } })]));
      } else {
        cells.push(el('td', { class: 'muted', text: item.completed_by || '' }));
      }
      body.appendChild(el('tr', {}, cells));
    });
    if (empty) empty.style.display = payload.items.length ? 'none' : 'block';
  } catch (error) {
    toast('Manutenzione: ' + error.message, 'bad');
  }
}

async function createMaintenance() {
  const imei = document.getElementById('m_imei').value;
  const kind = document.getElementById('m_kind').value;
  const dueDate = document.getElementById('m_due_date').value;
  const dueKm = document.getElementById('m_due_km').value;
  const note = document.getElementById('m_note').value.trim();
  const repeatKm = document.getElementById('m_repeat_km').value;
  const repeatMonths = document.getElementById('m_repeat_months').value;
  if (!imei) { toast('Nessun mezzo selezionato', 'bad'); return; }
  if (!dueDate && !dueKm) {
    toast('Indica una data o un chilometraggio', 'bad'); return;
  }
  try {
    await api('/maintenance', { method: 'POST', body: JSON.stringify({
      imei: imei, kind: kind, due_date: dueDate || null,
      due_odometer_km: dueKm ? Number(dueKm) : null, note: note || null,
      repeat_km: repeatKm ? Number(repeatKm) : null,
      repeat_months: repeatMonths ? Number(repeatMonths) : null }) });
    toast('Intervento pianificato', 'okv');
    document.getElementById('m_note').value = '';
    document.getElementById('m_due_km').value = '';
    document.getElementById('m_due_date').value = '';
    document.getElementById('m_repeat_km').value = '';
    document.getElementById('m_repeat_months').value = '';
    loadMaintenance();
  } catch (error) {
    toast('Manutenzione: ' + error.message, 'bad');
  }
}

async function completeMaintenance(id) {
  const proceed = await askConfirm(
    'Segnare completato?',
    "L'intervento resta nello storico con data e operatore.",
    'Completa'
  );
  if (!proceed) return;
  try {
    await api('/maintenance/' + id + '/complete', { method: 'POST' });
    toast('Intervento completato', 'okv');
    loadMaintenance();
  } catch (error) {
    toast('Manutenzione: ' + error.message, 'bad');
  }
}

function fillLinkSnapshots(snapshots) {
  const select = document.getElementById('link-snapshot');
  if (!select) return;
  const current = select.value;
  select.textContent = '';
  snapshots.forEach(function (snap) {
    const option = document.createElement('option');
    option.value = String(snap.id);
    option.textContent = snap.period + ' (id ' + snap.id + ')';
    select.appendChild(option);
  });
  if (current) select.value = current;
}

function selectedLinkSnapshot() {
  const select = document.getElementById('link-snapshot');
  return select && select.value ? Number(select.value) : null;
}

async function loadLinks() {
  const id = selectedLinkSnapshot();
  const body = document.getElementById('link-body');
  if (!body) return;
  body.textContent = '';
  if (!id) return;
  try {
    const response = await api('/esg/snapshots/' + id + '/links');
    const payload = await response.json();
    payload.links.forEach(function (link) {
      const state = link.revoked ? 'revocato' : (link.expired ? 'scaduto' : 'attivo');
      const badgeClass = link.revoked || link.expired ? 'off' : 'on';
      body.appendChild(el('tr', {}, [
        el('td', { class: 'muted', text: String(link.created_at || '').replace('T', ' ') }),
        el('td', { class: 'muted', text: String(link.expires_at || '').replace('T', ' ') }),
        el('td', { text: link.created_by || '\u2014' }),
        el('td', { text: String(link.used_count || 0) + ' / ' + String(link.max_uses || 0) }),
        el('td', {}, [el('span', { class: 'badge ' + badgeClass, text: state })]),
        el('td', {}, [el('button', { class: 'tiny', text: 'Revoca',
          onclick: function () { revokeLink(id, link.token_hash); } })])
      ]));
    });
    if (!payload.links.length) {
      body.appendChild(el('tr', {}, [el('td', { colspan: '6', class: 'muted',
        text: 'Nessun link per questo snapshot.' })]));
    }
  } catch (error) {
    toast('Link: ' + error.message, 'bad');
  }
}

async function revokeLink(id, tokenHash) {
  const proceed = await askConfirm(
    'Revocare il link?',
    'Chi lo ha ricevuto non potra piu aprire il report.',
    'Revoca'
  );
  if (!proceed) return;
  try {
    await api('/esg/snapshots/' + id + '/link/revoke?token_hash=' +
              encodeURIComponent(tokenHash), { method: 'POST' });
    toast('Link revocato', 'okv');
    loadLinks();
  } catch (error) {
    toast('Revoca: ' + error.message, 'bad');
  }
}

async function createLinkForSelected() {
  const id = selectedLinkSnapshot();
  if (!id) { toast('Nessuno snapshot selezionato', 'bad'); return; }
  const hours = Number(document.getElementById('link-hours').value || 72);
  const maxUses = Number(document.getElementById('link-max').value || 25);
  if (!hours || hours < 1 || hours > 720) {
    toast('Ore non valide: usare un numero tra 1 e 720', 'bad');
    return;
  }
  if (!maxUses || maxUses < 1 || maxUses > 1000) {
    toast('Aperture non valide: usare un numero tra 1 e 1000', 'bad');
    return;
  }
  try {
    const response = await api('/esg/snapshots/' + id + '/link?hours=' + hours +
                               '&max_uses=' + maxUses, { method: 'POST' });
    const data = await response.json();
    try {
      await navigator.clipboard.writeText(data.url);
      toast('Link copiato, scade il ' + String(data.expires_at).replace('T', ' '), 'okv');
    } catch (error) {
      toast('Link: ' + data.url);
    }
    loadLinks();
  } catch (error) {
    toast('Link: ' + error.message, 'bad');
  }
}

async function createReportLink(id) {
  const hours = await askText(
    'Link per il cliente',
    'Ore di validita del link (1-720). Chi lo apre non deve fare accesso.',
    '72',
    'Crea'
  );
  if (hours === null) return;
  const value = parseInt(hours, 10);
  if (!value || value < 1 || value > 720) {
    toast('Ore non valide: usare un numero tra 1 e 720', 'bad');
    return;
  }
  try {
    const response = await api('/esg/snapshots/' + id + '/link?hours=' + value,
                               { method: 'POST' });
    const data = await response.json();
    try {
      await navigator.clipboard.writeText(data.url);
      toast('Link copiato, scade il ' + String(data.expires_at).replace('T', ' '), 'okv');
    } catch (error) {
      toast('Link (scade ' + String(data.expires_at).replace('T', ' ') + '): ' + data.url);
    }
  } catch (error) {
    toast('Link: ' + error.message, 'bad');
  }
}

async function sendReport(id) {
  const proceed = await askConfirm(
    'Inviare il report al cliente?',
    'Il report va ai destinatari configurati (DEVICEHUB_REPORT_TO). Il collegamento richiede un accesso alla piattaforma.',
    'Invia'
  );
  if (!proceed) return;
  try {
    const response = await api('/esg/snapshots/' + id + '/send', { method: 'POST' });
    const data = await response.json();
    toast('Report inviato a ' + data.recipients.join(', '), 'okv');
  } catch (error) {
    toast('Invio: ' + error.message, 'bad');
  }
}

async function loadAdminActions() {
  try {
    const response = await api('/audit/admin?limit=100');
    const payload = await response.json();
    const body = document.getElementById('admin-audit-body');
    body.textContent = '';
    payload.actions.forEach(function (item) {
      body.appendChild(el('tr', {}, [
        el('td', { class: 'muted', text: String(item.created_at || '').replace('T', ' ') }),
        el('td', { text: item.actor || '\\u2014' }),
        el('td', { text: item.action }),
        el('td', { text: item.target || '\\u2014' }),
        el('td', { class: 'muted', text: item.detail || '' })
      ]));
    });
  } catch (error) {
    toast('Audit: ' + error.message, 'bad');
  }
}

async function loadUpdates() {
  const applyButton = document.getElementById('update-apply');
  if (applyButton) applyButton.style.display = 'none';
  try {
    const data = await (await api('/updates')).json();
    currentUpdate = data;
    document.getElementById('update-info').textContent = [
      'Versione installata: ' + data.current,
      'Canale: ' + (data.configured ? data.source : 'non configurato'),
      'Cartella di installazione: ' + data.install_dir
    ].join(String.fromCharCode(10));
    document.getElementById('update-status').textContent = data.configured
      ? 'Pronto per la verifica del canale di rilascio.'
      : 'Aggiornamenti non configurati: impostare DEVICEHUB_UPDATE_URL nel file .env.';
  } catch (error) {
    if (error.status === 401) return;
    toast('Aggiornamenti: ' + error.message, 'bad');
  }
}

async function checkUpdates() {
  const status = document.getElementById('update-status');
  const notes = document.getElementById('update-notes');
  const applyButton = document.getElementById('update-apply');
  status.textContent = 'Verifica in corso...';
  notes.textContent = '';
  applyButton.style.display = 'none';
  try {
    const data = await (await api('/updates/check', { method: 'POST' })).json();
    currentUpdate = data;
    if (!data.configured) {
      status.textContent = 'Aggiornamenti non configurati: impostare DEVICEHUB_UPDATE_URL nel file .env.';
      return;
    }
    if (data.available) {
      status.textContent = 'Aggiornamento disponibile: ' + data.latest +
        ' (installata ' + data.current + ')' +
        (data.published_at ? ' \u00b7 ' + data.published_at : '');
      notes.textContent = data.notes || 'Nessuna nota di rilascio.';
      applyButton.textContent = 'Aggiorna a ' + data.latest;
      applyButton.style.display = '';
    } else {
      status.textContent = 'Nessun aggiornamento: la versione ' + data.current +
        ' \u00e8 la pi\u00f9 recente.';
    }
  } catch (error) {
    if (error.status === 401) return;
    status.textContent = 'Verifica non riuscita: ' + error.message;
  }
}

async function applyUpdate() {
  if (!currentUpdate || !currentUpdate.available) return;
  const proceed = await askConfirm(
    'Aggiornare la piattaforma?',
    'Verr\u00e0 installata la versione ' + currentUpdate.latest + ' dal canale configurato. ' +
    'Prima della copia viene creato un backup: se qualcosa va storto la versione ' +
    'precedente viene ripristinata. Poi il servizio si riavvier\u00e0 e la pagina si ' +
    'ricaricher\u00e0. Database, .env e archivio non vengono modificati.',
    'Aggiorna'
  );
  if (!proceed) return;
  const status = document.getElementById('update-status');
  const applyButton = document.getElementById('update-apply');
  applyButton.style.display = 'none';
  status.textContent = 'Download e verifica del pacchetto...';
  try {
    await api('/updates/apply', {
      method: 'POST',
      body: JSON.stringify({ restart: true })
    });
    status.textContent = 'Aggiornamento installato. Riavvio del servizio...';
  } catch (error) {
    if (error.status === 401) return;
    if (typeof error.status === 'number') {
      status.textContent = 'Aggiornamento non riuscito: ' + error.message;
      applyButton.style.display = '';
      return;
    }
    status.textContent = 'Riavvio del servizio in corso...';
  }
  waitForPlatformRestart(0);
}

function waitForPlatformRestart(attempt) {
  const tries = attempt || 0;
  if (tries > 40) {
    document.getElementById('update-status').textContent =
      'Installazione completata. Se la pagina non risponde, riavviare il servizio.';
    return;
  }
  setTimeout(function () {
    fetch('/health', { cache: 'no-store' }).then(function (response) {
      if (response.ok) {
        document.getElementById('update-status').textContent =
          'Piattaforma aggiornata. Ricarico la pagina...';
        setTimeout(function () { window.location.reload(); }, 800);
      } else {
        waitForPlatformRestart(tries + 1);
      }
    }).catch(function () { waitForPlatformRestart(tries + 1); });
  }, 1000);
}

let modalResolve = null;
let modalMode = 'confirm';

function openDialog(options) {
  document.getElementById('modal-title').textContent = options.title;
  document.getElementById('modal-body').textContent = options.body || '';
  const input = document.getElementById('modal-input');
  input.style.display = options.input ? 'block' : 'none';
  input.value = options.value || '';
  document.getElementById('modal-ok').textContent = options.okText || 'Conferma';
  document.getElementById('modal').classList.add('open');
  modalMode = options.input ? 'text' : 'confirm';
  setTimeout(function () {
    if (options.input) input.focus(); else document.getElementById('modal-ok').focus();
  }, 30);
  return new Promise(function (resolve) { modalResolve = resolve; });
}

function closeDialog(value) {
  document.getElementById('modal').classList.remove('open');
  if (modalResolve) {
    const resolve = modalResolve;
    modalResolve = null;
    resolve(value);
  }
}

function modalCancel() { closeDialog(null); }

function modalConfirm() {
  if (modalMode === 'text') closeDialog(document.getElementById('modal-input').value);
  else closeDialog(true);
}

function askConfirm(title, body, okText) {
  return openDialog({ title: title, body: body, okText: okText });
}

function askText(title, label, value, okText) {
  return openDialog({ title: title, body: label, input: true, value: value, okText: okText });
}

document.getElementById('modal-input').addEventListener('keydown', function (event) {
  if (event.key === 'Enter') { event.preventDefault(); modalConfirm(); }
  if (event.key === 'Escape') { modalCancel(); }
});

window.addEventListener('load', function () {
  initGlassProximity();
  // Cambiando fascia di larghezza la scheda torna allo stato giusto:
  // aperta sul desktop, compressa su schermo stretto.
  window.addEventListener('resize', function () {
    syncMapControlsPosition();
    const narrow = mapIsNarrow();
    if (narrow === vehicleCardNarrow) return;
    vehicleCardNarrow = narrow;
    setVehicleCardCollapsed(narrow);
  });
  updateAudioToggle();
  // Il primo gesto dell'operatore sblocca l'audio del browser.
  document.addEventListener('pointerdown', function () { ensureAudioContext(); },
    { once: true });
  tickClock();
  setInterval(tickClock, 1000);
  showSkeleton();
  checkAuth().then(function () {
    loadSolution();
    loadMyModules();
    syncBrandChip();
    loadBrandingHeader();
    refresh();
    restoreUserPreferences();
  });
  setInterval(function () {
    if (document.hidden) return;
    refresh();
  }, 15000);
  updateOfflineBanner();
  flushQueue();
  window.addEventListener('online', function () { updateOfflineBanner(); flushQueue(); });
  window.addEventListener('offline', updateOfflineBanner);
  setInterval(flushQueue, 20000);
});
__SPATIAL_JS__
</script>
</body>
</html>
"""

PAGE = PAGE.replace("@@ICON:moon-theme@@", icon("moon", "theme-icon"))
for _icon_name, _icon_svg in ICONS.items():
    PAGE = PAGE.replace(f"@@ICON:{_icon_name}@@", _icon_svg)
PAGE = PAGE.replace("</head>", "<style>" + DASHBOARD_CSS + SPATIAL_CSS + QUALITY_CSS + "</style></head>")
PAGE = PAGE.replace("__THEME_JS__", THEME_JS)
PAGE = with_glass_filter(PAGE)


def _pending_tabs() -> str:
    """Schede dichiarate, senza dati inventati."""
    modules = [
        ("tab-dossier", "Fascicolo documentale", "Serve l'archiviazione dei file (oggi il servizio salva "
         "solo telemetria): richiede storage oggetti e regole di accesso per tenant."),
        ("tab-video", "Video control room", "Serve l'integrazione con gli stream delle telecamere."),
        ("tab-logistics", "Logistica & rifornimenti", "Serve il registro rifornimenti e il costo per km."),
        ("tab-compliance", "Tachigrafo", "Serve l'integrazione con i file .DDD e le API del tachigrafo."),
    ]
    blocks = []
    for tab_id, title, note in modules:
        blocks.append(
            f'<section id="{tab_id}" class="tab" data-view="operative"><div class="tab-inner"><div class="panel">'
            f'<h2>{html.escape(title)}</h2>'
            f'<div class="pending-note">{html.escape(note)}</div>'
            f'</div></div></section>'
        )
    return "\n  ".join(blocks)


def _hide_tabs(page: str, hidden_tabs: set[str] | None) -> str:
    """Aggiunge l'attributo hidden a schede e voci di menu non consentite."""
    for tab_id in sorted(hidden_tabs or set()):
        safe = re.escape(tab_id)
        page = re.sub(
            rf'(<section id="{safe}"[^>]*?)(>)',
            r'\1 hidden\2',
            page,
            count=1,
        )
        page = re.sub(
            rf'(<button[^>]*data-tab="{safe}"[^>]*?)(>)',
            r'\1 hidden\2',
            page,
        )
    return page


def render_dashboard(
    settings: Settings,
    bg_url: str = "",
    hidden_tabs: set[str] | None = None,
) -> str:
    brand = brand_name(settings.public_site)
    page = (
        PAGE.replace("__COMPANY__", html.escape(settings.company))
        .replace("__PLATFORM_BRAND__", html.escape(brand))
        .replace("__PLATFORM_BRAND_JS__", json.dumps(brand, ensure_ascii=False))
        .replace(
            "__GOOGLE_MAPS_KEY__",
            json.dumps(settings.google_maps_key).replace("<", "\\u003c"),
        )
        .replace("__TCP_PORT__", str(settings.tcp_port))
        .replace("__API_PORT__", str(settings.api_port))
        .replace("__VERSION__", html.escape(__version__))
        .replace("__SHORT_COMMIT__", html.escape(short_commit()))
        .replace("__COMMIT__", html.escape(build_commit()))
        .replace("__PUBLIC_HOST__", html.escape(settings.public_host))
        .replace("__PUBLIC_PORT__", str(settings.public_port))
        .replace("__APN__", html.escape(settings.apn))
        .replace("__PENDING_TABS__", _pending_tabs())
        .replace("__SPATIAL_BAR__", SPATIAL_BAR)
        .replace("__SPATIAL_RAIL__", SPATIAL_RAIL)
        .replace("__SPATIAL_SOC__", SPATIAL_SOC)
        .replace("__SPATIAL_JS__", SPATIAL_JS)
    )
    page = _hide_tabs(page, hidden_tabs)
    return with_custom_bg(page, bg_url)
