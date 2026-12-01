# Le forme del gioco a più giocatori (ricerca per la F7)

*15 ottobre 2026 · ricerca «forme» del progetto della F7 · solo studio: nessun file del progetto toccato fuori da `mappa/studio/_lavoro/f7/`.*

La domanda dell'utente, il 23 settembre 2026, era una riga: «magari il multiplayer su ambientazione originale ma persistente». Nella roadmap la F7 è approvata (`mappa/studio/PROGETTO_F5.md:1176`), ma nessuno l'ha mai progettata. Non è deciso chi gioca, quanti sono, dove giocano, se insieme dal vivo o a turni. Questa ricerca non decide niente di questo. Raccoglie i precedenti, descrive le forme possibili e propone sei modelli concreti. Dove serve una scelta, la scrive come decisione per l'utente, in fondo.

---

## 0. In breve

- **Ultima VI a più giocatori esiste già: è Ultima VI Online (U6O).** È un gioco di fan, nato a metà degli anni 2000 da Galleon Dragon e oggi tenuto da Cear Dragon. È un motore nuovo in C++ per Windows a 32 bit, con un server che gira anche su Linux. Legge grafica e suoni dai file originali, che chi gioca deve possedere. Ogni giocatore è un Avatar; la trama, il karma e i flag dei dialoghi sono **di ciascun giocatore**, mentre mostri, oggetti e PNG sono di tutti. Ha aggiunto case, mappe del tesoro, morte definitiva a karma zero. I dialoghi sono riscritti in un formato suo. (§2.1)
- **Nessun motore dei fan ha la rete.** Né Nuvie (oggi dentro ScummVM), né Exult, né il rifacimento di Ultima VI su Exult (versione 1.3 del 26 maggio 2026). La FAQ di Exult risponde «No» al multigiocatore. (§2.4)
- **La lezione di Ultima Online (1997)**: un mondo condiviso consuma ciò che contiene (l'ecologia dei mostri fu tolta), e i giocatori vanno protetti gli uni dagli altri (dal 2000 due mondi speculari, uno solo con il consenso). (§2.2)
- **Ci sono molte forme leggere di «persistenza condivisa»** nei giochi per uno solo: i messaggi e i fantasmi di Demon's Souls, le ossa di NetHack, le strutture di Death Stranding, il compagno senza nome di Journey, la staffetta su un solo salvataggio (Boatmurdered), le cronache e i trofei dei server pubblici di NetHack. Sono le più vicine allo spirito di Ultima VI, perché lasciano **un solo Avatar nella sua storia**. (§3)
- **Sei modelli per la F7**, dal più leggero al più ambizioso (§5): M1 le Cronache comuni; M2 la staffetta dell'Avatar; M3 le eco dei viandanti; M4 Britannia che continua; M5 la compagnia dal vivo; M6 una Britannia per tutti.
- **Consiglio una strada a tappe** (§7): prima M1 con M2, che costano poco e non toccano il gioco; poi M3 in ScummVM, con un'ombra sul sito per l'originale. M4 e M5 restano scelte da fare dopo, quando si sa chi gioca. M6 no: esiste già, ed è U6O.

---

## 1. Note per la lettura

- **Fonti del web**: tutte consultate il **15 ottobre 2026**. Per ciascuna scrivo l'URL. Distinguo ciò che ho **letto** («la pagina dice») da ciò che **deduco** («ne deduco», «secondo me»).
- **Il codice di U6O** l'ho letto sul ramo `main` di `github.com/CearDragon/ultima-vi-online` (ultimo invio 4 settembre 2026), scaricando solo alcuni file in scratch. Cito file e righe di quella data. Non l'ho compilato né eseguito.
- **Fonti del progetto**: `percorso:riga`, verificate oggi. `N:` è `scummvm-it/engines/ultima/nuvie/`.
- **Impegno**: S = una sessione di lavoro, M = da due a quattro, L = un lavoro lungo.
- **Che cosa non tratto a fondo**: il motore (ricerca «motore»), l'anatomia del salvataggio (ricerca «stato»), server e sicurezza (ricerca «server»), l'inventario di ciò che abbiamo (ricerca «riuso»), le linee rosse dello spirito del gioco (ricerca «fedeltà»). Qui ne prendo solo quanto serve per stimare i costi di ogni forma.

---

## 2. I precedenti su Ultima VI e su Ultima

### 2.1 Ultima VI Online (U6O)

**Che cos'è** (letto). «Un MMORPG prodotto dai fan» che usa i file di dati del gioco originale in un motore nuovo, con più giocatori insieme via Internet in un mondo permanente. Lo creò Galleon Dragon; sparì per un periodo e lo riportarono in rete mose e Cear Dragon. Il Codex elenca 80 incantesimi, 200 PNG con i loro dialoghi, «tutte le missioni originali», compagnie fino a 8, case dei giocatori e mappe del tesoro.
Fonti: `https://wiki.ultimacodex.com/wiki/Ultima_VI_Online`; `https://ultima6.ultimacodex.com/ultima6-online/` (la pagina dice «mid 2000's» per l'inizio).

**Le date** (letto e dedotto). Nel codice ci sono commenti datati 2004, 2005 e 2006 (per esempio «***FIXED 2005***» in `src/server/loop/loop_host_part_a_save.cpp:1043`) e correzioni firmate «Xenkan 2010-12-05» (`src/common/data_both.h:97`). Il repository di oggi è nato il 1° marzo 2024 (dati di GitHub). Ne deduco una vita lunga: nato verso il 2004, vivo nel 2010, fermo per anni, ripreso dal 2024. Nel 2014 il Codex chiedeva ancora aiuto per far girare un server (`https://ultimacodex.com/2014/05/can-anyone-help-this-person-get-an-ultima-6-online-server-running/`, 12 maggio 2014). Nell'agosto 2026 Cear Dragon lavorava anche a un altro gioco, il client alfa di «Ultima Forever» (`https://ultimacodex.com/2026/08/cear-dragon-has-a-playable-version-of-ultima-forever-working/`, 26 agosto 2026). Lo stato del server di U6O oggi non l'ho potuto verificare: il sito `ultima-vi-online.com` (dove porta il vecchio indirizzo `ultimasixonline.thezogcabal.com`) è una pagina che si disegna con script e non mostra testo.

**Com'è fatto** (letto, `README.md` del repository):
- tre programmi: il client, l'host (il server) e uno che fa tutti e due, per le prove. Tutti per Windows **x86 a 32 bit**, perché il disegno usa assembler in linea e DirectDraw, DirectPlay e DirectMusic dell'epoca di DirectX 7;
- l'host si compila anche **su Linux i386 senza schermo**, con Docker e Kubernetes, e salva il mondo quando riceve SIGTERM;
- il repository contiene «solo il motore, il server e i dati di supporto»: grafica, suoni e musica si leggono a ogni avvio da una copia del gioco originale, e «devi possedere una copia originale di Ultima 6 per giocare»;
- le case sono «frammenti di sorgente C++» inclusi nel codice (`docs/housing/guardian-guild.md`, §1), cioè la mappa si ritocca nel codice.

**Che cosa ha tenuto e che cosa ha cambiato** (letto nel codice):
- **Il karma è di ciascun giocatore** e sta solo sul server (`docs/gameplay/karma.md`, «per-player, host-authoritative»). Parte da 100. Lo abbassano i furti e gli attacchi ai gargoyle con l'Amuleto di Sottomissione; un PNG può cambiarlo **una volta sola**, con un bit di guardia (`FLG_KARMA`, bit 2048 dei flag di quel PNG). È la stessa regola che noi abbiamo dato a tutto il karma nuovo della F6 («una volta sola», `PROGETTO_F6.md`, decisioni già prese del 7 ottobre).
- **I flag dei dialoghi sono di ciascun giocatore**: la struttura `player` ha `NPCflags[256]` e `GNPCflags[256]` (`src/common/data_both.h:101`, `126-127`). Anche la fine del gioco è per giocatore: al Codice, il giocatore con i tre bit giusti finisce la Sacra Missione, prende +20 di karma e vede la sequenza finale (`src/server/loop/loop_host_part_d_use_a.cpp:536-555`).
- **Gli oggetti unici della trama sono «a fasi»**: il Codice e le due lenti sono nel mondo, ma il server li salta quando un giocatore non li deve vedere, secondo i suoi bit (`loop_host_part_d_use_b.cpp:421-436`). Ne deduco la soluzione di U6O al problema degli oggetti unici: un oggetto solo, che ciascuno vede secondo il suo punto della storia.
- **I compagni sono contesi**: un PNG può stare in una sola compagnia. Il codice del `JOIN` risponde «in different party» se Iolo è già con un altro giocatore (`src/server/loop/loop_host_part_b_chat_npc.cpp:1109-1156`). Ci sono anche mercenari («hirelings»).
- **I mostri rinascono**: dopo un ritardo, ma non se un giocatore è entro circa 8 caselle; allora si riprova dopo circa 8 minuti (`loop_host_part_b_leave_resurrect_house.cpp:1122-1159`).
- **La morte cambia**: con karma sopra zero si risorge con F1 dopo un'attesa (o dal guaritore con una «assicurazione»); con karma a zero o meno è la morte definitiva, «An unending darkness engulfs thee», il personaggio sparisce e la casa si libera (`docs/gameplay/karma.md`, «Death»). A karma zero, da vivi, si perde 1 PF al secondo. Nell'originale invece Lord British risorge sempre l'Avatar.
- **I dialoghi sono riscritti** in una macchina virtuale propria, `host/NPC.BIN`, con istruzioni da 16 byte (`docs/gameplay/karma.md`, «NPCs that adjust karma»). Anche i numeri dei PNG sono altri: per U6O Ariana è il 11, nel nostro catalogo è il 13 (`PROGETTO_F6.md`, §2.3). Ne deduco che la nostra mod dei listati e la nostra traduzione non entrerebbero in U6O senza riscriverle.
- In più: chat, chat vocale, ritratti caricati dai giocatori, comandi di moderazione (`/BAN`, `/KICK`, `/DELETEPORTRAIT`), un registro delle azioni degli amministratori (`docs/admin/README.md`).

**Che cosa ne imparo** (deduzione). U6O mostra che Ultima VI si può giocare in tanti in un mondo solo, e come: **mondo comune, storia di ciascuno**. Ma per farlo ha dovuto rifare il motore, riscrivere i dialoghi e accettare tanti Avatar nello stesso castello, compagni contesi, mostri che rinascono. È un lavoro di vent'anni di più persone. Per noi conta come esempio e come termine di paragone, non come strada da rifare.

### 2.2 Ultima Online, l'erede

- **Uscito il 24 settembre 1997**, da Origin. Garriott lo pensava come «un gioco fantasy con diverse migliaia di persone» in un mondo condiviso (`https://en.wikipedia.org/wiki/Ultima_Online`).
- **L'ecologia virtuale fu tolta.** Ogni creatura, dai draghi ai bottegai, doveva seguire una scala di bisogni. Le versioni divergono: per Garriott i giocatori uccidevano tutto più in fretta di quanto il gioco potesse far nascere (Wikipedia, sopra); per Raph Koster il sistema era troppo lento (un orso impiegava minuti a trovare il miele) e gli animali venivano cacciati fin quasi all'estinzione (`https://www.raphkoster.com/2006/06/03/uos-resource-system/`). Anche `https://massivelyop.com/2018/06/14/magic-through-serendipity-raph-koster-on-the-glorious-mess-that-was-ultima-online/` (letto solo nel riassunto della ricerca) dà ragioni economiche e di prestazioni.
- **I giocatori contro i giocatori.** Nel maggio 2000 (Renaissance) il mondo si sdoppiò: Trammel, dove si combatte fra giocatori solo con il consenso, e Felucca, dove no (Wikipedia, sopra).
- **Le case** ci sono dall'inizio; i giocatori hanno costruito server propri imitando quelli ufficiali (Wikipedia, sopra).

Che cosa ne imparo (deduzione): in un mondo condiviso **le agende dei PNG e le risorse finite non reggono** se nessuno le protegge, e **il consenso** fra giocatori va deciso prima. Ultima VI vive proprio di agende e di un mondo finito: è un motivo in più per tenere ogni giocatore nella sua Britannia.

### 2.3 Altri Ultima «in compagnia»

- **Ultima Forever: Quest for the Avatar** (EA e BioWare Mythic): uscito il 7 agosto 2013, chiuso il 29 agosto 2014. Rifaceva Ultima IV con le virtù al centro, in gruppi di giocatori (`https://en.wikipedia.org/wiki/Ultima_Forever:_Quest_for_the_Avatar`). Ne deduco una lezione: un gioco legato a un server di altri può sparire; il nostro deve poter vivere su Balthasar da solo.
- **Shroud of the Avatar** (Portalarium, Garriott, marzo 2018): il «selective multiplayer». Si gioca fuori rete, da soli in rete, con gli amici (modo poi tolto) o aperti a tutti; «l'intero gioco si può giocare fuori rete», ma i personaggi fuori rete non passano in rete (`https://en.wikipedia.org/wiki/Shroud_of_the_Avatar:_Forsaken_Virtues`). La stessa pagina riporta una critica: Garriott sembra indeciso fra l'eredità di Ultima VII e quella di Ultima Online. Ne deduco: **la scelta di quanto «altri» vedere va lasciata al giocatore**, e una campagna da soli deve restare possibile.

### 2.4 I motori dei fan e la rete

- **Nuvie** gioca Ultima VI dall'inizio alla fine; il Codex lo dà fermo dal 2019 (`https://wiki.ultimacodex.com/wiki/Nuvie`). Oggi vive dentro ScummVM, ed è il motore che noi abbiamo patchato (`scummvm-it/engines/ultima/nuvie/`). Nessuna fonte parla di rete in Nuvie.
- **Exult**: alla domanda «Will there be a multiplayer Exult?» la FAQ risponde «No», aggiungendo che chi vuole può farlo, perché il codice è aperto (`https://exult.info/faq.html`, domanda 1.8).
- **The Ultima 6 Project**, il rifacimento di Ultima VI dentro Exult: versione 1.3 del 26 maggio 2026, nessun multigiocatore (`https://ultima6.ultimacodex.com/the-ultima-6-remake/`).
- **Nella nostra ScummVM** ci sono le basi di rete del programma, non di Nuvie: le cartelle `scummvm-it/backends/networking/` (`curl`, `enet`, `sdl_net`) e il gioco in rete dei giochi Humongous (`scummvm-it/engines/scumm/he/net/`, `moonbase/`). Le studia la ricerca «motore».

Ne deduco: **una partita dal vivo in rete con Ultima VI non ha nessun precedente fra i motori fedeli**. L'unico è U6O, che fedele al motore non è.

### 2.5 Le comunità di oggi

- **The Ultima Codex** (nata come Ultima Aiera, ribattezzata nell'aprile 2012) raccoglie notizie e progetti dei fan; esistono la wiki «Codex of Ultima Wisdom» e la sezione Ultima Dragons (UDIC) (riassunto della ricerca, `https://ultimacodex.com/`; pagina principale non letta per intero).
- Sui progetti dei fan si lavora ancora nel 2026: il rifacimento su Exult (maggio), Cear Dragon su Ultima Forever (agosto).
- Una comunità italiana di Ultima VI non l'ho trovata. Vale per noi anche il vincolo dei testi: la traduzione italiana contiene testo di Origin e resta privata (`mappa/LEGGIMI.md:8-9`). Quindi una comunità aperta intorno alla nostra versione non si può fare senza dare i testi fuori (decisione D-F3).

### 2.6 Che cosa portiamo a casa dal §2

1. **Mondo comune e storia di ciascuno** è la soluzione di chi l'ha fatto davvero (U6O). Costa un motore nuovo.
2. **Gli oggetti unici e i compagni** sono il punto dove un mondo condiviso fa male a Ultima VI: U6O li risolve con oggetti «a fasi» e con compagni contesi.
3. **Le agende e le risorse finite** non reggono in tanti (Ultima Online).
4. **Il consenso e la scelta** di quanto vedere degli altri vanno dati al giocatore (Trammel; Shroud of the Avatar).
5. **Nessuno ha messo la rete in Nuvie o in Exult.**

---

## 3. Le forme della persistenza condivisa

Per ogni forma: come funziona nella fonte; che cosa darebbe a Ultima VI; che cosa rompe; quanto costa con ciò che abbiamo. Le parti «a Ultima VI» sono tutte deduzioni mie.

Ciò che abbiamo e che conta per i costi (verificato oggi):
- il cronista scrive, il **motore ScummVM legge**: il diario in gioco (`mappa/studio/TELEMETRIA.md:444-456`, tasto J) e il canto al bivacco (`TELEMETRIA.md:548-560`). Sono già due canali dal sito al gioco, solo in ScummVM;
- il **banco di prova** legge e scrive un `SAVEGAME` originale: flag, posizioni, oggetti, compagnia. Un salvataggio originale si carica anche in ScummVM, come «Salvataggio Originale», ma non si torna indietro (`PROGETTO_F6.md:859`);
- il sito ha **un solo giocatore**: la tabella `partite` di `cronaca.sqlite` ha l'Avatar, il motore e l'impronta, nessun giocatore (`mappa/cronista.py:448-449`); in `mappa/web/api.php` non c'è traccia dell'utente dell'HTTP Basic (nessun `PHP_AUTH_USER` né `REMOTE_USER`); il lanciatore tiene un lucchetto, un gioco per volta (`gioca.sh:12`);
- l'unica pagina fuori dalla password è `condivisa.php`, con un gettone casuale per ogni schermata (`mappa/web/condivisa.php:1-14`);
- per ogni bit nuovo della F6 sappiamo se è del **mondo** o del **giocatore** (`PROGETTO_F6.md`, §2.3, righe 140-142; il campo `stato_di` in `web/dati/catalogo.json` e `web/dati/reazioni.json`); ma i bit liberi per personaggio sono quasi finiti (`PROGETTO_F6.md:1708`).

### 3.1 Messaggi, macchie di sangue e fantasmi (Demon's Souls, 2009; Dark Souls)

**Come funziona** (letto). In Demon's Souls (FromSoftware, regia di Miyazaki) si lasciano a terra messaggi composti da frasi già pronte; chi li legge può dare un voto, e il voto ridà un po' di salute all'autore. Dove un giocatore muore resta una macchia: toccandola si vede il suo fantasma rosso negli ultimi istanti. Si vedono fantasmi bianchi di altri che giocano nello stesso luogo in un mondo parallelo, e non si può interagire con loro. Miyazaki si ispirò ad auto bloccate sulla neve che si spingevano a vicenda: una «cooperazione silenziosa» fra sconosciuti (`https://en.wikipedia.org/wiki/Demon%27s_Souls`; `https://demonssouls.wiki.fextralife.com/Online`, riassunto della ricerca).

**La tendenza del mondo** (letto). Ogni mondo va dal bianco al nero: uccidere i boss sposta al bianco, morire in carne lo sposta al nero, uccidere certi PNG lo sposta molto al nero. Il nero rende i nemici più forti e i premi migliori, e apre eventi propri. Fuori rete la tendenza è solo tua; in rete esiste anche una tendenza del server, fatta dalle azioni di tutti, che dà il punto di partenza di ogni sessione (`http://demonssouls.wikidot.com/world-tendency`).

**A Ultima VI darebbe**: la sensazione di non essere soli senza togliere il ruolo di Avatar. Un messaggio a terra davanti alle Fogne di Britain («Attento ai ratti, porta una torcia»), il segno di dove un'altra compagnia ha perso Dupre. La tendenza del mondo ha un parente stretto nel karma: si potrebbe mostrare sul sito «lo stato delle virtù di Britannia», la media dei karma di tutti.

**Rompe**: la voce del mondo. In Ultima VI tutto ciò che si legge l'ha scritto Origin; un messaggio di un giocatore va distinto bene. Le frasi composte da un vocabolario chiuso (come in Demon's Souls) proteggono il tono e tagliano gli insulti. Una tendenza del mondo **dentro** il gioco (nemici più forti) cambierebbe le regole, che per noi seguono l'originale (`PROGETTO_F6.md`, regola 12, «Parità fra i motori»).

**Costa**: sul sito, uno strato «Eco» della Mappa: S-M. In ScummVM, mostrare i messaggi quando si passa in un luogo: un canale nuovo come il diario in gioco, più un aggancio nel motore: M. Nell'originale, dentro il gioco: no, o solo con `BOOK.DAT` (non consigliato, DM10).

### 3.2 Le ossa (NetHack)

**Come funziona** (letto). Quando l'eroe muore, il livello può essere salvato così com'è e caricato nella partita di un altro: il fantasma con il nome del morto, il suo cadavere, i suoi oggetti, ognuno con 4/5 di probabilità di essere maledetto. Mai nei livelli della missione, in Sokoban o nel finale; più probabile in profondità. Programmi come Hearse scambiano le ossa fra giocatori (`https://nethackwiki.com/wiki/Bones`; `https://linux.jangnan.org/dsc/main/hearse/hearse/hearse.html`, riassunto della ricerca).

**A Ultima VI darebbe**: una tomba nel sotterraneo dove un altro Avatar ha perso un compagno, con un oggetto suo. Il gioco ha già le tombe, i cadaveri e gli oggetti che restano a terra. Le regole di NetHack insegnano due cose utili: niente ossa nei luoghi della trama, e una penalità perché non diventino un negozio.

**Rompe**: il mondo finito. Un oggetto in più che arriva da fuori è contro l'economia del gioco; un oggetto della trama (una runa, la Sfera delle Lune) non deve mai passare. Nell'originale serve scrivere nel `SAVEGAME` fra una sessione e l'altra.

**Costa**: M-L. Il banco sa già mettere oggetti nel `SAVEGAME` (`banco.py:1-35`); servirebbe un «portatore di ossa» che lo faccia sulla partita vera a gioco spento, con le regole sui luoghi e sugli oggetti, e le prove. In più c'è la decisione di scrivere nel salvataggio del giocatore (D-F5).

### 3.3 Le strutture condivise (Death Stranding, 2019)

**Come funziona** (letto). Kojima chiama il genere «strand game». Ciò che un giocatore costruisce (ponti, rifugi, generatori, scale, corde, cartelli) compare nei mondi degli altri, e col tempo la pioggia del gioco lo consuma. Le strade si costruiscono insieme, con materiali di molti. Si recuperano i carichi persi da altri e si danno «mi piace» (`https://en.wikipedia.org/wiki/Death_Stranding`).

**A Ultima VI darebbe** poco di diretto: in Ultima VI non si costruisce. L'idea che serve è un'altra: **un'opera fatta insieme**, a cui ognuno porta qualcosa nella sua partita. Per esempio i lavori del Fabbricante, o una colletta per un tempio, che si completa con i contributi di tutti e che poi «c'è» nel mondo di ciascuno.

**Rompe**: la storia, se l'opera tocca la trama. Va tenuta nelle missioni piccole della F6, e solo con bit del **mondo**.

**Costa**: L, perché è un pezzo del modello M4 (lo strato del mondo).

### 3.4 Il compagno senza nome (Journey, 2012)

**Come funziona** (letto). In ogni zona si può incontrare un altro giocatore, uno solo. Niente nomi fino ai titoli di coda, niente chat: solo una nota cantata. I progettisti temevano che nomi e parole portassero dentro pregiudizi (`https://en.wikipedia.org/wiki/Journey_(2012_video_game)`).

**A Ultima VI darebbe** un'idea di tono più che un sistema: **gli altri come presenze discrete**, non come nomi e punteggi. Nel nostro mondo la nota cantata ha un parente: Iolo che canta al bivacco (`TELEMETRIA.md:548`). Una strofa potrebbe raccontare l'impresa di «un altro straniero» senza nome.

**Rompe**: niente, se resta discreto. Una presenza dal vivo invece (un fantasma che si muove) chiede rete in tempo reale.

**Costa**: la strofa sull'altro straniero è S nel cronista, solo ScummVM. La presenza dal vivo è L.

### 3.5 I mondi persistenti piccoli: Neverwinter Nights e i MUD

**Come funziona** (letto).
- *Neverwinter Nights* su AOL, marzo 1991 - 19 luglio 1997: il motore Gold Box di SSI, per uno solo, portato in rete. Da 50 giocatori per server nel 1991 a 500 nel 1995; 115.000 giocatori in tutto. Per GameSpy le gilde e la politica contavano più del gioco (`https://en.wikipedia.org/wiki/Neverwinter_Nights_(1991_video_game)`). È un contemporaneo di Ultima VI (1990).
- *Neverwinter Nights* di BioWare (18 giugno 2002): fino a 96 giocatori per server, più i Dungeon Master, con un programma apposta per guidare la storia e muovere mostri e PNG; i «mondi persistenti» sono simili ai MUD (`https://en.wikipedia.org/wiki/Neverwinter_Nights_(2002_video_game)`).
- *I MUD* (MUD1, 1977-78, Trubshaw e Bartle, Università dell'Essex; `https://en.wikipedia.org/wiki/MUD1`). Nei MUD derivati da DikuMUD le zone si «resettano»: ogni circa 20 minuti tutti i mostri di una zona rinascono insieme; certe zone non rinascono finché c'è un giocatore dentro (`https://tagn.wordpress.com/2016/09/23/the-age-of-the-full-zone-respawn/`).

**A Ultima VI darebbe**: la figura del **narratore**, un Dungeon Master che fa vivere eventi a mano. Nel nostro caso sarebbe l'utente stesso, con il sito. E la regola del reset dice che cosa succede a un mondo comune: si svuota e va riempito.

**Rompe**: il reset è il contrario di Ultima VI, dove un PNG morto resta morto e un oggetto preso resta preso. L'utente ha già un MUD in lavorazione su Evennia (CthulhuMUD): se vuole un MUD, ha già dove farlo.

**Costa**: un mondo persistente vero è M6 (L molto lungo). Il «narratore» con il sito è M (eventi scritti a mano, letti dal gioco come il diario).

### 3.6 Il gioco per corrispondenza, a turni, e la staffetta

**Come funziona** (letto).
- *Diplomacy* per posta dal 1963; la prima ditta di giochi per posta, Flying Buffalo, nel 1970 (`https://en.wikipedia.org/wiki/Play-by-mail_game`).
- *VGA Planets* (1992): fino a 11 giocatori, ognuno manda gli ordini del turno; un «host» li elabora tutti insieme e rimanda i risultati (`https://en.wikipedia.org/wiki/VGA_Planets`).
- *Boatmurdered* (Dwarf Fortress, novembre 2006 - marzo 2007, forum di Something Awful): una **staffetta**. Ognuno dei 14 partecipanti governa la fortezza per un anno di gioco, poi passa il salvataggio al prossimo. Ne è nata una cronaca famosa a più mani (`https://en.wikipedia.org/wiki/Boatmurdered`).

**A Ultima VI darebbe** due cose molto fedeli.
- **La staffetta** tiene **un solo Avatar nella storia**. Il gioco non cambia di un byte. Cambia la serata: ognuno gioca il suo capitolo e lo racconta, e il cronista lo scrive già quasi tutto (sessioni, rami, diario, statistiche).
- **Il turno con un host** è il modo giusto per fondere i mondi a gioco spento: a fine giornata un programma legge le partite, decide i fatti del mondo e li scrive nei salvataggi. È il modello M4.

**Rompe**: la staffetta nulla del gioco; chiede pazienza (chi aspetta il suo turno) e un patto: niente caricamenti all'indietro sulla storia degli altri. Il turno con l'host scrive nel salvataggio, che oggi nessuno fa.

**Costa**: la staffetta S-M (il turno, il passaggio del salvataggio nel sito privato, il giocatore nelle sessioni). Il turno con host L.

### 3.7 Le classifiche e le cronache condivise

**Come funziona** (letto). *Junethack*, ogni giugno dal 2011: si gioca su server pubblici di NetHack con account persistenti; un sito raccoglie i dati di più server e mostra trofei, punteggi per giocatore e per clan, anche «fra varianti» (`https://nethackwiki.com/wiki/Junethack`). Sui server pubblici chi vuole vede le partite degli altri e i loro resoconti; qualcuno lo considera un vantaggio sleale per le ossa (`https://nethackwiki.com/wiki/Bones`).

**A Ultima VI darebbe**: gli Annali e i 394 traguardi della F5 visti **accanto a quelli degli amici**. «Chi ha liberato più santuari», «chi è arrivato a Hythloth», la cronaca stampabile di ciascuno (`mappa/web/cronaca_avatar.php`).

**Rompe**: lo spirito, se diventa una gara di velocità. Ultima VI premia chi guarda, parla, si perde; una classifica dei tempi spinge a correre e a leggere le soluzioni. Le classifiche vanno scelte con cura (D-F8).

**Costa**: M. Il sito oggi è di un giocatore solo (§3, elenco iniziale): servono account, partite che appartengono a qualcuno, la riservatezza.

### 3.8 La compagnia dal vivo (Diablo, Baldur's Gate, Divinity)

**Come funziona** (letto).
- *Diablo* (1996): fino a 4 giocatori su Battle.net. In più giocatori la missione principale si accorcia (sono sicure solo Lazarus e Diablo). I personaggi stavano sul PC di chi giocava, e con un editor esadecimale si barava (`https://diablobytes.com/diablo-i/multiplayer/`).
- *Baldur's Gate* (21 dicembre 1998): fino a sei giocatori, ognuno con il suo personaggio nella stessa compagnia (`https://en.wikipedia.org/wiki/Baldur%27s_Gate_(video_game)`).
- *Divinity: Original Sin*: nei dialoghi chi apre la conversazione sceglie, l'altro dice la sua; se non sono d'accordo decide una morra cinese pesata sulle caratteristiche. Ai giocatori è piaciuta e dispiaciuta (`https://www.pcgamer.com/now-playing-co-op-calamity-in-divinity-original-sin/`; `https://steamcommunity.com/app/230230/discussions/3/522730702086831405/`, riassunto della ricerca).

**A Ultima VI darebbe** la forma più vicina al gioco così com'è: **un Avatar e la sua compagnia**, fino a otto (`N:core/party.h:151-153`). Un amico guida Iolo, un altro Shamino. Il gioco ha già i pezzi: in combattimento il modo COMMAND fa decidere al giocatore l'azione di ogni membro, turno per turno (`mappa/manuale/manuale_uso.json`, «Le icone dei comandi»; `N:actors/u6_work_types.h:30`), e la modalità «solo» stacca un membro dalla compagnia (OBJLIST a 0x1c6a, `banco.py:34`).

**Rompe**: i dialoghi a parole chiave, che sono per una persona sola alla tastiera. Chi parla con Lord British? Gli altri aspettano. Le agende e il tempo: il gioco si ferma solo per il giocatore, non per quattro. La storia: Diablo mostra che la co-op tende ad accorciarla. E la fiducia: chi tiene il salvataggio comanda.

**Costa**: dipende dal come. «Lo schermo condiviso», cioè una sola ScummVM sul server e gli amici che la vedono e si passano la tastiera in combattimento: M-L, quasi tutto fuori dal motore. Una vera co-op con un client per ognuno: L molto lungo, perché Nuvie non ha nessuna rete (§2.4).

### 3.9 Il mondo che continua fra le sessioni (il «tick»)

**Come funziona** (letto). *Animal Crossing* (14 aprile 2001): il gioco segue l'orologio vero. Il villaggio non si aggiorna a console spenta: al caricamento il gioco confronta l'ora dell'ultima volta con quella di adesso e applica la differenza tutta insieme. Fino a quattro abitanti condividono un villaggio, con la bacheca e la posta; si visita il villaggio di un altro con la scheda di memoria, ma da ospiti si ha meno diritti (`https://en.wikipedia.org/wiki/Animal_Crossing_(video_game)`). Nei giochi dell'utente su Balthasar il tick è un cron che non muove le cose una per una: calcola lo stato all'ora presente dall'ultimo istante, con un caso deterministico, «lazy, idempotente e rigiocabile» (`/data/claude/Atlantik/docs/DESIGN.md:100-105`). E quando il comandante non c'è, decide per lui il primo ufficiale secondo una «dottrina» (`Atlantik/docs/DESIGN.md:426`).

**A Ultima VI darebbe** la sensazione di un mondo che vive senza di te: al ritorno, Britannia è andata avanti. Ma Ultima VI ha già il suo tempo, con le agende ora per ora, le lune, i giorni.

**Rompe**: il tempo del gioco. Se il calendario di Britannia corre con l'orologio vero, l'Avatar che torna dopo una settimana trova le lune altrove, e le missioni a tempo cambiano. Ultima VI non ha missioni che scadono per il calendario, ma il calendario è parte del gioco (le lune e i portali). Far correre il tempo in un salvataggio è possibile (il banco scrive l'ora, `banco.py:34`), ma è contro il patto «il gioco come l'originale».

**Costa**: un tick di cose **fuori dal gioco** (lettere, voci, eventi sul sito, il lavoro del Fabbricante finito «mentre eri via»): M. Un tick **dentro** il salvataggio: L, con lo stesso scrittore del §3.2.

### 3.10 Le forme in una tabella

| Forma | Esempio | Un solo Avatar resta? | Tocca il gioco? | originale | ScummVM | Impegno |
|---|---|---|---|---|---|---|
| Cronache e trofei comuni | Junethack | sì | no | sì | sì | M |
| Staffetta su un salvataggio | Boatmurdered | sì, uno per tutti | no | sì | sì | S-M |
| Messaggi e macchie | Demon's Souls | sì, uno per mondo | poco | solo sul sito | sì | M |
| Il compagno senza nome | Journey | sì | poco | no | sì (canto) | S |
| Ossa | NetHack | sì, uno per mondo | sì (oggetti) | sì, a gioco spento | sì | M-L |
| Opere comuni, turni con host | Death Stranding, VGA Planets | sì, uno per mondo | sì (bit del mondo) | sì, a gioco spento | sì | L |
| Mondo che continua | Animal Crossing, Atlantik | sì | fuori dal gioco: no; dentro: sì | come sopra | come sopra | M / L |
| Compagnia dal vivo | Baldur's Gate, Divinity | sì, uno in tutto | sì | no | sì | M-L / L+ |
| Mondo persistente comune | U6O, NWN, MUD, UO | no, uno per giocatore | tutto | no | no (motore nuovo) | L+ |

---

## 4. Che cosa di Ultima VI ogni forma tocca

Il metro per giudicare (deduzione; lo approfondisce la ricerca «fedeltà»):

- **Le virtù e il karma.** Il karma è della persona che gioca e misura ciò che fa. In una staffetta si mescola (di chi è il furto?); nei mondi separati resta di ciascuno; in U6O è di ciascuno ma gli altri ti vedono rubare.
- **I compagni.** Iolo, Shamino e Dupre sono amici dell'Avatar da tre giochi. In un mondo comune ce n'è uno solo per tutti (U6O li fa contendere). Nella compagnia dal vivo diventano persone vere: è bello, ma Iolo non è più Iolo se lo guida un amico che non parla come lui.
- **I dialoghi a parole chiave.** Sono per uno solo alla tastiera, con il tempo di pensare. Ogni forma dal vivo li mette in difficoltà; le forme asincrone no.
- **Le agende dei PNG.** Il mondo vive ora per ora. Un mondo comune le spezza (chi è dentro la bottega?); il tempo che corre da solo le sposta.
- **Un solo Avatar nella storia.** Ultima VI racconta di uno straniero chiamato da Lord British, il falso profeta per i gargoyle. Tutte le forme asincrone e la staffetta lo tengono; la compagnia dal vivo anche; solo il mondo comune lo moltiplica.
- **Il mondo continuo e finito.** Niente livelli, niente rinascite, un oggetto preso è preso. Ossa e reset lo toccano; le eco e le cronache no.

---

## 5. Sei modelli concreti per la F7

Dal più leggero al più ambizioso. Ogni modello si può fare da solo; alcuni si sommano (§7). In ogni scheda: l'idea, chi e dove, che cosa tiene e che cosa rompe, che cosa serve con ciò che abbiamo, impegno, rischi, e una serata raccontata.

### M1. Le Cronache comuni

**L'idea.** Ognuno gioca la **sua** partita, con il suo Avatar, quando vuole, nel motore che vuole. Il sito privato diventa a più voci: ogni giocatore ha il suo diario, i suoi Annali, i suoi traguardi; una «Sala comune» mostra ciò che ciascuno **sceglie** di mostrare: le righe del diario, le schermate, i traguardi, la cronaca stampabile. Il gioco non cambia.

**Tiene** tutto il gioco. **Rompe** niente del gioco; nel sito rompe l'idea di «un sito per un giocatore» (la tabella `partite`, `cronista.py:448-449`; il lucchetto di `gioca.sh:12`, se si gioca tutti su Balthasar).

**Serve**: un giocatore per ogni partita e sessione; account distinti (oggi l'HTTP Basic dà un solo `.htpasswd` condiviso con Ezine, `mappa/LEGGIMI.md:6`); la scelta di che cosa è visibile agli altri (diario sì, appunti e ritratti personali no, come già per `condivisa.php:10-13`); un cronista per giocatore o uno che sa di più giocatori. Dove gioca ciascuno è la D-F3.

**Impegno**: M. **Rischi**: la riservatezza (che cosa vede l'altro); un amico deve avere la sua copia del gioco **e** la nostra build italiana, che contiene testo di Origin (D-F3).

**Una serata.** Alla stessa ora Elena, a casa sua, gioca la sua partita in ScummVM e muore due volte nelle fogne. Mercoledì mattina, nella Sala comune, Rinaldo legge la riga del diario di Elena, «Dupre è caduto contro i ratti; Lord British lo ha riportato in vita», e la schermata che lei ha scelto di mostrare. Accanto, i traguardi: Elena ha «Di casa a Paws»? No, non ancora.

### M2. La staffetta dell'Avatar

**L'idea.** **Una sola campagna, un solo Avatar, più giocatori a turno**, come Boatmurdered. Ognuno gioca un capitolo: una sera, o un giorno di Britannia, o fino a un traguardo scelto prima. Poi passa la mano. Il cronista scrive chi ha giocato ogni capitolo, e la Cronaca dell'Avatar diventa un libro a più mani.

**Tiene**: tutto il gioco, e in più l'unicità dell'Avatar. **Rompe**: il karma diventa di tutti (si discute chi ha rubato la pagnotta); chi aspetta il turno non gioca.

**Serve**: un turno con un lucchetto nel sito («ora tocca a Elena»); il salvataggio che passa dal sito privato, mai pubblico, perché nasce dai file di Origin; il giocatore scritto nelle sessioni del cronista; una regola sui caricamenti (chi ricarica non cancella il capitolo di un altro: il cronista già distingue «la storia» e «tutto il vissuto», `PROGETTO_F5.md:282-285`).

**Impegno**: S-M, sopra M1 o anche senza (in versione minima basta un solo sito e il nome di chi gioca). **Rischi**: un passaggio di salvataggio fra motori diversi (da ScummVM all'originale non si torna, `PROGETTO_F6.md:859`): la staffetta va fatta tutta in un motore, o solo dall'originale verso ScummVM.

**Una serata.** È il turno di Marco. Apre il sito: «Capitolo 4 di Rinaldo l'Avatar. Giocato finora da Elena (cap. 1, 3) e da Rinaldo (cap. 2). Ultimo salvataggio: Trinsic, 12 del mese, ore 9.» Legge le ultime righe di Elena: la nave non c'è ancora, ci vogliono 300 monete. Gioca due ore, mette insieme le monete e compra la nave. Prima di chiudere scrive in una riga perché ha lasciato Shamino a Britain. Salva, chiude: il turno passa a Rinaldo, che domani trova la nave in porto.

### M3. Le eco dei viandanti

**L'idea.** Ognuno ha la sua Britannia, come in M1. Ma qualcosa delle altre Britannie arriva nella tua, **in forma di eco**: messaggi lasciati in un luogo, con frasi composte da un piccolo vocabolario in italiano antico del gioco; le tombe dei compagni caduti di altri, senza oggetti (o con un oggetto da poco); la strofa di Iolo al bivacco che canta l'impresa di «un altro straniero»; una visione nella sfera di cristallo. Nell'originale le eco stanno solo sul sito, in uno strato «Eco» della Mappa; in ScummVM anche nel gioco.

**Tiene**: un Avatar per mondo, la storia, le regole. **Rompe**: un poco la voce del mondo (testi non di Origin), per questo il vocabolario chiuso e una cornice chiara («Qui un viandante ha inciso: ...»). Rompe la parità fra i motori: l'originale vede le eco solo sul sito.

**Serve**: M1 (sapere chi è chi); un canale nuovo dal cronista al motore, come il diario in gioco (`TELEMETRIA.md:444-456`), con l'elenco delle eco per luogo; un aggancio nel motore che le mostra nella pergamena quando si entra in un luogo; il canto al bivacco che sa di altre partite (`TELEMETRIA.md:548`). Le tombe con oggetti sono il passo «ossa» (§3.2): scrivere nel `SAVEGAME` a gioco spento, da decidere a parte (D-F5).

**Impegno**: M per messaggi, canto e strato del sito; M-L con le tombe nel salvataggio. **Rischi**: le frasi dei giocatori (anche fra amici, meglio un vocabolario); la manutenzione della patch di ScummVM; le eco che svelano la trama (serve il livello di spoiler, che il sito già ha).

**Una serata.** Rinaldo scende a Despise. Al primo bivio la pergamena scrive: «Un viandante ha inciso nella roccia: "Pericolo. A sinistra. Torcia."» Più avanti una croce di legno: «Qui riposa Katrina, compagna di un altro straniero.» Rinaldo torna indietro e prende a destra. Al bivacco Iolo canta: «D'un altro straniero si narra in Britain, / che vinse i ratti sotto la città...». Sul sito, la mattina dopo, Elena vede che qualcuno ha letto il suo messaggio e lo ha trovato utile.

### M4. Britannia che continua

**L'idea.** Uno **strato del mondo** comune, sopra mondi separati. Ognuno ha il suo Avatar e la sua storia, ma alcune cose sono del mondo e valgono per tutti: i bit marcati «mondo» nella F6 (il Fabbricante torna al lavoro, Matt ha sentito la musica, de Hugh ha rinunciato alla caccia, Lazeena sa che Artegal vive: `PROGETTO_F6.md:1704`), opere fatte insieme (una colletta per un tempio, le botteghe che finiscono la merce), un calendario delle notizie. A gioco spento, un **host** come quello di VGA Planets legge le partite, decide i fatti del mondo e li scrive nei salvataggi di tutti; nei dialoghi qualche riga nuova dice «un altro straniero è passato di qui».

**Tiene**: la storia principale di ciascuno; le regole dell'originale. **Rompe**: «un solo Avatar», in parte, perché il mondo sa che ce ne sono altri; il mondo finito, se le opere comuni toccano oggetti; la tabella dei bit, che è quasi esaurita (`PROGETTO_F6.md:1708`): i bit per giocatore vanno tenuti fuori dai flag, e un byte mescola già bit del mondo e del giocatore.

**Serve**:

**Impegno**: L. **Rischi**: un salvataggio rovinato da una scrittura sbagliata (servono copie e un controllo come quello del banco); incoerenze («il Fabbricante lavora» ma nella tua partita non sei mai stato a Gargoyle); la storia degli altri che ti svela la tua.

**Una serata.** Elena, ieri, ha fatto tornare al lavoro il Fabbricante, nella Terra dei Gargoyle. Stanotte l'host di Britannia ha letto la sua partita e ha scritto il fatto nel mondo. Stasera Rinaldo arriva alla Terra dei Gargoyle per la prima volta: il Fabbricante lavora già, e dice che «un'altra figura dalla pelle rosa» è passata prima di lui. Rinaldo non ha il karma di quell'impresa, che è di Elena; ma trova la bottega aperta. Sul sito, la «Gazzetta di Britannia» del giorno ha una riga sola: il Fabbricante ha ripreso il lavoro.

### M5. La compagnia dal vivo

**L'idea.** Una serata insieme, tutti in linea alla stessa ora. **Un Avatar e la sua compagnia**: l'ospite guida l'Avatar e parla con i PNG; ogni amico prende un compagno (Iolo, Shamino, Dupre) e lo guida in combattimento, nel modo COMMAND, quando è il suo turno. Fuori dal combattimento la compagnia segue l'Avatar come nel gioco; un amico può staccarsi in modalità «solo» per esplorare (`banco.py:34`).

Due modi molto diversi di farlo:
- **(a) lo schermo condiviso**: una sola ScummVM sul server (o sul PC dell'ospite), gli altri la guardano dal browser e ricevono la tastiera nel turno del loro compagno. Il motore cambia poco: un aggancio che dice di chi è il turno;
- **(b) un client per ognuno**: ognuno vede la sua finestra, il server tiene lo stato. In Nuvie non c'è niente di rete (§2.4).

**Tiene**: l'Avatar unico, la compagnia, il combattimento a turni, il mondo. **Rompe**: i dialoghi (uno parla, gli altri guardano; si può dare agli amici un modo di «suggerire» una parola, come in Divinity ma senza dadi); il tempo (nessuno può fermarsi a leggere un libro); la serata finisce quando l'ospite chiude. E i compagni perdono la loro voce: Iolo sceglie da sé solo se lo guida il gioco.

**Serve** per (a): un server di schermo e di tasti dietro il proxy sotto sottopercorso (come per gli altri servizi di Balthasar, nota `balthasar-hsts-reverse-proxy` nella memoria), un'istanza di ScummVM per partita, un aggancio nel motore per il turno; per (b): rifare il ciclo del gioco come client e server. **Impegno**: (a) M-L; (b) L molto lungo. **Rischi**: latenza e attese; chi tiene il salvataggio; la sicurezza di un servizio dal vivo aperto agli amici; e la fatica di trovare tre persone libere la stessa sera.

**Una serata.** Venerdì alle nove Rinaldo apre la partita sul server; Marco ed Elena entrano dal browser. Marco prende Dupre, Elena Iolo. In città guida tutto Rinaldo; Elena scrive nella chat «chiedi della runa». Nelle fogne arrivano i ratti: il gioco passa a turno a ciascuno. Marco, con Dupre, va avanti da solo e viene morso; Elena tira con la balestra di Iolo da dietro. Finito lo scontro, Rinaldo torna al castello e parla con Lord British; gli altri aspettano e leggono. Alle undici e mezza si salva, e il cronista scrive nel diario chi ha guidato chi.

### M6. Una Britannia per tutti

**L'idea.** Un mondo persistente comune, come U6O o un MUD: ognuno è uno straniero con il suo personaggio, tutti nella stessa Britannia, insieme o no. La storia è di ciascuno (flag per giocatore, oggetti della trama «a fasi», come U6O); i mostri rinascono; i compagni sono di chi li prende per primo, o ognuno ha una copia.

**Tiene**: la mappa, i PNG, la grafica, una parte delle regole. **Rompe**: l'Avatar unico, le agende (molti giocatori in una bottega), il mondo finito (le rinascite), i dialoghi pensati per uno. Rompe anche la nostra mod: i listati e la traduzione andrebbero riportati in un motore nuovo, come U6O ha riscritto i dialoghi.

**Serve**: un motore nuovo o un Nuvie trasformato in server, client per tutti, account, moderazione. **Impegno**: L molto lungo, anni. **Alternativa**: U6O esiste già, in inglese, con client per Windows e server per Linux; si può provare come confronto (D-F9).

**Una serata.** Rinaldo entra nel castello di Lord British. Nella sala del trono ci sono altri tre Avatar; uno chiede in chat chi vuole scendere con lui a Destard. Iolo non c'è: è già nella compagnia di un altro. Rinaldo assolda un mercenario e parte. Dentro il dungeon i draghi uccisi un'ora prima sono già rinati.

### 5.7 I sei modelli a confronto

| | M1 Cronache | M2 Staffetta | M3 Eco | M4 Continua | M5 Dal vivo | M6 Per tutti |
|---|---|---|---|---|---|---|
| Insieme alla stessa ora | no | no | no | no | sì | a scelta |
| Avatar nella storia | uno per giocatore | **uno in tutto** | uno per giocatore | uno per giocatore, il mondo sa degli altri | **uno in tutto** | tanti |
| Il gioco cambia | no | no | poco (ScummVM) | sì (salvataggi, dialoghi) | sì (motore) | tutto |
| originale | sì | sì | solo sul sito | sì, a gioco spento | no | no |
| Persistenza condivisa | il sito | la campagna | le eco | il mondo | la serata | il mondo |
| Impegno | M | S-M | M (M-L) | L | M-L / L+ | L+, anni |
| Rischio maggiore | riservatezza | attese, karma comune | voce del mondo | salvataggi, coerenza | latenza, dialoghi | fedeltà |

---

## 6. Che cosa resta da sapere prima di scegliere

- **Chi gioca.** Due amici fidati, una decina, una comunità? Tutti i costi cambiano con questa risposta (D-F2).
- **Dove giocano e con quali file.** Chi gioca deve avere la sua copia del gioco; la nostra traduzione contiene testo di Origin e non va in pubblico (`mappa/LEGGIMI.md:8-9`). Se gli amici giocano sul loro PC, ricevono la build italiana in privato; se giocano su Balthasar, i file non escono ma serve un servizio di gioco remoto. È la D-F3; i dettagli tecnici sono della ricerca «server».
- **Se il motore della F7 è ScummVM.** La F6.8 lo dà per scontato (`PROGETTO_F6.md:1703`). Nelle forme di questa ricerca l'originale regge M1, M2 e, a gioco spento, M4; non regge M3 dentro il gioco né M5. Va deciso per primo, con la ricerca «motore».
- **Una prova che costa poco e chiarisce molto**: una staffetta di prova a due, su una copia della campagna, per vedere se la serata «a capitoli» piace davvero. Non fatta: chiede giocatori veri.

---

## 7. Una strada a tappe (la mia proposta)

1. **Tappa 1, M1 con M2 in versione minima** (M). Account e giocatori nel sito; la Sala comune; la staffetta come modo di gioco possibile, accanto alle partite separate. Il gioco non cambia. Qualcosa di giocabile presto.
2. **Tappa 2, M3 senza scrivere nei salvataggi** (M). Messaggi a vocabolario chiuso, strato «Eco» della Mappa, eco nella pergamena e nel canto di Iolo in ScummVM. L'originale le vede sul sito.
3. **Poi, solo se la tappa 2 piace e si sa chi gioca**: o M4 (lo strato del mondo, L), o M5 nella forma (a) (lo schermo condiviso, M-L). Non tutte e due insieme.
4. **M6 no.** Esiste U6O: se l'utente è curioso, si prova quello.

Perché questo ordine (deduzione): le prime due tappe tengono **un solo Avatar per storia**, non toccano le regole né i salvataggi, funzionano nell'originale, e riusano ciò che F5 e F6 hanno costruito (cronista, Annali, diario in gioco, canto, condivisione). Danno subito la sensazione di un mondo abitato da altri, e lasciano aperte tutte le strade dopo.

---

## Decisioni proposte

Per ogni domanda la prima opzione è quella che consiglio.

**D-F1. Quale forma del gioco a più giocatori?**
- (a) **A tappe**: prima le Cronache comuni con la staffetta (M1 + M2), poi le eco (M3); M4 o M5 si decidono dopo. **Consigliata**: tiene un solo Avatar per storia, il gioco come l'originale e l'originale, e dà qualcosa di giocabile alla prima tappa. Impegno: M per la prima tappa, M per la seconda.
- (b) Subito la compagnia dal vivo con lo schermo condiviso (M5 a): la più «insieme», ma chiede serate a orario fisso, un servizio dal vivo sul server e lascia fuori l'originale. M-L.
- (c) Subito lo strato del mondo (M4): il più «persistente», ma scrive nei salvataggi e nei dialoghi, ed è il più rischioso. L.
- (d) Un mondo comune alla U6O (M6). L molto lungo; sconsigliata.

**D-F2. Chi sono i giocatori?**
- (a) **Pochi amici fidati, da due a sei**, ognuno con la sua copia del gioco, invitati dall'utente. **Consigliata**: è la misura di tutti i modelli da M1 a M5, la fiducia fra amici semplifica i controlli, e la riservatezza resta gestibile. S (decidere), poi i costi di ogni modello.
- (b) L'utente da solo, con più Avatar e più campagne (la «carriera» della F5 vista come Sala comune): la F7 diventa quasi M1 senza altri. S-M.
- (c) Una comunità aperta di appassionati: chiede di dare fuori la traduzione, che contiene testo di Origin, e moderazione vera. Sconsigliata per i vincoli. L.

**D-F3. Dove giocano gli altri, e con quali file?**
- (a) **Ognuno sul suo PC, con la sua copia del gioco**; il sito privato riceve diario e salvataggi; la build italiana passa da mano a mano solo a chi ha il gioco, mai in un luogo pubblico. **Consigliata** per M1-M3: non serve un servizio di gioco sul server, e l'originale resta possibile. Va confermato dall'utente, perché la build contiene testo di Origin. M (strumenti per il PC dell'amico: lanciatore, cronista o invio dei dati).
- (b) Tutti su Balthasar, dal browser (schermo remoto): i file del gioco non escono dal server, ma serve un servizio dal vivo e una copia del gioco per ognuno. Necessario per M5 a. M-L.
- (c) Solo l'utente gioca; gli altri leggono le Cronache. S.

**D-F4. Quanti Avatar nella storia?**
- (a) **Uno per mondo**: ognuno è l'Avatar della sua Britannia, e gli altri sono eco «di un altro straniero». **Consigliata**: rispetta la storia, regge M1, M3 e M4. Nessun costo proprio.
- (b) Uno solo per tutti: la staffetta (M2) o la compagnia dal vivo (M5). Il più fedele, ma una campagna sola alla volta.
- (c) Molti Avatar nello stesso mondo (M6). Sconsigliata.

**D-F5. Che cosa degli altri entra dentro il gioco?**
- (a) **Solo ciò che il motore legge da un file accanto al sito**, come il diario in gioco (ScummVM); nell'originale nulla, gli altri restano sul sito. Nessuna scrittura nel salvataggio del giocatore. **Consigliata** per le prime tappe: nessun rischio per le partite, ponte sempre in sola lettura. M.
- (b) Anche scritture nel `SAVEGAME` a gioco spento (tombe, bit del mondo), con copia di sicurezza e controllo come il banco: apre M3 completo e M4. M-L.
- (c) Niente dentro il gioco, solo il sito. S.

**D-F6. Le parole dei giocatori nel mondo**
- (a) **Un vocabolario chiuso** in italiano del gioco («Pericolo», «A sinistra», «Torcia», «Lode a ...»), come i messaggi di Demon's Souls. **Consigliata**: tiene il tono del mondo e non chiede moderazione. S-M (scrivere il vocabolario, poche decine di parole e forme).
- (b) Testo libero breve, solo sul sito, mai nel gioco. S.
- (c) Testo libero anche nel gioco. Sconsigliata: rompe la voce del mondo.

**D-F7. Il tempo**
- (a) **Il tempo del gioco resta di ogni partita**, come nell'originale; corre solo il tempo vero del sito (la Gazzetta, le eco nuove). **Consigliata**: le lune, le agende e i portali restano come l'originale. Nessun costo proprio.
- (b) Un tick che fa accadere cose fuori dal gioco mentre non si gioca (lettere, notizie, lavori finiti), lette al ritorno. M.
- (c) Il calendario di Britannia che corre con l'orologio vero dentro i salvataggi. L; sconsigliata.

**D-F8. Gare e classifiche**
- (a) **Nessuna classifica di tempi o punteggi**; solo i traguardi uno accanto all'altro e le cronache. **Consigliata**: Ultima VI premia chi guarda e parla, non chi corre. S, dentro M1.
- (b) Classifiche gentili scelte una per una (chi ha visitato più luoghi, chi ha parlato con più PNG). S-M.
- (c) Classifiche complete, anche di velocità. Sconsigliata.

**D-F9. Provare Ultima VI Online come confronto?**
- (a) **No per ora**; lo si guarda come documento (il suo codice è letto qui). **Consigliata**: è in inglese, senza la nostra mod, con un client per Windows a 32 bit; non serve alla nostra strada. Nessun costo.
- (b) Sì: provare il server per Linux in un contenitore usa e getta, con una copia del gioco, solo in locale, per vedere com'è un Ultima VI a più giocatori. S-M, senza porte aperte all'esterno.

FINE
