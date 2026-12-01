# F7, ricerca «Lo spirito di Ultima VI con più giocatori»

*15 ottobre 2026 · ricerca per il progetto della F7 · solo studio, nel progetto non è stato toccato nulla.*

**La domanda.** L'utente, il 23/09/2026, ha scritto fra le cose da fare col gioco: «magari il multiplayer su ambientazione originale ma persistente». La F7 è approvata nella roadmap (`mappa/studio/PROGETTO_F5.md:1176`), ma nessuno l'ha mai progettata. Questa ricerca non sceglie il motore né il server (sono le ricerche `motore.md` e `server.md`). Si chiede una cosa sola: **che cosa rende Ultima VI se stesso, e che cosa si può fare con più giocatori senza tradirlo.**

**Come leggere i riferimenti.**

| Abbreviazione | Percorso |
|---|---|
| `src/` | `src/converse/` (i listati originali dei dialoghi) |
| `N:` | `scummvm-it/engines/ultima/nuvie/` (il motore della nostra ScummVM) |
| `L:` | `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/` (gli script Lua) |
| `C1 p.N`, `C2 p.N` | il Compendio tradotto, `mappa/manuale/compendio_1.json` e `compendio_2.json`, pagina N |
| `po:` | `traduzione/dialoghi.po` (la nostra traduzione) |

Le righe dei file del progetto sono verificate oggi. Le pagine web sono state consultate il **15/10/2026**. Quando scrivo **«deduco»** è un ragionamento mio, non un fatto letto. Le citazioni dai testi Origin sono brevi e restano in questo documento privato: non vanno in pagine pubbliche né in un repository.

---

## 0. In una pagina

1. **Ultima VI è costruito attorno a una persona sola.** C'è un solo Avatar, e il gioco lo dice in tre modi: Lord British lo riconosce con una domanda sul Compendio (`src/A005_Lord_British.u6s:17`); il Libro delle Profezie dei gargoyle parla di *un* Falso Profeta (`src/B070_Valkadesh.u6s:74-76`); il finale si rivolge al giocatore in carne e ossa (`L:ending.lua:482-492`). Più Avatar che vivono la stessa storia nello stesso mondo sono la contraddizione più grave.
2. **Il karma è uno solo, ed è della compagnia.** Il motore lo tiene in un byte del giocatore, non dei personaggi (`N:core/player.h:56`). Un furto costa karma chiunque lo commetta (`L:actor.lua:2471-2473`). Un amico in compagnia peserebbe sul karma dell'Avatar: è fedele, ma va detto.
3. **La compagnia è già un gioco a più mani.** Il Compendio la descrive come un gruppo che si muove insieme, con chi va in avanscoperta e torna al richiamo della guida (`C1 p.12`). Il motore permette di guidare un compagno da solo (`N:core/player.cpp:543-553`). In Ultima III il giocatore guidava quattro personaggi creati da lui (Wikipedia). Un amico che guida un compagno è il ruolo più fedele per giocare insieme dal vivo.
4. **Il gioco stesso offre la chiave dei mondi paralleli.** La Sfera delle Lune può portare «in mondi diversi dal proprio» (`C1 p.13`). Seggallion è arrivato da un altro mondo per un portale blu (`src/B063_Seggallion.u6s:23-63`). Il fuoco fatuo di Xorinia fa da tramite fra i piani e si stupisce che in Britannia ognuno abbia «ricordi diversi» (`src/B102_Wisp.u6s:24`, `:38`). Ultima Online, più tardi, ha spiegato i suoi server come frammenti della Gemma di Mondain, tante copie dello stesso mondo (Ultima Codex, web).
5. **La mia proposta di fondo: Britannie sorelle.** Ogni giocatore gioca la sua partita, con il suo Avatar e la sua copia del gioco. La storia, i dialoghi e il finale restano interi. La persistenza comune sta nelle tracce che passano fra i mondi: gli Annali sul sito, i messaggi in locanda, il bardo che canta le gesta di un altro Avatar. Poi, come seconda tappa, **l'amico che guida un compagno** nella partita di un altro, dal vivo.
6. **Le linee rosse** (§5) sono nove. Le più importanti: niente due Avatar nella stessa storia; niente guerra fra giocatori, e mai umani contro gargoyle; niente classifica del karma; niente salti di tempo imposti agli altri; la voce di Lord British e dei protagonisti non si riscrive.
7. **Undici decisioni** chiudono il documento («Decisioni proposte», in fondo), con la consigliata per prima.

---

## 1. Che cosa rende Ultima VI se stesso

Per ogni tratto: che cosa dice il gioco, con le fonti, e poi che cosa succede quando i giocatori diventano due.

### 1.1 Le otto virtù e il karma

**Che cosa dice il gioco.**
- Le otto virtù sono il fondamento del regno: «Stay strong in thy commitment to the eight virtues», dice Lord British, perché è la fede in esse che separa Britannia dagli invasori (`src/A005_Lord_British.u6s:133-137`).
- Il karma è **nascosto** e **misurato dalle azioni**. Nell'originale nessun numero lo mostra. Lo leggono i santuari, con tre gradi: sotto 40, sotto 80, da 80 in su (`src/B093_Honesty.u6s:10-18`). Lo legge, dalla F5.7, Penumbra. ScummVM ha la barra del karma per scelta dell'utente nella F4.
- Il karma sale e scende per fatti precisi. Scende di 1 per un furto (`L:actor.lua:2473`), di 5 quando arrivano le guardie (`:2513`), di 5 per un borseggio magico (`L:magic/circle_05/pickpocket.lua:24`), di 10 allo specchio (`L:actor.lua:1241`), di 5 per un compagno caduto, solo in ScummVM (`:1159`; nell'originale no, `PROGETTO_F6.md` §3.11). Sale con i dialoghi: +10 meditando ai santuari la prima volta (`src/B098_Honor.u6s:84`), +10 accettando l'amuleto di Draxinusom (`src/B068_Draxinusom.u6s:112-114`).
- **Il karma è della compagnia, non del personaggio.** È un byte del giocatore (`N:core/player.h:56`), salvato in OBJLIST (`N:core/player.cpp:124-125`). Chiunque rubi, lo paga il giocatore (`L:actor.lua:2471-2473`: il conto non guarda chi ha preso l'oggetto).
- **Sul web** (letto). Richard Garriott, intervistato da Peter Tieryas per Kotaku il 4/7/2018, ricorda che in Ultima IV la virtù si misurava sui fatti, e che il modo più rapido di «spremere» il gioco era essere poco virtuosi. La virtù vale perché non è una gara.

**Con più giocatori.**
- Se due giocatori stanno nella stessa compagnia, il karma resta uno: le azioni dell'amico pesano sull'Avatar. È fedele al motore e alla storia (l'Avatar risponde dei suoi compagni), ma va detto chiaro a chi gioca (decisione DF3).
- Se ognuno ha il suo mondo, ognuno ha il suo karma, come nell'originale.
- Confrontare il karma fra giocatori, in una classifica, lo trasforma in un punteggio. È l'opposto di ciò che Garriott voleva (linea rossa R4).

### 1.2 L'Avatar unico

**Che cosa dice il gioco.**
- Lord British accoglie l'Avatar con un controllo: solo il vero Avatar sa che cosa c'era nel Compendio (`src/A005_Lord_British.u6s:17`; `po:881`). È la protezione dalla copia dell'originale, messa in bocca al re.
- I dialoghi chiamano il giocatore per nome con `$P` (per esempio `src/A005_Lord_British.u6s:9`), e il nome lo sceglie il giocatore all'inizio. La zingara costruisce il personaggio con le domande sulle virtù (`L:intro.lua:1203`).
- La profezia del Compendio parla di **un'anima**: «Sorgerà un'anima che avrà la forza di un esercito, la visione di un profeta e il cuore di un santo» (`C1 p.3`).
- Anche i gargoyle hanno *un* nemico: il Libro delle Profezie dice che il Falso Profeta distruggerà il loro mondo e che solo il suo sacrificio li salverà (`src/B070_Valkadesh.u6s:74-76`). Naxatilor lo chiama «Avatar del Mondo Sotterraneo» (`src/B069_Naxatilor.u6s:22`).
- Il finale si rivolge al giocatore vero: «Thou hast completed Ultima VI: The False Prophet», con i giorni impiegati, e lo invita a dirlo a Lord British «at Origin Systems» (`L:ending.lua:437-492`). Per Ultima, **l'Avatar è chi gioca** (deduco dal testo: il gioco non distingue il personaggio dalla persona).

**Con più giocatori.**
- Due Avatar nello stesso mondo e nella stessa storia rompono tutto questo insieme: il controllo di Lord British, la profezia, il Falso Profeta, il finale. Non si ripara con qualche battuta: ogni dialogo parla a *un* `$P` (linea rossa R1).
- Due Avatar in **due mondi** non rompono niente. Ogni giocatore è «il vero Avatar» della sua Britannia, e la domanda sul Compendio diventa, nel mondo, il segno che ognuno porta la sua copia del gioco (deduco: è il vincolo fermo del progetto, detto con la voce del re).

### 1.3 I compagni e la compagnia che si muove insieme

**Che cosa dice il gioco.**
- Il Compendio, «L'avventura in compagnia»: il gruppo si muove verso un obiettivo comune; a volte un membro va da solo in avanscoperta, e la guida lo può richiamare; le cose si dividono fra tutti (`C1 p.12`). La via dell'Avatar è dedizione «ai compagni e ai bisognosi» (`C1 p.12`).
- I compagni sono legati all'Avatar per ordine del re: Iolo dice che Lord British gli ha detto di restargli sempre accanto (`src/A004_Iolo.u6s:85`).
- Al più **otto** nella compagnia (`N:core/party.h:151-152`). Il dialogo lo dice al nono: «You have enough companions now» (`src/B087_Sentri.u6s:65-67`; il controllo è in `N:core/converse_interpret.cpp:1102-1116`).
- Il motore sa già guidare un compagno da solo, staccato dagli altri (`Player::set_solo_mode`, `N:core/player.cpp:543-553`).
- I compagni entrano nei dialoghi degli altri: Dupre interrompe Iolo (`src/A004_Iolo.u6s:94`), sussurra di non accettare l'amuleto di Draxinusom (`src/B068_Draxinusom.u6s:74-79`).
- **Sul web** (letto). In Ultima III il giocatore guidava «a party of four characters rather than just one», tutti creati da lui (Wikipedia, «Ultima III: Exodus»). La compagnia guidata da più mani ha dunque un precedente nella serie, anche se a un solo giocatore.

**Con più giocatori.**
- Un amico che guida un compagno sta dentro il Compendio alla lettera: va in avanscoperta e torna al richiamo. È il ruolo più fedele per giocare insieme dal vivo (§2.1).
- Il tetto di otto resta un limite naturale: al più sette amici, se si volesse (deduco; il numero lo decide `server.md`).
- Il motore conosce un solo «guidato» alla volta: due guidati insieme sono un lavoro del motore, da valutare in `motore.md`.

### 1.4 I dialoghi a parole chiave

**Che cosa dice il gioco.**
- Con chi si incontra si chiede prima il nome e il lavoro, e anche il contadino più umile può dare la guida che serve (`C1 p.8`, «Trattare con i cittadini»). Le parole evidenziate nelle risposte sono le chiavi per le domande dopo.
- L'originale confronta le prime quattro lettere della parola (`PROGETTO_F5.md` §6.1, regola 4).
- Ogni PNG ha otto bit di memoria: il bit 0 è «conosciuto», gli altri dicono che cosa si è già detto o fatto. La F6 ha segnato per ogni bit nuovo se è stato **del mondo** o **del giocatore** (`PROGETTO_F6.md:142`, tabella del §2.3).
- Il diario consigliato dal re: annotare le conversazioni, i cartelli, i libri (`C1 p.16`, «Ultime parole»). Nel progetto lo fanno il Diario, il Quaderno e il registro delle conversazioni (F5.6).

**Con più giocatori.**
- Un dialogo è sempre fra un PNG e l'Avatar. Non esiste, nel linguaggio dei listati, un secondo interlocutore. Se l'amico guida un compagno, è meglio che **non parli lui** con i PNG della trama: parla l'Avatar, e il compagno interviene solo quando lo si interroga, come vuole la regola già scelta nella F6 (`PROGETTO_F5.md` §6.2, proposta 17).
- In un mondo condiviso da più Avatar ogni bit «del giocatore» andrebbe tenuto per giocatore, e i bit liberi sono quasi finiti (`PROGETTO_F6.md:1708`). Nelle Britannie sorelle il problema non c'è: i bit sono della partita, come nell'originale.

### 1.5 Le agende dei PNG

**Che cosa dice il gioco.**
- Ogni PNG ha un'agenda per ora del giorno, e alcune per giorno della settimana (`PROGETTO_F6.md` §3.11, riga «Agende col giorno»). Lord British siede sul trono dalle 8 alle 12 e dalle 14 alle 18 (`L:actor.lua:3919-3926`).
- Il Compendio: le locande sono «una gradita casa lontano da casa» (`C1 p.9`); il re ha riservato all'Avatar una stanza nel castello (`src/A005_Lord_British.u6s:78-82`).
- La vita di ogni giorno è simulata: si munge la mucca, si attinge al pozzo, si fa il burro nella zangola, si prende il miele, si pesca, si suona (`N:usecode/u6_usecode.h:170-187`). Il Compendio dedica pagine all'agricoltura e ai mestieri (`C1 p.8-10`).

**Con più giocatori.**
- In un mondo condiviso un PNG è in un posto solo a ogni ora. Se due giocatori lo cercano insieme, lo trovano insieme: è bello, è il mondo che è uno.
- Ma l'ora deve essere una per tutti, e qui sta il guaio del §1.7.

### 1.6 Il ribaltamento dei gargoyle

**Che cosa dice il gioco.**
- All'inizio i gargoyle sono «nemesi diaboliche» che saccheggiano i santuari (`C1 p.5`, «Oggi: la minaccia dei gargoyle»). Lord British chiede di ricacciarli sotto terra (`src/A005_Lord_British.u6s:121-125`).
- Poi il gioco si capovolge. Per i gargoyle il ladro è l'Avatar, che ha portato via il Codex e distrugge il loro mondo (`src/B069_Naxatilor.u6s:52-58`). Valkadesh crede che il Libro delle Profezie sbagli (`src/B070_Valkadesh.u6s:34-36`). Draxinusom risparmia l'Avatar che accetta l'amuleto e lo invita a «imparare le nostre usanze» (`src/B068_Draxinusom.u6s:112-120`). Beh Lem non se ne andrà «finché non ci sarà pace fra le nostre razze» (`src/B065_Beh_Lem.u6s:174`; `po:45376`).
- I gargoyle hanno principi propri: Controllo, Passione, Diligenza (`src/B101_Singularity.u6s:79`; `traduzione/glossario.md:83-84`).
- Il finale è la pace fra due popoli: l'Avatar dà la lente concava a Lord British e quella convessa a Draxinusom, e il Codex si apre ai due re insieme, ciascuno nella sua lingua (`L:ending.lua:160`, `279-308`).
- Nel progetto, il bardo non canta i gargoyle uccisi, «perché il gioco insegna che non sono mostri» (`mappa/studio/TELEMETRIA.md:589`).
- **Sul web** (letto). Garriott, nella stessa intervista di Kotaku: voleva mostrare che il razzismo si impara, e che agli occhi dei gargoyle il cattivo è l'Avatar.

**Con più giocatori.**
- Qualunque forma metta i giocatori in guerra fra umani e gargoyle tradisce il messaggio del gioco (linea rossa R2).
- Il finale a **due lenti** è un'immagine perfetta per due persone: ognuno porge una lente al suo re. Ma tocca il testo del finale. È una domanda di gusto (DF6).

### 1.7 Il mondo continuo, senza livelli

**Che cosa dice il gioco.**
- Ultima VI è il primo della serie con una scala sola: città e luoghi stanno dentro la mappa, senza schermi a parte (Wikipedia, «Ultima VI: The False Prophet», letto).
- Il mondo ha **un orologio e un cielo**. Le lune, Trammel e Felucca, cambiano fase col giorno del mese (`PROGETTO_F5.md` §6.2, proposta 1).
- Il tempo salta in avanti in tre casi comuni: il riposo al bivacco (`TimedRest`, `N:core/timed_event.cpp:738-805`), il riposo alla locanda, e la morte dell'Avatar, che fa passare le ore fino a quando Lord British siede sul trono (`get_LB_to_throne`, `L:actor.lua:3919-3926`). Gli script fanno avanzare il tempo anche con `advance_time` (`L:actor.lua:2150`).

**Con più giocatori.**
- In un mondo dal vivo condiviso il tempo è uno. Il bivacco di un giocatore non può far passare otto ore agli altri, e un solo giocatore non può dormire mentre l'altro cammina (deduco; come si regoli è materia di `motore.md`).
- Dentro una sola compagnia il problema si scioglie: la compagnia riposa insieme, come nel Compendio, «a turno fa la guardia» (`C1 p.13`, «La compagnia a riposo»).
- Spezzare il mondo in zone o istanze separate per ogni giocatore lo tradisce (linea rossa R6).

### 1.8 La magia a reagenti

**Che cosa dice il gioco.**
- Ogni incantesimo chiede reagenti precisi, e i reagenti si comprano, si raccolgono, si perdono (`C1 p.14-15`). L'aglio, per esempio, è anche cibo (`PROGETTO_F5.md` §6.2, proposta 12).
- Ci sono incantesimi che toccano tutto il mondo. **Armageddon** uccide tutti, tranne l'Avatar, Lord British e chi lancia (`L:magic/circle_08/armageddon.lua:1-13`), e da quel momento la resurrezione non funziona più (`L:magic/circle_08/resurrect.lua:5`).
- La resurrezione esiste: i guaritori (a pagamento con la mod, D53) e l'incantesimo dell'ottavo cerchio (`L:magic.lua:615`).

**Con più giocatori.**
- In un mondo condiviso un giocatore potrebbe distruggere la partita di tutti con un incantesimo. Nel mondo di un altro, Armageddon non si lancia (linea rossa R5).
- La scarsità dei reagenti è parte del gioco. Inventare negozi nuovi o valute nuove fra giocatori la svuota (linea rossa R7).

### 1.9 La Sfera delle Lune e le lune

**Che cosa dice il gioco.**
- I portali blu nascono dalle pietre lunari; la meta la decide la fase della luna più alta. I portali rossi nascono dalla Sfera delle Lune e portano ovunque in Britannia, e anche «in mondi diversi dal proprio» (`C1 p.13`, «Cosmologia»).
- Lord British dà le istruzioni: la Sfera si posa a qualche passo, e la posizione decide la meta (`src/A005_Lord_British.u6s:143-160`).
- Seggallion, cavaliere di Ashtalarea, è passato per «a huge wall of blue flame» mentre camminava sui monti di Tyme, e si è ritrovato in Britannia (`src/B063_Seggallion.u6s:23-63`). Chiede di unirsi alla compagnia: forse qualcuno saprà rimandarlo a casa (`:75-79`).
- **Sul web** (letto). Ashtalarea è il mondo di *Knights of Legend*, gioco Origin del 1989, dove Seggallion era prigioniero di Pildar (Ultima Codex, «Seggallion»). È un ospite venuto da un altro gioco della stessa casa.

**Con più giocatori.**
- Il gioco ha già la porta fra i mondi, e già un ospite che l'ha attraversata. Un giocatore che entra nella Britannia di un altro «per un portale rosso», o un amico che vi arriva come Seggallion, non chiede di inventare niente: chiede solo di usare ciò che c'è (§2.2, §2.5).
- Il cielo è uno: in un mondo condiviso le lune sono le stesse per tutti. È un'occasione per gli incontri (§4.3).

### 1.10 Il fuoco fatuo e i piani

Un tratto minore, ma prezioso per la F7. Il fuoco fatuo dice di essere una proiezione di Xorinia, che si estende in molti piani; non capisce come in Britannia ogni «unità di vita» abbia ricordi e desideri diversi (`src/B102_Wisp.u6s:24`; `po:53803`). Xorinia fa da **tramite d'informazione fra i piani** (`:38`), preferisce l'informazione alla materia (`:46`), e baratta un libro denso di sapere con qualcosa di utile (`:50`, `:75-92`). È un messaggero fra i mondi già scritto da Origin (§2.5).

### 1.11 I fantasmi

A Skara Brae il fantasma di Quenton si muove, apre la bocca, ma non si sente parola; risponde indicando (`src/A091_Quenton.u6s:3-19`). Skara Brae ha anche la **Locanda Infestata** (`src/A084_Stivius.u6s:68`; `po:23344`). È il modello giusto per la traccia di un altro giocatore: presente, ma senza voce propria nei dialoghi (§2.5).

---

## 2. Che ruolo può avere un secondo giocatore

Sei ruoli, con il precedente nel gioco, che cosa funziona, che cosa si rompe, e il giudizio di fedeltà. Il motore e l'impegno vero li dirà `motore.md`; qui l'impegno è una stima di massima.

### 2.1 Un compagno guidato da un amico

- **Che cos'è.** L'amico entra nella partita dell'Avatar e guida uno dei compagni (Iolo, Shamino, Dupre, o un altro che si è unito). Quando esce, il compagno torna al comando del motore, come oggi.
- **Precedente.** La compagnia del Compendio (`C1 p.12`); il comando di un compagno da solo (`N:core/player.cpp:543-553`); Ultima III. Nei giochi web dell'utente, Cento Gradini usa già un «agente autonomo per chi manca» (dalle note del progetto).
- **Che cosa funziona.** La storia resta intera: c'è un solo Avatar, parla lui con i PNG, il finale è il suo. Karma, morte e resurrezione restano quelli dell'originale (§3). È il modo più naturale di «giocare insieme» in Ultima VI.
- **Che cosa si rompe.** Quasi niente nel racconto. Un dubbio di gusto: l'amico «è» Iolo, con il suo nome, il suo ritratto e le sue battute? Oppure un compagno nuovo, suo? (DF4). Un dubbio tecnico: il gioco aspetta un solo comando alla volta, e due giocatori dal vivo chiedono un motore che ne accetti due (per `motore.md`).
- **È persistente?** È la stessa campagna, che dura nel tempo. Gli amici vanno e vengono. «Persistente» qui vuol dire la campagna, non un mondo pubblico.
- **Fedeltà: alta.** Impegno: **L** (il motore deve accettare due comandi).

### 2.2 Un secondo straniero da un'altra terra

- **Che cos'è.** L'amico crea un personaggio suo, non l'Avatar, arrivato da un altro mondo per un portale. Si unisce alla compagnia, come Seggallion.
- **Precedente.** Seggallion (`src/B063_Seggallion.u6s:23-79`); la Sfera e i mondi «diversi dal proprio» (`C1 p.13`).
- **Che cosa funziona.** Il personaggio è dell'amico: nome, ritratto, carattere. Non ruba la voce a Iolo.
- **Che cosa si rompe.** Nessun PNG lo conosce. Se parla lui con un PNG, il PNG lo chiama con il nome dell'Avatar, e Draxinusom lo chiama Falso Profeta. Per evitarlo, lo straniero non parla con i PNG della trama: parla l'Avatar. Allora, nei dialoghi, è un compagno come gli altri (deduco).
- **Una variante.** Lo straniero può essere **l'Avatar della Britannia dell'amico** in visita: lo stesso personaggio, con il suo ritratto, venuto per un portale rosso. È la forma più bella, e sta nel «mondi diversi dal proprio» del Compendio.
- **Fedeltà: alta**, se resta compagno; **bassa**, se vuole fare il protagonista. Impegno: **L** (come 2.1, più la creazione e l'ingresso di un attore nuovo).

### 2.3 Un gargoyle

- **Che cos'è.** L'amico gioca un gargoyle, dalla parte del Mondo Sotterraneo.
- **Precedente.** Beh Lem, il gargoyle che si unisce per la pace (`src/B065_Beh_Lem.u6s:174`). Le due lenti del finale (`L:ending.lua:279-308`).
- **Che cosa funziona.** Mette il ribaltamento nelle mani di un giocatore. È il tema più alto del gioco.
- **Che cosa si rompe.** Molto. Il gioco non ha una storia gargoyle da giocare: le missioni, i dialoghi e la trama vanno tutti verso l'Avatar. In Britannia, nella prima metà del gioco, un gargoyle è un nemico per le guardie e per i cittadini. E il rischio peggiore: una partita «umani contro gargoyle» (linea rossa R2).
- **Fedeltà: alta nello spirito, bassa nei fatti.** Impegno: **L+**, cioè una storia nuova scritta da noi. Il gargoyle come compagno in una partita già avanti, come Beh Lem, è invece fattibile e sta in 2.1 o 2.2.

### 2.4 Un cittadino di Britannia

- **Che cos'è.** L'amico non è un eroe: è un contadino, un fabbro, un oste. Vive le giornate di Britannia, con i mestieri che il gioco simula (`N:usecode/u6_usecode.h:170-187`; `C1 p.8-10`).
- **Precedente.** Ultima Online, dove nessun giocatore è l'Avatar (ricerca `forme.md`). Cento Gradini, nei giochi dell'utente, tiene la trama del manga «che non si risolve mai» e fa dei giocatori dei vicini di quartiere (dalle note del progetto).
- **Che cosa funziona.** La storia principale non si tocca, perché il cittadino non la vive.
- **Che cosa si rompe.** Ultima VI non è fatto per questo. I mestieri sono pochi e non sono un'economia: servono a dare colore, non a vivere. Il gioco così diventa un altro gioco, più vicino a Ultima Online che a Ultima VI.
- **Fedeltà: media.** Impegno: **L**, con molto lavoro di gioco nuovo. Lo tengo come opzione, non come consigliata.

### 2.5 Un «fantasma» di un'altra partita

- **Che cos'è.** Ognuno gioca da solo la sua partita, con il suo Avatar. Gli altri giocatori **non ci sono**, ma lasciano tracce: un messaggio in una locanda, una strofa del bardo, un nome negli Annali, un'ombra a un santuario.
- **Precedente.** Quenton, il fantasma senza voce (`src/A091_Quenton.u6s:8-19`); la Locanda Infestata (`po:23344`); Xorinia, tramite fra i piani (`src/B102_Wisp.u6s:24`, `:38`); i frammenti della Gemma di Ultima Online, «many copies of Sosaria, each with their own past, present, and future» (Ultima Codex, «Gem of Immortality», letto).
- **Che cosa funziona.** Tutto il gioco resta com'è. L'Avatar è unico nel suo mondo. Ognuno ha la sua copia del gioco, come vuole il vincolo.
- **Che cosa manca.** Non si gioca insieme dal vivo. Per questo la propongo come fondamenta, con 2.1 come seconda tappa (DF1, DF2).
- **Fedeltà: altissima.** Impegno: **M** per le tracce sul sito e nel bardo; **M-L** per vederle nel gioco.

### 2.6 Un cronista o un bardo che racconta

- **Che cos'è.** Un ruolo senza personaggio. Qualcuno, che giochi o no, legge le cronache delle partite, scrive gli Annali comuni, propone le strofe che il bardo canterà nelle partite degli altri.
- **Precedente.** Moebius, che scrive il Compendio sotto dettatura del re (`C1 p.3`); Iolo il bardo (`src/A004_Iolo.u6s:33-41`); il canto al bivacco della F6.7 (`mappa/studio/TELEMETRIA.md` §10).
- **Che cosa funziona.** Non tocca il gioco. Riusa ciò che c'è: Diario, Cronaca, canto, condivisione delle schermate.
- **Fedeltà: alta** (è fuori dal gioco, come il diario che il re consiglia di tenere, `C1 p.16`). Impegno: **S-M**.

### 2.7 Confronto

| Ruolo | Storia intera | Avatar unico | Insieme dal vivo | Anche nell'originale | Fedeltà | Impegno |
|---|---|---|---|---|---|---|
| 2.5 Fantasma (Britannie sorelle) | sì | sì | no | sì, col sito | altissima | M |
| 2.1 Compagno guidato da un amico | sì | sì | sì | no (deduco: l'originale è un eseguibile chiuso) | alta | L |
| 2.6 Cronista o bardo | sì | sì | no | sì, col sito | alta | S-M |
| 2.2 Secondo straniero | sì, se resta compagno | sì | sì | no | alta o bassa | L |
| 2.4 Cittadino | sì, ma la si toglie | sì | sì | no | media | L |
| 2.3 Gargoyle giocabile | no, ne serve una nuova | sì | sì | no | alta nello spirito | L+ |

---

## 3. Che cosa diventano karma, morte, trama e finale

### 3.1 Il karma

- **Britannie sorelle**: uno per partita, come oggi. Nessun cambio.
- **Compagno guidato**: uno per compagnia, come vuole il motore (`N:core/player.h:56`). Se l'amico ruba, l'Avatar perde karma. Il sito può dire **chi** l'ha causato: il registro degli eventi segna già la causa (`L:actor.lua:2473`, l'argomento «furto»), e con il personaggio guidato saprebbe anche l'autore (deduco).
- **Due karma separati**: cambierebbero i santuari, Penumbra e tutti i dialoghi che leggono la variabile 20 (`src/B093_Honesty.u6s:10-18`). Lo sconsiglio.

### 3.2 La morte e la resurrezione

**Nell'originale.** Quando muore l'Avatar: «An unending darkness engulfs thee», una voce dice «KAL LOR», la compagnia è guarita e risorta, tutti al castello, e il tempo passa fino a quando il re siede sul trono (`L:actor.lua:3928-3974`). Sotto 98 di karma, l'Avatar perde una parte dell'esperienza (`:3912-3917`; regola di Nuvie, nell'originale da verificare: `PROGETTO_F5.md` §6.2, proposta 2). Un compagno morto resta corpo, finché un guaritore o l'incantesimo non lo risvegliano.

**Con più giocatori.**
- **Compagno guidato**: se cade il compagno dell'amico, l'amico aspetta la resurrezione, come nell'originale. Intanto può guardare la compagnia come un'ombra senza voce, alla maniera di Quenton (deduco: è un'idea). Se cade l'Avatar, KAL LOR vale per tutti: la compagnia è una.
- **Britannie sorelle**: nessun cambio. La morte di un altro giocatore, nel mio mondo, è al più una riga degli Annali, e il bardo la tace, come tace oggi le sconfitte (`mappa/studio/TELEMETRIA.md:589`).
- **Mondo condiviso da più Avatar**: la morte di uno farebbe passare ore a tutti. È uno dei motivi per non farlo (§1.7).

### 3.3 La trama principale

- Nelle Britannie sorelle e con il compagno guidato la trama è quella di Origin, intera. È la ragione principale per sceglierle.
- Con due Avatar in un mondo solo la trama si sdoppia: chi prende il Codex? chi libera i santuari? Ogni missione diventa una corsa. Non si salva senza riscrivere il gioco (linea rossa R1).
- Con il cittadino la trama sta ferma: un «eterno 161», come l'«eterno 1987» di Cento Gradini. Lo segnalo, ma per Ultima VI la trama è il cuore: fermarla vuol dire togliere il gioco.

### 3.4 Il finale

- Il finale originale ha **due lenti per due re**, porte da una sola mano (`L:ending.lua:160`, `279-308`).
- **Compagno guidato**: l'amico è nella sala, come compagno. Il finale resta quello.
- **Una variante, solo se la si vuole**: con due giocatori, ognuno porge una lente. Tocca le immagini e il testo del finale (testo nuovo nostro, mai un testo Origin cambiato), quindi va nelle comodità e si spegne nella modalità purista (DF6).
- **Britannie sorelle**: ognuno ha il suo finale. Gli Annali possono raccogliere i giorni di ognuno, che il finale già conta (`L:ending.lua:437-474`), ma senza classifica (linea rossa R4).

---

## 4. Gli incontri che hanno senso nel mondo

Dove e quando due giocatori possono incontrarsi, o lasciarsi un segno, usando solo luoghi e usi che il gioco ha già.

### 4.1 Le locande

- La **Locanda del Viandante** di Peyton, a Britain: «Greetings, traveler… welcome back to the Wayfarer's Inn» (`src/A017_Peyton.u6s:10-21`; `po:4180`). Il nome è già quello degli «Annali del viandante» del sito.
- Una locanda è «casa lontano da casa» (`C1 p.9`). È il posto naturale per un **libro dei viandanti**, dove si leggono i messaggi degli altri giocatori, e per incontrarsi a un'ora fissata, come si fa fra viaggiatori.
- La **Locanda Infestata** di Skara Brae (`po:23344`) è il posto naturale per i fantasmi di altre partite.

### 4.2 Lord British

- Il re è sul trono dalle 8 alle 12 e dalle 14 alle 18 (`L:actor.lua:3919-3926`). Guarisce chi glielo chiede (`src/A005_Lord_British.u6s:86`, `:299`). Riserva all'Avatar una stanza (`:78-82`).
- Il controllo sul Compendio (`:17`) può diventare la **porta d'ingresso** di un amico: chi entra nella partita di un altro risponde anche lui alla domanda del re. Non è un controllo vero della copia (quello lo fa il fatto che il gioco gira sulla macchina di chi gioca), ma lo dice nel mondo (deduco).
- **Lord British non parla dell'altro giocatore** con battute nuove: è la voce più sacra del gioco (linea rossa R8). Se serve un annuncio, lo dà il cancelliere Tholden, o un cartello.

### 4.3 Le lune e i portali

- I portali blu si aprono secondo la fase della luna più alta (`C1 p.13`). In un mondo condiviso le lune sono le stesse per tutti: un appuntamento «al portale di Moonglow, alla luna piena di Trammel» è un incontro scritto nel cielo del gioco.
- La Sfera delle Lune porta in «mondi diversi dal proprio» (`C1 p.13`): è la strada per **visitare la Britannia di un altro** (§2.2, la variante).
- Il sito ha già il pianificatore delle lune e dei portali (F5.4). Basta condividerlo fra amici.

### 4.4 I santuari

- Al santuario «chi medita?» si sceglie fra i membri della compagnia (`src/B093_Honesty.u6s:48`). Due giocatori in una compagnia possono meditare l'uno dopo l'altro, ognuno col suo mantra.
- Nelle Britannie sorelle, un santuario può mostrare l'**ombra** di un altro Avatar che vi ha meditato. Un'ombra muta: non parla, non dà nulla.

### 4.5 Il bivacco

- Il Compendio: al fuoco si consumano le provviste, si raccontano storie, si canta (`C1 p.13`).
- Dalla F6.7 il bardo canta le imprese della compagnia (`mappa/studio/TELEMETRIA.md` §10). Il passo naturale: una volta ogni tanto, una strofa sulle imprese di **un altro Avatar**, di un'altra Britannia («Si narra, in terra lontana…»). Il cronista ha già le regole: niente spoiler, niente sconfitte, niente gargoyle uccisi (`TELEMETRIA.md:589`).

### 4.6 Il fuoco fatuo

- Il fuoco fatuo dell'isola fa da tramite fra i piani e baratta informazione (`src/B102_Wisp.u6s:38-92`). È il **corriere** perfetto fra le Britannie: porta un messaggio o una nota di un altro giocatore.
- Se un giorno si volesse passare oggetti fra i mondi, è lui che li porterebbe. Ma Xorinia preferisce l'informazione alla materia (`:46`), e così io: i messaggi sì, gli oggetti no (DF5).

### 4.7 Il Lycaeum

- Il Lycaeum è la biblioteca di Moebius, dove si custodisce il sapere (`C1 p.3`, `p.5`). Un libro nuovo, gli «Annali di Britannia», scritto dal cronista con le imprese di tutti, starebbe bene sui suoi scaffali.
- Nell'originale il gioco rilegge `BOOK.DAT` a ogni lettura, quindi un libro aggiornato dal cronista si leggerebbe nel gioco (`PROGETTO_F6.md:1707`). La F6 non l'ha usato (D45). Per la F7 basta una prova in scratch.

---

## 5. Le linee rosse

Ciò che, secondo me, non si dovrebbe fare per rispetto dell'originale. L'utente le può confermare tutte, o togliere qualcuna (DF10).

| # | Linea rossa | Perché | Fonte |
|---|---|---|---|
| R1 | **Due o più Avatar nella stessa storia, nello stesso mondo.** | Il re, la profezia, il Falso Profeta e il finale parlano di uno solo. | `src/A005_Lord_British.u6s:17`; `src/B070_Valkadesh.u6s:74-76`; `L:ending.lua:482-492` |
| R2 | **Guerra fra giocatori, e mai umani contro gargoyle.** | Il gioco insegna che il nemico è il pregiudizio. Una gara di uccisioni capovolge il suo messaggio. | `src/B065_Beh_Lem.u6s:174`; Garriott su Kotaku |
| R3 | **Uccidere o rovinare per sempre i PNG nel mondo di un altro.** | Un PNG morto toglie la storia a chi viene dopo. | deduco |
| R4 | **Il karma come punteggio da classifica.** | La virtù vale perché non è una gara. Il karma resta nascosto agli altri, salvo i gradi dei santuari se l'interessato li vuole mostrare. | Garriott su Kotaku; `src/B093_Honesty.u6s:10-18` |
| R5 | **Incantesimi o azioni che toccano il mondo di tutti** (Armageddon, uccidere Lord British). | Un giocatore non deve poter chiudere la partita di un altro. | `L:magic/circle_08/armageddon.lua:1-13` |
| R6 | **Spezzare il mondo** in livelli, zone, istanze; **saltare il tempo** agli altri. | Il mondo è uno, con un orologio e un cielo. | Wikipedia; `L:actor.lua:3919-3926` |
| R7 | **Meccaniche estranee**: valute nuove, negozi fra giocatori, esperienza per ore di presenza, ricompense giornaliere, chat moderna dentro lo schermo di gioco, abiti e nomi fuori dal mondo. | Svuotano la scarsità, il viaggio, la pergamena dei messaggi. | deduco |
| R8 | **Riscrivere la voce di Lord British, dei tre compagni e dei capi gargoyle**; cambiare un testo Origin. | Sono la memoria del gioco. Le battute nuove si scrivono, se servono, per i personaggi che già parlano di altri mondi (fuoco fatuo, Seggallion), per il bardo e per personaggi minori; sempre testo nostro, col «voi» e la parlata dei gargoyle del glossario. | `traduzione/glossario.md:7-9`, `:188-192` |
| R9 | **Distribuire i file del gioco o i testi Origin.** | Vincolo fermo del progetto: ognuno ha la sua copia; i `.po` non escono. | vincoli del progetto; `condivisa.php` è l'unica pagina pubblica |

---

## 6. Le idee che arricchiscono

In ordine di valore su impegno. «Dove» dice se vive nel sito, nel gioco o in tutti e due.

| # | Idea | Dove | Fedeltà | Impegno | Note |
|---|---|---|---|---|---|
| I1 | **Gli Annali di Britannia**: una cronaca comune, con le imprese di ogni giocatore, al livello di spoiler di chi legge | sito | alta | M | riusa Diario, Cronaca, livello di spoiler; parte dall'identità della partita (`PROGETTO_F5.md:1141-1143`) |
| I2 | **Il bardo canta di un altro Avatar**: una strofa ogni tanto, dalle imprese di un amico | gioco (ScummVM); nell'originale nella Cronaca | alta | S-M | il canto c'è già (`TELEMETRIA.md` §10); spento nella purista, come tutto il canto |
| I3 | **Il libro dei viandanti** alla Locanda del Viandante: i messaggi lasciati dagli amici | sito subito; gioco dopo | alta | S (sito), M (gioco) | nell'originale, se la prova di `BOOK.DAT` riesce (`PROGETTO_F6.md:1707`) |
| I4 | **L'amico che guida un compagno**, dal vivo, con il ritorno al motore quando esce | gioco | alta | L | §2.1; dipende dal motore |
| I5 | **La visita per portale rosso**: l'Avatar dell'amico entra come compagno nella Britannia dell'altro | gioco | alta | L | §2.2, variante; si appoggia a I4 |
| I6 | **Il fuoco fatuo corriere fra i piani**: dal fuoco fatuo si legge l'ultimo messaggio di un amico | gioco | alta | M | battute nuove solo sue, nel suo modo di parlare (`src/B102_Wisp.u6s`) |
| I7 | **Le ombre ai santuari e alla Locanda Infestata**: un segno muto di chi è passato | gioco | alta | M-L | alla maniera di Quenton; solo ScummVM |
| I8 | **Il pianificatore delle lune condiviso**: appuntamenti fra amici ai portali | sito | alta | S | c'è già (F5.4) |
| I9 | **Il confronto amichevole dei viaggi**: giorni di gioco per il finale, traguardi; mai il karma | sito | media | S | il finale conta i giorni (`L:ending.lua:437-474`); facoltativo |
| I10 | **Il finale a due lenti** | gioco | media (tocca il finale) | M-L | §3.4; solo con due giocatori; purista spenta |
| I11 | **Il gargoyle compagno di un amico**, in una partita già avanti, come Beh Lem | gioco | alta | L | dentro I4 o I5 |

---

## 7. Le domande di gusto

Sono le domande a cui solo l'utente può rispondere. Ognuna rimanda a una delle «Decisioni proposte», in fondo.

1. **Insieme dal vivo, o ognuno nel suo mondo?** Il gioco regge bene il secondo; il primo è più «multigiocatore» ma chiede il motore (DF1, DF2).
2. **Se un amico entra nella vostra partita, chi è?** Iolo o un altro compagno del gioco, con la sua voce? O un personaggio suo, come Seggallion? (DF4)
3. **Le colpe dell'amico pesano sul vostro karma?** Nell'originale sì, perché il karma è della compagnia (DF3).
4. **Che cosa può passare fra le Britannie?** Solo racconti, anche messaggi, anche oggetti, anche ombre visibili? (DF5)
5. **Il finale si può toccare?** Anche solo come comodità, con due lenti in due mani? (DF6)
6. **Il gargoyle si può giocare?** Come compagno sì; come storia propria è quasi un gioco nuovo (DF7).
7. **E un mondo comune dopo il finale, o accanto?** Il cittadino, la Britannia «eterna» (DF8).
8. **Un po' di gara fra amici, o nessuna?** Giorni per il finale e traguardi; il karma mai (DF9).
9. **Chi può dire battute nuove nel gioco?** (DF11)
10. Con il sito sempre; nel gioco, solo per ciò che passa dai file che l'originale rilegge (DF1, DF2).

---

## Decisioni proposte

Per ogni decisione la prima opzione è quella che consiglio. Impegno: **S** = una sessione di lavoro, **M** = da due a quattro, **L** = un lavoro lungo. Gli impegni sono di massima: li precisano `motore.md` e `server.md`.

**DF1. Il modello di fondo.**
- **(a) Britannie sorelle**: ogni giocatore la sua partita, il suo Avatar, la sua copia; la persistenza comune sta nelle tracce (Annali, libro dei viandanti, bardo). Impegno **M**.
- (b) Una Britannia sola con una compagnia sola: l'Avatar e gli amici che guidano i compagni, e basta. Più vicino al «giocare insieme», ma senza un mondo comune fra più partite. Impegno **L**.
- (c) Una Britannia sola, comune a tutti, con un solo Avatar e gli altri stranieri o cittadini. Il mondo è davvero condiviso, ma la storia è di uno solo. Impegno **L+**.
- (d) Una Britannia comune con più Avatar. *Sconsigliata*: rompe la linea rossa R1.

**DF2. Giocare insieme dal vivo.**
- **(a) Sì, come seconda tappa, con l'amico che guida un compagno** nella partita di un altro; quando esce, il compagno torna al motore. *Perché*: è il ruolo più fedele (il Compendio, Ultima III), non tocca la storia, e sta sopra DF1 (a) senza cambiarla. Dipende dalla scelta del motore, la prima decisione della F7 (`PROGETTO_F6.md:1677`, `:1703`). Impegno **L**.
- (b) No: solo le tracce asincrone. Impegno nessuno oltre DF1.
- (c) Sì, ma subito, come prima tappa. Il gioco insieme arriva prima, le tracce dopo. Impegno **L**, prima di tutto il resto.

**DF3. Il karma in una compagnia con più giocatori.**
- **(a) Uno solo, della compagnia, come nel motore**; il sito dice chi ha causato ogni perdita. *Perché*: è l'originale (`N:core/player.h:56`, `L:actor.lua:2471-2473`); i santuari e Penumbra continuano a leggerlo com'è; e l'Avatar che risponde dei suoi compagni è nello spirito del Compendio. Impegno **S** (solo il sito).
- (b) Uno per giocatore. Tocca i santuari, Penumbra e i dialoghi che leggono il karma. Impegno **L**.
- (c) Uno solo, ma l'amico non può fare azioni che costano karma (rubare, aggredire). Più sicuro, meno libero. Impegno **M**.

**DF4. Chi è l'amico che entra nella partita.**
- **(a) Un compagno del gioco, con il suo nome e il suo ritratto** (Iolo, Shamino, Dupre, o chi si è unito); l'amico lo guida, ma i suoi dialoghi restano quelli di Origin. *Perché*: niente testo nuovo, niente PNG che non lo conoscono; ed è ciò che il gioco offre già. Impegno incluso in DF2.
- (b) Uno straniero suo, alla maniera di Seggallion: nome e ritratto scelti da lui, nessun dialogo proprio. Impegno **M** in più.
- (c) L'Avatar della sua Britannia, in visita per un portale rosso (I5). La più bella, la più lunga. Impegno **L** in più.

**DF5. Che cosa passa fra le Britannie.**
- **(a) Racconti e messaggi**: Annali, bardo, libro dei viandanti, il fuoco fatuo che riferisce. Niente oggetti. *Perché*: Xorinia stessa preferisce l'informazione alla materia (`src/B102_Wisp.u6s:46`); gli oggetti fra i mondi rompono la scarsità e aprono le copie (R7). Impegno **M**.
- (b) Solo racconti, senza messaggi liberi. Impegno **S-M**.
- (c) Anche oggetti, uno ogni tanto, per mano del fuoco fatuo. Impegno **M** in più, e regole contro i doppioni.
- (d) Anche le ombre visibili nel gioco (I7). Si può aggiungere ad (a) dopo. Impegno **M-L** in più.

**DF6. Il finale.**
- **(a) Intatto, sempre.** *Perché*: è la pagina più amata del gioco, e con il compagno guidato l'amico è già nella sala. Impegno nessuno.
- (b) Una variante a due lenti, solo con due giocatori, come comodità spenta nella purista. Testo nuovo nostro, nessun testo Origin cambiato. Impegno **M-L**.

**DF7. Il gargoyle.**
- **(a) Giocabile solo come compagno**, quando un gargoyle si unisce (come Beh Lem), dentro DF2. *Perché*: dà al secondo giocatore il ribaltamento senza scrivere una storia nuova e senza aprire la strada a «umani contro gargoyle» (R2). Impegno incluso in DF2.
- (b) Una storia gargoyle propria, dal Mondo Sotterraneo. È un gioco nuovo. Impegno **L+**.
- (c) Mai.

**DF8. Un mondo comune per i cittadini.**
- **(a) No, per la F7.** *Perché*: Ultima VI non ha mestieri ed economia da reggere un mondo di cittadini; diventerebbe un altro gioco. Si può riparlarne dopo. Impegno nessuno.
- (b) Sì, come «Britannia dopo il Codex»: un mondo comune per chi ha finito il gioco, in pace. Il gioco non ha uno stato «dopo la pace» (i gargoyle restano quelli dei dati), quindi è quasi tutto da fare. Impegno **L+**.
- (c) Sì, come «eterno 161», con la trama ferma, alla maniera di Cento Gradini. Impegno **L+**.

**DF9. La gara fra amici.**
- **(a) Solo un confronto facoltativo** dei giorni per il finale e dei traguardi, mai del karma, mai delle uccisioni. *Perché*: il finale conta già i giorni (`L:ending.lua:437-474`); il karma in classifica tradisce la virtù (R4). Impegno **S**.
- (b) Nessun confronto.
- (c) Una classifica completa. *Sconsigliata* (R4).

**DF10. Le linee rosse.**
- **(a) Tutte e nove, come al §5.** *Perché*: ognuna protegge una cosa che il gioco dice in modo esplicito. Impegno nessuno.
- (b) Tutte, con eccezioni che l'utente indica.

**DF11. Chi può dire battute nuove nel gioco.**
- **(a) Solo chi già parla di altri mondi o racconta**: il fuoco fatuo, Seggallion, il bardo, una locandiera o un cartello; mai Lord British, i tre compagni, Draxinusom, Naxatilor, Valkadesh, Beh Lem. Sempre testo nostro, in inglese nel listato e tradotto col glossario, come le missioni della F6. *Perché*: la voce dei protagonisti è la memoria del gioco (R8); i messaggeri fra i mondi esistono già. Impegno **M** (dialoghi, collaudo in ScummVM).
- (b) Anche Lord British e i compagni, con poche battute sull'altro giocatore. Impegno **M**, ma tocca R8.
- (c) Nessuna battuta nuova: tutto vive nel sito. Impegno nessuno nel gioco.

---

## Fonti

**Nel progetto** (righe verificate il 15/10/2026): `src/converse/A004_Iolo.u6s`, `A005_Lord_British.u6s`, `A017_Peyton.u6s`, `A084_Stivius.u6s`, `A091_Quenton.u6s`, `B063_Seggallion.u6s`, `B065_Beh_Lem.u6s`, `B068_Draxinusom.u6s`, `B069_Naxatilor.u6s`, `B070_Valkadesh.u6s`, `B087_Sentri.u6s`, `B093_Honesty.u6s`, `B098_Honor.u6s`, `B101_Singularity.u6s`, `B102_Wisp.u6s`; `traduzione/dialoghi.po`, `traduzione/glossario.md`; `mappa/manuale/compendio_1.json` (pagine 3, 5, 8, 9, 10, 12, 13, 14, 16), `compendio_2.json` (pagine 15, 19); `L:actor.lua`, `L:ending.lua`, `L:intro.lua`, `L:magic.lua`, `L:magic/circle_05/pickpocket.lua`, `L:magic/circle_08/armageddon.lua`, `L:magic/circle_08/resurrect.lua`; `N:core/player.h`, `N:core/player.cpp`, `N:core/party.h`, `N:core/converse_interpret.cpp`, `N:core/timed_event.cpp`, `N:usecode/u6_usecode.h`; `mappa/studio/PROGETTO_F5.md`, `PROGETTO_F6.md`, `TELEMETRIA.md`.

**Sul web** (consultati il 15/10/2026):
- Peter Tieryas, «The Story Behind Ultima's Morality», Kotaku, 4/7/2018: https://kotaku.com/the-story-behind-ultima-s-morality-1827298253 (letto: virtù misurate sui fatti; il razzismo che si impara; l'Avatar cattivo per i gargoyle).
- «Ultima VI: The False Prophet», Wikipedia: https://en.wikipedia.org/wiki/Ultima_VI:_The_False_Prophet (letto: la scala unica; il punto di vista dei gargoyle).
- «Ultima III: Exodus», Wikipedia: https://en.wikipedia.org/wiki/Ultima_III:_Exodus (letto: la compagnia di quattro personaggi, a un solo giocatore).
- «Seggallion», The Codex of Ultima Wisdom: https://wiki.ultimacodex.com/wiki/Seggallion (letto: Ashtalarea, *Knights of Legend*, 1989).
- «Gem of Immortality», The Codex of Ultima Wisdom: https://wiki.ultimacodex.com/wiki/Gem_of_Immortality (letto: i frammenti come copie parallele di Sosaria in Ultima Online).
- «Ultima 6 Online», Ultima 6 (Ultima Codex): https://ultima6.ultimacodex.com/ultima6-online/ e «Ultima VI Online», The Codex of Ultima Wisdom: https://wiki.ultimacodex.com/wiki/Ultima_VI_Online (letti: un rifacimento a più giocatori, in un mondo permanente, con «all the originals» fra le missioni e i file originali richiesti; le pagine non dicono se ogni giocatore sia un Avatar, né come trattino trama e finale). Il codice è su https://github.com/CearDragon/ultima-vi-online (letto il riassunto del repository). Lo studio dei precedenti spetta a `forme.md`.
- *Shroud of the Avatar*, modi di gioco (da solo senza rete, da solo in rete, con gli amici scelti): solo dal riassunto della ricerca, non letto per intero; per esempio https://sotawiki.net/sota/Selective_Multiplayer_Online.

**Che cosa ho dedotto io** (non letto): che l'Avatar sia per Ultima «chi gioca»; che due comandi insieme chiedano un motore diverso; il ruolo di ombra dell'amico caduto; il libro dei viandanti e gli Annali nel Lycaeum; il controllo del re come porta d'ingresso; i limiti dell'originale per il gioco dal vivo.

FINE
