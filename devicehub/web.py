"""Pagina di controllo flotta, servita dalla stessa API.

HTML autosufficiente (nessuna build, nessuna CDN): la pagina parla con gli
endpoint JSON del servizio. Il token dell'API si inserisce una volta e resta
in localStorage; il rendering dei dati dei dispositivi usa textContent, mai
innerHTML, cosi' un campo targa/IMEI non puo' iniettare markup.
"""

from __future__ import annotations

import html

from .config import Settings
from .icons import icon
from .public_site import brand_name
from .quality import QUALITY_LOGIN_CSS
from .theme import BASE_CSS, LOGIN_CSS, THEME_JS, with_custom_bg, with_glass_filter

PAGE = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@BRAND@@ - Controllo flotta</title>
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
</head>
<body>
<script>try{if(localStorage.getItem('dh_theme')==='dark')document.body.classList.add('dark');}catch(e){}</script>
<header>
  <div>
    <h1>@@BRAND@@ &middot; Controllo flotta</h1>
    <div class="sub">ingestione TCP __TCP_PORT__ &middot; API __API_PORT__ &middot; __DOUTS__ uscite digitali</div>
  </div>
  <div class="row">
    <button class="theme-toggle" id="theme-toggle" onclick="toggleTheme()" title="Tema notturno" aria-label="Cambia tema">__THEME_ICON__</button>
    <span class="sub">token API</span>
    <input id="token" type="password" placeholder="X-Api-Key" style="width:210px">
    <button onclick="saveToken()">Salva</button>
    <button onclick="refresh()">Aggiorna</button>
  </div>
</header>

<main>
  <section class="panel">
    <div class="spread">
      <h2 style="margin:0">Dispositivi</h2>
      <label class="sub"><input type="checkbox" id="auto" checked onchange="toggleAuto()">
        aggiorna ogni 10 s</label>
    </div>
    <div id="devices" class="empty">caricamento...</div>
  </section>

  <section class="panel">
    <h2>Provisioning</h2>
    <div class="sub" style="margin-bottom:10px">
      Comandi da inviare via SMS alla SIM del tracker, dopo aver inserito la SIM.
    </div>
    <div class="row">
      <input id="p_imei" placeholder="IMEI" style="width:190px">
      <input id="p_host" value="__PUBLIC_HOST__" placeholder="host" style="width:210px">
      <input id="p_port" value="__PUBLIC_PORT__" placeholder="porta" style="width:80px">
      <input id="p_apn" value="__APN__" placeholder="APN" style="width:190px">
      <button onclick="loadProvisioning()">Genera comandi</button>
      <button onclick="copyProvisioning()">Copia</button>
    </div>
    <pre id="prov"></pre>
  </section>

  <section class="panel">
    <h2>Log</h2>
    <div id="log" class="muted">pronto.</div>
  </section>
</main>

<script>
const TOKEN_KEY = 'devicehub_token';
const IMEI_RE = /^\\d{14,16}$/;
let timer = null;
let provisioningText = '';

__THEME_JS__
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
  if (box.classList.contains('muted')) { box.textContent = ''; box.classList.remove('muted'); }
  box.appendChild(el('div', { class: kind || '', text: '[' + new Date().toLocaleTimeString('it-IT') + '] ' + message }));
  box.scrollTop = box.scrollHeight;
}

function saveToken() {
  const value = document.getElementById('token').value.trim();
  if (value) { localStorage.setItem(TOKEN_KEY, value); log('token salvato nel browser', 'okv'); }
  else { localStorage.removeItem(TOKEN_KEY); log('token rimosso', ''); }
  document.getElementById('token').value = '';
  refresh();
}

async function api(path, options) {
  const opts = options || {};
  const headers = Object.assign({ 'Content-Type': 'application/json' }, opts.headers || {});
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) headers['X-Api-Key'] = token;
  const response = await fetch(path, Object.assign({}, opts, { headers: headers }));
  if (response.status === 401) {
    window.location.href = '/login';
    throw new Error('accesso richiesto');
  }
  if (!response.ok) {
    let detail = 'HTTP ' + response.status;
    try { const body = await response.json(); if (body.detail) detail = body.detail; } catch (e) { /* testo */ }
    throw new Error(detail);
  }
  return response;
}

function fmt(value, digits) {
  if (value === null || value === undefined) return '\\u2014';
  return Number(value).toFixed(digits === undefined ? 5 : digits);
}

function statusBadge(device) {
  if (device.status !== 'active') return el('span', { class: 'badge pending', text: 'da abilitare' });
  return el('span', { class: 'badge active', text: 'abilitato' });
}

async function refresh() {
  try {
    const response = await api('/devices');
    renderDevices(await response.json());
  } catch (error) {
    log('lettura dispositivi: ' + error.message, 'err');
  }
}

function renderDevices(data) {
  const box = document.getElementById('devices');
  box.textContent = '';
  if (!data.count) {
    box.className = 'empty';
    box.textContent = 'Nessun dispositivo ha ancora inviato dati.';
    return;
  }
  box.className = '';

  const head = el('tr', {}, ['IMEI', 'Stato', 'Connessione', 'Ultima posizione', 'Velocita', 'Quadro', 'Ultimo contatto', 'Azioni']
    .map(function (label) { return el('th', { text: label }); }));
  const body = el('tbody');

  data.devices.forEach(function (device) {
    const position = (device.latitude === null || device.latitude === undefined)
      ? el('span', { class: 'muted', text: 'nessuna posizione' })
      : el('a', {
          href: 'https://www.openstreetmap.org/?mlat=' + device.latitude + '&mlon=' + device.longitude +
                '#map=16/' + device.latitude + '/' + device.longitude,
          target: '_blank', rel: 'noopener',
          text: fmt(device.latitude) + ', ' + fmt(device.longitude)
        });

    const actions = el('div', { class: 'row' });
    if (device.status !== 'active') {
      actions.appendChild(el('button', { class: 'ok', text: 'Abilita', onclick: function () { activate(device.imei); } }));
    }
    actions.appendChild(el('button', { class: 'danger', text: 'Blocca', onclick: function () { engineBlock(device.imei, true, this); } }));
    actions.appendChild(el('button', { text: 'Sblocca', onclick: function () { engineBlock(device.imei, false, this); } }));
    actions.appendChild(el('button', { text: 'SMS', onclick: function () {
      document.getElementById('p_imei').value = device.imei;
      loadProvisioning();
    } }));
    actions.appendChild(el('button', { text: 'Audit', onclick: function () { audit(device.imei); } }));

    body.appendChild(el('tr', {}, [
      el('td', {}, [el('code', { text: device.imei })]),
      el('td', {}, [statusBadge(device)]),
      el('td', {}, [el('span', { class: 'badge ' + (device.connected ? 'active' : 'offline'),
                            text: device.connected ? 'online' : 'offline' })]),
      el('td', {}, [position]),
      el('td', { text: device.speed === null || device.speed === undefined ? '\\u2014' : fmt(device.speed, 1) + ' km/h' }),
      el('td', { text: device.ignition === null || device.ignition === undefined ? '\\u2014' : (device.ignition ? 'acceso' : 'spento') }),
      el('td', { class: 'muted', text: device.last_seen ? String(device.last_seen).replace('T', ' ') : '\\u2014' }),
      el('td', {}, [actions])
    ]));
  });

  const table = el('table');
  table.appendChild(el('thead', {}, [head]));
  table.appendChild(body);
  box.appendChild(el('div', { class: 'table-wrap' }, [table]));
  box.appendChild(el('div', { class: 'sub', style: 'margin-top:10px' },
    [el('span', { text: data.count + ' dispositivi' })]));
}

async function activate(imei) {
  const plate = prompt('Targa del mezzo per ' + imei + ':', '');
  if (plate === null) return;
  const model = prompt('Modello del dispositivo:', 'FMC150');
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

async function engineBlock(imei, block, button) {
  const question = block
    ? 'Bloccare il motore di ' + imei + '?\\n\\nIl comando viene rifiutato se il mezzo risulta in movimento.'
    : 'Sbloccare il motore di ' + imei + '?';
  if (!confirm(question)) return;
  try {
    const response = await api('/devices/' + encodeURIComponent(imei) +
      '/engine_block?block=' + block + '&requested_by=ui', { method: 'POST' });
    const data = await response.json();
    log((block ? 'BLOCCO ' : 'SBLOCCO ') + imei + ': ' + data.command + ' -> ' + data.device_response, 'okv');
    if (button) { triggerActionFeedback(button); setTimeout(refresh, 2000); }
    else { refresh(); }
  } catch (error) {
    log((block ? 'BLOCCO ' : 'SBLOCCO ') + imei + ' rifiutato: ' + error.message, 'err');
  }
}

async function audit(imei) {
  try {
    const response = await api('/devices/' + encodeURIComponent(imei) + '/commands');
    const data = await response.json();
    if (!data.count) { log('audit ' + imei + ': nessun comando'); return; }
    const lines = data.commands.map(function (item) {
      return '  ' + item.created_at + '  ' + item.action + '  ' + item.command +
             '  [' + (item.accepted ? 'ok' : 'rifiutato') + ']  ' + (item.detail || '');
    });
    log('audit ' + imei + ':\\n' + lines.join('\\n'));
  } catch (error) {
    log('audit ' + imei + ': ' + error.message, 'err');
  }
}

async function loadProvisioning() {
  const imei = document.getElementById('p_imei').value.trim();
  if (!IMEI_RE.test(imei)) { log('IMEI non valido: attese 14-16 cifre', 'err'); return; }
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
    log('comandi generati per ' + imei);
  } catch (error) {
    log('provisioning ' + imei + ': ' + error.message, 'err');
  }
}

async function copyProvisioning() {
  if (!provisioningText) { log('nessun comando da copiare', 'err'); return; }
  try {
    await navigator.clipboard.writeText(provisioningText);
    log('comandi copiati negli appunti', 'okv');
  } catch (error) {
    log('copia non riuscita: selezionare il testo e copiarlo a mano', 'err');
  }
}

function toggleAuto() {
  if (document.getElementById('auto').checked) {
    timer = setInterval(refresh, 10000);
  } else if (timer) {
    clearInterval(timer);
    timer = null;
  }
}

window.addEventListener('load', function () {
  document.getElementById('token').value = '';
  refresh();
  toggleAuto();
});
</script>
</body>
</html>
"""


def render_control_page(settings: Settings, bg_url: str = "") -> str:
    page = (
        PAGE.replace("__TCP_PORT__", str(settings.tcp_port))
        .replace("__API_PORT__", str(settings.api_port))
        .replace("__DOUTS__", str(settings.douts))
        .replace("__PUBLIC_HOST__", html.escape(settings.public_host))
        .replace("__PUBLIC_PORT__", str(settings.public_port))
        .replace("__APN__", html.escape(settings.apn))
        .replace("@@BRAND@@", html.escape(brand_name(settings.public_site)))
    )
    return with_custom_bg(page, bg_url)


LOGIN_PAGE = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__COMPANY__ &middot; Accesso</title>
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
</head>
<body>
<script>try{if(localStorage.getItem('dh_theme')==='dark')document.body.classList.add('dark');}catch(e){}</script>
<div class="login-ambient" aria-hidden="true">
  <svg class="login-scene" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice" focusable="false">
    <defs>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#0B4F8A"/>
        <stop offset=".28" stop-color="#4FA9D8"/>
        <stop offset=".52" stop-color="#FFD08A"/>
        <stop offset=".7" stop-color="#FF9A62"/>
        <stop offset="1" stop-color="#B44B68"/>
      </linearGradient>
      <radialGradient id="sunGlow" cx=".5" cy=".5" r=".5">
        <stop offset="0" stop-color="#FFF8D6" stop-opacity=".98"/>
        <stop offset=".42" stop-color="#FFD27D" stop-opacity=".72"/>
        <stop offset="1" stop-color="#FF9A62" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#F7B47A" stop-opacity=".92"/>
        <stop offset=".38" stop-color="#2D7DA4"/>
        <stop offset="1" stop-color="#0B2338"/>
      </linearGradient>
      <linearGradient id="hillFar" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#2B5A74"/>
        <stop offset="1" stop-color="#102D42"/>
      </linearGradient>
      <linearGradient id="hillNear" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#12354A"/>
        <stop offset="1" stop-color="#071724"/>
      </linearGradient>
      <filter id="soft" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="14"/>
      </filter>
      <filter id="softSmall" x="-30%" y="-30%" width="160%" height="160%">
        <feGaussianBlur stdDeviation="7"/>
      </filter>
    </defs>
    <rect width="1600" height="1000" fill="url(#sky)"/>
    <circle cx="1110" cy="338" r="310" fill="url(#sunGlow)"/>
    <circle cx="1110" cy="338" r="82" fill="#FFF6D8" opacity=".94" filter="url(#softSmall)"/>
    <g filter="url(#soft)" opacity=".72">
      <ellipse cx="330" cy="250" rx="290" ry="42" fill="#FFF3D6" opacity=".42"/>
      <ellipse cx="720" cy="190" rx="230" ry="34" fill="#FFF3D6" opacity=".26"/>
      <ellipse cx="1370" cy="410" rx="250" ry="42" fill="#FFD7B5" opacity=".38"/>
    </g>
    <path d="M0 620 C210 520 360 560 540 610 C760 670 900 600 1120 625 C1330 648 1470 590 1600 570 L1600 760 L0 760 Z" fill="url(#hillFar)" opacity=".86" filter="url(#softSmall)"/>
    <rect x="0" y="660" width="1600" height="340" fill="url(#sea)"/>
    <g opacity=".5" filter="url(#softSmall)">
      <ellipse cx="1110" cy="735" rx="150" ry="12" fill="#FFE0A6"/>
      <ellipse cx="1080" cy="790" rx="210" ry="9" fill="#FFD08A" opacity=".64"/>
      <ellipse cx="1140" cy="840" rx="120" ry="7" fill="#FFF0CF" opacity=".46"/>
    </g>
    <path d="M0 760 C250 690 420 735 610 780 C830 832 1030 760 1240 790 C1400 812 1510 780 1600 750 L1600 1000 L0 1000 Z" fill="url(#hillNear)" filter="url(#softSmall)"/>
    <g filter="url(#softSmall)" opacity=".5">
      <circle cx="200" cy="600" r="46" fill="#FFE6BC"/>
      <circle cx="285" cy="530" r="24" fill="#FFE6BC"/>
      <circle cx="1390" cy="580" r="38" fill="#FFD1A4"/>
      <circle cx="1460" cy="510" r="18" fill="#FFD1A4"/>
      <circle cx="980" cy="690" r="30" fill="#FFE6BC" opacity=".6"/>
    </g>
  </svg>
</div>
<button type="button" class="theme-fab" id="theme-toggle" onclick="toggleTheme()" title="Tema notturno" aria-label="Cambia tema">__THEME_ICON__</button>
<form class="card glass-login-orb" id="form">
  <div class="login-orb-inner">
    <div class="login-orb-head">
      <div class="login-eyebrow">Accesso</div>
      <h1 class="login-logo-title"><img class="login-logo"
        src="/brand/beewing-logo-hero.png" alt="__COMPANY__"
        width="170" height="96"></h1>
      <div class="sub">Accesso alla piattaforma flotta</div>
    </div>
    <div class="login-field">
      <label for="username">Nome utente</label>
      <input id="username" type="text" autocomplete="username" required>
    </div>
    <div class="login-field">
      <label for="password">Password</label>
      <div class="login-secret">
        <input id="password" type="password" autocomplete="current-password" required>
        <button type="button" class="login-secret-toggle" id="password-toggle"
                aria-label="Mostra password" aria-pressed="false"
                aria-controls="password" title="Mostra password">
          <svg class="login-eye" viewBox="0 0 24 24" width="18" height="18"
               aria-hidden="true" focusable="false">
            <path class="login-eye-open" d="M12 5.2c-5.2 0-9.2 4.4-10.2 6.8 1 2.4 5 6.8 10.2 6.8s9.2-4.4 10.2-6.8c-1-2.4-5-6.8-10.2-6.8Zm0 10.9a4.1 4.1 0 1 1 0-8.2 4.1 4.1 0 0 1 0 8.2Zm0-1.9a2.2 2.2 0 1 0 0-4.4 2.2 2.2 0 0 0 0 4.4Z"/>
            <path class="login-eye-off" d="M3.5 3.5l17 17M9.9 5.6A10.6 10.6 0 0 1 12 5.4c5.2 0 9.2 4.4 10.2 6.6-.5 1.2-1.7 2.9-3.4 4.3m-2.4 1.6A9.6 9.6 0 0 1 12 18.6c-5.2 0-9.2-4.4-10.2-6.6.6-1.4 2.1-3.4 4.2-4.8M9.9 9.9a3 3 0 0 0 4.2 4.2"/>
          </svg>
        </button>
      </div>
    </div>
    <div class="login-remember">
      <label class="login-switch" for="remember">
        <input id="remember" type="checkbox">
        <span class="login-switch-track" aria-hidden="true"><span class="login-switch-knob"></span></span>
        <span class="login-switch-text">Ricordami</span>
      </label>
    </div>
    <button type="submit" class="login-submit">Accedi</button>
    <div id="error" role="alert"></div>
    <div class="login-foot">
      @@LOGIN_FOOTER_LINKS@@
    </div>
  </div>
</form>
<script>
__THEME_JS__
const loginForm = document.getElementById('form');
const passwordInput = document.getElementById('password');
const passwordToggle = document.getElementById('password-toggle');
let leavingLogin = false;

// Mostra/nascondi password: cambia il tipo del campo, non il valore, e tiene
// il pulsante sincronizzato con lo stato (aria-pressed + etichetta).
passwordToggle.addEventListener('click', function () {
  const shown = passwordInput.type === 'text';
  passwordInput.type = shown ? 'password' : 'text';
  passwordToggle.setAttribute('aria-pressed', shown ? 'false' : 'true');
  const label = shown ? 'Mostra password' : 'Nascondi password';
  passwordToggle.setAttribute('aria-label', label);
  passwordToggle.title = label;
  passwordInput.focus({ preventScroll: true });
  const end = passwordInput.value.length;
  try { passwordInput.setSelectionRange(end, end); } catch (error) {}
});

// La card non ha piu' un'animazione di uscita: dopo la risposta positiva si
// naviga subito, senza timer ne' attese legate agli eventi di animazione.
function leaveLogin(next) {
  if (leavingLogin) return;
  leavingLogin = true;
  const submit = loginForm.querySelector('button[type="submit"]');
  if (submit) submit.disabled = true;
  const target = (next && next.charAt(0) === '/' && next.charAt(1) !== '/')
    ? next : '/';
  window.location.href = target;
}

loginForm.addEventListener('submit', async function (event) {
  event.preventDefault();
  const errorBox = document.getElementById('error');
  errorBox.textContent = '';
  try {
    const response = await fetch('/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: document.getElementById('username').value.trim(),
        password: passwordInput.value,
        remember: document.getElementById('remember').checked
      })
    });
    if (!response.ok) {
      let detail = 'accesso non riuscito';
      try { const body = await response.json(); if (body.detail) detail = body.detail; } catch (e) {}
      throw new Error(detail);
    }
    leaveLogin(new URLSearchParams(window.location.search).get('next'));
  } catch (error) {
    errorBox.textContent = error.message;
  }
});
</script>
</body>
</html>
"""

PAGE = PAGE.replace("__THEME_ICON__", icon("moon", "theme-icon"))
LOGIN_PAGE = LOGIN_PAGE.replace("__THEME_ICON__", icon("moon", "theme-icon"))
PAGE = PAGE.replace("</head>", "<style>" + BASE_CSS + "</style></head>")
PAGE = PAGE.replace("__THEME_JS__", THEME_JS)
LOGIN_PAGE = LOGIN_PAGE.replace("</head>", "<style>" + LOGIN_CSS + QUALITY_LOGIN_CSS + "</style></head>")
LOGIN_PAGE = LOGIN_PAGE.replace("__THEME_JS__", THEME_JS)
PAGE = with_glass_filter(PAGE)
LOGIN_PAGE = with_glass_filter(LOGIN_PAGE)


def _login_footer_links(settings: Settings, demo_active: bool) -> str:
    public = settings.public_site
    links = [
        '<a href="/verify">Verifica un report</a>',
        '<a href="/#demo">'
        + ("Richiedi una demo" if demo_active and public.demo_ready else "Demo in preparazione")
        + "</a>",
    ]
    if public.support_ready:
        links.append('<a href="/assistenza">Assistenza</a>')
    if public.privacy_ready:
        links.append('<a href="/privacy">Privacy</a>')
    return ('\n      <span aria-hidden="true"> &middot; </span>\n      ').join(links)


def render_login(settings: Settings, bg_url: str = "", demo_active: bool = False) -> str:
    # La pagina pubblica di accesso non mostra versione, hash o commit.
    page = LOGIN_PAGE.replace(
        "__COMPANY__", html.escape(brand_name(settings.public_site))
    )
    page = page.replace("@@LOGIN_FOOTER_LINKS@@", _login_footer_links(settings, demo_active))
    return with_custom_bg(page, bg_url)
