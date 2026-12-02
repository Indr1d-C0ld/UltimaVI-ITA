# Ultima VI in italiano

Traduzione italiana completa di **Ultima VI: The False Prophet** (Origin Systems, 1990), che si gioca con una
ScummVM modificata. Accanto al gioco c'è un **compagno di viaggio**, un sito che segue la partita dal vivo: mappa di
Britannia con la posizione della compagnia, diario scritto da solo, missioni, 411 traguardi, album dei personaggi,
manuale e Compendio tradotti, bestiario, incantesimi e statistiche.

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
  (`traduzione/bug_originali.md`).
- **Comodità facoltative**, tutte spegnibili con un pulsante («Modalità purista»): dispensa sicura al
  bivacco, portachiavi di compagnia, reagenti dai compagni, carta di Britannia (W), diario nel gioco (J),
  canto del bardo al bivacco e altre.
- **ScummVM 2.9.0 modificata** (`tools/scummvm-it.patch`, 103 file): riconosce la versione italiana, usa le
  tabelle della traduzione, scrive lo stato della partita e un registro degli eventi per il sito.

| | |
|---|---|
| ![Un dialogo con Dupre](docs/immagini/dialogo.png) | ![Il diario nel gioco, tasto J](docs/immagini/diario.png) |
| Un dialogo: la parola chiave si scrive in italiano | Il diario nel gioco (tasto J) |
| ![La carta di Britannia, tasto W](docs/immagini/carta.png) | ![Il menu Comodità](docs/immagini/comodita.png) |
| La carta di Britannia (tasto W) | Le comodità, spegnibili una per una |

## Il compagno di viaggio

Accanto al gioco c'è «Britannia, compagno di viaggio»: un sito in PHP da servire in locale. Il **cronista**
(`mappa/cronista.py`) lo aggiorna mentre si gioca. Tre livelli di spoiler valgono per tutto il sito: «Nessuno»,
«Prudente» (di serie: i passi da compiere si scoprono uno alla volta) e «Tutto».

| Pagina | Che cosa contiene |
|---|---|
| **Mappa** | tutta Britannia, sotterranei compresi, con la compagnia che si muove dal vivo; botteghe, orari dei personaggi, libri e cartelli; appunti e disegni sopra la carta |
| **Diario di viaggio** | la cronaca della partita, scritta dagli eventi del gioco (dialoghi, oggetti, bivacchi, sotterranei), e 38 missioni divise in passi |
| **Traguardi** | 411 traguardi in 15 categorie (missioni, viaggi, sotterranei, incontri, virtù, magia, combattimento e bestiario, segreti, sfide…) e le otto rune delle virtù |
| **Personaggi** | l'album dei 186 abitanti di Britannia, che si svela man mano che li si incontra: per ciascuno agenda, primo incontro, missioni e conversazioni; la scheda di ogni compagno |
| **Manuale** | sei libri su uno scaffale: il Compendio tradotto pagina per pagina con la scansione dell'originale (e l'inglese a fronte, se si vuole), il manuale d'uso, il bestiario, le domande del Compendio, «La ScummVM italiana» e il listino delle 83 botteghe |
| **Incantesimi** | il libro di magia, un Cerchio per pagina, con sillabe, reagenti ed effetti; l'elenco completo e i reagenti |
| **Annali** | statistiche, record e battaglie della partita o di tutta la carriera, e la «Cronaca dell'Avatar» da stampare |
| **Archivio** | le schermate scattate in gioco (Alt+S) e i salvataggi, con il confronto fra due |
| **Quaderno** | tutti gli appunti, con tag, ricerca ed esportazione |

![La Mappa del sito, con la scheda di una taverna](docs/immagini/sito-mappa.png)

| | |
|---|---|
| ![La pagina Traguardi](docs/immagini/sito-traguardi.png) | ![L'album dei Personaggi](docs/immagini/sito-personaggi.png) |
| Traguardi: 411 in 15 categorie | Personaggi: l'album degli abitanti di Britannia |
| ![Il Compendio tradotto con la scansione](docs/immagini/sito-compendio.png) | ![Il Bestiario](docs/immagini/sito-bestiario.png) |
| Manuale: il Compendio con la scansione dell'originale | Manuale: il bestiario |
| ![Il ricettario degli incantesimi](docs/immagini/sito-incantesimi.png) | ![Il diario nel gioco](docs/immagini/diario.png) |
| Incantesimi: il libro di magia, un Cerchio per pagina | Il diario anche dentro il gioco (tasto J) |

## Come si prepara

Serve Linux (provato su Debian 13), con Python 3 e Pillow, PHP 8 e gli strumenti per compilare C++. Non servono
permessi di amministratore: le librerie di sviluppo mancanti si scaricano ed estraggono nella cartella del
progetto.

1. Copia i file del gioco originale (versione 4.5) in `ul6/`. Questa cartella non viene mai modificata.
2. Prepara ScummVM: scarica i sorgenti di ScummVM 2.9.0 in `scummvm-it/`, applica la patch e compila.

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

3. Costruisci il gioco tradotto in `build/ul6/`:

   ```bash
   python3 tools/u6it.py build
   ```

4. Prepara il sito (una volta, e di nuovo solo se cambiano i file di `mappa/web/`):

   ```bash
   mappa/pubblica.sh
   ```

5. Gioca. Questo comando accende il sito su http://127.0.0.1:8090/, lo apre nel browser e avvia il gioco con il
   cronista che lo aggiorna:

   ```bash
   ./avvia.sh
   ```

   Il sito resta acceso anche dopo che il gioco si chiude, per rileggere il diario: si spegne con Ctrl+C nel
   terminale. Se la porta è occupata se ne sceglie un'altra (`U6_PORTA=8091 ./avvia.sh`); `U6_BROWSER=no` non apre il
   browser. Le parti si possono anche avviare separatamente: `mappa/servi.sh 8090` per il solo sito, `./gioca.sh` per
   il solo gioco (il cronista scrive il diario anche a sito spento).

6. Se vuoi, crea un collegamento sul desktop e nel menu dei giochi, con la sua icona (l'ankh d'oro col
   tricolore). Lancia `avvia.sh` in un terminale; `--togli` lo rimuove.

   ```bash
   tools/crea_collegamento.sh
   ```

I dettagli sono in [`tools/README.md`](tools/README.md) (traduzione, build, ScummVM) e in
[`mappa/LEGGIMI.md`](mappa/LEGGIMI.md) (sito e cronista).

## Come è fatto

| Cartella | Contenuto |
|---|---|
| `traduzione/` | i cataloghi `.po` (dialoghi, oggetti, libri, scene, motore), il glossario e le regole per chi traduce |
| `mod/converse/` | i listati dei dialoghi modificati: correzioni e reazioni nuove |
| `tools/` | gli strumenti in Python: estrazione, build, controllo qualità, interprete dei listati, collaudi; la patch di ScummVM |
| `mappa/` | il sito (`web/`), il cronista, i generatori dei dati, il manuale tradotto e gli studi di progetto (`studio/`) |
| `docs/immagini/` | le schermate di questa pagina |

## Collaudi

```bash
cd tools && python3 test_build.py && python3 test_u6interp.py && python3 roundtrip.py
```

```bash
python3 tools/qa.py traduzione/dialoghi.po
```

```bash
python3 mappa/strumenti/banco_cronista.py
```

Il banco del cronista fa girare il cronista vero su siti usa e getta: 90 prove.

## Stato

La traduzione è completa e il motore compila. Il gioco, il cronista e il sito sono stati collaudati in modo
automatico, senza finestra; manca ancora la prova a schermo ([`PROVA_A_SCHERMO.md`](PROVA_A_SCHERMO.md)) e una
partita intera giocata dall'inizio alla fine.

## Licenza e diritti

Il codice di questo progetto (strumenti, cronista, sito, patch di ScummVM) è distribuito con la
**GNU General Public License v3.0** ([`LICENSE`](LICENSE)), la stessa di ScummVM.

*Ultima*, *Ultima VI* e i testi, le immagini, le mappe e il manuale del gioco originale appartengono ai loro
titolari (Electronic Arts). Il repository ne contiene estratti, traduzioni e scansioni solo come materiale di
lavoro di una traduzione amatoriale, non a scopo di lucro: la licenza GPL non si applica a loro e non sostituisce
il gioco. Se sei titolare dei diritti e vuoi che qualcosa venga tolto, apri una segnalazione.

Il font URW Bookman usato dal sito ha la sua licenza (`mappa/web/assets/u6/font/LICENZA-URW-Bookman.txt`).
