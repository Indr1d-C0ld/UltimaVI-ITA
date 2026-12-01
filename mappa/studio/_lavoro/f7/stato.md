# F7, ricerca «lo stato del mondo»: di che cosa è fatta una partita, e che cosa diventa in un mondo condiviso

Abbreviazioni, come nei progetti F5 e F6:
- `N:` = `scummvm-it/engines/ultima/nuvie/`;
- `L:` = `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/`;
- `W:` = `mappa/web/`;
- `f6/` = `mappa/studio/_lavoro/f6/`.

Le righe citate sono quelle del 15/10/2026. Fonti web: nessuna. Tutto ciò che segue è letto nel progetto o misurato sulle copie. Dove deduco, lo scrivo («deduco», «da provare»).

**La premessa.** L'utente ha chiesto soltanto «magari il multiplayer su ambientazione originale ma persistente» (23/09/2026). Non è deciso chi gioca, quanti, dove, né se insieme dal vivo o a turni. Non è deciso nemmeno il motore: la F6.8 dà per scontato ScummVM (`mappa/studio/PROGETTO_F6.md:1703`), ma è una decisione da prendere. Questa ricerca guarda lo **stato**: che cosa c'è in una partita, di chi è, dove si scontra. Le forme di gioco e il motore li studiano altre ricerche. Qui ne dico solo le conseguenze sullo stato.

---

## 0. In breve

1. **Una partita di Ultima VI è un'unica cartella, `SAVEGAME`**: 70 file, circa 360 KB. `OBJLIST` (7283 byte) tiene i 256 attori, la compagnia e una «coda» con ora, karma, vento, timer, pietre lunari e lingua gargoyle. I 69 `OBJBLKxx` tengono tutti gli oggetti del mondo: **16 838** nel salvataggio del pacchetto, compresi gli inventari degli attori e 943 uova (§1.1).
2. **ScummVM salva gli stessi pezzi** in un file solo, con lo stesso formato degli oggetti, ma inventari e uova a parte (§1.2). Uno stato del mondo si può quindi leggere, confrontare e comporre **fuori dal gioco**.
3. **Il mondo e il giocatore stanno mescolati negli stessi array.** Una casella di `OBJLIST` è del giocatore se l'attore è nella compagnia, del mondo se è un PNG. Un oggetto è del giocatore se sta in un inventario della compagnia, del mondo se sta per terra o addosso a un PNG. I flag di dialogo mescolano i due **nello stesso byte** (§2).
4. **Serve una terza categoria, la «trama»:** rune, pietre lunari, Sfera delle Lune, Codex, lenti, Cubo, campi di forza dei santuari, il byte della missione a 0x1bf1. Sono oggetti e bit del mondo, ma la storia li vuole **uno solo per eroe**. Il finale fa sparire il Codex e chiude il gioco (`N:usecode/u6_usecode.cpp:947-962`).
5. **Gli oggetti non hanno un'identità.** Gli 8 byte di un oggetto sono tutti usati: tipo, fotogramma, posizione, quantità, qualità, stato. Fondere due copie del mondo vuol dire confrontare insiemi di oggetti, non righe con un numero (§3.9). Misurato: in otto ore e mezza di gioco della campagna cambiano solo 4-6 blocchi su 69 (§1.4).
6. **Il tempo è un problema di fedeltà.** Ora, lune, portali lunari, agende dei PNG, uova e riposo dipendono da un orologio solo. Un orologio comune a tutti impedisce di riposare saltando le ore (§3.5).
7. **I bit di dialogo si esauriscono solo su pochi personaggi.** In tutto ne sono usati 347 su 2048: 198 attori, 118 col solo bit 0. Solo Anya, Ariana, Dr Cat, Homer e Mole hanno un bit libero e basta. Ma lo stato «per giocatore» non deve stare lì comunque (§3.7).
8. **Le politiche possibili sono quattro** (§4). La mia proposta è una strada a gradini. Prima un **mondo per ciascuno, con l'eco degli altri**: costa poco, è fedele al 100% e vale anche nell'originale. Poi un **mondo comune con la trama per giocatore**, composto e separato fuori dal gioco a ogni sessione, spostando nel comune una classe di stato alla volta.
9. Le scelte vere per l'utente sono otto, nel §6: dalla politica generale all'orologio, dai PNG uccisi ai compagni, dalle scorte finite al ripristino.

---

## 1. L'anatomia del salvataggio

### 1.1 originale: la cartella `SAVEGAME`

**Settanta file**: `OBJLIST` e 69 blocchi di oggetti. Ci sono 64 blocchi di 128×128 caselle per la superficie (`OBJBLKAA`-`OBJBLKHH`) e 5 per i sotterranei (`OBJBLKAI`-`OBJBLKEI`). Non c'è altro: niente intestazione, niente data reale, niente nome della partita. Durante il gioco l'originale tiene i blocchi cambiati in file `.TMP`. Al salvataggio li sostituisce ai veri, e uscendo senza salvare li cancella (`mappa/studio/PROGETTO_F6.md:855`). Quindi `SAVEGAME` è sempre l'ultimo salvataggio, e **si può leggere o riscrivere solo a gioco chiuso**.

**`OBJLIST`, 7283 byte (0x1c73).** Gran parte è fatta di array da 256 voci, una per attore. Le distanze vengono da `N:save/obj_list.h:28-55`, `N:actors/actor_manager.cpp:95-335` (lettura) e `337-510`

| Dove | Che cosa | Per attore |
|---|---|---|
| 0x000 | bit dell'oggetto-attore: 0x02 invisibile, 0x04 ammaliato, 0x40 maledetto, 0x20 temporaneo | 1 byte |
| 0x100 | posizione x, y, z (10+10+4 bit) | 3 byte |
| 0x400 | oggetto corrente e fotogramma: un compagno caduto diventa il corpo 339; a bordo l'Avatar diventa il veicolo | 2 byte |
| 0x600 | array di 2 byte per attore. Nelle copie cambia solo per gli attori temporanei 224-232. **Significato non identificato** in questa ricerca | 2 byte |
| 0x800 | stato: 0x80 in compagnia, 0x10 morto, 0x60 allineamento, 0x08 avvelenato, 0x04 addormentato, 0x02 paralizzato, 0x01 protetto (`N:actors/actor.h:75-83`) | 1 byte |
| 0x900, 0xa00, 0xb00 | forza, destrezza, intelligenza | 1 byte |
| 0xc00 | esperienza | 2 byte |
| 0xe00 | punti ferita | 1 byte |
| 0xf00 | i nomi della compagnia: 16 nomi da 14 byte | — |
| 0xfe0, 0xff0 | l'elenco della compagnia (16 numeri) e quanti sono (al più 8) | — |
| 0xff1 | livello | 1 byte |
| 0x10f1 | l'indice della voce d'agenda in vigore. Lo legge solo l'originale: Nuvie la ricava dall'ora (`traduzione/bug_originali.md:135`) | 1 byte |
| 0x11f1 | il lavoro del momento (worktype) | 1 byte |
| 0x12f1, 0x13f1 | modo di combattimento, punti magia | 1 byte |
| 0x14f1 | mosse | 1 byte |
| 0x15f1 | oggetto «di base» (il corpo, anche a cavallo) | 2 byte |
| **0x17f1** | **i flag di dialogo**: 8 bit per attore; il bit 0 è «conosciuto» | 1 byte |
| 0x18f1, 0x19f1 | array che l'originale rifà salvando; 0x19f1 sono i flag di movimento per Nuvie | 1 byte |
| 0x1af1 | array non letto da Nuvie per Ultima VI; significato non identificato | 1 byte |

**La coda, 0x1bf1-0x1c72**, è dello stato «generale» della partita:

| Dove | Che cosa | Fonte |
|---|---|---|
| 0x1bf1 | il byte della missione: va a 1 con la Singolarità, la «sacra missione» | `N:save/obj_list.h:36`; `W:dati/catalogo.json`, passo `sacra_missione/mantra` |
| 0x1bf2 | contatore del riposo | `obj_list.h:37` |
| 0x1bf3 | minuto, ora, giorno, mese, anno (2 byte) | `obj_list.h:38` |
| 0x1bf9 | karma | `obj_list.h:39` |
| 0x1bfa | direzione del vento (0-7, 0xff calma) | `obj_list.h:41` |
| 0x1c13 | l'oggetto che «svanisce» (Lua) | `L:init.lua:57`, `493-503` |
| 0x1c17 | alcol | `obj_list.h:44` |
| 0x1c1b | **le 8 pietre lunari**: x, y, z di 2 byte ciascuna. Dove sta una pietra si apre il portale della sua fase | `obj_list.h:45`; `L:init.lua:507-516` |
| 0x1c4b | timer del barile di polvere | `L:init.lua:59` |
| 0x1c4f / 0x1c5f | lingua gargoyle (originale / Nuvie) | `obj_list.h:46-50` |
| 0x1c69, 0x1c6a, 0x1c6c | modo combattimento, modalità solitaria, barra dei comandi | `obj_list.h:52-54` |
| 0x1c71, 0x1c72 | sesso e ritratto dell'Avatar | `obj_list.h:55`; `N:portraits/portrait_u6.cpp:80` |

**I blocchi `OBJBLKxx`.** Due byte con il numero di oggetti, poi 8 byte per oggetto (`N:core/obj_manager.cpp:1496-1534`, `loadObj`; `280-330`, `save_obj`):
- lo stato (0x18 dice dove sta: 0 sulla mappa, 0x08 in un contenitore, 0x10 nell'inventario, 0x18 impugnato o indossato; 0x01 «si può prendere senza rubare», 0x20 temporaneo, 0x40 uovo attivo o rotto o maledetto: `N:core/obj.h:36-56`);
- x, y, z in 10+10+4 bit. Nell'inventario x è il numero dell'attore. In un contenitore x è l'ordine del contenitore nello stesso blocco;
- tipo e fotogramma in 10+6 bit;
- quantità e qualità (per gli impilabili la qualità è il byte alto della quantità).

L'inventario di un attore sta nel blocco della casella dove si trova l'attore, prima degli oggetti sulla mappa di quella casella (`banco.py:42-48`). **Le uova** (oggetto 335) sono oggetti come gli altri, con dentro le creature che fanno nascere.

**Misurato sul salvataggio del pacchetto** (copia di `ul6/SAVEGAME`, `anatomia.py`):
- 16 838 oggetti: 15 071 sulla mappa, 1 638 dentro contenitori, 129 negli inventari;
- 943 uova;
- 34 attori con un inventario, di cui 4 nella compagnia (43 oggetti fra loro e il contenuto delle borse);
- nessun flag di dialogo acceso; karma 81.

### 1.2 ScummVM (Nuvie): un file per salvataggio

`SaveGame::save` (`N:save/save_game.cpp:430-469`) scrive in fila:
1. versione e gioco (4 byte);
2. **tutti gli inventari** degli attori (`save_inventories`, `N:core/obj_manager.cpp:254-278`);
3. **tutte le uova** (`save_eggs`, `:230-252`);
4. i 64 blocchi della superficie e i 5 dei sotterranei, senza le uova (`save_super_chunk`, `:193-228`);
5. `OBJLIST` intero (4 byte di lunghezza, poi i byte);
6. in coda l'intestazione di ScummVM: descrizione, data reale, tempo di gioco, miniatura (`N:files/nuvie_io_file.cpp:183-200`, `appendExtendedSave`).

Gli oggetti hanno gli stessi 8 byte dell'originale (`save_obj`). **Letto su una copia** dell'unico salvataggio di sistema (`~/.local/share/scummvm/saves/ultima6.000`, un autosalvataggio del 24/09 a inizio partita): 283 oggetti negli inventari, 1 978 nelle uova (con le creature dentro), 14 718 nei blocchi, `OBJLIST` di 7283 byte.

**In memoria** lo stato è sparso fra le classi:
- `ObjManager`: gli alberi degli oggetti per blocco, gli inventari, gli oggetti temporanei;
- `ActorManager`: i 256 attori;
- `Party` e `Player`: la compagnia, karma, alcol, lingua, missione;
- `GameClock`: ora e timer;
- `Weather`, `Portrait`, `CommandBar`;
- il Lua: pietre lunari, barile, oggetto che svanisce.

Tutti si caricano da `OBJLIST` (`load_objlist`, `N:save/save_game.cpp:290-353`). **C'è un solo `Player`** per gioco (`N:core/game.h:93`) e una sola compagnia, con 16 posti (`N:core/party.h:61`), di cui il gioco ne usa 8.

**Che cosa non si salva e si rifà.** Questi pezzi una fusione deve ignorarli, o rifarli:
- le agende dei PNG: Nuvie le rimette in moto al caricamento (`updateSchedules`; l'originale legge invece 0x10f1);
- gli attori temporanei: dal 203 in su in Nuvie, dal 224 nell'originale (`N:actors/actor_manager.cpp:104-108`);
- gli oggetti temporanei, che si puliscono quando ci si allontana (`temp_obj_list_clean_area`, `N:core/obj_manager.cpp:1633-1660`);
- le uova che si schiudono dove si riprende (`N:save/save_game.cpp:342`).

A ogni caricamento Nuvie cambia anche alcune cose, e questo la F6.8 l'ha misurato:
- tutti gli oggetti degli inventari prendono il bit 0x01 (`N:actors/u6_actor.cpp:118`, `1624`);
- le uova prendono «invisibile»;
- due cavalli prendono il numero dell'attore nella qualità;
- gli attori fuori dal mondo vanno in posizione 0 (`mappa/studio/PROGETTO_F6.md:849`).

### 1.3 Fuori dal salvataggio

- **I file del gioco, fissi.** Sono la mappa (`MAP`), le agende, i dialoghi (`CONVERSE.A/B`, con i 71 listati della mod), i libri (`BOOK.DAT`). C'è anche **il mondo di partenza, compresso**: `LZOBJBLK` (43 974 byte) e `LZDNGBLK` (39 620), da cui Nuvie crea la partita nuova (`N:save/save_game.cpp:97-154`). Sono uguali per tutti e in sola lettura. Ed è la fonte naturale di ogni ripristino (§4.4). Restano file di Origin: mai in un repository né in una pagina pubblica.
- **Lo stato nostro, del giocatore.** Il file `preferenze` delle comodità e l'`interruttore` del registro (`mappa/studio/TELEMETRIA.md`, §1), la coda della telemetria, `vivo.json`, `privato/diario_gioco.txt`, `privato/canto_bivacco.txt`. Nel sito: `cronaca.sqlite` (partite, sessioni, rami, traguardi, statistiche), `privato/salvataggi/` (l'archivio dei salvataggi), `appunti.sqlite` (l'unico file che scrive Apache). Oggi sono tutti di **un** giocatore. L'identità della partita sta nell'impronta del cronista (`mappa/studio/PROGETTO_F5.md:276`): nella F7 diventa l'identità del giocatore più quella della sua partita.

### 1.4 Quanto cambia il mondo giocando (misurato)

Script: `anatomia.py`, funzioni `diff()` e `chiavi()`.

| | dal pacchetto al punto 1 (partita nuova, 1 h 16 min di gioco) | dal punto 1 al punto 4 (7 h 26 min) |
|---|---|---|
| blocchi cambiati | 4 su 69 (`BC`, `CC`, `BD`, `CD`) | 6 su 69 (`CC`, `DC`, `BD`, `CD`, `DD`, `AI`) |
| oggetti | 16 838 → 16 838; 48 tolti e 48 messi | 16 838 → 16 864; 31 tolti e 57 messi |
| che cosa | la compagnia prende il libro, i reagenti, le provviste, la chiave | porte aperte (fotogramma cambiato), ponte levatoio calato, leva, sangue e corpi, la cotta comprata |
| flag di dialogo | 1 byte (Lord British: bit 0 e 7) | 3 byte (Max e Daver: bit 0; Finn: bit 7) |
| attori | posizioni di 37 attori, lavoro di 80 | posizioni di più di 40, lavoro di 59; tutti i dati dei temporanei 224-232 (i ratti) |
| coda | ora, karma (81 → 75: la partita nuova), vento, timer, combattimento, ritratto | ora, vento, timer, alcol |

Due lezioni.
- **Il mondo cambia poco e in pochi posti.** Gli oggetti toccati sono qualche decina su 16 838, in blocchi vicini a dove si gioca. Una fusione fra copie è quindi piccola nei casi normali.
- **Ma una porta aperta è «un oggetto tolto e uno messo»**, perché cambia il fotogramma. Lo stesso vale per una leva o per una pila di monete che cala. Senza identità degli oggetti, ogni fusione deve riconoscere questi casi (§3.9).

---

## 2. Di chi è lo stato: la colonna allargata a tutto

La F6 ha introdotto la colonna «di chi è lo stato», solo per i bit nuovi (`mappa/studio/PROGETTO_F6.md:138-176`). Ha segnato `stato_di` nelle 33 reazioni, tutte del giocatore (`W:dati/reazioni.json`; R31 con una nota) e nei 25 passi delle missioni nuove (20 del giocatore, 5 del mondo: `W:dati/catalogo.json`). I 159 passi delle 30 missioni originali **non hanno il campo**. Qui la allargo a tutto il salvataggio. Le categorie sono quattro:

- **mondo**: uguale per tutti. Com'è Britannia: porte, oggetti a terra, PNG vivi o morti, il Fabbricante che lavora;
- **giocatore**: di chi gioca. Ciò che ha, ciò che è, ciò che ha fatto o sentito: karma, esperienza, inventario, compagnia, conversazioni;
- **trama**: oggetti e bit del mondo che la storia vuole **uno per eroe**. Se fossero del mondo, il primo che arriva chiuderebbe la storia per tutti;
- **derivato**: si ricalcola da altro, quindi non va fuso. Agende dall'ora; gli array 0x18f1 e 0x19f1, che l'originale rifà.

### 2.1 I pezzi di `OBJLIST`

| Pezzo | Di chi | Perché, e il caso dubbio |
|---|---|---|
| Array degli attori (0x000-0x15f1), **voci dei membri della compagnia** | giocatore | i PF, l'esperienza e la posizione di Dupre sono quelli della compagnia di chi gioca |
| Gli stessi array, **voci dei PNG** | mondo | un PNG ferito, morto, diventato ostile (allineamento) è così per tutti, se il mondo è comune |
| Posizione e lavoro dei PNG (0x100, 0x11f1, 0x10f1) | derivato, dall'agenda e dall'ora | se ogni giocatore ha la sua ora, ognuno vede i PNG dove li mette la sua ora (§3.5) |
| Attori temporanei (224-255 nell'originale, 203 in su in Nuvie) | derivato | nascono dalle uova e spariscono; un mostro inseguito da uno non esiste per un altro |
| Nomi, elenco e numero della compagnia (0xf00-0xff0) | giocatore | |
| Flag di dialogo (0x17f1) | **per bit**: mondo, giocatore o trama | §2.3; lo stesso byte mescola le categorie |
| 0x18f1, 0x19f1, 0x1af1 | derivato (l'originale li rifà) | da provare per 0x1af1 |
| 0x1bf1 missione | trama | è «hai fatto la sacra missione» |
| 0x1bf2 riposo, 0x1c17 alcol, 0x1c4f/0x1c5f lingua, 0x1c69-0x1c72 modi, barra, sesso, ritratto | giocatore | |
| 0x1bf3 ora | **da decidere** (§3.5) | un orologio solo muove lune, portali, agende e uova per tutti |
| 0x1bf9 karma | giocatore | |
| 0x1bfa vento | mondo, o derivato | il vento conta solo in nave; può essere di ciascuno senza danni (deduco) |
| 0x1c03 timer | giocatore, salvo il 14 (Ferma tempo) e il 15 (eclissi) | Ferma tempo e l'eclissi agiscono sul mondo: per tutti vorrebbe dire fermare gli altri |
| 0x1c1b pietre lunari | **trama** (e mondo per i portali) | dove sta una pietra si apre un portale lunare, per chiunque (§3.1) |
| 0x1c4b barile, 0x1c13 oggetto che svanisce | mondo, effimero | |

### 2.2 Gli oggetti dei blocchi

| Classe | Di chi | Esempi (dal pacchetto, `anatomia.py`) |
|---|---|---|
| Inventari dei membri della compagnia, con le borse | giocatore | la Sfera delle Lune parte **nell'inventario dell'Avatar** (blocco `CC`, attore 1) |
| Inventari dei PNG | mondo | le chiavi dei PNG; i 16 atti navali dei quattro cantieri: Arty, Peer, Trebor e Fentrissa, 4 a testa |
| Oggetti a terra e nei contenitori del mondo (forzieri, scaffali, corpi) | mondo | il libro di magia della stanza dell'Avatar, a (300, 367, 0) |
| Porte, leve, ponti levatoi, saracinesche (il fotogramma) | mondo | le porte del castello aperte nella prima puntata |
| Oggetti unici della storia | **trama** | il Codex (923, 851, 0; qualità 128); il Cubo del Vortice (147, 57, 4); la lente gargoyle rotta (124, 194, 5); i 9 pezzi di mappa; il vocabolario gargoyle (inventario dell'attore 183); i progetti della mongolfiera; le 8 rune (quella dell'Onestà dentro il corpo di Beyvin) |
| Campi di forza dei santuari (oggetto 51, 8 copie) | **trama** | si dissolvono con la runa e il mantra; la stessa mossa toglie l'uovo dei gargoyle (`use_rune`, `N:usecode/u6_usecode.cpp:837-890`) |
| Pietre lunari (oggetto 73, 8 copie, sugli altari) | **trama** | la loro posizione sta anche nella coda (0x1c1b) |
| Uova (943) | mondo | si riarmano da sole quando la compagnia è lontana 20 caselle o su un altro livello. Si schiudono con la probabilità scritta nella quantità (`N:core/egg_manager.cpp:120-157`, la riga 127 per il riarmo, la 174 per la probabilità); il serpente d'argento una volta sola (`:180`) |
| Oggetti temporanei (0x20: sangue, portali rossi della Sfera) | derivato, effimero | 2 nel pacchetto |
| Navi (oggetto 412, 36 tessere sulla mappa) | mondo, ma limitato | §3.8 |

### 2.3 I flag di dialogo, bit per bit

**Una regola semplice copre quasi tutto.** La propongo per tutti i 159 passi originali e la verifico sui casi difficili.

- **Bit 0, «conosciuto»** (118 personaggi su 198 usano solo questo): **giocatore**. Il PNG ti ha detto il suo nome.
- **Bit «ti ho detto», «mi hai chiesto», «ti ho dato»** (missioni, reazioni, karma una tantum): **giocatore**. Esempi:
  - Lord British 7, l'udienza;
  - Ariana 7, la richiesta della runa;
  - Ephemerides 7, la lente consegnata;
  - le tappe di Glen e Mole (146 e 178, bit 2-7);
  - il bit 0 dei santuari 192-199: «hai meditato», con +10 di karma una volta (`src/converse/B093_Honesty.u6s:85-88`);
  - il bit 0 delle tre statue 189-191 (Controllo, Passione, Diligenza).
- **Bit che cambiano il mondo che gli altri vedono**: **mondo**. Sono pochi, e quasi tutti nuovi della F6:
  - Matt ha sentito la musica (14/1);
  - Artegal ha mandato il messaggio (123/1);
  - Lazeena sa (19/1);
  - il Fabbricante lavora (172/1), e lo leggono il Guaritore, l'Armaiolo e il Cuoco;
  - de Hugh ha rinunciato (157/1).
  Fra gli originali **deduco** almeno questi due: il fantasma di Quenton in pace (91/5) e Michael affrontato (90/5). Le reazioni R18-R23 li leggono come fatti del mondo (`mappa/studio/PROGETTO_F6.md:186`).
- **Bit di trama**: la Singolarità (200, bit 0 e 2), il byte 0x1bf1. Sono «hai compiuto la storia». Li tratto come la trama degli oggetti.

**I casi in cui la regola non basta: lo stesso bit fa due cose.**
- **Fabbricante 172/1**: accende il «lavora» (mondo) e, nello stesso `IF`, dà +5 di karma (giocatore) (`mod/converse/B073_Goodscrafter.u6s:166-167`). Se il bit è del mondo, il secondo giocatore trova il Fabbricante già al lavoro. Non può fare la missione e non prende il karma. È corretto per il mondo, ma gli toglie una missione.
- **Lazeena 19/1**: «sa che Artegal vive» (mondo) e il karma dato (giocatore), già segnato così (`W:dati/catalogo.json`, passo `colomba_di_cove/sollievo`, `stato_nota`).
- **Aganar R31**: la reazione è del giocatore, ma ciò che dice tocca il mondo (`W:dati/reazioni.json`, `stato_nota`).
- **Ariana 6** (la runa data) e **Pridgarm 2** (la chiave): il bit segue un **oggetto** di trama o del mondo. Il bit e l'oggetto devono avere la stessa proprietà, altrimenti si ha la runa senza il bit o il bit senza la runa.

**Proposta di dati (S).** Il campo `stato_di` nei 159 passi originali, con `stato_nota` dove il bit è misto. La tabella sopra fa da regola. E una tabella unica `proprieta_bit.json`, con (personaggio, bit) → categoria, generata dai listati come fa `bit.py` e corretta a mano dove serve. Serve sia alla composizione del byte (§4.3) sia al controllo dei bit liberi.

---

## 3. I conflitti

### 3.1 Gli oggetti unici e la trama che è una sola

- **Le 8 rune.** Una per mondo (§2.2). In un mondo comune, chi prende la Runa dell'Onestà dal corpo di Beyvin la toglie a tutti. Le rune della Compassione e dell'Onore si restituiscono anche (F6.1).
- **Le 8 pietre lunari.** La loro posizione decide i portali lunari (0x1c1b; `L:init.lua:507-516`). Chi ne raccoglie una chiude un portale **per tutti**; chi la seppellisce altrove ne apre uno nuovo per tutti. E il finale ne chiede tutte e otto nel Cubo (`N:usecode/u6_usecode.cpp:938-944`).
- **La Sfera delle Lune**: una sola, e parte nell'inventario dell'Avatar. Due Avatar vogliono due Sfere.
- **Il Codex, le due lenti, il Cubo.** Il finale vuole il Codex vicino, le lenti in due caselle precise e le otto pietre nel Cubo. Poi **toglie il Codex dalla mappa**, fa vedere il finale e chiude il gioco (`N:usecode/u6_usecode.cpp:922-962`, `game->quit()` a `:962`). In un mondo unico il primo che finisce chiude la storia per tutti.
- **I santuari.** Il campo di forza si toglie una volta (§2.2). Chi arriva dopo trova il santuario già libero e non può usare la sua runa: salta un pezzo della storia.
- **I pezzi di mappa, i progetti della mongolfiera, il vocabolario, l'amuleto di sottomissione, la lente rotta**: lo stesso, su scala più piccola.

### 3.2 La fine, i gargoyle, il tono

La storia di Ultima VI è quella di **un** Avatar che capisce i gargoyle. Il byte della missione (0x1bf1) e i bit della Singolarità dicono «l'hai capito tu». Se fossero del mondo, il secondo giocatore entrerebbe in una Britannia che ha già fatto la pace. In più il gioco non ha un «dopo la fine»: chiude (§3.1). Ogni mondo comune deve quindi tenere la trama **per giocatore**, oppure inventare un epilogo che Origin non ha scritto. Ma la F6 ha la regola «un mondo inventato no» (`mappa/studio/PROGETTO_F6.md`, §2.2, regola 18).

### 3.3 I PNG uccisi

Un PNG ucciso resta morto. Il suo dialogo, la sua bottega e le missioni che dà spariscono. Nel mondo comune un solo giocatore può togliere a tutti un mercante, un maestro, un tassello della trama (Lord British, Nystul, Ariana). Il karma punisce l'assassino, ma il danno resta agli altri. È il caso più delicato per lo spirito del gioco: le scelte morali di Ultima VI sono di chi le fa, non di chi le subisce.

### 3.4 I compagni

Dupre, Shamino e Iolo sono gli attori 2, 3 e 4. C'è una sola copia di ciascuno, e così di tutti i PNG che si uniscono alla compagnia (Sherry, Gwenno, Beh Lem…). Il motore ha una sola compagnia (`N:core/game.h:93`; `N:core/party.h:61`). Se il mondo è comune, un compagno può stare in una compagnia sola. Per la fedeltà ogni Avatar dovrebbe avere i suoi: quindi i compagni di una compagnia sono **del giocatore**, e il PNG del mondo è un'altra cosa. Deduco che è fattibile componendo il salvataggio: le voci 2-4 degli array vengono dal giocatore. Ma un giocatore B, nel suo mondo composto, vedrebbe Dupre solo se Dupre non è nella sua compagnia, e non vedrebbe quello di A.

### 3.5 Il tempo: ora e lune

L'orologio è uno (0x1bf3). Da lui dipendono:
- **la fase delle lune e la meta dei portali lunari**, calcolate dal giorno e dall'ora (`moongate_stone_now`, `N:usecode/u6_usecode.cpp:154-175`);
- **le agende**, quindi dove stanno i PNG e se una bottega è aperta (`W:dati/botteghe.json`, gli orari);
- **le uova del giorno e della notte** (`N:core/egg_manager.cpp:46-47`, le ore 6 e 19);
- **il riposo**, che fa avanzare l'orologio fino a un'ora scelta (`TimedAdvance`, `N:core/timed_event.cpp:552-628`), e l'incantesimo **Ferma tempo** (timer 14).

Con un orologio **comune**, nessuno potrebbe riposare saltando otto ore. E nessuno potrebbe fermare il tempo per sé. Le agende sarebbero quelle di tutti: è giusto per un mondo vivo, ma toglie al giocatore un gesto dell'originale. Con un orologio **per giocatore**, ognuno ha le sue lune e i suoi PNG al loro posto. È fedele, ma due giocatori «nello stesso posto» non sono alla stessa ora. Per un gioco **a turni** l'orologio per giocatore non ha difetti visibili: un giocatore alla volta, con la sua ora. Per un gioco **dal vivo** serve un orologio comune, e il riposo va ripensato (per esempio: cura senza saltare le ore). È una perdita di fedeltà da dichiarare.

### 3.6 Il byte che mescola mondo e giocatore

Il byte di Matt (14) ha il bit 1 del mondo («ha sentito la musica») accanto al bit 0 del giocatore («conosciuto») (`mappa/studio/PROGETTO_F6.md:152`). Il gioco legge e scrive il byte intero. Dunque **non si può avere un byte «del mondo» e uno «del giocatore»**: bisogna comporlo bit per bit prima di giocare e separarlo dopo, con una maschera per personaggio (§4.3). Da qui un vincolo: **la composizione si fa a gioco chiuso**, sul file. L'originale tiene i blocchi in `.TMP` e salva solo quando vuole il giocatore (§1.1). Due giocatori **dal vivo** nello stesso mondo non si possono fondere così: serve il motore.

### 3.7 I bit liberi che si esauriscono

Ho contato su tutti i 200 listati, con i 71 di `mod/` al posto degli originali, e sui dati del sito (`bit.py`; il numero 235 nei listati vuol dire «il personaggio stesso»):
- 347 bit usati su 2048, in 198 attori;
- 119 attori usano un bit solo, 45 due, 19 tre, 6 quattro, 2 cinque, 2 sei, 5 sette;
- **un bit libero solo** per Ariana (13), Anya (15), Dr Cat (110), Homer (116) e Mole (178). È coerente con `mappa/studio/PROGETTO_F6.md:1708`.

Quindi lo spazio manca solo su pochi personaggi. Ma il punto vero è un altro: **lo stato del giocatore nella F7 non deve stare nei flag del gioco.** Deve stare nel server, per giocatore, ed entrare nel gioco solo componendo il byte al momento di giocare (§4.3). I bit liberi restano per le missioni nuove, come nella F6.

### 3.8 Le scorte finite

Le botteghe vendono quasi tutto con `NEW`, quindi con scorte infinite. Fanno eccezione (`f6/botteghe.md:111-116`, `640`):
- **i 16 atti navali**: quattro per cantiere, dati dall'inventario del PNG dopo un `HASOBJ` (`src/converse/A072_Trebor.u6s:26`, `180`);
- il pezzo di mappa di Arturos;
- la balestra tripla di Gwenneth;
- la ricompensa di Elad;
- il libro di Dr Cat.

In un mondo comune **le navi bastano per otto compagnie**: ogni cantiere ha due navi e due scialuppe (`f6/botteghe.md:302`). Lo stesso vale per i forzieri, i reagenti della stanza dell'Avatar, il cibo nelle case: chi passa per primo prende tutto.

### 3.9 Oggetti senza identità: come si fonde

Un oggetto di Ultima VI non ha un numero proprio: gli 8 byte sono tutti usati (§1.1). Fondere due copie del mondo vuol dire:
1. tenere la **copia di partenza** della sessione (la «base»);
2. confrontare la copia finale con la base, **come insiemi**: ogni oggetto è riconosciuto da tipo, fotogramma, qualità, quantità, bit di stato e posto (casella, portatore o contenitore). È il metodo di `chiavi()` in `anatomia.py`;
3. applicare le differenze al mondo comune, blocco per blocco.

I casi da trattare apposta:
- una porta aperta o una leva tirata: «tolto il fotogramma 5, messo l'1» nella stessa casella. È un cambio di stato, non due oggetti;
- una pila che cala: le monete, i reagenti;
- un oggetto che passa da terra a un inventario;
- i bit che Nuvie cambia da sé al caricamento (§1.2). Vanno **tolti dal confronto**, altrimenti ogni sessione in ScummVM sembra rubare tutto.

Il conflitto vero, due giocatori che toccano lo stesso oggetto nello stesso intervallo, esiste solo se giocano in parallelo. A turni non c'è.

### 3.10 Le uova e il ripopolamento

Ultima VI ha già un suo «ripopolamento»: le uova si riarmano a 20 caselle e si schiudono a caso (§2.2). In un mondo comune è un vantaggio: i mostri tornano da soli, come in un MMO. Ma le uova si attivano **attorno al giocatore** (`ObjManager::update`, `N:core/obj_manager.cpp:1584`, `1599`). Con più giocatori dal vivo ogni giocatore deve accendere le sue. A turni il problema non c'è.

### 3.11 Le reazioni che leggono i bit degli altri

Le reazioni della F6 leggono bit di altri personaggi come prova di un'impresa: Marney il bit 5 di Quenton, il Fabbricante quelli delle statue, de Hugh quello di Sin'Vraal (`mappa/studio/PROGETTO_F6.md:186`, `188`). Se quei bit fossero del mondo, Marney ringrazierebbe il giocatore B per ciò che ha fatto A. La regola 5 della F6 («un dialogo non accusa né premia ciò che non può verificare») va estesa: **una reazione legge solo bit del giocatore che parla**. Quindi i bit «impresa» devono essere del giocatore, anche quando l'effetto sul mondo è comune. Nel byte composto è automatico: il giocatore B vede i bit impresa suoi, e quelli di A no.

### 3.12 Il motore: un solo Avatar

Questo non è un conflitto dello stato, ma lo condiziona. Nuvie ha un solo `Player` e una sola compagnia (§1.2). L'originale lo stesso, per costruzione. Il gioco dal vivo con più Avatar nello stesso mondo **richiede di cambiare il motore**, e solo in ScummVM. Lo studia la ricerca sul motore. Lo stato descritto qui vale **solo se si gioca a turni**: un giocatore alla volta per mondo, e la composizione e la fusione a gioco chiuso.

---

## 4. Le politiche per fondere o separare

### 4.1 Mondo per ciascuno, con l'eco degli altri

Ogni giocatore ha il suo `SAVEGAME` completo, come oggi (circa 360 KB nell'originale, 175 KB in ScummVM). Lo stato condiviso sta **fuori dal gioco**: il sito, la Cronaca comune, l'albo dei record, le schermate, il confronto fra partite (già pronti nella F5: `mappa/studio/PROGETTO_F5.md:1141-1143`). L'eco può entrare nel gioco in modi leggeri e fedeli:
- un **libro** «Cronache di Britannia», che l'originale rilegge da `BOOK.DAT` a ogni lettura (`mappa/studio/PROGETTO_F6.md:1707`; prova da fare). Ma `BOOK.DAT` è un file del gioco, uguale per tutti. Deduco che il libro va composto per ciascuno al lancio, nella sua copia del gioco;
- nella riga del diario in gioco (`privato/diario_gioco.txt`, già scritto dal cronista);
- nelle reazioni nuove? No: la F6 vieta le battute che non si possono verificare (§3.11).

Esempi su Ultima VI:
- A libera il Santuario del Valore: la Cronaca lo dice a tutti, e nel mondo di B il santuario resta chiuso;
- A muore nella Tomba di Kings: una lapide nella Cronaca.

**Pregi**: zero conflitti, fedeltà piena, vale in ScummVM, e la persistenza c'è già (il mondo di ciascuno resta). **Limite**: il mondo non è davvero comune. È il «multigiocatore» delle classifiche e delle cronache, non quello dell'incontro. **Impegno**: S-M, quasi tutto nel sito (account, una cartella di gioco per giocatore, il lanciatore).

### 4.2 Mondo unico

Un solo `SAVEGAME` per tutti, a turni o dal vivo. Tutti i conflitti del §3 sono veri:
- un Codex, un finale che chiude il gioco;
- 16 navi;
- i PNG morti per tutti;
- un orologio solo;
- i compagni contesi.

È l'idea più semplice da dire e la più lontana dallo spirito del gioco. Esempio: A prende le otto pietre lunari dagli altari e i portali lunari si chiudono per B, che non sa perché. **Impegno**: a turni M, ma con molte regole nuove inventate; dal vivo L e oltre, solo ScummVM. **Sconsigliata.**

### 4.3 Mondo unico con la trama (e il giocatore) per istanza

Il mondo comune tiene ciò che è «di Britannia»:
- porte, oggetti a terra, contenitori del mondo;
- PNG vivi o morti (o no: decisione al §6);
- i bit «mondo»;
- le uova;
- le scorte finite.

Ogni giocatore tiene la sua parte:
- la compagnia con i suoi compagni, gli inventari, il karma;
- i bit «giocatore»;
- **la trama**: le rune, le pietre lunari e la loro coda, la Sfera, il Codex e le lenti, i campi di forza dei santuari, il byte 0x1bf1, i bit della Singolarità e delle statue;
- forse l'ora (§3.5).

**Come si fa, a turni, in tutti e due i motori** (deduco dal formato; da provare):
1. **comporre** il `SAVEGAME` della sessione:
   - i blocchi del mondo comune;
   - poi, al posto delle copie comuni, gli oggetti di trama come li ha quel giocatore;
   - gli inventari della compagnia nel blocco della casella dove si trova;
   - in `OBJLIST`, le voci dei suoi membri, la coda del giocatore e il byte dei flag `(mondo & maschera) | (giocatore & ~maschera)`;
2. giocare.
3. a gioco chiuso, **separare**: le differenze rispetto alla base vanno al mondo comune o al giocatore secondo le tabelle del §2. In ScummVM serve leggere il suo formato (§1.2), che ha gli stessi oggetti; nell'originale è il `SAVEGAME` stesso.

Esempi su Ultima VI:
- A apre la porta d'acciaio della bottega di Max: resta aperta per B (mondo);
- A libera il Santuario dell'Onestà: per B il campo di forza c'è ancora (trama);
- A uccide un ratto: l'uovo si riarma per tutti (mondo);
- A compra l'ultimo atto di Arty: B trova Arty senza navi, fino al ripristino (mondo, scorta finita);
- A parla con Finn: per B Finn non lo conosce (giocatore).

**Pregi**: un mondo davvero comune, la storia intera per ciascuno, nessuna modifica al motore per giocare a turni. **Limiti**: il lavoro sta tutto nelle tabelle di proprietà e nella fusione senza identità (§3.9). I casi misti vanno decisi uno per uno (§2.3). Dal vivo serve il motore (§3.12). **Impegno**: L.

### 4.4 Ripristino periodico, come negli MMO

Si applica sopra la 4.2 o la 4.3: a intervalli il mondo comune torna in parte com'era. **La fonte c'è già**: il mondo di partenza, `LZOBJBLK` e `LZDNGBLK`, o il `SAVEGAME` del pacchetto (§1.3). Il ripristino può essere **per classi**, così il mondo resta persistente dove conta:
- porte e forzieri di città che si richiudono;
- cibo, torce, reagenti sparsi che tornano;
- gli atti navali dei cantieri;
- i PNG uccisi che tornano «dopo una luna»;
- i corpi e il sangue (temporanei) che spariscono.

Le uova fanno già da sé i mostri (§3.10). La cadenza potrebbe essere un ciclo delle lune o una settimana reale. Gli altri giochi di Balthasar azzerano il mondo a stagioni. Lo so dalla memoria delle sessioni, non l'ho verificato nei loro file: lo guarda la ricerca sul riuso. **Pregi**: risolve le scorte finite e i PNG morti senza toglierli dal gioco. **Limiti**: un ripristino è un fatto che Origin non ha scritto; va dichiarato e fatto vedere («la città ha riparato le porte»). **Impegno**: M, sopra la politica scelta.

### 4.5 Confronto

| | Mondo per ciascuno con eco (4.1) | Mondo unico (4.2) | Mondo comune con trama per giocatore (4.3) | Ripristino (4.4) |
|---|---|---|---|---|
| Fedeltà alla storia | piena | rotta (una fine sola) | piena | buona, se dichiarato |
| Mondo davvero comune | no | sì | sì | — |
| originale | sì | sì, a turni | sì, a turni | sì |
| ScummVM | sì | sì; dal vivo col motore | sì; dal vivo col motore | sì |
| Conflitti da decidere | quasi nessuno | tutti | i casi misti | quali classi |
| Impegno | S-M | M (a turni) | L | M |

### 4.6 La strada a gradini

La 4.3 si costruisce **a partire dalla 4.1**. All'inizio ogni classe di stato è del giocatore: è la 4.1, giocabile subito. Poi si sposta nel comune una classe alla volta, ognuna con le sue prove:
1. le porte;
2. gli oggetti a terra nelle città;
3. le uova;
4. i bit «mondo» della F6;
5. i PNG morti, con il ripristino.

Ogni passo si può fermare o disfare senza perdere le partite. Il mondo comune parte da un salvataggio del pacchetto, e le parti del giocatore restano sue. Questa è la consigliata della D-S1.

---

## 5. Prove

**Fatte (15/10/2026, in scratch, su copie):**
- confronto pacchetto → punto 1 → punto 4: blocchi, oggetti, regioni di `OBJLIST` (§1.4);
- conteggio dei bit di dialogo su listati e dati del sito (`bit.py`; §3.7);
- classificazione dei 184 passi del catalogo per tipo di condizione (§2.3): 113 condizioni su flag, 66 su oggetti, 16 sulle pietre lunari, 10 su luoghi, il resto sparso.

**Da fare prima di scrivere il progetto della 4.3:**
- **P-S1**: composizione di un `SAVEGAME` da due giocatori più un mondo comune, caricata in ScummVM (Salvataggio Originale). Controllo: ogni oggetto al suo posto, il byte dei flag composto, nessun oggetto di trama doppio. S-M;
- **P-S2**: fusione a tre vie di due sessioni parallele dalla stessa base. Una apre porte, l'altra prende oggetti a terra. Si misurano i casi della §3.9 e i bit da ignorare in ScummVM. M;
- S;
- **P-S4**: un libro composto in `BOOK.DAT` riletto dall'originale a gioco aperto, per l'eco della 4.1 (`mappa/studio/PROGETTO_F6.md:1707`). S.

---

## 6. Decisioni proposte

Ogni decisione ha le opzioni con la consigliata per prima. Dove una decisione dipende dalla forma di gioco (a turni o dal vivo), lo dico.

**D-S1. La politica generale dello stato.**
- **(a)** La strada a gradini: prima il **mondo per ciascuno con l'eco** (4.1), poi il **mondo comune con la trama per giocatore** (4.3), una classe di stato alla volta (4.6). **Consigliata**: la storia di Ultima VI resta intera per ogni Avatar, il primo gradino è giocabile presto e, e ogni gradino dopo si prova e si può disfare. Impegno: S-M il primo gradino, L il resto.
- (b) Solo il mondo per ciascuno con l'eco, e basta. Fedele e leggero, ma il mondo non è comune. S-M.
- (c) Subito il mondo comune con la trama per giocatore, senza il primo gradino. L, senza niente da giocare per molto tempo.
- (d) Mondo unico per tutti, trama compresa. Sconsigliata: un Codex e una fine sola (§3.1-3.2). M a turni, L+ dal vivo.

**D-S2. L'orologio.**
- **(a)** **Un'ora per giocatore** finché si gioca a turni. Gli eventi del mondo comune si datano col tempo reale. **Consigliata**: riposo, Ferma tempo, lune, portali e orari delle botteghe restano come nell'originale (§3.5). S, dentro la composizione.
- (b) Un orologio comune legato al tempo reale, con il riposo che cura senza saltare le ore. È necessario se un giorno si gioca dal vivo, ma è una perdita di fedeltà. M, e richiede il motore.
- (c) Un orologio comune che avanza solo quando qualcuno gioca: chi entra eredita l'ora di chi è uscito. Semplice, ma le ore saltano senza motivo per chi torna. S.

**D-S3. Gli oggetti unici e la trama.**
- **(a)** **Trama per giocatore**: rune, pietre lunari e la loro coda, Sfera, Codex, lenti, Cubo, campi di forza, pezzi di mappa, il byte 0x1bf1, i bit della Singolarità, delle statue e dei santuari. **Consigliata**: ogni Avatar fa tutta la storia, e il finale chiude solo la sua (§3.1-3.2). M, dentro la composizione.
- (b) Trama comune e collaborativa: il primo che libera un santuario lo libera per tutti, e la fine è di tutti. Serve un epilogo che Origin non ha scritto (regola 18 della F6). L.
- (c) Trama comune e a gara: vince il primo. Contro lo spirito del gioco. M.

**D-S4. I PNG uccisi** (vale solo se il mondo è comune).
- **(a)** **La morte di un PNG resta nella parte del giocatore che l'ha ucciso**: lui vede il corpo e perde il karma, gli altri vedono il PNG vivo. **Consigliata**: le scelte morali restano di chi le fa, e nessuno toglie una bottega o una missione agli altri (§3.3). M.
- (b) Morte comune, con il ritorno al ripristino (4.4): «dopo una luna». M.
- (c) Morte comune e per sempre. Persistenza piena, ma un solo giocatore può svuotare Britain. S.

**D-S5. I compagni.**
- **(a)** **Ogni compagnia ha i suoi compagni**: le voci degli attori nella compagnia sono del giocatore (§3.4). **Consigliata**: Dupre, Shamino e Iolo sono di ogni Avatar, come nell'originale. M, dentro la composizione.
- (b) Compagni unici: un PNG sta in una compagnia sola, e gli altri lo trovano «in viaggio». Più «mondo vivo», ma toglie i compagni della storia. M.

**D-S6. Dove sta lo stato del giocatore, e i flag misti.**
- **(a)** **Nel server, per giocatore.** Nel gioco entra solo componendo il byte dei flag con una maschera per personaggio, generata dai listati (`proprieta_bit.json`, §2.3), e i bit misti si decidono uno per uno. **Consigliata**: non consuma i bit liberi e tiene i listati come sono (§3.6-3.7). S per i dati, M per la composizione.
- (b) Tutti i flag del giocatore, senza maschera. Il mondo non ricorda nulla dei dialoghi: per tutti Matt non ha mai sentito la musica. S. Va bene per il primo gradino della D-S1 (a).
- (c) Nuovi bit nei flag per lo stato del giocatore. Sconsigliata: su Anya e Ariana non c'è posto, e mescola ancora di più. S.

**D-S7. Le scorte finite e il ripristino** (vale solo se il mondo è comune).
- **(a)** **Ripristino per classi**, dal mondo di partenza (`LZOBJBLK`/`LZDNGBLK`): porte e forzieri delle città, cibo e reagenti sparsi, gli atti navali, i corpi. Ogni luna o ogni settimana, detto nel gioco o nella Cronaca. **Consigliata**: risolve le 16 navi e i forzieri vuoti senza toccare ciò che il giocatore ha guadagnato (§3.8, §4.4). M.
- (b) Nessun ripristino: ciò che si prende è preso. Persistenza piena, ma il mondo si svuota. S.
- (c) Azzeramento intero a stagioni, come gli altri giochi del server. Semplice, ma cancella anche il mondo che i giocatori hanno costruito. S.

**D-S8. Come si fondono le sessioni.**
- **(a)** **Fusione a tre vie, a gioco chiuso**, con la base della sessione e il confronto per insiemi (§3.9). Si ignorano i bit che Nuvie cambia da sé, e si riconoscono porte, leve e pile. Un solo giocatore per volta in un mondo, con un lucchetto come quello di `gioca.sh`. M, con le prove P-S1 e P-S2.
- (b) Il motore registra le sue azioni (la telemetria) e le si riapplica al mondo comune. Solo ScummVM, e la telemetria non dice tutto. L.
- (c) Un'identità per ogni oggetto. Impossibile nel formato dell'originale senza cambiarlo (8 byte su 8 usati), quindi solo ScummVM. L+.

**Che cosa prendere per prima.** La D-S1, insieme alla scelta del motore e della forma di gioco (altre ricerche). Le altre seguono. La D-S6 (b) e la D-S2 (a) bastano per il primo gradino; la D-S3, la D-S4 e la D-S5 servono solo dal secondo.

---

## Fonti

**Lette nel progetto** (righe del 15/10/2026):
- documenti: `mappa/studio/PROGETTO_F5.md:276`, `1141-1143`, `1176`; `mappa/studio/PROGETTO_F6.md:138-190`, `796-865`, `849`, `855`, `859`, `1676-1680`, `1701-1710`; `mappa/studio/TELEMETRIA.md` §1, §5; `tools/README.md` (indice); `f6/botteghe.md:111-116`, `302`, `640`; `traduzione/bug_originali.md:135`;
- motore: `N:save/obj_list.h:28-55`; `N:save/save_game.cpp:97-154`, `207-275`, `290-353`, `430-469`; `N:files/nuvie_io_file.cpp:183-200`; `N:core/obj_manager.cpp:147-191`, `193-278`, `280-330`, `1496-1534`, `1584`, `1599`, `1633-1660`; `N:core/obj.h:36-56`; `N:actors/actor_manager.cpp:95-335`, `337-510`; `N:actors/actor.h:75-83`; `N:actors/u6_actor.cpp:118`, `1624`; `N:core/game.h:93`; `N:core/party.h:61`; `N:core/egg_manager.cpp:46-47`, `120-180`; `N:core/timed_event.cpp:552-628`; `N:usecode/u6_usecode.cpp:154-175`, `837-890`, `911-970`; `N:core/u6_objects.h` (numeri degli oggetti); `L:init.lua:57-59`, `489-549`;
- strumenti:
- listati e dati: `src/converse/B093_Honesty.u6s:85-99`; `src/converse/A072_Trebor.u6s:26`, `180`; `mod/converse/B073_Goodscrafter.u6s:166-167`; `W:dati/catalogo.json`, `W:dati/reazioni.json`, `W:dati/personaggi.json`, `W:dati/botteghe.json`.

Script `anatomia.py` e `bit.py`, copiati anche in `mappa/studio/_lavoro/f7/prove/stato/` (con un `LEGGIMI.txt`; le copie dei salvataggi no, si rifanno in scratch).

**Dedotte, non provate**: la composizione e la separazione del §4.3 (prove P-S1, P-S2); i bit «mondo» fra gli originali (91/5, 90/5); il libro di eco in `BOOK.DAT` (P-S4); il significato di 0x600 e 0x1af1 (P-S3); gli azzeramenti a stagioni degli altri giochi del server (dalla memoria delle sessioni).

**Web**: nessuna fonte consultata.

FINE
