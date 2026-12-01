# Critica dello studio «Meccaniche nuove, comodità ed extra»

Revisione di `studio/meccaniche.md` (31 proposte più i lavori abilitanti I1 e I2), 24 settembre 2026.
Questa è la seconda stesura. La prima, delle 10:48, l'ho ricontrollata riga per riga sul codice delle
15 circa, perché nel frattempo il progetto è cambiato. Dopo lo studio (10:29) sono stati modificati
`mappa/cronista.py`, `web/api.php`, `web/assets/app.js`,
`mappa/strumenti/genera_dati.py`, `web/dati/catalogo.json` e `web/dati/personaggi.json`.
Mentre scrivevo erano ancora in modifica `app.js`, `quaderno.js` e `traguardi.js`. Il motore
(`scummvm-it/engines/ultima/nuvie`) e gli script Lua non sono cambiati.

Abbreviazioni come nello studio: `N:` = `scummvm-it/engines/ultima/nuvie/`,
`L:` = `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/`; gli altri percorsi partono da
dalla radice del progetto. I numeri di riga dei file di `mappa/` sono quelli delle 15 circa.

## In sintesi

| Esito | Quante | Quali |
|---|---|---|
| Confermate | **16** | 2, 4, 5, 6, 9, 10, 12, 13, 18, 24, 26, 27, 29, 30, 32, I2 |
| Da correggere | 16 | 1, 3, 7, 8, 11, 14, 15, 17, 19, 20, 21, 22, 23, 25, 28, I1 |
| Da scartare (nella forma proposta) | 1 | 31 |

Lo studio è solido. I riferimenti al motore e ai listati sono quasi tutti esatti, compresi i numeri
di oggetto (aglio a parte) e di PNG. Quelli ai file di `mappa/` sono invece in gran parte superati
dalle modifiche successive: la tabella del §0 li aggiorna. Gli errori che pesano di più sono sette.

1. **Oggetti di missione nei dialoghi.** `OBJINPARTY` guarda tutta la compagnia e restituisce
   **chi** ha l'oggetto, mentre `DELETE` e `GIVE` agiscono sull'attore indicato. La proposta 22 prende
   la runa dall'Avatar anche quando la porta un compagno. In quel caso il `DELETE` non toglie nulla,
   il karma arriva lo stesso e la runa si duplica (L7).
2. **Una formula da non copiare alla cieca.** Con la formula dei portali lunari di Nuvie la pietra
   del Santuario dell'Onestà non è **mai** una destinazione. Inoltre le fasi dipendono dal giorno
   **del mese**, non dai giorni trascorsi, e questo pesa sul calendario della proposta 1.
3. **Un offset sbagliato.** Il combattimento non sta a 0x12f1, che è la strategia di ogni attore,
   ma a 0x1c69.
4. **Tre tranelli di gioco.** Al bivacco si mangia anche l'**aglio**, che è un reagente (proposta 3).
   Nell'originale tre incantesimi chiedono **reagenti diversi** (proposta 23). Il passo «otto rune» vuole le
   rune **tutte insieme** nello zaino (proposta 22).
5. **Tre scelte tecniche impossibili così come sono scritte.** ScummVM non accoda righe a un file e il
   suo Lua non scrive file (I1, 8, 21). La pergamena `open_scroll_gump` non si apre nello stile
   originale (28).
6. **Il premio di Glen e il catalogo** (14). Con la correzione proposta, il passo `glen_4` del catalogo
   di oggi non scatterebbe più.
7. **Parole chiave di più di 4 caratteri.** ScummVM confronta la chiave intera, l'originale le prime quattro
   lettere. Le chiavi nuove devono restare entro quattro caratteri (proposta 20, L5).

---

## 0. Riferimenti dello studio da aggiornare

Questi riferimenti erano giusti alle 10:29 e oggi puntano ad altre righe. Senza aggiornarli, chi
implementa andrebbe a cercare nel punto sbagliato.

| Nello studio | Oggi | Che cosa |
|---|---|---|
| `cronista.py:236-348` | `373-503` (`confronta`) | T0 |
| `cronista.py:103-122`, `118-122` | `150-176`, `172-176` | memoria della partita |
| `cronista.py:249-256` | `396-402` | distanza e salti |
| `cronista.py:29`, `39`, `42-46`, `37` | `36`, `47-48`, `50-54`, `45` | fasce, pietre, portali rossi, oggetti chiave |
| `cronista.py:167-169`, `350-362`, `50-63` | `240-242`, `505-523`, `66-78` | condizione `flag`, passi, schema |
| `api.php:255`, `246-257` | `285`, `276-287` | azione `vivo` |
| `api.php:139-168`, `157` | `152-198`, `170` | `appunto_salva`, campo `rif` |
| `api.php:259-282`, `128-137`, `177-184` | `293-333`, `141-150`, `207-214` | `cronaca`, `appunti`, `disegni` |
| `app.js:52`, `107-113`, `288`, `307` | `55`, `110-116`, `294`, `336` | `impostaLivello`, `oraAttivita`, `apriModulo`, «nuova nota» |
| `genera_dati.py:163`, `164-169` | `172-178`, `180-185` | quantità `q`, libri |
| `L:usecode.lua:73-76` | `63-66` (tabella), `68-74` (`has_usecode`) | uso degli oggetti in Lua. *Nota dell'8/10/2026: oggi `64-67` e `69-75`* |

---

## 1. Proposte confermate

Le affermazioni di queste schede reggono. Le note aggiungono particolari utili, ma non cambiano la
proposta.

| # | Proposta | Verifica e note |
|---|---|---|
| 2 | Penumbra, veggente del karma | Variabile 20 (0x14) = karma, impostata a inizio dialogo (`N:core/converse.h:63`, `converse.cpp:244`); le soglie 40/80 compaiono in 16 listati. Penumbra usa solo il bit 0 (`A041_Penumbra.u6s:7-9`), che legge anche Taynith (`B037_Taynith.u6s:88`); i bit 1-3 sono liberi nei listati e nel catalogo. **Note.** (a) Il pagamento del mantra conta e toglie solo l'oro dell'Avatar (`A041:81-85`, `OBJCOUNT` e `DELETE` sull'attore 1): la lettura nuova faccia lo stesso. (b) Registro: l'esempio «non **ti** curano» va al «voi» (`traduzione/glossario.md`, «Registro»). (c) La conseguenza che lo studio cita è esatta ed è la migliore. Se l'Avatar ha meno di 30 monete, sotto 40 di karma il guaritore lo rifiuta, da 40 in su lo cura gratis (`A081_Tobatha.u6s:189-200`; lo stesso schema in Tiberius, Tara, Sasha e Stephanie). La regola della resurrezione, cioè esperienza × karma / 100 sotto 98, vale per chiunque risorga, Avatar compreso (`L:actor.lua:3701-3706`, `3758`; `N:actors/actor.cpp:1587`). È però una ricostruzione di Nuvie. (d) Gli altari danno già una lettura su tre livelli (sotto 40, sotto 80, oltre: `B096_Justice.u6s:10-18`). Penumbra aggiunge cinque fasce, l'andamento e un luogo di città. (e) Il karma iniziale è 75 nella partita nuova di Nuvie e 81 nel salvataggio fornito (L2): la prima lettura darà «Sentiero della Virtù» o «Esemplare». Il valore vero sta nell'andamento. |
| 4 | Mappa esplorata | Memoria per partita (`cronista.py:150-176`), salti già distinti (`396-402`), `impostaLivello` (`app.js:55`). **Note.** `salva_memoria` riscrive **tutte** le chiavi a ogni giro (`cronista.py:172-176`, chiamata a `565`): la bitmap stia in base64 in una chiave a parte, da riscrivere solo se è cambiata. Sul primo stato dopo un caricamento (`caricato`, `375-378`) non si deve colorare il tragitto. |
| 5 | Livello di spoiler globale | La tabella `spunte` c'è (`api.php:48-50`) e anche il campo `segreto` dei traguardi (45 su 116 nel catalogo). **Nota**: il portale ha già due interruttori separati, «Mostra anche i passi non ancora compiuti» (`diario.php:27`) e «Rivela i segreti» (`traguardi.php:17`), più le preferenze per browser in `localStorage` (`comune.js`, `leggi`/`scrivi`). Il livello globale li sostituisce. Per valere su tutti i dispositivi serve un'azione di scrittura nuova in `api.php`, perché la chiave di `spunte` è `(tipo, partita, chiave)`. |
| 6 | La Sfera delle Lune spiegata | Tabella `red_moongate_tbl` (`N:usecode/u6_usecode.cpp:91-122`) e formula `px + 5·py` (`1095-1108`) confermate, compresa la sovrapposizione della colonna 5. **Note.** (a) Oltre a 12-14 porta a vuoto anche la posizione **0** (Δx −3, Δy −2): il portale rosso di qualità 0 lascia dove si è (`u6_usecode.cpp:2608-2614`). (b) La Sfera l'Avatar ce l'ha dall'inizio (`web/dati/personaggi.json`, attore 1, oggetto 87): la sola condizione è il bit 5 (0x20) di Lord British (`u6_usecode.h:38`), che il catalogo usa già (`prime_piste/pietra_nera`). (c) Il portale vuole la modalità di gruppo (`u6_usecode.cpp:2591-2595`): va scritto nella scheda. |
| 9 | Portachiavi di compagnia | `use_door`/`use_container` cercano la chiave solo in `player->get_actor()` (`u6_usecode.cpp:453`, `665`); `Party::who_has_obj`/`get_obj` esistono (`N:core/party.cpp:538-555`). **Note.** (a) Il motore **sblocca**, non apre (`"\nunlocked\n"`, `u6_usecode.cpp:455-456`): il messaggio sia «sbloccata con la chiave di Iolo». (b) `player->get_actor()` è il personaggio comandato, cioè in modalità solitaria il membro guidato e non l'Avatar. (c) Nell'originale si usa la chiave sulla porta (`use_key`, `u6_usecode.cpp:1691`), anche se la porta un compagno: lo sblocco automatico è già un'aggiunta di Nuvie. (d) Per la pagina «Chiavi» `genera_dati.py` legge qualità e fotogramma (`leggi_oggetti`, `100-110`) ma esporta solo la quantità `q` (`172-178`). Descrive inoltre il mondo della **partita nuova** (LZOBJBLK): la pagina indicherà le porte chiuse in origine, non lo stato del salvataggio. |
| 10 | Reagenti di compagnia e «quali mancano» | Controllo e consumo solo sull'incantatore (`N:core/magic.cpp:252-263`, `272-278`), costo in PM = cerchio (`239-247`). **Nota**: i nomi di `magic.cpp:67` sono inglesi (e portano il commento «check names»). Il messaggio (a) deve passare da `translate_ctxt` con i nomi del glossario (belladonna, seta di ragno…). La (b) resti un'opzione spenta nella modalità purista. |
| 12 | Provviste, riposo e sbornia | `riposo` e `alcol` sono in `vivo.json` (`live_state.cpp:114-119`); il contatore scende di uno a ogni ora (`N:core/game_clock.cpp:203-204`); cura solo se vale 0 e poi riparte da 12 (`timed_event.cpp:747`, `767`). Ogni membro consuma un cibo per bivacco (`TimedRest::eat`, `800-812`). **Nota.** Fra i «cibi» c'è l'**aglio** (vedi 3): va escluso dal conteggio. |
| 13 | Esportazione | Dati già esposti da `cronaca`, `appunti`, `disegni` (`api.php:293-333`, `141-150`, `207-214`). **Nota**: il Quaderno esporta già in Markdown con un Blob scaricato (`quaderno.php:21`, gestore di `esporta` in `quaderno.js`): la proposta estende quel codice. La CSP (`web/.htaccess:29`) vuole `script-src 'self'`, senza script in linea: la pagina stampabile ha bisogno di un suo file JS. I font dal sito stesso sono ammessi. |
| 18 | «Cosa fare adesso» | Catalogo con 30 missioni e passi `id/testo/condizione/fonte` (`web/dati/catalogo.json`); passi compiuti in `passi` (`cronista.py:505-516`); `oraAttivita` (`app.js:110-116`). |
| 24 | Ora, calendario e lune in gioco | `look_clock` stampa solo l'ora (`u6_usecode.cpp:2476-2488`; la meridiana tace dalle 20 alle 4). **Nota**: le fasi le mostra già la striscia di sole e lune (`N:views/sun_moon_strip_widget.cpp:135-150`). Il valore aggiunto sono la data e la destinazione, da calcolare con la formula verificata della proposta 1. |
| 26 | Tracciato del viaggio | Oggi il cronista somma solo la distanza (`cronista.py:396-400`). **Nota**: il tracciato va interrotto dove `caricato` è vero (`375-378`), altrimenti un caricamento disegna un salto falso. |
| 27 | Galleria e confronto dei salvataggi | OBJLIST sta dopo i blocchi variabili, preceduta dalla sua lunghezza (`N:save/save_game.cpp:373-389`); i salvataggi ScummVM **non sono compressi** (`openForSaving(filename, false)`, `N:files/nuvie_io_file.cpp:169`), quindi basta un lettore Python. Vedi L4 e L8. |
| 29 | Confronto fra partite | Tabelle `partite`, `passi`, `traguardi` con data reale e di gioco (`cronista.py:66-78`). **Nota**: le partite si distinguono per nome dell'Avatar (vedi L8). |
| 30 | Botteghe | Conteggi verificati: 81 listati tolgono oro (`DELETE … 88`), 67 hanno tabelle `DATA`. Per Anya i prezzi 4, 3 e 6 stanno in `L024` e gli oggetti in `L025` (`A015_Anya.u6s:432-435`). |
| 32 | Mappa del mondo in gioco | La pergamena 152 si legge con LOOK (`N:usecode/u6_object_types.h:48`) e non ha un USE in C++: un USE in Lua non toglie nulla. `has_usecode` riceve l'oggetto (`L:usecode.lua:68-74`), quindi il controllo sulla qualità si fa lì. Senza quel controllo, la voce 152 della tabella (`63-66`) prenderebbe il USE di tutte le pergamene. *Nota dell'8/10/2026: oggi `has_usecode` è a `69-75` e la tabella a `64-67`; la F6 sceglie il C++ (`PROGETTO_F6.md` §3.9, D42 a).* |
| I2 | Menu «Comodità» | Il menu ha 9 pulsanti in un array da 9 (`N:menus/game_menu_dialog.h:44`) e un'altezza fissa di 135 pixel (`game_menu_dialog.cpp:43`). Un decimo pulsante entra nei 200 pixel se si allargano entrambi. |

---

## 2. Proposte da correggere

### 1. Lune e portali lunari: aritmetica, calendario e una pietra mai raggiunta

Ho confermato le fasi (`N:core/nuvie_defs.h:100-101`), il calcolo (`u6_usecode.cpp:2621-2640`), la
visibilità (`N:core/weather.cpp:158-179`) e le tessere 584-591 (`sun_moon_strip_widget.cpp:135-150`).
Le correzioni sono quattro.

- **L'andata a capo delle 0.** `hour - 1` è aritmetica fra interi e fa −1, non 255. Il valore diventa
  255 solo dopo `% 24` e solo con la fase di Felucca a 0 (−1 % 24 = −1, che nel `uint8` diventa 255).
  In JS: `posF = ((ora - 1) + 3*fF) % 24; if (posF < 0) posF += 256;`.
- **Pareggio.** Con `absTrammel == absFelucca` vince **Felucca**: il test è `<` (`u6_usecode.cpp:2632`).
- **Il calendario lavora sul giorno del mese.** `get_day()` va da 1 a 28 e poi riparte
  (`N:core/game_clock.cpp:221-227`). Trammel fa quindi due giri esatti al mese. Felucca ha le fasi
  1-7 lunghe un giorno e la fase 0 lunga due, che diventano tre al cambio di mese (giorni 28, 1 e 2):
  `(giorno − 1) % 9 − 1`, con minimo 0. Il pianificatore dei «prossimi sette giorni» deve calcolare
  giorno per giorno su data e mese, non su un contatore continuo.
- **Una pietra mai raggiunta.** La destinazione è `get_moonstone(8 − fase)`, cioè
  `moonstone_get_loc(9 − fase)` (`N:core/weather.cpp:71-76`; `N:script/script.cpp:1449-1456`), cioè
  `pietre[8 − fase]` di `vivo.json` per le fasi 1-7. Non si arriva mai a `pietre[0]`: è la pietra del
  **Santuario dell'Onestà** (935,262,0, `cronista.py:47`). Con otto fasi e otto santuari è quasi
  certamente un difetto di Nuvie, come lascia intendere il FIXME del suo stesso codice
  (`weather.cpp:170`). **Correzione**: prima di pubblicare il pianificatore, verificare
  dove porta nell'originale un portale lunare con Trammel in fase 0. Se porta all'Onestà, si corregge il
  **motore** (patch ScummVM, un indice) e il portale adotta la formula dell'originale. Altrimenti il portale
  dovrà dire che l'Onestà non si raggiunge con i portali lunari.

### 3. Dispensa sicura: manca l'aglio

L'**aglio** (oggetto 67, un reagente: `N:core/u6_objects.h:99`) ha il tipo `OBJTYPE_FOOD`
(`u6_object_types.h:136`). `TimedRest::eat` prende il primo cibo che trova, prima nello zaino di chi
mangia e poi in quello degli altri (`timed_event.cpp:800-812`, `N:actors/u6_actor.cpp:1594-1608`,
`N:core/party.cpp:918-925`). Al bivacco si perdono quindi reagenti, cosa molto più frequente della
perdita dell'uovo di drago. **Correzione**: il «mai» comprenda l'aglio (67) e l'uovo di drago (417);
l'ordine di preferenza vale per gli altri cibi. Anche `use_food` fa «mangiare» l'aglio a un doppio
clic (`u6_usecode.cpp:1575-1589`): conviene chiedere conferma quando l'oggetto è un reagente.

### 7. Sestante e sfera di cristallo: segni e lettere

Le conversioni sono giuste (`u6_usecode.cpp:2317-2352`, `1463-1524`). Ma:

- il segno dipende dalla lettura: `parseLatLongString` rende **negativi N e W**
  (`u6_usecode.cpp:1430-1456`), quindi y = −8·gradiN + 360 e x = −8·gradiW + 304;
- la sfera accetta **solo N, S, E, W**, mentre il sestante di ScummVM in italiano scrive «O» per ovest
  (`traduzione/scummvm_extra.po:349-351`, contesto `motore/compass`). Chi copiasse «13{O» dal sestante
  avrebbe un rifiuto muto (con «O» il valore diventa 100, fuori limite). **Correzione**: il portale
  mostri le coordinate da digitare con **W**; in più, piccola comodità ScummVM, `parseLatLongString`
  accetti «O»;
- la sfera fa un tiro salvezza sull'intelligenza e può ferire chi la usa (`u6_usecode.cpp:1471-1476`):
  va detto nella scheda.

### 8. «Nota dove sono» e segnalibri: la parte (b) così non funziona

La parte (a) è confermata (`apriModulo`, `app.js:294`; azione `vivo`, `api.php:276-287`). Per la (b):

- ScummVM non apre file in aggiunta: offre solo scritture che riscrivono il file
  (`FSNode::createWriteStream`, `scummvm-it/common/fs.h:286`; `DumpFile::open`, `common/file.h:154-155`).
  Il segnalibro va scritto come **file a sé** (per esempio `privato/segnalibri/<numero>.json`) oppure
  dentro `vivo.json` con un contatore;
- la pagina **non può leggere** `privato/`, che ha `Require all denied` (`web/privato/.htaccess`), e
  `appunto_salva` scrive, non legge. Serve un'azione di sola lettura nuova in `api.php`, sul modello di
  `vivo`;
- PHP non può cancellare quei file: `privato/` è `randolph:www-data` in 2750 e solo `privato/appunti/`
  è scrivibile da Apache (verificato su `privato/` nella cartella del sito, `U6_SITO`, di serie `sito/`). Contro i doppioni c'è già un
  meccanismo: per le annotazioni del diario `appunto_salva` cerca un appunto con lo stesso `rif` prima
  di inserirlo (`api.php:177-190`, prefisso `evento:`). Va esteso a un prefisso `segnalibro:`.

### 11. Parole cliccabili: l'intervento va dove la parola nasce

Le cinque parole con l'accento nelle prime quattro lettere (*tè, Papà, salì, gagé, andà*) hanno tutte la
chiave senza accento nella lista del PNG. Lo studio mette la conversione al clic, ma nello stile U7 è
troppo tardi. `ConverseGump::parse_token` costruisce il pulsante fermandosi al primo carattere non
alfabetico (`N:gui/widgets/converse_gump.cpp:363-378`), e le accentate sono i byte `[ ] | { _ =`. Il
pulsante di *tè* nasce quindi come «t» e il clic invia «t», che non corrisponde a «te»: il confronto
accorcia l'input alla lunghezza della chiave, mai il contrario (`check_keywords`,
`N:core/converse_interpret.cpp:1186-1216`). Il troncamento **si vede** su tutte le 32 occorrenze di
parole evidenziate con accento (22 parole diverse), non solo su 5: «virt» per *virtù*, «citt» per
*città*, «Morir» per *Morirò*.

**Correzione.** `parse_token` accetti i sei byte delle accentate come lettere del pulsante (tabella dei
glifi in `tools/README.md`). La conversione nella vocale semplice va fatta in
`ConverseGump::input_add_string` (`converse_gump.cpp:735-741`) e nel clic sulla pergamena classica
(`MsgScroll::MouseUp`, `N:gui/widgets/msg_scroll.cpp:891-895`). Sul punto 1: rendere lo stile U7
predefinito contrasta con il principio 1.5.1 dello studio, che vuole ogni comodità spegnibile dalla
modalità purista. Il predefinito resti «Default» e lo stile U7 diventi una voce di I2.

### 14. Il premio di Glen: la correzione del listato regge, il catalogo va toccato

Verificato: la pala fa accendere a Mole i bit 2-6 di Glen (`B079_Mole.u6s:131-135`), e il ramo della
ricompensa chiede il bit 5 di Mole **e** il bit 6 di Glen spento (`B047_Glen.u6s:10`). Tolta la riga
135, Glen parla. Mole non ne risente: il suo ramo della riga 15 chiede il proprio bit 6 spento, ma la
pala lo ha già acceso (`B079:129`).

**Da correggere: il catalogo.** Il catalogo è stato rigenerato dopo lo studio. Oggi i passi
`becchini/glen_1`…`mole_4` chiedono il bit 7 di Mole **spento**, cioè «senza la scorciatoia della
pala». Con la correzione, la ricompensa arriva invece con il bit 7 di Mole acceso: `glen_4` («Glen si è
ricordato di non aver mai pagato Mole») non scatterebbe mai per chi ha regalato la pala. Serve un passo
in più, per esempio `ricompensa` = bit 6 di Glen **e** bit 7 di Mole, da aggiungere nella stessa
consegna della mod.

**Nota.** La ricompensa resta **a parole**. Gli averi del mago sul cadavere a 140,185,0 hanno già lo
stato 0x09, cioè contenuto con `OK_TO_TAKE` (`N:core/obj.h:36`, `45`; letto in LZOBJBLK): si potevano
prendere anche prima e senza furto. Il valore è narrativo, come stima lo studio.

### 15. Il silenzio di Matt: la quest regge, la scena va rimessa al suo posto

Ho confermato i bit liberi: Anya usa solo il proprio bit 0, Matt il bit 0 (`A014_Matt.u6s:11`, dove
`d3:235` vuol dire «sé stesso»: `converse_interpret.cpp:1177-1179`), Ariana i bit 0, 4, 5, 6, 7. Nessun
listato e nessun passo del catalogo legge i bit 1-4 di Anya o il bit 1 di Matt e di Ariana. Tiberius e
Kenneth usano solo il bit 0 (`A026_Tiberius.u6s:40`, `mod/converse/A011_Kenneth.u6s:9`). Da correggere:

- **Lo strumento.** Ariana suona il **clavicembalo** («I like to play the harpsichord best»,
  `A013_Ariana.u6s:27`). Alla Taverna del Cinghiale Blu ce n'è uno a **383,402,0** (oggetto 156,
  `web/dati/oggetti_0.json`), accanto a Matt (385,404) e ad Anya (379,406). Un liuto sul tavolo non
  c'entra; le mani di Matt sulla cassa del clavicembalo sono più forti, e vere per la mappa. Anche il
  desiderio di Anya parla di questo: «I only wish he could hear our daughter play» (`A015_Anya.u6s:50`).
- **Dove avviene la scena.** Un dialogo non sa dove si trova un altro PNG, ma sa che cosa fa il PNG con
  cui si parla: la variabile 32 (0x20) è il suo tipo di lavoro (`N:core/converse.cpp:253`), ed è così
  che Anya parla solo al banco (`A015:9`). Ariana è alla taverna dalle 19 alle 21 con il lavoro 144
  (agenda in `personaggi.json`, attore 13); prima è al Conservatorio con il 146. **La scena va quindi
  nel dialogo di Ariana**, sotto `IF 32 VAR d3:144 EQ EVAL`. In quella finestra Matt (8-1) e il
  clavicembalo sono lì. Il dialogo di Matt (`A014`, sempre chiuso da `BYE`) riceve solo un breve ramo
  di ringraziamento a gesti, dopo la scena.
- **Tiberius.** 355,362 è il suo **letto** (agenda 21:00, 145). Lavora a 362,364 dalle 9 alle 18 e la
  sera è alla taverna, a 385,407. Il suo dialogo comincia con il controllo dei cadaveri
  (`A026:7-10`): il ramo nuovo va dopo.
- **La torta.** Anya la vende con il controllo del peso (`CANCARRY`, `A015:289`): il `NEW` del dono lo
  copi.
- **Le parole chiave** nuove si scrivono in inglese nel listato (`tools/README.md`, «Correzioni (F3)») e
  di al massimo quattro caratteri (L5): per esempio `hear,deaf,matt` per Tiberius, distinte entro 4
  lettere da `heal` e `cure`.

### 17. Il mondo si accorge di te: fattibile, ma troppo vaga per partire

Gli strumenti ci sono: il karma nel saluto (`IF 20 VAR d3:40 LT EVAL`, 16 listati) e i bit di altri PNG
(`A015_Anya.u6s:80`). Marney è la figlia di Quenton (`A089_Marney.u6s:95-97`) e il bit 5 di Quenton vuol
dire «pace trovata» (`mod/converse/A091_Quenton.u6s:6`, `125`). Da correggere:

- **L'elenco è aperto** («una quindicina», «il locandiere e le botteghe di Britain»). Prima di
  cominciare serve un elenco chiuso: PNG, condizione (bit o fascia di karma), frase, byte aggiunti.
- **Sotto 40 ci arriva quasi nessuno.** Si parte da 75 o 81 (L2). Il karma scende solo per furto in
  superficie (−1), guardie (−5), compagno caduto (−5), specchio rotto (−10), incantesimo di borseggio
  (−5) e per i `SUBKARMA` di 10 dialoghi. Le reazioni legate alle **imprese** (bit di missione) le
  vedrà ogni giocatore. Vanno messe davanti a quelle sul karma basso.
- **I compagni non intervengono da soli.** In U6 parlano solo quando li si interroga: la battuta di
  Dupre, Iolo o Shamino arriva al dialogo, non spontanea come in Ultima VII. La scheda lo dica.
### 19. Scheda della compagnia: alcuni valori si calcolano

- `pfmax` non è una stima: è la formula del motore, livello × 30 con un massimo di 255
  (`N:actors/u6_actor.h:107-109`).
- I PM massimi si **calcolano** dall'intelligenza e dal tipo di personaggio (`L:actor.lua:407-426`).
  Attenzione a Jaana: la patch di ScummVM le ridà i PM (`actor.lua:413-415`), nell'originale ne ha 0
  (`tools/README.md`, «Correzioni (F3)»).
- Il peso massimo è forza × 2 (`N:actors/actor.h:655-656`). Il peso portato si ricava dall'inventario,
  che distingue gli oggetti indossati (stato 0x18, `N:core/obj.h:47`).
- **Manca il proprietario degli oggetti.** Le terne di `vivo.json` sono `[oggetto, qualità, quantità]`
  senza l'attore (`live_state.cpp:70-81`). Per indossati e peso *di ogni membro* serve un quarto campo,
  il numero dell'attore.
- Il bit 0x10 di 0x800 vuol dire «morto» (`mappa/ricerca/meccaniche.json`, «tracce»). Con lo stato
  misurato, il cronista può contare anche i compagni caduti, che oggi non vede.

### 20. Strumenti che suonano: «Pietre», e le chiavi di quattro caratteri

Il codice è confermato (`u6_usecode.cpp:1527-1557`; il clavicembalo passa per `use_harpsichord`, che
chiama la stessa funzione, `2997-3002`). Da correggere:

- nella traduzione il brano è **«Pietre»** (`traduzione/dialoghi.po:434`, `16835`): titolo e traguardo
  vanno scritti così;
- «basta 6789» (`revisione.md`, voce 34) vale solo nell'originale, che confronta le prime quattro
  lettere (`tools/README.md:58-60`). ScummVM confronta la chiave intera e accorcia solo l'input
  (`converse_interpret.cpp:1186-1216`): con la chiave `678987` (`A064_Selganor.u6s:154`) servono tutte
  e sei le cifre. Il traguardo del cronista chieda comunque la sequenza intera suonata.

### 21. Registro delle conversazioni: niente accodamento

Gli agganci sono giusti (`N:core/converse.cpp:292`, `400-411`, `415-423`), ma ScummVM non accoda
(vedi 8). **Correzione**: il testo della conversazione resta in memoria e alla chiusura
(`Converse::stop`, `converse.cpp:352`) si scrive un file per conversazione, in modo atomico, come fa
`vivo.json` (`live_state.cpp:158-169`). Il cronista lo importa e lo cancella. È anche più robusto: un
dialogo interrotto a metà non lascia righe spezzate.

### 22. Le rune restituite: chi porta la runa, e la missione principale

- **Chi porta la runa.** `OBJINPARTY` guarda tutta la compagnia e restituisce il numero di chi ha
  l'oggetto, oppure 32769 (`converse_interpret.cpp:999-1011`; `tools/README.md:148-151`). `DELETE` e
  `GIVE` agiscono invece sull'attore indicato (`653-673`). Se la runa la porta Iolo, un `DELETE`
  sull'Avatar non toglie nulla, ma il karma arriva lo stesso; quando poi Whitsaber «la restituisce»,
  la runa si duplica. **Correzione**: l'idioma dell'originale.
  `ASSIGN d3:247 d3:0 OBJINPARTY EVAL`, poi `GIVE d3:247 EVAL d3:0 EVAL 0 VAR EVAL d3:235 EVAL`, dal
  portatore al PNG, come fanno Sandy con l'uovo (`A075_Sandy.u6s:24`) ed Ephemerides con la lente
  (`A035_Ephemerides.u6s:129`). Per ridarla, `GIVE … d3:235 EVAL d3:1 EVAL`, come Ariana
  (`A013_Ariana.u6s:121`). Così la runa sta davvero nell'inventario di Whitsaber o di Ariana.
- **La missione principale.** Il passo `missione_avatar/otto_rune` e il traguardo `g_rune_8` chiedono le
  otto rune **insieme** nello zaino (`catalogo.json`: `{"tipo":"oggetti","obj":[242…249],"min":8}`;
  `cronista.py:613`). La scheda dice che il passo «resta compiuto», ma è vero solo se è già scattato:
  chi consegna la Runa dell'Onore prima di avere le altre sette non lo vedrà mai. **Correzione**: una
  condizione nuova in `vero()` (`cronista.py:238-287`), «posseduti almeno una volta», che legga
  `mem['oggetti']`: il cronista vi registra già le rune (`OGGETTI_CHIAVE` comprende 242-249,
  `cronista.py:45`, `487-493`). Far accettare la runa solo a santuario liberato non è possibile: il bit
  0 degli altari si azzera (`meccaniche.json`, «dubbi»).
- La Runa dell'Onore sul piedistallo ha lo stato `OK_TO_TAKE` (0x01, LZOBJBLK a 411,739,0): prenderla
  non è un furto, e un dialogo non può rimetterla sul piedistallo (sezione 1.1 dello studio). Whitsaber
  la tiene: il testo lo dica.

### 23. Calcolatore dei reagenti: l'originale ha una ricetta diversa

- Nell'originale i reagenti di **Dissolvi di massa, Campo velenoso e Campo del sonno** sono ruotati
  rispetto al Compendio e a ScummVM (`traduzione/bug_originali.md:140`). `incantesimi.json` coincide con
  `magic_init` di `L:magic.lua` a parte la grafia «Spider's Silk»: il calcolatore usi quella tabella.
- «Con quelli del solo incantatore» richiede il proprietario degli oggetti (vedi 19).
- I PM dipendono da T1; i massimi si calcolano come detto in 19.

### 25. Avvisi: scattino al cambiamento, e non per l'eclissi

- **Transizioni, non stati.** All'avvio di una partita nuova l'Avatar è nel castello alle 8:00
  (`personaggi.json`, attore 1 a 307,352) e Lord British è sul trono dalle 8 (agenda 8:00, 146,
  307,348). Il contatore del riposo vale 0 sia nella partita nuova sia nel `SAVEGAME/OBJLIST` fornito
  (byte 0x1bf2). Due avvisi scatterebbero quindi al primo secondo. **Correzione**: ogni avviso nasca
  da una **transizione** fra due stati successivi, senza `caricato`, come fa il cronista con le fasce
  di karma (`cronista.py:462-465`).
- **L'eclissi non serve.** Il timer 15 lo accende solo l'incantesimo *Eclissi* lanciato dal giocatore
  (`L:magic/circle_08/eclipse.lua:3`): l'avviso direbbe al giocatore ciò che ha appena fatto.
- L'API Notification funziona solo in un contesto sicuro (HTTPS o localhost): va verificato l'indirizzo
  da cui si apre il portale.

### 28. Diario in gioco: nello stile originale la pergamena non si apre

`ViewManager::open_scroll_gump` non fa nulla se `is_using_text_gumps()` è falso
(`N:views/view_manager.cpp:407-408`). Succede con lo stile originale e `general/use_text_gumps` a «no»,
che sono i predefiniti (`N:core/game.h:232-233`; `N:conf/configuration.cpp:425-427`).
`display_text_in_scroll_gump` ripiega sulla pergamena dei messaggi (`N:script/script.cpp:4698-4708`).
**Correzione**: la prima stesura suggeriva «la vista dei libri», ma nello stile originale i libri non
hanno una vista propria. Passano proprio per la pergamena dei messaggi, 17 colonne per 10 righe, con
l'interruzione di pagina automatica (`u6_usecode.cpp:2431-2460`, `set_autobreak` a `2458`;
`msg_scroll.h:29-30`). È così che l'originale mostra i libri: il diario letto pagina per pagina come un
libro è la soluzione più fedele. L'alternativa è forzare una `ScrollViewGump` a prescindere
dall'opzione, da provare a 320×200. L'impaginazione 8×8 va collaudata in quella pergamena.

### I1. Telemetria estesa: un offset, due strade sbagliate, un campo atteso

- **Combattimento e modalità solitaria.** Lo studio indica OBJLIST 0x12f1 «da misurare», ma 0x12f1 è la
  **strategia di combattimento di ogni attore** (`N:actors/actor_manager.cpp:245-252`). Il flag «la
  compagnia è in combattimento» sta a **0x1c69** (`N:save/obj_list.h:48`, letto in
  `N:core/party.cpp:112-113`) e il solitario a **0x1c6a** (`obj_list.h:49`, `N:core/player.cpp:97`).
  `vivo.json` li scriva tutti e due.
- **Il Lua non scrive file.** In ScummVM `io.open` apre solo in lettura, o il file di configurazione
  (`scummvm-it/common/lua/scummvm_file.cpp:28-32`, `238-244`; la scrittura restituisce 0, `268-271`). Il
  C++ non ha l'accodamento (vedi 8). `telemetria(tipo, …)` dev'essere una funzione C++ registrata come
  le altre `nscript_*` (`N:script/script.cpp`). E conviene che non scriva un file per evento: meglio un
  anello degli ultimi N eventi con un numero progressivo dentro `vivo.json`, che il cronista legge ogni
  secondo e deduplica per numero.
- **Un campo che il cronista aspetta già.** `confronta` legge `morti_sessione` (`cronista.py:435-444`),
  ma `live_state.cpp` non lo scrive (`114-156`). Senza, il cronista cerca i
  PF dell'Avatar a 0, che non vede mai (commento a `cronista.py:436-437`). Oggi quindi le
  morti non si contano. I1 deve comprenderlo (vedi anche `critica_telemetria.md`).

---

## 3. Proposte da scartare

### 31. I prezzi della virtù (nella forma proposta)

- **La soglia è già raggiunta all'inizio.** Il karma di partenza è 75 nella partita nuova di Nuvie (byte
  0x1bf9 dell'OBJLIST in coda a LZDNGBLK, che `update_objlist_for_new_game_u6` non tocca:
  `N:save/save_game.cpp:440-484`) e 81 nel `SAVEGAME/OBJLIST` fornito (`revisione.md:207-208`). Nei
  listati il karma sale solo con 17 `ADDKARMA`, 13 dei quali da 10 punti, più il +10 della mod di
  Quenton; il massimo è 99 (`N:core/player.cpp:240-242`). Nel motore nient'altro lo alza: gli script Lua
  lo fanno solo scendere. Uno o due gesti bastano per restare sopra 80 per tutto il gioco: lo sconto
  diventa un ribasso fisso, non un premio alla virtù.
- **L'aritmetica intera deforma lo sconto.** `DIV` fa la divisione intera (`converse_interpret.cpp:873-880`).
  Sui prezzi di Anya (4, 3, 6: `A015:432-433`) «−10%» dà 3, 2 e 5, cioè sconti del 25%, 33% e 17%.
- **Il costo è alto.** Tocca decine di listati, con prezzi a volte scritti anche nel testo
  (`A015:277`, `283`, `295`), per un effetto quasi invisibile.

Se si vuole un legame fra virtù e botteghe, va ripensato: un **gesto** una tantum (per esempio un dono
di Whitsaber o di Ariana dopo la 22) oppure un effetto sulla fascia più bassa, sotto 20, che si
raggiunge solo rubando e uccidendo. Sarebbe più fedele e costerebbe un solo listato.

---

## 4. Lacune importanti

**L2. Il karma si decide anche fuori dai dialoghi.** Nel motore ci sono regole nascoste che servono
alla veggente (2), alle reazioni (17), agli avvisi (25) e alla telemetria:

- −5 alla morte di un membro della compagnia (`L:actor.lua:1070`);
- −10 per uno specchio rotto (`actor.lua:1143`);
- −1 per un furto, e solo in superficie (`2283-2284`);
- −5 se chiamano le guardie (`2317`);
- −5 per l'incantesimo di borseggio (`L:magic/circle_05/pickpocket.lua:20`);
- l'esperienza ridotta alla resurrezione in proporzione al karma, per chiunque risorga
  (`actor.lua:3701-3706`, `3758`).

Sono regole di Nuvie: vanno confermate sull'originale prima di scriverle in un testo di gioco.

**L3. I difetti noti ancora aperti.** Il lotto B apre, ricompila e collauda dei dialoghi. È
il momento di chiudere anche i difetti già verificati e segnati «aperti» in
`traduzione/bug_originali.md:134-141`:

- la colletta che chiede sempre 400 monete (A053 Peer, A072 Trebor, A068 Michelle);
- Tobatha, che per curare il veleno controlla `WOUNDED` invece di `POISONED` (`A081:218`, `230`, `271`);
- il `$0` di Farmer Nash (B077);
- la chiave di Papà consegnata con `GIVE` senza controllo (`B044_Papa.u6s:128`).

A questi si aggiunge un difetto che nessun documento registra. Shubin cerca l'uovo di drago in tutta
la compagnia (`B054_Shubin.u6s:91`) ma lo toglie solo all'Avatar (`:94`). Se l'uovo lo porta un
compagno, lo si consegna all'infinito, +5 di karma ogni volta, con un uovo solo. È la forma peggiore
della voce 12 di `revisione.md` e si ripara con l'idioma di L7. Da valutare anche il fuoco fatuo
(`revisione.md`, voce 11). Lo studio non nomina nessuno di questi difetti, nemmeno fra le idee
scartate.

**L4. Caricare un salvataggio: in gran parte risolto, restano tre casi.** Dopo lo studio il cronista ha
imparato a riconoscere un caricamento. Il primo stato di una sessione, o uno con il tempo di gioco
tornato indietro, è `caricato`, e su quel passaggio non si calcolano differenze (`cronista.py:375-378`).
Restano tre casi:

- le righe «si unisce / lascia la compagnia» (`404-411`) e «Arrivi a…» (`380-387`) si scrivono anche
  su un caricamento, e raccontano come avvenuto ciò che è solo cambiato fra due salvataggi;
- un salvataggio **più avanti** nel tempo, caricato a sessione aperta (slot ScummVM di un ramo
  successivo), non si riconosce: produce cambi di livello, veicoli e fasce di karma falsi;
- le proposte nuove che fanno differenze (4, 26, 27, la telemetria di I1) devono usare lo
  stesso `caricato`.

**L5. Fedeltà all'originale sulle regole, non solo sulle comodità.** Già oggi ScummVM diverge
dall'originale su più punti:

- i reagenti (23);
- lo sblocco automatico con la chiave (9);
- i PM di Jaana;
- *Armageddon* e il nono compagno (`tools/README.md`, «Correzioni (F3)»);
- il confronto delle parole chiave (20);
- forse i portali lunari (1).

Una regola ne discende: **le chiavi nuove dei listati non superino i quattro caratteri**, come quelle
dell'originale.

**L6. Italiano dei testi di esempio.** Le frasi italiane delle schede sono bozze, ma alcune escono già
dal registro fissato:

- il «ti» della 2, dove il glossario vuole il «voi» (`glossario.md`, «Registro»);
- «Stones» invece di «Pietre» nella 20;
- «portali blu» ovunque, mentre il glossario dice «portale lunare» e, per quello della Sfera, «portale
  rosso» (`glossario.md:29`, `97`); il diario scrive già «Attraversi un portale lunare»
  (`cronista.py:371`).

I testi nuovi dei dialoghi passano per `dialoghi.po` e per `tools/qa.py`, come prevede lo studio al
punto 1.5.4.

**L7. Oggetti di missione nei dialoghi: regola per tutti i listati nuovi.** Ogni scambio di oggetti
nelle proposte 15, 22 e 17, e nelle future quest della F6, prenda l'oggetto **dal portatore restituito
da `OBJINPARTY`** (`GIVE obj qual 0 VAR d3:235`) e non dall'attore 1. Il pagamento in oro resti invece
sull'Avatar, come fanno l'originale (`A041:81-85`) e la mod di Quenton. Lo studio usa `DELETE`
sull'Avatar dopo un controllo sulla compagnia, cioè lo schema difettoso di Shubin (L3).

**L8. Più partite: l'identità della partita.** Il cronista distingue le partite per **nome dell'Avatar**,
e ne apre una nuova solo quando la data torna al 4 luglio 161 (`cronista.py:12-15`, `103-106`,
`189-199`). Due campagne con lo stesso nome finiscono nello stesso diario. Un salvataggio della campagna
precedente, caricato dopo averne cominciata un'altra con lo stesso nome, finisce in quella nuova.
L'utente chiede statistiche **cumulative su più partite**: le proposte 27 e 29 hanno bisogno di
un'identità stabile, per esempio l'impronta della creazione del personaggio (nome, ritratto e
caratteristiche iniziali) registrata alla prima vista. Lo studio non ne parla.

**L9. La F7 non è nominata.** L'utente ha approvato una fase F7 di multigiocatore persistente. Lo studio
non dice quali proposte la preparano (27, 29, 13) e quali potrebbero ostacolarla. Basterebbe un
paragrafo.

**L10. Il progetto si muove mentre lo si studia.** Fra lo studio (10:29) e questa revisione sono cambiati
il cronista, l'API, il catalogo e tre pagine del portale (vedi §0). Prima di aprire ciascun
lotto conviene rileggere i file di `mappa/` e non fidarsi dei numeri di riga di un documento di studio.

---

## 5. Ordine di lavoro rivisto

1. **Lotto 0, subito.** Due verifiche brevi sull'originale: il portale lunare con Trammel in fase 0 (1)
   e l'aglio come unico cibo al bivacco (3).
2. **Lotto A, portale.** 5 (sostituisce i due interruttori esistenti), 1 (con la formula verificata e il
   calendario sul giorno del mese), 4, 6, 7 (con la W), 8a, 12 (senza aglio), 13 (estende l'esportazione
   del Quaderno), 26 (interrotto sui caricamenti).
3. **Lotto B, dialoghi.** 2, 14 (con il passo nuovo del catalogo), 15 (scena nel dialogo di Ariana), 22
   (portatore e condizione «posseduti»), poi 17 con l'elenco chiuso. Con loro le correzioni di L3,
   compresa Shubin. Chiavi di al massimo quattro caratteri. Se si tocca A005, collaudo di tutti
   i rami di Lord British.
4. **Lotto C, ScummVM dietro I2.** I2, 3 (con l'aglio), 9, 10, 11 (in `parse_token`, stile U7 come
   opzione), 24, 20.
5. **Lotto D, telemetria.** I1 corretta (C++, anello in `vivo.json`, `morti_sessione`, proprietario
   degli oggetti), poi 19, 23, 25 (a transizioni), 21 (un file per
   conversazione), 18.
6. **Lotto E.** 27 e 29 dopo L4 e L8; poi 28 (nella pergamena dei
   messaggi, come i libri), 30, 32. La 31 solo se riprogettata.

---

## 6. Verifiche eseguite (sola lettura)

- **Riferimenti**: ogni `file:riga` dello studio controllato due volte, alle 10:48 e alle 15 circa; la
  tabella del §0 riporta quelli spostati nel frattempo.
- **Portali lunari**: formula di `enter_moongate`, `Weather::get_moonstone`, `call_moonstone_get_loc` e
  `moonstone_get_loc` (Lua); giro del giorno a 28 (`GameClock::inc_day`); pietre iniziali associate ai
  santuari tramite `luoghi.json`.
- **Byte della partita nuova**: OBJLIST ricavata da LZDNGBLK dopo i cinque blocchi dei sotterranei
  (karma 75, combattimento 1, solitario 0xff, riposo 0, 4 luglio alle 8) e `SAVEGAME/OBJLIST` fornito
  (karma 81, nessun bit di dialogo acceso); `build/ul6/SAVEGAME/OBJLIST` identico a quello di `ul6/`.
- **Accenti nelle parole chiave**: parole evidenziate in `traduzione/dialoghi.po`, 32 occorrenze
  accentate su 1668 (22 parole diverse su 903), di cui 5 con l'accento nelle prime quattro lettere; per
  queste ho letto le liste di chiavi dei rispettivi PNG.
- **Bit di dialogo**: letture e scritture dei bit di 11, 13, 14, 15, 26, 41, 76, 146, 178 e 235 su
  tutti i listati di `src/converse/` e `mod/converse/`; condizioni `flag` del catalogo rigenerato sugli
  stessi PNG (compresi i passi `becchini`).
- **Scambi di oggetti nei dialoghi**: semantica di `OBJINPARTY`, `DELETE`, `GIVE` e `check_keywords` in
  `converse_interpret.cpp`; idioma del portatore in Sandy, Ephemerides, Mole e Pridgarm; difetto di
  Shubin.
- **Agende**: Ariana, Matt, Anya, Tiberius, Kenneth, Lord British, Whitsaber, Penumbra e l'Avatar in
  `personaggi.json`; tipo di lavoro letto dal dialogo (`converse.cpp:253`).
- **Stato degli oggetti in LZOBJBLK**: averi del mago da Glen (0x09), Runa dell'Onore (0x01); clavicembali
  a 383,402 e 288,393 in `oggetti_0.json`.
- **Karma nel motore**: tutte le chiamate a `player_subtract_karma`/`player_add_karma` negli script Lua;
  `ADDKARMA` (17 più la mod) e `SUBKARMA` (11 in 10 listati).
- **Reagenti**: `incantesimi.json` confrontato con `magic_init` di `L:magic.lua`, 80 incantesimi.
- **Lunghezza dei dialoghi**: build e originale a confronto (`CONVERSE.A/B` spacchettati con `u6lib`).
- **Scritture di ScummVM**: `FSNode::createWriteStream`, `DumpFile::open`, `LuaFileProxy`/`LuaFileRead`.
- **Portale**: interruttori di spoiler (`diario.php`, `traguardi.php`), esportazione del Quaderno,
  CSP (`web/.htaccess:29`), permessi di `privato/` nella cartella del sito.
- **Conteggi**: dialoghi con `DELETE` d'oro (81) e con `DATA` (67); soglie di karma 40/80 (16 listati).
