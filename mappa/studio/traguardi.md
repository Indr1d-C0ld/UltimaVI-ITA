# Nuovi traguardi per Britannia: studio

Proposta di **nuovi traguardi** per la pagina Traguardi del sito (oggi 147: 116 in
`mappa/web/dati/catalogo.json` e 31 `g_*` in `mappa/web/dati/traguardi_generali.json`).
Nessuno dei traguardi qui sotto duplica un id, un titolo o una condizione di quelli esistenti.
Il riepilogo dei numeri è al §13.

Ogni voce riporta id, titolo, descrizione, categoria, se è segreto, la condizione e la fonte che
dimostra due cose: che il fatto è verificabile e che il traguardo non scatta al primo secondo di una
partita nuova. Quando serve una telemetria che oggi non
esiste, la condizione è marcata **NUOVO** e il §2 dice quali dati richiede e dove si prendono.

Le frasi seguono le regole del catalogo (`mappa/ricerca/revisione.md`, «Testi»): descrizioni
all'imperativo in seconda persona, nessun aggettivo o participio che fissi il genere dell'Avatar,
termini del glossario (`traduzione/glossario.md`).

---

## 0. Fatti verificati su cui poggia lo studio

**Stato di una partita nuova** (letto da `ul6/SAVEGAME/OBJLIST` e dai blocchi `ul6/SAVEGAME/OBJBLK*`
con il lettore dei salvataggi del progetto):

- i 256 byte dei flag di dialogo (OBJLIST 0x17f1) sono **tutti a zero**: nessuna condizione `flag` è
  vera all'inizio;
- karma 81 (0x1bf9), quest 0 (0x1bf1), lingua gargoyle 0 (0x1c5f), i 16 timer a zero (0x1c03), alcol 0
  (0x1c17), data 4/7/161 ore 8:00;
- compagnia 1-4 (Avatar, Dupre, Shamino, Iolo), tutti al livello 3 con circa 370 punti di esperienza.
  Tra i futuri compagni Sherry parte dal livello 1 (OBJLIST 0xff1+9);
- inventario iniziale: spade (43), main gauche (35), fionda (33), balestra (42) e dardi (56), coltello
  (114), cotta di maglia (21), armatura a piastre (22), armatura di cuoio (18), camaglio (2), elmo di
  ferro (3), elmo di cuoio (1), scudo a mandorla (12), stivali di cuoio (27) e da palude (28), Sfera delle
  Lune (87), amuleto ankh (74), Libro delle Profezie (60), liuto (158), borse (188), torcia (90), fiasche
  d'olio (83), monete (88: 65+30+15 = 110), pepite (89: 12), carne (129), pagnotte (128), torta (131),
  uva (95), vasetto di miele (184), vino (115), birra (117), idromele (116), calice (118), boccali (120).
  **Nessun incantesimo, libro di magia, reagente, gemma, anello o libro da biblioteca.**

Ne segue che ogni condizione sugli oggetti qui sotto evita gli oggetti di quell'elenco. Dove un elenco
li comprende (armi, armature, cibi), la soglia sta sopra quanti se ne hanno all'inizio.

**I flag di dialogo sono quasi esauriti.** Tutti i `SETF` dei 200 listati (`src/converse`, con
`mod/converse` al posto dell'originale dove esiste) accendono 291 coppie PNG/bit. Il catalogo ne usa 188. *Nota dell'8/10/2026: dopo la F6.1, con i bit di Matt e delle rune, le coppie sui byte fissi sono 300 (`mappa/strumenti/genera_album.py`, `bit_accesi`).*
Le coppie non usate con bit diverso da 0 sono solo 11:
(54,1) (60,1) (62,2) (97,2) (110,3) (110,4) (116,1) (116,2) (116,7) (138,6) (170,2). Tre sono utili e
diventano traguardi (§7): 60/1, 116/1 e 116/2. Le altre sono stati tecnici (Jaana e Katrina accolte, chi
muove per primo a Nim, Homer che vede gli otto pezzi) oppure ambigue (Ben accende l'1 anche al primo
incontro nel bosco, `A054_Ben.u6s:27-28`). Restano invece molti **bit 0** («già conosciuto») non usati,
e con quelli nascono i traguardi di incontro del §5.

**Sotterranei.** Per sapere quanti livelli ha ogni dungeon ho decodificato i livelli 1-5 da
`ul6/MAP` e `ul6/CHUNKS` con lo stesso schema di `Map::loadMap` (`scummvm-it/engines/ultima/nuvie/core/map.cpp:361-405`
e `601-629`). La passabilità viene dal bit 0x2 e l'acqua dal bit 0x1 di `ul6/TILEFLAG`
(`nuvie/core/tile_manager.cpp:405-416`). Poi ho fatto un riempimento a partire da ogni ingresso, passando per
scale (`use_ladder`, `nuvie/usecode/u6_usecode.cpp:479-507`), grotte e buche (`enter_dungeon`, 2512-2560).
Gli oggetti con tessera non passabile valgono come muri, tranne porte, porte segrete, passaggi e campi.
La tabella del §3.1 riporta i risultati. Controlli di coerenza: le uova di drago (417, a 41-46,41-46,4)
cadono nella rete di Destard; la tomba di Hawkins (179,201,1) **non** è raggiungibile da nessun ingresso,
ed è giusto, perché ci si arriva solo scavando nel punto 707,835 (`u6_usecode.cpp:1292`); il Santuario
della Spiritualità (23,23,1) si raggiunge solo con la Sfera. Il covo di Phoenix (116,66,3) invece non
risulta raggiungibile. È probabile un passaggio segreto che l'analisi non modella: il fatto va controllato
in gioco.

**Il mondo non si fa il giro.** Il motore avvolge le coordinate (`nuvie/actors/actor.cpp:479-480`), ma sulla
mappa di superficie l'acqua va solo da x 4 a 1012 e da y 3 a 1020. Le colonne e le righe di bordo sono tessere
252-254 con il bit 0x2 (impassabili). Il «giro del mondo» quindi non si può fare, e al suo posto il §3.3
propone «Il bordo del mondo».

---

## 1. Legenda

### 1.1 Condizioni (forma breve → JSON del catalogo)

Tipi esistenti (`mappa/cronista.py:165-214`, funzione `vero()`):

| Forma breve | JSON |
|---|---|
| `flag N/b` | `{"tipo":"flag","npc":N,"bit":b}`; dentro una lista `flag 63/0, 64/0` sono due flag |
| `ogg O`, `ogg O/q` | `{"tipo":"oggetto","obj":O}` / con `"qual":q` |
| `oggetti [..] ≥ n` | `{"tipo":"oggetti","obj":[..],"min":n}` (conta i **numeri** d'oggetto diversi, non le qualità: riga 173-175) |
| `luogo x,y,z r` | `{"tipo":"luogo","x":x,"y":y,"z":z,"r":r}` |
| `livello z` | `{"tipo":"livello","z":z}` |
| `comp N` | `{"tipo":"compagnia","npc":N}` |
| `liv_pers N ≥ n` | `{"tipo":"livello_personaggio","npc":N,"min":n}` |
| `karma ≥ n` / `karma ≤ n` | `karma_min` / `karma_max` |
| `timer i ≥ n` | `{"tipo":"timer","i":i,"min":n}` |
| `alcol ≥ n` | `{"tipo":"alcol","min":n}` |
| `stat nome ≥ n` | `{"tipo":"stat","nome":"nome","min":n}` |
| `tutte[..]`, `una[..]`, `non(..)` | `tutte` / `una` / `non` |
| `finale` | abbreviazione di `stat finale ≥ 1` |

Tipi **NUOVI** (specifica al §2): `profondita`, `punti`, `quantita`, `collezione`, `traguardo`,
`traguardi`, `conteggio`, `cavalca`, `sito`. Le **statistiche nuove** calcolate dal cronista si scrivono
`stat nome ≥ n` con la nota **NUOVA stat**.

---

## 2. Tipi di condizione e dati nuovi

### 2.1 `profondita` (NUOVO), per i livelli dei sotterranei

`{"tipo":"profondita","ingresso":"Destard","z":4}`: vero se, entrati dalla superficie per l'ingresso
indicato, si è arrivati almeno al livello `z` senza risalire in superficie.

- **Dati**: nessuno nuovo. Bastano `x`, `y`, `z` che già arrivano (`live_state.cpp:114-119`).
- **Cronista**: in `confronta()`, quando `z` passa da 0 a 1, cerca l'ingresso della tabella del §3.1
  entro 3 caselle dall'ultima posizione in superficie e controlla che l'arrivo sia la sua traduzione
  (`(x & 7) | (x >> 2 & 0xF8)`, come `u6_usecode.cpp:492-493` e `2553-2554`). Se il controllo riesce,
  salva `mem['discesa'] = ingresso`, e finché `z ≥ 1` aggiorna `stat('prof_' + ingresso, massimo=z)`.
  Quando `z` torna 0 azzera la discesa. Un teletrasporto (Sfera, portali, Viaggio nel portale) non passa il
  controllo della traduzione e quindi non conta.
- Non usare il luogo vicino del cronista (`s['_luogo']`, righe 239-246). Il suo raggio è 8 e resta
  «appiccicato» fino a 40 caselle (riga 245), quindi alla discesa può indicare il luogo sbagliato.

### 2.2 `punti` (NUOVO), per più luoghi visitati in momenti diversi

`{"tipo":"punti","punti":[[x,y,z,r],...],"min":n}`. Un `tutte[luogo…, luogo…]` non basta, perché
`vero()` valuta un solo stato e l'Avatar non può trovarsi in due posti insieme. Il cronista tiene in
`mem['punti']` le chiavi dei punti già toccati (come `mem['luoghi']`, righe 241-243). Dati: posizione, già
presente.

### 2.3 `quantita` (NUOVO), per oro, gemme e scorte

`{"tipo":"quantita","obj":88,"min":1000}`: somma delle quantità di quell'oggetto nell'inventario della
compagnia.

- ScummVM scrive `[obj, qualità, quantità]` con la quantità intera (`live_state.cpp:76`).
- Oggetti non impilabili (atti navali): ogni voce conta 1.

### 2.4 `collezione` (NUOVO)

`{"tipo":"collezione","obj":151,"qual":[56,...,77],"min":12}`: quante **qualità diverse** dell'oggetto
sono presenti. Serve per i libri, che sono tutti oggetto 151 e si distinguono per la qualità (il tipo
`oggetti` conta solo i numeri d'oggetto).

### 2.5 `traguardo` e `traguardi` (NUOVI)

- `{"tipo":"traguardo","id":"cammino_incerto"}`: un altro traguardo già sbloccato in questa partita
  (insieme `sbloccati`, `cronista.py:362`). Rende possibili «Redenzione» e le sfide del tipo «senza mai…»
  (`non(traguardo g_libro_magia)`). Si appoggia al fatto che i traguardi non si perdono mai.
- `{"tipo":"traguardi","min":50}`: numero di traguardi sbloccati.

### 2.6 `conteggio` (NUOVO), eventi emessi dal motore

Il tipo è quello proposto nello studio di telemetria (`telemetria_studio.md` §3.7.3):
`{"tipo":"conteggio","metrica":"uccisioni","k1":"411","min":1}`. Gli eventi sono quelli del suo §3.2
(registro JSON Lines in `privato/telemetria/`, funzione `telemetria()` esposta al Lua sul modello di
`translate`, `nuvie/script/script.cpp:556-557`). Qui uso queste metriche, ciascuna con il punto del codice
dove nasce l'evento:

| Metrica / k1 | Evento | Dove nasce |
|---|---|---|
| `uccisioni` / obj della specie (`tot` = tutte) | `uccisione` | ramo mortale di `actor_hit`, `scripts/u6/actor.lua:1067-1080`, se l'attaccante è in compagnia |
| `incantesimi` / numero dell'incantesimo (`tot`) | `incantesimo` | `magic_cast_spell`, `magic.lua:39-50` |
| `pasti` / obj; `bevute` | `pasto`, `bevuta` | `use_food`, `nuvie/usecode/u6_usecode.cpp:1575-1590` (bevute 1578-1582) |
| `pozioni` / fotogramma (colore) | `pozione` | `use_potion`, 1594-1667 (colori: tabella `u6_potions`, 135-144) |
| `furti`, `colto` | `raccolta` con `furto` / `colto` | `actor_get_obj`, `actor.lua:2282-2301` |
| `resurrezioni` | `resurrezione` | `Actor::resurrect` (`nuvie/actors/actor.cpp:1524`) |
| `cadute` | `morte` di un compagno | `U6Actor::die` (`nuvie/actors/u6_actor.cpp:1436`); −5 karma in `actor.lua:1070` |
| `curiosita` / cosa | `curiosita` | vedi la colonna «fonte» di ogni traguardo (Q1-Q5 dello studio di telemetria, più quelli nuovi qui) |

Le cose nuove per `curiosita` (ne mancano al §3.2 dello studio di telemetria):

| cosa | Punto |
|---|---|
| `desiderio` | `use_fountain`, dopo «You got food» (`u6_usecode.cpp:1404`) |
| `fontana_scavata`, `pepita_scavata` | `use_shovel`, 1334 e 1338 |
| `papera` | `use_rubber_ducky`, 1425 |
| `sherry_cavallo`, `behlem_cavallo` | `use_horse`, 2249 e 2252 |
| `specchio` | `look_mirror`, 2499 |
| `specchio_rotto` | `actor_hit`, `actor.lua:1140-1143` (−10 karma) |
| `colpo_lb` | `actor_hit`, `actor.lua:1052-1053` |
| `sfera_ferita` | `use_crystal_ball`, 1471 (la «prova di salvezza» fallita) |
| `ventaglio` | `use_fan`, 2296-2313 |
| `cannone` | `use_cannon`, 2667 |
| `campana` | `use_bell`, 852-866 |
| `telescopio` | `use_telescope`, `scripts/u6/usecode.lua:3-38` |
| `strumento` | `play_instrument`, 1528-1553, quando si preme un tasto da 0 a 9 |
| `latte`, `acqua` | `fill_bucket` chiamata da `use_cow` e `use_well`, 2113-2163 |
| `burro` | `use_churn`, 2166-2197 |
| `miele` | `use_beehive`, 2200-2230 |
| `pesce` | `use_fishing_pole`, 1191 |
| `campo_runa` | `use_rune`, 751 («Done!»: campo di forza del santuario sciolto) |
| `sguardo_gemma` | `use_peer_gem`, 2893-2911 |

### 2.7 Statistiche nuove del cronista (NUOVA stat), da dati che già arrivano

Tutte si calcolano in `confronta()` con i campi già presenti in `vivo.json`:

| Statistica | Regola | Dati |
|---|---|---|
| `miglia_mare`, `miglia_cielo` | come `passi` (righe 255-259), ma solo con `veicolo` in 412/414/415 oppure 423 | `veicolo`: `live_state.cpp:119` |
| `minuti_sotto`, `minuti_notte` | minuti di gioco trascorsi (differenza di `minuti_di_gioco`, righe 69-76) con `z` fra 1 e 4, oppure con `z = 0` e ora fra 20:00 e 5:59 | `data`, `ora`, `z` |
| `portali_rossi_distinti`, `portali_blu_distinti` | nel ramo dei portali (righe 262-271), l'indice della destinazione in un insieme | posizione, `pietre` |
| `bordo_mondo` | 1 se `z = 0` e x ≤ 7, x ≥ 1009, y ≤ 6 oppure y ≥ 1017 | posizione |
| `karma_perso`, `karma_guadagnato`, `karma_calo_max` | somma dei cali, somma degli aumenti, calo più grande fra due campioni | `karma` |
| `oro_speso` | somma dei cali della quantità di monete (88) | inventario |
| `compagni_diversi` | quanti numeri diversi sono passati per `_membri`, Avatar escluso | `compagnia` |
| `discese_con_shamino` | quanti ingressi diversi del §3.1, fra i sette grandi dungeon, hanno avuto una discesa con 3 in `_membri`. È il momento in cui Shamino dice il nome del dungeon (`u6_usecode.cpp:2544-2551`) | posizione, `compagnia` |
| `naufragi` | `veicolo` passa da 412 a 415 senza passare da 0 (la nave distrutta diventa zattera, `actor.lua:1083-1096`) | `veicolo`; **da collaudare**: bisogna vedere se l'obj dell'attore 0 cambia davvero |
| `quasi_morto` | 1 se l'Avatar ha 0 < pf ≤ max(3, pfmax/20) | `pf`, `pfmax`: `live_state.cpp:128-130` |
| `sessione_max`, `notti_reali` | durata della sessione più lunga (righe 374, 388) e sessione attiva alle 3 di notte (ora locale) | orologio del cronista |
| `specie_abbattute` | numero di chiavi `uccisioni/*` con conteggio ≥ 1 | da `conteggio` |

### 2.8 `cavalca` (NUOVO), che richiede un campo nuovo

`{"tipo":"cavalca","min":1}`: quanti membri della compagnia hanno obj 431 (cavallo con cavaliere,
`nuvie/core/u6_objects.h`, `OBJ_U6_HORSE_WITH_RIDER`). Quando si monta, l'attore diventa 431
(`use_horse`, `u6_usecode.cpp:2280-2291`, obj 431 alla riga 2285). Il cavallo **non** è un veicolo e `live_state` scrive `veicolo`
solo se `party->is_in_vehicle()` (riga 119). Serve quindi aggiungere `"obj"` a ogni membro in `live_state.cpp:128-130` (`actor->get_obj_n()`).

### 2.9 `sito` (NUOVO)

`{"tipo":"sito","tabella":"appunti","min":10}`: conteggi dal Quaderno e dalla Mappa
(`privato/appunti.sqlite`, tabelle `appunti` e `disegni`, `web/api.php:34-46`) e dal diario (`eventi` e
`partite` di `cronaca.sqlite`, `cronista.py:51-54`). Il cronista gira come l'utente che gioca e può aprirli in sola
lettura.

---

## 3. Esplorazione (categoria `esplorazione`)

### 3.1 Tabella degli ingressi (per il tipo `profondita`)

Oggetti in superficie da `ul6/LZOBJBLK` (grotte 326, buche 308, scale 305 con fotogramma 0 = in discesa);
livelli raggiunti secondo il riempimento del §0.

| Ingresso | In superficie | Arrivo | Livelli |
|---|---|---|---|
| Deceit | grotta 964,306 | 244,74,1 | 1-4 |
| Despise | grotta 365,265 | 93,65,1 | 1-3 (stessa rete della Grotta di Heftimus e del Buco degli Eroi) |
| Destard | grotta 284,657 | 68,161,1 | 1-4 |
| Wrong | grotta 500,81 | 124,17,1 | 1-4 (stessa rete di Covetous) |
| Covetous | grotta 627,113 | 155,25,1 | 1-4 |
| Shame | grotta 234,409 | 58,97,1 | 1-4 |
| Hythloth | grotta 948,930 | 236,234,1 | 1-4, poi 5 |
| Formicaio | buche 867,187 e 835,195 | 219,43,1 | 1-4 |
| Grotta dei Ciclopi | grotta 185,436 | 41,108,1 | 1-3 |
| Grotta dei Ragni | grotta 92,250 | 20,58,1 | 1-2 |
| Grotta dei Bucanieri | grotta 564,594 | 140,146,1 | 1-4 |
| Grotta di Heftimus | grotta 132,857 | 36,209,1 | 1-3 |
| Buco degli Eroi | grotta 348,809 | 84,201,1 | 1-3 |
| Grotta della Palude | grotta 611,363 | 155,91,1 | 1 |
| Fogne di Britain | scale 291,347 · 323,347 · 291,379 · 323,379 · 340,433 | 75-84,83-105,1 | 1-2 |
| Cripte di Moonglow | scale 868,347 e 942,521 | 220,83,1 | 1-4 |
| Biblioteca del Lycaeum | scala 891,435 | 219,107,1 | 1-4 |
| Stonegate | scale 605-609,285-289 | 149-153,69-73,1 | 1-4 |
| Isola di Sutek | scala 787,948 | 195,236,1 | 1-2 |

I sette nomi dei dungeon maggiori coincidono con la tabella `u6_dungeons` del motore
(`u6_usecode.cpp:67-89`), la stessa che Shamino legge ad alta voce all'ingresso.

### 3.2 I sette dungeon, livello per livello

Tutti: condizione `profondita <ingresso> ≥ z` (**NUOVO**, §2.1), non segreti.
Fonte comune: tabella del §3.1. All'inizio `z = 0` e nessuna discesa è registrata.

| id | titolo | descrizione | condizione | nota sulla fonte |
|---|---|---|---|---|
| deceit_1 | Il primo inganno | Scendi nel primo livello di Deceit, il sotterraneo dell'Inganno. | profondita Deceit ≥ 1 | |
| deceit_2 | Specchi e fumo | Raggiungi il secondo livello di Deceit. | profondita Deceit ≥ 2 | |
| deceit_3 | La verità sepolta | Raggiungi il terzo livello di Deceit. | profondita Deceit ≥ 3 | |
| deceit_4 | Il cuore dell'Inganno | Tocca il fondo di Deceit, al quarto livello. | profondita Deceit ≥ 4 | livello massimo dall'analisi |
| despise_1 | Occhi di ghiaccio | Scendi nel primo livello di Despise, il sotterraneo del Disprezzo. | profondita Despise ≥ 1 | Despise manca da `luoghi.json` (§12, n. 1), ma la discesa si riconosce dall'ingresso |
| despise_2 | Nessuna pietà | Raggiungi il secondo livello di Despise. | profondita Despise ≥ 2 | |
| despise_3 | Il fondo del Disprezzo | Raggiungi il terzo livello di Despise, il più profondo: le sue gallerie sbucano anche nella Grotta di Heftimus e nel Buco degli Eroi. | profondita Despise ≥ 3 | stessa rete (analisi); soglia da confermare in gioco |
| destard_1 | Nessun vile | Scendi a Destard, il sotterraneo della Viltà. | profondita Destard ≥ 1 | |
| destard_2 | Cuor di leone | Raggiungi il secondo livello di Destard. | profondita Destard ≥ 2 | |
| destard_3 | Odore di zolfo | Raggiungi il terzo livello di Destard. | profondita Destard ≥ 3 | |
| destard_4 | Dove covano i draghi | Raggiungi il quarto livello di Destard, dove i draghi custodiscono le uova. | profondita Destard ≥ 4 | 10 uova di drago (417) a 41-46,41-46,4 in `LZDNGBLK`, nella rete di Destard |
| wrong_1 | Dalla parte del torto | Scendi a Wrong, il sotterraneo dell'Ingiustizia. | profondita Wrong ≥ 1 | |
| wrong_2 | Due torti non fanno una ragione | Raggiungi il secondo livello di Wrong. | profondita Wrong ≥ 2 | |
| wrong_3 | Torto marcio | Raggiungi il terzo livello di Wrong. | profondita Wrong ≥ 3 | |
| wrong_4 | In fondo al torto | Tocca il fondo di Wrong, al quarto livello. | profondita Wrong ≥ 4 | |
| covetous_1 | Occhi avidi | Scendi a Covetous, il sotterraneo della Cupidigia. | profondita Covetous ≥ 1 | |
| covetous_2 | Mai abbastanza | Raggiungi il secondo livello di Covetous. | profondita Covetous ≥ 2 | |
| covetous_3 | L'oro degli stolti | Raggiungi il terzo livello di Covetous. | profondita Covetous ≥ 3 | |
| covetous_4 | Il fondo della Cupidigia | Tocca il fondo di Covetous, al quarto livello. | profondita Covetous ≥ 4 | |
| shame_1 | Senza vergogna | Scendi a Shame, il sotterraneo del Disonore. | profondita Shame ≥ 1 | |
| shame_2 | Rosso in volto | Raggiungi il secondo livello di Shame. | profondita Shame ≥ 2 | |
| shame_3 | Onta | Raggiungi il terzo livello di Shame. | profondita Shame ≥ 3 | |
| shame_4 | Il fondo del Disonore | Tocca il fondo di Shame, al quarto livello, dove un marinaio dell'Impero aspetta da troppo tempo. | profondita Shame ≥ 4 | Ybarra (185) a 81,30,4, nella rete di Shame |
| hythloth_1 | Sulla soglia di Hythloth | Scendi a Hythloth, il più temuto dei sotterranei. | profondita Hythloth ≥ 1 | |
| hythloth_2 | Aria che brucia | Raggiungi il secondo livello di Hythloth. | profondita Hythloth ≥ 2 | |
| hythloth_3 | Dove la luce non arriva | Raggiungi il terzo livello di Hythloth. | profondita Hythloth ≥ 3 | |
| hythloth_4 | Alle porte del mondo di sotto | Raggiungi il quarto livello di Hythloth: oltre c'è solo la Terra dei Gargoyle. | profondita Hythloth ≥ 4 | il passo successivo (z 5) è già `g_gargoyle` |

### 3.3 Grotte minori, luoghi nascosti e grandi viaggi

| id | titolo | descrizione | segr. | condizione | fonte / perché non scatta all'inizio |
|---|---|---|---|---|---|
| formicaio_fondo | Nel ventre del formicaio | Scendi fino al quarto livello del Formicaio. | no | profondita Formicaio ≥ 4 (**NUOVO**) | §3.1 |
| ciclopi_fondo | L'antro del gigante | Scendi fino al terzo livello della Grotta dei Ciclopi. | no | profondita Grotta dei Ciclopi ≥ 3 (**NUOVO**) | §3.1 |
| ragni_fondo | Tra le ragnatele | Scendi fino al secondo livello della Grotta dei Ragni. | no | profondita Grotta dei Ragni ≥ 2 (**NUOVO**) | §3.1 |
| bucanieri_fondo | Il bottino nascosto | Scendi fino al quarto livello della Grotta dei Bucanieri. | no | profondita Grotta dei Bucanieri ≥ 4 (**NUOVO**) | §3.1 |
| fogne_fondo | Sotto le strade di Britain | Scendi nel secondo livello delle fogne di Britain. | no | profondita Fogne di Britain ≥ 2 (**NUOVO**) | §3.1 |
| cripte_fondo | Il silenzio delle cripte | Scendi fino al quarto livello delle Cripte di Moonglow. | no | profondita Cripte di Moonglow ≥ 4 (**NUOVO**) | §3.1 |
| biblioteca_fondo | Il quarto piano sotterraneo | Scendi fino al quarto livello sotto la Biblioteca del Lycaeum, fra gli scaffali più antichi. | no | profondita Biblioteca del Lycaeum ≥ 4 (**NUOVO**) | §3.1; il libro 67 sta a 219,107,4 (`LZDNGBLK`) |
| stonegate_fondo | Le segrete di Stonegate | Scendi fino al quarto livello sotto Stonegate. | no | profondita Stonegate ≥ 4 (**NUOVO**) | §3.1 |
| catacombe_sutek | Gli ingegneri di Sutek | Scendi nelle catacombe sotto l'isola di Sutek fino al secondo livello. | no | profondita Isola di Sutek ≥ 2 (**NUOVO**) | §3.1; «Sutek hired many brilliant engineers to build the catacombs», `B030_Sutek.u6s:58` |
| buco_eroi | Il Buco degli Eroi | Entra nel Buco degli Eroi. | no | profondita Buco degli Eroi ≥ 1 (**NUOVO**) | §3.1 |
| tre_fiamme | Verità, Amore, Coraggio | Raggiungi le tre fiamme sacre dei Principi: al Lycaeum, all'Abbazia dell'Empatia e a Serpent's Hold. | no | punti [[891,445,0,2],[154,219,0,2],[547,940,0,2]] ≥ 3 (**NUOVO**) | `holy_flame`, `u6_usecode.cpp:2974-2985` (qualità 1 verità, 2 amore, 3 coraggio); bracieri 206 con quelle qualità in `LZOBJBLK` a 891,445 · 154,219 · 547,940 |
| principi_gargoyle | Controllo, Passione, Diligenza | Visita i tre santuari dei principi gargoyle. | no | punti [[67,44,5,4],[188,44,5,4],[108,220,5,4]] ≥ 3 (**NUOVO**) | `nuvie/core/events.cpp:2141-2146`; z 5 all'inizio è irraggiungibile |
| tomba_dei_re | La Tomba dei Re | Raggiungi la Tomba dei Re, sotto la Terra dei Gargoyle. | no | luogo 127,9,4 r6 | `events.cpp:2137`; raggiungibile dal mondo gargoyle (analisi §0) |
| tempio_dei_re | Il Tempio dei Re | Entra nel Tempio dei Re dei gargoyle. | no | luogo 127,80,5 r6 | `events.cpp:2135` |
| isola_sutek | L'isola del mago folle | Sbarca sull'isola di Sutek, all'estremo sud. | no | luogo 790,980,0 r12 | `events.cpp:2105` |
| relitto | Il relitto | Esplora la nave naufragata sulla costa meridionale. | no | luogo 426,934,0 r4 | `events.cpp:2201` |
| stonegate | La porta di pietra | Raggiungi Stonegate, il maniero dei ciclopi. | no | luogo 607,285,0 r6 | `events.cpp:2107` |
| danza_fatui | Dove danzano i fuochi fatui | Trova la radura dei fuochi fatui nella Foresta Profonda. | no | luogo 165,277,0 r6 | `events.cpp:2197` |
| cartografo | Cartografo | Visita venticinque luoghi della mappa. | no | stat luoghi_visitati ≥ 25 | `cronista.py:239-244`, `344`; `luoghi.json` ha 58 voci |
| ogni_angolo | Ogni angolo di Britannia | Visita cinquanta luoghi della mappa. | no | stat luoghi_visitati ≥ 50 | come sopra |
| passi_50000 | Cinquantamila passi | Percorri cinquantamila passi. | no | stat passi ≥ 50000 | `cronista.py:255-259`; esistono già 1000 e 10000 |
| passi_100000 | Centomila passi | Percorri centomila passi. | no | stat passi ≥ 100000 | come sopra |
| lupo_di_mare | Lupo di mare | Percorri mille caselle per mare, su nave, scialuppa o zattera. | no | stat miglia_mare ≥ 1000 (**NUOVA stat**) | §2.7 |
| re_dei_venti | Il re dei venti | Percorri trecento caselle in mongolfiera. | no | stat miglia_cielo ≥ 300 (**NUOVA stat**) | §2.7; la mongolfiera va costruita (quest `mongolfiera`) |
| talpa | Talpa | Trascorri sotto terra un giorno intero di gioco. | no | stat minuti_sotto ≥ 1440 (**NUOVA stat**) | §2.7 |
| rosa_dei_portali | La rosa dei portali | Raggiungi dodici destinazioni diverse con i portali rossi della Sfera delle Lune. | no | stat portali_rossi_distinti ≥ 12 (**NUOVA stat**) | `PORTALI_ROSSI`, `cronista.py:42-46` (21 voci); `red_moongate_tbl`, `u6_usecode.cpp:96-123` |
| otto_lune | Otto lune | Esci da un portale lunare presso ognuna delle otto pietre lunari. | no | stat portali_blu_distinti ≥ 8 (**NUOVA stat**) | `cronista.py:262-271` |
| pendolare_lunare | Pendolare dei portali | Attraversa dieci portali lunari. | no | stat portali_lunari ≥ 10 | `cronista.py:269-271`; oggi esiste solo la soglia 1 |
| bordo_del_mondo | Il bordo del mondo | Naviga fino al margine estremo della mappa, dove Phoenix giura che le navi cadono fra le stelle. | sì | stat bordo_mondo ≥ 1 (**NUOVA stat**) | §0 (acqua fra x 4-1012, y 3-1020); «the Thechu drifted off the edge of the world», `B083_Phoenix.u6s:28`; Mandrake, `B081_Mandrake.u6s:263` |

---

## 4. Bestiario (categoria `bestiario`)

Condizione `conteggio uccisioni/<obj> ≥ n` (**NUOVO**, §2.6). Conta chi abbatte la compagnia
(attaccante in compagnia). La prima fonte è la riga della specie in `actor_tbl`
(`scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/actor.lua:70-196`), la seconda il numero di
uova che la generano (campo `dentro` in `web/dati/oggetti_0..5.json`). Così ogni specie risulta
davvero incontrabile. All'inizio il contatore vale zero.

| id | titolo | descrizione | segr. | condizione | fonte |
|---|---|---|---|---|---|
| drago_1 | Ammazzadraghi | Abbatti un drago. | no | uccisioni/411 ≥ 1 | `actor.lua:100`; 55 uova (z 0-4) |
| draghi_10 | Flagello dei draghi | Abbatti dieci draghi. | no | uccisioni/411 ≥ 10 | come sopra |
| draghetti_5 | Piccoli ma cattivi | Abbatti cinque draghetti. | no | uccisioni/369 ≥ 5 | `actor.lua:102`; 61 uova |
| idra | Una testa alla volta | Abbatti un'idra. | no | uccisioni/374 ≥ 1 | `actor.lua:128`; 15 uova |
| demone | Esorcista | Abbatti un demone. | no | uccisioni/367 ≥ 1 | `actor.lua:94`; 14 uova (z 1-5) |
| ciclope | Un occhio solo | Abbatti un ciclope ostile. | no | uccisioni/424 ≥ 1 | `actor.lua:92`; 18 uova |
| mietitore | Chi semina vento | Abbatti un mietitore, l'albero che uccide. | no | uccisioni/347 ≥ 1 | `actor.lua:152`; 19 uova |
| osservatore | Occhio non vede | Abbatti un osservatore, e preparati allo sciame che ne esce. | no | uccisioni/355 ≥ 1 | `actor.lua:114`; alla morte genera insetti, `actor.lua:1190-1192` |
| senzatesta | Chi ha perso la testa | Abbatti un senzatesta. | no | uccisioni/370 ≥ 1 | `actor.lua:122`; 16 uova |
| troll_3 | Pedaggio non pagato | Abbatti tre troll. | no | uccisioni/371 ≥ 3 | `actor.lua:180`; 15 uova |
| non_morti_10 | Riposate in pace | Rimanda nella tomba dieci non morti, fra scheletri e fantasmi. | no | somma uccisioni/368 + uccisioni/352 ≥ 10 | `actor.lua:116`, `166` (non morti); 22 e 20 uova |
| gargoyle_20 | Il prezzo della guerra | Abbatti venti gargoyle, con le ali o senza. Ne valeva la pena? | sì | somma uccisioni/362 + uccisioni/363 ≥ 20 | `actor.lua:110-112` |
| serpente_marino | Leviatano | Abbatti un serpente marino. | no | uccisioni/346 ≥ 1 | `actor.lua:158`; 65 uova. **Da collaudare**: se l'attaccante è la nave (colpi di cannone), l'evento deve contarla come compagnia |
| calamaro | Inchiostro nero | Abbatti un calamaro gigante. | no | uccisioni/345 ≥ 1 | `actor.lua:174`; 31 uova |
| serpente_argento | Il richiamo spezzato | Abbatti un serpente d'argento. | no | uccisioni/413 ≥ 1 | `actor.lua:164`; 18 uova; si possono evocare con il corno, `usecode.lua:41-65` |
| corpser | Radici maligne | Abbatti un corpser. | no | uccisioni/357 ≥ 1 | `actor.lua:88`; 7 uova |
| melme_20 | Divide et impera | Abbatti venti melme: ogni colpo che non le finisce le moltiplica. | no | uccisioni/375 ≥ 20 | `actor.lua:168`; `slime_divide`, `actor.lua:1112`; 34 uova |
| lumaca_acida | Acido sulla lama | Abbatti una lumaca acida prima che ti sciolga l'equipaggiamento. | no | uccisioni/364 ≥ 1 | `actor.lua:72`; `acid_slug_dissolve_item`, `actor.lua:888` |
| ragni_10 | Aracnofobia | Abbatti dieci ragni giganti. | no | uccisioni/361 ≥ 10 | `actor.lua:172`; 23 uova |
| scorpione | Pungiglione | Abbatti uno scorpione gigante. | no | uccisioni/426 ≥ 1 | `actor.lua:156`; 17 uova |
| formiche_25 | Disinfestazione | Abbatti venticinque formiche giganti. | no | uccisioni/427 ≥ 25 | `actor.lua:76`; 69 uova |
| alligatore | Borsa di coccodrillo | Abbatti un alligatore. | no | uccisioni/429 ≥ 1 | `actor.lua:74`; 39 uova |
| mongbat | Né pipistrello né scimmia | Abbatti un mongbat. | no | uccisioni/372 ≥ 1 | `actor.lua:144`; 13 uova |
| gremlin | Giù le mani dal cibo | Abbatti un gremlin prima che ti svuoti la dispensa. | no | uccisioni/353 ≥ 1 | `actor.lua:118`; `gremlin_steal_item`, `actor.lua:919` |
| ratti_20 | Il pifferaio | Abbatti venti ratti giganti. | no | uccisioni/342 ≥ 20 | `actor.lua:150`; 27 uova |
| mimic | Il forziere che morde | Scopri a tue spese che non tutti i forzieri sono forzieri. | sì | uccisioni/98 ≥ 1 | `actor.lua:142` (Mimic con obj 98, cioè il forziere); un uovo in superficie genera un forziere (`oggetti_0.json`) |
| pirati_10 | Abbasso la bandiera nera | Abbatti dieci spadaccini. | no | uccisioni/377 ≥ 10 | `actor.lua:176`; 8 uova |
| maghi_3 | Duello di maghi | Abbatti tre maghi malvagi. | no | uccisioni/378 ≥ 3 | `actor.lua:138`; 13 uova |
| fuoco_fatuo | Luce spenta | Spegni un fuoco fatuo. | sì | uccisioni/373 ≥ 1 | `actor.lua:184`; 7 uova in superficie |
| cacciatore | Cacciatore | Abbatti cinque cervi per la dispensa. | no | uccisioni/350 ≥ 5 | `actor.lua:96` (tesoro: porzione di carne, 129); 7 uova |
| tacche_100 | Cento tacche sulla spada | Abbatti cento creature. | no | uccisioni/tot ≥ 100 | §2.6 |
| tacche_500 | Leggenda di battaglia | Abbatti cinquecento creature. | no | uccisioni/tot ≥ 500 | §2.6 |
| bestiario_completo | Il bestiario di Britannia | Abbatti almeno una creatura di venticinque specie diverse. | no | stat specie_abbattute ≥ 25 (**NUOVA stat**) | §2.7; le specie ostili in `actor_tbl` sono più di trenta |

---

## 5. Magia (categoria `magia`)

Gli incantesimi sono oggetti 58 dentro il libro di magia, con qualità = numero
`(cerchio − 1) · 16 + (n − 1)` (`scripts/u6/magic.lua:80-81`; elenco completo 466-552). L'inventario
esportato scende dentro i contenitori (`live_state.cpp:70-81`).

Da dove si prendono (tabelle `DATA` dei maghi):
Xiao `A036_Xiao.u6s:433-435`, Nicodemus `A058_Nicodemus.u6s:450-452`,
Horance `A088_Horance.u6s:579-581`, Rudyom `B029_Rudyom.u6s:385-387`. Insieme vendono **78** incantesimi:
tutti tranne Aiuto (7) e Armageddon (112), che si ottiene dal fuoco fatuo (traguardo esistente
`campione_gratuito`). Aiuto sta **solo** nel libro di magia sulla mappa a 300,367,0, nel castello di Lord
British (`LZOBJBLK`).

| id | titolo | descrizione | segr. | condizione | fonte / perché non scatta all'inizio |
|---|---|---|---|---|---|
| primo_incantesimo | Le prime parole di potere | Scrivi nel tuo libro il primo incantesimo. | no | ogg 58 | nessun 58 nell'inventario iniziale (§0) |
| cerchio_1 | In Lor | Completa il Primo Cerchio: i nove incantesimi che i maghi insegnano. | no | tutte[ogg 58/0, 58/1, 58/2, 58/3, 58/4, 58/5, 58/6, 58/8, 58/9] | tabelle dei maghi; Aiuto (7) escluso perché nessuno lo vende |
| cerchio_2 | Ex Por | Completa il Secondo Cerchio. | no | tutte[ogg 58/16 … 58/25] | `magic.lua:477-486` |
| cerchio_3 | Por Flam | Completa il Terzo Cerchio. | no | tutte[ogg 58/32 … 58/41] | `magic.lua:488-497` |
| cerchio_4 | Vas Mani | Completa il Quarto Cerchio. | no | tutte[ogg 58/48 … 58/57] | `magic.lua:499-508` |
| cerchio_5 | Ort Grav | Completa il Quinto Cerchio. | no | tutte[ogg 58/64 … 58/73] | `magic.lua:510-519` |
| cerchio_6 | In Quas Xen | Completa il Sesto Cerchio. | no | tutte[ogg 58/80 … 58/89] | `magic.lua:521-530` |
| cerchio_7 | Vas Ort Grav | Completa il Settimo Cerchio. | no | tutte[ogg 58/96 … 58/105] | `magic.lua:532-541` |
| cerchio_8 | Vas Corp | Completa l'Ottavo Cerchio, fino all'ultima parola. | no | tutte[ogg 58/112 … 58/121] | `magic.lua:543-552`; il traguardo esistente `ottavo_cerchio` chiede un solo incantesimo |
| ottanta_parole | Ottanta parole di potere | Possiedi tutti gli ottanta incantesimi di Britannia, anche quelli che nessuno vende. | sì | tutte[i dieci di ogni cerchio: 0-9, 16-25, 32-41, 48-57, 64-73, 80-89, 96-105, 112-121] | `magic.lua:466-552` |
| kal_lor | Kal Lor | Impara Aiuto, l'unico incantesimo che nessun mago vende. | sì | ogg 58/7 | assente dalle quattro tabelle; c'è solo nel libro a 300,367,0 (`LZOBJBLK`). Prenderlo nel castello è un furto (`actor.lua:2282-2284`). *Nota dell'8/10/2026: «l'unico» è sbagliato, perché nelle quattro tabelle manca anche Armageddon (58/112), che regala il fuoco fatuo (`src/converse/B102_Wisp.u6s:56`; `mappa/studio/_lavoro/f6/prove/registri/incantesimi.py`). Il testo in uso, dalla F6.0, è quello di `traguardi_verificati.md:209`: «uno dei due incantesimi che nessun mago vende»* |
| vas_lor | Vas Lor | Lancia Grande luce. | no | timer 0 ≥ 101 | Grande luce mette 255 (`magic/circle_03/great_light.lua:3`), Luce 100 (`circle_01/light.lua:3`) |
| quas_lor | Quas Lor | Lancia Infravisione. | no | timer 1 ≥ 1 | `magic/circle_02/infravision.lua:3` |
| an_ort | An Ort | Fai tacere la magia intorno a te con Nega magia (o indossando il mantello di tempesta). | no | timer 13 ≥ 2 | Nega magia mette 20 (`circle_06/negate_magic.lua:3`); anche il mantello quando lo si indossa (`u6_usecode.cpp:2946`); indossato resta 1 (`actor.lua:2074`) |
| otto_reagenti | Otto reagenti | Porta con te tutti e otto i reagenti. | no | oggetti [65,66,67,68,69,70,71,72] ≥ 8 | nessun reagente all'inizio |
| bisaccia_del_mago | La bisaccia del mago | Porta con te venti dosi di ognuno degli otto reagenti. | no | tutte[quantita 65 ≥ 20, … , quantita 72 ≥ 20] (**NUOVO**) | §2.3 |
| fulmini_e_fiamme | Fulmini e fiamme | Possiedi sia una bacchetta del fulmine sia una bacchetta del fuoco. | no | tutte[ogg 79, ogg 80] | 11 e 8 esemplari fra `LZOBJBLK` e `LZDNGBLK` |
| incantesimi_100 | Cento incantesimi | Lancia cento incantesimi. | no | conteggio incantesimi/tot ≥ 100 (**NUOVO**) | `magic.lua:39-50` |
| incantesimi_500 | Arcimago | Lancia cinquecento incantesimi. | no | conteggio incantesimi/tot ≥ 500 (**NUOVO**) | come sopra |
| la_fine_del_mondo | La fine del mondo | Lancia Armageddon. Nella nostra ScummVM chi lo lancia sopravvive. | sì | conteggio incantesimi/112 ≥ 1 (**NUOVO**) | `magic.lua:543`; correzione F3 descritta in `tools/README.md` («Correzioni») |
| kal_xen_corp | Kal Xen Corp | Evoca un demone. | no | conteggio incantesimi/119 ≥ 1 (**NUOVO**) | `magic.lua:550` |
| due_gocce | Due gocce d'acqua | Lancia Clonazione. | no | conteggio incantesimi/81 ≥ 1 (**NUOVO**) | `magic.lua:522` |
| por_ort_wis | Por Ort Wis | Lancia Occhio del mago. | no | conteggio incantesimi/105 ≥ 1 (**NUOVO**) | `magic.lua:541` |
| non_ancora | Non è ancora il momento | Riporta in vita un compagno caduto, con la magia o da un guaritore. | no | conteggio resurrezioni ≥ 1 (**NUOVO**) | `Actor::resurrect`, `actors/actor.cpp:1524`; `magic/circle_08/resurrect.lua`. Il tipo `stat resurrezioni` di oggi conta solo l'Avatar (`revisione.md`, nota 2) |
| mani_di_velluto | Mani di velluto | Lancia Borseggio, e pagane il prezzo in karma. | sì | conteggio incantesimi/70 ≥ 1 (**NUOVO**) | `magic.lua:516`; −5 karma in `circle_05/pickpocket.lua:20` |
| sguardo_dall_alto | Uno sguardo dall'alto | Usa una gemma per vedere i dintorni dall'alto. | no | conteggio curiosita/sguardo_gemma ≥ 1 (**NUOVO**) | `use_peer_gem`, `u6_usecode.cpp:2893-2911` (la gemma si consuma) |
| arcobaleno | Arcobaleno in bottiglia | Bevi pozioni di tutti e otto i colori. | no | 8 chiavi diverse in conteggio pozioni/* (**NUOVO**) | `u6_potions`, `u6_usecode.cpp:135-144`; `use_potion` 1654. Il colore è il fotogramma, che l'inventario esportato non riporta |

---

## 6. Personaggi (categoria `incontri`)

Il bit 0 di un PNG è «già conosciuto» e si accende quando il PNG dice il suo nome. Per ogni PNG è citata
la riga del listato che lo accende. All'inizio tutti i flag sono a zero (§0). Un PNG ucciso prima di averlo conosciuto rende
irraggiungibile il traguardo del suo gruppo.

| id | titolo | descrizione | segr. | condizione | fonte |
|---|---|---|---|---|---|
| gente_di_minoc | La città degli artigiani | Fai conoscenza con la gente di Minoc: Isabella, Selganor, Tara, Gwenno, Julia, Michelle, Aaron, Dale, James, Trebor, Troy e Doris. | no | tutte[flag 63/0 … 74/0] | A063:15, A064:27, A065:13, A066:5, A067:115, A068:15, A069:23, A070:17, A071:74, A072:13, A073:11, A074:12 |
| gente_di_trinsic | All'ombra delle mura | Fai conoscenza con la gente di Trinsic: Sandy, Lord Whitsaber, Lawrence, Harold, Brandon, Immanuelle e Tobatha. | no | tutte[flag 75/0 … 81/0] | A075 (mod):57, A076:24, A077:19, A078:16, A079:14, A080:13, A081:42 |
| gente_di_skara_brae | L'isola dei maghi | Fai conoscenza con la gente di Skara Brae: Trenton, Gideon, Stivius, Marta, Yorl, Dezana e Marney. | no | tutte[flag 82/0 … 87/0, 89/0] | A082:167, A083:17, A084:16, A085:27, A086:13, A087:16; 89 già nel catalogo |
| gente_di_magincia | Umili e fieri | Fai conoscenza con la gente di New Magincia: Antonio, William, Conor, Charlotte, Dunbar, Katrina e Aurendir. | no | tutte[flag 92/0 … 98/0] | A093:12, A095:18, A096:19, A097:40, A098:18; 92 e 94 già nel catalogo |
| gente_di_yew | Tra le querce di Yew | Fai conoscenza con la gente di Yew e della sua foresta: Ben il taglialegna, Le'nard, Andrea, Utomo, Nicodemus, Lenora, Boskin, Pridgarm e Jaana. | no | tutte[flag 54/0 … 62/0] | A054:27, A055:19, A056 (mod):50, A058:27, A061:66, A062:37; 57, 59 e 60 già nel catalogo |
| gente_del_covo | Filibustieri | Fai conoscenza con il Covo dei Bucanieri: Budo, Homer, Johann, Shawn, Petroph, Enrik e Fentrissa. | no | tutte[flag 115/0 … 121/0] | B016:9, B017:42, B018:14, B019:17, B020:21, B021:17, B022:21 |
| gente_di_serpents_hold | La guarnigione | Fai conoscenza con la gente di Serpent's Hold: Gherick, Shubin, Amanda, Caradon, Morchella, de Hugh, Loubet, Koranada, Simon, Tessa, Seggallion e Sentri. | no | tutte[flag 152/0 … 162/0, 186/0] | B053:14, B054:22, B055 (mod):25, B056:25, B057:14, B058:7, B059:103, B060:22, B061:11, B062:13, B063:19, B087:18 |
| gente_dell_abbazia | I custodi dell'Amore | Fai conoscenza con chi vive attorno all'Abbazia dell'Empatia: Glen, Sylaina, Stephanie, Faren, Zeke, Eckhart, Mole e Sionnach. | no | tutte[flag 146/0 … 151/0, 178/0, 179/0] | B047:39, B048:13, B049:16, B050:13, B051:14, B052:23, B079:47, B080:45 |
| banchine_di_jhelom | Le banchine di Jhelom | Completa la conoscenza di Jhelom con Arvin, Martin e Peer. | no | tutte[flag 51/0, 52/0, 53/0] | A051:34, A052:11, A053:13 (il traguardo `jhelom` copre 43, 44, 47) |
| due_carovane | Due carovane sulla Via del Re | Conosci entrambe le bande di zingari: Zoltan, Karina, Kador e Blaine vicino a Yew, Arturos, Andreas e Wanda vicino a Trinsic. | no | tutte[flag 133/0, 134/0, 135/0, 137/0, 138/0, 139/0, 140/0] | B034:28, B035:80, B036:10, B038:19, B039:15, B040:10, B041:32; «two bands of gypsies… often mistaken for each other», `B081_Mandrake.u6s:267` |
| capitana_thechu | La capitana della Black Thechu | Trova Phoenix nel suo nascondiglio sotterraneo e fatti dire il suo nome. | sì | flag 182/0 | `B083_Phoenix.u6s:12`; nascondiglio a 118,70,3 (`events.cpp:2203`) |
| il_custode | Il Custode | Parla con il Custode della Sala della Conoscenza. | no | flag 166/0 | `B067_Caretaker.u6s:16` |
| naufrago_del_sottosuolo | Il naufrago del sottosuolo | Trova Ybarra, marinaio dell'Impero perduto nelle viscere della terra. | sì | flag 185/0 | `B086_Ybarra.u6s:21`; 81,30,4, nella rete di Shame (§3.1) |
| alla_gogna | Una prospettiva diversa | Chiacchiera con Sinjen, che si è fatto mettere alla gogna di sua volontà. | no | flag 181/0 | `B082_Sinjen.u6s:11` |
| mandrake | Più alto, più bello, più rumoroso | Presentati a Mandrake, il bardo di Paws. | no | flag 180/0 | `B081_Mandrake.u6s:14`, `33` |
| linda | Non di sola carne | Conosci Linda, che coltiva grano vicino a Britain. | no | flag 187/0 | `B088_Linda.u6s:11` |
| rudyom | Il mago di Cove | Presentati a Rudyom, il mago di Cove. | no | flag 128/0 | `B029_Rudyom.u6s:24` |
| sutek_il_pazzo | Sutek il Pazzo | Disturba le meditazioni di Sutek e fatti dire il suo nome. | no | flag 129/0 | `B030_Sutek.u6s:23` (il traguardo `ultima_saggezza` usa il bit 1) |
| otto_compagni | Gli otto compagni | Ritrova tutti gli otto compagni della Ricerca dell'Avatar: oltre a Iolo, Shamino e Dupre, anche Geoffrey, Mariah, Jaana, Julia e Katrina. | no | tutte[flag 7/0, 33/0, 62/0, 67/0, 97/0] | A007:36, A033:15, A062:37, A067:115, A097:40; il libro «La Ricerca dell'Avatar» (151/66) |
| vecchia_compagnia | La vecchia compagnia | Viaggia con Iolo, Shamino, Dupre, Jaana, Julia e Katrina, tutti insieme. | no | tutte[comp 2, comp 3, comp 4, comp 62, comp 67, comp 97] | JOIN: A062:80, A067:112, A097:81 |
| guerrieri_del_destino | Guerrieri del Destino | Riunisci nella compagnia Gwenno, Sentri e Gorn, che ti accolgono come un vecchio amico. | no | tutte[comp 66, comp 186, comp 131] | JOIN: A066:115, B087:60, B032:82; «Ho, Avatar, thou hast returned!» (B032:14), «You have come at last!» (B087:11) |
| tutti_per_uno | Tutti per uno | Accogli nella compagnia, almeno una volta, ognuno dei quindici compagni possibili. | no | stat compagni_diversi ≥ 15 (**NUOVA stat**) | JOIN nei 12 listati (Sherry, Gwenno, Jaana, Julia, Katrina, Gorn, Leodon, Leonna, Blaine, Seggallion, Beh Lem, Sentri) più Dupre, Shamino e Iolo |
| di_casa_a_origin | Di casa a Origin | Conosci Dr. Cat, Chuckles e Monsieur Loubet: i fan li riconoscono come omaggi a chi creò Ultima. | sì | tutte[flag 110/0, 10/0, 158/0] | B011:37, A010:12, B059:103. Il legame con gli sviluppatori è cultura dei fan e i file non lo dicono: la descrizione lo presenta come tale |
| gargoyle_in_britannia | Un gargoyle in Britannia | Porta Beh Lem sotto il cielo di Britannia. | no | tutte[comp 164, livello 0] | JOIN `B065_Beh_Lem.u6s:293`; Beh Lem si unisce nella Terra dei Gargoyle (z 5) |
| l_ambasciatore | L'ambasciatore | Accompagna Beh Lem al cospetto di Lord British. | sì | tutte[comp 164, luogo 307,350,0 r5] | Lord British a 307,348,0 (`personaggi.json`) |
| topo_tra_i_gargoyle | Un topo tra i gargoyle | Porta Sherry nella Terra dei Gargoyle. | sì | tutte[comp 9, livello 5] | JOIN `A009_Sherry.u6s:139` |
| strana_coppia | La strana coppia | Viaggia con Sherry e Beh Lem nella stessa compagnia. | no | tutte[comp 9, comp 164] | come sopra |
| censimento | Il censimento di Britannia | Conosci centocinquanta abitanti di Britannia. | no | stat png_conosciuti ≥ 150 | `cronista.py:314-321`; esistono le soglie 10, 50 e 100 |

---

## 7. Virtù e karma (categoria `virtù`)

Il karma iniziale è 81 (§0), quindi un `karma ≤ 59` non può essere vero all'inizio.

| id | titolo | descrizione | segr. | condizione | fonte |
|---|---|---|---|---|---|
| passo_falso | Un passo falso | Lascia scendere il karma sotto 60. | sì | karma ≤ 59 | fasce del cronista (`cronista.py:29`, `310-312`) |
| cammino_incerto | Cammino incerto | Lascia scendere il karma sotto 40. | sì | karma ≤ 39 | come sopra |
| redenzione | Redenzione | Dopo essere sceso sotto 40, riporta il karma al massimo. | sì | tutte[traguardo cammino_incerto (**NUOVO**), karma ≥ 99] | §2.5 |
| macchia_sull_anima | Una macchia sull'anima | Perdi dieci punti di karma in un colpo solo. | sì | stat karma_calo_max ≥ 10 (**NUOVA stat**) | §2.7; per esempio uno specchio rotto (−10, `actor.lua:1143`) |
| sentiero_luminoso | Sentiero luminoso | Guadagna in tutto cento punti di karma. | no | stat karma_guadagnato ≥ 100 (**NUOVA stat**) | §2.7; la prima meditazione a ogni santuario dà +10 (`B093_Honesty.u6s:85-87`) |
| mani_lunghe | Mani lunghe | Prendi qualcosa che non ti appartiene. | sì | conteggio furti ≥ 1 (**NUOVO**) | `actor.lua:2282-2284` (solo in superficie, −1 karma) |
| al_ladro | Al ladro! | Fatti cogliere sul fatto mentre rubi. | sì | conteggio colto ≥ 1 (**NUOVO**) | «Stop Thief!!!», `actor.lua:2291`; guardie e −5 karma, `2312-2317` |
| sette_anni | Sette anni di sfortuna | Rompi uno specchio. | sì | conteggio curiosita/specchio_rotto ≥ 1 (**NUOVO**) | `actor.lua:1140-1143` |
| niente_patti | Niente patti coi ladri | Rifiuta l'accordo che Boskin ti propone dalla sua cella. | sì | flag 60/1 | `A060_Boskin.u6s:106-113` |
| parola_non_data | Parola non data | Prendi da Homer l'ultimo pezzo di mappa e rifiutati di promettergli il mantello. | sì | flag 116/1 | `B017_Homer.u6s:236-243` |
| niente_accordo | Nessun accordo col pirata | Rifiuta subito l'affare che ti propone Homer. | sì | flag 116/2 | `B017_Homer.u6s:215-220` |
| otto_parole | Le otto parole | Pronuncia il mantra giusto davanti a ognuno degli otto campi di forza dei santuari. | no | conteggio curiosita/campo_runa ≥ 8 (**NUOVO**) | `use_rune`, `u6_usecode.cpp:711-760` (mantra 713, «Done!» 751). Oggi lo scioglimento del campo non si osserva (`revisione.md`, quest `santuari`) |
| mai_piu | Mai più | Perdi un compagno in battaglia. | sì | conteggio cadute ≥ 1 (**NUOVO**) | `U6Actor::die`; −5 karma in `actor.lua:1070`. Oggi il diario lo scrive come «lascia la compagnia» (`telemetria_studio.md` §1.3, D2) |

---

## 8. Economia e tesori (categoria `economia`)

| id | titolo | descrizione | segr. | condizione | fonte / perché non scatta all'inizio |
|---|---|---|---|---|---|
| mille_monete | Mille monete | Porta con te mille monete d'oro. | no | quantita 88 ≥ 1000 (**NUOVO**) | 110 monete all'inizio (§0) |
| ricco_sfondato | Ricco sfondato | Porta con te cinquemila monete d'oro. | no | quantita 88 ≥ 5000 (**NUOVO**) | come sopra |
| febbre_dell_oro | Febbre dell'oro | Accumula cinquanta pepite d'oro. | no | quantita 89 ≥ 50 (**NUOVO**) | 12 all'inizio |
| scrigno_di_gemme | Lo scrigno delle gemme | Accumula venti gemme. | no | quantita 77 ≥ 20 (**NUOVO**) | nessuna all'inizio; 30 sulla mappa |
| una_flotta | Una flotta tutta tua | Possiedi gli atti di proprietà di due imbarcazioni. | no | quantita 149 ≥ 2 (**NUOVO**) | venduti da Fentrissa, Peer, Trebor e Arty (vedi `armatore` nel catalogo) |
| il_cliente_migliore | Il cliente migliore | Spendi, in tutto, cinquemila monete. | no | stat oro_speso ≥ 5000 (**NUOVA stat**) | §2.7; conta anche le monete perse o posate |
| arsenale | Arsenale ambulante | Porta con te quindici tipi diversi di arma. | no | oggetti [33,34,…,50,54] ≥ 15 | all'inizio 4 (33, 35, 42, 43) |
| guardaroba | Guardaroba da battaglia | Porta con te diciotto tipi diversi di elmo, scudo e armatura. | no | oggetti [1,2,…,23] ≥ 18 | all'inizio 7 (1, 2, 3, 12, 18, 21, 22) |
| panoplia_incantata | La panoplia incantata | Possiedi elmo, scudo e armatura magici. | no | tutte[ogg 8, ogg 16, ogg 23] | 5, 3 e 5 esemplari nei blocchi della mappa; il traguardo `armatura_magica` chiede solo il 23 |
| tre_anelli | Tre anelli | Possiedi l'anello protettivo, quello rigenerante e quello dell'invisibilità. | no | oggetti [256,257,258] ≥ 3 | 13, 9 e 23 esemplari |
| arco_incantato | L'arco incantato | Procurati un arco magico. | no | ogg 54 | 6 esemplari, tutti nei sotterranei |
| mantello_di_tempesta | Il mantello di tempesta | Procurati un mantello di tempesta. | no | ogg 81 | 233,131,0 e 156,213,4 (tesoro di Hawkins). Il traguardo `parola_di_pirata` riguarda la consegna |

---

## 9. Vita quotidiana (categoria `vita`)

| id | titolo | descrizione | segr. | condizione | fonte |
|---|---|---|---|---|---|
| latte_appena_munto | Latte appena munto | Riempi un secchio mungendo una mucca. | no | una[conteggio curiosita/latte ≥ 1 (**NUOVO**), ogg 180] | `use_cow` e `fill_bucket`, `u6_usecode.cpp:2113-2163`. Vale anche il possesso: esistono 6 secchi di latte sulla mappa, a Paws |
| burro_fatto_in_casa | Burro fatto in casa | Trasforma il latte in burro con la zangola. | no | conteggio curiosita/burro ≥ 1 (**NUOVO**) | `use_churn`, 2166-2197; zangole a 361,593 e 366,606 |
| dolce_come_il_miele | Dolce come il miele | Riempi un vasetto a un alveare. | no | conteggio curiosita/miele ≥ 1 (**NUOVO**) | `use_beehive`, 2200-2230. Il possesso non basta: un vasetto pieno (184) è nell'inventario iniziale |
| acqua_di_pozzo | Acqua di pozzo | Attingi acqua da un pozzo con un secchio. | no | conteggio curiosita/acqua ≥ 1 (**NUOVO**) | `use_well`, 2123-2131; 9 pozzi |
| pescatore | Pescatore | Procurati una canna da pesca e un pesce. | no | tutte[ogg 264, ogg 265] | `use_fishing_pole`, 1148-1197 (pesce una volta su cinque, 1164) |
| buona_pesca | Buona pesca | Pesca dieci pesci. | no | conteggio curiosita/pesce ≥ 10 (**NUOVO**) | «Got it!», 1191 |
| buongustaio | Il buongustaio | Porta con te sedici cibi diversi. | no | oggetti [96,115,116,117,128,129,130,131,132,210,209,95,133,67,135,184,417,265] ≥ 16 | elenco dei cibi di `nuvie/usecode/u6_object_types.h:123-140`; all'inizio ce ne sono 8 |
| buona_forchetta | Buona forchetta | Mangia o bevi cinquanta volte. | no | somma conteggio pasti/* + bevute ≥ 50 (**NUOVO**) | `use_food`, 1575-1590 |
| re_dell_osteria | Il re dell'osteria | Bevi otto bicchieri senza smaltire la sbornia. | no | alcol ≥ 8 | `Player::add_alcohol`, `player.h:106-108`; si barcolla già oltre 3 (`player.cpp:343`); il traguardo `hic` chiede 4 |
| notti_all_addiaccio | Notti all'addiaccio | Accampati dieci volte. | no | stat riposi ≥ 10 | `cronista.py:304-305`; `accampamento` chiede 1 |
| figlio_della_strada | Figlio della strada | Accampati cinquanta volte. | no | stat riposi ≥ 50 | come sopra |
| menestrello | Menestrello | Suona uno strumento. | no | conteggio curiosita/strumento ≥ 1 (**NUOVO**) | `play_instrument`, 1528-1553 (tasti 0-9) |
| orchestra_da_viaggio | Orchestra da viaggio | Porta con te flauto di Pan, arpa, liuto e xilofono. | no | oggetti [153,157,158,296] ≥ 4 | all'inizio c'è solo il liuto di Iolo (158); 5 arpe e 6 xilofoni sulla mappa, il flauto viene dalla quest della Runa del Sacrificio |
| in_sella | In sella! | Monta a cavallo. | no | cavalca ≥ 1 (**NUOVO**) | `use_horse`, 2236-2294 (obj 431, 2285) |
| la_cavalleria | La cavalleria | Metti a cavallo almeno quattro membri della compagnia. | no | cavalca ≥ 4 (**NUOVO**) | come sopra; si montano solo i cavalli temporanei nati dalle uova (2278-2279: Smith e il Tira e Molla no) |
| din_don | Din don | Suona una campana. | no | conteggio curiosita/campana ≥ 1 (**NUOVO**) | `use_bell`, 852-866 |
| fuoco_alle_polveri | Fuoco alle polveri | Spara con un cannone. | no | conteggio curiosita/cannone ≥ 1 (**NUOVO**) | `use_cannon`, 2667; 29 cannoni sulla mappa |
| il_ventaglio_dei_venti | Il ventaglio dei venti | Cambia la direzione del vento agitando un ventaglio. | sì | conteggio curiosita/ventaglio ≥ 1 (**NUOVO**) | `use_fan`, 2296-2313 («You feel a breeze», il vento ruota di 45°) |
| occhio_lungo | Occhio lungo | Guarda lontano con un telescopio. | no | conteggio curiosita/telescopio ≥ 1 (**NUOVO**) | `use_telescope`, `usecode.lua:3-38`. Il traguardo `occhi_sul_cielo` chiede solo il possesso |
| guardiano_della_notte | Guardiano della notte | Cammina all'aperto per dieci ore di gioco fra il tramonto e l'alba. | no | stat minuti_notte ≥ 600 (**NUOVA stat**) | §2.7 |

---

## 10. Curiosità e segreti (categorie `curiosita` e `segreti`)

| id | titolo | descrizione | cat. | segr. | condizione | fonte |
|---|---|---|---|---|---|---|
| desiderio_esaudito | Desiderio esaudito | Esprimi un desiderio a una fontana, e desidera la cosa giusta. | segreti | sì | conteggio curiosita/desiderio ≥ 1 (**NUOVO**) | `use_fountain`, `u6_usecode.cpp:1353-1420`: vale solo Food, Mutton, Wine, Fruit o Mead (anche tradotti, `translate_ctxt("wish", …)`), una volta su quattro |
| chi_cerca_trova | Chi cerca trova | Scava con una pala in un sotterraneo e trova una fontana. | segreti | sì | conteggio curiosita/fontana_scavata ≥ 1 (**NUOVO**) | `use_shovel`, 1223-1350 (10% di riuscita, poi fontana o pepita; 1334) |
| oro_nella_roccia | Oro nella roccia | Scava una pepita d'oro. | curiosita | no | conteggio curiosita/pepita_scavata ≥ 1 (**NUOVO**) | `use_shovel`, 1338 |
| squit | Squit! | Strizza la paperella di gomma. | curiosita | sì | conteggio curiosita/papera ≥ 1 (**NUOVO**) | `use_rubber_ducky`, 1423-1428; il traguardo `anatroccolo` chiede solo di averla |
| eeek | Eeek! | Prova a far montare a cavallo Sherry. | segreti | sì | conteggio curiosita/sherry_cavallo ≥ 1 (**NUOVO**) | «I'm afraid of horses!», `u6_usecode.cpp:2249` |
| cavalli_da_tavola | I cavalli sono cibo | Prova a far montare a cavallo Beh Lem. | segreti | sì | conteggio curiosita/behlem_cavallo ≥ 1 (**NUOVO**) | «Horses are for food!», 2252 |
| specchio_specchio | Specchio, specchio | Guardati in uno specchio. | curiosita | no | conteggio curiosita/specchio ≥ 1 (**NUOVO**) | `look_mirror`, 2492-2503 («You can see yourself!», 2499); 30 specchi sulla mappa |
| lunga_vita_al_re | Lunga vita al re | Alza la mano su Lord British e scopri che non può morire. | segreti | sì | conteggio curiosita/colpo_lb ≥ 1 (**NUOVO**) | `actor.lua:1052-1053` (i PF tornano a 255 a ogni colpo) |
| visioni_dolorose | Visioni dolorose | Fatti ferire da una sfera di cristallo. | curiosita | sì | conteggio curiosita/sfera_ferita ≥ 1 (**NUOVO**) | `use_crystal_ball`, 1471: prova sull'intelligenza, se fallisce 1-10 danni |
| frittata_di_drago | Frittata di drago | Mangia un uovo di drago. | curiosita | sì | conteggio pasti/417 ≥ 1 (**NUOVO**) | l'uovo è un cibo: `u6_object_types.h:139` |
| alito_da_non_morto | Alito da non morto | Mangia una testa d'aglio cruda. | curiosita | sì | conteggio pasti/67 ≥ 1 (**NUOVO**) | `u6_object_types.h:136` |
| la_guida_del_ranger | La guida del ranger | Entra nei sette grandi sotterranei con Shamino nella compagnia: ogni volta ti dirà dove siete. | curiosita | no | stat discese_con_shamino ≥ 7 (**NUOVA stat**) | «Shamino says, "This is the dungeon…"», `u6_usecode.cpp:2542-2551`; nomi in `u6_dungeons`, 67-89 |
| naufragio | Naufragio | Perdi la nave in mare e ritrovati su una zattera. | segreti | sì | stat naufragi ≥ 1 (**NUOVA stat**) | `actor.lua:1083-1096` (nave a 0 PF → zattera, obj 415). **Da collaudare** (§2.7) |
| le_ere_delle_tenebre | Le Ere delle Tenebre | Porta via dagli scaffali del Lycaeum i tre volumi sulle Ere delle Tenebre. | curiosita | no | tutte[ogg 151/63, 151/64, 151/65] | `LZDNGBLK`: 217,105,2 · 221,105,2 · 221,109,2; titoli in `web/dati/libri.json` (indice = qualità − 1) |
| cronache_di_britannia | Cronache di Britannia | Riunisci le cinque cronache: le tre Ere delle Tenebre, La Ricerca dell'Avatar e Guerrieri del Destino. | curiosita | no | tutte[ogg 151/63 … 151/67] | come sopra; 66 a 217,109,2, 67 a 219,107,4 |
| scaffale_di_casa_origin | Lo scaffale di casa Origin | Trova Racconti ingarbugliati, I Cavalieri della Leggenda, Il viandante del vento e Le Caverne di Freitag. | segreti | sì | tutte[ogg 151/61, 151/62, 151/68, 151/69] | 229,97,3 · 229,117,3 · 202,114,1 · 201,105,1. Che i titoli richiamino altri giochi della casa è cultura dei fan: la descrizione non lo afferma |
| oltre_l_arcobaleno | Oltre l'arcobaleno, oltre lo specchio | Trova Il Mago di Oz e Alice nel Paese delle Meraviglie. | curiosita | no | tutte[ogg 151/75, ogg 151/76] | 236,100,1 · 212,124,1 |
| codici_dei_gargoyle | I codici dei gargoyle | Riunisci i cinque codici della Sala della Conoscenza: del Rituale, del Mondo Sotterraneo, dell'Amministrazione, della Prosperità e della Famiglia. | curiosita | no | tutte[ogg 151/106 … 151/110] | 115-120,179-187,5; titoli in `libri.json` 105-109 |
| libro_dei_cerchi | Il Libro dei Cerchi | Procurati il Libro dei Cerchi dei gargoyle. | curiosita | no | ogg 61 | unico esemplare a 130,47,5 |
| topo_di_biblioteca | Topo di biblioteca | Porta con te dodici libri diversi della biblioteca del Lycaeum e dei palazzi di Britannia. | curiosita | no | collezione 151 qual [56 … 77] ≥ 12 (**NUOVO**) | 22 titoli, a z 0-4 |
| l_autore_e_il_suo_libro | L'autore e il suo libro | Porta Le Caverne di Freitag nella Tana del Gatto, da Dr. Cat. | segreti | sì | tutte[ogg 151/69, luogo 404,583,0 r6] | stesso punto della Tana di `topo_dal_gatto`. Chi conosce Dr. Cat sa perché: resta un omaggio per i fan, il gioco non lo spiega |
| firmato_iolo | Firmato Iolo Fitzowen | Viaggia con Iolo portando con te il suo trattato sul tiro con la balestra. | curiosita | no | tutte[ogg 151/72, comp 4] | libro a 217,121,1; titolo «Il tiro con la balestra, di Iolo Fitzowen» (`libri.json` 71) |
| un_cavaliere_della_leggenda | Un cavaliere della Leggenda | Viaggia con Seggallion portando con te I Cavalieri della Leggenda, che parla del suo regno di Ashtalarea. | segreti | sì | tutte[ogg 151/62, comp 162] | `libri.json` 61 («nel regno di Ashtalarea»); «a knight of Ashtalarea», `B063_Seggallion.u6s:23` |
| favola_della_buonanotte | La favola della buonanotte | Porta a Sherry la storia di Uberto il Leone. | curiosita | no | tutte[ogg 151/57, comp 9] | «He knows the one about Hubert the Lion by Heart! … That's my favorite story», `A009_Sherry.u6s:47-51`; libro a 297,355,0, nel castello: prenderlo è un furto |
| giornale_di_bordo | Il giornale di bordo | Trova il giornale di bordo dell'Impero, la nave del capitano Hawkins. | curiosita | no | ogg 151/58 | 398,741,0 (`libri.json` 57) |
| veleno_d_argento | Veleno d'argento | Procurati una fiala di veleno di serpente d'argento. | curiosita | no | ogg 92 | 5 esemplari (z 1, 4 e 5) |

---

## 11. Sfide (categoria `sfide`) e crescita (categoria `crescita`)

Le sfide si valutano sullo stato scritto al momento del finale, che contiene anche compagnia, karma e
inventario (`live_state_ending`, `live_state.cpp:172-176`).

| id | titolo | descrizione | cat. | segr. | condizione | fonte / note |
|---|---|---|---|---|---|---|
| nessun_sonno_eterno | Nessun sonno eterno | Porta a termine l'impresa senza mai cadere. | sfide | no | tutte[finale, non(stat morti ≥ 1)] | `cronista.py:293-295`. **Attenzione**: in ScummVM la morte dell'Avatar potrebbe sfuggire al campione al secondo (`telemetria_studio.md` §1.3, D1). Senza quel rimedio il traguardo si sblocca a torto |
| una_stagione | La profezia in una stagione | Compi l'impresa entro 84 giorni di gioco (tre mesi di Britannia). | sfide | no | tutte[finale, non(stat giorni ≥ 84)] | mesi di 28 giorni (`cronista.py:69-76`); `profezia_lampo` chiede un anno |
| fulmineo | Fulmineo | Compi l'impresa entro 56 giorni di gioco. | sfide | sì | tutte[finale, non(stat giorni ≥ 56)] | come sopra |
| esempio_per_tutti | Esempio per tutti | Compi l'impresa con il karma al massimo. | sfide | no | tutte[finale, karma ≥ 99] | |
| il_cammino_solitario | Il cammino solitario | Arriva al finale senza nessun compagno. | sfide | sì | tutte[finale, non(una[comp 2, 3, 4, 9, 62, 66, 67, 97, 113, 114, 131, 137, 162, 164, 186])] | i 15 compagni possibili (§6) |
| compagnia_tutta_nuova | Una compagnia tutta nuova | Arriva al finale senza Iolo, Shamino e Dupre. | sfide | no | tutte[finale, non(comp 2), non(comp 3), non(comp 4)] | |
| il_topo_che_salvo | Il topo che salvò due mondi | Arriva al finale con Sherry nella compagnia. | sfide | sì | tutte[finale, comp 9] | |
| pace_tra_i_popoli | Pace tra i popoli | Arriva al finale con Beh Lem nella compagnia. | sfide | no | tutte[finale, comp 164] | |
| senza_magia | Senza magia | Arriva al finale senza aver mai posseduto un libro di magia. | sfide | sì | tutte[finale, non(traguardo g_libro_magia)] (**NUOVO**) | §2.5 |
| onesto_fino_in_fondo | Onesto fino in fondo | Arriva al finale senza aver mai rubato. | sfide | no | tutte[finale, non(conteggio furti ≥ 1)] (**NUOVO**) | §2.6 |
| candido | Candido | Arriva al finale senza aver mai perso un punto di karma. | sfide | sì | tutte[finale, non(stat karma_perso ≥ 1)] (**NUOVA stat**) | §2.7 |
| un_fine_settimana | Un fine settimana a Britannia | Arriva al finale in meno di venti ore di gioco reale. | sfide | no | tutte[finale, non(stat secondi_di_gioco ≥ 72000)] | la sessione in corso si somma solo alla chiusura (`cronista.py:376`, `390`), quindi il conteggio è un po' generoso |
| la_mano_tesa | La mano tesa | Arriva al finale senza che la compagnia abbia ucciso un solo gargoyle. **Sperimentale.** | sfide | sì | tutte[finale, non(conteggio uccisioni/362 ≥ 1), non(conteggio uccisioni/363 ≥ 1)] (**NUOVO**) | non è verificato che si possa fare: va evitato ogni scontro con i gargoyle, anche all'arrivo |
| veterani | Veterani | La compagnia guadagna in tutto ventimila punti di esperienza. | crescita | no | stat esperienza_guadagnata ≥ 20000 | `cronista.py:299-302`; esistono 1 e 6400 |
| i_tre_moschettieri | I tre moschettieri | Porta Iolo, Shamino e Dupre all'ottavo livello. | crescita | no | tutte[liv_pers 2 ≥ 8, liv_pers 3 ≥ 8, liv_pers 4 ≥ 8] | partono dal livello 3 (§0); si sale solo meditando (`B093_Honesty.u6s:103-115`) |
| il_topo_guerriero | Il topo guerriero | Porta Sherry al terzo livello. | crescita | sì | liv_pers 9 ≥ 3 | Sherry parte dal livello 1 (OBJLIST 0xff1+9) |
| per_un_soffio | Per un soffio | Sopravvivi con appena qualche punto ferita. | crescita | sì | stat quasi_morto ≥ 1 (**NUOVA stat**) | §2.7 |

---

## 12. Meta (categoria `meta`)

| id | titolo | descrizione | segr. | condizione | fonte |
|---|---|---|---|---|---|
| di_nuovo_a_casa | Di nuovo a casa | Torna in Britannia dieci volte. | no | stat sessioni ≥ 10 | `cronista.py:412-416`; `g_primi_passi` chiede 1 |
| cittadino_onorario | Cittadino onorario | Torna in Britannia cinquanta volte. | no | stat sessioni ≥ 50 | come sopra |
| dieci_ore | Dieci ore | Gioca dieci ore. | no | stat secondi_di_gioco ≥ 36000 | `cronista.py:376`, `390` |
| cinquanta_ore | Cinquanta ore | Gioca cinquanta ore. | no | stat secondi_di_gioco ≥ 180000 | come sopra |
| cento_ore | Cento ore | Gioca cento ore. | no | stat secondi_di_gioco ≥ 360000 | come sopra |
| ancora_un_turno | Ancora un turno | Gioca quattro ore di fila. | no | stat sessione_max ≥ 14400 (**NUOVA stat**) | §2.7 |
| le_tre_del_mattino | Le tre del mattino | Sii ancora in viaggio alle tre di notte, ora di casa tua. | sì | stat notti_reali ≥ 1 (**NUOVA stat**) | §2.7 |
| una_stagione_in_britannia | Una stagione in Britannia | Resta in Britannia ottantaquattro giorni di gioco. | no | stat giorni ≥ 84 | `cronista.py:339-342`; esistono 7 e 28 |
| un_anno_in_britannia | Un anno in Britannia | Resta in Britannia un anno intero di gioco. | no | stat giorni ≥ 336 | come sopra (12 mesi di 28 giorni) |
| collezionista | Collezionista | Sblocca cinquanta traguardi. | no | traguardi ≥ 50 (**NUOVO**) | tabella `traguardi`, `cronista.py:55-56` |
| il_codex_dei_traguardi | Il Codex dei traguardi | Sblocca duecento traguardi. | no | traguardi ≥ 200 (**NUOVO**) | come sopra |
| il_ritorno_del_ritorno | Il ritorno del ritorno | Comincia una seconda partita. | no | sito partite ≥ 2 (**NUOVO**) | tabella `partite`, `cronista.py:51-52`, `147-152` |
| quaderno_dell_avatar | Il quaderno dell'Avatar | Scrivi dieci appunti nel Quaderno. | no | sito appunti ≥ 10 (**NUOVO**) | `web/api.php:34-40` |
| mappe_a_mano | Mappe disegnate a mano | Disegna cinque tracciati sulla Mappa. | no | sito disegni ≥ 5 (**NUOVO**) | `web/api.php:41-46` |
| il_cronista_instancabile | Il cronista instancabile | Riempi il diario con mille righe. | no | sito eventi ≥ 1000 (**NUOVO**) | tabella `eventi`, `cronista.py:53-54` |

---

## 13. Riepilogo

**Numero di proposte: 247**, di cui 47 segrete. Nessun id e nessun titolo coincide con i 147 esistenti
(controllo automatico su `catalogo.json` e `traguardi_generali.json`).

| Categoria | Traguardi | di cui segreti |
|---|---|---|
| esplorazione (§3) | 56 | 1 |
| bestiario (§4) | 33 | 3 |
| magia (§5) | 27 | 4 |
| incontri (§6) | 28 | 5 |
| virtù (§7) | 13 | 11 |
| economia (§8) | 12 | 0 |
| vita (§9) | 20 | 1 |
| curiosita (§10) | 17 | 4 |
| segreti (§10) | 9 | 9 |
| sfide (§11) | 13 | 6 |
| crescita (§11) | 4 | 2 |
| meta (§12) | 15 | 1 |

Tipi di condizione:

- **102** usano solo i tipi che `vero()` ha già: si possono aggiungere subito al catalogo;
- **72** chiedono solo estensioni del cronista (`profondita`, `punti`, `quantita`, `collezione`,
  `traguardo`, `traguardi`, `sito` e le statistiche del §2.7), su dati che già arrivano;
- **2** (`cavalca`) chiedono un campo in più in `live_state.cpp`;
- **71** dipendono dagli eventi del motore (`conteggio`, §2.6), cioè dal lavoro di telemetria
  (`telemetria_studio.md`).

---

## 14. Anomalie trovate nel codice esistente (file non toccati)

1. **`g_dungeon_tutti` non si può sbloccare.** Il traguardo chiede `dungeon_visitati ≥ 7`
   (`cronista.py:448`), ma Despise non è in `luoghi.json`. `genera_dati.py:259` cerca le coordinate con
   `[0-9a-f]+` e l'elenco del motore scrive Despise in maiuscolo: `teleport_dest = "16D 10a 0"`
   (`nuvie/core/events.cpp:2161-2162`). Rimedio: `re.I` nell'espressione (o `[0-9a-fA-F]`), poi rigenerare
   `luoghi.json`. Il punto è 365,266,0, ed è la grotta 365,265 della tabella del §3.1.
2. **Due traguardi con la stessa condizione.** `g_karma_alto` (`cronista.py:461`) e `karma_99`
   (`catalogo.json`) chiedono entrambi `karma_min 99`: uno dei due è di troppo.
3. **Categorie nuove senza nome.** `assets/traguardi.js:5-6` (`NOMI_CATEGORIA`) conosce solo nove
   categorie. Per quelle proposte qui (`esplorazione`, `bestiario`, `economia`, `vita`, `sfide`, `meta`) la
   pagina mostrerebbe la chiave grezza. Nomi proposti: Esplorazione, Bestiario, Economia, Vita quotidiana,
   Sfide, Meta.
5. **`tutte` di più `luogo` non è mai vero** se i luoghi sono lontani fra loro, perché `vero()` valuta un
   solo campione. Serve `punti` (§2.2).
6. **Il libro di magia del castello** (300,367,0) contiene, oltre ad Aiuto, incantesimi con numero 11, 14
   e 28, che non corrispondono a nessun `magic_init` (`magic.lua:466-554`). È un dato curioso dell'originale,
   da tenere presente se il sito elencherà gli incantesimi posseduti.
