# Ultima VI in italiano

Traduzione italiana completa di **Ultima VI: The False Prophet** (Origin Systems, 1990), che si gioca con una
ScummVM modificata. Accanto al gioco c'è un **sito di accompagnamento** che segue la partita dal vivo: mappa di
Britannia con la posizione della compagnia, diario scritto da solo, missioni, traguardi, statistiche e manuale
tradotto.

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

## Il sito di accompagnamento

Un piccolo sito in PHP, da servire in locale, che il **cronista** (`mappa/cronista.py`) aggiorna mentre si
gioca:

- **Mappa** navigabile di tutti i livelli, con la compagnia dal vivo, botteghe, orari dei personaggi e appunti
  da disegnare;
- **Diario** della partita, scritto dagli eventi del gioco: dialoghi, oggetti, bivacchi, sotterranei;
- **Missioni** (38, divise in passi) e **traguardi** (più di 250), con indizi a tre livelli di spoiler;
- **Statistiche**, **Personaggi**, **Archivio** di schermate e salvataggi, **Quaderno** di appunti;
- **Manuale** e Compendio tradotti, ricettario degli incantesimi, bestiario e listino delle botteghe.

![La Mappa del sito, con la scheda di una taverna](docs/immagini/sito-mappa.png)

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

4. Prepara e servi il sito su http://127.0.0.1:8080/:

   ```bash
   mappa/pubblica.sh
   ```

   ```bash
   mappa/servi.sh &
   ```

5. Gioca, con il cronista che aggiorna il sito:

   ```bash
   ./gioca.sh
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
