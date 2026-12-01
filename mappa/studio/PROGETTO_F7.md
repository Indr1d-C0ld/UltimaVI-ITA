# Britannia, fase 7: il multigiocatore persistente

*Documento di progetto · terza stesura, rivista dopo tre critiche, 15 ottobre 2026 · Ultima VI in italiano*

> **Accantonato il 15 ottobre 2026.** L'utente ha deciso di accantonare per ora ogni lavoro sul multigiocatore. Questo documento resta come archivio delle ricerche e delle proposte; nessuna decisione è presa e nulla va fatto finché l'utente non lo riapre.
>
> **Stato al 15 ottobre 2026.** Terza stesura, rivista dopo tre critiche. **Nessuna decisione è presa.** Le domande sono 46, al §7: D0, poi da D1 a D47 (i numeri D6 e D7 non sono usati). Sei vanno prese adesso (§1, «Le decisioni»). Quasi tutte hanno la consigliata per prima; la D0 e la D9 no, perché chiedono che cosa vuoi tu e chi gioca con te. Le tre critiche e l'esito di ogni rilievo sono al §8. Nel progetto non è stato toccato nulla: questa revisione ha scritto solo questo documento e `f7/corrispondenze.md`. Non ha fatto prove nel gioco; ha fatto solo letture e qualche misura innocua (§8, in testa). F0-F6 sono fatte e pubblicate; la F6 è chiusa (`mappa/studio/PROGETTO_F6.md:9`).

La F7 è approvata nella roadmap (`mappa/studio/PROGETTO_F5.md:1176`), ma non è mai stata progettata. La richiesta dell'utente è una riga, del 23 settembre 2026: «magari il multiplayer su ambientazione originale ma persistente». Non c'è altro. Chi sono i giocatori, quanti, dove giocano, se insieme dal vivo o a turni: **niente è deciso**. Nemmeno il motore è deciso. La F6.8 dà per scontato che la F7 usi ScummVM (`mappa/studio/PROGETTO_F6.md:1677`, `:1703`), ma è una delle prime cose da decidere, non un fatto.

E prima ancora c'è una parola da chiarire: **«persistente»**. La prima stesura l'aveva letta in un modo solo, «giocare la storia di Ultima VI con altri, con qualcosa che resta». La critica di fedeltà fa notare che la richiesta dice «ambientazione», non «storia», e che gli altri giochi dell'utente su Balthasar sono mondi che ci sono sempre, come Cento Gradini (`/data/claude/OrangeRoad/README.md:3`). Le due letture portano a lavori molto diversi. Per questo il §7 comincia con una domanda nuova, la **D0**, e questa stesura non dà per scontata nessuna delle due.

Questa stesura sostituisce la prima, di 787 righe. Riunisce le sei ricerche del 15 ottobre, scritte in `mappa/studio/_lavoro/f7/`, e le correzioni di tre critiche dello stesso giorno: `critica_fedelta.md` (fedeltà ed esperienza), `critica_fattibilita.md` (fattibilità, ordine e collaudo), `critica_sicurezza.md` (sicurezza, riservatezza e vincoli). Ogni rilievo è stato verificato sui file citati e accolto o respinto: l'elenco, col motivo, è al §8.

---

## 1. Sintesi in una pagina

**Che cosa dicono le ricerche, in cinque punti.**

1. **Ultima VI è costruito attorno a un solo Avatar.** Lord British lo riconosce con una domanda sul Compendio (`src/converse/A005_Lord_British.u6s:17`). I gargoyle aspettano *un* Falso Profeta (`src/converse/B070_Valkadesh.u6s:74-76`). Il finale parla al giocatore in carne e ossa (`L:ending.lua:437-492`). Due Avatar nella stessa storia, nello stesso mondo, sono la contraddizione più grave **se si gioca la storia di Origin** (`f7/fedelta.md`, §1.2). Se si vuole una Britannia senza la trama, la cosa cambia (D0).
2. **Nuvie è fatto per un giocatore solo, in profondità.** C'è un solo `Game` (`N:core/game.h:78`) e un solo `Player`. Il mondo si muove solo attorno a lui (`L:actor.lua:2065-2066`; `N:core/egg_manager.cpp:120-133`). Ma in combattimento il gioco ha già i turni per membro: col modo «comando» tocca a ogni compagno (`L:actor.lua:2125-2131`). È l'aggancio per un amico che guida un compagno (`f7/motore.md`, §1).
3. **Il mondo intero sta in un file** di 140-175 KB, con gli oggetti nel formato originale (`N:core/obj_manager.cpp:280-348`). In una sessione di gioco cambiano 6 blocchi su 69 e 3 byte di flag di dialogo (`f7/motore.md`, §5, prova 3). Passare il mondo costa poco; il difficile sono le regole (`f7/stato.md`).
4. **Il portale è fatto per una persona.** Una sola password, la stessa di Ezine e di Portal (`W:.htaccess:11-14`); `api.php` non sa chi entra; un solo `vivo.json` (`W:api.php:30`), un solo cronista. Ma quasi tutto prende già una cartella (`--sito`, `U6_SITO`, `U6_*`): **uno spazio per giocatore costa poco, una cronaca per tutti costa molto** (`f7/riuso.md`, §0).
5. **Nessuno ha messo la rete in un motore fedele.** Exult no, Nuvie no. I due Ultima a più giocatori che le ricerche hanno trovato, Ultima VI Online (U6O) e Classic Ultima Online, hanno un motore nuovo (`f7/forme.md`, §2; `f7/motore.md`, §4.4). Che sia sempre così è una deduzione.

**La prima domanda: che cosa vuol dire «persistente» (D0).**

- **(a)** Giocare *Ultima VI*, la sua storia, con altri, con qualcosa che resta fra una sera e l'altra.
- **(b)** Una **Britannia che c'è sempre**, dove più persone entrano col loro personaggio, come in Cento Gradini, con la trama di Origin o senza.
- **(c)** Tutte e due, in quest'ordine.

Non la consiglio io: è il senso della tua richiesta. Dico solo i costi. La (a) si comincia con poco, e la prima parte serve anche alla (b). La (b), col motore di Origin, è un lavoro lungo: Nuvie fa vivere il mondo solo attorno a un giocatore (§2.1), e un mondo comune a turni lascia giocare **uno per volta** (§3.7). Una Britannia dove più persone giocano insieme, ognuna dove vuole, chiede un motore nuovo o un gioco nuovo nel portale: anni, o un altro gioco (§3.11).

**La seconda domanda: chi gioca (D9).** Con chi giocheresti (dei nomi, o «nessuno, per ora»); dove sono (nella stessa stanza, nella stessa città, lontani); quando (la stessa sera, o ognuno quando può); con quale sistema (Windows, Linux, Mac). La forma giusta dipende quasi tutta da qui. Se oggi non c'è nessuno, conviene dirlo: allora la F7 utile è la parte per un giocatore solo (F7.0 e F7.1a), e gli account aspettano.

**La proposta, se la D0 è (a) o (c): le Britannie sorelle, a tappe.**

- Ognuno gioca la sua partita, col suo Avatar e la sua copia del gioco. La storia, i dialoghi e il finale restano interi.
- Ciò che è comune sta prima fuori dal gioco: gli **Annali di Britannia**, prima dentro il portale di oggi e poi in una **Sala comune** privata con gli account. Poi entra nel gioco per i canali che ci sono già: il diario col tasto J e il canto di Iolo al bivacco.
- Accanto, la **staffetta**: un solo Avatar, giocato a turno da più persone, con uno spazio comune per la memoria del viaggio e il capitolo finale giocato insieme.
- E, prima di tutto, **lo stesso tavolo**: gli amici in casa, davanti allo stesso schermo, col portale su un secondo schermo. Non costa niente e dice subito se la serata piace.
- Soltanto dopo, a un **punto di scelta** e con i numeri delle prove, si decide se aggiungere il gioco **dal vivo** (prima «al tavolo» dal browser, poi il «telecomando») o una **Britannia condivisa**, cioè un mondo comune con la trama di ciascuno, a gradini.

**Dove giocano gli amici lontani.** Dal browser, su Balthasar (D10, D11). Così la traduzione, che contiene i testi di Origin, non esce mai dal server. Un «kit» da installare sul PC dell'amico è possibile, ma porta fuori la traduzione intera, leggibile: è un allentamento del vincolo, e chiede un sì esplicito dell'utente (D11 b).

**Il motore.** La nostra ScummVM. Il mondo condiviso, se arriva, sta fuori dal motore e passa coi file. La rete la fa un aiutante in Python, come il cronista; si passa solo dalla 443, in HTTPS (§2.3, D2, D5).

**Che cosa si vede presto.** Alla fine della F7.1a l'utente vede gli Annali nel suo portale: la sua partita, e una seconda Britannia **solo se** ne apre una seconda col lanciatore degli spazi (§3.9). Oggi la cronaca del portale ha zero partite (`mappa/studio/PROGETTO_F6.md:1688`). Alla fine della F7.2 gioca il primo amico invitato.

**Che cosa costa** (stima, §5). La prima parte, F7.0-F7.4a: **da 22 a 36 sessioni**. Se non gioca nessun altro: F7.0 e F7.1a, **da 5 a 8**. La seconda parte delle tracce (F7.4b): da 4 a 6. Il dal vivo: da 5 a 9. La Britannia condivisa: un lavoro lungo, da stimare dopo le prove P5 e P6. Una partita dal vivo con due compagnie in due posti diversi dello stesso Nuvie è un lavoro molto lungo, e non la propongo (§3.6).

**Che cosa non si fa** (proposta, D38): la guerra fra giocatori, e mai umani contro gargoyle; il karma in classifica; spezzare il mondo o il tempo agli altri; distribuire i file del gioco. «Un Avatar per storia» (R1) vale se la D0 è (a); se è (b), diventa «un solo Avatar per mondo; gli altri sono cittadini, viandanti, cavalieri di un altro mondo», come Seggallion (`src/converse/B063_Seggallion.u6s:23-27`, `:75`, `:100`).

**Le decisioni** sono 46, al §7. **Sei vanno prese adesso**: D0 (persistente), D9 (chi gioca), D1 (la forma), D2 (il motore), D3 (di chi è il mondo), D41 (il backup). Altre tre servono alla F7.0 e non dipendono dalla forma: D8, D42, D44. Le altre aspettano il passo che le usa (§7, in testa). Se dopo la D0 e la D9 vanno bene tutte le consigliate, basta dirlo; ma ogni consigliata è scritta per reggere da sola. Da quale ricerca o da quale rilievo viene ogni decisione è in `f7/corrispondenze.md`.

---

## Note per la lettura

**Le ricerche**, in `mappa/studio/_lavoro/f7/` (tutte del 15/10/2026, tutte finiscono con «FINE»):

- `motore.md`: che cosa permettono Nuvie e ScummVM, e a che prezzo; tre prove in scratch (`f7/prove/motore/`, con `LEGGIMI.txt`);
- `stato.md`: di che cosa è fatta una partita e di chi è ogni pezzo; misure su copie (`f7/prove/stato/`);
- `forme.md`: i precedenti (U6O, Ultima Online, Demon's Souls, NetHack, la staffetta di Boatmurdered…) e sei modelli concreti, M1-M6;
- `server.md`: dove giocano le persone, come entrano, rete, fiducia, riservatezza, i giochi dell'utente su Balthasar;
- `riuso.md`: che cosa di F4-F6 si riusa, si cambia o si rompe;
- `fedelta.md`: che cosa rende Ultima VI se stesso, i ruoli possibili per un secondo giocatore, nove linee rosse.

**Le critiche**, nella stessa cartella, sulla prima stesura: `critica_fedelta.md` (21 rilievi), `critica_fattibilita.md` (23 rilievi, più 7 righe da correggere), `critica_sicurezza.md` (21 rilievi). L'esito di ciascuno è al §8.

**Dove le ricerche non dicono la stessa cosa**, e come la tratta questa stesura:

- **Come entrano gli amici.** `riuso.md` consiglia un file di password solo del portale (D-R1 a); `server.md` account veri col Core di Atlantik (S1 a). Qui la consigliata è il Core (D13), ma **solo dalla F7.1b**, quando la D9 ha dato un nome: i programmi chiedono gettoni legati a una persona, e un file di password non li dà (`f7/server.md`, §4.1). Il file di password resta l'alternativa più leggera.
- **Uno spazio per giocatore.** `riuso.md` lo vuole per tutti (D-R2 a); `server.md` sconsiglia all'inizio un portale personale per ogni amico (S10 a). Le due cose stanno insieme: i dati sono per spazio (D14), gli amici hanno all'inizio solo la Sala e la loro scheda (D15), e il loro cronista gira sul server, chiuso in un contenitore (D46). La staffetta ha un suo spazio comune (D47).
- **Il primo passo dal vivo.** `motore.md` propone il «telecomando»; `server.md` la forma «al tavolo»; `fedelta.md` stima L l'amico che guida un compagno. Qui sono due gradini dello stesso cammino, preceduti dallo stesso tavolo in casa (D4, D10, §3.6).
- **I nomi delle prove.** `stato.md` e `server.md` usano tutte e due le sigle P-S1…P-S4 per prove diverse. Qui le prove sono rinumerate P1-P16 (§4.2).

**Le sigle nel codice.** P8, D21 e altre sigle esistono già nella F6, e stanno nei commenti del codice (`N:usecode/u6_usecode.cpp:152-153`: «test P8, decision D21a»). In questo documento le sigle restano brevi; **nei commenti del codice e nei file di prova si scrivono con la fase davanti**: F7-P5, F7-D21.

**Come leggere i riferimenti.** Ogni affermazione cita il file e la riga. Le righe le hanno rilette le ricerche e le critiche il 15/10/2026; per questa stesura ho riletto tutte quelle dei rilievi (§8) e un campione delle altre. Il progetto si muove: prima di aprire un passo si rileggono i file, senza fidarsi dei numeri di riga (`mappa/studio/PROGETTO_F6.md:69`). Le fonti web le hanno consultate le ricerche e le critiche il 15/10/2026; io ho riaperto le tre pagine su cui poggiano rilievi della revisione (Fonti). Distinguo ciò che è **letto** da ciò che è **dedotto**; ciò che non si sa senza provare è scritto **da provare**, e le prove sono al §4.

| Abbreviazione | Percorso |
|---|---|
| `N:` | `scummvm-it/engines/ultima/nuvie/` (il motore Nuvie della nostra ScummVM) |
| `L:` | `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/` (gli script Lua) |
| `SV:` | `scummvm-it/` (la nostra ScummVM 2.9.0 con `tools/scummvm-it.patch`) |
| `W:` | `mappa/web/` (il sito) |
| `src/`, `mod/` | i listati dei dialoghi originali e quelli modificati (`src/converse/`, `mod/converse/`) |
| `f6/`, `f7/` | `mappa/studio/_lavoro/f6/`, `mappa/studio/_lavoro/f7/` |
| `scratch` | `/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/` |

**Impegno**: **S** = una sessione di lavoro, **M** = da due a quattro, **L** = un lavoro lungo. Nella roadmap (§5) ogni passo ha anche il numero di sessioni, minimo e massimo.

**Le parole.**

- *Avatar*: il personaggio di chi gioca, l'attore 1. *Partita*: una storia di un Avatar, con i suoi salvataggi.
- *Spazio*: la cartella privata di un giocatore (cronaca, coda, appunti), come `privato/` oggi.
- *Annali di Britannia*: la pagina che mostra, una accanto all'altra, le storie che ciascuno sceglie di mostrare. *Sala comune*: l'area nuova, privata, con un account per persona, dove stanno gli Annali quando arrivano gli amici.
- *Britannie sorelle*: ognuno il suo mondo. *Britannia condivisa*: un mondo comune, con la trama di ciascuno.
- *Staffetta*: un Avatar solo, giocato a turno da più persone, un capitolo ciascuno.
- *Lo stesso tavolo*: gli amici in casa, davanti allo stesso schermo. *«Al tavolo»*: la stessa cosa, ma dal browser, con lo schermo del gioco che arriva da Balthasar. *Telecomando*: ogni amico guida un compagno nei combattimenti, dal suo browser.
- *Cronista*: il programma che oggi trasforma ciò che il gioco scrive in cronaca, traguardi e diario. *Pubblicatore*: il programma nuovo che prende dalla cronaca le sole notizie scelte e le manda agli Annali. *Ricevitore*: il programma nuovo che porta nello spazio di un giocatore le notizie degli altri. *Validatore*: il programma nuovo che controlla i file che arrivano dalla Sala prima che li tocchi qualcun altro.
- *Core*: il nucleo di account, sessioni e lucchetti scritto per Atlantik e riusato negli altri giochi dell'utente.
- *Contenitore*: un programma chiuso in un recinto di Docker, con i soli file e la sola rete che gli si danno.
- *Gettone*: una chiave lunga e casuale che un programma usa al posto della password, e che si può revocare. *Biglietto*: un gettone di un solo uso, che scade in 60 secondi, per aprire lo schermo del tavolo. *HMAC*: il modo di firmare un biglietto perché nessuno lo possa falsificare.
- *VNC*: il modo di mostrare lo schermo di un programma su un altro computer. *WebSocket*: un canale sempre aperto fra la pagina e il server, per lo schermo e i tasti. *Socket Unix*: un canale fra due programmi della stessa macchina, che si apre come un file e ha un padrone.
- *Impronta*: un numero calcolato dal contenuto di un file (SHA-256), che cambia se cambia anche un solo byte.
- *Passi in comune* (in inglese *lockstep*): due motori che fanno gli stessi calcoli in parallelo, sperando che restino uguali.
- *Fusione a tre vie*: mettere insieme due sessioni partite dallo stesso mondo, confrontando ciascuna con la base. *Confronto per insiemi*: guardare quali oggetti ci sono, non in che ordine.
- *XDG*: le cartelle di configurazione e di dati che i programmi di Linux usano di serie.
- *MUD*: un gioco di ruolo multigiocatore a testo.

---
## 2. Le regole comuni della F7

### 2.1 Da dove si parte: i fatti che decidono la forma

**Il motore** (`f7/motore.md`).

- Nuvie ha un solo `Game`, raggiunto da più di mille chiamate `Game::get_game()` (1035 contate il 15/10), e un solo `Player`, che guida un attore alla volta (`N:core/game.h:78`, `:314`; `N:core/player.cpp:182`). Disegno e simulazione stanno nello stesso ciclo (`N:core/game.cpp:611-648`).
- Il mondo vive solo attorno al giocatore: agiscono gli attori del suo livello entro 39 caselle (`L:actor.lua:2052-2054`, `2065-2066`); le uova si schiudono entro 20 caselle (`N:core/egg_manager.cpp:120-133`). **Due giocatori lontani non possono avere due mondi vivi nello stesso Nuvie.** Con la compagnia unita il problema non c'è.
- In combattimento il modo COMMAND è `WT_PLAYER`, e lo scheduler passa il comando a quel compagno (`L:actor.lua:2125-2131`; `N:core/party.cpp:597-613`). Fuori dal combattimento la compagnia segue il capo; al più 8 membri (`N:core/party.h:151-153`).
- ScummVM può mettere un evento nella coda da programma (`SV:common/events.h:498`, `pushEvent`): un comando che arriva da fuori può diventare un tasto (`f7/motore.md`, §1.4). Ma il motore riceve un tasto, non sa chi l'ha premuto: i tasti si leggono tutti dalla stessa coda (`N:core/events.cpp:188`, `pollEvent`).
- La rete di ScummVM 2.9 è solo trasporto. ENet 1.3.17 è acceso (`SV:config.mk:74`) ma non è nel binario; libcurl e SDL_net sono spenti (`SV:config.mk:108`; `SV:config.log:126-142`). Backyard Football gioca in rete perché i giochi originali avevano già la logica di rete (`SV:engines/scumm/he/net/net_main.cpp`). In Ultima VI andrebbe scritta tutta.
- La nostra ScummVM gira senza schermo (driver `dummy` di SDL), carica il Salvataggio Originale e scrive `vivo.json`; ferma usa il 3,4% di un core, e senza tasti l'ora non avanza (prova 2).

**Il salvataggio.** In `OBJLIST` non c'è posto libero: è fisso a 0x1c73 byte e il gioco lo usa tutto (`f7/motore.md`, §3). I dati del multigiocatore vanno quindi tenuti fuori, nel server.

**Lo stato** (`f7/stato.md`). Il salvataggio, nel formato originale, sono 70 file: `OBJLIST` più 69 `OBJBLK` (`N:save/obj_list.h:28-55`). Il pacchetto ha 16 838 oggetti, di cui 943 uova. Un oggetto sono 8 byte, **senza un numero che lo identifichi** (`N:core/obj_manager.cpp:1496-1534`): fondere due copie del mondo vuol dire confrontare insiemi di oggetti. Ora, lune, portali, agende, uova e riposo dipendono da **un solo orologio** (`N:usecode/u6_usecode.cpp:154-175`; `N:core/timed_event.cpp:552-628`).

**Il portale** (`f7/server.md`, `f7/riuso.md`). Una password, `admin`, nel file di Ezine (`W:.htaccess:11-14`); nessun `REMOTE_USER` in `W:`; le scritture difese solo da `X-Richiesta` (`W:api.php:20-23`). Un `vivo.json`, un cronista col lucchetto (`mappa/cronista.py:4704-4712`), un gioco per volta per cartella (`gioca.sh:37-42`). Il lanciatore usa sempre `build/ul6` (`gioca.sh:19`), e `ritratti.py` vi riscrive i ritratti prima di giocare (`gioca.sh:7-8`). La partita si riconosce dal nome dell'Avatar fra le partite di **quella** cronaca (`mappa/cronista.py:721-726`, `:1331-1336`); la tabella `partite` non ha il giocatore (`mappa/cronista.py:446-451`). Il cronista, `registro.py` e `salvataggi.py` usano `fcntl`, `O_NOFOLLOW` e `O_DIRECTORY` (`mappa/cronista.py:216`, `:482-488`; `mappa/registro.py:661`, `:695`; `mappa/salvataggi.py:39`, `:115`), che Python ha solo su Unix (https://docs.python.org/3/library/fcntl.html, «Availability: Unix, not WASI», riletto il 15/10/2026): **su Windows non partono**.

**Il server** (`f7/critica_sicurezza.md`, misurato il 15/10/2026). `/var/www/html` è un collegamento a `/data/html/`, la `DocumentRoot` del sito (`/etc/apache2/sites-enabled/000-default-le-ssl.conf:6`): ciò che sta là sotto si scarica per indirizzo, se Apache non lo vieta. www-data è l'utente di una ventina di applicazioni web (`ls /data/html`). Il vhost :80 rimanda a HTTPS solo per il nome del sito (`/etc/apache2/sites-enabled/000-default.conf:79-80`): per indirizzo IP, `/termoclino/` e `/atlantik/` rispondono 200 in chiaro, e il cookie di Termoclino nasce senza `Secure`; il portale risponde 403 perché ha `SSLRequireSSL` (`W:.htaccess:4-9`). Balthasar ha un disco solo, con `/` e `/data` sulla stessa unità (`lsblk`). randolph è nel gruppo `docker`.

**Lo spirito** (`f7/fedelta.md`). Il karma è uno ed è della compagnia (`N:core/player.h:56`): un furto costa karma a chiunque lo commetta (`L:actor.lua:2471-2473`). Il Compendio descrive la compagnia come «L'Avatar affiancato da un guerriero, un bardo e un mago» (`mappa/manuale/compendio_1.json`, p. 12). Il gioco ha già le porte fra i mondi: la Sfera delle Lune porta «in mondi diversi dal proprio» (p. 13); Seggallion è arrivato da «A land unfamiliar to you» e chiede di unirsi alla compagnia (`src/converse/B063_Seggallion.u6s:27`, `:75`, `:100`); il fuoco fatuo fa da tramite fra i piani e non capisce come ogni essere di Britannia possa avere memorie diverse (`src/converse/B102_Wisp.u6s:24`, `:38`). *Ultima VI* non ha un registro delle missioni: gli indizi li portano le conversazioni.

### 2.2 Le strade

Come nella F5 e nella F6 (`mappa/studio/PROGETTO_F6.md`, §2.1), il gioco si tocca per tre strade: i **dialoghi**; **ScummVM**; il **portale**. La F7 ne aggiunge una quarta: il **server della Sala**, su Balthasar, con gli account.

| Proposta | Dialoghi | ScummVM | Portale e cronista | Server della Sala |
|---|---|---|---|---|
| Gli Annali e la Sala (§3.1) | — | — | il pubblicatore; una pagina degli Annali | account, spazi, notizie, pagine |
| Gli amici (§3.2) | — | la build nel contenitore | il cronista dell'amico, chiuso | il contenitore del gioco, lo schermo, il biglietto |
| La staffetta (§3.3) | — | — | il giocatore nella testata | lo spazio comune, il turno, i salvataggi controllati |
| Le tracce (§3.4) | solo il fuoco fatuo, nella F7.4b | l'eco e il fuoco fatuo (F7.4b); il canto e il diario già ci sono | il canto e il diario che sanno degli altri; il ricevitore | il libro dei viandanti |
| Il dal vivo (§3.6) | — | il telecomando | chi ha guidato chi | lo schermo nel browser, il canale dei tasti |
| La Britannia condivisa (§3.7) | — | il lanciatore senza schermo | la fusione | il mondo in versioni |

### 2.3 Le regole

Restano le regole della F5 (`mappa/studio/PROGETTO_F5.md:1071-1079`) e le diciotto della F6 (`mappa/studio/PROGETTO_F6.md:106-136`). La F7 ne aggiunge queste. Le regole 14-18 sono nate dalla revisione.

1. **Un Avatar per storia.** Se si gioca la storia di Origin (D0 a), in un mondo c'è un solo Avatar. Più persone possono giocarlo (la staffetta, il telecomando), ma non due Avatar nella stessa Britannia (`f7/fedelta.md`, R1). Se la D0 è (b), la regola diventa: un solo Avatar per mondo, e gli altri entrano come cittadini, viandanti o cavalieri di un altro mondo.
2. **Il gioco di Origin com'è.** Ciò che la F7 aggiunge sta fuori dal gioco o nei canali che ci sono già. Ogni cosa nuova in ScummVM è una comodità, spenta nella modalità purista (regola 11 della F6).
3. **I vincoli fermi restano.** I file del gioco e i testi di Origin, anche i `.po`, non vanno mai in un repository o in una pagina pubblica (`mappa/LEGGIMI.md:8-9`). Chi gioca ha la sua copia; i file del gioco non si distribuiscono. Il portale resta privato. Apache scrive solo in `privato/appunti/`, e i processi di randolph non si fidano di quella cartella (`mappa/cronista.py:480-490`). **Il codice della F7 resta nel progetto privato.** Se un giorno se ne pubblica una parte, si usa lo script con le guardie della prassi dell'utente, con una guardia in più: nessun file con byte dei file del gioco (impronte confrontate con `ul6/` e `build/ul6/`) e nessun testo dei `.po`. Le prove con salvataggi stanno in `f7/prove/`, che non entra mai in un repository pubblico.
4. **Le notizie viaggiano come numeri.** Una notizia è «il PNG 41», «il passo `silenzio_matt/musica`», «la casella x, y, z». La Sala le scrive in parole con un **dizionario** tratto dai dati del gioco, privato come il portale: lo serve solo PHP dopo l'accesso, mai come file statico, mai in un repository. Le schermate e la cronaca stampabile sono **eccezioni dichiarate**, private, per scelta di chi gioca. Le conversazioni, che contengono i testi del gioco, non lasciano mai lo spazio del giocatore (`gioca.sh:26-31`): il pubblicatore manda solo i tipi di un **elenco bianco**. L'unica eccezione è lo spazio comune della staffetta, se la D47 lo sceglie.
5. **Privato di serie.** Si condivide solo un elenco chiuso di notizie, e solo per scelta di chi gioca. Appunti, conversazioni e ritratti sostitutivi mai (`f7/server.md`, §7; `mappa/studio/PROGETTO_F5.md:1055`), salvo lo spazio comune della staffetta (D47), visibile solo a chi vi partecipa. **La Sala non ha pagine pubbliche**: `W:condivisa.php` resta l'unica pagina senza password di tutto il progetto (`W:.htaccess:16-17`).
6. **Le notizie degli altri si filtrano con lo spoiler di chi legge, prima di partire.** Lo spoiler si applica in PHP, prima della risposta, non nel browser. La posizione la riduce a città o regione il pubblicatore, prima di mandarla. `vivo.json` non lascia mai lo spazio del giocatore (`f7/riuso.md`, §3.12).
7. **Ciò che arriva da fuori non è fidato.** Un file o una notizia mandati da un amico si trattano come oggi `privato/appunti/`: misure massime, schema controllato, niente collegamenti simbolici. I file che arrivano entrano in `ingresso/` e li legge il validatore in un contenitore senza rete (regola 14). Un salvataggio d'altri si legge tutto, si riscrive in forma canonica e si carica prima nel lanciatore senza schermo, chiuso; solo dopo va a un giocatore (`f7/server.md`, §5).
8. **Nessuna porta nuova, e solo HTTPS.** Solo la 443; ogni servizio ascolta su `127.0.0.1` o su un socket Unix, sotto un sottopercorso di Apache, anche il WebSocket, come Termoclino (`/data/claude/Termoclino/deploy/apache-termoclino.conf:17-22`). Ma tutto `/u6f7/` risponde solo in HTTPS: `SSLRequireSSL` nel `<Location /u6f7/>`, il `ProxyPass` del WebSocket dentro quel `<Location>`, il cookie sempre `Secure`, non «se HTTPS» come oggi nel Core (`/data/claude/Atlantik/src/Core/Session.php:35`). Ciò che tocca `/etc` o systemd si consegna all'utente come comandi.
9. **Nessuna scrittura nei salvataggi di un giocatore senza una decisione apposta.** Se la si prende: solo a gioco chiuso, col lucchetto, dopo una copia nell'archivio dei salvataggi.
10. **Una reazione legge solo i bit del giocatore che parla.** È la regola 5 della F6 («un dialogo non accusa né premia ciò che non può verificare») estesa a più giocatori: Marney non ringrazia B per ciò che ha fatto A (`f7/stato.md`, §3.11).
11. **Il gioco originale resta il riferimento delle regole** (regola 2 della F5; regola 12 della F6).
12. **Ogni passo si può disfare.** Il mondo comune, se arriva, ha versioni, con un registro delle impronte (regola 14); le partite di ciascuno restano sue (`f7/stato.md`, §4.6).
13. **Le prove su copie**, con processi propri, chiusi per PID, e mai sui salvataggi veri o sul sito pubblicato. La Sala si prova prima nel suo banco in Docker, su `127.0.0.1` (§3.9).
14. **La Sala è www-data, e ciò che consegna a randolph non è fidato.** Si tratta come `privato/appunti/`: si controlla di nuovo e non si segue nessun collegamento. Tre cartelle, fuori dalla `DocumentRoot`, sotto `/data/u6f7/` (regola 15):
    - `ingresso/` (`2770 randolph:www-data`): PHP ci scrive ciò che arriva, un file per richiesta, col nome scelto da PHP;
    - il **validatore**, che gira come randolph, dal crontab con `flock` o al bisogno: legge `ingresso/` in un contenitore senza rete, in sola lettura, con limiti di tempo e di memoria; controlla, riscrive in forma canonica e mette il risultato in `deposito/`;
    - `deposito/` (`2750 randolph:www-data`): le versioni accettate. PHP le legge e le serve, ma non le può riscrivere. È la stessa forma di `privato/` oggi (`mappa/pubblica.sh:8-11`).

    Il validatore tiene in `deposito/` un **registro delle impronte** (SHA-256, data, autore) di ogni versione; compositore e lanciatore rifiutano una versione che non torna. Il ricevitore e il cronista prendono le notizie dal deposito o dall'API, in JSON con uno schema chiuso, **mai dalla base con le credenziali di PHP**. Chi scrive file apre con `O_NOFOLLOW`, scrive in una cartella nuova e la scambia con un `rename`.
15. **Nella cartella servita della Sala nessun dato.** Lì ci sono solo il codice PHP e le risorse del sito (CSS, JS, icone nostre). Ogni dato sta in `/data/u6f7/`, che l'utente crea con `sudo install -d -o randolph -g www-data -m 2750 /data/u6f7` (`/data` è di root). PHP serve i file con `readfile()` dopo il controllo dell'account, col percorso vero verificato come fa `W:condivisa.php`, `Content-Type` fisso, `X-Content-Type-Options: nosniff`, `Cache-Control: private, no-store`. `u6f7.conf` ha `AllowOverride None` e nega per configurazione le cartelle e i tipi di file che non si servono, come Atlantik e Termoclino: in Atlantik gli `.htaccess` di protezione erano ignorati, e un `.php` messo nella cartella dei ritratti veniva eseguito (`/etc/apache2/conf-enabled/atlantik.conf:10`, `:30-37`). Dopo l'installazione, una richiesta anonima a un file sentinella deve dare 403 o 404 (P15).
16. **I contenitori del gioco sono chiusi.** Mai la rete dell'host, che Termoclino usa (`/data/claude/Termoclino/server/compose.yaml:20`): su `127.0.0.1` di Balthasar ascoltano MariaDB, il terminale web, il ponte della BBS e altro (`ss -ltn`). Si usa `network_mode: none` con un socket Unix in un volume, oppure una rete interna con la sola porta del websockify pubblicata su `127.0.0.1`; mai la 5900, che è del desktop. `read_only`, `cap_drop: ALL`, `no-new-privileges`, utente non root, limiti di processi, memoria e processore, un numero massimo di tavoli accesi insieme. Dentro solo la build di quel giocatore, senza ritratti personali, e i suoi salvataggi; niente di `privato/` dell'utente, di `~/.config/scummvm`, del socket di Docker. La build si monta in sola lettura. I tasti inoltrati passano da un elenco bianco (niente menu del motore). Le immagini si scaricano col permesso dell'utente e si fissano per impronta.
17. **Niente resta acceso senza un motivo scritto.** Il pubblicatore parte con `gioca.sh` e si chiude con lui, oppure gira dal crontab con `flock` e finisce da solo. Il tavolo si accende per la serata con uno script, con un tempo massimo, mai con un riavvio automatico. Ogni processo ha un modo scritto per fermarlo, per PID. Un servizio di systemd si consegna all'utente come comandi, come per Termoclino.
18. **Si sa sempre con quale build si gioca.** Un'impronta della build (di `CONVERSE.A/B`, `u6it_*.tab`, `ultima.dat` e della versione della patch) sta in `vivo.json`, nella testata del registro e in ogni invio. Oggi la testata dice solo il motore (`N:misc/telemetry.cpp:474-476`) e il catalogo ha `"versione": 1`. La Sala rifiuta un passaggio di staffetta fra build diverse, e legge le notizie coi dati della versione giusta.

**I limiti** (regola 8 bis, numeri da rivedere dopo la F7.1b). `LimitRequestBody` per `/u6f7/`: 1 MB per le pagine, 2 MB per l'ingresso dei salvataggi, come il portale ha già 1 MB (`W:.htaccess:30`); JSON al più 64 KB. Per account: al più 60 notizie l'ora, 20 salvataggi e 50 schermate al giorno, una quota di spazio (per esempio 200 MB), un numero massimo di versioni tenute. WebSocket del tavolo: una connessione per biglietto, al più 4 per account, messaggi al più 16 KiB e 20 al secondo, come Termoclino (`/data/claude/Termoclino/docs/PROTOCOLLO.md:9`, `:26`), chiusura dopo un'inattività. Il `RateLimiter` del Core su accesso, inviti e gettoni (`/data/claude/Atlantik/src/Core/RateLimiter.php:17`).

### 2.4 Di chi è lo stato: la colonna allargata a tutto

La F6 ha introdotto la colonna «di chi è lo stato» per i bit nuovi (`mappa/studio/PROGETTO_F6.md:142`): **mondo** o **giocatore**. `f7/stato.md` la allarga a tutto il salvataggio e aggiunge due categorie.

| Categoria | Che cosa vuol dire | Esempi |
|---|---|---|
| **mondo** | uguale per tutti, se il mondo è comune | porte, oggetti a terra, PNG vivi o morti, il Fabbricante che lavora (172/1), Matt che ha sentito (14/1) |
| **giocatore** | di chi gioca: ciò che ha, che è, che ha fatto o sentito | karma, esperienza, inventari e voci della compagnia, il bit 0 «conosciuto», le reazioni già dette |
| **trama** | oggetti e bit del mondo che la storia vuole **uno per eroe** | le 8 rune, le 8 pietre lunari (`OBJLIST` 0x1c1b, da cui dipendono i portali), la Sfera delle Lune (parte nell'inventario dell'Avatar), il Codex, le lenti, il Cubo, i campi di forza dei santuari, il byte 0x1bf1, i bit della Singolarità |
| **derivato** | si ricalcola da altro, non va fuso | le agende e le posizioni dei PNG, che il motore rifà dall'ora (`N:actors/actor_manager.cpp:331`); gli array 0x18f1 e 0x19f1, che il gioco rifà |

Fonti: `f7/stato.md`, §2.1-§2.3. Il finale toglie il Codex e chiude il gioco (`N:usecode/u6_usecode.cpp:922-962`): per questo la trama non può essere del mondo senza un epilogo che Origin non ha scritto (regola 18 della F6).

**Oggi la colonna c'è su 25 passi del catalogo su 184** (20 «giocatore», 5 «mondo»); i 159 passi delle 30 missioni originali non la hanno, e sono proprio quelli delle rune, dei santuari, delle pietre e del Codex (`f7/riuso.md`, §3.17; ricontati dalla critica di fattibilità in `W:dati/catalogo.json`). La regola per classificarli è in `f7/stato.md`, §2.3: il bit 0 è del giocatore; i bit «ti ho detto», «ti ho dato» del giocatore; i pochi bit che cambiano ciò che vedono gli altri del mondo; la Singolarità e 0x1bf1 della trama. Restano dei **casi misti**, dove lo stesso bit fa due cose: il Fabbricante 172/1, che accende il lavoro e dà +5 di karma nello stesso `IF` (`mod/converse/B073_Goodscrafter.u6s:166-167`); Lazeena 19/1; Aganar R31; Ariana 6 e Pridgarm 2, che seguono un oggetto. E nello stesso byte di Matt stanno un bit del mondo e uno del giocatore (`mappa/studio/PROGETTO_F6.md:152`).

**I bit di dialogo** sono usati 347 su 2048, in 198 attori; Ariana, Anya, Dr Cat, Homer e Mole hanno un solo bit libero (`f7/stato.md`, §3.7; `mappa/studio/PROGETTO_F6.md:1708`). Lo stato di un giocatore, quindi, **non va tenuto nei flag del gioco**: sta nel server, ed entra nel gioco solo componendo il byte al momento di giocare, se si arriva alla Britannia condivisa (D29).

Per le Britannie sorelle tutta questa tabella non serve: ogni partita ha il suo mondo, come nell'originale. Serve **adesso come dato**, per tre motivi: scegliere al punto di scelta con i numeri in mano, filtrare le notizie con lo spoiler, e preparare l'eventuale mondo comune (D42).

---

## 3. Le schede

### 3.1 Gli Annali di Britannia e la Sala comune

**Che cosa.** Una pagina, gli **Annali di Britannia**, che mostra una accanto all'altra le storie che ciascuno sceglie di mostrare: i traguardi, le imprese, le morti e le resurrezioni, le reazioni sentite, la riga del diario, una schermata, la cronaca stampabile. Tutto al livello di spoiler di chi legge. Accanto, l'**Albo**: i traguardi uno accanto all'altro e, se si vuole, i giorni di gioco del finale, in una colonna che si chiama **«Riferito a Lord British»**, senza classifica. È la risposta, trent'anni dopo, all'invito del finale: «Report thy feat unto Lord British at Origin Systems!» (`L:ending.lua:490-492`). E le **lune di ciascuno**, una accanto all'altra: nelle Britannie sorelle ogni partita ha il suo calendario, quindi non ci si dà appuntamento ai portali (gli appuntamenti tornano solo con un orologio comune, F7.7). È il modello M1 di `f7/forme.md`, «le Cronache comuni», e gli «Annali di Britannia» di `f7/fedelta.md` (I1).

**In due passi.**

- **F7.1a, gli Annali nel portale di oggi.** Una pagina nuova del portale, dietro la sua password, che legge gli spazi dell'utente: il suo portale, più un secondo Avatar, se lo apre col lanciatore degli spazi (§3.9). Niente account, niente base nuova, niente motore. Accanto, se piace, una **pagina da tavolo** per la serata in casa (§3.6): la mappa dal vivo, il quaderno (`W:quaderno.php`) e il Manuale su un secondo schermo. Serve anche se non gioca nessun altro.
- **F7.1b, la Sala con gli account, quando la D9 ha dato un nome.** Un'area nuova sotto `/u6f7/`, con un account per persona, su invito. Gli Annali passano lì, con gli spazi degli amici accanto a quelli dell'utente.

**Perché.** È la forma più leggera che dà la sensazione di non essere soli, e non cambia di un byte il gioco. Riusa quasi tutto: Diario, Cronaca, traguardi, condivisione delle schermate (`f7/riuso.md`, §4). Ed è la base delle altre tappe: senza sapere chi è chi non si fa nulla, nemmeno il dal vivo. Ma gli account per un pubblico che non c'è ancora sarebbero lavoro sprecato: per questo il passo è spezzato.

**Come.**

- **Il pubblicatore**, un programma piccolo che gira come chi gioca, legge la `cronaca.sqlite` dello spazio in sola lettura, con letture brevi (la cronaca è in modo `delete`, e il cronista aspetta al più 10 secondi: `mappa/cronista.py:932`). Manda solo i tipi di notizia di un elenco bianco, come numeri (regola 4), con la posizione già ridotta (regola 6). **Fa da specchio, non da posta**: ogni notizia ha un'identità stabile (spazio, partita, evento); la destinazione la inserisce o la aggiorna; il pubblicatore manda anche i **ritiri**. Serve perché la cronaca non cresce soltanto: un caricamento abbandona gli eventi dopo il punto caricato, e il sito può dividere e unire le partite (`mappa/registro.py:34-62`; `mappa/studio/PROGETTO_F5.md:282-285`); gli id delle partite sono locali (`mappa/cronista.py:446-451`). Un invio ripetuto non conta due volte, come insegnano le «file» di Piazza Pulita (`/data/claude/PiazzaPulita/README.md:420-431`). Nella F7.1a scrive in `privato/` del portale dell'utente, dove randolph scrive e www-data legge, come oggi; nella F7.1b manda alla Sala per HTTPS. Parte e si chiude con `gioca.sh`, o gira dal crontab con `flock` (regola 17).
- **Gli account** (F7.1b) col Core di Atlantik: password Argon2id (`/data/claude/Atlantik/src/Auth/Auth.php:126-132`), sessioni con cookie `httponly` e `samesite` (`src/Core/Session.php:31-51`), ma `Secure` sempre (regola 8), limiti ai tentativi (`src/Core/RateLimiter.php:17`), lucchetti `GET_LOCK` (`src/Core/Lock.php`). È già in Cento Gradini, Piazza Pulita, SubSpazio (`/data/claude/OrangeRoad/README.md:521-523`) e Termoclino (`/data/claude/Termoclino/docs/PROGETTO.md:642`). Il Core nasce con la registrazione aperta e la conferma per e-mail (`/data/claude/Atlantik/src/Auth/Auth.php:12-17`): qui la registrazione aperta si spegne, e si entra con un **invito** monouso che scade (D13). Chiudere un account chiude subito sessioni, gettoni e biglietti.
- **Le due porte dell'API.** Le pagine accettano solo la sessione, col CSRF del Core. I programmi passano da `/u6f7/api/`, che accetta solo `Authorization: Bearer` e nessun cookie. Nessuna intestazione CORS; ogni gettone ha un ambito stretto (`f7/server.md`, §4.2).
- **La base**: MariaDB, come gli altri giochi (D19), in Docker su `127.0.0.1`, come quella di prova di Termoclino (`docker ps`: `127.0.0.1:33308`), oppure quella di sistema coi comandi all'utente. Un utente della base coi soli permessi sulla base `u6f7`. La configurazione in `/etc/u6f7/config.php` (`0640 root:www-data`), creata dall'utente, come quella di Atlantik in `/etc/atlantik/` (`f7/server.md`, §4.2). Gli spazi dei giocatori restano su SQLite, come oggi.
- **I dati fuori dalla cartella servita**: `/data/u6f7/`, con `ingresso/` e `deposito/` (regole 14 e 15). Il dizionario dei nomi (regola 4) sta lì o nella base, e lo serve solo PHP.
- **Gli spazi.** Lo spazio dell'utente è il suo portale di oggi, così com'è (D16). Uno spazio in più si fa col lanciatore degli spazi (§3.9). Cronista, registro e aggregati non cambiano (`f7/riuso.md`, D-R2).
- **Le pagine** «Annali di Britannia», l'Albo e le lune, con lo stile del portale. Tutto si scrive come testo: escape in PHP, `textContent` in JS, mai `innerHTML`, e una CSP come quella del portale (`W:.htaccess:41`). I nomi degli Avatar sono testo libero: passano anche da `per_pergamena()`, in forma Unicode NFC, con la lunghezza massima che il gioco ammette (da leggere).
- **Due righe all'ingresso della Sala**: «L'amministratore del server, e gli strumenti con cui lavora, possono leggere tutto ciò che sta nella Sala. I ritratti, gli appunti e le conversazioni non lasciano mai il tuo spazio.» Più una riga sulla posta, se gli inviti passano da Brevo (D13), e una sulle copie di sicurezza (D39).

**Dove nel codice.** F7.1a: il pubblicatore in `mappa/`; una pagina e una voce di `W:api.php` per gli Annali, che legge `privato/annali.json`. F7.1b: una cartella sorella in `/data/html/`, che crea l'utente con `sudo` (`pubblica.sh` fa `rsync --delete` su `u6mappa/` e salva solo `privato/`: `mappa/pubblica.sh:22-26`); uno **script di pubblicazione della Sala** nuovo, sul modello di `pubblica.sh`, che non cancelli i dati; `conf-available/u6f7.conf`, installato dall'utente con `a2enconf`, con `apache2ctl configtest` prima del `reload` (`f7/server.md`, §3); il Core copiato e adattato, mai toccato nei giochi da cui viene. **Non cambiano**: il motore, il cronista, `registro.py`. Il campo `giocatore` della testata va nella F7.3, perché serve solo alla staffetta: così la F7.1 non ricompila la ScummVM con cui l'utente gioca.

**Impegno.** F7.1a S-M, da 2 a 3 sessioni. F7.1b M-L, da 5 a 7: il Core con gli inviti M; la base, `u6f7.conf`, le cartelle e i comandi all'utente S; il pubblicatore verso la Sala, col dizionario e lo spoiler per persona, M; backup e prova di ripristino della Sala S.

**Rischi.** La riservatezza: che cosa vede l'altro (D39). Lo spoiler: una notizia svela un passo (regola 6). I testi di Origin: la Sala è privata come il portale, e mostra nomi e luoghi tratti dai dati del gioco solo a chi ha l'account (regola 4). Un file servito da Apache senza passare da PHP sarebbe una pagina pubblica di fatto (regola 15). Il backup va fatto prima (D41).

**Fonti.** `f7/forme.md`, §3.7 e M1; `f7/server.md`, §1, §4, §6, §7, S1, S7, S8, S10; `f7/riuso.md`, §2, §3.1-§3.13, D-R1, D-R2, D-R4, D-R5; `f7/fedelta.md`, I1, I8, I9; `f7/critica_fedelta.md`, M1, M3, L2; `f7/critica_fattibilita.md`, M6, L2, L3, L8, L9; `f7/critica_sicurezza.md`, G2, M1, M6, M9, L2, L4, L5, L6.

### 3.2 Gli amici: dove giocano e con quali file

**Che cosa.** Un amico invitato gioca la sua partita. Tre strade, dalla più semplice (D10):

- **Allo stesso tavolo**, a casa dell'utente, col suo gioco. Non costa niente. È come si giocava nel 1990 (§3.6).
- **Su Balthasar, dal browser** (`f7/server.md`, §2.2). Il gioco gira in un contenitore per giocatore, chiuso come dice la regola 16, con uno schermo finto, il gioco, il VNC dentro e una pagina che mostra lo schermo. Si accende quando l'amico gioca e si spegne quando smette. **I file del gioco e la traduzione non escono mai dal server.**
- **Sul suo PC, con la sua copia** (`f7/server.md`, §2.1), solo se l'utente sceglie il kit (D11 b). Gioca nella nostra ScummVM; un **sincronizzatore** porta alla Sala ciò che il gioco scrive.

**Il nodo vero è la traduzione** (D11). La build italiana scrive in `build/ul6` i dialoghi (`CONVERSE.A/B`), i nomi degli oggetti (`LOOK.LZD`), i libri (`BOOK.DAT`); e aggiunge tre tabelle, `u6it_msg.tab`, `u6it_cut.tab` (i testi delle scene, cioè introduzione e finale) e `u6it_gui.tab`, e il marcatore `U6IT.TXT` (`tools/README.md:20-27`, `:126-137`; `ls build/ul6`). Un «kit di differenze» rispetto ai file originali **contiene la traduzione intera, leggibile anche senza la copia**: una differenza porta i byte nuovi, e i byte nuovi sono l'italiano (dedotto dal formato). Le tre tabelle e il marcatore non hanno un originale, quindi nel kit sarebbero **file interi**. Il controllo delle impronte serve solo a non rovinare una copia diversa; ciò che protegge il kit è l'account. Darlo a pochi non è pubblicarlo, ma è una **distribuzione della traduzione a terzi**: un allentamento del vincolo, che l'utente sceglie o no sapendolo (D11). Non è un parere di diritto: le ricerche e le critiche non l'hanno dato.

**Chi calcola le notizie di un amico** (D46). Oggi una notizia la calcola il cronista, da `vivo.json`, dalla coda del registro e dai dati del sito (`mappa/cronista.py:141-162`; legge `W:dati/catalogo.json` e altri: `:9`, `:179`, `:185`, `:4245`). Il cronista su Windows non parte (§2.1), e su Linux vorrebbe i dati del sito, che contengono nomi tratti da Origin. Quindi il cronista di un amico **gira sul server**, in un contenitore senza rete, e legge solo ciò che il gioco dell'amico ha scritto: dal contenitore del gioco, se gioca da Balthasar; dal sincronizzatore, controllato dal validatore, se gioca sul suo PC.

**Perché.** Senza amici la F7 resta la carriera di un giocatore solo. Dal browser la traduzione resta sul server; costa lo schermo nel browser, il suono e le risorse di Balthasar. Sul PC si gioca senza rete e col suono di casa, ma la traduzione esce e i programmi da sostenere sono di più (`f7/server.md`, §2.4).

**Come, e che cosa manca oggi.**

- **La copia dell'amico.** Su GOG c'è «Ultima™ 4+5+6», senza DRM (https://www.gog.com/en/game/ultima_456, consultata dalla ricerca il 15/10/2026). La copia del progetto viene dal pacchetto di GamesNostalgia (`README.txt:3`). Se la build si applica a una copia GOG **non si sa**: è la prova P1. Nella strada da Balthasar l'amico la dichiara, e può caricarla perché il server costruisca la sua build (D11 c).
- **Lo schermo nel browser** (P2). Il VNC non porta il suono; Apache Guacamole lo porta con PulseAudio (`enable-audio`, `f7/server.md`, §2.2). Con Guacamole solo l'estensione **Encrypted JSON**: un JSON firmato con HMAC-SHA256, cifrato con AES-128-CBC e con una scadenza, mandato a `/api/tokens` (https://guacamole.apache.org/doc/gug/json-auth.html, riletta il 15/10/2026). Niente autenticazione su base di dati, che crea l'utente `guacadmin` con password `guacadmin` (https://guacamole.apache.org/doc/gug/mysql-auth.html, riletta il 15/10/2026). La chiave fuori dalla cartella servita, 60 secondi, una connessione per biglietto; le pagine di amministrazione negate da Apache; appunti condivisi e scambio di file spenti. L'alternativa più piccola, da provare accanto: noVNC con websockify, il biglietto controllato da un aiutante nostro come il server di Termoclino controlla il primo messaggio (`/data/claude/Termoclino/docs/PROTOCOLLO.md:12-17`), e il suono a parte. A pari suono e ritardo, la più piccola è la più sicura.
- **Le risorse.** Balthasar ha 8 processori e circa 6 GB disponibili: P4. Scaricare le immagini Docker è un download che chiede il permesso dell'utente.
- **Sul PC, se D11 (b).** La nostra ScummVM oggi c'è solo per Linux (`scummvm-it/scummvm`): per Windows va compilata, M a parte; si consegna con la patch dei sorgenti, come vuole la GPL. La patch, controllata a campione il 15/10, non ha traduzioni italiane di Origin: ha solo testi inglesi che ScummVM 2.9.0 ha già, come il congedo della zingara (`tools/scummvm-it.patch:1028-1030`, che spezza in tre la riga 2126 di `L:intro.lua` della 2.9.0). Il sincronizzatore: verifica TLS sempre accesa e indirizzo della Sala fisso; gettone in un file leggibile solo dall'utente del PC o nel portachiavi; non esegue mai ciò che riceve e scrive solo i file di un elenco fisso; si aggiorna solo con l'impronta controllata. Il sistema degli amici si chiede nella D9. Per provare senza un PC Windows, sotto Wine: su Balthasar ci sono le immagini `dukelan-mingw:trixie` e `dukelan-wine:trixie`, nate da un altro lavoro dell'utente (`docker images`), che non si adottano senza chiedere.
- **Da escludere**: il desktop dell'utente via VNC. Oggi `x11vnc` serve il desktop su `0.0.0.0:5900` (`f7/server.md`, §1.5): darlo a un amico vuol dire dargli la sessione intera dell'utente.

**Dove nel codice.** Nuovo: il contenitore del gioco, la pagina dello schermo e il biglietto, come Termoclino ma chiusi (regola 16); il cronista dell'amico nel suo contenitore (lo stesso codice del cronista, con un suo `privato/`); il validatore. Se D11 (b): il sincronizzatore (riusa `mappa/salvataggi.py`, da rendere portabile, perché importa `fcntl`) e il kit (riusa `tools/u6it.py build`, `tools/README.md:33`). Tutto nel progetto privato (regola 3).

**Impegno.** Da Balthasar: contenitore, pagina, biglietto e cronista dell'amico M-L, dopo P2 e P4. Sul PC: sincronizzatore M, kit M, ScummVM per Windows M, la catena intera provata sotto Wine (P3). In tutto, la F7.2 da 5 a 10 sessioni.

**Rischi.** La traduzione che esce da Balthasar (D11). Il suono e il ritardo nel browser. Le risorse del server. La fiducia: il server riceve ciò che il programma dell'amico dice (D40). Un contenitore mal chiuso: randolph è nel gruppo `docker`, e chi controlla Docker controlla la macchina.

**Fonti.** `f7/server.md`, §2, §4.2, §5, §9, S2, S3, S5, S6; `f7/riuso.md`, §3.25, D-R10; `f7/forme.md`, D-F3; `f7/critica_fattibilita.md`, G1, M10, L6; `f7/critica_sicurezza.md`, G1, M2, M3, L1; `f7/critica_fedelta.md`, M8.

### 3.3 La staffetta dell'Avatar

**Che cosa.** Una campagna sola, un Avatar solo, più giocatori a turno, come la fortezza di Boatmurdered: 14 partecipanti, un anno di gioco ciascuno, un salvataggio che passa di mano (https://en.wikipedia.org/wiki/Boatmurdered, letto dalla ricerca). Ognuno gioca un capitolo: una sera, un giorno di Britannia, o fino a un traguardo scelto prima. Poi passa la mano. La cronaca dell'Avatar diventa un libro a più mani. È il modello M2 di `f7/forme.md`.

**Perché.** È la forma più fedele **al motore e alla storia**: il gioco non cambia, e c'è un solo Avatar nella storia. Per l'identità dell'Avatar, che in *Ultima* è chi siede alla tastiera (`src/converse/A005_Lord_British.u6s:17`), la più fedele resta la Britannia di ciascuno. Costa poco, se si appoggia alla macchina della F7.2.

**La memoria del viaggio.** *Ultima VI* non ha un registro delle missioni: le parole d'ordine, i mantra, dove sono le rune, che cosa ha detto il tale stanno nelle conversazioni e nella testa di chi gioca. Chi prende il turno senza averle sentite non sa che cosa fare. Per questo la staffetta ha due cose sue (D47):

- **uno spazio comune ai suoi giocatori**, sul server, con la cronaca dell'Avatar, le conversazioni, gli appunti e il quaderno, visibili a chi partecipa e a nessun altro. È un'**eccezione esplicita** alle regole 4 e 5, e si chiede all'utente. Tutti hanno la loro copia del gioco, e il vincolo vale;
- **un passaggio di consegne scritto** alla fine di ogni capitolo: tre righe libere di chi lascia («ho parlato con Gwenneth della balestra; manca la chiave di Papà; non andate a Destard di notte»). Così si giocava davvero quando ci si passava il dischetto.

**Il finale insieme.** Chi ha il turno quando la compagnia arriva al Codex leggerebbe da solo la pagina più amata del gioco. Quindi, quando il capitolo arriva alle lenti o al Codex, la staffetta si ferma, e **l'ultimo capitolo si gioca insieme**: allo stesso tavolo o «al tavolo» (§3.6). Lo stesso, se piace, per due o tre momenti scelti prima: il primo incontro con Lord British, la Sfera (D35).

**Come.**

- **Una cronaca sola.** Con uno spazio per giocatore (D14) il capitolo di Elena finirebbe nella cronaca di Elena: ogni cronista riconosce la partita fra le *sue* partite (`mappa/cronista.py:1331-1336`), e i rami valgono solo dentro una cronaca. Quindi la staffetta ha **il suo spazio sul server**, con un cronista in un contenitore, nutrito dai segmenti e dagli stati di tutti i capitoli, controllati. È la stessa macchina del cronista dell'amico (D46), fatta una volta sola nella F7.2.
- un **turno** con un lucchetto che scade, per esempio dopo 48 ore: «ora tocca a Elena» (`f7/server.md`, §8 B);
- il **giocatore** scritto in ogni sessione: un campo `giocatore` nella testata del registro di ScummVM (`N:misc/telemetry.cpp:474-476`). Una coda senza quel campo resta valida;
- il **salvataggio** passa dalla Sala, mai da un luogo pubblico, perché nasce dai file di Origin. Viaggia in un formato fisso: un archivio con un elenco chiuso di nomi (`OBJLIST` e gli `OBJBLK`), niente sottocartelle né collegamenti, al più 1 MB (il mondo intero è di 140-175 KB), con un rapporto di compressione massimo. Entra in `ingresso/`; il validatore lo apre nel suo contenitore, lo **legge tutto** col lettore di `anatomia.py` (`f7/prove/stato/anatomia.py`), con misure **esatte** e non solo minime (oggi la nostra ScummVM controlla solo che i 64+5 blocchi ci siano e che `OBJLIST` sia di almeno 0x1c73 byte: `N:save/save_game.cpp:206-241`), lo **riscrive in forma canonica** e lo fa caricare e risalvare al lanciatore senza schermo, chiuso e senza rete (§3.9). Al giocatore dopo va la copia riscritta, mai i byte arrivati, tenuta in versioni. Dalla parte di chi riceve si scrive nella cartella `SAVEGAME` solo a gioco chiuso, dopo una copia, coi soli nomi dell'elenco;
- **la stessa build** per tutta la staffetta: la Sala confronta l'impronta (regola 18) e rifiuta un passaggio fra build diverse;
- una **regola sui caricamenti**: chi ricarica non cancella il capitolo di un altro. Il cronista distingue già «la storia» e «tutto il vissuto» (`mappa/studio/PROGETTO_F5.md:282-285`);

**Che cosa tocca dello spirito.** Il karma diventa di tutti: se uno ruba la pagnotta, lo paga l'Avatar di tutti. È fedele al motore (`N:core/player.h:56`). Chi l'ha fatto compare solo come **riga del racconto del capitolo** («Nel capitolo di Elena la compagnia prese una pagnotta non sua»), mai come totale per persona: un conto delle colpe sarebbe il karma come punteggio (R4), e il bardo tace già il karma che scende (`mappa/studio/TELEMETRIA.md:589`) (D32). Chi aspetta il turno non gioca: serve pazienza.

**Dove nel codice.** Nella Sala: lo spazio della staffetta, il turno, le consegne, l'archivio in versioni. Il validatore e il lanciatore senza schermo. Nel motore: il campo `giocatore` della testata. Nel cronista: niente di nuovo; i rami bastano, perché tutti i capitoli arrivano nella stessa cronaca.

**Impegno.** M, da 3 a 5 sessioni, sopra la F7.2. Senza la macchina della F7.2, M-L.

**Rischi.** Un passaggio fra build diverse (regola 18). Le attese. Un salvataggio guasto o costruito apposta, che colpirebbe il PC di chi gioca dopo: per questo la lettura completa e la riscrittura (P16).

**Una prova che costa poco e chiarisce molto**: la serata di prova (P12), allo stesso tavolo, con un cambio di mano **a metà di una missione con indizi**, per esempio Stonegate o il mantra di un santuario. Non un capitolo qualsiasi. Chiede un giocatore vero, e si può fare prima di tutto il resto (`f7/forme.md`, §6).

**Fonti.** `f7/forme.md`, §3.6, M2; `f7/server.md`, §8 B; `f7/fedelta.md`, §1.1, §3.1; `f7/riuso.md`, §3.3; `f7/critica_fedelta.md`, G3, L1, L3, L9; `f7/critica_fattibilita.md`, G2, M8, M9, L3; `f7/critica_sicurezza.md`, M5.

### 3.4 Le tracce fra le Britannie

**Che cosa.** Ognuno ha la sua Britannia, ma qualcosa delle altre arriva nella sua, **come racconto**, mai come oggetto (D20). In due passi: la **F7.4a**, che non tocca il motore né i dialoghi, nella prima parte; la **F7.4b**, che li tocca, al punto di scelta. In ordine di valore su impegno (`f7/fedelta.md`, §6):

**F7.4a**

1. **Iolo canta di un altro Avatar.** Ogni tanto, al bivacco, una strofa sulle imprese di un amico: «In un altro mondo, si narra…». Il bardo è Iolo, se è nella compagnia; se no Gwenno o Leodon (`mappa/studio/TELEMETRIA.md:592`). È un'**eccezione per nome** alla regola che vieta battute nuove ai compagni (D23, R8): Iolo canta come nella F6.7, solo strofe nate dai nostri modelli, e non parla d'altro. Il canto della F6.7 non svela niente perché canta solo ciò che la Cronaca di quel giocatore racconta già (`TELEMETRIA.md:587`); le imprese di un altro, invece, sono quasi tutte cose che chi ascolta non ha fatto. Quindi una regola più stretta: si canta solo ciò che chi ascolta **ha già visto o fatto** (un luogo già visitato, una runa già presa), **oppure in forma vaga, senza nomi** («un altro straniero ha vinto un santuario»). Restano le regole del canto: niente sconfitte, niente gargoyle uccisi (`TELEMETRIA.md:589`). «In un altro mondo» e non «in terra lontana», perché il gioco ha già le parole: Seggallion viene da «A land unfamiliar to you» (`src/converse/B063_Seggallion.u6s:27`), la Sfera porta «in mondi diversi dal proprio» (Compendio, p. 13).
2. **Il libro dei viandanti** alla **Locanda del Viandante** di Peyton, l'oste di Britain («a well-dressed man», `src/converse/A017_Peyton.u6s:3`; «alla @Locanda del Viandante!», `traduzione/dialoghi.po:4179-4180`). Il nome si spiega da solo. Nella Sala è a **testo libero**, con lo spoiler di chi legge e un pulsante **«chiedi un indizio»**, a cui risponde chi è più avanti: con pochi amici invitati la moderazione non è un problema, e nel 1990 ci si scambiavano indizi a parole («come si entra a Stonegate?») (D22).
3. **Il diario in gioco** (tasto J) che dice anche «che cosa è successo nelle altre Britannie», con lo spoiler di chi legge (`f7/riuso.md`, §3.11; formato in `TELEMETRIA.md`, §9.2-§9.3).

**F7.4b**

4. **L'eco di un luogo.** Un segno lasciato da un viandante, che si legge come le scritte del gioco: **guardando** (L) una cosa vicino all'ingresso, o **al bivacco**, come il canto. In *Ultima VI* un testo compare quando lo si chiede: il motore apre cartelli e libri solo all'uso o allo sguardo (`N:usecode/u6_usecode.cpp:2650-2680`). Una pergamena che parla da sola entrando a Despise è più da gioco moderno: la tengo solo come scelta (D21). Con un canale nuovo come il diario e un aggancio nel motore (`f7/forme.md`, M3). Il testo è del **vocabolario chiuso** (D22), scritto da noi, e viaggia come identificativi.
5. **Il fuoco fatuo, corriere fra i piani.** Dal fuoco fatuo di Xorinia si legge, **di rado**, un messaggio importante di un amico: non è una cassetta della posta, perché ce n'è uno solo, il PNG 201 (`src/converse/B102_Wisp.u6s:1-2`), e andarci è un viaggio. La cornice l'ha già scritta Origin: chiede «Do 'you' have memory of previous discussions with 'myself?'» e non capisce «how each unit of life here can have different memories» (`B102_Wisp.u6s:17`, `:24`). Per lui tutti gli Avatar sono «Britannia», e può riferire a uno ciò che gli ha detto un altro. Preferisce l'informazione alla materia (`:38`, `:46`). Battute nuove solo sue, nel suo modo di parlare (D23). **Con un aggancio nel motore, che legge un file.**

**Perché.** Danno la sensazione di un mondo abitato da altri senza togliere il ruolo di Avatar. Hanno il loro fondamento nel gioco: la Sfera e i «mondi diversi dal proprio», Seggallion, Xorinia, il fantasma muto di Quenton (`src/converse/A091_Quenton.u6s:8-19`) (`f7/fedelta.md`, §1.9-§1.11).

**Come.** Le notizie degli altri arrivano nello spazio per una strada sola: il **ricevitore**, un programma di randolph separato dal cronista. Legge dalla Sala per HTTPS, o dal deposito per l'utente su Balthasar, mai dalla base con le credenziali di PHP (regola 14); controlla misure e schema (regola 7); scrive un file suo nello spazio. Il cronista lo legge come oggi legge la coda, e senza rete lavora come oggi. Le notizie passano poi da `per_pergamena()`, che riduce un testo a ciò che la pergamena stampa senza scambiarlo per comandi (`TELEMETRIA.md`, §9.2). Il cronista scrive i file che il motore già legge: `diario_gioco.txt`, `canto_bivacco.txt`, e nella F7.4b un file dell'eco accanto a loro (`N:misc/journal.cpp:69-90`). Il formato regge: righe di 17 caratteri (`mappa/cronista.py:417`, `LARGHEZZA_DIARIO`), al più 8 righe nel canto (`mappa/cronista.py:3727`).

**Dove nel codice.** F7.4a: `mappa/cronista.py` (il canto e il diario), il ricevitore in `mappa/`, il libro dei viandanti nella Sala. F7.4b: `N:misc/bard_song.cpp` se serve, un modulo nuovo dell'eco in `N:misc/`, `traduzione/scummvm_extra.po` per le cornici, per il fuoco fatuo un listato in `mod/converse/` e l'aggancio in ScummVM.

**Impegno.** F7.4a da 4 a 6 sessioni: canto 1-2, libro dei viandanti sul sito 1-2, diario 1, ricevitore 1. F7.4b da 4 a 6: eco 2-3, fuoco fatuo 2-3.

**Rischi.** La voce del mondo: in Ultima VI tutto ciò che si legge nel gioco l'ha scritto Origin; per questo il vocabolario chiuso **dentro il gioco** e una cornice chiara. La manutenzione della patch.

**Fonti.** `f7/fedelta.md`, §4, §6 (I1-I3, I6, I7); `f7/forme.md`, §3.1, §3.4, M3; `f7/motore.md`, §2.2, §3, D-M7; `f7/riuso.md`, §3.11, §3.22; `f7/critica_fedelta.md`, M2, M4, M7, L4, L5, L8; `f7/critica_fattibilita.md`, M1, M7; `f7/critica_sicurezza.md`, L2.

### 3.6 La compagnia dal vivo

**Che cosa.** Una serata insieme, tutti alla stessa ora. **Un Avatar e la sua compagnia.** Il Compendio dà già la squadra a quattro: «L'Avatar affiancato da un guerriero, un bardo e un mago» (`mappa/manuale/compendio_1.json`, p. 12): Dupre, Iolo e Shamino a tre amici (D34). In combattimento ogni amico guida il suo compagno, quando è il suo turno. Fuori dal combattimento la compagnia segue l'Avatar, come nel gioco.

**Ma in *Ultima VI* si parla, si viaggia, si legge e si cerca molto più di quanto si combatte** (un ricordo di chi ci ha giocato, non una misura; il cronista potrebbe darla). Gli amici non devono passare la serata a guardare. Quindi **ruoli anche fuori dal combattimento, fuori dal motore**, come si faceva al tavolo nel 1990:

- il **cartografo**, con la mappa dal vivo del portale;
- lo **scrivano**, che tiene il quaderno comune delle parole chiave e degli indizi (`W:quaderno.php`);
- il **lettore del Compendio**, che cerca incantesimi e reagenti nel Manuale;

e la **tastiera che passa di mano per scena**, non solo per turno: «tu parli con Lord British, io guido nelle fogne».

**Che cosa costa davvero.** La tabella dice le strade, dalla più leggera. Le prime tre sono la proposta; le altre le scrivo per onestà sui costi.

| Strada | Che cosa vedono gli amici | Che cosa cambia nel motore | Impegno | Rischio |
|---|---|---|---|---|
| **Lo stesso tavolo**, in casa | lo schermo dell'utente; il portale su un secondo schermo | niente | nessuno, o S per la pagina da tavolo (F7.1a) | nessuno |
| **«Al tavolo»** dal browser (`f7/server.md`, §8 C1) | lo schermo dell'unica partita, da Balthasar; la tastiera passa di mano | niente | M | suono e ritardo (P2); un servizio dal vivo sul server |
| **Il telecomando** (`f7/motore.md`, §2.1 A) | lo stesso schermo, ma gli amici in sola visione; in combattimento il turno del compagno di Marco va a Marco | un canale dei tasti per ogni amico, con la sua identità; una tabella giocatore → compagno; due controlli, il turno e un elenco bianco dei tasti; il turno corrente scritto in `vivo.json` | M, sopra «al tavolo» | basso: il gioco è quello; il dialogo resta uno per volta |
| Clienti che disegnano (§2.1 B) | ognuno il suo schermo e i suoi file | un modo cliente che non simula: centinaia di punti che presuppongono un mondo locale (`f7/motore.md`, §1.6) | L | alto, e la patch cresce molto |
| Passi in comune (§2.1 C) | come sopra | il seme dei numeri casuali è di ScummVM (`SV:common/random.cpp:43-44`), ma i Lua usano `rand()` della libreria C (`SV:common/lua/lmathlib.cpp:186`, seminato a `N:script/script.cpp:938-950`), che è diverso fra Linux e Windows (dedotto); e parte della logica segue il tempo reale (`N:core/events.cpp:175-178`) | L | molto alto: i mondi si separano |
| Due compagnie lontane nello stesso Nuvie | ognuno per conto suo | un secondo centro della simulazione: scheduler, uova, finestra della mappa, luce (`f7/motore.md`, §1.3) | L, molto lungo | molto alto, e cambia il ritmo del gioco |
| Un motore nuovo, alla U6O | — | tutto | anni | la fedeltà |

**Perché a gradini.** Lo stesso tavolo si prova stasera. «Al tavolo» si prova in poche sessioni, è fedele all'originale e non tocca il motore. Il telecomando ci aggiunge la cosa che rende il combattimento un gioco a più mani, ed è piccolo perché la turnazione per membro c'è già (`L:actor.lua:2125-2131`). Insieme danno qualcosa di giocabile senza i lavori lunghi della tabella.

**Come.** Un contenitore su Balthasar, chiuso come dice la regola 16, con Xvfb, la nostra ScummVM, PulseAudio e il VNC sul socket del contenitore; Guacamole con l'estensione Encrypted JSON, o noVNC (§3.2), sotto `/u6f7/tavolo/`, in HTTPS; il biglietto HMAC di 60 secondi, monouso, come primo messaggio (`/data/claude/Termoclino/docs/PROTOCOLLO.md:12-17`). Quelle sere si gioca con una build **senza ritratti personali**, perché lo schermo lo vedono tutti (`f7/server.md`, §7): una copia apposta, perché `ritratti.py` lavora su `build/ul6` (`gioca.sh:7-8`). Il tavolo si accende per la serata e si spegne alla fine, con un tempo massimo (regola 17). Il cronista scrive chi ha guidato chi.

**Il telecomando, con il «chi».** Oggi il motore riceve un tasto e non sa chi l'ha premuto: dal VNC arrivano tutti nella stessa coda (`N:core/events.cpp:188`). Quindi: gli amici col VNC **in sola visione**; i tasti di ogni amico per un canale suo, dalla pagina al WebSocket già autenticato col biglietto, all'aiutante del tavolo, al motore. L'ultimo tratto è un **socket Unix** in una cartella `0700` dentro il contenitore, mai TCP: un socket su `127.0.0.1` lo apre ogni processo della macchina, anche un'applicazione web compromessa. L'aiutante fa due controlli: chi ha il turno, e un elenco bianco dei tasti del combattimento; più un freno di 20 comandi al secondo, come Termoclino (`PROTOCOLLO.md:26`). `pushEvent` mette il tasto nella coda (`SV:common/events.h:498`), ma non dice di chi è: il motore deve **dire** di chi è il turno, che oggi passa in `L:actor.lua:2125-2131` senza dirlo a nessuno, scrivendolo in `vivo.json` o nel canale.

**Che cosa rompe.** I dialoghi a parole chiave sono per una persona alla tastiera: parla chi ha la tastiera di quella scena, gli altri suggeriscono a voce o nella chat della pagina (`f7/forme.md`, M5). Il tempo: nessuno può fermarsi a lungo a leggere un libro. I compagni perdono la loro voce quando li guida un amico (D34). Un combattimento con tre persone che rispondono a turno è più lento di quello da soli. La serata finisce quando l'ospite chiude.

**Che cosa non rompe.** Il karma resta uno, della compagnia (D32). La morte resta quella dell'originale: se cade l'Avatar, KAL LOR vale per tutti, perché la compagnia è una (`L:actor.lua:3928-3974`). Il tempo è uno, perché la compagnia è una.

**Dove nel codice.** Lo stesso tavolo: niente, o la pagina da tavolo (F7.1a). «Al tavolo»: niente nel motore; il contenitore, la pagina, il biglietto, `u6f7.conf`. Telecomando: `N:core/events.cpp` (l'ingresso dei tasti, `:180-213`), `N:core/party.cpp:597-613` (chi ha il turno), il socket del contenitore, `N:misc/live_state.cpp` o il canale (il turno che esce), `N:misc/telemetry.cpp` (chi guidava). Prima, la prova P13, su una copia di `scummvm-it` compilata in scratch.

**Impegno.** «Al tavolo» M, da 2 a 4 sessioni, dopo P2 e P4. Telecomando M, da 3 a 5, dopo P13.

**Rischi.** Il ritardo e il suono. Trovare tre persone libere la stessa sera. La sicurezza di un servizio dal vivo aperto agli amici (regole 8, 16 e 17).

**Fonti.** `f7/motore.md`, §1.2-§1.4, §2.1, §6, D-M2; `f7/server.md`, §8 C, S11; `f7/forme.md`, §3.8, M5; `f7/fedelta.md`, §2.1, §3; `f7/critica_fedelta.md`, G2, M5; `f7/critica_fattibilita.md`, M3; `f7/critica_sicurezza.md`, M2, M3, M4.

### 3.7 La Britannia condivisa, a gradini

**Che cosa.** Un **mondo comune** a più giocatori, con la **trama di ciascuno**. Il mondo comune tiene ciò che è «di Britannia»: porte, oggetti a terra, i bit del mondo, le uova, le scorte finite, e, se la D27 lo vuole, i PNG morti. Ogni giocatore tiene la sua parte: la compagnia con i suoi compagni, gli inventari, il karma, i bit del giocatore, e la trama (rune, pietre lunari, Sfera, Codex, lenti, Cubo, campi di forza, 0x1bf1). È la politica 4.3 di `f7/stato.md`, ed è la stessa soluzione di U6O: mondo comune, storia di ciascuno (`f7/forme.md`, §2.1). Esempio: A apre la porta d'acciaio della bottega di Max, e per B resta aperta; A libera il Santuario dell'Onestà, e per B il campo di forza c'è ancora.

**Che cosa vive chi aspetta.** A turni, **quando gioca uno, gli altri aspettano**: il mondo è uno. Se Marco gioca il venerdì sera, Elena quella sera non gioca. Con quattro amici che giocano tutti la sera è quasi una staffetta di mondi. Oppure si gioca **in parallelo**, su copie dello stesso mondo, e poi si fonde: allora servono regole per i conflitti, come due giocatori che prendono lo stesso forziere. Le due cose vanno scelte, non sommate (D31):

- **uno per volta**: un lucchetto con una scadenza, come la staffetta; la base è il mondo all'inizio della sessione; alla fine basta un confronto a due;
- **in parallelo**: sessioni insieme su copie, una fusione a tre vie, «chi chiude prima vince», e le cose scarse le decide la Sala (D40).

In tutte e due **vale solo il salvataggio composto**. Gli slot vecchi non si caricano in una sessione condivisa: un vecchio salvataggio riporterebbe indietro il mondo degli altri. Il separatore rifiuta una sessione con un `caricamento` che non viene dalla base, perché gli eventi del registro lo dicono (`mappa/registro.py:34-62`).

**Perché a gradini.** All'inizio ogni classe di stato è del giocatore: sono le Britannie sorelle, già giocabili. Poi si sposta nel comune **una classe alla volta**, ognuna con le sue prove (`f7/stato.md`, §4.6):

1. le porte;
2. gli oggetti a terra nelle città;
3. le uova;
4. i bit «mondo» della F6;
5. **solo se la D27 è (b)**: i PNG morti, col ritorno al ripristino. Con la D27 (a), la consigliata, la morte di un PNG resta nella parte di chi l'ha ucciso, e questo gradino non c'è.

Ogni gradino si può fermare o disfare senza perdere le partite.

**Come** (dedotto dal formato, **da provare**: P5, P6):

1. **comporre** il `SAVEGAME` della sessione: i blocchi del mondo comune; al posto delle copie comuni, gli oggetti di trama come li ha quel giocatore; gli inventari della compagnia nel blocco della casella dove si trova; in `OBJLIST` le voci dei suoi membri, la sua coda e il byte dei flag `(mondo & maschera) | (giocatore & ~maschera)`, con una maschera per personaggio (`proprieta_bit.json`, D29);
2. giocare;
3. a gioco chiuso, **separare**: le differenze rispetto alla base vanno al mondo o al giocatore secondo la tabella del §2.4, con un confronto **per insiemi** di oggetti, ignorando i bit che Nuvie cambia da sé caricando (0x01 sugli inventari, 0x02 sulle uova, `mappa/studio/PROGETTO_F6.md:849`), e riconoscendo porte, leve e pile che calano (`f7/stato.md`, §3.9).

Il lanciatore senza schermo fa caricare e risalvare il mondo composto al motore stesso, che così lo controlla (§3.9). Le versioni del mondo stanno in `deposito/`, col registro delle impronte (regola 14).

**Le scelte che chiede** (gruppo E del §7): la trama e gli oggetti unici (D26), i PNG uccisi (D27), i compagni (D28), dove sta lo stato del giocatore (D29), le scorte finite e il ripristino (D30), uno per volta o in parallelo (D31). E il tempo: a turni, un'ora per giocatore (D25); gli appuntamenti alle lune vogliono un orologio comune.

**Le scorte finite.** Le botteghe vendono quasi tutto con `NEW`, a scorte infinite. Fanno eccezione i 16 atti navali, quattro per cantiere (`f6/botteghe.md:111-116`; `src/converse/A072_Trebor.u6s:26`, `180`), il pezzo di mappa di Arturos, la balestra tripla di Gwenneth, la ricompensa di Elad, il libro di Dr Cat. Le uova si riarmano già da sole a 20 caselle (`N:core/egg_manager.cpp:127`). La fonte di ogni ripristino c'è: il mondo di partenza `LZOBJBLK` e `LZDNGBLK` (`N:save/save_game.cpp:97-154`). Ultima Online insegna che un mondo comune consuma ciò che contiene (https://www.raphkoster.com/2006/06/03/uos-resource-system/, letto dalla ricerca), e accumula ciò che si posa: se il motore abbia un tetto agli oggetti in un blocco o attorno al giocatore non si sa (P5).

**Un ripristino del mondo è un fatto della partita.** Se si torna a una versione di prima, lo si annuncia negli Annali, con la regola: chi ha giocato dopo rigioca da lì, oppure la sua sessione si rifonde (D31, D41).

**Dove nel codice.** Tutto fuori dal motore: un compositore e un separatore nati da `anatomia.py` (`f7/prove/stato/`); la tabella `proprieta_bit.json`; il mondo comune in versioni nella Sala. Nel motore niente, se si gioca a turni (`f7/stato.md`, §3.12).

**Impegno.** L, da stimare dopo P5 e P6, che si fanno **prima del punto di scelta**. Il dal vivo con più compagnie nello stesso mondo condiviso è un'altra cosa ancora, e richiede il motore (§3.6, le righe in fondo della tabella).

**Rischi.** Un salvataggio rovinato da una scrittura sbagliata: copie, controlli, versioni. Le incoerenze («il Fabbricante lavora», ma nella tua partita non sei mai stato nella Terra dei Gargoyle). La storia degli altri che svela la tua. Un ripristino è un fatto che Origin non ha scritto: va dichiarato.

**Fonti.** `f7/stato.md`, §1-§4, §6; `f7/forme.md`, §2.1, §2.2, M4; `f7/motore.md`, §1.5, §2.2, §5 (prova 3); `f7/server.md`, §5, §8 B e D; `f7/critica_fedelta.md`, M3, M6; `f7/critica_fattibilita.md`, M11; `f7/critica_sicurezza.md`, G3, M8.

### 3.9 I lanciatori e il banco della Sala

**Il lanciatore senza schermo.** Fa girare la nostra ScummVM con i driver finti di SDL (`SDL_VIDEODRIVER=dummy`, `SDL_AUDIODRIVER=dummy`) e isola configurazione, salvataggi e cartelle XDG, come la prova 2 di `f7/motore.md`. **È uno strumento, non un server di gioco**: il ciclo avanza solo coi comandi del giocatore, e il mondo vive solo attorno a lui (§2.1). Serve a far caricare e risalvare al motore stesso un mondo composto o un salvataggio d'altri, che così lo normalizza (come la F6.8 con `f6/prove/f68/motore-b/confronta.py`), dentro un contenitore senza rete; alla P13; ai collaudi automatici senza Xvfb; e, se si vuole, all'ospite del dal vivo su Balthasar.

**Il lanciatore degli spazi.** Oggi non si fanno girare due istanze in locale: `gioca.sh` usa sempre `build/ul6` col lucchetto su quella cartella (`gioca.sh:19`, `:37-42`), `ritratti.py` vi riscrive i ritratti (`gioca.sh:7-8`), e i salvataggi di ScummVM vanno nella cartella di serie, salvo `SCUMMVM_SAVEPATH`. Il lanciatore degli spazi dà a ogni spazio una copia del gioco, il suo `privato/`, il suo `SCUMMVM_SAVEPATH`, `--config`, XDG e le variabili `U6_*` sue, con le sue guardie (mai `build/ul6`, mai `ul6/`, mai `/data/html/`). Serve ai collaudi con due spazi, e all'utente per un secondo Avatar.

**Il banco della Sala.** La Sala si prova prima dei comandi all'utente, in Docker, solo su `127.0.0.1`: le immagini `httpd:2.4` e `mariadb:11` ci sono già (`docker images`). Due spazi di prova e un «amico finto», chiusi per PID a fine prova. Ogni passo dalla F7.1b in poi si collauda lì.

**Impegno.** I tre insieme, nella F7.0: da S a M.

**Fonti.** `f7/motore.md`, §2.3, §5 (prova 2), D-M6; `f7/critica_fattibilita.md`, M4, M5.

### 3.10 Le strade che non propongo, se la D0 è (a)

- **Un mondo comune per tutti, con un Avatar per giocatore, alla U6O.** U6O esiste: è un MMORPG di fan, nato verso il 2004 e oggi tenuto da Cear Dragon, un motore nuovo in C++ per Windows a 32 bit, con un server che si compila anche per Linux; legge grafica e suoni dalla copia originale, che chi gioca deve avere (https://github.com/CearDragon/ultima-vi-online, ultimo invio 4/9/2026; https://wiki.ultimacodex.com/wiki/Ultima_VI_Online; letti dalla ricerca). Ha tenuto la storia di ciascuno, ma ha dovuto riscrivere i dialoghi in una macchina virtuale sua, con un'altra numerazione dei PNG (per U6O Ariana è l'11, per noi il 13): la nostra mod e la traduzione non vi entrerebbero (`f7/forme.md`, §2.1). Tanti Avatar nello stesso castello rompono la R1, se si gioca la storia di Origin. Per la curiosità c'è la D45.
- **Un motore nuovo nel browser.** Nuvie è di 107 376 righe di C++ e 22 696 di Lua (`f7/motore.md`, §1.6). Rifarlo vuol dire rifare ogni regola dell'originale. C'è anche il porting WebAssembly di ScummVM (`SV:dists/emscripten/README.md`), ma il multigiocatore resterebbe da scrivere ed ENet non funziona nel browser. L, rischio alto.
- **Un gioco nuovo nel portale, MUD o testuale.** È la strada più «persistente», ma lascia il motore e i dialoghi di Origin per un altro gioco. Se la D0 è (b), è una delle tre forme del §3.11. L'utente ha già un MUD in lavorazione, CthulhuMUD su Evennia (`f7/forme.md`, §3.5).
- **ENet o libcurl dentro ScummVM.** ENet parla UDP e non passa da Apache; libcurl chiede `sudo` per le intestazioni e porta TLS dentro il C++ (`f7/motore.md`, §2.4). Un aiutante in Python fa lo stesso lavoro, come il cronista.

### 3.11 Una Britannia che c'è sempre: che cosa costerebbe (D0 b)

Se «persistente» vuol dire **una Britannia dove si entra quando si vuole, e che c'è anche quando si è usciti**, ci sono tre forme. Le scrivo con onestà, perché costano più della prima parte.

| Forma | Che cos'è | Il gioco di Origin | Impegno |
|---|---|---|---|
| **La Britannia condivisa a turni**, con o senza trama (§3.7; D37 b o c) | un mondo comune nel nostro motore; chi entra gioca il suo personaggio, uno per volta o in parallelo con la fusione; senza trama, «eterno 161» o «Britannia dopo il Codex» | intero: motore, mondo e dialoghi | L e oltre; senza trama, i dialoghi parlano ancora della storia, e va deciso che cosa dicono |
| **Più persone insieme nello stesso mondo, ognuna dove vuole** | un mondo vivo attorno a più giocatori lontani | nel nostro Nuvie: un secondo centro della simulazione (§3.6, tabella); oppure un motore nuovo alla U6O, senza la nostra mod | L molto lungo, o anni |
| **Un gioco nuovo nel portale**, ambientato in Britannia, alla Cento Gradini | account, tick, luoghi, persone, come i giochi dell'utente su Balthasar (`/data/claude/OrangeRoad/README.md:3`) | solo l'ambientazione: niente motore né dialoghi di Origin, e i testi nuovi li scriviamo noi | L; è un altro gioco, ma l'utente ne sa già fare |

In tutte e tre la F7.0 e la Sala con gli account (F7.1b) servono lo stesso. Con la D0 (b) la R1 diventa «un solo Avatar per mondo; gli altri sono cittadini, viandanti, cavalieri di un altro mondo», come Seggallion, che dice di venire da un'altra terra e chiede di unirsi (`src/converse/B063_Seggallion.u6s:27`, `:75`, `:100`).

---

## 4. Le prove

### 4.1 Fatte il 15 ottobre

**Dalle ricerche.** Tutte in scratch, su copie, con processi propri chiusi per PID; nessuna porta verso l'esterno; niente nei salvataggi veri, nella configurazione di ScummVM, o in `build/ul6/SAVEGAME`.

| Prova | Esito | Dove |
|---|---|---|
| ENet di ScummVM compilato da solo, ospite e cliente su 127.0.0.1 | funziona; la cartella va inclusa con `-iquote` | `f7/prove/motore/enet_prova.cpp`, `esito_enet.txt` |
| La nostra ScummVM senza schermo | carica il Salvataggio Originale, scrive `vivo.json`; 3,4% di un core; l'ora ferma senza tasti | `f7/prove/motore/esito_senzaschermo_log.txt` |
| Quanto stato cambia in una sessione | fra due salvataggi della stessa partita: 542 byte di `OBJLIST`, 3 byte di flag, 95 posizioni di PNG, 6 blocchi su 69 | `f7/prove/motore/diff_stato.py`, `esito_diff_stato.txt` |
| Anatomia del salvataggio | 16 838 oggetti, 943 uova, 34 attori con inventario; oggetti unici e portatori | `f7/prove/stato/anatomia.py` |
| Conteggio dei bit di dialogo | 347 su 2048, in 198 attori; cinque personaggi con un bit libero | `f7/prove/stato/bit.py` |

**Dalle critiche e da questa revisione** (sola lettura). La critica di fattibilità ha confrontato con `cmp` cinque file del sito pubblicato con `mappa/web/` (uguali). La critica di sicurezza ha misurato porte, contenitori, dischi e permessi (`ss -ltn`, `docker ps`, `lsblk`, `ls -la`) e ha fatto richieste `curl` locali in HTTP. Questa revisione ha rifatto tre di quelle richieste (`/u6mappa/` 403; `/termoclino/` e `/atlantik/` 200 in chiaro; il cookie di Termoclino senza `Secure`), ha controllato a campione la patch per i testi di Origin (§3.2) e ha riletto tre pagine web (Fonti). Nessuna prova nel gioco.

### 4.2 Che cosa resta da provare prima di scrivere certe righe

| Prova | Che cosa dice | Prima di | Come, senza toccare nulla di vero | Impegno |
|---|---|---|---|---|
| **P1** La copia GOG | se la build italiana si applica a una copia GOG; il controllo delle impronte | la F7.2, solo per il kit o per la build costruita sul server (D11 b, c) | confrontare le impronte con `ul6/`; `u6it.py build` su una copia in scratch. Serve una copia GOG, che compra l'utente | S |
| **P2** Lo schermo nel browser | ritardo, suono, tastiera, consumo; Guacamole con Encrypted JSON e, accanto, noVNC con websockify; le prove negative dei tasti (menu del motore); appunti e file spenti | F7.2 da Balthasar, F7.5 | un contenitore chiuso come la regola 16, su un socket o su `127.0.0.1`, prima in locale; Apache dopo, coi comandi all'utente. Scaricare le immagini chiede il permesso | S-M |
| **P3** La catena di un amico sul suo PC | gioco, sincronizzatore, invio al banco della Sala, validatore, cronista dell'amico sul server; anche sotto Wine | la F7.2, solo se D11 (b) | su copie, nel banco della Sala; Wine con le immagini di Balthasar solo col permesso dell'utente | S-M |
| **P4** Quanti giochi regge Balthasar | processori e memoria di ScummVM nei contenitori; il massimo di tavoli | F7.2 da Balthasar, F7.5 | tre istanze su Xvfb propri, misurate, chiuse per PID | S |
| **P5** Comporre un `SAVEGAME` | due giocatori più un mondo comune, caricato nel motore: ogni oggetto al suo posto, il byte dei flag composto, nessun oggetto di trama doppio; **quanti oggetti regge il motore** in un blocco e attorno al giocatore; un caricamento all'indietro in una sessione composta | il punto di scelta | su copie del pacchetto | S-M |
| **P6** Fondere due sessioni | confronto a due (uno per volta) e fusione a tre vie (in parallelo): una apre porte, l'altra prende oggetti; i casi di `f7/stato.md`, §3.9 | il punto di scelta | su copie | M |
| **P7** Gli array 0x600 e 0x1af1 | che cosa sono, nel formato originale | il punto di scelta | sui salvataggi: prima e dopo | S |
| **P10** Gli attori liberi | quanti slot di attore restano per un personaggio nuovo e permanente | D34 (b) o (c) | contare sui dati del pacchetto (le creature di passaggio usano dal 203 in su) | S |
| **P11** Un dialogo detto a due | l'interprete dei listati con i bit «già detto» per giocatore | D43 (a), solo se serve | dopo aver allineato `NEW` di 0 (D44) | S |
| **P12** La serata di prova | se la serata a più mani piace: allo stesso tavolo, con un cambio di mano **a metà di una missione con indizi** (Stonegate, il mantra di un santuario) e il passaggio di consegne scritto | prima della F7.1, facoltativa: aiuta la D0, la D1 e la D47 | a casa dell'utente, su una copia della partita, con un giocatore vero; nessun codice | S |
| **P13** Il telecomando con il «chi» | se un comando mandato dal canale di un amico guida il compagno giusto nel suo turno; **la prova negativa**: un tasto fuori elenco, o del giocatore sbagliato, non arriva al motore; il tasto dal VNC dell'ospite passa; il turno esce verso la pagina | F7.6 | una ScummVM senza schermo su una copia, compilata in scratch da una copia di `scummvm-it` (che non si tocca); comandi da un socket Unix locale. *`pushEvent` è letto nel codice, non provato* | S-M |
| **P14** Ultima VI Online | com'è un Ultima VI a più giocatori | solo se D45 (b) | il server per Linux compilato dal sorgente in un contenitore usa e getta, `--network none` o una porta diversa dalla 22 solo su `127.0.0.1`, con una copia del gioco in sola lettura; l'archivio trattato come non fidato | S-M |
| **P15** Le porte chiuse della Sala | una richiesta anonima a un file sentinella in `/data/u6f7/` e a ogni cartella del codice dà 403 o 404; per indirizzo IP in HTTP, tutto `/u6f7/` e il WebSocket danno 403 | la fine della F7.1b | `curl` anonimi dopo l'installazione | S |
| **P16** Un salvataggio guasto | se il motore rifiuta o cade con un `OBJLIST` o un `OBJBLK` fuori misura; se la lettura completa e la riscrittura canonica lo fermano | la F7.3 | nel lanciatore senza schermo, in un contenitore senza rete, su copie | S |

Le sigle delle ricerche: P1-P4 erano P-S1…P-S4 di `f7/server.md`; P5-P7 erano P-S1…P-S3 di `f7/stato.md`; P10 viene da `f7/motore.md`, §2.1; P11 da `f7/riuso.md`, D-R9; P12 da `f7/forme.md`, §6; P14 da `f7/forme.md`, D-F9. P15 e P16 sono nate dalla revisione (§8). Nei file di prova si scrivono F7-P1…F7-P16.

**L'ordine utile.** Prima P12, se c'è un amico (aiuta a decidere la forma). Poi, dopo la F7.0, che dà i lanciatori, in scratch e in parallelo: P5, P6 e P7, che decidono la Britannia condivisa **prima** del punto di scelta; P2 e P4 prima della F7.2 da Balthasar; P16 prima della F7.3; P13 solo se il dal vivo resta in gioco.

---

## 5. Roadmap

Ogni passo si pubblica da solo e lascia **il sito e il gioco in ordine**: il portale dell'utente funziona come prima, `gioca.sh` gioca come prima. Prima di aprire un passo si rileggono i file di `mappa/`. Ciò che tocca `/etc`, systemd o `/data/html/` si consegna all'utente come comandi, con `apache2ctl configtest` prima del `reload`. Ogni passo che tocca cronista, motore o dialoghi rifà i banchi della F6: il banco del cronista, `tools/test_u6interp.py`, `tools/test_build.py`, il confronto della F6.8 (`f6/prove/f68/motore-b/confronta.py`), `citazioni_ferme.py` (`mappa/studio/PROGETTO_F6.md:1660`). La colonna «Si collauda così» dice quali, e che cosa deve restare intatto.

| Passo | Contenuto | Tocca | Dipende da | Impegno | Si collauda così | Alla fine si vede |
|---|---|---|---|---|---|---|
| (**P12, facoltativa**) | la serata di prova allo stesso tavolo (§3.3, §3.6) | niente | un amico | S | — | se la serata a più mani piace |
| **F7.0 Lotto zero** | il backup (D41); `stato_di` sui 159 passi originali e l'elenco degli oggetti unici, come solo dato (D42); i due piccoli aperti della F6 (D44); il lanciatore senza schermo (D8), il lanciatore degli spazi e il banco della Sala (§3.9); l'impronta della build (regola 18) | uno script di backup e una riga del crontab dell'utente (senza `sudo`); `W:dati/catalogo.json`; `tools/u6interp.py`, `tools/test_u6interp.py`, `tools/README.md`, `traduzione/bug_originali.md`; forse `scummvm-it/engines/ultima/metaengine.cpp`; i lanciatori nuovi in `mappa/` | D41, D42, D44, D8; la forma non serve | M, 3-5 | `test_u6interp.py` (per `NEW` di 0), `citazioni_ferme.py`; un ripristino del backup in scratch; due spazi col lanciatore degli spazi; `cmp` di `build/ul6`, `md5` del binario, il sito pubblicato non toccato | un backup ogni notte, provato; il catalogo che sa «di chi» è ogni passo |
| **F7.1a Gli Annali nel portale** (§3.1) | il pubblicatore come specchio, che scrive in `privato/` del portale; la pagina degli Annali, l'Albo con «Riferito a Lord British», le lune affiancate; se piace, la pagina da tavolo | il pubblicatore in `mappa/`; una pagina e una voce di `W:api.php` | F7.0; D16, D24, D25, D38 | S-M, 2-3 | il banco del cronista non serve (il cronista non cambia); il pubblicatore legge in sola lettura; `gioca.sh` gioca | gli Annali con la partita dell'utente, e una seconda Britannia se ne gioca una |
| **F7.1b La Sala con gli account** (§3.1), quando la D9 dà un nome | `/u6f7/` con il Core e gli inviti; MariaDB; `/data/u6f7/` con ingresso, validatore e deposito; HTTPS obbligato; i limiti; il pubblicatore verso la Sala, col dizionario privato e lo spoiler per persona; lo script di pubblicazione della Sala; il backup della Sala con la prova di ripristino | nuovi: l'area, il Core copiato, il validatore; comandi all'utente: la cartella in `/data/html/`, `/data/u6f7/`, `u6f7.conf`, `/etc/u6f7/config.php`, la base se non in Docker | F7.1a; D5, D13, D14, D15, D17, D18, D19, D39, D40 | M-L, 5-7 | nel banco della Sala con due spazi e due account, prima dei comandi all'utente; poi P15; il cronista e `api.php` uguali al byte | l'utente entra nella Sala col suo account, e manda il primo invito |
| **F7.2 Gli amici entrano** (§3.2) | secondo D10 e D11: il contenitore del gioco con lo schermo nel browser, il biglietto, il cronista dell'amico chiuso (D46); oppure, con D11 (b), il sincronizzatore, il kit e la ScummVM per Windows | nuovi: contenitore, pagina, biglietto, cronista dell'amico; oppure sincronizzatore e kit; la Sala | F7.1b; P2 e P4 da Balthasar, P1 e P3 per il PC; D10, D11, D46 | M-L, 5-10 | 1 spazio dell'utente + 1 «amico finto» nel banco; il banco del cronista (il cronista dell'amico è lo stesso codice); `ss -ltn` prima e dopo: nessuna porta nuova; le prove negative dei tasti | un amico invitato gioca la sua partita, e le sue notizie arrivano negli Annali |
| **F7.3 La staffetta** (§3.3) | lo spazio comune della staffetta col suo cronista; il turno con scadenza; le consegne; il finale insieme; il campo `giocatore` nella testata di ScummVM; il salvataggio letto, riscritto e tenuto in versioni; il controllo della build | `N:misc/telemetry.cpp`, `mappa/registro.py`, `tools/scummvm-it.patch`; la Sala; il validatore | F7.2 (la macchina del cronista); P16; D12, D32, D35, D47 | M, 3-5 | 2 «giocatori» sulla stessa staffetta, con un caricamento all'indietro; il banco del cronista con un gruppo nuovo «staffetta»; il confronto della F6.8 (il motore cambia) | «Capitolo 4 di Rinaldo l'Avatar, giocato finora da Elena e da Rinaldo», con le consegne di ciascuno |
| **F7.4a Le tracce, prima parte** (§3.4) | il canto di Iolo su un altro Avatar; il libro dei viandanti nella Sala, a testo libero con «chiedi un indizio»; il diario con le altre Britannie; il ricevitore | `mappa/cronista.py`; il ricevitore in `mappa/`; la Sala | F7.1b (le notizie); D20, D21, D22, D23 | M, 4-6 | 2 spazi che si scambiano notizie; il banco del cronista; le prove del canto (`mappa/studio/TELEMETRIA.md`, §10.7); la purista: niente di nuovo a comodità spente | al bivacco Iolo canta: «In un altro mondo, si narra…» |
| **Prove prima della scelta** (§4.2) | P5, P6, P7; P2 e P4 prima della F7.2; P13 se il dal vivo resta in gioco | niente: scratch e copie | dopo la F7.0, in parallelo | M | — | i numeri per scegliere |
| **Punto di scelta** | con la prima parte giocata e le prove fatte, si decide che cosa viene dopo: la F7.4b, il dal vivo (F7.5, F7.6), la Britannia condivisa (F7.7), tutte in fila, o niente | — | D3, D4 riprese con l'esperienza; D26-D31, D33, D34, D36, D37, D43, D45 | S | — | — |
| **F7.4b Le tracce, seconda parte** (§3.4) | l'eco in ScummVM, letta guardando o al bivacco; il fuoco fatuo, raro | un modulo nuovo in `N:misc/`, `tools/scummvm-it.patch`, `traduzione/scummvm_extra.po`; `mod/converse/` e `traduzione/dialoghi.po` per il fuoco fatuo | il punto di scelta; D21, D23 | M, 4-6 | `test_build.py`, il confronto della F6.8; i 71 listati della mod uguali salvo il fuoco fatuo | a Despise, guardando la roccia, un segno lasciato da un viandante |
| **F7.5 «Al tavolo»** (§3.6) | il contenitore con la nostra ScummVM e il suono, sotto `/u6f7/tavolo/`, il biglietto, la build senza ritratti personali; la tastiera che passa di mano per scena; i ruoli fuori dal motore | nuovi: contenitore e pagina; comandi all'utente per `u6f7.conf` | F7.1b; P2, P4; D4 (a) | M, 2-4 | 1 ospite + 2 browser; il desktop dell'utente mai esposto; nessuna porta nuova; il tavolo si spegne da solo al tempo massimo | venerdì sera tre amici nella stessa compagnia, dal browser |
| **F7.6 Il telecomando** (§3.6) | il VNC in sola visione, il canale dei tasti con l'identità, la tabella giocatore → compagno, i due controlli, il turno che esce verso la pagina, chi ha guidato chi nel registro | `N:core/events.cpp`, `N:core/party.cpp`, `N:misc/live_state.cpp`, `N:misc/telemetry.cpp`, `tools/scummvm-it.patch`; la pagina del tavolo | F7.5; P13 | M, 3-5 | il confronto della F6.8 (il motore cambia); la prova negativa della P13 nel tavolo vero | nelle fogne il turno di Dupre va a Marco, e solo a lui |
| **F7.7 La Britannia condivisa** (§3.7) | compositore e separatore; `proprieta_bit.json`; il mondo comune in versioni, col registro delle impronte; poi un gradino per volta: porte, oggetti a terra, uova, bit del mondo, e i PNG morti solo con D27 (b) | nuovi strumenti in `mappa/` o `tools/`; la Sala; `W:dati/` | il punto di scelta; P5-P7; F7.0 (D42); D26-D31 | L, da stimare dopo P5 e P6 | 2 giocatori + 1 mondo, su copie; nessun salvataggio vero scritto senza una decisione (regola 9) | A apre la porta di Max, e B la trova aperta; il santuario di B resta da liberare |

**Totale.** La prima parte, F7.0-F7.4a: **da 22 a 36 sessioni** (F7.0 3-5, F7.1a 2-3, F7.1b 5-7, F7.2 5-10, F7.3 3-5, F7.4a 4-6). Se non gioca nessun altro, la parte utile è F7.0 e F7.1a: **da 5 a 8**. Le prove prima della scelta: M. Dopo il punto di scelta: la F7.4b da 4 a 6; il dal vivo, F7.5 e F7.6, da 5 a 9; la Britannia condivisa, F7.7, un lavoro lungo, da stimare dopo P5 e P6. Sono stime di massima, più alte di quelle della prima stesura (14-28) perché la critica di fattibilità ha contato i pezzi che le schede stesse elencano. Vanno rifatte dopo P1, P2, P3 e le prime sessioni della F7.1b, come nella F6 (`mappa/studio/PROGETTO_F6.md:1353`).

**Che cosa si può fare in parallelo.**

- **F7.0** si fa subito: non dipende dalla forma. La classificazione `stato_di` (D42) può andare accanto alla F7.1a.
- **Le prove prima della scelta** si fanno in scratch dopo la F7.0, in parallelo ai passi.
- **F7.3 e F7.4a** possono andare insieme dopo la F7.2, perché toccano parti diverse; ma il cronista si tocca in tutte e due: le sue modifiche vanno in fila, rifacendo i gruppi del banco del cronista.
- **F7.5** chiede solo gli account della F7.1b e le prove P2 e P4: se l'utente vuole il dal vivo presto, può andare accanto alla F7.2 (D4 b).

**Che cosa si gioca presto.** Lo stesso tavolo, da stasera. Dalla F7.1a gli Annali con le partite dell'utente; dalla F7.2 il primo amico; dalla F7.3 la staffetta; dalla F7.4a le tracce nel gioco.

### 5.1 Le partite già avviate

**Il portale dell'utente** (la cartella del sito: `U6_SITO`, di serie `sito/`) resta dov'è e com'è, dietro la sua password. La cronaca pubblicata ha zero partite (`mappa/studio/PROGETTO_F6.md:1688`): non c'è niente da importare, e diventa lo spazio dell'utente così com'è (D16). Appunti e ritratti restano suoi. `pubblica.sh` non cambia; la F7.1a vi aggiunge una pagina, che si pubblica come ogni passo.

**Gli altri salvataggi.** `build/ul6/SAVEGAME` è ancora quello del pacchetto (`mappa/studio/PROGETTO_F6.md:855`); l'unico salvataggio di ScummVM è un autosalvataggio del 24 settembre a inizio partita (`f7/stato.md`, §1.2). La F7 non li scrive.

**Le partite degli amici** nascono nuove. Se arriva la Britannia condivisa, il mondo comune parte dal salvataggio del pacchetto, e le parti di ciascuno restano sue (`f7/stato.md`, §4.6).

---

## 6. Che cosa resta aperto, e le cose trovate per strada

**Gli aperti della F6 che la F7 eredita** (`mappa/studio/PROGETTO_F6.md:1676-1684`), con il loro posto qui:

| Aperto | Qui |
|---|---|
| Decidere il motore della F7 | D2, dopo la D0 |
| `tools/u6interp.py` con `--motore scummvm`: `NEW` di 0 crea ancora una moneta | D44, F7.0 |
| Il pulsante Salva acceso su un vecchio salvataggio nello slot 1 | D44, facoltativo |
| Le differenze di Nuvie al caricamento | contano per la fusione: si ignorano (§3.7) |
| I bit per personaggio che si esauriscono | lo stato del giocatore sta nel server (§2.4, D29) |
| L'interprete dei listati come pezzo da valutare | D43, P11 |
| Gli altri piccoli (spoiler di «che cosa non c'è», la riga di Dr Cat, `icone.png`, i facoltativi della F6.7, il pesce di Papà) | non toccano la F7; lo spoiler diventa comunque per persona (D18) |

**Una precisazione su `mappa/studio/PROGETTO_F5.md:1143`** («Nessuna proposta di questo documento la ostacola»). È vero per le Britannie sorelle. Per un mondo condiviso ci sono tre cose da cambiare che la F5 non poteva sapere: il caricamento è del giocatore, e in un mondo comune nessuno può riportare indietro anche gli altri (`mappa/registro.py:34-80`); il registro degli eventi conosce una sola compagnia, con l'Avatar attore 1 (`mappa/studio/TELEMETRIA.md:67`, `:98-99`); lo stato del giocatore nei flag del mondo (`f7/riuso.md`, §5).

**Trovate per strada, fuori dalla F7** (`f7/server.md`, §1.5; `f7/critica_sicurezza.md`, L9). Le scrivo perché l'utente le sappia; **non sono pendenze di questo progetto**, e non le tocco.

- **I dati privati del portale non hanno un backup.** Nel crontab dell'utente ci sono i backup di altri giochi, ma niente per `privato/` nella cartella del sito. Oggi la cronaca ha zero partite, quindi non si perde niente; ma il backup va fatto prima della F7 (D41).
- **Un `appunti.sqlite` fuori posto.** In `privato/` c'è un `appunti.sqlite` di www-data del 24/09, fuori da `appunti/` (`ls -la` di `privato/`, 15/10). Va capito se è un resto da escludere dal backup.
- **Il desktop dell'utente è servito da `x11vnc`** con `-shared -forever` sulla porta 5900, su tutte le interfacce, con una password (`-rfbauth`). Il VNC non cifra. Se il router la inoltra verso Internet non si è potuto vedere: **da controllare dall'utente**. Una via possibile, da decidere fuori dalla F7: `-localhost` più un tunnel SSH. Per la F7 vale una regola sola: quel VNC non si dà mai a un amico.
- **Atlantik e Termoclino rispondono in chiaro per indirizzo IP.** Sul :80, per IP, le loro pagine rispondono 200, il cookie di Termoclino nasce senza `Secure`, e il WebSocket di Termoclino risponde in chiaro, perché il `ProxyPass` sta nel contesto del server (`/data/claude/Termoclino/deploy/apache-termoclino.conf:17`). Il portale no, grazie a `SSLRequireSSL`. Se il :80 sia raggiungibile da Internet per IP dipende dal router.
- **L'HSTS del sito** oggi è `max-age=0`, dal 16/09/2026 (`/etc/apache2/sites-enabled/000-default-le-ssl.conf:212`); prima era di un anno. La nota della memoria sull'HSTS è quindi in parte superata; la regola del sottopercorso resta comunque la scelta giusta (regola 8).

---

## 7. Le decisioni che servono

Per ogni domanda la prima opzione è quella che consiglio, con il perché e l'impegno. Fanno eccezione la **D0** e la **D9**: chiedono che cosa vuoi tu e chi gioca con te, e lì non consiglio. Le consigliate stanno insieme: se, dopo la D0 e la D9, vanno bene tutte, basta dirlo. Ma ognuna è scritta per reggere da sola.

**I numeri.** Le decisioni da D1 a D45 tengono il numero della prima stesura, anche dove la revisione ne ha cambiato il testo (lo dice «rivista»). Le tre nate dalla revisione sono **D0**, che viene prima di tutte, e **D46** e **D47**, messe nel gruppo a cui appartengono. La **D9** tiene il suo numero ma sta in testa, accanto alla D0, perché va chiesta per prima. La sigla fra parentesi dice da quale decisione delle ricerche, o da quale rilievo delle critiche, viene; la tabella completa è in `f7/corrispondenze.md`. Nel codice e nei file di prova si scrivono F7-D0…F7-D47.

**Quando servono.**

- **Adesso, le sei domande**: D0 (che cosa vuol dire persistente), D9 (chi gioca), D1 (la forma), D2 (il motore), D3 (di chi è il mondo), D41 (il backup). Se la D0 è (b), anche la D37 va presa adesso.
- **Per la F7.0**, che non dipende dalla forma: D8, D42, D44.
- **Prima della F7.1a**: D16, D24, D25, D38.
- **Prima della F7.1b**: D5, D13, D14, D15, D17, D18, D19, D39, D40.
- **Prima della F7.2**: D10, D11, D46.
- **Prima della F7.3**: D12, D32, D35, D47. **Prima della F7.4a**: D20, D21, D22, D23.
- **Al punto di scelta**: D4 (ripresa), D26-D31, D33, D34, D36, D37 (se la D0 è a), D43, D45.

### A. Che cosa vuoi, chi gioca, la forma e il motore (da decidere per prime)

**D0. Che cosa vuol dire per te «persistente»** (nuova; `critica_fedelta.md` G1). La richiesta dice «ambientazione originale ma persistente». L'originale è a un giocatore e ha una fine; la persistenza no.

- (a) **Giocare *Ultima VI*, la sua storia, con altri**, con qualcosa che resta fra una sera e l'altra: gli Annali, le tracce, la staffetta, forse il mondo comune. È la lettura della prima stesura. Si comincia con poco: la prima parte, da 22 a 36 sessioni (§5).
- (b) **Una Britannia che c'è sempre**, dove più persone entrano col loro personaggio, come Cento Gradini, con la trama di Origin o senza («eterno 161», «dopo il Codex»). Col motore di Origin è un lavoro lungo e si gioca uno per volta; insieme e ognuno dove vuole chiede un motore nuovo o un gioco nuovo nel portale (§3.11). L e oltre.
- (c) **Tutte e due, in quest'ordine**: prima la (a), poi la (b) al punto di scelta. La prima parte serve anche alla (b): gli account, la Sala, il backup, la classificazione «di chi è».

*Qui non consiglio: è il senso della tua richiesta.* Da questa risposta dipendono la R1 (D38), la D1, la D3 e la D37.

**D9. Chi sono i giocatori** (`forme.md` D-F2; rivista, `critica_fedelta.md` G2, `critica_fattibilita.md` L6). Quattro domande semplici:

1. **con chi** giocheresti (dei nomi, oppure «nessuno, per ora»);
2. **dove** sono (nella stessa stanza, nella stessa città, lontani);
3. **quando** (la stessa sera, oppure ognuno quando può);
4. **con quale sistema** giocano (Windows, Linux, Mac).

*Qui non consiglio: sono fatti.* Che cosa ne segue:

- (a) **Pochi amici fidati, da due a sei, invitati dall'utente, ognuno con la sua copia del gioco.** È la misura di tutte le forme proposte; la fiducia fra amici semplifica i controlli; la riservatezza resta gestibile. Se sono vicini, si comincia dallo stesso tavolo (D10 a).
- (b) **Nessuno, per ora: solo l'utente, con più Avatar e più campagne.** Allora la F7 utile è la F7.0 e la F7.1a, da 5 a 8 sessioni; gli account, gli inviti e i gettoni aspettano un nome.
- (c) Una comunità aperta di appassionati. Sconsigliata: chiede di dare fuori la traduzione, che contiene testo di Origin, e una moderazione vera. L.

**D1. La forma del gioco a più giocatori** (`forme.md` D-F1; `fedelta.md` DF1, DF2; `server.md` S11; rivista). Dal vivo, a turni, asincrono.

- **(a) A tappe, prima l'asincrono, e prima ancora lo stesso tavolo.** La serata in casa per provare (P12); gli Annali nel portale (F7.1a); poi, quando ci sono amici, la Sala, gli amici che giocano ognuno la sua partita e la staffetta; poi le tracce fra le Britannie. Soltanto dopo, a un punto di scelta e con i numeri delle prove, il dal vivo «al tavolo» e il telecomando, o la Britannia condivisa. **Consigliata se la D0 è (a) o (c)**: tiene un solo Avatar per storia, il gioco di Origin com'è; dà qualcosa da fare subito, anche senza amici; lascia aperte tutte le strade. Impegno: la prima parte da 22 a 36 sessioni, da 5 a 8 senza amici (§5).
- (b) Prima il dal vivo: «al tavolo», poi il telecomando (§3.6). È la forma più «insieme», ma chiede serate a orario fisso, un servizio dal vivo sul server. M-L, da 5 a 9 sessioni dopo la F7.1b.
- (c) Prima la Britannia condivisa (§3.7). È la più «persistente» col motore di Origin, ma scrive nei salvataggi ed è la più rischiosa; per molto tempo non c'è niente da giocare, e si gioca uno per volta. L. **È la strada se la D0 è (b) e si tiene il gioco di Origin.**
- (d) Un mondo comune per tutti, con un Avatar per giocatore, alla U6O. Chiede un motore nuovo (§3.10); con la storia di Origin rompe la R1. Anni.

**D2. Il motore della F7** (`motore.md` D-M1). La F6.8 lo dava per scontato (`mappa/studio/PROGETTO_F6.md:1703`); non lo è.

- **(a) La nostra ScummVM, col mondo condiviso fuori dal motore.** Il mondo comune, se arriva, vive nella Sala e passa coi file. **Consigliata** se la D0 è (a) o (c): tiene il gioco di Origin com'è, non chiude nessuna forma (l'asincrono subito, il dal vivo dopo, in ScummVM), e riusa tutta la F5-F6. Impegno: S-M nel motore, il resto fuori, da M a L secondo le tappe.
- (b) Un motore nuovo, nel browser o nel portale, che riusa i dati del gioco, come U6O. L molto lungo, con molta fedeltà persa (§3.10).
- (c) Un gioco nuovo nel portale, ambientato in Britannia, alla Cento Gradini. L; è un altro gioco. Con la D0 (b) è una delle tre forme del §3.11.

**D3. Di chi è il mondo** (`stato.md` D-S1; `fedelta.md` DF1; `forme.md` D-F4). Mondi separati con eco, o un mondo unico?

- **(a) Le Britannie sorelle**: un mondo per ciascuno, con le tracce degli altri; e la porta aperta, al punto di scelta, alla Britannia condivisa con la trama di ciascuno, un gradino alla volta (§3.7). **Consigliata se la D0 è (a) o (c)**: la storia resta intera per ogni Avatar, i 200 dialoghi e il finale non si toccano; il gradino dopo si prova e si può disfare. Impegno: dentro la prima parte; L il resto.
- (b) Solo le Britannie sorelle, per sempre. Fedele e leggero, ma il mondo non è mai comune. Dentro la prima parte.
- (c) Subito la Britannia condivisa con la trama di ciascuno, senza il primo gradino. L, senza niente da giocare per molto tempo. Con la D0 (b), insieme alla D37.
- (d) Un mondo unico per tutti, trama compresa. Sconsigliata: un Codex e un finale solo, e il primo che finisce chiude la storia per tutti (`N:usecode/u6_usecode.cpp:922-962`). M a turni, L e oltre dal vivo.

**D4. Il gioco insieme dal vivo** (`motore.md` D-M2; `fedelta.md` DF2; `server.md` S11; `forme.md` M5; rivista). Una partita dal vivo in Nuvie, con due compagnie lontane, è un lavoro molto lungo (§3.6). Con la compagnia unita no.

- **(a) Lo stesso tavolo subito, se gli amici sono vicini; il dal vivo dal browser al punto di scelta, a due gradini:** prima «al tavolo» (una sola partita su Balthasar, lo schermo nel browser, la tastiera che passa di mano per scena, i ruoli di cartografo, scrivano e lettore del Compendio), poi il telecomando (in combattimento ogni amico guida il suo compagno, col VNC in sola visione e i tasti per un canale con la sua identità). **Consigliata**: lo stesso tavolo non costa niente; «al tavolo» non tocca il motore ed è fedele all'originale; il telecomando è piccolo perché la turnazione per membro c'è già; i ruoli tengono gli amici nel gioco anche fuori dal combattimento. Impegno: nessuno, poi M più M, da 5 a 9 sessioni.
- (b) «Al tavolo» subito, accanto alla F7.2. M in più nella prima parte.
- (c) Clienti che disegnano, o due compagnie nello stesso mondo. L, rischio alto o molto alto.
- (d) Niente dal vivo, mai: la F7 resta asincrona.

**D5. Dove sta la rete** (`motore.md` D-M3; `server.md` S4; rivista, `critica_sicurezza.md` M1).

- **(a) Fuori dal motore, solo dalla 443 e solo in HTTPS.** Il motore scrive e legge file, come fa da tre fasi; un aiutante in Python parla con la Sala. Ogni servizio nuovo ascolta su `127.0.0.1` o su un socket Unix, sotto `/u6f7/`, in un `conf-available/u6f7.conf` che l'utente installa con `a2enconf`: `SSLRequireSSL` su tutto `/u6f7/`, il `ProxyPass` del WebSocket dentro quel `<Location>`, il cookie sempre `Secure` (regola 8). **Consigliata**: è la strada del cronista e quella di Termoclino, CthulhuMUD e del terminale web; non chiede porte né librerie nuove; e chiude la strada in chiaro che oggi resta aperta per IP ad Atlantik e Termoclino. S-M.
- (b) ENet dentro ScummVM, già compilabile, con una porta UDP aperta. Solo per il dal vivo. M.
- (c) libcurl dentro ScummVM: `sudo` per `libcurl4-openssl-dev`, poi `./configure`; TLS e chiavi nel C++. M.

**D8. Il lanciatore senza schermo** (`motore.md` D-M6; rivista, `critica_fattibilita.md` M4).

- **(a) Subito, nella F7.0, come strumento**, insieme al lanciatore degli spazi e al banco della Sala (§3.9): isola configurazione, salvataggi e XDG; normalizza col motore stesso un mondo composto o un salvataggio d'altri, in un contenitore senza rete; serve alla P13, ai collaudi senza Xvfb e alle istanze in locale. **Consigliata**: costa poco e serve prima di quanto pensava la prima stesura, che lo legava al punto di scelta. Da S a M, coi tre pezzi insieme.
- (b) Anche come ospite del dal vivo su Balthasar. S in più, nella F7.5.
- (c) Un server di gioco con un tick dentro Nuvie, un mondo che continua da solo. L, e resta un mondo attorno a un punto solo (§2.1); un mondo che continua si fa meglio fuori dal gioco (D25).

### B. Dove giocano, e la staffetta

**D10. Dove giocano** (`server.md` S2; `forme.md` D-F3; rivista, `critica_fedelta.md` G2, `critica_sicurezza.md` G1).

- **(a) Allo stesso tavolo chi è vicino; da Balthasar, dal browser, chi è lontano.** Lo stesso tavolo: la serata in casa dell'utente, col suo gioco e il portale su un secondo schermo; nessun costo, o S per la pagina da tavolo. Da Balthasar: il gioco in un contenitore chiuso per ciascuno (regola 16), lo schermo nel browser. **Consigliata**: lo stesso tavolo è il più fedele, come si giocava nel 1990, e dice subito se la serata piace; da Balthasar la traduzione non esce mai. Nessun costo, poi M-L dopo P2 e P4.
- (b) Secondo la forma, sul PC di ciascuno per l'asincrono e la staffetta, con la sua copia e il sincronizzatore; «al tavolo» su Balthasar. Solo con la D11 (b). M ciascuna, più la catena su Windows (P3).
- (c) Sempre su Balthasar dal browser, anche chi è vicino. M; si perde la serata in casa.
- (d) Il desktop dell'utente via VNC. **Da escludere** (§3.2).

**D11. La versione italiana per chi gioca lontano** (`server.md` S3; `riuso.md` D-R10; `forme.md` D-F3; rivista, `critica_sicurezza.md` G1, `critica_fattibilita.md` M10, `critica_fedelta.md` M8). *È una scelta dell'utente sul suo vincolo. Non è un parere di diritto: le ricerche e le critiche non l'hanno dato.*

- **(a) Nessun kit nella prima parte: chi è lontano gioca da Balthasar** (D10 a). La traduzione non esce mai dal server; l'amico dichiara la sua copia. **Consigliata**: è la strada che rispetta di più il vincolo (`f7/server.md`, §2.2), e con il cronista dell'amico già sul server (D46) costa poco di più. Il prezzo: lo schermo nel browser, il suono da costruire, le risorse di Balthasar. M-L, dentro la F7.2.
- (b) **Il kit privato, che è un allentamento del vincolo, solo con un tuo sì esplicito.** Il kit contiene la traduzione intera dei testi di Origin, leggibile anche senza la copia, e tre tabelle e il marcatore come file interi (`u6it_*.tab`, `U6IT.TXT`); il controllo delle impronte serve solo a non rovinare una copia diversa; ciò che protegge il kit è l'account. Se lo scegli, con queste difese: un segno per ogni amico dentro il kit (una riga in `U6IT.TXT` con l'identità dell'invito); lo scaricamento solo da PHP dopo l'accesso, mai come file statico, con `Cache-Control: private, no-store`; un registro di chi scarica e quando, un numero massimo di scaricamenti, un kit che scade con la build; nessun kit a chi non ha dichiarato la sua copia; la ScummVM per Windows consegnata con la patch dei sorgenti (GPL). Prima la prova P1. M, più la ScummVM per Windows M e la P3.
- (c) Più stretta: il server costruisce la build di ogni amico dalla sua copia, caricata da lui, e la usa solo nel suo contenitore. Prova vera del possesso, ma i file originali dell'amico arrivano sul server. M, sopra la (a).
- (d) Gli amici giocano in inglese, con la loro copia e senza la mod. Sconsigliata: perdono la traduzione e le correzioni della F3-F6, e i due mondi non sono più lo stesso gioco.

**D12. Quanti Avatar in un mondo** (`forme.md` D-F4).

- **(a) Uno per mondo, sempre.** Ognuno è l'Avatar della sua Britannia, e gli altri sono «un altro straniero»; nella staffetta e nel dal vivo l'Avatar è uno, giocato da più mani. **Consigliata**: rispetta la storia (R1); con la D0 (b) diventa «un Avatar per mondo, gli altri cittadini o viandanti». Nessun costo proprio.
- (b) Molti Avatar nello stesso mondo. Sconsigliata se si gioca la storia di Origin (R1).

**D46. Dove gira il cronista di un amico** (nuova; `critica_fattibilita.md` G1).

- **(a) Sul server: un cronista per amico, in un contenitore senza rete,** che legge solo ciò che il gioco dell'amico ha scritto: dal contenitore del gioco, se gioca da Balthasar; dal sincronizzatore, passato dal validatore, se gioca sul suo PC. Niente pagine personali all'inizio (D15). **Consigliata**: il cronista su Windows non parte (`fcntl`, `O_NOFOLLOW`: §2.1), e sul PC vorrebbe i dati del sito, che contengono nomi tratti da Origin; sul server è lo stesso codice, chiuso. La stessa macchina serve alla staffetta (D47). M, dentro la F7.2.
- (b) Sul PC dell'amico, solo se ha Linux: il cronista e i dati del sito escono, e la D11 (b) diventa più larga. M.
- (c) Nessuna notizia per chi gioca sul suo PC: negli Annali c'è solo la partita. S.

**D47. Lo spazio e la memoria della staffetta** (nuova; `critica_fedelta.md` G3, `critica_fattibilita.md` G2).

- **(a) Uno spazio comune ai giocatori della staffetta, sul server, con un cronista in un contenitore; e un passaggio di consegne scritto a ogni capitolo.** Nello spazio stanno la cronaca dell'Avatar, le conversazioni, gli appunti e il quaderno, visibili a chi partecipa e a nessun altro: un'**eccezione esplicita** alle regole 4 e 5, che chiedo. Le consegne sono tre righe libere di chi lascia. **Consigliata**: *Ultima VI* non ha un registro delle missioni, e chi prende il turno senza memoria non sa che cosa fare; e solo così i capitoli finiscono nella stessa cronaca, coi rami e la regola sui caricamenti. Dentro la F7.3, sopra la macchina della D46.
- (b) Nessuno spazio comune: solo le consegne scritte, e la cronaca di ogni capitolo nello spazio di chi l'ha giocato, riunita a mano negli Annali. S, ma la memoria è poca e la cronaca è spezzata.
- (c) Ogni capitolo nello spazio di chi gioca, senza consegne. Sconsigliata: chi arriva non ha memoria, e i rami non si vedono fra le cronache.

### C. Identità, spazi e accesso

**D13. Come entrano gli amici** (`server.md` S1; `riuso.md` D-R1; rivista, `critica_sicurezza.md` M9, `critica_fattibilita.md` L7).

- **(a) Account personali, su invito, in un'area nuova sotto `/u6f7/`, col Core di Atlantik, dalla F7.1b.** Registrazione aperta spenta; inviti monouso, con scadenza (per esempio 7 giorni), revocabili, creati solo dall'utente; un **collegamento d'invito** che non chiede l'e-mail. L'indirizzo è facoltativo; se si vuole la posta, passa da Brevo, come negli altri giochi, e lo si scrive agli amici (gli indirizzi escono dalla macchina). Chiudere un account chiude subito sessioni, gettoni e biglietti. Il portale privato dell'utente resta dietro la sua password. **Consigliata**: la password di oggi apre anche Ezine e Portal (`f7/server.md`, §1.2); i gettoni dei programmi e la riservatezza per persona chiedono una tabella degli utenti; il Core è provato in cinque giochi. M.
- (b) Un file di password nuovo, solo dell'area, con un utente per amico, letto da PHP con `REMOTE_USER`. Basta per entrare, non per i programmi: niente gettoni, niente uscita, niente limiti ai tentativi. Va bene se giocano solo l'utente e pochi amici dal browser. S-M.
- (c) La password `admin` di oggi. Sconsigliata: apre tre siti e nessuno è distinguibile.

**D14. Uno spazio per giocatore, o una cronaca per tutti** (`riuso.md` D-R2).

- **(a) Uno spazio per giocatore** (la sua `privato/`, con `vivo.json`, cronaca, coda, appunti e un cronista suo), più la Sala con ciò che ognuno pubblica; e uno spazio per ogni staffetta (D47). **Consigliata**: cronista, registro e aggregati restano identici. M, dentro la F7.1b.
- (b) Una cronaca sola con una colonna `giocatore` in una ventina di tabelle, fra `cronista.py`, `registro.py`, `telemetria.py`, `aggregati.py` e `archivio.py`. L, rischio alto sulle regole di scelta della partita.

**D15. Il portale personale degli amici** (`server.md` S10; rivista, `critica_fattibilita.md` G1).

- **(a) All'inizio niente pagine personali per gli amici: la Sala e la loro scheda. Il loro cronista sì, ma sul server e chiuso (D46). Le pagine personali dopo, se le chiedono.** **Consigliata**: una pagina personale per ciascuno vuol dire una cartella in `/data/html/` per ciascuno, creata con `sudo`, e altri dati da proteggere. S, dentro la Sala.
- (b) Un portale per ciascuno da subito, in una cartella sorella, col cronista in un contenitore. M per il primo, S per gli altri.
- (c) Un portale unico per tutti, con il proprietario in ogni tabella. Sconsigliata: vuol dire riscrivere `api.php` (quasi 4000 righe) e il cronista. L.

**D16. La carriera di oggi** (`riuso.md` D-R8).

- **(a) Nessuna importazione: la cronaca di oggi diventa lo spazio dell'utente così com'è.** **Consigliata**: oggi ha zero partite (`mappa/studio/PROGETTO_F6.md:1688`). S.
- (b) Un'importazione dall'esportazione JSON (`W:api.php:3187`), per chi arriva con una carriera fatta altrove. M.

**D17. Come si riconoscono i programmi** (`server.md` S5; rivista, `critica_sicurezza.md` L1, L4).

- **(a) Un gettone per dispositivo per i programmi** (sul server solo l'impronta, revocabile, nell'intestazione `Authorization: Bearer`, mai nell'indirizzo), su un'API sua, `/u6f7/api/`, che non accetta cookie, senza intestazioni CORS e con un ambito stretto; **un biglietto HMAC di 60 secondi, monouso, per lo schermo del tavolo**, come Termoclino, e con Guacamole attraverso l'estensione Encrypted JSON. **Consigliata**: un gettone rubato si revoca senza toccare la password, e una pagina estranea non può far scrivere il browser dell'amico. S.
- (b) La password dell'account dentro il programma. Sconsigliata: resta scritta sul PC.

**D18. Spoiler, impostazioni, quaderno e ritratti** (`riuso.md` D-R5, D-R6, D-R7).

- **(a) Per persona.** Lo spoiler e le impostazioni sono di ciascuno, e lo spoiler si applica in PHP prima della risposta. Note, disegni e quaderno sono personali di serie, con «mostra agli altri» per singola nota; nella staffetta, quelli della staffetta sono comuni ai suoi giocatori (D47). I ritratti sostitutivi restano di chi li carica, valgono solo nel suo gioco, e non si vedono mai dagli altri; nelle schermate condivise resta la conferma di oggi (`W:condivisa.php:12-14`). **Consigliata**: chi è all'inizio non deve vedere ciò che vede chi ha finito, e un ritratto da una foto è un dato personale. S-M.
- (b) Globali come oggi, con le note in comune come una bacheca, e i ritratti visibili con un consenso esplicito.

**D19. Dove vivono account e mondo comune** (`server.md` S8; rivista, `critica_sicurezza.md` L5).

- **(a) MariaDB, in una base nuova, col Core; i portali personali restano su SQLite.** MariaDB in Docker solo su `127.0.0.1`, come quella di prova di Termoclino, senza `sudo`; oppure quella di sistema, con la base creata dall'utente. Un utente della base coi soli permessi sulla base `u6f7`, senza `GRANT` né `FILE`. La configurazione in `/etc/u6f7/config.php` (`0640 root:www-data`), creata dall'utente; i segreti mai nel codice. La base entra nel backup. **Consigliata**: il Core usa MariaDB (`GET_LOCK`, `FOR UPDATE`), e le «file» di Piazza Pulita servono proprio dove più processi toccano la stessa riga (`/data/claude/PiazzaPulita/README.md:420-431`). S in più.
- (b) SQLite anche per la Sala. Basta per pochi giocatori e una scrittura alla volta, ma il Core va adattato. S-M.

### D. Che cosa passa fra le Britannie

**D20. Che cosa passa** (`fedelta.md` DF5).

- **(a) Racconti e messaggi**: Annali, il canto di Iolo, il libro dei viandanti, il fuoco fatuo che riferisce. **Niente oggetti.** **Consigliata**: Xorinia stessa preferisce l'informazione alla materia (`src/converse/B102_Wisp.u6s:46`); gli oggetti fra i mondi rompono la scarsità e aprono le copie (R7). M.
- (b) Solo racconti, senza messaggi dei giocatori. S-M.
- (c) Anche oggetti, uno ogni tanto, per mano del fuoco fatuo, o le «ossa» di NetHack con un oggetto. M in più, scritture nel salvataggio e regole contro i doppioni.
- (d) Anche le ombre visibili nel gioco, ai santuari e alla Locanda Infestata. Si può aggiungere alla (a) dopo. M-L in più, solo ScummVM.

**D21. Che cosa entra dentro il gioco** (`forme.md` D-F5; `motore.md` D-M7; rivista, `critica_fedelta.md` M4, L8).

- **(a) In ScummVM solo ciò che il motore legge da un file scritto dal cronista**: il diario e il canto nella F7.4a; nella F7.4b l'eco, letta guardando una cosa vicino all'ingresso o al bivacco, e il fuoco fatuo con un aggancio. Tutto come comodità spente nella purista. Nessuna scrittura nel salvataggio del giocatore. **Consigliata**: nessun rischio per le partite, i canali ci sono già, e in *Ultima VI* le scritte si guardano, non compaiono da sole. S-M.
- (b) Battute nuove per ogni giocatore, con una build per giocatore. M-L.
- (d) Niente dentro il gioco: solo la Sala. S.
- (e) Come la (a), ma l'eco compare da sola entrando nel luogo. Più immediata, meno da *Ultima VI*.

**D22. Le parole dei giocatori** (`forme.md` D-F6; rivista, `critica_fedelta.md` M7, `critica_sicurezza.md` M7, L2).

- **(a) Testo libero nella Sala; un vocabolario chiuso solo per ciò che entra nel gioco.** Nella Sala, nel libro dei viandanti, si scrive liberamente, con lo spoiler di chi legge e un pulsante «chiedi un indizio» a cui risponde chi è più avanti; tutto si mostra come testo, mai come HTML. Nel gioco (l'eco, il fuoco fatuo) solo il vocabolario chiuso in italiano del gioco («Pericolo», «A sinistra», «Torcia», «Lode a…»), scritto da noi senza frasi di Origin, che viaggia come identificativi. **Consigliata**: con pochi amici invitati la moderazione non è un problema, e ciò che si faceva nel 1990 era scambiarsi indizi a parole; dentro il gioco, invece, tutto ciò che si legge l'ha scritto Origin. S-M.
- (b) Il vocabolario chiuso anche nella Sala, come i messaggi di Demon's Souls. Tiene il tono, ma non si chiede aiuto con «Torcia». S-M.
- (c) Testo libero anche nel gioco. Sconsigliata: rompe la voce del mondo.

**D23. Chi dice battute nuove nel gioco** (`fedelta.md` DF11; rivista, `critica_fedelta.md` M2, M4, L4, L5).

- **(a) Solo chi già parla di altri mondi o racconta**: il fuoco fatuo, di rado, con la sua cornice della memoria; Seggallion; **Iolo come bardo, per nome**: canta come nella F6.7, solo strofe dei nostri modelli, «In un altro mondo, si narra…», solo di ciò che chi ascolta ha già visto o fatto, oppure in forma vaga, senza nomi, e non parla d'altro; Peyton, l'oste della Locanda del Viandante; un cartello. Mai Lord British, i compagni fuori dal canto, Draxinusom, Naxatilor, Valkadesh, Beh Lem. Sempre testo nostro, in inglese nel listato e tradotto col glossario, come le missioni della F6. **Consigliata**: la voce dei protagonisti è la memoria del gioco (R8); i messaggeri fra i mondi esistono già, e il canto di Iolo è un'eccezione già accettata nella F6.7. M.
- (b) Anche Lord British e i compagni, con poche battute sull'altro giocatore. M, ma tocca R8.
- (c) Nessuna battuta nuova: tutto vive nella Sala; niente canto d'altri. Nessun costo nel gioco.

**D24. Confronti e classifiche** (`forme.md` D-F8; `fedelta.md` DF9; `riuso.md` D-R4; rivista, `critica_fedelta.md` L2).

- **(a) Ognuno tiene i suoi Annali e i suoi record; l'Albo comune mostra i traguardi uno accanto all'altro e, se lo si vuole, i giorni di gioco del finale in una colonna «Riferito a Lord British». Nessuna classifica di serie, mai il karma, mai le uccisioni.** **Consigliata**: Ultima VI premia chi guarda e parla, non chi corre; il finale conta già i giorni e chiede di riferirli (`L:ending.lua:437-492`). S-M.
- (b) Classifiche gentili scelte una per una (chi ha visitato più luoghi, chi ha parlato con più PNG). S-M.
- (c) Classifiche complete, anche di velocità, e il record «di sempre» fra tutti. Sconsigliata (R4).

**D25. Il tempo** (`forme.md` D-F7; `stato.md` D-S2; rivista, `critica_fedelta.md` M3).

- **(a) Il tempo del gioco resta di ogni partita, come nell'originale; corre solo il tempo vero della Sala** (le notizie, le tracce nuove). Le lune di ciascuno si mostrano una accanto all'altra, senza appuntamenti. Se arriva la Britannia condivisa, finché si gioca a turni ognuno ha la sua ora, e i fatti del mondo comune si datano col tempo reale; gli appuntamenti alle lune solo con un orologio comune, nella F7.7. **Consigliata**: lune, portali, agende, riposo e Ferma tempo restano come nell'originale (`f7/stato.md`, §3.5); con mondi separati un appuntamento al portale non vuol dire niente, perché le lune dipendono dal giorno di ciascuna partita. Nessun costo proprio; S dentro la composizione.
- (b) Un tick di fatti fuori dal gioco, letti al ritorno («il Fabbricante ha finito il lavoro mentre eri via»), come il tick pigro di Atlantik (`/data/claude/Atlantik/docs/DESIGN.md:100-105`). M.
- (c) Un orologio comune che avanza solo quando qualcuno gioca: chi entra eredita l'ora di chi è uscito. S, ma le ore saltano senza motivo.
- (d) Un orologio comune legato al tempo reale, o il calendario di Britannia che corre dentro i salvataggi. Sconsigliata: nessuno potrebbe più riposare saltando le ore; servirebbe solo con più compagnie dal vivo nello stesso mondo. M-L, e richiede il motore.

### E. Il mondo comune (solo se al punto di scelta si sceglie la Britannia condivisa)

**D26. La trama e gli oggetti unici** (`stato.md` D-S3).

- **(a) La trama è di ciascuno**: rune, pietre lunari e la loro coda, Sfera, Codex, lenti, Cubo, campi di forza, pezzi di mappa, il byte 0x1bf1, i bit della Singolarità, delle statue e dei santuari. **Consigliata**: ogni Avatar fa tutta la storia, e il finale chiude solo la sua; è anche la soluzione di U6O, con gli oggetti «a fasi» (`f7/forme.md`, §2.1). M, dentro la composizione.
- (b) Trama comune e collaborativa: il primo che libera un santuario lo libera per tutti, e la fine è di tutti. Chiede un epilogo che Origin non ha scritto (regola 18 della F6). L.
- (c) Trama comune e a gara: vince il primo. Contro lo spirito del gioco. M.

**D27. I PNG uccisi** (`stato.md` D-S4; `fedelta.md` R3).

- **(a) La morte di un PNG resta nella parte di chi l'ha ucciso**: lui vede il corpo e perde il karma, gli altri vedono il PNG vivo. Il quinto gradino del §3.7 non c'è. **Consigliata**: le scelte morali restano di chi le fa, e nessuno toglie una bottega o una missione agli altri. M.
- (b) Morte comune, con il ritorno al ripristino, «dopo una luna»: è il quinto gradino. M.
- (c) Morte comune e per sempre. Persistenza piena, ma un solo giocatore può svuotare Britain. S.

**D28. I compagni** (`stato.md` D-S5).

- **(a) Ogni compagnia ha i suoi Dupre, Shamino e Iolo**: le voci degli attori della compagnia sono del giocatore. **Consigliata**: i compagni sono amici dell'Avatar da tre giochi, e Iolo dice che il re gli ha ordinato di restargli accanto (`src/converse/A004_Iolo.u6s:85`). M, dentro la composizione.
- (b) Compagni unici, contesi fra le compagnie, come in U6O (`f7/forme.md`, §2.1): gli altri li trovano «in viaggio». M.

**D29. Dove sta lo stato del giocatore** (`stato.md` D-S6).

- **(a) Nel server, per giocatore.** Nel gioco entra solo componendo il byte dei flag con una maschera per personaggio, `proprieta_bit.json`, generata dai listati; i bit misti si decidono uno per uno. **Consigliata**: non consuma i bit liberi e tiene i listati come sono. S per i dati, M per la composizione.
- (b) Tutti i flag del giocatore, senza maschera: il mondo non ricorda nulla dei dialoghi. Basta per il primo gradino. S.
- (c) Bit nuovi nei flag per lo stato del giocatore. Sconsigliata: su Anya e Ariana non c'è posto. S.

**D30. Le scorte finite e il ripristino** (`stato.md` D-S7).

- **(a) Un ripristino per classi, dal mondo di partenza** (`LZOBJBLK`, `LZDNGBLK`): porte e forzieri delle città, cibo e reagenti sparsi, gli atti navali, i corpi. Ogni luna o ogni settimana, detto nel gioco o negli Annali («la città ha riparato le porte»). **Consigliata**: risolve le 16 navi e i forzieri vuoti senza toccare ciò che il giocatore ha guadagnato. M.
- (b) Nessun ripristino: ciò che si prende è preso. S.
- (c) Un azzeramento intero a stagioni, come altri giochi del server. S, ma cancella anche il mondo che i giocatori hanno costruito.

**D31. Uno per volta o in parallelo, e come si fondono le sessioni** (`stato.md` D-S8; rivista, `critica_fedelta.md` M6, `critica_fattibilita.md` M11).

- **(a) Uno per volta.** Un lucchetto con una scadenza, come la staffetta; la base è il mondo all'inizio della sessione; alla fine un confronto a due, a gioco chiuso, per insiemi di oggetti, ignorando i bit che Nuvie cambia da sé e riconoscendo porte, leve e pile. Quando gioca uno, gli altri aspettano, e lo si dice nella Sala. **Consigliata**: è la più semplice e la più sicura; con pochi amici le attese si organizzano. M, dopo P5 e P6.
- (b) In parallelo, su copie dello stesso mondo, con una fusione a tre vie: «chi chiude prima vince», e le cose scarse le decide la Sala (D40). Nessuno aspetta, ma ci sono i conflitti (lo stesso forziere preso da due). M-L, dopo P6.
- (c) Riapplicare al mondo comune la telemetria di ScummVM. La telemetria non dice tutto; e i Lua usano `rand()` della libreria C, diverso fra sistemi (dedotto). L.
- (d) Un'identità per ogni oggetto. Impossibile nel formato originale, che usa tutti gli 8 byte. L e oltre.

In tutte vale solo il salvataggio composto: gli slot vecchi non si caricano, e il separatore rifiuta una sessione con un caricamento che non viene dalla base. Un ripristino del mondo si annuncia negli Annali.

### F. Karma, morte, finale e lo spirito del gioco

**D32. Il karma quando più persone giocano lo stesso Avatar** (staffetta, telecomando) (`fedelta.md` DF3; rivista, `critica_fedelta.md` L3).

- **(a) Uno solo, della compagnia, come nel motore; chi ha causato una perdita compare solo come riga del racconto del capitolo, mai come totale per persona.** **Consigliata**: è l'originale (`N:core/player.h:56`; `L:actor.lua:2471-2473`); santuari e Penumbra continuano a leggerlo com'è; l'Avatar che risponde dei suoi compagni è nello spirito del Compendio; e un conto delle colpe sarebbe il karma come punteggio (R4). S, solo nella Sala.
- (b) Uno per giocatore. Tocca i santuari, Penumbra e tutti i dialoghi che leggono il karma. L.
- (c) Uno solo, ma l'amico non può fare azioni che costano karma. M.

**D33. La morte** (dal progetto, sui fatti di `fedelta.md` §3.2 e `forme.md` §2.1, §3.2).

- **(a) Come l'originale, sempre.** Se muore l'Avatar, KAL LOR, Lord British risorge la compagnia e il tempo passa fino al trono (`L:actor.lua:3928-3974`); nel dal vivo vale per tutti, perché la compagnia è una. La morte di un altro giocatore, nella mia Britannia, è al più una riga degli Annali, e il bardo la tace, come tace oggi le sconfitte (`mappa/studio/TELEMETRIA.md:589`). **Consigliata**: è il gioco, e nelle Britannie sorelle nessuna morte tocca gli altri. Nessun costo.
- (b) La morte definitiva a karma zero, come in U6O (`docs/gameplay/karma.md` del suo repository). Sconsigliata: Lord British nell'originale risorge sempre l'Avatar. M.
- (c) Le tombe dei caduti di altre partite, con un oggetto, alla maniera delle ossa di NetHack (https://nethackwiki.com/wiki/Bones, letto dalla ricerca). Scrive nel salvataggio (regola 9) e tocca la scarsità (D20). M-L.

**D34. Chi è l'amico che entra nella partita** (staffetta a parte) (`fedelta.md` DF4; rivista, `critica_fedelta.md` M5, L6).

- **(a) Un compagno del gioco, con il suo nome e il suo ritratto**: Dupre, Iolo e Shamino a tre amici, come la squadra del Compendio (p. 12), o chi si è unito. Per un amico che «viene da un'altra Britannia», il compagno naturale è **Seggallion**, cavaliere di un altro mondo che chiede di unirsi alla compagnia (`src/converse/B063_Seggallion.u6s:75`, `JOIN` a `:100`): ha già la storia giusta, senza testo nuovo. L'amico lo guida, ma i dialoghi restano quelli di Origin. **Consigliata**: niente testo nuovo, nessun PNG che non lo conosce; è ciò che il gioco offre già. Dentro la F7.6.
- (b) Uno straniero suo, alla maniera di Seggallion: nome e ritratto scelti da lui, nessun dialogo proprio. M in più, dopo P10.
- (c) L'Avatar della sua Britannia, in visita per un portale rosso. La più bella, la più lunga. L in più, dopo P10.

**D35. Il finale** (`fedelta.md` DF6; rivista, `critica_fedelta.md` G3, L7).

- **(a) Intatto, sempre; e nella staffetta il capitolo finale si gioca insieme.** Quando la staffetta arriva alle lenti o al Codex si ferma, e l'ultimo capitolo si gioca allo stesso tavolo o «al tavolo»; lo stesso, se piace, per due o tre momenti scelti prima. **Consigliata**: è la pagina più amata del gioco, e nessuno deve leggerla da solo per un turno capitato; col telecomando l'amico è già nella sala. Nessun costo nel codice, una regola nella Sala.
- (b) Una variante a due lenti, solo con due giocatori: l'Avatar porge la lente concava a Lord British (`L:ending.lua:160`) e l'amico la convessa a Draxinusom (`:279-308`), meglio se l'amico guida un gargoyle (D36 a: Beh Lem, «To not leave until there is peace between our races», `src/converse/B065_Beh_Lem.u6s:174`). Nell'originale le dà tutte e due l'Avatar. Testo nostro, nessun testo di Origin cambiato, come comodità spenta nella purista. M-L.

**D36. Il gargoyle** (`fedelta.md` DF7).

- **(a) Giocabile solo come compagno**, quando un gargoyle si unisce, come Beh Lem (`src/converse/B065_Beh_Lem.u6s:174`), dentro il telecomando. **Consigliata**: dà al secondo giocatore il ribaltamento senza scrivere una storia nuova e senza aprire la strada a «umani contro gargoyle» (R2). Dentro la F7.6.
- (b) Una storia gargoyle propria, dal Mondo Sotterraneo. È un gioco nuovo. L e oltre.
- (c) Mai.

**D37. Un mondo comune di cittadini** (`fedelta.md` DF8; rivista, `critica_fedelta.md` G1). *Qui la consigliata dipende dalla D0, e non la scrivo prima della tua risposta.*

- (a) No, per la F7. Se la D0 è (a): Ultima VI non ha mestieri ed economia da reggere un mondo di cittadini; diventerebbe un altro gioco. Si può riparlarne dopo. Nessun costo.
- (b) Sì, come «Britannia dopo il Codex», per chi ha finito. Se la D0 è (b) o (c). Quasi tutto da fare, e i dialoghi parlano ancora della storia. L e oltre.
- (c) Sì, come «eterno 161», con la trama ferma, alla maniera di Cento Gradini. Se la D0 è (b) o (c). L e oltre.

**D38. Le linee rosse** (`fedelta.md` DF10; rivista, `critica_fedelta.md` G1). Le nove di `f7/fedelta.md`, §5: R1 due Avatar nella stessa storia; R2 la guerra fra giocatori, e mai umani contro gargoyle; R3 uccidere o rovinare per sempre i PNG nel mondo di un altro; R4 il karma come punteggio; R5 gli incantesimi che toccano il mondo di tutti (Armageddon, `L:magic/circle_08/armageddon.lua:1-13`); R6 spezzare il mondo o saltare il tempo agli altri; R7 le meccaniche estranee (valute, negozi fra giocatori, ricompense giornaliere, chat dentro lo schermo); R8 riscrivere la voce di Lord British, dei compagni e dei capi gargoyle, o cambiare un testo di Origin, salvo il canto di Iolo (D23); R9 distribuire i file del gioco o i testi di Origin.

- **(a) Tutte e nove, con la R1 nella forma che dice la D0**: «due Avatar nella stessa storia» se la D0 è (a); «un solo Avatar per mondo, gli altri cittadini o viandanti» se è (b). **Consigliata**: ognuna protegge una cosa che il gioco dice in modo esplicito. Nessun costo.
- (b) Tutte, con eccezioni che l'utente indica.

### G. Riservatezza, fiducia e dati

**D39. Che cosa vede l'altro** (`server.md` S7; rivista, `critica_sicurezza.md` M6, M8, L3, L6, `critica_fattibilita.md` M6).

- **(a) Privato di serie; un elenco chiuso di notizie condivise per scelta del giocatore, che il pubblicatore manda come specchio e può ritirare; ritratti sostitutivi, appunti e conversazioni mai, salvo lo spazio comune della staffetta (D47); le notizie viaggiano come numeri, e la Sala le scrive in parole con un dizionario privato; lo spoiler di chi legge filtra le notizie in PHP; la posizione, se la si mostra, solo come città o regione, ridotta prima di partire; la Sala non ha pagine pubbliche. E scritto in chiaro, in due righe all'ingresso della Sala, che l'amministratore del server e gli strumenti con cui lavora leggono tutto, e che la posta, se c'è, passa da Brevo. Chi lascia il gioco può chiedere che le sue notizie spariscano: spariscono subito dalla Sala e restano nelle copie di sicurezza al più 14 giorni.** **Consigliata**: i ritratti dell'utente sono sensibili, gli appunti sono scritti personali, e le notizie senza filtro svelano la trama (`f7/server.md`, §7). S come regola, poi dentro ogni pagina.
- (b) Tutto visibile fra gli amici. Sconsigliata.

**D40. Quanta fiducia nei programmi degli amici, e nella Sala** (`server.md` S6; rivista, `critica_sicurezza.md` G3).

- **(a) «Amici, ma si controlla».** Ogni dato in ingresso si controlla (forma, misure, intervalli, coerenza nel tempo); le cose scarse le decide la Sala; il mondo comune ha versioni col registro delle impronte; i file che arrivano passano dal validatore in un contenitore chiuso; le partite con trucchi restano segnate «con aiuti» (`mappa/cronista.py:143`, `:160`). Niente anticheat. E **la fiducia nella Sala stessa è quella che si ha in www-data**: ciò che consegna a randolph si controlla di nuovo (regola 14). **Consigliata**: un programma guasto, anche senza malizia, non deve rovinare la serata degli altri né esporre il server; e una falla in una delle altre applicazioni web non deve arrivare ai file di randolph. S-M, dentro il lavoro della Sala.
- (b) Server autoritativo su tutto: solo con un ospite dal vivo che simula. L.
- (c) Fiducia piena. Sconsigliata.

**D41. Il backup** (`server.md` S9; rivista, `critica_sicurezza.md` M8, `critica_fattibilita.md` L8).

- **(a) Subito, prima ancora della F7: un backup notturno dal crontab dell'utente, con la prova di ripristino come Atlantik** (`/data/claude/Atlantik/deploy/backup.sh`, `02-prova-ripristino.sh`):
  - **che cosa**: i dati privati del portale (`cronaca.sqlite`, `appunti.sqlite`, ritratti, schermate, salvataggi archiviati); poi la Sala;
  - **dove**: `~/backup-u6/`, `0700`, fuori da `/data/html/`, come Atlantik (`backup.sh:21`, `:26`); 14 giorni. È **sullo stesso disco** (`lsblk`): protegge dagli errori, non da un guasto del disco. Una seconda copia altrove solo se l'utente la vuole, cifrata (per esempio con `age`), mai su GitHub né in chiaro su un servizio di terzi;
  - **come**: SQLite con l'API di backup, a passi, per non tenere a lungo il lucchetto; `appunti/` aperta con la stessa diffidenza del cronista (`O_NOFOLLOW`, solo file regolari); `tar` e `rsync` senza seguire i collegamenti (niente `tar -h`, niente `rsync -L`). Per la Sala, `mysqldump --single-transaction` e il deposito presi insieme, sotto il lucchetto del validatore, con l'impronta dell'ultima versione del registro;
  - **ripristino**: sempre in una cartella nuova, poi scambio; mai sopra i file vivi; la prova si rifà ogni volta che cambia lo script.
  
  **Consigliata**: oggi non c'è nessun backup (§6), e un mondo condiviso perso è la serata di tutti. S.
- (b) Il backup solo con la Sala. Rischia i dati che arrivano prima.

### H. Strumenti e aperti

**D42. Classificare adesso «di chi è» tutto il catalogo** (`riuso.md` D-R3).

- **(a) Sì, subito, come solo dato**: `stato_di` sui 159 passi originali con la regola del §2.4, `stato_nota` dove il bit è misto, e l'elenco degli oggetti unici che le condizioni usano (66 condizioni `oggetto`, 16 `pietra_raccolta`). **Consigliata**: è lettura, come quella già fatta nella F6; serve allo spoiler delle notizie; e dà i numeri per il punto di scelta. Sito e cronista ignorano il campo, quindi niente cambia per chi gioca. S-M.
- (b) Solo se al punto di scelta si sceglie la Britannia condivisa.
- (c) No.

**D43. L'interprete dei listati nella F7** (`riuso.md` D-R9).

- **(a) Resta uno strumento di collaudo; una prova in scratch (P11) solo se una forma scelta fa parlare i PNG senza il motore.** **Consigliata**: è l'unico pezzo che esegue i dialoghi senza il gioco (`tools/u6interp.py:21-22`), ma i dialoghi sono solo una parte di Ultima VI, e nessuna tappa proposta ne ha bisogno. S per la prova, dopo D44.
- (b) Prometterlo subito come motore dei dialoghi lato server.
- (c) Lasciarlo fuori dalla F7.

**D44. Gli aperti della F6** (`riuso.md` D-R11).

- **(a) Chiudere ora, nella F7.0, i due piccoli che non dipendono dalla forma**: `tools/u6interp.py` con `NEW` di 0 come la nostra ScummVM (`mappa/studio/PROGETTO_F6.md:1679`), e, se si vuole, il pulsante Salva dello slot 1 (`UltimaMetaEngine::querySaveMetaInfos`). Gli altri come dice il §5.0 della F6. **Consigliata**: il primo serve già alla D43, il secondo è una rifinitura. S più S.
- (b) Tutto dopo la F7.
- (c) Tutto prima. L.

**D45. Provare Ultima VI Online come confronto** (`forme.md` D-F9; rivista, `critica_sicurezza.md` L8).

- **(a) No, per ora; lo si tiene come documento.** **Consigliata**: è in inglese, senza la nostra mod, con un client solo per Windows a 32 bit e un server su una porta TCP sua, di serie la 22 su tutte le interfacce, che su Balthasar è di `sshd`; il suo codice è già letto dalla ricerca. Nessun costo.
- (b) Sì: il server per Linux compilato dal sorgente in un contenitore usa e getta, con `--network none` o una porta diversa pubblicata solo su `127.0.0.1`, con una copia del gioco in sola lettura, per vedere com'è un Ultima VI a più giocatori (P14). L'archivio è già in `/home/randolph/Scaricati/u6/ultima-vi-online-main.zip`, e si tratta come un file non fidato: si apre solo nel contenitore. S-M, senza porte aperte all'esterno.

---

## 8. Revisione del 15 ottobre

Tre critiche hanno letto la prima stesura (787 righe): `f7/critica_fedelta.md` (21 rilievi: 3 gravi, 8 medi, 10 lievi), `f7/critica_fattibilita.md` (23 rilievi: 2 gravi, 11 medi, 10 lievi, più la tabella di 7 righe da correggere del suo §2.2) e `f7/critica_sicurezza.md` (21 rilievi: 3 gravi, 9 medi, 9 lievi). Sono 65 rilievi. Otto coincidono in tutto o in parte con un'altra (il kit, tre volte; le due Britannie alla fine della F7.1; il lucchetto della Britannia condivisa; la regola 4; i servizi accesi; il backup di SQLite; il salvataggio d'altri), quindi i rilievi distinti sono 57.

Li ho verificati tutti sui file citati, in sola lettura. Non ho fatto prove nel gioco: nessuna serviva a decidere. Ho fatto tre cose in più, innocue: ho rifatto tre richieste `curl` locali in HTTP (M1 della sicurezza); ho controllato a campione la patch di ScummVM per i testi di Origin (G1 della sicurezza: solo testi inglesi che ScummVM 2.9.0 ha già, nessuna traduzione italiana); ho riletto le tre pagine web su cui poggiano due rilievi (Fonti). **Esito: 60 rilievi accolti come proposti, 5 accolti con una modifica, nessuno respinto.** Le correzioni sono già nel testo, nel punto indicato.

### 8.1 Fedeltà ed esperienza

| Rilievo | Verificato su | Esito | Dove |
|---|---|---|---|
| G1 «persistente»: il documento risponde a un'altra domanda | la richiesta, in testa; `/data/claude/OrangeRoad/README.md:3` («multigiocatore e persistente»); la R1 viene da `f7/fedelta.md`, §5, non dall'utente; `src/converse/B063_Seggallion.u6s:23`, `:27`, `:75`, `:100` | accolto: la D0, senza consigliata; la R1 secondo la D0; la D37 senza consigliata; i costi della (b) | in testa; §1; §2.3 r. 1; §3.10; §3.11; D0, D1, D3, D37, D38 |
| G2 chi gioca va chiesto per primo; manca lo stesso tavolo | §7 della prima stesura («Quando servono»); `mappa/manuale/compendio_1.json`, p. 12 («affiancato da un guerriero, un bardo e un mago»); `W:quaderno.php` | accolto: la D9 in testa con quattro domande, la D10 (a) con lo stesso tavolo, la P12 allo stesso tavolo; con «nessuno, per ora» solo F7.0 e F7.1a. La D9 tiene il suo numero, come nella F6 | §1; §3.2; §3.6; §4.2 (P12); D9, D10 |
| G3 la staffetta senza memoria, e il finale a uno solo | `L:ending.lua:490-492`; le regole 4 e 5 | accolto: lo spazio comune come eccezione dichiarata, le consegne, il finale insieme, la P12 a metà di una missione con indizi | §2.3 r. 4, 5; §3.3; P12; D35, D47 |
| M1 «due Britannie» alla fine della F7.1 | `mappa/studio/PROGETTO_F6.md:1688` (zero partite) | accolto: la F7.1 spezzata in F7.1a (Annali nel portale) e F7.1b (account quando c'è un nome); la riga riscritta com'è | §1; §3.1; §5 |
| M2 il bardo è Iolo, e D23 (a) vietava i compagni | `mappa/studio/TELEMETRIA.md:592` (Iolo, se no Gwenno o Leodon), `:587` (si canta solo ciò che la Cronaca racconta) | accolto, con una precisazione: il bardo può essere anche Gwenno o Leodon. L'eccezione è scritta per nome; si canta solo ciò che chi ascolta ha visto, o in forma vaga | §3.4; D23; D38 (R8) |
| M3 le lune comuni con mondi separati | `f7/fedelta.md:277` («In un mondo condiviso…»); D25 (a) | accolto: lune affiancate, senza appuntamenti; gli appuntamenti nella F7.7 con un orologio comune | §3.1; §3.7; D25 |
| M5 dal vivo, fuori dal combattimento si guarda | §3.6 della prima stesura; Compendio, p. 12 | accolto: cartografo, scrivano, lettore del Compendio; la tastiera per scena; la squadra del Compendio | §3.6; D4, D34 |
| M6 lucchetto contro fusione, e i PNG morti contro D27 (a) | §3.7 e D31 della prima stesura; D27 (a) | accolto: «che cosa vive chi aspetta»; D31 rivista (uno per volta o in parallelo); il gradino 5 solo con D27 (b) (= fattibilità M11) | §3.7; §5 (F7.7); D27, D31 |
| M7 il vocabolario chiuso anche nella Sala | D22 della prima stesura | accolto: testo libero nella Sala con «chiedi un indizio», il vocabolario chiuso solo nel gioco | §3.4; D22 |
| M8 il kit contiene la traduzione leggibile | `tools/README.md:20-27`, `:126-137`; `ls build/ul6` | accolto (= fattibilità M10, sicurezza G1) | §3.2; D11 |
| L1 la staffetta è fedele al motore, non all'Avatar | `src/converse/A005_Lord_British.u6s:17` | accolto: «la più fedele al motore e alla storia» | §3.3 |
| L2 l'Albo ha già una cornice di Origin | `L:ending.lua:437-492` | accolto: la colonna «Riferito a Lord British», senza classifica | §3.1; D24 |
| L3 chi ha perso karma: un punteggio | `mappa/studio/TELEMETRIA.md:589` | accolto: solo come riga del racconto del capitolo | §3.3; D32 |
| L4 Peyton è un oste | `src/converse/A017_Peyton.u6s:3` («a well-dressed man»); `traduzione/dialoghi.po:4179-4180` | accolto: «Peyton, l'oste», e il nome della Locanda del Viandante | §3.4; D23 |
| L5 «in un altro mondo» | `src/converse/B063_Seggallion.u6s:27`; Compendio, p. 13 | accolto | §3.4; D23 |
| L6 Seggallion compagno dell'amico | `src/converse/B063_Seggallion.u6s:75`, `:100` | accolto | D34 |
| L7 la lente concava | `L:ending.lua:160`, `:279-308`; `src/converse/B065_Beh_Lem.u6s:174` | accolto: le due righe citate, e il legame con D36 | D35 |
| L8 l'eco che compare entrando | `N:usecode/u6_usecode.cpp:2650-2680` (cartelli e libri aperti all'uso o allo sguardo) | accolto: l'eco si legge guardando o al bivacco; l'entrata automatica resta come scelta (D21 e) | §3.4; D21 |
| L10 italiano troppo tecnico nelle decisioni | «Le parole» e la sintesi della prima stesura | accolto: «Le parole» allargate, la sintesi in frasi brevi, le sei decisioni di adesso separate in testa al §7 | §1; Note; §7 |

### 8.2 Fattibilità, ordine e collaudo

| Rilievo | Verificato su | Esito | Dove |
|---|---|---|---|
| G1 nessuno calcola le notizie di un amico sul suo PC | `mappa/cronista.py:216` (`import fcntl`), `:141-162`; `mappa/registro.py:661`, `:695`; `mappa/salvataggi.py:39`, `:115`; `mappa/LEGGIMI.md:50-54`; https://docs.python.org/3/library/fcntl.html | **accolto con una modifica**: la decisione nuova D46 col cronista sul server, come proposto; ma con la D11 rivista (sicurezza G1) la consigliata è che chi è lontano giochi da Balthasar, e la strada del PC, con la P3 rifatta come catena intera e sotto Wine, resta solo per la D11 (b) | §2.1; §3.2; P3; §5 (F7.2); D46 |
| G2 la staffetta non ha una cronaca sola | `mappa/cronista.py:446-451`, `:1331-1336`; `mappa/registro.py:34-62`, `:471` | accolto: lo spazio della staffetta sul server col cronista chiuso; il campo `giocatore` nella F7.3 | §3.3; §5 (F7.3); D47 |
| M1 stime basse | le schede della prima stesura; `mappa/studio/PROGETTO_F6.md:1353` | **accolto con una modifica**: la F7.4 divisa in F7.4a e F7.4b come proposto; con la F7.1 divisa in due (fedeltà M1) la prima parte fa da 22 a 36, non da 21 a 35 | §1; §5 |
| M3 il telecomando non sa chi preme | `N:core/events.cpp:188` (`pollEvent`); `L:actor.lua:2125-2131` | accolto: VNC in sola visione, canale con identità, turno in `vivo.json`; la P13 rifatta | §3.6; P13; D4 |
| M4 prove decisive dopo il punto di scelta, e la D8 fuori posto | la roadmap e «Quando servono» della prima stesura | accolto: la D8 nella F7.0; P5, P6, P7 prima del punto di scelta; la P12 prima della F7.1 | §4.2; §5; §7 |
| M5 niente istanze multiple né banco della Sala | `gioca.sh:7-8`, `:19`, `:37-42`; `docker images` (`httpd:2.4`, `mariadb:11`) | accolto: lanciatore degli spazi, lanciatore senza schermo e banco della Sala nella F7.0 | §3.9; §5 (F7.0) |
| M6 le notizie pubblicate cambiano | `mappa/registro.py:34-62`; `mappa/cronista.py:446-451`; `/data/claude/PiazzaPulita/README.md:420-431` | accolto: il pubblicatore come specchio, coi ritiri | §3.1; D39 |
| M7 la strada delle notizie degli altri | `W:api.php:28-29`; regola 3; D15 | accolto: il ricevitore nella F7.4a; la regola 4 riscritta (= sicurezza M6) | §2.3 r. 4; §3.4 |
| M8 nessuna impronta della build | `N:misc/telemetry.cpp:474-476` (`"motore":"ScummVM"`); `W:dati/catalogo.json` (`"versione": 1`) | accolto: la regola 18, nella F7.0 | §2.3 r. 18; §3.3; §5 |
| M9 salvataggi d'altri caricati dai processi di randolph | `N:save/save_game.cpp:206-241`; `N:core/obj_manager.cpp:1496-1534` | **accolto con una modifica**: i file che arrivano non stanno nella base ma in `ingresso/`, fuori dalla cartella servita, e li legge il validatore (sicurezza G3); il caricamento nel lanciatore senza schermo, chiuso, come proposto (= sicurezza M5) | §2.3 r. 7, 14; §3.3 |
| M10 il kit non è «inutile senza la copia» | `tools/README.md:20-27`, `:126-137` | accolto (= fedeltà M8, sicurezza G1) | §3.2; D11 |
| M11 la condivisa a turni: uno per volta, caricamenti, tetto degli oggetti | `mappa/registro.py:34-62`; §3.7 della prima stesura | accolto (= fedeltà M6): D31 con due opzioni; vale solo il salvataggio composto; il tetto nella P5 | §3.7; P5; D31 |
| L1 righe da correggere: `salvataggi.py` «Python puro» | `mappa/salvataggi.py:39`, `:115`, `:216`, `:435` | accolto (parte di G1) | §2.1; §3.2 |
| L1 la testata della telemetria | `N:misc/telemetry.cpp:474-476` (`:233-236` è `avatar_name()`) | accolto | §2.3 r. 18; §3.3 |
| L1 le chiamate `Game::get_game()` | `grep`: 1035 | accolto: «più di mille (1035)» | §2.1 |
| L1 i 17 caratteri del diario | `mappa/cronista.py:417` (`LARGHEZZA_DIARIO`), `:3727` (le 8 righe) | accolto | §3.4 |
| L1 il seme dei numeri casuali | `SV:common/lua/lmathlib.cpp:186` (`rand()`); `N:script/script.cpp:938-950` | accolto | §3.6 (tabella); D31 (c) |
| L2 alla F7.1 le Britannie visibili sono una | come fedeltà M1 | accolto (= fedeltà M1), col secondo Avatar dal lanciatore degli spazi | §1; §3.1 |
| L3 il campo `giocatore` nella F7.3 | la roadmap della prima stesura | accolto: la F7.1 non tocca il motore | §3.1; §5 |
| L4 collaudo di non regressione per passo | `mappa/studio/PROGETTO_F6.md:1311`, `:1660` | accolto: la colonna «Si collauda così» | §5 |
| L5 come girano i servizi permanenti | §3.1, §3.6 della prima stesura | accolto (= sicurezza L7): la regola 17 | §2.3 r. 17 |
| L6 il sistema degli amici non è noto | `docker images` (`dukelan-mingw:trixie`, `dukelan-wine:trixie`) | accolto: la quarta domanda della D9; Wine solo col permesso, senza adottare le immagini senza chiedere | §3.2; P3; D9 |
| L7 inviti senza e-mail | `/data/claude/OrangeRoad/README.md:521-523` (`Mailer`, `Posta`) | accolto: collegamento d'invito, Brevo dichiarato | D13 |
| L8 letture SQLite corte | `mappa/cronista.py:932` (`timeout=10`) | accolto (= sicurezza M8, in parte) | §3.1; D41 |
| L9 script di pubblicazione della Sala | `mappa/pubblica.sh:22-26` | accolto | §3.1 |
| L10 sigle uguali alla F6 | `N:usecode/u6_usecode.cpp:152-153` («test P8, decision D21a») | **accolto con una modifica**: nel documento le sigle restano brevi, perché è il documento della F7; con la fase davanti (F7-P5, F7-D21) nei commenti del codice e nei file di prova | Note; §4.2; §7 |

### 8.3 Sicurezza, riservatezza e vincoli

| Rilievo | Verificato su | Esito | Dove |
|---|---|---|---|
| G1 il kit contiene i testi di Origin in chiaro | `tools/README.md:20-27`, `:126-137`; `ls build/ul6` (`u6it_cut.tab`, `u6it_gui.tab`, `u6it_msg.tab`, `U6IT.TXT`); `mappa/LEGGIMI.md:8-9`; la patch a campione (`tools/scummvm-it.patch:1028-1030` è testo inglese già nella 2.9.0) | accolto, con la prima delle due strade proposte: la D11 (a) consigliata è giocare da Balthasar; il kit diventa la (b), dichiarato come allentamento, con le difese (= fedeltà M8, fattibilità M10) | §1; §3.2; D10, D11 |
| G2 i file in una cartella servita si scaricano senza account | `ls -ld /var/www/html` (→ `/data/html/`); `000-default-le-ssl.conf:6`; `/data/claude/Atlantik/src/Core/Session.php:31-51`; `/etc/apache2/conf-enabled/atlantik.conf:10`, `:30-37`; `ls -ld /data` (di root) | accolto: la regola 15, `/data/u6f7/`, la P15 | §2.3 r. 15; §3.1; P15 |
| G3 la Sala (www-data) fonte fidata per randolph | `mappa/pubblica.sh:8-11`; `mappa/cronista.py:480-490`; `ls /data/html` (una ventina di applicazioni) | accolto: la regola 14, con ingresso, validatore, deposito e il registro delle impronte | §2.3 r. 14; §3.3; §3.4; §3.7; D40 |
| M1 HTTPS non obbligato | `/etc/apache2/sites-enabled/000-default.conf:79-80`; `W:.htaccess:4-9`; `Session.php:35`; `apache-termoclino.conf:17`; `curl` rifatti il 15/10 (`/u6mappa/` 403, `/termoclino/` e `/atlantik/` 200, cookie senza `Secure`) | accolto: la regola 8 | §2.3 r. 8; §6; P15; D5 |
| M2 i contenitori: rete dell'host, limiti, tastiera | `/data/claude/Termoclino/server/compose.yaml:20` (`network_mode: host`); `ss -ltn` | accolto: la regola 16 | §2.3 r. 16; §3.2; §3.6; P2 |
| M3 Guacamole: `guacadmin` e l'aggancio | https://guacamole.apache.org/doc/gug/mysql-auth.html e https://guacamole.apache.org/doc/gug/json-auth.html (rilette il 15/10) | accolto: solo Encrypted JSON; noVNC accanto in P2 | §3.2; §3.6; P2; D17 |
| M4 il canale del telecomando su 127.0.0.1 | regola 3; `/data/claude/Termoclino/docs/PROTOCOLLO.md:26` (20 al secondo) | accolto: socket Unix, due controlli, prova negativa (si completa con fattibilità M3) | §3.6; P13 |
| M5 il salvataggio della staffetta colpisce il PC dopo | `N:save/save_game.cpp:206-241` | accolto: lettura completa, riscrittura canonica, misure esatte, formato di viaggio (= fattibilità M9) | §3.3; P16 |
| M6 «al server solo numeri» non regge | regola 4 e D15 della prima stesura; `W:.htaccess:16-17`; `gioca.sh:26-31` | accolto: la regola 4 riscritta, il dizionario privato, nessuna pagina pubblica, l'elenco bianco (= fattibilità M7) | §2.3 r. 4, 5; D39 |
| M7 il codice nuovo e i repository | `mappa/LEGGIMI.md:8-9` | accolto: nella regola 3; il vocabolario scritto da noi | §2.3 r. 3; D22 |
| M8 il backup: dove, come, ripristino | `/data/claude/Atlantik/deploy/backup.sh:21`, `:26`; `lsblk` (un disco); `ls -la` di `privato/` | accolto: la D41 riscritta; i 14 giorni nella D39; il ripristino del mondo annunciato | D41; D39; §3.7; §6 |
| M9 limiti, quote, inviti | `W:.htaccess:30`; `PROTOCOLLO.md:9`, `:26`; `/data/claude/Atlantik/src/Auth/Auth.php:12-17` (registrazione aperta) | accolto: la regola 8 bis, coi numeri da rivedere; gli inviti nella D13 | §2.3; D13 |
| L1 il sincronizzatore | — (dedotto) | accolto, solo per la D11 (b) | §3.2 |
| L2 nomi e testi liberi | `W:.htaccess:41` (CSP) | **accolto con una modifica**: la lunghezza massima del nome è quella che il gioco ammette, da leggere, non i 13 caratteri proposti | §3.1; §3.4; D22 |
| L3 spoiler e posizione filtrati prima | regola 6 | accolto | §2.3 r. 6; D39 |
| L4 l'API dei programmi separata | `W:api.php:20-23` | accolto | §3.1; D17 |
| L5 credenziali e base | `docker ps` (`127.0.0.1:33308`) | accolto | §3.1; D19 |
| L6 «l'amministratore vede tutto», per intero | `f7/server.md`, §7 | accolto | §3.1; D39 |
| L7 chi accende e chi spegne | — | accolto (= fattibilità L5): la regola 17 | §2.3 r. 17 |
| L8 U6O, porta 22 e archivio di terzi | `f7/server.md`, §2.0; il `README.md` dell'archivio (`dns.txt`, «default localhost:22»); `ss -ltn` (`0.0.0.0:22` di `sshd`) | accolto | P14; D45 |
| L9 trovate per strada | `ss -ltn`; `000-default-le-ssl.conf:212` | accolto, solo come informazione | §6 |

### 8.4 Che cosa resta da fare fuori da questo documento

- Le ricerche e le critiche di `f7/` restano come sono: le decisioni e le regole che valgono sono quelle di questo documento. Chi apre un passo legge prima la scheda qui, poi la ricerca, e applica le correzioni di questo §8.
- Le cose del §6, «Trovate per strada», sono dell'utente: questa revisione non le ha toccate e non ne fa pendenze della F7.

---

## Fonti

**Le sei ricerche** (`mappa/studio/_lavoro/f7/`, 15/10/2026): `motore.md`, `stato.md`, `forme.md`, `server.md`, `riuso.md`, `fedelta.md`; le prove in `f7/prove/motore/` e `f7/prove/stato/`, ciascuna con `LEGGIMI.txt`. **Le tre critiche**, lette per intero: `critica_fedelta.md`, `critica_fattibilita.md`, `critica_sicurezza.md`. La corrispondenza fra queste decisioni, quelle delle ricerche e i rilievi è in `f7/corrispondenze.md`.

**Nel progetto** (righe verificate il 15/10/2026, dalle ricerche e dalle critiche; per questa revisione rilette tutte quelle dei rilievi): `mappa/studio/PROGETTO_F5.md` (§2.7, §6.1, §6.3, §7, `:236`, `:282-285`, `:1055`, `:1071-1079`, `:1143`, `:1176`), `mappa/studio/PROGETTO_F6.md` (§2.2, §2.3, §3.10, §5, §5.0, §5.1, §6, §8; `:9`, `:69`, `:142`, `:152`, `:849`, `:855`, `:1311`, `:1353`, `:1660-1708`), `mappa/studio/TELEMETRIA.md` (§5, §6, §8, §9, §10; `:67`, `:98-99`, `:587-592`), `tools/README.md` (`:20-40`, `:126-137`), `mappa/LEGGIMI.md` (`:8-9`, `:50-54`); i sorgenti `N:`, `L:`, `SV:` citati nel testo, fra cui `L:ending.lua:160`, `:279-308`, `:437-492`, `N:usecode/u6_usecode.cpp:152-153`, `:2650-2680`, `N:core/events.cpp:188`, `N:misc/telemetry.cpp:474-476`, `SV:common/lua/lmathlib.cpp:183-189`, `N:script/script.cpp:936-950`; `mappa/cronista.py` (`:216`, `:417`, `:446-451`, `:480-490`, `:932`, `:1331-1336`, `:3724-3733`), `mappa/registro.py` (`:34-62`, `:471`, `:661`, `:695`), `mappa/salvataggi.py` (`:39`, `:115`, `:216`, `:435`), `mappa/pubblica.sh` (`:8-11`, `:22-26`), `tools/u6it.py` (`:448-460`, `:557`, `:566`), `tools/scummvm-it.patch` (a campione; `:1015-1031`), `W:api.php`, `W:.htaccess` (`:4-9`, `:11-17`, `:30`, `:41`), `W:condivisa.php`, `W:quaderno.php`, `W:dati/catalogo.json`, `gioca.sh` (`:7-8`, `:19`, `:26-31`, `:37-42`), `f7/prove/motore/LEGGIMI.txt`; i listati `src/converse/` citati (`A005_Lord_British.u6s:17`, `A017_Peyton.u6s:3`, `B063_Seggallion.u6s:23`, `:27`, `:75`, `:100`, `B065_Beh_Lem.u6s:174`, `B102_Wisp.u6s:1-2`, `:17`, `:24`, `:38`, `:46`) e `mod/converse/`; `traduzione/dialoghi.po:4179-4180`; `mappa/manuale/compendio_1.json` (pp. 12, 13).

**Negli altri giochi dell'utente** (sola lettura): `/data/claude/Atlantik/` (`src/Auth/Auth.php:12-17`, `:126-132`, `src/Core/Session.php:31-51`, `:35`, `src/Core/RateLimiter.php:17`, `src/Core/Lock.php`, `deploy/backup.sh:21`, `:26`, `docs/DESIGN.md:100-105`), `/data/claude/OrangeRoad/README.md:3`, `:521-523`, `/data/claude/PiazzaPulita/README.md:420-431`, `/data/claude/Termoclino/` (`docs/PROTOCOLLO.md:9`, `:12-17`, `:26`, `server/compose.yaml:20`, `deploy/apache-termoclino.conf:17-22`); l'archivio di U6O in `/home/randolph/Scaricati/u6/ultima-vi-online-main.zip` (`README.md`, letto solo come testo).

**Sul server** (sola lettura, 15/10/2026): `/etc/apache2/sites-enabled/000-default.conf:79-80`, `000-default-le-ssl.conf:6`, `:212`, `/etc/apache2/conf-enabled/atlantik.conf:10`, `:30-37`; `ls -ld /var/www/html /data`; `ls -la` di `privato/`; `ss -ltn`; `lsblk`; `docker images`; tre `curl` locali in HTTP.

**Sul web.** Riaperte per questa revisione il 15/10/2026, e lette: https://docs.python.org/3/library/fcntl.html («Availability: Unix, not WASI»); https://guacamole.apache.org/doc/gug/json-auth.html (HMAC/SHA-256, AES-128-CBC, `expires`, `/api/tokens`); https://guacamole.apache.org/doc/gug/mysql-auth.html (`guacadmin`, da cambiare subito). Consultate dalle ricerche e dalle critiche il 15/10/2026, non riaperte (il dettaglio di che cosa è stato letto e che cosa dedotto è nei loro file):

- Ultima VI Online: https://github.com/CearDragon/ultima-vi-online ; https://wiki.ultimacodex.com/wiki/Ultima_VI_Online ; https://ultima6.ultimacodex.com/ultima6-online/ (`forme.md`, §2.1; `motore.md`, §4.4);
- Exult, FAQ 1.8: https://exult.info/faq.html ; xu4: https://github.com/xu4-engine/u4 ; Classic Ultima Online: https://ultima4.ultimacodex.com/classic-ultima-online-u4-multiplayer/ (`motore.md`, §4.4);
- ScummVM e il gioco in rete di Backyard: https://www.scummvm.org/news/20230406/ ; https://docs.scummvm.org/en/v2.9.0/help/release.html (dalla ricerca, non lette per intero);
- Ultima Online: https://en.wikipedia.org/wiki/Ultima_Online ; Raph Koster: https://www.raphkoster.com/2006/06/03/uos-resource-system/ (`forme.md`, §2.2);
- i precedenti delle forme: Demon's Souls, http://demonssouls.wikidot.com/world-tendency ; NetHack, https://nethackwiki.com/wiki/Bones ; Boatmurdered, https://en.wikipedia.org/wiki/Boatmurdered ; Journey, Death Stranding, Animal Crossing, Neverwinter Nights, VGA Planets, Diablo, Baldur's Gate, Divinity (`forme.md`, §3, con gli indirizzi);
- lo spirito del gioco: Peter Tieryas, Kotaku, 4/7/2018, https://kotaku.com/the-story-behind-ultima-s-morality-1827298253 ; https://en.wikipedia.org/wiki/Ultima_VI:_The_False_Prophet ; https://en.wikipedia.org/wiki/Ultima_III:_Exodus ; https://wiki.ultimacodex.com/wiki/Seggallion ; https://wiki.ultimacodex.com/wiki/Gem_of_Immortality (`fedelta.md`, Fonti);
- server: GOG, https://www.gog.com/en/game/ultima_456 ; Guacamole, https://guacamole.apache.org/doc/gug/configuring-guacamole.html (letto solo nel riassunto) (`server.md`, §2); https://docs.python.org/3/library/os.html (`critica_fattibilita.md`).

**Dedotto, non provato**: la composizione e la fusione dei salvataggi (P5, P6); il tetto degli oggetti (P5); il telecomando con `pushEvent` e il canale con l'identità (P13); che un salvataggio guasto faccia cadere il caricatore (P16); che la build si applichi a una copia GOG (P1); che una differenza dei dialoghi porti con sé la traduzione leggibile; che `rand()` dia sequenze diverse fra Linux e Windows; che chi ha voluto Ultima a più giocatori abbia sempre scritto un motore nuovo; che in *Ultima VI* si parli e si viaggi più di quanto si combatte.

FINE
