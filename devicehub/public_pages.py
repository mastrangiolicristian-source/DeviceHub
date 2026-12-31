"""Pagine pubbliche Assistenza e Privacy.

Il contenuto legale non viene inventato: la Privacy resta una bozza non
pubblicabile finche' il titolare non approva testo, data e configurazione.
In produzione la rotta risponde 404 finche' privacy_ready e' falso; in
anteprima locale la bozza mostra l'indirizzo reale configurato. La pagina
Assistenza usa il canale reale solo quando l'indirizzo di ruolo e' valido.
"""

from __future__ import annotations

import html

from .landing import LANDING_PALETTE
from .public_site import PublicSiteConfig, brand_name, valid_email


def _esc(value: str) -> str:
    return html.escape(value or "", quote=True)


def _brand(config: PublicSiteConfig) -> str:
    return _esc(brand_name(config))


def _short_brand(config: PublicSiteConfig) -> str:
    return _esc(brand_name(config).split(" · ")[0])


def _base_css() -> str:
    p = LANDING_PALETTE
    return f"""
  :root {{
    --bg:{p['bg']}; --surface:{p['surface']}; --alt:{p['surface_alt']};
    --ink:{p['ink']}; --muted:{p['muted']}; --navy:{p['navy']};
    --navy-deep:{p['navy_deep']}; --line:{p['line']}; --line-strong:{p['line_strong']};
    --accent:{p['accent']}; --accent-hover:{p['accent_hover']}; --soft:{p['accent_soft']};
    --accent-ink:{p['accent_ink']}; --ok:{p['ok']}; --ok-soft:{p['ok_soft']};
    --blue:{p['blue']}; --warn:#8A5A00; --warn-soft:#FFF6DD;
    --wrap:min(860px, calc(100% - 32px));
  }}
  *, *::before, *::after {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font-family:system-ui,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
    font-size:16px; line-height:1.65; }}
  a {{ color:var(--blue); }}
  :focus-visible {{ outline:3px solid var(--navy); outline-offset:3px; border-radius:4px; }}
  .pub-wrap {{ width:var(--wrap); margin-inline:auto; }}
  .pub-header {{ background:rgba(248,250,252,.96); border-bottom:1px solid var(--line); }}
  .pub-header-inner {{ min-height:68px; display:flex; align-items:center; justify-content:space-between; gap:16px; }}
  .pub-brand {{ display:inline-flex; align-items:center; gap:10px; color:var(--navy); font-size:19px; font-weight:850; letter-spacing:-.02em; text-decoration:none; }}
  .pub-brand img {{ width:32px; height:32px; flex:0 0 32px; border-radius:8px; display:block; }}
  .pub-brand-short {{ display:none; }}
  .pub-home {{ display:inline-flex; align-items:center; gap:4px; min-height:44px; padding:8px 10px;
    font-size:14px; font-weight:700; color:var(--navy); text-decoration:none; white-space:nowrap; }}
  .pub-home:hover {{ text-decoration:underline; text-underline-offset:4px; }}
  .draft-banner {{ margin-top:20px; padding:16px 18px; border-radius:16px;
    background:var(--warn-soft); border:1px solid #D9A514; color:#4A3200; }}
  .draft-banner strong {{ display:block; font-size:15px; letter-spacing:.06em; text-transform:uppercase; }}
  .draft-banner p {{ margin:4px 0 0; font-size:14px; }}
  .pub-main {{ padding:44px 0 64px; }}
  .pub-card {{ background:var(--surface); border:1px solid var(--line); border-radius:24px;
    padding:34px; box-shadow:0 18px 44px -26px rgba(10,31,68,.28); }}
  .pub-eyebrow {{ margin:0; font-size:12px; font-weight:800; letter-spacing:.14em;
    text-transform:uppercase; color:var(--blue); }}
  h1 {{ margin:10px 0 0; font-size:clamp(30px,5vw,44px); line-height:1.1;
    letter-spacing:-.03em; color:var(--navy); }}
  .pub-lead {{ margin:18px 0 0; font-size:18px; color:var(--ink); }}
  .pub-card p {{ margin:14px 0 0; }}
  .pub-card h2 {{ margin:34px 0 0; padding-top:22px; border-top:1px solid var(--line);
    font-size:21px; line-height:1.25; letter-spacing:-.02em; color:var(--navy); }}
  .pub-card h3 {{ margin:20px 0 0; font-size:16.5px; color:var(--navy); }}
  .pub-card ul {{ margin:12px 0 0; padding-left:22px; }}
  .pub-card li {{ margin:6px 0; }}
  .pub-note {{ margin-top:22px; padding:14px 16px; border-radius:14px;
    background:var(--alt); border:1px solid var(--line); font-size:14px; }}
  .pub-note strong {{ color:var(--navy); }}
  .pub-kv {{ display:grid; grid-template-columns:minmax(0,180px) minmax(0,1fr); gap:8px 16px;
    margin:16px 0 0; }}
  .pub-kv dt {{ font-weight:750; color:var(--navy); }}
  .pub-kv dd {{ margin:0; overflow-wrap:anywhere; }}
  .pub-pill {{ display:inline-flex; align-items:center; padding:4px 10px; border-radius:999px;
    background:var(--alt); border:1px solid var(--line-strong); font-size:12.5px; font-weight:750; }}
  .pub-mail {{ display:inline-flex; align-items:center; min-height:44px; font-weight:750; }}
  .pub-footer {{ border-top:1px solid var(--line); padding:22px 0 30px;
    font-size:13px; color:var(--muted); }}
  @media (max-width:640px) {{
    .pub-card {{ padding:22px 18px; border-radius:20px; }}
    .pub-kv {{ grid-template-columns:1fr; gap:2px; }}
    .pub-kv dd {{ margin-bottom:10px; }}
    .pub-header-inner {{ min-height:52px; flex-wrap:nowrap; padding:8px 0; gap:8px; }}
    .pub-brand {{ font-size:15px; gap:7px; white-space:nowrap; min-width:0; overflow:hidden; text-overflow:ellipsis; }}
    .pub-brand-full {{ display:none; }}
    .pub-brand-short {{ display:inline; }}
    .pub-brand img {{ width:26px; height:26px; flex-basis:26px; border-radius:7px; }}
    .pub-home {{ font-size:12px; padding:6px 0; margin-left:auto; flex:0 0 auto; }}
  }}
"""


def _shell(
    config: PublicSiteConfig,
    *,
    title: str,
    eyebrow: str,
    heading: str,
    body: str,
    draft: bool,
) -> str:
    banner = ""
    if draft:
        banner = (
            '<div class="draft-banner" role="note">'
            "<strong>Bozza — non pubblicabile</strong>"
            "<p>Questa anteprima locale non è collegata dal footer né dal login. "
            "Mancano dati definitivi e contenuti approvati.</p>"
            "</div>"
        )
    suffix = " · Bozza" if draft else ""
    footer = (
        "Anteprima locale non pubblicabile" if draft else "Pagina pubblica"
    )
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="{'noindex, nofollow' if draft else 'index, follow'}">
<title>{_esc(title)} · {_brand(config)}{suffix}</title>
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<style>{_base_css()}</style>
</head>
<body>
<header class="pub-header">
  <div class="pub-wrap pub-header-inner">
    <a class="pub-brand" href="/"><img src="/brand/beewing-app-icon-192.png" alt="" width="32" height="32"><span class="pub-brand-full">{_brand(config)}</span><span class="pub-brand-short">{_short_brand(config)}</span></a>
    <a class="pub-home" href="/"><span aria-hidden="true">← </span>Pagina iniziale</a>
  </div>
</header>
<main class="pub-main">
  <div class="pub-wrap">
    {banner}
    <article class="pub-card">
      <p class="pub-eyebrow">{_esc(eyebrow)}</p>
      <h1>{_esc(heading)}</h1>
      {body}
    </article>
  </div>
</main>
<footer class="pub-footer">
  <div class="pub-wrap">{footer} · {_brand(config)}</div>
</footer>
</body>
</html>
"""


SUPPORT_BASE_TEXT = (
    "Hai bisogno di aiuto con la piattaforma, un mezzo o un allarme?",
    "Scrivici indicando azienda, mezzo interessato e una breve descrizione del problema. "
    "Se riguarda un allarme, aggiungi data e ora dell'evento: ci aiuta a ritrovare subito "
    "le informazioni giuste.",
)


def render_support_page(config: PublicSiteConfig, *, draft: bool) -> str:
    paragraphs = "".join(
        f"<p>{html.escape(text, quote=False)}</p>" for text in SUPPORT_BASE_TEXT
    )
    extra: list[str] = []
    if config.support_ready:
        extra.append(
            "<h2>Contatti</h2>"
            f'<p><a class="pub-mail" href="mailto:{_esc(config.support_address)}">'
            f"{_esc(config.support_address)}</a></p>"
            "<p>Il canale pubblicato è la casella di posta indicata. Non pubblichiamo "
            "numeri di telefono.</p>"
            "<h2>Cosa indicare nella richiesta</h2>"
            "<ul>"
            "<li>Il nome dell'azienda e il tuo ruolo.</li>"
            "<li>La targa o il modello del mezzo interessato, se la richiesta riguarda un veicolo.</li>"
            "<li>Data e ora dell'evento, con il fuso orario se possibile.</li>"
            "<li>Una descrizione breve del problema e il messaggio di errore, se compare.</li>"
            "</ul>"
            "<h2>Allarmi e sicurezza</h2>"
            "<p>Per un allarme indica nell'oggetto «Allarme» e specifica data, ora e mezzo. "
            "Non inviare password, token API o chiavi private via e-mail.</p>"
            "<p>Per blocchi motore, accessi e modifiche ai ruoli usa i canali già attivi "
            "della piattaforma e conferma l'operazione tramite il referente aziendale.</p>"
        )
        if config.support_hours:
            extra.append(
                "<h2>Orari di assistenza</h2>"
                f"<p>{_esc(config.support_hours)}</p>"
            )
        if config.support_response_time:
            extra.append(
                "<h2>Tempi di risposta</h2>"
                f"<p>{_esc(config.support_response_time)}</p>"
            )
    else:
        extra.append(
            '<div class="pub-note"><strong>Indirizzo non ancora configurato.</strong> '
            "Nessun recapito, numero telefonico, orario o tempo di risposta viene pubblicato "
            "finché non sarà approvato un canale reale.</div>"
        )
    return _shell(
        config,
        title="Assistenza",
        eyebrow="Assistenza",
        heading="Come possiamo aiutarti",
        body=paragraphs + "".join(extra),
        draft=draft,
    )


def render_privacy_page(config: PublicSiteConfig, *, draft: bool) -> str:
    controller = _esc(config.privacy_controller) if config.privacy_controller else "Da configurare"
    show_privacy_mail = bool(
        config.privacy_ready
        or (draft and valid_email(config.privacy_address))
    )
    privacy_mail = (
        f'<a class="pub-mail" href="mailto:{_esc(config.privacy_address)}">'
        f"{_esc(config.privacy_address)}</a>"
        if show_privacy_mail
        else "Da configurare"
    )
    updated = _esc(config.privacy_last_updated) if config.privacy_last_updated else "Da definire"
    draft_note = ""
    if draft:
        draft_note = (
            '<div class="pub-note"><strong>Contenuto provvisorio.</strong> '
            "Le sezioni descrivono la struttura richiesta, ma non costituiscono "
            "un'informativa definitiva. Il testo legale sarà approvato dal titolare "
            "prima della pubblicazione.</div>"
        )
    body = f"""
{draft_note}
<p class="pub-lead">Struttura dell'informativa sul trattamento dei dati personali per il sito pubblico, il modulo demo e la piattaforma di gestione flotta.</p>

<h2>1. Titolare del trattamento</h2>
<dl class="pub-kv">
  <dt>Titolare</dt><dd>{controller}</dd>
  <dt>Indirizzo privacy</dt><dd>{privacy_mail}</dd>
</dl>

<h2>2. Finalità e basi giuridiche</h2>
<h3>Sito pubblico</h3>
<p>Funzionamento tecnico del sito, sicurezza e risposta alle richieste di contatto. La base giuridica è indicata nell'informativa approvata dal titolare.</p>
<h3>Modulo demo</h3>
<p>Gestione delle richieste di dimostrazione e ricontatto commerciale. Il modulo raccoglie la presa visione dell'informativa; eventuali consensi aggiuntivi saranno richiesti solo se previsti dalla base giuridica scelta.</p>
<h3>Piattaforma</h3>
<p>Erogazione del servizio di monitoraggio flotta, gestione allarmi, manutenzione, missioni, report, audit e sicurezza. Le basi giuridiche contrattuali e di legge sono indicate nell'informativa approvata dal titolare.</p>

<h2>3. Categorie di dati trattati</h2>
<ul>
  <li>Contatti: nome, azienda, e-mail di lavoro, telefono facoltativo e messaggio.</li>
  <li>Dati aziendali: anagrafica cliente, ruoli, tenant e moduli attivi.</li>
  <li>Posizioni GPS e dati di movimento dei mezzi.</li>
  <li>Dati veicolo: targa, modello, IMEI, batteria, carburante, odometro e diagnostica.</li>
  <li>Eventuali dati conducente previsti dalla configurazione contrattuale.</li>
  <li>Log applicativi, audit delle azioni, allarmi e report firmati.</li>
</ul>

<h2>4. Tempi di conservazione</h2>
<p>I dati sono conservati per il tempo necessario alle finalità indicate e secondo le impostazioni contrattuali della piattaforma. I termini specifici per posizioni, allarmi, log, audit e report sono definiti nell'informativa approvata dal titolare.</p>

<h2>5. Fornitori e responsabili del trattamento</h2>
<ul>
  <li>Hosting e infrastruttura della piattaforma.</li>
  <li>Posta transazionale per le richieste demo, separata dai canali di report e allarmi.</li>
  <li>Servizi mappe per la visualizzazione cartografica.</li>
  <li>Servizi SMS per le notifiche configurate.</li>
  <li>Eventuale servizio antispam, come Cloudflare Turnstile o equivalente, se attivato.</li>
</ul>
<p>L'elenco nominativo aggiornato è pubblicato solo dopo la nomina dei responsabili.</p>

<h2>6. Diritti dell'interessato</h2>
<p>L'interessato può chiedere accesso, rettifica, cancellazione, limitazione, opposizione e portabilità, e può proporre reclamo all'autorità di controllo competente. Le richieste si esercitano tramite l'indirizzo privacy indicato sopra.</p>

<h2>7. Cookie e strumenti di analisi</h2>
<p>La landing pubblica non installa cookie di profilazione né strumenti di analisi di terze parti. La piattaforma usa memoria tecnica locale del browser per preferenze come tema e audio; non sono cookie di tracciamento.</p>

<h2>8. Titolare e responsabile nella piattaforma</h2>
<p>Per i dati GPS dei mezzi e dei conducenti, il cliente aziendale che decide finalità e mezzi del trattamento opera come titolare autonomo. Il fornitore della piattaforma tratta quei dati come responsabile per suo conto, secondo il contratto e le istruzioni ricevute.</p>

<h2>9. Data di ultimo aggiornamento</h2>
<p>{updated}</p>
"""
    return _shell(
        config,
        title="Informativa privacy",
        eyebrow="Privacy",
        heading="Informativa sul trattamento dei dati personali",
        body=body,
        draft=draft,
    )
