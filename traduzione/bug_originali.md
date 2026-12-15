# Difetti dell'originale trovati durante la traduzione

Materiale per F3 (correzione di bug e quest). Le correzioni di solo testo sono
nella traduzione (voci marcate `#, u6-fix` nei `.po`); quelle di logica sono nei
listati `mod/converse/*.u6s`, ognuno con un commento in testa che spiega la modifica.

Stato: **corretto** (dove e come), **falso allarme**, **innocuo** (difetto reale
senza effetti per il giocatore, lasciato com'è), **aperto**.

Nota sugli strumenti: `u6it.py extract` conserva i commenti `#.` scritti a mano che
cominciano con `F3`, `u6-fix` o `nota`.

## Logica degli script

Nota: il presunto dialogo troncato di Charlotte (A095) era un falso allarme: il testo
prosegue e gli zeri precedono una tabella di lavoro dello script.

| NPC | Difetto | Stato |
|---|---|---|
| A010 Chuckles | Alle risposte `hear` e `mr,nose` manca `JUMP L000`. | **Falso allarme**: una risposta senza `JUMP` salta le chiavi successive fino a `ENDANSWER`, e dopo c'è `JUMP L000`. |
| B017 Homer | Dopo `empi,sail` manca `JUMP L000`. | **Falso allarme**, come sopra (`ENDANSWER` + `JUMP L000`). |
| A089 Marney | Dopo `haun,inn` manca `JUMP L002`. | **Falso allarme**, come sopra (`ENDANSWER` + `JUMP L002`). |
| A045 Stelnar | La risposta a `dry,land` non ha `JUMP`. | **Falso allarme**, come sopra. |
| A035 Ephemerides | "Compra" vende sempre e solo il sestante (indice fisso a 0). | **Corretto** in `mod/converse/A035_Ephemerides.u6s`: `buy` elenca sestante, telescopio e sfera di cristallo; `sex`, `tele`, `crys,ball` impostano l'indice 0, 1, 2 delle tabelle già presenti (30, 40, 50 monete; oggetti 93, 154, 155). Battute d'acquisto riformulate senza genere (*"`$0: #0 monete d'oro. Affare fatto?"*); tolta `sfer` dalle chiavi di `roun` (il mondo sferico) perché ora porta alla sfera di cristallo. |
| B055 Amanda | Birra, idromele e vino impostano tutti la voce 0: si riceve sempre l'idromele. | **Corretto** in `mod/converse/B055_Amanda.u6s`: birra = 1, vino = 2 (ordine delle tabelle; prezzo 4 per tutte, come dichiarato). |
| A032 Maldric | La battuta *"spicy little number"* dipende da `d3:0` invece che dal genere. | **Falso allarme**: il test è `16 VAR d3:0 EQ` (16 = sesso dell'Avatar, 0 uomo, 1 donna; così in Nuvie `U6TALK_VAR_SEX` e negli altri script). Se uomo salta a "Yes indeed", altrimenti la battuta galante: è la stessa logica delle altre battute di Maldric, scritta al contrario. |
| B004 Arbeth | Il testo offre 6 monete per la lana, il codice ne dà 10. | Corretto nel testo tradotto (allineato a 10). |
| B004 Arbeth | La chiave `thre` compare in due gruppi: quello d'acquisto non la cattura mai. | **Corretto** in `mod/converse/B004_Arbeth.u6s`: tolto il primo blocco `thre` (rispondeva solo "Sì"); ora *@filo* porta all'acquisto del filo (o a "bottega chiusa"). Chiavi italiane `comp,filo,buy,thre`. |
| A056 Andrea | La battuta sulla "vecchia strega" (Lenora, Lady Mayor di Yew) risponde solo a `chan`. | **Corretto** in `mod/converse/A056_Andrea.u6s`: chiavi `chan,leno,lady,mayo`; italiano `canc,sind,leno,lady,chan,mayo`. |

## Domande anticopia

Verificate domanda per domanda con il manuale (`src/manuale_ultima6.txt`) e con il
confronto di Nuvie (`check_keywords`: prime *n* lettere, *n* = lunghezza della chiave).

| NPC | Domanda (risposta del manuale) | Chiavi | Note |
|---|---|---|---|
| A033 Mariah | Zu (Sleep) | `sonn,dorm,addo,slee` | aggiunta `addo` (addormentare) |
| | Quas (Illusion) | `illu` | vale per *illusione* e *illusion* |
| | Hur (Wind) | `vent,wind` | |
| | Jux (Danger/Trap/Harm) | `peri,trap,dann,noci,insi,dang,harm` | l'originale aveva `trap.harm` con il punto (mai riconosciuta); aggiunta `insi` (insidia). Il listato inglese resta com'è: la chiave viene dal `.po` |
| | Ort (Magic) | `magi` | |
| A064 Selganor | Silver fork | `arge,silv` | nessuna modifica |
| | Cap (del fungo) | `cap,spor,fung` | `cap` copre *cappello* e *cap* |
| | Volcanic eruptions | `vulc,eruz,volc,erup` | |
| | Kinetic propellent | `cine,prop,movi,spin,kine` | |
| | "Stones" (Gwenno: *678987 8767653*) | `678987,8767653` | accetta la sequenza con o senza spazio e la sola seconda metà; *Pietre* per Gwenno e Selganor (`piet,ston`). Non accetta le cifre separate da spazi una per una ("6 7 8..."), come l'originale |

## Parole chiave duplicate o irraggiungibili

| NPC | Difetto | Stato |
|---|---|---|
| A011 Kenneth | `compo` precede `comp`: "compassion" non riceve la risposta sulla runa | corretto nel `.po` (chiave `compo` tolta dall'italiano) |
| A011 Kenneth | `mu` intercetta "music" prima di `song,music` | **Corretto** in `mod/converse/A011_Kenneth.u6s`: il blocco `mu` è spostato dopo `song,music` ("mu" da solo non corrisponde a `music`); aggiunta `musi` alle chiavi italiane |
| A033 Mariah | domanda su *Jux*: chiave `trap.harm` con un punto | chiavi separate nel `.po` (vedi sopra) |
| A043 Zellivan | `vict` in `tour,vict,...` e in `valo,vict`: la seconda non scatta | **Innocuo**: *@valorous* arriva a `valo`, e "victor" riceve la risposta sul torneo, che è quella giusta ("Chiedetelo a lui!", il vincitore è Nomaan). Nessuna modifica |
| A060 Boskin | `out` in `grav,rob,...,out` e in `kids,...,out,here` | **Innocuo**: *@out* ("tiratemi fuori di qui") porta alla confessione del furto, che rimanda a *@kids*; il secondo gruppo si raggiunge con le sue altre chiavi. Nessuna modifica |
| A043+ (lotto 04) | chiavi con la maiuscola (`Andy`, `Star`, `Jerr`, `Lena`, `Andr`) forse mai riconosciute dall'originale | rese minuscole (in ScummVM il confronto ignora le maiuscole) |
| A086 Yorl | chiavi `Meri,Ann` con la maiuscola | rese minuscole |
| A083 Gideon | chiave `Gide` con la maiuscola | resa minuscola |
| A088 Horance | chiavi `relt,rent` probabilmente refusi | aggiunte chiavi italiane `cede,fing,fint`. **Falso allarme** (F6, 8/10/2026): non sono refusi. Gideon racconta che gli uomini in fuga cercavano «un tale Relthor, o @Renthar» (`src/converse/A083_Gideon.u6s:156`, chiavi `relt,rent,pers` a `:196`), e Horance a quelle chiavi risponde in rima su chi «finge» (`A088_Horance.u6s:87-95`): è un indizio voluto. In italiano le chiavi sono `cede,fing,fint,relt,rent`, quindi l'indizio funziona (`mappa/studio/_lavoro/f6/fili.md`, §10, punto 1) |
| B037 Taynith | `lyca` già in `silv,tabl,lyca`: la risposta dedicata non si raggiunge | **Corretto** in `mod/converse/B037_Taynith.u6s`: `silv,tabl` (la tavola resta a Zoltan, *@Lycaeum* va alla risposta dedicata) |
| B069 Naxatilor | `retu` in `choi,retu` e in `vort,ritu,retu`: *@returned* va alla "scelta" invece che al rito del Vortice (flag 2) | **Corretto** in `mod/converse/B069_Naxatilor.u6s`: `choi` da sola; in italiano `scel,choi` e `vort,ritu,rest,ripo,retu` (*@restituito*) |
| A083 Gideon | `wine` in due liste; `skif` catturato da una lista che risponde solo "Yes." | italiano spostato sulla lista giusta |
| A075 Sandy | `map` sia nella lista evasiva sia in quella dei pirati: dopo l'uovo di drago "map" non dà le informazioni sui pirati | **Corretto** in `mod/converse/A075_Sandy.u6s`: gruppo evasivo `lord,whit` (it. `sind,lord,whit`); `map,pira` (it. `pira,mapp,map`) prima dell'uovo salta comunque alla risposta evasiva |
| B039 Blaine | *@leave* rimanda a una chiave che Blaine non ha | tolta la `@` |
| A052 Le'nard | *@Marissa* senza chiave corrispondente | tolta la `@` |

## Incoerenze di contenuto

Corrette nella traduzione (`#, u6-fix`):

- **A019 Lazeena**: scrive *Artagel* per l'NPC Artegal (B024) → *@Artegal*, chiavi `arte,arta`.
- **B056 Caradon**: ha combattuto i gargoyle "a Yew, vicino al santuario", ma lo chiama
  Santuario dell'Onestà → *Santuario della Giustizia*. Coordinate dei santuari (menu di
  teletrasporto di Nuvie, `events.cpp`): Giustizia (295,40) è quello di Yew (236,167);
  Onestà (935,265) è a est, verso Moonglow.
- **A045 Stelnar**: il deserto (Dry Land) dove vive Sin'Vraal "ha un santuario", che
  chiama dell'Onestà → *Santuario del Sacrificio*: il Sacrificio è a (830,166), accanto al
  formicaio delle formiche giganti del deserto (869,187), di cui parlano Sin'Vraal e Mandrake.
- **Libro 062, "La Prima Era delle Tenebre"**: "la terra di Britannia" all'epoca di
  Mondain → *"la terra di Sosaria, come allora si chiamava Britannia"*.
- **Libro 064, "La Terza Era delle Tenebre"** (trovata lavorando): "nessun luogo di
  Britannia" all'epoca di Exodus → *Sosaria* (il nome Britannia è posteriore alla sconfitta di
  Exodus).

Già presenti:

- Nomaan colloca il buco del ratto nella parete ovest; Lyssandra, Jerris e Shamino dicono nord (traduzione uniformata su nord).
- de Hugh scrive "Koronada" per l'NPC Koranada (corretto, chiavi `kora,koro`).
- Terri: "cento corone per ogni stone d'oro", il codice dà 10 monete per pepita. *Falso allarme* (F6.6, 9/10/2026):
  una pepita pesa un decimo di pietra (`ul6/TILEFLAG`, peso dell'oggetto 89 = 1, dove il libro 151, una pietra, ha
  10), quindi cento corone a pietra sono proprio 10 monete a pepita (`src/converse/A030_Terri.u6s:112`, `119-120`).
  Vedi «Le botteghe (F6.6)», in fondo.
- Zeke "incrocia le braccia" ma ha un braccio solo (reso "si pianta la mano sul fianco").
- Numerosi refusi inglesi corretti in silenzio (vedi i rapporti dei lotti).

Falsi allarmi:

- **A083 Gideon, "Elisabeth" contro "Gwen"**: nei 200 script, nei libri e nei mod non
  esiste una moglie di Quenton chiamata Gwen (né un NPC Mordra). Gideon è l'unico a
  nominarla: *Elisabeth*, e *Elisa* come diminutivo; Marney e Quenton dicono solo "mia
  madre"/"moglie". "Gwen" compare solo come chiave di Iolo (sua moglie Gwenno) e di
  Selganor (Gwenno). Nessuna modifica.

## Aperti

- Kenneth, Mariah (`trap.harm`) e gli altri casi corretti solo nel `.po` restano
  difettosi nel listato inglese: non incide sulla build italiana.

## Quest incompiuta: l'omicidio di Quenton

**Corretto** in `mod/converse/A091_Quenton.u6s` e `A090_Michael.u6s`: nell'originale
*Seance* su Quenton imposta la sua flag 7, ma lo script non la controlla mai e il
fantasma comunica solo a gesti. Ora il fantasma parla (anche lanciando *Seance*
dal dialogo, parola *seduta*, con incantesimo e reagenti) e rivela Michael;
accusato, Michael attacca (worktype 153, come Sutek); il fantasma trova pace e
dà 10 punti di karma.

## Bug del motore

| Difetto | Originale | ScummVM (`scummvm-it`) |
|---|---|---|
| Compagno resuscitato con il gruppo pieno: nono membro, crash | aperto (nell'eseguibile) | **corretto** in `actors/actor.cpp`: resta fuori dal gruppo, con messaggio |
| *Armageddon* da un bastone incantato, lanciato da un compagno in modalità solitaria: il gioco si blocca | aperto | **corretto** in `magic/circle_08/armageddon.lua`: l'incantatore sopravvive |
| Jaana (maga in Ultima V e VII) non ha punti magia: il tipo "donna" ne ha zero | aperto (calcolo nell'eseguibile) | **corretto** in `u6/actor.lua`: punti magia = intelligenza |
| Oggetti di quest (Cubo del Vortice) che spariscono se posati a terra dopo salvataggio e caricamento | aperto, non riprodotto | non verificato |
| Nuvie al bivacco mangia il primo cibo che trova, anche l'aglio (un reagente, oggetto 67) e l'uovo di drago (417), e beve vino (115), idromele (116) e birra (117); il doppio clic mangia aglio e uovo senza chiedere | **non succede**: l'originale al bivacco salta l'aglio e l'uovo. Con solo quelli (6 teste d'aglio, l'uovo nello zaino o nella borsa) tutti «non ha cibo», e nel salvataggio dopo il riposo ci sono ancora tutti. Se l'aglio viene prima di una porzione di carne, si mangia la carne. *Usa* sull'aglio e sull'uovo risponde «Non si usa» (sulla carne «Mangiate il cibo.»). Al bivacco l'originale non consuma nemmeno vino, idromele e birra; mangia gli altri 13 cibi di Nuvie | **come l'originale** con la comodità `dispensa_sicura`, accesa di serie anche nella modalità purista (`timed_event.cpp`, `TimedRest::eat`; `u6_usecode.cpp`, `use_food`: `mappa/studio/COMODITA.md`): al bivacco niente aglio, uovo né bevande, e chi ha solo quelli «non ha cibo (si conserva della birra)», «(… una testa d'aglio)»; provato nel gioco il 01/10/2026. In più dell'originale: un ordine di preferenza dei cibi, il messaggio che dice che cosa si mangia, la domanda al doppio clic su aglio e uovo (l'originale risponde «Non si usa»). Spenta a mano, ScummVM fa come Nuvie: mangia l'aglio e l'uovo e beve |
| Parole chiave con l'accento della build italiana tagliate alla prima accentata («virt» per *virtù*, «t» per *tè*, che nessuna chiave riconosce) nei pulsanti dello stile U7 e al clic nella pergamena; nella pergamena classica il clic sulla prima lettera di una parola prende quella prima | non si clicca: si scrive | **comodità** `parole_accentate` (`converse_gump.cpp`, `msg_scroll.cpp`, `font.cpp`) |
| Portali lunari di Nuvie diversi dall'originale: con la fase 0 non portano mai all'Onestà, a pari distanza dallo zenit vince sempre Felucca, in modo combattimento portano lo stesso | è il riferimento | **corretto** in `usecode/u6_usecode.cpp` (`enter_moongate`): pietra `(8 - fase) % 8`, a pari distanza il minuto (fino ai :29 la luna che tramonta, dai :30 quella che sorge); il blocco in combattimento solo con la modalità purista (comodità `portali_combattimento`, `mappa/studio/COMODITA.md`) |
| Strumenti musicali (flauto di Pan, clavicembalo, arpa, liuto, xilofono): in Nuvie muti, i tasti 0-9 davano solo un avviso di debug | **suonano**: l'intonazione di clavicembalo, arpa, liuto e xilofono e le durate di tutti dipendono da una calibrazione fatta all'avvio con un contatore a 16 bit. I tasti: si smette di suonare con qualunque tasto che non sia una cifra, che non fa altro (prova P-M5); Maiuscole, Ctrl e Alt premuti da soli non smettono | **corretto** in `sound/decoder/pc_speaker_stream.cpp` (`PCSpeakerInstrumentStream`, le routine dell'originale riprodotte al passo) e `usecode/u6_usecode.cpp` (`play_instrument`): tutte le note col mixer, al riferimento di 16384 passi al secondo (`U6_INSTRUMENT_STEP_RATE`, una macchina 286), dove gli strumenti sono intonati fra loro e col flauto; note in coda, al massimo 15. Il riconoscimento di «Pietre» nel registro è invariato. **I tasti, corretti nella F6.7** (14/10/2026, D46 a di `mappa/studio/PROGETTO_F6.md`): Nuvie smetteva solo con Invio, Esc e Spazio, lettere e frecce non contavano, e Invio passava anche al gioco, che rispondeva «cosa?» (prova P-M7). Ora, come l'originale, ogni tasto che non è una cifra chiude lo strumento, stampa il prompt e non passa al gioco, e un modificatore premuto da solo non conta (`usecode/u6_usecode.cpp`, `play_instrument`; `keybinding/keys.cpp`, `is_modifier_key`). Provato: lettera, freccia, Invio, Esc, il tastierino (come nell'originale), Maiuscole, Ctrl e Alt (`mappa/studio/_lavoro/f6/prove/f67/m1/LEGGIMI.txt`, punto 5; `f67/fix-motore/esiti_tasti.txt`) |
| Con le finestre di testo (`use_text_gumps`, e lo stile nuovo) un libro o il diario di più di 100 righe perdeva l'inizio: la finestra a pergamena è una pergamena dei messaggi, che tiene solo le ultime 100 righe (F5.7, collaudo di ScummVM) | non c'è: l'originale non ha finestre di testo | **corretto** in `views/scroll_view_gump.cpp` (`set_scrollback_height`): la finestra tiene tutto il testo; provato con un diario di 150 righe, che si apre dalla prima. **Aperto**, già in Nuvie: in quella finestra Invio, Inizio, Fine e PagGiù vanno al gioco, perché la mappa dei tasti di ScummVM li prende prima della finestra; si scorre col mouse sulle frecce, una riga per clic. **F6** (8/10/2026, prova P-M8 in `mappa/studio/_lavoro/f6/motore.md:497-527`): scorre anche la rotella, se il puntatore è sopra la finestra; le frecce della tastiera non fanno nulla. **Corretto nella F6.7** (14/10/2026, D47 a di `mappa/studio/PROGETTO_F6.md`, §3.10): finché la finestra è aperta prende tutti i tasti (`views/view_manager.cpp`, `gui->lock_input`, per i libri, il diario e i cartelli), le frecce in su e in giù, PagSu e PagGiù la scorrono, Inizio e Fine vanno al principio e alla fine, Invio va alla pagina dopo e dall'ultima la chiude (`views/scroll_widget_gump.cpp`), un altro tasto la chiude; la compagnia resta ferma. Un tasto tenuto premuto non la richiude appena aperta, e i modificatori da soli non contano (`views/scroll_view_gump.cpp`, `views/sign_view_gump.cpp`, `HandleEvent`: il difetto l'ha trovato il collaudo della F6.7). Prove: `mappa/studio/_lavoro/f6/prove/f67/m1/LEGGIMI.txt`, punto 6; `f67/fix-motore/esiti_tasti.txt`. La correzione non guardava il gioco, quindi valeva anche per Martian Dreams nello stile nuovo, che apre i suoi libri nella stessa finestra (collaudo del codice della F6.7, mostrato dal codice). **Corretto nella F6.8** (14/10/2026): il blocco dei tasti, Invio e il filtro dei tasti tenuti valgono solo se il gioco è Ultima VI (`get_game_type() == NUVIE_GAME_U6`); negli altri due giochi torna il codice di Nuvie v2.9.0 (`mappa/studio/_lavoro/f6/prove/f68/motore-a/LEGGIMI.txt`, punto 1; letto dal codice, perché i loro file non sono su questa macchina) |
| Nei dialoghi `DELETE`, `GIVE` e `OBJINPARTY` non guardano la qualità dell'oggetto: tolgono e trovano il primo oggetto con quel numero; solo `HASOBJ` la guarda quando non è 0 (`core/converse_interpret.cpp:690-720`, `991-996`, `1073-1087` alla F6.7, dalla F6.8 `704-734`, `1005-1010`, `1087-1101`; `actors/actor.cpp:846`). Una chiave di porta qualunque vale per la chiave della cella di Pridgarm (64/11), e un maestro d'ascia che vende una scialuppa si toglie l'atto di una delle sue navi (collaudo della F6.5) | **confronta la qualità**: con due chiavi 64, qualità 13 e 11, nella borsa di Dupre, nei due ordini, `DELETE 64/11` toglie sempre la 64/11, e poi `OBJINPARTY(64,11)` non la trova più. **Anche `GIVE`**: col listato vero di Pridgarm e le due chiavi fra gli oggetti di Dupre, fuori dalle borse, in tutti e due gli ordini, Pridgarm riprende sempre la 64/11 e Dupre tiene l'altra | **corretto** nella F6.5 (9/10/2026, D52 a di `mappa/studio/PROGETTO_F6.md`) in `core/converse_interpret.cpp`: `ConverseInterpret::match_quality` (`:1653-1670` dalla F6.8; alla F6.5 `:1639-1656`), usata da `DELETE` (`:713`), `GIVE` (`:726`) e `OBJINPARTY` (`:1090-1096`), e in `actors/actor.cpp:846` (`inventory_del_object`). La qualità conta quando non è 0, solo in Ultima VI, e non per gli oggetti che si impilano; la patch è in `tools/scummvm-it.patch` (lavoro e prove: `mappa/studio/_lavoro/f6/prove/f65/motore/LEGGIMI.txt`). Prima della correzione, provato l'8/10/2026: `DELETE` toglieva la prima chiave 64 e `OBJINPARTY(64,11)` trovava ancora una chiave 64 (prove sd1, sd2); col `GIVE` vero di Pridgarm, con un'altra chiave 64 prima della chiave della cella fra gli oggetti del portatore, si riprendeva quella, dava i 7 punti di karma e la chiave della cella restava al giocatore (prove sg1, due volte, e sg2: `mappa/studio/_lavoro/f6/prove/f61/rif-interprete/`; `rif-manuale/LEGGIMI.txt`, punto 2). Dopo, provato il 9/10/2026 col binario corretto (sha1 f23e99d4b769) e con quello della F6.4 (4d4fd3d31c1a): Pridgarm si riprende la 64/11 nei due ordini e con la sola 64/13 chiede «Be', e dov'è?» (sg1-sg3, `mappa/studio/_lavoro/f6/prove/f65/registri/`). Fanno come l'originale anche gli altri dialoghi che passano una qualità, col binario di prima tutti sbagliati: Lord British (la chiave 64/1 e il libro 151/75, `mod/converse/A005_Lord_British.u6s:104`, `283`, `305`), Dr Cat (151/70, `src/converse/B011_Dr__Cat.u6s:593`, `618`), il Wisp (151/77, `src/converse/B102_Wisp.u6s:8`), Manrel (64/12, `mod/converse/A040_Manrel.u6s:125`), Papà (64/13, `mod/converse/B044_Papa.u6s:139`), la lettera di permesso che Pridgarm ritira (la pergamena 152/121, `src/converse/A061_Pridgarm.u6s:108`, `115`; oggi `mod/converse/A061_Pridgarm.u6s:129`, `136`) e il nostro Quenton (F3), a cui bastava un incantesimo qualunque al posto del Seance e ora no (`mod/converse/A091_Quenton.u6s:74`): `mappa/studio/_lavoro/f6/prove/f65/motore/LEGGIMI.txt` §3 ed `esiti/tabella.txt`. **Anche i quattro maestri d'ascia**, rimasti fuori dal primo elenco perché la qualità sta in una tabella `DATA` e non è scritta nel listato: Arty, Peer, Trebor e Fentrissa vendono gli atti di proprietà con `GIVE 149` e la qualità presa dalla tabella, quattro atti ciascuno, due navi e due scialuppe (`src/converse/A028_Arty.u6s:205`, qualità 7, 8, 134, 135; `mod/converse/A053_Peer.u6s:180`, 3, 4, 130, 131; `mod/converse/A072_Trebor.u6s:183`, 5, 6, 132, 133; `src/converse/B022_Fentrissa.u6s:153`, 1, 2, 128, 129; dalla F6.8 `mod/converse/B022_Fentrissa.u6s:165`). Col motore di prima, comprando prima una scialuppa, il maestro d'ascia cedeva l'atto di una nave e ripeteva la vendita della stessa scialuppa: Peer, venduta la scialuppa 149/130, restava con 149/4, 149/130 e 149/131, e con tre «skif» vendeva due volte la 149/130. Col motore corretto resta con 149/3, 149/4 e 149/131, poi vende la 131, poi rifiuta (collaudo del motore della F6.5: `mappa/studio/_lavoro/f6/prove/f62/col-motore/esiti/peer_scialuppa_{prima,dopo,pulito}_1` e `peer_tre_scialuppe_{prima,dopo}_1`; rifatte col binario corretto nella correzione dei registri, stesso esito: `mappa/studio/_lavoro/f6/prove/f65/registri/fix/esiti/`). |
| Lo slot «Salvataggio Originale» (slot 1) non caricava il salvataggio dell'originale: costruiva «savegame/objblkaa» come un nome solo, svuotava il mondo prima di aprire i file e diceva «caricato» anche quando non caricava nulla; avviato da riga di comando il gioco cadeva (prove P-M10 e P-M11, `mappa/studio/_lavoro/f6/motore.md:558-614`) | non c'è: l'originale ha un solo salvataggio, `SAVEGAME` | **corretto** nella F6.0b (8/10/2026) in `save/save_game.cpp`, `save_game.h`, `obj_list.h` e `nuvie.cpp`. Il percorso è `SAVEGAME` più il nome del file, con le maiuscole del disco. Prima si leggono e si controllano tutti i blocchi e `OBJLIST`, poi si svuota il mondo. L'errore è vero, nomina il file e si vede in italiano all'avvio. La lingua gargoyle si copia da 0x1c4f, dove la tiene l'originale, a 0x1c5f. Provato con il salvataggio del pacchetto, con salvataggi ritoccati e con quelli del banco di prova (`mappa/studio/_lavoro/f6/prove/slot/LEGGIMI.txt`). **Nella F6.8** (14-15/10/2026; `mappa/studio/PROGETTO_F6.md` §3.10, D48 a) lo slot è protetto, senza Salva né Elimina nelle finestre (`metaengine.cpp`, `MetaEngine::listSaves`), e `NuvieEngine::saveGameState` rifiuta ogni altra strada con «Autorizzazione di scrittura negata (Salvataggio Originale)» (`nuvie.cpp`; il salvataggio rapido lo scrive nella pergamena). Caricato dallo slot, il salvataggio arriva con tutti gli oggetti al loro posto; le differenze che restano sono di Nuvie e valgono per ogni caricamento (i personaggi rimessi nell'agenda, gli inventari degli attori col bit «si può prendere», le uova invisibili) (`mappa/studio/_lavoro/f6/prove/f68/motore-b/LEGGIMI.txt`, `f68/col-scummvm/`, `f68/fix-motore/`). **Nella F6.9** (15/10/2026) anche un vecchio salvataggio di ScummVM nello slot 1, fatto prima della F6.8, non ha più Salva, nella finestra a elenco e in quella a griglia: le finestre rileggono la voce dal file (`querySaveMetaInfos`, `gui/saveload-dialog.cpp:657-663` e `:1172-1217`) e perdevano il segno «protetto» di `MetaEngine::listSaves`; ora lo mette anche `UltimaMetaEngine::querySaveMetaInfos` (`engines/ultima/metaengine.cpp:246-257`), solo per Ultima VI e solo per lo slot 1. Prima Salva restava acceso e il salvataggio era rifiutato solo alla fine; nella griglia si apriva la finestra del nome. Elimina resta: cancellato il vecchio salvataggio, torna il Salvataggio Originale. Il caricamento dallo slot 1 è come prima (`mappa/studio/_lavoro/f6/prove/f69/motore/LEGGIMI.txt`). |
| Agende senza il giorno della settimana: Nuvie prendeva a ogni ora l'ultima voce di quell'ora, qualunque giorno fosse. Gli zingari stavano sempre a Britain, Mandrake sempre dalle parti di Trinsic, Taynith andava a Paws ogni notte e Thindle a cena ogni sera; la versione col giorno, commentata in Nuvie, non è la regola dell'originale (`mappa/studio/PROGETTO_F6.md` §3.8) | **è il riferimento**: valgono le voci dell'ora con giorno 0 o col giorno di oggi, e senza nessuna il personaggio resta dov'è | **corretto nella F6.7** (9/10/2026, collaudato il 14/10; D40 a) in `actors/actor.cpp` (`Actor::getScheduleDayPos`, chiamata da `getSchedulePos` solo per Ultima VI): la voce lasciata in vigore dalla regola dell'originale, anche dopo un riposo e al caricamento. Sette personaggi, sette giorni, alle 0, 12, 19 e 20: 196 casi su 196 come l'originale; al caricamento 28 su 28 (`mappa/studio/_lavoro/f6/prove/f67/m1/`, `f67/col-scummvm/`). Resta una differenza: al caricamento ScummVM ricava la voce dall'agenda, l'originale la legge nel salvataggio (OBJLIST 0x10f1). |
| Chi va al lavoro mentre lo si aspetta non arriva: un personaggio lontano la cui meta sta sullo schermo restava fermo finché la meta non usciva dallo schermo, e allora ci veniva messo di colpo. Aspettando Ariana nella taverna, la scena con Matt non partiva (collaudo della F6.1) | **arriva**: compare poco fuori dalla finestra di 11×11 caselle attorno all'Avatar e cammina (Ariana alle 19:03, al posto alle 19:14); da più di 153 caselle può non arrivare | **corretto nella F6.7** (D40 a) in `u6/actor.lua` (`actor_update_all`, `actor_walk_in`, la memoria svuotata a ogni caricamento da `load_game` in `u6/init.lua`) e `actors/actor.cpp` (`Actor::walk_in_to_schedule`; `WalkInPathFinder`, che gira attorno agli altri personaggi e, in un passaggio stretto, ne cerca un'altra strada o fa scambiare il posto): Ariana compare alle 19:01 a otto caselle e verso le 19:25 è al suo posto, anche dopo un caricamento. Cammina una casella al minuto (nell'originale fino a tre) e compare più vicino. I tre difetti dei collaudi (Ariana dopo un caricamento, il personaggio fermo negli stili con la finestra grande, due personaggi faccia a faccia in una porta) sono corretti (`mappa/studio/_lavoro/f6/prove/f67/fix-motore/LEGGIMI.txt`). |
| Il vento sotto terra si leggeva dal salvataggio com'era: un salvataggio dell'originale con un vento qualunque mostrava «Vento:N» nei sotterranei fino al cambio di vento | **calmo**: l'originale lo calma al caricamento e salva 0xff | **corretto nella F6.7** in `core/weather.cpp` (`Weather::load`): calmo con la compagnia ai livelli 1-4; nella Terra dei Gargoyle (livello 5) il vento resta, come in Nuvie. Provato col byte a 0 e a 2 (`mappa/studio/_lavoro/f6/prove/f67/m1/LEGGIMI.txt`, punto 8). |
| Nuvie salvava il vento con Est e Sud scambiati: `Weather::save_wind` indicizza per `NuvieDir` (N, E, S, O…) una tabella scritta in un altro ordine, mentre `load_wind` legge il byte nell'ordine di OBJLIST (N, NE, E, SE, S…). Si salvava col vento da Est e si ricaricava col vento da Sud, e viceversa; chi naviga cambiava vento a ogni salvataggio (audit del 15/12/2026, rilievo 3 del motore; `misc/live_state.cpp` lo sapeva e per `vivo.json` usava la codifica giusta) | non c'è: il salvataggio rilegge il vento salvato | **corretto nell'onda 1** (15/12/2026) in `core/weather.cpp` (`Weather::save_wind`): la seconda e la terza voce della tabella scambiate; `load_wind` era già giusto. Prova nel resoconto dell'onda 1 (`audit-2026-12-15/onda1/motore.md`, fuori dal progetto). |
| Ctrl+Q durante l'introduzione o nel menu iniziale faceva cadere ScummVM (segmentation fault): `Events::quitDialog` usa la finestra della mappa, che prima di «Riprendi il viaggio» o della creazione del personaggio non esiste ancora (difetto di Nuvie, trovato nelle prove dell'onda 1 del 15/12/2026) | non c'è | **corretto nell'onda 1** in `core/events.cpp` (`Events::quitDialog`): senza la finestra della mappa chiede l'uscita a ScummVM (`quitGame`). Dal menu iniziale ScummVM si chiude con codice 0; durante una scena la richiesta si perde e la scena prosegue, come già annotato dall'audit («Da guardare a schermo»), ma senza cadere. |
| L'aiuto dei tasti (H) mostrava «Gi▯» (il carattere Mac della finestra non ha la ù), «Home» ed «End» in inglese e un solo tasto per comando, a volte la freccia e a volte il tastierino (prova P-M9) | non c'è | **corretto nella F6.7** (D47 a) in `keybinding/keys.cpp` (`buildKeyHelp`): tutti i tasti di ogni comando, i nomi dei tasti dalla tabella della traduzione (`u6it_gui.tab`, contesto `gui/tasto`: Inizio, Fine, PagSu, PagGiù…) e le vocali accentate scritte con l'apostrofo, come la È del glossario: «Giu', KP2 - Cammina verso sud». Come la finestra di testo, la correzione valeva anche per Martian Dreams e Savage Empire: **dalla F6.8 solo in Ultima VI**, e negli altri due giochi tornano le righe di Nuvie |
| Maiuscole premuto da solo era un tasto sbagliato: diceva «cosa?» e interrompeva un comando che aspettava una direzione o un bersaglio («Guarda-cosa?») | un modificatore da solo non è un tasto | **corretto nella F6.7** in `keybinding/keys.cpp` (`KeyBinder::HandleEvent`: nessun modificatore da solo è un tasto sbagliato, prima lo erano solo Alt e Ctrl). Trovato e provato dalla correzione del motore dopo i collaudi (`mappa/studio/_lavoro/f6/prove/f67/fix-motore/schermate/maiuscole_prima_dopo.png`). Dalla F6.8 solo in Ultima VI: negli altri giochi di Nuvie torna la condizione di Nuvie, Alt e Ctrl |
| Nello stile nuovo la pergamena dei messaggi restava in parte in inglese («Look-what?», «Use-», «Done», «Break off combat!», «Read the map:»): `MsgScrollNewUI::display_string` spostava gli a capo finali di ogni testo in testa al testo dopo prima che la stringa fosse tradotta, e la chiave della tabella non coincideva più (F6.7, lavoro della carta) | non c'è: l'originale ha una sola interfaccia | **corretto nella F6.8** (14/10/2026) in `gui/widgets/msg_scroll_new_ui.cpp` (la stringa si traduce intera appena arriva, poi si spostano gli a capo) e `gui/widgets/msg_scroll.cpp` e `.h` (`MsgScroll::display_translated_string`, che la mostra senza tradurla di nuovo); nessuna voce nuova. Ora «Guarda-cosa?», «Usa-», «Fatto», «Cessate la lotta!», «Leggi la carta:»; lo stile originale resta identico pixel per pixel (`mappa/studio/_lavoro/f6/prove/f68/motore-a/LEGGIMI.txt`, punto 3; `f68/col-scummvm/LEGGIMI.txt`, esito 4). |

## Segnalati dalla ricerca per il diario (F4, 24/09/2026)

Emersi leggendo per intero dialoghi e motore per il catalogo di missioni e traguardi
(`mappa/ricerca/revisione.md`, 36 voci con fonte e valutazione). Da correggere in una
prossima fase; quelli verificati sui listati:

| Difetto | Dove | Stato |
|---|---|---|
| Nella colletta di gruppo il totale diventa 400 monete qualunque sia il prezzo (codice copiato dai guaritori) | A053 Peer :222, A072 Trebor :225, A068 Michelle :287 | **corretto** in F5.7 (`mod/converse/A053_Peer.u6s`, `A072_Trebor.u6s`, `A068_Michelle.u6s`): il totale riparte dal prezzo (tabella dell'atto, come Arty; 300 per il cesto). Provato in ScummVM: scialuppa di Trebor 5 + 15 = 20, di Peer 5 + 25 = 30, cesto di Michelle 100 + 30 + 170 = 300; l'originale prendeva a Dupre tutte le sue 30 monete invece di 15 |
| La cura del veleno controlla le ferite (`WOUNDED`) invece dell'avvelenamento | A081 Tobatha :218, 230, 271 | **corretto** in F5.7 (`mod/converse/A081_Tobatha.u6s`): `POISONED`, come Tiberius, Tara e Stephanie. Provato in ScummVM con l'Avatar avvelenato e illeso e Dupre ferito: elenca solo l'Avatar, prende 10 monete e toglie il veleno |
| Chiede il nome ma stampa `$0` senza averlo assegnato | B077 Farmer Nash :24-27 | **corretto** in F5.7 (`mod/converse/B077_Farmer_Nash.u6s`): la risposta (variabile 35) va in `$0`, come fa Farmer Krill. Provato in ScummVM: «Essere onorato dalla vostra visita, Pippo.» |
| Il bit "conosciuto" non si accende mai: il nome non compare | B002 Mortude, B064 Finn | aperto, innocuo. **F6** (D34, 8/10/2026): **Finn è voluto**: al nome risponde «Sono Lord British. Ma non ditelo a nessuno» (`src/converse/B064_Finn.u6s:14-17`) e nessun altro listato lo nomina, quindi il nome «Finn» non deve comparire; resta com'è. **Mortude è da correggere** nella F6 (F6.5, nella build dei difetti): accendere il bit 0 alla chiave del nome, dove si presenta («Mortude the Ropemaker», `src/converse/B002_Mortude.u6s:14-16`). Gilron ed «ed» (B023, B026), che non accendono il bit 0 ma il nome non lo dicono mai, restano come sono; Artegal (B024) prende il nome con il suo filo nella F6.4 (`mappa/studio/_lavoro/f6/fili.md`, §10, punto 3). **Fatto nella F6.4** (9/10/2026): alle parole «laze,colo,dove» Artegal dice il proprio nome e accende il bit 0 (`mod/converse/B024_Artegal.u6s:45`), e da allora sullo schermo è «Parla-Artegal» (vedi «Corretti in F6.4»). **Mortude corretto nella F6.5** (9/10/2026, D34 a): il bit 0 si accende alla chiave del nome (`mod/converse/B002_Mortude.u6s:22`); provato in ScummVM, poi «Talk-Mortude» e il flag 101 a 0x01 (vedi «Corretti in F6.5») |
| La vendita della lana guarda solo il primo membro della compagnia | A095 Charlotte :139-146 | da confermare. **Confermato** (F6, 8/10/2026): il ciclo `L004` (`src/converse/A095_Charlotte.u6s:132-152`) guarda il membro 0 e non torna mai indietro, quindi se la lana la porta un compagno Charlotte risponde «non vedo lana!» (`mappa/studio/_lavoro/f6/botteghe.md`, §7.2, punto 2). **Da correggere** nella F6 (D33, F6.5): il ciclo guarderà tutti i membri. **Corretto nella F6.5** (9/10/2026): il ciclo torna sull'`IF` che guarda il membro finché ci sono membri (`mod/converse/A095_Charlotte.u6s:148-160`); provato in ScummVM con la lana di un compagno, dell'ultimo membro e in una borsa (vedi «Corretti in F6.5») |
| Anya chiede una magia per ridare l'udito a Matt, ma il filo non ha seguito (come Quenton prima della mod) | A015 Anya :54-61, 152-164 | quest incompiuta. **Corretta in F6** (F6.1, 8/10/2026): è la missione «Il silenzio di Matt», nei listati `mod/converse/A015_Anya.u6s`, `A026_Tiberius.u6s`, `A011_Kenneth.u6s`, `A013_Ariana.u6s` e `A014_Matt.u6s`, provata in ScummVM. Vedi «Corretti in F6.1», in fondo |
| Consegna di una chiave con `GIVE` senza controllare di averla | B044 Papà :128 | **corretto** in F5.7 (`mod/converse/B044_Papa.u6s`): al primo pesce controlla `HASOBJ` come per *chiave*; senza chiave ringrazia, dice che la chiave è sparita e non ne crea una (in ScummVM il `GIVE` la creava dal nulla). Provato in ScummVM nei due casi |

Corretti durante F4 (difetti della traduzione, non dell'originale): nel libro di magia
l'incantesimo Trappola compariva come «ppol» (il nome è la coda di «Detect Trap»: ora
«Rivela Trap»); la prima riga del finale non era stata estratta (preceduta da una tabella
invece che da un NUL: ora in `EXTRA_STRINGS` di `tools/u6it.py`).

## Segnalati in F5.6 (7/10/2026), corretti in F5.7

- **Beh Lem con la compagnia piena** (`src/converse/B065_Beh_Lem.u6s`): quando la compagnia
  ha otto membri, un compagno che non sia Dupre, Shamino o Iolo annuncia «tornerò in
  superficie…» ma resta nella compagnia, e Beh Lem risponde che non può unirsi. Era un difetto
  del listato: il `LEAVE` stava dentro l'`IF` dei tre compagni storici, dopo il `JUMP`, e non
  veniva mai eseguito (l'unico `IF` annidato dei 200 listati). **Corretto** in
  `mod/converse/B065_Beh_Lem.u6s`: l'`IF` dei tre si chiude subito, poi `SETNAME` e `LEAVE` (se
  fallisce, per esempio in nave, si prova il compagno prima, come voleva il codice). Provato in
  ScummVM con Sentri, Julia, Katrina e Jaana: Jaana annuncia il ritorno in superficie,
  esce dalla compagnia e Beh Lem si unisce. L'indizio di «Cosa fare adesso» che consiglia di
  congedare prima qualcuno non è più necessario.
- **Tre pagnotte da Cullen** (osservato dal motore della F5.6): era il listato
  (`src/converse/A025_Cullen.u6s`, L004-L011), con quattro difetti nello stesso ciclo d'acquisto.
  Il ciclo si fermava a N - 1 pezzi (unico fra le botteghe: le altre si fermano a N) e, chiedendone
  uno, non si fermava più finché bastavano oro e forze: nell'originale, chiedendo una
  pagnotta con 100 monete Cullen ne ha vendute 17. I controlli di oro e peso moltiplicavano per i
  pezzi già comprati mentre il ciclo toglie l'oro un pezzo alla volta (con 65 monete solo 11
  pagnotte da 3). Il pane «in omaggio» oltre la dozzina non arrivava mai (`LAND` nel posto
  sbagliato). E «qualcos'altro? sì» passava la compera al compagno dopo (L004 rifà dell'attore un
  indice). **Corretto** in `mod/converse/A025_Cullen.u6s`; provato in ScummVM: 3, poi 1,
  poi 12 pagnotte dallo stesso compratore danno 3 + 1 + 12 + 1 in omaggio = 17 pagnotte per 48 monete.

## Segnalati dalle ricerche della F6 (8/10/2026)

Trovati dalle cinque ricerche della F6 (`mappa/studio/_lavoro/f6/`, qui sotto `f6/`) e registrati nel lotto zero
(F6.0), come chiede `mappa/studio/PROGETTO_F6.md` (§3.7). Le decisioni D31-D34 sono state prese
l'8/10/2026 (tutte le consigliate): ciò che va corretto si fa nella F6.5. Dalle prove delle
consegne e della resurrezione, fatte lo stesso giorno nella F6.0b,
sono nate due domande nuove, D52 (la qualità degli oggetti in ScummVM) e D53 (chi
paga la resurrezione), decise la sera stessa con la consigliata (a): si correggono nella F6.5.

| Difetto | Dove | Stato |
|---|---|---|
| **Consegne che non prendono l'oggetto da una borsa.** Il dialogo cerca l'oggetto in tutta la compagnia (`OBJINPARTY`, che lo trova anche in una borsa), lo «prende» dal portatore con `GIVE` e dà il premio. Nell'originale `GIVE` non prende da una borsa: se l'oggetto sta lì, il premio arriva e l'oggetto resta. Le restituzioni delle rune della F6.1 prendono con `DELETE` dal portatore e riescono anche da una borsa (vedi «Corretti in F6.1»). In ScummVM la consegna riesce: `GIVE` prende anche dalle borse, e crea l'oggetto anche se chi lo dà non l'ha (`scummvm-it/engines/ultima/nuvie/core/converse_interpret.cpp:703-720`) | Sandy, l'uovo di drago, premio il passo della torta (`mod/converse/A075_Sandy.u6s:27`); Ephemerides, la lente gargoyle, premio la promessa di farne la copia concava (`mod/converse/A035_Ephemerides.u6s:146`); Pridgarm, la chiave della cella, +7 di karma (`src/converse/A061_Pridgarm.u6s:26-29`); Homer, il mantello di tempesta, +10 di karma (`src/converse/B017_Homer.u6s:185-186`); Morchella, lo scudo magico, premio un pezzo della mappa dei pirati (oggetto 405; `src/converse/B057_Morchella.u6s:90-92`) | **Difettose tutte e cinque nell'originale**, con l'oggetto in una borsa. Sandy accende il bit 2 ed Ephemerides il bit 7, e l'oggetto resta nella borsa. Pridgarm dà +7 di karma e spegne il suo bit 2, e la chiave resta. Homer dà +10, e il mantello resta. Morchella consegna il pezzo di mappa 405 e lascia lo scudo, che si può poi consegnare altrove. **Da correggere** nella F6.5 (D31). Nell'originale `DELETE` dal portatore toglie da una borsa, anche annidata, pure un oggetto che non si impila. Quindi la correzione è `DELETE`, controllo e `NEW`, per Sandy, Ephemerides, Homer e Morchella, che consegnano oggetti con qualità 0. **Pridgarm** consegna la chiave 64 con qualità 11. L'originale confronta la qualità in `DELETE`, in `OBJINPARTY` e anche in `GIVE`, ScummVM no (vedi «Bug del motore»). In ScummVM la forma `DELETE` per lui riesce solo correggendo il motore (D52 a, decisa per la F6.5; *fatto*: il motore è corretto, vedi «Bug del motore»). Già oggi il suo `GIVE` originale in ScummVM toglie al portatore la prima chiave 64 che trova (`converse_interpret.cpp:703-720`; `actors/actor.cpp:846`), e dalla F6.1 è provato (prove sg1 e sg2). **Shubin e Papà non entrano** nella correzione: prendono già con `DELETE` dal portatore (`mod/converse/B054_Shubin.u6s:112`, `mod/converse/B044_Papa.u6s:124`). Shubin è provato col suo listato; Papà per analogia (stesso codice, il pesce non si impila), da confermare nel collaudo della F6.5. **Corrette nella F6.5** (9/10/2026, D31 a): tutte e cinque con `DELETE` dal portatore, un controllo e `NEW` al personaggio, e il premio solo dopo; provate in ScummVM con l'oggetto nello zaino, in una borsa, in una borsa dentro una borsa, indossato o impugnato (vedi «Corretti in F6.5»). Papà col pesce in una borsa è confermato in ScummVM (`mappa/studio/_lavoro/f6/prove/f65/motore/LEGGIMI.txt` §3) |
| **La resurrezione è gratis per chi ha l'oro.** I sei guaritori chiedono «un'offerta di 400 monete»: se chi porta il corpo le ha (350 da Stephanie) saltano alla resurrezione senza togliere niente; paga solo chi non le ha, con la colletta di tutta la compagnia | Tiberius `src/converse/A026_Tiberius.u6s:317-325` → `386-396`; Dargoth (A037), Tara (A065), Tobatha (A081, anche in `mod/`), Dezana (A087), Stephanie (B049) (`f6/botteghe.md`, §7.2, punto 1) | **Gratis anche nell'originale** (P-B5): con il corpo di Shamino nella borsa di Dupre, Tiberius lo resuscita. Con 400 monete al portatore, sciolte (B1) o nella borsa (B4), l'oro resta tutto. Basta anche l'oro dentro il corpo: con 30 monete al portatore e 400 nel corpo, la resurrezione è gratis e le monete tornano al risorto (B5). Con meno di 400 al portatore la colletta toglie 400 monete esatte, anche dalle borse (B2); ma conta e toglie anche l'oro che il morto ha nel corpo, quindi in parte paga lui (d3 e d4). Con meno di 400 in tutta la compagnia, «Siete a corto di 355 monete», e nulla cambia (B3). `RESURRECT` non tocca l'oro (`converse_interpret.cpp:744-770`), e toglie il corpo anche da una borsa. **Da correggere** (D32, F6.5): 400 monete (350 da Stephanie) tolte a chi porta il corpo, nei sei guaritori. `DELETE` prende le pile d'oro nell'ordine dell'inventario, e il corpo raccolto sta in testa (prove sd1 e sd5). Così, nel caso normale, paga per primo il morto, come già fa la colletta. Se andava bene così o se si pagava dopo la resurrezione lo chiedeva la D53 (`mappa/studio/PROGETTO_F6.md`, §7, gruppo F): decisa con la (a), si paga prima di `RESURRECT`. Gli altri cinque guaritori non sono provati uno per uno: hanno lo stesso schema. **Corretta nella F6.5** (9/10/2026, D32 a e D53 a): nei sei guaritori le 400 monete (350) si tolgono al portatore prima di `RESURRECT`; provata in ScummVM, tutti e sei (vedi «Corretti in F6.5») |
| **Elad paga anche il mantra sbagliato**: qualunque risposta diversa da «bye» dà 5 monete; solo «ahm» accende il bit 6, le altre tolgono 5 di karma | B013 Elad :156-167 (`f6/botteghe.md`, §7.2, punto 3) | **innocuo, forse voluto**: il karma punisce la risposta sbagliata. Nessuna modifica. Il passo `mantra_elad/risposta` del catalogo usa il bit 7, che si accende nei due casi: giusto così |
| **Il prezzo che Dr Cat paga per il libro dei giochi da tavolo dipende dal peso**: le monete che chi glielo dà può ancora portare, arrotondate alla decina, al più 200; sotto 50 lo rifiuta | B011 Dr Cat :592-620 (`f6/botteghe.md`, §2.3 e §7.2, punto 4) | **scarto possibile dall'originale** (P-B3). In ScummVM la portata (`CANCARRY`, `WEIGHT`) è una ricostruzione, con un FIXME (`converse_interpret.cpp:969-983`): è l'unico prezzo dei dialoghi che può scostarsi dall'originale. Non è un difetto del listato. **Provato nella F6.6** (P-B3, 9/10/2026; vedi «Le botteghe (F6.6)», in fondo): senza monete addosso il prezzo è quello dell'originale (200 col solo libro, 140 con 43 libri in più); con molte monete addosso l'originale paga 10 monete in più (150 contro 140 con 4295 monete, 110 contro 100 con 4335). Resta com'è: non è del listato, e conta solo per chi vende carico quasi al limite |

## Corretti in F5.7 (7/10/2026)

| Difetto | Dove | Correzione e prova |
|---|---|---|
| L'uovo di drago si consegna all'infinito, +5 di karma ogni volta, se lo porta un compagno: Shubin lo cerca in tutta la compagnia (`OBJINPARTY`) ma lo toglie all'Avatar | B054 Shubin :91-95 (`critica_meccaniche.md`, L3; `revisione.md`, voce 12) | `mod/converse/B054_Shubin.u6s`: lo toglie al portatore restituito da `OBJINPARTY` (regola 5 del §6.1 di `PROGETTO_F5.md`, come Papà con il pesce e Mole con la pala). **F6**, per decisione dell'utente (7/10/2026; `mappa/studio/PROGETTO_F5.md`, «Stato» del §7): il karma arriva **una volta sola**, non più +5 per ognuna delle dieci uova di Destard. Alla prima consegna Shubin accende il proprio bit 1 (libero in tutti i listati di `src/` e `mod/`, nel catalogo, in `traguardi_nuovi.json` e nel Lua; usa solo lo 0, nome, e il 7, panini); poi, con un uovo nella compagnia, non lo prende e non dà karma: grazie a voi ha già quello che gli serve per la Sfogliata di Magincia, l'uovo conviene tenerlo. Senza uovo resta «non prendete in giro il vecchio Shubin». Il bit fa scattare da solo il passo `torta/shubin` della Mappa. Provato in ScummVM con l'uovo a Shamino e con le uova all'Avatar e a Iolo: alla prima consegna l'uovo sparisce dal portatore, karma +5 una volta (75→80), flag di Shubin 0x02 nel salvataggio; alla seconda richiesta, anche dopo aver ricaricato, la battuta nuova (à e ù giuste, a capo dopo l'attesa), l'uovo di Iolo resta e il karma no; senza uovo, a «sì» come a «no», il «non prendete in giro». Il cronista, su una copia del sito, segna il passo appena il bit si accende |
| Regalando la pala a Mole, la ricompensa di Glen non si sente più: Mole accende anche il bit 6 di Glen | B079 Mole :125-135, B047 Glen :10 (`revisione.md`, voce 22; proposta 14 di `PROGETTO_F5.md`) | `mod/converse/B079_Mole.u6s` non accende più il bit 6 di Glen; `mod/converse/B047_Glen.u6s`, se la pala c'è stata, prima ringrazia («Dunque siete voi ad aver regalato una pala a Mole…»), poi il discorso della ricompensa (a parole: gli averi del mago si potevano già prendere). Catalogo: passo `becchini/ricompensa` (bit 6 di Glen e bit 7 di Mole). Provato in ScummVM: dopo la pala Mole 0xfc, Glen 0x3c; Glen ringrazia e ricompensa, poi 0x7c, e alla visita dopo saluta come sempre |

Note dalle prove della F5.7:

- **Lingua gargoyle nel salvataggio dell'originale**: l'originale la tiene in OBJLIST a **0x1c4f** (usando il
  vocabolario gargoyle passa da 0 a 1; con 0x1c4f = 1 Beh Lem e Farmer Nash parlano), non a 0x1c5f
  come Nuvie (`OBJLIST_OFFSET_U6_GARGISH_LANG`). ScummVM è coerente con i suoi salvataggi.
  Dalla F6.0b (8/10/2026) ScummVM, quando carica il salvataggio dallo slot «Salvataggio
  Originale», legge il byte a 0x1c4f e lo copia a 0x1c5f (`save/obj_list.h:50`,
  `save/save_game.cpp:262-266`, dalla F6.8 `:263-267`): con 0x1c4f = 1 Beh Lem parla scorrevole anche in ScummVM.
- Nel salvataggio dell'originale l'inventario di un attore sta nel blocco `OBJBLK` della sua casella, subito prima degli
  oggetti sulla mappa di quella casella: per spostare la compagnia in un salvataggio di prova
  bisogna spostare anche i suoi oggetti (altrimenti arriva a mani vuote).

## Corretti in F6.1 (8/10/2026)

Due fili che l'originale lascia a metà, chiusi con i dialoghi della mod (`mappa/studio/PROGETTO_F6.md`, §3.1 e
§3.2; decisioni D4-D11, tutte con la consigliata). Ogni listato spiega le sue modifiche nel commento in testa. Le
prove sono in ScummVM, con i salvataggi del banco di prova, e gli esiti letti
nel `vivo.json` (`mappa/studio/_lavoro/f6/prove/f61/`, `LEGGIMI.txt` delle cartelle
`col-scummvm`, `fix-dialoghi`, `fix-sito`).

| Difetto | Dove | Correzione e prova |
|---|---|---|
| **La missione incompiuta di Anya.** Anya desidera che il marito Matt, sordomuto da un incidente d'infanzia, senta suonare almeno una volta la figlia Ariana, e spera che l'Avatar conosca una magia; al «sì» ringrazia, e il filo finisce lì (era tra i «Segnalati dalla ricerca per il diario») | A015 Anya :46-61, 152-164 | **corretta**: è la missione «Il silenzio di Matt». Anya manda da Tiberius, che nessun incantesimo ridà ciò che si è perso da bambini ma ha visto Matt battere il piede al tamburo di un trovatore; Kenneth svela il segreto del bardo, le mani sulla cassa del clavicembalo; Ariana trova il coraggio e, alla taverna fra le 19 e le 21, suona 'Pietre' con le mani del padre sulla cassa. +5 di karma alla scena e +5 dai grazie di Anya, una volta ciascuno, e una torta (tenuta da parte se l'Avatar non la può portare). Dopo la scena Matt ringrazia a gesti ed è «conosciuto» anche senza Dupre. Listati `mod/converse/A015_Anya.u6s`, `A026_Tiberius.u6s`, `A011_Kenneth.u6s`, `A013_Ariana.u6s`, `A014_Matt.u6s`. Provata in ScummVM, con «papà» scritto con l'accento, il clic su «Ariana» evidenziata e un salvataggio a metà. Un difetto di Nuvie e non del dialogo: aspettando Ariana in taverna con il suo posto sullo schermo, lei non arrivava finché quel posto non usciva dalla finestra della mappa (corretto con le agende della F6.7: sopra, «Bug del motore»). Nel sito, la missione `silenzio_matt` e i traguardi «Musica nelle mani» e «Promessa mantenuta» |
| **Le rune prestate non tornano mai.** Whitsaber è sicuro che chi prende la Runa dell'Onore «farebbe la cosa onorevole e la restituirebbe dopo», e Ariana presta la Runa della Compassione come un tesoro; ma nessun dialogo la riprende, e la runa resta al giocatore. In più il traguardo «Le otto rune» chiedeva di averle tutte e otto insieme nello zaino, quindi chi ne riportava una non l'avrebbe mai avuto | A076 Whitsaber :61-66, 112-118; A013 Ariana :113-122 | **corretto**: a Whitsaber e ad Ariana si chiede «runa» o «restituire», e al «sì» la riprendono da chi la porta (`DELETE` dal portatore restituito da `OBJINPARTY`), controllano che non sia più nella compagnia e solo allora la tengono nel proprio zaino; la ripresta a richiesta, con il controllo del peso. +5 di karma alla prima restituzione riuscita di ciascuna runa, poi mai più. Whitsaber la tiene in casa, perché un dialogo non rimette oggetti sulla mappa: rimessa sul piedistallo dall'Avatar, torna la risposta originale. Listati `mod/converse/A076_Whitsaber.u6s` e `A013_Ariana.u6s`. `DELETE` toglie la runa anche da una borsa, anche annidata, quindi la consegna riesce senza la battuta «tiratela fuori dalla borsa» delle bozze. Provata in ScummVM con le rune nelle borse di Dupre e di Iolo e negli zaini dei compagni. Nel sito la missione `rune_restituite` e i traguardi «Parola d'onore» e «In buone mani»; «Le otto rune», «Metà del cammino», «La prima runa» e il passo `otto_rune` contano le rune avute almeno una volta (`mappa/cronista.py`, `RUNE_DAI_FLAG`) |

## Corretti in F6.2 (9/10/2026)

Due incoerenze dell'originale chiuse dalle reazioni del lotto R1, «il mondo si accorge di te»
(`mappa/studio/PROGETTO_F6.md`, §3.3; decisioni D12-D19, tutte con la consigliata). Ogni listato spiega le sue
modifiche nel commento in testa. Le prove sono in ScummVM, con i salvataggi del banco di prova
(`mappa/studio/_lavoro/f6/prove/f62/`, `LEGGIMI.txt` delle cartelle `dialoghi`, `col-scummvm`,
`fix-dialoghi`).

| Difetto | Dove | Correzione e prova |
|---|---|---|
| **Aganar crede vivo Beyvin, che è morto.** Ad Aganar la Runa dell'Onestà l'ha affidata a Beyvin, che «vive con Penumbra» e che lui «non vede in giro da un po'»; Penumbra invece lo sa sepolto nelle catacombe sotto Moonglow, con la runa | A039 Aganar :58, :66, :70; A041 Penumbra :43, :57 (`mod/converse/A041_Penumbra.u6s:54`, `68`); `traduzione/dialoghi.po:10011`, `10407`, `10442` | **corretto** (D18 a): con la Runa dell'Onestà nella compagnia, anche in una borsa, Aganar la riconosce e capisce che Beyvin è morto (reazione R31, bit 1 di Aganar, una volta sola). Da allora «runa», «penumbra» e «beyvin» hanno una risposta al passato. La runa sta fra le ossa di Beyvin, quindi chi la porta ne ha già trovato la tomba: nessuno spoiler. Listato `mod/converse/A039_Aganar.u6s`. Provato in ScummVM con la runa nella borsa di Dupre: R31 al primo incontro, le tre risposte al passato, e alla visita dopo nessuna reazione |
| **Nystul sollecita una consegna già fatta.** Dopo il primo incontro Nystul chiede sempre «Avete già portato il libro a Mariah, al Lycaeum?», anche quando Mariah l'ha già esaminato | A006 Nystul :64-66 (`traduzione/dialoghi.po:1579`); A033 Mariah :85-86 (il bit 7 di Mariah: il libro esaminato) | **corretto** (D13 a): col bit 7 di Mariah acceso, Nystul dice invece che Mariah gli ha fatto sapere del libro, e lo ripete a ogni visita, con la frase finale dell'originale (reazione R07). Listato `mod/converse/A006_Nystul.u6s`. Provato in ScummVM: due visite, due volte la battuta nuova; senza il libro, il sollecito di sempre |

Le altre diciassette reazioni non correggono difetti: aggiungono battute dove l'originale tace. Sono elencate in
`tools/README.md` («Correzioni») e in `mappa/studio/PROGETTO_F6.md` §3.3.

Segnalati dalla F6.2, **decisi** il 9/10/2026: si correggono come le altre varianti dopo la reazione, nella F6.4
(`mappa/studio/PROGETTO_F6.md` §7, nota in testa; `mappa/studio/_lavoro/f6/prove/f62/fix-dialoghi/LEGGIMI.txt`,
«Aperti»). Chi trova la Runa della Giustizia senza patteggiare con Boskin sente, già nell'originale, parlare della
runa come se fosse ancora nascosta. Dopo la reazione R14 le risposte di Boskin a «runa» lo sanno; restano invece così:

- Boskin: «andare» porta alla domanda sul patto (`mod/converse/A060_Boskin.u6s:93-96`, `L003` a `:136-159`), e al
  «sì» rivela il nascondiglio; «bugia» porta all'altra domanda (`:81-92`, `L002` a `:118-135`);
- Lenora: a «liberare» chiude con «Meglio che resti perduta» (`mod/converse/A059_Lenora.u6s:79-85`).

**Corretti nella F6.4** (9/10/2026): vedi «Corretti in F6.4», qui sotto. Le righe citate qui sopra sono quelle della F6.2; oggi i rami stanno a `A060_Boskin.u6s:84-94` e `:102-110`, e a `A059_Lenora.u6s:81-84`.

## Corretti in F6.3 (9/10/2026)

Un'incoerenza nata dalla missione di Quenton completata nella F3, chiusa dalle reazioni del lotto R2 («il mondo si
accorge di te», `mappa/studio/PROGETTO_F6.md` §3.3; decisioni D12-D19, tutte con la consigliata). Poi un difetto della
traduzione, nel builder, e un difetto del sito. Le prove
sono in ScummVM, con i salvataggi del banco di prova (`mappa/studio/_lavoro/f6/prove/f63/`, `LEGGIMI.txt` delle
cartelle `dialoghi`, `cronista`, `fix-dialoghi`, `fix-cronista`; `f62/col-scummvm/f63/LEGGIMI.txt`).

| Difetto | Dove | Correzione e prova |
|---|---|---|
| **Skara Brae non sa chi ha ucciso Quenton.** Dalla F3 il fantasma di Quenton rivela l'assassino, Michael, che accusato attacca, e poi trova pace (vedi «Quest incompiuta: l'omicidio di Quenton»). Ma il paese continuava a parlare come prima. Trenton e Stivius davano la colpa ai gargoyle, Marta voleva lasciare la locanda infestata, Marney trovava Michael «un uomo molto bello» e non capiva perché le bestie avessero ucciso suo padre | A082 Trenton :106-111; A084 Stivius :50-54; A085 Marta :63-66; A089 Marney :105-113, :144-146; e Gideon (A083) e Yorl (A086); le condizioni sono il bit 5 di Quenton (`mod/converse/A091_Quenton.u6s:125`) e il bit 5 di Michael (`mod/converse/A090_Michael.u6s:133`) | **corretto** (D12 a, D18 a allargata). Col fantasma in pace, Marney, Marta e Gideon ne parlano una volta (R18, R19, R20). Con Michael affrontato, vivo o morto, lo fanno Yorl, Trenton e Stivius (R21, R22, R23). Da allora 15 risposte che smentirebbero la reazione hanno una variante dietro lo stesso bit (`mappa/studio/PROGETTO_F6.md` §3.3). Listati `mod/converse/A082_Trenton.u6s`, `A083_Gideon.u6s`, `A084_Stivius.u6s`, `A085_Marta.u6s`, `A086_Yorl.u6s`, `A089_Marney.u6s`. Provato in ScummVM: con la verità rivelata ma Michael non affrontato, nessuna reazione e le risposte originali; dopo, ogni reazione una volta sola, alla prima visita o al ritorno, e le 15 varianti |
| **La «r» al posto della virgoletta della zingara** (difetto della traduzione). Nella creazione del personaggio la domanda del drago finiva con «...gli lasciate il vanto?r» e il congedo diceva «nobile Rinaldo,r intona la zingara». L'originale inglese è giusto | `traduzione/narrazione.po`; `tools/u6it.py` | **corretto** nel builder. Il testo della narrazione è diviso in frammenti, e il `%c` della virgoletta finiva nel frammento accanto. Ora ogni codice % resta nel frammento che lo ha nell'originale, e la build si ferma, dicendo quale tratto non entra, se il testo che lo precede non ci sta (i casi in `tools/test_build.py`; la regola in `tools/README.md`, «Narrazione»). Il congedo dice «si apre ai vostri piedi» invece di «si apre sotto i vostri passi», per far entrare «nobile %s,%c» nel primo frammento (`traduzione/scummvm.po:2421`, `scummvm_extra.po:78`). Provato in ScummVM: «...gli lasciate il vanto?"» e il congedo fino a «nobile Collaudo," intona la zingara.» |
| **I salvataggi nei sotterranei non avevano luogo** nell'indice dei salvataggi del sito | `mappa/salvataggi.py` | **corretto**: sotto terra il luogo è l'ingresso di `mappa/web/dati/ingressi.json` da cui si arriva a piedi con meno passi, sul terreno del gioco, con scale a pioli e buche (classe `Sotterranei`). Lo stesso calcolo rifà esattamente i campi `fondo` e `rete` dei 24 ingressi. Provato con due salvataggi nelle Fogne di Britain: «Fogne di Britain». Restano senza nome le caselle che nessun ingresso raggiunge |

Note dalle prove della F6.3:

- **Lo slot 201 del fuoco fatuo**: il dialogo del
  fuoco fatuo accende il bit 0 del byte fisso 201 (`src/converse/B102_Wisp.u6s:12`). Gli attori temporanei
  partono dallo slot 203 (il fuoco fatuo della prova era il 204; nell'originale dal 224), quindi il 201 non è mai
  un attore temporaneo, e il bit resta: dopo che i fuochi fatui se ne vanno, dopo un salvataggio, un caricamento e una
  nuova schiusa. Per questo la reazione R26 di Shamino si è potuta scrivere.
- Nel builder anche i messaggi d'errore della narrazione sono stati corretti dopo il collaudo: con un segnaposto
  spostato davano lunghezze del testo intero contro la capienza totale, che si contraddicevano. Ora contano solo il tratto che non entra.
- La seconda parte del congedo della zingara era diversa in ScummVM (`traduzione/scummvm_extra.po:83`: «Con un sorriso
  misterioso, ti porge la fiasca dai liquidi scintillanti. "Bevete di queste acque...»), mentre `traduzione/narrazione.po`, accorciato per
  la capienza, dice «Con un sorriso arcano, ti porge la fiasca di liquidi scintillanti. "Bevete queste acque...».
  Allinearla è solo coerenza: da decidere (`mappa/studio/PROGETTO_F6.md` §5.0). **Allineata** il 9/10/2026, per decisione
  dell'utente (`mappa/studio/PROGETTO_F6.md` §7): «Con un sorriso arcano, ti porge la fiasca di liquidi scintillanti.
  "Bevete queste acque...» anche in `traduzione/scummvm.po:2559` e `scummvm_extra.po:83`; nel gioco dalla build vera
  della F6.4 (`build/ul6/u6it_cut.tab`).

Le altre dodici reazioni della F6.3 (i compagni, Chuckles) non correggono difetti: aggiungono battute dove l'originale
tace. Sono elencate in `tools/README.md` («Correzioni») e in `mappa/studio/PROGETTO_F6.md` §3.3.

## Corretti in F6.4 (9/10/2026)

Sei fili che l'originale lascia a metà, chiusi con i dialoghi della mod (`mappa/studio/PROGETTO_F6.md` §3.4; decisioni
D20-D27, tutte con la consigliata), e i rami di Boskin e Lenora rimasti dalla F6.2 (decisione del 9/10/2026). Ogni
listato spiega le sue modifiche nel commento in testa. Il karma nuovo arriva una volta sola, dietro un bit che non si
spegne: 21 punti in tutto, più i 2 dell'obolo. Le prove sono in ScummVM, con i salvataggi del banco di prova, e
gli esiti letti nel `vivo.json` (`mappa/studio/_lavoro/f6/prove/f64/`,
`LEGGIMI.txt` delle cartelle `dialoghi-a`, `dialoghi-b`, `fix-dialoghi`, `fix-sito`;
`mappa/studio/_lavoro/f6/prove/f62/col-scummvm/f64/LEGGIMI.txt`).

| Difetto | Dove | Correzione e prova |
|---|---|---|
| **Lazeena e Artegal non si ritrovano.** Lazeena canta del suo Artagel, partito per il Santuario della Compassione e mai tornato; lui è Artegal, ferito in un letto di Cove, che dice solo lamenti, e nessun listato gli accende il bit 0, quindi sullo schermo resta «persona che dorme» | A019 Lazeena :33-43; B024 Artegal :1-6 (`src/converse/`) | **corretto** («La Colomba di Cove»). Alle parole nuove «laze,colo,dove» Artegal ha un attimo di lucidità: dice il proprio nome e manda a dire a Lazeena che è vivo (bit 0 e 1, `mod/converse/B024_Artegal.u6s:45-46`); poi un mormorio. Lazeena, alla parola «arte/arta», sente il racconto e canta una strofa di sollievo in rima: +5 e il bit 1, una volta (`mod/converse/A019_Lazeena.u6s:112-121`). Sasha, facoltativa, indica l'uomo coperto di cicatrici (`mod/converse/B027_Sasha.u6s:72`). Artegal soffre per le ferite, non per la febbre, che è di Gilron (`src/converse/B023_Gilron.u6s:3`). Provato in ScummVM («Parla-Artegal») |
| **Il Fabbricante gargoyle non ha conforto.** Ha perso la famiglia nei cataclismi e non crede che l'Avatar farà nulla; il Guaritore, il Cuoco e l'Armaiolo dicono che soffre, e l'Armaiolo che gli serve un viaggio alle catacombe dei tre principi. Ci va l'Avatar, ma l'incontro non arriva mai | B073 Goodscrafter :45-47; B074 Healer :74-92; B075 Weaponsmith :69-99; B076 Foodmaker :58-64 (`src/converse/`) | **corretto** («Troppo tardi?»). Con i bit 0 delle tre statue (189, 190, 191, che si accendono al congedo), alle parole nuove «cont,pass,dili,prin» o a «suff,no,help» l'Avatar gli racconta che cosa hanno insegnato, e lui torna al lavoro: +5 e il bit 1, una volta (`mod/converse/B073_Goodscrafter.u6s:156-167`). Dopo cambiano il saluto e sei risposte, e il Guaritore, l'Armaiolo e il Cuoco hanno una riga per lui (`B074_Healer.u6s:82`, `B075_Weaponsmith.u6s:79`, `B076_Foodmaker.u6s:66`). Provato in ScummVM |
| **Manrel «spera» che i fiori siano arrivati.** Affida all'Avatar i fiori per la tomba di Beyvin e poi non sa mai se sono stati posati | A040 Manrel :79-83, :108-113 (`src/converse/`) | **corretto** («I fiori per Beyvin», D22 a). Con dei fiori nella compagnia, uno qualunque dei mazzi del mondo, Manrel non chiede e non punisce; senza, chiede, e al «sì» ringrazia con +2, una volta, solo se nella compagnia c'è la Runa dell'Onestà, che sta fra le ossa di Beyvin (`mod/converse/A040_Manrel.u6s:129-154`); senza runa dice «Lo spero.». Il dialogo non nomina la runa. Provato in ScummVM |
| **Sylaina non sa che la carta di Nathaniel portava al tesoro.** Gli zingari le rubarono il medaglione col pezzo di carta nautica (è il pezzo 402 che Arturos vende all'Avatar); chi trova il tesoro di Hawkins non glielo può dire | B048 Sylaina :59-84 (`src/converse/`) | **corretto** («La carta di Nathaniel», D24 a). Col tesoro trovato (la tavola d'argento 389 nella compagnia o il bit 4 di Homer), alla parola «pirata/mappa/carta» o «tesoro» l'Avatar le dice la verità: +5, una volta, e la battuta nomina il trovatore Sionnach (`mod/converse/B048_Sylaina.u6s:132-140`); poi le può dare l'oro che vuole, pagato da lui, senza karma. Il mantello di tempesta 81 non basta come prova: ce ne sono altri due nel mondo (da far approvare, `mappa/studio/PROGETTO_F6.md` §5.0). Provato in ScummVM |
| **de Hugh vuole uccidere un «demone» che non lo è.** Vuole un esercito contro Sin'Vraal, un gargoyle fuggito dalla schiavitù che vive nel deserto; Koranada manda l'Avatar a vedere che cosa de Hugh crede sia il coraggio, e nessuno glielo racconta | B058 de Hugh :40-44; B060 Koranada :54-58 (`src/converse/`) | **corretto** («Il demone del deserto», D21 a). Con il bit 0 di Sin'Vraal (il nome chiesto), a «demone/uccidere/Sin'Vraal» l'Avatar racconta chi è, e de Hugh rinuncia alla caccia: +2, una volta (`mod/converse/B058_de_Hugh.u6s:125-126`); Koranada, a «coraggio», nota il cambiamento (`mod/converse/B060_Koranada.u6s:58-61`). Provato in ScummVM |
| **Karina crede a qualunque «sì».** Chiede notizie della sorella Penumbra e si rallegra a ogni «sì», anche di chi non l'ha mai vista | B035 Karina :90-101 (`src/converse/`) | **corretto** («Le due sorelle», D23 a). Penumbra, alla parola nuova «kari,sore,sist», manda un saluto (bit 4, `mod/converse/A041_Penumbra.u6s:79-82`). Karina riconosce chi lo porta: +2, una volta; a chi l'ha incontrata senza il saluto la risposta di sempre; a chi non l'ha mai vista «Voi non l'avete nemmeno incontrata, vero?» e −2 a ogni bugia (`mod/converse/B035_Karina.u6s:109-122`). Provato in ScummVM |
| **Boskin e Lenora parlano della runa come se fosse ancora nascosta**, anche dopo averla vista nelle mani dell'Avatar (R14 e R13 della F6.2) | A060 Boskin «bugia» e «andare»; A059 Lenora «liberare» (sopra, «Corretti in F6.2») | **corretto**: dopo R14 Boskin non offre più il patto e non ridice il nascondiglio, quindi niente −5 di karma né il suo bit 1 (`mod/converse/A060_Boskin.u6s:84-94`, `:102-110`); dopo R13 Lenora sa la runa ritrovata (`mod/converse/A059_Lenora.u6s:81-84`). Senza la runa restano le risposte dell'originale. Provato in ScummVM (flag 59 e 60 a 0x05, karma fermo) |

L'obolo a Heftimus (D28 a, `mod/converse/A047_Heftimus.u6s:39-45`) non corregge un difetto: la prima elemosina di
almeno 10 monete dà +2 una volta, come l'elemosina di Ultima IV; le notizie della mappa costano come prima.

Note dalle prove della F6.4:

- **Il tetto del karma è 99 anche nell'originale**, come in Nuvie: il +5 di Sylaina da 97 dà 99.
- **Una domanda seguita da un numero deve lasciare posto alla risposta** (difetto della traduzione, corretto). La
  pergamena ha 17 colonne, e il motore manda a capo a riga piena mentre si scrive
  (`scummvm-it/engines/ultima/nuvie/gui/widgets/msg_scroll.cpp`, `input_buf_add_char()` e `parse_token()`):
  «Quanto le date? » ne occupava 16, e una somma di due cifre si spezzava in «3» e, sotto, «0». Ora Sylaina e
  Penumbra, che aveva la stessa traduzione dalla F5.7, dicono «Quanto oro le date? », che va a capo prima di «date?»
  (`traduzione/dialoghi.po:10645`, `41150`). `mappa/studio/_lavoro/f6/prove/f64/fix-dialoghi/verifica_prompt.py`
  ricontrolla tutte le domande seguite da `INPUT`.
- **I mazzi di fiori e i mantelli di tempesta non sono unici**: nel mondo ci sono altri 29 mazzi uguali a quello di
  Manrel e altri due mantelli 81 (in un cassettone a nord di Yew, 233,131,0, e su un cadavere a 180,211,4), per questo
  nessuno dei due fa da prova nei dialoghi nuovi.

## Corretti in F6.5 (9/10/2026)

I quattro difetti dell'originale trovati dalle ricerche della F6 (sopra, «Segnalati dalle
ricerche della F6»), corretti con i dialoghi della mod (`mappa/studio/PROGETTO_F6.md` §3.7; decisioni D31, D32, D33,
D34 e D53, tutte con la consigliata); e la qualità degli oggetti nei dialoghi di ScummVM (D52 a; sopra, «Bug del
motore», la riga della qualità). Ogni listato spiega la sua modifica nel commento in testa. Nessuna battuta nuova: dove
serve, il personaggio dice una sua riga dell'originale. Le prove sono in ScummVM, con i salvataggi del banco di
prova; gli esiti sono letti nel `vivo.json`, nelle conversazioni
registrate e nell'autosalvataggio (`mappa/studio/_lavoro/f6/prove/f65/`, `LEGGIMI.txt` delle cartelle `dialoghi-a`,
`dialoghi-b`, `motore`, `registri`, `fix-motore`; `mappa/studio/_lavoro/f6/prove/f62/col-scummvm/f65/LEGGIMI.txt`).

| Difetto | Dove | Correzione e prova |
|---|---|---|
| **Le consegne che lasciavano l'oggetto in una borsa**, dando lo stesso il premio | A075 Sandy, A035 Ephemerides, A061 Pridgarm, B017 Homer, B057 Morchella (sopra, «Segnalati dalle ricerche della F6») | **corrette** (D31 a). Il personaggio toglie l'oggetto a chi lo porta con `DELETE`, che prende anche dalle borse; poi controlla che sia sparito e solo allora se lo tiene (`NEW`) e dà il premio. Il controllo è un conto con `OBJCOUNT` prima e dopo per l'uovo, la lente, il mantello e lo scudo, che nel mondo hanno più copie (`mod/converse/A075_Sandy.u6s:39-46`, `A035_Ephemerides.u6s:157-164`, `B017_Homer.u6s:199-207`, `B057_Morchella.u6s:105-115`), e un nuovo `OBJINPARTY(64,11)` per la chiave della cella, che è unica (`A061_Pridgarm.u6s:38-43`; in ScummVM vale con la correzione del motore della D52). Se il controllo fallisce il personaggio dice la sua riga dell'originale per chi non ha l'oggetto, senza premio. Provate in ScummVM con l'oggetto nello zaino, in una borsa, in una borsa dentro una borsa, il mantello indossato e lo scudo impugnato, e senza l'oggetto: Sandy accende il bit 2 («Ora posso fare la Torta dell'Umiltà!»), Ephemerides il 7, Pridgarm dà +7 (81→88) e spegne il suo bit 2 anche con la chiave 64/13 di Papà nella compagnia, Homer +10 (81→91) e il bit 4, Morchella il bit 7 e il pezzo di mappa 405 a chi portava lo scudo; e ogni volta l'oggetto passa al personaggio. Senza l'oggetto niente premio. Nel sito, col cronista vero, i passi della torta, delle lenti, del mantello e del pezzo di mappa |
| **La resurrezione gratis per chi ha l'oro** | A026 Tiberius, A037 Dargoth, A065 Tara, A081 Tobatha, A087 Dezana, B049 Stephanie (sopra, «Segnalati dalle ricerche della F6») | **corretta** (D32 a, D53 a). Nel ramo di chi porta il corpo e ha le monete, prima di `RESURRECT`, `DELETE` di 400 monete (350 da Stephanie) dal portatore: `mod/converse/A026_Tiberius.u6s:360`, `A037_Dargoth.u6s:306`, `A065_Tara.u6s:340`, `A081_Tobatha.u6s:354`, `A087_Dezana.u6s:383`, `B049_Stephanie.u6s:352`. La colletta di chi non le ha resta quella dell'originale. Il controllo e il pagamento guardano gli stessi posti (zaino, borse, l'oro dentro il corpo), quindi si toglie esattamente quanto si è contato. Provata in ScummVM nei sei guaritori: con il corpo di Shamino (65 monete dentro) nella borsa di Dupre e il prezzo sciolto la compagnia paga 400 (350), e le 65 del corpo escono per prime; con le 400 in una borsa che viene prima del corpo paga il vivo, e Shamino torna con le sue 65; con l'oro solo nel corpo paga il morto; la colletta prende 400 esatte, anche dal corpo; con 110 monete in tutto «Siete a corto di 290 monete d'oro» e nulla cambia; due corpi, due resurrezioni pagate |
| **Charlotte compra la lana solo dall'Avatar** | A095 Charlotte :132-152 (sopra, «Segnalati dalla ricerca per il diario») | **corretto** (D33 a): il ciclo torna sull'`IF` che guarda il membro finché ci sono membri da guardare (`mod/converse/A095_Charlotte.u6s:148-160`), come il ciclo della stoffa. Provato in ScummVM: la lana di Dupre, dell'ultimo membro, in una borsa; con più venditori «Chi di voi?» e compra da quello scelto; 10 monete a chi vende |
| **Il nome di Mortude non compare mai** | B002 Mortude (sopra, «Segnalati dalla ricerca per il diario») | **corretto** (D34 a): il bit 0 si accende alla chiave del nome, dove si presenta (`mod/converse/B002_Mortude.u6s:22`). Provato in ScummVM: al nome «Mortude il Cordaio», poi «Talk-Mortude» e il saluto di ritorno; flag 101 a 0x01. Finn resta com'è: è voluto |
| **In ScummVM i dialoghi non guardavano la qualità degli oggetti** | `core/converse_interpret.cpp` (sopra, «Bug del motore») | **corretto** nella nostra ScummVM (D52 a): `DELETE`, `GIVE` e `OBJINPARTY` la confrontano come l'originale. Dettagli e prove nella riga di «Bug del motore»: Pridgarm, la sua lettera, Lord British, Dr Cat, il fuoco fatuo, Quenton, Manrel, Papà e i quattro maestri d'ascia, coi binari di prima e di dopo |
| **La somma che poteva andare a capo** nelle domande di Anya e Nomaan (difetto della traduzione) | `traduzione/dialoghi.po:3582`, `11595` | **corretto**: le due domande finivano col nome del giocatore, e con un nome corto a inizio riga restava una sola colonna per la somma (vedi «Corretti in F6.4», le note). Ora il nome viene prima: «Chiedo 4 monete d'oro per razione, $Y. Quante ne volete?» e «$Y, quante dozzine ne volete?»; con qualunque nome restano almeno 5 colonne (`mappa/studio/_lavoro/f6/prove/f65/dialoghi-a/verifica_nomi.txt`). Provato in ScummVM: «12» sulla riga della domanda |

Note dalle prove della F6.5:

- **`DELETE` prende anche un oggetto indossato o impugnato**, nell'originale come in ScummVM: il mantello di tempesta
  indossato dall'Avatar e lo scudo impugnato sono spariti dall'Avatar e arrivati a Homer e a Morchella.
- **`HASOBJ` trova un oggetto in una borsa**, anche nell'originale: Charlotte ha trovato e comprato la lana nella borsa di Dupre
  (prova `char_borsa` di `mappa/studio/_lavoro/f6/prove/f65/dialoghi-a/`).
- **Un oggetto dato da un dialogo va in testa all'inventario** di chi lo riceve, nell'originale come in ScummVM: le 10 monete di Charlotte a
  Dupre, che aveva oro solo nella borsa, sono una pila nuova in testa; le due lenti di Ephemerides in testa a quello
  dell'Avatar.
- **In ScummVM `GIVE` crea ancora l'oggetto per chi riceve** anche se chi lo dà non l'ha, o l'ha solo con un'altra
  qualità: è la regola di Nuvie, fuori dalla D52 (Pridgarm, se gli si chiede la lettera una
  seconda volta, ridarebbe una chiave 64/11 che non ha più).
- **Le partite cominciate prima della F6.5**: una lente consegnata a Ephemerides da una borsa è rimasta al giocatore
  col bit 7 acceso. Alla visita con la spada di vetro Ephemerides ridà la lente col `GIVE` dal proprio zaino, dove non
  c'è: in ScummVM arriva lo stesso (nell'originale no), e il giocatore ne ha due. Era già così prima, e il dialogo non distingue
  i due casi.

Segnalato nella F6.5, aperto:

| Difetto | Dove | Stato |
|---|---|---|
| Il fuoco fatuo che va dritto allo scambio dei mantra (bit 7 e il libro nella compagnia) saluta con «Arrivederci, ''»: il nome con cui chiamare l'Avatar (`$9`) lo chiede solo il saluto | `src/converse/B102_Wisp.u6s:15-16`, `67` | aperto, innocuo. Visto in ScummVM coi due binari (`mappa/studio/_lavoro/f6/prove/f65/motore/esiti/fuoco_libro_75_prima_1` e `fuoco_libro_77_dopo_1`) |

## Le botteghe (F6.6, 9-14/10/2026)

Il listino delle botteghe del sito (`mappa/web/dati/botteghe.json`, scritto da `mappa/strumenti/genera_botteghe.py`,
che esegue con `tools/u6interp.py` gli 83 listati che muovono oro; `mappa/studio/PROGETTO_F6.md` §3.8) ha riletto i
prezzi di tutti i dialoghi, e i collaudi hanno provato in ScummVM i casi dubbi. Materiale e prove in
`mappa/studio/_lavoro/f6/prove/f66/` (`generatore/`; `col-listino/`;
`fix-generatore/`). Nessun listato è cambiato nella F6.6 (la colletta di Fentrissa è stata corretta dopo, nella F6.8):
quello che segue è registrato, e il sito lo mostra solo col livello di spoiler «Tutto» (D38 a, D39 a: i giri di
denaro restano nel gioco).

| Che cosa | Dove | Stato |
|---|---|---|
| **La colletta di Fentrissa per un atto**: se l'oro della compagnia non basta, lo rende a tutti tranne all'ultimo membro, che perde le sue monete. La colletta toglie membro per membro (`L008`); poi `L011` rende l'oro solo ai membri da 0 a 23 VAR − 1, e 23 VAR è il numero di chi segue l'Avatar (`U6TALK_VAR_PARTYLIVE`, `scummvm-it/engines/ultima/nuvie/core/converse.h:66`, `converse.cpp:247`). Gli altri tre maestri d'ascia prima sommano e poi tolgono (`mod/converse/A053_Peer.u6s:207-248`) | B022 Fentrissa, `src/converse/B022_Fentrissa.u6s:181-222` (la condizione del ciclo che rende a `:219`) | **corretto** nella F6.8 (14/10/2026, decisione dell'utente del 14/10, `mappa/studio/PROGETTO_F6.md` §7) in `mod/converse/B022_Fentrissa.u6s:231`: la condizione è `IF 8 VAR 23 VAR LE`, come nei cicli che elencano i membri (`:137`) e che tolgono (`:194`), quindi il ciclo rende a tutti quelli a cui la colletta ha tolto. Nient'altro cambia: testi, bit e la colletta che basta sono dell'originale. Prima, nella F6.6, provato con una nave da 350 monete e l'Avatar a 100, Dupre a 100, Shamino a 0 e Iolo a 50: «siete a corto di 100 monete» e Iolo restava senza le sue 50, l'oro in tutto da 250 a 200 (`f66/fix-generatore/esiti/fx_fentrissa_*`). Dopo, provato il 14/10/2026 (`mappa/studio/_lavoro/f6/prove/f68/fentrissa/LEGGIMI.txt`): con l'interprete, 165 conversazioni (compagnie da 1 a 8, l'oro che basta e che non basta, nelle borse, nave e scialuppa, compra il primo o l'ultimo), la mod rende a tutti, e il listato originale sbaglia in 82, esattamente le collette che non bastano con almeno due membri e l'ultimo con monete (`prove_interprete.log`). In ScummVM (il binario della F6.7, 8f9d19113ad2) con quattro salvataggi del banco: Avatar 40, Dupre 30, Shamino 20, Iolo 60, «a corto di 200», l'oro in tutto resta 150 (con `build/ul6`, il listato originale, Iolo a 0 e 90 in tutto); lo scenario della F6.6, 250 diventa 251 (Shamino ne ha una in più, la riga sotto); l'oro nelle borse (Dupre 40 nella borsa, Iolo 25 e 50 nella borsa), 205 resta 205, con le monete rese sciolte; la colletta che basta (100 a testa), 400 → 50, Iolo paga il resto e l'atto 149/1 va all'Avatar (`esiti/sv_*`). Il listino lo dice (difetto `fentrissa_colletta`, «corretto nella versione italiana») |
| **In ScummVM `NEW` di 0 monete ne crea una**: `ConverseInterpret::op_create_new` passa la quantità a `Actor::inventory_new_object` (`core/converse_interpret.cpp:518` alla F6.7, dalla F6.8 `:532`), che a un oggetto che si impila dà comunque quantità 1 (`actors/actor.cpp:835`) | Nuvie, la nostra ScummVM | **corretto nella F6.8** (nell'originale non c'era). Si vedeva con la colletta di Fentrissa, qui sopra: Shamino, che non aveva monete, se ne ritrovava una; nell'originale no. Ora, in Ultima VI, `NEW` di 0 pezzi di un oggetto che si impila non crea nulla, come l'originale, e il registro non scrive lo scambio (`scummvm-it/engines/ultima/nuvie/core/converse_interpret.cpp:526-530`, «fan fix (F6.8)»). Provato con lo scenario della F6.6 (nave da 350, Avatar 100, Dupre 100, Shamino senza monete, Iolo 50): col binario della F6.7 Shamino se ne ritrovava una, con quello nuovo resta senza (`mappa/studio/_lavoro/f6/prove/f68/motore-a/LEGGIMI.txt`). Dal 15/10/2026 (F6.9) nemmeno l'interprete dei listati crea nulla: è allineato alla nostra ScummVM (`tools/u6interp.py`, ramo `NEW`; prove «NEW di 0 monete» e «Fentrissa, la colletta che non basta»; `tools/README.md`, «L'interprete dei listati») |
| **Il gioco delle perle di Dr Cat** (Nim: dieci perle, a turno se ne prendono da una a tre, vince chi prende l'ultima). Oltre 50 monete la posta si riduce a 50 finché il bit 6 è spento (`:463`); la prima vittoria accende il bit 7, una vittoria dopo, con una posta, il bit 6 (`:565-568`). Da allora, con una posta, comincia lui (`:482`) e dalle dieci perle ne prende 2 (`:537-543`): restano 8, e vince sempre | B011 Dr Cat, `src/converse/B011_Dr__Cat.u6s` | **originale, resta**: è una trappola per chi scommette forte. Il gioco c'è da subito con «sfida» (`:55-57`); venduto il libro di Snilwit (bit 2) ci porta anche «gioca» (`:62-65`). Provato con l'interprete (bit 5, 6 e 7, posta 100: comincia lui, ne prende 2 e l'Avatar perde 100; `f66/fix-generatore/prove_interprete.log`), non nel gioco. Il listino dice la regola delle poste a ogni livello e la trappola con «Tutto» |
| **La ciotola del cane di Kador**: chi al saluto non dà nulla perde 5 di karma (`:92`), e il bit 7 resta acceso, quindi la ciotola torna a ogni incontro (`:5-8`) finché non si dà qualcosa (`CLEARF` a `:107`) | B036 Kador, `src/converse/B036_Kador.u6s` | **innocuo, voluto**. Il listino lo dice |
| **Gli zingari a pagamento**: la sosta nel carro di Wanda (15) e di Andreas (10) si paga una volta per conversazione, perché il bit 7 si spegne al «ciao» (`B041_Wanda.u6s:97`, `105`; `B040_Andreas.u6s:78`); la «lezione di scherma» di Andreas (`B040_Andreas.u6s:67-70`, `200-215`) e l'abbraccio di «zio Arturos» (`B039_Arturos.u6s:44-53`) fanno sparire 25 e 75 monete | B039 Arturos, B040 Andreas, B041 Wanda (`src/converse/`) | **voluti**: sono truffe dei personaggi. Il listino li mette fra le voci di «Tutto» (furti e compagnia a pagamento) |
| **I sei giri di denaro**: merci che una bottega vende a meno di quanto un'altra le ricompra. Grano: Linda (Britain) 2, Grison (Paws) lo ricompra a 3. Farina: Grison 4, Cullen (Britain) 5. Vasetti da miele: Dale (Minoc) 5, Zeke (Empath Abbey) 7. Stoffa: Thindle 15, Marissa 20, tutti e due a Paws. Lana: Aurendir (New Magincia) e Dorin (Paws) 5, Charlotte (New Magincia) e Arbeth (Paws) 10, Fyodor (Britain) 8. Filo: Arbeth 3 e Fyodor 5, Le'nard (Yew) 8 e Thindle (Paws) 6 | `src/converse/B088_Linda.u6s:103-104`, `B005_Grison.u6s:132-133`, `226-227`, `mod/converse/A025_Cullen.u6s:327-328`, `src/converse/A070_Dale.u6s:203-204`, `B051_Zeke.u6s:228-229`, `B001_Thindle.u6s:148-149`, `243-244`, `B003_Marissa.u6s:285-286`, `A098_Aurendir.u6s:152-153`, `B006_Dorin.u6s:137-138`, `mod/converse/A095_Charlotte.u6s:209-210`, `mod/converse/B004_Arbeth.u6s:246-247`, `347-348`, `src/converse/A020_Fyodor.u6s:170-171`, `284-285`, `A055_Le_nard.u6s:200-201` | **originale, resta** (D39 a): sono l'economia di Ultima VI così com'è, e si guadagna da 1 a 5 monete al pezzo. Il generatore li calcola dai listini, non li scrive a mano: sono gli stessi sei della ricerca (`mappa/studio/_lavoro/f6/botteghe.md:317-332`) |
| **Il libro di Snilwit da Dr Cat** (sopra, «Segnalati dalle ricerche della F6») | B011 Dr Cat `:583-620` | **provato** (P-B3, sotto) |

**La prova P-B3** (9/10/2026). Dr Cat compra il libro di
Snilwit (151, qualità 70) per 10 × ((`CANCARRY` + `WEIGHT(151, 1)`) / `WEIGHT(88, 10)`), al più 200, e sotto 50
lo rifiuta (`src/converse/B011_Dr__Cat.u6s:592-620`). Quattro salvataggi del banco di prova, con l'Avatar (forza 23,
portata 46 pietre) accanto a Dr Cat alle 13 del 4 luglio, il libro nello zaino e un carico diverso; si leggono
le righe dette e l'autosalvataggio. In tutti i casi il libro passa e il
bit 2 di Dr Cat si accende.

| Carico | Originale | ScummVM | Interprete |
|---|---|---|---|
| solo il libro (libere 43,4 pietre) | 200 | 200 | 200 |
| il libro e altri 43 libri (libere 0,4) | 140 | 140 | 140 |
| il libro e 4295 monete (libere 0,45 in ScummVM) | 150 | 140 | 140 |
| il libro e 4335 monete (libere 0,05 in ScummVM) | 110 | 100 | 100 |

La formula è quella dell'originale: senza monete addosso i prezzi coincidono. Con molte monete l'originale paga 10 monete
in più. La spiegazione che torna con tutti e quattro i carichi: l'originale conta il peso dell'oro a decimi di pietra interi,
per difetto (4295 monete = 42,9 pietre), ScummVM coi decimali (42,95). Se l'originale arrotondi ogni pila o il peso totale,
questi carichi non lo distinguono. Nel gioco conta poco: il prezzo è 200 finché chi vende ha più di una pietra libera, e
il libro si vende una volta sola. L'interprete, che segue Nuvie, dà i numeri di ScummVM.

**Non sono difetti**, anche se una lettura veloce dei listati li faceva sembrare tali: le cure gratis dei guaritori
(cinque su sette, Tiberius, Tara, Tobatha, Stephanie e Sasha, curano e tolgono il veleno gratis a chi si cura e ha
addosso meno del prezzo, contando le sue monete e non quelle della compagnia, col karma almeno 40:
`mod/converse/A026_Tiberius.u6s:190`, `200`, `208-217`, `313`, `323`, `331-340`; Dargoth e Dezana non curano gratis
nessuno, `mod/converse/A037_Dargoth.u6s:168-180`); il cambio delle pepite di Terri (sopra, «Incoerenze di contenuto»).
