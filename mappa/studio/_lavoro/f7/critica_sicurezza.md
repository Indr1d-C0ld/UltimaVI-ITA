# F7, critica «Sicurezza, riservatezza e vincoli»

*Critica della prima stesura di `mappa/studio/PROGETTO_F7.md` (787 righe, 15/10/2026). Scritta il 15/10/2026. Non ho modificato il progetto: ho scritto solo questo file.*

**Che cosa ho fatto.** Ho letto tutto `PROGETTO_F7.md` e la ricerca `f7/server.md` (§1-§8). Ho riletto le fonti che contano per la sicurezza, in sola lettura: `mappa/web/.htaccess`, `mappa/pubblica.sh`, `mappa/LEGGIMI.md` `Termoclino/deploy/apache-termoclino.conf` e `Termoclino/server/compose.yaml`; `Atlantik/deploy/backup.sh`, `Atlantik/src/Core/Session.php`, `Atlantik/src/Auth/Auth.php`. Ho fatto poche misure innocue: `ss -ltn`, `docker ps`, `id`, `ls -la` di `privato/`, `crontab -l`, `lsblk`, e qualche richiesta `curl` a `http://127.0.0.1` (solo lettura, verso servizi che esistono già). Non ho aperto porte, non ho avviato servizi, non ho toccato file del progetto.

**Come leggere.** Per ogni rilievo dico **dove** (sezione e riga di `PROGETTO_F7.md`), **perché** (con la fonte) e la **proposta**. Distinguo ciò che ho **letto**, ciò che ho **misurato** e ciò che **deduco**. Le pagine web le ho consultate il 15/10/2026.

**In breve.** Tre rilievi gravi, nove medi, nove lievi. Il progetto ha già buone regole: solo la 443, servizi su `127.0.0.1`, comandi all'utente per `/etc` (regola 8, `:121`; §5, `:398`); gettoni per dispositivo con la sola impronta sul server (D17, `:589`); privato di serie (regola 5, D39). Ma su tre punti allenta i vincoli fermi senza dirlo:

1. il **kit** non è «inutile senza la copia»: contiene la traduzione intera, in chiaro (G1);
2. **dove stanno i file** della Sala non è detto. In una cartella servita da Apache, con l'accesso controllato solo da PHP, i salvataggi, il kit e i dati del gioco si scaricano senza account (G2);
3. la **Sala gira come www-data**, lo stesso utente di una ventina di altre applicazioni web. Diventa una fonte per i processi di randolph che scrivono nel gioco, e questo rompe la regola «randolph non si fida di Apache» (G3).

---

## Gravi

### G1. Il kit di differenze contiene i testi di Origin in chiaro, e la consigliata della D11 allenta il vincolo senza dirlo

**Dove.** §3.2, `:183` («un kit privato di differenze rispetto ai file originali, inutile senza la copia»); D11 (a), `:553` («contiene differenze rispetto ai file originali, inutili senza la copia, non file interi»); Sintesi, `:24`; roadmap F7.2, `:404`.

**Perché.**
- *Letto.* (`tools/README.md`, tabella «Cataloghi»). La nostra ScummVM legge le tabelle `u6it_*.tab` e il marcatore `U6IT.TXT`, che stanno in `build/ul6` (`ls build/ul6`: `u6it_cut.tab`, `u6it_gui.tab`, `u6it_msg.tab`, `U6IT.TXT`). `u6it_cut.tab` porta i testi delle scene, cioè la narrazione di Origin tradotta (`tools/README.md`: `scummvm.po` → «testi delle scene» → `u6it_*.tab`).
- *Dedotto dal formato.* Un file di differenze porta i **byte nuovi**. Se un dialogo inglese diventa italiano, il byte nuovo è l'italiano: chi ha il kit può leggerlo tutto anche senza la copia. Per `u6it_*.tab` e `U6IT.TXT` non c'è un originale: nel kit sarebbero **file interi**. Il controllo delle impronte impedisce di applicare il kit ai file sbagliati, ma non impedisce di leggerlo.
- *Il vincolo* (letto in `mappa/LEGGIMI.md:8-9` e nel compito): i testi di Origin, anche tradotti, non vanno mai in un luogo pubblico, e chi gioca deve avere la sua copia. Il kit non è pubblico. Però è una **distribuzione della traduzione** a terzi. Il documento lo dice a metà (`:183`: «è una scelta dell'utente sul suo vincolo»), ma poi la descrive come innocua.

**Proposta.**
1. Correggere la descrizione in §3.2 e in D11 (a), più o meno così: «Il kit contiene la traduzione intera dei testi di Origin, leggibile anche senza la copia, e tre file interi (`u6it_*.tab`, `U6IT.TXT`). Il controllo delle impronte serve solo a non rovinare una copia diversa». Togliere «inutile senza la copia» e «non file interi».
2. Ripensare la consigliata della D11 in questa luce, e lasciare la scelta all'utente con i fatti giusti. Ci sono due strade oneste:
   - **la (b) come consigliata per la prima parte**: gli amici giocano da Balthasar e la traduzione non esce mai (`f7/server.md`, §2.2: «la strada che rispetta di più il vincolo»). Costa P2 e P4 prima della F7.2, e il gioco asincrono diventa «dal browser»;
   - **la (a) tenuta come consigliata, ma con un nome chiaro**: «allenta il vincolo: la traduzione va a persone note, in privato». In questo caso serve un sì esplicito dell'utente, scritto nel §8 delle decisioni, come la regola nuova della D6.
3. Se resta la (a), aggiungere al kit queste difese:
   - un **segno per ogni amico** dentro il kit, per esempio una riga in `U6IT.TXT` con l'identificativo dell'invito, così una copia trovata in giro dice da dove viene;
   - lo scaricamento solo da PHP dopo l'accesso, mai come file statico (G2), con `Cache-Control: private, no-store`;
   - un registro di chi ha scaricato e quando, un numero massimo di scaricamenti, il kit che scade con la build;
   - nessun kit per chi non ha dichiarato la sua copia.
4. Contare nel kit anche `scummvm-it/dati/ultima.dat` e la ScummVM per Windows (`:191`). Sono codice nostro e GPL, ma vanno consegnati con la patch dei sorgenti (`tools/scummvm-it.patch`), come vuole la GPL. Prima di darli, controllare che la patch non contenga testi di Origin: io non l'ho verificato.

### G2. Dove stanno i file della Sala: in una cartella servita, ogni file statico si scarica senza account

**Dove.** §3.1 «Dove nel codice», `:166` («una cartella sorella in `/data/html/`»); §3.3, `:212` (il salvataggio «che passa dalla Sala»); §3.2 e D11 (a), `:183`, `:553` (il kit «scaricabile solo con l'account»); §3.1 «Rischi», `:170` (nomi e luoghi «solo a chi ha l'account»); §3.7, `:323` (il mondo comune in versioni); F7.1, `:403`.

**Perché.**
- *Letto.* `/var/www/html` è un link a `/data/html/` (`ls -la /var/www/html`), che è la `DocumentRoot` del vhost (`000-default-le-ssl.conf:6`). Tutto ciò che sta in `/data/html/u6f7/` si raggiunge per indirizzo, salvo regole di Apache.
- *Letto.* Nel Core di Atlantik l'accesso lo controlla PHP, con sessione e cookie (`Atlantik/src/Core/Session.php:31-51`). Un file che Apache serve da solo (un `.zip`, un `SAVEGAME`, un `.json`) **non passa da PHP**: chi conosce o indovina l'indirizzo lo scarica senza account. Il portale di oggi non ha questo problema, perché HTTP Basic copre tutta la cartella (`W:.htaccess:11-14`). La Sala invece non avrà HTTP Basic (D13 a).
- *Letto, lezione già pagata.* In Atlantik un `.php` messo nella cartella dei caricamenti «veniva ESEGUITO e rispondeva 200»: gli `.htaccess` di protezione erano ignorati perché la configurazione ha `AllowOverride None` (`/etc/apache2/conf-enabled/atlantik.conf:10`, `:30-37`, misurato dal progetto il 19/09/2026).
- *Dedotto.* Senza una regola esplicita, il kit (G1), i salvataggi della staffetta (nati dai file di Origin, `:212`), le versioni del mondo comune, le schermate e il dizionario dei nomi tratti dal gioco (M6) diventano **pagine pubbliche di fatto**. Questo rompe il vincolo «il portale resta privato» e «i testi di Origin mai in una pagina pubblica».

**Proposta.**
1. Una regola nuova nel §2.3: **«Nella cartella servita della Sala ci sono solo il codice PHP pubblico e le risorse del sito (CSS, JS, icone nostre). Ogni dato sta fuori dalla `DocumentRoot` e lo serve PHP dopo il controllo dell'account.»**
2. I dati vanno in una cartella fuori da `/data/html/`, per esempio `/data/u6f7/`. `/data` è di root (`ls -ld /data`), quindi la crea l'utente: `sudo install -d -o randolph -g www-data -m 2750 /data/u6f7`. Dentro, le sottocartelle del G3 (`ingresso/`, `deposito/`).
3. PHP serve i file con `readfile()` dopo il controllo, con il percorso vero verificato (come fa già `condivisa.php` con `privato/schermate/`, `W:condivisa.php:10-11`), `Content-Type` fisso, `X-Content-Type-Options: nosniff`, `Content-Disposition: attachment` per i file del gioco, `Cache-Control: private, no-store`.
4. `u6f7.conf` come quelli di Atlantik e Termoclino (`apache-termoclino.conf`, righe dopo `:24`): `AllowOverride None`; `<DirectoryMatch "/u6f7/(src|config|storage|bin|deploy|docs|tests|views|dati)(/|$)"> Require all denied`; il `<FilesMatch>` per `.md`, `.sql`, `.log`, `.ini`, `.sh`; nessun elenco delle cartelle. I blocchi `<Directory>` vanno scritti con `/var/www/html/u6f7` (`apache-termoclino.conf:10-14`).
5. Dopo l'installazione, una prova da fare: un file sentinella nella cartella dei dati e una richiesta `curl` anonima che deve rispondere 403 o 404. Si mette nei collaudi della F7.1.

### G3. La Sala gira come www-data e diventa una fonte per i processi di randolph che scrivono nel gioco

**Dove.** Regola 3, `:116`, e regola 7, `:120` (la regola 7 parla solo di ciò che arriva «dal PC di un amico»); §3.4 «Come», `:242` («Il cronista dello spazio riceve dalla Sala le notizie degli altri… Scrive i file che il motore già legge»); §3.4 punto 6, `:238` (`BOOK.DAT` scritto dal lanciatore); §3.3, `:212` (il salvataggio della staffetta); §3.5, `:256` (il messaggero); §3.7, `:313-317`, `:323` (compositore, mondo comune in versioni nella Sala).

**Perché.**
- *Letto.* Il portale separa due poteri. Apache scrive solo in `privato/appunti/`. I processi di randolph non se ne fidano: niente link simbolici, solo file regolari, solo tabelle vere (`mappa/LEGGIMI.md`, §Sicurezza; `mappa/cronista.py:478-492`, `O_NOFOLLOW`). Lo scopo è scritto in `mappa/pubblica.sh:8-11`: «un www-data compromesso da un'altra webapp» non deve far sovrascrivere a randolph i suoi file.
- *Letto e misurato.* `www-data` è l'utente di tutte le applicazioni PHP del server: in `/data/html/` ci sono forum, wikispooks, filegator, gallery, blog, epstein, rssintel e altre (`ls -la /data/html`). Una sola falla in una di queste dà a chi attacca tutto ciò che www-data può scrivere. Dà anche le credenziali della base della Sala, che PHP deve poter leggere.
- *Dedotto.* Con la Sala, i dati scritti da www-data (la base e i file caricati) arrivano fino ai processi di randolph:
  - il cronista dello spazio dell'utente, che scrive `diario_gioco.txt`, `canto_bivacco.txt` e l'eco, letti dal C++ della nostra ScummVM;
  - il compositore e il messaggero, che scrivono nel `SAVEGAME`;
  - il lanciatore che riscrive `BOOK.DAT`.
- Il documento non dice come questi programmi leggono la Sala: direttamente dalla base, dai file, o via HTTPS. Non dice nemmeno che vale la stessa diffidenza di `privato/appunti/`. In più, se le «versioni» del mondo comune e dei salvataggi stanno dove www-data scrive, un'altra applicazione compromessa può **riscrivere la storia**: cambiare una versione vecchia, togliere il ripristino. Le versioni della regola 12 (`:125`) allora non proteggono più.

**Proposta.**
1. Una regola nuova, la 14 del §2.3: **«La Sala è www-data. Ciò che la Sala consegna ai processi di randolph si tratta come `privato/appunti/`: non è fidato, si controlla di nuovo, e non si segue nessun link.»**
2. Tre cartelle con tre padroni, sotto `/data/u6f7/` (G2):
   - `ingresso/` (`2770 randolph:www-data`): PHP ci scrive ciò che arriva (salvataggi, schermate, posta del mondo), un file per richiesta, col nome scelto da PHP;
   - un **validatore** che gira come randolph, dal crontab con `flock` o al bisogno. Legge `ingresso/` in un contenitore senza rete, in sola lettura, con limiti di tempo e di memoria (`f7/server.md`, §5). Controlla, **riscrive in forma canonica** (M5) e mette il risultato in `deposito/`;
   - `deposito/` (`2750 randolph:www-data`): le versioni del mondo comune, i salvataggi accettati, il kit. PHP li legge e li serve, ma non li può riscrivere. È la stessa forma di `privato/` oggi (`pubblica.sh:28`).
3. Le versioni hanno un **registro di impronte** (SHA-256 di ogni versione, con data e autore), scritto dal validatore in `deposito/`. Compositore, messaggero e lanciatore rifiutano una versione che non torna con il registro.
4. Il cronista dello spazio prende le notizie degli altri **dal deposito o dall'API** (JSON con uno schema chiuso: tipo da un elenco, numeri negli intervalli, testi solo dal vocabolario del D22). Non le prende mai dalla base con le credenziali di PHP. Dopo, `per_pergamena()` e i limiti di formato (17 caratteri, al più 8 righe, `mappa/cronista.py:3724-3733`).
5. Il messaggero e il compositore (F7.7) aprono i file con `O_NOFOLLOW`, scrivono in una cartella nuova e la scambiano con un `rename`. Non scrivono mai seguendo un percorso che viene dalla Sala.
6. Aggiungere a D40 (`:731`): «la fiducia nella Sala stessa è quella che si ha in www-data».

---

## Medi

### M1. HTTPS non è obbligato: per indirizzo IP, sul :80, le pagine e il WebSocket rispondono in chiaro

**Dove.** Regola 8, `:121`; D5 (a), `:514`; F7.1, `:403`.

**Perché.**
- *Letto.* Il vhost :80 rimanda a HTTPS solo se il nome è quello del sito (`000-default.conf:79-80`, `RewriteCond %{SERVER_NAME} =timrouter.dns.army`). Il portale lo sa e si difende con `SSLRequireSSL`, perché «in HTTP (per IP o per nome di rete locale, dove il vhost :80 non reindirizza)» la password viaggerebbe in chiaro (`W:.htaccess:4-9`).
- *Misurato* (15/10/2026, `curl -H 'Host: 127.0.0.1' http://127.0.0.1/...`):
  - `/u6mappa/` → 403 (giusto);
  - `/atlantik/` e `/termoclino/` → 200 in chiaro, con `Set-Cookie: termoclino_sess=…; HttpOnly; SameSite=Lax` **senza `Secure`**;
  - `/termoclino/ws` → la risposta del server Node in chiaro («qui si parla solo WebSocket»). Il `ProxyPass` messo nel contesto del server vale anche sul :80, come dice lo stesso file (`apache-termoclino.conf:17`).
- *Letto.* Il Core mette `secure` solo se la richiesta è in HTTPS (`Atlantik/src/Core/Session.php:35`).
- *Dedotto.* Se la Sala copia Core e configurazione di Termoclino com'è, la pagina di accesso, il cookie e il WebSocket del tavolo funzionano anche in chiaro sul :80. Oggi l'HSTS è a `max-age=0` (`000-default-le-ssl.conf:212`), quindi non c'è nemmeno quella rete sotto. Se il :80 sia raggiungibile da Internet per IP dipende dal router: non l'ho potuto vedere.

**Proposta.**
1. In `u6f7.conf`, per tutto `/u6f7/`: `<Location /u6f7/> SSLRequireSSL </Location>`, oppure `<If "%{HTTPS} != 'on'"> Require all denied </If>`.
2. Il `ProxyPass` del WebSocket va **dentro** quel `<Location>`, o con la stessa condizione, non nel contesto del server.
3. Nel Core copiato, cookie `secure` **sempre**, non «se HTTPS».
4. Nel collaudo della F7.1, le stesse richieste di sopra devono dare 403.
5. Fuori dalla F7, solo come informazione per l'utente: Atlantik e Termoclino rispondono oggi in chiaro per IP (L9).

### M2. I contenitori del gioco su Balthasar: rete, porte, limiti, e che cosa può fare chi ha la tastiera

**Dove.** §3.2, `:181`, `:192`; §3.6 «Come», `:283`; D10 (a) e (b), `:546-547`; F7.5, `:408`; P2 e P4, `:378`, `:380`.

**Perché.**
- *Letto.* Il modello indicato è Termoclino (`:121`; `f7/server.md`, §3, regola 4). Il suo contenitore usa `network_mode: host` (`Termoclino/server/compose.yaml:20`): dentro, `127.0.0.1` è il loopback della macchina.
- *Misurato* (`ss -ltn`). Su `127.0.0.1` di Balthasar ascoltano, fra gli altri:
  - MariaDB di sistema (`:3306`) e quella di prova (`:33308`);
  - il terminale web della landing page (`:8137`);
  - Dashy (`:4000`).

  Su `0.0.0.0:5900` c'è il VNC del desktop (`ps`: `x11vnc … -rfbport 5900 -shared`).
- *Dedotto.* Un contenitore di gioco con la rete dell'host raggiunge tutti questi servizi. Se il suo VNC «su 127.0.0.1» sta nella rete dell'host, lo raggiunge anche ogni processo della macchina, compresa ogni applicazione PHP come www-data.
- *Letto.* Chi esce dal gioco si trova al prompt dell'originale.
- *Da conoscenza, da verificare in P2.* Al prompt chi ha la tastiera può cancellare i file montati e montare qualunque cartella che il processo vede (`mount D /`). Nel tavolo la tastiera «passa di mano» (`:274`): la riceve un amico.
- *Letto e misurato.* randolph è nel gruppo `docker` (`id`). Chi controlla Docker controlla la macchina come root: un'evasione da un contenitore mal chiuso vale più di un errore nel gioco.

**Proposta.** Una regola per i contenitori di gioco, nel §3.2 e nel §3.6:
1. **Mai la rete dell'host.** Si usa `network_mode: none` più un socket Unix in un volume per il VNC o websockify. In alternativa una rete `internal: true` e la sola porta del websockify pubblicata su `127.0.0.1:<porta>` (mai `-p <porta>` senza indirizzo: Docker la aprirebbe su tutte le interfacce, scavalcando il firewall; vedi `trm-prova-db` su `127.0.0.1:33308`, `docker ps`). Il VNC non usa mai la 5900, che è del desktop.
2. Come Termoclino: `read_only`, `cap_drop: ALL`, `no-new-privileges`, utente non root dentro. In più: `pids_limit`, `mem_limit`, `cpus` (per esempio 1,0), e un numero massimo di tavoli accesi insieme, deciso dopo P4.
3. **Dentro il contenitore solo ciò che serve a quella partita**: la build di quel giocatore senza ritratti personali (`:283`), i suoi salvataggi in un volume suo, niente di `privato/` dell'utente, niente `~/.config/scummvm`, nessun socket di Docker.
4. Altrimenti una copia usa e getta per sessione.
5. Nella pagina del tavolo, un **elenco bianco dei tasti** inoltrati: i tasti del gioco sì; Ctrl+F5, Alt+F4, Ctrl+F9, Ctrl+F1, Alt+Invio no. Lo stesso elenco serve al telecomando (M4).
6. Il contenitore si accende per la serata e si spegne alla fine (L7). Le immagini si scaricano con il permesso dell'utente (`:192`) e si fissano per impronta (`image@sha256:…`).

### M3. Guacamole: l'amministratore di serie, la sua autenticazione e la sua superficie

**Dove.** §3.2, `:192`; §3.6 «Come», `:283`; F7.5, `:408`; P2, `:378`.

**Perché.**
- *Letto sul web* (https://guacamole.apache.org/doc/gug/mysql-auth.html, consultata il 15/10/2026). Con l'autenticazione su base di dati, gli script creano l'utente `guacadmin` con password `guacadmin`, e il manuale dice di cambiarla subito.
- *Letto sul web* (https://guacamole.apache.org/doc/gug/json-auth.html, consultata il 15/10/2026). Esiste un'estensione «Encrypted JSON» che accetta un JSON firmato con HMAC-SHA256, cifrato con AES-128-CBC e con una scadenza, mandato a `/api/tokens`. È l'aggancio naturale per il biglietto di 60 secondi del progetto. `f7/server.md`, §4.2, lo lasciava «da provare».
- *Dedotto.* Guacamole è un'applicazione Java (Tomcat) più `guacd`. È molto più grande di noVNC e ha le sue pagine di accesso e di amministrazione. Esposta sotto `/u6f7/tavolo/` senza un aggancio stretto, sarebbe una seconda porta d'ingresso con regole sue.

**Proposta.**
1. Nel §3.6 e in P2: con Guacamole, **solo l'estensione Encrypted JSON**, niente autenticazione su base di dati (quindi nessun `guacadmin`), chiave segreta fuori dalla cartella servita (come quella dell'HMAC, `f7/server.md`, §4.2), scadenza di 60 secondi e una connessione sola per biglietto.
2. Pagine di amministrazione di Guacamole negate da Apache: si inoltra solo il tunnel e l'API dei gettoni.
3. Mettere in P2 anche l'alternativa più piccola: noVNC con websockify, con il biglietto controllato da un piccolo aiutante nostro (come il server di Termoclino controlla il primo messaggio, `Termoclino/docs/PROTOCOLLO.md:12-17`) e il suono a parte. A pari suono e ritardo, la più piccola è la più sicura.
4. Gli appunti condivisi (clipboard) e lo scambio di file del VNC spenti.

### M4. Il canale del telecomando «su 127.0.0.1» lo raggiunge ogni processo della macchina

**Dove.** §3.6 «Dove nel codice», `:289` («una cartella di comandi o un socket solo su `127.0.0.1`»); tabella del §3.6, `:275` («un filtro che lascia passare solo i tasti di chi ha il turno»); P13, `:389`.

**Perché.**
- *Dedotto.* Un socket TCP su `127.0.0.1` non ha padrone: lo apre ogni processo di Balthasar, anche un'applicazione PHP compromessa (G3). Una «cartella di comandi» scrivibile da www-data rompe la regola 3.
- Il filtro della tabella sceglie **chi** può mandare tasti, ma non **quali** tasti: con `pushEvent` (`SV:common/events.h:498`) passa anche il menu del motore (M2).

**Proposta.**
1. Il canale è un **socket Unix** dentro il contenitore del tavolo, in una cartella `0700` dell'utente del gioco, oppure un file di comandi in una cartella di randolph che www-data non può scrivere. Mai TCP. Lo raggiunge solo l'aiutante del tavolo, che riceve i comandi dal WebSocket già autenticato col biglietto.
2. Il filtro diventa **due controlli**: chi ha il turno (dalla tabella giocatore → compagno) e un elenco bianco dei tasti del combattimento. Più un freno sulla quantità di comandi, per esempio 20 al secondo come Termoclino (`PROTOCOLLO.md:9`).
3. Scrivere in P13 anche la prova negativa: un tasto fuori elenco, o del giocatore sbagliato, non arriva al motore.

### M5. Il salvataggio della staffetta può colpire il PC del giocatore dopo

**Dove.** §3.3, `:212` («tutti i 64+5 blocchi, `OBJLIST` di almeno 0x1c73 byte»); regola 7, `:120`; F7.3, `:405`.

**Perché.**
- *Letto.* Il controllo proposto è quello che la nostra ScummVM fa prima di toccare il mondo (`N:save/save_game.cpp:206-241`): esistenza dei blocchi e misura minima. Serve contro un file rotto per caso, non contro uno costruito.
- *Dedotto.* Nella staffetta il file che arriva da A **passa di mano** a B, che lo carica nel suo motore. Nuvie è C++: un `OBJBLK` costruito apposta, con numeri fuori misura o una lista di oggetti che non torna, colpisce il PC di B, non il server. «Almeno 0x1c73» lascia passare anche un file molto più grande. Il documento non dice come viaggiano i 70 file (un archivio? quali nomi?), e un archivio ha i suoi trucchi: percorsi con `../`, link, bombe di compressione.

**Proposta.**
1. Alla riconsegna, il validatore (G3) **legge tutto il salvataggio** con il lettore del banco e di `anatomia.py`: ogni oggetto, ogni intervallo, ogni conteggio. Poi lo **riscrive in forma canonica**. Al giocatore dopo si consegna la copia riscritta, mai i byte caricati.
2. Misure **esatte**, non minime: `OBJLIST` di 0x1c73 byte, e un massimo per ogni `OBJBLK`.
3. Il formato di viaggio è fisso: un archivio con un elenco chiuso di nomi (`OBJLIST`, gli `OBJBLK` del formato), niente sottocartelle, niente link, misura totale massima (per esempio 1 MB: il mondo intero è 140-175 KB, `:20`), rapporto di compressione massimo. Si apre nel contenitore del validatore.
4. Dal lato di chi riceve, il sincronizzatore scrive nella cartella `SAVEGAME` solo i nomi dell'elenco, a gioco chiuso, dopo una copia, con `O_NOFOLLOW` dove il sistema lo consente.

### M6. «Al server solo numeri» non regge con ciò che la Sala mostra, e con amici senza portale

**Dove.** Regola 4, `:117` («chi legge la vede scritta coi dati privati del portale»); §3.1 «Che cosa», `:153` (si mostrano «la riga del diario, una schermata, la cronaca stampabile»); §3.1 «Rischi», `:170` («mostra nomi e luoghi tratti dai dati del gioco solo a chi ha l'account»); D15 (a), `:578` (gli amici senza portale); D39 (a), `:726`.

**Perché.**
- *Letto.* La regola 4 vuole che il server riceva solo numeri, e che ciascuno li traduca in parole con i dati del **suo** portale (`f7/server.md`, §7). Ma con D15 (a) gli amici **non hanno un portale** (`:578`). Allora chi scrive «Lord British» al posto di «PNG 5» per un amico è la Sala, con un dizionario tratto dai dati del gioco (`W:dati/`, generato dai file tradotti, `mappa/LEGGIMI.md`, «Le parti»).
- *Dedotto.* Le schermate mostrano grafica e testo del gioco. La cronaca stampabile e la riga del diario hanno nomi e luoghi. Tutto questo è più di «numeri».
- *Dedotto.* Non è vietato: la Sala è privata. Ma il documento oggi dice due cose che non stanno insieme, e quindi non dice dove sta il dizionario, chi lo vede e come lo si protegge.

**Proposta.**
1. Riscrivere la regola 4 in due righe. Le **notizie** viaggiano come numeri. La Sala tiene un **dizionario** tratto dai dati del gioco, privato come il portale, servito solo da PHP dopo l'accesso (G2), mai come file statico, mai in un repository (M7). Schermate e cronaca stampabile sono **eccezioni dichiarate**, private, per scelta del giocatore.
2. Nella regola 5 e in D39: **la Sala non ha pagine pubbliche.** `condivisa.php` resta l'unica pagina senza password di tutto il progetto (`W:.htaccess:16-26`). Le schermate della Sala non hanno un gettone pubblico.
3. Le conversazioni (con i testi del gioco, `gioca.sh:26-31`) e i JSON di `privato/conversazioni/` restano esclusi dal pubblicatore per **codice**: un elenco bianco di tipi, non un elenco nero.

### M7. Il codice nuovo e i repository: che cosa non va mai nel pubblico

**Dove.** §3.1 «Dove nel codice», `:166`; §3.2, `:195`; regola 3, `:116`; la roadmap in generale, `:402-411`. Il documento non dice dove va il codice della Sala, del sincronizzatore, del kit e del validatore.

**Perché.**
- *Letto* (prassi dell'utente, memoria «Prassi repo GitHub»). Ogni progetto pubblicato è una coppia di repository: `My_X` privato e `X` pubblico GPL3, derivato da uno script con guardie. Per Ultima VI il pubblico contiene «solo strumenti e patch» (`mappa/LEGGIMI.md:8-9`).
- *Dedotto.* La F7 produce codice che **viene voglia di pubblicare**, perché il Core e il sincronizzatore sono riusabili. Ma accanto avrà materiale che non può uscire: il dizionario della Sala, i dati di `W:dati/`, le prove con copie di `SAVEGAME` (nate dai file di Origin, `:212`), il kit e le sue impronte, `proprieta_bit.json` se porta citazioni dei listati, il vocabolario del D22 se cita testi di Origin.

**Proposta.**
1. Una riga nel §2.3, regola 3: il codice della F7 sta nel progetto `ultima6` (privato). Se un giorno se ne pubblica una parte, si usa lo script con le guardie della prassi, con una **guardia in più**: nessun file con byte dei file del gioco (confronto delle impronte con `ul6/` e `build/ul6/`) e nessun testo dei `.po`.
2. Il vocabolario dei messaggi (D22) va scritto **da noi**, in italiano del gioco ma senza frasi di Origin, così resta pubblicabile.
3. Le prove della F7 con salvataggi vanno in `mappa/studio/_lavoro/f7/prove/`, che non entra mai in un repository pubblico. Va scritto nel `LEGGIMI.txt` delle prove.

### M8. Il backup (D41) dice «quando», non «dove», «come» e «come si torna indietro»

**Dove.** D41 (a), `:737`; F7.0, `:402`; §6, `:464`; regola 12, `:125`.

**Perché.**
- *Letto e misurato.* Il backup di Atlantik scrive in `${HOME}/backup-atlantik`, `chmod 700` (`Atlantik/deploy/backup.sh:21`, `:26`). Balthasar ha **un solo disco**: `/` e `/data` sono partizioni dello stesso `sda` (`lsblk`). Un backup sullo stesso disco protegge dagli errori, non da un guasto del disco.
- *Letto e misurato.* `privato/appunti/appunti.sqlite` è di www-data (`ls -la /data/html/u6mappa/privato/appunti/`). Un backup che gira come randolph e lo copia seguendo i link, o un ripristino che scrive seguendo i link, è proprio la strada che `pubblica.sh:8-11` vuole chiudere.
- *Misurato.* In `privato/` c'è anche un `appunti.sqlite` di www-data del 24/09, fuori da `appunti/` (`ls -la /data/html/u6mappa/privato/`). Va capito se è un resto da escludere.
- *Letto.* I dati da salvare comprendono i ritratti sostitutivi, dati personali e sensibili (`f7/server.md`, §7), e materiale nato dai file di Origin (schermate, salvataggi). Una copia fuori dalla macchina, se mai si fa, non può andare in chiaro su un servizio esterno.
- *Letto.* «Chi lascia il gioco può chiedere che le sue notizie spariscano» (D39 a, `:726`). Con 14 giorni di copie, restano lì per altri 14 giorni.
- *Dedotto.* Per la Sala servono una copia della base e una dei file del deposito **dello stesso istante**. Altrimenti il ripristino rimette una base che parla di versioni del mondo che non ci sono più. E nella F7.7 un ripristino del mondo comune lascia i salvataggi locali dei giocatori «più avanti» del mondo.
- *Letto.* Il documento non la mette fra le cose da salvare.

**Proposta.** In D41 (a) e nella F7.0:
1. **Dove**: `~/backup-u6/`, `0700`, fuori da `/data/html/`. Si dice in chiaro che è sullo stesso disco. Una seconda copia altrove (per esempio su un'altra macchina di casa) è una decisione per l'utente: se sì, cifrata (per esempio con `age`), mai su GitHub né su un servizio di terzi in chiaro.
2. **Come**: SQLite con l'API di backup (`sqlite3 … ".backup"` o `sqlite3.Connection.backup`). `appunti/` aperto con la stessa diffidenza del cronista (`O_NOFOLLOW`, file regolari, `cronista.py:478-492`). `tar` e `rsync` senza seguire i link (niente `tar -h`, niente `rsync -L`/`--copy-links`). (gioco, sito, punti).
3. **Ripristino**: sempre in una cartella nuova, poi scambio; mai sopra i file vivi seguendo i link. La prova di ripristino si fa ogni volta che cambia lo script, come Atlantik (`deploy/02-prova-ripristino.sh`).
4. **Per la Sala**: `mysqldump --single-transaction` più il deposito, presi sotto lo stesso lucchetto del validatore (G3); nel dump c'è l'impronta dell'ultima versione del registro.
5. **Cancellazione**: scrivere in D39 che una notizia cancellata resta nelle copie fino a 14 giorni, e poi sparisce.
6. **Nella F7.7**: un ripristino del mondo comune è un fatto della partita. Va annunciato e scritto negli Annali, con la regola «chi ha giocato dopo la versione ripristinata rigioca da lì, oppure la sua sessione si rifonde» (D31).

### M9. Mancano i limiti: misure, frequenze, quote e il percorso degli inviti

**Dove.** Regola 8, `:121` (porte e sottopercorsi, ma nessun limite); D13 (a), `:567` («su invito»); D40 (a), `:731`; §3.1, `:159`.

**Perché.**
- *Letto.* Il portale ha `LimitRequestBody 1048576` (`W:.htaccess:30`); Termoclino frena a 20 messaggi al secondo e 16 KiB (`PROTOCOLLO.md:9`, `:26`). Il documento li cita solo nella ricerca (`f7/server.md`, §5), non nelle regole.
- *Letto.* Il Core nasce con la **registrazione aperta** e la conferma per e-mail (`Atlantik/src/Auth/Auth.php:12-17`: «registrazione, verifica dell'indirizzo»). L'invito va costruito: non c'è già.
- *Letto* (memoria «SubSpazio mail/Brevo»; `f7/server.md`, §4.1). La posta degli altri giochi passa da Brevo, cioè da un servizio esterno. Gli indirizzi degli amici uscirebbero dalla macchina.

**Proposta.** Una regola 8 bis, con numeri da rivedere dopo la F7.1:
1. `LimitRequestBody` per `/u6f7/`: 1 MB per le pagine, 2 MB per l'ingresso dei salvataggi; JSON al più 64 KB.
2. Per account: al più 60 notizie l'ora, 20 salvataggi e 50 schermate al giorno, una quota di spazio (per esempio 200 MB) e un numero massimo di versioni tenute.
3. WebSocket del tavolo: una connessione per biglietto, al più 4 per account, messaggi al più 16 KiB, 20 al secondo, chiusura dopo un'inattività.
4. Accesso: il `RateLimiter` del Core (`src/Core/RateLimiter.php:17`) su accesso, inviti e gettoni.
5. **Inviti**: registrazione aperta spenta nella configurazione. Inviti monouso, con scadenza (per esempio 7 giorni), revocabili, creati solo dall'utente. Indirizzo e-mail facoltativo. Se c'è la posta, scrivere agli amici che passa da Brevo.
6. Revoca: chiudere un account chiude subito le sue sessioni, i suoi gettoni e i suoi biglietti.

---

## Lievi

### L1. Il sincronizzatore sul PC dell'amico

**Dove.** §3.2, `:180`; D17 (a), `:589`.
**Perché.** *Dedotto.* È un programma nostro su un PC che non controlliamo. Parla con la Sala e scrive nella cartella del gioco.
**Proposta.**
- verifica TLS sempre accesa (mai `verify=False`), indirizzo della Sala fisso nel programma;
- gettone in un file leggibile solo dall'utente del PC, o nel portachiavi del sistema;
- il programma non esegue mai nulla di ciò che riceve e scrive solo i file di un elenco fisso (`diario_gioco.txt`, `canto_bivacco.txt`, l'eco, e `SAVEGAME` solo nella staffetta, M5);
- gli aggiornamenti si scaricano dalla Sala con la loro impronta SHA-256, controllata prima di sostituire il programma.

### L2. Nomi degli Avatar e testi dei giocatori, nel sito e nel gioco

**Dove.** §3.4, `:234`, `:242`; D22, `:620-621`; §3.4 punto 6, `:238`.
**Perché.** *Dedotto.* Il nome dell'Avatar è testo libero, scritto dall'amico nel suo gioco. Passa nella Sala (HTML), nel canto e nel diario degli altri (pergamena), e forse in `BOOK.DAT`. Con D22 (b) anche i messaggi sono testo libero.
**Proposta.**
- nella Sala tutto si scrive come testo (escape in PHP, `textContent` in JS, mai `innerHTML`), con una CSP come quella del portale (`W:.htaccess:41`);
- i nomi passano da `per_pergamena()` come i messaggi, con forma Unicode NFC e al più 13 caratteri (o la misura del gioco, da leggere);
- per `BOOK.DAT` (dopo P8) solo i caratteri di `traduzione/charset.tsv`, mai i segni che nell'originale sono comandi (`% ^ & \``, nota della memoria del progetto);
- i messaggi del vocabolario chiuso viaggiano come **identificativi** del vocabolario, non come testo.

### L3. Spoiler e posizione si filtrano prima di partire, non dopo

**Dove.** Regola 6, `:119`; D39 (a), `:726` (posizione «solo come città o regione»); §3.1, `:153`.
**Perché.** *Dedotto.* Se la Sala manda al browser tutte le notizie e le nasconde in JS secondo lo spoiler, la notizia arriva comunque a chi apre gli strumenti del browser. Se il pubblicatore manda la casella e la Sala la riduce a «Britain», la casella è già sul server.
**Proposta.**
- lo spoiler di chi legge si applica **in PHP**, prima della risposta;
- la posizione la riduce a regione il **pubblicatore** o il sincronizzatore, prima di mandarla;
- `vivo.json` non lascia mai il PC o lo spazio del giocatore.

### L4. L'API dei programmi separata da quella delle pagine

**Dove.** D17 (a), `:589`; §3.1, `:159`.
**Perché.** *Letto.* Il portale difende le scritture con l'intestazione `X-Richiesta` (`W:api.php:20-23`); il Core ha il CSRF nel router (`f7/server.md`, §6). *Dedotto.* Se lo stesso indirizzo accetta sia il cookie sia il gettone, una pagina estranea può far scrivere il browser dell'amico.
**Proposta.**
- `/u6f7/api/` accetta **solo** `Authorization: Bearer`, nessun cookie;
- le pagine accettano solo la sessione, con il CSRF del Core;
- nessuna intestazione CORS;
- ogni gettone ha un ambito stretto, come in `f7/server.md`, §4.2.

### L5. Credenziali, segreti e la base

**Dove.** D19 (a), `:599`; §3.6, `:283` (il segreto dell'HMAC).
**Perché.** *Letto.* Atlantik tiene la configurazione in `/etc/atlantik/config.php`, fuori dalla cartella servita (`f7/server.md`, §4.2). La MariaDB di prova di Termoclino è pubblicata solo su `127.0.0.1:33308` (`docker ps`).
**Proposta.**
- `/etc/u6f7/config.php` (`0640 root:www-data`), creato dall'utente con `sudo`;
- un utente della base con i soli permessi sulla base `u6f7`, senza `GRANT` né `FILE`;
- se MariaDB sta in Docker, porta solo su `127.0.0.1` e volume compreso nel backup (M8);
- segreto dell'HMAC e chiave di Guacamole (M3) nello stesso file, mai nel codice.

### L6. «L'amministratore vede tutto»: dirlo per intero

**Dove.** D39 (a), `:726`.
**Perché.** *Letto.* La ricerca dice «chi tiene il server (l'utente, e chi lavora sul server con lui)» (`f7/server.md`, §7). *Dedotto.* Fra chi lavora sul server ci sono anche le sessioni di lavoro con Claude, che leggono file e basi di dati quando l'utente chiede un lavoro sulla Sala.
**Proposta.** Nelle due righe d'ingresso della Sala: «L'amministratore del server, e gli strumenti con cui lavora, possono leggere tutto ciò che sta nella Sala. I ritratti, gli appunti e le conversazioni non lasciano mai il tuo spazio». Più la riga sulla posta (M9).

### L7. I servizi: chi li accende e chi li spegne

**Dove.** §3.1, `:162` (il pubblicatore «gira su Balthasar»); F7.5, `:408`; §5, `:398`.
**Perché.** *Letto.* Il documento consegna all'utente ciò che tocca `/etc` (bene) e non propone unità systemd (bene). Non dice però come vive il pubblicatore, né chi spegne il tavolo. *Dedotto.* Un servizio utente di systemd, per restare vivo dopo l'uscita, chiede `loginctl enable-linger`, che vuole `sudo`.
**Proposta.**
- il tavolo si accende per la serata con uno script e si spegne alla fine, con un tempo massimo (per esempio 6 ore), mai con `restart: unless-stopped`;
- ogni processo ha un modo scritto per fermarlo, per PID.

### L8. Ultima VI Online (D45 b) e i file da fonte terza

**Dove.** D45 (b), `:763`; P14, `:390`.
**Perché.** *Letto in `f7/server.md`, §2.0.* Il server di U6O ascolta di serie sulla porta TCP 22, su tutte le interfacce. La 22 di Balthasar è già di `sshd` (`ss -ltn`: `0.0.0.0:22`). L'archivio viene da un repository di terzi.
**Proposta.**
- `--network none`, oppure una porta diversa pubblicata solo su `127.0.0.1`;
- compilato dal sorgente dentro il contenitore, senza cartelle dell'host oltre a una copia del gioco in sola lettura;
- l'archivio trattato come file non fidato: si apre solo nel contenitore.

### L9. Trovate per strada, solo come informazione (fuori dalla F7)

Non sono pendenze di questo progetto. Le scrivo perché l'utente le sappia.
- **Atlantik e Termoclino in chiaro per IP** (misurato il 15/10/2026, M1). Per indirizzo IP sul :80, le loro pagine rispondono 200, il cookie di Termoclino nasce senza `Secure`, e il WebSocket di Termoclino risponde in chiaro. Se il :80 sia raggiungibile da Internet per IP dipende dal router.
- **Il VNC del desktop** su `0.0.0.0:5900` (misurato, `ss -ltn`; `ps`: `x11vnc … -rfbauth … -shared -forever`). Conferma ciò che dice il §6 (`:465`). Una via possibile, da decidere fuori dalla F7: `-localhost` più un tunnel SSH.
- **L'HSTS** a `max-age=0` (`000-default-le-ssl.conf:212`): confermato, come dice il §6 (`:466`).
- **Il file `privato/appunti.sqlite`** di www-data, del 24/09, fuori da `appunti/` (M8).

---

## Le correzioni in una tabella

| Rilievo | Che cosa cambia nel documento | Dove | Decisione toccata |
|---|---|---|---|
| G1 | descrizione onesta del kit; consigliata da rivedere o da dichiarare come allentamento; segno per amico | §3.2, D11, Sintesi | D11, D10 |
| G2 | regola «nessun dato nella cartella servita»; `/data/u6f7/`; PHP serve i file; `u6f7.conf` con i divieti | §2.3, §3.1, F7.1 | D13, D19 |
| G3 | regola 14; ingresso, validatore, deposito; registro delle impronte | §2.3, §3.3, §3.4, §3.5, §3.7 | D6, D21, D31, D40 |
| M1 | HTTPS obbligato su `/u6f7/` e sul WebSocket; cookie sempre `Secure` | regola 8, D5 | D5 |
| M2 | contenitori senza rete dell'host, limiti, tasti in elenco bianco, `exit` | §3.2, §3.6, P2, P4 | D10, D4 |
| M3 | Guacamole solo con JSON cifrato, niente `guacadmin`; noVNC in P2 | §3.6, P2 | D4 |
| M4 | socket Unix, elenco bianco dei tasti, prova negativa | §3.6, P13 | — |
| M5 | lettura completa e riscrittura canonica; misure esatte; formato di viaggio | §3.3, regola 7 | D12 |
| M6 | regola 4 riscritta; dizionario privato; nessuna pagina pubblica nuova | regola 4, regola 5, D39 | D15, D39 |
| M7 | dove sta il codice; guardia contro i byte del gioco; vocabolario nostro | regola 3 | D22 |
| M9 | regola 8 bis con i limiti; inviti monouso; posta | regola 8, D13 | D13, D40 |
| L1-L8 | dettagli nelle schede | vedi sopra | D17, D19, D22, D39, D45 |

**Che cosa resta da provare** (da aggiungere al §4.2):
- dopo la F7.1, i `curl` anonimi di G2 e di M1, che devono dare 403 o 404;
- in P2, le prove negative dei tasti (M2, M4) e l'aggancio JSON di Guacamole (M3);

FINE
