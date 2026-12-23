# Le comodità di ScummVM

F5.5 parte B, proposta I2 di `PROGETTO_F5.md` (§6.1 regola 1, §6.2), decisioni D20a e D21a.
Infrastruttura e portali lunari: agente MOTORE-1, 1° ottobre 2026. Le sei comodità della
proposta (3, 9, 10, 11, 24): agente MOTORE-2, lo stesso giorno (§ «Le comodità, una per una»).
Chiusura della F5.5 (agente MOTORE, sempre il 1° ottobre): la purista lascia accese anche le
parole accentate, `vivo.json` dice se la purista è in vigore (`comodita.purista`), la riga vuota
dopo la domanda sull'aglio (§ «Le prove della chiusura»). Dopo la prova P9 (agente MOTORE, lo
stesso giorno): la dispensa sicura al bivacco fa come l'originale, quindi niente aglio, uovo di drago
né bevande (§ «Le prove della dispensa come l'originale»). F5.7, proposta 28: il diario in gioco,
`diario_gioco`, tasto J (agente MOTORE-2, 7 ottobre 2026; § «Diario nel gioco»). F6.7, proposta 32: la
carta di Britannia, `mappa_mondo`, tasto W e sfera di cristallo (lavoro motore 2, 14 ottobre 2026;
§ «Carta di Britannia»). F6.7, D29 e D30: il canto del bardo al bivacco, `canto_bardo` (lavoro motore 3,
14 ottobre 2026; § «Canto del bardo»). F6.7, D51: le comodità nuove nascono spente per chi gioca già nella
modalità purista (lavoro motore 1, 9 ottobre 2026; § «Le comodità nuove e la modalità purista»).
Onda 1 dell'audit del 15/12/2026 (sessione MOTORE): l'undicesima comodità, `barra_karma` (la barra del
karma e i suoi annunci, che erano l'unica aggiunta visibile anche nella purista); il libro degli
incantesimi conta anche i reagenti dei compagni accanto quando `reagenti_compagnia` è accesa; un
compagno ammaliato non presta più reagenti né chiavi.
Onda 3 (22-23/12/2026, sessione MOTORE): la dodicesima e la tredicesima, `segno_avatar` e `schermo_largo`
(l'unica spenta di serie), e la finestra a pagine con la spiegazione di ogni voce (§ «Onda 3 del motore»).
Onda 4 (23/12/2026, sessione GIOCO): dalla quattordicesima alla diciassettesima, `pannello_lettura`, `nomi_comandi`,
`salute_leggibile` e `salvataggi_comodi`; la carta W ha i nomi delle città e la vista da vicino, il J l'ultimo colloquio e
le parole da chiedere, e riprendendo una partita la pergamena dice «L'ultima volta…» (§ «Onda 4 del motore»).

Solo ScummVM (la nostra, `scummvm-it`) e solo Ultima VI. Nel menu di gioco (Esc) c'è un
pulsante nuovo, **Comodità**, fra «Opzioni di gioco» e «Trucchi». Apre una finestra con una
riga sì/no per ogni comodità, i pulsanti **Modalità purista** e **Tutte accese**, poi
**Annulla** e **Salva**. Come nelle altre finestre del menu, le scelte valgono dopo «Salva».
Dall'onda 3 le righe stanno in pagine da sette (pulsante «1/2», o PagSu e PagGiù) e sotto c'è la
spiegazione della voce su cui sta il mouse, o scelta con le frecce.

D20a: le comodità sono accese di serie e si spengono una per una (tranne `schermo_largo`, che nasce spenta). La modalità purista le
spegne tutte con un clic, tranne due, che lascia come sono: accese, a meno che il giocatore non
le abbia spente a mano.

- La **dispensa sicura** ripara un difetto di Nuvie, più che aggiungere una comodità. Al bivacco
  fa come l'originale (prova P9): niente aglio, uovo di drago né bevande. Spenta a mano, ScummVM
  fa come Nuvie.
- Le **parole accentate cliccabili** riparano un difetto della traduzione, non un comportamento
  dell'originale. Senza, il pulsante di «virtù» è «virt», che nessuna parola chiave riconosce, e nell'originale
  inglese le parole chiave accentate non esistono. Lo ha deciso l'utente il 1° ottobre 2026.

«Tutte accese» rimette i valori di serie.

## Le chiavi

La chiave non cambia mai: compare nelle impostazioni di ScummVM, nel file delle preferenze, nel
Lua e in questo documento.

| Chiave | Voce nel menu | `msgid` (`scummvm_extra.po`, `gui`) | C++ (`enum Comfort`) | Di serie | Purista | Che cosa fa | Proposta | Stato |
|---|---|---|---|---|---|---|---|---|
| `dispensa_sicura` | Dispensa sicura | `Safe pantry:` | `kComfortSafePantry` | sì | **com'è** | al bivacco, come l'originale (prova P9), non si mangiano mai l'aglio (67) né l'uovo di drago (417) e non si bevono vino (115), idromele (116) e birra (117); ordine di preferenza dei cibi; il messaggio dice che cosa si mangia o che cosa si conserva, e dall'onda 2 di chi era il cibo preso dallo zaino di un altro («… dallo zaino di Dupre»); conferma al doppio clic su aglio e uovo. Spenta: come Nuvie | 3 | **fatta** (`TimedRest::eat`, `use_food`) |
| `portachiavi` | Portachiavi di compagnia | `Party keyring:` | `kComfortPartyKeyring` | sì | no | una porta si **sblocca** (non si apre) se la chiave ce l'ha chiunque della compagnia: «sbloccata con la chiave di Iolo» | 9 | **fatta** (`use_door`, `use_container`) |
| `reagenti_mancanti` | Quali reagenti mancano | `Tell missing reagents:` | `kComfortMissingReagents` | sì | no | quando un incantesimo non parte, il gioco dice quali reagenti mancano, con i nomi del glossario; dall'onda 2 già nel libro, alla scelta di un incantesimo a 0, che resta aperto senza spendere il turno | 10 (a) | **fatta** (`Magic::cast`; onda 2: `SpellView::refuse_missing_reagents`, `Magic::refuse_in_book`) |
| `reagenti_compagnia` | Reagenti dai compagni | `Reagents from companions:` | `kComfortPartyReagents` | sì | no | chi lancia prende i reagenti che gli mancano da un compagno accanto (vivo, sveglio, non paralizzato e, dall'onda 1, non ammaliato: `comfort_companion_near`); dall'onda 1 anche il numero accanto all'incantesimo nel libro conta i reagenti dei compagni accanto, che prima mostrava 0 per un incantesimo che si poteva lanciare (`SpellView::set_spell_caster`) | 10 (b) | **fatta** (`Magic::cast`, `views/spell_view.cpp`) |
| `parole_accentate` | Parole accentate cliccabili | `Clickable accented words:` | `kComfortAccentedWords` | sì | **com'è** | le parole chiave con l'accento diventano pulsanti interi (prima «virt» per *virtù*, 32 casi); nella pergamena classica il clic prende la parola anche sulla prima lettera | 11 | **fatta** (`ConverseGump`, `MsgScroll`, `Font`) |
| `ora_lune` | Data e lune dagli orologi | `Date and moons on clocks:` | `kComfortClockMoons` | sì | no | guardando un orologio o una meridiana anche la data e la meta dei portali lunari (con la regola dell'originale, sotto) | 24 | **fatta** (`look_clock`) |
| `portali_combattimento` | Portali in combattimento | `Moongates in combat mode:` | `kComfortMoongateCombat` | sì | no | accesa: il portale lunare funziona anche in modo combattimento, come ha sempre fatto ScummVM. Spenta: in modo combattimento ci si ferma sopra il portale, senza messaggio, come nell'originale | — (prova P8) | **fatta** (`enter_moongate`) |
| `diario_gioco` | Diario nel gioco (tasto J) | `In-game journal (J key):` | `kComfortGameJournal` | sì | no | il tasto **J** legge nella pergamena dei messaggi, pagina per pagina come i libri, il diario che il cronista scrive in `privato/diario_gioco.txt` (le ultime righe della cronaca e le missioni aperte); Esc a fine pagina salta alle missioni, poi chiude; dall'onda 2, con `canto_bardo` accesa, in fondo «ULTIMO CANTO», l'ultima strofa cantata al bivacco. Spenta: J è un tasto sconosciuto («cosa?»), come nell'originale | 28 | **fatta** (`misc/journal.cpp`, `ActionJournal`) |
| `mappa_mondo` | Carta di Britannia (W) | `Map of Britannia (W key):` | `kComfortWorldMap` | sì | no | il tasto **W**, in superficie, apre sulla finestra della mappa `WORLDMAP.BMP`, la carta di Origin che l'originale non mostra mai (un pixel per grado del sestante), con la compagnia che lampeggia e un mirino che le frecce muovono di un grado; Invio scrive i gradi come il sestante. La **sfera di cristallo**, in superficie, fa scegliere il punto sulla carta invece di chiedere i gradi. Sotto terra W dice una riga e la sfera chiede i gradi. Dall'onda 2 la carta segna le pietre lunari sepolte dalla compagnia lontano dal loro santuario e, con `ora_lune` accesa, quella a cui portano ora i portali. Spenta: W è un tasto sconosciuto («cosa?») e la sfera chiede i gradi, come nell'originale | 32 | **fatta** (`gui/widgets/world_map.cpp`, `ActionWorldMap`, `use_crystal_ball`) |
| `canto_bardo` | Il bardo canta le gesta | `Bard sings our deeds:` | `kComfortBardSong` | sì | no | al bivacco, finiti i pasti e dopo la riga di chi monta di guardia, il bardo della compagnia (Iolo, se no Gwenno o Leodon) canta nella pergamena la strofa che il cronista scrive in `privato/canto_bivacco.txt` sulle ultime imprese; `vivo.json` dice quale strofa ha cantato e chi (`canto`, `cantore`), e il cronista la scrive nella Cronaca. Senza file, o con un file vecchio o che non torna, la riga di sempre. Spenta: «Iolo suona una melodia.», come oggi (l'originale dice «Iolo fa musica.») | D29, D30 | **fatta** (`misc/bard_song.cpp`, `TimedRest`) |
| `barra_karma` | Barra del karma | `Karma bar:` | `kComfortKarmaBar` | sì | no | la barra a cinque tacche del karma nel margine dello schermo (nello stile nuovo sopra la mappa) e le righe «Il tuo spirito si fa più leggero…» / «Un'ombra scende sul tuo spirito…» quando cambia fascia. Spenta: niente barra e niente righe, come l'originale e Nuvie; riaccesa, la fascia di quel momento non viene annunciata. Dall'onda 2 un clic sulla barra o sul ritratto dell'Avatar nella sua vista scrive la fascia («Il vostro karma: Viandante onesto.») | audit 15/12/2026, rilievo 7 | **fatta** (`gui/widgets/karma_bar.cpp`; onda 2: `views/actor_view.cpp`) |
| `segno_avatar` | Segno sull'eroe in lotta | `Mark the Avatar in combat:` | `kComfortAvatarMark` | sì | no | in modo combattimento una freccina d'oro sta sopra il personaggio che si comanda, fra i compagni che si muovono da soli. Spenta: nessun segno, come nell'originale | prova sul campo, 29 | **fatta** (`gui/widgets/map_window.cpp`, `drawAvatarMark`) |
| `schermo_largo` | Schermo largo 16:9 | `16:9 wide screen:` | `kComfortWideScreen` | **no** | no | 480×270 invece di 320×200: la mappa a tutta altezza (20 per 17 caselle) e a destra il pannello dell'originale, allungato, con quattro righe di pergamena in più. Vale dal prossimo avvio | G2, scelta dell'utente | **fatta** (`nuvie.cpp`, `gui/widgets/background.cpp`; § «Onda 3 del motore») |
| `pannello_lettura` | Leggere su un libro aperto | `Read on an open book:` | `kComfortReadingPanel` | sì | no | libri, pergamene, il Codice e il diario del J si aprono su un foglio largo, a due colonne (tre sullo schermo largo), invece che in 14 paginette della pergamena; i testi corti stanno in un foglietto sopra la mappa. Spenta: nella pergamena, come nell'originale | onda 4 | **fatta** (`gui/widgets/book_panel.cpp`, `paper.cpp`; § «Onda 4 del motore») |
| `nomi_comandi` | Nomi dei comandi | `Names of the commands:` | `kComfortCommandNames` | sì | no | col mouse su un'icona dei comandi, al posto della data si legge il nome col suo tasto: «Parla (T)» | onda 4 | **fatta** (`gui/widgets/command_bar.cpp`) |
| `salute_leggibile` | Segni di cattiva salute | `Signs of ill health:` | `kComfortHealthSigns` | sì | no | accanto ai punti vita «V» per chi è avvelenato e «!» per chi ne ha meno di dieci: prima lo diceva soltanto il colore, verde o rosso | onda 4 | **fatta** (`health_sign` in `misc/comforts.cpp`; `views/party_view.cpp`, `actor_view.cpp`) |
| `salvataggi_comodi` | Salvataggi comodi | `Easy saves:` | `kComfortEasySaves` | sì | no | la finestra dei salvataggi propone un nome, «Britain, 4 lug 8:42», e F11 salva subito e F12 ricarica, in un posto loro (il 99). Spenta: nessun nome, F11 e F12 sono tasti sconosciuti | onda 4 | **fatta** (`nuvie.cpp`, `metaengine.cpp`, `keybinding/key_actions.cpp`, `gui/saveload*.cpp`) |

Il pulsante del menu è `Comforts` → «Comodità»; i due pulsanti sono `Purist mode` →
«Modalità purista» e `All on` → «Tutte accese».

## Come si leggono

**C++**: `#include "ultima/nuvie/misc/comforts.h"`, poi

    if (comfort_enabled(kComfortSafePantry)) { ... }

Fuori da Ultima VI restituisce sempre `false`. Il valore è già in memoria (`comfort_enabled`
legge l'impostazione una volta e la rilegge dopo «Salva»): basta chiederlo ogni volta che
serve, senza tenerne una copia.

**Lua** (gli script in `ultima.dat`):

    if comodita and comodita("dispensa_sicura") then ... end

Il `comodita and` lascia girare lo script anche su un motore che non ha la funzione. Una chiave
sconosciuta è un **errore** Lua, così un errore di battitura si vede subito alla prova. Fuori da
Ultima VI la funzione risponde `false`.

Altre funzioni di `misc/comforts.h`: `comfort_by_key("portachiavi")` (l'enum, o -1),
`comfort_key()`, `comfort_label()`, `comfort_default()`, `comfort_purist()` (0 spenta, 1 accesa,
-1 com'è), `comforts_purist_mode()` (vero se tutte sono al valore della purista; le due a -1
contano accese o spente).

Una comodità che cambia un comportamento può lasciarne traccia nel registro degli eventi, con i
tipi che il cronista conosce (`mappa/studio/TELEMETRIA.md`). Per esempio, la dispensa che salva
l'aglio. Tipi nuovi vanno prima concordati con il cronista; campi nuovi, facoltativi, nei tipi che
ci sono già passano così come sono (`registro.py`, `evento()`): si documentano in `TELEMETRIA.md`.

Anche `vivo.json` le porta, nel campo **`comodita`**: `{"dispensa_sicura":1,"portachiavi":0,…,
"purista":1}`, 1 accesa e 0 spenta, le chiavi di questa tabella (oggi diciassette) nel suo ordine e in fondo
**`purista`**: 1 se `comforts_purist_mode()`, cioè se tutte stanno al valore della purista
(`portachiavi`, `reagenti_mancanti`, `reagenti_compagnia`, `ora_lune`, `portali_combattimento`,
`diario_gioco`, `mappa_mondo`, `canto_bardo`, `barra_karma`, `segno_avatar`, `schermo_largo`, `pannello_lettura`, `nomi_comandi`, `salute_leggibile` e `salvataggi_comodi` spente; `dispensa_sicura` e `parole_accentate` come sono). `purista` non è una comodità: chi
scorre le chiavi la salta. Il campo si aggiorna a ogni scrittura, cioè anche subito dopo «Salva».
Al sito serve, per esempio, per sapere se in ScummVM al bivacco aglio, uovo e bevande restano
nello zaino, come nell'originale (`dispensa_sicura` a 1), e se i portali in combattimento fanno come
l'originale (`portali_combattimento` a 0, sempre nella purista). Il formato è in `TELEMETRIA.md`, §5.

## Dove si salvano

1. **Impostazioni di ScummVM**: `ultima6/comodita/<chiave>` = `yes`/`no` nel dominio del gioco.
   Con un gioco aggiunto al lanciatore di ScummVM restano nel suo `scummvm.ini`, e basta questo
   (prova: un dominio `[ultima6]` permanente ha ricevuto le sette chiavi).
2. **File `preferenze`**: fino all'onda 2 `gioca.sh` avviava `ultima:ultima6` dalla riga di comando,
   cioè un dominio provvisorio, che ScummVM non salva, e le scelte sarebbero andate perse a ogni avvio.
   Dall'onda 3 il gioco ha una configurazione sua, col dominio vero `[ultima6]` (`$U6_DATI/scummvm.ini`),
   ma il file resta, e vince: vale per chi dà un `--config=` suo e per i lanci a mano. Il
   motore tiene le scelte anche in un file, lo stesso meccanismo dell'«interruttore» del
   registro:
   - cartella: quella di **`U6_PREFERENZE`**, altrimenti quella della coda del registro,
     **`U6_TELEMETRIA`**. `gioca.sh` esporta `U6_PREFERENZE="${U6_PREFERENZE:-$U6_TELEMETRIA}"`,
     quindi il file sta accanto alla coda: `privato/telemetria/preferenze`. Se la cartella
     manca, il motore la crea (un livello solo);
   - formato: righe `chiave=si` o `chiave=no` (si accettano anche `yes`/`1`/`acceso` e
     `0`/`spento`), `#` per i commenti;
   - contenuto: le chiavi della tabella e anche **`posizione_mappa_web`**, la voce «Posizione sulla
     mappa web» delle Opzioni di gioco (`ultima6/live_state`), che prima si perdeva allo stesso
     modo;
   - lettura: una volta, all'avvio del motore (`preferences_reset()`, dal costruttore di
     `Script`). Il file vince sulle impostazioni, e una riga con un valore che non si capisce
     non conta;
   - scrittura: quando si salvano le Comodità o le Opzioni di gioco, e solo se qualcosa è
     cambiato. Il file si scrive a parte e poi si rinomina. Le chiavi che questo motore non
     conosce, scritte da una versione più nuova, restano.
3. **Senza variabili d'ambiente** non si scrive nessun file: le scelte stanno solo nelle
   impostazioni di ScummVM, come al punto 1.

Il registro degli eventi ha il suo `interruttore` nella stessa cartella e resta separato: lo
legge anche il lanciatore (`gioca.sh`). Il file `preferenze` non lo legge
nessun altro: il cronista guarda solo i `SEG-*.jsonl`.

Esempio:

    # Ultima VI, ScummVM di scummvm-it: le scelte del menu Comodita' e di "Posizione sulla mappa web"
    # (mappa/studio/COMODITA.md). Una voce per riga, chiave=si o chiave=no; il motore la legge all'avvio.
    dispensa_sicura=si
    portachiavi=no
    reagenti_mancanti=no
    reagenti_compagnia=no
    parole_accentate=si
    ora_lune=no
    portali_combattimento=no
    diario_gioco=no
    mappa_mondo=no
    canto_bardo=no
    barra_karma=no
    segno_avatar=no
    schermo_largo=no
    pannello_lettura=no
    nomi_comandi=no
    salute_leggibile=no
    salvataggi_comodi=no
    posizione_mappa_web=si

(questa è la modalità purista con la dispensa e le parole accentate accese, come la dà il
pulsante partendo dai valori di serie)

### Le comodità nuove e la modalità purista (D51 a)

F6.7, lavoro motore 1, 9 ottobre 2026 (`PROGETTO_F6.md` §2.2, regola 11, e §7, D51 a). La modalità
purista non si salva: è il fatto che tutte le comodità stanno al valore della purista. Una comodità
aggiunta da un motore più nuovo, però, non c'è fra le scelte salvate da un motore più vecchio, e una
scelta che manca vale «accesa». Chi giocava nella purista si sarebbe trovato accese la carta e il canto.
La regola (`N:misc/comforts.cpp:236-261`, `purist_for_new_comforts`, chiamata da `preferences_reset`,
`:286-322`):

1. all'avvio del motore si raccolgono le scelte che ci sono: quelle del file `preferenze`, che vince, e
   per le altre comodità quelle delle impostazioni di ScummVM;
2. se tutte le comodità che hanno una scelta stanno al valore della purista (quelle che la purista
   lascia come sono, la dispensa e le parole accentate, non contano, e almeno una deve esserci), le
   comodità **senza** una scelta prendono anche loro il valore della purista, cioè spente;
3. il file non si riscrive: la regola dà lo stesso risultato a ogni avvio, finché «Salva» della
   finestra Comodità non scrive le scelte in vigore.

Vale per ogni comodità futura, senza codice in più: basta che abbia 0 come valore della purista.
`vivo.json` lo dice: `"mappa_mondo":0,"canto_bardo":0,…,"purista":1`.

Le prove, nel gioco vero:
- lavoro motore 1 (`_lavoro/f6/prove/f67/m1/comodita.sh`, `LEGGIMI.txt` punto 9; il diario faceva da
  comodità nuova, tolto dalle scelte): un file tutto purista la lascia spenta (J: «cosa?»); un file con
  `portachiavi=si` la lascia accesa; senza file e con le impostazioni tutte puriste è spenta; senza
  niente è accesa; un file con le sole dispensa e parole accentate la lascia accesa. Il file non si
  riscrive;
- la carta e il canto (`f67/m2/carta_esiti.txt`, casi `d51a` e `d51b`; `f67/m3/canto_esiti.txt`, gli
  stessi casi): un file tutto purista senza la loro riga le spegne, uno con `portachiavi=si` le lascia
  accese, e il file resta com'era;
- il collaudo (`f67/col-scummvm/comodita.sh`): un file purista scritto da un motore di prima della F6.7,
  con otto comodità, fa nascere spente `mappa_mondo` e `canto_bardo`: W risponde «cosa?», al bivacco
  nessuno canta, il menu le mostra a «no», il file non cambia.

## Aggiungere una comodità

1. `misc/comforts.h`: un valore nuovo in `enum Comfort`, prima di `kComfortCount`.
   `misc/comforts.cpp`: una riga nella tabella `COMFORTS[]`, nello stesso ordine, con chiave,
   etichetta inglese, valore di serie (D20a: `true`), valore della purista e spiegazione inglese (`0`; `-1` solo per
   ciò che ripara un difetto, di Nuvie o della traduzione, come la dispensa e le parole
   accentate). L'ordine della tabella è quello della
   finestra, che ne mostra sette per pagina (`CD_PAGE_ROWS`) e aggiunge le pagine da sola.
2. L'etichetta in `traduzione/scummvm_extra.po`, `msgctxt "gui"`, al massimo 28 caratteri,
   accanto alle altre, e la spiegazione, al massimo 96 caratteri (tre righe). Poi la tabella `build/ul6/u6it_gui.tab`. `tools/u6it.py build`
   rifarebbe tutta `build/ul6`. Qui si è fatto `python3 tools/u6it.py build --out <scratch>`,
   controllato con `diff -rq` che cambiasse solo `u6it_gui.tab` e copiato quel file solo.
3. Nel codice, `comfort_enabled(kComfort...)` o `comodita("...")`.
4. Questa tabella: chiave, voce, stato.
5. `tools/scummvm-it.patch`: i file nuovi con `git add -N`, poi `git diff v2.9.0`, provata su un
   estratto pulito di v2.9.0 (`git archive v2.9.0 <file toccati>`, `git apply --check`). Se
   cambia il Lua, anche `python3 tools/ultima_dat.py`.

## Le comodità, una per una

Agente MOTORE-2, 1° ottobre 2026. Tutto in C++ (`N:` = `scummvm-it/engines/ultima/nuvie`), nessun
Lua: `ultima.dat` non cambia. I messaggi nuovi sono in `traduzione/scummvm.po` (estratti con
`tools/estrai_scummvm.py`), i nomi con un contesto in `traduzione/scummvm_extra.po` (`motore/reagent`,
`motore/month`, `motore/moonstone`), e tutti in `build/ul6/u6it_msg.tab`.

### Dispensa sicura (`dispensa_sicura`, proposta 3)

L'originale e Nuvie al bivacco non fanno la stessa cosa. Lo dice la prova P9
(`traduzione/bug_originali.md`, 1° ottobre 2026):

- **Nuvie** prende il primo cibo che trova, prima nello zaino di chi mangia e poi nella compagnia. Per
  lui è cibo tutto ciò che si mangia o si beve (`N:usecode/u6_object_types.h`): l'aglio (67), che è un
  reagente, l'uovo di drago (417), che chiedono Sandy e Shubin, il vino (115), l'idromele (116) e la
  birra (117).
- **L'originale** salta l'aglio e l'uovo, anche quando vengono prima di una porzione di carne, e non beve
  vino, idromele né birra. Chi ha solo quelli «non ha cibo», e restano tutti nello zaino. Mangia gli
  altri 13 cibi.

Con la dispensa sicura ScummVM fa come l'originale, e la purista la lascia accesa. Spenta a mano, fa come
Nuvie.

- **Al bivacco** (`TimedRest::eat`, `N:core/timed_event.cpp`): mai l'aglio, l'uovo, il vino,
  l'idromele e la birra (`pantry_never`). Ognuno mangia prima dal proprio zaino (contenitori
  compresi), poi da quello della compagnia, come prima.
  - Fra i cibi rimasti vale quest'ordine (`PANTRY_ORDER`): porzione di carne, pane, panini, pesce,
    formaggio, uva, carne, costolette, prosciutto, braciole equine, burro, e per ultimi torta e
    vasetto di miele, i cibi che servono anche per altro. Un cibo che non è nella lista viene dopo.
    A parità, vince il primo della compagnia. L'ordine è un'aggiunta: la prova P9 non ha cercato
    se l'originale ne abbia uno.
  - Il messaggio dice che cosa si mangia: «Avatar mangia una porzione di carne.».
  - Chi resta senza perché c'erano solo aglio, uovo o bevande sente che cosa si conserva: «Dupre non
    ha cibo (si conserva della birra).», «Iolo non ha cibo (si conserva un uovo di drago).». La cosa
    nominata è quella che Nuvie avrebbe preso: la sua, altrimenti quella del primo della compagnia
    che ne ha.
  - Con la comodità spenta i messaggi restano «ha del cibo» e «non ha cibo».
  - Chi non mangia non guarisce, come prima.
  - Il messaggio «Iolo beve del vino.» non c'è più, perché con la dispensa non si beve. Il suo
    `msgid` resta in `traduzione/scummvm.po` senza uso.
- **Doppio clic o Usa** (`use_food`, `N:usecode/u6_usecode.cpp`): sull'aglio «L'aglio è un reagente.
  Lo mangiate lo stesso? (S/N)», sull'uovo «L'uovo di drago è prezioso. …». S (o Y) mangia, N o Esc
  no. Gli oggetti 67 e 417 rispondono per questo anche ai messaggi (`USE_EVENT_MESSAGE`,
  `N:usecode/u6_object_types.h`). Qui l'originale risponde «Non si usa» e non li mangia mai: la domanda
  è un'aggiunta. Le bevande con Usa si bevono, come prima.
- **Registro**: il `cibo` del bivacco ha `dispensa` = l'oggetto che Nuvie avrebbe preso e la dispensa
  ha lasciato: 67, 417, 115, 116 o 117. Il `riposo` ha `dispensa` = quante volte è successo, anche a
  chi poi è rimasto senza pasto (`TELEMETRIA.md`).
- **Sito** (non toccato qui): il riquadro Provviste (`mappa/web/assets/provviste.js`) sa da
  `comodita.dispensa_sicura` di `vivo.json` se la dispensa è accesa (di serie, anche nella purista).
  Accesa, al bivacco aglio, uovo e bevande non contano come pasto, come nell'originale. Spenta, il gioco
  prende il primo cibo che trova, come Nuvie.

### Portachiavi di compagnia (`portachiavi`, proposta 9)

Una porta chiusa a chiave (`use_door`) o un forziere (`use_container`) si **sblocca, non si apre**,
se il personaggio comandato non ha la chiave e ce l'ha un compagno: «sbloccata con la chiave di
Dupre» (il forziere: «sbloccato …»). Il passo seguente la apre, come sempre. Il personaggio comandato
non è sempre l'Avatar: in **modalità solitaria** il solista è solo, e conta soltanto un compagno
accanto a lui (vivo, sveglio, non paralizzato, sullo stesso piano, a non più di due passi in ogni
direzione: `comfort_companion_near`, `N:misc/comforts.cpp`); in modalità di gruppo conta tutta la
compagnia, come per la Sfera delle Lune e gli atti di proprietà delle navi. Vale solo per il
giocatore, non per i PNG che passano dalle porte. Il registro aggiunge `chiave_di` (l'attore con la
chiave) a `porta` e `forziere`. Nell'originale la chiave si usa sulla porta anche se la porta un compagno
(`use_key`): lo sblocco automatico è già un'aggiunta di Nuvie, qui allargata alla compagnia. La
pagina «Chiavi» del portale (stessa proposta) resta da fare (`genera_dati.py`, critica).

### Quali reagenti mancano (`reagenti_mancanti`, proposta 10 a)

Al posto di «Mancano i reagenti.» (`Magic::cast`, `N:core/magic.cpp`): «Mancano i reagenti:
belladonna, cenere sulfurea.», con i nomi del glossario (contesto `motore/reagent`; i nomi inglesi
di `magic.cpp` restano solo nel motore). Mancano quelli che non ha nessuno: l'incantatore e, con la
comodità seguente, i compagni accanto. Il `lancio_negato` del registro ha `mancano` (la maschera di
`reag`), con la comodità accesa o spenta.

### Reagenti dai compagni (`reagenti_compagnia`, proposta 10 b)

Chi lancia prende i reagenti che gli mancano da un compagno accanto (`comfort_companion_near`, come
sopra), il primo della compagnia che li ha, e solo se li trova **tutti**: un incantesimo che non
parte non costa niente a nessuno. Una riga per compagno: «Reagenti presi da Iolo: belladonna,
cenere sulfurea.». L'`incantesimo` del registro ha `prestati` (la maschera dei reagenti dati).
Spenta nella modalità purista (critica).

### Parole accentate cliccabili (`parole_accentate`, proposta 11)

Le lettere accentate della build italiana sono i byte `[ ] | { _ =` (`tools/README.md`), e Nuvie
le trattava da punteggiatura. Con la comodità:

- nello stile U7 (`ConverseGump::parse_token`) il pulsante è la parola intera, «tè» e non «t»,
  «virtù» e non «virt»; al clic (`input_add_string`) le accentate diventano vocali semplici, come
  sono scritte le chiavi dei dialoghi («tè» è `te`);
- nella pergamena classica il clic su una parola (`MsgScroll::MouseUp`) la prende con le
  accentate rese vocali semplici (prima «tè» dava «t», che nessuna chiave riconosce), e la prende
  **anche sulla prima lettera**: `get_token_string_at_pos` dava la parola precedente (lo spazio)
  quando il clic cadeva sulla prima colonna di una parola (`MsgLine::get_text_at_pos`, che contava
  la fine della parola prima come sua; con la comodità `exact`); così metà di «tè» non era un
  pulsante;
- la parola evidenziata resta evidenziata fino in fondo, accentate comprese (`Font::drawString`),
  anche nello stile WOU, dove però il clic non fa nulla (`ConverseGumpWOU::MouseUp`, di Nuvie).

Lo stile U7 resta un'opzione delle Opzioni di gioco, non l'impostazione di serie (critica). Il
confronto delle chiavi (`check_keywords`) non cambia.

La modalità purista non la spegne (decisione del 1° ottobre): il pulsante tronco è un difetto
della traduzione, non un comportamento dell'originale. Resta spegnibile a mano, e allora tornano anche
il clic sulla prima lettera che prende la parola prima e l'evidenziazione che si ferma
all'accento, come in Nuvie.

### Data e lune dagli orologi (`ora_lune`, proposta 24)

Guardando un orologio, o una meridiana di giorno (di notte tace, come prima: `look_clock`), dopo
l'ora:

    Oggi è il giorno 15 luglio dell'anno 161.
    I portali lunari portano alla pietra lunare dell'Onestà.

Il primo del mese «Oggi è il primo agosto dell'anno 161.». La meta è quella di `enter_moongate`, con
la regola dell'originale (D21a): il calcolo ora è in una funzione sola, `moongate_stone_now`, che usano
tutti e due. È la pietra lunare della virtù, ovunque sia sepolta; se la pietra è nello zaino «I
portali lunari non portano da nessuna parte: la pietra lunare … non è sepolta.»; se nessuna luna è in
cielo (i portali blu non ci sono, `Weather::update_moongates`) «I portali lunari sono chiusi.». Le
fasi le mostra già la striscia del sole e delle lune. Mesi e virtù: contesti `motore/month` e
`motore/moonstone`.

### Le prove (1° ottobre 2026)

Gioco vero su Xvfb `:72`, `SDL_AUDIODRIVER=dummy`, configurazione, salvataggi e coda nella cartella
scratch dell'agente (`f55b/motore2`), copie del salvataggio dell'utente modificate da `prova.py`
(data, ora, posizioni, oggetti tolti e dati, porte e forzieri), `--path=build/ul6` in sola lettura.
Comodità impostate dal file `preferenze` (`pref.sh`) e una volta dal menu. Esiti letti sullo schermo,
nel registro (`SEG-*.jsonl`) e in `vivo.json`.

| Comodità | Prova | Esito |
|---|---|---|
| dispensa | bivacco a 411,306, compagnia del salvataggio (l'Avatar ha l'aglio in testa allo zaino) | accesa: l'Avatar mangia una porzione di carne di Dupre (`cibo` 129, `dispensa` 67), gli altri la loro porzione; spenta: l'Avatar mangia l'aglio, Dupre la birra, Iolo l'idromele, «ha del cibo» |
| dispensa | solo aglio (Avatar), un uovo e una torta (Iolo) | l'Avatar mangia la torta; Dupre e Shamino «non ha cibo (si conserva una testa d'aglio)», Iolo «(si conserva un uovo di drago)»; `riposo` `pasti` 1, `dispensa` 4 |
| dispensa | restano solo la birra di Dupre e il vino di Shamino | «Avatar beve della birra.», «Dupre beve del vino.» (`dispensa` 67 a tutti e due), Shamino e Iolo senza pasto. Era prima della dispensa come l'originale: oggi le bevande restano (§ «Le prove della dispensa come l'originale») |
| dispensa | «Modalità purista» dal menu, Salva, bivacco | il file `preferenze` ha `dispensa_sicura=si` e le altre `no`, `vivo.json` lo stesso; al bivacco l'aglio resta (`dispensa` 67): D20a. (Prima della decisione sulle parole accentate: oggi la purista lascia anche `parole_accentate=si`, sotto) |
| dispensa | doppio clic sull'aglio nell'inventario | domanda; N e Esc: 29 teste restano; S: «Mangiate il cibo.», 28 e `cibo` 67; spenta: lo mangia subito. Uovo di drago: la sua domanda |
| portachiavi | porta 296,357 (chiave 14), chiave a Dupre accanto | «sbloccata con la chiave di Dupre» (`porta` `chiave_di` 2), al passo dopo «aperta!»; purista: «è chiusa a chiave» due volte; chiave all'Avatar: «serratura aperta», senza `chiave_di` |
| portachiavi | modalità solitaria (tasto 1/2) | Dupre a un passo: si sblocca; Dupre a quattro passi: chiusa; solista Dupre, chiave all'Avatar accanto: «sbloccata con la chiave di Avatar» (`a` 2, `chiave_di` 1) |
| portachiavi | forziere 293,351 reso chiuso con la chiave 14, chiave a Dupre | «sbloccato con la chiave di Dupre», `forziere` `chiave_di` 2 |
| reagenti | Rivela magia (belladonna e cenere) senza i due reagenti, nessuno li ha | «Mancano i reagenti: belladonna, cenere sulfurea.», `lancio_negato` `mancano` 130 |
| reagenti | Iolo accanto li ha / Iolo uno e Dupre l'altro / Iolo a cinque passi | «Reagenti presi da Iolo: belladonna, cenere sulfurea.» (`prestati` 130, a Iolo ne resta uno di meno); due righe, Iolo e Dupre; mancano tutti e due |
| reagenti | purista con Iolo accanto; solo `reagenti_mancanti` spenta | «Mancano i reagenti.» |
| parole | Iolo, «impr»: «… solo per un @tè.» | pergamena classica: «tè» evidenziata intera, clic sulla «t» → «te» → «E va bene, allora facciamo una Follia di Frasier.»; spenta: evidenziata solo la «t», clic sulla «è» → «t» → «Chiedetelo a Shamino.». Stile U7 (bersaglio permanente con `general/converse_gump=u7style`): pulsante «tè» intero → la Follia di Frasier; spenta: pulsante «t» → «Chiedetelo a Shamino.». Stile WOU: «tè» evidenziata intera; il clic, come sempre in quello stile, non scrive nulla |
| ora e lune | orologio a 300,350 | 15/7 10:31 Onestà; 8/7 21:01 Valore; 8/7 21:31 Sacrificio; 21/7 6:31 Umiltà (le mete della prova P8); 1/8 «primo agosto», Onestà; 3/7 20:00 «sono chiusi»; purista: solo l'ora |
| ora e lune | meridiana a 307,420 | 15/7 10:31: data e Onestà; 22:10: tace |
| portali | dopo il riordino del calcolo, tre casi di MOTORE-1 | 15/7 10:16 Onestà 935,262; 8/7 21:16 Valore 159,942; 21/7 6:01 Onore 327,822 |

Strumenti delle prove nella cartella scratch dell'agente (`f55b/motore2`): `prova.py` e `salv.py`
(salvataggi), `s.sh`, `pref.sh`, `bivacco.sh`, `porta.sh`, `lancio.sh`, `parola.sh`, `orologio.sh`,
`meridiana.sh`, `giro.sh`.

### Le prove della chiusura (1° ottobre 2026)

Agente MOTORE della chiusura della F5.5. Gioco vero su Xvfb `:70`, configurazione, salvataggi, coda
e `preferenze` nella cartella scratch (`f55d/motore`), copie del salvataggio dell'utente riscritte da
`prova.py`, `--path=build/ul6` in sola lettura.

| Che cosa | Prova | Esito |
|---|---|---|
| purista dal menu | Comodità, tutte accese → «Modalità purista» | si spengono portachiavi, reagenti (due), ora e lune, portali; **dispensa e parole accentate restano «sì»**. Salva: `preferenze` con `parole_accentate=si`, `vivo.json` `comodita` `{…,"parole_accentate":1,…,"purista":1}` |
| purista con le due spente a mano | dispensa e parole a «no», poi «Modalità purista», Salva | restano «no» tutte e due; `purista` 1 con tutte a 0 |
| `purista` 0 | «Tutte accese» e solo i portali in combattimento a «no» | `purista` 0 (la purista vuole anche le altre spente) |
| purista dal file | `preferenze` della purista, avvio | `vivo.json` `purista` 1 con `dispensa_sicura` e `parole_accentate` 1 |
| parole nella purista | Iolo a 412,306, «impr»: «… solo per un @tè.» | «tè» evidenziata intera; clic sulla «t» → «te» → «E va bene, allora facciamo una Follia di Frasier.» (con la purista di prima: «t» e «Chiedetelo a Shamino.») |
| riga vuota | doppio clic sull'aglio (29) dell'Avatar, «S» | «… stesso? (S/N) S», riga vuota, «Mangiate il cibo.», **riga vuota**, «Avatar:» (come dopo un uso qualsiasi, `Events::endAction`); aglio 28, un `cibo` 67. «N» ed Esc come prima: riga vuota e prompt, aglio 28 |

### Le prove della dispensa come l'originale (1° ottobre 2026)

Le ha fatte l'agente MOTORE dopo la prova P9, nel gioco vero su Xvfb `:67`. Configurazione,
salvataggi, coda e `preferenze` stavano nella cartella scratch (`f55e/motore`). Le copie del
salvataggio dell'utente le ha riscritte `prova.py` (15 luglio 10:31, compagnia a 411,306, oggetti
tolti e dati); `--path=build/ul6` era in sola lettura. Ogni prova è un bivacco di un'ora
(`bivacco.sh`). Il cibo prima e dopo viene da `inventario` di `vivo.json` (`cibo.py`), i messaggi
dallo schermo, i pasti dal registro.

| Caso | Comodità | Cibo prima | Messaggi | Dopo e registro |
|---|---|---|---|---|
| solo bevande | tutte accese | birra (Dupre), vino (Shamino), idromele (Iolo) | «Avatar non ha cibo (si conserva della birra).», «Dupre … (si conserva della birra).», «Shamino … (si conserva del vino).», «Iolo … (si conserva dell'idromele).» | le tre bevande restano; nessun `cibo`, `riposo` `pasti` 0, `dispensa` 4 |
| aglio e carne | tutte accese | aglio 29 (Avatar), birra e 2 porzioni di carne (Dupre), vino (Shamino) | «Avatar mangia una porzione di carne.», «Dupre mangia una porzione di carne.», «Shamino non ha cibo (si conserva del vino).», «Iolo non ha cibo (si conserva una testa d'aglio).» | aglio 29, birra e vino restano, carne 0; `cibo` 129 con `dispensa` 67 (Avatar) e 117 (Dupre, che avrebbe bevuto la birra); `pasti` 2, `dispensa` 4 |
| dispensa spenta | `dispensa_sicura=no`, le altre accese | come sopra | tutti e quattro «ha del cibo» | come Nuvie: Avatar e Iolo mangiano l'aglio (da 29 a 27), Dupre beve la birra, Shamino il vino, le 2 porzioni di carne restano; `cibo` 67, 117, 115, 67 senza `dispensa`, `pasti` 4 |
| solo aglio e uovo | modalità purista (`purista` 1, dispensa e parole accese) | aglio 29 (Avatar), uovo (Iolo) | Avatar, Dupre e Shamino «non ha cibo (si conserva una testa d'aglio).», Iolo «(si conserva un uovo di drago).» | aglio e uovo restano; `pasti` 0, `dispensa` 4 |
| compagnia intera | tutte accese | il salvataggio così com'è: aglio, birra, vino, idromele, porzioni di carne, pane, torta, vasetto di miele, uva | tutti e quattro «mangia una porzione di carne.» | birra, vino e idromele restano; `dispensa` 67 (Avatar), 117 (Dupre), 116 (Iolo, che prima l'avrebbe bevuto), nessuna per Shamino (la carne era già la sua prima scelta); `pasti` 4, `dispensa` 3 |

`make -j` è pulito, senza avvisi. `tools/scummvm-it.patch` è rigenerata (77 file) e applicata su
un estratto pulito di v2.9.0: i file risultano identici all'albero. Nessun Lua cambiato, quindi
`ultima.dat` resta com'è. Nessun messaggio nuovo: «%s has no food (%s is kept).» e «%s eats %s.»
erano già in `traduzione/scummvm.po` e in `build/ul6/u6it_msg.tab`.

## I portali lunari come l'originale (D21a)

`enter_moongate` (`N:usecode/u6_usecode.cpp`) segue la regola della prova P8. È la stessa
regola di `mappa/web/assets/lune.js`:

- **fase 0**: il portale porta alla pietra dell'**Onestà**. La pietra è `(8 - fase) % 8`, quindi
  tutte e otto sono mete. Nuvie chiedeva la pietra 8, fuori limite, e lasciava dove si era;
- **pari distanza dallo zenit**: decide il minuto. Fino ai :29 vince la luna che tramonta
  (posizione maggiore di 12), dai :30 quella che sorge (minore di 12). Nuvie dava sempre
  Felucca;
- il resto non cambia: fasi dal giorno del mese, posizioni con l'aritmetica del C (all'ora 0
  Felucca vale 255), una pietra nello zaino (0,0,0) lascia dove si è, il portale funziona
  anche senza lune in cielo;
- **modo combattimento**: nell'originale il portale non porta. Qui succede solo con
  `portali_combattimento` spenta, cioè nella modalità purista o se il giocatore la spegne a
  mano. Di serie il portale funziona, come ha sempre fatto ScummVM, perché chi ci finisce sopra
  combattendo resterebbe fermo senza capire perché. Il commento nel codice lo spiega. I portali
  rossi (Sfera delle Lune) non sono stati provati nell'originale e non cambiano.

Prove nel gioco (1° ottobre 2026, Xvfb :73, copie del salvataggio dell'utente con data, ora e
compagnia riscritte, due passi a nord della pietra della Compassione, 503,358; il portale
compare al cambio d'ora; arrivo letto da `vivo.json` e dall'evento `portale` del registro):

| Caso P8 | Data e ora del passo | Meta nel gioco | Originale | Nuvie prima |
|---|---|---|---|---|
| p8 | 15 luglio 10:31 e 10:32 | Onestà 935,262 | Onestà | resta |
| pari1 | 8 luglio 21:01 | Valore 159,942 | Valore | Valore |
| pari1 | 8 luglio 21:31 | Sacrificio 831,166 | Sacrificio | Valore |
| pari2 | 11 luglio 15:31 | Valore 159,942 | Valore | resta |
| pari3 | 21 luglio 6:01 | Onore 327,822 | Onore | Umiltà |
| pari3 | 21 luglio 6:31 | Umiltà 919,934 | Umiltà | Umiltà |
| ta2 | 8 luglio 19:37 | Valore 159,942 | Valore | Valore |
| c2 | 15 luglio 1:32 | Sacrificio 831,166 | Sacrificio | Sacrificio |
| quasi1 | 6 luglio 1:32 | Sacrificio 831,166 | Sacrificio | Sacrificio |

Modo combattimento (15 luglio, 10:01): con la comodità accesa si arriva all'Onestà. Con la
comodità spenta (dal file e dal menu, con «Modalità purista») ci si ferma sul portale (503,358)
senza messaggio e senza evento `portale`. Spento il combattimento col tasto B, un passo fuori e
uno dentro portano all'Onestà, come nell'originale.

Strumenti delle prove: `prepara.py` e `giro.sh` nella cartella scratch dell'agente
(`f55b/motore1`).

## Diario nel gioco (`diario_gioco`, proposta 28)

*Dall'onda 4 il J si legge su un foglio largo, a parti, con l'ultimo colloquio e le parole: § «Onda 4 del motore». Quanto
segue descrive la pergamena, che resta con `pannello_lettura` spenta.*

F5.7, agente MOTORE-2, 7 ottobre 2026. Il file lo scrive il cronista (`mappa/cronista.py`,
`DiarioGioco`); il formato è il contratto di `TELEMETRIA.md` §9. Codice: `N:misc/journal.cpp`
(nuovo), `N:keybinding/key_actions.cpp` (`ActionJournal`), `N:keybinding/keys.cpp` e
`N:metaengine.cpp` (azione `JOURNAL`), `N:gui/widgets/msg_scroll.cpp` (le sezioni che Esc salta),
`N:misc/translation.cpp` (`TranslationPause`). Nessun Lua: `ultima.dat` non cambia.

**Il tasto è J.** Nell'originale i comandi sono A B C D G L M R T U e le cifre; in ScummVM non lo usano
né la mappa dei tasti (`metaengine.cpp`) né i vecchi file dei tasti di Nuvie (`u6keys.txt` usa O
e P). J come *journal*: la D è già «Posa». L'aiuto dei tasti (H) lo elenca dopo C e R:
«j - Leggi il diario» (`msgid` `Read the journal`, `gui`). Si riassegna come gli altri dalle
impostazioni dei tasti di ScummVM.

**Quando.** Solo con la comodità accesa e al prompt dei comandi (`MOVE_MODE`), anche a bordo e
in combattimento, come si legge un libro. Con la comodità spenta, quindi nella modalità purista, o
durante un altro comando, J è un tasto qualunque non assegnato (`handle_wrong_key_pressed`): al
prompt «cosa?», durante «Guarda-» annulla il comando. Così nella purista il gioco fa come l'originale.

**Che cosa mostra.** Dopo il prompt `>Leggi il diario:` (`Read the journal:\n`, `motore`), il
file, **una riga del file per una riga della pergamena**, con l'interruzione di pagina dei libri
(`look_sign`: `set_autobreak(true)`, il testo, `"\n\t"`), poi una riga vuota e il prompt. La
freccia in basso aspetta un tasto ogni 9 righe nuove; nella prima pagina la riga del comando
scorre via, come la riga «Guarda-» per un libro, e restano 9 righe del diario. Il file si legge
intero a ogni pressione: una riga nuova del cronista si vede al tasto dopo.

**Esc a fine pagina** (la freccia): nella cronaca salta alle missioni, che cominciano in cima
alla pagina dopo con `MISSIONI APERTE`; nelle missioni chiude il diario (riga vuota e prompt).
Ogni altro tasto va avanti, anche lo Spazio (che il motore altrimenti tratta come Esc: conta il
tasto vero); PagSu, PagGiù e le frecce scorrono come sempre. Il diario arriva alla pergamena in
due sezioni, dall'inizio alla riga prima di `MISSIONI APERTE` e da lì alla fine
(`MsgScroll::display_skippable_section`): Esc butta il resto della sezione da cui viene l'ultima
parola mostrata. Se la pagina finisce proprio con la fine della cronaca, la sezione è già finita
ed Esc va avanti alle missioni. I libri e i dialoghi non cambiano: le loro pagine non sono
sezioni.

**Il testo.**

- Non passa da `translate()` (`TELEMETRIA.md` §9.3: una riga uguale a una chiave della tabella
  dei messaggi verrebbe tradotta). Prova: un file con la sola riga `Rest` stampa «Rest», non
  «Riposa».
- Le sei accentate di ISO-8859-1 diventano i glifi del font (à `[`, è `]`, é `|`, ì `{`, ò `_`,
  ù `=`) se la traduzione è attiva, altrimenti le vocali semplici; á í ó ú valgono à ì ò ù.
- I segni che la pergamena o il font prendono per comandi, e che il cronista non scrive mai,
  sono sostituiti come li sostituirebbe lui (`[ { <` → `(`, `] } >` → `)`, `| \` → `/`, `_` →
  spazio, `= ~` → `-`) o tolti (`* @ ` ^`). Le maiuscole accentate diventano `A'` `E'` `I'` `O'`
  `U'`, le altre lettere latine perdono i segni (ä → a).
- Un file in UTF-8, scritto a mano, si riconosce e si legge come tale (« » → `"`, … → `...`).
- `\r`, spazi in coda e righe vuote in fondo si tolgono; una parola più lunga di 17 caratteri
  si spezza con il trattino, come fa `a_capo()` del cronista (la pergamena la taglierebbe).
- Oltre 256 KiB (il cronista resta sotto i 54 KB) si legge l'inizio fino all'ultima riga intera,
  poi `...`.
- Senza file, con un file vuoto o di soli spazi: «Il diario è vuoto.» (`The journal is
  empty.\n`, `motore`).

**Il file.** `U6_DIARIO`, se c'è, è il percorso del file (presente ma vuota: nessun diario).
Altrimenti `diario_gioco.txt` nella cartella del file di `U6_LIVE_STATE` (o dell'impostazione
`ultima6/live_state_file`), altrimenti nella cartella sopra la coda di `U6_TELEMETRIA`
(`…/privato/telemetria` → `…/privato/`). Con `gioca.sh` tutte e due danno `$SITO/privato/`, dove
il cronista lo scrive (`TELEMETRIA.md` §9.1): il lanciatore non cambia.

**Con le finestre di testo** (stile nuovo, o `general/use_text_gumps` a «sì»), come i libri, il
diario si apre nella finestra a pergamena (`ViewManager::open_scroll_gump`), al più 60000
caratteri, senza sezioni. Nella prova la finestra si apre con il diario e la freccia e un clic
sul testo la chiude, ma non si è riusciti a farla scorrere: la rotella non fa nulla, Invio va alla
mappa dei tasti («cosa?»), un clic vicino alla freccia una volta non ha fatto nulla e un'altra
l'ha chiusa. Il codice è quello dei libri (`look_sign` → `open_scroll_gump`, `ScrollWidgetGump`
di Nuvie, non toccato), ma non è stato provato con un libro: da verificare (aperto). Lo stile
originale con le finestre di testo spente, quello di serie e di `gioca.sh`, non ne è toccato.
*Nota dell'8/10/2026 (F6, prova P-M8 in `mappa/studio/_lavoro/f6/motore.md:497-527`): la rotella
scorre di una riga per scatto se il puntatore è sopra la finestra, e un clic sulle frecce scorre di
una riga; le frecce della tastiera non fanno nulla, PagSu e PagGiù scorrono la pergamena dei messaggi
dietro, Inizio e Fine aprono un inventario. La correzione (bloccare l'ingresso sulla finestra mentre è
aperta, Invio come pagina giù) è decisa per la F6.7 (`PROGETTO_F6.md` §3.10, D47 a) e vale anche per
libri e cartelli, che aprono la stessa finestra.* *Nota del 14/10/2026 (F6.7, D47 a): fatta. Finché la
finestra è aperta prende tutti i tasti (`gui->lock_input`, `N:views/view_manager.cpp:404` per il cartello e
`:415-420` per libri e diario; dalla F6.8 `:405` e `:416-423`): le frecce in su e in giù, PagSu e PagGiù la scorrono, Inizio e Fine vanno al
principio e alla fine, Invio va alla pagina dopo e dall'ultima la chiude (`N:views/scroll_widget_gump.cpp:177-181`, dalla F6.8 `:177-182`),
un altro tasto o un clic fuori la chiudono; la compagnia non si muove e la pergamena dietro resta ferma. Un tasto
tenuto premuto (J per aprire il diario, Invio su un libro) non la richiude appena aperta, perché le ripetizioni
valgono solo per scorrere, e Maiuscole, Ctrl o Alt da soli non contano (`N:views/scroll_view_gump.cpp:119-143`,
`N:views/sign_view_gump.cpp:126-133`). Prove: `_lavoro/f6/prove/f67/m1/LEGGIMI.txt`, punto 6;
`f67/col-scummvm/` (il tasto tenuto, trovato dal collaudo); `f67/fix-motore/esiti_tasti.txt`. Resta di Nuvie, nello
stile di serie senza finestre di testo: J tenuto a lungo sfoglia il diario nella pergamena fino in fondo, e a volte
lascia un «cosa?» (`f67/fix-motore/schermate/diario_pergamena_j_tenuto.png`).*

**Altro.** Nel Lua `comodita("diario_gioco")`; in `vivo.json` la chiave `diario_gioco`. Nessun
evento nel registro: un tipo nuovo andrebbe prima concordato con il cronista.

### Le prove (7 ottobre 2026)

Gioco vero su Xvfb `:56`, `SDL_AUDIODRIVER=dummy`, tutto nella cartella scratch dell'agente
(`f57/diario`): copia del motore appena compilato, copia di `build/ul6` con le tabelle nuove,
copie dei salvataggi di `f56b/motore` (slot 21, la bottega di Cullen), configurazione e
`preferenze` lì. Il sito è una copia: `dati/` del progetto e, come `privato/`, il
`dati/main` del sito di prova `f56c/verifica/sito`, con il cronista vero avviato su di essa
(`cronista.py --sito <copia>`). Esiti letti sullo schermo, nel file del diario, in `preferenze`
e in `vivo.json`.

| Prova | Esito |
|---|---|
| diario vero del cronista (63 righe, poi 67 al primo stato del gioco) | J: `Diario di Avatar`, riga vuota, `CRONACA`, …; 9 righe per pagina con la freccia, 7 pagine; ciò, mandò, è giuste; alla fine riga vuota e `Avatar:` `>` |
| una riga nuova | parlato con Cullen («nome», «ciao»): il cronista scrive `10:31 Conosci` / `Cullen a Britain.`; J subito dopo, quarta pagina: c'è |
| Esc | prima pagina, Esc: la pagina dopo comincia con `MISSIONI APERTE`; Esc: riga vuota e prompt; un terzo Esc apre il menu di gioco, come sempre. Esc nella terza pagina (cronaca non finita): missioni; Esc nella quarta (dove la cronaca finisce e le missioni cominciano): prompt. Una volta, in una sequenza rapida di tasti, con il prompt si è aperto anche il menu di gioco; la stessa sequenza ripetuta cinque volte non l'ha più fatto (probabilmente la ripetizione automatica dei tasti di Xvfb sotto carico, che varrebbe anche per i libri: aperto) |
| file mancante, di soli spazi, `U6_DIARIO` vuota | «Il diario è vuoto.» (va a capo dopo «è») |
| senza `U6_LIVE_STATE` | lo trova accanto alla coda (`privato/`) |
| riga `Rest` | «Rest», non tradotta |
| caratteri | UTF-8 con È, «», …, –, `[x] {y} <z> \|w\|`, `*a* @b` … `\h %i`, tabulazione, Ü ñ ß €: «E' già», `"virgolette" ...`, `(x) (y) (z) /w/`, `a b c d -e`, `-g /h %i tab`, «Unicodé n s»; ISO-8859-1 con `\r\n`: à è é ì ò ù, «E'», á → à |
| parole lunghe | `Precipitevolissi-` / `mevolmente ora`; una di 37 lettere in tre righe |
| 389 KB, 20 000 righe | si apre subito; tagliato a 256 KiB, quindi senza missioni: Esc nella cronaca chiude |
| finestre di testo (dominio `[ultima6]` permanente con `general/use_text_gumps=yes`) | si apre la finestra a pergamena con il diario; vedi sopra per lo scorrimento |
| aiuto dei tasti (H) | «c - Lancia un incantesimo», «r - Riposa», «j - Leggi il diario» |
| menu Comodità | ottava riga «Diario nel gioco (tasto J): sì»; «Modalità purista» la spegne con le altre quattro; Salva: `preferenze` con `diario_gioco=no`, `vivo.json` `"diario_gioco":0,"purista":1`; J: «cosa?» |
| `preferenze` all'avvio | `diario_gioco=no`: J dà «cosa?»; rimessa a `si`: il diario |
| J durante «Guarda-» | annulla il comando (`>Guarda-cosa?`), come un tasto non assegnato |

`make -j` è pulito, senza avvisi. `tools/scummvm-it.patch` è rigenerata (85 file, i nuovi
`misc/journal.{h,cpp}` con `git add -N`) e provata su un estratto pulito di v2.9.0 (`git archive`,
`git apply --check`, `git apply`): gli 85 file sono identici all'albero. Le quattro voci nuove
(`scummvm_extra.po`: `In-game journal (J key):` e `Read the journal`, `gui`; `Read the journal:\n`
e `The journal is empty.\n`, `motore`) sono in `build/ul6/u6it_gui.tab` e `u6it_msg.tab`, rifatte
con `u6it.py build --out <scratch>` (cambiavano solo le due tabelle) e copiate.

Strumenti delle prove nella cartella scratch dell'agente (`f57/diario`): `s.sh`, `gump.ini`.

## Carta di Britannia (`mappa_mondo`, proposta 32)

*Dall'onda 4 la carta ha i nomi delle città, il segno d'oro della compagnia e, con un secondo W, la vista da vicino: § «Onda 4
del motore».*

F6.7, lavoro motore 2, 14 ottobre 2026 (`PROGETTO_F6.md` §3.9, decisioni D42-D45 a, D51 a; la ricerca è in
`_lavoro/f6/motore.md` §1). Codice: `N:gui/widgets/world_map.h` e `world_map.cpp` (nuovi), `N:keybinding/key_actions.cpp`
(`ActionWorldMap`), `N:keybinding/keys.cpp` e `N:metaengine.cpp` (azione `WORLD_MAP`, tasto W),
`N:usecode/u6_usecode.cpp` (`use_crystal_ball`, `crystal_ball_look`), `N:misc/comforts.h` e `comforts.cpp`,
`engines/ultima/module.mk`. Nessun Lua: `ultima.dat` non cambia. Nessun testo in
`BOOK.DAT` (D45 a).

**L'immagine** è `WORLDMAP.BMP` del gioco, la carta d'insieme che Origin ha disegnato e che l'originale non apre mai
(P-M1, P-M2): 128×128 pixel nella tavolozza del gioco, un pixel per 8×8 caselle, cioè un grado del sestante. Si
legge dalla cartella del gioco a ogni apertura. Se manca, o non è di 128×128, il gioco fa come con la comodità
spenta. Non c'è nessun file da distribuire.

**Il tasto è W**, che l'originale non usa. Nell'originale i comandi sono A B C D G L M R T U e le cifre. In ScummVM nessun'altra
azione usa la w senza modificatori: c'è solo Meta+w, il trucco «Magia illimitata», che l'aiuto non elenca. Anche i
vecchi file dei tasti di Nuvie hanno solo Alt-w. Al prompt dei comandi, con la comodità accesa:

- **in superficie**: `>Leggi la carta:` e la carta sopra la finestra della mappa, su fondo nero come la vista della
  gemma. Sopra c'è il titolo «Carta di Britannia», sotto i gradi del mirino («Lat. 1 N long. 1 O»). La posizione
  della compagnia lampeggia: un grado bianco in una croce nera, 400 ms acceso e 400 spento. Le frecce e il
  tastierino muovono il mirino di un grado; tenute premute continuano. Un clic porta il mirino su un punto, un
  secondo clic sullo stesso punto vale Invio.
  - **Invio** chiude e scrive i gradi del mirino nella pergamena, come il sestante («Lat. 1 S, long. 4 E»).
  - **Esc**, di nuovo W, qualunque altro tasto, il tasto destro o un clic fuori dalla carta chiudono e basta. Il
    tasto è consumato, come per gli strumenti (D46 a).
  - Mentre la carta è aperta il mondo è fermo (`pause_world`, come per la gemma).
- **sotto terra** (livelli 1-5, compresa la Terra dei Gargoyle): `>Leggi la carta:`, `Qui sotto la carta non serve.` e
  il prompt, senza carta.

Con la comodità spenta, quindi anche nella modalità purista, W è un tasto non assegnato, come J. Lo stesso vale durante
un altro comando: al prompt il gioco risponde «cosa?», durante «Guarda-» annulla il comando.

**Sotto terra la carta non c'è: è la cosa più fedele.** La carta mostra solo la superficie, e sotto terra il gioco
stesso non sa dire dove si è: nei sotterranei il sestante «Non si può usare». La Terra dei Gargoyle ha gradi suoi, a
due caselle (il sestante divide per 2, `use_sextant`), che non coincidono con quelli della carta. Con il segno della
compagnia, la carta della superficie sarebbe sbagliata; senza segno, non direbbe niente di più della mappa di stoffa.
Anche la sfera, sotto terra, guarda il livello in cui si è con un quarto del passo: un punto scelto sulla carta della
superficie la manderebbe altrove. Quindi sotto terra W dice una riga, e la sfera chiede i gradi come nell'originale.

**La sfera di cristallo.** Il tiro sull'intelligenza che può ferire viene prima ed è invariato. Poi, in superficie e
con la comodità accesa, al posto di «Inserite i gradi seguiti da N, S, E o W.» compaiono `Scegliete il punto sulla
carta.` e la carta. Il mirino parte dalla compagnia e resta nei limiti della sfera: latitudine da 44 N a 80 S,
longitudine da 37 O a 88 E (`use_crystal_ball`).

- Invio, o il secondo clic, scrive i gradi come il sestante e fa partire l'occhio del mago con lo stesso calcolo dei
  gradi battuti: il pixel (px, py) è la casella (px×8, py×8) (`crystal_ball_look`). Poi «Fatto».
- Esc chiude senza occhio del mago: resta solo il prompt.
- Sotto terra, o con la comodità spenta, la sfera chiede i gradi come nell'originale.

Il registro degli eventi scrive lo stesso `uso` `sfera_vista` di prima; non ci sono tipi nuovi.

**Il mirino è nero**, perché il nero non c'è nella carta. La carta ha i 19 pixel bianchi con l'indice 255, grigi,
giallo, viola, rosso, azzurro. I quattro bracci di tre gradi lasciano libero il grado puntato e gli otto attorno.
Prima, su un modello, si sono provati altri colori: il magenta si perde sulla palude e sulle strade rosse, il giallo
sul deserto e sui bianchi.

**Gli stili.** La carta è grande quanto permette la finestra della mappa, con una riga di testo sopra e una sotto.
Nello stile originale occupa tutta la finestra, 160×160 pixel, con un pixel a grado. Nello stile nuovo e in
«original+_full_map» a 640×400 è di 256 pixel, due a grado, in un riquadro con la cornice grigia al centro della
finestra.

**La comodità.** È la nona riga del menu Comodità, «Carta di Britannia (W):» (`Map of Britannia (W key):`, `gui`):
accesa di serie, spenta nella purista. Per la D51 (a), chi ha un file `preferenze` tutto al valore purista, scritto
da un motore che non conosceva `mappa_mondo`, la trova spenta, e il file non si riscrive. Nel Lua è
`comodita("mappa_mondo")`, in `vivo.json` la chiave `mappa_mondo`. L'aiuto dei tasti (H) la elenca dopo il diario:
«w - Carta di Britannia» (`Map of Britannia`, `gui`).

**I testi** sono in `traduzione/scummvm_extra.po`:

- `gui`: `Map of Britannia (W key):` e `Map of Britannia`;
- `motore`: `Read the map:\n`, `Below ground the map is of no use.\n`, `Choose the place on the map.\n`,
  `Map of Britannia` (il titolo) e `%d{%s %d{%s`. Quest'ultima sono i gradi sotto la carta, «Lat. %d %s long. %d %s»,
  senza la virgola per stare nei 20 caratteri della riga;
- i gradi nella pergamena usano la voce del sestante, `\n%d{%s, %d{%s\n`.

Le tabelle sono state provate con `tools/u6it.py build --out <scratch>`: rispetto a `build/ul6` cambiano solo
`u6it_msg.tab` (5 righe) e `u6it_gui.tab` (2 righe, più le 12 «gui/tasto» del lavoro motore 1). `build/ul6` l'ha
rifatta la chiusura della F6.7 (14/10/2026), con `SAVEGAME` e `CONFIG.U6` intatti: sono cambiate solo le due tabelle.

### Le prove (14 ottobre 2026)

Il gioco vero su Xvfb `:72`, con copie in scratch: il binario, la build con le tabelle nuove, la configurazione,
`preferenze`, XDG e il sito di prova. I salvataggi vengono dal banco (`banco.py`) e si caricano dallo slot
«Salvataggio Originale». Gli strumenti e gli scenari sono in `_lavoro/f6/prove/f67/m2/`: `carta.sh` fa tutti i casi
e scrive `carta_esiti.txt`; le schermate sono in `schermate/`, i dettagli in `LEGGIMI.txt`. Per le prove della sfera,
nella copia del salvataggio l'INT dell'Avatar è a 45, così il tiro non ferisce; il caso `ferita` la lascia a 16.

| Prova | Esito |
|---|---|
| W nella sala del trono (303,352), stile originale | `>Leggi la carta:`, la carta in tutta la finestra della mappa, «Lat. 1 N long. 1 O», compagnia che lampeggia sul castello |
| frecce, poi Invio | 5 a destra e 2 in giù: «Lat. 1 S long. 4 E» sotto la carta; Invio: «Lat. 1 S, long. 4 E» nella pergamena, poi il prompt |
| Esc; W due volte; tasto destro; clic fuori | chiudono, nella pergamena solo il prompt |
| due clic sullo stesso punto | il primo sposta il mirino («Lat. 26 S long. 23 E»), il secondo vale Invio |
| il tempo | ora e posizione uguali prima, dopo 12 s con la carta aperta e alla fine (`vivo.json`) |
| sfera in superficie | `>Usa-sfera di cristallo`, `Scegliete il punto sulla carta.`; 2 a sinistra e 3 in su, Invio: «Lat. 4 N, long. 3 O», l'occhio del mago su 280,328 (come i gradi battuti «4N» e «3W»), Esc, «Fatto»; nel registro un `uso` `sfera_vista` |
| sfera, Esc sulla carta | solo il prompt, niente occhio né «Fatto» |
| sotterraneo (83,90,1) | W: «Qui sotto la carta non serve.»; la sfera chiede i gradi, «10n» e «5w» si scrivono (la W va nella risposta), occhio del mago, «Fatto» |
| Terra dei Gargoyle (146,128,5) | W: la stessa riga; la sfera chiede i gradi |
| `preferenze` della purista con `mappa_mondo=no` | W: «cosa?»; la sfera in superficie chiede i gradi |
| D51: `preferenze` tutto purista senza `mappa_mondo` | spenta (`vivo.json`: `mappa_mondo` 0, `purista` 1), W «cosa?»; il file non si riscrive |
| D51: lo stesso con `portachiavi=si` | accesa, W apre la carta; il file non si riscrive |
| menu Comodità | nona riga «Carta di Britannia (W): sì»; «Modalità purista» la mette a «no»; Salva: `preferenze` con `mappa_mondo=no`, W «cosa?» |
| stile nuovo, 640×400 | la carta di 256 pixel nel riquadro al centro, i gradi sotto; Invio e la sfera come sopra (l'occhio del mago a tutto schermo) |
| «original+_full_map», 640×400 | come lo stile nuovo, con la pergamena classica in italiano |
| il colore del mirino, nei due stili | nero, si vede sul castello, sul pixel bianco 43,27, sulla palude viola 46,7 e sul mare 70,60 |
| aiuto dei tasti (H) | «c - Lancia un incantesimo», «r - Riposa», «j - Leggi il diario», «w - Carta di Britannia»; nessun'altra riga con la w |
| W durante «Guarda-» | «Guarda-cosa?», come J |
| W in un dialogo (Dupre) | «dite:wow»: la W si scrive. Il primo tasto dopo il saluto si perde, ma succede anche con una «a»: non dipende dalla W |
| W lanciando un incantesimo (libro impugnato) | «Lancia-Wis»: la W è la sillaba |
| W dopo il dialogo e l'incantesimo | apre la carta |
| il tiro della sfera con l'INT vera (16) | ferisce prima della carta («ferite superficiali», evento `sfera_ferita`), come prima; quando non ferisce, la carta |

**Aperto.** Nello stile nuovo la pergamena dei messaggi è in inglese: «Read the map:», ma anche «Use-» e «Done», che
non sono della carta. `MsgScrollNewUI::display_string` toglie gli a capo in fondo a ogni testo e li rimette davanti
al testo dopo, prima che `MsgScroll` lo traduca, quindi la chiave non coincide più. È un limite dello stile nuovo, non
della carta. Il titolo e i gradi dentro la carta sono in italiano anche lì. *Corretto nella F6.8* (14/10/2026;
`_lavoro/f6/prove/f68/motore-a/LEGGIMI.txt`, punto 3): la stringa si traduce intera appena arriva, come nello stile
originale, e solo dopo si spostano gli a capo (`gui/widgets/msg_scroll_new_ui.cpp`, `MsgScrollNewUI::display_string`;
`MsgScroll::display_translated_string`). Ora «Leggi la carta:», «Usa-sfera di cristallo», «Scegliete il punto sulla
carta.», «Fatto», «Guarda-cosa?»; lo stile originale non cambia di un pixel (collaudo,
`_lavoro/f6/prove/f68/col-scummvm/LEGGIMI.txt`, esito 4). Riga `pergamena-stile-nuovo` del Manuale.

*Il primo tasto dopo il saluto* (riga «W in un dialogo», qui sopra), guardato nella F6.8: non è un difetto. È il tasto
che chiude la pausa di pagina: la descrizione di Dupre riempie la pergamena e il gioco aspetta un tasto prima del
saluto; l'originale fa lo stesso, con la stessa freccia in fondo alla pergamena (`_lavoro/f6/prove/f68/motore-a/LEGGIMI.txt`,
punto 5).

## Canto del bardo (`canto_bardo`, D29 e D30)

F6.7, lavoro motore 3, 14 ottobre 2026 (`PROGETTO_F6.md` §3.6, decisioni D29 a, D30 a e D51 a; la ricerca è in
`_lavoro/f6/motore.md` §2). La strofa la compone il cronista (`mappa/cronista.py`, `CantoBivacco`); il formato e le
regole sono il contratto di `TELEMETRIA.md` §10. Codice: `N:misc/bard_song.h` e `bard_song.cpp` (nuovi),
`N:core/timed_event.cpp` (`TimedRest::timed`, `bard_play`) e `timed_event.h`, `N:misc/journal.cpp`
(`journal_folder_file`), `N:misc/live_state.cpp` (i campi `canto` e `cantore`), `N:script/script.cpp` (all'avvio del
motore, `bard_song_reset`), `N:misc/comforts.h` e `comforts.cpp`, `engines/ultima/module.mk`. Nessun Lua:
`ultima.dat` non cambia. Nell'originale «Iolo fa musica.» è una riga fissa.

**Che cosa fa.** Al bivacco ScummVM dice «A tavola!», «Iolo suona una melodia.» e i pasti, uno ogni mezzo secondo.
Finiti i pasti la compagnia si corica e il gioco scrive chi monta di guardia. Con la comodità accesa, subito dopo,
nella stessa riga di tempo, il bardo canta:

```
Dupre monta di
guardia mentre la
compagnia riposa.

Iolo canta:
Ecco "Sotto le
stelle"
per tutti quanti!
avanti, avanti!
```

La riga `Iolo canta:` (`\n%s sings:\n`, `motore`) è tradotta; i versi no: sono già in italiano, e si stampano sotto
`TranslationPause`, una riga del file per una riga della pergamena, con le accentate nei glifi del font come il diario
(`journal_lines`). Niente attesa di un tasto: il bivacco è un evento a tempo. La strofa resta sulla pergamena per tutto
il sonno (circa 6 secondi per 8 ore), poi sopra vengono le righe di chi guarisce e il prompt.

**Dopo la guardia, non prima.** Il contratto (`TELEMETRIA.md` §10.5) diceva «subito prima di `sleep()`, cioè prima della
riga di chi fa la guardia». Così però non ci sta. Misurato nel gioco: la pergamena dello stile originale mostra 9
righe sopra quella del cursore, e la riga della guardia ne prende fino a quattro più quella vuota («Sir Thomas monta /
di guardia mentre / la compagnia / riposa.»). Con la strofa prima, già con una strofa di 5 righe (1 + 5 + 1 + 4 = 11)
«Iolo canta:» e il primo verso uscirebbero subito dalla pergamena. Dopo la guardia ci stanno sempre: «Iolo canta:» e al più 8 righe sono 9, e la riga vuota prima,
se non c'è posto, è quella che scorre via. Il bardo lascia la figura che suona nello stesso istante in cui
comincia il canto (`sleep()` la toglie e corica la compagnia): sullo schermo le due cose arrivano insieme.

**Chi canta.** Con la comodità accesa il bardo è quello del cronista (`cantore_di()`), così il gioco e la Cronaca dicono
lo stesso nome: Iolo (4) se è nella compagnia, se no il primo, nell'ordine della compagnia, fra Gwenno (66) e Leodon
(113), i soli musicisti che si uniscono (`bard_song_bard`). Lui suona la melodia ai pasti e canta dopo. Nuvie faceva
suonare il primo musicista della compagnia (la figura 386): con Gwenno prima di Iolo suonava Gwenno. Con la comodità
spenta, o senza nessuno dei tre (un altro musicista nella compagnia), si fa come Nuvie e non si canta.

**Quando si canta.** Solo se vale tutto questo (`bard_song_sing`); altrimenti il bivacco è quello di sempre, senza
nessun messaggio in più (il log del motore, con `-d1`, dice perché):

1. la comodità è accesa e c'è il bardo del cronista;
2. il file c'è: `canto_bivacco.txt` nella cartella del diario in gioco (`journal_path()`: quella di `U6_DIARIO`, se no
   di `U6_LIVE_STATE` o di `live_state_file`, se no quella sopra `U6_TELEMETRIA`; `U6_DIARIO` vuota: niente diario e
   niente canto). È un file e non una cartella, di al più 4096 byte, letto tutto al bivacco;
3. torna col contratto, senza aggiustarlo: la prima riga è esattamente `CANTO <n> <gm>` (`n` da 1 a 10 cifre senza zero
   in testa e che stia in 32 bit, `gm` da 1 a 10 cifre); poi da 1 a 8 righe, ciascuna da 1 a 17 caratteri, senza spazi
   in testa o in coda, coi soli caratteri del §9.2 (l'ASCII stampabile tranne `` * < > ` @ [ ] | { } _ = \ ^ ~ % ``, e
   le sei accentate di ISO-8859-1); ogni riga chiusa da `\n`, anche l'ultima;
4. `gm` non viene dal futuro (non oltre i minuti di gioco di adesso, contati come il cronista) e non da più di 24 ore
   prima (1440 minuti: 24 ore esatte cantano ancora);
5. `n` non è l'ultimo cantato in questa sessione del motore: due bivacchi ravvicinati non cantano due volte la stessa
   strofa, anche se il cronista non l'ha ancora tolta (o non gira).

**`vivo.json`.** Dopo il canto, ogni stato porta `"canto"`: il numero `n` cantato e `"cantore"`: il numero del bardo (4,
66 o 113); 0 e 0 prima di ogni canto. Restano gli stessi anche dopo un caricamento, finché il bardo non canta un'altra
strofa, e tornano a 0 a un nuovo avvio del motore (anche dal launcher). Il cronista, vedendo un numero che non ha ancora
scritto, scrive la riga `canto` della Cronaca («Al bivacco Iolo canta: «...»») e toglie il file (`TELEMETRIA.md` §10.6).
Il registro degli eventi non ha campi nuovi: l'evento `riposo` resta com'era.

**La comodità.** È la decima riga del menu Comodità, «Il bardo canta le gesta:» (`Bard sings our deeds:`, `gui`):
accesa di serie, spenta nella purista. Per la D51 (a), chi ha un file `preferenze` tutto al valore purista, scritto da
un motore che non conosceva `canto_bardo`, la trova spenta, e il file non si riscrive. Nel Lua è
`comodita("canto_bardo")`, in `vivo.json` la chiave `canto_bardo`. La finestra delle comodità, con dieci righe, è alta
186 pixel dei 200 dello schermo.

**I testi** sono in `traduzione/scummvm_extra.po`: `gui` `Bard sings our deeds:` → «Il bardo canta le gesta:»; `motore`
`\n%s sings:\n` → «\n%s canta:\n» (la riga vuota prima, come per la guardia). Le tabelle sono state provate con
`tools/u6it.py build --out <scratch>`: rispetto a `build/ul6` cambiano solo `u6it_msg.tab` e `u6it_gui.tab`, di una riga
ciascuna per il canto (più quelle dei lavori motore 1 e 2). `build/ul6` l'ha rifatta la chiusura della F6.7
(14/10/2026): sono cambiate solo le due tabelle.

### Le prove (14 ottobre 2026)

Il gioco vero su Xvfb `:73`, con copie in scratch: il binario (sha1 `8c4c5be96dbd`), la build con le tabelle nuove, la
configurazione, `preferenze`, XDG e un sito di prova per caso. I salvataggi vengono dal banco (`banco.py`) e si caricano
dallo slot «Salvataggio Originale»: la compagnia in terre selvagge a sud di Britain (349,479,0) alle 20. Gli strumenti e
gli scenari sono in `_lavoro/f6/prove/f67/m3/`: `canto.sh` fa tutti i casi e scrive `canto_esiti.txt`; le schermate
sono in `schermate/`, i dettagli in `LEGGIMI.txt`. Il motore gira con `-d1`, così il suo log dice perché canta o no.
Ogni bivacco è di 8 ore, col secondo della compagnia di guardia (di 1 ora per i file che non tornano).

| Prova | Esito |
|---|---|
| compagnia di 4, senza file | «A tavola!», «Iolo suona una melodia.», i pasti, la guardia: come prima; `canto` 0 |
| una strofa valida di 5 righe | dopo la guardia «Iolo canta:» e le 5 righe, tutte sulla pergamena per tutto il sonno; `vivo.json`: `canto` 201, `cantore` 4 |
| la stessa strofa a un altro bivacco | non canta (già cantata in questa sessione) |
| dal futuro (un minuto avanti); di 24 ore e un minuto fa | non canta |
| di 24 ore esatte; una strofa di una riga sola | canta |
| i file che non tornano: una riga di 18, un `*`, `CANTO 0207`, 9 righe, una riga vuota, senza l'a capo in fondo, uno spazio in coda, le accentate in UTF-8, 5000 byte, una cartella al posto del file | non canta, nessun messaggio nel gioco; il log dice il motivo di ciascuno; il gioco non cade |
| 8 righe coi nomi lunghi, due di 17 («Ecco il Santuario» / «della Giustizia!» / … / «Spiritualità» / «e batte il cuore.») | canta, le righe di 17 stanno in una riga della pergamena, la à nel glifo del font |
| compagnia di 8 (Avatar, Dupre, Shamino, Iolo, Gwenno, Leodon, Beh Lem, Sherry), strofa di 8 righe («Il Santuario della Spiritualità ci accoglie…») | nove pasti, poi «Iolo canta:» e le 8 righe: tutte e nove sulla pergamena per tutto il sonno; poi una strofa di 5 righe, cantata |
| Iolo caduto, Gwenno nella compagnia | «Gwenno canta:»; `cantore` 66 |
| Iolo caduto, nessun musicista, col file | né melodia né canto; `canto` 0 |
| Gwenno prima di Iolo nella compagnia | «Iolo suona una melodia.» e «Iolo canta:» (`cantore` 4) |
| lo stesso nella purista | «Gwenno suona una melodia.», come Nuvie, e nessun canto |
| `preferenze` della purista con `canto_bardo=no` | nessun canto; `canto_bardo` 0, `purista` 1 |
| D51: `preferenze` tutto purista senza `canto_bardo` | spenta (`canto_bardo` 0, `purista` 1), nessun canto; il file non si riscrive |
| D51: lo stesso con `portachiavi=si` | accesa, Iolo canta; il file non si riscrive |
| menu Comodità | decima riga «Il bardo canta le gesta: sì»; «Modalità purista» la mette a «no»; Salva: `preferenze` con `canto_bardo=no`, `vivo.json` `canto_bardo` 0 e `purista` 1; al bivacco nessun canto |
| stile nuovo, 640×400 | la strofa nella pergamena dello stile nuovo, in italiano («Iolo canta:»). Nella prima corsa il gioco ha rifiutato il bivacco per nemici vicini (`riposo` `negato` `nemici`): rifatta, canta |
| il cronista vero su una copia del sito (`mappa/cronista.py --sito`) | primo bivacco: nessun file, la riga di sempre; il cronista vede il riposo, dà «Sotto le stelle» e scrive `CANTO 1 78146160` («Ecco "Sotto le / stelle" / per tutti quanti! / avanti, avanti!»). Secondo bivacco: Iolo la canta, `vivo.json` `canto` 1 `cantore` 4; nella Cronaca la riga `canto`, rif 4, «Al bivacco Iolo canta: «Ecco "Sotto le stelle" / per tutti quanti! / avanti, avanti!»», e il file è tolto; la riga è anche nel diario in gioco. Terzo bivacco, che cura di nuovo (il contatore del riposo riparte): niente file, la riga di sempre, nessuna riga in più nella Cronaca |

**Il resto.** `make -j8` coi file toccati ricompilati: nessun avviso. La patch (`git diff v2.9.0`, 97 file) si applica
con `git apply --cached --check` su un indice di v2.9.0 e con `patch -p1` su `git archive v2.9.0` (`engines/engine.cpp`,
`engines/ultima`, `devtools/create_ultima`): i 97 file sono identici a `scummvm-it`. `tools/u6it.py check`: 829 messaggi,
211 voci dei menu; `msgfmt --check-format` su `scummvm_extra.po`: ok.

**Aperto.** Il campo facoltativo `canto` dell'evento `riposo` non è scritto: nessuno lo legge, e il cronista sa già
la strofa cantata da `vivo.json`. *Nota del 14/10/2026 (chiusura della F6.7): il contratto di `TELEMETRIA.md` §10.3 e
§10.5 ora dice l'ordine di qui, il canto dopo la riga della guardia; per il cronista non cambia niente. Il commento
della comodità in `N:misc/comforts.cpp:71` dice ancora «before the sleep»: va corretto alla prossima modifica del
motore.*

## Onda 2 del motore (16 dicembre 2026)

Le aggiunte «Nel gioco» dell'audit del 15/12/2026 (`audit-2026-12-15/RAPPORTO.md`, «Profondità» 11;
`audit-2026-12-15/motore.md`, proposte 6, 7, 8, 9, 10). Nessuna comodità nuova: la finestra Comodità ha già
undici righe e ne entrano undici. Ognuna vive sotto una comodità che c'è, quindi con la comodità spenta, e nella
modalità purista, il gioco è quello di prima. Nessun Lua: `ultima.dat` non cambia. Resoconto, prove e schermate:
`audit-2026-12-15/onda2/gioco.md`.

**Le pietre lunari sulla Carta di Britannia** (`mappa_mondo`; `N:gui/widgets/world_map.cpp`, `load_stones`). Origin
ha disegnato i santuari su `WORLDMAP.BMP`: due gradi per due di azzurro chiaro (colore 11; sono sette, la
Spiritualità non è in superficie). Una pietra ancora al suo santuario quindi non si segna: la carta lo mostra già, e
il segno non svela niente. Si segnano:
- le pietre sepolte **lontano dal loro santuario** (la tabella `g_moonstone_loc_tbl`, `Weather::get_moonstone`,
  confrontata con le posizioni d'inizio, le `PIETRE_INIZIALI` del cronista): le ha trovate e risepolte la compagnia.
  Un grado magenta chiaro (13) in una X nera;
- con `ora_lune` accesa, **la pietra a cui portano ora i portali blu**, se c'è una luna in cielo e la pietra è sepolta
  in superficie (`moongate_stone_now`, la regola dell'originale, ora esportata da `u6_usecode.cpp` con
  `moonstone_virtue_name`): un grado blu (9, il blu dei portali) in un anello nero di otto gradi. È la notizia che
  l'orologio dà già con `ora_lune` («I portali lunari portano alla pietra lunare dell'Onestà»): la carta dice dove.
  Vale anche per una pietra al suo santuario.

Una pietra portata con sé (0,0,0) o sepolta sotto terra non si segna. Col mirino su una pietra segnata, sotto la carta
al posto dei gradi c'è il suo nome, «Pietra dell'Onestà» (voce `Moonstone %s`); dove non sta nella larghezza (stile
originale, 20 lettere: «Pietra della Spiritualità») la virtù sola (contesto `motore/virtue`). La tabella si legge una
volta all'apertura: con la carta aperta il mondo è fermo.

**L'ultimo canto in fondo al diario** (`diario_gioco` e `canto_bardo`; `N:misc/journal.cpp`, `N:misc/bard_song.cpp`).
Il cronista può togliere `canto_bivacco.txt` dopo il canto, quindi il motore tiene in memoria le righe cantate, il
bardo e i minuti di gioco della strofa (`bard_song_last_verse`). Il tasto J, dopo le missioni aperte, scrive una riga
vuota, «ULTIMO CANTO», «Iolo cantò:» e i versi, come terza sezione che Esc salta. Niente se in questa sessione del
motore non si è cantato, se `canto_bardo` è spenta, o se la partita caricata è più vecchia delle gesta della strofa.
Senza il file del diario: «Il diario è vuoto.» e poi il canto. Le righe si dimenticano alla fine del motore
(`bard_song_reset` anche in `Script::~Script`: nessuna stringa statica sopravvive a `g_system`).

**Quali reagenti mancano, già nel libro** (`reagenti_mancanti`; `N:views/spell_view.cpp`, `spell_view_gump.cpp`,
`N:core/magic.cpp`, `N:core/events.cpp`). Lanciando dal libro (C), la scelta di un incantesimo che segna 0 perché manca
un reagente (clic sul nome o sulla mappa, Invio) scrive subito «Luce», «Mancano i reagenti: cenere sulfurea.» e di
nuovo «Lancia-»: il libro resta aperto, il turno non passa, si può scegliere un altro incantesimo o chiudere con Esc.
Il conto è quello del libro, cioè quello di `Magic::cast`: i reagenti di chi lancia e, con `reagenti_compagnia`, quelli
dei compagni accanto. Solo per i reagenti: un livello o dei punti magia troppo bassi vanno avanti fino a `cast()`, che
lo dice come prima. Il registro scrive lo stesso `lancio_negato` `reagenti` con `mancano`. Spenta (e nella purista) il
lancio parte, il libro si chiude e `cast()` dice «Mancano i reagenti.», come Nuvie. Con il lancio illimitato (trucco)
non interviene.

**Dispensa sicura: di chi è il cibo** (`dispensa_sicura`; `TimedRest::eat`). Quando il cibo viene dallo zaino di un
altro della compagnia: «Sir Thomas mangia una porzione di carne dallo zaino di Dupre.». Il registro, a comodità accesa
o spenta, scrive `da` nell'evento `cibo` (e nella `bevanda` del doppio clic, `eat_food`), `TELEMETRIA.md` §3.

**Il karma per nome** (`barra_karma`; `KarmaBar::tell_tier`, `ActorView::MouseDown`). La vista dell'Avatar nello stile
originale ha una sola riga libera, di sette lettere, e «Sentiero della Virtù» ne ha venti: il nome non ci sta. Un clic
sul ritratto dell'Avatar nella sua vista, o sulla barra, scrive nella pergamena «Il vostro karma: Esemplare di Virtù.»
(al prompt dei comandi, fuori dai dialoghi). Il ritratto di un compagno, o la comodità spenta, non fanno nulla.

## Onda 3 del motore (22-23 dicembre 2026)

Dalla prova sul campo del 22/12/2026 e dalle scelte dell'utente G1 e G2. Resoconto, prove e schermate:
`analisi-2026-12-22/onda3/motore.md`.

**La finestra a pagine** (`N:menus/comforts_dialog.cpp`). Sette voci per pagina e tre righe di spiegazione
(`comfort_help()`): quella della voce sotto il mouse o scelta con le frecce. Il pulsante «1/2», PagSu e PagGiù
cambiano pagina; Invio cambia la voce scelta. «Modalità purista» e «Tutte accese» valgono per tutte le pagine.

**Segno sull'eroe in lotta** (`segno_avatar`; `MapWindow::drawAvatarMark`). Una freccina coi colori del gioco sopra il
personaggio che si comanda, solo in modo combattimento e se è sullo schermo.

**Schermo largo 16:9** (`schermo_largo`). La misura dello schermo si sceglie prima di aprirlo, quindi vale dal prossimo
avvio: dopo «Salva» la pergamena lo dice («Lo schermo cambierà al prossimo avvio del gioco.»). `nuvie.cpp` legge la
scelta appena letta la configurazione e imposta 480×270 con lo stile `original+` **per quella sessione soltanto**
(`Configuration::set_for_this_run`): chi la spegne ritrova lo schermo e lo stile di prima. 480×270 per due fa 960×540
e per quattro 1920×1080: a schermo intero su un 16:9 non restano bande. Che cosa cambia:
- la mappa occupa i 304 pixel a sinistra del pannello; il pannello è `PAPER.BMP` allungato a 270 righe
  (`Background::make_long_panel`, solo righe dell'originale ripetute), la pergamena ha quattro righe in più
  (`Game::get_panel_extra_lines`), e sotto stanno data, vento e le dieci icone dei comandi;
- **le uova** (i mostri che nascono) si schiudono fuori dalla vista: nella mappa larga si vedono 11 caselle a est e a
  ovest e 9 a nord e a sud, nell'originale 5. La distanza segue la vista (`MapWindow::get_sight`,
  `EggManager::spawn_eggs`), così nessuno compare dal nulla. Provato nei due formati;
- **chi si muove**: nell'originale agisce chi sta in una fascia attorno alla compagnia. Nella mappa larga agisce anche
  chi è sullo schermo fuori da quella fascia (`map_is_on_screen` in `u6/actor.lua`): non resta fermo in piena vista;
- scene, introduzione e creazione del personaggio restano 320×200, al centro.

Non è l'originale: si vede più lontano. Per questo nasce spenta, e la purista la spegne.

**Altre cose di quest'onda sotto comodità che c'erano già, o spente nella purista**: l'«ULTIMO CANTO» del diario J si
dimentica quando si carica una partita (`bard_song_forget_verse`); il messaggio della dispensa tace nella purista; se
un dialogo ha contato l'oro dell'Avatar e non è passata una moneta, alla fine una riga dice quale compagno ne ha di
più («Shamino ha più oro di voi: 65 monete.», `Converse::tell_companions_gold`); una parola scritta quando il
personaggio ha già chiuso il dialogo non diventa più una fila di comandi («La conversazione è finita.»,
`Events::drop_word_after_talk`). Le ultime due non hanno una voce loro: valgono fuori dalla purista.

## Onda 4 del motore (23 dicembre 2026)

Sessione GIOCO. Resoconto, prove e schermate: `analisi-2026-12-22/onda4/gioco.md`. Nessun Lua: `ultima.dat` non cambia.

**La carta W che orienta** (`mappa_mondo`; `N:gui/widgets/world_map.cpp`, `town_map.cpp`, `N:misc/places.cpp`,
`N:fonts/tiny_font.cpp`). Sulla carta ci sono i nomi delle città, quelli della carta di stoffa della scatola, e una freccina
d'oro dice dove siete (se coprirebbe un nome si mette sotto e punta in su: dal castello copriva «Empath Abbey»). Se siete in una città, o vicino, la riga in basso dice «W: Britain da vicino»: un altro W (o un clic
sulla riga) apre la pianta del luogo, con le porte segnate, le botteghe con la loro insegna e «Siete qui». Frecce o
trascinamento la muovono, Tab torna a Britannia, W o Esc chiudono.
- **Niente segreti.** La pianta mostra solo ciò che dalle strade e dalle stanze si raggiunge: le stanze chiuse da muri senza
  porta restano coperte, e così le porte segrete e la valle nascosta di Buccaneer's Den (`hide_unseen`, `find_mountains`). I
  nomi sono quelli stampati nel 1990: nessun sotterraneo, nessun santuario.
- Il carattere piccolo (`TinyFont`, 5 pixel) è disegnato per questa carta coi colori del gioco.

**Il foglio largo** (`pannello_lettura`; `N:gui/widgets/book_panel.cpp`, `paper.cpp`). Libri, pergamene, i piani del pallone, il
libro dei cerchi, il Codice e il J. Frecce, PagSu e PagGiù, rotella e clic sfogliano; Spazio e Invio vanno avanti e alla fine
chiudono; Esc chiude. Un testo che sta in una pagina sola è un foglietto sopra la mappa. Cartelli e lapidi restano nella
pergamena. Le righe sono di 17 lettere come nella pergamena, quindi gli a capo dei libri non cambiano.
- Un clic vale solo se comincia e finisce sul foglio (`pressed`): il foglio si apre alla pressione, e il rilascio dello stesso
  clic lo richiudeva. Per un foglio nuovo va provato **col mouse**, dalla mappa e dall'inventario, oltre che con la tastiera.

**Il J a parti** (`diario_gioco`; `N:misc/journal.cpp`, `talk_notes.cpp`). Linguette Diario, Cronaca, Missioni, Colloquio,
Parole, Canto (Tab passa alla prossima; compaiono solo quelle che hanno qualcosa).
- **Colloquio**: l'ultima conversazione, con le vostre domande. Si ricorda finché il gioco resta aperto e si dimentica
  caricando una partita.
- **Parole**: per ogni personaggio, «Da chiedere» e «Già chieste», solo fra le parole viste evidenziate. Le scrive il cronista
  in `privato/taccuino_parole.txt` (`TELEMETRIA.md` §12) e il motore ci unisce quelle dell'ultima conversazione. Mentre
  parlate con qualcuno, **Tab** mostra le sue: un clic su una di quelle da chiedere la chiede (`MsgScroll::ask_word`), una
  lettera chiude il foglio e comincia la domanda. I nomi propri hanno la maiuscola se l'aveva il testo (`is_a_name`).
- Con `pannello_lettura` spenta le parti vengono una dopo l'altra nella pergamena, ed Esc salta alla prossima.

**«L'ultima volta…»** (`diario_gioco`; `journal_tell_last_time`). Al primo caricamento dopo l'avvio la pergamena dice dove
eravate, che cosa avevate fatto e che cosa fare. Il testo è del cronista (`privato/ultima_volta.txt`, `TELEMETRIA.md` §11): se
manca, o non parla del salvataggio caricato (minuti di gioco e posizione), silenzio. Se con il titolo riempie la pergamena, si
ferma a fine pagina e un tasto va avanti.

**Nomi dei comandi** (`nomi_comandi`). Il tasto fra parentesi è quello in vigore: se lo avete cambiato, cambia anche lì.

**Segni di cattiva salute** (`salute_leggibile`). «V» veleno, «!» meno di dieci punti vita, «V!» tutti e due; nell'elenco della
compagnia e nella scheda del personaggio, a sinistra del numero. I colori restano.

**Salvataggi comodi** (`salvataggi_comodi`; `NuvieEngine::proposeSaveName`, `quickSaveUltima6`; `Engine::proposeSaveName`).
- Il nome proposto è luogo, data e ora del gioco, «Britain, 4 lug 8:42», pronto da cambiare. Un nome scritto da voi non si
  tocca, neanche se somiglia («Da Cullen, ore 9»): su un posto già usato si propone quello nuovo solo se il vecchio era nato
  così, cioè è un luogo e una data nella forma di oggi o in quella dei primi giorni (`is_place_and_date`).
- Il nome si legge intero sotto la figurina della griglia: `name_that_fits` misura la scritta e, se è lunga, toglie prima l'ora,
  poi accorcia il luogo (`place_name(…, brief)`: «Castello», «Sotterraneo 3»), poi toglie la data. Il luogo resta sempre.
- **F11** salva e **F12** carica, nel posto 99 («Rapido: …»). Prima di caricare il gioco fa l'autosalvataggio (se in ScummVM è
  acceso): chi sbaglia tasto ritrova la partita nel posto 0. Si era provato Ctrl+F11 per caricare, ma quando il gioco è
  occupato ScummVM legge Ctrl in ritardo, e il caricamento diventava un salvataggio sopra quello da riprendere.
- Dalla carta, dalla pianta e da un foglio F11 e F12 chiudono e poi agiscono. Dove non si può lo dicono sulla mappa
  (`tellNoQuickSave`): «Non si salva mentre parlate.», «Finite prima quello che state facendo.».

**Gamepad** (senza comodità: chi non lo collega non vede nulla). ScummVM dava già il puntatore alla levetta sinistra, i clic ad A
e B e il menu a Start. In più, solo per Ultima VI (`U6MoreInputs` in `N:metaengine.cpp`): la croce cammina, anche tenuta premuta
(`KeyBinder::repeat_pad_walk`), X usa, Y parla, il dorsale sinistro guarda, il grilletto sinistro prende, il destro apre e
chiude il combattimento, la pressione della levetta sinistra annulla e quella della destra conferma. Tutto si cambia dai «Tasti» di
ScummVM. Per scrivere nelle conversazioni serve la tastiera, o le parole cliccabili.

**Difetti corretti** (`traduzione/bug_originali.md`): la finestra che diventava 640×480, «Pixel non quadrati» che non faceva nulla,
i due comandi rapidi scambiati nella barra dei comandi nuova, lo spazio in testa a una domanda, le lettere perse scrivendo con più
pagine in attesa, i segni di interpunzione da soli a capo. Gli ultimi due e lo spazio restano com'erano nella purista.
