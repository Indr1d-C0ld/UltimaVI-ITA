# Traguardi nuovi: elenco completo verificato

*24 settembre 2026 · allegato di `PROGETTO_F5.md`, §4. Il §7.1, le botteghe, è del 9 ottobre 2026 (F6.6, `PROGETTO_F6.md` §3.8).*

Questo è l'elenco definitivo dei traguardi nuovi proposti per il sito Britannia. Nasce dallo studio `traguardi.md` (247 proposte) e dalla sua critica `critica_traguardi.md`, che ha verificato ogni voce sul codice e sui dati. Ho applicato tutte le correzioni della critica, più quattro correzioni che vengono dalle altre critiche (le segnalo voce per voce):

- **13 voci scartate**: i livelli intermedi dei sette sotterranei. Diventano barre di avanzamento sulle carte d'ingresso e di fondo.
- **25 voci corrette** nel testo o nella condizione: le 23 della critica, più `despise_3` e `otto_lune` (motivo nella nota di ciascuna).
- **12 voci nuove** al posto delle scartate, come la critica suggerisce: dieci dalle sue lacune L1 e L3 e dalla variante che propone per l'orchestra, due dagli spunti che la critica delle meccaniche ha verificato («Pietre», «La meridiana tace»).

Il catalogo di oggi ha **146 traguardi**: 116 in `mappa/web/dati/catalogo.json` e 30 in `traguardi_generali.json`. `g_karma_alto` è stato tolto perché doppione di `karma_99` (commento in `mappa/cronista.py`, sopra `TRAGUARDI_GENERALI`, riga 572). Nessun id e nessun titolo qui sotto coincide con quelli esistenti né con i titoli delle 30 missioni (controllo automatico della critica, §1; per le 12 voci nuove l'ho rifatto io sugli stessi file). *Nota del 9/10/2026, contati sui file dopo la F6.1: i traguardi sono **150**, 120 in `catalogo.json` (con i quattro della F6.1: `musica_nelle_mani`, `promessa_mantenuta`, `parola_d_onore`, `in_buone_mani`) e 30 in `traguardi_generali.json`; le missioni sono **32** (con `silenzio_matt` e `rune_restituite`), 18 principali e 14 secondarie, per 167 passi. Il controllo rifatto con uno script: nessun id e nessun titolo dei 246 traguardi di `traguardi_nuovi.json` coincide con quelli dei 150 o con i titoli delle 32 missioni. Il commento che rimanda a `karma_99` sta sempre subito sopra `TRAGUARDI_GENERALI`, in `mappa/cronista.py`: va cercato per nome, perché la F6.2 sta ancora cambiando il file (alla F6.1 erano le righe 3711-3712).* *Nota del 9/10/2026, contati sui file dopo la F6.4: i traguardi sono **156**, 126 in `catalogo.json` (con i tre della F6.2, `sulla_bocca_di_tutti`, `le_malelingue` e `un_gargoyle_a_corte`, quello della F6.3, `skara_brae_ricorda`, e i due della F6.4, `fili_ricuciti` e `un_cuore_grande`) e 30 in `traguardi_generali.json`; le missioni sono **38** (con le sei piccole missioni della F6.4, dall'ordine 115: `colomba_di_cove`, `troppo_tardi`, `fiori_per_beyvin`, `carta_di_nathaniel`, `demone_del_deserto`, `due_sorelle`), 18 principali e 20 secondarie, per 184 passi. `controlla_traguardi.py` dice «tutto torna»: nessun id e nessun titolo dei 246 traguardi di `traguardi_nuovi.json` coincide con quelli dei 156 o con i titoli delle 38 missioni; i suoi conteggi riguardano solo i 246 e non cambiano. Le voci della F6.4 le scrive `mappa/studio/_lavoro/f6/prove/f64/sito/dati_f64.py`.*

*Nota del 9/10/2026, sera (F6.6, le botteghe; `PROGETTO_F6.md` §3.8, D41 a).* Ai 246 si aggiungono **nove traguardi delle botteghe**, nel §7.1: i traguardi nuovi di `traguardi_nuovi.json` diventano **255**. Sei contano acquisti, vendite, notti in locanda e monete date nei dialoghi. I conteggi del §12 e quelli fissi di `mappa/strumenti/controlla_traguardi.py` sono aggiornati, e il controllore dice «tutto torna». Nessun id e nessun titolo dei nove coincide con quelli dei 156 traguardi del catalogo e dei generali, né con i titoli delle 38 missioni. Dove una voce cambia rispetto alla proposta della ricerca (`_lavoro/f6/botteghe.md` §12), la nota dice perché. Le voci le scrive `mappa/studio/_lavoro/f6/prove/f66/traguardi/traguardi_f66.py`. *Correzione del collaudo, la sera stessa:* «Lo sconto dei soci» torna com'è nella proposta e nella D41 (a), il solo bit 7 di Budo; ripete «Collega di gilda» del catalogo, e la D41 (a) lo accetta (la nota della voce dice perché).

---

## 1. Come leggere le tabelle

### 1.1 Colonne

- **segr.**: traguardo segreto (il sito non ne mostra il titolo finché non è sbloccato, come fa oggi `traguardi.js`).
- **esito**:
  - **C**: confermato dalla critica così com'è;
  - **C\***: confermato, con una precisazione della critica già applicata qui (nella nota);
  - **R**: corretto, cioè testo o condizione cambiati rispetto allo studio;
  - **N**: nuovo, proposto dalla critica;
  - **F6.6**: aggiunto nella F6.6, con le botteghe (§7.1);
  - **sospeso**: resta in elenco ma non si pubblica prima di un collaudo o di una taratura.

### 1.2 Tipi di condizione

**Esistenti** (funzione `vero()`, `mappa/cronista.py:234-283`): `flag`, `oggetto`, `oggetti`, `luogo`, `karma_min`, `karma_max`, `compagnia`, `livello`, `veicolo`, `gargoyle`, `quest`, `livello_personaggio`, `pietra_raccolta`, `pietra_posata`, `timer`, `alcol`, `stat`, `non`, `tutte`, `una`.

Forme brevi usate sotto: `flag N/b`, `ogg O` o `ogg O/q`, `oggetti [..] ≥ n`, `luogo x,y,z rR`, `livello z`, `comp N`, `liv_pers N ≥ n`, `karma ≥ n`, `timer i ≥ n`, `alcol ≥ n`, `stat nome ≥ n`, `finale` (= `stat finale ≥ 1`).

**Nuovi** (da aggiungere a `vero()`; tutti valutati in memoria, mai con una query al secondo, come chiede la critica al §L6):

| Tipo | Forma breve | Cosa verifica | Correzioni della critica applicate |
|---|---|---|---|
| `profondita` | `prof Ingresso ≥ z` | dopo una discesa riconosciuta da quell'ingresso (tabella degli ingressi, traduzione `(x & 7) \| (x >> 2 & 0xF8)` di `use_ladder` ed `enter_dungeon`, `u6_usecode.cpp:492-493`, `2553-2554`), il livello più profondo raggiunto senza risalire | la discesa si azzera a ogni caricamento (`caricato`, `cronista.py:357`); tabella estesa alle tre grotte gargoyle (67,42,5 · 188,42,5 · 108,218,5, che portano a z 4) e alle scale 930,210,0 e 73,539,0 (§2.2) |
| `traversata` | `trav A ⇄ B` | una discesa registrata dall'ingresso A si chiude con la risalita in superficie da un ingresso B, o viceversa, senza caricamenti né teletrasporti | nuovo (L3) |
| `punti` | `punti [...] ≥ n` | più punti toccati in momenti diversi, ricordati in memoria (un `tutte` di più `luogo` non è mai vero) | — |
| `quantita` | `qta O ≥ n` | somma delle quantità di un oggetto nella compagnia | |
| `collezione` | `coll O qual [...] ≥ n` | qualità diverse dello stesso oggetto (i libri sono tutti oggetto 151) | — |
| `posseduti` | `poss [...] ≥ n` | oggetti (o coppie oggetto/qualità) posseduti **almeno una volta**, anche se poi consegnati, venduti o consumati | nuovo (§2.13, L2): risolve `oltre_l_arcobaleno` e rende giusti altri cinque |
| `traguardo` | `trag id` | un altro traguardo già sbloccato in questa partita | — |
| `traguardi` | `trag ≥ n` | quanti traguardi sbloccati | — |
| `conteggio` | `cont metrica/k1 ≥ n` | eventi del registro del motore (telemetria) | `k1` può essere un elenco (somma di specie), `metriche` somma più metriche, `distinte` conta le chiavi diverse (§2.9); `incantesimi` conta solo i lanci del giocatore o della compagnia (§2.7); `uccisioni` richiede il contesto d'attacco a pila e considera «in compagnia» l'attore 0 quando la compagnia è a bordo (§2.6) |
| `cavalca` | `cavalca ≥ n` | quanti membri sono a cavallo (obj 431) | serve l'obj di ogni membro in `vivo.json` |
| `sito` | `sito tabella ≥ n` | conteggi dal Quaderno, dalla Mappa e dal diario | file `privato/appunti/appunti.sqlite` (`api.php:13`), Quaderno filtrato con `tipo = 'quaderno'`, lettura al più una volta al minuto; le tabelle non hanno la partita, quindi sono traguardi **di carriera** (§2.11) |
| `carriera` | `carriera ...` | fatti che valgono su tutte le partite: finali in partite diverse | nuovo (L1) |

**Statistiche nuove del cronista** (`stat nome ≥ n`, marcate NUOVA stat): si calcolano in `confronta()` dai campi che già arrivano, e saltano il confronto quando `caricato` è vero (§2.3). Dove serve, ignorano anche i salti di più di 60 minuti di gioco (la stessa soglia di `portale()`).

| Statistica | Regola |
|---|---|
| `miglia_mare`, `miglia_cielo` | distanza con `veicolo` 412/414/415 oppure 423; i passi a piedi escludono già i veicoli (`confronta()`, `cronista.py:385-386`) |
| `minuti_sotto`, `minuti_notte` | minuti di gioco con z 1-4, oppure in superficie fra le 20:00 e le 5:59; esclusi i campioni in cui cambia il contatore del riposo e i salti di oltre 60 minuti (§2.5) |
| `portali_rossi_distinti`, `portali_blu_distinti` | destinazioni diverse in `portale()` (`cronista.py:320`): 21 rosse valide |
| `bordo_mondo` | z 0 con x ≤ 7, x ≥ 1009, y ≤ 6 o y ≥ 1017 |
| `karma_perso`, `karma_calo_max` | somma dei cali, calo più grande fra due campioni, esclusi caricamenti e salti di posizione e tempo |
| `meditazioni` | accensioni 0→1 del bit 0 dei PNG 192-199 ricordate in memoria (l'ottavo altare le spegne tutte: `B093_Honesty.u6s:85-99`) |
| `compagni_diversi` | numeri d'attore diversi passati per `_membri`, Avatar escluso |
| `discese_con_shamino` | ingressi diversi dei sette grandi sotterranei con discesa e Shamino (3) nella compagnia |
| `naufragi` | `veicolo` passa da 412 a 415 senza passare da 0 |
| `quasi_morto` | l'Avatar con 0 < PF ≤ max(3, PFmax/20) |
| `sessione_max`, `notti_reali` | sessione più lunga; sessione attiva alle 3 di notte, ora locale |
| `secondi_totali` | `secondi_di_gioco` più la sessione in corso, aggiornata a ogni giro (§4, `un_fine_settimana`) |
| `specie_abbattute` | chiavi `uccisioni/*` con almeno un caso |
| `giro_mondo` | in mongolfiera, salto di x o di y da un bordo all'altro senza caricamento |

---

## 2. Esplorazione (48)

### 2.1 I sette grandi sotterranei: ingresso e fondo (14)

I livelli intermedi non sono più traguardi: la statistica `prof_<ingresso>` si mostra come barra «2/4» sulle carte d'ingresso e di fondo (critica, §5). Tutti: condizione `prof`, livelli massimi confermati dal riempimento della critica (§1).

| id | titolo | descrizione | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|
| deceit_1 | Il primo inganno | Scendi nel primo livello di Deceit, il sotterraneo dell'Inganno. | no | prof Deceit ≥ 1 | C | |
| deceit_4 | Il cuore dell'Inganno | Tocca il fondo di Deceit, al quarto livello. | no | prof Deceit ≥ 4 | C | |
| despise_1 | Occhi di ghiaccio | Scendi nel primo livello di Despise, il sotterraneo del Disprezzo. | no | prof Despise ≥ 1 | C | Despise ora è in `luoghi.json` (365,266,0) |
| despise_3 | Il fondo del Disprezzo | Raggiungi il terzo livello di Despise, il più profondo. | no | prof Despise ≥ 3 | R | fondo 3 confermato; tolta la frase sulle gallerie che sbucano altrove, che ora anticipa il traguardo `le_vie_del_disprezzo` |
| destard_1 | Nessun vile | Scendi a Destard, il sotterraneo della Viltà. | no | prof Destard ≥ 1 | C | |
| destard_4 | Dove covano i draghi | Raggiungi il quarto livello di Destard, dove i draghi custodiscono le uova. | no | prof Destard ≥ 4 | C\* | spoiler 1 (critica, L4) |
| wrong_1 | Dalla parte del torto | Scendi a Wrong, il sotterraneo dell'Ingiustizia. | no | prof Wrong ≥ 1 | C | |
| wrong_4 | In fondo al torto | Tocca il fondo di Wrong, al quarto livello. | no | prof Wrong ≥ 4 | C | |
| covetous_1 | Occhi avidi | Scendi a Covetous, il sotterraneo della Cupidigia. | no | prof Covetous ≥ 1 | C | |
| covetous_4 | Il fondo della Cupidigia | Tocca il fondo di Covetous, al quarto livello. | no | prof Covetous ≥ 4 | C | |
| shame_1 | Senza vergogna | Scendi a Shame, il sotterraneo del Disonore. | no | prof Shame ≥ 1 | C | |
| shame_4 | Il fondo del Disonore | Tocca il fondo di Shame, al quarto livello. | no | prof Shame ≥ 4 | R | la frase sul marinaio rivelava il segreto `naufrago_del_sottosuolo` |
| hythloth_1 | Sulla soglia di Hythloth | Scendi a Hythloth, il più temuto dei sotterranei. | no | prof Hythloth ≥ 1 | C | |
| hythloth_4 | Alle porte del mondo di sotto | Raggiungi il quarto livello di Hythloth: oltre c'è solo la Terra dei Gargoyle. | no | prof Hythloth ≥ 4 | C\* | spoiler 1 (L4) |

### 2.2 Grotte minori, luoghi nascosti e grandi viaggi (29)

| id | titolo | descrizione | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|
| formicaio_fondo | Nel ventre del formicaio | Scendi fino al quarto livello del Formicaio. | no | prof Formicaio ≥ 4 | C | |
| ciclopi_fondo | L'antro del gigante | Scendi fino al terzo livello della Grotta dei Ciclopi. | no | prof Grotta dei Ciclopi ≥ 3 | C | |
| ragni_fondo | Tra le ragnatele | Scendi fino al secondo livello della Grotta dei Ragni. | no | prof Grotta dei Ragni ≥ 2 | C | |
| bucanieri_fondo | Il bottino nascosto | Scendi fino al quarto livello della Grotta dei Bucanieri. | no | prof Grotta dei Bucanieri ≥ 4 | C | |
| fogne_fondo | Sotto le strade di Britain | Scendi nel secondo livello delle fogne di Britain. | no | prof Fogne di Britain ≥ 2 | C\* | a piedi il fondo è il 2; in scialuppa si arriva al 4 (§2.2 della critica): l'id resta, il testo non dice «fondo» |
| cripte_fondo | Il silenzio delle cripte | Scendi fino al quarto livello delle Cripte di Moonglow. | no | prof Cripte di Moonglow ≥ 4 | C | |
| biblioteca_fondo | Il quarto piano sotterraneo | Scendi fino al quarto livello sotto la Biblioteca del Lycaeum, fra gli scaffali più antichi. | no | prof Biblioteca del Lycaeum ≥ 4 | C | libro 67 a 219,107,4 |
| stonegate_fondo | Le segrete di Stonegate | Scendi fino al quarto livello sotto Stonegate. | no | prof Stonegate ≥ 4 | C | |
| catacombe_sutek | Gli ingegneri di Sutek | Scendi nelle catacombe sotto l'isola di Sutek fino al secondo livello. | no | prof Isola di Sutek ≥ 2 | C | `B030_Sutek.u6s:58` |
| buco_eroi | Il Buco degli Eroi | Entra nel Buco degli Eroi. | no | prof Buco degli Eroi ≥ 1 | C | |
| tre_fiamme | Verità, Amore, Coraggio | Raggiungi le tre fiamme sacre dei Principi: al Lycaeum, a Empath Abbey e a Serpent's Hold. | no | punti [[891,445,0,2],[154,219,0,2],[547,940,0,2]] ≥ 3 | C | `holy_flame`, `u6_usecode.cpp:2974-2985` |
| principi_gargoyle | Controllo, Passione, Diligenza | Scendi nei tre santuari dei principi gargoyle. | no | tutte[prof Santuario del Controllo ≥ 4, prof Santuario della Passione ≥ 4, prof Santuario della Diligenza ≥ 4] | R | i punti z 5 erano gli ingressi; i santuari veri sono a z 4 (`u6_usecode.cpp:2559-2562`); spoiler 1 |
| tomba_dei_re | La Tomba dei Re | Raggiungi la Tomba dei Re, sotto la Terra dei Gargoyle. | no | luogo 127,9,4 r6 | C | spoiler 1 |
| tempio_dei_re | Il Tempio dei Re | Entra nel Tempio dei Re dei gargoyle. | no | luogo 127,80,5 r6 | C | spoiler 1 |
| isola_sutek | L'isola del mago folle | Sbarca sull'isola di Sutek, all'estremo sud. | no | luogo 790,980,0 r12 | C | |
| relitto | Il relitto | Esplora la nave naufragata sulla costa meridionale. | no | luogo 426,934,0 r4 | C | |
| stonegate | La porta di pietra | Raggiungi Stonegate, il maniero dei ciclopi. | no | luogo 607,285,0 r6 | C | |
| danza_fatui | Dove danzano i fuochi fatui | Trova la radura dei fuochi fatui nella Foresta Profonda. | no | luogo 165,277,0 r6 | C | |
| cartografo | Cartografo | Visita venticinque luoghi della mappa. | no | stat luoghi_visitati ≥ 25 | C\* | `luoghi.json` ha 59 voci |
| ogni_angolo | Ogni angolo di Britannia | Visita cinquanta luoghi della mappa. | no | stat luoghi_visitati ≥ 50 | C\* | alta ma possibile: comprende Phoenix (scialuppa), Singolarità (mongolfiera), Spiritualità (Sfera) |
| passi_50000 | Cinquantamila passi | Percorri cinquantamila passi. | no | stat passi ≥ 50000 | C | |
| passi_100000 | Centomila passi | Percorri centomila passi. | no | stat passi ≥ 100000 | C | |
| lupo_di_mare | Lupo di mare | Percorri mille caselle per mare, su nave, scialuppa o zattera. | no | stat miglia_mare ≥ 1000 | C | NUOVA stat |
| re_dei_venti | Il re dei venti | Percorri trecento caselle in mongolfiera. | no | stat miglia_cielo ≥ 300 | C | NUOVA stat |
| talpa | Talpa | Trascorri sotto terra un giorno intero di gioco. | no | stat minuti_sotto ≥ 1440 | C\* | NUOVA stat, esclusi riposi e salti |
| rosa_dei_portali | La rosa dei portali | Raggiungi dodici destinazioni diverse con i portali rossi della Sfera delle Lune. | no | stat portali_rossi_distinti ≥ 12 | C | 21 destinazioni valide |
| otto_lune | Le vie delle lune | Esci da un portale lunare presso sette pietre lunari diverse. | no | stat portali_blu_distinti ≥ 7 | R | correzione presa da `critica_meccaniche.md` (proposta 1): con la formula di Nuvie la pietra dell'Onestà non è mai una destinazione (`get_moonstone(8 − fase)`, `u6_usecode.cpp:2633-2638`; fase 0 fuori tabella, `weather.cpp:71-76`). Soglia 7 finché non si sa dove porta nell'originale un portale con Trammel in fase 0; se porta all'Onestà, si corregge il motore e la soglia torna 8, con il titolo «Otto lune» |
| pendolare_lunare | Pendolare dei portali | Attraversa dieci portali lunari. | no | stat portali_lunari ≥ 10 | C | |
| bordo_del_mondo | Il bordo del mondo | Naviga fino al margine estremo della mappa, dove Phoenix giura che le navi cadono fra le stelle. | sì | stat bordo_mondo ≥ 1 | C | `B083_Phoenix.u6s:28` |

### 2.3 Nuovi dalla critica: le reti dei sotterranei e i mezzi (5)

| id | titolo | descrizione | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|
| dall_ingiustizia_alla_cupidigia | Dall'Ingiustizia alla Cupidigia | Scendi da Wrong e torna in superficie da Covetous, o al contrario. | sì | trav Wrong ⇄ Covetous | N | reti comuni verificate dal riempimento della critica (§1, L3) |
| le_vie_del_disprezzo | Le vie del Disprezzo | Scendi da Despise e torna in superficie dalla Grotta di Heftimus o dal Buco degli Eroi, o al contrario. | sì | trav Despise ⇄ [Grotta di Heftimus, Buco degli Eroi] | N | come sopra |
| remi_nel_buio | Remi nel buio | Naviga in scialuppa sotto terra. | sì | tutte[veicolo 414, una[livello 1, livello 2, livello 3, livello 4]] | N | la scialuppa si trasporta (`use_boat` accetta la raccolta) e naviga dove c'è acqua (`u6_actor.cpp:594-597`): fogne di Britain, via per il covo di Phoenix (L3) |
| ali_sui_gargoyle | Ali sulla Terra dei Gargoyle | Vola in mongolfiera sopra la Terra dei Gargoyle. | sì | tutte[veicolo 423, livello 5] | N | stessa premessa del traguardo esistente `sopra_le_montagne` (flag 200/0) |
| giro_del_mondo | Il giro del mondo | Vola in mongolfiera oltre un bordo della mappa e ricompari dal lato opposto. | sì | stat giro_mondo ≥ 1 | N | sbloccato il 1/12/2026: le 4096 caselle del bordo della superficie sono mare profondo (tessere 252-254) e nessuna e' un confine (`TILEFLAG`, `flags2` 0x0c), nessun oggetto ci sta sopra, e le coordinate si avvolgono (`Map::is_boundary`, `WRAP_COORD`); il cronista lo riconosce da un salto oltre 900 caselle in volo (prova del banco) |

---

## 3. Bestiario (33)

Condizione `cont uccisioni/<obj>`. Conta chi abbatte la compagnia, anche con la magia (serve il contesto d'attacco a pila della telemetria: §2.6 della critica; `critica_telemetria.md`, P3) e con il cannone della nave (attore 0 a bordo = compagnia). Le righe di `actor_tbl` e il numero di uova sono verificati (critica, §1).

| id | titolo | descrizione | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|
| drago_1 | Ammazzadraghi | Abbatti un drago. | no | cont uccisioni/411 ≥ 1 | C | esperienza 73, univoca |
| draghi_10 | Flagello dei draghi | Abbatti dieci draghi. | no | cont uccisioni/411 ≥ 10 | C | |
| draghetti_5 | Piccoli ma cattivi | Abbatti cinque draghetti. | no | cont uccisioni/369 ≥ 5 | C | |
| idra | Una testa alla volta | Abbatti un'idra. | no | cont uccisioni/374 ≥ 1 | C | |
| demone | Esorcista | Abbatti un demone. | no | cont uccisioni/367 ≥ 1 | C | esperienza 55 |
| ciclope | Un occhio solo | Abbatti un ciclope ostile. | no | cont uccisioni/424 ≥ 1 | C | |
| mietitore | Chi semina vento | Abbatti un mietitore, l'albero che uccide. | no | cont uccisioni/347 ≥ 1 | C | esperienza 27 (anche l'Avatar, che non si uccide) |
| osservatore | Occhio non vede | Abbatti un osservatore, e preparati allo sciame che ne esce. | no | cont uccisioni/355 ≥ 1 | C | insetti alla morte, `actor.lua:1190-1192` |
| senzatesta | Chi ha perso la testa | Abbatti un senzatesta. | no | cont uccisioni/370 ≥ 1 | C | |
| troll_3 | Pedaggio non pagato | Abbatti tre troll. | no | cont uccisioni/371 ≥ 3 | C | |
| non_morti_10 | Riposate in pace | Rimanda nella tomba dieci non morti, fra scheletri e fantasmi. | no | cont uccisioni/[368, 352] ≥ 10 | C\* | `k1` come elenco (§2.9) |
| gargoyle_20 | Il prezzo della guerra | Abbatti venti gargoyle, con le ali o senza. Ne valeva la pena? | sì | cont uccisioni/[362, 363] ≥ 20 | C\* | conta anche i gargoyle con nome (Beh Lem 363, Sin'Vraal 362, 165-177) |
| serpente_marino | Leviatano | Abbatti un serpente marino. | no | cont uccisioni/346 ≥ 1 | R | col cannone l'uccisione va all'attore 0 (`actor.lua:977`, `1398`): conta come compagnia |
| calamaro | Inchiostro nero | Abbatti un calamaro gigante. | no | cont uccisioni/345 ≥ 1 | R | come sopra, regola dell'attore 0 |
| serpente_argento | Il richiamo spezzato | Abbatti un serpente d'argento. | no | cont uccisioni/413 ≥ 1 | C | esperienza 91; il corno ne evoca tre (`usecode.lua:41-65`): vedi «aiuti» nel progetto |
| corpser | Radici maligne | Abbatti un corpser. | no | cont uccisioni/357 ≥ 1 | C | |
| melme_20 | Divide et impera | Abbatti venti melme: ogni colpo che non le finisce le moltiplica. | no | cont uccisioni/375 ≥ 20 | C | divisione, `actor.lua:1111-1113` |
| lumaca_acida | Acido sulla lama | Abbatti una lumaca acida prima che ti sciolga l'equipaggiamento. | no | cont uccisioni/364 ≥ 1 | C | |
| ragni_10 | Aracnofobia | Abbatti dieci ragni giganti. | no | cont uccisioni/361 ≥ 10 | C | |
| scorpione | Pungiglione | Abbatti uno scorpione gigante. | no | cont uccisioni/426 ≥ 1 | C | |
| formiche_25 | Disinfestazione | Abbatti venticinque formiche giganti. | no | cont uccisioni/427 ≥ 25 | C | |
| alligatore | Borsa di coccodrillo | Abbatti un alligatore. | no | cont uccisioni/429 ≥ 1 | C | esperienza 19 |
| mongbat | Né pipistrello né scimmia | Abbatti un mongbat. | no | cont uccisioni/372 ≥ 1 | C | esperienza 28 |
| gremlin | Giù le mani dal cibo | Abbatti un gremlin prima che ti svuoti la dispensa. | no | cont uccisioni/353 ≥ 1 | C | |
| ratti_20 | Il pifferaio | Abbatti venti ratti giganti. | no | cont uccisioni/342 ≥ 20 | C | |
| mimic | Il forziere che morde | Scopri a tue spese che non tutti i forzieri sono forzieri. | sì | cont uccisioni/98 ≥ 1 | C | esperienza 22, uovo malvagio |
| pirati_10 | Abbasso la bandiera nera | Abbatti dieci spadaccini. | no | cont uccisioni/377 ≥ 10 | C | |
| maghi_3 | Duello di maghi | Abbatti tre maghi malvagi. | no | cont uccisioni/378 ≥ 3 | C | |
| fuoco_fatuo | Luce spenta | Spegni un fuoco fatuo. | sì | cont uccisioni/373 ≥ 1 | C | |
| cacciatore | Cacciatore | Abbatti cinque cervi per la dispensa. | no | cont uccisioni/350 ≥ 5 | C | |
| tacche_100 | Cento tacche sulla spada | Abbatti cento creature. | no | cont uccisioni/tot ≥ 100 | C | |
| tacche_500 | Leggenda di battaglia | Abbatti cinquecento creature. | no | cont uccisioni/tot ≥ 500 | C | come sopra |
| bestiario_completo | Il bestiario di Britannia | Abbatti almeno una creatura di venticinque specie diverse. | no | stat specie_abbattute ≥ 25 | C\* | le uova generano 50 specie, 41 ostili |

---

## 4. Magia (27)

Gli incantesimi sono oggetti 58 con qualità `(cerchio − 1) · 16 + (n − 1)` (`magic.lua:81`). **Precisazione dalla critica della telemetria (P28):** un oggetto 58 nell'inventario non è ancora un incantesimo nel libro, perché quelli comprati arrivano nell'inventario principale. Finché `vivo.json` non porta il campo `libro`, i testi dicono «procurati» e «possiedi», non «scrivi nel libro».

| id | titolo | descrizione | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|
| primo_incantesimo | Le prime parole di potere | Procurati il tuo primo incantesimo. | no | ogg 58 | C\* | testo adattato (P28) |
| cerchio_1 | In Lor | Completa il Primo Cerchio: i nove incantesimi che i maghi insegnano. | no | tutte[ogg 58/0, 58/1, 58/2, 58/3, 58/4, 58/5, 58/6, 58/8, 58/9] | C | Aiuto (7) escluso: nessuno lo vende |
| cerchio_2 | Ex Por | Completa il Secondo Cerchio. | no | tutte[ogg 58/16 … 58/25] | C | |
| cerchio_3 | Por Flam | Completa il Terzo Cerchio. | no | tutte[ogg 58/32 … 58/41] | C | |
| cerchio_4 | Vas Mani | Completa il Quarto Cerchio. | no | tutte[ogg 58/48 … 58/57] | C | |
| cerchio_5 | Ort Grav | Completa il Quinto Cerchio. | no | tutte[ogg 58/64 … 58/73] | C | |
| cerchio_6 | In Quas Xen | Completa il Sesto Cerchio. | no | tutte[ogg 58/80 … 58/89] | C | |
| cerchio_7 | Vas Ort Grav | Completa il Settimo Cerchio. | no | tutte[ogg 58/96 … 58/105] | C | |
| cerchio_8 | Vas Corp | Completa l'Ottavo Cerchio, fino all'ultima parola. | no | tutte[ogg 58/112 … 58/121] | C | |
| ottanta_parole | Ottanta parole di potere | Possiedi tutti gli ottanta incantesimi di Britannia, anche quelli che nessuno vende. | sì | tutte[i dieci di ogni cerchio] | C | |
| kal_lor | Kal Lor | Impara Aiuto, uno dei due incantesimi che nessun mago vende. | sì | ogg 58/7 | C | solo nel libro del castello (300,367,0): prenderlo è un furto. L'altro che nessuno vende è Armageddon (58/112), che regala il fuoco fatuo (`B102_Wisp.u6s:56`): testo corretto l'8/10/2026 (F6.0), riscontrato sulle tabelle dei quattro maghi (Xiao, Nicodemus, Horance, Rudyom), dove mancano solo il 7 e il 112 |
| vas_lor | Vas Lor | Lancia Grande luce. | no | timer 0 ≥ 101 | C | Luce mette 100, Grande luce 255 |
| quas_lor | Quas Lor | Lancia Infravisione. | no | timer 1 ≥ 1 | C | |
| an_ort | An Ort | Lancia Nega magia. | no | timer 13 ≥ 2 | R | il mantello di tempesta riporta il timer a 1 al turno dopo (`actor.lua:2073-2075`): tolto dal testo |
| otto_reagenti | Otto reagenti | Porta con te tutti e otto i reagenti. | no | oggetti [65 … 72] ≥ 8 | C | |
| bisaccia_del_mago | La bisaccia del mago | Porta con te venti dosi di ognuno degli otto reagenti. | no | tutte[qta 65 ≥ 20, …, qta 72 ≥ 20] | C | |
| fulmini_e_fiamme | Fulmini e fiamme | Possiedi sia una bacchetta del fulmine sia una bacchetta del fuoco. | no | tutte[ogg 79, ogg 80] | C | 11 e 8 esemplari |
| incantesimi_100 | Cento incantesimi | Lancia cento incantesimi. | no | cont incantesimi/tot ≥ 100 | C\* | solo lanci della compagnia |
| incantesimi_500 | Arcimago | Lancia cinquecento incantesimi. | no | cont incantesimi/tot ≥ 500 | C\* | come sopra |
| la_fine_del_mondo | La fine del mondo | Lancia Armageddon. Sopravvivono solo chi lo lancia e Lord British: fallo su un salvataggio di cui puoi fare a meno. | sì | cont incantesimi/112 ≥ 1 | R | il testo dello studio faceva credere a un'aggiunta nostra ciò che l'originale già prevede (`armageddon.lua:3-12`; `tools/README.md`, «Correzioni (F3)») |
| kal_xen_corp | Kal Xen Corp | Evoca un demone. | no | cont incantesimi/119 ≥ 1 | C\* | solo lanci della compagnia |
| due_gocce | Due gocce d'acqua | Lancia Clonazione. | no | cont incantesimi/81 ≥ 1 | C\* | come sopra |
| por_ort_wis | Por Ort Wis | Lancia Occhio del mago. | no | cont incantesimi/105 ≥ 1 | C\* | come sopra |
| non_ancora | Non è ancora il momento | Riporta in vita un compagno caduto, con la magia o da un guaritore. | no | una[cont incantesimi/117 ≥ 1, cont resurrezioni/guaritore ≥ 1] | R | `Actor::resurrect` scatta anche alla morte dell'Avatar e con Aiuto: si contano solo Resurrezione (117) e il guaritore (`U6OP_RESURRECT`, `converse_interpret.cpp:707`) |
| mani_di_velluto | Mani di velluto | Lancia Borseggio, e pagane il prezzo in karma. | sì | cont incantesimi/70 ≥ 1 | C\* | −5 karma, `pickpocket.lua:20` |
| sguardo_dall_alto | Uno sguardo dall'alto | Usa una gemma per vedere i dintorni dall'alto. | no | cont curiosita/sguardo_gemma ≥ 1 | C | la gemma si consuma |
| arcobaleno | Arcobaleno in bottiglia | Bevi pozioni di tutti e otto i colori. | no | cont pozioni distinte ≥ 8 | R | evento emesso prima dello `switch` di `use_potion` (`u6_usecode.cpp:1610-1613`): la riga 1654 citata dallo studio è il ramo `default`, mai eseguito |

---

## 5. Incontri (28)

Tutti **confermati**: le 88 righe `SETF` del bit 0 citate sono esatte (critica, §1). Un PNG ucciso prima di averlo conosciuto rende irraggiungibile il traguardo del suo gruppo: la pagina lo dice.

| id | titolo | descrizione | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|
| gente_di_minoc | La città degli artigiani | Fai conoscenza con la gente di Minoc: Isabella, Selganor, Tara, Gwenno, Julia, Michelle, Aaron, Dale, James, Trebor, Troy e Doris. | no | tutte[flag 63/0 … 74/0] | C | |
| gente_di_trinsic | All'ombra delle mura | Fai conoscenza con la gente di Trinsic: Sandy, Lord Whitsaber, Lawrence, Harold, Brandon, Immanuelle e Tobatha. | no | tutte[flag 75/0 … 81/0] | C | |
| gente_di_skara_brae | L'isola dei maghi | Fai conoscenza con la gente di Skara Brae: Trenton, Gideon, Stivius, Marta, Yorl, Dezana e Marney. | no | tutte[flag 82/0 … 87/0, 89/0] | C | |
| gente_di_magincia | Umili e fieri | Fai conoscenza con la gente di New Magincia: Antonio, William, Conor, Charlotte, Dunbar, Katrina e Aurendir. | no | tutte[flag 92/0 … 98/0] | C | |
| gente_di_yew | Tra le querce di Yew | Fai conoscenza con la gente di Yew e della sua foresta: Ben il taglialegna, Le'nard, Andrea, Utomo, Nicodemus, Lenora, Boskin, Pridgarm e Jaana. | no | tutte[flag 54/0 … 62/0] | C | |
| gente_del_covo | Filibustieri | Fai conoscenza con la gente di Buccaneer's Den: Budo, Homer, Johann, Shawn, Petroph, Enrik e Fentrissa. | no | tutte[flag 115/0 … 121/0] | C | |
| gente_di_serpents_hold | La guarnigione | Fai conoscenza con la gente di Serpent's Hold: Gherick, Shubin, Amanda, Caradon, Morchella, de Hugh, Loubet, Koranada, Simon, Tessa, Seggallion e Sentri. | no | tutte[flag 152/0 … 162/0, 186/0] | C | |
| gente_dell_abbazia | I custodi dell'Amore | Fai conoscenza con chi vive attorno a Empath Abbey: Glen, Sylaina, Stephanie, Faren, Zeke, Eckhart, Mole e Sionnach. | no | tutte[flag 146/0 … 151/0, 178/0, 179/0] | C | |
| banchine_di_jhelom | Le banchine di Jhelom | Completa la conoscenza di Jhelom con Arvin, Martin e Peer. | no | tutte[flag 51/0, 52/0, 53/0] | C | |
| due_carovane | Due carovane sulla Via del Re | Conosci entrambe le bande di zingari: Zoltan, Karina, Kador e Blaine vicino a Yew, Arturos, Andreas e Wanda vicino a Trinsic. | no | tutte[flag 133/0, 134/0, 135/0, 137/0, 138/0, 139/0, 140/0] | C\* | Taynith (136) resta fuori: ha già `veggente_zingara` |
| capitana_thechu | La capitana della Thechu Nera | Trova Phoenix nel suo nascondiglio sotterraneo e fatti dire il suo nome. | sì | flag 182/0 | C\* | ci si arriva in scialuppa (critica, §2.2) |
| il_custode | Il Custode | Parla con il Custode della Sala della Conoscenza. | no | flag 166/0 | C | |
| naufrago_del_sottosuolo | Il naufrago del sottosuolo | Trova Ybarra, marinaio dell'Impero perduto nelle viscere della terra. | sì | flag 185/0 | C | |
| alla_gogna | Una prospettiva diversa | Chiacchiera con Sinjen, che si è fatto mettere alla gogna di sua volontà. | no | flag 181/0 | C | |
| mandrake | Più alto, più bello, più rumoroso | Presentati a Mandrake, il bardo di Paws. | no | flag 180/0 | C | |
| linda | Non di sola carne | Conosci Linda, che coltiva grano a nord di Britain. | no | flag 187/0 | C\* | «a nord di Britain» invece di «vicino a Britain» (333,323) |
| rudyom | Il mago di Cove | Presentati a Rudyom, il mago di Cove. | no | flag 128/0 | C | |
| sutek_il_pazzo | Sutek il Pazzo | Disturba le meditazioni di Sutek e fatti dire il suo nome. | no | flag 129/0 | C | |
| otto_compagni | Gli otto compagni | Ritrova tutti gli otto compagni della Ricerca dell'Avatar: oltre a Iolo, Shamino e Dupre, anche Geoffrey, Mariah, Jaana, Julia e Katrina. | no | tutte[flag 7/0, 33/0, 62/0, 67/0, 97/0] | C | |
| vecchia_compagnia | La vecchia compagnia | Viaggia con Iolo, Shamino, Dupre, Jaana, Julia e Katrina, tutti insieme. | no | tutte[comp 2, comp 3, comp 4, comp 62, comp 67, comp 97] | C | |
| guerrieri_del_destino | Guerrieri del Destino | Riunisci nella compagnia Gwenno, Sentri e Gorn, che ti accolgono come un vecchio amico. | no | tutte[comp 66, comp 186, comp 131] | C | |
| tutti_per_uno | Tutti per uno | Accogli nella compagnia, almeno una volta, ognuno dei quindici compagni possibili. | no | stat compagni_diversi ≥ 15 | C | 12 `JOIN` più Dupre, Shamino e Iolo |
| di_casa_a_origin | Di casa a Origin | Conosci Dr. Cat, Chuckles e Monsieur Loubet: i fan li riconoscono come omaggi a chi creò Ultima. | sì | tutte[flag 110/0, 10/0, 158/0] | C | |
| gargoyle_in_britannia | Un gargoyle in Britannia | Porta Beh Lem sotto il cielo di Britannia. | no | tutte[comp 164, livello 0] | C | |
| l_ambasciatore | L'ambasciatore | Accompagna Beh Lem al cospetto di Lord British. | sì | tutte[comp 164, luogo 307,350,0 r5] | C | |
| topo_tra_i_gargoyle | Un topo tra i gargoyle | Porta Sherry nella Terra dei Gargoyle. | sì | tutte[comp 9, livello 5] | C | |
| strana_coppia | La strana coppia | Viaggia con Sherry e Beh Lem nella stessa compagnia. | no | tutte[comp 9, comp 164] | C | |
| censimento | Il censimento di Britannia | Conosci centocinquanta abitanti di Britannia. | no | stat png_conosciuti ≥ 150 | C | 181 PNG con nome e bit 0 accendibile |

---

## 6. Virtù e karma (13)

Il karma iniziale è 81 nel salvataggio fornito e 75 nella partita nuova di Nuvie (`critica_meccaniche.md`, L2); si ferma a 99 (`player.cpp:241`, `init.lua:245-250`).

| id | titolo | descrizione | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|
| passo_falso | Un passo falso | Lascia scendere il karma sotto 60. | sì | karma ≤ 59 | C | |
| cammino_incerto | Cammino incerto | Lascia scendere il karma sotto 40. | sì | karma ≤ 39 | C | |
| redenzione | Redenzione | Dopo che il karma è sceso sotto 40, riportalo al massimo. | sì | tutte[trag cammino_incerto, karma ≥ 99] | R | il testo dello studio fissava il genere dell'Avatar |
| macchia_sull_anima | Una macchia sull'anima | Perdi dieci punti di karma in un colpo solo. | sì | stat karma_calo_max ≥ 10 | C\* | esclusi caricamenti e salti di tempo |
| sentiero_luminoso | Sentiero luminoso | Medita a quattro santuari diversi. | no | stat meditazioni ≥ 4 | R | «cento punti guadagnati» era impossibile per chi non perde karma (tetto a 99); scelta la variante delle meditazioni; sta fra `prima_meditazione` (1) e `pellegrino` (8) |
| mani_lunghe | Mani lunghe | Prendi qualcosa che non ti appartiene. | sì | cont furti ≥ 1 | C | −1 karma solo in superficie |
| al_ladro | Al ladro! | Fatti cogliere sul fatto mentre rubi. | sì | cont colto ≥ 1 | C | |
| sette_anni | Sette anni di sfortuna | Rompi uno specchio. | sì | cont curiosita/specchio_rotto ≥ 1 | C | −10 karma, `actor.lua:1142-1143` |
| niente_patti | Niente patti coi ladri | Rifiuta l'accordo che Boskin ti propone dalla sua cella. | sì | flag 60/1 | C | `A060_Boskin.u6s:112` |
| parola_non_data | Parola non data | Prendi da Homer l'ultimo pezzo di mappa e rifiutati di promettergli il mantello. | sì | flag 116/1 | C | si spegne al dialogo successivo, ma il cronista lo vede prima |
| niente_accordo | Nessun accordo col pirata | Rifiuta subito l'affare che ti propone Homer. | sì | flag 116/2 | C | come sopra |
| otto_parole | Le otto parole | Pronuncia il mantra giusto davanti a ognuno degli otto campi di forza dei santuari. | no | cont usi/campo_runa, distinte (le rune) ≥ 8 | C | «Done!» in `use_rune`, `u6_usecode.cpp:711-760` |
| mai_piu | Mai più | Perdi un compagno in battaglia. | sì | cont cadute ≥ 1 | C | in T0 c'è anche l'euristica del karma −5 (`critica_telemetria.md`, P20) |

---

## 7. Economia e tesori (21)

| id | titolo | descrizione | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|
| mille_monete | Mille monete | Porta con te mille monete d'oro. | no | qta 88 ≥ 1000 | C | 110 all'inizio |
| uno_zaino_d_oro | Uno zaino d'oro | Porta con te cinquemila monete d'oro. | no | qta 88 ≥ 5000 | R | era `ricco_sfondato`: aggettivo al maschile riferito al giocatore |
| febbre_dell_oro | Febbre dell'oro | Accumula cinquanta pepite d'oro. | no | qta 89 ≥ 50 | C | 12 all'inizio |
| scrigno_di_gemme | Lo scrigno delle gemme | Accumula venti gemme. | no | qta 77 ≥ 20 | C\* | 28 sulla mappa, 15 nei contenitori, 2 nelle uova, fino a 20 da Lord British |
| una_flotta | Una flotta tutta tua | Possiedi gli atti di proprietà di due imbarcazioni. | no | qta 149 ≥ 2 | C | |
| il_cliente_migliore | Il cliente migliore | Spendi, in tutto, cinquemila monete nelle botteghe di Britannia. | no | cont oro/speso ≥ 5000 | R | la statistica dello studio contava ogni calo di monete (posate, date, portate via da un compagno); ora si conta la spesa alla fonte, cioè il `DELETE` di oro nei dialoghi con la quantità effettiva (`critica_telemetria.md`, P5) |
| arsenale | Arsenale ambulante | Possiedi, anche non tutti insieme, quindici tipi diversi di arma. | no | poss [33, 34, …, 50, 54] ≥ 15 | C\* | semantica «almeno una volta» |
| guardaroba | Guardaroba da battaglia | Possiedi, anche non tutti insieme, diciotto tipi diversi di elmo, scudo e armatura. | no | poss [1, 2, …, 23] ≥ 18 | C\* | come sopra |
| panoplia_incantata | La panoplia incantata | Possiedi elmo, scudo e armatura magici. | no | tutte[ogg 8, ogg 16, ogg 23] | C | |
| tre_anelli | Tre anelli | Possiedi l'anello protettivo, quello rigenerante e quello dell'invisibilità. | no | oggetti [256, 257, 258] ≥ 3 | C | |
| arco_incantato | L'arco incantato | Procurati un arco magico. | no | ogg 54 | C | 6 esemplari, tutti sotto terra |
| mantello_di_tempesta | Il mantello di tempesta | Procurati un mantello di tempesta. | no | ogg 81 | C\* | gli esemplari sono tre (233,131,0; 156,213,4; nel cadavere a 180,211,4) |

### 7.1 Le botteghe (9)

*Aggiunti il 9/10/2026, nella F6.6* (`PROGETTO_F6.md` §3.8, D41 a; la proposta è in `_lavoro/f6/botteghe.md` §12, i personaggi che commerciano al §6).

- **Sei contano acquisti, vendite, notti in locanda e monete date nei dialoghi**: lo sa il registro del motore (eventi `scambio` e `locanda`, `TELEMETRIA.md` §3).
- **Le regole del cubo** sono in `METRICHE.md` §3.3 e §4.
  - Un **acquisto** è un oggetto che entra nella compagnia subito dopo un pagamento allo stesso personaggio, cioè il `DELETE` dell'oro seguito dal `NEW` della merce (`mappa/aggregati.py:435-472`, `scambio()`).
  - Una **vendita** è il contrario: l'oggetto esce, poi le monete entrano.
  - `oro_speso` somma le monete (`aggregati.py:85`); `locande` conta le notti (`aggregati.py:390-391`; l'evento lo scrive `U6OP_SLEEP`, `scummvm-it/engines/ultima/nuvie/core/converse_interpret.cpp:569-575`).
  - La condizione sceglie il personaggio con `k1`, non la merce (`aggregati.py:1555-1580`).
- **Tre non contano scambi**: i bit di dialogo (Budo e i bottegai di Britain) e gli atti delle navi nell'inventario.
- **Il cronista non cambia**: i tipi sono quelli che valuta già (`conteggio`, `tutte`, `flag`, `quantita`).
- **Le condizioni `conteggio` sono provate sui listati di oggi.** `mappa/studio/_lavoro/f6/prove/f66/traguardi/verifica_condizioni.py` fa girare con l'interprete del progetto (`tools/u6interp.py`) il listato di ogni personaggio nominato, trasforma `DELETE`, `NEW`, `GIVE` e `SLEEP` negli eventi che scrive ScummVM e li passa a `aggregati.contributi()`, la funzione del cronista. Da ognuno esce la riga chiesta (32 personaggi con la loro metrica, su 32; erano 33 con Budo, finché «Lo sconto dei soci» chiedeva un acquisto), e nessun pagamento resta senza la sua merce. Le righe dei listati citate qui sotto sono quelle che lo script stampa (`esito_verifica.txt`, accanto).

| id | titolo | descrizione | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|
| ogni_armaiolo | Cliente di ogni armaiolo | Compra qualcosa da ognuno dei sette armaioli di Britannia: Max a Britain, Nomaan a Jhelom, Utomo a Yew, James a Minoc, Brandon a Trinsic, Enrik a Buccaneer's Den e Gherick a Serpent's Hold. | no | tutte[cont acquisti/18, /44, /57, /71, /79, /120, /152 ≥ 1] | F6.6 | la merce nasce a `src/converse/A018_Max.u6s:317`, `mod/converse/A044_Nomaan.u6s:388` e `473`, `src/converse/A057_Utomo.u6s:383`, `A071_James.u6s:325`, `A079_Brandon.u6s:341`, `B021_Enrik.u6s:333`, `B053_Gherick.u6s:384` |
| ogni_taverna | Un boccale in ogni taverna | Compra da bere o da mangiare in ognuna delle nove taverne di Britannia: da Anya a Britain, Rob a Moonglow, Arvin a Jhelom, Andrea a Yew, Lawrence a Trinsic, Dunbar a New Magincia, Dr. Cat a Paws, Shawn a Buccaneer's Den e Amanda a Serpent's Hold. | no | tutte[cont acquisti/15, /38, /51, /56, /77, /96, /110, /118, /154 ≥ 1] | F6.6 | vale qualunque cosa comprata all'oste, anche il cibo; la merce nasce a `mod/converse/A015_Anya.u6s:276`, `src/converse/A038_Rob.u6s:130`, `A051_Arvin.u6s:134`, `mod/converse/A056_Andrea.u6s:232`, `src/converse/A077_Lawrence.u6s:121`, `A096_Dunbar.u6s:138`, `B011_Dr__Cat.u6s:218`, `B019_Shawn.u6s:116`, `mod/converse/B055_Amanda.u6s:139` (e in altre due righe ciascuno). Il bancone di Dr Cat è chiuso quando Taynith gli sta vicina (`PROGETTO_F6.md` §3.8) |
| quattro_maestri | Quattro maestri di magia | Compra qualcosa, un incantesimo o dei reagenti, da ognuno dei quattro maghi che vendono incantesimi: Xiao alle Cripte, a nord del Lycaeum, Nicodemus vicino a Despise, Horance a Skara Brae e Rudyom a Cove. | no | tutte[cont acquisti/36, /58, /88, /128 ≥ 1] | F6.6 | titolo cambiato rispetto alla proposta («Allievo di quattro maestri»): la condizione vede il personaggio e non la merce, quindi bastano anche i reagenti, e il titolo non deve promettere un incantesimo imparato. Incantesimi, reagenti e libro a `src/converse/A036_Xiao.u6s:234`, `327`, `408`; `A058_Nicodemus.u6s:207`, `289`, `370`, `439` (il bastone); `A088_Horance.u6s:388`, `472`, `557`; `B029_Rudyom.u6s:189`, `275`, `361` |
| ogni_locanda | Un letto in ogni locanda | Passa una notte in ognuna delle sei locande di Britannia: da Peyton a Britain, Martin a Jhelom, Doris a Minoc, Gideon a Skara Brae, Timothy a Paws e Petroph a Buccaneer's Den. | no | tutte[cont locande/17, /52, /74, /83, /109, /119 ≥ 1] | F6.6 | due cambi rispetto alla proposta. La metrica è `locande`, la notte, e non `oro_speso`, il pagamento: in tutte e sei il letto viene subito dopo il pagamento, ma la notte è ciò che il titolo dice. Il titolo era «Un letto in ogni città», e non tutte le città hanno una locanda. `SLEEP` a `src/converse/A017_Peyton.u6s:69`, `A052_Martin.u6s:71`, `A074_Doris.u6s:155`, `mod/converse/A083_Gideon.u6s:304`, `src/converse/B010_Timothy.u6s:75`, `B020_Petroph.u6s:62` |
| mecenate | Mecenate di strada | Dona, in tutto, cento monete a chi te le chiede per strada: al bardo Mandrake, al mendicante Finn e a Kador, il cane con la ciotola. | no | cont oro_speso/[180, 163, 135] ≥ 100 | F6.6 | le tre offerte libere, a «Quanto gli date?» (`traduzione/dialoghi.po:37889-37890`, `45086-45087`, `50155-50156`; `src/converse/B081_Mandrake.u6s:206`, `257`; `B064_Finn.u6s:123`; `B036_Kador.u6s:105`). Le monete che il personaggio si mette in tasca subito dopo (`NEW d3:235`) non sono un incasso. Titolo cambiato rispetto alla proposta («Mecenate»): il catalogo ha già «Mecenate degli zingari» (`mecenate_zingari`, Zoltan) |
| mercante_di_lana | Mercante di lana | Vendi dieci balle di lana a chi la fila o la tesse: Fyodor a Britain, Charlotte a New Magincia e Arbeth a Paws. | sì | cont vendite/[20, 95, 103] ≥ 10 | F6.6 | spoiler 2: è un giro di denaro, e i giri si vedono solo con «Tutto» (D39 a). La lana si compra a 5 da Aurendir e da Dorin e si rivende a 8 o a 10 (`botteghe.md` §7.1). Una balla per vendita, e i tre comprano solo lana: `src/converse/A020_Fyodor.u6s:284-285`, `mod/converse/A095_Charlotte.u6s:209-210` (dalla F6.5 da chiunque nella compagnia), `mod/converse/B004_Arbeth.u6s:347-348` |
| socio_della_gilda | Lo sconto dei soci | Entra nella gilda dei ladri e compra qualcosa da Budo con lo sconto dei soci. | no | tutte[flag 115/7, cont acquisti/115 ≥ 1] | F6.6 | dall'audit del 15/12/2026 chiede anche un acquisto da Budo (gruppo 5): prima la condizione era il solo bit 7, uguale a «Collega di gilda» del catalogo, e i due traguardi scattavano insieme (il visibile svelava il segreto); l'acquisto può essere anche di prima dell'ingresso nella gilda. In origine: com'è nella proposta e nella D41 (a). Il bit lo accende Budo quando ti accoglie nella gilda (`src/converse/B016_Budo.u6s:92`), subito dopo aver promesso «il consueto sconto per i membri su tutte le merci» (`:89`; `traduzione/dialoghi.po:33141-33142`); con il bit copia sui prezzi di `L013` quelli scontati di `L014`, per tutte e otto le merci (`:196-213`; le tabelle a `:328-331`). È la condizione di `collega_di_gilda` del catalogo («Collega di gilda», segreto) e del passo `gilda_ladri/membro`: i due traguardi scattano insieme, e la D41 (a) accetta la ripetizione. *Correzione del collaudo (9/10/2026, sera):* la prima stesura chiedeva anche un acquisto da Budo, per non ripetere `collega_di_gilda`, e valeva solo in ScummVM; ma la metrica `acquisti` non distingue il prezzo scontato e `tutte` non guarda l'ordine, quindi una compera a prezzo pieno fatta prima di entrare nella gilda lo faceva scattare lo stesso, insieme a `collega_di_gilda`, con un titolo che prometteva uno sconto mai avuto. Spoiler 1, come il passo `gilda_ladri/membro` |
| mercato_di_britain | Il mercato di Britain | Fai conoscenza con i tredici bottegai di Britain, dalla taverna di Anya alla zecca di Terri. | no | tutte[flag 15/0, 16/0, 17/0, 18/0, 20/0, 22/0, 23/0, 25/0, 26/0, 27/0, 28/0, 29/0, 30/0] | F6.6 | chi a Britain vende o compra (`botteghe.md` §6): Anya, Gwenneth, Peyton, Max, Fyodor, Efram, Rufus, Cullen, Tiberius, Wilbur, Arty, Lynn e Terri. Restano fuori Finn e Mandrake, che chiedono solo offerte; Finn il bit 0 non lo accende mai (`mappa/ricerca/revisione.md:283`). Il bit 0 lo accendono `mod/converse/A015_Anya.u6s:172`, `src/converse/A016_Gwenneth.u6s:12`, `A017_Peyton.u6s:19`, `A018_Max.u6s:13`, `A020_Fyodor.u6s:27`, `A022_Efram.u6s:25`, `A023_Rufus.u6s:35`, `mod/converse/A025_Cullen.u6s:27`, `mod/converse/A026_Tiberius.u6s:76`, `src/converse/A027_Wilbur.u6s:13`, `A028_Arty.u6s:13`, `A029_Lynn.u6s:14`, `A030_Terri.u6s:130`. È una parte di `volti_di_britain` del catalogo, che chiede tutti gli abitanti (14-31) |
| flotta_di_britannia | La flotta di Britannia | Possiedi gli atti di proprietà di quattro imbarcazioni. | no | qta 149 ≥ 4 | F6.6 | il passo dopo `una_flotta` (due atti). I quattro maestri d'ascia, Arty, Peer, Trebor e Fentrissa, hanno due navi e due scialuppe ciascuno (`botteghe.md` §6). Gli atti non si impilano, e `quantita` conta un pezzo per atto (`mappa/telemetria.py:211-229`) |

---

## 8. Vita quotidiana (21)

| id | titolo | descrizione | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|
| latte_appena_munto | Latte appena munto | Riempi un secchio mungendo una mucca. | no | cont curiosita/latte ≥ 1 | R | il possesso di un secchio di latte (6 sulla mappa) lo sbloccava anche senza mungere |
| burro_fatto_in_casa | Burro fatto in casa | Trasforma il latte in burro con la zangola. | no | cont curiosita/burro ≥ 1 | C | zangole a 361,593 e 366,606 |
| dolce_come_il_miele | Dolce come il miele | Riempi un vasetto a un alveare. | no | cont curiosita/miele ≥ 1 | C | |
| acqua_di_pozzo | Acqua di pozzo | Attingi acqua da un pozzo con un secchio. | no | cont curiosita/acqua ≥ 1 | C | 9 pozzi |
| pescatore | Pescatore | Procurati una canna da pesca e un pesce. | no | tutte[ogg 264, ogg 265] | C | |
| buona_pesca | Buona pesca | Pesca dieci pesci. | no | cont curiosita/pesce ≥ 10 | C | pesce al 21% |
| buongustaio | Il buongustaio | Assaggia, o almeno porta con te una volta, sedici cibi diversi. | no | poss [96, 115, 116, 117, 128, 129, 130, 131, 132, 210, 209, 95, 133, 67, 135, 184, 417, 265] ≥ 16 | C\* | semantica «almeno una volta» |
| buona_forchetta | Buona forchetta | Mangia o bevi cinquanta volte. | no | cont metriche [pasti, bevute] ≥ 50 | C\* | somma di due metriche (§2.9) |
| re_dell_osteria | Il re dell'osteria | Bevi otto bicchieri senza smaltire la sbornia. | no | alcol ≥ 8 | C | |
| notti_all_addiaccio | Notti all'addiaccio | Accampati dieci volte. | no | stat riposi ≥ 10 | C | |
| figlio_della_strada | Figlio della strada | Accampati cinquanta volte. | no | stat riposi ≥ 50 | C | |
| menestrello | Menestrello | Suona uno strumento. | no | cont curiosita/strumento ≥ 1 | C | |
| orchestra_da_viaggio | Orchestra da viaggio | Porta con te flauto di Pan, liuto e xilofono. | no | poss [153, 158, 296] ≥ 3 | R | l'arpa pesa 255 e non si raccoglie (`obj_manager.cpp:839-853`) e nessuno la vende: impossibile |
| in_sella | In sella! | Monta a cavallo. | no | cavalca ≥ 1 | C | obj 431, `u6_usecode.cpp:2283-2288` |
| la_cavalleria | La cavalleria | Metti a cavallo almeno quattro membri della compagnia. | no | cavalca ≥ 4 | C | 7 uova con cavalli |
| din_don | Din don | Suona una campana. | no | cont curiosita/campana ≥ 1 | C | |
| fuoco_alle_polveri | Fuoco alle polveri | Spara con un cannone. | no | cont curiosita/cannone ≥ 1 | C | |
| il_ventaglio_dei_venti | Il ventaglio dei venti | Cambia la direzione del vento agitando un ventaglio. | sì | cont curiosita/ventaglio ≥ 1 | C | |
| occhio_lungo | Occhio lungo | Guarda lontano con un telescopio. | no | cont curiosita/telescopio ≥ 1 | C | funziona solo sulla mappa |
| guardiano_della_notte | Guardiano della notte | Resta in superficie dieci ore di gioco fra il tramonto e l'alba, senza dormire. | no | stat minuti_notte ≥ 600 | R | «all'aperto» non si può verificare; esclusi riposi e salti (§2.5) |
| cinque_strumenti | Un bardo per cinque strumenti | Suona cinque strumenti diversi: arpa, liuto, flauto di Pan, xilofono e clavicembalo. | no | cont curiosita/strumento distinte ≥ 5 | N | la variante che la critica proponeva per l'orchestra: `play_instrument` (`u6_usecode.cpp:1528`) e `use_harpsichord` (2997), che chiama la stessa funzione |

---

## 9. Curiosità (21) e segreti (10)

| id | titolo | descrizione | cat. | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|---|
| desiderio_esaudito | Desiderio esaudito | Esprimi un desiderio a una fontana, e desidera la cosa giusta. | segreti | sì | cont curiosita/desiderio ≥ 1 | C | `use_fountain`, riga 1404 |
| chi_cerca_trova | Chi cerca trova | Scava con una pala in un sotterraneo e trova una fontana. | segreti | sì | cont curiosita/fontana_scavata ≥ 1 | C | `use_shovel`, 1334 |
| oro_nella_roccia | Oro nella roccia | Scava una pepita d'oro. | curiosita | no | cont curiosita/pepita_scavata ≥ 1 | C | 1338 |
| squit | Squit! | Strizza la paperella di gomma. | curiosita | sì | cont curiosita/papera ≥ 1 | C | la regala Daros (`B085_Daros.u6s:57`) |
| eeek | Eeek! | Prova a far montare a cavallo Sherry. | segreti | sì | cont curiosita/sherry_cavallo ≥ 1 | C | `u6_usecode.cpp:2249` |
| cavalli_da_tavola | I cavalli sono cibo | Prova a far montare a cavallo Beh Lem. | segreti | sì | cont curiosita/behlem_cavallo ≥ 1 | C | 2252 |
| specchio_specchio | Specchio, specchio | Guardati in uno specchio. | curiosita | no | cont curiosita/specchio ≥ 1 | C | 2499 |
| lunga_vita_al_re | Lunga vita al re | Alza la mano su Lord British e scopri che non può morire. | segreti | sì | cont curiosita/colpo_lb ≥ 1 | C | `actor.lua:1052-1053` |
| visioni_dolorose | Visioni dolorose | Fatti ferire da una sfera di cristallo. | curiosita | sì | cont curiosita/sfera_ferita ≥ 1 | C | 1471 |
| frittata_di_drago | Frittata di drago | Mangia un uovo di drago. | curiosita | sì | cont pasti/417 ≥ 1 | C | |
| alito_da_non_morto | Alito da non morto | Mangia una testa d'aglio cruda. | curiosita | sì | cont pasti/67 ≥ 1 | C | |
| la_guida_del_ranger | La guida del ranger | Entra nei sette grandi sotterranei con Shamino nella compagnia: ogni volta ti dirà dove siete. | curiosita | no | stat discese_con_shamino ≥ 7 | C | `u6_usecode.cpp:2542-2551` |
| naufragio | Naufragio | Perdi la nave in mare e ritrovati su una zattera. | segreti | sì | stat naufragi ≥ 1 | C\* | funziona (`actor.h:478-481`) |
| le_ere_delle_tenebre | Le Ere delle Tenebre | Porta via dagli scaffali del Lycaeum i tre volumi sulle Ere delle Tenebre. | curiosita | no | tutte[ogg 151/63, 151/64, 151/65] | C | |
| cronache_di_britannia | Cronache di Britannia | Riunisci le cinque cronache: le tre Ere delle Tenebre, La Ricerca dell'Avatar e Guerrieri del Destino. | curiosita | no | tutte[ogg 151/63 … 151/67] | C | |
| scaffale_di_casa_origin | Lo scaffale di casa Origin | Trova Racconti ingarbugliati, I Cavalieri della Leggenda, Il viandante del vento e Le Caverne di Freitag. | segreti | sì | tutte[ogg 151/61, 151/62, 151/68, 151/69] | C | |
| oltre_l_arcobaleno | Oltre l'arcobaleno, oltre lo specchio | Trova Il Mago di Oz e Alice nel Paese delle Meraviglie. | curiosita | no | poss [[151,75], [151,76]] ≥ 2 | R | chi consegna Oz a Lord British prima di trovare Alice non lo sbloccava più (`A005_Lord_British.u6s:270-271`) |
| codici_dei_gargoyle | I libri dei gargoyle | Riunisci i cinque libri della Sala della Conoscenza: del Rituale, del Mondo Sotterraneo, dell'Amministrazione, della Prosperità e della Famiglia. | curiosita | no | tutte[ogg 151/106 … 151/110] | C | spoiler 1 |
| libro_dei_cerchi | Il Libro dei Cerchi | Procurati il Libro dei Cerchi dei gargoyle. | curiosita | no | ogg 61 | C\* | nel Tempio della Singolarità, raggiungibile solo in mongolfiera; spoiler 1 |
| topo_di_biblioteca | Topo di biblioteca | Porta con te, anche non tutti insieme, dodici libri diversi della biblioteca del Lycaeum e dei palazzi di Britannia. | curiosita | no | poss [[151,56] … [151,77]] ≥ 12 | C\* | semantica «almeno una volta» (il libro di Snilwit si vende a Dr. Cat) |
| l_autore_e_il_suo_libro | L'autore e il suo libro | Porta Le Caverne di Freitag nella Tana del Gatto, da Dr. Cat. | segreti | sì | tutte[ogg 151/69, luogo 404,583,0 r6] | C | |
| firmato_iolo | Firmato Iolo Fitzowen | Viaggia con Iolo portando con te il suo trattato sul tiro con la balestra. | curiosita | no | tutte[ogg 151/72, comp 4] | C | |
| un_cavaliere_della_leggenda | Un cavaliere della Leggenda | Viaggia con Seggallion portando con te I Cavalieri della Leggenda, che parla del suo regno di Ashtalarea. | segreti | sì | tutte[ogg 151/62, comp 162] | C | |
| favola_della_buonanotte | La favola della buonanotte | Porta a Sherry la storia di Uberto il Leone. | curiosita | no | tutte[ogg 151/57, comp 9] | C | prenderlo nel castello è un furto |
| giornale_di_bordo | Il giornale di bordo | Trova il giornale di bordo dell'Impero, la nave del capitano Hawkins. | curiosita | no | ogg 151/58 | C | |
| veleno_d_argento | Veleno d'argento | Procurati una fiala di veleno di serpente d'argento. | curiosita | no | ogg 92 | C | |
| il_punto_nave | Il punto nave | Fai il punto con un sestante. | curiosita | no | cont curiosita/sestante ≥ 1 | N | `use_sextant`, `u6_usecode.cpp:2317` (L3) |
| col_botto | Col botto | Dai fuoco a un barile di polvere. | curiosita | sì | cont curiosita/polvere ≥ 1 | N | `use_powder_keg`, 2655 → `use_keg` in Lua (`init.lua:449-514`) (L3) |
| giu_il_ponte | Giù il ponte! | Gira l'argano di un ponte levatoio. | curiosita | no | cont curiosita/argano ≥ 1 | N | `use_crank`, 881 (L3) |
| la_meridiana_tace | La meridiana tace | Guarda una meridiana di notte. | curiosita | sì | cont curiosita/meridiana_notte ≥ 1 | N | `look_clock` non dà l'ora dalla meridiana fra le 20 e le 4 (`u6_usecode.cpp:2476-2480`; `critica_meccaniche.md`, proposta 24) |
| pietre | Pietre | Suona per intero la canzone che Selganor ti insegna in numeri. | segreti | sì | cont curiosita/pietre ≥ 1 | N | dalla proposta 20 delle meccaniche, corretta dalla critica: titolo italiano «Pietre» (`dialoghi.po:434`), sequenza intera `678987 8767653` (`A064_Selganor.u6s:150-157`) riconosciuta dal cronista sulle note di `play_instrument` |

---

## 10. Sfide (13) e crescita (4)

Le sfide si valutano sullo stato scritto al finale (`live_state_ending`, `live_state.cpp:194-198`).

| id | titolo | descrizione | cat. | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|---|
| nessun_sonno_eterno | Nessun sonno eterno | Porta a termine l'impresa senza mai cadere. | sfide | no | tutte[finale, non(stat morti ≥ 1)] | C\* | l'avvertenza su D1 è superata: `live_state.cpp:138` scrive `morti_sessione`, contato anche da `nscript_actor_set_hp` (`script_actor.cpp:724-730`) e il cronista lo usa (`confronta()`, `cronista.py:422-431`) |
| una_stagione | La profezia in una stagione | Compi l'impresa entro 84 giorni di gioco (tre mesi di Britannia). | sfide | no | tutte[finale, non(stat giorni ≥ 84)] | R | sbloccato il 1/12/2026 con la soglia dello studio: l'unica misura, le prime due sessioni della campagna di prova, dava poco piu' di un giorno di gioco in tre ore; da ritarare se la prima partita finita lo rende troppo facile |
| in_un_lampo | In un lampo | Compi l'impresa entro 56 giorni di gioco. | sfide | sì | tutte[finale, non(stat giorni ≥ 56)] | R | sbloccato il 1/12/2026 con la soglia dello studio, come `una_stagione` |
| esempio_per_tutti | Esempio per tutti | Compi l'impresa con il karma al massimo. | sfide | no | tutte[finale, karma ≥ 99] | C | |
| il_cammino_solitario | Il cammino solitario | Arriva al finale senza nessun compagno. | sfide | sì | tutte[finale, non(una[comp 2, 3, 4, 9, 62, 66, 67, 97, 113, 114, 131, 137, 162, 164, 186])] | C | |
| compagnia_tutta_nuova | Una compagnia tutta nuova | Arriva al finale senza Iolo, Shamino e Dupre. | sfide | no | tutte[finale, non(comp 2), non(comp 3), non(comp 4)] | C | |
| il_topo_che_salvo | Il topo che salvò due mondi | Arriva al finale con Sherry nella compagnia. | sfide | sì | tutte[finale, comp 9] | C | |
| pace_tra_i_popoli | Pace tra i popoli | Arriva al finale con Beh Lem nella compagnia. | sfide | no | tutte[finale, comp 164] | C | |
| senza_magia | Senza magia | Arriva al finale senza aver mai posseduto un libro di magia. | sfide | sì | tutte[finale, non(trag g_libro_magia)] | C | |
| onesto_fino_in_fondo | Onesto fino in fondo | Arriva al finale senza aver mai rubato. | sfide | no | tutte[finale, non(cont furti ≥ 1)] | C | |
| nessuna_ombra | Nessuna ombra | Arriva al finale senza aver mai perso un punto di karma. | sfide | sì | tutte[finale, non(stat karma_perso ≥ 1)] | R | era `candido` (aggettivo al maschile). Il titolo suggerito dalla critica, «Anima candida», è troppo vicino al traguardo esistente `karma_99`, «Anima senza macchia»: propongo «Nessuna ombra», che richiama la fascia «Via dell'ombra» |
| un_fine_settimana | Un fine settimana in Britannia | Arriva al finale in meno di venti ore di gioco reale. | sfide | no | tutte[finale, non(stat secondi_totali ≥ 72000)] | R | al finale la sessione in corso non è ancora sommata (`chiudi_sessione()`, `cronista.py:207-219`): serve `secondi_totali` |
| la_mano_tesa | La mano tesa | Arriva al finale senza che la compagnia abbia ucciso un solo gargoyle. | sfide | sì | tutte[finale, non(cont uccisioni/[362, 363] ≥ 1)] | R | sbloccato il 1/12/2026: fuori dal modo combattimento i compagni seguono e non attaccano (`Party::set_in_combat_mode`, `ACTOR_WT_FOLLOW`), le uova dei santuari si tolgono col mantra senza combattere (`remove_gargoyle_egg`), e la metrica conta solo le uccisioni della compagnia; con il registro incompleto non scatta |
| veterani | Veterani | Fai guadagnare alla compagnia, in tutto, ventimila punti di esperienza. | crescita | no | stat esperienza_guadagnata ≥ 20000 | C | |
| i_tre_moschettieri | I tre moschettieri | Porta Iolo, Shamino e Dupre all'ottavo livello. | crescita | no | tutte[liv_pers 2 ≥ 8, liv_pers 3 ≥ 8, liv_pers 4 ≥ 8] | C | si sale solo meditando (`B093_Honesty.u6s:103-115`) |
| il_topo_guerriero | Il topo guerriero | Porta Sherry al terzo livello. | crescita | sì | liv_pers 9 ≥ 3 | C | |
| per_un_soffio | Per un soffio | Sopravvivi con appena qualche punto ferita. | crescita | sì | stat quasi_morto ≥ 1 | C | |

---

## 11. Carriera e meta (16)

La critica (L1) osserva che la tabella `traguardi` ha chiave `(partita, traguardo)` (`cronista.py:66`): oggi ogni traguardo vale per una partita. La colonna **ambito** dice dove conviene contarlo: **P** = partita, **C** = carriera, cioè una volta sola, sommando tutte le partite (proposta: righe con `partita = 0`, vedi `PROGETTO_F5.md`, §2.7).

| id | titolo | descrizione | ambito | segr. | condizione | esito | note |
|---|---|---|---|---|---|---|---|
| di_nuovo_a_casa | Di nuovo a casa | Torna in Britannia dieci volte. | C | no | stat sessioni ≥ 10 | C | |
| cittadino_onorario | Cittadino onorario | Torna in Britannia cinquanta volte. | C | no | stat sessioni ≥ 50 | C | |
| dieci_ore | Dieci ore | Gioca dieci ore. | C | no | stat secondi_totali ≥ 36000 | C\* | `secondi_totali` al posto di `secondi_di_gioco` |
| cinquanta_ore | Cinquanta ore | Gioca cinquanta ore. | C | no | stat secondi_totali ≥ 180000 | C\* | come sopra |
| cento_ore | Cento ore | Gioca cento ore. | C | no | stat secondi_totali ≥ 360000 | C\* | come sopra |
| ancora_un_turno | Ancora un turno | Gioca quattro ore di fila. | C | no | stat sessione_max ≥ 14400 | C | |
| le_tre_del_mattino | Le tre del mattino | Sii ancora in viaggio alle tre di notte, ora di casa tua. | C | sì | stat notti_reali ≥ 1 | C | |
| una_stagione_in_britannia | Una stagione in Britannia | Resta in Britannia ottantaquattro giorni di gioco. | P | no | stat giorni ≥ 84 | C | |
| un_anno_in_britannia | Un anno in Britannia | Resta in Britannia un anno intero di gioco. | P | no | stat giorni ≥ 336 | C | |
| collezionista | Collezionista | Sblocca cinquanta traguardi. | P | no | trag ≥ 50 | C | |
| il_codex_dei_traguardi | Il Codex dei traguardi | Sblocca duecento traguardi. | P | no | trag ≥ 200 | C | |
| il_ritorno_del_ritorno | Il ritorno del ritorno | Comincia una seconda partita. | C | no | sito partite ≥ 2 | C\* | dipende dall'identità della partita (`PROGETTO_F5.md`, §2.7) |
| quaderno_dell_avatar | Il quaderno dell'Avatar | Scrivi dieci pagine nel Quaderno. | C | no | sito appunti[tipo = quaderno] ≥ 10 | R | percorso `privato/appunti/appunti.sqlite`, filtro sul tipo, carriera |
| mappe_a_mano | Mappe disegnate a mano | Disegna cinque tracciati sulla Mappa. | C | no | sito disegni ≥ 5 | R | come sopra |
| il_cronista_instancabile | Il cronista instancabile | Riempi il diario con mille righe. | C | no | sito eventi ≥ 1000 | C | |
| due_volte_avatar | Due volte Avatar | Porta a termine l'impresa in due partite diverse. | C | no | carriera finali ≥ 2 | N | L1 |

---

## 12. Riepilogo

### 12.1 Numeri

| | Studio | Dopo la critica | Con i nuovi | Con le botteghe (F6.6) |
|---|---|---|---|---|
| Proposte | 247 | 234 (13 scartate) | **246** (+12) | **255** (+9, §7.1) |
| di cui corrette (R) | — | 23 | 25: le 23 della critica, più `despise_3` (il testo anticipava un traguardo nuovo) e `otto_lune` (dalla critica delle meccaniche) | 25 |
| di cui sospese | — | 3 (`una_stagione`, `in_un_lampo`, `la_mano_tesa`) | 4 (+ `giro_del_mondo`) | 4 
| ancora sospese (1/12/2026) | — | — | — | 0: sbloccate dopo le verifiche, ciascuna nella sua riga |

**Per categoria** (le categorie sono quelle dello studio; la loro resa nella pagina è una decisione del progetto, §4.2 e §8):

| Categoria | Traguardi | di cui segreti | di cui nuovi (N) | di cui della F6.6 |
|---|---|---|---|---|
| esplorazione | 48 | 6 | 5 | 0 |
| bestiario | 33 | 3 | 0 | 0 |
| magia | 27 | 4 | 0 | 0 |
| incontri | 28 | 5 | 0 | 0 |
| virtù | 13 | 11 | 0 | 0 |
| economia | 21 | 1 | 0 | 9 (uno segreto) |
| vita | 21 | 1 | 1 | 0 |
| curiosita | 21 | 6 | 4 | 0 |
| segreti | 10 | 10 | 1 | 0 |
| sfide | 13 | 6 | 0 | 0 |
| crescita | 4 | 2 | 0 | 0 |
| meta (carriera) | 16 | 1 | 1 | 0 |
| **Totale** | **255** | **56** | **12** | **9** |

### 12.2 Scartati e perché

- **I 13 livelli intermedi dei sotterranei** (`deceit_2`, `deceit_3`, `despise_2`, `destard_2`, `destard_3`, `wrong_2`, `wrong_3`, `covetous_2`, `covetous_3`, `shame_2`, `shame_3`, `hythloth_2`, `hythloth_3`): tredici varianti della stessa frase. L'informazione resta come barra di avanzamento (critica, §5).
- **Non adottati fra gli spunti della critica:** «Le otto fasi di Trammel», rimandato: dipende dalla formula delle fasi, di cui Nuvie stesso dubita (`N:core/weather.cpp:170`), e da dove porta nell'originale il portale con Trammel in fase 0 (quando prevale una luna in fase 0 il portale lascia dove si è, `u6_usecode.cpp:2639-2641`); «Un anno dopo» (essere in Britannia il 4 luglio 162), perché coincide con `un_anno_in_britannia` (336 giorni dal 4 luglio 161, `GIORNO_INIZIO` in `cronista.py`); «Il covo della capitana», perché quasi coincide con `capitana_thechu`; «Due lune nuove», perché si riduce a «essere in gioco il primo del mese».

### 12.3 Spoiler

La critica (L4) chiede un campo `spoiler` (0-2) oltre a `segreto`. Proposta per le voci **non segrete** che anticipano luoghi o fatti: livello 1 per `destard_4`, `hythloth_4`, `principi_gargoyle`, `tomba_dei_re`, `tempio_dei_re`, `codici_dei_gargoyle`, `libro_dei_cerchi`, `gargoyle_in_britannia`, `topo_tra_i_gargoyle` (segreto), `la_guida_del_ranger`. Tutte le altre voci non segrete valgono 0; le segrete sono nascoste comunque. *F6.6 (§7.1):* `socio_della_gilda` ha spoiler 1, come il passo `gilda_ladri/membro` del catalogo (il traguardo `collega_di_gilda`, con la stessa condizione, è segreto); `mercante_di_lana`, segreto, ha spoiler 2, perché è un giro di denaro, e con «Prudente» non si vede nemmeno coperto (D39 a).

### 12.4 Prerequisiti, in ordine

| Gruppo | Voci | Cosa serve |
|---|---|---|
| 1. Subito | 96 | solo i tipi che `vero()` ha già e le statistiche che il cronista conta già: si aggiungono al catalogo come dati (due sono sospese); dalla F6.6 anche `mercato_di_britain` (`socio_della_gilda` è passato al gruppo 5 il 15/12/2026) |
| 2. Estensioni del cronista | 67 | tipi `profondita`, `traversata`, `punti`, `quantita`, `collezione`, `posseduti`, `traguardo`, `traguardi` e le statistiche nuove del §1.2, tutti su dati che già arrivano; dalla F6.6 anche `flotta_di_britannia` |
| 3. Identità della partita e carriera | 5 | `sito`, `carriera` (`PROGETTO_F5.md`, §2.7) |
| 4. Un campo nuovo | 2 | l'obj di ogni membro in `vivo.json` (`cavalca`) |
| 5. Telemetria del motore | 85 | tutti i `conteggio`: registro degli eventi e contesto d'attacco a pila; dalla F6.6 i sei delle botteghe, sugli scambi dei dialoghi; dal 15/12/2026 anche `socio_della_gilda` |

Le quattro voci sospese sono sbloccate il 1/12/2026 (le verifiche sono nelle loro righe); resta da ritarare, dopo la prima partita finita, la soglia di `otto_lune` e quelle di `una_stagione` e `in_un_lampo`.

Il catalogo esistente va toccato in due punti: `NOMI_CATEGORIA` in `assets/traguardi.js:5-6` conosce solo nove categorie, e `g_dungeon_tutti` dice «grandi dungeon» invece di «sotterranei» (`traduzione/glossario.md`, riga 35).
