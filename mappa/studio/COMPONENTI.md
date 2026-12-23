# Il sistema grafico del portale: guida dei componenti (F5.1, aggiornata in F5.2, F5.3 e F5.4)

Per chi riveste le pagine di Britannia. Il progetto è in `PROGETTO_F5.md` §5 (5.1-5.7); qui c'è come si usa quello
che esiste. I file:

| File | Che cosa |
|---|---|
| `web/assets/css/base.css` | token, caratteri, fondamenta e tutti i componenti comuni |
| `web/assets/css/pagine/<chiave>.css` | il foglio di una sezione (`mappa`, `diario`, `traguardi`, `quaderno`, `manuale`, `incantesimi`, `statistiche`, `personaggi`, `archivio`; una sezione nuova ne aggiunge uno con la sua chiave) |
| `web/inc/comune.php` | `testata()`, `piede()`, le nove sezioni (`SEZIONI`), `tessera_html()`, le immagini dell'interfaccia con la versione (`IMMAGINI`), il livello di spoiler salvato |
| `web/assets/comune.js` | l'oggetto `U6`: le funzioni di sempre più tessere, rune, colori delle note, preferenze, livello di spoiler, cornici. *Nota dell'8/10/2026 (F6.0, D40): in più `U6.Agenda` (`comune.js:142-382`, esportato a `:862`), dove sta un personaggio a un'ora di un giorno, col giorno della settimana, con la regola del gioco originale. È l'unica regola per la Mappa (`app.js`), il Diario (`diario.js`) e i Personaggi (`personaggi.js`) (`PROGETTO_F6.md` §3.8)* |
| `web/assets/cielo.js` | il cielo dal vivo della testata (`U6.cielo`) |
| `web/assets/grafici.js` | i grafici a pixel (`U6.Grafici`, §5 bis): li carica la pagina che li usa, `piede(['assets/grafici.js', …])` |
| `web/assets/ritratti.js` | il dialogo dei ritratti personali (`U6.Ritratti`, §5 bis): lo carica la pagina che lo usa, prima del suo script, `piede(['assets/ritratti.js', …])` |
| `web/assets/icona.png` | l'icona della scheda del browser: la tessera 592, l'ankh |

Un campionario con ogni componente, sulla pergamena e a lume di candela, si genera con
`php campionario.php > campionario.html` nella cartella di lavoro della F5.1 (scratchpad `f51b/design`, servito
dalla copia del sito come `/campionario.html`).

---

## 1. Come si carica una pagina

```php
<?php
require __DIR__ . '/inc/comune.php';
testata('diario');                 // <head>, fascia nera, barra dei comandi, cielo, cornice dello schermo
?>
<div class="pagina">
  <div class="pagina-interna"> ... </div>
</div>
<?php piede(['assets/diario.js']);  // barra del telefono, pannello Preferenze, cielo.js, gli script della pagina
```

- `testata($chiave, $dopo = '', $css = [], $prima = '')` carica `base.css` e, se c'è, `css/pagine/<chiave>.css`.
  `$css` sono fogli in più caricati **prima** di base.css (Leaflet). `$prima` e `$dopo` sono controlli propri della
  pagina da mettere nella barra dei comandi prima e dopo i pulsanti delle sezioni (oggi li usa solo la Mappa).
- `comune.js` sta nella **testa**: applica le preferenze prima del disegno. Non serve più metterlo in `piede()`
  (se c'è, `piede()` lo salta); `cielo.js` lo aggiunge `piede()` da solo.
- La Mappa ha la **testata compatta** (`COMPATTE` in comune.php): niente fascia nera, le etichette solo quando
  entrano (classe `con-etichette`, che alza la barra a 37 pixel di gioco: onda 1, D10; se no restano nel suggerimento
  e per i lettori di schermo), niente cornice intorno, un orlo di fiamma sotto la barra. Dalla F5.4 la
  riga di data e il cielo non stanno nella sua testata ma nella colonna delle viste (`CIELO_NELLA_PAGINA` in
  comune.php: `testata()` non li scrive, `cielo.js` li trova per id dove la pagina li mette).
- Una sezione nuova si mette in `SEZIONI` con `'pronta' => false`: compare da sola quando il suo file esiste. Oggi ci
  sono tutte e nove: gli Annali (`statistiche`, nome «Annali» dall'onda 1) dalla F5.2, Personaggi e Archivio dalla F5.3. Dove il segno è rimasto non fa danno:
  la sezione si mostra perché il file c'è, e sparisce da sola da una pubblicazione che non lo porta.
- Nella testa `testata()` scrive anche tre cose che comune.js legge subito: uno `<style>` con le immagini
  dell'interfaccia come variabili CSS (`--img-icone`…, §«Immagini dell'interfaccia»), lo script di dati
  `#u6-immagini` con gli stessi indirizzi e lo script di dati `#u6-impostazioni` con il livello di spoiler salvato
  sul server (§«Livello di spoiler»). Sono dati e uno stile, non codice: la CSP li ammette.

### Immagini dell'interfaccia

Il `.htaccess` dà ai PNG trenta giorni di cache. Le immagini dell'interfaccia che `estrai_grafica.py` può rifare si
chiamano quindi con la versione (la data di modifica, come fogli e script), e una pubblicazione nuova arriva subito.
Sono in `IMMAGINI` (comune.php) e diventano variabili CSS con l'indirizzo completo dalla radice del sito:

| Variabile | Immagine |
|---|---|
| `--img-icone` | `assets/u6/icone.png`, il foglio ridotto delle tessere (con le figure della pagina Personaggi) |
| `--img-cornice` | `assets/u6/cornice.png`, la cornice di fiamme |
| `--img-rotolo`, `--img-cartiglio`, `--img-vellum` | le tre cornici dei riquadri |
| `--img-puntatore`, `--img-mirino` | i puntatori 0 e 1 del gioco (`assets/u6/puntatori/00-2x.png`, `01-2x.png`) |
| `--img-rune` | `assets/rune.png`, le rune dei libri e dei cartelli |
| `--img-mondo` | `assets/u6/mondo.png`, Britannia a un pixel per zona di 8×8 caselle |
| `--img-sprite` | `assets/u6/sprite.png`, il foglio degli sprite della Mappa (F5.4, con `dati/sprite.json`; lo fa `genera_dati.py`) |
| `--img-coperture` | `assets/u6/coperture.png`, le caselle della Mappa rifatte senza gli oggetti raccolti (onda 4, con `dati/coperture.json`; lo fa `genera_coperture.py`). Si disegna nel piano `coperture` (z-index 290: sopra le tessere, sotto il velo della notte) |

In un foglio di pagina si usa la variabile al posto dell'`url()`, con l'`url()` di prima come ripiego:
`cursor: var(--img-puntatore, url(../../u6/puntatori/00-2x.png)) 2 2, pointer;`,
`border-image: var(--img-cornice, url(../../u6/cornice.png)) 16 / …`. In JavaScript `U6.immagine('mirino')` dà lo
stesso indirizzo (per `Image.src` o per uno stile scritto dallo script). Un'immagine nuova che può cambiare si
aggiunge a `IMMAGINI` (e al ripiego `IMMAGINI_DI_SERIE` di comune.js). Il logo della fascia e l'icona della scheda
del browser, che scrive `testata()`, hanno la versione anche loro (`con_versione()`). Le illustrazioni (`scene/`,
`ritratti/`) sono contenuti che non si rifanno: restano indirizzi semplici.

### Il livello "base"

Tutto `base.css` sta in `@layer base`: **qualunque regola dei fogli di pagina vince**, a prescindere dalla
specificità. Quindi `button { … }` in un foglio di pagina batte `.pulsanti button` di base. Non serve `!important`.

### Il ponte (tolto)

Il blocco **PONTE F5.1**, che disegnava le pagine a lume di candela con le variabili del vecchio `assets/stile.css`,
non c'è più in nessun foglio: tutte le pagine sono rivestite. Chi porta nel sistema codice scritto prima della F5.1
sostituisce le variabili di allora con i ruoli di base.css:

| prima | ora |
|---|---|
| `--fondo`, `--pannello` | `--carta`, `--carta-2` |
| `--testo` | `--inchiostro` |
| `--grigio` | `--spento` |
| `--oro` (titoli) | `--inchiostro-scena` (mai l'oro 36 per testo sulla pergamena) |
| `--bordo` | `--filo` |
| `--rosso`, `--verde`, `--blu`, `--viola`, `--bianco` | un token `--cXX` della tavolozza, con l'indice |

e prova la pagina **sulla pergamena e a lume di candela**.

Le classi che le pagine usavano già e che ora sono componenti di base (`.scheda`, `.vuoto`, `.nota-grigia`,
`.pulsanti`, `.errore-modulo`, `.interruttore`, `.scelte`, `.tag`, `.tag-in-linea`, `.avvisi`, `.avviso`,
`.barra-avanzamento`, `.come-link`, `.primario`, `.pericolo`, `dialog`, `code`, `blockquote`) funzionano già col
nuovo aspetto: basta non sovrascriverle.

---

## 2. Le regole (5.1), in breve

**La tela di riferimento è 960×540, 16:9, 256 colori, pixel art** (onda 3, scelta «S1» dell'utente: la regola della veste
grafica dei progetti, nello spirito, perché il sito è un documento che scorre e non uno schermo fisso). Con la scala
automatica un pixel di gioco vale 2 px, quindi a 1920×1080 la pagina è una tela di 960×540 pixel di gioco: è lì che si
disegna e si giudica una pagina nuova, poi a 1280×800 (640×400), a 960×540 px (480×270, dove titolo e primo contenuto
devono stare nella prima schermata) e sul telefono. I 256 colori sono quelli di U6PAL e nessun altro.

1. **Solo colori della tavolozza**, sempre con l'indice accanto: i token `--cXX` (il nome è l'indice) o i ruoli.
   Se serve un colore che base.css non ha, lo si prende da `assets/u6/tavolozza.json` e si scrive
   `#rrggbb /* XX */`. Niente sfumature: i «gradienti» sono gradini (`linear-gradient` con punti fermi).
   Niente `opacity`, `rgba` o `filter` per scurire o spegnere: il retino del gioco (un pixel sì e uno no nel fondo del
   dialogo; il retino ordinato 4×4 a quarti nei cerchi delle Virtù, `virtu.js`) o la figura ridisegnata nei grigi della
   tavolozza (le sagome dei Personaggi, l'Avatar fermo sulla Mappa).
2. **Pixel interi.** Un pixel di gioco è `var(--px)` (di serie 2 px; la preferenza «scala dei pixel» lo cambia).
   Misure delle cose disegnate in multipli di `--px`. Immagini ingrandite solo di fattori interi (`width:
   calc(N * var(--px))` con N la larghezza dell'immagine) e `image-rendering: pixelated`. I caratteri del gioco solo
   a `--corpo` (8), `--corpo-2` (16), `--corpo-3` (24) pixel di gioco. Eccezioni dichiarate: il logo a 1× e, sul
   telefono, la cornice e il cielo a mezzo pixel di gioco (`--px-cornice`, arrotondato al pixel dello schermo).
   **Ogni cosa nei font del gioco (e ogni tessera ritagliata) deve partire da un pixel intero dello schermo**: il
   testo a una x o una y frazionaria sfuma. Quindi (§2 bis):
   - niente centrature lasciate al browser quando l'avanzo può essere dispari: `margin: auto`, `align-items:
     center`, `justify-content: center | space-around | space-between`, colonne `fr`, `text-align: center` su un
     testo che va a capo. Al loro posto un margine arrotondato, per esempio
     `margin-left: max(0px, round(down, calc((100% - 1280px) / 2), var(--px)))`, o colonne
     `round(down, calc(100% / 3), var(--px))`;
   - le misure che non sono multipli di `--px` (in rem, in px fissi) si arrotondano al pixel dello schermo,
     `round(1.5rem, var(--pixel-schermo))`, se qualcosa nei font del gioco viene dopo;
   - un testo in Pergamena **dentro** un testo in Lettura parte dove finisce la parola prima, cioè a una x qualunque:
     il codice in linea prende la voce del testo intorno (`code` in Lettura), e una riga in Pergamena va in un blocco
     suo;
   - niente `<small>` (0,875 em) nei font del gioco: sarebbero 7 pixel di gioco;
   - niente `clip-path` con lati in diagonale (sfumano): gli angoli si tolgono a gradini.
3. **Luce da nord-est**: chiaro in alto e a destra, scuro a sinistra e in basso, ombra verso sud-ovest
   (`box-shadow: calc(-1 * var(--px)) var(--px) 0 …`).
4. **Tre voci**: U6 Pergamena per l'interfaccia (comandi, numeri, date, righe di cronaca); U6 Narrativa per titoli
   ed etichette; U6 Lettura per ogni testo di più di due righe. U6 Rune per cartelli e iscrizioni.
5. **Icone = tessere del gioco** (`.tessera`), mai simboli Unicode o emoji (☥ ✪ ⚑ ⏻ ✓ ◆ ✎ ☰ … vanno sostituiti).
   I soli glifi ammessi sono quelli dei font del gioco usati come testo (l'ankh e la freccia «continua» qui sotto).
6. **Movimento poco e come nel gioco** (l'ankh che gira, la freccia che lampeggia, i colori del fuoco): tutto si
   ferma con `prefers-reduced-motion` (lo fa già base.css per ogni animazione).

Contrasti da rispettare (5.3): testo ≥ 4,5:1, segni e bordi ≥ 3:1. Sulla pergamena: inchiostro 48 9,92, scena 3e
11,83, parola chiave 04 7,14, spento 19 5,37, filo 39 3,15, scelta 09 4,68. **Mai l'oro 36 (1,40) né il rosso 0c
(2,89) come testo sulla pergamena.** A lume di candela i ruoli cambiano da soli (§3).

### 2 bis. La densità dello schermo

Sugli schermi con densità frazionaria (Windows al 125% o al 150%, i telefoni Android a 2,625, lo zoom del browser) un
px CSS non è un numero intero di pixel dello schermo. La scala automatica sceglie per `--px` il numero intero di
pixel dello schermo più vicino a 2 px CSS (3 pixel a 1,25 e 1,5, 5 a 2,625, 6 a 3), e comune.js scrive
`--pixel-schermo` (un pixel dello schermo in px CSS, `1/devicePixelRatio`). Da questi due base.css ricava tutto il
resto a pixel interi: `--px-cornice` del telefono, la mezza tessera (`--s-mezza`), il pixel delle tessere (`--pt`),
l'interlinea di lettura, la fascia, il logo, il margine della pagina, la posizione dei dialoghi.

Chromium impagina gli schermi veri in pixel dello schermo: 3/1,25 px sono esattamente 3 pixel. **L'emulazione della
densità di DevTools (e di `Emulation.setDeviceMetricsOverride`) no**: arrotonda le lunghezze a 1/64 di px CSS
(2,4 px diventano 2,390625, cioè 2,988 pixel) e sfuma tutto a densità frazionarie, qualunque `--px`. Le prove a 1,25,
1,5 e 2,625 vanno fatte con `chromium --force-device-scale-factor=1.25` (o su uno schermo vero); quelle a 1, 2 e 3
anche con l'emulazione.

---

## 3. I token

### Tavolozza

`--c00 … --cef`, solo quelli che servono (vedi base.css §1): i sedici EGA 00-0f, i grigi 13 14 16 17 19 1b, la
pergamena 31, la rampa della fiamma 32-3e, il salmone 40 44 45 47 48 49, i bruni 80-8f, il fuoco e0-e7, la magia
e8-ef, e i colori delle note (27 6b 77 98).

### Ruoli (il tema «a lume di candela» li ridefinisce)

| Token | Pergamena | Lume di candela | Uso |
|---|---|---|---|
| `--carta` | 31 | 8f | fondo dello schermo e dei riquadri |
| `--carta-2` | 32 | 8e | campi, righe evidenziate, parte vuota delle barre |
| `--inchiostro` | 48 | 31 | testo |
| `--inchiostro-scena` | 3e | 36 | titoli |
| `--spento` | 19 | 82 | testo secondario |
| `--parola-chiave` | 04 | 0c | collegamenti, nomi di luoghi e persone |
| `--filo` | 39 | 39 | bordi e righe |
| `--orlo` | 3d | 3a | contorno di barre e sigilli |
| `--linea-campo` | 3e | 39 | la riga sotto i campi |
| `--fuoco` | 09 | 09 | contorno del fuoco da tastiera |
| `--nota-oro` … `--nota-bianco` | 39 27 6b 77 98 17 | uguali | i sei colori delle note |

Chi dipinge un fondo diverso dentro un riquadro con cornice cambia `--fondo-cornice` (di serie `--carta`).

### Caratteri e misure

| Token | Valore | |
|---|---|---|
| `--f-pergamena`, `--f-narrativa`, `--f-rune`, `--f-lettura` | le famiglie con i ripieghi | |
| `--f-messaggi`, `--interlinea-messaggi` | Pergamena e 1,25; con «testo leggibile» Lettura e 1,5 | per i messaggi del gioco (cronaca, avvisi) |
| `--px` | 2px (preferenza) | il pixel di gioco; con la scala automatica un numero intero di pixel dello schermo (§2 bis) |
| `--pixel-schermo` | `1/devicePixelRatio` px (lo scrive comune.js) | il passo a cui arrotondare le misure che non sono multipli di `--px`: `round(60px, var(--pixel-schermo))` |
| `--corpo`, `--corpo-2`, `--corpo-3` | 8, 16, 24 × `--px` | i soli corpi dei font del gioco |
| `--interlinea` | 10 × `--px` | 1,25 em del corpo 8: con interlinea 1 accenti e discese sporgono |
| `--corpo-lettura`, `--interlinea-lettura` | 1,0625 rem (17 px), 1,75 rem (28 px) arrotondato al pixel dello schermo | la lettura segue lo zoom del browser, non `--px` |
| `--tessera` | 16 × `--px` | una tessera a scala 1 |
| `--s-mezza` | 0,5 con `--px` 2 (lo scrive comune.js) | la scala della mezza tessera in linea col testo: circa 16 px a ogni scala e densità |
| `--largo-pagina` | 1280px | la colonna di `.pagina-interna`, una sola per tutte le pagine (onda 3: il titolo non salta); solo il visore dell'Archivio, aperto, la allarga |

### Geometria della pagina

| Token | Che cosa |
|---|---|
| `--alto-testata` | altezza di tutto ciò che sta sopra la pagina (fascia, cornice alta, barra dei comandi); cambia con la testata compatta, le etichette tolte, gli schermi bassi e il telefono: **usatelo sempre, mai un numero** |
| `--alto-barra` | la barra fissa del telefono (0 sul computer): **va sommata a tutto ciò che è ancorato in basso** (`bottom: calc(… + var(--alto-barra))`) |
| `--basso-cornice` | la cornice sotto la pagina (0 sulla Mappa) |
| `--cornice`, `--px-cornice` | spessore della cornice dello schermo e il suo pixel (sul telefono la metà, arrotondata al pixel dello schermo) |

Il telefono è `@media (max-width: 700px)`, come in `app.js`.

---

## 4. La struttura della pagina

- `<html>` porta `testata-piena` o `testata-compatta`, `data-tema`, `data-scala`, `data-leggibile` e, se la barra
  non entra, nell'ordine `senza-etichetta-preferenze`, `senza-etichette` (resta il nome della sezione aperta, sotto il
  suo pulsante), `senza-cielo`, `barra-stretta` (gli stacchi fra colonne, gruppi e pulsanti si stringono come nella
  testata compatta), `senza-data` (onda 3: prima si toglieva il cielo, ma adesso i nomi delle famiglie ci sono sempre). Nella testata compatta `con-etichette` quando le etichette entrano. Se il motto non entra nella fascia,
  `senza-motto`. Le mette `U6.adattaTestata`, che quando cambiano lancia `u6:testata` (l'altezza della testata può
  essere cambiata: la Mappa ridimensiona la carta).
- `<body>` porta `sezione-<chiave>` (`sezione-diario`, `sezione-manuale`…): un foglio di pagina può partire da lì
  (`.sezione-diario .pagina-interna`). Quindi **nessuna pagina chiama `sezione-<chiave>` un suo componente**: la
  regola varrebbe per tutto il documento, testata e Preferenze comprese (è successo nel Manuale, §8).
- `.testata` (fissa in alto) contiene `.fascia` (nero, logo) e `.barra-comandi` (griglia su due righe: `prima`, `stato` sopra
  `nav`, `dopo`, `data` sopra `cielo`, `pref`).
- `.schermo` è la cornice di fiamme, un elemento solo decorativo fisso dietro la pagina; il suo fondo è `--carta`.
- `.pagina` è fissa dentro la cornice e **scorre lei**, non il documento. `.pagina-interna` centra il contenuto
  (`--largo-pagina`, 1280 px al più) con un margine sinistro arrotondato al pixel di gioco, non con `auto`. Il primo
  `main`/`.pagina` riceve `id="contenuto"` per il collegamento «Vai al contenuto». Ogni pagina ha un solo punto di
  riferimento principale: `<main>` dentro la pagina (Mappa, Manuale, Quaderno) o `<div class="pagina" role="main">`
  (le altre: onda 1, D7). Col fuoco sul body PagGiù, PagSu, le frecce, lo spazio, Inizio e Fine scorrono `.pagina`
  (comune.js, `avviaTastiera`: onda 1, D5); il fuoco resta dov'è, così il primo Tab porta ancora a «Vai al contenuto».
- **Schermi bassi e zoom forte** (onda 1, D6): sotto i 500 px d'altezza CSS (lo zoom del browser al 200% su
  1280×800 dà 640×400, al 400% 320×200) niente fascia, la testata non è più fissa, `.pagina` non scorre più da sola e
  scorre il documento; della cornice restano i due lati. La barra del telefono resta fissa in basso. Una pagina che
  misura l'altezza su `.pagina` deve reggere anche questo caso. La Mappa resta com'è (la carta è il suo contenuto).
- Z: pagina 1, testata e barra del telefono 1000 (`--z-testata`), rotolo «altro» 1001, avvisi 2000, dialoghi nello
  strato superiore.

---

## 5. I componenti

### Tipografia

| Classe | |
|---|---|
| (niente) | il corpo della pagina è in Lettura 17/28 |
| `h1` | Narrativa corpo 16, `--inchiostro-scena` |
| `h2` | Narrativa corpo 8 con il filo di fiamma sotto |
| `h3`, `h4` | Narrativa corpo 8 |
| `.pergamena`, `.narrativa`, `.lettura` | forzano la voce |
| `.messaggi` | i messaggi del gioco (Pergamena, o Lettura con «testo leggibile») |
| `.numero` | numeri in Pergamena a cifre tabulari; `.cifra-grande` numeri grandi (Narrativa corpo 24) |
| `.nota-grigia`, `.spento`, `.vuoto` | testo secondario (Lettura piccola) / colore spento / elenco vuoto |
| `.parola-chiave` | nomi di luoghi e persone (04; 0c a lume di candela) |
| `.testo-rune` (`.grande`) | testo in U6 Rune: **sempre** passato per `U6.rune()` e con il testo in chiaro accanto o in `aria-label` |
| `.nascosto` (= `.solo-lettori`) | solo per i lettori di schermo |
| `code`, `kbd` | la voce e il corpo del testo intorno (Lettura nel testo corrente, Pergamena nelle tabelle del gioco) sul fondo 32; una riga di codice in Pergamena: `<code class="pergamena">` in un blocco suo |

I titoli (`h1`-`h4`) vanno a capo anche dentro una parola troppo lunga per la riga (`overflow-wrap: anywhere`: alla
scala 3× sul telefono «Incantesimi» non entra).

`<strong>` e `<em>` hanno pesi veri solo in Lettura: nei font del gioco non esistono (niente grassetto finto,
`font-synthesis: none`); lì si evidenzia col colore.

### Tessere come icone

```html
<span class="tessera" data-tessera="614" style="--x:112;--y:64" aria-hidden="true"></span>
```

Non si scrive a mano: `tessera_html(614)` in PHP, `U6.tessera(614)` (elemento) o `U6.tesseraHtml(614)` (testo) in
JavaScript. Terzo argomento il titolo: con il titolo è `role="img"` con `aria-label`, senza è decorativa.

- Scala: il secondo argomento JS (`U6.tessera(n, 2)`), in multipli del pixel di gioco: 1 = 16 pixel di gioco (32 px
  con `--px` 2), 2 = doppia (classe `.doppia`). `0.5` diventa la classe `.mezza`, solo per le piccole icone in linea
  col testo: un pixel della tessera è il numero intero di pixel dello schermo più vicino a 1 px CSS (`--s-mezza`),
  quindi circa 16 px a ogni scala e densità (12,8 px a 1,25, 21,3 a 1,5, 18,3 a 2,625). In un foglio di pagina:
  `--s: var(--s-mezza)`. Ogni altra scala non intera (`--s: .5`) si arrotonda da sola al pixel dello schermo
  (`--pt`, il pixel della tessera).
- Solo le tessere del foglio ridotto `assets/u6/icone.png` (elenco in `icone.json` e in `U6.icone()`). Una tessera
  assente esce come un quadrato tratteggiato con `title` «tessera N non disponibile» e un avviso in console: va
  aggiunta al foglio in `mappa/strumenti/estrai_grafica.py`. La Mappa ha in più il suo foglio degli sprite
  (`sprite.png`, §5 bis «Mappa: lo schermo di gioco»); `tessere.png` intero lo carica solo Personaggi, per una figura
  dell'album che nel foglio ridotto non c'è.
- Il foglio ha tre sezioni, ognuna a righe intere di 16 tessere, che crescono solo in basso: le tessere dei gruppi
  fissi (`ICONE` in estrai_grafica.py: le sole che un foglio di stile può scrivere a mano, come la 409 del pulsante
  Salva), poi quelle del catalogo dei traguardi, poi (F5.3) le figure della pagina Personaggi, cioè il campo `sprite`
  di `dati/album.json` che non sta già sopra (`righe_fisse`, `righe_traguardi`, `righe_personaggi` in icone.json).
  Traguardi e figure si prendono sempre da `icone.json` / `U6.icone()`: un traguardo nuovo può farle scendere di una
  riga. Dopo `genera_album.py` si rigenera il foglio con `estrai_grafica.py`; Personaggi carica `tessere.png` solo se
  una figura dell'album non c'è.
- Le tessere 384-415 sono già pulsanti nel gioco: ricevono la classe `gia-pulsante` e dentro un `.pulsante` se ne
  vede solo la faccia (12×13 pixel, ritagliata spostando lo sfondo: un `clip-path` sfumerebbe i bordi).

### Pulsanti del gioco (navigazione, strumenti)

Quadrato di 20 pixel di gioco con faccia, luce, buio e ombra della famiglia e la tessera dentro, come le tessere
384-415. Famiglie (`data-famiglia`): `salmone` (di serie; i verbi del gioco), `magenta` (compagnia), `blu` (magia e
libro), `rosso` (attacco), `grigio` (salva). Sopra: la faccia prende la luce. Premuto (o `.premuto`): si sposta di
un pixel verso l'ombra. Scelto: la riga blu 09 sotto (`aria-current="page"` o `data-scelto` sul `.comando`).

```html
<!-- voce di navigazione con etichetta (come nella barra dei comandi) -->
<a class="comando" href="diario.php" aria-current="page" title="Diario">
  <span class="pulsante" data-famiglia="salmone"><?= tessera_html(691) ?></span><span class="etichetta">Diario</span></a>

<!-- pulsante di sola tessera: <button> con aria-label -->
<button type="button" class="pulsante" data-famiglia="blu" aria-label="Pagina seguente"><?= tessera_html(413) ?></button>

<!-- in riga: il pulsante e accanto l'etichetta (come nel rotolo «altro») -->
<button type="button" class="comando in-riga"><span class="pulsante">…</span><span class="etichetta">Nuova pagina</span></button>
```

Nel `.comando` il pulsante sta sopra l'etichetta, centrato con un margine arrotondato al pixel di gioco (non con
`align-items: center`, che con un avanzo dispari lo metterebbe a mezzo pixel); il `.comando.in-riga` lo mette
accanto, con l'etichetta 5 pixel sotto il bordo della faccia.

### Pulsanti dei moduli

Ogni `<button>` (che non sia `.comando`, `.pulsante`, `.come-link`, `.tag`, `.sigillo`) è costruito come «Continue»
di VELLUM1.SHP: faccia 40, luce 80 in alto e a destra con l'angolo 0f, buio 47 a sinistra e in basso, ombra 39;
testo in Pergamena 3e con l'ombra 3d e l'iniziale rossa come decoro. L'iniziale è solo una lettera: se il testo
comincia con una cifra o un simbolo («1º cerchio») comune.js mette al pulsante la classe `senza-iniziale`, anche ai
pulsanti che la pagina aggiunge o riscrive dopo. Il testo è centrato (serve ai pulsanti più larghi del testo, come i
numeri dei filtri) e va a capo se non entra; ma un pulsante che va a capo prende tutta la larghezza che ha e le sue
righe centrate cadrebbero a mezzo pixel: comune.js misura ogni pulsante dei moduli (un osservatore delle misure: vale
anche per quelli aggiunti dopo e al cambio di larghezza o di scala) e a quello che va su più righe dà la classe
`a-capo`, col testo a sinistra. Non serve fare niente; restano fuori i pulsanti `display: flex` o `grid`, che
allineano da sé. Un pulsante più largo del suo testo per una misura fissata dalla pagina (`width`, `min-width`, una
colonna) con un testo su una riga resta centrato: se l'avanzo può essere dispari, `text-align: left` nel foglio della
pagina.

```html
<p class="pulsanti">                                     <!-- fila di azioni, a destra -->
  <button type="button" class="pericolo">Elimina</button> <!-- rosso, testo pergamena -->
  <button type="button">Annulla</button>                  <!-- salmone -->
  <button class="salva">Salva</button>                    <!-- grigio con la faccia della tessera 409 -->
</p>
<button type="button" class="primario">Conferma</button>  <!-- l'azione principale: iniziale piu' viva -->
<button type="button" class="come-link">dividi da qui</button>
```

**Sempre `type="button"`** tranne l'unico pulsante d'invio di un modulo.

### Scelte e schede

```html
<div class="scelte" role="group" aria-label="Stato">
  <button type="button" class="attivo" aria-pressed="true">Tutti</button><button type="button" aria-pressed="false">Sbloccati</button>
</div>
<div class="schede" role="tablist" aria-label="Documento">
  <button type="button" role="tab" aria-selected="true">Compendio</button><button type="button" role="tab" aria-selected="false">Bestiario</button>
</div>
```

La scelta (`.attivo`, `aria-pressed="true"` o `aria-selected="true"`) è premuta, con la faccia chiara e la riga blu
sotto. Per l'accessibilità conviene `aria-pressed` (filtri) o `aria-selected` (schede), non solo la classe.

### Campi

`input`, `textarea`, `select`: fondo `--carta-2`, riga sotto `--linea-campo`, testo in Lettura (almeno 16 px, così
il telefono non ingrandisce la pagina), con l'interlinea arrotondata al pixel di gioco (26 px e non 25,5: il campo è
alto un numero intero di pixel di gioco e ciò che segue non scivola di mezzo pixel). La tendina ha una freccia di
pixel. Il cursore (`input type="range"`, l'ora della Mappa) ha il binario della barra di fiamma vuota (orlo e vuoto)
e un pomello quadrato come i pulsanti del gioco. Le caselle:

```html
<label class="interruttore"><input type="checkbox"> Scansione della pagina</label>   <!-- spuntata: l'ankh -->
<label class="interruttore"><input type="radio" name="t" value="a"> Pergamena</label>   <!-- scelta: il pallino -->
<div class="scelte-in-riga"> …più .interruttore in fila… </div>
<fieldset><legend>Fondo</legend> … </fieldset>
<p class="errore-modulo" role="alert">Manca il titolo.</p>
```

Nei `dialog` le `label` normali vanno a capo e i campi prendono tutta la larghezza. L'`.interruttore` mette la
casella a metà dell'etichetta: se l'etichetta va su più righe, meglio la casella accanto alla prima riga
(`align-items: flex-start` e un `margin-top` arrotondato al pixel dello schermo, come nel pannello Preferenze).
Gli interruttori di spoiler delle pagine non ci sono più (§«Livello di spoiler»).

### Cornici: rotolo, cartiglio, vellum

| Classe | Immagine | Per |
|---|---|---|
| `.rotolo` | `rotolo.png` (NEWMAGIC.BMP: smusso grigio a sinistra, rullo a destra) | finestre di cronaca, dialoghi, avvisi, popup, editor, «altro» |
| `.cartiglio` | `cartiglio.png` (i cartigli del finale) | pagine di lettura, traguardi sbloccati, missioni |
| `.vellum` | `vellum.png` (VELLUM1.SHP) | schede alte, la scheda del personaggio |
| `dialog` | come il rotolo | tutte le finestre di dialogo |

```html
<section class="rotolo" aria-labelledby="t-cronaca">
  <h2 id="t-cronaca" class="nascosto">Cronaca</h2>
  <ol class="messaggi">…</ol>
  <p class="prompt">&gt;<span class="ankh-gira" aria-hidden="true"></span></p>
</section>
<article class="cartiglio"><h3>La missione dell'Avatar</h3><p>…</p></article>
```

Come funzionano (per non romperle):

- la cornice e il fondo stanno su **`::before`** (dietro il contenuto): **non usate `::before`** su questi elementi
  (`::after` è libero, tranne sugli `.avviso`, che lo usano per l'ankh);
- il padding di serie tiene il testo dentro le fiamme: se lo cambiate, non scendete sotto le fette
  (rotolo 13 11 12 9, cartiglio 7 8 5 7, vellum 7 7 8 8 pixel di gioco);
- le tessere dei lati cadono a pixel interi solo con la parità giusta della misura (`cornici.json`): la funzione
  `U6.cornici` misura ogni riquadro e accorcia la cornice di quel che serve con `--agg-largo` e `--agg-alto`, anche
  per quelli che la pagina aggiunge dopo (un osservatore li trova da solo). Non occorre fare niente; per un riquadro
  creato fuori dal documento e misurato prima di inserirlo si chiama `U6.cornici(elemento)`;
- la pergamena delle immagini è trasparente: il fondo è `--fondo-cornice` (di serie `--carta`), quindi a lume di
  candela diventano scuri da soli;
- solo `repeat`, mai `round` (che riscala le fette di un fattore non intero).

Dialoghi: `<dialog>` con dentro un `<form method="dialog">` (il `form` scorre se il dialogo è alto); larghezza di
serie `min(480px, 100vw - 24px)`; il fondo della pagina si oscura col retino (un pixel sì, uno no). Il browser
centra il dialogo, anche a mezzo pixel: comune.js lo riporta al pixel intero con `--sposta-x` e `--sposta-y`
(`translate`), quando si apre, quando cambia misura e quando cambia la finestra. Non usate `translate` sui dialoghi.

### Scheda semplice

`.scheda`: un riquadro di pergamena col filo di fiamma e l'ombra verso sud-ovest, per raggruppare senza cornice di
fiamme (anche `details.scheda` con `summary` in Narrativa).

### Avvisi

```html
<div id="avvisi" class="avvisi" aria-live="polite"></div>
<!-- ogni avviso: --> <div class="avviso"><strong>Traguardo sbloccato</strong><br>Il primo mantra</div>
```

Piccoli rotoli in basso a destra, sopra la barra del telefono, nel carattere dei messaggi, con l'ankh che gira in
coda. Gli avvisi del gioco li fa `avvisi.js` su ogni pagina (tipi in `TIPI`, voci nelle Preferenze); dall'onda 3 anche
«Traguardo sbloccato» e «Passo compiuto», dalle ultime righe che `azione=vivo` porta in `cronaca.novita`. `.avviso.via` lo nasconde (la pagina lo toglie un momento dopo, come oggi). Ogni avviso è un rotolo: la cornice
è quella di `.rotolo` e `U6.cornici` lo misura da solo quando entra nella pagina.

### Barre di fiamma

```html
<div class="barra-fiamma" role="progressbar" aria-valuenow="40" aria-valuemin="0" aria-valuemax="100"
     aria-label="Destard"><span style="width:40%"></span></div>
<div class="barra-fiamma piccola">…</div> <span class="numero">640/1000</span>
```

**Un conto «n/soglia» si scrive in un modo solo** (onda 3): `U6.contoBarra(n, soglia, etichetta, misura)` dà la barra con il
conto accanto (`.riga-barra`), `U6.misuraConto(condizione, n, soglia)` il conto breve e quello per esteso («5/6», «5 su 6»;
in ore per le condizioni a tempo). In un elenco, `--cifre: U6.cifre(brevi)` sull'elenco: le barre finiscono tutte allo
stesso punto. Lo usano i «Quasi fatti» del Diario e dei Traguardi.

(`.barra-avanzamento` è lo stesso componente.) I gradini della rampa 34-3a, chiari in alto; il contorno `--orlo`; la
parte vuota `--vuoto-barra`. Il testo «n su soglia» va accanto, in `.numero`.

### Sigilli ed etichette

```html
<a class="tag" href="quaderno.php?tag=moonglow">#moonglow</a>          <!-- sigillo di ceralacca 04, testo 31 -->
<button type="button" class="tag attivo" aria-pressed="true">#rune <small>3</small></button>
<span class="sigillo-ankh" role="img" aria-label="Sbloccato"></span>  <!-- oro 36 con l'ankh in 48 -->
<span class="bollo">solo ScummVM</span>                                <!-- etichetta breve -->
```

Gli angoli dei sigilli sono tolti a gradini di un pixel (due per il sigillo d'oro), senza diagonali. Col fuoco da
tastiera il sigillo perde il ritaglio, così il contorno tratteggiato si vede. Il conto dentro il tag (`<small>`) ha
lo stesso corpo 8 del nome, in 80 (in 31 sopra e quando è scelto).

Il **bollo** ha il contorno di un pixel nel colore del testo (`--spento`; `.bollo.stima` degli Annali in 04). È
alto 12 pixel di gioco: la riga di testo (10) e sotto due pixel, uno per le discendenti e uno di stacco, perché il
bordo non copra la g o la p (le copriva anche su una riga sola, fino alla F5.2). Dodici, pari: centrato in una fila
resta a pixel interi.

- In una riga di testo nei font del gioco sta **sulla linea di base** di quello accanto (`vertical-align: baseline`):
  la riga si allunga di due pixel di gioco sotto, a pixel interi. Con `middle`, per l'altezza x del font (5 pixel),
  cadrebbe a mezzo pixel con le scale 1× e 3×. Una pagina che lo vuole in cima alla riga mette `vertical-align: top`
  (così negli Annali): il suo testo resta alla stessa altezza di quello accanto.
- In una fila flex con `align-items: center` resta a pixel interi, ma il suo testo sale di un pixel di gioco rispetto
  al testo accanto, perché i due pixel in più stanno solo sotto. Lì il foglio della pagina gli dà
  `margin: var(--px) 0 calc(-1 * var(--px))`: il posto che occupa nella fila diventa simmetrico intorno alla riga di
  testo e le linee di base coincidono a ogni scala (provato sulle carte dei Traguardi a 1×, 2×, 3× e automatica, con
  i bolli che vanno a capo: fra una cornice e l'altra resta un pixel). Oggi i Traguardi non lo fanno ancora (§8).
- In un testo in Lettura (l'esito delle richieste nel Diario) la linea di base lo tiene a pixel interi nelle prove
  (1×, 2×, 3× e automatica a densità 1 e 2). Chi cambia l'interlinea di quel testo lo riprovi, oppure lo mette in un
  blocco suo accanto al testo, come `.in-arrivo` degli Annali.
- Di serie non va a capo. Dove non entra (carte strette, scala 3× sul telefono) il foglio della pagina gli dà
  `white-space: normal; max-width: 100%` (e `overflow-wrap: anywhere` se una parola da sola non entra), con un
  trattino morbido dove conviene spezzare (`'al salva\u00adtaggio'` in traguardi.js); ogni riga in più aggiunge 10
  pixel.

### Tabelle come la scheda del personaggio

```html
<table class="tabella-scheda">
  <caption>Avatar</caption>
  <thead><tr><th>Caratteristica</th><th class="numero">Valore</th></tr></thead>
  <tbody><tr><td>FOR:</td><td class="numero">15</td></tr> …</tbody>
</table>
```

Pergamena, intestazioni in Narrativa col filo sotto, righe punteggiate a pixel, numeri a destra. Le etichette del
gioco italiano sono in `traduzione/scummvm_extra.po` (FOR:, DES:, INT:, Magia, Salute, Liv/Esp).

### Movimento del gioco

| Markup | |
|---|---|
| `<span class="ankh-gira" aria-hidden="true"></span>` | l'ankh che gira (glifi U+E000-E003, `steps(4)`) |
| `<p class="prompt">&gt;<span class="ankh-gira" aria-hidden="true"></span></p>` | il prompt dei messaggi |
| `<p class="continua">Altri eventi</p>` | la freccia «continua» (U+E004) che lampeggia |
| `<p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>` | stato di caricamento |

L'ankh fermo è `☥` (U+2625) in U6 Pergamena (anche ♂ U+2642, ♀ U+2640, le frecce e il pallino •): è un glifo del
font del gioco, non un simbolo Unicode qualunque, e va in inchiostro. Tutto si ferma con `prefers-reduced-motion`.

### Testata, telefono, preferenze

- **Riga di data** (`#riga-data`): la forma del gioco, `" 7-04-0161"` (con «Vento:» solo quando `vivo.json`
  porterà il campo `vento`, codifica di OBJLIST 0-7 e 255); la data per esteso nel suggerimento e per i lettori di
  schermo. Grigia (`.spento`) se il gioco non è acceso: è l'ultimo stato noto.
- **Cielo** (`#cielo`): canvas 144×20 ingrandito a pixel interi; lo disegna `cielo.js`. Sta sotto la riga di data, a destra.
- **Famiglie e riga di stato** (onda 3): sopra ogni gruppo il suo nome (`data-nome`, `::before`); col puntatore o il fuoco su
  una sezione la riga (`#riga-stato`) dice il suo nome, che cosa contiene (`'stato'` in `SEZIONI`) e un fatto vivo dove c'è
  («25 sbloccati»), e i nomi delle famiglie intanto si nascondono. Una sezione nuova porta il suo `'stato'`.
- **Telefono**: `.barra-telefono` fissa in basso con Mappa, Diario, Personaggi (se c'è, altrimenti Traguardi)
  e «altro» (freccia magenta 388) che apre il rotolo `#altro` con i tre gruppi e le Preferenze (il Quaderno è lì: con
  cinque voci i nomi non entravano). Ogni voce ha il nome sotto (onda 3): `nomiTelefono` di comune.js li mette a pixel
  interi, su due righe sfalsate se in una non entrano (`nomi-sfalsati`), e se nemmeno così lascia quello della sezione
  aperta (`nomi-stretti`). Le voci
  stanno in colonne di un numero intero di pixel di gioco (`--voci`, lo scrive `barra_telefono()`). Se la riga di
  data e il cielo non entrano insieme (scala 3×), `U6.adattaTestata` toglie il cielo e poi la data, come sul computer.
- **Fascia nera**: logo e motto. Il motto sta a metà della fascia con un `padding-top` arrotondato al pixel dello
  schermo, non con `align-items: center` (a densità 1,25 cadeva a mezzo pixel). Se il motto accanto al logo non entra
  (con la scala 3× fra 701 e 880 px circa), `U6.adattaTestata` lo toglie (classe `senza-motto` su `<html>`) invece di
  lasciarlo tagliare dalla fascia; sotto i 700 px il motto non c'è.
- **Rotolo «altro»**: largo 128 pixel di gioco, a destra sopra «Altro». Con la scala 3× sul telefono non entra (375
  px sono 125 pixel di gioco): allora è largo quanto lo schermo meno un pixel di gioco per lato, si sposta verso il
  bordo destro quanto serve per non uscire a sinistra, e i margini dentro la cornice cedono fino alle fette (9 a
  sinistra, 11 a destra): le voci entrano fino a 360 px. Più stretto ancora (320 px con 3×), le etichette vanno a capo
  invece di finire sotto il rullo.
- **Preferenze**: `<dialog id="preferenze">` scritto da `piede()`; lo apre qualunque elemento con
  `data-apri-preferenze` (c'è nella barra dei comandi e nel rotolo «altro»; le pagine lo mettono accanto alla riga
  che dice il livello di spoiler). Chiuso, rimette il fuoco su chi l'ha aperto; se era il pulsante nel rotolo
  «altro», che intanto si è chiuso, su «Altro». Quattro gruppi: Fondo, Scala dei pixel, Testo (valgono per il browser,
  in localStorage) e Spoiler (vale ovunque: sul server, §«Livello di spoiler»). Scegliendo un livello di spoiler, una
  riga sotto dice se il server l'ha salvato.

### Livello di spoiler (D19)

Un solo livello per tutto il sito, scelto nelle Preferenze e salvato sul server (tabella `impostazioni` di
appunti.sqlite, `api.php?azione=impostazioni`), quindi uguale su ogni dispositivo. Sostituisce gli interruttori delle
pagine («Mostra anche i passi non ancora compiuti» del Diario, «Rivela i segreti» dei Traguardi): una pagina nuova
non ne aggiunge altri.

| Livello | Nome | Che cosa si vede |
|---|---|---|
| `0` | Nessuno | niente passi futuri, niente segreti, nessuna carta con `spoiler` ≥ 1 (si può dire quante sono, non che cosa dicono) |
| `1` | Prudente (di serie) | i passi futuri coperti come prima (si scoprono uno alla volta dove la pagina lo prevede), i segreti coperti; le carte con `spoiler` 1 si vedono, ma senza i dettagli che svelano (il titolo sì, la descrizione no); quelle con `spoiler` 2 no |
| `2` | Tutto | ogni passo, ogni segreto, ogni descrizione |

Che cosa fa oggi ogni pagina (il commento di `pannello_preferenze()` in comune.php rimanda qui):

| Pagina | 0 Nessuno | 1 Prudente | 2 Tutto |
|---|---|---|---|
| Traguardi | non si vedono i segreti non sbloccati né le carte con `spoiler` 1 o 2: sotto la griglia si dice quante sono e perché; niente barra della profondità sull'ingresso di un sotterraneo se la carta del fondo è nascosta (svelerebbe quanti livelli ha) | i segreti coperti (titolo in rune, «Si rivelerà quando lo sbloccherete»); le carte con `spoiler` 1 col solo titolo, la descrizione velata; quelle con `spoiler` 2 nascoste e contate | tutto, segreti compresi |
| Diario, «La storia» (onda 4; la compone `inc/api_diario.php`) | i capitoli chiusi, con epigrafe e racconto; degli altri solo che la storia continua | come Nessuno, e quanti capitoli mancano | anche i titoli dei capitoli da chiudere e che cosa fare; l'epigrafe e il racconto restano per quando si chiudono |
| Diario (missioni) | delle missioni cominciate solo i passi compiuti; anche i passi da spuntare a mano restano coperti e contati fra i nascosti | come Nessuno, ma i passi che il diario non vede da solo si scoprono uno alla volta («scopritelo per spuntarlo») | tutte le missioni, anche quelle non cominciate, con ogni passo |
| Statistiche | il codex e il muro dei ritratti contano ciò che manca, senza nominarlo; nel libro mastro dei mercanti (solo ScummVM) il nome di chi ha una bottega porta al suo listino nel Manuale se il livello mostra quella bottega (F6.8: `U6.Botteghe.vista`, chi sta nel libro mastro si è incontrato) | come Nessuno | ciò che manca si nomina, segreti compresi; i ritratti ignoti si vedono, spenti dal retino; il libro mastro porta al listino anche la bottega con `spoiler` 2 |
| Mappa | la mappa esplorata (F5.4) vela le zone mai attraversate, ed è sempre accesa; col velo acceso sotto il velo pieno non si disegnano luoghi, personaggi e oggetti, e la ricerca del prompt non trova ciò che vi sta sotto, su nessun livello. Gli strati della cronaca (calore, via percorsa) mostrano solo ciò che si è vissuto | il velo c'è in «Mostra» ma di serie è spento: si accende a scelta, e il browser ricorda la scelta (`accesi.esplorata`); acceso, fa come con Nessuno (decisione del 30 settembre, che sostituisce il contratto F5.4) | come Prudente |
| Personaggi | chi non si è incontrato è una sagoma (lo sprite in cinque grigi della tavolozza) col nome «???» e il luogo in chiaro, e non si apre; nella scheda delle missioni solo i passi compiuti; il filtro «Solo chi ha qualcosa da dirvi» non c'è | come Nessuno, più il filtro «qualcosa da dirvi» (segna chi conta per una missione cominciata, senza dire perché) | ogni figurina si vede e si apre, chi non si è incontrato sotto il retino della carta (come il muro degli Annali); ogni passo delle missioni |
| Archivio | schermate e salvataggi sono ciò che si è vissuto: il livello non li cambia | | |
| Virtù (onda 2, `virtu.php`) | dei cerchi e delle schede delle virtù solo ciò che è accaduto (missioni cominciate coi passi compiuti, rune, santuari, traguardi sbloccati, ombre in cui si è caduti, karma); il resto si conta («Ancora da scoprire: …»); il mantra dopo il santuario, la statua e la sillaba gargoyle dopo averla ascoltata; la battuta che lega una voce al suo nodo gargoyle (`legami`, onda 4) solo a voce compiuta; il cerchio dei gargoyle non c'è finché la partita non arriva fra loro (`svela` di `virtu.json`). L'epilogo si apre solo a finale visto: prima i testi non partono nemmeno dal server (`inc/api_epilogo.php`); a finale visto solo i fili presi in mano | come Nessuno, più i titoli dei traguardi non segreti con `spoiler` 0 o 1 ancora da sbloccare, e il cerchio dei gargoyle coperto («Un altro cerchio») | ogni missione, passo, traguardo, mantra, ombra e il cerchio dei gargoyle; l'epilogo anche prima del finale, come anteprima chiesta col pulsante (`anteprima=1`, che il server accetta solo con «Tutto»), con «Le strade non prese» |
| Manuale, libro «Botteghe» (F6.6, D38 a, D39 a) | per intero solo le botteghe di chi si è incontrato; delle altre l'insegna, il mestiere generico e la città, «???» al posto del nome, niente ore né listino («il listino si vede quando lo conoscete»); quelle con `spoiler` 1 di chi non si è incontrato e quella con 2 (Wanda) non ci sono. Delle voci solo quelle senza `spoiler`, le altre contate («si scoprono più avanti»); in «Che cosa non c'è» e nella descrizione dell'insegna niente nomi di chi non si è incontrato, e sopra il loro livello il testo breve; delle prove solo quelle che il livello lascia vedere e che non nominano chi non si vede; niente giri di denaro né difetti dell'originale | ogni bottega tranne quella con `spoiler` 2; le voci con `spoiler` 1 col solo nome, senza prezzo, quelle con 2 nascoste e contate; «Che cosa non c'è» senza i nomi delle botteghe che non si vedono intere, e in breve sopra il suo livello; niente giri di denaro né difetti dell'originale | ogni bottega e ogni voce coi prezzi, i giri di denaro (D39 a) e i difetti dell'originale |
| Mappa, strato «Botteghe» (F6.6) | un segno per ogni bottega che il Manuale mostra, anche di chi non si è incontrato: l'insegna, aperta o chiusa (sotto il retino), nel posto del banco all'ora della carta; nel popup di chi non si è incontrato «???» al posto del nome e niente listino. Le botteghe che il Manuale non mostra non hanno segno; col velo della mappa esplorata acceso, sotto il velo niente segni, come per i luoghi | le prime voci del listino nel popup: quelle con `spoiler` 1 col solo nome («—» al posto del prezzo), le altre contate («E altre N voci») | ogni bottega, ogni voce |
| Biblioteca (onda 2: testi letti, taccuino dei mantra, canzoniere) | solo i testi letti, i mantra, le sillabe, le parole gargoyle e le canzoni sentiti nelle conversazioni registrate o letti; i mantra delle otto virtù per nome, «???» quelli non ancora noti (noto anche chi lo ha pronunciato a un santuario); il resto contato in tutto; il Mantra della Singolarità solo a passo `sacra_missione/mantra` compiuto | come Nessuno, ma i testi non letti contati per tipo | anche ciò che non si è letto o sentito, spento e segnato «non ancora…»: i testi interi, i mantra con chi li insegna, le canzoni col titolo e chi le canta (le parole vengono dalla partita, non ci sono) |
| Biblioteca, le collezioni (onda 4) | solo quelle di cui si è letto un pezzo, con le caselle vuote in sagoma («lapide da trovare»); le altre contate | tutte e cinque, con le caselle vuote in sagoma | anche il titolo e il luogo di ciò che manca, nel suggerimento della casella |
| Biblioteca, la Cronologia di Britannia (onda 4; la compone l'API) | solo le ere di cui si è letto un libro o sentita una voce, e di quelle solo ciò che si è trovato; niente note sulla saga (lo dice una riga in fondo); le altre ere contate | come Nessuno, con le note sulla saga (chiuse) e quanti ricordi restano in ogni era cominciata | tutte le ere, i libri non letti spenti e le voci non sentite: chi le racconta e dove, mai le parole |
| Mappa, «Come ci arrivo» (onda 4; `assets/strade.js`, `inc/api_mappa.php`) | mete: i luoghi, le stanze e le botteghe fuori dal velo e le persone conosciute; niente passo del momento; se una chiave, una porta segreta, una magia o una leva manca, solo che «c'è un passaggio che non avete ancora aperto», uguale per tutte e senza dire dove; se non ci si arriva né a piedi né per mare, solo che serve un'altra strada; di una persona conosciuta che adesso è sotto il velo, che la strada non si dice. Le mete della guida del pellegrino valgono sempre, anche sotto il velo | come Nessuno (il velo se lo si è acceso), più il passo del momento e se serve un portale o si arriva dall'aria | ogni persona, e le strade passano da ogni porta e da ogni campo di energia, dicendo quale e come; portale della Sfera delle Lune e mongolfiera per nome |
| Guida del pellegrino (onda 4, `guida.php`) | «Il primo giorno» intero (non svela niente) e il primo gradino di «Quando vi perdete»: le parole evidenziate e mai chieste a chi si è incontrato | anche il secondo e il terzo gradino: l'indizio del prossimo passo e, a chi lo chiede, la strada | come Prudente |
| Leggio (onda 4; i testi li filtra `inc/api_leggio.php`, anche per il telefono; il velo sulla carta lo disegna la pagina) | la carta velata dove non siete stati, i titoli delle missioni con «C'è ancora qualcosa da fare», chi conoscete; gli altri contati | la carta intera, il prossimo passo col suo indizio e «siete vicini», chi conoscete; gli altri contati | i nomi di tutti e dei posti |

Nelle botteghe, a ogni livello, una bottega o una voce col suo passo (`scopre`, o `missione` del catalogo) si scopre
appena il passo è compiuto, come nel Diario. La regola è una sola per il Manuale, la Mappa e la sezione «Bottega» della
scheda dei Personaggi: `U6.Botteghe.vista` e `U6.Botteghe.voci` di comune.js (`comune.js:779-804`).

Una pagina nuova che usa il livello si aggiunge alla tabella.

Come si usa in una pagina:

```js
// prima del primo disegno: il livello e' gia' noto se la pagina lo porta con se' (quasi sempre), se no arriva da api.php
Promise.all([caricaDati(), U6.spoilerPronto()]).then(disegna);
// quando cambia (dalle Preferenze, o da un altro dispositivo: lo si rilegge quando la pagina torna visibile)
document.addEventListener('u6:spoiler', function (e) { disegna(); /* e.detail.spoiler: 0, 1 o 2 */ });
// dentro disegna(): U6.spoiler() e' il valore corrente
var livello = U6.spoiler();
```

- `testata()` legge il livello in sola lettura da appunti.sqlite e lo mette nella pagina (`#u6-impostazioni`):
  comune.js lo conosce prima del disegno, senza richieste. Senza il database o la tabella vale 1; se il database non
  si legge (occupato oltre un secondo, rovinato) la pagina non lo porta e comune.js lo chiede ad `api.php`.
- Se `api.php` non risponde (404, 500, niente rete) o risponde senza un livello valido, resta quello noto, e al
  primo caricamento quello di serie, 1: nessuna pagina deve restare vuota o mostrare di più per un errore.
- Lo si rilegge da `api.php` (una richiesta per volta) quando la pagina torna visibile (da un'altra scheda, sul
  telefono) e quando torna dalla cache del browser con Indietro o Avanti; una risposta partita prima di una scelta
  fatta nella pagina non la disfa. L'evento `u6:spoiler` parte solo quando il valore cambia davvero.
- Una scelta nelle Preferenze vale subito (evento), anche se il server non la salva: il pannello lo dice, e alla
  pagina dopo torna quello del server.
- Nella pagina, una riga dice il livello in uso e che cosa nasconde, con un pulsante `.come-link` con
  `data-apri-preferenze` («Si cambia nelle Preferenze»), come nel Diario e nei Traguardi.

### Tendine e «Vai a…» (onda 3)

`.menu-tendina` è una lista di comandi sopra la pagina (`role="menu"`, voci `role="menuitem"`, `.stacco` per un filo sopra,
`.sotto` per una voce rientrata): la usano le azioni di una riga del Diario (un solo menu per tutte le righe, `apriMenu` di
diario.js: tre punti a pixel in alto a destra invece di una riga di collegamenti) e **«Vai a…»**, che `comune.js` mette da
sé in basso a destra nelle pagine oltre le tre schermate, con «Torna su» e i titoli della pagina (`TITOLI_INDICE`). Frecce,
Invio, Esc; il fuoco torna a chi l'ha aperta. Il **piede** (`#piede-sito`) e le Preferenze dicono la versione del progetto
(`dati/versione.json`, che scrive `pubblica.sh`; se manca, niente numero).

### La voce e i nomi (onda 3)

Il sito dà del **voi** a chi gioca, come il gioco, i suoi personaggi e il manuale: «Chi avete conosciuto», «Si cambia nelle
Preferenze», «Riprovate fra poco». Il «tu» resta solo nelle citazioni (le battute, le canzoni) e in ciò che scrive il
giocatore. I nomi dei comandi restano secchi («Mostra», «Scarica», «Chiudi»). Niente gergo di lavorazione a schermo: fasi
(F5.2), prove (P8), flag, uova, percorsi dei sorgenti. Un nome solo per ogni cosa: **Annali** (non Statistiche), **record** (non
primati), **Cadute** (non morti), **Arrivi** le righe della cronaca e *Luoghi visitati* i luoghi distinti, **Un'altra strada** un
passo escluso; i nomi brevi degli incantesimi sono quelli del libro del gioco (`motore/spellbook` di `scummvm_extra.po`).
Una data di gioco nei testi è `U6.dataGioco` («6 luglio 161, ore 19:05»); accanto a un'ora reale tutte e due hanno
l'etichetta («in Britannia», «reale»).

### Stampa

Via testata, cornici, fiamme, nero, pulsanti e animazioni; restano i caratteri e l'inchiostro 48 su bianco, anche
a lume di candela. `.pagina` torna nel flusso e si stampa per intero.

---

## 5 bis. I pezzi delle pagine (F5.2 e F5.3)

Non sono in base.css: stanno nel foglio della loro pagina. Sono qui perché chi tocca quella pagina, o ne scrive una
simile, sappia che cosa c'è già e con quali regole.

### Quattro soluzioni della F5.3 da riusare

- **Immagini a mezzo pixel di gioco** (le miniature 160×100 delle schermate, metà dello schermo del gioco): il loro
  pixel è quello della mezza tessera, un numero intero di pixel dello schermo vicino a 1 px CSS,
  `--pt-mini: max(var(--pixel-schermo), round(calc(var(--s-mezza, .5) * var(--px)), var(--pixel-schermo)))`, e
  l'immagine è larga `calc(160 * var(--pt-mini))`: sempre netta, a ogni scala e densità (`.fotogramma`
  dell'Archivio, `.schermate-scheda` dei Personaggi).
- **La scala intera la scrive lo script** quando dipende dal posto (il monitor dell'Archivio): in pixel dello schermo
  il multiplo intero più grande che entra, `k = floor(posto × devicePixelRatio / larghezza)`, e poi
  `width = larghezza × k / devicePixelRatio` px (così a densità 1,25 una schermata va a 2,4× e resta netta). Si
  ricalcola con un `ResizeObserver`, a `resize` e a `u6:preferenze`, e una scritta accanto dice la scala. Solo
  un'immagine che non entra nemmeno a 1× si riduce (`.ridotta`, `image-rendering: auto`), e la scritta lo dice.
- **Mezze tessere in linea con il testo di lettura**: `vertical-align: top` e poi
  `position: relative; top: max(0px, round(down, calc((var(--interlinea-lettura) - 16 * var(--pt)) / 2), var(--pixel-schermo)))`.
  Con `middle` cadrebbero a frazioni di pixel e con loro tutto ciò che viene sotto (`.sulla-mappa` e
  `.avviso-ritratto` dell'Archivio).
- **Campi in fila con le tendine**: `input type="date"` e simili hanno un'altezza loro, che a densità 1,25 cade a
  mezzo pixel e sposta ciò che segue. In una fila di filtri tutti i campi prendono l'altezza della tendina,
  `height: calc(round(up, 1.5em, var(--px)) + 3 * var(--px))` (`.campo-filtro` dell'Archivio).

### Grafici (`U6.Grafici`, assets/grafici.js)

Grafici a pixel senza librerie. Il file si carica solo dove serve (`piede(['assets/grafici.js',
'assets/<pagina>.js'])`); ogni funzione riceve dati semplici e restituisce testo HTML da mettere con `innerHTML`.

- Un SVG ha il `viewBox` in pixel di gioco ed è largo `calc(N * var(--px))`, con `shape-rendering: crispEdges` e ogni
  forma a coordinate intere: bordi netti a ogni scala. Le linee sono rettangoli larghi un pixel, mai tratti che il
  browser sfuma. Le scritte sono in U6 Pergamena a 8 (ogni carattere largo 8 pixel di gioco, `U6.Grafici.CARATTERE`):
  la larghezza di un testo si sa prima di disegnarlo, e un testo allineato a destra cade comunque su un pixel intero.
- I colori sono classi, cioè token della tavolozza: il lume di candela li cambia da solo. Gli unici colori scritti
  nello script sono quelli delle mappe di calore (immagini `data:` disegnate su un canvas), con l'indice accanto.
- Ogni grafico è una `<figure class="grafico">` con il titolo (`.grafico-testa`), la descrizione
  (`.grafico-descrizione`), il disegno (`.grafico-disegno`: se è più largo del riquadro scorre lui, non la pagina) e
  la tabella dei numeri (`.grafico-numeri`, nascosta). Il pulsante «Mostra i numeri» (`.mostra-numeri`, con
  `aria-expanded`) scambia disegno e tabella: il colore non è mai l'unica informazione. Un solo ascoltatore per la
  pagina, anche per i grafici disegnati dopo.

| Funzione | |
|---|---|
| `figura(o)` | la cornice comune: `{ titolo, descrizione, disegno (HTML), tabella, classe }` |
| `tabella(t)` | `{ intestazioni, numeriche: [bool], righe, didascalia }` → una `.tabella-scheda` |
| `barre(voci, opz)` | barre orizzontali con la rampa della fiamma (33 in alto, 3a in basso) o, con `classe`, un colore pieno col contorno 00 (le fasce del karma). `voci: [{ nome, valore, testo, tessera, titolo, classe }]`, `opz: { titolo, descrizione, larghezza, nomeMax, massimo, intestazioni }`. Se alla barra restano meno di 64 pixel il nome va sopra (`.impilate`), e se al valore non ne restano 40 il valore va sotto (`.a-capo-valore`) |
| `colonne(voci, opz)` | una colonna per voce (per sessione), larga fino a 16 pixel, faccia 39 con la luce 36 e il buio 3b; se non entrano tutte restano le ultime |
| `gradini(punti, opz)` | una linea a gradini (karma, oro: cambiano a scatti), con le bande delle fasce (`bande: [{ da, a, classe, nome }]`) e i segni degli assi (`segniY`, `segniX`) |
| `calendario(giorni, opz)` | 53 settimane, una casella di 5 pixel per giorno, cinque livelli (`--livello-0…4`) con la legenda «meno … più» |
| `orologio(matrice, opz)` | giorno per ora: caselle di 7 pixel se la larghezza arriva a 203, se no di 5 |
| `lineaMinima(valori, opz)` | la piccola linea di tendenza (48×12, solo l'SVG) |
| `calore(celle, opz)` | una mappa di calore come immagine `data:` (`{ lato, cella, rampa, massimo, retino }`); `null` senza canvas |
| `legendaCalore(rampa)` | la legenda «poco … molto» di una rampa |
| `RAMPE` | le rampe del calore, sei gradini dal poco al molto: `ambra` (presenza), `fuoco` (cadute), `mare` (nave e mongolfiera). Sono le stesse di `RAMPE` in app.js (la Mappa non carica grafici.js): «Aprite il calore sulla Mappa» porta dall'una all'altra, quindi chi ne cambia una cambia l'altra |
| `numero(v)`, `chiaveGiorno(d)`, `CARATTERE` | `1.234.567`; `'AAAA-MM-GG'`; 8 |

Le regole CSS dei grafici (`.grafico-svg` e le sue classi di colore: `.scritta`, `.filo`, `.linea`, `.contorno`,
`.banda-a`/`-b`, `.fascia-0…4`, `.fiamma-0…7`, `.colonna`, `.colonna-luce`, `.colonna-buio`, `.livello-0…4`; poi
`.barre`, `.barra-voce`, `.barra-icona`, `.barra-nome`, `.barra-misura`, `.barra-svg`, `.barra-valore`,
`.legenda-livelli`) sono nel blocco «I grafici» di `pagine/statistiche.css`, con la rampa `--livello-0…4` (32 36 38
3a 3d; a lume di candela rovesciata, 8d 3b 39 37 33, perché sul fondo scuro il molto sia il più chiaro). **La prima
altra pagina che usa `U6.Grafici` sposta quel blocco in base.css.**

### Mappa: gli strati della cronaca (mappa.css §4, index.php, app.js «strati dalla cronaca»)

| Classe | |
|---|---|
| `.strati-cronaca` | il blocco di «Calore» e «La via percorsa» nel pannello «Mostra» |
| `.opzioni-strato` | le opzioni di uno strato acceso, rientrate sotto il suo nome (14 pixel di gioco: la casella e lo stacco); `hidden` a strato spento |
| `.campo-strato` | un'etichetta con sotto la tendina o il cursore, larghi quanto il pannello |
| `.rampa` con `.rampa-passi` | «poco [gradini] molto»: sei gradini di 8×6 pixel di gioco col contorno 00, colorati da app.js con la rampa della metrica |
| `.legenda-via`, `.chiave-legenda`, `.tratto-via[data-via="piedi\|mare\|cielo"]` | la legenda della via: in una colonna di 12 pixel di gioco il segno (il tratto 0e, 0b o 0d col contorno 00, un pallino, un segno d'evento), messo a metà della riga con un margine arrotondato, non con `align-items: center` |
| `.pallino[data-colore="calore\|via\|inizio\|fine\|ripresa"]` | i colori nuovi dei pallini: 37, 0e, 0a, 0c, 0f |
| `.segno-via`, `.segno-pallino`, `.segno-evento-via` | i segni sulla mappa (`divIcon` di Leaflet): i pallini di inizio, fine e ripresa; gli eventi del diario come mezza tessera del loro tipo su un cartellino di pergamena 31 col contorno 00 (il popup elenca gli eventi di quel punto) |
| `.via-tratto` | i tratti SVG della via, `crispEdges` |
| `.calore-immagine[data-velatura="1…4"]` | l'immagine del calore, un pixel per zona di 8×8 caselle, ingrandita a pixel netti. La velatura non è un'opacità: è una maschera a retino di 2×2 pixel di gioco (un pixel su quattro, due a scacchi, tre, tutti), così i colori restano quelli della tavolozza |
| `#voce-esplorata`, `.pallino[data-colore="esplorata"]` | «Mappa esplorata» (F5.4): la casella (spuntata e ferma solo con lo spoiler «Nessuno», che impone il velo; con «Prudente» e «Tutto» di serie spenta, e la scelta resta nel browser), sotto il perché (`U6.Esplorata.perche`) con «Cambialo nelle Preferenze» e la riga di stato del modulo (`info().testo`); il pallino nel colore della carta velata, 32 (8e a lume di candela). app.js usa `U6.Esplorata.obbligato(s)` e `acceso(s, scelta)`; col velo spento non rifà niente quando il modulo annuncia una zona nuova |

### Mappa: lo schermo di gioco (F5.4; mappa.css, index.php, app.js, disegno.js)

`PROGETTO_F5.md` §5.5 con le decisioni del 30 settembre 2026. La carta a sinistra, a destra la colonna delle viste
del gioco. Le misure sono in pixel di gioco.

| Classe | |
|---|---|
| `.colonna` (`#pannello`) | la colonna: l'orlo di fiamma a sinistra (8 pixel della cornice), la striscia di 12 per la barra del karma, le viste larghe 136 (`--largo-viste`, 17 colonne del carattere) e 12 di margine a destra: `--largo-colonna` = 8 × `--px-cornice` + 160 × `--px`. Tutto ciò che sta sulla carta a destra (coordinate, avvisi, rotoli) si sposta di `--largo-colonna`; `body.pannello-chiuso` la toglie |
| `.striscia-karma` | la barra del karma del gioco (karma_bar.cpp) verticale nella striscia: cinque segmenti di 14 col contorno 00, accesi dal basso fino alla fascia (04 06 0e 02 0b, spenti 08); `.karma-nome` sotto la compagnia ne scrive la fascia, perché il colore da solo non basta |
| `.colonna .cielo` | il cielo di `cielo.js` (144, sporge di 8 come nel gioco): vale anche dove la testata toglie il suo; con `U6.Lune`, toccato, apre «Lune» (`body.con-lune`) |
| `.vista-compagnia` > `.membri` > `button.membro` | la vista della compagnia (party_view.cpp, 8 pixel più larga delle altre viste per le frecce): in `.righe-compagnia` la colonna delle frecce a x 0, poi righe di 16 con lo sprite (`.sprite-membro`) a x 8, il nome (`.nome-membro`) a x 32 nella metà bassa (al più 112, 14 caratteri), la salute `%3d` (`.salute-membro`) a x 120 nella metà alta (sporge di 8 nel margine destro, come il cielo); `data-salute="critica\|veleno"` la colora (`--pf-critico`, `--pf-veleno`: 04 e 6d sulla pergamena, 0c e 0a del motore a lume di candela) e `.segni-membro` aggiunge `!` e `V` staccati dal numero da una cella vuota. Al più cinque righe: `.freccia-compagnia` (le frecce del font, glifi 24 e 25), ferme nella loro colonna come nel gioco (party_view.cpp:364-384: la su a y 0, la giù nella metà bassa dell'ultima riga), senza spostare le righe: un secondo clic nello stesso punto scorre ancora e non sceglie un compagno; anche la rotella. `body.compagnia-corta`: tre righe, quando nemmeno la colonna compatta ci sta (cinque compagni e la tavolozza aperta, a 3×). `.vista-compagnia.spenta`: il gioco è spento, l'ultimo stato noto |
| `.sotto-compagnia` | la riga di data del gioco (`#riga-data`, con il vento: può prendere il margine destro) e lo stato (`#vivo-stato`: «08:28 ScummVM», «fermo da 3 h») |
| `.comandi-mappa` > `.fila-comandi` > `.comando-mappa` | i comandi della mappa, pulsanti del gioco di sola tessera, sei per riga: Dal vivo e Segui (`.interruttore-gioco`, una casella nascosta nel pulsante), Mostra, Ora, Nota, Lune (col suo modulo, sesto accanto a Nota), Disegna, e Sfera e Provviste coi loro moduli (Sfera solo quando la si può usare). Acceso (casella spuntata, `aria-pressed`, `aria-expanded`) resta premuto con la faccia della famiglia (`--faccia-famiglia`) e la riga blu 09 sotto; `.didascalia-comandi` dice il nome di quello sotto il puntatore o col fuoco (`.indicato`), se no di quelli accesi |
| `.tavolozza-disegno.barra-disegno` > `.gruppo-tavolozza` | la tavolozza del disegno (disegno.js, `opzioni.contenitore`), solo mentre si disegna (comando «Disegna»): strumenti con «annulla», sei colori, tre tratti, pulsanti di 14 col disegno dentro a pixel interi; `.attivo` e `aria-pressed` la scelta |
| `.rotolo.rotolo-mappa` | il rotolo: largo quanto la colonna dentro l'orlo (le fiamme nei margini), il testo largo 136. `#scorrimento` è alto un numero intero di righe (`--riga` = corpo × interlinea dei messaggi; lo scrive app.js) e si ferma su righe intere; il resto resta sopra, vuoto |
| `.righe-cronaca` (`#messaggi`) | le ultime righe della cronaca (`api.php?azione=cronaca_righe`), aggiunte in coda; `li.su-mappa` (una posizione) e `a.parola-chiave` (luoghi e persone, sottolineate di un pixel di gioco dentro la riga: il colore da solo fa 1,39:1) sono un solo punto di tabulazione, le frecce passano dall'uno all'altro; `.riga-comando` le righe dei comandi («Nota- dove?»); solo `#annuncio` è `aria-live`, e sta fuori dalla colonna (subito dopo `#coordinate`): si sente anche con le viste chiuse |
| `.prompt-cerca` > `#cerca`, `#cursore-ankh` | il prompt `>`, che è la ricerca (combobox): primo nella pagina, in fondo sullo schermo; il cursore è l'ankh che gira, messo da app.js alla colonna del cursore. A campo vuoto il campo rientra di una cella (`#cerca:placeholder-shown`, `padding-left: var(--corpo)`, la larghezza dell'ankh) e il segnaposto «cerca» comincia dopo l'ankh anche col testo leggibile. Il tasto `/` porta qui da ogni punto |
| `.risultati` (`#risultati`) | i risultati al posto delle righe, uno per riga (mezza tessera del tipo e nome), in `column-reverse`: la voce migliore accanto al prompt, anche quando sono meno delle righe del rotolo (`#scorrimento` è una colonna flex e le liste hanno `margin-top: auto`: il vuoto resta sopra); il brano solo sulla voce scelta. La tessera è quella della figura: per ogni numero si guardano icone.png e sprite.png prima del ripiego (623, l'Avatar), e una figura di più tessere (gargoyle alato, ciclope, nave) è ridotta alla misura di una (`.tessera.figura-ridotta`, un'immagine a pixel interi). Col velo acceso non ci sono le voci che vi stanno sotto |
| `body.colonna-compatta` | meno di 300 pixel di gioco d'altezza (la scala 3× su uno schermo basso), o il cassetto aperto che non ci sta: via il cielo, la riga di data e la didascalia; la fascia del karma su una riga. Si decide misurando col rotolo al suo minimo; se nemmeno compatta la colonna ci sta, `body.compagnia-corta` |
| `.pannello-strumento` > `.dentro-strumento` | i rotoli accanto alla colonna («Mostra», «Ora», e `#pannello-lune`, `#pannello-sfera`, `#pannello-provviste` che riempiono i moduli in `.contenuto-modulo`): sopra la carta, sopra il riquadro delle coordinate |
| `.segno-legenda` (`.senza-cornice`, `.solo-pallino`) | nella legenda la tessera della categoria a scala 1 nella cornice del suo colore (quella che la carta mette agli oggetti da vicino); i luoghi col pallino, le note col rombo |
| `.tessera.dal-foglio-sprite` | una tessera del foglio degli sprite (`--img-sprite`, `--largo-foglio`), come `.tessera` di base.css; la scrivono `tessera_mappa()` di index.php e app.js per le tessere che icone.png non ha |
| `.coordinate` (`.copiabile`) | le coordinate «come il sestante» (`U6.Sestante.testo`, con W per l'ovest) e le caselle; un clic copia quelle da scrivere nella sfera di cristallo (`U6.Sestante.sfera`), e il riquadro dice «Copiato: 4S 0W» per un secondo e mezzo (`[data-riscontro]`; anche `#annuncio`) |
| `.segno-luogo` > `.pallino` + `.etichetta-luogo` | il luogo: pallino 36 e nome in Narrativa 36 col contorno 00, nello stesso segnaposto (un suggerimento fisso di Leaflet misura se stesso a ogni aggiunta: sul telefono lento costava quasi un secondo); l'Avatar e i compagni dal vivo, e le note, hanno uno scarto che li mette sopra |
| `.segno-sprite.avatar-vivo`, `.segno-sprite.compagno-vivo` | l'Avatar e i compagni dal vivo: la figura (dai `pezzi` di sprite.json la nave e la mongolfiera, come map_window.cpp) in un'immagine `data:` col contorno 00 e, l'Avatar, l'anello d'oro 36 fatti a pixel della tessera; da vicino alla scala della carta, da lontano un pixel dello schermo per pixel della tessera (l'Avatar il doppio). I segnaposto restano gli stessi da uno stato all'altro (si spostano e cambiano figura solo quando serve): il popup dell'Avatar, con «copia» e «Una nota qui», resta aperto e segue lo stato |
| `.segno-cursore` | il bersaglio del gioco (tessera 365) sulla casella sotto il puntatore |
| `.rombo-nota`, `.segno-nota` | la nota: un rombo a pixel di 9×9 nel colore della nota col contorno 00 |
| `.leaflet-piano-png`, `.leaflet-piano-oggetti` | i piani su canvas (app.js, GridLayer a pixel dello schermo): i personaggi a pallino fino allo zoom 4 e col loro sprite (contorno 00) dal 5; gli oggetti a pallino del colore della categoria fino al 3, con la loro tessera al 4 e 5, con le quattro squadre del colore della categoria da vicino. Niente segnaposto nel DOM: il nome al passaggio e la scheda al clic li cerca app.js sui dati. I ridisegni (ora, livello, velo, strati) si raccolgono in uno per fotogramma e rifanno il disegno sulle tele che ci sono (`ridisegnaStrati`): da capo solo se cambia la densità o le preferenze |
| `--alto-cassetto` | sotto circa 1024 px e sui tablet in verticale (`(max-width: 1024px), (orientation: portrait) and (max-width: 1200px)`, la stessa in app.js) la colonna è un cassetto in basso: chiuso ne resta il prompt (con sopra i risultati, la riga «Nota- dove?» o la tavolozza), e `--alto-cassetto`, scritto da app.js, sposta in su la carta e ciò che le sta sopra; aperto (`body.pannello-aperto`, il pulsante «Viste») fino a sette decimi dello schermo, fra 701 e 1024 px in due colonne (le viste e il rotolo; se il cassetto non ci sta, come sul telefono in orizzontale, scorrono le viste e il rotolo resta fermo, `position: sticky`, col prompt in vista), sul telefono alto 85 centesimi con il rotolo che prende il resto. Se la colonna o il cassetto scorrono comunque, app.js li porta fino al prompt (`promptInVista`) |

I colori delle categorie di oggetti (la cornice sulla carta e nella legenda) sono in `COLORI_CAT` di app.js, con
l'indice accanto: luoghi 36, personaggi 0f, trama 0e, leggibili 31, tesori 34, armi 42, magia 0d, punti di interesse
75, cibo 5a, uova 2b, altro ab.

### Statistiche: gli «Annali del viandante» (pagine/statistiche.css, assets/statistiche.js)

| Classe | |
|---|---|
| `.scelta-partita`, `.etichetta-partita`, `.stato-annali` | la tendina della partita (la prima voce è la carriera) e la riga di stato sotto |
| `.viandante.vellum` | la scheda del viandante: `.ritratto` (o `.ritratto-mancante`, 56×64 pixel di gioco col filo scuro), `.viandante-testo`, `.viandante-sotto` (i bolli del motore, `vertical-align: top`), `.viandante-karma` |
| `.barra-karma` | la barra del karma del gioco (karma_bar.cpp): cinque segmenti di 16×6 pixel di gioco col contorno 00, accesi fino alla fascia (`.fascia-0…4`: 04 06 0e 02 0b), spenti in 08 |
| `.riquadri` > `details.riquadro.scheda` | i tredici riquadri (`#riquadro-<chiave>`): nel `summary` il numero (`.riquadro-numero`), la tessera e l'`h2`; il corpo (`.riquadro-corpo`) si disegna quando si apre |
| `.cifre` > `dl.cifra` | le cifre di un riquadro: tessera, `dt`, `dd`, `.nota-cifra`; voci larghe 160 pixel di gioco in fila finché entrano, allineate in alto |
| `.in-arrivo` | ciò che aspetta il registro del motore: il bollo («motore», «n.d.») in testa alla riga come un blocco suo, largo 52 pixel di gioco, e il testo accanto (sul telefono il bollo sopra e il testo sotto) |
| `.bollo.stima`, `.nd` | il bollo «stima» (dedotto, non misurato) in 04; un valore che non c'è, spento |
| `.colpo-occhio` > `.occhio` | le sei tessere del colpo d'occhio, larghe 164 pixel di gioco: `.occhio-testa`, `.occhio-nome`, `.occhio-cifra` (Narrativa a 16), `.occhio-nota`, `.linea-minima` |
| `.membri` > `.membro` | la compagnia: il ritratto e accanto `.membro-testo` con `.membro-valori` («Liv/Esp» in `.etichetta-gioco`, come nella scheda del gioco) |
| `.calore-controlli`, `.campo-calore`, `.calore-carta`, `.apri-mappa` | la mappa di calore degli Annali: sulla carta del livello (`mondo.png` in superficie, la tessera della Mappa sotto terra, dove le zone sono a retino) l'immagine del calore alla stessa scala intera, e il collegamento alla Mappa |
| `.libro-annali` > `.pagine-libro` > `.pagina-libro` | il libro della magia: otto pagine di 112 pixel di gioco; `li.posseduto` con l'ankh del font, `li.mai` spento |
| `.muro-ritratti` (`li.ignoto`) | i ritratti degli abitanti conosciuti; con lo spoiler «Tutto» anche gli altri, spenti dal retino della carta |
| `.scelta-record`, `.albo` > `.voce-record` | l'albo dei record: tessera, `.record-testo`, `.record-valore`, `.record-dettagli`; `.vuota` per un primato che non c'è ancora |
| `.codex` > `.voce-codex` > `.codex-riga` | il codex del completista: freccia, tessera, `.codex-nome`, `.codex-conto`, barra di fiamma; `.codex-dentro` con trovati e mancanti; `.futura` per le voci che arrivano col motore |
| `.scelta-asse` | l'asse del tempo di karma e oro (giorni di gioco o tempo reale), una `.scelte` |

### Personaggi: l'album (pagine/personaggi.css, assets/personaggi.js)

La figurina è la vista del ritratto del gioco (portrait_view.cpp): 136×96 pixel di pergamena, il ritratto 56×64 a
(40, 16), il nome a y 80 centrato a caratteri di 8 come `display_name`. È un pezzo dello schermo del gioco, come i
ritratti, che hanno il fondo 31 dipinto: resta pergamena 31 con l'inchiostro 48 anche a lume di candela (colori
scritti coi token della tavolozza, non coi ruoli). La vista ha un pixel suo, `--pv`: `--px` dove la colonna ha 140
pixel di gioco, se no il numero intero di pixel dello schermo più grande con cui ci entra (telefono stretto, scala 3×
sul telefono); dentro la vista anche il nome in Pergamena si misura in `--pv` (è l'eccezione dichiarata della
pagina, come `--px-cornice`). Gli sprite si disegnano una volta per tessera in immagini `data:` (da icone.png, §5
«Tessere come icone»).

| Classe | |
|---|---|
| `.bosco` > `.bosco-scena` | il bosco e il carro della zingara (WOODS.SHP 0 e 1 affiancati, 511 pixel di gioco): una striscia di `--scena-alto` righe da `--scena-da`; dove non entra resta a destra il carro, con lo spostamento arrotondato al pixel di gioco |
| `.riga-titolo`, `.scelta-partita`, `.stato-album` | titolo, tendina della partita e riga di stato |
| `.barre-album` > `.barra-album` (`.grande`) | le barre di completamento: `.nome-barra` sopra, barra di fiamma e `.conto-barra` sotto; il riempimento (`--pieno`, in %) arrotondato per difetto al pixel di gioco. `.barre-gruppi` e `.barre-citta` in colonne di 160 pixel di gioco (80 sul telefono) |
| `.comandi-album` > `.gruppo-comandi` | ordinamento, filtri (`.filtri-album`), ricerca (`.cerca-album`) e la levetta Originali/Personali dei ritratti (`#gruppo-ritratti`, solo se c'è un ritratto personale acceso); `.etichetta-comandi` sta alla riga di testo dei pulsanti |
| `.gruppo-album` > `.titolo-gruppo` + `.figurine` > `.voce-album` | un gruppo (una città, l'ordine d'incontro o di nome) e le sue figurine, in colonne di 140 pixel della vista |
| `button.figurina` | la figurina: un pulsante senza l'aspetto dei pulsanti dei moduli (`all: unset`), con la vista e sotto `.didascalia` |
| `.vista` (`.ignota`) | la vista: 136 × (86 + 10 × `--righe`) con lo smusso della finestra dei messaggi (filo 00, grigio 14 in alto e a sinistra) |
| `.ritratto-vista` | il ritratto nella vista |
| `.sagoma` > `img.sprite` | senza ritratto, e per chi non si è incontrato: lo sprite rivolto in basso a 3×, scavato come la casella vuota del Diario (fondo 32, 3e in alto e a destra, 39 in basso e a sinistra); spento in 08/16 per chi non si conosce |
| `.retino` | il retino della carta (un pixel sì e uno no) sul ritratto di chi non si è incontrato, con lo spoiler «Tutto» |
| `.nome-vista` > `.riga-nome` | il nome in Pergamena 8: lo scarto `--nx`, in pixel della vista, lo scrive personaggi.js come `display_name`, non il browser; oltre 17 caratteri va su due righe (`--righe` sulla vista) |
| `dialog.scheda-personaggio` | la scheda (anche da `#png=N`): `.scheda-testa` con la vista e `.scheda-testo` (`h2`, `.luogo-scheda`, `.guarda`, `.presentazione`, `.ritratto-personale`), poi le `.sezione-scheda` |
| `.ritratto-personale` > `.stato-ritratto` (`.ritratto-piccolo`, `.esito-ritratto`) + `.pulsanti` | il ritratto personale: com'è e in che stato, poi «Ritratto personale…», «Torna all'originale» / «Riaccendilo», «Elimina» (col dialogo di `U6.Ritratti`, sotto) |
| `.agenda` > `li` (`.adesso`) | l'agenda: l'ora in Pergamena (`.ora-agenda`, scesa a metà della riga di lettura con un margine arrotondato) e `.cosa-agenda`; «adesso» (`.adesso-agenda`) e «sulla Mappa» (`.mostra-mappa`) scritti in parole, senza bollo né tessera in linea, che nel testo di lettura cadrebbero a mezzo pixel |
| `.missione-scheda` > `.passi` | i passi come nel Diario: l'ankh del font (`.segno-fatto`) o la casella vuota (`.casella-vuota`), e `.quando` |
| `.avanzamento` | «Che cosa sai di …»: barra di fiamma e conto accanto |
| `.in-arrivo-personaggi` | ciò che aspetta il registro del motore, col bollo in testa come `.in-arrivo` degli Annali |
| `.appunti-scheda` | gli appunti del Quaderno che parlano del personaggio |
| `.schermate-scheda` | le schermate in cui c'era: miniature 160×100 a `--pt-mini`, collegate a `archivio.php#schermata=ID` |

### Archivio: pellicola, monitor, salvataggi (pagine/archivio.css, assets/archivio.js)

La galleria è una pellicola: fotogrammi neri con le perforazioni, la miniatura dentro. Il visore è il monitor, nero,
con la schermata a scala intera; accanto la scheda nel vellum. Sul nero si usano solo 00, 31 e 14. Indirizzi:
`archivio.php#schermata=ID` apre il visore su quella schermata (ci portano il Diario, il Quaderno e i Personaggi),
`archivio.php#salvataggi` la seconda scheda.

| Classe | |
|---|---|
| `.schede-archivio` > `.pannello` | le schede Schermate e Salvataggi (`.schede`, `role="tablist"`) |
| `.filtri` > `.cerca`, `details.piu-filtri` > `.campi-filtri` > `.campo-filtro` | la ricerca (il pulsante «Guarda» 403 come nel Quaderno) e i filtri: campi di 96 pixel di gioco (metà colonna arrotondata sul telefono) alti come le tendine, la `.nuvola-tag`, `.riga-filtri` col conto |
| `.galleria` > `.gruppo-partita` > `.giorno` > `.pellicola` | la galleria per partita (`h2`, `.numero-partita`) e per giorno (`h3`, `.giorni-gioco`) |
| `.fotogramma` (`.corrente`) | un fotogramma: nero 00 con le perforazioni (4×3 pixel ogni 8, sopra e sotto, da cui si vede `--carta`), largo `160 × --pt-mini` più 8 pixel di gioco; i fotogrammi si toccano, e quello aperto ha la riga blu 09 sotto |
| `button.apri-schermata` > `img` | la miniatura a `--pt-mini`: un pulsante senza faccia né ombra |
| `.didascalia-fotogramma` | in Lettura 31 sul nero: `.luogo-fotogramma` (coi puntini se non entra), `.ora-fotogramma` in 14 e i `.segni` (mezze tessere in cima alla riga, scese con un margine arrotondato) |
| `.pagine`, `.puntini` | le pagine della galleria |
| `section.visore` > `.visore-testa` (`h2`, `.visore-comandi`) | il titolo e i comandi (precedente, successiva, chiudi; frecce ed Esc da tastiera) |
| `.visore-corpo` | la griglia: `.monitor` a sinistra, in una colonna arrotondata per difetto al pixel di gioco; `.scheda-schermata.vellum` a destra (180 pixel di gioco); `.visore-sotto` sotto il monitor. Sotto i 1100 px una colonna sola |
| `.monitor` > `.cornice-monitor` > `img` | il monitor nero, largo quanto l'immagine (`width: fit-content`); la misura la scrive archivio.js (scala intera, qui sopra) e `.scala` la dice. Sul telefono il monitor prende anche il margine della pagina, senza nero intorno: 320 pixel entrano a 1× in 360 px |
| `.dati-schermata`, `.sulla-mappa`, `.compagnia`, `.diario-minuto` | la scheda: dove, quando, partita, motore (il bollo in cima alla riga, `vertical-align: top`), «sulla Mappa», la compagnia e le righe del diario di quel minuto (in Lettura; oltre 150 pixel di gioco la lista scorre) |
| `.visore-sotto` > `.dentro-sotto` | annotazione e condivisione affiancate se il contenitore ha almeno 350 pixel di gioco (`@container`), se no una sotto l'altra |
| `.annotazione` | l'annotazione della schermata (un appunto di tipo `schermata`, rif `schermata:ID`, uno per schermata), salvata da sola come nel Quaderno; `#nel-quaderno`, `.stato-nota` |
| `.condividi` > `.avviso-ritratto` | la condivisione pubblica: l'avviso col filo della parola chiave e la casella di conferma quando la schermata ha (o può avere) un ritratto personale, poi `.pulsanti-condividi`, `details.cambia-didascalia`, `.stato-condivisione`, `.pulsanti-scarica` |
| `.salvataggi` > `.salvataggio.scheda` | le carte dei salvataggi, 170 pixel di gioco (tutta la riga sul telefono): `.bolli` in una fila flex con stacchi in pixel di gioco (separati da uno spazio del testo di lettura il secondo partirebbe a una frazione), `.dati-salvataggio`, `.compagnia-salvataggio`, `.ripristino` col comando in Lettura (`.comando-ripristino`) e `.copia-comando` |
| `.confronto.cartiglio` > `.scorre` > `.tabella-confronto` | il confronto fra due salvataggi, una `.tabella-scheda` che scorre da sola se non entra |

`condivisa.php`, la pagina pubblica di una schermata condivisa (l'unica fuori dalla password), non usa niente di
questa guida: né base.css né comune.js né altro del sito, solo l'immagine (a 3×, 2× o 1× secondo la finestra, a
pixel netti) e la didascalia, con uno stile suo nella pagina in 00, 31 e 48. Deve restare chiusa in sé: niente
risorse del sito da lì.

### Botteghe: il libro del Manuale, lo strato della Mappa, la sezione dei Personaggi (F6.6)

`PROGETTO_F6.md` §3.8 (D35-D39). Una regola sola, `U6.Botteghe` di comune.js, sui dati di `dati/botteghe.json` (il
formato è nel docstring di `mappa/strumenti/genera_botteghe.py`, «Il file»); tre fogli, ognuno nel suo blocco «le
botteghe (F6.6)»: `pagine/manuale.css`, `pagine/mappa.css`, `pagine/personaggi.css`. L'insegna è la tessera della merce
(`U6.Botteghe.tesseraHtml`): da icone.png, o dal foglio degli sprite (`.tessera.dal-foglio-sprite`, sopra in «Mappa:
lo schermo di gioco») per le tessere che icone.png non ha.

| Classe | |
|---|---|
| `.testata-botteghe` > `.livello-botteghe`; `.filtri-botteghe` > `.campo-bottega` | Manuale: la testata del libro con la riga del livello di spoiler, poi i filtri per insegna e per città (un'etichetta in Narrativa sopra la tendina, larghi fino a 120 pixel di gioco) |
| `.titolo-citta` | Manuale: il titolo di una città, sopra le sue botteghe |
| `article.bottega.cartiglio` (`id="nN"`) | Manuale: la bottega del PNG N, un cartiglio largo al più 48rem; l'`id` è l'ancora `manuale.php#nN` a cui portano la Mappa, i Personaggi e il libro mastro degli Annali (`.bottega`, `.dove-si-trova` e `.giri-botteghe` hanno la stessa misura e lo stesso `scroll-margin-top`) |
| `.testa-bottega` > `.insegna-bottega` + `.nome-bottega` (`h3`, `.dove-bottega`, `.luogo-bottega`) | Manuale: la testa, in griglia: l'insegna sull'etichetta di pergamena 31 col filo nero 00 (chiara anche a lume di candela), il nome, il mestiere e la città in Narrativa spenta, il posto in Lettura; poi `.adesso-bottega` (aperta o chiusa adesso) e `.collegamenti-bottega` («sulla Mappa», l'album) |
| `.foglio-listino` > `table.tabella-scheda.listino` | Manuale: il listino come la tabella della scheda del personaggio, largo quanto il cartiglio: la voce in Pergamena (`.cosa-voce`), il prezzo a destra, «Compra a» in una colonna sua (la fa la tabella), ognuno largo 64 pixel di gioco. Il foglio è il contenitore (`container-type: inline-size`) e ha il corpo dei caratteri del gioco, così la domanda `@container (max-width: 34em)` vale 272 pixel di gioco a ogni scala: più stretto, una riga per voce col prezzo sotto, col nome della colonna da `data-colonna` |
| `.note-voce` | le note di una voce (o di un giro): Lettura piccola e spenta, un blocco suo sotto la voce, che così parte sempre da un pixel intero |
| `tr.solo-nome` | una voce che il livello di spoiler lascia vedere solo di nome: voce e prezzo spenti (nel Manuale e nei Personaggi) |
| `.dove-si-trova` > `.tabella-dove` (`.chi-dove`); `.giri-botteghe` > `.tabella-giri`; `.elenco-botteghe` | Manuale: la ricerca «dove compro…» (la voce, chi la vende e la città; il prezzo più basso in cima), i giri di denaro (solo con «Tutto») e l'elenco delle botteghe dell'indice. Strette come il listino |
| `.segno-bottega` (`.chiusa`) | Mappa: l'insegna sulla carta, la mezza tessera della merce su un cartellino di pergamena 31 col contorno 00, come i segni della via, appesa sopra il posto del banco; chiusa, sotto il retino della carta (un pixel di gioco sì e uno no, `::after`): lo stato lo dicono anche il suggerimento e il popup |
| `.segno-bottega-pallino` > `.pallino[data-colore="bottega"\|"bottega-chiusa"]` | Mappa: da lontano (fino allo zoom 3) il pallino, 0a aperta e 08 chiusa |
| `.listino-popup`, `#nota-botteghe` | Mappa: le prime voci del listino nel popup (con «Il listino nel Manuale»); la nota dello strato nel rotolo «Mostra», sotto la sua casella, che dice di che ora sono le insegne |
| `.sezione-scheda` > `.testa-bottega-scheda` (`.insegna-scheda`, `.insegna-nome`) | Personaggi: la sezione «Bottega» della scheda, sotto l'agenda: l'insegna sull'etichetta di pergamena come nel Manuale, il mestiere in Narrativa e le ore in Lettura |
| `.foglio-listino-scheda` > `.listino-scheda` | Personaggi: il listino corto, largo al più 280 pixel di gioco, con la stessa domanda di `.foglio-listino` (34em) e il collegamento al listino completo nel Manuale |

Nel libro altre classi (`.ore-bottega`, `.giro-bottega`, `.nota-bottega`, `.spesa-bottega`, `.voce-listino`,
`.chi-giro`, `.con-compra`) e nella scheda dei Personaggi `.sezione-bottega` non hanno regole: sono appigli per le
prove e per un ritocco futuro, e hanno l'aspetto di chi le porta: il testo di lettura o la nota grigia; `.con-compra`
è la tabella del listino che ha la colonna «Compra a», `.sezione-bottega` la sezione «Bottega» della scheda.

### Il dialogo dei ritratti personali (`U6.Ritratti`, assets/ritratti.js)

- Si carica solo dove serve, prima dello script della pagina: `piede(['assets/ritratti.js', 'assets/personaggi.js'])`.
  Una pagina che non lo carica deve funzionare lo stesso (Personaggi senza i pulsanti del ritratto).
- `U6.Ritratti.apri(chiave, nome)` crea da sé un `<dialog class="dialogo-ritratto">` (il rotolo di ogni dialogo),
  anche sopra un altro dialogo aperto (la scheda del personaggio); lo toglie alla chiusura e rimette il fuoco su chi
  l'ha aperto. Uno alla volta: una seconda chiamata riceve la promessa del dialogo già aperto.
- Le sue regole le mette lo script, una volta, in `<style id="u6-ritratti-stile">`, nel livello `@layer ritratti`:
  vince su base.css e perde con i fogli delle pagine, che le possono cambiare con le classi qui sotto.
- Pixel e colori: il ritaglio è largo un numero intero di pixel di gioco e il suo canvas ha la misura in pixel dello
  schermo; le anteprime sono `--scala-anteprima` (2, o 1 se le due non entrano in fila) volte 56×64 pixel di gioco,
  `pixelated`. Nel disegno solo la tavolozza: il ritaglio nero 00 col riquadro in 0f e il retino 00 fuori; il
  ritratto ridotto usa i colori della tavolozza meno e0-fb (ruotano nel motore) e ff (trasparente nel dialogo del
  gioco), gli stessi di ritratti.py e di inc/api_ritratti.php.

| Classe | |
|---|---|
| `dialog.dialogo-ritratto` | largo `min(max(430 pixel di gioco, 640px), 100vw - 24px)`: il testo in Lettura non segue `--px` |
| `.scegli-file` | «Scegli un'immagine…» (il campo file è nascosto; un file si può anche trascinare sul dialogo) |
| `.ritratto-lavoro` > `.ritratto-ritaglio` + `.ritratto-destra` | le due colonne, affiancate se entrano |
| `.ritratto-tela`, `.ritratto-zoom` | il ritaglio 56:64 (trascinare, frecce, + e −, rotella) e il cursore dell'ingrandimento, in un blocco suo |
| `.ritratto-destra .scelte` | «Colore più vicino» (di serie) o «Retino» |
| `.ritratto-confronto` > `figure` (`.ritratto-originale`, `.ritratto-anteprima`, `figcaption`) | l'originale del gioco e il risultato; `.ritratto-originale-assente` se il gioco non ha l'originale |
| `.ritratto-aiuto` | l'aiuto per la tastiera, che descrive il ritaglio |

---

## 6. JavaScript: `window.U6`

Le funzioni di prima non cambiano (`el`, `esc`, `normalizza`, `maiuscola`, `leggi`, `scrivi`, `api`, `dati`,
`dataReale`, `dataGioco`, `tagDaTesto`, `tagInLinea`, `tagConInLinea`, `tagDelCampo`, `markdown`,
`riempiTagNoti`). Nuove:

| Funzione | |
|---|---|
| `U6.tessera(n, scala, titolo)` | elemento `<span class="tessera">` (scala `0.5`: la classe `.mezza`); tessera assente: ripiego tratteggiato + avviso in console |
| `U6.tesseraHtml(n, scala, titolo)` | la stessa come testo HTML |
| `U6.icone()` | numero → `[x, y]` delle tessere del foglio ridotto |
| `U6.rune(testo)` | maiuscolo, senza accenti, solo ASCII stampabile: il testo da mettere in `.testo-rune` (`U6.normalizza` rende minuscolo, cioè gargoyle: non usarla per le rune) |
| `U6.COLORI_NOTE` | nome → colore dei sei colori di note e disegni (`oro` 39, `rosso` 27, `verde` 6b, `blu` 77, `viola` 98, `bianco` 17): la tabella da usare **al posto** di `COLORI_NOTA` (app.js) e `COLORI` (disegno.js); le note salvano il nome, quindi vale anche per quelle vecchie |
| `U6.INDICI_NOTE`, `U6.NOMI_NOTE` | gli indici della tavolozza e i nomi da mostrare (il «bianco» si vede argento: il bianco sulla pergamena sparirebbe) |
| `U6.preferenze()` | `{ tema: 'pergamena'\|'candela', scala: 'auto'\|'1'\|'2'\|'3', leggibile: bool }` |
| `U6.impostaPreferenze({…})` | cambia, salva (localStorage `u6mappa.preferenze`) e applica; lancia l'evento `u6:preferenze` su `document` |
| `U6.pixel()` | il pixel di gioco in px CSS (per chi disegna su canvas o misura); in pixel dello schermo è `U6.pixel() * devicePixelRatio`, intero con la scala automatica |
| `U6.cornici(radice)` | misura i riquadri con cornice, avvisi e dialoghi compresi (di solito non serve: lo fa da solo) |
| `U6.adattaTestata()` | ricalcola che cosa entra nella barra dei comandi e nella fascia (da chiamare se una pagina ci aggiunge o toglie qualcosa) |
| `U6.giro(fn, ms)` | un giro periodico che rispetta la scheda nascosta (si ferma, e riparte subito quando torna visibile) e il gioco spento (allora almeno 15 s fra un giro e l'altro); `fn` può rendere una promessa, il giro dopo parte quando è finita. Il primo giro lo fa chi chiama. Da usare al posto di `setInterval` per tutto ciò che interroga `api.php` (onda 1, D4) |
| `U6.primoViaggio()` | l'HTML del cartiglio «Il primo viaggio» (titolo con `id="titolo-primo-viaggio"` e tre paragrafi): che cosa fa il sito, come si parte (`./avvia.sh`, il collegamento del desktop), le pagine che servono già. Lo mostrano la Mappa e il Diario quando non c'è nessuna partita (onda 1, D9) |
| `U6.spoiler()` | il livello di spoiler corrente, `0`, `1` o `2` (§«Livello di spoiler») |
| `U6.spoilerPronto()` | promessa del livello conosciuto: subito se la pagina lo porta con sé, se no dopo la prima risposta di `api.php` (o, senza, 1); non fallisce |
| `U6.impostaSpoiler(n)` | cambia il livello (evento `u6:spoiler`) e lo salva sul server; la promessa dice se il server l'ha salvato (di solito lo usa solo il pannello Preferenze) |
| `U6.immagine(nome)` | l'indirizzo con la versione di un'immagine dell'interfaccia (`icone`, `cornice`, `rotolo`, `cartiglio`, `vellum`, `puntatore`, `mirino`, `rune`, `mondo`, `sprite`) |
| `U6.Grafici` | i grafici a pixel (§5 bis «Grafici»): c'è solo nelle pagine che caricano `assets/grafici.js` |
| `U6.Ritratti.apri(chiave, nome, originaleUrl)` | il dialogo dei ritratti personali (§5 bis): promessa della risposta dell'API dopo il caricamento (`{ chiave, caricato, attivo, immagine }`), `null` se si chiude senza; rifiutata solo per una chiave non valida. C'è solo nelle pagine che caricano `assets/ritratti.js` |
| `U6.Ritratti.chiavePng(n)`, `U6.Ritratti.chiaveAvatar(k)` | le chiavi `'png-005'` (n 2-255: la voce della libreria dei ritratti, di solito il numero dell'attore; Exodus, attore 188, usa la 191) e `'avatar-3'` (k 0-11); `null` fuori |
| `U6.Ritratti.originale(chiave)` | l'immagine del gioco: `assets/u6/ritratti/NNN.png` o `avatar-K.png` |
| `U6.Ritratti.elenco()`, `U6.Ritratti.attiva(chiave, v)`, `U6.Ritratti.elimina(chiave)` | promesse delle risposte di `api.php?azione=ritratti` (lo stato di ogni ritratto caricato: `applicato`, `in_attesa`, `rifiutato`, `da_togliere`, `spento`), `ritratto_attiva` e `ritratto_elimina` (con `{ errore }` se non riescono) |
| `U6.Lune`, `U6.Sfera`, `U6.Sestante`, `U6.Esplorata`, `U6.Provviste` | i moduli delle proposte della F5.4 (assets/lune.js, sfera.js, sestante.js, esplorata.js, provviste.js; contratto nei loro commenti): file a sé, caricati da index.php prima di app.js se ci sono. La Mappa li usa solo se ci sono (`typeof U6.Lune === 'object'`…): senza, il comando o lo strato non compare e il sestante si calcola in app.js |
| `U6.cielo.astri(giorno, ora, eclissi)` | gli astri del gioco, `[{ tessera, x, y, alto }]` in pixel di gioco |
| `U6.cielo.disegna(canvas, giorno, ora, z, eclissi)` | disegna la striscia in un canvas 144×20 (per la Mappa: l'illustrazione del cursore «ora scelta») |
| `U6.cielo.aggiorna(stato, vivo)` | mostra uno stato di `vivo.json` nella testata (per chi lo interroga già: la Mappa col suo dal vivo) |
| `U6.cielo.rigaData(d, vento)` | la riga " 7-04-0161 Vento:N" |

Eventi su `document`: `u6:preferenze` (dettaglio: le preferenze; arriva anche quando cambia la densità dello
schermo, con lo zoom del browser o spostando la finestra), `u6:spoiler` (dettaglio: `{ spoiler: n }`; solo quando il
livello cambia davvero), `u6:vivo` (dettaglio: la risposta di `api.php?azione=vivo`, ogni 20 secondi a pagina
visibile, solo quando porta uno stato), `u6:gioco` (dettaglio: `{ attivo }`, a ogni risposta di `vivo`, anche senza
stato: lo ascolta `U6.giro`), `u6:testata` (le classi della testata sono cambiate, §4), `u6:mostra-luogo` (dettaglio: `{ x, y, z, nome }`; lo lanciano i rotoli di Lune e Sfera, la Mappa porta la
carta su quel punto) e, dove c'è `assets/ritratti.js`, `u6:ritratto` (dettaglio: `{ chiave, azione: 'caricato' | 'acceso' |
'spento' | 'eliminato', risposta }`, a operazione riuscita: la pagina ridisegna i ritratti).

Da soli, senza chiamate: le cornici dei riquadri che entrano nella pagina, la posizione dei dialoghi, la classe
`senza-iniziale` dei pulsanti dei moduli che cominciano con una cifra o un simbolo, la classe `a-capo` di quelli che
vanno su più righe, il motto della fascia che non entra.

---

## 7. Che cosa NON fare

- Niente colori inventati, `rgba`, `opacity` o `filter` per i colori, `box-shadow` sfocate, `border-radius`, `linear-gradient`
  morbidi, `text-shadow` sfocate.
- Niente corpi dei font del gioco diversi da `--corpo`, `--corpo-2`, `--corpo-3` (niente 13, 14, 15, 18, 20 px, né
  `<small>`); niente `line-height: 1` sui font del gioco (usate `--interlinea`); niente grassetto o corsivo sui font
  del gioco.
- Niente centrature del browser (`margin: auto`, `align-items: center`, `space-around`, `fr`, testo centrato che va a
  capo) davanti a testo nei font del gioco: margini e colonne arrotondati a `--px` (§2); niente misure in rem o px
  fissi prima di quel testo senza `round(…, var(--pixel-schermo))`.
- Niente `clip-path` con lati in diagonale; niente Pergamena in linea dentro un testo in Lettura.
- Niente immagini ingrandite di fattori non interi, niente `border-image-repeat: round`, niente `::before` sui
  riquadri con cornice.
- Niente `url()` alle immagini dell'interfaccia senza la versione (`url(../../u6/cornice.png)` da solo): la variabile
  `--img-…` o `U6.immagine()`, se no dopo una pubblicazione si vede per un mese l'immagine vecchia.
- Niente interruttori di spoiler propri della pagina, e niente contenuto che svela disegnato prima di
  `U6.spoilerPronto()`.
- Niente oro 36 o rosso 0c per testo sulla pergamena; niente testo lungo in Pergamena (più di due righe: Lettura).
- Niente simboli Unicode o emoji come icone: tessere.
- Niente `U6.normalizza()` per le rune; niente titoli veri dei segreti scritti in rune (si leggono nel DOM).
- Niente numeri al posto di `--alto-testata` e `--alto-barra`; niente elementi ancorati in basso senza
  `--alto-barra`.
- Niente pulsanti senza `type="button"`, icone senza testo alternativo (o `aria-hidden` se decorative), stati solo
  di colore (serve anche un segno o un testo).
- Niente animazioni nuove fuori da quelle del gioco; nessuna che non si fermi con `prefers-reduced-motion`.
- Niente `localStorage` fuori da `U6.leggi`/`U6.scrivi` (che reggono il browser che lo nega).

---

## 8. Limiti noti

- La Mappa a densità frazionaria (Windows al 125%, telefoni a 2,625): Leaflet mette tessere, etichette, popup e
  pulsanti dello zoom a px CSS interi, che lì cadono a frazioni di pixel dello schermo. Il testo nei font del gioco
  sfuma e le tessere si ingrandiscono di 1,25× o 2,625×; `--px` non arriva a Leaflet. A densità 1, 2 e 3 tutto è
  netto. La F5.4 non lo ha risolto: la colonna delle viste è a pixel interi, e personaggi e oggetti (canvas a pixel
  dello schermo) pure, ma le tessere della carta, i segnaposto e i popup no (strade: uno `zoom` CSS di
  `round(dpr)/dpr` su `#mappa`, oppure popup riagganciati al pixel intero come i dialoghi, i margini dei controlli in
  `--px` e `tileSize` di `256·round(dpr)/dpr`).
- Densità frazionarie (§2 bis): la scala automatica e base.css sono a pixel interi, ma ogni foglio di pagina deve
  evitare da sé le centrature e le misure fuori griglia (§2). Le scale scelte a mano (1×, 2×, 3×) valgono px CSS
  esatti: su uno schermo a densità frazionaria i loro pixel non sono interi (per questo c'è «Automatica»).
- Sulla Mappa, dalla F5.4, la ricerca è il prompt del rotolo e la testata compatta porta solo le sezioni, il livello,
  «Viste» e le Preferenze. Con la scala 3× entra da 965 px; fra 701 e 964 px la barra esce ancora dalla finestra
  (misurato in Chromium 150 a densità 1, F5.4): lì il livello e «Viste» vanno in testa, prima delle sezioni
  (`senza-data`, mappa.css), perché nel cassetto «Viste» è l'unico modo di aprirlo, ed escono le ultime sezioni e le
  Preferenze.
- La barra piena delle altre pagine, con la scala 3× e le nove sezioni della F5.3, tiene il pulsante Preferenze nella
  finestra da 780 px circa ed entra tutta da 830 (misurato in Chromium 150 a densità 1); sotto i 780 px il pulsante
  esce dalla finestra. Il passaggio alla barra del telefono va deciso in pixel di gioco (circa 350) e non a 700 px
  CSS, in base.css, nei fogli delle pagine e in comune.js (`TELEFONO`): con la F5.4, che rifà la Mappa.
- Nelle etichette delle carte dei Traguardi (`.etichette`, una fila flex con `align-items: center`) il testo del bollo
  sta un pixel di gioco più in alto del nome della categoria accanto, da quando il bollo è alto 12 (F5.2). La
  correzione è in traguardi.css: `.etichette .bollo { margin: var(--px) 0 calc(-1 * var(--px)); }` (§5, «Sigilli ed
  etichette»).
- Il Manuale chiama `sezione-manuale` le sezioni dei suoi documenti (manuale.js), ma è anche la classe del suo
  `<body>`: `.sezione-manuale p { margin: 0 0 calc(5 * var(--px)); }` di manuale.css prende ogni paragrafo della
  pagina, anche quelli della testata, delle Preferenze e del rotolo «Altro». La riga di data, con quel margine, sul
  telefono con la scala 3× cade a mezzo pixel; il motto della fascia non più (base.css lo mette a metà col padding,
  F5.2). Va corretto in manuale.css e manuale.js: un altro nome per la sezione, o `section.sezione-manuale`.
- `round()` e `mod()` in CSS e `@layer` vogliono browser recenti (Chromium 125). Provato solo in Chromium 150:
  Firefox e Safari no.
