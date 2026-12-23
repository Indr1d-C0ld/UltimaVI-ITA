# Le metriche del cubo, le battaglie e i record del motore (F5.6)

*6 ottobre 2026 · contratto F5.6A, scritto dall'agente AGGREGATI prima del codice · fonte di verità per il cronista (`mappa/aggregati.py`, `cronista.py`), per il sito (`web/api.php`, pagina Statistiche) e per le condizioni `conteggio` di `web/dati/traguardi_nuovi.json`.*

*Correzioni del 6 ottobre dopo la revisione (versione delle regole 2, `aggregati.VERSIONE`): l'oro conta solo con un PNG fuori dalla compagnia e dalla parte della compagnia (§3.3); solo gli eventi di combattimento aprono e allungano una battaglia, e le battaglie tengono il loro id nei rifacimenti (§6); le serie dei record ripartono a ogni caricamento e i record che vengono dal cubo stanno sull'evento che li ha fatti (§7); un archivio troncato o rovinato lascia la partita com'era senza bloccare le altre né perdere gli eventi nuovi (§1, §10).*

*Onda 3 (23/12/2026, versione delle regole 3): la metrica `pacifici` (§3.1) e l'esito `aggressione` (§6), da campo.md 12; `uccisioni` non cambia, quindi nemmeno i traguardi. Le condizioni `chiesto` e `detto` (§4). All'avvio il cronista rifà da sé gli aggregati.*

Gli eventi che arrivano, con i loro campi, sono in `TELEMETRIA.md` (§3 i tipi). Il progetto è in `PROGETTO_F5.md` §2.7-2.8, §3.4-3.6; le decisioni sono D2a (due letture), D3a (stime col segno), D6a (aiuti). Qui si dice **che cosa il cronista ne ricava**: le righe della tabella `conteggi` (il «cubo»), la tabella `battaglie`, i record del motore nella tabella `record`, il segno «con aiuti» sui traguardi e come si valutano le condizioni `conteggio` e `cavalca`.

Chi scrive: **solo il cronista** (`cronista.py` con il modulo `aggregati.py`). Il sito legge in sola lettura e deve tollerare che le tabelle o le colonne manchino (una cronaca di prima della F5.6).

---

## 1. La tabella `conteggi` (il cubo)

```sql
CREATE TABLE conteggi (partita INTEGER NOT NULL, ambito TEXT NOT NULL, sessione INTEGER NOT NULL DEFAULT 0,
    lettura TEXT NOT NULL, metrica TEXT NOT NULL, k1 TEXT NOT NULL DEFAULT '', k2 TEXT NOT NULL DEFAULT '',
    n INTEGER NOT NULL, somma REAL NOT NULL DEFAULT 0, massimo REAL, stima INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (partita, ambito, sessione, lettura, metrica, k1, k2));
```

| Colonna | Che cosa |
|---|---|
| `partita` | la partita dell'evento (colonna `partita` di `telemetria`). Gli eventi orfani (partita NULL) non entrano finché una partita non li adotta. **Non ci sono righe con partita 0**: la carriera è la somma delle righe `ambito='partita'` delle partite vive (`unita_in IS NULL`), con `n` e `somma` sommati, `massimo` il massimo, `stima` il massimo |
| `ambito` | `'partita'` (con `sessione` = 0): il totale della partita; `'sessione'`: la parte di una sessione |
| `sessione` | con `ambito='sessione'`, l'id della riga di `sessioni` (colonna `sessione` di `telemetria`: la sessione del cronista che comprende l'evento). Gli eventi senza sessione (arretrati arrivati fuori da ogni sessione) entrano solo nell'ambito `'partita'` |
| `lettura` | `'vissuto'`: tutti gli eventi; `'storia'`: solo quelli non abbandonati (`telemetria.abbandonato = 0`, cioè non lasciati indietro da un caricamento). Ogni evento sta in `vissuto`; in `storia` solo se non è abbandonato. Di serie (D2a): `storia` per uccisioni, oro e incantesimi, `vissuto` per il tempo e la presenza |
| `metrica`, `k1`, `k2` | la metrica e le sue due chiavi (§3), sempre testo: un numero si scrive in decimale (`'411'`), una chiave che non c'è è `''` |
| `n` | quanti casi (di solito: quanti eventi; dove la tabella del §3 dice altro, quante cose) |
| `somma` | la quantità che la metrica somma (§3: esperienza, PF, monete, secondi...), 0 se non ne ha |
| `massimo` | il valore più grande di un caso solo (lo stesso numero che si somma), NULL se la metrica non ne ha |
| `stima` | 1 se almeno un caso viene dalle uccisioni riconosciute dall'esperienza (§5): la pagina mette il segno «stima» (D3a). Una metrica che non c'è non ha righe: la pagina scrive «n.d.», mai zero |

**Come si aggiorna.** A ogni giro, dopo l'assorbimento della coda (`registro.giro()`), il cronista legge gli eventi nuovi di `telemetria` (id oltre l'ultimo visto), li somma in memoria e scrive una riga per chiave (`INSERT … ON CONFLICT DO UPDATE`), nella stessa transazione in cui ricorda fin dove è arrivato (tabella `aggregati`, §7). Quando l'albero dei rami di una partita cambia i segni di abbandono (un caricamento, un salvataggio che sposta un taglio, un'adozione), la lettura `storia` di **quella partita** si rifà da capo dagli eventi grezzi (tabella `telemetria` più l'archivio `privato/archivio/partita-N.jsonl.gz`); quando gli eventi cambiano partita o sessione (unisci, dividi, adozione di orfani) si rifanno tutte e due le letture delle partite toccate. Le righe di una partita rifatta si sostituiscono tutte insieme, in una transazione: il sito non vede mai un cubo a metà. **Un archivio che non si legge per intero** (il file manca, è troncato, ha il flusso rovinato o un CRC sbagliato, o ha meno eventi di quanti `archivi_telemetria.righe` ne registra) non dà mai «meno eventi»: la partita resta com'era, resta segnata da rifare (`sporche`, §9) e il cronista riprova quando il file cambia o dopo 5 minuti; intanto i suoi eventi nuovi entrano nel cubo come quelli delle altre partite, che non si fermano. Una partita che non si rifà per un altro errore resta com'era nello stesso modo (ogni partita si rifà in un suo `SAVEPOINT`).

**Lettura per il sito** (esempi):

```sql
-- uccisioni per specie della compagnia, nella storia della partita 3
SELECT k1, SUM(n), MAX(stima) FROM conteggi WHERE partita=3 AND ambito='partita' AND lettura='storia'
  AND metrica='uccisioni' AND k2 GLOB '[0-9]*' GROUP BY k1;
-- carriera: le stesse, su tutte le partite vive
SELECT k1, SUM(n), MAX(stima) FROM conteggi WHERE partita IN (SELECT id FROM partite WHERE unita_in IS NULL)
  AND ambito='partita' AND lettura='storia' AND metrica='uccisioni' AND k2 GLOB '[0-9]*' GROUP BY k1;
```

## 2. Le chiavi che ricorrono

**`chi`: l'autore** di un colpo, di un danno, di un'uccisione, di un incantesimo (campi `da`, `das`, `compagnia` dell'evento):

| Valore | Che cosa |
|---|---|
| `'1'` … `'255'` | un membro della compagnia (`compagnia` 1): il numero dell'attore (1 l'Avatar, 2 Dupre, 3 Shamino, 4 Iolo…) |
| `'0'` | l'attore 0 con la compagnia a bordo: la nave (il cannone). **Vale «compagnia»** (traguardi_verificati.md §1.2) |
| `'specie:N'` | un autore fuori dalla compagnia, con il suo `obj_n` (`das`): `'specie:363'` un gargoyle, `'specie:409'` Lord British |
| `'attore:N'` | un autore fuori dalla compagnia di cui non si sa l'oggetto |
| `''` | nessun autore (trappola, fuoco, veleno, caselle, esplosione…) o non si sa |

**Regola «della compagnia»:** una chiave fatta di sole cifre (`k2 GLOB '[0-9]*'` e non vuota) è un membro della compagnia o la sua nave.

**`origine`: da dove viene un danno subito**: `chi` se c'è un autore (anche `'1'`…: il fuoco amico), altrimenti `'causa:<causa>'` con la `causa` dell'evento (`causa:veleno`, `causa:fuoco`, `causa:campo`, `causa:trappola`, `causa:esplosione`, `causa:rampicante`, `causa:trascinato`, `causa:cannone`, `causa:sfera`, `causa:motore`, `causa:altro`; `causa:` se manca).

**`mezzo` del danno fatto**: `'arma:<obj>'` (l'arma, o il mostro stesso a mani nude), altrimenti `'inc:<n>'` (l'incantesimo), altrimenti `'causa:<causa>'`.

**Gli attori** (`a`, vittime, chi mangia, chi riceve) e i **PNG** (`png`) sono numeri d'attore in decimale; gli **oggetti** e le **specie** sono `obj_n` in decimale (i nomi italiani li mette il sito da `nomi_oggetti.json`, `personaggi.json`, `incantesimi.json`). Gli **incantesimi** sono il numero `inc` (0-255, `(cerchio − 1) × 16 + posizione − 1`).

## 3. Le metriche

Ogni riga dice da quali eventi nasce (TELEMETRIA.md §3), le chiavi, che cosa conta `n` e che cosa sommano `somma` e `massimo`.

### 3.1 Combattimento

| Metrica | Eventi | k1 | k2 | n | somma / massimo |
|---|---|---|---|---|---|
| `uccisioni` | `uccisione` con la vittima fuori dalla compagnia (`compagno` ≠ 1) | specie (`as`) | `chi` | uccisioni | esperienza del colpo (`esp`) |
| `png_uccisi` | come `uccisioni`, con la vittima un attore fisso (`a` da 1 a 202: PNG con nome, animali delle fattorie) | attore (`a`) | `chi` | uccisioni | — |
| `pacifici` | `uccisione` della compagnia con `esp` 0 (il gioco dà esperienza solo per chi è malvagio o caotico) di chi non l'aveva attaccata nell'ultima ora di gioco; un sottoinsieme di `uccisioni` (onda 3, versione 3) | specie (`as`) | `chi` | uccisioni | — |
| `morti_altre` | `morte` di un attore fuori dalla compagnia **senza** l'`uccisione` subito prima (Armageddon, `Actor.kill`, trucchi) | specie (`as`) | `chi` del contesto | morti | — |
| `navi_perdute` | `nave_perduta` | `origine` | `''` | navi | — |
| `morti` | `morte` dell'Avatar (`avatar` 1, o l'attore 1) | `causa` (`''` se manca) | `chi` (dall'`uccisione` subito prima, se c'è) | morti | — |
| `cadute` | `morte` di un compagno (`compagno` 1, non l'Avatar) | attore caduto (`a`) | `chi` (come sopra) | cadute | — |
| `resurrezioni` | `resurrezione` | `causa` (`guaritore`, `incantesimo`, `aiuto`, `morte_avatar`, `trucco`, `lord_british`; `''` se manca) | attore (`a`) | resurrezioni | — |
| `colpi` | `attacco` contro un attore (non `oggetto` 1) | `esito` (`colpito`, `sfiorato`, `mancato`) | `chi` | colpi | PF tolti (`de`); `massimo` esclusi i colpi da 255 (`d255`) |
| `colpi_arma` | come `colpi`, solo della compagnia | arma (`arma`) | `esito` | colpi | `de` (come sopra) |
| `colpi_255` | `attacco` con `d255` 1 (spada di vetro, modalità dio, Lord British) | arma | `chi` | colpi | `de` |
| `colpi_oggetti` | `attacco` contro un oggetto (`oggetto` 1: porte, forzieri, specchi) | oggetto colpito (`as`) | `chi` | colpi | `de` |
| `danni_fatti` | `danno` a una vittima fuori dalla compagnia | `mezzo` (`arma:N`, `inc:N`, `causa:X`) | `chi` | danni | PF tolti (`dan`) |
| `danni_subiti` | `danno` a un membro della compagnia o alla sua nave (`compagno` 1) | `origine` | vittima (`a`; `'0'` la nave) | danni | PF tolti (`dan`) |

### 3.2 Magia

| Metrica | Eventi | k1 | k2 | n | somma / massimo |
|---|---|---|---|---|---|
| `incantesimi` | `incantesimo` (tutti gli esiti) | `inc` | `chi` del lanciatore | lanci | punti magia (`pm`) |
| `esiti_incantesimi` | `incantesimo` | `esito` | `inc` | lanci | — |
| `lanci_negati` | `lancio_negato` | `motivo` | `inc` (`''` se non si sa) | rifiuti | — |
| `reagenti` | `incantesimo` con `reag`: un caso per reagente consumato | reagente (`obj_n`: 69 mandragora, 70 belladonna, 65 perla nera, 66 muschio sanguigno, 71 seta di ragno, 67 aglio, 68 ginseng, 72 cenere sulfurea) | `chi` | reagenti | — |
| `reagenti_prestati` | `incantesimo` con `prestati` (comodità `reagenti_compagnia`) | reagente | `chi` | reagenti | — |
| `pm` | `incantesimo` con `pm` | `inc` | `chi` | lanci | punti magia |

### 3.3 Economia e dialoghi

| Metrica | Eventi | k1 | k2 | n | somma / massimo |
|---|---|---|---|---|---|
| `oro_speso` | monete (obj 88) che **escono** dalla compagnia in un dialogo con un PNG **fuori** dalla compagnia (sotto) | `png` | attore che paga (`a`; per un `passato` al PNG, `da`) | pagamenti | monete (`qta`) |
| `oro_ricevuto` | monete che **entrano** nella compagnia in un dialogo con un PNG fuori dalla compagnia | `png` | attore che riceve | incassi | monete |
| `acquisti` | un oggetto che entra nella compagnia subito dopo un pagamento (`oro_speso`) allo stesso PNG (al più 3 progressivi prima, stessa sessione del motore): lo schema delle botteghe, `DELETE` dell'oro e poi `NEW` della merce | `png` | oggetto comprato (`obj`) | acquisti | prezzo (le monete del pagamento) |
| `vendite` | monete che entrano nella compagnia subito dopo un oggetto che ne è uscito verso lo stesso PNG | `png` | oggetto venduto | vendite | prezzo |
| `oggetti_ricevuti` | un oggetto che non è oro ed entra nella compagnia (anche quelli comprati; anche da un PNG della compagnia, come il menu di Iolo) | `png` | `obj` | volte | quantità (`qta`) |
| `oggetti_dati` | un oggetto che non è oro ed esce dalla compagnia (anche quelli venduti) | `png` | `obj` | volte | quantità |
| `dialoghi` | `dialogo_fine` | `png` | `''` | conversazioni | secondi (`sec`) |
| `domande` | `dialogo_fine` | `png` | `''` | **domande** (la somma di `domande`) | domande; `massimo` le domande di una conversazione |
| `parole` | `parola` | `png` | posizione della parola nello script (`pos`): la parola chiave | volte | — |
| `letture` | `lettura` | oggetto (`obj`: 151 libro, pergamena, cartello, lapide) | testo (`testo`, chiave di `libri.json`) | letture | — |
| `locande` | `locanda` | `png` (l'oste) | `''` | notti | — |

**Da che parte va uno `scambio`.** `a` è chi riceve o perde l'oggetto e `png` è il PNG del dialogo. Un `tolto` da un attore che non è il PNG esce dalla compagnia (il copione toglie dalla compagnia: `DELETE d3:1`, o `NPC(i)`, un membro qualsiasi); un `nuovo` a un attore che non è il PNG entra; un `passato` (`GIVE`, con `da`) entra se viene dal PNG, esce se va al PNG. Un `tolto` o un `nuovo` con `a` uguale al PNG riguarda le cose del PNG e per la compagnia non conta: sono le monete che Blaine, Heftimus, Arturos e altri si mettono in tasca dopo il pagamento (`NEW d3:235 … d3:88`, 22 volte nei copioni), che **non** sono un incasso.

**L'oro resta in casa.** Le monete passate in un dialogo con un PNG **della compagnia** non sono né spese né incassi (e quindi neppure acquisti, vendite, `grande_acquisto`, `cliente_affezionato` o «Il cliente migliore»): è Iolo che raccoglie o divide l'oro dei compagni (`A004_Iolo.u6s`, «gath»/«spli», in italiano «raccogli»/«dividi»: `DELETE` da un membro e `NEW` a un altro), o un regalo del menu di Iolo. La compagnia del momento la dice lo stato: a ogni stato di ScummVM il cronista ricorda i cambi della compagnia per sessione del motore (`aggregati` `compagnia:S`, §9, con l'istante in cui li ha visti); per uno scambio vale l'ultimo cambio visto **prima** del suo istante (strettamente prima: lo stato dello stesso secondo può arrivare dopo l'evento), e se non se ne è visto nessuno (eventi arrivati a cronista spento, cronache di prima) la compagnia dell'inizio, Avatar, Dupre, Shamino e Iolo (Iolo non lascia mai la compagnia: «leav»). La regola dipende solo da ciò che è scritto, così il passo incrementale e i rifacimenti decidono allo stesso modo.

### 3.4 Vita quotidiana

| Metrica | Eventi | k1 | k2 | n | somma / massimo |
|---|---|---|---|---|---|
| `pasti` | `cibo` | cibo (`obj`) | chi mangia (`a`) | pasti | — |
| `bevute` | `bevanda` | bevanda (`obj`) | chi beve (`a`) | bevute | — |
| `pozioni` | `pozione` | colore (`col`, 0 blu … 7 nera) | chi beve (`a`) | pozioni | — |
| `veleni` | `veleno` con `on` 1 | `causa` | vittima (`a`) | avvelenamenti | — |
| `cure` | `veleno` con `on` 0 | `causa` | attore (`a`) | guarigioni | — |
| `riposi` | `riposo` | `esito` (`ok`, `negato`) | `motivo` del rifiuto (`''` per `ok`) | bivacchi | minuti di gioco (`min`) |
| `furti` | `furto` | `'colto'` (`colto` 1) o `'riuscito'` | oggetto (`obj`) | furti | quantità (`qta`) |
| `arresti` | `arresto` | `'resa'` (`resa` 1) o `'resistenza'` | guardia (`png`) | arresti | — |
| `guardie` | `guardie` | `causa` | `''` | allarmi | guardie mandate (`qta`) |
| `porte` | `porta` | `azione` | oggetto (`obj`) | volte | — |
| `chiavi` | `chiave` | `azione` | oggetto (`obj`: 64 chiave, 63 grimaldello) | volte | — |
| `forzieri` | `forziere` | `azione` | oggetto (`obj`) | volte | — |
| `trappole` | `trappola` | `tipo` | contenitore (`su`, `''` se non c'è) | trappole | — |
| `leve` | `leva` | `azione` (`leva`, `interruttore`, `argano`) | oggetto (`obj`) | volte | — |
| `veicoli` | `veicolo` | mezzo (`obj`) | `azione` | volte | — |
| `cavalli` | `cavallo` | `azione` | attore (`a`) | volte | — |
| `portali` | `portale` | `tipo` (`blu`, `rosso`) | destinazione `'px,py,pz'` | viaggi | — |
| `sfere` | `sfera` (la Sfera delle Lune) | destinazione (`q`, 0-24) | `''` | portali aperti | — |
| `comparse` | `comparsa` | specie (`obj`) | luogo dell'uovo: la chiave `en` di `luoghi.json` della cui zona è l'uovo (la regola del diario, `Cronista.zona()`), `''` fuori dai luoghi | uova | creature (`qta`) |
| `usi` | `uso` | `cosa` (la sigla, TELEMETRIA.md §3) | il dettaglio: per `strumento` e `pietre` l'oggetto (lo strumento), per `nota` il tasto, per `campo_runa` la runa, per `desiderio` `ok`; `''` per le altre | usi | — |
| `karma` | `karma` | `causa` | `png` (per `dialogo`), `''` | variazioni | **la variazione con il segno** (`d`); `massimo` la variazione più grande |
| `salvataggi` | `salvataggio` | `'auto'` (`auto` 1) o `'manuale'` | `slot` (`''` se manca) | salvataggi | — |
| `caricamenti` | `caricamento` | `'nuova'`, `'originale'` o `'slot'` | `slot` | caricamenti | — |
| `trucchi` | `trucco` | `cosa` | `'1'` un aiuto vero (D6a), `'0'` no | volte | — |
| `eventi` | tutti | il tipo (`t`) | `''` | eventi | — |

**«Pietre»** (`usi` con k1 `pietre`) non viene da un evento: il cronista la riconosce quando le note suonate su uno strumento (gli `uso` `nota` dopo l'ultimo `uso` `strumento` della stessa sessione del motore) finiscono con la canzone che Selganor insegna, `6 7 8 9 8 7 8 7 6 7 6 5 3` (`A064_Selganor.u6s:150-157`): un caso ogni volta che la canzone si chiude.

## 4. Le condizioni `conteggio` e `cavalca`

Forma (traguardi_verificati.md §1.2; campi ammessi da `strumenti/controlla_traguardi.py`): `{"tipo": "conteggio", "metrica": M | "metriche": [M1, M2], "k1": X | [X, Y], "k2": X | [X, Y], "distinte": true, "min": N}`.

- Si valuta sulla **storia** della partita (`ambito='partita'`, `lettura='storia'`), tenuta **in memoria** dal cronista (una lettura del cubo quando cambia la partita, poi gli aggiornamenti del giro): mai una query al secondo. I traguardi restano monotoni: uno preso in un ramo poi abbandonato resta (come prima).
- Il valore è la somma di `n` delle righe scelte; **per `oro_speso` e `oro_ricevuto` è la somma di `somma`** (le monete).
- `k1` sceglie le righe con quella chiave (un numero si confronta come testo decimale); un elenco somma le chiavi.
- `k2` sceglie allo stesso modo sulla seconda chiave (dal 1/12/2026): per gli scambi l'oggetto, così «il libro 151 dato a Lord British 5» è `oggetti_dati`, `k1` 5, `k2` 151.
- `metriche` somma più metriche (con le loro regole).
- `distinte`: conta le chiavi diverse con almeno un caso: le `k1` se la condizione non ha `k1`, altrimenti le `k2` delle righe con quella `k1` (gli strumenti diversi suonati: `usi`/`strumento`).
- **`uccisioni` e `incantesimi` contano solo la compagnia**: le righe con `k2` della compagnia (§2: solo cifre, `'0'` la nave compresa). Le uccisioni stimate contano (k2 è il membro).
- Sotto un `non`, un `conteggio` è incerto (vale come limite inferiore, `Cronista.incerta()`) se la partita ha del tempo di gioco che il diario non ha visto (`tempo_non_visto`) **o** se il registro non l'ha seguita per intero (memoria `registro_parziale`: uno stato di una ScummVM senza il campo `sessione`, o di una sessione del motore che non ha mai mandato un segmento, cioè con il registro spento). Così «Onesto fino in fondo» non scatta con il registro spento. *Onda 1 dell'audit del 15/12/2026 (rilievo 8):* anche il registro spento dalle Opzioni **a metà sessione** (il file `interruttore` della coda dice «spento», riletto quando cambia) rende la partita seguita solo in parte (memoria `registro`, chiave `spento`), e da lì `registro_attivo()` è falso: le uccisioni si stimano dall'esperienza.

**`cavalca`** `{"tipo": "cavalca", "min": N}`: quanti membri della compagnia hanno `obj` 431 (a cavallo) nello stato (`vivo.json`, `compagnia[].obj`).

**Le condizioni sulle conversazioni** (onda 3), sulla tabella `conversazioni` e non sul cubo (`Cronista.conversato()`): `{"tipo": "chiesto", "npc": 5, "chiavi": "nose"}` è vera se una domanda a quell'interlocutore ha avuto risposta da una lista di parole chiave del copione che contiene `nose` (intera; una lista vale se ce n'è una); `{"tipo": "detto", "npc": 41, "testo": "è cresciuta"}` se il gioco (il PNG o il narratore, non il giocatore) ha scritto quella frase, senza badare a maiuscole e accenti. `npc` è l'interlocutore (202 le guardie, 201 i fuochi fatui). Valgono le conversazioni nella storia (`abbandonata` 0), contano in un `tutte` a soglia e sotto un `non` sono incerte come i `conteggio`.

**Nomi delle condizioni attuali** (gruppo 5, ritoccati il 6 ottobre: solo metriche e chiavi): `curiosita/<sigla>` → `usi/<sigla>`; `curiosita/argano` → `leve/argano` (l'argano è un evento `leva`); `colto` → `furti`/`colto`; `oro/speso` → `oro_speso`; restano `uccisioni`, `incantesimi`, `pozioni` (distinte), `pasti`, `bevute`, `furti`, `cadute`, `resurrezioni`/`guaritore`.

**Gruppi.** Il cronista valuta i gruppi 1-5. I quattro sospesi della F5 (`la_mano_tesa`, `giro_del_mondo`, `una_stagione`, `in_un_lampo`) sono sbloccati il 1/12/2026 (`traguardi_verificati.md`, nelle loro righe).

**Dal registro, nel catalogo** (1/12/2026). Tre traguardi e due passi che lo stato non poteva vedere ora si leggono dal registro: «Il menu dei bari» (`trucchi`, `k1` `menu_iolo`), «Polvere alla polvere» (`oggetti_ricevuti`, `k1` 146 Glen, `k2` 170 l'urna), i passi `mago_di_oz/consegna` (`oggetti_dati`, 5, 151) e `runa_giustizia/chiave_resa` (`oggetti_dati`, 61, 64). «Il pellegrinaggio delle otto virtù» usa la condizione nuova `{"tipo": "missione", "id": "santuari"}`: tutti i passi della missione registrati, anche in momenti diversi (gli otto bit dei santuari non sono mai accesi insieme). Le prove sono il gruppo F6.10 del banco del cronista. I tre traguardi tengono la spunta a mano, che serve con il registro spento.

## 5. Le stime

- **Le uccisioni riconosciute dall'esperienza** (un salto d'esperienza di un membro che vale una specie sola, `telemetria.SPECIE_ESPERIENZA`, PROGETTO_F5.md §2.6) entrano in `uccisioni` (k1 la specie, k2 il membro, somma l'esperienza) con `stima` 1, **solo quando il registro del motore non le dà già**: stati di una ScummVM la cui sessione del motore non ha mandato segmenti (registro spento). Il cronista le tiene in una sua tabella, `stime_uccisioni` (id, partita, sessione, reale, gm, x, y, z, attore, specie, esp, abbandonato), che è il loro «grezzo»: `--ricalcola-statistiche` le rilegge, unisci e dividi le spostano come gli eventi. Sono abbandonate (fuori dalla `storia`) quando un caricamento visto dal cronista (il tempo di gioco che torna indietro, una sessione nuova) riporta la partita a un punto di gioco precedente: si abbandonano quelle con `gm` oltre il punto caricato. Un salvataggio «più avanti» non si riconosce.

## 6. La tabella `battaglie`

```sql
CREATE TABLE battaglie (id INTEGER PRIMARY KEY AUTOINCREMENT, partita INTEGER NOT NULL, sessione INTEGER, ramo TEXT,
    abbandonata INTEGER NOT NULL DEFAULT 0, reale_inizio TEXT, reale_fine TEXT, gm_inizio INTEGER, gm_fine INTEGER,
    x INTEGER, y INTEGER, z INTEGER, luogo TEXT, nemici TEXT NOT NULL DEFAULT '{}', uccisi TEXT NOT NULL DEFAULT '{}',
    danni_fatti INTEGER NOT NULL DEFAULT 0, danni_subiti INTEGER NOT NULL DEFAULT 0, cadute INTEGER NOT NULL DEFAULT 0,
    esito TEXT, stima INTEGER NOT NULL DEFAULT 0,
    -- in più rispetto al contratto: per ritrovare gli eventi
    s TEXT, r INTEGER, n_primo INTEGER, n_ultimo INTEGER, eventi INTEGER NOT NULL DEFAULT 0,
    dettaglio TEXT NOT NULL DEFAULT '{}');
```

**La regola.** Gli eventi di combattimento sono `attacco` (contro un attore: non `oggetto` 1), `danno`, `uccisione`, `morte`, `nave_perduta`, `veleno` con `on` 1, e `incantesimo` con un bersaglio attore (`a`) o lanciato da fuori della compagnia (`compagnia` 0), più le uccisioni stimate; **solo questi** aprono e allungano una battaglia: un incantesimo della compagnia senza bersaglio (Luce), una cura del veleno (`on` 0), un colpo a una porta o a un forziere non spostano né la fine né l'ultimo evento e non la tengono viva (`aggregati.di_combattimento()`, anche quando il cronista riparte a metà battaglia). Una battaglia **comincia** con un evento ostile, cioè fra la compagnia e qualcuno fuori dalla compagnia (in un senso o nell'altro; i colpi fra compagni e contro gli oggetti non ne aprono una), e **continua** con ogni evento di combattimento dello stesso ramo (stessa sessione del motore `s` e stesso ramo `r`), finché fra un evento e il successivo passano al più `PAUSA` = 30 secondi reali (dal campo `ms`) e il combattimento resta sullo stesso livello entro 48 caselle dal punto d'inizio. Un caricamento (ramo nuovo) chiude la battaglia. Una battaglia aperta si chiude anche quando il cronista non vede eventi nuovi per `PAUSA` secondi. *Onda 1 dell'audit del 15/12/2026 (rilievo 7):* non però mentre c'è altro da leggere (la coda del registro arretrata, `Registro.arretrato`, o la tabella oltre `MAX_EVENTI`): una battaglia a cavallo di due giri non si spezza. Un evento che non si lascia sommare (rilievo 14) dopo `ERRORI_PRIMA_DI_ISOLARE` giri falliti si cerca per bisezione e va fra gli `scartati` della tabella `aggregati` (il passo e i ricalcoli lo saltano); nei dati degli eventi i numeri oltre 2^53 sono già `null` (`registro.numeri_sicuri()`).

| Colonna | Che cosa |
|---|---|
| `sessione` | la sessione del cronista del primo evento |
| `ramo` | l'id (come testo) della riga di `rami` del primo evento; NULL per le battaglie stimate |
| `abbandonata` | 1 se **tutti** i suoi eventi sono abbandonati (la lettura `storia` le esclude); si ricalcola con l'albero dei rami |
| `reale_*`, `gm_*` | istante reale e minuti di gioco del primo e dell'ultimo evento |
| `x`, `y`, `z`, `luogo` | il punto del primo evento ostile; `luogo` il nome italiano del luogo nella cui zona sta (la regola del diario), NULL fuori |
| `nemici` | `{"specie": quanti}`: gli attori diversi fuori dalla compagnia che hanno colpito la compagnia o ne sono stati colpiti (la specie è il loro `obj_n`) |
| `uccisi` | `{"specie": quanti}`: le uccisioni della compagnia nella battaglia |
| `danni_fatti` | PF tolti dalla compagnia a chi ne sta fuori |
| `danni_subiti` | PF persi dalla compagnia (ogni causa, durante la battaglia) |
| `cadute` | morti dell'Avatar e compagni caduti |
| `esito` | NULL finché è aperta; poi `sconfitta` (l'Avatar è morto), `vittoria` (morti tutti i nemici da vincere: quelli che hanno attaccato la compagnia, o, se nessuno l'ha attaccata, quelli che la compagnia ha colpito), `ritirata` (qualcuno di loro è rimasto in vita), `aggressione` (onda 3: nessuno ha attaccato la compagnia e tutti gli uccisi erano `pacifici`). Un dardo che devia su una guardia ne fa un «nemico» della colonna `nemici`, ma non uno da vincere |
| `stima` | 1 per le battaglie stimate |
| `dettaglio` | `{"secondi", "minuti", "membri": {"attore": {"colpi", "a_segno", "danni", "uccisioni"}}}`; con dei pacifici uccisi anche `"pacifici": {"specie": quanti}`, e `"pacifici"` nel membro che li ha uccisi |

**L'id resta.** Quando una partita si rifà tutta (`--ricalcola-statistiche`, il cambio di versione, unisci, dividi, gli orfani adottati) una battaglia con la stessa sessione del motore, lo stesso ramo e lo stesso primo evento (`s`, `r`, `n_primo`; per le battaglie stimate il primo id di `stime_uccisioni`) riprende l'id che aveva, anche se nel frattempo è passata a un'altra partita: i record (`dettaglio.battaglia`) e il sito continuano a trovarla. Il record di sempre che resta a una partita «con aiuti» (§7) e nomina una battaglia che non c'è più va sulla battaglia della stessa partita cominciata nello stesso istante, o non ne nomina nessuna.

**Le battaglie stimate** (`stima` 1, `ramo` NULL): le uccisioni stimate dall'esperienza (§5) della stessa partita, con la stessa `PAUSA`, fanno una battaglia; `nemici` e `uccisi` sono le specie stimate, `esito` `sconfitta` o `vittoria`.

## 7. I record del motore

Nella tabella `record` di F5.2 (`telemetria.py`), con lo stesso formato: righe `ambito` `sessione` (sessione = l'id), `partita` (sessione 0) e `sempre` (partita 0, sessione 0, e nel `dettaglio` la `partita`, la `sessione` e l'`avatar` che lo detengono); `x`, `y`, `z` e `gioco` dell'evento; `dettaglio` JSON con `luogo` (il nome del luogo della cui zona si è) e i campi qui sotto. Le partite «con aiuti» (D6a) non entrano nei record di sempre dal momento in cui il segno compare. Un record di sempre battuto in una sessione si annuncia alla chiusura della sessione con la riga del diario «Nuovo record: …» (tipo `record`, `rif` = il nome), come quelli di F5.2 (`telemetria.annunci()`), se il valore arriva alla soglia `degno`. Come i traguardi, i record contano tutto il vissuto: un record preso in un ramo poi abbandonato resta.

| Record (`record`) | Valore | Sessione | Minimo | Dettaglio |
|---|---|---|---|---|
| `colpo_forte` Il colpo più forte | PF tolti in un colpo da un membro, esclusi i colpi da 255 | sì | | `chi`, `arma`, `contro` (specie) |
| `spada_di_vetro` La spada di vetro | l'esperienza della specie più temibile abbattuta con la spada di vetro (arma 48) | sì | | `chi`, `specie` |
| `battaglia_lunga` La battaglia più lunga | secondi reali di una battaglia | sì | | `battaglia` (id), `minuti` di gioco, `nemici` |
| `strage` Strage | uccisioni della compagnia in una battaglia | sì | | `battaglia`, `uccisi` |
| `nemico_temibile` Il nemico più temibile | l'esperienza della specie più forte abbattuta dalla compagnia | sì | | `specie`, `chi`, `arma` o `inc` |
| `mano_ferma` Mano ferma | colpi `colpito` di fila di un membro (un `sfiorato` o un `mancato` lo interrompono) | sì | | `chi` |
| `notte_di_magia` Notte di magia | incantesimi della compagnia in una sessione | sì | | — |
| `cerchio_alto` Il cerchio più alto | minuti di gioco dall'inizio del gioco (4 luglio 161, 8:00) al primo incantesimo dell'ottavo cerchio della compagnia | no | sì | `inc`, `chi` |
| `grande_acquisto` Grande acquisto | monete del pagamento più alto | sì | | `png`, `obj` (se è un acquisto) |
| `cliente_affezionato` Cliente affezionato | monete spese in tutto con lo stesso PNG nella partita | no | | `png` |
| `gran_chiacchierone` Gran chiacchierone | secondi della conversazione più lunga | sì | | `png` |
| `bibliotecario` Bibliotecario | testi diversi letti in una sessione | sì | | — |
| `hic` Hic! Hic! Hic! | «Hic!» in una sbornia (dal contatore `hic` di `vivo.json`, finché l'alcol non torna a 0) | sì | | — |
| `banchetto` Banchetto | pasti della compagnia in un giorno di gioco | no | | `giorno` (data di gioco) |
| `pesca_miracolosa` Pesca miracolosa | pesci presi in una sessione | sì | | — |
| `tocco_leggero` Il tocco leggero | furti riusciti di fila senza essere colti (un furto colto, un arresto o le guardie per un furto la interrompono) | sì | | — |
| `sul_filo` Sul filo della spada | i PF più bassi dell'Avatar senza morire (campo `pf` del `danno`) | sì | sì | `origine` |

«Sbornia epica» è `sbornia` di F5.2. Il nome del record è anche la chiave di `telemetria.RECORD`, dove stanno la frase del diario e le soglie.

- **Le serie** (`mano_ferma`, `tocco_leggero`, `banchetto`) ripartono da zero a ogni `caricamento` (l'evento del registro, anche `nuova`): i colpi, i furti o i pasti del ramo lasciato non si sommano a quelli del ramo nuovo, come l'«Hic!» che riparte al caricamento. Il valore è sempre una serie che è esistita in una linea del tempo (al più più corta, se la serie era cominciata prima del salvataggio).
- **Luogo e momento** di un record sono quelli dell'evento che ne ha fatto crescere il valore: per `notte_di_magia` l'ultimo incantesimo della compagnia, per `pesca_miracolosa` l'ultimo pesce, per `bibliotecario` la prima lettura dell'ultimo testo nuovo della sessione, per `cliente_affezionato` l'ultimo pagamento a quel PNG; a parità di valore vince chi ci è arrivato prima. Il passo incrementale e i rifacimenti scrivono la stessa riga (anche il `dettaglio`, JSON con le chiavi in ordine).

## 8. Il segno «con aiuti» sui traguardi

- `traguardi.aiuti` (colonna nuova, `INTEGER NOT NULL DEFAULT 0`): 1 se il traguardo è stato sbloccato quando la partita era già «con aiuti» (D6a: l'impronta ha `aiuti` 1). I traguardi di carriera (partita 0) prendono il segno della partita in cui scattano. Una cronaca di prima non ha la colonna: il sito la tratta come 0, oppure confronta `reale` con il primo istante di `impronta.aiuti_reale` (resta scritto come prima).
- `aiuti` dell'impronta e `aiuti_reale` restano come in F5.5.

## 9. Le tabelle interne

- `aggregati` (`chiave` TEXT PRIMARY KEY, `valore` TEXT): `hw` (l'id dell'ultimo evento di `telemetria` già sommato), `versione` (la versione delle regole: se il codice ne ha un'altra, all'avvio si rifà tutto), `sporche` (JSON `{partita: "storia" | "tutto"}`: le partite da rifare, scritte nella stessa transazione che cambia gli eventi; una partita che non si è potuta rifare, §1, ci resta), `serie:P` (lo stato delle serie dei record della partita P), `compagnia:S` (JSON `[[istante, [membri]], …]`: i cambi della compagnia visti negli stati della sessione del motore S, al più 1000, §3.3). Il sito non le legge.
- `stime_uccisioni`: §5.

## 10. Il ricalcolo

`cronista.py --sito CARTELLA --ricalcola-statistiche` rifà da capo, per ogni partita, il cubo, le battaglie e i record del motore dagli eventi grezzi (la tabella `telemetria`, l'archivio della partita se c'è, e `stime_uccisioni`), in una transazione per partita, poi i record di sempre; esce senza toccare il resto. Una partita il cui archivio non si legge resta com'era (lo dice), i suoi eventi non ancora sommati entrano come nel passo e resta in `sporche` come `tutto`: il cronista la rifà quando l'archivio torna leggibile. Lo stesso ricalcolo parte da solo all'avvio quando cambia la versione delle regole.

L'archivio rovinato ferma anche le altre letture che lo riscriverebbero o lo svuoterebbero (`registro.py`): unisci e dividi si rifiutano («non si legge per intero»: le righe archiviate non tornerebbero tutte nella tabella e la pulizia toglierebbe il file), e a un file rovinato non si aggiunge un membro (le righe restano nella tabella, `archivia_finite()` lo dice e riprova alla prossima occasione).
