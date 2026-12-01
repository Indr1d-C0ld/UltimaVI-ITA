# F6 · Le due piccole missioni: il silenzio di Matt e le rune restituite

*8 ottobre 2026 · ricerca «MISSIONI», seconda stesura: sostituisce quella del 7 ottobre, già riassunta in
`mappa/studio/PROGETTO_F6.md` §3.1-§3.2.* Disegno completo, pronto da implementare, delle due missioni
approvate: **(15) il silenzio di Matt** e **(22) le rune restituite** (Onore e Compassione), con le
correzioni di `mappa/studio/critica_meccaniche.md` applicate.

**Che cosa cambia rispetto alla prima stesura.**

1. **Prove nel gioco** (sei scenari). La prima stesura non ne aveva fatte. Hanno deciso tre cose:
   - **nell'originale una runa dentro una borsa si «restituisce» senza muoversi.** `OBJINPARTY` la trova, ma `GIVE`
     dal portatore non la prende e non ne crea una copia: il dialogo diceva «la prende», dava il karma e
     accendeva il bit, e la runa restava al giocatore. Le bozze ora controllano con `HASOBJ` che la runa sia
     arrivata, e altrimenti chiedono di tirarla fuori dalla borsa (provato: §3.2). Lo stesso difetto tocca
     cinque consegne dell'originale (§3.2, D9);
   - **le chiavi di tre lettere funzionano nell'originale**: «pap» risponde a «papa», la «run» già tradotta risponde
     a «runa»;
   - **tutta la catena gira nell'originale**: Anya → Tiberius → Kenneth → Ariana → scena → ringraziamento e torta →
     Matt, e le due restituzioni con il riprestito. Karma e bit giusti, letti in memoria e nel salvataggio.
3. **Tre battute ritoccate** dopo averle lette nella pergamena dell'originale (la torta, §2.3), più le due nuove della
   runa nella borsa: **61 voci** nuove di `dialoghi.po` invece di 58.
4. **Le decisioni** portano accanto il numero che hanno in `PROGETTO_F6.md` §7; due sono nuove (D9, D10).

**Abbreviazioni.** `N:` = `scummvm-it/engines/ultima/nuvie/`; `L:` =
`scummvm-it/devtools/create_ultima/files/ultima6/scripts/`; `W:` = `mappa/web/`; `f6/` =
`mappa/studio/_lavoro/f6/`; `src/` e `mod/` sono `src/converse/` e `mod/converse/`; gli altri percorsi partono da `/data/claude/ultima6/`. I numeri di riga li
ho riletti oggi sui file. Le etichette `L150`, `L200`… sono quelle delle bozze (Appendice A): i numeri di
riga dei `mod/` nuovi si sapranno solo dopo l'implementazione. `personaggi.json` e `oggetti_0.json` sono su
una riga sola: cito l'attore o le coordinate.

Impegno come in `PROGETTO_F6.md:27`: **S** una sessione, **M** da due a quattro, **L** un lavoro lungo.

---

## 0. In sintesi

**Il silenzio di Matt** (Britain, cinque dialoghi, sei passi). Anya chiede all'Avatar una magia che ridia
l'udito al marito; ora il «sì» resta segnato e manda da **Tiberius**, che non ha incantesimi per ciò che si è
perso da bambini, ma ha visto Matt battere il piede al suono dei tamburi. Tiberius manda da **Kenneth**, che
svela il segreto del bardo (le mani sul legno del clavicembalo sentono ogni nota) e dice che deve suonare
**Ariana**. Ariana, timida, va incoraggiata. La sera, **fra le 19 e le 21, alla Taverna del Cinghiale Blu**,
nel dialogo di Ariana avviene la **scena**: lei suona 'Pietre' al clavicembalo di 383,402 con le mani del
padre sulla cassa. Poi Matt ringrazia a gesti, e Anya con una torta (con il controllo del peso). Karma +5
alla scena e +5 al ringraziamento, una volta ciascuno.

**Le rune restituite.** Con la runa nella compagnia, Lord Whitsaber (Onore) e Ariana (Compassione) chiedono
se l'Avatar ha finito e **la riprendono da chi la porta** (`OBJINPARTY` e `GIVE` dal portatore), **poi
controllano di averla davvero** (`HASOBJ`): nell'originale una runa dentro una borsa non si muove, e allora chiedono
di tirarla fuori. La tengono nel proprio zaino e **la riprestano** a richiesta, con il controllo del peso.
Karma +5 **una volta sola** per runa, come l'uovo di Shubin. Il passo `missione_avatar/otto_rune` e i
traguardi `g_rune_4`, `g_rune_8` diventano **«possedute almeno una volta»**, con la memoria `oggetti` del
cronista: le partite di prima non perdono nulla.

**Nel portale**: due missioni secondarie nuove (sei passi e due), otto indizi a tre livelli, quattro
traguardi nel catalogo, il passo `otto_rune` riscritto, due ritocchi piccoli al cronista. **Musica**: la
scena è raccontata; in ScummVM il clavicembalo potrebbe suonare davvero (D3).

**Costo complessivo: M.** Listati, traduzioni e JSON sono in bozza verificata, e l'originale è già collaudato per
le parti centrali. Restano il collaudo in ScummVM e le prove che mancano nell'originale (§8). **Decisioni**: dieci,
al §10, ciascuna con la raccomandazione per prima.

---

## 1. I fatti verificati

### 1.1 Le persone e dove sono

Agende da `W:dati/personaggi.json`, voce `agenda`: ora d'inizio, giorno, lavoro, x, y, z. Nomi dei lavori
da `N:actors/u6_work_types.h:59-62`: 0x8f = 143 girovagare, 0x90 = 144 lavoro, 0x91 = 145 sonno, 0x95 = 149
suonare il liuto. Il 146 e il 147 non hanno nome in Nuvie; dagli orari e dai luoghi sono tempo libero e pasti.

| Personaggio | Orari e posti | Note |
|---|---|---|
| Anya (15) | 8-1 al banco della taverna, 379,406 (144); 1-2 a casa, 364,419 (146); dalle 2 dorme, 355,420 | parla **solo al lavoro**: fuori dal 144 risponde «ho giusto un'ora per me» e chiude (`src/A015_Anya.u6s:9-15`) |
| Matt (14) | 8-1 alla taverna, 385,404 (144, in cucina); 1-2 a 364,421; dalle 2 dorme, 355,418 | sordomuto; il suo dialogo chiude sempre con `BYE` (`src/A014_Matt.u6s:6-14`) |
| Ariana (13) | 8-19 al Conservatorio, 290,394 (146); **19-21 alla taverna, 378,406 (144)**; dalle 21 dorme, 355,422 | porta la runa 243 (campo `porta`); il suo strumento è il clavicembalo (`src/A013_Ariana.u6s:27`) |
| Tiberius (26) | 9-18 in bottega, 362,364 (144); **18-21 a cena alla taverna, 385,407 (146)**; dalle 21 dorme, 355,362 | il 355,362 della scheda 15 è il letto (`critica_meccaniche.md:230-232`) |
| Kenneth (11) | 7-19 al Conservatorio, 289,394 (149); 19-21 al castello, 317,364 (147); dalle 21 dorme, 266,362 | maestro di Ariana (`mod/A011_Kenneth.u6s:53-56`) |
| Whitsaber (76) | 9-11 a 410,739, accanto al piedistallo della runa (411,739); 11-13 a 427,733 (147); 13-19 a 442,742; dalle 19 dorme, 402,739 | sindaco di Trinsic; porta il pezzo di mappa 401 |

- Chi dorme non parla: «No response» (`N:core/events.cpp:603-609`).
- **Il clavicembalo della taverna** è a **383,402,0** (oggetto 156, `W:dati/oggetti_0.json`), con le sedie a
  382,402 e 383,403. Un altro sta al Conservatorio, a 288,393, accanto ad Ariana; ma lì Matt non c'è.
- **Quando l'agenda cambia**, ScummVM dà al personaggio il lavoro «cammina verso l'agenda»
  (`N:actors/u6_actor.cpp:424-437`, riga 431) e quello dell'agenda solo all'arrivo (`u6_actor.cpp:899-902`).
  Il dialogo legge il lavoro nella variabile 32 (`N:core/converse.cpp:254`, `N:core/converse.h:72`). Nel
  originale, alle 19:03, Ariana dava ancora il promemoria e non la scena: anche lì il 144 arriva
  dopo il cambio d'agenda. Che arrivi proprio all'arrivo alla taverna non l'ho visto, ma è ciò su cui Anya
  conta da sempre (`src/A015_Anya.u6s:9`).
- Un dialogo **non sa dove sia un altro personaggio**: `NPCNEARBY` guarda entro 5 caselle da quello con cui
  si parla (`N:core/converse_interpret.cpp:1115-1119`; `N:actors/actor.cpp:125-130`; soglia 5 in
  `N:actors/actor.h:329`). Matt (385,404) è a 7 caselle dal posto serale di Ariana (378,406). Non lo uso: la
  scena si fida dell'agenda, perché Matt lavora alla taverna dalle 8 all'una.

### 1.2 I bit di dialogo

Ho cercato ogni `FLAG`, `SETF` e `CLEARF` di questi sei personaggi in **tutti** i 200 listati di `src/` e
nei 22 di `mod/`, anche quelli scritti da un altro personaggio (Anya che spegne il bit 5 di Ariana).
Script: `scratchpad/f6/missioni/bit.py`. Ho guardato anche le condizioni di `W:dati/catalogo.json`,
`traguardi_nuovi.json`, `traguardi_generali.json` e `indizi.json`, il Lua di Ultima VI e il C++. L'unico
accesso con il personaggio in una variabile è il menu di prova di Iolo (`src/A004_Iolo.u6s:187-203`; in
ScummVM `L:common/common.lua:251-275`), che tocca qualunque bit per scelta di chi gioca.

| Personaggio | Bit usati oggi | Presi da queste missioni | Presi da altre proposte F6 | Liberi dopo |
|---|---|---|---|---|
| Anya 15 | 0, conversazione già fatta (`src/A015_Anya.u6s:92`, `121`, `128`); catalogo: `volti_di_britain` | **1** promessa, **2** Tiberius ha parlato, **3** Kenneth ha parlato, **4** ringraziamento (+5), **5** torta data | **6**, reazioni R09/R10 (`f6/reazioni.md` §5, §7) | 7 |
| Ariana 13 | 0 conosciuta (`A013:8`, `14`); 4 promessa (`75-77`); 5 permesso non ancora dato (`103`, `116`; `A015:83`, `150`); 6 runa data (`82`, `120`); 7 runa chiesta (`5`, `102`, `119`; `A015:80`); catalogo: `conservatorio`, `runa_compassione/*`, `promessa_ariana`, `permesso_onesto`, `bugia_ariana` | **1** suonerà per il padre; **2** runa riportata almeno una volta (+5) | nessuno (R01 legge il 6) | 3 |
| Matt 14 | 0, solo con Dupre nella compagnia (`src/A014_Matt.u6s:7-12`); catalogo: `volti_di_britain` | **1** la scena è avvenuta; la scena accende anche il bit **0** (D4) | — | 2-7 |
| Whitsaber 76 | 0 (`A076:13`, `24`); 2 passato da pirata (`7`, `42`, `77`, `94`); 3 mappa data (`38`, `129`); catalogo: `mappa_strappata/whitsaber`, `pezzo_401`; `traguardi_nuovi.json`: `gente_di_trinsic` (bit 0) | **4** runa riportata almeno una volta (+5) | nessuno; R01 legge il 4 (`f6/reazioni.md` §5, «R01, la condizione per intero») | 1, 5-7 |
| Tiberius 26 | 0 (`src/A026_Tiberius.u6s:40`) | nessuno: scrive il bit 2 di Anya | — | 1-7 |
| Kenneth 11 | 0 (`mod/A011_Kenneth.u6s:9`) | nessuno: scrive il bit 3 di Anya | — | 1-7 |

Nel Lua di Ultima VI l'unico bit scritto è il 7 di Quenton, da Seduta spiritica
(`L:u6/magic/circle_05/seance.lua:7`); nel C++ l'unico letto è il 5 di Lord British, per la Sfera
(`N:usecode/u6_usecode.cpp:1196`). La tabella unica della F6 è `PROGETTO_F6.md:124-164`, e coincide con questa.

### 1.3 Il motore dei dialoghi: le regole che servono

| Regola | Fonte in ScummVM |
|---|---|
| `OBJINPARTY obj qual` restituisce **chi** della compagnia ha l'oggetto, oppure 32769 | `N:core/converse_interpret.cpp:1073-1087`; `N:core/party.cpp:508-517`, `538-545` |
| `GIVE obj qual da a` toglie un pezzo a «da» e ne crea uno in «a» | `converse_interpret.cpp:703-720`: toglie anche da una borsa (`N:actors/actor.cpp:746-764`, `841-858`) e crea **comunque**, anche se «da» non l'aveva |
| `HASOBJ png obj qual` (qualità 0 = qualunque); `d3:235` è il personaggio che parla (`converse_interpret.cpp:1263`) | `converse_interpret.cpp:991-998` |
| `CANCARRY png` = (peso massimo − portato) × 10, da confrontare con `WEIGHT obj n`; vuole un numero d'attore vero, non `d3:235` | `converse_interpret.cpp:969-983` |
| `NEW png obj qual n` crea l'oggetto nello zaino | `converse_interpret.cpp:687-689` |
| `ADDKARMA`, `SUBKARMA`; il karma si ferma a 99 | `converse_interpret.cpp:721-738`; `N:core/player.cpp:241-243` |
| variabile 32 = lavoro del personaggio, 20 = karma; le variabili partono da 0 | `N:core/converse.cpp:239-254` |
| `JUMP` chiude ogni `IF` aperto; **niente `IF` annidati** | `converse_interpret.cpp:664-670`, `231-249` |
| risposta vuota `KEYWORDS "y"`, `ANSWER`, `ENDANSWER` e il seguito dopo | — |
| parole chiave: ScummVM vuole la chiave intera come inizio dell'input; l'originale guarda le prime quattro lettere | `converse_interpret.cpp:1270-1300`; `tools/README.md:58-61`; `mappa/manuale/motori.json:89-90` |

Regola che ne discende, per tutte le bozze della F6 che prendono un oggetto da chi lo porta: **dopo il
`GIVE`, controllare con `HASOBJ` che l'oggetto sia arrivato, prima di dare karma o accendere bit.** Va
aggiunta a `PROGETTO_F6.md` §2.2, regola 2 (oggi `PROGETTO_F6.md:109`), che chiede solo di prendere dal
portatore. *Nota del 9/10/2026: superata dalla F6.0b. La regola 2 di `PROGETTO_F6.md` §2.2 è diventata `DELETE` dal portatore, controllo e `NEW` per gli oggetti con qualità 0; la forma `GIVE` più `HASOBJ` resta solo dove è già scritta così. Così sono scritti i listati della F6.1.*

### 1.4 Le rune nel motore

- Una runa serve **solo a sciogliere il campo di forza del suo santuario**: «Usa», il mantra giusto, accanto
  al campo (`N:usecode/u6_usecode.cpp:836-890`, mantra a riga 837). Il campo sciolto è tolto dalla mappa e
  non torna (`remove_obj_from_map`, riga 872).
- Il finale vuole le otto **pietre lunari** nel Cubo e le due lenti a posto, non le rune (`use_vortex_cube`,
  `u6_usecode.cpp:910-972`; `moonstone_check` a 918 e 944). Gli altari e la Singolarità non controllano le
  rune (nessun `OBJINPARTY` o `HASOBJ` di 242-249 in `src/B093`-`B101`). È la ricostruzione di Nuvie: per il
  originale è **da confermare**, ma il rischio è nullo, perché chi restituisce una runa se la fa ridare quando vuole.
- La Runa dell'Onore sul piedistallo (411,739,0) si può prendere senza furto, stato 0x01
  (`critica_meccaniche.md:315-317`; `W:dati/indizi.json`, `runa_onore/runa`). Un dialogo non può rimetterla
  sul piedistallo: **Whitsaber la tiene nello zaino** e lo dice. Se il giocatore la rimette da sé sul
  piedistallo, Whitsaber risponde come nell'originale («è sul piedistallo», `src/A076_Whitsaber.u6s:63`), che
  torna vero.
- Altri parlano delle rune: Lord British rimanda ai capi delle città (`src/A005_Lord_British.u6s:162-164`),
  Tholden spiega dove sono (`src/A008_Tholden.u6s:26-28`), Kenneth e Nan conoscono quella della Compassione
  (`mod/A011_Kenneth.u6s:41-52`; `src/A012_Nan.u6s:44`, `50-52`), Ahrmaand spiega come usarla
  (`src/B028_Ahrmaand.u6s:59-61`). **Nessuno va toccato**: dopo una restituzione dicono ancora cose vere.
  Lord British resta com'è nelle missioni; lo toccano solo le reazioni (R01-R03).
- **Selganor** «presta» la Runa del Sacrificio («I'd be glad to loan you the rune», «I already loaned you
  the rune», `src/A064_Selganor.u6s:49-55`) ma nessuno la riprende: è un terzo candidato naturale, fuori dalla
  proposta approvata (D10).

### 1.5 Il cronista: oggetti avuti e condizioni

- La condizione **`posseduti`** («posseduti almeno una volta») esiste (`mappa/cronista.py:2223-2225`,
  `posseduti_n` a `2245-2254`, barra d'avanzamento a `2388-2390`). Ma la memoria `posseduti` registra solo gli
  oggetti che **un traguardo** chiede: `raccogli_condizioni()` guarda i traguardi e non i passi delle missioni
  (`2256-2280`), e la riempie solo da quando la condizione esiste (`2880-2887`).
- La memoria **`oggetti`** registra invece da sempre gli oggetti chiave, rune comprese (`OGGETTI_CHIAVE`,
  `cronista.py:218`; aggiornata a `2752-2760`, anche sui caricamenti), e la sala delle rune della pagina
  Traguardi la usa già (`W:traguardi.php:8-14`, decisione D15 della F5).
- Oggi `missione_avatar/otto_rune` è `oggetti` 242-249 `min 8`, cioè **tutte insieme nello zaino**
  (`W:dati/catalogo.json:23-41`), come `g_rune_4` e `g_rune_8` (`cronista.py:3698-3699`,
  `W:dati/traguardi_generali.json:342-385`). Con le rune restituibili, chi riporta presto la Runa dell'Onore
  non li vedrebbe mai (`critica_meccaniche.md:307-314`).
- I passi delle missioni sono **monotoni**: una volta scritti in `passi` restano (`cronista.py:2972-2980`).
  Le missioni `runa_onore` e `runa_compassione` restano quindi compiute dopo una restituzione.
- Una missione secondaria compare fra le aperte **appena uno qualunque dei suoi passi è fatto**
  (`cronista.py:3328-3349`), e il passo proposto è il primo non fatto, nell'ordine del catalogo.
- Il diario scrive «Conosci …» quando il bit 0 di un abitante si accende (`cronista.py:2726-2740`) e una riga
  quando il karma cambia fascia (`2724-2725`).

Le due modifiche proposte (§3.4, Appendice D) le ho provate su un oggetto finto, senza toccare il progetto
(`scratchpad/f6/missioni/prova_cronista.py`): con il catalogo nuovo, `raccogli_condizioni()` oggi non mette
le rune fra gli oggetti da ricordare, con la modifica sì; una partita di prima della F6 con le otto rune nella
memoria `oggetti` passa da 0/8 a 8/8, una con metà rune in `posseduti` e metà in `oggetti` da 3/8 a 8/8.

### 1.6 Quanto si allungano i dialoghi

Misure dalla build di prova (`scratchpad/f6/missioni/build_prova.py`)..

| Dialogo | Build di oggi | Con queste missioni | Build inglese | Con anche le reazioni |
|---|---|---|---|---|
| A015 Anya | 5145 | **6374** | 6154 | circa 6771 (R09/R10, +397, `f6/reazioni.md` §8) |
| A013 Ariana | 2698 | 5478 | 5161 | uguale |
| A026 Tiberius | 3371 | 4082 | 3788 | uguale |
| A076 Whitsaber | 2487 | 3450 | 3191 | uguale |
| A011 Kenneth | 1728 | 2322 | 2158 | uguale |
| A014 Matt | 476 | 644 | 638 | uguale |
| *riferimento:* A083 Gideon, il più lungo | 8235 | 8235 | — | 8400 |

Il più lungo dei sei, Anya, resta a più di 3400 byte dal limite anche con le reazioni. `CONVERSE.A` passa da
179010 a 182635 byte.

### 1.7 La musica

- In ScummVM gli strumenti suonano dalla F5.7: `play_instrument` → `SoundManager::playInstrumentNote`, note in
  coda, al massimo 15 (`N:usecode/u6_usecode.cpp:1669-1686`; `N:sound/sound_manager.cpp:869-884`, il tetto a
  880); il clavicembalo passa per `use_harpsichord` (`u6_usecode.cpp:3242-3247`).
- `mappa/LEGGIMI.md:158-159`;
  `PROGETTO_F5.md:1162`).
- Un dialogo non sa suonare in nessuno. Quindi la scena è **raccontata**, uguale nell'originale e in
  ScummVM. L'alternativa ScummVM, il clavicembalo che suona davvero 'Pietre' durante la scena, è la D3. Il
  giocatore può comunque suonarla da sé su quel clavicembalo, in ScummVM: 678987 8767653, le cifre che chiede
  Selganor (`src/A064_Selganor.u6s:150-157`).

## 2. Missione A: il silenzio di Matt

### 2.1 Il flusso

| Passo | Chi, quando | Che cosa succede | Stato | Karma |
|---|---|---|---|---|
| 1 promessa | Anya, al lavoro (8-1) | «marito/Matt» → «desiderio/sordo/silenzio» → «ci proverete?» **sì**: «Oh, grazie!» come oggi, e in più: Tiberius cura Matt da quando era ragazzo; di giorno in bottega qui a nord, la sera cena da noi | bit 1 di Anya | — (il **no** resta −5, ripetibile, come nell'originale: `src/A015_Anya.u6s:157-162`) |
| 2 tiberius | Tiberius, sveglio (9-21: in bottega e la sera alla taverna) | parole **hear, deaf, matt** (it. udit, sord, sent, orec, matt): con il bit 1 di Anya, «ho provato ogni incantesimo; nessuno del Compendio restituisce ciò che si è perso da bambini. Eppure alla fiera l'ho visto battere il piede al ritmo dei tamburi… Chiedete ai bardi: Kenneth». Senza il bit 1, una riga su Matt e basta | bit 2 di Anya | — |
| 3 kenneth | Kenneth, sveglio (7-21) | parole **matt, deaf, hear** (it. matt, sord, udit, sent, orec): con il bit 2 di Anya, il segreto del bardo (ogni nota è un fremito; le mani sulla cassa del clavicembalo) e «deve suonare @Ariana». Senza: «non manca a un concerto della figlia, le guarda le mani…» | bit 3 di Anya | — |
| 4 coraggio | Ariana, sveglia (8-21) | **da sé, appena saluta** (bit 3 di Anya e bit 1 di Matt spento), o con **papa, fath, dad, matt** (it. pap, padr, matt): «Il maestro Kenneth mi ha detto… E se sbaglio? Pensate davvero che ce la farò?» **sì** → «Lo farò». **no** → «Forse quando sarò più grande», senza penalità; lo richiede al saluto dopo | bit 1 di Ariana | — |
| 5 musica | Ariana **al lavoro alla taverna (144), dalle 19 alle 21**; se il sì arriva lì, subito | la scena (§2.3): Ariana porta il padre al clavicembalo, gli posa le mani sulla cassa, suona 'Pietre'; Matt sente, si inginocchia e la abbraccia; Anya piange dietro il banco; Matt vi fa un segno di grazie. Prima, o mentre cammina: «Non dimenticatevelo: stasera alla taverna suono per papà!» | bit 1 e bit 0 di Matt | **+5** |
| 6 grazie | Anya, al lavoro | al saluto: «L'ho visto… Non avete trovato un incantesimo. Avete trovato qualcosa di meglio. E vi ho preparato una torta.» La torta (131) all'Avatar se la può portare; se no la tiene da parte e la dà alla visita dopo | bit 4 di Anya (bit 5 a torta data) | **+5** |

Dopo la scena: **Matt** ringrazia a gesti (batte sul tavolo qualche nota, mano sul cuore); **Anya**, a
«marito» e «desiderio», non dice più «non accadrà mai» ma racconta di Matt che batte le melodie della figlia
sui tavoli; con la promessa fatta e la scena non ancora avvenuta, «desiderio» non ripete la domanda («State
ancora cercando…»); **Ariana**, a «papà», racconta lo stesso dal suo lato. Se l'Avatar le aveva promesso di
tornare ad ascoltarla (bit 4, l'originale), dopo la scena aggiunge: «E mi avete sentita anche voi, come avevate
promesso. Adesso sono un po' più grande, vero?».

### 2.2 Casi limite, risolti nelle bozze

- **La richiesta del permesso per la runa** (bit 7 di Ariana) apre ogni suo dialogo con la domanda `L004`,
  che nell'originale torna al ciclo `L001` (`src/A013_Ariana.u6s:5-7`, `106-127`): la scena resterebbe
  bloccata finché la runa non è data. Ora `L004` e il primo saluto proseguono a `L150`, il controllo della F6.
- **Ariana in cammino verso la taverna** (dopo le 19, lavoro non ancora 144): riceve il promemoria, non la
  scena (prova E). Alla visita dopo, arrivata, la scena.
- **La torta e il peso**: il ringraziamento (bit 4, +5) avviene comunque; la torta solo se l'Avatar la può
  portare (`CANCARRY` dell'attore 1, come la vendita a `src/A015_Anya.u6s:289`). Se no resta «tenuta da
  parte» (bit 4 senza bit 5) e Anya la dà al saluto successivo.
- **L'ordine dei passi**: ogni dialogo agisce solo con il bit del passo prima, così il catalogo resta lineare.
  Chi va da Kenneth prima che da Tiberius riceve la riga generica, che già parla di mani.
- **Partite già avviate**: il «sì» detto ad Anya prima della F6 non era registrato; basta richiederle
  «desiderio». Le build nuove non toccano i salvataggi (F5.0): i bit stanno nella partita, i dialoghi nei file
  del gioco.
- **Matt morto** (ucciso dal giocatore): la scena lo racconterebbe lo stesso. Un dialogo non può saperlo in
  modo affidabile (§1.1, `NPCNEARBY`); caso trascurabile, fra i rischi.

### 2.3 Le battute

Testi in inglese arcaico nei listati, come Origin. Ariana, bambina, dice *you*, come nell'originale. Le
proposte di traduzione sono al «voi» del glossario (`traduzione/glossario.md:5-12`), senza participi che
fissino il genere dell'Avatar. **Le 61 voci, inglese e italiano, sono nell'Appendice B**; qui la scena, che è
il cuore della missione, così come si legge nell'originale (prova C).

```
EN Ariana takes her father by the hand and leads him to the old harpsichord in the corner. She lays
   his palms flat upon its wooden case, and sits down to play.
IT Ariana prende il padre per mano e lo porta al vecchio clavicembalo nell'angolo. Gli posa i palmi
   aperti sulla cassa di legno, poi si siede a suonare.
EN She plays 'Stones', the first song every bard learns: slowly at first, then sure and bright.
IT Suona 'Pietre', la prima canzone che ogni bardo impara: piano, all'inizio, poi sicura e limpida.
EN For a long moment Matt's face does not change. Then his fingers tremble against the wood, and
   his lips part.
IT Per un lungo istante il volto di Matt resta immobile. Poi le sue dita tremano sul legno, e le
   labbra gli si schiudono.
EN He closes his eyes. His foot begins to tap, out of time at first, then with every note.
IT Chiude gli occhi. Il piede comincia a battere, prima fuori tempo, poi a ogni nota.
EN When the last note fades, Matt kneels and folds his daughter in his arms. Behind the bar, Anya
   stands with a tray forgotten in her hands, weeping.
IT Quando l'ultima nota si spegne, Matt si inginocchia e stringe a sé la figlia. Dietro il banco
   Anya è rimasta con un vassoio dimenticato fra le mani, e piange.
EN Matt looks up at you. He touches his heart, then the harpsichord, then raises his open hand to
   you: a sign even you can understand.
IT Matt alza gli occhi su di voi. Si tocca il cuore, poi il clavicembalo, poi vi tende la mano
   aperta: un segno che capite anche voi.
EN Ariana wipes her eyes and grins at you. "He felt it! He felt my music!"
IT Ariana si asciuga gli occhi e vi sorride. "L'ha sentita! Ha sentito la mia musica!"
```

Il titolo del brano è scritto come nelle battute di Gwenno e Selganor, fra apici: 'Pietre'
(`traduzione/dialoghi.po:434`, `16735`).

**Ritocchi di questa stesura**, dopo la lettura nell'originale: Anya non ripete più «vi ho preparato una torta»
quando l'aveva tenuta da parte (la frase sta ora nel ringraziamento, e il rifiuto per il peso dice solo «Ma
non riuscireste a portarla!»); la torta tenuta da parte non è più «ancora calda di forno»; Ariana non dice
«again» due volte nel riprestito.

### 2.4 Le modifiche ai listati

Cinque listati nuovi o ritoccati, tutti in bozza completa nell'Appendice A (diff contro il listato di oggi:
`src/` per Anya, Ariana, Matt, Tiberius; `mod/` per Kenneth, che c'è già). Verifiche: rilettura uguale con
`u6conv.structure` (come fa il builder, `tools/u6it.py:466-470`), nessun `IF` annidato
(`scratchpad/f6/missioni/controlla.py`), build di prova senza avvisi, `tools/qa.py` con 0 errori.

| Listato | Che cosa cambia |
|---|---|
| `mod/converse/A015_Anya.u6s` (nuovo) | `L000`: prima del saluto il ringraziamento (`L230`) e la torta tenuta da parte (`L235`-`L236`); «husb,matt» e «acci,deaf,dumb,wish,sile»: dopo la scena `L220`, con la promessa `L221`; `L005` «y»: `SETF` 1 e le due righe su Tiberius |
| `mod/converse/A026_Tiberius.u6s` (nuovo) | blocco **hear,deaf,matt** in testa al ciclo `L000`, dopo il controllo dei cadaveri (`src/A026_Tiberius.u6s:7-11`) e prima di «heal» e delle chiavi italiane corte «si», «no»; `L100` in fondo |
| `mod/converse/A011_Kenneth.u6s` (esiste) | blocco **matt,deaf,hear** in testa al ciclo; `L100` in fondo |
| `mod/converse/A013_Ariana.u6s` (nuovo) | `L150` dopo il saluto (anche da `L004`); `L200`-`L211` incoraggiamento e scena; `L250` per «papa,fath,dad,matt»; e le parti delle rune (§3) |
| `mod/converse/A014_Matt.u6s` (nuovo) | in testa: con il bit 1, `L100` (ringraziamento a gesti) e `BYE` |

### 2.5 Parole chiave

Tutte di al più 4 caratteri, senza accenti (`tools/qa.py` li rifiuta), messe in testa alla lista dove serve
per non essere prese da chiavi più corte. Ho confrontato le chiavi nuove con tutte quelle italiane già in
`dialoghi.po` per questi sei personaggi: nessuna collisione.

| Personaggio | Inglese (listato) | Italiano (`.po`) | Controlli |
|---|---|---|---|
| Kenneth | matt,deaf,hear | matt,sord,udit,sent,orec,deaf,hear | «matt» contro «mant» e «mu»: diverse; provato «sentire» (prova D) |
| Ariana | retu | rest,ripo,rend,retu | come la «rest,ripo» di Naxatilor (`traduzione/bug_originali.md:63`) |
| Whitsaber | retu | rest,ripo,rend,retu | provati «restituire» e «rendere» (prova B) |

Anya e Matt non hanno chiavi nuove: Anya usa le sue, Matt non ha domande.

### 2.6 Oggetti e karma

- **La torta** (131) all'Avatar con `NEW d3:1 … d3:131 …` dopo `IF d3:1 CANCARRY d3:131 d3:1 WEIGHT LT`
  (il controllo della vendita, `src/A015_Anya.u6s:289`, `296`). Gratis.
- **Karma**: +5 alla scena (Ariana) e +5 al ringraziamento (Anya), una volta ciascuno, perché legati a bit che
  non si spengono: **10 in tutto**, come Quenton (`mod/A091_Quenton.u6s:126`) e come la promessa ad Ariana
  (`src/A013_Ariana.u6s:76`). Alternative alla D2.
- Nessun oggetto preso: la missione non tocca l'inventario di Matt, di Ariana o il clavicembalo.

---

## 3. Missione B: le rune restituite

### 3.1 Il flusso

**Whitsaber** (Trinsic, sveglio dalle 9 alle 19). «rune» e la parola nuova «retu» passano da `L190`, dove
sta, spostata, la risposta originale (*nota del 9/10/2026: i passi con `GIVE`, `HASOBJ` e «tiratela fuori» di questo elenco sono quelli della bozza; nella F6.1 le rune si riprendono con `DELETE`, `OBJINPARTY` e `NEW`, vedi la nota in coda al §3.2; le battute definitive sono nei listati di `mod/converse/` e in `traduzione/dialoghi.po`*):

1. runa 247 nella compagnia → `L200`: «Ah, la Runa dell'Onore! Avete finito ciò che dovevate farne?» **sì**:
   `ASSIGN` del portatore con `OBJINPARTY`, `GIVE` dal portatore a Whitsaber, poi **`HASOBJ` su sé stesso**:
   - se non l'ha (nell'originale: la runa era in una borsa) «Mmh? Pare sepolta in fondo a una delle vostre borse,
     Avatar. Tiratela fuori e la riprenderò volentieri.», niente karma né bit;
   - se l'ha: «Avete fatto la cosa onorevole… Per ora la terrò in casa mia, badate. Un piedistallo in mezzo
     alla piazza, con i gargoyle in giro… insomma. Se vi servisse di nuovo, basta chiedere.» La prima volta
     +5 e bit 4.

   **no**: «Allora tenetela finché la vostra impresa lo richiede.»
2. runa nel suo zaino (`HASOBJ d3:235 d3:247`) → `L220`: «La Runa dell'Onore è al sicuro presso di me. Vi
   serve di nuovo?» **sì**: se l'Avatar non la può portare, «alleggeritevi»; se no `GIVE` all'Avatar. **no**:
   «Allora resta con me.»
3. altrimenti la risposta originale («è su un piedistallo al centro della città…»,
   `src/A076_Whitsaber.u6s:63-68`).

**Ariana**. «rune» e «retu» portano a `L003`, che ora controlla prima:

1. runa già data (bit 6) e runa 243 nella compagnia → `L230`: «Avete ancora la runa! Avete finito di usarla?»
   **sì**: la riprende dal portatore e controlla con `HASOBJ`; se non è arrivata: «Sta in fondo a una borsa!
   Prima tiratela fuori, poi datemela.»; se è arrivata: «Grazie di averla riportata. La mamma dice che le
   cose prese in prestito devono sempre tornare a casa.», la prima volta +5 e bit 2. **no**: «Ma trattatela
   con cura!»
2. bit 6 e runa nel suo zaino → `L240`: «Adesso la Runa della Compassione la custodisco di nuovo io. Vi serve
   ancora?» **sì**: con il controllo del peso (la stessa battuta dell'originale, `src/A013_Ariana.u6s:112`),
   `GIVE` all'Avatar. La seconda volta non serve il permesso di Anya: l'ha già dato.
3. altrimenti l'originale («ve l'ho già data…», o la prima richiesta).

I bit 5 e 6 di Ariana non cambiano mai: i traguardi `permesso_onesto` e `bugia_ariana` restano giusti, e la
reazione R01 di Lord British, che conta la Compassione con il bit 6, pure. Dopo la restituzione la risposta
originale di Anya sulla runa («di certo ve la mostrerebbe», `src/A015_Anya.u6s:144`) torna vera.

**Perché «avete finito?» e non «santuario liberato?»**: un dialogo non sa se il campo di forza è stato
sciolto, e il bit 0 degli altari si azzera a ogni giro di meditazioni (`mappa/ricerca/meccaniche.json`,
«dubbi»; `src/B094_Compassion.u6s:83-97`). Si chiede al giocatore; se
sbaglia, si fa ridare la runa.

### 3.2 La runa in una borsa: il difetto dell'originale e la correzione

Nell'originale `OBJINPARTY` trova la runa anche dentro una borsa, ma `GIVE` dal portatore la lascia lì e non ne crea
una copia (prova A, controllata nel salvataggio). Senza correzione, il dialogo diceva «la prende», dava il
karma e accendeva il bit, e la runa restava al giocatore: niente duplicati, ma una restituzione falsa, e la
domanda tornava a ogni «runa». In ScummVM `GIVE` cerca anche nei contenitori (`N:actors/actor.cpp:841-858`,
che usa `inventory_get_object`, `746-764`) e la consegna riesce.

**La correzione** (Appendice A, `L200` di Whitsaber e `L230` di Ariana): subito dopo il `GIVE`,
`IF d3:235 <runa> d3:0 HASOBJ d3:0 EQ EVAL` → la battuta «tiratela fuori», `JUMP` al ciclo, nessun karma né
bit. Costa 126 byte ad Ariana e 123 a Whitsaber. Non cambia nulla per chi tiene la runa nell'inventario principale (prova B).

Perché non `DELETE` più `NEW`: se nell'originale `DELETE` non prende dalla borsa (non provato), `NEW` creerebbe una
seconda runa. Con `GIVE` il fallimento è innocuo, e `HASOBJ` lo rende visibile.

### 3.3 Il karma: una volta sola

+5 alla prima restituzione **riuscita** di ciascuna runa (bit 4 di Whitsaber, bit 2 di Ariana), poi più
nulla: è la regola che l'utente ha scelto per l'uovo di Shubin (`traduzione/bug_originali.md:180`;
`PROGETTO_F5.md:1162`) e che `PROGETTO_F6.md:111` estende a tutto il karma nuovo. Restituire e riprendere
all'infinito non rende niente (prova B). Alternative alla D5.

### 3.4 La missione principale e i traguardi delle rune

- **`missione_avatar/otto_rune`**: condizione `{"tipo":"posseduti","obj":[242…249],"min":8}`, testo «Hai
  avuto fra le mani tutte le otto rune delle virtù.» (Appendice C). L'id resta lo stesso: chi l'aveva già
  compiuto lo tiene. Chi aveva avuto le otto rune senza mai averle insieme lo vede comparire al primo giro del
  cronista nuovo, con la riga del diario in quel momento (la memoria `valutati` è per id: il passo non è «mai
  valutato», `cronista.py:2963-2969`).
- **`g_rune_4`, `g_rune_8`** (`cronista.py:3698-3699`, poi `cronista.py --scrivi-generali`, opzione a
  `cronista.py:3711`): stessa condizione con `min` 4 e 8; descrizioni «Ottieni quattro rune delle virtù.» e
  «Ottieni tutte le otto rune delle virtù (non serve averle con te tutte insieme).». Gli id non cambiano.
  `g_runa_1` resta com'è. Variante «tutte insieme» alla D7.
- **Il cronista**, due ritocchi piccoli (Appendice D), provati su un oggetto finto (§1.5):
  1. `posseduti_n()` (`cronista.py:2245-2254`): per gli oggetti, `avute = obj della memoria 'posseduti' ∪
     (memoria 'oggetti' ∩ OGGETTI_CHIAVE)`. Così una partita di prima della F6 conta le rune avute quando la
     memoria `posseduti` non le seguiva ancora;
  2. `raccogli_condizioni()` (`cronista.py:2256-2280`): raccogliere gli oggetti `posseduti` anche dai **passi
     delle missioni**. Oggi `otto_rune` funzionerebbe solo perché anche `g_rune_8` chiede le stesse rune: un
     caso, non una regola.

### 3.5 Che cosa resta com'è

- I dialoghi di Lord British, Tholden, Kenneth (per le rune), Nan, Ahrmaand (§1.4).
- Le missioni `runa_onore` e `runa_compassione`: i passi restano compiuti (§1.5). Il terzo indizio di
  `runa_onore/runa` dice già che la cosa onorevole è restituirla (`W:dati/indizi.json`, voce
  `runa_onore/runa`); si può aggiungere «chiedetegli della runa».
- La sala delle rune della pagina Traguardi, che usa già la memoria `oggetti` (`W:traguardi.php:8-14`).

---

## 4. Il portale

### 4.1 Catalogo, indizi, traguardi

Tutti i JSON sono nell'Appendice C. Li ho riletti come JSON e li ho provati su una copia del sito
(`scratchpad/f6/missioni/web/`): `mappa/strumenti/controlla_traguardi.py` sulla copia del catalogo con le voci
nuove dice «tutto torna», come sul sito di oggi.

- **`catalogo.json`, missioni**: `silenzio_matt` (secondaria, ordine 113, sei passi `flag`: 15/1, 15/2, 15/3,
  13/1, 14/1, 15/4) e `rune_restituite` (secondaria, ordine 114, due passi: 76/4, 13/2), dopo `fuochi_fatui`
  (`W:dati/catalogo.json:2106`, ordine 112 alla riga 2109; la lista finisce prima di `"traguardi"`, riga 2206).
  I fili sciolti partono dall'ordine 115 (`f6/fili.md:350`). Testi dei passi in seconda persona singolare,
  come gli altri passi del catalogo.
- **`catalogo.json`, passo `otto_rune`** riscritto (§3.4).
- **`catalogo.json`, traguardi** (categoria `virtù`, dopo `bugia_ariana`, `W:dati/catalogo.json:3432`):

  | id | Titolo | Descrizione | Segreto | Condizione |
  |---|---|---|---|---|
  | `musica_nelle_mani` | Musica nelle mani | Fai sentire a Matt, sordo da bambino, la musica di sua figlia. | sì | flag 14/1 |
  | `promessa_mantenuta` | Promessa mantenuta | Prometti ad Ariana di tornare ad ascoltarla, e ascoltala suonare per suo padre. | sì | tutte[flag 13/4, flag 14/1] |
  | `parola_d_onore` | Parola d'onore | Riporta a Lord Whitsaber la Runa dell'Onore, quando non ti serve più. | no | flag 76/4 |
  | `in_buone_mani` | In buone mani | Restituisci ad Ariana la Runa della Compassione. | no | flag 13/2 |

  La descrizione di `promessa_mantenuta` ora non dice «dopo»: la condizione non conosce l'ordine (chi promette
  dopo la scena lo sblocca alla promessa). «Parola d'onore» fa eco a «Parola di pirata» di Homer: Whitsaber è
  l'ex pirata. Id e titoli non sono usati in `catalogo.json` (traguardi e missioni), `traguardi_nuovi.json` e
  `traguardi_generali.json` (`mappa/strumenti/controlla_traguardi.py:6-7`, `514-539`), né dalle proposte delle
  altre ricerche (i quattro delle reazioni, `f6/reazioni.md` §10; «Fili ricuciti», `f6/fili.md:352`; «Un cuore
  grande», `f6/motore.md:351`).
- **`indizi.json`**: otto voci nuove (sei di Matt, due delle rune), con `dove` e tre indizi verificati sulle
  bozze, sulle agende e sulle prove. Gli indizi delle rune dicono «fuori dalle borse». Al terzo indizio di
  `missione_avatar/otto_rune` (`W:dati/indizi.json:29`) va aggiunta una frase: «Non serve averle tutte insieme:
  conta averle avute almeno una volta; quelle dell'Onore e della Compassione si possono restituire e farsi
  ridare.»
- **`studio/traguardi.md`**: è lo studio della F5.2; basta una nota che rimandi a questo documento.

### 4.2 Che cosa vede il diario

| Momento | Diario del sito (ScummVM) | Diario nel gioco (J, solo ScummVM) |
|---|---|---|
| «sì» ad Anya | «Il silenzio di Matt: Hai promesso ad Anya…» (riga di missione, `cronista.py:2972-2980`) | la missione compare fra le aperte, «(1 passo su 6)», con l'indizio vago del passo dopo: «Prima di cercare la magia, chiedete a chi cura i malati di Britain da una vita.» |
| Tiberius, Kenneth, Ariana | una riga per passo | conto e indizio aggiornati |
| la scena | la riga del passo `musica`; «Conosci Matt a Britain.» se non lo si conosceva (bit 0, `cronista.py:2726-2740`); «Traguardo sbloccato: Musica nelle mani» (ed eventualmente «Promessa mantenuta») | la riga del diario fra le ultime; il passo dopo è Anya |
| il ringraziamento | passo `grazie`: missione compiuta | sparisce dalle aperte |
| una runa riportata | «Le rune restituite: Hai riportato…»; «Traguardo sbloccato: Parola d'onore» o «In buone mani» | la missione delle rune si apre con l'indizio per l'altra runa |
| la runa «sepolta in una borsa» (originale) | nulla: nessun bit, nessun karma | — |
| l'ottava runa avuta | «La missione dell'Avatar: Hai avuto fra le mani tutte le otto rune delle virtù.» | — |

Se il karma cambia fascia, il cronista scrive anche «Il tuo karma sale: …» (`cronista.py:2724-2725`).
«Cosa fare adesso» mostra per ogni passo il personaggio, il posto e le ore (`dove.ore`) e mette in cima ciò che
si può fare adesso secondo l'agenda: per la scena, solo fra le 19 e le 21. In ScummVM il registro segna
`karma` con `causa: dialogo` e il personaggio, e gli scambi di rune come `passato`
(`converse_interpret.cpp:717`, `726`). Nell'originale i bit arrivano dal vivo, le rune possedute invece al salvataggio.

### 4.3 Altro da rigenerare o aggiornare

- `mappa/strumenti/genera_album.py`: l'album elenca i bit che i listati accendono a ciascun personaggio
  (`bit_accesi`, `genera_album.py:215-239`). Dopo la build va rifatto: **9 coppie nuove** (Anya 1-5, Ariana
  1-2, Matt 1, Whitsaber 4), da 291 a 300, numero che compare nella docstring (`genera_album.py:218`, `223`) e
  in `studio/traguardi.md:42`.
- `mappa/manuale/motori.json`: una riga nuova per le consegne dal portatore (nell'originale `GIVE` non prende dalle
  borse: §5); con la D3 (b), la riga della scena di Matt (`PROGETTO_F6.md:532`).
- `traduzione/bug_originali.md`: la riga della quest incompiuta di Anya (`bug_originali.md:144`, «candidata»)
  diventa «corretto in F6»; una riga per la promessa di Whitsaber (`mappa/ricerca/revisione.md:291`, voce 26);
  una per le consegne dal portatore nell'originale (D9); il «Salvare?» che vuole la y.
- `PROGETTO_F6.md`: la regola del `HASOBJ` dopo il `GIVE` in §2.2 (regola 2; *nota del 9/10/2026: scritta, poi superata dalla F6.0b: per gli oggetti con qualità 0 vale `DELETE`, controllo, `NEW`, vedi la nota a :142*); il conteggio delle voci (58 →
  61) in §3.1 e §5; la P-R3 chiusa in §4.3.

---

## 5. ScummVM

| Aspetto | ScummVM | Conseguenza |
|---|---|---|
| Opcode usati (`OBJINPARTY`, `GIVE`, `HASOBJ`, `CANCARRY`, `NEW`, `ADDKARMA`, `SETF` di altri personaggi, variabile 32) | idem, dal codice | stesso comportamento, salvo la riga sotto |
| Consegna dal portatore con l'oggetto **in una borsa** | `GIVE` lo prende dalla borsa (`actor.cpp:841-858`) | le bozze controllano con `HASOBJ`: nell'originale «tiratela fuori», in ScummVM consegna riuscita. **Riga nuova in `motori.json`**. *Nota del 9/10/2026: superato dalla F6.0b. Nell'originale `DELETE` dal portatore prende anche dalle borse (prove A2, A5): i listati della F6.1 usano `DELETE`, `OBJINPARTY` e `NEW`, e la consegna riesce (nota in coda al §3.2).* |
| `GIVE` da chi non ha affatto l'oggetto | crea l'oggetto | le bozze danno solo dopo `OBJINPARTY` o `HASOBJ`: il caso non si presenta |
| Parole chiave | chiave intera come prefisso | chiavi di ≤ 4 caratteri: uguali |
| Ariana alla taverna (lavoro 144) | all'arrivo, dopo il cammino (`u6_actor.cpp:424-437`, `899-902`) | il promemoria copre il tempo del cammino |
| Musica della scena | raccontata; con la D3 (b) suona | parità con la D3 (a) |
| Pagine della scena | meno pagine, finestra più larga | da guardare nel collaudo ScummVM |
| Diario nel gioco | tasto J | il sito vale per entrambi |
| Finale senza rune | non le chiede (`u6_usecode.cpp:910-972`) | le rune si riavono a richiesta: rischio nullo |

---

## 6. Coordinamento con le altre proposte della F6

- **Reazioni** (`f6/reazioni.md`, seconda stesura):
  - **Anya.** R09 e R10 stanno ora **prima** del saluto, subito dopo i blocchi di Matt (§4.1, punto 1, e §14):
    i blocchi di Matt saltano a `L002` alla fine di `L230`-`L236` e passano oltre, così esce una cosa per volta
    senza altro lavoro. Le battute di R09/R10 restano vere anche dopo una restituzione (note a R09 e R10, §5):
    la condizione in più che la prima stesura proponeva non serve. Bit: Matt 1-5, reazioni 6, libero il 7.
  - **Ariana.** R09 e R10 leggono i bit 5 e 6 di Ariana (§14): queste missioni **non li cambiano**, né alla
    restituzione né al riprestito (§3.1).
  - **Whitsaber.** R01 di Lord British conta l'Onore con `OBJINPARTY` di 247 **oppure** il bit 4 di Whitsaber
    (§5): con il bit acceso solo a consegna riuscita (§3.2), la regola resta giusta. R01 conta la Compassione
    con il bit 6 di Ariana, che non cambia.
  - **P-R3** chiusa da tutte e due le ricerche.
- **Fili sciolti** (`f6/fili.md`, seconda stesura): due punti di contatto.
  Il «mu» di Kenneth è una minore che la ricerca consiglia di lasciare (`f6/fili.md:250`): se si sceglie, va
  scritto nello stesso `mod/converse/A011_Kenneth.u6s` di Matt. Il filo di riserva dell'aeronauta prende il bit 1
  di Selganor (`f6/fili.md:229-235`, `327`): per la D10 (b) resta il 2. Le missioni dei fili partono
  dall'ordine 115 (`f6/fili.md:350`). Se un filo prende un oggetto da chi lo porta, vale la regola del `HASOBJ` (§1.3; *nota del 9/10/2026: oggi, per gli oggetti con qualità 0, la regola 2 di `PROGETTO_F6.md` §2.2 è `DELETE` dal portatore, controllo e `NEW`; vedi la nota a :142*);
  Manrel i fiori li cerca soltanto (`f6/fili.md:136`), e nell'originale `OBJINPARTY` li trova anche in una borsa.
- **Ordine dei lavori**: Matt e le rune sono il passo F6.1, dopo il lotto zero (`PROGETTO_F6.md:590-591`); le
  reazioni partono dai `mod/` che ne escono (Anya). Il cronista si tocca in F6.1, F6.2, F6.6: le modifiche in
  quest'ordine, rifacendo ogni volta i banchi delle fasi precedenti (`PROGETTO_F6.md:605`).
- **Botteghe** (`botteghe.md`): la torta di Anya resta in vendita a 8 monete; quella del ringraziamento è un
  dono, non una voce del listino. La riga «`GIVE` senza l'oggetto: originale ?» di `botteghe.md:337` ora ha una
  mezza risposta (§5).
- **Shubin**: il collaudo del 7 ottobre ha usato uova nell'inventario principale; con un uovo in una borsa, nel
  originale, `DELETE` dal portatore è **da provare**.

---

## 7. Rischi

1. Basso.
2. **Struttura dei listati**: le bozze si rileggono uguali con `u6conv`, passano la build di prova e girano nel
   originale; niente `IF` annidati, niente salti dentro le risposte (la risposta originale di Whitsaber a «rune» è
   stata spostata fuori dal blocco per questo). Basso.
3. **Rune duplicate o restituzioni false**: ogni `GIVE` segue un `OBJINPARTY` o un `HASOBJ`, e ogni consegna è
   verificata con `HASOBJ` prima di karma e bit. In ScummVM
   resta da provare nel gioco, ma il codice è chiaro. Basso. *Nota del 9/10/2026: le restituzioni della F6.1 non usano più `GIVE` dal portatore, ma `DELETE`, un nuovo `OBJINPARTY` e solo allora `NEW` (nota in coda al §3.2): se il `DELETE` non toglie, niente `NEW` e quindi niente seconda runa. Collaudate, anche con la runa in una borsa (`PROGETTO_F6.md` §3.2, «Fatto così nella F6.1», e §4.5).*
4. **La scena bloccata** dietro la domanda del permesso (`L004`): risolto con `L150`. Da provare nel collaudo
   (prova M8). Basso.
5. **L'arrivo serale di Ariana** nell'originale: alle 19:03 il promemoria (prova E); che la scena arrivi proprio
   all'arrivo alla taverna non l'ho visto. Anya, che lavora con lo stesso meccanismo, parla al banco da sempre.
   Basso.
6. **La scena lunga** nell'originale: dodici pagine nella pergamena. È il cuore della missione e si legge bene
   (prova C); se pesa, si possono unire due battute. Basso.
7. **Conflitti con le reazioni**, che toccano Anya: bit separati (§1.2), ordine dei blocchi deciso (§6).
   Medio, solo organizzativo.
8. **Testo**: le battute sono nuove e vanno lette dall'utente; il registro è controllato con `qa.py` (0
   errori, gli stessi 13 avvisi di prima). Basso.
9. **Matt ucciso** prima della scena: la scena lo racconta lo stesso. Trascurabile.
10. **Cronista**: due funzioni toccate, poche righe ciascuna; provate su un oggetto finto, vanno rifatti i banchi
    delle fasi precedenti (`studio/TELEMETRIA.md:543`). Basso.

---

## 8. Piano di prova

**Fatte**: nell'originale, M1-M6, M8 a metà, M9 in parte, M10-M12, R1 (borsa) e R2 (riprestito), R4 per Ariana
con le rune nell'inventario principale. **Da fare nel collaudo della F6.1**, su copie: per l'originale una copia di
`build/ul6` della build vera e il salvataggio di fabbrica ritoccato con `scratchpad/f6/missioni/scenario.py`;
per ScummVM una partita nuova (che parte da `LZOBJBLK`, `N:save/save_game.cpp:86-133`, non dal salvataggio
originale: il «Salvataggio Originale» oggi svuota il mondo, `f6/motore.md:466-485`), con savepath in scratch; i bit
con il menu di Iolo (`L:common/common.lua:251-275`); il cronista con `--sito <copia>`. *Nota del 9/10/2026: questo è il piano delle bozze. Il collaudo della F6.1 l'ha fatto sui listati veri e con gli stessi salvataggi del banco (in ScummVM dallo slot «Salvataggio Originale»): `PROGETTO_F6.md` §4.5. Con la forma `DELETE`, `OBJINPARTY`, `NEW` l'esito atteso di R1 nell'originale non è più «tiratela fuori» ma la consegna riuscita, come in ScummVM (nota in coda al §3.2).*

| Prova | Che cosa | Esito atteso | originale | ScummVM |
|---|---|---|---|---|
| M1 | Anya al banco: «Matt», «desiderio», sì | righe su Tiberius; bit 1 di Anya | **fatta** (D) | da fare |
| M2 | di nuovo «desiderio»; in un'altra partita il no | «State ancora cercando…»; il no −5 come oggi | **fatta** la prima (D) | da fare |
| M3 | Tiberius senza e con il bit 1 di Anya, in bottega e la sera alla taverna; «sordo», «udito», «si», «no» | riga generica / spiegazione e bit 2 di Anya; «si» e «no» ai loro blocchi | **fatta** al castello (D); alla taverna da fare | da fare |
| M4 | Kenneth senza e con il bit 2 | riga generica / segreto, bit 3 di Anya; «Ariana» evidenziata | **fatta** con il bit (D) | da fare, anche il clic sulla parola |
| M5 | Ariana con il bit 3: no, poi saluto nuovo e sì | domanda al saluto; dopo il no la rifà | **fatta** (C) | da fare |
| M6 | Ariana al lavoro alla taverna con il sì | la scena; Matt 0x03, karma +5 | **fatta** con il lavoro scritto (C); alla taverna vera da fare | da fare |
| M7 | Ariana alle 19, in cammino, e all'arrivo alla taverna | promemoria, poi la scena | **fatta** la prima metà (E) | da fare |
| M8 | Ariana con la runa chiesta e il permesso in sospeso (bit 7) e il bit 3 di Anya | prima la domanda del permesso, poi l'incoraggiamento | da fare | da fare |
| M9 | «papà», «papa», «padre», «dad», «Matt» ad Ariana, prima e dopo la scena | le tre risposte di `L250` | **fatta** «papa» (A) | da fare, con «papà» |
| M10 | Matt prima (con e senza Dupre) e dopo la scena | originale / gesti | **fatta** dopo (C) | da fare |
| M11 | Anya dopo la scena, con lo zaino pieno e poi alleggerito | grazie, +5, bit 4; torta solo alla visita dopo, bit 5 | **fatta** con lo zaino libero (C) | da fare |
| M12 | Anya: «marito», «desiderio» dopo la scena | le righe nuove | **fatta** «marito» (C) | da fare |
| R1 | runa in una borsa di un compagno: «runa», sì | originale: «tiratela fuori», nulla cambia; ScummVM: consegna, +5, una sola runa nel salvataggio | **fatta** (A') | da fare |
| R2 | runa nell'inventario di un compagno: «restituire», sì; poi «rendere», sì, con l'Avatar carico e poi scarico | consegna e riprestito; «alleggeritevi» se carico; niente karma al secondo giro | **fatta** senza il carico (B) | da fare |
| R3 | runa rimessa a mano sul piedistallo | Whitsaber risponde come l'originale | da fare | da fare |
| R4 | Ariana: come R1-R2 | come sopra, bit 2; nessun nuovo permesso | **fatta** (A, A', B) | da fare |
| R5 | Ariana con la runa avuta mentendo (bit 5 acceso) | restituzione normale; `bugia_ariana` resta | da fare | da fare |
| P1 | cronista su una copia del sito durante M1-M12 e R1-R4 | i passi e i traguardi del §4.2, uno per volta; nell'originale le rune al salvataggio | da fare | da fare |
| P2 | partita con le otto rune avute in momenti diversi; partita di prima della F6 con le otto rune nella memoria `oggetti` | `otto_rune` e `g_rune_8` scattano; barre 8/8 | — | — (provato su oggetto finto) |
| P3 | `u6it.py build`, `qa.py`, `roundtrip.py`, `controlla_traguardi.py`, i banchi del cronista; misure | nessun errore; dimensioni del §1.6 | — | — |

---

## 9. Quanto costa

| Lavoro | Impegno |
|---|---|
| 61 voci di `dialoghi.po`: in bozza, da rileggere | S |
| Catalogo, indizi, traguardi: JSON scritti e provati con il controllore | S |
| Cronista (`posseduti_n`, `raccogli_condizioni`, `g_rune_4`, `g_rune_8`) e `traguardi_generali.json` | S |
| Collaudo: il resto nell'originale e tutto in ScummVM (§8, una ventina di prove) | M |
| Facoltativo: il clavicembalo che suona nella scena, solo ScummVM (D3 b) | S |
| Facoltativo: le cinque consegne originali con lo stesso controllo (D9 a) | S-M |
| **Totale** | **M** (due o tre sessioni, soprattutto il collaudo in ScummVM) |

Per confronto, lo studio stimava M per la 15 e S-M per la 22 (`mappa/studio/meccaniche.md:443`, `548`).

---

## 10. Le decisioni per l'utente

Per ogni domanda la prima opzione è quella che consiglio. Fra parentesi il numero in `PROGETTO_F6.md` §7.

**D1. La catena di Matt** (D4).
- (a) **Cinque voci**, tutte a Britain: Anya → Tiberius → Kenneth → Ariana → la scena; poi i grazie di Matt e di
  Anya. Ognuno aggiunge qualcosa: la magia non basta, il segreto del bardo, il coraggio.
- (b) Senza Kenneth: Tiberius spiega anche le mani sul legno e manda da Ariana. Un listato e un passo in meno, ma
  il maestro di Ariana resta fuori.
- (c) Come (a), più Nystul come seconda porta del secondo passo: oggi chiude con «non c'è altro che possa fare
  per te» (`src/A006_Nystul.u6s:64-66`). Un listato in più, lo stesso della reazione R07 (`PROGETTO_F6.md:164`).

**D2. Il karma della missione di Matt** (D5).
- (a) +5 alla scena e +5 al ringraziamento di Anya, 10 in tutto, una volta ciascuno, come Quenton e come la
  promessa ad Ariana. **Consigliata.**
- (b) +5 alla scena soltanto.
- (c) +10 alla scena e nulla da Anya.

**D3. La musica nella scena** (D6).
- (a) Raccontata, identica in ScummVM; in ScummVM il giocatore può suonare 'Pietre' da sé sullo stesso
  clavicembalo.
- (b) In ScummVM il clavicembalo suona davvero 'Pietre' (6,7,8,9,8,7, 8,7,6,7,6,5,3: 13 note, la coda ne tiene
  15) mentre si legge: poche righe in `ConverseInterpret` al `SETF` del bit 1 di Matt fatto da Ariana
  (`N:core/converse_interpret.cpp:594-600`), con quel `SETF` spostato subito dopo «Suona 'Pietre'». Nell'originale
  resta muta; una riga in «Differenze fra i motori». Impegno S.

**D4. Matt «conosciuto» dopo la scena** (D7; scelta minore).
- (a) La scena accende anche il bit 0 di Matt: il diario scrive «Conosci Matt», e «Volti di Britain» non chiede
  più di avere Dupre in compagnia per parlargli. **Consigliata.**
- (b) Il bit 0 lo accende solo Dupre, come nell'originale.

**D5. Il karma delle rune riportate** (D8).
- (a) +5 alla prima restituzione riuscita di ciascuna runa, poi mai più, come l'uovo di Shubin. **Consigliata.**
- (b) Nessun karma: il gesto vale il traguardo.
- (c) +10 per la Runa dell'Onore (la città che ne fa una questione d'onore) e +5 per quella della Compassione.

**D6. Le rune nel portale** (D9).
- (a) Una missione secondaria nuova, «Le rune restituite», con due passi; compare alla prima restituzione e
  suggerisce l'altra. Più i due traguardi. **Consigliata.**
- (b) Solo i due traguardi.
- (c) Un passo «restituita» nelle missioni `runa_onore` e `runa_compassione`. Sconsigliata: le riaprirebbe per
  tutti finché la runa serve.

**D7. I traguardi delle otto rune** (D10).
- (a) «Metà del cammino» e «Le otto rune» diventano «possedute almeno una volta», e contano anche le partite di
  prima. **Consigliata.**
- (b) Come (a), più un traguardo segreto «Tutte insieme» per chi le porta tutte e otto nello stesso momento
  (possibile: le rune restituite si riavono).
- (c) Solo «Le otto rune»; «Metà del cammino» resta «portane quattro con te».

**D8. Dove vanno i quattro traguardi nuovi** (D3, per la parte delle missioni).
- (a) In `catalogo.json`, accanto a quelli di Ariana: e il controllore non cambia.
  **Consigliata.**
- (b) In `traguardi_nuovi.json`, con tessera, gruppo e motore: vanno aggiornati i conteggi fissi di
  `controlla_traguardi.py` (righe 41 e 44) e `studio/traguardi_verificati.md`.

**D9. Le consegne dell'originale con lo stesso difetto dell'originale** (nuova). Sandy (l'uovo), Ephemerides (la
lente), Pridgarm (la chiave, +7), Homer (il mantello, +10), Morchella (in cambio del pezzo di mappa) prendono
l'oggetto dal portatore con `GIVE`: nell'originale, se l'oggetto sta in una borsa, il premio arriva e l'oggetto resta.
- (a) Registrarle ora (`bug_originali.md`, «Differenze fra i motori») e correggerle nella F6 con lo stesso
  controllo `HASOBJ` e una battuta «tiratelo fuori», dopo una prova nell'originale per ciascuna; il passo naturale è
  F6.4, con i fili. **Consigliata**: è un difetto vero, piccolo, e la correzione è già provata qui. S-M. *Nota dell'8/10/2026: è diventata la D31 di `PROGETTO_F6.md`, nella F6.5 e nella forma `DELETE`, controllo, `NEW` (le note a `:251` e `:254`).*
- (b) Solo registrarle; la correzione in un'altra fase.
- (c) Niente: è il comportamento dell'originale.

**D10. Selganor e la Runa del Sacrificio** (nuova). Selganor dice di «prestare» la runa
(`src/A064_Selganor.u6s:49-55`), come Ariana.
- (a) No: restano le due rune approvate. **Consigliata**: la proposta 22 è nata dalle parole di Whitsaber e dal
  prestito di Ariana, e una terza restituzione aggiunge poco di nuovo.
- (b) Sì, con lo stesso schema: il bit 2 di Selganor (usa 0, 5, 6, 7: `src/A064_Selganor.u6s:7-10`, `27`,
  `51`, `166-167`, `256`; il bit 1 lo prenota il filo dell'aeronauta, `f6/fili.md:235`), un passo in più in «Le
  rune restituite», un traguardo. S.

---

## 11. Che cosa è certo e che cosa è da provare

**Certo** (letto nel codice o provato nel gioco):

- i bit liberi (§1.2), le agende (§1.1), il clavicembalo a 383,402;
- nell'originale: la catena di Matt intera, la scena, il ringraziamento con la torta, le due restituzioni e il
  riprestito con le rune nell'inventario principale, il karma una volta sola, le chiavi di tre lettere, il
  difetto della runa in una borsa e la sua correzione, il promemoria alle 19:03;
- in ScummVM dal codice: `OBJINPARTY` e `GIVE` cercano nei contenitori, `GIVE` crea comunque, la chiave è un
  prefisso, la variabile 32 è il lavoro e cambia all'arrivo;
- la struttura delle bozze, la build di prova, `qa.py`, il controllore dei traguardi, le due modifiche del
  cronista su un oggetto finto; le lunghezze contro il limite originale.

**Da provare**:

- tutto in ScummVM nel gioco (§8);
- nell'originale: la scena con Ariana arrivata davvero alla taverna; Tiberius la sera alla taverna; M8, R3, R5; lo
  zaino pieno per torta e rune; il cronista su una copia del sito;
- nell'originale, fuori da queste missioni: `DELETE` dal portatore con l'oggetto in una borsa (Shubin, Papà), e le
  cinque consegne della D9;
- il finale dell'originale senza rune (rischio nullo).

---

## 12. Fonti lette

- **Listati**, per intero: `src/A013_Ariana.u6s`, `A014_Matt.u6s`, `A015_Anya.u6s`, `A026_Tiberius.u6s`,
  `A076_Whitsaber.u6s`, `mod/A011_Kenneth.u6s` (e la differenza con `src/A011_Kenneth.u6s`); le righe citate di
  `A004_Iolo`, `A005_Lord_British`, `A006_Nystul`, `A008_Tholden`, `A012_Nan`, `A035_Ephemerides`,
  `A061_Pridgarm`, `A064_Selganor`, `A075_Sandy` (anche `mod/`), `A092_Antonio`, `B017_Homer`, `B028_Ahrmaand`,
  `B057_Morchella`, `mod/B054_Shubin`, `mod/B044_Papa`, `mod/A041_Penumbra`, `mod/A091_Quenton`; la ricerca di
  `FLAG`, `SETF`, `CLEARF`, delle rune 242-249 e dei `GIVE`/`DELETE` dal portatore su tutti i listati di `src/`
  e `mod/`.
- **Motore**: `N:core/converse_interpret.cpp` (opcode, `check_keywords`, frame degli `IF`, `npc_num`),
  `N:core/converse.cpp:236-256`, `N:core/converse.h`, `N:core/events.cpp:600-610`, `N:actors/actor.cpp`
  (`is_nearby`, `inventory_get_object`, `inventory_del_object`), `N:actors/actor.h`, `N:actors/u6_actor.cpp`
  (agende), `N:actors/u6_work_types.h`, `N:actors/actor_manager.cpp:313-316` (lavoro a 0x11f1), `N:core/party.cpp`,
  `N:core/player.cpp`, `N:usecode/u6_usecode.cpp` (`use_rune`, `use_vortex_cube`, la Sfera, `play_instrument`,
  `use_harpsichord`), `N:sound/sound_manager.cpp`, `N:save/save_game.cpp:61-133`, `N:save/obj_list.h`; il Lua:
  `seance.lua`, `common.lua`, la ricerca di `talk_flag` in tutti gli script.
- **Portale**: `mappa/cronista.py` (offset, `Memoria`, `cerca`, `inventario_salvato`), `W:dati/catalogo.json`, `indizi.json`, `personaggi.json`,
  `oggetti_0.json`, `traguardi_nuovi.json`, `traguardi_generali.json`, `W:traguardi.php`,
  `mappa/strumenti/controlla_traguardi.py`, `mappa/strumenti/genera_album.py`, `mappa/manuale/motori.json`,
  `mappa/LEGGIMI.md`.
- **Studio e regole**: `studio/meccaniche.md` (schede 15, 20, 22), `studio/critica_meccaniche.md` (15, 20, 22,
  L1-L10), `studio/PROGETTO_F5.md` (§6.1-§6.3, «Stato», D20), `studio/PROGETTO_F6.md` (per intero),
  `studio/_lavoro/f6/reazioni.md` (§5, §6, §7, §13), `fili.md`, `botteghe.md` e `motore.md` (le righe
  citate), `studio/traguardi.md:42`, `studio/TELEMETRIA.md:543`, `mappa/ricerca/meccaniche.json` («dubbi»),
  `mappa/ricerca/revisione.md` (voci 23 e 26), `traduzione/bug_originali.md`, `traduzione/glossario.md`,
  `traduzione/dialoghi.po` (build ed estrazione), `tools/u6conv.py`, `tools/qa.py`.
- **Prove**: `scratchpad/f6/missioni/` (scenari, script, schermate, bozze, catalogo di prova).

---

## Appendice A. I listati, come diff

Diff unificati delle bozze. Per Anya, Tiberius, Ariana, Matt e Whitsaber contro `src/converse/` (si copia il
listato in `mod/converse/` e si applica); per Kenneth contro il `mod/converse/A011_Kenneth.u6s` di oggi.
Le bozze intere stanno anche in `scratchpad/f6/missioni/bozze/`.

### A015_Anya

```diff
--- src/converse/A015_Anya.u6s
+++ mod/converse/A015_Anya.u6s
@@ -1,4 +1,12 @@
 ; Anya - CONVERSE.A elemento 15, NPC 15
+; F6, il silenzio di Matt (PROGETTO_F6.md; studio in mappa/studio/_lavoro/f6/missioni.md):
+;   bit 1 di Anya: l'Avatar ha promesso di provarci ("si'" alla richiesta, L005);
+;   bit 2 di Anya: Tiberius ha spiegato (A026); bit 3 di Anya: Kenneth ha spiegato (A011);
+;   bit 4 di Anya: Anya ha ringraziato, +5 di karma (dopo il bit 1 di Matt, la scena in A013);
+;   bit 5 di Anya: la torta del ringraziamento e' stata data (con il controllo del peso, come
+;   la vendita a L015). Liberi in tutti i listati, nel catalogo e nel Lua: Anya usava solo il bit 0.
+;   Dopo la scena "marito" e "desiderio" non dicono piu' che "non accadra' mai" (L220); con la
+;   promessa fatta "desiderio" non ripete la domanda (L221). Niente IF annidati.
     SIDENT 15 "Anya"
     SLOOK "a buxom woman who looks hard working, yet contented."
     WAIT
@@ -14,6 +22,12 @@
     TEXT "\n\n\"I'll gladly talk with thee later.\"\n"
     BYE
 L000:
+    IF d3:14 d3:1 FLAG d3:235 d3:4 FLAG d3:0 EQ LAND EVAL
+    JUMP L230
+    ENDIF
+    IF d3:235 d3:4 FLAG d3:235 d3:5 FLAG d3:0 EQ LAND EVAL
+    JUMP L235
+    ENDIF
     TEXT "\"Good $T, $G, and welcome to the Blue Boar Tavern. Art thou here for @business or @pleasure?\""
     JUMP L002
 L001:
@@ -45,6 +59,9 @@
     JUMP L002
     KEYWORDS "husb,matt"
     ANSWER
+    IF d3:14 d3:1 FLAG EVAL
+    JUMP L220
+    ENDIF
     TEXT "\"He had an accident as a child which left him deaf and dumb, but I love him all the same.\""
     WAIT
     TEXT "\n\n\"I only @wish he could hear our daughter play, just once.\""
@@ -53,6 +70,12 @@
     JUMP L002
     KEYWORDS "acci,deaf,dumb,wish,sile"
     ANSWER
+    IF d3:14 d3:1 FLAG EVAL
+    JUMP L220
+    ENDIF
+    IF d3:235 d3:1 FLAG EVAL
+    JUMP L221
+    ENDIF
     TEXT "Her face brightens suddenly. \"You have the look of one who practices the art of magic.\""
     WAIT
     TEXT "\n\n\"Perhaps thou couldst find some spell that might restore my husband's hearing!\""
@@ -154,6 +177,11 @@
     KEYWORDS "y"
     ANSWER
     TEXT "\"Oh, thank you, $G!\""
+    SETF d3:235 EVAL d3:1 EVAL
+    WAIT
+    TEXT "\n\n\"Tiberius the healer hath tended Matt since he was a lad. If any knoweth what might be done, 'tis he.\""
+    WAIT
+    TEXT "\n\n\"By day he keepeth his shop north of here, and of an evening he taketh his supper with us.\""
     KEYWORDS "n"
     ANSWER
     TEXT "Her look of hope changes to one of sorrow as she looks down at the floor to hide her embarrassment."
@@ -429,6 +457,35 @@
     WAIT
     TEXT "\n\n"
     JUMP L001
+; --- F6: Matt dopo la scena, la promessa gia' fatta, il ringraziamento -------------------
+L220:
+    TEXT "\"My Matt hath lived in silence since he was a boy. Yet he hath felt our Ariana play, and 'twas thy doing.\""
+    WAIT
+    TEXT "\n\n\"Now he taps out her tunes on the tables while I serve. The customers stare. I think him the happiest man in Britain.\""
+    JUMP L002
+L221:
+    TEXT "\"Thou art still trying for my Matt? Bless thee. Whatever comes of it, I'll not forget thy kindness.\""
+    JUMP L002
+L230:
+    TEXT "Anya hurries over, wiping her hands on her apron. Her eyes are red, but she is smiling.\n*\n\"I saw it, $G. Mine own Matt, with his hands on that old harpsichord, and our Ariana playing for him.\""
+    WAIT
+    TEXT "\n\n\"Thou didst not find a spell. Thou didst find something better.\""
+    SETF d3:235 EVAL d3:4 EVAL
+    ADDKARMA d3:5 EVAL
+    WAIT
+    TEXT "\n\n\"And I've baked thee a cake.\""
+    JUMP L236
+L235:
+    TEXT "\"Ah, $G! I've kept thy cake for thee.\""
+L236:
+    IF d3:1 CANCARRY d3:131 d3:1 WEIGHT LT EVAL
+    TEXT " \"But thou canst carry no more! Come back for it when thy pack is lighter.\""
+    JUMP L002
+    ENDIF
+    NEW d3:1 EVAL d3:131 EVAL d3:0 EVAL d3:1 EVAL
+    SETF d3:235 EVAL d3:5 EVAL
+    TEXT "\n\nShe presses the cake into your hands. \"And put away thy gold. Not for this one.\""
+    JUMP L002
 L024:
     DATA "\x04\x00\x03\x00\x06\x00"
 L025:
```

### A026_Tiberius

```diff
--- src/converse/A026_Tiberius.u6s
+++ mod/converse/A026_Tiberius.u6s
@@ -1,4 +1,9 @@
 ; Tiberius - CONVERSE.A elemento 26, NPC 26
+; F6, il silenzio di Matt (studio in mappa/studio/_lavoro/f6/missioni.md): parole
+;   "hear,deaf,matt" in testa al ciclo, prima di "heal" e delle chiavi corte italiane "si"/"no".
+;   Con il bit 1 di Anya (promessa) spiega che nessun incantesimo ridara' l'udito a Matt e manda
+;   l'Avatar da Kenneth; accende il bit 2 di Anya. Non dipende dal lavoro (variabile 32): Tiberius
+;   ne parla anche la sera alla taverna. Niente IF annidati.
     SIDENT 26 "Tiberius"
     SLOOK "a rotund man in monk's robes."
     WAIT
@@ -17,6 +22,13 @@
 L000:
     TEXT "\n"
     ASK
+    KEYWORDS "hear,deaf,matt"
+    ANSWER
+    IF d3:15 d3:1 FLAG EVAL
+    JUMP L100
+    ENDIF
+    TEXT "\"Matt, Anya's husband? A good man, and a patient one. He lost his hearing as a boy.\""
+    JUMP L000
     KEYWORDS "heal"
     ANSWER
     JUMP L001
@@ -406,3 +418,14 @@
     ELSE
     JUMP L000
     ENDIF
+; --- F6: Matt ------------------------------------------------------------------------------
+L100:
+    TEXT "\"So Anya hath asked thee too.\" Tiberius sighs."
+    WAIT
+    TEXT "\n\n\"I have tried every spell I know upon him. I can mend wounds, purge poison, even raise the dead; but no spell in all the Compendium giveth back what was lost in childhood.\""
+    WAIT
+    TEXT "\n\n\"And yet...\" He rubs his chin. \"At the midsummer fair I saw Matt tap his foot when the drummers played. What the ear cannot hear, the bones may yet feel.\""
+    WAIT
+    TEXT "\n\n\"I am no musician. Ask the bards at the Conservatory: Kenneth knoweth more of music than any man in Britain.\""
+    SETF d3:15 EVAL d3:2 EVAL
+    JUMP L000
```

### A011_Kenneth

```diff
--- mod/converse/A011_Kenneth.u6s
+++ mod/converse/A011_Kenneth.u6s
@@ -2,6 +2,10 @@
 ; F3: il blocco "mu" (sillaba del mantra) e' spostato dopo "song,music": prima catturava
 ;   "music"/"musica" e la canzone non si otteneva. "mu" digitato da solo resta al suo blocco
 ;   (la chiave "music" non corrisponde a un input di 2 lettere).
+;   F6, il silenzio di Matt (studio in mappa/studio/_lavoro/f6/missioni.md): parole
+;   "matt,deaf,hear" in testa al ciclo. Con il bit 2 di Anya (Tiberius ha parlato) spiega il segreto
+;   del bardo, le mani sul legno del clavicembalo, e che deve suonare Ariana; accende il bit 3 di
+;   Anya, che fa parlare Ariana (A013 L150). Niente IF annidati.
     SIDENT 11 "Kenneth"
     SLOOK "a lively bard with laughter in his eyes.\n*"
     SCONVERSE
@@ -10,6 +14,13 @@
 L000:
     TEXT "\n"
     ASK
+    KEYWORDS "matt,deaf,hear"
+    ANSWER
+    IF d3:15 d3:2 FLAG EVAL
+    JUMP L100
+    ENDIF
+    TEXT "\"Matt, Ariana's father? He comes to every concert she gives, and watches her hands as though he could hear them.\""
+    JUMP L000
     KEYWORDS "name"
     ANSWER
     TEXT "\"@Kenneth's my name - don't wear it out.\""
@@ -84,3 +95,14 @@
     TEXT "\n\"Hmmmm... No, I don't think that's it.\""
     JUMP L000
     ENDANSWER
+; --- F6: Matt ------------------------------------------------------------------------------
+L100:
+    TEXT "\"Tiberius sent thee? Then here is a bard's secret: music is not only for the ears.\""
+    WAIT
+    TEXT "\n\n\"Every note is a trembling: of the string, of the wood, of the very air. Lay thy hand upon a harpsichord while it plays, and thou wilt feel each one.\""
+    WAIT
+    TEXT "\n\n\"Let Matt rest his hands upon the case, and the music will run through his fingers.\""
+    WAIT
+    TEXT "\n\n\"But mark me: 'tis not my playing he longs for. It must be @Ariana who plays for him.\""
+    SETF d3:15 EVAL d3:3 EVAL
+    JUMP L000
```

### A013_Ariana

```diff
--- src/converse/A013_Ariana.u6s
+++ mod/converse/A013_Ariana.u6s
@@ -1,4 +1,21 @@
 ; Ariana - CONVERSE.A elemento 13, NPC 13
+; F6, il silenzio di Matt e la runa restituita (PROGETTO_F6.md; studio in
+;   mappa/studio/_lavoro/f6/missioni.md). Niente IF annidati.
+;   Matt: con il bit 3 di Anya (Kenneth ha spiegato) e senza il bit 1 di Matt, Ariana ne parla
+;   da se' dopo il saluto (L150 -> L200), o con "papa,fath,dad,matt". "Si'" accende il bit 1 di
+;   Ariana (suonera' per il padre). La scena (L210) solo al lavoro alla taverna (variabile 32 =
+;   144, dalle 19 alle 21, come Anya a riga 9 del suo listato): accende i bit 1 e 0 di Matt
+;   (il bit 0, "conosciuto", prima lo accendeva solo Dupre) e da' +5 di karma.
+;   Runa: con il bit 6 (runa gia' data) e la runa 243 nella compagnia la riprende dal portatore
+;   restituito da OBJINPARTY (PROGETTO_F5.md 6.1, regola 5); con la runa nel proprio zaino
+;   (HASOBJ su se stessa, come Antonio in A092) la ripresta all'Avatar con il controllo del
+;   peso. Bit 2 di Ariana: runa riportata almeno una volta, +5 di karma una volta sola.
+;   Dopo il GIVE, HASOBJ su se stessa controlla che la runa sia arrivata: nell'originale OBJINPARTY
+;   trova la runa anche dentro una borsa, ma GIVE non la toglie da li' e non crea nulla; allora Ariana chiede di tirarla fuori, senza karma ne' bit.
+;   I bit 4-7 restano dell'originale (promessa, permesso, runa data, richiesta).
+;   L004 e il primo saluto ora proseguono a L150 invece che a L001, cosi' la scena non resta
+;   bloccata dietro la domanda sul permesso.
     SIDENT 13 "Ariana"
     SLOOK "a cute little girl with short hair.\n*"
     SCONVERSE
@@ -12,9 +29,13 @@
     ASK
     TEXT "\n\"Ok. Now I can talk to you!\""
     SETF d3:235 EVAL 0 EVAL
-    JUMP L001
+    JUMP L150
 L000:
     TEXT "\"Oh, hello again.\""
+L150:
+    IF d3:15 d3:3 FLAG d3:14 d3:1 FLAG d3:0 EQ LAND EVAL
+    JUMP L200
+    ENDIF
 L001:
     TEXT "\n"
     ASK
@@ -41,6 +62,12 @@
     KEYWORDS "rune"
     ANSWER
     JUMP L003
+    KEYWORDS "retu"
+    ANSWER
+    JUMP L003
+    KEYWORDS "papa,fath,dad,matt"
+    ANSWER
+    JUMP L250
     KEYWORDS "song,music,play,harp"
     ANSWER
     JUMP L002
@@ -79,6 +106,12 @@
     ENDANSWER
     JUMP L001
 L003:
+    IF d3:235 d3:6 FLAG d3:243 d3:0 OBJINPARTY d4:32769 NE LAND EVAL
+    JUMP L230
+    ENDIF
+    IF d3:235 d3:6 FLAG d3:235 d3:243 d3:0 HASOBJ LAND EVAL
+    JUMP L240
+    ENDIF
     IF d3:235 d3:6 FLAG EVAL
     TEXT "\"I already gave it to you, silly. I hope you can figure out how to use it.\""
     JUMP L001
@@ -110,7 +143,7 @@
     ANSWER
     IF 3 VAR d3:0 NPC CANCARRY d3:243 d3:1 WEIGHT LT EVAL
     TEXT "\"Oh, you're carrying too much right now. You'd better come back for it later.\""
-    JUMP L001
+    JUMP L150
     ENDIF
     TEXT "\"Then here you are.\" She hands you the rune. \"I wish you the best of luck on your quest.\""
     IF d3:235 d3:5 FLAG EVAL
@@ -119,9 +152,113 @@
     CLEARF d3:235 EVAL d3:7 EVAL
     SETF d3:235 EVAL d3:6 EVAL
     GIVE d3:243 EVAL d3:0 EVAL d3:235 EVAL d3:1 EVAL
-    JUMP L001
+    JUMP L150
     KEYWORDS "n"
     ANSWER
     TEXT "\"Well, if you get their permission later, let me know.\""
+    JUMP L150
+    ENDANSWER
+; --- F6: Matt ----------------------------------------------------------------------------
+L200:
+    TEXT "\n\n"
+L201:
+    IF d3:235 d3:1 FLAG 32 VAR d3:144 EQ LAND EVAL
+    JUMP L210
+    ENDIF
+    IF d3:235 d3:1 FLAG EVAL
+    TEXT "\"Don't forget: tonight at the tavern I'm going to play for Papa!\""
     JUMP L001
+    ENDIF
+    TEXT "Ariana tugs at your sleeve. \"Master Kenneth told me what you asked him. He says I should play the harpsichord for Papa, with Papa's hands on the wood, so he can feel the music.\"\n*\n\"But I'm not good enough yet! What if I make a mistake? What if he doesn't feel anything?\"\n*\n\"Do you really think I can do it?\" "
+    ASKC "yn"
+    KEYWORDS "n"
+    ANSWER
+    TEXT "She looks down at her shoes. \"Maybe when I'm bigger.\""
+    JUMP L001
+    KEYWORDS "y"
+    ANSWER
     ENDANSWER
+    TEXT "She takes a deep breath and nods, very seriously. \"All right. I'll do it.\""
+    SETF d3:235 EVAL d3:1 EVAL
+    IF 32 VAR d3:144 EQ EVAL
+    TEXT "\n*\n\"Now, before I lose my nerve!\""
+    WAIT
+    JUMP L211
+    ENDIF
+    TEXT "\n*\n\"Tonight, when I go to help Mama at the tavern, I'll play for Papa. Will you come and listen?\""
+    JUMP L001
+L210:
+    TEXT "\"You came! Papa's here. I'm going to play for him now.\""
+    WAIT
+L211:
+    TEXT "\n\nAriana takes her father by the hand and leads him to the old harpsichord in the corner. She lays his palms flat upon its wooden case, and sits down to play."
+    WAIT
+    TEXT "\n\nShe plays 'Stones', the first song every bard learns: slowly at first, then sure and bright."
+    WAIT
+    TEXT "\n\nFor a long moment Matt's face does not change. Then his fingers tremble against the wood, and his lips part."
+    WAIT
+    TEXT "\n\nHe closes his eyes. His foot begins to tap, out of time at first, then with every note."
+    WAIT
+    TEXT "\n\nWhen the last note fades, Matt kneels and folds his daughter in his arms. Behind the bar, Anya stands with a tray forgotten in her hands, weeping."
+    WAIT
+    TEXT "\n\nMatt looks up at you. He touches his heart, then the harpsichord, then raises his open hand to you: a sign even you can understand."
+    SETF d3:14 EVAL d3:1 EVAL
+    SETF d3:14 EVAL 0 EVAL
+    ADDKARMA d3:5 EVAL
+    WAIT
+    TEXT "\n\nAriana wipes her eyes and grins at you. \"He felt it! He felt my music!\""
+    IF d3:235 d3:4 FLAG EVAL
+    TEXT " \"And you heard me too, like you promised. I'm a little older now, aren't I?\""
+    ENDIF
+    JUMP L001
+L250:
+    IF d3:14 d3:1 FLAG EVAL
+    TEXT "\"Papa taps my songs on the tables now. Mama says it drives the customers mad, but she's smiling when she says it.\""
+    JUMP L001
+    ENDIF
+    IF d3:15 d3:3 FLAG EVAL
+    JUMP L201
+    ENDIF
+    TEXT "\"Papa can't hear. But he always watches me when I play.\""
+    JUMP L001
+; --- F6: la runa riportata e riprestata --------------------------------------------------
+L230:
+    TEXT "\"You still have the rune! Are you done with it now?\" "
+    ASKC "yn"
+    KEYWORDS "n"
+    ANSWER
+    TEXT "\"Okay. But take good care of it!\""
+    JUMP L001
+    KEYWORDS "y"
+    ANSWER
+    ENDANSWER
+    DECL 0 VAR
+    ASSIGN d3:243 d3:0 OBJINPARTY EVAL
+    GIVE d3:243 EVAL d3:0 EVAL 0 VAR EVAL d3:235 EVAL
+    IF d3:235 d3:243 d3:0 HASOBJ d3:0 EQ EVAL
+    TEXT "She reaches for it, then frowns. \"It's stuck at the bottom of a bag! Take it out first, then give it to me.\""
+    JUMP L001
+    ENDIF
+    TEXT "She takes the rune in both hands and tucks it carefully back into her pocket. \"Thank you for bringing it back. Mama says a borrowed thing should always come home.\""
+    IF d3:235 d3:2 FLAG d3:0 EQ EVAL
+    ADDKARMA d3:5 EVAL
+    SETF d3:235 EVAL d3:2 EVAL
+    ENDIF
+    JUMP L001
+L240:
+    TEXT "\"I'm looking after the Rune of Compassion again. Do you need it?\" "
+    ASKC "yn"
+    KEYWORDS "n"
+    ANSWER
+    TEXT "\"Okay. I'll keep it safe.\""
+    JUMP L001
+    KEYWORDS "y"
+    ANSWER
+    ENDANSWER
+    IF d3:1 CANCARRY d3:243 d3:1 WEIGHT LT EVAL
+    TEXT "\"Oh, you're carrying too much right now. You'd better come back for it later.\""
+    JUMP L001
+    ENDIF
+    GIVE d3:243 EVAL d3:0 EVAL d3:235 EVAL d3:1 EVAL
+    TEXT "\"Here. Bring it back when you're done, all right?\""
+    JUMP L001
```

### A014_Matt

```diff
--- src/converse/A014_Matt.u6s
+++ mod/converse/A014_Matt.u6s
@@ -1,8 +1,14 @@
 ; Matt - CONVERSE.A elemento 14, NPC 14
+; F6, il silenzio di Matt (studio in mappa/studio/_lavoro/f6/missioni.md): dopo la scena nel
+;   dialogo di Ariana (bit 1 di Matt, A013 L211) Matt ringrazia a gesti. Il bit 0 lo accende
+;   anche la scena (prima solo Dupre, qui sotto). Bit 2-7 di Matt liberi.
     SIDENT 14 "Matt"
     SLOOK "a gaunt fellow, with eyes that take in everything and reveal nothing.\n"
     WAIT
     SCONVERSE
+    IF d3:235 d3:1 FLAG EVAL
+    JUMP L100
+    ENDIF
     TEXT "When you address him, the man replies with gestures that appear to be some kind of sign language.\n*\nWhen he sees that you can't understand him, he shrugs his shoulders and returns to his duties."
     IF d3:2 INPARTY EVAL
     WAIT
@@ -12,3 +18,6 @@
     ENDIF
     TEXT "\n"
     BYE
+L100:
+    TEXT "Matt's face lights up when he sees you. He drums a few notes of Ariana's song on the table, lays his hand over his heart, and bows his head to you.\n"
+    BYE
```

### A076_Whitsaber

```diff
--- src/converse/A076_Whitsaber.u6s
+++ mod/converse/A076_Whitsaber.u6s
@@ -1,4 +1,15 @@
 ; Whitsaber - CONVERSE.A elemento 76, NPC 76
+; F6, la runa restituita (studio in mappa/studio/_lavoro/f6/missioni.md). Whitsaber dice che chi
+;   prende la Runa dell'Onore la restituira' per onore (L002), ma nell'originale nessun dialogo lo
+;   verifica. "rune" e "retu": con la runa 247 nella compagnia chiede se l'Avatar ha finito e la
+;   prende dal portatore restituito da OBJINPARTY (PROGETTO_F5.md 6.1, regola 5); con la runa nel
+;   proprio zaino (HASOBJ su se stesso, come Antonio in A092) la ripresta all'Avatar con il
+;   controllo del peso. Bit 4 di Whitsaber: runa riportata almeno una volta, +5 di karma una volta
+;   sola. La tiene in casa: un dialogo non rimette oggetti sulla mappa, il piedistallo resta vuoto.
+;   Dopo il GIVE, HASOBJ su se stesso controlla che la runa sia arrivata: nell'originale una runa dentro
+;   una borsa la trova OBJINPARTY ma GIVE non la prende; allora
+;   Whitsaber chiede di tirarla fuori, senza karma ne' bit.
+;   Bit 1 e 5-7 liberi. Niente IF annidati.
     SIDENT 76 "Whitsaber"
     SLOOK "a balding but distinguished man."
     SCONVERSE
@@ -60,12 +71,10 @@
     JUMP L001
     KEYWORDS "rune"
     ANSWER
-    TEXT "\"The Rune of Honor? Why, it is on a pedestal in the center of town!\""
-    WAIT
-    TEXT "\n\n\"Even though the rune is our most prized possession, we do not guard it!\""
-    WAIT
-    TEXT "\n\n\"And dost thou know why not?\" "
-    JUMP L002
+    JUMP L190
+    KEYWORDS "retu"
+    ANSWER
+    JUMP L190
     KEYWORDS "mant"
     ANSWER
     TEXT "\"The Mantra of Honor? Let me think...\""
@@ -139,3 +148,59 @@
     TEXT "\n\"No pirate would willingly give up the key to such a treasure!\""
     JUMP L000
     ENDANSWER
+; --- F6: la runa riportata e riprestata (L190: la risposta originale a "rune", spostata qui) --
+L190:
+    IF d3:247 d3:0 OBJINPARTY d4:32769 NE EVAL
+    JUMP L200
+    ENDIF
+    IF d3:235 d3:247 d3:0 HASOBJ EVAL
+    JUMP L220
+    ENDIF
+    TEXT "\"The Rune of Honor? Why, it is on a pedestal in the center of town!\""
+    WAIT
+    TEXT "\n\n\"Even though the rune is our most prized possession, we do not guard it!\""
+    WAIT
+    TEXT "\n\n\"And dost thou know why not?\" "
+    JUMP L002
+L200:
+    TEXT "\"Ah, the Rune of Honor! Hast thou finished thy business with it, Avatar?\" "
+    ASKC "yn"
+    KEYWORDS "n"
+    ANSWER
+    TEXT "\"Then keep it as long as thy quest requires. Trinsic knows thou wilt return it.\""
+    JUMP L000
+    KEYWORDS "y"
+    ANSWER
+    ENDANSWER
+    DECL 0 VAR
+    ASSIGN d3:247 d3:0 OBJINPARTY EVAL
+    GIVE d3:247 EVAL d3:0 EVAL 0 VAR EVAL d3:235 EVAL
+    IF d3:235 d3:247 d3:0 HASOBJ d3:0 EQ EVAL
+    TEXT "\"Hmm? It seems to be buried in one of thy packs, Avatar. Take it out, and I'll gladly have it back.\""
+    JUMP L000
+    ENDIF
+    TEXT "He takes the rune with a little bow. \"Thou hast done the honorable thing, as I knew thou wouldst!\""
+    WAIT
+    TEXT "\n\n\"I'll keep it in my house for now, mind. A pedestal in the open square, with gargoyles abroad... well. Shouldst thou need it again, thou hast but to ask.\""
+    IF d3:235 d3:4 FLAG d3:0 EQ EVAL
+    ADDKARMA d3:5 EVAL
+    SETF d3:235 EVAL d3:4 EVAL
+    ENDIF
+    JUMP L000
+L220:
+    TEXT "\"The Rune of Honor is safe in my keeping. Dost thou need it again?\" "
+    ASKC "yn"
+    KEYWORDS "n"
+    ANSWER
+    TEXT "\"Then it stays with me.\""
+    JUMP L000
+    KEYWORDS "y"
+    ANSWER
+    ENDANSWER
+    IF d3:1 CANCARRY d3:247 d3:1 WEIGHT LT EVAL
+    TEXT "\"Thou art carrying too much, Avatar. Lighten thy load and come back for it.\""
+    JUMP L000
+    ENDIF
+    GIVE d3:247 EVAL d3:0 EVAL d3:235 EVAL d3:1 EVAL
+    TEXT "\"Take it, with Trinsic's blessing, and bring it home when thou art done.\""
+    JUMP L000
```

## Appendice B. Le traduzioni (61 voci nuove di `dialoghi.po`)

Dopo `u6it.py extract` le voci compaiono in `traduzione/dialoghi.po` con la `msgstr` vuota: queste sono le
proposte. `\n` è un a capo, `*` l'attesa di un tasto. Controllate con `tools/qa.py` su una copia del catalogo
(`scratchpad/f6/missioni/prj/traduzione/dialoghi.po`): 10887 voci, 0 errori, gli stessi 13 avvisi di oggi.
Una voce (`\n\n` di Ariana) resta vuota di proposito; le battute che le bozze riusano tali e quali
dall'originale hanno già la loro traduzione. Tutte quelle che contengono «à», «è», «ò», «ù» le ho viste giuste
nella pergamena dell'originale. *Nota del 9/10/2026: proposte superate. Valgono le voci di `traduzione/dialoghi.po` scritte nella F6.1, 61 nuove rispetto al catalogo di prima, che `f6/prove/f61/dialoghi/po_f61.py` rifà identiche: hanno i ritocchi della revisione (`PROGETTO_F6.md` §8.1) e le correzioni del collaudo, cioè le tre battute di Ariana senza la domanda finale («Venite ad ascoltarmi!», «…ora che sono un po' più grande.», «Non dimenticate di riportarmela quando avete finito!») e le righe `L110` di Tiberius e di Kenneth. Le due battute «tiratela fuori» non ci sono più.*

#### A015_Anya

```
EN \n\n"Tiberius the healer hath tended Matt since he was a lad. If any knoweth what might be done, 'tis he."
IT \n\n"Tiberius, il guaritore, ha in cura Matt da quando era ragazzo. Se qualcuno sa che cosa si può fare, è lui."

EN \n\n"By day he keepeth his shop north of here, and of an evening he taketh his supper with us."
IT \n\n"Di giorno sta nella sua bottega, qui a nord; la sera viene a cena da noi."

EN "My Matt hath lived in silence since he was a boy. Yet he hath felt our Ariana play, and 'twas thy doing."
IT "Il mio Matt vive nel silenzio da quando era bambino. Eppure ha sentito suonare la nostra Ariana, e il merito è vostro."

EN \n\n"Now he taps out her tunes on the tables while I serve. The customers stare. I think him the happiest man in Britain."
IT \n\n"Adesso batte le sue melodie sui tavoli mentre servo. I clienti lo guardano strano. Io dico che è l'uomo più felice di Britain."

EN "Thou art still trying for my Matt? Bless thee. Whatever comes of it, I'll not forget thy kindness."
IT "State ancora cercando un modo per il mio Matt? Che il cielo vi benedica. Comunque vada, non dimenticherò la vostra gentilezza."

EN Anya hurries over, wiping her hands on her apron. Her eyes are red, but she is smiling.\n*\n"I saw it, $G. Mine own Matt, with his hands on that old harpsichord, and our Ariana playing for him."
IT Anya vi viene incontro asciugandosi le mani nel grembiule. Ha gli occhi rossi, ma sorride.\n*\n"L'ho visto, $G. Il mio Matt, con le mani su quel vecchio clavicembalo, e la nostra Ariana che suonava per lui."

EN \n\n"Thou didst not find a spell. Thou didst find something better."
IT \n\n"Non avete trovato un incantesimo. Avete trovato qualcosa di meglio."

EN \n\n"And I've baked thee a cake."
IT \n\n"E vi ho preparato una torta."

EN "Ah, $G! I've kept thy cake for thee."
IT "Ah, $G! Vi ho tenuto da parte la torta."

EN  "But thou canst carry no more! Come back for it when thy pack is lighter."
IT  "Ma non riuscireste a portarla! Tornate a prenderla quando lo zaino sarà meno pieno."

EN \n\nShe presses the cake into your hands. "And put away thy gold. Not for this one."
IT \n\nVi mette la torta fra le mani. "E mettete via l'oro. Questa no."

```

#### A026_Tiberius

```
[parole] hear,deaf,matt  ->  udit,sord,sent,orec,matt,hear,deaf

EN "Matt, Anya's husband? A good man, and a patient one. He lost his hearing as a boy."
IT "Matt, il marito di Anya? Un brav'uomo, e paziente. Ha perso l'udito da ragazzo."

EN "So Anya hath asked thee too." Tiberius sighs.
IT "Dunque Anya l'ha chiesto anche a voi." Tiberius sospira.

EN \n\n"I have tried every spell I know upon him. I can mend wounds, purge poison, even raise the dead; but no spell in all the Compendium giveth back what was lost in childhood."
IT \n\n"Su di lui ho provato ogni incantesimo che conosco. So chiudere le ferite, purgare i veleni, perfino resuscitare i morti; ma nessun incantesimo del Compendio restituisce ciò che si è perso da bambini."

EN \n\n"And yet..." He rubs his chin. "At the midsummer fair I saw Matt tap his foot when the drummers played. What the ear cannot hear, the bones may yet feel."
IT \n\n"Eppure..." Si gratta il mento. "Alla fiera di mezza estate ho visto Matt battere il piede al ritmo dei tamburi. Ciò che l'orecchio non sente, forse le ossa lo sentono ancora."

EN \n\n"I am no musician. Ask the bards at the Conservatory: Kenneth knoweth more of music than any man in Britain."
IT \n\n"Io non sono un musicista. Chiedete ai bardi del Conservatorio: di musica Kenneth ne sa più di chiunque altro a Britain."

```

#### A011_Kenneth

```
[parole] matt,deaf,hear  ->  matt,sord,udit,sent,orec,deaf,hear

EN "Matt, Ariana's father? He comes to every concert she gives, and watches her hands as though he could hear them."
IT "Matt, il padre di Ariana? Non manca a un solo concerto della figlia, e le guarda le mani come se potesse sentirle."

EN "Tiberius sent thee? Then here is a bard's secret: music is not only for the ears."
IT "Vi manda Tiberius? Allora eccovi un segreto da bardo: la musica non è fatta solo per le orecchie."

EN \n\n"Every note is a trembling: of the string, of the wood, of the very air. Lay thy hand upon a harpsichord while it plays, and thou wilt feel each one."
IT \n\n"Ogni nota è un fremito: della corda, del legno, dell'aria stessa. Posate la mano su un clavicembalo mentre suona, e le sentirete tutte, una per una."

EN \n\n"Let Matt rest his hands upon the case, and the music will run through his fingers."
IT \n\n"Fate che Matt posi le mani sulla cassa, e la musica gli correrà fra le dita."

EN \n\n"But mark me: 'tis not my playing he longs for. It must be @Ariana who plays for him."
IT \n\n"Ma badate: non è la mia musica che desidera. Per lui deve suonare @Ariana."

```

#### A013_Ariana

```
[parole] retu  ->  rest,ripo,rend,retu

[parole] papa,fath,dad,matt  ->  pap,padr,matt,fath,dad

[\n\n] (resta com'e')

EN "Don't forget: tonight at the tavern I'm going to play for Papa!"
IT "Non dimenticatevelo: stasera alla taverna suono per papà!"

EN Ariana tugs at your sleeve. "Master Kenneth told me what you asked him. He says I should play the harpsichord for Papa, with Papa's hands on the wood, so he can feel the music."\n*\n"But I'm not good enough yet! What if I make a mistake? What if he doesn't feel anything?"\n*\n"Do you really think I can do it?" 
IT Ariana vi tira per la manica. "Il maestro Kenneth mi ha detto cosa gli avete chiesto. Dice che dovrei suonare il clavicembalo per papà, con le sue mani appoggiate sul legno, così lui sente la musica."\n*\n"Ma non sono ancora abbastanza brava! E se sbaglio? E se lui non sente niente?"\n*\n"Pensate davvero che ce la farò?" 

EN She looks down at her shoes. "Maybe when I'm bigger."
IT Si guarda le scarpe. "Forse quando sarò più grande."

EN She takes a deep breath and nods, very seriously. "All right. I'll do it."
IT Fa un respiro profondo e annuisce, serissima. "Va bene. Lo farò."

EN \n*\n"Now, before I lose my nerve!"
IT \n*\n"Adesso, prima che mi passi il coraggio!"

EN \n*\n"Tonight, when I go to help Mama at the tavern, I'll play for Papa. Will you come and listen?"
IT \n*\n"Stasera, quando vado ad aiutare la mamma alla taverna, suonerò per papà. Venite ad ascoltare?"

EN "You came! Papa's here. I'm going to play for him now."
IT "Eccovi! Papà è qui. Adesso suono per lui."

EN \n\nAriana takes her father by the hand and leads him to the old harpsichord in the corner. She lays his palms flat upon its wooden case, and sits down to play.
IT \n\nAriana prende il padre per mano e lo porta al vecchio clavicembalo nell'angolo. Gli posa i palmi aperti sulla cassa di legno, poi si siede a suonare.

EN \n\nShe plays 'Stones', the first song every bard learns: slowly at first, then sure and bright.
IT \n\nSuona 'Pietre', la prima canzone che ogni bardo impara: piano, all'inizio, poi sicura e limpida.

EN \n\nFor a long moment Matt's face does not change. Then his fingers tremble against the wood, and his lips part.
IT \n\nPer un lungo istante il volto di Matt resta immobile. Poi le sue dita tremano sul legno, e le labbra gli si schiudono.

EN \n\nHe closes his eyes. His foot begins to tap, out of time at first, then with every note.
IT \n\nChiude gli occhi. Il piede comincia a battere, prima fuori tempo, poi a ogni nota.

EN \n\nWhen the last note fades, Matt kneels and folds his daughter in his arms. Behind the bar, Anya stands with a tray forgotten in her hands, weeping.
IT \n\nQuando l'ultima nota si spegne, Matt si inginocchia e stringe a sé la figlia. Dietro il banco Anya è rimasta con un vassoio dimenticato fra le mani, e piange.

EN \n\nMatt looks up at you. He touches his heart, then the harpsichord, then raises his open hand to you: a sign even you can understand.
IT \n\nMatt alza gli occhi su di voi. Si tocca il cuore, poi il clavicembalo, poi vi tende la mano aperta: un segno che capite anche voi.

EN \n\nAriana wipes her eyes and grins at you. "He felt it! He felt my music!"
IT \n\nAriana si asciuga gli occhi e vi sorride. "L'ha sentita! Ha sentito la mia musica!"

EN  "And you heard me too, like you promised. I'm a little older now, aren't I?"
IT  "E mi avete sentita anche voi, come avevate promesso. Adesso sono un po' più grande, vero?"

EN "Papa taps my songs on the tables now. Mama says it drives the customers mad, but she's smiling when she says it."
IT "Adesso papà batte le mie canzoni sui tavoli. La mamma dice che fa impazzire i clienti, ma quando lo dice sorride."

EN "Papa can't hear. But he always watches me when I play."
IT "Papà non sente. Però quando suono mi guarda sempre."

EN "You still have the rune! Are you done with it now?" 
IT "Avete ancora la runa! Avete finito di usarla?" 

EN "Okay. But take good care of it!"
IT "Va bene. Ma trattatela con cura!"

EN She reaches for it, then frowns. "It's stuck at the bottom of a bag! Take it out first, then give it to me."
IT Allunga la mano, poi aggrotta la fronte. "Sta in fondo a una borsa! Prima tiratela fuori, poi datemela."

EN She takes the rune in both hands and tucks it carefully back into her pocket. "Thank you for bringing it back. Mama says a borrowed thing should always come home."
IT Prende la runa con tutte e due le mani e la rimette con cura in tasca. "Grazie di averla riportata. La mamma dice che le cose prese in prestito devono sempre tornare a casa."

EN "I'm looking after the Rune of Compassion again. Do you need it?" 
IT "Adesso la Runa della Compassione la custodisco di nuovo io. Vi serve ancora?" 

EN "Okay. I'll keep it safe."
IT "Va bene. La tengo al sicuro io."

EN "Here. Bring it back when you're done, all right?"
IT "Ecco. Riportatemela quando avete finito, va bene?"

```

#### A014_Matt

```
EN Matt's face lights up when he sees you. He drums a few notes of Ariana's song on the table, lays his hand over his heart, and bows his head to you.\n
IT A vedervi, il volto di Matt si illumina. Batte sul tavolo qualche nota della canzone di Ariana, si posa una mano sul cuore e china il capo davanti a voi.\n

```

#### A076_Whitsaber

```
[parole] retu  ->  rest,ripo,rend,retu

EN "Ah, the Rune of Honor! Hast thou finished thy business with it, Avatar?" 
IT "Ah, la Runa dell'Onore! Avete finito ciò che dovevate farne, Avatar?" 

EN "Then keep it as long as thy quest requires. Trinsic knows thou wilt return it."
IT "Allora tenetela finché la vostra impresa lo richiede. Trinsic sa che la riporterete."

EN "Hmm? It seems to be buried in one of thy packs, Avatar. Take it out, and I'll gladly have it back."
IT "Mmh? Pare sepolta in fondo a una delle vostre borse, Avatar. Tiratela fuori e la riprenderò volentieri."

EN He takes the rune with a little bow. "Thou hast done the honorable thing, as I knew thou wouldst!"
IT Prende la runa con un piccolo inchino. "Avete fatto la cosa onorevole, come sapevo che avreste fatto!"

EN \n\n"I'll keep it in my house for now, mind. A pedestal in the open square, with gargoyles abroad... well. Shouldst thou need it again, thou hast but to ask."
IT \n\n"Per ora la terrò in casa mia, badate. Un piedistallo in mezzo alla piazza, con i gargoyle in giro... insomma. Se vi servisse di nuovo, basta chiedere."

EN "The Rune of Honor is safe in my keeping. Dost thou need it again?" 
IT "La Runa dell'Onore è al sicuro presso di me. Vi serve di nuovo?" 

EN "Then it stays with me."
IT "Allora resta con me."

EN "Thou art carrying too much, Avatar. Lighten thy load and come back for it."
IT "Portate troppo peso, Avatar. Alleggeritevi e tornate a prenderla."

EN "Take it, with Trinsic's blessing, and bring it home when thou art done."
IT "Prendetela, con la benedizione di Trinsic, e riportatela a casa quando avrete finito."

```

## Appendice C. I JSON del portale

Riletti come JSON e provati su una copia del sito con `mappa/strumenti/controlla_traguardi.py` («tutto torna»).
Nel file vero vanno con l'indentazione di `catalogo.json` e `indizi.json` (un oggetto per riga, rientro di uno).

#### `catalogo.json`, «quest»: dopo `fuochi_fatui` (oggi l'ultima, riga 2106)

```json
{
  "id": "silenzio_matt",
  "titolo": "Il silenzio di Matt",
  "tipo": "secondaria",
  "ordine": 113,
  "luogo": "Britain",
  "sintesi": "Anya, che gestisce la Taverna del Cinghiale Blu, ha un solo desiderio: che il marito Matt, sordomuto da un incidente d'infanzia, senta suonare almeno una volta la figlia Ariana. Spera che tu conosca un incantesimo capace di ridargli l'udito.",
  "passi": [
   {
    "id": "promessa",
    "testo": "Hai promesso ad Anya di cercare un modo per ridare l'udito a Matt.",
    "condizione": {
     "tipo": "flag",
     "npc": 15,
     "bit": 1
    },
    "fonte": "mod/converse/A015_Anya.u6s (L005, SETF 1); src/converse/A015_Anya.u6s:54-61, 152-164"
   },
   {
    "id": "tiberius",
    "testo": "Tiberius, il guaritore, ti ha detto che nessun incantesimo restituisce ciò che si è perso da bambini; ma ha visto Matt battere il piede al ritmo dei tamburi, e ti ha mandato dai bardi.",
    "condizione": {
     "tipo": "flag",
     "npc": 15,
     "bit": 2
    },
    "fonte": "mod/converse/A026_Tiberius.u6s (parole hear,deaf,matt; L100, SETF 2 di Anya)"
   },
   {
    "id": "kenneth",
    "testo": "Kenneth ti ha svelato un segreto da bardo: con le mani sul legno del clavicembalo si sente ogni nota. Ma per Matt deve suonare Ariana.",
    "condizione": {
     "tipo": "flag",
     "npc": 15,
     "bit": 3
    },
    "fonte": "mod/converse/A011_Kenneth.u6s (parole matt,deaf,hear; L100, SETF 3 di Anya)"
   },
   {
    "id": "coraggio",
    "testo": "Hai fatto coraggio ad Ariana: suonerà per suo padre alla taverna, la sera.",
    "condizione": {
     "tipo": "flag",
     "npc": 13,
     "bit": 1
    },
    "fonte": "mod/converse/A013_Ariana.u6s (L150, L200-L201: SETF 1)"
   },
   {
    "id": "musica",
    "testo": "Alla Taverna del Cinghiale Blu Ariana ha suonato 'Pietre' per Matt, con le mani del padre posate sul clavicembalo. E lui l'ha sentita.",
    "condizione": {
     "tipo": "flag",
     "npc": 14,
     "bit": 1
    },
    "fonte": "mod/converse/A013_Ariana.u6s (L210-L211: SETF 1 e 0 di Matt, ADDKARMA 5); mappa/web/dati/oggetti_0.json (clavicembalo a 383,402,0)"
   },
   {
    "id": "grazie",
    "testo": "Anya ti ha ringraziato con le lacrime agli occhi, e con una torta.",
    "condizione": {
     "tipo": "flag",
     "npc": 15,
     "bit": 4
    },
    "fonte": "mod/converse/A015_Anya.u6s (L000, L230: SETF 4, ADDKARMA 5; L236: torta 131 con CANCARRY, SETF 5)"
   }
  ]
 },
 {
  "id": "rune_restituite",
  "titolo": "Le rune restituite",
  "tipo": "secondaria",
  "ordine": 114,
  "luogo": "Trinsic e Britain",
  "sintesi": "Due rune non le hai strappate a un nemico, le hai avute in prestito: quella dell'Onore dal piedistallo di Trinsic, dove Lord Whitsaber confida che chi la prende la riporti, e quella della Compassione dalle mani della piccola Ariana. Quando non ti servono più si possono restituire, e riavere se occorre.",
  "passi": [
   {
    "id": "onore",
    "testo": "Hai riportato la Runa dell'Onore a Lord Whitsaber, che la custodisce in casa sua.",
    "condizione": {
     "tipo": "flag",
     "npc": 76,
     "bit": 4
    },
    "fonte": "mod/converse/A076_Whitsaber.u6s (L190-L200: GIVE dal portatore, HASOBJ, SETF 4, ADDKARMA 5 la prima volta); src/converse/A076_Whitsaber.u6s:114-118"
   },
   {
    "id": "compassione",
    "testo": "Hai restituito la Runa della Compassione ad Ariana.",
    "condizione": {
     "tipo": "flag",
     "npc": 13,
     "bit": 2
    },
    "fonte": "mod/converse/A013_Ariana.u6s (L003, L230: GIVE dal portatore, HASOBJ, SETF 2, ADDKARMA 5 la prima volta)"
   }
  ]
 }
```

#### `catalogo.json`, passo `missione_avatar/otto_rune` (righe 23-41), al posto di quello di oggi

```json
{
 "id": "otto_rune",
 "testo": "Hai avuto fra le mani tutte le otto rune delle virtù.",
 "condizione": {
  "tipo": "posseduti",
  "obj": [
   242,
   243,
   244,
   245,
   246,
   247,
   248,
   249
  ],
  "min": 8
 },
 "fonte": "src/converse/A013_Ariana.u6s:121; src/converse/A064_Selganor.u6s:165; src/converse/A092_Antonio.u6s:107; le altre cinque sono oggetti della mappa (mappa/web/dati/oggetti_0.json, mappa/web/dati/oggetti_2.json); F6: «possedute almeno una volta» (cronista.py, posseduti_n con la memoria 'oggetti'), perché le rune dell'Onore e della Compassione si possono restituire"
}
```

#### `catalogo.json`, «traguardi»: dopo `bugia_ariana` (riga 3432)

```json
{
  "id": "musica_nelle_mani",
  "titolo": "Musica nelle mani",
  "descrizione": "Fai sentire a Matt, sordo da bambino, la musica di sua figlia.",
  "categoria": "virtù",
  "segreto": true,
  "condizione": {
   "tipo": "flag",
   "npc": 14,
   "bit": 1
  },
  "fonte": "mod/converse/A013_Ariana.u6s (L211: SETF 1 di Matt)"
 },
 {
  "id": "promessa_mantenuta",
  "titolo": "Promessa mantenuta",
  "descrizione": "Prometti ad Ariana di tornare ad ascoltarla, e ascoltala suonare per suo padre.",
  "categoria": "virtù",
  "segreto": true,
  "condizione": {
   "tipo": "tutte",
   "di": [
    {
     "tipo": "flag",
     "npc": 13,
     "bit": 4
    },
    {
     "tipo": "flag",
     "npc": 14,
     "bit": 1
    }
   ]
  },
  "fonte": "src/converse/A013_Ariana.u6s:75-77 (bit 4); mod/converse/A013_Ariana.u6s (L211: SETF 1 di Matt)"
 },
 {
  "id": "parola_d_onore",
  "titolo": "Parola d'onore",
  "descrizione": "Riporta a Lord Whitsaber la Runa dell'Onore, quando non ti serve più.",
  "categoria": "virtù",
  "segreto": false,
  "condizione": {
   "tipo": "flag",
   "npc": 76,
   "bit": 4
  },
  "fonte": "src/converse/A076_Whitsaber.u6s:114-118; mod/converse/A076_Whitsaber.u6s (L200: SETF 4)"
 },
 {
  "id": "in_buone_mani",
  "titolo": "In buone mani",
  "descrizione": "Restituisci ad Ariana la Runa della Compassione.",
  "categoria": "virtù",
  "segreto": false,
  "condizione": {
   "tipo": "flag",
   "npc": 13,
   "bit": 2
  },
  "fonte": "mod/converse/A013_Ariana.u6s (L230: SETF 2)"
 }
```

#### `indizi.json`: in coda (otto voci)

```json
"silenzio_matt/promessa": {
  "dove": {
   "luogo": "Britain",
   "x": 379,
   "y": 406,
   "z": 0,
   "png": 15,
   "ore": "dalle 8 all'una"
  },
  "indizi": [
   "Alla Taverna del Cinghiale Blu una moglie porta un desiderio che nessuno ha saputo esaudire: chiedetele della sua famiglia.",
   "Anya, la locandiera del Cinghiale Blu, vorrebbe che il marito Matt sentisse suonare la figlia: chiedetele di Matt e del suo desiderio, e promettetele di provarci.",
   "Alla Taverna del Cinghiale Blu, nella parte orientale di Britain, parlate con Anya mentre lavora (dalle 8 all'una di notte; nella sua ora libera non dà retta): chiedete «marito» o «Matt», poi «desiderio» (o «sordo», «silenzio») e rispondete sì. Il no costa 5 di karma, ma la domanda si può rifare."
  ],
  "fonte": "src/converse/A015_Anya.u6s:9-15, 46-61, 152-164; mod/converse/A015_Anya.u6s (L005, SETF 1); mappa/web/dati/personaggi.json (attore 15)"
 },
 "silenzio_matt/tiberius": {
  "dove": {
   "luogo": "Britain",
   "x": 362,
   "y": 364,
   "z": 0,
   "png": 26,
   "ore": "dalle 9 alle 21"
  },
  "indizi": [
   "Prima di cercare la magia, chiedete a chi cura i malati di Britain da una vita.",
   "Chiedete a Tiberius, il guaritore di Britain, di Matt o della sua sordità.",
   "Cercate Tiberius: dalle 9 alle 18 nella sua bottega, a nord della Taverna del Cinghiale Blu (verso 362,364), dalle 18 alle 21 a cena proprio alla taverna. Chiedetegli «Matt», «sordo» o «udito»: nessun incantesimo ridarà l'udito a Matt, ma vi manda dai bardi."
  ],
  "fonte": "mod/converse/A026_Tiberius.u6s (parole udit,sord,sent,orec,matt; L100, SETF 2 di Anya); mappa/web/dati/personaggi.json (attore 26)"
 },
 "silenzio_matt/kenneth": {
  "dove": {
   "luogo": "Britain",
   "x": 289,
   "y": 394,
   "z": 0,
   "png": 11,
   "ore": "dalle 7 alle 21"
  },
  "indizi": [
   "Chi vive di musica sa che non la si sente solo con le orecchie.",
   "Al Conservatorio chiedete di Matt a Kenneth, il maestro di Ariana.",
   "Al Conservatorio, a nord-ovest del centro di Britain, parlate con Kenneth (lì dalle 7 alle 19; dalle 19 alle 21 cena al castello) e chiedetegli «Matt» o «sordo»: vi spiega come far sentire la musica attraverso il legno del clavicembalo, e che a suonare deve essere Ariana."
  ],
  "fonte": "mod/converse/A011_Kenneth.u6s (parole matt,sord,udit,sent,orec; L100, SETF 3 di Anya); mappa/web/dati/personaggi.json (attore 11)"
 },
 "silenzio_matt/coraggio": {
  "dove": {
   "luogo": "Britain",
   "x": 290,
   "y": 394,
   "z": 0,
   "png": 13,
   "ore": "dalle 8 alle 21"
  },
  "indizi": [
   "Il segreto del bardo non basta: la piccola musicista ha bisogno di coraggio.",
   "Parlate con Ariana: vi chiederà se può farcela. Incoraggiatela.",
   "Parlate con Ariana (al Conservatorio dalle 8 alle 19, alla Taverna del Cinghiale Blu dalle 19 alle 21): appena vi saluta vi parla di suo padre (oppure chiedete «papà» o «Matt»). Rispondete sì: se è già al lavoro alla taverna suona subito, altrimenti suonerà la sera."
  ],
  "fonte": "mod/converse/A013_Ariana.u6s (L150, L200-L201, SETF 1); mappa/web/dati/personaggi.json (attore 13)"
 },
 "silenzio_matt/musica": {
  "dove": {
   "luogo": "Britain",
   "x": 378,
   "y": 406,
   "z": 0,
   "png": 13,
   "ore": "dalle 19 alle 21"
  },
  "indizi": [
   "La sera, quando la bambina aiuta la madre alla taverna, è il momento della musica.",
   "Fra le 19 e le 21 parlate con Ariana alla Taverna del Cinghiale Blu.",
   "Fra le 19 e le 21, quando Ariana è arrivata dal Conservatorio alla Taverna del Cinghiale Blu (il clavicembalo è a 383,402), parlatele: prende il padre per mano e suona per lui. Il karma sale di 5. Prima delle 19, o mentre è ancora per strada, vi ricorda solo l'appuntamento."
  ],
  "fonte": "mod/converse/A013_Ariana.u6s (L201, L210-L211: variabile 32 = 144; SETF 1 e 0 di Matt, ADDKARMA 5); mappa/web/dati/personaggi.json (attore 13: 19:00, lavoro 144, 378,406); mappa/web/dati/oggetti_0.json (156 a 383,402)"
 },
 "silenzio_matt/grazie": {
  "dove": {
   "luogo": "Britain",
   "x": 379,
   "y": 406,
   "z": 0,
   "png": 15,
   "ore": "dalle 8 all'una"
  },
  "indizi": [
   "Una madre e una moglie vorrà ringraziarvi.",
   "Tornate da Anya alla Taverna del Cinghiale Blu mentre lavora.",
   "Parlate con Anya alla Taverna del Cinghiale Blu (dalle 8 all'una di notte): vi ringrazia, il karma sale di 5 e vi regala una torta. Se l'Avatar non può portarla, ve la tiene da parte: tornate con lo zaino meno pieno."
  ],
  "fonte": "mod/converse/A015_Anya.u6s (L000, L230-L236: SETF 4 e 5, ADDKARMA 5, NEW 131 con CANCARRY)"
 },
 "rune_restituite/onore": {
  "dove": {
   "luogo": "Trinsic",
   "x": 410,
   "y": 739,
   "z": 0,
   "png": 76,
   "ore": "dalle 9 alle 19"
  },
  "indizi": [
   "A Trinsic si confida che chi prende la runa la riporti, quando ha finito.",
   "Quando non vi serve più, riportate la Runa dell'Onore a Lord Whitsaber.",
   "Con la Runa dell'Onore nella compagnia (può portarla chiunque, ma fuori dalle borse), parlate con Lord Whitsaber a Trinsic (sveglio dalle 9 alle 19; la mattina accanto al piedistallo, verso 410,739), chiedete «runa» o «restituire» e rispondete sì. La tiene in casa e ve la ripresta se gliela chiedete. Il karma sale di 5 la prima volta."
  ],
  "fonte": "src/converse/A076_Whitsaber.u6s:114-118; mod/converse/A076_Whitsaber.u6s (L190-L220); mappa/web/dati/personaggi.json (attore 76)"
 },
 "rune_restituite/compassione": {
  "dove": {
   "luogo": "Britain",
   "x": 290,
   "y": 394,
   "z": 0,
   "png": 13,
   "ore": "dalle 8 alle 21"
  },
  "indizi": [
   "Una bambina vi ha prestato il suo tesoro: le farà piacere riaverlo.",
   "Quando non vi serve più, riportate la Runa della Compassione ad Ariana.",
   "Con la Runa della Compassione nella compagnia (fuori dalle borse), parlate con Ariana (al Conservatorio dalle 8 alle 19, alla Taverna del Cinghiale Blu dalle 19 alle 21), chiedete «runa» o «restituire» e rispondete sì. Ve la ripresta se vi serve ancora. Il karma sale di 5 la prima volta."
  ],
  "fonte": "mod/converse/A013_Ariana.u6s (L003, L230-L240); mappa/web/dati/personaggi.json (attore 13)"
 }
```

#### `indizi.json`, ritocchi a due voci esistenti

- `missione_avatar/otto_rune`, terzo indizio (riga 29): in fondo, «Non serve averle tutte insieme: conta averle
  avute almeno una volta; quelle dell'Onore e della Compassione si possono restituire e farsi ridare.»
- `runa_onore/runa`, terzo indizio: in fondo, «Quando non vi serve più, riportatela a Lord Whitsaber: chiedetegli
  della runa.» (facoltativo; la voce dice già che restituirla è la cosa onorevole).

## Appendice D. Il cronista

In `mappa/cronista.py` (righe di oggi; il file si muove, ricontrollarle). Le due funzioni nuove sono quelle
provate su un oggetto finto in `scratchpad/f6/missioni/prova_cronista.py`.

```python
# posseduti_n() (2245-2254), ramo degli oggetti: anche gli oggetti chiave che il diario registra da sempre
            lista = {o for o in c.get('obj') or [] if intero(o) is not None}
            avute = set(pos.get('obj') or []) | (set(self.mem.get('oggetti') or []) & OGGETTI_CHIAVE)

# raccogli_condizioni() (2256-2280), in fondo: gli oggetti 'posseduti' chiesti dai passi delle missioni
        for q in self.catalogo.get('quest', []):
            for pa in q.get('passi', []):
                for c in nodi(pa['condizione']):
                    if c.get('tipo') == 'posseduti' and isinstance(c.get('obj'), list):
                        self.da_possedere |= {o for o in c['obj'] if intero(o) is not None}

# TRAGUARDI_GENERALI (3698-3699)
    T('g_rune_4', 'Metà del cammino', 'Ottieni quattro rune delle virtù.',
      {'tipo': 'posseduti', 'obj': RUNE, 'min': 4}, categoria='virtù'),
    T('g_rune_8', 'Le otto rune', 'Ottieni tutte le otto rune delle virtù (non serve averle con te tutte insieme).',
      {'tipo': 'posseduti', 'obj': RUNE, 'min': 8}, categoria='virtù'),
```

Poi `python3 cronista.py --scrivi-generali web/dati/traguardi_generali.json` (opzione a `cronista.py:3711`) e i
banchi del cronista delle fasi precedenti (`studio/TELEMETRIA.md:543`).
