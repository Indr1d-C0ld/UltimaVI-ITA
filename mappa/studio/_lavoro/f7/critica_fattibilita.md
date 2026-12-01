# Critica della prima stesura della F7: fattibilità, ordine e collaudo

*15 ottobre 2026 · su `mappa/studio/PROGETTO_F7.md` (prima stesura, 787 righe) · Ultima VI in italiano (`/data/claude/ultima6`)*

> **Che cosa ho fatto.** **Non ho modificato niente** fuori da questo file. Non ho lanciato giochi né servizi. Ho fatto solo letture. La mia cartella di scratch (`scratchpad/f7/critica-fattibilita`) è vuota. Ho riaperto il web una volta sola, per la documentazione di Python (fonti in fondo).
>
> **Come leggere.** I rilievi sono numerati: **G** gravi, **M** medi, **L** lievi. Ognuno dice *dove* (sezione e riga di `PROGETTO_F7.md`), *perché* (con la fonte) e *che cosa propongo*. Distinguo ciò che ho **letto** nel codice da ciò che **deduco**. Le abbreviazioni sono quelle di `PROGETTO_F7.md` (r. 60-68): `N:`, `L:`, `SV:`, `W:`, `f6/`, `f7/`. Impegno: S = una sessione, M = da due a quattro, L = un lavoro lungo.

---

## 1. Il giudizio in breve

**La direzione regge.** Le Britannie sorelle, con la Sala fuori dal gioco e il motore com'è, si possono fare. Non chiedono niente che il codice non permetta. Le affermazioni sul motore sono quasi tutte esatte (§2).

**Ma la parte con gli amici poggia su un pezzo che il documento non nomina.** Oggi le «notizie» (traguardi, imprese, reazioni) le calcola il cronista. Il cronista legge `vivo.json`, la coda e i dati del sito, e gira solo su Linux. Per un amico che gioca sul suo PC, soprattutto su Windows o nell'originale, nessuno calcola le notizie: G1. La staffetta ha lo stesso problema in forma più acuta, perché vuole una cronaca sola scritta da più persone, mentre la D14 (a) dà a ognuno la sua: G2.

**Le stime sono basse,** come già nella F6 (`mappa/studio/PROGETTO_F6.md:1353`). Per la prima parte stimo **da 25 a 41 sessioni**, non da 14 a 28 (§4).

**L'ordine va ritoccato in quattro punti.** Le prove che decidono la Britannia condivisa (P5-P7) vanno prima del punto di scelta, non dentro la F7.7. La staffetta di prova (P12) può andare prima di tutto, perché aiuta a decidere la D1. Il lanciatore senza schermo e un lanciatore per più spazi servono già nella F7.0, per collaudare. Il campo `giocatore` della testata serve solo dalla staffetta: spostato nella F7.3, la F7.1 non tocca il motore (§5).

**Collaudo.** Oggi non si possono far girare più istanze in locale senza un lavoro in più. E per la Sala manca un banco di prova che non passi da `/etc` (M5, §6).

**Niente della F5-F6 si rompe**, se si seguono le proposte. Ma la F7.1 (il campo della testata) e la F7.4 (bardo, eco, fuoco fatuo) ricompilano la ScummVM con cui l'utente gioca davvero. Ogni passo deve quindi rifare i banchi della F6 (L4).

---

## 2. Le righe controllate

### 2.1 Esatte (lette oggi, 15/10/2026)

| Affermazione di `PROGETTO_F7.md` | Riga del doc | Che cosa c'è nel codice |
|---|---|---|
| un solo `Game` statico | 82 | `N:core/game.h:78` `static Game *game;`, `:314-316` `get_game()` |
| disegno e simulazione nello stesso ciclo | 82 | `N:core/game.cpp:611-648`: `event->update()`, `moveActors()`, `Display()`, `telemetry_update`, `live_state_update` |
| gli attori agiscono entro 0x27 caselle dal riquadro del giocatore | 83 | `L:actor.lua:2052-2066` |
| le uova si spengono a 20 caselle | 83 | `N:core/egg_manager.cpp:120-133` |
| il modo «comando» passa il turno al compagno | 84 | `L:actor.lua:2125-2131` (`player_set_actor(selected_actor)`); `N:core/party.cpp:597-613` |
| al più 8 membri | 84 | `N:core/party.h:151-153` |
| `pushEvent` | 85 | `SV:common/events.h:498` |
| ENet acceso, libcurl spento | 86 | `SV:config.mk:74` `USE_ENET = 1`, `:108` `# USE_LIBCURL = 1` |
| il carico controlla tutti i 64+5 blocchi e `OBJLIST` prima di toccare il mondo | 212 | `N:save/save_game.cpp:206-241` |
| il karma è uno | 95 | `N:core/player.h:56` |
| il furto costa karma a chi lo commette | 95 | `L:actor.lua:2471-2473` |
| KAL LOR e il ritorno al trono | 287 | `L:actor.lua:3928-3974` |
| il Codex sparisce e il gioco si chiude | 139 | `N:usecode/u6_usecode.cpp:922-962` |
| un orologio solo per le lune | 91 | `N:usecode/u6_usecode.cpp:154-175` (`moongate_stone_now`) |
| le agende si rifanno dall'ora | 137 | `N:actors/actor_manager.cpp:331` `updateSchedules()` |
| il diario in gioco ha la sua cartella | 242 | `N:misc/journal.cpp:69-90` |
| `BOOK.DAT` aperto all'avvio | 238 | `N:core/book.cpp:39-48`. Precisione: l'indice si legge all'avvio, i libri si leggono dal file aperto a ogni lettura (`N:files/u6_lib_n.cpp:128-152`). Un file sostituito per rinomina non si vede. Un file riscritto sul posto, a gioco acceso, darebbe dati sbagliati. Quindi è giusto scriverlo solo a gioco chiuso (r. 238). |
| il tempo reale in `events.cpp` | 277 | `N:core/events.cpp:175-178` (`time_queue` con `get_ticks()`) |
| una password, quella di Ezine | 93 | `W:.htaccess:11-14` |
| le scritture difese da `X-Richiesta` | 93 | `W:api.php:20-23`; `vivo.json` a `:30` |
| il lucchetto del cronista | 93 | `mappa/cronista.py:4704-4712` |
| la partita si riconosce dal nome | 93 | `mappa/cronista.py:721-726`, `:1331-1336`; tabella `partite` senza il giocatore a `:446-451` |
| i processi di randolph non si fidano degli appunti | 116 | `mappa/cronista.py:480-490` (`O_NOFOLLOW`, `O_DIRECTORY`) |
| `pubblica.sh` salva solo `privato/` | 166 | `mappa/pubblica.sh:22-26` |
| la colonna c'è su 25 passi su 184 | 141 | `W:dati/catalogo.json`: 184 passi, 159 senza `stato_di`, 20 «giocatore», 5 «mondo» (contati oggi) |
| HSTS `max-age=0` | 466 | `/etc/apache2/sites-enabled/000-default-le-ssl.conf:212` (letto) |
| x11vnc sulla 5900 con `-shared -forever` | 465 | il processo c'è (`ps`); ha anche una password, `-rfbauth` |
| Argon2id, limiti ai tentativi, biglietto HMAC, WebSocket su 127.0.0.1 | 159, 283 | `/data/claude/Atlantik/src/Auth/Auth.php:126-132`; `src/Core/RateLimiter.php:17`; `/data/claude/Termoclino/docs/PROTOCOLLO.md:12-17`; `deploy/apache-termoclino.conf:19-22` |
| righe del C++ di Nuvie | 352 | 107 376 righe, contate oggi |

### 2.2 Da correggere

| Riga del doc | Che cosa dice | Che cosa c'è | Peso |
|---|---|---|---|
| 190 | `mappa/salvataggi.py` «è Python puro» | importa `fcntl` (`:39`), lo usa a `:216` e `:435`, apre i file con `O_NOFOLLOW` (`:115`). Su Windows non si importa nemmeno (§3, G1) | **grave**, è parte di G1 |
| 163 | la testata a `N:misc/telemetry.cpp:233-236` | lì c'è `avatar_name()`; la testata si scrive a `:474-476` | lieve |
| 82 | «1004 chiamate `Game::get_game()`» | oggi `grep` ne conta 1035 (forse un altro modo di contare) | lieve |
| 242 | 17 caratteri per riga a `mappa/cronista.py:3724-3733` | lì ci sono le 8 righe del canto (`:3727`); i 17 caratteri sono `LARGHEZZA_DIARIO`, `:417` | lieve |
| 277 | il seme dei numeri casuali a `SV:common/random.cpp:43-44` | è il seme di ScummVM. Ma i Lua usano `math.random`, che chiama `rand()` della libreria C (`SV:common/lua/lmathlib.cpp:185-188`), seminato da `NUVIE_RAND()` (`N:script/script.cpp:938-950`). Fra Linux e Windows `rand()` è diverso (dedotto): passi in comune o una ripetizione da telemetria non tornerebbero fra sistemi diversi | lieve qui (la strada è già scartata); vale per la D31 (b) |

Il campione riletto dalla stesura (r. 58) torna tutto.

---

## 3. I rilievi

### Gravi

**G1. Chi calcola le notizie di un amico che gioca sul suo PC?**

*Dove.* §3.2 «Gli amici», r. 180 (il sincronizzatore «manda alla Sala solo le notizie scelte») e r. 190 (Windows); §3.1, r. 162 (il pubblicatore «per un amico sarà parte del sincronizzatore»); roadmap F7.2, r. 404; prova P3, r. 379.

*Perché.* Una notizia oggi non esiste da sola. Sono righe della `cronaca.sqlite` che scrive il cronista, e il cronista le ricava da tre cose: lo stato dal vivo (`vivo.json`), la coda del registro e i dati del sito (`mappa/cronista.py:141-162`; legge `W:dati/catalogo.json`, `traguardi_nuovi.json`, `indizi.json`, `reazioni.json`, `bestiario.json`: `cronista.py:9`, `:179`, `:185`, `:4245`). Il documento dice che cosa manda il sincronizzatore, ma non chi calcola ciò che manda. Le tre strade possibili hanno tutte un ostacolo.

1. **Il cronista sul PC dell'amico.** Su Windows non parte. Importa `fcntl` (`cronista.py:216`); lui, `registro.py` e `salvataggi.py` aprono file e cartelle con `O_NOFOLLOW`, `O_DIRECTORY` e `dir_fd` (`cronista.py:482-488`; `registro.py:661`, `:695`, `:741`). Secondo la documentazione di Python, `fcntl` è «Availability: Unix» e `O_NOFOLLOW`, `O_DIRECTORY`, `O_CLOEXEC` sono «only available on Unix» (fonti in fondo; consultate oggi). Anche su Linux il cronista vuole i dati del sito, che contengono testi e nomi tratti da Origin. Quindi a un amico andrebbe dato il portale privato, non solo la build. È un altro pezzo del vincolo, da far decidere all'utente (D11).
2. **L'originale sul PC dell'amico.** Restano i `SAVEGAME`. La P3 («se `SAVEGAME` si legge da Python su Windows») prova la parte facile, non questa.
3. **Il cronista sul server, per ogni amico.** Il sincronizzatore manda `vivo.json` e i segmenti, e il cronista dell'amico gira su Balthasar. È proprio ciò che la D15 (a) rimanda, «perché il suo cronista leggerebbe sul server dati non fidati» (r. 578). Si fa, ma in un contenitore e con i controlli della regola 7.

*Proposta.*
- Dirlo nel §3.2 e farne una decisione apposta prima della F7.2: «dove gira il cronista di un amico». Consiglio la strada 3: un cronista per amico, in un contenitore senza rete, che legge solo ciò che il sincronizzatore ha portato, misurato e controllato. La D15 diventa: «niente *pagine* personali all'inizio, ma un cronista per amico sul server, chiuso». Il sincronizzatore resta piccolo: copia file, non calcola.
- Per l'originale su Windows: all'inizio notizie solo ai salvataggi, da uno strumento nuovo che fa uno stato ridotto da `SAVEGAME`, partendo dal lettore di `banco.py`. (dedotto; M a parte). Oppure dire chiaro che l'originale su Windows, all'inizio, porta nella Sala solo la partita e non le notizie.
- Riscrivere la P3 come «la catena intera su Windows»: gioco, sincronizzatore, invio, cronista sul server. Va provata almeno sotto Wine (L6).
- La F7.2 sale da 3-8 a **5-10** sessioni (§4).

**G2. La staffetta non ha una cronaca sola.**

*Dove.* §3.3 «La staffetta», r. 205 («la cronaca dell'Avatar diventa un libro a più mani»), r. 219 («Nel cronista: niente di nuovo… i rami bastano»), r. 221 (S-M, 1-3); D14 (a), r. 573; D15 (a), r. 578; roadmap F7.3, r. 405.

*Perché.* Con la D14 (a) ogni giocatore ha il suo spazio, e quindi la sua `cronaca.sqlite`. Nella staffetta il capitolo di Elena finirebbe nella cronaca di Elena, quello di Rinaldo nella sua. Ogni cronista riconosce la partita dal nome dell'Avatar fra le *sue* partite (`cronista.py:1331-1336`; `registro.py:34-46`). Gli id delle partite sono locali (`cronista.py:447`, `AUTOINCREMENT`). I rami e la regola «chi ricarica non cancella il capitolo di un altro» valgono solo dentro una cronaca: un caricamento di Elena non si vede nell'albero dei rami di Rinaldo. «I rami bastano» è vero solo se tutti i capitoli arrivano nella **stessa** cronaca. Questo vuol dire uno spazio della staffetta sul server, nutrito dai segmenti e dagli stati di tutti. Ma un cronista sul server con dati che vengono da fuori è la cosa che la D15 (a) rimanda. E per chi gioca il suo capitolo nell'originale su Windows non arriva nessun evento (G1). Il campo `giocatore` della testata (r. 163, 213), del resto, serve proprio e solo qui. Nelle Britannie sorelle chi gioca lo dice già il gettone del sincronizzatore.

*Proposta.*
- Nel §3.3: «la staffetta ha un suo spazio sul server, con un cronista in un contenitore; i capitoli arrivano come segmenti e stati, controllati». È la stessa macchina di G1 (strada 3), quindi conviene farla una volta sola, nella F7.2, e riusarla.
- Spostare il campo `giocatore` della testata dalla F7.1 alla F7.3 (anche L3).
- La F7.3 sale da 1-3 a **3-5** sessioni, se si appoggia alla macchina di G1. Senza, è M-L.

### Medi

**M1. Le stime sono basse.**

*Dove.* §1, r. 30; §3.1, r. 168; §3.4, r. 246; roadmap, r. 402-413.

*Perché.* Conto i pezzi che le schede stesse elencano.
- **F7.1** (4-7). Il Core copiato e adattato, inviti e pagine dell'account: M. La base e `u6f7.conf`, coi comandi all'utente: S. Il pubblicatore, che deve anche seguire i ritiri (M6): M. Gli Annali con lo spoiler per persona (D18), che vogliono il catalogo e i livelli di spoiler dentro la Sala (M7): M. Albo e pianificatore delle lune: S-M. Backup della Sala con la prova di ripristino: S. Il banco di prova della Sala (M5): S. Sono **da 6 a 9**.
- **F7.2** (3-8). Sincronizzatore, kit e P1, ScummVM per Windows (SDL2 per mingw, la nostra patch, il collaudo), il cronista per amico nel contenitore (G1): **da 5 a 10**.
- **F7.3** (1-3): **da 3 a 5** (G2).
- **F7.4** (4-7, «in tutto»). Le parti della stessa scheda sommano di più: canto 1-2, libro dei viandanti 1-2, diario 1, eco 2-3 (modulo nuovo, aggancio all'entrata nei luoghi, purista, patch), fuoco fatuo 2-3 (listato, traduzione, i due motori, il limite originale), libro originale 1 + 2, il ricevitore delle notizie (M7) 1. Sono **da 11 a 15** se si fa tutto. Restano 4-7 solo con un sottoinsieme: il canto, il libro sul sito, il diario.
- La F6 aveva lo stesso difetto: «alcune stime dei passi erano basse rispetto alla scala» (`mappa/studio/PROGETTO_F6.md:1353`).

*Proposta.* Riscrivere il totale come al §4: la prima parte **da 25 a 41**, oppure **da 20 a 33** con la F7.4 ridotta. Dividere la F7.4 in due passi: **F7.4a** (canto, libro sul sito, diario, ricevitore; da 4 a 6) e **F7.4b** (eco, fuoco fatuo, libro originale; da 6 a 9). La F7.4b va al punto di scelta, perché tocca il motore e i dialoghi.

**M3. Il telecomando non sa chi preme il tasto.**

*Dove.* §3.6, tabella, r. 275 («un filtro che lascia passare solo i tasti di chi ha il turno, dalla coda degli eventi»); «Come», r. 283; «Dove nel codice», r. 289; P13, r. 389.

*Perché.* «Al tavolo» manda la tastiera di tutti, dal VNC, nello stesso schermo X. Di lì a SDL, e di lì alla coda letta da `Events::update` (`N:core/events.cpp:188`, `pollEvent`). Il motore riceve un tasto, non sa chi l'ha premuto. Un filtro nel motore non può separare Marco dall'ospite, se arrivano tutti e due dal VNC. Servono tre cose: gli amici col VNC **in sola visione**; un canale suo per i tasti di ogni amico (dalla pagina, col WebSocket, a un servizio, a un canale locale verso il motore); e un'uscita che dica alla pagina di chi è il turno. Il turno passa in `L:actor.lua:2125-2131`, e oggi non lo dice a nessuno. `pushEvent` (r. 85) mette il tasto nella coda, ma non risolve il «chi».

*Proposta.* Riscrivere la riga della tabella e il «Come»: VNC in sola visione per gli amici; tasti degli amici per un canale con l'identità; il turno corrente scritto in `vivo.json` (o nel canale). La P13 deve provare anche questo: un tasto «di Marco» fuori dal suo turno viene scartato, un tasto dal VNC dell'ospite passa. L'impegno resta M, ma più vicino a 3-4 che a 2.

**M4. L'ordine delle prove e una decisione fuori posto.**

*Dove.* Roadmap: F7.0, r. 402 («il lanciatore senza schermo, se D8 (a)»); punto di scelta, r. 407; F7.7, r. 410 («le prove P5-P7»); «in parallelo», r. 420; «Quando servono», r. 480 (D8 al punto di scelta); P12, r. 388 («prima di F7.3»).

*Perché.*
- P5 (comporre), P6 (fondere) e P7 (gli array) dicono se la Britannia condivisa si fa e quanto costa. Stanno però *dentro* la F7.7, che viene dopo il punto di scelta. Il punto di scelta vuole decidere «con i numeri in mano» (r. 145), e quei numeri vengono da lì.
- La F7.0 fa il lanciatore «se D8 (a)», ma la D8 si decide al punto di scelta. Il lanciatore serve molto prima: per la P13, per le istanze in locale (M5), per caricare in un recinto i salvataggi degli altri (M9).
- La P12 (una staffetta a due, su una copia, con un amico vero) non chiede niente della Sala: basta un amico a casa dell'utente. Dice se la forma piace, cioè aiuta a rispondere alla D1.

*Proposta.* Spostare la D8 fra le «prima di tutto» e il lanciatore nella F7.0 senza condizione (S). Mettere P5, P6, P7 e P9a **prima del punto di scelta**, come lavoro di prova in scratch che si può fare in parallelo dopo la F7.1. Proporre la P12 **prima della F7.1**, come prova facoltativa per la D1.

**M5. Più istanze in locale: i lanciatori di oggi non lo permettono, e la Sala non ha un banco di prova.**

*Dove.* §3.1, r. 161; §5, r. 398; §2.3, regola 13, r. 126.

*Perché.*
- `ritratti.py applica` riscrive i `PORTRAIT.*` di `build/ul6` prima di giocare (`gioca.sh:7-8`). I salvataggi di ScummVM vanno nella cartella di serie, salvo `SCUMMVM_SAVEPATH`. Un secondo spazio in ScummVM, per un secondo Avatar dell'utente o per provare la staffetta, dividerebbe i salvataggi e gli slot col primo.
- Farne il lanciatore degli spazi è un lavoro che la roadmap non conta.
- La Sala si prova solo dopo l'installazione con `sudo` (`u6f7.conf`, la cartella in `/data/html/`, la base). Prima non c'è un posto dove collaudarla. Le immagini `httpd:2.4` e `mariadb:11` ci sono già in locale (`docker images`), e Termoclino ha usato un MariaDB in Docker di prova (`PROGETTO_F7.md:599`).

*Proposta.* Nella F7.0:
- un **lanciatore degli spazi**: una copia del gioco, il suo `privato/`, il suo `SCUMMVM_SAVEPATH`, `--config`, XDG e le variabili `U6_*` suoi;
- il **lanciatore senza schermo** (M4);
- un **banco della Sala** in Docker, solo su 127.0.0.1, coi due spazi di prova e un «amico finto» (un sincronizzatore su una copia), chiuso per PID a fine prova.

Ogni passo da F7.1 in poi si collauda lì, con almeno due istanze, prima dei comandi all'utente. Costo: da S a M in più nella F7.0, che sale a 3-5.

**M6. Le notizie pubblicate possono cambiare.**

*Dove.* §3.1, r. 162 (il pubblicatore «manda alla Sala solo i tipi di notizia scelti»); regola 12, r. 125.

*Perché.* La cronaca non cresce soltanto. Un caricamento abbandona gli eventi successivi al punto caricato, nella lettura «la storia» (`mappa/studio/PROGETTO_F5.md:282-285`). Il sito può chiedere «nuova», «dividi», «unisci», e le righe passano da una partita all'altra (`mappa/registro.py:58-62`). Un traguardo già mostrato agli amici può quindi sparire o cambiare partita. Gli id delle partite sono locali (`cronista.py:447`). E un invio ripetuto, per una rete che cade, non deve contare due volte: è la lezione di Piazza Pulita sulle «file» (`/data/claude/PiazzaPulita/README.md:420-431`).

*Proposta.* Il pubblicatore fa da **specchio**, non da posta: ogni notizia ha un id stabile (spazio, id della partita locale, id dell'evento); la Sala la inserisce o la aggiorna; il pubblicatore manda anche i ritiri. La Sala mostra una notizia ritirata come ritirata, o non la mostra più. Da scrivere nel §3.1 e nella D39.

**M7. Come arrivano nello spazio le notizie degli altri, e con quali dati si leggono.**

*Dove.* §3.4 «Come», r. 242 («Il cronista dello spazio riceve dalla Sala le notizie degli altri»); regola 4, r. 117 («chi legge la vede scritta coi dati privati del portale»); D15 (a), r. 578.

*Perché.*
- Il documento non dice per quale strada. La Sala è PHP, cioè Apache, e Apache scrive solo in `privato/appunti/` (`W:api.php:28-29`; regola 3, r. 116), di cui i processi di randolph non si fidano. Se la Sala scrivesse le notizie nello spazio, romperebbe la regola. Se il cronista le prendesse da sé, il cronista avrebbe la rete.
- La regola 4 vuole che chi legge componga la notizia «coi dati privati del portale». Ma con la D15 (a) gli amici il portale non l'hanno: le notizie la Sala le compone per loro. Quindi la Sala deve avere i dati (nomi, luoghi, passi, livelli di spoiler) e mostrarli agli amici. È accettabile, perché la Sala è privata, ma va scritto. Oggi la regola 4 sembra dire il contrario.

*Proposta.*
- Un **ricevitore**, programma di randolph separato dal cronista, che legge dalla Sala per HTTPS (o dalla base, per l'utente su Balthasar), controlla misure e schema (regola 7) e scrive un file di randolph nello spazio. Il cronista lo legge come oggi legge la coda. Senza rete il cronista lavora come oggi. Va nella F7.4a, S-M.
- Riscrivere la regola 4: «al server dalla rete solo numeri; la Sala li compone coi dati del portale, che tiene in copia privata, e li mostra solo a chi ha l'account».

**M8. Nessuno sa con quale build si gioca.**

*Dove.* §3.3, r. 215 («un motore solo… e la stessa build»); §3.2, r. 183 (il kit); F7.4, r. 406 (il fuoco fatuo cambia i dialoghi).

*Perché.* La testata dice il motore, non la versione (`N:misc/telemetry.cpp:474-476`: `"motore":"ScummVM"`). Il catalogo ha solo `"versione": 1`. Quando la F7.4 cambia `CONVERSE.B` per il fuoco fatuo, i kit degli amici restano indietro. Un salvataggio della staffetta può passare fra due build diverse. Una notizia di un passo nuovo può arrivare a una Sala che non lo conosce, o al contrario. La F6 l'aveva visto per la campagna: `gioco/` non è allineato alla build della F6.8 (`PROGETTO_F6.md:1667`).

*Proposta.* Un'**impronta della build** scritta in `vivo.json`, nella testata e in ogni invio. La Sala la confronta: nella staffetta rifiuta il passaggio fra build diverse, finché non si aggiorna; nelle notizie usa i dati della versione giusta. Dove: F7.0 o F7.1, S.

**M9. Salvataggi di altri caricati dai processi di randolph, e dove li mette Apache.**

*Dove.* §3.3, r. 212 (il salvataggio passa dalla Sala, si controlla); regola 7, r. 120; vincolo «Apache scrive solo in `privato/appunti/`» (r. 116).

*Perché.*
- Nella staffetta un `SAVEGAME` fatto sul PC di un amico lo carica poi il motore del giocatore dopo. I controlli del §3.3 sono di forma: numero dei blocchi, misura di `OBJLIST` (`N:save/save_game.cpp:206-241`). Il caricatore C++ prende i campi come sono (`N:core/obj_manager.cpp:1496-1534`). Un file guasto, anche senza malizia, è un ingresso non fidato in un programma in C++ (dedotto; nessuna prova fatta).
- Il documento non dice dove Apache tiene i file che arrivano. Se li scrive in una cartella sua, fuori da `privato/appunti/`, il vincolo va esteso.

*Proposta.* I file che arrivano stanno nella base MariaDB, non in cartelle scritte da Apache. Un salvataggio d'altri si apre prima nel lanciatore senza schermo, in un contenitore senza rete. Lì si carica, si risalva e si confronta. Solo dopo va al giocatore. È la stessa idea della F6.8 «il motore normalizza» (r. 345). Da scrivere nel §3.3 e nella regola 7.

**M10. Il kit non è «inutile senza la copia».**

*Dove.* §3.2, r. 183; D11 (a), r. 553 («contiene differenze rispetto ai file originali, inutili senza la copia»).

*Perché.* Una differenza dei dialoghi porta con sé i byte nuovi, cioè la traduzione. Senza la copia non si gioca, ma la traduzione si legge (dedotto dal modo in cui si fa una differenza; non provato). E per ScummVM il kit contiene file interi, non differenze: `u6it_msg.tab` e `u6it_cut.tab`, con i testi del motore e delle scene, cioè introduzione e finale (`tools/README.md:26-27`, `:126-137`); `scummvm-it/dati/ultima.dat`, coi nostri Lua. La protezione, in pratica, è l'account, non la forma del kit.

*Proposta.* Scriverlo con onestà nella D11, perché è una scelta dell'utente sul suo vincolo: «il kit, letto da solo, contiene la traduzione; ciò che lo protegge è che si scarica solo con l'account, e il controllo delle impronte prima di applicarsi». Non è un parere di diritto. Lasciare la (d), la build costruita sul server dalla copia dell'amico, come alternativa più stretta.

**M11. La Britannia condivisa a turni: uno per volta per tutti, e i caricamenti.**

*Dove.* §3.7, r. 314 («un giocatore per volta in un mondo, col lucchetto»), r. 315 (separare); D31 (a), r. 676 («fusione a tre vie… un solo giocatore per volta… con un lucchetto»); §6, r. 460.

*Perché.*
- Con il lucchetto per tutta la sessione, mentre uno gioca **gli altri non giocano affatto**: il mondo è uno. Per chi gioca la sera alla stessa ora è quasi una staffetta di mondi. Il documento non lo dice all'utente.
- Con il lucchetto la fusione a tre vie non serve: la base è il mondo di adesso, basta un confronto a due. La fusione a tre vie serve se due giocano **insieme** su copie dello stesso mondo, e allora ci sono i conflitti. Le due cose vanno scelte, non sommate.
- Un client che sparisce tiene il lucchetto: serve una scadenza, come per la staffetta (r. 211).
- Un caricamento di un vecchio salvataggio di ScummVM, di una sessione di prima, riporterebbe indietro il mondo degli altri. La separazione lo prenderebbe per una montagna di differenze. Il §6 (r. 460) vede il problema, ma il §3.7 non dà il rimedio.
- Nell'originale il numero di oggetti in memoria potrebbe avere un tetto. Un mondo comune che accumula oggetti posati (la lezione di Ultima Online, r. 321) potrebbe superarlo. Le ricerche non ne parlano: è una mia deduzione, **da provare**.

*Proposta.* Nella D31 due opzioni chiare: (a) lucchetto con scadenza, base = il mondo all'inizio della sessione, confronto a due; (b) sessioni insieme su copie, fusione a tre vie coi conflitti decisi dalla Sala. In tutte e due, nella sessione condivisa vale solo il salvataggio composto. Gli slot vecchi non si caricano, e il separatore rifiuta una sessione con un `caricamento` che non viene dalla base (gli eventi del registro lo dicono: `registro.py:34-62`). Aggiungere alla P5 «quanti oggetti regge l'originale in un blocco e attorno al giocatore».

### Lievi

**L1. Le righe da correggere** sono al §2.2.

**L2. «Due Britannie una accanto all'altra» alla fine della F7.1** (r. 28, r. 172). La cronaca del portale ha zero partite (`PROGETTO_F6.md:1688`; r. 433). La Sala mostrerebbe dunque una Britannia e uno spazio vuoto, salvo che l'utente giochi prima. Dirlo, o proporre un secondo Avatar dell'utente nel lanciatore degli spazi (M5).

**L3. Il campo `giocatore` nella F7.3** (r. 163, r. 403). Spostato lì (G2), la F7.1 non tocca il motore: niente ricompilazione, niente banco del motore, la ScummVM dell'utente resta quella della F6.8.

**L4. Il collaudo di non regressione, passo per passo** (r. 398, r. 418). Il documento lo dice solo per il cronista, nella nota sul parallelo. Ogni riga della roadmap che tocca cronista, motore o dialoghi deve rifare i banchi della F6: il banco del cronista (2271 controlli, `PROGETTO_F6.md:1311`; `f6/prove/f61/cronista/banco_cronista.py`), `tools/test_u6interp.py`, `tools/test_build.py`, il confronto della F6.8 (`f6/prove/f68/motore-b/confronta.py`), `citazioni_ferme.py` (`PROGETTO_F6.md:1660`). Aggiungere una colonna «Si collauda così» alla tabella del §5 (proposta al §6).

**L5. I servizi che restano accesi.** Il pubblicatore, il ricevitore, il cronista per amico, e per il tavolo guacd o il WebSocket. Va detto per ognuno come gira: dal crontab dell'utente, che non chiede `sudo`, o come servizio systemd, coi comandi all'utente come per Termoclino. Nelle prove, niente resta acceso.

**L6. Il sistema degli amici non è noto** (r. 191, D9-D10). Il documento dà per scontato Windows. La D9 dovrebbe chiederlo: Windows, Linux, Mac? Per collaudare in locale la parte Windows, su Balthasar ci sono le immagini `dukelan-mingw:trixie` e `dukelan-wine:trixie` (create il 9/10/2026, da un altro lavoro dell'utente). Potrebbero servire a compilare la ScummVM per Windows e a provare il sincronizzatore sotto Wine. Non le adotto senza chiedere («una sessione, un progetto»). Python per Windows e SDL2 per mingw sono download che chiedono il permesso.

**L7. Gli inviti.** Il Core porta `Mailer` e `Posta`, con l'iscrizione confermata per e-mail (`/data/claude/OrangeRoad/README.md:522-523`). Per la Sala basta un collegamento d'invito monouso, senza e-mail. Oppure si riusa Brevo come gli altri giochi. Da dire nella D13.

**L8. SQLite.** La cronaca della campagna è in modo `delete` (letto oggi) e il cronista aspetta al più 10 secondi (`cronista.py:932`). Pubblicatore e backup devono tenere corte le letture: la copia coerente si fa a passi, con l'API di backup.

**L9. La pubblicazione della Sala** vuole un suo script come `pubblica.sh`, che non cancelli con `--delete` i dati della Sala (`mappa/pubblica.sh:22-26` è il modello).

**L10. Le sigle.** P8 e D21 esistono già nella F6, e stanno anche nei commenti del codice (`N:usecode/u6_usecode.cpp:152-153`: «test P8, decision D21a»). Nella F7 conviene scriverle con la fase davanti (F7-P8, F7-D21) nei commenti e nei file di prova.

---

## 4. Le stime rifatte

| Passo | Doc | Proposta | Perché |
|---|---|---|---|
| F7.0 | 2-3 | **3-5** | in più il lanciatore degli spazi, il lanciatore senza schermo e il banco della Sala (M4, M5), l'impronta della build (M8) |
| F7.1 | 4-7 | **6-9** | Core, base, pubblicatore come specchio (M6), Annali con lo spoiler e i dati in copia (M7), backup e prova di ripristino; senza il motore (L3) |
| F7.2 | 3-8 | **5-10** | in più il cronista per amico nel contenitore (G1), la catena su Windows (P3 rifatta) |
| F7.3 | 1-3 | **3-5** | lo spazio della staffetta, il recinto dei salvataggi (G2, M9), il campo `giocatore` |
| F7.4a | — | **4-6** | canto, libro dei viandanti sul sito, diario, ricevitore (M7) |
| F7.4b | — | **6-9** | eco, fuoco fatuo, libro nell'originale: al punto di scelta |
| **Prima parte** (F7.0-F7.4a) | 14-28 | **21-35** | con la F7.4b nella prima parte: **27-44** |
| F7.5 + F7.6 | 4-8 | **5-9** | il canale dei tasti con l'identità (M3) |
| F7.7 | 10-20 | **L, da rifare dopo P5, P6, P9a** | il caso «uno per volta» va capito prima (M11) |

Sono stime di massima, come quelle del documento. Vanno rifatte dopo P1, P3 e le prime sessioni della F7.1.

---

## 5. L'ordine che propongo

1. **Subito, prima delle decisioni grandi** (facoltativa): P12, una sera di staffetta su una copia, con un amico a casa. Aiuta la D1.
2. **F7.0.** Backup (D41), `stato_di` (D42), gli aperti della F6 (D44), il lanciatore senza schermo (D8 tolta dal punto di scelta), il lanciatore degli spazi, il banco della Sala, l'impronta della build.
3. **F7.1 senza il motore.** Sala, account, pubblicatore come specchio, Annali, Albo, lune. Collaudata nel banco con due spazi.
4. **Decisione nuova** «dove gira il cronista di un amico» (G1), con P1 e la P3 rifatta.
5. **F7.2.** Sincronizzatore, kit, cronista per amico nel contenitore, ScummVM per Windows se serve.
6. **F7.3 e F7.4a**, in fila per il cronista. Il campo `giocatore` va nella F7.3.
7. **In parallelo, in scratch:** P5, P6, P7, P9a, P13, P2, P4.
8. **Punto di scelta**, con i numeri delle prove:

Le dipendenze che il documento non scrive: la F7.3 dipende dalla macchina di G1; la F7.4a dipende dal ricevitore (M7); la F7.5 dipende dalla D10 e dalla D11 (dove gioca chi) e da una copia del gioco senza ritratti personali (r. 283; `ritratti.py` lavora su `build/ul6`, `gioca.sh:7-8`); la F7.6 dipende dalla P13 rifatta (M3).

---

## 6. Il collaudo, passo per passo

| Passo | Motori | Istanze in locale | Che cosa si rifà della F5-F6 | Che cosa resta intatto, e come lo si vede |
|---|---|---|---|---|
| F7.0 | — (ScummVM solo per il lanciatore, su copie) | 2 spazi col lanciatore degli spazi; un ripristino del backup in scratch | `test_u6interp.py` (per `NEW` di 0); `citazioni_ferme.py` | `cmp` di `build/ul6`, `md5` del binario, il sito pubblicato non toccato |
| F7.1 | nessuno (L3) | banco della Sala in Docker, 2 spazi (portale copiato e campagna in sola lettura), 2 account | banco del cronista, se si tocca `registro.py` | il cronista e `api.php` uguali al byte; `gioca.sh` gioca |
| F7.2 | ScummVM, Linux e Windows (Wine) | 1 spazio dell'utente + 1 «amico finto» con un sincronizzatore su una copia | banco del cronista (il cronista per amico è lo stesso codice) | il portale dell'utente non riceve niente; nessuna porta nuova (`ss -ltn` prima e dopo) |
| F7.4a | ScummVM (diario, canto); originale solo sul sito | 2 spazi che si scambiano notizie | banco del cronista; le prove del canto (`TELEMETRIA.md` §10.7) | la purista: niente di nuovo a comodità spente |
| F7.5-F7.6 | ScummVM nel contenitore | 1 ospite + 2 browser | il confronto della F6.8 (il motore cambia) | il desktop dell'utente mai esposto; VNC solo su 127.0.0.1 |
| F7.7 | i due motori | 2 giocatori + 1 mondo, su copie | banco della F6.0b (i salvataggi scritti si caricano nell'originale) | nessun `SAVEGAME` vero scritto senza la D6 |

---

## 7. Le prove da fare prima di decidere

In ordine di utilità. Tutte su copie, in scratch, con processi propri chiusi per PID e niente porte verso l'esterno.

1. **P3 rifatta: la catena di un amico su Windows** (S-M). Gioco, sincronizzatore, invio al banco della Sala, cronista per amico. Sotto Wine se non c'è un PC Windows (L6). Decide G1.
2. **P1, la copia GOG** (S), com'è nel documento. In più: il controllo delle impronte e l'impronta della build (M8).
4. **P5 e P6 prima del punto di scelta** (M). In più: il tetto degli oggetti nell'originale e un caricamento all'indietro in una sessione composta (M11).
5. **P13 rifatta, il telecomando col «chi»** (S-M). Tasti con l'identità, VNC in sola visione, il turno che esce verso la pagina (M3). Chiede una copia di `scummvm-it` da compilare in scratch, perché `scummvm-it` non si tocca: conto anche il tempo di compilazione.
6. **Un salvataggio guasto** (S). Un `OBJLIST` e qualche `OBJBLK` con valori fuori misura, caricati nel lanciatore senza schermo, in un contenitore. Si vede se il motore rifiuta o cade (M9).
7. **P12, la staffetta di prova** (S), prima della F7.1 se l'utente vuole (M4).
8. **P2 e P4** come nel documento, solo se il dal vivo resta in gioco.

---

## Fonti

**Nel progetto** (righe lette il 15/10/2026): `mappa/studio/PROGETTO_F7.md` (tutto); `mappa/studio/PROGETTO_F6.md:9`, `:69`, `:142`, `:152`, `:849`, `:855`, `:859`, `:1311`, `:1353`, `:1660-1708`; `mappa/studio/PROGETTO_F5.md:236`, `:282-285`, `:1055`, `:1143`, `:1176`; `mappa/studio/TELEMETRIA.md:67`, `:98-99`, `:469`, `:589`; `mappa/LEGGIMI.md:1-15`, `:50-54`; `mappa/cronista.py:9`, `:141-162`, `:176`, `:215-237`, `:417`, `:446-451`, `:480-490`, `:719-728`, `:932`, `:1331-1336`, `:3722-3735`, `:4700-4714`; `mappa/registro.py:7-82`, `:183-196`, `:363-409`, `:471`, `:661-750`; `mappa/salvataggi.py:35-44`, `:113-139`, `:216`, `:230-266`, `:435`; `mappa/pubblica.sh:20-28`; `W:.htaccess:9-15`; `W:api.php:18-32`, `:148`, `:3183-3190`; `W:condivisa.php:10-15`; `W:dati/catalogo.json` (contato); `gioca.sh:1-45`; `tools/u6it.py:30`, `:197-232`, `:446-462`, `:557-566`; `tools/README.md:25-40`, `:126-137`; `tools/u6interp.py:18-24`; `tools/scummvm-it.patch` (102 file; nel salvataggio solo la lingua gargoyle, `:8868-9140`); (sola lettura, `immutable=1`); `f7/motore.md:29`, `:251-262`;

**Nel motore** (`scummvm-it`, letti il 15/10/2026): `N:core/game.h:76-80`, `:312-316`, `:426`; `N:core/game.cpp:609-650`; `N:core/player.cpp:180-184`; `N:core/player.h:54-58`; `N:core/egg_manager.cpp:118-135`; `N:core/party.cpp:595-615`; `N:core/party.h:149-155`; `N:core/events.cpp:170-215`; `N:core/obj_manager.cpp:278-282`, `:1494-1536`; `N:core/book.cpp:36-56`; `N:core/timed_event.cpp:550-630`; `N:core/nuvie_defs.h:133-134`; `N:files/u6_lib_n.cpp:41-57`, `:128-152`; `N:usecode/u6_usecode.cpp:152-177`, `:920-964`; `N:save/obj_list.h:26-56`; `N:save/save_game.cpp:95-100`, `:204-243`; `N:actors/actor_manager.cpp:328-333`; `N:misc/telemetry.cpp:65`, `:225-240`, `:465-490`, `:644`; `N:misc/journal.cpp:65-92`; `N:script/script.cpp:935-950`; `L:actor.lua:2050-2068`, `:2123-2133`, `:2469-2475`, `:3926-3976`; `SV:common/events.h:494-500`; `SV:common/random.cpp:40-46`; `SV:common/lua/lmathlib.cpp:180-220`; `SV:config.mk:72-76`, `:106-110`; `SV:backends/fs/windows/windows-fs.cpp:229-230`; `SV:engines/ultima/metaengine.cpp:231`.

**Negli altri giochi dell'utente** (sola lettura): `/data/claude/Atlantik/src/Auth/Auth.php:126-132`; `src/Core/RateLimiter.php:17`; `docs/DESIGN.md:100-105`; `deploy/` (elenco); `/data/claude/Termoclino/docs/PROTOCOLLO.md:10-18`; `deploy/apache-termoclino.conf:17-23`; `/data/claude/OrangeRoad/README.md:519-524`; `/data/claude/PiazzaPulita/README.md:420-431`.

**Sul server** (sola lettura): `/etc/apache2/sites-enabled/000-default-le-ssl.conf:210-213`; `ps` (x11vnc); `docker images` (`httpd:2.4`, `mariadb:11`, `dukelan-mingw:trixie`, `dukelan-wine:trixie`); `nproc` (8), `free` (6 GB disponibili); `cmp` di cinque file fra `mappa/web/` e `/data/html/u6mappa/` (uguali).

**Sul web** (consultate il 15/10/2026):
- https://docs.python.org/3/library/fcntl.html: «Availability: Unix, not WASI» (letto);
- https://docs.python.org/3/library/os.html: `O_NOFOLLOW`, `O_DIRECTORY`, `O_CLOEXEC` «only available on Unix»; `dir_fd` secondo `os.supports_dir_fd` (letto). Che il cronista non parta su Windows è una mia deduzione da queste due pagine: non l'ho provato su Windows.

**Dedotto, non provato:** che una differenza dei dialoghi porti con sé la traduzione leggibile (M10); che `rand()` dia sequenze diverse fra Linux e Windows (§2.2); che un salvataggio guasto possa far cadere il caricatore (M9); che l'originale abbia un tetto agli oggetti in memoria (M11); che le immagini Docker del mingw e di Wine bastino alla ScummVM per Windows (L6).

FINE
