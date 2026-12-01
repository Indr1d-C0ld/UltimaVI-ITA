# F7, ricerca «Che cosa abbiamo già»: il riuso di F4-F6

*15 ottobre 2026 · ricerca per il progetto della F7 («il multigiocatore persistente», approvato in `mappa/studio/PROGETTO_F5.md:1176`, mai progettato). Solo lettura: nessun file del progetto è stato toccato fuori da questo.*

**Che cosa c'è qui.** Per ogni pezzo costruito nelle fasi F4-F6: che cos'è, dove presuppone un giocatore solo (con le righe del codice), che cosa servirebbe per due o più giocatori, se la F7 lo **riusa**, lo **cambia** o lo deve **rompere**, e quanto costa. In fondo gli aperti della F6 che la F7 eredita e le decisioni proposte.

**Come leggere le fonti.** `N:` = `scummvm-it/engines/ultima/nuvie/`; `W:` = `mappa/web/`; `L:` = gli script Lua di `ultima.dat`. I numeri di riga li ho letti oggi nei file. Dove scrivo *(deduzione)* è un mio ragionamento, non una cosa letta o provata. Nessuna fonte web: tutto viene dal progetto.

**Impegno.** S = una sessione di lavoro; M = da due a quattro; L = un lavoro lungo.

---

## 0. In breve

1. **Oggi tutto è «uno».** Un sito ha una cartella `privato/` con un solo `vivo.json`, una sola `cronaca.sqlite`, un solo cronista (lucchetto `privato/cronista.lock`, `mappa/cronista.py:4704-4712`), e una cartella di gioco con un solo `SAVEGAME` e un lucchetto che ammette un gioco per volta.
2. **Il portale non sa chi entra.** La password è quella condivisa delle aree private di Balthasar (`W:.htaccess:1`, `:11-14`, `AuthUserFile /data/html/ezine/.htpasswd`). `api.php` non legge mai il nome dell'utente: nessuna occorrenza di `REMOTE_USER` o `PHP_AUTH_USER` in `W:`.
3. **La partita è riconosciuta dal nome dell'Avatar** (l'attore 1), dal ritratto e dalle persone conosciute (`cronista.py:15-30`; `scegli_partita()`, `:1240-1291`). Non c'è nessuna colonna «giocatore»: la tabella `partite` ha `avatar`, `motore`, `impronta` (`cronista.py:448-449`).
4. **La «carriera» è la somma di tutte le partite della cronaca** (`Cronista.carriera()`, `cronista.py:2415-2435`; traguardi di carriera con `partita = 0`, `:81`). Con due persone nella stessa cronaca la carriera le mescolerebbe.
5. **Quasi tutto però è già parametrico per cartella**: `--sito` / `U6_SITO` (`cronista.py:4690`, `gioca.sh:18`), `U6_LIVE_STATE` (`N:misc/live_state.cpp:87-93`), `U6_TELEMETRIA` (`N:misc/telemetry.cpp:617-618`), `U6_PREFERENZE` (`N:misc/comforts.cpp:279-281`), `U6_DIARIO` (`N:misc/journal.cpp:69-90`). Quindi «uno spazio per giocatore» costa poco; «una cronaca per tutti» costa molto.
6. **I dati del mondo sono riusabili così come sono**: `botteghe.json`, `reazioni.json`, `album.json`, `catalogo.json`, `indizi.json`, `bestiario.json`. Contengono testi di Origin: restano privati (`PROGETTO_F6.md:133`, regola 15).
7. **Lo stato «di chi» è preparato solo per la F6.** Nel catalogo 25 passi su 184 hanno `stato_di` (20 «giocatore», 5 «mondo»); **159 passi originali non lo hanno** (conteggio fatto oggi su `W:dati/catalogo.json`). Le 33 reazioni sono tutte «giocatore». Sito e cronista il campo lo ignorano (`PROGETTO_F6.md:182`).
8. **Il registro degli eventi conosce una sola compagnia.** L'Avatar è l'attore 1 (`TELEMETRIA.md:67`), `compagnia`/`compagno` dicono «della compagnia» (`TELEMETRIA.md:98-99`), la testata porta solo il nome dell'Avatar. Per un mondo con più compagnie insieme va rotto.
9. **Esportiamo, ma non importiamo.** C'è `api.php?azione=esporta` (`W:api.php:3187`) e la copia di sicurezza del Quaderno (`W:assets/quaderno.js:488`); non c'è nessuna importazione. Oggi la cronaca del sito pubblicato ha zero partite (`PROGETTO_F6.md:1688`, §5.1), quindi non c'è nulla da portare dentro.
10. **L'interprete dei listati sa eseguire i dialoghi senza il gioco e conservare il mondo fra due conversazioni** (`--salva-mondo`, `--mondo FILE`, `tools/u6interp.py:21-22`). È l'unico pezzo che potrebbe far parlare i PNG lato server. Va provato, non promesso (`PROGETTO_F6.md:1706`).
11. **La partita passa dall'originale a ScummVM, non indietro** (`mappa/LEGGIMI.md`, «Limiti noti»; `PROGETTO_F6.md:1703`). La F6.8 dà per scontato che la F7 usi ScummVM: è la prima decisione del progetto, non un fatto.

---

## 1. Tre letture del multigiocatore, usate qui solo come lente

Chi siano i giocatori, quanti, dove e come giochino **non è deciso**: lo dirà la ricerca sulle forme di gioco e poi l'utente. Per dire che cosa serve a ogni pezzo uso tre letture, senza sceglierne una.

- **A, «Britannie parallele».** Ognuno gioca la sua partita di Ultima VI, nel motore che vuole. Il portale li mette in comune: diari, schermate, confronti, una bacheca. Il mondo non è condiviso.
- **B, «Una Britannia, in differita».** C'è uno stato del mondo comune e persistente. I giocatori lo toccano a turno o in tempi diversi; ciò che uno fa resta per gli altri.
- **C, «Insieme dal vivo».** Più giocatori nello stesso mondo nello stesso momento, ognuno con il suo Avatar o con un compagno.

Per A basta lavorare su portale e cronista. Per B e C serve anche il motore (o un motore nuovo): lo studia la ricerca «motore».

---

## 2. Il filo comune: i «singolari» di oggi

| Singolare | Dove sta | Che cosa vuol dire |
|---|---|---|
| una password, senza nome | `W:.htaccess:1`, `:11-14` | il sito non distingue le persone |
| una cartella `privato/` per sito | `W:api.php:27-30` (`DIR_PRIVATA`, `DB_APPUNTI`, `DB_CRONACA`, `STATO_VIVO`) | un sito = un giocatore |
| un `vivo.json` | `W:api.php:30`; `cronista.py:930` | una posizione dal vivo, una compagnia |
| un cronista per sito | `cronista.py:210-211`, `:4704-4712` | un secondo cronista sullo stesso sito esce subito |
| un `SAVEGAME` originale per cartella | `tools/README.md:33`; slot 1 «Salvataggio Originale», `mappa/registro.py:472` | un mondo originale per copia del gioco |
| una partita corrente | `self.partita`, `cronista.py:979`; `cambia_partita()`, `:1394-1404` | il cronista segue un Avatar alla volta |
| un livello di spoiler | `W:api.php:174`, `:3291-3310` (chiave `spoiler` unica) | tutti vedono lo stesso livello |
| appunti e disegni senza autore | `W:api.php:149-162` | nessuna colonna «di chi» |

**La buona notizia.** I programmi non hanno percorsi fissi oltre al valore di serie: cronista, ponte, archivio, ritratti e salvataggi prendono `--sito`; il motore prende le variabili d'ambiente. (`:48`) e la sua coda (`:103`), e usa la sua copia del gioco (`:34`). Due giocatori «paralleli» sono, nella sostanza, due campagne così *(deduzione dal codice letto)*.

---

## 3. L'inventario, voce per voce

### 3.1 Identità della partita e impronta (F5.0; `PROGETTO_F5.md` §2.7, `:276-280`)

**Che cos'è.** Una partita ha un'impronta: nome, motori e ritratti visti, attributi e data del primo stato, origine (`cronista.py:15-17`). Uno stato va alla partita viva con lo stesso nome, un ritratto compatibile e quasi le stesse persone conosciute (`:17-28`; `cerca_partita()`, `:1327-1362`). Il sito offre «nuova», «unisci», «dividi», scritte in `appunti.sqlite` e applicate dal cronista (`:56-61`; `W:api.php:170-172`).

**Che cosa presuppone un giocatore solo.**
- La chiave è il **nome dell'Avatar**: `nome_avatar()` prende l'attore 1 (`cronista.py:721-726`); le candidate si cercano `WHERE avatar=?` (`:1333-1334`). Due persone che chiamano l'Avatar allo stesso modo (anche solo «Avatar», il nome di serie) cadono nelle stesse candidate.
- Il limite è dichiarato: all'inizio del gioco due campagne con lo stesso nome e lo stesso ritratto non si distinguono (`cronista.py:52-55`).
- `unisci` e `dividi` sono comandi di chi possiede tutte le partite: chiunque entri nel sito può unire le partite di un altro (`W:api.php:2193` e seguenti) *(deduzione: non c'è un controllo sul proprietario perché non c'è un proprietario)*.

**Per due o più giocatori.**
- A: l'impronta resta com'è, ma **dentro lo spazio di un giocatore**. Con una cronaca per giocatore non cambia una riga. Con una cronaca comune serve una colonna `giocatore` in `partite` e in ogni ricerca delle candidate.
- B, C: oltre alla partita del giocatore serve un'identità del **mondo** condiviso, che oggi non esiste: il «mondo» del registro è solo sessione e ramo di un motore (`registro.mondo()`, `mappa/registro.py:305`).

**Verdetto.** Riusa (A, con uno spazio per giocatore). Cambia (cronaca comune: M). Per B/C va aggiunto un livello sopra, «il mondo» (M).

### 3.2 Carriera e traguardi di carriera

**Che cos'è.** Tre ambiti: sessione, partita, carriera (`PROGETTO_F5.md:274`). I traguardi di carriera stanno con `partita = 0` (`cronista.py:80-81`). `carriera()` legge tutte le altre partite vive (`:2415-2435`); `stat_carriera()` somma o prende il massimo (`:2447-2451`). Il sito somma le carriere con `STAT_SOMMA_CARRIERA` (`W:api.php:53-60`) e con `ambito()` per la partita 0 (`W:api.php:326-334`).

**Che cosa presuppone un giocatore solo.** «Carriera» = tutte le partite della cronaca (`SELECT id FROM partite WHERE unita_in IS NULL`, `cronista.py:2423`). La chiave `partita = 0` è unica: c'è una carriera sola per sito.

**Per due o più giocatori.** Una carriera per persona. Con una cronaca per giocatore resta tutto uguale. In una cronaca comune `partita = 0` andrebbe sostituita da «carriera del giocatore G», in cronista, `telemetria.py` e `api.php`. Una «carriera di Britannia» (tutti insieme) sarebbe una cosa nuova, da decidere (D-R4).

**Verdetto.** Riusa (uno spazio per giocatore); cambia (cronaca comune, M).

### 3.3 Rami e caricamenti (`mappa/registro.py`)

**Che cos'è.** Ogni caricamento apre un ramo; ciò che non sta sulla storia giocata è «abbandonato»; due letture, «la storia» e «tutto il vissuto» (D2a; `registro.py:63-80`; `LEGGIMI.md:116-118`). Il padre di un ramo è il salvataggio caricato, con la regola del motore (`legge_salvataggio()`, `registro.py:475-485`; `SLOT_DOS = 1`, `:472`).

**Che cosa presuppone un giocatore solo.**
- Un ramo va alla partita **corrente** del cronista, o alla regola del solo nome (`registro.py:34-50`; `per_nome()`, `:1066-1084`, che confronta `normale(av) == avatar`).
- L'albero è **di una partita**, con una sola punta (`self.punta`, `registro.py:626`): un solo filo di storia viva per volta.
- Caricare è un diritto del giocatore: torna indietro **il suo** mondo.

**Per due o più giocatori.**
- A: identico, per giocatore.
- B, C: in un mondo condiviso un giocatore **non può** ricaricare senza riportare indietro anche gli altri. Il caricamento come lo conosciamo va rotto o ristretto (per esempio: solo l'amministratore ripristina il mondo, come un backup) *(deduzione)*. «Tutto il vissuto» invece resta utile: le ore giocate restano vere anche se il mondo torna indietro.

**Verdetto.** Riusa in A. In B/C **rompe**: il concetto di ramo vale per il mondo, non per il giocatore; da riprogettare (M-L, dipende dalla forma).

### 3.4 Il cronista: ciclo, lucchetto, fiducia nei file

**Che cos'è.** Legge `vivo.json` ogni secondo, lo confronta col precedente (`confronta()`, `cronista.py:2668`), assorbe coda, conversazioni e schermate, valuta catalogo e traguardi, scrive la cronaca (`:3-13`). Gira come chi gioca, con `umask 027` (`:4702`), e **non si fida** di `privato/appunti/` (`:204-208`; copie in memoria, schema controllato, `apri_appunti()`, `:478-500`).

**Che cosa presuppone un giocatore solo.**
- Un'istanza per sito (`:4704-4712`) e una partita corrente (`:979`).
- `vivo.json` è **fidato** perché lo scrive un processo locale dello stesso utente. La fiducia sta nel fatto che il file è locale.
- Lo stato che c'è all'avvio si ignora finché il gioco non ne scrive uno nuovo (`:985-991`): il cronista nasce e muore con una sessione di gioco.

**Per due o più giocatori.**
- A, giocatori sulla stessa macchina (Balthasar): un cronista per spazio, come la campagna. Niente da cambiare.
- A, B, C con giocatori **su altre macchine**: il loro `vivo.json` e la loro coda nascono sul loro computer. Per arrivare al portale vanno caricati in rete, e allora diventano **dati non fidati**, come oggi gli appunti di Apache. Il cronista andrebbe trattato come oggi tratta `appunti.sqlite`: misure massime, schema controllato, nessun collegamento simbolico. È un ingresso nuovo per il server *(deduzione; il dettaglio spetta alla ricerca «server e sicurezza»)*. Oppure il cronista gira sulla macchina del giocatore e manda solo ciò che il giocatore pubblica.

**Verdetto.** Riusa così com'è per spazio. Cambia se i dati arrivano dalla rete (M: un caricatore che valida e deposita nella coda di uno spazio; il cronista resta uguale).

### 3.5 Telemetria ed eventi (F5.5; `TELEMETRIA.md`; `N:misc/telemetry.cpp`; `registro.py`)

**Che cos'è.** Il motore scrive eventi discreti in segmenti `SEG-<sessione>-<n>.jsonl` nella coda `U6_TELEMETRIA` (`TELEMETRIA.md:15-49`). Una testata per segmento, una riga per evento, solo numeri (`TELEMETRIA.md:51-104`). Il cronista li assorbe con chiave unica `(s, n)` (`registro.py:198-202`).

**Che cosa presuppone un giocatore solo.**
- Una coda per processo, letta da una variabile all'avvio (`N:misc/telemetry.cpp:70`, `:617-618`).
- La testata ha **solo il nome dell'Avatar** (`avatar_name()`, `N:misc/telemetry.cpp:233-236`, che usa `get_avatar()`; `TELEMETRIA.md:67`), niente giocatore.
- Negli eventi l'Avatar è l'attore 1 e `410` è il suo oggetto (`TELEMETRIA.md:57`, `:117`); `compagnia` e `compagno` valgono 1 per «la» compagnia, e in nave l'attore 0 (`TELEMETRIA.md:98-99`). `x, y, z` sono del personaggio comandato (`TELEMETRIA.md:85`).
- Il cronista legge **solo** `$SITO/privato/telemetria/` (`TELEMETRIA.md:24`).

**Per due o più giocatori.**
- A: identico, una coda per spazio. Si può aggiungere alla testata un campo `giocatore` (S), utile se i segmenti arrivano dalla rete.
- B: gli eventi di chi tocca il mondo comune servirebbero anche al mondo (chi ha ucciso il drago, chi ha preso la runa). Il formato regge: basta il campo `giocatore` in testata.
- C: con più Avatar nello stesso motore «attore 1 = Avatar» e «la compagnia» non bastano più: servono il numero della compagnia o del giocatore in ogni evento, e una regola per i colpi fra compagnie. È un cambio del formato e del Lua (`L:actor.lua`, contesto d'attacco, `PROGETTO_F5.md:193-200`).

**Verdetto.** Riusa (A, B con un campo in testata: S). **Rompe** in C (M-L, insieme al motore).

### 3.6 Conversazioni (F5.6b; `TELEMETRIA.md` §8; `registro.py`, `Conversazioni`)

**Che cos'è.** Un file per dialogo in `privato/conversazioni/`, con il testo italiano come lo si legge e le parole chieste (`LEGGIMI.md:125-130`); tabelle `conversazioni` e `parole_png` (`registro.py:218-232`).

**Che cosa presuppone un giocatore solo.** La cartella sta accanto alla coda (`N:misc/telemetry.cpp:619-639`); `parole_png` ha chiave `(partita, npc, parola)` (`registro.py:230-232`): le «parole mai chieste» sono di una partita.

**Per due o più giocatori.** Contengono **testi di Origin** (`gioca.sh:28`): non vanno mai in una pagina comune che esca dal portale privato. In B, «che cosa ha detto il PNG a chi» è stato del giocatore (le parole chieste) e non del mondo.

**Verdetto.** Riusa per spazio. Nella parte comune non si mostra il testo, solo i conteggi (S).

### 3.7 Statistiche, record e confronto fra partite (`mappa/aggregati.py`, `mappa/telemetria.py`, `W:api.php`)

**Che cos'è.** Il cubo dei conteggi nelle due letture, le battaglie, i record (`aggregati.py:1-30`, `:49-66`); sessioni, serie, calore, record e tracce (`telemetria.py:75-92`). Il sito confronta fino a `MAX_CONFRONTO` partite o «tutte» (`W:api.php:3035-3060`).

**Che cosa presuppone un giocatore solo.**
- Il **record «di sempre»** è uno per sito: `ambito='sempre'`, `partita` 0 (`telemetria.py:768-770`; tabella `record`, chiave `(ambito, partita, sessione, record)`, `:82-84`). Con più persone diventerebbe, senza volerlo, una classifica.
- «Tutte» le partite del confronto sono tutte quelle della cronaca (`W:api.php:3045-3047`).
- Le partite «con aiuti» escono dai record di sempre (D6a; `LEGGIMI.md:119`): un segno per partita, che va bene anche per più giocatori.

**Per due o più giocatori.** Confrontare partite di persone diverse è il riuso più naturale della forma A. Ma va scelto che cosa è comune: un record «di Britannia» fra tutti è una gara, e lo spirito di Ultima VI è la virtù, non la gara *(giudizio mio, da far decidere: D-R4)*. Tecnicamente: una vista comune che legge in sola lettura le cronache degli spazi, o ciò che ognuno pubblica (S-M).

**Verdetto.** Riusa (per spazio). Cambia per la parte comune (S-M). In C le battaglie andrebbero attribuite a più compagnie (con il §3.5).

### 3.8 Esportazioni (F5.6, proposta 13)

**Che cos'è.** `api.php?azione=esporta`, JSON o CSV, per partita o per la carriera (`W:api.php:3187-3215`); la copia di sicurezza di note, disegni e spunte e il GeoJSON del Quaderno (`W:assets/quaderno.js:5`, `:488`); il grezzo delle partite finite in `privato/archivio/partita-N.jsonl.gz` (`registro.py:109`, `:1420-1430`).

**Che cosa presuppone un giocatore solo.** È un'uscita senza ritorno: **non esiste un'importazione** (nessuna occorrenza di «importa» in `W:api.php` né in `W:assets/`). `PROGETTO_F5.md:1143` conta sull'esportazione come pezzo della F7: oggi serve solo come copia.

**Per due o più giocatori.** Due usi possibili: portare la propria carriera in uno spazio nuovo (import, M) e pubblicare nella parte comune solo ciò che si sceglie (un sottoinsieme dell'esportazione, S). Oggi non c'è nulla da importare: la cronaca pubblicata ha zero partite (`PROGETTO_F6.md:1688`).

**Verdetto.** Riusa come formato. Un'importazione si scrive solo se serve (D-R8).

### 3.9 Archivio delle schermate e `condivisa.php` (F5.3)

**Che cos'è.** Le schermate arrivano in `privato/schermate/arrivo/`, il cronista le archivia con partita, sessione, luogo e compagnia (`cronista.py:127-132`; `archivio.py:4-24`; tabella `schermate`, `archivio.py:71`). Si condividono con un gettone revocabile in `condivisioni` (`W:api.php:179-181`); `condivisa.php` è l'unica pagina senza password, 404 uniforme, niente nomi o luoghi (`W:condivisa.php:1-15`; `W:.htaccess:16-26`).

**Che cosa presuppone un giocatore solo.** Chi condivide è «il» proprietario: la tabella `condivisioni` non dice chi ha creato il gettone, e chiunque entri nel sito può revocarlo (`W:api.php:3519`, `:3567`) *(deduzione: non c'è un proprietario)*.

**Per due o più giocatori.** È il modello giusto per la parte comune: **condividere solo ciò che si sceglie, con un gettone revocabile**. Fra giocatori dello stesso portale basta un «mostra alla compagnia» senza gettone pubblico. Il gettone pubblico resta per l'esterno, come oggi. Serve la colonna «di chi» (S).

**Verdetto.** Riusa, con un proprietario per schermata e condivisione (S).

### 3.10 Ritratti sostitutivi (F5.3; `mappa/ritratti.py`)

**Che cos'è.** Il sito salva il PNG in `privato/appunti/ritratti/<chiave>.png` (chiave `png-NNN` o `avatar-K`, `W:api.php:184-188`); `ritratti.py applica`, chiamato dai lanciatori, li convalida e **riscrive `PORTRAIT.A/B/Z` in `build/ul6`** (`LEGGIMI.md:36`; `gioca.sh:53-55`). C'è uno storico per sapere quali ritratti erano attivi a ogni schermata (`ritratti.py`, intestazione, righe 85-93).

**Che cosa presuppone un giocatore solo.** I ritratti cambiano **la cartella del gioco**: valgono per chiunque giochi da quella cartella. La tabella `ritratti` ha chiave `chiave` e basta (`W:api.php:187-188`).

**Per due o più giocatori.** Un ritratto fatto da una foto è un dato personale (`PROGETTO_F5.md:1055`, «Privacy»; `LEGGIMI.md:79-80`). In A ognuno ha la sua cartella: va bene. In B/C con un motore comune, il ritratto deve restare **sul client di chi lo ha scelto** e non arrivare agli altri *(deduzione)*. Nelle schermate condivise resta la conferma esplicita di oggi.

**Verdetto.** Riusa per spazio (A). In B/C cambia: il ritratto diventa una preferenza del giocatore, mai un dato del mondo (S-M, con il motore).

### 3.11 Diario in gioco (F5.7; `TELEMETRIA.md` §9)

**Che cos'è.** Il cronista scrive `privato/diario_gioco.txt` (ultime 30 righe della cronaca e missioni aperte); ScummVM lo mostra col tasto J (`LEGGIMI.md:131-134`). Il motore trova il file da `U6_DIARIO`, o accanto a `U6_LIVE_STATE` o alla coda (`N:misc/journal.cpp:69-90`).

**Che cosa presuppone un giocatore solo.** È il diario della partita corrente (`DiarioGioco.partita()`, `cronista.py:3493-3508`); se non c'è uno stato, quella giocata più di recente (`:3499-3501`).

**Per due o più giocatori.** Per spazio funziona già. In B potrebbe portare anche «che cosa è successo nel mondo mentre non c'eri» (le imprese degli altri), una riga nuova del formato, sempre ISO-8859-1 e 17 colonne (`TELEMETRIA.md` §9.2-9.3) *(proposta)*. L'originale non lo legge (`LEGGIMI.md:134`).

**Verdetto.** Riusa (A). Si allarga in B (S-M).

### 3.12 Quaderno, appunti, disegni, spunte, impostazioni

**Che cos'è.** In `appunti.sqlite`, l'unico file scritto da Apache (`W:api.php:28`): `appunti` (mappa, quaderno, diario, schermata; `W:api.php:34`, `:149-155`), `disegni` (`:156-162`), `spunte` dei passi fatti a mano (`:163-166`), `impostazioni` (`:174`).

**Che cosa presuppone un giocatore solo.**
- `appunti` e `disegni` non hanno né partita né autore (`W:api.php:149-162`): sono di «chi usa il sito».
- `spunte` ha la partita (`:163-166`, letta per gruppo a `:2107-2115`), non l'autore.
- Il livello di spoiler è **una chiave sola** per tutto il sito (`W:api.php:3299-3310`); il cronista lo usa anche per il diario in gioco (`SPOILER_DI_SERIE`, `cronista.py:428`).

**Per due o più giocatori.** Lo spoiler deve essere **per persona**: chi è all'inizio non deve vedere ciò che vede chi ha finito. Le note: personali di serie, con la scelta di condividerle (D-R6). Le note sulla mappa di un mondo condiviso (B) possono essere un bel gioco comune: segni lasciati per gli altri, come i cartelli del gioco *(proposta)*.

**Verdetto.** Cambia: una colonna `giocatore` nelle quattro tabelle e nelle azioni dell'API, o un `appunti.sqlite` per spazio (S-M). Con uno spazio per giocatore non cambia nulla.

### 3.13 Traguardi (catalogo, nuovi, generali)

**Che cos'è.** 126 traguardi del catalogo (conteggio di oggi su `W:dati/catalogo.json`), 257 nuovi (`LEGGIMI.md:38`), i generali del cronista (`--scrivi-generali`, `cronista.py:4694`). Tabella `traguardi (partita, traguardo)` (`cronista.py:452-453`). Monotoni: un traguardo resta (`cronista.py:13`).

**Che cosa presuppone un giocatore solo.** I traguardi «del sito» contano righe di tabelle senza autore (`SITO_TABELLE`, `cronista.py:373-378`: appunti del quaderno e simili). Le condizioni guardano la memoria **della partita** (`vero()`, `cronista.py:2267`).

**Per due o più giocatori.** In A restano per giocatore. In B un traguardo legato a un fatto del mondo (per esempio «hai liberato un santuario») può essere preso da uno solo: va deciso se va a chi l'ha fatto o a tutti i presenti *(deduzione)*. Traguardi nuovi «di compagnia» (fatti in due) sarebbero un'aggiunta, non un riuso.

**Verdetto.** Riusa (A). In B serve un campo «di chi» anche sui traguardi (S per il dato, M per le regole).

### 3.14 Album e pagina Personaggi (F5.3; `strumenti/genera_album.py`)

**Che cos'è.** `W:dati/album.json`, 200 voci generate dai dialoghi tradotti (`PROGETTO_F5.md` §5 bis.1; conteggio di oggi: 200), con le coppie di bit che i listati accendono (311 dalla F6.5, `PROGETTO_F6.md:190`). La pagina aggiunge il primo incontro e le conversazioni dalla cronaca.

**Che cosa presuppone un giocatore solo.** L'album è **dato del mondo** (statico). «Incontrato», «che cosa sai di lui» e «ti ha parlato di…» sono della partita.

**Per due o più giocatori.** Il file si riusa così com'è. La parte «tua» si legge dallo spazio del giocatore. Contiene testo di Origin: privato.

**Verdetto.** Riusa (S per la parte comune, se serve).

### 3.15 `reazioni.json` (F6.2-F6.3)

**Che cos'è.** 33 reazioni in 32 voci, ognuna con chi la dice, il bit «già detto», `stato_di` e la battuta tradotta (`LEGGIMI.md:161-184`; conteggio di oggi: 33, tutte `stato_di: "giocatore"`). R31 ha in più `stato_nota`: Aganar da allora sa che Beyvin è morto (`PROGETTO_F6.md:184`).

**Che cosa presuppone un giocatore solo.** Il bit «già detto» sta nei flag del PNG, cioè **nel mondo** del salvataggio, anche se dice una cosa del giocatore. Nello stesso byte si mescolano bit del mondo e bit del giocatore (`PROGETTO_F6.md:1704`).

**Per due o più giocatori.** In A nulla cambia. In B/C una reazione «del giocatore» detta a uno non deve risultare detta per l'altro: i bit «già detto» vanno tenuti **per giocatore, fuori dai flag del PNG**, perché nei flag non c'è più spazio (§3.17 e `PROGETTO_F6.md:1708`). La condizione della reazione (le imprese) invece può essere del mondo o del giocatore: va classificata.

**Verdetto.** Riusa come dato; in B/C cambia dove sta il bit (M, con il motore o con l'interprete).

### 3.16 `botteghe.json` (F6.6)

**Che cos'è.** 83 botteghe, 450 voci, giri, difetti, «che cosa non c'è», generate eseguendo i listati (`LEGGIMI.md:219-258`). Pagine: Manuale, strato della Mappa, scheda dei Personaggi. «Avete speso qui N monete» solo in ScummVM, dal libro mastro del registro (`LEGGIMI.md:238`, `:399-401`).

**Che cosa presuppone un giocatore solo.** Le ore al banco dipendono dal motore della partita (`U6.Botteghe` con la regola del motore, `LEGGIMI.md:232-234`); lo spoiler è per bottega e per voce, col livello unico del sito (`LEGGIMI.md:245-248`).

**Per due o più giocatori.** È **mondo puro**: si riusa intero (`PROGETTO_F6.md:1705`). Nel gioco le botteghe creano la merce col dialogo, quindi non c'è una scorta da dividere fra giocatori *(deduzione, da verificare: nei listati la merce venduta nasce col dialogo; da controllare le poche botteghe con oggetti unici, come gli atti delle navi)*. Lo spoiler va per persona (§3.12).

**Verdetto.** Riusa (nessun lavoro, salvo lo spoiler per persona).

### 3.17 Catalogo, indizi e `stato_di`

**Che cos'è.** `W:dati/catalogo.json`: 38 missioni, 184 passi, 126 traguardi; `W:dati/indizi.json` ha tre indizi per ogni passo (`LEGGIMI.md:127-129`, `:203`). Il campo `stato_di` («mondo» o «giocatore») c'è sui passi delle missioni nuove della F6 (`PROGETTO_F6.md:142`, `:182`, `:184`, `:188`).

**Che cosa presuppone un giocatore solo.** Le condizioni guardano i flag e l'inventario **di una partita** (tipi letti oggi sui 184 passi: `flag` 122, `oggetto` 66, `tutte` 20, `pietra_raccolta` 16, `luogo` 10, `non` 9, `una` 7, e altri).

**Il buco per la F7.** `stato_di` c'è su **25 passi su 184**: 20 «giocatore» e 5 «mondo» (`silenzio_matt/musica`, `colomba_di_cove/artegal`, `colomba_di_cove/sollievo`, `troppo_tardi/al_lavoro`, `demone_del_deserto/rinuncia`). I **159 passi dell'originale non lo hanno**, e sono proprio quelli che in un mondo condiviso creano i problemi: la missione dell'Avatar, le otto rune, i santuari, le pietre lunari, il Codex. Molti dipendono da **oggetti unici** (66 condizioni `oggetto`, 16 `pietra_raccolta`): in un mondo comune due giocatori non possono avere la stessa Runa dell'Onestà *(deduzione: in Ultima VI le rune e le pietre sono oggetti singoli del mondo)*.

**Per due o più giocatori.** In A nulla cambia. In B/C serve classificare ogni passo (mondo, giocatore, misto) e ogni oggetto unico. È lavoro di lettura, già fatto una volta per la F6 sui bit nuovi (`PROGETTO_F6.md:138-142`).

**I bit sono quasi finiti.** Dopo la F6 restano liberi pochi bit per personaggio (Anya solo il 7, Ariana solo il 3, Lord British il 4 e il 6…, `PROGETTO_F6.md:1708`). Uno stato per giocatore non può stare nei flag di dialogo: va tenuto altrove (dallo stesso punto).

**Verdetto.** Riusa come dato. Per B/C: classificare i 159 passi e gli oggetti unici (S-M, D-R3).

### 3.18 L'interprete dei listati (`tools/u6interp.py`, F6.0, D37)

**Che cos'è.** Conserva il mondo fra due conversazioni (`--salva-mondo m.json`, poi `--mondo m.json`, `:21-22`). Lo usano i collaudi e il generatore delle botteghe (`LEGGIMI.md:27`).

**Che cosa presuppone un giocatore solo.** Il mondo finto ha una compagnia con l'Avatar primo (`class Mondo`, `:589-592`); il nome «Avatar» è un parametro (`giocatore='Avatar'`, `:253`, `:619`).

**Per due o più giocatori.** È l'unico pezzo che **fa parlare i PNG senza il gioco acceso**. Per una forma B a turni nel browser potrebbe essere il cuore dei dialoghi lato server, con il mondo comune al posto del mondo finto *(ipotesi da provare: oggi è uno strumento di collaudo, con limiti dichiarati, e i dialoghi sono solo una parte del gioco)*. Anche come strumento resta utile: con i bit «per giocatore» si può collaudare un dialogo detto a due persone.

**Aperto della F6** che lo tocca: con `--motore scummvm`, `NEW` di 0 crea ancora una moneta, mentre la nostra ScummVM dalla F6.8 non la crea (`PROGETTO_F6.md:1679`).

**Verdetto.** Riusa (collaudi). Come motore dei dialoghi della F7: una prova in scratch prima di decidere (S per la prova, L se diventa il motore; D-R9).

### 3.19 Banco di prova e banco del cronista

**Che cos'è.** `f6/prove/f61/cronista/banco_cronista.py` fa girare il cronista vero su copie usa e getta del sito, con stati scritti in `privato/vivo.json` e segmenti nella coda, a gruppi dalla F6.1 alla F6.8 (`banco_cronista.py:1-12`; 2271 controlli, `PROGETTO_F6.md:1673`).

**Che cosa presuppone un giocatore solo.** Il banco del cronista simula **un** gioco per sito, uno stato per giro (`banco_cronista.py:7-9`).

**Per due o più giocatori.** È già quasi un simulatore di più giocatori: basta avviarlo su più siti di prova, o scrivere stati di due Avatar diversi nello stesso sito per provare le collisioni del §3.1 *(proposta)*. Il banco originale serve a preparare mondi di partenza uguali per tutti.

**Verdetto.** Riusa; un gruppo nuovo «F7» per le collisioni di nome e le cronache parallele (S-M).

### 3.20 Lo slot «Salvataggio Originale» e il passaggio originale → ScummVM (F6.0b, F6.8)

**Che cos'è.** In ScummVM lo slot 1 carica `build/ul6/SAVEGAME`; dalla F6.8 si chiama «Salvataggio Originale» ed è protetto (`PROGETTO_F6.md:848`; `tools/README.md:174-189`). Il cronista tiene una partita sola nell'impronta (`:850`).

**Che cosa presuppone un giocatore solo.** Un `SAVEGAME` per cartella di gioco; ScummVM non lo scrive mai (`tools/README.md:187`).

**Per due o più giocatori.** Utile per **cominciare** da una partita originale e poi passare a un motore comune, se il motore comune è ScummVM. La F6.8 dà per scontato ScummVM (`PROGETTO_F6.md:1703`): è la prima decisione del progetto.

**Verdetto.** Riusa come porta d'ingresso.

### 3.21 La carta di Britannia (tasto W) e la Mappa del sito

**Che cos'è.** In ScummVM, il tasto W apre la carta di `WORLDMAP.BMP` con la compagnia che lampeggia; comodità `mappa_mondo` (`LEGGIMI.md:143-147`; `N:misc/comforts.cpp:70`). La Mappa del sito mostra la compagnia dal vivo da `vivo.json` (`W:api.php:2272-2290`).

**Che cosa presuppone un giocatore solo.** La carta segna **una** compagnia: la posizione del personaggio del giocatore (`N:gui/widgets/world_map.cpp:189-191`, `:225`). La Mappa legge un solo `STATO_VIVO` (`W:api.php:30`, `:2274-2277`).

**Per due o più giocatori.** Vedere gli altri sulla carta e sulla Mappa è uno dei riusi più visibili. Sul sito basta leggere più stati (uno per spazio, S-M). Nel gioco servirebbe un canale da cui arrivano le posizioni degli altri (C, con il motore).

**Verdetto.** Mappa: riusa con più segnaposti (S-M). Carta nel gioco: cambia solo in C.

### 3.22 Il canto del bardo (F6.7; `TELEMETRIA.md` §10)

**Che cos'è.** Il cronista compone una strofa sulle ultime imprese della partita e la scrive in `privato/canto_bivacco.txt`; in ScummVM il bardo della compagnia la canta al bivacco (`LEGGIMI.md:135-142`). Il bardo è il primo musicista della compagnia (`bard_song_bard()`, `N:misc/bard_song.cpp:52-60`), e solo «il bardo del cronista» canta (`:216`).

**Che cosa presuppone un giocatore solo.** Le imprese sono quelle di una partita; il file è uno per spazio.

**Per due o più giocatori.** Un bel riuso nello spirito del gioco: Iolo che canta anche le gesta degli altri viandanti, in B *(proposta)*. Il formato regge (righe di 17 caratteri, al più 8 righe, `cronista.py:3724-3733`).

**Verdetto.** Riusa (A). Si allarga in B (S).

### 3.23 Comodità e modalità purista

**Che cos'è.** Il menu «Comodità» con la purista che le spegne tutte (`PROGETTO_F6.md:129`, regola 11); le scelte stanno nel file `preferenze` della cartella `U6_PREFERENZE` o della coda (`N:misc/comforts.cpp:39-40`, `:279-281`).

**Che cosa presuppone un giocatore solo.** Un file per cartella.

**Per due o più giocatori.** Sono già **per giocatore** se ognuno ha la sua cartella (`PROGETTO_F6.md:1709`: «carta e canto sono comodità per giocatore»). In C va deciso se una comodità che cambia le regole (i reagenti presi da un compagno, `PROGETTO_F5.md:1125`, proposta 10) è ammessa in un mondo comune: è una regola del mondo, non una preferenza *(deduzione)*.

**Verdetto.** Riusa. In C, dividere le comodità «di interfaccia» da quelle «di regola» (S).

### 3.25 La build tradotta e i lanciatori (`tools/u6it.py`, `gioca.sh`)

**Che cos'è.** `u6it.py build` scrive `build/ul6` dai file originali e dai `.po`, conservando `SAVEGAME` e `CONFIG.U6` (`tools/README.md:33`). I lanciatori avviano gioco, cronista, ritratti e indice dei salvataggi (`gioca.sh:1-13`, `:53-90`).

**Che cosa presuppone un giocatore solo.** Una cartella di gioco per macchina, un lucchetto (`gioca.sh:37-42`). La build richiede i `.po`, che contengono testo di Origin e non vanno mai in un repository o in una pagina pubblica (vincolo fermo; `mappa/LEGGIMI.md:8-9`).

**Per due o più giocatori.** Per più giocatori sulla stessa macchina: una copia di `build/ul6` per giocatore, come la campagna. Per giocatori su altre macchine con la loro copia del gioco: la versione italiana richiede i cataloghi tradotti, che oggi non escono dalla macchina. Come arrivino a chi gioca (o se chi gioca altrove gioca in inglese, o solo dal server) è una decisione per l'utente, da prendere insieme alla ricerca «server e sicurezza» (D-R10).

**Verdetto.** Riusa (stessa macchina, S). Altre macchine: decisione prima del lavoro.

---

## 4. Tabella riassuntiva

Legenda: **R** riusa così com'è; **C** cambia; **X** da rompere o riprogettare. L'impegno è quello del cambio, non del pezzo.

| Pezzo | A, parallele | B, differita | C, dal vivo | Impegno del cambio |
|---|---|---|---|---|
| Identità della partita (§3.1) | R per spazio; C se cronaca comune | C, più «il mondo» | C, più «il mondo» | S / M |
| Carriera (§3.2) | R per spazio | R per spazio, più una carriera comune se voluta | come B | S-M |
| Rami e caricamenti (§3.3) | R | X: il caricamento è del mondo | X | M-L |
| Cronista (§3.4) | R per spazio | C se i dati arrivano dalla rete | C | M |
| Telemetria (§3.5) | R, più `giocatore` in testata | R, più `giocatore` | X: più compagnie | S / M-L |
| Conversazioni (§3.6) | R | R, mai il testo in comune | R | S |
| Statistiche e record (§3.7) | R, più una vista comune | come A | C: battaglie a più compagnie | S-M |
| Esportazioni (§3.8) | R; import se serve | R | R | M (import) |
| Schermate e condivisione (§3.9) | C: un proprietario | C | C | S |
| Ritratti (§3.10) | R per cartella | C: solo sul client | C | S-M |
| Diario in gioco (§3.11) | R | C: anche il mondo | C | S-M |
| Quaderno, spunte, spoiler (§3.12) | C: per persona | C | C | S-M |
| Traguardi (§3.13) | R | C: «di chi» | C | S / M |
| Album (§3.14) | R | R | R | — |
| `reazioni.json` (§3.15) | R | C: bit per giocatore fuori dai flag | C | M |
| `botteghe.json` (§3.16) | R | R | R | — |
| Catalogo, indizi, `stato_di` (§3.17) | R | C: 159 passi da classificare, oggetti unici | C | S-M |
| Interprete (§3.18) | R | da provare come motore dei dialoghi | R (collaudi) | S prova / L |
| Banchi (§3.19) | R, più un gruppo F7 | R | R | S-M |
| Salvataggio Originale (§3.20) | R | R come ingresso; inversa se serve | come B | — / L |
| Carta e Mappa (§3.21) | C: più segnaposti sul sito | C | C anche nel gioco | S-M |
| Canto del bardo (§3.22) | R | C: anche le gesta altrui | C | S |
| Comodità (§3.23) | R | R | C: interfaccia o regola | S |
| Build e lanciatori (§3.25) | R stessa macchina | decisione sui `.po` | decisione | S / da decidere |

**In sintesi** *(deduzione dalla tabella)*: la forma A riusa quasi tutto e costa sul portale (identità, spazi, parte comune): nell'ordine di M-L. Le forme B e C rompono il caricamento, il formato degli eventi e la sede dello stato per giocatore, e dipendono dal motore: L e oltre.

---

## 5. I punti aperti della F6 che la F7 eredita

Da `PROGETTO_F6.md` §5.0, «Che cosa resta per la F7» (`:1676-1684`), e §6 (`:1701-1709`), con il mio commento.

| Aperto | Fonte | Per la F7 | Impegno |
|---|---|---|---|
| **Decidere il motore della F7** | `:1677`, `:1703` | la prima decisione: la F6.8 lo dà per scontato | — |
| Strada inversa ScummVM → originale | `:1678`; §3.10, `:859` | serve solo se la forma vuole tornare all'originale | L |
| `u6interp.py --motore scummvm`: `NEW` di 0 crea ancora una moneta | `:1679` | da allineare prima di usarlo per qualsiasi cosa della F7 | S |
| Pulsante Salva acceso su un vecchio salvataggio ScummVM nello slot 1 (`UltimaMetaEngine::querySaveMetaInfos`) | `:1680`; `:853` | non tocca la F7; oggi il caso non c'è | S |
| Differenze di Nuvie al caricamento (bit «si può prendere», uova invisibili, agende) | `:1680`; `:849` | in un mondo comune caricato spesso pesano di più: da rivalutare con il motore | M se servono |
| Tabelle della traduzione in memoria se dal launcher si avvia un altro gioco di Nuvie | `:1680` | da sapere | — |
| Spoiler di «che cosa non c'è»; riga di Dr Cat; `icone.png` non rigenerato | `:1681` | non toccano la F7; lo spoiler diventa comunque per persona (§3.12) | S |
| Facoltativi della F6.7 (gruppo del banco per `righe_motori_*`, campo `canto` dell'evento `riposo`) | `:1682` | il campo `canto` servirebbe al canto delle gesta altrui (§3.22) | S |
| Piccoli delle fasi prima (pesce di Papà nella borsa nell'originale, ottavo difetto della verifica degli strumenti, note dell'interprete) | `:1683` | nessun legame con la F7 | S ciascuno |
| Lo stato nuovo sta nei flag; `stato_di` solo sui passi della F6 | `:1704` | i 159 passi originali senza `stato_di` (§3.17) | S-M |
| Dati del mondo riusabili | `:1705` | confermato (§3.14-3.16) | — |
| L'interprete come pezzo da valutare | `:1706` | prova in scratch (§3.18) | S |
| Testi per l'originale dentro `BOOK.DAT` | `:1707` | l'unica strada per far arrivare nell'originale qualcosa del mondo comune; prova in scratch se la forma la chiede | S per la prova |
| I bit per personaggio si esauriscono | `:1708` | lo stato per giocatore va tenuto fuori dai flag | — |
| Niente ostacoli | `:1709` | vero per A; per B/C vedi §3.3 e §3.5 | — |

Una precisazione su `PROGETTO_F5.md:1143` («Nessuna proposta di questo documento la ostacola»): è vero per la forma A. Per B e C ci sono tre cose da rompere che la F5 non poteva sapere: il caricamento del giocatore (§3.3), «attore 1 = Avatar» e «la compagnia» negli eventi (§3.5), lo stato del giocatore nei flag del mondo (§3.15, §3.17).

---

## 6. Decisioni proposte

Per ogni domanda la prima opzione è quella che consiglio. Sono decisioni sul **riuso**: la forma di gioco, il motore e il server li decidono le altre ricerche, e qualche consigliata qui sotto cambia se cambia la forma (lo dico dove succede).

**D-R1. Chi è un giocatore per il portale?** Oggi il sito non sa chi entra (`W:.htaccess:11-14`; nessun `REMOTE_USER` in `W:`).
- (a) **Un nome e una password per persona, in un file di password solo del portale**, letti da PHP con il nome dell'utente; le partite, gli appunti e le impostazioni si legano a quel nome. **Consigliata**: è il minimo perché spoiler, note e carriera si possano dividere, ed è coerente con un portale privato per pochi invitati. Impegno S-M.
- (b) Account veri, con iscrizione e sessione, come negli altri giochi web di Balthasar (`/data/claude/Atlantik` e gli altri, da studiare nella ricerca «server»). Serve se i giocatori non sono pochi e conosciuti. Impegno M.
- (c) Nessuna identità: il nome dell'Avatar, come oggi. Due «Avatar» si mescolano (§3.1). Impegno nullo, ma rompe.

**D-R2. Una cronaca per giocatore o una per tutti?**
- (a) **Uno spazio per giocatore** (la sua `privato/`, con `vivo.json`, cronaca, coda, appunti e un cronista suo), più una **parte comune in sola lettura** che mostra ciò che ognuno pubblica. Impegno M. Vale anche per B/C come «diario personale», accanto allo stato del mondo.
- (b) Una cronaca sola con una colonna `giocatore` in tutte le tabelle (una ventina, fra `cronista.py`, `registro.py`, `telemetria.py`, `aggregati.py`, `archivio.py`). Impegno L, rischio alto sulle regole di scelta della partita.

**D-R3. Classificare adesso lo stato «di chi» di tutto il catalogo?**
- (a) **Sì, subito, come solo dato**: `stato_di` sui 159 passi originali e un elenco degli oggetti unici che le condizioni usano (rune, pietre lunari, Codex…). **Consigliata**: costa poco, è lettura come quella già fatta nella F6, e dà i numeri per scegliere fra le forme A, B e C. Impegno S-M.
- (b) Solo se si sceglie la forma B o C.
- (c) No.

**D-R4. Che cosa si confronta fra giocatori?**
- (a) **Ognuno tiene i suoi Annali e i suoi record; un «Albo» comune mostra solo ciò che ciascuno sceglie di mostrare, senza classifiche di serie.** **Consigliata**: Ultima VI premia la virtù, non la gara, e la condivisione scelta è già il modello di `condivisa.php`. Impegno S-M.
- (b) Record comuni e classifiche di serie (il record «di sempre» fra tutti). Impegno M.
- (c) Niente in comune.

**D-R5. Spoiler, comodità e impostazioni.**
- (a) **Per persona**: la tabella `impostazioni` con il giocatore; le comodità sono già per cartella. **Consigliata**: chi è all'inizio non deve vedere ciò che vede chi ha finito. Impegno S.
- (b) Globali come oggi.

**D-R6. Quaderno, note sulla mappa e disegni.**
- (a) **Personali di serie, con «mostra agli altri» per singola nota o disegno.** **Consigliata**: rispetta il quaderno come diario privato e permette segni lasciati per gli altri. Impegno S-M.
- (b) Tutti in comune, come una bacheca.
- (c) Solo personali.

**D-R7. I ritratti sostitutivi in un gioco con altri.**
- (a) **Restano di chi li carica: valgono solo nel suo gioco e nel suo spazio, mai visibili agli altri giocatori**; nelle schermate condivise resta la conferma di oggi. **Consigliata**: un ritratto da una foto è un dato personale (`PROGETTO_F5.md:1055`). Impegno S (A); S-M con un motore comune.
- (b) Visibili agli altri con un consenso esplicito.

**D-R8. La carriera di oggi entra nella F7?**
- (a) **Nessuna importazione: la cronaca di oggi diventa lo spazio dell'utente così com'è.** **Consigliata**: oggi la cronaca pubblicata ha zero partite (`PROGETTO_F6.md:1688`), quindi non c'è nulla da portare. Impegno S.
- (b) Scrivere un'importazione dall'esportazione JSON (§3.8), per chi arriva con una carriera fatta altrove. Impegno M.

**D-R9. L'interprete dei listati nella F7.**
- (a) **Una prova in scratch prima di scrivere il progetto, solo se la forma scelta fa parlare i PNG senza il motore** (per esempio una forma a turni nel browser): un dialogo detto da due giocatori allo stesso PNG, con i bit «già detto» tenuti per giocatore. Altrimenti resta uno strumento di collaudo. **Consigliata**: è l'unico pezzo che esegue i dialoghi senza il gioco, ma i dialoghi sono solo una parte di Ultima VI. Impegno S per la prova; prima l'allineamento di `NEW` di 0 (S).
- (b) Prometterlo subito come motore dei dialoghi.
- (c) Lasciarlo fuori dalla F7.

**D-R10. La versione italiana per chi gioca su un'altra macchina.** La build ha bisogno dei `.po`, che contengono testo di Origin e non escono mai in un repository o in una pagina pubblica.
- (a) **Decidere insieme alla ricerca «server e sicurezza», dopo la forma**; fino ad allora la F7 si progetta con i giocatori che usano la build sulla stessa macchina (Balthasar), come la campagna. **Consigliata**: il modo in cui la traduzione arriva a chi ha la sua copia del gioco è una scelta dell'utente, non una questione tecnica. Impegno: nessuno ora.
- (b) Chi gioca altrove gioca in inglese, con la sua copia, e la F7 tocca solo il portale.
- (c) Si gioca solo sul server, con un motore remoto (dipende dalla forma C e dal motore).

**D-R11. Gli aperti della F6.**
- (a) **Chiudere ora i due piccoli che non dipendono dalla forma**: **Consigliata**: il primo serve già alla D-R9, il secondo è una rifinitura. Impegno S + S.
- (b) Tutto dopo il progetto della F7.
- (c)

FINE
