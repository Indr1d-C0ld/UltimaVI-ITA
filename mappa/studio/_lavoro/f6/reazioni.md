# F6 — «Il mondo si accorge di te»: l'elenco chiuso delle reazioni

*Ricerca per il progetto della F6 · seconda stesura, 8 ottobre 2026. La prima è del 7 ottobre; che cosa è cambiato
è al §15.*

È la proposta 17, approvata con la F6 (`mappa/studio/PROGETTO_F5.md:1115`, `1168-1175`). Parte dalla scheda 17
dello studio (`mappa/studio/meccaniche.md:463-479`) e dalla sua critica (`mappa/studio/critica_meccaniche.md:239-256`).
La critica chiedeva quattro cose prima di cominciare:

- un **elenco chiuso**: PNG, condizione, frase, byte aggiunti;
- le imprese prima del karma basso;
- i compagni che parlano solo quando li si interroga;
- il collaudo nell'originale di tutti i rami di Lord British, se lo si allunga.

| Abbreviazione | Percorso |
|---|---|
| `src/`, `mod/` | `src/converse/`, `mod/converse/` (listati originali e modificati); `A005` = `src/converse/A005_Lord_British.u6s` |
| `N:` | `scummvm-it/engines/ultima/nuvie/` |
| `L:` | `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/` |
| `W:` | `mappa/web/` |
| `f6/` | `mappa/studio/_lavoro/f6/` |
| scratch | `/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f6/reazioni/` (fuori dal progetto) |

Impegno come nel progetto della F5 (`PROGETTO_F5.md:1083`): **S** = una sessione di lavoro, **M** = da due a
quattro, **L** = un lavoro lungo. Tutto passa per i dialoghi: vale in ScummVM.

### Le prove nel gioco

Processi chiusi per PID alla fine, copie cancellate.

**7 ottobre** (prima stesura): il limite di lunghezza di un dialogo nell'originale, misurato su tante lunghezze;
il meccanismo su Lord British, con la reazione dopo il saluto.

**8 ottobre** (questa stesura):

1. **Il limite, riconfermato.** A 10240 byte la pergamena si riempie di segni («Vedete H†P1…») e il
   dialogo non parte.
2. **La reazione prima del saluto**, su Lord British con le battute vere di R02 e R03 (§4.1). Esce una reazione per
   conversazione e i bit «già detto» tengono.
3. **`OBJINPARTY` trova gli oggetti nelle borse anche nell'originale** (P-R3, chiusa). Il vasetto di miele (184), che sta solo
   nella borsa di Iolo, dà 4; la pepita (89), solo nella borsa di Dupre, dà 2; il Libro delle Profezie (60), nello
   zaino di Iolo, dà 4.
4. **La condizione a otto termini di R01**, con il suo `LOR`. Nell'originale risulta vera con otto oggetti che la compagnia ha
   e falsa con uno che manca.
5. **Il furto costa karma anche nell'originale** (P-K1). In una copia del salvataggio ho reso «non prendibile» una pagnotta
   (stato 0x00) e l'ho presa accanto a Lord British. Il gioco ha gridato «Al ladro!!!» e il karma è sceso da 60 a 54:
   −1 per il furto e −5 per le guardie, come in Nuvie (`L:actor.lua:2424-2425`, `2465`). Senza testimoni non l'ho
   provato (in Nuvie: −1).
6. **Una build con tutti i 23 listati delle reazioni**, in italiano. Il gioco parte, e nell'originale ho visto sette reazioni
   nuove:
   - Dupre R27;
   - Iolo R25, poi R28;
   - Shamino R29;
   - Geoffrey R04, poi R06 con karma 15, poi la sua frase di sempre;
   - Nystul R07.

Le schermate sono in scratch: `foto/` e `foto/completo/`.

---

## 1. In breve

- **L'elenco.** Sono **33 reazioni di 23 PNG**: 30 da fare e 3 facoltative, in **3 lotti**:
  - lotto R1, le imprese della missione: 17 battute, più 2 facoltative;
  - lotto R2, Skara Brae dopo la F3: 5 battute, più 1 facoltativa;
  - lotto R3, i compagni e il karma basso: 8 battute.

  Ogni riga del §5 ha il PNG, la condizione esatta da listato, il bit «già detto», il punto d'innesto, i byte, la
  frase inglese e la traduzione al «voi». Il §6 passa in rassegna tutte le 30 missioni del catalogo: per ciascuna, chi
  ne parla o perché nessuno.
- **Il meccanismo.** Un blocco `IF … ENDIF` per reazione, con la condizione dell'impresa e un **bit «già detto»**
  del PNG che parla:
  - ogni reazione esce **una volta sola**;
  - in una conversazione ne esce **al più una**, perché il blocco salta oltre le altre con un `JUMP`, come fa
    Origin (`A005:6-8`);
  - nessuna parola chiave nuova, nessuna `@`, nessun oggetto dato o preso, nessun karma.
- **Dove va nel saluto.** Dove la mette Origin.
  - Prima della riga di saluto, quando quella riga finisce con la domanda che precede «dite:»: Lord British, Anya,
    Mariah. È il gesto di Dr Cat con Sherry (`src/B011_Dr__Cat.u6s:18-27`) e di Draxinusom con Beh Lem
    (`src/B068_Draxinusom.u6s:21-29`).
  - Dopo il saluto, con un'attesa, in tutti gli altri casi.

- **Le condizioni** sono tutte già usate dai listati originali nell'originale (§4.4):
  - bit di altri PNG;
  - karma (variabile 20);
  - lingua gargoyle (variabile 21);
  - un compagno nel gruppo (`INPARTY`);
  - un oggetto nella compagnia (`OBJINPARTY`), che nell'originale guarda anche dentro le borse (provato).
- **Il costo**: **6475 byte** di dialoghi italiani in tutto, da 123 a 350 byte per reazione. I due dialoghi più
  lunghi:
  - Lord British passa da 7837 a **8409** byte;
  - Gideon da 8235 a **8396**.

Impegno: lotto R1 **M**, R2 **S**, R3 **S**, il sito
  **S-M**.
- **Il sito**:
  - un file `W:dati/reazioni.json`;
  - una riga di diario, nella voce del diario («Lord British sa che parli la lingua dei gargoyle.»), quando un bit
    «già detto» si accende;
  - quattro traguardi in `catalogo.json`;
  - «Ti ha parlato di…» nella scheda dei personaggi;
  - il conteggio negli Annali.

  I bit si leggono dal vivo in **entrambi i motori** (§10).
- **Le decisioni** sono dieci, D-R1…D-R10 (§16).

---

## 2. Come salutano diversamente i PNG originali

Ho contato le condizioni del saluto, cioè gli `IF` fra `SCONVERSE` e il primo `ASK`, in tutti i 200 listati di
`src/` (script `censimento.py` in scratch). Ci sono:

| Condizione | Quante | In quanti listati |
|---|---|---|
| test di flag | 170 | 127 |
| il lavoro del momento (variabile 32) | 28 | 27 |
| un compagno nel gruppo (`INPARTY`) | 24 | 21 |
| il numero dei compagni (variabile 23) | 18 | 15 |
| il karma (variabile 20) | 18 | 9 |
| la lingua gargoyle (variabile 21) | 17 | 14 |
| un oggetto (`OBJINPARTY`/`HASOBJ`) | 16 | 16 |
| il sesso dell'Avatar (variabile 16) | 13 | 11 |
| `NPCNEARBY` | 4 | 4 |
| `RAND` | 2 | 2 |

Il gesto «ti riconosco per ciò che hai fatto» è dunque di Origin. Gli esempi più vicini a questa proposta:

| Che cosa | Dove | Come |
|---|---|---|
| saluto secondo il karma, in tre fasce (sotto 40, sotto 80, oltre) | gli otto altari, per esempio `src/B096_Justice.u6s:10-18` | `IF 20 VAR d3:40 LT EVAL … IF 20 VAR d3:80 LT EVAL … ELSE … ENDIF` |
| saluto secondo il karma, in un saluto lungo | Naxatilor, `src/B069_Naxatilor.u6s:29-31` | come sopra |
| un compagno nel gruppo, **prima** del benvenuto | Dr Cat e Sherry, `src/B011_Dr__Cat.u6s:18-27` (poi «Welcome to the Cat's Lair»); Conor e Iolo, `src/A094_Conor.u6s:8-11` | `IF d3:9 INPARTY EVAL` |
| il gargoyle Beh Lem nel gruppo, prima del saluto | Draxinusom, `src/B068_Draxinusom.u6s:21-29` | `IF d3:164 INPARTY EVAL` |
| un compagno, **dopo** la presentazione | Matt e Dupre, `src/A014_Matt.u6s:6-12` | `IF d3:2 INPARTY EVAL` con `WAIT` |
| un'impresa (bit proprio) | Whitsaber dopo il ricatto, `src/A076_Whitsaber.u6s:7-11` | `IF d3:235 d3:2 FLAG EVAL` |
| un'impresa (bit di un altro PNG) | Geoffrey, che parla solo dopo l'udienza, `src/A007_Geoffrey.u6s:7-11`; Anya sul permesso di Ariana, `src/A015_Anya.u6s:80-85` | `IF d3:5 d3:7 FLAG EVAL` |
| la lingua gargoyle e l'amuleto | `src/B073_Goodscrafter.u6s:7` | `IF 21 VAR d3:1 EQ d3:76 d3:0 OBJINPARTY d3:1 EQ LAND EVAL` |
| otto oggetti insieme | Homer, `src/B017_Homer.u6s:8` | otto `OBJINPARTY … NE` legati da `LAND` |
| una battuta a caso | Boskin, `src/A060_Boskin.u6s:10` | `IF d3:0 d3:2 RAND EVAL` |

Due cose di Ultima VII che **non** si portano:

- **I compagni non intervengono da soli.** In Ultima VI parlano quando li si interroga.
- **Le guardie non reagiscono.** Il loro dialogo (B103) gira su un attore temporaneo, i cui flag ripartono da zero
  (`N:actors/actor_manager.cpp:780`). Gli attori temporanei di U6 cominciano dal 203 (`:105-106`), e le guardie sono
  fra questi (`mappa/ricerca/revisione.md:293`, voce 28).

---

## 3. Le fasce del karma (verificate)

| Fascia | Karma | Nome nel sito | Fonte |
|---|---|---|---|
| 0 | 0-19 | Via dell'ombra | `N:gui/widgets/karma_bar.cpp:37-39` (nomi); `:77-80` (fascia = karma / 20, al massimo 4) |
| 1 | 20-39 | Cammino incerto | `mappa/cronista.py:209`; `W:assets/archivio.js:17-19`; `W:assets/cronaca_avatar.js:16`, `69` |
| 2 | 40-59 | Viandante onesto | la veggente della F5.7 usa gli stessi confini (`mod/A041_Penumbra.u6s:262-291`) |
| 3 | 60-79 | Sentiero della Virtù | |
| 4 | 80-99 | Esemplare di Virtù | il massimo è 99, il minimo 0 (`N:core/player.cpp:240-248`) |

Il karma è la variabile 20 (0x14) del dialogo. Il motore la imposta all'inizio di ogni conversazione
(`N:core/converse.h:63`, `N:core/converse.cpp:245`). Il confine di 40 è anche quello di Origin: degli altari, e dei
guaritori, che sotto 40 non curano gratis (`src/A081_Tobatha.u6s:189-192`).

**Chi ci arriva.** Il salvataggio del pacchetto parte da **81**, la partita nuova di Nuvie da **75**
(`critica_meccaniche.md:384-387`). Si scende così:

- **Furto**: −1, e con un testimone −5 in più per le guardie.
- **Bugie e scortesie nei dialoghi**: undici `SUBKARMA` in dieci listati di `src/`. Per esempio la bugia ad Ariana
  costa −10 (`src/A013_Ariana.u6s:116-118`), il «no» ad Anya −5, ripetibile (`src/A015_Anya.u6s:157-162`).
- **Il compagno caduto** costa −5 solo in ScummVM, nell'originale no (`mappa/LEGGIMI.md:87-88`).

Sotto 40 ci si arriva solo volendo: per questo le reazioni al karma basso vengono per ultime.

Reazioni al karma **alto** non ce ne sono. «Esemplare» e «Sentiero della Virtù» sono le fasce di partenza, e quelle
reazioni scatterebbero al primo saluto.

I numeri di riga di L2 nella critica (`actor.lua:1070`, `1143`, `2283-2284`, `2317`,
`critica_meccaniche.md:413-425`) sono vecchi. Oggi le regole stanno a `L:actor.lua:1159` (compagno caduto),
`1241` (specchio), `2424-2425` (furto) e `2465` (guardie). L'originale ha gli stessi messaggi, «Stop Thief!!!» e
«Stealing!!!».

---

## 4. Il meccanismo

### 4.1 Dove si innesta

Il blocco va nel saluto, dove le sue strade (prima volta, ritorno) si riuniscono, prima del ciclo delle domande.
Le domande riportano sempre al ciclo, quindi la reazione non si ripete dopo ogni risposta. Secondo come è fatto il
saluto ci sono cinque casi:

1. **Il saluto è una riga di ritorno che finisce con una domanda.** Riguarda Lord British («Di che cosa desiderate
   parlare?», `A005:98`), Anya («…per affari o per piacere?», `A015:17`) e Mariah («…posso aiutarvi?», `A033:8`).
   - La reazione va **prima** di quella riga, come fanno Dr Cat e Draxinusom (§2).
   - La domanda resta l'ultima cosa prima di «dite:», e la battuta finisce con un'attesa (`*`) e una riga vuota.
   - Lord British: ho provato questa forma nell'originale l'8 ottobre. La forma «dopo», provata il 7, funziona anch'essa
     (D-R9).
   - Anya: va dopo i blocchi della missione di Matt (`f6/missioni.md:650-660`), che saltano già a `L002`. Esce così
     una cosa per volta senza altro lavoro.
2. **Il saluto finisce dritto nel ciclo** (Dupre `A002:6-7`, Shamino `A003:5-6`, Iolo `A004:6-7`, Chuckles
   `A010:5-6`, Gwenno `A066:10-11`, Lenora `A059:20-21`, Boskin `A060:38-39`, Aganar `A039:14-15`, Cullen
   `mod/A025_Cullen.u6s:32-33`). Il blocco va fra le due righe, con un `WAIT` prima del testo. Con più reazioni
   ciascuna salta all'etichetta del ciclo, che segue subito.
3. **Il saluto salta all'etichetta del ciclo** (Nomaan `A044:16`, `22`; Conor `A094:12`; Gertan `src/B025_Gertan.u6s:14`;
   Gideon `A083:18`; Trenton `A082:11`; Stivius `A084:20`).
   - Solo quei salti puntano a un'etichetta nuova, `L900`, messa davanti al blocco.
   - Gli altri salti verso il ciclo, una ventina o più per listato, restano come sono.
   - Per Nomaan, che ha un'altra riga fra il saluto e il ciclo, il blocco chiude con `JUMP L001`.
4. **Il saluto ha una riga di raccordo** (Marney `A089:19-20`, Marta `A085:18-21`, Yorl `A086:23-24`, con «What do ya
   need?»). Il blocco va subito dopo l'etichetta di raccordo, prima della domanda.
5. **Geoffrey e Nystul**, che dopo il primo incontro ripetono sempre la stessa frase e chiudono (`A007:38-42`,
   `A006:64-66`). Le loro reazioni stanno dopo `L001:`, al posto di quella frase, e chiudono anch'esse con `BYE`, nel
   loro stile.

### 4.2 Una volta sola: il bit «già detto»

Il blocco tipico, come sta oggi nel listato di prova di Lord British (scratch `listati/A005_Lord_British.u6s`):

```
L008:
    IF 20 VAR d3:40 GE EVAL                       ; rispegne il bit del karma sopra la soglia
    CLEARF d3:235 EVAL d3:3 EVAL
    ENDIF
    IF <otto rune> d3:235 d3:1 FLAG d3:0 EQ LAND EVAL
    TEXT "\"All eight runes of virtue, found again! …\"*\n\n"
    SETF d3:235 EVAL d3:1 EVAL
    JUMP L900
    ENDIF
    IF 21 VAR d3:235 d3:2 FLAG d3:0 EQ LAND EVAL
    TEXT "\"I am told thou canst now speak the tongue of the gargoyles. …\"*\n\n"
    SETF d3:235 EVAL d3:2 EVAL
    JUMP L900
    ENDIF
    IF 20 VAR d3:40 LT d3:235 d3:3 FLAG d3:0 EQ LAND EVAL
    TEXT "\"Troubling tales of thy deeds have reached this court. …\"*\n\n"
    SETF d3:235 EVAL d3:3 EVAL
    ENDIF
L900:
    TEXT "\"Good $T, $P. What wouldst thou speak of?\""
```

- **La condizione** è quella dell'impresa **più** il bit «già detto» spento.
- **`SETF d3:235 …`** accende il bit sul PNG che parla: `d3:235` è «chi parla» (`N:core/converse_interpret.cpp:1007-1017`
  legge i flag dell'attore indicato).
- **Il bit del karma si rispegne** quando il karma torna sopra la soglia, così una nuova caduta si nota di nuovo
  (D-R3). Costa un blocco di 15 byte.
- **Nystul fa eccezione** (R07). La sua battuta **sostituisce per sempre** il sollecito, ormai superato, di portare il
  libro a Mariah: esce a ogni visita dopo l'impresa. Il bit si accende comunque, per il sito.
- **Anya**: R09 e R10 sono l'una o l'altra (la bugia ad Ariana sì o no), e usano lo stesso bit.

### 4.3 Una per conversazione

Ogni blocco finisce con un salto oltre gli altri; l'ultimo prosegue da sé. Uscire da un `IF` con un salto è l'idioma
di Origin (`A005:6-8`, e quasi tutti i listati). Se due imprese sono «da dire» insieme, la seconda esce alla visita
dopo. L'ordine dei blocchi nel listato è la priorità: prima le imprese, poi il karma.

### 4.4 Le condizioni

| Condizione | Sintassi nel listato | Precedente originale (quindi originale) | Note |
|---|---|---|---|
| bit di un altro PNG | `d3:13 d3:6 FLAG` | `A015:80`, `83`; `A007:7` | `N:core/converse_interpret.cpp:1007-1017` |
| compagno nel gruppo | `d3:164 INPARTY` | `B068:21`, `B011:18` | `N:core/converse_interpret.cpp:1069-1072` |
| oggetto nella compagnia | `d3:244 d3:0 OBJINPARTY d4:32769 NE` | `B017:8`, `A033:39` | restituisce chi lo porta, o 32769. **Cerca anche nelle borse, nell'originale** (provato l'8/10) e in ScummVM (`N:core/party.cpp:508-517`, `N:actors/actor.cpp:744-760`). In ScummVM la qualità non conta (`converse_interpret.cpp:1077`, terzo argomento `false`); per le rune è indifferente |

Escluse di proposito:

- **la sacra missione** (variabile 26, `src/B101_Singularity.u6s:13`, `123-124`): a Britannia nessuno la conosce, e
  il rischio di anticipare troppo è alto;
- **`NPCNEARBY` e `RAND`**: non servono.

### 4.5 Quanto costa

Misurato con l'assemblatore (`tools/u6conv.py`) sui listati veri (scratch `reazioni.py`, `costo.py`):

- **l'involucro di una reazione**: 21-35 byte. Comprende la condizione con il bit «già detto», `WAIT` se c'è,
  `SETF`, il salto o il `BYE` e `ENDIF`. Fanno eccezione:
  - le otto rune di Lord British, **101 byte**;
  - Nystul, 16 byte, perché non ha il bit «già detto»;
  - il blocco che rispegne il bit del karma, **15 byte**, uno per PNG (sei in tutto);
- **il testo**: in italiano da 98 a 321 byte. Una lettera accentata è un byte (`traduzione/charset.tsv`);
- **in tutto**: **123-350 byte per reazione**, **6475 byte** per le 33 nella build italiana, 6100 circa in una
  build inglese. Il dettaglio per PNG è nel §8.

### 4.7 Struttura e regole del builder

- **I numeri** nei listati si scrivono `d3:N` o `d4:N`. Il builder rilegge i byte e rifiuta un listato che
  l'interprete leggerebbe diversamente (`tools/u6it.py:466-471`, `u6conv.structure`). Tutti e 23 i listati di prova
  passano questa rilettura.
- **Due `TEXT` di fila** diventano un testo solo. Fra saluto e reazione c'è sempre un'istruzione (`IF`, `WAIT`, un
  salto), e nessuna etichetta punta dentro un testo.
- **Testi in inglese** nel listato; `u6it.py extract` li porta in `dialoghi.po`. Le 33 traduzioni del §5 passano
  `qa.check` di `tools/qa.py` con **0 errori e 0 avvisi**: stessi segnaposto `$P` `$G`, stessi `*`, stessi a capo,
  nessun carattere fuori dal font.
- **Niente `IF` annidati**, come la F5.7 (`mod/A041_Penumbra.u6s:10`): ogni reazione è un `IF` solo, con la
  condizione composta.
- **Nessuna parola chiave nuova e nessuna `@`**: le «parole mai chieste» del registro delle conversazioni restano
  intatte (`mappa/studio/TELEMETRIA.md:407-416`).

## 5. L'elenco chiuso

Colonne:

- **cond.** è l'espressione da mettere fra `IF` ed `EVAL`, prima del test del bit «già detto»;
- **bit** è il bit «già detto» del PNG che parla;
- **byte** è il costo nella build italiana, involucro compreso.

### Lotto R1 — Le imprese della missione (e Lord British e Geoffrey per intero)

| ID | PNG (listato) | Impresa | cond. | bit | Innesto | byte |
|---|---|---|---|---|---|---|
| R01 | Lord British 5 (`A005`) | le otto rune ritrovate | otto termini, sotto | 1 | prima del saluto: fra `A005:97` (`L008:`) e `:98`, con `L900:` davanti al saluto | 249 |
| R02 | Lord British | lingua gargoyle | `21 VAR` | 2 | idem | 157 |
| R03 | Lord British | karma sotto 40 (si rispegne a 40) | `20 VAR d3:40 LT` | 3 | idem | 151 |
| R04 | Geoffrey 7 (`A007`) | preghiera all'altare della Compassione | `d3:193 0 FLAG` | 1 | dopo `A007:38` (`L001:`), chiude con `BYE` | 228 |
| R05 | Geoffrey | Beh Lem nella compagnia | `d3:164 INPARTY` | 2 | idem | 237 |
| R06 | Geoffrey | karma sotto 20 (si rispegne a 20) | `20 VAR d3:20 LT` | 3 | idem | 133 |
| R07 | Nystul 6 (`A006`) | Mariah ha visto il libro | `d3:33 d3:7 FLAG` | 1 (sempre) | dopo `A006:64` (`L001:`), al posto del sollecito, `BYE` | 184 |
| R08 | Mariah 33 (`A033`) | lingua gargoyle | `21 VAR` | 1 | prima del saluto: fra `A033:7` e `:8` | 168 |
| R09 | Anya 15 (`A015`) | la runa di Ariana, prestata **col** permesso | `d3:13 d3:6 FLAG d3:13 d3:5 FLAG d3:0 EQ LAND` | 6 | prima del saluto: fra `A015:16` (`L000:`) e `:17` | 154 |
| R10 | Anya | la runa di Ariana, presa **mentendo** | `d3:13 d3:6 FLAG d3:13 d3:5 FLAG LAND` | 6 (lo stesso) | idem; salta a `L002`: niente benvenuto dopo il rimprovero | 243 |
| R11 | Cullen 25 (`mod/A025`) | Sherry nella compagnia | `d3:9 INPARTY` | 1 | fra `mod/A025_Cullen.u6s:32` e `:33` | 229 |
| R12 | Nomaan 44 (`A044`) | la Runa del Valore | `d3:244 d3:0 OBJINPARTY d4:32769 NE` | 1 | i `JUMP` di `A044:16`, `22` a `L900`, blocco dopo `:23`, poi `JUMP L001` | 242 |
| R13 | Lenora 59 (`A059`) | la Runa della Giustizia | `d3:245 …` come sopra | 2 | fra `A059:20` e `:21` | 209 |
| R15 | Gwenno 66 (`A066`) | nella gilda di Selganor | `d3:64 d3:6 FLAG` | 1 | fra `A066:10` e `:11` | 171 |
| R16 | Conor 94 (`A094`) | la Runa dell'Umiltà | `d3:249 …` | 1 | il `JUMP` di `A094:12` a `L900`, blocco dopo `:14` | 208 |
| R17 | Marney 89 (`A089`) | la Runa della Spiritualità | `d3:248 …` | 1 | dopo `A089:19` (`L001:`), `L900:` davanti a `:20` | 200 |
| R31 | Aganar 39 (`A039`) | la Runa dell'Onestà | `d3:242 …` | 1 | fra `A039:14` e `:15` | 350 |

Facoltative nel lotto R1 (D-R8):

| ID | PNG | Impresa | cond. | bit | Innesto | byte |
|---|---|---|---|---|---|---|
| R14 | Boskin 60 (`A060`) | la Runa della Giustizia | `d3:245 …` | 2 | fra `A060:38` (`ENDIF`) e `:39` (`L001:`) | 154 |
| R32 | Gertan 124 (`src/B025_Gertan.u6s`) | preghiera all'altare della Compassione | `d3:193 0 FLAG` | 1 | il `JUMP` di `B025:14` a `L900`, blocco dopo `:16` | 195 |

**R01, la condizione per intero.** Otto termini legati da `LAND`, come Homer (`B017:8`). Dove un bit dice «l'ha
avuta», si usa il bit e non l'oggetto: così conta anche chi ha affidato una runa in custodia (proposta 22).

| Runa | Termine |
|---|---|
| Onestà, Valore, Giustizia, Spiritualità, Umiltà | l'oggetto nella compagnia (242, 244, 245, 248, 249) |
| Compassione | il bit 6 di Ariana, «runa data» (`A013:120`) |
| Sacrificio | il bit 6 di Selganor, «entrato nella gilda, runa data» (`src/A064_Selganor.u6s:165-166`) |
| Onore | l'oggetto 247 **oppure** il bit 4 di Whitsaber, «runa riportata almeno una volta», della ricerca «missioni» (`f6/missioni.md:105`). Senza la 22 resta il solo oggetto |

Nel listato: `d3:242 d3:0 OBJINPARTY d4:32769 NE d3:13 d3:6 FLAG LAND d3:244 … LAND d3:245 … LAND d3:64 d3:6 FLAG
LAND d3:247 d3:0 OBJINPARTY d4:32769 NE d3:76 d3:4 FLAG LOR LAND d3:248 … LAND d3:249 … LAND`. La pila
dell'espressione non supera quattro valori.

**R04 e R32: l'altare, non la liberazione.** Il bit 0 degli altari si accende con la meditazione
(`src/B094_Compassion.u6s:83-86`). Non dice che il santuario è libero: non si sa se si possa meditare con il campo
di forza ancora su (`mappa/ricerca/revisione.md:232`). Gertan racconta del campo «intorno alla pietra lunare»
(`B025:46`), non intorno all'altare. Le due battute dicono soltanto «avete pregato all'altare», vero in ogni caso:
la prova P-R2 della prima stesura non serve più.

Il bit 0 degli otto altari si azzera quando li si è meditati tutti e otto, e resta acceso solo l'ultimo
(`B094:87-97`). Chi parla con Geoffrey solo dopo l'ottavo santuario può non sentire R04. È accettabile: il
Santuario della Compassione è vicino a Cove e al castello.

### Lotto R2 — Skara Brae dopo Quenton (F3)

È l'epilogo di Skara Brae. Nella prima stesura stava anche fra i fili sciolti; la seconda stesura di quella ricerca
lo lascia qui (`f6/fili.md:12`, `277`). Bit di Quenton e di Michael:

- `mod/A091_Quenton.u6s:2-7`: il bit 5 è «pace trovata» (`:125`);
- `mod/A090_Michael.u6s:3`: il bit 5 è «affrontato» (`:133`).

Le battute valgono con Michael **vivo o morto**: il confronto finisce in un attacco (`A090:134-135`), e il dialogo non
sa come è andata.

| ID | PNG (listato) | Impresa | cond. | bit | Innesto | byte |
|---|---|---|---|---|---|---|
| R18 | Marney 89 (`A089`) | Quenton in pace | `d3:91 d3:5 FLAG` | 2 | con R17, dopo `A089:19` | 325 |
| R19 | Marta 85 (`A085`) | Quenton in pace | `d3:91 d3:5 FLAG` | 1 | dopo `A085:18` (`L001:`) | 186 |
| R20 | Gideon 83 (`A083`) | Quenton in pace | `d3:91 d3:5 FLAG` | 1 | il `JUMP` di `A083:18` a `L900`, blocco dopo `:22` | 161 |
| R21 | Yorl 86 (`A086`) | Michael affrontato | `d3:90 d3:5 FLAG` | 1 | dopo `A086:23` (`L001:`) | 228 |
| R22 | Trenton 82 (`A082`) | Michael affrontato | `d3:90 d3:5 FLAG` | 1 | il `JUMP` di `A082:11` a `L900`, blocco dopo `:13` | 238 |
| R23 *(facoltativa)* | Stivius 84 (`A084`) | Michael affrontato | `d3:90 d3:5 FLAG` | 1 | il `JUMP` di `A084:20` a `L900`, blocco dopo `:22` | 171 |

Perché queste persone:

- **Marney** è la figlia, e Michael le piaceva (`A089:144-150`).
- **Marta** ha visto il fantasma e vuole andarsene (`A085:63-65`, `79-81`; `A083:84-98`).
- **Gideon** era amico di Quen (`A083:120-130`).
- **Yorl** voleva «un testimone migliore» (`A086:115-123`).
- **Trenton** ha cercato i gargoyle senza trovarli (`A089:138-142`).
- **Stivius** è il testimone che parlò di gargoyle (`A086:117`).

Dezana no: il suo dialogo non ha legami con il delitto.

### Lotto R3 — I compagni, e il karma basso

I compagni parlano **solo quando li si interroga**: la battuta è nel loro saluto, mai spontanea.

| ID | PNG (listato) | Impresa | cond. | bit | Innesto | byte |
|---|---|---|---|---|---|---|
| R24 | Dupre 2 (`A002`) | Beh Lem nella compagnia | `d3:164 INPARTY` | 1 | fra `A002:6` e `:7` | 183 |
| R25 | Iolo 4 (`A004`) | lingua gargoyle | `21 VAR` | 1 | fra `A004:6` e `:7` | 169 |
| R26 | Shamino 3 (`A003`) | ha parlato con un fuoco fatuo | `d3:201 0 FLAG` | 1 | fra `A003:5` e `:6` | 167 |
| R27 | Dupre | karma sotto 40 (si rispegne a 40) | `20 VAR d3:40 LT` | 2 | con R24 | 135 |
| R28 | Iolo | karma sotto 40 (idem) | `20 VAR d3:40 LT` | 2 | con R25 | 148 |
| R29 | Shamino | karma sotto 40 (idem) | `20 VAR d3:40 LT` | 2 | con R26 | 138 |
| R33 | Chuckles 10 (`A010`) | ha conosciuto Smith, il cavallo dell'indizio | `d3:132 0 FLAG` | 2 | fra `A010:5` e `:6` | 146 |
| R30 | Chuckles | karma sotto 20 (si rispegne a 20) | `20 VAR d3:20 LT` | 1 | con R33, dopo | 123 |

- **R26.** Il fuoco fatuo accende il bit 0 del byte 201 a ogni incontro (`src/B102_Wisp.u6s:11-12`). Scrive sul byte
  201, che è fisso, non su `d3:235`: i suoi bit restano (`mappa/strumenti/genera_album.py:222`). Shamino dice di
  sapere poco della loro natura (`A003:53-55`).
- **R33.** Smith accende il suo bit 0 al primo incontro (`src/B033_Smith.u6s:12`). È il cavallo di Iolo
  (`traduzione/dialoghi.po:404`) e la fine della caccia all'indizio di Chuckles (catalogo, `caccia_chuckles/smith`).

### Le battute

EN è il `TEXT` del listato; IT è la proposta per `dialoghi.po`, al «voi». Il lessico è quello già usato:

| Termine | Dove |
|---|---|
| «cassa del corredo» | `traduzione/dialoghi.po:25484` |
| «gancio» | `:23310` |
| «Sì. Ok. Sì.» | `:22629` |
| «Ehi oh, trallallà» | `:2046` |
| 'Pietre' | `:434` |
| «Sala della Giustizia» | `:15277` |
| Sherry «piccola amica» | `:1129` |
| «fuochi fatui», Spiritwood | `:211` |
| «la Runa dell'Onestà» | `:9668` |

Niente aggettivi o participi che fissino il genere dell'Avatar (`traduzione/glossario.md:11-12`). «Il gargoyle» per
la lingua (`glossario.md:86`). Le stringhe esatte stanno in scratch, `reazioni.py`; le 23 copie dei listati
modificati in `listati/`.

**Lord British** (prima del saluto; senza `$P`, che il saluto dopo già contiene)

- **R01.** EN `"All eight runes of virtue, found again! Not since thy first quest have they answered to a single hand. Britannia hath not forgotten."*\n\n`
  IT `"Tutte e otto le rune delle virtù, ritrovate! Dalla vostra prima impresa non avevano più risposto a una sola mano. Britannia non ha dimenticato."*\n\n`
- **R02.** EN `"I am told thou canst now speak the tongue of the gargoyles. Learn what thou canst of them: we know so little of our foe."*\n\n`
  IT `"Mi dicono che ora sapete parlare la lingua dei gargoyle. Imparate da loro quanto potete: sappiamo così poco del nostro nemico."*\n\n`
- **R03.** EN `"Troubling tales of thy deeds have reached this court. The people look to the Avatar: give them no cause to doubt."*\n\n`
  IT `"A questa corte giungono voci inquietanti sulle vostre azioni. Il popolo guarda all'Avatar: non dategli motivo di dubitare."*\n\n`

**Geoffrey** (al posto della sua frase di sempre, poi `BYE`)

- **R04.** EN `"$P! Word hath come that thou hast prayed at the altar of Compassion, under the very noses of the gargoyles. Ten of my best men could not do as much."*\n\n"The survivors at Cove will be glad to hear of it."\n`
  IT `"$P! Mi giunge notizia che avete pregato all'altare della Compassione, sotto il naso dei gargoyle. Dieci dei miei uomini migliori non ci sono riusciti."*\n\n"I superstiti di Cove saranno lieti di saperlo."\n`
- **R05.** EN `At the sight of Beh Lem his hand flies to his sword.*\n\n"A gargoyle?! At thy side?" Slowly he lowers his hand. "If he walks with thee, $P, I shall trust thy judgment. But my guards will watch him."\n`
  IT `Alla vista di Beh Lem porta di scatto la mano alla spada.*\n\n"Un gargoyle?! Al vostro fianco?" Abbassa piano la mano. "Se cammina con voi, $P, mi fiderò del vostro giudizio. Ma le mie guardie lo terranno d'occhio."\n`
  (non dice «nel castello»: Geoffrey a volte è fuori, `W:dati/personaggi.json`, voce 7).
- **R06.** EN `"$P, reports reach me from the towns of deeds unworthy of the Avatar's company. I pray they are false."\n`
  IT `"$P, dalle città mi giungono notizie di azioni indegne della compagnia dell'Avatar. Prego che siano false."\n`

**Nystul** (sempre, dopo l'impresa)

- **R07.** EN `"Mariah hath sent word that thou didst bring her the book. If any can unravel that strange tongue, 'tis she."\n*\n"There is naught else I can help thee with at this time."\n`
  IT `"Mariah mi ha fatto sapere che le avete portato il libro. Se qualcuno può sciogliere quella lingua misteriosa, è lei."\n*\n"Per ora non c'è altro in cui possa aiutarvi."\n`
  (la seconda frase è quella dell'originale, `A006:65`, tradotta così a `traduzione/dialoghi.po:1561-1562`).

**Mariah** (prima del saluto)

- **R08.** EN `She looks up from her books, her eyes shining.*\n\n"Is it true? Thou canst speak the gargoyles' tongue? I would give a year in the library for a single lesson!"*\n\n`
  IT `Alza gli occhi dai libri, raggiante.*\n\n"Dunque è vero? Sapete parlare la lingua dei gargoyle? Darei un anno di biblioteca per una sola lezione!"*\n\n`
  (Mariah studia le lingue antiche, `A033:35`).

**Anya** (prima del saluto, dopo i blocchi di Matt)

- **R09.** EN `"Ariana tells me she lent thee her rune. She hath talked of naught else since: her rune, in the hands of the Avatar!"*\n\n`
  IT `"Ariana mi ha detto di avervi prestato la sua runa. Da allora non parla d'altro: la sua runa, nelle mani dell'Avatar!"*\n\n`
- **R10.** EN `Her smile fades when she sees you.*\n\n"Ariana says thou didst tell her I had given thee leave to borrow her rune. I gave no such leave, $G."*\n\n"I had thought honesty mattered more to thee."`
  IT `Il suo sorriso si spegne quando vi vede.*\n\n"Ariana dice che le avete raccontato che vi avevo dato il permesso di prendere la runa. Io non ve l'ho mai dato, $G."*\n\n"Credevo che l'onestà vi stesse più a cuore."`

  Note su R09 e R10:
  - Non toccano il karma: la bugia costa già −10 (`A013:116-118`).
  - Restano vere anche se la runa è stata poi riportata ad Ariana (proposta 22): non dicono che la runa ce l'avete
    ancora.
  - Colmano un vuoto dell'originale: dopo il prestito Anya, a «runa», propone ancora di andarla a vedere da Ariana
    (`A015:80-81`, `139-144`).

**Le città delle rune**

- **R11, Cullen.** EN `\n\nHe spots Sherry and freezes.*\n\n"A mouse? In my bakery?!" He peers closer. "Wait... is that not Lord British's little friend?"*\n\n"Well, just this once. But she keeps her whiskers out of my dough!"`
  IT `\n\nVede Sherry e resta di sasso.*\n\n"Un topo? Nel mio forno?!" Guarda meglio. "Un momento... non è la piccola amica di Lord British?"*\n\n"E va bene, per stavolta. Ma che tenga i baffi lontani dal mio impasto!"`
- **R12, Nomaan.** EN `\n\nHis eyes widen. "The Rune of Valour! The very one the rat ran off with!"*\n\n"How didst thou... no, say nothing. I'll make up a finer tale myself. Keep it, $G: 'tis in worthier hands now."`
  IT `\n\nSpalanca gli occhi. "La Runa del Valore! Proprio quella che si portò via il ratto!"*\n\n"Come avete fatto... no, non ditemi niente: una storia più bella me la invento da me. Tenetela, $G: ora è in mani più degne."`
  (il ratto e la tana: `A044:99-111`; «Valour» con la u come Nomaan, `A044:87`).
- **R13, Lenora.** EN `\n\n"I see the Rune of Justice is found at last. I shall not ask how thou didst find it, Avatar. Some things the Hall of Justice is better off not knowing."`
  IT `\n\n"Vedo che la Runa della Giustizia è stata ritrovata, finalmente. Non vi chiederò come l'abbiate trovata, Avatar: ci sono cose che la Sala della Giustizia fa meglio a non sapere."`
  Vera comunque si sia trovata la runa: col patto di Boskin (`A060:116-120`) o per caso. Se Lenora è offesa (bit 1,
  `A059:7-11`), salta il blocco: la battuta arriva alla visita dopo.
- **R14, Boskin.** EN `\n\nHe grins through the bars. "So you found it under the plant! Did ya spit on 'Er Ladyship for me?"`
  IT `\n\nSogghigna dietro le sbarre. "Allora l'avete trovata, sotto la pianta! E a Sua Signoria, ci avete sputato in faccia per me?"`
  (la sua richiesta: `A060:120`).
- **R15, Gwenno.** EN `\n\n"Selganor tells me you're a full member of the guild now! So you learned 'Stones' after all. Iolo will be unbearable about it."`
  IT `\n\n"Selganor mi ha detto che ora fate parte della gilda a pieno titolo! Allora l'avete imparata, 'Pietre'. Iolo non la smetterà più di vantarsene."`
  Selganor manda da Gwenno per 'Pietre' (`A064:67`, `171`), e Iolo l'ha composta (`A004:41`). Gwenno è la moglie di
  Iolo (`A004:43`) e parla col «you» moderno (`A066:7`).
- **R16, Conor.** EN `\n\nHe looks a little embarrassed.*\n\n"Lord Antonio tells me you gave him my name, as the humblest man in town. I am sure there are many here humbler than I."`
  IT `\n\nSembra un po' imbarazzato.*\n\n"Lord Antonio mi ha detto che gli avete fatto il mio nome, come dell'uomo più umile del paese. Sono certo che qui ce ne sono tanti più umili di me."`
  La runa si ha solo dicendo «Conor» ad Antonio, alla sua domanda o subito, con la scorciatoia (`A092:62-64`,
  `94-107`; `mappa/ricerca/revisione.md`, voce 14): la frase vale in tutti e due i casi.
- **R17, Marney.** EN `\nShe sees the rune and her hand flies to her mouth.*\n\n"In my own hope chest, all this time! Father hid it where only love would look."\n`
  IT `\nVede la runa e si porta una mano alla bocca.*\n\n"Nella mia cassa del corredo, per tutto questo tempo! Mio padre l'aveva nascosta dove l'avrebbe cercata solo l'amore."\n`
  Il padre custodiva la runa e nessuno sapeva dove l'avesse messa (`A089:83-87`). La poesia della madre parla del
  cesto (`A089:59-69`).
- **R31, Aganar.** EN `\n\nHis eyes fall upon the Rune of Honesty, and for a long moment he says nothing.*\n\n"I gave that stone into Beyvin's keeping. He would never have parted with it while he lived."*\n\n"So he is gone, and I never knew. Rest well, old friend. Keep it safe, Avatar: 'tis what he would have wanted."`
  IT `\n\nIl suo sguardo cade sulla Runa dell'Onestà, e per un lungo momento non dice nulla.*\n\n"Quella pietra l'avevo affidata a Beyvin. Finché era vivo, non se ne sarebbe mai separato."*\n\n"Dunque se n'è andato, e io non ne sapevo niente. Riposa in pace, vecchio amico. Custoditela bene, Avatar: è quello che lui avrebbe voluto."`

  Chiude un'incoerenza dell'originale:
  - Aganar crede Beyvin vivo: «Vive con Penumbra», «non lo vedo da un po'» (`A039:58`, `70`);
  - Penumbra lo sa sepolto con la runa (`mod/A041_Penumbra.u6s:46-56`, `68`).

  È una scelta di trama: D-R10.
- **R32, Gertan.** EN `\n\nHe raises himself painfully on one elbow.*\n\n"Word hath come that thou hast prayed at the altar of Compassion, where my men fell. Would that I could have stood beside thee!"`
  IT `\n\nSi solleva a fatica su un gomito.*\n\n"Mi dicono che avete pregato all'altare della Compassione, là dove sono caduti i miei uomini. Avessi potuto essere al vostro fianco!"`
  (la sua battaglia: `B025:36-38`; nell'originale gli si parla, a letto: `f6/fili.md:62-66`).

**Skara Brae**

- **R18, Marney.** EN `\nYou tell her of her father's last words: he is at peace, and he asked you to watch over her.*\n\nShe is quiet for a long moment.*\n\n"They say it was Michael. Michael, who smiled at me so..." She wipes her eyes.*\n\n"Last night I dreamt of father, mending his nets and humming. Thank you, $G."\n`
  IT `\nLe riferite le ultime parole di suo padre: ha trovato pace, e vi ha chiesto di vegliare su di lei.*\n\nResta a lungo in silenzio.*\n\n"Dicono che sia stato Michael. Michael, che mi sorrideva così..." Si asciuga gli occhi.*\n\n"Stanotte ho sognato mio padre: rammendava le reti e canticchiava. Grazie, $G."\n`
  L'Avatar porta a Marney le ultime parole del fantasma, che ogni giocatore sente quando Quenton trova pace: «Veglia
  sulla mia Marney» (`mod/A091_Quenton.u6s:124`). È il suggerimento della ricerca sui fili (`f6/fili.md:359`); la
  frase «ditele che mi dispiace» (`A091:135`) no, perché la sente solo chi chiede di Marney al fantasma.
- **R19, Marta.** EN `\n"Have you heard? No more lanterns going out, no more chill in the dining room. I slept the whole night through!"*\n\n"Perhaps we needn't move after all."\n`
  IT `\n"Avete saputo? Niente più lanterne che si spengono, niente più gelo in sala da pranzo. Ho dormito tutta la notte!"*\n\n"Forse non dovremo trasferirci, dopotutto."\n`
- **R20, Gideon.** EN `\n"So it was old Quen that Marta saw, wandering about. And now he's gone to his rest." He raises his mug. "To you, Quen, old mate."\n`
  IT `\n"Dunque era il vecchio Quen, quello che Marta ha visto aggirarsi qui. E ora riposa." Alza il boccale. "Alla tua, Quen, vecchio amico."\n`
- **R21, Yorl.** EN `\nHe grips his hook until his knuckles go white.*\n\n"Michael. I never liked how he looked at the girl. I said we needed a better witness... turns out Quen was the best one."\n`
  IT `\nStringe il gancio finché le nocche diventano bianche.*\n\n"Michael. Non mi è mai piaciuto come guardava la ragazza. Lo dicevo che ci voleva un testimone migliore... alla fine il migliore era Quen stesso."\n`
- **R22, Trenton.** EN `\n"I hear it was never gargoyles at all." His smile wilts further.*\n\n"I had half the town searching for them, while the murderer walked our streets. Skara Brae is in your debt."\n`
  IT `\n"Ho saputo che i gargoyle non c'entravano affatto." Il suo sorriso appassisce ancora di più.*\n\n"Ho mandato mezzo paese a cercarli, mentre l'assassino passeggiava per le nostre strade. Skara Brae vi è debitrice."\n`
  (il «sorriso appassito» è la sua descrizione, `A082:3`).
- **R23, Stivius.** EN `\n"Yeah. Ok. Yeah." He will not meet your eyes.*\n\n"That night... I'd had a few. I said gargoyles 'cause everybody said gargoyles. Yeah."\n`
  IT `\n"Sì. Ok. Sì." Non riesce a guardarvi negli occhi.*\n\n"Quella notte... avevo bevuto un po'. Ho detto gargoyle perché tutti dicevano gargoyle. Sì."\n`
  Gideon dice che «ha assaggiato troppo della sua merce» (`A083:118`). È la sola battuta che aggiunge un fatto: per
  questo è facoltativa.

**I compagni e Chuckles** (dopo il saluto; usano il «you» moderno dei loro dialoghi, `A002:6`, `A003:5`, `A004:6`; in
italiano «voi» comunque, `glossario.md:7-9`)

- **R24, Dupre.** EN `\n\n"Just so you know, I sleep with one eye open while our gargoyle friend is around."*\n\n"...Though I'll admit he carries his share of the load."`
  IT `\n\n"Giusto perché lo sappiate: finché c'è il nostro amico gargoyle, dormo con un occhio aperto."*\n\n"...Anche se, lo ammetto, porta la sua parte di bagagli."`
- **R25, Iolo.** EN `\n\n"You know, I've been trying to set some of their words to music. Gargish has a fine rhythm to it, if you don't mind the growling."`
  IT `\n\n"Sapete, sto provando a mettere in musica qualche parola della loro lingua. Il gargoyle ha un bel ritmo, se non vi danno fastidio i ringhi."`
- **R26, Shamino.** EN `\n\n"You've spoken with a wisp? I've walked Spiritwood half my life and never heard one say a word. What do they sound like?"`
  IT `\n\n"Avete parlato con un fuoco fatuo? Ho passato metà della vita a Spiritwood e non ne ho mai sentito uno dire una parola. Che voce hanno?"`
- **R27, Dupre.** EN `\n\n"I don't like the way folk have been looking at us lately. Whatever we've been doing, maybe we should stop."`
  IT `\n\n"Non mi piace come ci guarda la gente, ultimamente. Qualunque cosa stiamo facendo, forse dovremmo smettere."`
- **R28, Iolo.** EN `\n\n"I heard a minstrel in the last town singing about us, and it was not a flattering song. That has never happened to me before."`
  IT `\n\n"Nell'ultima città ho sentito un menestrello cantare di noi, e non era una canzone lusinghiera. Non mi era mai capitato."`
- **R29, Shamino.** EN `\n\n"The beasts of the forest shy away from us now. They know, my friend, even when we pretend not to."`
  IT `\n\n"Ora le bestie della foresta ci evitano. Loro capiscono, amico mio, anche quando noi facciamo finta di niente."`
- **R33, Chuckles.** EN `\n\n"Ho eyo he hum, so the horse has spoken! Was the clue worth all the boots you've broken?"*\n\nHe doubles over, helpless with laughter.`
  IT `\n\n"Ehi oh, trallallà, il cavallo ha parlato! Valeva gli stivali che avete consumato?"*\n\nSi piega in due dalle risate.`
- **R30, Chuckles.** EN `\n\n"Ho eyo he hum, your halo's gone glum! Your virtue's in the bin, and the scoundrels all grin!"`
  IT `\n\n"Ehi oh, trallallà, l'aureola se ne va! La virtù è andata a fondo, e ride il furfante giocondo!"`

**Il karma basso non nomina una causa.** R03, R06 e R27-R30 restano generiche,
come chiede la regola 5 della bozza (`mappa/studio/PROGETTO_F6.md:112`).

### Spoiler

Ogni reazione esce **dopo** l'impresa, e nessuna dice che cosa viene dopo:

- Lord British sulla lingua gargoyle non anticipa nulla sulla loro natura: resta nella sua ignoranza, che Shamino gli
  rimprovera (`A003:61-63`);
- Mariah non nomina la profezia; Nystul dice solo che il libro è arrivato;
- Aganar parla di Beyvin a chi ne ha già trovato la tomba;
- Chuckles non ripete l'indizio di Smith;
- le battute di Skara Brae vengono dopo il confronto con Michael o dopo la pace.

Il sito le mostra solo quando sono state sentite (§10).

---

## 6. Le missioni del catalogo, una per una

Le 30 missioni di `W:dati/catalogo.json` e chi ne parla. Dove nessuno ne parla, c'è il perché.

| Missione (passo) | Reazioni | Perché sì, o perché no |
|---|---|---|
| `missione_avatar` (`otto_rune`) | R01 | le altre tappe no: le pietre lunari stanno fuori dai dialoghi (OBJLIST 0x1c1b); sacra missione, Codex e finale sono troppo a ridosso della fine o spoiler |
| `prime_piste` | R07, R04, R32 | Nystul e Geoffrey, oggi fermi a una frase superata; Gertan a Cove |
| `runa_onesta` | R31 | Aganar, che l'aveva affidata a Beyvin |
| `runa_compassione` | R09, R10 | Anya, la madre, che ha dato o non dato il permesso |
| `runa_valore` | R12 | Nomaan, che l'ha persa |
| `runa_giustizia` | R13, R14 | Lenora e il ladro che l'ha nascosta |
| `runa_sacrificio` (`gilda`) | R15 | Gwenno, che insegna 'Pietre' per la gilda |
| `runa_onore` | — | è la proposta 22 (Whitsaber, `f6/missioni.md`); R01 ne legge il bit |
| `runa_spiritualita` | R17 | Marney, nella cui cassa stava |
| `runa_umilta` | R16 | Conor, il più umile |
| `santuari` | R04, R32 | solo la Compassione: è la spedizione di Geoffrey; gli altri santuari non hanno un PNG legato, e il bit si azzera all'ottavo |
| `pietre_lunari` | — | fuori dai dialoghi |
| `libro_profezie` (`prima_lettura`) | R07 | la traduzione intera no: nessun bit, e dice del «falso profeta» |
| `cubo_ciclopi` | — | Papà reagisce già; nessun terzo plausibile |
| `terra_gargoyle` (`lingua`, `beh_lem`) | R02, R08, R25; R05, R24 | l'amuleto no: i gargoyle reagiscono già (`B068:11-25`, `B073:7`) |
| `lenti` | — | Ephemerides e Naxatilor reagiscono già |
| `mongolfiera` | — | nessun PNG legato all'impresa; il pallone ripiegato (420) si legge, ma nessuno avrebbe motivo di parlarne |
| `sacra_missione` | — | spoiler (variabile 26) |
| `sherry` (`si_unisce`) | R11 | Dr Cat reagisce già (`B011:18-26`); Cullen il fornaio è il secondo, naturale |
| `caccia_chuckles` (`smith`) | R33 | Chuckles, che l'ha mandata |
| `mago_di_oz` | — | Lord British reagisce già e premia |
| `fantasma_quenton` (`pace`, `confronto`) | R18-R23 | il paese di Skara Brae |
| `torta` | — | Shubin, già sistemato nella F6 (`mod/B054_Shubin.u6s:7-13`) |
| `gilda_ladri` | — | nessuno saprebbe nulla |
| `mappa_strappata` | — | Homer e Whitsaber reagiscono già; il tesoro è la mezza tavola, a cui Mariah reagisce (`A033:65-77`) |
| `becchini` | — | Glen e Mole reagiscono l'uno all'altro |
| `mantra_elad` | — | solo Elad |
| `libro_snilwit` | — | Dr Cat reagisce già |
| `scudo_serpente` | — | Serpent's Hold reagisce già (Koranada, Gherick) |
| `fuochi_fatui` | R26 | Shamino, che dei fuochi fatui sa poco |
| karma (fasce 0 e 1) | R03, R06, R27-R30 | Lord British e i compagni sotto 40, Geoffrey e Chuckles sotto 20 |

---

## 7. I bit «già detto»

Verificati con uno script (scratch `bit.py`) che cerca `FLAG`, `SETF` e `CLEARF` in queste fonti:

- tutti i 200 listati di `src/` e i 22 di `mod/`, compreso `mod/B054_Shubin.u6s` di oggi;
- le condizioni di `W:dati/catalogo.json`, `traguardi_nuovi.json`, `traguardi_generali.json`, `indizi.json`;
- i bit di `album.json`.

Il Lua di Ultima VI scrive solo il bit 7 di Quenton (`L:magic/circle_05/seance.lua:6-7`), più il codice ALT 242 dei
trucchi, che tocca qualunque bit (`scummvm-it/devtools/create_ultima/files/ultima6/scripts/common/common.lua:251-275`).
Il C++ legge solo il bit 5 di Lord British, per la Sfera (`N:usecode/u6_usecode.cpp:1196`). Il menu di prova di Iolo
tocca qualunque bit, per scelta di chi gioca (`f6/missioni.md:95-97`). Il **bit 0** resta «conosciuto», come lo
legge il sito (`mappa/cronista.py:2726-2740`).

| PNG | Bit usati oggi | Bit proposti qui | Altre ricerche della F6 | Liberi dopo |
|---|---|---|---|---|
| 5 Lord British | 0, 5, 7 | 1, 2, 3 | nessuno | 4, 6 |
| 7 Geoffrey | 0, 7 | 1, 2, 3 | — | 4-6 |
| 6 Nystul | 0, 7 | 1 | la variante (c) di Matt tocca la stessa riga, non i bit (§14) | 2-6 |
| 33 Mariah | 0, 5, 7 | 1 | — | 2-4, 6 |
| 15 Anya | 0 | **6** | 1-5, Matt (`f6/missioni.md:102`) | 7 |
| 25 Cullen | 0 | 1 | la carità del fornaio, se scelta, prende il 2 (§14) | 3-7 |
| 39 Aganar | 0 | 1 | — | 2-7 |
| 44 Nomaan | 0 | 1 | — | 2-7 |
| 59 Lenora | 0, 1 | 2 | — | 3-7 |
| 60 Boskin | 0, 1 | 2 | — | 3-7 |
| 66 Gwenno | 0 | 1 | — | 2-7 |
| 89 Marney | 0 | 1, 2 | — | 3-7 |
| 94 Conor | 0 | 1 | — | 2-7 |
| 124 Gertan | 0 | 1 | — | 2-7 |
| 82 Trenton, 83 Gideon, 84 Stivius, 85 Marta, 86 Yorl | 0 | 1 | l'epilogo è passato qui (`f6/fili.md:12`) | 2-7 |
| 2 Dupre, 3 Shamino, 4 Iolo | 0 | 1, 2 | — | 3-7 |
| 10 Chuckles | 0 | 1, 2 | — | 3-7 |

In tutto **32 bit nuovi su 23 PNG**: R09 e R10 condividono il bit 6 di Anya. Le regole seguite:

- non si usa mai il bit 7, tipico delle missioni;
- non si toccano i bit di Ariana, Matt, Tiberius, Kenneth e Whitsaber (proposte 15 e 22), di Manrel, Lazeena e
  Artegal (`f6/fili.md`), né di Shubin (`mod/B054_Shubin.u6s:7-9`).

---

## 8. Le dimensioni dei listati

Byte del listato decompresso, cioè quanto ne legge il motore. «Oggi» è la build italiana di oggi, ricostruita in
memoria e uguale a `build/ul6`. «Dopo» aggiunge le reazioni. Calcolo
in scratch con `misura.py` e `reazioni.py`, sui 23 listati assemblati davvero.

| PNG | Oggi | + reazioni | Dopo | Margine | Inglese oggi → dopo |
|---|---|---|---|---|---|
| Lord British | 7837 | 572 | **8409** | 1830 | 7249 → 7795 |
| Gideon | 8235 | 161 | **8396** | 1843 | 7086 → 7242 |
| Yorl | 7082 | 228 | 7310 | 2929 | 6342 → 6538 |
| Iolo | 5764 | 332 | 6096 | 4143 | 5461 → 5789 |
| Mariah | 5453 | 168 | 5621 | 4618 | 5240 → 5422 |
| Anya | 5145 | 397 | 5542 (circa 6790 con Matt) | circa 3450 | 4984 → 5360 |
| Marney | 4733 | 525 | 5258 | 4981 | 4416 → 4897 |
| Nomaan | 4498 | 247 | 4745 | 5494 | 4243 → 4465 |
| Stivius | 3880 | 171 | 4051 | 6188 | 3448 → 3609 |
| Trenton | 3764 | 238 | 4002 | 6237 | 3302 → 3504 |
| Lenora | 3065 | 209 | 3274 | 6965 | 2701 → 2884 |
| Cullen | 2936 | 229 | 3165 | 7074 | 2699 → 2919 |
| Chuckles | 2867 | 284 | 3151 | 7088 | 2560 → 2859 |
| Gwenno | 2967 | 171 | 3138 | 7101 | 2697 → 2851 |
| Boskin | 2772 | 154 | 2926 | 7313 | 2558 → 2686 |
| Shamino | 1911 | 320 | 2231 | 8008 | 1761 → 2054 |
| Aganar | 1838 | 350 | 2188 | 8051 | 1653 → 1972 |
| Conor | 1905 | 208 | 2113 | 8126 | 1774 → 1958 |
| Dupre | 1440 | 333 | 1773 | 8466 | 1238 → 1559 |
| Nystul | 1375 | 184 | 1559 | 8680 | 1434 → 1620 |
| Gertan | 1357 | 195 | 1552 | 8687 | 1190 → 1388 |
| Geoffrey | 935 | 613 | 1548 | 8691 | 874 → 1467 |
| Marta | 1293 | 186 | 1479 | 8760 | 1106 → 1283 |

- **In tutto**: +6475 byte nella build italiana.
- **Anya con Matt**: la ricerca «missioni» misura 6392 byte (`f6/missioni.md:173`); con le reazioni circa 6790.
- **I file**: con tutti i listati e i testi finali `CONVERSE.A` passa da 179010 a 182955 byte compressi e
  `CONVERSE.B` da 166073 a 166208. Per la libreria non c'è un limite noto: gli offset sono a 32 bit
  (`tools/u6lib.py:25-37`), e l'originale ha caricato quella build senza problemi.

---

## 9. Lotti, ordine e collaudo

| Lotto | Che cosa | Listati | Impegno | Dipende da | Alla fine si vede |
|---|---|---|---|---|---|
| **R1** | le imprese della missione: R01-R13, R15-R17, R31 (17 battute; R14 e R32 facoltative). Lord British e Geoffrey per intero, karma compreso, così i loro listati si aprono e si collaudano una volta sola | 12 (`A005`, `A006`, `A007`, `A015`, `mod/A025`, `A033`, `A039`, `A044`, `A059`, `A066`, `A089`, `A094`), più `A060` e `B025` per le facoltative | **M** | R0; per R01 il bit 4 di Whitsaber della 22; per Anya i blocchi di Matt (stesso saluto) | il castello e le città delle rune notano le imprese |
| **R2** | l'epilogo di Skara Brae: R18-R22 (R23 facoltativa) | `A089` (già aperto in R1), `A085`, `A083`, `A086`, `A082`, più `A084` | **S** | R0; Marney è condivisa con R1: chi viene dopo parte dal `mod` dell'altro | Skara Brae sa chi ha ucciso Quenton |
| **R3** | i compagni, Chuckles e il karma basso: R24-R30, R33 | `A002`, `A003`, `A004`, `A010` | **S** | — | i compagni commentano, se interrogati |
| **Sito** | `reazioni.json`, diario, album, traguardi, Annali (§10) | `mappa/` | **S-M** | R1 | il registro delle voci su di te |

**Ordine consigliato**: R0, R1, R2, R3, con il sito accanto a R1. R2 è autonomo e si può anche fare per primo,
subito dopo R0.

**Come si collauda ogni lotto** (come la F5.7):

1. `u6it.py build`, `tools/qa.py traduzione/dialoghi.po`, `tools/roundtrip.py` (dentro `tools/`).
2. Una partita di prova per motore, in ScummVM, su copie dei salvataggi ritoccate:
   - flag e karma si scrivono direttamente in OBJLIST: flag a 0x17f1 + PNG, karma a 0x1bf9, lingua gargoyle a 0x1c4f
     nell'originale e a 0x1c5f in ScummVM;
   - gli oggetti (rune) e i compagni (Beh Lem, Sherry) sono più laboriosi, perché l'inventario sta nel blocco OBJBLK
     della casella (`traduzione/bug_originali.md:190-192`). Conviene partire da un salvataggio vero che li abbia.
3. Per ogni reazione:
   - la prima volta esce, la seconda no;
   - con due reazioni «da dire», ne esce una per visita;
   - con la condizione falsa non esce;
   - per le reazioni al karma, il bit si rispegne sopra la soglia.
4. **Lord British in tutti i rami, nell'originale** (la critica lo chiede, ed è il dialogo che ogni partita apre per primo):
   - le 10 domande del Compendio (`A005:301-504`) e il fallimento (`L036`);
   - la chiave e il racconto (`L005`, `L006`); la chiave smarrita (`L007`);
   - il saluto con ciascuna delle tre reazioni (`L008`);
   - le parole chiave del ciclo (`A005:102-233`), fra cui:
     - «mous,sher», con e senza Sherry;
     - «wiza,oz,book» nei tre rami (`L010`-`L011`, il premio con `CANCARRY`);
     - «heal» (`L013`-`L014`), «rep» (il racconto ripetuto), «moon…» (bit 5, la Sfera);
     - «bye» e il jolly.

---

## 10. Che cosa ne trae il sito

Tutto si fonda sui bit «già detto», che il sito legge **in entrambi i motori**: in ScummVM da `vivo.json`

1. **`W:dati/reazioni.json`** (nuovo, S). Per ogni reazione:
   - `id`, `npc`, `bit`, `lotto`, `tipo` (impresa, compagnia, lingua, karma);
   - `si_rispegne` per quelle del karma, `sempre` per Nystul;
   - il passo del catalogo a cui si lega (per esempio `missione_avatar/otto_rune`, `fantasma_quenton/pace`,
     `caccia_chuckles/smith`);
   - un **riassunto** senza spoiler, la **riga di diario** e la battuta italiana.

   Lo scrive chi implementa, dalla testa dei listati. È un dato del mondo, che una Britannia a più giocatori riusa
   così com'è (F7).
2. **Il diario** (cronista, S).
   - **Quando**: un bit «già detto» passa da 0 a 1, ma non su uno stato `caricato` (`mappa/cronista.py:2552-2553`).
     È lo stesso schema degli abitanti conosciuti (`cronista.py:2729-2740`), e dopo un caricamento la reazione entra
     in memoria senza riga (`annota_senza_riga`, `:2116`).
   - **Che cosa**: un tipo di evento nuovo, `reazione`, con l'id della reazione come riferimento.
   - **La voce** è quella del diario, cioè il «tu» («Conosci…», «Ora comprendi la lingua dei gargoyle»,
     `cronista.py:2740`, `2745`), non il «voi» dei dialoghi. Per esempio:

     | Reazione | Riga di diario |
     |---|---|
     | R02 | «Lord British sa che parli la lingua dei gargoyle.» |
     | R01 | «Lord British saluta le otto rune ritrovate.» |
     | R10 | «Anya sa della bugia che hai detto ad Ariana.» |
     | R18 | «A Skara Brae, Marney sa chi ha ucciso suo padre.» |
     | R31 | «Aganar apprende da te la morte di Beyvin.» |
     | R03 | «Lord British ti rimprovera: a corte giungono voci sulle tue azioni.» |

   - Le righe finiscono anche nel diario nel gioco (tasto J, `mappa/studio/TELEMETRIA.md` §9), e sono «gesta»
     pronte per Iolo che canta al bivacco (`f6/motore.md`).
3. **L'album dei personaggi** (S).
   - **Il problema**: `genera_album.py` raccoglie da sé ogni bit acceso da un `SETF`
     (`mappa/strumenti/genera_album.py:214-239`), e la barra «Che cosa sai di…» li conta
     (`W:assets/personaggi.js:597-601`, `964-975`). Senza ritocchi, i bit «già detto» finirebbero nella barra: quella
     di Lord British passerebbe da 3 a 6 voci, e i bit del karma, che si rispengono, la farebbero calare.
   - **La correzione**: escluderli, come oggi si fa con i contatori di Penumbra (`BIT_CONTATORE`,
     `genera_album.py:68`; `tools/README.md:182-184`), leggendo l'elenco da `reazioni.json`.
   - **La scheda del PNG** mostra invece una riga «Ti ha parlato di: …» con le sole reazioni sentite.
4. **Traguardi** (S): in `W:dati/catalogo.json`, accanto a quelli di Ariana, come consiglia la bozza per i traguardi
   fatti di bit di dialogo (`PROGETTO_F6.md:644-646`, D3). Sono i tipi `flag`, `tutte` e `una` che il catalogo usa
   già. Nessuno descrive l'impresa prima che la si faccia.
   - `sulla_bocca_di_tutti`, «Sulla bocca di tutti»: `tutte` dei 13 bit d'impresa del lotto R1 (5/1, 5/2, 7/1, 6/1,
     33/1, 15/6, 25/1, 39/1, 44/1, 59/2, 66/1, 89/1, 94/1). Ha una barra, «7 su 13», perché `flag` è fra le condizioni
     che si accumulano (`cronista.py:321-322`). Categoria incontri.
   - `skara_brae_ricorda`, «Skara Brae ricorda Quenton»: `tutte` di 89/2, 85/1, 83/1, 86/1, 82/1. Categoria incontri.
   - `le_malelingue`, «Le malelingue», **segreto**: `una` di 5/3, 7/3, 2/2, 4/2, 3/2, 10/1. Categoria virtù. Un
     traguardo sbloccato resta tale anche se il bit si rispegne.
   - `un_gargoyle_a_corte`, «Un gargoyle a corte», segreto: `una` di 7/2, 2/1.

   Gli id sono liberi in `catalogo.json`, `traguardi_nuovi.json` e `traguardi_generali.json`.
5. **Gli Annali** (S): nel riquadro degli incontri, «Voci su di te: 12 su 33», dai bit sentiti almeno una volta. Il
   cronista li ricorda: un bit del karma che si rispegne resta contato.
6. **Una statistica facoltativa, «La notizia corre»**: per ogni reazione d'impresa, il tempo di gioco fra il passo
   del catalogo (la runa avuta, la pace di Quenton) e la reazione, per esempio «Lord British l'ha saputo dopo tre
   giorni». Il cronista ha già i due istanti.
7. **Il registro delle conversazioni** di ScummVM (`CONV-*.json`, `TELEMETRIA.md:323-442`) non ha bisogno di nulla
   di nuovo.
   - Le battute vi entrano da sole, come righe `png` o `narratore`.
   - Non hanno parole evidenziate, quindi non toccano le «parole mai chieste» (§8.3).
   - Facoltativo: confrontando il testo con `reazioni.json`, il cronista può legare la riga di diario alla
     conversazione (`s`, `n`) in cui la reazione è stata detta.
8. **Lo spoiler** (livello globale, D19 della F5):
   - con «Nessuno» e «Prudente» il sito mostra solo le reazioni sentite;
   - con «Tutto» anche l'elenco delle altre, con il riassunto ma non la battuta.

---

## 11. ScummVM

| Punto | ScummVM | Che cosa si fa |
|---|---|---|
| lunghezza di un dialogo | nessun limite (`N:core/converse.cpp:667-702`) | il controllo nel builder e una riga in `mappa/manuale/motori.json`, che oggi ha 12 righe e nessuna sui dialoghi lunghi (D-R7) |
| `OBJINPARTY` dentro le borse | le trova (`N:actors/actor.cpp:744-760`) | niente: le reazioni alle rune escono anche con la runa in una borsa |
| `OBJINPARTY` e qualità | la qualità è ignorata | per le rune è indifferente |
| lingua gargoyle | 0x1c5f | ciascun motore la passa giusta (variabile 21) |
| furto e guardie | uguale (`L:actor.lua:2424-2425`, `2465`) | le battute non nominano la causa (§5) |
| compagno caduto | −5 (`L:actor.lua:1159`) | idem |
| la barra del karma | annuncia il cambio di fascia (`N:gui/widgets/karma_bar.cpp:90-99`) | nell'originale le reazioni al karma basso sono l'unico segnale nel gioco |

---

## 12. Certo e da provare

**Certo**:

- il meccanismo nell'originale, nelle due posizioni (prima e dopo il saluto), con `BYE` (Geoffrey, Nystul) e con il salto al
  ciclo (compagni): condizione composta, bit «già detto», una reazione per conversazione, bit del karma che si
  rispegne;
- `OBJINPARTY` nell'originale guarda dentro le borse;
- il furto costa karma nell'originale;
- che i 23 listati si rileggono uguali, che la build parte nell'originale, e i byte del §8;
- i bit liberi (§7), le fasce del karma (§3), i precedenti di Origin per ogni condizione (§4.4);
- che le 33 traduzioni passano i controlli di `tools/qa.py`.

**Da provare**, nel collaudo dei lotti:

- **P-R4** (originale, nel lotto R1): tutti i rami di Lord British (§9).
- **P-R5** (ScummVM): lo stesso meccanismo. Il rischio è basso: gli stessi opcode li usano Penumbra e le correzioni
  della F5.7, collaudate in ScummVM.
- **La resa nella pergamena originale** dei testi più lunghi, R31 (321 byte), R18, R10 e R22. Le attese `*` sono giuste
  nelle sette viste oggi.
- **R01 vera con le rune vere**: la forma è provata, il caso reale no. Serve un salvataggio vero con le otto rune.
- **Anya con i blocchi di Matt** (lotto R1, con il listato della ricerca «missioni»).
- **Una runa in una borsa dentro un'altra borsa**, nell'originale. È raro; facoltativa.

Non serve più **P-R2** (meditare con il campo di forza su): R04 e R32 ora sono vere in ogni caso. Resta un dubbio
del catalogo, non di questa proposta (`mappa/ricerca/revisione.md:232`).

---

## 13. Scartate, e perché

| Idea | Perché no |
|---|---|
| le guardie | attori temporanei: i loro flag ripartono da zero (`N:actors/actor_manager.cpp:780`; `mappa/ricerca/revisione.md:293`) |
| reazioni al karma alto | si parte da 75 o 81: scatterebbero subito (`critica_meccaniche.md:384-387`) |
| un saluto di «riscatto» quando il karma risale | servirebbe un secondo bit «è stato basso» per PNG; si può aggiungere dopo, se le reazioni al karma piacciono |
| il santuario «liberato» | lo dice solo la mappa (il campo di forza sparito); il dialogo vede il bit dell'altare, che vuol dire «meditato» (§5) |
| pietre lunari, mongolfiera, Codex, finale | stato fuori dai dialoghi, nessun PNG legato, o troppo a ridosso del finale (§6) |
| la sacra missione (variabile 26) per Lord British | a Britannia nessuno la conosce; rischio di anticipare troppo |
| la traduzione intera del Libro delle Profezie | nessun bit; e dice del «falso profeta» |
| il libro del Mago di Oz | Lord British reagisce già, e premia (`A005:246-271`) |
| l'Ordine del Serpente d'Argento, la gilda dei ladri | Serpent's Hold reagisce già; della gilda nessuno saprebbe nulla |
| Whitsaber e la Runa dell'Onore | è la proposta 22 (`f6/missioni.md`) |
| Manrel e i fiori per Beyvin | è un filo di `f6/fili.md` (§4.3): un PNG, una modifica sola |
| Dezana a Skara Brae | nel suo dialogo nessun legame con il delitto |
| la Terra dei Gargoyle | l'originale reagisce già a lingua, amuleto e Beh Lem (`B068:11-29`, `B073:7`) |
| Beh Lem per Anya o per altre botteghe | bastano Geoffrey e Dupre; il resto diventerebbe ripetitivo |
| Iolo che riconosce il suo cavallo Smith | Smith è suo; basta Chuckles, che ha mandato l'Avatar fin lì |

---

## 14. Coordinamento con le altre ricerche della F6

- **Missioni** (Matt e le rune, `f6/missioni.md`):
  - *Anya*: Matt usa i bit 1-5, le reazioni il 6. I blocchi di Matt stanno in testa al saluto e saltano a `L002`
    (`f6/missioni.md:650-660`, `700-726`). Con le reazioni prima del saluto (D-R9 a), queste vanno subito dopo i
    blocchi di Matt e prima del benvenuto: esce una cosa per volta senza altro lavoro.
  - *Ariana*: R09 e R10 leggono i bit 5 e 6 di Ariana. Se la 22 cambia il loro significato quando la runa viene
    riprestata, va riletta la condizione.
  - *Whitsaber*: R01 legge il bit 4 della 22 (`f6/missioni.md:105`).
  - *Lord British*: la 22 non lo tocca.
- **Fili sciolti** (`f6/fili.md`):
  - l'epilogo di Skara Brae è il lotto R2; R18 porta a Marney le ultime parole di Quenton, come la ricerca
    suggerisce (`f6/fili.md:359`);
  - Manrel (§4.3) resta là. Se Manrel chiede la Runa dell'Onestà come prova (`f6/fili.md:14`), R31 di Aganar ci sta
    accanto senza toccarsi: listati diversi;
  - Lazeena e Artegal (§4.1) stanno nella stanza di Gertan (R32): listati diversi.
  - Selganor: il filo di riserva dell'aeronauta (§4.7) prenderebbe il suo bit 1 (`f6/fili.md:327`); R15 legge solo il
    bit 6.
- **Motore e gesto** (`f6/motore.md`):
  - la carità del fornaio (variante B) usava il bit 1 di Cullen (`f6/motore.md:353-357`), come R11. Se la si sceglie,
    prende il **bit 2** (proposta della bozza, `PROGETTO_F6.md:159`). Nessun altro conflitto;
  - la variante C del gesto, «sotto 20», è già il ramo karma di R06 e R30;
  - Iolo che canta: le righe di diario delle reazioni.
- **Nystul**: R07 e la variante (c) della catena di Matt toccano la stessa riga (`A006:64-66`). Se si scelgono
  tutte e due, vanno scritte insieme (`PROGETTO_F6.md:164`).
- **Shubin**, **botteghe**: nessuna sovrapposizione.
- **Per la bozza** (`PROGETTO_F6.md`), da aggiornare:
  - la tabella dei bit del §2.3: Aganar 1, Gertan 1, Chuckles 1-2;
  - i byte del §2.4: Lord British 8409, Gideon 8396, Yorl 7310;
  - P-K1 ormai fatta, P-R2 e P-R3 chiuse (§4.2-4.3 della bozza);
  - D14 (b) non serve più: il furto è provato, ma le battute restano generiche (§5).

---

## 15. Che cosa cambia rispetto alla stesura del 7 ottobre

1. **La posizione nel saluto**:
   - Lord British, Anya e Mariah: la reazione va *prima* della riga che finisce con la domanda, come Dr Cat e
     Draxinusom.
   - Ne viene gratis il coordinamento con Matt: nessun salto da aggiungere.
2. **Cinque prove nuove nell'originale**:
   - il limite riconfermato;
   - P-R3, le borse, chiusa;
   - P-R6, il bit del karma che si rispegne;
   - P-K1, il furto;
   - la build con tutti i 23 listati e sette reazioni nuove viste.
3. **Tre reazioni nuove**:
   - R31, Aganar e la Runa dell'Onestà: chiude un'incoerenza dell'originale (D-R10);
   - R33, Chuckles e Smith;
   - R32, Gertan, facoltativa.

   Ora ognuna delle otto rune, tranne l'Onore (proposta 22), ha la sua reazione nella sua città.
4. **Testi rivisti**:
   - R04: «avete pregato all'altare», non «avete vinto». Così non serve più P-R2.
   - R05: niente «castello».
   - R06 e R30: nessuna causa nominata.
   - R09 e R10: vere anche con la runa riportata; R10 toglie il benvenuto dopo il rimprovero.
   - R15: senza «membro», per non fissare il genere.
   - R16: vale anche con la scorciatoia di Antonio.
   - R18: porta a Marney le ultime parole di Quenton, come suggerisce la ricerca sui fili (`f6/fili.md:359`).
   - R01-R03: senza `$P`, che il saluto dopo già contiene.
5. **Il diario parla al «tu»**, come il cronista, non al «voi».
6. **I traguardi in `catalogo.json`** (D3 della bozza), non in `traguardi_nuovi.json`.
7. **I numeri**:
   - il blocco che rispegne il karma costa 15 byte, non 13;
   - il censimento dei saluti è rifatto (§2);
   - le righe del Lua in L2 sono aggiornate (§3);
   - il totale passa da 5801 a 6475 byte per 33 reazioni, invece di 30.

---

## 16. Decisioni

La prima opzione è quella consigliata.

**D-R1. Quante reazioni, e in che lotti.**
- (a) Le 30 dell'elenco, più le 3 facoltative di D-R8, in tre lotti: R1 imprese (M), R2 Skara Brae (S), R3
  compagni e karma basso (S). Prima, il lotto R0 del builder (S). **Consigliata.**
- (b) Solo R1 e R2 senza facoltative: 22 battute, circa 4,7 KB. Compagni e karma basso rinviati.
- (c) Tutto in un lotto solo: un collaudo, ma lungo e con 23 listati aperti insieme.

**D-R2. Una volta sola o sempre?**
- (a) Una volta sola, con il bit «già detto»: 32 bit nuovi, che il sito legge in ScummVM per diario e
  traguardi. Nystul (R07) resta «sempre», perché sostituisce un sollecito superato. **Consigliata.**
- (b) Sempre, finché la condizione vale: nessun bit, ma ripetitivo (Lord British loderebbe le rune a ogni cura) e
  invisibile al sito.
- (c) A caso, una volta su tre, come Boskin (`A060:10`): niente bit, meno ripetitivo, ma il sito non le vede.

**D-R3. Il karma basso.**
- (a) Lord British e i tre compagni sotto 40 (Cammino incerto e sotto); Geoffrey e Chuckles sotto 20 (Via
  dell'ombra). Il bit si rispegne quando il karma risale, così una nuova caduta si nota di nuovo; le battute non
  nominano una causa. **Consigliata.**
- (b) Le stesse, ma una volta per partita: il bit non si rispegne.
- (c) Niente karma nei dialoghi: basta Penumbra, che legge l'aura a pagamento (F5.7).

**D-R4. Lord British.**
- (a) Tre reazioni (otto rune, lingua gargoyle, karma sotto 40), da 7837 a 8409 byte, con il collaudo di tutti i
  rami nell'originale. **Consigliata.**
- (b) Una sola, le otto rune (circa 8100 byte).
- (c) Nessuna: le notizie di corte le danno Geoffrey e Nystul, e Lord British resta com'è.

**D-R5. Le otto rune e la custodia della proposta 22.**
- (a) Lord British conta come «ritrovate» anche le rune date in custodia: il bit 6 di Ariana, il bit 6 di Selganor,
  il bit 4 di Whitsaber. La battuta dice «ritrovate», non «me le mostrate». **Consigliata.**
- (b) Solo le otto rune nella compagnia insieme: chi ne affida una prima di avere le altre non la sente mai.
- (c) Lord British parla già alla quarta runa (si contano con `ADD`): prima, ma meno solenne.

**D-R6. Il sito.**
- (a) Tutto il §10, S-M. **Consigliata.** Comprende:
  - `reazioni.json`;
  - la riga di diario al «tu» per ogni reazione sentita;
  - l'album corretto, con «Ti ha parlato di»;
  - quattro traguardi in `catalogo.json`;
  - il conteggio negli Annali.
- (b) Solo il diario e la correzione dell'album (S).
- (c) Niente: le reazioni restano nel gioco e nel registro delle conversazioni di ScummVM. Anche così
  `genera_album.py` va corretto, o le barre «Che cosa sai di…» cambiano.

**D-R7.
- (a) In più, una riga in
  `mappa/manuale/motori.json` e una in `tools/README.md`. È il lotto R0, S, prima di ogni lotto di dialoghi della F6.
  **Consigliata.**
- (b) Solo l'avviso.
- (c) Solo la nota nel README.

**D-R8. Le tre facoltative.**
- (a) Sì a tutte e tre: **consigliata**.
  - Stivius (R23) chiude il «lo giurò» della F3;
  - Boskin (R14) è una battuta in più nella prigione di Yew;
  - Gertan (R32) dà voce ai feriti di Cove.
- (b) Solo Stivius e Gertan.
- (c) Nessuna.

**D-R9. Dove va la reazione quando il saluto finisce con una domanda** (Lord British, Anya, Mariah).
- (a) Prima della riga di saluto, come Dr Cat e Draxinusom. La domanda resta l'ultima cosa prima di «dite:», e con
  Anya non serve altro lavoro per i blocchi di Matt. **Consigliata.**
- (b) Dopo il saluto, come nella prima stesura (provata il 7 ottobre). Il PNG chiede «di che cosa desiderate
  parlare?» e poi continua a parlare; con Anya il blocco di Matt deve saltare oltre le reazioni.
- (c) Spezzare la riga del saluto in due e mettere la reazione in mezzo: più naturale, ma cambia due voci tradotte
  di Origin per PNG.

**D-R10. Aganar e la morte di Beyvin (R31).**
- (a) Sì: Aganar, vedendo la Runa dell'Onestà, capisce che Beyvin è morto. Chiude l'incoerenza dell'originale, in
  cui lo crede vivo (`A039:58`, `70`), mentre Penumbra lo sa sepolto. **Consigliata.**
- (b) Sì, ma senza la morte: «la runa di Beyvin è in buone mani», e l'incoerenza resta.
- (c) No: la Runa dell'Onestà resta senza reazione nella sua città.

---

## Fonti lette

**Studio e progetto**
- `mappa/studio/meccaniche.md:463-479`
- `mappa/studio/critica_meccaniche.md:239-256`, `380-425`
- `mappa/studio/PROGETTO_F5.md:1061-1079`, `1083`, `1115`, `1166-1175`
- `mappa/studio/PROGETTO_F6.md` (la bozza della prima tornata: §2.2-2.4, §3.3, §4, D3, D11-D17)
- `mappa/studio/TELEMETRIA.md:323-442` (§8)
- `mappa/ricerca/revisione.md:232`, `293`
- `mappa/ricerca/meccaniche.json:466-489`
- `traduzione/bug_originali.md:185-192`
- `traduzione/glossario.md`
- `tools/README.md`
- `mappa/LEGGIMI.md:84-88`
- `mappa/manuale/motori.json`

**Le altre ricerche della F6** (per il coordinamento): `f6/missioni.md`, `f6/fili.md`, `f6/motore.md`.

**Listati** (`src/converse/`, e `mod/converse/` dove c'è)
- A002 Dupre, A003 Shamino, A004 Iolo, A005 Lord British (per intero), A006 Nystul, A007 Geoffrey, A010 Chuckles
- A013 Ariana, A014 Matt, A015 Anya, A025 Cullen (mod), A033 Mariah, A039 Aganar, A040 Manrel, A041 Penumbra (mod)
- A044 Nomaan, A059 Lenora, A060 Boskin, A064 Selganor, A066 Gwenno, A076 Whitsaber, A081 Tobatha
- A082 Trenton, A083 Gideon, A084 Stivius, A085 Marta, A086 Yorl, A089 Marney, A090 Michael (mod), A091 Quenton (mod)
- A092 Antonio, A094 Conor
- B011 Dr Cat, B017 Homer, B025 Gertan, B026, B027 Sasha, B033 Smith, B065 Beh Lem, B066 Bolesh, B068 Draxinusom
- B069 Naxatilor, B073 Artigiano, B094 Compassione, B096 Giustizia, B101 Singolarità, B102 Fuoco fatuo
- il censimento automatico dei saluti di tutti i 200

**Motore**
- `N:core/converse.h:62-75`, `N:core/converse.cpp:236-254`, `667-702`
- `N:core/converse_interpret.cpp:1007-1017`, `1066-1086`
- `N:core/party.cpp:505-517`, `N:actors/actor.cpp:742-762`, `N:actors/actor_manager.cpp:100-110`, `775-782`
- `N:gui/widgets/karma_bar.cpp:30-99`, `N:core/player.cpp:236-248`, `N:usecode/u6_usecode.cpp:1196`, `N:misc/live_state.cpp:310`
- `L:actor.lua:1159`, `1241`, `2402-2470`; `L:magic/circle_05/seance.lua`; `common/common.lua:251-275`

**Strumenti**
- `tools/u6it.py:84-166`, `448-476`
- `tools/u6conv.py:1-80`, `418-490`
- `tools/u6lib.py`, `tools/qa.py`

**Sito**
- `mappa/cronista.py:205-212`, `318-325`, `2110-2124`, `2548-2556`, `2722-2747`
- `mappa/strumenti/genera_album.py:68`, `214-239`
- `W:assets/personaggi.js:594-603`, `960-978`; `W:assets/archivio.js:15-20`; `W:assets/cronaca_avatar.js:16`, `69`
- `W:dati/catalogo.json`, `traguardi_nuovi.json`, `traguardi_generali.json`, `indizi.json`, `album.json`,
  `personaggi.json`, `nomi_oggetti.json`

**Script e schermate delle prove** (in scratch, fuori dal progetto)
- `misura.py`, `reazioni.py`, `costo.py`, `bit.py`, `censimento.py`
- `prep.py`, `prep2.py`, `giro.sh`, `k.sh`, `mem.py`, `save.py`
- `listati/` (i 23 listati modificati), `foto/`
