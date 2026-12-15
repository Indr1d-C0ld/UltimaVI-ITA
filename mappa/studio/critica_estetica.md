# Critica dello studio «Britannia con gli occhi di Ultima VI» (estetica)

Revisione di `studio/estetica.md` (24 proposte numerate nel § 9, con il prototipo e i due script
`strumenti/genera_webfont.py` e `strumenti/ritagli.py`), 24 settembre 2026. Ho riletto tutto lo studio,
controllato ogni riferimento sul codice e sui dati di oggi e rifatto con script di sola lettura le
misure che contano: tavolozza, contrasti, tessere, forme, glifi, port della striscia del cielo.

**Avvertenza sui numeri di riga.** Il progetto cambia mentre lo si esamina: `live_state.cpp` è stato
modificato alle 15.15, `traguardi.js` e `diario.js` alle 15.18, `app.js` alle 15.24, `cronista.py` alle
15.13, `catalogo.json` e `.htaccess` alle 15.08. Le righe citate qui valgono per i file delle 15.25. Molti
riferimenti dello studio, scritto alle 10.37, non tornano più per queste modifiche e non per errori
dell'analista. La tabella del § 6 li aggiorna.

Abbreviazioni: `N:` = `scummvm-it/engines/ultima/nuvie/`, `L:` = `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/`,
`W:` = `mappa/web/`. Gli altri percorsi partono dalla radice del progetto.

## In sintesi

| Esito | Quante | Quali |
|---|---|---|
| Confermate | **9** | 1, 6, 8, 10, 11, 16, 17, 18, 19 |
| Da correggere | 15 | 2, 3, 4, 5, 7, 9, 12, 13, 14, 15, 20, 21, 22, 23, 24 |
| Da scartare, intere | 0 | nessuna |
| Da scartare, sotto-proposte | 3 | titolo vero dei segreti in rune (9), sole trascinabile al posto dell'ora (3), secondo generatore di webfont (14-15) |

Sui dati lo studio è di rara precisione. Ho ricontrollato:

- i 60 valori esadecimali della tavolozza, tutti esatti;
- i 30 rapporti di contrasto, tutti esatti;
- tutti i numeri di tessera ricavati da `ul6/BASETILE`, tutti esatti;
- le misure delle forme e di `BLOCKS.SHP`;
- la costruzione dei pulsanti 384-415;
- le coordinate del motore.

Il port JavaScript della striscia del cielo è equivalente al C++, compresi l'arrotondamento e il modulo
negativo. Il prototipo funziona. Ci sono però errori che pesano e lacune importanti:

1. **Lo studio ignora i webfont che il progetto ha già.** `mappa/strumenti/genera_font.py` (ore 10.09,
   prima dello studio) genera `W:assets/u6/font/u6-pergamena.woff2`, `u6-rune.woff2` e `u6-narrativa.woff2`.
   Lo studio propone uno script nuovo e famiglie con altri nomi. Intanto il generatore esistente ha due
   difetti, che lo studio corregge senza saperlo: il glifo ☥ è **vuoto** e la linea di base di U6 Narrativa
   è sbagliata di un pixel (§ 2, proposte 14-15).
2. **Il rotolo non si ripete senza cuciture.** Il ritaglio di PAPER.BMP porta con sé le fiamme e i buchi
   neri della cornice dello schermo. Inoltre `border-image-repeat: round` riscala le fette e contraddice la
   regola dei «pixel interi» (proposta 5).
3. **Tre affermazioni sui dati dal vivo sono sbagliate.** L'eclissi è già in `vivo.json` (è `timer[15]`),
   l'obj dei compagni si ricava da `personaggi.json` e l'inventario, reagenti compresi, c'è già. Manca
   invece il **veleno**, che serve ai PF verdi della proposta 7 (proposte 7, 12, 22).
4. **Striscia del cielo.** Al livello 5, la Terra dei Gargoyle, il motore mostra la superficie e non la
   volta della caverna. Il sole trascinabile perde le ore notturne del cursore 0-23. Un'eclissi fuori
   dalle ore 5-19 manda in errore il port (proposta 3).
5. **Libro degli incantesimi.** Il gioco italiano non scrive «1º cerchio» ma «I / grado», e nel libro
   usa 33 nomi abbreviati (proposta 12).
6. **Lacune.**
   - `VELLUM1.SHP` contiene i **pulsanti con scritta** del gioco: sono il modello naturale dei pulsanti di
     modulo, che lo studio inventa.
   - `U6MCGA.PTR` contiene i veri puntatori del mouse.
   - Manca la barra del karma del gioco (`N:gui/widgets/karma_bar.cpp`).
   - Mancano i marcatori e la legenda della Mappa.
   - Mancano le nuove sezioni chieste dall'utente (Personaggi, Schermate), che portano la barra dei comandi
     a 9 voci.

---

## 1. Proposte confermate

Ho verificato quello che queste schede affermano. Le note aggiungono dettagli o rinviano a correzioni
fatte altrove, ma non cambiano la proposta.

| # | Proposta | Verifica e note |
|---|---|---|
| 1 | Schermo di gioco come impianto | La cornice derivata è corretta (`ritagli.py`, funzione `cornice`). Il lato destro capovolto e il bordo basso specchiato tolgono per intero la finestra dei messaggi: ho confrontato `carta.png` e `cornice.png` pixel per pixel. Fondo 0x31 con dithering spento: `N:screen/game_palette.cpp:96-98`. `titles-00.png` misura davvero 283×52. **Note.** (a) Nel CSS di § 3.1 va `repeat` e non `round` (vedi 5). (b) Il logo a 1× ha pixel grandi la metà di quelli del resto della pagina (`--px: 2px`). È una scelta accettabile, ma va dichiarata come eccezione alla regola 2. |
| 6 | Estrazioni in più | `BLOCKS.SHP` si decodifica con `tools/u6shp.read_lib` in 4 immagini: 251×25, 320×35, 320×48 e 320×77, come dichiarato. `NEWMAGIC.BMP` è 144×82 (`N:views/spell_view.cpp:52-53`) e ha il formato di PAPER.BMP. La tupla delle forme è in `mappa/strumenti/estrai_grafica.py:105-106`. NEWMAGIC.BMP va letto con la stessa via di `carta()` (`:45-50`), non con quella delle forme. **Note.** Il rotolo derivato è da rifare (vedi 5) e il cursore 365 va sostituito dai puntatori del gioco (vedi 23). Ci sono altre quattro estrazioni utili (§ 4, L2-L4). |
| 8 | Diario come finestra dei messaggi | Le parole chiave evidenziate sono fattibili senza toccare il testo degli eventi: `rif` porta l'entità, cioè il nome inglese del luogo per l'evento `luogo` (`mappa/cronista.py:372`) e il numero dell'attore per l'evento `incontro` (`:464`). Da lì si passa ai nomi italiani con `luoghi.json` e `personaggi.json`. 04 al posto di 0c è giusto: 7.14 contro 2.89 (ricalcolato). **Note.** (a) Lo studio scrive la data di Britannia «in U6 Racconto grigio 19», ma la regola 4 vuole le date in U6 Carattere: va scelta una delle due. (b) L'icona dell'evento `traguardo` in oro sulla pergamena non va (vedi 4). |
| 10 | Quaderno | I colori di note e disegni si salvano per **nome** (`W:api.php:169`, `:231`), non per valore. La tabella nome → valore sta in `W:assets/disegno.js:7` (`COLORI`) e in `W:assets/app.js:12` (`COLORI_NOTA`), non in `index.php`, che contiene solo le voci dei `<select>` (`:69-70`, `:90-91`). Cambiare i valori è quindi retroattivo e sicuro. Le tessere 693, 691 e 689 per i segni sono verificate. |
| 11 | Manuale | Nulla da obiettare. Il libro 690 (obj 151 «libro») e il Codex 570 sono verificati. |
| 16 | U6 Rune al posto di `rune.png` | È fattibile e **in parte fatto**: `genera_font.py:90-91` costruisce già «U6 Rune» con la stessa regola, glifo 0x80 + carattere, come `genera_rune.py:19-24`. Il lavoro vero è in `W:assets/app.js:76-86`, che oggi compone `span.glifo` su `rune.png`: va scritto testo nel font, senza trasformare maiuscole e minuscole (maiuscole = rune, minuscole = gargoyle). |
| 17 | Carattere di lettura URW Bookman | I file ci sono (`/usr/share/fonts/opentype/urw-base35/URWBookman-{Light,LightItalic,Demi}.otf`). La licenza è «AGPL-3 with Font exception» (`/usr/share/doc/fonts-urw-base35/copyright:8-16`). I tre sottoinsiemi del prototipo pesano circa 20 KB ciascuno. |
| 18 | Token solo dalla tavolozza | Tutti i valori sono ricalcolati da `ul6/U6PAL` con la formula di `estrai_grafica.py:33-35`: esatti. Mancano però alcune famiglie di colore che il sito usa già (§ 4, L5-L6). |
| 19 | Stati come nel gioco | La costruzione dei pulsanti è confermata sugli indici di 402 e 409: colonna 0 e riga 15 d'ombra 06, colonna 1 e riga 14 scure, riga 0 e colonna 15 chiare, angoli a 31. La riga 09 sotto l'azione scelta è in `N:gui/widgets/command_bar.cpp:419-420`. Il fuoco 09 sul nero della fascia fa 4.13:1, sufficiente per un segno non testuale. **Note.** (a) I pulsanti con scritta del gioco (`VELLUM1.SHP`, § 4 L1) confermano la luce da nord-est, ma hanno l'ombra esterna in 39 e non in 06. (b) Per brace e BluGlo vedi la nota di movimento alla proposta 9. |

---

## 2. Proposte da correggere

### 2. Barra dei comandi come navigazione

**Cosa non va.**

1. **Altezza della testata.** Oggi tutte le pagine sono `position: fixed` sotto `--alto-testata`, che vale
   52 px (`W:assets/stile.css:2`, `:33`, `:124`). La fascia nera (52 px di logo), la riga di data, i
   pulsanti da 40 px, le etichette e il cielo portano la testata a circa 180-200 px. Sulla Mappa sono
   150 px di carta tolti per sempre. Lo studio non ne parla, e il prototipo non ha una pagina Mappa.
2. **Nove sezioni, non sette.** `studio/aggiunte_utente.md` aggiunge Personaggi (l'Album: `W:dati/album.json`
   è già generato da `mappa/strumenti/genera_album.py`) e l'archivio delle Schermate. Con Statistiche
   fanno 9 voci: 9 × 40 = 360 px, che non stanno nei 320 px che lo studio garantisce.
3. **Riga di data.** Quella del gioco è numerica, «` 7-04-0161 Vento:N`»
   (`N:core/game_clock.cpp:292-296`, `command_bar.cpp:462-466`; « Vento:» in
   `traduzione/scummvm_extra.po:1056-1057`). «4 luglio 161 · ore 10:00» è una reinterpretazione, legittima
   ma da dichiarare come tale.

**Correzione.**

- Sulla Mappa serve una testata compatta: senza fascia nera e con le etichette solo in
  `title`/`aria-label`. `stile.css:132` nasconde già il marchio sulla Mappa fra 701 e 1050 px.
- Si fissa un tetto di altezza per le altre pagine.
- Sul telefono, con 9 voci, servono una barra scorrevole oppure un pulsante «altro», che nel gioco sarebbe
  la freccia magenta 388.

### 3. Striscia del cielo dal vivo

**Cosa non va.**

1. **Il livello 5 non ha la volta.** Il motore disegna la superficie se `level == 0 || level == 5`
   (`N:views/sun_moon_strip_widget.cpp:50-53`). La volta della caverna vale solo per z 1-4, non «da 1 a 5».
2. **L'eclissi c'è già.** `Weather::is_eclipse()` è `timer[15] != 0` (`N:core/weather.cpp:151-156`;
   `OBJLIST_OFFSET_U6_ECLIPSE` 0x1c12 = timer 0x1c03 + 15, `N:save/obj_list.h:42-43`). `vivo.json` porta
   già i 16 timer (`N:misc/live_state.cpp:154-156`). Non serve un campo nuovo: `eclissi = timer[15] > 0`.
3. **Il port si rompe con un'eclissi fuori dalle ore 5-19.** Il motore chiama `display_sun_moon(363, hour - 5)`
   a qualunque ora (`sun_moon_strip_widget.cpp:125-132`: fuori dalle 5-19 legge `skypos` fuori dai limiti).
   Nel port, `POS[x[1]]` diventa `undefined` e `POS[x[1]][0]` lancia un'eccezione.
4. **Il sole trascinabile perde la notte.** Il cursore «Ora del giorno» va da 0 a 23 (`W:index.php:46`) e
   sposta i PNG secondo le agende, compreso «dorme» (`W:assets/app.js:20`; notte in `testoOra`, `:190-194`).
   Il sole ha 15 posizioni, per le ore 5-19. Trascinando il sole non si arriva alle ore in cui i personaggi
   dormono.
5. **Minuzia.** Nello schema di § 1.2 la striscia comincia a x = 184. Il widget sta invece a (168, 6)
   (`N:views/view_manager.cpp:99`, `N:views/party_view.cpp:71-72`, figli posizionati in
   `N:gui/widgets/gui_widget.cpp:155-163`), quindi le tessere di terra cominciano a x = 176. La tabella
   subito sotto («x+8+16i») è giusta.

**Correzione.**

- Volta solo per z 1-4.
- `eclissi` si ricava da `timer[15]`.
- Nel port, `if (eclissi && ora >= 5 && ora <= 19)` (vedi § 5).
- Nella Mappa, la striscia diventa l'etichetta visiva del cursore e non lo sostituisce, oppure diventa un
  cursore a 24 posizioni che di notte mostra solo le lune.
- La testata mostra l'ora **dal vivo** e il cursore della Mappa un'ora **ipotetica**. Due cieli con ore
  diverse sulla stessa pagina confondono: quello del cursore va distinto, per esempio con la scritta «ora
  scelta».

### 4. Icone = tessere

Tutti i numeri sono giusti. Correggo tre scelte e una regola violata.

- **Contrasto.** L'evento `traguardo` usa il glifo U+E005 «in oro». Nella cronaca sta sulla pergamena, e lì
  l'oro 36 fa 1.40:1, contro il minimo di 3 che lo studio stesso fissa al § 6.5. Soluzioni: l'ankh in
  inchiostro 48 (9.92:1), oppure sul sigillo d'oro del prototipo (48 su 36 = 7.08:1).
- **Veicolo.** L'«alternativa 690» per il veicolo è un libro. Meglio 688, l'atto di proprietà navale
  (obj 149): una pergamena con la nave disegnata. La nave vera (obj 412, tessere 1832+) è a più tessere.
- **Città.** Per `citta_visitate`, 1240 (obj 332 «insegna», fotogramma 0) a 3× sembra una pagnotta o
  un'asse. Non risulta provato a 2× come le altre tessere: va provato o sostituito.
- **Ankh sovraccarico.** Il 592 fa da sezione Traguardi, categoria Virtù, evento `karma`, statistica
  `resurrezioni` e favicon. Nella pagina Traguardi, la sezione e la categoria Virtù non possono avere la
  stessa icona.
- **Chiavi delle statistiche.** La statistica si chiama `esperienza_guadagnata` (`mappa/cronista.py:418`),
  non `esperienza`. Manca `finale` (`:446-447`).

### 5. Tre cornici

**Cosa non va.**

1. **Il rotolo non è uniforme a destra.** Ho mappato i pixel di `carta.png` fra x 300 e 319. Fra i due
   cappucci (y 119-184) le colonne 315-319 non sono l'asta del rullo: sono la **cornice di fiamme dello
   schermo**, con macchie nere irregolari (per esempio y 149-157 e 169-174, x 317-319). L'asta è la sola
   linea nera a x 314. Con `repeat`, le macchie si ripetono ogni 66 pixel di gioco. Si vede anche
   ingrandendo `prototipo/img/rotolo.png`.
2. **`round` rompe la regola dei pixel interi.** `border-image-repeat: round` riscala le fette perché ne
   entri un numero intero, con un fattore non intero. È usato per lo schermo (§ 3.1) e per i cartigli
   (§ 3.4). Con `image-rendering: pixelated` restano pixel netti ma di larghezze diverse: «nitido» non
   vuol dire «intero».

**Correzione.**

- La sorgente del rotolo diventa `NEWMAGIC.BMP`. Tra i cappucci (righe 13-65) il suo lato destro è
  identico riga per riga: pergamena, due colonne di fiamma, filo nero, e ci sono smusso grigio e rullo.
  Si ripete davvero senza cuciture. In alternativa si ripuliscono le colonne 315-319 del ritaglio di
  PAPER.BMP copiando una riga pulita.
- `repeat`, oppure `space`, per tutte le cornici. Sulle fiamme il taglio agli estremi non si nota.
- Per le schede e i dialoghi alti conviene anche il vellum di `VELLUM1.SHP` (§ 4, L1): 284×118, con fiamme
  su tutti i lati. È meno schiacciato dei cartigli del finale.

### 7. Mappa come schermo di gioco

**Cosa non va.**

1. **«Basta spostarlo a destra» non basta.** Il pannello è a sinistra per costruzione: `#mappa { left: 270px }`
   e `body.pannello-chiuso #mappa { left: 0 }` (`stile.css:33`, `:35`), con le regole del telefono che lo
   aprono da sinistra (`:65-74`). A destra ci sono già il controllo Leaflet del disegno (`position: 'topright'`,
   `W:assets/disegno.js:199`) e `#coordinate`, fisso a `right: 10px` (`stile.css:36`). La barra del disegno
   è verticale e alta circa 510 px (`stile.css:93-97`): farne una barra orizzontale sotto la mappa è un
   lavoro di struttura, non di CSS.
2. **I PF verdi non sono possibili con i dati di oggi.** Per chi è avvelenato, `vivo.json` non ha nessun
   campo sul veleno: i membri della compagnia hanno n, nome, x, y, z, liv, pf, pfmax, esp
   (`live_state.cpp:144-146`). Serve `actor->is_poisoned()` (`N:actors/actor.h:356-358`).
3. **L'obj dei compagni c'è già.** Si ricava dal numero dell'attore con `W:dati/personaggi.json`, campo
   `o`: Dupre (id 2) ha 376, Shamino (id 3) ha 377. Non serve un dato dal vivo, salvo trasformazioni rare.
4. **Veicolo.** Quando `veicolo` ≠ 0 (`live_state.cpp:134`), il segnaposto
   dell'Avatar deve diventare la tessera del veicolo, non la 1785.
5. **Karma.** Nella colonna va disegnato come la barra che il gioco mostra già, non come oggi
   (vedi § 4, L5).

**Correzione.**

- Fra le cose da fare vanno aggiunte le collisioni sul lato destro: `#coordinate`, il controllo del
  disegno, `.avvisi` (`stile.css:222`) e le regole del telefono.
- Il colore del veleno va collegato alla proposta 22 corretta.
- Gli sprite dei compagni si prendono da `personaggi.json`.
- Il segnaposto dell'Avatar cambia sul veicolo.
- Prima di implementare, un prototipo della pagina Mappa, l'unica non provata.

### 9. Traguardi come sala delle medaglie

**Cosa non va.**

1. **Rune.** «U6 Rune» copre solo da 0x20 a 0x7e (`genera_font.py:90`; `genera_webfont.py`, funzione
   `rune`). Un titolo in minuscolo si scriverebbe in **gargoyle**, e le accentate non hanno glifo. Il
   titolo «SEGRETO» va bene perché è maiuscolo e senza accenti.
2. **Campo `tessera`.** I 30 traguardi `g_` di `traguardi_generali.json` non si scrivono a mano: li genera `cronista.py --scrivi-generali`
   dalla funzione `T()` (`cronista.py:564-566`). Il campo va messo lì. `catalogo.json` invece si ritocca a
   mano (`mappa/LEGGIMI.md`, «Rigenerare»).
3. **Otto rune delle virtù.** Un campo `virtù` annotato a mano funziona, ma c'è un segnale del gioco:
   l'inventario di `vivo.json` (`live_state.cpp:164-170`)
   contiene le rune come obj 242-249. «Runa accesa se è nello zaino della compagnia» non richiede
   annotazioni e all'inizio della partita non scatta, perché l'Avatar parte con spada, Sfera delle Lune e
   ankh (`personaggi.json`, attore 1). Le due letture misurano cose diverse (possesso o traguardi): va
   scelto.
4. **Contatori.** «Se il traguardo ha un contatore» è vago. Sono fattibili subito per le condizioni
   `{'tipo': 'stat', 'nome', 'min'}`: 25 traguardi alle 15.20, perché `cronaca_sintesi` restituisce già
   `stat` (`W:api.php:325-327`). Per gli altri tipi non esiste un avanzamento numerico.
5. **Movimento.** Il contorno a brace su **ogni** traguardo sbloccato, con decine di schede, fa una pagina
   che tremola.

**Correzione.**

- Rune in maiuscolo e senza accenti (`normalize('NFD')`, come `U6.normalizza` in `W:assets/comune.js:16-18`).
- `tessera` in `T()`.
- Una scelta esplicita per le otto rune.
- Contatori solo per le condizioni `stat`.
- La brace solo sull'ultimo traguardo sbloccato, oppure al passaggio del puntatore.
- La variante con il titolo vero in rune è scartata (§ 3).

### 12. Incantesimi come libro di magia

**Cosa non va.**

1. **Cerchio.** «In testa "1º cerchio" come nel gioco» è sbagliato due volte. Il motore scrive il cerchio
   **sotto** il fondo (`N:views/spell_view.cpp:263-266`, `area.top + NEWMAGIC_BMP_H`), e il gioco italiano
   scrive «I» su una riga e «grado» sotto (`traduzione/scummvm_extra.po:945-980`). Il sito invece dice
   «cerchio» (`W:assets/incantesimi.js:20`, `:33`), come il Compendio («Libro dei Cerchi», `traduzione/glossario.md`).
2. **Nomi troppo lunghi per il libro.** A 2× il libro lascia per il nome (144 − 16 − 24) × 2 = 208 px,
   cioè 13 caratteri di U6 Carattere a 16 px. I nomi del sito arrivano a 21 caratteri («Invisibilità di
   massa», `W:dati/incantesimi.json`). Il gioco risolve con 33 nomi brevi
   (`msgctxt "motore/spellbook"`, per esempio «Riv. trapp.», «P. di fuoco»; commento in `spell_view.cpp:292`).
3. **Conteggio.** «Quando `vivo.json` porterà i reagenti»: li porta già (`live_state.cpp:164-170`), ma per
   tutta la compagnia insieme. Il gioco conta solo quelli dell'incantatore (`caster_reagents`,
   `spell_view.cpp:93`, usato in `:300-316`).

**Correzione.**

- Il numero romano, grande, nel libro. Resta da decidere con l'utente fra «grado» (il gioco) e «cerchio»
  (il Compendio e il sito).
- Nel libro, i nomi brevi del po, da esportare in `incantesimi.json`; il nome intero al passaggio del
  puntatore.
- Il conteggio si può fare subito come «reagenti della compagnia», dichiarandolo. Per quello esatto serve
  il proprietario di ogni oggetto in `add_objects` (`live_state.cpp:74-84`).

### 13. Statistiche come scheda del personaggio

- Chiavi: `esperienza_guadagnata`, non `esperienza`; `finale` manca (vedi 4).
- Le etichette della scheda ci sono già in italiano e vanno riusate: FOR:, DES:, INT:, Magia, Salute,
  Liv/Esp (`scummvm_extra.po:984-1001`). Lo studio le cita in inglese («STR: DEX: INT: … Magic, Health,
  Lev/Exp»).
- Il ritratto dell'Avatar è fattibile subito: è il byte 0x1c72 di
  `SAVEGAME/OBJLIST`. Nel salvataggio della build vale 7,
  cioè `avatar-6.png` dopo il decremento di `N:portraits/portrait_u6.cpp:82-84`.
- Per l'impaginazione c'è un modello più vicino della vista del personaggio: il vellum della creazione del
  personaggio e dei riconoscimenti, con titoli in 0c e testo in 48 (`L:intro.lua:1712-1713`, `:2245-2250`).
  Vedi § 4, L1.

### 14-15. Webfont U6 Carattere e U6 Racconto

**Cosa non va.** Lo studio presenta `genera_webfont.py` come proposta nuova, «per `mappa/strumenti/`», senza
citare `mappa/strumenti/genera_font.py` né i tre WOFF2 che quello ha già scritto in `W:assets/u6/font/`, alle
10.09. I nomi di famiglia diversi, «U6 Carattere» e «U6 Racconto» contro «U6 Pergamena» e «U6 Narrativa»,
creerebbero due serie di font parallele. Il confronto va però a favore dello studio:

- `genera_font.py:88` mappa ☥ (U+2625) sul glifo 0x0a, che in `ul6/U6.CH` è **vuoto**: otto byte a zero,
  verificato anche in `build/ul6`. L'ankh è ai glifi 0x05-0x08 (`N:gui/widgets/msg_scroll.cpp:1014`,
  `cursor_char + 5`). Nel font oggi pubblicato il glifo U+2625 ha 0 contorni.
- `genera_font.py:109` dà a U6 Narrativa 2 pixel sotto la linea di base. Le misure dello studio sono giuste:
  in U6.SET «A» ed «e» finiscono alla riga 6, «g», «p» e «y» scendono alla 7. Il 2 è sbagliato di un pixel.
- `genera_font.py:86` prende tutto l'ASCII dall'originale, così «|» (0x7c) esce come «é», che Origin aveva
  già disegnato lì (`traduzione/charset.tsv`), e «{» come «°». Lo studio esclude giustamente quei byte e fa
  del vecchio «{» il segno di grado.

**Correzione.** Le aggiunte dello studio vanno portate **dentro** `genera_font.py`: simboli d'interfaccia in
U+E000 + byte, maiuscole accentate, « » · … —, alias tipografici, segno di grado, e poi il sottoinsieme di
Bookman. Si tiene una sola serie di nomi e si correggono ☥ (glifo 0x05, o 0x05-0x08 in area privata) e la
discesa di U6 Narrativa. Va aggiunta la riga in «Rigenerare» di `mappa/LEGGIMI.md`, che oggi non nomina
né `genera_font.py` né `estrai_grafica.py`.

### 20. Preferenze del visitatore

**Cosa non va.** La «scala dei pixel» calcolata sulla densità dello schermo, con
`--px = round(2 × dpr) / dpr`, sistema immagini e cornici ma **non i font**, fissati a 16, 24 e 32 px CSS
(§ 5.2). A densità 1.25, 16 px CSS diventano 20 pixel fisici, cioè 2.5 per pixel di gioco: il problema resta
proprio sul testo. Inoltre lo zoom del browser cambia `devicePixelRatio` durante la sessione.

**Correzione.** Le dimensioni dei font di gioco si calcolano da `--px`: `font-size: calc(8 * var(--px))`,
12 e 16 volte per i corpi maggiori. `--px` va ricalcolato su
`matchMedia('(resolution: …dppx)')`. «A lume di candela» diventa una terza preferenza, salvata come le altre
con `U6.scrivi` (vedi 24).

### 21. Telefono

**Cosa non va.** Una barra fissa in basso copre tutto ciò che oggi è ancorato a `bottom`:

- `.pagina { bottom: 0 }` (`stile.css:124`);
- `#mappa { bottom: 0 }` (`:33`);
- `#coordinate { bottom: 22px }` (`:36`);
- `.avvisi { bottom: 16px }` (`:222`);
- l'attribuzione di Leaflet.

Il prototipo è una pagina statica che scorre e quindi non lo mostra. Il limite delle 9 sezioni è al punto 2.

**Correzione.** Una variabile `--alto-barra`, 0 sul computer e circa 46 px sul telefono, sommata a tutti
quei `bottom`. Sul telefono le voci sono al massimo 7 (gli altri in «altro»), oppure la barra scorre.

### 22. Più dati dal vivo

| Dato | Stato reale | Cosa fare |
|---|---|---|
| eclissi | **c'è già**: `timer[15]` | niente |
| obj dei compagni | ricavabile da `personaggi.json` (`o`) | niente |
| vento | in ScummVM c'è `get_wind_dir()` numerico (`N:core/weather.h:66-68`); `get_wind_dir_str()` restituisce una stringa **già tradotta** e diversa secondo l'opzione «da/verso» (`N:core/weather.cpp:181-189`) | scrivere nel JSON un numero, con la codifica di OBJLIST 0x1bfa (`obj_list.h:41`, `:70-78`: 0 = N, 1 = NE… 0xff = calma); il testo lo fa il portale |
| ritratto dell'Avatar | ScummVM: `Game::get_portrait()->get_avatar_portrait_num()` (`N:portraits/portrait.h:67`) | come proposto, con questa fonte |
| **veleno** (manca nello studio) | `is_poisoned()` (`actor.h:356-358`) | aggiungere, altrimenti la proposta 7 non si fa |
| modalità di combattimento (facoltativa) | OBJLIST 0x1c69 (`obj_list.h:48`), accanto al byte 0x1c6a (`SOLO`) | per mostrare il pulsante 414/415 come nel gioco (`command_bar.cpp:189`) |

### 23. Controlli e dettagli

- **Cursore.** I veri puntatori del mouse del gioco sono in `ul6/U6MCGA.PTR`, caricati da
  `N:core/cursor.cpp:64` e `:86-120`. Li ho decodificati con `tools/u6lzw.py` e `u6shp.decode`:
  - 0 è la freccia, 11×15, punto caldo (1,1);
  - **1 è il mirino, 9×9, punto caldo (4,4)**;
  - da 2 a 9 sono le otto frecce di direzione.

  Per il disegno va il puntatore 1, con punto caldo (8,8) a 2×. Per tutto il sito si può usare il
  puntatore 0: è la scelta più «da gioco» in assoluto. La tessera 365 è il cursore di bersaglio *sulla
  mappa* (`N:core/tile_manager.h:75`), non il puntatore del mouse.
- **Pulsanti di modulo.** Il gioco ha pulsanti con scritta, in `VELLUM1.SHP` (§ 4, L1). Vanno usati come
  modello al posto di quelli inventati con una tessera dentro. Il testo del gioco, oro 36 su salmone 40, fa
  1.57:1 e si regge solo sull'ombra 3d. Nel sito serve testo 3e (5.38:1) con l'iniziale e l'ombra come
  decorazione.
- **Favicon.** Oggi è `assets/icona.svg` (`W:inc/comune.php:31`). Una PNG da tessera va dichiarata
  `type="image/png"`.

### 24. Nessun tema scuro

**Cosa non va.** Oggi il sito è scuro (`--fondo: #1c1611`, `stile.css:3`) e l'utente lo usa accanto al
gioco. Quasi sempre è un secondo schermo, spesso di sera, e una pergamena `#fff7c3` a tutta pagina
abbaglia. La fedeltà al gioco è fuori discussione: la pergamena occupa 56 786 dei 64 000 pixel di
PAPER.BMP, verificato. Il problema è che la proposta toglie una cosa che l'utente ha oggi.

**Correzione.** La pergamena resta l'impostazione predefinita. «A lume di candela» (8f / pergamena, 14.86:1,
verificato) diventa una preferenza vera accanto a «testo leggibile» (proposta 20), non una prova da fare a
parte. Con i token di § 6.1 costa un blocco di variabili.

---

## 3. Da scartare (sotto-proposte)

| Sotto-proposta | Dove | Motivo |
|---|---|---|
| Scrivere in rune il **titolo vero** dei traguardi segreti | § 4.3, proposta 9 | Non nasconde nulla. Il testo è nel DOM in chiaro: basta copiarlo, e un lettore di schermo lo legge ad alta voce. Il «livello di spoiler» si rispetta non mandando il titolo, come fa oggi `W:assets/traguardi.js:74` («Traguardo segreto»). |
| Il sole da trascinare **al posto** del cursore «Ora del giorno» | § 3.3, proposta 3 | Nella forma proposta perde le ore 20-4 e con esse le agende notturne. Resta la versione corretta al § 2. |
| Un secondo generatore di webfont (`genera_webfont.py`) accanto a `genera_font.py` | § 5.1, proposte 14-15 | Farebbe due serie di font e due nomi per le stesse cose. Le migliorie vanno nel generatore esistente. |

---

## 4. Lacune importanti

**L1. `VELLUM1.SHP`: il vellum e i pulsanti con scritta del gioco.** Non è estratto e lo studio non lo nomina.
Contiene 19 immagini (decodificate con `u6shp.read_lib`):

- **0**: un vellum di fiamme di 284×118 (creazione del personaggio e riconoscimenti,
  `L:intro.lua:1712`, `:2243`), con titoli in 0c e testo in 48 (`:1713`, `:2247-2250`);
- **1-4 e 16-18**: pulsanti con scritta («Transfer», «New Name», «New Sex», «ESC-Abort», «Continue»,
  «↵ - Done», «New Portrait»);
- **5-15**: pulsanti con le lettere A-K.

La costruzione di «Continue», indice per indice:

- faccia 40, luce 80 in alto e a destra, scuro 47 a sinistra e in basso;
- ombra esterna **39**;
- scritta in oro 36 con l'**iniziale in rosso 0c** e un'ombra 3d di un pixel verso sud-ovest.

È esattamente il pulsante di modulo che lo studio inventa al § 3.6, ma con i colori veri. I pulsanti hanno
scritte inglesi: si usa la costruzione, non l'immagine.

**L2. `U6MCGA.PTR`: i puntatori del mouse.** Vedi proposta 23.

**L3. `WOODS.SHP`.** Due illustrazioni:

- 0, 320×200: il bosco;
- 1, 191×200: il carro della zingara (`L:intro.lua:1971`).

Sono l'intestazione naturale del futuro «veggente del karma» (F5) e della sezione Personaggi.

**L4. `WORLDMAP.BMP`.** Una mappa d'insieme di Britannia in 128×128 (1 pixel = 8×8 tessere), nella
tavolozza del gioco e nello stesso formato di PAPER.BMP. È verificata in lettura; Nuvie non la usa (nessun
riferimento nei sorgenti) e l'uso nel gioco originale non l'ho verificato. Serve per:

- una minimappa;
- la «mappa esplorata» (critica delle meccaniche, proposta 4);
- lo sfondo di una mappa di calore nelle Statistiche.

Si aggiunge alle estrazioni della proposta 6. Dalla build va estratto anche `MAINMENU.SHP`: è l'unica forma
tradotta, diversa da `ul6/`, mentre `estrai_grafica.py:23` legge solo `ul6/`.

**L5. La barra del karma che il gioco ha già.** La ScummVM del progetto disegna il karma in cinque segmenti
verticali nel bordo tra mappa e viste (`N:gui/widgets/karma_bar.cpp:71`; file modificato alle 15.25):

- colori 04, 06, 0e, 02, 0b;
- spenti in 08, contorno 00 (`:37-42`, `:126-127`);
- stessi nomi di fascia del portale (`scummvm_extra.po:141-158`).

Il portale usa invece cinque colori inventati (`W:assets/app.js:25-31`), contro la regola 1 dello studio. La
colonna della Mappa (proposta 7) e le Statistiche devono riprodurre la barra del gioco, **contorno nero
compreso**: 0e e 0b sulla pergamena fanno 1.02:1 e 1.13:1, e li rende visibili solo il contorno.

**L6. Marcatori e legenda della Mappa.** È la parte più vista del sito e la più lontana dal gioco:

- luoghi, personaggi e oggetti sono cerchi SVG colorati (`W:assets/app.js:137`, `:145`, `:153`);
- la legenda usa pallini (`:178-180`);
- i dodici colori di categoria sono inventati (`COLORI_CAT`, `:8-11`).

Lo studio tratta solo il segnaposto dell'Avatar. Proposta minima:

- personaggi con il loro sprite rivolto in basso, calcolato dal campo `o` di `personaggi.json` con la
  formula di `N:actors/u6_actor.cpp:414-421`, già verificata dallo studio per l'Avatar;
- oggetti con la loro tessera ai livelli di zoom alti (`oggetti_N.json` ha `o`);
- legenda con le tessere delle categorie.

Prima va controllato che le mappe ad alta risoluzione di `genera_tessere.py` non disegnino già oggetti e
PNG, per non avere doppioni.

**L7. Le sezioni chieste dall'utente durante lo studio** (`studio/aggiunte_utente.md`: Personaggi, Schermate,
ritratti sostitutivi) sono senza progetto estetico. Suggerimenti coerenti con il gioco:

- **Figurina del Personaggi.** Come la vista del ritratto: ritratto centrato, nome sotto a y + 80
  (`N:views/portrait_view.cpp:122-127`) e aspetto nel rotolo sotto, come «Guarda».
- **Sagoma dei non incontrati.** I ritratti sono rettangoli pieni 56×64, quindi un filtro CSS darebbe un
  rettangolo nero. La sagoma giusta è lo **sprite** del PNG (dal campo `o`) spento in grigio 08/16. Dice il
  tipo di personaggio (guardia, mago, contadino) senza svelare il volto.
- **Schermate.** Dentro la cornice dello schermo, a scala intera (320×200 a 2× o 3×).

**L8. Le parole del gioco italiano.** Oltre alla scheda (proposta 13), per le etichette dell'interfaccia il
gioco tradotto ha già i suoi termini («Vento», «grado», «Liv/Esp», i nomi del libro):
`traduzione/scummvm_extra.po` è il glossario dell'interfaccia e va citato accanto a
`glossario.md`.

**L9. Stampa ed esportazione.** L'esportazione è fra gli extra in attesa, ma lo studio non dà regole
`@media print`: via le fiamme e il nero, sì i font e l'inchiostro 48, niente animazioni.

**L10. Peso delle pagine.** Per poche icone ogni pagina caricherebbe `tessere.png` intero (293 KB, 1024×512).
Conviene che lo stesso strumento generi un piccolo foglio con le sole tessere usate come icone, e tenga il
foglio intero per la Mappa.

---

## 5. Verifiche eseguite

Tutte con script di sola lettura; i file di lavoro stanno in `scratchpad/critica_est/`.

- **Tavolozza e contrasti**: da `ul6/U6PAL` con la formula di `estrai_grafica.py:33-35`.
  - Tutti i valori di § 1.3 e § 6.1 e tutti i rapporti di § 6.5 coincidono.
  - Rapporti aggiunti: 48 su 40 = 4.52, 3e su 40 = 5.38, 36 su 40 = 1.57, 48 su 36 = 7.08,
    09 sul nero = 4.13, 0e e 0b sulla pergamena = 1.02 e 1.13.
- **Tessere**: `BASETILE[obj]` da `ul6/BASETILE` per tutti gli oggetti citati, e un foglio di prova a 3-4×.
  - Tutti i numeri sono giusti.
  - La 1785 viene dalla formula di `u6_actor.cpp:414-421` con la riga dell'Avatar di
    `u6_actor_types.h:101` e i campi di `u6_actor.h:46-60`: 1776 + (2·4 + 1 − 1) + 1.
- **Pulsanti**: indici di 402 e 409 da `MAPTILES.VGA` e `OBJTILES.VGA`; «Continue» da `VELLUM1.SHP`.
- **Glifi**: griglia completa di `ul6/U6.CH`.
  - 0x01 è la freccia, 0x05-0x08 l'ankh che gira, 0x0b ♂ e 0x0c ♀; 0x0a è vuoto.
  - In U6.SET e U6.CH la linea di base è sotto la riga 6.
  - I font del prototipo e quelli pubblicati sono stati letti con fontTools.
- **Striscia del cielo**: confronto riga per riga del port con `sun_moon_strip_widget.cpp:95-152`.
  - `Math.round` coincide con `nearbyint`, perché 4(d−1)/7 non vale mai k + ½.
  - Il modulo di Felucca è 9 (`nearbyint(1.1667 × 8)`).
  - Il «−1» a mezzanotte dà −1 in JS e 255 in C: in entrambi i casi l'astro non si disegna.
  - Il caso di prova del prototipo (4 luglio, ore 10) dà il sole in posizione 5 e le due lune in fase 2,
    nelle posizioni 12 e 10, come dichiarato.
- **Forme**: misure di `end-*`, `titles-*`, `gypsy-*`, `intro_*` e `montage-*` confermate. Nota:
  `intro_3-00` è solo il cerchio di pietre sul terreno, con la metà alta trasparente. Il «tramonto» si
  ottiene componendola con `intro_2-01`.
- **Rotolo**: mappa dei pixel di `carta.png` fra x 300 e 319, y 100 e 199, e di `NEWMAGIC.BMP`.

## 6. Riferimenti dello studio da aggiornare

Spostati dalle modifiche fatte al progetto dopo le 10.37, oppure imprecisi:

| Nello studio | Oggi (15.25) |
|---|---|
| `.htaccess:9` (CSP) | `W:.htaccess:29` |
| `stile.css:213-215` medaglia; `:216-219` `.avviso`; `:92-101` `.barra-disegno`; `:102` crosshair; `:104` `.disegno-testo`; `:144-147` segni; `:152-155` foglio; `:175-176` `.giorno-reale`; `:235` `.scansione img` | `:219-221`; `:222-225`; `:95-107`; `:108`; `:110`; `:150-153`; `:158-160`; `:181-182`; `:241` |
| `traguardi.js:47`, `:58-65` | `W:assets/traguardi.js:73`, `:84-91` |
| `app.js:188-190`, `:338` | `W:assets/app.js:190-194`, `:367` |
| `live_state.cpp:115-128` | `N:misc/live_state.cpp:129-146` (campi), `:154-170` (timer, pietre, inventario) |
| `cronista.py:259-348` (statistiche) | aggiornate in punti sparsi fra `:217` e `:546`; `T()` a `:564` |
| «smusso grigio 0x14/0x16» | quasi tutto 0x14: 452 pixel contro 5 di 0x16 in PAPER.BMP |
