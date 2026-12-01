# Critica della F6: fattibilità, collaudo e ordine

*8 ottobre 2026 · critica di `mappa/studio/PROGETTO_F6.md` (seconda stesura) e delle cinque ricerche in
`mappa/studio/_lavoro/f6/`. Ho letto il progetto per intero e le ricerche nelle parti che il progetto riassume, e ho
controllato sul codice ogni affermazione da cui dipendono fattibilità, collaudo e ordine dei lavori.*

Nel progetto ho scritto solo questo file. Le verifiche le ho fatte con script in scratch
(`/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f6/critica_fatt/`): Alla fine ho chiuso i processi per PID e
cancellato la copia.

| Abbreviazione | Percorso |
|---|---|
| `P6:` | `mappa/studio/PROGETTO_F6.md` |
| `f6/` | `mappa/studio/_lavoro/f6/` |
| `N:` | `scummvm-it/engines/ultima/nuvie/` |
| `W:` | `mappa/web/` |
| `src/`, `mod/` | `src/converse/`, `mod/converse/` |
| scratch | `/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/` |

Le righe citate le ho rilette oggi sui file. La gravità è **grave** quando il rilievo fa fallire un passo o gli fa
dare un risultato sbagliato, **media** quando costa lavoro o qualità ma si corregge strada facendo, **minore** quando
basta una riga o una precisazione.

---

## 0. In breve

**Il nucleo regge.** I bit prenotati sono davvero liberi, i dialoghi restano lontani dal limite dell'originale, gli
opcode hanno tutti un precedente nei listati originali, e il sito ha già quasi tutti i tipi di condizione che
servono (§1). Il lavoro dei dialoghi si può fare così com'è disegnato.

**I problemi stanno intorno al nucleo.** Quattro sono gravi:

1. **G1.** Il materiale da cui il progetto dipende sta solo nella `/tmp`, che è un tmpfs: l'interprete dei
   listati, i 23 listati delle reazioni, gli script che preparano i salvataggi di prova. Si è già perso una volta.
2. **G2.** Il piano di collaudo presuppone salvataggi che non esistono.
3. **G3.** Nel filo dei fiori di Manrel, chi dice la verità perde 5 punti di karma, ogni volta, se porta un
   qualunque mazzo di fiori. Nel mondo ce ne sono altri 29, identici.
4. **G4.** La correzione delle agende in ScummVM (D40 a) poggia su codice di Nuvie commentato che **non fa ciò
   che fa l'originale**. Taynith va a Paws solo il giorno 5, come ci si aspetta dal suo
   orario, mentre quel codice ce la manderebbe ogni notte. Proprio il difetto che la D40 vuole togliere, il
   bancone di Dr Cat chiuso ogni notte, resterebbe.

Ci sono poi sei rilievi medi e nove minori.

| # | Gravità | Rilievo | Correzione in breve |
|---|---|---|---|
| G1 | grave | interprete, listati delle reazioni e script di prova solo in un tmpfs | salvarli nel progetto subito; l'interprete in `tools/` nella F6.0 |
| G3 | grave | Manrel punisce la verità (−5 ripetibile) | togliere `SUBKARMA` dal ramo «fiori nello zaino» |
| G4 | grave | la versione commentata delle agende ≠ originale (provato) | una regola nuova, presa dall'originale; provare i 7 giorni |
| M1 | media | il sito sceglie l'agenda senza il giorno, in tre file | renderlo giusto per l'originale prima della F6.4 e della F6.6 |
| M2 | media | le comodità nuove fanno uscire dalla modalità purista chi ci stava | la chiave mancante segue la purista |
| M3 | media | P-B2 mostra che nell'originale `DELETE` prende dalle borse: il progetto dice «non provato» | aggiornare; valutare `DELETE`+controllo+`NEW` per D31 e rune |
| M4 | media | il controllore dei traguardi si rompe con la F6.0, e la D3 (a) sottostima che cosa cambiare | toccare anche `traguardi_verificati.md` e i conteggi fissi |
| M5 | media | le stime, sommate con la scala dichiarata, non tornano | F6.2 M-L, F6.4 L, F6.6 L; totale espresso in sessioni |
| m1-m9 | minore | Finn, tipi di evento nel diario, F6.8 e cronista, fuoco fatuo nell'originale, limite misurato su un solo file, «unico segnale», cifre di Anya, menu di Iolo, R01 contro `otto_rune` | §4 |

---

## 1. Che cosa ho verificato e regge

- **I bit prenotati sono liberi.** `bit.py` ha letto ogni `FLAG`, `SETF` e `CLEARF` dei 200 listati di `src/` e dei
  22 di `mod/`. Per tutti i 40 personaggi della tabella `P6:128-159` i bit nuovi non sono usati, con due sole
  eccezioni volute: il bit 0 di Matt (D7, `src/A014_Matt.u6s:11`) e il bit 1 di Shubin, già fatto
  (`mod/B054_Shubin.u6s:107`, `114`). Restano fuori solo i quattro accessi a bit variabili del menu di Iolo
  (`src/A004_Iolo.u6s:187`, `200-203`). Nei dati del sito (`catalogo.json`, `traguardi_nuovi.json`,
  `traguardi_generali.json`, `indizi.json`) le stesse due coppie, 14/0 (`volti_di_britain`) e 153/1 (la torta),
  sono le uniche già usate. Nel Lua di Ultima VI c'è solo il bit 7 di Quenton (`seance.lua:7`; gli altri
  `talk_flag` sono di Martian Dreams, `scripts/md/dreamworld.lua`). Nel C++ c'è solo il bit 5 di Lord British
  (`N:usecode/u6_usecode.cpp:1196`).
- **Le lunghezze di oggi sono quelle del progetto.** Le ho misurate sulla build (`build/ul6/CONVERSE.A/B`,
  decompressi): Gideon 8235, Lord British 7837, Dr Cat 7445, Yorl 7082, Horance 6296. I listati della F6.5 che il §2.4 non elenca restano
  lontani: Homer 5653, Dezana 5307, Ephemerides 5053.
- **Nessun limite di struttura in `u6conv`.** I salti sono a 32 bit (`tools/u6conv.py:313`). Le posizioni delle
  tabelle si allargano da sole se non stanno più nel loro formato (`:285-305`). Il testo singolo più lungo della
  build è di 1810 byte (Mariah) e l'originale lo regge già. Il controllo del D1 va dove dice il progetto: `b =
  u6conv.assemble(sc)` è a `tools/u6it.py:473`.
- **Il motore fa ciò che il progetto dice.** In ScummVM `GIVE` toglie e crea anche se chi dà non ha l'oggetto
  (`N:core/converse_interpret.cpp:703-720`); `HASOBJ` accetta l'attore 235, cioè chi parla (`:991-998`);
  `OBJINPARTY` ignora la qualità (`:1077`). `WORLDMAP.BMP` è davvero 128×128: 16384 byte dopo l'intestazione LZW,
  verificato decomprimendo `ul6/WORLDMAP.BMP`. W è libero nella mappa dei tasti: c'è solo `M+w`
  (`N:metaengine.cpp:183`). Le comodità sono otto (`N:misc/comforts.h:59-66`). Il «Salvataggio Originale» si
  guasta come descritto (`N:save/save_game.cpp:61-62`, `156`; `N:nuvie.cpp:294-305`).
- **I difetti dell'originale sono veri.** Tiberius resuscita senza togliere l'oro a chi lo ha: `ELSE JUMP L021`,
  senza `DELETE` (`src/A026_Tiberius.u6s:321-325`). Charlotte guarda solo il primo membro: la variabile 0 cresce, ma
  il ciclo non torna indietro (`src/A095_Charlotte.u6s:132-152`).
- **Il sito ha già le condizioni per i traguardi delle botteghe.** `conteggio` accetta un elenco di `k1`
  (`mappa/aggregati.py:1555-1580`), e le metriche `oro_speso`, `acquisti` e `vendite` sono contate per personaggio
  (`aggregati.py:435-470`). Gli id nuovi sono liberi nel catalogo, e gli ordini 113-114 pure: oggi l'ultimo è 112,
  `fuochi_fatui`. «Cosa fare adesso» legge già le fasce orarie di `dove.ore` (`W:assets/diario.js:693-727`): la
  scena di Matt in cima solo fra le 19 e le 21 funziona senza codice nuovo.

---

## 2. Rilievi gravi

### G1. Il materiale della F6 sta solo in un tmpfs

**Che cosa dice il progetto.** «Nel progetto non è stato toccato nulla» (`P6:23`). Il prototipo delle botteghe
della prima stesura «è andato perso al riavvio della macchina» (`P6:478`). L'interprete entra in `tools/` solo
nella F6.6 (`P6:629`), anche se «conviene cominciare dall'interprete» (`P6:638`).

**Che cosa ho verificato.**

- La `/tmp` è un tmpfs (`df -h /tmp`): si svuota a ogni riavvio.
- Stanno solo in scratch:
  - l'interprete nuovo, circa 600 righe, con `estrai.py`, `misura.py`, `mostra.py` e `formato.py`
    (`f6/botteghe.md:14-25`; scratch `f6/botteghe/`);
  - i 23 listati modificati delle reazioni e `reazioni.py`, con le stringhe esatte. Il documento dice:
    «Le stringhe esatte stanno in scratch, `reazioni.py`; le 23 copie dei listati modificati in `listati/`»
    (`f6/reazioni.md:485-486`);
  - gli script che preparano i salvataggi di prova (`scenario.py`, `rune_salvate.py`, `prep.py`,
    `prepara.py`) e la prova del cronista sull'oggetto finto (`f6/missioni.md:187-190`, `228-234`);
  - (`f6/motore.md:37`).
- È già successo: la ricerca sul motore ha dovuto rifare tutte le prove del giorno prima, perché «non esistevano
  più in scratch» (`f6/motore.md:11-12`).
- Le bozze di Matt e delle rune sono al sicuro, perché l'appendice A di `f6/missioni.md` le riporta come diff
  intere. Le reazioni invece sono nel documento solo come testi e punti d'innesto: gli `IF` composti, i `JUMP` e le
  etichette `L900` andrebbero riscritti.

**Perché conta.** Se la macchina si riavvia prima della F6.0, si perdono:

- l'interprete, che il progetto vuole usare per collaudare tutti i dialoghi;
- gli strumenti per preparare le prove.

Rifarli costa almeno una sessione, e le prove fatte non sarebbero più ripetibili.

**Correzione.**

- **Prima di ogni altro lavoro**, copiare in una cartella privata del progetto, per esempio
  `mappa/studio/_lavoro/f6/prove/`, e fuori dal repository pubblico come i `.po`, perché i listati contengono testo
  di Origin:
  - gli script e i JSON di `f6/botteghe/`, `f6/missioni/` (con `bozze/` e `json/`), `f6/reazioni/` (con
    `listati/`), `f6/fili/` e `f6/motore/exe/`;
  - **non** le copie del gioco, le cache e le schermate grandi.
- Spostare l'interprete in `tools/u6interp.py` (D37 a) già nella F6.0, non nella F6.6: così serve davvero ai
  collaudi della F6.1-F6.5, come chiede `P6:638`.

### G2. Il collaudo presuppone salvataggi che non esistono

**Che cosa dice il progetto.**

- (`P6:631`, `541`, `604`).
- Per le reazioni «conviene partire da un salvataggio vero che li abbia», cioè rune, Beh Lem e Sherry
  (`f6/reazioni.md:775-776`). Serve anche «R01 vera con le rune vere» (`f6/reazioni.md:903`; `P6:601`).
- In ScummVM i collaudi partono da una partita nuova, con i bit messi dal menu di Iolo (`f6/missioni.md:628-631`).

**Che cosa ho verificato** (tutto in sola lettura).

- `build/ul6/SAVEGAME` è identico a `ul6/SAVEGAME`: è il salvataggio del pacchetto, con tutti i flag a zero e
  karma 81.
- `cronaca.sqlite` ha zero partite.
- L'unico salvataggio ScummVM è un autosalvataggio del 24/9, alle 8:01 del 4 luglio 161: flag a zero, karma 75.
- Il menu di Iolo, usato per i bit, segna la partita «con aiuti»: `N:core/converse_interpret.cpp:597-600` manda
  l'evento `iolo_flag`, e il cronista lo registra (`mappa/cronista.py:2033-2060`; `mappa/studio/TELEMETRIA.md:174`).
  Per una copia del sito non è un danno, ma i traguardi del collaudo usciranno col segno degli aiuti.

**Perché conta.**

- La verifica della F6.8 non ha un salvataggio originale da confrontare. «Archivio fatto» vuol dire che la funzione
  c'è, non che ci sono i dati.
- Gli stati che servono alle reazioni non si possono preparare scrivendo solo OBJLIST: le otto rune insieme,
  Beh Lem e Sherry nella compagnia, la lingua gargoyle, Quenton in pace. Gli inventari stanno negli `OBJBLK`
  (`traduzione/bug_originali.md:190-192`).
- In ScummVM ogni prova riparte da zero, a mano.

**Correzione.** Un **banco di salvataggi di prova** come lavoro della F6.0, da tenere nel progetto (G1):

1. un generatore, nato da `scenario.py`, che da `ul6/SAVEGAME` scriva cartelle `SAVEGAME` con:
   - le rune nello zaino o nelle borse;
   - le otto rune insieme;
   - la lingua gargoyle a 0x1c4f;
   - il karma a 15, 30 e 50;
   - i bit di Quenton e Michael;
   - i personaggi spostati accanto alla compagnia;
3. **anticipare la parte S della F6.8**, cioè il percorso dei file e l'errore vero (`f6/motore.md:601-602`), alla
   F6.0 o alla F6.1. Così gli stessi salvataggi si caricano anche in ScummVM e i collaudi della F6.1-F6.5 usano
   gli stessi stati, senza il menu di Iolo. La verifica completa della F6.8 (M) resta alla fine,
   quando la campagna del punto 2 esiste.

### G3. Il filo dei fiori di Manrel punisce chi dice la verità

**Che cosa dice il progetto.** A «Avete lasciato i fiori sulla tomba?», chi risponde sì «con i fiori nello zaino»
perde 5 di karma, a ogni bugia (`P6:352`; D22 a `P6:797-801`; D23 a `P6:805`; `f6/fili.md:135-136`).

**Che cosa ho verificato.**

- La condizione è `OBJINPARTY 139`, i mazzi di fiori (`f6/fili.md:136`).
- I mazzi del mondo sono **29 oltre a quello di Manrel**:
  - 25 in superficie (`W:dati/oggetti_0.json`), sette dei quali a Britain, per esempio a 366,404 e a 370,404,
    accanto alla Taverna del Cinghiale Blu;
  - 2 al livello 2, e uno di questi sta davanti alla cripta di Beyvin, a 220,151 (`W:dati/oggetti_2.json`);
  - 1 al livello 3 e 1 al livello 4.
- Manrel crea i suoi con qualità 0 (`src/A040_Manrel.u6s:111`). Nessun mazzo del sito ha una qualità diversa.
- In ScummVM `OBJINPARTY` non guarda neppure la qualità (`N:core/converse_interpret.cpp:1077`).
- Il dialogo non può distinguere i fiori di Manrel da tutti gli altri.

**Perché conta.** Chi posa i fiori sulla tomba e raccoglie il mazzo che sta davanti alla cripta, o ne ha preso uno
a Britain, risponde il vero e perde 5 punti. Ogni volta che glielo si richiede, nella città dell'Onestà. È il
contrario dello scopo del filo, e contraddice la regola 5 del progetto, per cui un dialogo non deve attribuire una
colpa che non può sapere (`P6:111`).

**Correzione.**

- Nel ramo «fiori nello zaino» niente `SUBKARMA`. Basta una battuta neutra, per esempio «Quelli? Spero non siano
  i miei…», e la domanda torna la volta dopo.
- Il +2 con la Runa dell'Onestà (D22 a) può restare: sbaglia al più in favore del giocatore.
- La penalità resta solo per Karina, dove la prova è affidabile: il bit 0 di Penumbra si accende al primo
  colloquio (`mod/A041_Penumbra.u6s:18`).
- Da riportare nella D22 e nella D23. Il totale delle penalità passa a «−2 a ogni bugia a Karina».

### G4. Le agende col giorno: la versione commentata di Nuvie non è l'originale

**Che cosa dice il progetto.**

- In ScummVM «la versione che guarda il giorno c'è già, commentata» (`P6:484`; D40 a, `P6:910-912`, S-M).
- Una delle due ragioni della D40 è «il bancone di Dr Cat chiuso ogni notte» invece che una volta la settimana
  (`P6:484`, `912`).
- Per l'originale, il bancone «chiude … dalla sera del giorno 5 al mezzogiorno del 6» (`f6/botteghe.md:371`).
- Il collaudo è previsto «ai giorni 2, 4 e 6» (`P6:603`).

**Che cosa ho verificato nel codice.**

- Il codice attivo prende l'ultima voce dell'ora, senza il giorno (`N:actors/actor.cpp:1270-1288`).
- Il codice commentato è **due funzioni**:
  - `getSchedulePos(hour, day_of_week)` (`:1290-1318`, con un resto di debug, `if(id_n == 133)`, a `:1296-1297`);
  - una seconda `getSchedulePos(hour)` (`:1320-1350`), con lo stesso nome di quella attiva ma un'altra
    semantica: torna all'inizio delle voci di quell'ora.
- Anche il giorno in `updateSchedule` è commentato (`:1234`, `1237`, `1246`).
- Il codice commentato sceglie il giorno **solo fra le voci della stessa ora**. Quando un'ora ha una voce sola
  legata a un giorno, la restituisce ogni giorno:
  - Taynith ha `[20, giorno 5]` a 405,587, Paws, e nessun'altra voce alle 20;
  - Thindle ha `[19, giorno 7]` (`W:dati/personaggi.json`, voci 136 e 100);
  - con il codice commentato Taynith andrebbe a Paws ogni sera alle 20, esattamente come oggi.

**Che cosa ho verificato nell'originale** (§9, prove T4 e T5). Con la compagnia accanto a Taynith, a Yew:

- il **giorno 3**, dalle 19:56 alle 20:28, Taynith resta fra 250,167 e 253,167;
- il **giorno 5**, alle 20:20, è già a 247,186, in cammino verso sud.

Nell'originale la voce `[20, 5]` vale dunque solo il giorno 5. Con la compagnia a Paws, invece, Taynith partita da Yew
non si è mossa in due ore di gioco, nemmeno il giorno 5 (T2), mentre Mandrake, che si allontanava dalla compagnia,
si è spostato (T2). Infine, alle 12 di un giorno senza voce, il giorno 5, nessuno si sposta: zingari e Mandrake
restano dov'erano (T3).

**Perché conta.**

- La D40 (a), così come è scritta, non toglie il difetto che la motiva: il bancone di Dr Cat resterebbe chiuso
  ogni notte, e Thindle a cena ogni sera.
- L'impegno S-M presuppone di riattivare del codice. Va invece scritta una regola nuova e provata.
- L'affermazione di `f6/botteghe.md:371` sull'originale dipende anche da dove sta il giocatore: se aspetta a Paws,
  Taynith non arriva.
- P-B1 ha provato solo l'ora 12 dei giorni 2 e 4. Quei due casi non distinguono le regole possibili.

**Correzione.**

1. La regola dell'originale, ricavata dalle prove: a ogni cambio d'ora valgono solo le voci di quell'ora con giorno 0 o
   con il giorno della settimana di oggi; se non ce n'è nessuna, il personaggio resta dove si trova. In una
   partita continua equivale a «l'ultima voce della settimana non successiva ad adesso», con le voci a giorno 0
   ripetute ogni giorno. È questa che ScummVM deve calcolare, anche al caricamento, quando ricostruisce la
   posizione dall'agenda.
2. Scriverla nuova in `Actor::getSchedulePos`, invece di riattivare il blocco commentato. Impegno M, non S-M.
3. Il collaudo: i giorni da 1 a 7, alle ore 0, 12, 19 e 20, per i sette personaggi con voci legate a un giorno
   (100, 133-137, 180), più il cambio di giorno a mezzanotte e un caricamento.
4. Al §3.8 e alla riga di `motori.json` aggiungere che nell'originale un personaggio lontano, diretto verso un posto
   vicino alla compagnia, può non arrivare. Il sito dirà «secondo l'agenda» e non «adesso è chiuso» per Dr Cat. *Nota dell'8/10/2026 (F6.0): il limite è misurato, e la T2 lo faceva sembrare più grande (la nota al §9, T2). Nel sito è fatto: per Dr Cat «secondo l'agenda», e «può non arrivare» solo oltre la distanza misurata (`agendaForseNonArriva`, `mappa/web/assets/comune.js:307-320`; `PROGETTO_F6.md` §3.8).*
5. La stessa regola va nel sito (M1).

---

## 3. Rilievi medi

### M1. Il sito sceglie l'agenda senza guardare il giorno

**Verificato.** Tre funzioni prendono l'ultima voce dell'ora senza il giorno, cioè la regola di ScummVM di oggi:

- `oraAttivita`, la Mappa (`W:assets/app.js:387-393`);
- `voceAgenda`, «Cosa fare adesso» (`W:assets/diario.js:685-691`);
- l'agenda dei Personaggi (`W:assets/personaggi.js:506-519`).

**Perché conta per l'ordine.**

- La F6.4 scrive gli indizi del filo di Karina, una zingara (`P6:355`).
- La F6.6 fa lo strato «Botteghe» con zingari, Mandrake e Thindle, che hanno banco.

Il progetto mette «la Mappa che guarda il giorno» solo nella F6.7 (`P6:630`), e fra i file toccati c'è solo
`app.js`. Gli indizi e il listino della F6.4 e della F6.6 nascerebbero quindi sulla regola sbagliata per l'originale.

**Correzione.**

- Le tre funzioni con la regola di G4, prima della F6.4. È un lavoro S, solo del sito.
- Finché la D40 non è fatta, in ScummVM si conserva l'altra regola: `vivo.json` porta il motore.
- Gli indizi di Karina scrivono i giorni: Yew, Trinsic, Britain.

### M2. Le comodità nuove fanno uscire dalla modalità purista

**Verificato.**

- La modalità purista non si salva: si deduce controllando che ogni comodità sia al valore purista
  (`N:misc/comforts.cpp:156-162`).
- Una chiave assente dal file `preferenze` lascia il valore di serie, che per le comodità è «accesa»
  (`comforts.cpp:108-120`, `246-270`).

**Perché conta.** Chi gioca in modalità purista, dopo la F6.7, si ritrova accese `mappa_mondo` e `canto_bardo`
(`P6:117`, `519`, `433`): il tasto W risponde e il bardo canta. `vivo.json` riporta `purista: 0`. Non si rompe una
partita, ma una scelta del giocatore.

**Correzione.**

- In `preferences_reset`: se il file contiene tutte le chiavi della versione precedente al valore purista, le
  chiavi nuove prendono anch'esse il valore purista.
- In alternativa, una chiave `purista=si` nel file.
- Una riga in `mappa/studio/COMODITA.md` e nella F6.7.

### M3. Nell'originale `DELETE` prende dalle borse: il progetto non usa la prova P-B2

**Che cosa dice il progetto.**

- «Shubin e Papà prendono invece l'oggetto con `DELETE` dal portatore: con una borsa, nell'originale, non è provato»
  (`P6:451`; prova in `P6:591`).
- La regola 2 preferisce `GIVE` a `DELETE` più `NEW` «perché se `DELETE` nell'originale non prende dalla borsa, `NEW`
  creerebbe una seconda runa» (`P6:108`; `f6/missioni.md:439-440`).

**Verificato.** La prova P-B2 delle botteghe dice il contrario, almeno per l'oro. Dupre ha 30 monete solo nella
borsa e compra una birra da Anya; dopo, la borsa ne ha 27 (`f6/botteghe.md:369`, `393-397`). Anya prende l'oro
proprio con `DELETE` dal membro scelto (`src/A015_Anya.u6s:226`).

**Perché conta.**

- La prova chiesta per Shubin e Papà ha già una risposta per gli oggetti impilabili. Resta da fare solo con un
  oggetto che non si impila.
- C'è una correzione migliore per la D31 e per le rune: `DELETE` dal portatore, poi un nuovo `OBJINPARTY` (deve
  dare 32769), e solo allora `NEW` al personaggio, il premio e il bit.
  - Se l'originale toglie dalla borsa anche gli oggetti non impilabili, la consegna riesce e la
    battuta «tiratelo fuori» non serve più.
  - Se non li toglie, il controllo lo vede, e si ricade nella battuta di oggi senza duplicare nulla.

**Correzione.**

- Aggiornare `P6:108`, `451` e `591` citando P-B2.
- Decide fra le due forme per D31, Shubin e Papà.

### M4. Il controllore dei traguardi si rompe già nella F6.0

**Verificato.**

- La F6.0 cambia il testo di `kal_lor` in `W:dati/traguardi_nuovi.json` (`P6:465`, `623`).
- `mappa/strumenti/controlla_traguardi.py` pretende che titolo e descrizione siano uguali al documento
  `mappa/studio/traguardi_verificati.md`, riga per riga (`:347-349`). La riga del documento è la 209.
- Dopo la sola modifica del JSON, il controllore dirà «descrizione diverso dal documento».
- La D3 (a) dice di aggiornare «i conteggi di `controlla_traguardi.py:41`, `44`» per i traguardi delle botteghe
  (`P6:682`). Ma il controllore fissa anche:
  - le 248 righe (`:337-338`, `587-588`);
  - i conteggi per categoria e segreti (`STUDIO`, `:47-49`).

**Correzione.**

- La F6.0 tocca anche `traguardi_verificati.md:209`.
- La F6.6 aggiorna nel controllore le righe 41, 44, 47-49, 337 e 587, e il numero 248 in `mappa/LEGGIMI.md`
  (tabella delle parti).

### M5. Le stime, sommate, non tornano con la scala dichiarata

**Verificato.** La scala è «S = una sessione, M = da due a quattro» (`P6:35`). Con questa scala:

- **F6.4**: sei fili S (`P6:350-355`), più l'obolo (S) e la carità (S), più catalogo e indizi di sei missioni. È
  almeno sette sessioni, cioè L. Il progetto dice M (`P6:627`; `f6/fili.md:425`: «sei proposte S, cioè M»).
- **F6.6**: le parti elencate in `f6/botteghe.md:550-561` (S-M, M, S, M, S-M, S, S, S) sommano almeno dieci
  sessioni, cioè L. Il progetto dice M-L (`P6:629`).
- **F6.2**: R1 è M e il sito è S-M (`P6:340`), quindi da 3 a 7 sessioni, cioè M-L. Il progetto dice M (`P6:625`).
- **Totale**: sommando i minimi di ogni passo si arriva a una trentina di sessioni. Il progetto scrive solo «L»
  (`P6:633`).

**Correzione.** Ristimare F6.2 M-L, F6.4 L e F6.6 L, e scrivere il totale in sessioni, con i minimi e i massimi.
Se gli S dei fili condividono una build e un collaudo, dirlo e stimare quanto si risparmia: non darlo per
scontato.

### M6. La resurrezione gratis «vale», ma nell'originale non è provata

**Verificato.**

- In ScummVM vale dal codice: il listato salta alla resurrezione senza `DELETE` (`src/A026_Tiberius.u6s:321-325`),
  e `RESURRECT` non tocca l'oro (`N:core/converse_interpret.cpp:744-760`).
- Per l'originale c'è solo il listato. P-B5 è facoltativa, perché «il listato basta per decidere» (`P6:453`, `596`;
  `f6/botteghe.md:403-404`).
- Ma l'opcode `RESURRECT` dell'originale non l'ha letto nessuno, e la regola del lavoro chiede di verificare nell'originale ciò
  che si fa dire a un dialogo.

**Correzione.** P-B5 diventa obbligatoria prima della D32: un compagno morto in borsa e 400 monete al portatore.
Costa S con il banco di G2. Se l'originale già toglie l'oro, la D32 si riduce a ScummVM, o non serve.

---

## 4. Rilievi minori

- **m1. Finn non dice mai di chiamarsi Finn.** Alla chiave del nome risponde «Sono Lord British. Ma non ditelo a
  nessuno» (`src/B064_Finn.u6s:14-17`), e nessun altro listato lo nomina. Accendere il suo bit 0 (D34, `P6:457`,
  `873-876`) mostrerebbe sullo schermo un nome che il gioco non dà mai, e guasterebbe la battuta. Mortude invece
  dice il proprio nome (`src/B002_Mortude.u6s:14-16`). **Correzione**: D34 solo per Mortude. Finn resta «aperto,
  voluto» in `bug_originali.md:142`.
- **m2. I tipi di evento nuovi del diario non hanno un posto nella pagina.**
  - Le reazioni introducono il tipo `reazione` (`f6/reazioni.md:815`); la strofa del canto entra nella Cronaca con
    un tipo non detto (`f6/motore.md:315`).
  - Il Diario conosce i tipi da una tabella fissa (`W:assets/diario.js:20-31`): un tipo sconosciuto prende la
    pergamena «Altro» (`:203`, `319`) e non ha un filtro (`:504`).
  - **Correzione**: la F6.2 e la F6.7 aggiungono `reazione` e `canto` a `TIPI`, con nome, tessera e famiglia.
  - Va detto anche se una reazione al karma che si riaccende scrive una riga nuova. La memoria degli «sentiti»
    dice di no (`f6/reazioni.md:850-851`), ma il §10.2 non lo dice.
- **m3. La F6.8 e il cronista.** Il cronista la tratta come un caricamento all'indietro, e nella lettura
  «la storia» il tratto ScummVM risulta abbandonato (`mappa/cronista.py:152`). Inoltre, nell'originale un salvataggio
  «più avanti» caricato a sessione aperta non si riconosce (`mappa/LEGGIMI.md:165-166`). **Correzione**: scrivere
  in `LEGGIMI.md` e nel Manuale che il passaggio va dall'originale a ScummVM e non torna indietro (`P6:543`), e provare
  questo giro nella verifica M della F6.8.
- **m4. R26 (Shamino e il fuoco fatuo) presuppone che nell'originale il byte 201 non si azzeri**
  (`f6/reazioni.md:462-464`); nell'originale non è provato (`f6/fili.md:264`). C'è un indizio a favore: lo Xiao
  originale legge il bit 3 del 201 per l'ottavo cerchio (`src/A036_Xiao.u6s:243`). **Correzione**:
- **m5. (`f6/reazioni.md:295-312`). Per `CONVERSE.B` è un'inferenza: probabile, ma va scritta così. **Correzione**:
  - nella riga di `motori.json`, «misurato su Lord British»;
  - nella F6.0, un caso in `tools/test_build.py` fra «i vincoli devono scattare» (`:53-68`): un listato `mod`
    gonfiato a 10240 byte deve dare `BuildError`.
- **m6. «Nell'originale le reazioni al karma basso sono l'unico segnale nel gioco»** (`P6:338`, `565`): non è così. Gli
  otto altari salutano secondo la fascia di karma (per esempio `src/B096_Justice.u6s:10-18`), e Penumbra la legge
  a pagamento (`mod/A041_Penumbra.u6s:262-291`). **Correzione**: «uno dei pochi segnali, e l'unico spontaneo».
- **m7. Le cifre di Anya non coincidono fra i documenti.**
  - Con Matt: 6374 (`P6:174`; `f6/missioni.md:200`) contro 6392 (`f6/reazioni.md:746`).
  - Con le reazioni: 6771 contro 6790 (`f6/reazioni.md:726`).
  - Il margine è largo, ma la tabella del §2.4 va rifatta con la misura del builder dopo la F6.1.
- **m8. Collaudo in ScummVM col menu di Iolo**: vedi G2. Se lo si usa, il diario di prova sarà «con aiuti», e i
  traguardi pure: non è un errore, va saputo leggendo i risultati.
- **m9. R01 e `otto_rune` dicono cose diverse.**
  - Il sito segnerà «le otto rune» a chi le ha avute almeno una volta (`P6:274`).
  - Lord British (R01) vuole invece nella compagnia, adesso, le rune dell'Onestà, del Valore, della Giustizia,
    della Spiritualità e dell'Umiltà (`f6/reazioni.md:392-400`). Chi ne ha posata una dopo averla usata non
    sentirà mai la battuta, mentre il sito lo festeggia.
  - **Correzione**: accettarlo e scriverlo, per esempio nell'indizio («Lord British vorrà vederle»), oppure
    cambiare la battuta in «avete ritrovato…» e lasciare la condizione com'è.

---

## 5. L'ordine dei lavori: che cosa cambierei

La sequenza dei dialoghi (F6.1 → F6.2 → F6.3 → F6.4 → F6.5) è giusta: i listati condivisi passano in fila
(`P6:637`). Cambierei quattro cose.

| Passo | Che cosa cambia | Perché |
|---|---|---|
| **F6.0** | in più: il materiale di scratch salvato nel progetto; `tools/u6interp.py`; il banco di salvataggi di prova; il caso in `test_build.py`; `traguardi_verificati.md:209` con `kal_lor`; la parte S della F6.8 (percorso ed errore), con `scummvm-it.patch` rigenerata | G1, G2, M4, m5. Diventa S-M |
| prima della **F6.4** | il sito sceglie l'agenda col giorno (tre funzioni), secondo il motore | M1 |
| **F6.6** | l'interprete è già pronto; restano generatore, revisione, libro, strato, scheda e traguardi; i conteggi del controllore | G1, M4, M5 |
| **F6.7** | la D40 riscritta con la regola dell'originale e il collaudo dei sette giorni; le comodità nuove rispettano la purista | G4, M2 |

Le dipendenze nuove:

- la F6.5 (D31, Shubin e Papà) dipende dalla prova unica di M3;
- la D32 dipende da P-B5 (M6);
- la D40 dipende dalle prove del §9, già fatte, e dal collaudo dei sette giorni.

---

## 6. Il piano di collaudo: che cosa manca

| Passo | originale | ScummVM | Manca nel progetto |
|---|---|---|---|
| F6.0 | build con un listato a 10240 byte | — | il caso di `test_build.py` (m5) |
| F6.1 | scena con Ariana arrivata davvero, M8, R3, R5 (`f6/missioni.md:640-651`) | tutto, dagli stessi salvataggi dell'originale | il banco di G2; la parte S della F6.8 per caricarli |
| F6.2 | P-R4, tutti i rami di Lord British; R01 con le rune vere | P-R5 | i salvataggi con le otto rune, Beh Lem e Sherry (G2) |
| F6.3 | R2 e R3, **R26 compresa** | come l'originale | R26 nell'originale (m4) |
| F6.4 | i tre casi di Karina e di Manrel; il dono a Sylaina | idem | Manrel senza penalità (G3); indizi di Karina con i giorni (M1) |
| F6.5 | una prova di `DELETE` con un oggetto non impilabile in una borsa; P-B5 | idem | M3, M6 |
| F6.6 | P-B3 | P-B3 | — |
| F6.7 | — | agende ai giorni 1-7 alle ore 0, 12, 19 e 20; purista dopo l'aggiornamento | G4, M2 (il progetto prova solo i giorni 2, 4 e 6, `P6:603`) |

Per tutto il resto il piano di `P6:598-605` è adeguato.

---

## 7. Che cosa rompe le partite già in corso

**Oggi non c'è nessuna partita avanzata da proteggere** (verificato in sola lettura):

- il `SAVEGAME` originale è quello del pacchetto;
- l'unico salvataggio ScummVM è all'inizio;
- la cronaca del sito pubblicato ha zero partite.

Per una partita cominciata prima di un passo della F6, invece:

- **i salvataggi non si rompono**: i dialoghi stanno nei file del gioco, i bit nella partita
  (`f6/missioni.md:295-297`). Le chiavi e i bit nuovi partono spenti, e nessun bit già acceso cambia significato:
  i bit 5 e 6 di Ariana restano com'erano (`P6:279`);
- **le reazioni scattano anche per imprese fatte prima**, alla prima visita: è voluto;
- **il «sì» detto ad Anya prima della F6 non conta**: basta richiederle «desiderio» (`P6:229`);
- **`otto_rune`, `g_rune_4` e `g_rune_8`** possono scattare al primo giro del cronista nuovo, con la riga del
  diario datata quel momento (`f6/missioni.md:451-455`);
- **l'album**: le barre «Che cosa sai di…» di Anya, Ariana, Matt, Whitsaber e dei personaggi dei fili si
  allungano, e la percentuale nota scende. Nessun traguardo dipende dall'album (verificato: nessuna condizione lo
  legge);
- **in ScummVM**: le agende cambiano all'ora successiva (D40); i tasti degli strumenti cambiano (D46); la
  modalità purista si perde (M2);
- **in tutti e due i motori**: la resurrezione costa (D32) e Charlotte compra la lana da tutti (D33).

---

## 8. La F7

Il progetto dice «niente ostacoli» (`P6:651`), e la F6 in effetti non chiude strade. Due cose però vanno
preparate.

**I bit per personaggio si esauriscono.** Dopo la F6 restano liberi (dalla tabella di `P6:128-159` e da `bit.py`):

| Personaggio | Bit liberi dopo la F6 |
|---|---|
| Anya | 7 |
| Ariana | 3 |
| Lord British | 4, 6 |
| Selganor | 1-4, oppure 3-4 con l'aeronauta e la D11 (b) |
| Penumbra | 5, 6, 7 |
| Geoffrey | 4, 5, 6 |

Se la F7 vorrà stato per giocatore nei flag di dialogo, su Anya e Ariana non c'è più spazio.

**Nello stesso byte si mescolano bit del mondo e bit del giocatore.** Per esempio Matt che ha sentito la musica (del
mondo) accanto a «Lord British te l'ha già detto» o al karma dato una volta (del giocatore). È la domanda di
`P6:647`.

**Correzione.**

- Aggiungere alla tabella del §2.3 una colonna «del mondo / del giocatore», e lo stesso campo in `reazioni.json`.
  Costa poco adesso e risparmia una rilettura di tutti i listati nella F7.
- Annotare che la F6.8 presuppone che la F7 usi il motore di ScummVM (`P6:646`): il progetto della F7 non lo dice
  ancora (`mappa/studio/PROGETTO_F5.md:1141-1143`).

---

## Fonti

- **Progetto e ricerche**: `mappa/studio/PROGETTO_F6.md` (per intero); `f6/reazioni.md` (per intero);
  `f6/missioni.md` (corpo e appendice A); `f6/fili.md`, `f6/botteghe.md`, `f6/motore.md` (per intero);
  `mappa/studio/PROGETTO_F5.md:1059-1185`; `mappa/studio/critica_meccaniche.md:443-501`; `mappa/LEGGIMI.md:1-60`,
  `84-90`, `155-170`; `mappa/studio/COMODITA.md:60-80`, `138-148`; `tools/README.md`.
- **Listati**: `src/A004_Iolo`, `A005`, `A013_Ariana`, `A014_Matt`, `A015_Anya`, `A026_Tiberius:300-400`,
  `A036_Xiao:240-245`, `A040_Manrel`, `A047_Heftimus:1-40`, `A059_Lenora:1-30`, `A064_Selganor`,
  `A095_Charlotte:96-156`, `B002_Mortude`, `B017_Homer`, `B024_Artegal`, `B035_Karina:86-104`, `B057_Morchella`,
  `B064_Finn`, `B096_Justice:8-19`, `B102_Wisp`; `mod/A011_Kenneth`, `A035_Ephemerides`, `A041_Penumbra`,
  `A075_Sandy`, `B044_Papa`, `B054_Shubin`; la ricerca di tutti i `FLAG`, `SETF` e `CLEARF` di `src/` e `mod/`.
- **Motore**: `N:actors/actor.cpp:1185-1350`, `N:actors/u6_work_types.h`, `N:core/converse_interpret.cpp:585-610`,
  `684-760`, `985-1000`, `1066-1080`, `N:core/timed_event.cpp:788-955`, `N:core/game_clock.cpp:320-330`,
  `N:misc/comforts.h`, `N:misc/comforts.cpp:40-290`, `N:save/save_game.cpp:55-215`, `N:nuvie.cpp:285-310`,
  `N:metaengine.cpp` (tasti); i `talk_flag` del Lua.
- **Strumenti e sito**: `tools/u6it.py:443-480`, `690-700`; `tools/u6conv.py:1-125`, `285-325`;
  `tools/test_build.py`; `mappa/cronista.py:135-160`, `235`, `300-330`, `843`, `2033-2060`, `2215-2285`,
  `2710-2760`, `3690-3712`; `mappa/aggregati.py:425-475`, `1545-1580`; `mappa/salvataggi.py` (`leggi_scummvm`, `riassunto`); `mappa/strumenti/genera_album.py:60-72`, `210-240`;
  `mappa/strumenti/controlla_traguardi.py` (fatto girare: «tutto torna»); `mappa/manuale/motori.json`;
  `W:assets/diario.js:12-35`, `680-740`; `W:assets/app.js:380-396`; `W:assets/personaggi.js:505-520`;
  `W:dati/catalogo.json`, `indizi.json`, `personaggi.json`, `oggetti_0.json`-`oggetti_4.json`,
  `traguardi_nuovi.json:2650-2660`; `mappa/studio/traguardi_verificati.md:209`.
- **Stato delle partite** (sola lettura): `ul6/SAVEGAME` e `build/ul6/SAVEGAME` (identici), `/data/html/u6mappa/privato/`
  e `cronaca.sqlite`, `~/.local/share/scummvm/saves/ultima6.000`.
