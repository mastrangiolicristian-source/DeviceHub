"""Design system "soft frosted glass" della piattaforma.

Un solo modulo per tutto il CSS: ``TOKENS`` definisce i valori, ``BASE_CSS`` i
componenti comuni (vetro, campi, bottoni, tabelle, badge), poi ogni superficie
aggiunge le proprie regole e viene servita gia' completa. Le pagine non hanno
piu' fogli di stile inline: importano ``DASHBOARD_CSS``, ``LOGIN_CSS``,
``REPORT_CSS``, ``VERIFY_CSS`` o ``EXPIRED_CSS``.
"""

import html
import re
from urllib.parse import urlsplit

TOKENS = """
  :root {
    /* Giorno: Waterllama Liquid Glass su Ice Fog (#F4F6F9). Vetro bianco
       semitrasparente, filo speculare luminoso e ombre fredde profonde. */
    --text:#15181D; --muted:rgba(38,46,58,.72);
    --line:rgba(120,140,165,.22); --glass-line:rgba(120,140,165,.2);
    --accent:#B4501A; --accent-2:#FF9A4D; --accent-ink:#FFFFFF;
    --accent-soft:rgba(255,154,77,.14); --accent-line:rgba(180,80,26,.32);
    --warm-line:rgba(150,175,205,.6);
    --glass-edge:rgba(255,255,255,.9);
    --ok:#0F7A4E; --warn:#B25000; --bad:#D70015;
    --surface:rgba(255,255,255,.78); --surface-hover:rgba(255,255,255,.9);
    --surface-solid:rgba(255,255,255,.97);
    --surface-flat:#F4F6F9; --surface-flat-hover:#FFFFFF;
    --field:rgba(255,255,255,.86); --field-line:rgba(120,140,165,.3);
    --control:rgba(255,255,255,.78); --control-hover:#FFFFFF;
    --shadow:0 20px 45px rgba(28,39,58,.12), inset 0 1px 1px rgba(255,255,255,.95);
    --shadow-float:0 24px 54px rgba(28,39,58,.16), inset 0 1px 1px rgba(255,255,255,.98);
    --blur:blur(24px) saturate(180%);
    /* Vetro pieno (dashboard) e vetro leggero (sezioni operative). */
    --glass-blur:blur(20px) saturate(150%);
    --glass-blur-soft:blur(6px) saturate(110%);
    --glass-shadow:0 18px 44px rgba(28,39,58,.14), inset 0 1px 0 rgba(255,255,255,.9);
    --glass-shadow-soft:0 6px 18px rgba(28,39,58,.1);
    /* Liquid Glass: tinta, spessore ottico e filtri del materiale unico.
       La tinta resta abbastanza densa da tenere il testo sopra AA anche
       quando dietro passa contenuto in scorrimento. */
    --lg-fill:rgba(255,255,255,.78);
    --lg-fill-hover:rgba(255,255,255,.88);
    --lg-fill-float:rgba(255,255,255,.88);
    --lg-fill-float-hover:rgba(255,255,255,.95);
    --lg-rim:linear-gradient(140deg, rgba(255,255,255,.98) 0%, rgba(255,255,255,.9) 34%, rgba(168,186,210,.45) 68%, rgba(255,255,255,.95) 100%);
    --lg-bevel:inset 0 1px 0 rgba(255,255,255,.98), inset 1.5px 0 0 rgba(255,255,255,.85), inset -1px 0 0 rgba(120,140,165,.16), inset 0 -1px 0 rgba(120,140,165,.22), inset 0 -18px 26px -22px rgba(28,39,58,.18);
    /* Ombre a strati: contatto, stacco e alone. Servono a leggere il vetro
       come un oggetto sopra la pagina, non come una tinta incollata. */
    --lg-shadow:0 1px 2px rgba(28,39,58,.06), 0 12px 28px rgba(28,39,58,.1), 0 34px 64px -28px rgba(28,39,58,.28);
    --lg-shadow-hover:0 1px 3px rgba(28,39,58,.08), 0 16px 34px rgba(28,39,58,.14), 0 44px 78px -30px rgba(28,39,58,.34);
    --lg-shadow-float:0 2px 4px rgba(28,39,58,.08), 0 20px 44px rgba(28,39,58,.16), 0 52px 90px -34px rgba(28,39,58,.36);
    --lg-table-fill:rgba(255,255,255,.55);
    --lg-highlight:rgba(255,255,255,.95);
    /* Pillole e pulsanti rapidi: superficie chiara, filo speculare e rilievo
       concavo ottenuto con un'ombra interna in alto. */
    --lg-pill-fill:rgba(255,255,255,.78);
    --lg-pill-fill-active:rgba(255,255,255,.97);
    --lg-pill-rim:linear-gradient(155deg, rgba(255,255,255,.98) 0%, rgba(255,255,255,.9) 44%, rgba(168,186,210,.45) 100%);
    --lg-shadow-pill:0 1px 0 rgba(255,255,255,.95), 0 5px 14px rgba(28,39,58,.12);
    --lg-inset:inset 0 2px 4px rgba(28,39,58,.12), inset 0 -1px 0 rgba(255,255,255,.85);
    --lg-blur:blur(20px) saturate(150%);
    /* Upload V2: pillola dei campi file. Il verde smeraldo resta sopra AA sia
       come etichetta di stato (7,8:1 sul vetro chiaro) sia come badge pieno
       (testo chiaro su #0B5C3B); la barra e' una velatura semitrasparente. */
    --lg-upload-fill:rgba(255,255,255,.56);
    --lg-upload-fill-hover:rgba(255,255,255,.76);
    --lg-upload-track:rgba(11,92,59,.14);
    --lg-upload-accent:#0B5C3B;
    --lg-upload-progress:linear-gradient(90deg, rgba(11,92,59,.38) 0%, rgba(104,186,142,.62) 100%);
    --lg-upload-badge-bg:#0B5C3B;
    --lg-upload-badge-ink:#F2FFF9;
  }
"""

# Tema e feedback tattile: un solo blocco JS per dashboard, login e controllo.
# Va inserito dentro un <script> dopo il markup: applica la preferenza salvata
# e aggancia il ripple a tutti i pulsanti.
THEME_JS = """
const THEME_ICON_SUN = '<svg class="theme-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4" fill="currentColor"/><path d="M12 2.8v2.4M12 18.8v2.4M2.8 12h2.4M18.8 12h2.4M5.5 5.5l1.7 1.7M16.8 16.8l1.7 1.7M18.5 5.5l-1.7 1.7M7.2 16.8l-1.7 1.7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
const THEME_ICON_MOON = '<svg class="theme-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M19.2 14.6A7.8 7.8 0 0 1 9.4 4.8a7.9 7.9 0 1 0 9.8 9.8Z" fill="currentColor"/></svg>';
function applyTheme(dark, persist) {
  document.body.classList.toggle('dark', !!dark);
  const button = document.getElementById('theme-toggle');
  if (button) {
    button.innerHTML = dark ? THEME_ICON_SUN : THEME_ICON_MOON;
    button.title = dark ? 'Tema chiaro' : 'Tema notturno';
    button.setAttribute('aria-label', dark ? 'Passa al tema chiaro' : 'Passa al tema notturno');
  }
  if (typeof Chart !== 'undefined') {
    const styles = getComputedStyle(document.body);
    Chart.defaults.color = styles.getPropertyValue('--muted').trim()
      || (dark ? '#C7D1E0' : '#103429');
    Chart.defaults.borderColor = styles.getPropertyValue('--line').trim()
      || (dark ? 'rgba(255,154,77,.18)' : 'rgba(120,72,40,.16)');
  }
  // I grafici si ridisegnano con l'accento appena applicato.
  document.dispatchEvent(new CustomEvent('dh:theme', { detail: { dark: !!dark } }));
  if (persist !== false) {
    try { localStorage.setItem('dh_theme', dark ? 'dark' : 'light'); } catch (error) {}
  }
}

function toggleTheme() { applyTheme(!document.body.classList.contains('dark')); }

// Vetro rifrattivo: la distorsione SVG (feDisplacementMap) nel backdrop la
// disegna solo Chromium. Safari e Firefox convalidano la sintassi ma scartano
// l'intera dichiarazione, blur compreso: qui la classe si accende solo quando
// il filtro e' nel documento e il motore e' quello che lo rende davvero, cosi'
// altrove resta il backdrop-filter: blur(20px) saturate(150%) di base.
function initLiquidGlass() {
  if (!document.getElementById('lg-refract')) return;
  if (!window.CSS || !CSS.supports || !CSS.supports('-webkit-app-region', 'inherit')) return;
  const ua = navigator.userAgent || '';
  const chromium = /Chrome[/]|Chromium[/]|Edg[/]/.test(ua) && !/Firefox[/]|FxiOS[/]|OPR[/]|CriOS[/]|EdgiOS[/]/.test(ua);
  if (!chromium) return;
  document.documentElement.classList.add('lg-refract-ready');
}

// Conferma visiva dell'invio di un comando critico: 2 secondi di spunta.
function triggerActionFeedback(button) {
  if (!button) return;
  const original = button.textContent;
  button.textContent = '\u2713 Completato';
  button.classList.add('action-done');
  button.disabled = true;
  setTimeout(function () {
    button.textContent = original;
    button.classList.remove('action-done');
    button.disabled = false;
  }, 2000);
}

function initRipple() {
  document.addEventListener('pointerdown', function (event) {
    const button = event.target.closest('button');
    if (!button || button.disabled) return;
    const rect = button.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height) * 2;
    const ripple = document.createElement('span');
    ripple.className = 'ripple';
    ripple.style.width = ripple.style.height = size + 'px';
    ripple.style.left = (event.clientX - rect.left - size / 2) + 'px';
    ripple.style.top = (event.clientY - rect.top - size / 2) + 'px';
    button.appendChild(ripple);
    setTimeout(function () { ripple.remove(); }, 620);
  }, { passive: true });
}

applyTheme(document.body.classList.contains('dark'), false);
initRipple();
initLiquidGlass();
"""

# Upload Animation V2: pillola di vetro per i campi file.
# Il modulo non conosce gli endpoint: `send()` fa la richiesta con XHR (unico
# modo per avere l'avanzamento reale del caricamento) e aggiorna badge, nome,
# stato e barra; chi non carica nulla usa `begin`/`succeed`/`fail` a mano.
# Nessun id generato: piu' campi possono convivere nella stessa pagina.
GLASS_UPLOAD_JS = """
(function () {
  const handles = new WeakMap();

  function extensionOf(file) {
    const name = (file && file.name) || '';
    const dot = name.lastIndexOf('.');
    let ext = dot > 0 && dot < name.length - 1 ? name.slice(dot + 1) : '';
    if (!ext && file && file.type) ext = file.type.split('/').pop() || '';
    ext = ext.replace(/[^a-z0-9]/gi, '').toUpperCase();
    if (!ext) ext = 'FILE';
    return ext.length > 5 ? ext.slice(0, 5) : ext;
  }

  function sizeLabel(bytes) {
    const value = Number(bytes) || 0;
    if (value >= 1024 * 1024) return (value / (1024 * 1024)).toFixed(1).replace('.', ',') + ' MB';
    if (value >= 1024) return Math.round(value / 1024) + ' KB';
    return value + ' B';
  }

  // Nome accessibile del campo file: usa l'aria-label gia' presente, altrimenti
  // il testo del <label> nativo collegato (prima che la pillola lo avvolga),
  // altrimenti un invito generico. Va calcolato prima del wrapper, perche' il
  // wrapper e' a sua volta un <label> e comparirebbe tra le etichette.
  function inputName(input) {
    const explicit = (input.getAttribute('aria-label') || '').trim();
    if (explicit) return explicit;
    const labels = input.labels || [];
    for (let i = 0; i < labels.length; i += 1) {
      const text = (labels[i].textContent || '').trim();
      if (text) return text + ', scegli un file';
    }
    return 'Scegli un file da caricare';
  }

  function mount(input) {
    if (!input || !input.parentNode) return null;
    if (handles.has(input)) return handles.get(input);
    const fieldName = inputName(input);

    const wrapper = document.createElement('label');
    wrapper.className = 'glass-upload-wrapper';
    wrapper.dataset.state = 'idle';
    // Live region cortese: selezione, avanzamento ed esito vengono annunciati
    // senza interrompere la lettura in corso. role=region (e non status)
    // perche' il contenitore resta un <label> cliccabile che avvolge il campo.
    wrapper.setAttribute('role', 'region');
    wrapper.setAttribute('aria-label', 'Caricamento del file: ' + fieldName);
    wrapper.setAttribute('aria-live', 'polite');

    const badge = document.createElement('span');
    badge.className = 'glass-upload-badge';
    badge.textContent = 'FILE';
    badge.setAttribute('aria-hidden', 'true');

    const body = document.createElement('span');
    body.className = 'glass-upload-body';
    const line = document.createElement('span');
    line.className = 'glass-upload-line';
    const name = document.createElement('span');
    name.className = 'glass-upload-name';
    name.textContent = 'Nessun file scelto';
    const status = document.createElement('span');
    status.className = 'glass-upload-state';
    status.textContent = 'Scegli un file';
    line.appendChild(name);
    line.appendChild(status);

    const track = document.createElement('span');
    track.className = 'glass-progress';
    track.setAttribute('role', 'progressbar');
    track.setAttribute('aria-label', 'Avanzamento del caricamento');
    track.setAttribute('aria-valuemin', '0');
    track.setAttribute('aria-valuemax', '100');
    track.setAttribute('aria-valuenow', '0');
    track.setAttribute('aria-valuetext', 'Nessun caricamento in corso');
    const fill = document.createElement('span');
    fill.className = 'glass-progress-fill';
    track.appendChild(fill);

    body.appendChild(line);
    body.appendChild(track);

    input.parentNode.insertBefore(wrapper, input);
    input.classList.add('glass-upload-native');
    // Il campo resta raggiungibile con Tab e ha un nome proprio: non dipende
    // dal <label> che ora ha role=region.
    input.setAttribute('aria-label', fieldName);
    wrapper.appendChild(input);
    wrapper.appendChild(badge);
    wrapper.appendChild(body);

    let lastPercent = 0;

    function clampPercent(value) {
      return Math.max(0, Math.min(100, Math.round(Number(value) || 0)));
    }

    // Testo alternativo della barra: la sola percentuale non dice se il
    // caricamento e' in corso, completato o fallito.
    function progressText(percent, state) {
      if (state === 'ok') return 'Caricamento completato, 100 percento';
      if (state === 'bad') {
        return 'Caricamento non riuscito' + (percent > 0 ? ', ' + percent + ' percento' : '');
      }
      if (state === 'busy') {
        return percent > 0
          ? 'Caricamento al ' + percent + ' percento'
          : 'Caricamento in preparazione';
      }
      return 'Nessun caricamento in corso';
    }

    function setBar(value, tone) {
      const percent = clampPercent(value);
      lastPercent = percent;
      track.setAttribute('aria-valuenow', String(percent));
      track.setAttribute('aria-valuetext', progressText(percent, tone || wrapper.dataset.state));
      wrapper.style.setProperty('--upload-progress', percent + '%');
      return percent;
    }

    const handle = {
      input: input,
      wrapper: wrapper,
      begin: function (label) {
        wrapper.dataset.state = 'busy';
        status.textContent = label || 'Preparazione';
        setBar(0, 'busy');
      },
      setProgress: function (percent, label, tone) {
        const value = clampPercent(percent);
        const state = tone || (value >= 100 ? 'ok' : 'busy');
        wrapper.dataset.state = state;
        setBar(value, state);
        if (label) status.textContent = label;
      },
      succeed: function (label) {
        wrapper.dataset.state = 'ok';
        setBar(100, 'ok');
        status.textContent = label || 'Caricato';
      },
      fail: function (label) {
        wrapper.dataset.state = 'bad';
        setBar(lastPercent, 'bad');
        status.textContent = label || 'Non riuscito';
      },
      setFile: function (file) {
        wrapper.dataset.state = 'idle';
        setBar(0, 'idle');
        if (!file) {
          badge.textContent = 'FILE';
          name.textContent = 'Nessun file scelto';
          name.removeAttribute('title');
          status.textContent = 'Scegli un file';
          return;
        }
        badge.textContent = extensionOf(file);
        name.textContent = file.name;
        name.title = file.name + ' · ' + sizeLabel(file.size);
        status.textContent = sizeLabel(file.size);
      },
      send: function (url, options) {
        const settings = options || {};
        return new Promise(function (resolve, reject) {
          const xhr = new XMLHttpRequest();
          xhr.open(settings.method || 'POST', url, true);
          const headers = settings.headers || {};
          Object.keys(headers).forEach(function (key) {
            xhr.setRequestHeader(key, headers[key]);
          });
          if (xhr.upload) {
            xhr.upload.onprogress = function (event) {
              if (!event.lengthComputable || !event.total) return;
              const percent = Math.round(event.loaded / event.total * 100);
              handle.setProgress(percent, 'Caricamento ' + percent + '%', 'busy');
            };
          }
          xhr.onload = function () {
            let data = null;
            try { data = JSON.parse(xhr.responseText || 'null'); } catch (error) {}
            if (xhr.status >= 200 && xhr.status < 300) resolve(data);
            else reject(new Error((data && data.detail) || ('HTTP ' + xhr.status)));
          };
          xhr.onerror = function () { reject(new Error('rete non disponibile')); };
          xhr.onabort = function () { reject(new Error('caricamento annullato')); };
          handle.begin('Caricamento 0%');
          xhr.send(settings.body);
        });
      }
    };

    handles.set(input, handle);
    input.addEventListener('change', function () {
      handle.setFile(input.files && input.files[0]);
    });
    return handle;
  }

  window.GlassUpload = {
    mount: mount,
    forInput: function (input) {
      if (!input) return null;
      return handles.get(input) || mount(input);
    },
    init: function (root) {
      const scope = root || document;
      const inputs = scope.querySelectorAll('input[type="file"]');
      for (let i = 0; i < inputs.length; i += 1) mount(inputs[i]);
    }
  };
  window.GlassUpload.init();
})();
"""

THEME_JS += GLASS_UPLOAD_JS

BASE_CSS = TOKENS + """
  * { box-sizing:border-box; }
  html { background:#F4F6F9; }
  body {
    /* Sfondo aziendale (white-label): imposta solo
         style="--custom-bg-image:url('/static/sfondo.jpg')"
       Il velo --custom-bg-veil, del colore del tema, copre la foto quanto basta
       perche' il contrasto dei testi non dipenda dall'immagine scelta. */
    --custom-bg-image:none; --custom-bg-veil:rgba(244,246,249,.86);
    margin:0; min-height:100vh; color:var(--text);
    /* Contesto di stacking: lo sfondo aziendale (::before, z-index:-1) sta
       sopra il gradiente del tema ma sotto ogni contenuto. */
    position:relative; isolation:isolate;
    font:14px/1.55 -apple-system,BlinkMacSystemFont,'SF Pro Display','SF Pro Text','Segoe UI',Roboto,sans-serif;
    -webkit-font-smoothing:antialiased;
    background:radial-gradient(1000px 680px at 8% -12%, rgba(255,255,255,.95), transparent 60%),
               radial-gradient(820px 560px at 100% 4%, rgba(206,222,240,.55), transparent 62%),
               linear-gradient(152deg,#F4F6F9 0%,#FAFCFE 48%,#E9EFF7 100%) fixed;
    background-color:#F4F6F9;
  }
  /* Il livello dipinge solo quando c'e' un'immagine: senza, il tema resta intatto. */
  body.has-custom-bg::before {
    content:""; position:fixed; inset:0; z-index:-1; pointer-events:none;
    background-image:
      linear-gradient(var(--custom-bg-veil), var(--custom-bg-veil)),
      var(--custom-bg-image);
    background-position:center, center;
    background-size:cover, cover;
    background-repeat:no-repeat, no-repeat;
    filter:saturate(.96);
  }
  h1, h2, h3 {
    font-family:inherit; color:var(--text); letter-spacing:-.02em;
  }
  h1 { font-size:18px; font-weight:700; margin:0; }
  h2 {
    font-size:12px; font-weight:600; text-transform:uppercase;
    letter-spacing:.09em; color:var(--muted); margin:0 0 14px;
  }
  .sub, .muted { color:var(--muted); }
  a { color:var(--accent); }
  header {
    display:flex; justify-content:space-between; align-items:center;
    gap:16px; flex-wrap:wrap;
    margin:14px 16px 0; padding:14px 20px; border-radius:18px;
    background:var(--surface); border:1px solid var(--glass-line);
    box-shadow:var(--shadow-float);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    position:sticky; top:12px; z-index:50;
  }
  /* Base pulita: le sezioni operative leggono dati densi, quindi superficie
     quasi piena e blur minimo. La dashboard riaccende il vetro pieno sotto. */
  .panel, .card, .kpi {
    backdrop-filter:var(--glass-blur-soft); -webkit-backdrop-filter:var(--glass-blur-soft);
  }
  .panel, .card {
    background:var(--surface-solid); color:var(--text);
    border:1px solid var(--glass-line); border-radius:22px; padding:24px;
    box-shadow:var(--glass-shadow-soft);
    transition:background .25s ease, box-shadow .25s ease, border-color .25s ease;
  }
  .panel:hover, .card:hover, .kpi:hover {
    box-shadow:var(--shadow);
  }
  table, .kpi .value, .badge, .count, .status-pill, .vehicle-grid strong,
  .playback-kpis strong, .map-count, .emergency-kpis strong {
    font-variant-numeric:tabular-nums;
    font-feature-settings:"tnum";
  }
  .card button {
    background:var(--accent); color:var(--accent-ink); font-weight:700;
    border-color:var(--accent-line);
    box-shadow:0 10px 24px var(--accent-line);
  }
  .card button:hover { background:var(--accent); filter:brightness(1.08); }
  .card input, .card textarea {
    background:var(--field); border-color:var(--field-line);
  }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:14px; }
  .kpi {
    padding:16px; border-radius:18px;
    background:var(--surface-solid);
    border:1px solid var(--glass-line);
    box-shadow:var(--glass-shadow-soft);
    color:var(--text);
    transition:transform .2s ease, box-shadow .2s ease;
  }
  .kpi .label {
    font-size:10.5px; font-weight:600; text-transform:uppercase;
    letter-spacing:.06em; color:var(--muted);
  }
  .kpi .value {
    font-size:25px; font-weight:700; margin-top:6px;
    letter-spacing:-.03em; color:var(--text);
  }
  input, select, textarea {
    padding:8px 14px; font-size:13px;
    background:var(--field); color:var(--text);
    border:1px solid var(--field-line); border-radius:14px;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.9);
    backdrop-filter:blur(10px) saturate(140%);
  }
  input:focus, select:focus, textarea:focus {
    outline:none; border-color:var(--accent);
  }
  input::placeholder, textarea::placeholder { color:rgba(16,52,42,.7); }
  /* Il pulsante nativo dei campi file segue i token del tema: la tinta bianca
     fissa lasciava il testo chiaro su fondo chiaro nel tema notte. */
  input[type=file]::file-selector-button {
    margin-right:10px; padding:7px 12px; border-radius:10px;
    border:1px solid var(--glass-line); background:var(--control);
    color:var(--text); font-weight:600; cursor:pointer;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.28);
    backdrop-filter:blur(10px) saturate(140%);
    transition:background .15s ease, border-color .15s ease;
  }
  input[type=file]::file-selector-button:hover { background:var(--control-hover); }
  input[type=file]::file-selector-button:focus-visible {
    outline:2px solid var(--accent); outline-offset:2px;
  }
  input[type=color] {
    padding:3px; width:52px; height:34px; border-radius:10px;
    background:rgba(255,255,255,.55); border:1px solid rgba(255,255,255,.8);
  }
  button {
    padding:8px 15px; font-size:12.5px;
    background:var(--control); color:var(--text);
    border:1px solid var(--glass-line); border-radius:14px;
    font-weight:600; cursor:pointer;
    box-shadow:0 8px 22px rgba(4,42,31,.1), inset 0 1px 0 rgba(255,255,255,.95);
    backdrop-filter:blur(10px) saturate(140%);
    transition:transform .15s ease, box-shadow .15s ease, background .15s ease;
  }
  button:hover { background:var(--control-hover); transform:translateY(-1px); }
  button:disabled { opacity:.5; cursor:not-allowed; transform:none; }
  button.ok {
    background:var(--accent); color:var(--accent-ink);
    border-color:var(--accent-line); font-weight:700;
    box-shadow:0 10px 24px var(--accent-line);
  }
  button.danger {
    background:rgba(255,69,58,.12); color:#c31d10;
    border-color:rgba(255,69,58,.32);
  }
  button.tiny { padding:5px 10px; font-size:11px; }
  table { width:100%; border-collapse:collapse; }
  th {
    text-align:left; color:var(--muted); font-size:10.5px; font-weight:600;
    text-transform:uppercase; letter-spacing:.07em;
    padding:8px; border-bottom:1px solid var(--line);
  }
  td { padding:10px 8px; border-bottom:1px solid var(--line); }
  tbody tr:hover { background:rgba(255,255,255,.35); }
  code { color:var(--accent); }
  .badge {
    display:inline-block; padding:2px 9px; border-radius:999px;
    font-size:10.5px; font-weight:700; border:1px solid transparent;
  }
  .badge.on, .badge.ok, .badge.active {
    background:rgba(52,199,89,.16); color:#1c7c34; border-color:rgba(52,199,89,.3);
    box-shadow:0 0 14px rgba(52,199,89,.28);
  }
  .badge.off, .badge.pending, .badge.offline {
    background:rgba(120,120,128,.12); color:#5a5a5f; border-color:rgba(120,120,128,.2);
  }
  .badge.warn {
    background:rgba(255,159,10,.16); color:#9a5b00; border-color:rgba(255,159,10,.32);
    box-shadow:0 0 14px rgba(255,159,10,.24);
  }
  .badge.bad {
    background:rgba(255,69,58,.14); color:#c31d10; border-color:rgba(255,69,58,.3);
    box-shadow:0 0 14px rgba(255,69,58,.3);
  }
  .row { display:flex; gap:8px; flex-wrap:wrap; align-items:center; }
  .empty { color:var(--muted); padding:14px 0; }
  /* Barra rapida del report: ultimo snapshot chiuso, senza aprire la tabella. */
  .report-quick {
    display:flex; align-items:center; justify-content:space-between;
    gap:10px; flex-wrap:wrap; margin:0; padding:10px 12px;
    border-radius:16px; background:var(--accent-soft);
    border:1px solid var(--accent-line);
  }
  .report-quick[hidden] { display:none; }
  .report-quick-label { font-size:11.5px; color:var(--muted); }
  .report-quick-label strong { color:var(--text); font-size:13px; }
  .report-quick-actions { display:flex; gap:8px; flex-wrap:wrap; }
  .report-quick-actions button { min-height:36px; }
  #log {
    font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:11.5px;
    white-space:pre-wrap; max-height:230px; overflow:auto; color:var(--muted);
  }
  pre#prov {
    display:none; margin:12px 0 0; padding:14px; border-radius:14px;
    background:var(--field); border:1px solid var(--glass-line);
    font-size:11.5px; white-space:pre-wrap; overflow:auto; color:var(--text);
  }
  .err { color:var(--bad); }
  .okv { color:var(--ok); }

  /* Ripple tattile sui pulsanti */
  button { position:relative; overflow:hidden; }
  .ripple {
    position:absolute; border-radius:50%; pointer-events:none;
    transform:scale(0); background:rgba(255,255,255,.55);
    animation:rippleOut .6s ease-out forwards;
  }
  body.dark .ripple { background:var(--accent-soft); }
  @keyframes rippleOut { to { transform:scale(1); opacity:0; } }


  /* Segnaposto in attesa di telemetria. */
  .skeleton-glass {
    height:14px; border-radius:16px;
    background-image:linear-gradient(90deg,
      rgba(255,255,255,.34) 0%, rgba(255,255,255,.72) 50%, rgba(255,255,255,.34) 100%);
    background-size:200% 100%;
    backdrop-filter:blur(12px); -webkit-backdrop-filter:blur(12px);
    animation:shimmerGlass 1.4s linear infinite;
  }
  body.dark .skeleton-glass {
    background-image:linear-gradient(90deg,
      rgba(255,255,255,.06) 0%, rgba(255,255,255,.18) 50%, rgba(255,255,255,.06) 100%);
  }
  @keyframes shimmerGlass {
    from { background-position:200% 0; }
    to { background-position:-200% 0; }
  }
  /* Le card KPI restano leggibili come struttura, ma il numero diventa
     una sagoma finche' il primo fetch non consegna i dati veri. */
  .kpi .value.skeleton-value {
    display:inline-block; width:58px; height:26px; border-radius:9px;
    color:transparent !important; overflow:hidden; vertical-align:middle;
    background-image:linear-gradient(90deg,
      rgba(255,255,255,.34) 0%, rgba(255,255,255,.72) 50%, rgba(255,255,255,.34) 100%);
    background-size:200% 100%;
    animation:shimmerGlass 1.4s linear infinite;
  }
  body.dark .kpi .value.skeleton-value {
    background-image:linear-gradient(90deg,
      rgba(255,255,255,.06) 0%, rgba(255,255,255,.18) 50%, rgba(255,255,255,.06) 100%);
  }
  .skeleton-device {
    display:flex; align-items:center; gap:10px; padding:9px 10px;
    margin-bottom:6px; border-radius:12px; border:1px solid var(--line);
    background:var(--surface);
  }
  .skeleton-device .skeleton-glass { margin:0; }
  .skeleton-device .skeleton-lines { flex:1; min-width:0; display:flex;
    flex-direction:column; gap:7px; }

  .theme-toggle, .theme-fab {
    display:inline-flex; align-items:center; justify-content:center;
    padding:0; line-height:1; text-align:center;
  }
  .theme-toggle {
    width:36px; height:36px; padding:0; border-radius:12px;
    font-size:15px; line-height:1; flex:0 0 auto;
    background:var(--control-hover); border-color:var(--field-line);
  }
  .topbar-right .theme-toggle { padding:0; }
  body.dark .theme-toggle {
    background:var(--control-hover); border-color:rgba(255,255,255,.2);
  }
  .theme-icon {
    display:block; width:18px; height:18px; flex:0 0 auto;
    pointer-events:none;
  }
  .theme-fab .theme-icon { width:20px; height:20px; }
  .table-wrap { overflow-x:auto; -webkit-overflow-scrolling:touch; }
  .table-wrap table { min-width:900px; }
  .table-wrap td .row {
    display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:6px;
  }
  .table-wrap td .row button { padding:5px 8px; font-size:11px; }
  .theme-fab {
    position:fixed; top:16px; right:16px; z-index:60;
    width:42px; height:42px; padding:0; border-radius:14px; font-size:16px;
  }

  /* ===== Tema notturno (Night Shift + Laser Lemon) ===== */
  body.dark {
    color-scheme:dark;
    --text:#F3EEE8; --muted:rgba(232,222,212,.72);
    --line:rgba(255,190,130,.18); --glass-line:rgba(255,255,255,.18);
    --accent:#FF9A4D; --accent-2:#FFB173; --accent-ink:#1A1207;
    --accent-soft:rgba(255,154,77,.12); --accent-line:rgba(255,154,77,.32);
    --ok:#34D399; --warn:#FBBF24; --bad:#FB7185;
    --surface:rgba(32,35,44,.52);
    --surface-hover:rgba(44,48,58,.64);
    --surface-solid:rgba(26,29,37,.9);
    --surface-flat:#1A1D25; --surface-flat-hover:#2A2F3B;
    --custom-bg-veil:rgba(12,14,20,.7);
    --field:rgba(20,23,31,.78); --field-line:rgba(255,190,130,.2);
    --control:rgba(30,34,44,.74); --control-hover:rgba(40,45,57,.86);
    --shadow:0 20px 45px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.08);
    --shadow-float:0 24px 54px rgba(0,0,0,.52), inset 0 1px 0 rgba(255,255,255,.1);
    --glass-edge:rgba(255,190,130,.3);
    --glass-shadow:0 18px 44px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.1);
    --glass-shadow-soft:0 6px 18px rgba(0,0,0,.32), inset 0 1px 0 rgba(255,255,255,.06);
    --lg-fill:rgba(32,35,44,.56);
    --lg-fill-hover:rgba(44,48,58,.66);
    --lg-fill-float:rgba(22,25,32,.82);
    --lg-fill-float-hover:rgba(30,34,42,.86);
    --lg-rim:linear-gradient(140deg, rgba(255,255,255,.32) 0%, rgba(255,255,255,.05) 34%, rgba(255,190,130,.26) 62%, rgba(255,255,255,.14) 100%);
    --lg-bevel:inset 0 1px 0 rgba(255,255,255,.22), inset 1px 0 0 rgba(255,255,255,.1), inset -1px 0 0 rgba(0,0,0,.34), inset 0 -1px 0 rgba(0,0,0,.5), inset 0 -20px 30px -24px rgba(0,0,0,.7);
    --lg-shadow:0 1px 2px rgba(0,0,0,.4), 0 14px 32px rgba(0,0,0,.42), 0 38px 70px -30px rgba(0,0,0,.7);
    --lg-shadow-hover:0 1px 3px rgba(0,0,0,.46), 0 18px 38px rgba(0,0,0,.48), 0 48px 84px -32px rgba(0,0,0,.74);
    --lg-shadow-float:0 2px 4px rgba(0,0,0,.45), 0 22px 48px rgba(0,0,0,.52), 0 56px 96px -34px rgba(0,0,0,.8);
    --lg-table-fill:rgba(255,255,255,.035);
    --lg-highlight:rgba(255,255,255,.2);
    --lg-pill-fill:rgba(255,255,255,.07);
    --lg-pill-fill-active:rgba(255,255,255,.18);
    --lg-pill-rim:linear-gradient(155deg, rgba(255,255,255,.3) 0%, rgba(255,255,255,.06) 46%, rgba(255,190,130,.26) 100%);
    --lg-shadow-pill:0 1px 0 rgba(255,255,255,.12), 0 6px 16px rgba(0,0,0,.4);
    --lg-inset:inset 0 2px 4px rgba(0,0,0,.55), inset 0 -1px 0 rgba(255,255,255,.1);
    --lg-blur:blur(20px) saturate(150%);
    --lg-upload-fill:rgba(255,255,255,.08);
    --lg-upload-fill-hover:rgba(255,255,255,.14);
    --lg-upload-track:rgba(140,235,192,.16);
    --lg-upload-accent:#8CEBC0;
    --lg-upload-progress:linear-gradient(90deg, rgba(95,227,172,.34) 0%, rgba(180,240,210,.46) 100%);
    --lg-upload-badge-bg:#8CEBC0;
    --lg-upload-badge-ink:#062A1C;
    background:radial-gradient(1100px 640px at 10% -12%, rgba(255,154,77,.08), transparent 62%),
               linear-gradient(160deg,#0E1016 0%,#14161E 55%,#090A0F 100%) fixed;
    background-color:#0E1016;
  }
  /* Con lo sfondo aziendale la foto si vede di piu' (velo leggero), quindi il
     vetro diventa piu' denso: il testo dei pannelli resta sopra AA qualunque
     immagine venga caricata. Senza immagine questi valori non si applicano. */
  body.has-custom-bg {
    --custom-bg-veil:rgba(244,246,249,.6);
    --surface:rgba(255,255,255,.72);
    --surface-hover:rgba(255,255,255,.86);
    --surface-solid:rgba(255,255,255,.97);
    --surface-flat:#F4F6F9; --surface-flat-hover:#FFFFFF;
  }
  body.dark.has-custom-bg {
    --custom-bg-veil:rgba(12,14,20,.58);
    --surface:rgba(18,20,28,.72);
    --surface-hover:rgba(26,29,38,.82);
    --surface-solid:rgba(16,18,25,.94);
    --surface-flat:#101219; --surface-flat-hover:#242936;
  }
  body.dark header, body.dark .topbar {
    background:var(--surface); border-color:var(--glass-line);
  }
  body.dark input, body.dark select, body.dark textarea {
    background:var(--field); color:var(--text);
    border-color:var(--field-line);
    box-shadow:inset 0 1px 0 rgba(255,154,77,.05);
  }
  body.dark input::placeholder, body.dark textarea::placeholder { color:rgba(199,209,224,.64); }
  body.dark button {
    background:var(--control); color:var(--text);
    border-color:rgba(255,154,77,.14);
    box-shadow:0 8px 22px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,154,77,.06);
  }
  body.dark button:hover { background:var(--control-hover); }
  body.dark button.ok {
    background:var(--accent); color:var(--accent-ink);
    border-color:var(--accent-line); font-weight:700;
    box-shadow:0 10px 26px rgba(255,154,77,.24);
  }
  body.dark .card button {
    background:var(--accent); color:var(--accent-ink);
    border-color:var(--accent-line); font-weight:700;
    box-shadow:0 10px 26px rgba(255,154,77,.22);
  }
  body.dark button.danger {
    background:rgba(248,113,113,.16); color:#fda4af;
    border-color:rgba(255,69,58,.32);
  }
  body.dark table th { border-color:rgba(255,154,77,.14); }
  body.dark table td { border-color:rgba(255,255,255,.07); }
  body.dark tbody tr:hover { background:rgba(255,255,255,.05); }
  body.dark a, body.dark code { color:var(--accent); }
  body.dark .leaflet-bar a {
    background:var(--control-hover); color:var(--text); border-color:rgba(255,255,255,.16);
  }
  body.dark .leaflet-bar a:hover { background:var(--control-hover); }
  body.dark .leaflet-control-attribution {
    background:var(--surface-hover); color:var(--muted);
  }
  body.dark .badge.on, body.dark .badge.ok, body.dark .badge.active {
    color:#6ee7a0; background:rgba(52,199,89,.18); border-color:rgba(52,199,89,.36);
  }
  body.dark .badge.off, body.dark .badge.pending, body.dark .badge.offline {
    color:var(--muted); background:rgba(148,163,184,.16);
    border-color:rgba(148,163,184,.24);
  }
  body.dark .badge.warn { color:#fcd34d; background:rgba(251,191,36,.16); }
  body.dark .badge.bad { color:#fda4af; background:rgba(251,113,133,.18); }
  /* Chip e stati: senza override il vetro bianco restava sotto testo chiaro. */
  body.dark .chip {
    background:rgba(255,154,77,.06); border-color:rgba(255,154,77,.16); color:var(--muted);
  }
  body.dark .chip.live { border-color:rgba(52,199,89,.5); color:#6EE7A0; }
  body.dark .chip.partial { border-color:rgba(251,191,36,.5); color:#FCD34D; }
  body.dark .chip.hardware { border-color:rgba(255,154,77,.4); color:var(--accent); }
  body.dark .status-text.moving, body.dark .status-pill.moving { color:#6EE7A0; }
  body.dark .status-text.stopped, body.dark .status-pill.stopped { color:#FCD34D; }
  body.dark .status-text.alarm, body.dark .status-pill.alarm { color:#FDA4AF; }
  body.dark .emergency-kicker { color:#FDA4AF; }
  body.dark .side-group-title { color:rgba(199,209,224,.55); }
  body.dark .leaflet-popup-content-wrapper, body.dark .leaflet-popup-tip {
    background:rgba(16,18,25,.97); color:var(--text);
    border-color:var(--glass-line);
  }
  body.dark pre#prov, body.dark .drop {
    background:var(--field); border-color:rgba(255,255,255,.16);
  }
  body.dark .side-results { background:rgba(16,18,25,.97); }
  body.dark .side-results button { color:var(--text); }

  /* Conferma di invio per i comandi critici (blocco motore, ecc.).
     In coda al foglio: deve vincere sulle regole .danger del tema notturno. */
  button.action-done, button.action-done:hover, body button.action-done:disabled {
    background:rgba(16,185,129,.9); color:#fff;
    border-color:rgba(16,185,129,.65); opacity:1; cursor:default;
    transform:none;
    box-shadow:0 0 0 3px rgba(16,185,129,.22), 0 10px 24px rgba(16,185,129,.32);
  }

  /* ===== Gerarchia del vetro ===== */
  /* Dashboard: vetro pieno, blur ampio, bordi luminosi sul bordo attivo. */
  [data-view="dashboard"] .panel, [data-view="dashboard"] .card {
    background:var(--surface);
    border-color:var(--glass-edge);
    border-radius:24px;
    box-shadow:var(--glass-shadow);
    backdrop-filter:var(--glass-blur); -webkit-backdrop-filter:var(--glass-blur);
  }
  [data-view="dashboard"] .kpi {
    background:linear-gradient(155deg,var(--surface-hover),var(--surface));
    border-color:var(--glass-edge);
    box-shadow:var(--glass-shadow);
    backdrop-filter:var(--glass-blur); -webkit-backdrop-filter:var(--glass-blur);
  }
  [data-view="dashboard"] .panel:hover, [data-view="dashboard"] .card:hover, [data-view="dashboard"] .kpi:hover {
    background:var(--surface-hover);
    box-shadow:var(--shadow-float);
  }
  [data-view="dashboard"] .panel:focus-within, [data-view="dashboard"] .card:focus-within {
    border-color:var(--warm-line);
  }

  /* Sezioni operative: nessun blur sui dati densi, righe leggibili, hover caldo. */
  .tab:not([data-view="dashboard"]) th { border-bottom:1px solid var(--line); }
  .tab:not([data-view="dashboard"]) td { border-bottom:1px solid var(--line); }
  .tab:not([data-view="dashboard"]) tbody tr:hover { background:var(--accent-soft); }
  .tab:not([data-view="dashboard"]) input,
  .tab:not([data-view="dashboard"]) select,
  .tab:not([data-view="dashboard"]) textarea,
  .tab:not([data-view="dashboard"]) button {
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  .tab:not([data-view="dashboard"]) .kpi { border-radius:16px; }

  /* Fallback: senza backdrop-filter il vetro diventa superficie piena. */
  @supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))) {
    .panel, .card, .kpi, .topbar, .sidebar, .dock, .map-glass,
    .modal-card, .toast-item, .playback-panel, .side-results {
      background:var(--surface-solid);
    }
  }
  /* Trasparenza ridotta: preferenza dell'utente, vince su ogni vetro decorativo
     anche quando regole successive (mobile compreso) riaccendono il blur. */
  @media (prefers-reduced-transparency:reduce) {
    .panel, .card, .kpi, .topbar, .sidebar, .dock, .map-glass,
    .modal-card, .toast-item, .playback-panel, .side-results,
    [data-view="dashboard"] .panel, [data-view="dashboard"] .card, [data-view="dashboard"] .kpi {
      background:var(--surface-flat) !important;
      backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
    }
    /* Opache ma reattive: hover e focus restano distinguibili senza tornare
       translucidi. Il gradiente dei KPI lascia il posto a una tinta piatta. */
    .panel:hover, .card:hover, .kpi:hover,
    [data-view="dashboard"] .panel:hover, [data-view="dashboard"] .card:hover, [data-view="dashboard"] .kpi:hover {
      background:var(--surface-flat-hover) !important;
    }
    /* Veli e scrim restano traslucidi: si toglie solo la sfocatura. */
    #side-scrim, .bg-preview-chip {
      backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
    }
  }
  /* Anello di focus unico: pulsanti e campi condividono stile e colore,
     così la navigazione da tastiera resta coerente in tutta la piattaforma. */
  button:focus-visible, a:focus-visible, .side-nav button:focus-visible,
  input:focus-visible, select:focus-visible, textarea:focus-visible {
    outline:2px solid var(--accent); outline-offset:2px;
  }
  /* I pulsanti a riempimento accento hanno lo stesso colore dell'anello (1:1):
     l'indicatore si fonderebbe col fondo del pulsante. Solo su quelli l'anello
     diventa a due toni, con una linea del colore "ink" aderente al riempimento
     (bianca nel tema giorno, 5,1:1; quasi nera in quello notte, 8,8:1) e
     l'accento esterno sul fondo della pagina. Negli altri casi resta l'anello
     unico qui sopra. */
  body button.ok:focus-visible,
  body .card button:not(.danger):focus-visible,
  body .vehicle-actions button.ok:focus-visible,
  body .playback-play:focus-visible {
    outline:2px solid transparent; outline-offset:2px;
    box-shadow:0 0 0 2px var(--accent-ink), 0 0 0 4px var(--accent);
  }

  @media print {
    html { background:#fff; }
    body { background:#fff; color:var(--text); }
    body::before, body::after { display:none; }
    .panel, .card, .kpi {
      background:#fff; box-shadow:none; border:1px solid #dfe4ea;
      backdrop-filter:none; -webkit-backdrop-filter:none;
    }
  }
"""


DASHBOARD_CSS = BASE_CSS + """
  /* ===== Anteprima dello sfondo nelle impostazioni del cliente ===== */
  .bg-preview {
    --preview-veil:rgba(244,246,249,.62);
    margin-top:12px; height:132px; border-radius:18px; overflow:hidden;
    border:1px solid var(--glass-line); background-color:var(--surface);
    background-image:
      linear-gradient(var(--preview-veil), var(--preview-veil)),
      var(--bg-preview-image, none);
    background-size:cover; background-position:center;
    display:flex; align-items:flex-end; padding:10px 12px;
  }
  body.dark .bg-preview { --preview-veil:rgba(14,16,22,.6); }
  .bg-preview-chip {
    padding:6px 12px; border-radius:12px; font-size:11.5px;
    background:var(--surface); border:1px solid var(--glass-line);
    color:var(--text); backdrop-filter:blur(10px);
  }

  /* ===== Shell: sidebar fluttuante + area di lavoro ===== */
  .app-shell { display:flex; align-items:stretch; min-height:100vh; }
  .workspace { flex:1; min-width:0; display:flex; flex-direction:column; }
  main, .tab-inner, .panel, .kpis, .grid2 { min-width:0; }
  main {
    width:100%; max-width:1320px; margin:22px auto;
    padding:0 24px 32px; display:flex; flex-direction:column; gap:18px;
  }
  /* La dock fluttua sempre su spazio vuoto: 100px riservati in fondo. */
  body { padding-bottom:100px; }

  /* Barra superiore: tre blocchi logici in flexbox. Il centro scompare
     sotto i 1180px per lasciare respiro a brand e comandi; sotto i 900px
     token e azioni entrano nel menu a tendina. */
  .topbar {
    display:flex; justify-content:space-between; align-items:center;
    flex-wrap:nowrap; gap:14px;
    margin:14px 16px 0; padding:12px 20px;
    background:var(--surface);
    border:1px solid var(--glass-line); border-radius:24px;
    box-shadow:var(--shadow-float);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    position:sticky; top:12px; z-index:900;
  }
  .sr-only {
    position:absolute; width:1px; height:1px; padding:0; margin:-1px;
    overflow:hidden; clip:rect(0 0 0 0); white-space:nowrap; border:0;
  }
  .topbar-left { display:flex; align-items:center; gap:10px; min-width:0; }
  .topbar-left .brand { min-width:0; }
  .brand { display:flex; align-items:center; gap:10px; min-width:0; }
  .brand-mark {
    width:28px; height:28px; flex:0 0 28px; border-radius:10px;
    background:linear-gradient(135deg,var(--accent),var(--accent-2));
    box-shadow:0 8px 20px var(--accent-line);
    overflow:hidden;
  }
  .brand-mark img { width:100%; height:100%; object-fit:contain; display:block; }
  .brand-mark img[hidden] { display:none; }
  .brand-mark.has-logo {
    background:#fff; border:1px solid var(--glass-line); box-shadow:none;
  }
  body.dark .brand-mark {
    background:linear-gradient(135deg,#FF9A4D,#FFB173);
    box-shadow:0 0 18px rgba(255,154,77,.35);
  }
  .brand-text { display:flex; align-items:center; gap:8px; min-width:0; }
  .brand h1 {
    font-size:15px; margin:0; color:var(--text);
    white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
  }
  .brand .sub { font-size:11.5px; }
  .brand-product {
    padding:2px 8px; border-radius:999px; flex:0 0 auto;
    background:var(--accent-soft); color:var(--accent);
    border:1px solid var(--accent-line);
    font-size:9.5px; font-weight:700; letter-spacing:.08em;
    text-transform:uppercase; white-space:nowrap;
  }
  .brand-build {
    padding:2px 8px; border-radius:999px; flex:0 0 auto;
    border:1px solid var(--line); color:var(--muted);
    font-size:9.5px; font-weight:700; letter-spacing:.04em;
    white-space:nowrap;
  }
  .brand-commit {
    font-family:ui-monospace,SFMono-Regular,Menlo,monospace;
    color:var(--accent);
  }
  .brand-badge {
    padding:2px 7px; border-radius:999px; flex:0 0 auto;
    border:1px solid var(--line); color:var(--muted);
    font-size:9px; font-weight:700; letter-spacing:.08em;
    text-transform:uppercase; white-space:nowrap;
  }
  body.dark .brand-badge { border-color:rgba(255,154,77,.22); }
  .topbar-center {
    display:flex; justify-content:center; align-items:center;
    min-width:0; flex:0 0 auto;
  }
  /* Pillola compatta: solo orologio e pallino di stato. Il dettaglio resta
     nel tooltip e per gli screen reader; la data completa resta nel tooltip. */
  .topbar .status-pill {
    display:flex; align-items:center; gap:7px;
    padding:7px 11px; border-radius:999px; min-width:0; flex:0 0 auto;
    background:var(--surface); border:1px solid var(--glass-line);
    box-shadow:inset 0 1px 0 rgba(255,255,255,.65);
    transition:border-color .2s ease, background .2s ease;
  }
  .topbar-center .sync-date,
  .topbar-center .status-divider,
  .topbar-center .fleet-status-text,
  .topbar-center .status-role { display:none; }
  .status-divider { width:1px; height:16px; flex:0 0 1px; background:var(--line); }
  .sync-clock {
    display:inline-flex; align-items:center;
    font-size:12.5px; font-weight:700; color:var(--text);
    font-variant-numeric:tabular-nums; white-space:nowrap;
  }
  .fleet-status { display:flex; align-items:center; gap:0; min-width:0; }
  .fleet-status-text {
    font-size:11px; font-weight:700; color:var(--muted); white-space:nowrap;
  }
  .status-role {
    font-size:10.5px; font-weight:700; color:var(--muted); white-space:nowrap;
  }
  .topbar .status-pill.warn { border-color:rgba(255,159,10,.42); }
  .topbar .status-pill.bad { border-color:rgba(255,69,58,.45); }
  body.dark .topbar .status-pill { background:rgba(255,255,255,.06); }
  /* Indicatore online: pallino con tooltip; il testo resta compatto accanto. */
  .topbar .status-indicator {
    width:18px; height:18px; flex:0 0 18px; position:relative;
    padding:0; border:0; background:transparent; cursor:help;
    vertical-align:middle;
  }
  .topbar .status-indicator::after {
    content:""; position:absolute; inset:4px; border-radius:50%;
    background:#8e8e93; box-shadow:0 0 0 3px rgba(120,120,128,.12);
  }
  .topbar .status-indicator.ok::after {
    background:#34c759; box-shadow:0 0 9px rgba(52,199,89,.55);
  }
  .topbar .status-indicator.warn::after {
    background:#ff9f0a; box-shadow:0 0 9px rgba(255,159,10,.55);
  }
  .topbar .status-indicator.bad::after {
    background:#ff453a; box-shadow:0 0 9px rgba(255,69,58,.55);
  }
  /* Tooltip informativi: compaiono sotto il badge senza spostare il layout. */
  .has-tooltip { position:relative; }
  .brand-tip { display:inline-flex; min-width:0; }
  .has-tooltip::before {
    content:""; position:absolute; top:calc(100% + 4px); left:50%;
    width:8px; height:8px; border-radius:2px; z-index:12001;
    background:rgba(20,22,26,.96); transform:translateX(-50%) rotate(45deg);
    opacity:0; visibility:hidden; pointer-events:none;
    transition:opacity .16s ease, visibility .16s ease;
  }
  .has-tooltip::after {
    content:attr(data-tooltip); position:absolute; top:calc(100% + 9px);
    left:50%; transform:translate(-50%,-4px); width:max-content;
    max-width:min(300px, calc(100vw - 24px)); padding:9px 11px;
    border-radius:10px; z-index:12002; background:rgba(20,22,26,.96);
    color:#fff; font-size:10.5px; line-height:1.5; font-weight:500;
    letter-spacing:0; text-transform:none; white-space:pre-line;
    text-align:left; box-shadow:0 12px 30px rgba(0,0,0,.28);
    opacity:0; visibility:hidden; pointer-events:none;
    transition:opacity .16s ease, transform .16s ease, visibility .16s ease;
  }
  .has-tooltip:hover::before, .has-tooltip:focus-visible::before,
  .has-tooltip:focus-within::before,
  .has-tooltip:hover::after, .has-tooltip:focus-visible::after,
  .has-tooltip:focus-within::after {
    opacity:1; visibility:visible;
  }
  .has-tooltip:hover::after, .has-tooltip:focus-visible::after,
  .has-tooltip:focus-within::after { transform:translate(-50%,0); }
  body.dark .has-tooltip::before, body.dark .has-tooltip::after {
    background:rgba(30,33,38,.97); color:#fff;
    box-shadow:0 12px 30px rgba(0,0,0,.55),
      0 0 0 1px rgba(255,154,77,.22);
  }
  body.dark .has-tooltip::before { box-shadow:none; }
  .has-tooltip:focus-visible { outline:2px solid var(--accent); outline-offset:3px;
    border-radius:8px; }
  .topbar-right {
    display:flex; align-items:center; justify-content:flex-end;
    gap:8px; min-width:0; position:relative; flex:0 0 auto;
  }
  .topbar-right button { flex:0 0 auto; white-space:nowrap; }
  .quick-controls, .token-group, .action-group {
    display:flex; align-items:center; gap:6px; min-width:0;
  }
  .token-group input { width:150px; flex:0 0 150px; }
  .topbar-sep {
    width:1px; height:20px; flex:0 0 1px;
    background:var(--glass-line); margin:0 2px;
  }
  /* Desktop: i comandi restano in linea; il menu esiste solo su schermi stretti. */
  .tools-menu { display:contents; }
  .tools-toggle { display:none; }
  .tools-audio[aria-pressed="false"] { opacity:.72; }
  .topbar .badge, .topbar .sub { white-space:nowrap; }

  /* Sidebar */
  .sidebar {
    position:fixed; top:0; bottom:0; left:0; width:min(88vw,300px);
    height:100vh; height:100dvh;
    z-index:1300; display:flex; flex-direction:column; gap:7px; padding:18px 14px;
    overflow-y:auto; -webkit-overflow-scrolling:touch; overscroll-behavior:contain;
    margin:0; transform:translateX(-102%);
    transition:transform .24s cubic-bezier(.2,.8,.2,1);
    background:var(--surface-solid);
    border-right:1px solid var(--glass-line); border-radius:0 24px 24px 0;
    box-shadow:var(--shadow-float), inset 0 1px 0 rgba(255,255,255,.9);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    scrollbar-width:thin; scrollbar-color:rgba(120,72,40,.26) transparent;
  }
  .sidebar.open { transform:none; }
  .sidebar::-webkit-scrollbar { width:6px; }
  .sidebar::-webkit-scrollbar-thumb { background:rgba(120,140,165,.3); border-radius:999px; }
  .sidebar::-webkit-scrollbar-track { background:transparent; }
  .sidebar .brand { padding:2px 6px 8px; }
  .sidebar-search { position:relative; margin-bottom:2px; }
  .sidebar-search input { width:100%; padding:10px 13px; font-size:12.5px; }
  .side-results {
    position:absolute; top:calc(100% + 6px); left:0; right:0; z-index:400;
    display:none; overflow:hidden;
    background:var(--surface-solid);
    border:1px solid rgba(255,255,255,.6); border-radius:16px;
    box-shadow:var(--shadow-float);
    backdrop-filter:blur(16px) saturate(150%);
    -webkit-backdrop-filter:blur(16px) saturate(150%);
  }
  .side-results.open { display:block; }
  .side-results button {
    display:block; width:100%; text-align:left;
    padding:9px 12px; font-size:12px; font-weight:500;
    background:transparent; border:0; border-radius:0; box-shadow:none;
    color:var(--text); backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  .side-results button:hover { background:var(--accent-soft); transform:none; }
  .side-results small { display:block; color:var(--muted); font-size:10.5px; margin-top:1px; }
  .side-results .side-empty { padding:9px 12px; font-size:12px; color:var(--muted); }
  .side-user {
    display:flex; align-items:center; gap:12px; padding:12px 14px;
    background:var(--surface);
    border:1px solid var(--glass-line); border-radius:18px;
  }
  .side-avatar {
    width:38px; height:38px; flex:0 0 38px; border-radius:50%;
    display:flex; align-items:center; justify-content:center;
    font-size:13px; font-weight:700; color:var(--accent-ink);
    background:linear-gradient(135deg,var(--accent),var(--accent-2));
    box-shadow:0 8px 18px var(--accent-line);
  }
  body.dark .side-avatar {
    background:linear-gradient(135deg,#FF9A4D,#FFB173); color:#0E1016;
  }
  .side-user h4 { margin:0; font-size:13.5px; color:var(--text); }
  .side-user p { margin:2px 0 0; font-size:11px; color:var(--muted); }
  .side-group-title {
    padding:9px 10px 1px; font-size:10.5px; font-weight:600;
    text-transform:uppercase; letter-spacing:.12em; color:rgba(120,72,40,.55);
  }
  .side-nav { display:flex; flex-direction:column; gap:2px; }
  .side-nav button, .side-status {
    display:flex; align-items:center; gap:9px; width:100%;
    padding:8px 10px; border-radius:11px;
    background:transparent; border:1px solid transparent; box-shadow:none;
    text-align:left; font-size:12.5px; font-weight:500; color:#4a4a4d;
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  .side-nav button:hover {
    background:rgba(255,255,255,.62);
    border-color:rgba(255,255,255,.8); color:var(--text);
  }
  .side-nav button.active {
    background:var(--accent-soft);
    border-color:var(--accent-line); color:var(--accent);
  }
  .side-nav .ico { width:18px; text-align:center; }
  .side-nav .count {
    margin-left:auto; padding:1px 8px; border-radius:999px;
    background:var(--accent-soft); color:var(--muted); font-size:10.5px;
  }
  .side-nav button.active .count { background:var(--accent-soft); color:var(--accent); }
  .side-status { justify-content:space-between; cursor:default; }
  .side-status .badge { margin-left:auto; }
  .side-toggle-row {
    display:flex; align-items:center; justify-content:space-between; gap:10px;
    padding:9px 11px; border-radius:16px;
    background:var(--surface); border:1px solid var(--glass-line);
    font-size:12.5px; font-weight:500; color:var(--text);
  }
  .side-toggle-row small {
    display:block; margin-top:2px; font-size:10.5px;
    font-weight:400; color:var(--muted);
  }
  .switch { position:relative; width:40px; height:22px; flex:0 0 40px; }
  .switch input {
    position:absolute; inset:0; z-index:1; width:100%; height:100%;
    margin:0; opacity:0; cursor:pointer;
  }
  .switch .slider {
    position:absolute; inset:0; border-radius:999px; cursor:pointer;
    background:rgba(120,120,128,.3); border:1px solid rgba(255,255,255,.6);
    transition:background .18s ease;
  }
  .switch .slider::before {
    content:""; position:absolute; top:50%; left:2px; width:16px; height:16px;
    border-radius:50%; background:#fff; transform:translateY(-50%);
    box-shadow:0 1px 3px rgba(0,0,0,.35); transition:transform .18s ease;
  }
  .switch input:checked + .slider {
    background:linear-gradient(180deg,#34c759,#248a3d);
    border-color:rgba(255,255,255,.55);
  }
  .switch input:checked + .slider::before { transform:translate(18px,-50%); }
  .switch input:disabled + .slider { opacity:.55; cursor:not-allowed; }
  .switch input:focus-visible { outline:none; }
  .switch input:focus-visible + .slider { outline:2px solid var(--accent); outline-offset:2px; }
  .menu-toggle { display:inline-flex; align-items:center; padding:6px 11px; font-size:15px; line-height:1; }
  .side-close {
    display:inline-flex; margin-left:auto; padding:0 4px; font-size:22px; line-height:1;
    background:transparent; border:0; box-shadow:none; color:var(--muted);
  }
  #side-scrim {
    position:fixed; inset:0; z-index:1290; display:none;
    background:rgba(9,10,12,.32);
    backdrop-filter:blur(6px); -webkit-backdrop-filter:blur(6px);
  }
  #side-scrim.open { display:block; }
  body.side-lock { overflow:hidden; }

  /* Dock inferiore */
  .dock {
    position:fixed; bottom:16px; left:50%; transform:translateX(-50%);
    display:flex; gap:2px; padding:7px 10px; overflow-x:auto; overflow-y:hidden;
    max-width:96vw; z-index:1000; scrollbar-width:none; scroll-behavior:smooth;
    background:var(--surface);
    border:1px solid var(--glass-line); border-radius:28px;
    box-shadow:0 24px 54px rgba(0,0,0,.08), inset 0 1px 1px rgba(255,255,255,.98);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    -webkit-mask-image:linear-gradient(to right, transparent 0, #000 16px, #000 calc(100% - 16px), transparent 100%);
    mask-image:linear-gradient(to right, transparent 0, #000 16px, #000 calc(100% - 16px), transparent 100%);
  }
  .dock::-webkit-scrollbar { display:none; }
  .dock { scroll-snap-type:x proximity; }
  .dock button {
    flex:0 0 auto; scroll-snap-align:center;
    display:flex; flex-direction:column; align-items:center; justify-content:center;
    gap:2px; min-width:58px; white-space:nowrap; padding:6px 8px;
    font-size:9.5px; font-weight:600; letter-spacing:.01em;
    border-radius:18px; background:transparent; border-color:transparent;
    box-shadow:none; color:var(--muted);
    backdrop-filter:none; -webkit-backdrop-filter:none;
    transition:background .18s ease, color .18s ease, transform .18s ease;
  }
  .dock .ico { font-size:17px; line-height:1.15; filter:saturate(.9); }
  .dock button:hover {
    background:var(--control); color:var(--text); transform:translateY(-2px);
  }
  .dock button.active {
    background:var(--accent-soft); color:var(--accent);
    border-color:var(--accent-line);
    box-shadow:0 0 18px var(--accent-soft);
  }
  .dock button.active .ico { filter:none; }

  /* Widget magnetici: opacità a distanza */
  .map-glass.glass-dim { opacity:.76; }
  .map-glass.glass-dim:hover, .map-glass.glass-dim:focus-within { opacity:1; }
  @media (min-width:901px) {
    .vehicle-card { transition:width .28s ease, opacity .3s ease, background .25s ease, box-shadow .25s ease; }
    .vehicle-card:hover { width:360px; }
    .device-sidebar { transition:width .28s ease, opacity .3s ease; }
    .device-sidebar:hover { width:300px; }
  }

  /* Dark Liquid Glass: superfici specifiche della dashboard */
  body.dark .sidebar {
    background:rgba(16,18,25,.96); border-color:var(--glass-line);
  }
  /* Il fondo generico body.dark button aggiungerebbe bordo e ombra anche alle
     voci piatte: qui si ridichiara lo stile della base, non i colori. */
  body.dark .side-nav button, body.dark .side-status {
    background:transparent; border-color:transparent; box-shadow:none;
    color:var(--muted);
  }
  body.dark .side-nav button:hover {
    background:rgba(255,255,255,.08); border-color:rgba(255,255,255,.14);
  }
  body.dark .side-nav button.active {
    background:var(--accent-soft); color:var(--accent); border-color:var(--accent-line);
  }
  body.dark .side-user, body.dark .side-toggle-row {
    background:rgba(255,255,255,.06); border-color:rgba(255,255,255,.12);
  }
  body.dark .dock {
    background:var(--surface); border-color:var(--glass-line);
    box-shadow:0 24px 54px rgba(0,0,0,.55), inset 0 1px 0 rgba(255,154,77,.1);
  }
  body.dark .dock button {
    background:transparent; border-color:transparent; box-shadow:none;
    color:var(--muted);
  }
  body.dark .dock button:hover { background:rgba(255,154,77,.08); color:var(--text); }
  body.dark .dock button.active {
    background:var(--accent-soft); color:var(--accent);
    border-color:var(--accent-line);
    box-shadow:0 0 22px rgba(255,154,77,.18);
  }
  /* Stessa ragione per le chiusure icona: restano senza fondo né bordo. */
  body.dark .side-close, body.dark .eh-close {
    background:transparent; border-color:transparent; box-shadow:none;
    color:var(--muted);
  }
  body.dark .map-glass {
    background:var(--surface); border-color:var(--glass-line);
  }
  body.dark .map-glass:hover { background:var(--surface-hover); }
  body.dark .vehicle-grid div, body.dark .vehicle-address, body.dark .device-item {
    background:rgba(255,255,255,.06); border-color:rgba(255,255,255,.1);
  }
  body.dark .device-item:hover { background:rgba(255,255,255,.1); }
  body.dark .device-item.selected {
    background:var(--accent-soft); border-color:var(--accent-line);
  }
  body.dark .vehicle-actions button {
    background:var(--control); color:var(--accent);
    border-color:var(--accent-line); box-shadow:none;
  }
  body.dark .vehicle-actions button.ok {
    background:var(--accent); color:var(--accent-ink);
    box-shadow:0 8px 24px rgba(255,154,77,.24);
  }
  body.dark .status-pill.offline { color:var(--muted); }
  body.dark .map-controls button { background:var(--control); color:var(--text); border-color:rgba(255,255,255,.16); }
  body.dark .map-controls button:hover { background:var(--control-hover); }
  body.dark .map-controls a { color:var(--accent); }
  body.dark .map-shell { background:#0B0E14; border-color:rgba(255,255,255,.12); }
  body.dark .leaflet-container { background:#0B0E14; }
  body.dark .leaflet-tile-pane {
    filter:invert(1) hue-rotate(180deg) brightness(.95) contrast(.9) saturate(.6);
  }
  body.dark .emergency-hud {
    background:rgba(16,18,25,.9); border-color:rgba(255,255,255,.2);
    box-shadow:0 28px 70px rgba(0,0,0,.55), 0 0 0 1px rgba(251,113,133,.16);
  }
  body.dark .modal-card { background:rgba(16,18,25,.97); border-color:rgba(255,255,255,.16); }
  body.dark .toast-item { background:rgba(16,18,25,.94); border-color:rgba(255,255,255,.16); }
  body.dark .playback-kpis div, body.dark .playback-speed {
    background:rgba(255,255,255,.06); border-color:rgba(255,255,255,.12);
  }
  body.dark .playback-dates input[type="date"] {
    background:var(--field); color:var(--text); border-color:rgba(255,255,255,.16);
  }

  /* Contenuto delle schede */
  .tab { display:none; }
  .tab.active { display:block; }
  .tab-inner { display:flex; flex-direction:column; gap:18px; }
  .grid2 { display:grid; grid-template-columns:1fr 1fr; gap:18px; }
  .kpi:hover {
    transform:translateY(-2px);
    box-shadow:0 26px 54px rgba(4,42,31,.16);
  }
  /* Card con allarmi aperti: priorita' visiva senza leggere il numero. */
  .kpi.card-alert-active {
    background:linear-gradient(155deg,rgba(239,68,68,.18),rgba(239,68,68,.07));
    border-color:rgba(239,68,68,.45);
    animation:pulseGlow 2.4s ease-in-out infinite;
  }
  .kpi.card-alert-active .label { color:#b42318; }
  body.dark .kpi.card-alert-active {
    background:linear-gradient(155deg,rgba(239,68,68,.24),var(--surface-hover));
    border-color:rgba(251,113,133,.52);
  }
  body.dark .kpi.card-alert-active .label { color:#fda4af; }
  @keyframes pulseGlow {
    0%, 100% { box-shadow:0 0 0 1px rgba(239,68,68,.2), 0 14px 34px rgba(239,68,68,.16); }
    50% { box-shadow:0 0 0 1px rgba(239,68,68,.32), 0 18px 46px rgba(239,68,68,.3); }
  }
  .scroll { max-height:430px; overflow:auto; border-radius:18px; -webkit-overflow-scrolling:touch; }
  .chips { display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }
  .chip {
    font-size:12px; padding:6px 10px; border-radius:999px;
    background:var(--surface);
    border:1px solid var(--glass-line); color:var(--muted);
  }
  .chip.live { border-color:rgba(52,199,89,.5); color:#1c7c34; }
  .chip.partial { border-color:rgba(255,159,10,.5); color:#9a5b00; }
  .chip.hardware { border-color:var(--accent-line); color:var(--accent); }
  .chip.planned { opacity:.62; }
  #kpi-moving { color:var(--accent); }
  .pending-note {
    border-left:3px solid #ff9f0a; padding-left:12px;
    color:var(--muted); font-size:12.5px;
  }

  /* Command palette (Ctrl/Cmd+K): ricerca rapida dei mezzi. */
  .command-palette {
    position:fixed; inset:0; z-index:10050; display:none;
    align-items:flex-start; justify-content:center;
    padding:min(14vh, 120px) 16px 20px;
    background:rgba(9,10,12,.34);
    backdrop-filter:blur(16px); -webkit-backdrop-filter:blur(16px);
  }
  .command-palette.open { display:flex; }
  body.command-open { overflow:hidden; }
  .command-card {
    width:min(560px, 100%); max-height:min(70vh, 560px);
    display:flex; flex-direction:column; overflow:hidden;
    border-radius:20px; border:1px solid var(--glass-line);
    background:var(--surface-solid); color:var(--text);
    box-shadow:0 28px 80px rgba(4,42,31,.28),
               inset 0 1px 0 rgba(255,255,255,.92);
  }
  body.dark .command-card {
    background:#17191d; box-shadow:0 28px 80px rgba(0,0,0,.55),
      inset 0 1px 0 rgba(255,255,255,.08);
  }
  .command-head {
    display:flex; align-items:center; gap:10px;
    padding:13px 15px; border-bottom:1px solid var(--line);
  }
  .command-head:focus-within {
    box-shadow:inset 0 0 0 2px var(--accent);
  }
  .command-kbd {
    flex:0 0 auto; padding:3px 7px; border-radius:7px;
    border:1px solid var(--line); color:var(--muted);
    font-size:10px; font-weight:700; letter-spacing:.03em;
    background:var(--control-hover);
  }
  .command-head input {
    flex:1 1 auto; min-width:0; padding:2px 0; border:0;
    background:transparent; color:var(--text); font-size:15px;
    outline:none !important; box-shadow:none;
  }
  .command-head input::placeholder { color:var(--muted); }
  .command-close {
    flex:0 0 30px; width:30px; height:30px; padding:0;
    border-radius:9px; font-size:18px; line-height:1;
    color:var(--muted); background:var(--control-hover);
    border-color:var(--field-line);
  }
  .command-results { overflow-y:auto; padding:6px; min-height:64px; }
  .command-item {
    width:100%; display:flex; align-items:center; gap:10px;
    padding:9px 11px; border:0; border-radius:11px;
    background:transparent; color:var(--text); text-align:left;
    cursor:pointer;
  }
  .command-item:hover, .command-item.active {
    background:var(--accent-soft);
    box-shadow:inset 0 0 0 1px var(--accent-line);
  }
  .command-item .status-dot { flex:0 0 9px; }
  .command-main { flex:1 1 auto; min-width:0; display:flex;
    flex-direction:column; gap:1px; }
  .command-main strong { font-size:13px; overflow:hidden;
    text-overflow:ellipsis; white-space:nowrap; }
  .command-main small { color:var(--muted); font-size:10.5px;
    font-variant-numeric:tabular-nums; }
  .command-state { flex:0 0 auto; font-size:9.5px; font-weight:700;
    letter-spacing:.05em; text-transform:uppercase; color:var(--muted); }
  .command-state.moving { color:#1c7c34; }
  .command-state.alarm { color:#c31d10; }
  .command-empty { padding:18px 14px; color:var(--muted); font-size:12px; }
  .command-foot {
    display:flex; align-items:center; gap:14px; padding:9px 14px;
    border-top:1px solid var(--line); color:var(--muted); font-size:10px;
  }
  .command-foot kbd {
    display:inline-block; min-width:17px; padding:1px 4px; margin-right:2px;
    border-radius:4px; border:1px solid var(--line);
    background:var(--control-hover); font:inherit; text-align:center;
  }
  .command-count {
    margin-left:auto; color:var(--muted);
    font-variant-numeric:tabular-nums; white-space:nowrap;
  }
  .command-hit {
    background:transparent; color:var(--accent); font-weight:800;
  }
  body.dark .command-state.moving { color:#6EE7A0; }
  body.dark .command-state.alarm { color:#FDA4AF; }
  @media (max-width:640px) {
    .command-palette { padding:64px 10px 10px; }
    .command-card { max-height:calc(100vh - 90px); border-radius:16px; }
    /* Tutte le scorciatoie restano visibili, "Invio apri" compresa: spazi
       ridotti e a capo solo se lo schermo e' piu' stretto di 360 px. */
    .command-foot { gap:6px 10px; padding:8px 12px; font-size:9.5px; flex-wrap:wrap; }
    .command-foot > span { white-space:nowrap; }
  }
  @media (prefers-reduced-motion:reduce) {
    .has-tooltip::before, .has-tooltip::after { transition:none; }
  }

  /* Dialoghi e messaggi */
  .modal {
    position:fixed; inset:0; display:none; align-items:center; justify-content:center;
    padding:20px; z-index:1400; background:rgba(9,10,12,.3);
    backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px);
  }
  .modal.open { display:flex; }
  .modal-card {
    width:100%; max-width:420px; padding:20px; border-radius:20px;
    background:var(--surface-solid); border:1px solid var(--glass-line);
    box-shadow:0 24px 60px rgba(4,42,31,.22),
               inset 0 1px 0 rgba(255,255,255,.95);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    color:var(--text);
  }
  .modal-card h3 { margin:0 0 8px; font-size:15px; color:var(--text); }
  /* Notifiche toast: stack in basso a destra, Glass Amber in entrambi i temi. */
  .toast-stack {
    position:fixed; bottom:20px; right:20px; z-index:9999;
    display:flex; flex-direction:column; align-items:flex-end; gap:8px;
    max-width:min(380px, calc(100vw - 32px)); pointer-events:none;
  }
  .toast-item {
    pointer-events:auto; display:flex; align-items:flex-start; gap:10px;
    width:max-content; max-width:100%; padding:11px 14px;
    background:rgba(255,255,255,.95); color:var(--text);
    border:1px solid var(--glass-line); border-left:3px solid var(--accent);
    border-radius:14px; box-shadow:var(--shadow-float);
    font-size:12.5px; line-height:1.35; cursor:pointer;
    backdrop-filter:blur(18px) saturate(150%);
    -webkit-backdrop-filter:blur(18px) saturate(150%);
    animation:toastIn .28s cubic-bezier(.2,.8,.2,1) both;
  }
  .toast-item.success { border-left-color:var(--ok); }
  .toast-item.error { border-left-color:var(--bad); }
  .toast-item.info { border-left-color:var(--accent); }
  .toast-item.out { animation:toastOut .22s ease-in both; }
  .toast-item:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
  .toast-icon {
    width:20px; height:20px; flex:0 0 20px; border-radius:50%;
    display:grid; place-items:center; font-size:11px; font-weight:800;
    background:var(--accent-soft); color:var(--accent);
  }
  .toast-item.success .toast-icon { background:rgba(15,122,78,.14); color:var(--ok); }
  .toast-item.error .toast-icon { background:rgba(215,0,21,.12); color:var(--bad); }
  .toast-text { min-width:0; overflow-wrap:anywhere; }
  body.dark .toast-item.success .toast-icon { background:rgba(52,199,89,.16); color:#6EE7A0; }
  body.dark .toast-item.error .toast-icon { background:rgba(255,69,58,.16); color:#FDA4AF; }
  @keyframes toastIn {
    from { opacity:0; transform:translateX(16px) scale(.98); }
    to { opacity:1; transform:translateX(0) scale(1); }
  }
  @keyframes toastOut {
    from { opacity:1; transform:translateX(0) scale(1); }
    to { opacity:0; transform:translateX(16px) scale(.97); }
  }
  @media (max-width:640px) {
    .toast-stack {
      left:12px; right:12px; bottom:96px;
      max-width:none; align-items:stretch;
    }
    .toast-item { width:auto; }
  }
  @media (prefers-reduced-motion:reduce) {
    .toast-item, .toast-item.out { animation-duration:.01s; }
  }
  #offline-banner {
    background:rgba(255,159,10,.16); color:#7a4a00;
    border:1px solid rgba(255,159,10,.35); border-radius:16px;
  }

  /* Mappa */
  .map-shell {
    position:relative; height:calc(100vh - 220px); min-height:520px;
    margin:0 18px 8px; border-radius:24px; overflow:hidden;
    background:#e8eef8; border:1px solid rgba(255,255,255,.5);
    box-shadow:var(--shadow-float);
  }
  body.map-mode main { max-width:none; padding-left:10px; padding-right:10px; }
  body.map-mode .map-shell { height:calc(100vh - 148px); }
  #map { position:absolute; inset:0; width:100%; height:100%; z-index:1; background:#e8eef8; }
  /* Google Maps JavaScript API sotto i marker/tracce Leaflet: una sola mappa
     operativa, con satellite e traffico nativi. */
  .google-map { position:absolute; inset:0; z-index:0; background:#e8eef8; }
  body.maps-google #map,
  body.maps-google .leaflet-container { background:transparent !important; }
  body.maps-google .leaflet-tile-pane { display:none; }
  body.maps-google .leaflet-control-attribution { display:none; }
  body.maps-google .map-controls { bottom:auto; }
  /* Zoom e attribuzione restano sopra la barra telemetria. */
  .map-shell .leaflet-bottom.leaflet-right { bottom:84px; }
  /* Sul desktop la scheda mezzo occupa l'angolo in basso a destra: lo script
     sposta qui attribuzione e zoom, in alto a sinistra. Testo compatto cosi'
     la striscia non tocca i comandi della mappa (che riservano 400 px a
     sinistra); lo zoom diventa orizzontale sotto l'attribuzione e resta
     sopra l'elenco dispositivi. */
  .map-shell .leaflet-top.leaflet-left { top:18px; left:16px; }
  .map-shell .leaflet-top.leaflet-left .leaflet-control-attribution {
    margin:0; border-radius:10px; font-size:10px; line-height:1.35;
    padding:2px 7px; white-space:nowrap;
  }
  .map-shell .leaflet-top.leaflet-left .leaflet-control-zoom.leaflet-bar {
    display:flex; margin:8px 0 0 0; border-radius:12px;
  }
  .map-shell .leaflet-top.leaflet-left .leaflet-control-zoom a {
    flex:0 0 34px; width:34px; height:30px; line-height:30px;
  }
  .map-shell .leaflet-top.leaflet-left .leaflet-control-zoom a:first-child {
    border-bottom:0; border-right:1px solid var(--glass-line);
  }
  /* Sfumature fluide sui bordi, sotto marker e pannelli: il centro della
     mappa resta pulito, altrimenti le tile chiare perdono contrasto. */
  .map-shell::after {
    content:""; position:absolute; inset:0; z-index:350; pointer-events:none;
    background:
      radial-gradient(130% 96% at 50% 50%, transparent 58%, rgba(120,170,230,.12) 100%),
      radial-gradient(620px 420px at 6% 0%, rgba(140,190,255,.16), transparent 56%),
      radial-gradient(560px 400px at 100% 100%, rgba(150,225,220,.14), transparent 56%);
  }
  .leaflet-container { background:#e8eef8; font:inherit; }
  .leaflet-tile-pane { filter:none; }
  /* Mappa: i contenitori Leaflet restano opachi. Un backdrop-filter sopra un
     canvas di tile produce artefatti e sgranature in iOS/Safari, oltre a un
     composito per ogni pan. */
  .map-shell, #map, .leaflet-container, .leaflet-tile-pane,
  .leaflet-pane, .google-map {
    backdrop-filter:none !important;
    -webkit-backdrop-filter:none !important;
  }
  .map-shell, #map, .leaflet-container, .leaflet-tile-pane { background:#e8eef8; }
  body.dark .map-shell, body.dark #map, body.dark .leaflet-container,
  body.dark .leaflet-tile-pane { background:#0B0E14; }
  .map-glass {
    position:absolute; z-index:600;
    background:var(--surface);
    border:1px solid var(--glass-line);
    border-radius:20px;
    box-shadow:var(--shadow-float);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    color:var(--text);
    transition:opacity .3s ease, background .25s ease, box-shadow .25s ease, border-color .25s ease;
  }
  .map-glass:hover {
    background:var(--surface-hover);
    box-shadow:0 28px 60px rgba(4,42,31,.14);
  }

  /* HUD di emergenza: vetro liquido sopra la mappa, senza oscurarla */
  .emergency-hud {
    position:fixed; top:84px; left:50%; transform:translateX(-50%);
    z-index:1250; width:min(560px, calc(100vw - 32px)); padding:16px 18px;
    border:1px solid rgba(255,255,255,.98); border-left:3px solid #ff453a;
    border-radius:22px; background:rgba(255,255,255,.78);
    box-shadow:0 28px 70px rgba(180,20,30,.18), 0 0 0 1px rgba(255,69,58,.12);
    backdrop-filter:blur(28px) saturate(170%);
    -webkit-backdrop-filter:blur(28px) saturate(170%);
  }
  .emergency-hud[hidden] { display:none; }
  .emergency-head { display:flex; align-items:center; justify-content:space-between; gap:10px; }
  .emergency-kicker {
    font-size:9.5px; font-weight:800; letter-spacing:.14em;
    text-transform:uppercase; color:#c31d10;
  }
  .emergency-hud strong { display:block; margin-top:6px; font-size:20px; letter-spacing:-.02em; }
  .emergency-detail { display:block; margin-top:2px; font-size:12px; color:var(--muted); }
  .eh-close {
    background:transparent; border:0; box-shadow:none; padding:0 4px;
    font-size:20px; line-height:1; color:var(--muted);
  }
  .emergency-actions { margin-top:12px; }
  .emergency-actions button { border-radius:14px; }
  /* Barra telemetria: una riga compatta in basso sulla mappa, sempre
     visibile. Nessuna animazione d'ingresso: e' dipinta con la scheda. */
  .map-telemetry {
    left:20px; right:20px; bottom:18px;
    display:flex; align-items:center; gap:14px;
    padding:9px 14px; min-height:58px;
  }
  .mt-main { display:flex; align-items:center; gap:14px; min-width:0; flex:0 1 auto; }
  .mt-vehicle { display:flex; align-items:center; gap:10px; min-width:0; flex:0 1 230px; }
  .mt-heading {
    display:grid; place-items:center; flex:0 0 auto;
    width:34px; height:34px; border-radius:50%;
    color:var(--accent); background:var(--accent-soft);
    border:1px solid var(--accent-line); box-shadow:var(--lg-inset);
  }
  .mt-heading svg { display:block; fill:currentColor; transform:rotate(var(--heading, 0deg)); }
  .mt-ident { display:flex; flex-direction:column; gap:2px; min-width:0; }
  .mt-ident strong {
    font-size:14px; letter-spacing:-.01em; color:var(--text);
    white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
  }
  .mt-ident span {
    font-size:9.5px; font-weight:700; letter-spacing:.06em;
    text-transform:uppercase; color:var(--muted);
    white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
  }
  .mt-speed { display:flex; align-items:baseline; gap:4px; flex:0 0 auto; }
  .mt-speed strong {
    font-size:24px; line-height:1; font-weight:800; letter-spacing:-.03em;
    color:var(--text); font-variant-numeric:tabular-nums;
  }
  .mt-unit { font-size:10px; font-weight:700; color:var(--muted); }
  .mt-limit {
    margin-left:6px; align-self:center; padding:3px 8px; border-radius:999px;
    font-size:10px; font-weight:800; white-space:nowrap;
    color:var(--accent); background:var(--accent-soft);
    border:1px solid var(--accent-line);
  }
  .mt-speed.over strong { color:var(--bad); }
  .mt-speed.over .mt-limit {
    color:var(--bad); background:rgba(215,0,21,.12);
    border-color:rgba(215,0,21,.38);
  }
  body.dark .mt-speed.over .mt-limit {
    background:rgba(251,113,133,.16); border-color:rgba(251,113,133,.45);
  }
  .mt-search {
    display:flex; align-items:center; gap:10px; flex:1 1 220px; min-width:0;
    padding:6px 12px; border-radius:999px;
    background:var(--field); border:1px solid var(--field-line);
    box-shadow:var(--lg-inset); cursor:text;
  }
  .mt-search input {
    width:100%; min-width:0; padding:2px 0; font-size:12.5px;
    background:transparent; border:0; box-shadow:none; color:var(--text);
  }
  .mt-search input:focus { background:transparent; border:0; box-shadow:none; outline:none; }
  .mt-search input::placeholder { color:var(--muted); }
  .mt-filters {
    display:flex; align-items:center; gap:5px; flex:0 0 auto;
    min-width:0; max-width:100%;
  }
  .map-telemetry .mt-chip {
    display:inline-flex; align-items:center; gap:6px; flex:0 0 auto;
    padding:5px 10px; border-radius:999px; font-size:10.5px; font-weight:700;
    background:var(--control); color:var(--text);
    border:1px solid var(--glass-line); box-shadow:none; white-space:nowrap;
  }
  .mt-chip-count {
    display:inline-flex; align-items:center; justify-content:center;
    min-width:18px; padding:1px 5px; border-radius:999px;
    font-size:9.5px; font-weight:800; line-height:1.25;
    background:var(--accent-soft); color:var(--accent);
    border:1px solid var(--accent-line);
  }
  .map-telemetry .mt-chip.active .mt-chip-count {
    background:rgba(255,255,255,.22); color:var(--accent-ink);
    border-color:rgba(255,255,255,.35);
  }
  .map-telemetry .mt-chip:hover {
    background:var(--surface-hover); color:var(--text);
    border-color:var(--glass-line); transform:none;
  }
  .map-telemetry .mt-chip.active,
  .map-telemetry .mt-chip.active:hover {
    background:var(--accent); color:var(--accent-ink);
    border-color:var(--accent-line);
  }
  .mt-details { display:none; }
  .search-icon {
    width:11px; height:11px; flex:0 0 auto; position:relative;
    border:2px solid var(--accent); border-radius:50%; box-shadow:none;
  }
  .search-icon::after {
    content:''; position:absolute; width:2px; height:6px; right:-3px; bottom:-4px;
    background:var(--accent); transform:rotate(-45deg); border-radius:2px;
  }
  .map-count {
    font-size:11px; font-weight:700; color:var(--accent);
    background:var(--accent-soft); border-radius:999px; padding:3px 8px;
    white-space:nowrap;
  }
  .device-sidebar {
    top:82px; left:20px; bottom:96px; width:280px; padding:14px;
    display:flex; flex-direction:column;
  }
  .map-side-head {
    display:flex; justify-content:space-between; align-items:center;
    padding:2px 6px 10px; font-size:10.5px; letter-spacing:.12em;
    text-transform:uppercase; color:var(--muted);
  }
  .device-list {
    overflow:auto; display:flex; flex-direction:column; gap:6px;
    padding-right:2px; scrollbar-width:thin;
    scrollbar-color:rgba(120,140,165,.32) transparent;
  }
  .device-list::-webkit-scrollbar { width:6px; }
  .device-list::-webkit-scrollbar-thumb { background:rgba(120,140,165,.3); border-radius:999px; }
  .device-item {
    display:flex; align-items:center; gap:10px; width:100%; text-align:left;
    padding:9px 10px; border-radius:16px;
    background:rgba(255,255,255,.62); color:var(--text);
    border:1px solid transparent; box-shadow:none;
    font-size:inherit; font-weight:400;
    transition:background .18s ease, border-color .18s ease, transform .18s ease;
  }
  .device-item:hover { background:rgba(255,255,255,.8); transform:translateX(2px); }
  .device-item.selected {
    background:var(--accent-soft); border-color:var(--accent-line);
    box-shadow:0 6px 18px var(--accent-soft);
  }
  .device-main { display:flex; flex-direction:column; gap:2px; min-width:0; flex:1; }
  .device-main strong { font-size:13px; letter-spacing:-.01em; color:var(--text); }
  .device-main small {
    font-size:10px; color:var(--muted); overflow:hidden;
    text-overflow:ellipsis; white-space:nowrap;
  }
  .status-dot { width:9px; height:9px; border-radius:50%; flex:0 0 auto; }
  .status-dot.moving { background:#34c759; box-shadow:0 0 10px rgba(52,199,89,.7); }
  .status-dot.stopped { background:#ff9f0a; box-shadow:0 0 10px rgba(255,159,10,.6); }
  .status-dot.alarm { background:#ff453a; box-shadow:0 0 12px rgba(255,69,58,.7); }
  .status-dot.offline { background:#8e8e93; }
  .status-text { font-size:9.5px; font-weight:800; text-transform:uppercase; letter-spacing:.05em; }
  .status-text.moving { color:#1c7c34; }
  .status-text.stopped { color:#9a5b00; }
  .status-text.alarm { color:#c31d10; }
  .status-text.offline { color:var(--muted); }
  .map-empty { color:var(--muted); font-size:12px; padding:14px 6px; }
  .vehicle-card {
    top:auto; bottom:96px; right:20px; width:340px;
    max-height:calc(100% - 120px); overflow:auto; padding:18px;
    scrollbar-width:thin; scrollbar-color:rgba(120,72,40,.26) transparent;
  }
  .vehicle-card::-webkit-scrollbar { width:6px; }
  .vehicle-card::-webkit-scrollbar-thumb { background:rgba(120,140,165,.3); border-radius:999px; }
  .vehicle-head { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; }
  .vehicle-ident { min-width:0; }
  /* Il pulsante di compressione vive solo su schermo stretto: lo mostra
     la media query, qui resta nascosto e non altera il layout desktop. */
  .vehicle-collapse {
    display:none; align-items:center; justify-content:center;
    flex:0 0 auto; width:32px; height:32px; padding:0; border-radius:10px;
    background:var(--control); color:var(--muted);
    border:1px solid var(--glass-line); box-shadow:none; cursor:pointer;
  }
  /* Chiusura totale: solo su telefono, come il pulsante di compressione. */
  .vehicle-close {
    display:none; align-items:center; justify-content:center;
    flex:0 0 auto; width:32px; height:32px; padding:0; border-radius:10px;
    background:var(--control); color:var(--muted);
    border:1px solid var(--glass-line); box-shadow:none; cursor:pointer;
    font-size:18px; line-height:1;
  }
  .vehicle-collapse span {
    width:9px; height:9px; margin-top:-3px;
    border-right:2px solid currentColor; border-bottom:2px solid currentColor;
    transform:rotate(45deg); transition:transform .2s ease;
  }
  .vehicle-card:not(.collapsed) .vehicle-collapse span {
    margin-top:2px; transform:rotate(-135deg);
  }
  .vehicle-plate {
    font-size:24px; font-weight:800; letter-spacing:-.03em; color:var(--text);
  }
  .vehicle-model { font-size:11px; color:var(--muted); margin-top:4px; }
  .status-pill {
    font-size:9.5px; font-weight:800; text-transform:uppercase;
    letter-spacing:.06em; padding:6px 9px; border-radius:999px;
    background:rgba(120,120,128,.12); color:#5a5a5f;
    border:1px solid rgba(120,120,128,.2); white-space:nowrap;
  }
  .status-pill.moving { color:#1c7c34; border-color:rgba(52,199,89,.4); }
  .status-pill.stopped { color:#9a5b00; border-color:rgba(255,159,10,.4); }
  .status-pill.alarm { color:#c31d10; border-color:rgba(255,69,58,.45); }
  .status-pill.offline { color:var(--muted); border-color:rgba(120,120,128,.25); }
  .vehicle-grid {
    display:grid; grid-template-columns:repeat(3,1fr); gap:8px; margin-top:14px;
  }
  .vehicle-grid div {
    padding:9px 10px; border-radius:14px;
    background:var(--surface); border:1px solid var(--glass-line);
  }
  .vehicle-grid span {
    display:block; font-size:8.5px; text-transform:uppercase;
    letter-spacing:.08em; color:var(--muted);
  }
  .vehicle-grid strong {
    display:block; margin-top:3px; font-size:11.5px; color:var(--text);
  }
  .vehicle-address {
    margin-top:10px; padding:10px 12px; border-radius:14px;
    background:var(--surface);
    border:1px solid var(--glass-line);
  }
  .vehicle-address > span {
    display:block; font-size:8.5px; text-transform:uppercase;
    letter-spacing:.08em; color:var(--muted);
  }
  .vehicle-address strong {
    display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical;
    overflow:hidden; margin-top:4px; font-size:11px; line-height:1.45;
    color:var(--text); font-weight:500;
  }
  .vehicle-actions { margin-top:12px; flex-wrap:nowrap; }
  /* Il blocco azioni si nasconde con l'attributo, senza display inline. */
  .vehicle-card .vehicle-actions[hidden] { display:none; }
  .vehicle-actions button {
    flex:1; min-height:38px; padding:6px 8px; border-radius:12px;
    font-size:11px; font-weight:700;
    background:var(--control); color:var(--accent);
    border:1px solid var(--accent-line); box-shadow:none;
  }
  .vehicle-actions button:hover {
    background:#fff; color:var(--accent); border-color:var(--accent-line);
  }
  .vehicle-actions button.ok {
    background:var(--accent);
    color:var(--accent-ink); border-color:var(--accent-line); font-weight:700;
    box-shadow:0 8px 24px var(--accent-line);
  }
  .vehicle-actions button.active {
    background:var(--accent-soft); color:var(--accent);
    border-color:var(--accent-line);
  }
  /* L'eliminazione resta rossa: la regola sta dopo .vehicle-actions button,
     che ha la stessa specificita' e altrimenti vince. */
  .vehicle-actions button.danger {
    background:rgba(255,69,58,.12); color:#b42318;
    border-color:rgba(255,69,58,.42);
    box-shadow:none;
  }
  .vehicle-actions button.danger:hover {
    background:rgba(255,69,58,.2); color:#8f1710;
    border-color:rgba(255,69,58,.58);
  }
  body.dark .vehicle-actions button.danger {
    background:rgba(248,113,113,.16); color:#fda4af;
    border-color:rgba(251,113,133,.45);
  }
  body.dark .vehicle-actions button.danger:hover {
    background:rgba(248,113,113,.26); color:#fecdd3;
    border-color:rgba(251,113,133,.62);
  }
  /* Comandi del disegno area sopra la dock, non dietro. */
  .map-draw-actions {
    position:absolute; left:50%; top:64px; transform:translateX(-50%);
    z-index:620; display:flex; align-items:center; gap:8px;
    width:max-content; max-width:calc(100% - 24px);
    padding:8px 10px; border-radius:14px;
  }
  .map-draw-actions .sub { font-size:11px; white-space:nowrap; }
  .map-draw-actions button { padding:6px 10px; font-size:11.5px; }
  /* Durante il disegno i comandi mappa lasciano il posto a Salva/Annulla. */
  body.geofence-drawing .map-controls { display:none; }
  @media (max-width:640px) {
    .map-draw-actions {
      top:56px; gap:6px; padding:6px 8px; flex-wrap:nowrap; justify-content:center;
    }
    .map-draw-actions .sub { display:none; }
  }
  /* I comandi stanno in alto a destra, lontani dall'elenco mezzi e dalla
     barra telemetria. */
  .map-controls {
    top:18px; right:20px; left:auto; bottom:auto;
    display:flex; flex-wrap:wrap; align-items:center; justify-content:flex-end;
    gap:8px; padding:9px 12px; max-width:calc(100% - 400px);
    color:var(--muted);
  }
  .map-controls button {
    padding:6px 11px; font-size:11.5px; border-radius:10px;
    background:var(--control); color:var(--text);
    border:1px solid rgba(255,255,255,.5);
  }
  .map-controls button:hover { background:#fff; }
  .map-controls a { font-size:11px; color:var(--accent); text-decoration:none; }
  .map-controls a.disabled { color:var(--muted); opacity:.55; cursor:not-allowed; }
  .map-controls #map-note { font-size:10.5px; color:var(--muted); }
  /* Selettore Mappa/Satellite e traffico: compaiono solo con Google attivo. */
  .map-type-switch {
    display:inline-flex; align-items:center; gap:2px; padding:2px;
    border-radius:11px; background:rgba(0,0,0,.06);
  }
  .map-controls .map-type-switch button {
    border:0; background:transparent; box-shadow:none;
    padding:5px 9px; border-radius:8px; font-size:11px; color:var(--muted);
  }
  .map-controls .map-type-switch button.active {
    background:var(--accent); color:var(--accent-ink);
  }
  .map-controls #map-traffic.active {
    background:var(--accent); color:var(--accent-ink);
    border-color:var(--accent-line);
  }
  .map-under { max-width:1320px; margin:0 auto; padding:0 18px 16px; }
  .fleet-marker { filter:drop-shadow(0 2px 6px rgba(4,42,31,.38)); }
  .gps-route {
    filter:drop-shadow(0 0 6px var(--accent-line))
           drop-shadow(0 0 14px var(--accent-line));
  }
  .gps-marker-host { background:none; border:0; }
  .gps-marker {
    position:relative; width:38px; height:38px; border-radius:50%;
    display:grid; place-items:center; background:#fff;
    border:2.5px solid var(--state, #B4501A);
    box-shadow:0 0 16px var(--state, #B4501A), 0 5px 16px rgba(4,42,31,.38);
    transition:border-color .25s ease, box-shadow .25s ease, transform .2s ease;
  }
  .gps-marker:hover { transform:scale(1.08); }
  .gps-marker svg.gps-arrow {
    width:17px; height:17px; fill:var(--state, #B4501A);
    transition:transform .55s cubic-bezier(.2,.8,.2,1);
  }
  .gps-marker.selected {
    box-shadow:0 0 24px var(--accent-line), 0 5px 18px rgba(4,42,31,.38);
  }
  .gps-ping {
    position:absolute; inset:-9px; border-radius:50%;
    border:2px solid var(--accent); opacity:0; pointer-events:none;
  }
  .gps-marker.selected .gps-ping {
    animation:gpsPing 1.9s cubic-bezier(.2,.7,.2,1) infinite;
  }
  @keyframes gpsPing {
    0% { transform:scale(.55); opacity:.95; }
    70% { transform:scale(1.55); opacity:0; }
    100% { transform:scale(1.55); opacity:0; }
  }
  .history-stop { filter:drop-shadow(0 0 6px rgba(255,159,10,.75)); }
  .leaflet-popup-content-wrapper, .leaflet-popup-tip {
    background:var(--surface-solid); color:var(--text);
    border:1px solid var(--glass-line); border-radius:14px;
    box-shadow:var(--shadow-float);
    backdrop-filter:blur(16px) saturate(150%);
  }
  .leaflet-popup-content { margin:12px 14px; font-size:12px; }
  .leaflet-popup-content a { color:var(--accent); }
  .leaflet-container a.leaflet-popup-close-button { color:var(--muted); }
  .leaflet-bar a {
    background:var(--control); color:var(--text);
    border-color:var(--glass-line);
  }
  .leaflet-bar a:hover { background:#fff; }
  .leaflet-control-attribution {
    background:var(--surface-solid); color:var(--muted);
    border-radius:8px 0 0 0; padding:2px 6px;
  }
  .leaflet-control-attribution a { color:var(--accent); }
  .photo { overflow:hidden; border-radius:18px; }
  .photo img {
    display:block; width:100%; border-radius:18px; transition:transform .35s ease;
  }
  .photo:hover img { transform:scale(1.04); }

  /* Storico percorsi: player in vetro chiaro */
  body.history-mode .vehicle-card { display:none; }
  body.history-mode .map-controls { display:none; }
  body.history-mode .map-telemetry { display:none; }
  body.history-mode .device-sidebar .device-item:not(.selected) { display:none; }
  .playback-panel {
    left:50%; bottom:20px; transform:translateX(-50%);
    width:min(820px, calc(100% - 120px)); padding:16px 18px 13px;
    z-index:680;
    background:var(--surface);
    border:1px solid rgba(255,255,255,.6);
    border-top-color:rgba(255,255,255,.95);
    border-radius:20px;
    box-shadow:var(--shadow-float),
               inset 0 1px 0 rgba(255,255,255,.95);
    backdrop-filter:blur(16px) saturate(150%);
    -webkit-backdrop-filter:blur(16px) saturate(150%);
    color:var(--text);
  }
  .playback-panel[hidden] { display:none; }
  .playback-head { display:flex; align-items:center; gap:16px; flex-wrap:wrap; }
  .playback-ident { min-width:120px; }
  .playback-ident > span {
    display:block; font-size:8.5px; font-weight:800; text-transform:uppercase;
    letter-spacing:.12em; color:var(--accent);
  }
  .playback-ident > strong {
    display:block; margin-top:2px; font-size:20px; line-height:1.1;
    font-weight:800; letter-spacing:-.02em; color:var(--text);
  }
  .playback-kpis {
    display:grid; grid-template-columns:repeat(3, minmax(88px, 1fr));
    gap:8px; flex:1; min-width:280px;
  }
  .playback-kpis div {
    padding:7px 10px; border-radius:12px;
    background:var(--surface); border:1px solid var(--glass-line);
  }
  .playback-kpis span {
    display:block; font-size:8px; text-transform:uppercase;
    letter-spacing:.08em; color:var(--muted);
  }
  .playback-kpis strong {
    display:block; margin-top:2px; font-size:14px; font-weight:800;
    color:var(--text);
  }
  .playback-exit {
    min-height:34px; padding:7px 12px; border-radius:11px;
    font-size:10.5px; font-weight:700;
    background:var(--control); color:var(--accent);
    border:1px solid var(--accent-line);
  }
  .playback-exit:hover {
    background:rgba(255,69,58,.12); color:#c31d10;
    border-color:rgba(255,69,58,.3);
  }
  /* Di notte body.dark button impone testo e bordo neutri: l'uscita resta
     accento, con l'hover rosso leggibile sul fondo scuro. */
  body.dark .playback-exit {
    color:var(--accent); border-color:var(--accent-line);
  }
  body.dark .playback-exit:hover {
    background:rgba(255,69,58,.12); color:#fda4af;
    border-color:rgba(255,69,58,.3);
  }
  .playback-main { display:flex; align-items:center; gap:10px; margin-top:13px; }
  /* body.dark button (0,1,2) vince su .playback-play (0,1,0) e di notte
     spegne il riempimento accento. Due classi (0,2,0) bastano a superarlo e
     restano sotto la regola di focus (0,2,1), che così conserva l'anello.
     Vale anche per hover, che altrimenti tornerebbe al fondo "control". */
  .playback-panel .playback-play {
    flex:0 0 auto; width:44px; height:44px; border-radius:50%; padding:0;
    display:grid; place-items:center; font-size:15px; font-weight:900; line-height:1;
    background:var(--accent);
    border:1px solid var(--accent-line); color:var(--accent-ink);
    box-shadow:0 8px 22px var(--accent-line);
  }
  .playback-panel .playback-play:hover { background:var(--accent); filter:brightness(1.1); }
  .playback-speed {
    display:flex; gap:3px; padding:3px; border-radius:10px;
    background:rgba(255,255,255,.4); border:1px solid rgba(255,255,255,.65);
  }
  .playback-speed button {
    min-width:31px; min-height:28px; padding:3px 6px;
    border:0; border-radius:8px; background:transparent; box-shadow:none;
    color:var(--muted); font-size:10px; font-weight:800;
  }
  .playback-speed button:hover { color:var(--text); transform:none; }
  .playback-speed button.active {
    background:var(--accent-soft); color:var(--accent);
    box-shadow:inset 0 0 0 1px var(--accent-line);
  }
  /* Dentro la pastiglia velocità i tasti restano trasparenti anche di notte:
     il fondo generico li trasformerebbe in pillole annidate. */
  body.dark .playback-speed button:not(.active) {
    background:transparent; border-color:transparent; box-shadow:none;
    color:var(--muted);
  }
  body.dark .playback-speed button:not(.active):hover {
    background:transparent; color:var(--text); transform:none;
  }
  body.dark .playback-speed button.active:hover {
    background:var(--accent-soft); color:var(--accent); transform:none;
  }
  .playback-live {
    margin-left:auto; display:flex; flex-direction:column; gap:1px; text-align:right;
  }
  .playback-live strong {
    font-size:17px; color:var(--text); font-variant-numeric:tabular-nums;
  }
  .playback-live span { font-size:10px; font-weight:700; color:var(--accent); }
  .playback-slider {
    -webkit-appearance:none; appearance:none; width:100%; height:6px;
    margin:14px 0 8px; border-radius:999px; padding:0; outline:none; cursor:pointer;
    border:0; box-shadow:none;
    background:linear-gradient(90deg,var(--accent) var(--progress,0%),var(--field-line) var(--progress,0%));
  }
  .playback-slider::-webkit-slider-thumb {
    -webkit-appearance:none; appearance:none; width:16px; height:16px;
    border-radius:50%; background:#fff; border:2px solid var(--accent);
    box-shadow:0 2px 8px var(--accent-line);
  }
  .playback-slider::-moz-range-thumb {
    width:14px; height:14px; border-radius:50%; background:#fff;
    border:2px solid var(--accent); box-shadow:0 2px 8px var(--accent-line);
  }
  .playback-foot {
    display:flex; align-items:center; justify-content:space-between; gap:10px;
  }
  .playback-dates { display:flex; align-items:center; gap:5px; }
  .playback-dates button {
    min-height:27px; padding:4px 10px; border-radius:8px;
    font-size:10px; font-weight:700;
    background:rgba(255,255,255,.66); color:var(--muted);
    border:1px solid rgba(255,255,255,.7); box-shadow:none;
  }
  .playback-dates button:hover { color:var(--text); transform:none; }
  .playback-dates button.active {
    background:var(--accent-soft); color:var(--accent);
    border-color:var(--accent-line);
  }
  /* L'hover generico di notte spegnerebbe il chip attivo: si tiene l'accento. */
  body.dark .playback-dates button.active:hover {
    background:var(--accent-soft); color:var(--accent);
  }
  .playback-dates label {
    display:flex; align-items:center; gap:5px; font-size:9px; font-weight:700;
    text-transform:uppercase; letter-spacing:.05em; color:var(--muted);
  }
  .playback-dates input[type="date"] {
    width:120px; min-height:27px; padding:3px 6px; font-size:10px;
    background:var(--field); color:var(--text);
    border:1px solid rgba(255,255,255,.75); border-radius:8px;
    color-scheme:light;
  }
  .playback-foot > span { font-size:9px; color:var(--muted); white-space:nowrap; }

  /* Adattamenti */
  @media (min-width:1200px) {
    /* Sette card in 4+3: niente ultima riga con due card e spazio vuoto. */
    .kpis { grid-template-columns:repeat(4, minmax(0, 1fr)); }
    /* I gruppi da tre restano a piena larghezza invece di lasciare una cella vuota. */
    .kpis:has(> .kpi:nth-child(3):last-child) {
      grid-template-columns:repeat(3, minmax(0, 1fr));
    }
  }
  @media (max-width:1400px) {
    .topbar { gap:10px; padding:11px 16px; }
    .topbar-right { gap:6px; }
    .token-group input { width:120px; flex-basis:120px; }
    .audio-label { display:none; }
    .topbar-right button { padding:7px 11px; }
  }
  @media (max-width:1280px) {
    /* Il chip prodotto lascia spazio alla pillola con il ruolo utente. */
    .topbar .brand-product { display:none; }
  }
  @media (max-width:1180px) {
    /* Sotto questa soglia resta solo il pallino: niente orologio ne' larghe
       inutili, cosi' il marchio e i comandi restano puliti. */
    .topbar-center { flex:0 0 auto; }
    .topbar-center .sync-clock { display:none; }
    .topbar-center .status-pill {
      padding:5px; gap:0; background:transparent;
      border-color:transparent; box-shadow:none;
    }
    .topbar-center .has-tooltip::before {
      left:auto; right:8px; transform:rotate(45deg);
    }
    .topbar-center .has-tooltip::after {
      left:auto; right:0; transform:translateY(-4px);
    }
    .topbar-center .has-tooltip:hover::after,
    .topbar-center .has-tooltip:focus-visible::after,
    .topbar-center .has-tooltip:focus-within::after { transform:translateY(0); }
  }
  @media (max-width:1100px) {
    .menu-toggle { display:inline-flex; align-items:center; }
    .sidebar {
      position:fixed; top:0; bottom:0; left:0; height:100vh; height:100dvh;
      width:min(88vw,320px); z-index:1300; margin:0;
      overflow-y:auto; -webkit-overflow-scrolling:touch; overscroll-behavior:contain;
      background:var(--surface-solid);
      border-right:1px solid var(--glass-line); border-radius:0 24px 24px 0;
      box-shadow:var(--shadow-float);
      transform:translateX(-102%); transition:transform .22s ease;
    }
    .sidebar.open { transform:none; }
    .side-close { display:inline-flex; }
    #side-scrim {
      position:fixed; inset:0; z-index:1290; background:rgba(9,10,12,.32);
      backdrop-filter:blur(6px); -webkit-backdrop-filter:blur(6px);
    }
    #side-scrim.open { display:block; }
  }
  @media (max-width:900px) {
    .grid2 { grid-template-columns:1fr; }
    /* Schermi stretti: il vetro pieno costa frame durante lo scroll. */
    [data-view="dashboard"] .panel,
    [data-view="dashboard"] .card,
    [data-view="dashboard"] .kpi {
      backdrop-filter:blur(10px) saturate(130%);
      -webkit-backdrop-filter:blur(10px) saturate(130%);
    }
    .topbar, .dock, .sidebar, .map-glass, .modal-card, .toast-item {
      backdrop-filter:blur(12px) saturate(130%);
      -webkit-backdrop-filter:blur(12px) saturate(130%);
    }
    .tab:not([data-view="dashboard"]) .panel,
    .tab:not([data-view="dashboard"]) .card,
    .tab:not([data-view="dashboard"]) .kpi {
      backdrop-filter:none; -webkit-backdrop-filter:none;
    }
    /* Topbar compatta: brand, pallino di stato e comandi sulla stessa riga;
       token e azioni passano nel menu a tendina. */
    .topbar { padding:10px 14px; gap:10px; }
    .topbar-sep { display:none; }
    .tools-toggle {
      display:inline-flex; align-items:center; justify-content:center;
      width:32px; height:32px; padding:0; border-radius:10px;
      font-size:17px; line-height:1; flex:0 0 auto;
    }
    .tools-menu {
      display:none; position:absolute; top:calc(100% + 8px); right:0; z-index:950;
      width:min(280px, calc(100vw - 24px)); padding:10px;
      flex-direction:column; align-items:stretch; gap:8px;
      background:var(--surface-solid); border:1px solid var(--glass-line);
      border-radius:16px; box-shadow:var(--shadow-float);
    }
    .tools-menu.open { display:flex; }
    .tools-menu .token-group { flex-direction:row; }
    .tools-menu .token-group input { width:100%; flex:1 1 auto; min-width:0; }
    .tools-menu .token-group button { width:auto; flex:0 0 auto; }
    .tools-menu .action-group { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:6px; }
    .tools-menu button {
      width:100%; justify-content:center; padding:8px 6px; font-size:11.5px;
    }
    /* Mappa mobile: un solo breakpoint (900px) per altezza, scheda mezzo,
       controlli e widget Leaflet, cosi' le regole non si sovrappongono. */
    .map-shell {
      height:350px !important; min-height:50vh; width:100%;
      margin:0 0 8px;
    }
    body.map-mode .map-shell { height:350px !important; min-height:50vh; }
    /* Elenco dispositivi come striscia orizzontale: libera la mappa. */
    .device-sidebar {
      left:12px; right:12px; top:8px; bottom:auto; width:auto;
      padding:8px 10px; border-radius:16px;
    }
    .device-sidebar .map-side-head { display:none; }
    .device-sidebar .device-list {
      flex-direction:row; overflow-x:auto; overflow-y:hidden; gap:6px;
      scrollbar-width:none;
    }
    .device-sidebar .device-list::-webkit-scrollbar { display:none; }
    .device-sidebar .device-item {
      flex:0 0 auto; width:auto; min-width:168px; padding:7px 9px;
    }
    .device-sidebar .device-item:hover { transform:none; }
    /* Scheda mezzo comprimibile: chiusa resta una barra con targa e stato,
       aperta scorre sopra i controlli senza coprirli. */
    /* La barra telemetria riassume il mezzo: i dettagli si aprono da li' e
       scorrono sopra la mappa, chiusi restano fuori dai piedi. */
    .vehicle-card {
      display:none; top:auto; left:12px; right:12px; bottom:150px;
      width:auto; max-height:calc(100% - 250px); padding:10px 12px;
      border-radius:18px; overflow-y:auto; overscroll-behavior:contain;
      z-index:1001;
    }
    .vehicle-card:not(.collapsed) { display:block; padding:12px 14px 10px; }
    .vehicle-card .vehicle-head { align-items:center; gap:8px; cursor:pointer; }
    .vehicle-card:not(.collapsed) .vehicle-head { cursor:default; }
    .vehicle-card .vehicle-head .status-pill { margin-left:auto; }
    .vehicle-collapse { display:inline-flex; }
    /* Unica classe di stato: .collapsed chiude la scheda nella barra. */
    .vehicle-card.collapsed .vehicle-model,
    .vehicle-card.collapsed .vehicle-detail { display:none; }
    .vehicle-plate { font-size:20px; }
    /* L'indirizzo resta nella scheda desktop: qui la mappa lo mostra gia'. */
    .vehicle-address { display:none; }
    .vehicle-grid { gap:6px; margin-top:8px; }
    .vehicle-grid div { padding:6px 7px; }
    .vehicle-grid strong { font-size:11px; }
    /* Azioni su una riga scorrevole: la scheda resta bassa sulla mappa. */
    .vehicle-actions {
      flex-wrap:nowrap; overflow-x:auto; gap:6px; scrollbar-width:none;
    }
    .vehicle-actions::-webkit-scrollbar { display:none; }
    .vehicle-actions button {
      flex:0 0 auto; min-height:34px; padding:5px 12px;
      font-size:10.5px; white-space:nowrap;
    }
    /* Controlli in una riga scorrevole appoggiata al bordo della mappa. */
    .map-telemetry {
      left:12px; right:12px; bottom:10px;
      flex-wrap:wrap; gap:8px 10px; padding:9px 12px;
      border-radius:16px;
    }
    /* La riga del mezzo resta da sola; ricerca e filtri occupano la riga
       successiva e vanno a capo solo se lo spazio non basta. */
    .mt-main { order:1; flex:1 1 100%; gap:10px; }
    .mt-vehicle { order:1; flex:1 1 120px; }
    .mt-speed { order:2; margin-left:auto; }
    .mt-details {
      order:3; display:inline-flex; align-items:center; justify-content:center;
      min-height:30px; padding:4px 10px; border-radius:999px;
      font-size:10.5px; font-weight:700;
      background:var(--control); color:var(--accent);
      border:1px solid var(--accent-line); box-shadow:none;
    }
    .mt-search { order:2; flex:1 1 150px; padding:5px 10px; }
    .mt-search input { font-size:12px; }
    .mt-filters {
      order:3; flex:0 0 auto; overflow-x:auto; scrollbar-width:none;
    }
    .mt-filters::-webkit-scrollbar { display:none; }
    .map-telemetry .mt-chip { flex:0 0 auto; min-height:30px; padding:5px 10px; font-size:10px; }
    .map-count { font-size:10px; padding:2px 6px; }
    .map-controls {
      left:10px; right:10px; top:76px; bottom:auto; max-width:none;
      padding:5px 7px; gap:6px; flex-wrap:nowrap; overflow-x:auto;
      scrollbar-width:none;
    }
    .map-controls::-webkit-scrollbar { display:none; }
    .map-controls > * { flex:0 0 auto; }
    .map-controls button {
      padding:5px 9px; font-size:10.5px; white-space:nowrap;
    }
    .map-controls a { font-size:10.5px; white-space:nowrap; }
    .map-controls #map-note { display:none; }
    /* Zoom e attribuzione (entrambi in basso a destra) salgono in una riga
       sopra la barra del mezzo, fuori dai controlli della mappa. */
    .map-shell .leaflet-bottom.leaflet-right {
      bottom:150px; left:10px; right:10px;
      display:flex; align-items:center; justify-content:flex-end; gap:6px;
    }
    .map-shell .leaflet-control-zoom { margin:0; order:2; }
    .map-shell .leaflet-control-attribution {
      margin:0; order:1; font-size:9px; line-height:1.2; padding:1px 5px;
    }
    .map-under { padding:0 10px 110px; }
    /* SOC: filtri rapidi scorrevoli e allarmi come schede leggibili. */
    .soc-filters {
      display:flex; gap:6px; margin:10px 0 2px; padding-bottom:2px;
      overflow-x:auto; scrollbar-width:none;
    }
    .soc-filters::-webkit-scrollbar { display:none; }
    .soc-chip {
      flex:0 0 auto; display:inline-flex; align-items:center; gap:6px;
      min-height:34px; padding:6px 11px; border-radius:999px;
      font-size:11px; font-weight:700; white-space:nowrap;
      background:var(--control); color:var(--text);
      border:1px solid var(--glass-line); box-shadow:none;
    }
    .soc-chip.active {
      background:var(--accent); color:var(--accent-ink);
      border-color:var(--accent-line);
    }
    .soc-chip-count {
      min-width:18px; padding:0 5px; border-radius:999px;
      background:rgba(0,0,0,.1); font-size:10px; text-align:center;
    }
    .soc-chip.active .soc-chip-count { background:rgba(255,255,255,.28); }
    /* Tabelle con righe a scheda: una sola regola per allarmi e snapshot. */
    .table-cards thead { display:none; }
    .table-cards, .table-cards tbody { display:block; width:100%; }
    .table-cards tr {
      display:block; margin-bottom:8px; padding:10px 12px;
      border-radius:16px; background:var(--surface);
      border:1px solid var(--glass-line);
    }
    .table-cards tr:hover { background:var(--surface); }
    .table-cards td {
      display:flex; gap:10px; justify-content:space-between; align-items:baseline;
      padding:3px 0; border:0; font-size:12px;
    }
    .table-cards td::before {
      content:attr(data-label); flex:0 0 84px;
      font-size:9px; font-weight:700; letter-spacing:.07em;
      text-transform:uppercase; color:var(--muted);
    }
    .table-cards td[data-label="Dettaglio"] { align-items:flex-start; flex-wrap:wrap; }
    .table-cards td[data-label="Impronta"] { align-items:center; }
    .table-cards td.cell-actions { display:block; padding-top:8px; }
    .table-cards td.cell-actions::before { display:none; }
    .table-cards .actions-grid {
      display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:6px;
    }
    .table-cards .actions-grid > * {
      width:100%; min-height:40px; display:inline-flex;
      align-items:center; justify-content:center; text-align:center;
      font-size:11.5px;
    }
    /* Report ESG: barra rapida con pulsanti a piena larghezza. */
    .report-quick { align-items:stretch; }
    .report-quick-actions { width:100%; }
    .report-quick-actions button { flex:1 1 0; min-height:42px; font-size:12px; }
    body.history-mode .device-sidebar { display:none; }
    body.history-mode .leaflet-control-zoom { display:none; }
    .playback-panel {
      left:8px; right:8px; bottom:78px; transform:none;
      width:auto; padding:12px 12px 9px; border-radius:20px;
    }
    .playback-head {
      display:grid; grid-template-columns:minmax(0, 1fr) auto;
      gap:7px 8px; align-items:center;
    }
    .playback-ident { min-width:0; }
    .playback-ident > strong {
      font-size:17px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
    }
    .playback-kpis {
      grid-column:1 / -1; grid-row:2; width:100%;
      grid-template-columns:repeat(3, minmax(0, 1fr)); min-width:0; gap:5px;
    }
    .playback-kpis div { padding:5px 6px; min-width:0; }
    .playback-kpis span {
      font-size:7px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
    }
    .playback-kpis strong {
      font-size:12px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
    }
    .playback-exit {
      grid-column:2; grid-row:1; margin-left:0; padding:6px 8px;
      font-size:9px; white-space:nowrap;
    }
    .playback-main {
      display:grid; grid-template-columns:auto minmax(0, 1fr) auto;
      gap:6px; margin-top:10px; align-items:center;
    }
    .playback-play { width:40px; height:40px; }
    .playback-speed { justify-self:start; }
    .playback-speed button { min-width:22px; min-height:24px; padding:2px 3px; font-size:8.5px; }
    .playback-live { margin-left:0; min-width:0; }
    .playback-live strong { font-size:13px; white-space:nowrap; }
    .playback-live span { font-size:8px; white-space:nowrap; }
    .playback-slider { margin:10px 0 7px; }
    .playback-foot { display:block; }
    .playback-foot > span { display:none; }
    .playback-dates { flex-wrap:wrap; gap:4px; }
    .playback-dates button { padding:3px 8px; font-size:9px; }
    .playback-dates label { font-size:0; gap:0; }
    .playback-dates input[type="date"] { width:108px; font-size:9px; }
  }
  @media (max-width:720px) {
    .emergency-hud { top:auto; bottom:98px; padding:13px 14px; }
    [data-view="dashboard"] .panel,
    [data-view="dashboard"] .card,
    [data-view="dashboard"] .kpi {
      backdrop-filter:blur(6px) saturate(120%);
      -webkit-backdrop-filter:blur(6px) saturate(120%);
    }
    .emergency-hud strong { font-size:17px; }
    .emergency-actions button { font-size:11px; padding:7px 10px; }
    .topbar { margin:10px 10px 0; padding:10px 12px; top:8px; }
    main { margin:14px auto; padding:0 12px 32px; }
    .panel { padding:14px; border-radius:24px; }
    .kpis { grid-template-columns:repeat(2, minmax(0, 1fr)); }
    .kpi { padding:13px 14px; }
    .kpi .value { font-size:21px; }
    /* Dock ancorato ai due bordi: nessun centraggio che possa spingerlo
       fuori viewport; le sezioni scorrono dentro la barra. */
    .dock {
      left:8px; right:8px; transform:none; max-width:none;
      bottom:8px; padding:6px 8px;
    }
    .dock button { padding:6px 10px; font-size:11px; }
  }
  /* Telefono stretto (<=640px): mappa alta e comandi confinati ai bordi.
     La scheda mezzo resta una barra compatta, chiudibile del tutto con la
     ×; zoom e attribuzione salgono in colonna sul bordo destro. Il centro
     della mappa resta libero per marker, pan e HUD degli allarmi. */
  @media (max-width:640px) {
    /* Topbar su una riga: brand, pallino di stato e comandi rapidi.
       Token, Salva, Aggiorna, Password ed Esci vivono nel menu a tendina,
       quindi non occupano spazio sopra la mappa. */
    .topbar {
      margin:8px 8px 0; padding:8px 10px; gap:8px; top:6px;
      border-radius:16px;
    }
    .topbar-left { overflow:hidden; }
    .topbar-right { gap:4px; }
    .quick-controls { gap:4px; }
    .brand { flex:1 1 auto; min-width:0; gap:8px; overflow:hidden; }
    .brand-text { min-width:0; flex:1 1 auto; }
    .brand h1 {
      font-size:13.5px; max-width:100%; white-space:nowrap;
      overflow:hidden; text-overflow:ellipsis;
    }
    .brand .sub, .brand-product { display:none; }
    .brand-tip, .brand-badge, .brand-build { display:none; }
    .brand-mark { width:24px; height:24px; flex:0 0 24px; border-radius:8px; }
    .menu-toggle { flex:0 0 auto; padding:5px 9px; font-size:14px; }
    .topbar .theme-toggle, .topbar .tools-toggle {
      width:30px; height:30px; padding:0; border-radius:9px;
      font-size:15px; line-height:1; flex:0 0 auto;
    }
    .topbar .tools-audio {
      height:30px; padding:0 8px; border-radius:9px; font-size:12px;
    }
    .sync-clock { font-size:11px; }
    /* Solo l'ora: la data completa resta nel tooltip della pillola. */
    .sync-clock .sync-date { display:none; }
    .tools-menu { width:min(240px, calc(100vw - 16px)); }
    /* L'altezza lascia fuori topbar compatta e dock: cosi' i controlli in
       basso restano cliccabili senza scrollare la pagina. */
    .map-shell, body.map-mode .map-shell {
      height:calc(100vh - 156px) !important;
      height:calc(100dvh - 156px) !important;
      min-height:360px;
    }
    /* Striscia flotta a una riga: targa e stato, IMEI nascosto. */
    .device-sidebar {
      top:6px; left:8px; right:8px; padding:4px 6px; border-radius:12px;
    }
    .device-sidebar .device-list { gap:4px; }
    .device-sidebar .device-item {
      min-width:0; padding:5px 8px; gap:6px; border-radius:10px;
    }
    .device-sidebar .device-item small { display:none; }
    .device-sidebar .device-main strong { font-size:12px; }
    .device-sidebar .status-text { font-size:8px; letter-spacing:0; }
    /* Barra mezzo: 40px circa, subito sopra i controlli. */
    .vehicle-card {
      left:8px; right:8px; bottom:138px; padding:6px 10px;
      border-radius:14px; max-height:calc(100% - 240px);
    }
    .map-telemetry {
      left:8px; right:8px; bottom:8px; padding:7px 10px; gap:6px 8px;
    }
    .mt-search { flex:1 1 120px; padding:4px 9px; }
    .mt-filters { gap:4px; }
    .mt-heading { width:30px; height:30px; }
    .mt-ident strong { font-size:13px; }
    .mt-speed strong { font-size:20px; }
    .mt-limit { padding:2px 6px; font-size:9px; }
    .map-telemetry .mt-chip { min-height:28px; padding:3px 8px; font-size:9.5px; }
    .vehicle-card.collapsed { overflow:hidden; }
    .vehicle-card.collapsed .vehicle-model { display:none; }
    .vehicle-card .vehicle-head { gap:6px; }
    .vehicle-collapse, .vehicle-close {
      width:28px; height:28px; border-radius:8px;
    }
    .vehicle-close { display:inline-flex; }
    .vehicle-plate { font-size:16px; line-height:1.1; }
    .vehicle-card .vehicle-head .status-pill { font-size:8.5px; padding:4px 7px; }
    .vehicle-card:not(.collapsed) { padding:10px 12px 8px; }
    /* Chiusura totale: la scheda sparisce finche' non si riseleziona un mezzo. */
    .vehicle-card.closed { display:none; }
    .map-controls {
      left:8px; right:8px; top:52px; bottom:auto; padding:3px 6px; gap:5px;
      border-radius:12px; min-height:34px;
    }
    .map-controls button {
      min-height:26px; padding:3px 8px; font-size:10px; border-radius:8px;
    }
    .map-controls a { font-size:10px; }
    /* Zoom e attribuzione in colonna sul bordo destro, sopra la barra
       del mezzo: non invadono il centro della mappa. */
    .map-shell .leaflet-bottom.leaflet-right {
      left:auto; right:8px; bottom:138px; width:auto;
      display:flex; flex-direction:column; align-items:flex-end; gap:4px;
    }
    .map-shell .leaflet-control-zoom { margin:0; order:1; }
    .map-shell .leaflet-control-zoom a {
      width:28px; height:28px; line-height:28px; font-size:15px;
    }
    .map-shell .leaflet-control-attribution {
      margin:0; order:2; max-width:calc(100vw - 120px);
      font-size:8px; line-height:1.2; padding:1px 4px;
    }
    .map-under { padding:0 10px 150px; }
    /* HUD allarmi al centro: non copre barra mezzo ne' controlli. */
    .emergency-hud {
      top:50%; bottom:auto; transform:translate(-50%,-50%);
      width:calc(100vw - 24px); padding:12px 14px; border-radius:18px;
      animation:none;
    }
    .emergency-hud strong { font-size:16px; }
    .emergency-detail { font-size:11px; }
    .emergency-actions { margin-top:8px; }
  }
  @media (prefers-reduced-motion:reduce) {
    .map-glass, .kpi, button, .photo img, .device-item,
    .skeleton-glass, .kpi .value.skeleton-value, .kpi.card-alert-active {
      transition:none; animation:none;
    }
    .gps-marker.selected .gps-ping { animation:none; opacity:.7; }
    .gps-marker svg.gps-arrow, .mt-heading svg { transition:none; }
  }
"""


LOGIN_CSS = BASE_CSS + """
  body {
    display:grid; place-items:center; align-content:center; padding:24px;
    min-height:100vh; min-height:100svh;
  }
  /* Nessuna animazione d'ingresso: la card e' dipinta subito, senza attese. */
  .card {
    width:100%; max-width:390px; padding:30px;
  }
  /* ===== Glass Orb: disco di vetro convesso =====
     La lente e' un oggetto sospeso sopra la pagina: tinta densa per tenere il
     testo sopra AA, filo speculare --lg-pill-rim, rilievo interno e tre ombre
     direzionali (contatto, stacco, alone). Il diametro e' limitato anche
     dall'altezza, cosi' resta un cerchio e non un ovale. */
  .card.glass-login-orb {
    position:relative; isolation:isolate;
    max-width:none; min-height:0;
    width:min(480px, calc(100vw - 32px), calc(100svh - 48px));
    aspect-ratio:1 / 1;
    padding:clamp(26px, 5.4vw, 46px);
    border-radius:50%;
    display:flex; align-items:center; justify-content:center;
    border:1px solid transparent;
    background-color:var(--lg-fill-float);
    background-image:linear-gradient(var(--lg-fill-float),var(--lg-fill-float)), var(--lg-pill-rim);
    background-origin:border-box;
    background-clip:padding-box, border-box;
    box-shadow:
      4px 3px 5px rgba(28,39,58,.08),
      10px 28px 58px -22px rgba(28,39,58,.22),
      6px 56px 96px -42px rgba(28,39,58,.32),
      inset 0 1px 0 rgba(255,255,255,.98),
      inset 0 -34px 60px -44px rgba(28,39,58,.2);
    backdrop-filter:var(--lg-blur);
    -webkit-backdrop-filter:var(--lg-blur);
  }
  /* Riflesso della lente: luce in alto a sinistra, tinta calda in basso a
     destra. Solo gradienti sopra il vetro, nessuna immagine. */
  .card.glass-login-orb::before {
    content:""; position:absolute; inset:0; border-radius:inherit;
    pointer-events:none; z-index:0;
    background:
      radial-gradient(120% 72% at 26% -8%, rgba(255,255,255,.56), rgba(255,255,255,0) 60%),
      radial-gradient(96% 64% at 78% 108%, rgba(150,175,205,.2), rgba(150,175,205,0) 64%);
  }
  body.dark .card.glass-login-orb {
    box-shadow:
      4px 3px 6px rgba(0,0,0,.42),
      10px 30px 62px -22px rgba(0,0,0,.55),
      6px 58px 100px -42px rgba(0,0,0,.7),
      inset 0 1px 0 rgba(255,255,255,.22),
      inset 0 -34px 60px -44px rgba(0,0,0,.75);
  }
  body.dark .card.glass-login-orb::before {
    background:
      radial-gradient(120% 72% at 26% -8%, rgba(255,255,255,.18), rgba(255,255,255,0) 60%),
      radial-gradient(96% 64% at 78% 108%, rgba(255,154,77,.16), rgba(255,154,77,0) 64%);
  }

  /* Il contenuto vive dentro la corda minima del cerchio: 302px su un disco da
     480 lasciano margine a ogni altezza, quindi nessun testo esce dalla lente. */
  .login-orb-inner {
    position:relative; z-index:1;
    width:100%; max-width:302px; margin:0 auto;
    display:flex; flex-direction:column; text-align:center;
  }
  .login-eyebrow {
    display:flex; align-items:center; justify-content:center; gap:8px;
    font-size:9.5px; font-weight:800; letter-spacing:.22em;
    text-transform:uppercase; color:var(--muted);
  }
  /* Stessa etichetta della topbar: versione e commit breve della build in uso,
     visibile gia' prima dell'accesso. */
  .login-build {
    padding:2px 8px; border-radius:999px; flex:0 0 auto;
    border:1px solid var(--line); color:var(--muted);
    font-size:9.5px; font-weight:700; letter-spacing:.04em;
    text-transform:none; white-space:nowrap;
  }
  .login-commit {
    font-family:ui-monospace,SFMono-Regular,Menlo,monospace;
    color:var(--accent);
  }
  .card.glass-login-orb h1 {
    font-size:23px; line-height:1.2; margin:6px 0 0; font-weight:700;
    letter-spacing:-.015em;
  }
  .login-orb-head .sub { font-size:11.5px; margin:6px 0 0; color:var(--muted); }

  .login-field { margin-top:clamp(12px, 2.2vh, 17px); text-align:left; }
  .login-orb-inner label {
    display:block; margin:0 0 5px; font-size:9.5px; font-weight:700;
    text-transform:uppercase; letter-spacing:.12em; color:var(--muted);
  }
  .login-orb-inner input[type="text"],
  .login-orb-inner input[type="password"] {
    width:100%; padding:10px 13px; font-size:14px; border-radius:14px;
    background:var(--field); color:var(--text);
  }
  .login-secret { position:relative; }
  .login-orb-inner .login-secret input { padding-right:46px; }
  .card .login-secret-toggle {
    position:absolute; top:50%; right:5px;
    width:34px; height:34px; padding:0; margin:0;
    display:grid; place-items:center;
    transform:translateY(-50%);
    border-radius:50%; border:1px solid transparent;
    background:transparent; color:var(--muted);
    box-shadow:none; cursor:pointer;
  }
  .card .login-secret-toggle:hover {
    background:var(--lg-pill-fill-active); color:var(--text);
    transform:translateY(-50%); box-shadow:none;
  }
  .card .login-secret-toggle:active { transform:translateY(-50%) scale(.94); }
  body.dark .card .login-secret-toggle {
    background:transparent; color:var(--muted);
    border-color:transparent; box-shadow:none;
  }
  body.dark .card .login-secret-toggle:hover {
    background:var(--lg-pill-fill-active); color:var(--text);
  }
  .login-eye { display:block; }
  .login-eye-off {
    display:none; fill:none; stroke:currentColor; stroke-width:1.7;
    stroke-linecap:round;
  }
  .login-secret-toggle[aria-pressed="true"] .login-eye-open { display:none; }
  .login-secret-toggle[aria-pressed="true"] .login-eye-off { display:block; }

  /* Ricordami: interruttore in vetro, cursore convesso e riempimento d'accento
     quando e' attivo (la stessa tinta del pulsante principale). */
  .login-remember { margin-top:clamp(12px, 2.2vh, 16px); }
  .login-orb-inner .login-switch {
    display:inline-flex; align-items:center; gap:9px; margin:0;
    padding:4px 6px; border-radius:999px;
    font-size:11.5px; font-weight:600; letter-spacing:0; line-height:1.35;
    text-transform:none; color:var(--text); cursor:pointer;
  }
  .login-switch input {
    position:absolute; width:1px; height:1px; margin:0; opacity:0;
    clip-path:inset(50%); pointer-events:none;
  }
  .login-switch-track {
    position:relative; flex:0 0 auto; display:inline-block;
    width:40px; height:23px; border-radius:999px; border:1px solid transparent;
    background-color:var(--lg-pill-fill);
    background-image:linear-gradient(var(--lg-pill-fill),var(--lg-pill-fill)), var(--lg-pill-rim);
    background-origin:border-box; background-clip:padding-box, border-box;
    box-shadow:var(--lg-inset);
    transition:background-color .2s ease, box-shadow .2s ease;
  }
  .login-switch-knob {
    position:absolute; top:2px; left:2px; width:17px; height:17px;
    border-radius:50%; background:var(--surface-flat);
    box-shadow:0 1px 3px rgba(28,39,58,.32), inset 0 1px 0 rgba(255,255,255,.9);
    transition:transform .22s cubic-bezier(.32,.72,.24,1), background-color .2s ease;
  }
  .login-switch input:checked + .login-switch-track {
    background-color:var(--accent); background-image:none;
    border-color:var(--accent-line);
    box-shadow:0 4px 12px var(--accent-line), inset 0 1px 0 rgba(255,255,255,.28);
  }
  .login-switch input:checked + .login-switch-track .login-switch-knob {
    transform:translateX(17px); background:var(--accent-ink);
  }
  .login-switch input:focus-visible + .login-switch-track {
    outline:2px solid var(--accent); outline-offset:3px;
  }

  /* Azione principale: pillola piena d'accento (5,1:1 nel giorno, 8,8:1 di
     notte) per staccare dai campi in vetro. */
  .card.glass-login-orb .login-submit {
    width:100%; margin-top:clamp(14px, 2.6vh, 19px); padding:13px 18px;
    border-radius:999px; font-size:14px; font-weight:800; letter-spacing:.01em;
    background:var(--accent); color:var(--accent-ink);
    border:1px solid var(--accent-line);
    box-shadow:0 10px 24px var(--accent-line), inset 0 1px 0 rgba(255,255,255,.32);
  }
  .card.glass-login-orb .login-submit:hover {
    background:var(--accent); filter:brightness(1.04); transform:translateY(-1px);
  }
  .card.glass-login-orb .login-submit:active { transform:translateY(0) scale(.995); }

  #error {
    color:#B00015; font-size:12px; line-height:1.35; margin-top:10px;
    min-height:0;
  }
  body.dark #error { color:#FFB4BE; }
  #error:empty { display:none; }
  .login-foot { margin-top:12px; font-size:11.5px; }
  .login-foot a { color:var(--accent); font-weight:600; text-decoration:none; }
  .login-foot a:hover { text-decoration:underline; }

  /* Mobile: la curva diventa uno squircle morbido, senza vincolo di altezza:
     i campi restano comodi e non c'e' overflow orizzontale. */
  @media (max-width:440px) {
    body { padding:16px; }
    /* Sotto i 440px il cerchio si apre in un box fluido: larghezza piena fino
       a 420px, centrato, angoli morbidi e padding orizzontale comodo. Nessun
       vincolo di proporzione, cosi' i campi respirano anche a 390px. */
    .card.glass-login-orb {
      width:100%; max-width:420px; margin:0 auto;
      aspect-ratio:auto; border-radius:38px;
      padding:32px 20px;
    }
    .login-orb-inner { max-width:none; }
    .login-orb-inner input[type="text"],
    .login-orb-inner input[type="password"] { font-size:16px; }
    .card.glass-login-orb h1 { font-size:22px; }
  }

  @media (prefers-reduced-motion:reduce) {
    .card .login-secret-toggle, .login-switch-track, .login-switch-knob,
    .card.glass-login-orb .login-submit { transition:none !important; }
    .card .login-secret-toggle:hover,
    .card.glass-login-orb .login-submit:hover { transform:none !important; }
    .card .login-secret-toggle { transform:translateY(-50%) !important; }
    .card .login-secret-toggle:active { transform:translateY(-50%) !important; }
  }
  /* Trasparenza ridotta: la lente diventa una superficie piena del tema, con
     il bordo dichiarato e senza riflesso. */
  @media (prefers-reduced-transparency:reduce) {
    .card.glass-login-orb {
      background-color:var(--surface-flat) !important;
      background-image:none !important;
      border-color:var(--glass-line) !important;
      box-shadow:var(--glass-shadow-soft) !important;
      backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
    }
    .card.glass-login-orb::before { display:none; }
    .login-switch-track {
      background-color:var(--surface-flat-hover) !important;
      background-image:none !important;
      border-color:var(--glass-line) !important;
    }
    .login-switch input:checked + .login-switch-track {
      background-color:var(--accent) !important;
    }
  }
  @supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))) {
    .card.glass-login-orb {
      background-color:var(--surface-solid);
      background-image:none;
      border-color:var(--glass-line);
    }
  }
"""


REPORT_CSS = BASE_CSS + """
  main {
    display:flex; flex-direction:column; gap:16px;
    max-width:1040px; margin:22px auto 60px; padding:0 20px;
  }
  .kpis { grid-template-columns:repeat(4, 1fr); gap:12px; }
  .kpi { padding:16px; }
  .kpi .value { font-size:24px; }
  code { word-break:break-all; font-size:11.5px; }
  #status { color:var(--muted); }
  @media (max-width:720px) {
    .kpis { grid-template-columns:repeat(2, 1fr); }
    main { padding:0 12px; }
    .panel table { display:block; overflow-x:auto; white-space:nowrap; }
    .panel th, .panel td { padding:8px 6px; font-size:11px; }
    .panel td code { font-size:10.5px; word-break:normal; }
  }
  @media print {
    header, button, a { display:none; }
    main { margin:0; max-width:none; padding:0; gap:12px; }
    .kpis { grid-template-columns:repeat(4, 1fr); }
    .panel, .card, .kpi {
      background:#fff; box-shadow:none; border:1px solid #dfe4ea;
      padding:0 0 14px; border-radius:0; backdrop-filter:none;
    }
    .kpi { padding:12px; border-radius:8px; }
  }
"""


VERIFY_CSS = BASE_CSS + """
  main {
    display:flex; flex-direction:column; gap:16px;
    max-width:860px; margin:22px auto 60px; padding:0 20px;
  }
  label {
    display:block; margin:12px 0 6px; font-size:11px;
    text-transform:uppercase; letter-spacing:.4px; color:var(--muted);
  }
  input[type=file] {
    width:100%; padding:14px; font-size:13px; cursor:pointer;
    background:rgba(255,255,255,.82); border:1px dashed rgba(120,140,165,.38);
  }
  input[type=file]:hover { border-color:var(--accent); }
  .drop {
    margin-top:10px; padding:22px; border-radius:16px; text-align:center;
    color:var(--muted); background:rgba(255,255,255,.62);
    border:2px dashed rgba(120,140,165,.28);
  }
  .drop.on { border-color:var(--accent); color:var(--accent); background:var(--accent-soft); }
  th { width:34%; }
  td { word-break:break-word; }
  tr:last-child td, tr:last-child th { border-bottom:none; }
  .note { border-left:3px solid rgba(120,140,165,.3); padding:6px 0 6px 12px; margin-top:14px; }
  #error { color:#b00015; min-height:18px; }
  ul { margin:6px 0 0 18px; padding:0; }
  li { margin:3px 0; }
"""


EXPIRED_CSS = BASE_CSS + """
  body { display:grid; place-items:center; padding:24px; }
  .card { width:100%; max-width:420px; padding:28px; }
  .card h1 { font-size:17px; margin:0 0 8px; }
  .card p { color:var(--muted); font-size:13px; margin:6px 0; }
"""


# ===== Liquid Glass / rifrazione reale (Ciclo D) =====
# Un solo materiale per card KPI, pannelli, pannelli laterali, tabelle e
# superfici flottanti. Non tocca display, padding, posizionamento ne'
# dimensioni: agisce solo su sfondo, bordo e filtri, quindi flexbox e grid
# restano identici. Viene accodato a ogni foglio per vincere sui fondi
# dichiarati nelle sezioni, che arrivano dopo BASE_CSS.
LIQUID_GLASS_CSS = """
  /* I defs del filtro non devono entrare nel flusso: come figlio diretto del
     body creavano una riga di grid a altezza zero e, con lo spazio libero
     distribuito tra le righe, spingevano in basso il contenuto centrato
     (login e pagina scaduta). */
  .lg-refract-defs {
    position:absolute; width:0; height:0; overflow:hidden;
    pointer-events:none;
  }
  /* Tinta + filo di luce: il bordo resta di 1px, ma il colore arriva da un
     gradiente in background-clip (padding-box per il riempimento, border-box
     per il filo), cosi' lo spessore ottico non cambia il layout. */
  .panel, .card, .kpi,
  [data-view="dashboard"] .panel,
  [data-view="dashboard"] .card,
  [data-view="dashboard"] .kpi {
    border-color:transparent;
    background-color:var(--lg-fill);
    background-image:linear-gradient(var(--lg-fill),var(--lg-fill)), var(--lg-rim);
    background-origin:border-box;
    background-clip:padding-box, border-box;
    box-shadow:var(--lg-shadow), var(--lg-bevel);
    backdrop-filter:var(--lg-blur);
    -webkit-backdrop-filter:var(--lg-blur);
  }
  .panel:hover, .card:hover, .kpi:hover,
  [data-view="dashboard"] .panel:hover,
  [data-view="dashboard"] .card:hover,
  [data-view="dashboard"] .kpi:hover {
    background-color:var(--lg-fill-hover);
    background-image:linear-gradient(var(--lg-fill-hover),var(--lg-fill-hover)), var(--lg-rim);
    box-shadow:var(--lg-shadow-hover), var(--lg-bevel);
  }
  /* Superfici che fluttuano sopra contenuto arbitrario (sidebar, mappa,
     dialoghi): tinta piu' densa per non perdere contrasto durante lo scroll. */
  header, .topbar, .sidebar, .side-results, .map-glass,
  .modal-card, .command-card, .playback-panel,
  body.dark .sidebar, body.dark .command-card {
    border-color:transparent;
    background-color:var(--lg-fill-float);
    background-image:linear-gradient(var(--lg-fill-float),var(--lg-fill-float)), var(--lg-rim);
    background-origin:border-box;
    background-clip:padding-box, border-box;
    box-shadow:var(--lg-shadow-float), var(--lg-bevel);
    backdrop-filter:var(--lg-blur);
    -webkit-backdrop-filter:var(--lg-blur);
  }
  .map-glass:hover {
    background-color:var(--lg-fill-float-hover);
    background-image:linear-gradient(var(--lg-fill-float-hover),var(--lg-fill-float-hover)), var(--lg-rim);
    box-shadow:var(--lg-shadow-float), var(--lg-bevel);
  }
  /* Tabelle principali: un velo di vetro sopra il pannello e il filo di luce
     sulla prima riga di intestazione, senza toccare celle e bordi dei dati. */
  .panel table, .card table, .tab table {
    background-color:var(--lg-table-fill);
    border-radius:14px;
  }
  .panel tr:first-child th, .card tr:first-child th, .tab tr:first-child th {
    box-shadow:inset 0 1px 0 var(--lg-highlight);
  }
  /* Voce attiva della sidebar: la tinta dell'accento portava il testo a
     4,4:1 sul vetro chiaro; una velatura piu' leggera riporta il rapporto
     sopra AA senza cambiare colore al marchio. */
  body:not(.dark) .side-nav button.active {
    background:rgba(255,154,77,.12);
    border-color:var(--accent-line);
  }
  /* Etichette di gruppo della sidebar: erano al 55% di opacita' (2,6:1 sul
     vetro chiaro). Il 82% le porta a 4,75:1 giorno e 7,4:1 notte. */
  .side-group-title { color:rgba(120,72,40,.82); }
  body.dark .side-group-title { color:rgba(199,209,224,.78); }

  /* Rifrazione: solo i motori che disegnano un filtro SVG nel backdrop.
     Chromium accetta url() in backdrop-filter; Safari e Firefox convalidano
     la sintassi ma scartano l'intera dichiarazione, blur compreso, quindi
     l'extra e' confinato al motore che lo rende davvero. Il filtro SVG
     (feDisplacementMap) e' inserito nella pagina; la classe di <html> e'
     aggiunta dallo script solo quando il nodo esiste. */
  @supports (-webkit-app-region: inherit) {
    @media (prefers-reduced-motion:no-preference) {
      @media (prefers-reduced-transparency:no-preference) {
        html.lg-refract-ready header,
        html.lg-refract-ready .topbar,
        html.lg-refract-ready .sidebar,
        html.lg-refract-ready .panel,
        html.lg-refract-ready .map-glass,
        html.lg-refract-ready .playback-panel,
        html.lg-refract-ready .modal-card,
        html.lg-refract-ready .command-card,
        html.lg-refract-ready [data-view="dashboard"] .panel,
        html.lg-refract-ready [data-view="dashboard"] .card {
          backdrop-filter:blur(20px) saturate(150%) url(#lg-refract);
          -webkit-backdrop-filter:blur(20px) saturate(150%) url(#lg-refract);
        }
      }
    }
  }

  /* Senza backdrop-filter resta il materiale pieno, mai un buco trasparente. */
  @supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))) {
    .panel, .card, .kpi, header, .topbar, .sidebar, .side-results, .map-glass,
    .modal-card, .command-card, .playback-panel,
    [data-view="dashboard"] .panel, [data-view="dashboard"] .card, [data-view="dashboard"] .kpi {
      background-color:var(--surface-solid);
      background-image:none;
      border-color:var(--glass-line);
      box-shadow:var(--glass-shadow-soft);
    }
  }
  /* Trasparenza ridotta: il vetro torna opaco e il bordo ritrova la linea,
     altrimenti il border-color trasparente del materiale lascerebbe l'orlo
     senza contorno. */
  @media (prefers-reduced-transparency:reduce) {
    .panel, .card, .kpi, header, .topbar, .sidebar, .side-results, .map-glass,
    .modal-card, .command-card, .playback-panel,
    [data-view="dashboard"] .panel, [data-view="dashboard"] .card, [data-view="dashboard"] .kpi {
      background-image:none !important;
      border-color:var(--glass-line) !important;
      box-shadow:var(--glass-shadow-soft) !important;
    }
    .panel:hover, .card:hover, .kpi:hover, .map-glass:hover,
    [data-view="dashboard"] .panel:hover, [data-view="dashboard"] .card:hover, [data-view="dashboard"] .kpi:hover {
      box-shadow:var(--glass-shadow-soft) !important;
    }
  }
  /* ===== Famiglia di componenti Liquid Glass =====
     Classi pubbliche usate dai template: .glass-panel e .glass-card per i
     contenuti, .glass-modal per i dialoghi sopra lo scrim, .glass-pill per i
     selettori a segmento e .glass-button per i comandi rapidi. Le regole
     coprono anche i selettori storici (.panel, .card, .kpi, .map-glass,
     .command-card, .playback-panel, .playback-speed, .soc-filters): nessuna
     vista resta fuori dal linguaggio anche senza modifiche al markup.
     Qui non si toccano display, larghezze o padding di layout, solo tinta,
     filo di luce, rilievo e profondità. */
  .glass-panel, .glass-card { border-radius:24px; }
  .glass-panel, .glass-card {
    border:1px solid transparent; color:var(--text);
    background-color:var(--lg-fill);
    background-image:linear-gradient(var(--lg-fill),var(--lg-fill)), var(--lg-rim);
    background-origin:border-box;
    background-clip:padding-box, border-box;
    box-shadow:var(--lg-shadow), var(--lg-bevel);
    backdrop-filter:var(--lg-blur);
    -webkit-backdrop-filter:var(--lg-blur);
  }
  .glass-panel:hover, .glass-card:hover {
    background-color:var(--lg-fill-hover);
    background-image:linear-gradient(var(--lg-fill-hover),var(--lg-fill-hover)), var(--lg-rim);
    box-shadow:var(--lg-shadow-hover), var(--lg-bevel);
  }
  /* Sopra la mappa o uno scrim la tinta è più densa: dietro il vetro scorre
     contenuto che cambia, il contrasto del testo no. */
  .glass-modal, .map-shell .glass-panel {
    border:1px solid transparent; color:var(--text);
    background-color:var(--lg-fill-float);
    background-image:linear-gradient(var(--lg-fill-float),var(--lg-fill-float)), var(--lg-rim);
    background-origin:border-box;
    background-clip:padding-box, border-box;
    box-shadow:var(--lg-shadow-float), var(--lg-bevel);
    backdrop-filter:var(--lg-blur);
    -webkit-backdrop-filter:var(--lg-blur);
  }
  .glass-modal { border-radius:26px; }
  /* Rifrazione: stesso filtro SVG del resto del materiale, solo sui motori
     che disegnano davvero un filtro nel backdrop. */
  @supports (-webkit-app-region: inherit) {
    @media (prefers-reduced-motion:no-preference) {
      @media (prefers-reduced-transparency:no-preference) {
        html.lg-refract-ready .glass-panel,
        html.lg-refract-ready .glass-card,
        html.lg-refract-ready .glass-modal,
        html.lg-refract-ready .glass-upload-wrapper,
        html.lg-refract-ready .card.glass-login-orb {
          backdrop-filter:blur(20px) saturate(150%) url(#lg-refract);
          -webkit-backdrop-filter:blur(20px) saturate(150%) url(#lg-refract);
        }
      }
    }
  }

  /* Pillole: contenitore a rilievo concavo (ombra interna in alto) con filo
     di luce; i comandi interni diventano il "cursore" convesso del segmento. */
  .glass-pill, .playback-speed, .playback-dates, .soc-filters {
    display:inline-flex; flex-wrap:wrap; align-items:center; gap:3px;
    padding:3px; border-radius:999px; border:1px solid transparent;
    background-color:var(--lg-pill-fill);
    background-image:linear-gradient(var(--lg-pill-fill),var(--lg-pill-fill)), var(--lg-pill-rim);
    background-origin:border-box;
    background-clip:padding-box, border-box;
    box-shadow:var(--lg-shadow-pill), var(--lg-inset);
    vertical-align:middle;
  }
  .playback-speed, .playback-dates { flex-wrap:nowrap; }
  .glass-pill > button, .playback-speed button, .playback-dates button {
    border-radius:999px; border-color:transparent; box-shadow:none;
    background:transparent; backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  .glass-pill > button:hover, .playback-speed button:hover, .playback-dates button:hover {
    background:var(--lg-pill-fill-active); color:var(--text); transform:none;
  }
  .glass-pill > button.active, .glass-pill > button[aria-pressed="true"],
  .playback-speed button.active, .playback-dates button.active,
  body.dark .playback-speed button.active,
  body.dark .playback-dates button.active,
  body.dark .playback-dates button.active:hover {
    color:var(--accent); border-color:transparent;
    background-color:var(--lg-pill-fill-active);
    background-image:linear-gradient(var(--lg-pill-fill-active),var(--lg-pill-fill-active)), var(--lg-pill-rim);
    background-origin:border-box;
    background-clip:padding-box, border-box;
    box-shadow:var(--lg-shadow-pill), inset 0 1px 0 rgba(255,255,255,.9);
    transform:none;
  }
  /* Di notte il cursore bianco al 18% lasciava il testo d'accento a 3,9:1:
     sotto AA. Il segmento attivo usa una tinta calda d'accento, che riporta
     il rapporto a 6,2:1 mantenendo il colore di stato. */
  body.dark .glass-pill > button.active,
  body.dark .glass-pill > button[aria-pressed="true"],
  body.dark .playback-speed button.active,
  body.dark .playback-dates button.active,
  body.dark .playback-dates button.active:hover {
    color:var(--accent);
    background-color:rgba(255,154,77,.16);
    background-image:none;
    box-shadow:inset 0 0 0 1px var(--accent-line), inset 0 1px 0 rgba(255,255,255,.14);
  }
  /* I chip degli allarmi restano pillole anche fuori dal breakpoint mobile,
     ma conservano il riempimento d'accento quando sono attivi. */
  .soc-chip { border-radius:999px; }
  .soc-filters .soc-chip { background:transparent; border-color:transparent; box-shadow:none; }
  .soc-filters .soc-chip.active {
    background:var(--accent); color:var(--accent-ink);
    border-color:transparent;
    box-shadow:0 6px 16px var(--accent-line), inset 0 1px 0 rgba(255,255,255,.35);
  }
  /* Filtri allarmi: restano dentro la card anche quando i chip non ci
     stanno, scorrendo in orizzontale nel proprio contenitore. Il display
     flex vince sull'inline-flex della famiglia pillole, che altrimenti
     prende la larghezza del contenuto e sfonda la viewport. */
  @media (max-width:900px) {
    .soc-filters {
      display:flex; width:100%; max-width:100%; min-width:0;
      flex-wrap:nowrap; overflow-x:auto; overscroll-behavior-x:contain;
      -webkit-overflow-scrolling:touch; scrollbar-width:none;
    }
    .soc-filters::-webkit-scrollbar { display:none; }
  }

  /* Comandi rapidi: pillola a rilievo convesso, pressione che rientra nel
     vetro invece di spostare il contenuto. */
  .glass-button {
    border-radius:999px; border:1px solid transparent;
    background-color:var(--control);
    background-image:linear-gradient(var(--control),var(--control)), var(--lg-pill-rim);
    background-origin:border-box;
    background-clip:padding-box, border-box;
    box-shadow:var(--lg-shadow-pill), inset 0 1px 0 rgba(255,255,255,.9);
    backdrop-filter:blur(10px) saturate(140%);
    -webkit-backdrop-filter:blur(10px) saturate(140%);
    transition:transform .15s ease, box-shadow .15s ease, background-color .15s ease;
  }
  .glass-button:hover {
    background-color:var(--control-hover);
    background-image:linear-gradient(var(--control-hover),var(--control-hover)), var(--lg-pill-rim);
    transform:translateY(-1px);
  }
  .glass-button:active { transform:translateY(1px) scale(.985); box-shadow:var(--lg-inset); }
  body.dark .glass-button {
    background-color:var(--control);
    background-image:linear-gradient(var(--control),var(--control)), var(--lg-pill-rim);
  }
  body.dark .glass-button:hover {
    background-color:var(--control-hover);
    background-image:linear-gradient(var(--control-hover),var(--control-hover)), var(--lg-pill-rim);
  }

  /* Gerarchia tipografica: il dato in contrasto pieno, l'etichetta su un solo
     tono attenuato (--muted). Sulle tinte composte il tono resta 5,9:1 nel
     tema giorno e 7,2:1 nel notte: nessun testo scende sotto AA introdotto
     qui; non si usano opacità più basse per le etichette. */
  .kpi .value, .glass-card .value, .glass-panel .value,
  .playback-kpis strong, .playback-live strong { color:var(--text); font-weight:800; letter-spacing:-.02em; }
  .kpi .label, .glass-card .label, .glass-panel .label, th,
  .playback-kpis span, .playback-dates label, .side-group-title {
    color:var(--muted);
  }

  /* Tabelle e viste amministrative: filo di luce sull'intestazione e angoli
     arrotondati, senza toccare celle, bordi dei dati o larghezze. */
  .panel table, .card table, .tab table, .glass-panel table {
    border-radius:18px;
    box-shadow:inset 0 0 0 1px var(--lg-highlight);
  }
  .tab table thead th:first-child { border-top-left-radius:14px; }
  .tab table thead th:last-child { border-top-right-radius:14px; }

  /* HUD della mappa: gruppo zoom verticale in vetro, con i due tasti divisi
     da una linea sottile invece che dal bordo bianco di Leaflet. */
  .leaflet-control-zoom.leaflet-bar {
    border:1px solid transparent; border-radius:16px; overflow:hidden;
    background-color:var(--lg-fill-float);
    background-image:linear-gradient(var(--lg-fill-float),var(--lg-fill-float)), var(--lg-rim);
    background-origin:border-box;
    background-clip:padding-box, border-box;
    box-shadow:var(--lg-shadow-float), var(--lg-bevel);
    backdrop-filter:var(--lg-blur);
    -webkit-backdrop-filter:var(--lg-blur);
  }
  .leaflet-control-zoom.leaflet-bar a {
    width:34px; height:34px; line-height:34px;
    background:transparent; color:var(--text); font-weight:700;
    border-bottom:1px solid var(--glass-line);
  }
  .leaflet-control-zoom.leaflet-bar a:last-child { border-bottom:0; }
  .leaflet-control-zoom.leaflet-bar a:hover { background:var(--lg-fill-float-hover); }

  /* Isole fluttuanti e palette: raggio più ampio, campo a pillola e tasto
     di scelta rapida in vetro. */
  .command-card { border-radius:28px; }
  #command-input {
    border-radius:999px; border-color:var(--glass-line);
    background:var(--field); box-shadow:var(--lg-inset);
  }
  .command-kbd {
    border-radius:999px; border:1px solid var(--glass-line);
    background-color:var(--lg-pill-fill); color:var(--muted);
    box-shadow:var(--lg-inset);
  }

  /* Playback storico: barra fluttuante con traccia trasparente incassata e
     cursore in vetro smussato; il riempimento d'accento è il progresso. */
  .playback-slider {
    height:9px; margin:15px 0 9px; border-radius:999px;
    background-color:var(--lg-table-fill);
    background-image:linear-gradient(90deg, var(--accent) var(--progress,0%), transparent var(--progress,0%));
    box-shadow:var(--lg-inset);
  }
  .playback-slider::-webkit-slider-thumb {
    -webkit-appearance:none; appearance:none; width:20px; height:20px;
    border-radius:50%; border:2px solid var(--accent);
    background:radial-gradient(circle at 34% 28%, #fff 0 40%, rgba(255,255,255,.74) 72%, rgba(255,255,255,.52) 100%);
    box-shadow:0 3px 10px rgba(64,36,18,.28), inset 0 -2px 4px rgba(255,255,255,.55);
  }
  .playback-slider::-moz-range-thumb {
    width:18px; height:18px; border-radius:50%; border:2px solid var(--accent);
    background:radial-gradient(circle at 34% 28%, #fff 0 40%, rgba(255,255,255,.74) 72%, rgba(255,255,255,.52) 100%);
    box-shadow:0 3px 10px rgba(64,36,18,.28), inset 0 -2px 4px rgba(255,255,255,.55);
  }

  /* Login e moduli: campi e comandi a pillola dentro le card di vetro. */
  .card > input, .card .row > input { border-radius:999px; }
  .card button { border-radius:999px; }

  /* ===== Upload Animation V2: pillola fluttuante dei campi file =====
     Il <label> generato dal modulo JS contiene il campo nativo (fuori dal
     flusso visivo ma focalizzabile) e tre parti: badge dell'estensione,
     nome troncato con ellissi e barra di avanzamento. Nessuna altezza fissa:
     la pillola cresce con il testo e resta a 999px. */
  .glass-upload-wrapper {
    position:relative;
    display:flex; align-items:center; gap:12px;
    width:100%; max-width:420px; margin:0;
    padding:9px 16px 9px 10px;
    border-radius:999px; border:1px solid transparent;
    background-color:var(--lg-upload-fill);
    background-image:linear-gradient(var(--lg-upload-fill),var(--lg-upload-fill)), var(--lg-pill-rim);
    background-origin:border-box;
    background-clip:padding-box, border-box;
    box-shadow:var(--lg-shadow-float), var(--lg-bevel);
    backdrop-filter:blur(20px) saturate(150%);
    -webkit-backdrop-filter:blur(20px) saturate(150%);
    color:var(--text); cursor:pointer;
    text-transform:none; letter-spacing:normal;
    font-size:12.5px; font-weight:500; line-height:1.35;
    transition:background-color .18s ease, box-shadow .18s ease, transform .18s ease, border-color .18s ease;
  }
  .glass-upload-wrapper:hover {
    background-color:var(--lg-upload-fill-hover);
    background-image:linear-gradient(var(--lg-upload-fill-hover),var(--lg-upload-fill-hover)), var(--lg-pill-rim);
    box-shadow:var(--lg-shadow-hover), var(--lg-bevel);
    transform:translateY(-1px);
  }
  .glass-upload-wrapper:active { transform:translateY(1px) scale(.995); }
  .glass-upload-wrapper:focus-within {
    outline:2px solid var(--accent); outline-offset:3px;
  }
  input.glass-upload-native {
    position:absolute; width:1px; height:1px; margin:-1px; padding:0;
    border:0; overflow:hidden; white-space:nowrap;
    clip:rect(0 0 0 0); clip-path:inset(50%);
    opacity:0; pointer-events:none;
  }
  .glass-upload-badge {
    flex:0 0 auto; display:inline-grid; place-items:center;
    min-width:50px; height:38px; padding:0 10px;
    border-radius:999px;
    background-color:var(--lg-upload-badge-bg); color:var(--lg-upload-badge-ink);
    font-size:10.5px; font-weight:800; letter-spacing:.08em;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.3), 0 4px 12px rgba(6,42,28,.22);
    transition:background-color .18s ease, color .18s ease;
  }
  .glass-upload-body {
    flex:1 1 auto; min-width:0;
    display:flex; flex-direction:column; gap:6px;
  }
  .glass-upload-line {
    display:flex; align-items:baseline; gap:10px; min-width:0;
  }
  .glass-upload-name {
    flex:1 1 auto; min-width:0;
    overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
    font-size:12.5px; font-weight:650; color:var(--text);
  }
  .glass-upload-state {
    flex:0 0 auto; white-space:nowrap;
    font-size:10.5px; font-weight:650; color:var(--muted);
    font-variant-numeric:tabular-nums;
  }
  .glass-upload-wrapper[data-state="busy"] .glass-upload-state,
  .glass-upload-wrapper[data-state="ok"] .glass-upload-state {
    color:var(--lg-upload-accent);
  }
  .glass-upload-wrapper[data-state="bad"] .glass-upload-state { color:var(--bad); }
  .glass-progress {
    position:relative; display:block; width:100%; height:6px;
    border-radius:999px; overflow:hidden;
    background-color:var(--lg-upload-track);
    box-shadow:var(--lg-inset);
  }
  .glass-progress-fill {
    position:absolute; top:0; bottom:0; left:0;
    width:var(--upload-progress,0%);
    border-radius:999px;
    background-image:var(--lg-upload-progress);
    box-shadow:inset 0 1px 0 rgba(255,255,255,.42), 0 0 12px rgba(15,122,78,.22);
    transition:width .22s cubic-bezier(.32,.72,.24,1);
  }
  .glass-upload-wrapper[data-state="busy"] .glass-progress-fill {
    background-image:linear-gradient(90deg, rgba(11,92,59,.34) 0%, rgba(104,186,142,.62) 50%, rgba(11,92,59,.34) 100%);
    background-size:200% 100%;
    animation:glass-upload-sheen 1.5s linear infinite;
  }
  body.dark .glass-upload-wrapper[data-state="busy"] .glass-progress-fill {
    background-image:linear-gradient(90deg, rgba(95,227,172,.3) 0%, rgba(200,246,226,.5) 50%, rgba(95,227,172,.3) 100%);
  }
  @keyframes glass-upload-sheen {
    from { background-position:100% 0; }
    to { background-position:-100% 0; }
  }
  @media (max-width:480px) {
    .glass-upload-wrapper { gap:9px; padding:8px 13px 8px 8px; max-width:none; }
    .glass-upload-badge { min-width:44px; height:34px; padding:0 8px; font-size:10px; }
  }

  /* Motion ridotto: si spengono transizioni e pressioni, non le informazioni. */
  @media (prefers-reduced-motion:reduce) {
    .glass-panel, .glass-card, .glass-modal, .glass-button, .glass-pill,
    .playback-speed button, .playback-dates button, .soc-chip,
    .glass-upload-wrapper, .glass-progress-fill {
      transition:none !important;
      animation:none !important;
    }
    .glass-button:hover, .glass-button:active { transform:none !important; }
    .glass-upload-wrapper:hover, .glass-upload-wrapper:active { transform:none !important; }
  }
  /* Trasparenza ridotta: i nuovi componenti tornano opachi, con il bordo del
     tema al posto del filo speculare. */
  @media (prefers-reduced-transparency:reduce) {
    .glass-panel, .glass-card, .glass-modal,
    .glass-pill, .playback-speed, .playback-dates, .soc-filters,
    .glass-upload-wrapper {
      background-color:var(--surface-flat) !important;
      background-image:none !important;
      border-color:var(--glass-line) !important;
      box-shadow:var(--glass-shadow-soft) !important;
      backdrop-filter:none !important;
      -webkit-backdrop-filter:none !important;
    }
    .glass-progress, .glass-progress-fill { box-shadow:none !important; }
    .glass-pill > button.active, .glass-pill > button[aria-pressed="true"],
    .playback-speed button.active, .playback-dates button.active {
      background-color:var(--surface-flat-hover) !important;
      background-image:none !important;
    }
    .leaflet-control-zoom.leaflet-bar {
      background-color:var(--surface-flat) !important;
      background-image:none !important;
      border-color:var(--glass-line) !important;
      backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
    }
    .playback-slider { box-shadow:none !important; }
  }
  @supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))) {
    .glass-panel, .glass-card, .glass-modal {
      background-color:var(--surface-solid);
      background-image:none;
      border-color:var(--glass-line);
      box-shadow:var(--glass-shadow-soft);
    }
    .glass-pill, .playback-speed, .playback-dates, .soc-filters,
    .glass-upload-wrapper {
      background-color:var(--surface-solid);
      background-image:none;
      border-color:var(--glass-line);
    }
  }

  @media print {
    .glass-panel, .glass-card, .glass-modal, .glass-pill, .glass-upload-wrapper {
      background:#fff !important; background-image:none !important;
      border-color:#dfe4ea !important; box-shadow:none !important;
      backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
    }
  }
  @media print {
    .panel, .card, .kpi, header, .topbar, .sidebar, .side-results, .map-glass,
    .modal-card, .command-card, .playback-panel {
      background-color:#fff !important;
      background-image:none !important;
      border-color:#dfe4ea !important;
      box-shadow:none !important;
      backdrop-filter:none !important;
      -webkit-backdrop-filter:none !important;
    }
    .panel table, .card table, .tab table { background-color:transparent; }
  }
"""

# ===== Revisione grafica 1.6.0 =====
# Cruscotto giorno/notte: sidebar persistente su desktop, card KPI con
# gradiente e micro-grafici, superfici chiare ghiaccio o scure profonde.
DASHBOARD_REDESIGN_CSS = """
  /* Giorno: Ice Fog luminoso, senza toni beige. */
  body:not(.dark) {
    --text:#101828; --muted:rgba(51,65,85,.78);
    --line:rgba(148,163,184,.22); --glass-line:rgba(148,163,184,.22);
    background:
      radial-gradient(900px 600px at 5% -10%, rgba(255,255,255,.98), transparent 58%),
      radial-gradient(760px 520px at 100% 0%, rgba(186,230,253,.48), transparent 60%),
      linear-gradient(150deg,#F4F6F9 0%,#EEF3F8 52%,#E7EEF6 100%) fixed;
    background-color:#F4F6F9;
  }
  /* Notte: fondo profondo #0B0D10 con superfici #111318 definite. */
  body.dark {
    --text:#F4F6FA; --muted:rgba(203,213,225,.76);
    --line:rgba(148,163,184,.18); --glass-line:rgba(255,255,255,.10);
    --surface:rgba(17,19,24,.88); --surface-hover:rgba(24,27,34,.95);
    --surface-solid:#111318; --surface-flat:#111318; --surface-flat-hover:#181B22;
    --field:rgba(11,13,17,.84); --field-line:rgba(148,163,184,.24);
    --control:rgba(24,27,34,.9); --control-hover:rgba(34,38,48,.98);
    background:
      radial-gradient(900px 580px at 12% -8%, rgba(16,185,129,.10), transparent 60%),
      radial-gradient(820px 520px at 98% 4%, rgba(249,115,22,.10), transparent 58%),
      linear-gradient(160deg,#0B0D10 0%,#111318 55%,#0B0D10 100%) fixed;
    background-color:#0B0D10;
  }

  /* Intestazione del cruscotto. */
  .dash-intro {
    display:flex; justify-content:space-between; align-items:flex-end;
    gap:14px; flex-wrap:wrap; padding:2px 2px 0;
  }
  .dash-kicker {
    display:block; font-size:10.5px; font-weight:800; letter-spacing:.14em;
    text-transform:uppercase; color:var(--accent);
  }
  .dash-title {
    margin:4px 0 0; font-size:clamp(23px,2.3vw,29px); line-height:1.1;
    font-weight:800; letter-spacing:-.035em; color:var(--text);
  }
  .dash-sub { margin:6px 0 0; font-size:12.5px; color:var(--muted); }
  .dash-live {
    display:inline-flex; align-items:center; gap:8px; padding:7px 12px;
    border-radius:999px; background:var(--surface); border:1px solid var(--glass-line);
    box-shadow:var(--glass-shadow-soft); color:var(--muted);
    font-size:11px; font-weight:700; white-space:nowrap;
  }
  .dash-live-dot {
    width:8px; height:8px; border-radius:50%; background:#10B981;
    box-shadow:0 0 0 4px rgba(16,185,129,.16), 0 0 12px rgba(16,185,129,.55);
  }

  /* Superfici del cruscotto: bordi delicati, ombre corte, gerarchia netta. */
  .tab[data-view="dashboard"] .panel {
    background-color:rgba(255,255,255,.86);
    background-image:linear-gradient(rgba(255,255,255,.90),rgba(255,255,255,.82)), var(--lg-rim);
    border-color:transparent; border-radius:24px;
    box-shadow:0 12px 30px rgba(15,23,42,.07), inset 0 1px 0 rgba(255,255,255,.96);
  }
  .tab[data-view="dashboard"] .panel:hover {
    background-color:rgba(255,255,255,.92);
    background-image:linear-gradient(rgba(255,255,255,.94),rgba(255,255,255,.88)), var(--lg-rim);
    box-shadow:0 18px 40px rgba(15,23,42,.10), inset 0 1px 0 rgba(255,255,255,.98);
  }
  body.dark .tab[data-view="dashboard"] .panel {
    background-color:#111318;
    background-image:linear-gradient(rgba(17,19,24,.94),rgba(13,15,20,.92)), var(--lg-rim);
    border-color:transparent;
    box-shadow:0 20px 44px rgba(0,0,0,.46), inset 0 1px 0 rgba(255,255,255,.07);
  }
  body.dark .tab[data-view="dashboard"] .panel:hover {
    background-color:#14171D;
    background-image:linear-gradient(rgba(20,23,29,.96),rgba(16,18,24,.94)), var(--lg-rim);
    box-shadow:0 24px 52px rgba(0,0,0,.55), inset 0 1px 0 rgba(255,255,255,.10);
  }
  .tab[data-view="dashboard"] .panel h2 {
    font-size:14.5px; font-weight:700; text-transform:none;
    letter-spacing:-.01em; color:var(--text); margin-bottom:12px;
  }

  /* Topbar: vetro pulito, bordo leggero, ombra contenuta. */
  body:not(.dark) .topbar {
    background-color:rgba(255,255,255,.86);
    background-image:linear-gradient(rgba(255,255,255,.92),rgba(255,255,255,.82)), var(--lg-rim);
    border-color:transparent;
    box-shadow:0 12px 30px rgba(15,23,42,.08), inset 0 1px 0 rgba(255,255,255,.96);
  }
  body.dark .topbar {
    background-color:rgba(17,19,24,.92);
    background-image:linear-gradient(rgba(17,19,24,.96),rgba(13,15,20,.90)), var(--lg-rim);
    border-color:transparent;
    box-shadow:0 20px 44px rgba(0,0,0,.52), inset 0 1px 0 rgba(255,255,255,.08);
  }

  /* ===== Card KPI colorate ===== */
  [data-view="dashboard"] .kpis { gap:16px; }
  .kpi.glass-card[data-tone="emerald"] { --kpi-a:#047857; --kpi-b:#0F766E; --kpi-glow:rgba(110,231,183,.50); }
  .kpi.glass-card[data-tone="teal"] { --kpi-a:#155E75; --kpi-b:#0E7490; --kpi-glow:rgba(103,232,249,.48); }
  .kpi.glass-card[data-tone="coral"] { --kpi-a:#C2410C; --kpi-b:#BE123C; --kpi-glow:rgba(253,186,116,.55); }
  .kpi.glass-card[data-tone="amber"] { --kpi-a:#92400E; --kpi-b:#B45309; --kpi-glow:rgba(253,224,71,.50); }
  .kpi.glass-card[data-tone="lime"] { --kpi-a:#166534; --kpi-b:#4D7C0F; --kpi-glow:rgba(190,242,100,.48); }
  .kpi.glass-card[data-tone="rose"] { --kpi-a:#9F1239; --kpi-b:#BE123C; --kpi-glow:rgba(251,113,133,.52); }
  .kpi.glass-card[data-tone="crimson"] { --kpi-a:#881337; --kpi-b:#BE123C; --kpi-glow:rgba(253,164,175,.50); }
  body.dark .kpi.glass-card[data-tone="emerald"] { --kpi-a:#064E3B; --kpi-b:#0F766E; --kpi-glow:rgba(52,211,153,.52); }
  body.dark .kpi.glass-card[data-tone="teal"] { --kpi-a:#164E63; --kpi-b:#0E7490; --kpi-glow:rgba(34,211,238,.48); }
  body.dark .kpi.glass-card[data-tone="coral"] { --kpi-a:#7C2D12; --kpi-b:#9F1239; --kpi-glow:rgba(251,146,60,.55); }
  body.dark .kpi.glass-card[data-tone="amber"] { --kpi-a:#78350F; --kpi-b:#92400E; --kpi-glow:rgba(250,204,21,.45); }
  body.dark .kpi.glass-card[data-tone="lime"] { --kpi-a:#14532D; --kpi-b:#3F6212; --kpi-glow:rgba(163,230,53,.48); }
  body.dark .kpi.glass-card[data-tone="rose"] { --kpi-a:#881337; --kpi-b:#9F1239; --kpi-glow:rgba(244,63,94,.55); }
  body.dark .kpi.glass-card[data-tone="crimson"] { --kpi-a:#7F1D1D; --kpi-b:#9F1239; --kpi-glow:rgba(251,113,133,.55); }

  .kpi.glass-card[data-tone] {
    position:relative; isolation:isolate; overflow:hidden;
    display:flex; flex-direction:column; min-height:176px;
    padding:18px 20px 16px; border-radius:24px;
    color:#FFFFFF; border:1px solid rgba(255,255,255,.26);
    background-color:var(--kpi-a);
    background-image:
      radial-gradient(120% 120% at 100% 0%, var(--kpi-glow) 0%, transparent 58%),
      linear-gradient(135deg, var(--kpi-a) 0%, var(--kpi-b) 100%);
    box-shadow:
      0 20px 36px -22px rgba(15,23,42,.44),
      0 4px 12px rgba(15,23,42,.08),
      inset 0 1px 0 rgba(255,255,255,.38),
      inset 0 -22px 32px -26px rgba(0,0,0,.22);
    backdrop-filter:blur(16px) saturate(140%);
    -webkit-backdrop-filter:blur(16px) saturate(140%);
    transition:transform .2s ease, box-shadow .2s ease, filter .2s ease;
  }
  .kpi.glass-card[data-tone]::after {
    content:""; position:absolute; inset:0; z-index:-1; pointer-events:none;
    background:linear-gradient(145deg, rgba(255,255,255,.16) 0%, rgba(255,255,255,0) 42%);
  }
  body.dark .kpi.glass-card[data-tone] {
    border-color:rgba(255,255,255,.16);
    box-shadow:
      0 24px 46px -20px rgba(0,0,0,.82),
      0 0 0 1px rgba(255,255,255,.04),
      inset 0 1px 0 rgba(255,255,255,.20),
      inset 0 -24px 34px -28px rgba(0,0,0,.55);
  }
  .kpi.glass-card[data-tone]:hover {
    background-color:var(--kpi-a);
    transform:translateY(-3px);
    filter:brightness(1.04) saturate(1.05);
    box-shadow:
      0 26px 44px -20px rgba(15,23,42,.50),
      0 6px 16px rgba(15,23,42,.10),
      inset 0 1px 0 rgba(255,255,255,.44),
      inset 0 -22px 32px -26px rgba(0,0,0,.22);
  }
  body.dark .kpi.glass-card[data-tone]:hover {
    background-color:var(--kpi-a);
    box-shadow:
      0 30px 54px -20px rgba(0,0,0,.88),
      0 0 28px -8px var(--kpi-glow),
      inset 0 1px 0 rgba(255,255,255,.24),
      inset 0 -24px 34px -28px rgba(0,0,0,.55);
  }
  .kpi.glass-card[data-tone]::before { display:none; }
  .kpi-head {
    display:flex; align-items:center; justify-content:space-between;
    gap:10px; margin-bottom:10px;
  }
  .kpi-icon {
    width:34px; height:34px; flex:0 0 34px; border-radius:12px;
    display:grid; place-items:center; color:#fff;
    background:rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.28);
    box-shadow:inset 0 1px 0 rgba(255,255,255,.35);
  }
  .kpi-icon svg { width:18px; height:18px; display:block; }
  .kpi-tag {
    padding:4px 9px; border-radius:999px; white-space:nowrap;
    background:rgba(255,255,255,.16); border:1px solid rgba(255,255,255,.24);
    color:rgba(255,255,255,.92); font-size:9.5px; font-weight:800;
    letter-spacing:.07em; text-transform:uppercase;
  }
  .kpi.glass-card[data-tone] .label {
    color:rgba(255,255,255,.88) !important; font-size:10.5px; font-weight:700;
    letter-spacing:.08em;
  }
  .kpi.glass-card[data-tone] .value {
    color:#FFFFFF !important; font-size:42px; line-height:1; font-weight:800;
    letter-spacing:-.045em; margin:4px 0 10px;
    text-shadow:0 2px 12px rgba(0,0,0,.18);
  }
  .kpi.glass-card[data-tone] .value.skeleton-value { color:transparent !important; }
  .kpi-spark {
    display:block; width:100%; height:34px; margin-top:auto;
    overflow:visible;
  }
  .kpi-spark .spark-fill { fill:rgba(255,255,255,.16); stroke:none; }
  .kpi-spark .spark-line {
    fill:none; stroke:rgba(255,255,255,.94); stroke-width:2;
    stroke-linecap:round; stroke-linejoin:round;
    vector-effect:non-scaling-stroke;
    filter:drop-shadow(0 2px 5px rgba(0,0,0,.20));
  }
  body.dark .kpi-spark .spark-line {
    stroke:#FFFFFF; filter:drop-shadow(0 0 7px rgba(255,255,255,.38));
  }
  .kpi-meter {
    height:5px; margin-top:9px; border-radius:999px; overflow:hidden;
    background:rgba(0,0,0,.20);
    box-shadow:inset 0 1px 2px rgba(0,0,0,.25);
  }
  .kpi-meter-fill {
    display:block; height:100%; width:0; border-radius:inherit;
    background:linear-gradient(90deg, rgba(255,255,255,.68), #FFFFFF);
    box-shadow:0 0 12px rgba(255,255,255,.45);
    transition:width .45s cubic-bezier(.32,.72,.24,1);
  }
  body.dark .kpi-meter-fill { box-shadow:0 0 14px rgba(255,255,255,.65); }
  .kpi.glass-card[data-tone="crimson"].card-alert-active {
    animation:pulseGlow 2.4s ease-in-out infinite;
    border-color:rgba(255,255,255,.56);
  }

  /* Su desktop largo: prima riga 4 card, seconda riga 3 card a piena larghezza. */
  @media (min-width:1200px) {
    #tab-dashboard > .tab-inner > .kpis {
      grid-template-columns:repeat(12, minmax(0, 1fr));
    }
    #tab-dashboard > .tab-inner > .kpis > .kpi { grid-column:span 3; }
    #tab-dashboard > .tab-inner > .kpis > .kpi:nth-child(n+5) { grid-column:span 4; }
  }

  /* ===== Sidebar persistente su desktop, dock solo su schermi stretti ===== */
  @media (min-width:1101px) {
    body { padding-bottom:24px; }
    .app-shell { align-items:flex-start; }
    body:not(.dark) .sidebar {
      background-color:rgba(255,255,255,.88);
      background-image:linear-gradient(rgba(255,255,255,.94),rgba(244,247,251,.88)), var(--lg-rim);
      border-color:transparent;
    }
    body.dark .sidebar {
      background-color:rgba(17,19,24,.96);
      background-image:linear-gradient(rgba(17,19,24,.97),rgba(11,13,17,.94)), var(--lg-rim);
      border-color:transparent;
    }
    .sidebar {
      position:sticky; top:0; left:auto; bottom:auto;
      flex:0 0 252px; width:252px; height:100vh; height:100dvh;
      margin:0; transform:none; border-radius:0 26px 26px 0;
      border-left:0; z-index:70; padding:20px 14px;
      box-shadow:12px 0 34px rgba(15,23,42,.07), inset 0 1px 0 rgba(255,255,255,.9);
    }
    body.dark .sidebar {
      box-shadow:14px 0 38px rgba(0,0,0,.44), inset 0 1px 0 rgba(255,255,255,.06);
    }
    .sidebar.open { transform:none; }
    .menu-toggle, .side-close { display:none !important; }
    #side-scrim { display:none !important; }
    .dock { display:none; }
    .topbar { margin:14px 24px 0; top:14px; border-radius:22px; }
    main { max-width:1440px; margin:20px auto 32px; padding:0 24px 32px; }
    body.map-mode main { padding-left:16px; padding-right:16px; }
    /* La sidebar riduce lo spazio della topbar: il centro mostra solo
       orologio e pallino, i chip secondari lasciano posto ai comandi. */
    .topbar .brand-product, .topbar .brand-badge { display:none; }
    .audio-label { display:none; }
    .topbar-right { gap:6px; }
    .token-group input { width:130px; flex-basis:130px; }
    .topbar-right button { padding:7px 11px; }
    .topbar-left .brand { flex:1 1 auto; }
    .topbar-left .brand-text { min-width:0; }
    body:not(.dark) .sidebar .side-nav button { color:#475569; }
    body:not(.dark) .sidebar .side-nav button.active {
      background:linear-gradient(90deg, rgba(20,184,166,.15), rgba(14,116,144,.05));
      border-color:rgba(13,148,136,.24); color:#0F172A;
      box-shadow:inset 3px 0 0 #0D9488;
    }
    body.dark .sidebar .side-nav button.active {
      background:linear-gradient(90deg, rgba(52,211,153,.16), rgba(14,116,144,.06));
      border-color:rgba(52,211,153,.28); color:#F8FAFC;
      box-shadow:inset 3px 0 0 #34D399;
    }
    .sidebar .side-nav button { border-radius:12px; padding:9px 11px; font-weight:600; }
  }
  /* Desktop stretto: comandi piu' compatti per lasciare spazio a marca,
     orologio e pallino di stato senza troncamenti ne' sovrapposizioni. */
  @media (min-width:1181px) and (max-width:1320px) {
    .token-group input { width:88px; flex-basis:88px; }
    .topbar-right button { padding:7px 8px; }
  }
  @media (max-width:720px) {
    .dash-intro { align-items:flex-start; }
    .dash-live { display:none; }
    .kpi.glass-card[data-tone] { min-height:158px; padding:14px 14px 13px; border-radius:20px; }
    .kpi.glass-card[data-tone] .value { font-size:33px; }
    .kpi-spark { height:28px; }
  }
  @media (prefers-reduced-motion:reduce) {
    .kpi.glass-card[data-tone], .kpi-meter-fill { transition:none; }
    .kpi.glass-card[data-tone]:hover { transform:none; }
  }
"""

# Login 1.6.0: scena ambientale luminosa e lente circolare davvero traslucida.
LOGIN_REDESIGN_CSS = """
  html { background:#0C1B2C; }
  body {
    position:relative; isolation:isolate; overflow-x:hidden;
    background:#0C1B2C !important; color:#FFFFFF;
  }
  .login-ambient {
    position:fixed; inset:0; z-index:-2; overflow:hidden; pointer-events:none;
    background:linear-gradient(180deg,#0B4F8A 0%,#FFB56F 55%,#12354A 100%);
  }
  .login-scene {
    display:block; width:100%; height:100%;
    transform:scale(1.04); filter:saturate(1.12) contrast(1.02);
  }
  .login-ambient::after {
    content:""; position:absolute; inset:0;
    background:
      radial-gradient(65% 55% at 50% 48%, rgba(7,17,34,.10) 0%, rgba(7,17,34,.20) 55%, rgba(7,17,34,.46) 100%),
      linear-gradient(180deg, rgba(6,18,35,.06), rgba(6,18,35,.30));
  }
  body.dark .login-ambient::after {
    background:
      radial-gradient(65% 55% at 50% 48%, rgba(4,10,22,.26) 0%, rgba(4,10,22,.42) 58%, rgba(4,10,22,.68) 100%),
      linear-gradient(180deg, rgba(3,8,18,.28), rgba(3,8,18,.54));
  }
  /* Lente circolare: tinta bianca al 14%, sfocatura 22px e bordo di luce. */
  .card.glass-login-orb {
    width:min(500px, calc(100vw - 32px), calc(100svh - 48px));
    padding:clamp(28px, 5.4vw, 48px);
    border-radius:50% !important;
    background:rgba(255, 255, 255, 0.14) !important;
    background-image:none !important;
    border:1px solid rgba(255, 255, 255, 0.35) !important;
    box-shadow:
      0 34px 86px rgba(4,12,26,.42),
      0 12px 28px rgba(4,12,26,.22),
      inset 0 1px 0 rgba(255,255,255,.52),
      inset 0 -30px 64px -42px rgba(255,255,255,.34) !important;
    backdrop-filter:blur(22px) saturate(140%) !important;
    -webkit-backdrop-filter:blur(22px) saturate(140%) !important;
    color:#FFFFFF;
  }
  .card.glass-login-orb::before {
    content:""; position:absolute; inset:0; border-radius:inherit;
    pointer-events:none; z-index:0;
    background:
      radial-gradient(120% 72% at 26% -8%, rgba(255,255,255,.42), rgba(255,255,255,0) 60%),
      radial-gradient(96% 64% at 78% 108%, rgba(255,255,255,.12), rgba(255,255,255,0) 64%),
      linear-gradient(145deg, rgba(255,255,255,.08), rgba(255,255,255,0) 42%);
  }
  .card.glass-login-orb .login-orb-inner {
    color:#FFFFFF; text-shadow:0 1px 16px rgba(4,12,26,.34);
  }
  .card.glass-login-orb h1 {
    color:#FFFFFF !important; font-size:26px;
    text-shadow:0 2px 20px rgba(4,12,26,.42);
  }
  .card.glass-login-orb .login-orb-head .sub,
  .card.glass-login-orb .login-eyebrow,
  .card.glass-login-orb .login-orb-inner label {
    color:rgba(255,255,255,.90) !important;
  }
  .card.glass-login-orb .login-build {
    background:rgba(255,255,255,.16); border-color:rgba(255,255,255,.38);
    color:#FFFFFF; box-shadow:inset 0 1px 0 rgba(255,255,255,.28);
  }
  .card.glass-login-orb .login-commit { color:#FFFFFF; }
  .card.glass-login-orb .login-orb-inner input[type="text"],
  .card.glass-login-orb .login-orb-inner input[type="password"] {
    background:rgba(255,255,255,.18) !important;
    color:#FFFFFF !important;
    border:1px solid rgba(255,255,255,.42) !important;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.36), 0 6px 18px rgba(4,12,26,.14) !important;
    -webkit-text-fill-color:#FFFFFF;
    backdrop-filter:blur(12px) saturate(130%);
    -webkit-backdrop-filter:blur(12px) saturate(130%);
  }
  .card.glass-login-orb .login-orb-inner input:focus {
    border-color:#FFFFFF !important;
    box-shadow:0 0 0 3px rgba(255,255,255,.22), inset 0 1px 0 rgba(255,255,255,.42) !important;
  }
  .card.glass-login-orb .login-orb-inner input:-webkit-autofill {
    -webkit-text-fill-color:#FFFFFF;
    transition:background-color 9999s ease-out 0s;
  }
  .card.glass-login-orb .login-secret-toggle,
  .card.glass-login-orb .login-secret-toggle:hover {
    background:transparent !important; color:#FFFFFF !important;
    border-color:transparent !important; box-shadow:none !important;
  }
  .card.glass-login-orb .login-secret-toggle:hover {
    background:rgba(255,255,255,.18) !important;
  }
  .card.glass-login-orb .login-switch {
    color:#FFFFFF !important; text-shadow:0 1px 10px rgba(4,12,26,.35);
  }
  .card.glass-login-orb .login-switch-track {
    background:rgba(255,255,255,.20) !important; background-image:none !important;
    border:1px solid rgba(255,255,255,.42) !important;
    box-shadow:inset 0 2px 5px rgba(4,12,26,.28), inset 0 1px 0 rgba(255,255,255,.25) !important;
  }
  .card.glass-login-orb .login-switch-knob {
    background:#FFFFFF !important;
    box-shadow:0 2px 8px rgba(4,12,26,.35) !important;
  }
  .card.glass-login-orb .login-switch input:checked + .login-switch-track {
    background:#0F172A !important; background-image:none !important;
    border-color:rgba(255,255,255,.50) !important;
    box-shadow:0 4px 14px rgba(4,12,26,.35), inset 0 1px 0 rgba(255,255,255,.18) !important;
  }
  .card.glass-login-orb .login-switch input:checked + .login-switch-track .login-switch-knob {
    background:#FFFFFF !important;
  }
  .card.glass-login-orb .login-submit {
    background:linear-gradient(135deg,#0F172A 0%,#1E293B 100%) !important;
    color:#FFFFFF !important;
    border:1px solid rgba(255,255,255,.36) !important;
    box-shadow:0 14px 30px rgba(4,12,26,.42), inset 0 1px 0 rgba(255,255,255,.22) !important;
  }
  .card.glass-login-orb .login-submit:hover {
    background:linear-gradient(135deg,#172033 0%,#28364D 100%) !important;
    filter:none;
  }
  .card.glass-login-orb .login-foot a {
    color:#FFFFFF; text-decoration:underline; text-underline-offset:3px;
    text-decoration-color:rgba(255,255,255,.45);
  }
  .card.glass-login-orb #error {
    color:#FFE4E8; background:rgba(159,18,57,.38);
    border:1px solid rgba(255,255,255,.22); border-radius:12px;
    padding:8px 10px; margin-top:10px; text-shadow:none;
  }
  .card.glass-login-orb #error:empty { display:none; padding:0; margin:0; }
  .theme-fab {
    background:rgba(255,255,255,.16) !important; background-image:none !important;
    border:1px solid rgba(255,255,255,.36) !important; color:#FFFFFF !important;
    box-shadow:0 12px 26px rgba(4,12,26,.28), inset 0 1px 0 rgba(255,255,255,.42) !important;
    backdrop-filter:blur(18px) saturate(140%);
    -webkit-backdrop-filter:blur(18px) saturate(140%);
  }
  @media (max-width:440px) {
    body { padding:12px; }
    .card.glass-login-orb {
      width:min(92vw, 430px, calc(100svh - 32px)); max-width:430px;
      margin:0 auto; aspect-ratio:1 / 1; border-radius:50% !important;
      padding:24px 18px;
    }
    .login-orb-inner { max-width:240px; }
    .login-eyebrow { font-size:8.5px; gap:6px; }
    .card.glass-login-orb h1 { font-size:21px; margin-top:4px; }
    .login-orb-head .sub { font-size:10.5px; margin-top:3px; }
    .login-field { margin-top:10px; }
    .login-remember { margin-top:8px; }
    .login-orb-inner input[type="text"],
    .login-orb-inner input[type="password"] { padding:8px 12px; font-size:15px; }
    .card.glass-login-orb .login-submit { margin-top:10px; padding:11px 14px; font-size:13px; }
    .login-foot { margin-top:8px; font-size:10.5px; }
  }
  @media (max-width:380px) {
    .login-orb-inner { max-width:210px; }
    .login-orb-head .sub { display:none; }
  }
  @media (prefers-reduced-transparency:reduce) {
    .card.glass-login-orb {
      background:rgba(15,23,42,.92) !important;
      backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
    }
    .card.glass-login-orb::before { display:none; }
    .login-ambient { filter:saturate(.85); }
  }
  @supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))) {
    .card.glass-login-orb { background:rgba(15,23,42,.86) !important; }
  }
  @media print {
    .login-ambient { display:none; }
    body { background:#fff !important; }
  }
"""

# Il materiale chiude ogni foglio: le sezioni dichiarano i propri fondi dopo
# BASE_CSS, quindi va accodato a ciascuna costante gia' composta.
BASE_CSS += LIQUID_GLASS_CSS
MISSIONS_CSS = """
  /* Le sezioni non consentite al profilo restano fuori dall'interfaccia. */
  [hidden] { display:none !important; }
  /* Dati operativi nella scheda mezzo e timeline missioni. */
  .vehicle-ops {
    display:grid; grid-template-columns:repeat(3, minmax(0, 1fr));
    gap:8px; margin-top:8px;
  }
  .vehicle-ops div {
    min-width:0; padding:8px 10px; border-radius:14px;
    background:var(--surface); border:1px solid var(--glass-line);
  }
  .vehicle-ops span {
    display:block; font-size:8.5px; text-transform:uppercase;
    letter-spacing:.08em; color:var(--muted);
  }
  .vehicle-ops strong {
    display:block; margin-top:3px; font-size:11.5px; color:var(--text);
    overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
  }
  .vehicle-mission {
    display:flex; align-items:center; justify-content:space-between; gap:8px;
    min-width:0; margin-top:8px; padding:8px 10px; border-radius:14px;
    background:var(--surface); border:1px solid var(--glass-line);
  }
  .vehicle-mission[hidden] { display:none; }
  .vehicle-mission span {
    min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
    font-size:11px; color:var(--text);
  }
  .vehicle-mission-link {
    flex:0 0 auto; min-height:28px; padding:4px 9px; border-radius:999px;
    font-size:10px; font-weight:700; background:var(--control);
    color:var(--accent); border:1px solid var(--accent-line); box-shadow:none;
  }
  .mission-form-grid {
    display:grid; grid-template-columns:minmax(0, 1fr) minmax(0, 2fr);
    gap:8px 12px; align-items:center; margin-top:12px;
  }
  .mission-form-grid input, .mission-form-grid select {
    width:100%; min-width:0;
  }
  .mission-stops {
    display:flex; flex-direction:column; gap:8px; margin-top:10px;
  }
  .mission-stop-row {
    display:grid;
    grid-template-columns:minmax(0, 1.4fr) minmax(0, 1.2fr) 90px 90px minmax(0, 1fr) auto;
    gap:6px; align-items:center; min-width:0; padding:8px;
    border-radius:14px; background:var(--surface);
    border:1px solid var(--glass-line);
  }
  .mission-stop-row input, .mission-stop-row select {
    width:100%; min-width:0;
  }
  .missions-list {
    display:flex; flex-direction:column; gap:12px; margin-top:10px;
    min-width:0;
  }
  .mission-card {
    min-width:0; padding:12px; border-radius:16px;
    background:var(--surface); border:1px solid var(--glass-line);
  }
  .mission-card-head {
    display:flex; justify-content:space-between; gap:10px;
    align-items:flex-start; flex-wrap:wrap;
  }
  .mission-card-head strong { font-size:13px; color:var(--text); }
  .mission-card-meta { font-size:10.5px; color:var(--muted); margin-top:3px; }
  .mission-timeline {
    list-style:none; margin:10px 0 0; padding:0;
    display:flex; flex-direction:column; gap:8px;
  }
  .mission-stop {
    display:grid; grid-template-columns:14px minmax(0, 1fr) auto;
    gap:8px; align-items:start; min-width:0;
  }
  .mission-stop-dot {
    width:10px; height:10px; margin-top:4px; border-radius:50%;
    background:var(--muted);
  }
  .mission-stop-dot.completed { background:var(--ok); }
  .mission-stop-dot.in_progress { background:var(--warn); }
  .mission-stop-dot.scheduled { background:var(--muted); }
  .mission-stop-body { min-width:0; }
  .mission-stop-body strong {
    display:block; font-size:11.5px; color:var(--text);
  }
  .mission-stop-body small {
    display:block; margin-top:2px; font-size:10px; color:var(--muted);
  }
  .mission-stop-actions {
    display:flex; flex-wrap:wrap; gap:4px; justify-content:flex-end;
  }
  .mission-stop-actions button {
    min-height:26px; padding:3px 7px; border-radius:999px;
    font-size:9.5px; font-weight:700; background:var(--control);
    color:var(--text); border:1px solid var(--glass-line); box-shadow:none;
  }
  .mission-stop-actions button.active {
    background:var(--accent); color:var(--accent-ink);
    border-color:var(--accent-line);
  }
  .mission-badge {
    display:inline-flex; align-items:center; padding:3px 8px;
    border-radius:999px; font-size:9.5px; font-weight:800;
    text-transform:uppercase; letter-spacing:.04em;
    background:var(--accent-soft); color:var(--accent);
    border:1px solid var(--accent-line);
  }
  .mission-badge.completed {
    background:rgba(15,122,78,.12); color:var(--ok);
    border-color:rgba(15,122,78,.3);
  }
  .mission-badge.in_progress {
    background:rgba(178,80,0,.12); color:var(--warn);
    border-color:rgba(178,80,0,.3);
  }
  .mission-badge.scheduled, .mission-badge.cancelled {
    background:rgba(120,120,128,.12); color:var(--muted);
    border-color:rgba(120,120,128,.25);
  }
  @media (max-width:640px) {
    .vehicle-ops { gap:6px; margin-top:8px; }
    .vehicle-ops div { padding:6px 7px; }
    .vehicle-ops strong { font-size:10.5px; }
    .vehicle-mission { margin-top:6px; padding:6px 8px; }
    .mission-form-grid { grid-template-columns:1fr; }
    .mission-stop-row { grid-template-columns:minmax(0, 1fr) minmax(0, 1fr); }
    .mission-stop-row .mission-stop-name,
    .mission-stop-row .mission-stop-geofence { grid-column:1 / -1; }
    .mission-stop-row .mission-stop-remove {
      grid-column:1 / -1; justify-self:start;
    }
    .mission-stop { grid-template-columns:12px minmax(0, 1fr); }
    .mission-stop-actions { grid-column:2; justify-content:flex-start; }
  }
"""

# ===== Veste "Aurora" (prototipo 2027, dietro data-skin="aurora") =====
# Notte su base scura opaca e Giorno speculare su base bianca. I gradienti
# viola/magenta/rosa stanno solo su indicatori e stati: ogni fermata usata
# sotto testo bianco resta sopra WCAG AA (4,5:1). Palette e gradienti sono
# dati Python, cosi' i test di contrasto leggono gli stessi valori del CSS.
AURORA_PALETTE = {
    "day": {
        "bg": "#FFFFFF", "surface": "#FFFFFF", "surface_2": "#F5F7FB", "field": "#FFFFFF",
        "text": "#101322", "muted": "#5B6472",
        "line": "#D9DFEA", "line_soft": "#E2E7EF", "field_line": "#7D8798",
        "accent": "#6D28D9", "accent_2": "#9333EA", "accent_ink": "#FFFFFF",
        "accent_soft": "rgba(109,40,217,.10)", "accent_line": "rgba(109,40,217,.35)",
        "ok": "#0F7A4E", "warn": "#9A4A00", "bad": "#B91C1C",
        "pill_bg": "#EEF1F6", "pill_text": "#4A5361",
        "track": "#E4E8F0", "chip_bg": "#F1F3F8", "chip_text": "#4A5361",
        "control": "#F1F3F8", "control_hover": "#E6EAF2",
        "shadow": "0 10px 24px rgba(16,24,40,.07)", "shadow_lift": "0 14px 30px rgba(16,24,40,.10)",
    },
    "night": {
        "bg": "#0B0D12", "surface": "#151820", "surface_2": "#1C2029", "field": "#0F1218",
        "text": "#F5F6FA", "muted": "#A6ADBD",
        "line": "rgba(255,255,255,.10)", "line_soft": "rgba(255,255,255,.07)", "field_line": "#667089",
        "accent": "#C084FC", "accent_2": "#D8B4FE", "accent_ink": "#1B0B2E",
        "accent_soft": "rgba(192,132,252,.12)", "accent_line": "rgba(192,132,252,.36)",
        "ok": "#4ADE80", "warn": "#FBBF24", "bad": "#FDA4AF",
        "pill_bg": "#232833", "pill_text": "#C7CEDD",
        "track": "#2A303C", "chip_bg": "#1F2430", "chip_text": "#C7CEDD",
        "control": "#1F2430", "control_hover": "#272D3A",
        "shadow": "0 18px 40px rgba(0,0,0,.45)", "shadow_lift": "0 22px 46px rgba(0,0,0,.55)",
    },
}
# Gradienti: "fill" e "in_progress" stanno sotto testo bianco (fermate >= 4,5:1
# con il bianco); "vivid" e' solo per barre, anelli e pallini senza testo.
AURORA_GRADIENTS = {
    "fill": ["#4338CA", "#7C3AED", "#A21CAF", "#C026D3"],
    "in_progress": ["#A21CAF", "#BE185D"],
    "vivid": ["#7C3AED", "#C026D3", "#FF4F87"],
}
AURORA_TONES = {
    "emerald": {"a": "#4338CA", "b": "#7C3AED", "night_line": "#7C3AED", "day_line": "#4338CA"},
    "teal": {"a": "#4F46E5", "b": "#7C3AED", "night_line": "#7C3AED", "day_line": "#4F46E5"},
    "coral": {"a": "#9333EA", "b": "#C026D3", "night_line": "#C026D3", "day_line": "#9333EA"},
    "amber": {"a": "#A21CAF", "b": "#C026D3", "night_line": "#C026D3", "day_line": "#A21CAF"},
    "lime": {"a": "#6D28D9", "b": "#9333EA", "night_line": "#9333EA", "day_line": "#6D28D9"},
    "rose": {"a": "#BE185D", "b": "#DB2777", "night_line": "#DB2777", "day_line": "#BE185D"},
    "crimson": {"a": "#9F1239", "b": "#BE185D", "night_line": "#FB7185", "day_line": "#9F1239"},
}
_AURORA_VAR = {
    "bg": "--au-bg", "surface": "--au-surface", "surface_2": "--au-surface-2", "field": "--au-field",
    "text": "--au-text", "muted": "--au-muted", "line": "--au-line", "line_soft": "--au-line-soft",
    "field_line": "--au-field-line", "accent": "--au-accent", "accent_2": "--au-accent-2",
    "accent_ink": "--au-accent-ink", "accent_soft": "--au-accent-soft", "accent_line": "--au-accent-line",
    "ok": "--au-ok", "warn": "--au-warn", "bad": "--au-bad",
    "pill_bg": "--au-pill-bg", "pill_text": "--au-pill-text", "track": "--au-track",
    "chip_bg": "--au-chip-bg", "chip_text": "--au-chip-text", "control": "--au-control",
    "control_hover": "--au-control-hover", "shadow": "--au-shadow", "shadow_lift": "--au-shadow-lift",
}


def _aurora_gradient(name: str, angle: str) -> str:
    stops = AURORA_GRADIENTS[name]
    step = 100 / (len(stops) - 1)
    positions = ", ".join(
        f"{color} {round(index * step)}%" for index, color in enumerate(stops)
    )
    return f"linear-gradient({angle}, {positions})"


def _aurora_vars(mode: str) -> str:
    return "".join(
        f"{_AURORA_VAR[key]}:{value};" for key, value in AURORA_PALETTE[mode].items()
    )


def _aurora_shared_tokens(mode: str) -> str:
    """Token storici dell'app rimappati sui colori Aurora."""
    p = AURORA_PALETTE[mode]
    return (
        f"--text:{p['text']};--muted:{p['muted']};--line:{p['line']};--glass-line:{p['line']};"
        f"--surface:{p['surface']};--surface-solid:{p['surface']};"
        f"--surface-flat:{p['surface_2']};--surface-flat-hover:{p['chip_bg']};"
        f"--field:{p['field']};--field-line:{p['field_line']};"
        f"--control:{p['control']};--control-hover:{p['control_hover']};"
        f"--accent:{p['accent']};--accent-2:{p['accent_2']};--accent-ink:{p['accent_ink']};"
        f"--accent-soft:{p['accent_soft']};--accent-line:{p['accent_line']};"
        f"--ok:{p['ok']};--warn:{p['warn']};--bad:{p['bad']};"
        "--lg-upload-fill:var(--au-surface-2);--lg-upload-fill-hover:var(--au-control);"
        "--lg-upload-track:var(--au-track);--lg-upload-accent:var(--au-accent);"
        "--lg-upload-progress:var(--au-grad-vivid);"
        "--lg-upload-badge-bg:var(--au-accent);--lg-upload-badge-ink:var(--au-accent-ink);"
    )


_AURORA_RULES = """
  /* Card KPI: superficie opaca, numero grande, gradiente su icona, grafico e barra. */
  html[data-skin="aurora"] .kpi.glass-card[data-tone] {
    position:relative; isolation:isolate; overflow:hidden;
    display:flex; flex-direction:column; min-height:172px;
    padding:18px 20px 16px; border-radius:24px;
    color:var(--au-text);
    background-color:var(--au-surface);
    background-image:none;
    border:1px solid var(--au-line);
    box-shadow:var(--au-shadow);
    backdrop-filter:none; -webkit-backdrop-filter:none;
    transition:none; text-shadow:none;
  }
  html[data-skin="aurora"] .kpi.glass-card[data-tone]::after {
    content:""; position:absolute; inset:0 0 auto 0; height:3px; z-index:0; pointer-events:none;
    background:linear-gradient(90deg, var(--au-kpi-a), var(--au-kpi-b));
  }
  html[data-skin="aurora"] .kpi.glass-card[data-tone]:hover {
    background-color:var(--au-surface);
    background-image:none;
    border-color:var(--au-kpi-b);
    transform:none; filter:none;
    box-shadow:var(--au-shadow);
  }
  html[data-skin="aurora"] .kpi-head { margin-bottom:10px; }
  html[data-skin="aurora"] .kpi-icon {
    width:34px; height:34px; flex:0 0 34px; border-radius:12px;
    display:grid; place-items:center; color:#FFFFFF;
    background:linear-gradient(135deg, var(--au-kpi-a), var(--au-kpi-b));
    border:1px solid rgba(255,255,255,.18);
    box-shadow:none;
  }
  html[data-skin="aurora"] .kpi-icon svg { width:18px; height:18px; display:block; }
  html[data-skin="aurora"] .kpi-tag {
    padding:4px 9px; border-radius:999px; white-space:nowrap;
    background:var(--au-chip-bg); border:1px solid var(--au-line);
    color:var(--au-chip-text); font-size:9.5px; font-weight:800;
    letter-spacing:.07em; text-transform:uppercase;
  }
  html[data-skin="aurora"] .kpi.glass-card[data-tone] .label {
    color:var(--au-muted) !important; font-size:10.5px; font-weight:700;
    letter-spacing:.08em;
  }
  html[data-skin="aurora"] .kpi.glass-card[data-tone] .value {
    color:var(--au-text) !important; font-size:46px; line-height:1; font-weight:800;
    letter-spacing:-.045em; margin:2px 0 10px; text-shadow:none;
  }
  html[data-skin="aurora"] .kpi.glass-card[data-tone] .value.skeleton-value { color:transparent !important; }
  html[data-skin="aurora"] .kpi-spark { display:block; width:100%; height:34px; margin-top:auto; overflow:visible; }
  html[data-skin="aurora"] .kpi-spark .spark-fill { fill:var(--au-kpi-a); opacity:.14; stroke:none; }
  html[data-skin="aurora"] .kpi-spark .spark-line {
    fill:none; stroke:var(--au-kpi-line); stroke-width:2.4;
    stroke-linecap:round; stroke-linejoin:round;
    vector-effect:non-scaling-stroke; filter:none;
  }
  html[data-skin="aurora"] .kpi-meter {
    height:6px; margin-top:9px; border-radius:999px; overflow:hidden;
    background:var(--au-track); box-shadow:none;
  }
  html[data-skin="aurora"] .kpi-meter-fill {
    display:block; height:100%; width:0; border-radius:inherit;
    background:var(--au-grad-vivid); box-shadow:none; transition:none;
  }
  html[data-skin="aurora"] .kpi.glass-card[data-tone="crimson"].card-alert-active {
    animation:none;
    border-color:var(--au-bad);
    box-shadow:0 0 0 1px var(--au-bad), var(--au-shadow);
  }

  /* KPI secondarie senza tono: stessa superficie opaca delle card principali. */
  html[data-skin="aurora"] .kpi.glass-card:not([data-tone]) {
    background-color:var(--au-surface);
    background-image:none;
    border:1px solid var(--au-line);
    box-shadow:var(--au-shadow);
    backdrop-filter:none; -webkit-backdrop-filter:none;
    color:var(--au-text);
  }
  html[data-skin="aurora"] .kpi.glass-card:not([data-tone]) .label { color:var(--au-muted); }
  html[data-skin="aurora"] .kpi.glass-card:not([data-tone]) .value { color:var(--au-text); }
  html[data-skin="aurora"] .kpi.glass-card:not([data-tone]):hover {
    background-color:var(--au-surface);
    background-image:none;
    box-shadow:var(--au-shadow);
  }

  /* Scheda mezzo: pannello opaco, tasselli interni distinti, accento gradiente. */
  html[data-skin="aurora"] #vehicle-card.map-glass {
    background-color:var(--au-surface);
    background-image:none;
    border:1px solid var(--au-line);
    box-shadow:var(--au-shadow);
    backdrop-filter:none; -webkit-backdrop-filter:none;
    transition:none;
  }
  html[data-skin="aurora"] #vehicle-card.map-glass:hover {
    background-color:var(--au-surface);
    background-image:none;
    border-color:var(--au-kpi-b);
    box-shadow:var(--au-shadow-lift);
  }
  html[data-skin="aurora"] #vehicle-card::before {
    content:""; position:absolute; left:0; right:0; top:0; height:3px; pointer-events:none;
    background:var(--au-grad-vivid);
  }
  html[data-skin="aurora"] #vehicle-card .vehicle-grid div,
  html[data-skin="aurora"] #vehicle-card .vehicle-ops div,
  html[data-skin="aurora"] #vehicle-card .vehicle-address,
  html[data-skin="aurora"] #vehicle-card .vehicle-mission {
    background:var(--au-surface-2);
    border:1px solid var(--au-line-soft);
    box-shadow:none;
  }
  html[data-skin="aurora"] #vehicle-card .vehicle-plate { color:var(--au-text); }
  html[data-skin="aurora"] #vehicle-card .vehicle-model { color:var(--au-muted); }
  html[data-skin="aurora"] #vehicle-card .vehicle-grid span,
  html[data-skin="aurora"] #vehicle-card .vehicle-ops span,
  html[data-skin="aurora"] #vehicle-card .vehicle-address > span { color:var(--au-muted); }
  html[data-skin="aurora"] #vehicle-card .vehicle-grid strong,
  html[data-skin="aurora"] #vehicle-card .vehicle-ops strong,
  html[data-skin="aurora"] #vehicle-card .vehicle-address strong { color:var(--au-text); }
  html[data-skin="aurora"] #vehicle-card .status-pill {
    background:var(--au-pill-bg); color:var(--au-pill-text);
    border:1px solid var(--au-line);
  }
  html[data-skin="aurora"] #vehicle-card .status-pill.moving { color:var(--au-ok); }
  html[data-skin="aurora"] #vehicle-card .status-pill.stopped { color:var(--au-warn); }
  html[data-skin="aurora"] #vehicle-card .status-pill.alarm { color:var(--au-bad); }
  html[data-skin="aurora"] #vehicle-card .status-pill.offline { color:var(--au-muted); }
  html[data-skin="aurora"] #vehicle-card .vehicle-collapse,
  html[data-skin="aurora"] #vehicle-card .vehicle-close {
    background:var(--au-control); color:var(--au-muted);
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] #vehicle-card .vehicle-actions button {
    background:var(--au-control); color:var(--au-accent);
    border:1px solid var(--au-line); box-shadow:none;
    backdrop-filter:none; -webkit-backdrop-filter:none; transform:none;
  }
  html[data-skin="aurora"] #vehicle-card .vehicle-actions button:hover {
    background:var(--au-control-hover); color:var(--au-accent); transform:none;
  }
  html[data-skin="aurora"] #vehicle-card .vehicle-actions button.ok {
    background:var(--au-grad-fill); color:#FFFFFF; border-color:transparent;
    font-weight:700; box-shadow:none;
  }
  html[data-skin="aurora"] #vehicle-card .vehicle-actions button.ok:hover {
    background:var(--au-grad-fill); color:#FFFFFF; filter:none; transform:none;
  }
  html[data-skin="aurora"] #vehicle-card .vehicle-actions button.danger {
    background:var(--au-pill-bg); color:var(--au-bad);
    border-color:var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] #vehicle-card .vehicle-actions button.danger:hover {
    background:var(--au-control-hover); color:var(--au-bad);
  }
  html[data-skin="aurora"] #vehicle-card .vehicle-mission-link {
    background:var(--au-control); color:var(--au-accent);
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] #vehicle-card .vehicle-mission span { color:var(--au-text); }

  /* Missioni: pannelli opachi, tasselli, capsule e stati con gradiente. */
  html[data-skin="aurora"] #tab-missions .panel {
    background-color:var(--au-surface);
    background-image:none;
    border:1px solid var(--au-line);
    border-radius:24px;
    box-shadow:var(--au-shadow);
    backdrop-filter:none; -webkit-backdrop-filter:none;
    color:var(--au-text);
  }
  html[data-skin="aurora"] #tab-missions .panel:hover {
    background-color:var(--au-surface);
    background-image:none;
    border-color:var(--au-line);
    box-shadow:var(--au-shadow);
  }
  html[data-skin="aurora"] #tab-missions h2 { color:var(--au-text); }
  html[data-skin="aurora"] #tab-missions .sub { color:var(--au-muted); }
  html[data-skin="aurora"] #tab-missions input,
  html[data-skin="aurora"] #tab-missions select {
    background:var(--au-field); color:var(--au-text);
    border:1px solid var(--au-field-line); box-shadow:none;
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] #tab-missions input::placeholder { color:var(--au-muted); opacity:1; }
  html[data-skin="aurora"] #tab-missions input:focus,
  html[data-skin="aurora"] #tab-missions select:focus { border-color:var(--au-accent); }
  html[data-skin="aurora"] #tab-missions .mission-card,
  html[data-skin="aurora"] #tab-missions .mission-stop-row {
    background:var(--au-surface-2);
    border:1px solid var(--au-line-soft);
    box-shadow:none;
  }
  html[data-skin="aurora"] #tab-missions .mission-card { border-radius:18px; padding:14px; }
  html[data-skin="aurora"] #tab-missions .mission-card-head strong { color:var(--au-text); font-size:14px; }
  html[data-skin="aurora"] #tab-missions .mission-card-meta { color:var(--au-muted); }
  html[data-skin="aurora"] #tab-missions .mission-stop-body strong { color:var(--au-text); }
  html[data-skin="aurora"] #tab-missions .mission-stop-body small { color:var(--au-muted); }
  html[data-skin="aurora"] #tab-missions .mission-badge,
  html[data-skin="aurora"] #tab-missions .mission-badge.completed {
    background:var(--au-grad-fill); color:#FFFFFF; border:0;
  }
  html[data-skin="aurora"] #tab-missions .mission-badge.in_progress {
    background:var(--au-grad-state); color:#FFFFFF; border:0;
  }
  html[data-skin="aurora"] #tab-missions .mission-badge.scheduled,
  html[data-skin="aurora"] #tab-missions .mission-badge.cancelled {
    background:var(--au-pill-bg); color:var(--au-pill-text);
    border:1px solid var(--au-line);
  }
  html[data-skin="aurora"] #tab-missions .mission-stop-dot { background:var(--au-muted); }
  html[data-skin="aurora"] #tab-missions .mission-stop-dot.completed {
    background:linear-gradient(135deg, #7C3AED 0%, #C026D3 100%);
  }
  html[data-skin="aurora"] #tab-missions .mission-stop-dot.in_progress {
    background:linear-gradient(135deg, #C026D3 0%, #FF4F87 100%);
  }
  html[data-skin="aurora"] #tab-missions .mission-stop-dot.scheduled { background:var(--au-muted); }
  html[data-skin="aurora"] #tab-missions .mission-stop-actions button {
    background:var(--au-control); color:var(--au-text);
    border:1px solid var(--au-line); box-shadow:none; transform:none;
  }
  html[data-skin="aurora"] #tab-missions .mission-stop-actions button:hover {
    background:var(--au-control-hover); color:var(--au-text); transform:none;
  }
  html[data-skin="aurora"] #tab-missions .mission-stop-actions button.active,
  html[data-skin="aurora"] #tab-missions .mission-stop-actions button.active:hover {
    background:var(--au-grad-fill); color:#FFFFFF; border-color:transparent;
  }
  html[data-skin="aurora"] #tab-missions button.ok,
  html[data-skin="aurora"] #tab-missions button.ok:hover {
    background:var(--au-grad-fill); color:#FFFFFF; border-color:transparent;
    box-shadow:none; transform:none;
  }
"""

# Giro 2: shell (topbar, sidebar, dock), pannelli di tutte le schede, campi,
# tabelle, badge, chip, modali. Solo colori, bordi e ombre statiche: il layout
# resta quello del tema base, cosi' i breakpoint non cambiano.
_AURORA_SHELL_RULES = """
  /* ===== Shell e pannelli di tutte le schede ===== */

  /* Comandi e campi: superfici piene, nessun sollevamento ne' riflesso. */
  html[data-skin="aurora"] button {
    background:var(--au-control); color:var(--au-text);
    border:1px solid var(--au-line); box-shadow:none;
    backdrop-filter:none; -webkit-backdrop-filter:none;
    transition:none;
  }
  html[data-skin="aurora"] button:hover {
    background:var(--au-control-hover); color:var(--au-text); transform:none;
  }
  html[data-skin="aurora"] button.ok,
  html[data-skin="aurora"] button.ok:hover {
    background:var(--au-grad-fill); color:#FFFFFF; border-color:transparent;
    box-shadow:none; font-weight:700; transform:none;
  }
  html[data-skin="aurora"] button.danger {
    background:var(--au-pill-bg); color:var(--au-bad);
    border-color:var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] button.danger:hover {
    background:var(--au-control-hover); color:var(--au-bad); transform:none;
  }
  html[data-skin="aurora"] input,
  html[data-skin="aurora"] select,
  html[data-skin="aurora"] textarea {
    background:var(--au-field); color:var(--au-text);
    border:1px solid var(--au-field-line); box-shadow:none;
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] input::placeholder,
  html[data-skin="aurora"] textarea::placeholder {
    color:var(--au-muted); opacity:1;
  }
  html[data-skin="aurora"] input:focus,
  html[data-skin="aurora"] select:focus,
  html[data-skin="aurora"] textarea:focus { border-color:var(--au-accent); }
  html[data-skin="aurora"] input[type=file]::file-selector-button {
    background:var(--au-control); color:var(--au-text);
    border:1px solid var(--au-line); box-shadow:none; backdrop-filter:none;
  }
  html[data-skin="aurora"] input[type=checkbox],
  html[data-skin="aurora"] input[type=radio] { accent-color:var(--au-accent); }
  html[data-skin="aurora"] #command-input { box-shadow:none; }
  html[data-skin="aurora"] .ripple { display:none; }
  html[data-skin="aurora"] .skeleton-glass {
    background-image:none; background-color:var(--au-track);
    animation:none; backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .kpi .value.skeleton-value {
    background-image:none; background-color:var(--au-track); animation:none;
  }
  html[data-skin="aurora"] .gps-ping { animation:none; }
  html[data-skin="aurora"] .gps-marker,
  html[data-skin="aurora"] .gps-marker svg.gps-arrow { transition:none; }
  html[data-skin="aurora"] .gps-marker:hover { transform:none; }

  /* Topbar: barra piena con lo stesso bordo delle card. */
  html[data-skin="aurora"] .topbar {
    background-color:var(--au-surface);
    background-image:none;
    border:1px solid var(--au-line);
    box-shadow:var(--au-shadow);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .brand-mark {
    background:var(--au-grad-fill); box-shadow:none;
  }
  html[data-skin="aurora"] .brand-mark.has-logo {
    background:#FFFFFF; border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .brand h1 { color:var(--au-text); }
  html[data-skin="aurora"] .brand-product {
    background:var(--au-accent-soft); color:var(--au-accent);
    border:1px solid var(--au-accent-line);
  }
  html[data-skin="aurora"] .brand-build,
  html[data-skin="aurora"] .brand-badge {
    border:1px solid var(--au-line); color:var(--au-muted);
  }
  html[data-skin="aurora"] .brand-commit { color:var(--au-accent); }
  html[data-skin="aurora"] .topbar .status-pill {
    background:var(--au-surface-2); border:1px solid var(--au-line);
    box-shadow:none; transition:none;
  }
  html[data-skin="aurora"] .sync-clock { color:var(--au-text); }
  html[data-skin="aurora"] .topbar .status-indicator::after { background:var(--au-muted); box-shadow:none; }
  html[data-skin="aurora"] .topbar .status-indicator.ok::after { background:var(--au-ok); box-shadow:none; }
  html[data-skin="aurora"] .topbar .status-indicator.warn::after { background:var(--au-warn); box-shadow:none; }
  html[data-skin="aurora"] .topbar .status-indicator.bad::after { background:var(--au-bad); box-shadow:none; }
  html[data-skin="aurora"] .topbar button {
    background:var(--au-control); background-image:none; color:var(--au-text);
    border:1px solid var(--au-line); box-shadow:none;
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .topbar button:hover {
    background:var(--au-control-hover); background-image:none;
    color:var(--au-text); transform:none;
  }
  html[data-skin="aurora"] .topbar button.ok,
  html[data-skin="aurora"] .topbar button.ok:hover {
    background:var(--au-grad-fill); color:#FFFFFF;
    border-color:transparent; box-shadow:none;
  }
  html[data-skin="aurora"] .topbar button.danger {
    background:var(--au-pill-bg); color:var(--au-bad);
    border-color:var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .topbar button.danger:hover {
    background:var(--au-control-hover); color:var(--au-bad);
  }
  html[data-skin="aurora"] .theme-toggle {
    background:var(--au-control); border-color:var(--au-line);
  }
  html[data-skin="aurora"] .tools-menu {
    background:var(--au-surface); background-image:none;
    border:1px solid var(--au-line); box-shadow:var(--au-shadow-lift);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  @media (max-width:1180px) {
    html[data-skin="aurora"] .topbar .status-pill {
      background:transparent; border-color:transparent; box-shadow:none;
    }
  }

  /* Sidebar: pannello pieno, voci piatte, accento viola sulla voce attiva. */
  html[data-skin="aurora"] .sidebar {
    background-color:var(--au-surface);
    background-image:none;
    border-color:var(--au-line);
    box-shadow:var(--au-shadow);
    backdrop-filter:none; -webkit-backdrop-filter:none;
    color:var(--au-text);
  }
  html[data-skin="aurora"] #side-scrim {
    background:rgba(11,13,18,.48);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  /* Su schermo basso la sidebar scorre: i blocchi non si schiacciano e il
     marchio con la chiusura restano interi (niente tagli in cima). */
  html[data-skin="aurora"] .sidebar > * { flex:0 0 auto; }
  html[data-skin="aurora"] .sidebar .side-user,
  html[data-skin="aurora"] .sidebar .side-toggle-row,
  html[data-skin="aurora"] body.dark .side-user,
  html[data-skin="aurora"] body.dark .side-toggle-row {
    background:var(--au-surface-2); border:1px solid var(--au-line-soft);
    box-shadow:none;
  }
  html[data-skin="aurora"] .sidebar .side-avatar,
  html[data-skin="aurora"] body.dark .side-avatar {
    background:var(--au-grad-fill); color:#FFFFFF; box-shadow:none;
  }
  html[data-skin="aurora"] .sidebar .side-user h4 { color:var(--au-text); }
  html[data-skin="aurora"] .sidebar .side-user p { color:var(--au-muted); }
  html[data-skin="aurora"] .sidebar .side-group-title,
  html[data-skin="aurora"] body.dark .side-group-title { color:var(--au-muted); }
  html[data-skin="aurora"] .sidebar .side-nav button,
  html[data-skin="aurora"] .sidebar .side-status,
  html[data-skin="aurora"] body.dark .side-nav button,
  html[data-skin="aurora"] body.dark .side-status {
    background:transparent; border:1px solid transparent; box-shadow:none;
    color:var(--au-muted);
    backdrop-filter:none; -webkit-backdrop-filter:none; transform:none;
  }
  html[data-skin="aurora"] .sidebar .side-nav button:hover,
  html[data-skin="aurora"] body.dark .side-nav button:hover {
    background:var(--au-control); border-color:var(--au-line);
    color:var(--au-text); transform:none;
  }
  html[data-skin="aurora"] .sidebar .side-nav button.active {
    background:var(--au-accent-soft);
    border-color:var(--au-accent-line);
    color:var(--au-accent);
    box-shadow:inset 3px 0 0 var(--au-accent);
  }
  html[data-skin="aurora"] .side-nav .count { background:var(--au-pill-bg); color:var(--au-pill-text); }
  html[data-skin="aurora"] .side-nav button.active .count {
    background:var(--au-pill-bg); color:var(--au-accent);
  }
  html[data-skin="aurora"] .sidebar .side-close,
  html[data-skin="aurora"] body.dark .side-close {
    background:transparent; border:0; box-shadow:none; color:var(--au-muted);
  }
  html[data-skin="aurora"] .side-results {
    background:var(--au-surface); border:1px solid var(--au-line);
    box-shadow:var(--au-shadow-lift);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .side-results button {
    background:transparent; border:0; box-shadow:none; color:var(--au-text);
  }
  html[data-skin="aurora"] .side-results button:hover {
    background:var(--au-accent-soft); color:var(--au-text); transform:none;
  }
  html[data-skin="aurora"] .side-results small,
  html[data-skin="aurora"] .side-results .side-empty { color:var(--au-muted); }
  html[data-skin="aurora"] .switch .slider {
    background:var(--au-track); border:1px solid var(--au-line); transition:none;
  }
  html[data-skin="aurora"] .switch input:checked + .slider {
    background:var(--au-grad-fill); border-color:transparent;
  }
  html[data-skin="aurora"] .switch .slider::before {
    background:#FFFFFF; box-shadow:none; transition:none;
  }
  html[data-skin="aurora"] .switch input:focus-visible + .slider {
    outline:2px solid var(--au-accent); outline-offset:2px;
  }

  /* Dock inferiore: stessa superficie piena della topbar. */
  html[data-skin="aurora"] .dock {
    background-color:var(--au-surface); background-image:none;
    border:1px solid var(--au-line); box-shadow:var(--au-shadow-lift);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .dock button {
    background:transparent; border-color:transparent; box-shadow:none;
    color:var(--au-muted);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .dock button:hover {
    background:var(--au-control); color:var(--au-text); transform:none;
  }
  html[data-skin="aurora"] .dock button.active {
    background:var(--au-accent-soft); color:var(--au-accent);
    border-color:var(--au-accent-line); box-shadow:none;
  }

  /* Pannelli e card di tutte le schede, compresi quelli del cruscotto. */
  html[data-skin="aurora"] .panel,
  html[data-skin="aurora"] .card,
  html[data-skin="aurora"] .glass-panel,
  html[data-skin="aurora"] .glass-card,
  html[data-skin="aurora"] [data-view="dashboard"] .panel,
  html[data-skin="aurora"] [data-view="dashboard"] .card,
  html[data-skin="aurora"] body.dark .tab[data-view="dashboard"] .panel,
  html[data-skin="aurora"] body.dark .tab[data-view="dashboard"] .panel:hover,
  html[data-skin="aurora"] body.dark .tab[data-view="dashboard"] .card,
  html[data-skin="aurora"] body.dark .tab[data-view="dashboard"] .card:hover {
    background-color:var(--au-surface);
    background-image:none;
    border:1px solid var(--au-line);
    box-shadow:var(--au-shadow);
    backdrop-filter:none; -webkit-backdrop-filter:none;
    color:var(--au-text);
  }
  html[data-skin="aurora"] .panel:hover,
  html[data-skin="aurora"] .card:hover,
  html[data-skin="aurora"] .glass-panel:hover,
  html[data-skin="aurora"] .glass-card:hover,
  html[data-skin="aurora"] [data-view="dashboard"] .panel:hover,
  html[data-skin="aurora"] [data-view="dashboard"] .card:hover,
  html[data-skin="aurora"] body.dark .tab[data-view="dashboard"] .panel:hover,
  html[data-skin="aurora"] body.dark .tab[data-view="dashboard"] .card:hover {
    background-color:var(--au-surface); background-image:none;
    border-color:var(--au-line); box-shadow:var(--au-shadow);
  }
  html[data-skin="aurora"] .panel h2,
  html[data-skin="aurora"] .card h2,
  html[data-skin="aurora"] .glass-panel h2,
  html[data-skin="aurora"] .glass-card h2 { color:var(--au-text); }
  html[data-skin="aurora"] .panel .sub,
  html[data-skin="aurora"] .card .sub { color:var(--au-muted); }
  html[data-skin="aurora"] .kpi.card-alert-active {
    animation:none; background:var(--au-surface);
    border-color:var(--au-bad);
    box-shadow:0 0 0 1px var(--au-bad), var(--au-shadow);
  }
  html[data-skin="aurora"] .kpi.card-alert-active .label { color:var(--au-bad); }
  html[data-skin="aurora"] .dash-live {
    background:var(--au-surface); border:1px solid var(--au-line);
    box-shadow:var(--au-shadow); color:var(--au-muted);
  }

  /* Tabelle: righe leggibili, nessun velo di vetro. */
  html[data-skin="aurora"] table th { color:var(--au-muted); border-bottom-color:var(--au-line); }
  html[data-skin="aurora"] table td { border-bottom-color:var(--au-line-soft); }
  html[data-skin="aurora"] tbody tr:hover { background:var(--au-accent-soft); }
  html[data-skin="aurora"] .panel table,
  html[data-skin="aurora"] .card table,
  html[data-skin="aurora"] .tab table {
    background-color:transparent; box-shadow:none;
  }
  html[data-skin="aurora"] .panel tr:first-child th,
  html[data-skin="aurora"] .card tr:first-child th,
  html[data-skin="aurora"] .tab tr:first-child th { box-shadow:none; }

  /* Badge, chip, stati e pillole: colori di stato sopra AA, niente bagliori. */
  html[data-skin="aurora"] .badge,
  html[data-skin="aurora"] .badge.off,
  html[data-skin="aurora"] .badge.pending,
  html[data-skin="aurora"] .badge.offline {
    background:var(--au-pill-bg); color:var(--au-pill-text);
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .badge.on,
  html[data-skin="aurora"] .badge.ok,
  html[data-skin="aurora"] .badge.active {
    background:var(--au-surface-2); color:var(--au-ok);
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .badge.warn {
    background:var(--au-surface-2); color:var(--au-warn);
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .badge.bad {
    background:var(--au-surface-2); color:var(--au-bad);
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .chip {
    background:var(--au-surface-2); border:1px solid var(--au-line);
    color:var(--au-muted);
  }
  html[data-skin="aurora"] .chip.live { color:var(--au-ok); border-color:var(--au-line); }
  html[data-skin="aurora"] .chip.partial { color:var(--au-warn); border-color:var(--au-line); }
  html[data-skin="aurora"] .chip.hardware {
    color:var(--au-accent); border-color:var(--au-accent-line);
  }
  html[data-skin="aurora"] .chip.planned { opacity:1; }
  html[data-skin="aurora"] .status-pill {
    background:var(--au-pill-bg); color:var(--au-pill-text);
    border:1px solid var(--au-line);
  }
  html[data-skin="aurora"] .status-pill.moving { color:var(--au-ok); }
  html[data-skin="aurora"] .status-pill.stopped { color:var(--au-warn); }
  html[data-skin="aurora"] .status-pill.alarm { color:var(--au-bad); }
  html[data-skin="aurora"] .status-pill.offline { color:var(--au-muted); }
  html[data-skin="aurora"] .status-text.moving { color:var(--au-ok); }
  html[data-skin="aurora"] .status-text.stopped { color:var(--au-warn); }
  html[data-skin="aurora"] .status-text.alarm { color:var(--au-bad); }
  html[data-skin="aurora"] .status-text.offline { color:var(--au-muted); }
  html[data-skin="aurora"] .glass-pill,
  html[data-skin="aurora"] .playback-speed,
  html[data-skin="aurora"] .playback-dates,
  html[data-skin="aurora"] .soc-filters {
    background-color:var(--au-surface-2); background-image:none;
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .glass-pill > button,
  html[data-skin="aurora"] .playback-speed button,
  html[data-skin="aurora"] .playback-dates button,
  html[data-skin="aurora"] .soc-filters .soc-chip {
    background:transparent; border-color:transparent; box-shadow:none;
    color:var(--au-muted);
  }
  html[data-skin="aurora"] .glass-pill > button:hover,
  html[data-skin="aurora"] .playback-speed button:hover,
  html[data-skin="aurora"] .playback-dates button:hover,
  html[data-skin="aurora"] .soc-filters .soc-chip:hover {
    background:var(--au-control); color:var(--au-text); transform:none;
  }
  html[data-skin="aurora"] .glass-pill > button.active,
  html[data-skin="aurora"] .glass-pill > button[aria-pressed="true"],
  html[data-skin="aurora"] .playback-speed button.active,
  html[data-skin="aurora"] .playback-dates button.active,
  html[data-skin="aurora"] .soc-chip.active,
  html[data-skin="aurora"] .soc-filters .soc-chip.active,
  html[data-skin="aurora"] body.dark .playback-dates button.active:hover {
    background:var(--au-accent-soft); background-image:none;
    color:var(--au-accent); border-color:var(--au-accent-line);
    box-shadow:none;
  }

  /* Finestre, palette comandi, avvisi e HUD: superfici piene. */
  html[data-skin="aurora"] .modal-card,
  html[data-skin="aurora"] .command-card,
  html[data-skin="aurora"] .playback-panel,
  html[data-skin="aurora"] .toast-item,
  html[data-skin="aurora"] .emergency-hud {
    background:var(--au-surface); background-image:none;
    border:1px solid var(--au-line); color:var(--au-text);
    box-shadow:var(--au-shadow-lift);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .command-kbd {
    background:var(--au-control); border:1px solid var(--au-line); color:var(--au-muted);
  }
  /* Veli di finestre e palette: scuri, senza sfocatura. */
  html[data-skin="aurora"] .modal,
  html[data-skin="aurora"] .command-palette {
    background:rgba(11,13,18,.48);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  /* Palette comandi: campo senza bordo, righe piatte, accento su hover. */
  html[data-skin="aurora"] .command-head { border-bottom-color:var(--au-line); }
  html[data-skin="aurora"] .command-foot { border-top-color:var(--au-line); }
  html[data-skin="aurora"] .command-head input {
    background:transparent; color:var(--au-text);
    border:0; border-radius:0; box-shadow:none; padding:2px 0;
  }
  html[data-skin="aurora"] .command-head input::placeholder { color:var(--au-muted); opacity:1; }
  html[data-skin="aurora"] .command-close {
    background:var(--au-control); color:var(--au-muted);
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .command-close:hover {
    background:var(--au-control-hover); color:var(--au-text); transform:none;
  }
  html[data-skin="aurora"] .command-item {
    background:transparent; color:var(--au-text);
    border:0; box-shadow:none; transform:none;
  }
  html[data-skin="aurora"] .command-item:hover,
  html[data-skin="aurora"] .command-item.active {
    background:var(--au-accent-soft);
    box-shadow:inset 0 0 0 1px var(--au-accent-line);
    transform:none;
  }
  html[data-skin="aurora"] .command-main small,
  html[data-skin="aurora"] .command-state,
  html[data-skin="aurora"] .command-empty,
  html[data-skin="aurora"] .command-foot,
  html[data-skin="aurora"] .command-count { color:var(--au-muted); }
  html[data-skin="aurora"] .command-state.moving { color:var(--au-ok); }
  html[data-skin="aurora"] .command-state.alarm { color:var(--au-bad); }
  html[data-skin="aurora"] .command-hit { color:var(--au-accent); }
  html[data-skin="aurora"] .command-foot kbd {
    background:var(--au-control); border:1px solid var(--au-line); color:var(--au-muted);
  }
  /* Toast: icone piatte su tinta neutra, stato nel colore del simbolo. */
  html[data-skin="aurora"] .toast-item .toast-icon {
    background:var(--au-surface-2); color:var(--au-accent);
  }
  html[data-skin="aurora"] .toast-item.success .toast-icon {
    background:var(--au-surface-2); color:var(--au-ok);
  }
  html[data-skin="aurora"] .toast-item.error .toast-icon {
    background:var(--au-surface-2); color:var(--au-bad);
  }
  html[data-skin="aurora"] .glass-upload-wrapper {
    background-color:var(--au-surface-2); background-image:none;
    border:1px solid var(--au-line); box-shadow:none;
    backdrop-filter:none; -webkit-backdrop-filter:none;
    transition:none; transform:none;
  }
  html[data-skin="aurora"] .glass-upload-wrapper:hover {
    background-color:var(--au-control); background-image:none;
    box-shadow:none; transform:none;
  }
  html[data-skin="aurora"] .glass-upload-wrapper:active { transform:none; }
  html[data-skin="aurora"] .glass-upload-badge {
    background:var(--au-grad-fill); color:#FFFFFF;
    box-shadow:none; transition:none;
  }
  html[data-skin="aurora"] .glass-upload-state,
  html[data-skin="aurora"] .glass-upload-name { color:var(--au-text); }
  html[data-skin="aurora"] .glass-progress { background-color:var(--au-track); box-shadow:none; }
  html[data-skin="aurora"] .glass-progress-fill { box-shadow:none; transition:none; }
  html[data-skin="aurora"] .leaflet-control-zoom.leaflet-bar {
    background-color:var(--au-surface); background-image:none;
    border:1px solid var(--au-line); box-shadow:var(--au-shadow);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .leaflet-control-zoom.leaflet-bar a {
    background:transparent; color:var(--au-text); border-bottom-color:var(--au-line);
  }
  html[data-skin="aurora"] .leaflet-control-zoom.leaflet-bar a:hover {
    background:var(--au-surface-2);
  }
  html[data-skin="aurora"] .map-shell .leaflet-top.leaflet-left .leaflet-control-zoom a:first-child {
    border-right-color:var(--au-line);
  }
  /* Popup e attribuzione della mappa: superficie piena, testi e link AA. */
  html[data-skin="aurora"] .leaflet-popup-content-wrapper,
  html[data-skin="aurora"] .leaflet-popup-tip {
    background:var(--au-surface); color:var(--au-text);
    border:1px solid var(--au-line);
    box-shadow:var(--au-shadow-lift);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .leaflet-popup-content { color:var(--au-text); }
  html[data-skin="aurora"] .leaflet-popup-content a { color:var(--au-accent); }
  html[data-skin="aurora"] .leaflet-container a.leaflet-popup-close-button { color:var(--au-muted); }
  html[data-skin="aurora"] .leaflet-container a.leaflet-popup-close-button:hover { color:var(--au-text); }
  html[data-skin="aurora"] .leaflet-control-attribution {
    background:var(--au-surface); color:var(--au-muted);
    border:1px solid var(--au-line);
  }
  html[data-skin="aurora"] .leaflet-control-attribution a { color:var(--au-accent); }
  html[data-skin="aurora"] body.dark .map-shell,
  html[data-skin="aurora"] body.dark #map,
  html[data-skin="aurora"] body.dark .leaflet-container { background:var(--au-bg); }
  html[data-skin="aurora"] .map-glass {
    background-color:var(--au-surface); background-image:none;
    border:1px solid var(--au-line); box-shadow:var(--au-shadow);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  html[data-skin="aurora"] .map-glass:hover {
    background-color:var(--au-surface); background-image:none;
    border-color:var(--au-line); box-shadow:var(--au-shadow-lift);
  }
  html[data-skin="aurora"] .device-sidebar .device-item,
  html[data-skin="aurora"] body.dark .device-item {
    background:var(--au-surface-2); border:1px solid var(--au-line-soft);
  }
  html[data-skin="aurora"] .device-sidebar .device-item:hover { background:var(--au-control); }
  html[data-skin="aurora"] .device-sidebar .device-item.selected {
    background:var(--au-accent-soft); border-color:var(--au-accent-line);
  }
  html[data-skin="aurora"] .map-controls button {
    background:var(--au-control); color:var(--au-text);
    border:1px solid var(--au-line); box-shadow:none;
  }
  html[data-skin="aurora"] .map-controls button:hover { background:var(--au-control-hover); }
  html[data-skin="aurora"] .map-controls a { color:var(--au-accent); }
"""

# Su 390 px le sette card KPI stanno in due colonne compatte: numeri leggibili
# e nessuno scorrimento orizzontale.
_AURORA_RULES_MOBILE = """
  @media (max-width:640px) {
    html[data-skin="aurora"] #tab-dashboard > .tab-inner > .kpis {
      grid-template-columns:repeat(2, minmax(0, 1fr)); gap:10px;
    }
    html[data-skin="aurora"] .kpi.glass-card[data-tone] {
      min-height:126px; padding:12px 12px 11px; border-radius:18px;
    }
    html[data-skin="aurora"] .kpi-head { margin-bottom:8px; gap:6px; }
    html[data-skin="aurora"] .kpi-icon { width:28px; height:28px; flex-basis:28px; border-radius:10px; }
    html[data-skin="aurora"] .kpi-icon svg { width:15px; height:15px; }
    html[data-skin="aurora"] .kpi-tag { padding:3px 7px; font-size:8.5px; letter-spacing:.04em; }
    html[data-skin="aurora"] .kpi.glass-card[data-tone] .label { font-size:9.5px; letter-spacing:.05em; }
    html[data-skin="aurora"] .kpi.glass-card[data-tone] .value { font-size:30px; margin:2px 0 8px; }
    html[data-skin="aurora"] .kpi-spark { height:22px; }
    html[data-skin="aurora"] .kpi-meter { height:5px; margin-top:7px; }
  }
"""


def _aurora_css() -> str:
    day, night = AURORA_PALETTE["day"], AURORA_PALETTE["night"]
    parts = [
        "\n  /* ===== Veste \"Aurora\" (prototipo 2027): Notte opaca e Giorno bianco =====\n"
        "     Attiva con data-skin=\"aurora\" su <html> (?skin=aurora). Senza attributo\n"
        "     resta il tema attuale. Superfici piene, gradienti solo su indicatori e\n"
        "     stati; nessuna animazione, nessuna sfocatura. */\n",
        f"  html[data-skin=\"aurora\"] {{\n"
        f"    --au-grad-fill:{_aurora_gradient('fill', '120deg')};\n"
        f"    --au-grad-state:{_aurora_gradient('in_progress', '120deg')};\n"
        f"    --au-grad-vivid:{_aurora_gradient('vivid', '90deg')};\n"
        f"    background:{day['bg']};\n"
        f"  }}\n",
        f"  html[data-skin=\"aurora\"] body {{\n"
        f"    color-scheme:light;\n    {_aurora_vars('day')}{_aurora_shared_tokens('day')}\n"
        f"    background:{day['bg']};\n    color:{day['text']};\n  }}\n",
        f"  html[data-skin=\"aurora\"] body.dark {{\n"
        f"    color-scheme:dark;\n    {_aurora_vars('night')}{_aurora_shared_tokens('night')}\n"
        f"    background:{night['bg']};\n    color:{night['text']};\n  }}\n",
        _AURORA_RULES,
        _AURORA_SHELL_RULES,
    ]
    for tone, colors in AURORA_TONES.items():
        parts.append(
            f'  html[data-skin="aurora"] .kpi.glass-card[data-tone="{tone}"] '
            f'{{ --au-kpi-a:{colors["a"]}; --au-kpi-b:{colors["b"]}; --au-kpi-line:{colors["day_line"]}; }}\n'
            f'  html[data-skin="aurora"] body.dark .kpi.glass-card[data-tone="{tone}"] '
            f'{{ --au-kpi-line:{colors["night_line"]}; }}\n'
        )
    parts.append(_AURORA_RULES_MOBILE)
    return "".join(parts)


AURORA_CSS = _aurora_css()

DASHBOARD_CSS += LIQUID_GLASS_CSS + DASHBOARD_REDESIGN_CSS + MISSIONS_CSS + AURORA_CSS
LOGIN_CSS += LIQUID_GLASS_CSS + LOGIN_REDESIGN_CSS
REPORT_CSS += LIQUID_GLASS_CSS
VERIFY_CSS += LIQUID_GLASS_CSS
EXPIRED_CSS += LIQUID_GLASS_CSS

# Filtro di rifrazione: turbolenza morbida che sposta il backdrop di pochi
# pixel. scale basso = vetro spesso, non lente deformante; il testo davanti
# resta nitido perche' backdrop-filter tocca solo cio' che sta dietro.
GLASS_FILTER_SVG = (
    '<svg class="lg-refract-defs" width="0" height="0" aria-hidden="true" '
    'focusable="false">'
    '<filter id="lg-refract" x="-10%" y="-10%" width="120%" height="120%" '
    'color-interpolation-filters="sRGB">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.009 0.014" '
    'numOctaves="2" seed="7" result="noise"/>'
    '<feGaussianBlur in="noise" stdDeviation="1.2" result="soft"/>'
    '<feDisplacementMap in="SourceGraphic" in2="soft" scale="6" '
    'xChannelSelector="R" yChannelSelector="G"/>'
    '</filter>'
    '</svg>'
)


def with_glass_filter(page: str) -> str:
    """Inserisce i defs del filtro di rifrazione subito dopo il tag del body.

    Il filtro deve esistere nel documento perche' ``backdrop-filter`` lo
    referenzia per id; inserirlo qui evita un secondo giro di templating e
    lascia il markup delle pagine invariato quando il vetro non e' attivo.

    Il tag viene cercato solo dopo ``</head>``: cosi' un ``<body>`` citato
    dentro un commento o una regola del foglio di stile non puo' catturare
    l'inserimento (accadde con la nota dei defs fuori dal flusso).
    """
    if 'id="lg-refract"' in page:
        return page
    head_end = page.find("</head>")
    start = head_end if head_end != -1 else 0
    match = re.search(r"<body[^>]*>", page[start:])
    if match is None:
        return page
    cut = start + match.end()
    return page[:cut] + GLASS_FILTER_SVG + page[cut:]


_CUSTOM_BG_CONTROL = re.compile(r"[\x00-\x1f\x7f]")


def custom_bg_url(raw: str) -> str:
    """URL utilizzabile in ``url("...")``, oppure vuoto se non e' un'immagine.

    Accetta URL assoluti (http/https), protocollo-relativi (//cdn/...),
    percorsi assoluti (/statici/...), relativi (statici/sfondo.jpg) e
    ``data:image/...``. Rifiuta gli altri schemi e i caratteri di controllo.
    Le virgolette e la barra rovesciata vengono protette, perche' chiuderebbero
    la stringa CSS; il valore resta comunque confinato dentro ``url()``.
    """
    value = raw.strip()
    if not value or _CUSTOM_BG_CONTROL.search(value):
        return ""
    parts = urlsplit(value)
    scheme = parts.scheme.lower()
    if scheme not in ("", "http", "https", "data"):
        return ""
    if scheme in ("http", "https") and not parts.netloc:
        return ""
    is_data = value[:11].lower().startswith("data:image/")
    if scheme == "data" and not is_data:
        return ""
    # Parentesi e punti e virgola non servono in un URL vero: senza questa
    # regola un valore come "url(x);background:red" passerebbe per un percorso.
    if not is_data and any(ch in value for ch in "();"):
        return ""
    return value.replace("\\", "\\\\").replace('"', '\\"')


def custom_bg_attrs(raw: str) -> str:
    """Attributi del <body> per lo sfondo aziendale gia' risolto lato server.

    La classe ``has-custom-bg`` viaggia nell'HTML: il primo paint ha gia' foto
    e velo (niente lampo senza sfondo) e il livello funziona anche sulle pagine
    pubbliche che non caricano lo script del tema. ``raw`` e' l'URL scelto per
    il tenant attivo (o il valore predefinito del server).
    """
    url = custom_bg_url(raw)
    if not url:
        return ""
    return (
        ' class="has-custom-bg" style="--custom-bg-image:url(&quot;'
        + html.escape(url, quote=True)
        + '&quot;)"'
    )


def with_custom_bg(page: str, bg_url: str = "") -> str:
    """Inserisce gli attributi dello sfondo nel primo <body> della pagina."""
    attrs = custom_bg_attrs(bg_url)
    if not attrs:
        return page
    return page.replace("<body>", "<body" + attrs + ">", 1)
