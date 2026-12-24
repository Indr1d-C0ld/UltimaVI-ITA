# Ultima VI in italiano

Traduzione italiana completa di **Ultima VI: The False Prophet** (Origin Systems, 1990), che si gioca con una
ScummVM modificata. Accanto al gioco c'è un **compagno di viaggio**, un sito che segue la partita dal vivo: mappa di
Britannia con la posizione della compagnia e la strada per arrivare dove volete, la storia raccontata in nove capitoli,
38 missioni, 436 traguardi, una guida per il primo giorno, album dei personaggi, il cammino delle virtù con l'epilogo «Che
ne è stato di Britannia», la biblioteca dei testi letti, manuale e Compendio tradotti, bestiario, incantesimi e
statistiche. Si può tenere aperto anche sul telefono, accanto al gioco.

<p align="center">
  <img src="docs/immagini/zingara.png" width="640" alt="La zingara della creazione del personaggio, in italiano">
</p>

> Progetto amatoriale, senza legami con Origin Systems o Electronic Arts. Per giocare serve una copia originale
> di Ultima VI (per esempio quella venduta da GOG).

## Che cosa c'è

- **Tutto il testo del gioco tradotto**: i dialoghi dei 200 personaggi (circa 11.000 voci), i nomi degli oggetti,
  i libri e i cartelli, l'introduzione, la creazione del personaggio, il finale, l'interfaccia e i menu.
- **Lettere accentate** (à è é ì ò ù) disegnate nel font del gioco, nella pergamena dei dialoghi e nei menu.
- **Parole chiave in italiano**: ai personaggi si chiede «nome», «lavoro», «addio»; le chiavi inglesi
  originali restano valide.
- **Correzioni dei difetti dell'originale** nei dialoghi e nelle missioni, ognuna documentata
  (`traduzione/bug_originali.md`), e dei difetti di Nuvie (il vento che cambiava al salvataggio, cadute all'uscita).
- **Il mondo si accorge di voi**: 57 battute nuove, dette una volta sola, con cui i personaggi reagiscono alle vostre
  imprese, dalla prima runa fino alla profezia del Falso Profeta e alle catacombe; ognuno degli otto compagni ha la sua
  dopo la meditazione al santuario della propria virtù.
- **Comodità facoltative**, tutte spegnibili con un pulsante («Modalità purista»):
  - dispensa sicura al bivacco (con il nome di chi vi ha prestato il cibo), portachiavi di compagnia, reagenti dai
    compagni, anche contati nel libro di magia, che dice quali reagenti mancano;
  - carta di Britannia (W) con i nomi delle città, le pietre lunari spostate e quella a cui portano ora i portali; un altro
    W apre la pianta del luogo in cui siete, con porte e botteghe, senza svelare le stanze segrete;
  - diario nel gioco (J) con i capitoli della storia, le missioni aperte, i traguardi quasi fatti, l'ultima conversazione, le
    parole ancora da chiedere a ogni personaggio e l'ultimo canto del bardo; libri e diario si leggono su un foglio largo;
  - riprendendo una partita, «L'ultima volta…»: dove eravate, che cosa avevate fatto, che cosa fare;
  - i nomi dei comandi sotto il mouse, un segno accanto ai punti vita di chi è avvelenato o in fin di vita, i salvataggi col
    nome del luogo e la data del gioco, F11 per salvare subito e F12 per ricaricare;
  - il bardo che al bivacco canta le vostre imprese, la barra del karma, un segno sull'eroe in combattimento e altre;
  - **schermo largo 16:9** (spento di serie): la mappa a tutta altezza, 20 caselle per 17, e la pergamena più lunga.
- **«Riprendi il viaggio» riprende davvero**: propone l'ultimo salvataggio con nome, giorno e ora, e lascia sceglierne
  un altro o quello originale.
- **Il vostro eroe di Ultima IV o di Ultima V**: «Trasferisci un eroe», una voce che in ScummVM non faceva nulla, porta in
  Ultima VI il personaggio di una vecchia partita con le regole dell'originale. I salvataggi di Ultima IV fatti con ScummVM
  li trova da sola; per gli altri si sceglie il file (`PARTY.SAV`, `SAVED.GAM`).
- **Uno schermo a modo**: il 4:3 di un tempo, nitido e centrato, alla grandezza della finestra o a schermo intero
  (Alt+Invio, o `./gioca.sh --fullscreen`); le Opzioni video restano da una volta all'altra.
- **Gamepad**: la croce cammina, i pulsanti danno i comandi più usati, la levetta muove il puntatore.
- **ScummVM 2.9.0 modificata** (`tools/scummvm-it.patch`, 145 file): riconosce la versione italiana, usa le
  tabelle della traduzione, scrive lo stato della partita e un registro degli eventi per il sito, in modo atomico
  anche a disco pieno.

| | |
|---|---|
| ![Un dialogo con Dupre](docs/immagini/dialogo.png) | ![L'ultima volta, alla ripresa di una partita](docs/immagini/gioco-ultima-volta.png) |
| Un dialogo: la parola chiave si scrive in italiano | «L'ultima volta…», quando si riprende una partita |
| ![La carta di Britannia, tasto W](docs/immagini/carta.png) | ![La pianta del castello di Britain](docs/immagini/gioco-pianta.png) |
| La carta di Britannia (tasto W), con le città e dove siete | La pianta del luogo (ancora W), con le porte |
| ![Il diario nel gioco, tasto J](docs/immagini/diario.png) | ![Le parole da chiedere a ogni personaggio](docs/immagini/gioco-parole.png) |
| Il diario nel gioco (tasto J) su un foglio largo | Le parole già chieste e quelle da chiedere |
| ![Un libro aperto](docs/immagini/gioco-libro.png) | ![Le Comodità](docs/immagini/comodita.png) |
| Un libro si legge a due colonne | Le Comodità, spegnibili una per una |
| ![Il bardo canta al bivacco](docs/immagini/gioco-bivacco-canto.png) | ![Il libro di magia dice quali reagenti mancano](docs/immagini/gioco-libro-reagenti.png) |
| Al bivacco Iolo canta le imprese del giorno | Il libro di magia dice quali reagenti mancano e li prende dai compagni |
| ![Trasferisci un eroe: la scelta della partita](docs/immagini/trasferisci-scelta.png) | ![Trasferisci un eroe: il confronto](docs/immagini/trasferisci-confronto.png) |
| «Trasferisci un eroe»: le partite di Ultima IV trovate, o un file | L'eroe di prima accanto a quello di Ultima VI |

## Il compagno di viaggio

Accanto al gioco c'è «Britannia, compagno di viaggio»: un sito in PHP da servire in locale. Il **cronista**
(`mappa/cronista.py`) lo aggiorna mentre si gioca; se smette di rispondere, il sito lo dice. Tre livelli di spoiler
valgono per tutto il sito: «Nessuno», «Prudente» (di serie: i passi da compiere si scoprono uno alla volta) e
«Tutto». Alla prima visita, senza partita, il cartiglio «Il primo viaggio» spiega come cominciare.

| Pagina | Che cosa contiene |
|---|---|
| **Mappa** | tutta Britannia, sotterranei compresi, aperta dove sta la compagnia, che si muove dal vivo; chi è vicino adesso secondo le agende, il velo della notte secondo l'ora di gioco, la via dell'ultima sessione, un ankh dove avete preso ogni traguardo; **«Come ci arrivo»**, la strada a piedi da dove siete a un luogo, una bottega, una persona o il passo del momento, disegnata e raccontata (porte, ponti levatoi, scale, e la barca quando serve); da vicino le porte d'ingresso, le insegne con l'orario e le stanze; ciò che avete raccolto sparisce, e al suo posto si vede il pavimento; orari dei personaggi, libri e cartelli; appunti e disegni sopra la carta |
| **Diario di viaggio** | la cronaca della partita, scritta dagli eventi del gioco (dialoghi, oggetti, bivacchi, sotterranei) e divisa in capitoli; «La storia», la trama principale in nove capitoli che si chiudono giocando, ognuno con un'epigrafe del gioco e il racconto della strada che avete preso; il resoconto di ogni sessione e la strofa del bardo; 38 missioni in 192 passi, le strade diverse che avete preso al posto di quelle previste, i traguardi quasi fatti, le missioni ferme, le domande mai fatte ai personaggi e ogni giorno una voce di taverna |
| **Traguardi** | 436 traguardi in 15 categorie (missioni, viaggi, sotterranei, incontri, virtù, magia, combattimento e bestiario, segreti, sfide…), con i quasi fatti in cima, la ricerca e le otto rune delle virtù |
| **Virtù** | il cammino delle virtù: i cerchi di Britannia (Verità, Amore, Coraggio e le otto virtù) e dei gargoyle (Controllo, Passione, Diligenza), che si colorano con rune, santuari, mantra, missioni e karma, e dicono perché, con le parole del Libro dei Cerchi e di chi quei principi li vive; a finale visto, l'epilogo «Che ne è stato di Britannia», trentaquattro schede, una per ogni filo annodato o lasciato |
| **Personaggi** | l'album dei 186 abitanti di Britannia, che si svela man mano che li si incontra: per ciascuno agenda, primo incontro, missioni e conversazioni; la scheda di ogni compagno |
| **Guida** | «Il primo giorno a Britannia» in undici voci senza spoiler (i comandi, la vostra stanza, leva e argano, botteghe, riposo, parole chiave, libro di magia), ognuna col suo punto sulla Mappa; e «Quando vi perdete»: una domanda, poi un indizio, poi la strada |
| **Manuale** | sei libri su uno scaffale: il Compendio tradotto pagina per pagina con la scansione dell'originale (e l'inglese a fronte, se si vuole), il manuale d'uso, il bestiario, le domande del Compendio, «La ScummVM italiana» e il listino delle 83 botteghe |
| **Incantesimi** | il libro di magia, un Cerchio per pagina, con sillabe, reagenti ed effetti; l'elenco completo e i reagenti |
| **Biblioteca** | i libri, le pergamene e le lapidi del gioco, leggibili qui dopo averli letti in gioco (rune e scrittura gargoyle comprese); il taccuino dei mantra e delle parole gargoyle sentite; il canzoniere con le canzoni dei personaggi e le strofe del bardo; cinque collezioni da completare (le lapidi di Beth, la Galleria, le Cripte, le vie, gli scaffali del Lycaeum); la «Cronologia di Britannia», le ere del mondo nei libri e nelle parole di chi se le ricorda, con le note sugli altri Ultima a parte |
| **Annali** | statistiche, record e battaglie della partita o di tutta la carriera; per ogni compagno colpi, cadute e la sua nemesi; la curva dell'oro con le compere e le vendite; la «Cronaca dell'Avatar» da stampare, con l'epilogo |
| **Archivio** | le schermate scattate in gioco (Alt+S) e i salvataggi, con il confronto fra due |
| **Quaderno** | tutti gli appunti, con tag, ricerca ed esportazione |
| **Leggio** | una pagina sola per il telefono o il tablet appoggiato accanto allo schermo, che si aggiorna da sé: dove siete con la carta intorno, l'ora e le lune, i punti vita della compagnia, che cosa fare, chi è vicino, le parole da chiedere a chi vi parla, i traguardi appena presi ([come si apre dal telefono](#il-telefono-accanto-al-gioco)) |

![«Come ci arrivo»: la strada da Cove a una bottega di Britain](docs/immagini/sito-strada.png)

*«Come ci arrivo»: la strada da Cove all'emporio di Efram, disegnata sulla Mappa e raccontata tappa per tappa.*

| | |
|---|---|
| ![Il Diario di viaggio](docs/immagini/sito-diario.png) | ![La storia in capitoli](docs/immagini/sito-diario-capitoli.png) |
| Diario: voce di taverna, traguardi quasi fatti, missioni ferme | La storia in nove capitoli, con la strada che avete preso |
| ![La guida del pellegrino](docs/immagini/sito-guida.png) | ![La Mappa a Britain](docs/immagini/sito-mappa.png) |
| Guida: il primo giorno a Britannia, senza spoiler | Mappa: la compagnia dal vivo e i luoghi |
| ![Il cammino delle virtù](docs/immagini/sito-virtu.png) | ![L'epilogo «Che ne è stato di Britannia»](docs/immagini/sito-epilogo.png) |
| Virtù: il secondo cerchio resta coperto finché non lo si incontra | L'epilogo (qui in anteprima, con lo spoiler «Tutto») |
| ![La Biblioteca e le collezioni](docs/immagini/sito-biblioteca.png) | ![La Cronologia di Britannia](docs/immagini/sito-cronologia.png) |
| Biblioteca: i testi letti e le collezioni | La Cronologia di Britannia |
| ![Il taccuino dei mantra](docs/immagini/sito-taccuino.png) | ![Gli Annali: i compagni e la nemesi](docs/immagini/sito-annali-compagni.png) |
| Il taccuino dei mantra sentiti | Annali: ogni compagno con la sua nemesi |
| ![La pagina Traguardi](docs/immagini/sito-traguardi.png) | ![L'album dei Personaggi](docs/immagini/sito-personaggi.png) |
| Traguardi: 436 in 15 categorie | Personaggi: l'album degli abitanti di Britannia |
| ![Il Compendio tradotto con la scansione](docs/immagini/sito-compendio.png) | ![Il Bestiario](docs/immagini/sito-bestiario.png) |
| Manuale: il Compendio con la scansione dell'originale | Manuale: il bestiario |
| ![Il ricettario degli incantesimi](docs/immagini/sito-incantesimi.png) | ![Il menu di gioco in italiano](docs/immagini/menu.png) |
| Incantesimi: il libro di magia, un Cerchio per pagina | Il menu di gioco (Esc), con le Comodità |

<p align="center">
  <img src="docs/immagini/sito-leggio.png" width="320" alt="Il Leggio, la pagina per il telefono accanto al gioco"><br>
  <em>Il Leggio, sul telefono accanto allo schermo</em>
</p>

## Come si prepara

Serve Linux su x86_64: Debian 13 (dove è provato) o una sua derivata, perché lo script che compila ScummVM usa
`apt-get` e `dpkg`. Per i primi passi servono la rete e circa 1,5 GB di spazio (ScummVM compilata ne occupa
900 MB). Il progetto non deve stare in una cartella con spazi nel nome.

0. **I pacchetti**, una volta sola, con i permessi di amministratore:

   ```bash
   sudo apt install git build-essential python3 python3-pil php-cli php-mbstring php-sqlite3 php-gd libsdl2-2.0-0 rsync curl
   ```

   Facoltativi: `innoextract` (per tirare fuori il gioco dall'installatore di GOG, passo 1), `xdg-utils` (apre il
   browser da solo), `python3-numpy` (le schermate dell'Archivio riportate a 320×200), `python3-fonttools` e
   `fonts-urw-base35` (solo per rigenerare i font del sito).
   Senza permessi di amministratore si va avanti lo stesso se ci sono già `git`, `g++`, `make`, Python 3 con
   Pillow, `php-cli`, `rsync` e le librerie `libsdl2-2.0-0`, `libfreetype6`, `libpng16-16`, `zlib1g`, `libonig5` e
   `libgd3`: le librerie di sviluppo che mancano le scarica `tools/compila_scummvm.sh` nella cartella del progetto,
   e i moduli di PHP che mancano `mappa/servi.sh`.

   Poi il progetto:

   ```bash
   git clone https://github.com/Indr1d-C0ld/UltimaVI-ITA.git ultima6
   ```

   ```bash
   cd ultima6
   ```

**In un comando.** Da qui in poi fa tutto `tools/prepara.sh`: prende il gioco dalla cartella dove GOG l'ha installato
(o dall'installatore, con `innoextract`), scarica e compila ScummVM con la patch, costruisce il gioco tradotto e il
sito. I passi già fatti si saltano, quindi se si ferma si risolve ciò che dice e lo si rilancia. Se il gioco è già in
`ul6/`, senza `--gioco`:

```bash
tools/prepara.sh --gioco "/percorso/della/cartella/di/Ultima VI"
```

Poi si gioca (passo 5). I passi da 1 a 4 sono quello che fa lo script, per chi vuole farli a mano:

1. **Il gioco originale** in `ul6/`: la versione 4.5 inglese per DOS, quella venduta da GOG. Dall'installatore di
   GOG i file si tirano fuori con `innoextract` (o si prendono dalla cartella dove GOG ha installato il gioco):
   in `ul6/` va il contenuto della cartella del gioco, quella con `GAME.EXE`, `CONVERSE.A` e `MAP`. I nomi devono
   essere in MAIUSCOLO, come nell'originale. Questa cartella non viene mai modificata. Controllo:

   ```bash
   md5sum ul6/CONVERSE.A
   ```

   deve dare `cf65b2931d1bc89abcd06bce614aa495` (il file è di 162615 byte). Gli altri file li controlla
   `tools/u6it.py` da sé, e se non sono quelli giusti dice quale.

2. **ScummVM**: i sorgenti di ScummVM 2.9.0 in `scummvm-it/`, la patch, la compilazione (qualche minuto) e
   l'archivio dei dati del motore con i nostri script Lua.

   ```bash
   git clone --branch v2.9.0 --depth 1 https://github.com/scummvm/scummvm.git scummvm-it
   ```

   ```bash
   git -C scummvm-it apply ../tools/scummvm-it.patch
   ```

   ```bash
   tools/compila_scummvm.sh
   ```

   ```bash
   python3 tools/ultima_dat.py
   ```

3. **Il gioco tradotto**, in `build/ul6/`:

   ```bash
   python3 tools/u6it.py build
   ```

4. **Il sito**, nella cartella `sito/` (o in quella di `U6_SITO`). Le tessere della Mappa sono nel repository, in
   `mappa/web/tessere/`. Va rifatto dopo ogni aggiornamento che tocca `mappa/web/`:

   ```bash
   mappa/pubblica.sh
   ```

   La prima volta conviene accendere il solo sito, che scarica i moduli di PHP se mancano (serve la rete), e
   spegnerlo con Ctrl+C quando dice di essere in ascolto:

   ```bash
   mappa/servi.sh 8090
   ```

5. **Gioca**. Questo comando accende il sito su http://127.0.0.1:8090/, lo apre nel browser e avvia il gioco con
   il cronista che lo aggiorna:

   ```bash
   ./avvia.sh
   ```

   Il sito resta acceso anche dopo che il gioco si chiude, per rileggere il diario: si spegne con Ctrl+C nel
   terminale (che chiude anche il gioco, se è ancora aperto, e lascia al cronista il tempo di scrivere tutto).
   Il sito risponde solo da questo computer (127.0.0.1; per il telefono c'è [`--rete`](#il-telefono-accanto-al-gioco)), e i dati privati della partita non si scaricano. Se la porta è occupata se ne sceglie un'altra (`U6_PORTA=8091 ./avvia.sh`); `U6_BROWSER=no` non apre il
   browser. Le parti si possono anche avviare separatamente: `mappa/servi.sh 8090` per il solo sito, `./gioca.sh` per
   il solo gioco (il cronista scrive il diario anche a sito spento).

   Salvataggi e impostazioni di questa ScummVM stanno in una cartella loro, `~/.local/share/ultima6-ita/` (un'altra:
   `U6_DATI=cartella ./gioca.sh`). Al primo avvio vi si copiano i salvataggi di prima, che restano anche dov'erano.

6. Se vuoi, crea un collegamento sul desktop e nel menu dei giochi, con la sua icona (l'ankh d'oro col
   tricolore). Lancia `avvia.sh` in un terminale; `--togli` lo rimuove.

   ```bash
   tools/crea_collegamento.sh
   ```

I dettagli sono in [`tools/README.md`](tools/README.md) (traduzione, build, ScummVM) e in
[`mappa/LEGGIMI.md`](mappa/LEGGIMI.md) (sito e cronista).

### Il telefono accanto al gioco

Il **Leggio** è una pagina del sito fatta per restare accesa su un telefono o su un tablet mentre si gioca: non è un'app,
basta il browser. Di serie il sito non risponde a nessun altro dispositivo; per aprire quella pagina, e solo quella, alla
rete di casa:

```bash
./avvia.sh --rete
```

Il terminale mostra un codice QR, un indirizzo e una chiave: inquadra il codice col telefono, collegato alla stessa rete.
La chiave è nuova a ogni avvio, si usa una volta per dispositivo e poi sparisce dall'indirizzo della pagina. Dopo cinque
chiavi sbagliate si aspetta, ma quella giusta entra sempre.

- **Il collegamento è HTTP in chiaro**: chi è nella stessa rete e sa intercettare il traffico può leggere ciò che passa,
  chiave compresa. Va usato sulla rete di casa propria, non su quella di un bar o di un albergo.
- Dal telefono **si legge soltanto**: né appunti, né ritratti, né livello di spoiler da cambiare, né richieste alla partita.
  Gli appunti e i dati privati della partita non escono. Il livello di spoiler scelto sul computer vale anche lì (con
  «Nessuno» la carta mai vista è coperta, non segreta: chi ha la chiave potrebbe scaricarne i quadri).
- Si ascolta su un solo indirizzo, quello di casa. Se il computer ne ha più d'uno, `mappa/rete.py --indirizzi` li elenca e
  `./avvia.sh --rete=192.168.x.y` lo sceglie. Router e firewall non si toccano: se il telefono non si collega, può essere
  il firewall del computer a fermare la porta (8090, di serie).
- `mappa/servi.sh --rete` fa lo stesso per il solo sito; se il sito è già acceso apre solo la rete. Ctrl+C richiude tutto.
- «Schermo sempre acceso», nell'ultimo pannello, chiede al browser di non spegnere lo schermo. Senza HTTPS non tutti lo
  permettono (Safari no): in quel caso si allunga lo spegnimento nelle impostazioni del telefono.

Come è protetto, e perché davanti al sito c'è un programma in più, sta in [`mappa/LEGGIMI.md`](mappa/LEGGIMI.md), «Sicurezza».

### Dopo un aggiornamento

Un comando solo, a gioco chiuso:

```bash
tools/aggiorna.sh --pull
```

Fa `git pull`, ricompila ScummVM solo se la patch è cambiata (toglie quella di prima e mette la nuova), poi rifà il
gioco tradotto e il sito. Senza `--pull` lavora su ciò che c'è già; con `--copia` mette prima da parte la partita. Se
in `scummvm-it/` ci sono modifiche tue si ferma senza toccarle. Il numero della versione è nel file
[`VERSIONE`](VERSIONE), e che cosa cambia per chi gioca in [`NOVITA.md`](NOVITA.md).

### La partita in un archivio

Per tenere una copia della partita, o portarla su un altro computer (a gioco chiuso):

```bash
python3 tools/partita.py esporta
```

L'archivio finisce in `~/.local/share/ultima6-ita/copie/` (o dove dici tu: una cartella o un nome dopo `esporta`) e
contiene la cronaca, gli appunti, le preferenze, i ritratti, le schermate (non con
`--senza-schermate`) e i salvataggi. È una cosa privata: non metterlo in una segnalazione. Sull'altro computer, dopo
`tools/prepara.sh`:

```bash
python3 tools/partita.py importa u6-partita-2026-12-23_101500.tar.gz
```

Se lì c'è già una partita si rifiuta; con `--sostituisci` la mette al suo posto, dopo aver messo fra le copie
quella di prima. `python3 tools/partita.py elenca` mostra le copie, e con un archivio che cosa c'è dentro.

### Problemi frequenti

- **`u6it.py` dice che manca `ul6/`, o che un file «non è quello della versione 4.5»**: la traduzione è fatta su
  quella copia (GOG, inglese, DOS) e con un'altra resterebbe in parte inglese. Rifai il passo 1. Se dice che i nomi
  devono essere in maiuscolo: `for f in ul6/*; do mv -n "$f" "ul6/$(basename "$f" | tr a-z A-Z)"; done`.
- **ScummVM non riconosce il gioco, o parte in inglese**: serve la ScummVM di `scummvm-it/`, lanciata da
  `./gioca.sh` o `./avvia.sh`. Quella di sistema non conosce la versione italiana. Se manca qualcosa, `gioca.sh` dice
  quale passo rifare (`build/ul6`, il binario, `ultima.dat`).
- **«La ScummVM italiana è compilata con un'altra patch»**: il progetto è stato aggiornato ma ScummVM no. Lancia
  `tools/aggiorna.sh`.
- **`tools/compila_scummvm.sh` si ferma**: il messaggio dice il rimedio (un programma da installare, la patch non
  applicata, una libreria di sistema mancante). Dopo un aggiornamento di Debian che cambia le librerie: cancella
  `scummvm-dipendenze/` e rilancialo.
- **La build dice «è in uso»**: il gioco è aperto. Chiudilo e rilancia `python3 tools/u6it.py build`.
- **Il sito non parte**: lancia `mappa/servi.sh 8090` da solo e leggi che cosa dice (modulo di PHP mancante, porta
  occupata). Con un'altra porta: `U6_PORTA=8091 ./avvia.sh`.
- **Il telefono non apre il Leggio**: dev'essere sulla stessa rete (non sui dati mobili, né sulla rete per gli ospiti, che
  di solito è separata). «La chiave non vale più» vuol dire che il gioco è stato riavviato: inquadra il codice nuovo. Se la
  pagina non si carica affatto, guarda se il firewall del computer lascia passare la porta 8090.
- **La Mappa non ha la carta**: mancano le tessere in `mappa/web/tessere/` (`mappa/pubblica.sh` lo dice). Riprendile
  dal repository con `git checkout -- mappa/web/tessere` e rilancia `mappa/pubblica.sh`.
- **`mappa/pubblica.sh` non vuole pubblicare**: la cartella di destinazione non è vuota e non è un sito nostro.
  Controlla `U6_SITO`: la pubblicazione cancella lì tutto ciò che non viene da `mappa/web/`.
- **Niente musica**: in `ul6/` devono esserci i file `.M` (la musica del gioco); il volume si regola nelle Opzioni
  audio del menu di gioco (Esc).
- **Un collaudo dice «mancano i listati»**: su un clone nuovo prima `python3 tools/u6it.py extract`
  (`tools/collauda.sh` lo fa da sé).

### Segnalare un errore di traduzione

Apri una [segnalazione](https://github.com/Indr1d-C0ld/UltimaVI-ITA/issues/new/choose) su GitHub: c'è un modulo per gli
errori di traduzione, uno per i difetti e uno per le proposte. Servono la versione (in `VERSIONE`), il personaggio (o il libro, l'oggetto, la scena), la frase com'è nel
gioco, che cosa dovrebbe dire e, se puoi, una schermata. Alt+S in gioco salva una schermata, che finisce
nell'Archivio del sito (`sito/privato/schermate/`).

Se vuoi correggerla tu: la frase si trova con `grep -n "parte della frase" traduzione/*.po`. Nei dialoghi il
contesto (`msgctxt`) è lo script del personaggio, per esempio `A007_Geoffrey`; `|parole` sono le sue parole chiave.
Correggi la `msgstr`, poi `python3 tools/qa.py traduzione/dialoghi.po` e `python3 tools/u6it.py build`, e
riprova in gioco. Le regole (segnaposto, lunghezze, parole chiave) sono in [`tools/README.md`](tools/README.md),
«Regole per chi traduce», e in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Come è fatto

| Cartella | Contenuto |
|---|---|
| `traduzione/` | i cataloghi `.po` (dialoghi, oggetti, libri, scene, motore), il glossario e le regole per chi traduce |
| `mod/converse/` | i listati dei dialoghi modificati: correzioni e reazioni nuove |
| `tools/` | gli strumenti in Python: estrazione, build, controllo qualità, interprete dei listati, collaudi (`collauda.sh`); la patch di ScummVM |
| `mappa/` | il sito (`web/`, con le tessere della Mappa), il cronista, i generatori dei dati, il manuale tradotto e gli studi di progetto (`studio/`; gli appunti di lavoro delle fasi restano fuori dal repository) |
| `docs/immagini/` | le schermate di questa pagina |
| `CONTRIBUTING.md` | come correggere una voce, rifare la patch, proporre una modifica |
| `VERSIONE`, `NOVITA.md` | il numero della versione, e che cosa cambia per chi gioca |

## Collaudi

Tutti, con un riassunto e un codice d'uscita vero (su un clone nuovo lancia da sé `u6it.py extract`, che i
collaudi vogliono):

```bash
tools/collauda.sh
```

Controlla, in ordine: sintassi dei `.py`, dei `.json` e degli script di shell; i cataloghi `.po` e la qualità dei
dialoghi (`tools/qa.py`: segnaposto, parole chiave, nomi che coincidono con le voci del motore, genere dell'Avatar);
le regole con cui un eroe di Ultima IV o V entra in Ultima VI, su migliaia di salvataggi finti;
la build finta, l'interprete dei listati, i 200 listati ricostruiti byte per byte e la rilocazione dei testi;
traguardi, botteghe, biblioteca, virtù ed epilogo, i capitoli della storia, la guida e le strade della Mappa; il Leggio
sulla rete di casa, attaccato da un dispositivo finto; infine il banco del cronista: 153 prove sul cronista vero, su siti
usa e getta.

`--senza-banco` salta il banco (il pezzo più lungo); `--statici` fa solo i controlli che non vogliono il gioco.
Gli stessi collaudi uno per uno sono in [`tools/README.md`](tools/README.md), «Collaudi».

Su GitHub girano da soli a ogni push e a ogni proposta (`.github/workflows/collaudi.yml`): i collaudi statici, la prova
che la patch si applichi a ScummVM 2.9.0 (`tools/controlla_patch.sh`) e `tools/prima_di_pubblicare.sh`, che ferma i dati
della macchina di chi sviluppa.

## Stato

La versione è la 0.11.1; che cosa è cambiato da una all'altra è in [`NOVITA.md`](NOVITA.md). La traduzione è completa.
A dicembre 2026 il progetto ha avuto quattro giri di lavoro: le correzioni di un audit di tutte le parti, le prime
aggiunte al viaggio, una prova sul campo (la 0.10.0) e la profondità (la 0.11.0: storia a capitoli, strade, guida, compagni
ai santuari, Leggio), riletta prima di uscire da tre revisioni indipendenti: sicurezza della rete, contenuti e una
seconda prova sul campo. Tutti i collaudi passano, e il gioco è provato davvero su uno schermo virtuale. L'installazione è
provata da zero su una Debian 13 pulita, e una partita della 0.10 passa alla versione nuova con i salvataggi e la cronaca
interi (la 0.11.1 corregge il pacchetto che mancava nell'elenco).

Mancano una partita intera giocata dall'inizio alla fine, che vedrà la seconda metà (reazioni nuove, epilogo), un telefono
vero davanti al Leggio, e la prova a schermo di ciò che solo una persona può giudicare, come il suono
([`PROVA_A_SCHERMO.md`](PROVA_A_SCHERMO.md)). Le segnalazioni sono benvenute.

## Licenza e diritti

Il codice di questo progetto (strumenti, cronista, sito, patch di ScummVM) è distribuito con la
**GNU General Public License v3.0** ([`LICENSE`](LICENSE)), la stessa di ScummVM.

*Ultima*, *Ultima VI* e i testi, le immagini, le mappe e il manuale del gioco originale appartengono ai loro
titolari (Electronic Arts). Il repository ne contiene estratti, traduzioni e scansioni solo come materiale di
lavoro di una traduzione amatoriale, non a scopo di lucro: la licenza GPL non si applica a loro e non sostituisce
il gioco. Se sei titolare dei diritti e vuoi che qualcosa venga tolto, apri una segnalazione.

Il font URW Bookman usato dal sito ha la sua licenza (`mappa/web/assets/u6/font/LICENZA-URW-Bookman.txt`), e così
Leaflet, la libreria della Mappa (`mappa/web/assets/leaflet/LICENSE`, BSD-2).

La prima pagina del Compendio (`mappa/manuale/scansioni/p-01.png`) viene da una scansione di
[replacementdocs.com](http://www.replacementdocs.com), che ringraziamo. Il bollino del sito ne copriva un angolo: qui è
tolto, e il pezzo di cornice che stava sotto è ricostruito, non originale.
