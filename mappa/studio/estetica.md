# Britannia con gli occhi di Ultima VI

Guida estetica per il portale companion (`mappa/web/`): direzione artistica, risorse reali da usare
componente per componente, webfont ricavati dai font di gioco, token CSS, stati, telefono,
accessibilità, e un prototipo statico già verificato in un browser.

Tutto quello che segue nasce dalla lettura della grafica estratta (`mappa/web/assets/u6/`), dei file
originali in `ul6/` e dei sorgenti del motore Nuvie in `scummvm-it/engines/ultima/nuvie/`. Dove un
dato è misurato, dico come; dove una scelta è un'invenzione nostra e non del gioco, lo dico.

Materiale prodotto in questo studio (niente è stato toccato nel progetto):

| Percorso (sotto `studio/`) | Cosa |
|---|---|
| `estetica.md` | questa guida |
| `prototipo/index.html`, `prototipo/stile.css` | il prototipo: testata con barra dei comandi a icone, cielo, finestra dei messaggi, pagina di lettura, schede dei traguardi, campionario |
| `prototipo/font/*.woff2` | i sei webfont generati (tre dai font di gioco, tre di lettura) |
| `prototipo/img/*.png` | le quattro immagini derivate (cornice, rotolo, libro, cursore) |
| `strumenti/genera_webfont.py` | generatore dei webfont (proposto per `mappa/strumenti/`) |
| `strumenti/ritagli.py` | generatore delle immagini derivate (proposto per `mappa/strumenti/estrai_grafica.py`) |

Il prototipo si apre direttamente dal disco: `file:///tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/studio/prototipo/index.html`.

---

## 1. Da dove si parte

### 1.1 Il sito oggi

Il portale ha già la grafica originale estratta, ma non la usa: nessun file PHP, JS o CSS fa
riferimento a `assets/u6/` (ricerca di `u6/`, `tessere.png`, `carta.png`, `ritratti`, `forme/` in
tutto `web/`: zero risultati). L'aspetto attuale è un generico "marrone e oro" su fondo scuro:

- colori inventati, non della tavolozza: `--fondo: #1c1611`, `--oro: #e0b24a` ecc. (`web/assets/stile.css:1-5`);
- carattere Georgia (`stile.css:8-9`);
- icone Unicode (⏻ ⌂ ☺ ⚑ ★ ☥ ✪ ✝ ♛) per gli eventi del Diario (`web/assets/diario.js:6-11`) e ✪ / ○ per le medaglie (`web/assets/traguardi.js:47`);
- medaglia come cerchio con gradiente radiale (`stile.css:213-215`);
- rune dai glifi di U6.CH, ma come immagine a tessere (`web/assets/rune.png`, `mappa/strumenti/genera_rune.py:1-4`; CSS `.glifo` in `stile.css:76-78`).

C'è quindi tutto lo spazio per un rifacimento, ed è un rifacimento soprattutto di CSS più un paio di
funzioni JS: la struttura delle pagine (`inc/comune.php:26-51`, `testata()` e `piede()`) regge.

### 1.2 Lo schermo del gioco, misurato

Lo schermo originale è 320×200. Ho ricomposto i pezzi nelle posizioni del motore per verificarle
(`carta.png` + tessere nelle coordinate di Nuvie): combaciano al pixel.

```
 x: 0   8                        168 176                       312 320
 y:0 ┌──────────────── cornice di fiamme (PAPER.BMP, 2-8 px) ────────────────┐
   6 │                                │ cielo: 9 tessere 352-360 da x=184    │
   8 │  MAPPA (finestra di 11×11      │ VISTE 136×96 (compagnia, ritratto,   │
     │  tessere, vista 160×160)       │ inventario, scheda) da x=176         │
     │                                │                                      │
 106 │                                │ ╔═ finestra dei messaggi ═══════════╗│
 112 │                                │ ║ testo 17×10 caratteri da 8 px     ║│
 168 │ data · Vento: …                │ ║ inchiostro 48 su pergamena 31     ║│
 176 │ [A][C][T][L][G][D][M][U][R][⚔] │ ║ > ☥ (ankh che gira)               ║│
 192 │  ‾‾ riga blu sotto l'azione    │ ╚══════════════════════════════rullo╝│
 200 └───────────────────────────────────────────────────────────────────────┘
```

| Elemento | Posizione e misure | Fonte |
|---|---|---|
| Fondo dello schermo | colore 0x31 (con dithering spento) | `screen/game_palette.cpp:96-98` |
| Mappa | finestra di 11×11 tessere; lo spazio libero fra cornice, barra dei comandi (y 168) e viste (x 176) è 160×160, cioè 10×10 tessere, e lì la ricomposizione combacia | `gui/widgets/map_window.cpp:163` |
| Viste a destra | (176, 8), 136×96 | `views/view_manager.cpp:86-102`, `views/view.cpp:48` |
| Cielo | dentro la vista compagnia, 9 tessere 352+i a x+8+16i | `views/party_view.cpp:71-72`, `views/sun_moon_strip_widget.cpp:61-77` |
| Finestra dei messaggi | (176, 112), 17×10 caratteri da 8 px | `gui/widgets/msg_scroll.cpp:207-218`, `msg_scroll.h:29-30` |
| Cornice della finestra | in PAPER.BMP x 171-319, y 106-195: smusso grigio 0x14/0x16, filo nero, filo di fiamma, rullo a destra | misurato sugli indici di `ul6/PAPER.BMP` |
| Barra dei comandi | (8, 168), 160×25: riga di data e vento, 10 icone da 16 px a y+8 | `gui/widgets/command_bar.cpp:128-132`, `:413-418`, `:462-466` |
| Azione scelta | riga 16×1 nel colore 9 sotto l'icona | `command_bar.cpp:419-420` |
| Cornice di fiamme | spessore da 2 a 8 px su tutti i lati | misurato su `ul6/PAPER.BMP` (primo pixel 0x31 per riga e colonna) |

### 1.3 La tavolozza

I valori esatti vengono da `ul6/U6PAL` con la conversione di `mappa/strumenti/estrai_grafica.py:33-35`
(`v*4 + v//16`, così 63 diventa 255). Nuvie usa `v << 2` (`screen/game_palette.cpp:75-79`, 63 diventa 252):
le differenze sono di 3 unità al massimo. **I token seguono `estrai_grafica.py`**, così i colori CSS
coincidono al bit con quelli delle PNG già estratte e un fondo CSS non si distingue da un pixel d'immagine.

Gli indici che contano per l'interfaccia:

| Indice | Colore | Ruolo nel gioco | Fonte |
|---|---|---|---|
| 31 | `#fff7c3` | pergamena: fondo dello schermo e dei messaggi | `game_palette.cpp:98`; 56 786 pixel su 64 000 di PAPER.BMP |
| 32-3e | `#ffef86` → `#690800` | rampa della fiamma della cornice (13 gradini) | istogramma degli indici di PAPER.BMP |
| 48 | `#820000` | testo della finestra dei messaggi | `fonts/u6_font.h:25` `FONT_COLOR_U6_NORMAL` |
| 0c | `#ff5555` | parole evidenziate, PF critici | `u6_font.h:26`; `actors/u6_actor.cpp:1682-1683` |
| 3e | `#690800` | testo delle scene sui cartigli | `scripts/u6/ending.lua:101`, `scripts/u6/intro.lua:393` (ultimo argomento di `image_print`) |
| 0a | `#55ff55` | PF di chi è avvelenato | `u6_actor.cpp:1680-1681` |
| 09 | `#5555ff` | riga sotto il comando scelto | `command_bar.cpp:420` |
| 14, 16 | `#bababa`, `#9a9a9a` | smusso della finestra dei messaggi | indici di PAPER.BMP (x 171-172) |
| 06 | `#aa5500` | ombra dei pulsanti, a sinistra e in basso | indici delle tessere 384-415 (colonna 0, riga 15) |
| e0-e7 | `#ff0000` → `#ffdf00` | fuochi, bracieri, candele: il motore li fa ruotare | `game_palette.cpp:148` |
| e8-ef | `#0010ff` → `#61aaff` | oggetti magici "BluGlo", anche loro ruotano | `game_palette.cpp:149` |
| 0e, 21-24 | `#ffff55`, `#fbcb00` … `#eb6100` | riempimento delle scritte del menu principale, riga per riga | `tools/glifi_menu.py:10` (`LINES`) |

### 1.4 I pulsanti della barra dei comandi

Le tessere 384-415 sono pulsanti già smussati. Letti pixel per pixel (dump degli indici da
`MAPTILES.VGA`), hanno tutti la stessa costruzione:

- colonna 0 e riga 15: ombra 06 `#aa5500` (fuori dal pulsante, a sinistra e in basso);
- colonna 1 e riga 14: buio (bordo interno sinistro e inferiore);
- riga 0 e colonna 15: luce (bordo superiore e destro), con l'angolo in alto a destra ancora più chiaro (0e/0f);
- angoli (0,0) e (15,15): pergamena 31.

**La luce viene da nord-est, le ombre cadono a sud-ovest.** È la regola che la guida estende a tutto il sito.

Cinque famiglie di colore, con il loro significato nel gioco:

| Famiglia | Faccia | Luce | Buio | Nel gioco | Tessere |
|---|---|---|---|---|---|
| salmone | 40 `#eb925d` | 80 `#ffcb7d` (o b1 `#f7cbb6`) | 47 `#920000` (o 48, 49, 2d) | Parla, Guarda, Prendi, Lascia, Muovi, Usa | 402-407 |
| blu | 09 `#5555ff` | 0b `#55ffff` | 01 `#0000aa` | Lancia, Riposa, frecce del libro, combattimento | 401, 408, 412, 413, 415 |
| rosso | 04 `#aa0000` | 0c `#ff5555` | 00 `#000000` | Attacca, formazione | 400, 391, 414 |
| magenta | 0d `#ff55ff` | 0f `#ffffff` | 05 `#aa00aa` | viste compagnia, personaggio, inventario, frecce | 384-388 |
| grigio | 07 `#aaaaaa` (409 ha faccia 00) | 0f `#ffffff` | 08 `#555555` | Salva | 409 |

Mappa dei comandi originali (`command_bar.cpp:185-192`): 400 Attacca, 401 Lancia, 402 Parla, 403 Guarda,
404 Prendi, 405 Lascia, 406 Muovi, 407 Usa, 408 Riposa, 414/415 combattimento, 409 salvataggio.

### 1.5 I caratteri

| Font | Formato | Misure | Accentate | Uso nel gioco |
|---|---|---|---|---|
| `U6.CH` | 256 glifi 8×8, 1 bit per pixel, 2048 byte | passo fisso 8 px; linea di base sotto la riga 6, riga 7 per i discendenti (misurato su A, g, p, y, j) | à è é ì ò ù sui byte 5b 5d 7c 7b 5f 3d (`traduzione/charset.tsv`; `tools/README.md`, "Glifi delle lettere accentate") | finestra dei messaggi, scheda, inventario, barra dei comandi |
| `U6.SET` | LZW; altezza 8, larghezze 3-9 px, pixel acceso = 15 | proporzionale, 1 px di spalla a sinistra già dentro il glifo; stessa linea di base | 0x80-0x85 (`tools/u6it.py:326`, disegnate da `wou_font_with_accents`, `u6it.py:332`) | scene di introduzione e finale (`script/script_cutscene.cpp:1116`, formato in `fonts/wou_font.cpp:45-60, 99-120`) |

Nella metà alta di U6.CH ci sono i simboli dell'interfaccia (0x00-0x1f, 0x7d-0x9f), le rune (0xc0-0xdf)
e l'alfabeto gargoyle (0xe0-0xff). Due dettagli preziosi:

- **l'ankh che gira**: il cursore della finestra dei messaggi è il glifo `cursor_char + 5`, cioè 05, 06, 07, 08 in ciclo, che cambia ogni 7 ridisegni (`msg_scroll.cpp:1014-1020`, `MSGSCROLL_CURSOR_DELAY 6` in `msg_scroll.h:38`);
- **la freccia di "continua"**: a fine pagina lampeggia il glifo 01 (`msg_scroll.cpp:1010-1012`).

### 1.6 Le immagini

Oltre alle 2048 tessere e ai ritratti, le forme estratte offrono materiale adatto a un'interfaccia
(le misure vengono dalla lettura dei PNG):

| Forma | Misure | Uso proposto |
|---|---|---|
| `carta.png` (PAPER.BMP) | 320×200 | cornice di fiamme (derivata, vedi 3.1) e rotolo dei messaggi (ritaglio) |
| `titles-00.png`, `titles-01.png` | 283×52, 206×29 | logo "Ultima VI" e "The False Prophet" nella fascia nera |
| `end-10/11/12.png` | 318×65, 318×35, 318×48 | cartigli di fiamma completi sui quattro lati, con trasparenza: pagine di lettura, traguardi sbloccati (sono gli stessi su cui il finale scrive, `ending.lua:99-101, 122, 130`) |
| `end-02.png` | 57×41 | il Codex aperto: intestazione delle Missioni o del Manuale |
| `end-04.png` | 113×94 | pietra con l'esagramma: fondo per la Sala dei traguardi |
| `gypsy-199.png` | 320×200 | l'Avatar di pietra con l'ankh riflesso nel lago: intestazione dei Traguardi |
| `gypsy-00.png` | 320×200 | la zingara: il futuro "veggente del karma" (F5) |
| `intro_3-00.png`, `intro_2-01.png` | 320×200, 320×77 | cerchio di pietre al tramonto; cielo rosso-oro: intestazioni di Diario e Statistiche |
| `intro_3-06.png` | 114×134 | la mano con la pietra lunare: Quaderno o pagina dei segreti |
| `montage-*.png`, `ritratti/avatar-*.png` | 56×64 | ritratti dell'Avatar |
| `mainmenu-00.png` | 223×114 | solo come campione dei colori: le lettere gotiche non bastano per titoli arbitrari (vedi 5.5) |

Da non usare: `intro_1-69` (marchio ORIGIN) e `intro_1-70` ("Lord British Production"), che sono marchi, non arredi.

Due file del gioco non sono ancora estratti e servono (li decodifica già il codice del progetto; li ho
provati in lettura):

- `BLOCKS.SHP`: altri quattro cartigli di fiamma (251×25, 320×35, 320×48, 320×77) usati dall'introduzione (`intro.lua:390, 408, 430`); si leggono con `tools/u6shp.py` come le altre forme, basta aggiungerlo alla tupla di `estrai_grafica.py:105`;
- `NEWMAGIC.BMP`: il fondo del libro degli incantesimi, 144×82, una pergamena con il rullo a destra (`views/spell_view.cpp:52-53, 72`); stesso formato di PAPER.BMP (`files/u6_bmp.cpp:51-57`).

---

## 2. La direzione artistica

**Il portale è lo schermo del gioco allargato.** Fuori c'è il nero del monitor VGA; dentro, la
pergamena 31 chiusa dalla cornice di fiamme; sopra, come nell'introduzione, il titolo su nero.
Ogni sezione è uno degli oggetti o dei riquadri che il giocatore conosce: la finestra dei messaggi,
il libro degli incantesimi, la scheda del personaggio, i cartigli del finale.

Sei regole, da cui discende tutto il resto:

1. **Solo colori di U6PAL.** Ogni colore del CSS è un indice della tavolozza, annotato accanto al valore. Nessuna sfumatura morbida: i "gradienti" sono gradini di una rampa (la fiamma 32-3e, l'oro del menu 0e-24).
2. **Pixel interi.** Tutto ciò che è pixel art si ingrandisce di un fattore intero, con `image-rendering: pixelated` (già la scelta dichiarata in `estrai_grafica.py:9`). Un pixel di gioco è `--px: 2px`. I font di gioco solo a 16, 24, 32 px.
3. **Luce da nord-est.** Ombre, smussi e rilievi come nei pulsanti della barra: chiaro in alto e a destra, scuro a sinistra e in basso, ombra 06 verso sud-ovest. Vale anche per le ombre dei titoli.
4. **Tre voci tipografiche, ognuna al suo posto.** U6 Carattere (8×8) per ciò che nel gioco è interfaccia: comandi, numeri, date, righe di cronaca. U6 Racconto (U6.SET) per titoli ed etichette. Un carattere di lettura d'epoca per ogni testo che superi due righe.
5. **Icone = tessere.** Mai più simboli Unicode: ogni icona è una tessera di `tessere.png`, scelta tra oggetti e interfaccia del gioco (tabelle in 3.5).
6. **Movimento come nel gioco, e con parsimonia.** Solo i movimenti che il motore fa davvero: l'ankh che gira, la freccia che lampeggia, i colori del fuoco che ruotano. Tutti spenti con `prefers-reduced-motion`.

---

## 3. I componenti, uno per uno

### 3.1 La fascia e lo schermo (cornice di fiamme)

- **Fascia nera** in cima: `titles-00.png` a 1× (283×52) e, accanto, "Britannia" in U6 Racconto 16 px color pergamena (contrasto 19.3:1 sul nero) con "compagno di viaggio" in 14 `#bababa` (10.8:1). Il logo è azzurro su nero come nell'introduzione: sulla pergamena non si leggerebbe.
- **Schermo**: un unico contenitore con fondo 31 e bordo `border-image`.

`carta.png` **non si può usare direttamente** come bordo a nove fette: la finestra dei messaggi occupa
l'angolo in basso a destra, e il rullo (x 313-319, y 106-192) finirebbe stirato lungo tutto il lato
destro. Due strade, entrambe verificate nel prototipo:

- **Cornice derivata** (`strumenti/ritagli.py`, funzione `cornice`): si parte da `carta.png`, la metà bassa del lato destro diventa la metà alta capovolta, la metà destra del bordo inferiore diventa la sinistra specchiata, l'interno diventa pergamena. Ne esce `cornice.png`, 320×200, con quattro angoli e quattro lati puliti e lunghi (288 e 168 px di lato), così la ripetizione non si nota:

  ```css
  .schermo { background: var(--pergamena); border: solid transparent; border-width: calc(16 * var(--px));
    border-image: url(assets/u6/cornice.png) 16 fill / calc(16 * var(--px)) round; image-rendering: pixelated; }
  ```
- **Cartigli pronti** (`end-10/11/12.png`, e i quattro di `BLOCKS.SHP` una volta estratti): hanno fiamme su tutti i lati e trasparenza fuori. Spessore della fiamma misurato (primo pixel di pergamena per riga e colonna): `end-10` 1-7 px in alto, 1-5 in basso, 3-6 ai lati; `end-11` fino a 9 in alto; `end-12` fino a 8. Un taglio `9 6 6 6` va bene per tutti e tre.

In Chromium 150 `image-rendering: pixelated` vale anche per `border-image`: nello screenshot del
prototipo le fiamme restano a pixel netti. In Firefox non l'ho verificato.

### 3.2 La barra dei comandi (navigazione)

La navigazione fra sezioni diventa la barra dei comandi del gioco:

- una **riga di data** sopra le icone, come "data Wind: x" in `command_bar.cpp:462-466`: "4 luglio 161 · ore 10:00" in U6 Carattere (data e ora vengono già da `vivo.json`; il vento no, vedi proposta 22);
- **un pulsante per sezione**: quadrato di 20×20 pixel di gioco (40 px) con faccia, luce, buio e ombra della famiglia, e dentro la tessera a 2×. L'etichetta sotto, in U6 Racconto 16 px: il gioco non aveva etichette, ma sul web servono;
- **scelto** (`aria-current="page"`): la riga 09 blu sotto, spessa un pixel di gioco, come `command_bar.cpp:419-420`;
- sul telefono la barra **scende in fondo allo schermo**, fissa, come nel gioco (dove sta in basso a sinistra), con il bordo superiore di fiamma.

Icone e famiglie proposte (tutte verificate a 2× su pulsante, vedi prototipo):

| Sezione | Tessera | Oggetto (obj) | Famiglia | Perché |
|---|---|---|---|---|
| Mappa | 693 | telescopio (154) | salmone | guardare lontano; si riconosce a colpo d'occhio |
| Diario | 691 | pergamena (152) | salmone | la pergamena dei messaggi |
| Traguardi | 592 | amuleto ankh (74) | magenta | il simbolo dell'Avatar; il magenta è la famiglia delle viste della compagnia |
| Quaderno | 689 | calamaio (150) | salmone | scrivere |
| Manuale | 570 | Codex, libro aperto (59) | salmone | il libro che si legge |
| Incantesimi | 568 | libro di magia (57) | blu | è l'aspetto del libro nel gioco; blu come "Lancia" (401) |
| Statistiche | 861 | meridiana (235) | blu | misurare il tempo e il viaggio |
| (Esporta, futuro) | 409 | pulsante "salva" del gioco | grigio | è l'icona del salvataggio (`command_bar.cpp:190`) |

Scartate dopo la prova a 2×: 538 stivali (macchia rossa), 645 boccale (un punto), 698 orologio (forma
arancione illeggibile), 1872 scialuppa (sembra una porta), 604 portale lunare fotogramma 0 (un triangolino:
va usato il fotogramma 1, tessera 605).

Stati (il gioco ne ha solo due: normale e scelto; gli altri sono invenzioni coerenti con la luce da nord-est):

| Stato | Resa |
|---|---|
| normale | faccia, luce in alto e a destra, buio a sinistra e in basso, ombra 06 fuori |
| sopra (hover) | la faccia prende il colore della luce (salmone 40 → 80) |
| premuto (active) | smusso invertito e pulsante spostato di un pixel di gioco verso l'ombra (−1, +1): si "schiaccia" nella sua ombra |
| scelto | riga 09 sotto il pulsante |
| fuoco da tastiera | contorno tratteggiato 09, un pixel di gioco, staccato di 4 px (4.68:1 sulla pergamena) |

### 3.3 La striscia del cielo, dal vivo

È l'orologio del gioco e costa poco: il motore la calcola da ora e giorno, che `vivo.json` fornisce già
(`misc/live_state.cpp:115`, campi `ora` e `data`). Il port in JavaScript (ES5, da mettere in `comune.js`):

```js
// sun_moon_strip_widget.cpp:96-150 e nuvie_defs.h:100-101, coordinate in pixel di gioco
var POS = [[120,6],[112,3],[104,1],[96,-1],[88,-2],[80,-3],[72,-4],[64,-4],[56,-4],[48,-3],[40,-2],[32,-1],[24,1],[16,3],[8,6]];
function astri(giorno, ora, eclissi) {            // giorno del mese 1-28, ora 0-23
  var a = [];
  if (eclissi) a.push([363, ora - 5]);
  else if (ora === 5 || ora === 19) a.push([361, ora - 5]);
  else if (ora > 5 && ora < 19) a.push([362, ora - 5]);
  if (!eclissi) {
    var f = Math.round((giorno - 1) / 1.75) % 8, p = (ora + 1 + 3 * f) % 24;               // Trammel
    if (p >= 5 && p <= 19) a.push([f ? 584 + 8 - f : 584, p - 5]);
    var g = (giorno - 1) % 9 - 1; g = g >= 0 ? g : 0; p = (ora - 1 + 3 * g) % 24;          // Felucca
    if (p >= 5 && p <= 19) a.push([g ? 584 + 8 - g : 584, p - 5]);
  }
  return a.map(function (x) { return { tessera: x[0], x: POS[x[1]][0], y: POS[x[1]][1] }; });
}
```

- La terra (tessere 352-360) si disegna **sopra** gli astri, come nel motore (prima `display_sun`, poi le tessere, `sun_moon_strip_widget.cpp:65-74`): sole e lune tramontano dietro le colline.
- In posizione 0 e 14 il motore taglia l'astro a 10 righe (`:116-119`): con `overflow: hidden` sul contenitore l'effetto è lo stesso.
- **Sottoterra** (z da 1 a 5) la striscia diventa la volta della caverna: 372, sette volte 373, 374 (`:79-93`). È il segnale più "da gioco" che si possa dare per il livello su cui si trova l'Avatar.
- Con `Math.round` non ci sono pareggi da temere: `(giorno − 1) / 1.75` non vale mai k + 0.5 per un giorno intero.
- Onestà: Nuvie stesso dubita della sua costante di Felucca (commento a `:142-143`). La striscia riproduce ciò che si vede in ScummVM, che è quello che serve.

Nella Mappa la stessa striscia **sostituisce il cursore "Ora del giorno"** (`index.php:46`, `app.js:188-190`):
si trascina il sole lungo le 15 posizioni.

### 3.4 Le tre cornici

| Cornice | Sorgente | Taglio (alto destra basso sinistra) | Dove |
|---|---|---|---|
| **Schermo** | `cornice.png` derivata da PAPER.BMP | 16 16 16 16, `round` | il contenitore di ogni pagina; la barra in basso sul telefono (solo il lato alto) |
| **Rotolo** | `rotolo.png`: PAPER.BMP x 171-319, y 106-195 (149×90) | 13 8 11 5, `repeat` | finestre di cronaca, dialoghi (`dialog`, oggi `stile.css:58`), popup della mappa, editor del Quaderno, avvisi |
| **Cartiglio** | `end-10/11/12.png`, poi `BLOCKS.SHP` | 9 6 6 6, `round` | pagine di lettura (missioni, Manuale), traguardi sbloccati |

Le fette del rotolo sono misurate sugli indici: il cappuccio superiore del rullo va da y 106 a 118
(quindi 13 righe in alto, per tenerlo intero nell'angolo), quello inferiore da 185 a 195 (11 righe);
lo smusso grigio occupa x 171-175 (5 colonne), il rullo x 312-319 (8 colonne). Il lato destro ripetuto è
l'asta del rullo, uniforme in verticale: si ripete senza cuciture. `ritagli.py` rende trasparenti gli
angoli esterni allo smusso, così il rotolo si posa anche su fondi diversi dalla pergamena.

### 3.5 Le icone: una sola immagine, una sola funzione

Tutte le icone sono ritagli di `tessere.png` (64 tessere per riga, `estrai_grafica.py:52-76`), con
posizione calcolata dal numero. CSS:

```css
.tessera { --s: 2; --tx: 0; --ty: 0; display: inline-block; width: calc(16px * var(--s)); height: calc(16px * var(--s));
  background: url(u6/tessere.png) no-repeat; background-size: calc(1024px * var(--s)) calc(512px * var(--s));
  background-position: calc(var(--tx) * -16px * var(--s)) calc(var(--ty) * -16px * var(--s)); image-rendering: pixelated; }
```

JS (ES5, in `comune.js` accanto a `esc`):

```js
function tessera(n, scala, titolo) {
  return '<span class="tessera" style="--s:' + (scala || 2) + ';--tx:' + (n % 64) + ';--ty:' + Math.floor(n / 64) + '"' +
    (titolo ? ' role="img" aria-label="' + esc(titolo) + '"' : ' aria-hidden="true"') + '></span>';
}
```

Gli attributi `style` sono ammessi dalla CSP del sito (`style-src 'self' 'unsafe-inline'`, `web/.htaccess:9`).
Le tessere degli oggetti si ricavano da `BASETILE[obj] + fotogramma`; quelle sotto sono verificate
sul file `ul6/BASETILE` e guardate a 3×.

**Categorie dei traguardi** (le nove di `traguardi.js:5-6`, contate in `catalogo.json` + `traguardi_generali.json`):

| Categoria | Traguardi | Tessera | Oggetto | Famiglia della medaglia |
|---|---|---|---|---|
| Viaggi | 25 | 614 | sestante (93) | salmone |
| Incontri | 36 | 402 | pulsante "Parla" | salmone |
| Crescita | 9 | 527 | scudo magico (16) | rosso |
| Virtù | 18 | 592 | amuleto ankh (74); per le singole virtù le rune 872-879 (242-249) | magenta |
| Missioni | 8 | 571 | Libro delle Profezie (60) | salmone |
| Segreti | 7 | 575 | chiave (64) | grigio |
| Curiosità | 29 | 694 | sfera di cristallo (155) | blu |
| Combattimento | 6 | 554 | spada (43) | rosso |
| Magia | 9 | 596 | bastone (78) | blu |

**Eventi del Diario** (i tipi di `diario.js:6-11`):

| Tipo | Oggi | Tessera | Cosa |
|---|---|---|---|
| sessione | ⏻ | 890 | falò acceso (obj 253, fotogramma 1) |
| luogo | ⌂ | 614 | sestante |
| livello (profondità) | ⇅ | 630 | scala di legno (106) |
| incontro | ☺ | 402 | "Parla"; nei popup il ritratto dell'NPC |
| compagnia | ⚑ | 384 | vista della compagnia (`views/actor_view.cpp:150`) |
| livello_personaggio | ★ | 527 | scudo magico |
| karma | ☥ | 592 | amuleto ankh |
| oggetto | ◆ | 623 | zaino (99) |
| quest | ✦ | 691 | pergamena |
| traguardo | ✪ | glifo U+E005 | l'ankh del font, in oro |
| morte | ✝ | 892 | lapide (255) |
| finale | ♛ | 570 | Codex |
| veicolo | ⛵ | 1872 | scialuppa (414): leggibile solo a 3×; in alternativa 690 |
| viaggio (portali) | ◎ | 605 / 603 | portale lunare blu / rosso (85 / 84, fotogramma 1) |
| gargoyle (lingue) | ✎ | glifo gargoyle | dal font U6 Rune |
| partita | ✧ | 409 | "salva" |

**Reagenti** (oggi pallini colorati, `incantesimi.js:5-14`): le loro tessere vere, 576 perla nera, 577 muschio
sanguigno, 578 aglio, 579 ginseng, 580 mandragora, 581 belladonna, 582 seta di ragno, 583 cenere sulfurea
(obj 65-72).

**Interfaccia**: 410 casella vuota dell'inventario (`TILE_U6_EQUIP`, `core/tile_manager.h:90`), 389 casella
bloccata (`:81`), 364 e 365 cursori di direzione e bersaglio (`:74-75`), 380-383 scintille magiche verde,
viola, rossa, blu (`:77-80`), 412/413 frecce del libro (`spell_view.cpp:324-330`), 1785 l'Avatar rivolto
verso il basso (obj 410 base 1776 + 9, formula di `actors/u6_actor.cpp:414-421` con i dati di
`actors/u6_actor_types.h:101`).

Scala: le icone stanno a 2× (32 px), come i font di gioco a 16 px. **Unica eccezione**: le piccole icone
in linea col testo (categoria nella scheda) a 1×, 16 px; hanno pixel più fini dei caratteri vicini, ed è un
compromesso accettabile solo lì.

### 3.6 Controlli, finestre, avvisi

| Componente | Oggi | Proposta |
|---|---|---|
| Pulsanti di modulo | `button` generico, `.primario` oro (`stile.css:15-18`) | pulsante smussato con etichetta in U6 Racconto; **Salva** grigio con la tessera 409, **Elimina** rosso (famiglia di "Attacca"), **Annulla** salmone |
| Campi di testo | bordo marrone | fondo 32, riga inferiore 3e, testo in Lettura; la ricerca si apre con il `>` del prompt (`msg_scroll.cpp:256`) in U6 Carattere |
| Dialoghi | pannello scuro | cornice **rotolo** |
| Avvisi (`.avviso`, `stile.css:216-219`) | riquadro scuro | rotolo piccolo con l'ankh che gira e, all'arrivo, un lampo di una delle scintille 380-383 |
| Caricamento | niente | l'ankh che gira (glifi E005-E008) |
| Cursore del disegno | `crosshair` (`stile.css:102`) | `cursor: url(u6/cursore.png) 16 16, crosshair` con la tessera 365 a 2× |
| Barre di scorrimento | di sistema | `scrollbar-color: var(--fiamma-6) var(--pergamena-2)` |
| Selezione del testo | di sistema | `::selection { background: #5555ff; color: #fff }` (5.09:1) |
| Favicon | ankh SVG disegnato a mano (`assets/icona.svg`) | la tessera 592 o il glifo 05 a 32×32 |

---

## 4. Sezione per sezione

### 4.1 Mappa: lo schermo di gioco

La pagina più riconoscibile diventa la disposizione di PAPER.BMP a tutta finestra:

- **mappa a sinistra**, **colonna a destra larga 136 pixel di gioco, cioè 272 px**, come le viste del gioco (`view.cpp:48`). Il pannello di oggi è largo 270 px (`stile.css:26`): basta spostarlo a destra;
- nella colonna, dall'alto: la **striscia del cielo** (3.3), la **compagnia** come la vista del gioco (sprite a 2×, nome e PF in U6 Carattere, PF nei colori del motore: 48 normale, 0c sotto 10, 0a se avvelenato, `u6_actor.cpp:1677-1686`, con un segno oltre al colore per chi non distingue i rossi), il **karma**, e in fondo il **rotolo** con le ultime righe della cronaca e il prompt `>` con l'ankh che gira, che è anche il campo di ricerca;
- **sotto la mappa**, la barra dei comandi della pagina: livelli, strati, strumenti di disegno (oggi `.barra-disegno`, `stile.css:92-101`) come pulsanti smussati;
- **segnaposto dell'Avatar**: la sua tessera 1785 a 2× al posto del disco d'oro (`app.js:338`, `stile.css:52-54`); per i compagni servirebbe il loro obj, che `vivo.json` non dice (proposta 22); intanto un ankh piccolo;
- **etichette dei luoghi** (`stile.css:49-50`) in U6 Racconto 16 px, pergamena con contorno nero di un pixel di gioco (sulla mappa scura);
- **popup** nel rotolo, con il ritratto 56×64 a 1× per i personaggi (o 2× su schermi grandi) e il testo dei libri in Lettura;
- **coordinate** (`#coordinate`, `stile.css:36-37`) come lettura del sestante: tessera 614 e numeri in U6 Carattere.

### 4.2 Diario: la finestra dei messaggi e il libro

- **Cronaca** dentro il rotolo, una riga per evento in U6 Carattere 16/20 px, tessera dell'evento a sinistra (tabella in 3.5), data reale e data di Britannia sotto in U6 Racconto grigio 19. Nomi di luoghi e persone come parole chiave (04 sottolineato a puntini: il 0c del gioco sulla pergamena fa solo 2.89:1). In fondo, il prompt con l'ankh che gira: dice "il diario è vivo".
- **Separatori di giorno** (`.giorno-reale`, `stile.css:175-176`): una riga di fiamma 39 e la data in U6 Racconto.
- **Missioni**: ogni missione in un cartiglio (`end-10`), titolo in U6 Racconto 24, sintesi in Lettura; i passi fatti con l'ankh U+E005, quelli da fare con la casella vuota 410 a 1×; barra di avanzamento "di fiamma" (gradini 37/38 su 32, bordo 3e).
- Intestazione: `end-02.png`, il Codex aperto, o `intro_3-00.png`, il cerchio di pietre.

### 4.3 Traguardi: la sala delle medaglie

- Intestazione su nero con `gypsy-199.png` (l'Avatar di pietra con l'ankh) a 1× centrato.
- Riepilogo: "23 su 147" in U6 Racconto 32 px, barra di fiamma. Per la categoria Virtù, le **otto rune 872-879** che si accendono (a colori) quando la virtù corrispondente ha almeno un traguardo: serve un campo facoltativo `virtù` nel catalogo.
- **Scheda sbloccata**: cornice del cartiglio `end-12`, medaglia = pulsante della famiglia della categoria con la tessera del traguardo, sigillo d'oro con l'ankh (U+E005) nell'angolo, contorno che cambia colore sugli otto indici del fuoco e0-e7 (`game_palette.cpp:148`) come i bracieri. Titolo in U6 Racconto, descrizione in Lettura, date in corsivo grigio.
- **Da sbloccare**: bordo 16 grigio, titolo in grigio 19, medaglia = casella vuota 410; se il traguardo ha un contatore, barra e numeri in U6 Carattere ("640/1000").
- **Segreto**: bordo tratteggiato 3e, titolo **scritto in rune** con il font U6 Rune ("SEGRETO"). Variante per appassionati, da legare al livello di spoiler globale già proposto: scrivere in rune il titolo vero, decifrabile solo da chi conosce l'alfabeto runico.
- Campo facoltativo **`tessera`** in ogni traguardo del catalogo (numero di tessera); se manca, vale la tessera della categoria. Così "Il vero Avatar" può mostrare la chiave 575, "Viaggio lunare" il portale 605, e così via.
- **Avviso di sblocco** (`traguardi.js:58-65`): rotolo, scintilla 380-383 per due secondi, sigillo che si posa.

### 4.4 Quaderno: la pergamena da scrivere

- Il foglio (`.testo-foglio` e `.foglio`, `stile.css:152-155`) dentro il **rotolo**: è la stessa pergamena col rullo del libro di magia e della finestra dei messaggi. Testo in Lettura 17/28, cursore del testo (`caret-color`) 48.
- Titolo del foglio in U6 Racconto 24; pulsante "Nuova pagina" salmone con il calamaio 689.
- Elenco degli appunti (`#elenco-appunti`) come righe della cronaca; i segni del tipo (`.segno-mappa`, `.segno-diario`, `.segno-disegno`, `stile.css:144-147`) diventano tessere: 693, 691, 689.
- **Tag** come sigilli di ceralacca: etichetta in U6 Racconto su faccia salmone smussata, a 1 pixel di gioco.
- I colori delle note e dei disegni (oggi oro, rosso, verde, blu, viola, bianco in `index.php`) diventano indici: 36 `#ffcb14`, 04 `#aa0000`, 6a `#04b600`, 09 `#5555ff`, 9a `#b600b6`, 0f `#ffffff`. Sulla mappa, che è scura, si leggono tutti (il più debole, 04, fa 2.71:1 sul nero: per i disegni sottili va rinforzato con il contorno nero che `.disegno-testo` ha già, `stile.css:104`).

### 4.5 Manuale: il Compendio

- Indice (`#indice-manuale`) come dorso di libro: capitoli in U6 Racconto, libro rosso 690 accanto alle parti, Codex 570 accanto al Compendio.
- Pagine nei **cartigli**, titoli in U6 Racconto 24 con ombra d'oro a sud-ovest, capolettera in U6 Racconto 32.
- Scansioni (`.scansione img`, `stile.css:235`) incorniciate dallo smusso grigio del rotolo.
- Colonna inglese (`.con-inglese`) in Lettura corsivo grigio 19.
- Tabella del quiz anti-copia come la scheda del personaggio: domande in Lettura, risposte in U6 Carattere.

### 4.6 Incantesimi: il libro di magia del gioco

- Una vista **"Libro"**, un cerchio per pagina, sul fondo `libro.png` (NEWMAGIC.BMP) a 2× (288×164) o allargato con il rotolo: è letteralmente il libro del gioco.
- In testa "1º cerchio" come nel gioco (`spell_view.cpp:264-265` scrive il cerchio sotto il fondo), frecce **412/413** blu per voltare pagina (`spell_view.cpp:324-330`).
- Ogni incantesimo: nome in U6 Racconto, formula (Vas Flam) in 01 `#0000aa` (12.2:1), reagenti con le **loro tessere** 576-583 a 1× in linea o a 2× nella scheda.
- Il numero a destra di ogni incantesimo che il gioco mostra (`spell_view.cpp:294`, quante volte si può lanciare coi reagenti posseduti) si può rifare quando `vivo.json` porterà i reagenti in inventario: è il "calcolatore dei reagenti" già proposto.
- Sopra una scheda d'incantesimo, contorno che scorre sugli indici **BluGlo** e8-ef (`game_palette.cpp:149`).
- Filtri dei cerchi: otto pulsanti blu con il numero in U6 Carattere.

### 4.7 Statistiche: la scheda del personaggio

La scheda del gioco (`views/actor_view.cpp:187-253`) è il modello: nome centrato, ritratto a sinistra,
colonna di valori "STR: DEX: INT: … Magic, Health, Lev/Exp" in U6.CH.

- **Testata**: ritratto dell'Avatar (`ritratti/avatar-N.png`), nome, ore di gioco; numeri grandi in U6 Racconto 32 (inchiostro 3e, mai l'oro sulla pergamena: 1.40:1).
- **Righe di valori** in U6 Carattere, una tessera per statistica (le chiavi sono quelle del cronista, `mappa/cronista.py:259-348`):

| Statistica | Tessera | | Statistica | Tessera |
|---|---|---|---|---|
| passi | 1785 Avatar | | png_conosciuti | 402 Parla |
| portali_rossi / portali_lunari | 603 / 605 | | giorni | 362 sole |
| compagni_max | 384 compagnia | | karma_max | 592 ankh |
| livello_max, esperienza | 527 scudo magico | | luoghi_visitati | 614 sestante |
| morti | 892 lapide | | citta_visitate | 1240 insegna |
| resurrezioni | 592 ankh | | dungeon_visitati | 630 scala |
| riposi | 704 letto (o 408 Riposa) | | livelli_visti | 373 volta della caverna |
| sessioni | 890 falò | | secondi_di_gioco | 861 meridiana |

- **Grafici a pixel**: barre a gradini di 8 px riempite con la rampa della fiamma (33 → 3a), niente curve lisce; andamenti per sessione come colonne larghe una tessera.
- **Il cumulativo di più partite** come l'inventario del gioco: griglia di tessere 4 per riga (`views/inventory_widget.cpp:82-83`, 72×64) con il conteggio in U6 Carattere, per esempio gli oggetti trovati in tutte le partite.
- Intestazione su nero: `intro_2-01.png`, il cielo rosso-oro.

---

## 5. I caratteri

### 5.1 Webfont dai font di gioco

`strumenti/genera_webfont.py` (fontTools 4.57, già installato) costruisce font TrueType veri, in WOFF2,
disegnando ogni pixel acceso come un quadrato di 128 unità: em = 8 pixel = 1024 unità. Tratti orizzontali
continui fusi in un solo rettangolo. Linea di base sotto la riga 6, ascendente 7 pixel, discendente 1,
come misurato sui glifi.

| Font | Sorgente | Glifi | Peso | Contenuto |
|---|---|---|---|---|
| **U6 Carattere** | `ul6/U6.CH` + `build/ul6/U6.CH` | 184 | 3.0 KB | ASCII dall'originale; à è é ì ò ù dalla build italiana; `°` dal vecchio glifo di `{`; À È É Ì Ò Ù con l'accento disegnato due righe sopra la cella (il gioco non ha maiuscole accentate, `traduzione/glossario.md`); « » · … — disegnati a mano; ’ ‘ “ ” – come alias; i simboli dell'interfaccia nell'area privata **U+E000 + byte** (U+E001 freccia "continua", U+E005-E008 l'ankh che gira, U+E00B ♂, U+E00C ♀) |
| **U6 Racconto** | `build/ul6/U6.SET` | 118 | 2.3 KB | ASCII proporzionale, accentate da 0x80-0x85, maiuscole accentate, « » · … — |
| **U6 Rune** | metà alta di `ul6/U6.CH` | 95 | 1.8 KB | il carattere c si scrive con il glifo 128 + c, come fa `genera_rune.py:18-24`: maiuscole = rune, minuscole = gargoyle |

Con U6 Rune il testo tra `< >` dei cartelli diventa testo vero (selezionabile, ricercabile, colorabile
in CSS) invece di una fila di `span.glifo` su `rune.png`.

I tre file vanno solo nel sito privato: sono dati di Origin come la grafica (`mappa/LEGGIMI.md:8-9`).
Lo script invece può stare nel repository pubblico, perché legge i file del gioco e non li contiene.

### 5.2 Dimensioni

| Uso | Dimensione | Pixel di gioco | Interlinea |
|---|---|---|---|
| righe di cronaca, date, numeri, riga dei comandi | 16 px | 2 px | 20 px (16 se si vuole la densità del gioco) |
| etichette, titoli di scheda | 16 px (U6 Racconto) | 2 px | 20 px |
| titoli di sezione | 24 px | 3 px | 24-28 px |
| titolo di pagina, numeri grandi, capolettera | 32 px | 4 px | 32 px |

Mai 12, 14, 18, 20 px: i quadrati cadrebbero a metà dei pixel e si sfocherebbero. Mai grassetto o corsivo
(`font-synthesis: none`). Nessuna spaziatura extra: U6 Racconto ha già il pixel di spalla dentro il glifo.

**Schermi ad alta densità.** A 1× e 2× di densità tutto resta netto. A 1.25 o 1.5 (molti portatili Windows)
2 px CSS diventano 2.5 o 3 px fisici e alcune righe di pixel riescono più spesse di altre. Rimedio
proposto: la preferenza "scala dei pixel" (1×, 2×, 3×) oppure un calcolo in JS di
`--px = round(2 × devicePixelRatio) / devicePixelRatio`.

### 5.3 Il carattere di lettura

Un font da 8 pixel regge due righe, non un paragrafo: a 16 px la U6 Carattere mette 16 px per lettera
(una riga di cronaca su un telefono tiene 20 caratteri). Per ogni testo lungo serve un carattere d'epoca:

- **Proposta: URW Bookman** (Light, Light Italic, Demi), già installato in `/usr/share/fonts/opentype/urw-base35/`, ridotto al latino dell'Europa occidentale più le virgolette e i trattini tipografici: circa 20 KB per stile. Ha la rotondità e il tratto largo dei manuali di gioco di ruolo di fine anni Ottanta, sta bene accanto ai pixel grossi di U6.SET, e le accentate italiane ci sono tutte.
- Licenza: AGPL-3 con eccezione per i font (`/usr/share/doc/fonts-urw-base35/copyright`). Per un sito privato dietro password non ci sono problemi; per un eventuale repository pubblico è meglio non includerlo e lasciare che lo script lo generi.
- Alternativa nello stesso pacchetto: **P052** (disegno Palatino), più classica e più stretta.
- Se si preferisse un font con licenza OFL (EB Garamond, Alegreya), andrebbe scaricato: è una scelta dell'utente.
- Uso: 17 px, interlinea 28 px, righe di al massimo 62 caratteri (`max-width: 62ch`), inchiostro 48 (9.92:1).

### 5.4 Ripieghi

`font-display: swap`, e pile di ripiego: `"U6 Carattere", "Courier New", monospace` (stessa idea di passo
fisso), `"U6 Racconto", "Lettura", Georgia, serif`, `"Lettura", "Bookman Old Style", "URW Bookman", Georgia, serif`.
La CSP del sito ammette i font dal sito (`default-src 'self'`, `.htaccess:9`): niente da cambiare.

### 5.5 E le lettere gotiche del menu?

`tools/glifi_menu.py:14-18` ha solo I n t r o d u c i C e T a s f A l g w (più p, v, R ricavate a mano):
bastano per "Traguardi" ma non per "Diario" (manca la D), "Mappa" (M), "Quaderno" (Q). Non sono una base
per i titoli. Del menu si prende il **colore**: i cinque ori di `LINES` per decorazioni su fondo scuro.

---

## 6. Token CSS, griglia, stati, telefono, accessibilità

### 6.1 Token

Il blocco usato dal prototipo è in `prototipo/stile.css` (righe 13-65); qui sotto c'è anche la rampa BluGlo, che il prototipo non usa. Ogni colore con il suo indice:

```css
:root {
  --px: 2px;                 --tessera: calc(16 * var(--px));
  --nero: #000000;           /* 00 */
  --pergamena: #fff7c3;      /* 31 */   --pergamena-2: #ffef86;  /* 32 */
  --fiamma-1: #ffe749; /* 33 */ --fiamma-2: #ffdf38; /* 34 */ --fiamma-3: #ffd324; /* 35 */ --oro: #ffcb14; /* 36 */
  --fiamma-4: #ffba00; /* 37 */ --fiamma-5: #eb9200; /* 38 */ --fiamma-6: #d37100; /* 39 */ --brace: #be5500; /* 3a */
  --brace-2: #aa3c00;  /* 3b */ --tizzone: #962800;  /* 3c */ --tizzone-2: #7d1800; /* 3d */
  --inchiostro-scena: #690800; /* 3e */   --inchiostro: #820000;   /* 48 */
  --evidenza: #ff5555;       /* 0c, solo decoro */   --parola-chiave: #aa0000; /* 04 */
  --veleno: #55ff55;         /* 0a */   --selezione: #5555ff;    /* 09 */
  --smusso-1: #bababa;       /* 14 */   --smusso-2: #9a9a9a;     /* 16 */
  --grigio-testo: #656565;   /* 19 */   --ombra: #aa5500;        /* 06 */
  --salmone: #eb925d; --salmone-luce: #ffcb7d; --salmone-buio: #920000;   /* 40 80 47 */
  --blu: #5555ff;     --blu-luce: #55ffff;     --blu-buio: #0000aa;       /* 09 0b 01 */
  --rosso: #aa0000;   --rosso-luce: #ff5555;   --rosso-buio: #000000;     /* 04 0c 00 */
  --magenta: #ff55ff; --magenta-luce: #ffffff; --magenta-buio: #aa00aa;   /* 0d 0f 05 */
  --grigio: #aaaaaa;  --grigio-luce: #ffffff;  --grigio-buio: #555555;    /* 07 0f 08 */
  --fuoco-0 … --fuoco-7: #ff0000 #ff1c00 #ff4100 #ff6100 #ff7d00 #ff9a00 #ffbe00 #ffdf00;  /* e0-e7 */
  --blugl-0 … --blugl-7: #0010ff #1028ff #1c45ff #2c5dff #3875ff #4586ff #559aff #61aaff;  /* e8-ef */
  --menu-1 … --menu-5: #ffff55 #fbcb00 #f7a600 #ef8200 #eb6100;                         /* 0e 21-24 */
  --f-gioco: "U6 Carattere", "Courier New", monospace;
  --f-racconto: "U6 Racconto", "Lettura", Georgia, serif;
  --f-lettura: "Lettura", "Bookman Old Style", "URW Bookman", Georgia, serif;
  --f-messaggi: var(--f-gioco);      /* "testo leggibile" la porta a var(--f-lettura) */
}
```

Il pulsante smussato in una regola sola, con le famiglie come variabili:

```css
.pulsante { --faccia: var(--salmone); --luce: var(--salmone-luce); --buio: var(--salmone-buio);
  width: calc(20 * var(--px)); height: calc(20 * var(--px)); background: var(--faccia);
  box-shadow: inset 0 var(--px) 0 var(--luce), inset calc(-1 * var(--px)) 0 0 var(--luce),
              inset var(--px) 0 0 var(--buio), inset 0 calc(-1 * var(--px)) 0 var(--buio),
              calc(-1 * var(--px)) var(--px) 0 var(--ombra); }
```

### 6.2 Griglia

- Unità: il pixel di gioco (2 px). Spaziature solo multiple: 4, 8, 12, 16, 24, 32, 48 px. Il ritmo "vero" è la cella del font (8 pixel di gioco = 16 px) e la tessera (32 px).
- Larghezza massima del contenuto 1280 px = 40 tessere; colonne fluide (7/5 nel Diario, 3/2 oggi).
- Mappa: colonna destra fissa di 272 px (136 pixel di gioco), mappa fluida.
- Tutte le altezze delle righe in px interi pari, perché la linea di base cada su un pixel intero.

### 6.3 Movimento

| Effetto | Origine nel motore | CSS |
|---|---|---|
| ankh che gira | glifi 05-08, `msg_scroll.cpp:1014-1020` | quattro glifi in fila in una finestra larga uno, `translateX` con `steps(4)`, 0.8 s (il ritmo del gioco dipende dai fotogrammi: 0.8 s è una stima) |
| freccia "continua" | glifo 01 a intermittenza, `msg_scroll.cpp:1010-1012` | `U+E001` con `opacity` a due passi, per "carica altri" |
| brace | indici e0-e7 ruotati, `game_palette.cpp:148` | contorno del pulsante con otto colori a `steps(1)` |
| BluGlo | indici e8-ef, `game_palette.cpp:149` | stesso, sugli incantesimi |

Con `prefers-reduced-motion: reduce` tutto si ferma su un fotogramma (il prototipo lo fa).

### 6.4 Telefono

Verificato nel prototipo a 390 px:

- la barra dei comandi diventa **fissa in basso**, solo icone (etichette in `title` e `aria-label`), con il bordo superiore di fiamma; sette pulsanti da 40 px stanno anche in 320 px; l'area toccabile di ogni voce è alta 46 px (sopra il minimo di 24 di WCAG 2.2 e vicino ai 44 consigliati);
- la cornice dello schermo passa a 1× (16 px), il resto resta a 2×;
- una colonna sola; cronaca con interlinea 20 px, perché a quella larghezza le righe vanno a capo;
- la fascia nera tiene il logo a 1× (283 px) e toglie il motto;
- il cielo resta (304 px) e va sotto la testata.

### 6.5 Accessibilità: i contrasti, calcolati

Rapporti WCAG calcolati sui valori della tavolozza:

| Testo o segno | Su | Rapporto | Esito |
|---|---|---|---|
| inchiostro 48 `#820000` | pergamena 31 | 9.92 | AAA |
| inchiostro delle scene 3e | pergamena | 11.83 | AAA |
| parola chiave 04 `#aa0000` | pergamena | 7.14 | AAA |
| **evidenza del gioco 0c `#ff5555`** | pergamena | **2.89** | **non basta**: solo decoro, nel testo si usa 04 |
| testo spento 19 `#656565` | pergamena | 5.37 | AA |
| formula 01 `#0000aa` | pergamena | 12.24 | AAA |
| **veleno 0a `#55ff55`** | pergamena | **1.22** | mai come testo sulla pergamena; per i PF avvelenati 6d `#047100` (5.74) più un segno |
| **oro 36 `#ffcb14`** | pergamena | **1.40** | mai testo; solo ombre e riempimenti |
| fiamma 39 (bordi, barre) | pergamena | 3.15 | sufficiente per elementi non testuali (≥ 3) |
| faccia salmone 40 | pergamena | 2.20 | il bordo del pulsante lo danno buio 47 e ombra 06 (4.83) |
| selezione 09 (fuoco, riga scelta) | pergamena | 4.68 | sufficiente (≥ 3) |
| pergamena 31 | nero | 19.34 | AAA |
| grigio 14 `#bababa` | nero | 10.82 | AAA |
| oro 36 | nero | 13.80 | AAA |
| bianco su selezione 09 | — | 5.09 | AA (`::selection`) |

Altre regole:

- ogni tessera usata come icona ha un testo alternativo (`aria-label`) o è decorativa (`aria-hidden`), come nella funzione `tessera()`;
- lo stato non è mai solo colore: i PF bassi hanno anche un segno, la riga di selezione anche `aria-current`, lo sblocco anche il testo;
- **preferenza "testo leggibile"**: sposta `--f-messaggi` sulla Lettura per chi fatica coi pixel; si salva per il singolo visitatore con `U6.scrivi` (`web/assets/comune.js:22-28`);
- `lang="it"` c'è già (`inc/comune.php:29`).

**Tema scuro**: il gioco non ne ha uno, la pergamena è la sua identità, e la pagina ha già il nero fuori
dallo schermo. Propongo di non farlo. Se servisse per la lettura notturna, la variante "a lume di
candela" con fondo 8f `#28200c` e testo pergamena (14.86:1) andrebbe provata a parte.

---

## 7. Il prototipo

`prototipo/index.html` + `prototipo/stile.css`, nessuno script. Mostra:

1. **fascia nera** con `titles-00.png` e il motto;
2. **schermo** con la cornice di fiamme derivata;
3. **testata**: riga di data in U6 Carattere, **barra dei comandi a icone** (7 sezioni, tessere 693, 691, 592, 689, 570, 568, 861, famiglie salmone, magenta e blu, Diario scelto con la riga blu) e **striscia del cielo** alle 10 del 4 luglio (sole in posizione 5, Trammel e Felucca in fase 2, calcolati con le formule del motore);
4. **Diario in pergamena**: la cronaca nel **rotolo** (sei eventi con le loro tessere, parole chiave, date, prompt con l'ankh che gira), poi una **pagina di lettura** nel cartiglio `end-10` con capolettera, testo in Bookman e un cartello in rune;
5. **schede di traguardo** nelle tre forme: sbloccato (cartiglio `end-12`, medaglia smussata, sigillo, brace animata), da sbloccare con contatore (casella 410, barra, "640/1000"), segreto (titolo in rune);
6. **campionario** di colori e caratteri.

Verifica: screenshot con Chromium 150 senza interfaccia a 1400×1700 e 390×2400. I font si caricano anche
da `file://`, i pixel dei caratteri e delle cornici restano netti, la barra dei comandi scende in basso
sul telefono. Non verificato: Firefox e Safari; gli stati `:hover` e `:active` (definiti nel CSS, non
fotografabili senza interazione).

Differenze volute rispetto al sito vero: le immagini di gioco hanno percorsi relativi alla cartella del prototipo (`../../web/assets/u6/...`)
(nel sito diventano `assets/u6/...`); le posizioni delle tessere sono scritte a mano negli attributi `style`
(nel sito le calcola `tessera()`); la data, il cielo e i dati sono finti.

---

## 8. Come arrivarci

Ordine proposto, ogni passo pubblicabile da solo:

1. **Risorse** (nessun cambiamento visibile): `ritagli.py` dentro `estrai_grafica.py`, più `BLOCKS.SHP` nella tupla di `:105` e `NEWMAGIC.BMP`; `genera_webfont.py` in `mappa/strumenti/`; aggiornare la tabella "Rigenerare" di `mappa/LEGGIMI.md`.
2. **Fondamenta**: token, `@font-face`, `.tessera`, `.pulsante`, cornici in testa a `stile.css`; `tessera()` in `comune.js`; `testata()` in `inc/comune.php` con fascia nera, barra dei comandi e posto per il cielo (le icone in `SEZIONI`, `inc/comune.php:8-15`, come terzo elemento).
3. **Pagine di testo** (Diario, Traguardi, Quaderno, Manuale, Incantesimi): sostituire le icone Unicode (`diario.js:6-11`, `traguardi.js:47, 61`), i pallini dei reagenti (`incantesimi.js:5-14`) e le regole di colore.
4. **Cielo dal vivo** nella testata di tutte le pagine (legge `vivo.json` come fa già la Mappa).
5. **Mappa come schermo di gioco**: pannello a destra, compagnia, rotolo, segnaposto a tessera, cursore 365.
6. **Statistiche**, insieme allo studio dei dati.

Da decidere con l'utente: il carattere di lettura (Bookman o P052, o un OFL da scaricare); se scrivere in
rune i titoli veri dei segreti; se la barra dei comandi stia in alto (coerenza fra pagine) o in basso
anche sul computer (fedeltà al gioco).

---

## 9. Le proposte, numerate

**Direzione e struttura**

1. Lo **schermo di gioco** come impianto di ogni pagina: fascia nera col logo `titles-00` sopra, pergamena 31 con la cornice di fiamme sotto.
2. **Barra dei comandi** come navigazione: pulsanti smussati nelle cinque famiglie del gioco, tessere per le sezioni, riga blu 09 sulla sezione attiva, riga di data sopra; in basso e fissa sul telefono.
3. **Striscia del cielo dal vivo** in testata: sole, lune nelle loro fasi, eclissi, volta della caverna sottoterra (port di `sun_moon_strip_widget.cpp`); nella Mappa sostituisce il cursore dell'ora.
4. **Icone = tessere**: un solo sprite, la funzione `tessera()`, tabelle per sezioni, categorie, eventi, statistiche, reagenti, interfaccia.
5. **Tre cornici** con le loro fette: schermo (`cornice.png`), rotolo (finestra dei messaggi), cartiglio (`end-10/11/12`, poi `BLOCKS.SHP`).
6. **Estrazioni in più**: `BLOCKS.SHP`, `NEWMAGIC.BMP`, cornice e rotolo derivati, cursore 365, favicon con l'ankh.

**Sezioni**

7. **Mappa come schermo di gioco**: colonna destra da 272 px con cielo, compagnia (PF nei colori del motore), karma e rotolo con prompt di ricerca; Avatar con la tessera 1785; etichette in U6 Racconto; popup nel rotolo coi ritratti; coordinate come sestante.
8. **Diario** come finestra dei messaggi (cronaca in U6 Carattere, parole chiave accessibili, ankh vivo) e **Missioni** come libro nei cartigli.
9. **Traguardi** come sala delle medaglie: casella 410 per i bloccati, cartiglio e brace per gli sbloccati, rune per i segreti, otto rune delle virtù, campo `tessera` nel catalogo, avviso con scintille 380-383.
10. **Quaderno** come pergamena col rullo, calamaio, tag come sigilli, colori di note e disegni presi dalla tavolozza.
11. **Manuale** come Compendio: cartigli, capolettera, scansioni con lo smusso grigio.
12. **Incantesimi** come libro di magia del gioco: fondo NEWMAGIC, frecce 412/413, reagenti con le loro tessere, BluGlo.
13. **Statistiche** come scheda del personaggio: ritratto, righe di valori con tessere, grafici a gradini di fiamma, cumulativo come griglia d'inventario.

**Caratteri**

14. **U6 Carattere**: webfont 8×8 da U6.CH con accentate italiane, maiuscole accentate, « » · … — e i simboli d'interfaccia in U+E000.
15. **U6 Racconto**: webfont proporzionale da U6.SET per titoli ed etichette.
16. **U6 Rune**: webfont runico e gargoyle al posto delle immagini di `rune.png`.
17. **Carattere di lettura** URW Bookman (ridotto a 20 KB per stile) con la regola: pixel per due righe al massimo, Bookman per i paragrafi.

**Token, stati, accessibilità**

18. **Token solo dalla tavolozza**, con l'indice accanto a ogni valore, e 04 al posto di 0c per le parole chiave nel testo.
19. **Stati come nel gioco**: selezione blu, pressione verso l'ombra, fuoco tratteggiato 09; ankh che gira per i caricamenti; brace e BluGlo per sblocchi e magia; tutto fermo con il movimento ridotto.
20. **Preferenze per il visitatore**: "testo leggibile" e "scala dei pixel" (1×, 2×, 3×, o calcolata sulla densità dello schermo).
21. **Telefono**: comandi in basso, cornice a 1×, una colonna, bersagli di tocco da 46 px.
22. **Più dati dal vivo per l'estetica**: in `misc/live_state.cpp:115-128` aggiungere `vento` (`Weather::get_wind_dir_str`, `core/weather.h:65`), `eclissi` (`weather.h:78`), l'obj di ogni compagno (per disegnarne lo sprite) e il numero del ritratto dell'Avatar (lo legge `portraits/portrait_u6.cpp:80-84` da OBJLIST 0x1c72).
23. **Controlli e dettagli**: Salva grigio con la tessera 409, Elimina rosso, dialoghi e avvisi nel rotolo, cursore del disegno a mirino, barre di scorrimento e selezione nei colori del gioco, favicon ankh.
24. **Nessun tema scuro**: la pergamena è l'identità del gioco; eventualmente una variante "a lume di candela" da provare a parte.

**Totale: 24 proposte.**

---

## 10. Indice dei riferimenti

| File | Righe o funzione | Per che cosa |
|---|---|---|
| `mappa/strumenti/estrai_grafica.py` | 9, 33-35, 45-50, 52-76, 105 | pixelated, conversione della tavolozza, PAPER.BMP, foglio delle tessere, elenco delle forme |
| `scummvm-it/engines/ultima/nuvie/screen/game_palette.cpp` | 75-79, 96-98, 144-158 | conversione `<< 2`, fondo 0x31, rotazione e0-e7, e8-ef |
| `…/fonts/u6_font.h` | 25-26 | colori 0x48 e 0x0c |
| `…/fonts/wou_font.cpp` | 45-60, 99-120 | formato di U6.SET |
| `…/gui/widgets/command_bar.cpp` | 128-132, 185-192, 413-420, 462-466 | posizione, icone 400-415, riga di selezione 09, data e vento |
| `…/gui/widgets/msg_scroll.cpp` | 174-175, 207-218, 256, 1002-1020 | colori, posizione 176,112, prompt `>`, ankh che gira e freccia |
| `…/gui/widgets/msg_scroll.h` | 29-30, 38 | 17×10 caratteri, ritardo del cursore |
| `…/gui/widgets/map_window.cpp` | 163 | mappa 11×11 |
| `…/views/view.cpp`, `view_manager.cpp` | 48; 86-102 | viste 136×96 a 176,8 |
| `…/views/sun_moon_strip_widget.cpp` | 61-150 | cielo, astri, fasi, volta della caverna |
| `…/core/nuvie_defs.h` | 100-101 | periodi di Trammel e Felucca |
| `…/views/actor_view.cpp` | 144-162, 187-253 | icone delle viste, scheda del personaggio |
| `…/views/spell_view.cpp` | 52-53, 72, 264-265, 294, 324-330 | NEWMAGIC.BMP, cerchio, conteggio, frecce |
| `…/views/inventory_widget.cpp` | 82-83 | casella vuota 410, griglia 4 per riga |
| `…/core/tile_manager.h` | 74-90 | cursori, scintille, caselle |
| `…/actors/u6_actor.cpp` | 414-421, 1677-1686 | tessera dell'Avatar, colori dei PF |
| `…/actors/u6_actor_types.h` | 101 | dati dell'Avatar (obj 410) |
| `…/portraits/portrait_u6.cpp` | 80-84, 89-120 | ritratto dell'Avatar in OBJLIST, numerazione dei ritratti |
| `…/misc/live_state.cpp` | 115-128 | campi di `vivo.json` |
| `…/core/weather.h` | 65, 78 | vento, eclissi |
| `…/script/script_cutscene.cpp` | 1116 | U6.SET per le scene |
| `…/scripts/u6/ending.lua`, `intro.lua` | 99-101, 122, 130; 390-394, 408, 430 | cartigli END e BLOCKS, colore 0x3e |
| `tools/u6it.py` | 326, 332 | accentate di U6.SET |
| `tools/glifi_menu.py` | 10-18 | colori e lettere gotiche del menu |
| `mappa/strumenti/genera_rune.py` | 1-4, 18-24 | rune come metà alta di U6.CH |
| `mappa/web/assets/stile.css` | 1-5, 8-9, 26, 36-37, 49-54, 58, 76-78, 92-102, 152-155, 175-176, 213-219 | ciò che cambia |
| `mappa/web/assets/diario.js`, `traguardi.js`, `incantesimi.js`, `app.js`, `comune.js` | 6-11; 5-6, 47, 58-65; 5-14; 188-190, 338; 22-28 | icone, medaglie, reagenti, ora, segnaposto, preferenze |
| `mappa/web/inc/comune.php`, `index.php`, `.htaccess` | 8-15, 26-51, 29; 46; 9 | sezioni e testata, cursore dell'ora, CSP |
| `mappa/cronista.py` | 259-348 | chiavi delle statistiche |
