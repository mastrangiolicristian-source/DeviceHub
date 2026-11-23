"""Design system visionOS della piattaforma.

Un solo modulo per tutto il CSS: ``TOKENS`` definisce i valori, ``BASE_CSS`` i
componenti comuni (vetro, campi, bottoni, tabelle, badge), poi ogni superficie
aggiunge le proprie regole e viene servita gia' completa. Le pagine non hanno
piu' fogli di stile inline: importano ``DASHBOARD_CSS``, ``LOGIN_CSS``,
``REPORT_CSS``, ``VERIFY_CSS`` o ``EXPIRED_CSS``.
"""

TOKENS = """
  :root {
    --text:#1d1d1f; --ink:#1d1d1f; --muted:rgba(60,60,67,.62);
    --line:rgba(255,255,255,.55); --glass-line:rgba(255,255,255,.68);
    --accent:#0a84ff; --ok:#1c8a3c; --warn:#b25000; --bad:#d70015;
    --paper:rgba(255,255,255,.55); --bg:#efe9e0;
    --surface:linear-gradient(155deg,rgba(255,255,255,.66),rgba(255,255,255,.40));
    --shadow:0 26px 60px rgba(45,35,25,.16);
    --blur:blur(40px) saturate(180%);
  }
"""

BASE_CSS = TOKENS + """
  * { box-sizing:border-box; }
  html { background:#ece5da; }
  body {
    margin:0; min-height:100vh; color:var(--text);
    font:14px/1.55 -apple-system,BlinkMacSystemFont,'SF Pro Display','SF Pro Text','Segoe UI',Roboto,sans-serif;
    -webkit-font-smoothing:antialiased;
    background:
      radial-gradient(1000px 680px at 8% -12%, rgba(255,196,140,.5), transparent 62%),
      radial-gradient(900px 640px at 102% 2%, rgba(150,200,255,.5), transparent 58%),
      radial-gradient(1100px 780px at 78% 104%, rgba(182,220,192,.42), transparent 64%),
      linear-gradient(160deg,#f8f4ee 0%,#efe8dd 52%,#eae5df 100%) fixed;
    background-color:#efe8dd;
  }
  body::before, body::after {
    content:""; position:fixed; z-index:-1; border-radius:50%;
    pointer-events:none; filter:blur(90px);
  }
  body::before {
    width:520px; height:520px; left:-160px; top:-80px;
    background:radial-gradient(circle at 40% 45%,rgba(255,201,138,.5),transparent 62%);
  }
  body::after {
    width:560px; height:560px; right:-180px; bottom:-120px;
    background:radial-gradient(circle at 60% 55%,rgba(169,201,255,.45),transparent 62%);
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
  a { color:#0a5cc4; }
  header {
    display:flex; justify-content:space-between; align-items:center;
    gap:16px; flex-wrap:wrap;
    margin:14px 16px 0; padding:14px 20px; border-radius:24px;
    background:rgba(255,255,255,.55); border:1px solid var(--glass-line);
    box-shadow:0 18px 40px rgba(45,35,25,.14), inset 0 1px 0 rgba(255,255,255,.9);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    position:sticky; top:12px; z-index:50;
  }
  .panel, .card {
    background:var(--surface); color:var(--text);
    border:1px solid var(--glass-line); border-radius:26px; padding:22px;
    box-shadow:0 26px 60px rgba(45,35,25,.16),
               0 0 0 1px rgba(255,255,255,.15),
               inset 0 1px 0 rgba(255,255,255,.9);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
  }
  .card { border-radius:28px; }
  .card button {
    background:linear-gradient(180deg,#0a84ff,#0069d9); color:#fff;
    border-color:rgba(255,255,255,.45);
    box-shadow:0 10px 24px rgba(10,132,255,.3);
  }
  .card button:hover { background:linear-gradient(180deg,#2090ff,#0073ea); }
  .card input, .card textarea {
    background:rgba(255,255,255,.7); border-color:rgba(60,60,67,.14);
  }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:14px; }
  .kpi {
    padding:16px; border-radius:24px;
    background:var(--surface); border:1px solid var(--glass-line);
    box-shadow:0 18px 40px rgba(45,35,25,.13),
               0 0 0 1px rgba(255,255,255,.15),
               inset 0 1px 0 rgba(255,255,255,.9);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    color:var(--text);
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
    background:rgba(255,255,255,.55); color:var(--text);
    border:1px solid rgba(255,255,255,.78); border-radius:14px;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.9);
    backdrop-filter:blur(20px) saturate(160%);
  }
  input:focus, select:focus, textarea:focus {
    outline:none; border-color:rgba(10,132,255,.55);
    box-shadow:0 0 0 4px rgba(10,132,255,.15);
  }
  input::placeholder, textarea::placeholder { color:rgba(60,60,67,.45); }
  input[type=file]::file-selector-button {
    margin-right:10px; padding:7px 12px; border-radius:10px;
    border:1px solid rgba(255,255,255,.8); background:rgba(255,255,255,.8);
    color:var(--text); font-weight:600; cursor:pointer;
  }
  input[type=file]::file-selector-button:hover { background:#fff; }
  input[type=color] {
    padding:3px; width:52px; height:34px; border-radius:10px;
    background:rgba(255,255,255,.55); border:1px solid rgba(255,255,255,.8);
  }
  button {
    padding:8px 15px; font-size:12.5px;
    background:rgba(255,255,255,.55); color:var(--text);
    border:1px solid rgba(255,255,255,.8); border-radius:14px;
    font-weight:600; cursor:pointer;
    box-shadow:0 8px 18px rgba(45,35,25,.1), inset 0 1px 0 rgba(255,255,255,.95);
    backdrop-filter:blur(20px) saturate(160%);
    transition:transform .15s ease, box-shadow .15s ease, background .15s ease;
  }
  button:hover { background:rgba(255,255,255,.74); transform:translateY(-1px); }
  button:disabled { opacity:.5; cursor:not-allowed; transform:none; }
  button.ok {
    background:linear-gradient(180deg,#0a84ff,#0069d9); color:#fff;
    border-color:rgba(255,255,255,.45);
    box-shadow:0 10px 24px rgba(10,132,255,.3);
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
    padding:8px; border-bottom:1px solid rgba(60,60,67,.12);
  }
  td { padding:10px 8px; border-bottom:1px solid rgba(60,60,67,.09); }
  tbody tr:hover { background:rgba(255,255,255,.35); }
  code { color:#0a5cc4; }
  .badge {
    display:inline-block; padding:2px 9px; border-radius:999px;
    font-size:10.5px; font-weight:700; border:1px solid transparent;
  }
  .badge.on, .badge.ok, .badge.active {
    background:rgba(52,199,89,.16); color:#1c7c34; border-color:rgba(52,199,89,.3);
  }
  .badge.off, .badge.pending, .badge.offline {
    background:rgba(120,120,128,.12); color:#5a5a5f; border-color:rgba(120,120,128,.2);
  }
  .badge.warn {
    background:rgba(255,159,10,.16); color:#9a5b00; border-color:rgba(255,159,10,.32);
  }
  .badge.bad {
    background:rgba(255,69,58,.14); color:#c31d10; border-color:rgba(255,69,58,.3);
  }
  .row { display:flex; gap:8px; flex-wrap:wrap; align-items:center; }
  .empty { color:var(--muted); padding:14px 0; }
  #log {
    font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:11.5px;
    white-space:pre-wrap; max-height:230px; overflow:auto; color:var(--muted);
  }
  pre#prov {
    display:none; margin:12px 0 0; padding:14px; border-radius:14px;
    background:rgba(255,255,255,.7); border:1px solid rgba(255,255,255,.8);
    font-size:11.5px; white-space:pre-wrap; overflow:auto; color:var(--text);
  }
  .err { color:var(--bad); }
  .okv { color:var(--ok); }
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
  /* ===== Shell: sidebar fluttuante + area di lavoro ===== */
  .app-shell { display:flex; align-items:stretch; min-height:100vh; }
  .workspace { flex:1; min-width:0; display:flex; flex-direction:column; }
  main, .tab-inner, .panel, .kpis, .grid2 { min-width:0; }
  main {
    width:100%; max-width:1320px; margin:22px auto;
    padding:0 24px 130px; display:flex; flex-direction:column; gap:18px;
  }

  /* Barra superiore */
  .topbar {
    display:flex; justify-content:space-between; align-items:center;
    gap:14px; flex-wrap:wrap;
    margin:14px 16px 0; padding:12px 20px;
    background:rgba(255,255,255,.55);
    border:1px solid var(--glass-line); border-radius:24px;
    box-shadow:0 18px 40px rgba(45,35,25,.14),
               0 0 0 1px rgba(255,255,255,.15),
               inset 0 1px 0 rgba(255,255,255,.9);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    position:sticky; top:12px; z-index:900;
  }
  .brand { display:flex; align-items:center; gap:10px; min-width:0; }
  .brand-mark {
    width:28px; height:28px; flex:0 0 28px; border-radius:10px;
    background:linear-gradient(135deg,#ff9f0a,#ff6b35);
    box-shadow:0 8px 20px rgba(255,138,40,.35);
  }
  .brand h1 { font-size:15px; margin:0; color:var(--text); }
  .brand .sub { font-size:11.5px; }
  .brand-badge {
    padding:5px 12px; border-radius:999px; white-space:nowrap;
    background:rgba(10,132,255,.12); color:#0a5cc4;
    border:1px solid rgba(10,132,255,.22);
    font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase;
  }
  .tools { display:flex; align-items:center; gap:8px; flex-wrap:wrap; min-width:0; }
  .topbar .badge, .topbar .sub { white-space:nowrap; }

  /* Sidebar */
  .sidebar {
    width:292px; flex:0 0 292px; position:sticky; top:0; height:100vh; z-index:110;
    display:flex; flex-direction:column; gap:7px; padding:18px 14px;
    overflow-y:auto;
    background:rgba(255,255,255,.42);
    border-right:1px solid var(--glass-line);
    box-shadow:0 26px 60px rgba(45,35,25,.18),
               inset 0 1px 0 rgba(255,255,255,.85);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    scrollbar-width:thin; scrollbar-color:rgba(60,60,67,.25) transparent;
  }
  .sidebar::-webkit-scrollbar { width:6px; }
  .sidebar::-webkit-scrollbar-thumb { background:rgba(60,60,67,.22); border-radius:999px; }
  .sidebar::-webkit-scrollbar-track { background:transparent; }
  .sidebar .brand { padding:2px 6px 8px; }
  .sidebar-search { position:relative; margin-bottom:2px; }
  .sidebar-search input { width:100%; padding:10px 13px; font-size:12.5px; }
  .side-results {
    position:absolute; top:calc(100% + 6px); left:0; right:0; z-index:400;
    display:none; overflow:hidden;
    background:rgba(252,250,246,.97);
    border:1px solid rgba(255,255,255,.82); border-radius:18px;
    box-shadow:0 24px 50px rgba(45,35,25,.22);
    backdrop-filter:blur(30px) saturate(180%);
    -webkit-backdrop-filter:blur(30px) saturate(180%);
  }
  .side-results.open { display:block; }
  .side-results button {
    display:block; width:100%; text-align:left;
    padding:9px 12px; font-size:12px; font-weight:500;
    background:transparent; border:0; border-radius:0; box-shadow:none;
    color:var(--text); backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  .side-results button:hover { background:rgba(10,132,255,.1); transform:none; }
  .side-results small { display:block; color:var(--muted); font-size:10.5px; margin-top:1px; }
  .side-results .side-empty { padding:9px 12px; font-size:12px; color:var(--muted); }
  .side-user {
    display:flex; align-items:center; gap:12px; padding:12px 14px;
    background:rgba(255,255,255,.5);
    border:1px solid rgba(255,255,255,.7); border-radius:18px;
  }
  .side-avatar {
    width:38px; height:38px; flex:0 0 38px; border-radius:50%;
    display:flex; align-items:center; justify-content:center;
    font-size:13px; font-weight:700; color:#fff;
    background:linear-gradient(135deg,#ff9f0a,#ff6b35);
    box-shadow:0 8px 18px rgba(255,138,40,.32);
  }
  .side-user h4 { margin:0; font-size:13.5px; color:var(--text); }
  .side-user p { margin:2px 0 0; font-size:11px; color:var(--muted); }
  .side-group-title {
    padding:9px 10px 1px; font-size:10.5px; font-weight:600;
    text-transform:uppercase; letter-spacing:.12em; color:rgba(60,60,67,.5);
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
    background:rgba(10,132,255,.14);
    border-color:rgba(10,132,255,.32); color:#0a4f9e;
  }
  .side-nav .ico { width:18px; text-align:center; }
  .side-nav .count {
    margin-left:auto; padding:1px 8px; border-radius:999px;
    background:rgba(60,60,67,.08); color:var(--muted); font-size:10.5px;
  }
  .side-nav button.active .count { background:rgba(10,132,255,.16); color:#0a4f9e; }
  .side-status { justify-content:space-between; cursor:default; }
  .side-status .badge { margin-left:auto; }
  .side-toggle-row {
    display:flex; align-items:center; justify-content:space-between; gap:10px;
    padding:9px 11px; border-radius:16px;
    background:rgba(255,255,255,.45); border:1px solid rgba(255,255,255,.7);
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
  .switch input:focus-visible + .slider { outline:2px solid #0a84ff; outline-offset:2px; }
  .menu-toggle { display:none; padding:6px 11px; font-size:15px; line-height:1; }
  .side-close {
    display:none; margin-left:auto; padding:0 4px; font-size:22px; line-height:1;
    background:transparent; border:0; box-shadow:none; color:var(--muted);
  }
  #side-scrim { display:none; }
  body.side-lock { overflow:hidden; }

  /* Dock inferiore */
  .dock {
    position:fixed; bottom:16px; left:50%; transform:translateX(-50%);
    display:flex; gap:6px; padding:8px 12px; overflow-x:auto; overflow-y:hidden;
    max-width:96vw; z-index:1000; scrollbar-width:none; scroll-behavior:smooth;
    background:rgba(255,255,255,.58);
    border:1px solid var(--glass-line); border-radius:26px;
    box-shadow:0 26px 60px rgba(45,35,25,.2),
               inset 0 1px 0 rgba(255,255,255,.9);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    -webkit-mask-image:linear-gradient(to right, transparent 0, #000 14px, #000 calc(100% - 14px), transparent 100%);
    mask-image:linear-gradient(to right, transparent 0, #000 14px, #000 calc(100% - 14px), transparent 100%);
  }
  .dock::-webkit-scrollbar { display:none; }
  .dock button {
    flex:0 0 auto; white-space:nowrap; padding:7px 13px; font-size:12px;
    border-radius:16px; background:transparent; border-color:transparent;
    box-shadow:none; color:var(--muted);
    backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  .dock button:hover { background:rgba(255,255,255,.6); color:var(--text); transform:none; }
  .dock button.active {
    background:rgba(10,132,255,.16); color:#0a4f9e;
    border-color:rgba(10,132,255,.32);
  }

  /* Contenuto delle schede */
  .tab { display:none; }
  .tab.active { display:block; }
  .tab-inner { display:flex; flex-direction:column; gap:18px; }
  .grid2 { display:grid; grid-template-columns:1fr 1fr; gap:18px; }
  .kpi { transition:transform .2s ease, box-shadow .2s ease; }
  .kpi:hover {
    transform:translateY(-2px);
    box-shadow:0 26px 54px rgba(45,35,25,.2);
  }
  .scroll { max-height:430px; overflow:auto; border-radius:18px; -webkit-overflow-scrolling:touch; }
  .chips { display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }
  .chip {
    font-size:12px; padding:6px 10px; border-radius:999px;
    background:rgba(255,255,255,.45);
    border:1px solid rgba(255,255,255,.7); color:var(--muted);
  }
  .chip.live { border-color:rgba(52,199,89,.5); color:#1c7c34; }
  .chip.partial { border-color:rgba(255,159,10,.5); color:#9a5b00; }
  .chip.hardware { border-color:rgba(10,132,255,.45); color:#0a5cc4; }
  .chip.planned { opacity:.62; }
  #kpi-moving { color:#0a5cc4; }
  .pending-note {
    border-left:3px solid #ff9f0a; padding-left:12px;
    color:var(--muted); font-size:12.5px;
  }

  /* Dialoghi e messaggi */
  .modal {
    position:fixed; inset:0; display:none; align-items:center; justify-content:center;
    padding:20px; z-index:1400; background:rgba(40,32,24,.28);
    backdrop-filter:blur(24px); -webkit-backdrop-filter:blur(24px);
  }
  .modal.open { display:flex; }
  .modal-card {
    width:100%; max-width:420px; padding:20px; border-radius:28px;
    background:rgba(252,250,246,.9); border:1px solid rgba(255,255,255,.9);
    box-shadow:0 40px 100px rgba(40,30,20,.35),
               inset 0 1px 0 rgba(255,255,255,.95);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    color:var(--text);
  }
  .modal-card h3 { margin:0 0 8px; font-size:15px; color:var(--text); }
  #toast {
    position:fixed; left:50%; bottom:112px;
    transform:translateX(-50%) translateY(18px);
    background:rgba(252,250,246,.94); color:var(--text);
    border:1px solid rgba(255,255,255,.8); border-radius:16px;
    padding:11px 16px; font-size:12.5px; max-width:72vw;
    opacity:0; pointer-events:none; transition:.22s; z-index:1350;
    box-shadow:0 24px 60px rgba(45,35,25,.28);
    backdrop-filter:blur(30px) saturate(180%);
    -webkit-backdrop-filter:blur(30px) saturate(180%);
  }
  #toast.show { opacity:1; transform:translateX(-50%) translateY(0); }
  #toast.bad { border-color:rgba(215,0,21,.35); color:#b00015; }
  #toast.okv { border-color:rgba(28,138,60,.35); color:#137a32; }
  #offline-banner {
    background:rgba(255,159,10,.16); color:#7a4a00;
    border:1px solid rgba(255,159,10,.35); border-radius:16px;
  }

  /* Mappa */
  .map-shell {
    position:relative; height:calc(100vh - 220px); min-height:520px;
    margin:0 18px 8px; border-radius:32px; overflow:hidden;
    background:#e9e3da; border:1px solid var(--glass-line);
    box-shadow:0 30px 70px rgba(45,35,25,.2);
  }
  #map { position:absolute; inset:0; width:100%; height:100%; background:#e9e3da; }
  .leaflet-container { background:#e9e3da; font:inherit; }
  .leaflet-tile-pane { filter:none; }
  .map-glass {
    position:absolute; z-index:600;
    background:rgba(255,255,255,.62);
    border:1px solid var(--glass-line); border-top-color:#fff; border-radius:24px;
    box-shadow:0 24px 60px rgba(45,35,25,.18),
               inset 0 1px 0 rgba(255,255,255,.9);
    backdrop-filter:var(--blur); -webkit-backdrop-filter:var(--blur);
    color:var(--text); animation:panelIn .35s ease both;
  }
  @keyframes panelIn {
    from { opacity:0; transform:translateY(10px) scale(.985); }
    to { opacity:1; transform:translateY(0) scale(1); }
  }
  .map-search-panel {
    top:18px; left:20px; width:min(360px, calc(100% - 400px));
    display:flex; align-items:center; gap:10px; padding:8px 14px;
  }
  .map-search-panel input {
    width:100%; padding:6px 0; font-size:13px;
    background:transparent; border:0; box-shadow:none;
    color:var(--text); backdrop-filter:none; -webkit-backdrop-filter:none;
  }
  .map-search-panel input:focus { background:transparent; border:0; box-shadow:none; }
  .map-search-panel input::placeholder { color:rgba(60,60,67,.45); }
  .search-icon {
    width:11px; height:11px; flex:0 0 auto; position:relative;
    border:2px solid #0a84ff; border-radius:50%; box-shadow:none;
  }
  .search-icon::after {
    content:''; position:absolute; width:2px; height:6px; right:-3px; bottom:-4px;
    background:#0a84ff; transform:rotate(-45deg); border-radius:2px;
  }
  .map-count {
    font-size:11px; font-weight:700; color:#0a5cc4;
    background:rgba(10,132,255,.12); border-radius:999px; padding:3px 8px;
    white-space:nowrap;
  }
  .device-sidebar {
    top:82px; left:20px; bottom:82px; width:280px; padding:14px;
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
    scrollbar-color:rgba(60,60,67,.25) transparent;
  }
  .device-list::-webkit-scrollbar { width:6px; }
  .device-list::-webkit-scrollbar-thumb { background:rgba(60,60,67,.22); border-radius:999px; }
  .device-item {
    display:flex; align-items:center; gap:10px; width:100%; text-align:left;
    padding:9px 10px; border-radius:16px;
    background:rgba(255,255,255,.45); color:var(--text);
    border:1px solid transparent; box-shadow:none;
    font-size:inherit; font-weight:400;
    transition:background .18s ease, border-color .18s ease, transform .18s ease;
  }
  .device-item:hover { background:rgba(255,255,255,.68); transform:translateX(2px); }
  .device-item.selected {
    background:rgba(10,132,255,.14); border-color:rgba(10,132,255,.42);
    box-shadow:0 6px 18px rgba(10,132,255,.15);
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
    scrollbar-width:thin; scrollbar-color:rgba(60,60,67,.25) transparent;
  }
  .vehicle-card::-webkit-scrollbar { width:6px; }
  .vehicle-card::-webkit-scrollbar-thumb { background:rgba(60,60,67,.22); border-radius:999px; }
  .vehicle-head { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; }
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
    background:rgba(255,255,255,.45); border:1px solid rgba(255,255,255,.65);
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
    background:rgba(255,255,255,.45);
    border:1px solid rgba(255,255,255,.65);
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
  .vehicle-actions button {
    flex:1; min-height:38px; padding:6px 8px; border-radius:12px;
    font-size:11px; font-weight:700;
    background:rgba(255,255,255,.5); color:#0a5cc4;
    border:1px solid rgba(10,132,255,.25); box-shadow:none;
  }
  .vehicle-actions button:hover {
    background:#fff; color:#004a99; border-color:rgba(10,132,255,.5);
  }
  .vehicle-actions button.ok {
    background:linear-gradient(180deg,#0a84ff,#0069d9);
    color:#fff; border-color:rgba(255,255,255,.5);
    box-shadow:0 8px 24px rgba(10,132,255,.32);
  }
  .vehicle-actions button.active {
    background:rgba(10,132,255,.16); color:#0a4f9e;
    border-color:rgba(10,132,255,.4);
  }
  .map-controls {
    bottom:18px; left:20px; display:flex; flex-wrap:wrap; align-items:center;
    gap:8px; padding:9px 12px; max-width:calc(100% - 390px);
    color:var(--muted);
  }
  .map-controls button {
    padding:6px 11px; font-size:11.5px; border-radius:10px;
    background:rgba(255,255,255,.6); color:var(--text);
    border:1px solid rgba(255,255,255,.78);
  }
  .map-controls button:hover { background:#fff; }
  .map-controls a { font-size:11px; color:#0a5cc4; text-decoration:none; }
  .map-controls #map-note { font-size:10.5px; color:var(--muted); }
  .map-hint { display:none; }
  .gmaps-frame {
    position:absolute; inset:0; width:100%; height:100%;
    border:0; border-radius:0; z-index:450; display:none;
  }
  .maps-google .gmaps-frame { display:block; }
  .maps-google #map { display:none; }
  .map-under { max-width:1320px; margin:0 auto; padding:0 18px 110px; }
  .fleet-marker { filter:drop-shadow(0 2px 6px rgba(45,35,25,.45)); }
  .gps-route {
    filter:drop-shadow(0 0 6px rgba(10,132,255,.6))
           drop-shadow(0 0 14px rgba(10,132,255,.28));
  }
  .gps-marker-host { background:none; border:0; }
  .gps-marker {
    position:relative; width:38px; height:38px; border-radius:50%;
    display:grid; place-items:center; background:#fff;
    border:2.5px solid var(--state, #0a84ff);
    box-shadow:0 0 16px var(--state, #0a84ff), 0 5px 16px rgba(45,35,25,.45);
    transition:border-color .25s ease, box-shadow .25s ease, transform .2s ease;
  }
  .gps-marker:hover { transform:scale(1.08); }
  .gps-marker svg.gps-arrow {
    width:17px; height:17px; fill:var(--state, #0a84ff);
    transition:transform .55s cubic-bezier(.2,.8,.2,1);
  }
  .gps-marker.selected {
    box-shadow:0 0 24px rgba(10,132,255,.6), 0 5px 18px rgba(45,35,25,.45);
  }
  .gps-ping {
    position:absolute; inset:-9px; border-radius:50%;
    border:2px solid #0a84ff; opacity:0; pointer-events:none;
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
    background:rgba(252,250,246,.94); color:var(--text);
    border:1px solid rgba(255,255,255,.8); border-radius:16px;
    box-shadow:0 18px 40px rgba(45,35,25,.2);
    backdrop-filter:blur(24px) saturate(180%);
  }
  .leaflet-popup-content { margin:12px 14px; font-size:12px; }
  .leaflet-popup-content a { color:#0a5cc4; }
  .leaflet-container a.leaflet-popup-close-button { color:var(--muted); }
  .leaflet-bar a {
    background:rgba(255,255,255,.85); color:var(--text);
    border-color:rgba(60,60,67,.12);
  }
  .leaflet-bar a:hover { background:#fff; }
  .leaflet-control-attribution {
    background:rgba(250,247,242,.82); color:var(--muted);
    border-radius:8px 0 0 0; padding:2px 6px;
  }
  .leaflet-control-attribution a { color:#0a5cc4; }
  .photo { overflow:hidden; border-radius:18px; }
  .photo img {
    display:block; width:100%; border-radius:18px; transition:transform .35s ease;
  }
  .photo:hover img { transform:scale(1.04); }

  /* Storico percorsi: player in vetro chiaro */
  body.history-mode .vehicle-card { display:none; }
  body.history-mode .map-controls { display:none; }
  body.history-mode .device-sidebar .device-item:not(.selected) { display:none; }
  .playback-panel {
    left:50%; bottom:20px; transform:translateX(-50%);
    width:min(820px, calc(100% - 120px)); padding:16px 18px 13px;
    z-index:680; animation:none;
    background:rgba(252,250,246,.86);
    border:1px solid rgba(255,255,255,.8); border-top-color:#fff;
    border-radius:24px;
    box-shadow:0 24px 60px rgba(45,35,25,.28),
               inset 0 1px 0 rgba(255,255,255,.95);
    backdrop-filter:blur(30px) saturate(180%);
    -webkit-backdrop-filter:blur(30px) saturate(180%);
    color:var(--text);
  }
  .playback-panel[hidden] { display:none; }
  .playback-head { display:flex; align-items:center; gap:16px; flex-wrap:wrap; }
  .playback-ident { min-width:120px; }
  .playback-ident > span {
    display:block; font-size:8.5px; font-weight:800; text-transform:uppercase;
    letter-spacing:.12em; color:#0a5cc4;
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
    background:rgba(255,255,255,.45); border:1px solid rgba(255,255,255,.7);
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
    background:rgba(255,255,255,.5); color:#0a4f9e;
    border:1px solid rgba(10,132,255,.3);
  }
  .playback-exit:hover {
    background:rgba(255,69,58,.12); color:#c31d10;
    border-color:rgba(255,69,58,.3);
  }
  .playback-main { display:flex; align-items:center; gap:10px; margin-top:13px; }
  .playback-play {
    flex:0 0 auto; width:44px; height:44px; border-radius:50%; padding:0;
    display:grid; place-items:center; font-size:15px; font-weight:900; line-height:1;
    background:linear-gradient(180deg,#0a84ff,#0069d9);
    border:1px solid rgba(255,255,255,.5); color:#fff;
    box-shadow:0 8px 22px rgba(10,132,255,.35);
  }
  .playback-play:hover { filter:brightness(1.1); }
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
    background:rgba(10,132,255,.15); color:#0a4f9e;
    box-shadow:inset 0 0 0 1px rgba(10,132,255,.3);
  }
  .playback-live {
    margin-left:auto; display:flex; flex-direction:column; gap:1px; text-align:right;
  }
  .playback-live strong {
    font-size:17px; color:var(--text); font-variant-numeric:tabular-nums;
  }
  .playback-live span { font-size:10px; font-weight:700; color:#0a5cc4; }
  .playback-slider {
    -webkit-appearance:none; appearance:none; width:100%; height:6px;
    margin:14px 0 8px; border-radius:999px; padding:0; outline:none; cursor:pointer;
    border:0; box-shadow:none;
    background:linear-gradient(90deg,#0a84ff var(--progress,0%),rgba(60,60,67,.16) var(--progress,0%));
  }
  .playback-slider::-webkit-slider-thumb {
    -webkit-appearance:none; appearance:none; width:16px; height:16px;
    border-radius:50%; background:#fff; border:2px solid #0a84ff;
    box-shadow:0 2px 8px rgba(10,132,255,.35);
  }
  .playback-slider::-moz-range-thumb {
    width:14px; height:14px; border-radius:50%; background:#fff;
    border:2px solid #0a84ff; box-shadow:0 2px 8px rgba(10,132,255,.35);
  }
  .playback-foot {
    display:flex; align-items:center; justify-content:space-between; gap:10px;
  }
  .playback-dates { display:flex; align-items:center; gap:5px; }
  .playback-dates button {
    min-height:27px; padding:4px 10px; border-radius:8px;
    font-size:10px; font-weight:700;
    background:rgba(255,255,255,.5); color:var(--muted);
    border:1px solid rgba(255,255,255,.7); box-shadow:none;
  }
  .playback-dates button:hover { color:var(--text); transform:none; }
  .playback-dates button.active {
    background:rgba(10,132,255,.14); color:#0a4f9e;
    border-color:rgba(10,132,255,.3);
  }
  .playback-dates label {
    display:flex; align-items:center; gap:5px; font-size:9px; font-weight:700;
    text-transform:uppercase; letter-spacing:.05em; color:var(--muted);
  }
  .playback-dates input[type="date"] {
    width:120px; min-height:27px; padding:3px 6px; font-size:10px;
    background:rgba(255,255,255,.55); color:var(--text);
    border:1px solid rgba(255,255,255,.75); border-radius:8px;
    color-scheme:light;
  }
  .playback-foot > span { font-size:9px; color:var(--muted); white-space:nowrap; }

  /* Adattamenti */
  @media (min-width:1101px) {
    .sidebar {
      width:280px; flex:0 0 280px; margin:14px 0 14px 14px;
      height:calc(100vh - 28px); top:14px; border-radius:28px;
      border:1px solid var(--glass-line);
    }
    .topbar {
      width:max-content; max-width:calc(100% - 32px);
      margin-left:auto; margin-right:auto; justify-content:flex-end;
    }
    .topbar .brand { display:none; }
    .dock { display:none; }
  }
  @media (max-width:1100px) {
    body { padding-bottom:110px; }
    .menu-toggle { display:inline-flex; align-items:center; }
    .sidebar {
      position:fixed; top:0; bottom:0; left:0; height:100vh; margin:0;
      width:min(88vw,320px); z-index:1300;
      background:rgba(250,247,242,.9);
      border-right:1px solid var(--glass-line); border-radius:0 28px 28px 0;
      box-shadow:0 26px 60px rgba(45,35,25,.24);
      transform:translateX(-102%); transition:transform .22s ease;
    }
    .sidebar.open { transform:none; }
    .side-close { display:inline-flex; }
    #side-scrim {
      position:fixed; inset:0; z-index:1290; background:rgba(40,32,24,.3);
      backdrop-filter:blur(6px); -webkit-backdrop-filter:blur(6px);
    }
    #side-scrim.open { display:block; }
  }
  @media (max-width:900px) {
    .grid2 { grid-template-columns:1fr; }
    .map-shell { height:calc(100dvh - 235px); min-height:430px; margin:0 10px; }
    .map-search-panel { left:12px; right:12px; top:12px; width:auto; }
    .device-sidebar {
      left:12px; right:12px; top:76px; bottom:auto;
      max-height:27%; width:auto;
    }
    .vehicle-card {
      display:block; top:auto; left:12px; right:12px; bottom:86px;
      width:auto; max-height:46%; padding:14px; border-radius:20px;
    }
    .vehicle-plate { font-size:20px; }
    .vehicle-grid { gap:6px; margin-top:10px; }
    .vehicle-grid div { padding:7px 8px; }
    .vehicle-grid strong { font-size:11px; }
    .vehicle-actions button { font-size:10px; }
    .map-controls {
      left:12px; right:12px; bottom:10px; max-width:none;
      padding:6px 8px; gap:6px;
    }
    .map-controls #map-note { display:none; }
    .map-under { padding:0 10px 110px; }
    body.history-mode .device-sidebar,
    body.history-mode .map-search-panel { display:none; }
    body.history-mode .leaflet-control-zoom { display:none; }
    .playback-panel {
      left:8px; right:8px; bottom:10px; transform:none;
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
    .topbar { margin:10px 10px 0; padding:10px 12px; top:8px; }
    .topbar .brand { width:100%; }
    .topbar .tools {
      flex-wrap:nowrap; width:100%; overflow-x:auto; padding-bottom:2px;
    }
    .topbar .tools > * { flex:0 0 auto; }
    .topbar .tools::-webkit-scrollbar { display:none; }
    main { margin:14px auto; padding:0 12px 130px; }
    .panel { padding:14px; border-radius:24px; }
    .kpis { grid-template-columns:repeat(2, minmax(0, 1fr)); }
    .kpi { padding:13px 14px; }
    .kpi .value { font-size:21px; }
    .dock { bottom:8px; max-width:98vw; padding:6px 8px; }
    .dock button { padding:6px 10px; font-size:11px; }
  }
  @media (prefers-reduced-motion:reduce) {
    .map-glass, .kpi, button, .photo img, .device-item { transition:none; animation:none; }
    .gps-marker.selected .gps-ping { animation:none; opacity:.7; }
    .gps-marker svg.gps-arrow { transition:none; }
  }
"""


LOGIN_CSS = BASE_CSS + """
  body {
    display:grid; place-items:center; padding:24px;
  }
  .card { width:100%; max-width:390px; padding:30px; }
  .card h1 { font-size:24px; margin:0 0 4px; font-weight:600; }
  .card .sub { font-size:12px; margin-bottom:18px; }
  label {
    display:block; margin:14px 0 6px; font-size:10px; font-weight:600;
    text-transform:uppercase; letter-spacing:.1em; color:var(--muted);
  }
  .card input { width:100%; padding:11px 12px; font-size:14px; }
  .card button { width:100%; margin-top:20px; padding:12px; font-weight:700; }
  #error { color:#b00015; font-size:12.5px; margin-top:12px; min-height:18px; }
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
    background:rgba(255,255,255,.7); border:1px dashed rgba(60,60,67,.3);
  }
  input[type=file]:hover { border-color:var(--accent); }
  .drop {
    margin-top:10px; padding:22px; border-radius:16px; text-align:center;
    color:var(--muted); background:rgba(255,255,255,.45);
    border:2px dashed rgba(60,60,67,.2);
  }
  .drop.on { border-color:var(--accent); color:#0a5cc4; background:rgba(10,132,255,.08); }
  th { width:34%; }
  td { word-break:break-word; }
  tr:last-child td, tr:last-child th { border-bottom:none; }
  .note { border-left:3px solid rgba(60,60,67,.2); padding:6px 0 6px 12px; margin-top:14px; }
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
