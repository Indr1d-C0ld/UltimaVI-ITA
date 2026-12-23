# Come contribuire

Grazie dell'aiuto. Il progetto è in italiano: documenti, commenti nel codice, messaggi degli strumenti e dei commit.

## Segnalare un errore

Apri una segnalazione su GitHub (Issues): c'è un modulo per ciascun caso. Per un **errore di traduzione** scrivi:

- dove: il personaggio (e la parola chiave che hai chiesto), oppure il libro, il cartello, l'oggetto, la scena, il
  menu;
- la frase com'è nel gioco e che cosa dovrebbe dire;
- se puoi, una schermata: Alt+S in gioco la salva, e la trovi nell'Archivio del sito (`sito/privato/schermate/`).

Per un **difetto** del gioco, del sito o degli strumenti: che cosa hai fatto, che cosa è successo, che cosa ti
aspettavi; il messaggio d'errore intero; la versione (il file `VERSIONE`, o `git log -1 --oneline`). Per il sito servono anche la pagina
e il browser.

Se il difetto c'è anche nell'Ultima VI originale, dillo: le correzioni dei difetti dell'originale sono raccolte in
`traduzione/bug_originali.md`, ognuna con la sua prova.

## Correggere una traduzione

I testi stanno nei cataloghi gettext di `traduzione/` (la tabella è in [`tools/README.md`](tools/README.md),
«Cataloghi»). Per trovare una frase:

```bash
grep -n "parte della frase" traduzione/*.po
```

Nei dialoghi il contesto (`msgctxt`) è lo script del personaggio, per esempio `A007_Geoffrey`; con `|parole` sono
le sue parole chiave, con `|aspetto` la descrizione, con `|tabella` le voci dei negozi. Si cambia solo la `msgstr`:
`msgid` e `msgctxt` sono l'originale e la chiave per ritrovarlo.

Prima di proporre la correzione:

```bash
python3 tools/qa.py traduzione/dialoghi.po
```

```bash
python3 tools/u6it.py build
```

Poi riprova la scena in gioco (`./gioca.sh`). Le regole per chi traduce sono in [`tools/README.md`](tools/README.md),
«Regole per chi traduce»: segnaposto (`$P`, `$G`, `$N`, `$1`…), parole chiave (contano le prime quattro lettere),
lettere accentate (solo quelle di `traduzione/charset.tsv`), rune fra `< >`. Il lessico comune è in
`traduzione/glossario.md`; le scelte di tono in `traduzione/BRIEF_AGENTI.md`.

Un editor di `.po` come Poedit va bene: `tools/u6po.py` legge anche i file scritti da altri programmi, e si ferma
con il numero di riga se trova una voce doppia o una sequenza non ammessa. Non cambiare l'ordine delle voci se puoi:
i diff restano leggibili.

## Cambiare un dialogo (la logica, non il testo)

I listati dei dialoghi sono in `src/converse/` (li scrive `python3 tools/u6it.py extract`). Per cambiarne uno lo si
copia in `mod/converse/` con lo stesso nome e lo si modifica lì: prevale sull'originale. Dopo la modifica:

```bash
python3 tools/u6it.py extract
```

```bash
python3 mappa/strumenti/fasi/tutti.py --scrivi
```

Il secondo comando rimette a posto le righe dei listati citate dai dati del sito. `extract` riporta nei cataloghi i
testi nuovi del listato. Se il testo inglese di una voce già tradotta cambia,
la traduzione vecchia va in `traduzione/dialoghi.po.perse` (e `extract` lo dice): rimettila a mano sulla voce
nuova. L'interprete dei listati (`tools/u6interp.py`, in [`tools/README.md`](tools/README.md)) fa girare un dialogo
in un mondo finto e dice che cosa fa: usalo per controllare oro, oggetti e bit.

## Cambiare il motore (ScummVM)

Le modifiche a ScummVM vivono in `tools/scummvm-it.patch`, il diff di `scummvm-it/` rispetto a v2.9.0. Dopo aver
cambiato i sorgenti in `scummvm-it/`, ricompila (`tools/compila_scummvm.sh`, poi `python3 tools/ultima_dat.py` se
hai toccato gli script Lua) e rifai la patch (i file nuovi vanno prima segnati con `git add -N`):

```bash
git -C scummvm-it diff > tools/scummvm-it.patch
```

`tools/stato_scummvm.sh sorgenti` dice se `scummvm-it/` è proprio v2.9.0 più la patch, o quali file differiscono;
`tools/controlla_patch.sh` se la patch si applica. `tools/aggiorna.sh` si rifiuta di toccare `scummvm-it/` finché ha
modifiche che non sono nella patch: per rifare solo il gioco tradotto e il sito c'è `--senza-scummvm`.

Ogni cambiamento che vale solo per Ultima VI deve controllare il gioco, così Martian Dreams e Savage Empire restano
come in Nuvie; quelli che valgono solo per la versione italiana controllano che le tabelle della traduzione siano
caricate.

## Collaudi

Prima di proporre una modifica:

```bash
tools/collauda.sh
```

Esce con 0 solo se tutto torna. `--senza-banco` salta il banco del cronista; `--statici` fa solo i controlli che non
vogliono il gioco. Se aggiungi uno strumento, aggiungi anche la sua prova (in `tools/` o nel banco del cronista,
`mappa/strumenti/banco_cronista.py`).

## Che cosa non entra nel repository

- I file del gioco originale (`ul6/`) e ciò che se ne ricava a ogni build (`build/`, `src/`): servono la copia
  di chi gioca. Gli estratti già tracciati (grafica del sito, tessere della Mappa, scansioni del manuale) sono
  materiale di lavoro di una traduzione amatoriale: non aggiungerne senza discuterne prima.
- Il sito pubblicato (`sito/`) e i dati di chi gioca (`privato/`: cronaca, appunti, salvataggi, schermate).
- Percorsi, nomi e configurazioni della propria macchina o del proprio server: le regole locali del server web
  vanno in `mappa/web/.htaccess.locale`, che non è tracciato.

`tools/prima_di_pubblicare.sh` ferma questi dati e i commit firmati con un indirizzo email vero (si usa quello
«noreply» di GitHub). Per farlo girare da sé prima di ogni push:

```bash
tools/installa_hook.sh
```

## Pubblicare (per chi mantiene il progetto)

Si lavora su `main`, che resta locale; su GitHub va il ramo `pubblico`, con lo stesso contenuto e la firma noreply.
Lo fa uno script, che prima controlla tutto e chiede conferma; con `--prova` si ferma ai controlli:

```bash
tools/pubblica_ramo.sh --prova
```

Per un rilascio si alza il numero in `VERSIONE`, si scrive il suo capitolo in cima alle versioni di `NOVITA.md`
(`python3 tools/versione.py --controlla` dice se tornano) e si aggiunge `--rilascio`: tag, release su GitHub con quel
capitolo come note, la patch e `SHA256SUMS`. I criteri della 1.0 sono in `NOVITA.md`.

## Licenza

Contribuendo accetti che il tuo codice sia distribuito con la GNU General Public License v3.0 ([`LICENSE`](LICENSE)),
come il resto del progetto e come ScummVM.
