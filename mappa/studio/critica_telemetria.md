# Critica dello studio «Telemetria e sezione Statistiche»

*24 settembre 2026 · critico dell'area «telemetria» · verifica di `studio/telemetria_studio.md` sul codice e sui dati reali.*
*Nel progetto non è stato modificato nulla: ho solo letto file.*

*Nota sulle versioni.* Dopo la stesura dello studio (10:30), `mappa/` è cambiata più volte, anche durante questa verifica. `cronista.py` ha avuto tre versioni: 10:53, 15:08 e 15:13. Ho citato quella delle 15:13, con md5 `720e1d78…`. `app.js`, `traguardi.js`, `catalogo.json` e gli altri dati rigenerati sono delle 15:06-15:08. Il motore C++ e gli script Lua non sono cambiati dalle 07:45. Le citazioni di `mappa/` qui sotto valgono per quelle versioni, e per `cronista.py` indico anche la funzione, perché il file è in pieno lavoro. Lo studio cita versioni precedenti. Il §0-bis dice che cosa ne segue.

Abbreviazioni come nello studio: `nuvie/…` = `scummvm-it/engines/ultima/nuvie/…`, `lua/…` = `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/…`, `mappa/…`. In più: `src/…` = listati originali dei dialoghi (`src/converse/`), `trad/…` = `traduzione/…`.

---

## 0. Verdetto in breve

- **Le citazioni del motore e del Lua sono affidabili.** Ho ricontrollato circa 130 riferimenti file:riga. Sono esatti, salvo tre scarti di una riga e qualche imprecisione di descrizione (§6). Le 32 funzioni di `u6_usecode.cpp` citate cominciano tutte alla riga indicata. Tabelle, offset di OBJLIST, formula dell'esperienza, timer degli incantesimi e codici operativi del dialogo corrispondono al codice.
- **Le citazioni di `mappa/` sono superate.** `cronista.py` è stato riscritto dopo lo studio. Alcuni difetti che lo studio e questa critica segnalavano sono già corretti, altri restano aperti (§0-bis). Anche le righe di `gioca.sh` sono sbagliate nello studio (§6).
- **I vincoli V1-V3 e V6 e le diagnosi D1, D2 e D3 sono confermati.** D1 non è «probabile»: il codice la rende certa (§1.1). Il cronista attuale lo sa già: aspetta da ScummVM un contatore `morti_sessione` (`confronta()`, `cronista.py:421-431`), che però **il motore non scrive ancora** (nessuna occorrenza in `scummvm-it/`). Quindi i traguardi `g_morte` e `g_morte_5` e la voce «Cadute» del diario oggi non possono ancora scattare. Il §5, L4 indica un aggancio di due righe che lo risolve.
- **Il rimedio T0 di D1 proposto dallo studio è sbagliato.** L'incantesimo *Aiuto* (primo cerchio) produce esattamente la stessa firma della morte: salto a (307,352,0), tutti i PF pieni, orologio portato all'udienza. Il segno che distingue la morte è il **calo dell'esperienza dell'Avatar** (§3, P20).
- **Quattro difetti strutturali** sono sfuggiti all'analista:
  - il contatore dei turni (`tu`) si azzera a ogni caricamento;
  - il contesto `g_tel` non regge l'annidamento, per esempio una trappola che scatta durante un attacco;
  - gli «incantesimi appresi» non si possono ricavare dall'inventario appiattito di `vivo.json`;
  - la coda di telemetria produce un segmento al secondo, non «qualche centinaio di file l'ora».
- **La lacuna più grave per la richiesta dell'utente** («più partite, in maniera cumulativa») è l'**identità della partita**. Il cronista la decide ancora solo dal nome dell'Avatar, e ora lo dichiara nella sua intestazione (`cronista.py:12-15`; §5, L1).
- **Conteggio delle 35 proposte:** 23 confermate, alcune con precisazioni che non cambiano il progetto; 12 da correggere; nessuna da scartare per intero. Da scartare sono 5 *parti* di proposte (§4).

---

## 0-bis. Che cosa è cambiato nel progetto dopo lo studio

| Punto dello studio o della critica | Stato nel codice attuale | Prova |
|---|---|---|
| D1, morte dell'Avatar | **In corso, solo lato cronista.** Il cronista legge `morti_sessione`, un contatore dall'avvio del motore, e non conta il primo campione di una sessione. Il motore non lo scrive: finché manca, il cronista passa per il ramo che cerca PF a 0, e non li vede mai | `confronta()`, `cronista.py:421-431`; `live_state.cpp:114-156` (nessun campo del genere) |
| (307,352,0) come destinazione ambigua | **Già noto al cronista.** Lo esclude dai portali rossi perché è anche il punto della resurrezione e di *Aiuto* | `portale()`, `cronista.py:336-339`; `PORTALI_ROSSI` a `49-53` |
| L3, «PNG conosciuti» gonfiato | **Risolto.** Contano solo gli attori con un nome in `personaggi.json` | `cronista.py:453-465` |
| L7 e P19, base delle stime al primo campione | **Risolto per le statistiche esistenti.** `caricato` blocca le differenze al primo campione di una sessione e quando il tempo di gioco torna indietro. L'esperienza si ricorda per attore e conta solo oltre il massimo già contato | `cronista.py:353-357`, `399-420` |
| P33, chiusura della sessione | **Semplificato.** Ora tutte le chiusure passano da `chiudi_sessione()`: silenzio di 120 s, SIGTERM/SIGINT/SIGHUP, cambio di partita, sessione rimasta aperta da un cronista morto | `cronista.py:207-219`, `520-522`, `630-648`, `197-205`, `159-166` |
| Nome dell'Avatar | **Corretto.** È il nome dell'attore 1, non quello del personaggio comandato | `nome_avatar()`, `cronista.py:105-109` |
| Denominatori | `luoghi.json` ha 59 voci (non 58); il catalogo ha 158 passi (non 157) e **sei** voci `altro`, non cinque: si aggiunge `runa_giustizia/chiave_resa` | `web/dati/*.json` letti alle 15:15 |

---

## 1. Verifiche di fondo

### 1.1 Confermate

| Punto | Esito | Prova |
|---|---|---|
| V1: il Lua non scrive file | **Confermato** | `luaL_openlibs` apre `io` e `os` (`common/lua/linit.cpp:21-22`), ma `LuaFileProxy::create` restituisce `LuaFileRead` per ogni file che non è `config.lua` (`common/lua/scummvm_file.cpp:28-33`). Il costruttore fa `assert(mode == "r")` (238-242) e `write()` restituisce 0 (268-271) |
| V2: niente scrittura in aggiunta | **Confermato** | `FSNode::createWriteStream(bool atomic = true)` (`common/fs.h:286`), usata così in `live_state.cpp:158-169` |
| V3: niente `vivo.json` durante gli effetti bloccanti | **Confermato** | `AsyncEffect::run` richiama `update_once` (`core/effect.cpp:1847-1859`, `core/game.cpp:652-673`). `live_state_update` è chiamata solo in `play()` (`game.cpp:635`) |
| V6: trucchi | **Confermato** | `game.h:249-263`; `Events::alt_code` (`core/events.cpp:1625`, casi 400, 456, 500, 501, 214) |
| D1: morte dell'Avatar invisibile | **Confermato, ed è certo** | Vedi il paragrafo sotto la tabella |
| D2: compagno caduto = «lascia la compagnia» | **Confermato** | `U6Actor::die` → `party->remove_actor(this, true)` (`actors/u6_actor.cpp:1480-1481`), che decrementa `num_in_party` e tiene IN_PARTY (`core/party.cpp:184-201`). Il cronista scrive l'assenza come uscita (`cronista.py:396-397`). In più il morto viene spostato a (0,0,0) (`u6_actor.cpp:1486-1487`), quindi un campo `caduti` non avrà una posizione utile |
| D3: il demone vale 55, non 68 | **Confermato** | (35+26+31+100+20+10)/4 = 55,5, arrotondato per difetto con `math.floor` (`lua/actor.lua:94`, `1077`). `ricerca/meccaniche.json` cita anche la resurrezione a `actor.lua:3709-3714`: le righe vere sono 3701-3706 |
| Chunk 8×8, 21.504 celle per metrica | **Confermato** | `core/map.cpp:564-597`. `tessere/0/0/0/0.png`, `1/2/0/0.png` e `5/2/0/0.png` esistono e sono 256×256 |
| Sovrapposizione sulla mappa | **Confermato** | `ll(x,y)` = `latLng(y+0.5, x+0.5)` (`web/assets/app.js:36`) ed `estensione()` (`app.js:51`): i limiti [[0,0],[n,n]] combaciano |
| CSP compatibile | **Confermato** | `web/.htaccess`: `img-src 'self' data:`, `style-src 'self' 'unsafe-inline'` |
| Denominatori | **Confermati con due aggiornamenti** | `personaggi.json` ha 187 voci (id 1-187), di cui 186 con un nome (l'id 1 è l'Avatar); `luoghi.json` **59**; `libri.json` 128; `incantesimi.json` 80 incantesimi e 42 creature; `catalogo.json` 30 missioni con **158** passi e 116 traguardi; `traguardi_generali.json` 31 |

**Perché D1 è certa.** `actor_avatar_death()` non aspetta il ciclo principale. Parte nella stessa catena Lua del colpo mortale, in uno di questi punti:

- `subtract_movement_pts`, alla fine del turno dell'attaccante (`actor.lua:246-257`);
- `actor_update_all` (`actor.lua:1857-1862`);
- `magic_cast_spell` (`magic.lua:48-50`);
- `explode_obj` (`init.lua:506-510`).

Tutto avviene dentro `moveActors()`, che in `play()` precede `live_state_update` (`game.cpp:623` e `635`). Nessun campione può quindi vedere l'Avatar con PF a 0. Il commento del cronista attuale dice la stessa cosa (`cronista.py:423-424`).

### 1.2 Tabella esperienza → specie (§3.4 dello studio)

Ho ricalcolato la tabella da `actor.lua:70-199` (64 righe, 50 con allineamento malvagio o caotico). I valori dell'analista sono giusti, ma servono tre correzioni.

1. **I valori distinti sono 27, non 26.** Quelli univoci sono **17**, contando la nave pirata (412, 45), e gli ambigui 10.
2. **L'allineamento che decide l'esperienza è quello dell'attore, non quello della tabella.** La creatura nata da un uovo prende l'allineamento dall'uovo: `alignment = egg->quality % 10` (`core/egg_manager.cpp:162`). `alignment_is_evil` accetta sia il malvagio sia il caotico (`init.lua:126-130`).
   - Un animale nato ostile dà quindi esperienza: coniglio 5, pecora 6, uccello, mucca, cane, topo e gatto 9, cervo 11, donna 12, agricoltore (385) 13, cavallo 18.
   - In pratica è raro, ma quei valori vanno segnati «possibili se ostili».
3. **La formula è quella ricostruita da Nuvie.** Le funzioni portano gli indirizzi dell'originale (`combat_range_weapon_1D5F9`, `actor.lua:1542`), ma che l'originale dia gli stessi valori non è verificato.

---

## 2. Proposte confermate (23)

Sono fattibili come descritte. Accanto a ciascuna c'è la prova principale e, dove serve, una precisazione che non cambia il progetto.

| N | Proposta | Prova e precisazioni |
|---|---|---|
| **P2** | Funzione Lua `telemetria()` | La registrazione va accanto a `translate` (`script/script.cpp:556-557`). Due precisazioni. `json_string` è `static` in `live_state.cpp:56` e va spostata in un file comune. Scarta i byte ≥ 0x7f (`live_state.cpp:62`), quindi il campo `testo` perderebbe le lettere accentate del set di caratteri del gioco: dal Lua devono passare solo numeri |
| **P4** | Hook C++ di rete | `reduce_hp` (`actors/actor.cpp:1467-1477`) è chiamata solo da `Actor::hit` (`actor.cpp:1622`), a sua volta chiamata da `effect.cpp:534` e `806` e dal binding Lua `Actor.hit` (`script/script_actor.cpp:1126-1139`), che però gli script di Ultima VI non usano (lo usa solo Martian Dreams). Precisazioni:<br>• `set_poisoned` (`actor.cpp:297-307`) viene chiamata anche su chi è già avvelenato, quindi va emesso solo il cambio di stato;<br>• l'evento `morte` va letto in cima a `U6Actor::die`, perché per gli attori temporanei `Actor::die` → `clear_actor` azzera `obj_n` (`actor.cpp:1520-1521`, `actor_manager.cpp:881-886`);<br>• per l'Avatar `die` esce subito (`u6_actor.cpp:1442-1443`);<br>• `Player::add_karma`/`subtract_karma` servono solo al dialogo (`converse_interpret.cpp:677`, `680`). Il Lua passa da `player_subtract_karma`/`player_add_karma` (`init.lua:238-250`), che è il punto giusto per la causa |
| **P6** | Hook di usecode | Tutte le righe citate sono esatte. In `use_food` l'alcol sale solo se beve il personaggio del giocatore (`u6_usecode.cpp:1577-1582`) |
| **P7** | Contatori di passi e «Hic!» | `player.cpp:343-348` e `401-436` confermati. Il canale va cambiato, vedi P1 |
| **P8** | Salvataggi, caricamenti e rami | `SaveGame::load`/`save`/`load_original` (`save/save_game.cpp:305`, `357`, `138`); flag automatico in `nuvie.cpp:310-313`. Precisazione: missioni e traguardi restano monotoni (`cronista.py:10`), quindi la lettura «La storia» può mostrare un traguardo ottenuto in un ramo poi abbandonato. Va detto nella pagina |
| **P10** | Arricchimenti di `vivo.json` | Tutti i getter esistono (`get_magic`: `actor.h:450`; `is_in_combat_mode`: `party.h:163`). Il campo `caduti` non avrà posizione (vedi D2). All'elenco va aggiunto `morti_sessione`, che il cronista già legge (`cronista.py:421-431`; aggancio al §5, L4). Gli altri arricchimenti mancanti sono al §5, L5 |
| **P13** | `telemetria.py` | Va chiamato prima dell'uscita anticipata di `giro()` (`cronista.py:523-524`), come dice l'analista |
| **P14** | Schema SQL | Coerente con `SCHEMA` (`cronista.py:61-73`). Precisazione: `calore` non ha una colonna `ramo`, quindi le mappe «dove combatti» non possono filtrare «La storia». Va aggiunta, oppure si dichiara che il calore è sempre «vissuto» |
| **P16** | Mappe di calore per chunk | Vedi §1.1 |
| **P17** | Aggregazioni e condizione `conteggio` | `valuta_catalogo()` valuta `vero()` a ogni giro per ogni traguardo non ancora sbloccato (`cronista.py:493-511`). La condizione `stat` legge la memoria (`275-276`): la nuova `conteggio` va fatta allo stesso modo, in memoria o in cache, non con una query al secondo |
| **P21** | API di sola lettura | `cronaca()` in sola lettura con `busy_timeout` (`api.php:54-63`); `intero()` (`77-83`) |
| **P22** | Pagina a 13 sezioni | `SEZIONI` in `inc/comune.php:8-15` |
| **P23** | `grafici.js` | Due precisazioni. Per le icone a 32 px il foglio va scalato: `background-size: 2048px 1024px` e posizioni ×32, perché `tessere.png` misura 1024×512 (letto dall'intestazione PNG). Il sito usa già `padStart` (ES2017, `diario.js:174`), quindi ES5 è lo stile della casa, non un vincolo rigido |
| **P24** | Calendario e orologio | Solo T0, dagli eventi `sessione` («Riprendi il viaggio», `cronista.py:547`; «Chiudi il gioco dopo…», `215-216`), che portano l'ora reale |
| **P25** | Karma a fasce | Colori e nomi delle fasce in `app.js:25-31` e `cronista.py:35`. Tra le cause manca *Borseggio*, −5 (`magic/circle_05/pickpocket.lua:20`) |
| **P26** | Bestiario personale | La regola della tessera di fronte è esatta (`u6_actor.cpp:414-420`), e anche le omonimie (362/363 «gargoyle»; 98 «forziere aperto»; 365/366 «rampicante groviglio» in `nomi_oggetti.json`). I nomi vanno corretti, vedi §5, L9 |
| **P27** | Scheda del compagno | Dipende da P3 e P5 |
| **P29** | Libro mastro dei mercanti | Dipende dalle correzioni di P5 |
| **P31** | Strato «Calore» e «La via percorsa» | Vedi §1.1 |
| **P32** | Confronto fra partite | Dipende da L1 (identità della partita) |
| **P33** | Resoconto della sessione | Precisazione aggiornata: tutte le chiusure passano ora da `chiudi_sessione()` (`cronista.py:207-219`), chiamata per silenzio di 120 s (`520-522`), per segnale (`630-648`), al cambio di partita (`200-201`) e per una sessione rimasta aperta (`165-166`). Il resoconto va agganciato lì, in un solo punto. Attenzione: il commit spetta a chi chiama (`209`) |
| **P34** | Iolo canta al bivacco | Suona il primo membro con oggetto `OBJ_U6_MUSICIAN`, non per forza Iolo (`timed_event.cpp:816-821`). Iolo lo è (`personaggi.json`, id 4, `o` 386). La riga esistente è tradotta in `trad/scummvm.po:1488` («%s suona una melodia.»). Resta una modifica al testo di gioco: va resa facoltativa |
| **P37** | Esportazione | Niente da eccepire |

---

## 3. Proposte da correggere (12)

### P1. Registro di telemetria nel motore

1. **Il tetto dei 20.000 segmenti non esiste «come in `live_state.cpp:160-164`».** Quelle righe mandano un solo avviso quando la scrittura fallisce. Il motore non sa quanti segmenti il cronista abbia già assorbito se non rilegge la cartella.
   - **Correzione:** contare i file una volta all'avvio della sessione, poi contare i propri, e fermarsi al tetto.
2. **La stima «qualche centinaio di file l'ora» è sbagliata.** Con P7 (una riga `passi` a ogni flush) ogni secondo di cammino produce un segmento, cioè fino a 3600 file l'ora. Il tetto di 20.000 copre allora circa 5 ore e mezza di arretrati.
   - **Correzione:** i contatori cumulativi (passi per mezzo, «Hic!», secondi in combattimento) vanno in `vivo.json` come campi cumulativi della sessione. Il file viene già riscritto ogni secondo (`live_state.cpp:114-156`) e il cronista fa la differenza, come fa già con `morti_sessione` (`cronista.py:425-426`). La coda porta solo eventi discreti.
3. **Gli arretrati non sanno a quale partita appartengono.** Le righe non contengono né il nome dell'Avatar né un identificativo di partita, e l'evento `avvio` precede il caricamento. Il cronista sceglie la partita dallo stato (`scegli_partita()`, `cronista.py:185-195`), quindi gli arretrati di una sessione vecchia, assorbiti mentre si gioca un'altra partita, finirebbero in quella sbagliata.
   - **Correzione:** ogni segmento comincia con una riga di testata `{t:'testata', nome, gm}`. Il nome va preso da `actor_manager->get_avatar()->get_name()`, **non** da `player->get_name()`, che in modalità solitaria restituisce il personaggio comandato (`player.cpp:231-236`). È la stessa scelta del cronista (`nome_avatar()`, `cronista.py:105-109`). Vedi anche L1.

### P3. Contesto d'attacco `g_tel`

1. **`actor_attack` ha molte uscite** (`actor.lua:1350`, `1363`, `1369`, `1413`, `1434`, `1447`, `1509`, `1513` e la fine a `1539`), quindi «azzerare alla fine» non basta.
   - **Correzione:** rinominare la funzione in `actor_attack_impl` e scrivere un involucro che salva il contesto, chiama e lo ripristina.
2. **L'annidamento attribuisce male i danni.** Colpire un forziere con una trappola dentro fa scattare `actor_use_effect(attacker, child)` (`actor.lua:1129-1133`), che ferisce con `actor_hit(actor, random(...))` senza attaccante (`3670`, `3683`). Con il `g_tel` dell'attacco ancora attivo il registro scriverebbe «Dupre ferisce Dupre con l'ascia». Lo stesso vale per i barili esplosi (`explode_obj`, `init.lua:499-505`).
   - Anche `magic_cast_spell`, chiamata dentro `actor_attack` per gli incantesimi dei mostri (`1439`), non deve azzerare il contesto ma **ripristinare** quello precedente.
   - **Correzione:** `g_tel` diventa una pila (spingi e togli). Servono contesti espliciti in `actor_use_effect` (`acido`, `bomba`, `gas`) e in `explode_obj` (`esplosione`), oltre a quelli già elencati.
3. **Dove emettere `uccisione`.** L'evento va nel solo ramo `actor_dead` (`actor.lua:1097-1104`). Non va nel ramo della nave della compagnia che diventa zattera (`1083-1096`), che merita un evento a sé (`nave_perduta`), né quando i PF erano già a 0 (`1069`).
4. **Danno nominale e danno effettivo.** Vanno registrati tutti e due, con un segno per il valore 255. La spada di vetro vale 255 (`weapon_dmg_tbl`, `actor.lua:786`), e per 255 `actor_take_hit` salta sia il tiro sia l'armatura (`947`, `955`).

### P5. Hook di dialogo

1. **`U6OP_DELETE` ignora quanto ha tolto davvero** (`converse_interpret.cpp:661`), mentre `inventory_del_object` lo restituisce (`actor.cpp:825-842`).
   - Esempio concreto: Shubin toglie l'uovo **all'Avatar** chiunque lo porti (`src/B054_Shubin.u6s:91-95`: `OBJINPARTY` per il controllo, `DELETE d3:1` per la rimozione, poi `ADDKARMA 5`).
   - Lo stesso vale per `U6OP_GIVE`: scarta il risultato della rimozione (`converse_interpret.cpp:671`) e crea comunque l'oggetto nel destinatario (`672-674`).
   - **Correzione:** registrare la quantità effettiva e non emettere lo `scambio` se è 0.
2. **Dalla `parola` va escluso il jolly `*`** (per esempio `src/B093_Honesty.u6s:78`, `src/A004_Iolo.u6s:124`), altrimenti ogni domanda risulta «con risposta».
3. **In `op_create_new` l'aggancio va dopo il caso speciale dell'Amuleto della Sottomissione** (`converse_interpret.cpp:489-492`).
4. **L'attribuzione «per PNG» va fatta su `converse->npc_num`** (`converse.h:106`), non su `script_num` (107): le guardie condividono uno script, come dice il commento alla riga 107. Negli argomenti delle operazioni (`SETF`, `CLEARF`, `GIVE`, `DELETE`, `NEW`) il valore 235 (0xeb) vuol dire «il PNG con cui si parla»: va registrato il numero risolto da `npc_num()` (`converse_interpret.cpp:1179`), non quello grezzo.

### P9. Trucchi

- **Aprire il menu di Iolo non è barare.** Il menu si apre con «spam» tre volte e poi «humbug» (`src/A004_Iolo.u6s:108-120`). Si bara scegliendo le voci che creano oggetti, cambiano i flag o modificano gli attributi (`139` e seguenti: «Get items», «Set flags», «Edit party», «Edit player»; `ASSIGN` su STR, INT, DEX, LVL ed EXP a `367-383`).
  - **Correzione:** segnare «con aiuti» solo quando, nel dialogo con il PNG 4 dopo il menu, avviene un `NEW`, un `SETF`/`CLEARF` o un `ASSIGN` su un attributo.
  - Gli `ASSIGN` su livello e intelligenza li fanno anche gli altari (`B093_Honesty.u6s:110-113`), quindi il filtro va sul PNG 4.
- **I trucchi del motore:** basta campionare `are_cheats_enabled()` (`game.h:255`) a ogni flush: modalità dio e lancio illimitato valgono solo con i trucchi attivi (`game.h:249-263`).

### P15. Battaglie

«30 turni» e la «durata in turni» si appoggiano a `get_move_count()`, che ha due problemi:

- conta solo i passi e le soste del giocatore (`player.cpp:447`, `517`), non gli attacchi;
- torna a 0 a ogni caricamento, perché `GameClock::load` chiama `init()` (`game_clock.cpp:44-45`, `59-60`) e `save` non lo scrive (`118-134`).

**Correzione:** misurare in minuti di gioco (`gm`) e in secondi reali. `tu` serve al più per ordinare gli eventi dentro una sessione. Anche il campo `tu` del formato (§3.2) e la statistica T4 vanno ridefiniti così (vedi §4).

### P18. Albo dei record

- **Il record «Il colpo più forte» lo vince sempre la spada di vetro** (255, vedi P3 punto 4). Un suo colpo su un drago vale 150 danni effettivi. Lo vince anche la modalità dio (`actor.lua:966-968`).
  - **Correzione:** calcolare il record sul danno effettivo senza i colpi da 255, e tenere a parte un record «La spada di vetro».
- **«Per un soffio» in T0 è approssimato**, perché i campioni al secondo non vedono i cali brevi né ciò che accade durante gli effetti (V3). In T1 va letto dal campo `pf` dell'evento `danno`.
- **«Senza un graffio» e «Senza macchia»** valgono solo dopo la correzione di D1 (P20).
- **«Nel cuore della terra»** è il tempo al traguardo `g_profondo` (`cronista.py:579`): va riusato, non ricalcolato. Il traguardo si chiama «Il cuore della terra»: il record può prendere lo stesso nome o uno ben distinto, non uno quasi uguale.

### P19. Statistiche di «fase zero»

- **D2 non si ripara in T0 come scritto.** Il caduto sparisce da `compagnia`, e `vivo.json` non ha nulla sui non membri (`live_state.cpp:120-131`). In T0 è possibile solo l'euristica del karma descritta in P20.
- **«Incantesimi appresi»** in T0 conta troppo (vedi P28).
- **Le stime T0 fatte dal cronista** (uccisioni dall'esperienza, bevute dall'alcol, danni dai PF) vanno calcolate solo quando `caricato` è falso (`cronista.py:353-357`). Per l'esperienza vanno riusati i contatori per attore che il cronista già tiene (`399-420`), senza introdurre una seconda base.

### P20. Correzioni al diario (D1 e D2)

**D1, rimedio T0 dello studio.** La regola proposta, «salto a (307,352,0) con PF pieni e orologio avanzato», dà falsi positivi.

- **L'incantesimo *Aiuto*, del primo cerchio**, fa la stessa cosa (`magic/circle_01/help.lua:1-9`): `party_resurrect_dead_members`, `party_heal`, `player_move(0x133, 0x160, 0)`, `get_LB_to_throne`.
- **Un portale rosso** porta anch'esso a (0x133,0x160,0) (`u6_usecode.cpp:105`, `red_moongate_tbl`), e con una compagnia sana i PF sono già pieni. Il cronista attuale lo sa e lo esclude dai portali (`cronista.py:336-339`).
- **Una nuova partita comincia proprio lì.** Avatar a (307,352,0) in `personaggi.json`, id 1.
- **L'orologio non avanza sempre.** `get_LB_to_throne` sposta l'ora solo fuori dalle fasce 8-11 e 14-17 (`actor.lua:3708-3715`).

**Stato attuale.** Il cronista ha scelto una regola diversa da quella dello studio (§0-bis): aspetta `morti_sessione`, che il motore non scrive ancora (`cronista.py:421-431`).

**Correzione:**

- Va scritto `morti_sessione` con l'aggancio del §5, L4. È esatto, e rende inutile qualsiasi euristica.

**D2, rimedio T0.** Se un membro sparisce dall'elenco **e** nello stesso campione il karma cala di 5, oppure arriva a 0, si tratta di una caduta (`actor.lua:1070`, `player_subtract_karma(5)`). Un congedo non tocca il karma. L'euristica non vale per le morti da esplosione C++, perché `reduce_hp` non tocca il karma (`actor.cpp:1467-1477`). Il rimedio vero resta `caduti` (T1). Oggi il cronista scrive ancora «X lascia la compagnia» (`cronista.py:396-397`).

**Fase:** P20 va scritto «T0 euristica, T1 esatto», non «T0».

**Conseguenza da dichiarare:** la correzione rende di nuovo raggiungibili `g_morte` e `g_morte_5` (`cronista.py:595-596`) e la voce «Cadute» del diario (`diario.js:177`).

### P28. Libro degli incantesimi statistico

Un oggetto 58 nell'inventario non è un incantesimo nel libro.

- Gli incantesimi comprati arrivano nell'inventario principale: `op_create_new` → `inventory_new_object` → `inventory_add_object` senza contenitore (`converse_interpret.cpp:494`, `actor.cpp:772-821`).
- `obj_manager.cpp:755-757` è solo la regola che *permette* di riporli nel libro (`can_store_obj`); non li sposta.
- L'inventario di `vivo.json` è appiattito e perde il contenitore (`live_state.cpp:71-81`).

**Correzione:**

- un campo `libro` in `vivo.json`, con le qualità degli oggetti 58 contenuti negli oggetti 57.

Senza questa modifica la misura si chiama «incantesimi posseduti», non «appresi».

### P30. Codex del completista

- **Numeratore dei PNG: già corretto.** Nella prima stesura segnalavo che il cronista contava ogni attore con il bit 0 acceso, compresi altari, Singolarità, fuoco fatuo e guardie. Ora conta solo gli attori con un nome in `personaggi.json` (`cronista.py:453-465`). Il Codex deve usare lo stesso filtro.
- **Denominatore dei PNG: 186, non 187.** L'id 1 di `personaggi.json` è l'Avatar, senza nome.
- **Altri denominatori da aggiornare:** luoghi 59, passi di missione 158.
- **Denominatori «fissi» nel codice** (12 città, 7 dungeon): stanno in `cronista.py:39-41`, non alle righe citate dallo studio. Conviene che il Codex li legga dall'API invece di ricopiarli nel JavaScript.

### P35. Avvisi dal vivo

- **«Veleno che dura da N turni»:** `vivo.json` non contiene lo stato dei membri (`live_state.cpp:128-130`: n, nome, posizione, liv, pf, pfmax, esp). Serve l'arricchimento di L5.
- **«Torcia in esaurimento»:** la terna [obj, qual, qta] non dice se una torcia è accesa (`frame_n == 1`, `actor.lua:2017`) né se è impugnata. Una pila di cinque torce spente e una torcia accesa con `qty` 5 sono indistinguibili.
- **«Ultimo salvataggio 45 minuti fa» è già T0.** Il cronista può leggere il mtime dei salvataggi nella cartella dei salvataggi di ScummVM, senza toccare il motore.

### P36. Traguardi resi possibili

- **Le voci `altro` sono sei, non cinque.** Il catalogo rigenerato ha aggiunto il passo `runa_giustizia/chiave_resa` («Hai restituito a Pridgarm la chiave della cella»). La regola è nel listato: `GIVE` della chiave 64/11 dal membro che la porta al PNG corrente (Pridgarm, 61), `CLEARF` del bit 2 di Pridgarm, `ADDKARMA 7` (`src/A061_Pridgarm.u6s:26-29`). Si riconosce **già in T0**: il bit 2 del PNG 61 passa da 1 a 0 e nello stesso campione il karma sale di 7 (o è già a 99), senza `caricato`.
- **`cremazione`.** La regola non va «fissata», è già nel listato: dialogo con Glen (PNG 146, `src/B047_Glen.u6s:2`) con tre operazioni (`119-121`): `DELETE` di 15 monete (obj 88) dall'Avatar, `DELETE` del cadavere (obj 339) e `NEW` dell'urna (obj 170) al membro che portava il corpo.
- **`torta/shubin`.** Serve l'evento `karma` +5 con `png` 153 **e** la quantità effettiva dello scambio maggiore di 0 (P5 punto 1). Il karma sale anche se l'uovo non era nello zaino dell'Avatar.
- **`mago_di_oz/consegna`.** La regola è corretta: `DELETE` 151/75 da chi lo porta, `NEW` di gemme all'Avatar (`src/A005_Lord_British.u6s:270-271`).
- **`pellegrino`.** Non serve la telemetria: il cronista può già ricordare le accensioni 0→1 del bit 0 dei PNG 192-199. All'ottava meditazione il bit dell'altare resta acceso mentre gli altri si spengono (`B093_Honesty.u6s:85-99`), quindi il campione lo vede. Serve una memoria a parte, perché ora `conosciuti` esclude gli altari (`cronista.py:455`).
  - Se si usa la telemetria, l'evento `karma` va emesso anche quando il karma è già 99. `add_karma` satura (`player.cpp:240-242`), e altrimenti il delta sarebbe 0 e l'evento andrebbe perso.
- **`menu_dei_bari`.** La condizione è una sequenza: «humbug» dopo tre «spam» (`A004_Iolo.u6s:108-120`), quindi va scritta come regola di sequenza sugli eventi `parola`.
- **Le voci `altro` oggi si possono già spuntare a mano** (tabella `spunte`, `api.php:48-50`, azione `spunte` a `252-270`). Il riconoscimento automatico deve convivere con le spunte, senza doppioni.
- **Traguardi nuovi:**
  - *Colpo da maestro* (30 danni) è banale con la spada di vetro: vanno esclusi i colpi da 255;
  - *Tutti gli ottanta* obbliga a lanciare *Armageddon*, che uccide tutti tranne l'Avatar, Lord British e chi lancia (`magic/circle_08/armageddon.lua:10-11`): meglio 79 più *Armageddon* facoltativo e segreto;
  - *Il sogno del cartografo* non ha il denominatore dei «chunk percorribili», che va precalcolato dalle tessere della mappa con uno strumento come `genera_dati.py`; senza, non è misurabile.

---

## 4. Parti da scartare (5)

Nessuna proposta va scartata per intero. Vanno scartate queste parti:

1. **P20: la regola T0 di D1 come è formulata** (PF pieni e orologio avanzato). La sostituisce `morti_sessione`.
2. **Catalogo T4 e campo `tu` come linea del tempo o turni della partita.** `move_counter` non è salvato (P15). Si tiene al più come «passi e soste dall'ultimo caricamento».
3. **Tetto dei segmenti «come `live_state`»** (P1, punto 1): quel meccanismo non esiste.
4. **Traguardo *Colpo da maestro* (30 danni) come è scritto.** Si sostituisce con la versione senza i colpi da 255.
5. **Traguardo *Il sogno del cartografo* senza denominatore.** Resta solo se si precalcola l'insieme dei chunk percorribili.

---

## 5. Lacune importanti

**L1. Identità della partita.** È la base della richiesta «più partite, cumulativa», e lo studio la dà per scontata.

- Oggi `scegli_partita()` apre una partita nuova solo in due casi: il nome dell'Avatar non è mai stato visto, oppure la data torna a quella iniziale `7-04-0161`, prima delle 08:10, con la partita già avanti di oltre un'ora (`nuovo_inizio()`, `cronista.py:99-102`; `185-195`). Il cronista stesso lo dichiara come limite (`12-15`).
- Due partite con lo stesso nome si fondono. Lo stesso accade con due slot dello stesso Avatar a punti diversi, che la proposta P8 leggerebbe come «rami».

**Proposta:** una gestione esplicita dal sito («nuova partita», «unisci», «dividi da qui»), più un'impronta registrata dal cronista (nome, primo `gm`, primo reale). Con la telemetria, la riga di testata di P1 porta il nome.

**L2. Compagni lontani: risolta.** Nella versione delle 15:13 il cronista non ha più la regola «fuori vista» (`cronista.py:358-360`).

**L3. «PNG conosciuti» gonfiato: risolta** dopo lo studio (`cronista.py:453-465`). Resta solo da usare lo stesso filtro nel Codex (P30).

**L4. `g_morte`, `g_morte_5` e «Cadute» ancora irraggiungibili.** Il cronista è pronto (`cronista.py:421-431`), il motore no. **Aggancio minimo, senza toccare il Lua:**

- l'effetto sonoro `SFX_AVATAR_DEATH` (34: `init.lua:41`, `sound/sfx.h:68`) si suona in un solo punto di tutti gli script, `actor_avatar_death` (`actor.lua:3727`);
- passa da `nscript_play_sfx` (`script/script.cpp:3839-3850`), che lo inoltra sempre al gestore dei suoni;
- basta quindi incrementare lì un contatore quando `sfx_id == NUVIE_SFX_AVATAR_DEATH`, e scriverlo in `live_state.cpp` come `morti_sessione`. L'incremento va messo prima della chiamata al gestore dei suoni, perché conti anche con l'audio spento.

Un caso limite va segnalato. Il contatore conta dall'avvio del motore, e il cronista confronta con il `prec` salvato nella memoria di ciascuna partita (`carica_memoria()`, `cronista.py:158`). Se si passa da un Avatar a un altro e si torna al primo entro 120 s, la sessione del primo risulta ancora aperta (`159-166`) e le morti del secondo verrebbero attribuite al primo. **Rimedio:** trattare il cambio di partita come `nuova_sessione`.

**L5. `vivo.json` non ha lo stato dei membri.** Andrebbe aggiunto un campo `stato` per membro: avvelenato, addormentato, paralizzato, protetto, invisibile, ammaliato. Sono i flag di `Actor` (`set_poisoned` a `actor.cpp:297`; `is_alive` a `actor.h:324`). Vanno aggiunti anche `libro` (P28) e il segno «acceso» delle fonti di luce.

Senza questi campi mancano gli avvisi (P35), la «scheda della compagnia dal vivo» già proposta all'utente e V7 in T0.

**L6. Contatore dei turni non persistente.** Vedi P15. Tocca il formato (`tu`), T4, le battaglie e i `secondi_attivi` (§3.7.3 dello studio).

**L7. Base delle stime al primo campione: risolta** per le statistiche esistenti (`cronista.py:353-357`, `399-420`). Le stime nuove devono usare lo stesso `caricato` (P19).

**L8. Fonti di karma incomplete.** Manca *Borseggio* (−5, `magic/circle_05/pickpocket.lua:20`). Il punto unico lato Lua è `init.lua:238-250`: è lì che va aggiunto un parametro `causa`, anziché agganciare `set_karma`, che non la conosce.

**L9. Nomi coerenti con il gioco.** La pagina vuole «un'estetica profondamente ispirata al gioco», ma usa sigle che il gioco non usa.

- Il gioco dice «Salute», «Magia» e «Liv/Esp». La scheda della compagnia dovrebbe usare queste parole, non «PF» e «PM».
- Creature: «paesano» (379), non «popolano»; «musicista» (386), non «musico»; «agricoltore» (385) e «contadino» (384) sono due voci diverse; 365 è «rampicante groviglio» come 366, non «fiore» (`nomi_oggetti.json`).
- Incantesimi come in `incantesimi.json`: «Grande luce», «Nega magia», «Ferma tempo», «Aiuto».

**L10. Idee di telemetria mancate, a costo quasi zero**:

- **direzione del vento** (OBJLIST 0x1bfa, `save/obj_list.h:41`): per le statistiche di navigazione, per esempio «miglia col vento in poppa»;
- **modalità solitaria** (0x1c6a, `obj_list.h:49`): basta aggiungere il campo a `vivo.json`.

**L11. Transizioni già visibili in T0.** Lo studio rimanda alla telemetria anche ciò che il cronista può vedere oggi dal confronto fra due campioni: `chiave_resa` (bit 2 del PNG 61 da 1 a 0 con karma +7, P36) e `pellegrino` (accensioni dei bit 192-199). Per queste voci T0 va prima di T1.

---

## 6. Correzioni minori a citazioni e testo

- **`gioca.sh`**: la variabile `U6_LIVE_STATE` è esportata alla riga **10**, non alla 7; il cronista viene fermato con `kill` alla riga **15**, non alla 13. Anche la prima stesura di questa critica sbagliava la seconda (diceva 12).
- **`cronista.py`**: le righe citate dallo studio (32-34, 38-40, 265, 279-280, 293, 495-499) non valgono più. Quelle della versione delle 15:13: città e dungeon `39-41`; ramo dei PF a 0 `432-442`; uscita dalla compagnia `396-397`; segnali `630-648`.
- `app.js`: `estensione()` è alla riga **51**.
- `save/obj_list.h`: `OBJLIST_OFFSET_U6_COMBAT_MODE` è alla riga **48**, non alla 43.
- `live_state.h:30-38` *descrive* le chiavi italiane, non le «richiede».
- `obj_manager.cpp:755-757` non «mette nel libro»: è la regola di `can_store_obj` (P28).
- **V10.** L'esperienza **perduta** è `esp − ⌊esp × karma / 100⌋`. `esp × karma / 100` è quella che **resta** (`actor.lua:3704`).
- **Tabella dell'esperienza.** I valori distinti sono 27 e quelli univoci 17 (§1.2).
- **§0 e §1.3 dello studio.** D1 va scritto come «certo dal codice» (§1.1 di questa critica).
- **K3.** `Player::add_karma`/`subtract_karma` servono solo al dialogo; il Lua passa da `init.lua:238-250` → `player_set_karma` (`script.cpp:2639-2643`).
- **Armageddon** risparmia anche chi lo lancia, non solo l'Avatar e Lord British (`armageddon.lua:10`).

---

## 7. Verifiche in gioco da aggiungere al §8 dello studio

| # | Dubbio | Come verificarlo |
|---|---|---|
| R18 | Il contatore di L4 scatta una volta per morte, anche con l'audio spento | Morire due volte, una con gli effetti sonori disattivati, e leggere `morti_sessione` |
