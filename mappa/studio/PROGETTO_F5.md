# Britannia, fase 5: statistiche, traguardi, estetica e meccaniche nuove

*Documento di progetto · 24 settembre 2026 · Ultima VI in italiano*

Questo documento riunisce quattro studi (telemetria e statistiche, traguardi, estetica, meccaniche) e le quattro critiche che li hanno verificati sul codice, più le tre richieste arrivate durante il lavoro: l'archivio delle schermate, i ritratti sostitutivi e l'album dei personaggi. Delle proposte tiene solo quelle che le critiche hanno confermato o corretto. Le correzioni sono già applicate qui, e quando una proposta cambia è detto il perché.

Nel progetto non è stato toccato nulla. L'elenco completo dei traguardi è nell'allegato `traguardi_verificati.md`, nella stessa cartella.

**Come leggere i riferimenti.** Ogni affermazione su ciò che si può fare cita il file e la riga, oppure la funzione, del codice che è stato letto. Quando un fatto non si può dimostrare senza giocare è scritto **da verificare**, e le prove da fare sono raccolte al §2.9. Il progetto è cambiato anche mentre lo studiavamo (cronista, motore). Cito le versioni delle 15:35 e, per i file di `mappa/`, anche il nome della funzione, che resta valido quando le righe si spostano.

| Abbreviazione | Percorso |
|---|---|
| `N:` | `scummvm-it/engines/ultima/nuvie/` (il motore Nuvie della nostra ScummVM) |
| `L:` | `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/` (gli script Lua) |
| `W:` | `mappa/web/` (il sito) |
| `src/`, `mod/` | i listati dei dialoghi originali e quelli corretti (`src/converse/`, `mod/converse/`) |

---

## 1. Sintesi in una pagina

**Che cosa proponiamo.**

1. **Un diario di bordo che conta tutto.** Oggi il cronista riceve dal gioco un'istantanea al secondo e ne ricava una ventina di contatori. Proponiamo due fonti in più:
   - ScummVM scrive un **registro degli eventi**: chi colpisce chi e con che cosa, quali incantesimi, da chi si compra, che cosa si legge;
   - la stessa istantanea diventa **più ricca**: stato dei compagni, libro degli incantesimi, vento, cavallo.

   Il cronista li accumula per **sessione, per partita e su tutta la carriera**. Per le statistiche su più partite serve però una cosa che oggi manca: riconoscere con sicurezza **quale partita si sta giocando**. È il primo mattone (§2.7).
2. **Una sezione Statistiche**, «Annali del viandante»:
   - tredici riquadri, fra cui il tempo, i viaggi, le battaglie, la magia, l'economia, il karma, il bestiario, l'albo dei record e il codex del completista;
   - grafici «a pixel» disegnati con i colori e le tessere del gioco;
   - mappe di calore che si posano anche sulla Mappa.

   Metà delle statistiche si può già avere **senza toccare il motore** (§3.8).
3. **Da 146 a 392 traguardi.** Ne proponiamo 246 nuovi, verificati uno per uno, in dodici categorie. Fra questi:
   - l'esplorazione dei sotterranei e delle loro gallerie comuni;
   - un bestiario di 33 creature;
   - la magia cerchio per cerchio;
   - gli incontri città per città;
   - le curiosità del mondo: la paperella, il desiderio alla fontana, la meridiana che di notte tace;
   - sfide al finale e traguardi «di carriera».

   I 13 traguardi tutti uguali dei livelli intermedi dei sotterranei diventano barre di avanzamento. Al loro posto entrano traguardi diversi (§4).
4. **Il portale con gli occhi di Ultima VI.** La pagina diventa lo schermo del gioco allargato:
   - la pergamena chiusa dalla cornice di fiamme;
   - i soli colori della tavolozza originale e i font di gioco;
   - le tessere al posto delle icone;
   - i pulsanti costruiti come quelli del gioco;
   - la striscia del cielo dal vivo e la barra del karma della nostra ScummVM.

   La pergamena resta l'impostazione di serie, e «a lume di candela» diventa una preferenza per la sera (§5).
5. **Tre sezioni nuove** chieste durante lo studio: **Personaggi** (l'album dei PNG incontrati), **Archivio** (le schermate del gioco, annotate, cercabili e condivisibili) e i **ritratti sostitutivi**, facoltativi. La navigazione passa a nove voci in tre gruppi: il viaggio, la compagnia, la biblioteca (§5 bis).
6. **Meccaniche e comodità**, ordinate per valore e impegno (§6). Le prime in classifica:
   - il livello di spoiler globale;
   - le lune e i portali lunari dal vivo;
   - la mappa esplorata, cioè la carta che si scopre camminando;
   - Penumbra che legge il karma;
   - la dispensa sicura, perché al bivacco oggi si mangiano l'aglio e l'uovo di drago;
   - il portachiavi di compagnia.

   Ogni comodità di ScummVM è un'opzione, e una «modalità purista» le spegne tutte.
7. **Prima di tutto, un lotto zero** (§7, F5.0):
   - una build che non cancelli il salvataggio originale (`SAVEGAME`), perché oggi lo cancella (`tools/u6it.py:694-697`);
   - l'identità della partita.
8. **Otto passi di lavoro** (F5.0-F5.7), poi F6 (il mondo che reagisce, le piccole missioni) e F7 (il multigiocatore), già approvate (§7).

**Che cosa dicono le critiche.**

| Area | Proposte | Confermate | Corrette | Scartate |
|---|---|---|---|---|
| Telemetria e statistiche | 37 | 24 | 13 | nessuna intera, 6 parti |
| Traguardi | 247 | 211 | 23 | 13 (sostituite da 12 nuove) |
| Estetica | 24 | 9 | 15 | nessuna intera, 3 parti |
| Meccaniche, comodità, extra | 32 + 2 abilitanti | 17 | 16 | 1 (i prezzi della virtù) |

**Che cosa è già cambiato mentre studiavamo.**

- La morte dell'Avatar in ScummVM ora si conta. Il motore scrive `morti_sessione` (`N:misc/live_state.cpp:138`). Lo incrementano il controllo dei punti ferita a ogni fotogramma (`live_state.cpp:99-111`) e il setter Lua dei PF (`N:script/script_actor.cpp:724-730`), e il cronista lo legge (`confronta()`, `mappa/cronista.py:422-431`). Resta da collaudare.
- Il cronista conta fra i «PNG conosciuti» solo chi ha un nome.
- Despise è entrato in `luoghi.json`, che ora ha 59 luoghi, e `g_karma_alto` è stato tolto perché doppione di `karma_99`: i traguardi sono **146**.

**Le cinque decisioni più urgenti** (tutte al §8):

1. come riconoscere una partita (D1);
2. che cosa contare dopo un caricamento (D2);
3. la navigazione a nove voci (D11);
4. il carattere di lettura (D12);
5. l'ordine dei lavori (D22).

---

## 2. Architettura della telemetria

### 2.1 Che cosa arriva oggi

Ogni secondo ScummVM riscrive `privato/vivo.json` (`N:misc/live_state.cpp:95-192`, intervallo di 1000 ms alla riga 43). Il file contiene:

- posizione, data e ora, karma, missione e lingua gargoyle;
- veicolo, alcol, contatore del riposo, finale, morti;
- per ogni membro della compagnia: numero, nome, posizione, livello, PF ed esperienza;
- i flag di dialogo di tutti i 256 attori, i 16 timer, le 8 pietre lunari;
- l'inventario della compagnia, come terne `[oggetto, qualità, quantità]`.

Il cronista confronta ogni istantanea con la precedente (`confronta()`, `cronista.py:352-491`) e conta: passi a piedi, portali, compagni, livelli ed esperienza, morti e resurrezioni, riposi, giorni, karma massimo, luoghi, città, sotterranei, livelli visti, PNG conosciuti, sessioni e secondi di gioco.

Basta per il diario, non per le statistiche. Mancano le cause (chi ha colpito chi, con che cosa, quale incantesimo è partito, a chi si è pagato) e tutto ciò che accade fra due istantanee.

### 2.2 Il disegno

```
 ScummVM (scummvm-it)
 ┌──────────────────────────────────────┐
 │ Lua (actor.lua, magic.lua)           │
 │ C++ (usecode, dialoghi, magia, ...)  │
 │   telemetria(...) ──► misc/telemetry │
 │   live_state ──► vivo.json arricchito│
 │   Converse::stop ──► 1 file a dialogo│
 │   Alt+S ──► schermata                │
 └──────────────┬───────────────────────┘
                ▼
   privato/vivo.json          privato/telemetria/*.jsonl       privato/conversazioni/
   privato/schermate/arrivo/  (segmenti con riga di testata)
                │
                ▼
   cronista.py + telemetria.py (modulo nuovo)
     assorbe, somma, cancella ─► privato/cronaca.sqlite
     (sessioni, partite, carriera, conteggi, serie, calore, battaglie, record, tracce, schermate)
                │ sola lettura (W:api.php, funzione cronaca(), riga 54)
                ▼
   W:api.php  ──►  Statistiche · Personaggi · Archivio · Traguardi · strato «Calore» della Mappa
```

### 2.3 Due livelli di dati

| Livello | Dove nasce | Che cosa porta | Tocca il gioco? |
|---|---|---|---|
| **Oggi** | istantanee al secondo di `vivo.json` | tempo, luoghi, calore di presenza, karma nel tempo, oro, livelli, sbornie, incantesimi a durata (dai timer), riposi, sessioni | no: solo cronista e sito |
| **Motore** | ScummVM: registro degli eventi più `vivo.json` arricchito | cause e attribuzioni: combattimento, magia, dialoghi, commerci, letture, usi degli oggetti, karma con la causa | sì, nella patch di ScummVM |

### 2.4 Il registro degli eventi di ScummVM

**Perché nel C++.** Gli script Lua di ScummVM non possono scrivere file. `io.open` esiste (`scummvm-it/common/lua/linit.cpp:21-22`), ma per ogni file che non sia `config.lua` restituisce un lettore (`common/lua/scummvm_file.cpp:28-33`) che accetta solo il modo «r» (238-242) e scrive zero byte (268-271). Serve quindi una funzione C++ esposta al Lua, `telemetria(tipo, campi)`, registrata accanto a `translate` (`N:script/script.cpp:556-557`). Negli script la si chiama sempre con una guardia (`if telemetria then`), così `ultima.dat` funziona anche su un motore che non ce l'ha.

**Perché a segmenti.** ScummVM non sa aggiungere righe in coda a un file: offre solo la riscrittura intera (`FSNode::createWriteStream`, `scummvm-it/common/fs.h:286`), che `live_state` usa in modo atomico (`live_state.cpp:180-191`). Ogni secondo in cui qualcosa accade, il motore scrive quindi un piccolo file nuovo in `privato/telemetria/`, e il cronista lo assorbe e lo cancella.

Correzioni della critica (`critica_telemetria.md`, P1):

- nella coda vanno solo gli **eventi discreti**. I contatori continui (passi per mezzo, «Hic!», secondi in combattimento) diventano campi cumulativi di `vivo.json`, così la coda non produce un file al secondo mentre si cammina;
- ogni segmento comincia con una **riga di testata**: motore, nome dell'Avatar, minuti di gioco. Il nome va preso dall'attore dell'Avatar, non dal personaggio comandato, che in modalità solitaria è un altro (`N:core/player.cpp:231-236`; il cronista fa lo stesso in `nome_avatar()`, `cronista.py:105-109`). Così anche gli arretrati di un'altra sessione finiscono nella partita giusta;
- il **tetto** alla coda, per quando il cronista non gira, si fa contando i file all'avvio e poi i propri: il meccanismo che lo studio attribuiva a `live_state` non esiste;
- il motore scrive solo numeri (attore, oggetto, incantesimo, libro), mai testi: le lettere accentate del gioco andrebbero perse (`json_string`, `live_state.cpp:59-71`, scarta i byte oltre 0x7e). I nomi italiani li mette il sito.

**Il formato.** Una riga JSON per evento, con chiavi italiane come in `vivo.json`:

```json
{"s":"S20260924-101502-7f3a","n":318,"ms":812344,"gm":84741613,"x":412,"y":377,"z":2,"r":1,"t":"uccisione","a":211,"as":371,"da":2,"das":376,"arma":45,"esp":16}
```

`s` è la sessione del motore, `n` il progressivo, `gm` i minuti di gioco, `r` il «ramo», che cresce a ogni caricamento (§2.7), e `t` il tipo. I campi propri dipendono dal tipo.

Il contatore dei turni del gioco **non** fa da linea del tempo. Conta solo passi e soste del giocatore (`N:core/player.cpp:447`, `517`) e torna a zero a ogni caricamento, perché `GameClock::load` richiama `init()` e il salvataggio non lo scrive (`N:core/game_clock.cpp:44-45`, `59-60`, `118-134`). Si usano i minuti di gioco e i secondi reali.

**Gli eventi e dove nascono** (tutti verificati dalla critica):

| Evento | Dove si aggancia |
|---|---|
| attacco (a segno, mancato, sfiorato; danno nominale ed effettivo) | `actor_attack` e `actor_take_hit`, `L:actor.lua:1342-1539` e `941-1028` |
| danno subito, con la causa | `actor_hit` (`actor.lua:1030`); caselle dannose (342-405), veleno (2157-2163); esplosioni e proiettili del C++ in `Actor::reduce_hp` (`N:actors/actor.cpp:1467-1477`) |
| uccisione, con autore, arma o incantesimo | solo nel ramo `actor_dead` di `actor_hit` (`actor.lua:1097-1104`); la nave che diventa zattera (1083-1096) è un evento a sé, `nave_perduta` |
| morte di un attore | in cima a `U6Actor::die` (`N:actors/u6_actor.cpp:1436`), prima che l'attore temporaneo venga svuotato (`actor.cpp:1520-1521`) |
| resurrezione, e come | `Actor::resurrect` (`actor.cpp:1524`); guaritore `U6OP_RESURRECT` (`N:core/converse_interpret.cpp:686-712`) |
| incantesimo, esito, lanci negati per motivo | `magic_cast_spell` (`L:magic.lua:39-51`), esiti 426-459; costi e rifiuti in `Magic::cast` (`N:core/magic.cpp:158-278`) |
| dialogo: inizio, fine, domande, parole chiave con risposta | `Converse::start` e `stop` (`N:core/converse.cpp:292`, `352`); `U6OP_KEYWORDS` (`converse_interpret.cpp:743-748`) |
| scambio di oro e oggetti con un PNG | `op_create_new` (479-498), `U6OP_DELETE` (653-661), `U6OP_GIVE` (663-674) |
| karma, con la causa | Lua: `player_subtract_karma` e `player_add_karma` (`L:init.lua:238-250`) con un parametro in più; dialoghi: `ADDKARMA` e `SUBKARMA` (`converse_interpret.cpp:676-681`) |
| lettura di libri, pergamene, cartelli, lapidi | `look_sign` (`N:usecode/u6_usecode.cpp:2396-2472`) |
| porte, chiavi, forzieri, trappole, leve | `use_door` (443-477), `use_key` (1691-1757), `use_container` (661-710), `actor_use_effect` (`actor.lua:3664-3699`), `use_switch` (555), `use_crank` (881) |
| cibo, bevande, pozioni, veleno | `use_food` (1575-1591), `TimedRest::eat` (`N:core/timed_event.cpp:800-811`), `use_potion` prima dello `switch` (1610-1613), `Actor::set_poisoned` (`actor.cpp:297-307`) solo al cambio di stato |
| bivacchi e locande | `TimedRest` (`timed_event.cpp:733-824`), `U6OP_SLEEP` (`converse_interpret.cpp:541-546`) |
| furti, arresti, guardie | `actor_get_obj` (`actor.lua:2268-2310`), `caught_by_guard` (2388-2478), `activate_city_guards` (2312-2350) |
| veicoli, cavalli, portali | `use_boat` (1759), `use_horse` (2236), `enter_moongate` (2577), `use_orb` (1047) |
| nemici comparsi | `EggManager::spawn_egg` (`N:core/egg_manager.cpp:156-201`) |
| usi curiosi: pesca, pala, fontana, campana, strumenti, zangola, alveare, secchio, cannone, polvere, sestante, telescopio, ventaglio, specchio | le funzioni di `u6_usecode.cpp` elencate in `traguardi_verificati.md`, §1.2 e colonne «note» |
| salvataggio, caricamento | `SaveGame::save` e `load` (`N:save/save_game.cpp:357`, `305`); salvataggio automatico da `NuvieEngine::saveGameState` (`N:nuvie.cpp:310-313`) |
| aiuti e trucchi | `Game::are_cheats_enabled()` (`N:core/game.h:255`), campionato a ogni scrittura; codici ALT (`N:core/events.cpp:1625`) |

**Chi ha colpito: il contesto d'attacco.** Il danno arriva ad `actor_hit` anche senza attaccante: gli incantesimi (`actor.lua:3591`, `3625`, `3652` e i file di `L:magic/`), le trappole (3670, 3683), i barili esplosi (`L:init.lua:499-505`). Il Lua tiene quindi un «contesto» con autore, arma, incantesimo e causa.

Correzioni della critica (P3):

- il contesto è una **pila**. Una trappola che scatta mentre si colpisce un forziere non deve diventare «Dupre ferisce Dupre con l'ascia»;
- `actor_attack` ha nove uscite (`actor.lua:1350` … `1539`). Si rinomina in `actor_attack_impl` e un involucro salva e ripristina il contesto;
- `magic_cast_spell`, chiamata dentro un attacco di mostro (1439), ripristina il contesto invece di azzerarlo;
- in nave attacca l'attore 0, che ha l'obj della nave (`actor.lua:1398`), e l'esperienza va a lui (977): a bordo l'attore 0 vale «compagnia»;
- la spada di vetro fa 255 danni e salta tiro e armatura (`actor.lua:786`, `947`, `955`): si registrano il danno nominale e quello effettivo, con un segno per il 255.

**Dialoghi e commerci** (P5):

- si registra la quantità **tolta davvero**, che `inventory_del_object` restituisce (`actor.cpp:825-842`) e che `U6OP_DELETE` oggi ignora (`converse_interpret.cpp:661`). Esempio: Shubin controlla l'uovo di drago in tutta la compagnia ma lo toglie solo all'Avatar (`src/B054_Shubin.u6s:91-95`);
- il PNG è quello risolto da `npc_num` (`converse_interpret.cpp:1179`), perché le guardie condividono uno script;
- dalla «parola chiesta» si esclude il jolly `*`;
- l'aggancio in `op_create_new` va dopo il caso dell'Amuleto della Sottomissione (489-492).

**Aiuti e trucchi** (P9). Aprire il menu segreto di Iolo non è barare: il menu si apre con tre «spam» e un «humbug» (`src/A004_Iolo.u6s:108-120`). La partita si segna «con aiuti» solo quando, dopo il menu, nel dialogo con Iolo (PNG 4) avviene un `NEW`, un `SETF`, un `CLEARF` o un `ASSIGN` su un attributo (`A004_Iolo.u6s:139` e seguenti, `367-383`).

**Accensione.** Come la posizione dal vivo: una variabile d'ambiente esportata da `gioca.sh` (oggi `U6_LIVE_STATE`, riga 10) oppure una chiave di configurazione, più una voce nelle opzioni. Senza variabile il registro resta spento, come serve per una futura proposta a ScummVM ufficiale.

### 2.5 `vivo.json` arricchito

Poche righe in `live_state_update()` (`live_state.cpp:136-178`), che servono insieme alle statistiche, agli avvisi, alla scheda della compagnia e all'estetica:

| Campo nuovo | A che cosa serve | Da dove |
|---|---|---|
| `libro` | incantesimi davvero nel libro, non solo posseduti: quelli comprati arrivano nell'inventario principale (`converse_interpret.cpp:494`, `actor.cpp:772-821`) | qualità degli oggetti 58 contenuti nei 57 |
| quarto e quinto valore delle terne dell'inventario | di chi è l'oggetto e se è indossato: peso per membro, reagenti del solo incantatore | attore e `Obj::is_readied` (`N:core/obj.h:147`) in `add_objects` (74-84) |
| `stato` per membro | avvelenato, addormentato, paralizzato, protetto, invisibile, ammaliato: PF verdi, avvisi, scheda | getter di `Actor` (`N:actors/actor.h:356-373`) |
| `caduti` | compagni morti che il cronista oggi scrive come «lascia la compagnia» (`confronta()`, `cronista.py:397`) | attori con IN_PARTY acceso e morti (`party.cpp:184-201`); senza posizione, perché il morto va a (0,0,0) (`u6_actor.cpp:1486-1487`) |
| `obj` per membro | cavallo (431), sprite dei compagni sulla Mappa | `get_obj_n()` |
| `pm`, `pmmax`, `for`, `des`, `int` | scheda della compagnia, grafici di crescita | `get_magic`, `get_maxmagic`, attributi (`actor.h:422-465`) |
| `combattimento`, `solitario` | tempo in combattimento; pulsante 414/415 come nella barra del gioco | `Party::is_in_combat_mode` (`N:core/party.h:163`); `Player::in_party_mode` |
| `vento` | riga di data «Vento: N» come nel gioco; statistiche di navigazione | `Weather::get_wind_dir()` numerico (`N:core/weather.h:66-68`), non la stringa già tradotta |
| `ritratto` | ritratto dell'Avatar nelle Statistiche | `get_avatar_portrait_num()` (`N:portraits/portrait.h:67`) |
| `dialogo` | PNG con cui si sta parlando | getter per `Converse::npc_num` |
| contatori cumulativi | passi per mezzo, «Hic!», secondi in combattimento, caricamenti | contatori interni di `Player::moveRelative` (`player.cpp:343-348`, `401-436`) e di `SaveGame::load` |

L'eclissi c'è già: è il timer 15 (`N:core/weather.cpp:151-156`). La critica dell'estetica lo ha verificato, quindi non serve un campo.

### 2.6 Le stime dalle istantanee

Confrontando due istantanee il cronista può ricavare eventi **stimati**, per quando il registro del motore non li dà:

| Evento stimato | Regola | Affidabilità |
|---|---|---|
| uccisione | salto positivo dell'esperienza di un membro; il valore dice la specie (esperienza = somma dei valori base / 4, `actor.lua:1077`) | valida solo per otto specie con valore univoco (drago 73, demone 55, mietitore 27, serpente d'argento 91, alligatore 19, mongbat 28, mimic 22, gargoyle alato 35) più il serpente marino se non ucciso dalla nave. La specie la decide l'allineamento dell'uovo, non la tabella (`egg_manager.cpp:162`): lumaca acida, ratto gigante e fuoco fatuo **non** si riconoscono |
| caduta di un compagno | il membro sparisce dall'elenco e nello stesso campione il karma cala di 5 (`actor.lua:1070`) | euristica: vale finché non c'è `caduti` (`Cronista.caduti_dal_karma` in `mappa/cronista.py`, chiamata solo quando nel campione manca il campo `caduti`). Oggi la riga Lua è `L:actor.lua:1159` |

**Scartato:** contare morti e comparse di mostri dagli slot degli attori temporanei. Uno slot si svuota anche per distanza, cambio di livello o cavalcatura (`N:actors/actor_manager.cpp:847-879`, `u6_usecode.cpp:2283`) e viene riusato.

### 2.7 Nel cronista: come si accumula, anche su più partite

**Un modulo nuovo, `telemetria.py`.** `cronista.py` ha già 653 righe. Il modulo assorbe la coda prima di ogni confronto, anche quando `vivo.json` non è cambiato (oggi `giro()` esce subito se il file è lo stesso, `cronista.py:525-526`). Poi cancella i segmenti solo **dopo** il commit. Le righe hanno una chiave unica (sorgente e progressivo): un segmento letto due volte non conta due volte.

**Le tabelle nuove** in `cronaca.sqlite`, create come quelle di oggi (`SCHEMA`, `cronista.py:61-73`):

| Tabella | Contiene |
|---|---|
| `sessioni` | inizio, fine, motore, secondi attivi (senza le pause), minuti di gioco coperti |
| `telemetria` | gli eventi grezzi, con partita, sessione, ramo e il segno di stima |
| `rami` | i tratti di storia vivi o abbandonati dopo un caricamento |
| `conteggi` | il «cubo»: una metrica, due chiavi (per esempio specie e autore), numero di casi, somma, massimo; per sessione, partita e ramo |
| `serie` | i valori che cambiano nel tempo, solo ai cambiamenti: karma, oro, esperienza e livello per membro, alcol |
| `calore` | mappe di calore per chunk di 8×8 caselle, per metrica e livello, **con il ramo** (P14) |
| `battaglie` | inizio, fine, luogo, nemici, uccisi, danni, esito; misurate in minuti di gioco e secondi, non in turni |
| `record` | i primati di sessione, di partita e di sempre |
| `tracce` | la posizione ogni 10 secondi, per il percorso di una sessione (circa 360 righe all'ora) |
| `schermate` | l'archivio delle schermate (§5 bis) |

Le condizioni dei traguardi che contano eventi si valutano sui conteggi **tenuti in memoria**, non con una query al secondo (`valuta_catalogo()`, `cronista.py:493-511`, valuta ogni traguardo a ogni giro).

**Tre ambiti: sessione, partita, carriera.** Il totale di una partita è la somma delle sue sessioni, la carriera la somma di tutte le partite. I traguardi oggi valgono per partita, perché la loro tabella ha chiave `(partita, traguardo)` (`cronista.py:66`). Proposta: i traguardi di carriera (ore giocate, seconda partita, due finali) si registrano con `partita = 0`.

**L'identità della partita: la lacuna più grave.** Oggi il cronista riconosce la partita **dal nome dell'Avatar**, e ne apre una nuova solo quando la data torna al 4 luglio 161 prima delle 8:10 con la partita già avanti (`scegli_partita()` e `nuovo_inizio()`, `cronista.py:185-195`, `99-102`). Lo dichiara lui stesso come limite (intestazione, righe 12-15). Due campagne con lo stesso nome finiscono nello stesso diario, e un vecchio salvataggio caricato dopo averne cominciata un'altra finisce nella nuova. Per le statistiche cumulative proponiamo:

1. un'**impronta** registrata alla prima vista di una partita: motore, nome, primo giorno di gioco, ora reale e, dal primo salvataggio, ritratto e caratteristiche iniziali dell'Avatar;
2. una **gestione dal sito**: «questa è una partita nuova», «unisci con…», «dividi da qui». Il sito legge `cronaca.sqlite` solo in lettura (`W:api.php`, `cronaca()`, riga 54). La richiesta si scrive quindi in `appunti.sqlite`, l'unico file scritto da Apache (`api.php:13`), e la applica il cronista al giro successivo;
3. il **cambio di partita trattato come una sessione nuova**, così le morti di un Avatar non finiscono sul conto di un altro (`critica_telemetria.md`, L4).

**Caricare un salvataggio: «la storia» o «tutto il vissuto».** Chi ricarica annulla un pezzo di storia, ma le ore passate restano vere. A ogni caricamento il motore incrementa il ramo. Il cronista segna come abbandonati gli eventi della stessa partita successivi al punto caricato. La pagina offre due letture:

- **«La storia»**, di serie per uccisioni, oro e incantesimi;
- **«Tutto il vissuto»**, di serie per il tempo reale e le mappe di presenza.

Ne nascono statistiche nuove: caricamenti, morti evitate ricaricando, tempo passato in rami abbandonati. I traguardi invece restano monotoni (`cronista.py`, intestazione, riga 10): un traguardo preso in un ramo poi abbandonato resta, e la pagina lo dice. Un salvataggio «più avanti», caricato a sessione aperta, oggi non si riconosce (`critica_meccaniche.md`, L4): lo risolve il contatore dei caricamenti.

**Le stime** entrano nei totali con il segno «stima» (decisione D3). Dove un dato non esiste, la pagina scrive «n.d.», mai uno zero.

**Ricalcolo e crescita.** `cronista.py --ricalcola-statistiche` riempie di nuovo i conteggi dagli eventi grezzi quando cambia una regola. Un evento pesa circa 150 byte: cento ore di gioco intenso stanno nell'ordine delle decine di MB (stima da misurare). A partita finita si può archiviare il grezzo in `privato/archivio/partita-N.jsonl.gz` e tenere solo gli aggregati (decisione D4).

### 2.8 La tabella delle statistiche

La colonna **Da quando** dice quando la statistica diventa disponibile:

- **oggi**: basta lavorare sul cronista e sul sito;
- **motore**: serve il registro di ScummVM o `vivo.json` arricchito.

Le righe con due valori (per esempio «oggi (stima), motore») arrivano prima in forma stimata e poi esatta.

**Tempo e sessioni**

| Statistica | Fonte | Da quando |
|---|---|---|
| Ore reali: totali, per giorno, per ora e giorno della settimana | sessioni del cronista (`chiudi_sessione()`, `cronista.py:207-219`) | oggi |
| Sessioni: numero, durata; la più lunga; giorni consecutivi | uguale | oggi |
| Giorni di gioco trascorsi (mesi di 28 giorni) | `giorni` (`confronta()`, `cronista.py:485-487`) | oggi |
| Rapporto fra tempo di gioco e tempo reale | uguale | oggi |
| Tempo dall'ultimo salvataggio | data dei file di salvataggio di ScummVM, letta dal cronista | oggi |
| Salvataggi, caricamenti, tentativi ricaricati | `save_game.cpp:305`, `357` | motore |

**Viaggi ed esplorazione**

| Statistica | Fonte | Da quando |
|---|---|---|
| Passi a piedi | `passi` (`cronista.py:385-386`) | oggi |
| Caselle in nave, scialuppa, zattera, mongolfiera | campo `veicolo` | oggi |
| Passi a cavallo, passi da ubriaco («Hic!») | contatori in `vivo.json` | motore |
| Tempo per livello, regione, luogo, ambiente (città, sotterraneo, mare, aria, campagna, Terra dei Gargoyle); di giorno e di notte | campioni | oggi |
| Luoghi (59), città (12), sotterranei (7), livelli visti | memoria del cronista | oggi |
| Profondità raggiunta per ogni sotterraneo; traversate | tabella degli ingressi (`traguardi_verificati.md`, §1.2) | oggi |
| Portali lunari e rossi, destinazioni diverse | stima dai salti (`portale()`, `cronista.py:320`); esatti da `enter_moongate` e `use_orb` | oggi (stima), motore |
| Viaggio in mare e volo più lunghi | campioni | oggi |
| Mappa di calore della presenza | campioni | oggi |
| Porte aperte, scassinate, porte segrete; forzieri; trappole per tipo; leve e argani | registro | motore |

**Combattimento**

| Statistica | Fonte | Da quando |
|---|---|---|
| Uccisioni per specie e per membro | registro, con il contesto d'attacco a pila | oggi (stima), motore |
| Colpi a segno, mancati, sfiorati; danni per membro e per arma; colpo massimo | registro (danno effettivo, esclusi i 255) | motore |
| Danni subiti per causa (specie, veleno, fuoco, trappola, campo, esplosione, cannone) | registro | motore |
| Battaglie: numero, durata, luogo, nemici, esito | ricostruite dagli eventi | motore |
| Tempo in modo combattimento | contatore in `vivo.json` | motore |
| Morti dell'Avatar | `morti_sessione` (già scritto) | oggi |
| Compagni caduti e resurrezioni, e come | `caduti` ed eventi | oggi (euristica), motore |
| Munizioni consumate, armi perse o distrutte | registro | motore |
| Nemici comparsi per specie e luogo | `spawn_egg` | motore |
| Incantesimi nemici subiti | registro | motore |

**Magia**

| Statistica | Fonte | Da quando |
|---|---|---|
| Incantesimi lanciati per nome, cerchio e lanciatore (solo compagnia) | registro | oggi (a durata), motore |
| Esiti; lanci negati per motivo (niente reagenti, punti magia, livello, tempesta) | `Magic::cast` | motore |
| Reagenti consumati | `magic.cpp:272-278` | motore |
| Incantesimi posseduti / nel libro | posseduti: inventario; nel libro: campo `libro` | oggi (posseduti), motore |
| Punti magia spesi e recuperati | registro | motore |
| Minuti sotto luce magica, infravisione, eclissi | timer campionati | oggi |

**Economia**

| Statistica | Fonte | Da quando |
|---|---|---|
| Oro posseduto nel tempo | inventario dal vivo | oggi |
| Oro speso e ricevuto per PNG; acquisti e vendite con prezzo (libro mastro dei mercanti) | scambi dei dialoghi con la quantità effettiva | motore |
| Bottino raccolto; regali e ricompense | registro | motore |

**Dialoghi e sapere**

| Statistica | Fonte | Da quando |
|---|---|---|
| PNG conosciuti, su 186 con un nome | bit 0 dei flag (`confronta()`, `cronista.py:453-465`) | oggi |
| Conversazioni per PNG, domande, parole chieste | registro | motore |
| Libri, pergamene, cartelli e lapidi letti, su 128 testi | `look_sign` | motore |
| Meditazioni ai santuari | accensioni del bit 0 dei PNG 192-199 ricordate in memoria (l'altare le spegne) | oggi |
| Lingua gargoyle | già contata | oggi |

**Vita quotidiana e salute**

| Statistica | Fonte | Da quando |
|---|---|---|
| Pasti per cibo e per membro | registro | motore |
| Bevute, sbornia massima | byte dell'alcol | oggi |
| Bivacchi; bivacchi negati per nemici vicini; notti in locanda | contatore del riposo; dettagli dal registro | oggi, motore |
| Pozioni bevute per colore | registro | motore |
| Avvelenamenti per causa, cure | registro | motore |
| PF minimi toccati senza morire | campioni (approssimato); esatto dal campo PF dell'evento danno | oggi, motore |

**Karma e crescita**

| Statistica | Fonte | Da quando |
|---|---|---|
| Karma nel tempo; tempo in ciascuna delle cinque fasce | campioni | oggi |
| Cause: furto −1, guardie −5, compagno caduto −5, specchio −10, borseggio −5, dialoghi (`pickpocket.lua:20` compreso) | registro, anche oltre il tetto di 99 | motore |
| Livello ed esperienza per membro nel tempo; giorni in compagnia | campioni | oggi |
| Forza, destrezza, intelligenza, punti magia massimi | `vivo.json` arricchito | motore |

**Malefatte e curiosità**

| Statistica | Fonte | Da quando |
|---|---|---|
| Furti riusciti e colti; arresti; guardie allertate; oggetti rotti | registro | motore |
| PNG con nome uccisi; animali della fattoria uccisi | registro | motore |
| Pesca, scavi, fontane, campane, strumenti, burro, secchi, miele, polvere, cannoni, sestante, telescopio, ventaglio, specchi | registro | motore |
| Schermate: numero, per luogo, per partita | archivio (§5 bis) | oggi |

**Completamento** (per il «codex del completista», con i denominatori già nei dati del sito):

| Voce | Denominatore | Fonte |
|---|---|---|
| PNG con un nome | 186 (l'id 1 di `personaggi.json` è l'Avatar) | `W:dati/personaggi.json` |
| Luoghi, città, sotterranei | 59, 12, 7 | `luoghi.json`; `CITTA` e `DUNGEON` in `cronista.py:39-41` |
| Testi leggibili | 128 | `libri.json` |
| Incantesimi, creature del Compendio | 80, 42 | `incantesimi.json` |
| Missioni, passi | 30, 158 | `catalogo.json` |
| Traguardi | 146 oggi, 392 con i nuovi | `catalogo.json`, `traguardi_generali.json` |
| Rune, pietre lunari | 8, 8 | `cronista.py`, `RUNE` e `PIETRE_INIZIALI` |

### 2.9 Difetti noti e prove da fare

**Difetti ancora aperti nel diario:**

- un compagno caduto è scritto «lascia la compagnia» (`confronta()`, `cronista.py:397`). Rimedio subito: l'euristica del karma −5. Rimedio vero: il campo `caduti`;
- un salvataggio «più avanti» caricato a sessione aperta produce cambi falsi di livello, veicolo e fascia di karma;
- le righe «si unisce / lascia» e «Arrivi a…» si scrivono anche su un caricamento (`critica_meccaniche.md`, L4).

**Prove da fare:**

| # | Che cosa | Come |
|---|---|---|
| P1 | morte dell'Avatar in ScummVM: un solo conteggio per morte, anche con l'audio spento | morire due volte e leggere `morti_sessione` |
| P4 | caduta di un compagno nel gioco originale: se il karma cala di 5 (*nota dell'8/10/2026: **fatta**, e chiusa. Nell'originale il caduto esce dall'elenco (0xff0 da 4 a 3) e lo stato passa da 0xc0 a 0xd0 (0xd8 se avvelenato): resta il bit 0x80 della compagnia, più 0x10 della morte. I PF restano a 0, e il karma **non cala**: 81 prima e dopo. Il «karma cala di 5» vale solo per ScummVM (`L:actor.lua:1159`)*) | far cadere un compagno |
| P8 | dove porta un portale lunare quando prevale Trammel in fase 0 (**fatta il 30 settembre 2026**: nell'originale si va all'Onestà, a pari distanza decide il minuto, in combattimento il portale non trasporta; la nostra ScummVM ora fa come l'originale, D21a) | il 15 del mese verso le 11: Trammel è in fase 0 e più vicina allo zenit di Felucca (calcolo di `enter_moongate`, `N:usecode/u6_usecode.cpp:2621-2640`); in ScummVM il portale lascia dove si è |
| P9 | l'aglio al bivacco nell'originale | **fatta il 1° ottobre 2026**: l'originale al bivacco non mangia né l'aglio né l'uovo di drago e non beve vino, idromele o birra; è un difetto di Nuvie, che la dispensa sicura corregge |

---

## 3. La pagina Statistiche

### 3.1 Nome e posto

Nel menu si chiama **Statistiche**; il titolo della pagina è **«Annali del viandante»** (decisione D7). Sta nel gruppo «La compagnia», accanto a Personaggi e Traguardi (§5.4). Come le altre pagine nasce con `testata()` e `piede()` di `W:inc/comune.php` e una voce in `SEZIONI` (righe 8-15).

In cima, tre scelte che valgono per tutta la pagina e si ricordano nel browser (`U6.leggi` e `U6.scrivi`, `W:assets/comune.js:22-28`):

- la **partita**: una sola, oppure «tutte» per la carriera;
- il **periodo**: tutto, una sessione, un giorno;
- la **lettura**: «la storia» o «tutto il vissuto» (§2.7).

### 3.2 L'aspetto: la scheda del personaggio

Il modello è la scheda del personaggio del gioco (`N:views/actor_view.cpp:187-253`): nome in alto, ritratto a sinistra, colonna di valori in carattere 8×8. Le etichette si prendono dal gioco italiano, che le ha già: **FOR:, DES:, INT:, Magia, Salute, Liv/Esp** (`traduzione/scummvm_extra.po:984-1001`). Niente «PF» e «PM» nelle intestazioni.

- **Testata**: su nero, il cielo rosso-oro dell'introduzione (`intro_2-01.png` con `intro_3-00.png`, il cerchio di pietre, ricomposti come dice la critica dell'estetica, §5). Poi il ritratto dell'Avatar, che arriva dal campo `ritratto` (§2.5). Poi il nome e le ore di gioco.
- **Numeri grandi** in U6 Narrativa a 32 px, in inchiostro 3e: l'oro sulla pergamena non si legge (1,40:1).
- **Grafici «a pixel»**:
  - bordi netti (`shape-rendering="crispEdges"`);
  - barre a gradini di 8 px riempite con la rampa della fiamma (33 → 3a);
  - il karma come linea a gradini, perché cambia a scatti;
  - andamenti per sessione in colonne larghe una tessera.
- **Icone**: tessere del gioco. Specie con la loro tessera di fronte, calcolata con la regola di Nuvie (`N:actors/u6_actor.cpp:414-420`); reagenti 576-583; pozioni con i loro colori; mercanti e compagni con il ritratto.
- **Karma**: la barra che la nostra ScummVM disegna già (`N:gui/widgets/karma_bar.cpp:40-42`): cinque segmenti nei colori 04, 06, 0e, 02, 0b, spenti in 08, **con il contorno nero**, perché 0e e 0b sulla pergamena non si vedono (1,02:1 e 1,13:1). I nomi delle fasce sono gli stessi del portale: Via dell'ombra, Cammino incerto, Viandante onesto, Sentiero della Virtù, Esemplare di Virtù (`cronista.py:36`).
- **Mappe di calore**: una cella per chunk di 8×8 caselle, la maglia della mappa originale (`N:core/map.cpp:564-597`). Il fondo ideale è **`WORLDMAP.BMP`**, la carta d'insieme di Britannia a 128×128 pixel, cioè un pixel per chunk (`critica_estetica.md`, L4; il file c'è in `ul6/`, da estrarre). Per i sotterranei si usa la tessera d'insieme che il sito ha già (`W:tessere/<z>/2/0/0.png`). Tre rampe, tutte prese dalla tavolozza:
  - ambra per la presenza;
  - fuoco (nero, rosso, arancio, giallo, come le fiamme della cornice) per combattimenti e cadute;
  - mare per i viaggi.
- **Il cumulativo di più partite** come l'inventario del gioco: griglia di tessere, quattro per riga (`N:views/inventory_widget.cpp:82-83`), con il numero sotto.

### 3.3 Struttura

```
┌ fascia nera ─ Ultima VI · Britannia ──────────────────────────────────────────────────────────┐
│ [Mappa][Diario][Quaderno]  [Personaggi][Traguardi][STATISTICHE]  [Manuale][Incantesimi][Archivio] │
├───────────────────────────────────────────────────────────────────────────────────────────────┤
│ ANNALI DEL VIANDANTE      Partita: [Aurelia (ScummVM) ▾] [Carriera]   Lettura: (•) la storia   │
│ [ritratto] Aurelia · 42 h 10 min · 58 giorni in Britannia · karma ▮▮▮▮▯                       │
├─ 1 COLPO D'OCCHIO ─ sei tessere con una piccola linea di tendenza ───────────────────────────┤
├─ 2 LA COMPAGNIA ────────────────┬─ 3 IL TEMPO ───────────────────────────────────────────────┤
│ una scheda per membro           │ calendario delle sessioni · orologio del viandante          │
├─ 4 VIAGGI ── 5 BATTAGLIE ── 6 MAGIA ── 7 ECONOMIA ── 8 SAPERE ── 9 VITA ── 10 KARMA ─────────┤
├─ 11 BESTIARIO ── 12 ALBO DEI RECORD ── 13 CODEX DEL COMPLETISTA ──────────────────────────────┤
└───────────────────────────────────────────────────────────────────────────────────────────────┘
```

Ogni riquadro è un `<details>` con il titolo in stile di gioco e si carica quando lo si apre: la prima vista chiede all'API solo il riassunto.

### 3.4 I tredici riquadri

| # | Riquadro | Che cosa mostra | Come | Da quando |
|---|---|---|---|---|
| 1 | Colpo d'occhio | ore giocate, giorni in Britannia, nemici abbattuti, oro, karma, cadute | sei tessere come la griglia del diario, con una piccola linea di tendenza | oggi (i nemici in stima) |
| 2 | La compagnia | per ogni membro, presente o passato: ritratto, livello nel tempo, giorni in compagnia, cadute; poi uccisioni per specie (le tre più frequenti come tessere), colpi e danni, incantesimi; una corona per il migliore della sessione | scheda del personaggio | oggi, motore |
| 3 | Il tempo | calendario reale di 53 settimane; orologio giorno × ora («a che ora giochi?»); sessioni come barre; giorno e notte in gioco resi come la striscia di sole e lune | calendario e matrice 7×24 in SVG | oggi |
| 4 | Viaggi | passi per mezzo con le tessere di nave, cavallo e mongolfiera; luoghi, città e sotterranei scoperti; profondità per sotterraneo; portali; viaggio più lungo; piccola mappa di calore con «apri sulla Mappa» | barre impilate, mappa di calore | oggi (cavallo: motore) |
| 5 | Battaglie | uccisioni per specie con la tessera; precisione per membro e arma (a segno, sfiorati, mancati); danni subiti per causa; tabella delle battaglie ordinabile; mappe «dove combatti» e «dove cadi» | barre, anello, tabella | oggi (stima), motore |
| 6 | Magia | il **libro degli incantesimi** in otto pagine, una per cerchio, come nel gioco: ogni voce con l'intensità dei lanci, il nome breve del gioco e la formula; mai appresi sbiaditi. Accanto: reagenti consumati, punti magia spesi, lanci negati per motivo, incantesimi nemici subiti | libro su fondo `NEWMAGIC.BMP` | oggi (a durata), motore |
| 7 | Economia | oro nel tempo a gradini; **libro mastro dei mercanti** (per ogni PNG: ritratto, speso, ricevuto, oggetti, prezzo medio); bilancio per sessione | gradini, tabella con ritratti | oggi (oro), motore |
| 8 | Sapere | muro dei ritratti dei PNG conosciuti (per gli altri, lo sprite spento, §5 bis); i dieci interlocutori più frequenti; parole chieste; libri letti con il collegamento al testo; meditazioni | muro di ritratti, barre | oggi, motore |
| 9 | Vita | pasti per cibo, bevute e sbornia massima, «Hic!», bivacchi e locande, pozioni per colore, avvelenamenti per causa, morti e resurrezioni, esperienza perduta, «per un soffio» | barre con tessere | oggi, motore |
| 10 | Karma | linea a gradini da 0 a 99 sulle cinque fasce, con l'asse in giorni di gioco o in tempo reale; segni sugli eventi con la causa («−5: guardie allertate a Britain»), che portano alla riga del diario; tempo in ogni fascia; guadagni e perdite per causa. | gradini su bande, barre divergenti | oggi, motore |
| 11 | Bestiario personale | per ogni specie: tessera animata, nome, comparse, uccise (da chi e con che cosa), volte che ti ha ucciso, danni fatti, prima e ultima volta con data e luogo, rimando al Compendio. Una specie mai incontrata è una sagoma con «?» | schede; dati in `W:dati/bestiario.json` (nuovo, da `genera_dati.py`) | motore (stima: oggi) |
| 12 | Albo dei record | tre schede: di sempre, di questa partita, di questa sessione (§3.5) | pergamena lunga | oggi, motore |
| 13 | Codex del completista | barre di completamento con i denominatori del §2.8; un clic apre trovati e mancanti, questi secondo il livello di spoiler | barre di fiamma | oggi |

Per il libro della Magia la critica dell'estetica chiede due cose. I nomi vanno presi nella forma breve che il gioco usa nel libro, 33 abbreviazioni come «Riv. trapp.» (`msgctxt "motore/spellbook"`): a 2× c'è posto per 13 caratteri. Il nome intero compare al passaggio del puntatore. Resta da decidere fra «grado», la parola del gioco, e «cerchio», quella del Compendio (D14).

### 3.5 Albo dei record

Una pergamena lunga: ogni riga ha una tessera, il titolo, il valore, chi, dove (con il collegamento alla mappa) e quando (data reale e di gioco). Un record di sempre battuto scrive una riga nel diario («Nuovo record: colpo più forte, 28 danni di Dupre contro un troll»). Le partite «con aiuti» sono escluse dai record di sempre (D6).

Correzioni della critica applicate:

- il **colpo più forte** esclude i colpi da 255: altrimenti lo vincono sempre la spada di vetro e la modalità dio (`L:actor.lua:786`, `966-968`). Per la spada di vetro c'è un record a parte;
- il record dei PF più bassi è esatto solo con il motore: un campione al secondo perde i cali brevi;
- i record **non riprendono i titoli dei traguardi**. Undici titoli dello studio coincidevano o quasi con traguardi esistenti o nuovi, e uno con il nome di una fascia di karma: li ho rinominati.

| Record | Misura |
|---|---|
| Il colpo più forte | danno effettivo massimo in un colpo, esclusi i 255: di chi, con che arma, contro che cosa |
| La spada di vetro | la creatura più temibile abbattuta con la spada di vetro |
| La battaglia più lunga | in minuti di gioco e in secondi |
| Strage | più uccisioni in una battaglia |
| Il nemico più temibile | la specie con più esperienza abbattuta |
| Mano ferma | colpi a segno di fila di un membro |
| Sul filo della spada | i PF più bassi dell'Avatar senza morire (lo studio lo chiamava «Per un soffio», come un traguardo) |
| Senza un graffio | giorni di gioco senza cadute |
| Notte di magia | incantesimi in una sessione (era «Arcimago», come `incantesimi_500`) |
| Il cerchio più alto | data del primo lancio dell'ottavo cerchio |
| Forziere pieno | oro massimo posseduto |
| Grande acquisto · Cliente affezionato | spesa più alta in un colpo · mercante con più oro speso |
| La traversata più lunga · Il volo più lungo | in nave · in mongolfiera (erano «Lupo di mare» e «Più in alto dei gabbiani», due traguardi) |
| Instancabile · Esploratore lampo | passi · luoghi nuovi in una sessione |
| Discesa rapida | tempo reale dall'inizio al traguardo `g_profondo`, «Il cuore della terra», riusato e non ricalcolato (era «Nel cuore della terra») |
| Gran chiacchierone · Giornata di incontri | conversazione più lunga · PNG conosciuti in un giorno di gioco (era «Volti nuovi», come `g_png_10`) |
| Bibliotecario | libri letti in una sessione |
| Sbornia epica · Hic! Hic! Hic! | alcol massimo · «Hic!» di fila |
| Banchetto | pasti in un giorno di gioco (era «Buona forchetta», come un traguardo) |
| Maratona · Fedeltà | la sessione più lunga · giorni reali consecutivi di gioco |
| Profezia compiuta | il finale più veloce, in ore reali e in giorni di gioco |
| Corsa alle rune | tempo per avere le otto rune (era «Le otto rune», come `g_rune_8`) |
| Luce costante | karma a 99 mantenuto più a lungo (era «Esemplare», come la fascia più alta) |
| Risalita | la risalita più rapida dalla fascia più bassa alla più alta (era «Redenzione», come un traguardo) |
| Pesca miracolosa · Il tocco leggero | pesci presi · furti riusciti senza essere colti (erano «Pescatore» e «Mani di velluto», due traguardi) |

### 3.6 Confronto fra partite e carriera

- **Confronta…** fino a quattro partite. Lo stesso grafico per ciascuna (karma, esperienza, uccisioni cumulative, oro) sui giorni di gioco o sulle ore reali, con le etichette in fondo alle linee.
- **Tempi ai traguardi**: righe per traguardo o passo di missione, colonne per partita, il più veloce in evidenza. Le date sono già nelle tabelle `traguardi` e `passi` (`cronista.py:66-69`).
- **Percorso fantasma** sulla Mappa: il tragitto di una partita precedente allo stesso giorno di gioco, tratteggiato accanto alla posizione dal vivo (tabella `tracce`).
- **Carriera**: totali, medie per partita, migliore e peggiore partita per ogni misura.
- Tutto questo dipende dall'identità della partita (§2.7, D1). Senza, due campagne omonime si sommano in una.

### 3.7 Come si costruisce

- **`grafici.js`**: un file solo, nello stile JavaScript del sito, senza librerie, esposto come `U6.Grafici`. Ogni funzione riceve dati semplici e restituisce SVG: barre con icona, colonne, barre impilate, gradini su fasce, linee di confronto, anello, calendario, orologio, linea minima.
  - Il sito usa già costrutti oltre ES5 (`padStart`, `W:assets/diario.js`): lo stile ES5 è della casa, non un obbligo.
  - Le icone di tessera a 2× richiedono il foglio scalato: `background-size: 2048px 1024px` e posizioni ×32, perché `tessere.png` misura 1024×512.
- **La CSP del sito lo permette**: `img-src 'self' data:` e `style-src 'self' 'unsafe-inline'` (`W:.htaccess:29`). Il canvas delle mappe di calore esce come immagine `data:`.
- **API in sola lettura** in `W:api.php`, nello stile esistente: numeri validati con `intero()` (riga 77), liste chiuse. Le azioni nuove:

  | Azione | Restituisce |
  |---|---|
  | `statistiche` | riassunto e conteggi filtrati per partita, sessione e lettura |
  | `calore` | celle della mappa di calore per metrica e livello |
  | `serie` | andamenti nel tempo, anche di più partite per il confronto |
  | `sessioni` | elenco per il calendario e l'orologio |
  | `record` | primati per ambito |
  | `bestiario` | dati per specie |
  | `confronto` | misure di sintesi e tempi ai traguardi |
  | `esporta` | CSV o JSON della partita |

- **Strato «Calore» sulla Mappa**, nel pannello Mostra: un'immagine posata sulla carta con i limiti del livello (`ll()` ed `estensione()`, `W:assets/app.js:36`, `51`), con l'opacità regolabile.
- **«La via percorsa»**: il tragitto di una sessione come linea con i segni degli eventi. Si interrompe dove c'è un caricamento, altrimenti disegna un salto falso (`critica_meccaniche.md`, proposta 26).
- **Accessibilità**: ogni grafico ha titolo e descrizione e un pulsante «Mostra i numeri» che lo sostituisce con una tabella. Il colore non è mai l'unica informazione.
- **Spoiler**: si mostra solo ciò che si è visto. Le specie mai incontrate sono sagome, i PNG e i libri non trovati sono contati ma non nominati. Tutto dipende dal livello di spoiler globale (§6, proposta 5).
- **Onestà dei dati**: «n.d.» dove il dato non esiste, e il segno «stima» dove è dedotto.

### 3.8 Che cosa si vede già dalla prima fase

Senza toccare il motore, in F5.2, la pagina ha già:

- il colpo d'occhio;
- tutto il riquadro del tempo;
- dei viaggi, tutto tranne il cavallo;
- il karma senza le cause;
- l'oro nel tempo;
- gli incantesimi posseduti e quelli a durata;
- le uccisioni stimate dall'esperienza;
- sbornie e riposi;
- il codex del completista;
- i record di base (maratona, fedeltà, sbornia, forziere, traversata e volo, discesa rapida, corsa alle rune, luce costante, risalita, giornata di incontri);
- lo strato «Calore» della presenza sulla Mappa.

Il resto arriva con il motore (F5.5-F5.6).

---

## 4. I traguardi nuovi

L'elenco completo, con condizioni, motori e note di verifica, è in **`traguardi_verificati.md`**. Qui ci sono i numeri, le regole e trenta esempi.

### 4.1 I numeri

Oggi i traguardi sono **146**: 116 in `W:dati/catalogo.json` e 30 in `W:dati/traguardi_generali.json`. Lo studio ne proponeva 247. La critica ne ha confermati 211, corretti 23 e scartati 13. Al posto dei 13 scartati ne entrano 12 nuovi: dieci dalle lacune che la critica stessa segnala, due da spunti verificati dalla critica delle meccaniche. Altre due voci confermate sono state corrette su indicazione delle altre critiche, per un totale di 25 correzioni. Totale: **246 nuovi, 392 in tutto**. Nessun id e nessun titolo coincide con quelli esistenti o con i titoli delle missioni.

| Categoria dello studio | Nuovi | di cui segreti | Esempi del genere |
|---|---|---|---|
| esplorazione | 48 | 6 | ingresso e fondo dei sette sotterranei, grotte minori, le tre fiamme, le gallerie comuni, il bordo del mondo |
| bestiario | 33 | 3 | un drago, dieci draghi, venti melme, il mimic, venticinque specie |
| magia | 27 | 4 | gli otto cerchi, Kal Lor, Armageddon, pozioni di otto colori |
| incontri | 28 | 5 | la gente di ogni città, gli otto compagni della Ricerca, Beh Lem da Lord British |
| virtù | 13 | 11 | karma sotto 60 e sotto 40, redenzione, lo specchio rotto, il rifiuto dei patti con Boskin e Homer |
| economia | 12 | 0 | mille monete, una flotta, la panoplia incantata |
| vita quotidiana | 21 | 1 | burro, miele, pesca, osteria, cavalli, campane, cannoni |
| curiosità | 21 | 6 | la paperella, lo specchio, la sfera che ferisce, i libri del Lycaeum, la meridiana di notte |
| segreti | 10 | 10 | il desiderio alla fontana, Sherry a cavallo, Lord British immortale, «Pietre» |
| sfide | 13 | 6 | il finale senza compagni, con Sherry, senza magia, senza un'ombra sul karma |
| crescita | 4 | 2 | i tre moschettieri all'ottavo livello, Sherry al terzo |
| meta e carriera | 16 | 1 | ore di gioco, due finali in due partite |
| **Totale** | **246** | **55** | |

| Da dove | Traguardi | Che cosa vuol dire |
|---|---|---|
| dallo stato dal vivo | 121 | posizione, flag, karma, compagnia, timer, statistiche del cronista |
| dall'inventario | 42 | condizioni sull'inventario |
| da timer e alcol | 4 | timer e alcol dello stato dal vivo |
| da un campo nuovo | 2 | cavalli |
| dall'esperienza | 9 | uccisioni riconosciute dall'esperienza |
| dal registro degli eventi | 70 | eventi del motore |

### 4.2 Le regole che valgono per tutti

- **Varietà prima della quantità.** I livelli intermedi dei sotterranei non sono più traguardi, ma **barre di avanzamento** sulle carte d'ingresso e di fondo («Destard 2/4»). Allo stesso modo ogni condizione a soglia restituisce anche «n su soglia», e la carta disegna la barra (`critica_traguardi.md`, L5). Oggi il sito sa farlo solo per le statistiche già contate (`cronaca_sintesi`, `W:api.php:294`).
- **Testi.** Imperativo in seconda persona, nessun aggettivo che fissi il genere dell'Avatar (per questo «Ricco sfondato», «Fulmineo» e «Candido» hanno cambiato titolo), termini del glossario (`traduzione/glossario.md`). Le descrizioni dei traguardi non segreti non rivelano i segreti: `shame_4` e `despise_3` sono stati riscritti.
- **Spoiler.** Oltre a `segreto`, un campo `spoiler` da 0 a 2 per le carte che anticipano luoghi o fatti (elenco in `traguardi_verificati.md`, §12.3). I segreti non si scrivono «in rune con il titolo vero», perché resterebbe leggibile nel testo della pagina: il sito continua a non mandare il titolo (`critica_estetica.md`, §3).
- **Carriera.** Ore giocate, sessioni, Quaderno, disegni e finali multipli contano su tutte le partite (§2.7).
- **Aiuti.** Il menu dei trucchi di Iolo e il corno d'argento (tre serpenti da 91 punti d'esperienza a ogni uso, `L:usecode.lua:41-63`) gonfiano i traguardi di uccisioni ed esperienza. La partita segnata «con aiuti» mostra il segno anche sui traguardi (D6).
- **Sospesi.** Quattro traguardi restano in elenco ma non si pubblicano prima di un collaudo o di una taratura: `la_mano_tesa`, `giro_del_mondo`, `una_stagione` e `in_un_lampo`. Per questi ultimi due mancano i giorni reali di una partita finita.
- **Il catalogo esistente** va toccato in due punti:
  - `NOMI_CATEGORIA` in `W:assets/traguardi.js:5-6` conosce nove categorie: le nuove comparirebbero con la chiave grezza;
  - `g_dungeon_tutti` dice «grandi dungeon»: il glossario vuole «sotterranei» (`glossario.md:35`).

  Il campo `tessera` per l'icona di ogni traguardo va nella funzione `T()` del cronista (`cronista.py:564`) per i traguardi generali, a mano nel catalogo per gli altri.

**Le categorie nella pagina.** Lo studio aggiunge sei categorie alle nove di oggi. Propongo di mostrarne quattordici, ciascuna con la sua tessera. Le icone nuove le ho provate a 3× su pergamena; le altre sono verificate dalla critica dell'estetica.

| Categoria nella pagina | Che cosa raccoglie | Tessera |
|---|---|---|
| Missioni | come oggi | 571, Libro delle Profezie |
| Viaggi | `viaggio` di oggi, più i traguardi di esplorazione in superficie e dei mezzi | 614, sestante |
| Sotterranei (nuova) | ingressi, fondi, grotte, traversate, santuari gargoyle | 1134, scala a pioli in discesa (obj 305) |
| Incontri | come oggi, più i nuovi | 402, «Parla» |
| Virtù | come oggi, più i nuovi | una runa, 872-879: l'ankh 592 resta alla sezione Traguardi, perché la critica ha segnalato il doppio uso |
| Crescita | come oggi, più i nuovi | 527, scudo magico |
| Combattimento e bestiario | `combattimento` di oggi più `bestiario` | 554, spada |
| Magia | come oggi, più i nuovi | 596, bastone |
| Economia (nuova) | | 608, monete d'oro |
| Vita quotidiana (nuova) | | 656, pagnotte |
| Curiosità | come oggi, più i nuovi | 694, sfera di cristallo |
| Segreti | come oggi, più i nuovi | 575, chiave |
| Sfide (nuova) | | 559, spada di vetro |
| Carriera (nuova) | `meta` | 409, il pulsante «salva» del gioco |

La scelta fra questa proposta e le dodici categorie dello studio così come sono è la decisione D8.

### 4.3 Trenta esempi rappresentativi

| Traguardo | Che cosa chiede | Categoria | Perché è interessante |
|---|---|---|---|
| Il cuore dell'Inganno (`deceit_4`) | Tocca il fondo di Deceit, al quarto livello. | Sotterranei | riconosce il sotterraneo dall'ingresso preso (traduzione delle coordinate di `enter_dungeon`), con la barra 1/4 … 4/4 |
| Dall'Ingiustizia alla Cupidigia | Scendi da Wrong e torna in superficie da Covetous, o al contrario. | Sotterranei, segreto | le due reti sono una sola, verificato sulla mappa dei livelli |
| Remi nel buio | Naviga in scialuppa sotto terra. | Sotterranei, segreto | la scialuppa si porta a spalla e naviga nelle fogne di Britain e fino al covo di Phoenix |
| Il bordo del mondo | Naviga fino al margine estremo della mappa, dove Phoenix giura che le navi cadono fra le stelle. | Viaggi, segreto | cita Phoenix (`B083_Phoenix.u6s:28`) |
| Ammazzadraghi | Abbatti un drago. | Combattimento | senza registro lo riconosce l'esperienza: 73 è solo del drago |
| Divide et impera | Abbatti venti melme: ogni colpo che non le finisce le moltiplica. | Combattimento | la meccanica vera della melma (`actor.lua:1111-1113`) |
| Il forziere che morde | Scopri a tue spese che non tutti i forzieri sono forzieri. | Combattimento, segreto | il mimic ha l'obj del forziere |
| Kal Lor | Impara Aiuto, l'unico incantesimo che nessun mago vende. | Magia, segreto | sta solo nel libro del castello: prenderlo è un furto. *Nota dell'8/10/2026: «l'unico» era sbagliato, perché nessun mago vende nemmeno Armageddon (58/112), che regala il fuoco fatuo (`src/converse/B102_Wisp.u6s:56`). Dalla F6.0 il testo dice «uno dei due incantesimi che nessun mago vende» (`mappa/web/dati/traguardi_nuovi.json:2657`, `mappa/studio/traguardi_verificati.md:209`)* |
| La fine del mondo | Lancia Armageddon. Sopravvivono solo chi lo lancia e Lord British: fallo su un salvataggio di cui puoi fare a meno. | Magia, segreto | onesto sul prezzo |
| Arcobaleno in bottiglia | Bevi pozioni di tutti e otto i colori. | Magia | l'evento va prima dello `switch` dei colori |
| Gli otto compagni | Ritrova tutti gli otto compagni della Ricerca dell'Avatar. | Incontri | Geoffrey, Mariah, Jaana, Julia e Katrina, oltre ai tre di sempre |
| Di casa a Origin | Conosci Dr. Cat, Chuckles e Monsieur Loubet. | Incontri, segreto | omaggio dichiarato come cultura dei fan, non come fatto |
| L'ambasciatore | Accompagna Beh Lem al cospetto di Lord British. | Incontri, segreto | un gargoyle alla corte di Britannia |
| Guerrieri del Destino | Riunisci nella compagnia Gwenno, Sentri e Gorn. | Incontri | vecchi compagni d'avventura che ti riconoscono (`B032_Gorn.u6s:14`, `B087_Sentri.u6s:11`) |
| Niente patti coi ladri | Rifiuta l'accordo che Boskin ti propone dalla sua cella. | Virtù, segreto | uno dei tre bit di dialogo liberi e significativi trovati in tutti i 200 listati |
| Sette anni di sfortuna | Rompi uno specchio. | Virtù, segreto | −10 di karma, regola nascosta del motore |
| Le otto parole | Pronuncia il mantra giusto davanti a ognuno degli otto campi di forza dei santuari. | Virtù | oggi lo scioglimento dei campi non si vede |
| Una flotta tutta tua | Possiedi gli atti di proprietà di due imbarcazioni. | Economia | quattro armatori in quattro città |
| La panoplia incantata | Possiedi elmo, scudo e armatura magici. | Economia | cinque, tre e cinque esemplari in tutto il mondo |
| Burro fatto in casa | Trasforma il latte in burro con la zangola. | Vita quotidiana | due zangole in tutta Britannia |
| Il re dell'osteria | Bevi otto bicchieri senza smaltire la sbornia. | Vita quotidiana | già oltre 3 si barcolla |
| Guardiano della notte | Resta in superficie dieci ore di gioco fra il tramonto e l'alba, senza dormire. | Vita quotidiana | esclude il sonno e i salti di tempo |
| Eeek! | Prova a far montare a cavallo Sherry. | Segreti | «I'm afraid of horses!» (`u6_usecode.cpp:2249`) |
| Lunga vita al re | Alza la mano su Lord British e scopri che non può morire. | Segreti | i PF tornano a 255 a ogni colpo (`actor.lua:1052-1053`) |
| L'autore e il suo libro | Porta Le Caverne di Freitag nella Tana del Gatto, da Dr. Cat. | Segreti | un omaggio per chi sa |
| Pietre | Suona per intero la canzone che Selganor ti insegna in numeri. | Segreti | la canzone vera del gioco, riconosciuta nota per nota |
| Il topo che salvò due mondi | Arriva al finale con Sherry nella compagnia. | Sfide | valutata sullo stato del finale |
| Nessuna ombra | Arriva al finale senza aver mai perso un punto di karma. | Sfide, segreto | esclude i caricamenti |
| I tre moschettieri | Porta Iolo, Shamino e Dupre all'ottavo livello. | Crescita | si sale solo meditando |
| Due volte Avatar | Porta a termine l'impresa in due partite diverse. | Carriera | il primo traguardo fra partite |

### 4.4 In che ordine si accendono

| Gruppo | Traguardi | Che cosa serve | Fase |
|---|---|---|---|
| Subito | 95 | solo tipi di condizione che il cronista ha già (`vero()`, `cronista.py:234-283`) | F5.2 |
| Estensioni del cronista | 66 | otto tipi nuovi, fra cui profondità, traversate, punti, quantità, collezioni, «posseduti almeno una volta», più una ventina di statistiche nuove, tutte su dati che già arrivano | F5.2 |
| Identità della partita e carriera | 7 | §2.7 | F5.2 |
| Un campo nuovo | 2 | l'obj di ogni membro (cavalli) | F5.5 |
| Telemetria del motore | 78 | registro degli eventi | F5.6 |

---

## 5. La direzione artistica

### 5.1 L'idea

**Il portale è lo schermo del gioco allargato.** Fuori c'è il nero del monitor VGA. Dentro c'è la pergamena, chiusa dalla cornice di fiamme di `PAPER.BMP`. Sopra, come nell'introduzione, il titolo sul nero. Ogni sezione è un oggetto o un riquadro che chi ha giocato riconosce:

- la finestra dei messaggi per il diario;
- il libro degli incantesimi per la magia;
- la scheda del personaggio per le statistiche;
- i cartigli del finale per le pagine da leggere;
- la barra dei comandi per la navigazione.

Oggi il sito non usa nulla della grafica già estratta. Nessun file PHP, JS o CSS nomina `assets/u6/`. I colori sono un «marrone e oro» inventato (`W:assets/stile.css:1-5`), il carattere è Georgia, le icone sono simboli Unicode (`W:assets/diario.js:6-11`), le medaglie sono cerchi sfumati. Il rifacimento è soprattutto di foglio di stile, più qualche funzione JavaScript: la struttura delle pagine (`testata()` e `piede()`, `W:inc/comune.php:26-55`) regge.

Sei regole, corrette dalla critica:

1. **Solo i colori della tavolozza del gioco** (`ul6/U6PAL`, con la stessa conversione delle immagini estratte, `mappa/strumenti/estrai_grafica.py:33-35`). Ogni colore del CSS porta accanto il suo indice. Niente sfumature: i «gradienti» sono i gradini di una rampa, per esempio la fiamma 32-3e.
2. **Pixel interi.** Un pixel di gioco vale 2 px. Le immagini si ingrandiscono solo di fattori interi, con `image-rendering: pixelated`. I font di gioco hanno corpo 8, 12 o 16 volte il pixel di gioco, non numeri fissi, così restano nitidi anche con la «scala dei pixel». Le cornici si ripetono con `repeat` o `space`, mai `round`, che riscala le fette di un fattore non intero. Unica eccezione dichiarata: il logo a 1×.
3. **La luce viene da nord-est**, come nei pulsanti della barra dei comandi (tessere 384-415, lette pixel per pixel): chiaro in alto e a destra, scuro a sinistra e in basso, ombra verso sud-ovest.
4. **Tre voci tipografiche, ognuna al suo posto**:
   - **U6 Pergamena** (il font 8×8 di `U6.CH`) per ciò che nel gioco è interfaccia: comandi, numeri, date, righe di cronaca;
   - **U6 Narrativa** (il font proporzionale di `U6.SET`) per titoli ed etichette;
   - un **carattere di lettura** d'epoca per ogni testo che superi due righe (D12).

   A queste si aggiunge **U6 Rune** per cartelli e iscrizioni.
5. **Le icone sono tessere del gioco.** Mai più simboli Unicode.
6. **Movimento come nel gioco, e poco.** L'ankh che gira al prompt, la freccia di «continua», i colori del fuoco che ruotano. Si spegne tutto se il sistema chiede meno movimento.

### 5.2 Le risorse reali

| Risorsa | Da dove | Uso | Stato |
|---|---|---|---|
| Cornice dello schermo | `W:assets/u6/carta.png` (`PAPER.BMP`, 320×200), ricavata da `studio/strumenti/ritagli.py`, funzione `cornice` | bordo di ogni pagina | verificata pixel per pixel dalla critica |
| Rotolo | `ul6/NEWMAGIC.BMP` (144×82): pergamena, due colonne di fiamma, filo nero, smusso grigio e rullo, uguale riga per riga fra i due cappucci | finestra della cronaca, dialoghi, popup della Mappa, avvisi, editor del Quaderno | il ritaglio di `PAPER.BMP` dello studio porta con sé macchie nere della cornice e si ripete male: si rifà da `NEWMAGIC.BMP` |
| Cartigli di fiamma | `forme/end-10/11/12.png` (già estratti); `ul6/BLOCKS.SHP`, altri quattro cartigli (da estrarre) | pagine di lettura, traguardi sbloccati | misure confermate |
| Vellum e pulsanti con scritta | `ul6/VELLUM1.SHP`: un vellum di fiamme di 284×118 (creazione del personaggio, `L:intro.lua:1712`) e i pulsanti «Continue», «ESC-Abort»… | schede alte e dialoghi; modello dei pulsanti di modulo | da estrarre; se ne usa la costruzione, perché le scritte sono inglesi |
| Tessere | `W:assets/u6/tessere.png` (2048 tessere, 64 per riga) | tutte le icone | numeri verificati su `ul6/BASETILE`; per le pagine senza mappa, un foglio ridotto con le sole icone (oggi 293 KB) |
| Ritratti | `W:assets/u6/ritratti/`: 194 ritratti numerati e 12 dell'Avatar | compagnia, mercanti, album, statistiche | pronti |
| Illustrazioni | `forme/titles-00.png` (logo); `gypsy-199.png` (l'Avatar di pietra e l'ankh nel lago: Traguardi); `intro_2-01.png` con `intro_3-00.png` (cielo e cerchio di pietre: Diario, Statistiche); `end-02.png` (il Codex aperto: Missioni, Manuale); `intro_3-06.png` (la mano con la pietra lunare: Quaderno); `gypsy-00.png` (la zingara: Penumbra) | intestazioni | pronte; da non usare i marchi ORIGIN e «Lord British Production» |
| Il bosco e il carro | `ul6/WOODS.SHP` (320×200 e 191×200) | intestazione di Personaggi | da estrarre |
| Carta del mondo | `ul6/WORLDMAP.BMP`, 128×128, un pixel per chunk | fondo delle mappe di calore, minimappa, «mappa esplorata» | da estrarre (stesso formato di `PAPER.BMP`) |
| Puntatori del mouse | `ul6/U6MCGA.PTR`: 0 la freccia (11×15), 1 il mirino (9×9), 2-9 le frecce di direzione | cursore del sito e del disegno | decodificati dalla critica con `tools/u6lzw.py` e `u6shp` |
| Font | `W:assets/u6/font/u6-pergamena.woff2`, `u6-narrativa.woff2`, `u6-rune.woff2`, da `mappa/strumenti/genera_font.py` | tutto il testo di gioco | da correggere (§5.3) |
| Barra del karma | `N:gui/widgets/karma_bar.cpp:40-42` | colonna della Mappa, Statistiche | colori 04, 06, 0e, 02, 0b, contorno 00 |
| Striscia del cielo | `N:views/sun_moon_strip_widget.cpp:61-152` | testata di ogni pagina | il porting in JavaScript è equivalente al C++ (verificato dalla critica) |

Le estrazioni nuove vanno in `estrai_grafica.py`. La tupla delle forme sta alle righe 105-106. `NEWMAGIC.BMP` e `WORLDMAP.BMP` si leggono come `carta()`. Va estratto anche `MAINMENU.SHP` dalla build, l'unica forma tradotta, perché oggi lo strumento legge solo `ul6/` (riga 23). La tabella «Rigenerare» di `mappa/LEGGIMI.md` va aggiornata con `genera_font.py`, `genera_album.py` ed `estrai_grafica.py`, che oggi non nomina.

### 5.3 Le scelte principali

**Colori.** I token del foglio di stile vengono solo dalla tavolozza, con l'indice accanto. Quelli che contano (i contrasti sono ricalcolati dalla critica):

| Ruolo | Colore | Indice | Note |
|---|---|---|---|
| pergamena | `#fff7c3` | 31 | il fondo dello schermo del gioco (`N:screen/game_palette.cpp:96-98`) |
| inchiostro | `#820000` | 48 | il testo della finestra dei messaggi (`N:fonts/u6_font.h:25`); 9,92:1 sulla pergamena |
| inchiostro delle scene | `#690800` | 3e | i cartigli del finale; 11,83:1 |
| parola chiave | `#aa0000` | 04 | al posto del rosso 0c del gioco, che sulla pergamena fa solo 2,89:1 |
| fiamma | `#ffef86` → `#690800` | 32-3e | bordi e barre di avanzamento |
| selezione | `#5555ff` | 09 | la riga sotto il comando scelto (`N:gui/widgets/command_bar.cpp:419-420`) |
| ombra dei pulsanti | `#aa5500` | 06 | |
| famiglie dei pulsanti | salmone 40, blu 09, rosso 04, magenta 0d, grigio 07 | | come nella barra dei comandi |
| fuoco e magia che ruotano | e0-e7, e8-ef | | `game_palette.cpp:148-149` |

L'oro (36) non si usa mai per il testo sulla pergamena (1,40:1): solo per ombre e riempimenti. Anche l'icona del traguardo nel diario va in inchiostro, oppure sul sigillo d'oro.

**Caratteri.**

- Si tengono i **nomi che il sito ha già**: U6 Pergamena, U6 Narrativa, U6 Rune (`genera_font.py:4-6`). Le migliorie dello studio entrano nello **stesso generatore**, invece di farne un secondo con nomi diversi:
  - simboli d'interfaccia nell'area privata di Unicode (freccia «continua», l'ankh che gira, ♂ e ♀);
  - maiuscole accentate, disegnate con l'accento sopra la cella perché il gioco non le ha;
  - « » · … — e il segno di grado.
- **Due difetti da correggere** nel generatore:
  - l'ankh ☥ è preso dal glifo 0x0a, che in `U6.CH` è vuoto (`genera_font.py:88`): l'ankh vero sono i glifi 0x05-0x08 (`N:gui/widgets/msg_scroll.cpp:1014`);
  - U6 Narrativa ha due righe sotto la linea di base invece di una (`genera_font.py:109`).
- Non si copiano dall'originale i byte che la traduzione ha riusato per le accentate (`|`, `{`).
- **Carattere di lettura**: la proposta è URW Bookman, già installato, ridotto a circa 20 KB per stile (licenza AGPL con eccezione per i font). In alternativa P052, stile Palatino, o un font OFL da scaricare (D12). Corpo 17 px, interlinea 28, righe di al più 62 caratteri.
- **Rune**: solo testo in maiuscolo e senza accenti (con `U6.normalizza`, `W:assets/comune.js:16`). U6 Rune copre solo i caratteri stampabili, e il minuscolo esce in alfabeto gargoyle.

**Cornici.** Tre, con le loro fette:

- **schermo**: la cornice derivata, 16 pixel per lato, ripetuta;
- **rotolo**: da `NEWMAGIC.BMP`;
- **cartiglio** o **vellum** per le pagine di lettura e i traguardi sbloccati.

**Pulsanti.**

- **Navigazione**: quadrati di 20 pixel di gioco con faccia, luce, buio e ombra della famiglia, e la tessera dentro. Quelli che nel gioco sono già pulsanti (384-388, le viste della compagnia) si usano così come sono. Il pulsante scelto ha la riga blu sotto, come nel gioco. Premuto, il pulsante si sposta di un pixel verso l'ombra.
- **Moduli** (Salva, Annulla, Elimina): costruiti come il pulsante «Continue» di `VELLUM1.SHP`, cioè faccia 40, luce 80, buio 47, ombra 39. Il testo è in 3e (5,38:1): l'oro del gioco sul salmone farebbe 1,57:1. L'iniziale rossa e l'ombra restano come decoro. Salva è grigio con la tessera 409, Elimina è rosso.

**Icone.** Le tabelle dello studio sono verificate, con quattro correzioni:

- l'ankh 592 resta alla sezione Traguardi, e la categoria Virtù prende una runa;
- l'icona del veicolo è l'atto di proprietà navale 688, non il libro 690;
- l'insegna 1240 per le città a 3× sembra una pagnotta (verificato): va sostituita;
- nella tabella delle statistiche la chiave giusta è `esperienza_guadagnata`, e manca `finale`.

Eventi del diario:

| Evento | Tessera | Evento | Tessera |
|---|---|---|---|
| sessione | 890, falò acceso | luogo | 614, sestante |
| profondità | 630, scala di legno | incontro | 402, «Parla»; nei popup il ritratto |
| compagnia | 384, vista della compagnia | livello di un personaggio | 527, scudo magico |
| karma | una runa | oggetto | 623, zaino |
| missione | 691, pergamena | traguardo | l'ankh del font, in inchiostro |
| morte | 892, lapide | finale | 570, il Codex |
| veicolo | 688, atto navale | portali | 605 lunare, 603 rosso |
| lingua gargoyle | un glifo gargoyle | partita | 409, «salva» |
| schermata (nuovo) | 678, quadro | record (nuovo) | 527 con il sigillo |

**Cursori.** Il puntatore 0 del gioco, la freccia, per tutto il sito; il mirino 1 (punto caldo 8,8 a 2×) per il disegno sulla Mappa. La tessera 365 dello studio è il cursore di bersaglio sulla mappa di gioco, non il puntatore del mouse.

**Cielo dal vivo.** In testata la striscia di sole e lune, calcolata con le formule del motore dai campi `ora` e `data` che `vivo.json` porta già. Correzioni della critica:

- sottoterra la volta della caverna vale per i livelli 1-4; al livello 5 il gioco mostra la superficie (`sun_moon_strip_widget.cpp:50-53`);
- l'eclissi si ricava dal timer 15;
- un'eclissi fuori dalle ore 5-19 non deve mandare in errore il calcolo;
- nella Mappa la striscia **non sostituisce** il cursore dell'ora (0-23, `W:index.php:46`), che serve anche per le agende notturne. Ne diventa l'illustrazione, con la scritta «ora scelta», per non confonderla con il cielo dal vivo della testata.

**Movimento.** La brace che corre sul bordo solo sull'ultimo traguardo sbloccato, o al passaggio del puntatore. Su decine di schede tremerebbe tutta la pagina.

### 5.4 La navigazione: nove voci in tre gruppi

Con Statistiche, Personaggi e Archivio le sezioni diventano nove. Propongo di raggrupparle come le famiglie di pulsanti del gioco, in tre gruppi separati da uno spazio:

| Gruppo | Sezioni | Famiglia | Tessere |
|---|---|---|---|
| **Il viaggio** | Mappa · Diario · Quaderno | salmone, i verbi del gioco: guardare, raccontare, scrivere | 693 telescopio · 691 pergamena · 689 calamaio |
| **La compagnia** | Personaggi · Traguardi · Statistiche | magenta, come le viste della compagnia e del personaggio | 385 la vista del personaggio (`N:views/inventory_view.cpp:221`) · 592 ankh · 861 meridiana |
| **La biblioteca** | Manuale · Incantesimi · Archivio | blu, come «Lancia» e il libro | 570 il Codex · 568 libro di magia · 678 un quadro (obj 143) |

- **Sul computer**: la riga di data sopra i pulsanti, come nel gioco. Proposta: la forma numerica del gioco, «` 7-04-0161 Vento:N`» (`N:core/game_clock.cpp:292-296`), con la data per esteso al passaggio del puntatore (D16). Sotto ogni pulsante, l'etichetta in U6 Narrativa.
- **Sulla Mappa** la testata è **compatta**: niente fascia nera e niente etichette, che restano nel suggerimento e per i lettori di schermo. Oggi tutte le pagine stanno sotto una testata di 52 px (`W:assets/stile.css:2`): la testata completa ne occuperebbe quasi 200.
- **Sul telefono** nove pulsanti da 40 px non stanno in 320 px. Proposta: in basso, fissi, quattro pulsanti più «altro». «Altro» è la freccia magenta 388 del gioco e apre un rotolo con i tre gruppi. I quattro di serie sarebbero Mappa, Diario, Personaggi e Quaderno (D11).
- Una variabile `--alto-barra` si somma a tutto ciò che oggi è ancorato in basso: le pagine, la mappa, le coordinate, gli avvisi e l'attribuzione di Leaflet (`stile.css:33`, `36`, `124`, `222`).

### 5.5 Che cosa cambia, pagina per pagina

**Mappa: lo schermo di gioco.** È la pagina più vista e l'unica non ancora provata in un prototipo: va prototipata **prima** di scriverla.

- La colonna laterale passa a destra, larga 272 px, come le viste del gioco. Non basta spostarla: oggi è a sinistra per costruzione (`#mappa { left: 270px }`, `stile.css:33`, e le regole del telefono). A destra stanno il controllo del disegno (`W:assets/disegno.js:199`), le coordinate e gli avvisi, che vanno ricollocati.
- Nella colonna, dall'alto:
  - la striscia del cielo;
  - la compagnia come la vista del gioco: sprite a 2× dal campo `o` di `personaggi.json`, nome e salute nei colori del motore (48; rosso sotto 10; verde se avvelenato, `N:actors/u6_actor.cpp:1677-1686`, ma il veleno richiede il campo `stato`, §2.5), con un segno oltre al colore;
  - la barra del karma del gioco;
  - il rotolo con le ultime righe della cronaca e il prompt `>` con l'ankh che gira, che è anche la ricerca.
- **Segnaposto**:
  - l'Avatar è la sua tessera 1785, oppure quella del veicolo quando è a bordo;
  - i PNG sono il loro sprite rivolto in basso, invece dei cerchi colorati di oggi (`W:assets/app.js:137-153`);
  - gli oggetti, ai livelli di ingrandimento alti, sono la loro tessera;
  - la legenda usa le tessere.

  Prima va controllato che le mappe ad alta risoluzione non disegnino già oggetti e PNG.
- Le etichette dei luoghi sono in U6 Narrativa con un contorno nero. Le coordinate si leggono «come il sestante»: il sestante italiano scrive «O» per l'ovest, ma la sfera di cristallo accetta solo N, S, E e W. Nel portale quindi si scrive **W** (`critica_meccaniche.md`, proposta 7).
- Due strati nuovi: «Calore» e «La via percorsa» (§3.7); più tardi la velatura della mappa esplorata (§6).

**Diario: la finestra dei messaggi e il libro.**

- La cronaca sta nel rotolo, una riga per evento in U6 Pergamena, con la tessera dell'evento. Sotto, la data reale e la data di Britannia, entrambe in U6 Pergamena grigia: la critica ha segnalato l'incoerenza dello studio.
- Nomi di luoghi e persone come parole chiave in 04, collegati: `rif` porta già l'entità (`cronista.py`, eventi `luogo` e `incontro`). In fondo, il prompt con l'ankh che gira.
- Le missioni stanno nei cartigli, con i passi fatti segnati dall'ankh, quelli da fare dalla casella vuota 410, e una barra di fiamma.
- Righe nuove: resoconto della sessione, record, schermate.

**Traguardi: la sala delle medaglie.**

- Intestazione con l'Avatar di pietra (`gypsy-199.png`). Riepilogo «23 su 392» in U6 Narrativa grande, con una barra di fiamma.
- Traguardo sbloccato: cartiglio, medaglia uguale al pulsante della famiglia della categoria con la tessera del traguardo, sigillo con l'ankh.
- Da sbloccare: bordo grigio, casella vuota 410 e, se c'è, la barra «640/1000». Segreto: bordo tratteggiato e la scritta «SEGRETO» in rune.
- Le quattordici categorie del §4.2 come filtri, ciascuna con la sua tessera. Per la categoria Virtù, le otto rune (tessere 872-879) si accendono: va deciso se per il possesso della runa o per i traguardi di quella virtù (D15). Il possesso non chiede annotazioni, perché le rune sono gli oggetti 242-249 dell'inventario.

**Quaderno: la pergamena da scrivere.**

- Il foglio sta nel rotolo, con il testo nel carattere di lettura e il cursore del testo in inchiostro.
- I tag sono sigilli di ceralacca.
- I sei colori delle note e dei disegni diventano indici della tavolozza. Le note li salvano per nome (`W:api.php:16`), quindi il cambio vale anche per quelle vecchie: basta aggiornare le tabelle dei valori (`W:assets/disegno.js:7`, `app.js:12`).
- L'elenco degli appunti si scrive come le righe della cronaca.

**Manuale: il Compendio.** Capitoli come dorso di libro, pagine nei cartigli, capolettera in U6 Narrativa, scansioni incorniciate dallo smusso grigio. La tabella del quiz anti-copia è impaginata come la scheda del personaggio.

**Incantesimi: il libro di magia del gioco.**

- Vista «Libro», un cerchio per pagina, su `NEWMAGIC.BMP` a 2×, con il numero romano grande e le frecce blu 412 e 413 per voltare pagina.
- Nomi brevi del gioco, con il nome intero al passaggio del puntatore.
- Reagenti con le loro tessere 576-583, al posto dei pallini colorati di oggi (`W:assets/incantesimi.js:5-14`).
- Contorno BluGlo sulla scheda aperta.
- Il **calcolatore dei reagenti** (§6) mette accanto a ogni formula quante volte la si può lanciare.

**Statistiche.** Vedi §3.

**Personaggi e Archivio.** Vedi §5 bis.

> **Decisioni sulla Mappa (30 settembre 2026, dopo il prototipo):** l'utente ha approvato tutte le scelte consigliate dalla critica del prototipo (`scratchpad/f54`): ricerca solo nel prompt del rotolo con risultati su una riga; cassetto sotto circa 1024 px e sui tablet in verticale, colonna compatta alla scala 3×; barra del disegno nella colonna come comando «Disegna»; oggetti da vicino con la cornice del colore della categoria; PNG a pallino fino allo zoom 4 e sprite dal 5; rotolo a 17 colonne come il gioco; compagnia al più 5 righe con le frecce; barra del karma verticale con il nome della fascia sotto la compagnia; salute 04/6d sulla pergamena con i segni «!» e «V»; con «Dal vivo» i PNG seguono l'ora del gioco finché non si sposta il cursore; PNG «fantasma» accettati per ora con il contorno; foglio sprite ridotto al posto di tessere.png.

### 5.6 Preferenze, stampa, peso

- **Tre preferenze per chi guarda**, salvate nel browser come le altre:
  - «testo leggibile» porta i messaggi dal font 8×8 al carattere di lettura;
  - «scala dei pixel» (1×, 2×, 3× o automatica) ricalcola il pixel di gioco e con lui i corpi dei font;
  - **«a lume di candela»** mette fondo 8f `#28200c` e testo pergamena (14,86:1). Il sito di oggi è scuro, e si usa spesso di sera accanto al gioco: una pergamena abbagliante a tutto schermo toglierebbe una cosa che l'utente ha già (D13).
- **Stampa**: via fiamme, nero e animazioni; restano i font e l'inchiostro. Serve per il resoconto della sessione e la «Cronaca dell'Avatar».
- **Icona della scheda del browser**: la tessera dell'ankh in PNG, dichiarata `image/png` (oggi è un SVG, `W:inc/comune.php:31`).

### 5.7 Il prototipo

`studio/prototipo/index.html` con `stile.css`, apribile dal disco. Contiene:

- la fascia nera con il logo;
- lo schermo con la cornice di fiamme;
- la barra dei comandi a icone, sette voci, con Diario scelto;
- la striscia del cielo alle 10 del 4 luglio;
- la cronaca nel rotolo con sei eventi e l'ankh che gira;
- una pagina di lettura in un cartiglio con un cartello in rune;
- i traguardi nelle tre forme: sbloccato, con il contatore, segreto;
- un campionario di colori e caratteri.

Le schermate sono in `studio/_lavoro/proto_desk.png` e `proto_tel.png`.

Rispetto al progetto, il prototipo va aggiornato in cinque punti:

- nove voci in tre gruppi;
- i nomi dei font del sito;
- il rotolo da `NEWMAGIC.BMP`;
- le cornici con `repeat`;
- la brace solo sull'ultimo traguardo.

Non verificati: Firefox e Safari, gli stati al passaggio e alla pressione, e soprattutto **la pagina Mappa**, che non c'è.

---

## 5 bis. Le tre richieste nuove: Personaggi, Archivio, ritratti sostitutivi

### 5 bis.1 Personaggi: l'album dei PNG incontrati

**I dati ci sono già.** `W:dati/album.json` è generato da `mappa/strumenti/genera_album.py` dai dialoghi tradotti, con quelli di `mod/converse/` al posto degli originali (righe 70-71). Ha 200 voci, una per dialogo:

- i 186 PNG con nome (id 2-187);
- 14 figure speciali: Mondain, Minax, Exodus, gli otto altari, la Singolarità, il fuoco fatuo, la guardia.

Ogni voce porta nome e aspetto in italiano, la presentazione (la prima risposta a «lavoro», 182 voci su 200), la città, il livello, il ritratto (192 voci), se può unirsi alla compagnia (15) e il nome del dialogo.

Un difetto da correggere: 30 voci non hanno città, e fra queste 16 PNG veri come Gwenneth, Xiao, Nicodemus e Tobatha. Il generatore cerca il luogo più vicino **entro 60 caselle** dal punto di `luoghi.json`, partendo dalla prima posizione dell'agenda (`genera_album.py:86-94`). Quei punti sono gli ingressi, e le città sono più larghe. Basta la stessa regola delle «zone» del cronista, 80 caselle per le città e 20 per il resto (`zona()`, `cronista.py:298-310`; `ZONA_CITTA`, riga 57), così album e diario dicono la stessa cosa.

**La figurina.** È la vista del ritratto del gioco: ritratto 56×64 centrato e nome sotto (`N:views/portrait_view.cpp:122-127`), su pergamena con lo smusso grigio. Sotto, nel rotolo, l'aspetto come lo dice «Guarda» e la presentazione. Poi:

- **dove e quando**: le righe dell'agenda di `personaggi.json` («dalle 9 alle 18 al banco, a 362,364»), con il pulsante «mostra sulla Mappa a quest'ora»;
- **il primo incontro**: data reale e data di Britannia, dall'evento `incontro` del cronista (`confronta()`, `cronista.py:464`, con `rif` uguale al numero del PNG), e il luogo;
- **missioni collegate**: i passi del catalogo con una condizione sui suoi flag, fatti e da fare;
- **che cosa sai di lui**: i bit di dialogo scoperti sul totale dei bit che i listati accendono per quel PNG (291 coppie in tutto, `traguardi.md`, §0; *nota dell'8/10/2026: 300 sui byte fissi dalla F6.1, `strumenti/genera_album.py`, `bit_accesi`*);
- **conversazioni**: quante, quante domande, le parole chieste, con il registro del motore (§2.4);
- **appunti collegati** nel Quaderno e le schermate dove compare (per luogo e momento).

**Chi non hai ancora incontrato.** Un ritratto è un rettangolo pieno, quindi un filtro scuro darebbe solo un rettangolo nero. La sagoma giusta è lo **sprite** del PNG rivolto in basso, spento in grigio (08/16): dice il mestiere (guardia, mago, contadino) senza svelare il volto (`critica_estetica.md`, L7). Il nome diventa «???», la città resta visibile. Con il livello di spoiler «Tutto» si vede ogni cosa.

**Le barre di completamento**, in cima:

- totale (186);
- per città: le dodici città, il castello di Lord British e gli altri luoghi;
- compagni (15);
- gargoyle (i PNG della Terra dei Gargoyle, 164-177);
- altari dei santuari (192-199);
- cameo, cioè gli omaggi dei fan come Dr. Cat, Chuckles e Monsieur Loubet (110, 10, 158).

**Ordinamenti e filtri**: per città, per ordine d'incontro, per nome, solo i compagni, solo quelli che hanno qualcosa da dirti per una missione aperta.

**Intestazione**: il bosco e il carro della zingara di `WOODS.SHP`.

**Fattibilità**:

- la pagina e le barre si fanno subito con `album.json`, `personaggi.json`, il catalogo e la cronaca (`cronaca_sintesi`, `W:api.php:294`);
- il conto delle conversazioni arriva con il registro del motore.

### 5 bis.2 Archivio: le schermate, annotate, cercabili e condivisibili

**Come si scatta.**

- Alt+S salva la schermata in `screenshotpath` con il nome `scummvm-<gioco>-NNNNN.png`. Il nome è il primo libero (`backends/graphics/sdl/sdl-graphics.cpp:380-407`). La cartella si passa a riga di comando con `--screenshotpath` (`base/commandLine.cpp:109`, `727`): `gioca.sh` la punta a `privato/schermate/arrivo/`.

**Una cosa da sapere.** In ScummVM la schermata è quella della **finestra**, non lo schermo 320×200 del gioco. Con il motore grafico OpenGL si legge la finestra intera, alle sue dimensioni (`backends/graphics/opengl/opengl-graphics.cpp:1770-1772`), comprese le bande nere e l'eventuale filtro. Due rimedi:

- **subito**: il cronista riconosce il riquadro del gioco e, se l'ingrandimento è intero e senza filtro, lo riporta a 320×200 esatti. Altrimenti tiene l'immagine com'è. Quanto spesso riesca dipende dalle impostazioni grafiche in uso (**da verificare**);
- **più tardi**: un tasto di Nuvie «Schermata per il diario» che scrive lo schermo di gioco a 8 bit nella sua tavolozza. Il motore sa copiare una parte dello schermo (`Screen::copy_area`, `N:screen/screen.h:118`, già usata per le miniature, `N:gui/widgets/map_window.cpp:2448`) e ScummVM sa scrivere PNG (`Image::writePNG`, `scummvm-it/image/png.h:94`).

**Che cosa fa il cronista**, che gira insieme al gioco:

1. vede il file nuovo, aspetta che sia fermo, lo sposta in `privato/schermate/AAAA/` con un nome suo, fa la miniatura (Pillow);
2. aggancia l'ultimo stato: data reale, data e ora di gioco, luogo (con `zona()`, come il diario), livello e coordinate, motore, partita, compagnia;
3. registra la schermata in `cronaca.sqlite` (tabella `schermate`) e scrive nel diario «Schermata: Britain, 4 luglio 161, ore 10:00», con la tessera del quadro.

**La pagina Archivio.**

- Una galleria a pellicola di miniature, raggruppate per partita e giorno, dentro la cornice dello schermo.
- La schermata aperta si vede a scala intera: 320×200 a 2× o 3×, sempre in multipli interi, come fosse il monitor.
- Accanto, la scheda: dove e quando, il punto sulla Mappa con un clic, la compagnia di quel momento, le righe del diario di quel minuto.
- **Annotazioni e tag** con lo stesso sistema del Quaderno: un appunto di tipo nuovo `schermata`, con `rif` = `schermata:ID`. Va aggiunto `schermata` ai tipi ammessi (`TIPI_APPUNTO`, `W:api.php:17`); l'appunto vive in `appunti.sqlite`, che Apache può scrivere.
- **Ricerca e filtri**: testo delle annotazioni, tag, luogo, livello, partita, periodo reale e di gioco, compagno presente. Dalla Mappa si possono vedere le schermate scattate in una zona, come strato.

**Condividere** (D18). Il sito intero è dietro la Basic Auth (`W:.htaccess:11-14`). Per condividere una schermata scelta:

- un **collegamento pubblico** con un gettone casuale lungo e non indovinabile;
- il gettone si **revoca** quando si vuole;
- è registrato in una tabella `condivisioni` di `appunti.sqlite`;
- la pagina pubblica `condivisa.php` è l'unico file con un'eccezione alla Basic Auth nel `.htaccess` (resta la sola connessione cifrata, riga 8). Serve solo l'immagine e, se si sceglie, la didascalia: niente mappa, niente diario, niente nomi di file interni. L'immagine la manda PHP da `privato/`, che resta vietata all'accesso diretto (`W:privato/.htaccess:2`);
- poi «**copia per il forum**» (il BBCode per phpBB con il collegamento), «copia il collegamento» e «scarica».

**Permessi.** `privato/` è della persona che gioca, gruppo `www-data`, e il sito ci legge soltanto. Le schermate le scrive il cronista, le annotazioni e le condivisioni PHP in `privato/appunti/`: la divisione dei compiti resta quella di oggi.

**Traguardi collegati** (di carriera, facoltativi): «Il pittore di corte» per dieci schermate annotate, «Cartoline da Britannia» per una schermata in ogni città. Non sono nell'elenco dei 248: si aggiungono se la sezione piace.

### 5 bis.3 Ritratti sostitutivi (facoltativi)

**L'idea.** Chi vuole può dare a un personaggio, per esempio l'Avatar, un ritratto proprio. Resta sempre facoltativo e si torna all'originale con un clic.

**Come si fa, senza toccare il motore.**

- I ritratti del gioco stanno in `PORTRAIT.A`, `PORTRAIT.B` (i PNG) e `PORTRAIT.Z` (l'Avatar), 56×64 a 8 bit, compressi con l'LZW di Origin (`N:portraits/portrait_u6.cpp:127-155`; misure in `portrait.h:33-34`).
- ScummVM li apre dalla cartella del gioco (`config_get_path`, `portrait_u6.cpp:57-71`), cioè da `build/ul6`. Riscrivendo quei tre file cambiano quindi i ritratti nel gioco.
- Gli strumenti ci sono: `tools/u6lib.py` sa riscrivere la libreria (`write`, riga 25) e `tools/u6lzw.py` sa comprimere (`compress`, riga 48) in modo identico all'originale.
- Il ritratto dell'Avatar è quello scelto alla creazione: il suo numero è il byte 0x1c72 di OBJLIST (`portrait_u6.cpp:80-84`).

Lo studio proponeva anche un aggancio nel motore ScummVM. Non serve: basta la riscrittura dei file.

**Il percorso.**

1. **Nel portale**, dalla figurina del Personaggi: «ritratto personale» → carica un'immagine → il browser la ritaglia e la riduce a 56×64 e la porta nella **tavolozza del gioco**, con il colore più vicino oppure con il retino (D17). L'anteprima è affiancata all'originale, a 2×. Si escludono gli indici che il motore fa ruotare (e0-ef), altrimenti il ritratto lampeggerebbe come un braciere. Poi si conferma.
2. PHP salva il PNG in `privato/appunti/ritratti/NNN.png`, l'unica cartella dove Apache scrive.
3. **Il cronista** lo convalida: PNG 56×64, solo indici ammessi, aperto senza seguire collegamenti simbolici, come fa già con il suo lucchetto (`cronista.py`, `main()`, `O_NOFOLLOW`). Poi lo copia in `privato/ritratti/`.
4. **Uno strumento nuovo**, `ritratti.py applica` o `ripristina`, riscrive `PORTRAIT.*` in `build/ul6` dai ritratti personali, e salva gli originali la prima volta. `gioca.sh` lo chiama prima di avviare il gioco.

**Un'attenzione.**

- **La build cancella `build/ul6`** e la ricopia dall'originale (`tools/u6it.py:694-697`), quindi anche i ritratti sostituiti. Per questo lo strumento si riapplica a ogni avvio, ed è lo stesso problema del salvataggio (§7, F5.0).

**Privacy.** Un ritratto fatto da una foto di una persona vera resta privato: non va mai nella condivisione pubblica delle schermate, e l'Archivio avvisa se una schermata condivisa contiene un ritratto personale (per esempio durante un dialogo). Nell'album una levetta mostra l'originale o il personale.

---

## 6. Meccaniche nuove, comodità ed extra

### 6.1 Le regole comuni

Il gioco si può toccare per tre strade, con limiti diversi (`meccaniche.md`, §1; `critica_meccaniche.md`):

- **Dialoghi modificati** (`mod/converse/`), come la missione di Quenton. Possono leggere e scrivere i flag di tutti i PNG, dare e togliere oggetti, cambiare il karma, leggere il karma (variabile 20, `N:core/converse.h:63`) e il lavoro del PNG in quel momento (variabile 32). Non posano oggetti sulla mappa e non spostano i PNG.
- **ScummVM**: C++ nella patch e Lua in `ultima.dat`.
- **Portale e cronista**: indipendenti dal motore, con tutto ciò che sta in `vivo.json`.

Le regole:

1. **Ogni comodità di ScummVM è un'opzione**, in un menu «Comodità» nuovo, con una **modalità purista** che le spegne tutte. Il menu di gioco ha nove pulsanti in un array da nove e un'altezza fissa (`N:menus/game_menu_dialog.h:44`, `game_menu_dialog.cpp:43`): per il decimo si allargano entrambi.
3. **Missioni con PNG esistenti** e bit di dialogo liberi, verificati su tutti i listati.
4. **Parole chiave nuove di al più quattro caratteri.** L'originale confronta le prime quattro lettere, ScummVM la chiave intera (`N:core/converse_interpret.cpp:1186-1216`).
5. **Oggetti di missione presi da chi li porta.** `OBJINPARTY` guarda tutta la compagnia e restituisce il portatore (`converse_interpret.cpp:999-1011`). `DELETE` e `GIVE` invece agiscono sull'attore indicato. L'idioma giusto è quello di Sandy con l'uovo (`src/A075_Sandy.u6s:24`): prendere l'oggetto dal portatore restituito. L'oro invece si paga dall'Avatar, come fa l'originale.
6. **Testi**: scritti in inglese nel listato, tradotti in `dialoghi.po` con il «voi» del glossario, controllati con `tools/qa.py`. «Portale lunare» e «portale rosso», non «portale blu».
7. **Le build non devono più cancellare il salvataggio** (`SAVEGAME`; §7, F5.0).

### 6.2 La classifica

Ordinata per valore su impegno. Impegno: **S** = una sessione di lavoro; **M** = da due a quattro; **L** = un lavoro lungo. La colonna «Fase» rimanda alla roadmap del §7.

**Nel portale, senza toccare il gioco:**

| # | Proposta | Che cosa | Impegno | Valore | Correzioni della critica applicate | Fase |
|---|---|---|---|---|---|---|
| 5 | Livello di spoiler globale | un'impostazione sola (Nessuno, Prudente, Tutto) per strati della mappa, mappa esplorata, missioni, traguardi segreti, destinazioni dei portali, indizi, album | S | alto | sostituisce i due interruttori di oggi (`W:diario.php:27`, `W:traguardi.php:17`); per valere su tutti i dispositivi serve un'azione di scrittura nuova in `api.php` | F5.2 |
| 1 | Lune e portali lunari dal vivo, con pianificatore | Trammel e Felucca nella fase del momento; dove porta adesso un portale lunare; calendario dei prossimi sette giorni di gioco con le finestre per ogni santuario | S | alto | all'ora 0 l'aritmetica va rifatta come in C (`posF < 0` → `+256`); a pari distanza vince Felucca (`N:usecode/u6_usecode.cpp:2632`); le fasi dipendono dal giorno **del mese** (1-28, `N:core/game_clock.cpp:221-227`). La pietra dell'Onestà non è mai una destinazione (`u6_usecode.cpp:2633-2638`; `N:core/weather.cpp:71-76`): prima si fa la prova P8 (D21) | F5.4 |
| 4 | Mappa esplorata | le zone mai attraversate restano velate di pergamena, livello per livello | S | alto | la maschera si salva in una chiave a parte, riscritta solo quando cambia (`salva_memoria()`, `cronista.py:168-172`, riscrive tutto a ogni giro); niente tragitto sul primo stato dopo un caricamento. Fondo possibile: `WORLDMAP.BMP` | F5.4 |
| 6 | La Sfera delle Lune spiegata | la griglia intorno all'Avatar con la destinazione del portale rosso in ogni casella | S | medio | porta a vuoto anche la posizione 0 (`u6_usecode.cpp:2608-2614`), oltre a 12-14; serve la modalità di gruppo (2591-2595); unica condizione: il bit 0x20 di Lord British | F5.4 |
| 7 | Sestante e sfera di cristallo sulla mappa | la posizione come la dà il sestante; con un clic, le coordinate da scrivere nella sfera di cristallo | S | medio | nella sfera N e W sono negativi (`parseLatLongString`, `u6_usecode.cpp:1430-1456`) e si accettano solo N, S, E, W, mentre il sestante italiano scrive «O» (`traduzione/scummvm_extra.po:349-351`): il portale scrive **W**. La sfera può ferire chi la usa (1471-1476) | F5.4 |
| 8a | «Nota dove sono» | apre una nota già posata sull'Avatar, con data e ora di gioco | S | medio | — | F5.4 |
| 12 | Provviste, riposo e sbornia | razioni e bivacchi che bastano; «il riposo tornerà a curare fra N ore» (`N:core/timed_event.cpp:747`, `767`); ebbrezza | S | medio | l'**aglio** è un cibo per il motore ma è un reagente: escluso dal conto | F5.4 |
| 26 | Tracciato del viaggio | il percorso di ogni sessione sulla mappa, con i salti tratteggiati | S-M | medio | interrotto dove c'è un caricamento | F5.2 |
| 13 | Esportazione: la Cronaca dell'Avatar e le copie di sicurezza | pagina stampabile per partita; copia JSON di note, disegni, spunte; note in GeoJSON; CSV delle statistiche | S | medio | estende l'esportazione che il Quaderno ha già (`W:quaderno.php:21`); per la CSP (`W:.htaccess:29`) la pagina stampabile ha un suo file JavaScript | F5.6 |
| 25 | Avvisi | Lord British sul trono mentre sei al castello; portale verso la meta aperto; riposo di nuovo curativo; veleno o salute bassa; ultimo salvataggio lontano; sessione lunga | S-M | medio | ogni avviso nasce da un **cambiamento** fra due stati, non da uno stato, altrimenti due scattano al primo secondo; niente avviso d'eclissi (la lancia il giocatore); le notifiche del browser chiedono una connessione cifrata, e il sito la impone già (`W:.htaccess:6-8`) | F5.6 |
| 23 | Calcolatore dei reagenti | quante volte si può lanciare ogni formula; «lista della spesa» per N lanci | S | medio | «della compagnia» subito, «del solo incantatore» con il proprietario degli oggetti (§2.5) | F5.6 |
| 18 | «Cosa fare adesso» | per ogni missione aperta il prossimo passo, con un indizio a tre gradi secondo il livello di spoiler; in cima ciò che si può fare adesso (PNG presente a quest'ora, luogo vicino) | M | alto | campi `indizi` e `dove` da scrivere per ogni passo del catalogo | F5.6 |
| 29 | Confronto fra partite | entra nella pagina Statistiche (§3.6) | M | medio | dipende dall'identità della partita | F5.6 |
| 27 | Galleria e confronto dei salvataggi | per ogni salvataggio una scheda: data reale e di gioco, luogo, karma, compagnia, missioni; il confronto fra due | M | medio | i salvataggi ScummVM non sono compressi (`N:files/nuvie_io_file.cpp:169`): basta un lettore Python | F5.3 |
| 30 | Botteghe: merci, prezzi e orari | chi vende che cosa, a che prezzo, dove e quando è al banco | M-L | medio | estrazione semiautomatica e revisione: 81 dialoghi tolgono oro, 67 hanno tabelle di dati | F6 |

**Dialoghi nuovi o corretti** (una build, un collaudo come per Quenton):

| # | Proposta | Che cosa | Impegno | Valore | Correzioni della critica applicate | Fase |
|---|---|---|---|---|---|---|
| 2 | Penumbra, veggente del karma (F5 approvata) | per cinque monete, come per il mantra, legge l'aura nelle cinque fasce del gioco; alla visita successiva dice se è cresciuta o calata (tre bit liberi di Penumbra); una conseguenza pratica: sotto 40 un guaritore non cura senza offerta | S | alto | registro al «voi»; paga l'Avatar (`src/A041_Penumbra.u6s:81-85`). La regola della resurrezione (esperienza ridotta sotto 98) è di Nuvie: un dialogo non la deve dare per regola dell'originale | F5.7 |
| L3 | Correzioni di difetti già noti | la colletta che chiede sempre 400 monete; Tobatha che controlla le ferite invece del veleno; il `$0` di Farmer Nash; la chiave di Papà; **l'uovo di Shubin**, consegnabile all'infinito con +5 di karma ogni volta se lo porta un compagno (`src/B054_Shubin.u6s:91-94`) | S-M | medio | l'ultimo è un difetto nuovo trovato dalla critica; si ripara con l'idioma del portatore (§6.1, regola 5) | F5.7 |
| 14 | Il premio di Glen (ripristino) | portata la pala a Mole, Glen ringrazia e concede la ricompensa (`src/B079_Mole.u6s:135`) | S | basso-medio | il passo `glen_4` del catalogo non scatterebbe più: si aggiunge un passo `ricompensa` nella stessa consegna. La ricompensa resta a parole: gli averi del mago si potevano già prendere | F5.7 |
| 15 | Il silenzio di Matt | Anya chiede di ridare l'udito al marito; nessuna magia guarisce Matt, ma la musica gli arriva dalle mani | M | alto | la scena va nel dialogo di **Ariana**, alla taverna fra le 19 e le 21, e lo strumento è il **clavicembalo** a 383,402 (lei lo suona, `src/A013_Ariana.u6s:27`); Tiberius va cercato al lavoro, non a letto; il dono della torta con il controllo del peso; parole chiave di quattro caratteri | F6 |
| 22 | Le rune restituite (Onore, Compassione) | Whitsaber e Ariana prendono in custodia la runa e la ridanno a richiesta | S-M | medio | la runa si prende da chi la porta (altrimenti si duplica); il passo «otto rune» e `g_rune_8` diventano «possedute almeno una volta», altrimenti chi consegna presto non li vede mai | F6 |
| 17 | Il mondo si accorge di te (F6 approvata) | PNG che salutano diversamente secondo imprese e karma | M | alto | serve un **elenco chiuso** (PNG, condizione, frase) prima di cominciare; prima le imprese, che vede ogni giocatore, poi il karma basso, che quasi nessuno raggiunge; i compagni parlano solo quando li si interroga; chi allunga Lord British collauda tutti i suoi rami | F6 |
| 31 | I prezzi della virtù | *scartata*: la soglia di 80 si raggiunge all'inizio, la divisione intera deforma lo sconto, tocca decine di listati. Resta l'idea di un **gesto** una tantum, o di un effetto sotto 20 (D20) | — | — | — | — |

**Comodità di ScummVM** (dietro il menu «Comodità»):

| # | Proposta | Che cosa | Impegno | Valore | Correzioni della critica applicate | Fase |
|---|---|---|---|---|---|---|
| I2 | Menu «Comodità» e modalità purista | la casa di tutte le opzioni | S-M | abilitante | — | F5.5 |
| 3 | Dispensa sicura | al bivacco mai l'**aglio** (67) né l'**uovo di drago** (417); un ordine di preferenza; il messaggio dice che cosa si è mangiato | S | alto | l'aglio si perde molto più spesso dell'uovo (`N:usecode/u6_object_types.h:136`); anche il doppio clic su un reagente chiede conferma; la prova P9 (1° ottobre) ha mostrato che l'originale al bivacco non mangia aglio né uovo e non beve: la dispensa sicura fa come l'originale, bevande comprese, e il riquadro Provviste lo dice | F5.5 |
| 9 | Portachiavi di compagnia (F5 approvata) | una porta si sblocca se la chiave ce l'ha chiunque della compagnia; il portale ha una pagina «Chiavi» | S | medio | il motore **sblocca**, non apre: «sbloccata con la chiave di Iolo»; in modalità solitaria il personaggio comandato non è l'Avatar; per la pagina, `genera_dati.py` deve esportare qualità e fotogramma di porte e chiavi, e descrive il mondo della partita nuova | F5.5 |
| 10 | Reagenti di compagnia e «quali mancano» | il gioco dice quali reagenti mancano; facoltativo, chi lancia attinge a un compagno accanto | S | medio | nomi dal glossario, non gli inglesi di `N:core/magic.cpp:67`; la seconda parte spenta nella modalità purista | F5.5 |
| 11 | Parole cliccabili, rifinitura italiana | le parole con l'accento diventano pulsanti interi | S | medio | oggi il pulsante si ferma alla prima lettera accentata (`N:gui/widgets/converse_gump.cpp:363-378`): «virt» per *virtù*, «citt» per *città*, 32 casi. Lo stile Ultima VII resta un'opzione, non l'impostazione di serie | F5.5 |
| 24 | Ora, calendario e lune in gioco | guardando un orologio o una meridiana, anche la data e dove portano i portali | S-M | medio | con la formula verificata della proposta 1 | F5.5 |
| 19 | Scheda della compagnia dal vivo | ritratto, livello, salute, magia, FOR, DES, INT, stato, oggetti indossati, peso | M | alto | si ha più di quanto diceva lo studio: salute massima = livello × 30 (`N:actors/u6_actor.h:107-109`), magia massima dall'intelligenza, peso massimo = forza × 2 (`N:actors/actor.h:655-656`); Jaana ha magia in ScummVM e non nell'originale | F5.6 |
| 21 | Registro delle conversazioni e «parole mai chieste» | ogni dialogo in un registro cercabile; l'elenco delle parole evidenziate lette ma mai chieste | M | alto | **un file per conversazione**, scritto alla chiusura (`Converse::stop`, `N:core/converse.cpp:352`), niente accodamento | F5.6 |
| 20 | Strumenti che suonano davvero, e «Pietre» | le note suonano (oggi i tasti 0-9 danno solo un avviso di debug, `u6_usecode.cpp:1527-1557`); la canzone di Selganor sblocca un traguardo | M | alto | il titolo italiano è «Pietre»; serve la sequenza intera; le frequenze vanno misurate nell'originale | F5.7 |
| 28 | Diario in gioco (F5 approvata) | un tasto apre nel gioco le ultime pagine della cronaca e le missioni aperte | M | medio | nello stile originale la finestra a pergamena non si apre (`N:views/view_manager.cpp:407-408`): il diario si legge **nella pergamena dei messaggi, pagina per pagina, come i libri** (`u6_usecode.cpp:2431-2460`), la soluzione più fedele | F5.7 |
| 32 | Mappa del mondo in gioco | la sfera di cristallo con una carta al posto delle coordinate, o una «Mappa di Lord British» consultabile | L | medio | il controllo sulla qualità della pergamena va fatto in `has_usecode` (`L:usecode.lua:68-74`), altrimenti tutte le pergamene prenderebbero l'uso. *Nota dell'8/10/2026: oggi `has_usecode` è a `L:usecode.lua:69-75` e la tabella degli usi a `64-67`; la F6 sceglie invece il C++, con il tasto W e la sfera (`PROGETTO_F6.md` §3.9, D42 a)* | F6 |

**Extra nati dalla telemetria:**

| Proposta | Che cosa | Impegno | Note | Fase |
|---|---|---|---|---|
| Resoconto della sessione e bollettini di battaglia | alla chiusura, una pagina di diario: «Sessione di 2 h 10 min: 3 giorni in Britannia, 14 nemici abbattuti (Dupre 6)…»; bollettini narrati delle battaglie | S-M | un solo punto d'aggancio, `chiudi_sessione()` (`cronista.py:207-219`) | F5.6 |
| Iolo canta le gesta al bivacco | una strofa sulle imprese del giorno al posto di «suona una melodia» | M | suona il primo musicista della compagnia (`N:core/timed_event.cpp:816-821`); tocca un testo di gioco (`traduzione/scummvm.po:1488`): va in «Comodità», spento nella modalità purista (D20). *Nota dell'8/10/2026: oggi `bard_play` è a `N:core/timed_event.cpp:924-933` e la voce a `traduzione/scummvm.po:1506-1509` (`PROGETTO_F6.md` §3.6)* | F6 |

### 6.3 Che cosa prepara la F7 (il multigiocatore)

L'identità stabile della partita e il livello di carriera (§2.7), l'esportazione e l'archivio delle partite, la galleria dei salvataggi (27), il confronto fra partite (29) e la condivisione delle schermate sono tutti pezzi che una Britannia a più giocatori riusa. Nessuna proposta di questo documento la ostacola: lo stato delle mod sta nei flag di dialogo, che il salvataggio conserva.

---

## 7. Roadmap

Ogni fase si pubblica da sola e lascia il sito in ordine. Il progetto si muove mentre si lavora: **prima di aprire una fase si rileggono i file di `mappa/`**, senza fidarsi dei numeri di riga di un documento. Impegno: **S** = una sessione di lavoro, **M** = da due a quattro, **L** = un lavoro lungo.

| Fase | Contenuto | Tocca | Dipende da | Impegno | Alla fine si vede |
|---|---|---|---|---|---|
| **F5.0 Lotto zero** | **build che conserva `SAVEGAME`** (copia e ripristino attorno allo svuotamento di `build/ul6`, `tools/u6it.py:694-697`); **identità della partita** (impronta, richieste dal sito, cambio di partita come sessione nuova); euristica dei compagni caduti (karma −5); le prove del §2.9 | `tools/u6it.py`, `mappa/cronista.py`, `W:api.php` | — | M | poco di nuovo a vista, ma il salvataggio al sicuro dalle build e partite ben distinte |
| **F5.1 Estetica: fondamenta e pagine di testo** | `genera_font.py` corretto; estrazioni nuove (`NEWMAGIC`, `BLOCKS`, `VELLUM1`, `U6MCGA.PTR`, `WOODS`, `WORLDMAP`, `MAINMENU` della build); colori, cornici, pulsanti, `tessera()`; testata a nove voci in tre gruppi; Diario, Traguardi, Quaderno, Manuale, Incantesimi; cielo dal vivo; tre preferenze; stampa; icona del sito | `W:assets/`, `W:inc/comune.php`, `mappa/strumenti/` | — | L | il portale vestito da Ultima VI, Mappa esclusa |
| **F5.2 Statistiche di oggi e traguardi senza motore** | `telemetria.py` (parte dei campioni); tabelle `sessioni`, `serie`, `calore`, `record`, `tracce`; le azioni nuove dell'API; pagina Statistiche prima versione (§3.8); strati «Calore» e «La via percorsa»; i 168 traguardi dei gruppi 1-3 (§4.4) con i tipi nuovi e le barre di avanzamento; livello di carriera; livello di spoiler globale; le quattordici categorie | `mappa/`, `W:` | F5.0, F5.1 | L | la sezione Statistiche; i 168 traguardi nuovi che non chiedono il motore (tre restano sospesi) |
| **F5.3 Personaggi e archivi** | pagina Personaggi (con la correzione delle città in `genera_album.py`); Archivio delle schermate (`gioca.sh` con `--screenshotpath`, cronista, pagina, annotazioni, ricerca; condivisione se D18); ritratti sostitutivi (se D17); galleria dei salvataggi (27) | `gioca.sh`, `mappa/`, `W:` | F5.0, F5.1 | M-L | l'album dei personaggi, l'archivio delle schermate, la galleria dei salvataggi |
| **F5.4 La Mappa come schermo di gioco** | prima un prototipo; poi colonna a destra con cielo, compagnia, barra del karma, rotolo; segnaposti a sprite; lune e portali (1, dopo la prova P8), mappa esplorata (4), Sfera spiegata (6), sestante e sfera di cristallo (7), «nota dove sono» (8a), provviste (12) | `W:` | F5.1; prove P8 e P9 | M-L | la Mappa come lo schermo del gioco, con l'astronomo e la carta che si scopre |
| **F5.5 Il motore racconta** | ScummVM: `misc/telemetry`, funzione Lua con guardia, contesto d'attacco a pila, agganci del §2.4, `vivo.json` arricchito (§2.5), contatore dei caricamenti; menu «Comodità» e modalità purista; dispensa sicura (3), portachiavi (9), reagenti (10), parole cliccabili (11), ora e lune in gioco (24). `tools/scummvm-it.patch` e `ultima.dat` rigenerati | `scummvm-it/`, `tools/` | F5.0 | L | nel gioco, le comodità; nel portale, ancora niente di nuovo, ma i dati arrivano |
| **F5.6 Statistiche complete** | assorbimento della coda, rami, conteggi, battaglie, record, bestiario (`W:dati/bestiario.json`), compagnia, libro mastro, sapere, confronto fra partite; i 78 traguardi del motore; resoconto della sessione; avvisi (25); esportazione (13); scheda della compagnia (19); calcolatore dei reagenti (23); registro delle conversazioni (21); «cosa fare adesso» (18) | `mappa/`, `W:` | F5.5 | L | gli Annali completi, tutti i 394 traguardi, il registro dei dialoghi |
| **F5.7 Dialoghi e diario in gioco** | Penumbra (2), correzioni dei difetti noti (L3, con Shubin), premio di Glen (14), strumenti che suonano e «Pietre» (20), diario in gioco (28); una build, collaudo | `mod/converse/`, `traduzione/`, `scummvm-it/` | F5.0 (build), F5.5 (menu) | M | la veggente del karma e il diario nel gioco; F5 chiusa |

**Stato (7 ottobre 2026).** F5.0-F5.7 fatte, collaudate e pubblicate: **la F5 è chiusa**. La F5.7 ha portato Penumbra veggente del karma, le correzioni dei dialoghi (colletta, Tobatha, Farmer Nash, chiave di Papà, uovo di Shubin, Beh Lem con la compagnia piena, pagnotte di Cullen), il premio di Glen (passo `becchini/ricompensa`), gli strumenti che suonano in ScummVM (con «Pietre» riconosciuta come prima) e il diario nel gioco (tasto J, `privato/diario_gioco.txt` scritto dal cronista, §9 di `TELEMETRIA.md`). Collaudo: un difetto, corretto (la finestra di testo teneva solo le ultime 100 righe). Scoperta: la lingua gargoyle sta in OBJLIST a 0x1c4f. Decisione dell'utente sulla F5.7 (7/10/2026): per l'uovo di Shubin l'utente ha chiesto la soluzione più bilanciata, cioè il karma **una volta sola** (dopo la F5.7). Prossima: F6, progetto in `PROGETTO_F6.md`.

**Che cosa si può fare in parallelo.** F5.1 e F5.2 si possono intrecciare: prima i colori e i font, poi la pagina nuova direttamente nello stile nuovo. F5.5 tocca solo il motore, e può procedere accanto a F5.3 e F5.4.

**Dopo la F5.**

- **F6, il mondo reagisce e le piccole missioni** (approvata):
  - il silenzio di Matt (15);
  - le rune restituite (22);
  - il mondo si accorge di te (17), con l'elenco chiuso;
  - le botteghe (30), anche come strato della Mappa;
  - l'eventuale «gesto» della virtù al posto dei prezzi della virtù (31);
  - la mappa del mondo in gioco (32);
  - Iolo che canta al bivacco.
- **F7, il multigiocatore persistente** (approvata): parte dall'identità della partita, dalla carriera, dall'esportazione e dagli archivi (§6.3).

---

## 8. Le decisioni che servono

> **Decisioni prese il 24 settembre 2026:** l'utente ha scelto **tutte le opzioni consigliate** (la prima di ogni domanda), comprese le proposte aggiuntive: quattro pulsanti sul telefono Mappa, Diario, Personaggi, Quaderno; riduzione dei ritratti al colore più vicino con il retino come scelta; Iolo che canta al bivacco e il «gesto» della virtù (D20, senza una raccomandazione) restano da confermare quando si arriva alla F6; si comincia da F5.0, poi F5.1 intrecciata con F5.2, poi F5.3 (D22).

Per ogni domanda la prima opzione è quella che consiglio, salvo dove è detto altrimenti.

### A. Dati e partite

**D1. Come riconosciamo una partita?** Oggi la riconosce il nome dell'Avatar, e due campagne con lo stesso nome si fondono.

- (a) Un'impronta automatica (motore, nome, primo giorno di gioco, ritratto e caratteristiche iniziali), più «nuova partita», «unisci» e «dividi da qui» dal sito. **Consigliata.**
- (b) Solo il nome, più i comandi dal sito.
- (c) Come oggi.

**D2. Dopo un caricamento, che cosa contano le statistiche?**

- (a) Due letture: «la storia» (di serie per uccisioni, oro, incantesimi) e «tutto il vissuto» (di serie per il tempo reale e la presenza). **Consigliata.**
- (b) Solo la storia che resta.
- (c) Tutto ciò che si è vissuto, anche i tentativi annullati.

**D3. Le stime entrano nei totali?**

- (a) Sì, con il segno «stima». **Consigliata.**
- (b) Restano in un conto separato.
- (c) No, si mostra solo ciò che è esatto.

**D4. Il registro grezzo degli eventi si tiene?**

- (a) A partita finita si archivia compresso e restano gli aggregati. **Consigliata.**
- (b) Si tiene tutto per sempre (decine di MB in cento ore, stima).
- (c) Si cancella dopo l'assorbimento.

**D5. Come si accende il registro in ScummVM?**

- (a) Con un interruttore a sé nelle opzioni, acceso di serie quando si gioca con `gioca.sh`. **Consigliata.**
- (b) Insieme alla posizione dal vivo, con la stessa voce.

**D6. Che cosa fa di una partita una partita «con aiuti»**, esclusa dai record di sempre e segnata sui traguardi?

- (a) Solo i trucchi veri: modalità dio, lancio illimitato, voci del menu di Iolo che creano oggetti o cambiano flag e attributi. **Consigliata.**
- (b) Anche l'uso del corno d'argento, che evoca serpenti da 91 punti d'esperienza.
- (c) Nessun contrassegno.

### B. Statistiche e traguardi

**D7. Il nome della sezione.**

- (a) «Statistiche» nel menu, «Annali del viandante» come titolo. **Consigliata.**
- (b) «Statistiche» e basta.
- (c) Un altro nome.

**D8. Le categorie dei traguardi nella pagina.**

- (a) Le quattordici del §4.2: nuove Sotterranei, Economia, Vita quotidiana, Sfide e Carriera; bestiario dentro Combattimento. **Consigliata.**
- (b) Le nove di oggi più le sei dello studio così come sono (quindici).
- (c) Poche macro-categorie: Mondo, Persone, Imprese, Curiosità.

**D10. Carriera e voci sospese.**

- (a) I traguardi di carriera valgono una volta su tutte le partite; i quattro sospesi escono solo dopo collaudo o taratura. **Consigliata.**
- (b) Tutto per partita, come oggi, e si pubblica tutto subito.

### C. Estetica e navigazione

**D11. La navigazione a nove voci.**

- (a) Tre gruppi da tre (il viaggio, la compagnia, la biblioteca); sul telefono quattro pulsanti più «altro». **Consigliata.**
- (b) Otto voci, con Manuale e Incantesimi riuniti in «Biblioteca».
- (c) La barra dei comandi in basso anche sul computer, come nel gioco.

Sul telefono, quali quattro? Proposta: Mappa, Diario, Personaggi, Quaderno.

**D12. Il carattere di lettura** per i testi lunghi.

- (a) URW Bookman, già installato, sapore da manuale di gioco di ruolo di fine anni Ottanta. **Consigliata.**
- (b) P052, disegno Palatino, più classico e stretto.
- (c) Un font a licenza aperta da scaricare (EB Garamond, Alegreya).

**D13. Chiaro o scuro.**

- (a) Pergamena di serie, e «a lume di candela» come preferenza per la sera. **Consigliata.**
- (b) Solo pergamena, come il gioco.
- (c) «A lume di candela» di serie, come oggi il sito è scuro.

**D14. «Cerchio» o «grado»?** I dialoghi italiani del gioco dicono «Cerchio» (`traduzione/dialoghi.po:8820`, «In quale Cerchio desidera studiare…»), come il Compendio e il sito. Il libro degli incantesimi del gioco scrive invece «I / grado», dall'inglese «1ST / level» (`traduzione/scummvm_extra.po:945-980`).

- (a) «Cerchio» nel portale; il libro del gioco resta com'è. **Consigliata.**
- (b) «Grado» anche nel portale, per fedeltà al libro.
- (c) «Cerchio» anche nel libro del gioco, se entra nello spazio (**da verificare** a 320×200).

**D15. Le otto rune della sala dei traguardi si accendono…**

- (a) quando la runa è nello zaino: un segnale del gioco, senza annotazioni. **Consigliata.**
- (b) quando c'è almeno un traguardo di quella virtù.

**D16. La riga di data in testata.**

- (a) Numerica come nel gioco, «7-04-0161 Vento:N», con la data per esteso al passaggio del puntatore. **Consigliata.**
- (b) Per esteso, «4 luglio 161 · ore 10:00».

### D. Le sezioni nuove

**D17. Ritratti sostitutivi.**

- (a) Sì, per qualunque personaggio, sempre reversibili. **Consigliata.**
- (b) Sì, ma solo per l'Avatar.
- (c) No.

E la riduzione alla tavolozza del gioco: con il colore più vicino (più pulito) o con il retino (più fedele alle sfumature)? Proposta: il colore più vicino, con il retino come scelta nell'anteprima.

**D18. Condividere le schermate.**

- (a) Un collegamento pubblico per ogni schermata scelta, con un gettone revocabile, più «copia per il forum» e «scarica». Richiede un'eccezione alla Basic Auth per una sola pagina. **Consigliata.**
- (b) Solo «scarica» e il BBCode; l'immagine la carica a mano chi condivide.
- (c) Nessuna condivisione.

### E. Meccaniche

**D19. Il livello di spoiler.**

- (a) Tre livelli (Nessuno, Prudente, Tutto), di serie «Prudente», salvato sul server così vale su ogni dispositivo. **Consigliata.**
- (b) Due livelli.
- (c) Salvato solo nel browser.

**D20. Le comodità di ScummVM e i testi del gioco.**

> Precisazione del 1° ottobre 2026: la modalità purista lascia accese anche le **parole accentate cliccabili** (il pulsante tronco «virt» è un difetto della traduzione, non del gioco), e la **dispensa sicura** fa come l'originale (prova P9): al bivacco niente aglio, uovo di drago né bevande.

- (a) Comodità accese di serie, tutte spegnibili, con la modalità purista a un clic. La dispensa sicura, che ripara un tranello più che aggiungere una comodità, resta accesa anche nella modalità purista, salvo spegnerla a mano. **Consigliata.**
- (b) Modalità purista di serie; le comodità si accendono una per una.

In più: Iolo che canta le gesta al bivacco (cambia una riga di gioco) sì o no? E il «gesto» della virtù al posto dei prezzi della virtù, per la F6, sì o no?

**D21. I portali lunari e il santuario dell'Onestà.** Se la prova mostra che l'originale porta all'Onestà quando prevale Trammel in fase 0:

- (a) si corregge il motore ScummVM (un indice) e il portale segue l'originale. **Consigliata.**
- (b) ScummVM resta com'è.

### F. L'ordine

**D22. Da dove si comincia?**

- (a) F5.0, poi estetica e statistiche di oggi intrecciate (F5.1 con F5.2), poi le sezioni nuove. **Consigliata**: i risultati si vedono presto e nulla dipende dal motore.
- (b) Prima il motore (F5.5), per avere subito le statistiche complete.
- (c) Prima Personaggi e Archivio (F5.3).

---

## Fonti

- **Studi e critiche**, in `studio/`: `telemetria_studio.md`, `traguardi.md`, `estetica.md`, `meccaniche.md`, `critica_telemetria.md`, `critica_traguardi.md`, `critica_estetica.md`, `critica_meccaniche.md`, `aggiunte_utente.md`; il prototipo in `studio/prototipo/`.
- **Rilette per questo documento**, alle versioni delle 15:35:
  - `mappa/LEGGIMI.md`, `tools/README.md`;
  - `mappa/cronista.py`, per intero;
  - `mappa/strumenti/genera_album.py`, `genera_font.py`, `estrai_grafica.py` (parte);
  - `W:inc/comune.php`, `W:api.php` (parte), `W:.htaccess`, `W:privato/.htaccess`, `W:assets/traguardi.js` (parte);
  - `W:dati/album.json`, `catalogo.json`, `traguardi_generali.json`, `luoghi.json`, `personaggi.json` (voci citate), `nomi_oggetti.json`;
  - `gioca.sh`, `tools/u6it.py` (build), `tools/u6lib.py` e `u6lzw.py` (funzioni);
  - `N:misc/live_state.cpp`, per intero;
  - `N:script/script_actor.cpp` (setter dei PF), `N:portraits/portrait_u6.cpp`, `N:views/actor_view.cpp`, `inventory_view.cpp`, `portrait_view.cpp` (righe citate), `N:gui/widgets/karma_bar.cpp` (colori), `N:usecode/u6_usecode.cpp` (portali lunari, sestante, meridiana, argano, polvere, clavicembalo), `N:core/weather.cpp` (pietre lunari);
  - `scummvm-it/backends/graphics/sdl/sdl-graphics.cpp`, `backends/graphics/opengl/opengl-graphics.cpp` (schermate), `base/commandLine.cpp`, `image/png.h`, `N:screen/screen.h`;
  - `traduzione/scummvm_extra.po` (scheda e libro), `traduzione/dialoghi.po` (Cerchio), `traduzione/glossario.md`;
  - `ul6/` (elenco dei file grafici), `W:assets/u6/tessere.png` (icone nuove provate a 3×, `studio/_lavoro/icone_cat.png` e `icone_f5b.png`).
- **Allegato**: `studio/traguardi_verificati.md`, l'elenco completo dei 246 traguardi nuovi.
