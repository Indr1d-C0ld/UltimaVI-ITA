# Critica «fedeltà ed esperienza» di PROGETTO_F7.md

*15 ottobre 2026 · lettura di `mappa/studio/PROGETTO_F7.md` (prima stesura, 787 righe) con gli occhi di un appassionato che giocava Ultima VI su un 486 · non ho modificato il documento.*

**Che cosa ho fatto.** Ho letto tutto `PROGETTO_F7.md`. Ho riletto nelle fonti le affermazioni sul gioco: i listati in `src/converse/`, la traduzione in `traduzione/dialoghi.po`, il Compendio in `mappa/manuale/compendio_1.json`, gli script Lua del finale e della morte, il canto del bardo in `mappa/studio/TELEMETRIA.md`, e le parti della F5 e della F6 che preparano la F7. Non ho fatto prove: non servivano. Ogni rilievo dice che cosa ho **letto** e che cosa **deduco**. Le righe citate come `PROGETTO_F7.md:N` sono quelle del documento al 15/10/2026.

**In breve.** Le fonti sul gioco tengono quasi tutte: ho trovato un solo dettaglio sbagliato (L4). Il problema non è nei fatti, è nelle scelte. Tre cose pesano più delle altre:

- la lettura della richiesta: l'utente ha scritto «ambientazione», e il documento legge «storia» (G1);
- l'ordine delle domande: chi gioca va chiesto per primo (G2);
- la staffetta: per come è scritta, una serata non regge (G3).

Poi ci sono alcune contraddizioni interne, che vanno sistemate prima di chiedere all'utente di dire «vanno bene tutte». Nella F6 l'ha detto davvero: ha preso tutte le 51 consigliate in blocco (`mappa/studio/PROGETTO_F6.md:1715`). Per questo ogni consigliata deve reggere da sola.

---

## Gravi

### G1. «Ambientazione originale ma persistente»: il documento risponde a un'altra domanda

**Dove.** `PROGETTO_F7.md:7` (la richiesta); §1, righe 24 e 32; §3.10, riga 353; D1, righe 484-489; D37, righe 711-715; D38, riga 717 (R1).

**Perché.** La richiesta, letta parola per parola, è «il multiplayer su **ambientazione** originale ma **persistente**» (`PROGETTO_F7.md:7`). L'ambientazione è Britannia: il luogo, i suoi popoli, il suo tempo. Non è per forza la trama di Lord British, del Codex e del Falso Profeta. Il «ma» mette a confronto due cose: l'ambientazione è quella dell'originale, la persistenza no. L'originale è a un giocatore solo e ha una fine.

Questa è una deduzione, ma ha un appoggio. L'utente ha già quattro giochi web multigiocatore persistenti su Balthasar. Uno, Cento Gradini, è proprio «un GdR multigiocatore persistente nell'universo di» un'opera che ama, con il mondo azzerato a stagioni. È nella sua memoria di progetto ed è citato dal documento stesso (D37 c, riga 715). La sua idea di «persistente» viene da lì: un mondo dove si entra quando si vuole, e che c'è anche quando si è usciti.

Il documento invece fa due cose.

- Legge «ambientazione» come «il gioco di Origin con la sua storia intera» (riga 17, punto 1; riga 353: «perde il gioco di Origin, che è ciò che l'utente ama»). È un'ipotesi su ciò che l'utente ama, non una cosa che ha detto.
- Mette la lettura letterale fra le sconsigliate o fra i «no, per la F7»: D1 (d), D37 (a), §3.10. Lo fa in nome della linea rossa R1, «un Avatar per storia» (riga 114).

R1 però non l'ha posta l'utente. Viene dalla ricerca `f7/fedelta.md`, §5. È una buona regola **se** si gioca la storia di Origin. Se si vuole una Britannia persistente, è la regola che chiude la porta prima di averlo chiesto.

C'è anche un effetto pratico. Con le consigliate, per 14-28 sessioni (riga 30) nessuno gioca **nello stesso mondo** di un altro. Ognuno gioca da solo, e accanto c'è una bacheca. Una Britannia comune arriva solo dopo il punto di scelta, ed è un lavoro lungo (riga 410). È facile che l'utente, dopo 20 sessioni, dica: «Bello, ma non è quello che intendevo».

**Proposta.**

1. Aprire il §7 con una domanda **D0**, scritta con le sue parole e prima di D1: «Che cosa vuol dire per te "persistente"?»
   - (a) Giocare *Ultima VI*, la sua storia, con altri, con qualcosa che resta fra una sera e l'altra. È la lettura del documento.
   - (b) Una **Britannia che c'è sempre**, dove più persone entrano col loro personaggio, come Cento Gradini. La trama di Origin si può tenere o lasciare da parte: «eterno 161», «dopo il Codex» (D37 b, c).
   - (c) Tutte e due, in quest'ordine.
2. Non scrivere «consigliata» su D37 (a) né su R1 prima della risposta. Se la risposta è (b), R1 diventa «un solo Avatar; gli altri sono cittadini, viandanti, cavalieri di Britannia». I precedenti del gioco ci sono: Seggallion, cavaliere di un altro mondo che si unisce alla compagnia (`src/converse/B063_Seggallion.u6s:23`, `:27`, `:75`, `:100`).
3. Dire con onestà che cosa costa la (b): «L e oltre» (righe 714-715), e perché. Nuvie fa vivere il mondo solo attorno a un giocatore (riga 83). Così l'utente sceglie conoscendo il prezzo, invece di trovare la scelta già fatta.

### G2. Chi gioca va chiesto per primo, e manca la forma più vecchia di tutte: lo stesso tavolo

**Dove.** §7, «Quando servono», righe 476-477; D9, righe 538-542; D10, righe 544-549; §3.6, righe 266-295; D4, righe 505-510.

**Perché.** Le prime decisioni chieste sono D1-D3: la forma, il motore, il mondo (riga 476). Chi sono i giocatori (D9) arriva dopo, «prima della F7.1» (riga 477). Ma la forma giusta dipende quasi tutta dalle persone.

- La staffetta chiede pazienza e regolarità.
- Il dal vivo chiede tre persone libere la stessa sera (lo dice anche la riga 293).
- La Sala comune chiede almeno un altro giocatore, se no è una vetrina vuota (vedi M1).

Il testo del compito lo dice chiaro: chi sono, quanti, dove, se insieme o a turni **non è deciso**. Il documento lo ripete alla riga 7, ma poi lo chiede per ultimo.

Inoltre D10 propone tre luoghi: il PC dell'amico, Balthasar dal browser, il desktop dell'utente via VNC. Manca il più semplice e il più fedele: **gli amici a casa dell'utente, davanti allo stesso schermo**. Non costa nessuna sessione e non tocca niente. Ed è proprio come si giocava *Ultima VI* nel 1990: uno alla tastiera, uno col Compendio aperto, uno che disegna le mappe su carta quadrettata. Questo è un ricordo diffuso, non una fonte. Il Compendio stesso descrive la compagnia come «L'Avatar affiancato da un guerriero, un bardo e un mago» (`mappa/manuale/compendio_1.json`, p. 12, «L'avventura in compagnia»). Il portale fa già la parte del secondo schermo: la mappa dal vivo, il Diario, il Manuale.

**Proposta.**

1. Spostare D9 davanti a D1, in tre domande semplici:
   - con chi giocheresti (dei nomi, oppure «nessuno, per ora»);
   - dove sono (nella stessa stanza, nella stessa città, lontani);
   - quando (la stessa sera, oppure ognuno quando può).
2. Aggiungere a D10 un'opzione **(0) Lo stesso tavolo**: la serata in casa dell'utente, col suo gioco e il portale su un secondo schermo. Impegno: nessuno, o S per una pagina «da tavolo» del portale. Se gli amici sono vicini, è la prima cosa da provare. Costa meno di P2 e P12, e dice subito se la serata piace.
3. Se la risposta a D9 è «nessuno, per ora», dirlo apertamente. Allora la F7 utile è solo ciò che serve a un giocatore: D9 (b), le due Britannie dell'utente. Non conviene costruire subito account, inviti e gettoni (vedi M1).

### G3. La staffetta, così com'è scritta, lascia chi arriva senza memoria e dà il finale a uno solo

**Dove.** §3.3, righe 203-227; regole 4 e 5, righe 117-118; D39, riga 726; F7.3, riga 405.

**Perché.** *Ultima VI* non ha un registro delle missioni. Gli indizi stanno nella testa del giocatore: le parole d'ordine, i mantra, dove sono le rune, che cosa ha detto il tale. Sono le conversazioni a portarli. Chi prende il turno senza averle sentite non sa che cosa fare. Il documento invece dice due cose.

- «Le conversazioni [...] non lasciano mai lo spazio del giocatore» (riga 117).
- «Appunti, conversazioni e ritratti sostitutivi mai» (riga 118; D39, riga 726).

Nella staffetta non è scritto di chi sia lo spazio. Se è di chi gioca il capitolo, il giocatore dopo non ha né le conversazioni né gli appunti di quello prima.

Nell'originale va peggio. (`mappa/studio/TELEMETRIA.md:326`). Una staffetta nell'originale passa di mano senza nessuna traccia di ciò che i PNG hanno detto.

Poi c'è il finale. Il documento esclude «un giocatore che finisce la trama per tutti» per il mondo unico (D3 d, riga 503). Nella staffetta però succede proprio questo: chi ha il turno quando la compagnia arriva al Codex gioca da solo la pagina più amata del gioco. Le parole «Report thy feat unto Lord British at Origin Systems!» (`L:ending.lua:490-492`) le legge lui, e lo dice anche D35 (a), riga 702. Lo stesso vale per i momenti forti: il primo incontro con Lord British, la Sfera, le lenti. Una regola sui turni («una sera, un giorno di Britannia, o fino a un traguardo», riga 205) non lo risolve.

**Proposta.**

1. Scrivere che **la staffetta ha uno spazio suo, comune ai suoi giocatori**. Tutti hanno la loro copia del gioco, e il vincolo vale (regola 3). Lì stanno conversazioni, appunti e quaderno, visibili a chi partecipa e a nessun altro. Va detto come eccezione esplicita alle regole 4 e 5, e chiesto all'utente.
2. **Un «passaggio di consegne»** alla fine di ogni capitolo: tre righe libere di chi lascia («ho parlato con Gwenneth della balestra; manca la chiave di Papà; non andate a Destard di notte»). Così si giocava davvero quando ci si passava il dischetto.
3. Per l'originale, dire chiaro che la staffetta non ha il registro delle conversazioni. Il passaggio di consegne scritto diventa obbligatorio.
4. **Il finale insieme**: quando il capitolo arriva alle lenti o al Codex, la staffetta si ferma. L'ultimo capitolo si gioca allo stesso tavolo (G2) o «al tavolo» (§3.6). In ogni caso a tavolino, mai da soli. Lo stesso, se piace, per due o tre momenti scelti prima. Impegno: nessuno nel codice, una regola nella Sala.
5. In P12 (riga 388), provare proprio questo: un cambio di mano a metà di una missione con indizi, per esempio Stonegate o il mantra dei santuari. Non serve un capitolo qualsiasi.

---

## Medi

### M1. «Due Britannie una accanto all'altra» alla fine della F7.1 è una promessa che i dati non reggono

**Dove.** §1, riga 28; §3.1, riga 172; F7.1, riga 403; §5.1, riga 433.

**Perché.** Il documento stesso dice che la cronaca del portale dell'utente ha **zero partite** (riga 433; `mappa/studio/PROGETTO_F6.md:1688`). Alla fine della F7.1, dopo 4-7 sessioni (riga 403) di account, MariaDB, pubblicatore e pagine, l'utente vede una Britannia con una puntata e un'altra vuota. Per un pubblico che ancora non c'è (G2).

**Proposta.**

- Riscrivere la riga 28 com'è:
- Spezzare la F7.1. Prima la pagina «Annali» dentro il portale di oggi, che legge gli spazi dell'utente (S-M). Poi gli account col Core, **quando D9 ha dato un nome**.
- La F7.0 (backup, `stato_di`) resta subito com'è: ha senso da sola.

### M2. Il bardo che canta di altri: è Iolo, e il documento vieta Iolo

**Dove.** §3.4, punto 1, riga 233; F7.4, riga 406 («Iolo canta di "un altro straniero"»); D23 (a), riga 626; D38, R8, riga 717.

**Perché.** D23 (a), la consigliata, dice: battute nuove solo dal fuoco fatuo, da Seggallion, dal bardo, da una locandiera; «Mai Lord British, **i tre compagni**». R8 vieta di «riscrivere la voce [...] dei compagni». Ma il bardo **è Iolo**: «Il bardo è Iolo (4) se è nella compagnia» (`mappa/studio/TELEMETRIA.md:592`). La riga 406 lo dice per nome. Le due consigliate si contraddicono. Il canto della F6.7 è già un'eccezione accettata, ma per le imprese **dell'Avatar stesso**.

C'è anche un nodo di spoiler. Il canto della F6.7 non svela niente perché canta solo ciò che la Cronaca di quel giocatore racconta già (`TELEMETRIA.md:587`). Le imprese di un altro, invece, sono quasi tutte cose che chi ascolta non ha ancora fatto: una runa, un santuario, un sotterraneo. Filtrarle con il livello di spoiler globale («Nessuno, Prudente, Tutto», `PROGETTO_F5.md`, §6.2, proposta 5) non basta. «Prudente» lascerebbe passare il nome di un sotterraneo che chi ascolta non ha mai visto.

**Proposta.**

- In D23 scrivere l'eccezione per nome: «Iolo canta, come nella F6.7, ma solo strofe nate dai nostri modelli. Non parla d'altro».
- Per le imprese altrui, una regola più stretta. Si canta solo ciò che chi ascolta **ha già visto o fatto**: un luogo già visitato, una runa già presa. Oppure lo si canta in modo vago, senza nomi («un altro straniero ha vinto un santuario»).

### M3. Il pianificatore delle lune «per darsi appuntamento ai portali» non funziona con mondi separati

**Dove.** §3.1, riga 153; F7.1, riga 403; D25 (a), riga 638.

**Perché.** La ricerca da cui viene l'idea lo dice: «**In un mondo condiviso** le lune sono le stesse per tutti: un appuntamento [...] è un incontro scritto nel cielo del gioco» (`f7/fedelta.md:277`). Il documento invece mette il pianificatore comune nella F7.1, cioè nelle Britannie sorelle. E D25 (a), la consigliata, dice che «il tempo del gioco resta di ogni partita». Le fasi delle lune dipendono dal giorno del mese di ciascuna partita (`PROGETTO_F5.md`, §6.2, proposta 1). Quindi nella Britannia di Marco Trammel è piena e in quella di Elena è nuova. Un appuntamento al portale non vuol dire niente.

**Proposta.** Togliere il pianificatore comune dalla F7.1, oppure dire che cosa mostra: le lune **di ciascuno**, una accanto all'altra, senza appuntamenti. Rimetterlo nella F7.7, se arriva la Britannia condivisa con un orologio comune (D25 c o d).

### M4. Il fuoco fatuo «vale»: nell'originale non è dimostrato, e la casa del fuoco fatuo è lontana

**Dove.** §3.4, punto 5, riga 237; D21 (a), riga 613; D23 (a), riga 626; F7.4, riga 406.

**Perché.** Nell'originale un dialogo è un listato compilato nei file del gioco (`CONVERSE.B`). Non può leggere da fuori «l'ultimo messaggio di un amico». Per farglielo dire bisogna **ricostruire i file del gioco** di quel giocatore fra una sessione e l'altra, col messaggio dentro. È la D21 (c), «una build per giocatore» (riga 615), che il documento non consiglia. Oppure bisogna scrivere nel salvataggio, che D6 rimanda. Nessuna ricerca spiega come; è una mia deduzione dal formato. La frase «vale, perché passa da un dialogo» (riga 237) promette a un amante dell'originale una cosa che oggi non c'è.

C'è anche un problema di esperienza. Il fuoco fatuo che parla è uno solo, il PNG 201 (`src/converse/B102_Wisp.u6s:1-2`), «dell'isola» (`f7/fedelta.md:293`). Andarci ogni volta per leggere la posta è un viaggio che nel gioco si fa una volta sola.

**Proposta.**

- Scrivere: «in ScummVM, con un aggancio che legge un file; nell'originale solo con una build per giocatore, da provare».
- Aggiungere la prova accanto a P8 (riga 384).
- Tenere il fuoco fatuo per messaggi rari e importanti, non come cassetta della posta.

Un'osservazione in positivo, che il documento non usa: Xorinia è il corriere giusto per una ragione più precisa di quella detta. Chiede «Do 'you' have memory of previous discussions with 'myself?'». Poi dice di non capire «how each unit of life here can have different memories», e che deve sempre rispiegarsi (`B102_Wisp.u6s:17`, `:24`). Per lui tutti gli Avatar sono «Britannia». Può quindi riferire a uno ciò che gli ha detto un altro, senza sapere che sono due. La cornice è già scritta da Origin.

### M5. Il dal vivo: fuori dal combattimento gli amici guardano

**Dove.** §3.6, righe 268-293, in particolare 275, 281 e 285; D4 (a), riga 507; D34 (a), riga 696.

**Perché.** Il telecomando dà agli amici il turno **solo in combattimento** (righe 268, 275, 281). Fuori, «la compagnia segue l'Avatar», e i dialoghi «sono per una persona alla tastiera: parla l'Avatar, gli altri guardano» (riga 285). Ma in *Ultima VI* si passa molto più tempo a parlare, viaggiare, leggere e cercare che a combattere. Con le consigliate, tre amici passano la serata a guardare un ospite che scrive parole chiave. In più, un combattimento col modo «comando» per ogni membro, con tre persone in rete che devono rispondere a turno, è più lento di quello che già conosciamo da soli.

Il documento lo vede (riga 285) ma non propone niente.

**Proposta.** Dare agli amici dei **ruoli anche fuori dal combattimento**, fuori dal motore, come si faceva al tavolo nel 1990:

- il **cartografo**, con la mappa dal vivo del portale;
- lo **scrivano**, che tiene il quaderno comune delle parole chiave e degli indizi;
- il **lettore del Compendio**, che cerca incantesimi e reagenti nel Manuale.

Poi la tastiera che passa di mano **per scena**, non solo per turno: «tu parli con Lord British, io guido nelle fogne». Il Compendio dà già la squadra a quattro, «un guerriero, un bardo e un mago» (p. 12): Dupre, Iolo e Shamino a tre amici, come propone D34 (a). Dirlo nella scheda la rende più chiara.

### M6. La Britannia condivisa: un giocatore per volta, e due righe che si contraddicono

**Dove.** §3.7, passo 2, riga 314; P6, riga 382; D31 (a), riga 676; il gradino 5, riga 307; F7.7, riga 410; D27 (a), riga 653.

**Perché.** Ci sono due problemi.

1. **Il lucchetto.** «Un giocatore per volta in un mondo, col lucchetto» (riga 314). Vuol dire che se Marco gioca il venerdì sera, Elena quella sera non può. Con quattro amici che giocano tutti la sera, ci si pesta i piedi a ogni fine settimana. Il documento però propone anche una fusione «a tre vie dalla stessa base» (P6, riga 382; D31, riga 676), che serve proprio quando due sessioni partono dallo stesso mondo **insieme**. Le due cose non stanno insieme. O si gioca uno per volta, e allora la fusione è più semplice. O si gioca in parallelo, e allora il lucchetto non serve, ma servono regole per i conflitti: due giocatori che prendono lo stesso forziere.
2. **I PNG morti.** Il quinto gradino, e la riga 410, dicono «i PNG morti, con il ripristino». È la D27 (b). La consigliata è la D27 (a): «la morte [...] resta nella parte di chi l'ha ucciso» (riga 653). La roadmap fa la non consigliata.

**Proposta.**

- Scrivere l'esperienza nella scheda («quando gioca uno, gli altri aspettano») e mettere una decisione: uno per volta, oppure in parallelo con la regola «chi chiude prima vince; le cose scarse le decide la Sala» (D40 a).
- Correggere il gradino 5 e la riga 410 secondo D27 (a), oppure dire che il gradino esiste solo se si sceglie D27 (b).

### M7. Il vocabolario chiuso anche nella Sala è troppo stretto per pochi amici

**Dove.** §3.4, punto 2, riga 234; D22, righe 618-622.

**Perché.** Il vocabolario chiuso alla Demon's Souls ha senso **dentro il gioco**: lì tutto ciò che si legge l'ha scritto Origin (riga 248). Ma la consigliata lo mette anche nel libro dei viandanti della Sala («Prima sul sito», riga 234), per «non chiede[re] moderazione». Con due-sei amici invitati (D9 a) la moderazione non è un problema. E ciò che si faceva nel 1990 con *Ultima VI* era scambiarsi indizi a parole: «come si entra a Stonegate?». Con «Pericolo», «A sinistra» e «Torcia» non si chiede aiuto.

**Proposta.**

- Nella Sala, **testo libero** (D22 b), con lo spoiler di chi legge e un pulsante «chiedi un indizio» a cui risponde chi è più avanti.
- Il vocabolario chiuso **solo** per ciò che entra nel gioco: eco, libro nell'originale, fuoco fatuo. Si può fare tutte e due: (a) nel gioco e (b) nella Sala.

### M8. Il kit di differenze «inutile senza la copia» contiene la traduzione leggibile

**Dove.** §3.2, riga 183; D11 (a), riga 553.

**Perché.** Il kit è descritto come «differenze rispetto ai file originali, inutili senza la copia». Per gli eseguibili e la grafica è vero. Ma la parte che conta della build italiana sono i testi: dialoghi, libri, narrazione (riga 183). Una differenza fra un testo inglese e uno italiano **contiene il testo italiano intero**, e si legge senza il gioco. Il testo italiano è nostro, ma traduce Origin riga per riga. Il vincolo dice che i testi di Origin, «anche i `.po`», non vanno mai in un repository o in una pagina pubblica (riga 116). Un kit dato a pochi non è pubblico, ma non è neanche «inutile senza la copia». L'utente deve decidere sapendolo. Che i testi si leggano nella differenza è una deduzione sul formato, da verificare quando il kit esiste.

**Proposta.** Riscrivere la riga 553 così: «le parti binarie sono inutili senza la copia; **i testi italiani si leggono anche senza**». Poi lasciare la scelta all'utente, con accanto D11 (b) e D11 (d), che non fanno uscire nulla.

---

## Lievi

### L1. «La staffetta è la forma più fedele»: lo è al motore, non all'Avatar

**Dove.** §3.3, riga 207.

**Perché.** In *Ultima* l'Avatar è chi gioca. Lord British lo riconosce con una domanda sul Compendio, cioè sulla copia di chi siede alla tastiera (`src/converse/A005_Lord_British.u6s:17`). Il finale parla alla persona vera: «Report thy feat unto Lord British at Origin Systems!» (`L:ending.lua:490-492`). Nella staffetta l'Avatar «Rinaldo» lo gioca Elena. Le Britannie sorelle sono più fedeli a questo.

**Proposta.** Scrivere «la più fedele al motore e alla storia». Per l'identità dell'Avatar, la più fedele resta la Britannia di ciascuno.

### L2. L'Albo dei giorni ha già una cornice di Origin

**Dove.** §3.1, riga 153; D24 (a), riga 632.

**Perché.** Il finale conta anni, mesi e giorni, e chiede di riferirli: «Thou hast completed Ultima VI: The False Prophet, in [...]» e «Report thy feat unto Lord British at Origin Systems!» (`L:ending.lua:437-492`, verificato). Il documento cita le righe ma non usa la cornice.

**Proposta.** Chiamare la colonna dei giorni dell'Albo «Riferito a Lord British». Nessuna classifica: è la risposta, trent'anni dopo, all'invito del gioco.

### L3. «La Sala dice chi ha causato ogni perdita» di karma rischia di fare del karma un punteggio

**Dove.** §3.3, riga 217; D32 (a), riga 684; R4, riga 717.

**Perché.** R4 vieta «il karma come punteggio». Un conto per persona delle perdite di karma è una classifica alla rovescia, una lavagna delle colpe. Il bardo stesso tace il karma che scende (`TELEMETRIA.md:589`).

**Proposta.** Il «chi» compare solo come riga del racconto nel capitolo («Nel capitolo di Elena la compagnia prese una pagnotta non sua»). Nessun totale per persona.

### L4. La locanda di Peyton ha un oste, non una locandiera; e il nome è un regalo

**Dove.** §3.4, punto 2, riga 234; D23 (a), riga 626.

**Perché.** D23 (a) parla di «una locandiera». Il libro dei viandanti sta però alla locanda di Peyton, che è un uomo: «a well-dressed man» (`src/converse/A017_Peyton.u6s:3`). In compenso il nome italiano è perfetto: «alla @Locanda del Viandante!» (`traduzione/dialoghi.po:4179-4180`). Il «libro dei viandanti» nella Locanda del Viandante si spiega da solo.

**Proposta.** Scrivere «l'oste» o «Peyton», e dire del nome.

### L5. Il bardo: «in un altro mondo», non «in terra lontana»

**Dove.** §3.4, punto 1, riga 233.

**Perché.** «Si narra, in terra lontana…»: ma in Britannia non c'è una terra lontana con altri santuari e altre rune. Nel mondo di chi ascolta, il Santuario dell'Onestà è ancora dei gargoyle. Il gioco ha già le parole giuste. Seggallion viene da «A land unfamiliar to you, I'm sure» (`src/converse/B063_Seggallion.u6s:27`). La Sfera porta «in mondi diversi dal proprio» (Compendio, p. 13, verificato in `compendio_1.json`).

**Proposta.** Scrivere la cornice dei modelli come «In un altro mondo, si narra…», e farlo dire anche a D23.

### L6. Seggallion come compagno dell'amico in visita

**Dove.** D34, righe 694-698.

**Perché.** La D34 (b) propone «uno straniero suo, alla maniera di Seggallion» (M, dopo P10). Seggallion stesso è un cavaliere di un altro mondo che chiede di unirsi: «if I could I would like to join you on your quest» (`B063_Seggallion.u6s:75`), con il `JOIN` alla riga 100. Si unisce già alla compagnia. Senza testo nuovo, è il compagno naturale per un amico che «viene da un'altra Britannia».

**Proposta.** In D34 (a) aggiungere: fra i compagni che l'amico può prendere, Seggallion è quello che ha già la storia giusta.

### L7. Le lenti del finale: citare anche la prima, e legarla al gargoyle

**Dove.** D35 (b), riga 703; D36 (a), riga 707.

**Perché.** D35 (b) cita `L:ending.lua:279-308`, cioè la lente convessa data a Draxinusom. Ma la lente concava a Lord British è prima: «You pick up the concave lens and pass it to the King» (`L:ending.lua:160`). Nell'originale le dà tutte e due l'Avatar. La variante «a due» è bella proprio se la lente convessa la dà l'amico che guida un gargoyle (D36 a, Beh Lem: «To not leave until there is peace between our races», `src/converse/B065_Beh_Lem.u6s:174`).

**Proposta.** Citare `:160` e `:279-308`, e scrivere il legame con D36.

### L8. L'eco dei luoghi: in *Ultima VI* le scritte si guardano, non compaiono da sole

**Dove.** §3.4, punto 4, riga 236; F7.4, riga 406.

**Perché.** Nell'originale un testo compare quando lo si chiede: si guarda un cartello, si legge un libro, si parla. Il motore apre la scritta solo all'uso o allo sguardo (`N:usecode/u6_usecode.cpp:2650-2680`, cartelli e libri). Non c'è un testo che compare entrando in un luogo. Una pergamena che parla da sola quando si arriva a Despise è più da gioco moderno che da *Ultima VI*. Questa è una mia lettura di stile.

**Proposta.** Far leggere l'eco come il canto, **al bivacco**, o quando si guarda (L) una cosa vicina all'ingresso. Oppure dire che è una scelta, accanto all'entrata automatica.

### L10. L'italiano: chiaro nelle schede, troppo tecnico nelle decisioni

**Dove.** §1, riga 24 (un paragrafo di sette frasi lunghe); §3.6, tabella righe 272-279; D5, D17, D19 e D40; «Le parole», riga 72.

**Perché.** Il testo è quasi sempre in frasi brevi e chiare. Ma molte decisioni che l'utente deve prendere usano parole che non spiega: «gettone», «biglietto HMAC», «WebSocket», «lockstep», «contenitore», «XDG», «Core», «MUD», «fusione a tre vie», «per insiemi». L'utente legge in italiano e vuole documenti chiari. 45 decisioni con queste parole lo spingono a dire «vanno bene tutte», come nella F6 (vedi «In breve»).

**Proposta.**

- Aggiungere a «Le parole» (riga 72) una riga per ciascuna di quelle parole.
- Nella sintesi, spezzare la riga 24 in tre frasi.
- In testa al §7, separare le **6 decisioni da prendere adesso** (D0 di G1, D9, D1-D3, D41) da quelle «per dopo». Le altre 39 possono aspettare il passo che le usa, come il documento dice già alla riga 34.

---

## Che cosa regge (verificato)

Ho riletto nelle fonti queste affermazioni del documento, e tornano:

- Lord British che riconosce l'Avatar dal Compendio (`A005_Lord_British.u6s:17`).
- Il Falso Profeta, uno solo (`B070_Valkadesh.u6s:74-76`).
- Iolo e l'ordine del re (`A004_Iolo.u6s:85`).
- Beh Lem che si unisce (`B065_Beh_Lem.u6s:174`).
- Seggallion venuto da un altro mondo (`B063_Seggallion.u6s:23-79`).
- Il fantasma muto di Quenton (`A091_Quenton.u6s:8-19`) e la Locanda Infestata (`dialoghi.po:23344`).
- Xorinia tramite fra i piani, che preferisce l'informazione alla materia (`B102_Wisp.u6s:24`, `:38`, `:46`).
- La Locanda del Viandante di Peyton a Britain (`A017_Peyton.u6s:21`; agenda a 330,432 in `W:dati/personaggi.json`).
- L'ultimo atto navale di Trebor (`A072_Trebor.u6s:26`).
- La compagnia del Compendio, p. 12, e i portali rossi «in mondi diversi dal proprio», p. 13.
- La morte con «KAL LOR!», la compagnia risorta e il tempo che avanza fino a Lord British sul trono (`L:actor.lua:3910-3974`).
- Il furto che costa karma in superficie (`L:actor.lua:2471-2473`).
- Il turno del compagno in modo comando (`L:actor.lua:2125-2131`).
- Il finale che conta i giorni (`L:ending.lua:437-492`).
- Il canto che tace sconfitte e gargoyle uccisi (`TELEMETRIA.md:589`).

L'impianto di fondo è giusto e rispettoso. Niente guerra fra giocatori, mai umani contro gargoyle (R2). Il karma uno, della compagnia. La morte come nell'originale. Il finale intatto. Nessun testo di Origin cambiato. L'originale tenuto dentro. Le nove linee rosse sono quelle che un appassionato sottoscrive, **una volta chiarito che cosa l'utente intende per «persistente»** (G1).

FINE
