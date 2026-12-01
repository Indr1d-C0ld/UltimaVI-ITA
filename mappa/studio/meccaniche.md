# Meccaniche nuove, comodità ed extra

Studio per Ultima VI in italiano: il gioco (la ScummVM
di `scummvm-it/`) e il portale privato «Britannia». 24 settembre 2026.

In questo documento: **31 proposte** più **2 lavori abilitanti** (telemetria estesa e menu delle
comodità), ordinate per rapporto valore/impegno. Ogni scheda dice cosa si fa, perché sta bene in
Ultima VI, dove si implementa (file e riga del codice letto), il rischio,
l'impegno (S/M/L) e le dipendenze. Le affermazioni sul comportamento del gioco originale che non ho
potuto verificare sono segnate come «da verificare».

**Abbreviazioni dei percorsi** (tutti relativi alla radice del progetto):

- `N:` = `scummvm-it/engines/ultima/nuvie/` (albero già patchato: i numeri di riga sono quelli di oggi)
- `L:` = `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/`
- `src/converse/`, `mod/converse/`, `mappa/`, `traduzione/`, `tools/` come sono

**Scala.** Impegno: **S** = una sessione di lavoro, poche decine di righe e un collaudo;
**M** = due-quattro sessioni o più componenti (motore + cronista + pagina); **L** = lavoro lungo,
più componenti e collaudi. Valore: alto / medio / basso, pesato sui gusti
dell'utente (fedeltà a U6, italiano curato, portale come compagno di viaggio).

---

## 1. Le tre strade e i loro limiti

### 1.1 Dialoghi CONVERSE modificati

È la strada già collaudata: la quest di Quenton funziona (`traduzione/bug_originali.md:108-116`).
Un listato in `mod/converse/<ID>.u6s` prevale sull'originale (`tools/README.md`, «Correzioni (F3)»);
i testi nuovi si scrivono in inglese e passano per `dialoghi.po`.

Cosa si può fare, con gli strumenti che l'originale già usa:

- **Stato persistente**: 8 flag di dialogo per ciascuno dei 256 PNG, tenuti nel salvataggio
  (OBJLIST 0x17f1). Un dialogo può accendere o spegnere
  i bit di **un altro** PNG: Anya spegne il bit 5 di Ariana (`src/converse/A015_Anya.u6s:150`).
- **Oggetti**: `OBJINPARTY`, `HASOBJ`, `NEW`, `DELETE`, `GIVE`; **karma**: `ADDKARMA`, `SUBKARMA`;
  aritmetica con `ADD SUB MUL DIV` (`N:core/converse_interpret.h:33-110`).
- **Variabili del motore** lette dal dialogo: il **karma** è la variabile 0x14 (`N:core/converse.h:63`,
  impostata in `N:core/converse.cpp:244`; già letta da dieci dialoghi, per esempio
  `src/converse/A081_Tobatha.u6s:190`); il tipo di lavoro del PNG è la 0x20 (`converse.h:72`), che Anya
  usa per parlare solo quando è al banco (`A015_Anya.u6s:9`).

Limiti: un dialogo non posa oggetti sulla mappa e non sposta i PNG (le scene si raccontano, come quella
di Quenton); PNG nuovi richiederebbero slot di attore, agenda e voce CONVERSE nuovi, mai provati.

### 1.2 ScummVM (C++ nella patch, Lua in `ultima.dat`)

- Per l'uso degli oggetti il **Lua ha la precedenza sul C++** (`N:usecode/u6_usecode.cpp:245-253`,
  tabella `L:usecode.lua:73-76`): molte comodità si scrivono in Lua senza toccare il motore.
- Il Lua può leggere e scrivere OBJLIST nei salvataggi (`N:script/script.cpp:1041-1057`,
  `L:init.lua:361-419`), ma nessuno ha mappato quali byte di OBJLIST siano davvero liberi:
  **lo stato delle mod va nei flag di dialogo**.
- Opzioni: `config->value(...)` come fa lo stato dal vivo (`N:misc/live_state.cpp:98-99`); dal Lua
  `config_get_boolean_value` (`N:script/script.cpp:2410`).

### 1.3 Portale e cronista

Funzionano con tutto ciò che sta in `vivo.json`: posizione, ora e data, karma, compagnia con livello,
PF ed esperienza, flag di tutti i PNG, timer, pietre lunari, inventario
(`N:misc/live_state.cpp:114-156`).

Limiti da tenere presenti:

- l'azione `vivo` dell'API **toglie flag e inventario** dalla risposta (`mappa/web/api.php:255`): le
  funzioni che usano l'inventario (proposte 9, 12, 23) chiedono una nuova azione in sola lettura o un
  riassunto preparato dal cronista;
- il cronista gira come utente, `appunti.sqlite` lo scrive PHP (`api.php:30-51`): ciò che nasce nel
  gioco e deve diventare una nota passa per un file in `privato/` che la pagina importa.

### 1.5 Principi comuni

1. Ogni comodità ScummVM è un'**opzione** (lavoro abilitante I2), con una **modalità purista** che le
   spegne tutte. I dialoghi nuovi sono contenuto, non comodità: restano, ma non tolgono nulla all'originale.
2. **Il portale accompagna**: ciò che una comodità mostra in gioco il portale lo offre anche fuori dal
   gioco, quando si può (lune: 1 e 24; mappa: 7 e 32; diario: portale e 28).
3. Le quest nuove usano **PNG esistenti** e **bit liberi verificati** su tutti i listati.
4. Tono: frasi in inglese arcaico nel listato come quelle di Origin, poi traduzione nel registro del
   glossario (`traduzione/glossario.md`), controllo con `tools/qa.py`.

### 1.6 Da Ultima VII: cosa si porta e cosa no

| Comodità di Ultima VII | In Ultima VI oggi | Proposta |
|---|---|---|
| Conversazione con parole cliccabili | ScummVM ha già lo stile «U7» (`N:menus/gameplay_dialog.cpp:103`) | 11 (rifinitura) |
| Orologio da taschino, ora sempre a portata | meridiane e orologi dicono solo l'ora (`N:usecode/u6_usecode.cpp:2476-2488`) | 24, e 1 nel portale |
| Fame e pasti | U6 non ha fame: si mangia solo al bivacco (`N:core/timed_event.cpp:800-812`) | 3 e 12 al posto del «cibo automatico» |
| Portachiavi (Serpent Isle) | la chiave deve averla l'Avatar (`u6_usecode.cpp:452-456`) | 9 |
| Mappa di Britannia consultabile | nessuna mappa in gioco; la gemma mostra solo i dintorni | 32, e 7 nel portale |
| Pupazzo e finestre degli zaini, doppio clic | già in ScummVM (stile nuovo; `u6_usecode.cpp:681`) | nessuna |

---

## 2. Cose che ScummVM fa già (da non rifare)

| Funzione | Dove |
|---|---|
| Conversazione in stile Ultima VII con elenco di parole cliccabili (opzione «Converse style: U7 Style») | `N:menus/gameplay_dialog.cpp:103`; lettura dell'opzione `N:core/converse.cpp:737-750`; le `@parole` diventano pulsanti in `N:gui/widgets/converse_gump.cpp:363-387`; nome, lavoro e congedo già tradotti in `converse_gump.cpp:152-167` |
| Anche nella pergamena classica un clic sinistro su una parola la scrive e il destro la invia | `N:gui/widgets/msg_scroll.cpp:871-908` |
| 100 righe di pergamena da rileggere (PagSu/PagGiù) | `N:gui/widgets/msg_scroll.h:40`; azioni `MSG_SCROLL_UP/DOWN` in `N:metaengine.cpp` |
| Porte e forzieri si aprono da soli se **l'Avatar** ha la chiave, anche dentro una borsa | `N:usecode/u6_usecode.cpp:452-456`, `664-670`; ricerca nei contenitori `N:actors/actor.cpp:730-748` |
| Al bivacco la compagnia mangia da sé e un bardo della compagnia suona | `N:core/timed_event.cpp:775-824` |
| Salvataggi multipli, salvataggio automatico, miniatura e tempo di gioco | `N:files/nuvie_io_file.cpp:163-190` |
| «Usa oggetto per numero» esiste ma non è esposto ai tasti | `N:keybinding/key_actions.cpp:463-481`, `keys.cpp:129`, riga commentata in `N:metaengine.cpp:109` |

---

## 3. Telemetria: da cosa dipendono le proposte

**T0, esiste oggi.** I campi di `vivo.json` elencati in 1.3; nel cronista: luoghi, conosciuti, oggetti
chiave, passi percorsi, morti, resurrezioni, riposi, portali (`mappa/cronista.py:236-348`).

**T1, `vivo.json` esteso.**

| Campo nuovo | Dove |
|---|---|
| forza, destrezza, intelligenza di ogni membro | `Actor::get_strength/get_dexterity/get_intelligence` (`N:actors/actor.h:422-429`), da scrivere in `live_state.cpp:128-130` |
| punti magia e massimo | `get_magic`, `get_maxmagic` (`actor.h:450`, `465`) |
| stato: avvelenato, addormentato, paralizzato, protetto, incantato | `actor.h:356-373` |
| peso portato e massimo | `actor.h:655-658` |
| oggetti indossati (quarto valore nelle terne dell'inventario) | `Obj::is_readied` (`N:core/obj.h:147`) in `add_objects` (`live_state.cpp:71-81`) |
| vento | `Weather::get_wind_dir` |
| modalità di gruppo/solitario, combattimento | `Player::in_party_mode` (`N:core/player.h:90`), Lua `party_is_in_combat_mode` |

**T2, registro degli eventi del motore.** Un file JSONL accodato accanto a `vivo.json`
(stesso percorso di `live_state_path`, `live_state.cpp:47-54`), che il cronista importa. Punti di aggancio:

| Evento | Dove |
|---|---|
| nemico ucciso (tipo, da chi) | `L:actor.lua:1188` `actor_dead`; chi colpisce in `actor_hit` (1030-1156) |
| furto, guardie chiamate | `L:actor.lua:2268-2305` (karma -1 a 2284), `2312-2317` (-5) |
| compagno caduto, resurrezione, morte dell'Avatar | `L:actor.lua:1070`, `3701-3706`, `3717` |
| incantesimo lanciato, reagenti consumati | `L:magic.lua:39-52`; `N:core/magic.cpp:269-285` |
| pasto al bivacco (chi, che cosa) | `N:core/timed_event.cpp:800-812` |
| conversazione iniziata, domanda digitata, testo | `N:core/converse.cpp:292-349`, `400-411`, `415-423` |
| oro e oggetti dati o presi nei dialoghi, karma dei dialoghi | `N:core/converse_interpret.cpp:650-681` (NEW, DELETE, GIVE, ADDKARMA, SUBKARMA) |
| note suonate (proposta 20) | `N:usecode/u6_usecode.cpp:1528-1557` |

La sezione statistiche (studio a parte) si appoggia sugli stessi T0-T2.

---

## 4. Classifica

| # | Proposta | Dove | Impegno | Valore | Rischio | Dipende da |
|---|---|---|---|---|---|---|
| 1 | Lune e portali lunari dal vivo, con pianificatore | portale | S | alto | basso-medio | T0 |
| 2 | Penumbra, veggente del karma | dialoghi | S | alto | basso | — |
| 3 | Dispensa sicura: l'uovo di drago non si mangia al bivacco | ScummVM C++ | S | alto | basso | I2 |
| 4 | Mappa esplorata (il resto resta pergamena) | cronista + portale | S | alto | basso | T0, 5 |
| 5 | Livello di spoiler globale | portale | S | alto | basso | — |
| 6 | La Sfera delle Lune spiegata | portale | S | medio | basso | 5 |
| 7 | Sestante e sfera di cristallo sulla mappa | portale | S | medio | basso | T0 |
| 8 | «Nota dove sono» e segnalibri dal gioco | portale (+ ScummVM) | S | medio | basso | T0 |
| 9 | Portachiavi di compagnia (+ pagina «Chiavi») | ScummVM C++ (+ portale) | S | medio | basso | I2 |
| 10 | Reagenti di compagnia e «quali mancano» | ScummVM C++ | S | medio | medio | I2 |
| 11 | Parole cliccabili: rifinitura italiana | ScummVM C++ | S | medio | basso | — |
| 12 | Provviste, riposo e sbornia nel portale | portale | S | medio | basso | azione API |
| 13 | Esportazione: Cronaca dell'Avatar e copie di sicurezza | portale | S | medio | basso | — |
| 14 | Il premio di Glen (ripristino) | dialoghi | S | basso-medio | basso | — |
| 15 | Il silenzio di Matt (quest) | dialoghi | M | alto | medio | — |
| 17 | Il mondo si accorge di te (reazioni al karma e alle imprese) | dialoghi | M | alto | medio | — |
| 18 | «Cosa fare adesso» | catalogo + portale | M | alto | medio | 5 |
| 19 | Scheda della compagnia dal vivo | ScummVM + portale | M | alto | medio | T1 |
| 20 | Strumenti che suonano davvero, e «Stones» | ScummVM C++ | M | alto | medio | T2 |
| 21 | Registro delle conversazioni e «parole mai chieste» | ScummVM C++ + cronista + portale | M | alto | medio | T2 |
| 22 | Le rune restituite (Onore e Compassione) | dialoghi | S-M | medio | basso-medio | — |
| 23 | Calcolatore dei reagenti | portale | S | medio | basso | T1, azione API |
| 24 | Ora, calendario e lune in gioco | ScummVM C++ | S-M | medio | basso | I2 |
| 25 | Avvisi | portale | S-M | medio | basso | 1, 12, T1 |
| 26 | Tracciato del viaggio | cronista + portale | S-M | medio | basso | T0 |
| 27 | Galleria e confronto dei salvataggi | cronista + portale | M | medio | medio | — |
| 28 | Diario in gioco | ScummVM C++ + cronista | M | medio | medio | I2 |
| 29 | Confronto fra partite | portale | M | medio | basso | T0 (T2) |
| 30 | Botteghe: merci, prezzi e orari | estrazione + portale | M-L | medio | medio | — |
| 31 | I prezzi della virtù | dialoghi | M (pilota) / L | medio | medio | 30 |
| 32 | Mappa del mondo in gioco | ScummVM C++/Lua | L | medio | medio-alto | I2 |
| I1 | Telemetria estesa T1 e T2 | ScummVM + cronista | M | abilitante | medio | — |
| I2 | Menu «Comodità» e modalità purista | ScummVM C++ | S-M | abilitante | basso | — |

A parità di rapporto vengono prima le proposte senza dipendenze.

---

## 5. Schede

### 1. Lune e portali lunari dal vivo, con pianificatore

**Cosa.** Nel pannello «Dal vivo» della mappa: Trammel e Felucca disegnate nella fase del momento
(le tessere del cielo del gioco, 584-591: `N:views/sun_moon_strip_widget.cpp:138`, `145`); «i portali
blu sono aperti / chiusi»; «adesso un portale blu porta a: santuario di…». Sotto, un calendario dei
prossimi sette giorni di gioco con le finestre orarie per ciascuna destinazione («Per il santuario
del Valore: domani fra le 21 e le 23»), e la destinazione di chi entra adesso.

**Perché in U6.** I portali blu seguono le lune; chi ci giocava nel 1990 teneva un quaderno di fasi
e orari. È il compagno di viaggio che fa da astronomo.

**Dove.** Solo portale (JS), con una formula da replicare **esattamente** com'è nel motore:

- fasi: `TRAMMEL_PHASE 1.75`, `FELUCCA_PHASE 1.1666…` (`N:core/nuvie_defs.h:100-101`);
- chi vince e dove porta: `N:usecode/u6_usecode.cpp:2621-2640` (Trammel = arrotondato((giorno-1)/1,75)
  mod 8; Felucca = ((giorno-1) mod 9) − 1, minimo 0; posizione in cielo = ora ± 1 + 3·fase; vince la
  luna più vicina a 12; destinazione = pietra lunare `8 − fase`; con fase 0 nessuna destinazione,
  perché `get_moonstone(8)` è fuori tabella: `N:core/weather.cpp:71-76`);
- portali visibili se una delle due lune è fra le posizioni 5 e 19 (`Weather::is_moon_visible`,
  `N:core/weather.cpp:158-179`), e compaiono su tutte le pietre posate (`L:init.lua:432-447`);
- pietre: campo `pietre` di `vivo.json` (`live_state.cpp:142-148`);
- attenzione all'aritmetica C: all'ora 0 `hour - 1` dà −1, che diventa 255 nella variabile a 8 bit
  senza segno (`u6_usecode.cpp:2629`); il JS deve riprodurlo.

**Rischio.** Basso-medio: la formula è la ricostruzione di Nuvie e il sorgente stesso dubita della
fase di Felucca («my FELUCCA_PHASE may be wrong», `N:core/weather.cpp:170`). Va confrontata con l'originale
in tre-quattro date.
**Impegno.** S. **Dipende da.** T0; il livello di spoiler (5) può nascondere le destinazioni mai viste.

### 2. Penumbra, veggente del karma

**Cosa.** Penumbra, indovina di Moonglow e «figlia dell'eclissi» (`src/converse/A041_Penumbra.u6s:18-26`),
impara a leggere l'aura: nuova parola chiave (in italiano *aura, anima, virtù*), cinque monete come
per il mantra (`A041:71-86`), e la risposta nelle **stesse cinque fasce** della barra di ScummVM
(`N:gui/widgets/karma_bar.cpp:36-38`) e del portale (`mappa/cronista.py:29`): Via dell'ombra, Cammino
incerto, Viandante onesto, Sentiero della Virtù, Esemplare di Virtù. Aggiunge una conseguenza pratica
detta nel suo stile («sotto una certa luce i guaritori non ti curano senza offerta»: la soglia 40 è in
`A081_Tobatha.u6s:190` e negli altri guaritori). Alla visita successiva dice se l'aura è cresciuta o
calata: la fascia dell'ultima lettura si conserva in tre bit di Penumbra (ne usa solo il bit 0, `A041:7-9`).

**Perché in U6.** In Ultima IV il veggente Hawkwind diceva all'Avatar a che punto fosse; Ultima VI il
karma lo nasconde, ma lo commenta già in pochi punti con soglie 40/80 (altari:
`src/converse/B096_Justice.u6s:10-18`; Naxatilor: `B069_Naxatilor.u6s:29-35`). Porta dentro il
mondo ciò che dice la barra del karma. È la F5 già approvata.

**Dove.** `mod/converse/A041_Penumbra.u6s`: `KEYWORDS` nuovo; confronti `IF 20 VAR d3:20 LT EVAL`
e seguenti (variabile 0x14 = karma, `N:core/converse.h:63`); pagamento copiato dal mantra.
**Rischio.** Basso: opcode e variabili che l'originale usa già. **Impegno.** S.
**Dipende da.** Nulla. Il catalogo può aggiungere un passo o un traguardo sul nuovo bit di Penumbra.

### 3. Dispensa sicura: l'uovo di drago non si mangia al bivacco

**Cosa.** Al bivacco ognuno mangia il **primo cibo** che il motore trova, prima nel proprio zaino e
poi in quello degli altri (`N:core/timed_event.cpp:800-812` → `N:actors/u6_actor.cpp:1594-1608`). Fra i
cibi c'è l'**uovo di drago** (oggetto 417: `N:usecode/u6_object_types.h:139`, `N:core/u6_objects.h:383`),
che serve alla torta di Sandy e a Shubin (`src/converse/A075_Sandy.u6s:9`, `24`;
`B054_Shubin.u6s:91-94`): si può perdere un oggetto di missione senza accorgersene. Proposta: un ordine
di preferenza (cibo comune, poi dolci e miele, poi bevande), **mai** l'uovo di drago; il messaggio dice
che cosa si è mangiato («Iolo mangia una pagnotta»), come nei pasti di Ultima VII.

**Dove.** ScummVM C++: `TimedRest::eat` e una variante di `inventory_get_food` con priorità.
Dietro opzione (I2), accesa di default perché ripara un tranello, non cambia il gioco.
Il comportamento dell'originale **è da verificare** (uovo come unico cibo, poi bivacco).
**Rischio.** Basso. **Impegno.** S.

### 4. Mappa esplorata

**Cosa.** Opzione del portale «mostra solo ciò che hai visto»: le zone mai attraversate restano coperte
da una velatura di pergamena, livello per livello, e si scoprono man mano che l'Avatar cammina.
Protegge dagli spoiler la mappa completa dei sotterranei e rende il sito un vero diario di viaggio.

**Perché in U6.** La mappa di stoffa della scatola mostrava solo la superficie; i sotterranei li disegnava
il giocatore sulla carta a quadretti.

**Dove.** Cronista: a ogni stato segna i settori (per esempio blocchi di 8×8 caselle) entro il raggio di
vista, nella memoria della partita come gli altri insiemi (`mappa/cronista.py:103-122`); una bitmap per
livello (superficie: 128×128 blocchi = 2 KB). I salti (portali, teletrasporti) non scoprono il tragitto:
il cronista li distingue già (`cronista.py:249-256`). Portale: uno strato Leaflet sopra le tessere
(`mappa/web/assets/app.js`, `impostaLivello`, riga 52) e un'azione di sola lettura come `cronaca`
(`api.php:259-282`).
**Rischio.** Basso. **Impegno.** S. **Dipende da.** T0; si integra con 5.

### 5. Livello di spoiler globale

**Cosa.** Un'impostazione unica (Nessuno / Prudente / Tutto) che governa: strati della mappa (oggetti,
uova, segreti), mappa esplorata (4), sintesi delle missioni, traguardi segreti (campo `segreto` del
catalogo), destinazioni dei portali (1, 6), indizi (18), manuale e ricettario.

**Dove.** Portale; il valore sta nel database degli appunti (tabella di impostazioni accanto a `spunte`,
`api.php:47-50`), così vale su tutti i dispositivi dell'utente.
**Rischio.** Basso. **Impegno.** S (un filtro per pagina).

### 6. La Sfera delle Lune spiegata

**Cosa.** Nel portale, la griglia delle caselle intorno all'Avatar in cui si evoca il portale rosso, con
il nome della destinazione in ciascuna e un clic per vederla sulla mappa. Appare solo dopo aver
ottenuto la Sfera e averne chiesto a Lord British (bit 0x20 di Lord British:
`N:usecode/u6_usecode.h:38`; il cronista lo usa già).

**Perché in U6.** È la tabella che ogni Avatar si compilava a tentativi, con i punti in cui si finiva
nella Terra dei Gargoyle.

**Dove.** Destinazioni da `red_moongate_tbl` (`N:usecode/u6_usecode.cpp:91-122`, già copiata in
`mappa/cronista.py:42-46`); casella → indice da `use_orb` (`u6_usecode.cpp:1095-1108`: indice =
px + 5·py con px = 3 + Δx, py = 2 + Δy; 12-14 non portano da nessuna parte). Nomi dai luoghi più vicini
(`web/dati/luoghi.json`).
**Da verificare.** Nuvie riproduce la tabella dell'originale, ma `px` arriva a 5 e la colonna 5 di una riga dà lo stesso indice della colonna 0 della riga
dopo (`u6_usecode.cpp:1095-1105`).
**Rischio.** Basso. **Impegno.** S. **Dipende da.** 5.

### 7. Sestante e sfera di cristallo sulla mappa

**Cosa.** Il portale mostra la posizione come la leggerebbe il sestante («42° N, 13° E») e, cliccando
un punto della mappa, le coordinate da digitare nella sfera di cristallo per vederlo in gioco.

**Dove.** Conversioni prese dal motore: sestante `N:usecode/u6_usecode.cpp:2317-2352` (superficie: x/8 e
y/8 con zero a 38 e 45; Terra dei Gargoyle: /2); sfera di cristallo `1463-1524` (y = lat·8 + 360,
x = lon·8 + 304, limiti −44..80 e −37..88). Nel riquadro `#coordinate` che la mappa ha già.
**Rischio.** Basso. **Impegno.** S.

### 8. «Nota dove sono» e segnalibri dal gioco

**Cosa.** (a) Nel portale un pulsante «Nota dove sono» che apre il modulo della nota già posizionato
sull'Avatar (livello, x, y dal vivo) con data e ora di gioco nel testo. (b) In ScummVM un tasto
«Segnalibro» che annota la posizione in un file; alla prima apertura della mappa le note in attesa
compaiono da confermare, con il tag «dal gioco».

**Perché in U6.** Il quaderno accanto al 486, senza alzare gli occhi dal gioco.

**Dove.** (a) `app.js` (modulo delle note: `apriModulo` 288, pulsante 307) più lo stato `vivo`
(`api.php:246-257`). (b) Azione nuova: tabella `N:metaengine.cpp:57-110`, `N:keybinding/keys.cpp:80-140`,
funzione in `key_actions.cpp`; file accanto a `vivo.json` (`live_state.cpp:47-54`). L'import lo fa la
pagina con l'azione esistente `appunto_salva` (`api.php:139-168`), perché `appunti.sqlite` è di PHP.
**Rischio.** Basso. **Impegno.** S.

### 9. Portachiavi di compagnia (e pagina «Chiavi»)

**Cosa.** Una porta o un forziere chiusi si aprono se la chiave giusta ce l'ha **chiunque** della
compagnia, non solo l'Avatar, e il messaggio dice di chi era («aperta con la chiave di Iolo»). Nel
portale, una pagina «Chiavi»: per ogni chiave nello zaino, le porte e i forzieri che apre, sulla mappa.

**Perché in U6.** Il portachiavi di Serpent Isle; in U6 le chiavi finiscono sparse negli zaini dei compagni.

**Dove.** ScummVM C++: `use_door` (`N:usecode/u6_usecode.cpp:453`) e `use_container` (`665`) cercano solo
in `player->get_actor()`; basta `Party::get_obj(OBJ_U6_KEY, quality, true)` o `who_has_obj` per il nome
(`N:core/party.cpp:538-555`). Portale: oggi `oggetti_N.json` non porta la **qualità** (che è ciò che
accoppia chiave e porta, `u6_usecode.cpp:453`) né il fotogramma che dice se la porta è chiusa a chiave
(`N:usecode/u6_usecode.h:94-96`): `q` è la quantità (`mappa/strumenti/genera_dati.py:163`). Va aggiunto
un campo `qual` (e `f`) per porte, forzieri e chiavi.
**Rischio.** Basso (solo aprire; chiudere resta manuale). **Impegno.** S. **Dipende da.** I2.

### 10. Reagenti di compagnia e «quali mancano»

**Cosa.** (a) Quando manca un reagente il gioco dice quali («Mancano: perla nera, cenere sulfurea»)
invece del solo «Niente reagenti». (b) Opzione: chi lancia attinge ai reagenti di un compagno accanto.

**Dove.** `N:core/magic.cpp:252-263` (controllo solo sull'incantatore con `inventory_has_object`) e
`272-278` (consumo); i nomi dei reagenti sono già in `magic.cpp:67-68`; per (b) `Party::get_obj`.
**Rischio.** Medio per (b), che tocca l'equilibrio: limitarlo ai compagni entro una casella
e spegnerlo nella modalità purista. (a) è a rischio zero. **Impegno.** S. **Dipende da.** I2.

### 11. Parole cliccabili: rifinitura italiana

**Cosa.** Lo stile «U7» esiste già (sezione 2). Tre ritocchi:

1. predefinito «U7 Style» per la variante italiana (oggi il predefinito è `default`:
   `N:conf/configuration.cpp:425`), sempre modificabile dalle opzioni;
2. le parole **già chieste** a quel PNG in un colore più spento (insieme per PNG tenuto dalla
   `ConverseGump`, che oggi azzera l'elenco a ogni dialogo: `converse_gump.cpp:139-150`);
3. accentate: al clic si scartano i caratteri non alfanumerici (`converse_gump.cpp:371-375`, `738`;
   `msg_scroll.cpp:893`) e le accentate sono codificate come `[ ] | { _ =` (`tools/README.md`, tabella
   dei glifi). Ho controllato `dialoghi.po`: nessuna delle 2766 liste di parole chiave ha accenti nelle
   prime quattro lettere, ma 5 parole evidenziate su 947 li hanno (*tè, Papà, salì, gagé, andà*) e con
   il clic diventano più corte della chiave. Soluzione: al clic la vocale accentata diventa la vocale
   semplice; **da verificare** parola per parola sulle liste di chiavi dei rispettivi PNG.

**Rischio.** Basso. **Impegno.** S.

### 12. Provviste, riposo e sbornia nel portale

**Cosa.** Un riquadro «Provviste» nel pannello dal vivo: razioni e altri cibi (distinguendo bevande e
uovo di drago), quanti bivacchi bastano per la compagnia di adesso; «il riposo tornerà a curare fra N
ore» (il bivacco cura solo se il contatore è a 0 e lo porta a 12: `N:core/timed_event.cpp:747`, `767`);
livello di ebbrezza.

**Dove.** `riposo` e `alcol` sono già in `vivo.json` (`live_state.cpp:119`);
elenco dei cibi da `N:usecode/u6_object_types.h:123-140`; inventario: vedi 1.3 (azione API).
**Rischio.** Basso. **Impegno.** S.

### 13. Esportazione: Cronaca dell'Avatar e copie di sicurezza

**Cosa.** Una pagina stampabile «Cronaca dell'Avatar» per partita (diario, missioni, traguardi, in stile
pergamena con i font del gioco), esportabile in Markdown; copia di sicurezza in JSON di note, disegni e
spunte; le note della mappa in GeoJSON.

**Dove.** Portale: dati già esposti dalle azioni `cronaca` (`api.php:259-282`), `appunti` e `disegni`;
una pagina con regole `@media print`.
**Rischio.** Basso. **Impegno.** S.

### 14. Il premio di Glen (ripristino)

**Cosa.** Se si porta la pala a Mole, lui accende in un colpo i bit 2-6 di Glen
(`src/converse/B079_Mole.u6s:131-135`), e il bit 6 è proprio quello che fa saltare il discorso della
ricompensa di Glen, gli averi del mago morto (`B047_Glen.u6s:10-14`; `mappa/ricerca/revisione.md`,
voce 22). Basta togliere `SETF d3:146 EVAL d3:6 EVAL` (`B079:135`): Glen, trovato acceso il bit 5 di
Mole, ringrazia e concede la ricompensa come previsto.

**Dove.** `mod/converse/B079_Mole.u6s`. **Rischio.** Basso. **Impegno.** S.

### 15. Il silenzio di Matt (quest)

**Cosa.** Anya, alla Taverna del Cinghiale Blu, chiede all'Avatar un incantesimo che ridia l'udito al
marito Matt, sordo e muto da un incidente d'infanzia; il «sì» oggi non registra nulla e nessun dialogo
ha un seguito (`src/converse/A015_Anya.u6s:46-61`, `152-164`; `traduzione/bug_originali.md:139`).
Si chiude il filo nello stile di Quenton, sul tema della **Compassione**, la virtù di Britain e della
runa custodita dalla loro figlia Ariana. Nessuna magia guarisce Matt: la musica gli arriva dalle mani.

| Passo | Chi | Quando | Che cosa succede | Stato |
|---|---|---|---|---|
| 1 | Anya (A015) | «sì» alla richiesta | «Oh, grazie!» come oggi, ma resta segnato | bit 1 di Anya |
| 2 | Tiberius, guaritore presso Britain (A026, a 355,362) | bit 1 di Anya; parola *udito, sordo, Matt* | nessun incantesimo del Compendio rende ciò che si è perso da bambini; «eppure ho visto sordi ballare alle feste: il tamburo lo sentono nelle ossa» | bit 2 di Anya |
| 3 | Kenneth, bardo del Conservatorio e maestro di Ariana (A011, già in `mod/converse/`) | bit 2 | spiega come: lo strumento posato sul tavolo, le mani sul legno; «ma deve suonare lei» | bit 3 di Anya |
| 4 | Ariana (A013) | bit 3 | si schermisce («non sono ancora brava», eco di `A013:65`); l'Avatar la incoraggia (`ASKC` s/n) | bit 1 di Ariana |
| 5 | Matt (A014) | bit 1 di Ariana | la scena, raccontata: il liuto sul tavolo, le mani di Matt sulla cassa, il tempo battuto sul legno, un segno che vuol dire «grazie» | bit 1 di Matt; `ADDKARMA 5` |
| 6 | Anya | bit 1 di Matt | ringrazia; regala una torta (`NEW` dell'oggetto 131, come in `A015:296`) | bit 4 di Anya; `ADDKARMA 5` |

Chi aveva risposto «no» (`SUBKARMA 5`, `A015:162`) può ripensarci: la parola *Matt* ripropone la
domanda. Karma totale +10, come Quenton (`mod/converse/A091_Quenton.u6s`, `ADDKARMA d3:10`).

**Bit liberi, verificati su tutti i listati** (`src/converse/` e `mod/converse/`): Anya usa solo il
bit 0 proprio; Matt solo il bit 0; Ariana usa 0, 4, 5, 6, 7 (`A013_Ariana.u6s:5-120`); Tiberius e
Kenneth solo il bit 0. Nessun altro dialogo legge i bit di Anya o di Matt.

**Perché in U6.** Il gioco ha lasciato il filo aperto come quello di Quenton; la soluzione non è una
magia nuova ma un gesto, e intreccia il bit della promessa di Ariana («tornerai a sentirmi suonare?»,
`A013:65-79`).

**Dove.** `mod/converse/A015_Anya.u6s`, `A014_Matt.u6s` (oggi chiude sempre con `BYE`: serve un ramo
all'inizio), `A013_Ariana.u6s`, `A026_Tiberius.u6s`, `A011_Kenneth.u6s`; nel catalogo una missione
secondaria con sei passi di tipo `flag` (già gestito dal cronista, `cronista.py:167-169`).
**Rischio.** Medio: cinque dialoghi, testi da scrivere bene, parole chiave nuove distinte
entro 4 lettere (`tools/README.md`, regole); collaudo come per Quenton. Anya parla solo
quando è al lavoro (`A015:9-15`): va detto nel diario. **Impegno.** M.

### 17. Il mondo si accorge di te

**Cosa.** Una quindicina di PNG salutano diversamente secondo la fascia di karma e le imprese:
Lord British; Dupre, Iolo e Shamino con una battuta quando il karma cala sotto 40 («la gente comincia a
mormorare, Avatar»); il locandiere e le botteghe di Britain; Marney dopo la pace di Quenton (bit 5 di
Quenton, `mod/converse/A091_Quenton.u6s:6`); Anya e Ariana dopo Matt (15); Whitsaber dopo la runa (22).
È la F6 già approvata.

**Perché in U6.** Origin lo fa già, ma in pochi punti: altari (`B096_Justice.u6s:10-18`), Naxatilor
(`B069:29-35`), Gherick (`B053_Gherick.u6s:66`), guaritori (`A081:190`). Si estende un gesto esistente;
i compagni che commentano sono di Ultima VII.

**Dove.** `mod/converse/`: nel saluto `IF 20 VAR d3:40 LT EVAL … ELSE … ENDIF` e test di flag di altri
PNG (come `A015:80`). Le guardie no: il dialogo B103 gira su un attore temporaneo (`revisione.md`,
voce 28).
**Rischio.** Medio: tono e quantità di testo (tutto da scrivere e tradurre).
**Impegno.** M.

### 18. «Cosa fare adesso»

**Cosa.** Per ogni missione aperta il prossimo passo non compiuto, con un indizio a tre gradi (vago,
chiaro, esplicito) secondo il livello di spoiler; in cima ciò che si può fare **adesso** (PNG presente
a quest'ora secondo l'agenda, luogo vicino all'Avatar).

**Dove.** Il catalogo ha per ogni passo `id, testo, condizione, fonte`
(`mappa/web/dati/catalogo.json`: 30 missioni) ma nessun indizio: servono i campi `indizi` (tre testi)
e `dove` (luogo o PNG) per passo, scritti dai listati già citati nella `fonte`. Passi compiuti: tabella
`passi` (`cronista.py:350-362`); agende: `personaggi.json` e `oraAttivita` (`app.js:107-113`).
**Rischio.** Medio: qualità degli indizi, spoiler. **Impegno.** M (soprattutto redazione).
**Dipende da.** 5.

### 19. Scheda della compagnia dal vivo

**Cosa.** Per ogni membro: ritratto (`web/assets/u6/ritratti/NNN.png`), livello, PF, punti magia,
forza, destrezza, intelligenza, esperienza, stato (avvelenato, addormentato…), oggetti indossati e peso
portato; con PF bassi o veleno il ritratto si incornicia di rosso, come la pergamena del gioco.

**Dove.** T1 (sezione 3): poche righe in `live_state.cpp:128-130`.
**Rischio.** Medio. **Impegno.** M. **Dipende da.** T1.

### 20. Strumenti che suonano davvero, e «Stones»

**Cosa.** In ScummVM arpa, liuto, flauto di Pan, clavicembalo e xilofono restano muti: i tasti 0-9
producono solo un avviso di debug (`N:usecode/u6_usecode.cpp:1528-1557`, con il FIXME dichiarato).
Eppure il gioco insegna la notazione («un numero per ogni nota», `src/converse/A066_Gwenno.u6s:70-90`)
e Selganor chiede *Stones* in numeri, 678987 8767653 (`A064_Selganor.u6s:150-157`). Proposta: le note
suonano; se il cronista (T2) riconosce la sequenza di *Stones*, scatta un traguardo.

**Dove.** C++: `play_instrument`; il suono con `PCSpeakerFreqStream(frequenza, durata)`, già nel motore
(`N:sound/decoder/pc_speaker_stream.h:74-81`), o con note AdLib. Le frequenze vanno **misurate
nell'originale**.
**Rischio.** Medio (tempi, suono).
**Impegno.** M. **Dipende da.** T2 per il traguardo.

### 21. Registro delle conversazioni e «parole mai chieste»

**Cosa.** In ScummVM ogni dialogo finisce in un registro: PNG, data reale e di gioco, domande digitate,
risposte. Nel portale una pagina «Conversazioni» (per PNG, ricerca a testo pieno, collegamenti al diario
e all'album) e l'elenco delle **parole evidenziate lette ma mai chieste**: il «di cosa non ho ancora
domandato» che in U6 si teneva a memoria.

**Dove.** `Converse::start` (`N:core/converse.cpp:292-349`) apre la voce con il numero del PNG;
`Converse::print` (`415-423`) e `Converse::input` (`400-411`) accodano testo e domande a un file JSONL
accanto a `vivo.json`; il cronista lo importa in una tabella nuova di `cronaca.sqlite`, decodificando le
accentate (`traduzione/charset.tsv`) e togliendo i comandi `@` e `*`.
**Rischio.** Medio (volume: qualche MB a partita). **Impegno.** M. **Dipende da.** T2.

### 22. Le rune restituite (Onore e Compassione)

**Cosa.** Lord Whitsaber dice che chi prende la Runa dell'Onore la restituirà per onore, ma nessun
dialogo lo verifica (`src/converse/A076_Whitsaber.u6s:61-67`; `revisione.md`, voce 26); Anya raccomanda
di non perdere la runa della figlia (`A015_Anya.u6s:86-89`). Nuove risposte: con la runa (247 per
l'Onore, 243 per la Compassione, `A013_Ariana.u6s:121`) nella compagnia, Whitsaber o Ariana la prendono
in custodia (`DELETE`), karma la prima volta; se servisse di nuovo la ridanno a richiesta (`GIVE`).

**Attenzioni.** Un dialogo non può sapere se il santuario è già liberato: il bit 0 degli altari si
azzera a fine giro (`mappa/ricerca/meccaniche.json`, «dubbi»); perciò il PNG avverte e restituisce.
Il finale chiede le otto pietre lunari nel Cubo, non le rune (`N:usecode/u6_usecode.cpp:784-818`,
controllo `moonstone_check`): **da confermare nell'originale**. Il passo «otto rune» del catalogo resta compiuto
(il cronista è monotono).

**Dove.** `mod/converse/A076_Whitsaber.u6s` (usa i bit 0, 2, 3: liberi 1 e 4-7), `A013_Ariana.u6s`
(liberi 1-3, uno già preso da 15). **Rischio.** Basso-medio. **Impegno.** S-M.

### 23. Calcolatore dei reagenti

**Cosa.** Nella pagina Incantesimi, accanto a ogni formula: quante volte la si può lanciare con i
reagenti della compagnia e con quelli del solo incantatore, punti magia compresi; «lista della spesa»
per N lanci e, con 30, dove comprare.

**Dove.** Reagenti per incantesimo in `web/dati/incantesimi.json`; reagenti = oggetti 65-72
(`N:core/u6_objects.h:97-104`) nell'inventario; costo in PM = cerchio (`N:core/magic.cpp:239-247`).
**Rischio.** Basso. **Impegno.** S. **Dipende da.** T1 (PM), azione API.

### 24. Ora, calendario e lune in gioco

**Cosa.** Guardando un orologio o una meridiana il gioco dice anche la data e le fasi delle due lune e,
se i portali sono aperti, dove portano; un tasto «Che ora è?» fa lo stesso senza oggetto (l'orologio da
taschino di Ultima VII).

**Dove.** `look_clock` (`N:usecode/u6_usecode.cpp:2476-2488`, oggi stampa solo l'ora) e una funzione
comune con il calcolo di `enter_moongate` (`2621-2640`); nuova azione di tastiera come in 8.
**Rischio.** Basso. **Impegno.** S-M. **Dipende da.** I2.

### 25. Avvisi

**Cosa.** Notifiche del browser, o un campanello nella testata, per ciò che interessa: Lord British è
sul trono (8-12 e 14-18: `L:actor.lua:3708-3715`) mentre sei al castello; eclissi in corso (timer 15,
`N:core/game_clock.h:42`); portale blu aperto verso la meta segnata (1); riposo di nuovo curativo (12);
PF bassi o veleno (T1); sessione lunga. Ciascun avviso si accende e si spegne.

**Dove.** Portale JS (API Notification, nessuna risorsa esterna: compatibile con la CSP del sito,
`mappa/LEGGIMI.md`, «Sicurezza»). Funziona a pagina aperta.
**Rischio.** Basso. **Impegno.** S-M.
**Dipende da.** 1, 12, T1.

### 26. Tracciato del viaggio

**Cosa.** Il percorso di ogni sessione disegnato sulla mappa, un colore per sessione, i salti (portali,
navi, mongolfiera) come archi tratteggiati; base per la mappa di calore della sezione statistiche.

**Dove.** Cronista: oggi calcola solo la distanza (`cronista.py:249-254`); basta campionare la posizione
ogni tot caselle in una tabella `percorso`. Portale: polilinea Leaflet.
**Rischio.** Basso. **Impegno.** S-M.

### 27. Galleria e confronto dei salvataggi

**Cosa.** Per ogni salvataggio (gli slot di ScummVM, con miniatura e tempo di gioco) una
scheda: data reale e di gioco, luogo con anteprima della mappa, karma, compagnia, livelli, missioni
compiute; il confronto fra due salvataggi dice che cosa è cambiato.

**Dove.** I salvataggi ScummVM contengono tutta OBJLIST (`N:save/save_game.cpp:386-389`) e in coda
l'intestazione estesa con miniatura e tempo di gioco (`N:files/nuvie_io_file.cpp:189` →
`scummvm-it/engines/metaengine.cpp:194-215`). Un lettore Python nel cronista, che gira come l'utente e
vede la cartella dei salvataggi, prepara un riassunto in `privato/`. Le posizioni dei dati in OBJLIST
sono in `mappa/ricerca/meccaniche.json` («tracce»).
**Rischio.** Medio: prima di OBJLIST il salvataggio ha blocchi di lunghezza variabile
(`save_game.cpp:373-386`), il lettore va scritto e collaudato. **Impegno.** M.

### 28. Diario in gioco

**Cosa.** Un tasto apre il diario dentro il gioco: le ultime pagine della cronaca (luoghi, incontri,
passi di missione) e le missioni aperte. Il quaderno che il giocatore teneva accanto al computer,
portato nel mondo. È la F5 già approvata.

**Dove.** Il cronista scrive un testo già impaginato in `privato/` (accentate codificate come nel font,
`traduzione/charset.tsv`); ScummVM lo legge e lo mostra con `ViewManager::open_scroll_gump`
(`N:views/view_manager.h:144`; stesso percorso della funzione Lua `display_text_in_scroll_gump`,
`N:script/script.cpp:4698-4708`, che nello stile originale scrive nella pergamena dei messaggi).
**Rischio.** Medio (impaginazione 8×8, lunghezza).
**Impegno.** M. **Dipende da.** I2.

### 29. Confronto fra partite

**Cosa.** Più partite affiancate: tempi reali e di gioco delle grandi tappe (prima runa, otto rune,
pietre lunari, finale), karma nel tempo, traguardi in comune e diversi, primati personali.

**Dove.** `cronaca.sqlite` ha già partite, passi e traguardi con date reali e di gioco
(`cronista.py:50-63`). Si fonde con la sezione statistiche (studio a parte).
**Rischio.** Basso. **Impegno.** M. **Dipende da.** T0; T2 per i dettagli.

### 30. Botteghe: merci, prezzi e orari

**Cosa.** Una pagina e uno strato della mappa: chi vende che cosa, a che prezzo, dove e a che ora è al
banco; filtri (reagenti, cibo, armi, incantesimi); segnala le stranezze di prezzo (la lana: Charlotte la
compra a 10, Aurendir la vende a 5, `revisione.md`, voce 13).

**Dove.** Estrazione dai listati: 81 dialoghi tolgono oro (`DELETE` dell'oggetto 88) e 67 hanno tabelle
`DATA` (conteggio su `src/converse/`); le tabelle sono eterogenee (Anya: prezzi in `L024` e merci in
`L025`, `A015_Anya.u6s:432-437`, mentre la torta ha il prezzo scritto nel testo e nel codice,
`277-289`) → estrazione semiautomatica e revisione a mano, come per il catalogo. Orari: `agenda` di
`personaggi.json`.
**Rischio.** Medio (errori di estrazione). **Impegno.** M-L.

### 31. I prezzi della virtù

**Cosa.** Chi è «Esemplare di Virtù» (karma ≥ 80) ha uno sconto del 10% nelle botteghe; sotto 20 alcuni
mercanti delle città della virtù rifiutano o ricaricano. Prima un pilota a Britain (Anya e tre-quattro
botteghe), poi eventualmente il resto.

**Dove.** `mod/converse/`: dopo la lettura del prezzo (per Anya `ASSIGN d2@L024 4 VAR DATA`,
`A015_Anya.u6s:199`) una riga `IF 20 VAR d3:80 GE EVAL` con `MUL`/`DIV` (`converse_interpret.h:40-41`);
dove il prezzo è scritto nel testo (la torta) vanno ritoccati testo e codice.
**Rischio.** Medio: equilibrio economico, coerenza con 30. **Impegno.** M il pilota, L tutto.
**Dipende da.** 30 (per sapere dove toccare).

### 32. Mappa del mondo in gioco

**Cosa.** Una carta di Britannia consultabile in gioco con la posizione dell'Avatar. Sulla domanda «il
Vortice? la sfera?»: la **Sfera delle Lune** apre portali rossi e il **Cubo del Vortice** è l'oggetto del
finale, nessuno dei due è una mappa; il candidato più naturale è la **sfera di cristallo**, che già
mostra un luogo lontano a partire da latitudine e longitudine (`N:usecode/u6_usecode.cpp:1463-1524`,
`WizardEyeEffect`): con l'opzione, al posto delle coordinate si sceglie il punto su una carta. Per una
mappa sempre disponibile: una «Mappa di Lord British», pergamena (oggetto 152) con una qualità riservata
che in ScummVM, usata, apre la carta (Lua: `L:usecode.lua:73-84`, con un controllo sulla qualità).

**Dove.** Il motore ha già la vista d'insieme della gemma, ma su 48×48 caselle (`PeerEffect`,
`N:core/effect.h:646-665`; gemma `u6_usecode.cpp:2893-2910`; Lua `peer_effect`, `script.cpp:3750-3760`):
la carta del mondo è una finestra nuova, con un'immagine preparata dalla build dalle tessere del
portale (`mappa/strumenti/genera_tessere.py`), da tenere privata in `ultima.dat`.
*Nota dell'8/10/2026 (F6):
i riferimenti Lua sopra oggi sono `L:usecode.lua:64-67` (la tabella), `69-75` (`has_usecode`) e
`77-87` (`use_obj`).*
**Rischio.** Medio-alto.
**Impegno.** L. **Dipende da.** I2.

### I1. Telemetria estesa (abilitante)

T1 e T2 come nella sezione 3. T1 è una ventina di righe in `live_state.cpp`. T2 aggiunge una funzione Lua (per esempio
`telemetria(tipo, ...)`) che accoda una riga al file degli eventi, e le chiamate nei punti elencati.
Il cronista importa, deduplica e somma. **Impegno.** M.

### I2. Menu «Comodità» e modalità purista (abilitante)

Una finestra «Comodità» dal menu di gioco (`N:menus/game_menu_dialog.h:37`) invece di allungare ancora le
Opzioni di gioco, già allargate per lo stato dal vivo (`N:menus/gameplay_dialog.cpp`, righe aggiunte dalla
patch). Ogni voce è una chiave `config/ultima6/qol_*` letta con `config->value` (come
`live_state.cpp:99`) o dal Lua con `config_get_boolean_value`; un interruttore «modalità purista» le
spegne tutte. Voci tradotte con `u6it_gui.tab` come il resto dell'interfaccia. **Impegno.** S-M.

---

## 6. Idee scartate o rinviate

| Idea | Perché no (per ora) |
|---|---|
| Fame e «cibo automatico» alla Ultima VII | U6 non ha fame: il cibo serve solo al bivacco, dove cura chi ha mangiato (`N:core/timed_event.cpp:747-757`) e si consuma già da sé (`800-812`). Al suo posto 3 e 12. |
| PNG o creature nuove per le quest | servirebbero slot di attore, agenda e voce CONVERSE nuovi, mai provati; le quest usano PNG esistenti, come Quenton. |
| Prezzi di mercato per scarsità | servirebbe stato nuovo nei salvataggi e toccherebbe 81 dialoghi; lontano dal carattere di U6. Resta 31. |
| Byte nuovi in OBJLIST per lo stato delle mod | quali siano liberi non è documentato; i flag di dialogo bastano. |
| Salvataggio automatico | ScummVM lo ha già (`N:files/nuvie_io_file.cpp:163-176`). |
| Archivio delle schermate, ritratti sostitutivi, album dei personaggi | trattati in `studio/aggiunte_utente.md`; qui non si ripetono. |
| Sezione statistiche | studio dedicato; qui solo le dipendenze T0-T2 e 26, 29. |

---

## 7. Ordine di lavoro proposto

1. **Lotto A, portale senza rischi per il gioco:** 5, 1, 4, 6, 7, 8a, 12, 13, 26. Unica verifica
   richiesta: la formula delle lune sull'originale (1).
2. **Lotto B, dialoghi, con collaudo come Quenton:** 2, 14, 15, 22, poi 17.
   Una sola build, un aggiornamento del catalogo (nuova missione, nuovi passi) per il diario.
3. **Lotto C, comodità ScummVM dietro I2:** I2, 3, 9, 10, 11, 24, poi 20.
4. **Lotto D, telemetria:** I1, poi 19, 23, 25, 21, 18.
5. **Lotto E, lavori lunghi:** 27, 28, 29, 30, 31, 32.

---

## 8. Fonti lette

- `mappa/LEGGIMI.md`, `tools/README.md`, `traduzione/bug_originali.md`, `mappa/ricerca/revisione.md`,
  `mappa/ricerca/meccaniche.json` (tracce e dubbi), `mappa/web/dati/catalogo.json` (struttura),
  `personaggi.json`, `oggetti_*.json`, `incantesimi.json`, `nomi_oggetti.json`, `luoghi.json`.
- `mappa/cronista.py` (per intero), `mappa/web/api.php`,
  `mappa/web/index.php`, `mappa/web/assets/app.js` (funzioni), `mappa/strumenti/genera_dati.py`
  (esportazione degli oggetti), `gioca.sh`.
- Dialoghi: `A015_Anya`, `A014_Matt`, `A013_Ariana` (parti), `A041_Penumbra`, `A006_Nystul`,
  `A028_Arty`, `A076_Whitsaber` (parti), `B047_Glen`, `B079_Mole` (parti), `A064_Selganor` (parti),
  `A066_Gwenno` (parti), `B096_Justice`, `B069_Naxatilor` e `B053_Gherick` (parti); `mod/converse/`
  (intestazioni) e `A091_Quenton` per intero; ricerche mirate su tutti i 200 listati (uso dei flag,
  variabile del karma, uovo di drago, strumenti, oro).
- ScummVM/Nuvie: `misc/live_state.cpp`, `gui/widgets/karma_bar.cpp`, `core/converse.cpp`,
  `core/converse_interpret.{h,cpp}` (opcode, parole chiave), `gui/widgets/converse_gump.cpp`,
  `gui/widgets/msg_scroll.{h,cpp}`, `usecode/u6_usecode.{h,cpp}` (porte, chiavi, contenitori, sfera,
  portali, sestante, sfera di cristallo, orologio, strumenti, gemma, cubo), `core/timed_event.cpp`
  (bivacco), `actors/u6_actor.cpp`, `actors/actor.{h,cpp}`, `core/party.cpp`, `core/magic.cpp`,
  `core/weather.cpp`, `views/sun_moon_strip_widget.cpp`, `core/book.cpp`, `save/save_game.cpp`,
  `files/nuvie_io_file.cpp`, `metaengine.cpp`, `keybinding/key_actions.cpp`, `keybinding/keys.cpp`,
  `menus/gameplay_dialog.cpp`, `script/script.cpp` (funzioni esposte al Lua), `core/effect.h`,
  `sound/decoder/pc_speaker_stream.h`; Lua `u6/usecode.lua`, `u6/init.lua`, `u6/actor.lua`,
  `u6/magic.lua`; `tools/scummvm-it.patch` (elenco dei file toccati).
- Verifiche fatte con script di sola lettura: parole chiave e parole evidenziate con accenti o apostrofi
  in `traduzione/dialoghi.po`; bit usati da Anya, Matt, Ariana, Penumbra, Tiberius, Kenneth, Whitsaber;
  qualità di porte e chiavi negli oggetti del portale; strumenti musicali sulla mappa.
