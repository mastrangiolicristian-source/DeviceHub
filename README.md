# DeviceHub — ingestione GPS e provisioning

Modulo di ingestione per la piattaforma flotta: riceve i dati dai tracker
Teltonika via TCP, li decodifica (Codec 8 / 8E), li salva e aggiorna la tabella
`vehicles` della dashboard esistente. Include il generatore dei comandi di
configurazione da inviare al GPS e un simulatore per provare tutto senza
hardware.

Hardware di riferimento: **Teltonika FMC150** (CAN integrato).
Guida di acquisto, cablaggio e collaudo: [docs/fmc150-commissioning.md](docs/fmc150-commissioning.md).

## Installazione

```bash
python3 -m pip install -r requirements.txt
```

## Avvio

```bash
# ingestione TCP su 5027 + API su 8010
DEVICEHUB_DB=./devicehub.db python3 -m devicehub
```

Prova completa senza GPS (device simulato che invia 5 posizioni):

```bash
python3 -m devicehub.simulator --packets 5 --interval 2
```

## Accesso da un altro browser

L'anteprima di questo workspace e' privata e temporanea: non e' un indirizzo
pubblico. Per aprire la piattaforma da un browser qualsiasi servono un server
raggiungibile e un nome con HTTPS.

1. **Produzione (consigliato)**: seguire la checklist [docs/deploy-checklist.md](docs/deploy-checklist.md),
   con i dettagli in [docs/deploy-vps.md](docs/deploy-vps.md).
   Al termine la dashboard risponde su `https://api.tuodominio.it/`, il login
   su `/login`, i GPS sulla porta 5027; qualsiasi browser vede la stessa
   interfaccia.
2. **Prova temporanea con tunnel**, da una macchina dove gira il servizio:

   ```bash
   cloudflared tunnel --url http://127.0.0.1:8010
   # oppure: ngrok http 8010
   ```

   Il tunnel stampa un indirizzo `https://...` valido finche' il processo resta
   acceso. Prima di condividerlo impostare `DEVICEHUB_ADMIN_PASSWORD` e
   `DEVICEHUB_SESSION_SECRET`: in produzione la dashboard richiede sempre il
   login e senza un amministratore creato non c'e' nessun account utilizzabile.
3. **Anteprima del workspace**: la scheda Browser qui accanto mostra il
   servizio in esecuzione, ma l'indirizzo e' riservato a chi sta lavorando e
   non e' adatto a un cliente.

Con dati veri (targhe, posizioni) servono login attivo, HTTPS e una password
per ogni utente: sono dati personali.

## Funzionalità chiave delle ultime release

Queste funzioni vivono nella dashboard (`/`) e nella pagina di accesso, non
richiedono servizi esterni e non cambiano il modo di avviare il servizio.

### Design System Liquid Glass & Refraction

Il materiale unico del tema sta in `devicehub/theme.py` (`LIQUID_GLASS_CSS`) e
veste testata, pannelli laterali, card KPI, tabelle, modali, command palette,
toast, login e pagine di report. Ogni superficie riceve una tinta traslucida
(più densa per ciò che fluttua sopra dati in scorrimento), un bordo a gradiente
da 1 px realizzato con `background-clip: padding-box, border-box` e smussi con
`box-shadow: inset`. Lo spessore del bordo resta quello originale: cambiano
solo sfondo, bordo e filtri, mentre flexbox e grid non vengono toccati.

- **Tema giorno e notte**: tutti i valori sono token in `:root` e `body.dark`
  (`--lg-fill`, `--lg-rim`, `--lg-bevel`, `--lg-blur`), quindi il passaggio di
  tema non ricalcola il foglio di stile.
- **Rifrazione reale**: su Chromium lo script aggiunge `lg-refract-ready` solo
  quando il nodo `#lg-refract` esiste e il motore accetta la sintassi; il
  `backdrop-filter` diventa `blur(18px) saturate(145%) url(#lg-refract)`. Il
  filtro (`feTurbulence` + `feGaussianBlur` + `feDisplacementMap`, scala 6)
  sposta il solo sfondo di pochi pixel: il testo davanti resta nitido.
- **Fallback sicuri**: Safari e Firefox convalidano `url()` ma scartano
  l'intera dichiarazione, blur compreso, quindi la distorsione è confinata a
  `@supports (-webkit-app-region: inherit)`; dove `backdrop-filter` non è
  supportato i pannelli tornano opachi invece di lasciare un buco trasparente.
- **Accessibilità**: con `prefers-reduced-motion: reduce` o
  `prefers-reduced-transparency: reduce` la distorsione sparisce e il vetro
  diventa opaco, con il bordo del tema ripristinato; in stampa ogni superficie
  è bianca e senza filtri. I testi dei componenti vetrosi restano sopra 4,5:1
  in entrambi i temi.

### Scorciatoie da tastiera e command palette

| Tasto | Azione |
| --- | --- |
| `Ctrl` + `K` / `⌘` + `K` | apre o richiude la ricerca rapida |
| `R` | aggiorna i dati della flotta |
| `Esc` | chiude in ordine: palette, modale, menu strumenti, pannello laterale |

La palette cerca per **targa, modello o IMEI** tra i mezzi e i dispositivi
della flotta, mostra il numero di risultati e si muove con le frecce più
`Invio`; scegliendo una voce si apre la mappa con il mezzo selezionato. È un
`role="dialog"` con input `combobox` e lista `listbox`, riporta il focus
dov'era alla chiusura e ignora la scorciatoia quando un modale è già aperto.
Anche `R` non scatta mentre si scrive in un campo, con la palette o un modale
aperti.

### Notifiche toast e persistenza avanzata

Gli avvisi compaiono in uno stack **in basso a destra** (`#toast-stack`,
`aria-live="polite"`), con bordo colorato per esito (`success`, `error`,
`info`), animazione di entrata e uscita, chiusura al clic e limite di larghezza
per non coprire i contenuti su schermi piccoli. Le preferenze restano nel
browser, sempre dentro `try/catch` così la navigazione privata restrittiva non
interrompe la dashboard:

| Chiave | Contenuto |
| --- | --- |
| `dh_theme` | tema scelto (giorno/notte), riapplicato al primo paint |
| `dh_audio_alerts` | avvisi sonori e vocali attivi o spenti |
| `dh_last_view` | ultima scheda attiva, ripristinata solo se nell'elenco delle viste note |
| `dh_playback_prefs` | velocità di riproduzione (1×, 2×, 5×, 10×) e giorno scelto (oggi, ieri, data) |

Alla riapertura la dashboard ripristina vista, velocità e data del playback;
un valore mancante o corrotto viene ignorato senza errori.

### Skeleton loader e tooltip di stato

Durante i caricamenti le tabelle (flotta, censimento), l'elenco dispositivi e i
valori KPI mostrano skeleton con **shimmer** (`.skeleton-glass`,
`.skeleton-value`) al posto di righe vuote, così la struttura della pagina non
salta al primo dato. Il badge di stato della testata espone nel tooltip le
metriche live, aggiornate ogni secondo senza chiamate aggiuntive al server:
stato della connessione, mezzi online sul totale, **ultimo ping**, **latenza
API** dell'ultima richiesta (in millisecondi) e **porta TCP** configurata,
oltre allo stato della rete del browser. Le stesse informazioni restano
nell'etichetta accessibile per gli screen reader.

### Moduli opzionali per cliente (sette moduli)

Tachigrafo, Report ESG, Centro SOC, Video, Rifornimenti, Sicurezza e Missioni
sono moduli a parte: ogni cliente parte con i sette moduli **spenti** e li
riceve solo quando l'amministratore della piattaforma li attiva. La manutenzione
ordinaria resta nel pacchetto base inclusivo. Le chiavi ammesse sono
`tachigrafo`, `esg`, `soc`, `video`, `rifornimenti`, `sicurezza` e `missioni`;
non serve nessuna variabile d'ambiente nuova.

- `GET /my/modules` restituisce i moduli del cliente dell'utente, il profilo
  (`vertical`, `package` con le etichette leggibili) e le richieste ancora
  aperte; `POST /my/modules/request` registra una richiesta che nasce sempre
  `pending`. Il cliente non puo' attivare un modulo da solo. I profili
  Manager ricevono **403** su `POST /my/modules/request`: non creano richieste
  e non vedono CTA di sblocco.
- `GET /admin/tenants/{tenant}/modules` legge moduli e profilo (il `{tenant}`
  accetta il nome del cliente o il suo id) e restituisce anche gli elenchi
  `verticals` / `packages` / `vehicle_type_options` e le `suggestions` di
  moduli per verticale. `PUT` accetta `{"modules": {"video": true},
  "vertical": "bus_passeggeri", "package": "pro", "vehicle_types":
  ["bus_passeggeri"]}`: moduli e profilo si possono aggiornare anche
  separatamente, e il vecchio corpo `{"esg": true}` resta valido. Ogni
  modifica scrive `tenant_modules` in `admin_audit` con autore, cliente,
  moduli e, se presenti, verticale, pacchetto e mezzi posseduti.
- **Verticale e pacchetto del cliente**: verticali `trasporto_pesante`
  (Trasporti pesanti), `bus_passeggeri` (Bus e passeggeri), `furgoni_consegne`
  (Furgoni e consegne), `mezzi_opera` (Mezzi d'opera), `auto_aziendali` (Auto
  aziendali), `altro` (Altro); pacchetti `start`, `pro`, `enterprise`,
  `su_misura`. Restano separati dalla soluzione tecnica (connettivita' e mappe)
  della scheda Soluzioni, che mostra comunque verticale e pacchetto attivi.
- **Mezzi posseduti dall'impresa**: selezione multipla nel profilo, separata
  dai moduli e dalla tabella `tenants`: `mezzi_pesanti` (Mezzi pesanti),
  `furgoni` (Furgoni), `imbarcazioni` (Barche / Imbarcazioni), `bus_passeggeri`
  (Bus / Trasporto persone), `macchine_operatrici` (Macchine operatrici /
  Movimento terra), `auto_moto_altro` (Auto / Moto / Altro). Valori fuori
  elenco rispondono 422; una lista vuota toglie tutte le tipologie. La scheda
  Soluzioni del cliente mostra il riepilogo "Mezzi posseduti".
- **Pre-selezione guidata**: nella scheda cliente, scelto il verticale il
  pannello admin pre-spunta i moduli consigliati (per esempio tachigrafo e
  rifornimenti per Trasporti pesanti, video e sicurezza per Bus e passeggeri,
  missioni e rifornimenti per Furgoni e consegne); ogni spunta resta
  modificabile prima di salvare.
- `GET /admin/module-requests` elenca le richieste di tutti i clienti, con
  filtro `status=pending` e `limit`; `POST /admin/module-requests/{id}/decision`
  con `{"status": "approved"}` o `{"status": "rejected"}` chiude la richiesta,
  e l'approvazione attiva subito i moduli richiesti. La decisione finisce in
  `admin_audit` (`module_request_approved` / `module_request_rejected`).
- Una richiesta duplicata viene rifiutata con **409**: lo stesso cliente non puo'
  accodare due volte gli stessi moduli finche' la richiesta e' `pending`, ne'
  richiedere moduli gia' attivi.
- Finche' un modulo resta spento le sue rotte rispondono **403**
  (`require_module_enabled`): per ESG valgono `GET /esg`, `GET /esg/snapshots`,
  `GET /esg/snapshots/{id}`, il relativo export e `POST /devices/{imei}/esg`;
  per Sicurezza `GET/POST /safety/checks`; per Rifornimenti `GET /fuel/report`
  e l'export `fuel`; per Missioni tutte le rotte `/missions`. L'amministratore
  della piattaforma passa sempre. Per un profilo Manager le schede dei moduli
  spenti e le relative voci di menu/dock sono nascoste gia' nel primo HTML e
  la navigazione JS rifiuta l'apertura diretta; non compaiono pannelli di
  modulo non attivo ne' richieste di attivazione.
- Le tabelle `tenant_modules`, `tenant_module_requests` e `tenant_profiles`
  sono nuove e separate: un database esistente le riceve all'avvio senza
  toccare `tenants`, `users`, `vehicles`, `positions` e `alerts`. I moduli
  aggiunti dopo (video, rifornimenti, sicurezza) risultano spenti finche' non
  vengono configurati.

### Missioni, contatori mappa e scheda mezzo

- **Contatori live sui filtri mappa**: i chip Tutti, In movimento, Fermi e
  Allarmi mostrano il conteggio calcolato con la stessa logica di
  `matchesMapFilter`; si aggiornano con dispositivi e allarmi. Su mobile i
  chip restano `flex:0 0 auto` dentro `.mt-filters` con scorrimento interno e
  nessun overflow orizzontale della pagina.
- **Dati operativi nella scheda mezzo**: sotto `.vehicle-grid` compaiono ETA,
  distanza residua e carburante/carico (da `can_fuel_pct` / `can_fuel_liters`).
  ETA e distanza sono calcolate solo lato server quando esiste una missione
  attiva con una prossima tappa e coordinate valide; senza dati o missione
  restano `—`. Non c'e' routing stradale, navigazione turn-by-turn o voce.
- **Missioni e timeline tappe**: tabelle `missions` e `mission_stops` (mezzo,
  tappa, geofence o coordinate, orario previsto, arrivo/partenza, stato). Lo
  stato di ogni tappa (completata / in corso / programmata) nasce dagli
  attraversamenti geofence e dallo storico allarmi; un override manuale
  prevale e si puo' azzerare. La scheda opzionale `tab-missions` e' separata da
  `tab-logistics` e si attiva con il modulo `missioni` (consigliato per
  Furgoni e consegne). Nella scheda mezzo compare solo la riga sintetica
  `Tappa 2/5 · nome · 14:30` con link diretto a Missioni.
- **API**: `GET /missions`, `POST /missions`, `PATCH /missions/{id}`,
  `PATCH /missions/{id}/stops/{stop_id}` (anche `status_override`) e
  `DELETE /missions/{id}`. Le rotte sono protette dal modulo `missioni`
  (l'amministratore passa sempre).

## Verifica offline degli snapshot

Lo snapshot esportato si controlla senza server e senza database:

```bash
curl -s -H "X-Api-Key: <token>" \
  https://api.tuodominio.it/esg/snapshots/3/export > snapshot-3.json

python3 scripts/verify_snapshot.py snapshot-3.json
python3 scripts/verify_snapshot.py snapshot-3.json --public-key chiave-cliente.pem
```

Con `--public-key` (la chiave pubblica consegnata al cliente, tenuta fuori dal
server) si verifica anche l'identita' del firmatario: senza, la firma prova
solo che il file non e' stato modificato. Esito 0 = verificato, 1 = non
verificato.

Chi non ha Python puo' usare la pagina pubblica `/verify`: si trascina il file
esportato (e, se disponibile, la chiave pubblica in formato PEM) e il
controllo avviene nel browser, senza inviare nulla al server. Il file non
lascia la macchina.

## Endpoint

`/` e' la dashboard VisionOS (sedici schede: dashboard, mappa con replay,
flotta, censimento, SOC funzionanti; le altre dichiarano cosa manca, senza dati
inventati). `/controllo` resta la pagina operativa essenziale. `/login` apre la
sessione: cookie `dh_session` HttpOnly, ruoli `admin` / `manager` / `soc` /
`viewer` e isolamento per cliente (tenant). Il cookie si rinnova mentre la
dashboard e' in uso; alla scadenza la pagina riporta al login.

In **produzione** (`ENVIRONMENT=production`) la dashboard non viene mai
servita senza una sessione valida: senza cookie il browser va a `/login`,
anche se il database e' vuoto. Il primo amministratore va creato con
`DEVICEHUB_ADMIN_PASSWORD`. Solo fuori produzione, e finche' non esistono
utenti o chiavi API, vale il **primo avvio** con accesso aperto (`/health`
risponde `"auth": "open"`): serve a installare o provare in locale.

| Metodo | Percorso | Descrizione |
| --- | --- | --- |
| GET | `/health` | stato del servizio (dichiara se l'accesso e' aperto) |
| POST | `/auth/login` | accesso, imposta il cookie di sessione |
| POST | `/auth/logout` | chiude la sessione |
| GET | `/auth/me` | utente corrente e modalita' di accesso |
| GET | `/users` | utenti e clienti (solo amministratore) |
| POST | `/users` | crea utente/cliente con body JSON (solo amministratore) |
| POST | `/auth/password` | cambio password dell'utente collegato |
| POST | `/users/{username}/password` | reset da amministratore (body JSON), obbliga il cambio |
| POST | `/users/{username}/unlock` | sblocca un account bloccato |
| POST | `/users/{username}/active?active=false` | disattiva o riattiva un utente (chiude subito le sessioni) |
| POST | `/users/{username}/update` | modifica ruolo, cliente e nome (body JSON) |
| POST | `/users/{username}/delete` | cancella un utente; non te stesso ne' l'ultimo amministratore |
| GET | `/my/modules` | moduli opzionali del cliente e richieste aperte |
| POST | `/my/modules/request` | richiesta di attivazione, nasce `pending` (body: `modules`, `notes`) |
| GET | `/admin/tenants/{tenant}/modules` | stato dei moduli del cliente (admin) |
| PUT | `/admin/tenants/{tenant}/modules` | moduli, verticale, pacchetto e mezzi con audit (admin; body `{"modules": {...}, "vehicle_types": [...]}`) |
| GET | `/admin/module-requests` | richieste dei clienti, filtro `status` (admin) |
| POST | `/admin/module-requests/{id}/decision` | approva (`approved`, attiva i moduli) o rifiuta (`rejected`) con audit (admin) |
| PATCH | `/devices/{imei}` | modifica targa, modello e nota del mezzo (admin o manager) |
| DELETE | `/devices/{imei}` | elimina il mezzo e i dati collegati (admin o manager) |
| GET | `/updates` | versione installata e canale di rilascio (admin) |
| POST | `/updates/check` | confronta il manifest con la versione installata (admin) |
| POST | `/updates/apply` | scarica, verifica lo SHA-256 e installa il pacchetto; poi riavvia (admin) |
| GET | `/esg?days=30` | km, litri e CO2 stimati nel periodo |
| POST | `/devices/{imei}/esg?fuel_l_per_100km=&co2_kg_per_liter=` | consumo e fattore del singolo mezzo (senza parametri torna ai valori di flotta) |
| POST | `/esg/snapshot?month=YYYY-MM` | congela e sigilla i numeri di un mese (solo admin) |
| GET | `/esg/snapshots` | snapshot disponibili, con impronta |
| GET | `/esg/snapshots/{id}` | report congelato + verifica dell'impronta |
| GET | `/esg/snapshots/{id}/export` | documento autonomo da verificare offline |
| GET | `/audit/admin` | azioni amministrative con autore e momento (solo admin) |
| GET | `/esg/public-key` | chiave pubblica Ed25519 per verificare gli snapshot |
| GET | `/esg/signing-keys` | registro delle chiavi, con stato e snapshot firmati (admin) |
| POST | `/esg/signing-key/rotate` | genera una nuova chiave e archivia la precedente (admin) |
| GET | `/report/{id}` | report mensile congelato, stampabile |
| GET | `/verify` | pagina pubblica: verifica un file esportato nel browser |
| POST | `/esg/snapshots/{id}/send?to=` | invia il report per email con link (admin o manager) |
| POST | `/esg/snapshots/{id}/link?hours=` | crea un link con scadenza, senza account (admin o manager) |
| POST | `/esg/snapshots/{id}/link/revoke` | revoca i link attivi dello snapshot |
| GET | `/esg/snapshots/{id}/links` | link creati, con scadenza e aperture (admin o manager) |
| GET | `/esg/snapshots/{id}/pdf` | PDF del report (sessione) |
| GET | `/r/{token}` | report aperto dal link del cliente |
| GET | `/public/report/{token}` | dati del report per il link con token |
| GET | `/public/report/{token}/pdf` | PDF del report da un link con token |
| GET | `/branding` | nome, colore e logo del report del proprio cliente |
| POST | `/branding` | imposta nome e colore (admin o manager) |
| POST | `/branding/logo` | carica un logo PNG/JPEG fino a 512 KB (FormData `file` o corpo) |
| DELETE | `/branding/logo` | rimuove il logo |
| GET | `/branding/preview.pdf` | anteprima PDF con nome e colore non ancora salvati |
| GET | `/links/blocked` | indirizzi con tentativi falliti sui link (admin) |
| POST | `/links/unblock?ip=` | azzera tentativi e blocco di un indirizzo (admin) |
| GET | `/geofences` | zone del cliente (o globali per l'amministratore), con geometria e fasce orarie |
| POST | `/geofences` | crea cerchio, poligono o linea di confine; `geometry`, `schedule`, `timezone` |
| DELETE | `/geofences/{id}` | elimina una zona |
| GET | `/missions` | missioni del cliente con timeline tappe e stato derivato (modulo `missioni`) |
| POST | `/missions` | crea una missione con mezzo, nome e tappe (geofence o coordinate) |
| PATCH | `/missions/{id}` | aggiorna nome, stato, partenza prevista o note |
| PATCH | `/missions/{id}/stops/{stop_id}` | aggiorna una tappa o imposta `status_override` |
| DELETE | `/missions/{id}` | elimina missione e tappe collegate |
| GET | `/positions/{imei}/history?date=` | percorso del giorno semplificato per il player |
| GET | `/positions/{imei}/history/export?date=&format=gpx\|kml` | scarica il tracciato grezzo del giorno in GPX o KML |
| GET | `/alert-rules` | soglie di velocita' e furto effettive |
| POST | `/alert-rules` | salva soglia e attivazione (`speed`, `theft`) |
| GET | `/work-hours` | lettura delle fasce orarie lavorative del cliente (base dell'accensione fuori orario) |
| POST | `/work-hours` | configura fascia, fuso e attivazione (admin o manager) |
| GET | `/maintenance` | interventi con stato e chilometraggio attuale |
| POST | `/maintenance` | pianifica un intervento (data o km) |
| POST | `/maintenance/{id}/complete` | chiude un intervento |
| GET | `/export/{dataset}` | CSV o XLSX di `devices`, `positions`, `trips`, `maintenance`, `alerts`, `fuel` |
| POST | `/devices/{imei}/privacy?enabled=true\|false` | modalita' privacy GDPR: coordinate oscurate, odometro e CAN conservati |
| GET | `/activity/{imei}` | tragitti e soste delle ultime ore |
| GET | `/fuel/report` | km, litri stimati, costo, minimo e cali del mese |
| GET | `/safety/checks` | controlli di sicurezza con riepilogo |
| POST | `/safety/checks` | registra un controllo; una non conformita' apre `SAFETY` |
| GET | `/notifications` | destinatari email/SMS e stato dei canali (senza credenziali) |
| GET | `/notifications/outbox` | ultime notifiche email/SMS/voce; admin tutto, manager/SOC il proprio cliente |
| POST | `/notifications` | salva i destinatari del cliente |
| POST | `/api/v1/demo/trigger-alarm` | simula un allarme su un mezzo della flotta; attivo solo con `DEMO_MODE=true`, token opzionale |
| POST | `/sms/receipts` | webhook ricevute del gateway (token condiviso) |
| GET | `/sms/receipts` | ultime ricevute SMS (admin) |
| GET | `/devices` | dispositivi visti, con ultima posizione |
| POST | `/devices/{imei}/activate?plate=&model=` | abilita un IMEI |
| POST | `/devices/{imei}/engine_block?block=true` | blocco/sblocco relè su DOUT1 (e DOUT2 con 3 uscite), rifiutato se in movimento o senza fix GPS recente |
| GET | `/devices/{imei}/commands` | audit dei comandi inviati |
| GET | `/commands?limit=` | audit di tutti i mezzi visibili |
| GET | `/alerts?open_only=true` | allarmi SOC (jamming, presa in carico) |
| POST | `/alerts/{id}/ack` | prende in carico un allarme |
| GET | `/positions/{imei}?limit=` | storico posizioni |
| GET | `/provisioning/{imei}?host=&port=&apn=&codec=` | piano di configurazione in JSON |
| GET | `/provisioning/{imei}/sms.txt` | comandi SMS pronti da inviare |

Esempio:

```bash
curl -s "http://127.0.0.1:8010/provisioning/352093086403655/sms.txt?host=gps.example.com&apn=internet.m2m"
```

## Variabili d'ambiente

| Variabile | Default | Note |
| --- | --- | --- |
| `DEVICEHUB_DB` | `devicehub.db` | usare lo stesso file della dashboard per il ponte su `vehicles` |
| `DEVICEHUB_TCP_HOST` / `DEVICEHUB_TCP_PORT` | `0.0.0.0` / `5027` | porta di ascolto dei tracker |
| `DEVICEHUB_API_HOST` / `DEVICEHUB_API_PORT` | `127.0.0.1` / `8010` | con `DEVICEHUB_API_TOKEN` assente resta su loopback |
| `DEVICEHUB_API_TOKEN` | vuoto | se impostato, richiede header `X-Api-Key` |
| `DEVICEHUB_PUBLIC_HOST` / `DEVICEHUB_PUBLIC_PORT` | `127.0.0.1` / `5027` | indirizzo scritto nei comandi di provisioning |
| `DEVICEHUB_APN` | vuoto | APN della SIM M2M |
| `DEVICEHUB_CODEC` | `142` (`0x8E`) | 8 = Codec 8, 142 = Codec 8E |
| `DEVICEHUB_DOUTS` | `2` | uscite digitali del modello (QJIB0 = 2, QKIB0 = 3) |
| `DEVICEHUB_HORN_SECONDS` | `5` | durata dell'impulso del clacson/sirena, su DOUT2 con 2 uscite e su DOUT3 con 3 (1-60 s) |
| `DEVICEHUB_PROFILE` | vuoto | es. `profiles/fmc150.json` |
| `DEVICEHUB_LOG_IO` | `0` | logga gli AVL ID grezzi: serve a mappare i CAN |
| `DEVICEHUB_REJECT_UNKNOWN` | `0` | `1` = rifiuta IMEI non abilitati |
| `DEVICEHUB_ADMIN_PASSWORD` | vuoto | solo primo avvio: crea `admin`; in produzione e' necessario, altrimenti non esiste nessun account |
| `DEVICEHUB_ADMIN_TENANT` | `Default` | cliente dell'amministratore iniziale |
| `DEVICEHUB_SESSION_SECRET` | casuale | firma dei cookie; `scripts/demo.sh` la salva in `.env`, senza la sessione cade a ogni riavvio |
| `DEVICEHUB_SESSION_TTL_HOURS` | `12` | durata della sessione |
| `DEVICEHUB_MAX_LOGIN_ATTEMPTS` | `5` | tentativi falliti prima del blocco |
| `DEVICEHUB_LOCK_MINUTES` | `15` | durata del blocco dell'account |
| `DEVICEHUB_FUEL_L_PER_100KM` | `8.0` | consumo usato dalla stima ESG |
| `DEVICEHUB_CO2_KG_PER_LITER` | `2.65` | fattore di emissione del gasolio |
| `DEVICEHUB_COMPANY` / `APP_NAME` | `CM FleetHUD VisionOS` | nome predefinito; il Branding salvato aggiorna topbar e titolo della scheda |
| `DEVICEHUB_GOOGLE_MAPS_KEY` / `GOOGLE_MAPS_API_KEY` | vuoto | chiave Google Maps JavaScript API (solo browser, con restrizione per referrer); abilita Mappa/Satellite e il layer Traffico. Senza chiave o se Google non risponde, la mappa usa OpenStreetMap in silenzio |
| `DEVICEHUB_CUSTOM_BG_IMAGE` | vuoto | sfondo predefinito del server; ogni cliente puo' impostarne uno proprio in Branding (URL o immagine fino a 1,5 MB) |
| `DEVICEHUB_UPDATE_URL` | vuoto | manifest JSON del canale di rilascio (`http(s)` o `file://`) |
| `DEVICEHUB_UPDATE_DIR` | cartella dell'app | destinazione dei file del pacchetto, per installazioni separate |
| `DEVICEHUB_SIGNING_KEY` | accanto al database | chiave privata Ed25519 per firmare gli snapshot: va salvata nei backup |
| `DEVICEHUB_SMTP_ENABLED` / `SMTP_ENABLED` | host presente | spegne tutti gli invii email se `false` |
| `DEVICEHUB_SMTP_MODE` / `SMTP_MODE` | `live` | `local_preview` usa Mailpit/MailHog; se non raggiungibile il messaggio resta in anteprima nell'outbox |
| `DEVICEHUB_SMTP_HOST` / `SMTP_HOST` | vuoto | server SMTP per report e allarmi: senza host l'invio resta spento |
| `DEVICEHUB_SMTP_PORT` / `SMTP_PORT` | `587` | per Mailpit/MailHog in demo usare `1025` |
| `DEVICEHUB_SMTP_USER` / `SMTP_USER` | vuoto | credenziali della casella: restano nel `.env`, mai nel codice |
| `DEVICEHUB_SMTP_PASSWORD` / `SMTP_PASS` | vuoto | password SMTP; in demo locale può restare vuota |
| `DEVICEHUB_SMTP_STARTTLS` / `SMTP_STARTTLS` | `1` (`0` in `local_preview`) | STARTTLS sulla porta 587; mettere `0` solo su un relay interno |
| `DEVICEHUB_REPORT_FROM` / `SMTP_FROM` | vuoto | mittente del report; accetta `Nome <indirizzo@dominio>` |
| `DEVICEHUB_REPORT_TO` | vuoto | destinatari predefiniti, separati da virgola |
| `DEVICEHUB_PUBLIC_URL` | vuoto | indirizzo pubblico per i link nelle email, es. `https://api.esempio.it` |
| `DEVICEHUB_MONTHLY_AUTO` | `0` | `1` = chiude il mese precedente da sola e invia il report |
| `DEVICEHUB_MONTHLY_HOUR` | `3` | ora UTC del controllo giornaliero di chiusura |
| `DEVICEHUB_MONTHLY_EMAIL` | `1` | invia il report se SMTP e destinatari sono configurati |
| `DEVICEHUB_LINK_HOURS` | `72` | validita dei link con token creati per email o a mano |
| `DEVICEHUB_LINK_MAX_USES` | `25` | aperture massime di un link con token |
| `DEVICEHUB_LINK_ATTEMPT_LIMIT` | `10` | tentativi falliti prima del blocco temporaneo |
| `DEVICEHUB_LINK_BLOCK_MINUTES` | `15` | durata del blocco per indirizzo |
| `DEVICEHUB_REPORT_TIMEZONE` | `Europe/Rome` | fuso del mese civile: i confini di report e report carburante vengono convertiti in UTC |
| `DEVICEHUB_POSITION_RETENTION_DAYS` | `0` | elimina a lotti le posizioni più vecchie di N giorni (`0` = storico completo) |
| `DEVICEHUB_ALERT_RETENTION_DAYS` | `0` | retention separata di allarmi e posizioni SOS (`0` = nessuna scadenza) |
| `DEVICEHUB_PRIVACY_IO_ID` | `0` | ingresso digitale che attiva la modalita' privacy dal tracker (`0` = disabilitato) |
| `DEVICEHUB_LOGIN_IP_ATTEMPT_LIMIT` | `20` | accessi falliti dallo stesso indirizzo prima del blocco del login |
| `DEVICEHUB_LOGIN_IP_BLOCK_MINUTES` | `15` | durata del blocco login per indirizzo |
| `DEVICEHUB_ALERT_TO` / `ALERT_TO` | vuoto | email per geofence, velocita', furto, SOS e manutenzione; in `local_preview` senza destinatari usa il mittente come casella demo |
| `DEVICEHUB_SOS_IO_ID` | `251` | AVL ID del pulsante SOS, da confermare sul dispositivo |
| `DEVICEHUB_FUEL_PRICE_EUR` | `1.75` | prezzo al litro per il report costi |
| `DEVICEHUB_IDLE_L_PER_HOUR` | `2.0` | litri al minimo per ora |
| `DEVICEHUB_FUEL_THEFT_LITERS` | `15` | calo di carburante che apre un allarme |
| `DEVICEHUB_UNPLUG_ENABLED` | `1` | rileva il taglio dell'alimentazione esterna (AVL 66) |
| `DEVICEHUB_UNPLUG_MIN_VOLTAGE` | `8.0` | tensione esterna sotto la quale apre `UNPLUG` |
| `DEVICEHUB_UNPLUG_DROP_VOLTAGE` | `3.0` | calo minimo rispetto al record precedente |
| `DEVICEHUB_SMS_ENABLED` / `SMS_ENABLED` | URL presente o modalità simulata | abilita il canale SMS |
| `DEVICEHUB_SMS_MODE` / `SMS_MODE` | `live` | `simulated` registra nell'outbox senza chiamare il gateway |
| `DEVICEHUB_SMS_PROVIDER` / `SMS_PROVIDER` | vuoto | etichetta del fornitore mostrata nell'outbox (`twilio`, `infobip`, ...) |
| `DEVICEHUB_SMS_URL` / `SMS_URL` | vuoto | gateway HTTP che accetta `POST` JSON `{to, text}`; serve in modalità `live` |
| `DEVICEHUB_SMS_TOKEN` / `SMS_TOKEN` | vuoto | bearer token per il gateway |
| `DEVICEHUB_SMS_TO` / `SMS_TO` | vuoto | numeri separati da virgola |
| `DEVICEHUB_SMS_FROM` / `SMS_FROM` / `SMS_SENDER_ID` | vuoto | mittente opzionale |
| `DEVICEHUB_SMS_TEMPLATE_CRITICAL` / `SMS_TEMPLATE_CRITICAL` | template integrato | supporta `{{app_name}}`, `{{plate}}`, `{{alarm_type}}`, `{{time}}`, `{{maps_link}}` |
| `DEVICEHUB_SMS_RETRIES` / `SMS_RETRIES` | `2` | tentativi aggiuntivi sugli errori di rete o 5xx |
| `DEVICEHUB_SMS_RECEIPT_TOKEN` / `SMS_RECEIPT_TOKEN` | vuoto | token per il webhook delle ricevute |
| `DEVICEHUB_VOICE_ENABLED` / `VOICE_ENABLED` | `0` | abilita il canale vocale per le emergenze massime |
| `DEVICEHUB_VOICE_MODE` / `VOICE_MODE` | `simulated` | `simulated` registra la chiamata nell'outbox; il provider live non è incluso |
| `DEVICEHUB_VOICE_PROVIDER` / `VOICE_PROVIDER` | vuoto | etichetta del provider (`twilio_voice`, ...) |
| `DEVICEHUB_VOICE_CALLER_ID` / `VOICE_CALLER_ID` | vuoto | numero chiamante previsto dal provider |
| `DEVICEHUB_VOICE_LANGUAGE` / `VOICE_LANGUAGE` | `it-IT` | lingua del messaggio TTS |
| `DEVICEHUB_VOICE_TTS_TEMPLATE` / `VOICE_TTS_TEMPLATE` | template integrato | stessi segnaposto del template SMS |
| `ENVIRONMENT` | `production` | ambiente dichiarato in `/health` |
| `DEMO_MODE` | `false` (vero se `ENVIRONMENT=demo`) | in demo consente il sink SMS/voce senza destinatari reali |
| `DEVICEHUB_DEMO_TRIGGER_TOKEN` / `DEMO_TRIGGER_TOKEN` | vuoto | se impostato, il trigger demo richiede `X-Demo-Token` |
| `DEVICEHUB_ALERT_COOLDOWN_MINUTES` | `10` | intervallo minimo tra due messaggi dello stesso allarme |
| `DEVICEHUB_DRIVER_IO_ID` | `0` | IO del badge iButton/RFID (0 = disattivo) |
| `DEVICEHUB_HARSH_ACCEL_KMH_S` | `8` | soglia accelerazione brusca in km/h al secondo |
| `DEVICEHUB_HARSH_BRAKE_KMH_S` | `10` | soglia frenata brusca in km/h al secondo |
| `DEVICEHUB_WEBHOOK_URL` | vuoto | destinatario degli eventi in uscita |
| `DEVICEHUB_WEBHOOK_SECRET` | vuoto | segreto HMAC per la firma dei webhook |
| `DEVICEHUB_WEBHOOK_RETRIES` | `2` | tentativi aggiuntivi sui webhook 5xx/rete |

### Configurazione demo dei canali

Il file `.env` nella directory di avvio viene caricato automaticamente, senza
sovrascrivere le variabili già presenti nella shell. I test lo ignorano per
restare isolati; per disattivarlo esplicitamente usare
`DEVICEHUB_SKIP_DOTENV=1`. In demo:

```dotenv
APP_NAME="Fleet & Security Platform"
ENVIRONMENT=demo
DEMO_MODE=true
DEMO_TRIGGER_TOKEN="sostituire-con-un-token-casuale"

SMTP_ENABLED=true
SMTP_MODE=local_preview
SMTP_HOST=127.0.0.1
SMTP_PORT=1025
SMTP_FROM="Fleet Alert Center <alert@localhost>"

SMS_ENABLED=true
SMS_MODE=simulated
SMS_PROVIDER=twilio
SMS_SENDER_ID=AlertCenter

VOICE_ENABLED=true
VOICE_MODE=simulated
VOICE_PROVIDER=twilio_voice
VOICE_CALLER_ID="+390000000000"
VOICE_LANGUAGE=it-IT
```

Non inserire token o password reali nel repository: `.env` è già ignorato da
Git. Con `SMTP_MODE=local_preview` il servizio prova il server su
`SMTP_HOST:SMTP_PORT` (Mailpit/MailHog); se non è in ascolto, il messaggio
resta come `preview` nell'outbox e viene comunque mostrato nel SOC. In
`SMS_MODE=simulated` e `VOICE_MODE=simulated` non parte nessun traffico
esterno: la notifica viene registrata nell'outbox. Il provider vocale live non
è incluso: per una chiamata reale serve un adattatore al fornitore.

Per far partire la demo con il file `.env`:

```bash
./scripts/demo.sh
```

### Simulazione allarme commerciale

Con la demo attiva, lo script invia un evento all'endpoint senza sessione:

```bash
./scripts/trigger_demo_alarm.sh
# targa o evento diversi:
VEHICLE_PLATE=DEMO-02 ALARM_TYPE=JAMMING ./scripts/trigger_demo_alarm.sh
```

Lo script legge `DEMO_TRIGGER_TOKEN` dal `.env` (o dall'ambiente) e, se presente,
lo invia come header `X-Demo-Token`. Script ed esempio leggono
`DEVICEHUB_API_PORT`, la stessa porta del server (3000 nella demo, 8010
dell'installazione). Per una chiamata manuale:

```bash
set -a; . ./.env; set +a
curl -sS -X POST "http://127.0.0.1:${DEVICEHUB_API_PORT:-3000}/api/v1/demo/trigger-alarm" \
  -H "Content-Type: application/json" \
  -H "X-Demo-Token: $DEMO_TRIGGER_TOKEN" \
  -d '{"plate":"DEMO-01","alarm_type":"SOS_PANIC_BUTTON","channels":["email","sms","voice_tts"]}'
```

Per ruotare il token basta modificare `DEMO_TRIGGER_TOKEN` nel `.env` e
riavviare il servizio: non viene scritto nei log né restituito dalle API.

`POST /api/v1/demo/trigger-alarm` accetta `plate`, `alarm_type`, `severity`,
`lat`, `lng`, `speed_kmh` e `channels` (`email`, `sms`, `voice_tts`). Crea un
allarme, lo mostra nel SOC e alimenta l'outbox. L'endpoint risponde `404` fuori
da `DEMO_MODE=true`, `401` se il token è configurato e non coincide, e non crea
mezzi o posizioni: la targa deve esistere nella flotta demo. Il token è
facoltativo, ma consigliato se la demo è raggiungibile da altri: senza token
l'endpoint resta aperto a chiunque conosca l'URL. Non va esposto in produzione.

## Struttura

```
devicehub/teltonika.py     Codec 8 / 8E: parser, encoder, CRC-16
devicehub/profiles.py      AVL ID -> campi di dominio, per modello
devicehub/store.py         SQLite (tenants, users, devices, positions, alerts) + ponte su vehicles
devicehub/ingest.py        server TCP asyncio (handshake IMEI, ACK, allarmi)
devicehub/notifications.py composizione email/SMS/voce e outbox dei canali
devicehub/api.py           API HTTP: dispositivi, comandi, SOC, accesso, trigger demo
devicehub/updates.py       verifica e installa i rilasci (manifest + SHA-256)
devicehub/version.py       versione corrente della piattaforma
devicehub/auth.py          password PBKDF2 e cookie di sessione firmati
devicehub/dashboard.py     dashboard VisionOS
devicehub/web.py           pagina di controllo e pagina di accesso
devicehub/codec12.py       comandi in discesa (blocco relè) e risposte
devicehub/provisioning.py  comandi SMS di configurazione
devicehub/simulator.py     device simulato per i test
scripts/load_test.py       generatore di carico per l'ingestione
scripts/verify_snapshot.py verifica offline di uno snapshot esportato
profiles/fmc150.json       profilo FMC150 con ID verificati sul wiki
```

## Aggiornamenti

La scheda **Sistema** (solo amministratore) mostra la versione installata e il
canale di rilascio. `Verifica aggiornamenti` legge il manifest configurato in
`DEVICEHUB_UPDATE_URL`:

```json
{
  "version": "1.7.2",
  "notes": "Fluidita e reattivita: query batch flotta, refresh parallelo senza duplicati, cache di allarmi/zone, marker e mappa Google incrementali, branding aggiornato dalla risposta.",
  "url": "https://github.com/mastrangiolicristian-source/DeviceHub/releases/download/v1.7.2/devicehub-release.zip",
  "sha256": "<64 caratteri esadecimali>",
  "published_at": "2026-12-16"
}
```

`./scripts/build-release.sh` genera in `dist/` sia `devicehub-release.zip`
(con la cartella `devicehub/` aggiornata e i file di supporto, senza `.env`
ne' file di sistema) sia `manifest.json` con versione, URL, SHA-256 e note di
rilascio. L'URL predefinito punta all'asset della Release GitHub della
versione corrente (`releases/download/v<versione>/devicehub-release.zip`) e si
puo' cambiare con `RELEASE_PACKAGE_URL`.

Il workflow `.github/workflows/release.yml` parte quando viene pubblicata una
Release GitHub (o manualmente con `workflow_dispatch`): esegue i test completi,
verifica che il tag corrisponda a `devicehub/version.py`, genera il pacchetto
con `RELEASE_PACKAGE_URL` puntato alla Release e carica automaticamente
`devicehub-release.zip`, `devicehub-release.zip.sha256` e `manifest.json`
tra gli asset della Release.

`Aggiorna piattaforma` scarica il pacchetto, rifiuta checksum non corrispondenti
e percorsi non sicuri e compila in memoria i file Python del pacchetto: un file
non valido viene rifiutato prima di toccare l'installazione. Poi salva in
`updates/backups/<versione>-<data>/` i file che sta per sostituire, copia i nuovi
nella cartella dell'app (`.env`, database, `.git`, `updates/`, `artifacts/` e
`dist/` non vengono toccati) e riavvia il servizio. Il pacchetto deve contenere
la cartella `devicehub/`; per le demo offline il manifest e lo zip possono stare
su `file://`.

Se la copia fallisce a metà, i file precedenti vengono ripristinati
automaticamente, quelli nuovi rimossi e l'API risponde 400 senza riavviare: la
piattaforma resta alla versione in uso. Restano gli ultimi 5 backup, utilizzabili
per un ripristino manuale.

## Test

```bash
python3 -m pytest -q
```

I test usano i pacchetti di esempio pubblicati sul wiki Teltonika (Codec 8,
Codec 8E, multi-record) oltre a un end-to-end TCP con il simulatore.

## Capacità misurata (ingestione)

Misura con `scripts/load_test.py` su questa macchina di sviluppo (una vCPU
condivisa, SQLite in WAL, un solo processo Python, nessun TLS):

| Device connessi | Record/s | Latenza ACK p95 | CPU del servizio |
| --- | --- | --- | --- |
| 100 | ~97 | 54 ms | 13% |
| 300 | ~279 | 110 ms | 30% |
| 600 | ~536 | 274 ms | 58% |
| 300, 2 record per pacchetto | ~564 | 161 ms | 34% |

Ogni connessione apre il database in WAL con `synchronous=NORMAL` e un
`busy_timeout` di 30 secondi: una scrittura che trova il lock dell'ingestione o
di una richiesta HTTP attende invece di fallire con `database is locked`.

Nessun errore e nessun record perso: 12 831 posizioni scritte nelle quattro
prove. Una flotta reale di 10-50 mezzi con un record ogni 30 s sta sotto i
2 record/s, quindi una singola istanza ha un margine di due ordini di
grandezza. Il limite pratico arriva prima dalla latenza (a 600 connessioni il
p95 supera i 250 ms) che dal throughput. Misurare sul proprio VPS prima di
dimensionare: CPU e disco disponibili contano piu' del numero di device.

```bash
python3 scripts/load_test.py --port 5027 --devices 300 --records 1 --interval 1 --duration 10
```

## Stato e limiti noti

- Fatto: ingestione e dashboard nello stesso servizio, blocco motore con
  guardia (rifiuto se velocità > 1 km/h o ultimo fix GPS più vecchio di 2
  minuti) e audit con operatore, login a
  sessione, isolamento per cliente, allarmi jamming con presa in carico,
  cambio e reset password con blocco dopo N tentativi, stima ESG dal CAN.
- La testata mostra data e ora correnti (`GG/MM/AAAA - HH:MM:SS`) con un
  solo pallino di stato accanto: verde a refresh riuscito, ambra se i dati
  hanno piu' di 90 secondi, rosso se la lettura della flotta fallisce. Il
  dettaglio testuale (`Sincronizzato · HH:MM:SS`, `Ultimo aggiornamento`,
  `Tentativo non riuscito`) resta nel tooltip e nell'etichetta accessibile,
  per una topbar minimale. Orario e stato si aggiornano ogni secondo senza
  chiamate aggiuntive al server.
- Manca: fascicolo documentale, video, logistica/rifornimenti, tachigrafo,
  chat autisti, routing per tablet. Le missioni con timeline tappe sono nella
  scheda opzionale Missioni. Lo stile di guida (frenate/accelerazioni, punteggio,
  badge iButton) e' attivo. Le schede dichiarano il requisito
  invece di mostrare zeri. La verifica funzione per funzione e' in
  [docs/copertura-funzioni.md](docs/copertura-funzioni.md).
- L'ESG e' un indicatore, non un report certificato: la distanza e' misurata
  (odometro CAN), il consumo e' un'assunzione dichiarata
  (`DEVICEHUB_FUEL_L_PER_100KM`) e il fattore di emissione e' configurabile
  (`DEVICEHUB_CO2_KG_PER_LITER`). I valori di flotta si possono sovrascrivere
  per singolo mezzo: la scheda mostra se il dato e' "proprio" o "flotta".
- Gli snapshot mensili sono **firmati Ed25519**: la chiave privata resta sul
  server (`DEVICEHUB_SIGNING_KEY`), la pubblica si esporta per la verifica
  indipendente. La firma prova che il contenuto non e' cambiato dopo la
  chiusura; non dimostra che i dati ricevuti dal GPS fossero corretti.
- La chiave si puo' **ruotare** (`POST /esg/signing-key/rotate`): la privata
  precedente viene archiviata accanto alla nuova, e ogni snapshot conserva la
  chiave pubblica che lo ha firmato, quindi i report gia' chiusi restano
  verificabili. Consegnare al cliente la chiave pubblica usata, o l'impronta,
  per il controllo indipendente.
- L'invio del report per email usa **SMTP** (la casella che il cliente ha gia',
  nessun fornitore aggiuntivo) e resta spento finche' non sono impostati
  `DEVICEHUB_SMTP_HOST`, `DEVICEHUB_REPORT_FROM` e un destinatario: senza
  configurazione l'endpoint risponde 503 invece di simulare un invio.
- Con `DEVICEHUB_MONTHLY_AUTO=1` il servizio chiude da solo il mese precedente
  all'avvio e ogni giorno all'ora indicata: se lo snapshot esiste gia' non lo
  ricrea e non invia un secondo messaggio.
- **Taglio alimentazione**: il calo o la scomparsa della tensione esterna
  (AVL 66) con batteria interna ancora presente apre `UNPLUG`; soglie e
  attivazione sono configurabili con `DEVICEHUB_UNPLUG_*`.
- I link con token (`/r/{token}`) aprono un singolo report senza account, con
  scadenza e revoca. Nel database resta solo l'impronta SHA-256 del token:
  chi ha un backup non ottiene link utilizzabili. Il pannello "Link dei report"
  mostra stato e numero di aperture, e revoca un singolo link.
- Il report si scarica anche in **PDF** (`/esg/snapshots/{id}/pdf` o dal link
  con token) e viene allegato all'email: il cliente conserva il documento
  anche dopo la scadenza del link. Il PDF contiene totali, dettaglio per
  mezzo, grafico giornaliero e dati di verifica della firma.
- Su smartphone il report resta a portata di pollice: la scheda ESG apre con
  la barra "Ultimo report" (Apri report / Scarica PDF) e le righe snapshot
  diventano schede con pulsanti da 40 px, cosi' ogni mese chiuso si consulta
  o si scarica senza scorrere la tabella in orizzontale.
- Nome, colore e logo del PDF sono **branding per cliente** (`tenant_branding`):
  il logo e' PNG o JPEG fino a 512 KB, salvato nel database. Il cliente senza
  branding usa il nome aziendale e il colore predefinito. Nome e logo salvati
  aggiornano subito anche l'intestazione della topbar e il titolo della scheda
  del browser (`GET /branding/logo` serve il logo privato, senza cache).
- Lo **sfondo** e' anch'esso per cliente, con tre stati espliciti
  (`tenant_branding.bg_mode`): `default` eredita `DEVICEHUB_CUSTOM_BG_IMAGE`,
  `custom` usa l'URL o l'immagine PNG/JPEG/WebP fino a 1,5 MB caricata dalla
  scheda Branding, `none` lascia il tema pulito e blocca il predefinito del
  server senza cancellare niente: il pulsante "Riattiva sfondo" rimette quello
  salvato senza un nuovo caricamento. L'ultimo salvataggio fra URL e file vince
  e sostituisce l'altro. L'immagine caricata e' servita da `/bg/...` solo con
  modalita' `custom` (404 con `none` o `default`), con `Cache-Control:
  private, max-age=0, must-revalidate` perche' nessun proxy conservi l'asset;
  l'`ETag` sul contenuto evita di ritrasmettere l'immagine a ogni refresh.
  La firma dell'URL dipende dal contenuto, quindi cambiare modalita' non
  invalida la cache del browser. Viene
  reso dal server nel `<body>` di dashboard, report e verifica del cliente,
  con un velo del tema che tiene il contrasto dei testi sopra 4.5:1 su
  qualunque foto.
- I link hanno un **limite di aperture** (`DEVICEHUB_LINK_MAX_USES`, 25 per
  impostazione) e un **blocco temporaneo** per indirizzo dopo troppi tentativi
  falliti (`DEVICEHUB_LINK_ATTEMPT_LIMIT` in `DEVICEHUB_LINK_BLOCK_MINUTES`).
  L'amministratore vede gli indirizzi bloccati nella scheda Utenti e li
  sblocca subito (`GET /links/blocked`, `POST /links/unblock`).
- La scheda Branding ha **Anteprima PDF**: apre il report con nome e colore
  scritti nei campi senza salvarli, cosi' si controlla il risultato prima di
  applicarlo a tutti i report del cliente.
- Nella scheda SOC i filtri rapidi Tutti/Critici/SOS/Jamming/Fuori orario
  contano gli allarmi gia' in memoria (`loadAlerts` resta l'unica chiamata) e
  isolano subito le emergenze; su schermo stretto ogni allarme diventa una
  scheda con etichette, badge di gravita' compatto e "Prendi in carico" a
  piena larghezza.
- Le **zone geografiche** generano allarmi di ingresso e uscita nella scheda
  SOC. Le regole di notifica coprono velocita' e furto (movimento con
  accensione spenta); sono per cliente, con valori globali di riserva. Gli
  allarmi possono partire via email e SMS verso i destinatari del cliente
  (scheda Branding) e restano in dashboard finche' non vengono presi in carico;
  un intervallo minimo per mezzo, allarme e canale evita le raffiche.
- **Accensione fuori orario** (`IGNITION_OUT_OF_HOURS`, priorita' HIGH): la
  fascia lavorativa del cliente (`GET/POST /work-hours`, pannello Regole della
  scheda SOC) definisce giorni, orari e fuso con la stessa logica dei geofence.
  La transizione del motore da spento ad acceso (ignition `0 -> 1`) fuori fascia
  apre l'allarme, con deduplicazione attiva: resta un solo allarme aperto per
  mezzo finche' non viene preso in carico, quindi nessuna raffica di eventi.
  Senza configurazione la regola resta spenta; un cliente senza fascia propria
  eredita quella globale. Con la modalita' privacy attiva la regola non viene
  valutata, come velocita', furto e calo carburante: nessun allarme finche' il
  mezzo resta in privacy.
- Le righe del **SOC** mostrano Street View come fallback sicuro sull'ultima
  posizione nota del veicolo: la posizione dell'allarme vale per l'SOS, per gli
  altri tipi si usa quella del mezzo. In modalita' privacy GDPR il
  mascheramento e' automatico (coordinate NULL anche se l'ultima registrazione
  precede il cambio) e la riga dice "posizione oscurata (privacy)", senza
  generare link rotti.
- L'email in `local_preview` e' una consegna registrata come l'SMS simulato:
  entra nell'outbox, marca l'invio e rispetta il timer di cooldown
  `DEVICEHUB_ALERT_COOLDOWN_MINUTES` (default 10 minuti) senza accumulare lo
  stesso allarme a ogni record.
- La scheda **Manutenzione** pianifica interventi con scadenza a data o a
  chilometraggio, mostra lo stato (pianificato, scaduto, completato) e conserva
  chi ha chiuso l'intervento. Un controllo periodico apre `MAINTENANCE_DUE`
  per gli interventi scaduti; il promemoria email parte se `DEVICEHUB_ALERT_TO`
  e SMTP sono configurati.
- **Export CSV e XLSX** per flotta, posizioni, tragitti, manutenzione, allarmi
  e carburante (`GET /export/{dataset}?format=csv|xlsx`), con isolamento per
  cliente. Il CSV usa il punto e virgola e la codifica UTF-8 con BOM, per
  aprirsi in Excel con gli accenti corretti. `trips` accetta `hours` e
  restituisce inizio, fine, durata, km, velocita' massima e coordinate di
  partenza/arrivo; la dashboard lo scarica dalla scheda Mappa.
- **Modalita' privacy (GDPR)**: si attiva dal portale o da un ingresso DIN del
  tracker (`DEVICEHUB_PRIVACY_IO_ID`). Le posizioni continuano a registrare
  odometro e dati CAN, ma `latitude` e `longitude` restano NULL; geofence,
  velocita', furto e carburante non vengono valutati. Il pulsante SOS fa
  eccezione: la posizione finisce nel record dell'allarme, con la sua
  retention (`DEVICEHUB_ALERT_RETENTION_DAYS`).
- La scheda Mappa mostra **tragitti e soste** delle ultime ore (soglia 3 km/h,
  soste da 5 minuti) e ogni mezzo ha i link a Google Maps e Street View. In
  basso una barra compatta riassume il mezzo selezionato (freccia di direzione,
  velocita' e soglia della regola "velocita oltre", non un limite stradale)
  con ricerca e filtri rapidi Tutti/In movimento/Fermi/Allarmi; su schermo
  stretto i dettagli del mezzo si aprono dalla stessa barra.
- **Costi e carburante**: km da odometro, litri stimati (consumo del mezzo o di
  flotta, ore di minimo), costo al prezzo configurato e cali di carburante a
  motore spento come possibile furto (`FUEL_THEFT`). E' una stima dichiarata.
- **SOS**: il pulsante del dispositivo (AVL ID configurabile) apre un allarme
  critico con la posizione. Gli allarmi possono essere inviati via email con
  `DEVICEHUB_ALERT_TO` e via SMS con `DEVICEHUB_SMS_URL`; senza canali restano
  solo in dashboard. I destinatari per cliente si impostano in Branding; i
  valori globali fanno da riserva. Gli invii SMS ritentano sugli errori di
  rete/5xx e le ricevute del gateway si raccolgono su `POST /sms/receipts`.
  L'intervallo anti-raffica parte solo dopo un invio riuscito: un errore non
  blocca il tentativo successivo. Nella preview in iframe il cookie di sessione
  diventa `SameSite=None; Secure`, altrimenti il browser non lo rimanda.
- **Sicurezza sul lavoro**: controlli registrati per mezzo (cinture, carico,
  documenti, dispositivi di protezione), riepilogo conformi/non conformi e
  allarme `SAFETY` per ogni non conformita. E' una registrazione operatore, non
  una lettura automatica del mezzo.
- **Mappa Google unica**: con `DEVICEHUB_GOOGLE_MAPS_KEY` la scheda Mappa usa
  la Google Maps JavaScript API sotto lo stesso layer operativo di marker,
  tracce e disegno geofence. Il selettore Mappa/Satellite e il toggle Traffico
  (`google.maps.TrafficLayer`) sono nella barra comandi; il pannello mezzo ha
  Street View e **Naviga con Waze** con le ultime coordinate valide. Senza
  chiave, o se Google non risponde, la base passa a OpenStreetMap senza banner
  né area scura. La chiave e' una chiave browser: va limitata per referrer nel
  progetto Google Cloud.
- La **manutenzione ricorrente** pianifica il prossimo intervento alla chiusura
  (ogni N km o N mesi) e un controllo periodico apre `MAINTENANCE_DUE` per gli
  interventi scaduti, con riepilogo email se configurato.
- I parametri ESG per mezzo hanno una **storia con decorrenza**
  (`vehicle_esg_params`): un cambio vale da quel momento in avanti, quindi un
  report di un mese chiuso non cambia se a giugno correggi un consumo. Per i
  giorni precedenti alla prima decorrenza valgono i valori di flotta.
- Il profilo FMC150 mappa gli ID verificati (carburante in litri e percentuale,
  temperatura, ore, km). L'ID CAN dei giri motore va confermato sul veicolo con
  `DEVICEHUB_LOG_IO=1`.
- Il vecchio `run_fleet_test.py` non e' stato importato: la dashboard e' stata
  ricostruita nel servizio nuovo, quindi l'import non serve piu' per andare
  avanti.
