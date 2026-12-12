# FMC150 — acquisto, cablaggio e collaudo

Riferimento per configurare il dispositivo scelto: **Teltonika FMC150**
(4G Cat 1, GNSS, Bluetooth LE, processore CAN integrato, 10–30 V DC).

Fonti: datasheet FMC150, quick manual (pinout) e wiki FMC150 AVL ID list.

## 1. Cosa comprare

| Voce | Perché | Note |
| --- | --- | --- |
| FMC150 **QJIB0** | 2 uscite digitali: blocco su DOUT1, sirena su DOUT2 | modello europeo predefinito (`DEVICEHUB_DOUTS=2`) |
| FMC150 **QKIB0** | 3 uscite digitali: 2 relè + sirena su DOUT3 | richiede `DEVICEHUB_DOUTS=3` |
| 2 × relè auto 12/24 V con zoccolo | 1 relè di blocco motore, 1 relè per la sirena | contatti adatti alla corrente del circuito interrotto |
| 2 × diodo 1N4007 | protezione del DOUT dalla extracorrente del relè | catodo verso +12 V, in parallelo alla bobina |
| 1 × sirena/buzzer 12 V | avviso locale anti-jammer | pilotata via relè, non diretta sul DOUT |
| Micro-SIM M2M dati | connettività del tracker | APN noto, traffico incluso, meglio se con IP statico non necessario |
| Portafusibili + fusibili | protezione linea | alimentazione e circuiti relè |
| Alimentatore 12 V da banco | configurazione e prova in laboratorio | 1–2 A sono sufficienti senza relè |
| Cavo micro-USB | configurazione con Configurator | più comodo del Bluetooth in laboratorio |

Non serve comprare LV-CAN200/ALL-CAN300: **FMC150 ha il CAN integrato**. Per
i veicoli pesanti valutare comunque la lista di compatibilità del programma
CAN prima dell'ordine.

Opzionali utili: iButton per l'identificazione autista (scenario Immobilizer),
sensore LLS analogico se il veicolo non espone il livello carburante su CAN.

## 2. Pinout (connettore 2×6) e cablaggio

Sulla FMC150-**QJIB0** le uscite digitali sono due: si usa il cablaggio
`DEVICEHUB_DOUTS=2`.

| Pin | Nome | Uso |
| --- | --- | --- |
| 1 | VCC 10–30 V | positivo permanente, fusibile |
| 2 | DIN3 / AIN2 | ingresso configurabile |
| 3 | DIN2-N / AIN1 | ingresso con ground sense |
| 4 | DIN1 | **quadro/ignizione** |
| 5 | CAN2L | CAN secondaria |
| 6 | CAN1L | **CAN primaria (low)** |
| 7 | GND | massa |
| 8 | DOUT1 | **relè di blocco motore** (open collector, verso massa) |
| 9 | DOUT2 | **sirena o avvisatore acustico** tramite relè (open collector, verso massa) |
| 10 | 1-WIRE DATA | iButton / sensori temperatura |
| 11 | CAN2H | CAN secondaria |
| 12 | CAN1H | **CAN primaria (high)** |

Uso delle due uscite:

| Uscita | Pin | Carico | Comando Codec 12 |
| --- | --- | --- | --- |
| DOUT1 | 8 | relè di blocco motore | `setdigout 1?` (ON) / `setdigout 0?` (OFF) |
| DOUT2 | 9 | relè della sirena, che alimenta la sirena | `setdigout ?1` (ON) / `setdigout ?0` (OFF) |

Con `DEVICEHUB_DOUTS=2` la piattaforma non manda mai `DOUT3`: i comandi
lasciano invariata l'uscita che non li riguarda (`?`).

## 3. Cablaggio relè (1 blocco motore + 1 sirena)

```
        +12V (fusibile)
           │
           ├─────────── bobina relè blocco ─────── DOUT1 (pin 8)
           │                 │
           │              1N4007 (catodo a +12V)
           │
           └─────────── bobina relè sirena ─────── DOUT2 (pin 9)
                             │
                          1N4007
```

Il DOUT è un open drain (open collector): **chiude verso massa**, non fornisce
+12 V. La bobina va quindi tra positivo (fusibilato) e DOUT. Corrente massima
raccomandata 0,5 A per uscita: qualsiasi carico reale passa da relè.

- **DOUT1 → relè di blocco motore.** Contatto del relè in serie al circuito da
  interrompere, in ordine di preferenza:
  1. **consenso all'avviamento** (filo del solenoidino dello starter): blocca
     l'avviamento ma non spegne un motore già in moto;
  2. **alimentazione della pompa carburante** o elettrovalvola: più invasivo,
     spegne il motore anche in marcia — da usare solo con la logica di
     sicurezza del punto 5.
- **DOUT2 → relè della sirena.** La sirena 12 V non va mai collegata diretta
  al DOUT: **interporre un relè** che protegge l'uscita open drain dalla
  extracorrente della sirena. Contatto del relè tra positivo fusibilato e
  sirena.
- Ogni bobina ha il suo diodo 1N4007 in parallelo, catodo verso +12 V.
- Un solo relè di blocco: non c'è un secondo relè di blocco. Se il relè non
  scatta, il blocco è assente e va segnalato alla piattaforma.

## 4. Sirena anti-jammer

- Sirena 12 V pilotata da **DOUT2** sulla QJIB0 (2 uscite) o da **DOUT3** sulla
  QKIB0 (3 uscite), tramite relè. Sulla QJIB0 il blocco motore resta su DOUT1.
- In Configurator abilitare lo scenario **Jamming detection** con azione sulla
  stessa uscita: il device rileva la perdita anomala di segnale GNSS/GSM e
  attiva l'uscita.
- Verità da mettere in chiaro con il cliente: durante il jamming il tracker
  **non ha rete**, quindi l'allarme arriva alla piattaforma quando la
  connettività torna (i record restano in memoria: 128 MB, ~422 000 posizioni).
  La sirena è deterrente locale, non notifica in tempo reale.
- Evento disponibile anche come AVL ID **249** (jamming start/stop): la
  piattaforma lo riceve e apre l'alert.

## 5. Regole di sicurezza sul blocco motore

1. **Mai bloccare con veicolo in movimento.** Il blocco va attivato solo con
   velocità 0 e quadro spento; la piattaforma deve rifiutare il comando se
   l'ultima posizione ha `speed > 0`.
2. Preferire lo **scenario Immobilizer del device** (blocco automatico quando
   l'iButton autorizzato non è presente) al comando remoto: agisce in locale,
   anche senza rete.
3. Prevedere sempre un **ripristino manuale** (interruttore nascosto o
   sequenza autorizzata), altrimenti un guasto di rete lascia il mezzo fermo.
4. Installazione da elettrauto qualificato, con documentazione fotografica:
   serve per validare l'antifurto presso l'assicurazione.
5. Attenzione alle normative del veicolo (impianto frenante, ADAS): non
   interrompere linee diverse da avviamento e pompa carburante.

## 6. Configurazione del dispositivo

La piattaforma genera i comandi SMS (endpoint `/provisioning/{imei}/sms.txt`):

```
setparam 2001:<APN>
setparam 2004:<host>
setparam 2005:5027
setparam 2006:0          # TCP
setparam 113:1           # Codec 8 Extended
```

Poi, da Configurator (USB o Bluetooth):

1. selezionare il **programma CAN** del veicolo (marca/modello/anno);
2. in **CAN → Send data to server** abilitare gli elementi da ricevere:
   **84** carburante (L, ×0,1), **89** carburante (%), **87** km totali,
   **115** temperatura motore (×0,1), **102** ore motore (minuti);
3. verificare che DIN1 sia configurato come **ignizione**;
4. salvare e riavviare il device.

Senza il passo 2 il tracker invia solo posizione e IO elettrici: il
carburante non compare anche se il CAN è collegato.

## 7. Collaudo in 7 passi

```bash
# 1. server con log degli IO grezzi
DEVICEHUB_DB=./devicehub.db DEVICEHUB_LOG_IO=1 \
DEVICEHUB_PROFILE=profiles/fmc150.json python3 -m devicehub

# 2. verifica catena senza hardware
python3 -m devicehub.simulator --packets 3

# 3. stato dispositivi
curl -s http://127.0.0.1:8010/devices
```

4. Alimentare il tracker con l'alimentatore da banco, inserire la SIM,
   inviare gli SMS di configurazione e attendere la connessione al server.
5. Controllare nei log gli AVL ID ricevuti: devono comparire 84/89/87/115/102
   solo con CAN collegato e programma veicolo corretto. Se il carburante non
   arriva, il problema è nel programma CAN o nel passo 6.2, non nel decoder.
6. Provare le due uscite a banco (senza veicolo):
   - comando di blocco → scatta **solo il relè su DOUT1** (pin 8), la sirena
     resta spenta;
   - comando di sblocco → il relè su DOUT1 torna a riposo;
   - comando sirena → scatta il **relè su DOUT2** (pin 9) e la sirena suona;
   - scenario Jamming → il device attiva DOUT2 e la sirena suona;
   - con `DEVICEHUB_DOUTS=2` nessun comando deve agire su DOUT3: il modello
     QJIB0 non ha quella uscita.
7. Sul veicolo, con quadro spento e mezzo fermo, ripetere blocco e sblocco e
   verificare che si apra e chiuda **solo il relè di blocco su DOUT1**, mai la
   sirena.

## 8. Blocco motore remoto (implementato)

Il comando passa sulla connessione TCP già aperta dal device, in Codec 12:

```bash
# blocco (rifiutato se l'ultima posizione indica movimento)
curl -s -X POST -H "X-Api-Key: <token>" \
  "https://api.tuodominio.it/devices/<IMEI>/engine_block?block=true&requested_by=operatore"

# sblocco (sempre consentito)
curl -s -X POST -H "X-Api-Key: <token>" \
  "https://api.tuodominio.it/devices/<IMEI>/engine_block?block=false"

# chi ha comandato cosa
curl -s -H "X-Api-Key: <token>" \
  "https://api.tuodominio.it/devices/<IMEI>/commands"
```

Cosa fa il server:

- con quadro spento usa `setigndigout`, altrimenti `setdigout` (il device
  ignora `setdigout` a quadro spento: è il motivo per cui esiste la variante);
- con 3 uscite comanda `setdigout 11?`: relè 1 e 2 ON, sirena su DOUT3
  ignorata;
- con 2 uscite (QJIB0) comanda `setdigout 1?` (`0?` per sbloccare): solo il
  relè su DOUT1, la sirena su DOUT2 non viene toccata;
- la sirena si comanda con `setdigout ?1` (2 uscite) o `setdigout ??1`
  (3 uscite): il blocco motore resta invariato;
- rifiuta il blocco se la velocità supera 1 km/h, se non c'è una posizione o
  se l'ultimo fix GPS è più vecchio di 2 minuti;
- scrive ogni tentativo in `command_audit` (accettato o rifiutato, con motivo).

## 9. Cosa manca per chiudere il cerchio

- **Pulsante in app mobile**: non c'è app mobile; blocco e sblocco sono
  solo in dashboard (scheda del mezzo e colonna "Comandi" della tabella
  flotta), con conferma e esito esplicito.
- **Percentuale carburante** in tabella: l'ID 89 è già salvato in `io_json`,
  manca la colonna dedicata per il cruscotto.
- **RPM da CAN**: ID da confermare sul veicolo con `DEVICEHUB_LOG_IO=1`.
- **Scenario Immobilizer sul device** (iButton): blocco automatico in locale,
  da configurare in Configurator, indipendente dalla piattaforma.
