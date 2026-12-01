# F7, ricerca «Il motore»: che cosa può portare Ultima VI a più giocatori, e a che prezzo

*15 ottobre 2026 · ricerca per il progetto della F7 (il multigiocatore persistente) · solo progetto: nel gioco, nel motore e nel sito non è cambiato nulla. Le prove sono in scratch; gli script e gli esiti restano in `_lavoro/f7/prove/motore/` (§5).*

**Da dove si parte.** La richiesta dell'utente, del 23/09/2026, è una riga: «magari il multiplayer su ambientazione originale ma persistente». La F7 è approvata nella roadmap (`mappa/studio/PROGETTO_F5.md:1176`), ma non è mai stata progettata. Chi gioca, quanti, dove, se insieme dal vivo o a turni: **niente è deciso**. Questa ricerca non sceglie la forma del gioco (è il lavoro di `forme.md` e `fedelta.md`). Dice che cosa ciascun motore permette, che cosa costa, e che cosa si perde.

**La prima cosa da decidere è il motore.** La F6.8 ha portato la partita originale dentro ScummVM, e così ha dato per scontato che la F7 usi ScummVM (`mappa/studio/PROGETTO_F6.md:1703`, §6; `:1677`, §5.0). Non è un fatto: è la decisione D-M1 in fondo.

**Abbreviazioni**, come nella F5 e nella F6:

| Sigla | Percorso |
|---|---|
| `N:` | `scummvm-it/engines/ultima/nuvie/` (il motore Nuvie della nostra ScummVM) |
| `L:` | `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/` (gli script Lua) |
| `SV:` | `scummvm-it/` (la nostra ScummVM 2.9.0 con `tools/scummvm-it.patch`) |
| `f6/`, `f7/` | `mappa/studio/_lavoro/f6/`, `mappa/studio/_lavoro/f7/` |

Impegno: **S** = una sessione di lavoro, **M** = da due a quattro, **L** = un lavoro lungo. Le righe del codice sono rilette oggi, 15/10/2026, sulla patch della chiusura della F6.8 (102 file). Le fonti web sono consultate oggi; dove scrivo una cosa che deduco e non ho letto, lo dico.

---

## 0. In breve

1. **Nuvie è costruito per un giocatore solo, e in modo profondo.** C'è un solo `Game` (un singleton, `N:core/game.h:78`, `:314`), raggiunto da 1004 chiamate `Game::get_game()` nel C++. C'è un solo `Player`, che guida un attore alla volta. Il mondo si muove solo attorno a lui: gli attori su un altro livello, o a più di 39 caselle (in x o in y) da un punto poco a nord-ovest del giocatore, non agiscono (`L:actor.lua:2065-2066`); le uova si schiudono entro 20 caselle (`N:core/egg_manager.cpp:123-133`). Due giocatori lontani, nello stesso Nuvie, non possono avere due mondi vivi.
2. **Ma Ultima VI ha già i turni per membro.** In combattimento ogni compagno col modo «comando» diventa `WT_PLAYER`, e lo scheduler dei turni passa la mano proprio a lui (`L:actor.lua:2125-2131`; `N:core/party.cpp:597-613`). È l'aggancio naturale per **un amico che guida un compagno**: in combattimento la turnazione c'è già, fuori dal combattimento la compagnia segue il capo.
3. **Il mondo intero sta in un file di 140-175 KB**, e il formato degli oggetti di ScummVM è quello dell'originale, 8 byte per oggetto (`N:core/obj_manager.cpp:280-348`). Passare un mondo da una partita all'altra costa poco. Il difficile non è il trasporto: sono le regole di fusione (`stato.md`).
4. **La rete in ScummVM 2.9 c'è, ma è solo trasporto.** Nella nostra build è già acceso ENet (`SV:config.mk:74`), compilato ma non collegato al binario, perché nessun motore lo usa. libcurl e SDL_net mancano (senza le intestazioni sul sistema). Il multigiocatore di Backyard Football funziona perché **i giochi originali avevano già la logica di rete**, e ScummVM rifà solo il canale; in Ultima VI quella logica non c'è, e andrebbe scritta tutta.
5. **L'originale non può giocare dal vivo con nessuno**: Il banco della F6.0b scrive già `SAVEGAME` che l'originale carica e risalva.
6. **Le prove di oggi** (§5): ENet di ScummVM compilato da solo, ospite e cliente su 127.0.0.1, funziona; la nostra ScummVM gira **senza schermo** e carica la partita del Salvataggio Originale; in una puntata di 7 ore e mezza di gioco cambiano solo 3 byte di flag di dialogo, ma 95 posizioni di PNG;
7. **Raccomandazione** (D-M1 a): la F7 gioca nei motori di oggi e **mette il mondo condiviso fuori dal motore**: file scritti e letti dai motori, un aiutante in Python che parla col portale, come già fanno ponte e cronista. Prima l'asincrono, che vale anche per l'originale; il gioco insieme dal vivo, se l'utente lo vuole, dopo e in ScummVM soltanto, con la compagnia unita.

---

## 1. Com'è fatta la nostra ScummVM, letto nel codice

### 1.1 Il ciclo di gioco

`NuvieEngine::run` chiama `Game::play` (`N:nuvie.cpp:176-179`). Il ciclo è uno solo (`N:core/game.cpp:611-648`). A ogni giro, nell'ordine:

1. `event->update()`: i timer e poi i tasti e il mouse, dalla coda di eventi di ScummVM (`N:core/events.cpp:180-213`);
2. tavolozza, tessere animate, «tic» degli attori, se il tempo non è fermo;
3. `actor_manager->moveActors()`, che non fa nulla finché il giocatore non ha finito il suo turno (`N:actors/actor_manager.cpp:648-662`);
4. la mappa, il dialogo in corso (`converse->continue_script()`), gli effetti;
5. il disegno (`gui->Display()`, `screen->performUpdate()`), il suono;
6. la telemetria e lo stato dal vivo, cioè le nostre aggiunte della F5 (`telemetry_update`, `live_state_update`);
7. `event->wait()`: aspetta il resto dei 50 ms (`NUVIE_INTERVAL`, `N:core/events.h:55`).

Il disegno e la simulazione stanno nello stesso ciclo, nello stesso processo. Non c'è una separazione fra «modello» e «vista» che si possa staccare e mandare in rete.

### 1.2 Il turno: un Player, una compagnia

- **Il Player è uno.** Tiene karma, missione, alcol, lingua gargoyle, sesso e modo «solo» (`N:core/player.cpp:75-117`, dalla coda dell'`OBJLIST`). Guida un attore alla volta: `set_actor` reindirizza a `ActorManager::set_player` (`N:core/player.cpp:182`, `N:actors/actor_manager.cpp:568-570`).
- **Il turno del giocatore** finisce con una mossa o con `pass()`: la compagnia segue, l'orologio avanza, `startActors()` sblocca gli altri (`N:core/player.cpp:501-525`; `N:actors/actor_manager.cpp:620-626`). Poi `moveActors()` chiama il Lua `actor_update_all` (`L:actor.lua:2035`).
- **Lo scheduler dei turni** è in Lua. Fra gli attori dello **stesso livello del giocatore** sceglie chi ha più punti di movimento rispetto alla destrezza, lo fa agire, e ripete. Se nessuno può muoversi, fa passare un minuto (`advance_time(1)`, `L:actor.lua:2104`). Si ferma quando tocca a un attore con lavoro `WT_PLAYER`, e gli passa il comando (`L:actor.lua:2125-2131`).
- **In combattimento** ogni membro prende come lavoro il suo modo di combattimento (`N:core/party.cpp:597-613`). Il modo «COMMAND» (`N:views/doll_view_gump.cpp:142`) è `WT_PLAYER` (0x2, `L:actor.lua:9`): al suo turno il giocatore guida quel compagno. **È già una turnazione per membro**, quella che un secondo giocatore userebbe.
- **Fuori dal combattimento** i compagni hanno `WT_FOLLOW` e seguono il capo (`N:core/party.cpp:450`, `Party::follow`). Si può staccare un compagno col modo «solo» (`N:core/player.cpp:543-557`), ma allora è lui l'unico attore guidato, e gli altri restano fermi.
- **La compagnia** ha al più 8 membri in Ultima VI (`N:core/party.h:151-153`; il `JOIN` dei dialoghi risponde «troppi» oltre, `N:core/converse_interpret.cpp:1102-1116`). Gli attori sono 256, fissi (`N:actors/actor_manager.h:40`).
- **Si può già guidare chiunque.** Il trucco «controlla chiunque» (codice 500) mette il Player su un attore qualunque, anche fuori dalla compagnia (`N:core/events.cpp:1552-1580`). Mostra che il motore sa guidare un attore che non è l'Avatar; ma sempre uno alla volta.

### 1.3 Il mondo vive solo attorno al giocatore

- Un attore agisce solo se è sul livello del giocatore e a non più di 39 caselle (0x27), in x e in y, da un punto allineato a 8 caselle, 16 caselle a nord-ovest del giocatore (`L:actor.lua:2052-2054`, `2065-2066`). Fuori, chi ha un'agenda viene **spostato di colpo** al suo posto (`L:actor.lua:2067-2077`).
- Le uova (gli incontri) si schiudono entro 20 caselle e sullo stesso livello (`N:core/egg_manager.cpp:120-133`, chiamate da `N:core/obj_manager.cpp:1575-1599`). Le creature di passaggio fuori portata spariscono (`N:actors/actor_manager.cpp:610`, `update_temp_actors`).
- A ogni caricamento i PNG riprendono subito l'agenda (`N:actors/actor_manager.cpp:331`, `updateSchedules`). Ne segue una cosa utile: **le posizioni dei PNG non sono stato da conservare o da fondere**: il motore le rifà dall'ora.

**Che cosa vuol dire per più giocatori.** Due persone nello stesso Nuvie, una a Britain e una a Moonglow, non possono avere due mondi vivi: si muoverebbe solo quello attorno al Player. Per farlo servirebbe un secondo «centro» della simulazione, cioè riscrivere lo scheduler, le uova, la finestra della mappa e la luce (deduzione dal codice letto: **L**, e con il rischio di cambiare il ritmo del gioco originale). Con **la compagnia unita** invece il problema non c'è: tutti stanno nello stesso cerchio.

### 1.4 Gli eventi: da dove entra un comando

I tasti arrivano dalla coda di ScummVM (`Events::update`, `N:core/events.cpp:180-213`), passano dalla GUI e dalla mappa dei tasti, e accendono le «modalità» di `Events` (muovi, guarda, usa, attacca, parla...). ScummVM permette di **mettere un evento nella coda da programma** (`SV:common/events.h:498`, `pushEvent`). Un comando che arriva dalla rete potrebbe quindi diventare un tasto, senza toccare la logica del gioco. È la strada più corta per un «telecomando» (§2.1, variante A).

**Il dialogo** è modale: mentre si parla il mondo aspetta, e parla l'attore guidato. Con più giocatori dal vivo, gli altri guardano. Va bene nella compagnia unita; non va bene se ognuno vuole fare per conto suo.

### 1.5 Il salvataggio: il mondo intero in un file

- `SaveGame::save` scrive, nell'ordine: versione e gioco, gli inventari di tutti gli attori, le uova, i 64 blocchi della superficie, i 5 sotterranei, l'`OBJLIST` (`N:save/save_game.cpp:430-469`). `load` li rilegge nello stesso ordine e poi applica l'`OBJLIST` (`:375-428`, `load_objlist` a `:290-353`).
- **Ogni oggetto sono 8 byte, nel formato dell'originale** (`N:core/obj_manager.cpp:280-348`, `save_obj`). La sola differenza: Nuvie tiene inventari e uova in sezioni a parte, l'originale li tiene nel blocco della casella (`f6/motore.md:607-611`).
- L'`OBJLIST` è quello dell'originale, 0x1c73 byte: 256 attori a colonne (posizione a 0x100, oggetto a 0x400, stato a 0x800, caratteristiche, esperienza, PF, livello, lavoro a 0x11f1, combattimento, magia, movimento), la compagnia (nomi a 0xf00, elenco a 0xfe0), i flag di dialogo a 0x17f1, la coda con ora, karma, vento, timer, pietre lunari.

**Che cosa vuol dire.** Lo stato del mondo si passa da una partita all'altra **come file**, senza bisogno del motore acceso. (`leggi_scummvm`), il banco della F6.0b (scrittura dell'originale), `confronta.py` della F6.8 (confronto oggetto per oggetto).

### 1.6 Quanto è «per uno solo» il codice

Numeri presi con `grep` sui sorgenti di oggi:

- Nuvie è di 107.376 righe di C++ (file `.cpp` e `.h`), gli script Lua di 22.696;
- `Game::get_game()` compare 1004 volte nel C++; `get_player()` 111 volte, in 20 file (16 in `script/script.cpp`, 16 in `gui/widgets/map_window.cpp`, 11 in `core/party.cpp`...); negli script, la posizione o l'attore del giocatore 129 volte;
- l'orologio è uno solo, nell'`OBJLIST` (0x1bf3), e scorre solo coi turni del giocatore. Nella prova senza schermo, 20 secondi senza tasti non hanno mosso l'ora (§5, prova 2). Per l'originale non l'ho provato.

La nostra patch, per confronto, tocca 102 file in 11.068 righe di diff (`tools/scummvm-it.patch`). Un Nuvie davvero a più giocatori sarebbe un lavoro molto più grande di tutta la F5 e la F6 nel motore.

---

## 2. Che cosa servirebbe, caso per caso

### 2.1 Insieme dal vivo, con un ospite che decide

Un giocatore «ospite» tiene la partita vera; gli altri guidano un compagno o un personaggio proprio. Tre varianti, dalla più leggera.

**Variante A, il telecomando.** Gira **una sola ScummVM**, dall'ospite. Gli altri mandano comandi; l'ospite li mette nella coda degli eventi (`pushEvent`, §1.4) solo quando tocca al compagno di quel giocatore.

- Che cosa vedono gli altri: lo schermo dell'ospite (una trasmissione video, o un desktop condiviso). Oppure solo una vista ridotta nel portale, costruita da `vivo.json` (posizione, compagnia, PF), che c'è già (`mappa/studio/TELEMETRIA.md` §5).
- Nel motore: chi guida chi (una tabella giocatore → membro), un'attesa «tocca a Iolo, cioè a Marco», un filtro che lascia passare solo i tasti di chi ha il turno. Il turno per membro c'è già in combattimento; fuori dal combattimento comanda il capo, cioè l'ospite.
- **Costo**: M per il motore e un piccolo servente. **Fedeltà**: piena, è il gioco originale. **Rischi**: è più «un divano condiviso» che un gioco di rete; con uno schermo trasmesso, chi guarda vede il gioco dell'ospite senza i file sul suo disco: fra amici che hanno ciascuno la propria copia va bene, ma va detto chiaro (vincolo «ognuno la sua copia»).

**Variante B, ospite autoritativo e clienti che disegnano.** Ognuno ha la sua ScummVM con i suoi file. L'ospite simula; i clienti ricevono lo stato (attori vicini, oggetti cambiati, messaggi della pergamena) e lo disegnano, e mandano comandi.

- Nel motore: un **modo cliente** che non simula. Niente `actor_update_all`, niente uova, niente orologio proprio; applica le differenze che arrivano a `ObjManager` e `ActorManager` e disegna. In più la pergamena, i dialoghi e i ritratti, che oggi si scrivono direttamente a schermo, andrebbero spediti come messaggi.
- **Costo**: L, il più alto fra le strade che restano in Nuvie. **Fedeltà**: piena per l'ospite, quasi piena per i clienti. **Rischi**: alti. Tocca centinaia di punti che presuppongono un mondo locale (§1.6), e la manutenzione contro gli aggiornamenti di ScummVM diventa pesante.

**Variante C, i passi in comune** (lockstep: ogni macchina simula lo stesso mondo con gli stessi comandi). ScummVM permette di fissare il seme dei numeri casuali (`random_seed`, `SV:common/random.cpp:43-44`), e Nuvie e il Lua prendono da lì (79 chiamate nel C++, 239 nel Lua; `N:script/script.cpp:938`, `seed_random`).

- Ma parte della logica segue il tempo reale: i timer di `Events` sono in millisecondi (`N:core/events.cpp:175-178`), e così le camminate della compagnia (deduzione dal codice letto, non provata). Basta un passo in più su una macchina e i mondi si separano.
- **Costo**: L. **Rischio**: molto alto, e i difetti sono rari e difficili da trovare. Non la consiglio.

**In tutte e tre**: la compagnia resta unita (§1.3). Un «personaggio proprio» del secondo giocatore è, in pratica, **un membro della compagnia**: un compagno di Origin guidato da un amico, oppure un attore nuovo in uno slot libero. Gli slot fissi sono 256; le creature di passaggio usano i numeri dal 203 in su in Nuvie e dal 224 in su nell'originale (`f6/prove/f63/dialoghi/prova_r26.txt`, riga `attori-temporanei` di `mappa/manuale/motori.json`). Un attore nuovo e permanente andrebbe cercato fra quelli liberi, e non so quanti siano: da contare.

### 2.2 Un mondo condiviso, a turni o in asincrono

Ognuno gioca la sua partita, quando vuole. Fra una sessione e l'altra lo stato del mondo passa: chi arriva dopo trova ciò che hanno fatto gli altri (le porte, gli oggetti, i PNG, i bit «del mondo» della colonna della F6, `mappa/studio/PROGETTO_F6.md:142`).

- **Nel motore serve poco.** Il mondo si legge e si scrive tutto insieme (§1.5). La fusione si fa **fuori dal motore, sui file**, con strumenti in Python come il banco della F6.0b. Il motore deve solo:
  1. caricare la partita già fusa (c'è: la partita del Salvataggio Originale dello slot 1, o uno slot di ScummVM);
  2. al più, mostrare un'«eco» degli altri: un testo, un cartello, una battuta. Il Lua ha già un aggancio al caricamento (`N:script/script.cpp:1062`, `call_load_game`; `L:init.lua:489`, `load_game`), e il diario e il canto della F5.7 e della F6.7 leggono già file scritti dal cronista (`mappa/studio/TELEMETRIA.md` §9-§10).
- **Che cosa cambia davvero in una sessione** (prova 3 del §5). Ma quasi tutto è la vita dei PNG: 95 posizioni, 59 lavori, i punti di movimento. I flag di dialogo cambiati sono **3 byte** (PNG 18, 21, 163). Le posizioni e i lavori il motore li rifà dall'ora a ogni caricamento (§1.3), quindi una fusione non li deve conciliare. Lo stato «vero» da fondere è piccolo: i flag, gli oggetti spostati, i PNG morti, il tempo.
- **Il tempo è il nodo.** L'ora sta nell'`OBJLIST` (0x1bf3) ed è della partita. In un mondo condiviso: un'ora per tutti, che sposta i PNG di tutti, o un'ora per ciascuno? È una domanda di `stato.md`. Per il motore, ogni scelta si scrive nel file prima di caricarlo.
- **I formati.** ScummVM legge il formato dell'originale (la partita del Salvataggio Originale) e scrive il suo. Se nel mondo condiviso entrano partite di tutti e due i motori, lo stato di riferimento deve stare **in un formato terzo**
- **Costo**: S-M nel motore (l'eco al caricamento, una voce nel registro); il grosso è fuori, nelle regole e negli strumenti di fusione (M-L, secondo le regole di `stato.md`).

### 2.3 Un server senza schermo

- **Si può.** La nostra ScummVM parte e gioca con i driver «finti» di SDL (`SDL_VIDEODRIVER=dummy`, `SDL_AUDIODRIVER=dummy`). Carica la partita del Salvataggio Originale, scrive `vivo.json` e il registro degli eventi, e su richiesta l'autosalvataggio (prova 2 del §5). Ferma, usa il 3,4% di un core.
- **Ma non è un server di gioco.** Il ciclo avanza solo con i comandi del giocatore (§1.2), e il mondo vive solo attorno a lui (§1.3). Un «mondo che continua» fra le sessioni, con un tick come in Atlantik o in Cento Gradini, non si ottiene lasciando acceso Nuvie: andrebbe fatto avanzare a mano (il Lua `advance_time` e le agende), ed è comunque un mondo attorno a un punto solo.
- **A che cosa serve davvero**:
  - all'ospite della variante A o B, su una macchina senza schermo (un Balthasar senza desktop);
- **Costo**: S per renderlo uno strumento (un lanciatore che isola configurazione, salvataggi e XDG, come nella prova). Un server di gioco vero in Nuvie è L.

### 2.4 La rete che c'è già in ScummVM 2.9

In `SV:backends/networking/` ci sono tre pezzi:

| Pezzo | Che cosa fa | Nella nostra build | Fonte |
|---|---|---|---|
| `curl/` | richieste HTTP e HTTPS, sessioni, socket TCP (per il cloud, gli aggiornamenti, la lobby) | **spento**: `# USE_LIBCURL = 1`; sul sistema mancano le intestazioni (`/usr/include/curl` non c'è, `pkg-config libcurl` non lo trova) | `SV:config.mk:108` |
| `sdl_net/` | il piccolo server web locale per passare i file al telefono | **spento**: `SDL_net.h` non trovata; c'è solo la libreria di esecuzione `libsdl2-net-2.0-0` | `SV:config.log:126-142`; `dpkg -l` |
| `enet/` | **ENet 1.3.17** dentro i sorgenti (`source/enet.h:26-28`): UDP con consegna affidabile, canali, fino a N clienti; più un involucro C++ (`Networking::ENet`: `createHost`, `connectToHost`, `createSocket`, `enet/enet.h`) | **acceso**: `USE_ENET = 1` (`SV:config.mk:74`), compilato in `backends/libbackends.a`; non è nel binario, perché nessun motore compilato lo usa | `SV:backends/module.mk:124-142` |

**Come lo usa Backyard Football** (`SV:engines/scumm/he/net/`):

- le opere di Humongous avevano già il gioco in rete, con le istruzioni di rete negli script originali (in origine DirectPlay). ScummVM rifà la classe `Net` (`net_main.cpp`) sopra ENet: l'ospite apre `createHost("0.0.0.0", 0, giocatori + 1)` (`:303`), i clienti `connectToHost` (`:206-208`);
- per trovarsi c'è un server delle sessioni, `multiplayer.scummvm.org:9120` (`:50`), che fa anche da ponte quando i due non si vedono direttamente; in rete locale una richiesta UDP in broadcast sulla porta 9130 (`:168`, `:361`, `:685`);
- giocatori al più 2, 4 in Moonbase Commander (`:61-63`, `_maxPlayers`);
- la «lobby» dei Backyard (account, sfide) è `net_lobby.cpp`, che vuole libcurl (`SV:engines/scumm/module.mk:209-220`);
- il gioco in rete è arrivato con ScummVM 2.8.0, dall'unione col progetto Backyard Sports Online (fonte web, sotto).

**Che cosa ne viene per noi.** Si riusa **il canale**, non il gioco: in Ultima VI non c'è nessuna istruzione di rete da far rivivere. In più ENet parla UDP con un suo protocollo: va bene fra programmi, non attraversa il reverse proxy di Apache e non arriva a un browser. Sul nostro server servirebbe una porta UDP aperta verso l'esterno, mentre i giochi di Balthasar passano tutti da Apache, sotto un sottopercorso, per via dell'HSTS (nota di memoria `balthasar-hsts-reverse-proxy`; Termoclino usa WebSocket dietro `ProxyPass`).

**Come si compila qui.**

- **ENet**: già ora, nessuna dipendenza. La prova 1 del §5 lo compila da solo, coi flag di `SV:config.mk:280`. Un motore che lo usa lo tira dentro il binario da sé.
- **libcurl**: servirebbe `libcurl4-openssl-dev` (comando con sudo, da consegnare all'utente), poi `./configure` di nuovo (rileva da sé) e `make`. Lo sconsiglio: per parlare col portale in HTTPS basta un aiutante in Python, come già il cronista, e il motore resta senza TLS da mantenere.
- **SDL_net**: `libsdl2-net-dev` con sudo; non serve a nulla di ciò che ci occorre.

**La strada consigliata per la rete** (D-M3 a): **il motore non parla in rete.** Scrive e legge file, come fa da tre fasi (`vivo.json`, registro, conversazioni, diario, canto). Un aiutante in Python, accanto a `gioca.sh`, li porta al portale via HTTPS, sotto sottopercorso, con un token del giocatore. Per la variante A dal vivo basta un canale piccolo verso il motore (una cartella di comandi, o un socket solo su 127.0.0.1), e il resto lo fa sempre l'aiutante.

---

## 3. L'originale

**Dal vivo, no.** Ultima VI non le usa. Ed è fragile.

**In asincrono, sì, attraverso `SAVEGAME`.**

- **Che cosa sa già il progetto.** L'originale legge i 64 + 5 blocchi e l'`OBJLIST` a «Riprendi il viaggio»; durante il gioco tiene i blocchi cambiati in file `.TMP`, al salvataggio li sostituisce, e uscendo senza salvare li cancella: i file veri sono sempre l'ultimo salvataggio (`mappa/studio/PROGETTO_F6.md:855`).
- **Scrivere nel `SAVEGAME` fra una sessione e l'altra si può.** Il banco della F6.0b genera `SAVEGAME` con compagnia, flag, karma, ora, oggetti e attori spostati (con l'inventario che li segue nel blocco nuovo), e l'originale li carica e li risalva: 25 scenari su 25, ogni promessa verificata nella memoria e nel file riscritto. Il modello dei blocchi riscrive i 69 `OBJBLK` del pacchetto identici, byte per byte (`:129-135`).
- È una **regola nuova**: oggi niente del progetto scrive nel `SAVEGAME` del giocatore. Va decisa (D-M4).
- **I limiti dei byte di stato**:
  - l'`OBJLIST` è fisso, 0x1c73 byte, e l'originale lo usa tutto, anche le zone che Nuvie non legge (0x600-0x7ff e 0x10f1-0x11f0 cambiano nelle prove del §5): **non c'è un posto libero** per dati del multigiocatore. L'identità del giocatore, la posta letta, gli eventi degli altri vanno tenuti fuori, nel portale;
  - i flag di dialogo sono 8 bit per 256 personaggi, e dopo la F6 su molti non resta posto: il bit 7 di Anya, il 3 di Ariana, pochi altri (`mappa/studio/PROGETTO_F6.md:1708`). Uno stato «per giocatore» nei flag non c'è spazio per tenerlo;
  - gli attori sono 256, la compagnia al più 8;
  - `tools/u6it.py:448-460`): l'eco degli altri non può allungare molto i listati.
- **I testi**: un libro può portare l'eco degli altri anche nell'originale, perché l'originale rilegge `BOOK.DAT` a ogni lettura; ScummVM invece lo legge una volta sola, all'avvio (`N:core/book.cpp:39-48`; `f6/motore.md`, DM10). Riscriverlo fra le sessioni è più semplice che durante il gioco, ma è sempre un file del gioco riscritto: lo si decide nella F7 con una prova (la D45 della F6 lo rimandava qui).

**In sintesi.** L'originale può essere un giocatore **asincrono a pieno titolo**: riceve il mondo fra le sessioni, e lo racconta mentre gioca. Non può giocare insieme dal vivo.

---

## 4. Altre strade

### 4.1 Un cliente nel browser

- **Un motore nuovo nel browser**, come fanno i progetti dei fan (§4.4) e come è fatto Termoclino (browser più un server Node con WebSocket dietro Apache). I file del gioco **non si distribuiscono**: il browser li legge dalla copia del giocatore (scelti dal disco, tenuti nel suo archivio locale) e non li manda al server. Il server tiene solo logica e stato.
  - **Fedeltà**: tutto da rifare, combattimento, magia, agende, dialoghi. Ogni regola dell'originale diventa una nuova occasione di sbagliare.
  - **Costo**: L, molto lungo (Nuvie è 107.376 righe di C++ e 22.696 di Lua, §1.6).
  - **Che cosa resta della F5-F6**: i dati del sito (`botteghe.json`, `reazioni.json`, il catalogo con `stato_di`), il Manuale, i traguardi. E i dialoghi della mod, se il server li esegue con l'interprete dei listati (`tools/u6interp.py`, 3342 righe, D37 della F6), che sa già far girare un dialogo senza il gioco.
- **La nostra ScummVM compilata per il browser.** ScummVM ha un porting per WebAssembly nei sorgenti (`SV:dists/emscripten/README.md`): l'utente porta i propri file. Ma il multigiocatore resterebbe da scrivere nel motore (§2.1), ENet non funziona nel browser e servirebbe un trasporto WebSocket. Il README stesso dice che il porting è lento per via di Asyncify. Costo L, rischio alto. Non l'ho compilata: servirebbe scaricare l'SDK di Emscripten, e senza il permesso dell'utente non scarico nulla.

### 4.2 Un gioco nuovo che riusa il mondo di Ultima VI

Un MUD o un gioco testuale, nel portale, su Evennia come CthulhuMUD o in PHP come gli altri giochi di Balthasar. Riusa i luoghi, i personaggi, le botteghe, i dialoghi (attraverso l'interprete), il karma.

- **Fedeltà**: perde la cosa più cara all'utente, il gioco vero di Origin; resta l'ambientazione.
- **Costo**: L.
- **Vincolo**: i testi di Origin (dialoghi, libri) restano nel portale privato, mai in una pagina pubblica.

È la strada più «persistente» in senso stretto, cioè un mondo che vive anche senza nessuno. Ma è un altro gioco.

### 4.3 Un fork di Nuvie

`scummvm-it/` è già un fork: 102 file, 11.068 righe di patch. Staccare Nuvie da ScummVM (tornare al Nuvie autonomo) non dà nulla per la rete, e perde temi, salvataggi, traduzione dell'interfaccia e manutenzione. **Se il motore cambia, resta la nostra ScummVM.** Il prezzo, per ogni strada che tocca il motore, è la manutenzione della patch contro i prossimi ScummVM.

### 4.4 Altri motori e i precedenti (fonti web, consultate il 15/10/2026)

- **Exult** (Ultima VII): nessun multigiocatore. La FAQ, domanda 1.8 «Will there be a multiplayer Exult?», risponde di no: è open source, chi vuole se lo scrive (https://exult.info/faq.html, letta).
- **xu4** (Ultima IV): il README non parla di rete né di più giocatori; il deposito è archiviato dal 16/8/2025, in sola lettura (https://github.com/xu4-engine/u4, letta).
- **Nuvie**: il sito e il codice non hanno multigiocatore (https://ultima6.ultimacodex.com/nuvie/, dalla ricerca; la FAQ di nuvie.net non si apre, errore TLS). Nel codice di oggi non c'è nessuna riga di rete (letto).
- **Ultima VI Online (U6O)**: un motore nuovo, non Nuvie, scritto in C++ con DirectX 7 e DirectPlay, per Windows; il server dedicato si compila anche per Linux, senza schermo. Carica grafica, suoni e musica dai file originali, quindi **chi gioca deve avere la sua copia**; mondo permanente, compagnie fino a 8, missioni originali e aggiunte (https://github.com/CearDragon/ultima-vi-online e https://wiki.ultimacodex.com/wiki/Ultima_VI_Online, lette). È il precedente più vicino. Con che regole tenga insieme una sola trama per molti, le pagine non lo dicono: lo approfondisce `forme.md`.
- **Classic Ultima Online** (Ultima IV e I-III a più giocatori): un cliente e un server propri, non xu4; server pubblico chiuso nel 2016, sorgenti aperti a settembre 2025 (https://ultima4.ultimacodex.com/classic-ultima-online-u4-multiplayer/, letta).
- **ScummVM**: il gioco in rete di Backyard Football, Backyard Baseball 2001 e Backyard Football 2002 è arrivato con la 2.8.0, dall'unione col fork Backyard Sports Online (https://www.scummvm.org/news/20230406/ e https://docs.scummvm.org/en/v2.9.0/help/release.html, dalla ricerca; non lette per intero).

**Che cosa se ne ricava** (deduzione): chi ha voluto Ultima a più giocatori ha sempre scritto **un motore nuovo** con i dati originali. Nessuno ha messo la rete dentro un motore fedele per un giocatore. Non vuol dire che non si possa; vuol dire che sarebbe una strada nuova.

---

## 5. Le prove fatte oggi

Tutte in scratch (`/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f7/motore/`), su copie. Script ed esiti in `f7/prove/motore/` (con `LEGGIMI.txt`). Processi miei, chiusi per PID; nessuna porta verso l'esterno; niente in `~/.local/share/scummvm`, `~/.config/scummvm`, `build/ul6/SAVEGAME` o nella campagna (solo copie).

**Prova 1. ENet di ScummVM, compilato qui** (`enet_prova.cpp`, `esito_enet.txt`). Gli otto sorgenti di `SV:backends/networking/enet/source/` più un programma di 40 righe, con le definizioni di `SV:config.mk:280`. Un ospite su 127.0.0.1, porta scelta dal sistema; un cliente si collega, riceve uno «stato» in JSON, risponde con un «comando» sul secondo canale. **Esito**: una connessione, un pacchetto per parte, uscita 0. ENet si compila senza nulla di nuovo sul sistema. Unico inciampo: la cartella ha un suo `time.h`, quindi va inclusa con `-iquote`, non con `-I`.

**Prova 2. ScummVM senza schermo** (`esito_senzaschermo_log.txt`). **Esito**:

- parte, riconosce la variante italiana e carica la partita del Salvataggio Originale;
- `vivo.json` dice Rinaldo, 16:42, 7-04-0161, karma 75, e la compagnia di quattro al suo posto;
- il registro scrive il suo segmento col «caricamento»;
- in 20 secondi senza tasti: 0,68 secondi di processore (3,4% di un core), e l'ora non si muove;
- con `autosave_period=15` scrive l'autosalvataggio nello slot 0, in scratch (174.398 byte).

**Prova 3. Quanto stato cambia in una sessione** (`diff_stato.py`, `esito_diff_stato.txt`). Il confronto per zone dell'`OBJLIST` e per blocco, su copie:

| Confronto | Byte di OBJLIST cambiati | Di cui flag di dialogo | Posizioni di attori | Lavori | Blocchi cambiati |
|---|---|---|---|---|---|
| pacchetto → punto 01 (inizio, poi la compagnia formata al castello) | 383 | 1 byte (Lord British) | 37 attori | 80 | 4 su 69 |
| punto 01 → punto 04 (una puntata: Britain, le fogne, il ritorno) | 542 | 3 byte (PNG 18, 21, 163) | 95 attori | 59 | 6 su 69 (in uno, da 944 a 970 oggetti) |

Quasi tutto il cambiamento è la vita dei PNG, che il motore rifà dall'ora (§1.3). Lo stato che una fusione deve davvero conciliare è piccolo.

- gli oggetti sono gli stessi, blocco per blocco (stesso numero in tutti i 69);
- **58 blocchi su 69 sono identici** all'originale, se si ignorano i due bit che Nuvie cambia caricando (0x01 sugli inventari, 0x02 sulle uova) e il byte che l'originale scrive a caso nei contenuti; senza ignorarli, 9 su 69;
- gli 11 diversi: oggetti della stessa casella in un altro ordine (soprattutto dove più attori stanno vicini), un cavallo con il numero dell'attore nella qualità, e i bit di cui sopra. Sono le differenze che la F6.8 aveva già elencato (`mappa/studio/PROGETTO_F6.md:849`, punto 2);
- l'`OBJLIST` ha 297 byte diversi: i lavori e i fotogrammi che Nuvie rifà caricando, e gli attori fuori dal mondo, che Nuvie mette a posizione 0.

**Che cosa vuol dire.** I bit «si può prendere» e «uovo nascosto» Nuvie li sovrascrive e l'originale li aveva diversi da oggetto a oggetto: dal solo salvataggio di ScummVM non si possono ricostruire. Servono **dall'ultimo `SAVEGAME` **Non l'ho caricato nell'originale**: è una prova di formato, non di gioco.

---

## 6. Le strade a confronto

| Strada | Che cosa si ottiene | Che cosa si perde della fedeltà | Costo | Rischi | Che cosa resta della F5-F6 |
|---|---|---|---|---|---|
| **A. Asincrono, mondo fuori dal motore** (ScummVM) | ognuno la sua partita quando vuole; il mondo passa fra le sessioni; eco degli altri | quasi nulla nel gioco; le regole di fusione decidono che cosa diventa «del mondo» | motore S-M; strumenti di fusione e portale M-L | la regola nuova del `SAVEGAME` scritto per l'originale; le fusioni sbagliate | tutto: mod nei listati (vale, `mappa/studio/PROGETTO_F6.md` §2.1), ponte, cronista, rami, identità e carriera, banco, Salvataggio Originale, `stato_di` |
| **B. Asincrono, solo ScummVM** | come A, senza la scrittura del `SAVEGAME` | l'originale diventa spettatore | motore S-M; fusione M | il giocatore originale escluso | tutto, l'originale solo in lettura |
| **C. Dal vivo, telecomando** (ScummVM, un ospite) | due-quattro amici in una compagnia; in combattimento ognuno guida il suo compagno | nulla nelle regole; il ritmo del dialogo, che è uno per volta | M | lo schermo condiviso (chi vede che cosa); il capo che decide fuori dal combattimento | tutto; l'originale fuori dal dal vivo |
| **D. Dal vivo, clienti che disegnano** (ScummVM) | ognuno col suo schermo e i suoi file | quasi nulla | L | alto: centinaia di punti del motore, manutenzione | la mod e il portale; la patch cresce molto |
| **E. Passi in comune (lockstep)** | come D senza modo cliente | nulla, se funziona | L | molto alto: mondi che si separano | come D |
| **F. Motore nuovo nel browser** | mondo persistente vero, molti giocatori | tutto il motore riscritto: le regole dell'originale si perdono o si rifanno | L (molto) | altissimo; i file nel browser del giocatore | dati del sito, interprete dei listati, Manuale |
| **G. Gioco nuovo nel portale** (MUD o testuale) | un mondo che vive anche senza giocatori | il gioco di Origin | L | è un altro gioco | dati, interprete, testi (solo privati) |

---

## 7. Decisioni proposte

**D-M1. Quale motore porta la F7.** (Va decisa per prima: la F6.8 lo dava per scontato.)

- (a) **I motori di oggi, col mondo condiviso fuori dal motore.** ScummVM restano i motori del gioco; il mondo condiviso vive nel portale e passa coi file. **Consigliata**, perché tiene il gioco di Origin com'è, non chiude le porte a nessuna forma (asincrona subito, dal vivo dopo), e riusa tutta la F5-F6. Impegno: S-M nel motore, il resto fuori (M-L secondo le regole del mondo).
- (b) Solo la nostra ScummVM: anche il dal vivo, se lo si vuole, ma niente originale nel mondo condiviso. M-L.
- (c) Un motore nuovo, nel browser o nel portale, che riusa i dati del gioco (come U6O). L, molto lungo, con molta fedeltà persa.
- (d) Un gioco nuovo nel portale (MUD o testuale) ambientato in Britannia. L; un altro gioco.

**D-M2. Il gioco insieme dal vivo.**

- (a) **Non nella prima parte della F7.** Prima l'asincrono; il dal vivo, se l'utente lo vuole, dopo e come telecomando (strada C): ScummVM sola, compagnia unita, ogni amico guida un compagno in combattimento. **Consigliata**: costa M, non tocca le regole, e nasce sopra cose che la F7 fa comunque (identità dei giocatori, aiutante di rete).
- (b) Il telecomando subito, insieme all'asincrono. M in più nella prima parte.
- (c) Clienti che disegnano (strada D). L, rischio alto.
- (d) Niente dal vivo, mai: la F7 è solo asincrona.

**D-M3. Dove sta la rete.**

- (a) **Consigliata**: è la strada di ponte e cronista, vale per l'originale, non chiede porte né librerie nuove. S-M.
- (b) ENet dentro ScummVM (già compilabile, prova 1): solo per il dal vivo, e con una porta UDP. M.
- (c) libcurl dentro ScummVM (sudo per `libcurl4-openssl-dev`, poi `./configure`): HTTPS dal motore. M; TLS e chiavi da mantenere nel C++.

**D-M4. L'originale nel mondo condiviso.**

- (a) **Giocatore asincrono a pieno titolo.** È una regola nuova, quindi la chiedo esplicitamente. **Consigliata**: l'utente ama l'originale, e il banco ha già mostrato che l'originale carica ciò che scriviamo (25 scenari su 25). M.
- (b) Solo testimone: il suo vissuto arriva al mondo, ma nel suo gioco non torna nulla. S.
- (c) L'originale fuori dalla F7. Nessun costo.

**D-M6. Il server senza schermo.**

- (a) **Consigliata**: S, e serve comunque a D-M4.
- (b) Anche come ospite del dal vivo su Balthasar (se D-M2 b o c). S in più.
- (c) Un server di gioco con un tick in Nuvie, cioè un mondo che continua da solo. L, e resta un mondo attorno a un punto solo (§1.3); il «mondo che continua» si fa meglio nel portale.

**D-M7. L'eco degli altri dentro il gioco.**

- (a) **Prima i canali che ci sono**: il diario in gioco (J) e il canto del bardo in ScummVM, il sito per tutti, e nell'originale ciò che si esprime con lo stato che il gioco ha già (un oggetto, un PNG, un bit «del mondo»). **Consigliata**: costo S e nessun file del gioco riscritto.
- (b) In più un libro riscritto fra le sessioni in `BOOK.DAT`, letto anche nell'originale. Prima una prova S in scratch (era la D45 della F6), poi M.
- (c) Battute nuove nei dialoghi per ogni giocatore, con una build per giocatore.

FINE
