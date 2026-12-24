# Ultima VI in italiano — strumenti

La cartella `ul6/` (gioco originale, v4.5) non viene mai modificata. `u6it.py` controlla all'inizio di
`extract`, `build` e `check` che i file che legge siano quelli della versione 4.5 inglese per DOS (la copia di GOG,
`IMPRONTE` in `u6it.py`): con un'altra versione si ferma e dice che cosa fare, invece di fare una build in parte
inglese.

I percorsi `mappa/studio/_lavoro/…` citati qui (prove e script delle fasi) sono appunti di lavoro che restano sulla
macchina di chi sviluppa: non sono nel repository.

| Cartella | Contenuto |
|---|---|
| `tools/` | gli strumenti (Python 3, Pillow per font e grafica) |
| `src/converse/` | listati leggibili dei 200 script di dialogo (generati) |
| `src/U6.CH.png` | il font, 16×16 caratteri da 8×8 pixel (generato) |
| `traduzione/` | cataloghi `.po`, `charset.tsv`, `glossario.md`, `BRIEF_AGENTI.md`, `bug_originali.md` |
| `traduzione/lotti/` | i 15 lotti in cui sono stati tradotti i dialoghi (già riuniti in `dialoghi.po`: `unisci_lotti.py` di serie fa solo un rapporto, e con `--scrivi` riempie le sole voci ancora vuote, senza mai toccare le correzioni fatte dopo) |
| `mod/converse/*.u6s` | listati modificati (quest, bug); prevalgono sull'originale |
| `mod/U6.CH.png` | font del gioco con le lettere accentate |
| `build/ul6/` | il gioco ricostruito, per la ScummVM di `scummvm-it/` |
| `scummvm-it/` | ScummVM 2.9.0 con `tools/scummvm-it.patch`; `scummvm-it/dati/ultima.dat` |
| `scummvm-dipendenze/` | i pacchetti `-dev` che al sistema mancano, scaricati ed estratti da `tools/compila_scummvm.sh` (niente si installa nel sistema) |
| `sito/` | la cartella del sito della Mappa (`U6_SITO`, di serie `sito/` nel progetto), preparata da `mappa/pubblica.sh` |

## Cataloghi

| File | Cosa | Dove finisce |
|---|---|---|
| `dialoghi.po` | 200 NPC: battute, parole chiave, tabelle dei negozi | `CONVERSE.A/B` |
| `oggetti.po` | nomi degli oggetti; "un "/"una " iniziale diventa l'articolo del tile | `LOOK.LZD`, `TILEFLAG` |
| `libri.po` | libri, cartelli, lapidi (rune tra `< >`, gargoyle tra `& &`) | `BOOK.DAT` |
| `narrazione.po` | introduzione, zingara, finale: i testi delle scene, estratti da `U.EXE` ed `END.EXE` dell'originale, per passaggi interi | tabella `u6it_cut.tab` |
| `scummvm.po` | messaggi del motore ScummVM (C++ e Lua) e testi delle scene | tabelle `u6it_*.tab` |
| `scummvm_extra.po` | voci aggiunte a mano, non estraibili dai sorgenti | tabelle `u6it_*.tab` |

## Uso

    python3 tools/u6it.py extract   # rigenera src/ e aggiorna i .po senza perdere le traduzioni (*)
    python3 tools/u6it.py check     # verifica i cataloghi, non scrive nulla
    python3 tools/u6it.py build     # scrive build/ul6 (rifà la cartella dal pacchetto originale) (**)
    python3 tools/qa.py traduzione/dialoghi.po     # controllo qualità dei dialoghi
    python3 tools/estrai_scummvm.py                # aggiorna scummvm.po dai sorgenti di scummvm-it
    python3 tools/ultima_dat.py                    # rifà scummvm-it/dati/ultima.dat con i nostri Lua

Una `msgstr` vuota lascia il testo originale: con i cataloghi vuoti la build
è identica al byte all'originale.

(*) Se il testo inglese di una voce cambia (un listato di `mod/converse/` ritoccato), la vecchia traduzione non
ha più la sua voce: `extract` la mette in `traduzione/NOME.po.perse` (non tracciato), lo dice, e se la voce torna
com'era la riprende da lì. Quelle che restano in `.perse` vanno rimesse a mano sulla voce nuova.

(**) La build prima calcola tutto, poi scrive in `build/ul6.nuova` e solo alla fine prende il posto di
`build/ul6`: un errore nei cataloghi lascia la build di prima intera. A gioco aperto si rifiuta (lo stesso lucchetto
`flock` di `gioca.sh`); con `--out` non cancella una cartella che non è vuota e non è una build (manca `U6IT.TXT`).
Avvisa delle traduzioni che non entrano nel gioco (voce inglese sparita, in ogni catalogo) e dei listati di
`mod/converse/` con un nome che non è quello di nessuno script.

Installare e aggiornare:

    tools/prepara.sh [--gioco CARTELLA|INSTALLATORE.exe] [--collegamento]   # da un clone nuovo, tutto; salta il già fatto
    tools/aggiorna.sh [--pull] [--copia]   # dopo un aggiornamento: ScummVM se la patch è cambiata, build, sito
    tools/stato_scummvm.sh sorgenti        # scummvm-it/ è v2.9.0 più la patch di oggi? se no, i file diversi
    python3 tools/versione.py [--controlla|--note|--json]   # il numero di VERSIONE; la build lo scrive in U6IT.VER

`tools/compila_scummvm.sh` lascia in `scummvm-it/.git/` l'impronta della patch con cui ha compilato (`u6-impronta`) e
una copia della patch (`u6-patch-applicata`): lì git non le vede. `stato_scummvm.sh controlla` la confronta con la patch
di oggi e avvisa, `allinea` toglie la patch di prima e mette la nuova.

Giocare:

    ./avvia.sh           # il sito su http://127.0.0.1:8090/, il browser e gioca.sh insieme
    tools/crea_collegamento.sh   # il collegamento ad avvia.sh sul desktop e nel menu (icona in tools/collegamento/)
    ./gioca.sh           # la ScummVM di scummvm-it con lo stato per il sito e il cronista (mappa/LEGGIMI.md)
    ./gioca.sh --fullscreen      # gli argomenti passano a ScummVM
    scummvm-it/scummvm --extrapath=scummvm-it/dati --themepath=scummvm-it/gui/themes --path=build/ul6 ultima:ultima6

L'ultima riga è il gioco nudo, con la configurazione comune di ScummVM e un bersaglio provvisorio che non salva le
impostazioni: serve alle prove. `gioca.sh` dall'onda 3 usa una cartella sua, `U6_DATI` (di serie
`~/.local/share/ultima6-ita`):

- `scummvm.ini`, col bersaglio vero `[ultima6]`: nasce al primo avvio e poi è di chi gioca. Di serie OpenGL, `fit`,
  proporzioni 4:3 corrette e `sharp-bilinear-simple`: pixel nitidi e uguali a ogni grandezza;
- `salvataggi/`: al primo avvio vi si **copiano** i salvataggi che la ScummVM di prima trovava da sé; il file `.copiati`
  dice da dove e quanti, e finché c'è non si copia più.

`--config=`, `--savepath=` e `SCUMMVM_SAVEPATH` vincono. Se OpenGL non parte, il gioco si riavvia da solo col disegno
senza OpenGL.

## Collaudi

Tutti insieme, con un riassunto e un codice d'uscita vero (0 solo se tutto torna):

    tools/collauda.sh                # tutto, banco del cronista compreso (un paio di minuti)
    tools/collauda.sh --senza-banco  # senza il banco
    tools/collauda.sh --statici      # solo ciò che non vuole il gioco: sintassi dei .py, .json, shellcheck, .po, QA

Uno per uno (da qualunque cartella; escono con 1 se falliscono). `test_build.py` e `test_u6interp.py` vogliono i
listati di `src/converse/`: su un clone appena fatto prima `python3 tools/u6it.py extract` (che `collauda.sh` lancia
da sé se mancano).

    python3 tools/roundtrip.py      # 200 script: byte -> token -> byte e byte -> listato -> byte
    python3 tools/reloc_test.py     # testi allungati e accorciati: salti e tabelle restano coerenti
    python3 tools/test_build.py     # traduzioni e mod finti su tutti i tipi di file
    python3 tools/test_u6interp.py  # l'interprete dei listati: regole del motore, dialoghi della F5.7 e della F6
    python3 mappa/strumenti/banco_cronista.py   # il cronista su siti usa e getta (vuole anche scummvm-it/)
    python3 tools/test_partita.py               # esportare e importare la partita, archivi guasti compresi
    python3 tools/test_trasferimento.py         # «Trasferisci un eroe»: le regole del motore su salvataggi finti (--scrivi DIR li scrive)
    python3 mappa/strumenti/fasi/tutti.py       # le righe dei listati citate dai dati del sito sono quelle di oggi?
    python3 mappa/strumenti/fasi/prova_fasi.py  # i generatori che le scrivono
    python3 mappa/strumenti/genera_strade.py --controlla   # la griglia delle strade, le porte e la guida tornano coi file del gioco?
    python3 mappa/strumenti/genera_coperture.py --controlla   # il pavimento sotto gli oggetti raccolti torna con le tessere?
    node mappa/strumenti/prova_strade.mjs       # «Come ci arrivo»: sedici mete ripercorse passo per passo (senza Node si salta)
    python3 mappa/strumenti/prova_guida.py      # la guida del pellegrino, gli oggetti raccolti e «Quando vi perdete» su un sito finto
    python3 mappa/strumenti/prova_rete.py       # il leggio sulla rete di casa, attaccato da dispositivi finti (loopback)
    tools/controlla_patch.sh [--clona]          # la patch si applica a v2.9.0? con --clona da GitHub, come la CI

La CI (`.github/workflows/collaudi.yml`) lancia `collauda.sh --statici`, `controlla_patch.sh --clona` e
`prima_di_pubblicare.sh`.

Il ramo pubblico si spinge con `tools/pubblica_ramo.sh` (`--prova` si ferma ai controlli; CONTRIBUTING.md, «Pubblicare»),
e `tools/installa_hook.sh` mette lo stesso controllo davanti a ogni `git push`. Il controllo è
`tools/prima_di_pubblicare.sh` (di serie guarda il ramo `pubblico`). Fallisce se nei file o nei messaggi dei commit ci sono nomi e percorsi della macchina o del server di
casa, indirizzi email che non sono «noreply», commit firmati con un indirizzo vero, o file che restano locali
(gioco, build, sito, appunti di lavoro). Altre parole da fermare, una per riga, in
`tools/prima_di_pubblicare.locale` (non tracciato).

## Regole per chi traduce

- **Dialoghi**: lunghezza libera. `$P` nome del giocatore, `$G` titolo
  (milord/milady), `$N` nome dell'NPC, `$1`..`$9` e `#1`..`#9` variabili,
  `@parola` evidenzia una parola chiave, `*` attende un tasto, `\n` a capo.
- **Parole chiave** (`|parole`): separate da virgole. Il gioco taglia quello che scrive il giocatore alla
  lunghezza di ogni chiave, di solito 4 lettere, e confronta senza badare alle maiuscole
  (`ConverseInterpret::check_keywords`): vince la prima chiave che torna, nell'ordine del listato. Devono
  restare distinte e corrispondere alle `@parole` evidenziate nel testo; una chiave piu' lunga separa due
  parole con le stesse 4 lettere («compo» prima di «comp» per Kenneth: composizione e Compassione).
  Un avviso di `tools/qa.py` esaminato e accettato va in `traduzione/qa_accettati.tsv`, non
  come commento nel `.po`: una riga in piu' sposterebbe le righe citate da indizi e fonti.
- **Tasti** (`|tasti`): i tasti accettati come risposta (`yn` diventa `sn`).
- **Domande con un numero** (un `TEXT` seguito da `INPUT`): la risposta si scrive sulla
  riga della domanda, e la pergamena ha 17 colonne. A riga piena il motore manda a capo
  mentre si scrive (`engines/ultima/nuvie/gui/widgets/msg_scroll.cpp`,
  `input_buf_add_char()`; lo stesso nell'originale), e la somma si spezza: «Quanto le date? »,
  16 caratteri, dava «3» e sotto «0». Si lascia posto o si va a capo prima («Quanto oro le
  date? », F6.4). `mappa/studio/_lavoro/f6/prove/f64/fix-dialoghi/verifica_prompt.py`
  rifà l'a capo su tutte le domande e dice quante cifre ci stanno. Il nome del giocatore
  (`$Y`) non va in fondo alla domanda: la sua lunghezza cambia, e con un nome corto a inizio
  riga può restare una colonna sola. Dalla F6.5 Anya e Nomaan lo dicono prima («Chiedo 4
  monete d'oro per razione, $Y. Quante ne volete?», «$Y, quante dozzine ne volete?»): con
  qualunque nome restano almeno 5 colonne
  (`mappa/studio/_lavoro/f6/prove/f65/dialoghi-a/verifica_nomi.py`).
- **Oggetti**: `\x` compare solo al plurale, `/x` solo al singolare
  (`frecci/a\e`).
- **Libri**: il testo tra `<` e `>` è scritto in rune o in gargoyle.
- **Narrazione** (`narrazione.po`: i testi delle scene, con i `msgid` estratti da
  `U.EXE` ed `END.EXE` dell'originale). Ogni codice `%` deve essere quello
  dell'originale, nello stesso ordine, anche `%P` e `%F`: è l'unico vincolo. La
  build scrive le traduzioni nella tabella `u6it_cut.tab`; i casi sono in
  `test_build.py`.
- Caratteri non ASCII: servono una riga in `charset.tsv` e il glifo nel font.
  Oggi: à è é ì ò ù (niente È maiuscola, vedi `traduzione/glossario.md`).

## Glifi delle lettere accentate

| Lettera | Byte | Glifo sacrificato | Perché è libero |
|---|---|---|---|
| à | `[` 0x5b | `[` | nei libri serve solo dentro `< >` (rune, metà alta del font) |
| è | `]` 0x5d | `]` | idem |
| é | `\|` 0x7c | nessuno: è la é disegnata da Origin | mai usato nei testi originali |
| ì | `{` 0x7b | ° | mai usato nei testi |
| ò | `_` 0x5f | `_` | nei libri solo dentro `< >` |
| ù | `=` 0x3d | `=` | solo nel menu di debug di Iolo e nelle coordinate del sestante (da riformulare) |

## ScummVM

ScummVM riconosce il gioco dall'MD5 di `CONVERSE.A`, quindi quella di sistema
non avvia la build tradotta. `scummvm-it/` è ScummVM 2.9.0 con
`tools/scummvm-it.patch`, che:

- riconosce la variante italiana dal file `U6IT.TXT` che la build aggiunge;
- stampa `|` (0x7c, la é) e `{` (0x7b, la ì) nei dialoghi, solo con le tabelle della traduzione
  (onda 1: prima valeva per tutti i giochi di Nuvie, e nell'Ultima VI FM-Towns `{` è un comando);
- sostituisce i testi del motore con le tabelle `u6it_msg.tab` (finestra dei
  messaggi) e `u6it_cut.tab` (scene) scritte dalla build nella cartella del
  gioco (`engines/ultima/nuvie/misc/translation.cpp`): corrispondenza esatta,
  oppure per prefisso se la chiave finisce con spazio o trattino;
- usa gli articoli "un "/"una " dei tile;
- offre agli script Lua `translate(testo, scena)`, usata dal finale (anni,
  mesi, giorni) e dall'introduzione; il menu accetta il tasto R.
- traduce tutta l'interfaccia: i messaggi Lua composti sono frasi intere con
  segnaposto (``string.format(translate("`%s grazed.\n"), nome)``, forme neutre
  per genere), le etichette delle viste (scheda, inventario, libro degli
  incantesimi con i nomi abbreviati del contesto `spellbook`, vento) passano da
  `translate()`, menu e finestre dalla terza tabella `u6it_gui.tab` in ISO-8859-1
  (il font dei menu ha già le accentate; il pulsante si allarga se la scritta non
  entra), il font delle conversazioni ha le accentate (`U6_accents.bmp` in
  `ultima.dat`) e S vale come sì; le voci stanno in `scummvm_extra.po` con
  `msgctxt` `motore`, `gui` o `motore/contesto` (`translate_ctxt()`), e le
  finestre di ScummVM (salvataggio, aiuto dei tasti) sono in italiano con
  `--themepath=scummvm-it/gui/themes` e `fonts.dat` in `dati/`.
- per il sito della Mappa (`mappa/`) scrive, se le variabili d'ambiente lo
  chiedono e ciascuno con la sua voce nelle Opzioni di gioco, lo stato dal vivo
  (`misc/live_state.cpp`, `U6_LIVE_STATE`) e il registro degli eventi per le
  Statistiche (`misc/telemetry.cpp`, `U6_TELEMETRIA`, funzione Lua
  `telemetria()`; formato e campi in `mappa/studio/TELEMETRIA.md`). Senza
  variabili non scrive nulla.
- ha nel menu di gioco (Esc) la voce **Comodità** (`menus/comforts_dialog.cpp`,
  `misc/comforts.cpp`): una riga sì/no per ogni comodità aggiunta al gioco (dispensa
  sicura, portachiavi di compagnia, quali reagenti mancano, reagenti dai compagni,
  parole accentate cliccabili, data e lune dagli orologi, portali in combattimento,
  diario nel gioco, carta di Britannia, canto del bardo, barra del karma, segno sull'eroe in
  combattimento, schermo largo 16:9, lettura su un libro aperto, nomi dei comandi, segni di cattiva
  salute, salvataggi comodi), tutte accese di serie tranne lo schermo largo, in tre pagine con la
  spiegazione di ognuna, e la **modalità purista** che le spegne tutte tranne la dispensa sicura e le parole accentate (correggono
  difetti di Nuvie e della traduzione, non aggiungono comodità). Chi gioca già nella purista
  trova spente anche le comodità nuove, senza riscrivere il file `preferenze` (F6.7, D51 a:
  `misc/comforts.cpp`, `purist_for_new_comforts`). Il motore le legge con `comfort_enabled()`, il Lua con
  `comodita("chiave")`. Le scelte, e «Posizione sulla mappa web», si salvano
  anche nel file `preferenze` della cartella `U6_PREFERENZE` (o di
  `U6_TELEMETRIA`), perché un bersaglio provvisorio (`ultima:ultima6`, quello di
  `gioca.sh` fino all'onda 2) non salva le impostazioni; `vivo.json` le riporta nel campo `comodita`.
  Chiavi, uso e prove in `mappa/studio/COMODITA.md`.
- apre col tasto **J** il diario nel gioco (comodità `diario_gioco`, `misc/journal.cpp`):
  legge `diario_gioco.txt`, scritto dal cronista nella cartella `privato/` del sito
  (`U6_DIARIO`, altrimenti accanto a `U6_LIVE_STATE` o sopra `U6_TELEMETRIA`), e lo
  mostra nella pergamena dei messaggi pagina per pagina come i libri; Esc a fine
  pagina salta alle missioni aperte e poi chiude. Formato in
  `mappa/studio/TELEMETRIA.md` §9.
- fa suonare gli strumenti (flauto di Pan, clavicembalo, arpa, liuto, xilofono; tasti
  0-9), muti in Nuvie: `sound/decoder/pc_speaker_stream.cpp` riproduce le routine
  dell'altoparlante di GAME.EXE con la tabella delle note dell'originale, al
  riferimento di una macchina 286 (vedi `traduzione/bug_originali.md`, «Bug del motore»).
- carica dallo slot 1 il salvataggio del pacchetto originale (cartella `SAVEGAME`), il «Salvataggio
  Originale» di Nuvie, che in ScummVM 2.9.0 era guasto (F6.0b: `save/save_game.cpp`, `save_game.h`,
  `obj_list.h`, `nuvie.cpp`): il percorso `SAVEGAME` più il nome del file, i file controllati prima di
  toccare il mondo, un errore vero che nomina il file, la lingua gargoyle copiata da dove la tiene
  l'originale (`mappa/studio/PROGETTO_F6.md` §3.10). Il nome dello slot è la voce `gui` «Original Save» di
  `scummvm_extra.po`, nella tabella `u6it_gui.tab` (nel launcher la tabella si legge dalla cartella del
  gioco, `misc/translation.cpp`, `translate_in_folder`). Dalla F6.8 (D48 a) lo slot è **protetto**, solo in
  Ultima VI: nelle finestre dei salvataggi non ha Salva né Elimina (`metaengine.cpp`,
  `MetaEngine::listSaves` e `originalSaveDescription`; dalla F6.9 anche un vecchio salvataggio
  di ScummVM nello slot 1, che le finestre rileggono dal file: `engines/ultima/metaengine.cpp`,
  `UltimaMetaEngine::querySaveMetaInfos`, che lo segna protetto e lascia Elimina, per riavere il
  Salvataggio Originale), e `NuvieEngine::saveGameState` (`nuvie.cpp`) rifiuta ogni altra strada con
  «Autorizzazione di scrittura negata (Salvataggio Originale)», che un salvataggio rapido scrive nella
  pergamena. ScummVM non scrive mai il `SAVEGAME`. Prove in
  `mappa/studio/_lavoro/f6/prove/f68/motore-b/LEGGIMI.txt`, `f68/fix-motore/LEGGIMI.txt` e
  `f69/motore/LEGGIMI.txt`.
- fa dire in italiano anche i messaggi d'errore di «Carica» e «Salva» del nucleo di
  ScummVM (F6.1): `engines/engine.cpp`, l'unico file della patch fuori da
  `engines/ultima` e `devtools/create_ultima`, usa `getTranslatedDesc()` al posto di
  `getDesc()` nel menu di ScummVM (Ctrl+F5) e in quello di Nuvie. Le traduzioni sono
  quelle di ScummVM, quindi nessuna voce nuova; con l'interfaccia in inglese il
  messaggio non cambia.
- nei dialoghi guarda la **qualità** degli oggetti come l'originale (F6.5, decisione D52 a di
  `mappa/studio/PROGETTO_F6.md`): `DELETE`, `GIVE` (per chi dà) e `OBJINPARTY` la
  confrontano quando il listato ne passa una diversa da 0, come già `HASOBJ`; mai per gli
  oggetti che si impilano, il cui byte di qualità è la parte alta della quantità; solo in
  Ultima VI. Una regola sola, `ConverseInterpret::match_quality`
  (`core/converse_interpret.cpp:1653-1670`, usata a `:713`, `:726` e `:1090-1096`;
  `actors/actor.cpp:844-851`). Così Pridgarm riprende la chiave della cella e non un'altra
  chiave di porta, Quenton vuole proprio *Seance*, Lord British, Dr Cat e il fuoco fatuo il
  libro giusto, e un maestro d'ascia cede l'atto della scialuppa che vende, non quello di una
  sua nave. Nuvie prendeva il primo oggetto con quel numero. Resta di Nuvie che `GIVE` crea
  l'oggetto per chi riceve anche se chi lo dà non l'ha. Prove in
  `mappa/studio/_lavoro/f6/prove/f65/motore/LEGGIMI.txt`.
- segue nelle **agende** il giorno della settimana, come l'originale (F6.7, D40 a):
  `Actor::getScheduleDayPos` (`actors/actor.cpp`) dà la voce che la regola dell'originale lascia in
  vigore (a ogni ora le voci con giorno 0 o col giorno di oggi; senza, si resta dove si è),
  anche dopo un riposo e al caricamento; gli zingari viaggiano, Mandrake e Thindle cambiano
  posto secondo il giorno. E chi va al lavoro in un posto vicino alla compagnia ci arriva,
  come nell'originale: compare poco fuori dalla vista e cammina (`u6/actor.lua`, `actor_update_all`
  e `actor_walk_in`, memoria svuotata da `load_game` in `u6/init.lua`;
  `Actor::walk_in_to_schedule` e `WalkInPathFinder` in `actors/actor.cpp`, chiamata dal Lua
  con `Actor.walk_in_to_schedule`, `script/script_actor.cpp`). Prove in
  `mappa/studio/_lavoro/f6/prove/f67/m1/LEGGIMI.txt` e `f67/fix-motore/LEGGIMI.txt`;
- smette di suonare uno strumento con ogni tasto che non è una cifra, come l'originale, e il tasto
  non passa al gioco (F6.7, D46 a: `usecode/u6_usecode.cpp`, `play_instrument`); un
  modificatore premuto da solo non conta, né lì né come tasto sbagliato (`keybinding/keys.cpp`,
  `is_modifier_key`);
- con le finestre di testo («Testi in finestra», o lo stile nuovo) dà alla finestra di libri,
  cartelli e diario tutti i tasti finché è aperta: frecce e pagine la scorrono, Invio va alla
  pagina dopo, la compagnia resta ferma, un tasto tenuto premuto non la richiude (F6.7, D47 a:
  `views/view_manager.cpp`, `scroll_widget_gump.cpp`, `scroll_view_gump.cpp`,
  `sign_view_gump.cpp`); e l'aiuto dei tasti (H) dice tutti i tasti di ogni comando coi nomi in
  italiano, «Giu'» con l'apostrofo perché il suo carattere non ha la ù (`keybinding/keys.cpp`,
  `buildKeyHelp`; i nomi dei tasti in `u6it_gui.tab`, contesto `gui/tasto`);
- calma il vento quando si carica un salvataggio con la compagnia nei sotterranei, come l'originale
  (F6.7: `core/weather.cpp`, `Weather::load`);
- apre col tasto **W** la carta di Britannia di Origin, `WORLDMAP.BMP`, che l'originale non mostra mai,
  e con la sfera di cristallo fa scegliere il punto sulla carta (comodità `mappa_mondo`, F6.7,
  D42 a: `gui/widgets/world_map.cpp`, `keybinding/key_actions.cpp`, `usecode/u6_usecode.cpp`,
  `use_crystal_ball` e `crystal_ball_look`). Uso e prove in `mappa/studio/COMODITA.md`, «Carta di
  Britannia»;
- fa cantare al bardo della compagnia, al bivacco, la strofa che il cronista compone sulle
  ultime imprese (comodità `canto_bardo`, F6.7, D29 a e D30 a: `misc/bard_song.cpp`, letta da
  `canto_bivacco.txt` accanto al diario; `core/timed_event.cpp`, `TimedRest`); `vivo.json` dice
  la strofa cantata e il bardo (`canto`, `cantore`). Formato in `mappa/studio/TELEMETRIA.md`
  §10, uso e prove in `mappa/studio/COMODITA.md`, «Canto del bardo».
- nei dialoghi, `NEW` di 0 pezzi di un oggetto che si impila non crea nulla, come l'originale (F6.8,
  solo Ultima VI: `core/converse_interpret.cpp`, `stacks` e `op_create_new`; senza l'evento
  «nuovo» nel registro). Nuvie ne creava uno, perché `Actor::inventory_new_object` dà a una pila
  almeno 1: nella colletta di Fentrissa che non basta, un compagno senza monete se ne ritrovava una
  (`traduzione/bug_originali.md`, «Le botteghe (F6.6)»). Per un oggetto che non si impila resta
  com'era;
- nello **stile nuovo** traduce la pergamena dei messaggi come nello stile originale (F6.8:
  `gui/widgets/msg_scroll_new_ui.cpp`, `MsgScrollNewUI::display_string`, traduce la stringa intera
  prima di spostarne gli a capo, e `MsgScroll::display_translated_string`, `gui/widgets/msg_scroll.cpp`
  e `.h`, la mostra senza tradurla di nuovo). Prima vi restavano in inglese «Look-what?», «Use-»,
  «Done», «Break off combat!». Nessuna voce nuova nel `.po`.
- **onda 1 dell'audit del 15/12/2026** (`audit-2026-12-15/onda1/motore.md`, fuori dal progetto):
  - i **nomi stampati da soli** non passano dalla tabella: `MsgScroll::display_name()`
    (`gui/widgets/msg_scroll.h`, con `TranslationPause`) per i nomi degli attori e della compagnia
    (`core/events.cpp`, `actors/actor.cpp`, `usecode/u6_usecode.cpp`), il nome con l'a capo in
    `select_actor_or_obj_with_projectile` (`u6/magic.lua`) e un ottavo argomento `true` di
    `image_print` per il nome dell'Avatar nell'introduzione (`u6/intro.lua`; un motore di serie lo
    ignora). Prima il carpentiere «Peer» diventava «Sguardo lontano», un Avatar «Bard» «Bardo»;
  - **vento**: `Weather::save_wind` aveva Est e Sud scambiati (difetto di Nuvie); ora il salvataggio
    rilegge il vento salvato (`traduzione/bug_originali.md`);
  - **file scritti interi**: `vivo.json`, i segmenti, le conversazioni, l'interruttore e le preferenze
    passano da `write_whole_file()` (`misc/telemetry.cpp`): `NOME.tmp` con un flusso semplice, poi
    `rename()` solo se ogni byte è arrivato. Il flusso atomico di ScummVM rinominava anche dopo un
    errore, e con il disco pieno pubblicava un file troncato. `vivo.json` non si riscrive se è uguale
    all'ultimo, salvo un battito ogni 5 secondi (`LIVE_STATE_BEAT`);
  - le **tabelle della traduzione** si rileggono a ogni avvio del motore e si liberano alla fine
    (`translation_reset()`, `nuvie.cpp`): un gioco di Nuvie avviato dal launcher dopo Ultima VI
    italiano non le vede più, e l'Ultima VI italiano avviato dopo un gioco senza tabelle non resta
    in inglese;
  - la configurazione si cancella per ultima (`~NuvieEngine`): uscendo dal menu iniziale il registro
    la leggeva già distrutta; le stringhe e gli array statici del registro, di `vivo.json` e delle
    preferenze si liberano alla fine del motore (`telemetry_shutdown`, `live_state_release`,
    `preferences_forget_config`): lasciati alla fine del processo, si distruggevano dopo `g_system` (con
    `MALLOC_PERTURB_` un segfault a ogni uscita con `U6_TELEMETRIA`); Ctrl+Q nell'introduzione e nel menu
    iniziale chiudeva ScummVM con un segfault (`Events::quitDialog` con `map_window` nullo, difetto di
    Nuvie): ora chiede l'uscita a ScummVM; la pila Lua non cresce più (`script.cpp`, `pop_boolean`/`pop_integer`
    e i `lua_pop` di `player_before_move_action`, `moonstone_get_loc`, `magic_get_spell_list`);
  - l'undicesima comodità `barra_karma` e il libro di magia che conta i reagenti dei compagni
    (`mappa/studio/COMODITA.md`); `ultima.dat` gira anche su un motore di serie (`translate` di
    ripiego in `common/common.lua`, `Actor.walk_in_to_schedule` controllata in `u6/actor.lua`).
- **Onda 3** (dicembre 2026; `mappa/studio/COMODITA.md`, «Onda 3 del motore»; difetti in `traduzione/bug_originali.md`):
  «Riprendi il viaggio» propone il salvataggio da cui si viene (`nuvie.cpp`, `findLatestSave`, `chooseJourney`; lo slot sta
  nella chiave `u6it_journey_slot`); lo **schermo largo** 480×270 (`gui/widgets/background.cpp`, `command_bar.cpp`,
  `core/egg_manager.cpp`); il libro di magia anche dalla tastiera; le parole scritte a dialogo finito non sono comandi;
  Alt+S (la schermata) anche dove Nuvie spegne la mappa dei tasti: dialoghi, menu, diario, scene (`core/events.cpp`,
  `Events::pollEvent`).
- **Onda 4** (dicembre 2026; `mappa/studio/COMODITA.md`, «Onda 4 del motore»): i nomi delle città sulla carta W e la pianta
  del luogo (`gui/widgets/world_map.cpp`, `town_map.cpp`, `misc/places.cpp`, `fonts/tiny_font.cpp`); il foglio largo per libri
  e diario (`gui/widgets/book_panel.cpp`, `paper.cpp`); l'ultima conversazione e le parole (`misc/talk_notes.cpp`,
  `taccuino_parole.txt`) e «L'ultima volta…» (`misc/journal.cpp`, `ultima_volta.txt`); gli eventi `raccolta` e `posa`
  (`misc/obj_log.cpp`; `TELEMETRIA.md` §3); nomi dei comandi, segni della salute, nome proposto e tasti rapidi dei
  salvataggi (`Engine::proposeSaveName`), gamepad (`metaengine.cpp`, `U6MoreInputs`); la finestra dopo lo schermo intero
  (`backends/graphics/openglsdl/openglsdl-graphics.cpp`) e «Pixel non quadrati» (`screen/screen.cpp`).

- **«Trasferisci un eroe»** (24 dicembre 2026), la voce del menu che Nuvie lasciava vuota: le regole dell'originale (`U.EXE`,
  segmento 1263, letto con Ghidra) in `save/hero_transfer_rules.h`, che non dipende dal resto di ScummVM e si prova da solo
  (`tools/test_trasferimento.py`); la ricerca dei salvataggi di Ultima IV e la finestra che sceglie il file in
  `save/hero_transfer.cpp`; le schermate in `u6/intro.lua` (`transfer_character`), con le funzioni Lua `transfer_find(quanti)`
  e `transfer_choose()`; esperienza, livello e punti vita nella partita nuova in `save/save_game.cpp`
  (`update_objlist_for_new_game_u6`, chiavi `config/newgamedata/exp`, `level`, `hp`; `level` 0 è un eroe creato da zero).

La patch tocca 145 file (142 all'onda 4, 116 all'onda 3, 107 all'onda 2 e 103 fino all'onda 1 del dicembre 2026; dalla F6.9 anche
`engines/ultima/metaengine.cpp`); i file nuovi entrano in `git diff` con `git add -N`. Tutti i
cambi del motore che valgono solo per Ultima VI controllano il gioco: dalla F6.8 anche quelli della
finestra di testo, dell'aiuto dei tasti e dei modificatori da soli della F6.7 (D47:
`views/view_manager.cpp`, `scroll_widget_gump.cpp`, `scroll_view_gump.cpp`, `sign_view_gump.cpp`,
`keybinding/keys.cpp`, `buildKeyHelp` e `KeyBinder::HandleEvent`), che prima valevano anche per
Martian Dreams e Savage Empire; in quei due giochi ora va il codice di Nuvie v2.9.0, riga per riga
(letto dal codice: i loro file non sono su questa macchina; `mappa/studio/_lavoro/f6/prove/f68/motore-a/LEGGIMI.txt`).
Fino all'onda 1 le tabelle della traduzione restavano in memoria per tutta la sessione di ScummVM;
ora `translation_reset()` le rilegge a ogni avvio del motore (sopra).

Gli script Lua modificati e il font delle conversazioni viaggiano in
`scummvm-it/dati/ultima.dat` (`tools/ultima_dat.py`, che parte di serie da
`scummvm-it/dists/engine-data/ultima.dat`), da indicare con `--extrapath`.

    git clone --depth 1 --branch v2.9.0 https://github.com/scummvm/scummvm.git scummvm-it
    (cd scummvm-it && git apply ../tools/scummvm-it.patch)
    tools/compila_scummvm.sh
    python3 tools/ultima_dat.py

`tools/compila_scummvm.sh` compila senza permessi di amministratore: scarica con `apt-get download` i
pacchetti `-dev` che mancano e li estrae in `scummvm-dipendenze/`, poi `./configure` e `make`;
`--configura` rifà anche `./configure`. Si ferma con il rimedio se mancano `g++`, `make` o `apt-get`, se in
`scummvm-it/` non c'è la patch (si compilerebbe la ScummVM di serie, che non riconosce la build italiana), se una
libreria di sistema a cui puntano i collegamenti `.so` non c'è o è di un'altra versione, o se il progetto sta in una
cartella con spazi nel nome. Uno scaricamento interrotto si riprende al lancio dopo (`scummvm-dipendenze/.scaricati`).

Rifare la patch dopo una modifica al motore (i file nuovi vanno prima segnati con `git add -N`):

    git -C scummvm-it add -N engines/ultima/nuvie/FILE_NUOVO.cpp
    git -C scummvm-it diff > tools/scummvm-it.patch

`tools/collauda.sh` avvisa quando la patch non è più il diff di `scummvm-it/`.

## Grafica

- `MAINMENU.SHP`: il menu principale è ricomposto con le lettere gotiche
  ritagliate dalle scritte originali (`tools/glifi_menu.py`; *p* è una *d*
  ruotata, *v* e *R* sono disegnate a mano). Il tasto di "Riprendi il viaggio"
  è R: una riga nel Lua di ScummVM.
- `VELLUM1.SHP`: pulsanti della creazione del personaggio (`tools/pulsanti.py`),
  con le stesse iniziali dei tasti originali. "Trasferisci" ha un pulsante più
  largo dell'originale (84 pixel invece di 66): la scena lo allinea a destra con
  gli altri, qualunque larghezza abbia (`u6/intro.lua`, `transfer_portrait`).
- `U6.SET`: il font proporzionale di introduzione e finale riceve le lettere
  accentate nelle posizioni 0x80-0x85 (i glifi ASCII restano intatti).
- `tools/u6shp.py` legge e scrive le immagini `.SHP`.

## L'interprete dei listati (`u6interp.py`)

Esegue un listato `.u6s` (quello di `mod/converse/` se c'è, `--originale` per
`src/`) con le regole dell'interprete di Nuvie (`core/converse_interpret.cpp`)
in un mondo finto, e dice che cosa fa il dialogo senza accendere il gioco: oro e
oggetti tolti e dati e a chi, bit accesi e spenti, karma (e se arriva una volta
sola), cure, letto, cavallo, chi entra nella compagnia, gli avvisi, le righe che
nessuna risposta raggiunge. Da usare su ogni listato modificato prima di
provarlo nel gioco.

    python3 tools/u6interp.py B054_Shubin            # il rapporto, in tutti i mondi di prova
    python3 tools/u6interp.py Shubin --mondo base --oggetti 2:417 --risposte drag,y,drag,y
    python3 tools/u6interp.py A025_Cullen --mondo solo --oro 65 --risposte buy,1,25,n
    python3 tools/u6interp.py A041_Penumbra --karma 10 --bit 41:3 --risposte aura,y
    python3 tools/u6interp.py A015_Anya --originale --oro 1:500,2:0 --borsa 2:88x30 --risposte ale,2,y
    python3 tools/u6interp.py B079_Mole --mondo base --oggetti 1:104 --risposte shov,y,bye --salva-mondo m.json
    python3 tools/u6interp.py B047_Glen --mondo m.json --risposte bye
    python3 tools/u6interp.py A061_Pridgarm --originale --oggetti 2:64.13,2:64.11 --bit 61:2 --risposte y
    python3 tools/u6interp.py Tiberius --mondo colletta_corpo --risposte y

- Il listato si indica col nome, con un pezzo del nome o col numero del PNG.
- **Mondi** (`--mondo`, anche più d'uno con le virgole): `base` (Avatar e
  Dupre, 5000 monete), `ricco` (e ogni oggetto addosso), `compagno` (gli
  oggetti li porta solo Dupre), `solo`, `colletta`, `povero`, `karma_basso`,
  `bit_propri`, `bit_altri`, `poco_peso`, `corpo_oro` (l'Avatar con 400
  monete e in testa il corpo di Shamino con le sue 65),
  `colletta_corpo` (Avatar 60, Dupre 150 col corpo di Shamino e 65 monete
  dentro, Iolo 450), oppure il `.json` scritto da
  `--salva-mondo` (la conversazione dopo: Mole e poi Glen; sul file valgono le
  opzioni date: `--oro`, `--oggetti`, `--borsa` e `--nel-corpo` si aggiungono a
  quelli del file, le altre li sostituiscono). Senza `--mondo` il
  rapporto li prova tutti, per ogni lavoro confrontato con la variabile 32, con
  in più un mondo per ogni bit (proprio o di un altro PNG) letto dal dialogo,
  il karma ai due lati di ogni soglia secondo il confronto (`karma > 40` con 40
  e 41, `karma >= 40` con 39 e 40, `==` con 39, 40 e 41), i mondi «ricchi»
  senza il corpo e i due mondi `corpo_oro` e `colletta_corpo` se il
  dialogo guarda chi porta un cadavere e, se il dialogo li guarda, l'Avatar
  donna, che sa il gargoyle, senza missione, il PNG nella compagnia. Un
  listato della mod si visita in pochi secondi, la bottega più grande (Dr Cat)
  in tre-quattro minuti (in meno di due con `--passate 1`, senza i mondi
  «dopo»); `--domande 2` fa prima. Le opzioni cambiano i mondi
  scelti: `--oro 1:65,2:0`, `--oggetti 2:417` (attore:oggetto[.qualità][xN],
  nell'ordine dell'inventario), `--borsa 2:88x30`, `--nel-corpo 2:88x65` (dentro
  il corpo che porta Dupre; `--oggetti 2:339.3` è il corpo di Shamino),
  `--bit 41:3`, `--karma`, `--compagnia 1,2,3`, `--lavoro`,
  `--ora` e `--giorno` (il lavoro dall'agenda), `--portata` (CANCARRY),
  `--vicini`, `--feriti`, `--avvelenati`. Gli scambi cambiano davvero inventari
  e portata, con i pesi di `ul6/TILEFLAG`; il PNG porta quello che ha nel
  salvataggio del pacchetto (`ul6/SAVEGAME`, letto e mai scritto: ogni pezzo con la sua
  qualità e la sua quantità, nell'ordine dell'inventario, il contenuto delle borse come
  borsa, senza l'oro). Se il salvataggio non si legge vale `personaggi.json`, che la
  qualità non la dà: allora il pezzo risponde a qualunque qualità, con un avviso. Con
  `--salva-mondo` ciò che resta al PNG passa alla conversazione dopo con lo stesso PNG:
  Peer vende la scialuppa 149/130, poi la 149/131, poi dice di averle vendute tutte
  (correzione della F6.5, `mappa/studio/_lavoro/f6/prove/f65/fix-motore/LEGGIMI.txt`).
- **Mondi «dopo»** (`dopo1`, `dopo2`...): finita la prima visita, ogni insieme
  di bit diverso che un percorso lascia (contano solo i bit che il dialogo legge)
  diventa un mondo nuovo, lo stesso mondo con quei bit: la conversazione
  successiva. Se sono bit del solo PNG, anche uniti a ciascun bit di un altro
  personaggio letto dal dialogo. Così si raggiungono i premi delle missioni a più
  passi: Quenton dà +10 di karma solo con i suoi bit 6 e 7, lasciati da una
  conversazione, e il bit 5 di Michael. Il rapporto dice per ogni mondo «dopo» da
  quali bit e da quali risposte viene; `--passate` (3: la prima visita e due
  giri «dopo»; 1 per non farli) e al più 24 mondi «dopo» per rapporto (il
  rapporto dice quanti ne ha lasciati). Nella sezione «Karma una volta sola?»
  ci sono anche gli `ADDKARMA` che nessun mondo raggiunge: non sono verificati.
- **L'ordine dell'inventario** decide quale pila o quale copia prende `DELETE`:
  prima il contenuto del corpo,
  se il corpo sta nell'inventario principale (raccolto per ultimo, quindi in
  testa), poi l'inventario principale nell'ordine di `--oggetti`, poi le borse.
  Così l'oro dentro il corpo si paga per primo, e il rapporto lo dice con un
  avviso («paga il morto», D53). Nel gioco una pila sciolta può stare anche dopo
  la borsa: qui no.
- `RESURRECT` toglie il corpo (o il topo di Sherry) a chi lo porta, anche da una
  borsa (`core/converse_interpret.cpp:758-784`): «un altro compagno caduto?» di Tara
  non ritrova lo stesso corpo. Il
  corpo ha per qualità il numero del morto (`--oggetti 2:339.3`, Shamino): il
  morto rientra in fondo alla compagnia e riprende ciò che c'era nel corpo, oro
  compreso (`actors/actor.cpp:1633-1657`). Con la compagnia piena
  resta fuori, con un avviso (nell'originale nono membro e crash). Con la qualità 0 il
  morto non si sa: il contenuto esce e la compagnia non cambia.
- **`--risposte`**: una conversazione sola, stampata coi numeri di riga del
  listato, gli scambi, i bit e i totali alla fine; i RAND seguono `--caso` (min,
  max o un seme). Senza, la visita prova tutte le risposte entro `--profondita`
  risposte e `--domande` parole chiave per percorso: le righe «mai eseguite» sono
  da leggere, non per forza difetti.
- **Le regole** sono quelle di Nuvie con le correzioni della nostra ScummVM. **La qualità**:
  `DELETE`, `OBJINPARTY` e `GIVE` la confrontano quando non è 0, come l'originale; la nostra
  ScummVM lo fa dalla F6.5 (D52 a, `ConverseInterpret::match_quality`, sezione «ScummVM» qui
  sopra). Fino alla F6.4 ScummVM prendeva il primo oggetto di quel numero, di qualunque
  qualità: un binario di prima della F6.5 non va come l'interprete. `HASOBJ`
  la guardava già (`core/converse_interpret.cpp:1005-1010`). Gli oggetti che si impilano
  non la confrontano mai (per l'oro è il byte alto della quantità). `DELETE` toglie e
  `OBJCOUNT` conta anche dalle borse, anche annidate, sia l'oro sia gli oggetti che non si
  impilano; `OBJCOUNT` conta anche l'oro dentro il corpo; `HASOBJ` e `OBJINPARTY` trovano
  un oggetto in una borsa.
- **Avvisi**: `GIVE` di un oggetto che chi lo dà non ha o ha solo con un'altra qualità
  (ScummVM lo crea lo stesso), l'attore 32769 di `OBJINPARTY` che Nuvie tronca a 1
  (l'Avatar), la variabile di `INPUT` riscritta dalla risposta dopo, `CANCARRY`
  su `d3:235`, una qualità chiesta a un pezzo della scorta del PNG la cui qualità
  non si sa, un `DELETE` che prende l'oro dentro un corpo (D53), `RESURRECT` senza un corpo
  o con la compagnia piena. Un oggetto dato da `NEW` o `GIVE` in ScummVM va in testa
  all'inventario di chi lo riceve, mentre l'interprete lo mette in fondo: da allineare.
  Altri avvisi: un `DELETE` che toglie meno di
  quanto chiede (sui listati originali ritrova da sé l'uovo di Shubin e la
  colletta di Peer e Trebor), un `IF` dentro un `IF` (Beh Lem), un ciclo senza
  domande, una tabella `DATA` eseguita; e per ogni karma si rifà la visita coi
  bit del percorso accesi, per dire se arriva una volta sola.
- `--json` per gli strumenti che lo lanciano da fuori: sempre
  un documento JSON solo (con `--risposte` e più mondi, una lista; l'avviso di
  `--salva-mondo` va su stderr). `--verifica` (o `cd tools; python3
  test_u6interp.py`) per l'auto-verifica: 84 prove, fra cui i listati veri
  (Shubin, Papà, Pridgarm, Tiberius), i dialoghi della D52 e la scorta di
  Peer, `NEW` di 0 monete e la colletta di Fentrissa (F6.8); e i 271 listati di `src/` e
  `mod/` che girano senza errori. Le prove di
  Tiberius usano il listato originale (`--originale`); quelle di
  Tara il listato di `mod/`, ma passano dalla colletta. Il ramo nuovo della F6.5, chi
  porta il corpo e ha le monete e ora paga, non ha ancora prove sue.
- Coi nomi del prototipo (`Listing`, `World`, `explore`) fa girare la ricerca
  sulle botteghe: `mappa/studio/_lavoro/f6/prove/interprete/rifai_misura.py`.
- **Come modulo, per il listino delle botteghe** (F6.6, 9/10/2026):
  `mappa/strumenti/genera_botteghe.py` fa `import u6interp` e non passa da
  `--json`. Per ogni listato che muove oro usa `Listato` (con `npc`, `mod`,
  `work_consts`, `legge_karma`, `soglie_karma`, `usa_cancarry`), costruisce i suoi
  `Mondo` con le convenzioni della ricerca (`ricerca=True`, `muta=False`,
  `pesi_veri=False`: inventari che non cambiano, pesi finti) e li visita con
  `explore`; la scorta del PNG viene da `scorta_png` (il salvataggio del pacchetto,
  con la qualità). Due misure le prende con `conversa` e risposte date, in mondi
  coi pesi veri o col karma scelto: il prezzo del libro di Dr Cat secondo la
  portata libera e le cure gratis dei guaritori (`prezzi_col_peso`, `gratis_sotto`).
  I risultati di ogni listato stanno in una cache (`~/.cache/u6mappa/botteghe`),
  che si rifà quando cambiano il listato, `u6interp.py`, `u6conv.py`, la scorta del
  PNG o `VERSIONE_MONDI` del generatore: dopo un ritocco all'interprete la prima
  rigenerazione prende due-tre minuti (161 secondi alla chiusura della F6.6). Uso, formato del file e `--controlla` nel docstring del
  generatore e in `mappa/LEGGIMI.md`.
- **`NEW` di 0 pezzi di un oggetto che si impila** (collaudo del listino, F6.6;
  allineato il 15/10/2026, F6.9). Nell'originale non crea nulla: nella colletta di Fentrissa che
  non basta, Shamino senza monete resta a 0 (`traduzione/bug_originali.md`, «Le
  botteghe (F6.6)»). La nostra ScummVM, dalla F6.8, in Ultima VI fa lo stesso
  (`core/converse_interpret.cpp:526-530`, «fan fix (F6.8)»), e l'interprete anche,
  senza nemmeno l'evento (`test_u6interp.py`, «NEW di 0 monete» e
  «Fentrissa, la colletta che non basta»). Nuvie v2.9.0
  ne crea uno (`Actor::inventory_new_object` dà a una pila almeno 1,
  `actors/actor.cpp:835`): un binario di prima della F6.8 non va come l'interprete.
  Con 0 pezzi di un oggetto che non si impila l'interprete ne crea uno,
  come ScummVM (`actors/actor.cpp:835-840`).

## Correzioni (F3)

Gli script corretti stanno in `mod/converse/<ID>.u6s`: una copia del listato di
`src/converse/` modificata a mano, con in testa un commento che spiega la
modifica. I testi nuovi si scrivono **in inglese**; `u6it.py extract` li porta
in `dialoghi.po`, dove si traducono come tutti gli altri. Così le correzioni
valgono anche per una build inglese.

Il builder rifiuta un listato che l'interprete rileggerebbe in modo diverso da
come è scritto (`u6conv.structure`): i numeri vanno scritti `d3:N`/`d4:N`, perché
un valore "nudo" stampabile verrebbe preso per testo.

Semantica utile, verificata sull'interprete: una risposta senza `JUMP` salta le
`KEYWORDS` successive fino a `ENDANSWER` e prosegue dopo (non è un bug); vince la
prima `KEYWORDS` che corrisponde; `OBJINPARTY obj qual` restituisce chi possiede
l'oggetto oppure 32769.

Chi accende un bit di dialogo nuovo (`SETF`) rilanci `python3 mappa/strumenti/genera_album.py`:
la pagina Personaggi del sito conta «che cosa sai» di un PNG dai bit elencati in `album.json`
(un bit che fa da contatore, come i bit 1-3 di Penumbra, va in `BIT_CONTATORE`). La scheda
presenta il PNG con la sua risposta a «job» come nella partita nuova: dalla F6.4 il ramo di un
`IF` che prova solo un bit del PNG stesso (una variante «dopo») si salta (`SE_STESSO_IF`).

Correzioni fatte:

- **Omicidio di Quenton** (`A091_Quenton`, `A090_Michael`): nell'originale il ramo
  in cui il fantasma parla dopo *Seance* non è mai stato scritto. Ora il fantasma
  rivela l'assassino (Michael), con *Seance* lanciato normalmente (ScummVM imposta
  la flag 7) o dal dialogo con la parola *seduta* (servono l'incantesimo e i cinque
  reagenti, che vengono consumati). Accusato, Michael attacca; il fantasma trova
  pace e dà karma.
- Bug del motore (`scummvm-it`): un compagno resuscitato con il
  gruppo già pieno non diventa più il nono membro che nell'originale manda in crash il
  gioco; *Armageddon* non uccide più chi lo lancia (nell'originale, da un bastone
  incantato in modalità solitaria, il gioco si blocca); Jaana, maga in Ultima V e
  VII, ha di nuovo i punti magia; i portali lunari portano dove porta l'originale
  (con la fase 0 all'Onestà, a pari distanza decide il minuto; in modo
  combattimento non portano solo con la modalità purista,
  `mappa/studio/COMODITA.md`).
- Dialoghi corretti nella F5.7: la colletta di
  gruppo (Peer, Trebor, Michelle) che chiedeva sempre 400 monete, Tobatha che guardava le ferite invece del
  veleno, il `$0` di Farmer Nash, la chiave di Papà, l'uovo di Shubin consegnabile
  all'infinito se lo portava un compagno, Beh Lem che con la compagnia piena non si
  univa, le pagnotte di Cullen; il premio di Glen che si perdeva regalando la pala a
  Mole; Penumbra legge l'aura (il karma, nelle cinque fasce della barra) per cinque
  monete. Elenco e prove in `traduzione/bug_originali.md`.
- F6: l'uovo di drago dà karma a Shubin **una volta sola** (decisione dell'utente):
  alla prima consegna accende il suo bit 1, che fa scattare il passo `torta/shubin`
  della Mappa; dopo, con un altro uovo, Shubin lo lascia tenere e il karma non sale.
- **F6.1, il silenzio di Matt** (`A015_Anya`, `A026_Tiberius`, `A011_Kenneth`,
  `A013_Ariana`, `A014_Matt`; `mappa/studio/PROGETTO_F6.md` §3.1): la missione
  incompiuta di Anya ora ha un seguito. Anya («marito», «desiderio», sì) manda da
  Tiberius, Tiberius («udito», «sordo») da Kenneth, Kenneth svela il segreto del bardo
  e manda da Ariana, che trova il coraggio e alla taverna, fra le 19 e le 21, suona per
  il padre con le sue mani sulla cassa del clavicembalo. +5 di karma alla scena e +5 dai
  grazie di Anya, con una torta, una volta ciascuno. I passi stanno nei bit 1-5 di
  Anya, 1 di Ariana, 1 e 0 di Matt; chi parla fuori ordine riceve una riga generica.
- **F6.1, le rune restituite** (`A076_Whitsaber`, `A013_Ariana`; §3.2): a «runa» o
  «restituire» Whitsaber e Ariana riprendono la runa da chi la porta e la riprestano a
  richiesta, con +5 di karma alla prima restituzione (bit 4 di Whitsaber, 2 di
  Ariana). La forma è quella che la F6.0b ha deciso per gli oggetti con qualità 0:
  `OBJINPARTY` dà il portatore, `DELETE` da lui, un nuovo `OBJINPARTY` controlla che
  l'oggetto non ci sia più, e solo allora `NEW` al personaggio.
- Il collaudo delle due missioni ha fatto correggere due cose che valgono per ogni dialogo nuovo:
  una battuta che torna a un ciclo di domande libero non finisce con una domanda (un
  «sì» cadrebbe su «Cosa volete dire?»), e un personaggio non riaccende i bit di un
  passo già superato (Tiberius e Kenneth dopo la scena hanno una riga loro, `L110`).
  Le voci nuove del `.po` sono 61. Elenco, prove e limiti in
  `traduzione/bug_originali.md`, «Corretti in F6.1».
- **F6.2, il mondo si accorge di te: le imprese** (`mappa/studio/PROGETTO_F6.md`
  §3.3; decisioni D12-D19, tutte con la consigliata). Quattordici personaggi notano
  le imprese dell'Avatar con diciannove battute, ciascuna detta **una volta sola**:
  Lord British le otto rune ritrovate (anche quelle date in custodia ad Ariana, a
  Selganor e a Whitsaber), la lingua gargoyle e il karma sotto 40; Geoffrey la meditazione
  all'altare della Compassione, Beh Lem nella compagnia e il karma sotto 20; Nystul
  il libro portato a Mariah; Mariah la lingua gargoyle; Anya la runa di Ariana, avuta
  col permesso o mentendo; Cullen Sherry nel forno; Nomaan, Lenora, Boskin, Marney,
  Conor e Aganar la runa della loro città (Aganar capisce così che Beyvin è morto);
  Gwenno l'ingresso nella gilda; Gertan, ferito a Cove, la meditazione all'altare.
  I listati: `A005_Lord_British`, `A006_Nystul`, `A007_Geoffrey`,
  `A015_Anya`, `A025_Cullen`, `A033_Mariah`, `A039_Aganar`, `A044_Nomaan`,
  `A059_Lenora`, `A060_Boskin`, `A066_Gwenno`, `A089_Marney`, `A094_Conor`,
  `B025_Gertan` (in `mod/converse` ora ce ne sono 39). Lo schema, da ripetere nei
  lotti dopo:
  - un blocco per reazione nel saluto, `IF` con la condizione e il bit «già detto»
    spento, il testo, `SETF` del bit; al più una reazione per conversazione (i
    blocchi saltano oltre gli altri), le imprese prima del karma; niente parole
    chiave nuove, karma od oggetti;
  - prima della riga di saluto quando questa finisce con una domanda (Lord British,
    Anya, Mariah), dopo negli altri casi; Geoffrey e Nystul al posto della loro frase
    di ritorno, con `BYE`. Nystul la ripete a ogni visita, al posto di un sollecito
    ormai superato;
  - per il karma basso il bit si rispegne dieci punti sopra la soglia (`IF 20 VAR
    d3:50 GE EVAL` e `CLEARF`), così una nuova caduta si nota e un'oscillazione no;
  - una condizione troppo lunga si spezza in due `IF` col salto a un'etichetta (R01
    avrebbe 65 elementi; Origin non ne usa mai più di 47);
  - dopo la reazione, le risposte che la smentirebbero hanno una variante dietro lo
    stesso bit: Aganar a «runa», «penumbra», «beyvin»; Nomaan a «runa» e «tana»;
    Lenora, Boskin e Marney a «runa». Le cinque di Nomaan, Lenora, Boskin e Marney
    le ha chieste il collaudo, che aveva visto il personaggio contraddirsi.

  Le voci nuove del `.po` sono 27. Collaudate in ScummVM; nel sito le legge
  `mappa/web/dati/reazioni.json` (vedi `mappa/LEGGIMI.md`). Prove in
  `mappa/studio/_lavoro/f6/prove/f62/`; i due difetti dell'originale chiusi sono in
  `traduzione/bug_originali.md`, «Corretti in F6.2».
- **F6.3, il mondo si accorge di te: Skara Brae, i compagni e il karma basso**
  (`mappa/studio/PROGETTO_F6.md` §3.3; D12-D19 con la consigliata). Quattordici
  battute nuove, una volta sola, con lo schema della F6.2:
  - a Skara Brae Marney (`A089_Marney`, già della F6.2), Marta (`A085_Marta`) e
    Gideon (`A083_Gideon`) parlano quando il fantasma di Quenton ha trovato pace;
  - Yorl (`A086_Yorl`), Trenton (`A082_Trenton`) e Stivius (`A084_Stivius`)
    quando Michael è stato affrontato;
  - i compagni, solo quando li si interroga: Dupre (`A002_Dupre`) di Beh Lem nella
    compagnia, Iolo (`A004_Iolo`) della lingua gargoyle, Shamino (`A003_Shamino`)
    del fuoco fatuo con cui si è parlato, tutti e tre del karma sotto 40 (il bit
    si rispegne a 50);
  - Chuckles (`A010_Chuckles`) del cavallo Smith e del karma sotto 20 (il bit si
    rispegne a 30).

  In `mod/converse` ora i listati sono 48. Marney dice la runa (R17) prima di
  suo padre (R18), una cosa per volta. La battuta di Shamino è scritta dopo una
  prova sull'originale: il bit 0 dello slot 201, che ogni fuoco fatuo accende, resta dopo
  l'incontro, il salvataggio e il caricamento, perché nell'originale gli attori
  temporanei partono dal 224. Dopo la reazione, 15 risposte di Skara Brae che la
  smentirebbero hanno una variante dietro lo stesso bit. Le voci nuove del `.po`
  sono 29. Collaudate in ScummVM;
  prove in `mappa/studio/_lavoro/f6/prove/f63/`.
- **F6.3, il congedo della zingara** dice «si apre ai vostri
  piedi» nella scena di ScummVM (`scummvm.po` e `scummvm_extra.po`, che
  vince). Elenco e prove in `traduzione/bug_originali.md`, «Corretti in F6.3».
- **F6.4, i fili sciolti e l'obolo** (`mappa/studio/PROGETTO_F6.md` §3.4 e §3.5; D20-D28,
  tutte con la consigliata). Sei piccole missioni che chiudono fili lasciati a metà da
  Origin, ciascuna con karma **una volta sola** (21 punti in tutto):
  - la colomba di Cove: Artegal (`B024_Artegal`), alle parole «laze,colo,dove», ha un
    attimo di lucidità e dice il proprio nome; Lazeena (`A019_Lazeena`), ad «arte/arta»,
    canta la strofa di sollievo (+5); Sasha (`B027_Sasha`), facoltativa, indica il letto;
  - «Troppo tardi?»: con le tre statue (bit 0 di 189-191) il Fabbricante gargoyle
    (`B073_Goodscrafter`) sente che cosa hanno insegnato e torna al lavoro (+5); il
    Guaritore, l'Armaiolo e il Cuoco (`B074_Healer`, `B075_Weaponsmith`, `B076_Foodmaker`)
    lo notano;
  - i fiori per Beyvin (`A040_Manrel`): con dei fiori nella compagnia Manrel non chiede e
    non punisce; senza, al «sì» ringrazia (+2) solo con la Runa dell'Onestà, se no «Lo
    spero.»;
  - la carta di Nathaniel (`B048_Sylaina`): col tesoro trovato (la tavola 389 o il bit 4 di
    Homer) l'Avatar le dice la verità (+5) e le può dare l'oro che vuole, senza karma;
  - il demone del deserto: de Hugh (`B058_de_Hugh`), col bit 0 di Sin'Vraal, rinuncia alla
    caccia (+2); Koranada (`B060_Koranada`) lo nota;
  - le due sorelle: Penumbra (`A041_Penumbra`, alla parola nuova «kari,sore,sist») manda
    un saluto, e Karina (`B035_Karina`) riconosce chi lo porta (+2) e chi mente (−2 ogni
    volta).

  In più l'obolo (`A047_Heftimus`): la prima elemosina di almeno 10 monete dà +2, una
  volta, senza la notizia della mappa in regalo; e i rami di Boskin («bugia», «andare») e
  di Lenora («liberare») che dopo R14 e R13 parlavano della runa come ancora nascosta
  hanno una variante dietro il bit «già detto», come le altre (`A060_Boskin`,
  `A059_Lenora`; decisione del 9/10/2026). In `mod/converse` ora i listati sono 61.
  Lo schema è quello delle reazioni: un `IF` sui bit, il testo, `ADDKARMA` e `SETF`
  insieme, una volta sola; una risposta che dopo la chiusura smentirebbe il filo ha una
  variante dietro lo stesso bit (nove fra il Fabbricante, l'Armaiolo e il Guaritore). Le
  parole chiave nuove sono di al più quattro lettere, e nessuna è nascosta da una parola dello stesso `ASK` che viene
  prima. Gli oggetti che non sono unici non fanno da prova: i fiori di Manrel sono uguali
  ad altri 29 mazzi del mondo, e il mantello di tempesta 81 non basta a Sylaina. Le voci
  nuove del `.po` sono 68; la domanda del dono di Penumbra e Sylaina dice «Quanto oro le
  date?» (vedi «Domande con un numero», sopra).

  **Il `.po` scritto da due agenti insieme.** Ogni metà ha il suo script, sul modello di
  `mappa/studio/_lavoro/f6/prove/f62/dialoghi/po_f62.py`: un'estrazione per il solo `dialoghi.po`, che tiene le
  traduzioni esistenti e aggiunge le sue. `mappa/studio/_lavoro/f6/prove/f64/dialoghi-a/po_f64a.py` ricopia tali e
  quali le voci dei listati degli altri dal catalogo di quel momento;
  `mappa/studio/_lavoro/f6/prove/f64/dialoghi-b/po_f64b.py` rifà solo i blocchi dei suoi otto listati. Si lanciano
  sempre dalla radice del progetto con `flock traduzione/.dialoghi.lock python3 SCRIPT`, e con
  `--progetto` scrivono solo se il confronto è pulito; alla fine un controllo rilegge il
  catalogo comune e lo riscrive byte per byte. Una correzione più tardi
  (`mappa/studio/_lavoro/f6/prove/f64/fix-dialoghi/po_fix_dono.py`) ha cambiato due sole `msgstr` nello stesso
  modo, e ha allineato i testi di `po_f64b.py` perché un nuovo lancio non la disfi.

  Collaudate in ScummVM; nel sito sono sei
  missioni del catalogo con 17 indizi e i traguardi «Fili ricuciti» e «Un cuore grande»
  (`mappa/studio/_lavoro/f6/prove/f64/sito/dati_f64.py`). Prove in `mappa/studio/_lavoro/f6/prove/f64/`; i fili
  chiusi sono in `traduzione/bug_originali.md`, «Corretti in F6.4».
- **F6.5, i difetti dell'originale** (`mappa/studio/PROGETTO_F6.md` §3.7; D31-D34, D52 e D53,
  tutte con la consigliata). Quattro difetti dell'originale trovati dalle ricerche della F6:
  - **le consegne in borsa**: Sandy (l'uovo), Ephemerides (la lente), Pridgarm (la chiave
    della cella), Homer (il mantello di tempesta) e Morchella (lo scudo) davano il premio e,
    nell'originale, lasciavano l'oggetto nella borsa. Ora lo tolgono con `DELETE` a chi lo porta,
    controllano che sia sparito (un conto con `OBJCOUNT` prima e dopo, perché uova, mantelli
    e scudi hanno più copie; un nuovo `OBJINPARTY` per la chiave, che è unica), se lo tengono
    con `NEW` e solo allora danno il premio. È la forma decisa dalla F6.0b (§2.2, regola 2),
    la stessa delle rune della F6.1. Se il controllo fallisce il personaggio dice una sua
    riga dell'originale, senza premio (`A075_Sandy`, `A035_Ephemerides`, `A061_Pridgarm`,
    `B017_Homer`, `B057_Morchella`);
  - **la resurrezione pagata**: i sei guaritori resuscitavano gratis chi aveva le 400 monete
    (350 da Stephanie), perché saltavano a `RESURRECT` senza toglierle. Ora un `DELETE` delle
    monete al portatore, prima di `RESURRECT`; la colletta di chi non le ha resta com'era.
    `OBJCOUNT` e `DELETE` guardano gli stessi posti, compreso l'oro dentro il corpo, che
    paga per primo se il corpo viene prima nell'inventario (D53 a) (`A026_Tiberius`,
    `A037_Dargoth`, `A065_Tara`, `A081_Tobatha`, `A087_Dezana`, `B049_Stephanie`);
  - **Charlotte** compra la lana da tutta la compagnia: il ciclo ora torna indietro
    (`A095_Charlotte`);
  - **il nome di Mortude** compare: il bit 0 si accende alla chiave del nome
    (`B002_Mortude`; Finn no, è voluto).

  In più la nostra ScummVM guarda la qualità degli oggetti nei dialoghi come l'originale (D52 a,
  sezione «ScummVM»), e le domande di Anya e Nomaan dicono il nome del giocatore prima (vedi
  «Domande con un numero»). In `mod/converse` ora i listati sono 70. Le voci nuove del `.po`
  sono una sola: Ephemerides ripete una sua frase dell'originale con «\n\n» davanti, perché il
  builder rifiuta due `TEXT` di seguito; il `.po` l'ha scritto
  `mappa/studio/_lavoro/f6/prove/f65/dialoghi-a/po_f65a.py`, sotto il lucchetto comune.
  Collaudate in ScummVM (l'oggetto nello zaino, in una borsa, in una borsa nella borsa, indossato o
  impugnato; il corpo in borsa e nello zaino, l'oro nel corpo, la colletta, la compagnia
  povera). Prove in `mappa/studio/_lavoro/f6/prove/f65/`; i difetti chiusi sono in
  `traduzione/bug_originali.md`, «Corretti in F6.5».
- **F6.8, la colletta di Fentrissa** (`B022_Fentrissa`; decisione dell'utente del 14/10/2026,
  `mappa/studio/PROGETTO_F6.md` §7). Per un atto di proprietà la colletta toglie l'oro membro per
  membro e lo segna nella tabella `L012`; se non basta, `L011` lo rende con `NEW`, ma il ciclo si
  fermava a `8 VAR < 23 VAR` e l'ultimo della compagnia perdeva le sue monete. Ora la condizione è
  `IF 8 VAR 23 VAR LE`, come nei cicli che elencano i membri e che tolgono
  (`mod/converse/B022_Fentrissa.u6s:231`): un byte di `CONVERSE.B` (LT → LE), nessun testo, bit o
  `IF` nuovo, e la lunghezza del dialogo non cambia. In `mod/converse` ora i listati sono 71.
  Provata con l'interprete (165 conversazioni: la mod rende a tutti, il listato originale sbaglia
  in 82, proprio le collette che non bastano con almeno due membri e l'ultimo con monete) e in
  ScummVM (`mappa/studio/_lavoro/f6/prove/f68/fentrissa/LEGGIMI.txt`); il listino delle botteghe dice
  «corretto nella versione italiana». Con la stessa F6.8 la nostra ScummVM non crea più la moneta
  di `NEW` di 0 (sezione «ScummVM»).
- **Onda 4, i compagni ai loro santuari e quattro meraviglie** (lotto R5, analisi del 22/12/2026). Nove battute nuove,
  una volta sola, con lo schema della F6.2: Mariah (`A033_Mariah`, bit 3), Geoffrey (`A007_Geoffrey`, bit 5), Jaana
  (`A062_Jaana`, bit 1), Julia (`A067_Julia`, bit 2) e Katrina (`A097_Katrina`, bit 1) dopo la meditazione al santuario
  della loro virtù (bit 0 di 192, 194, 195, 196, 199); Nystul (`A006_Nystul`, bit 3) col Cubo del Vortice nella
  compagnia, Shamino (`A003_Shamino`, bit 5) con la Lente di Britannia e quella gargoyle riparata, Dupre (`A002_Dupre`,
  bit 5) con l'Amuleto della Sottomissione addosso all'Avatar, Iolo (`A004_Iolo`, bit 6) con la mongolfiera montata
  (420, che si porta ripiegata). Le battute reggono anche se chi parla non era nella compagnia, o se a meditare è stato
  un compagno («Who will meditate?»), e non nominano ciò che chi gioca può non avere davanti.
  Niente karma, oggetti o parole nuove; una reazione per conversazione, anche con quelle di prima. In `mod/converse` ora
  i listati sono 76. Provate con l'interprete, ramo per ramo; non ancora viste in ScummVM.
- Script e testi: vedi `traduzione/bug_originali.md`.

## Copie della partita

`tools/partita.py` mette in un archivio solo ciò che è di chi gioca: `privato/` del sito (cronaca, appunti, preferenze,
ritratti, schermate, registri ancora da leggere), i salvataggi e le impostazioni della ScummVM italiana, che `gioca.sh`
tiene in `U6_DATI` (di serie `~/.local/share/ultima6-ita`). Le impostazioni vanno senza i percorsi della macchina;
importando valgono solo se qui non ce ne sono ancora. Se ci sono restano, tranne lo slot da cui «Riprendi il viaggio»
riparte (`u6it_journey_slot`), che segue la partita importata, e `newgame` (un eroe creato e mai salvato), che si toglie.

    python3 tools/partita.py esporta [DOVE] [--senza-schermate]   # di serie in ~/.local/share/ultima6-ita/copie/
    python3 tools/partita.py elenca [ARCHIVIO]
    python3 tools/partita.py importa ARCHIVIO [--sostituisci]

- A gioco aperto, o col cronista che scrive, si rifiuta (gli stessi lucchetti di `gioca.sh` e del cronista).
- La cronaca si copia con l'API di backup di SQLite, gli appunti come byte coi lucchetti, come fa il cronista. Non
  segue collegamenti, e nell'archivio non finiscono nomi utente né percorsi della macchina.
- Il primo file è `MANIFESTO.json`: versione, data, misura e SHA-256 di ogni file. Importando si accettano solo i file
  del manifesto, con i nomi che il sito usa; i database devono essere interi, con le tabelle del sito e senza viste né
  trigger; un archivio di una versione più nuova si rifiuta. I controlli finiscono prima di toccare il sito.
- Su una partita che c'è già si rifiuta. Con `--sostituisci` prima la esporta fra le copie, poi scambia le cartelle; un
  errore a metà rimette tutto com'era.

## Backup

**Spento dal 25/11/2026**: il crontab è tolto e `~/backup-u6` cancellato; il progetto ora è un repository git.
Lo script resta e si può lanciare a mano; quello che segue descrive com'era.

Dal 15/10/2026 (F6.9) al 25/11/2026 ogni notte `tools/backup.py` copiava in `~/backup-u6` (cartella 0700) tutto
ciò che non si rifà da solo: allora il progetto non era un repository git. Lanciato a mano fa ancora così.

**Attenzione: è sullo stesso disco.** Il backup salva dagli errori
(un file cancellato o riscritto, una build sbagliata, un database rovinato, un salvataggio perso),
**non** da un guasto del disco o dalla perdita della macchina. Per quello serve una
copia altrove, per esempio su un disco USB: `rsync -aH ~/backup-u6/ /media/…/backup-u6/` (`-H` tiene i
collegamenti fisici, quindi lo spazio resta quello di una copia sola). Contiene i file del gioco e i testi Origin:
mai in un luogo pubblico o in un repository.

Che cosa copia, in ogni istantanea `~/backup-u6/istantanee/AAAA-MM-GG_HHMMSS/`:

| Parte | Da dove | Come |
|---|---|---|
| `progetto/` | la cartella del progetto | rsync; **non** copia ciò che si rifà: in `scummvm-it` i file oggetto (`*.o`), le librerie `*.a`, le cartelle `.deps` e il binario `scummvm` (li rifà `tools/compila_scummvm.sh`); `build/ul6` (lo rifà `u6it.py build`); `sito/` (lo rifà `mappa/pubblica.sh`; `privato/` si copia a parte); `__pycache__`. Tiene il resto di `scummvm-it` (sorgenti cambiati e nuovi, `.git` con `v2.9.0`, `dati/`, `config.*`) e la patch in `tools/` |
| `privato/` | `privato/` del sito (`U6_SITO`, di serie `sito/` nel progetto) | rsync, tranne `appunti/` e i `.sqlite` |
| `privato/appunti/` | idem, scritta dal server web (con Apache, www-data) | a mano: ogni cartella e ogni file aperti con `O_NOFOLLOW` relativi alla cartella sopra; collegamenti simbolici e file speciali saltati con un avviso; file 0600, cartelle 0700; proprietari e permessi veri in `ISTANTANEA.json` (`non_fidati`) |
| `scummvm-salvataggi/` | `~/.local/share/scummvm` | rsync (sola lettura) |
| `scummvm-config/` | `~/.config/scummvm` | rsync (sola lettura) |

- **Collegamenti simbolici**: mai seguiti. rsync li copia come collegamenti (`-a`, senza `-L`/`-k`/`-K`).
- **Database**: i `.sqlite` di chi gioca (`privato/cronaca.sqlite`, quelli delle prove) si
  copiano con l'API di backup di SQLite (`sqlite3.Connection.backup`, sorgente aperta in sola lettura), che dà una
  copia coerente anche col cronista acceso; la copia passa `PRAGMA quick_check`. Un database delle prove che non si
  apre (ce ne possono essere di rotti apposta) si copia come byte, con un avviso; uno vero (`privato/`)
  che non si copia è un errore. I `.sqlite` di altri utenti e tutto `appunti/` non si aprono mai con SQLite (lo schema
  non è fidato): si copiano come byte con `O_NOFOLLOW`, tenendo intanto il lucchetto di lettura di SQLite (lo stesso
  di chi legge: byte PENDING e intervallo SHARED, `fcntl`), così nessuno scrive il file a metà copia; se il file
  cambia lo stesso si riprova, fino a quattro volte.
- **`privato/appunti.sqlite`** (fuori da `appunti/`): è un resto di una versione vecchia
  del sito. Il codice di oggi apre solo `privato/appunti/appunti.sqlite` (`mappa/web/api.php`, `DB_APPUNTI`).
  Se c'è, il backup lo copia come byte senza aprirlo; il ripristino dice che non serve rimetterlo.
- **Una notte per volta**: un lucchetto (`flock` su `~/backup-u6/.lucchetto`); un secondo backup insieme esce con 3.
- **Spazio**: prima di cominciare deve essere libero tanto spazio quanto occupano le sorgenti (come se nulla fosse
  uguale alla notte prima) più 1 GiB, e abbastanza inode; se no esce con 4 senza scrivere niente.
- **Registro**: `~/backup-u6/registro.log` (si gira a 1 MB in `registro.log.1`); l'esito dell'ultima volta in
  `~/backup-u6/ULTIMO_ESITO`. Uscita 1 se qualcosa va storto: l'istantanea resta come `….incompleta`, non diventa
  la base della notte dopo, e la toglie il primo backup riuscito. Un SIGTERM o un SIGHUP (un `timeout`, lo
  spegnimento) ferma rsync e fa lo stesso; un backup ucciso del tutto lascia `.in-corso-…`, che il backup dopo
  rinomina `.incompleta`. L'ultima incompleta fa da seconda base per `--link-dest`: rsync scrive ogni file con un
  nome provvisorio e lo rinomina solo finito, quindi ciò che ha già copiato non si ricopia.
- **Manifesto**: ogni istantanea ha `MANIFESTO.md5` (formato di `md5sum`, si controlla anche con
  `cd ISTANTANEA && md5sum -c --quiet MANIFESTO.md5`) e `ISTANTANEA.json` (ora, sorgenti, avvisi, database copiati).
  Gli md5 dei file collegati alla notte prima (stesso inode) si riprendono senza rileggerli.

**Rotazione: 14 giornaliere e 8 settimanali.** Le istantanee si fanno con `rsync --link-dest` sull'ultima riuscita:
un file uguale a quello della notte prima è un collegamento fisico allo stesso inode e non occupa spazio, così ogni
notte in più costa solo i file cambiati (salvataggi, database, documenti). Restano la prima istantanea di ognuno
degli ultimi 14 giorni che ne hanno una (quella della notte: un backup lanciato a mano più tardi, magari dopo un
guaio, non la scaccia), l'ultima di queste per ognuna delle ultime 8 settimane, e sempre la più recente. Quattordici
notti bastano per tornare al giorno esatto di un errore che si scopre entro due settimane (una partita rovinata, un
file riscritto dalla build, una traduzione sbagliata); otto settimane coprono due mesi per ciò che si nota tardi
(un traguardo che non scatta più, un dialogo cambiato), e una settimanale costa poco più di una giornaliera. Si
cambiano con `--giornaliere N --settimanali N`. La rotazione si fa solo dopo un backup riuscito.

Quanto costa (15/10/2026, con la macchina carica di altri lavori): la prima istantanea 1,3 GB (51.235 file) in 469 s;
la seconda, un quarto d'ora dopo, 25 s e 25 MB (261 file cambiati, più cartelle e manifesto). Ventidue istantanee
con poche novità stanno sotto i 2 GB.

Il crontab che lo lanciava (tolto il 25/11/2026; una riga, con il suo commento; `PROGETTO` è il percorso assoluto
della cartella del progetto), da rimettere se si vuole di nuovo il backup notturno:

    # Ultima VI in italiano: backup notturno in ~/backup-u6 (tools/backup.py; vedi tools/README.md, «Backup»)
    47 4 * * * /usr/bin/python3 PROGETTO/tools/backup.py --silenzioso >> $HOME/backup-u6/cron.log 2>&1

Con `--silenzioso` a video (in `cron.log`) vanno solo avvisi ed errori; tutto il resto è nel registro.

    python3 tools/backup.py                    # un backup subito
    python3 tools/backup.py --elenca           # istantanee e ultimo esito
    python3 tools/backup.py --verifica [NOME]  # rilegge un'istantanea (di serie l'ultima) contro il suo manifesto

**Ripristino** (`tools/backup_ripristina.py`): sempre in una cartella **nuova**, mai sopra gli originali. Rifiuta una
cartella che esiste già, e una dentro il progetto, dentro la cartella del sito, dentro le cartelle di ScummVM o
dentro `~/backup-u6`. Copia davvero (non collega all'istantanea: il ripristino si può cambiare senza toccare il
backup), rilegge ogni file contro il `MANIFESTO.md5` e scrive `LEGGIMI-RIPRISTINO.txt`, che dice dove va ogni parte e
che cosa rifare. Rimettere a posto è un passo a mano.

    python3 tools/backup_ripristina.py --in /percorso/nuovo                          # l'ultima, tutta
    python3 tools/backup_ripristina.py --in /percorso/nuovo --istantanea 2026-10-15_044700 --solo privato
    python3 tools/backup_ripristina.py --confronta /percorso/nuovo                   # contro gli originali di oggi

Dopo il ripristino del progetto: `python3 tools/u6it.py build` (rifà `build/ul6`),
`tools/compila_scummvm.sh` (il binario) e `mappa/pubblica.sh` (rifà `sito/`; poi vi si rimette `privato/`).
`appunti/`, rimessa in `privato/`, deve tornare scrivibile dal server web: con Apache, cartella col gruppo www-data
2770 (come la crea `mappa/pubblica.sh`) e file del gruppo www-data scrivibili dal gruppo. `--confronta` dice per ogni file se è uguale
all'originale, se l'originale è cambiato dopo il backup (non è un errore) o se è diverso senza motivo (errore); i
database fidati si confrontano per contenuto (`iterdump`), perché l'API di backup può cambiare qualche byte.

Prove (appunti di lavoro locali, non nel repository): `mappa/studio/_lavoro/f6/prove/f69/backup/banco_backup.py` (41 prove su sorgenti finte nello scratch: esclusioni,
collegamenti non seguiti, `appunti/` con collegamenti e FIFO, database sotto scrittura, collegamenti fisici alla notte
prima, SIGTERM a metà, lucchetto, spazio, sorgente mancante, backup interrotto, rotazione, ripristino),
`mappa/studio/_lavoro/f6/prove/f69/backup/verifica_filtri.py` (i filtri di rsync e la regola in Python del confronto
dicono la stessa cosa sul progetto vero) e
`mappa/studio/_lavoro/f6/prove/f69/backup/prova_ripristino.sh` (un'istantanea vera ripristinata nello scratch:
manifesto, confronto con gli originali, build `--out` dal ripristino uguale a quella dal progetto, patch di ScummVM
applicata a `v2.9.0` pulita, `git fsck`). Gli esiti sono in `mappa/studio/_lavoro/f6/prove/f69/backup/LEGGIMI.txt`.
