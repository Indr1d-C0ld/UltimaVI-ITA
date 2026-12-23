# Critica dello studio sui traguardi

Oggetto: `studio/traguardi.md` (247 proposte). Ho verificato ogni proposta sul codice e sui dati reali. Dove
l'analista cita un fatto, l'ho ricontrollato; dove fa un calcolo (riempimento dei sotterranei, uova, flag,
tabelle dei maghi), l'ho rifatto da capo con script miei, senza usare i suoi file di lavoro.

**Attenzione alle righe citate.** Mentre lavoravo il progetto è stato modificato da un'altra sessione:
`cronista.py` (10:53, 15:13, 15:32), `live_state.cpp` (15:15, 15:34), `traguardi_generali.json` (15:14, 15:33),
`catalogo.json` (15:08), `traguardi.js` (15:18, 15:35). L'analista ha letto la versione del cronista di 508 righe
(quella delle 10:30, di cui resta copia in `scratchpad/revisione/smentita_next/cronista.py`). Qui cito sempre
**funzione e riga della versione delle 15:35**, che possono spostarsi ancora; i nomi di funzione restano validi.

---

## 0. Esito in breve

| Esito | Proposte |
|---|---|
| **Confermate** (fattibili come descritte, una volta applicate le correzioni ai tipi del §2) | **211** |
| Da correggere | 23 |
| Da scartare | 13 |
| Totale | 247 |

I problemi più gravi:

1. **Le uccisioni con la magia non avrebbero un autore.** Gli incantesimi chiamano `actor_hit(foe, dmg)` senza
   attaccante, quindi la regola «ramo mortale di `actor_hit`, se l'attaccante è in compagnia» le perde tutte (§2.6).
2. **Il karma si ferma a 99** (`player.cpp:241`, `init.lua:245-250`). Con 81 all'inizio, «Sentiero luminoso»
   (100 punti guadagnati) si ottiene solo dopo averne persi almeno 82 (§2.4).
3. **L'arpa non si può raccogliere** (peso 255) e nessuno la vende, quindi «Orchestra da viaggio» è impossibile.
5. **Due agganci sono sbagliati.** Il colore della pozione sta nel ramo `default`, che non viene mai eseguito
   (§2.8). Il conteggio degli incantesimi includerebbe anche quelli dei mostri (§2.7).
6. **Poca varietà nei sotterranei.** I 13 traguardi dei livelli intermedi sono tutti uguali. L'utente ha chiesto
   traguardi «molti e vari»: meglio mostrarli come barre di avanzamento e usare i fatti verificati sulle reti dei
   sotterranei per traguardi diversi (§5, §6).

---

## 1. Cosa ho verificato da capo

| Verifica | Esito | Come |
|---|---|---|
| Numeri di oggetto usati nelle proposte (armi, armature, cibi, reagenti, creature, veicoli) | **tutti giusti** | `core/u6_objects.h`; nomi italiani in `web/dati/nomi_oggetti.json` |
| Stato di una partita nuova (§0 dell'analista) | **giusto** | letto da `ul6/SAVEGAME/OBJLIST`: karma 81 (0x1bf9), timer e flag a zero, data 4/7/161 ore 8, compagnia 1-4 al livello 3, Sherry al livello 1; inventario letto dai blocchi `OBJBLK*`: 65+30+15 monete, 12 pepite, Libro delle Profezie, nessun 57/58 |
| Le 88 righe `SETF … 0` citate al §6 | **88 su 88 esatte** | analisi dei listati `src/converse` (con `mod/converse` al posto dell'originale) |
| 291 coppie accese, 188 usate, 11 libere con bit ≠ 0 | **giusto** | confronto tra le coppie accese dai listati e i flag del catalogo |
| Uova per specie del §4 (26 valori) | **26 su 26 esatti** | decodifica di `LZOBJBLK`/`LZDNGBLK` con `leggi_oggetti()` di `strumenti/genera_dati.py` |
| Incantesimi venduti dai quattro maghi | **giusto: 78, mancano Aiuto (7) e Armageddon (112)** | tabelle `DATA` in `A036_Xiao.u6s:433`, `A058_Nicodemus.u6s:450`, `A088_Horance.u6s:579`, `B029_Rudyom.u6s:385` |
| Parole di potere nei titoli (In Lor, Kal Lor, Vas Corp, Kal Xen Corp, Por Ort Wis, An Ort…) | **giuste** | tasti di `magic_init`, `magic.lua:476-552` |
| Libro di magia del castello (300,367,0) con Aiuto e le qualità 11, 14, 28 | **giusto** | contenuto del libro in `LZOBJBLK` |
| Libri 56-77 e 106-110: posizioni e titoli | **giusti** | `LZOBJBLK`/`LZDNGBLK` e `web/dati/libri.json` |
| Livelli raggiungibili a piedi da ogni ingresso (§3.1) | **identici ai miei** | rifatto con `MAP`/`CHUNKS` come `map.cpp:563-629`, passabilità `TILEFLAG` 0x2 (`tile_manager.cpp:405-416`), scale/buche/grotte come `use_ladder` ed `enter_dungeon` (`u6_usecode.cpp:479-507`, `2512-2560`). Reti comuni Wrong/Covetous e Despise/Heftimus/Buco degli Eroi, uova di drago nella rete di Destard, Ybarra in quella di Shame, tomba di Hawkins e covo di Phoenix non raggiungibili a piedi: tutto confermato |
| Regola del passo diagonale | la raggiungibilità a 4 vicini è quella giusta | il gioco blocca la diagonale solo se entrambi i lati sono bloccati (`player.cpp:352-356`) |
| Estremi dell'acqua in superficie (x 4-1012, y 3-1020) | **giusto** | tessere con bit 0x1 di `TILEFLAG` |
| Formula dell'esperienza (drago 73, demone 55…) | **giusta** | `actor.lua:1073-1078` |
| Traguardi esistenti | **146, non 147** | `g_karma_alto` è stato tolto: `traguardi_generali.json` ne ha 30, commento a `cronista.py:571` |
| Collisioni di id e titoli con i 146 esistenti e con i titoli delle 30 missioni | **nessuna** | confronto automatico |

---

## 2. Correzioni ai fondamenti (valgono per molte proposte)

### 2.1 Righe del cronista superate

Le citazioni dell'analista vanno aggiornate così (le prime colonne sono le sue):

| Oggetto | Citato | Oggi |
|---|---|---|
| `vero()` | `cronista.py:165-214` | `cronista.py:234` |
| passi | 255-259 | 386; ora **esclude i veicoli**, quindi `miglia_mare` e `miglia_cielo` sono complementari ai passi |
| portali | 262-271 | funzione `portale()`, 320 |
| `sbloccati` | 362 | 505 |
| morti | 293-295 | 422-443, con `morti_sessione` |
| riposi | 304-305 | 445 |
| giorni | 339-342 | 484-485 (`GIORNO_INIZIO`) |
| `secondi_di_gioco` | 376, 390 | `chiudi_sessione()`, 207-217 |
| sessioni | 412-416 | 546 |
| `PORTALI_ROSSI` | 42-46, «21 voci» | 49-53, **22 voci**; con l'esclusione di (307,352,0) (`portale()`) ne contano 21 |
| luogo appiccicato | 239-246, «raggio 40» | funzione `zona()` (298), `ZONA_CITTA, ZONA_LUOGO = 80, 20` (57) |
| `live_state`: campi | `live_state.cpp:114-130` | `live_state_update()`, formato a 137-141, `morti_sessione` a 138 |

### 2.2 Tipo `profondita` (§2.1 dell'analista)

L'idea è giusta. La traduzione `(x & 7) | (x >> 2 & 0xF8)` è quella di `use_ladder` (`u6_usecode.cpp:492-493`) e di
`enter_dungeon` (2553-2554). Servono quattro precisazioni.

1. **Azzerare la discesa a ogni caricamento.** Il cronista ha `caricato` (`cronista.py:357`). Senza azzerare,
   un salvataggio caricato dentro un altro sotterraneo alza il `prof_` del dungeon sbagliato.
2. **L'ingresso si può riconoscere dalla qualità della grotta.** È la stessa tabella che legge Shamino
   (`u6_dungeons`, `u6_usecode.cpp:67-89`, letta a 2532). Nei blocchi della mappa le qualità corrispondono ai nomi:
   Deceit 1 … Hythloth 7, Formicaio 13, Palude 14, Ragni 15, Ciclopi 16, Heftimus 17, Buco degli Eroi 18,
   Grotta dei Bucanieri 20 (564,594). Per il cronista resta però necessaria la tabella delle coordinate,
   perché lo stato non contiene gli oggetti.
3. **Voci mancanti nella tabella del §3.1.**
   - Le tre grotte gargoyle 67,42,5 · 188,42,5 · 108,218,5 (qualità 9-11, prefisso «shrine of», `u6_usecode.cpp:2535-2536`)
     portano a z 4 (`if (z < 5) z += 1; else z -= 1`, 2559-2562). Sotto ci sono i santuari veri, con leve,
     saracinesche e porte a 67,42,4 e 108,218,4.
   - Mancano anche due scale in discesa, con traduzione alla voce propria: 930,210,0 sull'Isola del Pugnale
     (→ 234,50,1) e 73,539,0 vicino a Skara Brae (→ 17,131,1). Hanno solo il livello 1.
4. **Il §3.1 vale a piedi.** La scialuppa si trasporta (`use_boat` accetta `USE_EVENT_GET`,
   `u6_object_types.h`) e naviga dove c'è acqua (`MOVETYPE_U6_WATER_LOW` chiede solo `is_water`,
   `u6_actor.cpp:594-597`). Con la scialuppa:
   - le Fogne arrivano al livello 4 e si collegano alla rete della Grotta dei Bucanieri;
   - si raggiunge il covo di Phoenix (116,66,3), passando per l'acqua a 92-93,74-75,2 (tessere 12 e 13);
   - anche la Grotta della Palude arriva al 4.

   Il covo di Phoenix quindi non è «un passaggio segreto non modellato», come ipotizza il §0: ci si arriva in
   barca. Gli altri sotterranei non cambiano.

### 2.3 Statistiche per differenza e caricamenti (§2.7 dell'analista)

`miglia_*`, `minuti_*`, `karma_perso/guadagnato/calo_max`, `oro_speso`, `naufragi` e `portali_*_distinti`
confrontano due campioni. Devono saltare il confronto quando `caricato` è vero (`cronista.py:357`), come già
fanno passi, portali e riposi.

`caricato` però non riconosce il caricamento di un salvataggio **più avanti nel tempo**: controlla solo
`0 < minuti(s) < minuti(p)`. Per `karma_calo_max` e `candido` conviene ignorare anche i cali che avvengono insieme
a un salto di posizione e di tempo (oltre 60 minuti di gioco, la stessa soglia di `portale()`).

### 2.4 `karma_guadagnato`: il tetto a 99

`Player::add_karma` e `player_add_karma` si fermano a 99 (`player.cpp:241`, `init.lua:245-250`). Partendo da 81,
un giocatore virtuoso vede al massimo 18 punti di aumento; oltre non si vede nulla. Due rimedi:

- **ScummVM**: contare alla fonte la somma chiesta, anche se il karma è già al massimo, in `player_add_karma`
  e nell'`ADDKARMA` dei dialoghi;
- **altrimenti**: riformulare il traguardo (vedi «Sentiero luminoso» al §4).

### 2.5 `minuti_notte`

Due problemi:

- con `z = 0` si è anche dentro gli edifici, quindi «all'aperto» non si può verificare;
- un riposo o un sonno notturno fa avanzare l'orologio di ore in un solo campione.

Vanno esclusi i campioni in cui cambia il contatore `riposo` e quelli con un salto di più di 60 minuti di gioco.
Il testo va cambiato in «in superficie».

### 2.6 Metrica `uccisioni`

**Il problema degli incantesimi.** Tutti i danni magici arrivano ad `actor_hit` senza attaccante, e
l'esperienza viene aggiunta a parte al lanciatore:

- `spell_take_fire_dmg`, `spell_kill_actor`, `spell_hit_actor` (`actor.lua:3591`, `3625`, `3652`);
- `lightning.lua:10`, `chain_bolt.lua:8` e `59`, `tremor.lua:24`, `magic_arrow.lua:13`;
- i venti magici (`magic.lua:408`).

Serve quindi il contesto d'attacco `g_tel` della telemetria (P3), con le correzioni di `critica_telemetria.md`:
una pila di contesti, e l'evento emesso solo nel ramo `actor_dead`, non nel ramo della nave che diventa zattera.

**La nave.** In nave attacca l'attore 0, che ha obj 412 (`actor.lua:1398`), e l'esperienza va all'attaccante
(`actor.lua:977`). Ne segue che l'evento deve considerare «in compagnia» l'attore 0 quando la compagnia è a bordo.

### 2.7 Metrica `incantesimi`

`magic_cast_spell` viene chiamata anche dai mostri che lanciano incantesimi (`actor.lua:1439`, con il mostro come
`caster`). Il giocatore invece la chiama con `caster` nil (`magic.lua:31`). Vanno contati solo i lanci con
`caster == nil` o con un lanciatore della compagnia. Questo riguarda `incantesimi_100`, `incantesimi_500`,
`la_fine_del_mondo`, `kal_xen_corp`, `due_gocce`, `por_ort_wis` e `mani_di_velluto`.

### 2.8 Metrica `pozioni`

Il colore si gestisce nei `case` di `u6_usecode.cpp:1613-1652`. La riga 1654 citata dall'analista è il ramo
`default`, che per i fotogrammi 0-7 non viene mai eseguito. L'evento va emesso prima dello `switch` (1613),
dopo il controllo su `party_num` (1610): una pozione non si può dare a chi non è in compagnia.

### 2.9 Il tipo `conteggio` non basta a esprimere le condizioni

Diverse condizioni del documento non si possono scrivere con il JSON del §2.6:

- `non_morti_10` e `gargoyle_20` sommano più specie;
- `buona_forchetta` somma due metriche;
- `arcobaleno` conta chiavi distinte.

Proposta: `{"tipo":"conteggio","metrica":"uccisioni","k1":[368,352],"min":10}`, poi `"metriche":[…]` e
`"distinte":8`. I conteggi vanno tenuti in memoria e non letti con una query al secondo (`critica_telemetria.md`, P17).

### 2.11 Tipo `sito`

- Il file è `privato/appunti/appunti.sqlite` (`api.php:13`), non `privato/appunti.sqlite`.
- Le tabelle `appunti` e `disegni` **non hanno la colonna `partita`** (`api.php:34-46`). Un traguardo per partita
  basato su di esse scatta subito in ogni partita nuova: sono traguardi di carriera (vedi lacuna L1).
- Il Quaderno va filtrato con `tipo = 'quaderno'` (`api.php:17`: `mappa`, `quaderno`, `diario`).
- Il cronista gira come l'utente che gioca e il file è di www-data con permessi 0644, quindi la sola lettura funziona.
  Va però fatta al più una volta al minuto, non a ogni giro.

### 2.12 «Il mondo non si fa il giro» vale per le navi, non è dimostrato per la mongolfiera

- **Navi**: si muovono solo sull'acqua (`u6_actor.cpp:584-597`, basta `is_water`), e le tessere di bordo 252-254
  non hanno il bit dell'acqua. Qui l'analista ha ragione.
- **Mongolfiera** (`MOVETYPE_U6_AIR_HIGH`): si ferma solo su `is_boundary` (`u6_actor.cpp:610-613`). Le tessere
  252-254 hanno `flags2` a zero (`TILEFLAG`) e quindi non sono confini (`tile_manager.cpp:432-435`). Le
  coordinate si avvolgono (`actor.cpp:479-480`). Il giro del mondo in mongolfiera va dunque **collaudato**,
  non escluso.

«Il bordo del mondo» resta valido così com'è.

### 2.13 Collezioni: «posseduto almeno una volta» invece di «insieme»

Il gioco consuma o toglie alcuni oggetti:

- Il Mago di Oz si consegna a Lord British e sparisce (missione `mago_di_oz`: `DELETE`, `A005_Lord_British.u6s:270-271`);
- il libro di Snilwit si vende a Dr. Cat (`B011_Dr__Cat.u6s:619`);
- cibi e reagenti si consumano.

Il cronista sa già ricordare gli oggetti visti una volta (`mem['oggetti']`, `cronista.py:475-481`). Un tipo
`posseduti` con memoria di (obj, qual) risolve `oltre_l_arcobaleno` e rende più giusti `topo_di_biblioteca`,
`buongustaio`, `arsenale`, `guardaroba` e `orchestra_da_viaggio`.

### 2.14 Anomalie del §14: com'è la situazione oggi

| N. | Anomalia | Oggi |
|---|---|---|
| 1 | Despise assente da `luoghi.json` | **risolta**: `genera_dati.py:277` accetta `[0-9a-fA-F]`, e `luoghi.json` ha 59 voci con Despise a 365,266,0 |
| 2 | `g_karma_alto` doppione di `karma_99` | **risolta**: tolto dal cronista (commento a `cronista.py:571`) e da `traguardi_generali.json` |
| 3 | `NOMI_CATEGORIA` conosce nove categorie | **ancora vera** (`assets/traguardi.js:5-6`) |
| 5 | `tutte` di più `luogo` | **ancora vera** |
| 6 | Qualità 11, 14, 28 nel libro del castello | **confermata** |

---

## 3. Proposte confermate (211)

Valgono come scritte, applicando dove indicato le correzioni del §2.

### 3.1 Sotterranei, ingresso e fondo (13)

`deceit_1`, `despise_1`, `destard_1`, `wrong_1`, `covetous_1`, `shame_1`, `hythloth_1`, `deceit_4`, `despise_3`,
`destard_4`, `wrong_4`, `covetous_4`, `hythloth_4`.

I livelli massimi coincidono con il mio riempimento (§1). Per Despise il fondo è davvero il 3, quindi la
«soglia da confermare» è confermata. Richiedono il §2.2.

### 3.2 Grotte, luoghi e viaggi (28)

| id | Prova principale / precisazione |
|---|---|
| `formicaio_fondo`, `ciclopi_fondo`, `ragni_fondo`, `bucanieri_fondo`, `cripte_fondo`, `biblioteca_fondo`, `stonegate_fondo`, `catacombe_sutek`, `buco_eroi` | livelli dal riempimento (4, 3, 2, 4, 4, 4, 4, 2, ≥1); citazione di Sutek esatta (`B030_Sutek.u6s:58`); libro 67 a 219,107,4 |
| `fogne_fondo` | valido così com'è («secondo livello»). Il suffisso «fondo» però inganna: in scialuppa si scende fino al 4 (§2.2) |
| `tre_fiamme` | bracieri 206 con qualità 1, 2, 3 a 891,445 · 154,219 · 547,940; testi in `holy_flame` (`u6_usecode.cpp:2974-2985`) |
| `tomba_dei_re`, `tempio_dei_re`, `isola_sutek`, `relitto`, `stonegate`, `danza_fatui` | coordinate del menu di teletrasporto (`events.cpp:2106`, `2108`, `2136`, `2138`, `2198`, `2202`); la Tomba dei Re è nella rete di Hythloth; i ciclopi Papà e Mamma (143, 144) stanno a 615,296 e 614,290. Tutti questi punti sono già in `luoghi.json`: una condizione «luogo già visitato» su `mem['luoghi']` sarebbe più semplice di `luogo` con raggio |
| `cartografo`, `ogni_angolo` | `luoghi.json` ha 59 voci; tra queste ci sono Phoenix (scialuppa), la Singolarità (mongolfiera) e la Spiritualità (Sfera), quindi 50 resta una soglia alta ma possibile |
| `passi_50000`, `passi_100000` | `cronista.py:386` |
| `lupo_di_mare`, `re_dei_venti`, `talpa` | richiedono il §2.3 |
| `rosa_dei_portali`, `otto_lune`, `pendolare_lunare` | `red_moongate_tbl` ha 22 destinazioni valide (`u6_usecode.cpp:96-123`, esclusi gli indici 0 e 12-14); il portale blu porta alla pietra scelta dalle fasi lunari (`u6_usecode.cpp:2625-2636`), quindi nel corso del mese si raggiungono tutte e otto |
| `bordo_del_mondo` | estremi dell'acqua giusti; citazione di Phoenix esatta (`B083_Phoenix.u6s:28`). Vedi §2.12 |

### 3.3 Bestiario (31)

`drago_1`, `draghi_10`, `draghetti_5`, `idra`, `demone`, `ciclope`, `mietitore`, `osservatore`, `senzatesta`,
`troll_3`, `non_morti_10`, `gargoyle_20`, `serpente_argento`, `corpser`, `melme_20`, `ragni_10`, `scorpione`,
`formiche_25`, `alligatore`, `mongbat`, `gremlin`, `mimic`, `pirati_10`, `maghi_3`, `cacciatore`, `tacche_100`,
`tacche_500`, `bestiario_completo`, `lumaca_acida`, `ratti_20`, `fuoco_fatuo`.

Tutte richiedono i §2.6 e §2.9. Le righe di `actor_tbl` e i riferimenti sono esatti:

- insetti dall'osservatore: `actor.lua:1190-1192`;
- divisione delle melme: 1111-1113;
- lumaca acida e gremlin: 888 e 919;
- il mimic ha obj 98 (`actor.lua:142`) e nasce da un uovo malvagio.

Due precisazioni:

- **`gargoyle_20`**: conta anche i gargoyle con nome, che sono attori permanenti con obj 362 o 363. Beh Lem
  (164) ha obj 363, Sin'Vraal (141) 362, e 165-177 sono 362 (`OBJLIST` 0x400).
- **`bestiario_completo`**: invece di «più di trenta» conviene scrivere il numero giusto: le uova generano
  50 specie diverse di `actor_tbl`, animali e persone compresi, e 41 sono ostili secondo la tabella.

### 3.4 Magia (23)

| id | Prova |
|---|---|
| `primo_incantesimo`, `cerchio_1`…`cerchio_8`, `ottanta_parole`, `kal_lor` | numerazione `(cerchio−1)·16+(n−1)` (`magic.lua:81`); tabelle dei maghi (§1); Aiuto solo nel libro del castello; prenderlo è un furto (`actor.lua:2282-2296`) |
| `vas_lor`, `quas_lor` | Luce 0x64 e Grande luce 0xff sul timer 0; Infravisione sul timer 1 (`light.lua:3`, `great_light.lua:3`, `infravision.lua:3`; indici in `init.lua:51-55`). Nessun altro codice tocca i timer 0 e 1 (`script.cpp:4137` è l'unico `set_timer` generico) |
| `otto_reagenti`, `bisaccia_del_mago`, `fulmini_e_fiamme` | 11 bacchette del fulmine e 8 del fuoco; `bisaccia_del_mago` richiede la quantità ricomposta (§2.14, n. 4) |
| `incantesimi_100`, `incantesimi_500`, `kal_xen_corp` (119), `due_gocce` (81), `por_ort_wis` (105), `mani_di_velluto` (70, −5 karma a `pickpocket.lua:20`) | richiedono il §2.7 |
| `sguardo_dall_alto` | `use_peer_gem` distrugge una gemma (`u6_usecode.cpp:2893-2911`) |

### 3.5 Incontri (28): tutti

`gente_di_minoc`, `gente_di_trinsic`, `gente_di_skara_brae`, `gente_di_magincia`, `gente_di_yew`,
`gente_del_covo`, `gente_di_serpents_hold`, `gente_dell_abbazia`, `banchine_di_jhelom`, `due_carovane`,
`capitana_thechu`, `il_custode`, `naufrago_del_sottosuolo`, `alla_gogna`, `mandrake`, `linda`, `rudyom`,
`sutek_il_pazzo`, `otto_compagni`, `vecchia_compagnia`, `guerrieri_del_destino`, `tutti_per_uno`,
`di_casa_a_origin`, `gargoyle_in_britannia`, `l_ambasciatore`, `topo_tra_i_gargoyle`, `strana_coppia`,
`censimento`.

Le prove:

- tutte le righe `SETF` sono esatte;
- i gruppi corrispondono alle posizioni in `personaggi.json`;
- anche i PNG che l'analista dà «già nel catalogo» (57, 59, 60, 89, 92, 94) hanno il loro `SETF` del bit 0
  (`A057:128`, `A059:19`, `A060:37`, `A089:13`, `A092:21`, `A094:23`);
- i `JOIN` sono 12 (più Dupre, Shamino e Iolo), quindi i compagni possibili sono 15;
- Clonazione ed Evocazione non aggiungono attori alla compagnia (`clone.lua`, `summon.lua:3`), quindi
  `compagni_diversi` non si gonfia;
- i PNG con nome e bit 0 accendibile sono 181, quindi la soglia 150 di `censimento` si può raggiungere.

Le citazioni nelle descrizioni sono giuste: Gorn (`B032_Gorn.u6s:14`), Sentri (`B087_Sentri.u6s:11`),
Ybarra che navigava con Hawkins sull'«Impero» (`B086_Ybarra.u6s:33`, tradotto così a `dialoghi.po:50244`),
Mandrake e le due carovane (`B081_Mandrake.u6s:267`).

Precisazioni:

- **`capitana_thechu`**: ci si arriva in scialuppa (§2.2).
- **`due_carovane`**: lascia fuori Taynith (136), che sta con la carovana di Yew (253,167,0) ma ha già il suo
  traguardo (`veggente_zingara`).
- **`linda`**: 333,323 è a una quarantina di caselle dal castello; «a nord di Britain» sarebbe più preciso.

### 3.6 Virtù e karma (11)

| id | Prova |
|---|---|
| `passo_falso`, `cammino_incerto` | karma iniziale 81; fasce `FASCE` (`cronista.py:35`) |
| `macchia_sull_anima` | specchio −10 (`actor.lua:1142-1143`); richiede il §2.3 |
| `mani_lunghe`, `al_ladro` | `actor.lua:2282-2296`: −1 karma solo in superficie; «Stop Thief!!!» con un PNG neutrale entro 6 caselle; guardie e −5 in `activate_city_guards` |
| `sette_anni` | come sopra |
| `niente_patti` | 60/1 acceso al rifiuto (`A060_Boskin.u6s:112`). Si spegne quando Boskin cede (`CLEARF`, riga 21), ma resta acceso abbastanza a lungo perché il cronista lo veda |
| `parola_non_data`, `niente_accordo` | 116/1 a `B017_Homer.u6s:242`, 116/2 a 219. Entrambi si spengono al dialogo successivo (18, 23), ma il cronista li vede prima |
| `otto_parole` | 8 campi di forza con qualità 0-7 (compreso 23,23,1); «Done!» in `use_rune` (`u6_usecode.cpp:711-760`) |
| `mai_piu` | `U6Actor::die` (`u6_actor.cpp:1436`); −5 karma a `actor.lua:1070` |

### 3.7 Economia (10)

`mille_monete`, `febbre_dell_oro`, `scrigno_di_gemme`, `una_flotta`, `arsenale`, `guardaroba`,
`panoplia_incantata`, `tre_anelli`, `arco_incantato`, `mantello_di_tempesta`.

Esemplari contati da me: elmo, scudo e armatura magici 5, 3 e 5; anelli 13, 9 e 23; archi magici 6, tutti tra
z 1 e z 4. Precisazioni:

- **`scrigno_di_gemme`**: le gemme sono 28 sulla mappa, 15 nei contenitori e 2 nelle uova, più fino a 20 dalla
  ricompensa di Lord British.
- **`mantello_di_tempesta`**: gli esemplari sono tre, non due. Uno è in un forziere a 233,131,0; uno è a terra a
  156,213,4, accanto alla tavola d'argento (155,213,4, `ricerca/revisione.md:231-232`); il terzo è nel
  cadavere a 180,211,4, insieme ai tre anelli e alle due bacchette.
- **`arsenale` e `guardaroba`**: meglio con «posseduti almeno una volta» (§2.13).

### 3.8 Vita quotidiana (17)

| id | Prova |
|---|---|
| `burro_fatto_in_casa` | zangole a 361,593 e 366,606 |
| `dolce_come_il_miele` | serve un vasetto vuoto (183): 10 sulla mappa e 3 nei contenitori |
| `acqua_di_pozzo` | 9 pozzi |
| `pescatore`, `buona_pesca` | pesce al 21% (`u6_usecode.cpp:1164`) |
| `buongustaio` | 18 cibi (`u6_object_types.h:123-140`) |
| `buona_forchetta` | richiede il §2.9 |
| `re_dell_osteria` | alcol fino a 255 (`player.h:106-108`) |
| `notti_all_addiaccio`, `figlio_della_strada` | `cronista.py:445` |
| `menestrello` | `play_instrument` |
| `in_sella`, `la_cavalleria` | obj 431 a `u6_usecode.cpp:2283-2288`; 7 uova con cavalli |
| `din_don`, `fuoco_alle_polveri`, `il_ventaglio_dei_venti` | 6 campane, 29 cannoni, 2 ventagli |
| `occhio_lungo` | il telescopio funziona solo sulla mappa (`usecode.lua:4-8`); 4 esemplari |

### 3.9 Curiosità e segreti (25)

`desiderio_esaudito`, `chi_cerca_trova`, `oro_nella_roccia`, `squit`, `eeek`, `cavalli_da_tavola`,
`specchio_specchio`, `lunga_vita_al_re`, `visioni_dolorose`, `frittata_di_drago`, `alito_da_non_morto`,
`la_guida_del_ranger`, `naufragio`, `le_ere_delle_tenebre`, `cronache_di_britannia`, `scaffale_di_casa_origin`,
`codici_dei_gargoyle`, `libro_dei_cerchi`, `topo_di_biblioteca`, `l_autore_e_il_suo_libro`, `firmato_iolo`,
`un_cavaliere_della_leggenda`, `favola_della_buonanotte`, `giornale_di_bordo`, `veleno_d_argento`.

Le prove:

- righe esatte: fontana 1404, pala 1292, 1334 e 1338, paperella 1425, Sherry 2249, Beh Lem 2252,
  specchio 2499, sfera di cristallo 1471, Lord British `actor.lua:1052-1053`;
- la paperella la regala Daros (`B085_Daros.u6s:57`), quindi esiste in gioco anche se non è sulla mappa;
- **`naufragio`**: funziona, perché `change_base_obj_n` cambia anche `obj_n` (`actor.h:478-481`,
  `u6_actor.cpp:447-451`);
- **`libro_dei_cerchi`**: il libro (130,47,5) è nel Tempio della Singolarità, che a piedi non si raggiunge da
  nessun ingresso né dai 4 portali rossi della Terra dei Gargoyle. Ci si arriva in mongolfiera: lo presuppone
  anche il traguardo esistente `sopra_le_montagne` (flag 200/0), e lo annota `revisione.md:233-234`.

### 3.10 Sfide e crescita (12)

| id | Prova |
|---|---|
| `nessun_sonno_eterno` | l'avvertenza su D1 è **superata**: `live_state.cpp` scrive `morti_sessione` (138) e il cronista lo usa (422-431) |
| `esempio_per_tutti`, `il_cammino_solitario`, `compagnia_tutta_nuova`, `il_topo_che_salvo`, `pace_tra_i_popoli`, `senza_magia`, `onesto_fino_in_fondo` | stato del finale da `live_state_ending` |
| `veterani` | `cronista.py:418` |
| `per_un_soffio` | `pf` e `pfmax` arrivano già in `vivo.json` (`live_state_update()`) |
| `i_tre_moschettieri` | al santuario si sceglie chi medita («Who will meditate?», `B093_Honesty.u6s:48-49`), fino all'ottavo livello (controllo a 104, soglia 6400 nella tabella `L006`, 125-126) |
| `il_topo_guerriero` | Sherry parte dal livello 1 |

### 3.11 Meta (13)

`di_nuovo_a_casa`, `cittadino_onorario`, `dieci_ore`, `cinquanta_ore`, `cento_ore`, `ancora_un_turno`,
`le_tre_del_mattino`, `una_stagione_in_britannia`, `un_anno_in_britannia`, `collezionista`,
`il_codex_dei_traguardi`, `il_ritorno_del_ritorno`, `il_cronista_instancabile`.

Sono tutte fattibili. Molte però avrebbero più senso come traguardi di carriera che come traguardi per partita
(lacuna L1).

---

## 4. Proposte da correggere (23)

| id | Problema (con prova) | Correzione |
|---|---|---|
| `shame_4` | La descrizione («dove un marinaio dell'Impero aspetta») rivela il traguardo **segreto** `naufrago_del_sottosuolo` (Ybarra, 185/0) | «Tocca il fondo di Shame, al quarto livello.» |
| `principi_gargoyle` | I punti z 5 (67,44 · 188,44 · 108,220) sono gli **ingressi**. I santuari sono a z 4, sotto le grotte di qualità 9-11 (§2.2). I punti sono già in `luoghi.json` | Condizione: discesa dalle tre grotte a z 4 (`profondita` esteso). Testo: «Scendi nei tre santuari dei principi gargoyle» |
| `serpente_marino` | Col cannone della nave l'uccisione va all'attore 0 (`actor.lua:977`, `1398`) | Regola «attore 0 a bordo = compagnia» |
| `calamaro` | Come sopra | Come sopra |
| `an_ort` | Il mantello mette 20 sul timer 13 quando lo si indossa (`u6_usecode.cpp:2946`), ma al turno dopo `advance_time` lo riporta a 1 (`actor.lua:2073-2075`), e il campione al secondo può non vederlo | Togliere il mantello dalla descrizione: «Lancia Nega magia.» |
| `la_fine_del_mondo` | «Nella nostra ScummVM chi lo lancia sopravvive» inganna: l'Avatar (1) e Lord British (5) sopravvivevano già nell'originale. La correzione riguarda il compagno che lo lancia da un bastone (`tools/README.md:163`, `armageddon.lua:3-12`). Tutti gli altri, compagni compresi, muoiono: la partita è rovinata | «Lancia Armageddon. Sopravvivono solo chi lo lancia e Lord British: fallo su un salvataggio di cui puoi fare a meno.» |
| `non_ancora` | `Actor::resurrect` scatta anche quando muore l'Avatar (i compagni caduti tornano con lui, `actor.lua:3734` → `Party::resurrect_dead_members`, `party.cpp:227-242`) e con Aiuto. La descrizione «con la magia o da un guaritore» è inesatta | Contare solo Resurrezione (117) e il guaritore (`converse_interpret.cpp:707`), oppure scrivere «Un compagno caduto torna in vita» |
| `arcobaleno` | Aggancio nel ramo sbagliato (§2.8); «8 chiavi diverse» non si può esprimere (§2.9) | Evento prima dello `switch` di `use_potion`; condizione `distinte: 8` |
| `redenzione` | «Dopo essere sceso sotto 40» fissa il genere dell'Avatar (regola di `ricerca/revisione.md:36-37`) | «Dopo che il karma è sceso sotto 40, riportalo al massimo.» |
| `sentiero_luminoso` | Impossibile per chi non perde karma: tetto a 99 (§2.4) | Somma alla fonte, compresa la parte oltre il tetto. Oppure: «Medita per la prima volta in quattro santuari», contando i +10 della prima meditazione (`ADDKARMA`, `B093_Honesty.u6s:86`) con la memoria dei bit 0 dei PNG 192-199 già visti accesi, come fa `pellegrino`: l'ottavo altare li spegne tutti (89-97) |
| `ricco_sfondato` | Il titolo è un aggettivo al maschile riferito al giocatore | Per esempio «Uno zaino d'oro» |
| `il_cliente_migliore` | La statistica conta ogni calo delle monete: posate, date, portate via da un compagno che se ne va. «Spendi» è inesatto | Spesa alla fonte (il `DELETE` di 88 nei dialoghi, P5 della telemetria). Oppure titolo e testo onesti: «Mani bucate: vedi calare la borsa di cinquemila monete in tutto» |
| `latte_appena_munto` | `una[conteggio latte, ogg 180]` vale anche senza mungere: basta raccogliere uno dei 6 secchi di latte sulla mappa | Condizione: solo `conteggio` |
| `orchestra_da_viaggio` | L'arpa (157) pesa 255, cioè si sposta ma non si raccoglie (pesi da `TILEFLAG`+0x1000, `obj_manager.cpp:130-141`; regola a 839-853), e nessuno la vende. Impossibile | «Porta con te flauto di Pan, liuto e xilofono» (lo xilofono pesa 100 e si raccoglie). Oppure: «Suona cinque strumenti diversi» (arpa, liuto, flauto, xilofono con `play_instrument`; clavicembalo con `use_harpsichord`) |
| `guardiano_della_notte` | Il riposo e il sonno contano come cammino; «all'aperto» non si può verificare (§2.5) | Escludere i riposi e i salti di tempo; «Resta in superficie dieci ore di gioco fra il tramonto e l'alba, senza dormire» |
| `oltre_l_arcobaleno` | Chiede di avere insieme Oz e Alice, ma la missione «Un libro per il re» fa consegnare Oz, che sparisce (`DELETE`, `A005_Lord_British.u6s:270-271`). Chi lo consegna prima di trovare Alice non lo sblocca più | Tipo «posseduti almeno una volta» (§2.13) |
| `una_stagione` | Nessuna prova che 84 giorni bastino. Il minuto di gioco avanza quando tutti hanno finito i punti movimento (`actor.lua:1920-1921`), ma non c'è una partita misurata | Tarare dopo la prima partita registrata, con i giorni al finale |
| `fulmineo` | Come sopra; in più il titolo è un aggettivo al maschile | Tarare; titolo «In un lampo» |
| `candido` | Il titolo è un aggettivo al maschile; la statistica richiede il §2.3 | Titolo «Anima candida», con l'aggettivo accordato a «anima»; esclusione dei caricamenti |
| `un_fine_settimana` | Al finale la sessione in corso non è ancora sommata: si somma solo alla chiusura (`chiudi_sessione`, `cronista.py:217`). L'analista lo nota ma lo accetta | Statistica derivata `secondi_totali = secondi_di_gioco + (ora − inizio_sessione)`, aggiornata a ogni giro |
| `la_mano_tesa` | Fattibilità non dimostrata, e ci sono ragioni concrete per dubitarne. Un uovo a 307,350,0 (qualità 2, malvagio) genera 3 gargoyle accanto al punto d'arrivo (307,352,0). Altre 7 uova con gargoyle presidiano i santuari, e la runa ne toglie una solo sciogliendo il campo (`remove_gargoyle_egg`, `u6_usecode.cpp:745`). Inoltre i compagni in combattimento attaccano da soli | Non pubblicarlo finché un collaudo non dimostra che si può fare |
| `quaderno_dell_avatar` | Percorso sbagliato; manca il filtro `tipo`; la tabella non ha `partita` (§2.11) | `privato/appunti/appunti.sqlite`, `tipo = 'quaderno'`, traguardo di carriera |
| `mappe_a_mano` | Come sopra | Come sopra, sulla tabella `disegni` |

---

## 5. Proposte da scartare (13)

`deceit_2`, `deceit_3`, `despise_2`, `destard_2`, `destard_3`, `wrong_2`, `wrong_3`, `covetous_2`, `covetous_3`,
`shame_2`, `shame_3`, `hythloth_2`, `hythloth_3`.

**Motivo.** Tecnicamente funzionano: i livelli sono confermati. Ma sono tredici varianti della stessa frase
(«Raggiungi il secondo/terzo livello di X»), e insieme a ingressi e fondi fanno 27 traguardi per una sola
meccanica. L'utente ha chiesto traguardi «molti e **vari**». La statistica `prof_<ingresso>` del §2.1 dà già
l'informazione: basta mostrarla come **barra di avanzamento** sulle carte di ingresso e fondo, come fa il Diario
con le missioni.

**Al loro posto**, a parità di numero, meglio traguardi che usano i fatti verificati sulle reti dei sotterranei
(lacuna L3).

---

## 6. Lacune importanti

**L1. Manca un livello di carriera cumulativo.** L'utente ha chiesto statistiche «di una partita o più di una,
in maniera cumulativa». I traguardi invece sono per partita: la tabella `traguardi` ha chiave `(partita,
traguardo)`, `cronista.py:66`. Le proposte del §12, e quelle su Quaderno e disegni, dovrebbero essere di
**carriera**: una sola volta, sommando tutte le partite. Mancano anche traguardi fra partite diverse, per esempio
«Due volte Avatar» (finale in due partite). Proposta:
righe con `partita = 0`, oppure una tabella `carriera`.

**L2. Semantica «almeno una volta»** per le collezioni (§2.13). È la correzione con più effetto: risolve un
traguardo impossibile e ne rende giusti altri cinque.

**L3. Traguardi vari che nascono dall'analisi della mappa** (tutti verificati da me):

- «Entrato da una parte, uscito dall'altra»: scendere da Wrong e risalire da Covetous, oppure da Despise alla
  Grotta di Heftimus o al Buco degli Eroi. Le reti sono comuni (§1); basta registrare l'ingresso della discesa e
  confrontarlo con quello della risalita.
- «Remi sotto Britain»: `veicolo = 414` con `z ≥ 1`. La scialuppa naviga nelle fogne (§2.2); il campo `veicolo`
  arriva già (`live_state.cpp:141`).
- «Il covo della capitana»: raggiungere 116,66,3 in scialuppa. Rafforza `capitana_thechu` anche dove il flag
  sfugge.
- «Ali sulla Terra dei Gargoyle»: `veicolo = 423` con `z = 5`.
- «Il giro del mondo in mongolfiera», solo dopo il collaudo del §2.12: salto di x o y da un bordo all'altro
  in volo.
- **Lune**: le fasi si calcolano da giorno e ora (`u6_usecode.cpp:2625-2636`, costanti in `nuvie_defs.h:100-101`),
  dati già presenti. Esempi: «Le otto fasi di Trammel» (attraversare un portale lunare in otto
  fasi diverse) o «Due lune nuove». Si collega all'extra già proposto «lune e portali lunari dal vivo».
- **Calendario**: «Un anno dopo», cioè essere in Britannia il 4 luglio 162 (campo `data`).
- **Usi non coperti**: sestante (`use_sextant`, `u6_usecode.cpp:2317`), barile di polvere
  (`use_powder_keg`, 2655), clavicembalo (`use_harpsichord`), manovella (`use_crank`), meridiana (`look_clock`).
  Nel motore non esistono usi per filatoio, telaio o macina (tabella `u6_object_types.h`), quindi i mestieri non
  si possono agganciare.

**L4. Spoiler.** Oltre a `shame_4`, altre descrizioni non segrete anticipano cose: `destard_4` (le uova di drago),
`hythloth_4` (la Terra dei Gargoyle). Il sito ha in programma un «livello di spoiler globale»: a ogni traguardo
serve un campo `spoiler` (0-2), non solo `segreto`.

**L5. Barre di avanzamento.** Le condizioni a soglia (`stat`, `quantita`, `conteggio`, `profondita`,
`collezione`) dovrebbero restituire anche «n su soglia», per disegnare la barra. Lo studio non ne parla.

**L6. Costo.** Con 146+247 condizioni valutate ogni secondo, `conteggio` e `sito` vanno tenuti in memoria o
aggiornati al più una volta al minuto.

**L8. Aiuti e sfruttamenti.** Il menu dei trucchi di Iolo (`A004_Iolo.u6s:108-120`, `ASSIGN` su EXP a 383) e il
corno d'argento (3 serpenti caotici da 91 punti di esperienza a ogni uso, `usecode.lua:41-63`) permettono di
gonfiare `tacche_*` e `veterani`. La partita va marcata «con aiuti», come suggerisce
`critica_telemetria.md` (P9), e il segno va mostrato anche sui traguardi.

**L9. Coerenza col glossario nei traguardi esistenti.** Il glossario rende «dungeon» con «sotterranei, segrete»
(`glossario.md:35`), e le proposte lo rispettano. Il traguardo esistente `g_dungeon_tutti` dice invece «grandi
dungeon» (`cronista.py:580`): conviene allinearlo.

---

## 7. Numeri rivisti

| | Studio | Dopo la critica |
|---|---|---|
| Proposte | 247 | 234 (13 scartate) |
| Traguardi esistenti | 147 | 146 |
