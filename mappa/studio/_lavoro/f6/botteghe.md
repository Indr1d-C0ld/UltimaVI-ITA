# F6 — Botteghe: merci, prezzi e orari

Ricerca e prototipo per la proposta 30 (`mappa/studio/meccaniche.md:627-638`; in classifica a
`mappa/studio/PROGETTO_F5.md:1104`, nella lista della F6 a `PROGETTO_F5.md:1172`).

**Seconda stesura, 8 ottobre 2026.** La prima (7 ottobre) aveva un prototipo che *leggeva* i listati
seguendo le assegnazioni; è andato perso con la `/tmp` al riavvio della macchina. Questo ne è uno nuovo
che li **esegue**: un piccolo interprete con le regole di Nuvie, fatto girare in mondi finti. È più
preciso (trova da solo la contrattazione, gli sconti, le dozzine, le catene di `IF`) e ha portato tre
scoperte nuove (§7). `PROGETTO_F6.md` §3.6 (righe 391-432) e le
decisioni D27-D33 (righe 797-840) riassumono la prima stesura: il §16 dice che cosa cambia.

Il prototipo sta fuori dal progetto (*ora anche dentro: nota dell'8/10/2026 sotto la tabella*), in
`/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f6/botteghe/`:

| File | Che cosa fa |
|---|---|
| `interp.py` | l'interprete dei listati: token di `tools/u6conv.py`, byte assemblati per le tabelle, cornici `IF`/`ELSE`/`ENDIF` e `KEYWORDS`/`ANSWER`/`ENDANSWER`, espressioni in notazione polacca, tabelle intere e di stringhe, come `converse_interpret.cpp`; un mondo finto (compagnia, oro, oggetti, bit, karma, lavoro del PNG) e la visita di tutte le risposte possibili |
| `estrai.py` | sceglie gli 83 listati che muovono oro (`mod/converse` prevale), li fa girare in 7-9 mondi, riduce gli scambi a voci di listino, aggiunge nomi italiani, città e ore al banco. `python3 estrai.py` scrive `proto.json` e `voci.tsv`; con dei nomi stampa solo quelli (`python3 estrai.py A015_Anya`) |
| `misura.py` | conta che cosa esce in automatico e che cosa va scritto a mano (§4) |
| `mostra.py` | il listino di ogni bottega in una riga per voce, per rileggerlo contro i listati |
| `formato.py`, `esempio_botteghe.json` | tre botteghe (Anya, Le'nard, Tiberius) nella forma proposta per `botteghe.json` (§9) |
| `proto.json`, `voci.tsv` | il risultato: 83 dialoghi, 469 voci, ognuna con la fonte `listato:riga` |

Tempo: la visita di tutti gli 83 listati prende 2-3 minuti su sei processi; con la cache, rifare la
riduzione prende due secondi. *Nota dell'8/10/2026 (F6.0, D49 e D37).* L'interprete del progetto è ora `tools/u6interp.py`, descritto in `tools/README.md`, «L'interprete dei listati». Non è `interp.py` copiato: per esempio cambia davvero inventari e portata, e la risposta a `ASK` riscrive la variabile di `INPUT` come fa Nuvie (`f6/prove/interprete/variante_ricerca.py`). La misura di questa ricerca rifatta con `tools/u6interp.py` (`f6/prove/interprete/rifai_misura.py`, poi `confronta.py` e `misura.py`) dà le stesse voci: nessuna differenza di sostanza sugli 83 dialoghi, e gli stessi conteggi del §4 (412, 26, 16 e 13 su 467). Cambiano solo il numero di osservazioni di alcune voci, in 19 dialoghi, e l'esempio di due voci di Dr Cat. Riprovato l'8/10 pomeriggio con l'interprete di quel momento. Rifatto l'8/10 sera, con i listati di Anya e di Tiberius della F6.1 ormai in `mod/converse/`: in quei due dialoghi cambiano solo i numeri di riga delle voci, e merci e prezzi restano gli stessi.

---

## 0. In breve

- **Che cosa c'è.** 81 listati tolgono oro (`DELETE` dell'oggetto 88) e 67 dei 200 hanno tabelle
  `DATA`; i due insiemi si toccano solo in parte, **48** listati stanno in entrambi (riconteggio con
  `grep` su `src/converse/`, come già corretto in `PROGETTO_F6.md:393`). Con i due che danno soltanto oro
  (Terri compra pepite, Elad ricompensa) sono 83 listati; tolto Iolo, che divide l'oro della compagnia
  (`src/converse/A004_Iolo.u6s:451-569`), **82 personaggi commerciano**.
- **Quanto esce in automatico.** 467 voci (Iolo escluso). **412 (88 %) escono giuste senza toccarle**;
  26 hanno il prezzo giusto ma chiedono una riga che dica che cosa si paga (consulti, offerte); 16 sono
  servizi gratuiti da scrivere come nota (guaritori); 13 vanno corrette. Rileggendo se ne trovano altre
  ~10 sbagliate in silenzio e 2 mancanti (§4-§5). In tutto **una sessione di revisione a mano** su 17
  personaggi; 65 personaggi su 82 escono interi.
- **Prezzi uguali in ScummVM.** Merci e prezzi stanno nei `CONVERSE.A/B` della build, uguali; l'aritmetica è intera in entrambi; l'oro nelle borse conta e si spende in entrambi. L'unico prezzo che può cambiare fra i motori è il libro di Dr Cat,
  che dipende dal peso (§8).
- **Gli orari no.** Le agende degli zingari, di Mandrake e di Thindle dipendono dal giorno della
  settimana: **l'originale lo rispetta (provato oggi, P-B1), ScummVM no**. In ScummVM gli zingari stanno
  sempre a Britain e Mandrake sempre a Trinsic; e Taynith, che ogni notte va a Paws, fa chiudere il
  bancone di Dr Cat ogni notte invece che una volta la settimana (§8).
- **Scoperte nuove** (§7): **i sei guaritori resuscitano gratis** se chi porta il corpo ha addosso 400
  monete (350 da Stephanie): pagano solo i poveri, con la colletta; **Le'nard contratta** (−3 monete a
  ogni «no», fino a −9); **Budo fa lo sconto ai soci della gilda dei ladri**; la «lezione di scherma» di
  Andreas è un borseggio da 25 monete; Elad paga 5 monete anche per il mantra sbagliato (ma toglie 5 di
  karma).
- **Confermato dalla prima stesura**: nessun addestratore, nessun traghetto, nessun prezzo legato al
  karma (il karma conta solo per le cure gratis); Charlotte compra la lana solo dall'Avatar; sei «giri»
  di denaro; nessuno vende Aiuto né Armageddon.
- **Proposta** (invariata nella sostanza): un generatore con un file di correzioni e `--controlla`, un
  sesto libro nel Manuale, uno strato della Mappa con le insegne aperte o chiuse all'ora della carta, una
  sezione nella scheda dei Personaggi, sei-otto traguardi. Impegno **M-L**. Cambia dove vive
  l'interprete: in `tools/`, perché serve anche a collaudare i dialoghi della mod (D-B9).

---

## 1. Da dove si parte

- La scheda 30 (`meccaniche.md:627-638`): «estrazione semiautomatica e revisione a mano, come per il
  catalogo»; Anya con i prezzi in `L024` e le merci in `L025`, la torta col prezzo nel testo e nel codice;
  orari dall'`agenda` di `personaggi.json`.
- La critica la conferma (`critica_meccaniche.md:101`) e scarta la 31 nella forma proposta
  (`critica_meccaniche.md:382-399`): la soglia di 80 si raggiunge all'inizio, la divisione intera deforma
  lo sconto. Resta l'idea di un «gesto» (D20, `PROGETTO_F5.md:1310-1318`; la sua forma è nella ricerca
  sul motore, `f6/motore.md`).
- In classifica: impegno M-L, valore medio, F6 (`PROGETTO_F5.md:1104`); nella F6 «le botteghe (30),
  anche come strato della Mappa» (`PROGETTO_F5.md:1172`).
- Difetti e stranezze già noti: la lana (`mappa/ricerca/revisione.md:273`), Charlotte «da confermare»
  (`revisione.md:260`; `traduzione/bug_originali.md:143`), Arbeth che offre 6 e dà 10 (`revisione.md:265`;
  `bug_originali.md:27`), Arturos che si tiene soldi e mappa (`revisione.md:275`), la colletta da 400
  (corretta in F5.7, `bug_originali.md:139`), le pagnotte di Cullen (corrette in F5.7,
  `bug_originali.md:165-174`), il sestante di Ephemerides e i boccali di Amanda (corretti,
  `bug_originali.md:24-25`), Terri che promette 100 e dà 10 (`bug_originali.md:91`), il fuoco fatuo che
  ridà la pergamena di Armageddon (`revisione.md:271`).
- Regola 5 dei dialoghi (`PROGETTO_F5.md:1077`): gli oggetti di missione si prendono dal portatore,
  «l'oro invece si paga dall'Avatar, come fa l'originale». Va precisata: così fanno locande, indovini e
  informatori; le botteghe vere fanno scegliere chi compra (§2.1). Per i dialoghi nuovi la regola resta
  buona; il sito deve dire chi paga.

---

## 2. Come il gioco vende (verificato sui listati e nel motore)

### 2.1 Il pagamento

- **Comprare** è un `DELETE` dell'oggetto 88 seguito da un `NEW` della merce: Anya, la torta,
  `src/converse/A015_Anya.u6s:295-296`. Gli argomenti sono attore, oggetto, qualità, quantità
  (`scummvm-it/engines/ultima/nuvie/core/converse_interpret.cpp:687-701`).
- **Vendere al PNG** è il contrario: Gwenneth ricompra un arco con `DELETE` della merce e `NEW` dell'oro
  (`src/converse/A016_Gwenneth.u6s:333-334`).
- **Chi paga.** Le botteghe chiedono «Which of you?» (`A015_Anya.u6s:171-195`) e tolgono l'oro a quel
  membro (`DELETE 3 VAR d3:0 NPC …`, `A015_Anya.u6s:226`). Locande, indovini, informatori, Glen e i
  furti prendono l'oro dell'**Avatar** (`DELETE d3:1 …`: Peyton `src/converse/A017_Peyton.u6s:59`,
  Heftimus `src/converse/A047_Heftimus.u6s:121`). Nelle lavorazioni paga **chi porta l'oggetto** da
  lavorare, il membro restituito da `OBJINPARTY` (Aaron `src/converse/A069_Aaron.u6s:73-74`; Charlotte
  `src/converse/A095_Charlotte.u6s:104`, `120-121`).
- **Colletta.** Dove la spesa è grossa (resurrezione, atti delle navi, navicella della mongolfiera,
  locanda di Peyton e Doris) se chi paga non basta la compagnia raccoglie l'oro membro per membro:
  Peyton `A017_Peyton.u6s:75-129`, Tiberius `src/converse/A026_Tiberius.u6s:331-385`. Le altre locande
  (Martin, Gideon, Timothy, Petroph) non la fanno: paga l'Avatar o niente.
- **Le scorte.** Quasi tutto nasce dal nulla (`NEW`): scorte infinite. Fanno eccezione gli **atti
  navali** e il **pezzo di mappa di Arturos**, consegnati dal PNG con `GIVE` dopo un `HASOBJ` (Arturos
  `src/converse/B039_Arturos.u6s:23`, `266`); quanti ne hanno lo dice `personaggi.json` (campo `porta`:
  quattro atti a testa per Arty, Peer, Trebor e Fentrissa). Una volta sola: la balestra tripla di
  Gwenneth (bit 2, `A016_Gwenneth.u6s:133-139`, `186`) e la ricompensa di Elad (bit 7,
  `src/converse/B013_Elad.u6s:162`); il libro di Dr Cat si vende una volta perché la copia è una sola (la
  vendita accende il bit 2, `src/converse/B011_Dr__Cat.u6s:619`, che apre il gioco delle perle, `:64`).

### 2.2 Le tabelle

Una tabella `DATA` è una fila di interi a due byte o di stringhe chiuse da zero. Nuvie legge gli interi
a due a due (`get_db_integer`, `converse_interpret.cpp:1391-1409`) e le stringhe secondo il tipo della
variabile che le riceve (`converse_interpret.cpp:1040-1056`, `get_db_string` a `1360-1385`). Anya: prezzi
`04 03 06` in `L024`, oggetti `t u s` = 116, 117, 115 in `L025`, nomi `Mead Ale Wine` in `L026`
(`A015_Anya.u6s:432-437`), letti con lo stesso indice, la variabile 4 (`199`, `226-227`), che le parole
chiave mettono a 0, 1, 2 (`103-114`). Le voci delle tabelle sono tradotte in `traduzione/dialoghi.po`
con il contesto `<dialogo>|tabella` (per Anya `dialoghi.po:3362-3374`).

### 2.3 I tipi di prezzo (tutti trovati dal prototipo, salvo la formula di Dr Cat e le carte di Arturos)

| Tipo | Esempio | Fonte |
|---|---|---|
| costante | la torta di Anya, 8 | `A015_Anya.u6s:277`, `295` |
| da tabella | birra 3, idromele 4, vino 6 | `A015_Anya.u6s:199`, `432-433` |
| da una catena di `IF` | Hendle: il numero del menu sceglie l'oggetto, la tabella il prezzo | `src/converse/B008_Hendle.u6s:113-150`, `174` |
| al pezzo, quantità scelta | razioni di Anya a 4 l'una; torce di Efram a 3 | `A015_Anya.u6s:411-412`; `src/converse/A022_Efram.u6s:207-208` |
| a lotti | Lynn e Nomaan: frecce 4 e dardi 3 **la dozzina** | `src/converse/A029_Lynn.u6s:120-121`; `src/converse/A044_Nomaan.u6s:452-453` |
| con omaggio | Cullen (mod F5.7): oltre undici pezzi, uno in più «per fortuna» | `mod/converse/A025_Cullen.u6s:201-203` |
| per persona | locande: Peyton 8 × (compagni + 1) | `A017_Peyton.u6s:50-51` |
| per cerchio | incantesimi: Xiao 25 × cerchio, Nicodemus e Rudyom 20 ×, Horance 30 × | `src/converse/A036_Xiao.u6s:190-194` |
| rivendita | metà del prezzo da sei armaioli e da Gwenneth, un terzo da Gherick | `A016_Gwenneth.u6s:312`; `src/converse/B053_Gherick.u6s:262` |
| **sconto per i soci** | Budo: con il suo bit 7 (la cintura della gilda) una seconda tabella di prezzi | `src/converse/B016_Budo.u6s:84-92`, `196-212`, `328-331` |
| **contrattazione** | Le'nard: −3 a ogni «no», fino al prezzo −9; Heftimus 20, poi 10; Arturos 100, 75, 50 | `src/converse/A055_Le_nard.u6s:105-125`; `A047_Heftimus.u6s:94-122`; `B039_Arturos.u6s:225-249` |
| formula | Dr Cat compra il libro per le monete che chi lo vende può ancora portare, arrotondate alla decina, fino a 200; sotto 50 rifiuta | `B011_Dr__Cat.u6s:592-620` |
| offerta libera | «How much do you give?»: Heftimus, Penumbra, Zoltan, Kador, Finn, Mandrake | `A047_Heftimus.u6s:15-27` |
| scommessa | Dr Cat, il gioco delle perle: si perde o si vince la posta | `B011_Dr__Cat.u6s:546-563` |
| furto | Arturos «abbraccia» e prende 75 monete; Andreas, dopo la scherma, 25 | `B039_Arturos.u6s:44-53`; `src/converse/B040_Andreas.u6s:205-214` |

### 2.4 Lavorazioni

Cinque artigiani prendono oro **e** un oggetto e ne restituiscono un altro: Aaron sega un tronco in
un'asse per 5 (`A069_Aaron.u6s:73-78`); Glen crema un corpo e dà l'urna per 15
(`mod/converse/B047_Glen.u6s:126-128`); la catena della mongolfiera: Arbeth fila **40** fili di seta di
ragno in un rocchetto di seta per 20 (`mod/converse/B004_Arbeth.u6s:191-199`), Charlotte ne tesse il panno
per 10 (`A095_Charlotte.u6s:120-125`), Marissa cuce l'involucro per 75
(`src/converse/B003_Marissa.u6s:117-126`), Michelle intreccia la navicella per 300, pagata subito e
consegnata dopo (`mod/converse/A068_Michelle.u6s:300-307`, consegna a `353`). È la missione `mongolfiera`
del catalogo (passi `filo`, `stoffa`, `involucro`, `navicella`): spoiler (§11).

### 2.5 Quando si compra

- **Il lavoro del momento** è la variabile 32 (`U6TALK_VAR_WORKTYPE`, `core/converse.h:72`); 144 = 0x90
  «lavora» (`actors/u6_work_types.h:60`). 32 degli 82 dialoghi vendono solo con certi lavori: Anya chiude se
  non lavora («I've just an hour to myself», `A015_Anya.u6s:9-15`), Arty vende solo seduto al tavolo, 146
  (`src/converse/A028_Arty.u6s:45-48`), Dr Cat apre con 144 o 147 (`B011_Dr__Cat.u6s:10-13`). Altri 3
  vendono sempre *tranne* durante un lavoro: Terri non mentre siede (146), Ephemerides non di notte (138),
  Elad non durante la rissa (153; Nomaan ed Enrik la nominano anche loro, ma vendono comunque solo al lavoro). Gli altri vendono a qualunque ora purché siano svegli.
- **A letto non si parla**: «No response» (`core/events.cpp:603-609`). Quindi «al banco» = le fasce
  dell'agenda col lavoro che il dialogo chiede, o in mancanza quelle in cui non dorme (0x91).
- **L'agenda** sta in `mappa/web/dati/personaggi.json` (`[ora, giorno, lavoro, x, y, z]`, scritta da
  `mappa/strumenti/genera_dati.py:624-654` da `SCHEDULE`). Il banco è nella posizione della voce: Anya
  lavora dalle 8 all'1 a 379,406; Max dalle 6 alle 12 e dalle 14 alle 17.
- Al cambio d'ora il PNG **cammina** verso il posto nuovo (lavoro 0x86) e prende il lavoro dell'agenda
  solo all'arrivo (ScummVM: `actors/u6_actor.cpp:423-433`, `896-903`). Nell'originale gli zingari si sono
  spostati 10-15 minuti di gioco dopo il mezzogiorno (P-B1, §8). Sul sito: «dalle 8, appena arriva al
  banco».

### 2.6 Che cosa non c'è

- **Addestratori.** Il motore permette ai dialoghi di aggiungere forza, destrezza, intelligenza, livello
  ed esperienza (`converse_interpret.cpp:1137-1191`), ma nei listati lo fanno solo gli altari delle virtù
  (`src/converse/B093_Honesty.u6s:111-113` e gli altri sette) e Loubet (`src/converse/B059_Loubet.u6s:39`);
  nessuno per oro. La «lezione» di Andreas è un borseggio (§7).
- **Traghetti.** Nessun dialogo prende oro per un passaggio: si comprano gli atti delle navi.
- **Karma e prezzi.** Nessun prezzo dipende dal karma. Il karma (variabile 20, `core/converse.h:63`)
  conta solo dai guaritori: chi non ha l'oro è curato gratis da 40 in su, respinto sotto
  (`A026_Tiberius.u6s:160-181`, `290-304`). Il prototipo lo ritrova: le cure «gratis» compaiono nei
  mondi poveri col karma 75 e spariscono col karma 10.
- **Incantesimi.** I quattro maghi ne vendono 78 diversi (Sblocco magico da due); **nessuno vende Aiuto
  (qualità 7) né Armageddon (112)** — Armageddon lo dà il fuoco fatuo (`revisione.md:271`).

---

## 3. Il prototipo

**Perché eseguire invece di leggere.** La prima stesura seguiva le assegnazioni «più vicine prima
dell'uso» e sbagliava dove il flusso conta (Nomaan, Hendle, Dr Cat, Arturos, Heftimus). L'interprete
segue il flusso vero, quindi trova da sé indici, catene di `IF`, cicli, contrattazioni e sconti.

1. **Lettura.** `u6conv.from_listing` dà i token; `u6conv.assemble` i byte, su cui si leggono le
   tabelle come fa Nuvie (anche quando un indice va oltre la tabella). Ogni token conosce la sua riga.
2. **Esecuzione.** Le regole di `converse_interpret.cpp`: le cornici (`do_frame`, `exec`), `IF` che
   accende o spegne la cornice (`586-589`), `ANSWER` che corre fino alla `KEYWORDS` dopo (`837-844`),
   `JUMP` che azzera le cornici, le parole chiave confrontate per prefisso (`check_keywords`, `1270-1300`),
   le espressioni con i loro tipi (stringhe e interi, `evop_eq` a `1200-1212`). Gli scambi (`NEW`,
   `DELETE`, `GIVE`), le cure, il letto e il cavallo si **registrano** senza cambiare gli inventari, così
   gli stati restano finiti.
3. **I mondi finti.** Una compagnia di due (Avatar e Dupre) con 5000 monete a testa; poi: con ogni
   oggetto addosso (per vendere al PNG, per gli incantesimi che chiedono il libro, per la resurrezione);
   l'Avatar da solo (per riconoscere i prezzi a persona); quattro membri con l'Avatar quasi senza oro (per
   la colletta); nessun oro (le cure gratis); nessun oro e karma 10 (se il dialogo legge il karma); tutti
   i bit del PNG accesi (le vendite «una volta sola», gli sconti); tutti i bit degli altri PNG accesi (le
   vendite dopo un'impresa, come l'ottavo cerchio di Xiao); poco peso portabile (se un prezzo dipende dal
   peso). Ognuno per ogni lavoro che il dialogo nomina, più «un altro lavoro». `NPCNEARBY` dice sempre
   «nessuno vicino» (altrimenti Dr Cat chiude per Taynith).
4. **La visita.** In ampiezza su tutte le risposte: le parole chiave del listato, le cifre da 0 a 10 per i
   menu, alcune somme per le domande libere, i tasti di `ASKC`. Al più sei risposte e due parole chiave
   per percorso; dopo un pagamento raggiunto con una parola chiave non si va avanti (le compere dopo si
   raggiungono dall'inizio). Nessun mondo tocca i limiti di stati o passi.
5. **Riduzione.** Gli scambi di un tratto fra due risposte diventano una transazione (oro uscito ed
   entrato, merce data e presa, servizi), classificata in vende, compra, atto (dalla scorta), lavorazione,
   servizio, consulto, offerta, paga, gratis. Le transazioni con la stessa merce (o, senza merce, lo stesso
   punto di pagamento) diventano una voce; il prezzo si ricava dalle osservazioni: fisso, al pezzo o a
   lotti (frazioni), per persona (solo contro due), contrattato (prezzi più bassi dopo più «no»), con un
   bit acceso.
6. **Contorno.** Nomi da `mappa/web/dati/nomi_oggetti.json` (= `traduzione/oggetti.po`), incantesimi dal
   `ORDINE_LIBRO` di `mappa/web/assets/incantesimi.js:25-34` (qualità = (cerchio − 1) × 16 + posto) con i
   nomi di `incantesimi.json`; voce del menu dal testo stampato prima della scelta («1) Ham»); città da
   `album.json`, se no il luogo più vicino di `luoghi.json`; ore al banco dalle fasce dell'agenda coi
   lavori in cui ha venduto.

**Limiti noti.** Le voci di menu escono in inglese (vanno prese dal `.po`); dove paga chi porta
l'oggetto il prototipo dice «avatar», perché nel mondo finto tutti hanno tutto; un secondo pagamento dopo
il primo nella stessa conversazione non si vede (le carte di Arturos); il peso è finto (`CANCARRY`
grande, `WEIGHT` piccolo); le agende col giorno restano grezze.

---

## 4. Quanto ne esce, e che cosa va scritto a mano

`python3 misura.py` (Iolo escluso):

| | Voci | |
|---|---|---|
| giuste senza toccarle | **412** (88 %) | vende 290, compra 80, servizio 28, atto 9, lavorazione 5 |
| prezzo giusto, manca la riga che dice che cosa si paga | 26 | consulti e offerte (Penumbra, Zoltan, Karina, Kador, Taynith, Blaine, Heftimus, Arturos, Andreas, Wanda, Finn, Mandrake, Michelle, Elad) |
| servizi gratuiti, da scrivere come nota della voce a pagamento | 16 | cure gratis col karma ≥ 40, resurrezione gratis (§7) |
| da correggere | 13 | Cullen (3, l'omaggio), Budo (8, lo sconto dei soci), Dr Cat (2, la scommessa) |
| **totale** | **467** | 82 personaggi: **65 interi**, 14 con sole righe di descrizione, 3 da correggere |

Rileggendo le 412 «giuste» contro i listati (§5) ne escono **sbagliate in silenzio una decina**: il libro
di Dr Cat a 200 fisso (è una formula); chi paga nelle lavorazioni di Aaron, Charlotte e Marissa (è chi
porta l'oggetto, non l'Avatar); le voci di menu di Max (l'armatura di cuoio col nome del menu «Plate
Mail»). **Mancano** le carte di Arturos (5 l'una, dopo la lettura da 2) e l'appaiamento della navicella di
Michelle (pagata a `300`, consegnata a `353`). Poi il contorno: **8 città** (Ephemerides, Nicodemus, Linda
e Xiao finiscono al luogo più vicino, sbagliato; Glen, Stephanie, Faren e Zeke all'Abbazia, da scrivere in
italiano) e **7 orari col giorno** (Zoltan, Karina, Kador, Taynith, Blaine, Mandrake, Thindle).

**Stima della revisione: S**, una sessione: ~55 voci da scrivere o correggere su 17 personaggi, quasi
tutte righe di descrizione, più città e orari. Era S-M nella prima stesura, con una trentina di voci
sbagliate in otto personaggi; l'interprete ne ha corrette da solo la gran parte (Nomaan, Hendle,
Heftimus, la mappa di Arturos).

---

## 5. Esempi controllati a mano sul listato

| # | PNG | Che cosa dice il listato | Il prototipo |
|---|---|---|---|
| 1 | **Anya**, Britain | idromele 4, birra 3, vino 6 (`A015_Anya.u6s:199`, `226-227`, `432-437`); torta 8 (`277`, `295-296`); razioni 4 l'una (`411-412`); al banco 8-1 col controllo del lavoro (`9-15`) | giusto in tutto, ore comprese |
| 2 | **Gwenneth**, Britain | arco 30, balestra 40, fionda 10, arco magico 300 (`A016_Gwenneth.u6s:430-431`, `464-469`); li ricompra a metà (`312`, `333-334`); balestra tripla 400, pagata dall'Avatar (`d3:0 d3:0 NPC`), una volta sola (bit 2, `133-139`, `176-186`) | giusto; la balestra tripla esce «finché un bit del PNG è spento», cioè una volta |
| 3 | **Xiao**, isola di Moonglow | incantesimi a 25 × cerchio (`A036_Xiao.u6s:190-194`, `233-234`); 35 in `L025` (`432-433`): 27 dal primo al settimo cerchio e **8 dell'ottavo**, a 200, solo dopo il bit 3 del fuoco fatuo, PNG 201 (`242-244`); reagenti da 3 a 6; libro 60 | giusto, ottavo cerchio compreso, con la sua condizione |
| 4 | **Nomaan**, Jhelom | menu di 9 voci (`A044_Nomaan.u6s:497-502`); al pezzo solo le prime 7 (variabile 8 = 7, `12-13`); frecce 4 e dardi 3 la dozzina dal menu a parte (`412-453`); ricompra a metà solo le prime 7 (`203-213`) | **giusto** (la prima stesura vendeva e ricomprava tutte e nove) |
| 5 | **Hendle**, Paws | menu a parole nel testo (`B008_Hendle.u6s:113`), oggetti da sei `IF` (`125-148`: 133, 133, 129, 209, 209, 210), prezzi `3 4 3 6 8 9` (`173-174`) | giusto, anche i nomi del menu (Ham 3, Bacon 4, …): il «bacon» è un prosciutto |
| 6 | **Le'nard**, Yew | calzoni 30, tunica 25, abito 45 (`A055_Le_nard.u6s:219-222`); a ogni «no» −3 (`124`), finché si arriva a −9 (`115-117`) | **trovato da solo**: 30, 27, 24, 21 «contrattazione» |
| 7 | **Budo**, gilda dei ladri | prezzi 5, 5, 7, 15, 10, 5, 20, 40 (`B016_Budo.u6s:328-329`); chi porta la cintura della gilda (oggetto 25) diventa socio, bit 7 (`84-92`), e la tabella dei prezzi è sostituita da 3, 3, 5, 9, 6, 3, 12, 24 (`196-212`, `330-331`) | prezzi giusti e il secondo prezzo «col bit acceso»; il perché va scritto a mano |
| 8 | **Tiberius** (e gli altri cinque guaritori) | se chi porta il corpo ha 400 monete si salta alla resurrezione **senza `DELETE`** (`A026_Tiberius.u6s:321-325`, `386-394`); se no colletta da 400 (`331-385`) | giusto: «resurrezione gratis» nei mondi ricchi, «400 con colletta» in quello povero; è il difetto del §7 |
| 9 | **Dr Cat**, Paws | il libro dei giochi da tavolo (151, qualità 70) per `10 × ((portata + peso del libro) / peso di 10 monete)`, al massimo 200, rifiuta sotto 50 (`B011_Dr__Cat.u6s:592-620`) | **sbagliato**: 200 fisso, perché nel mondo finto si porta molto |
| 10 | **Heftimus**, Jhelom | all'inizio chiede un'offerta libera, e senza offerta non parla (`A047_Heftimus.u6s:6-27`, `132-134`); la notizia della mappa 20, o 10 se si dice no o non si hanno 20 (`63`, `94-122`) | giusto: offerta, 20, 10 (manca solo la riga che dice «la notizia della mappa») |
| 11 | **Arturos**, Trinsic | abbraccio −75 (`B039_Arturos.u6s:44-53`); lettura delle carte 2 (`96-101`) e 5 per ogni carta in più, o tutto quel che si ha (`179-201`); la mappa 100, 75, 50 (`225-249`), oro preso prima del controllo del peso (`256-263`) | abbraccio, lettura e mappa contrattata giusti; **le carte da 5 mancano** |
| 12 | **Cullen** (mod), Britain | pane 3, torta 5, panini 1 al pezzo; oltre undici pezzi uno in omaggio (`mod/converse/A025_Cullen.u6s:139-203`) | prezzi giusti; l'omaggio esce come «a volte più merce», da scrivere |

---

## 6. Il quadro delle botteghe

Prezzi in monete dal prototipo, riletti. «Banco» = ore dell'agenda col lavoro in cui vende.

| Insegna | Chi, dove, quando | Che cosa |
|---|---|---|
| Armi e armature | Max (Britain, 6-12 e 14-17), Nomaan (Jhelom, 6-18), Utomo (Yew, 7-19), James (Minoc, 7-18), Brandon (Trinsic, 8-12 e 14-18), Enrik (Buccaneer's Den, 9-19), Gherick (Serpent's Hold, 7-18) | da 7 (elmo di cuoio, Utomo) a 350 (armatura magica, Brandon; elmo magico 200); ricomprano a metà, Gherick a un terzo |
| Archi | Gwenneth (Britain, 9-19), Lynn (Britain, 6-14 e 16-20) | archi 10-300, balestra tripla 400 una volta; frecce 4 e dardi 3 la dozzina |
| Taverne | Anya (Britain), Rob (Moonglow), Arvin (Jhelom), Andrea (Yew), Lawrence (Trinsic), Dunbar (New Magincia), Dr Cat (Paws), Shawn (gilda dei ladri), Amanda (Serpent's Hold) | birra 2-7, idromele 2-5, vino 4-6, razioni 3-4 l'una, un cibo della casa (torta, formaggio, panini, costolette, uva, pesce, latte, prosciutto) |
| Vinai | Stivius (Skara Brae), Faren (Abbazia dell'Empatia) | sei vini: 10, 20, 30, 40, e due della casa a 100 (sempre l'oggetto 115) |
| Magia | Xiao (35 incantesimi, 25 × cerchio; l'ottavo dopo i fuochi fatui), Nicodemus (16, 20 ×), Horance (19, 30 ×), Rudyom (9, 20 ×, compresa Resurrezione a 160) | reagenti 1-6; libro 45-60; un bastone 100 (Nicodemus). Nessuno vende Aiuto né Armageddon |
| Provviste | Efram (Britain), Budo (gilda dei ladri) | torce, olio, gemme, zaini, borse, pale, polvere; Budo anche grimaldelli, e ai soci della gilda tutto a circa il 60 % |
| Strumenti e oggetti | Ephemerides (sestante 30, telescopio 40, sfera di cristallo 50), Dale (Minoc: calice 5, vasetto 5, specchio 85) | |
| Cibo | Cullen (pane), Hendle (carne), Ubermon (latte, formaggio), Grison (farina), Linda (grano), Zeke (miele), Mortude (corda 5) | 1-10; Cullen compra farina, Grison grano, Zeke vasetti vuoti |
| Lana, filo, stoffe, vestiti | Aurendir e Dorin (lana 5), Arbeth (filo 3; compra lana 10), Thindle (stoffa 15; compra filo 6), Fyodor (stoffa 20, filo 5; compra lana 8), Charlotte (stoffa 25; compra lana 10, solo dall'Avatar), Le'nard (vestiti 25-45, contrattabili fino a −9; compra filo 8), Marissa (vestiti 15-30; compra stoffa 20) | §7 |
| Legno, ferri | Ben (tronco di tasso 5), Aaron (asse 5 da un tronco), Rufus e Harold (ferri di cavallo 2) | |
| Cavalli | Wilbur (Britain, 75), Immanuelle (Trinsic, 60) | uno a testa |
| Navi | Arty (Britain, 300 e 40), Peer (Jhelom, 200 e 30), Trebor (Minoc, 250 e 20), Fentrissa (Buccaneer's Den, 350 e 25) | due navi e due scialuppe a testa, dalla scorta; colletta |
| Mongolfiera | Michelle (Minoc: cesto 10, alveare 15, navicella 300) e la catena del §2.4 | |
| Guaritori | Tiberius (Britain), Dargoth (Lycaeum), Tara (Minoc), Tobatha (Trinsic), Dezana (Skara Brae): cura 30, antidoto 10, resurrezione 400; Stephanie (Abbazia: 25, 5, 350); Sasha (Cove: 40, 15, niente resurrezione) | gratis ai poveri col karma ≥ 40; la resurrezione gratis a chi ha l'oro (§7) |
| Locande | Peyton (Britain) 8, Martin (Jhelom) 5, Doris (Minoc) 5, Gideon (Skara Brae) 4, Timothy (Paws) 5, Petroph (Buccaneer's Den) 6 | a persona; paga l'Avatar, colletta solo da Peyton e Doris |
| Becchino | Glen | cremazione 15 |
| Compra pepite | Terri (Britain) | 10 a pepita (il testo dice 100, `bug_originali.md:91`) |
| Indovini, informatori | Penumbra (aura 5, offerta), Zoltan (2, 10, offerta), Karina 1, Taynith (2, 6), Blaine (1, 5), Heftimus (20 o 10), Andreas (la tavoletta d'argento, 7), Arturos (carte 2 + 5 l'una, mappa 100/75/50) | |
| Compagnia a pagamento | Wanda 15, Andreas 10 (il carro) | spoiler 2 |
| Offerte | Mandrake (bardo), Finn (mendicante), Kador (il cane), Zoltan, Penumbra, Heftimus | somma libera |
| Il PNG paga | Elad (5 per il mantra, una volta), Dr Cat (vincite, il libro), Terri, i rivenditori | |

---

## 7. Stranezze di prezzo e difetti

### 7.1 I giri di denaro

Prezzo minimo di vendita contro prezzo massimo d'acquisto per lo stesso oggetto, al pezzo (dal
prototipo):

| Giro | Si compra | Si rivende | Guadagno a pezzo |
|---|---|---|---|
| lana (190) | Aurendir 5, New Magincia (`src/converse/A098_Aurendir.u6s:152-153`); Dorin 5, Paws (`src/converse/B006_Dorin.u6s:137-138`) | Charlotte 10, New Magincia (`A095_Charlotte.u6s:196-197`); Arbeth 10, Paws (`mod/converse/B004_Arbeth.u6s:347-348`); Fyodor 8 | 5 nella stessa città |
| filo (225) | Arbeth 3, Paws (`B004_Arbeth.u6s:246-247`) | Thindle 6, Paws; Le'nard 8, Yew (`A055_Le_nard.u6s:200-201`) | 3 nella stessa città, 5 a Yew |
| stoffa (185) | Thindle 15, Paws (`src/converse/B001_Thindle.u6s:148-149`) | Marissa 20, Paws (`B003_Marissa.u6s:285-286`) | 5 nella stessa città |
| grano (166) | Linda 2 (`src/converse/B088_Linda.u6s:103-104`) | Grison 3, Paws (`src/converse/B005_Grison.u6s:226-227`) | 1 |
| farina (167) | Grison 4, Paws (`B005_Grison.u6s:132-133`) | Cullen 5, Britain (`mod/converse/A025_Cullen.u6s:319-320`) | 1 |
| vasetto (183) | Dale 5, Minoc (`src/converse/A070_Dale.u6s:203-204`) | Zeke 7 (`src/converse/B051_Zeke.u6s:228-229`) | 2 |

Le scorte sono infinite: giri senza limite, se non il tempo e il peso. Per il sito sono spoiler di
livello 2; se toccarli è D-B4.

### 7.2 Difetti (da riportare in `traduzione/bug_originali.md`, che questa ricerca non tocca)

1. **Resurrezione gratis a chi ha l'oro (nuovo).** I sei guaritori, se il membro che porta il corpo ha
   almeno 400 monete (350 da Stephanie), saltano alla resurrezione senza togliere niente; solo chi non le
   ha paga, con la colletta di tutta la compagnia. Tiberius `A026_Tiberius.u6s:321-325` → `386-394`;
   Dargoth `src/converse/A037_Dargoth.u6s:291` → `364`; Tara `src/converse/A065_Tara.u6s:325` → `396`;
   Tobatha `mod/converse/A081_Tobatha.u6s:339` → `412` (e `src/converse/A081_Tobatha.u6s:335` → `408`);
   Dezana `src/converse/A087_Dezana.u6s:368` → `439`; Stephanie `src/converse/B049_Stephanie.u6s:337` →
   `408`. È nel codice di tutti e due i motori (nessuna istruzione che li distingua sul percorso);
   provarlo nel gioco è facoltativo (P-B5;). Sulla colletta corretta in F5.7 (`bug_originali.md:139`) il
   codice dei guaritori era il modello, ma il ramo «ha l'oro» non era stato guardato.
2. **Charlotte compra la lana solo dall'Avatar.** Il ciclo `L004` (`A095_Charlotte.u6s:132-152`) controlla
   il membro 0 e non torna mai indietro: se la lana la porta un compagno, «I see no wool!». Chiude il «da
   confermare» di `revisione.md:260` e `bug_originali.md:143`;.
3. **Elad paga anche il mantra sbagliato** (forse voluto): qualunque risposta diversa da «bye» dà 5
   monete; solo «ahm» accende il bit 6, le altre tolgono 5 di karma (`B013_Elad.u6s:156-167`). Il passo
   `mantra_elad/risposta` del catalogo usa il bit 7, che si accende in tutti e due i casi: giusto così.
4. **Il libro di Dr Cat dipende dal peso**, e in ScummVM il peso è ricostruito (`CANCARRY` e `WEIGHT`, con
   un FIXME: `converse_interpret.cpp:969-983`): il solo prezzo che può cambiare fra i motori (P-B3).
5. **Il traguardo `kal_lor`** dice «Aiuto, l'unico incantesimo che nessun mago vende»
   (`mappa/web/dati/traguardi_nuovi.json:2655-2657`): neanche Armageddon si vende. Va corretto in «uno dei
   due» (o tolto «l'unico»). *Nota dell'8/10/2026: corretto nella F6.0 in «uno dei due incantesimi che nessun mago vende», in `mappa/web/dati/traguardi_nuovi.json:2657` e in `mappa/studio/traguardi_verificati.md:209`.*

Già noti e confermati: Arbeth offre 6 e paga 10 (testo italiano allineato); Arturos si tiene soldi e
mappa (voluto); Terri promette 100 e paga 10.

---

## 8. ScummVM

| Aspetto | ScummVM | Fonte | Certezza |
|---|---|---|---|
| Merci e prezzi | gli stessi file | `tools/README.md`, «Cataloghi» | **certo** |
| Aritmetica dei prezzi | intera (`DIV`, `converse_interpret.cpp:947-956`) | | certo |
| Parole chiave | la chiave intera | `mappa/manuale/motori.json`, voce `parole` | certo |
| Il bancone di Dr Cat | Taynith a Paws (405,587) ogni notte dalle 20 alle 12, a 5 caselle dal bancone (403,582; 404,582): **chiuso ogni notte** (23-1) e alle 11 | `actors/actor.cpp:125-130`, soglia 5 (`actors/actor.h:329`) | ScummVM dal codice, da vedere nel gioco |
| Peso e prezzo del libro di Dr Cat | ricostruito, con un FIXME (`converse_interpret.cpp:969-983`) | `B011_Dr__Cat.u6s:600` | **da provare (P-B3)**. *Fatta il 9/10/2026 (F6.6): la formula è confermata, e senza monete addosso i prezzi coincidono (200 col solo libro, 140 con 43 libri in più); con molte monete addosso l'originale paga 10 monete in più (150 e 110 contro 140 e 100 di ScummVM, con 4295 e 4335 monete), perché conta il peso dell'oro a decimi di pietra interi, per difetto. L'interprete dei listati dà i numeri di ScummVM (`f6/prove/f66/generatore/pb3/LEGGIMI.txt`)* |
| `GIVE` senza l'oggetto | lo crea dal nulla (`converse_interpret.cpp:703-720`) | | irrilevante: atti e mappa sono controllati con `HASOBJ` prima |
| PNG addormentato | «No response» (`core/events.cpp:603-609`) | | ScummVM certo |
| Registro degli acquisti (per «avete comprato qui», libro mastro, traguardi) | evento `scambio` (`converse_interpret.cpp:48-60`, `687-720`) aggregato in `acquisti` e `vendite` (`mappa/aggregati.py:435-470`) | `mappa/studio/TELEMETRIA.md:122` | certo |

**Prove che restano** (nessuna serve per cominciare):

- **P-B3 (ScummVM, S)**: con lo stesso carico, quanto paga Dr Cat il libro. *Fatta il 9/10/2026, nella F6.6, con quattro carichi: lo stesso prezzo senza monete addosso, 10 monete in più nell'originale con molte monete addosso (la tabella qui sopra; esiti in `f6/prove/f66/generatore/pb3/LEGGIMI.txt`). È l'unico prezzo che cambia fra i motori, e conta solo per chi arriva carico quasi al limite: il listino lo dice nella voce del libro e in «Le prove» (`PROGETTO_F6.md` §4.10).*
- **P-B4 (facoltativa, S)**: un giro della lana; solo se si sceglie D-B4 (b).
- **P-B5 (facoltativa, S-M)**: la resurrezione gratis nel gioco (serve un compagno morto: il salvataggio
  va preparato con un corpo nella borsa del portatore e 400 monete); il listato basta per decidere D-B8.. Con Shamino morto davvero nel gioco e il corpo nella borsa di Dupre, la resurrezione è **gratis anche nell'originale**: con 400 monete al portatore, sciolte o nella borsa, e anche con le 400 solo dentro il cadavere, Tiberius resuscita e l'oro resta tutto. Il `RESURRECT` dell'originale non tocca l'oro, come quello di Nuvie. Con meno di 400 al portatore la colletta toglie alla compagnia 400 monete esatte (se in tutto non le ha, non cambia niente), ma se nel corpo c'è oro prende anche quello (§3.5 di quel file). La D-B8 è diventata la D32 di `PROGETTO_F6.md`; chi paghi, il portatore o il morto, lo chiede la D53.
- **P-B6 (ScummVM, S)**: il bancone di Dr Cat chiuso alle 23 per Taynith; serve solo a scrivere la
  differenza in `motori.json`.

---

## 9. Il formato dei dati

**Proposta: `mappa/web/dati/botteghe.json`, scritto da `mappa/strumenti/genera_botteghe.py`** con
l'interprete (D-B9) **più `mappa/strumenti/botteghe_correzioni.json`**, scritto a mano. Il generatore
applica le correzioni e, come `genera_bestiario.py`, ha `--controlla`: rifà il file in memoria e lo
confronta; in più segnala le correzioni che puntano a righe di listato cambiate (si salva l'impronta della
riga), così una build che tocca un dialogo non lascia il listino indietro senza dirlo.

Un estratto vero, fatto da `formato.py` (`esempio_botteghe.json`), con i campi a mano aggiunti in fondo:

```json
{
  "versione": 1,
  "insegne": {"taverna": {"nome": "Taverna", "obj": 117}, "sarto": {"nome": "Sartoria", "obj": 124}, "guaritore": {"nome": "Guaritore", "obj": 74}},
  "botteghe": [
    {"png": 15, "nome": "Anya", "citta": "Britain", "insegna": "taverna", "dialogo": "A015_Anya", "mod": false,
     "regola": "lavora", "lavori_vietati": [],
     "banco": [{"da": 8, "a": 1, "lavoro": [144], "x": 379, "y": 406, "z": 0}],
     "voci": [
       {"tipo": "vende", "obj": 117, "nome": "birra", "menu": "Birra", "prezzo": 3, "paga": "membro", "fonte": "A015_Anya.u6s:226,227"},
       {"tipo": "vende", "obj": 129, "nome": "porzione di carne", "prezzo": 4, "al_pezzo": true, "paga": "membro", "fonte": "A015_Anya.u6s:411,412"}]},
    {"png": 55, "nome": "Le'nard", "citta": "Yew", "insegna": "sarto", "regola": "sveglio",
     "banco": [{"da": 6, "a": 19, "lavoro": [154], "x": 260, "y": 154, "z": 0}],
     "voci": [
       {"tipo": "vende", "obj": 137, "nome": "calzoni", "prezzi": [30, 27, 24, 21], "contrattazione": true, "paga": "membro", "fonte": "A055_Le_nard.u6s:109,110"},
       {"tipo": "compra", "porta": [{"obj": 225, "qual": 0, "qta": 1}], "nome_porta": "rocchetto di filo", "prezzo": 8, "fonte": "A055_Le_nard.u6s:200,201"}]},
    {"png": 26, "nome": "Tiberius", "citta": "Britain", "insegna": "guaritore", "regola": "lavora",
     "banco": [{"da": 9, "a": 18, "lavoro": [144], "x": 362, "y": 364, "z": 0}],
     "voci": [
       {"tipo": "servizio", "servizio": "cura", "prezzo": 30, "paga": "membro", "gratis_se": "povero e karma ≥ 40", "fonte": "A026_Tiberius.u6s:158"},
       {"tipo": "servizio", "servizio": "resurrezione", "prezzo": 400, "colletta": true, "nota": "gratis se chi porta il corpo ha 400 monete", "spoiler": 2, "mano": true, "fonte": "A026_Tiberius.u6s:321,394"}]}
  ],
  "giri": [
    {"id": "lana_new_magincia", "obj": 190, "compra": {"png": 98, "prezzo": 5}, "vende": {"png": 95, "prezzo": 10},
     "spoiler": 2, "fonti": ["A098_Aurendir.u6s:152", "A095_Charlotte.u6s:197"]}
  ]
}
```

Campi di una voce: `tipo` (vende, compra, atto, lavorazione, servizio, consulto, offerta, paga, gioco);
`obj` e `qual`; `nome` (da `nomi_oggetti.json`); `menu` (la voce del dialogo tradotta da `dialoghi.po`,
contesto `|tabella`, o dal testo del menu); `prezzo`, oppure `prezzi` (contrattazione) o `formula` in
parole (Dr Cat); `per` (lotti: 12), `al_pezzo`, `per_persona`, `colletta`; `porta` (ciò che si consegna:
`[{obj, qual, qta}]`); `prezzo_soci` (Budo) con la `missione` che lo sblocca (`gilda_ladri/membro`);
`una_volta`; `condizione` (in parole, con `missione` se c'è un passo del catalogo: l'ottavo cerchio di
Xiao dopo `fuochi_fatui`); `gratis_se`; `paga` (avatar, membro, portatore); `spoiler` (0-2, quello della
bottega se manca); `fonte` (`listato:riga`); `mano` (`true` se viene dalle correzioni). Nella bottega:
`regola` (`lavora`: solo coi lavori di `banco`; `sveglio`: quando non dorme; `non_durante`: tranne i
`lavori_vietati`), `banco` (fasce con posizione e, per le agende col giorno, `giorno`).

Il file contiene nomi tradotti e voci di menu presi da `dialoghi.po` e `oggetti.po`: testo Origin
tradotto, come `personaggi.json` e `catalogo.json`. Resta nel sito privato, mai in un repository pubblico.

Alternative: un JSON scritto una volta e ritoccato a mano come `catalogo.json` (`mappa/LEGGIMI.md:136-138`)
non si accorge di una mod che cambia un prezzo (e la F6 ne cambierà: Heftimus con l'obolo,
`PROGETTO_F6.md:385`); un file solo automatico avrebbe una decina di voci sbagliate e 42 senza
descrizione.

---

## 10. Dove si mostra

**Raccomandato: un libro nel Manuale, uno strato della Mappa, una sezione nella scheda del personaggio.**
Direzione estetica: quella del sito, «Britannia con gli occhi di Ultima VI» (`mappa/studio/estetica.md`),
con i pezzi già fatti di `mappa/studio/COMPONENTI.md`.

- **Manuale, sesto libro «Botteghe».** Il Manuale ha cinque documenti visti di dorso, compreso il
  Bestiario generato dai dati (`mappa/web/assets/manuale.js:12`; ancore a `249-259`). Il libro nuovo:
  filtri per insegna e per città; ricerca per oggetto («dove compro le frecce?», il prezzo più basso in
  cima); per ogni bottega un cartiglio (`COMPONENTI.md:375-410`) con l'insegna, le ore al banco, il
  listino come la tabella della scheda del personaggio (`tabella-scheda`, `COMPONENTI.md:474-486`: voce
  in Pergamena, prezzo a destra; «compra a» in una colonna sua), le note. Ancora `manuale.php#n<png>`.
  Niente decima voce nella navigazione, che ne ha nove in tre gruppi (`mappa/web/inc/comune.php:19-31`).
- **Mappa, strato «Botteghe»** nel rotolo «Mostra» (`mappa/web/assets/app.js:760-785`), spento di serie
  come armi e tesori (`ACCESI_DI_SERIE`, `app.js:35-37`). Segnaposti `divIcon` come i luoghi (`app.js:447`)
  con l'insegna, nella posizione del banco **all'ora della carta** con la logica di `oraAttivita`
  (`app.js:387-393`) e la regola della bottega. Aperta: insegna piena; chiusa: insegna sotto il retino,
  nel posto del banco, e nel popup «chiusa, apre alle 8». Il popup (rotolo) dà le ore, le prime voci del
  listino e «listino completo» verso il Manuale. Le insegne sono tessere di oggetti: vanno nel foglio
  ridotto `icone.png` (`COMPONENTI.md:270-280`, `mappa/strumenti/estrai_grafica.py`). Al più una
  quindicina di segni per città: nessun problema di peso. Se si corregge ScummVM per il giorno della
  settimana (D-B6), `oraAttivita` deve guardare anche il giorno.
- **Personaggi**: nella scheda, sotto l'agenda (`COMPONENTI.md:741`), una sezione «Bottega» col listino
  corto e il collegamento al libro.
- **Statistiche**: il libro mastro dei mercanti esiste già (`mappa/web/assets/statistiche.js:1638-1680`);
  i nomi dei PNG portano al libro delle Botteghe; nel libro, in ScummVM, «avete speso qui N monete» viene
  dagli stessi aggregati. *Fatto: «avete speso qui» nella F6.6; i nomi nella F6.8 (14/10/2026): nel libro mastro il nome di chi ha una bottega in `dati/botteghe.json` porta a `manuale.php#nN`, se il livello di spoiler mostra quella bottega (`U6.Botteghe.vista`; Wanda solo con «Tutto»), e la nota sotto la tabella lo dice (`mappa/web/assets/statistiche.js:1649-1662`, `1696`, `1703`).*

Il listino vale anche nell'originale; solo «avete comprato qui» manca nell'originale.

---

## 11. Spoiler

Il livello unico del sito (D19, `COMPONENTI.md:525-573`), con un campo `spoiler` per bottega e per voce;
le voci legate a una missione del catalogo si scoprono col passo, come nel Diario.

| Livello | Che cosa si vede |
|---|---|
| 0 Nessuno | solo le botteghe dei PNG già incontrati (bit 0, la regola della pagina Personaggi); delle altre l'insegna e la città, «???» al posto del nome, niente listino; nessuna voce di livello 1 o 2 |
| 1 Prudente (di serie) | tutte le botteghe ordinarie col listino; le voci di livello 1 col solo nome, senza prezzo né dettaglio, finché il passo del catalogo non è compiuto; quelle di livello 2 nascoste e contate |
| 2 Tutto | tutto, giri e difetti compresi |

Livello 1, con la missione che le scopre: la catena della mongolfiera (`mongolfiera`); il pezzo di mappa
di Arturos e la notizia di Heftimus (`mappa_strappata`); la cremazione di Glen (`becchini`); il libro di
Dr Cat (`libro_snilwit`); lo sconto dei soci di Budo (`gilda_ladri/membro`); l'ottavo cerchio di Xiao
(`fuochi_fatui`); il mantra di Elad (`mantra_elad`); la contrattazione di Le'nard (senza missione: si
vede «contrattabile», il minimo solo con 2). Livello 2: i giri, l'abbraccio di Arturos, la «lezione» di
Andreas, il carro di Wanda e di Andreas, la resurrezione gratis, i difetti.

---

## 12. Traguardi possibili

Esprimibili con le condizioni che il cronista valuta già: `conteggio` con `k1` sul PNG
(`mappa/aggregati.py:1555-1580`; le metriche `acquisti` e `vendite` nascono a `aggregati.py:459`, `466`),
`tutte`, `flag`, `quantita`. **Nessuna riga nuova nel cronista**; solo il JSON e i conteggi `MOTORI` e
`GRUPPI` di `mappa/strumenti/controlla_traguardi.py:41`, `44`.

| id | Titolo | Condizione | Motore | Spoiler |
|---|---|---|---|---|
| `ogni_armaiolo` | Cliente di ogni armaiolo | `tutte` di `conteggio` `acquisti` con `k1` 18, 44, 57, 71, 79, 120, 152 | SVM | 0 |
| `ogni_taverna` | Un boccale in ogni taverna | `tutte` di `acquisti` con `k1` 15, 38, 51, 56, 77, 96, 110, 118, 154 | SVM | 0 |
| `quattro_maestri` | Allievo di quattro maestri | `tutte` di `acquisti` con `k1` 36, 58, 88, 128 | SVM | 0 |
| `ogni_locanda` | Un letto in ogni città | `tutte` di `conteggio` `oro_speso` con `k1` 17, 52, 74, 83, 109, 119 | SVM | 0 |
| `mecenate` | Mecenate | `conteggio` `oro_speso` con `k1` [180, 163, 135] e `min` 100 (Mandrake, Finn, Kador) | SVM | 0 |
| `mercante_di_lana` | Mercante di lana (segreto) | `conteggio` `vendite` con `k1` [95, 103, 20] e `min` 10 | SVM | 2 |
| `socio_della_gilda` | Lo sconto dei soci | `flag` 115 bit 7 (Budo) | SVM | 1 |
| `mercato_di_britain` | Il mercato di Britain | `tutte` di `flag` bit 0 dei bottegai di Britain (esclusi quelli che non lo accendono mai, come Finn, `revisione.md:283`: da verificare listato per listato, come per `gente_dell_abbazia`, `traguardi_nuovi.json:3492-3494`) | SVM | 0 |
| `flotta_di_britannia` | La flotta di Britannia (facoltativo) | `quantita` obj 149 `min` 4 (accanto a `una_flotta`, `traguardi_nuovi.json:4424`) | DOS1+SVM | 0 |

Per l'originale
restano i bit e gli oggetti posseduti. Esistono già `il_cliente_migliore` (5000 monete,
`traguardi_nuovi.json:4443`) e `una_flotta`. `socio_della_gilda` ripete il passo `gilda_ladri/membro` del
catalogo: va bene come traguardo solo se D3 di `PROGETTO_F6.md` non lo vieta; altrimenti si toglie.

---

## 13. Costi e ordine

| Pezzo | Impegno |
|---|---|
| L'interprete nel progetto (`tools/u6interp.py`, dal prototipo: ~600 righe), con una prova su Anya e Nomaan | S-M |
| `genera_botteghe.py`: mondi, riduzione, nomi dal `.po`, insegne, orari, `--controlla`, file di correzioni con l'impronta delle righe | M |
| Revisione a mano: ~55 voci su 17 PNG, 8 città, 7 orari col giorno, le descrizioni | S |
| Libro «Botteghe» nel Manuale (filtri, ricerca, ancore, spoiler, stampa) | M |
| Strato «Botteghe» della Mappa (insegne, aperta o chiusa all'ora della carta, popup) | S-M |
| Sezione nella scheda dei Personaggi e collegamenti col libro mastro | S |
| Traguardi (§12) | S |
| Prove P-B3 (S), P-B5 e P-B6 facoltative | S |
| Correzioni nella mod, se le si vuole: resurrezione (6 listati, D-B8) e Charlotte (D-B5) | S, insieme agli altri dialoghi della F6 |
| ScummVM col giorno della settimana nelle agende, più la Mappa (D-B6) | S-M |

Totale **M-L**. Ordine: interprete e generatore, revisione, libro nel Manuale, strato della Mappa, scheda
e mastro, traguardi. Le correzioni dei dialoghi (D-B5, D-B8) vanno prima della revisione finale del
listino, o la si rifà con `--controlla`. La correzione delle agende (D-B6) è indipendente.

---

## 14. Le decisioni che servono

Per ognuna la prima opzione è quella che consiglio.

**D-B1. Dove si mostra.**
- (a) Libro «Botteghe» nel Manuale, strato della Mappa, sezione nella scheda dei Personaggi.
  **Consigliata**: niente decima voce nella navigazione, e ogni pezzo sta dove lo si cerca.
- (b) Una pagina nuova «Botteghe» nella navigazione (decima voce, da sistemare anche sul telefono).
- (c) Solo lo strato della Mappa, col listino nel popup.

**D-B2. Come si tiene il listino.**
- (a) Generatore che esegue i listati, più correzioni a mano con la fonte, rigenerabile e con
  `--controlla`. **Consigliata**.
- (b) Estrazione una volta sola e JSON ritoccato a mano, come il catalogo.
- (c) Solo automatico, con le voci incerte segnate «da verificare».

**D-B3. Spoiler.**
- (a) Per bottega e per voce sul livello unico; con «Nessuno» solo le botteghe dei PNG incontrati; le voci
  legate a una missione si scoprono col passo. **Consigliata**.
- (b) Tutto visibile, salvo giri e difetti con «Tutto».
- (c) Tutto visibile sempre.

**D-B4. I giri di denaro (§7.1).**
- (a) Il gioco resta com'è; il sito li mostra solo con «Tutto». **Consigliata**: è l'economia di U6 così
  com'è, e chiuderli toccherebbe sette dialoghi per un effetto che pochi cercano.
- (b) Chiuderli nella mod alzando i prezzi di vendita (lana 10, filo 8, stoffa 20, grano 3, farina 5,
  vasetto 7): sette listati, una build, un collaudo.
- (c) Non mostrarli nemmeno con «Tutto».

**D-B5. Charlotte che compra la lana solo dall'Avatar.**
- (a) Correggerla nella mod insieme agli altri dialoghi della F6 (il ciclo che torna indietro, come per
  gli altri membri). **Consigliata**: è un difetto vero, piccolo.
- (b) Lasciarla e scriverla nel libro (livello 2) e in `bug_originali.md`.

**D-B6. Le agende col giorno della settimana** (zingari, Mandrake, Thindle). P-B1 è fatta: l'originale segue
il giorno, ScummVM no.
- (a) Correggere ScummVM perché faccia come l'originale (come per i portali, D21): la scelta per giorno c'è
  già, commentata (`actors/actor.cpp:1290-1318`), e il giorno della settimana pure
  (`core/game_clock.cpp:326-329`); poi la Mappa (`app.js:387-393`) e il sito mostrano le tre tappe con i
  giorni. **Consigliata**: è una differenza che si vede (gli zingari che non viaggiano, il bancone di Dr
  Cat chiuso ogni notte) e l'originale è l'originale. S-M, con un collaudo in ScummVM ai giorni 2, 4 e 6.
- (b) Lasciare ScummVM com'è e scrivere la differenza in `motori.json` (una riga «agende»); il sito
  mostra le tappe dell'originale con la nota «in ScummVM sempre a Britain».
- (c) Niente: il sito mostra le tre tappe senza giorni.

**D-B7. Traguardi.**
- (a) I sette-nove del §12, quasi tutti solo ScummVM. **Consigliata**.
- (b) Solo quelli che valgono anche nell'originale (conoscere i bottegai, il socio della gilda, possedere le navi).
- (c) Nessuno: il libro mastro basta.

**D-B8. La resurrezione gratis a chi ha l'oro (nuovo, §7.2.1).**
- (a) Correggerla nella mod: nel ramo «ha l'oro» un `DELETE` delle 400 (350) monete dal portatore prima
  di `RESURRECT`, nei sei guaritori; una build, un collaudo. **Consigliata**: oggi pagano
  solo i poveri, al contrario di quello che dice il guaritore («Wilt thou make an offering of 400 gold?»,
  `A026_Tiberius.u6s:317`).
- (b) Lasciarla e scriverla nel libro (livello 2) e in `bug_originali.md`.

**D-B9. Dove vive l'interprete dei listati.**
- (a) In `tools/` (`tools/u6interp.py`), usato da `mappa/strumenti/genera_botteghe.py` e dai collaudi dei
  dialoghi della mod: fatto girare su un listato modificato, trova da solo pagamenti, oggetti presi,
  bit accesi e rami irraggiungibili prima di provare nel gioco. **Consigliata**: è l'uso più utile fuori
  dalle botteghe, ed è la stessa logica di `u6conv.py`, che sta lì.
- (b) Dentro `mappa/strumenti/`, solo per il sito.
- (c) Nessun interprete nel progetto: il listino si fa una volta col prototipo e poi si tiene a mano (come
  D-B2 b).

---

## 15. Certo e da provare

**Certo** (letto nei listati o nel codice, o provato oggi): i prezzi degli 82 PNG come nei §5-§6; la
scorta limitata solo per atti, mappa, balestra tripla e ricompensa di Elad; la rivendita
a metà (un terzo da Gherick); i prezzi per cerchio e i due incantesimi mai in vendita; la contrattazione
di Le'nard, Heftimus e Arturos; lo sconto dei soci di Budo; nessun addestratore, nessun traghetto, nessun
prezzo legato al karma; la resurrezione gratis a chi ha l'oro; il difetto di Charlotte; i sei giri; il
registro degli acquisti solo in ScummVM; **l'oro nelle borse che conta nell'originale (P-B2)**; **l'originale che
segue il giorno della settimana e ScummVM che lo ignora (P-B1)**.

**Da provare**: il prezzo del libro di Dr Cat (P-B3); facoltative: un giro della lana
(P-B4), la resurrezione gratis nel gioco (P-B5), il bancone di Dr Cat chiuso di notte in ScummVM (P-B6). *Nota del 14/10/2026: P-B3 è fatta (9/10/2026, nella F6.6) e passa fra le cose certe: la formula del libro di Dr Cat è confermata, e con molte monete addosso l'originale paga 10 monete in più (§8, `f6/prove/f66/generatore/pb3/LEGGIMI.txt`).*

**Da rivedere a mano** prima di pubblicare: le voci del §4, le città, gli orari col giorno, le voci di
menu (dal `.po`).

---

## 16. Che cosa cambia rispetto alla prima stesura (per la revisione di `PROGETTO_F6.md`)

| `PROGETTO_F6.md` | Prima stesura | Ora |
|---|---|---|
| `:42`, `:395` | 82 personaggi, 511 voci, 483 risolte, il 90 % giusto | 82 personaggi, 467 voci (le colletta fuse e niente doppioni), 412 giuste senza toccarle (88 %), 42 da descrivere, 13 da correggere; 65 personaggi interi. Gli «8 personaggi» da rivedere non sono più Nomaan, Hendle, Heftimus (ora giusti) ma Cullen, Budo, Dr Cat, Arturos, Michelle e le lavorazioni |
| `:397-404` («cose certe») | contrattazione solo da Heftimus e Arturos | anche Le'nard; in più lo sconto dei soci di Budo |
| `:406-411` («stranezze e difetti») | Charlotte; `kal_lor` | più la **resurrezione gratis** dei sei guaritori (D-B8 nuova) |
| `:413`, `:554-556` (P-B1, P-B2) | da provare | **fatte**: l'originale segue il giorno della settimana; l'oro nelle borse conta nell'originale |
| `:828-832` (D32) | (a) fare P-B1 e poi decidere | P-B1 fatta: la (a) diventa «correggere ScummVM» |
| `:595` (F6.5) | prototipo in scratch, `estrai2.py` | `interp.py` + `estrai.py`; l'interprete va in `tools/` (D-B9 nuova) |
| §2.3 della prima stesura | Andreas «lezioni di scherma, racconto» | 10 per il carro, 25 rubate durante la scherma, 7 per la notizia della tavoletta |
| §2.3 della prima stesura | Arturos «2 monete per un avvertimento» | 2 per la lettura delle carte, 5 per ogni carta in più |
| §2.3 della prima stesura | Dr Cat «10 × le monete che si possono portare» | le monete che chi vende può portare, arrotondate alla decina, fino a 200 |

I rimandi di `PROGETTO_F6.md` a righe di questo file (`f6/botteghe.md:175-240`, `:290-323`, `:343-348`, `:547-553` e simili) puntano alla prima stesura: le sezioni hanno gli stessi numeri (§3 prototipo, §7 stranezze, §8 motori, §15 certo e da provare), le righe no.
