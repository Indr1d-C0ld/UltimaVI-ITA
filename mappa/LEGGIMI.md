# Britannia · compagno di viaggio

Sito che accompagna Ultima VI in italiano: mappa navigabile e disegnabile,
posizione dell'Avatar in tempo reale, diario automatico con missioni e traguardi,
quaderno di appunti con tag, manuale e Compendio tradotti, ricettario degli incantesimi.
Sta nella cartella del sito: `U6_SITO`, di serie `sito/` nel progetto (vedi «In locale»); servito da Apache si può mettere dietro HTTP Basic, con regole locali non tracciate in `web/.htaccess.locale`, che `pubblica.sh` usa al posto del `.htaccess` neutro se c'è.

Contiene testi e immagini di Origin (mappe, dialoghi, Compendio). Dal 1/12/2026, per scelta, il progetto intero
sta in un repository pubblico (`README.md` in cima, «Licenza e diritti»); restano fuori i dati vivi di `privato/`.

## Le parti

| Cartella / file | Cosa fa |
|---|---|
| `web/` | il sito: pagine PHP, `api.php`, `assets/` (JS e CSS), `dati/` (JSON generati), `tessere/`, `manuale/` |
| `web/privato/` | dati vivi, mai sovrascritti dalla pubblicazione: `vivo.json` e `cronaca.sqlite` (scritti da chi gioca), `appunti/appunti.sqlite` (scritto da Apache: note, disegni, spunte, richieste sulle partite) |
| `strumenti/genera_tessere.py` | tessere della mappa dalle mappe ad alta risoluzione (tutti i livelli). Quelle immagini non ci sono più: le tessere sono tracciate nel repository (`web/tessere/`, 7166 PNG, 73 MB) e sono loro la fonte |
| `strumenti/genera_dati.py` | oggetti, libri, personaggi con le agende, luoghi e nomi degli oggetti, dai file del gioco tradotto; poi il foglio degli sprite della Mappa (`dati/sprite.json`, `assets/u6/sprite.png`; `genera_dati.py sprite` rifà solo quello) |
| `strumenti/genera_rune.py` | glifi runici e gargoyle dal font U6.CH, per i cartelli |
| `strumenti/genera_manuale.py` | manuale d'uso, Compendio, bestiario e ricettario, dalle traduzioni in `manuale/` |
| `strumenti/genera_album.py` | album dei personaggi (`dati/album.json`) dai dialoghi tradotti |
| `strumenti/genera_botteghe.py` | il listino delle botteghe (`dati/botteghe.json`, F6.6): esegue con `../tools/u6interp.py` i listati che muovono oro e applica le correzioni a mano di `manuale/botteghe_correzioni.json`, ognuna con la sua fonte; `--controlla` dopo ogni build che tocca un dialogo. Uso e formato del file nel suo docstring |
| `strumenti/genera_strade.py` | onda 4: la griglia di percorribilità dei sei livelli con porte, leve, ponti, scale e campi di energia (`dati/strade.json`, per «Come ci arrivo») e le porte d'ingresso, le stanze e le porte delle botteghe (`dati/porte.json`), da `ul6/` con le regole del motore; `--controlla` verifica anche `dati/guida.json`; `--mostra x0,y0,x1,y1,z` stampa un pezzo di griglia |
| `strumenti/genera_coperture.py` | onda 4: che cosa si vede sotto gli oggetti che si possono raccogliere (`dati/coperture.json` e il foglio `assets/u6/coperture.png`): ricompone ogni casella dai file del gioco, nell'ordine di disegno del motore, e la tiene solo se torna uguale alla tessera pubblicata; `--controlla` non scrive ed esce con 1 se qualcosa è cambiato |
| `strumenti/prova_strade.mjs` | onda 4: le prove di «Come ci arrivo» in Node: la griglia confrontata col motore, sedici mete vere ripercorse passo per passo, le porte chiuse e segrete taciute finché non si aprono, i campi di energia, le frasi su barca, portale e mongolfiera, le mete della guida raggiunte a piedi dalla sala del trono, l'attesa del velo, le direzioni contate rifatte alla lettera, le coperture degli oggetti raccolti; `--mostra` scrive i racconti |
| `strumenti/prova_guida.py` | onda 4: `guida.php`, «Mostratemelo» e le azioni `oggetti_presi`, `strada_stato` e `smarriti` ai tre livelli di spoiler, su un sito temporaneo con una partita finta; i tasti che la guida nomina, confrontati con la tabella del motore |
| `strumenti/genera_biblioteca.py` | i dati fissi della Biblioteca dell'Avatar (`dati/biblioteca.json`, onda 2): i 128 testi con tipo, titolo e luogo, i mantra, le sillabe dei principi, le parole gargoyle e le canzoni con la frase che le riconosce nelle conversazioni; controlla che ogni frase stia nel copione italiano del suo personaggio (`--controlla` dopo ogni ritocco di `traduzione/dialoghi.po`). Dall'onda 4 anche le cinque collezioni (testi, tessera e traguardo che li chiede) e `dati/cronologia.json`, le ere della Cronologia di Britannia con le note sulla saga (le fonti sono nel sorgente, accanto a `ERE`). Le prove (dati e `api.php?azione=biblioteca` su un sito usa e getta, porte 8582-8589) sono in `strumenti/prova_biblioteca.py` |
| `strumenti/estrai_grafica.py` | grafica del gioco per il sito (`assets/u6/`): cornice, rotolo, cartigli, icone, cursori, ritratti, scene con la loro tavolozza |
| `strumenti/genera_font.py`, `genera_lettura.py` | i font di gioco (Pergamena, Narrativa, Rune) e il carattere di lettura (URW Bookman ridotto) |
| `studio/` | progetti della fase 5 (`PROGETTO_F5.md`) e della fase 6 (`PROGETTO_F6.md`, decisioni prese l'8/10/2026), studi, critiche, prototipo; in `studio/_lavoro/f6/` le ricerche della F6, e in `prove/` gli script, i salvataggi e le schermate delle prove (appunti di lavoro locali: `studio/_lavoro/` non è nel repository) |
| `../tools/u6interp.py` | l'**interprete dei listati** (F6.0): esegue un dialogo `.u6s` in un mondo finto e dice che cosa fa, cioè oro e oggetti presi e dati, bit, karma, righe mai raggiunte. Serve ai collaudi dei dialoghi e, dalla F6.6, al listino delle botteghe; uso in `../tools/README.md` |
| `ricerca/` | cataloghi di quest, incontri e traguardi ricavati dai dialoghi e dal motore; `revisione.md` |
| `manuale/` | scansioni del Compendio, OCR, traduzioni (JSON) e tabella del quiz anti-copia |
| `cronista.py` | dallo stato di gioco al diario: eventi, passi di missione, traguardi, statistiche |
| `storia.py` | onda 4: i capitoli della storia (`web/dati/capitoli.json`) e i due file che il motore legge accanto al diario in gioco, `ultima_volta.txt` e `taccuino_parole.txt`; lo usa il cronista |
| `aggregati.py` | dal registro degli eventi: il cubo dei conteggi nelle due letture («la storia», «tutto il vissuto»), le battaglie, i record del motore; metriche in `studio/METRICHE.md`; `cronista.py --ricalcola-statistiche` rifà tutto |
| `strumenti/genera_bestiario.py` | il bestiario (`dati/bestiario.json`): creature con nome, sprite, valori, esperienza, Compendio |
| `telemetria.py` | tabelle delle statistiche (sessioni, serie, calore, record, tracce) e funzioni del tempo, usato dal cronista |
| `registro.py` | registro degli eventi (F5.5): assorbe la coda `privato/telemetria/` del motore nelle tabelle `telemetria`, `rami`, `registri`; archivia il grezzo delle partite finite in `privato/archivio/`; `registro.py stato` per vederla |
| `archivio.py` | schermate: dall'arrivo (`privato/schermate/arrivo/`) all'archivio, riportate a 320×200, miniature, tabella `schermate`, riga di diario |
| `ritratti.py` | ritratti sostitutivi: `applica` (valida i caricati e riscrive PORTRAIT.A/B/Z di `build/ul6` dagli originali di `ul6/`), `ripristina`, `valida`; tiene lo storico |
| `salvataggi.py` | indice dei salvataggi di ScummVM (`salvataggi.py indicizza`, sola lettura), `privato/salvataggi/indice.json`; sotto terra il luogo è il sotterraneo (F6.3, classe `Sotterranei`): l'ingresso di `dati/ingressi.json` da cui si arriva a piedi con meno passi, per esempio «Fogne di Britain» |
| `strumenti/controlla_traguardi.py` | controlla `web/dati/traguardi_nuovi.json` (255 traguardi: i 246 della F5.2 e i 9 delle botteghe della F6.6, `studio/traguardi_verificati.md` §7.1) e `ingressi.json` |
| `strumenti/voce.py` | la voce verso chi gioca, il «voi» (onda 3): `proponi` scrive in un TSV la conversione dal tu al voi dei testi dei dati, da rileggere; `diff` la mostra, `applica` la scrive, `controlla` segnala il tu fuori dalle citazioni (lo lancia anche `controlla_traguardi.py`) |
| `strumenti/riallinea_citazioni.py` | dopo un ritocco a `mod/converse` o a `dialoghi.po` porta le citazioni «file:riga» dei dati alla riga dove quel testo sta adesso, confrontando con git; il suo controllo (dentro `controlla_virtu.py`) vuole `u6_usecode.cpp` citato per nome di funzione |
| `strumenti/controlla_virtu.py` | onda 2: controlla `web/dati/virtu.json` e `web/dati/epiloghi.json` (missioni, passi, traguardi e reazioni che esistono, condizioni, segnaposto, le battute citate parola per parola da `dialoghi.po` alla riga della fonte, chi ogni testo dà per vivo, il «voi») e prova l'azione `epilogo` di `api.php` con `servi.sh` su un sito usa e getta (`--senza-server` per saltarla) |
| `strumenti/controlla_capitoli.py` | onda 4: controlla `web/dati/capitoli.json`: le epigrafi alla lettera e alla riga giusta (`--scrivi` riallinea i soli numeri di riga), condizioni, strade col loro momento (`quando`) e traguardi che esistono, il «voi» |
| `strumenti/banco_cronista.py` | banco di prova del cronista: il cronista vero su siti usa e getta (cartelle temporanee) con stati, segmenti del registro e richieste finti, e i dati del sito (catalogo, indizi, reazioni, traguardi, ingressi, album) riscontrati coi listati; gruppi `storiche`, da `F6.1` a `F6.7` (con `F6.3b`), `F6.9`, `F6.10`, `F6.11`, `audit` e `onda1` (le correzioni dell'audit del 15/12/2026: lanciatori, battito, contatori, sospensione, passi esclusi...) |
| `servi.sh`, `rete.py` | il sito in locale (`php -S`, solo su 127.0.0.1); con `--rete` anche il portiere del leggio, `rete.py`, che apre alla rete di casa la sola `web/leggio.php`, in sola lettura e con una chiave («Sicurezza»). Senza dipendenze: anche il codice QR lo disegna lui |
| `strumenti/prova_rete.py` | onda 4: il portiere e il leggio visti da chi vuole entrare (chiavi sbagliate, Host falsi, altre origini, percorsi strani, scritture, richieste lente da uno e da tanti indirizzi, due dispositivi), le chiusure difficili (segnali insieme, portiere o lanciatore uccisi), i filtri di spoiler della risposta, un lettore indipendente per il codice QR; tutto sul loopback, porte 8432-8439, una ventina di secondi; `--racconta` scrive ogni prova |
| `pubblica.sh` | copia `web/` nella cartella del sito (`U6_SITO`, di serie `sito/` nel progetto) senza toccare `privato/` |

## Come gira

    ../avvia.sh          # il sito (servi.sh), il browser e gioca.sh, tutto insieme
    ../gioca.sh          # ScummVM di scummvm-it: stato dal vivo + cronista

- **ScummVM** scrive `vivo.json` ogni secondo (`engines/ultima/nuvie/misc/live_state.cpp`),
  se la variabile `U6_LIVE_STATE` indica il file; si spegne da *Gameplay Options → Show position
  on web map*. Scrive anche il segnale di finale prima della sequenza conclusiva. Dall'onda 3 `gioca.sh` le dà una
  configurazione e una cartella di salvataggi sue, in `U6_DATI` (`~/.local/share/ultima6-ita`; `tools/README.md`).
- **Cronista**: una sola istanza (lucchetto in `privato/`), avviata e fermata da `gioca.sh`.
  Registra con data reale e data di gioco; tutto è monotono (un passo o un traguardo resta).
  Le condizioni del catalogo (`web/dati/catalogo.json`) hanno i tipi elencati in `vero()`; la loro forma si
  controlla all'avvio (`difetto_condizione()`, `REQUISITI`): un passo o un traguardo con una condizione malformata
  si dice una volta e si salta, senza fermare il diario. Un passo può avere `escluso_se` (e `escluso_testo`): quando
  non può più accadere si registra «escluso» (`passi.escluso` = 1) e conta per la missione.
- **Il cronista col gioco** (onda 1, 15/12/2026): `gioca.sh` lancia ScummVM e il cronista in background e li aspetta.
  Ctrl+C, un `kill` del lanciatore o il terminale chiuso diventano un SIGTERM a ScummVM (per SDL una richiesta di
  uscita, che una scena può ignorare: allora si continua a giocare, col cronista); il cronista (`--da-gioca`) non si
  ferma per SIGINT né SIGHUP, lo ferma `gioca.sh` quando ScummVM è uscita, e prima di chiudere elabora l'ultimo
  stato scritto. Se `gioca.sh` muore (SIGKILL) il cronista se ne accorge e si ferma da sé quando il gioco lascia il
  lucchetto di `build/ul6` (`--gioco`); finché il gioco tiene il lucchetto, la sessione non si chiude per due
  minuti senza `vivo.json` (il menu di ScummVM, un dialogo avviato da uno script) ma solo dopo
  `FINE_SESSIONE_GIOCO_APERTO` (30 min). Un cronista della partita di prima che sta ancora chiudendo si aspetta (al
  più `ATTESA_LUCCHETTO`, dicendolo). Il cronista scrive il suo **battito** in `privato/cronista.stato` (JSON, 640:
  `versione`, `pid`, `avvio`, `battito` e `battito_ogni` in secondi dal 1970, `stato` fra `avvio`, `al lavoro`,
  `in chiusura`, `chiuso`, `fermo`, `giri`, `ultimo_ok`, `errore` {`quando`, `testo`}, `errori_di_fila`, `gioco`,
  `sessione`, `partita`, `stato_letto`, `fine`, `motivo` fra `segnale`, `lanciatore scomparso`, `errore all'avvio`)
  e tutto ciò che dice in **`privato/cronista.log`** (con la data, ruotato in `cronista.log.1` oltre 512 KB); se non
  parte, `gioca.sh` lo dice con le sue ultime righe.
- **Quale partita** (F5.0): il cronista riconosce la partita dal nome dell'Avatar, dal ritratto
  (indice 0-11, come `get_avatar_portrait_num()`) e dalle persone già conosciute (bit 0 dei flag):
  un salvataggio della stessa campagna, prima o dopo, resta nella sua partita; una campagna con
  incontri troppo diversi ne apre un'altra. Ogni partita ha un'impronta (motori, ritratti,
  caratteristiche e primo giorno visti). Dal Diario, pannello «Partite», si chiede di unire due
  partite, di dividerne una da un evento o di cominciarne una nuova: le richieste stanno in
  `appunti.sqlite` e le applica il cronista mentre gira, oppure a gioco chiuso con
  `python3 cronista.py --richieste` (l'esito compare nel Diario).
- **Statistiche e traguardi** (F5.2): il cronista tiene anche sessioni, andamenti (karma, oro, livelli),
  mappa di calore per chunk 8×8, tracce ogni 10 s e record; valuta i traguardi di `web/dati/traguardi_nuovi.json`
  dei gruppi 1-3 (i gruppi 4-5 aspettano il registro del motore, F5.5-F5.6). I traguardi «senza mai…» o «in meno
  di…» valgono solo per le partite che il diario ha visto per intero (chiave `tempo_non_visto`). La pagina
  degli Annali (`statistiche.php`, «Annali del viandante») e gli strati «Calore» e «La via percorsa» della Mappa leggono queste tabelle.
  Il livello di spoiler (Nessuno, Prudente, Tutto) sta sul server, in `appunti.sqlite`, e si sceglie in Preferenze.
- **Personaggi, Archivio, ritratti, salvataggi** (F5.3): `gioca.sh` crea la cartella d'arrivo delle
  schermate (ScummVM Alt+S con `--screenshotpath`), applica i
  ritratti personali prima di avviare (`ritratti.py applica`; un errore non ferma il gioco) e rifà l'indice dei
  salvataggi. Prende un lucchetto su `build/ul6`: un secondo avvio viene rifiutato.
  Le schermate si condividono con `condivisa.php`,
  l'UNICA pagina senza password (gettone revocabile, 404 uniforme): se nella schermata poteva esserci un ritratto
  personale (lo dice lo storico dei ritratti attivi all'istante dello scatto) serve una conferma esplicita.
- **La Mappa come schermo di gioco** (F5.4): colonna a destra con cielo, compagnia, barra del karma e rotolo della
  cronaca, dove il prompt `>` è anche la ricerca; sotto 1024 px diventa un cassetto. Moduli: `lune.js` (fasi, portali
  lunari e calendario, con la regola dell'originale), `sfera.js` (la Sfera delle Lune),
  `sestante.js` (coordinate e sfera di cristallo), `esplorata.js` (velo sulle zone mai visitate: sempre con spoiler
  «Nessuno», facoltativo con «Prudente»), `provviste.js`, `strade.js` («Come ci arrivo»). Le mappe ad alta risoluzione hanno già dipinti i PNG nella
  posizione di inizio partita: gli sprite dal vivo hanno un contorno per distinguersi.
- **«Come ci arrivo»** (onda 4): il comando «Strada» della Mappa (e «Come ci arrivo» nei popup, nel Diario e nella
  guida: `index.php?strada=<chiave>`, le chiavi sono in testa a `assets/strade.js`) disegna la strada dalla compagnia a
  un luogo, una stanza, una bottega, una persona conosciuta o al passo del momento, e la racconta tappa per tappa. I
  passi li conta solo dove, contandoli, si arriva davvero (al più tre rette libere: «a sud per 5 passi, a sud-ovest per
  3»); se no dice «verso sud-ovest per circa 30 passi, seguendo la linea sulla carta». Il conto lo fa `assets/strade_calcolo.js` in un Web Worker, su `dati/strade.json` (400 KB, 130 compressi, chiesto solo
  alla prima strada): stessi punti movimento del gioco, da pochi millesimi di secondo in città a un secondo per mare.
  Porte chiuse a chiave, segrete e leve si dicono solo a chi le ha già usate o ha la chiave (`api.php?azione=strada_stato`,
  dal registro e dagli zaini), o con lo spoiler «Tutto»; se no la risposta è la stessa per tutte e non dice dove. Se
  serve una barca, un portale o la mongolfiera, lo dice. Un campo elettrico lo spegne il suo interruttore, un campo
  protettivo «Dissolvi campo»: il racconto dice quale dei due. Prima di decidere se una meta si può dire si aspetta che il
  velo abbia letto la carta esplorata. Le mete `guida:<id>` valgono anche sotto il velo: la guida le dice già a tutti.
- **Porte e insegne** (onda 4): da vicino la Mappa segna le porte d'ingresso, il nome delle botteghe con l'orario e le
  stanze che il gioco nomina (`manuale/stanze.json`, a mano, con la fonte). Si spengono dagli strati.
- **Gli oggetti raccolti** (onda 4) spariscono dalla Mappa, dalla ricerca e dal contenuto dei contenitori:
  `api.php?azione=oggetti_presi` fa il conto fra gli eventi `raccolta` e `posa` del registro. Dove
  stanno insieme oggetti dello stesso tipo e di nome diverso (le pozioni) `oggetti_N.json` porta il fotogramma (`f`), e
  sparisce proprio quello preso. Senza registro, o per ciò
  che si è preso prima dell'onda 4, la carta resta quella d'inizio partita.
  Gli oggetti sono dipinti nelle tessere: l'app li copre con la casella rifatta senza di loro (`dati/coperture.json`,
  piano `coperture`, chiesti solo se si è raccolto qualcosa). Si coprono 2.663 oggetti su 2.689; gli altri 26 restano
  dipinti, quasi tutti sedie con qualcuno seduto sopra, perché lì la casella rifatta non torna uguale alla tessera.
- **La guida del pellegrino** (onda 4, `guida.php`): «Il primo giorno a Britannia», undici voci scritte a mano in
  `dati/guida.json`, ognuna con la sua fonte, con «Mostratemelo» (`index.php?guida=<id>`) e con «Come ci arrivo»
  (`index.php?strada=guida:<id>`); «Quando vi perdete», tre
  gradini (una domanda, un indizio, la strada) da `api.php?azione=smarriti`, cioè dalle parole evidenziate e mai chieste,
  da `indizi.json` e da «Come ci arrivo». La domanda segue il ramo della partita in corso (ciò che si è chiesto dopo un
  salvataggio poi abbandonato non conta) e chiama per nome solo chi il nome ve l'ha detto: gli altri li descrive. Con lo spoiler «Nessuno» si ferma al primo gradino.
- **Caricamenti e caduti**: un caricamento (il tempo di gioco torna indietro, il contatore
  `caricamenti` di ScummVM cambia) non si racconta come gioco vero. Un compagno
  morto è «caduto in battaglia», non «lascia la compagnia»: lo dice il campo `caduti` di
  `vivo.json`. In ScummVM la caduta costa 5 di karma, nell'originale no.
- **Discesa nei sotterranei** (F6.9): quando fra due letture di `vivo.json` si fanno molti passi, il cronista
  riconosce la discesa dal solo stato d'arrivo, se il cambio di livello tiene le coordinate come una scala.
- **Agende dei personaggi** (F6.0, 8/10/2026): la Mappa, il Diario e i Personaggi mettono i PNG con una regola
  sola, `U6.Agenda` in `web/assets/comune.js`. È la regola dell'originale, che segue il giorno della settimana:
  a ogni cambio d'ora valgono le voci di
  quell'ora per tutti i giorni o per il giorno di oggi, e senza voce si resta dove si è. Così gli zingari viaggiano
  fra Yew, Trinsic e Britain, e Mandrake e Thindle cambiano posto secondo il giorno. Dalla F6.7 (14/10/2026) la nostra
  ScummVM segue la stessa regola (D40: `Actor::getScheduleDayPos`, `tools/README.md`). In ScummVM, come
  nell'originale, chi va al lavoro in un posto vicino alla compagnia ci
  arriva a piedi, comparendo poco fuori dalla vista (`studio/PROGETTO_F6.md` §3.8; riga `agende-arrivo` del Manuale).
- **Registro degli eventi** (F5.5, `registro.py`; formato e campi dei tipi in `studio/TELEMETRIA.md`): ScummVM
  (variabile `U6_TELEMETRIA`, più l'interruttore «Registro degli eventi» nelle opzioni di gioco)
  scrive gli eventi discreti in segmenti `SEG-<sessione>-<n>.jsonl` in
  `privato/telemetria/`. Il cronista li assorbe a ogni giro, prima dello stato e anche a gioco fermo: chiave unica
  (sessione del motore, progressivo), segmenti cancellati solo dopo il commit, quelli rotti in
  `privato/telemetria/scartati/`. La partita di un ramo (il tratto fra due caricamenti) la dice la testata del
  segmento (l'Avatar) insieme allo stato che il cronista ha scelto; un ramo nuovo aspetta al più 20 s uno stato che
  lo confermi, poi vale il nome (un Avatar mai visto resta orfano finché non compare la sua partita). La partita nuova del motore (il caricamento con
  `"nuova":1`: la partita nuova dal menu, «Riprendi il viaggio» senza salvataggi, Ctrl+L senza un ultimo salvataggio)
  è una campagna nuova: ScummVM la segnala già nel primo stato (`vivo.json` con `"nuova":1`, `sessione` e `ramo`), che
  apre una partita nuova anche se quella corrente è avanti meno di un'ora, salvo che sia vuota (allora la riprende);
  la partita che si lascia non riceve nulla della campagna nuova. A ogni
  caricamento il cronista rifà l'albero dei rami della partita: ciò che non sta sulla storia che si sta giocando è
  «abbandonato» (colonna `abbandonato` di eventi e rami: «la storia» e «tutto il vissuto», D2a). A partita finita e
  chiusa il grezzo va in `privato/archivio/partita-N.jsonl.gz` (D4a) e restano rami e aggregati. Dello stato
  arricchito il cronista tiene `aiuti` nell'impronta della partita (esclusa dai record di sempre, D6a), i contatori
  (`passi_mezzo`, `hic`, `secondi_combattimento`) come differenze nelle statistiche, `libro` in memoria e
  combattimento, solitario, vento, oggetto e stato dei membri nelle serie. Le pagine arrivano con la F5.6: dalla F5.6a la pagina Statistiche mostra tutti i riquadri, con le due letture,
  il confronto fra partite, la carriera e le esportazioni; i traguardi nuovi (255, con i nove delle botteghe della
  F6.6) sono tutti attivi: i quattro sospesi sono sbloccati il 1/12/2026.
  Le partite giocate prima del registro mostrano i contatori della F5.2 dove il registro non c'è.
- **Conversazioni, resoconti, indizi** (F5.6b): ScummVM scrive un file per ogni dialogo in `privato/conversazioni/`
  (testo italiano come lo si legge, parole evidenziate; §8 di `studio/TELEMETRIA.md`); il cronista le raccoglie con le
  «parole mai chieste» e a fine sessione scrive un resoconto con i bollettini delle battaglie. `dati/indizi.json` ha,
  per ognuno dei passi delle missioni (167 alla F5.6b, 184 dalla F6.4), dove si compie e tre indizi, verificati sui listati: il Diario li mostra in
  «Cosa fare adesso» secondo il livello di spoiler. Altre pagine: scheda della compagnia, calcolatore dei reagenti,
  avvisi (notifiche del browser solo con il consenso), esportazioni JSON e GeoJSON del Quaderno.
- **Diario nel gioco** (F5.7): il cronista tiene `privato/diario_gioco.txt` (le ultime 30 righe della cronaca e le
  missioni aperte con l'indizio di livello 1 secondo lo spoiler scelto nel sito; righe di 17 caratteri, ISO-8859-1,
  640; formato in §9 di `studio/TELEMETRIA.md`), e ScummVM lo mostra col tasto J nella pergamena dei messaggi, come i
  libri (comodità `diario_gioco`, spenta nella purista). Dall'onda 4 su un foglio largo, a parti, con l'ultima
  conversazione e le parole da chiedere (`studio/COMODITA.md`, «Onda 4 del motore»).
- **Il diario che ricorda** (onda 2 dell'audit del 15/12/2026; `diario_extra.py`, `web/assets/diario_extra.js`,
  `web/inc/api_diario.php`): ogni giorno di gioco il cronista compone una **voce di taverna** (memoria `voci`, una per
  livello di spoiler) da una parola evidenziata e mai chiesta, da un filo aperto, con «Prudente» anche dall'indizio
  vago e con «Tutto» da una missione non cominciata; il diario in gioco la mostra in cima, con i **quasi fatti** (i
  traguardi a soglia più vicini) e, nelle missioni aperte, i giorni di gioco da cui sono **ferme** e le parole mai
  chieste alla persona del passo dopo, quando lo spoiler la lascia nominare. Il Diario del sito ha le stesse tre cose
  in cima, la cronaca **in capitoli** (per sessione o per giorno di Britannia: titolo dalla riga più importante,
  resoconto e strofa del bardo) e i passi chiusi da **un'altra strada** barrati col loro ricordo (`escluso_se` ed
  `escluso_testo` del catalogo: 41 passi, fra scorciatoie e occasioni perdute come Michael ucciso prima del
  confronto).
- **I capitoli della storia** (onda 4, 23/12/2026; `storia.py`, `web/dati/capitoli.json`): la trama principale in nove
  capitoli, dal ritorno al Codex, ognuno con un'epigrafe presa alla lettera dal gioco e un racconto che dice la strada
  presa (con o senza Nystul, con o senza Sherry…). Si chiudono in qualunque ordine, quando la loro condizione `chiude` è
  vera; il numero romano è l'ordine in cui si sono chiusi. Un capitolo chiuso è una riga `capitolo` del diario («Si chiude
  un capitolo: Le otto rune.», rif `id/strade`), e basta: il racconto lo ricompongono i dati, così i ritocchi ai testi
  valgono anche per i capitoli già chiusi, e unioni, divisioni e rami lo trattano come ogni altra riga (caricato un
  salvataggio di prima, il capitolo si riapre; ricaricato quello di dopo, torna chiuso com'era). Il Diario ha in cima il
  pannello «La storia» (campo `storia` di `azione=diario_extra`); di ciò che manca il server manda, con «Nessuno»,
  soltanto che la storia continua, con «Prudente» quanti capitoli, con «Tutto» i titoli e che cosa fare. **La storia è la
  cornice, le sessioni stanno dentro**: la cronaca si divide anche «per capitoli della storia», e in ogni capitolo si
  leggono i titoli delle sessioni. Il diario in gioco ha la sezione `STORIA`, il bardo li canta, il resoconto di sessione
  li nomina, e il traguardo «La storia intera» li chiede tutti (condizioni nuove: `passo` {id, escluso} e `capitoli` {min}).
  **Un fatto che i dati non provano non si racconta**: ogni scelta fra strade guarda il momento di cui parla (`quando`: il
  passo che dice, per esempio la topolina *prima* della runa; `sempre` se il momento non conta; senza, la chiusura del
  capitolo) con le date dei passi, e se quel momento il diario non l'ha visto la scelta si tace. Una partita giocata, o
  finita, prima dei capitoli li riceve tutti insieme all'avvio del cronista, nell'ordine in cui si sono chiusi e con la
  dicitura «già compiuto»; finché il cronista non l'ha guardata il sito non mostra il pannello.
  Controllo: `strumenti/controlla_capitoli.py`.
- **«L'ultima volta…» e il taccuino delle parole** (onda 4; `storia.py`, formati in §11 e §12 di `studio/TELEMETRIA.md`):
  a ogni salvataggio il cronista scrive in `privato/ultima_volta.txt` dove eravate, che cosa avevate appena fatto e che cosa
  fare, com'era in quel momento; in `privato/taccuino_parole.txt`, per ogni persona, le parole da chiedere e già chieste.
  Li legge il motore. Il luogo è quello del nome proposto per il salvataggio (stesse aree delle città; i luoghi visitati e i
  traguardi restano ai loro dischi); fra le già chieste non ci sono congedi, mantra e risposte al quiz del Compendio.
- **La cronaca del Diario** (onda 3): ogni riga dice la data «in Britannia» e l'ora «reale»; le sue azioni stanno in un menu
  (tre punti a destra). Si disegna a pagine di 300 righe («Mostra le righe precedenti») e una riga nuova entra nel suo
  capitolo senza ridisegnare il resto: con 60.000 righe il primo disegno passa da minuti a 4 secondi. Le righe di un
  tratto annullato da un caricamento (`eventi.annullata`, che `azione=cronaca` manda in `annullate`) sono grigie, con
  «annullata», e si possono nascondere; «Tornate al salvataggio delle…» è il tipo `ramo` (filtro «Rami»). Un passo
  escluso non conta né fra i compiuti né fra quelli da fare, qui, nei Personaggi e nelle Virtù, e da solo non apre la sua
  missione. Con «Tutto» il prossimo passo è «Che cosa fare» (`da_fare` del catalogo); luogo e sintesi delle missioni
  crescono a strati (`strati`).
- **I rami nella cronaca** (onda 3, 23/12/2026): caricato un salvataggio più vecchio, il cronista scrive la riga `ramo`
  («Tornate al salvataggio delle 9:04 del 4 luglio 161.», rif `gm:MINUTI`), segna `eventi.annullata = 1` sulle righe del
  futuro abbandonato e sposta in `passi_annullati` e `traguardi_annullati` ciò che nel mondo caricato non è più vero;
  scorda anche gli incontri, i luoghi e gli oggetti nati solo lì (memoria `nascite`), che si raccontano di nuovo come la
  prima volta. Ricaricato un salvataggio di quel tratto, torna tutto. Con salvataggi nati prima del diario (una partita
  importata) il registro non sa di che tratto sono: passi e traguardi «già compiuto» riscritti a ogni caricamento dello
  stesso punto si uniscono alla prima registrazione, con la sua data e la sua riga (`unisci_ripetuti()`; una riga
  annotata dal giocatore non si toglie). Se dopo un caricamento lo stato tarda più di
  20 secondi (il gioco fermo) e il registro entra prima, la revisione ripassa quando lo stato arriva. L'albero è quello del registro
  (`registro.tagli_della_storia()`): senza registro non si annulla niente. Restano i contatori (tutto il vissuto), i
  traguardi di sessioni e ore, e ciò che precede il finale di una partita compiuta. Il diario nel gioco salta le righe
  annullate. Una «strada diversa» (`escluso_se`) vale solo se la missione ha già un passo compiuto.
- **La voce del cronista** (onda 3): le righe danno del «voi». Quelle già scritte al «tu» si riconoscono ancora; per
  riscriverle, a gioco chiuso, `python3 cronista.py --rivoce` (la prima volta copia la cronaca in
  `privato/cronaca.prima-del-voi.sqlite`).
- **Fogne, compagni, pacifici** (onda 3): alle Fogne si arriva scendendo, non passando accanto alla scala nel castello
  (`LUOGHI_DI_SOTTO`); chi è già nella compagnia non si «conosce»; uccidere chi non era un nemico e non aveva attaccato è
  un'`aggressione`, non una vittoria, e sta nella metrica `pacifici` (`studio/METRICHE.md`). Il karma non cambia:
  l'originale lo toglie solo se intervengono le guardie (`actor.lua`, `activate_city_guards()`).
- **Il canto al bivacco** (F6.7, 14/10/2026; D29, D30): il cronista compone una strofa sulle ultime imprese della
  partita (al più due, scelte per importanza, mai ripetute, mai le sconfitte né ciò che la Cronaca non racconta) e la
  scrive in `privato/canto_bivacco.txt` (righe di 17 caratteri, ISO-8859-1, 640; formato in §10 di
  `studio/TELEMETRIA.md`). In ScummVM il bardo della compagnia (Iolo, se no Gwenno o Leodon) la canta al bivacco, dopo
  la riga della guardia (comodità `canto_bardo`, spenta nella purista), e `vivo.json` dice quale strofa ha cantato;
  con la comodità spenta il cronista vede il bivacco dal contatore del riposo. Nei due casi la
  strofa entra nella Cronaca come riga `canto`, e il Diario la mostra col filtro «Canti».
- **La carta di Britannia** (F6.7, 14/10/2026; D42-D45): in ScummVM il tasto W, in superficie, apre la carta
  d'insieme che Origin ha disegnato (`WORLDMAP.BMP` del gioco, che l'originale non apre mai), con la compagnia che
  lampeggia e un mirino che dice i gradi come il sestante; la sfera di cristallo fa scegliere il punto sulla carta.
  È una comodità (`mappa_mondo`, spenta nella purista). Dall'onda 4 ha i nomi delle città e, con un secondo W, la pianta
  del luogo in cui si è, con porte e botteghe. Uso e prove in `studio/COMODITA.md`, «Carta di Britannia» e «Onda 4 del motore».
- **Le missioni della F6.1** (8/10/2026), nate dai dialoghi nuovi della mod (`studio/PROGETTO_F6.md` §3.1-§3.2):
  «Il silenzio di Matt» (`silenzio_matt`, sei passi: Anya, Tiberius, Kenneth, il coraggio di Ariana, la scena alla
  taverna fra le 19 e le 21, i grazie di Anya) e «Le rune restituite» (`rune_restituite`, due passi: la Runa
  dell'Onore riportata a Whitsaber, quella della Compassione ad Ariana; si apre alla prima restituzione). Quattro
  traguardi nuovi nel catalogo: «Musica nelle mani», «Promessa mantenuta», «In buone mani» (segreti) e «Parola
  d'onore». Una runa restituita non si perde: il passo `otto_rune` e i traguardi generali «La prima runa», «Metà del
  cammino» e «Le otto rune» contano le rune avute **almeno una volta** (condizione `posseduti`; il cronista unisce la
  memoria `oggetti`, quindi valgono anche le rune viste dalle partite di prima). Il cronista sa delle due rune
  anche dai bit dei dialoghi (`RUNE_DAI_FLAG` in `cronista.py`: Ariana
  bit 6 o 2, Whitsaber bit 4), così conta anche una runa presa e riportata fra due letture dello stato. Le voci di
  queste due missioni in `catalogo.json` e `indizi.json` le scrive `studio/_lavoro/f6/prove/f61/cronista/dati_f61.py`,
  che cita le righe dei listati di oggi.
- **Le reazioni della F6.2** (9/10/2026; «il mondo si accorge di te», `studio/PROGETTO_F6.md` §3.3): quattordici
  personaggi notano le imprese dell'Avatar con una battuta detta una volta sola (Lord British le otto rune e la lingua
  gargoyle, Geoffrey la meditazione all'altare, le città la loro runa…), e Lord British e Geoffrey richiamano chi ha il
  karma basso. Chi parla accende un bit «già detto» del suo byte dei flag. `web/dati/reazioni.json` dice per ogni
  reazione chi la dice, il bit, l'argomento, il riassunto, la riga di diario al «voi» e la battuta tradotta; R09 e R10
  di Anya stanno sullo stesso bit e le distingue il bit 5 di Ariana (`solo_se`); per il karma `si_rispegne` è il karma
  a cui il dialogo spegne di nuovo il bit (50 per Lord British, 30 per Geoffrey). Il cronista (`leggi_reazioni()`,
  `reazioni_di()`, in `confronta()`) riconosce una reazione dal bit che si accende e scrive una
  riga di tipo `reazione`; la memoria `reazioni` ricorda le sentite, così il karma che si rispegne e si riaccende non
  scrive una seconda riga, e dopo un caricamento la reazione entra senza riga. Nel sito: il Diario ha il tipo
  «Voci»; la scheda dei Personaggi «Ti ha parlato di…» (con «Nessuno» e «Prudente» solo le reazioni sentite, con
  «Tutto» anche le altre); gli Annali «Voci su di te», sentite sul totale; il catalogo i traguardi «Sulla bocca di
  tutti», «Le malelingue» e «Un gargoyle a corte» (segreti gli ultimi due); `api.php?azione=reazioni` le sentite di una
  partita. L'album non conta i bit «già detto» (`genera_album.py`, `bit_delle_reazioni()`). Dal 9/10/2026 anche la
  Mappa conosce il tipo: nella «via percorsa» una reazione ha la tessera delle «Voci» (`TIPI_EVENTO` di
  `web/assets/app.js`).
- **Le reazioni della F6.3** (9/10/2026; `studio/PROGETTO_F6.md` §3.3): altre quattordici battute, una volta sola,
  con lo stesso meccanismo. Skara Brae nota la fine della storia di Quenton: Marney, Marta e Gideon quando il
  fantasma ha trovato pace (bit 5 di Quenton), Yorl, Trenton e Stivius quando Michael è stato affrontato (bit 5 di
  Michael). I compagni parlano solo quando li si interroga: Dupre di Beh Lem nella compagnia, Iolo della lingua
  gargoyle, Shamino del fuoco fatuo con cui si è parlato (il bit 0 dello slot fisso 201), e tutti e
  tre del karma sotto 40 (il bit si rispegne a 50); Chuckles del cavallo Smith e del karma sotto 20 (il bit si
  rispegne a 30). Ora `web/dati/reazioni.json` ha 33 reazioni in 32 voci, gli Annali dicono «Voci su di voi» su 32,
  e nel catalogo c'è il quarto traguardo, «Skara Brae ricorda Quenton» (124 traguardi). Il cronista non cambia per
  le reazioni: legge `reazioni.json`.
- **Le reazioni della seconda metà** (lotto R4, onda 2 dell'audit del 15/12/2026): quindici battute, una volta sola,
  con lo stesso meccanismo. Della profezia letta da Mariah (il suo bit 6) parlano Lord British, Nystul, Geoffrey,
  Iolo, Shamino e Dupre; Lord British benedice la sacra missione (variabile 26); Iolo, Dupre e Shamino commentano la
  meditazione al santuario della loro virtù (Compassione, Onore, Spiritualità: il bit 0 dell'altare, che si azzera
  all'ottavo santuario) e Iolo le tre statue delle catacombe; Mariah sa che avete trovato Sin'Vraal; Valkadesh vede
  suo figlio Beh Lem nella compagnia; il Fabbricante di lenti giudica la Lente di Britannia; Gertan riconosce una
  pietra lunare. Due listati nuovi in `mod/converse` (`B070_Valkadesh`, `B071_Lensmaker`). Ora `reazioni.json` ha
  48 reazioni in 47 voci; le R4 non hanno traguardi. Le scrive `studio/_lavoro/onda2/dati_r4.py` (`--scrivi`).
- **Le reazioni dell'onda 4** (lotto R5, analisi del 22/12/2026): nove battute, una volta sola, con lo stesso
  meccanismo. Mariah (Onestà), Geoffrey (Valore), Jaana (Giustizia), Julia (Sacrificio) e Katrina (Umiltà) commentano la
  meditazione al santuario della loro virtù, come già Dupre, Shamino e Iolo; Nystul il Cubo del Vortice, Shamino le due
  lenti, Dupre l'Amuleto della Sottomissione, Iolo la mongolfiera montata. Il bit 0 degli altari si azzera all'ottavo
  santuario: chi vuole sentirli tutti e otto («Ognuno al suo santuario») parli al compagno dopo ogni meditazione. Tre
  listati nuovi in `mod/converse` (`A062_Jaana`, `A067_Julia`, `A097_Katrina`). Ora `reazioni.json` ha 57 reazioni in 56
  voci; fonti e battute le tiene al passo `strumenti/fasi/dati_r5.py`; prova `reazioni_dei_santuari` del banco.
- **La partita appena creata** (F6.3): la prima sessione di una partita nuova si apre con «Comincia il viaggio
  (motore).», le altre con «Riprendi il viaggio (motore).». La partita è nuova quando lo stato ha
  `"nuova":1`. Il cronista
  (`inizio_del_viaggio()`) scrive «Comincia» se il mondo viene da capo, il tempo di gioco è nei primi minuti
  dall'avvio e l'ultimo stato della partita non è dello stesso mondo: una sessione riaperta sulla stessa partita
  nuova si riprende.
  È solo la riga: la partita la scelgono le regole di sempre («Quale partita»).
- **Le piccole missioni della F6.4** (9/10/2026; `studio/PROGETTO_F6.md` §3.4 e §3.5): sei fili lasciati a metà da
  Origin, chiusi coi dialoghi della mod, diventano missioni secondarie del catalogo, dall'ordine 115: «La Colomba di
  Cove» (Lazeena e Artegal), «Troppo tardi?» (il Fabbricante gargoyle e le tre statue), «I fiori per Beyvin» (Manrel),
  «La carta di Nathaniel» (Sylaina e il tesoro di Hawkins), «Il demone del deserto» (de Hugh e Sin'Vraal), «Le due
  sorelle» (Karina e Penumbra). Ogni passo ha il suo indizio a tre livelli in `web/dati/indizi.json`: Manrel non nomina
  la runa né la cripta prima dell'esplicito, Karina segue la settimana degli zingari con `U6.Agenda`. Due traguardi
  nuovi, non segreti: «Fili ricuciti» (tutti e sei) e «Un cuore grande» (la prima elemosina di almeno 10 monete a
  Heftimus, l'obolo). Ora il catalogo ha 38 missioni con 184 passi, tutti con l'indizio, e 126 traguardi. Le condizioni
  sono bit, «tutte», «una» e oggetti, che il cronista conosceva già: il cronista non cambia. Due passi valgono col bit
  del nome **oppure** con quello della chiusura (`lazeena`, `karina`), perché la chiusura non chiede il nome; il tesoro
  di Sylaina vale con la tavola d'argento 389 nella compagnia o col mantello consegnato a Homer, come il dialogo.
  L'album conta dieci bit in più (310 coppie), e presenta ogni PNG come nella partita nuova: `genera_album.py` salta il
  ramo di un `IF` sul bit del PNG stesso, così l'artigiano gargoyle non si presenta già «tornato al lavoro».
- **I dati dell'onda 3** (22/12/2026). In `catalogo.json` ogni passo ha due testi: `testo`, al passato, per quando è
  fatto, e `da_fare`, all'imperativo, per quando è il prossimo (diario di gioco e «Cosa fare adesso»). Tredici missioni
  hanno la sintesi a strati: `luogo` e `sintesi` sono sicuri appena la missione comincia, `strati` aggiunge frasi (o
  cambia il luogo) quando il passo `dopo` è fatto, `luogo_tutto` e `sintesi_tutto` valgono con lo spoiler «Tutto». Ogni
  traguardo, anche del catalogo e fra i generali, ha `spoiler`: 0 niente, 1 un luogo o un fatto (con «Prudente» si vede
  solo il titolo), 2 di più (con «Prudente» non si vede). I traguardi del catalogo erano 140 (dall'onda 4 sono 151): fra i
  nuovi, sei tappe della storia, tre per le quindici reazioni della seconda metà del gioco e cinque battute che nessun
  bit registra (condizioni `chiesto` e `detto`, dalle conversazioni). A chi gioca si dà del voi (`traduzione/glossario.md`, «Registro»).
- **I difetti dell'originale corretti nella F6.5** (9/10/2026; `studio/PROGETTO_F6.md` §3.7): le cinque consegne che
  nell'originale lasciavano l'oggetto in una borsa (Sandy, Ephemerides, Pridgarm, Homer, Morchella) ora lo prendono anche da
  lì, e danno il premio solo se l'oggetto è passato; i sei guaritori fanno pagare la resurrezione anche a chi ha le
  monete; Charlotte compra la lana da tutta la compagnia; il nome di Mortude compare. Nel sito non cambiano i testi:
  missioni, passi e indizi valevano già sui bit che i dialoghi accendono dopo la consegna, e nessuna voce diceva di
  tirare fuori l'oggetto dalla borsa o che la resurrezione è gratis. Cambiano le **fonti** di 25 voci del catalogo e
  degli indizi, che citavano il `GIVE` dell'originale o righe spostate (le scrive `dati_f65.py`, sotto); l'album conta
  il bit del nome di Mortude (311 coppie); il Manuale, nel libro «La ScummVM italiana», ha le righe `consegne-borsa`,
  `qualita-oggetti` e `resurrezione` (dalla F6.5 anche la nostra ScummVM guarda la
  qualità degli oggetti nei dialoghi, come l'originale). Il cronista non cambia.
- **Le botteghe** (F6.6, 9-14/10/2026; `studio/PROGETTO_F6.md` §3.8, D35-D41): chi vende e chi compra, che cosa, a che
  prezzo e a che ore, per gli 83 personaggi che nei dialoghi muovono oro (Iolo no: divide l'oro della compagnia).
  `web/dati/botteghe.json` ha 83 botteghe con 450 voci, i 6 giri di denaro, 6 difetti di prezzo dell'originale, quattro
  voci di «che cosa non c'è» (addestratori, traghetti, prezzi legati al karma, Aiuto e Armageddon) e la prova P-B3. Lo
  scrive `strumenti/genera_botteghe.py`: esegue i listati di oggi (`mod/converse` prima di `src/converse`, come la
  build) con `../tools/u6interp.py` in una decina di mondi finti per lavoro (ricco, povero, solo, con la colletta, coi
  bit accesi, col karma alle soglie, con poco peso libero…) e ne ricava le voci; aggiunge i nomi italiani
  (`dati/nomi_oggetti.json`, `dati/incantesimi.json`), le voci dei menu dal `.po`, la città dall'album, le ore al banco
  dalle agende con la regola dell'originale e la scorta del PNG dal salvataggio del pacchetto (gli atti delle navi con la
  qualità); poi applica le correzioni scritte a mano in `manuale/botteghe_correzioni.json` (per 32 botteghe: 56 voci
  ritoccate o scritte, note, città e luoghi; e i difetti, «che cosa non c'è», la prova P-B3), ognuna con la fonte e
  l'impronta delle righe che cita. I giri non si
  scrivono a mano: si calcolano dai listini. Il formato del file sta nel docstring dello strumento. Le pagine usano una
  regola sola, `U6.Botteghe` in `web/assets/comune.js`, accanto a `U6.Agenda`: una bottega è aperta se il lavoro della
  voce d'agenda in vigore è quello giusto (la variabile 32 dei dialoghi); il
  bancone di Dr Cat è «chiuso secondo l'agenda» quando Taynith gli è vicina. Tre posti, senza voci nuove nella
  navigazione (D35 a):
  - il sesto libro del Manuale, «Botteghe» (`web/manuale.php`, `assets/manuale.js`): filtri per insegna e per città, la
    ricerca «dove compro…» col prezzo al pezzo più basso in cima, per ogni bottega le ore al banco, «adesso» e il
    listino; «Avete speso qui N monete» dal libro mastro; in fondo i giri e i difetti, «Che cosa
    non c'è» e le prove. Ancore `manuale.php#nN` (N il numero del PNG);
  - lo strato «Botteghe» della Mappa (`assets/app.js`, spento di serie): le insegne aperte o chiuse all'ora della carta,
    appese sopra il posto del banco (chi è chiuso, nel posto in cui riapre), e il popup («Alle 03:00: chiusa, apre alle
    8.»);
  - la sezione «Bottega» nella scheda dei Personaggi (`assets/personaggi.js`).

  Lo spoiler è per bottega e per voce (D38 a): con «Nessuno» chi non si è incontrato è «???», con l'insegna e la città
  e senza listino; con «Prudente» le voci legate a una missione (la catena della mongolfiera, il pezzo di mappa di
  Arturos, l'ottavo cerchio di Xiao, il libro di Snilwit…) mostrano il solo nome finché il passo non è compiuto; i
  giri, i difetti, i furti e la compagnia a pagamento si vedono solo con «Tutto» (D39 a: i giri restano nel gioco).
  Merci e prezzi stanno nei dialoghi. Le ore di chi ha l'agenda col
  giorno della settimana (zingari, Mandrake, Thindle) le pagine le calcolano con `U6.Agenda`.
  Il prezzo del libro di Dr Cat dipende dal peso: con molte monete addosso l'originale paga
  10 monete in più (P-B3, `traduzione/bug_originali.md`, «Le botteghe (F6.6)»). Il cronista non cambia. I nove
  traguardi delle botteghe sono in `web/dati/traguardi_nuovi.json` (`studio/traguardi_verificati.md` §7.1): sei
  contano acquisti, vendite, locande e oro speso del registro; gli altri sono «Lo sconto dei soci» (il bit 7 di Budo),
  «Il mercato di Britain» e «La flotta di Britannia».
- **Barra del Karma** in ScummVM: `gui/widgets/karma_bar.cpp`, cinque fasce, annuncio in
  pergamena al cambio di fascia (mai durante un dialogo).
- **Il cammino delle virtù e l'epilogo** (onda 2 dell'audit del 15/12/2026): la sezione «Virtù» (`web/virtu.php`,
  `assets/virtu.js`, `assets/css/pagine/virtu.css`) disegna due cerchi come il Libro dei Cerchi dei gargoyle: Verità,
  Amore e Coraggio con le otto virtù di Britannia, e Controllo, Passione e Diligenza con le otto dei gargoyle (coperto,
  senza nomi, finché la partita non arriva fra loro); dall'onda 3 sono pixel art, una tela a pixel di gioco col retino a
  quarti; ogni parte si accende quanto la sua virtù è compiuta, con le missioni, i passi, le rune, i santuari, i mantra, i traguardi, le
  «ombre» e il karma che `web/dati/virtu.json` le assegna (il karma dal cubo, metrica `karma`, per causa e per
  personaggio). Sotto, l'epilogo «Che ne è stato di Britannia»: una scheda per ogni filo della storia (Matt e Ariana, le
  rune restituite, Lazeena e Artegal, Quenton, Sin'Vraal e de Hugh, Homer, Elad, Karina, Beh Lem, l'artigiano, i
  gargoyle caduti, il karma, i compagni caduti…), con le varianti di `web/dati/epiloghi.json` (condizione → testo, e una
  battuta del gioco citata da `dialoghi.po`). Le valuta `web/inc/api_epilogo.php` (azione `epilogo` di `api.php`) su ciò
  che il cronista già scrive: flag dei dialoghi dello stato al finale (memoria `finale_stato`, onda 3; senza, l'ultimo), passi (anche «esclusi»), traguardi, oggetti, compagni,
  caduti (le righe «… cade in battaglia.» e la memoria `caduti`), il karma della serie alla riga del finale, i gargoyle
  abbattuti dalla compagnia (cubo `uccisioni` 362-363, `png_uccisi`). I testi partono dal server solo a finale visto, o
  in anteprima chiesta con lo spoiler «Tutto»; l'epilogo entra anche nella «Cronaca dell'Avatar» stampabile
  (`assets/epilogo.js`, `assets/css/epilogo.css`). Il cronista non cambia. Controllo: `strumenti/controlla_virtu.py`.
  Dall'**onda 4** le schede sono 34: in più la compagnia al Codex (chi c'era, dalla memoria `finale_stato`, ognuno con una
  battuta sua, e chi mancava), le due lenti, Mariah e la profezia, la giustizia di Yew, le due gilde, la famiglia di
  Stonegate, l'aeronauta, il Serpente d'Argento, il «Mago di Oz», la caccia di Chuckles, la torta, il libro di Snilwit e i
  fuochi fatui; «Il Codex e i due re» ha varianti con Beh Lem, senza compagni, col karma più basso e senza un gargoyle
  ucciso (quest'ultima solo se il registro copre la partita). Dove il gioco tace, la scheda lo dice. Nel cerchio dei
  gargoyle ogni nodo cita Il Libro dei Cerchi (`perche`, `perche_da`; `libri.json` 110) e ogni voce agganciata ha il suo
  `legami`: la battuta che dice perché sta lì, visibile solo a voce compiuta o con «Tutto». Il controllo prova ogni
  variante nuova nell'API e verifica le citazioni alla riga della fonte. Condizioni nuove di `epiloghi.json`:
  `compagnia_nota`, `da_soli`, `mancanti`, `mancanti_caduti`, `ucciso` {npc}, `gargoyle_nessuno`; il campo `battute` di una
  scheda dà a ognuno dei quindici compagni la sua frase. Dalla 0.11.0 `finale_stato` tiene anche `caduti` e `compagni`: chi
  era a terra al Codex non cambia se poi si torna a giocare un salvataggio di prima. Un finale più vecchio non li ha: i
  caduti si ricavano dalle righe del diario fino al finale, e di chi non si sa la scheda lo dice (`caduti_incerti`); se manca
  tutta la fotografia, la scheda della compagnia non c'è. **Chi avete ucciso non è vivo nella sua scheda**: ogni testo che
  nomina un personaggio dichiara in `vivi` chi dà per vivo (`[]` se nessuno), e se uno di loro è stato ucciso prima del
  finale vale il testo `ucciso`, dove `{perdita}` dice chi è morto e per mano di chi. Il controllo lo pretende da ogni scheda
  e prova ogni testo uccidendo uno per uno i suoi vivi. `riallinea_citazioni.py` riallinea rispetto all'ultimo commit: le
  citazioni non ancora in un commit, se `dialoghi.po` cambia, vanno corrette a mano (`controlla_virtu.py` le segnala).
- **Mappa viva** (onda 2 dell'audit del 15/12/2026): sulla Mappa il comando «Vicini» (tessera «Parla») apre «Chi è
  vicino»: le persone che, secondo le agende di `dati/personaggi.json` all'ora del gioco, stanno a meno di 32 passi
  dalla compagnia, con lo spoiler solo quelle già incontrate (le altre contate). In «Mostra» il velo della notte (un
  retino nero secondo la luce di `map_window.cpp`: giorno 6-18, alba e tramonto alle 5 e alle 19, notte ed eclissi;
  niente sottoterra), la via dell'ultima sessione e i traguardi sbloccati appuntati dove li si è presi, accesi di
  serie. Nella pagina Traguardi «Quasi fatti» in cima e il campo «Cerca» (`#q=`); negli Annali la nemesi e i danni
  subiti di ogni membro, e sulla curva dell'oro i segni dell'oro passato di mano nei dialoghi (azione `oro_eventi`,
  `web/inc/api_mappa.php`). Il resoconto di sessione nomina il compagno della sessione (`aggregati.Resoconto`, campo
  `compagno`; prova `compagno_della_sessione` del banco).
- **Collezioni e Cronologia di Britannia** (onda 4, analisi del 22/12/2026), nella Biblioteca. In cima a «I testi
  letti» cinque collezioni, una casella per pezzo: accesa e cliccabile se il testo è stato letto, in sagoma se no;
  ognuna ha un traguardo di `catalogo.json` con la condizione `conteggio` sulle `letture` `distinte` (rileggere non
  conta). Le «vie» sono sette: 41 e 42 sono botteghe di Paws. Il quarto libro, «Cronologia di Britannia», mette in ordine
  sette ere, coi libri che le raccontano e diciassette voci di chi se le ricorda, riconosciute nelle conversazioni come
  le canzoni (`inizio` e `fine`). La compone `inc/api_biblioteca.php` (campo `cronologia` dell'azione `biblioteca`) al
  livello di spoiler salvato: la pagina non scarica `dati/cronologia.json`, e una voce non sentita arriva senza le sue
  parole. Le note sui legami con gli altri Ultima stanno a parte, chiuse, e solo da «Prudente» in su. Alla Biblioteca
  portano il Diario (sotto la cronaca) e gli Annali («I testi letti»). Prove: `prova_biblioteca.py` e
  `collezioni_della_biblioteca` del banco.

## Rigenerare

    python3 strumenti/genera_tessere.py MAPPE web/tessere   # solo chi ha le mappe intere u6-map-level-N.png (lungo)
    python3 strumenti/genera_dati.py        # dopo ogni build del gioco tradotto
    python3 strumenti/genera_dati.py sprite # solo il foglio degli sprite (anche dopo un estrai_grafica.py che cambi le righe fisse di icone.png)
    python3 strumenti/genera_rune.py
    python3 strumenti/genera_manuale.py
    python3 strumenti/genera_album.py      # poi estrai_grafica.py: le figure dei Personaggi stanno in icone.png
    python3 strumenti/estrai_grafica.py    # grafica del gioco: dopo una build che tocca le forme tradotte
    python3 strumenti/genera_font.py && python3 strumenti/genera_lettura.py
    python3 cronista.py --scrivi-generali web/dati/traguardi_generali.json   # se cambiano i traguardi generali
    python3 strumenti/controlla_traguardi.py    # dopo ogni ritocco di web/dati/traguardi_nuovi.json
    python3 strumenti/genera_botteghe.py --controlla   # dopo ogni build che tocca un dialogo: esce con 0 se il listino torna
    python3 strumenti/genera_biblioteca.py             # dopo genera_dati.py o un ritocco dei dialoghi; --controlla per la sola verifica
    python3 strumenti/genera_botteghe.py               # riscrive web/dati/botteghe.json
    python3 strumenti/genera_strade.py                 # dopo genera_botteghe.py o un ritocco di manuale/stanze.json (tre secondi)
    python3 strumenti/genera_coperture.py              # se cambiano le tessere o gli oggetti (cinque secondi); --controlla per la sola verifica
    node strumenti/prova_strade.mjs                    # le prove delle strade (una ventina di secondi)
    python3 strumenti/prova_guida.py                   # dopo un ritocco a web/dati/guida.json, guida.php o inc/api_mappa.php
    ./pubblica.sh

`web/dati/catalogo.json` (missioni e traguardi dai dialoghi e dal motore) è frutto della lettura
completa dei listati: nasce dai file di `ricerca/` fusi e verificati (vedi `ricerca/revisione.md`);
va ritoccato a mano, non rigenerato. Lo stesso per `indizi.json` e `reazioni.json`. Fanno eccezione le **fonti** (il
campo `fonte`: le righe citate di `mod/converse`, `src/converse` e `traduzione/dialoghi.po`) e le **battute** delle
reazioni, per le voci delle fasi F6.1-F6.5 e dei lotti R4 (onda 2) e R5 (onda 4): le tengono al passo i generatori di
[`strumenti/fasi/`](strumenti/fasi/LEGGIMI.md), da rilanciare dopo ogni ritocco ai listati o al `.po` (le voci nuove
spostano le righe citate), poi l'album:

    python3 strumenti/fasi/tutti.py             # controlla: esce con 1 se una citazione è vecchia
    python3 strumenti/fasi/tutti.py --scrivi    # aggiorna catalogo.json, indizi.json e reazioni.json
    python3 strumenti/genera_album.py           # l'album toglie i bit di reazioni.json

Su un clone vogliono prima `python3 ../tools/u6it.py extract` (i listati dell'originale, dal gioco in `ul6/`). I testi, le
condizioni e i livelli di spoiler non li toccano: quelli si correggono nei JSON. Se una condizione del sito non è più
quella dei listati avvisano, e se una voce manca si fermano. `dati_f65.py` si ferma anche se un listato delle cinque
consegne non ha più la forma della F6.5 (`DELETE` dal portatore, controllo, premio dopo) o se nel sito compare una frase
vietata, come la consegna che lascia l'oggetto nella borsa o la resurrezione gratis; `dati_f64.py` se una parola che un
indizio fa scrivere non risponde alle chiavi italiane del `.po`.

Anche tre righe del Manuale (`manuale/scummvm.json`: `consegne-borsa`, `qualita-oggetti`, `resurrezione`) citano righe
dei listati e del motore: dopo un ritocco a quei listati, a
`scummvm-it/engines/ultima/nuvie/core/converse_interpret.cpp` o ad `actors/actor.cpp` vanno riviste, poi
`strumenti/genera_manuale.py`.

**Le botteghe** (F6.6). `strumenti/genera_botteghe.py` legge i listati (`mod/converse` prima di `src/converse`),
`traduzione/dialoghi.po`, `ul6/SAVEGAME` e `ul6/TILEFLAG` (la scorta dei PNG e i pesi) e, da `web/dati/`,
`personaggi.json` (nomi e agende), `nomi_oggetti.json`, `incantesimi.json`, `album.json` (la città), `luoghi.json` e
`catalogo.json` (i passi citati dalle correzioni). Quindi l'ordine, dopo una build che tocca un dialogo, è:
`genera_dati.py`, `fasi/tutti.py --scrivi`, `genera_album.py`, poi `genera_botteghe.py --controlla`. Il
controllo dice i listati cambiati da quando il file è stato scritto (ognuno ha la sua impronta), le correzioni a mano
che citano righe cambiate (da rileggere, poi `--impronte`) e le voci che cambierebbero; esce con 0 solo se tutto
torna. Una correzione che non trova più la sua voce ferma lo strumento anche senza `--controlla`, e non scrive nulla.
Riletto ciò che segnala, `genera_botteghe.py` riscrive `web/dati/botteghe.json`. Con la cache dell'interprete
(`~/.cache/u6mappa/botteghe`) ci mette pochi secondi; senza, o dopo un ritocco a `../tools/u6interp.py`, due-tre minuti
(`--senza-cache` per rifare tutto). `--mostra Anya,Budo` stampa il listino di alcune botteghe, `--uscita FILE` scrive
altrove per confrontare.

**Le strade** (onda 4). `strumenti/genera_strade.py` legge da `ul6/` la carta (`MAP`, `CHUNKS`), gli oggetti della
partita nuova (`LZOBJBLK`, `LZDNGBLK`) e i flag delle tessere (`TILEFLAG`), e rifà la regola del motore
(`Map::is_passable`, `ObjManager::is_passable`, `is_forced_passable`), quirk compresi. Il 23/12/2026 la griglia è stata
confrontata con ScummVM casella per casella (`map_can_put` sui sei livelli): nessuna differenza, tolto ciò che il
giocatore può aprire, spostare o calare. `prova_strade.mjs` ne tiene l'impronta: se cambia, il confronto va rifatto.

**Il banco del cronista.** Dopo un ritocco a `cronista.py`, `registro.py`, `telemetria.py`, `aggregati.py`,
`archivio.py` o `salvataggi.py`, ai dati di `web/dati/` o ai listati di `mod/converse`:

    python3 strumenti/banco_cronista.py                    # tutto: meno di un minuto; esce con 0 solo se tutto torna
    python3 strumenti/banco_cronista.py F6.7 rami_del_registro -v    # un gruppo, una prova; -v anche i controlli riusciti
    python3 strumenti/banco_cronista.py --elenco           # gruppi e prove
    python3 strumenti/banco_cronista.py --cronista ALTRO/cronista.py --web COPIA_DEL_SITO --tieni

Sono 153 prove in diciotto gruppi (90 fino al dicembre 2026): `storiche`, `F6.1`, `F6.2`, `F6.3`, `F6.3b`, `F6.4`, `F6.5`,
`F6.6`, `F6.7`, `F6.9`, `F6.10`, `F6.11`, `audit`, `onda1`, `onda2`, `diario`, `onda3` e `onda4`; i primi dodici sono (l'archivio delle schermate, le conversazioni e le parole mai chieste, i resoconti di sessione con i
bollettini, l'albo dei record). Lavora solo in una cartella temporanea (`--radice` per sceglierla, `--tieni` per non
cancellarla): non tocca il sito pubblicato né la configurazione di ScummVM. Una riga per prova, col dettaglio dei
controlli che non tornano, e in fondo il conto per gruppo. Legge anche `build/ul6` (o `ul6`) per i sotterranei e lancia
`genera_album.py --uscita` e `controlla_traguardi.py` (che vuole PIL) per due riscontri; la prova delle schermate vuole
PIL e numpy, come `archivio.py`.

`pubblica.sh` crea da sé la cartella del sito (`U6_SITO`, di serie `sito/` nel progetto). Se il sito lo serve un
server web con un utente suo (Apache: www-data), dà la cartella al gruppo `U6_GRUPPO` (di serie `www-data`) quando
il gruppo esiste e chi lancia ne fa parte.

## In locale

Dalla radice del progetto, col server integrato di PHP:

    mappa/pubblica.sh                  # prepara sito/
    ./avvia.sh                         # sito su http://127.0.0.1:8090/, browser e gioco insieme; il sito resta
                                       # acceso dopo il gioco, Ctrl+C lo spegne (U6_PORTA, U6_BROWSER=no)
    ./avvia.sh --rete                  # in più il leggio (leggio.php) per il telefono, sulla rete di casa: indirizzo,
                                       # chiave e codice QR escono nel terminale («Sicurezza»)

Al primo avvio conviene lanciare una volta il solo sito, `mappa/servi.sh 8090`, e chiuderlo con Ctrl+C: se a PHP
mancano dei moduli li scarica (serve la rete). `avvia.sh` lo aspetta finché `servi.sh` è vivo, al più due minuti
(e lo dice dopo cinque secondi); il registro del sito va in `privato/servi.log`: avvisi ed errori,
non le richieste riuscite; oltre 1 MB si ricomincia, e quello di prima resta in `servi.log.1`. Senza `curl` controlla il sito con
`python3`; se sulla porta risponde un'altra copia del sito (un'altra `U6_SITO`) lo dice.

oppure le parti una per una:

    mappa/servi.sh 8090                # il solo sito (server integrato di PHP, di serie sulla 8090; i moduli
                                       # mbstring, pdo_sqlite e gd che mancano li estrae in scummvm-dipendenze/php/)
    mappa/servi.sh 8090 --rete         # il sito e il leggio sulla rete di casa; se il sito è già acceso, solo la rete
    ./gioca.sh                         # il solo gioco col cronista

Così il sito risponde solo da questo computer (127.0.0.1); per la rete di casa, «Sicurezza».

Nel browser (onda 1 del 15/12/2026): senza nessuna partita Mappa e Diario mostrano il cartiglio «Il primo viaggio»
(come si parte, che cosa serve già); la Mappa si apre sull'ultima posizione nota della compagnia, con «Dal vivo» acceso
di serie e il segno dell'Avatar grigio a gioco spento. A scheda nascosta le pagine non interrogano il server, a gioco
spento lo fanno ogni 15 s. A gioco acceso, se il cronista non dà segni di vita (`privato/cronista.stato`, letto con
`api.php?azione=salute`, al più una volta al minuto), un avviso in basso a sinistra lo dice.
Dall'onda 3 (22/12/2026), a gioco acceso ogni pagina annuncia un traguardo sbloccato o un passo compiuto (`cronaca.novita` di
`api.php?azione=vivo`; si spegne nelle Preferenze); il piede delle pagine e le Preferenze dicono la versione del progetto
(`dati/versione.json`, scritto da `pubblica.sh`). `servi.sh` manda JS, CSS, JSON, pagine e risposte di `api.php` compressi: la
Mappa alla prima visita pesa 0,8 MB invece di 2.
La voce del sito è il «voi» ovunque; le regole della voce e i nomi delle cose sono in `studio/COMPONENTI.md` («La voce e i
nomi»).

## Sicurezza

- `privato/` e `inc/` negano ogni accesso diretto: con `servi.sh` li ferma l'instradatore (`inc/instrada.php`), con
  Apache i `.htaccess`. Il `web/.htaccess` del repository non chiede una password: chi pubblica il sito con Apache mette
  le sue regole (Basic Auth, percorsi) in `web/.htaccess.locale`, che git ignora e `pubblica.sh` copia al posto
  dell'altro.
- `servi.sh` ascolta solo su 127.0.0.1 e non ha una password: il sito intero non va aperto alla rete di casa. Per leggerlo
  tutto da un altro dispositivo serve un server web vero (Apache) con una password in `.htaccess.locale`; per il solo leggio
  c'è `--rete`, qui sotto. Un nome del server diverso
  da `localhost` riceve 421; quelli in più si dichiarano con `U6_HOST=nome1,nome2`, letta da `inc/sicurezza.php`.
- `api.php` accetta scritture solo con l'intestazione `X-Richiesta: u6mappa` (difesa CSRF),
  valida ogni campo, e legge la cronaca in sola lettura.
- CSP restrittiva: script solo dal sito, nessuna risorsa esterna.
- I processi di chi gioca non si fidano di `privato/appunti/` (scritto da Apache): niente link simbolici, file
  regolari, e del database si leggono solo tabelle vere con le colonne attese (niente viste o trigger).
- `pubblica.sh` di `privato/` copia solo il `.htaccess`: appunti, cronaca, schermate, ritratti e salvataggi non si toccano.
- Copie (spente dal 25/11/2026, il crontab è tolto; lo script si può lanciare a mano): ogni notte `../tools/backup.py` copia il progetto e anche `privato/` in `~/backup-u6` (la cronaca con l'API di SQLite, `appunti/` come byte senza seguire collegamenti). È sullo stesso disco: salva dagli errori, non da un guasto del disco. Come e cosa, e il ripristino: «Backup» in `../tools/README.md`.

**Il leggio sulla rete di casa** (onda 4, `--rete`). Spento di serie; acceso, apre una pagina sola, in sola lettura.

- `php -S` non va mai sulla rete: è fatto per lo sviluppo e legge il corpo di una richiesta prima che PHP possa rifiutarla
  (provato: una POST senza chiave con `Content-Length: 1000000000000` uccide un processo per «Out of memory», due spengono
  il server; quattro collegamenti lenti lo fermano). Resta su 127.0.0.1, e alla rete risponde il portiere `rete.py`.
- Il portiere ascolta su **un indirizzo solo**, privato e di questo computer (10/8, 172.16/12, 192.168/16; mai 0.0.0.0; le
  reti virtuali, le VPN e il modem del cellulare solo se scelti a mano: si riconoscono dal nome e da `/sys/class/net`),
  risponde solo alla stessa sottorete e non tocca router né firewall. Si chiude con chi l'ha lanciato, anche se muore di
  colpo o mentre il portiere sta ancora partendo (`--padre`), e chi l'ha lanciato spegne anche il sito.
- **La chiave** (80 bit, nuova a ogni avvio) esce solo nel terminale: non negli argomenti dei programmi, né nei registri. Si
  presenta una volta a `/?chiave=…` e diventa un cookie `HttpOnly`, `SameSite=Strict` con un gettone a caso legato
  all'indirizzo del dispositivo (24 ore, 16 dispositivi). Dopo cinque chiavi sbagliate, da quel dispositivo per un minuto
  (poi due, fino a quindici) entra soltanto quella giusta: rifiutare anche lei non la proteggerebbe di più, e una pagina
  ostile aperta sul telefono, sbagliandola apposta, lo chiuderebbe fuori. Nel terminale chi sbaglia ha sei righe in tutto,
  poi si conta: il codice QR non deve scorrere via.
- **La lista chiusa**: GET e HEAD, senza corpo, e solo `/leggio.php`, `/api.php?azione=leggio` esatta, i file della pagina e
  le tessere. Sta due volte, in `rete.py` (`STATICI`) e in `inc/sicurezza.php` (`u6_rete_ammesso()`): il portiere aggiunge
  `X-U6-Rete: 1` e con quella anche PHP nega il resto e lo conferma; senza la conferma (un sito pubblicato prima) il
  portiere non inoltra niente. Chi aggiunge un file al leggio aggiorna tutt'e due: `strumenti/prova_rete.py` le confronta.
- `Host` dev'essere l'indirizzo mostrato, alla lettera (421: DNS rebinding); una `Origin` diversa riceve 403 e nessuna
  risposta ha CORS. Nessuna intestazione del dispositivo arriva a PHP, `X-Forwarded-*` comprese.
- Limiti: 8 KB di intestazioni in 5 secondi, 12 collegamenti per dispositivo e 40 in tutto, 2 richieste per volta a PHP. Chi
  non ha dato la chiave ha posti suoi, 4 per indirizzo e 16 in tutto: da quanti indirizzi vuole, non prende quelli degli altri.
- `inc/api_leggio.php` applica il livello di spoiler sul server (appunti illeggibili: 503, non il livello di serie) e non
  manda appunti, disegni, conversazioni o percorsi di file: solo ciò che la pagina mostra. Vale per la risposta, non per le
  immagini: i quadri della carta e i ritratti del gioco un dispositivo con la chiave li può scaricare tutti, a ogni livello,
  e con «Nessuno» il velo sulla carta lo disegna la pagina.
- **Che cosa resta scoperto**: HTTP è in chiaro. Chi è nella rete e intercetta il traffico legge ciò che passa e, prendendo
  chiave o cookie e fingendosi quel dispositivo, può leggere il leggio finché resta acceso; non può scrivere né vedere altro.
  I browser mandano i cookie a tutte le porte di un indirizzo: un altro servizio web dello stesso computer riceve anche
  questo gettone. Chi è nella rete, tenendo occupati i 16 posti di chi non ha la chiave, può impedire a un dispositivo
  **nuovo** di entrare finché insiste; quelli già entrati continuano a leggere. E se `avvia.sh` muore di colpo (`kill -9`)
  sito e rete si spengono, ma il gioco resta aperto, apposta: chiuderlo farebbe perdere la partita.

## Limiti noti

- Il «Salvataggio Originale» (slot 1 di ScummVM) è il salvataggio del pacchetto (`build/ul6/SAVEGAME`) ed è
  **protetto**: nelle
  finestre dei salvataggi non ha Salva né Elimina, un salvataggio nuovo va nello slot 2 o dopo, e ogni altra strada
  (un salvataggio rapido legato allo slot 1, un vecchio salvataggio di ScummVM rimasto nello slot) risponde
  «Autorizzazione di scrittura negata (Salvataggio Originale)». Si carica anche dal launcher. Un salvataggio di ScummVM
  fatto nello slot 1 prima della F6.8 nasconde il Salvataggio Originale finché non lo si elimina (da Carica, dove
  Elimina resta acceso). ScummVM non scrive mai `SAVEGAME` (`../tools/README.md`, «ScummVM»; riga
  `salvataggio-originale` del Manuale; prove in `studio/_lavoro/f6/prove/f68/motore-b/LEGGIMI.txt` e
  `f68/col-scummvm/`). A ogni caricamento, anche dei suoi salvataggi, Nuvie manda i personaggi
  al posto dell'agenda (riga `agende-giorno` del Manuale), dà agli oggetti degli inventari di tutti gli attori
  il bit «si può prendere senza rubare» e alle uova il bit «invisibile».
- Indice dei salvataggi: sotto terra, una casella che nessun ingresso di `dati/ingressi.json` raggiunge, né a piedi
  né con l'acqua, resta senza luogo (in una prova su 2000 caselle a caso dei livelli 1-4, 287).
- ScummVM: un personaggio lontano che va al lavoro in un posto vicino alla compagnia ci arriva, come nell'originale,
  ma con tempi diversi: compare più vicino (otto caselle invece di una quindicina) e cammina una casella al minuto
  (nell'originale fino a tre). Ariana, aspettata in taverna, è al suo posto verso le 19:25 invece che alle 19:14: la
  scena con Matt si può avere fino alle 21. Fino alla F6.7 non arrivava affatto finché il posto restava nella
  finestra della mappa (`manuale/scummvm.json`, riga `agende-arrivo`; `studio/PROGETTO_F6.md` §3.8).
- ScummVM: al caricamento di un salvataggio i personaggi vanno al posto dell'agenda in vigore, ricavato dall'agenda;
  l'originale li lascia dove li ha trovati il salvataggio fino all'ora dopo (riga `agende-giorno`).
- Botteghe (F6.6): la tabella del libro di Dr Cat secondo il peso libero
  è calcolata con le regole di ScummVM; nell'originale, con molte monete addosso, si prendono 10 monete in più (P-B3).
- «Dividi da qui» ricostruisce dal diario ciò che può; passi a piedi, esperienza guadagnata e
  riposi restano alla partita di partenza. Una divisione non annulla un'unione precedente.
- Registro: un ramo nuovo arrivato senza uno stato (arretrati, cronista fermo) va alla partita per il solo nome
  dell'Avatar, e fra due campagne con lo stesso nome per il tempo di gioco; `aiuti` di vivo.json è del motore, quindi
  un cronista riavviato su un motore che ha già barato non sa a quale partita darlo (lo danno esatti gli eventi
  `trucco` della coda). Il padre di un ramo è il salvataggio caricato solo se è stato fatto con il registro acceso
  (evento `salvataggio` con gli stessi minuti di gioco e lo stesso slot: `registro.py`,
  `legge_salvataggio`); se no si taglia per tempo di gioco.
