# F6 — Fili sciolti: le piccole missioni lasciate a metà dall'originale

*Seconda stesura, 8 ottobre 2026. Sostituisce quella del 7 ottobre (copia di lavoro in `scratchpad/f6/fili/fili_prima_stesura.md`).*

Ricerca per il progetto della F6, oltre a **Matt** (proposta 15) e alle **rune restituite** (22), già approvate (`mappa/studio/PROGETTO_F5.md:1166-1175`) e sviluppate in `mappa/studio/_lavoro/f6/missioni.md`. Non ripropone ciò che è già fatto: Quenton (F3, `traduzione/bug_originali.md:108-115`); la colletta, Tobatha, Farmer Nash, Papà, Shubin, Beh Lem, Cullen e Glen (F5.7, `traduzione/bug_originali.md:139-181`); Penumbra veggente (F5.7, `mod/converse/A041_Penumbra.u6s:2-10`).

Impegno come nella F5 (`mappa/studio/PROGETTO_F5.md:1083`): **S** = una sessione di lavoro, **M** = da due a quattro, **L** = un lavoro lungo. Tutte le chiusure proposte sono **solo dialoghi** (`mod/converse/`): valgono in ScummVM e **non toccano il motore**. Usano soltanto istruzioni che i listati originali usano già nell'originale: bit di altri PNG, `OBJINPARTY`, variabili 20, 21 e 26, `ADDKARMA`/`SUBKARMA`, oro pagato dall'Avatar. Rispettano le regole comuni (`PROGETTO_F5.md:1065`, `1075-1078`; `PROGETTO_F6.md:111-116`): PNG esistenti, bit liberi verificati, parole chiave nuove di al più quattro lettere, oggetti presi dal portatore, karma nuovo una volta sola, niente `IF` annidati, testi in inglese nel listato e al «voi» in `traduzione/dialoghi.po`.

## 0. Che cosa cambia rispetto alla prima stesura

- **La prova P-F1 è fatta**: nell'originale si parla con Artegal, il ferito di Cove, e anche con Gertan (§3). Il filo di Lazeena non ha bisogno di passare da Sasha.
- **L'epilogo di Skara Brae non è più qui**: è il lotto R2 delle reazioni (`mappa/studio/_lavoro/f6/reazioni.md:273-292`; `PROGETTO_F6.md:299`). Resta una nota per R18 (§10).
- **Due fili nuovi**, trovati rileggendo tutto: *Il demone del deserto* (de Hugh e Sin'Vraal, §4.5) e, di riserva, *L'aeronauta di Minoc* (§4.7). **Due minori nuove**: le «verità» su Captain John e i guanti di Nan (§5).
- **Correzioni**: i mazzi di fiori in superficie sono 25, non 10, e uno sta già davanti alla cripta di Beyvin (§4.3). La prova «tesoro trovato» di Sylaina usa l'oggetto 389, come il catalogo. Manrel può chiedere come prova la Runa dell'Onestà. Sylaina ha un corteggiatore, Sionnach, e la chiusura ne tiene conto (§4.4). Il pezzo 403 di Bonn è già negli indizi, la nota è caduta.
- `PROGETTO_F6.md` cita la prima stesura per numero di riga (`PROGETTO_F6.md:63`, `138-155`, `299`, `334-363`, `544`, `558`): quei rimandi vanno aggiornati. Le decisioni conservano i numeri D-F1 e D-F3...D-F7 (D18-D23 di `PROGETTO_F6.md`). D-F2 cambia argomento e D-F8 è nuova (§12).

---

## 1. In breve

Non c'è un altro caso «alla Quenton»: ogni bit scritto da un dialogo è letto da qualcuno (§2). I fili sciolti veri sono altrove: richieste a cui nessuno risponde, consegne mai verificate, persone che si cercano senza saperlo, un piano annunciato e mai smentito.

Le sei migliori, per valore su impegno:

| # | Filo | Che cosa lascia a metà l'originale | Chiusura proposta | Impegno | Valore |
|---|---|---|---|---|---|
| 1 | **La colomba di Cove** (Lazeena e Artegal) | Lazeena canta del suo Artegal, partito per il Santuario della Compassione e mai tornato; lui giace ferito e senza nome a Cove | sentito il nome di Lazeena, Artegal ha un attimo di lucidità; Lazeena, saputolo, canta di sollievo | S | alto |
| 2 | **Troppo tardi?** (il Fabbricante gargoyle) | tre gargoyle indicano la cura del suo lutto, le catacombe dei tre principi; lui non crede che l'Avatar farà nulla | dopo le tre statue, l'Avatar gli porta ciò che hanno insegnato e lui torna al lavoro | S | alto |
| 3 | **I fiori per Beyvin** (Manrel) | Manrel affida i fiori per la tomba e poi «spera» che siano arrivati | a Moonglow, città dell'Onestà, lo chiede: chi mente con i fiori nello zaino perde karma | S | medio |
| 4 | **La carta di Nathaniel** (Sylaina) | la vedova del pirata ha perso il medaglione con la carta; la carta arriva all'Avatar e porta al tesoro | trovato il tesoro, l'Avatar glielo dice e, se vuole, le dà una parte dell'oro | S | medio |
| 5 | **Il demone del deserto** (de Hugh e Sin'Vraal) — *nuovo* | de Hugh vuole un esercito per uccidere il «demone» Sin'Vraal; Koranada manda l'Avatar a «osservare che cosa crede sia il coraggio» | chi ha conosciuto Sin'Vraal racconta a de Hugh chi è davvero; de Hugh rinuncia, Koranada lo nota | S | medio |
| 6 | **Le due sorelle** (Karina e Penumbra) | Karina chiede notizie della sorella e crede a qualunque «sì» | Penumbra manda un saluto; Karina distingue chi l'ha incontrata davvero | S | basso-medio |

Di riserva: **L'aeronauta di Minoc** (§4.7, S, basso-medio). Sette minori sono al §5. Il fuoco fatuo (voce 11 di `mappa/ricerca/revisione.md`) non è un filo sciolto (§6). Gli scarti, con il motivo, sono al §8.

---

## 2. Metodo e controlli sistematici

**Lettura.** Ho riletto tutti i 200 listati (`src/converse/*.u6s`), con i 22 di `mod/converse/` al posto degli originali. Per leggerli tutti ho tolto solo le righe di servizio (`WAIT`, `JUMP`, i cicli delle botteghe). Ho poi riaperto per intero i listati delle candidate e ogni riga citata qui.

**Bit scritti e mai letti** (come il bit 7 di Quenton prima della F3). Un controllo automatico su tutti i listati, con i `mod` che prevalgono, ne trova uno solo: il **bit 5 di Lord British** (`src/converse/A005_Lord_British.u6s:160`). Lo legge il motore, perché senza quel bit la Sfera delle Lune non si usa (`scummvm-it/engines/ultima/nuvie/usecode/u6_usecode.cpp:1196`, costante `0x20` in `usecode/u6_usecode.h:38`). Nel Lua l'unica scrittura è quella di *Seance* sul bit 7 di Quenton (`scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/magic/circle_05/seance.lua:5-8`), il caso chiuso dalla F3. Le altre chiamate sono il comando di debug `altcode_242` (`scripts/common/common.lua:251-275`). **Letti e mai scritti**: il bit 0 di Mortude (`src/converse/B002_Mortude.u6s:7`, difetto noto: `traduzione/bug_originali.md:142`) e il menu segreto di Iolo, che usa bit variabili (`src/converse/A004_Iolo.u6s:187-203`). Non ci sono altre condizioni morte da riannodare.

**Parole evidenziate senza chiave.** Ho confrontato le `@parole` con le chiavi dello stesso listato. Restano solo i casi già noti e già risolti nella traduzione: *@Marissa* di Le'nard e *@leave* di Blaine (`traduzione/bug_originali.md:66-67`), *@leave* di Sentri, che rimanda alla chiave del compagno da congedare, e *@curing*/*@raise* dei guaritori, rese con parole che le chiavi italiane prendono.

**Bit liberi.** Li ho verificati per ogni PNG coinvolto su tutti i listati, su `mappa/web/dati/catalogo.json`, `traguardi_nuovi.json`, `traguardi_generali.json`, `indizi.json` e `album.json`, sul Lua e sul C++. Nel C++ l'unica lettura di un bit preciso è quella di Lord British; `misc/live_state.cpp:310` esporta tutti i byte senza interpretarli. La tabella è al §9.

**Che cosa i dialoghi sanno fare nell'originale**, perché lo fanno già i listati originali:
- leggere il karma (variabile 20, `src/converse/A065_Tara.u6s:180`) e la lingua gargoyle (variabile 21, `src/converse/B073_Goodscrafter.u6s:7`);
- leggere la **sacra missione** (variabile 26), che l'Altare della Singolarità legge e scrive (`src/converse/B101_Singularity.u6s:13`, `123-124`);
- sapere se un PNG è nei paraggi (`NPCNEARBY`, `src/converse/B048_Sylaina.u6s:7`) o nella compagnia (`INPARTY`, `src/converse/A045_Stelnar.u6s:17`);
- cercare un oggetto in tutta la compagnia (`OBJINPARTY`, `src/converse/A033_Mariah.u6s:39`).

I numeri delle variabili sono quelli di `scummvm-it/engines/ultima/nuvie/core/converse.h:62-75`.

---

## 3. La prova nel gioco: si parla con Artegal (P-F1)

**La domanda** (`PROGETTO_F6.md:351`, `558`): Artegal giace in un letto di Cove con l'aspetto di «persona che dorme». L'originale lo lascia parlare? La regola 9 della F6 dice che chi dorme non risponde (`PROGETTO_F6.md:116`).

**Che cosa dice il salvataggio.** Nel salvataggio del pacchetto (`ul6/SAVEGAME/OBJLIST`) i quattro feriti (attori 122-125) hanno lo **stato 0x00**, cioè non addormentati, e il **lavoro 0x0e**, cioè immobili. La loro figura è l'oggetto 146, la persona sdraiata. Nuvie rifiuta il dialogo solo con lo stato «addormentato» (bit 0x04), la paralisi, il cadavere o certi allineamenti (`scummvm-it/engines/ultima/nuvie/core/events.cpp:603-608`). Il lavoro 0x0e (`actors/u6_work_types.h:44`) non c'entra; il sonno vero è il lavoro 0x91 (`:61`). Gertan, che Geoffrey manda a cercare (`src/converse/A007_Geoffrey.u6s:41`), è nello stesso stato.

Ho usato una copia di `build/ul6` con il salvataggio del pacchetto e ho spostato **solo la posizione** di Artegal e Gertan accanto all'Avatar, nella sala del trono (OBJLIST 0x100 + 3 × attore). Stato e lavoro sono rimasti invariati (0x00 e 0x0e).
- **Parla-** verso Artegal: compare il suo ritratto, sotto il nome «persona che dorme», con la descrizione «Vedete un uomo coperto di cicatrici, il volto segnato dall'agonia». Alla parola *nome* risponde con una delle sue frasi («La testa mi martella come un tamburo…»).
- **Parla-** verso Gertan: «Buon (coff) giorno… Come vi chiamate?».
- Schermate in `scratchpad/f6/fili/s5.png`, `s7.png`, `s9.png`. Processi chiusi, copia cancellata.

**Esito.** Nell'originale si parla con Artegal. In ScummVM vale lo stesso, per lo stato 0x00. Il messaggio non deve passare da Sasha, che resta un aiuto facoltativo. La prova mostra anche che sullo schermo il suo nome non compare mai, perché nessun listato gli accende il bit 0: la chiusura del §4.1 lo accende.

---

## 4. Le schede

### 4.1 La colomba di Cove (Lazeena e Artegal) — S, valore alto

**Prove.**
- Lazeena, la cantastorie di Britain, si presenta come «la Colomba» venuta da Cove (`src/converse/A019_Lazeena.u6s:14-19`). Nella sua rima del Santuario della Compassione il suo *Artagel* «partì per cantarvi una mattina» (`:33`), «doveva tornare a casa già da settimane» (`:41`) e «ancora non ha fatto ritorno» (`:35`, `:43`). Alla parola *arta* risponde solo «Egli è un guaritore, sapete» (`:45-47`).
- La traduzione ha già riconosciuto l'errore di Origin: *Artagel* è il PNG **Artegal** (B024), con le chiavi `arte,arta` (`traduzione/bug_originali.md:73`; `traduzione/dialoghi.po:4346-4351`, `4372-4375`).
- Artegal (PNG 123) è «un uomo coperto di cicatrici, il volto segnato dall'agonia» e dice solo lamenti a caso: «Troppi… erano troppi…» (`src/converse/B024_Artegal.u6s:3-18`). Non accende nessun bit. Giace a 570,364 accanto a Gilron, Gertan ed «ed» (`mappa/web/dati/personaggi.json`, voci 122-125).
- I letti sono quelli dei superstiti della spedizione di dieci uomini al Santuario della Compassione (`src/converse/A007_Geoffrey.u6s:19-27`; `B025_Gertan.u6s:36-38`; `B028_Ahrmaand.u6s:51-57`). Per Sasha «solo il tempo» può aiutarli (`B027_Sasha.u6s:50-58`).
- Lazeena lavora dalle 10 alle 22 alla Taverna del Cinghiale Blu (382,402), dorme dall'1 alle 10 (`personaggi.json`, voce 19).

**Che cosa chiede il gioco.** Niente, ed è il punto: la donna che lo aspetta e l'uomo ferito stanno a due città di distanza, e nessun dialogo li collega.

**Chiusura proposta.** Non guarisce Artegal: Sasha dice che servirà il tempo.
1. **Artegal**: nuove chiavi `laze,dove` (it. `laze,colo,dove`). Narrazione e risposta: *His eyes clear for a moment. "Lazeena... my Dove... She waits for me in Britain. Tell her I live. Tell her I will come home..." Then the fever takes him again.* (it. *Per un istante gli occhi gli si schiariscono. «Lazeena… la mia Colomba… Mi aspetta a Britain. Ditele che sono vivo. Ditele che tornerò a casa…» Poi la febbre se lo riprende.*) Accende i bit 0 e 1 di Artegal: da qui il suo nome compare. Le volte dopo: *"Tell my Dove..." he murmurs.*
2. **Lazeena**: alla chiave `arta` (it. `arte,arta`), con il bit 1 di Artegal e senza il proprio bit 1, canta una strofa in rima nel suo stile. Per esempio *"He lives! In Cove he lies, by the fever torn, / yet home to his Dove he'll come one morn."* (it. *«È vivo! A Cove giace, dalla febbre consumato, / ma alla sua Colomba un mattino sarà tornato.»*), poi *"Thou hast given me back my song."* Dà `ADDKARMA 5` e accende il proprio bit 1. Le volte dopo: *"When the fever breaks, he'll come home, and we shall sing together again."* Senza il bit di Artegal resta la risposta di oggi. La strofa non promette che lei parta: i dialoghi non spostano i PNG (`PROGETTO_F5.md:1065`).
3. *Facoltativo*: **Sasha**, alle chiavi nuove `arte,laze` (le sue chiavi italiane non le usano: `dialoghi.po:34627-34757`), indica il letto. *"The scarred one? In his fever he calls a woman's name... Lazeena, I think."* Non usa bit. Serve perché i feriti non hanno nome sullo schermo.

**Bit e karma.** Artegal 0 e 1, Lazeena 1. Karma +5 una volta sola.

**Costo e motore.** S, solo dialoghi. Byte del listato decompresso: Artegal da 245 a circa 600, Lazeena da 2052 a circa 2500, Sasha da 3547 a circa 3700.

**Certo**: testi, posizioni, bit, e che nell'originale si parla con Artegal (§3). **Da provare**: il collaudo normale. **Italiano**: la strofa deve rimare, come fa già la traduzione delle canzoni di Lazeena (`dialoghi.po:4292-4295`, `4307-4314`).

### 4.2 Troppo tardi? (il lutto del Fabbricante gargoyle) — S, valore alto

**Prove.**
- Il Fabbricante (PNG 172) parla solo a chi sa il gargoyle e porta l'Amuleto della Sottomissione; altrimenti «attende in silenzio la sua sorte» (`src/converse/B073_Goodscrafter.u6s:7-19`).
- Saluta così: «la salvezza è venuta troppo tardi» (`:21-30`). Ha perso la famiglia nei cataclismi (`:65-71`). Alla parola `suff,no,help` risponde «non credere che voi fareste qualcosa per aiutare» (`:45-47`). Al congedo aspetta che l'Avatar torni a ucciderlo (`:73-75`).
- Tre gargoyle indicano il suo dolore e la cura:
  - il **Guaritore**: «grande dolore», ma «sempre meno pazienza per la sua autocommiserazione» (`src/converse/B074_Healer.u6s:74-92`);
  - il **Cuoco**: «autocommiserazione, quando forza e lungo lavoro danno successo» (`B076_Foodmaker.u6s:58-64`);
  - l'**Armaiolo**: «disonora tutti noi abbandonando i nostri principi… al Fabbricante serve un viaggio alle catacombe», dove i santuari dei tre principi danno «nuova comprensione», e dove manda il Tempio della Singolarità (`B075_Weaponsmith.u6s:69-99`).
- L'Altare della Singolarità manda proprio l'Avatar nelle tre catacombe (`B101_Singularity.u6s:145-156`). Le statue insegnano che il controllo comincia da sé (`B090_Mondain.u6s:35-55`), che la passione va diretta (`B091_Minax.u6s:34-52`), che la diligenza senza meta non vale nulla (`B092_Exodus.u6s:34-50`).

**Che cosa chiede il gioco.** Origin ha scritto il problema (il lutto), la cura (le catacombe) e chi deve portarla (l'Avatar, che ci va per la sacra missione). Manca solo l'incontro.

**Chiusura proposta.**
- **Condizione**: i bit 0 delle tre statue (189, 190, 191), gli stessi del traguardo «Vecchi nemici» del catalogo. Una statua accende il bit alla fine del colloquio, anche con un semplice congedo (`B090_Mondain.u6s:57-59` → `98-114`; `B091:113`; `B092:111`). In alternativa si usa la variabile 26 (sacra missione), che si ha solo dopo aver ripetuto all'altare il mantra composto con le sillabe delle tre statue (`B101:104-124`). Funziona nell'originale, ma arriva più tardi.
- **Fabbricante**: nuove chiavi `cont,pass,dili,prin` (uguali in italiano), più un ramo nella risposta `suff,no,help` (it. `soff,aiut,non`, `dialoghi.po:46707`). **Non** `cata`: per lui vuol dire «cataclismi» (`B073:69-71`), mentre per l'Armaiolo vuol dire «catacombe».
  - Narrazione: *You tell him what the three statues taught you: that control begins with oneself, that passion must be directed, that diligence needs a goal.*
  - Poi, nel suo infinito gargoyle: *"To have heard these words from the weaponsmith, and to have scorned them." / "To hear them now from the one I blamed..." / He looks at his idle claws. "To feel them remember their craft."*
  - Accende il bit 1 e dà `ADDKARMA 5`: è compassione verso il popolo nemico, il tema del gioco. Con il bit 1 il saluto cambia: *"To be crafting again, as you see, noble one."*
- *Contorno facoltativo*: Guaritore, Armaiolo e Cuoco, alla loro chiave `good`, con il bit 1 del Fabbricante dicono una riga ciascuno: *"To see him at work again"*, *"To admit he honors my master's memory now"*, *"To have cooked his first meal in a month!"* Leggono soltanto, non servono bit nuovi.

**Bit e karma.** Fabbricante 1 (usa solo lo 0). Karma +5 una volta sola.

**Costo e motore.** S per il Fabbricante, S per il contorno; solo dialoghi. Byte: Fabbricante da 1329 a circa 1900; gli altri tre crescono di circa 120 byte ciascuno (l'Armaiolo arriva a circa 5100).

**Certo**: tutto quanto citato. **Da provare**: il collaudo normale. Il listato del Fabbricante non ha `IF` annidati, e conviene restare così.

### 4.3 I fiori per Beyvin (Manrel) — S, valore medio

**Prove.**
- Manrel, cugino di Beyvin, dà la chiave della cripta e un mazzo di fiori (oggetto 139) con una consegna: «dovete portare questi @fiori e lasciarli là» (`src/converse/A040_Manrel.u6s:108-113`). Poi, con il bit 7, dice soltanto «spero che abbiate potuto consegnare i fiori» (`:79-83`).
- Alla parola `flow`: «i narcisi erano i suoi preferiti… peccato che non ne abbia trovati» (`:57-59`).
- Beyvin era «terribilmente onesto» e ora «spinge su narcisi» (`mod/converse/A041_Penumbra.u6s:46-56`); per Aganar era «l'uomo più onesto che conosca» (`src/converse/A039_Aganar.u6s:56-58`). Siamo a Moonglow, città dell'**Onestà** (`A039:42-46`).
- La Runa dell'Onestà sta fra le ossa di Beyvin, nella cripta (`mod/converse/A041_Penumbra.u6s:66-68`; catalogo, passi `runa_onesta/cripta` e `runa`: cripta a 220,148,2, runa a 219,147,2).
- In superficie ci sono **25 mazzi di fiori** (oggetto 139, `mappa/web/dati/oggetti_0.json`), più quattro nei sotterranei. Uno sta già davanti alla cripta, a 220,151,2, accanto al cartello (`oggetti_2.json`).

**Che cosa chiede il gioco.** Una consegna che nessuno verifica, una speranza lasciata appesa.

**Chiusura proposta.** Alla chiave `flow` (it. `fior,flow`) e nel ramo della cripta (`A040:79`), con il bit 7 e senza il bit 1, Manrel chiede: *"Didst thou leave the flowers at his tomb?"* (`ASKC`).
- **Sì, ma i fiori sono nello zaino** (`OBJINPARTY 139` trovato): *"Then what are those I see in thy pack?"* `SUBKARMA 5`, come la bugia a Boskin (`src/converse/A060_Boskin.u6s:144`). La bugia costa ogni volta (`PROGETTO_F6.md:111`).
- **Sì, senza fiori e con la Runa dell'Onestà (242) nella compagnia**: *"Then thou hast seen him... He'd have liked daffodils better, but thank you."* Accende il bit 1, `ADDKARMA 2`.
- **Sì, senza fiori e senza runa**: *"I hope so."* Né bit né karma: la domanda torna la volta dopo.
- **No**: *"When thou goest, leave them for me. 'Tis all I ask."*

**Limite dichiarato.** Il dialogo non sa dove sono stati posati i fiori: i dialoghi non vedono la mappa (`PROGETTO_F5.md:1065`). La runa è una prova indiretta (chi l'ha, nella tomba c'è stato), non una prova della consegna. Senza la runa vale la parola dell'Avatar, come per il permesso di Ariana (`src/converse/A013_Ariana.u6s:107-121`). È la D-F2.

**Bit e karma.** Manrel 1 (usa lo 0 e il 7). Karma +2 una volta; −5 a ogni bugia.

**Costo e motore.** S, solo dialoghi. Byte: Manrel da 1944 a circa 2500.

**Certo**: tutto. **Da provare**: il collaudo, con i tre casi.

### 4.4 La carta di Nathaniel (Sylaina) — S, valore medio

**Prove.**
- Sylaina Moorehead è la vedova del pirata Nathaniel, «andato a fondo in una tempesta» (`src/converse/B048_Sylaina.u6s:21-41`). Gli zingari le rubarono il medaglione d'oro con dentro un pezzo di carta nautica: «diceva che quella carta mi avrebbe fatta ricca… ma il medaglione era tutto ciò che mi restava di lui» (`:59-87`).
- Sandy colloca «un pirata a Empath Abbey, Nathaniel Moorehead» fra quelli della mappa (`mod/converse/A075_Sandy.u6s:45`); Homer ricorda che uno degli uomini «è morto in un naufragio» (`src/converse/B017_Homer.u6s:140`).
- Wanda: Arturos «trovò una mappa l'ultima volta che eravamo a Empath Abbey» (`B041_Wanda.u6s:57-61`). Arturos la vende all'Avatar: è il pezzo 402 (`B039_Arturos.u6s:206-266`; catalogo, passo `pezzo_402`).
- Il tesoro scavato contiene 203 monete, sette pepite, la tavola d'argento (389) e il mantello di tempesta (81) (`mappa/web/dati/oggetti_4.json`, caselle 148-162 × 212-218 del livello 4).
- Il medaglione **non esiste come oggetto** (`traduzione/oggetti.po`): non si può restituire.
- *Nuovo*: Sylaina ha un corteggiatore, il trovatore Sionnach. Con lui accanto lei congeda l'Avatar: «Non avete niente di meglio da fare? Scusateci» (`B048:7-10`). Lui: «Mi spiace far aspettare la mia cara» (`B080_Sionnach.u6s:7-18`). Dalla mezzanotte alle 3 stanno insieme a 136-137,202 (`personaggi.json`, voci 147 e 179).

**Che cosa chiede il gioco.** La carta di Nathaniel arriva all'Avatar dai ladri e porta davvero alla ricchezza promessa. Sylaina non lo saprà mai.

**Chiusura proposta.**
- **Condizione «tesoro trovato»**, come il passo `tesoro` del catalogo: la tavola d'argento 389 nella compagnia, oppure il bit 4 di Homer (mantello consegnato, `B017:185-187`), oppure il mantello 81 nella compagnia.
- **Chiavi**: nuove `trea,teso` (it. `teso,trea`), più un ramo nella risposta `pira,map` (it. `pira,mapp,cart,map`, `dialoghi.po:40338`).
- **Testo**: narrazione *You tell her where her husband's chart led: to Captain Hawkins' buried treasure.* Lei: *"So the old scoundrel told me the truth, for once."* Ride, poi le si velano gli occhi. *"Sionnach says I should stop living on memories. Perhaps he's right."* Accende il bit 1 e dà `ADDKARMA 5`: la verità alla proprietaria della carta.
- **Il dono**, come per Heftimus (`src/converse/A047_Heftimus.u6s:8-27`): *"Do you give her a share of the gold?"* e *"How much do you give?"*. Paga l'Avatar: controllo dell'oro sull'attore 1, `DELETE` dall'attore 1, `NEW` a lei. Lei: *"I'll buy a new locket."* Niente karma per il dono (D-F4; la regola dell'obolo, `PROGETTO_F6.md:383`).

**Bit e karma.** Sylaina 1 (usa solo lo 0). Karma +5 una volta, per la verità.

**Costo e motore.** S, solo dialoghi. Byte: Sylaina da 2226 a circa 2900. Con Sionnach accanto Sylaina non parla: l'indizio dirà di cercarla di giorno (dalle 11 a 84,179).

**Certo**: tutto. **Da provare**: il collaudo del dono, con e senza oro.

### 4.5 Il demone del deserto (de Hugh e Sin'Vraal) — S, valore medio — *nuovo*

**Prove.**
- Il barone de Hugh, mercenario di Serpent's Hold, vuole «costruirsi una reputazione»: «io e il mio esercito uccideremo il potente demone @Sin'Vraal», «signore di numerosi servi che strisciano nel deserto» (`src/converse/B058_de_Hugh.u6s:34-48`). Koranada lo prenderà nell'Ordine «quando avrà fatto qualcosa di notevole», e lui chiede all'Avatar: «Avete mai fatto qualcosa degno di nota?» (`:60-65`, `86-95`).
- Koranada manda l'Avatar da lui: **«Andate a parlare con de Hugh. Osservate che cosa crede sia il coraggio»**, e aggiunge che «deve ancora dimostrarsi degno del nostro Ordine» (`src/converse/B060_Koranada.u6s:54-58`). Insegna anche che le virtù a volte confliggono e che l'eroe deve esserne consapevole (`:112-118`).
- Sin'Vraal non è un demone: «Sono un gargoyle». Fuggì perché, senza saper volare, fra i suoi era uno schiavo; qui è libero (`src/converse/B042_Sin_Vraal.u6s:19-35`). Lord British lo sconfisse e lo lasciò vivere nella Terra Arida (`src/converse/A045_Stelnar.u6s:99-113`). Van Kellian: «Se Lord British lo lascia vivere, io non gli farò del male… che minaccia può essere un gargoyle che vive da solo?» (`A046_Van_Kellian.u6s:69-77`).
- I «servi che strisciano» sono le formiche giganti. L'ultimo pirata che andò a caccia del demone, Hawknose, «è stato trascinato via dalle formiche» (`B017_Homer.u6s:134`; `B042:89-97`).

**Che cosa chiede il gioco.** Un piano annunciato e mai smentito, e una lezione che Koranada assegna all'Avatar («osservate») senza seguito. È il tema del gioco, l'altro visto come un mostro, rimasto aperto proprio dove Origin lo aveva indicato.

**Chiusura proposta.**
- **Condizione**: il bit 0 di Sin'Vraal (141), che si accende quando gli si chiede il nome (`B042:10-13`). È lo stesso bit del passo del catalogo a cui rimanda Mariah (`src/converse/A033_Mariah.u6s:89`).
- **de Hugh**: un ramo nella risposta `demo,daem,kill,sin,'vra,vraa` (it. `demo,ucci,daem,…`, `dialoghi.po:42751`), con il bit 0 di Sin'Vraal e senza il proprio bit 1.
  - Narrazione: *You tell him of Sin'Vraal: a gargoyle who cannot fly, who fled a life of slavery among his own kind and lives alone in the desert; and of the last man who came hunting him, dragged off by the ants.*
  - de Hugh: *"A runaway slave, alone among the anthills..."* Tace a lungo. *"And I would have marched an army against him, to make my name. There is no glory in that. I shall find another deed worthy of note."*
  - Accende il bit 1. Dopo, alle chiavi dell'esercito: *"I have given up the hunt. My blade needs a worthier foe."*
- *Facoltativo*: **Koranada**, alla chiave `cour,brav` (it. `cora,valo,cour,brav`), con il bit 1 di de Hugh: *"De Hugh tells me he has given up his hunt for the gargoyle of the desert. To stay one's hand can take more courage than to strike. Perhaps he has begun to learn."* Legge soltanto.

**Fedeltà.** Nessuna invenzione di lore: Sin'Vraal, le formiche, il perdono di Lord British e la lezione di Koranada sono tutti di Origin. Nessuno si sposta. de Hugh cambia solo parere, e non entra nell'Ordine.

**Bit e karma.** de Hugh 1 (usa solo lo 0). Karma +2 una volta (D-F3) oppure nessuno.

**Costo e motore.** S, solo dialoghi. Byte: de Hugh da 1808 a circa 2500, Koranada da 2943 a circa 3200.

**Certo**: tutto quanto citato. **Da provare**: il collaudo. Chi parla con Sin'Vraal senza chiedergli il nome non accende il bit 0: lo dirà l'indizio.

### 4.6 Le due sorelle (Karina e Penumbra) — S, valore basso-medio

**Prove.**
- Karina, la giovane zingara, figlia di Zoltan, «sente la mancanza» della sorella (`src/converse/B035_Karina.u6s:30-36`). Chiede: «Si chiama Penumbra. Avete sue notizie?». Al no: «se ne avrete, venite a dirmelo». Al sì: «sono così contenta!», con un bacio, **senza alcun controllo** (`:90-101`).
- Penumbra non nomina mai la sorella (`mod/converse/A041_Penumbra.u6s`). Taynith legge già il bit 0 di Penumbra per sapere se l'Avatar l'ha incontrata (`mod/converse/B037_Taynith.u6s:88-94`).

**Chiusura proposta.**
- **Penumbra**: nuove chiavi `kari,sist` (it. `kari,sore,sist`; oggi non ha né `sore` né `sist`, `dialoghi.po:10013-10135`). Una riga sola e sobria, per non inventarle una storia: *"Karina... I see her dancing in my visions. Tell her I am well, and that I think of her."* Accende il bit 4. I bit 1-3 sono della veggente (`A041:7-10`).
- **Karina**, al sì, con tre `IF` in fila, ciascuno chiuso da un `JUMP` (niente `IF` annidati):
  - con il bit 4 di Penumbra e senza il proprio bit 1: riceve il saluto, si commuove, `ADDKARMA 2`, accende il bit 1;
  - con il solo bit 0 di Penumbra: risponde come oggi;
  - senza neanche quello: *"You haven't even met her, have you?"*, `SUBKARMA 2`.

**Bit e karma.** Penumbra 4, Karina 1 (usa lo 0 e il 7). Karma +2 una volta; −2 a ogni bugia.

**Costo e motore.** S, solo dialoghi. Byte: Karina da 2024 a circa 2400, Penumbra da 4899 a circa 5100. Penumbra è già un `mod` (F5.7): si parte da quello.

**Rischio di fedeltà**: basso, se Penumbra dice poco. **Certo**: tutto.

### 4.7 Di riserva: l'aeronauta di Minoc (Selganor) — S, valore basso-medio — *nuovo*

**Prove.**
- Lady Isabella, sindaca di Minoc: «l'aeronauta partì per un'importante @missione e non tornò più. Selganor potrà dirvi di più» (`src/converse/A063_Isabella.u6s:88-90`, `105-110`). Selganor: «Volò al castello di Sutek. Disse qualcosa di un gran lavoro da fare là» (`A064_Selganor.u6s:105-111`).
- Sutek: «Morì nelle catacombe di Sutek, come quasi tutti quelli che hanno lavorato per Sutek» (`B030_Sutek.u6s:38-42`; le ossa degli ingegneri, `:56-62`).
- Il libro *L'arte perduta della mongolfiera* racconta di «un calderaio della città di Minoc» (`traduzione/libri.po:298-299`). Sin'Vraal: «come qualcuno a Minoc può dirvi, volare è alla portata di chiunque» (`B042:69-73`).
- I progetti di mongolfiera (270) sono su un cadavere a 179,221,4 (`oggetti_4.json`; catalogo, passo `mongolfiera/progetti`: «dalle ossa dell'aeronauta»).
- Michelle, la cestaia di Minoc, vuole vedere i progetti per intrecciare la navicella (`A068_Michelle.u6s:61-80`), quindi a Minoc si arriva con i progetti in mano.

**Che cosa chiede il gioco.** Nulla di esplicito: la città che lo ha perso non saprà mai che fine ha fatto, e l'Avatar ne porta in tasca i progetti.

**Chiusura proposta.** **Selganor**, alla chiave `ball` (it. `mong,aero,ball`), con i progetti nella compagnia (`OBJINPARTY 270`) e senza il proprio bit 1:
- *"Those are his plans! Where didst thou find them?"*
- Narrazione: *You tell him of the bones beneath Sutek's castle.*
- Selganor: *"So that was his 'big job'... He never came home. I shall tell Lady Isabella; Minoc should know."*
- Accende il bit 1. *Facoltativo*: Isabella, nel suo blocco `L001`, con quel bit: *"Selganor told me what became of our balloonist. At least now we know."*

**Bit e karma.** Selganor 1 (usa 0, 5, 6 e 7). Niente karma.

**Costo e motore.** S, solo dialoghi. Byte: Selganor da 4144 a circa 4500, Isabella da 2521 a circa 2700.

**Perché di riserva.** Nessuno chiede nulla all'Avatar, e la chiusura è soprattutto colore. È fedele: ogni pezzo è di Origin.

---

## 5. Le minori (consiglio di lasciarle, D-F5)

| # | Filo | Prove | Chiusura possibile | Impegno | Perché minore |
|---|---|---|---|---|---|
| 8 | **Il secondo scudo** | Gherick fa un solo scudo del Serpente: «sei impazzito? Te ne ho già fatto uno!» (`src/converse/B053_Gherick.u6s:38-50`, `100-125`). Morchella lo prende per il pezzo di mappa e lo tiene, invece di darlo a Caradon (`B057_Morchella.u6s:70-98`). Koranada a chi è accettato senza scudo ripete per sempre «procuratevi uno scudo e sarete ammessi» (`B060_Koranada.u6s:44-51`; `mappa/ricerca/revisione.md:295`, voce 30) | con il bit 7 di Morchella e senza lo scudo (16) nella compagnia, Gherick ne rifà uno con gli stessi materiali (*"That pirate wench got it? Bah."*) | S | il catalogo chiude lo stesso la missione (passi 159/7 e 152/2); lo scambio scudo-mappa sembra una rinuncia voluta |
| 9 | **Le quattro verità su Captain John** — *nuova* | alla Vergine Caduta, Captain Fox, Elad, Leodon e Leonna danno quattro versioni diverse, e ognuno interrompe l'altro con «vi dico io la verità», che non arriva mai (`B012_Captain_Fox.u6s:46-58`; `B013_Elad.u6s:36-48`; `B014_Leodon.u6s:89-103`; `B015_Leonna.u6s:68-82`). Captain John vive fra i gargoyle e li studia (`B084_Captain_John.u6s:29-47`; il suo bit 0 a `:137`) | Captain Fox, alla chiave `john`, con il bit 0 di Captain John: l'Avatar racconta, la tavolata ride (*"Studying gargoyles? Teaching them to talk? I always said he was a lunatic!"*); un bit per dirlo una volta | S | colore comico; è più una reazione che una missione |
| 10 | **I guanti di Nan** — *nuova* | Nan non suona perché dal liuto escono ragni; con Iolo nella compagnia lui le ricorda i guanti che le ha regalato, e lei: «forse, se li mettessi, potrei suonare…» (`src/converse/A012_Nan.u6s:5`, `22-37`) | con Iolo accende un bit; la volta dopo, alle chiavi `liut,suon,…`, si infila i guanti e suona, narrato | S | colore; nessuno chiede nulla all'Avatar |
| 11 | **Il «mu» di Kenneth** | Kenneth chiede che cosa voglia dire «mu» e respinge qualunque risposta: «No, non credo sia così» (`mod/converse/A011_Kenneth.u6s:45-48`, `61-63`, `73-86`); Koranada spiega che sul mantra si medita per trovare il senso della virtù (`B060:100-104`) | alla risposta «compassione» Kenneth accetta e finisce la sua canzone | S | è una battuta voluta («nessuno che conosca lo sa», `:78`); Kenneth è già nella catena di Matt (`missioni.md:211`) |
| 12 | **La paperella** | Daros infila una paperella di gomma (169) nello zaino (`B085_Daros.u6s:54-59`); il papero di Taynith, che Zoltan si è mangiato (`B011_Dr__Cat.u6s:108-116`; `B034_Zoltan.u6s:48-50`; `mod/converse/B037_Taynith.u6s:76-82`) | Taynith accetta la paperella al posto del papero e legge le tessere gratis | S | è colore; oggi l'oggetto non serve a nulla |
| 13 | **Flippits** | Thindle spiega il gioco (`B001_Thindle.u6s:73-93`), Mortude invita a giocare (`B002_Mortude.u6s:36-58`), Dr. Cat lo consiglia (`B011:51-67`), ma non si gioca mai; non esistono un osso né un cappello come oggetti | una partita a scommessa con esito a caso, sul modello del Nim di Dr. Cat (`B011:435-568`) | S-M | puro passatempo |
| 14 | **La torta di Dorin** | «vi terrò una fetta», e la fetta non arriva mai: il bit 7 si accende e si spegne a ogni richiesta (`B006_Dorin.u6s:72-82`) | alla seconda richiesta, una porzione | S | è una battuta voluta; non esiste un oggetto torta |

---

## 6. Il fuoco fatuo (voce 11 di `mappa/ricerca/revisione.md:271`)

Valutazione sul listato `src/converse/B102_Wisp.u6s`:
- **Lo scambio avviene una volta sola.** Accettato lo scambio si accende il bit 6 (`:82`), e con il bit 6 si torna sempre alla conversazione normale (`:5-7`).
- **Il libro non viene tolto.** Il fuoco fatuo commercia «informazione», che vale più della materia (`:36-46`): il libro si copia, non si cede. È coerente.
- **La pergamena di Armageddon si riottiene a ogni `secr`** (`:53-60`). È l'incantesimo (oggetto 58, qualità 112): averne due copie non dà nulla di più. Innocuo.
- **Il «no» finale** riempie di pepite ogni membro, 255 alla volta finché il carico lo permette (`:90-121`). Da Terri sono 10 monete l'una (`src/converse/A030_Terri.u6s:112-121`), quindi una fortuna. Ma succede una volta sola, ed è voluto: il fuoco fatuo offre informazioni, e chi le rifiuta riceve la «sostanza» che per lui vale poco (`:46`, `:92`).
- **Il dubbio di `revisione.md:236-237`** (lo slot 201 si azzera?): in ScummVM no, perché in Ultima VI gli attori temporanei partono dal 203 (`scummvm-it/engines/ultima/nuvie/actors/actor_manager.cpp:104-108`). Lo slot 201 è fisso e i suoi bit restano. Nell'originale non è provato, ma il dialogo scrive esplicitamente sul 201 (`B102:12`, `51`, `58`, `82`).

**Conclusione**: non è un filo sciolto e non va chiuso. Al massimo un tetto alle pepite (D-F6).

---

## 7. Già fatto o assorbito altrove

| Filo | Dove è finito |
|---|---|
| Il fantasma di Quenton | F3, `mod/converse/A091_Quenton.u6s`, `A090_Michael.u6s` |
| La colletta, Tobatha, Nash, Papà, Shubin, Beh Lem, Cullen, Glen, Penumbra | F5.7 (`traduzione/bug_originali.md:139-181`) |
| Anya e il silenzio di Matt; le rune di Ariana e Whitsaber | proposte 15 e 22, `mappa/studio/_lavoro/f6/missioni.md` |
| L'epilogo di Skara Brae (Marta, Gideon, Marney, Yorl, Trenton) | lotto R2 delle reazioni (`reazioni.md:273-292`) |
| Le imprese che qualcuno potrebbe notare (Beh Lem, la lingua gargoyle, le rune) | lotto R1 e R3 delle reazioni (`reazioni.md:230-306`) |

---

## 8. Scartati, con il motivo

| Filo | Fonti | Perché no |
|---|---|---|
| La storia di Dupre promessa da Iolo | `src/converse/A004_Iolo.u6s:87-106` | gag voluto: Iolo promette e non racconta mai, nemmeno senza Dupre (`:101`) |
| Storie annunciate e mai dette | Selganor `A064_Selganor.u6s:29-39`; Tholden `A008_Tholden.u6s:14-16`; Nema `A024_Nema.u6s:91-99`; Chuckles `A010_Chuckles.u6s:113-121`; Seggallion `B063_Seggallion.u6s:147-149`; Mandrake `B081_Mandrake.u6s:173-176` | colore; chiuderle vorrebbe dire inventarne il contenuto |
| Promesse di cortesia | Maldric e il piatto speciale (`A032_Maldric.u6s:112`); Kytyn e i corni d'unicorno (`A031_Kytyn.u6s:96`); Blaine «la settimana prossima» (`B038_Blaine.u6s:36`); Dunbar e il dentice (`A096_Dunbar.u6s:222`); la parte dei guadagni di Iolo (`A016_Gwenneth.u6s:150`); il prestito di Finn (`B064_Finn.u6s:105-125`) | battute di commiato o gag: nessuno aspetta un seguito |
| Il planetario ordinato da Budo | `B016_Budo.u6s:5-19`, `56-58`; Ephemerides `mod/converse/A035_Ephemerides.u6s:87-97`; Troy `A073_Troy.u6s:36-42` | nessun oggetto planetario nel gioco; è una battuta |
| Seggallion vuole tornare a casa | `B063_Seggallion.u6s:21-79`; Amanda `mod/converse/B055_Amanda.u6s:65-67` | cameo di *Knights of Legend*: farlo tornare inventa lore |
| Utomo, Yuna e il ventaglio magico | `A057_Utomo.u6s:59-117` | nessun aggancio; il ventaglio del tesoro di Hawkins (`oggetti_4.json`, 161,212,4) non è il suo |
| Johann vuole cambiare città; Heftimus vuole scavare nella grotta; Ybarra quasi fuori dai tunnel | `B018_Johann.u6s:18-50`; `A047_Heftimus.u6s:65-75`; `B086_Ybarra.u6s:70-78` | i dialoghi non spostano i PNG; Heftimus è già l'obolo della F6 (`PROGETTO_F6.md:144`) |
| Il maestro di James e il padre di Doris, partiti contro i gargoyle; i genitori di Myles | `A071_James.u6s:63-69`; `A074_Doris.u6s:45-47`; `B046_Myles.u6s:24-36` | nessun PNG corrispondente; dire che sono fra i feriti di Cove o altrove sarebbe invenzione |
| «Giocate con il piccolo?» di Mama | `B045_Mama.u6s:7-16` | sì o no, è una battuta; non c'è un gioco da fare |
| La domanda di Captain John sulla tavola | `B084_Captain_John.u6s:150-168` | entrambe le risposte vanno bene; il «no» ha già la sua battuta |
| L'orecchino di Zoltan rubato da Hawkins | `B034_Zoltan.u6s:171` | nel gioco non esiste un orecchino (`traduzione/oggetti.po`) |
| Il conto di Mandrake da Dr. Cat | `B011_Dr__Cat.u6s:128`; `B081_Mandrake.u6s:107-109` | la contraddizione è la battuta |
| I tesori delle canzoni (il *Virtuous* sul Loch Lake, l'*Olandese*) | `B080_Sionnach.u6s:69-121`; `A019_Lazeena.u6s:49-69` | servirebbe posare oggetti sulla mappa, che i dialoghi non fanno (`PROGETTO_F5.md:1065`) |
| Saluti da riferire | Andrea→Utomo `mod/converse/A056_Andrea.u6s:135`; Thindle→Mortude `B001:97`; Dorin→Meri `B006:62`; Mandrake→Derydlus `B081:89-91`; Derydlus→Manrel `A042_Derydlus.u6s:45-51`; Ben e il re `A054_Ben.u6s:83-91` | cortesie: nessuno aspetta risposta |
| I reagenti di Sasha | `B027_Sasha.u6s:40-54` | lei stessa dice che solo il tempo guarirà i feriti |
| «Raccontatemi i vostri viaggi» | Valkadesh `B070_Valkadesh.u6s:20-24`; Jaana `A062_Jaana.u6s:25-29` | cortesie |
| I furti di Arturos e Andreas | `B039_Arturos.u6s:44-60`; `B040_Andreas.u6s:199-214` | tranelli voluti, con l'avvertimento di Shamino (`B039:57-60`) |
| Reazioni a imprese (Stelnar e i gargoyle, Ephemerides e la «macchina volante», Mandrake e Beh Lem, Nash e Krill) | `A045_Stelnar.u6s:57-69`; `mod/converse/A035_Ephemerides.u6s:160-164`; `B081:117-125`; `mod/converse/B077_Farmer_Nash.u6s:66-70`, `B078_Farmer_Krill.u6s:89-99` | materia del 17, non missioni; se si vogliono, entrano nell'elenco chiuso |
| Le ossa di Zog e lo «Zog» del fuoco fatuo | `A031:62-64`; `B102:61-63` | ammiccamento; collegarle è invenzione |
| Chi è «Relthor/Renthar» | `A083_Gideon.u6s:150-156`, `196-198`; `A088_Horance.u6s:87-95` | mistero voluto (§10) |
| Caradon e la vendetta | `B056_Caradon.u6s:22-61`; `B057:55-57` | colore; lo scudo per Caradon è la minore 8 |
| Il bagliore vicino a Conor | `A096_Dunbar.u6s:56-66` | già chiuso nel gioco: lo scudo magico sotto una pianta a 751,714,0 (`oggetti_0.json`) |
| La mappa nella cantina di Bonn | `B043_Bonn.u6s:79-89` | già chiusa nel gioco (pezzo 403) e nell'indizio (`indizi.json`, `mappa_strappata/pezzo_403`) |
| Il menu dei bari di Iolo | `A004:139-205` | strumento di debug, non un filo |

---

## 9. Bit, karma, lunghezze e sito

**I bit nuovi.** Tutti liberi nei listati, nei dati del sito, nel Lua e nel C++ (§2). Da riportare nella tabella unica di `PROGETTO_F6.md:126-155`, perché le altre ricerche si stanno rifacendo in parallelo.

| PNG (numero) | Bit oggi | Bit nuovi | Per che cosa |
|---|---|---|---|
| Lazeena (19) | 0 | 1 | ha saputo di Artegal |
| Artegal (123) | nessuno | 0, 1 | nome; lucidità |
| Fabbricante (172) | 0 | 1 | torna al lavoro |
| Manrel (40) | 0, 7 | 1 | fiori consegnati, con la prova |
| Sylaina (147) | 0 | 1 | ha saputo del tesoro |
| de Hugh (157) | 0 | 1 | ha rinunciato alla caccia |
| Penumbra (41) | 0, 1-3 | 4 | saluto per Karina |
| Karina (134) | 0, 7 | 1 | ha ricevuto il saluto |
| *Selganor (64)* | 0, 5, 6, 7 | *1* | *riserva: l'aeronauta* |
| *Captain Fox (111), Nan (12), Gherick (152)* | 0 / 0 / 0, 2 | *1* | *minori, se scelte* |

Leggono soltanto: Sasha, Guaritore, Armaiolo, Cuoco, Koranada, Isabella. `mappa/strumenti/genera_album.py:215-239` conta in automatico ogni bit acceso da un `SETF`: i bit nuovi entrano nella barra «Che cosa sai di…» dell'album. È giusto, perché non si spengono mai; nessuno va escluso come i contatori di Penumbra (`genera_album.py:68`).

**Il karma** (D-F3). Si guadagna sempre una volta sola, mentre le bugie costano ogni volta (`PROGETTO_F6.md:111`).

| Filo | Karma | Quando |
|---|---|---|
| Lazeena e Artegal | +5 | la canzone di sollievo |
| Fabbricante | +5 | torna al lavoro |
| Sylaina | +5 | la verità sulla carta (il dono no) |
| Manrel | +2; −5 a ogni bugia | consegna con la prova; fiori ancora nello zaino |
| de Hugh | +2 | rinuncia alla caccia |
| Karina | +2; −2 a ogni bugia | il saluto vero; «sì» senza aver incontrato Penumbra |

In tutto fanno 21 punti, contro i 19 della prima stesura. Con Matt, le rune e l'obolo la F6 dà al più 43 punti (`PROGETTO_F6.md:111`). È in scala con l'originale: +10 per la promessa ad Ariana (`A013_Ariana.u6s:75-77`), per Quenton (`mod/converse/A091_Quenton.u6s:126`) e per la danza di Karina (`B035_Karina.u6s:127-129`); +5 per l'uovo di Shubin (`mod/converse/B054_Shubin.u6s:113`); −5 per la bugia a Boskin (`A060:144`).

**Le lunghezze.** Le misure di oggi sono quelle di `scratchpad/f6/reazioni/oggi.json`, prodotte dallo strumento della ricerca «reazioni»; quelle stimate sono a mano. Il controllo del builder (D1 di `PROGETTO_F6.md`) le misurerà comunque.

**Listati condivisi** (`PROGETTO_F6.md:121`, regola 14). Penumbra è già un `mod` della F5.7. Kenneth (minore 11) è nella catena di Matt. Selganor è letto dalla reazione R15 (bit 6, solo lettura). Koranada e Isabella sono toccati solo qui.

**Sul sito** (D-F7), con la stessa struttura di `PROGETTO_F6.md:361`:
- ogni filo scelto diventa una piccola missione secondaria del catalogo, dall'ordine 115, con 2-3 passi di tipo `flag`. Esempi: *La Colomba di Cove* = 19/0, 123/1, 19/1; *Troppo tardi?* = 172/0, statue 189-191/0, 172/1; *Il demone del deserto* = 157/0, 141/0, 157/1;
- gli indizi a tre gradi in `indizi.json`;
- **un solo traguardo** per chi li chiude tutti (*Fili ricuciti*), in `catalogo.json`: (D3 di `PROGETTO_F6.md:646`).

---

## 10. Note per i registri e per le altre ricerche

1. **`traduzione/bug_originali.md:61`** dice che le chiavi `relt,rent` di Horance sono «probabilmente refusi». **Non lo sono.** Gideon racconta che gli sgherri di Mondain cercavano «un tale Relthor, o @Renthar» (`src/converse/A083_Gideon.u6s:156`) e ha le chiavi `relt,rent,pers` (`:196-198`). Horance risponde a quelle chiavi parlando di chi «finge» (`A088_Horance.u6s:87-95`): è un indizio voluto. Va corretta solo la nota.
2. **Reazioni, R18 (Marney).** Il fantasma della F3 dice: «ditele… ditele che mi dispiace» (`mod/converse/A091_Quenton.u6s:133-135`). La battuta R18 (`reazioni.md:362`) non porta il messaggio: con poche parole potrebbe farlo, nella stessa condizione (bit 5 di Quenton).
3. **Artegal, Gilron ed «ed»** non accendono mai il bit 0 (`src/converse/B023_Gilron.u6s`, `B024_Artegal.u6s`, `B026_ed.u6s`), come Mortude e Finn (`traduzione/bug_originali.md:142`): sullo schermo appare «persona che dorme» (§3). Il §4.1 lo risolve per Artegal. Per Mortude e Finn la correzione è di una riga (`SETF` 0 alla chiave del nome) e si può fare nella stessa build.
4. **Le statue** accendono il bit 0 anche con un semplice congedo (`B090_Mondain.u6s:57-59` → `98-114`): confermata la voce 20 di `mappa/ricerca/revisione.md:285`.
5. **Il fuoco fatuo**: lo slot 201 non è un attore temporaneo in ScummVM (§6); il dubbio di `revisione.md:236-237` è chiuso per ScummVM.
6. **Il corteggiamento di Sylaina e Sionnach** (`B048:7-10`; `B080:7-18`; agende `personaggi.json` 147 e 179) può entrare nella scheda dei Personaggi del sito.

---

## 11. Certo e da provare

| Che cosa | Stato |
|---|---|
| Testi, righe, bit liberi, condizioni (tutte già usate dai listati originali nell'originale) | **certo**, verificato sui file di oggi |
| Il collaudo di ogni ramo nuovo, come nella F5.7 | da fare alla build |
| I tre `IF` in fila di Karina e i tre casi di Manrel | da collaudare |
| Il dono a Sylaina pagato dall'Avatar (come Heftimus) | da collaudare, con e senza oro |
| La strofa italiana di Lazeena in rima | da scrivere e rileggere |
| Il bit 0 di Sin'Vraal: si accende solo chiedendogli il nome | certo; l'indizio deve dirlo |

---

## 12. Le decisioni che servono all'utente

La prima opzione è quella che consiglio. Le D-F3...D-F7 hanno gli stessi numeri della prima stesura (D19-D23 di `PROGETTO_F6.md`); la D-F2 cambia argomento e la D-F8 è nuova.

**D-F1. Quali fili entrano nella F6** (D18).
- (a) I sei del §4.1-4.6. **Consigliata**: sono tutti S, tutti con prove scritte da Origin, e insieme fanno un impegno M.
- (b) I sei più l'aeronauta di Minoc (§4.7).
- (c) Solo i due di valore alto: Lazeena e il Fabbricante.

**D-F2. La prova dei fiori di Manrel** (nuova; l'epilogo di Skara Brae è passato alle reazioni).
- (a) Grazie e karma solo se, senza fiori nello zaino, c'è nella compagnia la Runa dell'Onestà; senza runa, un «lo spero» neutro. **Consigliata**: la runa è la prova che nella tomba si è stati.
- (b) Basta non avere i fiori: vale la parola dell'Avatar, come nella prima stesura.
- (c) Solo la domanda, senza karma né penalità.

**D-F3. Il karma** (D19).
- (a) La tabella del §9: +5 per Lazeena, il Fabbricante e Sylaina; +2 per Manrel, de Hugh e Karina; −5 per la bugia a Manrel e −2 per quella a Karina; 21 punti in tutto, una volta sola. **Consigliata**: in scala con Ariana, Quenton e Boskin.
- (b) Nessun karma, solo testo.
- (c) +10 per Lazeena e per il Fabbricante, come Quenton.

**D-F4. Sylaina e l'oro** (D20).
- (a) Karma solo per la verità detta; il dono è libero e senza karma, come la regola dell'obolo. **Consigliata**: il gesto resta un gesto.
- (b) Solo la notizia, senza dono.
- (c) Il dono vale come «gesto della virtù» e dà karma oltre una soglia, per esempio 50 monete.

**D-F5. Le minori** (D21): secondo scudo, Captain John, Nan, il «mu» di Kenneth, paperella, flippits, torta di Dorin.
- (a) Lasciarle tutte: sono colore o scelte di Origin. **Consigliata**.
- (b) Solo le tre più fedeli e a basso rischio: secondo scudo, Captain John, Nan (S ciascuna).
- (c) Farle tutte.

**D-F6. Il fuoco fatuo** (D22).
- (a) Lasciarlo com'è (§6). **Consigliata**.
- (b) Un tetto alle pepite, per esempio 50 per membro.
- (c) Anche la pergamena di Armageddon una volta sola.

**D-F7. Sul sito** (D23).
- (a) Ogni filo scelto è una piccola missione secondaria del catalogo (2-3 passi di tipo `flag`), con gli indizi, più un traguardo *Fili ricuciti* per chi li chiude tutti. **Consigliata**.
- (b) Solo passi nel diario, senza traguardo.
- (c) Niente sul sito.

**D-F8. Il demone del deserto** (nuova).
- (a) de Hugh rinuncia alla caccia e Koranada lo nota (due listati, S). **Consigliata**: chiude la lezione che Koranada assegna all'Avatar.
- (b) Solo de Hugh.
- (c) Lasciarlo com'è.

**Impegno complessivo** con (a) dappertutto: sei proposte S, cioè M, solo dialoghi. Una build, con il collaudo in ScummVM come nella F5.7. Le chiavi nuove sono scelte di quattro lettere e distinte da quelle già usate dallo stesso PNG (vedi le schede).

---

## Fonti lette

- Tutti i 200 listati di `src/converse/`, con i 22 di `mod/converse/` al posto degli originali; per intero quelli citati nelle schede.
- `tools/README.md`; `traduzione/bug_originali.md`; `traduzione/dialoghi.po` (voci citate e chiavi italiane dei PNG coinvolti); `traduzione/oggetti.po`; `traduzione/libri.po:298-299`.
- `mappa/ricerca/revisione.md`; `quest_A1.json`, `quest_A2.json`, `quest_B1.json`, `quest_B2.json` e `meccaniche.json` (le sezioni dei dubbi).
- `mappa/studio/PROGETTO_F5.md` (§6.1, §6.2, §7, D20); `PROGETTO_F6.md`; `meccaniche.md` (schede 15, 17, 22, 30, 31, 32 e §6); `critica_meccaniche.md` (L1-L10).
- Le ricerche parallele della F6: `mappa/studio/_lavoro/f6/missioni.md`, `reazioni.md`, `motore.md` (le parti che toccano gli stessi PNG).
- `mappa/web/dati/catalogo.json`, `indizi.json`, `traguardi_nuovi.json`, `traguardi_generali.json`, `album.json`, `personaggi.json`, `luoghi.json`, `oggetti_0.json`, `oggetti_2.json`, `oggetti_4.json`, `nomi_oggetti.json`.
- `mappa/strumenti/genera_album.py:68`, `215-239`.
- ScummVM: `core/converse.h:62-75`; `core/events.cpp:603-608`; `actors/actor.h:75-83`; `actors/u6_work_types.h:44`, `61`; `actors/actor_manager.cpp:104-108`, `155-170`, `310-316`; `usecode/u6_usecode.cpp:1196`; `usecode/u6_usecode.h:38`; `misc/live_state.cpp:310`. Lua: ogni uso di `talk_flag` in `scummvm-it/devtools/create_ultima/files/ultima6/scripts/`.
- Il salvataggio del pacchetto `ul6/SAVEGAME/OBJLIST`: stato a 0x800, lavoro a 0x11f1 e posizione a 0x100 degli attori 122-126.
