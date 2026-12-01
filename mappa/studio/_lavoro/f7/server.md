# F7, ricerca «Server, sicurezza e chi gioca»

*15 ottobre 2026 · ricerca per il progetto della F7 (il multigiocatore persistente) · solo lettura: nessun file del progetto, del server o degli altri giochi è stato toccato; l'unica prova (la lettura del `README.md` di Ultima VI Online) è fatta in scratch.*

**Come leggere le fonti.** `percorso:riga` sono righe che ho riletto oggi. Per il web: indirizzo e data di consultazione. Scrivo **«letto»** quando un fatto viene da un file o da una pagina, **«dedotto»** quando è un mio ragionamento, **«da provare»** quando serve una prova prima di contarci. Abbreviazioni: `M:` = `/data/claude/ultima6/mappa/`, `W:` = `M:web/`, `SSL:` = `/etc/apache2/sites-enabled/000-default-le-ssl.conf`. Impegno: **S** = una sessione, **M** = da due a quattro, **L** = un lavoro lungo.

**Che cosa NON decide questa ricerca.** La forma del gioco a più giocatori (dal vivo, a turni, asincrono) e il motore li studiano le ricerche «forme» e «motore». Qui, per ogni forma plausibile, dico dove giocano le persone, come entrano, che cosa viaggia in rete, di che cosa ci si fida e che cosa resta privato. Dove la scelta dipende dalla forma, lo dico.

---

## 0. In breve

1. **Il portale è fatto per una persona sola.** Una sola password HTTP Basic (`admin`), la stessa di Ezine e di Portal; `api.php` non sa chi lo usa; c'è una sola partita viva (`vivo.json`), un cronista per sito, un gioco per cartella `build/ul6` (§1).
2. **Dare la password di oggi a un amico gli apre anche Ezine e Portal.** Servono account per persona (§4, S1).
3. **Rete: solo la 443.** Ogni servizio nuovo ascolta su `127.0.0.1` e si raggiunge sotto un sottopercorso di Apache, anche il WebSocket, come fanno già Termoclino, CthulhuMUD e il terminale web (§3). La configurazione di Apache la installa l'utente con `sudo`.
4. **Dove giocano**: tre strade. Ognuno sul suo PC con la sua copia; tutti su Balthasar dal browser, ognuno nel suo contenitore; il desktop dell'utente condiviso (da escludere) (§2).
5. **Il nodo vero è la traduzione.** I file tradotti contengono testo di Origin: se gli amici giocano sul loro PC, la build italiana deve arrivare a loro. È una decisione dell'utente, non tecnica (S3).
6. **Fiducia fra amici**: niente anticheat, ma ogni cosa che arriva dal client si controlla lo stesso (forma, misure, coerenza), il server decide le cose scarse (gli oggetti unici) e tiene lo storico per tornare indietro (§5).
7. **Riservatezza**: tutto resta privato di serie. Si condivide solo un elenco chiuso di notizie, per scelta del giocatore. Ritratti sostitutivi e appunti mai. E va detto agli amici che l'amministratore del server vede tutto (§7).
8. **Riuso**: il «Core» di Atlantik (account, sessioni, CSRF, limiti, lucchetti, posta) è già in cinque giochi; il biglietto firmato e il contenitore chiuso di Termoclino sono il modello per il dal vivo (§6).
9. **Due cose trovate per strada**, fuori dalla F7 ma da sapere: i dati privati del portale (`cronaca.sqlite`, `appunti.sqlite`) **non hanno un backup**; il desktop dell'utente è esposto da `x11vnc` su `0.0.0.0:5900` (§1.5).

---

## 1. Il portale oggi

### 1.1 Le parti, e chi scrive dove

| Parte | Che cosa fa | Chi la scrive | Fonte |
|---|---|---|---|
| `W:` pubblicato in `/data/html/u6mappa/` | pagine PHP, `api.php`, dati generati, tessere | `pubblica.sh` (randolph) | `M:pubblica.sh:14`, `:24-26` |
| `privato/cronaca.sqlite` | diario, passi, traguardi, statistiche, tracce | il cronista (randolph) | `M:LEGGIMI.md:16`, `:30` |
| `privato/telemetria/`, `privato/conversazioni/` | coda degli eventi; un file per dialogo, **con i testi del gioco** | ScummVM e ponte; il cronista li assorbe e cancella | `gioca.sh:26-31`; `M:LEGGIMI.md:104-109`, `:125-127` |
| `privato/appunti/appunti.sqlite` | note, disegni, quaderno, spunte, richieste sulle partite, spoiler, condivisioni | **Apache** (www-data): l'unica cartella dove scrive | `W:api.php:28`; `M:LEGGIMI.md:16` |
| `privato/appunti/ritratti/`, `privato/ritratti/` | ritratti sostitutivi caricati (www-data) e il loro stato e storico (randolph) | `W:inc/api_ritratti.php:8-22`, `:55-56` |
| `privato/schermate/`, `privato/salvataggi/` | archivio delle schermate, copie dei salvataggi originale | cronista, ponte, `salvataggi.py` | `M:LEGGIMI.md:73-80` |
| `privato/diario_gioco.txt`, `canto_bivacco.txt` | testi che il cronista scrive e ScummVM legge nel gioco | il cronista | `M:studio/TELEMETRIA.md`, §9.1 e §10 |

Permessi, letti sul sito pubblicato oggi: `privato/` è `2750 randolph:www-data`, `privato/appunti/` è `2770` (`ls -la /data/html/u6mappa/privato`). `pubblica.sh` li rimette a ogni pubblicazione (`M:pubblica.sh:27-30`). I lanciatori girano con `umask 027`, così i file nuovi nascono 640: il sito li legge ma non li riscrive.

### 1.2 L'accesso

- **HTTP Basic** su tutto il sito: `AuthUserFile /data/html/ezine/.htpasswd`, `Require valid-user` (`W:.htaccess:11-14`). Solo HTTPS: `SSLRequireSSL` scatta prima della password (`W:.htaccess:5-9`).
- **Il file delle password ha un utente solo, `admin`** (letti solo i nomi: `cut -d: -f1`, una riga). Lo stesso file protegge anche **Ezine** e **Portal** (`/data/html/ezine/.htaccess`, `/data/html/portal/.htaccess`, `/data/html/u6mappa/.htaccess`: `grep -l`).
- **`api.php` non sa chi c'è dall'altra parte**: in `W:` non c'è nessun uso di `REMOTE_USER` né di `PHP_AUTH_USER` (`grep`, nessun risultato). Le scritture chiedono solo l'intestazione `X-Richiesta: u6mappa`, contro il CSRF (`W:api.php:20-23`, `:1978`).
- **L'unica pagina senza password** è `condivisa.php`: mostra una schermata con un gettone di 32 byte casuali, revocabile, e risponde 404 uguale a tutto il resto (`W:.htaccess:16-26`; `W:condivisa.php:3-14`).
- Altre difese: corpo delle richieste al più 1 MB (`W:.htaccess:28-30`), CSP che ammette solo il sito (`:41`), `privato/` e `inc/` negati (`M:LEGGIMI.md:341`).

### 1.3 Che cosa presuppone un giocatore solo

*Letto nei file; le conseguenze sono dedotte.*

1. **Una sola password, nessuna identità.** Tutti quelli che entrano sono `admin`: appunti, disegni, ritratti, spoiler e condivisioni sono di tutti. Il livello di spoiler è uno per sito (`M:LEGGIMI.md:72`).
2. **Una sola partita viva per sito.** `vivo.json` è un file solo (`W:api.php:30`); il cronista ne legge uno e tiene un lucchetto su `privato/cronista.lock`: un secondo cronista sullo stesso sito esce subito (`M:cronista.py:210-211`, `:4703-4707`).
3. **Un gioco per volta per cartella.** I ritratti personali riscrivono i `PORTRAIT.*` di quella build (`gioca.sh:53-56`). Due persone che giocano insieme su Balthasar hanno quindi bisogno di **due build** (e di due cartelle dei salvataggi di ScummVM, che di serie sono quelle dell'utente Unix).
4. **La partita la riconosce il nome dell'Avatar**, più il ritratto e le persone conosciute (`M:LEGGIMI.md:59-66`; `M:cronista.py`, intestazione). Due amici con lo stesso nome e lo stesso ritratto, all'inizio, il cronista non li distingue (lo dice lui, nell'intestazione: «due campagne con lo stesso nome e lo stesso ritratto conoscono le stesse persone e non si distinguono»).
5. **Il cronista si fida di ciò che scrivono i processi di randolph.** Non si fida solo di `privato/appunti/`, scritto da Apache: niente link simbolici, file regolari, solo tabelle vere (`M:LEGGIMI.md:345-346`; `M:cronista.py:482-488`, `O_NOFOLLOW`). Uno stato che arriva **da un altro PC** sarebbe una terza categoria, da trattare come quella di Apache.
6. Su Windows non funziona.
7. **Una campagna passa dall'originale a ScummVM, non indietro** (`M:LEGGIMI.md:359-368`). Una partita che gira di mano in mano deve restare in un motore solo.
8. **`pubblica.sh` cancella tutto ciò che non conosce** nella cartella di destinazione, tranne `privato/` (`rsync --delete`, `M:pubblica.sh:24-26`). Un portale per ogni giocatore non può stare in una sottocartella di `/data/html/u6mappa/`: deve essere una cartella sorella. Il sito sa già girare in un'altra cartella, perché ricava la radice da `SCRIPT_NAME` (`W:api.php:1363-1366`; `W:inc/comune.php:93-96`), e i lanciatori e il cronista prendono il sito da `U6_SITO` / `--sito` (`gioca.sh:18`; `M:cronista.py:4690`). Ma `/data/html/` è di root: ogni cartella nuova la crea l'utente con `sudo` (`M:LEGGIMI.md:337`).

### 1.4 Che cosa c'è già di buono per la F7

- La separazione dei poteri: Apache scrive in un posto solo, i processi del gioco in un altro, e chi gioca non si fida di Apache (§1.1). Va estesa, non cambiata.
- I segmenti rotti della coda vanno in `scartati/`, e la chiave unica impedisce di contare due volte (`M:LEGGIMI.md:106-109`): è già un'accettazione prudente dei dati.
- `condivisa.php` è un modello di pagina «fuori dalla password» ben fatta: gettone casuale, 404 uniforme, conferma esplicita se c'è un ritratto personale.
- `per_pergamena()` del cronista sa ridurre un testo qualsiasi a ciò che la pergamena del gioco stampa senza scambiarlo per comandi (`* < > \` @`…: `M:studio/TELEMETRIA.md`, §9.2). È il filtro giusto per mostrare nel gioco un testo scritto da un altro giocatore.
- L'impronta della partita segna già le partite «con aiuti» (trucchi veri, D6a: `M:cronista.py:143`, `:160`).

### 1.5 Due cose notate per strada (fuori dalla F7)

- **Nessun backup dei dati privati del portale.** Nel crontab dell'utente ci sono i backup di Atlantik, Stanza dei Bottoni, Tema e Cielo, Balthasar, blog, Ezine, ma niente per `/data/html/u6mappa/privato/` (`crontab -l`, letto). Oggi la cronaca ha zero partite (`M:studio/PROGETTO_F6.md:855`; il file pubblicato è del 24/09, `ls -la`), quindi non si perde niente; ma prima di un mondo condiviso il backup va fatto (S9).
- **Il desktop dell'utente è servito da `x11vnc`** con `-shared -forever`, password VNC, porta 5900 **su tutte le interfacce** (`ps`; `ss -ltn`: `0.0.0.0:5900`). Il VNC non cifra. Se il router inoltra la 5900 verso Internet non l'ho potuto vedere: **da controllare dall'utente**. Per la F7 vale una regola sola: quel VNC non si dà mai a un amico (§2.3).
- *Per la nota della memoria sull'HSTS*: oggi il vhost manda `Strict-Transport-Security "max-age=0"` (`SSL:205-214`, riga 212), dal 16/09/2026 (copia di prima in `/etc/apache2/config-archive/000-default-le-ssl.conf.pre-rimozione-hsts.20260916-012315:199`, dove era `max-age=31536000`). I browser che hanno visto il sito in quelle ore tengono la regola di un anno; gli altri no. La regola del sottopercorso resta comunque la scelta giusta (§3).

---

## 2. Dove giocano i giocatori

Tre strade, più una da escludere. Per ognuna: i file del gioco, la rete, l'accesso, la fiducia.

### 2.0 La copia di ciascuno

- **Il vincolo**: chi gioca ha la sua copia; i file del gioco non si distribuiscono; i `.po` e i testi Origin mai in un luogo pubblico.
- **Dove la si compra oggi** Che la versione GOG sia la stessa del pacchetto del progetto **non lo so**: la copia del progetto viene dal pacchetto «originale Games Loader» di GamesNostalgia (`/data/claude/ultima6/README.txt:3`). La build italiana scrive sopra i file originali e la ScummVM la riconosce dall'impronta di `u6it.txt` (`scummvm-it/engines/ultima/detection_tables.h:142-143`): se i file GOG differiscono, la build va provata su di loro. **Da provare** (P-S1).
- **Precedente** (letto): Ultima VI Online, il rifacimento multigiocatore dei fan che l'utente ha scaricato in `/home/randolph/Scaricati/u6/ultima-vi-online-main.zip`, carica grafica e suoni «da una copia dei file originali» e dice che per giocare serve la propria copia (`README.md:3-7` dell'archivio). Il suo server ascolta su una porta TCP sua (di serie la 22) su tutte le interfacce, e il client è solo per Windows (`README.md:225`, `:239-244`, `:254-256` dell'archivio). Una porta TCP grezza non passa da Apache: su Balthasar vorrebbe una porta aperta sul router e niente TLS. Lo dico perché se la ricerca «forme» lo proponesse come base, costa proprio sulla rete.

### 2.1 Ciascuno sul suo PC, con la sua copia e un sincronizzatore

**Com'è.** Ogni amico gioca a casa sua, nell'originale o nella nostra ScummVM. Un piccolo programma, il **sincronizzatore**, legge ciò che il gioco scrive (`vivo.json`, la coda, i salvataggi) e manda al server di Balthasar solo le notizie che servono al gioco comune; ne riporta le notizie degli altri.

- **File del gioco.** Restano sul PC dell'amico. Ma la mod italiana sì che deve arrivare: sono i file tradotti di `build/ul6` (dialoghi, libri, narrazione negli EXE), cioè testo di Origin tradotto. È la decisione S3. *Dedotto*: per l'originale basta la build; per ScummVM serve anche la nostra ScummVM compilata per Windows (oggi c'è solo il binario Linux, `scummvm-it/scummvm`): **M** a parte.
- (§1.3, punto 6). Il sincronizzatore può però leggere `SAVEGAME` a ogni salvataggio, come fa già `salvataggi.py` (`leggi_savegame`, `M:salvataggi.py:249`), che è Python puro: nell'originale le notizie arrivano ai salvataggi, come oggi l'inventario (`M:LEGGIMI.md:52-54`). **Da provare** su Windows (P-S3).
- **Rete.** Solo HTTPS verso Balthasar, dal PC verso il server; nessuna porta da aprire a casa dell'amico. Le notizie viaggiano a richieste brevi (ogni qualche secondo, o al salvataggio): niente WebSocket.
- **Accesso.** Un account per persona sul sito, e un **gettone per il dispositivo** che il sincronizzatore manda nell'intestazione `Authorization` (S5).
- **Fiducia.** Il server non vede il gioco: riceve ciò che il client dice. Fra amici conta poco, ma si controlla tutto lo stesso (§5).
- **Pro** (dedotto): ognuno gioca quando vuole, anche senza rete; suono e tempi dell'originale veri; il server non fa girare nessun gioco. **Contro**: la traduzione deve uscire da Balthasar; due motori e due sistemi operativi da sostenere; meno controllo.

### 2.2 Tutti su Balthasar, dal browser, ognuno nel suo contenitore

**Com'è.** Il gioco gira su Balthasar, in un contenitore Docker per giocatore con uno schermo finto, il gioco, un server VNC che ascolta solo dentro, e una pagina web che mostra lo schermo e manda tasti e mouse. Gli amici aprono una pagina del sito, dopo l'accesso.

- **File del gioco.** Non lasciano mai Balthasar: all'amico arrivano solo i pixel e il suono. La build italiana resta una sola. È la strada che rispetta di più il vincolo sui `.po` (*dedotto*). Il «ognuno la sua copia» resta una dichiarazione dell'amico (ha comprato GOG) o, più severo, la sua copia caricata e usata per la sua build (S3 c).
- **Rete.** Il VNC del contenitore ascolta su `127.0.0.1`; il browser lo raggiunge con `wss://` sotto un sottopercorso di Apache (§3). Nessuna porta nuova.
- **Il suono.** Il VNC non porta l'audio. Apache Guacamole lo porta con una seconda connessione a un server PulseAudio sulla stessa macchina (parametro `enable-audio`; letto nel riassunto della ricerca sul manuale, https://guacamole.apache.org/doc/gug/configuring-guacamole.html, consultata il 15/10/2026: la pagina intera non l'ho letta). Con noVNC il suono andrebbe portato a parte (*dedotto*). Per l'utente, appassionato della musica del gioco, non è un dettaglio: **da provare** (P-S2).
- **Risorse.** Balthasar ha 8 processori e 15 GB di memoria, circa 5 liberi oggi (`nproc`, `free -g`).
- **Accesso.** L'account del sito; per lo schermo, un biglietto firmato di breve durata (S5).
- **Fiducia.**
- **Pro** (dedotto): un solo posto da tenere in ordine; ponte, cronista e lucchetti come oggi; niente traduzione in giro. **Contro**: il gioco si gioca solo in rete, con un po' di ritardo; il suono va costruito; i contenitori e la pagina dello schermo da montare (**M**); scaricare le immagini Docker è un download che chiede il permesso dell'utente.

### 2.3 Da escludere: il desktop dell'utente

Dare a un amico il VNC del desktop di randolph (§1.5) vuol dire dargli **la sessione intera** dell'utente: file, terminale, browser con gli accessi salvati, tutto. Anche dietro un tunnel cifrato resta questo. Da non fare per nessuna forma di gioco.

### 2.4 E la forma del gioco?

*Dedotto.* La strada dipende dalla forma che si sceglie:

| Forma | Strada naturale | Perché |
|---|---|---|
| Asincrona (mondi separati con «eco» degli altri) | §2.1, ciascuno sul suo PC | si gioca quando si vuole; al server arrivano solo notizie |
| A turni (un mondo che passa di mano) | §2.1 o §2.2 | §2.1 se ognuno ha la build; §2.2 se la build non deve uscire |
| Dal vivo «al tavolo» (una partita, uno schermo, chi ha il comando) | §2.2 | è l'unica che non chiede nulla al motore |
| Dal vivo con un ospite e più client | §2.1 con un client vero | richiede la rete nel motore (ricerca «motore») |

---

## 3. Rete e TLS su Balthasar

*Letto nella configurazione di Apache (sola lettura) e nei giochi dell'utente.*

- **Il vhost**: `DocumentRoot /var/www/html` (`SSL:6`), che è un link simbolico a `/data/html/` (`ls -la /var/www/html`). Certificato di Let's Encrypt (`SSL:190`). In HTTP tutto è rimandato a HTTPS (`/etc/apache2/sites-enabled/000-default.conf:80`).
- **Moduli già attivi**: `proxy`, `proxy_http`, `proxy_wstunnel`, `headers`, `ssl` (`ls /etc/apache2/mods-enabled`).
- **I servizi già sotto un sottopercorso**: il terminale della BBS (`/bbs-ws` → `ws://127.0.0.1:8088/`, `SSL:90-91`), Dashy (`SSL:92-93`), CthulhuMUD (`/cthulhumud/ws` e `/cthulhumud/`, `/etc/apache2/conf-available/cthulhumud-proxy.conf`), il terminale web della landing page (`/balthasar-tty` → `ws://127.0.0.1:8137/`, `/etc/apache2/conf-enabled/balthasar-terminale.conf`), Termoclino (`/termoclino/ws` → `ws://127.0.0.1:8095/`, `/data/claude/Termoclino/deploy/apache-termoclino.conf:19-22`).
- **Perché il sottopercorso** (letto in `apache-termoclino.conf:5-8` e nella nota della memoria): l'HSTS vale per l'host su tutte le porte, quindi un servizio su una porta sua senza TLS si rompe nei browser che hanno memorizzato la regola; e una porta anomala è spesso bloccata dalle reti (`cthulhumud-proxy.conf`, intestazione). Oggi l'HSTS è a `max-age=0` (§1.5), ma la 443 resta l'unica porta sicura per tutti.
- **Una trappola già pagata**: i blocchi `<Directory>` vanno scritti con `/var/www/html/...`, non con `/data/html/...`, perché Apache li confronta col percorso non risolto (`apache-termoclino.conf:10-14`).
- **Come si installa**: un file in `/etc/apache2/conf-available/` abilitato con `a2enconf`, senza toccare i vhost condivisi (`apache-termoclino.conf:4-6`). Serve `sudo`: si consegna all'utente come comandi, con `apache2ctl configtest` prima del `reload`.

**Le regole proposte per la F7** (S4):

1. Nessuna porta nuova verso l'esterno. Ogni servizio ascolta su `127.0.0.1` (o nella rete dell'host del contenitore, legato a `127.0.0.1`, come `/data/claude/Termoclino/server/compose.yaml:5-8`, `:20`).
2. Tutto sotto un prefisso solo, per esempio `/u6f7/` (pagine e API) e `/u6f7/ws` (WebSocket), in un file `conf-available/u6f7.conf`.
3. Il portale privato dell'utente resta dov'è e com'è. L'area degli amici è un'altra cartella, con le sue regole.
4. I contenitori come Termoclino: `read_only`, `cap_drop: ALL`, `no-new-privileges`, log a rotazione, riavvio da Docker e non da systemd (`compose.yaml:10-11`, `:26-45`). Così niente `sudo` per tenerli vivi.

---

## 4. L'accesso: chi è chi

### 4.1 Le persone

| Opzione | Che cosa dà | Che cosa manca | Impegno |
|---|---|---|---|
| (a) **Account del sito** col Core di Atlantik: registrazione o invito, password Argon2id, sessioni, CSRF, limiti ai tentativi, posta per il recupero | identità vera per ogni pagina e ogni dato; si revoca un account; base per i gettoni dei client | un database (MariaDB, come gli altri giochi) e la posta (Brevo, già usata dagli altri) | M |
| (b) **Un `.htpasswd` nuovo** solo per l'area F7, un utente per amico; PHP legge `REMOTE_USER` | semplice; Apache fa tutto | niente uscita, niente recupero, niente limiti ai tentativi; per cambiare una password si edita il file a mano | S |
| (c) La password `admin` di oggi | niente lavoro | apre anche Ezine e Portal; nessuno è distinguibile | — |

Fatti sul Core (letti): password Argon2id (`/data/claude/Atlantik/src/Auth/Auth.php:128-131`); nessuno entra senza aver confermato l'indirizzo (`Auth.php:13-17`); le sessioni nate prima di un cambio di password non valgono più (`Auth.php:57-59`); cookie `httponly`, `samesite=Lax`, `secure` in HTTPS, nuovo identificativo ogni mezz'ora (`/data/claude/Atlantik/src/Core/Session.php:31-51`); limiti ai tentativi in `RateLimiter::hit` (`src/Core/RateLimiter.php:17`); «gettoni conservati solo come impronta» (`/data/claude/Atlantik/README.md:682`). Lo stesso Core è stato portato in Cento Gradini, Piazza Pulita e SubSpazio (`/data/claude/OrangeRoad/README.md:520-523`; `ls /data/claude/Subspazio/src/Core`) e in Termoclino (`/data/claude/Termoclino/docs/PROGETTO.md:642`).

*Dedotto*: per due o tre amici la (b) basta per entrare, ma appena c'è un client (il sincronizzatore, lo schermo) servono gettoni legati a una persona, cioè una tabella degli utenti: la (a). La registrazione **aperta a tutti** non serve: il gioco è fra persone note, e un'iscrizione solo su invito tiene lontani i curiosi e i robot (*dedotto*).

### 4.2 I programmi (sincronizzatore, schermo, client)

- **Gettone per dispositivo** (per il sincronizzatore): lo genera il sito nella pagina del giocatore, si vede una volta sola, sul server sta solo la sua impronta (SHA-256), si revoca da lì. Viaggia nell'intestazione `Authorization: Bearer`, **mai nell'indirizzo**, che finisce nei log di Apache. Ha un ambito stretto: mandare notizie della propria partita e leggere quelle degli altri, nient'altro (*proposta*).
- **Biglietto per una connessione dal vivo** (WebSocket, schermo): come Termoclino. PHP firma `{uid, nome, ruolo, exp, nonce}` con HMAC-SHA256; vale 60 secondi; si usa una volta sola; è il primo messaggio sul WebSocket, non l'indirizzo; dieci secondi per presentarlo (`/data/claude/Termoclino/docs/PROTOCOLLO.md:12-17`, codici di chiusura `:28-37`). Per Guacamole il biglietto entrerebbe nella sua autenticazione (Guacamole ne ha di proprie: **da provare** come agganciarla, P-S2).
- **Il segreto dell'HMAC e le credenziali del database** fuori dalla cartella servita, come fanno gli altri (`/data/claude/Atlantik/README.md:552-556`, `/etc/atlantik/config.php`; `/data/claude/PiazzaPulita/README.md:470-480`).

---

## 5. La fiducia: un client che manda stato falso

**Quanto conta fra amici** (*dedotto*). Il furto di punti in una classifica fra tre amici non è un dramma. Contano tre cose:
1. **Il mondo comune.** Se un client dice «ho preso la Sfera delle Lune», nel mondo condiviso gli altri non la trovano più. Un errore del client, anche senza malizia, rovina la serata degli altri.
2. **Il server.** Ciò che arriva da fuori è un attacco possibile anche se l'amico è onesto: il suo PC può essere compromesso, il gettone rubato.
3. **La fiducia stessa.** Se uno vede che l'altro ha «fatto» in un'ora quello che lui ha fatto in un mese, il gioco perde senso. Basta saperlo: il segno «con aiuti» c'è già (§1.4).

**Che cosa si controlla comunque** (proposta, per tutte le forme):

| Controllo | Esempio su Ultima VI | Da dove viene |
|---|---|---|
| Forma e misura | JSON valido, campi noti, al più N KB per richiesta, al più una richiesta ogni pochi secondi | `LimitRequestBody` (`W:.htaccess:30`); i freni di Termoclino, 20 messaggi al secondo e 16 KiB (`PROTOCOLLO.md:9`, `:26`) |
| Intervalli | coordinate dentro la mappa (1024×1024, livelli 0-5), karma e caratteristiche nei loro limiti, oggetti e PNG nei numeri che esistono | i dati del sito (`W:dati/`) |
| Coerenza nel tempo | il tempo di gioco non salta di anni; un traguardo resta; una sessione non dura più del tempo reale passato | la regola «tutto è monotono» del cronista (`M:LEGGIMI.md:57`) |
| Le cose scarse le decide il server | una runa, la Sfera, la nave: chi la chiede per primo la ottiene; il secondo riceve un no | le «file» di Piazza Pulita: si blocca la riga del giocatore, due giocatori in ordine di id (`/data/claude/PiazzaPulita/README.md:420-431`) |
| Testi | un messaggio scritto da un giocatore è testo semplice, con un tetto di lunghezza; nel sito si mostra come testo, nel gioco passa da `per_pergamena()` | §1.4 |
| File | un salvataggio caricato si controlla prima di usarlo: tutti i 64+5 blocchi e `OBJLIST` di almeno 0x1c73 byte, come fa la nostra ScummVM prima di toccare il mondo (`M:studio/PROGETTO_F6.md`, §3.10: `N:save/save_game.cpp:206-241`); un'immagine si riapre e si riscrive (come i ritratti, `W:inc/api_ritratti.php:10`, e le foto di Cento Gradini, `/data/claude/OrangeRoad/README.md:385-390`) | |
| Storico | ogni stato del mondo comune ha una versione; si torna indietro | proposta (§8) |

**Chi legge i file che arrivano da fuori.** Oggi i lettori dell'originale (`salvataggi.py`, il banco) girano come randolph su file di randolph. Un salvataggio mandato da un amico è un file non fidato: lo si legge **in un contenitore senza rete, in sola lettura, con limiti di tempo e memoria**, e randolph ne riceve solo il risultato (*proposta*). Lo stesso per i segmenti della coda, se il cronista di un amico gira sul server (§8, A).

**Che cosa non si fa**: anticheat, firme del client, offuscamento. Fra amici costano più di quanto valgono (*dedotto*). L'unico server davvero autoritativo è quello della forma dal vivo con un ospite (§8, C2), e lì viene da sé.

---

## 6. I giochi multigiocatore dell'utente su Balthasar

*Tutto in sola lettura. Cartelle di lavoro in `/data/claude/`, copie servite in `/data/html/`.*

| Gioco | Forma e tempo | Account e sessioni | Dati | Backup | Contenitori | Fonte |
|---|---|---|---|---|---|---|
| **Atlantik** (`Atlantik/`) | mondo condiviso che va avanti da solo; un minuto reale ogni mezz'ora di gioco; avanzamento pigro e deterministico | Core: e-mail confermata, Argon2id, CSRF nel router | MariaDB 11 | `deploy/backup.sh` ogni notte alle 4:17: `mysqldump` coerente e bundle Git, 14 giorni, credenziali da un file 0600; `deploy/02-prova-ripristino.sh` | no | `README.md:86-110`, `:324-368`, `:556-561`, `:674-683`; `deploy/backup.sh:1-24`; `crontab -l` |
| **Cento Gradini** (`OrangeRoad/`) | mondo per calcolo (meteo, abitanti come funzioni dell'istante) più un battito ogni minuto | Core | MariaDB | (non cercato a fondo) | MariaDB usa e getta per le prove | `README.md:499-523`, `:537`, `:600-606` |
| **Piazza Pulita** (`PiazzaPulita/`) | tempo reale e continuo, battito ogni minuto | Core, `user:create` per il primo | MariaDB, migrazioni | «Cosa salvare»: il database, i segreti fuori dall'albero, i file nati in esercizio | no | `README.md:62-67`, `:387-431`, `:432-500` |
| **SubSpazio** (`Subspazio/`) | budget di turni al giorno che si ricarica alle 3:00; tick ogni minuto | Core | MariaDB | `backup_my_subspazio.sh` (non letto) | no | `README.md:451-454`, `:646` |
| **Stanza dei Bottoni** (`StanzaDeiBottoni/`) | un tick è una settimana di gioco ogni due ore vere | — (non cercato) | MariaDB | `deploy/salvataggio.sh` ogni notte | no | `README.md:194`; `crontab -l` |
| **Termoclino** (`Termoclino/`) | dal vivo, duello uno contro uno, simulazione autoritativa sul server | Core; biglietto HMAC per il WebSocket | MariaDB; istantanee in un volume Docker | — | **sì**: server Node in Docker, `127.0.0.1:8095` | `README.md:13-21`; `server/compose.yaml`; `docs/PROTOCOLLO.md:7-35` |
| **CthulhuMUD** (`CthulhuMud/`) | MUD persistente su Evennia | di Evennia | — | — | — | `/etc/apache2/conf-available/cthulhumud-proxy.conf` |

**I battiti** girano dal crontab dell'utente, senza `sudo`, ogni minuto (Atlantik, Cento Gradini, Piazza Pulita, SubSpazio, Termoclino) o ogni due ore (Stanza dei Bottoni) (`crontab -l`). **Docker** gira senza `sudo`: oggi ci sono `termoclino-server`, `trm-prova-db` (MariaDB 11 su `127.0.0.1:33308`) e `pihole` (`docker ps`).

**Che cosa si può riusare per la F7** (*dedotto*, da copiare e adattare, mai da toccare lì):

1. **Il Core** per account, sessioni, CSRF, limiti, lucchetti (`GET_LOCK` di MariaDB, `src/Core/Lock.php:7-20`), posta. È stato portato quattro volte: la quinta è nota.
2. **Il biglietto e il contenitore di Termoclino** per tutto ciò che è dal vivo (§4.2, §3).
3. **Le «file» di Piazza Pulita** per gli oggetti unici e per ogni saldo che due processi possono toccare insieme.
4. **Il battito con `flock` e l'avanzamento pigro deterministico** di Atlantik e Cento Gradini, se il mondo deve muoversi anche quando nessuno gioca (§8, D).
5. **Il ritmo dei turni di SubSpazio** (un budget al giorno), se la forma è a turni.
6. **Il backup con la prova di ripristino** di Atlantik.
7. **Le lezioni già pagate**: `rsync -a` che rimette il gruppo sbagliato e i file nati in esercizio cancellati da `--delete` (`/data/claude/PiazzaPulita/README.md:455-468`; la stessa regola che `M:pubblica.sh:22-26` applica a `privato/`); i `<Directory>` col percorso del link simbolico (§3).
8. **Che cosa NON si riusa**: la scelta di Termoclino di servire la grafica originale ai giocatori registrati (`/data/claude/Termoclino/deploy/apache-termoclino.conf:47-52`; `docs/PROGETTO.md:1057`, D4). Per Ultima VI il vincolo è più stretto: i file del gioco non si distribuiscono.

---

## 7. Riservatezza: che cosa vede l'altro

**Il principio proposto**: tutto ciò che il portale tiene è privato di serie. Si condivide solo ciò che sta in un **elenco chiuso**, e solo se il giocatore l'ha scelto. L'altro giocatore non riceve mai testi di Origin dal server: riceve **numeri** (il PNG 41, il passo `silenzio_matt/musica`, l'oggetto 389, la casella x, y, z), e il suo client o il suo portale li scrive con i dati della sua copia (*proposta*; così il server non fa da canale per i testi del gioco).

| Dato | Dove sta oggi | Che cosa contiene | Proposta per la F7 |
|---|---|---|---|
| Posizione dal vivo (`vivo.json`) | `privato/` | dove sei, la compagnia, l'inventario, i 256 flag | **a scelta**: per gli altri, la città o la regione, non la casella; mai l'inventario |
| Tracce ogni 10 s, mappa di calore | `cronaca.sqlite` (`telemetria.py`) | ogni passo fatto | **privato**; al più gli aggregati (le città visitate) |
| Diario e cronaca | `cronaca.sqlite` | eventi, passi, traguardi, reazioni, canti | **elenco chiuso a scelta**: traguardi, imprese, morti e resurrezioni, reazioni sentite; i tipi decisi una volta, non riga per riga |
| Statistiche e record | `cronaca.sqlite` | tempi, uccisioni, oro, carriera | **a scelta** (una classifica fra amici è un'opzione, non un dovere); le partite «con aiuti» sempre segnate |
| Conversazioni | `privato/conversazioni/`, poi la cronaca | **testi del gioco** e parole chieste | **privato per regola** (testo di Origin) |
| Appunti, quaderno, disegni | `appunti.sqlite` | scritti del giocatore | **privato per regola**; una pagina si condivide solo con un gesto esplicito, come una schermata |
| Schermate | `privato/schermate/` | ciò che si vedeva, anche ritratti personali | come oggi: si condivide una per una (`condivisa.php`), con la conferma se c'era un ritratto personale (`W:condivisa.php:12-14`) |
| **Ritratti sostitutivi** | `privato/appunti/ritratti/`, `privato/ritratti/` | immagini personali dell'utente (sensibili) | **mai fuori dal suo spazio**. Nella forma «al tavolo» lo schermo lo vedono tutti: quelle sere si gioca con una build senza ritratti personali |
| Salvataggi | `privato/salvataggi/`, `build/ul6/SAVEGAME` | la partita intera | privati; nella forma a turni il **mondo comune** passa di mano, la parte del giocatore no (che cosa è mondo e che cosa è giocatore: ricerca «stato») |
| Livello di spoiler | `appunti.sqlite` | la scelta del giocatore | per persona: con più giocatori le notizie degli altri vanno filtrate col livello di **chi legge** (una notizia può svelare un passo della trama) |

**Due regole in più** (*proposta*):
- **L'amministratore vede tutto.** Chi tiene il server (l'utente, e chi lavora sul server con lui) può leggere database e file. Va scritto in chiaro nella pagina d'ingresso degli amici, in due righe.
- **Le notizie sono del giocatore.** Chi lascia il gioco può chiedere che le sue notizie spariscano dal mondo comune; resta solo ciò che il mondo ha cambiato (un PNG ucciso resta ucciso), senza il suo nome se lo chiede.

---

## 8. L'architettura minima sicura, forma per forma

*Proposte. Ognuna usa le regole del §3 (solo 443, `127.0.0.1`, sottopercorso), gli account del §4 e i controlli del §5.*

### A. Asincrona: ciascuno la sua Britannia, con l'eco degli altri

```
PC dell'amico                                   Balthasar
gioco (originale o ScummVM-it, la sua copia)          Apache 443 ─ /u6f7/api ─ PHP (Core) ─ base del mondo comune
  └ vivo.json, coda, SAVEGAME                   (account, gettoni, notizie, oggetti scarsi, storico)
sincronizzatore ── HTTPS, Bearer ────────────▶  validazione §5, limiti, file non fidati in un contenitore
  ◀── notizie degli altri (numeri) ───────────  pagina «Voci di Britannia» per persona, col suo spoiler
  └ scrive l'eco per il gioco (filtrata)
```

- **Il portale personale**: l'utente tiene il suo com'è. Per gli amici, due possibilità (S10): nessun portale personale (solo le pagine comuni), oppure un portale per ciascuno su Balthasar, nutrito dal sincronizzatore. Nel secondo caso il cronista dell'amico gira sul server su dati che arrivano da fuori: va trattato come `privato/appunti/` (§1.3, punto 5) e chiuso in un contenitore.
- **L'eco nel gioco**: in ScummVM un file accanto al diario (`diario_gioco.txt` è già un canale letto col tasto J), passato da `per_pergamena()`; nell'originale solo fra una sessione e l'altra, a gioco chiuso, dal lanciatore, con una copia di sicurezza prima.
- **Rete**: niente WebSocket; richieste brevi.
- **Impegno** (*stima*): server **M**, sincronizzatore **M**, eco nel gioco **S** in ScummVM.

### B. A turni: la staffetta del mondo

- Il server tiene il **mondo comune in versioni**. Un giocatore lo «prende» (un lucchetto con scadenza, per esempio 48 ore), gioca il suo turno, lo «riconsegna». Alla riconsegna: controllo dei file (§5), confronto con la versione di prima («che cosa è cambiato mentre giocava Marco»), nuova versione. Si torna indietro di una versione se qualcosa è andato storto.
- **Un motore solo** per tutta la staffetta, perché un salvataggio passa dall'originale a ScummVM ma non indietro (`M:LEGGIMI.md:359-368`). E **la stessa versione del gioco** per tutti (P-S1).
- **Dove**: sul PC di ciascuno (§2.1) se la build può uscire; altrimenti su Balthasar (§2.2), dove il turno si gioca dal browser e il lucchetto è già quello di `build/ul6`.
- **Il ritmo** può venire da SubSpazio (un turno al giorno) o essere libero.
- **Impegno** (*stima*): server **M**; il confronto fra due mondi dipende dalla ricerca «stato».

### C. Dal vivo

**C1 «Al tavolo»: una partita, uno schermo, il comando che passa di mano.** Come una sera davanti al 486 con gli amici.
- Guacamole (o noVNC più l'audio a parte) sotto `/u6f7/tavolo/`; il biglietto del §4.2 per entrare. Uno solo ha la tastiera; gli altri guardano e la chiedono.
- In combattimento Ultima VI fa già comandare ogni membro della compagnia uno per uno (*dalle regole del gioco, da verificare nel Manuale del sito con la ricerca «fedeltà»*): il comando può passare a chi «guida» quel compagno.
- Il gioco non cambia; ponte, cronista e portale restano quelli di oggi, con **una** partita: è la partita della compagnia, non di ciascuno. La persistenza è la campagna che continua di sera in sera.
- Quelle sere la build è senza ritratti personali (§7).
- **Impegno** (*stima*): **M** (contenitore, Guacamole, la pagina, il passaggio del comando); la prova del suono e del ritardo prima di tutto (P-S2).

**C2 Un ospite autoritativo e più client.** Ognuno guida un membro della compagnia o un suo personaggio, dal suo schermo.
- L'ospite gira sul server, in un contenitore come Termoclino; i client si collegano con `wss://` sotto `/u6f7/ws`, con il biglietto; mandano solo intenzioni (tasti, ordini), mai lo stato; messaggi piccoli e frenati.
- Il server è la verità: la fiducia del §5 viene da sé.
- **Impegno**: **L**, quasi tutto nel motore (ricerca «motore»).

### D. Il mondo che va avanti da solo

Se la forma scelta vuole Britannia viva anche quando nessuno gioca (le agende, le botteghe, le lune), il modello è quello di Atlantik e Cento Gradini: un battito dal crontab dell'utente con `flock`, l'avanzamento pigro e deterministico quando qualcuno guarda, MariaDB, il backup con la prova di ripristino (§6). Sicurezza come A o B. **Impegno**: **L**, quasi tutto nel modello del mondo (ricerche «motore» e «stato»).

### Per tutte

- **Backup** notturno dal primo giorno: il mondo comune, gli account, e i dati privati di oggi (`cronaca.sqlite`, `appunti.sqlite` con l'API di backup di SQLite, che fa una copia coerente anche con il cronista acceso; *dedotto*), 14 giorni come Atlantik, e una prova di ripristino su una cartella di prova.
- **Niente servizi accesi per caso**: ogni processo ha un padrone (Docker con `restart: unless-stopped`, o il crontab), un log a rotazione e un modo scritto per fermarlo.
- **Che cosa tocca `/etc` o systemd** (il file di Apache, una cartella in `/data/html/`, il database se non sta in Docker): comandi consegnati all'utente.

---

## 9. Prove da fare prima di decidere

| Prova | Che cosa dice | Come, senza toccare nulla di vero | Impegno |
|---|---|---|---|
| **P-S1** la copia di un amico | se la build italiana si applica a una copia GOG | confrontare le impronte dei file di una copia GOG con `ul6/`; poi `u6it.py build` su una copia in scratch | S (serve una copia GOG) |

---

## Decisioni proposte

*Numerate S1… per questa ricerca; il progetto le rinumera. La consigliata è sempre la prima.*

**S1. Come entrano gli amici.**
- **(a) Consigliata: account personali in un'area nuova del sito, col Core di Atlantik, su invito.** Perché: la password di oggi apre anche Ezine e Portal (§1.2); i gettoni dei client e la riservatezza per persona chiedono una tabella degli utenti (§4); il Core è provato in cinque giochi. Il portale privato dell'utente resta dietro la sua HTTP Basic. **M**.
- (b) Un `.htpasswd` nuovo solo per l'area F7, un utente per amico, e `REMOTE_USER` in PHP. Basta per entrare, non per i client. **S**.
- (c) La password `admin` di oggi. Sconsigliata: apre tre siti e nessuno è distinguibile.

**S2. Dove giocano.**
- **(a) Consigliata: dipende dalla forma, con questa regola.** Forma asincrona o a turni: ciascuno sul suo PC con la sua copia e il sincronizzatore (§2.1). Forma dal vivo «al tavolo»: tutti su Balthasar dal browser, in un contenitore (§2.2). Perché: ognuna delle due strade è quella che costa meno per la sua forma (§2.4). **M** ciascuna.
- (b) Sempre su Balthasar dal browser. Perché sì: la traduzione non esce mai (S3 non serve). Perché no: si gioca solo in rete, il suono va costruito, Balthasar fa girare tutti i giochi. **M**.
- (c) Sempre sul PC di ciascuno. Perché no: la forma «al tavolo» non ci sta, e serve sempre la build fuori. **M-L**.
- (d) Il desktop dell'utente via VNC. **Da escludere** (§2.3).

**S3. La traduzione per gli amici che giocano sul loro PC.** *Non è una domanda tecnica: è una scelta dell'utente sul suo vincolo. Non ho valutato gli aspetti di diritto.*
- **(a) Consigliata: un «kit» privato, solo per persone note che hanno la loro copia.** Si scarica solo dall'area con l'account; contiene **differenze** rispetto ai file originali (inutili senza la copia), non file interi; prima di applicarsi controlla le impronte dei file dell'amico. Mai in un repository né in una pagina pubblica. Perché: tiene il vincolo «i file del gioco non si distribuiscono» e rende possibile la forma asincrona. **M** (più la ScummVM per Windows, **M**, se l'amico non gioca nell'originale).
- (b) Niente kit: gli amici giocano solo da Balthasar (S2 b). Il vincolo resta intatto, ma l'asincrono diventa «dal browser».
- (c) Gli amici giocano in inglese, con la loro copia e senza la mod. Sconsigliata: perdono la traduzione e tutte le correzioni della F3-F6, e i due mondi non sono più lo stesso gioco.
- (d) Più severa della (a): il server costruisce la build di ogni amico dalla sua copia, caricata da lui, e la usa solo nel suo contenitore. Prova vera del possesso, ma i file originali dell'amico arrivano sul server. **M**.

**S4. La rete.**
- **(a) Consigliata: solo la 443; ogni servizio su `127.0.0.1` sotto `/u6f7/…`, WebSocket compreso, in un `conf-available/u6f7.conf` che l'utente installa con `a2enconf`.** Perché: è la regola già usata da Termoclino, CthulhuMUD, BBS e terminale (§3); niente porte sul router, TLS già fatto. **S**.
- (b) Una porta propria con un suo TLS. Sconsigliata: HSTS memorizzato, reti che la bloccano, un certificato in più.

**S5. Come si riconoscono i programmi.**
- **(a) Consigliata: gettone per dispositivo per il sincronizzatore (impronta sul server, revocabile, nell'intestazione); biglietto HMAC di 60 secondi, monouso, come primo messaggio, per il dal vivo.** Perché: è il modello di Atlantik e Termoclino (§4.2); un gettone rubato si revoca senza toccare la password. **S**.
- (b) La password dell'account dentro il client. Sconsigliata: resta scritta sul PC e non si revoca da sola.

**S6. Quanta fiducia nei client.**
- **(a) Consigliata: «amici, ma si controlla».** Ogni dato in ingresso si controlla (forma, misure, intervalli, coerenza nel tempo); le cose scarse le decide il server; il mondo comune ha versioni per tornare indietro; i file che arrivano si leggono in un contenitore chiuso; le partite con trucchi restano segnate (§5). Niente anticheat. **S-M**, dentro il lavoro del server.
- (b) Server autoritativo su tutto. Solo con la forma C2; **L**.
- (c) Fiducia piena. Sconsigliata: un client guasto rovina il mondo degli altri, e il server resta esposto.

**S7. Che cosa vede l'altro.**
- **(a) Consigliata: privato di serie; un elenco chiuso di notizie condivise per scelta del giocatore; ritratti sostitutivi, appunti e conversazioni mai; al server solo numeri, mai testi di Origin; lo spoiler di chi legge filtra le notizie degli altri; scritto in chiaro che l'amministratore vede tutto** (§7). **S** come regola, poi dentro ogni pagina.
- (b) Tutto visibile fra gli amici. Sconsigliata: i ritratti dell'utente sono sensibili, gli appunti sono scritti personali, e le notizie senza filtro svelano la trama.

**S8. Dove vive il mondo comune.**
- **(a) Consigliata: MariaDB, in una base nuova accanto agli altri giochi, col Core.** I portali personali restano su SQLite com'è oggi. Perché: il Core usa MariaDB (lucchetti `GET_LOCK`, limiti ai tentativi con `FOR UPDATE`), e le file di Piazza Pulita servono proprio dove più processi toccano la stessa riga. Creare la base chiede `sudo` (o un MariaDB in Docker, come `trm-prova-db`). **S** in più.
- (b) SQLite anche per il mondo comune. Basta per pochi giocatori e una scrittura alla volta, ma il Core andrebbe adattato. **S-M**.

**S9. Il backup.**
- **(a) Consigliata: subito, prima ancora della F7, un backup notturno dei dati privati di oggi (`cronaca.sqlite`, `appunti.sqlite`, ritratti, schermate, salvataggi archiviati), con la copia coerente di SQLite e 14 giorni; poi lo stesso per il mondo comune, con la prova di ripristino come Atlantik.** Perché: oggi non c'è nessun backup (§1.5), e un mondo condiviso perso è la serata di tutti. **S**.
- (b) Il backup solo con la F7.

**S10. Il portale personale degli amici.**
- **(a) Consigliata: all'inizio niente portale personale per gli amici, solo le pagine comuni («Voci di Britannia», classifica a scelta, mappa delle presenze per città).** Perché: un portale per ciascuno vuol dire un cronista per ciascuno sul server, che legge dati non fidati, e una cartella in `/data/html/` per ciascuno, creata con `sudo` (§1.3, punto 8). Si aggiunge dopo, se gli amici lo chiedono. **S** (dentro l'area comune).
- (b) Un portale per ciascuno, cartella sorella, cronista in un contenitore. **M** per il primo, **S** per gli altri.
- (c) Un portale unico per tutti, con il proprietario in ogni tabella. Sconsigliata ora: vuol dire riscrivere `api.php` (quasi 4000 righe) e il cronista. **L**.

**S11. La forma «al tavolo» come primo passo giocabile.**
- **(a) Consigliata: se la forma scelta (D1 del progetto) comprende il dal vivo, cominciare dalla C1: una partita della compagnia, sullo schermo di tutti, dal browser.** Perché: non tocca il motore, è fedele all'originale, si prova in poche sessioni, e lascia intatta la campagna di oggi. Prima la prova P-S2 (suono e ritardo). **M**.
- (b) Saltare la C1 e andare dritti a un client vero (C2). **L**, e niente di giocabile per molto tempo.

FINE
