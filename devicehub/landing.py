"""Landing pubblica di BEEWING · GPS TRACKING.

Pagina statica e autosufficiente: nessun asset esterno, nessun dato reale.
L'anteprima usa dati dimostrativi e lo dichiara. Il modulo demo NON invia
nulla: il canale di richiesta non e' configurato e la pagina lo dice.
"""

from __future__ import annotations

import html

from .config import Settings
from .public_site import PublicSiteConfig, brand_name

# Palette BEEWING: base blu notte, accento giallo bombo, argento vetro,
# verde online e rosso allarme. Il giallo porta testo blu notte per AA.
LANDING_PALETTE = {
    "bg": "#F8FAFC",
    "surface": "#FFFFFF",
    "surface_alt": "#E2E8F0",
    "ink": "#0A1F44",
    "muted": "#465A72",
    "navy": "#0A1F44",
    "navy_deep": "#050B18",
    "navy_ink": "#F8FAFC",
    "navy_muted": "#CBD5E1",
    "accent": "#FFC400",
    "accent_hover": "#E6AF00",
    "accent_soft": "#FFF6D6",
    "accent_ink": "#0A1F44",
    "ok": "#007A3D",
    "ok_soft": "#E6F4EC",
    "bad": "#C8102E",
    "bad_soft": "#FBE9EC",
    "blue": "#1D4E89",
    "line": "#CBD5E1",
    "line_strong": "#64748B",
    "silver": "#E2E8F0",
}

LANDING_CSS = """
  :root {
    --l-bg: #F8FAFC;
    --l-surface: #FFFFFF;
    --l-surface-alt: #E2E8F0;
    --l-ink: #0A1F44;
    --l-muted: #465A72;
    --l-navy: #0A1F44;
    --l-navy-deep: #050B18;
    --l-navy-ink: #F8FAFC;
    --l-navy-muted: #CBD5E1;
    --l-accent: #FFC400;
    --l-accent-hover: #E6AF00;
    --l-accent-soft: #FFF6D6;
    --l-accent-ink: #0A1F44;
    --l-ok: #007A3D;
    --l-ok-soft: #E6F4EC;
    --l-bad: #C8102E;
    --l-bad-soft: #FBE9EC;
    --l-blue: #1D4E89;
    --l-line: #CBD5E1;
    --l-line-strong: #64748B;
    --l-silver: #E2E8F0;
    --l-shadow: 0 18px 44px -22px rgba(11,27,51,.28), 0 4px 14px rgba(11,27,51,.06);
    --l-shadow-lg: 0 34px 80px -30px rgba(11,27,51,.42), 0 12px 28px rgba(11,27,51,.12);
    --l-wrap: min(1160px, calc(100% - 48px));
  }
  *, *::before, *::after { box-sizing: border-box; }
  html { scroll-behavior: auto; }
  body.landing-body {
    margin: 0; padding: 0;
    background: var(--l-bg); color: var(--l-ink);
    font-family: system-ui, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 16px; line-height: 1.6;
    -webkit-font-smoothing: antialiased;
    overflow-x: clip;
  }
  .landing-body img, .landing-body svg { max-width: 100%; }
  .landing-body a { color: inherit; }
  .landing-body :focus-visible {
    outline: 3px solid var(--l-navy);
    outline-offset: 3px;
    border-radius: 4px;
  }
  .landing-dark :focus-visible,
  .landing-body .l-dark :focus-visible { outline-color: #FFFFFF; }
  .sr-only {
    position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
    overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0;
  }
  .skip-link {
    position: absolute; left: 12px; top: -60px; z-index: 100;
    padding: 10px 16px; border-radius: 10px;
    background: var(--l-navy); color: var(--l-navy-ink); font-weight: 700;
  }
  .skip-link:focus { top: 12px; }

  .l-wrap { width: var(--l-wrap); margin-inline: auto; }
  .l-eyebrow {
    margin: 0; font-size: 12px; font-weight: 800; letter-spacing: .14em;
    text-transform: uppercase; color: var(--l-blue);
  }
  .l-btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 10px;
    min-height: 48px; padding: 12px 20px; border-radius: 999px;
    border: 1px solid transparent; font: inherit; font-size: 15px;
    font-weight: 750; line-height: 1.2; text-decoration: none; cursor: pointer;
  }
  .l-btn-primary {
    background: var(--l-accent); color: var(--l-accent-ink);
    border-color: var(--l-accent);
    box-shadow: 0 12px 26px -12px rgba(255,196,0,.45);
  }
  .l-btn-primary:hover { background: var(--l-accent-hover); border-color: var(--l-accent-hover); }
  /* Il giallo porta testo blu notte: contrasto AA in ogni stato. */
  .landing-body a.l-btn-primary,
  .landing-body a.l-btn-primary:hover { color: var(--l-accent-ink); }
  .l-btn-secondary {
    background: var(--l-surface); color: var(--l-navy);
    border-color: var(--l-line-strong);
  }
  .l-btn-secondary:hover { background: var(--l-surface-alt); }
  .l-btn-light {
    background: var(--l-navy-ink); color: var(--l-navy);
    border-color: var(--l-navy-ink);
  }
  .l-btn-light:hover { background: #FFFFFF; }

  /* Intestazione */
  .landing-header {
    position: sticky; top: 0; z-index: 50;
    background: rgba(244,247,251,.94);
    border-bottom: 1px solid var(--l-line);
    backdrop-filter: blur(16px) saturate(130%);
    -webkit-backdrop-filter: blur(16px) saturate(130%);
  }
  .landing-header-inner {
    display: flex; align-items: center; gap: 12px;
    min-height: 72px; padding-block: 8px;
  }
  #demo { scroll-margin-top: 88px; }
  .landing-brand {
    display: inline-flex; align-items: center; gap: 8px; min-height: 44px;
    text-decoration: none; font-size: 18px; font-weight: 850;
    letter-spacing: -.02em; color: var(--l-navy); flex: 0 0 auto;
  }
  .brand-wordmark { letter-spacing: -.025em; white-space: nowrap; }
  .brand-wordmark .brand-wing { color: var(--l-accent-ink); }
  .landing-footer .brand-wordmark .brand-wing { color: var(--l-accent); }
  .landing-nav { margin-left: auto; }
  .landing-nav ul {
    display: flex; align-items: center; gap: 12px;
    margin: 0; padding: 0; list-style: none;
  }
  .landing-nav a {
    text-decoration: none; font-size: 14px; font-weight: 650;
    display: inline-flex; align-items: center; min-height: 44px;
    color: var(--l-ink); white-space: nowrap;
  }
  .landing-nav a:hover { color: var(--l-blue); text-decoration: underline; text-underline-offset: 4px; }
  .landing-header-actions { display: flex; align-items: center; gap: 8px; flex: 0 0 auto; }
  .landing-login-link {
    display: inline-flex; align-items: center; min-height: 44px; padding: 8px 10px;
    font-size: 14px; font-weight: 750; color: var(--l-navy); text-decoration: none;
  }
  .landing-login-link:hover { text-decoration: underline; text-underline-offset: 4px; }
  .landing-header .l-btn { min-height: 44px; padding: 10px 18px; font-size: 14px; }
  .landing-menu { display: none; position: relative; }
  .landing-menu summary {
    display: inline-flex; align-items: center; gap: 6px; min-height: 44px;
    padding: 8px 12px; border-radius: 12px; cursor: pointer;
    border: 1px solid var(--l-line-strong); background: var(--l-surface);
    color: var(--l-navy); font-size: 14px; font-weight: 750; list-style: none;
  }
  .landing-menu summary::-webkit-details-marker { display: none; }
  .landing-menu[open] summary { background: var(--l-surface-alt); }
  .landing-menu-panel {
    position: absolute; right: 0; top: calc(100% + 8px); z-index: 60;
    width: min(300px, calc(100vw - 32px)); padding: 10px;
    border-radius: 18px; background: var(--l-surface);
    border: 1px solid var(--l-line); box-shadow: var(--l-shadow-lg);
  }
  .landing-menu-panel a {
    display: flex; align-items: center; min-height: 44px; padding: 8px 12px;
    border-radius: 10px; text-decoration: none; font-size: 15px; font-weight: 650;
  }
  .landing-menu-panel a:hover { background: var(--l-surface-alt); }
  .landing-menu-panel .l-btn { width: 100%; margin-top: 6px; }

  /* Hero */
  .landing-hero {
    position: relative; overflow: clip;
    background: var(--l-bg);
    padding: 56px 0 80px;
  }
  .hero-grid {
    display: grid; grid-template-columns: minmax(0, .92fr) minmax(0, 1.08fr);
    gap: 32px; align-items: center;
  }
  .hero-copy { min-width: 0; }
  .hero-logo {
    display: block; width: min(300px, 100%); height: auto;
    margin: 0 0 20px; border-radius: 20px;
    border: 1px solid rgba(10,31,68,.18);
    box-shadow: 0 18px 40px -24px rgba(10,31,68,.55);
  }
  .hero-title {
    margin: 16px 0 0; font-size: clamp(36px, 4.6vw, 60px);
    line-height: 1.04; letter-spacing: -.035em; font-weight: 860;
    color: var(--l-navy); text-wrap: balance;
  }
  .hero-lead {
    margin: 22px 0 0; max-width: 600px; font-size: 18px; line-height: 1.62;
    color: var(--l-muted);
  }
  .hero-actions { display: flex; flex-wrap: wrap; gap: 16px; margin-top: 24px; }
  @media (min-width: 1161px) {
    .hero-actions { flex-wrap: nowrap; gap: 12px; }
    .hero-actions .l-btn { padding: 12px 18px; }
    .hero-actions .l-btn-primary { flex: 1 1 auto; }
    .hero-actions .l-btn-secondary { flex: 0 1 auto; }
  }
  .hero-signals {
    display: flex; flex-wrap: wrap; gap: 8px;
    margin: 24px 0 0; padding: 0; list-style: none;
  }
  .hero-signals li {
    display: inline-flex; align-items: center; gap: 7px;
    padding: 7px 12px; border-radius: 999px;
    background: var(--l-surface); border: 1px solid var(--l-line-strong);
    color: var(--l-navy); font-size: 13px; font-weight: 700;
  }
  .hero-signals .signal-dot {
    width: 7px; height: 7px; border-radius: 50%; background: var(--l-blue);
  }

  /* Anteprima: ambiente luminoso + finestre in vetro */
  .landing-preview {
    position: relative; isolation: isolate; overflow: hidden;
    margin: 0; width: 100%; min-height: 604px; border-radius: 34px;
    background: #C9D7E7;
    border: 1px solid rgba(255,255,255,.9);
    box-shadow: var(--l-shadow-lg);
  }
  .stage-scene { position: absolute; inset: 0; z-index: 0; }
  .stage-scene svg { display: block; width: 100%; height: 100%; }
  .stage-scene::after {
    content: ""; position: absolute; inset: 0;
    background:
      radial-gradient(70% 55% at 70% 18%, rgba(255,255,255,.28), transparent 62%),
      linear-gradient(180deg, rgba(8,20,38,.05), rgba(8,20,38,.24));
  }
  .preview-top {
    position: relative; z-index: 5; display: flex; flex-wrap: wrap;
    align-items: center; justify-content: space-between; gap: 6px;
    padding: 16px 14px 0;
  }
  .preview-pill {
    display: inline-flex; align-items: center; gap: 7px;
    padding: 7px 10px; border-radius: 999px;
    background: rgba(255,255,255,.92); border: 1px solid rgba(255,255,255,.95);
    color: var(--l-ink); font-size: 12px; font-weight: 750;
    box-shadow: 0 8px 20px rgba(11,27,51,.16);
    backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
  }
  .preview-note {
    padding: 6px 8px; border-radius: 999px;
    background: rgba(255,255,255,.92); border: 1px solid rgba(255,255,255,.95);
    color: var(--l-ink); font-size: 12px; font-weight: 700;
    box-shadow: 0 6px 16px rgba(11,27,51,.14);
  }
  .live-dot {
    width: 8px; height: 8px; border-radius: 50%; flex: 0 0 auto;
    background: var(--l-bad); box-shadow: 0 0 0 4px rgba(200,16,46,.16);
  }
  .preview-orb-row {
    position: absolute; z-index: 4; left: 14px; top: 82px;
    display: flex; flex-direction: column; gap: 8px;
  }
  .preview-orb {
    width: 42px; height: 42px; border-radius: 50%;
    display: grid; place-items: center; flex: 0 0 auto;
    background: rgba(255,255,255,.92); color: var(--l-navy);
    border: 1px solid rgba(255,255,255,.95);
    box-shadow: 0 10px 22px rgba(11,27,51,.18), inset 0 1px 0 rgba(255,255,255,.9);
    backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
  }
  .preview-orb svg { width: 20px; height: 20px; display: block; }
  .preview-orb.is-active {
    background: var(--l-navy); color: #FFFFFF;
    border-color: rgba(255,255,255,.4);
  }
  .preview-window {
    position: absolute; z-index: 2; overflow: hidden;
    background: rgba(255,255,255,.91); color: var(--l-ink);
    border: 1px solid rgba(255,255,255,.95); border-radius: 24px;
    box-shadow: 0 24px 54px rgba(11,27,51,.28), inset 0 1px 0 rgba(255,255,255,.95);
    backdrop-filter: blur(16px) saturate(130%);
    -webkit-backdrop-filter: blur(16px) saturate(130%);
  }
  .preview-map {
    left: 68px; top: 84px; width: calc(100% - 68px - 226px - 26px); height: 338px;
    padding: 12px; display: flex; flex-direction: column; gap: 9px;
  }
  .preview-map-head {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    font-size: 11.5px; font-weight: 800; color: var(--l-navy); white-space: nowrap;
  }
  .preview-map-head span {
    font-size: 10px; font-weight: 700; color: var(--l-muted);
  }
  .preview-map-canvas {
    position: relative; flex: 1 1 auto; min-height: 0;
    border-radius: 16px; overflow: hidden;
    border: 1px solid var(--l-line); background: #E8F0F8;
  }
  .preview-map-canvas > svg {
    position: absolute; inset: 0; width: 100%; height: 100%; display: block;
  }
  .preview-pin {
    position: absolute; z-index: 2; display: inline-flex; align-items: center; gap: 6px;
    max-width: 96%;
  }
  .preview-pin-dot {
    width: 26px; height: 26px; border-radius: 50%; flex: 0 0 auto;
    display: grid; place-items: center;
    background: #FFFFFF; border: 2px solid var(--l-navy); color: var(--l-navy);
    box-shadow: 0 5px 12px rgba(11,27,51,.24);
  }
  .preview-pin-dot svg { width: 13px; height: 13px; display: block; }
  .preview-pin.is-alarm .preview-pin-dot {
    border-color: var(--l-bad); color: var(--l-bad);
    box-shadow: 0 0 0 5px rgba(200,16,46,.14), 0 5px 12px rgba(11,27,51,.24);
  }
  .preview-pin.is-online .preview-pin-dot {
    border-color: var(--l-ok); color: var(--l-ok);
  }
  .preview-pin-label {
    padding: 4px 7px; border-radius: 8px;
    background: rgba(255,255,255,.94); border: 1px solid var(--l-line);
    color: var(--l-ink); font-size: 10.5px; font-weight: 750; line-height: 1.25;
    box-shadow: 0 4px 10px rgba(11,27,51,.12);
    white-space: nowrap;
  }
  .preview-pin.is-alarm .preview-pin-label {
    border-color: rgba(200,16,46,.38); color: #7A1020;
  }
  .preview-pin.pin-a { left: 4%; top: 14%; }
  .preview-pin.pin-b { left: 5%; top: 52%; }
  .preview-pin.pin-c { left: 30%; top: 72%; }

  .preview-soc {
    right: 14px; top: 84px; width: 226px; min-width: 0; max-width: none;
    padding: 13px; display: flex; flex-direction: column; gap: 9px;
  }
  .preview-soc-head {
    display: flex; flex-direction: column; align-items: flex-start; gap: 4px;
  }
  .preview-soc-head strong { font-size: 13px; letter-spacing: -.01em; color: var(--l-navy); }
  .preview-soc-live {
    display: inline-flex; align-items: center; gap: 5px;
    font-size: 10px; font-weight: 800; text-transform: uppercase;
    letter-spacing: .08em; color: var(--l-muted); white-space: nowrap;
  }
  .preview-alert {
    padding: 10px; border-radius: 14px;
    background: #FFFFFF; border: 1px solid var(--l-line);
    border-left: 3px solid var(--l-bad);
  }
  .preview-alert-top {
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
    font-size: 10px; font-weight: 800;
  }
  .preview-alert-tag {
    padding: 2px 7px; border-radius: 999px;
    background: var(--l-bad-soft); color: #7A1020;
    border: 1px solid rgba(200,16,46,.32);
    font-size: 9.5px; font-weight: 800; letter-spacing: .04em; text-transform: uppercase;
  }
  .preview-alert-time { color: var(--l-muted); font-variant-numeric: tabular-nums; }
  .preview-alert strong {
    display: block; margin-top: 5px; font-size: 12.5px; color: var(--l-navy);
  }
  .preview-alert p { margin: 2px 0 0; font-size: 11px; line-height: 1.4; color: var(--l-muted); }
  .preview-alert-state {
    display: inline-flex; margin-top: 7px; padding: 3px 8px; border-radius: 999px;
    background: var(--l-surface-alt); color: var(--l-ink);
    font-size: 10px; font-weight: 750;
  }
  .preview-soc-done {
    display: flex; align-items: flex-start; gap: 7px; padding: 9px 10px;
    border-radius: 13px; background: var(--l-ok-soft); border: 1px solid rgba(20,108,67,.28);
  }
  .preview-soc-done svg { width: 15px; height: 15px; margin-top: 1px; color: var(--l-ok); flex: 0 0 auto; }
  .preview-soc-done strong { display: block; font-size: 11px; color: var(--l-ink); }
  .preview-soc-done span { display: block; font-size: 10px; line-height: 1.4; color: var(--l-muted); }

  .preview-replay {
    left: 50%; bottom: 14px; transform: translateX(-50%);
    width: min(560px, 72%); padding: 10px 13px; border-radius: 20px;
    display: flex; align-items: center; gap: 10px; z-index: 3;
  }
  .preview-play {
    width: 34px; height: 34px; border-radius: 50%; flex: 0 0 auto;
    display: grid; place-items: center; background: var(--l-navy); color: #FFFFFF;
  }
  .preview-play svg { width: 14px; height: 14px; display: block; }
  .preview-replay-main { min-width: 0; flex: 1 1 auto; }
  .preview-replay-main strong {
    display: block; font-size: 12px; color: var(--l-navy); white-space: nowrap;
    overflow: hidden; text-overflow: ellipsis;
  }
  .preview-replay-main small { display: block; font-size: 12px; color: var(--l-muted); }
  .preview-replay-track {
    position: relative; height: 5px; margin-top: 5px; border-radius: 999px;
    background: var(--l-line); overflow: hidden;
  }
  .preview-replay-track span {
    display: block; width: 58%; height: 100%; border-radius: inherit;
    background: var(--l-blue);
  }
  .preview-replay-speed {
    display: flex; align-items: center; gap: 3px; flex: 0 0 auto;
    padding: 3px; border-radius: 999px; background: var(--l-surface-alt);
    border: 1px solid var(--l-line);
  }
  .preview-replay-speed span {
    padding: 2px 5px; border-radius: 999px; font-size: 9.5px; font-weight: 800;
    color: var(--l-muted);
  }
  .preview-replay-speed span.on { background: var(--l-navy); color: #FFFFFF; }

  /* Barra delle prove */
  .proof-bar {
    background: var(--l-surface); border-block: 1px solid var(--l-line);
  }
  .proof-list {
    display: grid; grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 0; margin: 0; padding: 0; list-style: none;
  }
  .proof-item {
    display: flex; align-items: flex-start; gap: 10px;
    padding: 24px 16px; border-left: 1px solid var(--l-line);
    font-size: 14px; line-height: 1.45; color: var(--l-ink);
  }
  .proof-item:first-child { border-left: 0; padding-left: 0; }
  .proof-item:last-child { padding-right: 0; }
  .proof-item strong { display: block; font-weight: 800; color: var(--l-navy); }
  .proof-item span { display: block; color: var(--l-muted); font-size: 13px; line-height: 1.45; }
  .proof-ico {
    width: 34px; height: 34px; border-radius: 50%; flex: 0 0 34px;
    display: grid; place-items: center;
    background: var(--l-surface-alt); border: 1px solid var(--l-line-strong);
    color: var(--l-blue);
  }
  .proof-ico svg { width: 17px; height: 17px; display: block; }

  /* Sezioni */
  .l-section { padding: 80px 0; }
  .l-section-alt { background: var(--l-surface); border-block: 1px solid var(--l-line); }
  .section-head { max-width: 720px; margin: 0 auto 48px; text-align: center; }
  .section-title {
    margin: 16px 0 0; font-size: clamp(28px, 3.6vw, 44px);
    line-height: 1.15; letter-spacing: -.03em; font-weight: 850;
    color: var(--l-navy); text-wrap: balance;
  }
  .section-lead {
    margin: 16px auto 0; max-width: 650px;
    font-size: 17px; line-height: 1.5; color: var(--l-muted);
  }
  .section-head.left { margin-left: 0; text-align: left; }

  /* Scenari */
  .scenario-grid {
    display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 24px; align-items: stretch;
  }
  .scenario-card {
    display: flex; flex-direction: column; min-width: 0;
    padding: 24px; border-radius: 24px;
    background: var(--l-surface); border: 1px solid var(--l-line);
    box-shadow: var(--l-shadow);
  }
  .scenario-num {
    display: inline-flex; align-items: center; gap: 8px;
    margin: 0 0 16px; font-size: 11.5px; font-weight: 800;
    letter-spacing: .12em; text-transform: uppercase; color: var(--l-blue);
  }
  .scenario-num span {
    width: 26px; height: 26px; border-radius: 50%;
    display: grid; place-items: center; flex: 0 0 26px;
    background: var(--l-navy); color: #FFFFFF; font-size: 11px; letter-spacing: 0;
  }
  .scenario-card h3 {
    margin: 0; font-size: 22px; line-height: 1.2; letter-spacing: -.02em;
    font-weight: 820; color: var(--l-navy);
  }
  .scenario-lead {
    margin: 14px 0 0; font-size: 17px; line-height: 1.42;
    font-weight: 750; color: var(--l-ink);
  }
  .scenario-body {
    margin: 12px 0 0; font-size: 15px; line-height: 1.62; color: var(--l-muted);
  }
  .scenario-demo {
    margin: auto 0 0; padding-top: 20px;
    display: flex; align-items: flex-start; gap: 9px;
    font-size: 13.5px; line-height: 1.5; color: var(--l-navy); font-weight: 650;
  }
  .scenario-demo::before {
    content: ""; width: 8px; height: 8px; margin-top: 7px;
    border-radius: 50%; flex: 0 0 8px; background: var(--l-blue);
  }

  /* Perche' non e' il solito GPS */
  .l-dark {
    position: relative; overflow: clip;
    background: var(--l-navy);
    color: var(--l-navy-ink);
  }
  .l-dark .l-eyebrow { color: var(--l-navy-muted); }
  .l-dark .section-title { color: #FFFFFF; }
  .l-dark .section-lead { color: var(--l-navy-muted); }
  .why-grid {
    display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 24px; margin-top: 48px;
  }
  .why-card {
    padding: 24px; border-radius: 24px;
    background: rgba(244,247,251,.06);
    border: 1px solid rgba(244,247,251,.26);
    box-shadow: inset 0 1px 0 rgba(255,255,255,.12);
  }
  .why-num {
    display: inline-flex; align-items: center; justify-content: center;
    width: 44px; height: 44px; border-radius: 50%;
    background: rgba(244,247,251,.12); border: 1px solid rgba(244,247,251,.34);
    color: #FFFFFF; font-size: 13px; font-weight: 800;
  }
  .why-card h3 {
    margin: 18px 0 0; font-size: 13px; letter-spacing: .12em;
    text-transform: uppercase; color: var(--l-navy-muted); font-weight: 800;
  }
  .why-card h4 {
    margin: 8px 0 0; font-size: 22px; line-height: 1.2;
    letter-spacing: -.02em; font-weight: 820; color: #FFFFFF;
  }
  .why-card p {
    margin: 12px 0 0; font-size: 15px; line-height: 1.62; color: var(--l-navy-muted);
  }

  /* Pacchetti */
  .package-grid {
    display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 24px; align-items: stretch;
  }
  .package-card {
    display: flex; flex-direction: column; min-width: 0;
    padding: 24px; border-radius: 24px;
    background: var(--l-surface); border: 1px solid var(--l-line);
    box-shadow: var(--l-shadow);
  }
  .package-card.featured {
    border: 2px solid var(--l-navy);
    box-shadow: 0 26px 60px -26px rgba(11,27,51,.42), 0 8px 20px rgba(11,27,51,.08);
  }
  .package-top { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
  .package-name {
    margin: 0; font-size: 24px; font-weight: 850; letter-spacing: -.02em;
    color: var(--l-navy);
  }
  .package-badge {
    padding: 5px 10px; border-radius: 999px;
    background: var(--l-navy); color: #FFFFFF;
    font-size: 10.5px; font-weight: 800; letter-spacing: .06em; text-transform: uppercase;
    white-space: nowrap;
  }
  .package-sub {
    margin: 6px 0 0; font-size: 15px; font-weight: 700; color: var(--l-blue);
  }
  .package-for {
    margin: 14px 0 0; font-size: 14px; line-height: 1.55; color: var(--l-muted);
  }
  .package-list {
    margin: 18px 0 0; padding: 16px 0 0; list-style: none;
    border-top: 1px solid var(--l-line);
    display: grid; gap: 10px;
  }
  .package-list li {
    display: flex; align-items: flex-start; gap: 9px;
    font-size: 14.5px; line-height: 1.5; color: var(--l-ink);
  }
  .package-list li::before {
    content: ""; width: 7px; height: 7px; margin-top: 8px;
    border-radius: 50%; flex: 0 0 7px; background: var(--l-blue);
  }
  .package-card.featured .package-list li::before { background: var(--l-navy); }
  .package-note {
    margin: 26px 0 0; text-align: center; font-size: 13px; color: var(--l-muted);
  }

  /* Domande frequenti */
  .faq-wrap { max-width: 860px; margin-inline: auto; }
  .faq-list { display: grid; gap: 12px; }
  .faq-list details {
    border-radius: 18px; background: var(--l-surface);
    border: 1px solid var(--l-line); box-shadow: 0 6px 18px rgba(11,27,51,.05);
  }
  .faq-list summary {
    display: flex; align-items: center; justify-content: space-between; gap: 16px;
    min-height: 58px; padding: 16px 20px; cursor: pointer;
    list-style: none; font-size: 16.5px; font-weight: 780; color: var(--l-navy);
  }
  .faq-list summary::-webkit-details-marker { display: none; }
  .faq-list summary::after {
    content: "+"; flex: 0 0 auto; width: 28px; height: 28px;
    display: grid; place-items: center; border-radius: 50%;
    background: var(--l-surface-alt); border: 1px solid var(--l-line-strong);
    font-size: 18px; line-height: 1; font-weight: 700; color: var(--l-navy);
  }
  .faq-list details[open] summary::after { content: "\2212"; }
  .faq-list details[open] summary { border-bottom: 1px solid var(--l-line); }
  .faq-list details p {
    margin: 0; padding: 16px 20px 20px;
    font-size: 15.5px; line-height: 1.65; color: var(--l-muted);
  }

  /* Chiusura e modulo demo */
  .demo-section { padding: 80px 0; }
  .demo-grid {
    display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: 48px; align-items: start;
  }
  .demo-copy { color: var(--l-navy-ink); min-width: 0; }
  .demo-copy .section-title { color: #FFFFFF; margin-top: 10px; }
  .demo-copy p { margin: 16px 0 0; font-size: 16.5px; line-height: 1.5; color: var(--l-navy-muted); }
  .demo-privacy {
    margin-top: 24px; padding: 16px; border-radius: 16px;
    background: rgba(244,247,251,.07); border: 1px solid rgba(244,247,251,.26);
    font-size: 13.5px; line-height: 1.6; color: var(--l-navy-muted);
  }
  .demo-privacy strong { color: #FFFFFF; }
  .demo-form-card {
    background: var(--l-surface); color: var(--l-ink);
    border: 1px solid rgba(255,255,255,.9); border-radius: 26px;
    padding: 26px; box-shadow: var(--l-shadow-lg);
  }
  .demo-form-card h3 {
    margin: 0; font-size: 20px; letter-spacing: -.02em; color: var(--l-navy);
  }
  .demo-form-card > p {
    margin: 6px 0 0; font-size: 13.5px; line-height: 1.55; color: var(--l-muted);
  }
  .demo-form { display: grid; gap: 16px; margin-top: 20px; }
  .demo-field { display: grid; gap: 6px; }
  .demo-field label { font-size: 13.5px; font-weight: 750; color: var(--l-navy); }
  .demo-field input, .demo-field select, .demo-field textarea {
    width: 100%; min-height: 48px; padding: 11px 13px;
    border-radius: 12px; border: 1px solid var(--l-line-strong);
    background: #FFFFFF; color: var(--l-ink); font: inherit; font-size: 15px;
  }
  .demo-field textarea { min-height: 92px; resize: vertical; }
  .demo-field input::placeholder, .demo-field textarea::placeholder { color: #64748B; opacity: 1; }
  .demo-field select { cursor: pointer; }
  /* Canale demo non ancora attivo: campi e pulsante restano visibili ma
     disattivati, cosi' nessuno inserisce recapiti che non possono partire. */
  .demo-field input:disabled,
  .demo-field select:disabled,
  .demo-field textarea:disabled {
    background: #EEF2F7; color: #475569; border-color: var(--l-line);
    opacity: 1; cursor: not-allowed; -webkit-text-fill-color: #475569;
  }
  .demo-field input:disabled::placeholder,
  .demo-field textarea:disabled::placeholder { color: #64748B; opacity: .85; }
  .demo-field select:disabled, .demo-field textarea:disabled { cursor: not-allowed; }
  .demo-optional { font-weight: 600; color: var(--l-muted); }
  .demo-consent {
    display: flex; align-items: flex-start; gap: 10px;
    font-size: 13px; line-height: 1.5; color: var(--l-ink);
  }
  .demo-consent input { width: 20px; height: 20px; min-height: 0; margin: 2px 0 0; flex: 0 0 20px; }
  .demo-consent input:disabled { cursor: not-allowed; }
  .demo-consent a { color: var(--l-blue); font-weight: 750; }
  .demo-hp { position: absolute !important; left: -9999px !important; width: 1px; height: 1px; overflow: hidden; }
  .demo-form .l-btn { width: 100%; margin-top: 2px; }
  .demo-form .l-btn:disabled {
    background: #334155; background-image: none; color: #F8FAFC;
    border-color: #334155; box-shadow: none; cursor: not-allowed; opacity: 1;
  }
  .demo-form-note {
    margin: 0; padding: 10px 12px; border-radius: 12px;
    background: var(--l-surface-alt); border: 1px solid var(--l-line);
    font-size: 12.5px; line-height: 1.5; color: var(--l-ink);
  }
  #demo-status:empty { display: none; }
  #demo-status {
    margin: 0; padding: 12px 14px; border-radius: 12px;
    background: #FFF8E6; border: 1px solid #B77A00;
    color: #5C3D00; font-size: 13px; line-height: 1.5; font-weight: 650;
  }
  #demo-status.demo-success { background: var(--l-ok-soft); border-color: var(--l-ok); color: #0B4D28; }
  #demo-status.demo-error { background: var(--l-bad-soft); border-color: var(--l-bad); color: #7A1020; }

  /* Footer */
  .landing-footer {
    background: var(--l-navy-deep); color: var(--l-navy-ink);
    padding: 40px 0 30px;
  }
  .footer-grid {
    display: flex; flex-wrap: wrap; align-items: flex-start;
    justify-content: space-between; gap: 24px;
  }
  .footer-brand { max-width: 340px; }
  .footer-brand .landing-brand { color: #FFFFFF; }
  .footer-logo img {
    display: block; width: min(220px, 100%); height: auto;
    border-radius: 14px; border: 1px solid rgba(244,247,251,.22);
  }
  .footer-brand p { margin: 12px 0 0; font-size: 13px; line-height: 1.6; color: var(--l-navy-muted); }
  .footer-links { display: flex; flex-wrap: wrap; gap: 8px 22px; margin: 0; padding: 0; list-style: none; }
  .footer-links a {
    display: inline-flex; align-items: center; min-height: 40px;
    color: var(--l-navy-ink); text-decoration: none; font-size: 13.5px; font-weight: 650;
  }
  .footer-links a:hover { text-decoration: underline; text-underline-offset: 4px; }
  .footer-bottom {
    display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px;
    margin-top: 28px; padding-top: 18px; border-top: 1px solid rgba(244,247,251,.2);
    font-size: 12px; color: var(--l-navy-muted);
  }

  /* Fallback vetro: senza backdrop-filter le finestre restano piene. */
  @supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
    .landing-header, .preview-window, .preview-pill, .preview-orb {
      backdrop-filter: none; -webkit-backdrop-filter: none;
    }
    .preview-window { background: #FFFFFF; }
  }
  @media (prefers-reduced-transparency: reduce) {
    .landing-header, .preview-window, .preview-pill, .preview-orb, .preview-note {
      backdrop-filter: none !important; -webkit-backdrop-filter: none !important;
      background: #FFFFFF !important;
    }
    .preview-orb.is-active { background: var(--l-navy) !important; }
    .landing-header { background: var(--l-bg) !important; }
  }
  @media (prefers-reduced-motion: reduce) {
    .landing-body *, .landing-body *::before, .landing-body *::after {
      animation: none !important; transition: none !important; scroll-behavior: auto !important;
    }
  }

  @media (max-width: 1160px) {
    .landing-nav { display: none; }
    .landing-menu { display: block; }
    .landing-header-actions .l-btn { display: none; }
    .landing-header-actions { margin-left: auto; }
    .hero-grid { grid-template-columns: 1fr; gap: 36px; }
    .hero-copy { max-width: 720px; }
    .hero-title { font-size: clamp(36px, 6.2vw, 56px); }
    .landing-preview { min-height: 0; padding: 12px; display: flex; flex-direction: column; gap: 10px; }
    .preview-top { padding: 2px 2px 0; }
    .preview-orb-row {
      position: static; order: 2; flex-direction: row; flex-wrap: wrap;
      justify-content: center; gap: 8px; padding: 2px 0;
    }
    .preview-orb { width: 40px; height: 40px; }
    .preview-orb svg { width: 18px; height: 18px; }
    .preview-window {
      position: static; transform: none; width: 100% !important;
      min-width: 0; max-width: none; height: auto;
      background: rgba(255,255,255,.94);
    }
    .preview-map { order: 3; display: flex; padding: 12px; }
    .preview-map-canvas { position: relative; flex: 0 0 auto; height: 300px; }
    .preview-soc { order: 4; padding: 14px; }
    .preview-soc-head { flex-direction: row; align-items: center; justify-content: space-between; }
    .preview-replay { order: 5; padding: 10px 12px; }
    .preview-pin.pin-a { left: 30%; top: 14%; }
    .preview-pin.pin-b { left: 6%; top: 54%; }
    .preview-pin.pin-c { left: 55%; top: 70%; }
    .proof-list { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .proof-item {
      border-left: 0; border-top: 1px solid var(--l-line);
      padding: 16px 8px 16px 0;
    }
    .proof-item:nth-child(-n+2) { border-top: 0; }
    .proof-item:nth-child(even) { padding-left: 16px; border-left: 1px solid var(--l-line); }
    .scenario-grid, .why-grid, .package-grid { grid-template-columns: 1fr; }
    .scenario-card, .why-card, .package-card { padding: 24px; }
    .demo-grid { grid-template-columns: 1fr; gap: 32px; }
    .l-section, .demo-section { padding: 64px 0; }
    .section-head { margin-bottom: 32px; }
  }
  @media (max-width: 640px) {
    :root { --l-wrap: calc(100% - 28px); }
    .landing-header-inner { min-height: 64px; gap: 8px; }
    .landing-brand { font-size: 17px; gap: 8px; }
    .landing-login-link { padding: 8px 6px; font-size: 13px; }
    .landing-menu summary { padding: 8px 10px; font-size: 13px; }
    .landing-hero { padding: 34px 0 50px; }
    .hero-title { font-size: clamp(32px, 9.6vw, 42px); }
    .hero-lead { font-size: 16.5px; line-height: 1.58; margin-top: 16px; }
    .hero-actions { gap: 8px; margin-top: 24px; }
    .hero-actions .l-btn { width: 100%; }
    .hero-signals { gap: 8px; margin-top: 24px; }
    .hero-signals li { font-size: 13px; padding: 8px 10px; }
    .preview-pill { font-size: 12px; padding: 8px 10px; }
    .preview-note { font-size: 12px; padding: 8px; }
    .preview-map-canvas { height: 268px; }
    .preview-pin-label { font-size: 11px; }
    .preview-pin.pin-a { left: 8%; top: 14%; }
    .preview-pin.pin-b { left: 4%; top: 55%; }
    .preview-pin.pin-c { left: 28%; top: 72%; }
    .preview-replay-speed { display: none; }
    .preview-replay { gap: 8px; }
    .proof-list { grid-template-columns: 1fr; }
    .proof-item, .proof-item:nth-child(even) {
      border-left: 0; border-top: 1px solid var(--l-line);
      padding: 16px 0;
    }
    .proof-item:nth-child(-n+2) { border-top: 1px solid var(--l-line); }
    .proof-item:first-child { border-top: 0; }
    .l-section, .demo-section { padding: 48px 0; }
    .section-title { font-size: clamp(27px, 8vw, 34px); }
    .section-lead { font-size: 16px; }
    .scenario-card, .why-card, .package-card { padding: 24px; border-radius: 20px; }
    .scenario-card h3, .why-card h4 { font-size: 20px; }
    .scenario-lead { font-size: 16px; }
    .scenario-body, .why-card p { font-size: 15px; }
    .faq-list summary { font-size: 15.5px; padding: 14px 16px; }
    .faq-list details p { padding: 14px 16px 16px; font-size: 15px; }
    .demo-form-card { padding: 20px; border-radius: 22px; }
    .footer-grid { flex-direction: column; }
  }
"""
PAGE = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@BRAND@@ · Centrale operativa per mezzi d’opera e cantieri</title>
<meta name="description" content="@@BRAND@@ unisce GPS, aree di cantiere, allarmi antifurto, manutenzione e report firmati verificabili per mezzi d’opera e cantieri.">
@@PUBLIC_HEAD@@
</head>
<body class="landing-body">
<a class="skip-link" href="#contenuto">Vai al contenuto</a>
<header class="landing-header">
  <div class="l-wrap landing-header-inner">
    <a class="landing-brand" href="/" aria-label="@@BRAND@@, pagina iniziale">
      <span class="brand-wordmark">@@BRAND@@</span>
    </a>
    <nav class="landing-nav" aria-label="Navigazione principale">
      <ul>
        <li><a href="#perche">Perché BEEWING</a></li>
        <li><a href="#come-funziona">Come funziona</a></li>
        <li><a href="#pacchetti">Pacchetti</a></li>
        <li><a href="/verify">Verifica report</a></li>
        <li><a href="#faq">Domande frequenti</a></li>
      </ul>
    </nav>
    <div class="landing-header-actions">
      <a class="landing-login-link" href="/login">Accedi</a>
      @@HEADER_DEMO_CTA@@
      <details class="landing-menu">
        <summary aria-label="Apri menu di navigazione">Menu</summary>
        <div class="landing-menu-panel">
          <a href="#perche">Perché BEEWING</a>
          <a href="#come-funziona">Come funziona</a>
          <a href="#pacchetti">Pacchetti</a>
          <a href="/verify">Verifica report</a>
          <a href="#faq">Domande frequenti</a>
          @@MENU_DEMO_CTA@@
        </div>
      </details>
    </div>
  </div>
</header>

<main id="contenuto">
  <section class="landing-hero" aria-labelledby="hero-title">
    <div class="l-wrap hero-grid">
      <div class="hero-copy">
        <img class="hero-logo" src="/brand/beewing-logo-hero.png"
             alt="@@BRAND@@" width="300" height="169">
        <p class="l-eyebrow">Centrale operativa per mezzi d’opera e cantieri</p>
        <h1 class="hero-title" id="hero-title">Se un mezzo si muove fuori orario, lo sai subito.</h1>
        <p class="hero-lead">@@BRAND@@ unisce GPS, aree di cantiere (geofence), allarmi antifurto, manutenzione e report firmati verificabili. Non un altro puntino sulla mappa: una centrale operativa per proteggere mezzi, cantieri e prove.</p>
        <div class="hero-actions">
          @@HERO_DEMO_CTA@@
          <a class="l-btn l-btn-secondary" href="/verify">Verifica un report</a>
        </div>
        <ul class="hero-signals" aria-label="Segnali rapidi">
          <li><span class="signal-dot" aria-hidden="true"></span>Tracker Teltonika</li>
          <li><span class="signal-dot" aria-hidden="true"></span>Centro allarmi SOC</li>
          <li><span class="signal-dot" aria-hidden="true"></span>Report firmati</li>
          <li><span class="signal-dot" aria-hidden="true"></span>Vista spaziale o classica</li>
          <li><span class="signal-dot" aria-hidden="true"></span>Privacy GDPR</li>
        </ul>
      </div>

      <figure class="landing-preview" aria-label="Anteprima della centrale operativa su un cantiere, con dati dimostrativi">
        <div class="stage-scene" aria-hidden="true">
          <svg viewBox="0 0 1200 720" preserveAspectRatio="xMidYMid slice" focusable="false">
            <defs>
              <linearGradient id="l-room" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stop-color="#F2F7FD"/>
                <stop offset=".55" stop-color="#D7E3F0"/>
                <stop offset="1" stop-color="#B9C9DB"/>
              </linearGradient>
              <linearGradient id="l-sky" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stop-color="#7FA6D1"/>
                <stop offset=".55" stop-color="#BBD3EB"/>
                <stop offset="1" stop-color="#EDF4FB"/>
              </linearGradient>
              <linearGradient id="l-floor" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stop-color="#C9D6E5"/>
                <stop offset="1" stop-color="#9FB2C9"/>
              </linearGradient>
              <linearGradient id="l-beam" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stop-color="#223A59"/>
                <stop offset="1" stop-color="#0E2038"/>
              </linearGradient>
              <radialGradient id="l-sun" cx=".5" cy=".5" r=".5">
                <stop offset="0" stop-color="#FFFFFF" stop-opacity=".95"/>
                <stop offset=".55" stop-color="#FFFFFF" stop-opacity=".36"/>
                <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
              </radialGradient>
              <linearGradient id="l-glass" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0" stop-color="#FFFFFF" stop-opacity=".34"/>
                <stop offset=".5" stop-color="#FFFFFF" stop-opacity=".05"/>
                <stop offset="1" stop-color="#FFFFFF" stop-opacity=".22"/>
              </linearGradient>
            </defs>
            <rect width="1200" height="720" fill="url(#l-room)"/>
            <rect x="64" y="48" width="1072" height="400" rx="8" fill="url(#l-sky)"/>
            <circle cx="960" cy="148" r="170" fill="url(#l-sun)"/>
            <g opacity=".5">
              <path d="M64 330 C220 300 360 310 520 336 C680 362 840 322 1000 306 C1070 300 1110 304 1136 312 L1136 448 L64 448 Z" fill="#A9C1DB"/>
              <path d="M760 448 L760 255 L782 255 L782 232 L790 232 L790 255 L794 255 L794 448 Z" fill="#647E9C"/>
              <path d="M642 268 L950 268 M950 268 L950 282 M860 282 L860 292" stroke="#647E9C" stroke-width="5" fill="none"/>
              <rect x="118" y="392" width="250" height="22" fill="#8AA2BD"/>
              <rect x="150" y="414" width="250" height="18" fill="#7A93AF"/>
              <rect x="96" y="432" width="320" height="16" fill="#6D86A3"/>
            </g>
            <g>
              <rect x="0" y="0" width="44" height="470" fill="url(#l-beam)"/>
              <rect x="1156" y="0" width="44" height="470" fill="url(#l-beam)"/>
              <rect x="44" y="0" width="1112" height="34" fill="url(#l-beam)"/>
              <rect x="88" y="40" width="14" height="408" fill="#1B3352"/>
              <rect x="584" y="40" width="16" height="408" fill="#1B3352"/>
              <rect x="1098" y="40" width="14" height="408" fill="#1B3352"/>
              <rect x="64" y="176" width="1072" height="9" fill="#1E3654" opacity=".72"/>
              <rect x="64" y="316" width="1072" height="9" fill="#1E3654" opacity=".72"/>
              <polygon points="64,48 320,48 150,448 64,448" fill="url(#l-glass)"/>
            </g>
            <path d="M0 448 L1200 448 L1200 720 L0 720 Z" fill="url(#l-floor)"/>
            <path d="M0 448 L1200 448 L1136 520 L64 520 Z" fill="#DDE7F2" opacity=".55"/>
            <g opacity=".4">
              <rect x="100" y="548" width="390" height="10" rx="5" fill="#FFFFFF"/>
              <rect x="170" y="570" width="250" height="8" rx="4" fill="#FFFFFF"/>
              <rect x="700" y="560" width="330" height="10" rx="5" fill="#FFFFFF"/>
            </g>
            <g fill="none" stroke="#6F87A3" stroke-width="4" opacity=".55">
              <path d="M40 540 H1160 M40 620 H1160 M200 448 V720 M520 448 V720 M880 448 V720"/>
            </g>
          </svg>
        </div>

        <div class="preview-top">
          <div class="preview-pill"><span class="live-dot" aria-hidden="true"></span>Cantiere Nord · In diretta · 21/24 mezzi online</div>
          <div class="preview-note">Anteprima con dati dimostrativi.</div>
        </div>

        <div class="preview-orb-row" aria-hidden="true">
          <span class="preview-orb"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg></span>
          <span class="preview-orb is-active"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-5.4 7-11a7 7 0 1 0-14 0c0 5.6 7 11 7 11Z"/><circle cx="12" cy="10" r="2.4"/></svg></span>
          <span class="preview-orb"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7h11v9H3zM14 10h4l3 3v3h-7z"/><circle cx="7" cy="18" r="2"/><circle cx="18" cy="18" r="2"/></svg></span>
          <span class="preview-orb"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l9 16H3z"/><path d="M12 9v5"/><circle cx="12" cy="17" r="1"/></svg></span>
          <span class="preview-orb"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20a8 8 0 0 1 16 0"/><path d="M9 15l3-6 3 6"/><circle cx="12" cy="9" r="1"/></svg></span>
        </div>

        <div class="preview-window preview-map" aria-hidden="true">
          <div class="preview-map-head">Mappa cantiere <span>Geofence · mezzi · replay</span></div>
          <div class="preview-map-canvas">
            <svg viewBox="0 0 520 330" preserveAspectRatio="xMidYMid slice" focusable="false">
              <defs>
                <linearGradient id="l-mapbg" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0" stop-color="#F4F8FD"/>
                  <stop offset="1" stop-color="#DDE8F4"/>
                </linearGradient>
              </defs>
              <rect width="520" height="330" fill="url(#l-mapbg)"/>
              <g fill="#D2DFEC" opacity=".8">
                <rect x="24" y="26" width="110" height="66" rx="8"/>
                <rect x="168" y="18" width="130" height="72" rx="8"/>
                <rect x="356" y="34" width="132" height="64" rx="8"/>
                <rect x="30" y="176" width="94" height="118" rx="8"/>
                <rect x="386" y="190" width="104" height="104" rx="8"/>
              </g>
              <g fill="none" stroke="#FFFFFF" stroke-width="18" stroke-linecap="round">
                <path d="M-10 136 H530"/>
                <path d="M150 -10 V340"/>
                <path d="M360 -10 L420 340"/>
              </g>
              <g fill="none" stroke="#C3D3E4" stroke-width="1.5">
                <path d="M-10 136 H530 M150 -10 V340 M360 -10 L420 340"/>
              </g>
              <polygon points="118,92 414,74 438,246 164,272" fill="rgba(29,78,137,.08)" stroke="#1D4E89" stroke-width="3" stroke-dasharray="9 7"/>
              <text x="134" y="112" fill="#1D4E89" font-family="system-ui, sans-serif" font-size="12" font-weight="800">Cantiere Nord</text>
              <path d="M210 214 C244 190 270 208 302 184 C330 162 354 170 380 146" fill="none" stroke="#1D4E89" stroke-width="4" stroke-linecap="round" stroke-dasharray="2 8"/>
              <circle cx="380" cy="146" r="7" fill="#1D4E89" stroke="#FFFFFF" stroke-width="3"/>
            </svg>
            <div class="preview-pin is-alarm pin-a">
              <span class="preview-pin-dot"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" focusable="false"><path d="M12 3l9 16H3z"/><path d="M12 9v5"/><circle cx="12" cy="17" r="1"/></svg></span>
              <span class="preview-pin-label">Pala meccanica 07 · Allarme</span>
            </div>
            <div class="preview-pin is-online pin-b">
              <span class="preview-pin-dot"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" focusable="false"><path d="M5 12l5 5 9-10"/></svg></span>
              <span class="preview-pin-label">Escavatore 12 · Online</span>
            </div>
            <div class="preview-pin pin-c">
              <span class="preview-pin-dot"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" focusable="false"><rect x="5" y="5" width="14" height="14" rx="3"/></svg></span>
              <span class="preview-pin-label">Dumper 03 · Fermo</span>
            </div>
          </div>
        </div>

        <aside class="preview-window preview-soc" aria-hidden="true">
          <div class="preview-soc-head">
            <strong>Centro allarmi SOC</strong>
            <span class="preview-soc-live"><span class="live-dot"></span>In diretta</span>
          </div>
          <div class="preview-alert">
            <div class="preview-alert-top"><span class="preview-alert-tag">Allarme</span><span class="preview-alert-time">17:42</span></div>
            <strong>Pala meccanica 07</strong>
            <p>Accensione fuori orario · Cantiere Nord</p>
            <span class="preview-alert-state">Da prendere in carico</span>
          </div>
          <div class="preview-alert">
            <div class="preview-alert-top"><span class="preview-alert-tag">Allarme</span><span class="preview-alert-time">17:48</span></div>
            <strong>Escavatore 12</strong>
            <p>Uscita dal cantiere · Fausto 04</p>
            <span class="preview-alert-state">Presa in carico · SOC</span>
          </div>
          <div class="preview-soc-done">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" focusable="false"><path d="M5 12l5 5 9-10"/></svg>
            <div><strong>Presa in carico registrata</strong><span>Registro delle azioni aggiornato.</span></div>
          </div>
        </aside>

        <div class="preview-window preview-replay" aria-hidden="true">
          <span class="preview-play"><svg viewBox="0 0 24 24" fill="currentColor" focusable="false"><path d="M8 5v14l11-7z"/></svg></span>
          <div class="preview-replay-main">
            <strong>Replay · Pala meccanica 07</strong>
            <small>Oggi · 17:42 · 12,4 km</small>
            <div class="preview-replay-track"><span></span></div>
          </div>
          <div class="preview-replay-speed"><span class="on">1×</span><span>2×</span><span>5×</span></div>
        </div>
      </figure>
    </div>
  </section>

  <section class="proof-bar" aria-label="Le prove operative">
    <div class="l-wrap">
      <ul class="proof-list">
        <li class="proof-item">
          <span class="proof-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-5.4 7-11a7 7 0 1 0-14 0c0 5.6 7 11 7 11Z"/><circle cx="12" cy="10" r="2.4"/></svg></span>
          <div><strong>Aree di cantiere</strong><span>geofence per cantieri e depositi</span></div>
        </li>
        <li class="proof-item">
          <span class="proof-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l9 16H3z"/><path d="M12 9v5"/><circle cx="12" cy="17" r="1"/></svg></span>
          <div><strong>Centro allarmi SOC</strong><span>allarmi e presa in carico</span></div>
        </li>
        <li class="proof-item">
          <span class="proof-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="10" width="14" height="10" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg></span>
          <div><strong>Blocco motore protetto</strong><span>solo a mezzo fermo</span></div>
        </li>
        <li class="proof-item">
          <span class="proof-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/></svg></span>
          <div><strong>Report firmati</strong><span>verificabili anche offline</span></div>
        </li>
        <li class="proof-item">
          <span class="proof-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14a5 5 0 0 1 5 6"/></svg></span>
          <div><strong>Multi-azienda</strong><span>ruoli e dati separati</span></div>
        </li>
      </ul>
    </div>
  </section>

  <section class="l-section l-section-alt" id="come-funziona" aria-labelledby="scenarios-title">
    <div class="l-wrap">
      <div class="section-head">
        <p class="l-eyebrow">Scenari operativi</p>
        <h2 class="section-title" id="scenarios-title">Tre prove, non cento funzioni</h2>
        <p class="section-lead">Non una lista infinita di funzioni. Tre prove operative, mostrabili in demo con dati simulati o con un mezzo pilota.</p>
      </div>
      <div class="scenario-grid">
        <article class="scenario-card">
          <p class="scenario-num"><span>1</span>Scenario 1</p>
          <h3>Furto o uso fuori orario</h3>
          <p class="scenario-lead">Alle 17:42 la Pala meccanica 07 si accende. Tu lo sai.</p>
          <p class="scenario-body">Il mezzo è fuori dall’orario consentito e dentro l’area del cantiere. @@BRAND@@ crea l’allarme, mostra posizione e storico, registra la presa in carico e consente il blocco motore solo quando è sicuro.</p>
          <p class="scenario-demo">La demo mostra: allarme, mappa, replay, registro delle azioni e blocco protetto.</p>
        </article>
        <article class="scenario-card">
          <p class="scenario-num"><span>2</span>Scenario 2</p>
          <h3>Manutenzione programmata</h3>
          <p class="scenario-lead">Il tagliando non deve diventare un fermo macchina.</p>
          <p class="scenario-body">Scadenze per data o chilometri, controlli di sicurezza e non conformità restano collegati al mezzo e al cantiere. Così la manutenzione si programma prima dell’emergenza.</p>
          <p class="scenario-demo">La demo mostra: scadenze, storico, controlli e allarme di manutenzione.</p>
        </article>
        <article class="scenario-card">
          <p class="scenario-num"><span>3</span>Scenario 3</p>
          <h3>Prova per cliente o assicurazione</h3>
          <p class="scenario-lead">Non uno screenshot. Una prova verificabile.</p>
          <p class="scenario-body">A fine mese @@BRAND@@ congela i dati in un’istantanea firmata. Il report può essere condiviso con un collegamento a scadenza e verificato anche fuori dalla piattaforma.</p>
          <p class="scenario-demo">La demo mostra: PDF, firma, verifica offline e registro delle azioni.</p>
        </article>
      </div>
    </div>
  </section>

  <section class="l-section l-dark" id="perche" aria-labelledby="why-title">
    <div class="l-wrap">
      <div class="section-head">
        <p class="l-eyebrow">Il differenziale</p>
        <h2 class="section-title" id="why-title">Perché non è il solito GPS?</h2>
        <p class="section-lead">I sistemi generalisti inseguono ogni settore. @@BRAND@@ nasce per chi lascia mezzi costosi in cantiere e ha bisogno di sicurezza, controllo e prove.</p>
      </div>
      <div class="why-grid">
        <article class="why-card">
          <span class="why-num">01</span>
          <h3>Sicurezza operativa</h3>
          <h4>Allarmi che chiedono un’azione</h4>
          <p>Disturbo del segnale GPS (jamming), taglio dell’alimentazione, SOS, uscita dal cantiere e accensione fuori orario entrano in una coda SOC con presa in carico e registro delle azioni.</p>
        </article>
        <article class="why-card">
          <span class="why-num">02</span>
          <h3>Prove verificabili</h3>
          <h4>Report che restano credibili</h4>
          <p>Istantanee mensili firmate e verificabili anche fuori dalla piattaforma, con collegamento a scadenza e controllo di integrità.</p>
        </article>
        <article class="why-card">
          <span class="why-num">03</span>
          <h3>Esperienza spaziale</h3>
          <h4>La centrale nella stanza</h4>
          <p>Finestre flottanti, mappa luminosa e centro allarmi affiancato, in stile visionOS. Stesse funzioni, presentazione memorabile; vista classica sempre disponibile.</p>
        </article>
      </div>
    </div>
  </section>

  <section class="l-section l-section-alt" id="pacchetti" aria-labelledby="packages-title">
    <div class="l-wrap">
      <div class="section-head">
        <p class="l-eyebrow">Pacchetti</p>
        <h2 class="section-title" id="packages-title">Pacchetti chiari, senza sorprese</h2>
        <p class="section-lead">Hardware, installazione, canone e assistenza vanno dichiarati prima della firma. I prezzi finali dipendono da mezzi e configurazione: la demo serve anche a definirli.</p>
      </div>
      <div class="package-grid">
        <article class="package-card">
          <div class="package-top"><h3 class="package-name">Start</h3></div>
          <p class="package-sub">Controllo essenziale</p>
          <p class="package-for">Per piccole flotte e artigiani.</p>
          <ul class="package-list">
            <li>Mappa, storico e aree di cantiere</li>
            <li>Allarmi base e manutenzione</li>
            <li>Report ed esportazioni</li>
          </ul>
        </article>
        <article class="package-card featured">
          <div class="package-top"><h3 class="package-name">Pro</h3><span class="package-badge">Consigliato</span></div>
          <p class="package-sub">Sicurezza del cantiere</p>
          <p class="package-for">Consigliato per mezzi d’opera e depositi.</p>
          <ul class="package-list">
            <li>Centro allarmi SOC e presa in carico</li>
            <li>Blocco motore protetto</li>
            <li>Missioni, sicurezza e report firmati</li>
          </ul>
        </article>
        <article class="package-card">
          <div class="package-top"><h3 class="package-name">Su misura</h3></div>
          <p class="package-sub">Multi-cantiere e integrazioni</p>
          <p class="package-for">Per aziende strutturate.</p>
          <ul class="package-list">
            <li>Multi-azienda e marchio personalizzato</li>
            <li>API, webhook e moduli</li>
            <li>Configurazione e supporto dedicati</li>
          </ul>
        </article>
      </div>
    </div>
  </section>

  <section class="l-section" id="faq" aria-labelledby="faq-title">
    <div class="l-wrap faq-wrap">
      <div class="section-head">
        <p class="l-eyebrow">Domande frequenti</p>
        <h2 class="section-title" id="faq-title">Domande frequenti</h2>
      </div>
      <div class="faq-list">
        <details>
          <summary>Funziona con i miei mezzi?</summary>
          <p>La piattaforma è pensata per tracker Teltonika, con FMC150 e CAN come riferimento. Compatibilità, segnali disponibili e installazione vanno verificati sul modello specifico prima della proposta.</p>
        </details>
        <details>
          <summary>Il blocco motore è sicuro?</summary>
          <p>Il comando è protetto: viene rifiutato se il mezzo risulta in movimento o la posizione GPS è troppo vecchia. Ogni comando viene registrato.</p>
        </details>
        <details>
          <summary>Che cosa significa “report verificabile”?</summary>
          <p>Il report mensile viene congelato e firmato. Chi lo riceve può controllarne l’integrità anche fuori dalla piattaforma, senza doversi fidare di uno screenshot o di un PDF modificabile.</p>
        </details>
        <details>
          <summary>Devo usare la vista spaziale?</summary>
          <p>No. È una presentazione alternativa delle stesse funzioni. La vista classica resta disponibile per il lavoro quotidiano.</p>
        </details>
      </div>
    </div>
  </section>

  <section class="demo-section l-dark" id="demo" aria-labelledby="demo-title">
    <div class="l-wrap demo-grid">
      <div class="demo-copy">
        <p class="l-eyebrow">Demo</p>
        <h2 class="section-title" id="demo-title">Proviamolo su un mezzo, non su un depliant.</h2>
        @@DEMO_INTRO@@
        @@DEMO_PRIVACY_NOTE@@
      </div>
      @@DEMO_FORM_CARD@@
    </div>
  </section>
</main>

<footer class="landing-footer">
  <div class="l-wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="landing-brand footer-logo" href="/" aria-label="@@BRAND@@, pagina iniziale">
          <img src="/brand/beewing-logo-piatto-scuro.png"
               alt="@@BRAND@@" width="220" height="124">
        </a>
        <p>Centrale operativa per mezzi d’opera e cantieri. Sicurezza, controllo e prove verificabili.</p>
      </div>
      <ul class="footer-links" aria-label="Collegamenti utili">
        <li><a href="#come-funziona">Come funziona</a></li>
        <li><a href="#pacchetti">Pacchetti</a></li>
        <li><a href="/verify">Verifica report</a></li>
        <li><a href="#faq">Domande frequenti</a></li>
        @@FOOTER_PUBLIC_LINKS@@
        <li><a href="/login">Accedi</a></li>
      </ul>
    </div>
    <div class="footer-bottom">
      <span>@@BRAND@@ · Centrale operativa per mezzi d’opera e cantieri</span>
      <span>Anteprima con dati dimostrativi.</span>
    </div>
  </div>
</footer>
<script>
@@DEMO_SCRIPT@@
</script>
</body>
</html>
"""


def _demo_cta(active: bool, *, hero: bool = False) -> str:
    """CTA coerente: il modulo spento non promette una richiesta."""
    if active:
        label = "Richiedi la demo di cinque minuti" if hero else "Richiedi una demo"
    elif hero:
        label = "Demo in preparazione"
    else:
        label = "Vai alla demo"
    cls = "l-btn l-btn-primary" if hero else "l-btn l-btn-secondary"
    return f'<a class="{cls}" href="#demo">{label}</a>'


def _menu_demo_cta(active: bool) -> str:
    label = "Richiedi una demo" if active else "Vai alla demo"
    return f'<a class="l-btn l-btn-primary" href="#demo">{label}</a>'


def _demo_form_card(config: PublicSiteConfig, active: bool) -> str:
    disabled = "" if active else " disabled"
    aria_disabled = "" if active else ' aria-disabled="true"'
    state = "active" if active else "disabled"
    if active:
        heading = "Richiedi una demo"
        intro = (
            "Compila i campi: la richiesta viene inviata solo dopo la consegna reale. "
            "I campi contrassegnati come facoltativi possono restare vuoti."
        )
        note = (
            "Nessuna copia viene salvata nel database operativo. I dati sono usati solo "
            "per rispondere alla richiesta demo."
        )
        button = '<button class="l-btn l-btn-primary" type="submit">Invia richiesta demo</button>'
        privacy_text = (
            'Presa visione dell\'<a href="/privacy">informativa privacy</a> '
            "(obbligatoria)."
        )
    else:
        heading = "La demo non è ancora attiva"
        intro = (
            "Il canale di richiesta demo non è ancora attivo. I campi sono disattivati. "
            "Nessun dato viene raccolto, inviato o salvato."
        )
        note = (
            "Questo modulo non invia ancora richieste. I campi e il pulsante restano "
            "disattivati finché il canale non sarà disponibile."
        )
        button = (
            '<button class="l-btn l-btn-primary" type="submit" disabled aria-disabled="true">'
            "Invio non ancora disponibile</button>"
        )
        privacy_text = (
            "Presa visione dell'informativa privacy: il testo definitivo sarà disponibile "
            "prima dell'attivazione del modulo."
        )
    address_attr = f' data-demo-address="{html.escape(config.demo_address, quote=True)}"' if active else ""
    return f'''<div class="demo-form-card">
        <h3>{heading}</h3>
        <p>{intro}</p>
        <form class="demo-form" id="demo-form" novalidate data-demo-state="{state}"{address_attr}>
          <div class="demo-hp" aria-hidden="true">
            <label for="demo-website">Non compilare questo campo</label>
            <input id="demo-website" name="website" type="text" tabindex="-1" autocomplete="off"{disabled}>
          </div>
          <div class="demo-field">
            <label for="demo-name">Nome e cognome</label>
            <input id="demo-name" name="nome" type="text" autocomplete="name" placeholder="Nome e cognome" required{disabled}>
          </div>
          <div class="demo-field">
            <label for="demo-company">Azienda</label>
            <input id="demo-company" name="azienda" type="text" autocomplete="organization" placeholder="Nome dell'azienda" required{disabled}>
          </div>
          <div class="demo-field">
            <label for="demo-email">E-mail di lavoro</label>
            <input id="demo-email" name="email" type="email" autocomplete="email" placeholder="La tua e-mail aziendale" required{disabled}>
          </div>
          <div class="demo-field">
            <label for="demo-phone">Telefono <span class="demo-optional">(facoltativo)</span></label>
            <input id="demo-phone" name="telefono" type="tel" autocomplete="tel" placeholder="Preferibilmente con prefisso"{disabled}>
          </div>
          <div class="demo-field">
            <label for="demo-fleet">Numero indicativo di mezzi</label>
            <select id="demo-fleet" name="mezzi" required{disabled}>
              <option value="" selected>Scegli una fascia</option>
              <option value="1-5">Da 1 a 5 mezzi</option>
              <option value="6-20">Da 6 a 20 mezzi</option>
              <option value="21-50">Da 21 a 50 mezzi</option>
              <option value="oltre-50">Oltre 50 mezzi</option>
            </select>
          </div>
          <div class="demo-field">
            <label for="demo-message">Messaggio <span class="demo-optional">(facoltativo)</span></label>
            <textarea id="demo-message" name="messaggio" rows="3" placeholder="Breve descrizione della richiesta"{disabled}></textarea>
          </div>
          <label class="demo-consent">
            <input id="demo-privacy" name="privacy" type="checkbox" required{disabled}>
            <span>{privacy_text}</span>
          </label>
          <p class="demo-form-note">{note}</p>
          {button}
          <p id="demo-status" role="status" aria-live="polite"></p>
        </form>
      </div>'''


def _demo_script(active: bool) -> str:
    if not active:
        return """(function () {
  const form = document.getElementById('demo-form');
  if (!form) return;
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    const status = document.getElementById('demo-status');
    if (status) {
      status.textContent = 'Il modulo demo non è ancora attivo: nessun dato è stato raccolto, inviato o salvato.';
    }
  });
})();"""
    return """(function () {
  const form = document.getElementById('demo-form');
  if (!form) return;
  const status = document.getElementById('demo-status');
  const submit = form.querySelector('button[type="submit"]');
  const address = form.getAttribute('data-demo-address') || '';
  form.addEventListener('submit', async function (event) {
    event.preventDefault();
    if (!form.checkValidity()) { form.reportValidity(); return; }
    const payload = {
      nome: form.elements.nome.value.trim(),
      azienda: form.elements.azienda.value.trim(),
      email: form.elements.email.value.trim(),
      telefono: form.elements.telefono.value.trim(),
      mezzi: form.elements.mezzi.value,
      messaggio: form.elements.messaggio.value.trim(),
      privacy: form.elements.privacy.checked,
      website: form.elements.website.value
    };
    if (status) { status.className = ''; status.textContent = ''; }
    if (submit) submit.disabled = true;
    try {
      const response = await fetch('/demo-richiesta', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (!response.ok) throw new Error('invio non riuscito');
      form.hidden = true;
      if (status) {
        status.className = 'demo-success';
        status.textContent = 'Richiesta inviata: conferma ricevuta dopo la consegna. Ti risponderemo tramite il canale demo configurato.';
      }
    } catch (error) {
      if (submit) submit.disabled = false;
      if (status) {
        status.className = 'demo-error';
        status.textContent = 'Invio non riuscito. Scrivici direttamente a ' + address + ' oppure riprova più tardi.';
      }
    }
  });
})();"""


def _public_head(public: PublicSiteConfig, brand: str) -> str:
    """Canonical e Open Graph con dominio, testi e asset marchio approvati."""
    links = [
        '<link rel="icon" href="/favicon.ico" sizes="any">',
        '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">',
        '<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
    ]
    if public.identity_ready:
        url = html.escape(f"https://{public.public_domain}/", quote=True)
        image = html.escape(
            f"https://{public.public_domain}/brand/beewing-logo-hero.png",
            quote=True,
        )
        title = html.escape(
            f"{brand} · Centrale operativa per mezzi d’opera e cantieri",
            quote=True,
        )
        description = html.escape(
            f"{brand} unisce GPS, aree di cantiere, allarmi antifurto, "
            "manutenzione e report firmati verificabili per mezzi d’opera e cantieri.",
            quote=True,
        )
        links.extend([
            f'<link rel="canonical" href="{url}">',
            f'<meta property="og:url" content="{url}">',
            '<meta property="og:type" content="website">',
            f'<meta property="og:site_name" content="{html.escape(brand, quote=True)}">',
            f'<meta property="og:title" content="{title}">',
            f'<meta property="og:description" content="{description}">',
            f'<meta property="og:image" content="{image}">',
            '<meta property="og:image:width" content="2048">',
            '<meta property="og:image:height" content="1152">',
            f'<meta property="og:image:alt" content="{html.escape(brand, quote=True)}">',
            '<meta property="og:locale" content="it_IT">',
        ])
    return "\n".join(links)


def render_landing(settings: Settings | None = None, demo_active: bool = False) -> str:
    """Pagina pubblica statica, con configurazione pubblica e modulo dormiente."""
    public = settings.public_site if settings is not None else PublicSiteConfig()
    brand = brand_name(public)
    active = bool(demo_active and public.demo_ready)
    if active:
        intro = (
            "<p>Demo di cinque minuti: area di cantiere, accensione fuori orario, presa in carico "
            "dell’allarme, blocco protetto e report firmato. Poi decidiamo insieme pacchetto, "
            "hardware e installazione.</p>"
        )
        privacy_note = (
            '<p class="demo-privacy"><strong>Assistenza e privacy:</strong> i canali pubblici '\
            "sono collegati solo quando le pagine sono complete e pubblicabili.</p>"
        )
        footer_demo = '<li><a href="#demo">Richiedi una demo</a></li>'
    else:
        intro = (
            "<p>La demo mostra area di cantiere, accensione fuori orario, presa in carico "
            "dell’allarme, blocco protetto e report firmato. Il canale di richiesta non è ancora "
            "attivo: il modulo si attiverà solo con un fornitore transazionale separato "
            "configurato e testato e con l'informativa privacy approvata.</p>"
        )
        privacy_note = (
            '<p class="demo-privacy"><strong>Assistenza e privacy:</strong> i canali sono '\
            "pubblicati solo quando completi. La privacy resta una bozza finché il titolare "
            "non approva il testo definitivo.</p>"
        )
        footer_demo = '<li><a href="#demo">Vai alla demo</a></li>'
    extra_links = ""
    if public.support_ready:
        extra_links += '\n        <li><a href="/assistenza">Assistenza</a></li>'
    if public.privacy_ready:
        extra_links += '\n        <li><a href="/privacy">Privacy</a></li>'
    page = PAGE
    page = page.replace("@@HEADER_DEMO_CTA@@", _demo_cta(active))
    page = page.replace("@@MENU_DEMO_CTA@@", _menu_demo_cta(active))
    page = page.replace("@@HERO_DEMO_CTA@@", _demo_cta(active, hero=True))
    page = page.replace("@@DEMO_INTRO@@", intro)
    page = page.replace("@@DEMO_PRIVACY_NOTE@@", privacy_note)
    page = page.replace("@@DEMO_FORM_CARD@@", _demo_form_card(public, active))
    page = page.replace("@@FOOTER_PUBLIC_LINKS@@", footer_demo + extra_links)
    page = page.replace("@@DEMO_SCRIPT@@", _demo_script(active))
    page = page.replace("@@BRAND@@", html.escape(brand, quote=True))
    page = page.replace("@@PUBLIC_HEAD@@", _public_head(public, brand))
    return page.replace("</head>", "<style>" + LANDING_CSS + "</style></head>")
