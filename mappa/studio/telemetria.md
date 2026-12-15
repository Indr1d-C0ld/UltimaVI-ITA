# Telemetria e sezione Statistiche: studio

*24 settembre 2026 · area: registro di telemetria del motore, assorbimento nel cronista, pagina Statistiche del sito Britannia.*
*Tutto quello che segue è progetto: nel progetto non è stato modificato nulla.*

Ogni affermazione sul codice cita file e riga (o funzione) di quello che ho letto. I percorsi brevi valgono così:

| Abbreviazione | Percorso |
|---|---|
| `nuvie/…` | `scummvm-it/engines/ultima/nuvie/…` |
| `lua/…` | `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/…` |
| `mappa/…` | `mappa/…` (cronista, sito) |

Dove scrivo **da verificare** non ho potuto provarlo senza avviare il gioco: è un'ipotesi ragionata, non un fatto.

---

## 0. In breve

- **Oggi** il cronista riceve un'istantanea al secondo (`vivo.json`) e ne ricava una ventina di contatori (`mappa/cronista.py:124-132`, `236-348`). Basta per il diario, non per le statistiche: non sa chi ha colpito chi, con cosa, quale incantesimo è partito, da chi hai comprato.
- **La proposta** è un secondo canale, un **registro di eventi** scritto dal motore. Ogni evento sta su una riga JSON, la coda è la cartella `privato/telemetria/` e il flush avviene una volta al secondo. Il cronista lo assorbe in tabelle SQLite aggregate per sessione, per partita e su tutte le partite.
- **Gli eventi** nascono da circa 40 punti precisi: un terzo nel Lua (combattimento, magia, furti) e il resto nel C++ (dialoghi, usecode, salvataggi). Il Lua di ScummVM **non può scrivere file**, quindi serve una funzione `telemetria()` esposta dal C++ (§1.2, V1).
- **Molto è già possibile senza toccare il motore** (fase T0, §7): tempo per regione e mappe di calore di presenza, calendario delle sessioni, karma nel tempo, oro, scorte, incantesimi appresi, uccisioni stimate, sbronze.
- **Due probabili difetti del diario** sono emersi leggendo il codice (§1.3). Le morti dell'Avatar probabilmente sfuggono al campionamento al secondo, e un compagno caduto viene registrato come «lascia la compagnia». Sono da verificare, ma la telemetria li risolve comunque.
- **La pagina Statistiche** («Annali del viandante») ha 13 sezioni. I grafici sono SVG disegnati a mano in ES5, senza librerie. Le mappe di calore hanno la risoluzione dei *chunk* 8×8 della mappa originale e si sovrappongono anche alla Mappa come strato Leaflet. Ci sono poi il calendario delle sessioni, il karma a fasce, il bestiario con le tessere originali e l'albo dei record su tre ambiti.
- **35 proposte** numerate al §9.

**Decisioni che spettano all'utente**

1. Statistiche «canoniche» (solo la storia che resta dopo i ricaricamenti) o «vissute» (anche i tentativi poi annullati)? La proposta è di tenere entrambe, con le canoniche di serie (§3.6).
2. Il registro grezzo si tiene per sempre (qualche decina di MB in 100 ore, §3.7.8) o si compatta dopo la fine di una partita?
3. Registrazione accesa di serie insieme alla posizione dal vivo, oppure un interruttore a sé nelle Opzioni di gioco?
4. Il nome della sezione: «Statistiche» nel menu e «Annali del viandante» come titolo?

---

## 1. Il punto di partenza

### 1.1 Cosa arriva oggi al cronista

`vivo.json` è scritto da `nuvie/misc/live_state.cpp:92-170` ogni 1000 ms (`LIVE_STATE_INTERVAL`, riga 43), chiamato dal ciclo principale `Game::play()` (`nuvie/core/game.cpp:635`).

| Campo | Dove |
|---|---|
| x, y, z, ora, data, karma, nome | `live_state.cpp:114-119` |
| quest, gargoyle, alcol, riposo | `live_state.cpp:118-119` |
| veicolo | solo se `party->is_in_vehicle()` (riga 119): **il cavallo non c'è** |
| compagnia: n, nome, x, y, z, liv, pf, pfmax, esp | righe 120-131 |
| flag di dialogo di 256 attori | righe 133-138 |
| 16 timer, 8 pietre lunari | righe 139-148 |
| inventario ricorsivo `[obj, qual, qta]` | righe 71-81, 149-155 (dal vivo) |
| finale | `live_state_ending()` righe 172-176 |

Il cronista ne ricava i contatori `stat` (`cronista.py:124-132`): passi (254-260), portali rossi e lunari (261-271), compagni_max (281), livello_max (289), morti e resurrezioni (292-298), esperienza guadagnata (299-302), riposi (304-305), png_conosciuti (321), giorni (339-342), karma_max (343), luoghi, città, dungeon e livelli (344-348), sessioni e secondi di gioco (371-379, 387-393, 412-416).

### 1.2 Vincoli tecnici trovati nel codice

- **V1. Il Lua di ScummVM non scrive file.** `luaL_openlibs` apre anche `io` e `os` (`nuvie/script/script.cpp:529`; `scummvm-it/common/lua/linit.cpp:21-22`). Però `io.open` passa da `LuaFileProxy::create`, che restituisce un `LuaFileRead` per ogni nome diverso da `config.lua` (`common/lua/scummvm_file.cpp:28-32`). Il suo costruttore fa `assert(mode == "r")` e chiama `error()` se il file non si apre (righe 238-242), e `write()` restituisce 0 (righe 268-271). **Serve quindi una funzione C++ registrata per il Lua**, sul modello di `translate` (`script.cpp:556-557`, `2442-2450`).
- **V2. ScummVM non apre file in aggiunta.** `Common::FSNode` offre solo `createWriteStream(bool atomic = true)` (`scummvm-it/common/fs.h:286`). `live_state.cpp:158-169` lo usa in modo atomico, con scrittura a parte e poi rinomina. Da qui la scelta di una **coda di segmenti numerati**, uno per flush, al posto di un unico file che cresce (§3.5).
- **V3. Il ciclo principale non gira durante gli effetti bloccanti.** `AsyncEffect::run()` (`nuvie/core/effect.cpp:1847-1859`) fa girare `Game::update_once()` (`game.cpp:652-672`), che **non** chiama `live_state_update` (chiamata solo in `play()`, riga 635). Tutto ciò che accade fra due campioni durante una dissolvenza è invisibile al campionamento al secondo.
- **V6. Trucchi.** Esistono la modalità dio (`nuvie/core/game.h:249-251`), il lancio illimitato (261-263), `hackmove` (`nuvie/core/events.cpp:798`), i codici ALT (`Events::alt_code`, `events.cpp:1625`: teletrasporto 214/314, resurrezione 501, polimorfismo 456) e il menu segreto di Iolo (A004). I record e i confronti devono saperlo, altrimenti un colpo da 255 della modalità dio diventa «il colpo più forte» (`lua/actor.lua:966-968`).

### 1.3 Difetti probabili del diario emersi dallo studio (da verificare in gioco)

- **D1. Le morti dell'Avatar probabilmente non vengono viste.** `actor_dead` azzera i PF e alza `g_avatar_died` (`lua/actor.lua:1224-1227`). Poi `actor_avatar_death` fa la dissolvenza con `fade_out()` (riga 3728, cioè `AsyncEffect` in `script.cpp:3641-3646`), cura tutti con `party_heal()` (riga 3743) e sposta la compagnia (3745). Siccome durante la dissolvenza `vivo.json` non si aggiorna (V3), il cronista confronta un campione con PF > 0 e uno con PF pieni, e la condizione di `cronista.py:293` (`pf == 0`) non scatta quasi mai. Il fatto va verificato morendo apposta con il cronista acceso. **Rimedio immediato (T0):** riconoscere la morte dal salto verso (307,352,0) con PF pieni e orologio avanzato fino all'udienza di Lord British (`get_LB_to_throne`, `actor.lua:3708-3715`). Il punto è già noto al cronista (`cronista.py:265`). **Rimedio vero (T1):** l'evento `morte_avatar`.
- **D2. Un compagno caduto viene scritto come «lascia la compagnia».** `U6Actor::die` lo toglie dall'elenco con `party->remove_actor(this, true)` (`nuvie/actors/u6_actor.cpp:1480-1481`). `remove_actor` tiene il flag IN_PARTY ma decrementa `num_in_party` (`nuvie/core/party.cpp:184-201`). `live_state` percorre solo i membri in elenco (`live_state.cpp:120-131`) e il cronista legge l'assenza come uscita (`cronista.py:279-280`). **Rimedio:** un campo `caduti` in `vivo.json` con gli attori che hanno IN_PARTY acceso e il flag di morte (`actor.h:317-326`), o l'evento `morte` (§3.2).
- **D3. Correzione minore alla ricerca.** `mappa/ricerca/meccaniche.json` («Esperienza», campo `riconoscimento`) dice «demone 68». Con la formula di `lua/actor.lua:1077` e i dati della riga 94 si ottiene (35+26+31+100+20+10)/4 = **55**. Il drago (73) è corretto. La tabella completa è al §3.4.

---

## 2. Catalogo delle statistiche

**Legenda della colonna «Fase»**

- **T0**: già ricavabile oggi dai dati di `vivo.json`, serve solo lavoro nel cronista.
- **T1**: richiede un punto di aggancio nel motore ScummVM.
- «stima»: dedotto per differenza, non osservato come evento.

«Hook» indica il punto preciso in cui il motore emette l'evento. I nomi degli eventi sono quelli del §3.2.

### 2.1 Combattimento

| # | Statistica | ScummVM (hook) | Fase |
|---|---|---|---|
| C1 | Uccisioni per specie | Attribuzione: ramo mortale di `actor_hit` (`actor.lua:1067-1105`) con il contesto d'attacco. Fatto: `U6Actor::die` (`u6_actor.cpp:1436`) per ogni non-Avatar | T0 stima, T1 esatta |
| C2 | Uccisioni per membro della compagnia | Come C1: l'esperienza va a chi colpisce (`actor.lua:975-977`, e negli incantesimi `3591-3594`, `3625-3628`, `3652-3655`) | T0 stima, T1 |
| C3 | Uccisioni per arma o incantesimo | Arma in `actor_attack` (`actor.lua:1345`); a mani nude l'arma è l'attaccante stesso (`1717-1719`). Incantesimo in `g_magic_spell_num` (`magic.lua:37`, `42`) | T1 |
| C4 | Attacchi: a segno, mancati, sfiorati | Tiro in `actor_combat_hit_check` (`actor.lua:475-517`, chiamato a 1453, ritirato per le armi a distanza a 1485-1487). «Sfiorato» è un colpo che l'armatura azzera (`954-957`, `978-980`) | T1 |
| C5 | Danni inflitti (totale, media, colpo massimo) per membro e arma | Danno dopo l'armatura in `actor_take_hit` (`actor.lua:945-957`); danno effettivo = min(danno, PF) in `actor_hit` (1067, 1107) | T1 |
| C6 | Danni subiti per membro e per causa (specie, arma, veleno, fuoco, trappola, campo, esplosione, cannone) | `actor_hit` (`actor.lua:1030`). Cause ambientali in `actor_tile_dmg` (342-405); tick di veleno (2157-2163). Effetti C++ che scavalcano il Lua: `Actor::hit` in `effect.cpp:534` (esplosioni) e 806 (proiettili), che finiscono in `Actor::reduce_hp` (`actor.cpp:1467`). Palla di cannone: `effect.cpp:179` | T1 |
| C7 | Ferite «critiche» ricevute (sotto il 25%) | `actor_hit_msg` (`actor.lua:1157-1186`) | T0, T1 |
| C8 | Munizioni consumate (frecce, dardi), armi da lancio perse, fiasche d'olio | `combat_range_weapon_1D5F9` (`actor.lua:1669-1684`, `1624-1668`, `1613-1622`) | T1 |
| C9 | Armi e oggetti distrutti o persi: spada di vetro, bacchette svanite, oggetti sciolti dalla lumaca acida, furti dei gremlin, anelli e mantello svaniti | `actor.lua:1527-1530`, `1609-1612`, `888-917`, `919-939`, `2026-2059` | T1 |
| C10 | Veleno inflitto da creature | `actor.lua:1013-1017` | T1 |
| C11 | Stranezze del combattimento: trascinato dal corpser, ragnatele, melme che si dividono, insetti nati dall'osservatore | `actor.lua:996-1003`, `352-360`, `1234-1251`, `1191-1193` | T1 |
| C12 | Battaglie: numero, durata in turni e in secondi, luogo, nemici, esito | Ricostruite dal cronista a partire dagli eventi (§3.7.4) | T1 |
| C13 | Tempo in modalità combattimento | `Party::set_in_combat_mode` (`party.cpp:597`); dal vivo `is_in_combat_mode()` (`party.h:163`) | T1 |
| C14 | Compagni caduti | Ramo mortale di `actor_hit` con `in_party` (`actor.lua:1069-1070`) e `U6Actor::die` (`u6_actor.cpp:1480`) | T0 (dopo D2), T1 |
| C15 | Nemici comparsi, per specie e luogo | Schiusa delle uova: `EggManager::spawn_egg` → `create_temp_actor` (`nuvie/core/egg_manager.cpp:156`, `201`) | T1 |
| C16 | Incantesimi nemici subiti, per specie e incantesimo | `actor_attack` con carica o libro come arma → `magic_cast_spell(weapon_quality, attacker, …)` (`actor.lua:1425-1447`) | T1 |
| C17 | Aggressioni a innocenti e grida d'aiuto | `actor_yell_for_help` (`actor.lua:2220-2234`) | T1 |
| C18 | Colpi di cannone sparati | `use_cannon` (`nuvie/usecode/u6_usecode.cpp:2667`) | T1 |

### 2.2 Magia

In Ultima VI **non ci sono pergamene magiche da consumare**. Gli incantesimi si comprano o si ricevono come oggetti 58 con la qualità pari al numero dell'incantesimo (per esempio `NEW … d3:58` in `src/converse/A036_Xiao.u6s:234`, `B102_Wisp.u6s:56`) e vanno nel libro (`nuvie/core/obj_manager.cpp:755-757`). Le «pergamene» (oggetto 152) si leggono come i libri (`u6_object_types.h:48` → `look_sign`, vedi D5).

| # | Statistica | ScummVM (hook) | Fase |
|---|---|---|---|
| M1 | Incantesimi lanciati per nome, cerchio e lanciatore | Tutti i lanci, anche di mostri e bastoni, passano da `magic_cast_spell` (`magic.lua:39-51`); quelli dal libro anche da `Magic::cast` (`magic.cpp:125`) | T1 |
| M2 | Esito: successo, nessun effetto, bloccato, fallito, impossibile | `magic_success`, `magic_no_effect`, `magic_blocked`, `magic_failed`, `magic_not_possible` (`magic.lua:426-459`) | T1 |
| M3 | Lanci negati e motivo: niente libro, incantesimo non nel libro, livello, punti magia, reagenti, tempesta magica | `magic.cpp:215`, `158` e `234`, `240-243`, `246-249`, `253-263`; `start_new_spell` `109-110` | T1 |
| M4 | Reagenti consumati per tipo | `magic.cpp:272-278` | T0 stima (dal vivo), T1 esatta |
| M5 | Punti magia spesi e recuperati | `magic.cpp:270`; recupero orario `actor.lua:2085-2096` | T1 |
| M6 | Incantesimi appresi (nel libro) e quando | Oggetti 58 distinti per qualità nell'inventario ricorsivo (`live_state.cpp:71-81`); la qualità 255 vale «tutti» (`magic.cpp:378`) | T0 |
| M7 | Cariche di bastone usate | `use_staff` (`u6_usecode.cpp:2356-2376`) | T1 |
| M8 | Gemme dello Sguardo e sfera di cristallo usate | `use_peer_gem` (2893), `use_crystal_ball` (1463) | T1 |
| M9 | Incantesimi a durata (Luce, Grande Luce, Infravisione, Nega Magia, Ferma Tempo, Eclissi) | Valori di timer scritti dagli script: `light.lua:3` (timer 0 = 0x64), `great_light.lua:3` (0 = 0xff), `infravision.lua:3` (1 = 0x14), `negate_magic.lua:3` (13 = 0x14), `time_stop.lua:3` (14 = 0xa), `eclipse.lua:3` (15 = 0x14) | T0 |
| M10 | Minuti di gioco sotto luce magica, infravisione, eclissi | Timer campionati | T0 |

### 2.3 Economia

| # | Statistica | ScummVM (hook) | Fase |
|---|---|---|---|
| E1 | Oro posseduto nel tempo | Somma delle quantità dell'oggetto 88 nell'inventario dal vivo | T0 |
| E2 | Oro speso e ricevuto per PNG (mercanti, guaritori, locandieri) | Nei dialoghi i negozi tolgono e danno oro con `DELETE` e `NEW` (per esempio `B004_Arbeth.u6s:192`, `A095_Charlotte.u6s:252-253`). Hook in `U6OP_DELETE` (`converse_interpret.cpp:653-661`) e `op_create_new` (479-498) con obj 88, leggendo `converse->npc_num` (campo privato di `Converse`, `converse.h:106`, accessibile perché `ConverseInterpret` è friend, riga 82) | T1 |
| E3 | Acquisti e vendite per oggetto, con prezzo | Gli stessi opcode con obj ≠ 88 nella stessa risposta; `U6OP_GIVE` (663-671) | T1 |
| E4 | Oro raccolto (bottino, forzieri, cadaveri) | `actor_get_obj` con obj 88 (`actor.lua:2268-2310`) | T1 |
| E5 | Bilancio per sessione e per giorno di gioco | Somme di E2-E4 | T1 |
| E6 | Regali ricevuti (ricompense di missione) | `NEW` di oggetti in dialogo senza `DELETE` di oro nella stessa risposta | T1 |

### 2.4 Esplorazione e viaggi

| # | Statistica | ScummVM (hook) | Fase |
|---|---|---|---|
| X1 | Passi per mezzo: a piedi, a cavallo, in nave, scialuppa, zattera, mongolfiera | Blocco «post-move» di `Player::moveRelative` (`player.cpp:401-434`), in base a `actor->obj_n` (nave 412, scialuppa 414, zattera 415, mongolfiera 423: `cronista.py:35`; cavallo con cavaliere 431: `actor.lua:125-126`). La deriva di mongolfiera e zattera è in `Player::pass` (`player.cpp:503-508`) | T0 (senza cavallo), T1 |
| X2 | Passi da ubriaco («Hic!») | `player.cpp:343-348` | T1 |
| X3 | Tempo (reale e di gioco) per livello z, per regione (superchunk 128×128, `nuvie/core/map.cpp:564-583`), per luogo (`luogo_vicino`, `cronista.py:217-226`) e per ambiente (città, dungeon, mare, aria, campagna, Terra dei Gargoyle) | Campioni al secondo | T0 |
| X4 | Luoghi scoperti (su 58), città (su 12), dungeon (su 7), livelli visti | Già contati (`cronista.py:240-247`, `344-348`) | T0 |
| X5 | Discese nei dungeon, per dungeon | Cambio di z (già fatto) oppure `enter_dungeon` (`u6_usecode.cpp:2512`) | T0 |
| X6 | Viaggi nei portali lunari e rossi, per destinazione | Oggi stima dai salti (`cronista.py:261-271`); esatti con `enter_moongate` (2577) e `use_orb` (1047) | T0 stima, T1 |
| X7 | Porte aperte, sbloccate con chiave, scassinate, grimaldelli rotti, porte segrete, porte fatte saltare | `use_door` (`u6_usecode.cpp:443-477`), `use_key` (1691-1757: rottura 1712, sblocco 1731), `use_secret_door` (641), esplosioni `init.lua:516-542` | T1 |
| X8 | Forzieri, casse e barili aperti e perquisiti; trappole scattate per tipo (acido, veleno, bomba, gas) | `use_container` (661-710), `process_effects` (2870-2889) → `actor_use_effect` (`actor.lua:3664-3699`) | T1 |
| X9 | Oggetti raccolti per tipo | `actor_get_obj` (`actor.lua:2268-2310`); `Events::perform_get` (`events.cpp:783-839`) | T1 |
| X10 | Leve, interruttori, argani dei ponti levatoi | `use_switch` (555), `use_crank` (881) | T1 |
| X11 | Tempo di giorno e di notte in gioco (notte = ore < 6 o > 18, come per le torce: `u6_actor.cpp:1656`) | Ora campionata | T0 |
| X12 | Viaggio in mare più lungo, volo più lungo | Sequenze di campioni con lo stesso veicolo | T0 |
| X13 | Uso di sestante, cannocchiale, orologio | `use_sextant` (2317), `use_telescope` (`lua/usecode.lua:3-38`), `look_clock` (2476) | T1 |

### 2.5 Dialoghi e sapere

| # | Statistica | ScummVM (hook) | Fase |
|---|---|---|---|
| D1 | PNG conosciuti (su 187 in `web/dati/personaggi.json`) e dove | Bit 0 dei flag (`cronista.py:313-321`) | T0 |
| D2 | Conversazioni per PNG: numero, durata, domande | `Converse::start` (`converse.cpp:292-349`) e `stop` (352-397); ogni `U6OP_ASK` è una domanda (`converse_interpret.cpp:776-779`) | T1 |
| D3 | Rifiuti a parlare («Nessuna risposta») | `Events::perform_talk` (`events.cpp:608`, `622`) | T1 |
| D4 | Parole chiave chieste con risposta, per PNG e per parola | Corrispondenza trovata in `U6OP_KEYWORDS` (`converse_interpret.cpp:743-748`); testo scritto in `converse->get_input()` (`converse.h:165`) | T1 |
| D5 | Libri, pergamene, cartelli, lapidi e quadri letti (su 128 testi in `web/dati/libri.json`) | `look_sign` (`u6_usecode.cpp:2396-2472`): indice = qualità − 1, oppure 126 per qualità 0 (2415-2417) | T1 |
| D6 | Meditazioni agli altari (bit 0 dei PNG 192-199) | Già nei flag; va tenuto in memoria perché l'altare li azzera (`ricerca/meccaniche.json`, «Meditazione») | T0 |
| D7 | Lingua gargoyle appresa | `cronista.py:323-324` | T0 |

### 2.6 Vita quotidiana, salute, morte

| # | Statistica | ScummVM (hook) | Fase |
|---|---|---|---|
| V1 | Cibo mangiato per tipo e per membro | `use_food` (`u6_usecode.cpp:1575-1591`); pasti al bivacco `TimedRest::eat` (`nuvie/core/timed_event.cpp:800-811`) | T1 |
| V2 | Bevute (vino, idromele, birra) e sbornia massima | Ramo «You drink it» (1578-1582) → `Player::add_alcohol` (`player.h:106-108`) | T0 |
| V3 | «Hic!» | `player.cpp:347` | T1 |
| V4 | Bivacchi: durata, chi fa la guardia, chi aveva cibo, chi è guarito, canzoni di Iolo | `Events::rest` (`events.cpp:2778-2806`) → `Party::rest_sleep` (`party.cpp:848-852`) → `TimedRest` (`timed_event.cpp:733-773`, `814-824`). I bivacchi negati per nemici vicini sono in `Party::can_rest` (854) | T0, T1 |
| V5 | Notti in locanda, per locandiere | `U6OP_SLEEP` (`converse_interpret.cpp:541-546`) con `npc_num` | T1 |
| V6 | Pozioni bevute per colore e su chi | `use_potion` (`u6_usecode.cpp:1594-1667`) | T1 |
| V7 | Avvelenamenti per chi e per causa; cure | Punto unico: `Actor::set_poisoned` (`actor.cpp:297-307`), dove passano anche le assegnazioni del Lua (`script_actor.cpp:783-784`). Cause: palude (`actor.lua:361-370`), creature (1013-1017), trappole (3672-3675, 3687-3696), incantesimo (3570-3581). Cure: pozione rossa, `U6OP_CURE` (`converse_interpret.cpp:719-722`) | T1 |
| V8 | Morti dell'Avatar, con causa e luogo | `actor_dead` (`actor.lua:1224-1227`) e `actor_avatar_death` (3717-3762) | T0 euristica, T1 |
| V9 | Compagni caduti e resuscitati, e come (guaritore, incantesimo, Lord British) | `U6Actor::die`; `Actor::resurrect` (`actor.cpp:1524-1590`); `U6OP_RESURRECT` (`converse_interpret.cpp:686-712`); `Party::resurrect_dead_members` (`party.cpp:227`) dalla morte dell'Avatar (`actor.lua:3733-3735`) | T0 (dopo D2), T1 |
| V10 | Esperienza perduta morendo (esperienza × karma / 100 se il karma è sotto 98) | `actor_resurrect` (`actor.lua:3701-3706`) | T0 |
| V11 | Guarigioni (guaritori, incantesimi, riposo, anello) | Aumenti dei PF in `Actor::set_hp` (`actor.cpp:1479-1484`); `U6OP_HEAL` (`converse_interpret.cpp:714-717`) | T0 stima, T1 |
| V12 | «Per un soffio»: PF minimi toccati senza morire | Minimo dei campioni | T0 |
| V13 | Torce consumate e spente | `advance_time` (`actor.lua:2017-2024`) | T1 |

### 2.7 Tempo e sessioni

| # | Statistica | Fonte | Fase |
|---|---|---|---|
| T1 | Ore reali totali, per giorno di calendario, per ora del giorno e giorno della settimana | Sessioni del cronista (`cronista.py:381-416`, `FINE_SESSIONE` = 120 s alla riga 47) | T0 |
| T2 | Sessioni: numero, durata | Idem | T0 |
| T3 | Giorni di gioco (mesi di 28 giorni, anno di 12 mesi: `game_clock.cpp:221-246`) | `cronista.py:69-76`, `339-342` | T0 |
| T4 | Turni di gioco | `GameClock::get_move_count()` (`game_clock.cpp:254-256`), da aggiungere a `vivo.json` | T1 |
| T5 | Rapporto fra tempo di gioco e tempo reale | T1 e T3 | T0 |
| T6 | Salvataggi (manuali e automatici), caricamenti, tentativi ricaricati | `SaveGame::save` e `load` (`save_game.cpp:357`, `305`); il flag automatico in `NuvieEngine::saveGameState` (`nuvie.cpp:310-313`) | T1 |
| T7 | Tempo trascorso dall'ultimo salvataggio (per gli avvisi) | Evento `salva` | T1 |

### 2.8 Karma e virtù

| # | Statistica | Fonte | Fase |
|---|---|---|---|
| K1 | Karma nel tempo (reale e di gioco) | Campioni (oggi solo i cambi di fascia: `cronista.py:309-312`) | T0 |
| K2 | Tempo passato in ciascuna delle 5 fasce (nomi: `cronista.py:29`; colori: `web/assets/app.js:24-31`) | Campioni | T0 |
| K3 | Cause di variazione: furto −1 (`actor.lua:2284`), guardie allertate −5 (2317), compagno morto −5 (1070), specchio rotto −10 (1143), dialoghi `ADDKARMA`/`SUBKARMA` con il PNG (`converse_interpret.cpp:676-681`) | Hook nei punti citati. Punti comuni: `Player::add_karma`/`subtract_karma` (`player.cpp:240-247`) e `set_karma` (`player.h:94-96`, usato dal Lua tramite `script.cpp:2639-2643`) | T0 valore, T1 cause |
| K4 | Rune usate e santuari liberati | `use_rune` (`u6_usecode.cpp:711`) | T1 |

### 2.9 Crescita della compagnia

| # | Statistica | Fonte | Fase |
|---|---|---|---|
| G1 | Livello ed esperienza di ogni membro nel tempo | `vivo.json` | T0 |
| G2 | Forza, destrezza, intelligenza, PM massimi | Da aggiungere a `live_state` | T1 |
| G3 | Giorni in compagnia per membro, entrate e uscite | Già come eventi (`cronista.py:273-280`); hook `Party::add_actor`/`remove_actor` (`party.cpp:161`, `184`) | T0 |
| G4 | «Migliore della sessione»: uccisioni, danni, incantesimi per membro | Aggregato di C2, C5, M1 | T1 |

### 2.10 Malefatte

| # | Statistica | Fonte | Fase |
|---|---|---|---|
| F1 | Furti: riusciti e colti sul fatto, per oggetto e città | `actor_get_obj` (`actor.lua:2283-2302`: «Stealing!!!» 2300, «Stop Thief!!!» 2291) | T1 |
| F2 | Arresti: resa (prigione) o resistenza | `caught_by_guard` (`actor.lua:2388-2478`: prigione 2408-2451, resistenza 2459-2474) | T1 |
| F3 | Guardie allertate | `activate_city_guards` (`actor.lua:2312-2350`) | T1 |
| F4 | Oggetti rotti (porte, forzieri, specchi) | Ramo «oggetto» di `actor_hit` (`actor.lua:1116-1151`) | T1 |
| F5 | PNG con nome uccisi (attori permanenti, numero < 203) | `U6Actor::die` con `!is_temp()` (`actor.h:332-334`) | T1 |
| F6 | Animali da fattoria uccisi (neutrali, senza esperienza) | C1 filtrato per allineamento (`actor.lua:1073`) | T1 |

### 2.11 Curiosità

| # | Statistica | Fonte | Fase |
|---|---|---|---|
| Q1 | Pesca: tentativi e pesci presi | `use_fishing_pole` (`u6_usecode.cpp:1148-1195`: presa 1164, «Got it!» 1191) | T1 |
| Q2 | Scavi | `use_shovel` (1223) | T1 |
| Q3 | Fontane, campane, strumenti suonati | `use_fountain` (1353), `use_bell` (852), `play_instrument` (1528) | T1 |
| Q4 | Burro zangolato, secchi riempiti, mucche munte, alveari | `use_churn` (2166), `fill_bucket` (2133), `use_cow` (2113), `use_beehive` (2200) | T1 |
| Q5 | Barili di polvere accesi ed esplosi | `use_keg` e `explode_obj` (`init.lua:449-514`) | T1 |

### 2.12 Completamento («Codex del completista»)

I denominatori escono dai dati che il sito ha già: PNG 187 (`web/dati/personaggi.json`), testi leggibili 128 (`libri.json`), luoghi 58 (`luoghi.json`), incantesimi 80 e creature del Compendio 42 (`incantesimi.json`), missioni 30 con 157 passi e traguardi 116 + 31 (`catalogo.json`, `traguardi_generali.json`). Per le città, i dungeon, le rune e le pietre valgono 12, 7, 8 e 8 (`cronista.py:32-34`, `38-40`). Il cronista calcola i numeratori in T0 o T1 secondo la voce.

### 2.13 Trucchi (per contrassegnare partite e record)

Modalità dio (`game.h:249`), lancio illimitato (261), `hackmove` (`events.cpp:798`), codici ALT (`events.cpp:1625` e seguenti), menu di Iolo (riconoscibile dalla parola chiave nello script A004, hook come D4). Una partita con trucchi resta nelle statistiche con il contrassegno «con aiuti», ma è esclusa dall'albo dei record di sempre.

---

## 3. Il flusso dei dati

### 3.1 Schema

```
 ScummVM (scummvm-it)
 ┌─────────────────────────────┐
 │ Lua: actor.lua, magic.lua   │ telemetria(t, {…})
 │ C++: usecode, converse,     │───────┐
 │      player, save, magic    │       ▼
 │                 misc/telemetry.cpp: buffer
 │                 flush 1 Hz, al salvataggio, alla fine
 └──────────┬──────────────────┘
            │ segmenti .jsonl atomici
            ▼
   privato/telemetria/S20260924-101502-7f3a-000042.jsonl
   privato/vivo.json (istantanea al secondo, invariata)
            │
            ▼
   cronista.py + telemetria.py (nuovo modulo)
   ├─ assorbe i segmenti (idempotente), poi li cancella
   ├─ campioni di vivo.json → presenza, serie, sessioni (T0)
   └─ cronaca.sqlite: telemetria, sessioni, rami, conteggi, serie, calore, battaglie, record
            │ sola lettura (api.php, PDO READONLY: api.php:54-63)
            ▼
   api.php?azione=statistiche|calore|serie|record|bestiario|sessioni|confronto
            ▼
   statistiche.php + assets/statistiche.js + assets/grafici.js   (e uno strato «calore» nella Mappa)
```

### 3.2 Formato del registro

Il formato è **JSON Lines**: una riga per evento, in UTF-8, con **chiavi italiane** come in `vivo.json` (lo richiede `live_state.h:30-38`). Il motore non scrive mai nomi, solo numeri (attore, oggetto, incantesimo, libro). I nomi italiani li mette il sito con `web/dati/*.json`, e il motore resta neutro rispetto alla lingua.

Campi comuni a ogni riga:

| Chiave | Significato | Fonte |
|---|---|---|
| `v` | versione del formato (1) | costante |
| `s` | sessione del motore: `S` + data e ora locali d'avvio + 4 cifre esadecimali | `OSystem::getTimeAndDate` (`common/system.h:1543`), `getMillis` (1532) |
| `n` | progressivo della sessione, da 1 | contatore |
| `ms` | millisecondi dall'avvio della sessione | `g_system->getMillis()` (come `live_state.cpp:93`) |
| `tu` | turni (`get_move_count`) | `game_clock.cpp:254` |
| `gm` | minuti di gioco dall'anno 0 (stessa formula di `cronista.py:69-76`) | orologio di gioco |
| `x`, `y`, `z` | posizione del giocatore | `Player::get_location` |
| `r` | ramo: si incrementa a ogni caricamento (§3.6) | telemetria |
| `t` | tipo di evento | — |

Esempio (una riga):

```json
{"v":1,"s":"S20260924-101502-7f3a","n":318,"ms":812344,"tu":10231,"gm":84741613,"x":412,"y":377,"z":2,"r":1,"t":"uccisione","a":211,"as":371,"da":2,"das":376,"arma":45,"esp":16}
```

Tipi di evento e punti di emissione in ScummVM (un nome per riga; «a» = bersaglio, «da» = autore, «as»/«das» = obj_n, cioè la specie):

| Tipo | Campi propri | Emesso da |
|---|---|---|
| `avvio` | ora_locale, versione, lingua | prima del ciclo di `Game::play()` (`game.cpp:603-614`) |
| `fine` | — | dopo il ciclo (`game.cpp:637`) e in `live_state_ending` (`live_state.cpp:172-176`) |
| `salva` | slot, auto | `SaveGame::save` (`save_game.cpp:357-395`), `saveGameState` (`nuvie.cpp:310-313`) |
| `carica` | slot, gm, nome | fine di `SaveGame::load` (`save_game.cpp:305-355`) e `load_original` (138) |
| `attacco` | da, das, a, as, arma, esito (`mancato`, `sfiorato`, `ferito`), danno, dist | `actor_attack` e `actor_take_hit` (`actor.lua:1342-1539`, `941-1028`) |
| `danno` | a, as, danno, pf, causa, da, arma, inc | `actor_hit` (`actor.lua:1030`); `Actor::reduce_hp` (`actor.cpp:1467`) solo fuori dal contesto Lua |
| `uccisione` | a, as, da, das, arma, inc, esp | ramo mortale di `actor_hit` (`actor.lua:1067-1079`) |
| `morte` | a, as, temp, compagno | `U6Actor::die` (`u6_actor.cpp:1436`) |
| `morte_avatar` | causa, da, das, arma, inc | `actor_dead` (`actor.lua:1224-1227`) |
| `resurrezione` | a | `Actor::resurrect` (`actor.cpp:1524`) |
| `incantesimo` | inc, da, via (`libro`, `bastone`, `combattimento`), esito, bersaglio | `magic_cast_spell` (`magic.lua:39-51`) più gli esiti (426-459); `use_staff` (`u6_usecode.cpp:2356`) per `via` |
| `costo_magia` | inc, pm, reagenti (maschera a 8 bit) | `Magic::cast` (`magic.cpp:270-278`) |
| `magia_negata` | motivo | `Magic::cast` (158, 215, 228, 234, 241, 247, 257), `start_new_spell` (110) |
| `dialogo` | png, fase (`inizio`, `fine`), domande | `Converse::start` e `stop` (`converse.cpp:292`, `352`); contatore su `U6OP_ASK` (`converse_interpret.cpp:776`) |
| `parola` | png, parola (prima voce delle parole chiave che hanno risposto), testo | `U6OP_KEYWORDS` (`converse_interpret.cpp:743-748`) |
| `scambio` | png, obj, qual, qta, verso (`dato`, `ricevuto`) | `op_create_new` (479), `U6OP_DELETE` (653), `U6OP_GIVE` (663), per membri della compagnia |
| `karma` | delta, valore, causa, png | `Player::add_karma`/`subtract_karma` (`player.cpp:240-247`); nel Lua nei punti di K3 |
| `lettura` | libro, obj | `look_sign` (`u6_usecode.cpp:2412-2417`) |
| `porta` | azione, obj | `use_door` (443-477), `use_key` (1712, 1731), `use_secret_door` (641) |
| `contenitore` | azione, obj | `use_container` (661-710) |
| `trappola` | tipo | `actor_use_effect` (`actor.lua:3664-3699`) |
| `raccolta` | obj, qta, furto, colto | `actor_get_obj` (`actor.lua:2268-2310`) |
| `arresto` | esito | `caught_by_guard` (`actor.lua:2402-2474`) |
| `pasto` | obj, chi, via (`mano`, `bivacco`) | `use_food` (1575-1591), `TimedRest::eat` (`timed_event.cpp:800-811`) |
| `bevuta` | obj, alcol | `use_food` (1578-1582) |
| `pozione` | colore, chi | `use_potion` (1594-1667) |
| `veleno` | a, stato, causa | `Actor::set_poisoned` (`actor.cpp:297`) |
| `riposo` | ore, guardia, sfamati, guariti, via (`bivacco`, `locanda`) | `~TimedRest` (`timed_event.cpp:741-773`), `U6OP_SLEEP` (`converse_interpret.cpp:541`) |
| `veicolo` | obj, azione (`sale`, `scende`) | `use_boat` (1759), `use_balloon` (1987), `use_horse` (2236) |
| `portale` | tipo (`lunare`, `rosso`), destinazione | `enter_moongate` (2577), `use_orb` (1047) |
| `comparsa` | as, qta | `EggManager::spawn_egg` (`egg_manager.cpp:201`) |
| `modo_combattimento` | acceso | `Party::set_in_combat_mode` (`party.cpp:597`) |
| `compagnia` | a, azione | `Party::add_actor`, `remove_actor` (`party.cpp:161`, `184`) |
| `passi` | contatori: piedi, cavallo, nave, scialuppa, zattera, mongolfiera, hic | contatori interni di `Player::moveRelative` (`player.cpp:343-348`, `401-434`), **una riga per flush**, non una per passo |
| `curiosita` | cosa, esito | le funzioni di Q1-Q5 e X13 |
| `trucco` | tipo | codici ALT (`events.cpp:1625`), modalità dio e simili (§2.13) |

### 3.3 Nel motore ScummVM

**Modulo nuovo `nuvie/misc/telemetry.{h,cpp}`**, gemello di `live_state` (P1):

```cpp
// telemetry.h (proposta)
void telemetry_event(const char *tipo, const Common::String &campi); // campi = frammento JSON senza graffe
void telemetry_count(const char *contatore, int n = 1);               // es. "piedi": sommati fino al flush
void telemetry_flush(Game *game);                                     // da live_state_update e su salva/carica/fine
void telemetry_new_branch();                                          // a ogni caricamento
bool telemetry_enabled();
```

- **Buffer** in memoria: un `Common::String` con le righe già formattate e una piccola tabella dei contatori. Il costo per evento è un `format` e un'aggiunta in coda.
- **Flush** una volta al secondo, chiamato da `live_state_update` accanto alla scrittura di `vivo.json` (stesso ritmo: `live_state.cpp:43`, `92-96`), più un flush forzato su `salva`, `carica`, `fine` e prima della sequenza finale. Se il buffer è vuoto non si scrive nulla.
- **Scrittura**: `FSNode(path).createWriteStream(true)`, atomica come `live_state.cpp:158-169`. Il nome del file è `<s>-<seg a 6 cifre>.jsonl`.
- **Attivazione**, come per la posizione dal vivo: la variabile d'ambiente `U6_TELEMETRIA` (cartella), oppure la chiave `ultima6/telemetry_dir`, più l'interruttore `ultima6/telemetry` in una riga delle Opzioni di gioco. Il modello è quello di `nuvie/menus/gameplay_dialog.cpp:50-51`, `159-169`, `307-308`. `gioca.sh` esporta la variabile come fa con `U6_LIVE_STATE` (`gioca.sh:7`).
- **Tetto di sicurezza**: se la cartella supera 20.000 segmenti (cioè il cronista non gira da ore) il motore smette di scrivere e avvisa una volta sola, come fa `live_state.cpp:160-164`.

**Funzione Lua `telemetria(tipo, tabella)`** (P2), registrata in `Script::Script` accanto a `translate` (`script.cpp:556-557`). Serializza una tabella piatta di numeri, booleani e stringhe brevi in un frammento JSON, con l'escape già in uso in `json_string` (`live_state.cpp:56-68`). Nel Lua la si chiama sempre con una guardia, così gli script, che viaggiano in `ultima.dat` (`tools/ultima_dat.py`), funzionano anche su un motore che non la ha:

```lua
local function tel(tipo, campi) if telemetria then telemetria(tipo, campi) end end
```

**Contesto d'attacco nel Lua** (P3). Il danno arriva ad `actor_hit(defender, max_dmg, attacker)` anche senza `attacker`, per esempio dagli incantesimi (`actor.lua:3591`, `3625`, `3652`), dalle caselle dannose (382-395) e dal veleno (2159-2161). Una tabella globale `g_tel = {da, arma, inc, causa}` viene impostata:

- in `actor_attack` prima di `actor_take_hit` (1507, 1524), con `da = attacker.actor_num` e `arma = weapon.obj_n`, oppure 0 se l'arma è il corpo (`weapon == attacker`, 1717-1719);
- in `magic_cast_spell` (`magic.lua:39-51`), con `inc = spell_num` e `da` pari al lanciatore o all'attore del giocatore (`magic_get_caster`, 302-306);
- in `actor_tile_dmg` (342-405) e in `actor_update_flags` (2157-2163), con `causa = 'fuoco' | 'trappola' | 'campo' | 'veleno' | 'ragnatela'`.

`actor_hit` legge `g_tel` quando `attacker` è nil. Il contesto si azzera alla fine di `actor_attack` e di `magic_cast_spell`.

**Fatto e attribuzione separati.** `U6Actor::die` emette sempre `morte` (è il punto unico, `u6_actor.cpp:1436`, raggiunto sia da `reduce_hp` in `actor.cpp:1467-1477` sia da `Actor.kill` nel Lua, `script_actor.cpp:1103-1116`). Il Lua emette `uccisione` solo quando la causa è nota. Il cronista li unisce per numero d'attore e progressivo: una `morte` senza `uccisione` ha causa «ignota» (per esempio un'esplosione C++, `effect.cpp:534`). Così non servono stati condivisi fra Lua e C++.

**Punti di aggancio C++ (P4-P7)**: sono i punti citati nella tabella del §3.2, circa 25 righe distribuite su 12 file, ognuna una chiamata `telemetry_event(...)`. Solo `converse_interpret.cpp` richiede un po' di logica, cioè riconoscere oro (88) contro altri oggetti e i membri della compagnia fra i destinatari.

**Arricchimenti minimi di `vivo.json`** (P10), utili anche senza il registro: `turni` (`get_move_count`), `cavallo` (obj dell'attore giocatore = 431), `combattimento` (`is_in_combat_mode`), `dialogo` (numero del PNG, con un getter per `Converse::npc_num`), `pm` per membro (`get_magic`, `actor.h:450`) e `caduti` (D2).

### 3.4 La tabella esperienza → specie

Per le uccisioni stimate: esperienza = (forza + destrezza + intelligenza + PF + danno + bonus) / 4 dei valori base (`actor.lua:1077`, dati 69-199), assegnata solo a creature malvagie o caotiche (1073).

| Esp. | Specie (obj) | Esp. | Specie (obj) |
|---|---|---|---|
| 5 | lumaca acida (364) | 19 | alligatore (429) |
| 6 | serpente (358) | 20 | *ambiguo*: corpser (357), mago (378), rampicante (366) |
| 7 | vermi putridi (360) | 22 | mimic (98) |
| 8 | *ambiguo*: contadino (384), bambino (381), melma (375) | 25 | fuoco fatuo (373) |
| 9 | ratto gigante (342) | 26 | *ambiguo*: ciclope (424), gargoyle lavoratore (363), idra (374) |
| 10 | *ambiguo*: gremlin (353), ragno gigante (361) | 27 | mietitore (347) |
| 11 | *ambiguo*: pipistrello (344), insetti (343), popolano (379), lupo (351), Sinjen (263) | 28 | mongbat (372) |
| 13 | *ambiguo*: formica (427), osservatore (355), fantasma (352), giullare (383), musico (386), mercante (380) | 30 | *ambiguo*: draghetto (369), calamaro (345), scialuppa (414) |
| 14 | scheletro (368) | 35 | gargoyle alato (362) |
| 15 | *ambiguo*: scorpione (426), fiore (365), zattera, mongolfiera | 36 | serpente marino (346) |
| 16 | *ambiguo*: spadaccino (377), troll (371) | 39 | guardia (382) |
| 18 | *ambiguo*: guerriero (376), senzatesta (370) | 45 / 55 / 73 / 91 | nave (412) / demone (367) / drago (411) / serpente d'argento (413) |

Tutti i valori sono calcolati da `actor.lua:69-199` e sono univoci in 16 casi su 26. Limiti: due uccisioni nello stesso secondo si sommano (si registra «almeno 1, esperienza N»), e il menu di Iolo può cambiare l'esperienza (§2.13).

### 3.5 La coda `privato/telemetria/`

- **Nomi**: `S20260924-101502-7f3a-000042.jsonl`. Ordinando i nomi si ottiene l'ordine d'avvio e poi di segmento.
- **Frequenza**: al più un segmento al secondo e solo se ci sono eventi. Una sessione di un'ora con molti combattimenti dà qualche migliaio di righe in qualche centinaio di file piccoli.
- **Rotazione e pulizia**: il cronista cancella un segmento **dopo** il `COMMIT` che lo ha assorbito, così nulla va perso se si interrompe a metà. Se si ferma fra il commit e la cancellazione, alla ripartenza le righe sono già presenti: `UNIQUE(sorgente, n)` con `INSERT OR IGNORE`, e gli aggregati si aggiornano **solo** per le righe davvero inserite (`rowcount`).
- **Arretrati**: se il gioco gira senza cronista, i segmenti si accumulano (fino al tetto del §3.3) e vengono assorbiti all'avvio successivo, a blocchi di 2000 righe per transazione, per non tenere a lungo il lucchetto di scrittura mentre il sito legge (`api.php:61`, `busy_timeout` 3000).
- **Fine partita**: `gioca.sh` uccide il cronista dopo l'uscita di ScummVM (riga 13). Il gestore di SIGTERM (`cronista.py:495-499`) deve assorbire la coda un'ultima volta prima di `chiudi_sessione`.
- **Permessi**: la cartella appartiene all'utente che gioca, con umask 027 come il cronista (`cronista.py:485`). Il sito non legge mai la coda, solo `cronaca.sqlite`.

### 3.6 Salvataggi, caricamenti e «rami» della storia

Chi ricarica una partita annulla una parte di storia, ma le ore spese restano vere. Proposta (P8):

- Ogni evento porta `r`, il ramo, che il motore incrementa a ogni caricamento.
- Quando arriva `carica` con i minuti di gioco T del salvataggio, il cronista marca come **abbandonati** tutti gli eventi della stessa partita ancora vivi con `gm` > T. Tabella `rami` con lo stato; negli aggregati il ramo è una dimensione.
- La pagina offre due letture: **«La storia»** (canonica, di serie per uccisioni, oro, incantesimi) e **«Tutto il vissuto»** (di serie per il tempo reale e per le mappe di presenza). Ne nascono statistiche nuove: caricamenti, morti evitate ricaricando, tempo passato in rami abbandonati.

### 3.7 Il cronista

#### 3.7.1 Modulo `telemetria.py` (P13)

Va in un modulo a parte perché `cronista.py` ha già 508 righe. Il cronista lo importa e lo chiama in `giro()` **prima** di `confronta()`, anche quando `vivo.json` non è cambiato (oggi `giro()` esce se il mtime è lo stesso: `cronista.py:394-395`). Contiene:

- `assorbi(db, cartella)`: legge, inserisce, aggrega e cancella;
- un dizionario `GESTORI = {tipo: funzione}` che aggiorna `conteggi`, `serie`, `calore`, `battaglie` e `record`;
- `campiona(stato)`, chiamata con lo stato di `vivo.json` a ogni giro, che alimenta la parte T0: presenza, serie di karma e oro, sessioni.

#### 3.7.2 Schema SQL (P14)

Si aggiunge con `CREATE … IF NOT EXISTS` come lo schema attuale (`cronista.py:50-62`), senza migrazioni.

```sql
CREATE TABLE IF NOT EXISTS sessioni (id INTEGER PRIMARY KEY, partita INTEGER NOT NULL, motore TEXT,
    inizio TEXT NOT NULL, fine TEXT, secondi INTEGER DEFAULT 0, secondi_attivi INTEGER DEFAULT 0,
    gm_inizio INTEGER, gm_fine INTEGER, turni INTEGER, eventi INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS telemetria (id INTEGER PRIMARY KEY, partita INTEGER NOT NULL, sessione INTEGER NOT NULL,
    sorgente TEXT NOT NULL, n INTEGER NOT NULL, reale TEXT NOT NULL, ms INTEGER, turno INTEGER, gm INTEGER,
    x INTEGER, y INTEGER, z INTEGER, ramo INTEGER NOT NULL, tipo TEXT NOT NULL, dati TEXT NOT NULL,
    UNIQUE (sorgente, n));
CREATE INDEX IF NOT EXISTS telemetria_tipo ON telemetria (partita, tipo, gm);
CREATE TABLE IF NOT EXISTS rami (id INTEGER PRIMARY KEY, partita INTEGER NOT NULL, sessione INTEGER,
    sorgente TEXT, r INTEGER, gm_inizio INTEGER, stato TEXT NOT NULL DEFAULT 'vivo');
-- cubo dei conteggi: una metrica, due chiavi libere, numero di casi, somma, massimo
CREATE TABLE IF NOT EXISTS conteggi (partita INTEGER NOT NULL, sessione INTEGER NOT NULL, ramo INTEGER NOT NULL,
    metrica TEXT NOT NULL, k1 TEXT NOT NULL DEFAULT '', k2 TEXT NOT NULL DEFAULT '',
    n INTEGER NOT NULL DEFAULT 0, somma REAL NOT NULL DEFAULT 0, massimo REAL,
    PRIMARY KEY (partita, sessione, ramo, metrica, k1, k2));
-- serie temporali, solo ai cambiamenti (karma, oro, esperienza e livello per membro, alcol...)
CREATE TABLE IF NOT EXISTS serie (partita INTEGER NOT NULL, metrica TEXT NOT NULL, k TEXT NOT NULL DEFAULT '',
    reale TEXT NOT NULL, gm INTEGER, valore REAL NOT NULL);
CREATE INDEX IF NOT EXISTS serie_i ON serie (partita, metrica, k, gm);
-- mappe di calore per chunk 8x8 (superficie 128x128 celle, sotterranei 32x32)
CREATE TABLE IF NOT EXISTS calore (partita INTEGER NOT NULL, metrica TEXT NOT NULL, z INTEGER NOT NULL,
    cx INTEGER NOT NULL, cy INTEGER NOT NULL, valore REAL NOT NULL, PRIMARY KEY (partita, metrica, z, cx, cy));
CREATE TABLE IF NOT EXISTS battaglie (id INTEGER PRIMARY KEY, partita INTEGER, sessione INTEGER, ramo INTEGER,
    inizio TEXT, fine TEXT, gm_inizio INTEGER, gm_fine INTEGER, turni INTEGER, x INTEGER, y INTEGER, z INTEGER,
    luogo TEXT, nemici INTEGER, uccisi INTEGER, danni_fatti INTEGER, danni_subiti INTEGER, caduti INTEGER,
    esito TEXT, specie TEXT);
CREATE TABLE IF NOT EXISTS record (ambito TEXT NOT NULL, partita INTEGER NOT NULL DEFAULT 0, sessione INTEGER NOT NULL DEFAULT 0,
    chiave TEXT NOT NULL, valore REAL NOT NULL, reale TEXT, gm INTEGER, x INTEGER, y INTEGER, z INTEGER, dettaglio TEXT,
    PRIMARY KEY (ambito, partita, sessione, chiave));
```

Metriche del cubo `conteggi`:

| metrica | k1 | k2 | n / somma / massimo |
|---|---|---|---|
| `uccisioni` | specie | autore | casi / esperienza / — |
| `colpi` | autore | arma | colpi a segno / danni / colpo massimo |
| `mancati`, `sfiorati` | autore | arma | casi |
| `danni_subiti` | vittima | causa o specie | casi / danni / massimo |
| `incantesimi` | numero incantesimo | esito | lanci |
| `incantesimi_per` | lanciatore | cerchio | lanci |
| `magia_negata` | motivo | — | casi |
| `magia_nemica` | numero incantesimo | specie | casi |
| `reagenti` | obj 65-72 | — | quantità |
| `oro` | `speso` o `ricevuto` | PNG o `bottino` | operazioni / monete / spesa massima |
| `scambi` | PNG | obj | pezzi |
| `dialoghi` | PNG | — | conversazioni / domande / più lunga |
| `parole` | PNG | parola | volte |
| `letture` | libro | — | volte |
| `porte`, `contenitori`, `trappole`, `raccolte`, `furti`, `arresti` | azione o obj | dettaglio | casi |
| `pasti`, `bevute`, `pozioni` | obj o colore | chi | casi |
| `passi` | mezzo | — | passi |
| `tempo` | ambiente | `giorno` o `notte` | campioni / secondi reali |
| `tempo_luogo` | luogo | — | secondi |
| `veleno`, `morti`, `resurrezioni` | chi | causa o via | casi |
| `karma` | `+` o `-` | causa o PNG | casi / punti |
| `comparse` | specie | — | creature |
| `portali` | tipo | destinazione | viaggi |
| `curiosita` | cosa | esito | casi |

Vale per tutte le partite: il totale di partita è `SUM` sulle sessioni e il cumulativo è `SUM` su tutto. Il filtro canonico si fa con `JOIN rami WHERE stato = 'vivo'`.

#### 3.7.3 Aggregazioni per sessione, partita e su tutte le partite (P17)

- **Sessione**: la tabella `sessioni` nasce dove oggi il cronista apre e chiude una sessione (`cronista.py:371-379`, `387-393`, `412-416`). I `secondi_attivi` escludono le pause: minuti in cui né la posizione né i turni cambiano per più di 5 minuti. La soglia è una proposta da tarare.
- **Partita**: somme sulle sessioni della partita. La partita resta quella di `scegli_partita` (`cronista.py:135-155`).
- **Tutte le partite**: somme globali, medie per partita, migliore e peggiore partita per ogni metrica.
- **Confronto**: allineamento sullo stesso asse (giorno di gioco, ora reale dall'inizio, oppure traguardo raggiunto) e «tempo per arrivare a…» ogni traguardo del catalogo. Le date sono già in `traguardi` e `passi` (`cronista.py:55-58`).
- **Condizioni per i traguardi**: un tipo nuovo `conteggio` in `vero()` (`cronista.py:165-214`), `{"tipo":"conteggio","metrica":"uccisioni","k1":"411","min":1}`, valutato con una query. È il ponte verso il lavoro sui traguardi (§6).

#### 3.7.4 Battaglie (P15)

- Una battaglia **si apre** al primo evento `attacco`, `danno` o `uccisione` che coinvolge la compagnia, oppure con `modo_combattimento` acceso.
- **Si chiude** dopo 45 secondi reali o 30 turni senza eventi di combattimento, oppure quando la compagnia si allontana più di 24 caselle dal baricentro. Entrambe le soglie sono proposte da tarare.
- **Esito**: sconfitta con `morte_avatar`; vittoria se ha ucciso almeno un nemico e gli ultimi eventi sono suoi; fuga negli altri casi.
- Il **luogo** viene da `luogo_vicino` (`cronista.py:217-226`), altrimenti dalla regione.

#### 3.7.5 Mappe di calore (P16)

La cella è il **chunk** della mappa originale, 8×8 caselle: la mappa è costruita a chunk da 64 byte, 8 righe di 8 (`nuvie/core/map.cpp:580-596`). Sono 128×128 celle in superficie e 32×32 per ogni livello sotterraneo, cioè al più 21.504 righe per metrica e partita.

| Metrica | Alimentata da |
|---|---|
| `presenza` (secondi reali), `presenza_gioco` (minuti di gioco) | campioni di `vivo.json` (T0) |
| `mare`, `aria` | campioni con veicolo nave, scialuppa, zattera o mongolfiera |
| `combattimenti`, `uccisioni`, `cadute` | eventi con x, y, z (T1). Per le morti dell'Avatar già oggi dalla tabella `eventi` (x, y, z: `cronista.py:158-162`) |
| `incantesimi`, `dialoghi`, `furti` | eventi (T1) |

#### 3.7.6 Serie e record (P18)

Le **serie** registrano solo i cambiamenti: karma, oro, esperienza e livello per membro, alcol, PF minimi per giorno. Un grafico di 100 ore resta di poche migliaia di punti.

I **record** si aggiornano quando arriva l'evento che li può battere, oppure alla chiusura di una sessione o di una battaglia, su tre ambiti: sessione, partita e di sempre. Un record di sempre battuto genera nel diario un evento `record` («Nuovo record: colpo più forte, 28 danni di Dupre contro un troll»), con un'icona nuova in `TIPI` di `web/assets/diario.js:6-11`. L'elenco dei record è al §4.9.

#### 3.7.7 Ricalcolo

`cronista.py --ricalcola-statistiche` svuota `conteggi`, `battaglie`, `record` e le parti di `calore` che nascono dagli eventi, poi rilegge `telemetria` in ordine. Serve quando cambia una regola (soglie delle battaglie, contesto d'attacco). La presenza e le serie T0 non si ricalcolano perché nascono dai campioni, che non si conservano.

#### 3.7.8 Crescita del database

Una riga di `telemetria` pesa circa 150 byte di JSON più l'indice. Con qualche migliaio di eventi per ora di gioco intenso, 100 ore restano nell'ordine delle decine di MB (stima, da misurare). La proposta è di tenere tutto. In alternativa, a partita finita, `cronista.py --archivia N` esporta il grezzo in `privato/archivio/partita-N.jsonl.gz` e tiene solo gli aggregati. Il journal resta quello attuale: il modo WAL andrebbe provato con un lettore in sola lettura prima di adottarlo.

### 3.8 API di sola lettura (P21)

Si aggiungono a `api.php` nello stile esistente: `cronaca()` in sola lettura (`api.php:54-63`), numeri validati con `intero()` (77-83), liste chiuse con `in_array` come `TIPI_APPUNTO`.

| Azione | Parametri | Risposta |
|---|---|---|
| `statistiche` | `partita` = id o `tutte`; `sessione`; `lettura` = `storia` o `vissuto` | Riquadro riassuntivo e cubo filtrato (metriche in lista chiusa) |
| `calore` | `partita`, `metrica`, `z` | `{n: 128, celle: [[cx,cy,v],…], max}` |
| `serie` | `partita` (anche più d'una, per il confronto), `metrica`, `k` | Punti `[gm, reale, valore]` |
| `sessioni` | `partita` o `tutte` | Elenco per il calendario e l'orologio |
| `record` | `ambito`, `partita` | Righe di `record` |
| `bestiario` | `partita` o `tutte` | Per specie: comparse, uccise, uccisori, danni subiti, prima e ultima volta |
| `confronto` | `partite` (fino a 4) | Metriche di sintesi e tempi ai traguardi |

---

## 4. La pagina Statistiche

### 4.1 Principi

- **Nel mondo del gioco.** Il lavoro sull'estetica del portale procede in parallelo e qui ne uso solo gli ingredienti che esistono già in `web/assets/u6/`:
  - la cornice e la pergamena di `carta.png`;
  - i font di gioco in `font/*.woff2` (da `mappa/strumenti/genera_font.py`);
  - le tessere originali di `tessere.png` (indice = BASETILE[obj] + fotogramma);
  - i ritratti `ritratti/NNN.png`, per numero d'attore (`mappa/strumenti/estrai_grafica.py:6`);
  - i colori delle fasce di karma (`web/assets/app.js:24-31`).

  I grafici sono «a pixel»: `shape-rendering="crispEdges"`, linee a gradini (il karma cambia a scatti), numeri nel font 8×8.
- **Tecnica.** ES5 senza compilazione come il resto del sito, nessuna libreria. SVG costruito in stringhe con `U6.esc` (`web/assets/comune.js:10-14`); canvas per le mappe di calore. Con la CSP del sito (`web/.htaccess`: `script-src 'self'`, `style-src 'self' 'unsafe-inline'`, `img-src 'self' data:`) vanno bene sia gli attributi `style` nell'SVG sia le immagini `data:` generate dal canvas.
- **Pagina nel menu**: una voce in `SEZIONI` (`web/inc/comune.php:8-15`), `'statistiche' => ['statistiche.php', 'Statistiche']`, con `testata()` e `piede()` come le altre pagine.
- **Spoiler.** Senza scelta dell'utente valgono queste regole: solo ciò che hai visto; specie mai incontrate come sagome scure (tessera con `filter: brightness(0)`); PNG e libri non ancora trovati contati ma non nominati. La regola va agganciata al futuro «livello di spoiler globale» già proposto.
- **Accessibilità.** Ogni grafico ha `<title>` e `<desc>` e un pulsante «Mostra i numeri» che lo sostituisce con una tabella. I colori non sono mai l'unica informazione, perché ci sono etichette ed entità dirette.

### 4.2 Struttura (P22)

```
┌ Britannia · Mappa Diario Traguardi Quaderno Manuale Incantesimi [Statistiche] ─────────────┐
│ ANNALI DEL VIANDANTE                  Partita: [Aelric (ScummVM) ▾] [Tutte] [Confronta…]    │
│                                       Periodo: [Tutto ▾]  Lettura: (•) la storia ( ) vissuto │
├──────────────────────────────────────────────────────────────────────────────────────────────┤
│ 1 COLPO D'OCCHIO  [42 h 10 min][58 giorni][312 nemici][1.920 oro][karma 83 ▁▂▃▅▇][3 cadute] │
├─────────────────────────────┬────────────────────────────────────────────────────────────────┤
│ 2 LA COMPAGNIA              │ 3 IL TEMPO                                                     │
│ [ritratto] Avatar  liv 6    │  calendario reale (53 settimane)   orologio giorno × ora      │
│  121 uccisioni · 2.410 dan. │  sessioni ▮▮▮▮▯▮▮   giorno/notte in gioco ◐                   │
│ [ritratto] Dupre   liv 5 …  │                                                                │
├─────────────────────────────┴────────────────────────────────────────────────────────────────┤
│ 4 VIAGGI     passi per mezzo ████▓▓░  · mappa di calore [presenza ▾][superficie ▾] → Mappa   │
│ 5 BATTAGLIE  uccisioni per specie (tessere) · precisione per membro e arma · battaglie        │
│ 6 MAGIA      libro 8×10 (come nel gioco) · reagenti (tessere 65-72) · negati per motivo       │
│ 7 ECONOMIA   oro nel tempo · libro mastro dei mercanti (ritratti)                             │
│ 8 SAPERE     PNG conosciuti (muro di ritratti) · parole chieste · libri letti                  │
│ 9 VITA       pasti · bevute e sbornie · riposi · pozioni · veleni · morti e resurrezioni      │
│ 10 KARMA     linea a gradini su 5 fasce, con le cause                                          │
│ 11 BESTIARIO personale      12 ALBO DEI RECORD      13 CODEX DEL COMPLETISTA                   │
└──────────────────────────────────────────────────────────────────────────────────────────────┘
```

Le sezioni si caricano quando si aprono (`<details>` con il titolo in stile di gioco), così la prima vista chiede all'API solo il riassunto. Le scelte di partita e di lettura si ricordano in `localStorage` con `U6.leggi`/`U6.scrivi` (`comune.js:22-27`).

### 4.3 Le sezioni

1. **Colpo d'occhio.** Sei tessere come la `griglia-stat` del diario (`web/assets/diario.js:102-112`), ognuna con una piccola linea di tendenza.
2. **La compagnia** (P27). Una scheda per membro presente o passato: ritratto, livello nel tempo, uccisioni per specie (le tre più frequenti come tessere), danni fatti e subiti, precisione, incantesimi, giorni in compagnia, cadute. Il «migliore della sessione» porta una corona.
3. **Il tempo** (P24). Calendario reale e orologio del viandante (§4.6), elenco delle sessioni a barre, rapporto fra tempo di gioco e tempo reale, giorno e notte in gioco resi come la striscia di sole e lune del gioco (`nuvie/views/sun_moon_strip_widget.cpp:135-152`).
4. **Viaggi.** Passi per mezzo in una barra impilata con le tessere di nave, cavallo e mongolfiera; luoghi scoperti; portali; discese; il viaggio in mare più lungo. Mappa di calore piccola con il pulsante «apri sulla Mappa» (§4.5).
5. **Battaglie.** Uccisioni per specie a barre orizzontali con la tessera; precisione per membro e arma (a segno, sfiorati, mancati); danni subiti per causa ad anello; tabella delle battaglie ordinabile per durata, uccisioni e danni, con collegamento alla mappa; mappe «dove combatti» e «dove cadi».
6. **Magia** (P28). Il **libro degli incantesimi** in 8 cerchi × 10 righe, come la vista del libro nel gioco. Ogni casella ha l'intensità del numero di lanci, il nome italiano da `incantesimi.json` e la formula. Le voci mai apprese sono sbiadite, gli incantesimi appresi hanno un segno. Accanto: reagenti consumati con le 8 tessere (obj 65-72), punti magia spesi, lanci negati per motivo, incantesimi nemici subiti.
7. **Economia** (P29). Oro nel tempo a gradini. **Libro mastro dei mercanti**: per ogni PNG ritratto, oro speso e ricevuto, oggetti comprati e venduti, prezzo medio. È anche la base del «calcolatore di mercanti e prezzi» già proposto. Bilancio per sessione.
8. **Sapere.** Muro dei ritratti dei PNG conosciuti (sagome per gli altri, secondo il livello di spoiler), i 10 interlocutori più frequenti, le parole chieste più spesso, i libri letti con collegamento al testo (`libri.json`), le meditazioni.
9. **Vita.** Pasti per cibo (tessere), bevute e sbornia massima, «Hic!», bivacchi e locande, pozioni per colore (le 8 tessere delle pozioni), avvelenamenti per causa, morti e resurrezioni, esperienza perduta, «per un soffio».
10. **Karma** (P25). Vedi §4.7.
11. **Bestiario personale** (P26). Vedi §4.8.
12. **Albo dei record.** Vedi §4.9.
13. **Codex del completista** (P30). Barre di completamento con i denominatori del §2.12. Cliccando una barra si apre l'elenco degli elementi trovati e mancanti, questi ultimi nascosti secondo il livello di spoiler.

In cima c'è la selezione **Confronta…** (P32), vedi §4.10.

### 4.4 `grafici.js`: grafici a mano (P23)

È un solo file ES5 di qualche centinaio di righe, esposto come `U6.Grafici`. Ogni funzione riceve dati semplici e restituisce una stringa SVG.

| Funzione | Uso |
|---|---|
| `barre(righe, opz)` | Barre orizzontali con icona (tessera o ritratto) ed etichetta diretta: uccisioni per specie, parole, mercanti |
| `colonne(serie, opz)` | Colonne per sessione o per giorno |
| `impilata(parti, opz)` | Passi per mezzo, esiti degli attacchi |
| `gradini(punti, fasce, opz)` | Karma e oro, con bande di sfondo e segni sugli eventi |
| `linee(serie[], opz)` | Confronto fra partite, fino a 4 serie |
| `anello(parti, opz)` | Cause di danno, giorno e notte |
| `calendario(giorni, opz)` | Calendario delle sessioni (§4.6) |
| `orologio(matrice7x24, opz)` | Giorno della settimana × ora |
| `scintilla(valori)` | Linee piccole nelle tessere riassuntive |
| `tabella(dati)` | Il ripiego accessibile di ogni grafico |

I suggerimenti al passaggio usano un solo `div` posizionato e il `<title>` nativo come riserva, per il tocco su telefono. Le icone di tessera sono `div` con `background: url(assets/u6/tessere.png)` e posizione `-(i%64)*16px -(i/64|0)*16px`, ingrandite a 32 px con `image-rendering: pixelated`, come già per le tessere della mappa (`web/assets/stile.css`, `.leaflet-tile`).

### 4.5 Mappe di calore (P16, P31)

- **Nella pagina**: sotto c'è l'immagine d'insieme che il sito ha già, `tessere/0/0/0/0.png` per la superficie (256×256 px, 1 chunk = 2 px) e `tessere/<z>/2/0/0.png` per i sotterranei (1 chunk = 8 px). Sopra va un canvas 128×128 o 32×32 ingrandito con `image-rendering: pixelated`. Scala logaritmica, t = log(1+v)/log(1+max), con tre rampe: **ambra** per la presenza, **fuoco** per combattimenti e cadute (dal nero al rosso, arancio, giallo, come le fiamme della cornice di `carta.png`), **mare** per i viaggi in nave. Selettori per metrica e livello, legenda in chiaro («più scuro = poche visite»).
- **Nella Mappa**: uno strato «Calore» nel pannello *Mostra*, fatto con `L.imageOverlay(canvas.toDataURL(), estensione(livello))`. L'estensione è in `app.js:49`; il sistema di coordinate (`app.js:36`, `41`) fa corrispondere la casella (x, y) a `latLng(y, x)`, quindi i limiti [[0,0],[n,n]] combaciano con le tessere. Opacità regolabile. Il clic sulla mappa piccola della pagina apre `index.php#z/zoom/x/y` (formato già usato da `diario.js:32`) con lo strato acceso.
- **«La via percorsa»** (P31): lo stesso strato può disegnare il percorso di una sessione, cioè i campioni sfoltiti a uno ogni 10 secondi, come una polilinea con i segni degli eventi. Richiede di conservare le posizioni sfoltite in una tabella `tracce(sessione, reale, x, y, z)`: circa 360 righe per ora.

### 4.6 Calendario delle sessioni e orologio del viandante (P24)

- **Calendario**: una griglia SVG di 53 settimane × 7 giorni con mesi e giorni in italiano (L M M G V S D). Il colore segue i minuti giocati in 5 gradini. Al passaggio: «martedì 24 settembre 2026: 2 h 15 min in 3 sessioni (ScummVM)». Il clic filtra tutta la pagina su quel giorno. Mostra anche la serie di giorni consecutivi più lunga.
- **Orologio**: una matrice 7 × 24 con cerchi di area proporzionale ai minuti, per rispondere a «a che ora giochi?». Le ore sono locali del browser, come `U6.dataReale` (`comune.js:50-56`).
- **Elenco delle sessioni**: una barra per sessione, lunga quanto la durata, con i giorni di gioco coperti. Il clic apre il resoconto della sessione (P33).

### 4.7 Andamento del karma (P25)

Linea a gradini da 0 a 99 su cinque bande orizzontali con nomi e colori delle fasce (`app.js:24-31`, `cronista.py:29`). L'asse si commuta fra giorni di gioco e tempo reale. Sulla linea ci sono segni per ogni evento `karma` con causa nota, per esempio «−5: guardie allertate a Britain» o «+10: meditazione a Onestà». Il clic porta alla riga del diario. Sotto: tempo passato in ogni fascia (anello), guadagni e perdite per causa (barre divergenti), karma medio.

### 4.8 Bestiario personale (P26)

- **Dati**: un file generato `web/dati/bestiario.json`, prodotto da `genera_dati.py`, che ha già `basetile()` (righe 65-67). Per ogni specie: obj, nome italiano (da `nomi_oggetti.json`, con correzioni a mano dove serve: 362 e 363 sono entrambi «gargoyle»; 98 è «forziere aperto» ma nel bestiario è il mimic; 365 e 366 condividono il nome), tessera di fronte e fotogrammi d'animazione, allineamento, esperienza, voce del Compendio (`incantesimi.json`, sezione `creature`, 42 voci con pagina).
- **Tessera di fronte**: con la regola di Nuvie `get_downward_facing_tile_num`, cioè BASETILE + `tile_start_offset` + (sud × `tiles_per_direction` + `tiles_per_frame` − 1) + 1 se `frames_per_direction` > 1 (`nuvie/actors/u6_actor.cpp:414-420`). I parametri sono nella tabella `u6ActorTypes` (`nuvie/actors/u6_actor_types.h:31-43`, righe dalla 44). Per le creature fatte di più tessere (drago, idra, serpente d'argento, nave: `u6_actor.cpp:198`, `244`, `259`, `122`) basta la tessera della testa oppure una composizione precalcolata in `genera_dati.py`.
- **Scheda**: la tessera animata (i fotogrammi cambiano con un timer CSS o JS), il nome, e poi comparse, uccise (da chi, con cosa), volte che ti ha ucciso, danni che ti ha fatto, prima e ultima uccisione con data e luogo, collegamento al Compendio nel Manuale. Una specie mai incontrata appare come sagoma con «?».
- **Ordinamento** per pericolosità (esperienza), per numero di uccisioni, in ordine alfabetico o come nel Compendio.

### 4.9 Albo dei record (P18)

È presentato come una pergamena lunga: ogni riga ha una tessera d'icona, il titolo, il valore, chi, dove (collegamento alla mappa) e quando (data reale e di gioco). Tre schede: *di sempre*, *questa partita*, *questa sessione*. Le partite con trucchi sono escluse da «di sempre».

| Record | Misura | Fonte |
|---|---|---|
| Il colpo più forte | danno massimo in un colpo, di chi, con quale arma, contro cosa | `colpi.massimo` |
| La battaglia più lunga | turni o secondi | `battaglie` |
| Strage | più uccisioni in una battaglia | `battaglie` |
| Il nemico più temibile abbattuto | specie con esperienza più alta | `uccisioni` |
| Mano ferma | serie di colpi a segno consecutivi di un membro | `attacco` |
| Per un soffio | PF minimi dell'Avatar senza morire | serie PF (T0) |
| Senza un graffio | giorni di gioco senza cadute | `morte_avatar` |
| Arcimago | incantesimi in una sessione | `incantesimi` |
| Il cerchio più alto | primo lancio di ottavo cerchio (data) | `incantesimo` |
| Forziere pieno | oro massimo posseduto | serie oro (T0) |
| Grande acquisto | la spesa più alta in un colpo | `oro.massimo` |
| Cliente affezionato | il mercante con più oro speso | `oro` |
| Lupo di mare | il viaggio in nave più lungo (passi consecutivi) | campioni |
| Più in alto dei gabbiani | il volo in mongolfiera più lungo | campioni |
| Instancabile | passi in una sessione | `passi` |
| Nel cuore della terra | tempo reale dall'inizio al quarto livello | eventi `livello` |
| Esploratore lampo | luoghi nuovi in una sessione | eventi `luogo` |
| Gran chiacchierone | la conversazione più lunga (domande) | `dialoghi.massimo` |
| Volti nuovi | PNG conosciuti in un giorno di gioco | eventi `incontro` |
| Bibliotecario | libri letti in una sessione | `letture` |
| Sbornia epica | alcol massimo | serie alcol (T0) |
| Hic! Hic! Hic! | «Hic!» consecutivi | `passi.hic` |
| Buona forchetta | pasti in un giorno di gioco | `pasti` |
| Maratona | la sessione più lunga | `sessioni` |
| Fedeltà | giorni reali consecutivi di gioco | `sessioni` |
| Profezia compiuta | finale più veloce, in ore reali e in giorni di gioco | `finale` |
| Le otto rune | tempo per portarle tutte | traguardo `g_rune_8` |
| Esemplare | karma 99 mantenuto più a lungo | serie karma |
| Redenzione | la risalita più rapida dalla fascia più bassa a quella più alta | serie karma |
| Pescatore | pesci presi | `curiosita` |
| Mani di velluto | furti riusciti senza essere colto | `furti` |

### 4.10 Confronto fra partite (P32)

- **Selezione** di 2-4 partite (nome dell'Avatar, date).
- **Piccoli multipli**: le stesse metriche affiancate, con karma, esperienza totale, uccisioni cumulative e oro in funzione dei giorni di gioco o delle ore reali. Una linea per partita, al massimo 4 colori, con le etichette in fondo alle linee.
- **Tempi ai traguardi**: una tabella con righe per traguardo e colonne per partita (tempo reale e giorni di gioco per raggiungerlo), con la più veloce evidenziata. Vale anche per i passi delle missioni del catalogo.
- **Percorso fantasma** nella Mappa: il percorso di una partita precedente allo stesso giorno di gioco, in tratteggio, accanto alla posizione dal vivo. Richiede `tracce` (§4.5).
- **Onestà dei dati**: un'icona «stima» dove il dato è dedotto e non osservato.

---

## 5. Extra e comodità legati alla telemetria

- **P33. Resoconto della sessione.** Alla chiusura della sessione (`chiudi_sessione`, `cronista.py:371-379`) il cronista scrive un evento `resoconto` nel diario, per esempio: «Sessione di 2 h 10 min: 3 giorni in Britannia, 14 nemici abbattuti (Dupre 6), 4 incantesimi, 230 monete spese da Arbeth, un nuovo record». Il sito lo mostra come una pergamena stampabile (CSS di stampa), da conservare come «pagina di diario». Nel diario si possono aggiungere anche **bollettini di battaglia** narrati in italiano a partire da `battaglie`, per esempio: «Presso Destard la compagnia affronta quattro troll: Dupre ne abbatte due con l'ascia a due mani; Iolo ferito gravemente».
- **P34. Iolo canta le gesta al bivacco.** `TimedRest::bard_play` oggi scrive solo «plays a tune» (`timed_event.cpp:814-824`). Con i contatori della giornata già in memoria nel modulo di telemetria, può scegliere una strofa (pochi modelli con segnaposto, tradotti via `scummvm_extra.po`) sulle gesta del giorno: uccisioni, viaggi, sbornie. Tocca il gioco, quindi va discussa con le fasi F5 e F6 già approvate. L'ispirazione è Ultima VII, dove i compagni commentano gli eventi, nello spirito delle comodità «solo del capitolo successivo».
- **P35. Avvisi dal vivo** (è l'extra «avvisi» già proposto), alimentati da telemetria e campioni:
  - reagenti sotto una soglia per gli incantesimi più usati;
  - «ultimo salvataggio 45 minuti fa» (T7);
  - veleno che dura da N turni;
  - sbornia (alcol > 3, soglia degli inciampi in `player.cpp:343`);
  - torcia in esaurimento;
  - sessione lunga.

  Li mostra la pagina della Mappa.
- **P36. Traguardi nuovi**, vedi §6.
- **P37. Esportazione.** `api.php?azione=esporta&partita=N&formato=csv|json` restituisce il cubo e le serie (è l'extra «esportazione» già proposto), più l'archivio grezzo `jsonl.gz` del §3.7.8. Serve anche a conservare le partite fuori da `cronaca.sqlite`.

---

## 6. Traguardi resi possibili dalla telemetria

Il catalogo ha 3 traguardi di tipo `altro` (`pellegrino`, `menu_dei_bari`, `cremazione`) e 2 passi di missione `altro` (`mago_di_oz/consegna`, `torta/shubin`) che oggi non si possono verificare (`web/dati/catalogo.json`). Tutti e cinque diventano verificabili:

| Voce | Come |
|---|---|
| `mago_di_oz/consegna` | Evento `scambio` con `verso: dato`, obj 151 qualità 75, PNG Lord British (5), seguito da `ricevuto` obj 77 |
| `torta/shubin` | `scambio` con `dato` obj 417 e PNG 153, più `karma` +5 con `png: 153` |
| `cremazione` | `scambio` o `dialogo` con Glen nel ramo che consegna l'urna (170), da fissare sul listato di Glen |
| `menu_dei_bari` | `parola` nello script di Iolo (A004) con la parola chiave del menu segreto |
| `pellegrino` | Dagli eventi `karma` con causa meditazione per ciascuno degli otto altari: niente più memoria dei bit, che l'altare azzera |

Traguardi nuovi con il tipo `conteggio` (§3.7.3), da passare al lavoro sui traguardi. Ecco venti esempi:

- *Cento teste di ratto*: 100 ratti giganti.
- *Ammazzadraghi*: un drago.
- *Il serpente d'argento*.
- *Colpo da maestro*: 30 danni in un colpo.
- *Mano ferma*: 10 colpi a segno di fila.
- *Arciere*: 500 frecce scoccate.
- *La spada di vetro*: usarla.
- *Tutti gli ottanta*: lanciare ogni incantesimo almeno una volta.
- *Vegetariano*: 30 giorni di gioco senza carne.
- *Astemio*: finale senza una bevuta.
- *Bevitore di Buccaneer's Den*: 20 bevute.
- *Pescatore paziente*: 10 pesci.
- *Topo di biblioteca*: 50 testi letti.
- *Chiacchierone*: 1000 domande.
- *Cliente di tutti*: comprare da 20 mercanti.
- *Ladro gentiluomo*: 10 furti mai colti.
- *Senza macchia*: finale senza cadute.
- *Il sogno del cartografo*: presenza in 90% dei chunk di superficie percorribili.
- *Lupo di mare*: 5000 passi in nave.
- *Notte bianca*: una sessione reale dopo mezzanotte.

---

## 7. Piano a fasi

| Fase | Contenuto | Tocca | Dipende da |
|---|---|---|---|
| **T0**: solo cronista e sito | `telemetria.py` con `campiona()`; tabelle `sessioni`, `serie`, `calore`, `record` (parte T0), `tracce`; rimedi D1 e D2 lato cronista; API `sessioni`, `serie`, `calore`, `record`; pagina con Tempo, Viaggi (senza cavallo), Karma, Economia (oro), Magia (appresi, a durata), uccisioni stimate, Vita (sbornie, riposi), Codex | `mappa/`, `web/` | niente |
| **T1**: motore ScummVM | `misc/telemetry.*`, binding Lua, contesto `g_tel`, hook del §3.2, arricchimenti di `vivo.json`, riga nelle Opzioni di gioco; `tools/scummvm-it.patch` e `ultima_dat.py` rigenerati | `scummvm-it/`, `tools/` | — |
| **T1b**: cronista completo | assorbimento della coda, `telemetria`, `rami`, `conteggi`, `battaglie`, record completi, tipo di condizione `conteggio` | `mappa/` | T1 |
| **T3**: pagina completa | Battaglie, Bestiario, Compagnia, Libro mastro, Sapere, Confronto, strato «Calore» e «La via percorsa» nella Mappa | `web/` | T1b |
| **T4**: extra | resoconti e bollettini, avvisi, esportazione, traguardi nuovi, Iolo al bivacco | tutto | T3 |

T0 è indipendente dal motore e ha già valore da solo, perché risponde a metà della richiesta (tempo, calore, karma, sessioni, record personali di base). Conviene partire da lì e intanto verificare D1 e D2 in gioco.

---

## 8. Rischi e verifiche da fare

| # | Rischio o dubbio | Come verificarlo |
|---|---|---|
| R1 | D1: morte dell'Avatar non vista al secondo | Morire apposta in ScummVM con il cronista acceso e guardare il diario |
| R2 | D2: compagno caduto registrato come «lascia la compagnia» | Far cadere un compagno in combattimento |
| R7 | Crescita della coda se il cronista non gira | Tetto nel motore (§3.3) e assorbimento a blocchi (§3.5) |
| R8 | Fuso orario: `getTimeAndDate` dà l'ora locale, il cronista usa UTC (`cronista.py:65-66`) | Conversione nel cronista con il fuso della macchina, che è la stessa del gioco |
| R9 | Corrispondenza fra numeri di incantesimo e nomi italiani | Il numero è (cerchio − 1) × 16 + indice − 1 (`magic.lua:81`); associare `incantesimi.json` per nome inglese voce per voce (nomi come «Lock» e «Mass Invis» in `magic.lua:492`, `539`) e salvare il numero nel JSON |
| R10 | Proposta a ScummVM ufficiale (prevista a fine lavoro) | La telemetria resta spenta senza variabile d'ambiente o chiave di configurazione, come `live_state` (`live_state.h:30-38`); gli script Lua con la guardia `if telemetria then` |
| R11 | Contesa SQLite fra cronista (scrittore) e sito (lettore) | Transazioni brevi, aggregati precalcolati; il WAL solo dopo una prova con il lettore in sola lettura |

---

## 9. Elenco delle proposte

| N | Proposta | § | Fase |
|---|---|---|---|
| P1 | Registro di telemetria nel motore: `misc/telemetry.*`, coda JSONL, flush a 1 Hz e agli eventi chiave, attivazione come `live_state` | 3.3 | T1 |
| P2 | Funzione Lua `telemetria(tipo, campi)` (il Lua di ScummVM non può scrivere file) | 1.2, 3.3 | T1 |
| P3 | Contesto d'attacco `g_tel` nel Lua per attribuire danni e uccisioni ad autore, arma, incantesimo e causa | 3.3 | T1 |
| P4 | Hook C++ di rete: `reduce_hp`, `U6Actor::die`, `set_poisoned`, `resurrect`, karma | 3.2 | T1 |
| P5 | Hook di dialogo: inizio e fine, domande, parole chiave riuscite, oro e oggetti per PNG, karma per PNG | 3.2 | T1 |
| P6 | Hook di usecode: porte, contenitori, trappole, letture, cibo, bevande, pozioni, chiavi, pesca, riposi, locande | 3.2 | T1 |
| P7 | Contatori di passi per mezzo e «Hic!» in `Player::moveRelative`, una riga per flush | 3.2 | T1 |
| P8 | Salvataggi, caricamenti e rami: lettura «la storia» o «tutto il vissuto» | 3.6 | T1 |
| P9 | Contrassegno dei trucchi sulle partite e esclusione dai record di sempre | 2.13 | T1 |
| P10 | Arricchimenti di `vivo.json`: turni, cavallo, combattimento, dialogo, PM, caduti | 3.3 | T1 |
| P13 | Modulo `telemetria.py` del cronista: assorbimento idempotente e campionamento | 3.7.1 | T0, T1b |
| P14 | Schema SQL: sessioni, telemetria, rami, conteggi, serie, calore, battaglie, record | 3.7.2 | T0, T1b |
| P15 | Riconoscimento delle battaglie con esito | 3.7.4 | T1b |
| P16 | Mappe di calore per chunk 8×8, in 8 metriche | 3.7.5, 4.5 | T0, T1b |
| P17 | Aggregazioni per sessione, partita e tutte le partite; condizione `conteggio` per i traguardi | 3.7.3 | T0, T1b |
| P18 | Albo dei record su tre ambiti, con annuncio nel diario | 3.7.6, 4.9 | T0, T1b |
| P19 | Statistiche «fase zero» senza toccare il motore | 7 | T0 |
| P20 | Correzioni al diario: morte dell'Avatar (D1) e compagno caduto (D2) | 1.3 | T0 |
| P21 | API di sola lettura: statistiche, calore, serie, sessioni, record, bestiario, confronto | 3.8 | T0, T3 |
| P22 | Pagina Statistiche «Annali del viandante», 13 sezioni | 4.2, 4.3 | T0, T3 |
| P23 | `grafici.js`: grafici SVG a mano in ES5, accessibili | 4.4 | T0 |
| P24 | Calendario delle sessioni reali e orologio del viandante | 4.6 | T0 |
| P25 | Andamento del karma a fasce, con le cause | 4.7 | T0, T1 |
| P26 | Bestiario personale con le tessere originali e le sagome dei non incontrati | 4.8 | T1b, T3 |
| P27 | Scheda di ogni compagno | 4.3 | T3 |
| P28 | Libro degli incantesimi statistico (8 cerchi × 10) e reagenti | 4.3 | T0, T3 |
| P29 | Libro mastro dei mercanti | 4.3 | T3 |
| P30 | Codex del completista con i denominatori già nei dati del sito | 2.12, 4.3 | T0 |
| P31 | Strato «Calore» e «La via percorsa» nella Mappa | 4.5 | T0, T3 |
| P32 | Confronto fra partite: piccoli multipli, tempi ai traguardi, percorso fantasma | 4.10 | T3 |
| P33 | Resoconto della sessione e bollettini di battaglia narrati | 5 | T4 |
| P34 | Iolo canta le gesta al bivacco | 5 | T4 |
| P35 | Avvisi dal vivo alimentati dalla telemetria | 5 | T4 |
| P36 | Cinque voci «altro» del catalogo rese verificabili e 20 traguardi nuovi con `conteggio` | 6 | T4 |
| P37 | Esportazione CSV e JSON e archivio delle partite | 5 | T4 |

---

### Fonti lette per questo studio

- **Sito**: `mappa/LEGGIMI.md`, `tools/README.md`, `mappa/cronista.py` (intero), `mappa/web/api.php`, `inc/comune.php`, `diario.php`, `traguardi.php`, `index.php`, `.htaccess`, `assets/comune.js`, `diario.js` (parte), `app.js` (parte), `stile.css` (parte), `dati/*.json` (struttura), `mappa/ricerca/meccaniche.json` (tracce e dubbi), `mappa/strumenti/genera_dati.py` (parte), `gioca.sh`.
- **Motore C++**: `nuvie/misc/live_state.{cpp,h}`, `core/game.cpp` (ciclo principale), `script/script.cpp` (registrazioni, `call_*`, `translate`, karma, dissolvenze), `script/script_actor.cpp` (setter, `kill`), `common/lua/linit.cpp`, `liolib.cpp`, `loslib.cpp`, `scummvm_file.cpp`, `common/fs.h`, `common/system.h`, `actors/actor.cpp`, `actor.h`, `u6_actor.cpp`, `u6_actor_types.h`, `actor_manager.cpp` (caricamento OBJLIST), `core/magic.cpp`, `player.cpp`, `player.h`, `party.cpp`, `converse.cpp`, `converse.h`, `converse_interpret.cpp`, `events.cpp` (parti), `timed_event.cpp` (`TimedRest`), `game_clock.cpp`, `egg_manager.cpp`, `effect.cpp` (parti), `map.cpp` (chunk), `usecode/u6_usecode.cpp` (le funzioni citate), `u6_object_types.h`, `save/save_game.cpp`, `obj_list.h`, `nuvie.cpp`, `menus/gameplay_dialog.cpp` (righe citate).
- **Script Lua**: `lua/actor.lua` (tabella delle creature, combattimento, danni, morte, furti, arresto, incantesimi, morte dell'Avatar), `lua/magic.lua` (intero), `lua/init.lua` (intero), `lua/usecode.lua`, `lua/magic/*/{light,great_light,infravision,negate_magic,time_stop,eclipse}.lua`.
- **Listati dei dialoghi**: `src/converse/B004_Arbeth.u6s`, `A095_Charlotte.u6s`, `A036_Xiao.u6s`, `B102_Wisp.u6s` (righe citate).
