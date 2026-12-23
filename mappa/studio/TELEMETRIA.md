# Il registro degli eventi: formato, tipi e campi (F5.5)

*30 settembre 2026 · scritto dall'agente MOTORE della F5.5, completato dall'agente LUA (§3, §4), rivisto dopo le revisioni (interruttore che resta, partita nuova, `persi`, ordine della morte dell'Avatar) · 1° ottobre: chi esporta la coda (§1), la partita nuova del motore che apre una partita nuova del cronista (§7); i campi facoltativi delle comodità (`dispensa`, `chiave_di`, `mancano`, `prestati` e `comodita` di `vivo.json`, agente MOTORE-2); la partita nuova in `vivo.json` (`nuova`, `sessione`, `ramo`), il suo segmento scritto subito e `comodita.purista` (§1, §5, §7, agente MOTORE della chiusura) · fonte di verità per il Lua e il cronista · 6 ottobre: le conversazioni, un file per dialogo con i testi letti e le parole chieste (§8, agente MOTORE della F5.6b) · 9 ottobre: il canto al bivacco, `privato/canto_bivacco.txt`, e i campi `canto` e `cantore` di `vivo.json` (§10, agente CRONISTA della F6.7).*

Questo file dice che cosa scrive il registro degli eventi di ScummVM, riga per riga. Il progetto è in `PROGETTO_F5.md`, §2.4-2.7; le decisioni sono D2a-D6a. Il codice sta in `scummvm-it/engines/ultima/nuvie/misc/telemetry.{h,cpp}` (abbreviato `N:` = `scummvm-it/engines/ultima/nuvie/`).

Chi legge:

- **gli script Lua** scrivono le righe segnate *Lua* (§4). I campi li fissa questo file: se ne serve uno nuovo, lo si aggiunge qui;
- **il cronista** assorbe la coda (§7) e i file delle conversazioni (§8), che a differenza degli eventi portano i testi del gioco.

---

## 1. La coda

**Accensione.** La variabile d'ambiente `U6_TELEMETRIA` nomina la cartella della coda. Chi la esporta:

- **`gioca.sh`** la esporta **sempre**, di serie verso `$SITO/privato/telemetria/` (o verso quella che si dà: `U6_TELEMETRIA=CARTELLA ./gioca.sh`), e crea la cartella: se scrivere o no lo decide l'interruttore qui sotto, che il motore legge da sé (nella stessa cartella sta, di serie, il file `preferenze` delle comodità: `COMODITA.md`);
- nessun altro: ScummVM avviata dal suo launcher non scrive nessun file.

Senza variabile il motore non scrive nessun file e le opzioni non mostrano la voce. Il motore crea la cartella se manca. Il cronista non guarda la variabile: legge sempre e solo `$SITO/privato/telemetria/` (`registro.CODA`), quindi una coda messa altrove (le prove) non arriva al diario.

**L'interruttore.** Nelle *Opzioni di gioco* c'è la voce **«Registro degli eventi»** (`Record game events:` in `N:menus/gameplay_dialog.cpp`, tradotta in `traduzione/scummvm_extra.po` e in `build/ul6/u6it_gui.tab`), accesa di serie. La chiave di configurazione è `ultima6/event_log`. Spenta, da quel momento non si scrive più nulla: nemmeno gli eventi dell'ultimo secondo ancora in memoria. La posizione per la mappa (`vivo.json`) ha una voce sua e non dipende da questa.

**La scelta resta.** Fino all'onda 2 `gioca.sh` lanciava `ultima:ultima6` (dall'onda 3, 23/12/2026, lancia il bersaglio vero `[ultima6]` di `$U6_DATI/scummvm.ini`; con un `--config=` di chi gioca resta com'era, e il file qui sotto vince sempre), cioè un bersaglio provvisorio di ScummVM (`createTemporaryTarget` in `scummvm-it/base/commandLine.cpp`, con `id_came_from_command_line`), il cui dominio di configurazione **non si salva mai**: la sola chiave tornerebbe «sì» a ogni avvio. Per questo, quando si salvano le Opzioni, il motore scrive la scelta anche nel file **`interruttore`** della cartella della coda, una parola sola: `spento` oppure `acceso` (scrittura atomica). Il file nasce la prima volta che si spegne il registro; da lì in poi ogni cambio lo riscrive. **All'avvio il file vince sulla chiave**, che il motore allinea (così le Opzioni mostrano la scelta vera), e vale già per il primo caricamento: con `spento` la sessione non scrive nulla, nemmeno il `caricamento` iniziale. Senza file vale la chiave, di serie accesa. La scelta è quindi per cartella: un'altra `U6_TELEMETRIA` parte accesa. Il cronista legge solo i `SEG-*.jsonl` e non tocca `interruttore`; il sito può leggerlo per dire «registro spento dal giocatore». `gioca.sh`, se lo trova `spento`, lo ricorda nel terminale. (La voce «Posizione sulla mappa web» ha lo stesso limite del dominio provvisorio: la tiene, con le comodità, il file `preferenze` della stessa cartella, che il cronista non legge; vedi `COMODITA.md`.)

**I segmenti.** Il motore tiene gli eventi in memoria e li scrive:

- al più **un file al secondo**, e solo nei secondi in cui c'è almeno un evento;
- con **scrittura atomica**: ScummVM scrive `NOME.tmp` e lo rinomina in `NOME`, come `vivo.json`. **Il cronista legge solo i file `*.jsonl`** e ignora i `*.jsonl.tmp`. Dall'onda 1 dell'audit (15/12/2026) la rinomina avviene **solo se la scrittura è riuscita per intero** (`write_whole_file()`, `N:misc/telemetry.cpp`): prima si usava `FSNode::createWriteStream(true)`, che rinomina nel distruttore anche dopo un errore, e con il disco pieno usciva un segmento con l'ultima riga a metà. Ora un segmento non scritto non esce, il suo `.tmp` si cancella e i suoi eventi contano in `persi` del segmento dopo (il progressivo del nome resta consumato: un buco nei progressivi dei file non è una perdita, la perdita la dice `persi`). Se il file non si può nemmeno creare (la cartella tolta o rinominata a partita in corso) il motore la ricrea, con la stessa cadenza di 30 secondi del primo tentativo;
- con nome `SEG-<sessione>-<progressivo a 6 cifre>.jsonl`, per esempio `SEG-S20260930-161052-f991-000007.jsonl`. Il progressivo del segmento riparte da 1 a ogni sessione.

Tre eccezioni al «uno al secondo»:

- **prima di un caricamento** (e di una partita nuova) il motore scrive subito gli eventi in memoria, così la loro testata porta l'Avatar della partita che si lascia;
- **dopo una partita nuova** (`load_new` riuscito) scrive subito il segmento che comincia con il suo `caricamento` `"nuova":1` (con le `comparsa` delle uova), **prima** del primo `vivo.json` della partita nuova, che il motore scrive un intervallo (1 secondo) dopo e che porta `"nuova":1` (§5). I caricamenti di uno slot no: il loro segmento parte, come sempre, entro un secondo;
- **alla chiusura del motore** scrive quello che resta.

**Il tetto.** Alla prima scrittura della sessione il motore conta i file `SEG-*.jsonl` della cartella, poi conta i propri. A **5000** riconta la cartella: se sono ancora 5000 o più, smette di scrivere, lo dice **una volta** nel log (`Nuvie: N event log segments are waiting in …`) e riprova ogni 30 secondi. Intanto tiene in memoria fino a 20.000 eventi, che scrive appena c'è posto. Gli eventi persi (oltre quel limite, per una scrittura fallita, o in attesa prima di un caricamento a coda piena) si contano nel campo `persi` della testata del segmento successivo: **solo quelli persi dopo il segmento precedente** (§2).

**La sessione.** Ogni avvio del motore apre una sessione `s`: `S` + data e ora locali (`AAAAMMGG-hhmmss`) + quattro cifre esadecimali, per esempio `S20260930-161052-f991`. Le cifre non vengono dai numeri casuali del gioco. Un ritorno al launcher di ScummVM e una nuova partita dallo stesso launcher contano come un nuovo avvio.

**Il ramo.** `r` parte da 0 all'avvio del motore e cresce di 1 a **ogni caricamento riuscito**, il primo compreso: caricare uno slot di ScummVM (`SaveGame::load`), il salvataggio dell'originale (`load_original`) **e una partita nuova** (`SaveGame::load_new`: all'avvio dopo la creazione del personaggio, o Ctrl+L senza un ultimo salvataggio), che scrive un `caricamento` con `"nuova":1` e senza `slot`. Un caricamento fallito non cambia il ramo. Il ramo cresce anche a registro spento, quindi il primo evento dopo la riaccensione ha il ramo giusto.

**Il caricamento apre il ramo.** Fra l'inizio di un caricamento (`telemetry_before_load`, dopo aver scritto gli eventi della partita che si lascia) e la sua fine gli eventi nati nel frattempo aspettano: le uova che si schiudono dove si riprende (`ObjManager::update` in `load_objlist`, `spawn_eggs` di `load_new`) danno `comparsa` che vengono scritte **subito dopo** il `caricamento`, con il ramo nuovo. Il `caricamento` è quindi sempre il primo evento del suo ramo. Se il caricamento fallisce, quegli eventi si scrivono al fotogramma dopo, nel ramo in corso. *Nota dell'8/10/2026 (F6.0b): uno slot o il salvataggio originale che falliscono si fermano ora prima di `telemetry_before_load` (§5, la nota a `caricamenti`), quindi questo può succedere solo con una partita nuova che fallisce.*

---

## 2. Il formato

Ogni file comincia con **una riga di testata**, poi una riga per evento. Sono righe JSON valide, con `\n` in fondo.

```json
{"testata":1,"motore":"ScummVM","s":"S20260930-161052-f991","avatar":"Avatar","gm":78144961,"r":1}
{"s":"S20260930-161052-f991","n":17,"ms":519353,"gm":78144968,"x":304,"y":360,"z":0,"r":4,"t":"porta","obj":297,"a":1,"azione":"aperta","q":0}
```

**La testata:**

| Campo | Che cosa |
|---|---|
| `testata` | sempre 1 |
| `motore` | `ScummVM` |
| `s` | la sessione del motore |
| `avatar` | il nome dell'attore 1 (l'Avatar, non il personaggio comandato), al primo evento del segmento. I byte fuori da 0x20-0x7e diventano `\u00XX` (Latin-1). `vivo.json` invece li scarta nel suo `nome`: per confrontare i due si tolgono i caratteri fuori da 0x20-0x7e |
| `gm` | minuti di gioco al primo evento del segmento |
| `r` | ramo al primo evento del segmento |
| `persi` | solo se ci sono: gli eventi persi **fra il segmento precedente della stessa sessione e questo** (il contatore si azzera a ogni segmento scritto). Non è un totale: le perdite di una sessione sono la **somma** dei `persi` delle sue testate. Le perdite dopo l'ultimo segmento di una sessione (il motore chiuso a coda piena) non arrivano in nessuna testata |

**I campi comuni** di ogni evento:

| Campo | Che cosa |
|---|---|
| `s` | la sessione del motore (uguale a quella della testata) |
| `n` | progressivo dell'evento nella sessione, da 1, senza buchi finché il registro è acceso (a registro spento non avanza). `(s, n)` è la chiave unica. Un buco in `n` c'è solo in due casi: eventi già numerati e poi persi, e allora la testata del segmento dopo ha `persi`; oppure il registro spento con eventi dell'ultimo secondo ancora in memoria, che si buttano senza `persi` (una scelta, non una perdita). Gli eventi scartati a memoria piena non prendono un numero, ma contano anch'essi in `persi` |
| `ms` | millisecondi reali dall'avvio del motore |
| `gm` | minuti di gioco: `(((anno × 12 + mese − 1) × 28 + giorno − 1) × 24 + ora) × 60 + minuto`, la stessa formula di `minuti_di_gioco()` in `mappa/telemetria.py` |
| `x`, `y`, `z` | dove sta il personaggio comandato (come `x`, `y`, `z` di `vivo.json`): in modalità solitaria il solista, a bordo il mezzo |
| `r` | il ramo |
| `t` | il tipo (§3) |

**Le chiavi dei campi propri** sono in minuscolo, `[a-z][a-z0-9_]*`, al più 16 caratteri, e non possono essere `s n ms gm x y z r t st testata`. **I valori** sono numeri o sigle ASCII fisse `[a-z0-9_]` (al più 32 caratteri). **Mai testi del gioco**: i nomi italiani li mette il sito, dai numeri.

**Convenzioni dei nomi** (le stesse dell'esempio di `PROGETTO_F5.md`, §2.4):

| Campo | Che cosa |
|---|---|
| `a`, `as` | l'attore a cui succede (bersaglio, vittima, chi mangia, chi riceve) e il suo oggetto (`obj_n`: la specie per i mostri, 410 l'Avatar, 431 chi è a cavallo) |
| `da`, `das` | l'autore (chi colpisce, chi lancia, chi dà) e il suo oggetto |
| `obj`, `q` | l'oggetto usato o scambiato (`obj_n`) e la sua qualità |
| `png` | il PNG con cui si parla, risolto (`Converse::npc_num`: le guardie condividono uno script) |
| `px`, `py`, `pz` | un luogo diverso da `x,y,z`: destinazione di un portale, uovo di una comparsa |
| `arma` | l'`obj_n` dell'arma (per un mostro senza armi, il mostro stesso) |
| `inc` | il numero dell'incantesimo, 0-255: `(cerchio − 1) × 16 + posizione − 1` (Luce = 9, Aiuto = 7, Resurrezione = 117) |
| `causa` | una sigla fissa (elenchi nelle righe dei tipi) |
| `compagnia` | 1 se l'autore è un membro della compagnia, oppure l'attore 0 quando la compagnia è a bordo (in nave attacca l'attore 0 e l'esperienza va a lui); 0 se no. Il Lua lo scrive sempre quando conosce l'autore |
| `compagno` | lo stesso per chi subisce (`a`): 1 un membro della compagnia o il suo mezzo (l'attore 0), 0 no |
| `tipo`, `fonte`, `su` | i dettagli della causa: il tipo di trappola (`acido`, `veleno`, `bomba`, `gas`), l'`obj_n` di ciò che esplode (223 il barile di polvere), l'`obj_n` del contenitore in cui stava la trappola |
| `tx`, `ty`, `tz` | il luogo bersaglio di un incantesimo |

---

## 3. I tipi

*C++* = scritto dal motore; *Lua* = scritto negli script con `telemetria()` (§4). ✓ = collaudato nel gioco vero; «compilato» = scritto e compilato, ma non ancora visto in partita. Dove un tipo nasce in tutti e due, lo dice la riga.

| Tipo | Campi | Significato | Dove nasce | Esempio |
|---|---|---|---|---|
| `attacco` | `da`, `das`, `compagnia` (l'autore); `a`, `as`, `compagno` (bersaglio attore: `compagno` 1 se è della compagnia o è il suo mezzo) oppure `as` e `oggetto` 1 (bersaglio oggetto: porte, forzieri, specchi; `as` è il suo `obj_n`); `arma` (`obj_n` dell'arma; a mani nude, o per un mostro senza armi, l'attore stesso: 410 è l'Avatar a pugni); `esito` (`colpito`, `sfiorato`: colpito ma l'armatura ha assorbito tutto, `mancato`: il tiro è andato a vuoto); `dn` (danno nominale: dopo il tiro, prima dell'armatura; manca per `mancato`); `de` (PF tolti davvero, o punti tolti all'oggetto; 0 se sfiorato o mancato); `d255` (1 se il nominale è 255: spada di vetro, modalità dio, e i 255 di Lord British) | un colpo d'arma: del giocatore, dei compagni che combattono da soli e dei nemici (gli incantesimi sono `incantesimo`, anche quelli lanciati dai mostri durante il loro attacco) | *Lua* ✓ (gargoyle dell'inizio, Lord British, forziere): `colpito` e `sfiorato` in `actor_take_hit`, scritti **dopo** il `danno`, l'`uccisione` e la `morte` che il colpo provoca; `mancato` dall'involucro `actor_attack` (che chiama `actor_attack_impl`), quando il colpo è partito verso un bersaglio e non ne ha raggiunto nessuno. Un dardo che devia e prende un altro bersaglio vale per quello (anche un compagno o un PNG). **Raggiunge un bersaglio solo ciò che il colpo può toccare** (`tel_hittable` in `L:actor.lua`): un attore, un oggetto che `actor_hit` danneggia (non impilabile e con punti, `qty` ≠ 0: porte, forzieri, specchi) o il rampicante. Un tiro a distanza sbagliato che il gioco sposta su una casella vicina e che cade su un oggetto del pavimento (tappeto 303, gradini 276, cadavere 339), dove non succede nulla, non è `colpito`: è il `mancato` sul bersaglio scelto ✓ (gargoyle dell'inizio, dardi di Iolo). Un oggetto intoccabile scelto come bersaglio non dà nessun evento. Non si scrive nulla se il colpo non parte (fuori portata, senza frecce). Balestra tripla: un `colpito` per dardo a segno, un solo `mancato` se non ne va a segno nessuno. Zu Ylem: `colpito` con `dn` e `de` a 0 (addormenta), solo su un attore | `{"t":"attacco","da":2,"das":376,"compagnia":1,"a":203,"as":363,"compagno":0,"arma":43,"esito":"colpito","dn":12,"de":3}` |
| `danno` | `a`, `as`, `compagno` (la vittima), `dan` (PF tolti davvero), `dn` (danno chiesto, dopo l'armatura), `pf` (PF dopo), `causa`, e dal contesto `da`, `das`, `compagnia`, `arma`, `inc`, `tipo`, `fonte`, `su` | PF persi da un attore, con la causa (mai con `dan` 0). `causa`: `attacco` (con `da` e `arma`), `incantesimo` (con `da` e `inc`: anche Colpo d'ala e Grandinata, che colpiscono dal motore), `veleno` (il veleno che morde, 1 PF), `fuoco` (lava, fuochi, campo di fuoco), `campo` (campo di forza), `trappola` (con `tipo` `acido` o `bomba` e `su` se viene da un contenitore; senza `tipo` le caselle-trappola, le lame e le punte), `esplosione` (`fonte`: 223 il barile di polvere, o la fumarola), `rampicante` (le caselle del rampicante), `trascinato` (nella morsa del corpser), `cannone` (palla di cannone: la spara solo la compagnia, quindi `compagnia` 1 e `da` il personaggio comandato), `sfera` (la sfera di cristallo), `motore` (danni del motore senza contesto), `altro` | *Lua* ✓ (attacchi, veleno, fuoco, trappola): `actor_hit` (e con esso le caselle dannose di `actor_tile_dmg`, il veleno di `actor_update_flags`, gli incantesimi, le trappole, le esplosioni); `cannone` e `sfera` il Lua li chiede al motore con `telemetria("causa")`. *C++* compilato: `Actor::reduce_hp` (esplosioni e proiettili del motore; in Ultima VI di fatto non capita) | `{"t":"danno","a":2,"as":376,"compagno":1,"dan":7,"dn":7,"pf":79,"causa":"attacco","da":211,"das":371,"compagnia":0,"arma":371}` |
| `uccisione` | `a`, `as`, `compagno` (la vittima), `da`, `das`, `compagnia` (l'autore; `da` 0 = la nave della compagnia), `arma`, `inc`, `causa`, `tipo`, `fonte`, `su` (come nel `danno` mortale), `esp` (esperienza del colpo: sopra 0 solo per le vittime malvagie o caotiche; va all'autore se ha colpito con un'arma o un incantesimo) | un attore ucciso, con l'autore: anche un compagno o l'Avatar (`compagno` 1) | *Lua* ✓ (gargoyle uccisi dai compagni e dall'Avatar con Palla di fuoco; Shamino e Dupre uccisi dai gargoyle; l'Avatar ucciso da Iolo e da Lord British): solo nel ramo `actor_dead` di `actor_hit`, subito dopo il `danno` mortale e prima della `morte` del motore, **per tutti, Avatar compreso** ✓: il `danno` e l'`uccisione` si scrivono prima di azzerare i PF, perché per l'Avatar è proprio `hp = 0` a scrivere la `morte` (`nscript_actor_set_hp`); non quando i PF erano già a 0, non per la nave della compagnia (è `nave_perduta`). Le morti senza colpo (Armageddon, `Actor.kill`) hanno solo la `morte`, con il contesto | `{"t":"uccisione","a":203,"as":363,"compagno":0,"da":2,"das":376,"compagnia":1,"arma":43,"causa":"attacco","esp":26}` |
| `nave_perduta` | `as` (412), `da`, `das`, `compagnia`, `arma`, `inc`, `causa`, `tipo`, `fonte`, `su` | la nave della compagnia distrutta, che diventa zattera (prima c'è il suo `danno`, con `a` 0 e `pf` 0) | *Lua* (compilato, non provato in partita): ramo della nave in `actor_hit` | `{"t":"nave_perduta","as":412,"da":233,"das":412,"compagnia":0,"arma":412,"causa":"attacco"}` |
| `morte` | `a`, `as`, `temp` (1 attore temporaneo), `compagno` (1 membro della compagnia), `avatar` (1 l'Avatar), e dal contesto `causa`, `da`, `das`, `arma`, `inc` | un attore muore (i mostri, i PNG, i compagni che cadono). L'Avatar non muore mai nel motore: la sua morte la conta la sequenza di Lord British | *C++* ✓ (gargoyle uccisi in combattimento): in cima a `U6Actor::die`, prima che l'attore temporaneo sia svuotato; l'Avatar ✓ da `live_state_avatar_died`, lo stesso punto di `morti_sessione`, cioè quando il Lua azzera i suoi PF: dopo il `danno` e l'`uccisione` del colpo, come per gli altri (se i PF li toglie il motore, `Actor::reduce_hp`, al fotogramma dopo) | `{"t":"morte","a":211,"as":371,"temp":1,"causa":"attacco","da":2,"arma":45}` |
| `resurrezione` | `a`, `as`, `compagno`, `avatar`, `causa` (`guaritore`, `incantesimo`, `aiuto`, `morte_avatar`, `trucco`, `lord_british`) | un attore torna in vita, e come. `morte_avatar`: i compagni caduti che tornano con l'Avatar; `aiuto`: l'incantesimo Aiuto; `lord_british`: l'Avatar stesso | *C++* ✓ compilato: `Actor::resurrect`, con la causa da chi la chiama (`U6OP_RESURRECT`, `Actor.resurrect` del Lua, `party_resurrect_dead_members`, codice ALT 501); l'Avatar da `live_state` | `{"t":"resurrezione","a":3,"as":377,"compagno":1,"causa":"guaritore"}` |
| `incantesimo` | `da`, `das`, `compagnia` (chi lancia: il personaggio comandato per gli incantesimi del giocatore), `inc`; il bersaglio, l'ultimo dato da una funzione `select_*` di `magic.lua`: `a`, `as`, `compagno` (un attore) oppure `oggetto` (`obj_n`) oppure `tx`, `ty`, `tz` (un luogo); `esito` (`ok`, `nessun_effetto`, `bloccato`, `fallito`, `impossibile`, `fuori_portata`, `annullato`); **aggiunti dal motore** `pm` (punti magia spesi), `reag` (reagenti consumati, maschera: 1 mandragora, 2 belladonna, 4 perla nera, 8 muschio sanguigno, 16 seta di ragno, 32 aglio, 64 ginseng, 128 cenere sulfurea), `libro` (1: lanciato dal libro dal giocatore), `illimitato` (1: con il lancio illimitato), `prestati` (solo se c'è: i reagenti di `reag` dati da un compagno accanto, stessa maschera; comodità `reagenti_compagnia`, `COMODITA.md`) | un incantesimo lanciato e com'è finito, della compagnia o dei nemici. `esito` è l'ultimo che lo script dà (`magic_success` `ok`, `magic_no_effect` `nessun_effetto`, `magic_blocked` `bloccato`, `magic_failed` `fallito`, `magic_not_possible` `impossibile`; `out_of_spell_range` `fuori_portata`); se lo script non ne dà: `annullato` se il bersaglio chiesto non è arrivato, altrimenti `ok`. Un bersaglio annullato con Esc dà spesso `nessun_effetto`, perché è quello che il gioco stampa | *Lua* ✓ (Palla di fuoco, Veleno riuscito e fallito, Campo di fuoco, Aiuto, un Veleno annullato): alla fine di `magic_cast_spell`, che poi ridà il contesto trovato (non lo azzera). *C++* ✓: `Magic::cast` mette da parte il costo, e il primo `incantesimo` con lo stesso `inc` e lo stesso `da` lo riceve | `{"t":"incantesimo","da":1,"das":410,"compagnia":1,"inc":34,"a":203,"as":363,"compagno":0,"esito":"ok","pm":3,"reag":132,"libro":1}` |
| `lancio_negato` | `da`, `inc` (se noto), `motivo` (`tempesta`, `nessun_libro`, `sconosciuto`, `libro_vuoto`, `non_nel_libro`, `livello`, `pm`, `reagenti`); con `reagenti` anche `mancano` (i reagenti che non aveva nessuno: l'incantatore e, con la comodità `reagenti_compagnia`, i compagni accanto; maschera di `reag`) | un incantesimo che il giocatore non ha potuto lanciare, e perché. Dall'onda 2, con la comodità `reagenti_mancanti`, il `reagenti` nasce già alla scelta nel libro (`Magic::refuse_in_book`), che resta aperto: un giocatore che sceglie due volte lo stesso incantesimo dà due eventi, come chi lo lanciava due volte | *C++* ✓: `Magic::start_new_spell`, `Magic::cast` e `Magic::refuse_in_book` | `{"t":"lancio_negato","motivo":"nessun_libro","da":4}` |
| `dialogo_inizio` | `png` | comincia una conversazione | *C++* ✓: `Converse::start` | `{"t":"dialogo_inizio","png":4}` |
| `dialogo_fine` | `png`, `domande` (volte che il giocatore ha scritto qualcosa, `ASK`), `parole` (parole chiave con risposta), `sec` (secondi reali) | finisce la conversazione | *C++* ✓: `Converse::stop`, quando si chiude davvero | `{"t":"dialogo_fine","png":4,"domande":4,"parole":2,"sec":45}` |
| `parola` | `png`, `pos` (posizione dell'istruzione `KEYWORDS` nello script del PNG: identifica la parola chiave senza scriverne il testo) | una parola chiave scritta dal giocatore che ha avuto risposta; escluso il jolly `*`, escluse le risposte a un tasto (`ASKC`, «s/n») e i numeri | *C++* ✓: `U6OP_KEYWORDS` | `{"t":"parola","png":4,"pos":139}` |
| `scambio` | `op` (`nuovo`: creato, `tolto`: tolto, `passato`: dato da un attore a un altro), `png`, `a` (chi riceve o perde), `obj`, `q`, `qta` (**la quantità effettiva**), `fr` (fotogramma, se l'oggetto lo porta), `da` (per `passato`) | oggetti e oro che cambiano di mano in un dialogo. Non si scrive se la quantità effettiva è 0 | *C++* ✓: `op_create_new` (dopo il caso dell'Amuleto della Sottomissione), `U6OP_DELETE` e `U6OP_GIVE` con il valore di `inventory_del_object` | `{"t":"scambio","op":"tolto","png":153,"a":1,"obj":417,"q":0,"qta":1}` |
| `karma` | `d` (variazione chiesta, con il segno: si scrive anche quando il karma è già 99 o 0), `k` (karma dopo), `causa`, `png` (per `dialogo`) | una variazione del karma, con la causa. Dal Lua: `furto` (−1, un oggetto non tuo preso in superficie), `guardie` (−5, le guardie in allarme, qualunque sia il motivo: vedi `guardie`), `caduto` (−5, un compagno o l'Avatar cade), `specchio` (−10, uno specchio rotto), `borseggio` (−5, l'incantesimo), `altro` (una chiamata senza causa) | *C++* ✓ compilato: `U6OP_ADDKARMA`, `U6OP_SUBKARMA` (`causa` `dialogo`). *Lua* ✓ (`caduto`, `furto`, `guardie`, `specchio`): `player_add_karma(k, causa)` e `player_subtract_karma(k, causa)` (`L:init.lua`) | `{"t":"karma","d":-5,"k":70,"causa":"caduto"}` |
| `lettura` | `obj`, `a`, `testo` (numero del testo in `BOOK.DAT`, come le chiavi di `web/dati/libri.json`, 0-127) | un libro, una pergamena, un cartello o una lapide letti | *C++* ✓ compilato: `look_sign`, solo se il testo c'è | `{"t":"lettura","obj":151,"a":1,"testo":47}` |
| `porta` | `obj`, `a`, `azione` (`aperta`, `chiusa`, `sbloccata`, `chiusa_a_chiave`, `magica`, `scoperta`), `q` (il numero della chiave), `segreta` (1), `chiave_di` (l'attore che portava la chiave, solo se non è `a`: comodità `portachiavi`, `COMODITA.md`) | una porta del giocatore (non quelle dei PNG). `sbloccata`: aveva la chiave (lui, o con `chiave_di` un compagno); `chiusa_a_chiave` e `magica`: non si è aperta; `scoperta`: porta segreta trovata cercando | *C++* ✓: `use_door`, `use_secret_door` | `{"t":"porta","obj":297,"a":1,"azione":"aperta","q":0}` |
| `chiave` | `obj` (64 chiave, 63 grimaldello), `a` (chi la usa: il personaggio comandato), `azione` (`sbloccata`, `bloccata`, `rotta`), `q`, `su` (`obj_n` della porta o del forziere) | una chiave o un grimaldello usati. «Scassinata» = grimaldello e `sbloccata` | *C++* ✓ (chiave di Lord British sulla porta d'acciaio): `use_key`. L'uso è a due tempi («usa la chiave su…»): alla seconda chiamata `items.actor_ref` è già azzerato, e `a` è il personaggio comandato (`tel_user`) | `{"t":"chiave","obj":63,"a":1,"azione":"sbloccata","q":0,"su":98}` |
| `forziere` | `obj`, `a`, `azione` (`aperto`, `chiuso`, `sbloccato`, `chiuso_a_chiave`, `magico`), `q`, `chiave_di` (come per `porta`) | un contenitore sulla mappa (forzieri, casse, barili, cadaveri…), non le borse portate | *C++* ✓ compilato: `use_container`; l'apertura si scrive prima delle trappole | `{"t":"forziere","obj":98,"a":1,"azione":"aperto"}` |
| `trappola` | `a`, `as` (chi la fa scattare: chi apre il contenitore o chi lo rompe), `tipo` (`acido`, `veleno`, `bomba`, `gas`), `su` (`obj_n` del contenitore, se c'è) | una trappola che scatta | *Lua* ✓ (forziere rotto a pugni: `acido`; con la spada: `veleno`): `actor_use_effect`; poi il suo contesto (`causa` `trappola`, `tipo`, `su`, senza autore) va al `danno` (acido, bomba) e al `veleno` (veleno, gas), anche quando scatta mentre qualcuno colpisce il forziere | `{"t":"trappola","a":1,"as":410,"tipo":"acido","su":98}` |
| `leva` | `obj`, `a`, `azione` (`leva`, `interruttore`, `argano`), `q`, `esito` (leva e interruttore: 1 è successo qualcosa), `aperto` (argano: 1 il ponte si abbassa) | leve, interruttori e argani dei ponti levatoi | *C++* ✓ compilato: `use_switch`, `use_crank` | `{"t":"leva","obj":288,"a":1,"azione":"argano","aperto":1}` |
| `cibo` | `obj`, `a` (chi mangia), `q`, `da` (dall'onda 2, solo se c'è: il membro della compagnia nel cui zaino stava il cibo, quando non è `a`; al bivacco e col doppio clic), `riposo` (1 al bivacco), `dispensa` (al bivacco, solo se c'è: l'`obj_n` di ciò che Nuvie avrebbe preso e la dispensa sicura ha lasciato: aglio 67, uovo di drago 417, vino 115, idromele 116 o birra 117; `obj` è ciò che si è mangiato al suo posto) | un pasto. Con la comodità `dispensa_sicura` (`COMODITA.md`) al bivacco non si mangiano mai aglio e uovo né si bevono vino, idromele e birra, come nell'originale; con il doppio clic aglio e uovo si mangiano solo dopo un sì | *C++* ✓: `use_food` (chi usa l'oggetto lo mangia), `TimedRest::eat` | `{"t":"cibo","obj":129,"a":1,"q":0}` |
| `bevanda` | `obj` (115 vino, 116 idromele, 117 birra), `a`, `q`, `da` (dall'onda 2, solo se c'è: come per `cibo`) | una bevuta. L'alcol sale solo se beve il personaggio comandato (`use_food`) | *C++* ✓: `use_food` | `{"t":"bevanda","obj":117,"a":1,"q":0}` |
| `pozione` | `obj`, `a` (chi beve), `da` (chi la dà: il personaggio comandato), `col` (0 blu, 1 rossa, 2 gialla, 3 verde, 4 arancione, 5 viola, 6 bianca, 7 nera) | una pozione bevuta da un membro della compagnia | *C++* ✓ (l'Avatar dà una pozione a Dupre): `use_potion`, prima dello `switch`, alla seconda chiamata (dopo «Su chi»), con `da` da `tel_user` come per la `chiave` | `{"t":"pozione","obj":275,"a":2,"da":1,"col":1}` |
| `veleno` | `a`, `as`, `on` (1 avvelenato, 0 guarito), `compagno`, `causa` (`pozione`, `guaritore`, o dal contesto: `attacco`, `trappola`, `palude`, `campo`, `incantesimo`…), `da`, `arma`, `inc` | un cambio di stato del veleno (non le conferme su chi lo è già) | *C++* ✓ (collaudato con un contesto di prova): `Actor::set_poisoned`. La causa la dà il motore (pozioni, `U6OP_CURE`) o il contesto del Lua ✓ (Veleno lanciato dall'Avatar: `incantesimo` con `da` e `inc`; trappola di un forziere: `trappola` con `tipo` e `su`); dal Lua anche `attacco` (i mostri velenosi), `palude`, `campo` (campo velenoso), `morte_avatar` (le cure della sequenza della morte) | `{"t":"veleno","a":1,"as":410,"on":1,"compagno":1,"causa":"attacco","da":2,"arma":45}` |
| `riposo` | `esito` (`ok`, `negato`); con `ok`: `min` (minuti di gioco passati), `guardia` (attore di guardia, 0 nessuno), `pasti` (quanti hanno mangiato), `cura` (1 se il riposo poteva guarire), `canto` (solo se c'è: il numero della strofa che il bardo ha cantato, §10.5), `dispensa` (solo se c'è: quante volte la dispensa sicura ha lasciato l'aglio, l'uovo di drago o una bevanda, anche a chi poi è rimasto senza pasto); con `negato`: `motivo` (`combattimento`, `veicolo`, `citta`, `nemici`, `altri`, `solitario`, `spazio`, `cavallo`, `altro`) | un bivacco, o un bivacco rifiutato e perché | *C++* ✓ (`negato`): `TimedRest::~TimedRest`, `Events::rest` | `{"t":"riposo","esito":"negato","motivo":"combattimento"}` |
| `locanda` | `png` | una notte in locanda | *C++* ✓ compilato: `U6OP_SLEEP` | `{"t":"locanda","png":83}` |
| `furto` | `a` (chi prende), `obj`, `q`, `qta` (1 per gli oggetti non impilabili), `colto` (1: qualcuno ha gridato «Al ladro!»); per il borseggio anche `vittima` (l'attore derubato) e `inc` (70) | un oggetto non tuo preso in superficie, o rubato con l'incantesimo Borseggio | *Lua* ✓ (un boccale nella sala da pranzo del castello): `actor_get_obj` (`L:actor.lua`); il borseggio in `magic/circle_05/pickpocket.lua` (compilato) | `{"t":"furto","a":1,"obj":120,"q":0,"qta":1,"colto":0}` |
| `raccolta` | `a` (chi prende), `obj`, `q`, `fr` (fotogramma), `qta` (1 per gli oggetti non impilabili), `px`, `py`, `pz` (da dove: la casella dell'oggetto, o del contenitore che lo teneva), `dentro` (solo se stava in un contenitore: il suo numero di oggetto), `temp` (1 se l'oggetto è temporaneo) | *onda 4.* Un oggetto passa dal mondo a un membro vivo della compagnia, comunque lo si prenda: comando Prendi, trascinamento, contenitore aperto, torcia accesa raccolta. Si aggiunge al `furto`, non lo sostituisce. Una pila presa a metà conta i pezzi presi. Niente evento fra due compagni, né per ciò che danno i dialoghi (`N:misc/obj_log.cpp`) |
| `posa` | gli stessi campi di `raccolta`; `a` è chi posa, `px`, `py`, `pz` dove, `dentro` il contenitore in cui finisce | *onda 4.* Il contrario: un oggetto della compagnia finisce a terra o in un contenitore del mondo. Niente evento per chi muore e lascia il corpo |
| `arresto` | `png` (la guardia), `resa` (1: «vieni con me», la prigione; 0: combatti, e le guardie attaccano) | una guardia ti arresta | *Lua* (compilato, non provato in partita): `caught_by_guard`, dopo la risposta | `{"t":"arresto","png":211,"resa":1}` |
| `guardie` | `causa` (`furto`; `aggressione`: un PNG che sa parlare, colpito dal giocatore, grida aiuto; `resistenza`: l'arresto rifiutato; `altro`), `qta` (guardie mandate ad arrestare: 0 se non ce ne sono entro 32 caselle) | le guardie della città in allarme (sempre con il `karma` −5 `guardie`) | *Lua* ✓ (`aggressione`, due volte, con `qta` 0 nel castello): `activate_city_guards(causa)` | `{"t":"guardie","causa":"furto","qta":3}` |
| `veicolo` | `obj` (412 nave, 414 scialuppa, 415 zattera, 423 mongolfiera), `azione` (`sale`, `scende`, `gonfia`) | si sale o si scende da un mezzo | *C++* ✓ compilato: `use_boat`, `use_balloon` | `{"t":"veicolo","obj":412,"azione":"sale"}` |
| `cavallo` | `a`, `azione` (`sale`, `scende`) | un membro monta o smonta | *C++* ✓ compilato: `use_horse` | `{"t":"cavallo","a":1,"azione":"sale"}` |
| `portale` | `tipo` (`blu`, `rosso`), `q`, `px`, `py`, `pz` (destinazione) | la compagnia entra in un portale lunare | *C++* ✓ compilato: `enter_moongate` | `{"t":"portale","tipo":"rosso","q":8,"px":307,"py":352,"pz":0}` |
| `sfera` | `obj` (87), `a`, `q` (la destinazione del portale rosso, 0-24), `px`, `py`, `pz` (dove compare) | la Sfera delle Lune apre un portale rosso | *C++* ✓ compilato: `use_orb` | `{"t":"sfera","obj":87,"a":1,"q":13,"px":310,"py":352,"pz":0}` |
| `comparsa` | `obj` (la specie), `qta`, `al` (allineamento dell'uovo, 0-4), `px`, `py`, `pz` (l'uovo) | nemici e animali nati da un uovo: un evento per uovo e specie | *C++* ✓ compilato: `EggManager::spawn_egg` | `{"t":"comparsa","obj":362,"qta":3,"al":2,"px":310,"py":344,"pz":0}` |
| `uso` | `cosa` (sigla), `obj`, `a`, e i campi della sigla | un uso curioso di un oggetto: `cosa` ha lo stesso nome della metrica `curiosita/<cosa>` dei traguardi (`traguardi_verificati.md`) | *C++* ✓ compilato (sigle qui sotto) e *Lua* (`telescopio`, `colpo_lb` ✓, `specchio_rotto` ✓, `arma_perduta`) | `{"t":"uso","cosa":"campo_runa","obj":242,"a":1,"runa":0}` |
| `salvataggio` | `slot`, `auto` (1: salvataggio automatico) | una partita salvata; dalla F6.8 mai con `slot` 1 in Ultima VI, perché il «Salvataggio Originale» è protetto (`NuvieEngine::saveGameState` la rifiuta) | *C++* ✓: `SaveGame::save` | `{"t":"salvataggio","slot":2}` |
| `caricamento` | `slot` (1 = il «Salvataggio Originale», il salvataggio del pacchetto originale), `originale` (1: il salvataggio del gioco originale), `nuova` (1: una partita nuova, senza `slot`) | un caricamento riuscito: è sempre il primo evento del ramo nuovo, con `gm` del punto caricato; le `comparsa` delle uova schiuse durante il caricamento vengono subito dopo, nello stesso ramo. `nuova`: la partita comincia da capo (all'avvio dopo la creazione del personaggio, o Ctrl+L senza un ultimo salvataggio): **non viene da nessun ramo**, ed è una campagna nuova, che per il cronista apre una partita nuova (§7) | *C++* ✓: `SaveGame::load`, `load_original`; `load_new` ✓ (Ctrl+L due volte: rami 2 e 3, `caricamenti` 2 e 3) | `{"t":"caricamento","slot":2}`, `{"t":"caricamento","nuova":1}` |
| `trucco` | `cosa` (`modo_trucchi`, `dio`, `lancio_illimitato`, `menu_iolo`, `iolo_oggetti`, `iolo_flag`, `iolo_attributi`, `iolo_karma`, `alt`), `aiuto` (1: un trucco vero, D6a), `codice` (per `alt`) | un trucco, e se fa della partita una partita «con aiuti» | *C++* ✓: campionati a ogni fotogramma (`are_cheats_enabled`, `is_god_mode_enabled`, `has_unlimited_casting`), codici ALT (`Events::alt_code`), dialogo con Iolo (PNG 4) | `{"t":"trucco","cosa":"iolo_oggetti","aiuto":1}` |

**Le sigle di `uso`:**

| `cosa` | Campi in più | Da dove |
|---|---|---|
| `campana` | | `use_bell` |
| `campo_runa` | `runa` (0 Onestà … 7 Umiltà) | `use_rune`, «Done!»: il mantra giusto davanti al campo di forza |
| `pesce` | | `use_fishing_pole`, preso (anche se non si porta) |
| `buca`, `fontana_scavata`, `pepita_scavata` | | `use_shovel` |
| `desiderio` | `ok` (1: esaudito), `cibo` (1: ha chiesto del cibo) | `use_fountain` |
| `papera` | | `use_rubber_ducky` |
| `sfera_ferita`, `sfera_vista` | | `use_crystal_ball` |
| `strumento`, `nota` | `nota` (il tasto 0-9: la canzone di Selganor si riconosce dalla sequenza) | `play_instrument` (anche il clavicembalo) |
| `latte`, `acqua`, `burro`, `miele` | | `fill_bucket` (mucca, pozzo), `use_churn`, `use_beehive` |
| `sherry_cavallo`, `behlem_cavallo` | | `use_horse` |
| `ventaglio`, `sestante`, `sguardo_gemma` | | `use_fan`, `use_sextant`, `use_peer_gem` |
| `meridiana_notte` | | `look_clock`: guardare una meridiana di notte |
| `specchio` | | `look_mirror`: «You can see yourself!» |
| `polvere`, `cannone` | | `use_powder_keg`, `use_cannon` |
| `mongolfiera` | | `use_balloon_plans`: la mongolfiera costruita |
| `telescopio` | | *Lua*: `use_telescope` (`L:usecode.lua`), quando si sceglie la direzione |
| `colpo_lb` | `da`, `das`, `compagnia`, `arma` (chi colpisce; `a` è lo stesso autore) | *Lua* ✓: `actor_hit` su Lord British (`L:actor.lua`, obj 409), che non si può ferire; di solito segue il suo colpo da 255 |
| `specchio_rotto` | `da`, `das`, `compagnia`, `arma` (chi lo rompe; `a` è lo stesso autore) | *Lua* ✓: lo specchio rotto in `actor_hit` (con il `karma` −10 `specchio`) |
| `arma_perduta` | | *Lua*: la spada di vetro che va in pezzi dopo il colpo (`obj` 48) e la bacchetta che svanisce (79, 80), in `actor_attack_impl` e `combat_range_weapon_1D5F9` |

**Gli aiuti (D6a).** Solo `dio`, `lancio_illimitato` e le voci del menu di Iolo che creano oggetti (`NEW`), cambiano flag (`SETF`, `CLEARF`, il flag della missione) o attributi (`STR`, `INT`, `DEX`, `LVL`, `EXP` con un valore diverso da 0: con 0 il menu li mostra soltanto) o il karma, dopo che il menu si è aperto («humbug» dopo tre «spam», con la variabile 3 dello script a 3), portano `aiuto:1` e accendono `aiuti` in `vivo.json`. Aprire il menu (`menu_iolo`), accendere il modo trucchi (`modo_trucchi`) e i codici ALT dell'originale (`alt`, con il `codice`) si registrano con `aiuto:0`: il cronista li conta, non segnano la partita.

---

## 4. Il Lua: `telemetria(tipo, campi)`

La funzione è registrata accanto a `translate` (`N:script/script.cpp`). Negli script si chiama **sempre** con la guardia, così `ultima.dat` funziona anche su un motore che non ce l'ha:

```lua
if telemetria then
	telemetria("uccisione", {a = defender.actor_num, as = defender.obj_n, da = attacker.actor_num,
		das = attacker.obj_n, arma = weapon_obj_n, esp = exp_gained, compagnia = 1})
end
```

- `tipo` è uno dei tipi del §3; un tipo sconosciuto non si scrive (il motore lo segnala nel suo log di debug). Restituisce `true` se l'evento è in coda.
- `campi` è una tabella: chiavi come al §2, valori numeri (interi; un decimale si scrive con tre cifre), booleani (1/0) o sigle `[a-z0-9_]`. Il resto (testi, tabelle, attori, chiavi riservate o troppo lunghe) si scarta in silenzio. **Si passano i numeri**: `attacker.actor_num`, non l'attore.
- `telemetria()` senza argomenti dice se il registro scrive: serve solo per non costruire tabelle costose.
- **Il contesto per il motore.** `telemetria("contesto", {causa = "attacco", da = …, das = …, arma = …, inc = …})` copia nel motore la cima della pila del contesto d'attacco; `telemetria("contesto")` la toglie. Gli eventi che il motore scrive da sé senza conoscerne la causa (`veleno`, `morte`, `resurrezione`, `danno` di `reduce_hp`) prendono i campi del contesto che non hanno già. Il Lua la aggiorna a ogni push e pop della sua pila, e la toglie quando la pila è vuota. Il motore la toglie da sé all'inizio di un dialogo e prima di un caricamento. Una causa del motore (pozione, guaritore, trucco) vince sul contesto.
- **La causa del motore.** `telemetria("causa")` restituisce la causa che il motore ha messo per il momento (`cannone` per la palla di cannone di `CannonballEffect`, `sfera` per la sfera di cristallo), oppure `nil`: sono i due punti in cui il motore chiama `actor_hit` del Lua senza un contesto Lua.

### 4.1 La pila del contesto negli script

Gli script tengono la pila in `g_tel_ctx` (`L:init.lua`), con queste funzioni, tutte da chiamare dentro `if telemetria then`:

| Funzione | Che cosa fa |
|---|---|
| `tel_push(ctx)` | mette un contesto in cima e restituisce la profondità di prima, da ridare a `tel_pop` |
| `tel_pop(profondità)` | torna a quella profondità, togliendo anche ciò che uno script finito male ha lasciato sopra |
| `tel_reset()` | svuota la pila dove nulla può essere in corso: all'inizio di `actor_update_all` (un turno nuovo degli attori), in `magic_cast_spell` quando lancia il giocatore, in `load_game` |
| `tel_find(segno)` | il contesto più vicino alla cima con quel segno (`attacco`, `incantesimo`) |
| `tel_event(tipo, campi)` | scrive un evento aggiungendo i campi della cima che non ha; senza contesto, la causa del motore o `altro` |
| `tel_author(ev, attore)`, `tel_target(attore_o_oggetto)`, `tel_compagnia(attore)` | i campi dell'autore (`da`, `das`, `compagnia`) e del bersaglio (`a`, `as`, `compagno`, oppure `as` e `oggetto`) |

Un contesto è una tabella Lua: vanno negli eventi, e nello specchio del motore, solo `causa`, `da`, `das`, `arma`, `inc`, `compagnia`, `tipo`, `fonte`, `su`; il resto sono appunti dello script (i colpi andati a segno, il bersaglio e l'esito di un incantesimo). Dove si mette:

| Chi | Contesto | Dove |
|---|---|---|
| un attacco d'arma | `causa` `attacco`, `da`, `das`, `compagnia`, `arma` | l'involucro `actor_attack`, per tutte le uscite di `actor_attack_impl` |
| un incantesimo | `causa` `incantesimo`, `da`, `das`, `compagnia`, `inc` | `magic_cast_spell`, anche quando lo lancia un mostro dentro il suo attacco: alla fine ridà il contesto dell'attacco |
| una casella | `causa` `fuoco`, `campo`, `palude`, `trappola`, `rampicante` | `actor_tile_dmg` |
| il veleno che morde | `causa` `veleno` | `actor_update_flags` |
| il corpser | `causa` `trascinato` | `actor_corpser_regurgitation` |
| una trappola | `causa` `trappola`, `tipo`, `su` | `actor_use_effect`: anche se scatta mentre qualcuno colpisce il forziere, i danni non vanno a chi colpiva |
| un'esplosione | `causa` `esplosione`, `fonte` | `explode_obj`, per ogni barile che ne fa esplodere altri |
| la morte dell'Avatar | `causa` `morte_avatar` | `actor_avatar_death`: le cure (`veleno` spento) della sequenza |

Il `danno` e l'`uccisione` prendono l'autore dall'argomento `attacker` di `actor_hit` quando c'è, se no dal contesto. L'esperienza (`esp`) è quella che `actor_hit` calcola, anche quando il motore la butta (Colpo d'ala).

---

## 5. `vivo.json` arricchito

I campi di prima non cambiano. Quelli nuovi (`N:misc/live_state.cpp`):

*Onda 1 (15/12/2026): il motore guarda lo stato ogni secondo come prima, ma **non riscrive il file se è
uguale all'ultimo scritto**, salvo un battito ogni 5 secondi (`LIVE_STATE_BEAT`), perché l'età del file
dice ancora che il gioco è in corso (il sito: `attivo` sotto i 20 s; il cronista: la sessione finisce dopo
120 s senza stato nuovo). Il file si scrive intero o non si scrive: con il disco pieno resta quello di
prima (`write_whole_file()`).*

| Campo | Che cosa |
|---|---|
| `combattimento` | 1 se la compagnia è in modo combattimento |
| `solitario` | 1 in modalità solitaria |
| `vento` | la direzione del vento con la codifica di OBJLIST 0x1bfa: 0 N, 1 NE, 2 E, 3 SE, 4 S, 5 SO, 6 O, 7 NO, 255 calma. (`Weather::save_wind` di Nuvie scambiava E e S; dall'onda 1 del 15/12/2026 è corretto, e il campo e il salvataggio usano la stessa codifica) |
| `dialogo` | il PNG con cui si parla (`Converse::npc_num`), 0 se nessuno |
| `passi_mezzo` | `{"piedi","cavallo","nave","scialuppa","zattera","mongolfiera"}`: passi del personaggio comandato dall'avvio del motore, per mezzo (dall'`obj_n` di chi si muove: 431 cavallo, 412, 414, 415, 423) |
| `hic` | inciampi da ubriaco («Hic!») dall'avvio del motore |
| `secondi_combattimento` | secondi in modo combattimento dall'avvio del motore, senza le pause dei menu di ScummVM |
| `aiuti` | 1 se in questa sessione del motore si è usato un trucco vero (D6a); si accende anche con il registro spento |
| `libro` | i numeri (`inc`) degli incantesimi **dentro** i libri degli incantesimi portati dalla compagnia (oggetti 58 in un 57), in ordine |
| `compagnia[].stato` | maschera: 1 avvelenato, 2 addormentato, 4 paralizzato, 8 protetto, 16 invisibile, 32 ammaliato, 64 maledetto |
| `compagnia[].obj` | l'`obj_n` del membro (431 a cavallo; lo sprite per la Mappa) |
| `inventario` | ora **cinquine** `[obj, qualità, quantità, attore, indossato]`: l'attore che porta l'oggetto (anche dentro i contenitori) e 1 se è indossato o impugnato (solo gli oggetti fuori dai contenitori possono esserlo). Chi legge i primi tre valori non cambia nulla |
| `comodita` | le scelte del menu Comodità, 1 accesa e 0 spenta, una chiave per comodità (le chiavi di `COMODITA.md`, nell'ordine del menu), e in fondo **`purista`**: 1 se ogni comodità sta al valore della modalità purista, cioè spente tutte tranne `dispensa_sicura` e `parole_accentate`, che la purista lascia come sono (contano accese o spente). Per esempio `{"dispensa_sicura":1,"portachiavi":1,"reagenti_mancanti":1,"reagenti_compagnia":1,"parole_accentate":1,"ora_lune":1,"portali_combattimento":1,"diario_gioco":1,"mappa_mondo":1,"canto_bardo":1,…,"purista":0}`, e nella purista `{"dispensa_sicura":1,"portachiavi":0,"reagenti_mancanti":0,"reagenti_compagnia":0,"parole_accentate":1,"ora_lune":0,"portali_combattimento":0,"diario_gioco":0,"mappa_mondo":0,"canto_bardo":0,"purista":1}` (dalla F6.7 le chiavi sono dieci: `mappa_mondo` e `canto_bardo` vengono dopo `diario_gioco`; chi legge le chiavi per nome non cambia nulla; dall'onda 1 c'è `barra_karma`, dall'onda 3 in fondo `segno_avatar` e `schermo_largo`, tredici in tutto: `schermo_largo` di serie è 0). Con `dispensa_sicura` a 1 al bivacco nessuno mangia l'aglio né l'uovo di drago e nessuno beve vino, idromele o birra, come nell'originale; con `portali_combattimento` a 0 (sempre, nella purista) i portali in modo combattimento fanno come nell'originale. **`purista` non è una comodità**: chi scorre le chiavi per le comodità la salta. Il campo si aggiorna a ogni scrittura, quindi anche subito dopo «Salva». |
| `nuova` | **1 se il mondo in memoria viene da una partita nuova** (`SaveGame::load_new`: «Riprendi il viaggio» senza salvataggi, un personaggio appena creato, Ctrl+L senza un ultimo salvataggio; dall'onda 3 «Riprendi il viaggio» propone il salvataggio da cui si viene, autosalvataggio compreso; Ctrl+L carica l'ultimo fatto a mano, se non lo conosce quello stesso, e comincia da capo solo se non ce n'è nessuno) di questa sessione del motore; 0 altrimenti. Vale 1 in **ogni** stato di quel mondo, dal primo scritto dopo la partita nuova fino al caricamento seguente (uno slot, il salvataggio originale, anche fallito: 0), e 0 prima di ogni caricamento. *Nota dell'8/10/2026 (F6.0b): un caricamento che fallisce non lo mette più a 0. Il mondo in memoria resta quello di prima, e `nuova` con lui (la nota a `caricamenti`, sotto)* *Nota del 9/10/2026 (F6.3): dalla F6.3 il cronista usa `nuova` anche per la riga che apre la sessione: «Comincia il viaggio (ScummVM).» invece di «Riprendi il viaggio (ScummVM).», se il tempo di gioco è nei primi `SOGLIA_VUOTA` (10) minuti dalle 8:00 del 4 luglio 161 e l'ultimo stato della partita non è dello stesso mondo (`da_capo()` e `inizio_del_viaggio()`, `mappa/cronista.py:684-704`). La scelta della partita non cambia (punto 2, sotto)* |
| `sessione` | la sessione del motore: la stessa `s` degli eventi del registro (`"S20261001-101500-ab12"`), scritta anche a registro spento o senza `U6_TELEMETRIA`. Cambia a ogni avvio del motore (anche a ogni ritorno al launcher). |
| `ramo` | il ramo `r` del registro del mondo in memoria: 0 prima del primo caricamento, +1 a ogni caricamento riuscito, partite nuove comprese, anche a registro spento (§1). Il `caricamento` che ha aperto questo mondo ha `s` = `sessione` e `r` = `ramo`; gli eventi scritti mentre questo stato vale hanno gli stessi due. Un caricamento fallito fa crescere `caricamenti` e non `ramo`. *Nota dell'8/10/2026 (F6.0b): ora un caricamento fallito non fa crescere nessuno dei due (la nota a `caricamenti`, sotto)* |
| `canto`, `cantore` | *F6.7*: il numero dell'ultima strofa che il bardo ha cantato al bivacco in questa sessione del motore e il numero del bardo (4 Iolo, 66 Gwenno, 113 Leodon); 0 e 0 prima di ogni canto, e di nuovo a ogni avvio del motore. Formato, regole e uso del cronista al §10.5 e al §10.6. |

I contatori (`passi_mezzo`, `hic`, `secondi_combattimento`, come `morti_sessione` e `caricamenti`) contano dall'avvio del motore: il cronista fa la differenza fra due campioni.

**`caricamenti`** (c'era già) conta le volte in cui il mondo è stato rimpiazzato dall'avvio del motore: i caricamenti di uno slot e del salvataggio originale **e le partite nuove** (`load_new`, da questa revisione). Cresce appena il mondo viene svuotato, prima di sapere se il caricamento riesce: un caricamento fallito lascia un mondo vuoto, che non va confrontato con lo stato di prima. Così, finché nessun caricamento fallisce, `caricamenti` è uguale al ramo `r` del registro (anche a registro spento), che ora `vivo.json` scrive anche da sé (`ramo`); un caricamento fallito lo fa crescere e il ramo no. *Nota dell'8/10/2026 (F6.0b, D48 a): non è più così. Un caricamento che fallisce si ferma prima di toccare il mondo. Lo slot controlla il file e la versione prima di `init` (`SaveGame::load`, `N:save/save_game.cpp:374-395`, dalla F6.8 `:375-396`); il salvataggio originale legge e controlla prima tutti i suoi 70 file, i 64 blocchi della superficie, i 5 dei sotterranei e OBJLIST, e solo dopo sostituisce il mondo (`load_original`, `:206-244`). `telemetry_before_load` e `live_state_loaded`, che fa crescere `caricamenti` e mette `nuova` a 0 (`N:misc/live_state.cpp:393-397`; erano le righe 389-393 prima della F6.7), vengono dopo quei controlli; il ramo cresce alla fine (`telemetry_loaded`, `N:save/save_game.cpp:271` e `:423`, dalla F6.8 `:272` e `:424`). Un caricamento fallito lascia quindi com'erano il mondo in memoria, `caricamenti`, `nuova` e `ramo`, e dà un errore vero (`NuvieEngine::loadGameState`, `N:nuvie.cpp:292-316`; all'avvio e con Ctrl+L un messaggio, `loadWithMessage`, `:338-349`). Provato nella F6.0b: a partita aperta, con OBJLIST tolto, lo slot del salvataggio originale dà il messaggio d'errore, il mondo resta intatto, `caricamenti` e `ramo` non cambiano e non nasce nessun evento (`mappa/studio/_lavoro/f6/prove/slot/LEGGIMI.txt`). Così `caricamenti` resta uguale al ramo. Resta un caso, dal codice e non provato: la partita nuova (`load_new`, `N:save/save_game.cpp:97-154`) svuota il mondo e conta il caricamento prima di aprire `LZOBJBLK` e `LZDNGBLK`, e fallisce solo se mancano quei file del gioco.*

**La partita nuova dal primo stato (contratto fra motore e cronista).** Il difetto da chiudere: dopo una partita nuova `vivo.json` si riscriveva al fotogramma dopo, il segmento con il `caricamento` `"nuova":1` fino a un secondo più tardi, e il cronista, che a ogni giro legge prima la coda e poi lo stato, trovava il primo stato della campagna nuova (4 luglio, 8:00, a 307,352) senza il segmento: lo dava alla partita corrente, ne sovrascriveva il `prec` e, all'avvio («Riprendi il viaggio» senza salvataggi), ci apriva una sessione fantasma («Riprendi il viaggio» e «Chiudi il gioco dopo 1 min.»). Ora:

1. **Il motore** (`N:misc/live_state.cpp`, `N:misc/telemetry.cpp`), alla fine di `load_new`: accoda il `caricamento` `"nuova":1` (ramo nuovo, `s` = la sessione) e **lo scrive subito** in un segmento (§1); poi, **un intervallo dopo** (`LIVE_STATE_INTERVAL`, 1 secondo, invece che al fotogramma dopo come per gli altri caricamenti), scrive `vivo.json` con `"nuova":1`, `"sessione"` = quella `s`, `"ramo"` = quel `r` e `caricamenti` cresciuto di uno. Sul disco il segmento viene quindi prima dello stato, e con un secondo di distacco: un cronista che a ogni giro elenca la coda e poi legge lo stato non può trovare lo stato nuovo senza aver già visto il segmento (a meno che fra le due letture passi più di un secondo). Tutti gli stati di quella campagna, finché non si carica altro, portano `"nuova":1` con la stessa coppia (`sessione`, `ramo`).
2. **Il cronista**: uno stato con `"nuova":1` è uno stato della campagna nuova e **non va mai alla partita che si lascia** (non ne aggiorna `prec`, non vi apre né chiude una sessione, non conta come un suo caricamento). Il **primo** stato con `"nuova":1` per una coppia (`sessione`, `ramo`) è il primo della campagna: apre la partita nuova (o riprende la partita vuota, §7); gli stati seguenti con la stessa coppia sono della stessa campagna e non riaprono nulla. Il segmento si appaia allo stato per (`s`, `r`) = (`sessione`, `ramo`): se arriva dopo lo stato (letto fra la lettura della coda e quella dello stato), o non arriva affatto (registro spento, coda piena, una `U6_TELEMETRIA` diversa da quella del sito), lo stato basta da solo.
3. **Senza i campi** (una ScummVM di prima): valgono le regole del §7, con il solo segmento, o quella dell'ora (`nuovo_inizio()`).

Esempio, il primo stato dopo Ctrl+L senza un ultimo salvataggio, con la partita di prima caricata da uno slot (`ramo` 1, `caricamenti` 1): `{"motore":"ScummVM","x":307,"y":352,"z":0,"ora":"08:00","data":"7-04-0161",…,"caricamenti":2,"nuova":1,"sessione":"S20261001-101500-ab12","ramo":2,…}`; nella coda, già prima, `{"s":"S20261001-101500-ab12",…,"r":2,"t":"caricamento","nuova":1}`.

Provato nel gioco (1° ottobre 2026, Xvfb `:70`, tutto in scratch `f55d/motore`; una spia elenca la coda e poi legge `vivo.json` ogni 2 ms, come il cronista):

- slot 11 all'avvio: `nuova` 0, `ramo` 1, `caricamenti` 1; lo stato prima del segmento, come sempre per i caricamenti di uno slot;
- Ctrl+L (partita nuova): segmento con il `caricamento` `"nuova":1` `r` 2 (e le `comparsa`), poi 1,04 s dopo il primo stato a 307,352 alle 8:00 con `nuova` 1, `ramo` 2, `caricamenti` 2, stessa `sessione`; la spia l'ha letto con il segmento già in coda;
- salvataggio nello slot 2 e Ctrl+L (che ora lo carica): `nuova` 0, `ramo` 3, `caricamenti` 3;
- avvio e «Riprendi il viaggio» senza salvataggi: il primo stato della sessione è quello della partita nuova (`nuova` 1, `ramo` 1, `caricamenti` 1), 1,02 s dopo il suo segmento;
- le due prove del revisore con `gioca.sh` e il cronista su una copia del sito, due volte ciascuna, con il cronista di prima della correzione: Ctrl+L dopo una partita alle 8:40 lascia alla partita 1 il suo `prec` (412,306, 8:43) e apre la partita 2 `nuovo_inizio`; il rilancio con «Riprendi il viaggio» non mette nessuna sessione in più nella partita 1. Lo stesso con una copia del cronista che l'agente CRONISTA stava correggendo in parallelo (quella che legge `nuova`, `sessione` e `ramo`: `registro.mondo()`, `registro.da_nuova()`), anche con il registro spento, cioè senza nessun segmento: la partita 2 la apre lo stato da solo.

---

## 7. Note per il cronista

- Leggere solo `SEG-*.jsonl`; i `.tmp` sono segmenti in scrittura.
- La chiave unica è `(s, n)`: un segmento letto due volte non conta due volte. Cancellare i segmenti solo dopo il commit.
- La testata porta l'Avatar del **primo** evento del segmento; un caricamento chiude sempre il segmento prima, quindi un segmento non mescola due partite.
- `caricamento` è il primo evento di un ramo nuovo; il suo `gm` è il punto caricato. Gli eventi dei rami precedenti della stessa partita con `gm` oltre quel punto diventano abbandonati (§2.7).
- **`caricamento` con `"nuova":1`** è una partita cominciata da capo (`load_new`: la partita nuova dal menu, o Ctrl+L senza un ultimo salvataggio), cioè **una campagna nuova**. La riga di `rami` che apre (il primo evento di un ramo nuovo, o un caricamento dentro una riga per un motore che non cambia ramo) ha origine `nuova`: **non ha padre** e non abbandona nulla. Il suo `gm` (il 4 luglio 161 alle 8:00) è prima di tutta la partita che si lascia: nella stessa partita, anche con lo stesso nome dell'Avatar, la radice nuova ne abbandonerebbe l'intera storia. Per questo la partita della riga non la danno le regole dei rami nuovi (`registro.decidi()`), ma il cronista (`registro.decidi_nuova()`, `nuove_per()`, `lega()`; `Cronista.scegli_partita()`):
  - con il **primo stato scritto dopo il segmento** (entro `ATTESA_NUOVA`, 120 secondi, e al più `MARGINE_NUOVA`, 60 minuti di gioco, dopo l'inizio della partita nuova: non uno stato di prima, né un salvataggio caricato subito dopo) apre **una partita nuova**, origine `nuovo_inizio` (o quella che gli danno le regole di sempre quando una partita la aprono loro: `prima`, `incompatibile`), **anche se la partita corrente è avanti meno dell'ora** che `nuovo_inizio()` chiede quando l'evento non c'è. Il motore scrive il segmento della partita nuova subito, e il primo stato della partita nuova un secondo dopo; lo stato stesso porta `"nuova":1` con `sessione` e `ramo` (§5, «La partita nuova dal primo stato»): uno stato della campagna nuova, anche letto prima del suo segmento, non va mai alla partita di prima;
  - **a meno che** la partita che le regole di sempre danno a quello stato sia **vuota** (`Cronista.partita_vuota()`): **mai uscita dall'avvio del gioco**, cioè tutti i minuti di gioco che se ne sanno (il primo stato dell'impronta, `visto_fino`, gli estremi dei suoi rami nel registro) stanno fra le 8:00 e le 8:10 del 4 luglio 161. La soglia è `cronista.SOGLIA_VUOTA` = 10 minuti di gioco dall'avvio (`cronista.AVVIO`), la stessa finestra di `nuovo_inizio()`: una partita così ha solo ciò che la partita nuova rifà (il primo stato, le uova, i primi colpi ai gargoyle, al più un salvataggio di quei minuti), e la partita nuova la riprende; il tentativo di prima resta nei rami, abbandonato. Senza nessun minuto noto una partita non è vuota. Le righe del diario e le statistiche di quei minuti restano alla partita ripresa;
  - finché il cronista non sceglie, il segmento aspetta nella coda, al più `ATTESA_NUOVA` secondi (ScummVM ferma in un suo menu non scrive stati). Poi, o se il cronista si ferma (`ultimo`), la partita vuota più recente con quel nome; se non c'è, la riga resta **orfana** (partita NULL) e la adotta solo una partita corrente vuota (`adotta_orfani()`: per esempio quella che il sito fa nascere con «nuova»), mai una partita con una storia.
  
  Senza l'evento (il registro spento; una ScummVM di prima) resta solo `nuovo_inizio()`: la data di partenza del gioco con la partita avanti più di un'ora.
- `persi` nella testata conta gli eventi persi **dal segmento precedente della stessa sessione** (§2), poi il contatore riparte da 0: le perdite di una sessione sono la **somma** dei `persi` delle sue testate, non il massimo. Un segmento letto due volte (stessa `(s, n)` del primo evento) non va contato due volte.
- **Gli eventi di un colpo d'arma che uccide sono consecutivi** (`n` di seguito), sempre in quest'ordine: [`karma` −5 `caduto`, se la vittima è della compagnia] → `danno` → `uccisione` (o `nave_perduta`) → `morte` → `attacco` (`colpito`); un colpo che non uccide dà `danno` → `attacco`, e il veleno che il colpo porta viene dopo l'`attacco`. Senza arma (incantesimi, trappole, caselle, veleno) manca solo l'`attacco`. Vale per tutti, l'Avatar compreso (fino alla revisione del 30/09 sera la sua `morte` veniva prima del `danno`). Per appaiarli con sicurezza: stessa `s`, `n` consecutivi, stesso `a`; la `morte` del motore ha anche gli stessi `da`, `das`, `arma`, `inc`, `causa` del contesto. La `resurrezione` dell'Avatar (`lord_british`) arriva dopo, al primo fotogramma in cui ha di nuovo PF.
- Un evento senza un campo facoltativo vuol dire «non si sa», non zero.
- **L'istante reale degli eventi** (onda 1 dell'audit del 15/12/2026, rilievo 6) è l'avvio stimato della sessione del motore più `ms`/1000; l'avvio è il minimo, sui segmenti, di mtime − `ms`/1000. Ma `ms` è monotono e **sta fermo mentre il PC è sospeso**, l'orologio no: una stima che supera l'avvio di più di `SALTO_OROLOGIO` (30 s) è un risveglio, e da quel segmento in poi vale la stima nuova (`registro.avvio_di()`; nella tabella `registri` resta il minimo). Così le battaglie a cavallo di una sospensione non si spezzano e gli eventi non finiscono nella sessione sbagliata.
- **I numeri nei campi propri** oltre 2^53 in valore assoluto (e infiniti) diventano `null` quando l'evento si registra (`registro.numeri_sicuri()`): non stanno in un double, e PHP e JavaScript non li leggerebbero.
- **I contatori dello stato** (`caricamenti`, `passi_mezzo`, `hic`, `secondi_combattimento`), che contano dall'avvio del motore: un cronista che riparte a gioco acceso (o dopo un giro scartato) riprende la base dall'ultimo stato che la cronaca ha della stessa `sessione` del motore (`Cronista.semina_motore()`), e non li risomma (rilievo 5). I campi di `vivo.json` di un tipo diverso da quello atteso si tolgono prima di leggere lo stato (`normalizza_stato()`, rilievo 23).

---

## 8. Le conversazioni: un file per dialogo (F5.6b)

*6 ottobre 2026 · agente MOTORE della F5.6b · proposta 21 di `PROGETTO_F5.md` (registro delle conversazioni e «parole mai chieste»).* Il codice sta in `N:misc/telemetry.cpp` (la parte «conversation files»), con gli agganci in `N:core/converse.cpp` (`start`, `print`, `continue_script`, `stop`) e in `N:core/converse_interpret.cpp` (`U6OP_ASK`, `U6OP_KEYWORDS`).

**A differenza degli eventi, questi file portano i testi del gioco**: le righe che il giocatore ha letto, tradotte, e quello che ha scritto. Stanno in `privato/` e non escono mai (`pubblica.sh` non tocca `privato/`); il cronista li assorbe in `cronaca.sqlite` e li cancella.

### 8.1 Accensione, cartella, tetto

- **La cartella.** `U6_CONVERSAZIONI` la nomina. Se la variabile non c'è, è la cartella `conversazioni` **accanto alla coda** di `U6_TELEMETRIA` (`…/privato/telemetria` → `…/privato/conversazioni`). `U6_CONVERSAZIONI` presente ma vuota: nessun file. Senza l'una e senza l'altra: nessun file. Il motore crea la cartella alla prima conversazione da scrivere (un livello solo, come per la coda).
- **`gioca.sh`** la esporta sempre: di serie `$(dirname "$U6_TELEMETRIA")/conversazioni`, cioè `$SITO/privato/conversazioni/`, e crea la cartella (nasce 2750 come le altre di `privato/`, i file 640). `U6_CONVERSAZIONI= ./gioca.sh` spegne le sole conversazioni; `U6_CONVERSAZIONI=CARTELLA` ne sceglie un'altra.
- **L'interruttore è quello del registro** (§1): la voce «Registro degli eventi» delle Opzioni di gioco, con il file `interruttore` della cartella della coda che vince all'avvio. Spento, non si scrive nessun file, e la conversazione aperta e quelle in attesa si buttano: una scelta, non una perdita, quindi non contano in `persi`. Con la sola `U6_CONVERSAZIONI` (senza `U6_TELEMETRIA`) le Opzioni non mostrano la voce e vale la chiave `ultima6/event_log`, accesa di serie.
- **Il nome.** `CONV-<sessione>-<n a 6 cifre>.json`, per esempio `CONV-S20261006-231142-4696-000002.json`: `<sessione>` è la `s` degli eventi, `n` parte da 1 a ogni sessione e cresce di 1 a ogni conversazione **registrata** (a registro spento non avanza). **Scrittura atomica** come i segmenti: `NOME.tmp` rinominato; il cronista legge solo `CONV-*.json`. Il contenuto è **un oggetto JSON su una riga**, con `\n` in fondo, tutto ASCII: ogni carattere fuori da 0x20-0x7e è `\u00XX`.
- **Quando.** Alla fine della conversazione, nello stesso punto di `dialogo_fine` (`Converse::stop`, quando si chiude davvero), quindi di solito entro lo stesso secondo del suo segmento, prima o dopo. Anche una conversazione **interrotta** si scrive, con `"interrotta":1` e le righe fino a lì: il motore chiuso durante il dialogo (anche dalla finestra o con un SIGTERM, ✓) o un caricamento cominciato durante il dialogo (`telemetry_before_load`: compilato, non visto, perché ScummVM non lascia caricare mentre si parla).
- **Il tetto.** Come la coda (§1): alla prima scrittura il motore conta i `CONV-*.json` della cartella, poi conta i propri; a **5000** smette di scrivere, lo dice una volta nel log (`Nuvie: N conversation files are waiting in …`) e riconta ogni 30 secondi. Intanto tiene in memoria fino a **100** conversazioni, che scrive appena c'è posto, anche senza dialoghi nuovi (ci riprova a ogni fotogramma, recontando al più ogni 30 s). Una conversazione oltre le 100, un file che non si riesce a scrivere o una cartella che non si può creare sono perdite: le conta `persi` nel file scritto dopo, **solo quelle dal file precedente** (come la testata dei segmenti, §2).
- **Il tetto di una conversazione.** Oltre 2000 righe o 256 KiB di testo il resto non si registra, e il file porta `"troncata":1`.

### 8.2 I campi

```json
{"s":"S20261006-230132-903a","n":1,"motore":"ScummVM","npc":4,"avatar":"Avatar","ms_inizio":21702,"ms_fine":118951,
 "gm_inizio":78160951,"gm_fine":78160951,"x":411,"y":306,"z":0,"r":1,"domande":7,"parole":6,
 "righe":[
  {"chi":"narratore","testo":"Vedete il vostro vecchio amico Iolo.","evidenziate":[]},
  {"chi":"png","testo":"\"Allora, Avatar, vi serve aiuto per qualcosa? O magari avete tempo per una storia, eh?\"","evidenziate":["aiuto","storia"]},
  {"chi":"avatar","testo":"nome","parola":"nome","risposta":1,"chiavi":"nome,name","evidenziate":[]},
  {"chi":"png","testo":"\"Iolo è l'unico nome che ricordi di aver mai avuto.\" (Lo pronuncia 'Iò-lo'.)","evidenziate":[]},
  {"chi":"avatar","testo":"aiuto","parola":"aiuto","risposta":1,"chiavi":"aiut,help","evidenziate":[]},
  {"chi":"png","testo":"\"Se volete che raccolga tutto il nostro oro perché lo portiate voi, basta dirlo.\"","evidenziate":["raccolga"]},
  {"chi":"png","testo":"\"Oppure posso dividerlo in parti uguali, se preferite.\"","evidenziate":["dividerlo"]},
  {"chi":"avatar","testo":"yzzy","parola":"yzzy","risposta":0,"evidenziate":[]},
  {"chi":"png","testo":"\"Chiedetelo a Shamino.\"","evidenziate":[]},
  {"chi":"avatar","testo":"bardo","parola":"bardo","risposta":1,"chiavi":"bard","evidenziate":[]},
  {"chi":"png","testo":"\"Avete mai sentito 'Pietre', il brano che composi qualche anno fa?\"","evidenziate":[]},
  {"chi":"avatar","testo":"N","evidenziate":[]},
  {"chi":"png","testo":"\"Oh, dovreste farvelo insegnare da mia moglie Gwenno, prima o poi.\"","evidenziate":["gwenno"]},
  {"chi":"avatar","testo":"","risposta":1,"chiavi":"addi,arri,ciao,bye","evidenziate":[]},
  {"chi":"png","testo":"\"Prima o poi devo raccontarvi quella storia su Dupre...\"","evidenziate":[]}],
 "chieste":["nome","aiuto","yzzy","bardo"],
 "evidenziate_non_chieste":["storia","raccolga","dividerlo","gwenno"]}
```

(Un dialogo vero con Iolo, accorciato e con le righe spezzate qui per leggerlo: nel file è una riga sola; `domande` e `parole` sono quelle del dialogo intero. Il congedo con Invio, `"testo":""` con `risposta` 1 e le chiavi `addi,arri,ciao,bye`, è quello della seconda prova con Iolo.)

| Campo | Che cosa |
|---|---|
| `s` | la sessione del motore, la stessa `s` degli eventi |
| `n` | la conversazione nella sessione, da 1. **`(s, n)` è la chiave unica**, come nel nome del file |
| `motore` | sempre `ScummVM` |
| `npc` | l'attore con cui si parla, `Converse::npc_num`: lo stesso `png` di `dialogo_inizio` e `dialogo_fine`. Per le guardie e i fuochi fatui è l'attore temporaneo (oltre 200) |
| `script` | solo se è diverso da `npc`: lo script che parla (`Converse::script_num`: 202 le guardie, 201 i fuochi fatui) |
| `avatar` | il nome dell'attore 1 all'inizio, come nella testata dei segmenti (i byte fuori da 0x20-0x7e come `\u00XX`) |
| `ms_inizio`, `ms_fine` | millisecondi reali dall'avvio del motore, come `ms` degli eventi: `ms_inizio` è lo stesso `ms` di `dialogo_inizio`, `ms_fine` quello di `dialogo_fine` ✓ (con lo stesso `s`: così file ed eventi si appaiano). In una conversazione `interrotta` `ms_fine` è il momento della chiusura |
| `gm_inizio`, `gm_fine` | minuti di gioco (§2) all'inizio e alla fine. Mentre si parla il tempo del gioco è fermo: di solito sono uguali |
| `x`, `y`, `z` | dove stava il personaggio comandato all'inizio (come gli eventi) |
| `r` | il ramo all'inizio: con `gm_inizio` dice, come per gli eventi, se la conversazione è in un ramo poi abbandonato (§2.7 del progetto) |
| `domande`, `parole` | gli stessi valori di `dialogo_fine` ✓: le volte che il gioco ha chiesto di scrivere (`ASK`, anche l'ultima, quella del congedo) e le parole chiave che hanno avuto risposta (non il jolly `*`) |
| `interrotta` | solo se c'è: 1, la conversazione non è finita (8.1) |
| `troncata` | solo se c'è: 1, oltre 2000 righe o 256 KiB |
| `persi` | solo se c'è: le conversazioni perse dal file precedente della sessione (8.1) |
| `righe` | le righe, in ordine (qui sotto) |
| `chieste` | le `parola` delle domande dell'Avatar, una volta sola, nell'ordine in cui sono state chieste per la prima volta (le domande vuote no) |
| `evidenziate_non_chieste` | le parole evidenziate in questa conversazione (le `evidenziate` di tutte le righe, una volta sola, in ordine) che **nessuna domanda di questa conversazione** ha chiesto, con la regola del 8.3 |

**Le righe:**

| Campo | Che cosa |
|---|---|
| `chi` | `png`: una riga del gioco che comincia con le virgolette, le parole del PNG (quel che le segue sulla stessa riga, come «(Lo pronuncia 'Iò-lo'.)», resta con lei); `narratore`: le altre righe del gioco (la descrizione «Vedete …», le azioni come «Dupre lo interrompe.» o «Lord British leva la mano, e tutta la vostra compagnia è risanata!», gli elenchi delle botteghe «1) Pagnotta»); `avatar`: quello che ha scritto il giocatore |
| `testo` | il testo della riga (qui sotto, «Il testo») |
| `parola` | solo nelle **domande** (le righe dell'Avatar scritte dove il gioco chiede «dite:», cioè a un `ASK`) non vuote: il testo in minuscolo. Le altre righe dell'Avatar (un sì o un no, un numero, un nome chiesto dallo script) non sono domande e non l'hanno |
| `risposta` | solo nelle domande, anche vuote: 1 se ha risposto una parola chiave dello script (non il jolly `*`), cioè il caso in cui il motore scrive l'evento `parola`; 0 se ha risposto il jolly («Non posso aiutarvi in questo», «Chiedetelo a Shamino») o nessuno. «guarda», a cui risponde il motore con la descrizione del PNG, ha 0 |
| `chiavi` | solo con `risposta` 1: l'elenco delle parole chiave dello script che ha risposto, così com'è (`"lavo,mest,job"`, `"port,piet,nera,orb,lun,moon,gate,ston,blac"`): due parole con lo stesso elenco sono sinonimi per quel PNG |
| `evidenziate` | sempre (anche vuoto): le parole chiave evidenziate nella riga, in minuscolo, nell'ordine, senza ripetizioni. Una parola è la sequenza di lettere dopo la `@` dello script, **con le accentate**: «virtù» intera anche con la comodità `parole_accentate` spenta, che nel gioco evidenzia solo «virt» (`COMODITA.md`). Le righe dell'Avatar non ne hanno |

**Il testo** è quello che il giocatore ha letto:

- la stringa che il motore manda alla pergamena (`Converse::print`), **tradotta come la traduce** `MsgScroll::display_string` (`translate()`: «\nYou see » diventa «\nVedete »), con i simboli dello script già risolti dall'interprete (`$P` il nome dell'Avatar, `$Y`, `$Z`, `#1` i numeri, i plurali `/` e `\`);
- **senza i segni della pergamena**: `@` (la parola dopo è evidenziata: va in `evidenziate`), `*` (l'attesa di un tasto: il testo prosegue sulla stessa riga, come fa la pergamena: «"Nelle posizioni giuste, la pietra può evocare portali verso numerose destinazioni."» di Lord British è una riga sola, con un'attesa dopo la virgola ✓), `` ` `` (la lettera dopo in maiuscolo: è applicata), `\t`;
- **una riga per riga dello script** (i `\n`), non le righe in cui la pergamena va a capo da sé; spazi in testa e in coda tolti, righe vuote saltate;
- le **lettere accentate** dell'edizione italiana (i byte `[ ] | { _ =` del font del gioco, `N:misc/translation.h`) come le lettere che il font disegna: à è é ì ò ù, cioè `à è é ì ò ù` ✓ (tutte e sei viste nelle prove); gli altri byte fuori da 0x20-0x7e come `\u00XX` (Latin-1). Senza la traduzione (il gioco inglese) i sei byte restano quelli che sono;
- il testo fra `<` e `>`, che la pergamena scrive con le rune gargoyle, resta com'è, parentesi comprese (negli script di Ultima VI non capita).

Le righe dell'Avatar hanno il testo **come è stato scritto**, prima che il motore cambi la risposta vuota in «bye»: una domanda a cui si è risposto con Invio da solo ha `testo` `""` e nessuna `parola` (il gioco la prende per «bye»: di solito `risposta` 1 con le chiavi del congedo); a una domanda sì/no c'è la lettera mostrata (`S` o `N`: con la traduzione il motore accetta S per sì); a un numero, il numero (`""` se Invio da solo). Le lettere che il gioco ignora (per esempio una parola scritta mentre aspetta un sì o un no) non ci sono, come non compaiono sullo schermo.

### 8.3 Parole chieste e mai chieste (regola per il cronista)

La regola è quella del gioco: negli script **una parola chiave conta al più quattro lettere** (`traduzione/dialoghi.po`: «contano solo le prime 4 lettere») e risponde a ogni domanda che **comincia** con lei, senza badare alle maiuscole (`ConverseInterpret::check_keywords`); qui anche senza badare agli accenti.

- **La chiave** di una parola: le sue prime quattro lettere, in minuscolo, con le accentate come vocali semplici («virtù» → `virt`, «raccolga» → `racc`, «tè» → `te`).
- Una parola evidenziata `w` è **chiesta** in una conversazione se una domanda non vuota di quella conversazione:
  1. comincia con la chiave di `w` (in minuscolo e senza accenti: «ripeti» chiede «ripeta», «virtu» e «virt» chiedono «virtù»; «ra» non chiede «raccolga», e il gioco infatti non risponde), oppure
  2. ha `risposta` 1 e una delle sue `chiavi` (separate da virgole, non vuote, non `*`) è l'inizio di `w` senza accenti: «pietra», a cui ha risposto «port,piet,nera,orb,lun,…», chiede anche «lune» e «porta»; «lavoro» (`lavo,mest,job`) chiede anche «mestiere».
- `evidenziate_non_chieste` applica questa regola dentro la conversazione. Per `parole_png` (le parole di un PNG in tutte le conversazioni di una partita) il cronista fa lo stesso su tutte le domande allo **stesso `npc`** della partita: una parola vista in una conversazione e chiesta in un'altra (anche prima) è chiesta. Per i PNG temporanei (`npc` oltre 200, le guardie) conviene raggruppare per `script`.

### 8.4 Prove nel gioco

6 ottobre 2026, Xvfb `:60`, tutto in scratch (`f56b/motore`: copie dei salvataggi di prova delle fasi passate, preparate con `prova.py`, un sito finto per le cartelle; mai i salvataggi veri né `~/.config/scummvm`); `make -j` pulito, senza avvisi.

| Prova | Esito |
|---|---|
| **Iolo** (compagno, slot 11) | due dialoghi. Il primo, 24 righe: il saluto con «aiuto» e «storia» evidenziate; «nome», «aiuto», «lavoro», una parola sbagliata (`risposta` 0, risponde il jolly), «bardo» con il sì/no (`N`), «storia» con Dupre che interrompe (riga del narratore), il congedo con Invio. È é ì ò ù tutte giuste («è», «perché», «così», «Iò-lo», «più»); mai chieste `raccolga`, `dividerlo`, `apprendista`, `gwenno`; `domande` 7 e `parole` 6 uguali a `dialogo_fine`. Il secondo: «mestiere» risponde con l'elenco `lavo,mest,job`, «virtu» (senza accento) ha `risposta` 0 da Iolo, il congedo con Invio ha `risposta` 1 |
| **Lord British** (slot 20, sala del trono) | il quiz del Compendio (tre risposte giuste, con le loro `chiavi`), la chiave che dà (evento `scambio` `nuovo` 64), il lungo racconto (11 attese), «cura» (narratore: la compagnia risanata), «pietra» e «lune» (stesso elenco `port,piet,nera,orb,lun,…`), «ripeti», «guarda» (la descrizione, `risposta` 0), «bye»; la frase con l'attesa a metà è una riga sola; mai chieste `santuari`, `virtù`, `geoffrey` (all'accentata), chieste `cura` e `ripeta` |
| **Cullen il fornaio** (slot 21, con acquisto) | «lavoro», «compra» tre volte: gli elenchi «1) Avatar…», «1) Pagnotta…» (narratore), le scelte con i numeri e con Invio vuoto, l'Avatar senza oro («Torta? Ma non potete permettervene nemmeno un pezzo!»), il sì `S` e il no `N`, l'acquisto di Dupre (eventi `scambio` 88 tolto e 128 nuovo); risposta condizionata dal flag 235: «Salve a voi» la prima volta, «Salve di nuovo» la seconda, e «amici miei» con la compagnia; le lettere scritte mentre il gioco aspettava un sì/no non ci sono |
| **Chiusura durante un dialogo** (SIGTERM) | file con `"interrotta":1` e le righe fino a lì, `ms_fine` alla chiusura |
| **Interruttore** `spento` | nessun file (e nessun segmento) |
| `U6_CONVERSAZIONI=` (vuota) | nessun file; i segmenti sì |
| senza `U6_CONVERSAZIONI`, coda in `altro/coda` | il file in `altro/conversazioni/` |
| **Tetto** (5000 file `CONV-finto-*.json`) | nessun file, l'avviso una volta nel log; tolti i finti, il file arriva da solo dopo 27 s, con il suo `n` |

Non provati nel gioco: un caricamento durante un dialogo (ScummVM non lo permette), la perdita oltre 100 conversazioni in attesa (`persi`), lo spegnimento dalle Opzioni a metà sessione (stesso punto del registro, che butta anche i segmenti in memoria), le guardie (`script`).

### 8.5 Note per il cronista

- Leggere solo `privato/conversazioni/CONV-*.json` (i `.tmp` sono in scrittura); cancellare il file solo dopo il commit. `(s, n)` è unica: un file letto due volte non conta due volte.
- Il file arriva insieme al segmento di `dialogo_fine` della stessa conversazione (stesso `s`, `ms_fine` = `ms` di `dialogo_fine`), ma l'ordine fra i due sul disco non è fisso: il cronista non deve aspettare l'uno per l'altro.
- La partita la dà, come per gli eventi, la coppia (`s`, `r`) con `gm_inizio` (e il nome in `avatar`); una conversazione di un ramo abbandonato con `gm_inizio` oltre il punto caricato è abbandonata come i suoi eventi.
- Un campo facoltativo che manca vuol dire «non c'è» (`interrotta`, `troncata`, `persi`, `script`, `parola`, `risposta`, `chiavi`).

---

## 9. Il diario in gioco: `privato/diario_gioco.txt` (F5.7)

*7 ottobre 2026 · agente CRONISTA della F5.7 · proposta 28 di `PROGETTO_F5.md` (diario in gioco), con la correzione di `critica_meccaniche.md` (§28: nello stile originale si legge nella pergamena dei messaggi, pagina per pagina come i libri).* Qui la direzione è al contrario delle sezioni di prima: **lo scrive il cronista e lo legge il motore**. Il codice sta in `mappa/cronista.py` (classe `DiarioGioco`, funzioni `per_pergamena()`, `a_capo()`, costanti `*_DIARIO`); questo paragrafo è il contratto.

### 9.1 Dove, per chi, quando

- **Il file**: `$SITO/privato/diario_gioco.txt`, nella cartella di `vivo.json`, accanto alla coda e alle conversazioni. Per il motore, lanciato da `gioca.sh`, è `$(dirname "$U6_TELEMETRIA")/diario_gioco.txt`, come la cartella delle conversazioni (§8.1). Il cronista lo scrive solo nel sito che gli si dà (`--sito`), in `privato/`, che `pubblica.sh` non tocca e il server web non serve.
- **La partita**: quella in corso del cronista, cioè quella a cui dà gli stati (se nel frattempo è stata unita in un'altra, la viva). Prima del primo stato della sessione è la partita giocata più di recente, quella che il sito mostra di serie (`ORDER BY ultimo DESC, id DESC` fra le vive). Senza nessuna partita il file non si scrive (quello che c'era resta).
- **Quando**: a ogni giro del cronista (uno al secondo), dopo la coda e lo stato, anche a gioco fermo; e un'ultima volta quando il lanciatore lo ferma (SIGTERM). Il cronista ricompone il testo solo se è cambiato qualcosa da cui dipende (la partita, il nome dell'Avatar, le righe del diario e i passi della partita, gli appunti del sito, `dati/indizi.json`) o se il file sul disco non è più quello che ha scritto (tolto, cambiato, sostituito da un link); lo **scrive solo se il testo è diverso**. Al primo giro dopo l'avvio lo confronta con il file che trova: uguale, non lo tocca. In pratica il file cambia quando nasce una riga del diario che conta (§9.4) o un passo, o quando nel sito si cambia il livello di spoiler o si spunta un passo; le righe di sessione no. Un giro senza novità costa una lettura indicizzata (l'ultima riga del diario della partita e il suo nome) e qualche `stat`; i passi della partita corrente vengono dalla memoria del cronista, senza leggere `passi` né `traguardi` a ogni giro (la regola di `valuta_catalogo()`).
- **Scrittura atomica**: il file provvisorio `.diario_gioco.txt.<pid>.tmp` nella stessa cartella (`O_EXCL`, senza seguire link), permessi **640** qualunque sia l'umask, poi rinominato sul diario. Chi legge trova sempre un file intero, il vecchio o il nuovo, e deve leggere solo `diario_gioco.txt`.
- **Errori**: il diario non ferma mai la cronaca. Un errore (la cartella non scrivibile, una cartella al posto del file, il database occupato) si dice una volta nel log del cronista e si riprova al giro dopo.

### 9.2 La codifica: che cosa la pergamena sa stampare

- Testo semplice **ISO-8859-1**, righe chiuse da `\n` (anche l'ultima); niente `\r`, niente tabulazioni, niente spazi in testa o in coda.
- I caratteri sono **l'ASCII stampabile 0x20-0x7e tranne `` * < > ` @ [ ] | { } _ = \ ^ ~ % ``**, più le **sei accentate** della traduzione: à è é ì ò ù (0xe0 0xe8 0xe9 0xec 0xf2 0xf9). Perché quei segni no:
  - la pergamena (`MsgScroll`, `N:gui/widgets/msg_scroll.cpp`) spezza il testo in parole a `` " \t\n*<>`" `` e usa quei segni come comandi: `*` è l'attesa di un tasto (`set_page_break`), `<` e `>` passano al font delle rune e tornano, `` ` `` fa maiuscola la lettera dopo, `\t` spegne l'interruzione di pagina automatica (`parse_token`);
  - il disegno del testo (`Font::drawString`, `N:fonts/font.cpp`) prende `@` per l'inizio di una parola evidenziata e non lo disegna;
  - nel font italiano (`U6.CH`, `traduzione/charset.tsv`) `[ ] | { _ =` **sono** à è é ì ò ù: un `[` scritto nel file uscirebbe «à»; `}` e `~` hanno glifi che non sono quelle lettere;
  - `\ ^ %` si evitano per prudenza (`%` per un motore che passasse il testo da un `printf`).
- **Le accentate le converte il motore** nei byte del font, quando la traduzione è attiva (`translation_active()`): à → 0x5b, è → 0x5d, é → 0x7c, ì → 0x7b, ò → 0x5f, ù → 0x3d (`charset.tsv`, `N:misc/translation.h`). Senza traduzione stampi la vocale semplice. Un byte da 0x80 in su lasciato com'è disegnerebbe un glifo della metà alta del font, cioè una runa (`U6Font::drawChar`).
- **Il resto lo traslittera il cronista** (`per_pergamena()`, tabella `SOSTITUZIONI_DIARIO`): « » “ ” → `"`, ’ ‘ → `'`, … → `...`, – — → `-`, **È → `E'`** (come dice il glossario: nel font non c'è la È maiuscola; così anche À Ì Ò Ù), á í ó ú → à ì ò ù, `[ ]` e `{ }` e `< >` → `( )`, `|` e `\` → `/`, `_` → spazio, `=` e `~` → `-`, `%` → ` per cento`; le altre lettere perdono i segni (ä → a), quel che resta si toglie.

### 9.3 La riga e la pagina

- **Al più 17 caratteri per riga.** La pergamena dei messaggi dello stile originale è di **17 colonne per 10 righe** di glifi 8×8 (`MSGSCROLL_U6_WIDTH`, `MSGSCROLL_U6_HEIGHT` in `N:gui/widgets/msg_scroll.h`; è la finestra dell'originale, 136 pixel). Il cronista va a capo da sé fra le parole come farebbe la pergamena (una parola che non ci sta va alla riga dopo, `can_fit_token_on_msgline`), e spezza con il trattino una parola più lunga di 17 (`Precipitevolissi-`). Quindi **una riga del file è una riga della pergamena**: il motore la stampa seguita da `\n` e non va mai a capo da sé.
- Una riga lunga **esattamente** 17 riempie la riga della pergamena. Se la pergamena è in modo input (o in conversazione), `parse_token` aggiunge dopo una riga così una riga vuota per il cursore: il diario va stampato in modo normale, come i libri.
- Nello **stile nuovo** (`MsgScrollNewUI`: font proporzionale, 18 colonne di 7 pixel meno 8) le righe di 17 ci stanno quasi sempre; una che non ci sta va a capo da sé.
- **Le pagine le fa il motore**, come per i libri: `look_sign` (`N:usecode/u6_usecode.cpp`) accende `set_autobreak(true)`, stampa il testo e chiude con `"\n\t"`; la pergamena aspetta un tasto ogni 9 righe nuove (`add_new_line`, `line_count > scroll_height - 1`). Il file non ha segni di pagina.
- Le **righe vuote** del file separano le sezioni e le missioni: si stampano come una riga vuota.
- `MsgScroll::display_string` passa la stringa da `translate()`, che la sostituisce solo se è **identica** a una chiave della tabella dei messaggi (`u6it_msg.tab`): il diario intero in una stringa non lo è mai; riga per riga è improbabile, ma una riga come `Britain.` potrebbe esserlo. Il motore lo stampi senza tradurlo.

### 9.4 Il contenuto

Un diario vero (copia del sito di prova `f56c/verifica/sito/dati/main`, partita 4, spoiler «Prudente»), accorciato:

```
Diario di Avatar

CRONACA
4 luglio 161
8:01 Conoscete
Lord British a
Britain.
8:03 Traguardo
sbloccato: Primo
sangue.
8:42 Le prime
piste: Nystul vi
ha chiesto di
portare a Mariah,
…
8:46 Conoscete
Nystul a Britain.

MISSIONI APERTE
La missione
dell'Avatar
(da cominciare)
Il sovrano vuole
essere certo che
siate davvero
…
mandò.

Le prime piste
(1 passo su 5)
La pietra nera
che vi ha
…
```

(I `…` sono righe tolte qui: nel file non ci sono.) In ordine:

1. **Il titolo**: `Diario di <nome dell'Avatar della partita>` (`Diario di viaggio` senza nome), a capo se serve; poi una riga vuota.
   *Onda 2 dell'audit del 15/12/2026 (`mappa/diario_extra.py`):* fra il titolo e `CRONACA` possono venire due sezioni,
   ognuna dopo una riga vuota e con la sua riga di testa in maiuscolo: **`VOCE DI TAVERNA`**, la voce del giorno di
   gioco dell'ultimo stato (o dell'ultimo giorno che ne ha una) al livello di spoiler scelto (memoria `voci` della
   partita: il cronista la compone al primo stato di ogni giorno nuovo, da una parola evidenziata e mai chiesta, da un
   filo aperto, con «Prudente» anche dall'indizio vago, con «Tutto» da una missione non cominciata); e **`QUASI
   FATTI`**, al più tre traguardi a soglia non ancora sbloccati, dal più vicino, uno per paragrafo
   (`Metà del cammino: 3 su 4.`, o `Viandante: 45%.` per le soglie oltre 20), senza quelli che il livello di spoiler
   copre (i segreti non sbloccati solo con «Tutto»; con «Nessuno» niente traguardi con `spoiler` > 0, con «Prudente»
   niente `spoiler` 2: la regola di «Quasi fatti» della pagina Traguardi). Stanno nella
   prima sezione del motore (prima di `MISSIONI APERTE`): Esc le salta insieme alla cronaca.
   *Onda 4 (`mappa/storia.py`):* subito prima di `CRONACA`, se il sito ha `dati/capitoli.json`, la sezione **`STORIA`** (riga
   esatta, in maiuscolo): un paragrafo per ogni capitolo della trama già chiuso, col numero romano dell'ordine in cui si è
   chiuso (`III. Le otto rune`), poi quanti ne restano (`6 capitoli sono ancora da scrivere.`; con «Nessuno» `Il resto è
   ancora da scrivere.`). I titoli di quelli che mancano non ci sono mai. Sta nella prima sezione del motore anche lei.
2. **`CRONACA`**: una riga esatta, in maiuscolo. Sotto, le **ultime 30 righe significative** del diario della partita (`eventi` di `cronaca.sqlite`), **dalla più vecchia alla più recente**, nell'ordine in cui il cronista le ha scritte (dopo un caricamento la data di gioco può tornare indietro: è quello che è successo). Sono significative tutte le righe **tranne** i tipi `sessione` («Riprendete il viaggio», «Chiudete il gioco dopo…»), `resoconto` e `record` (i conti della sessione, annunciati di solito alla chiusura, che misurano il giocatore più che la storia), `schermata`, `partita` («Comincia il diario di…») e le righe «(già compiuto prima del diario)», il riepilogo di ciò che la partita portava con sé al primo stato (`NON_NEL_DIARIO`, `GIA`). Ogni riga comincia con **l'ora di gioco** (`8:40 `, senza lo zero in testa); prima della prima riga di un giorno c'è **il giorno** su una riga sua (`4 luglio 161`), ripetuto solo quando cambia. Una riga oltre 320 caratteri (`MAX_VOCE_DIARIO`) si taglia all'ultima parola e chiude con `...`. Senza righe: `Nessuna riga ancora.`
3. Una riga vuota e **`MISSIONI APERTE`** (riga esatta, maiuscola). Le missioni sono quelle di «Cosa fare adesso» del diario del sito (proposta 18, `missioniAperte()` di `W:assets/diario.js`): **aperte** quelle cominciate e non compiute, più la prima missione principale (la missione dell'Avatar), aperta dall'inizio; nell'ordine del catalogo, prima le principali. Un passo è fatto se il cronista l'ha registrato (`passi`) o se il giocatore l'ha spuntato nel sito (`spunte` degli appunti, tipo `passo`, della partita e di quelle unite in lei, come in `api.php`). Per ogni missione, separata dalla precedente da una riga vuota: il **titolo** (a capo se serve), il **conto** `(1 passo su 8)`, `(3 passi su 8)` o `(da cominciare)`, e poi, secondo il **livello di spoiler** scelto nelle Preferenze del sito (`impostazioni`, chiave `spoiler`, di `appunti.sqlite`, letta come le richieste: copia sotto il lucchetto condiviso, schema controllato, `difetto_tabella()`; senza scelta, o con un valore che non è `0`, `1` o `2`, «Prudente» come il sito):
   - **0, Nessuno**: subito sotto `MISSIONI APERTE` la nota `Con lo spoiler "Nessuno" il diario non dice dove andare né chi cercare.`; per ogni missione solo titolo e conto;
   - **1, Prudente** (di serie): l'**indizio di livello 1** (il vago, `indizi[0]` di `dati/indizi.json`, la chiave è `missione/passo`) del **prossimo passo** (il primo del catalogo non ancora fatto); senza indizio, `Per questo passo il diario non ha ancora un indizio.` L'indizio chiaro che nel sito si chiede col pulsante sta nel browser e qui non c'è;
   - **2, Tutto**: `Che cosa fare: <da_fare del passo nel catalogo>` (onda 3: all'imperativo e al «voi»; senza `da_fare` la riga non c'è) e poi `Indizio: <indizio di livello 1>`; in fondo, dopo una riga vuota, `Altre N missioni non ancora cominciate.` (`Un'altra missione…` se è una): il sito le elenca, nella pergamena sarebbero troppe.
   *Onda 3 (23/12/2026):* la cronaca salta le righe annullate da un caricamento (`eventi.annullata` = 1) e dice il
   caricamento con la riga `ramo` («Tornate al salvataggio delle 9:04 del 4 luglio 161.»); una missione è aperta solo se
   ha un passo fatto che non è soltanto «escluso».
   Nessuna missione aperta: `Nessuna missione aperta: le avete compiute tutte.` Con `dati/indizi.json` che manca o non si legge (e almeno lo spoiler 1), in fondo `Gli indizi non si sono potuti leggere.`
   *Onda 2:* subito sotto il conto, `Ferma da N giorni.` se l'ultimo passo della missione (l'ultima riga `quest` del
   diario) è di almeno due giorni di gioco prima di oggi; dopo l'indizio, `A <persona> non avete mai chiesto di
   "parola", "parola".` (al più tre) con le parole evidenziate che la persona del prossimo passo (`dove.png` di
   `indizi.json`) ha detto e non le avete chiesto, se il livello la lascia nominare: con «Tutto» sempre (e, se non ci
   avete mai parlato, `Con <persona> non avete ancora parlato.`), con «Prudente» solo se l'indizio vago la nomina già,
   con «Nessuno» mai.

**Le misure.** Di solito 100-300 righe (2-4 KB; la partita 1 del sito di prova, 266 righe di diario e 59 passi: 231 righe, 3075 byte): 30 voci di 2-4 righe e qualche missione di 6-12. Al più `MAX_RIGHE_DIARIO` = 3000 righe (oltre, l'ultima è `...`), quindi meno di 54 KB.

### 9.5 Note per il motore

- Leggere il file **quando il giocatore apre il diario**, tutto in una volta (è sempre intero); non serve seguirlo. Se manca (il gioco lanciato senza `gioca.sh` o senza il cronista, una partita che il cronista non ha ancora visto), dirlo con una frase sua.
- Convertire le sei accentate nei byte del font (§9.2), una riga del file per una riga della pergamena, stampate come i libri (`set_autobreak(true)`, poi `"\n\t"`), senza `translate()`.
- `CRONACA` e `MISSIONI APERTE` sono le sole righe del file uguali a quelle parole: il motore le può usare per cominciare dalle missioni.
- Solo la ScummVM di `scummvm-it` lo legge.
- **Come lo fa la ScummVM della F5.7** (`misc/journal.cpp`, agente MOTORE-2): tasto **J** (comodità `diario_gioco`, accesa di serie, spenta nella purista: allora J risponde «cosa?»). Il file si cerca in quest'ordine: la variabile `U6_DIARIO` (un percorso; vuota vuol dire nessun diario), poi la cartella di `U6_LIVE_STATE` (o di `live_state_file` nella configurazione), poi la cartella sopra `U6_TELEMETRIA`. Senza file, o con un file vuoto, il gioco dice «Il diario è vuoto.». Le pagine scorrono come i libri; Esc a fine pagina, se le missioni non sono ancora cominciate, salta alla riga `MISSIONI APERTE`, altrimenti chiude. Aprire il diario non lascia eventi nel registro (un tipo nuovo andrebbe concordato prima). Con le finestre di testo (`use_text_gumps`, e lo stile nuovo) il diario si apre nella finestra a pergamena dei libri, che dal collaudo della F5.7 tiene tutto il testo (prima solo le ultime 100 righe); lì Invio, Inizio, Fine e PagGiù vanno al gioco (la mappa dei tasti di ScummVM li prende prima, come per i libri): si scorre col mouse. *Nota dell'8/10/2026: col mouse vuol dire con un clic sulle frecce o con la rotella, purché il puntatore sia sopra la finestra; le frecce della tastiera non fanno nulla (prova P-M8, `mappa/studio/_lavoro/f6/motore.md:497-527`). La correzione è decisa per la F6.7 (`PROGETTO_F6.md` §3.10, D47 a).*

### 9.6 Prove

7 ottobre 2026, tutto in scratch (`f57/cronista`).

| Prova | Esito |
|---|---|
| **`prove/prova_diario.py`** (45 prove, il cronista del progetto su copie del sito `f56c/verifica/sito/dati/main` con i dati veri) | tutte superate: formato (righe ≤ 17, soli caratteri ammessi, `\n` in fondo, 640, nessun provvisorio); un giro senza novità non riscrive (stessi inode e data); sessione, schermata e «già compiuto» non cambiano il testo, una riga nuova sì (con il giorno nuovo e l'ora); un cronista nuovo non riscrive lo stesso testo; il file tolto, cambiato o sostituito da un link si riscrive (il bersaglio del link intatto); spoiler 0, 1, 2, un valore non valido e nessuna scelta; spunte di una partita unita (contano), di un'altra partita e di un traguardo (no), una spunta nuova al giro dopo; una vista negli appunti (restano i valori di prima, detto una volta), una tabella `spunte` con le colonne sbagliate (vale vuota, il livello si legge, le richieste passano); `indizi.json` mancante, arrivato, rotto; la traslitterazione («È», «», `[ ]`, `*`, `@`, `%`, `…`, `ä`, `ß`, `€`), le parole più lunghe di 17 spezzate, una voce di 1000 caratteri tagliata; 40 righe significative fra 40 schermate (restano le ultime 30, in ordine, con i giorni); la partita in corso, anche unita; nessuna partita, nessun file; una cartella al posto del file (detto una volta); `cronista.py --una-volta` con umask 002 (640); con la partita corrente nessuna lettura di `passi` e `traguardi` per giro, anche ricomponendo, e un passo registrato dal cronista arriva al giro dopo |
| **Nel gioco** (Xvfb `:77`, copie del motore, di `build/ul6` e dei salvataggi di `f56b/motore`, sito finto con spoiler 1, cronista con `--sito`; due volte, l'ultima con il codice finale) | slot 21 (bottega di Cullen): al primo stato il diario della partita nuova (la sola riga «Il ritorno», le 23 «già compiuto» saltate, due missioni aperte con l'indizio); parlato con Cullen, la riga `10:31 Conosci` / `Cullen a Britain.` nel diario entro la fine del dialogo; fermo per 5 secondi con due passi dell'Avatar, file intatto (stesso inode); la pergamena del gioco conferma la misura: `"Tornate presto!"` di Cullen, 17 caratteri, sta su una riga; spoiler cambiato nel sito a gioco aperto: 2 (`Prossimo passo:` e `Indizio:`) e poi 0 (la nota, niente indizi) al giro dopo; una spunta di `missione_avatar/udienza` nel sito: `(1 passo su 8)` e l'indizio del passo dopo; chiusi gioco e cronista, il diario resta com'era (la riga di fine sessione non conta) |
| **I banchi esistenti** (copie in `f57/cronista` di `f55d/cronista/banchi`, `f56e/cronista/agg` e `f56e/cronista/banco`: f52, f52c, f52d, f53c appunti e storico, f55 registro, processo, correttore, campagna nuova, mondo e fuzz, aggregati, conversazioni e correzioni F5.6b), prima e dopo la modifica | stessi esiti: nessuna prova nuova fallita, le stesse fallite di prima (note dalle fasi passate). La prima versione leggeva i passi a ogni giro e faceva fallire «nessuna lettura di traguardi e passi per giro» di f52: corretta (i passi della partita corrente dalla memoria del cronista). Il giro del banco delle prestazioni di f52 passa da 4,9 a 5,7 ms di mediana (due frasi SQL in più); con la cronaca occupata il diario lo dice una volta e riprova |

---

## 10. Il canto al bivacco: `privato/canto_bivacco.txt` (F6.7)

*9 ottobre 2026 · agente CRONISTA della F6.7 («il canto nel cronista») · `PROGETTO_F6.md` §3.6, decisioni D29 (a) e D30 (a); la ricerca è `mappa/studio/_lavoro/f6/motore.md` §2.* Come il diario in gioco (§9), **lo scrive il cronista e lo legge il motore**. Il codice del cronista sta in `mappa/cronista.py` (classe `CantoBivacco`, funzioni `cantore_di()`, `luogo_cantato()`, `soggetti_della_condizione()`, costanti `*_CANTO`, `MODELLI_CANTO`, `RITORNELLI_CANTO`); la parte del motore la scrive chi lavora su `scummvm-it/`, con le regole del §10.5. Questo paragrafo è il contratto.

**L'idea in breve.** Al bivacco ScummVM diceva «A tavola!» e «Iolo suona una melodia.» (`N:core/timed_event.cpp:924-934` il 9/10/2026; ora `bard_play`, `:930-945`); l'originale «Iolo fa musica.», una stringa fissa. Il motore non sa i nomi dei luoghi né le missioni; il cronista sì. Così il cronista sceglie le imprese, compone la strofa e la mette nel file; la ScummVM la fa cantare al bardo della compagnia quando la compagnia si corica (dopo la riga della guardia, §10.5); il cronista scrive la strofa nella Cronaca, e la Cronaca arriva nel Diario del sito.

### 10.1 Dove, per chi, quando

- **Il file**: `$SITO/privato/canto_bivacco.txt`, accanto a `diario_gioco.txt`. Il motore lo cerca **nella stessa cartella del diario**, quella di `journal_path()` (`N:misc/journal.cpp:70-95`): la cartella del file che nomina `U6_DIARIO`; se no quella di `U6_LIVE_STATE`, o di `live_state_file` nella configurazione; se no la cartella sopra `U6_TELEMETRIA`. Se `U6_DIARIO` c'è ed è vuota, niente diario e niente canto.
- **La partita**: quella del diario in gioco (§9.1), cioè quella a cui il cronista dà gli stati; prima del primo stato, la giocata più di recente. Senza nessuno stato della partita il file non si tocca.
- **Quando lo scrive il cronista**: a ogni giro, dopo lo stato e prima del diario in gioco, anche a gioco fermo, e un'ultima volta quando il lanciatore lo ferma. Ricompone la strofa solo se è cambiato qualcosa da cui dipende (la partita, la sua ultima riga di diario, la sua ultima battaglia, il quarto d'ora di gioco, il bardo, la memoria del canto, una richiesta del sito) o se il file sul disco non è più quello che ha scritto; lo **scrive solo se il testo è diverso**, e **lo toglie** quando non c'è niente da cantare. Così, di solito, il file c'è da quando succede un'impresa fino al bivacco che la canta.
- **Scrittura atomica**, come il diario: `.canto_bivacco.txt.<pid>.tmp` nella stessa cartella (`O_EXCL`, senza seguire link), **640**, poi rinominato. Chi legge trova sempre un file intero, il vecchio o il nuovo, o nessun file.
- **Errori**: il canto non ferma mai la cronaca. Un errore si dice una volta nel log del cronista e si riprova al giro dopo.

### 10.2 La codifica

Quella del diario (§9.2) e della pergamena (§9.3), senza eccezioni: testo **ISO-8859-1**, righe chiuse da `\n` (anche l'ultima), niente `\r`, tabulazioni, righe vuote, spazi in testa o in coda; solo l'ASCII stampabile tranne `` * < > ` @ [ ] | { } _ = \ ^ ~ % ``, più à è é ì ò ù (0xe0 0xe8 0xe9 0xec 0xf2 0xf9), che il motore converte nei byte del font; **al più 17 caratteri per riga**, già spezzate dal cronista come le spezzerebbe la pergamena (`a_capo()`). Una riga del file è una riga della pergamena.

### 10.3 Il formato

```
CANTO 12 78146520
Ecco Paws!
Ride ogni cuore.
Di "La Runa
dell'Onore"
canto il valore.
```

- **La prima riga non si stampa**: `CANTO <n> <gm>`, esattamente `^CANTO [1-9][0-9]{0,9} [0-9]{1,10}$`.
  - `n` è il **numero della strofa**: unico in tutto il sito (un contatore del cronista, la memoria `canto_seq` della partita 0), e nuovo **a ogni testo nuovo**. Due strofe con lo stesso numero sono lo stesso testo.
  - `gm` sono i **minuti di gioco dell'impresa più recente** della strofa, con la formula del §2 (`(((anno × 12 + mese − 1) × 28 + giorno − 1) × 24 + ora) × 60 + minuto`).
- **Poi la strofa**: da 2 a 8 righe (`MAX_RIGHE_CANTO`), cioè 3 o 4 versi, con i versi lunghi già spezzati su più righe, fra le parole. Una parola più lunga di una riga (17 caratteri, segni compresi) si spezza col trattino **fra due sillabe** e mai prima dei soli segni (`taglio_in_sillaba()`: «"Seimilaquattro-» «cento"»); il motore stampa le righe così come sono. La pergamena dello stile originale mostra 9 righe sopra quella del cursore, e la riga della guardia ne prende fino a quattro: per questo il motore canta **dopo** la riga della guardia, e «Iolo canta:» con al più 8 righe ci sta sempre (§10.5; misurato nel lavoro motore 3 della F6.7, `mappa/studio/COMODITA.md`, «Canto del bardo»).
- Il file non supera qualche centinaio di byte (il cronista ne rilegge al più 4096).

### 10.4 Che cosa si canta (le regole del cronista)

D30 (a): una strofa per bivacco, al più due imprese, scelte per importanza e mai ripetute; senza imprese nuove, la riga di sempre.

- **Le imprese** sono le righe del diario della partita **dopo l'ultima riga `canto`**, delle **ultime 24 ore di gioco** (`FINESTRA_CANTO`) e **non più avanti dell'ultimo stato** (un salvataggio più vecchio caricato lascia nel futuro le righe del ramo abbandonato), più le **battaglie vinte** (tabella `battaglie` di `aggregati.py`) finite dopo quella riga. **Mai** le righe «(già compiuto prima del diario)»: si canta solo ciò che la Cronaca racconta, quindi niente spoiler.
- **Che cosa è un'impresa**, in ordine d'importanza (`PRIORITA_CANTO`; a parità, la più recente): il finale (100); un capitolo della storia che si chiude (95, dall'onda 4: `CA1`-`CA4` in `MODELLI_CANTO`; porta con sé il suo ultimo passo e il suo traguardo, che non si cantano a parte); un passo di una missione principale (90) o secondaria (80); una runa, il Codex, il Cubo, una lente (85), la Sfera o una pietra lunare (70), un pezzo di mappa (50), il libro di magia e l'amuleto (40); la lingua dei gargoyle (75); un santuario (75), una città (70), un sotterraneo (65) o un altro luogo (55) **visti per la prima volta**; un traguardo (65; 50 le curiosità, la vita in Britannia e l'economia); una reazione di tipo `impresa` o `lingua` (60); un compagno che si unisce (55); un portale (50, una volta per destinazione); una battaglia vinta (45; 58 con almeno cinque nemici, 62 con un nemico temibile, cioè da 25 punti d'esperienza in su nel bestiario); il karma che sale (45); un livello in più (40); una discesa nei sotterranei (35); un personaggio conosciuto (30); la prima volta su un mezzo (20).
- **Si tacciono** le sconfitte e le colpe: le morti e le cadute, il karma che scende, chi lascia la compagnia, le risalite, le reazioni di tipo `karma` e `compagnia` e la bugia ad Ariana (R10), i traguardi di carriera (ore giocate, «Le tre del mattino») e quelli sui contatori del diario (sessioni, caricamenti, tempo giocato: «Il ritorno», `del_diario()`), i traguardi delle sconfitte (il karma sotto una soglia, le morti, le cadute, il karma perso, le resurrezioni: «Non è che un sonno», «Sulla via dell'ombra», «Mai più»; `sconfitta()`), le battaglie perse o abbandonate da un caricamento, i gargoyle uccisi (il gioco insegna che non sono mostri), le persone e gli animali che non attaccano (bestiario: `persona`, allineamento neutrale o buono), un nemico solo e debole. Il bardo non canta di sé: le sue reazioni, il suo arrivo nella compagnia, l'incontro con lui e i suoi livelli no.
- **Mai due volte la stessa impresa**: due imprese che parlano della stessa cosa (lo stesso personaggio, lo stesso oggetto, lo stesso passo: la runa presa e il passo della missione che la chiede, Ariana conosciuta e la promessa ad Ariana; lo stesso luogo, lo stesso livello, lo stesso grado, lo stesso mezzo: il primo arrivo al Relitto e «Il relitto», Stonegate e «La porta di pietra», la prima discesa e «Nel buio», un compagno al quarto livello e «Fama crescente», la nave e «Capitano») sono una sola, e resta la più importante; un oggetto, un passo o un luogo già cantati non tornano in un'altra forma (la memoria `canto` della partita, `cantate`). Il luogo di un traguardo o di un passo è quello di `luoghi.json` nel cui disco cade il punto della condizione, se il punto è il luogo stesso (il suo centro entro il raggio della condizione, almeno 3 caselle): «Dietro le sbarre», una cella a venti caselle dal centro di Yew, non è Yew; e un luogo dentro una condizione con altre parti non conta («L'ambasciatore», Sherry portata a Jhelom: `soggetti_della_condizione()`). Le due imprese sono di tipi diversi se si può.
- **I modelli** sono testo nostro, scritti a mano in italiano (`MODELLI_CANTO`: 53 distici in 16 tipi; `RITORNELLI_CANTO`). Ogni distico ha un primo verso col posto per il nome (il luogo con l'articolo, «"Le prime piste"», «la Runa dell'Onore», «tre scheletri») e un secondo verso fisso, di al più 17 caratteri, con la sua rima. Due imprese fanno una quartina con la rima al secondo e al quarto verso (ABCB, come le ballate: il cronista cerca la coppia di distici che rima, con un'altra parola in fondo); un'impresa sola un distico e un ritornello che rima col secondo verso. Le chiuse di una stessa rima finiscono con parole diverse da un tipo all'altro (vento, momento, spavento, ardimento), e se nessuna coppia rima i due distici almeno non finiscono con la stessa parola: mai «vento» / «vento». Dopo un verso che chiude la frase («.», «!», «?») il verso dopo comincia con la maiuscola («Ecco Paws! / Ride ogni cuore. / Con grande onore!»). Fra i modelli si preferisce quello in cui il nome va a capo fra le parole («Ecco "Disinfestazione"», non «"Disinfestazione":»). Le regole del glossario: nessun aggettivo né participio che fissi il genere dell'Avatar (si dice «l'Avatar», «la compagnia», «noi»), i nomi non si accorciano («la Runa dell'Onore», «la Città dell'Onore»: si spezza il verso, non il nome), niente È maiuscola. Lo stesso gruppo d'imprese dà sempre la stessa strofa (il modello si sceglie per rotazione dalla chiave dell'impresa), e i modelli cantati di recente si evitano.
- **Il bardo** è Iolo (4) se è nella compagnia, se no il primo nell'ordine della compagnia fra Gwenno (66) e Leodon (113), i soli musicisti che si uniscono (`cantore_di()`; `f6/motore.md` §2.1). Senza bardo la strofa aspetta il prossimo bivacco (finché le sue imprese restano nelle 24 ore).

### 10.5 Note per il motore

- **Quando**: al bivacco (`TimedRest::timed`), finiti i pasti, **subito dopo `sleep()`**, cioè dopo la riga di chi fa la guardia, nello stesso istante in cui la compagnia si corica (`N:core/timed_event.cpp:800-805`). *Cambiato nella F6.7 (lavoro motore 3, 14/10/2026): il contratto del 9/10 diceva «subito prima di `sleep()`», ma prima della guardia una strofa di 5 righe avrebbe già fatto uscire dalla pergamena «Iolo canta:» e il primo verso (1 + 5 + 1 + 4 = 11 righe su 9); per il cronista non cambia niente.* La riga di sempre resta dov'è: «A tavola!» e «Iolo suona una melodia.» all'inizio dei pasti (il bardo prende in mano lo strumento). Niente attesa di un tasto: il bivacco è un evento a tempo. La strofa resta sulla pergamena per tutto il sonno (circa 6 secondi per 8 ore) e si rilegge con PagSu.
- **Si canta solo se** vale tutto questo, altrimenti si fa come oggi, senza nessun messaggio in più:
  1. la comodità **`canto_bardo`** è accesa («Il bardo canta le gesta:»; accesa di serie, spenta nella purista, e per chi è già in purista nasce spenta: D51);
  2. nella compagnia c'è il bardo, **con la regola del cronista**: Iolo se c'è, se no il primo musicista nell'ordine della compagnia, così la riga della Cronaca e quella del gioco dicono lo stesso nome. *Fatto nella F6.7: con la comodità accesa `bard_play()` fa suonare e cantare il bardo del cronista (`bard_song_bard`, `N:misc/bard_song.cpp:52-67`; `N:core/timed_event.cpp:930-945`); spenta, suona il primo musicista, come Nuvie;*
  3. il file c'è, è un file regolare di al più 4096 byte, e si legge **tutto in quel momento**;
  4. la prima riga è giusta (§10.3); le righe della strofa sono da 1 a 8, ciascuna di al più 17 caratteri dopo la conversione, coi soli caratteri del §10.2 (un file che non torna non si canta, non si aggiusta);
  5. **non viene dal futuro né da troppo lontano**: `gm` ≤ l'ora di gioco di adesso, e l'ora di adesso − `gm` ≤ 1440 minuti (24 ore). Così un salvataggio più vecchio caricato non canta imprese che in quella storia non sono ancora successe;
  6. il numero `n` è diverso dall'ultimo cantato **in questa sessione del motore** (lo ricorda il motore in memoria: due bivacchi ravvicinati non cantano due volte la stessa strofa, anche prima che il cronista la tolga).
- **Come si stampa**: una riga `%s canta:` col nome del bardo (testo nuovo del motore, `msgctxt motore` in `traduzione/scummvm_extra.po`; in inglese `%s sings:`), poi le righe della strofa, ciascuna seguita da `\n`, convertendo le sei accentate nei byte del font come fa il diario (`journal_lines()`, `N:misc/journal.cpp:239`; era la riga 231 il 9/10/2026) e **senza `translate()`**.
- **Dopo aver cantato**, il motore lo dice nello stato. In `vivo.json` ci sono due campi nuovi:

  | Campo | Che cosa |
  |---|---|
  | `canto` | il numero `n` dell'ultima strofa cantata in questa sessione del motore; 0 prima di ogni canto. Resta lo stesso in tutti gli stati che seguono, anche dopo un caricamento, finché il bardo non canta un'altra strofa |
  | `cantore` | il numero dell'attore che l'ha cantata (4 Iolo, 66 Gwenno, 113 Leodon); 0 prima di ogni canto |

  Per il registro: l'evento `riposo` con `esito` `ok` porta anche `canto`, il numero della strofa cantata in quel bivacco, quando il bardo canta (dal 1/12/2026, compilato e non ancora visto in partita: `TimedRest::song_sung`, `N:core/timed_event.cpp`). Il cronista non lo usa: la strofa cantata la sa da `vivo.json`.
- **Fatto nella F6.7** (lavoro motore 3 e correzioni, 14/10/2026): `N:misc/bard_song.cpp` (nuovo: la lettura e i controlli del file, `:86-203`; il canto, `bard_song_sing`, `:211-253`), `N:misc/journal.cpp:97-103` (`journal_folder_file`: il file accanto al diario), `N:misc/live_state.cpp:268-269` (`canto` e `cantore`), la comodità `canto_bardo` (`N:misc/comforts.cpp:71-73`, con la regola D51); i testi «Il bardo canta le gesta:» (`gui`) e «\n%s canta:\n» (`motore`) in `traduzione/scummvm_extra.po`. Uso e prove in `mappa/studio/COMODITA.md`, «Canto del bardo».

### 10.6 Note per il cronista: la riga della Cronaca

- **Quando il bivacco c'è stato**, il cronista scrive la strofa nella Cronaca della partita, nella stessa transazione dello stato (`CantoBivacco.al_bivacco()`, chiamata da `confronta()`), in uno di due modi:
  1. **ScummVM ha cantato**: `canto` di `vivo.json` è il numero di una strofa della partita non ancora scritta. Il cronista ricorda le ultime 4 versioni composte (`MAX_VERSIONI_CANTO`), perché il motore può aver letto quella appena sostituita: scrive quella col numero giusto, col bardo di `cantore`;
  2. **dal contatore del riposo**: il contatore (`riposo` di `vivo.json`: `clock->get_rest_counter()`, `N:misc/live_state.cpp:239`) sale di più di 4 fra due stati senza caricamento in mezzo, la regola con cui il cronista conta già i `riposi`. Se c'è una strofa nel file e un bardo nella compagnia, la scrive col bardo di `cantore_di()`. È il modo di ScummVM quando non ha cantato (comodità spenta, motore di prima). Il limite è quello della ricerca: il contatore riparte solo dopo un bivacco che può curare, una volta ogni 12 ore di gioco (`N:core/timed_event.cpp:752`, `772-773`), quindi un secondo bivacco ravvicinato non si vede, e la strofa aspetta il prossimo.
- **La riga**: tipo **`canto`**, testo `Al bivacco Iolo canta: «Ecco Paws! / Ride ogni cuore. / Di "La Runa dell'Onore" / canto il valore.»` (i versi interi, separati da ` / `), `rif` il numero del bardo (`4`), posto e ora dello stato. Nel Diario del sito ha il suo filtro, «Canti», e i versi vanno a capo (`W:assets/diario.js`); nel diario in gioco è una riga della cronaca come le altre.
- **Dopo la riga** la finestra delle imprese riparte da lei; le chiavi delle imprese cantate, e i loro oggetti, passi e luoghi, vanno nella memoria `canto` (`cantate`), i modelli usati in `modelli`. Al giro dopo il file si ricompone: di solito non c'è niente di nuovo e il file se ne va.
- **Partite unite e divise**: la finestra si misura sulle righe `canto` del diario della partita, quindi segue le righe che `unisci` e `dividi` spostano; la memoria `canto` resta quella della partita che riceve (le chiavi che non si conoscono restano quelle di B, `fondi_memorie()`).

### 10.7 Prove

9 ottobre 2026, agente CRONISTA della F6.7; tutto su copie, materiale in `mappa/studio/_lavoro/f6/prove/f67/canto-cronista/` (`LEGGIMI.txt`).

| Prova | Esito |
|---|---|
| **Il banco del cronista, gruppo F6.7**: 12 prove, 181 controlli, il cronista vero su copie del sito con stati finti | tutte superate. Col contatore del riposo: la strofa nel file (testata, righe di 17, caratteri ammessi, 640, nessun provvisorio), il bivacco che la scrive nella Cronaca una volta col bardo Iolo, la runa e il passo che la chiede come una sola impresa, il contatore che non riparte (un bivacco che non cura) che non canta, senza imprese nuove né riga né file. Con `canto` e `cantore`: i due campi di `vivo.json` che scrivono la riga col bardo del motore (Gwenno), il contatore e lo stesso numero dopo che non la riscrivono, un numero ignoto che non scrive niente, un cronista nuovo che non la riscrive; la versione appena sostituita. Il bardo: senza musicisti la strofa aspetta, poi canta Leodon, e il suo arrivo nella compagnia non è nel suo canto. Le regole: «già compiuto», sconfitte (karma che scende, chi lascia, la morte e «Non è che un sonno») taciute, le 24 ore, il caricamento che lascia un'impresa nel futuro e il ritorno oltre quell'ora, mai due volte la stessa cosa (la runa e poi il suo passo; un passo e la reazione dello stesso passo). Le battaglie: gargoyle, persone, un ratto solo, una sconfitta e una battaglia abbandonata taciute, «tre scheletri», «un drago», due battaglie in una quartina che rima. Il file riscritto solo quando cambia (stesso inode in tre giri), rimesso se tolto, la stessa strofa da un cronista nuovo, una cartella al posto del file detta una volta. Il diario in gioco con la riga del canto; «dividi da qui»; i 49 modelli (17 colonne, una rima per ritornello, niente È né parole che fissino il genere, al più 8 righe coi nomi più lunghi); il tipo `canto` di `assets/diario.js` (filtro «Canti», la tessera 697 nel foglio delle icone, `partiCanto()` eseguita con node). Col cronista di prima del canto torna solo la prova di `diario.js`: le altre dicono che cosa cambia |
| **Le prove storiche e delle fasi di prima**, stesso banco, prima e dopo la modifica | storiche 8 su 8, F6.1 14 su 14, F6.2 12 su 12, F6.3 6 su 6, F6.4 11 su 11, F6.6 4 su 4 (il gruppo delle botteghe, scritto in parallelo). F6.5 5 su 6 prima e dopo (la prova che non torna non riguarda il cronista) |
| **Il costo** | un giro del canto senza novità 0,4 ms, con la strofa da ricomporre 0,8 ms |
| **La correzione del collaudo del 14/10/2026** (materiale in `f67/fix-cronista/`, `LEGGIMI.txt`) | cinque difetti veri, corretti in `mappa/cronista.py`: la stessa impresa due volte nella stessa strofa (luogo e traguardo del luogo, discesa e «Nel buio», livello e «Fama crescente», la nave e «Capitano»), la minuscola dopo il punto, la rima sulla stessa parola, il trattino fuori sillaba, il bardo che canta di sé. Le prove dei collaudatori rifatte col cronista nuovo danno «Ecco "Il relitto" / per tutti quanti! / Avanti, avanti!», «Per "Nel buio" / ...», «"Fama crescente": / ...», «Porta di luce, / in un momento! / Si sale sulla nave: / e su, nel vento!», «Per / "Seimilaquattro- / cento"», «Ecco / "Disinfestazione"», e nessun canto al bivacco di Gwenno appena conosciuta. Il gruppo F6.7 ha tre prove nuove (`canto_una_cosa_sola`, `canto_bardo_di_se`, `canto_strofe_composte`): 15 su 15, 241 controlli; col cronista di prima le tre nuove non tornano. `strofe_tutte.py`: 1383 imprese vere da sole e 9564 strofe di due imprese, nessun difetto (col cronista di prima 2547 minuscole dopo il punto, 82 quartine con la stessa parola in rima, il trattino fuori sillaba). Il resto del banco come prima |
| **Il motore** (lavoro motore 3 della F6.7, 14/10/2026; materiale in `mappa/studio/_lavoro/f6/prove/f67/m3/`, `LEGGIMI.txt`; esiti in `mappa/studio/COMODITA.md`, «Canto del bardo») | nel gioco vero, ScummVM con la comodità accesa: senza file la riga di sempre; una strofa valida cantata dopo la guardia e tutta visibile per il sonno (`canto` 201, `cantore` 4); la stessa non si ricanta; dal futuro e oltre le 24 ore no, 24 ore esatte sì; undici file che non tornano non si cantano e il gioco non cade; otto righe coi nomi più lunghi e una compagnia di 8 ci stanno; Gwenno canta senza Iolo, nessuno senza musicisti; Iolo canta anche se Gwenno lo precede; purista, D51 e menu come le altre comodità; stile nuovo in italiano. Col cronista vero su una copia del sito: «Sotto le stelle» scritta al primo bivacco, cantata al secondo, la riga `canto` rif 4 nella Cronaca e il file tolto |
| **I collaudi** (14/10/2026: `f67/col-scummvm/canto.sh` e `canto_esiti.txt`) | tutti i casi del motore rifatti, senza difetti del canto; nel cronista i cinque difetti corretti nella riga qui sopra. Due cose che non sono difetti: il contratto diceva di cantare prima della guardia (corretto qui, §10.5); il cronista scrive la riga `canto` anche con la comodità spenta, col contatore del riposo, come vuole il §10.6 |
| **Alla chiusura** (14/10/2026; `f67/chiusura/`) | il banco del cronista intero: storiche 8 su 8, F6.1 14 su 14, F6.2 12 su 12, F6.3 6 su 6, F6.4 11 su 11, F6.5 6 su 6, F6.6 4 su 4, F6.7 15 su 15 (241 controlli); la build vera (`build/ul6`) con le tabelle del canto e della carta |

---

## 11. «L'ultima volta…»: `privato/ultima_volta.txt` (onda 4)

*23 dicembre 2026 · sessione STORIA dell'onda 4.* Lo scrive il cronista (`mappa/storia.py`, classe `UltimaVolta`), lo legge il motore, che lo mostra nella pergamena dopo un caricamento. Cartella, scrittura atomica, permessi 640, ISO-8859-1, caratteri ammessi e righe di al più 17 caratteri come il diario in gioco (§9.1-9.3). Un file che manca non è un errore.

Un blocco per salvataggio, dal più recente, separati da una riga vuota:

```
VOLTA 78146520 307 352 0
DOVE
Eravate a corte,
di sera.
FATTO
Nystul vi ha
chiesto di
portare un libro
a Mariah.
FARE
Portate a Mariah
il libro.
```

- **`VOLTA <gm> <x> <y> <z>`**: minuti di gioco e posizione dell'evento `salvataggio` del registro (§2). Dopo un caricamento vale il **primo** blocco con lo stesso `gm` e la stessa posizione del mondo caricato; se non c'è, il motore tace: un altro blocco racconterebbe un'altra storia.
- **`DOVE`**, **`FATTO`**, **`FARE`**: righe esatte, in quest'ordine, che non si stampano. `DOVE` c'è sempre (1-2 righe); `FATTO` (al più 5) e `FARE` (al più 8) possono mancare. In tutto al più **11 righe** da stampare.
- **Un blocco per slot** (l'ultimo salvataggio di ognuno), al più 40 (`MAX_VOLTE`). Si compone quando arriva l'evento, col diario di quel momento, e resta nella memoria `volte` della partita 0: chi carica un salvataggio vecchio legge il **suo** passato, non il futuro che ha abbandonato. Dopo 5 secondi (`ASSESTA`) si rifà una volta, quando lo stato di quel momento è entrato di sicuro.
- **DOVE**: lo dice come il nome proposto per il salvataggio (`misc/places.cpp`): «a corte» nel castello di Lord British, la città se si è nella sua area (gli stessi quattordici rettangoli, `AREE_CITTA`; il banco li confronta), «vicino a…» entro 48 caselle dal bordo (con «Nessuno» solo un luogo già visitato: gli altri stanno sotto il velo della Mappa), «in viaggio». In più, per i luoghi che il motore non nomina (santuari, sotterranei, capanne), il disco di `luoghi.json`. I luoghi visitati e i traguardi non c'entrano: restano ai loro dischi. Sotto terra «nei sotterranei», «nella Terra dei Gargoyle»; e l'ora del giorno, se ci sta.
- **FATTO**: l'ultima gesta della Cronaca prima del salvataggio (un passo, un capitolo della storia, un oggetto chiave, una persona conosciuta, un luogo raggiunto, un compagno), non più vecchia di due giorni di gioco e mai «già compiuta prima del diario».
- **FARE**: il prossimo passo della missione a cui si era lavorato per ultima. Segue il livello di spoiler scelto nel sito: con «Nessuno» solo il titolo della missione, con «Prudente» l'indizio vago, con «Tutto» che cosa fare; se il testo non ci sta, il titolo. Cambiato il livello, il file si riscrive.
- Senza registro non ci sono eventi `salvataggio`, e il file non nasce.

Prove: `ultima_volta_dei_salvataggi` e `dove_come_il_salvataggio` del banco (gruppo `onda4`).

## 12. Il taccuino delle parole: `privato/taccuino_parole.txt` (onda 4)

*23 dicembre 2026 · sessione STORIA dell'onda 4.* Lo scrive il cronista (`mappa/storia.py`, classe `Taccuino`) alla fine di ogni conversazione (§8), lo legge il motore. Stesse regole del §11, ma una parola può superare i 17 caratteri: l'a capo lo fa il motore.

```
PNG 12
-chiave
PNG 5 Lord British
-Nystul
-santuari
+rune
```

- **`PNG <n> <nome>`**: `n` è l'interlocutore, cioè lo script della conversazione (202 per le guardie, 201 per i fuochi fatui), per tutti gli altri il numero del PNG. Il nome manca se la partita non lo conosce ancora. Dall'ultima persona con cui si è parlato; niente righe vuote fra l'una e l'altra.
- **`-parola`** da chiedere (il gioco l'ha evidenziata e non è mai stata chiesta), **`+parola`** già chiesta: prima le `-`, poi le `+`, ciascuna nell'ordine in cui è comparsa. Una parola scritta di testa propria c'è solo se è stata una domanda e la persona le ha risposto: non il congedo, non un mantra detto a un altare, non la risposta a una domanda del personaggio (il quiz del Compendio), cioè la parola che segue un testo finito con «?». Per dire se una parola è già chiesta vale la regola del §8.3.
- Solo la partita in corso, solo parole viste o dette, senza le conversazioni di un tratto abbandonato da un caricamento: niente spoiler, a nessun livello.

Prove: `taccuino_delle_parole` e `taccuino_solo_domande` del banco (gruppo `onda4`).
