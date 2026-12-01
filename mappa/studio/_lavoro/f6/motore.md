# F6 · Ricerca «motore»: la mappa del mondo, Iolo che canta, il gesto della virtù, l'arretrato della F5

*8 ottobre 2026, notte · agente MOTORE della preparazione della F6, seconda stesura («Riprova») · materiale per
`PROGETTO_F6.md`.*

Abbreviazioni come negli studi: `N:` = `scummvm-it/engines/ultima/nuvie/`,
`L:` = `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/`; gli altri percorsi partono da
`/data/claude/ultima6/`. Ogni `percorso:riga` è stato riletto stanotte. Impegno come in `PROGETTO_F5.md:1083`:
**S** = una sessione di lavoro, **M** = da due a quattro, **L** = un lavoro lungo.

**Che cosa cambia rispetto alla stesura di ieri sera.** Le prove di ieri non esistevano più in scratch: sono
state rifatte tutte. Rifacendole e rileggendo il codice sono cambiate queste cose:

- l'originale non apre `WORLDMAP.BMP`
- l'originale **rilegge `BOOK.DAT` a ogni lettura** di un libro: un testo nuovo si legge, e in teoria un testo
  aggiornato a gioco aperto anche (DM10);
- l'originale tiene i blocchi non salvati in file `SAVEGAME/OBJBLKxx.TMP` e li cancella uscendo senza salvare: utile
  per il «Salvataggio Originale» (§4.4);
- un **prototipo Lua** della carta d'insieme gira nel gioco, ma frecce, Esc e Invio non arrivano al Lua (§1.4);
- i musicisti che possono unirsi alla compagnia sono **tre**: Iolo, Gwenno e Leodon (§2.1);
- il sestante funziona anche nella Terra dei Gargoyle, con un grado ogni 2 caselle (§1.1);
- nella finestra di testo le frecce **non** muovono la compagnia: non fanno nulla (§4.2);
- in ScummVM, negli strumenti, Invio chiude ma passa anche al gioco («cosa?»); nell'originale anche le frecce
  chiudono senza muovere (§4.1);
- il percorso dei file originale è sbagliato anche con una cartella del gioco non vuota (§4.4);
- «nell'originale la caduta di un compagno non costa karma» non è verificato: la prova P4 è ancora da fare (§3.1);
- nell'originale le battaglie entrano nel canto come stime del cronista (§2.2);
- righe aggiornate: `L:usecode.lua` (tabella 64-67, `has_usecode` 69-75), `common.lua` (140-222).

## Le prove di stanotte

(il salvataggio è ancora quello del pacchetto, identico a `ul6/SAVEGAME`), configurazione e
salvataggi di ScummVM in scratch, nessun file vero toccato. Processi chiusi per PID, copie grandi cancellate;
restano schermate (`prova_*.png`), la traccia originale (`traccia_dos.txt`), il registro di ScummVM
(`svm_slot1_debug.log`), lo script di decompressione (`exe/unexepack.py`) e i sorgenti del prototipo
(`proto_common.lua`, `proto_WORLDMAP.SHP`).

| # | Prova | Motore | Esito |
|---|---|---|---|
| P-M3 | `BOOK.DAT` con 130 voci (128 e 129 nuove); pergamene (152) di qualità 129, 130 e 128 create col menu dei trucchi di Iolo e guardate | originale | qualità 129: il portolano nuovo, tre pagine, a capo a 17 colonne (`prova_bookdat_dos_1.png`, `_2`, `_3`); qualità 130: «Voce 129 di prova.» (`prova_bookdat_dos_129.png`). Il testo è la qualità meno uno |
| P-M4 | gemma; sfera di cristallo su Trinsic (47S 13E) e su Moonglow (19S 75E) | originale | la gemma dà la vista a retino fatta dalle tessere (`prova_gemma_dos.png`); la sfera chiede «Gradi seguiti da N, S, E o W.» e mostra la mappa normale del punto con l'occhio (`prova_sfera_dos.png`); una volta ha ferito l'Avatar; spostando la vista l'originale scrive i blocchi in `SAVEGAME/*.TMP` |
| P-M5 | liuto: due note, poi `l`; poi una nota e la freccia sinistra | originale | la `l` chiude e non apre «Guarda-» (`prova_strumento_l_dos.png`); la freccia chiude e la compagnia **non** si muove (307,349 prima e dopo; senza strumento la stessa freccia la porta a 306,349) |
| P-M6 | Ctrl+S e «Salvare?», poi Ctrl+Q e «Esci all'originale?» senza salvare | originale | al salvataggio: per ogni blocco `.TMP` cancella il blocco vero e lo rinomina, poi riscrive `OBJLIST` (7283 byte; quello del pacchetto ne ha 7539); uscendo senza salvare cancella tutti i `.TMP`. A «Salvare?» la S non vale, solo la Y |
| P-M7 | liuto di Iolo: note, poi `a`, `l`, freccia su, Esc; poi note e Invio | ScummVM | lettere e frecce non contano, si resta a suonare (`prova_strumento_lettere_svm.png`); Esc chiude col prompt; Invio chiude **e** passa al gioco: «cosa?» (`prova_strumento_invio_svm.png`) |
| P-M8 | finestra di testo (dominio permanente con `general/use_text_gumps=yes`), diario di prova di 46 righe (`U6_DIARIO`), posizione letta da `vivo.json` | ScummVM | tabella al §4.2 (`prova_finestra_testo_*.png`) |
| P-M9 | aiuto dei tasti (H) | ScummVM | «Gi▯ - Cammina verso sud» (`prova_giu_svm.png`, `prova_giu_zoom_svm.png`); nel registro «Could not find classicmacfonts.dat. Falling back to built-in fonts» |
| P-M10 | «1. Salvataggio Originale» dal menu Carica | ScummVM | spariscono gli oggetti del mondo (tappeto, scale, trono, bracieri); restano l'Avatar della partita di prima («Avatar», non «Sir Thomas») e la sua ora (`prova_slot_originale_prima_svm.png`, `prova_slot_originale_svm.png`) |
| P-M11 | `--save-slot=1` all'avvio, con `--debuglevel=3` | ScummVM | «File::open: opening 'savegame/objblkaa' failed», «Failed opening 'savegame/objblkaa'», poi errore di segmentazione (uscita 139), due volte (`svm_slot1_debug.log`) |
| P-M12 | prototipo Lua: `WORLDMAP.BMP` convertita in `WORLDMAP.SHP` (copia di `build/ul6`), codice ALT 777 in una copia di `ultima.dat` | ScummVM | la carta si apre nella finestra della mappa con il punto della compagnia sul castello (`prova_carta_lua_svm.png`, `prova_carta_lua_zoom_svm.png`); dei tasti premuti (su, su, su, Esc, w, k, sinistra, Invio, clic) al Lua arrivano solo `w`, `k` e il clic: «Tasti visti: 119 107 0» (`prova_carta_lua_tasti_svm.png`); la compagnia resta ferma |

---

## In sintesi

| Voce | Che cosa propongo | ScummVM | Impegno | Rischio |
|---|---|---|---|---|
| 32 Mappa del mondo | la carta d'insieme che Origin ha disegnato e mai usato, `WORLDMAP.BMP` (128×128, **un pixel = un grado del sestante**), nella finestra della mappa con la posizione della compagnia; tasto nuovo W e sfera di cristallo che fa scegliere il punto sulla carta | sì, comodità `mappa_mondo`, in C++ | M | basso-medio |
| Iolo canta | il cronista compone una strofa sulle imprese dall'ultimo bivacco (`privato/canto_bivacco.txt`), il motore la fa cantare al primo musicista della compagnia (Iolo, Gwenno o Leodon) dopo il pasto | sì, comodità `canto_bardo` | M | basso-medio |
| 31 Gesto della virtù | l'obolo: la prima volta che si danno almeno 10 monete a Heftimus, l'unico mendicante del gioco, +2 di karma e la notizia del pezzo di mappa in regalo; il «sotto 20» resta nell'elenco chiuso della 17 | sì | S | basso |
| Strumenti | ogni tasto che non è una cifra smette di suonare e non fa altro, come nell'originale | correzione | S | basso |
| Finestra di testo | bloccare l'ingresso sulla finestra mentre è aperta, come fa il menu di gioco; Invio = pagina giù | correzione | S | basso |
| «Giù» | nell'aiuto dei tasti i nomi dei tasti con le accentate che il carattere non ha diventano vocale e apostrofo («Giu'»), i nomi inglesi rimasti (Home, End) si traducono, si elencano tutti i tasti di ogni comando | correzione | S | basso |
| Salvataggio originale | percorso dei file originale costruito bene, errore vero quando non carica, lingua gargoyle letta dove la tiene l'originale, slot 1 protetto e chiamato «Salvataggio Originale» | correzione | S, più M di verifica | basso-medio |

---

## 1. La mappa del mondo in gioco (proposta 32)

### 1.1 Che cosa c'è già

**Nel gioco (Nuvie).**

- **La sfera di cristallo** (oggetto 155, `N:core/u6_objects.h:186`) è in C++: un tiro sull'intelligenza che può
  ferire (`N:usecode/u6_usecode.cpp:1608`), poi «Enter degrees followed by N, S, E or W» (`:1618`); latitudine e
  longitudine lette da `parseLatLongString` (`:1567-1597`: N e W negativi, solo N S E W); limiti `:1626` e `:1641`;
  coordinate `lat*8+360` e `lon*8+304` (`:1632`, `:1647`), sotto terra divise per 4 (`:1650-1652`); infine
  `WizardEyeEffect(loc, 0x28)` (`:1656`). L'originale fa lo stesso: chiede «Gradi seguiti da N, S, E o W.» e può ferire
  (P-M4).
- **Il sestante** dà gli stessi gradi: colonna `x/8` rispetto a 38, riga `y/8` rispetto a 45 in superficie, e
  `x/2`, `y/2` nella Terra dei Gargoyle (livello 5) (`N:usecode/u6_usecode.cpp:2514-2531`); in italiano scrive
  «Lat. 7 S, long. 0 O» (`traduzione/scummvm_extra.po:363-364`; O per ovest, `:349-351`). In superficie un grado
  sono **8 caselle**; sotto terra il sestante «Non si può usare» (`traduzione/scummvm.po:393-394`).
- **La gemma** apre la vista d'insieme, `PeerEffect` (`N:core/effect.cpp:1671-1798`): sopra la finestra della mappa
  (`map_window->get_sdl_surface()`, `set_overlay`, `:1682-1690`) colora 48×48 caselle a 4 pixel l'una
  (`PEER_TILEW`, `N:core/effect.h:634`) per tipo, con i colori della tavolozza (`peer_tilemap`, `effect.h:627-632`;
  `get_tilemap_type`, `effect.cpp:1788-1798`). È una `PauseEffect`: ferma il mondo e aspetta Invio o Esc
  (`effect.cpp:1619-1633`). La gemma la chiama da `use_peer_gem`, centrata «in 11x11 MapWindow»
  (`N:usecode/u6_usecode.cpp:3137-3156`, `:3153-3154`). Nell'originale la vista della gemma ha lo stesso aspetto a retino
  (P-M4, `prova_gemma_dos.png`).
- **L'occhio del mago** (`WizardEyeEffect`, `N:core/effect.cpp:1635-1650`) spegne la mappa dei tasti di ScummVM per
  ricevere i tasti direttamente e la riaccende alla fine (`:1636-1638`, `:1645-1646`): il precedente per qualunque
  vista con un cursore.
- **Il Lua ha la precedenza sul C++ per l'uso degli oggetti** (`N:usecode/u6_usecode.cpp:325-332`, riga 326). La
  tabella e `has_usecode` stanno in `L:usecode.lua:64-67` e `:69-75` (oggi solo telescopio 154 e corno 313). La
  pergamena 152 si legge con LOOK e non ha un USE: un USE in Lua va limitato con un controllo sulla qualità dentro
  `has_usecode` (`mappa/studio/critica_meccaniche.md:102`).
- **Il Lua sa già** aprire la vista della gemma e l'occhio del mago: `peer_effect`, `wizard_eye_effect`
  (`N:script/script.cpp:837-847`; gli incantesimi Sguardo e Occhio del mago li chiamano,
  `L:magic/circle_03/peer.lua:2`, `L:magic/circle_07/wizard_eye.lua:6`), leggere le comodità con
  `comodita("chiave")` (`mappa/studio/COMODITA.md:60-66`), e usare la tela delle scene anche in partita (le
  funzioni sono registrate nello stato Lua del gioco, `N:script/script.cpp:574`).
- Nessun file di Nuvie nomina `worldmap` (ricerca in `N:`).

**Le risorse grafiche.**

| Risorsa | Che cos'è | Note |
|---|---|---|
| `ul6/WORLDMAP.BMP` | Britannia in **128×128**, un pixel per 8×8 caselle, nella tavolozza del gioco, stesso formato di `PAPER.BMP` (LZW, larghezza e altezza a 16 bit, un byte per pixel: `mappa/strumenti/estrai_grafica.py:104`; il sito la estrae in `web/assets/u6/mondo.png`, `:1213`). Strade rosse, città grigie, paludi viola, deserto giallo; 19 pixel bianchi con l'indice 255 | un pixel = un grado del sestante e della sfera di cristallo (verificato col prototipo: il punto della compagnia cade sul castello). È nel gioco di chi gioca: nessun file da distribuire |
| `ul6/ultima6map.jpg` | la mappa di stoffa del pacchetto, 739×757, scritte in rune, griglia **senza numeri** (`stoffa_angolo.png`); il file è del 2004, della riedizione | non c'è in ogni installazione. ScummVM è compilata con JPEG (`scummvm-it/config.h:37`) |
| `mappa/manuale/scansioni/` | **non** è la mappa di stoffa: sono le 29 pagine del Compendium (`mappa/manuale/BRIEF_MANUALE.md:10-12`) | — |
| le tessere | `mappa/strumenti/genera_tessere.py` per il sito | un'immagine più grande fatta dalle tessere sarebbe grafica di Origin trasformata, da tenere privata (scheda 32, `mappa/studio/meccaniche.md:663-665`) |

`WORLDMAP.BMP` è la scelta naturale: è di Origin, nella tavolozza giusta, entra **senza ridimensionare** nella
finestra della mappa dello stile originale (11×11 caselle da 16 pixel), e la sua griglia coincide con quella del
sestante. In più, sul pixel `(px, py)` la sfera di cristallo guarda esattamente la casella `(px*8, py*8)`: con
`lat = py - 45` e `lon = px - 38` le formule di `:1632` e `:1647` danno `y = py*8` e `x = px*8`.

### 1.3 In ScummVM: dove si apre una «vista»

| Contenitore | Esempio | Pro | Contro |
|---|---|---|---|
| **Effetto sopra la finestra della mappa** | la gemma, `PeerEffect` (`N:core/effect.cpp:1671-1798`) | resta dentro la cornice di U6 e vale in ogni stile (si disegna sulla superficie della finestra della mappa, qualunque sia la sua misura); i byte della carta sono già indici della tavolozza | per un cursore serve l'ingresso dei tasti a sé: la via degli strumenti (`Events::key_redirect`, `N:core/events.cpp:392-396`, che spegne la mappa dei tasti, `:3600-3604`) o quella dell'occhio del mago |
| **Finestra modale di Nuvie** (`GUI_Dialog`) | menu di gioco e visore delle risorse: `gui->AddWidget` e `gui->lock_input` (`N:core/events.cpp:2418-2440`, `2425`, `2440`) | ingresso già isolato, chiusura pulita | copre la scena con una finestra disegnata; più codice di interfaccia |
| **Vista o finestra a pergamena** (`View`, `DraggableView`) | inventario, scheda, finestra di testo (`N:views/view_manager.cpp:407-447`) | — | pensate per il pannello di destra o per lo stile nuovo |
| **Tela del Lua** (`canvas_show`, sprite, `input_poll`) | le sequenze di mezzo gioco (`scummvm-it/devtools/create_ultima/files/ultima6/scripts/common/common.lua:140-222`) | tutto in `ultima.dat`, si cambia senza ricompilare | vedi §1.4: servono comunque righe di C++ per i tasti, e un file in più nella cartella del gioco |

### 1.4 Il prototipo Lua (P-M12)

Per sapere se la variante Lua sta in piedi da sola l'ho provata, solo in scratch:

- `WORLDMAP.BMP` decompressa e riscritta come libreria di forme `WORLDMAP.SHP` con gli strumenti del progetto
  (`tools/u6lzw.py`, `tools/u6shp.py`), l'indice 255 (trasparente nelle forme, bianco nella tavolozza) rimappato
  sul bianco 15. Il Lua non sa leggere i `.bmp` né una forma sciolta: `image_load` passa a `U6Shape::load(path)`,
  che restituisce sempre falso (`N:files/u6_shape.cpp:120-122`), oppure legge una libreria LZW
  (`N:script/script_cutscene.cpp:1197-1237`). Il file andrebbe quindi creato dalla build in `build/ul6`, come
  `MAINMENU.SHP` (`tools/README.md`, «Grafica»).
- In una copia di `ultima.dat`, una funzione nuova in `common.lua` agganciata al codice ALT 777: i codici che il
  C++ non conosce passano al Lua (`N:core/events.cpp:1764-1766`, `common.lua:374-379`), senza trucchi accesi.
- **Risultato.** La carta si apre nella finestra della mappa, nei colori giusti, con il punto rosso della
  compagnia che lampeggia sul castello di Lord British (`prova_carta_lua_zoom_svm.png`). Ma dei tasti premuti al
  Lua arrivano solo le lettere libere e il clic: frecce, Esc e Invio no, e la compagnia resta ferma. Il motivo: in
  partita la mappa dei tasti di ScummVM è accesa e trasforma quei tasti in azioni, che `input_poll` scarta perché
  guarda solo gli eventi `KEYDOWN` e il mouse (`N:script/script_cutscene.cpp:990-1065`, righe 1014 e 1055). Le
  scene spengono la mappa dei tasti dal C++ prima di chiamare il Lua (`N:script/script.cpp:971-976`).

Conclusione: **una carta solo Lua si chiude col mouse ma non si guida con la tastiera**. Con una decina di righe
di C++ (spegnere la mappa dei tasti durante la vista, come fanno le scene e l'occhio del mago) il Lua basterebbe,
ma a quel punto la variante C++ costa uguale ed è più pulita (§1.6).

### 1.5 Le varianti

**A. Il tasto della carta (consigliata).** Un comando nuovo, come il diario: comodità `mappa_mondo`, tasto **W**.
È libero in ScummVM (i tasti assegnati sono in `N:metaengine.cpp:58-183`: senza modificatori a b c d g h i j l m q
r s t u z, più e e x fra i trucchi; W solo con Meta) e nell'originale (i comandi sono A B C D G L M R T U e le cifre,
`mappa/studio/COMODITA.md:401-403`, che ricorda anche O e P del vecchio `u6keys.txt`). Al prompt dei comandi:

- in superficie, `WORLDMAP.BMP` al centro della finestra della mappa (176×176 pixel nello stile originale: margini
  di 24 pixel), con la posizione della compagnia che lampeggia nel pixel `x/8, y/8`;
- le frecce muovono un mirino di un pixel, cioè di **un grado**; la pergamena dei messaggi dice le coordinate come
  il sestante («Lat. 12 N, long. 3 O», stesso formato di `traduzione/scummvm_extra.po:363-364`);
- Esc o Invio chiudono; il tempo di gioco non passa (come la gemma, che è una `PauseEffect`);
- sotto terra la carta non serve: una frase sola («Qui sotto la carta non serve.»). Nella Terra dei Gargoyle il
  sestante funziona, ma il gioco non ha una carta di quel livello: la stessa frase;
- con la comodità spenta, quindi nella modalità purista, W è un tasto sconosciuto («cosa?»), come J.

**B. La sfera di cristallo con la carta.** Con la stessa comodità, in superficie, dopo il tiro che può ferire
(invariato) invece di chiedere i gradi si apre la carta col mirino; Invio sceglie il punto e parte l'occhio del
mago **dallo stesso calcolo** di oggi (il pixel `(px, py)` è la casella `(px*8, py*8)`, §1.1), entro gli stessi
limiti. Evita anche il tranello della «O» del sestante italiano, che la sfera non accetta (vuole N S E W, nell'originale e
in ScummVM: `PROGETTO_F5.md:1093`, P-M4). Sotto terra, o con la comodità spenta, la sfera chiede i gradi come nel
originale. Costa poco sopra A.

**C. La «Carta di Britannia» come oggetto.** Una pergamena (152) con una qualità riservata (oltre 128, voce nuova
di `BOOK.DAT`), data da un PNG. Nell'originale si **legge** (il portolano, P-M3); in ScummVM si legge allo stesso modo e,
con la comodità, USE la apre come in A (Lua: una voce 152 in `usecode_table` e il controllo `obj.quality` in
`has_usecode`, che chiama il C++ di A). Il nome va scelto lontano da «mappa», che nei dialoghi è sempre la mappa del
tesoro a pezzi (`src/converse/A047_Heftimus.u6s:130`, `A076_Whitsaber.u6s:39`, `B039_Arturos.u6s:214`). Chi la dà
è il nodo: Lord British all'udienza è il più naturale, ma allungare `A005` chiede il collaudo di tutti i suoi rami
nell'originale (`PROGETTO_F5.md:1115`); Ephemerides, che vende già sestante, telescopio e sfera
(`mod/converse/A035_Ephemerides.u6s:2-4`), sta a 945,398, lontano dall'inizio. Nessun PNG fa il cartografo.

**D. La mappa di stoffa.** `ultima6map.jpg` in una finestra di ScummVM a piena risoluzione, con la posizione da una
taratura lineare fatta a mano. È la vera mappa del pacchetto, ma non c'è in ogni installazione, la taratura su un
disegno a mano sbaglia di qualche casella, e lo stile è quello di ScummVM, non di U6. Da tenere per dopo.

**Facoltativo sopra A**: un ingrandimento della zona attorno alla compagnia, un pixel per casella, colorato dalle
tessere come fa la gemma ma su un'area più ampia (S-M).

### 1.6 C++ o Lua

| | C++ nella patch | Lua in `ultima.dat` |
|---|---|---|
| Disegno | un effetto come `PeerEffect`: i 128×128 byte copiati nella sovrapposizione della finestra della mappa, un pixel lampeggiante, un mirino | la tela delle scene: uno sprite con la carta, due piccoli (posizione e mirino); provato (P-M12) |
| Immagine | `U6Bmp` legge `worldmap.bmp` dal gioco come `paper.bmp` (`N:gui/widgets/background.cpp:57-59`; `N:files/u6_bmp.cpp:41-63`) | `WORLDMAP.SHP` fatta dalla build in `build/ul6`, oppure una funzione C++ nuova per i `.bmp` |
| Tasti | `key_redirect` come gli strumenti, o come l'occhio del mago | **non arrivano** senza C++ (P-M12): serve una funzione che spenga la mappa dei tasti |
| Stili | la superficie della finestra della mappa, qualunque misura abbia | coordinate degli sprite diverse per ogni stile |
| Sfera di cristallo | ramo nuovo in `use_crystal_ball`, accanto al codice di oggi | USE in Lua per 155 con la comodità accesa; spenta, `has_usecode` risponde no e resta il C++ |
| Tasto W | C++ (azione in `N:metaengine.cpp` e `N:keybinding/keys.cpp`, come J) | C++ comunque |
| Righe, a occhio | 250-300 | 100-150 di Lua, 30-50 di C++, una voce nella build |

**Consiglio il C++**: la gemma, che è il precedente in gioco, sta lì; vale uguale in tutti gli stili; la sfera è già
in C++; il Lua avrebbe comunque bisogno di C++ per i tasti e di un file nuovo nella cartella del gioco.

### 1.7 Sotto il menu Comodità

Sì. È un aiuto che l'originale nel gioco non dà (il giocatore originale aveva la mappa di stoffa sul tavolo), quindi segue
D20a: **accesa di serie, spenta nella modalità purista** (`PROGETTO_F5.md:1073`, `1312-1315`;
`mappa/studio/COMODITA.md:18-20`). Una sola voce, `mappa_mondo` («Carta di Britannia (W):», 23 caratteri, sotto i
28 di `COMODITA.md:145`), per il tasto e per la sfera. Le comodità sono oggi otto (`N:misc/comforts.h:59-66`) e la
finestra ne contiene al massimo undici (`COMODITA.md:143-144`): con questa e con `canto_bardo` si arriva a dieci.
`vivo.json` la porta da solo nel campo `comodita` (`COMODITA.md:78-87`). Un evento `uso` con `cosa: carta` è un
tipo di sigla nuovo, da concordare con il cronista (`COMODITA.md:73-76`; sigle in
`mappa/studio/TELEMETRIA.md:150-170`).

### 1.8 Certo, da provare, costo

- **Certo**: l'originale non usa la carta (dinamica e statica, P-M1, P-M2); nell'originale una voce nuova di `BOOK.DAT` si legge
  e il file si rilegge a ogni lettura (P-M1, P-M3); la griglia della carta è quella del sestante e la carta si
  disegna in gioco (P-M12); il Lua da solo non riceve frecce, Esc e Invio (P-M12).
- **Da provare**: la carta nello stile nuovo (finestra della mappa più grande: centrata, o raddoppiata a 256
  pixel); il mirino sopra i 19 pixel bianchi (scegliere un colore che si veda).
- **Impegno**: A **M**; B **S** sopra A; C **S-M**; D **M**; l'ingrandimento **S-M**. La scheda 32 diceva L (`PROGETTO_F5.md:1132`): con
  `WORLDMAP.BMP` non serve preparare immagini.
- **Rischio**: basso-medio (codice nuovo e isolato, che si spegne con la comodità).

---

## 2. Iolo canta le gesta al bivacco

### 2.1 Il punto del motore

Al bivacco `TimedRest::timed` stampa un messaggio ogni mezzo secondo: prima `bard_play()`, poi il pasto di ogni
membro, poi il sonno (`N:core/timed_event.cpp:788-805`). `bard_play()` scrive «Mealtime!» e cerca nella compagnia
il **primo** attore con la figura del musicista (`OBJ_U6_MUSICIAN`, 386, `N:core/u6_objects.h:359`), lo
trasforma nel musicista che suona (392, `:362`) e stampa «%s plays a tune.» (`N:core/timed_event.cpp:924-934`).
Nel sonno lo ritrasforma e mette di guardia chi ha scelto il giocatore (`:936-953`). Il sonno corre a 80 minuti di
gioco al secondo (`TimedRest(…)` con velocità 80, `:737-738`; «Advance game time by rate each second», `:590-591`):
un bivacco di 8 ore dura circa 6 secondi.

I musicisti che possono stare nella compagnia sono **tre**: Iolo (4), Gwenno (66) e Leodon (113), tutti figura 386
(`mappa/web/dati/personaggi.json`), e tutti e tre hanno un `JOIN` (Gwenno `src/converse/A066_Gwenno.u6s:115`,
Leodon `src/converse/B014_Leodon.u6s:151`; Iolo è già nella compagnia). Kenneth, Van Kellian, Patrick, Johann,
Sionnach e Mandrake sono musicisti ma non si uniscono.

I riferimenti del progetto sono vecchi: `PROGETTO_F5.md:1139` cita `timed_event.cpp:816-821` (oggi `924-934`) e
`traduzione/scummvm.po:1488` (oggi `1506-1509`: «%s suona una melodia.»). Fra i due motori c'è già una piccola
differenza: l'originale dice «Iolo fa musica.».

### 2.2 Da dove prendere «le imprese del giorno»

| Fonte | Che cosa sa | Pro | Contro |
|---|---|---|---|
| Registro degli eventi del motore (`mappa/studio/TELEMETRIA.md` §3) | uccisioni con la specie (`uccisione`, `:113`), letture (`:124`), portali (`:141`), karma (`:123`), bivacchi (`riposo`, `:134`) | è nel motore | solo ScummVM; **niente nomi di luoghi né missioni**: il motore non conosce `luoghi.json` né il catalogo |
| `privato/diario_gioco.txt` (`TELEMETRIA.md` §9) | le ultime 30 righe della cronaca, già a 17 colonne (`:517-518`) | esiste già, il motore lo sa leggere | prosa in seconda persona («Conosci Lord British a Britain.»), già spezzata, senza il tipo della riga: per cantarla andrebbe smontata |
| Flag di dialogo | i passi delle missioni | in tutti e due i motori | il motore non sa quale flag è quale passo |
| **Il cronista** | tutto: luoghi nuovi, PNG conosciuti, passi di missione, traguardi, oggetti chiave, livelli, portali, fasce di karma (`mappa/cronista.py`: `evento()` `2110`; `luogo` `2699`, `incontro` `2740`, `oggetto` `2758`, `quest` `2980`, `traguardo` `2998` e `3032`, `viaggio` `2507-2513`, `livello` `2590-2594`, `karma` `2725`); le uccisioni dal registro in ScummVM, **stimate dall'esperienza nell'originale** | i nomi giusti, il catalogo, gli spoiler già regolati, la memoria della partita, e vale anche per l'originale | il motore dipende dal cronista, come per il diario (J) |

**Proposta**: lo stesso schema del diario. **Il cronista compone la strofa, il motore la canta.**

### 2.3 Il contratto: `privato/canto_bivacco.txt`

Le stesse regole del diario (`TELEMETRIA.md:447-473`): accanto a `diario_gioco.txt`, scrittura atomica, ISO-8859-1,
solo i caratteri ammessi, **al più 17 caratteri per riga** (`:468`), una riga del file = una riga della pergamena.
Il motore trova il file come trova il diario (`journal_path()`, `N:misc/journal.cpp:70`) e lo converte con lo stesso
codice (`journal_lines()`, `:231`).

```
CANTO 12 1873210
Giunti a Trinsic,
la città d'Onore,
l'Avatar sorrise.
```

- Prima riga, che non si stampa: `CANTO <numero> <minuti di gioco dell'impresa più recente cantata>`.
- Il motore canta solo se la strofa non viene «dal futuro» (minuti oltre l'ora di gioco: un salvataggio più vecchio
  caricato) né da più di 24 ore di gioco prima. Altrimenti, o senza file, la riga di sempre.
- Il motore aggiunge all'evento `riposo` un campo facoltativo `canto` con il numero (i campi nuovi facoltativi dei
  tipi esistenti passano così come sono, `COMODITA.md:73-76`). Il cronista, vedendolo, scrive la strofa nella
  Cronaca («Al bivacco Iolo canta: …») e la toglie dal file (o ci mette la prossima): così il motore non ha bisogno
  di ricordare nulla fra una sessione e l'altra. Senza registro (originale) il cronista segna il bivacco dal contatore del
  riposo (`cronista.py:2714-2716`).
- Il nome è quello del musicista che `bard_play()` trova: «Iolo canta:», «Gwenno canta:», «Leodon canta:» (testo
  nuovo del motore `%s canta:\n`, da `scummvm.po`).

### 2.4 Dove nella sequenza del bivacco

Oggi «Iolo suona una melodia.» esce subito dopo «A tavola!» e prima dei pasti, uno ogni mezzo secondo. Con quattro
versi e una compagnia di otto, la strofa uscirebbe dalla pergamena (10 righe) prima di essere letta. Propongo:
«A tavola!» e la riga di sempre (il musicista prende in mano lo strumento), i pasti, poi **la strofa subito prima
del sonno**, in `sleep()` prima di «… fa la guardia», con il musicista ancora nella figura che suona. Resta sullo
schermo per tutto il sonno (circa 6 secondi per 8 ore); poi si rilegge con PagSu. Niente attesa di un tasto: il
bivacco è un evento a tempo e non va fermato. Da provare (§2.7).

### 2.5 Le regole del canto (proposta)

1. **Una strofa per bivacco**, da 2 a 4 versi brevi (settenari, ottonari: stanno nei 17 caratteri).
2. **La finestra**: le imprese dall'ultimo bivacco visto dal cronista, al più le ultime 24 ore di gioco.
3. **Al più due imprese**, scelte per importanza: passo di missione, traguardo, oggetto chiave (runa, pietra
   lunare), primo arrivo in una città o in un santuario, battaglia (molti nemici o un nemico temibile del
   bestiario; nell'originale come stima), PNG importante conosciuto, discesa nei sotterranei, portale lunare. A parità, la
   più recente.
4. **Mai due volte la stessa impresa**; senza imprese nuove, la riga di sempre («suona una melodia»): un secondo
   bivacco nello stesso giorno non ripete il canto.
5. **Niente spoiler**: si canta solo ciò che è già nella Cronaca della partita.
6. **Il tono è quello del bardo**, allegro: la lode, qualche volta lo scherzo. Le morti e le sconfitte si tacciono
   (o si cantano con garbo: da decidere scrivendo i modelli).
7. **I modelli** sono un elenco chiuso scritto a mano in italiano nel cronista (una trentina, 4-6 per tipo), con il
   posto per il nome del luogo, del PNG, della missione, della specie; il cronista va a capo come fa già
   (`a_capo()`, `cronista.py:3146`). Non sono testi di Origin.

Esempi di bozza (righe contate a 17):

```
Iolo canta:            Iolo canta:            Gwenno canta:
Giunti a Trinsic,      Dieci ratti giù        La Runa d'Onore
la città d'Onore,      nelle fogne nere:      ora splende in
l'Avatar sorrise.      che puzza, amici!      mano all'Avatar.
```

**Comodità `canto_bardo`** («Il bardo canta le gesta:», 24 caratteri): cambia una riga di gioco, quindi accesa di
serie e **spenta nella modalità purista** (D20, `PROGETTO_F5.md:1317`; `COMODITA.md:18-20`).

### 2.7 Certo, da provare, costo

- **Certo**: il punto del motore, chi suona, la durata del sonno (codice sopra); la stringa originale fissa.
- **Da provare**: la strofa prima del sonno con compagnie di 4 e di 8; i modelli con i nomi lunghi dei luoghi
  («Santuario della Spiritualità» non entra in 17 caratteri: va a capo, o si usa la forma breve).
- **Impegno**: **M** (cronista S-M: scelta delle imprese, modelli, file, riga nella Cronaca; motore S: lettura,
  stampa, comodità, campo `canto`; collaudo).
- **Rischio**: basso-medio. Un file mancante o vecchio lascia la riga di sempre.

---

## 3. Il gesto della virtù (proposta 31, riprogettata)

### 3.1 Che cosa dice il gioco

- La forma dei prezzi è scartata: la soglia di 80 si raggiunge all'inizio (karma 75 nella partita nuova di Nuvie, 81
  nel salvataggio del pacchetto), la divisione intera deforma lo sconto, e tocca decine di listati
  (`mappa/studio/critica_meccaniche.md:382-394`). Restano un **gesto una tantum** o un effetto **sotto 20**
  (`:396-398`; D20, `PROGETTO_F5.md:1317`).
- **Il gioco ha già i suoi gesti.** Il guaritore cura gratis chi non può pagare se il karma è almeno 40, e lo
  respinge sotto 40 (`src/converse/A081_Tobatha.u6s:189-201`; lo stesso schema in Tiberius, Tara, Sasha, Stephanie,
  `critica_meccaniche.md:87`). Ybarra, l'affamato di Shame, dà **+1 di karma per ogni pasto** condiviso, e si
  prende tutta la scorta di quel cibo (`src/converse/B086_Ybarra.u6s:90-117`, `ADDKARMA` a `:112`).
- **L'unico mendicante del gioco** è Heftimus, a Jhelom («a beggar», `src/converse/A047_Heftimus.u6s:3`): a ogni
  incontro chiede un dobloncino (`:6-9`), prende dall'Avatar la somma che si vuole e la mette nel proprio zaino
  (`:16-27`), ma **non dà karma**. Finn fa il mendicante per finta (`src/converse/B064_Finn.u6s:21`); Van Kellian
  ricorda un mendicante che gli insegnò il mantra dell'orgoglio (`src/converse/A046_Van_Kellian.u6s:61-65`).
- In Ultima IV dare ai mendicanti era la via della Compassione: è un gesto della serie, non un'invenzione.
- La regola di bilanciamento scelta dall'utente per l'uovo di Shubin è **una volta sola**
  (`traduzione/bug_originali.md:180`; `PROGETTO_F5.md:1162`; `tools/README.md`, «Correzioni (F3)», ultima voce).
- Le forme qui sotto leggono solo il karma (variabile 20, `N:core/converse.h:63`) e usano `ADDKARMA`, che valgono. Ma **come** si scende sotto 20 può cambiare fra i motori: furti, guardie, specchi e compagni caduti
  sono regole di Nuvie (`critica_meccaniche.md:413-425`), e la prova nell'originale del karma alla caduta di un compagno
  (P4) non è ancora fatta (`PROGETTO_F5.md:430`).

### 3.2 Tre forme

**A. L'obolo (gesto dell'Avatar, una volta).** La prima volta che si danno a Heftimus **almeno 10 monete**, dopo
il «Thank ye kindly» (`A047:27`): una battuta nuova («He bites a coin and looks at you a long while…») e **+2 di
karma**; si accende il bit 1 di Heftimus. Come gesto di ritorno, la notizia del suo pezzo di mappa (che oggi costa
20 o 10 monete, `A047:61-63`, `94-130`) gliela dà gratis, saltando a `L005` (`:123-130`). Le volte dopo, l'obolo
resta un gesto senza karma, come nell'originale.

- **Bit**: Heftimus usa solo lo 0 (nome, `A047:35`); nessun listato di `src/` o `mod/` scrive o legge i suoi bit
  (tutti i `SETF`, `CLEARF` e `FLAG` cercati, a parte il menu dei trucchi di Iolo che scrive qualunque bit,
  `src/converse/A004_Iolo.u6s:200-203`); catalogo solo lo 0 (`mappa/web/dati/catalogo.json:2865`),
  `traguardi_nuovi.json` nessuno, `album.json` `bit: [0]`; il Lua di U6 scrive solo il bit 7 di Quenton
  (`L:magic/circle_05/seance.lua:7`). **Il bit 1 è libero.** Accendendolo, va rilanciato
  `mappa/strumenti/genera_album.py` (`tools/README.md:182-184`).
- **Regole §6.1** (`PROGETTO_F5.md:1061-1079`): nessuna parola chiave nuova; l'oro lo paga l'Avatar, come già fa
  il listato (`A047:25`); nessun oggetto preso.
- **Sul sito**: l'indizio del pezzo di Heftimus (`mappa/web/dati/indizi.json:2013-2014`) e il listino delle
  botteghe diranno «o gratis, la prima volta che gli fate l'elemosina»; un traguardo facoltativo («Un cuore
  grande», flag 47 bit 1).
- **Pro**: della serie; un solo listato; una volta sola, come Shubin; uguale in ScummVM. **Contro**:
  effetto piccolo e lontano (Jhelom); la soglia di 10 è una scelta; cambia un comportamento di Origin (l'obolo
  senza karma).
- **Impegno S**, rischio basso.

**B. La carità della bottega (gesto del mondo, una volta).** Sullo schema dei guaritori: Cullen, il fornaio di
Britain, città della Compassione, a chi vuole del pane ma non ha di che pagarlo e ha karma almeno 40 regala **una
volta** una pagnotta («Prendete, e tornate quando avrete di che pagare»); sotto 40 lo manda via come Tobatha. Il
punto è il ramo «But thou canst not afford any $1!» del listato corretto (`mod/converse/A025_Cullen.u6s:196`);
il pane va a chi compra (variabile 3), come il resto della bottega.

- **Bit**: Cullen usa solo lo 0 (`src/converse/A025_Cullen.u6s:7-11`, `mod/converse/A025_Cullen.u6s:20-24`);
  catalogo solo lo 0 (`catalogo.json:2731`), `traguardi_nuovi.json` nessuno. La bozza delle reazioni di
  stanotte prende il bit 1 di Cullen per Sherry (R11, `mappa/studio/_lavoro/f6/reazioni.md:377`) e lascia il
  **bit 2** alla carità (`reazioni.md:692`): qui si usa il 2.
- **Pro**: è la regola dei guaritori portata in bottega, il legame virtù-botteghe che la 31 cercava. **Contro**: si
  vede di rado (chi resta senza una moneta?); tocca un listato già corretto nella F5.7.
- **Impegno S**, rischio basso.

**C. Sotto 20 (effetto, non gesto).** Sotto 20 il karma si scende solo rubando, aggredendo, rompendo specchi.
Lo si fa vedere con **frasi** di pochi PNG, senza bloccare merci o cure che servono alla missione. È il ramo
«karma basso» della proposta 17 (`PROGETTO_F5.md:1115`): va nell'**elenco chiuso** delle reazioni, non in un
lavoro a parte.

- **Pro**: nessun rischio per l'economia. **Contro**: lo vede quasi nessuno; nell'originale ci si arriva per strade forse
  diverse (sopra).

**Scartata qui**: il dono di Whitsaber o di Ariana dopo la 22, che la critica proponeva
(`critica_meccaniche.md:396-397`): con le rune restituite che danno karma alla prima consegna
(`mappa/studio/_lavoro/f6/missioni.md:353-357`, bozza di ieri) sarebbe un doppione.

**Raccomandazione**: A, con C dentro la 17. B si può aggiungere ad A senza conflitti.

---

## 4. L'arretrato tecnico della F5

### 4.1 Strumenti: i tasti

**Fatti.**

| Tasto durante il suono | originale (P-M5) | ScummVM (P-M7) |
|---|---|---|
| cifra | suona | suona |
| lettera (`l`, `a`) | smette di suonare, il tasto non fa altro | ignorata: si resta a suonare |
| freccia | smette, la compagnia non si muove | ignorata |
| Invio | (non provato: una lettera e una freccia bastano a dire la regola) | smette **e** passa al gioco: «cosa?» |
| Esc | (idem) | smette, prompt, nessun menu |

La tabella del Manuale dice il vero per l'originale e per le lettere in ScummVM
(`mappa/manuale/motori.json:124-125`), ma non dice di Invio.

**Causa.** Gli strumenti usano il modo «tasti al chiamante» (`Events::key_redirect`, `N:core/events.cpp:392-396`;
la mappa dei tasti si spegne, `:3600-3604`). Per ogni tasto `handleSDL_KEYDOWN` prende il tipo dell'azione dalla
tabella di Nuvie (`:216-245`; le cifre 1-9 passano senza tabella se si viene da USE, `:222-223`).
`play_instrument` suona le cifre e chiude solo con `DO_ACTION_KEY` (Invio) e `CANCEL_ACTION_KEY` (Esc, Spazio)
(`N:usecode/u6_usecode.cpp:1669-1687`, riga `1680`); le lettere e le frecce hanno altri tipi
(`N:keybinding/keys.cpp:76-125`, per esempio `ATTACK` a `90`), quindi si resta a suonare. Quando il richiamo
finisce, il tasto **passa anche al gioco** (`keybinder->HandleEvent`, `N:core/events.cpp:238-241`): ecco il
«cosa?» di Invio. L'originale invece lo consuma.

**Correzione.** In `play_instrument`: le cifre suonano; ogni altro tasto chiude il modo, stampa il prompt e
restituisce «gestito», così `handleSDL_KEYDOWN` non lo passa al gioco. Esc e Spazio oggi non arrivano al richiamo
(`events.cpp:236`) e chiudono già bene: si lasciano come sono. `motori.json:124-125` va riscritto dopo.

**Impegno S**, rischio basso: l'altro utente di `key_redirect` è la scelta dell'incantesimo (`events.cpp:3447`),
che non passa da `play_instrument`. **Raccomandazione**: come l'originale, senza comodità: per le regole l'originale è il
riferimento, come per i portali lunari (D21a).

### 4.2 Finestra di testo: i tasti

**Fatti (P-M8, stile originale con `use_text_gumps`, diario di prova di 46 righe; posizione letta da `vivo.json`,
che si aggiornava).**

| Tasto, con la finestra aperta | Che cosa fa oggi |
|---|---|
| Frecce | **niente**: la finestra non scorre e la compagnia non si muove (307,352 prima e dopo; a finestra chiusa la freccia giù la porta a 307,353) |
| PagSu, PagGiù | scorrono la pergamena dei messaggi dietro, non la finestra (chiusa la finestra, la pergamena è risalita a «Partita caricata») |
| Inizio, Fine | aprono l'inventario del primo o dell'ultimo membro |
| Invio | «cosa?» nella pergamena dei messaggi |
| Rotella | scorre di una riga per scatto, se il puntatore è sopra la finestra (la nota «la rotella non fa nulla», `mappa/studio/COMODITA.md:457`, vale col puntatore altrove) |
| Clic sulle frecce | scorre di una riga |
| Esc, clic fuori | chiudono la finestra |

**Causa.** La finestra sa scorrere con quei tasti (`ScrollWidgetGump::KeyDown`, `N:views/scroll_widget_gump.cpp:152-185`:
`MSGSCROLL_DOWN_KEY`, `SOUTH_KEY`, `HOME_KEY`, `END_KEY`…), ma non li riceve: la mappa dei tasti di ScummVM li
trasforma in azioni del gioco prima che arrivino all'interfaccia di Nuvie, che passa ai widget solo i tasti grezzi
(`N:gui/gui.cpp:247-290`); le azioni vanno a `KeyBinder::handleScummVMBoundEvent` (`N:core/events.cpp:290-292`).

**Correzione.** Mentre la finestra è aperta, **bloccare l'ingresso su di lei**, come fanno il menu di gioco e il
visore delle risorse (`gui->lock_input`, `N:core/events.cpp:2425`, `2440`). `GUI::lock_input` spegne la mappa dei
tasti (`N:gui/gui.cpp:393-401`) e la riaccende quando la finestra bloccata è cancellata (`:128-134`); chiudere la
finestra la cancella (`ViewManager::close_gump`, `N:views/view_manager.cpp:435-447`). Il posto è
`ViewManager::open_scroll_gump` (`:407-415`). Bloccata, tutti gli eventi vanno a lei (`gui.cpp:275-279`): un clic
fuori la chiude come oggi (`ScrollViewGump::MouseDown`, `N:views/scroll_view_gump.cpp:103-108`), e un tasto che
non scorre la chiude (`ScrollViewGump::KeyDown`, `:110-116`). In più: Invio = pagina giù, come nei libri dello
stile originale (un `case` in più in `scroll_widget_gump.cpp:158-179`).

**Impegno S**, rischio basso. **Valore basso**: lo stile di serie e `gioca.sh` non usano la finestra di testo
(`COMODITA.md:460-461`). Vale per libri, cartelli e diario insieme.

### 4.3 Aiuto dei tasti: «Giù»

**Fatti.** P-M9: «Gi▯ - Cammina verso sud»; nel registro di ScummVM «Could not find classicmacfonts.dat. Falling
back to built-in fonts». Il nome del tasto non è nostro: è la traduzione di ScummVM (`scummvm-it/po/it_IT.po:1044-1045`,
«Down» → «Giù»; il tasto è `{"DOWN", KEYCODE_DOWN, "Down"}`, `scummvm-it/backends/keymapper/hardware-input.cpp:138`).
Le descrizioni dei comandi tradotte da noi non hanno accentate: 100 delle 114 descrizioni di `N:metaengine.cpp`
sono in `traduzione/scummvm_extra.po` (contesto `gui`) e nessuna ha una lettera fuori dall'ASCII. Nella stessa
finestra si vede anche altro: «Home - Tasto Inizio» e «End - Tasto Fine» (ScummVM non traduce Home ed End), e per
camminare a volte la freccia e a volte il tastierino («Sinistra - Cammina verso ovest», ma «KP6 - Cammina verso
est»), perché si mostra solo il primo tasto di ogni comando.

**Causa.** L'aiuto è un `RichTextWidget` (`N:keybinding/key_help_dialog.cpp:35`), che non usa i caratteri del tema
ma un carattere Mac, «New York» (`scummvm-it/gui/widgets/richtext.cpp:200-201`). Il gestore dei caratteri Mac cerca
`classicmacfonts.dat`, non lo trova e ripiega sui caratteri incorporati
(`scummvm-it/graphics/macgui/macfontmanager.cpp:216-224`); il carattere incorporato non ha la ù.

**Correzioni possibili.**

- (a) **Nella nostra `buildKeyHelp`** (`N:keybinding/keys.cpp:481-520`), che già sostituisce le descrizioni con le
  nostre (`:507-513`): i nomi dei tasti passano da una piccola tabella nostra (Giù → «Giu'», come la È del
  glossario; Home → «Inizio», End → «Fine», PagSu, PagGiù), e si elencano **tutti** i tasti di ogni comando (oggi
  solo `inputs[0]`, `:503-506`): «Giu', KP2 - Cammina verso sud». **S**, rischio basso.
- (b) Far usare al `RichTextWidget` i caratteri TrueType che `dati/fonts.dat` ha già (il ramo `#else` di
  `richtext.cpp:202-205`). Corregge alla radice, ma tocca l'interfaccia di ScummVM per tutte le finestre di quel
  tipo, e quei caratteri hanno un difetto noto (commento a `richtext.cpp:161-163`). **M**, rischio medio.
- (c) Aggiungere `classicmacfonts.dat`: caratteri Mac di Apple, licenza dubbia. Sconsigliato.

**Raccomandazione**: (a).

### 4.4 Il «Salvataggio Originale»: quanto costa ripararlo

**Fatti.** P-M10: lo slot 1 «Salvataggio Originale» svuota il mondo e lascia Avatar e ora di prima; P-M11:
`--save-slot=1` all'avvio va in errore di segmentazione, subito dopo «Failed opening 'savegame/objblkaa'». Lo slot
c'è sempre (`N:metaengine.cpp:31-46`, `ORIGINAL_SAVE_SLOT = 1`, `N:metaengine.h:32`) e, se ScummVM non ha un suo
file per lo slot 1, chiama `load_original`

**Causa (certa: codice e registro).**

1. `load_original` chiede i file come `"savegame/objblkaa"` e `"savegame/objlist"` (`N:save/save_game.cpp:61-62`,
   `169`, `188`, `202`) a `config_get_path`, che li attacca alla cartella del gioco con `appendComponent`
   (`N:misc/u6_misc.cpp:76-91`, riga `88`). `appendComponent` fa di tutta la stringa **una sola componente** sia su
   un percorso vuoto (`scummvm-it/common/path.cpp:530-531`) sia su uno pieno, dove la barra viene protetta
   (`:545-555`): un file che si chiamerebbe letteralmente «savegame/objblkaa». In ScummVM la cartella è vuota
   (la chiave `gamedir` si legge solo lì, `N:misc/u6_misc.cpp:82-86`, e nessuno la imposta), ma con una cartella
   piena il risultato sarebbe lo stesso. `NuvieIOFileRead::open` vede una componente sola
   (`N:files/nuvie_io_file.cpp:44-58`), prova la ricerca di ScummVM (`:61`) e fallisce (`:63-64`): è il messaggio
   del registro. Non è un problema di maiuscole: la ricerca di ScummVM le ignora
   (`scummvm-it/common/fs.h:353`) e la cartella del gioco è indicizzata fino a 4 livelli
   (`scummvm-it/engines/engine.cpp:226-227`): un percorso spezzato bene troverebbe `SAVEGAME/OBJBLKAA`.
2. Prima di aprire i file `load_original` ha già svuotato il mondo (`init(obj_manager)`,
   `N:save/save_game.cpp:156`), mentre il caricamento normale controlla prima (`:335`, «needs to come after
   checking for failure»); il ciclo dei sotterranei non controlla nemmeno l'apertura (`:188-189`).
3. `loadGameState` **ignora** il valore di ritorno e dice «caricato» (`N:nuvie.cpp:302-303`). All'avvio, senza una
   partita in memoria, il gioco parte senza mondo e cade (P-M11).

**Come l'originale usa `SAVEGAME`** (P-M1, P-M6), che serve sapere per leggerlo da fuori:

- durante il gioco i blocchi modificati che escono dalla memoria vanno in `SAVEGAME/OBJBLKxx.TMP`, e l'originale cerca
  prima il `.TMP` quando ricarica un blocco; i file veri non cambiano;
- al salvataggio scrive i blocchi attivi nei `.TMP`, poi per ognuno cancella il blocco vero e rinomina il `.TMP`, e
  riscrive `OBJLIST` per ultimo;
- uscendo senza salvare cancella tutti i `.TMP`.

`load_original` legge solo i file veri: è giusto così.

**Che cosa serve.**

| Pezzo | Che cosa | Impegno |
|---|---|---|
| Percorso | costruire `savegame/objblkxx` e `savegame/objlist` come percorsi di due componenti (`Common::Path` con la barra come separatore) e lasciare a ScummVM la ricerca senza maiuscole. Solo questi due nomi di Nuvie hanno una barra: la modifica resta in `save_game.cpp` | S |
| Errore | controllare tutti i file **prima** di `init()`, e far restituire a `loadGameState` un errore; niente mondo svuotato, niente crollo all'avvio | S |

**Totale**: **S** per farlo caricare davvero, **M** con la verifica completa. Rischio basso-medio (si tocca solo il
caricamento dell'originale). (da ScummVM all'originale) Nuvie non la offre, e non è uno specchio
semplice: Nuvie salva inventari e uova a parte (`N:save/save_game.cpp`, `save_inventories` e `save_eggs` prima dei
blocchi), mentre l'originale tiene l'inventario di un attore nel blocco della sua casella
(`traduzione/bug_originali.md:190-192`). **L**, e solo se la F7 lo chiede.

Conviene farlo
nella F6, perché costa poco e toglie un limite scritto oggi in `mappa/LEGGIMI.md:162-164`.

### 4.5 Riferimenti da aggiornare

| Dove | Che cosa |
|---|---|
| `mappa/studio/PROGETTO_F5.md:1139` | `timed_event.cpp:924-934` (non `816-821`); `traduzione/scummvm.po:1506-1509` (non `1488`) |
| `mappa/studio/PROGETTO_F5.md:1132`, `critica_meccaniche.md:102` | `L:usecode.lua:64-67` e `69-75` (non `63-66`, `68-74`) |
| `mappa/studio/meccaniche.md:665-667` | la voce nuova di `BOOK.DAT` nell'originale è **verificata** |
| `mappa/studio/meccaniche.md:695` | l'originale rilegge `BOOK.DAT` a ogni lettura: l'idea resta scartata, ma per un altro motivo (DM10) |
| `mappa/studio/COMODITA.md:457-458` | la rotella scorre se il puntatore è sopra la finestra; le frecce non fanno nulla |
| `mappa/studio/TELEMETRIA.md:533` | come sopra: «si scorre col mouse» anche con la rotella |
| `mappa/manuale/motori.json:124-125` | in ScummVM Invio chiude e passa al gioco; dopo la correzione, «come nell'originale» |
| `mappa/LEGGIMI.md:162-164` | dopo la riparazione dello slot, la campagna passa dall'originale a ScummVM |

---

## 5. Le decisioni per l'utente

La prima opzione di ogni domanda è quella che consiglio. Le sigle DM («decisioni del motore») non si sovrappongono
a quelle delle altre bozze della F6.

**DM1. La mappa del mondo in ScummVM: da dove si apre.**

- (a) Un tasto nuovo, **W** («Carta di Britannia»), e la sfera di cristallo che, con la stessa comodità, fa
  scegliere il punto sulla carta invece di chiedere i gradi. Comodità `mappa_mondo`, spenta nella purista. In C++.
  **Consigliata** (M).
- (b) Solo la sfera di cristallo (S-M).
- (c) Solo un oggetto, la «Carta di Britannia», data da un PNG: in ScummVM si apre, nell'originale si legge come portolano
  (S-M, più il dialogo).

**DM2. L'immagine della carta.**

- (a) `WORLDMAP.BMP` di Origin, 128×128, un pixel per grado del sestante, nella finestra della mappa, con la
  posizione della compagnia. **Consigliata** (provata nel gioco col prototipo).
- (b) Come (a), più un ingrandimento della zona fatto dalle tessere (+S-M).
- (c) La mappa di stoffa del pacchetto (`ultima6map.jpg`) in una finestra di ScummVM (M; non c'è in ogni
  installazione).

**DM4. Iolo che canta le gesta.**

- (a) Il cronista compone la strofa, il motore la canta al primo musicista della compagnia (Iolo, Gwenno o Leodon)
  dopo il pasto; comodità `canto_bardo`, spenta nella purista; la strofa va anche nella Cronaca, quindi nel Diario
  delle partite originale. **Consigliata** (M).
- (b) Il motore compone da sé, con quello che sa: battaglie, portali, karma; niente luoghi né missioni (M, solo
  ScummVM).
- (c) No: resta «suona una melodia».

**DM5. Le regole del canto** (se DM4 a o b).

- (a) Una strofa per bivacco, da 2 a 4 versi, al più due imprese dall'ultimo bivacco in ordine di importanza, mai
  ripetute; senza imprese nuove la riga di sempre. **Consigliata**.
- (b) Una strofa per giorno di gioco, con ritornelli fissi quando non c'è niente di nuovo.
- (c) Una strofa per ogni impresa.

**DM6. Il gesto della virtù.**

- (a) L'obolo: la prima volta che si danno a Heftimus almeno 10 monete, +2 di karma e la notizia del pezzo di mappa
  in regalo; il «sotto 20» come frasi nell'elenco chiuso della 17. **Consigliata** (S).
- (b) Come (a), più la carità della bottega: Cullen regala una volta una pagnotta a chi non ha di che pagare e ha
  karma almeno 40, come i guaritori (+S; bit 2 di Cullen).
- (c) Nessun gesto: la 31 si chiude.

**DM7. Strumenti: i tasti.**

- (a) Come l'originale: ogni tasto che non è una cifra smette di suonare e non fa altro. **Consigliata** (S).
- (b) Come oggi (lettere e frecce non contano, Invio passa al gioco), con la differenza scritta in «Differenze fra i
  motori».
- (c) Una comodità.

**DM8. Finestra di testo e aiuto dei tasti.**

- (a) Correggere tutti e due nella F6: ingresso bloccato sulla finestra di testo (frecce, pagine, Inizio, Fine e
  Invio la fanno scorrere); nell'aiuto «Giu'», «Inizio», «Fine» e tutti i tasti di ogni comando.
  **Consigliata** (S + S).
- (b) Solo l'aiuto dei tasti: la finestra di testo non è lo stile di serie (S).
- (c) Lasciarli come sono, scritti in `bug_originali.md` e in «Differenze fra i motori».

**DM9. Il «Salvataggio Originale».**

- (a) **Consigliata**
  (S + M di verifica).
- (b) Solo percorso ed errore nella F6 (S); la verifica completa nella F7.
- (c) Tutto nella F7.

**DM10. Testi che il cronista aggiorna dentro `BOOK.DAT` per l'originale** (un «canzoniere di Iolo», o un diario da
leggere su una pergamena: l'originale rilegge il file a ogni lettura).

- (a) No: ponte e cronista non scrivono mai nella cartella del gioco, e la build riscrive `BOOK.DAT`; nell'originale la
  strofa e il diario restano sul sito. **Consigliata**.
- (b) Una prova in scratch nella F6, senza farne una funzione (S), per decidere nella F7.
- (c)

---

## 6. Aperti e note collaterali

- **originale, «Salvare?» e «Esci all'originale?»**: nella build italiana la S non vale,
  serve la Y (P-M6). Non è scritto da nessuna parte: va in `traduzione/bug_originali.md` e nel Manuale.
- **P4** (karma −5 alla caduta di un compagno, nell'originale) è ancora da fare (`PROGETTO_F5.md:430`): serve a sapere come
  si scende sotto 20 nell'originale (DM6, forma C).
- **Bit**: Heftimus 1 (obolo), Cullen 2 (carità), d'accordo con la bozza delle reazioni di stanotte
  (`reazioni.md:692`); da ricontrollare su `missioni.md`, che alle 04:34 era ancora quella di ieri.
- **Sito, se DM6 a**: indizio del pezzo di Heftimus (`indizi.json:2013-2014`) e listino delle botteghe.
- **Da provare** prima di chiudere la DM1: la carta nello stile nuovo; il colore del mirino.
- **Da provare** prima di chiudere la DM4: la strofa prima del sonno con compagnie di 4 e di 8, e i nomi lunghi.
- Il salvataggio del pacchetto (`ul6/SAVEGAME/OBJLIST`, 7539 byte) è più lungo di quelli che scrive l'originale (7283):
  innocuo, da sapere per chi confronta salvataggi.

---

## 7. Fonti lette

- **Studi**: `mappa/studio/meccaniche.md` (§1, schede 31 e 32, §6), `mappa/studio/critica_meccaniche.md` (§0-§4),
  `mappa/studio/PROGETTO_F5.md` (§2.9, §6.1-§8), `mappa/studio/COMODITA.md` (intero), `mappa/studio/TELEMETRIA.md`
  (§2-§3, §9), `mappa/manuale/motori.json` (intero), `mappa/manuale/BRIEF_MANUALE.md`, `traduzione/bug_originali.md`
  (§ «Bug del motore» e seguenti, nella versione di stanotte, con la riga di Shubin della F6),
  `mappa/LEGGIMI.md` («Limiti noti»), `mappa/ricerca/revisione.md` («Dubbi aperti»), `tools/README.md` (intero);
  le bozze di ieri in `mappa/studio/_lavoro/f6/` (`reazioni.md`, `fili.md`, `botteghe.md`, `missioni.md`: solo le
  parti su Heftimus, Cullen, gesto e bit) e `mappa/studio/PROGETTO_F6.md` di ieri (parti sul motore).
- **Motore**: `N:usecode/u6_usecode.cpp` (uso degli oggetti, sfera di cristallo, strumenti, sestante, `look_sign`,
  gemma), `N:core/effect.{h,cpp}` (pausa, gemma, occhio del mago), `N:core/timed_event.cpp` (bivacco e avanzamento
  del tempo), `N:core/events.cpp` (tasti al chiamante, modi, menu, codici ALT), `N:keybinding/{keys,key_actions,key_help_dialog}.cpp`,
  `N:metaengine.{h,cpp}`, `N:gui/gui.cpp`, `N:views/{scroll_widget_gump,scroll_view_gump,view_manager}.cpp`,
  `N:nuvie.cpp`, `N:save/save_game.cpp`, `N:save/obj_list.h`, `N:core/player.cpp`, `N:misc/u6_misc.cpp`,
  `N:files/{nuvie_io_file,u6_bmp,u6_shape}.cpp`, `N:core/book.cpp`, `N:script/script.cpp` (funzioni Lua, scene,
  `has_usecode`), `N:script/script_cutscene.cpp` (immagini, `input_poll`), `N:conf/configuration.cpp`,
  `N:misc/{comforts.h,journal.cpp}`, `N:gui/widgets/background.cpp`, `N:core/u6_objects.h`; ScummVM:
  `common/path.cpp`, `common/fs.{h,cpp}`, `engines/engine.cpp`, `gui/widgets/richtext.cpp`,
  `graphics/macgui/macfontmanager.cpp`, `backends/keymapper/hardware-input.cpp`, `po/it_IT.po`, `config.h`; Lua:
  `L:usecode.lua`, `L:magic.lua` (Sguardo e Occhio del mago), `L:magic/circle_03/peer.lua`,
  `L:magic/circle_05/seance.lua`, `L:magic/circle_07/wizard_eye.lua`, `common/common.lua`.
- **Dialoghi**: `A004_Iolo` (menu dei trucchi), `A025_Cullen` (`src/` e `mod/`), `A035_Ephemerides` (`mod/`),
  `A046_Van_Kellian`, `A047_Heftimus` (intero), `A066_Gwenno`, `A081_Tobatha`, `B014_Leodon`, `B064_Finn`,
  `B086_Ybarra`, `A076_Whitsaber`, `B039_Arturos`; i bit di 25 e 47 cercati in tutti i listati di `src/` e `mod/`, in
  `catalogo.json`, `traguardi_nuovi.json`, `album.json` e nel Lua.
- **Dati e file del gioco**: (stringhe; immagine decompressa in scratch), `ul6/WORLDMAP.BMP`,
  `ul6/U6PAL`, `ul6/ultima6map.jpg`, `ul6/SAVEGAME/OBJLIST`, `mappa/web/dati/{personaggi,luoghi,catalogo,indizi,album,traguardi_nuovi}.json`,
  `traduzione/{eseguibili,scummvm,scummvm_extra}.po`, `mappa/cronista.py` (intestazione, `--una-volta`), `mappa/salvataggi.py` (`riassunto`),
  `mappa/strumenti/estrai_grafica.py`, `tools/u6it.py`
