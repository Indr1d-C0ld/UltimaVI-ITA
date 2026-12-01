# Britannia, fase 6: il mondo reagisce e le piccole missioni

*Documento di progetto · terza stesura, rivista dopo due critiche, 8 ottobre 2026 · Ultima VI in italiano*

> **Stato al 9 ottobre 2026, sera.** Le decisioni D2-D53 sono prese, tutte con la consigliata: D2-D51 la mattina dell'8, D52 e D53 la sera, il 9 le tre domande nate dalla F6.2, le quattro nate dalla F6.3 e le scelte di testo della F6.4 (§7). **F6.0 è fatta e pubblicata.** **F6.0b è fatta.** **F6.1, F6.2, F6.3 e F6.4 sono fatte e pubblicate.** **F6.5 è fatta**: i difetti dell'originale del §3.7 sono corretti nei dialoghi, cioè le cinque consegne che lasciavano l'oggetto in borsa, la resurrezione gratis nei sei guaritori, Charlotte e il nome di Mortude (13 listati, una voce nuova del `.po`, e due domande col nome del giocatore riordinate); e la nostra ScummVM confronta la qualità degli oggetti nei dialoghi come l'originale (D52 a). Tutto collaudato. I quattro difetti dei collaudi stavano nei documenti e nell'interprete dei listati, e sono corretti; la build vera è rifatta alla chiusura (20:05). Il sito aspetta la pubblicazione (quattro file di `W:dati/`, §5.0). Restano da decidere alcune piccolezze (§5.0, «Che cosa resta dopo la F6.5»). I passi dei dialoghi sono finiti: restano F6.6, F6.7 e F6.8. Il dettaglio è al §5.0, le prove della F6.1 al §4.5, della F6.2 al §4.6, della F6.3 al §4.7, della F6.4 al §4.8, della F6.5 al §4.9.
>
> **Aggiornato al 14 ottobre 2026.** Il sito della F6.5 è pubblicato. **F6.6 è fatta**: il listino delle botteghe (83 botteghe, 450 voci, scritto da un generatore che esegue i listati), con il libro «Botteghe» del Manuale, lo strato della Mappa, la sezione «Bottega» dei Personaggi e nove traguardi; la prova P-B3 è fatta. I diciotto difetti dei collaudi stavano nei dati e nelle pagine, e sono corretti; nessun listato è cambiato. Il sito aspetta la pubblicazione (dieci file, §5.0, con un'avvertenza su `comune.js`), e c'è una piccola decisione, la colletta di Fentrissa. **F6.7 è fatta** (chiusa il 14/10): in ScummVM le agende col giorno della settimana e l'arrivo al lavoro come nell'originale, gli strumenti, la finestra di testo, l'aiuto dei tasti e il vento sotto terra come nell'originale, la carta di Britannia col tasto W e la sfera di cristallo, il bardo che canta al bivacco la strofa del cronista, che arriva anche nella Cronaca. Resta aperto un difetto piccolo del motore (alcune correzioni valgono anche per gli altri due giochi di Nuvie), e anche il sito della F6.7 aspetta la pubblicazione (§5.0). Le prove della F6.6 sono al §4.10, quelle della F6.7 al §4.11.
>
> **Aggiornato al 15 ottobre 2026: la F6 è chiusa.** I siti della F6.6 e della F6.7 sono pubblicati. **F6.8 è fatta** (14 e 15/10): in ScummVM lo slot 1 si chiama «Salvataggio Originale» ed è protetto; il salvataggio dell'originale, caricato da lì, arriva intatto, salvo poche cose che Nuvie rifà a ogni caricamento. Con la F6.8 sono fatte anche la colletta di Fentrissa, corretta nella mod come deciso il 14/10, e le rifiniture rimaste dalla F6.6 e dalla F6.7: la moneta di `NEW` di 0 tolta da ScummVM, la pergamena dello stile nuovo in italiano, le correzioni della F6.7 messe sotto Ultima VI, i commenti e le pagine del sito. I collaudi hanno trovato cinque difetti, tutti corretti. La build vera e il Manuale sono rifatti alla chiusura; il sito aspetta la pubblicazione (sei file, §5.0). Le prove della F6.8 sono al §4.12; che cosa resta per la F7 è in fondo al §5.0.
>
> **Aggiornato al 25 novembre 2026.** Il progetto è stato trasferito sulla macchina Melchior; il motore è la sola ScummVM italiana. **F6.9 è fatta e chiusa** (15/10): il backup notturno (`tools/backup.py`), `NEW` di 0 nell'interprete dei listati, il pulsante Salva dello slot protetto, e la discesa nei sotterranei, che il cronista riconosce anche con molti passi fra due letture.

La F6 è approvata (`mappa/studio/PROGETTO_F5.md:1166-1175`). Questa stesura sostituisce quelle del 7 e dell'8 ottobre. Riunisce le **seconde stesure** delle cinque ricerche, scritte l'8 ottobre in `mappa/studio/_lavoro/f6/`, e le correzioni di due critiche dello stesso giorno, `critica_fedelta.md` (fedeltà e italiano) e `critica_fattibilita.md` (fattibilità, collaudo e ordine). Ogni rilievo delle critiche è stato verificato sul codice e accolto o respinto: l'elenco, con il motivo, è al §8. Le abbreviazioni dei percorsi (`N:`, `W:`, `f6/`…) e la scala dell'impegno sono nelle «Note per la lettura», subito dopo la sintesi.

---

## 1. Sintesi in una pagina

**Che cosa propone la F6.**

1. **Due piccole missioni, fatte nella F6.1 e collaudate** (§3.1, §3.2). *Il silenzio di Matt*: Anya chiede una magia che ridia l'udito al marito; la risposta, passando per Tiberius e Kenneth, è la figlia Ariana che alla taverna suona 'Pietre' con le mani del padre sulla cassa del clavicembalo (+5 e +5 di karma). *Le rune restituite*: Whitsaber e Ariana riprendono la runa da chi la porta, controllano che sia arrivata e la riprestano a richiesta (+5, una volta).
2. **Il mondo si accorge di te** (§3.3): 33 battute di 23 personaggi, ciascuna detta una volta sola: le imprese della missione, Skara Brae dopo Quenton, i compagni e il karma basso. *Il primo lotto, le imprese (19 battute), è fatto nella F6.2; gli altri due, Skara Brae e i compagni con il karma basso (14 battute), nella F6.3. Tutti e tre collaudati.*
3. **Sei piccole missioni nuove** dai fili lasciati a metà da Origin (§3.4): Lazeena e Artegal, il lutto del Fabbricante gargoyle, i fiori di Manrel, Sylaina e la carta di Nathaniel, il «demone» del deserto, le sorelle Karina e Penumbra. *Fatte nella F6.4 e collaudate.*
4. **Le due proposte rimaste aperte dalla F5** (§3.5, §3.6): l'obolo al mendicante Heftimus (+2 di karma, una volta) e il bardo della compagnia che al bivacco canta le imprese, in strofe composte dal cronista. *L'obolo è fatto nella F6.4, il canto nella F6.7.*
5. **I difetti dell'originale** trovati dalle ricerche (§3.7): le consegne che nell'originale danno il premio e lasciano l'oggetto in una borsa; la resurrezione gratis per chi ha l'oro; Charlotte che compra la lana solo dall'Avatar; il nome di Mortude, che non compare mai. *Corretti nella F6.5 e collaudati; con la F6.5 anche la nostra ScummVM guarda la qualità degli oggetti nei dialoghi, come l'originale (D52 a).*
6. **Le botteghe** (§3.8): 82 personaggi e 467 voci di listino, in un libro del Manuale, in uno strato della Mappa e nella scheda dei Personaggi, generati da un interprete che esegue i listati. *Fatte nella F6.6: 83 botteghe e 450 voci, con nove traguardi; P-B3 provata. Nella F6.8 la colletta di Fentrissa per un atto rende l'oro a tutti (decisione del 14/10).*
7. **ScummVM più vicino all'originale, e un aiuto in più** (§3.8-§3.10): le agende col giorno della settimana, i tasti degli strumenti, la finestra di testo, l'aiuto dei tasti; la carta di Britannia disegnata da Origin e mai usata, con il tasto W e la sfera di cristallo. *Fatto nella F6.7 (§5.0); nella F6.8 quelle correzioni valgono solo per Ultima VI, e la pergamena dello stile nuovo è in italiano.*
8. **Il salvataggio dell'originale in ScummVM** (§3.10): lo slot «Salvataggio Originale», che era guasto. Dalla F6.0b carica il salvataggio dell'originale; nella F6.8 diventa protetto. È il primo ponte verso la F7. *Fatto nella F6.8 (§3.10, §4.12).*

**Come si lavora** (§5). Dieci passi. Prima di tutto si mette al sicuro il materiale delle ricerche, che oggi sta solo nella `/tmp` (D49). Il **lotto zero** (F6.0) porta in `tools/` l'interprete dei listati e mette in ordine registri e sito. Il **banco di prova** (F6.0b) prepara i salvataggi di prova (D50). Poi i dialoghi, in fila (F6.1-F6.5); accanto, le botteghe (F6.6) e il motore (F6.7); in fondo lo slot «Salvataggio Originale» (F6.8). **Da 36 a 61 sessioni di lavoro**: il nucleo dei dialoghi, con i due lotti preparatori, ne vale da 17 a 32.

**Che cosa ha cambiato la revisione** (§8): Manrel non punisce più chi dice la verità; le agende di ScummVM si scrivono nuove sulla regola dell'originale; undici reazioni corrette per fedeltà (le rune «da quando fu recuperato il Codex», all'altare si **medita**, Shamino ama la Foresta Profonda); l'obolo senza la mappa regalata; la ramanzina del karma basso che non si ripete a ogni oscillazione; la modalità purista rispettata; la resurrezione provata nell'originale prima di correggerla.

**Già deciso** (7 ottobre). La musica della scena di Matt è raccontata (D6). L'uovo di Shubin dà karma una volta sola, ed è fatto: è la regola di tutto il karma nuovo della F6 (`traduzione/bug_originali.md:199`). Nel salvataggio dell'originale la lingua gargoyle sta in OBJLIST a 0x1c4f, non a 0x1c5f come in Nuvie (`traduzione/bug_originali.md:204-211`). Iolo che canta e il gesto della virtù, rimasti da confermare nella F5, hanno ora una raccomandazione (D28-D30).

**Le decisioni** sono 51, tutte al §7, con la consigliata sempre per prima: se vanno bene tutte le consigliate, basta dirlo. Le prove della F6.0b ne hanno aggiunte due, D52 e D53, decise la sera dell'8 ottobre con la consigliata. Servivano **subito** D49 (il materiale delle ricerche), D50 (il banco di prova) e D2 (l'ordine dei lavori). Le altre servono prima del passo che le usa; le più pesanti sono D12 (quante reazioni), D20 (quali fili), D28 e D29 (le proposte della F5), D31 e D32 (i difetti dell'originale), D40 (le agende) e D42 (la carta).

---

## Note per la lettura

**Le ricerche**, in `mappa/studio/_lavoro/f6/`:

- `missioni.md`: il silenzio di Matt (proposta 15) e le rune restituite (22), con listati, 61 traduzioni e dati del portale già in bozza;
- `reazioni.md`: il mondo si accorge di te (17), cioè l'elenco chiuso che la critica chiedeva;
- `fili.md`: i fili lasciati a metà dall'originale, cioè le piccole missioni nuove;
- `botteghe.md`: merci, prezzi e orari (30), con un interprete che esegue i listati;
- `motore.md`: la carta di Britannia (32), Iolo che canta, il gesto della virtù (31) e i limiti rimasti aperti dalla F5.

Le proposte vengono dalle schede dello studio (`mappa/studio/meccaniche.md:410`, `463`, `533`, `627`, `640`, `652`: schede 15, 17, 22, 30, 31, 32), corrette dalla critica (`mappa/studio/critica_meccaniche.md:211-256`, `296-318`, `382-400`). Qui le correzioni sono già applicate, e dove una ricerca ha cambiato una proposta è detto il perché.

**Che cosa cambia dalla stesura del 7 ottobre.** La prima stesura poggiava quasi solo sulla lettura del codice. Le seconde hanno fatto **27 prove nel gioco** (§4.1), e tre di queste cambiano il disegno:

- nell'originale una runa dentro una borsa «si restituisce» senza muoversi: il dialogo dà il premio e l'oggetto resta al giocatore. Ne nasce una regola nuova per tutti i dialoghi (§2.2, regola 2) e la scoperta di cinque consegne originali con lo stesso difetto (§3.7);
- l'originale segue il giorno della settimana nelle agende, ScummVM no: gli zingari, in ScummVM, non viaggiano mai (§3.8);
- nell'originale si parla con i feriti di Cove, quindi il filo di Lazeena e Artegal non deve passare da Sasha (§3.4).

Le reazioni sono ora 33 invece di 30, i fili sciolti sei invece di cinque, le botteghe hanno un interprete al posto del vecchio prototipo, e la roadmap ha un passo in più per i difetti dell'originale (§5). Le decisioni sono rinumerate: la corrispondenza con le sigle delle ricerche e con la stesura del 7 ottobre è in fondo al §7.

**Che cosa cambia con la revisione** (§8). Le due critiche hanno trovato 39 rilievi distinti, più due note; li ho verificati tutti, e nessuno è respinto: 36 accolti come proposti, 3 con una modifica. Le correzioni sono già scritte nelle schede, nella roadmap e nelle decisioni. Le più importanti:

- il materiale delle ricerche (l'interprete dei listati, i 23 listati delle reazioni, gli script dei salvataggi di prova) sta solo nella `/tmp`, che si svuota a ogni riavvio: va messo al sicuro prima di tutto (D49);
- i collaudi presupponevano salvataggi che non esistono: la F6.0 si divide in due, e la seconda metà costruisce un banco di salvataggi di prova (D50);
- Manrel non toglie più karma: nel mondo ci sono altri 29 mazzi di fiori identici al suo, e chi dice la verità sarebbe punito (D22, D23);
- le agende col giorno della settimana vanno scritte nuove in ScummVM, perché la versione commentata di Nuvie non fa ciò che fa l'originale, e il sito le deve seguire già prima della F6.4 (D40);
- undici reazioni e una decina di battute delle missioni e dei fili corrette per fedeltà al mondo e ai personaggi; l'obolo a Heftimus senza la mappa regalata, che lo rendeva uno sconto (D28);
- la stima in sessioni: da 36 a 61, non un generico «L» (§5).

Nel progetto non è stato toccato nulla, salvo l'uovo di Shubin, fatto in parallelo per decisione dell'utente (§1, «Già deciso»). La revisione ha scritto solo questo documento.

**Come leggere i riferimenti.** Ogni affermazione cita il file e la riga. Le righe le ho rilette l'8 ottobre: le fonti principali (listati, motore, registri, strumenti) direttamente, i dettagli attraverso le ricerche, che a loro volta citano il codice. Il progetto si muove mentre si lavora: prima di aprire un passo si rileggono i file, senza fidarsi dei numeri di riga di un documento (`mappa/studio/critica_meccaniche.md:499-501`, lacuna L10). Ciò che non si sa senza giocare è scritto **da provare**, e le prove sono raccolte al §4.

| Abbreviazione | Percorso |
|---|---|
| `N:` | `scummvm-it/engines/ultima/nuvie/` (il motore Nuvie della nostra ScummVM) |
| `L:` | `scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/` (gli script Lua) |
| `W:` | `mappa/web/` (il sito) |
| `src/`, `mod/` | i listati dei dialoghi originali e quelli modificati (`src/converse/`, `mod/converse/`) |
| `f6/` | `mappa/studio/_lavoro/f6/` (le cinque ricerche e le due critiche) |
| `scratch` | `/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/` |

Impegno, come nella F5 (`mappa/studio/PROGETTO_F5.md:1083`): **S** = una sessione di lavoro, **M** = da due a quattro, **L** = più di quattro. Nella roadmap (§5) ogni passo ha anche il numero di sessioni, minimo e massimo.

---

## 2. Le regole comuni della F6

### 2.1 Le strade

Come nella F5 il gioco si tocca per tre strade (`mappa/studio/PROGETTO_F5.md:1063-1069`): i **dialoghi** modificati; **ScummVM**, con il C++ della patch e il Lua di `ultima.dat`; il **portale** con il cronista. Quasi tutta la F6 passa per i dialoghi.

| Proposta | Dialoghi | ScummVM | Portale |
|---|---|---|---|
| Matt e rune (15, 22) | sì | — | missioni, indizi, traguardi, cronista |
| Reazioni (17) | sì | — | diario, album, traguardi, Annali |
| Fili sciolti | sì | — | missioni, indizi, un traguardo |
| Gesto della virtù (31) | sì | — | un traguardo |
| Difetti dell'originale | sì | — | registri |
| Botteghe (30) | solo le correzioni dei difetti | agende col giorno | libro, strato, scheda, traguardi |
| Carta di Britannia (32) | — | sì | — |
| Iolo canta | — | sì | la strofa nella Cronaca |
| Limiti aperti della F5 | — | sì | — |

### 2.2 Le regole

Restano le sette regole della F5 (`mappa/studio/PROGETTO_F5.md:1071-1079`). Le ricerche ne aggiungono o ne precisano alcune.

1. **Parole chiave nuove di al più quattro caratteri.** L'originale confronta le prime quattro lettere, ScummVM vuole la chiave intera come inizio della parola scritta (`mappa/studio/PROGETTO_F5.md:1076`). Le chiavi italiane di tre lettere funzionano: «pap» risponde a «papa» e la «run» già tradotta a «runa» (`f6/missioni.md:136`).
2. **Gli oggetti si prendono da chi li porta, e poi si controlla che siano arrivati.** `OBJINPARTY` restituisce il portatore, poi lo si prende da lui (`mappa/studio/PROGETTO_F5.md:1077`; `critica_meccaniche.md:481-486`, L7). In più, ed è la regola nuova: **dopo la consegna un controllo dice se l'oggetto è passato davvero, prima di dare karma o accendere bit.** Nell'originale `GIVE` non prende da una borsa e non crea nulla; in ScummVM prende anche dalle borse e crea l'oggetto anche se chi lo dà non l'ha (`N:core/converse_interpret.cpp:703-720`; `f6/missioni.md:128`, `139-142`). Le forme sono due:
   - `GIVE` dal portatore, poi `HASOBJ` sul personaggio che riceve: provata per le rune (`f6/missioni.md:434-440`). Se fallisce non duplica, e il dialogo chiede di tirare fuori l'oggetto dalla borsa;
   - `DELETE` dal portatore, poi un controllo che l'oggetto sia sparito, e solo allora `NEW` al personaggio. Per le rune, che sono uniche, basta un nuovo `OBJINPARTY` che non le trova più; per oggetti che possono avere più copie, come le uova di Shubin, serve un conteggio prima e dopo. Nell'originale `DELETE` prende **l'oro** da una borsa: Dupre, con 30 monete solo nella borsa, ne ha 27 dopo una birra da Anya, che lo toglie con `DELETE` (prova P-B2, `f6/botteghe.md:369`, `393-397`; `src/converse/A015_Anya.u6s:226`).

   **La prova della F6.0b è fatta** (8/10/2026, ogni prova due volte). Nell'originale `DELETE` dal portatore toglie da una borsa anche un oggetto che non si impila, e anche da una borsa dentro una borsa:
   - l'uovo di Shubin, col listato vero (prova A1);
   - la runa 243, con un listato di prova (A2, A5).

   Dopo, `OBJINPARTY` dà 32769 e `OBJCOUNT` cala: con due uova nella borsa, 2 prima e 1 dopo (A4). Quindi:
   - **per gli oggetti con qualità 0 vale la seconda forma**, `DELETE`, controllo, `NEW`, che fa riuscire la consegna. Sono le rune, l'uovo, la lente, il mantello, lo scudo e il pesce. La battuta «tiratelo fuori» non serve più. *Nella F6.1 le due restituzioni delle rune sono scritte così e collaudate, anche con la runa in una borsa (§3.2, §4.5). Nella F6.5 anche le consegne di Sandy, Ephemerides, Homer e Morchella (§3.7, punto 1). Il controllo è un conto con `OBJCOUNT` prima e dopo, perché uova, mantelli e scudi hanno più copie nel mondo. Le prove della F6.5 hanno mostrato che nell'originale `DELETE` prende anche un oggetto indossato o impugnato (il mantello di Homer, lo scudo di Morchella), e che un oggetto dato da un dialogo va in testa all'inventario di chi lo riceve (§4.9)*;
   - **con una qualità diversa da 0 la forma riusciva solo nell'originale** (prova A bis). L'originale confronta la qualità in `DELETE` e in `OBJINPARTY`, e anche in `GIVE`: provato nella F6.1 col listato vero di Pridgarm e due chiavi 64 fra gli oggetti di Dupre, nei due ordini (prove g1 e g2). ScummVM no: `DELETE` toglie il primo oggetto di quel numero, `OBJINPARTY` trova qualunque copia (`N:core/converse_interpret.cpp:690-702`, `1073-1087`), e il `GIVE` vero di Pridgarm riprende la prima chiave 64 (prove sg1 e sg2 in `f6/prove/f61/rif-interprete/`; la sg1 anche in `rif-manuale/LEGGIMI.txt`, punto 2). Fra i dialoghi da correggere riguarda solo la chiave 64/11 di Pridgarm: serve la correzione del motore della D52, decisa con la (a) per la F6.5. *Fatta nella F6.5 (9/10/2026): `DELETE`, `GIVE` e `OBJINPARTY` di ScummVM confrontano la qualità quando non è 0, salvo gli oggetti che si impilano (`N:core/converse_interpret.cpp:1639-1656`, `ConverseInterpret::match_quality`, usata a `:699`, `:712` e `:1076-1082`; `N:actors/actor.cpp:839-846`). Pridgarm ha la forma `DELETE`, controllo con `OBJINPARTY(64,11)`, `NEW`, e riesce, anche con la 64/13 di Papà nella compagnia (§3.7, §4.9)*;
   - la prima forma, `GIVE` più `HASOBJ`, resta solo dove è già scritta così. Shubin e Papà prendono già con `DELETE`, quindi sono giusti così come sono.

   Nota per chi scrive listati di prova: con `#n` l'originale stampa la sentinella 32769 col segno, cioè «-32767».
3. **L'oro dei dialoghi nuovi lo paga l'Avatar**, come l'originale fa per locande, indovini e mendicanti. Le botteghe vere invece fanno scegliere chi compra e prendono l'oro di quel membro, e nelle lavorazioni paga chi porta l'oggetto: il sito lo deve dire (`f6/botteghe.md:101-106`).
4. **Il karma nuovo arriva una volta sola.** Ogni `ADDKARMA` nuovo sta dietro un bit che non si spegne più, come per l'uovo di Shubin (`traduzione/bug_originali.md:199`). Le bugie possono invece costare ogni volta, come il «no» ad Anya nell'originale (`src/converse/A015_Anya.u6s:155-162`). Le reazioni non toccano il karma. In tutta la F6 si guadagnano al più **43 punti**: 10 da Matt, 10 dalle rune, 21 dai fili, 2 dall'obolo (`f6/fili.md:343`); 48 se si aggiunge la Runa del Sacrificio (D11). Si parte da 75 nella partita nuova di Nuvie e da 81 nel salvataggio del pacchetto (`critica_meccaniche.md:384-387`). In Nuvie il karma si ferma a 99 (`N:core/player.cpp:240-248`), come nell'originale: nel collaudo della F6.4 il +5 di Sylaina da 97 ha dato 99. *Nello stesso collaudo, in una partita cominciata da 60 perché non toccasse il tetto, i sei fili e l'obolo hanno dato +23, una volta ciascuno: 60 → 83.*
5. **Un dialogo legge il karma, non sa perché è sceso.** Il furto costa karma: −1, e −5 in più se le guardie vedono (`f6/reazioni.md:48-51`). Il compagno caduto costa −5 in ScummVM (`mappa/LEGGIMI.md:88-91`; `L:actor.lua:1159`) e niente nell'originale: è la P4 della F5, ora chiusa (`mappa/studio/PROGETTO_F5.md:430`). Si scende anche con bugie e scortesie. Quindi **nessuna battuta nomina una causa** (`f6/reazioni.md:612-614`). Più in generale, **un dialogo non accusa né punisce per ciò che non può verificare**: un oggetto qualunque nella compagnia non prova una bugia. È l'errore corretto in Manrel (§3.4): i suoi fiori sono uguali ad altri 29 mazzi del mondo.
6. **Niente `IF` annidati.** L'unico dei 200 listati era un difetto (`traduzione/bug_originali.md:161`). Da un `IF` si esce con un `JUMP`, come fa Origin (`f6/reazioni.md:257-261`).

<!-- -->

8. **I bit di dialogo nuovi sono verificati liberi** su tutti i 200 listati di `src/` e i 22 di `mod/`, su `catalogo.json`, `traguardi_nuovi.json`, `traguardi_generali.json`, `indizi.json` e `album.json`, sul Lua e sul C++ (`f6/missioni.md:103-108`; `f6/reazioni.md:673-683`; `f6/fili.md:46`). Il bit 0 resta «conosciuto», come lo legge il sito. Le reazioni non usano mai il bit 7, tipico delle missioni (`f6/reazioni.md:707`). La tabella unica è al §2.3. *Nella F6.2 la verifica è rifatta prima di scrivere, su 200 listati di `src/` e 27 di `mod/`, i dati del sito, il Lua e il C++: tutti liberi (`f6/prove/f62/dialoghi/bit_f62.py`, esito in `bit_prima.txt`; dopo, in `bit_dopo.txt`, i bit nuovi li usano solo i listati del lotto e i traguardi nuovi del catalogo). Nella F6.3 la stessa verifica, con `f6/prove/f63/dialoghi/bit_f63.py`, prima di scrivere: i 13 bit dei lotti R2 e R3 tutti liberi (`bit_prima.txt`, «ESITO: tutti liberi»); dopo li usano solo i dieci listati dei lotti e i tre traguardi delle reazioni (`bit_dopo.txt`). Nella F6.4 la stessa verifica, in due metà, con `f6/prove/f64/dialoghi-a/bit_f64a.py` e `f6/prove/f64/dialoghi-b/bit_f64b.py`: prima di scrivere tutti liberi (`bit_prima.txt`, «ESITO: tutti liberi»); dopo li usano solo i listati della F6.4 e, dal sito, le missioni, i traguardi e l'album della F6.4 (`dialoghi-a/bit_dopo.txt`; quello di `dialoghi-b/` è stato scritto prima dei dati del sito, e dice i soli listati).*
9. **Un dialogo sa che cosa fa il personaggio con cui si parla, non dove sono gli altri.** La variabile 32 è il suo lavoro del momento; `NPCNEARBY` guarda entro 5 caselle (`f6/missioni.md:90-99`). Chi dorme non risponde, ma i feriti di Cove, sdraiati e non addormentati, parlano (`f6/fili.md:62-69`). Per questo la scena di Matt sta nel dialogo di Ariana, alla taverna, all'ora in cui lei lavora lì.
10. **I testi** si scrivono in inglese nel listato e si traducono al «voi» in `traduzione/dialoghi.po`, controllati con `tools/qa.py`. Niente aggettivi o participi che fissino il genere dell'Avatar (`traduzione/glossario.md:11-12`). Il font del gioco non ha la «È» maiuscola né i puntini «…» in un carattere solo: si scrive «E'» o si riformula, e «...» con tre punti (`traduzione/glossario.md:17-19`; `tools/qa.py:14`, `56-58`). I nomi del glossario non si accorciano: «Runa dell'Onore», mai «Runa d'Onore» (`traduzione/glossario.md:73`). La canzone si scrive 'Pietre', fra apici (`f6/missioni.md:333-334`). Le righe del diario del sito parlano al «tu», come il cronista (`f6/reazioni.md:816-817`).
11. **Ogni comodità di ScummVM è un'opzione**, accesa di serie e spenta nella modalità purista (`mappa/studio/PROGETTO_F5.md:1314`). La finestra delle comodità tiene al più 11 righe (`mappa/studio/COMODITA.md:143-144`); oggi ne ha 8 (`N:misc/comforts.h:59-66`), e con la carta e il canto si arriva a 10 (`f6/motore.md:243-245`). **Una comodità nuova non deve far uscire dalla purista chi ci stava.** Oggi la purista non si salva: si deduce dal fatto che tutte le comodità sono al valore purista, e una chiave che manca nel file `preferenze` vale «accesa» (`N:misc/comforts.cpp:108-120`, `156-162`, `246-270`). Chi gioca in purista si ritroverebbe accese la carta e il canto. Va corretto con la prima comodità nuova (D51).
12. **Fedeltà all'originale.** Il gioco originale resta il riferimento per le regole, come per i portali lunari (D21 della F5).
13. **Le prove si fanno in copie.** Nei salvataggi di prova i flag stanno in OBJLIST a 0x17f1 più il numero del personaggio, il karma a 0x1bf9, l'ora a 0x1bf3, la posizione a 0x100 più tre volte il numero, il lavoro a 0x11f1 più il numero; la lingua gargoyle a 0x1c4f nel salvataggio dell'originale e a 0x1c5f in quelli di ScummVM (`f6/missioni.md:228-233`; `f6/reazioni.md:771-774`). L'inventario di un attore sta nel blocco `OBJBLK` della sua casella (`traduzione/bug_originali.md:212-214`); la compagnia in OBJLIST a 0xfe0 (l'elenco) e 0xff0 (quanti sono), con il bit 0x80 dello stato a 0x800. I salvataggi di prova vengono dal banco della F6.0b (D50; §4.4), non dal menu di Iolo: in ScummVM il menu segna la partita «con aiuti» (`N:core/converse_interpret.cpp:597-600`; `mappa/cronista.py:2033-2060`), e i traguardi del collaudo uscirebbero con quel segno.
14. **I listati condivisi si toccano in fila.** Anya, Ariana, Tiberius, Kenneth, Marney, Cullen, Nystul e Penumbra compaiono in più proposte: ogni passo parte dai `mod/` usciti dal passo prima (§5).
15. **Testo di Origin solo nel sito privato.** `botteghe.json` contiene voci di menu e nomi tradotti dai file di Origin, come `catalogo.json` (`f6/botteghe.md:460-461`): non va mai in un repository pubblico, come i `.po` (`mappa/LEGGIMI.md:8-9`).
16. **L'album dei personaggi conta i bit che si accendono.** `genera_album.py` li raccoglie da sé dai listati (`bit_accesi()`, `mappa/strumenti/genera_album.py:231-257`) e va rifatto dopo ogni build. I bit «già detto» delle reazioni vanno esclusi, come i contatori di Penumbra (`BIT_CONTATORE`, `genera_album.py:68-71`); quelli delle missioni e dei fili invece entrano, perché non si spengono mai (`f6/reazioni.md:831-836`; `f6/fili.md:330`). *Fatto nella F6.2:* `bit_delle_reazioni()` (`:77-85`) legge i bit da `W:dati/reazioni.json` e `bit_accesi()` li toglie (`:256-257`); l'album resta di 300 coppie, identico a quello di prima. *Nella F6.4* entrano i dieci bit dei fili e dell'obolo (19/1, 123/0, 123/1, 172/1, 40/1, 147/1, 157/1, 41/4, 134/1, 47/1): 310 coppie. In più `presentazione()` salta il ramo di un `IF` che prova solo un bit del personaggio stesso, così la scheda lo presenta come nella partita nuova: senza, l'artigiano gargoyle si presentava già «tornato al lavoro» (§4.8, difetto 2; `SE_STESSO_IF`, `genera_album.py:69`, usato a `:131`). Con le righe aggiunte le citazioni di sopra si sono spostate: oggi `BIT_CONTATORE` è a `:74`, `bit_delle_reazioni()` a `:80-88`, `bit_accesi()` a `:250-278`, con la sottrazione dei bit delle reazioni a `:277-278`.
17. **Un compagno parla come se fosse stato presente.** Un compagno può essere nella compagnia quando l'impresa accade, e il dialogo non lo sa. La sua battuta deve reggere nei due casi: niente «mi hanno detto» e niente domande su ciò che ha visto (R15 di Gwenno, R26 di Shamino, §3.3).
18. **Un mondo inventato no.** Le battute nuove usano luoghi, fatti e persone di Origin; dove serve un dettaglio, lo si prende dai listati (il trovatore col tamburo invece di una fiera mai nominata, §3.1).

### 2.3 I bit di dialogo che la F6 prenota

Una tabella sola per le cinque ricerche. Il bit 0 è «conosciuto» per tutti. La critica di fattibilità ha riletto con uno script ogni `FLAG`, `SETF` e `CLEARF` dei 200 listati di `src/` e dei 22 di `mod/`, i dati del sito, il Lua e il C++: i bit nuovi sono liberi, salvo le due eccezioni volute, il bit 0 di Matt (D7) e il bit 1 di Shubin, già fatto (`f6/critica_fattibilita.md:67-75`).

La colonna «di chi è lo stato» serve alla F7 (§6): **mondo** quando il bit dice com'è il mondo (Matt ha sentito la musica, il Fabbricante lavora), **giocatore** quando dice che cosa ha fatto o sentito chi gioca (una reazione già detta, il karma già dato). Lo stesso campo va in `reazioni.json` e nelle missioni nuove del catalogo.

| Personaggio (numero) | Bit usati oggi | Bit nuovi | Per che cosa | Di chi è lo stato (per la F7) | Fonte |
|---|---|---|---|---|---|
| Dupre (2), Shamino (3), Iolo (4) | 0 | 1, 2 | reazioni R24-R29 | giocatore | `f6/reazioni.md:702` |
| Lord British (5) | 0, 5, 7 | 1, 2, 3 | reazioni R01-R03; restano liberi il 4 e il 6 | giocatore | `f6/reazioni.md:687` |
| Nystul (6) | 0, 7 | 1 | reazione R07 | giocatore | `f6/reazioni.md:689` |
| Geoffrey (7) | 0, 7 | 1, 2, 3 | reazioni R04-R06 | giocatore | `f6/reazioni.md:688` |
| Chuckles (10) | 0 | 1, 2 | reazioni R30, R33 | giocatore | `f6/reazioni.md:703` |
| Ariana (13) | 0, 4, 5, 6, 7 | 1, 2 | suonerà per il padre; runa riportata | giocatore | `f6/missioni.md:113` |
| Matt (14) | 0 (solo con Dupre) | 1, e lo 0 | la scena (D7) | mondo (1: Matt ha sentito); giocatore (0) | `f6/missioni.md:114` |
| Anya (15) | 0 | 1-5, 6 | Matt (promessa, Tiberius, Kenneth, grazie, torta); reazioni R09/R10; resta libero il 7 | giocatore | `f6/missioni.md:112` |
| Lazeena (19) | 0 | 1 | il filo di Artegal | mondo (sa che Artegal vive) e giocatore (karma) | `f6/fili.md:319` |
| Cullen (25) | 0 | 1; 2 se si sceglie la carità | reazione R11; la carità del fornaio (D28 b) | giocatore | `f6/reazioni.md:692`; `f6/motore.md:439-442` |
| Mariah (33) | 0, 5, 7 | 1 | reazione R08 | giocatore | `f6/reazioni.md:690` |
| Aganar (39) | 0 | 1 | reazione R31 | giocatore; ciò che dice tocca il mondo (Aganar sa che Beyvin è morto) | `f6/reazioni.md:693` |
| Manrel (40) | 0, 7 | 1 | i fiori per Beyvin | giocatore | `f6/fili.md:322` |
| Penumbra (41) | 0, 1-3 | 4 | il saluto per Karina | giocatore | `f6/fili.md:325` |
| Nomaan (44) | 0 | 1 | reazione R12 | giocatore | `f6/reazioni.md:694` |
| Heftimus (47) | 0 | 1 | l'obolo | giocatore | `f6/motore.md:417-422` |
| Lenora (59), Boskin (60) | 0, 1 | 2 | reazioni R13, R14 | giocatore | `f6/reazioni.md:695-696` |
| Selganor (64) | 0, 5, 6, 7 | 1 di riserva; 2 se D11 b | l'aeronauta (riserva); la Runa del Sacrificio | mondo (1); giocatore (2) | `f6/fili.md:327`; `f6/missioni.md:747-749` |
| Gwenno (66) | 0 | 1 | reazione R15 | giocatore | `f6/reazioni.md:697` |
| Whitsaber (76) | 0, 2, 3 | 4 | runa riportata | giocatore | `f6/missioni.md:115` |
| Trenton (82), Gideon (83), Stivius (84), Marta (85), Yorl (86) | 0 | 1 | reazioni di Skara Brae | giocatore | `f6/reazioni.md:701` |
| Marney (89) | 0 | 1, 2 | reazioni R17, R18 | giocatore | `f6/reazioni.md:698` |
| Conor (94) | 0 | 1 | reazione R16 | giocatore | `f6/reazioni.md:699` |
| Mortude (101) | 0, mai acceso | 0, ora acceso | il nome (D34 a, F6.5) | giocatore | `mod/converse/B002_Mortude.u6s:22` |
| Artegal (123) | nessuno | 0, 1 | nome e lucidità | giocatore (0); mondo (1) | `f6/fili.md:320` |
| Gertan (124) | 0 | 1 | reazione R32 | giocatore | `f6/reazioni.md:700` |
| Karina (134) | 0, 7 | 1 | il saluto della sorella | giocatore | `f6/fili.md:326` |
| Sylaina (147) | 0 | 1 | la verità sul tesoro | giocatore | `f6/fili.md:323` |
| Shubin (153) | 0, 7 | 1 | **fatto**: l'uovo una volta sola | giocatore | `mod/converse/B054_Shubin.u6s:7-13` |
| de Hugh (157) | 0 | 1 | rinuncia alla caccia | mondo | `f6/fili.md:324` |
| Fabbricante (172) | 0 | 1 | torna al lavoro | mondo | `f6/fili.md:321` |

Tiberius e Kenneth non prendono bit propri: scrivono i bit 2 e 3 di Anya (`f6/missioni.md:116-117`). Leggono soltanto, senza bit nuovi: Sasha, Koranada, Isabella e i tre gargoyle del contorno (`f6/fili.md:330`). Le minori del §3.4, se scelte, prendono il bit 1 di Captain Fox (111), Nan (12) e Gherick (152) (`f6/fili.md:328`).

**Il conflitto della prima stesura è risolto.** Il bit 1 di Cullen va alla reazione R11 (Sherry), e la carità del fornaio, se la si sceglie, prende il 2 (`f6/reazioni.md:692`; `f6/motore.md:439-442`).

**Dopo la F6.1** (8/10/2026) i bit di Matt e delle rune sono quelli della tabella, riletti sui `SETF` dei listati: Anya 1 (`mod/converse/A015_Anya.u6s:201`), 2 (`A026_Tiberius.u6s:442`), 3 (`A011_Kenneth.u6s:114`), 4 (`A015_Anya.u6s:494`) e 5 (`:507`); Ariana 1 (`A013_Ariana.u6s:193`) e 2 (`:256`); Matt 1 e 0 (`A013_Ariana.u6s:216-217`); Whitsaber 4 (`A076_Whitsaber.u6s:196`). Le righe di Anya sono quelle di oggi: la F6.2 le ha spostate di 15 (alla F6.1 erano 186, 479 e 492). Selganor non è toccato (D11 a). Restano liberi il 7 di Anya, il 3 di Ariana, i bit 2-7 di Matt e i bit 1 e 5-7 di Whitsaber. Nel catalogo ogni passo nuovo ha il campo `stato_di`: `mondo` per il solo passo `silenzio_matt/musica`, `giocatore` per gli altri sette. Sito e cronista lo ignorano: serve alla F7.

**Dopo la F6.2** (9/10/2026) i bit «già detto» del lotto R1 sono quelli della tabella, riletti sui `SETF` di `mod/converse`: Lord British 1, 2 e 3 (`A005_Lord_British.u6s:118`, `124`, `129`; il 3 si rispegne a `:110-111`); Nystul 1 (`A006_Nystul.u6s:71`); Geoffrey 1, 2 e 3 (`A007_Geoffrey.u6s:51`, `56`, `61`; il 3 si rispegne a `:46-47`); Mariah 1 (`A033_Mariah.u6s:13`); Anya 6, uno solo per R09 e R10 (`A015_Anya.u6s:45` per R10, `:50` per R09); Cullen 1 (`A025_Cullen.u6s:39`); Aganar 1 (`A039_Aganar.u6s:25`); Nomaan 1 (`A044_Nomaan.u6s:31`); Lenora 2 (`A059_Lenora.u6s:27`); Boskin 2 (`A060_Boskin.u6s:45`); Gwenno 1 (`A066_Gwenno.u6s:17`); Marney 1 (`A089_Marney.u6s:26`); Conor 1 (`A094_Conor.u6s:23`); Gertan 1 (`B025_Gertan.u6s:24`). Nessun bit 7. Restano liberi il 4 e il 6 di Lord British, i bit 4-6 di Geoffrey, il 7 di Anya, il 2 di Cullen (per la carità del fornaio, che la D28 a non ha scelto) e il 2 di Marney, prenotato per R18 (F6.3). In `W:dati/reazioni.json` ogni reazione ha `stato_di: "giocatore"`; R31 ha in più `stato_nota`: ciò che dice tocca il mondo, perché da allora Aganar sa che Beyvin è morto. *Nota del 9/10/2026, prima della F6.3:* un ritocco del commento in testa a `A005_Lord_British.u6s` ha spostato di una riga quelle di Lord British, che oggi sono `:119`, `:125` e `:130`, con il 3 che si rispegne a `:111-112`.

**Dopo la F6.3** (9/10/2026) i bit «già detto» dei lotti R2 e R3 sono quelli della tabella, riletti sui `SETF` di `mod/converse`: Dupre 1 (`A002_Dupre.u6s:22`, R24) e 2 (`:28`, R27; si rispegne a `:16-17`); Shamino 1 (`A003_Shamino.u6s:24`, R26) e 2 (`:30`, R29; `:18-19`); Iolo 1 (`A004_Iolo.u6s:22`, R25) e 2 (`:28`, R28; `:16-17`); Chuckles 2 (`A010_Chuckles.u6s:21`, R33) e 1 (`:27`, R30; si rispegne a `:15-16`); Trenton 1 (`A082_Trenton.u6s:27`); Gideon 1 (`A083_Gideon.u6s:36`); Stivius 1 (`A084_Stivius.u6s:36`); Marta 1 (`A085_Marta.u6s:29`); Yorl 1 (`A086_Yorl.u6s:34`); Marney 2 (`A089_Marney.u6s:41`, R18; il bit 1 di R17 è ora a `:36`). Nessun bit 7. Le condizioni leggono bit di altri: il 5 di Quenton (91, pace trovata) per R18-R20, il 5 di Michael (90, affrontato) per R21-R23, il bit 0 dello slot fisso 201 (il fuoco fatuo) per R26, il bit 0 di Smith (132) per R33 (`f6/prove/f63/dialoghi/bit_dopo.txt`). Restano liberi i bit 3-7 di Dupre, Shamino, Iolo, Chuckles e Marney e i bit 2-7 di Trenton, Gideon, Stivius, Marta e Yorl. Nella tabella, la riga «Chuckles (10)» dice R30 e R33 nell'ordine dei numeri: R30 ha il bit 1, R33 il 2.

**Dopo la F6.4** (9/10/2026) i bit dei fili e dell'obolo sono quelli della tabella, riletti sui `SETF` di `mod/converse`: Lazeena 1 (`A019_Lazeena.u6s:121`, con +5 a `:120`); Artegal 0 e 1 (`B024_Artegal.u6s:45-46`); Fabbricante 1 (`B073_Goodscrafter.u6s:167`, +5 a `:166`); Manrel 1 (`A040_Manrel.u6s:153`, +2 a `:154`); Sylaina 1 (`B048_Sylaina.u6s:139`, +5 a `:140`); de Hugh 1 (`B058_de_Hugh.u6s:125`, +2 a `:126`); Penumbra 4 (`A041_Penumbra.u6s:82`); Karina 1 (`B035_Karina.u6s:114`, +2 a `:113`; la bugia −2 a `:122`); Heftimus 1 (`A047_Heftimus.u6s:45`, +2 a `:44`). Nessun bit 7. Le condizioni leggono anche bit di altri: i bit 0 delle tre statue (189-191) per il Fabbricante (`B073_Goodscrafter.u6s:64`, `:97`); il bit 4 di Homer (116), oppure la tavola 389 nella compagnia, per Sylaina (`B048_Sylaina.u6s:102`, `:112`); il solo bit 0 di Sin'Vraal (141) per de Hugh (`B058_de_Hugh.u6s:62`); i bit 4 e 0 di Penumbra per Karina (`B035_Karina.u6s:109`, `:117`); il bit 1 di Artegal per Lazeena (`A019_Lazeena.u6s:62`). Leggono soltanto, senza bit propri: Koranada il bit 1 di de Hugh (`B060_Koranada.u6s:61`); il Guaritore, l'Armaiolo e il Cuoco il bit 1 del Fabbricante (`B074_Healer.u6s:82`, `:94`; `B075_Weaponsmith.u6s:79`, `:90`, `:180`; `B076_Foodmaker.u6s:66`); Sasha nessuno. Le reazioni di Lenora e Boskin si sono spostate con le varianti: R13 accende il bit 2 a `A059_Lenora.u6s:29` (era `:27`), R14 a `A060_Boskin.u6s:48` (era `:45`). Restano liberi i bit 2-7 di Lazeena, Artegal, Fabbricante, Sylaina, de Hugh e Heftimus, i bit 2-6 di Manrel e di Karina e i bit 5-7 di Penumbra. Nel catalogo ogni passo delle sei missioni ha `stato_di`: `mondo` per `colomba_di_cove/artegal`, `colomba_di_cove/sollievo` (con `stato_nota`: anche il karma del giocatore), `troppo_tardi/al_lavoro` e `demone_del_deserto/rinuncia`, `giocatore` per gli altri tredici.

**Dopo la F6.5** (9/10/2026) l'unico bit nuovo è il bit 0 di Mortude, il «conosciuto», acceso alla chiave del nome (`mod/converse/B002_Mortude.u6s:22`, D34 a; riga nuova della tabella). Prima di scrivere e dopo, fuori da quel listato non lo legge né lo scrive nessuno: listati, dati del sito, Lua e C++ (`f6/prove/f65/dialoghi-a/bit_f65a.py`, esiti in `bit_prima.txt` e `bit_dopo.txt`). Le consegne corrette scrivono i bit dell'originale, negli stessi versi e solo dopo il controllo: Sandy il 2 (`mod/converse/A075_Sandy.u6s:46`), Ephemerides il 7 (`A035_Ephemerides.u6s:164`), Pridgarm spegne il 2 (`A061_Pridgarm.u6s:42`), Homer il 4 (`B017_Homer.u6s:207`), Morchella il 7 (`B057_Morchella.u6s:114`). I guaritori e Charlotte non toccano bit. L'album conta il bit di Mortude: da 310 a 311 coppie. Il traguardo del catalogo «Di casa a Paws» non lo conta, perché quando è stato scritto quel nome non si accendeva mai (§5.0, «Che cosa resta dopo la F6.5»).

### 2.4 Quanto si allungano i dialoghi

Byte di listato decompresso nella build italiana (`f6/missioni.md:198-209`; `f6/reazioni.md:719-750`; `f6/fili.md:93`, `120`, `214`).

| Dialogo | Oggi | Con la F6 | Che cosa lo allunga |
|---|---|---|---|
| Lord British (A005) | 7837 | **8442 dopo la F6.2** (stimati circa 8420) | reazioni R01-R03 (la R01 in due `IF`, §3.3) |
| Gideon (A083) | 8235 | **8648 dopo la F6.3** (stimati 8396) | reazione R20 e la sua variante |
| Yorl (A086) | 7082 | **7848 dopo la F6.3** (stimati 7310) | reazione R21 e tre varianti |
| Anya (A015) | 5145 | **6384 dopo la F6.1**; **6781 dopo la F6.2** | Matt; poi R09/R10 |
| Iolo (A004) | 5764 | **6096 dopo la F6.3** | R25, R28 |
| Mariah (A033) | 5453 | **5621 dopo la F6.2** | R08 |
| Ariana (A013) | 2698 | **5391 dopo la F6.1** | Matt e la runa |
| Marney (A089) | 4733 | **5064 dopo la F6.2**, con R17 e la risposta a «runa»; **5729 dopo la F6.3**, con R18 e due varianti | R17 (F6.2), R18 (F6.3) |
| Stivius (A084), Trenton (A082) | 3880, 3764 | **4771** e **4508 dopo la F6.3** | R23, R22 e le loro varianti |
| Penumbra (`mod/` A041) | 4899 | **5041 dopo la F6.4** (stimati circa 5100) | il saluto per Karina |
| Armaiolo gargoyle (B075) | 4985 | **5152 dopo la F6.4** (stimati circa 5100) | il contorno del Fabbricante, con due varianti |
| Tiberius (A026) | 3371 | **4289 dopo la F6.1**; **4303 dopo la F6.5** | Matt; la D32 |
| Whitsaber (A076) | 2487 | **3289 dopo la F6.1** | la runa |

Il più lungo resta Lord British; dalla F6.3 lo supera Gideon, 8648 byte (sotto). Le cifre di oggi sono confermate sulla build dalla critica di fattibilità (Gideon 8235, Lord British 7837, Yorl 7082; `f6/critica_fattibilita.md:76-79`), che ha misurato anche i listati della F6.5 assenti dalla tabella: Homer 5653, Dezana 5307, Ephemerides 5053. Quella dell'Armaiolo l'ho misurata sulla build attuale (`build/ul6/CONVERSE.B`, voce 75). Per Anya le due ricerche danno cifre diverse di una ventina di byte (`f6/missioni.md:200`; `f6/reazioni.md:726`, `746`): la tabella si rifà con la misura dopo la F6.1. `u6conv` non ha limiti di struttura: salti a 32 bit e tabelle che si allargano da sole (`tools/u6conv.py:285-313`).

*Rifatta dopo la F6.1* (8/10/2026, notte, sulla build vera): Anya 6384, Ariana 5391, Tiberius 4289, Whitsaber 3289, Kenneth 2537, Matt 644. I primi tre restano Gideon, Lord British e Dr Cat, con le stesse cifre.

*Rifatta dopo la F6.2* (9/10/2026, mattina, sulla build vera e, per il prima, su una build `--out` in scratch dai listati e dal `.po` di prima; le due misure sono in `f6/prove/f62/chiusura/`). I quattordici dialoghi toccati, prima → dopo: Lord British 7837 → **8442**, Anya 6384 → 6781, Mariah 5453 → 5621, Marney 4733 → 5064, Nomaan 4498 → 4942, Lenora 3065 → 3414, Cullen 2936 → 3165, Gwenno 2967 → 3113, Boskin 2772 → 2984, Aganar 1838 → 2458, Conor 1905 → 2113, Geoffrey 935 → 1560, Nystul 1375 → 1559, Gertan 1357 → 1523; in tutto 4684 byte in più (da 548048 a 552732 per i 200 dialoghi). **Dalla F6.2 il più lungo è Lord British**, poi Gideon (8235), Dr Cat (7445), Yorl (7082) e Anya (6781). Nei passi dopo nessuno tocca più Lord British (roadmap, colonna «Tocca»); Gideon, con R20, è stimato a 8396.

*Rifatta dopo la F6.3* (9/10/2026, tarda mattina, sulla build vera; il prima è la build vera della F6.2, `f6/prove/f62/chiusura/misura_dopo_f62.txt`; misure dei lavori in `f6/prove/f63/dialoghi/LEGGIMI.txt` e `fix-dialoghi/misura_dopo.txt`). I dieci dialoghi toccati, prima → dopo: Gideon 8235 → **8648**, Yorl 7082 → 7848, Iolo 5764 → 6096, Marney 5064 → 5729, Stivius 3880 → 4771, Trenton 3764 → 4508, Chuckles 2867 → 3151, Shamino 1911 → 2252, Dupre 1440 → 1773, Marta 1293 → 1691; in tutto 5167 byte in più (da 552732 a 557899 per i 200 dialoghi). Le stime erano basse per Gideon e Yorl, perché non contavano le varianti dopo la reazione (§3.3). **Dalla F6.3 il più lungo è Gideon**; poi Lord British (8442), Yorl (7848), Dr Cat (7445) e Anya (6781). Nei passi dopo nessuno tocca più Gideon (roadmap, colonna «Tocca»).

*Rifatta dopo la F6.4* (9/10/2026, pomeriggio, sulla build vera delle 14:17, in `f6/prove/f64/chiusura/misura_dopo_f64.txt`; il prima è la build vera della F6.3, `f6/prove/f63/fix-dialoghi/misura_dopo.txt`). I sedici dialoghi toccati, prima → dopo: Armaiolo 4985 → **5152**, Penumbra 4899 → 5041, Sasha 3547 → 3686, Lenora 3414 → 3517, Boskin 2984 → 3244, Koranada 2943 → 3124, Sylaina 2226 → 3096, Guaritore 2899 → 2985, Cuoco 2744 → 2854, Lazeena 2052 → 2394, Manrel 1944 → 2392, Fabbricante 1329 → 2354, de Hugh 1808 → 2352, Heftimus 2165 → 2342, Karina 2024 → 2335, Artegal 245 → 524; in tutto 5184 byte in più (da 557899 a 563083 per i 200 dialoghi). Dei toccati il più lungo è l'Armaiolo, come stimava la ricerca (`f6/fili.md:345`). **Il più lungo resta Gideon**, 8648 byte, poi Lord British (8442), Yorl (7848), Dr Cat (7445) e Anya (6781).

*Rifatta dopo la F6.5* (9/10/2026, sera, sulla build vera delle 20:05, in `f6/prove/f65/chiusura/misura_dopo_f65.txt`; il prima è la build vera della F6.4, `f6/prove/f64/chiusura/misura_dopo_f64.txt`). I tredici dialoghi toccati, prima → dopo: Homer 5653 → **5737**, Dezana 5307 → 5321, Ephemerides 5053 → 5179, Tiberius 4289 → 4303, Stephanie 3905 → 3919, Tobatha 3822 → 3836, Dargoth 3456 → 3470, Tara 3367 → 3381, Charlotte 2992 → 3005, Pridgarm 2612 → 2641, Sandy 2243 → 2337, Morchella 1721 → 1872, Mortude 1604 → 1610. In tutto 587 byte in più (da 563083 a 563670 per i 200 dialoghi): 503 delle consegne, di Charlotte e di Mortude, 84 dei sei guaritori (14 ciascuno). Anya e Nomaan, che cambiano solo la traduzione di una domanda, restano della stessa misura. Le cifre della critica di fattibilità per Homer, Dezana ed Ephemerides (sopra) erano giuste. Dei toccati il più lungo è Homer; **il più lungo resta Gideon**, 8648 byte, poi Lord British (8442), Yorl (7848), Dr Cat (7445) e Anya (6781).

---

## 3. Le schede

### 3.1 Il silenzio di Matt (proposta 15)

**Perché.** Anya desidera soltanto che il marito, sordomuto da un incidente d'infanzia, senta suonare la figlia. Spera che l'Avatar conosca una magia, e nell'originale il filo finisce lì: è registrato come missione incompiuta (`traduzione/bug_originali.md:146`). La critica ha confermato la missione e ha rimesso la scena al suo posto: nel dialogo di Ariana, alla taverna, al **clavicembalo**, perché un dialogo sa che cosa fa il personaggio con cui si parla ma non dove sono gli altri (`critica_meccaniche.md:211-238`).

**Chi e dove** (agende di `W:dati/personaggi.json`; `f6/missioni.md:80-89`):

| Personaggio | Quando e dove |
|---|---|
| Anya (15) | al banco della Taverna del Cinghiale Blu dalle 8 all'una; fuori dal lavoro non parla (`src/converse/A015_Anya.u6s:9-15`) |
| Matt (14) | alla taverna dalle 8 all'una |
| Ariana (13) | al Conservatorio dalle 8 alle 19; **alla taverna dalle 19 alle 21**, al lavoro; poi dorme |
| Tiberius (26) | in bottega dalle 9 alle 18, a cena alla taverna dalle 18 alle 21 |
| Kenneth (11) | al Conservatorio dalle 7 alle 19, al castello dalle 19 alle 21 |

Il clavicembalo della taverna è a 383,402 (`f6/missioni.md:88-89`); Ariana dice di suonarlo (`src/converse/A013_Ariana.u6s:27`).

**Il flusso** (`f6/missioni.md:267-274`):

| Passo | Chi | Che cosa succede | Bit | Karma |
|---|---|---|---|---|
| 1 promessa | Anya, al banco | «marito» o «Matt», poi «desiderio»; al sì Anya ringrazia e manda da Tiberius, che cura Matt da quando era ragazzo | 1 di Anya | — (il no resta −5, ripetibile, come nell'originale) |
| 2 tiberius | Tiberius, sveglio | «Matt», «sordo», «udito»: nessun incantesimo del Compendio rende ciò che si è perso da bambini; però una sera alla taverna, mentre un trovatore suonava il tamburo, ha visto Matt battere il piede a tempo. Manda dai bardi, da Kenneth | 2 di Anya | — |
| 3 kenneth | Kenneth, sveglio | il segreto del bardo: ogni nota è un fremito, e con le mani sulla cassa del clavicembalo la si sente. Ma deve suonare Ariana | 3 di Anya | — |
| 4 coraggio | Ariana, sveglia | ne parla da sé appena saluta (o a «papà», «padre», «Matt»): ha paura di sbagliare. Sì: «Lo farò». No: nessuna penalità, lo richiede la volta dopo | 1 di Ariana | — |
| 5 musica | Ariana alla taverna, al lavoro, dalle 19 alle 21 | la scena: porta il padre al clavicembalo, gli posa le mani sulla cassa, suona 'Pietre'; Matt sente, si inginocchia e l'abbraccia; Anya piange dietro il banco | 1 e 0 di Matt | +5 |
| 6 grazie | Anya, al banco | «Non avete trovato un incantesimo. Avete trovato qualcosa di meglio.» E una torta, se l'Avatar la può portare; se no la tiene da parte | 4 di Anya (5 a torta data) | +5 |

Dopo la scena Matt ringrazia a gesti. Anya, a «marito» e «desiderio», non dice più che non accadrà mai: racconta di Matt che batte le melodie della figlia sui tavoli. Se l'Avatar aveva promesso ad Ariana di tornare ad ascoltarla (il bit 4 dell'originale, `src/converse/A013_Ariana.u6s:75-77`), lei aggiunge che è stato di parola (`f6/missioni.md:276-281`).

**La scena**, così come si legge nel gioco (`f6/missioni.md:308-331`; nella pergamena sono dodici pagine):

> Ariana prende il padre per mano e lo porta al vecchio clavicembalo nell'angolo. Gli posa i palmi aperti sulla cassa di legno, poi si siede a suonare. […] Per un lungo istante il volto di Matt resta immobile. Poi le sue dita tremano sul legno, e le labbra gli si schiudono. […] Matt alza gli occhi su di voi. Si tocca il cuore, poi il clavicembalo, poi vi tende la mano aperta: un segno che capite anche voi.

**Casi limite, già risolti nelle bozze** (`f6/missioni.md:285-299`):

- La domanda di Ariana sul permesso per la runa riportava ogni dialogo al ciclo delle domande e avrebbe bloccato la scena: ora il saluto passa da un controllo nuovo.
- Quando l'agenda cambia, Ariana cammina verso la taverna e prende il lavoro solo all'arrivo: alle 19:03 dà ancora il promemoria e non la scena (prova E). Il promemoria copre il tempo del cammino, e la scena viene alla visita dopo. *Collaudo F6.1:* nell'originale, con la compagnia in taverna dalle 17:50, Ariana compare alle 19:03 ed è al suo posto alle 19:14. **In ScummVM invece non arrivava** finché il suo posto restava nella finestra della mappa: alle 19:50 era ancora al Conservatorio, e appena quel posto usciva dallo schermo (sono bastati tre passi verso est) vi era messa di colpo. È una regola di Nuvie (`L:actor.lua:2022-2032`, `actor_update_all`), non del dialogo: la correzione va con le agende della F6.7 (D40; `f6/prove/f61/fix-rifiniture/LEGGIMI.txt`, punto 1).
- Se l'Avatar non può portare la torta, il ringraziamento e il karma arrivano lo stesso; la torta alla visita successiva.
- Ogni dialogo agisce solo con il bit del passo prima: chi va da Kenneth prima che da Tiberius riceve la riga generica.
- Nelle partite già avviate il sì detto ad Anya prima della F6 non è registrato: basta richiederle «desiderio».
- Se il giocatore ha ucciso Matt, la scena lo racconta lo stesso: un dialogo non può saperlo. Caso trascurabile.

**Che cosa si tocca** (`f6/missioni.md:341-379`):

- listati nuovi in `mod/converse/`: `A015_Anya`, `A026_Tiberius`, `A013_Ariana`, `A014_Matt`; ritoccato `A011_Kenneth`, che c'è già. Le bozze sono intere, come diff, nell'appendice A della ricerca;
- parole chiave nuove: Tiberius e Kenneth «udit», «sord», «sent», «orec», «matt»; Ariana «pap», «padr», «matt». Nessuna collisione con le chiavi già tradotte (`f6/missioni.md:362-368`);
- 61 voci nuove di `dialoghi.po`, comprese le rune, con le traduzioni già scritte; `qa.py` dà 0 errori (`f6/missioni.md:616-617`);
- nessun oggetto preso; la torta (oggetto 131) si crea con il controllo del peso, come nella vendita (`f6/missioni.md:374-375`).

**Ritocchi della revisione** (`f6/critica_fedelta.md:126-132`, `244-252`), da fare sulle bozze prima di scrivere i listati:

- la «fiera di mezza estate» di Tiberius non esiste in nessun listato: diventa il trovatore col tamburo, che è di Origin (Sionnach, «a troubadour with a drum», `src/converse/B080_Sionnach.u6s:3`), e Tiberius cena proprio alla taverna di Matt. EN «One evening at the tavern, when a troubadour beat his drum, I saw Matt tap his foot in time.» Il passo del catalogo resta vero;
- Tiberius: «Ha perso l'udito da **bambino**», come dice Anya («as a child», `src/converse/A015_Anya.u6s:48`) e come le altre voci;
- Anya: «I clienti lo guardano **stupiti**» invece di «strano», fuori registro; «E mettete via l'oro: **questa non si paga**» invece di «Questa no»;
- l'indizio: «Una moglie e madre vorrà ringraziarvi», con il verbo che concorda.

Tutti e quattro sono fatti nella F6.1 (`mod/converse/A026_Tiberius.u6s:439`; `traduzione/dialoghi.po`, «da bambino», «stupiti», «questa non si paga»; `W:dati/indizi.json`, passo `silenzio_matt/grazie`).

**Nel portale** (`f6/missioni.md:486-511`), fatto nella F6.1:

- una missione secondaria nuova, `silenzio_matt`, con sei passi e ordine 113, dopo `fuochi_fatui`; i passi hanno i nomi del flusso qui sopra (`promessa`, `tiberius`, `kenneth`, `coraggio`, `musica`, `grazie`) e il campo `stato_di` (§2.3). Il passo `grazie` dice che Anya «ti ha preparato una torta», perché la torta può restare da parte;
- due traguardi segreti, `musica_nelle_mani` («Musica nelle mani», il bit 1 di Matt) e `promessa_mantenuta` («Promessa mantenuta», il bit 4 di Ariana e il bit 1 di Matt), categoria virtù, dopo `bugia_ariana`;
- sei indizi con il luogo e le ore. «Cosa fare adesso» mette la scena in cima solo fra le 19 e le 21;
- `genera_album.py` rifatto: le coppie di bit accese dai listati passano da 291 a 300 (`f6/missioni.md:535-538`). Riprovato alla chiusura: rigenerato in una copia, `album.json` è identico a quello del sito, con 300 coppie.

Le voci e le fonti di catalogo e indizi le scrive `f6/prove/f61/cronista/dati_f61.py`, che le cerca nei listati di `mod/converse` e in `traduzione/dialoghi.po` di oggi: se un listato si sposta, lo si rilancia con `--scrivi`, poi il banco del cronista (`banco_cronista.py`), che ricontrolla le righe dei `SETF`.

**Com'è stata fatta, e che cosa è cambiato rispetto alla scheda** (F6.1, 8/10/2026; ogni listato spiega le sue modifiche nel commento in testa):

- i listati sono `mod/converse/A015_Anya`, `A026_Tiberius`, `A013_Ariana`, `A014_Matt` (nuovi in `mod/`) e `A011_Kenneth` (ritoccato); le parole chiave inglesi sono `hear,deaf,matt` (Tiberius, `A026_Tiberius.u6s:34`), `matt,deaf,hear` (Kenneth, `A011_Kenneth.u6s:21`), `papa,fath,dad,matt` (Ariana, `A013_Ariana.u6s:79`), tradotte come nella scheda (`traduzione/dialoghi.po:2408`, `2857`, `6285`);
- Ariana ne parla da sé dopo il saluto (`L150`, `A013_Ariana.u6s:46-49`), anche dopo la domanda sul permesso (`L004` ora salta a `L150`): la domanda in sospeso non blocca più la scena (prova M8, §4.5);
- **se il «sì» arriva quando Ariana è già al lavoro alla taverna**, la scena parte subito («Adesso, prima che mi passi il coraggio!», `A013_Ariana.u6s:194-198`), senza aspettare la visita dopo;
- **dopo la scena** Tiberius e Kenneth rispondono a «Matt», «sordo», «udito» con una riga sola, senza bit (`L110`, `A026_Tiberius.u6s:444-446`, `A011_Kenneth.u6s:116-118`): prima rimandavano ancora dai bardi o da Ariana e rieseguivano il `SETF` sui bit di Anya (difetto del collaudo ScummVM). Ariana, a «papà», dice che il padre batte le sue canzoni sui tavoli (`L250`, `A013_Ariana.u6s:225-229`); Anya, a «marito» e «desiderio», racconta lo stesso (`L220`), e con la promessa già fatta «desiderio» non rifà la domanda (`L221`, `A015_Anya.u6s:467-474`);
- tre battute nuove di Ariana tornano al ciclo delle domande, che è un `ASK` libero: non finiscono più con una domanda, perché un «sì» cadeva su «Cosa volete dire?» (difetto del collaudo). Sono «Venite ad ascoltarmi!» (`A013_Ariana.u6s:199`), «E mi avete sentita anche voi, come avevate promesso, ora che sono un po' più grande.» (`:222`) e «Non dimenticate di riportarmela quando avete finito!» (`:274`);
- il ringraziamento di Anya è il primo controllo del suo dialogo (`L000` → `L230`, `A015_Anya.u6s:31-33`, `475-483`); la torta tenuta da parte arriva a un saluto dopo (`L235`-`L236`, `:484-494`, con `CANCARRY` dell'Avatar);
- **le voci nuove di `dialoghi.po` sono 61**, come nella scheda, ma non le stesse: mancano le due «tiratela fuori» delle rune (§3.2) e ci sono le due righe `L110`. Per listato: Ariana 26, Anya 11, Whitsaber 9, Kenneth 7, Tiberius 7, Matt 1, tutte tradotte. `qa.py` dà 0 errori e i 13 avvisi di prima;
- le misure del builder sono al §2.4.

**Il collaudo.** La catena intera era provata dalle bozze, in quattro scenari (`f6/missioni.md:236-243`). **Nella F6.1 è collaudata**, con i salvataggi del banco e il cronista vero su una copia del sito: la catena da zero fino alla torta, con Ariana che arriva davvero alla taverna, il clic su «Ariana» evidenziata, «papà» con l'accento, un salvataggio e un ricaricamento a metà (§4.5). La scena è raccontata (D6).

**Impegno M**, soprattutto il collaudo in ScummVM (`f6/missioni.md:660-669`). **Rischio basso**: il dialogo più lungo, Anya, resta a 3855 byte dal limite (§2.4).

Decisioni: D4, D5, D6, D7.

### 3.2 Le rune restituite (proposta 22)

**Perché.** Whitsaber confida che chi prende la Runa dell'Onore la riporterà, ma nessun dialogo lo verifica. Ariana presta la sua runa come un tesoro. La critica ha corretto due cose: la runa va presa da chi la porta, altrimenti si duplica; e il passo «otto rune» va reso «possedute almeno una volta», altrimenti chi riporta presto una runa non lo vede mai (`critica_meccaniche.md:296-318`).

**Il flusso** (`f6/missioni.md:387-419`). A Whitsaber (Trinsic, sveglio dalle 9 alle 19) e ad Ariana si chiede «runa» o la parola nuova «restituire» («rest», «ripo», «rend», «retu»):

- **con la runa nella compagnia**: «Avete finito di servirvene?». Al sì la riprendono da chi la porta, poi controllano di averla. Se c'è, la tengono nel proprio zaino. Whitsaber dice che la terrà in casa, perché un dialogo non può rimetterla sul piedistallo: «Per ora resta in casa mia, pronta per voi: chissà quando l'Avatar ne avrà di nuovo bisogno.» (EN «It shall stay in my house for now, ready for thee: who knows when the Avatar may need it again?»). La bozza dava la colpa ai «gargoyle in giro», ma la fierezza di Whitsaber è proprio non sorvegliare la runa («we do not guard it!», `src/converse/A076_Whitsaber.u6s:65`, `116`): la battuta nuova lo rispetta e spiega il riprestito;
- **con la runa nel loro zaino**: «Vi serve di nuovo?». Al sì la riprestano, con il controllo del peso;
- **altrimenti** la risposta originale.

Si chiede «avete finito?» e non «il santuario è liberato?», perché un dialogo non sa se il campo di forza è sciolto: il bit 0 degli altari si azzera a ogni giro di meditazioni (`f6/missioni.md:421-424`). Se il giocatore sbaglia, si fa ridare la runa.

**La runa in una borsa: il difetto dell'originale** (`f6/missioni.md:426-440`). Nell'originale `OBJINPARTY` trova la runa anche dentro una borsa, ma `GIVE` dal portatore la lascia lì e non ne crea una copia. La prima bozza diceva «la prende», dava il karma e accendeva il bit, e la runa restava al giocatore: nessun duplicato, ma una restituzione falsa (prova A). In ScummVM la consegna riesce, perché `GIVE` cerca anche nei contenitori. La correzione è un `HASOBJ` subito dopo il `GIVE`: se la runa non è arrivata, Ariana o Whitsaber chiedono di tirarla fuori dalla borsa, senza karma né bit. Costa circa 125 byte per listato ed è provata (prova A'). Con la runa nell'inventario principale, restituzione e riprestito funzionano e il karma arriva una volta sola (prova B).

**Decisa la seconda forma** (F6.0b, 8/10/2026). La prova di `DELETE` del banco (§2.2, regola 2; prove A2 e A5) mostra che nell'originale `DELETE` dal portatore toglie la runa anche da una borsa, anche da una borsa dentro una borsa. Nella F6.1 le due restituzioni si scrivono così: `DELETE` dal portatore, un nuovo `OBJINPARTY` che non trova più la runa, poi `NEW` nello zaino di Whitsaber o di Ariana. La consegna riesce. Le due battute qui sotto, scritte nelle bozze di `f6/missioni.md` (appendice A), **non servono più**, e i blocchi con `GIVE` e `HASOBJ` delle bozze vanno riscritti:

> Ariana: «Sta in fondo a una borsa! Prima tiratela fuori, poi datemela.»
>
> Whitsaber: «Mmh? Pare sepolta in fondo a una delle vostre borse, Avatar. Tiratela fuori e la riprenderò volentieri.»

**Fatto così nella F6.1** (8/10/2026). Whitsaber: `mod/converse/A076_Whitsaber.u6s:174-198` (`L200`: `OBJINPARTY` dà il portatore, `DELETE` da lui, un nuovo `OBJINPARTY` che non deve trovare più la runa, `NEW` nello zaino di Whitsaber), con «runa» e «restituire» che passano da `L190` (`:161-173`), dove sta ora la risposta originale a «runa», e il riprestito a `L220` (`:199-215`, con il controllo del peso e `GIVE` dal suo inventario). Ariana: `mod/converse/A013_Ariana.u6s:236-258` (`L230`, la stessa forma) e il riprestito a `L240` (`:259-275`). Se il controllo fallisce (una runa doppia, o un `DELETE` che non toglie) non c'è `NEW` né karma né bit, e la domanda torna finché la runa resta nella compagnia. Le battute «tiratela fuori» non ci sono. Collaudata con la runa nell'inventario, nella borsa di Dupre o di Iolo, negli zaini dei compagni, con due copie della stessa runa (ogni «sì» ne toglie una, il karma una volta sola), con lo zaino troppo pieno per il riprestito, e con la Runa dell'Onore rimessa sul piedistallo dall'Avatar, che ridà la risposta originale senza karma (R3; §4.5).

**Il karma**: +5 alla prima restituzione **riuscita** di ciascuna runa (bit 4 di Whitsaber, bit 2 di Ariana), poi più nulla (`f6/missioni.md:444-447`). Vale anche per la runa avuta mentendo ad Ariana (R5): nel collaudo, karma 76 dopo la bugia, 81 alla restituzione.

**Nel portale e nel cronista** (`f6/missioni.md:451-466`, `486-511`), fatto nella F6.1:

- il passo `missione_avatar/otto_rune` e i traguardi `g_rune_4` («Metà del cammino») e `g_rune_8` («Le otto rune») sono «posseduti almeno una volta» (`{"tipo": "posseduti", "obj": [242-249], "min": 8}` in `W:dati/catalogo.json`; `mappa/cronista.py:3740-3747`, scritti in `W:dati/traguardi_generali.json` con `--scrivi-generali`). Prima chiedevano le rune tutte insieme nello zaino. Gli id restano: chi li aveva li tiene. **In più del previsto**, dopo il collaudo: anche `g_runa_1` («La prima runa») è `posseduti`, altrimenti «Metà del cammino» poteva segnare 1/4 con «La prima runa» ancora chiusa; e il passo `runa_onore/runa` è `{"tipo": "posseduti", "obj": [247], "min": 1}`, perché la Runa dell'Onore riportata a Whitsaber non sparisse dal passo;
- i due ritocchi al cronista: `posseduti_n()` unisce la memoria `oggetti`, così le partite di prima della F6 non perdono nulla (`mappa/cronista.py:2270-2285`); `raccogli_condizioni()` legge anche i passi delle missioni (`:2287-2300`);
- **un ritocco in più, dal collaudo**: una runa presa e riportata fra due letture dell'inventario non contava. Ora `RUNE_DAI_FLAG` e `oggetti_chiave_di()` (`mappa/cronista.py:221-244`, usati da `confronta()` e `memoria_da_stato()`) mettono nella memoria `oggetti` anche le rune che i bit dicono passate dalla compagnia: la 243 col bit 6 di Ariana (data) o col 2 (ripresa), la 247 col bit 4 di Whitsaber. Una partita nata con «nuova» o «dividi» parte con la runa già in memoria, senza un «Ottieni» falso. Il passo `runa_onore/runa` non usa una condizione `flag`, perché la pagina dei Personaggi (`flagNellaCondizione` di `personaggi.js`) lo legherebbe alla scheda di Whitsaber, che la runa non la dà;
- una missione secondaria nuova, `rune_restituite`, con due passi (`onore`, bit 4 di Whitsaber; `compassione`, bit 2 di Ariana) e ordine 114, che si apre alla prima restituzione. La sintesi e l'indizio vago di `rune_restituite/onore` non dicono dove sia la Runa dell'Onore né chi la custodisca: si leggono anche quando la missione si è aperta con la sola Compassione (difetto del collaudo del sito). Resta visibile a ogni livello di spoiler il campo luogo, «Trinsic e Britain», come per tutte le missioni aperte;
- i traguardi `parola_d_onore` («Parola d'onore», bit 4 di Whitsaber, visibile) e `in_buone_mani` («In buone mani», bit 2 di Ariana, **segreto**), dopo `bugia_ariana`. Le bozze degli indizi dicevano «fuori dalle borse»: con la seconda forma quell'avvertenza non serve più, e negli indizi non c'è. «In buone mani» va **segreto**, come `permesso_onesto` e `bugia_ariana`, i due traguardi che già nominano la runa di Ariana: la bozza lo lasciava visibile, e a ogni livello di spoiler avrebbe detto chi custodisce la Runa della Compassione, cioè la soluzione di `runa_compassione` (`f6/missioni.md:1740-1750`; `W:dati/catalogo.json`, i due vicini hanno `"segreto": true`; i traguardi del catalogo non hanno il campo `spoiler`, `W:assets/traguardi.js:164-175`). «Parola d'onore» può restare visibile: che la runa stia a Trinsic lo dice Whitsaber a chiunque (`src/converse/A076_Whitsaber.u6s:63`).

**Che cosa resta vero.** I bit 5 e 6 di Ariana non cambiano, quindi `permesso_onesto`, `bugia_ariana` e la reazione R01 restano giusti. Una differenza va detta: il sito segnerà «le otto rune» a chi le ha avute almeno una volta, mentre Lord British (R01) vuole adesso nella compagnia, o in custodia, ciascuna runa. Chi ne ha posata una dopo averla usata vede il passo fatto e non sente la battuta. Lo si accetta, e l'indizio di `otto_rune` dirà «Lord British vorrà vederle» (`f6/critica_fattibilita.md:448-454`). *Scritto nella F6.2*, con R01: il terzo indizio, il più esplicito, di `missione_avatar/otto_rune` in `W:dati/indizi.json` dice «Lord British, però, vorrà vederle» e quali rune conta anche se sono tornate a chi le custodisce (§3.3). Lord British, Tholden, Kenneth, Nan e Ahrmaand, che parlano delle rune, non si toccano (`f6/missioni.md:468-474`). Il finale chiede le pietre lunari, non le rune: in Nuvie è certo, e comunque senza rischio, perché la runa si riavrà sempre (`f6/missioni.md:149-152`).

**Un terzo candidato.** Anche Selganor «presta» la Runa del Sacrificio (`src/converse/A064_Selganor.u6s:49-55`). Non era nella proposta approvata: D11.

**Impegno S-M**, insieme a Matt, perché Ariana è in comune. **Rischio basso.**

Decisioni: D8, D9, D10, D11.

### 3.3 Il mondo si accorge di te (proposta 17)

**Perché.** Origin fa già salutare in modo diverso secondo le imprese e il karma: gli otto altari, Naxatilor, Geoffrey dopo l'udienza, Dr Cat con Sherry, Draxinusom con Beh Lem (`f6/reazioni.md:132-145`). La critica chiedeva un elenco chiuso prima di cominciare, le imprese prima del karma basso, i compagni che parlano solo se interrogati e il collaudo di tutti i rami di Lord British (`critica_meccaniche.md:239-256`).

**Il meccanismo** (`f6/reazioni.md:221-261`). Nel saluto c'è un blocco per reazione, con la condizione dell'impresa e un bit «già detto» del personaggio che parla:

- ogni reazione esce **una volta sola**;
- in una conversazione ne esce **al più una**, perché il blocco salta oltre le altre;
- l'ordine dei blocchi è la priorità: prima le imprese, poi il karma;
- niente parole chiave nuove, niente oggetti, niente karma.

Le condizioni sono tutte già usate dai listati originali: bit di altri personaggi, karma, lingua gargoyle, un compagno nel gruppo, un oggetto nella compagnia, che si trova anche dentro una borsa (`f6/reazioni.md:263-278`).

**Dove nel saluto** (`f6/reazioni.md:194-219`). Dove la mette Origin: prima della riga di saluto quando quella riga finisce con una domanda («Di che cosa desiderate parlare?»: Lord British, Anya, Mariah), come fanno Dr Cat e Draxinusom; dopo il saluto in tutti gli altri casi. Con Anya le reazioni vanno subito dopo i blocchi di Matt, che saltano già oltre: esce una cosa per volta senza altro lavoro. È la D17.

**L'elenco chiuso** (`f6/reazioni.md:363-466`; battute inglesi e italiane a `488-610`):

| Lotto | Chi | Di che cosa parla |
|---|---|---|
| **R1, le imprese** (17 battute più 2 facoltative) | Lord British (3), Geoffrey (3), Nystul, Mariah, Anya (2, l'una o l'altra), Cullen, Nomaan, Lenora, Gwenno, Conor, Marney, Aganar; facoltativi Boskin e Gertan | le otto rune ritrovate, la lingua gargoyle, il karma sotto 40 o sotto 20, la meditazione all'altare della Compassione, Beh Lem nella compagnia, il libro portato a Mariah, la runa di Ariana avuta col permesso o mentendo, Sherry in compagnia, le rune del Valore, della Giustizia, dell'Umiltà, della Spiritualità e dell'Onestà, l'ingresso nella gilda di Selganor |
| **R2, Skara Brae dopo Quenton** (5 più 1 facoltativa) | Marney, Marta, Gideon, Yorl, Trenton; facoltativo Stivius | la pace di Quenton, Michael smascherato |
| **R3, i compagni e il karma basso** (8) | Dupre, Iolo, Shamino, solo quando li si interroga; Chuckles | Beh Lem, la lingua gargoyle, i fuochi fatui, Smith il cavallo; il karma sotto 40 (Chuckles sotto 20) |

Ora ognuna delle otto rune ha una reazione nella sua città, tranne l'Onore, che è la proposta 22 (`f6/reazioni.md:987`). Il lotto R2 è l'epilogo di Skara Brae: nella F3 il paese non si accorge di nulla, e Marney ama ancora Michael, l'assassino. Marney riceve dall'Avatar le ultime parole del fantasma, «Veglia sulla mia Marney», che ogni giocatore sente (`f6/reazioni.md:573-577`).

Tre esempi (`f6/reazioni.md:493`, `559-560`, `579`; Aganar con la correzione della revisione):

> Lord British: «Mi dicono che ora sapete parlare la lingua dei gargoyle. Imparate da loro quanto potete: sappiamo così poco del nostro nemico.»
>
> Aganar: Gli mostrate la Runa dell'Onestà. Per un lungo momento non dice nulla. «Quella pietra l'avevo affidata a Beyvin. Finché era vivo, non se ne sarebbe mai separato.» […] «Dunque se n'è andato, e io non ne sapevo niente.»
>
> Marta: «Avete saputo? Niente più lanterne che si spengono, niente più gelo in sala da pranzo. Ho dormito tutta la notte!»

La battuta di Aganar chiude un'incoerenza dell'originale, in cui lui crede Beyvin vivo mentre Penumbra lo sa sepolto con la runa: è una scelta di trama, la D18 (`f6/reazioni.md:559-566`).

**Le otto rune per Lord British** (R01). Lord British conta come «ritrovate» anche le rune date in custodia: il bit 6 di Ariana, il bit 6 di Selganor e il bit 4 di Whitsaber, che viene dalle rune restituite. La condizione a otto termini è provata, vera e falsa (`f6/reazioni.md:392-404`, `46-47`). *Com'è scritta nella F6.2* (`mod/converse/A005_Lord_British.u6s:114-121`; erano `113-120` prima del ritocco del commento in testa, il 9/10/2026): in **due `IF`**, perché intera avrebbe 65 elementi e Origin non ne usa mai più di 47 (Homer, `src/converse/B017_Homer.u6s:8`). Il primo salta a `L901`, la reazione dopo, se manca una delle cinque rune senza custode (242, 244, 245, 248, 249, cercate nella compagnia, anche nelle borse) o se R01 è già detta; il secondo vuole Compassione, Sacrificio e Onore **nella compagnia oppure in custodia**: 243 o il bit 6 di Ariana, 246 o il bit 6 di Selganor, 247 o il bit 4 di Whitsaber. È un po' più larga della bozza, che chiedeva i soli bit per Compassione e Sacrificio: chi ha la runa nello zaino senza averla avuta dal custode la vede contata. Il bit 6 di Ariana comprende il bit 2 della F6.1 (runa riportata), perché la restituzione (`L230`) si raggiunge solo col bit 6 (`A013_Ariana.u6s:120-121`) e il bit 6 non si spegne mai: con il solo bit 2 chi ha avuto la runa e poi l'ha posata non conterebbe. Provata vera con le otto rune nello zaino senza i bit e vera con le tre in custodia, e falsa, con l'Onore fuori dalla compagnia e il bit 4 di Whitsaber spento (§4.6).

**Il karma basso.** Le soglie sono 40 per Lord British e i compagni, 20 per Geoffrey e Chuckles. Il 40 è la soglia di Origin: nei listati le soglie del karma sono solo 40 (22 volte: gli altari, i guaritori) e 80 (10 volte), per esempio `src/converse/B094_Compassion.u6s:10`, `14` e `src/converse/A081_Tobatha.u6s:190`. Il 20 è una **nostra** scelta: viene dalle fasce da 20 punti della barra del karma, che è un file nuovo della nostra patch (`tools/scummvm-it.patch:2696-2700`, «new file mode»; `N:gui/widgets/karma_bar.cpp:36-38`). Né l'originale né Nuvie conoscono quelle fasce; la soglia resta, ma va chiamata per quello che è.

Il bit «già detto» si rispegne quando il karma risale, così una nuova caduta si nota di nuovo: provato (`f6/reazioni.md:40-42`). La revisione cambia **dove** si rispegne: non alla soglia stessa ma **dieci punti sopra**, a 50 per le soglie a 40 e a 30 per quelle a 20 (`IF 20 VAR d3:50 GE EVAL`). Il karma si muove a piccoli passi (−5 per un «no» ad Anya, ripetibile, `src/converse/A015_Anya.u6s:157-162`; −1 per un furto; +1 per ogni pasto a Ybarra), e con il bit rispento a 40 chi gioca attorno a 40 sentirebbe le stesse parole da Lord British e da tre compagni a ogni oscillazione (`f6/critica_fedelta.md:185-191`). Il costo in byte non cambia. Niente reazioni al karma alto, perché si parte da «Esemplare» e scatterebbero al primo saluto. Le battute non nominano una causa (§2.2, regola 5).

**Le guardie no**: il loro dialogo gira su attori temporanei, i cui bit ripartono da zero (`f6/reazioni.md:150-152`). **R04 e R32** dicono «avete meditato presso l'altare», non «avete liberato il santuario»: è vero in ogni caso, perché il bit che leggono si accende solo dopo il mantra giusto (`src/converse/B094_Compassion.u6s:82-85`), e la prova P-R2 della prima stesura non serve più (`f6/reazioni.md:406-414`). La bozza diceva «pregato»: in Ultima all'altare si **medita** con il mantra («Desiderate meditare presso questo altare?», `src/converse/B094_Compassion.u6s:21`; `traduzione/dialoghi.po:51553`).

**Le battute corrette dalla revisione.** Undici reazioni cambiano prima di scrivere i listati; le battute inglesi sono in `f6/critica_fedelta.md` alle righe indicate, le altre restano quelle di `f6/reazioni.md:488-610`.

| Reazione | Perché | Battuta italiana nuova | EN |
|---|---|---|---|
| R01, Lord British | «dalla vostra prima impresa»: per Ultima VI la prima impresa è Mondain (`src/converse/B090_Mondain.u6s:14`); le rune riunite sono la ricerca del Codex (`src/converse/A008_Tholden.u6s:28`; `traduzione/dialoghi.po:1696`) | «Tutte e otto le rune delle virtù, ritrovate! Da quando fu recuperato il Codex non avevano più risposto a una sola mano. Britannia non ha dimenticato.» | `:46-47` |
| R04, Geoffrey | si medita, non si prega | «$P! Mi giunge notizia che avete meditato presso l'altare della Compassione, sotto il naso dei gargoyle. Dieci dei miei uomini migliori non ci sono riusciti.» Il resto com'è | `:62-63` |
| R32, Gertan | la stessa formula di Geoffrey sulla stessa impresa; Gertan parla della sua battaglia (`src/converse/B025_Gertan.u6s:38`) | Si solleva a fatica su un gomito. «Avete recitato il mantra proprio all'altare dove caddero i miei uomini? Allora non sono caduti invano.» | `:65-66` |
| R26, Shamino | Shamino preferisce la Foresta Profonda, la sua casa, e trova Spiritwood pieno di fuochi fatui (`src/converse/A003_Shamino.u6s:24`, `28`); e da compagno può essere stato presente | «Dunque i fuochi fatui parlano! Tanti anni nei boschi, e non ne avevo mai sentito uno dire una parola. Non attraverserò più Spiritwood con gli stessi occhi.» | `:83-84` |
| R15, Gwenno | «Selganor mi ha detto» anche quando Gwenno era nella compagnia (`src/converse/A066_Gwenno.u6s:6-10`, `115`) | «Ora fate parte della gilda a pieno titolo! Allora l'avete imparata, 'Pietre'. Iolo non la smetterà più di vantarsene.» | `:92` |
| R12, Nomaan | un uomo «stern, unsmiling» che giura sui suoi ricordi non s'inventa le storie (`src/converse/A044_Nomaan.u6s:3`, `85`); la runa può stare in una borsa | Gli mostrate la Runa del Valore. Spalanca gli occhi. «La Runa del Valore! Proprio quella che si portò via il ratto!» «Come avete fatto... no, non ve lo chiedo. Tenetela, $G: è in mani più degne delle mie.» | `:108`, `:179` |
| R13, Lenora | la sindaca della città della Giustizia non «preferisce non sapere» (`src/converse/A059_Lenora.u6s:3`, `38`, `42`) | «Dunque la Runa della Giustizia è stata ritrovata, finalmente. Portatela con giustizia, Avatar; e a impresa compiuta, ricordate che fu mandata qui perché la custodissimo.» | `:116`, `:179` |
| R14, Boskin (facoltativa) | chiede di sputare su Sua Signoria solo in un ramo (`src/converse/A060_Boskin.u6s:120`); a tutti dice invece di farlo uscire (`:36`) | Sogghigna dietro le sbarre. «Allora l'avete trovata, sotto la pianta! E adesso, per farmi uscire di qui...» *Nella F6.2 la coda è nel romanesco leggero della sua traduzione: «E mo', pe' tirarmi fuori de qua...»* | `:124` |
| R17, Marney | la runa può stare in una borsa: l'azione passa all'Avatar | Le mostrate la runa, e lei si porta una mano alla bocca. Il resto com'è | `:179` |
| R31, Aganar | come R17 | Gli mostrate la Runa dell'Onestà. Per un lungo momento non dice nulla. Il resto com'è | `:179` |
| R06, Geoffrey | troppe notizie «per sentito dire» (tredici battute su 33), e R06 ripete R03 nello stesso castello | «$P, servo questa corona da troppo tempo per voltarmi dall'altra parte. Qualunque cosa abbiate fatto, rimediate.» | `:197` |

Vanno corretti con le battute anche le righe di diario e i riassunti di `reazioni.json` di R04 e R32: «meditazione», non «preghiera». Con queste correzioni le aperture «per sentito dire» scendono da tredici a dieci; le altre restano, perché chi parla non era presente all'impresa: Lord British, Geoffrey, Nystul, Anya, Conor e gli abitanti di Skara Brae.

**Nel portale** (`f6/reazioni.md:798-864`):

- `W:dati/reazioni.json`, con riassunto, riga di diario e battuta di ogni reazione;
- una riga di diario al «tu» quando un bit «già detto» si accende («Lord British sa che parli la lingua dei gargoyle.»);
- l'album corretto: i bit «già detto» escono dalla barra «Che cosa sai di…», e nella scheda del personaggio entra una riga «Ti ha parlato di: …»;
- quattro traguardi: «Sulla bocca di tutti», «Skara Brae ricorda Quenton», «Le malelingue» (segreto) e «Un gargoyle a corte» (segreto);
- negli Annali, «Voci su di te: 12 su 33»;
- un tipo d'evento nuovo, `reazione`, nella tabella `TIPI` del Diario, con nome, tessera e famiglia: oggi un tipo sconosciuto prende la pergamena «Altro» e non ha un filtro (`W:assets/diario.js:20-31`, `203`, `319`, `504`). Una reazione al karma che si riaccende non scrive una seconda riga: il cronista ricorda le reazioni già sentite (`f6/reazioni.md:850-851`).

Con lo spoiler a «Nessuno» o «Prudente» il sito mostra solo le reazioni già sentite.

*Fatto nella F6.2 per il lotto R1* (il dettaglio è sotto, «Com'è stata fatta»): `reazioni.json` con 19 reazioni in 18 voci, perché R09 e R10 stanno sullo stesso bit; le righe di diario; l'album; «Ti ha parlato di…»; il tipo `reazione` nel Diario («Voci», tessera 403); negli Annali «Voci su di te», allora su 18. Dei quattro traguardi ne erano entrati tre. *Fatto nella F6.3 per i lotti R2 e R3* (sotto, «Com'è stato fatto il lotto R2 e R3»): `reazioni.json` con tutte le 33 reazioni in 32 voci, «Skara Brae ricorda Quenton» entrato nel catalogo, «Voci su di te» su 32. Dal 9/10/2026, prima della F6.3, anche la Mappa conosce il tipo `reazione` (`W:assets/app.js:1805`).

**I segnali del karma.** In ScummVM la barra del karma annuncia il cambio di fascia. Nei dialoghi i segnali sono pochi, e le reazioni al karma basso sono l'unico spontaneo: gli otto altari salutano secondo il karma (`src/converse/B096_Justice.u6s:10-18`), e Penumbra lo legge a pagamento (`mod/converse/A041_Penumbra.u6s:262-291`).

**Com'è stato fatto il lotto R1, e che cosa è cambiato rispetto alla scheda** (F6.2, 9/10/2026). Ogni listato spiega le sue modifiche nel commento in testa. L'elenco definitivo, con condizioni, bit, battute inglesi e italiane e fonti, è `f6/prove/f62/dialoghi/elenco.json`, scritto insieme ai listati da `reazioni_f62.py` accanto.

- **I listati** sono 14, in `mod/converse`: Lord British (A005), Nystul (A006), Geoffrey (A007), Mariah (A033), Aganar (A039), Nomaan (A044), Lenora (A059), Boskin (A060), Gwenno (A066), Marney (A089), Conor (A094) e Gertan (B025), nuovi in `mod/`, copiati da `src/`; Anya (A015) della F6.1 e Cullen (A025) della F5.7, ripresi da `mod/`. I listati di `mod/` passano da 27 a 39. Le reazioni sono innestate sui listati di oggi, non sulle bozze di `f6/prove/reazioni/listati/`, scritte prima della F5.7 e della F6.1. Sono 19: le 17 del lotto e le facoltative R14 (Boskin) e R32 (Gertan), che la D12 a comprende.
- **Le battute** sono quelle corrette dalla revisione (tabella sopra; l'inglese da `f6/critica_fedelta.md`), con R14 in romanesco. Le voci nuove di `traduzione/dialoghi.po` sono 27: le 19 reazioni e le 8 varianti qui sotto. `qa.py` dà 0 errori e i 13 avvisi di prima.
- **Dove nel saluto** (D17 a). Prima della riga di saluto per Lord British, Anya e Mariah:
  - Lord British dopo `L008`, cioè solo quando l'Avatar ha già la chiave del castello: la chiave smarrita (`L007`) salta tutto, come nell'originale; R01 e R02 saltano a `L900`, il saluto;
  - Anya subito dopo i blocchi di Matt, che saltano già oltre: una cosa per volta; R10 salta a `L002`, senza il benvenuto dopo il rimprovero;
  - Mariah solo dopo la prova di magia (bit 5).

  Geoffrey e Nystul parlano al posto della loro frase di ritorno e chiudono con `BYE`, nel loro stile. Negli altri casi la reazione viene dopo il saluto. **Da sapere**: anche Aganar al ritorno, Lenora e Conor al primo incontro e Gwenno nella compagnia salutano con una domanda, e la reazione viene dopo. Lo prevede `f6/reazioni.md` §4.1, che li mette nei casi 2 e 3, e la D17 lo lascia, perché nomina solo Lord British, Anya e Mariah. Nelle prove si legge bene: R31, R12 e R17 cominciano con l'Avatar che mostra la runa, quindi rispondono alla domanda, e l'ultima riga prima di «dite:» non è mai una domanda. Se estendere la D17 era una domanda aperta: decisa il 9/10/2026, non si estende (§7).
- **Nystul** (D13 a). R07 prende il posto del sollecito «Avete già portato il libro a Mariah, al Lycaeum?» (`traduzione/dialoghi.po:1579`), superato quando Mariah ha esaminato il libro (bit 7 di Mariah). Da allora la dice a ogni visita, con la frase finale dell'originale; il bit 1 si accende solo per il sito (`A006_Nystul.u6s:69-73`).
- **Le varianti dopo la reazione** (D18 a, allargata). Dopo R31 Aganar risponde al passato a «runa», «penumbra» e «beyvin»: non parla di Beyvin come di un vivo subito dopo averlo pianto. Dopo R12, R13, R14 e R17 la risposta a «runa» di Nomaan (e la sua «tana»), di Lenora, di Boskin e di Marney sa che la runa è ritrovata. Lo schema è sempre lo stesso: davanti al `TEXT` originale un `IF` sul bit «già detto», il testo nuovo, un `JUMP` al ciclo; niente parole chiave nuove, karma od oggetti. Le cinque varianti di Nomaan, Lenora, Boskin e Marney sono nate dal collaudo, che aveva visto il personaggio contraddirsi da una battuta all'altra (§4.6). Nessuna delle otto era nell'elenco deciso: l'utente le ha approvate il 9/10/2026 (§7).
- **Il karma** (D14 a). Il bit si rispegne con `IF 20 VAR` e `CLEARF` a 50 per Lord British (`A005_Lord_British.u6s:111-112`, erano `110-111` alla F6.2) e a 30 per Geoffrey (`A007_Geoffrey.u6s:46-47`), in una visita fatta col karma risalito. Provato a 29, 30 e 50, e col karma che scende, risale e ricade (§4.6).
- **R04 e R32** leggono il bit 0 dell'altare della Compassione (193). Quando un giro di meditazioni si completa, l'altare dove si è meditato per ultimo spegne il bit 0 degli altri sette (`src/converse/B094_Compassion.u6s:86-96`, e lo stesso negli altri altari). Chi completa il giro prima di parlare con Geoffrey o con Gertan non sente R04 o R32 finché non medita di nuovo alla Compassione (lo dice il commento di `A007_Geoffrey.u6s:4-5`). Anche «Sulla bocca di tutti», che le vuole tutte e due, resta raggiungibile.
- **Lenora e Boskin.** R13 non esce se Lenora è offesa (bit 1): il saluto salta oltre, e la reazione arriva alla visita dopo averla rabbonita. R14 non esce finché Boskin tace (bit 1): il dialogo chiude prima.

**Nel sito e nel cronista** (F6.2; materiale e prove in `f6/prove/f62/sito/LEGGIMI.txt`):

- `W:dati/reazioni.json` è nuovo: 19 reazioni in 18 voci, con personaggio, bit, lotto, tipo, `stato_di`, passo del catalogo, argomento, riassunto, riga di diario al «tu», battuta italiana presa dal listato e dal `.po`, soglia e `si_rispegne` per il karma, `sempre` per R07, `solo_se` per R09 e R10 (il bit 5 di Ariana le distingue), e la fonte con le righe del listato. Lo scrive `f6/prove/f62/sito/dati_f62.py`, che legge i listati veri, si allinea a `elenco.json` e controlla bit, soglie, le rune di R01 e i passi del catalogo;
- il cronista (`mappa/cronista.py`: `leggi_reazioni()`, `flag_di()`, `bit_acceso()`, `reazioni_di()`, e il blocco in `confronta()` a `:2824-2843`) riconosce una reazione dal bit «già detto» che si accende e scrive una riga di tipo `reazione`. La memoria `reazioni` ricorda le sentite: una riga sola anche col karma che si rispegne e si riaccende, e dopo un caricamento la reazione entra senza riga, come gli abitanti. Le partite unite e divise la portano come gli incontri;
- `W:api.php` ha `azione=reazioni` e le reazioni nelle statistiche della partita e della carriera;
- il Diario ha il tipo `reazione` («Voci», tessera 403, `W:assets/diario.js:36`), con il nome di chi parla e la battuta sotto la riga;
- la scheda dei Personaggi ha «Ti ha parlato di…»: le reazioni sentite, con battuta e data, e con «Tutto» anche le altre col riassunto. La nota in fondo dice «te lo dice una volta sola», o «te lo ripete a ogni visita» per R07; il karma lo nomina solo se una reazione al karma è mostrata;
- gli Annali hanno «Voci su di te», sentite su 18 (dalla F6.3 su 32), con l'elenco;
- tre traguardi nel catalogo, dopo `in_buone_mani`: «Sulla bocca di tutti» (15 bit: le imprese, senza R03, R05 e R06, con R14 e R32), «Le malelingue» (segreto: R03 o R06) e «Un gargoyle a corte» (segreto: R05). Il catalogo passa da 120 a 123 traguardi; missioni e passi non cambiano (32 e 167);
- `mappa/strumenti/genera_album.py` toglie i bit delle reazioni (§2.2, regola 16), e l'album resta di 300 coppie;
- il banco del cronista ha un gruppo F6.2 di 12 prove.

**Com'è stato fatto il lotto R2 e R3, e che cosa è cambiato rispetto alla scheda** (F6.3, 9/10/2026). Stesso schema della F6.2. Ogni listato spiega le sue modifiche nel commento in testa. L'elenco definitivo di tutte le 33 reazioni e delle 23 varianti è `f6/prove/f63/dialoghi/elenco.json`, scritto da `reazioni_f63.py` accanto (che parte dai listati di prima o da `src/converse` e controlla le righe attese). Le voci della F6.3 nel `.po` le scrive `po_f63.py`.

- **I listati** sono 10, in `mod/converse`: Trenton (A082), Gideon (A083), Stivius (A084), Marta (A085), Yorl (A086), Dupre (A002), Shamino (A003), Iolo (A004) e Chuckles (A010) sono nuovi in `mod/`, copiati da `src/`; Marney (A089) è ripreso dal `mod/` della F6.2. I listati di `mod/` passano da 39 a 48. Le reazioni sono 14: le 13 dei due lotti e la facoltativa R23 di Stivius (D12 a). Sono innestate sui listati di oggi, non sulle bozze di `f6/prove/reazioni/listati/`.
- **Le battute** sono quelle di `f6/reazioni.md:573-610`, con R26 nella forma della revisione (tabella sopra). Una sola è cambiata dopo il collaudo. R21 di Yorl apriva con «Stringe il gancio finché le nocche diventano bianche»: nel saluto del ritorno Yorl ha appena messo il gancio in tasca (`src/converse/A086_Yorl.u6s:16-18`), e al primo incontro il gancio non è mai nominato (`:10`). Ora «Stringe i pugni finché le nocche diventano bianche.»; il resto è uguale (`mod/converse/A086_Yorl.u6s:33`; `f6/prove/f63/fix-dialoghi/LEGGIMI.txt`). La battuta era nell'elenco deciso: **il cambio va approvato** (§5.0). Le voci nuove di `traduzione/dialoghi.po` sono 29: le 14 reazioni e le 15 varianti qui sotto. `qa.py` dà 0 errori e i 13 avvisi di prima.
- **Dove nel saluto** (D17 a, non estesa: decisione del 9/10/2026, §7):
  - Marta, Yorl e Marney: dopo l'etichetta dove si incontrano i due saluti (`L001`), prima della domanda «Che cosa vi serve?»;
  - Trenton e Gideon: il primo incontro salta al blocco come il ritorno;
  - Stivius: il ritorno salta al blocco, dopo il «In che posso servirvi?» del primo incontro. Dopo una compera di vino Stivius ripassa da `L001` e dal blocco, col bit già acceso: non ripete nulla;
  - i compagni e Chuckles: dopo il loro saluto, cioè solo quando li si interroga. La prima reazione salta oltre la seconda (`JUMP L000`), l'impresa prima del karma;
  - Iolo, Marta e Stivius salutano con una domanda, e la reazione viene dopo, come per Aganar, Lenora, Conor e Gwenno nella F6.2.
- **Marney**: R17, la runa, ora salta oltre R18, così esce una cosa per volta e la runa prima (`A089_Marney.u6s:34-43`). Provato: alla prima visita R17, alla seconda R18.
- **R26** è scritta dopo la prova (§4.2, §4.7): legge il bit 0 dello slot 201, che non è mai un attore temporaneo (`A003_Shamino.u6s:21`).
- **R18-R23**: R18, R19 e R20 vogliono il bit 5 di Quenton (pace trovata), che a sua volta vuole il bit 5 di Michael (`mod/converse/A091_Quenton.u6s:110`, `125`). R21, R22 e R23 vogliono solo il bit 5 di Michael (affrontato), e valgono con Michael vivo o morto.
- **Le varianti dopo la reazione** (D18 a, allargata come nella F6.2). Sono 15, sempre con lo stesso schema: davanti al `TEXT` originale un `IF` sul bit «già detto», il testo nuovo, il ritorno al ciclo; ciascuna ha una riga di commento sopra. Niente parole chiave nuove, karma od oggetti.
  - Marney: «assassino» e «michael»;
  - Marta: «infestata» e «fantasma»;
  - Gideon: «fantasma»;
  - Yorl: «dicerie», «stivius», «michael»;
  - Trenton: «marney», «gargoyle», «michael»;
  - Stivius: «dicerie», «assassini», «occhi», «gargoyle».

  Restano come sono le risposte che raccontano il passato senza smentire la reazione (Yorl «loro», Trenton «strano», «notte», «grido»). La variante «gargoyle» di Stivius diceva «it was kneeling», ma «knee» risponde già «on their knees»: corretta in «they were kneeling» dopo l'interprete. **Nessuna delle 15 era nell'elenco deciso** (§5.0). La decisione del 9/10 sulle otto della F6.2 consiglia di tenerle: senza, il paese si contraddirebbe da una battuta all'altra.
- **Il karma** (D14 a). Il bit 2 di Dupre, Shamino e Iolo si rispegne a 50 (`A002_Dupre.u6s:16-17`, `A003_Shamino.u6s:18-19`, `A004_Iolo.u6s:16-17`), il bit 1 di Chuckles a 30 (`A010_Chuckles.u6s:15-16`). Provato a 50, 45, 40, 39, 30, 29, 19, 15 e 10 (§4.7).
- **Da sapere**, nessuna è un difetto:
  - Con Michael affrontato e il fantasma non ancora in pace, Marney a «michael» parla ancora di lui come nell'originale, mentre Yorl, Trenton e Stivius lo sanno assassino. È l'elenco deciso, perché R18 vuole la pace di Quenton; una variante sul bit 5 di Michael uscirebbe dallo schema.
  - Stivius al primo incontro, con R23, dice «Sì. Ok. Sì.» tre volte di fila. È il testo deciso; si può accorciare.

**Nel sito** (F6.3; materiale e prove in `f6/prove/f63/sito/LEGGIMI.txt`):

- `f6/prove/f62/sito/dati_f62.py` è esteso ai lotti R2 e R3; un `dati_f63.py` non c'è, perché due script che scrivono gli stessi tre file avrebbero un ordine. Legge l'elenco dei dialoghi della F6.2 e quello della F6.3, uniti: a parità di id vale l'ultimo, e `--elenco` ne accetta altri. Si ferma se un argomento, una riga di diario o un riassunto sono al «voi». Le fonti dei traguardi dicono la fase («F6.2», «F6.3», «F6.2 e F6.3»);
- `W:dati/reazioni.json` ha ora 33 reazioni in 32 voci. Le reazioni R3 sono in ordine di personaggio, l'impresa prima del karma, come nei listati (Dupre R24 e R27, Shamino R26 e R29, Iolo R25 e R28, Chuckles R33 e R30). Tre argomenti sono riscritti:
  - R24: «di Beh Lem, il gargoyle che viaggia con te», come R05 (la bozza diceva «del vostro compagno gargoyle», al «voi»);
  - R29: «delle bestie che evitano la compagnia»;
  - R18: «di suo padre, che ha trovato pace». Con la bozza gli Annali avrebbero detto che Marney ti ha parlato delle ultime parole del padre, mentre è l'Avatar a riferirgliele;
- nel catalogo entra «Skara Brae ricorda Quenton» (i sei bit del lotto R2, non segreto). La sua descrizione non dice più «quando non c'è più nulla da nascondere», che lasciava capire un segreto: ora è «Senti tutte le voci di Skara Brae sul vecchio Quenton, da sua figlia ai compaesani.». «Le malelingue» vale anche per R27-R30 (sei bit in tutto), «Un gargoyle a corte» anche per R24. Il catalogo passa da 123 a 124 traguardi; missioni e passi non cambiano (32 e 167);
- `W:dati/indizi.json` cambia solo nelle fonti: le righe del `.po` si sono spostate di 32 con le voci nuove, e l'indizio di `otto_rune` cita `A005_Lord_British.u6s:114-119`;
- l'album resta identico (300 coppie): i bit «già detto» nuovi sono fuori;
- il cronista per le reazioni non cambia: legge `reazioni.json`;
- le pagine non cambiano: Diario, Personaggi, Annali e Mappa leggono `reazioni.json` in modo generico (`col_f63.py`, 315 controlli su 315). Gli Annali dicono «Voci su di te: N su 32»; la nota del karma dice «(a 50 o più)» per i compagni e «(a 30 o più)» per Chuckles;
- il banco del cronista ha un gruppo F6.3 di 6 prove.

**Impegno**: R1 M, R2 S, R3 S, il sito S-M (`f6/reazioni.md:756-765`); il lotto R1 con il sito fa M-L, da 3 a 6 sessioni (§5). In tutto 6475 byte di dialoghi italiani (`f6/reazioni.md:93-98`); il lotto R1, misurato, ne ha aggiunti 4684, i lotti R2 e R3 5167 con le loro 15 varianti (§2.4). Lord British va collaudato in tutti i rami, perché è il dialogo che ogni partita apre per primo (`f6/reazioni.md:782-792`): fatto nella F6.2 (§4.6).

Decisioni: D12-D19.

### 3.4 Le piccole missioni nuove: i fili sciolti

**Come sono state trovate.** Tutti i 200 listati sono stati riletti, con i 22 modificati al loro posto (`f6/fili.md:40`). Non c'è un altro caso come la flag 7 di Quenton: l'unico bit scritto e mai letto da un dialogo è il 5 di Lord British, che legge il motore per la Sfera delle Lune (`f6/fili.md:42`). I fili veri sono richieste senza risposta, consegne mai verificate, persone che si cercano senza saperlo, un piano annunciato e mai smentito. Sono tutti solo dialoghi.

| Filo | Che cosa lascia a metà l'originale | Chiusura proposta | Karma | Impegno |
|---|---|---|---|---|
| **La colomba di Cove** (Lazeena e Artegal) | Lazeena canta del suo Artagel, partito per il Santuario della Compassione e mai tornato (`src/converse/A019_Lazeena.u6s:33-35`); lui è Artegal, ferito e senza nome in un letto di Cove, che dice solo lamenti (`src/converse/B024_Artegal.u6s:1-6`) | Artegal, sentito il nome di Lazeena, ha un attimo di lucidità; Lazeena, saputolo, canta una strofa di sollievo. Facoltativo: Sasha indica il letto | +5 | S |
| **Troppo tardi?** (il Fabbricante gargoyle) | non crede che l'Avatar farà nulla (`src/converse/B073_Goodscrafter.u6s:45-47`); l'Armaiolo dice che gli serve un viaggio alle catacombe dei tre principi | dopo le tre statue l'Avatar gli porta ciò che hanno insegnato, e lui torna al lavoro; tre righe facoltative degli altri gargoyle | +5 | S |
| **I fiori per Beyvin** (Manrel) | Manrel affida i fiori per la tomba e poi «spera» che siano arrivati (`src/converse/A040_Manrel.u6s:79-83`, `108-113`) | a Moonglow, città dell'Onestà, lo chiede: con la Runa dell'Onestà come prova ringrazia; con dei fiori nella compagnia non chiede e non punisce | +2 | S |
| **La carta di Nathaniel** (Sylaina) | gli zingari le rubarono il medaglione con un pezzo di carta nautica (`src/converse/B048_Sylaina.u6s:65-83`): è il pezzo 402 che Arturos vende all'Avatar | trovato il tesoro, l'Avatar glielo dice e, se vuole, le dà una parte dell'oro, pagata da lui | +5 per la verità; il dono senza karma | S |
| **Il demone del deserto** (de Hugh e Sin'Vraal), *nuovo* | de Hugh vuole un esercito per uccidere il «demone» Sin'Vraal (`src/converse/B058_de_Hugh.u6s:40-44`); Koranada manda l'Avatar a «osservare che cosa crede sia il coraggio» (`src/converse/B060_Koranada.u6s:54-58`) | chi ha conosciuto Sin'Vraal, un gargoyle fuggito dalla schiavitù, lo racconta a de Hugh; de Hugh rinuncia, e Koranada lo nota | +2 | S |
| **Le due sorelle** (Karina e Penumbra) | Karina chiede notizie della sorella e crede a qualunque sì (`src/converse/B035_Karina.u6s:90-101`) | Penumbra manda un saluto; Karina distingue chi l'ha incontrata davvero | +2; −2 a ogni bugia | S |

Le schede intere, con chiavi, bit e testi di esempio, sono in `f6/fili.md:75-239`. Le precisazioni, con le correzioni della revisione:

- **Artegal parla** (prova P-F1). I feriti di Cove hanno lo stato «non addormentato» e il lavoro «immobile», e il gioco li fa parlare. Sullo schermo però il nome di Artegal non compare mai, «persona che dorme», perché nessun listato gli accende il bit 0: la chiusura lo accende (`f6/fili.md:62-69`). **Artegal non ha la febbre**: è «a heavily scarred man with a look of agony» e si lamenta del dolore (`src/converse/B024_Artegal.u6s:3`, `5`, `18`); il febbricitante è Gilron, «a feverish looking warrior» (`src/converse/B023_Gilron.u6s:3`). Nelle bozze di Artegal, Lazeena e Sasha la febbre diventa il dolore e le ferite («Poi il dolore se lo riprende»). La strofa di Lazeena perde anche la «È» maiuscola, che il font non ha: «Vive! A Cove giace, dal dolore piegato, / ma un mattino alla sua Colomba sarà ridato.» (EN «He lives! In Cove he lies, by his wounds laid low, / yet home to his Dove he'll come, this I know.»). I «…» delle bozze diventano «...», o `qa.py` li rifiuta (`f6/critica_fedelta.md:94-100`, `219-229`).
- **I fiori di Manrel.** Il dialogo non sa dove sono stati posati i fiori. La Runa dell'Onestà, che sta fra le ossa di Beyvin, prova che nella tomba si è stati; senza la runa Manrel dice soltanto «lo spero», senza karma (`f6/fili.md:135-141`). È la D22. **La revisione toglie la penalità.** La bozza, con dei fiori nella compagnia, faceva dire a Manrel «e quelli che cosa sono?» e toglieva 5 di karma a ogni risposta. Ma il suo mazzo è un oggetto 139 qualunque, creato con qualità 0 (`src/converse/A040_Manrel.u6s:111`), e sulla mappa ce ne sono altri 29: 25 in superficie, fra cui due accanto alla Taverna del Cinghiale Blu di Britain (366,404 e 370,404), e quattro nei sotterranei, uno proprio davanti alla porta della cripta, a 220,151,2 (`W:dati/oggetti_0.json`, `oggetti_2.json`-`oggetti_4.json`). `OBJINPARTY` non li distingue, e in ScummVM ignora anche la qualità (`N:core/converse_interpret.cpp:1077`). Chi posa i fiori sulla tomba e raccoglie quelli davanti alla porta direbbe il vero e verrebbe punito, nella città dell'Onestà. Con dei fiori nella compagnia Manrel dice soltanto: «Vedo che avete ancora dei fiori con voi. Lasciateli sulla sua tomba quando potete: è tutto ciò che vi chiedo.» (EN in `f6/critica_fedelta.md:163`). Gli altri tre rami restano. **Gli indizi** della piccola missione non nominano la runa né la cripta prima del passo `runa_onesta/runa`, altrimenti svelano dove sta la runa: «portategli una prova di essere stati nella tomba di Beyvin», e il resto solo con lo spoiler a «Tutto».
- **Sylaina** ha un corteggiatore, il trovatore Sionnach, e la sua battuta ne tiene conto. Il medaglione non esiste come oggetto, quindi non si restituisce. Il tesoro si riconosce come nel catalogo: la tavola d'argento 389, il mantello 81 o il bit 4 di Homer (`f6/fili.md:156-164`). *Nella F6.4 il mantello 81 nella compagnia non conta: ce ne sono altri due nel mondo, e con uno di quelli la battuta svelerebbe il tesoro di Hawkins a chi non l'ha trovato. Valgono la tavola 389 o il bit 4 di Homer, come nei passi del catalogo. È una scelta da approvare (sotto, «Com'è stata fatta la F6.4»).*
- **Il demone del deserto** non inventa nulla: Sin'Vraal, le formiche, il perdono di Lord British e la lezione di Koranada sono tutti di Origin. de Hugh cambia solo parere (`f6/fili.md:176-191`). La narrazione perde l'inciso sul pirata «trascinato via dalle formiche»: la condizione è il solo bit 0 di Sin'Vraal, che si accende chiedendogli il nome (`src/converse/B042_Sin_Vraal.u6s:10-13`), mentre del pirata parla solo alla parola «pira» (`:89-93`). Le formiche le nomina già de Hugh (`src/converse/B058_de_Hugh.u6s:44`).
- **Le due sorelle.** Karina è una zingara, e gli zingari cambiano città col giorno della settimana: Yew, Trinsic, Britain (`W:dati/personaggi.json`, voce 134). Gli indizi lo dicono, e il sito deve già scegliere l'agenda col giorno (§3.8, F6.0).

**Di riserva**: l'aeronauta di Minoc. Selganor riconosce i progetti della mongolfiera, presi dalle ossa sotto il castello di Sutek, e lo dice a Isabella. Ogni pezzo è di Origin, ma nessuno chiede nulla all'Avatar (`f6/fili.md:218-239`).

**Le sette minori** (secondo scudo di Gherick, le «verità» su Captain John, i guanti di Nan, il «mu» di Kenneth, la paperella, i flippits, la torta di Dorin) sono colore o scelte volute di Origin: la ricerca consiglia di lasciarle (`f6/fili.md:245-253`). **Il fuoco fatuo** non è un filo sciolto: lo scambio avviene una volta sola, e le pepite sono la battuta di Origin sull'avidità (`f6/fili.md:257-266`).

**Karma e lunghezze.** +5 per Lazeena, il Fabbricante e Sylaina; +2 per Manrel, de Hugh e Karina; 21 punti, una volta sola. L'unica penalità nuova è −2 a ogni bugia a Karina, dove la prova è affidabile: il bit 0 di Penumbra si accende al primo colloquio (`mod/converse/A041_Penumbra.u6s:18`). Il listato più lungo toccato è l'Armaiolo gargoyle, a circa 5100 byte (`f6/fili.md:334-345`). *Dopo la F6.4: il `SETF` del bit 0 di Penumbra è a `A041_Penumbra.u6s:21`; l'Armaiolo misura 5152 byte (§2.4).*

**Nel portale** (`f6/fili.md:349-352`): ogni filo diventa una piccola missione secondaria del catalogo, dall'ordine 115, con due o tre passi e gli indizi; un solo traguardo, «Fili ricuciti», per chi li chiude tutti.

**Note per i registri** (`f6/fili.md:356-363`): le chiavi `relt,rent` di Horance non sono refusi, come dice `traduzione/bug_originali.md:61`, ma un indizio voluto; le statue accendono il bit 0 anche al congedo; il corteggiamento di Sylaina può entrare nella scheda dei Personaggi.

**Impegno L**, da 5 a 8 sessioni con l'obolo del §3.5. La ricerca diceva M (`f6/fili.md:425`), ma sei fili S più l'obolo, e forse la carità, fanno almeno sette sessioni con la scala delle Note per la lettura; una build e un collaudo comuni fanno risparmiare forse una o due sessioni, non di più (`f6/critica_fattibilita.md:377-391`).

**Com'è stata fatta la F6.4, e che cosa è cambiato rispetto alla scheda** (9/10/2026). Due agenti, ciascuno con la sua metà: `f6/prove/f64/dialoghi-a/` (la colomba, «Troppo tardi?», l'obolo) e `f6/prove/f64/dialoghi-b/` (Manrel, Sylaina, de Hugh e Koranada, le due sorelle, Lenora e Boskin). Ogni listato spiega le sue modifiche nel commento in testa. Gli elenchi definitivi, con condizioni, bit, karma, chiavi, battute inglesi e italiane e fonti, sono `f6/prove/f64/dialoghi-a/elenco.json` e `f6/prove/f64/dialoghi-b/elenco.json`.

- **I listati** sono 16. Tredici sono nuovi in `mod/`, copiati da `src/`: Lazeena (A019), Artegal (B024), Sasha (B027), il Fabbricante (B073), il Guaritore (B074), l'Armaiolo (B075), il Cuoco (B076), Heftimus (A047), Manrel (A040), Sylaina (B048), de Hugh (B058), Koranada (B060) e Karina (B035). Tre sono ripresi da `mod/`: Penumbra (A041) della F5.7, Lenora (A059) e Boskin (A060) della F6.2. I listati di `mod/` passano da 48 a 61. I fili sono innestati sui listati di oggi, non sulle bozze di `f6/prove/fili/`, con le correzioni della revisione (§8.1, rilievi M2 e M3).
- **La colomba di Cove.** Artegal, alle parole nuove «laze,dove» (it. «laze,colo,dove», `B024_Artegal.u6s:21`), ha un attimo di lucidità e accende i bit 0 e 1 (`:45-46`); le volte dopo un mormorio (`:34`). Lazeena, alla sua chiave «arta» (it. «arte,arta», `A019_Lazeena.u6s:56`) e col bit 1 di Artegal (`:62`), sente il racconto e canta la strofa della revisione; +5 e il bit 1, una volta (`L100`, `:112-121`); poi una riga dopo (`L101`). Sasha, facoltativa, alle parole nuove «arta,arte,laze» (`B027_Sasha.u6s:72`) indica l'uomo coperto di cicatrici. Cambia rispetto alla scheda: Artegal dice il proprio nome («Tell her Artegal lives»; la bozza «Tell her I live»), perché il bit 0, il nome sullo schermo, abbia una ragione nel testo; Sasha risponde anche ad «arta», perché nella canzone inglese il nome è Artagel; la riga di Lazeena dopo la strofa è in rima, come tutto ciò che dice.
- **Troppo tardi?** Con i bit 0 delle tre statue (`B073_Goodscrafter.u6s:64`, `:97`), alle parole nuove «cont,pass,dili,prin» (`:59`) o a «suff,no,help» (`:91`) l'Avatar racconta, e il Fabbricante torna al lavoro: +5 e il bit 1, una volta (`L101`, `:156-167`). Senza le statue le parole nuove rispondono come «*». Dopo la chiusura cambiano il saluto (`:40`) e sei risposte che la smentirebbero: «tardi» (`:74`), «lutto» (`:83`), «nome» (`:106`), «lavoro» (`:117`), «addio» (`:138`) e «*» (`:148`). Il contorno, facoltativo, legge il bit 1: il Guaritore, l'Armaiolo e il Cuoco alla parola «good» (it. «arti,good») una riga ciascuno; l'Armaiolo anche a «dish» e «appr», il Guaritore a «fami». **Le nove varianti dopo la chiusura** (sei del Fabbricante, due dell'Armaiolo, una del Guaritore) non erano nell'elenco deciso, come quelle delle reazioni.
- **I fiori per Beyvin** (D22 a). Col bit 7 (i fiori affidati), «fiori» e il ramo della cripta portano a `L002` (`A040_Manrel.u6s:129`): col bit 1 un grazie; con dei fiori (139, qualunque) nella compagnia nessuna domanda e nessuna penalità (`:134`); senza fiori la riga originale «Spero che abbiate avuto modo di portare i fiori.» apre la domanda; al «sì» con la Runa dell'Onestà nella compagnia (`:149`) +2 e il bit 1, una volta (`:153-154`); senza runa «Lo spero.», senza karma; al «no» la consegna ripetuta. Il dialogo non nomina mai la runa.
- **La carta di Nathaniel** (D24 a). Il tesoro conta come trovato con la tavola d'argento 389 nella compagnia o col bit 4 di Homer (`B048_Sylaina.u6s:102`, `:112`). A «pirata/mappa/carta», dopo la risposta di sempre, o alla parola nuova «trea,teso» (it. «teso,trea»): la verità, con Sionnach nella battuta, +5 e il bit 1, una volta (`L009`, `:132-140`); poi il dono, quanto si vuole, pagato dall'Avatar come l'obolo, senza karma (`L010-L011`). A «tesoro» il dono si rifà anche dopo. **Il mantello 81 non conta**, diversamente da `f6/fili.md:162` e dalla scheda qui sopra: ce ne sono altri due nel mondo, in un cassettone a nord di Yew (233,131,0) e su un cadavere a 180,211,4 (`W:dati/oggetti_0.json`, `oggetti_4.json`), e con uno di quelli la battuta svelerebbe il tesoro e darebbe +5, contro la regola 5 del §2.2. Per rimetterlo basta aggiungere `d3:81 d3:0 OBJINPARTY d4:32769 NE LOR` alle due condizioni.
- **Il demone del deserto** (D21 a). A «demone/uccidere/Sin'Vraal» (`B058_de_Hugh.u6s:55`), dopo la risposta di sempre, col solo bit 0 di Sin'Vraal (`:62`): la narrazione senza il pirata e le formiche, la rinuncia, +2 e il bit 1, una volta (`:125-126`); poi «esercito» e «demone» dicono la rinuncia. Koranada, a «coraggio/valore» col bit 1 di de Hugh, nota il cambiamento (`B060_Koranada.u6s:58-61`). **Da sapere**: la narrazione dice che Sin'Vraal non sa volare ed era schiavo, ma la condizione è il solo nome; l'Avatar può non averlo sentito da lui, che lo dice a «libero» e «gente» (`src/converse/B042_Sin_Vraal.u6s:19-35`).
- **Le due sorelle** (D23 a). Penumbra, alla parola nuova «kari,sist» (it. «kari,sore,sist», `A041_Penumbra.u6s:79`), manda il saluto e accende il bit 4 (`:82`). Karina, al «sì» di «Avete sue notizie?», ha tre `IF` in fila: col bit 4 di Penumbra e il proprio bit 1 spento il saluto, +2 e il bit 1 (`B035_Karina.u6s:109-114`); col solo bit 0 di Penumbra la risposta di sempre (`:117`); senza, «Voi non l'avete nemmeno incontrata, vero?» e −2 a ogni bugia (`:122`).
- **L'obolo** (D28 a): al §3.5.
- **Lenora e Boskin** (decisione del 9/10/2026, §7). Dopo R13 Lenora a «liberare» sa la runa ritrovata (`A059_Lenora.u6s:81-84`), senza «Meglio che resti perduta». Dopo R14 Boskin a «bugia» confessa come prima e poi non offre più il patto (`A060_Boskin.u6s:84-94`), e ad «andare» non ha più niente da barattare (`:102-110`): niente `L002` né `L003`, quindi niente −5 di karma né bit 1, e il nascondiglio non è ridetto. Con queste varianti R13 e R14 si sono spostate di due e tre righe (§2.3).
- **Le voci del `.po`** sono 68 nuove (33 del primo agente, 35 del secondo), nessuna tolta. Il primo ha scritto con `po_f64a.py`, che ricopia tali e quali le voci dei listati dell'altro; il secondo con `po_f64b.py`, che rifà solo i blocchi dei suoi otto listati; sempre sotto `flock traduzione/.dialoghi.lock`, e un controllo finale ha riletto il catalogo comune byte per byte. Una traduzione vecchia è cambiata dopo il collaudo: «Quanto le date?» di Penumbra, come quella nuova di Sylaina, ora dice «Quanto oro le date?» (`traduzione/dialoghi.po:10645`, `41150`; §4.8, difetto 3). Quattro voci hanno cambiato solo il commento «risposta a». `qa.py`: 0 errori e i 13 avvisi di prima.
- **Testo nostro**: le battute di Heftimus e la riga «dopo» del Fabbricante (la ricerca dava solo «He bites a coin...»). Manrel, Penumbra e Karina parlano in inglese col «you» di Origin; la frase della critica «I see thou carriest flowers still...» è resa «I see you still have flowers with you...», l'italiano è quello deciso. Boskin resta nel suo romanesco leggero.

**Nel sito** (F6.4; materiale e prove in `f6/prove/f64/sito/LEGGIMI.txt` e `f6/prove/f64/fix-sito/LEGGIMI.txt`):

- `f6/prove/f64/sito/dati_f64.py` è nuovo, e scrive solo `W:dati/catalogo.json` e `W:dati/indizi.json`. Legge i listati della build (`mod/converse` se c'è, se no `src/converse`), il `.po`, `personaggi.json` e `luoghi.json`; una missione entra solo se i listati accendono tutti i suoi bit. Le fonti citano i `SETF` col karma del blocco, le righe `KEYWORDS` che ci portano e le righe del `.po`; le parole italiane che un indizio fa scrivere devono rispondere alle chiavi del `.po`, o si ferma. Si rilancia con `dati_f61.py` e `dati_f62.py` in qualunque ordine (il banco lo prova su tre ordini);
- il catalogo ha le sei missioni secondarie, ordini 115-120: «La Colomba di Cove», «Troppo tardi?», «I fiori per Beyvin», «La carta di Nathaniel», «Il demone del deserto», «Le due sorelle»; 17 passi, ognuno con `stato_di` (§2.3). I passi `colomba_di_cove/lazeena` e `due_sorelle/karina` valgono col bit 0 **oppure** col bit 1, perché la chiusura non chiede il nome (§4.8, difetto 1); il tesoro di Sylaina vale con la tavola 389 oppure il bit 4 di Homer, come il listato. Due traguardi, non segreti: «Fili ricuciti» (i sei bit che chiudono) e «Un cuore grande» (il bit 1 di Heftimus). Da 32 a 38 missioni (20 secondarie), da 167 a 184 passi, da 124 a 126 traguardi del catalogo;
- `W:dati/indizi.json` ha 17 indizi nuovi a tre livelli, subito prima di quelli della F6.1 (184 in tutto). Il vago non nomina persone; Manrel non nomina la runa né la cripta prima dell'esplicito; Karina ha la settimana degli zingari con la regola delle agende del sito, e in ScummVM sta sempre a Britain finché la F6.7 non segue il giorno. Il luogo di «Le due sorelle» è «Fra gli zingari», senza Moonglow, dove sta la sorella; il posto dell'indizio di Artegal non nomina Artegal, perché il chiaro lo tace (§4.8, difetti 4 e 5);
- `W:dati/reazioni.json` cambia solo nelle fonti di R13 e R14, spostate dalle varianti, e nel catalogo la fonte di «Sulla bocca di tutti», per lo stesso motivo;
- l'album ha 310 coppie (§2.2, regola 16); la presentazione dell'artigiano è quella di sempre;
- il cronista e le pagine non cambiano: le condizioni nuove sono `flag`, `tutte`, `una` e `oggetto`, che il cronista conosce già. Il banco del cronista ha un gruppo F6.4 di 11 prove e l'opzione `--prima-f64`.

Decisioni: D20-D27.

### 3.5 Il gesto della virtù (proposta 31, riprogettata) — l'obolo, fatto nella F6.4

**Da dove viene.** La critica ha scartato i «prezzi della virtù»: la soglia di 80 si raggiunge all'inizio, la divisione intera deforma lo sconto, e si toccherebbero decine di listati. Restava l'idea di un gesto una tantum, o di un effetto sotto 20 (`critica_meccaniche.md:382-400`). Nella F5 l'utente l'ha lasciata da confermare, senza una raccomandazione (`mappa/studio/PROGETTO_F5.md:1182`).

**Che cosa fa già il gioco** (`f6/motore.md:389-403`):

- i guaritori curano gratis chi non può pagare se il karma è almeno 40, e sotto lo respingono;
- Ybarra, l'affamato di Shame, dà +1 di karma per ogni pasto condiviso, senza limite;
- Heftimus, a Jhelom, è l'unico mendicante del gioco. A ogni incontro chiede un dobloncino e prende dall'Avatar la somma che si vuole, ma **non dà karma** (`src/converse/A047_Heftimus.u6s:3-28`). In Ultima IV dare ai mendicanti era la via della Compassione.

**Le tre forme** (`f6/motore.md:409-459`):

- **A. L'obolo** (consigliata). La prima volta che si danno a Heftimus almeno 10 monete: una battuta nuova e +2 di karma. Usa il bit 1 di Heftimus, libero. Le volte dopo l'obolo resta un gesto senza karma, come nell'originale. Un solo listato, nessuna parola chiave nuova, S. La ricerca aggiungeva in cambio la notizia del pezzo di mappa gratis; la revisione la toglie. Quella notizia costa 20 monete, o 10 contrattando (`src/converse/A047_Heftimus.u6s:63`, `101`): chi desse 10 monete di elemosina avrebbe la stessa merce allo stesso prezzo, più 2 di karma. Il gesto diventerebbe uno sconto, mentre in Ultima IV l'elemosina premiava solo la virtù, e anche in Ultima VI Heftimus ringrazia e basta (`:25-27`; `f6/critica_fedelta.md:165-171`).
- **B. La carità del fornaio**, in più ad A. Cullen, a Britain, città della Compassione, regala una volta una pagnotta a chi non ha di che pagare, se il karma è almeno 40, come fanno i guaritori. Usa il bit 2 di Cullen. Si vede di rado. S.
- **C. Sotto 20**: frasi di pochi personaggi, senza bloccare merci o cure. È già il ramo «karma basso» delle reazioni (R06, R30): non è un lavoro a parte.

Il dono di Whitsaber o di Ariana dopo la 22, che la critica suggeriva, sarebbe un doppione del karma delle rune restituite (`f6/motore.md:455-457`).

**Coerenza con i fili.** Con A la regola diventa: dà karma solo l'elemosina a chi ne ha bisogno, una volta; gli altri doni restano gesti. Così il dono a Sylaina resta senza karma (D24).

**Nel sito**: l'indizio del pezzo di Heftimus e il listino delle botteghe non cambiano; un traguardo facoltativo, «Un cuore grande» (flag 47, bit 1; `f6/motore.md:425-427`).

**Com'è stato fatto** (F6.4, 9/10/2026; D28 a, senza la carità di Cullen). La forma A, in `mod/converse/A047_Heftimus.u6s`. La prima volta che si danno almeno 10 monete, e col bit 1 spento (`:39`), dopo il grazie dell'originale Heftimus morde una moneta e dice «Ye've a big heart, matey.»: +2 e il bit 1, una volta (`:44-45`). Le volte dopo, solo il grazie. La notizia del pezzo di mappa non è regalata: costa ancora 20 monete, o 10 contrattando. Le due battute sono testo nostro, perché la ricerca dava solo «He bites a coin and looks at you a long while...». Nel catalogo il traguardo «Un cuore grande», nella categoria delle virtù e non segreto. Provato con l'interprete (9 monete niente, 10 +2, 50 la seconda volta niente) e nel gioco (5, 10, di nuovo 10: karma 81 → 83 una volta, flag 47 a 0x02; §4.8). Cullen non è toccato.

Decisione: D28.

### 3.6 Iolo canta le gesta al bivacco — fatto nella F6.7

**Il punto del motore** (`f6/motore.md:268-283`). Al bivacco ScummVM scrive «A tavola!», cerca nella compagnia il primo musicista e stampa «%s suona una melodia.» (`N:core/timed_event.cpp:924-934`; `traduzione/scummvm.po:1508-1509`). I musicisti che possono stare nella compagnia sono tre: Iolo, Gwenno e Leodon. L'originale stampa «fa musica.», una riga fissa. Un bivacco di 8 ore dura circa 6 secondi.

**Chi sa le imprese.** Il registro degli eventi del motore non conosce i nomi dei luoghi né le missioni; il diario nel gioco è prosa già spezzata a 17 colonne. Solo il cronista sa tutto: luoghi, personaggi, passi di missione, traguardi, oggetti chiave, portali (`f6/motore.md:287-294`).

**La proposta**: il cronista compone una strofa, il motore la canta.

- Il cronista la scrive in `privato/canto_bivacco.txt`, con lo stesso contratto del diario: al più 17 caratteri per riga, quanti ne tiene la pergamena (`mappa/studio/TELEMETRIA.md:468`). Una prima riga nascosta dice il numero della strofa e il tempo di gioco, così il motore non canta una strofa «dal futuro» dopo un caricamento (`f6/motore.md:298-319`).
- Il motore la stampa dopo i pasti e subito prima del sonno, con «Iolo canta:» (o Gwenno, o Leodon): così resta sullo schermo per tutto il sonno e non scorre via con i messaggi dei pasti (`f6/motore.md:323-328`). Il registro segna la strofa come cantata, e il cronista la scrive nella Cronaca.
- Le regole proposte (`f6/motore.md:332-345`):
  - una strofa per bivacco, da 2 a 4 versi brevi;
  - al più due imprese dall'ultimo bivacco, scelte per importanza, mai ripetute;
  - senza imprese nuove, la riga di sempre;
  - niente spoiler: si canta solo ciò che è già nella Cronaca;
  - il tono di un bardo allegro; le sconfitte si tacciono.

  I modelli sono una trentina, scritti a mano in italiano nel cronista: testo nostro, non di Origin.
- Le righe di diario delle reazioni (§3.3) sono gesta già pronte da cantare.

Un esempio di bozza, nella forma corretta dalla revisione (`f6/motore.md:349-354`; `f6/critica_fedelta.md:231-242`):

```
Iolo canta:            Gwenno canta:
Ecco Trinsic,          All'Avatar ora
Città dell'Onore:      sorride la Runa
l'Avatar sorride.      dell'Onore.
```

La bozza della ricerca diceva «la città d'Onore» e «la Runa d'Onore», che il glossario non conosce (`traduzione/glossario.md:73`; la traduzione dice «la Città dell'Onore», `traduzione/dialoghi.po:20193`), e «Giunti a Trinsic» con soggetto l'Avatar, al singolare; il singolare «Giunto» fisserebbe però il genere. I modelli sono testo nostro che il cronista ripeterà centinaia di volte: valgono le regole del §2.2 (regola 10), e se un nome del glossario non entra nei 17 caratteri si spezza il verso, non il nome.

**Comodità** `canto_bardo` («Il bardo canta le gesta:»), spenta nella purista, perché cambia una riga di gioco; per chi è già in purista nasce spenta (D51). La strofa entra nel Diario con un tipo d'evento nuovo, `canto`, da aggiungere alla tabella `TIPI` di `W:assets/diario.js:20-31`. **Impegno M**: cronista S-M, motore S, collaudo. **Rischio basso-medio**: senza file, o con un file vecchio, resta la riga di sempre (`f6/motore.md:376-381`).

**Fatto nella F6.7** (il cronista il 9/10/2026, il motore e le correzioni il 14/10/2026; le prove al §4.11, lo stato al §5.0). Che cosa è cambiato rispetto a quanto scritto qui sopra:

- **Il cronista** (`mappa/cronista.py`, classe `CantoBivacco`; il contratto col motore è `mappa/studio/TELEMETRIA.md` §10). Le imprese sono le righe del diario dopo l'ultima riga `canto`, delle ultime 24 ore di gioco e non più avanti dell'ultimo stato (dopo un caricamento il ramo abbandonato resta nel futuro), più le battaglie vinte. Si tacciono le righe «già compiuto», le sconfitte e le colpe, i traguardi di carriera, di sconfitta e quelli sui contatori del diario, i gargoyle, chi non attacca e un nemico solo e debole; il bardo non canta di sé. Due imprese che parlano della stessa cosa (lo stesso personaggio, oggetto, passo, luogo, livello, grado o mezzo) sono una sola, e ciò che è già cantato non torna. I modelli sono 49 distici in 15 tipi e sei gruppi di ritornelli, testo nostro secondo il glossario: due imprese fanno una quartina con la rima al secondo e al quarto verso, una sola un distico e un ritornello; una parola più lunga di una riga si spezza in sillaba. La strofa va in `privato/canto_bivacco.txt` (al più 8 righe di 17 caratteri) e, al bivacco, nella Cronaca come riga `canto`; il Diario del sito ha il tipo `canto`, col filtro «Canti» e il liuto (`W:assets/diario.js`).
- **Il motore** (`N:misc/bard_song.cpp`, nuovo; `N:core/timed_event.cpp:800-805`, `930-945`). Il bardo canta **dopo** la riga di chi monta di guardia, non prima del sonno come diceva la proposta: la pergamena mostra 9 righe sopra il cursore, e prima della guardia già una strofa di 5 righe avrebbe perso «Iolo canta:» e il primo verso. Il bardo è quello del cronista, Iolo prima di tutti, che suona anche la melodia dei pasti (Nuvie faceva suonare il primo musicista della compagnia). Il file si legge al bivacco e non si aggiusta: se non torna, se viene dal futuro o da più di 24 ore, o se è già stato cantato in questa sessione del motore, il bivacco è quello di sempre. `vivo.json` dice `canto` e `cantore`, e il cronista scrive la riga della Cronaca.
- **La comodità** `canto_bardo` («Il bardo canta le gesta:», la decima del menu), spenta nella purista e per chi è già in purista (D51). I testi «Il bardo canta le gesta:» (`gui`) e «%s canta:» (`motore`) sono in `traduzione/scummvm_extra.po`.
- **Restano**, piccole: la tessera del liuto (697) del tipo `canto` sta nel foglio delle icone solo perché la usa un traguardo, e per renderla fissa va aggiunta a `ICONE['diario']` di `mappa/strumenti/estrai_grafica.py`; nel diario in gioco le virgolette dei titoli dentro la riga del canto si annidano («"Di "La missione / dell'Avatar"…»), solo estetica; il campo facoltativo `canto` dell'evento `riposo` non è scritto.

Decisioni: D29, D30.

### 3.7 I difetti dell'originale trovati dalle ricerche

Quattro difetti si correggono nella mod; altri vanno solo registrati.

**1. Le consegne che nell'originale non prendono l'oggetto da una borsa** (`f6/missioni.md:247-254`). È lo stesso difetto della runa (§3.2), ma nell'originale: il dialogo cerca l'oggetto in tutta la compagnia, lo «prende» dal portatore con `GIVE` e dà il premio. Nell'originale, se l'oggetto sta in una borsa, il premio arriva e l'oggetto resta. Sono cinque, e **l'8/10/2026 sono state provate tutte**, due volte ciascuna, con l'oggetto nella borsa di Dupre:

| Chi | Oggetto | Premio | Listato | Nell'originale, con l'oggetto in una borsa |
|---|---|---|---|---|
| Sandy | l'uovo di drago | il passo della torta (bit 2) | `mod/converse/A075_Sandy.u6s:27` | bit 2 acceso, l'uovo resta nella borsa |
| Ephemerides | la lente | la promessa di farne la copia concava (bit 7) | `mod/converse/A035_Ephemerides.u6s:145-146` | bit 7 acceso, la lente resta nella borsa |
| Pridgarm | la chiave della cella (64, qualità 11) | +7 di karma | `src/converse/A061_Pridgarm.u6s:26` | karma 81→88, bit 2 spento, la chiave resta nella borsa |
| Homer | il mantello di tempesta | +10 di karma | `src/converse/B017_Homer.u6s:185` | karma 81→91, il mantello resta nella borsa |
| Morchella | lo scudo del Serpente | il pezzo di mappa 405 | `src/converse/B057_Morchella.u6s:90-92` | il pezzo di mappa passa a Dupre, lo scudo resta nella borsa e si può consegnare altrove |

**La forma della correzione** (D31 a, dalle prove A e A bis, §2.2 regola 2):
- Sandy, Ephemerides, Homer e Morchella consegnano oggetti con qualità 0. Si correggono con `DELETE` dal portatore, un controllo che l'oggetto sia sparito (`OBJINPARTY`, oppure `OBJCOUNT` prima e dopo se il mondo ne ha più copie) e il premio solo dopo. Dove il personaggio deve tenere l'oggetto, c'è anche un `NEW`. La consegna riesce;
- **Pridgarm** consegna la chiave 64 con qualità 11. In ScummVM `DELETE` e `OBJINPARTY` non guardano la qualità: con un'altra chiave 64 nella compagnia sparisce quella sbagliata, e il controllo trova ancora una chiave 64. Già oggi il `GIVE` originale in ScummVM toglie la prima chiave 64 del portatore (`N:core/converse_interpret.cpp:703-720`, `N:actors/actor.cpp:846`): *provato nella F6.1 col listato vero* (prove sg1 e sg2, `f6/prove/f61/rif-interprete/`; `rif-manuale/LEGGIMI.txt`, punto 2). Il `GIVE` dell'originale invece confronta la qualità, se le chiavi stanno fuori dalle borse (prove g1 e g2, §2.2 regola 2). La forma `DELETE` per Pridgarm vale solo con la correzione del motore della D52, decisa con la (a);
- **Shubin e Papà restano fuori** dalla D31: prendono già con `DELETE` dal portatore, che toglie l'oggetto dalla borsa. Per Shubin è provato col suo listato (A1). Per Papà vale per analogia: lo stesso codice, il pesce non si impila (`mod/converse/B044_Papa.u6s:124`). Si conferma nel collaudo della F6.5, con lo scenario `pesce_borsa_papa` del banco. *Nella F6.5 Papà è provato col pesce nella borsa di Iolo (l'Avatar riceve la 64/13; `f6/prove/f65/motore/LEGGIMI.txt` §3).*

D31, D52.

**Corretto nella F6.5** (9/10/2026, D31 a e D52 a). Ogni listato ha in testa un commento F6.5. Le righe sono quelle dei listati di oggi:

| Chi | Prima (togliere, controllare) | Il premio, solo se la consegna è riuscita | Se il controllo fallisce |
|---|---|---|---|
| Sandy, l'uovo 417 | `OBJCOUNT` del portatore, `DELETE` dal portatore, di nuovo `OBJCOUNT` (`mod/converse/A075_Sandy.u6s:39-41`) | `NEW` a Sandy e il bit 2 (`:45-46`) | la sua risposta del «no» (`:42`) |
| Ephemerides, la lente 396 | lo stesso (`mod/converse/A035_Ephemerides.u6s:157-159`) | `NEW` a lui e il bit 7 (`:163-164`): il `NEW` serve, perché a L003 ridà la lente col `GIVE` dal proprio zaino | la sua frase sulla spada di vetro (`:160`), la sola voce nuova del `.po` (la stessa frase con «\n\n» davanti) |
| Pridgarm, la chiave 64/11 | `DELETE` dal portatore, poi un nuovo `OBJINPARTY(64,11)`: la chiave è unica (`mod/converse/A061_Pridgarm.u6s:38-39`) | `NEW` a lui, «Obbligato», il bit 2 spento e +7 (`:40-43`) | le sue righe di `L005` (`:46-52`), dove arriva anche il ramo «dov'è?» con un `JUMP` (`:36`), senza `IF` annidati |
| Homer, il mantello 81 | `OBJCOUNT`, `DELETE`, `OBJCOUNT` (`mod/converse/B017_Homer.u6s:199-201`) | `NEW` a Homer, +10 e il bit 4 (`:205-207`) | «Non avete nessun mantello di tempesta da dargli.» (`:202`) |
| Morchella, lo scudo 16 | `OBJCOUNT`, `DELETE`, `OBJCOUNT` (`mod/converse/B057_Morchella.u6s:105-107`) | `NEW` a lei, il bit 7 e il pezzo di mappa 405 al portatore, come nell'originale (`:113-115`) | le sue righe per chi non ha lo scudo (`:108-111`) |

Le righe del fallimento sono tutte dell'originale, dello stesso personaggio: nessuna battuta nuova. Con la ScummVM di oggi non si raggiungono: `DELETE` prende l'oggetto dallo zaino, da una borsa, da una borsa dentro una borsa, e anche se è indossato o impugnato (§4.9). Col binario di ScummVM della F6.4 la riga di Pridgarm si raggiungeva: con la 64/13 nello zaino di Dupre e la 64/11 nella sua borsa, quel binario toglieva la 64/11 ma il controllo trovava ancora la 64/13, quindi niente premio e la chiave della cella persa (prova `s_prid_due_prima` di `f6/prove/f65/dialoghi-a/`). Per questo Pridgarm vuole la ScummVM della F6.5. Nella forma della correzione il personaggio si tiene l'oggetto, come col `GIVE` dell'originale. Sandy, come nell'originale, con un secondo uovo nella compagnia lo chiede di nuovo e se lo prende, senza premio, perché il bit 2 è già acceso.

**2. La resurrezione gratis a chi ha l'oro** (`f6/botteghe.md:336-344`). I sei guaritori chiedono «Volete fare un'offerta di 400 monete?» (`src/converse/A026_Tiberius.u6s:317`). Se chi porta il corpo ha 400 monete (350 da Stephanie), saltano alla resurrezione **senza togliere niente**; solo chi non le ha paga, con la colletta di tutta la compagnia (`src/converse/A026_Tiberius.u6s:321-325`, `386-394`). In ScummVM vale dal codice: il listato salta senza `DELETE`, e `RESURRECT` non tocca l'oro (`N:core/converse_interpret.cpp:744-770`).

**Provata nell'originale l'8/10/2026 (P-B5): è gratis anche lì.** Shamino è fatto morire davvero e il suo corpo sta nella borsa di Dupre:
- con 400 monete al portatore, sciolte o nella borsa, Tiberius resuscita e l'oro resta tutto (B1, B4);
- basta anche l'oro **dentro il corpo**: con 30 monete al portatore e 400 nel corpo, la resurrezione è gratis e le monete tornano al risorto (B5);
- con meno di 400 al portatore, la colletta toglie 400 monete esatte, membro per membro, anche dalle borse (B2). Ma se nel corpo c'è oro, la colletta prende anche quello: in parte paga il morto (d3 e d4);
- con meno di 400 in tutta la compagnia: «Siete a corto di 355 monete», e nulla cambia (B3).

Il `RESURRECT` dell'originale non tocca l'oro, e toglie il corpo anche da una borsa (B1). **La D32 serve.**

C'è una conseguenza che decide la forma. `DELETE` dal portatore prende le pile d'oro nell'ordine dell'inventario, scendendo nei contenitori. Il corpo raccolto con G va in testa all'inventario (prova sd5; `N:core/obj_manager.cpp:1923`). Quindi, nel caso normale, togliere le 400 monete al portatore prima di `RESURRECT` fa pagare **per primo il morto**, con l'oro che ha nel corpo. Contare l'oro prima e dopo non lo evita: `OBJCOUNT` conta anche l'oro del corpo. La correzione resta quella decisa (D32 a: 400 monete tolte al portatore prima della resurrezione, nei sei listati), con questo effetto, oppure si paga dopo `RESURRECT`. La scelta era la D53, e vale per i due rami insieme, perché la colletta dell'originale fa già pagare il morto: *decisa con la (a)*, si paga prima di `RESURRECT`. D32, D53.

**Corretto nella F6.5** (9/10/2026, D32 a e D53 a). Nei sei guaritori il «sì» all'offerta faceva `IF 0 VAR d3:88 OBJCOUNT d4:400 LT EVAL`, poi la colletta (`L018`) se le monete non bastavano, altrimenti il salto a `RESURRECT` (`L021`). Ora nel ramo di chi le ha, prima del salto, c'è `DELETE 0 VAR EVAL d3:88 EVAL d3:0 EVAL d4:400 EVAL` (`d4:350` per Stephanie), la stessa istruzione provata nella F6.0b (prova d1). La colletta non cambia. Nessun testo nuovo: come nelle cure a pagamento dell'originale, l'oro si toglie senza una riga che lo dica. Controllo, `DELETE` e `RESURRECT` stanno a `mod/converse/A026_Tiberius.u6s:357`, `360`, `431` (sul mod della F6.1), `A037_Dargoth.u6s:303`, `306`, `377`, `A065_Tara.u6s:337`, `340`, `409`, `A081_Tobatha.u6s:351`, `354`, `425` (sul mod della F5.7), `A087_Dezana.u6s:380`, `383`, `452` e `B049_Stephanie.u6s:349`, `352`, `421`. `OBJCOUNT` e `DELETE` guardano gli stessi posti, cioè lo zaino, le borse anche annidate e l'oro dentro il corpo (`N:actors/actor.cpp:729-741`, `746-764` e `839-859`, `N:core/obj.cpp:248-276` e `278-307`). Quindi, quando il controllo conta il prezzo, `DELETE` toglie esattamente il prezzo. Provato (§4.9): paga per primo l'oro del corpo quando il corpo viene prima nell'inventario, e l'oro del vivo quando la sua borsa viene prima; in tutti i casi la compagnia paga 400 monete esatte (350 da Stephanie).

**3. Charlotte compra la lana solo dall'Avatar** (`f6/botteghe.md:345-347`). Il ciclo che cerca la lana nella compagnia guarda il primo membro e non torna mai indietro (`src/converse/A095_Charlotte.u6s:132-152`): se la lana la porta un compagno, «non vedo lana!». Chiude il «da confermare» di `traduzione/bug_originali.md:145`. D33. *Corretto nella F6.5* (D33 a): l'etichetta `L015` sta sull'`IF` che guarda il membro (`mod/converse/A095_Charlotte.u6s:148-149`), e dopo il passo al membro seguente `IF 0 VAR 23 VAR LE` torna lì finché ci sono membri da guardare (`:159-160`), come il ciclo `L010` della stoffa. Nessun testo nuovo. Provato: la lana di un compagno, dell'ultimo membro, in una borsa; con più venditori l'elenco «Chi di voi?» e la scelta; le 10 monete a chi vende. Nell'originale `HASOBJ` trova la lana anche nella borsa di Dupre (§4.9).

**4. Mortude senza nome.** Nessun listato accende il bit 0 di Mortude e di Finn, quindi il nome non compare mai (`traduzione/bug_originali.md:144`). Per Mortude la correzione è una riga alla chiave del nome, dove lui si presenta («Mortude the Ropemaker», `src/converse/B002_Mortude.u6s:14-16`), nella stessa build dei fili (`f6/fili.md:360`). **Finn no**: alla chiave del nome risponde «Sono Lord British. Ma non ditelo a nessuno» (`src/converse/B064_Finn.u6s:14-17`), e nessun altro listato lo nomina. Accendergli il bit 0 mostrerebbe un nome che il gioco non dà mai e guasterebbe la battuta: in `bug_originali.md` diventa «voluto». D34. *Corretto nella F6.5* (D34 a): `SETF` del bit 0 alla chiave del nome (`mod/converse/B002_Mortude.u6s:22`). Provato: «Talk-paesano», poi al nome «Mortude il Cordaio», e al colloquio dopo «Talk-Mortude» e il saluto di ritorno; nel salvataggio il flag 101 vale 0x01.

**Fatto in più nella F6.5, facoltativo** (da `f6/prove/f64/fix-dialoghi/verifica_prompt.txt`). Le domande di Anya e Nomaan finivano col nome del giocatore, e con un nome corto a inizio riga lasciavano una sola colonna alla somma, che poteva spezzarsi come quella di Sylaina (§4.8, difetto 3). Ora il nome viene prima: «Chiedo 4 monete d'oro per razione, $Y. Quante ne volete?» e «$Y, quante dozzine ne volete?» (`traduzione/dialoghi.po:3582`, `11595`; nessun listato). Per ogni colonna d'inizio e ogni nome restano almeno 5 colonne (`f6/prove/f65/dialoghi-a/verifica_nomi.txt`). Provato: «12» sulla riga della domanda.

**Solo da registrare** (nel lotto zero, F6.0). **Fatto l'8/10/2026**; l'ultimo punto alla chiusura della F6.1, la stessa notte. Le voci sono in `traduzione/bug_originali.md`, nelle tabelle «Segnalati dalla ricerca per il diario» e «Segnalati dalle ricerche della F6», e `kal_lor` è corretto nei due file:

- le chiavi `relt,rent` di Horance non sono refusi (`f6/fili.md:358`);
- il prezzo del libro di Dr Cat dipende dal peso che si può portare, e in ScummVM il peso è una ricostruzione: è l'unico prezzo che può scostarsi dall'originale (`f6/botteghe.md:351-352`; prova P-B3);
- Elad paga 5 monete anche per il mantra sbagliato, ma toglie 5 di karma; forse voluto (`f6/botteghe.md:348-350`);
- il traguardo `kal_lor` dice «Aiuto, l'unico incantesimo che nessun mago vende», ma nessuno vende nemmeno Armageddon (`W:dati/traguardi_nuovi.json:2655-2657`; `f6/botteghe.md:353-355`). Il testo nuovo va cambiato **insieme** in `mappa/studio/traguardi_verificati.md:209`: `mappa/strumenti/controlla_traguardi.py` pretende titolo e descrizione uguali al documento (`:347-349`), e la sola modifica del JSON lo farebbe fallire;
- la missione incompiuta di Anya (`traduzione/bug_originali.md:146`) diventa «corretta in F6» alla fine della F6.1. *Fatto:* la riga dice «corretto» e rimanda alla sezione nuova «Corretti in F6.1», in fondo allo stesso file, che registra anche le rune prestate che nessun dialogo riprendeva.

### 3.8 Le botteghe: merci, prezzi e orari (proposta 30)

**Che cosa c'è** (`f6/botteghe.md:34-59`). 81 dialoghi tolgono oro, 67 hanno tabelle di dati, 48 stanno in tutti e due gli insiemi. Con Terri ed Elad, che danno soltanto oro, sono 83 listati; tolto Iolo, che divide l'oro della compagnia, **82 personaggi commerciano**. Cose certe:

- i prezzi sono quelli dell'originale, perché stanno nei file dei dialoghi, e l'aritmetica è intera; l'oro nelle borse conta e si spende (P-B2);
- non esistono addestratori né traghetti, e nessun prezzo dipende dal karma: il karma conta solo dai guaritori;
- contrattano in tre: Heftimus, Arturos e, scoperta nuova, Le'nard, che cala di 3 monete a ogni «no», fino a 9; Budo fa lo sconto ai soci della gilda dei ladri;
- gli incantesimi costano in proporzione al cerchio; nessuno vende Aiuto né Armageddon;
- le scorte sono infinite, salvo gli atti delle navi, il pezzo di mappa di Arturos e la balestra tripla.

**L'interprete** (`f6/botteghe.md:194-235`). Il prototipo della prima stesura *leggeva* i listati ed è andato perso al riavvio della macchina. Quello nuovo li **esegue**, con le regole di Nuvie, in sette-nove mondi finti (ricco, povero, con karma basso, con tutti i bit accesi…), e trova da sé indici, catene di `IF`, contrattazioni e sconti. Tutti gli 83 listati girano in 2-3 minuti. Anche questo sta solo in scratch (`scratch/f6/botteghe/interp.py`, circa 600 righe, con `estrai.py`, `misura.py`, `mostra.py`, `formato.py`; `f6/botteghe.md:14-25`), cioè nella `/tmp`, che è un tmpfs e si svuota a ogni riavvio: va messo al sicuro subito (D49) e portato in `tools/` già nella F6.0 (D37), perché serva davvero ai collaudi dei dialoghi.

**Quanto ne esce** (`f6/botteghe.md:241-262`): 467 voci. **412, l'88 %, sono giuste senza toccarle**; 26 hanno il prezzo giusto ma chiedono una riga che dica che cosa si paga; 16 sono cure gratuite da scrivere come nota; 13 vanno corrette. Rileggendo, una decina sono sbagliate senza segnali e due mancano. In tutto **una sessione di revisione a mano su 17 personaggi**; 65 escono interi. Dodici esempi sono controllati riga per riga in `f6/botteghe.md:268-281`.

**Stranezze** (`f6/botteghe.md:317-332`): **sei giri** in cui si compra a meno di quanto si rivende (lana, filo, stoffa, grano, farina, vasetti), tre dentro la stessa città. Sono l'economia di Ultima VI così com'è. D39.

**Il giorno della settimana** (prova P-B1, `f6/botteghe.md:370`, `380-392`; prove T1-T5, `f6/critica_fattibilita.md:554-581`). Le agende degli zingari (133-137), di Mandrake (180) e di Thindle (100) hanno voci legate a un giorno: per esempio Taynith (136) ha `[12, giorno 2]` a Yew, `[12, 4]` a Trinsic, `[12, 6]` a Britain e `[20, 5]` a Paws, e Thindle `[19, 7]` (`W:dati/personaggi.json`).

- **L'originale lo rispetta.** Il giorno 2 gli zingari restano a Yew, il giorno 4 vanno alle posizioni esatte di Trinsic e Mandrake va a Paws (P-B1). La voce `[20, 5]` di Taynith vale solo il giorno 5: il giorno 3 Taynith resta a Yew, il giorno 5 alle 20 parte verso sud (T4, T5). Alle ore senza una voce del giorno nessuno si sposta (T3). La regola che se ne ricava: **a ogni cambio d'ora valgono solo le voci di quell'ora con giorno 0 o con il giorno di oggi; se non ce n'è nessuna, il personaggio resta dove si trova.** C'è anche un limite: chi deve raggiungere un posto vicino alla compagnia partendo da lontano può non arrivare, mentre chi si allontana viene spostato. Nella T2 Taynith non è arrivata a Paws in due ore con la compagnia lì. **Misurato meglio l'8/10/2026** (F6.0, dopo la verifica delle agende del sito), con Taynith e la sua voce `[20, 5]` a 405,587, il 5º giorno dalle 19:50:
  - se la meta sta fuori dalla finestra di 11×11 caselle attorno all'Avatar, il personaggio è messo lì di colpo al cambio d'ora;
  - se la meta cade nella finestra, il personaggio fa la strada. Arriva da 11-75 caselle in ogni direzione provata, da Trinsic (153 caselle) e dal sud di Trinsic (206). Non arriva da Britain (171 e 265 caselle) né da Yew (420).

  La T2 partiva da Yew solo perché il salvataggio era quello del 4 luglio con la data riscritta. Nel gioco vero, prima della voce `[20, 5]` Taynith sta a Trinsic (`[12, 4]`), e da Trinsic arriva alle 20:22.
- **ScummVM no**: prende sempre l'ultima voce di quell'ora, senza il giorno (`N:actors/actor.cpp:1271-1288`). In ScummVM gli zingari stanno sempre a Britain e Mandrake sempre a Trinsic; Taynith va a Paws ogni notte e fa chiudere il bancone di Dr Cat ogni notte invece che una volta la settimana (`f6/botteghe.md:48-51`, `371`).
- **La versione commentata di Nuvie non è l'originale.** La seconda stesura diceva che la versione col giorno «c'è già, commentata». Il blocco commentato (`N:actors/actor.cpp:1290-1350`) sono due funzioni, con un resto di debug, e sceglie il giorno solo fra le voci della **stessa ora**: un'ora con una sola voce legata a un giorno la restituisce ogni giorno. Con quel codice Taynith andrebbe a Paws ogni sera, come oggi, e Thindle a cena ogni sera. La correzione va scritta nuova, sulla regola dell'originale (D40), anche al caricamento, quando ScummVM ricostruisce la posizione dall'agenda. Impegno M, non S-M.
- **Il caricamento, visto dal banco di prova** (F6.0b). Nuvie ricrea gli attori con l'indice della voce a 0 (`N:actors/actor_manager.cpp:100`, `113`; `N:actors/actor.cpp:62`), poi chiama `updateSchedules` (`N:actors/actor_manager.cpp:627-633`). `updateSchedule` non fa nulla se la voce in vigore ha l'indice che l'attore ha già (`N:actors/actor.cpp:1250`). Chi ha in vigore la **prima** voce dell'agenda resta quindi col lavoro e al posto del salvataggio; gli altri ci vanno a piedi. L'indice che l'originale salva in OBJLIST a 0x10f1 Nuvie non lo legge: in `N:` 0x10f1 non compare. La F6.7 ne tiene conto.
- **Il sito sceglieva come Nuvie** (fino alla F6.0): l'ultima voce dell'ora, senza il giorno, in tre funzioni (`W:assets/app.js:387-393`, `oraAttivita`; `W:assets/diario.js:685-691`, `voceAgenda`; `W:assets/personaggi.js:506-519`). Le tre funzioni imparano la regola dell'originale **nella F6.0**, prima degli indizi di Karina (F6.4) e dello strato delle botteghe (F6.6); finché la D40 non è fatta, il sito tiene la regola che il gioco segue, quella senza il giorno. Per Dr Cat il sito dirà «secondo l'agenda», non «adesso è chiuso».
- **Fatto nella F6.0** (8/10/2026, non ancora pubblicato). Le tre funzioni sono diventate una sola regola comune, `U6.Agenda` in `W:assets/comune.js:142-381`. La usano la Mappa (`W:assets/app.js`), il Diario (`W:assets/diario.js`) e i Personaggi (`W:assets/personaggi.js:505-520`).
  - La regola senza il giorno vale finché `AGENDA_SCUMMVM_COL_GIORNO` (`W:assets/comune.js:164`) resta `false`. Con la F6.7 diventa `true`.
  - Il giorno della settimana segue `GameClock::update_day_of_week` (`N:core/game_clock.cpp:326-329`). È verificato nell'originale anche dopo la prima settimana: l'11 luglio è il 4º giorno, il 13 il 6º.
  - Per Dr Cat il bancone è «chiuso secondo l'agenda» se Taynith gli è vicina.
- **Fatto nella F6.7** (lavoro motore 1, 9/10/2026; correzioni dopo i collaudi e chiusura il 14/10/2026; D40 a; le prove al §4.11).
  - **La regola dell'originale, scritta nuova**: `Actor::getScheduleDayPos` (`N:actors/actor.cpp:1298-1332`, chiamata da `getSchedulePos` solo per Ultima VI, `:1279`). Va indietro ora per ora e giorno per giorno, al più una settimana, fino alla prima ora che ha voci del giorno 0 o del giorno di quell'ora, e di quelle prende l'ultima nell'ordine del file: è la voce che la regola dell'originale lascia in vigore. Vale al cambio d'ora, quando passano più ore insieme (il riposo) e al caricamento (`ActorManager::load` → `updateSchedules`). Il blocco commentato di Nuvie non è toccato. In ScummVM: sette personaggi, sette giorni, alle 0, alle 12, alle 19 e alle 20, 196 casi su 196 come l'originale (la regola di prima ne cambiava 108); al caricamento 28 personaggi su 28.
  - **La regola d'arrivo**: `L:actor.lua:1988-2030` e `2066-2080` (`actor_update_all`, `actor_walk_in`) con `Actor::walk_in_to_schedule` (`N:actors/actor.cpp:2130-2186`). Una meta fuori dalla finestra di 11×11 caselle attorno all'Avatar (o fuori dallo schermo, negli stili con la finestra grande) si raggiunge di colpo; per una meta dentro, il personaggio compare sulla strada qualche casella oltre il bordo della vista e cammina, girando attorno agli altri personaggi (`WalkInPathFinder`, `:2010-2108`). Ariana alla taverna compare alle 19:01 a otto caselle e verso le 19:25 è al suo posto, anche dopo un caricamento (`L:init.lua:490-491` svuota la memoria dei tentativi).
  - **Restano differenze dall'originale**: in ScummVM il personaggio compare più vicino (8 caselle invece di circa 18) e fa una casella al minuto (nell'originale fino a tre); da lontano arriva sempre, se la strada c'è (nell'originale da più di 153 caselle può non arrivare); due personaggi faccia a faccia in un passaggio stretto si girano attorno o si scambiano il posto, scelte nostre provate solo a Paws e a Britain; al caricamento ScummVM ricava la voce dall'agenda e ci manda il personaggio, l'originale tiene quella salvata in OBJLIST 0x10f1 e lascia il personaggio dov'era. Un salvataggio ScummVM fatto prima della F6.7, con un personaggio che ha in vigore la prima voce dell'agenda, lo lascia dov'era, come Nuvie.
  - **Il sito**: `AGENDA_SCUMMVM_COL_GIORNO = true` (`W:assets/comune.js:164`). Le pagine mettono i sette personaggi dove li mette il gioco in 196 casi su 196. Restano superati, in un file della F6.6, i commenti di `W:assets/comune.js:151-153` e il testo di `agendaSpiega` per la regola vecchia, che con la costante a `true` non esce più.

**La proposta** (`f6/botteghe.md:410-498`):

- l'interprete in `tools/u6interp.py`, usato da `mappa/strumenti/genera_botteghe.py` e dai collaudi dei dialoghi della mod: fatto girare su un listato modificato, trova pagamenti, oggetti presi, bit accesi e rami irraggiungibili prima di provare nel gioco (D37);
- il generatore con un file di correzioni a mano, `botteghe_correzioni.json`, e il controllo `--controlla`, che segnala anche le correzioni che puntano a righe di listato cambiate: così una build che tocca un dialogo non lascia indietro il listino;
- il risultato è `W:dati/botteghe.json`;
- un **sesto libro «Botteghe» nel Manuale**: filtri per insegna e città, «dove compro le frecce» con il prezzo più basso in cima, per ogni bottega le ore al banco e il listino. Niente decima voce nella navigazione;
- uno **strato «Botteghe» della Mappa**: insegne aperte o chiuse all'ora della carta, con «apre alle 8» nel popup;
- una sezione «Bottega» nella **scheda dei Personaggi**;
- dal libro mastro che c'è già, «avete speso qui N monete».

**Spoiler** (`f6/botteghe.md:504-518`): con «Nessuno» solo le botteghe dei personaggi già incontrati; con «Prudente» le voci legate a una missione (la catena della mongolfiera, il pezzo di Arturos, l'ottavo cerchio di Xiao…) col solo nome finché il passo non è fatto; con «Tutto» anche i giri e i difetti.

**Traguardi** (`f6/botteghe.md:524-544`): sette-nove, per esempio «Cliente di ogni armaiolo», «Un boccale in ogni taverna», «Mecenate». Il cronista li sa già valutare: serve solo il JSON e i conteggi del controllore.

**Traguardi e controllore.** I conteggi fissi di `mappa/strumenti/controlla_traguardi.py` sono più di quelli che la D3 nominava: i gruppi (`:41`, `:44`), le categorie dello studio con i segreti (`:47-49`), le 246 righe del documento e del file (`:337-338`, `:587-588`); e il 248 sta anche nella tabella delle parti di `mappa/LEGGIMI.md`. La F6.6 li aggiorna tutti, con l'allegato `mappa/studio/traguardi_verificati.md` (`f6/critica_fattibilita.md:358-375`).

**Impegno L**, da 8 a 12 sessioni (`f6/botteghe.md:550-565`): generatore M, revisione S, libro M, strato S-M, scheda e traguardi S. L'interprete passa alla F6.0 e la correzione delle agende di ScummVM alla F6.7; la stima della ricerca, M-L, sommava già più di dieci sessioni con la scala delle Note per la lettura (`f6/critica_fattibilita.md:383-384`).

Decisioni: D35-D41; i difetti (Charlotte, resurrezione) alle D32-D33.

**Fatta nella F6.6** (9/10/2026, sera; correzioni e chiusura il 14/10/2026; le prove al §4.10, lo stato al §5.0). Che cosa è cambiato davvero rispetto a quanto scritto qui sopra:

- **I numeri.** 83 botteghe e 450 voci (la ricerca: 82 e 467). In più c'è Sylaina (B048), che dalla F6.4 accetta un dono; la resurrezione dalla F6.5 si paga anche da chi ha l'oro, quindi le voci «gratis» della resurrezione non ci sono più; le due voci di Heftimus sulla notizia del pezzo di mappa sono una sola (20 monete, poi 10). Nessuna voce resta «da rivedere».
- **L'interprete serve com'è.** `mappa/strumenti/genera_botteghe.py` importa `tools/u6interp.py` come modulo e visita ogni listato nei mondi della ricerca, più tre nuovi: «compagno» (gli oggetti li porta solo Dupre: chi paga una lavorazione, una resurrezione, un incantesimo), un mondo senza monete ai due lati di ogni soglia del karma (le cure gratis), e «poco_peso» con gli oggetti (il libro di Dr Cat). Nella F6.6 `u6interp.py` non è cambiato (`tools/README.md`, «Come modulo, per il listino delle botteghe»).
- **La revisione a mano** ha riletto 32 botteghe sul listato, non 17: 25 corrette o completate, 7 giuste come le dà l'interprete (`f6/prove/f66/generatore/LEGGIMI.txt`). Le correzioni stanno in `mappa/manuale/botteghe_correzioni.json`, perché sono una fonte scritta a mano dei dati del sito. Ognuna ha la sua fonte e l'impronta delle righe che cita, e `--controlla` segnala quelle che puntano a righe cambiate. Il formato del file è nel docstring del generatore; rispetto a `f6/botteghe.md:459-473` cambia poco: `prezzo_con_bit` è diventato `prezzo_soci`, le fonti hanno il percorso intero, ci sono i tipi `gioco` e `furto` e alcuni campi nuovi (`scorta`, `chiude_se`, `banco_scummvm`, `spoiler_prezzi`, `spoiler_soci`, `scopre`, `mestiere`, `luogo`, `peso`).
- **Il karma conta in cinque guaritori su sette**, non in tutti: Tiberius, Tara, Tobatha, Stephanie e Sasha curano e tolgono il veleno gratis a chi si cura, se ha addosso meno del prezzo (contano le sue monete, non quelle della compagnia) e il karma è almeno 40 (`mod/converse/A026_Tiberius.u6s:190`, `200`, `208-217`, `313`, `323`, `331-340`). Dargoth e Dezana non curano gratis nessuno (`mod/converse/A037_Dargoth.u6s:168-180`). La ricerca dava la cura gratis a tutti e sette, e solo a chi non ha monete.
- **Dr Cat.** Il gioco delle perle c'è da subito, con «sfida» (`src/converse/B011_Dr__Cat.u6s:55-57`); venduto il libro di Snilwit, ci porta anche «gioca» (`:62-65`). La posta è al più 50 finché non lo si è battuto due volte, l'ultima con una posta; da allora, con una posta, comincia lui e vince sempre (`:463`, `:482`, `:537-543`, `:565-568`): lo dice una nota di «Tutto». Il libro di Snilwit ha la tabella del prezzo secondo la portata libera, calcolata coi pesi veri.
- **Terri non è un difetto**: cento corone per ogni pietra d'oro sono proprio 10 monete a pepita, perché una pepita pesa un decimo di pietra (`traduzione/bug_originali.md`, «Incoerenze di contenuto»).
- **Prezzi a lotti e a persona.** Frecce e dardi si vendono a dozzine (Lynn, Nomaan); le sei locande chiedono da 4 a 8 monete a persona; Gherick ricompra le armi a un terzo, gli altri armaioli alla metà o meno.
- **I giri** sono i sei della ricerca, calcolati dai listini e non scritti a mano; tre restano nella stessa città (la stoffa e il filo a Paws, la lana a Paws e a New Magincia).
- **I difetti di prezzo** registrati nel listino sono sei: due corretti nella F6.5 (la resurrezione gratis, la lana di Charlotte), due voluti o forse voluti (la mappa di Arturos, il mantra di Elad), uno allineato nella traduzione (l'offerta di Arbeth) e uno **nuovo e ancora presente**: se la colletta di Fentrissa per un atto non basta, l'ultimo della compagnia perde le sue monete (`src/converse/B022_Fentrissa.u6s:181-222`; provato, §4.10). In ScummVM, in più, chi non aveva monete se ne ritrova una, perché `NEW` di 0 monete ne crea una (`traduzione/bug_originali.md`, «Le botteghe (F6.6)»). Correggerla nella mod costa una condizione (`:219`), ma non è deciso. *Decisa il 14/10 (§7) e fatta nella F6.8: `mod/converse/B022_Fentrissa.u6s:231`; con la F6.8 anche ScummVM non crea più la moneta (§5.0).*
- **P-B3 è fatta** (§4.10): la formula è quella dell'originale; con molte monete addosso l'originale paga 10 monete in più, perché conta il peso dell'oro a decimi di pietra interi. È l'unico prezzo che si scosta dall'originale.
- **Le pagine** sono quelle proposte (D35 a), con una regola comune, `U6.Botteghe` (`W:assets/comune.js:384-866`): il sesto libro «Botteghe» (`W:manuale.php`, `W:assets/manuale.js`), lo strato della Mappa (`W:assets/app.js`), la sezione «Bottega» della scheda dei Personaggi (`W:assets/personaggi.js`), e «Avete speso qui N monete», dal libro mastro. Lo spoiler ha chiesto più di quanto diceva la proposta: anche i testi scritti a mano che non stanno in una bottega («Che cosa non c'è», le prove, le descrizioni delle insegne) hanno un livello, e con «Nessuno» le pagine tolgono da sé i nomi di chi non si è incontrato.
- **Le agende col giorno.** La F6.7, in corso, ha messo `AGENDA_SCUMMVM_COL_GIORNO = true` (`W:assets/comune.js:164`): le pagine danno le ore dell'originale, che ScummVM ora segue, e la nota «in ScummVM, per ora, sempre a Britain» non esce più. Il campo `banco_scummvm` del file (le ore con la regola vecchia) resta per chi legge i dati; le pagine non lo usano.
- **I traguardi** sono nove (D41 a; `mappa/studio/traguardi_verificati.md` §7.1): sei contano acquisti, vendite, locande e oro speso del registro. «Lo sconto dei soci» è il solo bit 7 di Budo, e ripete «Collega di gilda» del catalogo, come la D41 (a) accetta (§4.10). Il controllore conta 255 traguardi, 56 segreti; i conteggi sono aggiornati anche in `mappa/LEGGIMI.md` e nel documento.

### 3.9 La carta di Britannia in ScummVM (proposta 32)

**Che cosa c'è** (`f6/motore.md:110-120`). `ul6/WORLDMAP.BMP` è la carta d'insieme di Britannia disegnata da Origin: 128×128 pixel, nella tavolozza del gioco. Un pixel vale 8×8 caselle, cioè un grado del sestante, e sul pixel (px, py) la sfera di cristallo guarda proprio la casella (px×8, py×8). Entra senza ridimensionarla nella finestra della mappa. Nuvie non la usa.

**Nemmeno l'originale la usa** (`f6/motore.md:124-151`). Per tutta una sessione con gemma e sfera di cristallo il gioco non apre mai `WORLDMAP.BMP` (P-M1); nell'eseguibile il nome sta in una tabella di cinque file, ma il codice legge solo le voci 0 e 1, la pergamena e il libro degli incantesimi (P-M2).

**Il prototipo Lua** (`f6/motore.md:164-183`, P-M12). In una copia di `ultima.dat` la carta si apre nella finestra della mappa, con il punto della compagnia che lampeggia sul castello. Ma frecce, Esc e Invio non arrivano al Lua: la mappa dei tasti di ScummVM li prende prima. Servirebbero comunque righe di C++, e a quel punto il C++ costa uguale ed è più pulito.

**Le varianti** (`f6/motore.md:187-222`):

- **A. Il tasto W** (consigliata). Al prompt dei comandi, in superficie, la carta al centro della finestra della mappa, con la compagnia che lampeggia. Le frecce muovono un mirino di un grado, e la pergamena dice le coordinate come il sestante; Esc o Invio chiudono; il tempo di gioco non passa. Sotto terra una frase sola. W è libero. Con la comodità spenta W è un tasto sconosciuto, come J per il diario.
- **B. La sfera di cristallo con la carta.** Dopo il tiro che può ferire, invariato, invece dei gradi si sceglie il punto sulla carta, e l'occhio del mago parte dallo stesso calcolo di oggi. Toglie il tranello della «O» italiana del sestante, che la sfera non accetta. Costa poco sopra A.
- **C. Un oggetto «Carta di Britannia»**, una pergamena data da un personaggio, che apre la carta. Chi la dà è il nodo: Lord British all'udienza vorrebbe il collaudo di tutto il suo dialogo; Ephemerides, che vende già sestante, telescopio e sfera, sta lontano dall'inizio.
- **D. La mappa di stoffa** del pacchetto, `ul6/ultima6map.jpg`, in una finestra di ScummVM. Non c'è in ogni installazione, e la posizione andrebbe tarata a mano.

Il consiglio è il C++, sul modello della vista della gemma, in una comodità sola, `mappa_mondo` («Carta di Britannia (W):», 23 caratteri), per il tasto e per la sfera, spenta nella purista (`f6/motore.md:226-248`); per chi è già in purista nasce spenta (D51). W è libero anche nella mappa dei tasti di ScummVM, dove c'è solo `M+w` (`N:metaengine.cpp:183`).

**Impegno**: A è M, B è S in più. La scheda 32 diceva L: con `WORLDMAP.BMP` non serve preparare immagini (`f6/motore.md:252-260`). **Da provare**: la carta nello stile nuovo, con la finestra della mappa più grande, e un colore del mirino che si veda sui 19 pixel bianchi. **Rischio basso-medio**: codice nuovo ma isolato, che si spegne con la comodità.

**Fatta nella F6.7** (lavoro motore 2, 14/10/2026, ripreso da un tentativo interrotto; le prove al §4.11). La variante A con la B, in C++, nella comodità `mappa_mondo` (D42 a, D43 a); niente testi in `BOOK.DAT`. Rispetto alla proposta:

- **Il tasto W** (`N:keybinding/key_actions.cpp:452-455`, `ActionWorldMap`; `N:keybinding/keys.cpp:127`; `N:metaengine.cpp:185`; il codice nuovo in `N:gui/widgets/world_map.cpp`): al prompt, in superficie, «Leggi la carta:» e la carta sopra la finestra della mappa, su fondo nero come la vista della gemma, col titolo «Carta di Britannia» sopra e i gradi del mirino sotto. La compagnia lampeggia; frecce e tastierino muovono il mirino di un grado, un clic lo porta su un punto e un secondo clic vale Invio; Invio scrive i gradi nella pergamena come il sestante; Esc, di nuovo W, ogni altro tasto, il tasto destro o un clic fuori chiudono, e il tasto è consumato. Il mondo resta fermo.
- **Sotto terra niente carta**, nemmeno nella Terra dei Gargoyle: W scrive «Qui sotto la carta non serve.». La carta è della superficie; sotto terra il sestante non si usa, o ha gradi suoi, e la sfera guarda il livello con un quarto del passo, quindi un punto della carta la manderebbe altrove.
- **La sfera di cristallo**: il tiro che può ferire resta prima; poi, in superficie, si sceglie il punto sulla carta entro i limiti della sfera, e l'occhio del mago parte dallo stesso calcolo dei gradi battuti (`crystal_ball_look`, `N:usecode/u6_usecode.cpp:1666-1682`). Sotto terra, o con la comodità spenta, si battono i gradi come nell'originale.
- **La prova del §4.2 è fatta**: nello stile nuovo e in «original+_full_map» la carta è di 256 pixel, due a grado, in un riquadro al centro della finestra; il mirino è **nero**, l'unico colore che la carta non ha (su un modello il magenta si perdeva sulla palude e sulle strade, il giallo sul deserto e sui bianchi).
- **`WORLDMAP.BMP`** si legge dalla cartella del gioco a ogni apertura, e si controlla (lunghezza, 128×128): se manca, la comodità fa come spenta. Nessun file da distribuire.
- **Aperto, non della carta**: nello stile nuovo la pergamena dei messaggi resta in inglese («Read the map:», ma anche «Use-» e «Done»), perché `MsgScrollNewUI::display_string` sposta gli a capo prima che il testo si traduca (`N:gui/widgets/msg_scroll_new_ui.cpp:102-133`).

Decisioni: D42, D43.

### 3.10 I limiti rimasti aperti dalla F5

Quattro limiti della F5, studiati con prove nel gioco (`f6/motore.md:463-614`).

**Gli strumenti: i tasti** (`f6/motore.md:465-495`). Nell'originale ogni tasto che non è una cifra smette di suonare e non fa altro; una freccia chiude senza muovere la compagnia (P-M5). In ScummVM lettere e frecce non contano e si resta a suonare; Invio chiude **e** passa anche al gioco, che risponde «cosa?» (P-M7). La causa è `play_instrument`, che chiude solo con Invio ed Esc e lascia passare il tasto (`N:usecode/u6_usecode.cpp:1669-1687`). La correzione: ogni tasto non cifra chiude e viene consumato, come nell'originale. Non come comodità, perché per le regole il riferimento è l'originale. **S**, rischio basso.

**La finestra di testo** (`f6/motore.md:497-527`). Nello stile con le finestre di testo, con un libro o il diario aperti, le frecce non fanno nulla, PagSu e PagGiù scorrono la pergamena dei messaggi dietro, Invio dice «cosa?»; la rotella scorre solo se il puntatore è sopra la finestra (P-M8). La finestra sa scorrere, ma la mappa dei tasti di ScummVM le ruba i tasti. La correzione: bloccare l'ingresso sulla finestra mentre è aperta, come fa il menu di gioco, e usare Invio come pagina giù. Vale per libri, cartelli e diario. **S**, valore basso: lo stile di serie e `gioca.sh` non usano la finestra di testo (`mappa/studio/COMODITA.md:454-461`, nota da correggere).

**L'aiuto dei tasti: «Giù»** (`f6/motore.md:529-556`). Si legge «Gi▯»: quella finestra usa un carattere di ScummVM che non ha la ù (P-M9). Si vedono anche «Home» ed «End» non tradotti, e un solo tasto per comando. La correzione consigliata sta nella nostra `buildKeyHelp`: «Giu'», come la È del glossario, «Inizio», «Fine», e tutti i tasti di ogni comando. **S**.

**Fatto nella F6.7** (lavoro motore 1, 9/10/2026; correzioni dopo i collaudi, 14/10/2026; D46 a, D47 a; le prove al §4.11):
- **gli strumenti** come l'originale: le cifre suonano, ogni altro tasto chiude, stampa il prompt e non passa al gioco (`play_instrument`, `N:usecode/u6_usecode.cpp:1684-1716`). Il collaudo ha trovato che anche Maiuscole, Ctrl e Alt premuti da soli chiudevano, mentre nell'originale no, perché il BIOS non dà un tasto per i modificatori: ora non contano (`is_modifier_key`, `N:keybinding/keys.cpp:1100-1122`; dalla F6.8 `:1114-1136`);
- **la finestra di testo**: `gui->lock_input` per libri, diario e cartelli (`N:views/view_manager.cpp:404`, `415-420`; dalla F6.8 `:405`, `416-423`), e Invio come pagina giù, che all'ultima pagina chiude (`N:views/scroll_widget_gump.cpp:177-181`; dalla F6.8 `:177-182`). Il collaudo ha trovato che un tasto tenuto premuto (J per il diario, Invio su un libro) apriva la finestra e la richiudeva subito, perché col blocco la mappa dei tasti di ScummVM non scarta più le ripetizioni: ora le ripetizioni valgono solo per scorrere (`N:views/scroll_view_gump.cpp:119-143`, `N:views/sign_view_gump.cpp:126-133`; dalla F6.8 `:119-144` e `:126-135`). La nota di `mappa/studio/COMODITA.md`, «Diario nel gioco», è corretta;
- **l'aiuto dei tasti**: tutti i tasti di ogni comando, i nomi dei tasti dalla traduzione (12 voci `gui/tasto` di `traduzione/scummvm_extra.po`, nella tabella `u6it_gui.tab`) e le accentate scritte con l'apostrofo: «Giu', KP2 - Cammina verso sud», «Inizio», «Fine», «PagSu», «PagGiu'» (`buildKeyHelp`, `N:keybinding/keys.cpp:483-575`; dalla F6.8 `:531-589`). Le voci `gui/tasto` sono in `build/ul6` dalla build della chiusura;
- in più, **Maiuscole da sola** non è più un tasto sbagliato: diceva «cosa?» e interrompeva un comando come «Guarda-» (`N:keybinding/keys.cpp:432-434`; dalla F6.8 `:432-438`);
- **aperto**: le correzioni della finestra di testo, dell'aiuto dei tasti e dei modificatori non guardano il gioco, quindi cambiano anche Martian Dreams e Savage Empire (in Martian Dreams, nello stile nuovo, i libri si aprono nella stessa finestra). Lo ha mostrato dal codice il collaudo; la correzione, metterle sotto `NUVIE_GAME_U6`, non è arrivata a chi correggeva (§5.0). *Corretto nella F6.8* (lavoro motore A, 14/10/2026; `f6/prove/f68/motore-a/LEGGIMI.txt`, punto 1): il blocco dei tasti di `open_sign_gump` e `open_scroll_gump` (`N:views/view_manager.cpp:404-405`, `420-423`), Invio che gira la pagina (`N:views/scroll_widget_gump.cpp:177-182`), il filtro dei tasti tenuti e dei modificatori (`N:views/scroll_view_gump.cpp:126-127`, `N:views/sign_view_gump.cpp:130-133`), `is_modifier_key` in `KeyBinder::HandleEvent` (`N:keybinding/keys.cpp:432-438`) e `buildKeyHelp` (`:539-541`, `553-561`) guardano `get_game_type() == NUVIE_GAME_U6`; negli altri due giochi torna il codice di Nuvie v2.9.0, riga per riga. Provato in Ultima VI coi due binari; per Martian Dreams e Savage Empire letto dal codice, perché i loro file non sono su questa macchina.

**Il «Salvataggio Originale»** (`f6/motore.md:558-614`). Lo slot 1 di ScummVM dovrebbe caricare il salvataggio dell'originale da `build/ul6/SAVEGAME`. Invece svuota il mondo e lascia l'Avatar e l'ora di prima (P-M10); avviato da riga di comando, il gioco cade (P-M11). Le cause, certe dal codice e dal registro:

1. il nome dei file è costruito come una componente sola, «savegame/objblkaa», che non esiste (`N:save/save_game.cpp:61-62`);
2. il mondo si svuota prima di aprire i file (`N:save/save_game.cpp:156`);
3. l'errore viene ignorato e il gioco dice «caricato» (`N:nuvie.cpp:301-303`).

Che cosa serve, in due tempi:

- **subito, nel banco di prova (F6.0b)**: il percorso giusto, un errore vero e la lingua gargoyle copiata da 0x1c4f a 0x1c5f (S). Così i salvataggi di prova, scritti nel formato dell'originale, si caricano in ScummVM, e i collaudi della F6.1-F6.5 li usano, senza il menu di Iolo (`f6/critica_fattibilita.md:176-191`);
- **alla fine (F6.8)**: lo slot 1 protetto, perché un salvataggio di ScummVM in quello slot nasconderebbe per sempre il salvataggio dell'originale; il confronto fra ciò che il file contiene e ciò che ScummVM carica, per trovare le altre differenze (M).

**La parte S è fatta** (F6.0b, 8/10/2026). È nel binario `scummvm-it/scummvm` e in `tools/scummvm-it.patch`, che è rigenerata e uguale a `git diff v2.9.0`. Le tre cause di prima sono corrette:
1. Il percorso è fatto di due componenti, la cartella `SAVEGAME` e il nome del file, con le maiuscole del disco: `SAVEGAME`, `OBJLIST`, `OBJBLKxx` (`N:save/save_game.cpp:61-73`, `172-179`). Se sul disco le maiuscole sono altre, decide la ricerca di ScummVM, che non le distingue: un `savegame/objblkaa` in minuscolo carica lo stesso.
2. Prima si leggono e si controllano tutti i 64+5 blocchi e `OBJLIST`, e solo dopo si svuota il mondo (`N:save/save_game.cpp:206-241`). Ogni blocco deve contenere gli oggetti che dichiara. `OBJLIST` deve avere almeno 0x1c73 byte, quanti ne scrive l'originale (`:72-73`).
3. Un errore vero, che nomina il file: `load_original(Common::Error *)` (`N:save/save_game.h:73`; `N:nuvie.cpp:303-309`). All'avvio e con Ctrl+L il messaggio si vede, in italiano, e il gioco non cade (`loadWithMessage`, `N:nuvie.cpp:338-379`).

In più, la lingua gargoyle si legge a 0x1c4f, dove la tiene l'originale, e si copia a 0x1c5f, dove la legge Nuvie (`N:save/obj_list.h:46-50`; `N:save/save_game.cpp:262-266`).

Le prove sono in `f6/prove/slot/LEGGIMI.txt`, con le schermate accanto:
- il salvataggio del pacchetto e uno ritoccato si caricano. Posizione, data, ora, karma, lingua gargoyle, Avatar, ritratto, compagnia, posizioni, i 256 flag e gli inventari sono uguali a quelli che legge `mappa/salvataggi.py`;
- con la lingua a 1, Beh Lem parla scorrevole; con 0x1c4f a 0 non lo si capisce;
- con un file mancante, corto o danneggiato compare il messaggio, e il mondo in memoria resta intatto;
- salvando poi in ScummVM, la lingua resta.

Anche i salvataggi del banco si caricano (§4.4).

Restavano tre cose, nessuna della parte S:
- dal menu di gioco il messaggio d'errore era mezzo inglese, perché il nucleo di ScummVM usava `getDesc()` e non `getTranslatedDesc()`. **Corretto nella F6.1** (rifinitura del motore, 8/10/2026) in `scummvm-it/engines/engine.cpp:752-763` (il «Carica» del menu di ScummVM, Ctrl+F5), `967-973` (il «Carica partita» del menu di Nuvie) e, per simmetria, `1000-1006` (il salvataggio), con `getTranslatedDesc()`, come fa già la finestra d'errore del launcher. Nessuna stringa nuova: «Il percorso non esiste» è già nella traduzione di ScummVM, quindi `scummvm_extra.po` e le tabelle `u6it_*.tab` non cambiano. Provato col binario nuovo e con uno di prima, dalle due strade del menu e da riga di comando; `tools/scummvm-it.patch` è uguale a `git diff v2.9.0` e ora tocca anche `engines/engine.cpp` (`f6/prove/f61/rif-motore/LEGGIMI.txt`). Da riga di comando, con il salvataggio guasto, il motore mostra il messaggio ed esce senza cadere, perché non ha un mondo da tenere: ripiegare sul menu iniziale sarebbe una decisione a parte, eventualmente nella F6.8;
- un salvataggio dell'originale che non viene dal banco mostra «Vento:N» sotto terra, perché `Weather::load` legge il byte del vento com'è (`N:core/weather.cpp:58-68`). L'originale invece lo calma; il banco scrive già 0xff. *Corretto nella F6.7*: `Weather::load` calma il vento con la compagnia ai livelli 1-4 (`N:core/weather.cpp:66-73`); nella Terra dei Gargoyle resta il vento, come in Nuvie (nell'originale non provato);
- `mappa/studio/TELEMETRIA.md` (righe 244 e 250) descrive ancora il caricamento fallito di prima, che lasciava il mondo vuoto. *Alla chiusura della F6.7 le due note della F6.0b dicono il caricamento di oggi; le righe del motore che citano sono aggiornate.*

Per la F6.8 restano lo slot protetto e il confronto. Oggi lo slot 1 carica il salvataggio dell'originale solo se in ScummVM non c'è un salvataggio in quello slot (`N:nuvie.cpp:292-312`).

**Fatto nella F6.8** (14 e 15/10/2026, D48 a; lavoro motore B, `f6/prove/f68/motore-b/LEGGIMI.txt`; le prove al §4.12).

1. **Lo slot si chiama «Salvataggio Originale» ed è protetto**, solo in Ultima VI (lo slot 1 lo aggiunge solo per `ultima6` e `ultima6_enh`, `scummvm-it/engines/ultima/metaengine.cpp`, `UltimaMetaEngine::listSaves`). Il nome lo dà `MetaEngine::originalSaveDescription` (`N:metaengine.cpp:34-51`) dalla tabella dei menu: una voce nuova, `gui` «Original Save» → «Salvataggio Originale» (`traduzione/scummvm_extra.po:1404-1405`), in `build/ul6/u6it_gui.tab` dalla build della chiusura. Nel launcher il gioco non gira, e la tabella si legge dalla cartella del gioco con `translate_in_folder` (`N:misc/translation.cpp:127-138`), che non tocca le tabelle del gioco. Senza la traduzione resta «Original Save», come in Nuvie. ScummVM protegge così anche lo slot degli autosalvataggi: la voce nasce protetta e non cancellabile (`MetaEngine::listSaves`, `N:metaengine.cpp:53-79`), quindi le finestre non hanno Salva né Elimina, e `NuvieEngine::saveGameState` (`N:nuvie.cpp:318-327`) rifiuta ogni altra strada con «Autorizzazione di scrittura negata (Salvataggio Originale)», frase che la traduzione di ScummVM ha già. I messaggi d'errore del caricamento dicono il nome nuovo (`N:save/save_game.cpp:171`, `201`). Un salvataggio di ScummVM fatto nello slot 1 prima della F6.8 resta: si carica e si cancella, e cancellato torna il Salvataggio Originale.
2. **Il confronto.** Cinque punti di una partita salvati nel formato dell'originale (castello, città, fogne all'ingresso e dopo il ratto, e uno più avanti), caricati in ScummVM dal Salvataggio Originale: lo stato è quello del file in ogni campo confrontato (posizione, ora e data, karma, compagnia con PF, esperienza e caratteristiche, i 256 flag, lingua gargoyle, vento, veleno di Iolo, modo combattimento, torcia accesa con le sue cariche, inventario con le borse), e tutti gli oggetti del `SAVEGAME` stanno al loro posto anche nel salvataggio di ScummVM (da 15211 a 15241 per punto). Le differenze che restano le fa Nuvie a ogni caricamento, anche dei suoi salvataggi, e non sono corrette: gli oggetti degli inventari di tutti gli attori prendono il bit «si può prendere senza rubare» (`N:actors/u6_actor.cpp`, `inventory_make_all_objs_ok_to_take`), le uova il bit «invisibile», due cavalli il numero del loro attore nella qualità, gli attori fuori dal mondo la posizione 0, e i personaggi riprendono subito l'agenda (`updateSchedules`): 20-26 PNG per punto cambiano lavoro, nessuno posizione. Provata anche la lingua gargoyle a 1 (il punto 4 ritoccato): ScummVM dice 1.
3. **Il salvataggio rapido** sullo slot 1 era rifiutato senza dire nulla (collaudo ScummVM): ora `quickSave` scrive nella pergamena la descrizione dell'errore (`N:nuvie.cpp:426-434`).

Restano aperti: un vecchio salvataggio di ScummVM nello slot 1, nella finestra a elenco, ha ancora il pulsante Salva acceso, perché la finestra rilegge la voce dal file (`querySaveMetaInfos`); il salvataggio è comunque rifiutato. Spegnere anche il pulsante vuol dire toccare `UltimaMetaEngine::querySaveMetaInfos` (`scummvm-it/engines/ultima/metaengine.cpp`), fuori da `nuvie/`. Oggi il caso non c'è: nel salvataggio di sistema non c'è uno slot 1. E restano le differenze di Nuvie del punto 2: cambiano il gioco solo in casi rari (rubare dal corpo di un PNG ucciso; un PNG vicino che si sposta al caricamento), e se servono sono un lavoro a parte.

**Riferimenti da aggiornare** nei documenti (`f6/motore.md:616-627`): `PROGETTO_F5.md:1139` e `1132`, `critica_meccaniche.md:102`, `meccaniche.md:665-667` e `695`, `COMODITA.md:457-458`, `TELEMETRIA.md:533`, `mappa/LEGGIMI.md:162-164`. **Fatto nella F6.0** (8/10/2026) con note brevi e datate.

Decisioni: D46, D47, D48.

---

## 4. Le prove

### 4.1 Fatte l'8 ottobre

**Che cosa hanno mostrato.**

- **Nell'originale `GIVE` non prende un oggetto da una borsa** e non ne crea una copia, mentre `OBJINPARTY` ve lo trova. In ScummVM la consegna riesce. La correzione, un controllo con `HASOBJ` dopo la consegna, è provata (`f6/missioni.md:236-243`, `426-440`).
- **Nell'originale `DELETE` toglie l'oro da una borsa** (P-B2): la seconda forma della regola 2 è possibile, se vale anche per gli oggetti che non si impilano (`f6/botteghe.md:393-397`). Vale: lo dice la prova della F6.0b (§4.2).
- **Tutta la catena di Matt gira**, con karma e bit giusti, e le chiavi di tre lettere («pap» per *papà*) funzionano (`f6/missioni.md:10-19`).
- **Il meccanismo delle reazioni funziona**: una per conversazione, una volta sola, il bit del karma che si rispegne. Una build con tutti i 23 listati parte, e sette reazioni nuove si sono viste. Il furto costa karma (`f6/reazioni.md:37-58`).
- **L'originale segue il giorno della settimana nelle agende, Nuvie no**: una voce legata a un giorno vale solo quel giorno, e senza una voce del giorno il personaggio resta dov'è (`f6/botteghe.md:369-370`; `f6/critica_fattibilita.md:566-581`).
- **L'originale non apre mai `WORLDMAP.BMP`**, e c'è anche la prova sull'eseguibile decompresso. Rilegge invece `BOOK.DAT` a ogni lettura, e una voce nuova si legge (`f6/motore.md:42-44`, `122-151`).

Tutte su copie in scratch, ciascuna ricerca sul suo Xvfb, con i processi chiusi per PID e le copie grandi cancellate. Le prove della F6.0 e della F6.0b, dell'8 ottobre pomeriggio, sono al §4.2 e al §4.4.

| Ricerca | Prove | Esito |
|---|---|---|
| Missioni | sei scenari sul salvataggio di fabbrica ritoccato | la catena di Matt intera; le chiavi di tre lettere; la runa in una borsa non si muove, e la correzione con `HASOBJ` funziona; restituzione e riprestito con la runa nell'inventario, karma una volta sola; alle 19:03 Ariana dà il promemoria (`f6/missioni.md:236-259`) |
| Reazioni | sei | la reazione prima del saluto; il bit del karma che si rispegne (P-R6); `OBJINPARTY` dentro le borse (P-R3, chiusa); la condizione a otto termini di R01; il furto che costa karma (P-K1, chiusa); una build con tutti i 23 listati e sette reazioni viste (`f6/reazioni.md:37-58`) |
| Fili | una, P-F1 | si parla con Artegal e con Gertan; il nome di Artegal non compare (`f6/fili.md:58-69`) |
| Botteghe | due, P-B1 e P-B2 | l'originale segue il giorno della settimana; l'oro in una borsa si spende (`f6/botteghe.md:377-397`) |
| Motore | dodici, P-M1…P-M12 | `WORLDMAP.BMP` mai aperto (anche sull'eseguibile); `BOOK.DAT` riletto a ogni lettura e voce nuova letta; gemma e sfera nell'originale; i tasti degli strumenti; la finestra di testo; «Giù»; lo slot originale; il prototipo Lua (`f6/motore.md:40-53`) |
| Critica di fattibilità | cinque, T1-T5, sulle agende col giorno | la voce `[20, 5]` di Taynith vale solo il giorno 5; alle ore senza voce del giorno nessuno si muove; un personaggio lontano diretto vicino alla compagnia può non arrivare (`f6/critica_fattibilita.md:554-581`) |

La P-R2 della prima stesura (meditare con il campo di forza su) non serve più, perché R04 e R32 sono vere in ogni caso (`f6/reazioni.md:907-908`). La revisione non ha fatto prove nel gioco: non servivano a decidere, perché le prove che restano decidono la forma di una correzione, non se farla.

### 4.2 Che cosa resta da provare prima di scrivere certe righe

Nessuna prova serve per cominciare il lotto zero. Le altre servono prima di un passo, e quasi tutte partono dal banco di prova della F6.0b. **Le prime tre sono fatte** (8/10/2026), la quarta nella F6.3 (9/10/2026):

| Prova | Impegno | Che cosa decide | Prima di | Fonte | Esito |
|---|---|---|---|---|---|
| `DELETE` dal portatore con un oggetto che non si impila in una borsa (una runa nella borsa di Dupre) | S | la forma della correzione per le rune, per la D31 e per Shubin e Papà (§2.2, regola 2) | F6.1 | `f6/critica_fattibilita.md:329-356` | **fatta**: l'originale lo toglie dalla borsa, anche annidata; con una qualità diversa da 0 l'originale la confronta e Nuvie no |
| P-B5, la resurrezione: un compagno morto in borsa e 400 monete al portatore | S | se la D32 serve | F6.5 | `f6/critica_fattibilita.md:393-405`; `f6/botteghe.md:403-404` | **fatta**: gratis anche nell'originale; la D32 serve |
| Le cinque consegne in borsa, una per una | S | quali correggere davvero (D31) | F6.5 | `f6/missioni.md:247-254`, `771-772` | **fatta**: difettose tutte e cinque nell'originale |
| R26: il bit 0 del fuoco fatuo (slot 201) resta dopo un salvataggio e un caricamento | S | se R26 può uscire; un indizio a favore è lo Xiao originale, che legge il bit 3 del 201 (`src/converse/A036_Xiao.u6s:243`) | F6.3 | `f6/critica_fedelta.md:266-272`; `f6/fili.md:264`; `mappa/ricerca/revisione.md:236-237` | **fatta** (F6.3, 9/10/2026): un incontro vero, di notte, a nove caselle dall'uovo dei fuochi fatui di 181,533 (scenario `f63_fuoco_fatuo`). R26 è scritta: con la build della F6.3 Shamino la dice dopo un salvataggio e un caricamento, e accende il suo bit 1 (il fuoco fatuo era l'attore temporaneo 204) |
| P-B3, il prezzo del libro di Dr Cat con lo stesso carico | S | la voce del listino | il listino finale (F6.6) | `f6/botteghe.md:401` | **fatta** (F6.6, 9/10/2026; §4.10): quattro carichi; col solo libro o con 43 libri in più Dr Cat paga 200 e 140, come nell'originale; con 4295 e 4335 monete addosso paga 140 e 100, dove l'originale paga 150 e 110 |
| La carta nello stile nuovo; il colore del mirino | S | la forma della carta (D42) | F6.7 | `f6/motore.md:255-256` | **fatta** (F6.7, 14/10/2026; `f6/prove/f67/m2/`): nello stile nuovo e in «original+_full_map» la carta di 256 pixel in un riquadro al centro; il mirino nero, che si vede ovunque (§3.9) |
| La strofa prima del sonno con compagnie di 4 e di 8; i nomi lunghi dei luoghi | S | le regole del canto (D30) | F6.7 | `f6/motore.md:377-378` | **fatta** (F6.7, 14/10/2026; `f6/prove/f67/m3/`): con 4 e con 8 la strofa di 8 righe coi nomi più lunghi sta tutta nella pergamena, ma **dopo** la riga della guardia: prima non ci sarebbe stata (§3.6) |

Facoltative: P-B4 (un giro della lana, solo se si chiudono i giri), P-B6 (il bancone di Dr Cat chiuso di notte in ScummVM) (`f6/botteghe.md:402-406`). *Nella F6.6 non sono state fatte: i giri restano (D39 a), e il bancone di Dr Cat in ScummVM segue la D40 della F6.7;* il tetto di 99 al karma nell'originale, che conta solo per il conto dei punti (*fatta nella F6.4*: l'originale si ferma a 99, §2.2, regola 4). La P4 della F5 (il compagno caduto nell'originale) è chiusa con la prova P-B5 (§2.2, regola 5). P-B5 non è più facoltativa: per la regola del lavoro, ciò che si fa dire o fare a un dialogo si verifica nel gioco.

**Gli esiti delle prove della F6.0b** (8/10/2026). Ogni prova è fatta due volte, e ogni esito è letto nel salvataggio, non solo sullo schermo. Le prove le ha rifatte un verificatore, con salvataggi preparati in un altro modo e in altri luoghi. Le sue tre obiezioni sono già nel testo: la qualità, l'ordine delle pile d'oro, la colletta.

- **A. `DELETE` da una borsa.**
  - L'uovo di drago nella borsa di Dupre, consegnato a Shubin col listato vero: sparisce, il karma va da 81 a 86, il flag di Shubin vale 0x02. Alla seconda richiesta Shubin risponde «non prendete in giro».
  - La runa 243, con un listato di prova (`OBJINPARTY`, `DELETE`, di nuovo `OBJINPARTY`): dopo, `OBJINPARTY` dà 32769 e la runa non è più nel salvataggio. Lo stesso con la runa in una borsa dentro la borsa, e nell'inventario principale.
  - Con due uova, `OBJCOUNT` del portatore dà 2 prima e 1 dopo.
- **A bis. La qualità.** Due chiavi 64, con qualità 13 e 11, nella borsa di Dupre, in tutti e due gli ordini.
  - Nell'originale `DELETE 64/11` toglie sempre la 64/11, e poi `OBJINPARTY(64,11)` dà 32769.
  - In Nuvie toglie la prima chiave 64 che trova, e `OBJINPARTY(64,11)` trova ancora una chiave 64 (prove sd1, sd2, salvataggi con `vivo.json`).
- **B. P-B5.** Gratis anche nell'originale, in tutti i casi visti al §3.7, punto 2. Due cose in più:
  - la colletta toglie 400 monete esatte, ma prende anche l'oro che il morto ha nel corpo;
  - `DELETE` dal portatore prende le pile d'oro nell'ordine dell'inventario, e il corpo raccolto sta in testa.
- **C. Le cinque consegne.** Tutte e cinque difettose nell'originale, con premio e oggetto ancora nella borsa (§3.7, punto 1).

**La forma delle correzioni che ne segue.**
- **Rune (F6.1)**: `DELETE` dal portatore, `OBJINPARTY` che non trova più la runa, `NEW`. Le battute «tiratela fuori» non servono (§3.2).
- **D31 (F6.5)**: Sandy, Ephemerides, Homer e Morchella con `DELETE`, controllo e premio (e `NEW` dove il personaggio tiene l'oggetto); Pridgarm nella stessa forma solo con la correzione del motore della D52. Shubin e Papà sono fuori: già giusti. *Fatta nella F6.5 (§3.7, §4.9).*
- **D32 (F6.5)**: serve. La forma decisa, 400 monete (350 da Stephanie) tolte al portatore prima di `RESURRECT`, nel caso normale fa pagare prima il morto, con l'oro del corpo. La colletta dell'originale fa già lo stesso. La D53 chiedeva se va bene così o se si paga dopo la resurrezione: decisa con la (a), va bene così. *Fatta nella F6.5 (§3.7, §4.9).*

**Prove nate dagli esiti**, da fare nel collaudo del passo che le usa:

| Prova | Perché | Prima di |
|---|---|---|
| Papà col suo listato, il pesce nella borsa (scenario `pesce_borsa_papa`) | Papà è fuori dalla D31 solo per analogia con Shubin | F6.5 |
| La correzione del motore per la qualità (D52, decisa con la a), su Pridgarm e sugli altri dialoghi che passano una qualità: Lord British, Dr Cat, il Wisp, Quenton, Manrel, Papà, la lettera di permesso che Pridgarm ritira (la pergamena 152/121, `src/converse/A061_Pridgarm.u6s:108`, `115`) | oggi in ScummVM questi controlli ignorano la qualità; Quenton (`mod/converse/A091_Quenton.u6s:74`), dal codice, accetta un incantesimo qualunque. Il riferimento è l'originale, che confronta la qualità in `DELETE`, `OBJINPARTY` e anche `GIVE` (provato nella F6.1: g1 e g2) | F6.5 |
| La colletta con l'oro nel corpo | dal codice fa come l'originale (`OBJCOUNT` che conta anche i contenitori, `DELETE` nell'ordine dell'inventario), ma non è provato | F6.5 |
| Dove finisce una pila d'oro nuova, in testa o in fondo | se va in testa, una pila presa dopo il corpo passa davanti al corpo, e paga prima il vivo; conta per il testo della D53 | F6.5, solo se serve |
| Le regole di Nuvie che l'interprete segnala come non provate nell'originale: `HASOBJ` su un oggetto solo in borsa, `GIVE` di un oggetto che chi lo dà non ha, 32769 troncato a 1, la variabile di `INPUT` riscritta, la regola delle quattro lettere con un input più corto della chiave (`tools/README.md`, «L'interprete dei listati») | solo se una battuta nuova ci si appoggia | il passo che la scrive |

**Com'è andata nella F6.5** (9/10/2026; §4.9):
- **Papà col pesce nella borsa**: provato col pesce nella borsa di Iolo, coi due binari (l'Avatar riceve la 64/13; `f6/prove/f65/motore/LEGGIMI.txt` §3).
- **La correzione del motore per la qualità**: **fatta e provata** su tutti i dialoghi elencati, coi due binari, e in più sui quattro maestri d'ascia, trovati dal collaudo (§4.9). Col binario nuovo vanno come l'originale; con quello della F6.4 ognuno sbaglia come previsto.
- **La colletta con l'oro nel corpo**: **fatta** (scenario `r4_tiberius_colletta`, rifatto tre volte da tre lavori): Avatar 100 → 0, Dupre 95 → 0 con le 65 del corpo, Iolo 300 → 95, in tutto 400, come nell'originale.
- **Dove finisce una pila d'oro nuova**: in parte risposto. Le 10 monete che Charlotte dà a Dupre, che aveva oro solo nella borsa, sono una pila nuova **in testa** al suo inventario; anche gli oggetti dati con `NEW` e `GIVE` vanno in testa (le due lenti all'Avatar). Quindi una pila data da un dialogo dopo la raccolta del corpo passa davanti al corpo. Il testo della D53 non cambia: il conto della compagnia resta giusto.
- **Le regole di Nuvie segnalate dall'interprete**: una è provata, `HASOBJ` che trova un oggetto in una borsa (la lana di Charlotte nella borsa di Dupre, prova `char_borsa` di `f6/prove/f65/dialoghi-a/`). Il `GIVE` di un oggetto che chi lo dà non ha lo crea lo stesso: Pridgarm, se gli si chiede la lettera una seconda volta, ridarebbe una 64/11 che non ha più. Per la D52 restano non provati due casi limite, che la correzione lascia come Nuvie e come `HASOBJ`: una qualità diversa da 0 su un oggetto che si impila, che nessun listato chiede, e `DELETE` o `GIVE` con la qualità 0 su un oggetto che ne ha un'altra. Con la qualità 0 l'originale trova qualunque copia in `OBJINPARTY` (il corpo 339/0 di Tiberius) e prende le monete in `DELETE` (P-B5).

### 4.3 Nel collaudo dei passi

Ogni collaudo parte dai salvataggi del banco di prova (D50). Se si usa ancora il menu di Iolo, la partita di prova risulta «con aiuti», e i suoi traguardi pure: non è un errore, ma va saputo leggendo i risultati.

- **Matt e rune** (`f6/missioni.md:633-654`): la runa in una borsa (consegna riuscita), «papà» con l'accento, il clic su «Ariana» evidenziata; la scena con Ariana arrivata davvero alla taverna, Tiberius la sera alla taverna, la domanda del permesso in sospeso (M8), la runa rimessa sul piedistallo (R3), la runa avuta mentendo (R5), lo zaino pieno per torta e rune; il cronista su una copia del sito. **Fatto nella F6.1**, tutto (§4.5).
- **Reazioni** (`f6/reazioni.md:896-905`): tutti i rami di Lord British (P-R4); il meccanismo (P-R5); la resa nella pergamena dei testi più lunghi, R31, R18, R10 e R22; R01 vera con le rune vere, da un salvataggio del banco che le abbia; Anya con i blocchi di Matt; il bit del karma che si riaccende solo sopra 50 (o 30). **Fatto nella F6.2 per il lotto R1**, tutto (§4.6); R18 e R22, lette nella pergamena, nella F6.3 (§4.7).
- **Skara Brae e compagni**: R2 e R3, **R26 compresa**. **Fatto nella F6.3** (§4.7).
- **Fili** (`f6/fili.md:367-377`): ogni ramo nuovo; i tre casi di Karina e i quattro di Manrel, con un mazzo di fiori qualunque nella compagnia; il dono a Sylaina con e senza oro; la strofa di Lazeena, che deve rimare. **Fatto nella F6.4**, con l'obolo (§4.8).
- **Botteghe e agende**: in ScummVM, se si corregge (D40), i giorni da 1 a 7 alle ore 0, 12, 19 e 20 per i sette personaggi con voci legate a un giorno (100, 133-137, 180), il cambio di giorno a mezzanotte e un caricamento (`f6/critica_fattibilita.md:275-276`). La seconda stesura provava solo i giorni 2, 4 e 6, che non distinguono le regole possibili. *Fatto nella F6.7* (§4.11): 196 casi su 196, il cambio a mezzanotte compreso, e il caricamento.
- **Comodità**: dopo l'aggiornamento, un file `preferenze` in purista resta in purista (D51). *Fatto nella F6.7* (§4.11): un file purista di un motore di prima fa nascere spente la carta e il canto, e non si riscrive.
- **Il finale senza rune**: rischio nullo, ma da confermare quando capita (`f6/missioni.md:773`).

### 4.4 Il banco di prova (F6.0b, D50)

`banco.py`, con 25 scenari JSON. Legge il salvataggio del pacchetto, `ul6/SAVEGAME`, e non lo tocca mai. Scrive una cartella `SAVEGAME` di prova per ogni scenario. Le cartelle generate non si tengono: si rifanno in un attimo.

**Che cosa sa fare.**
- I comandi:
  - `genera`, con `--gioco` anche una copia giocabile;
  - `leggi`;
  - `controlla`, le promesse dello scenario una per riga;
  - `elenco`;
  - `identita`: i 69 blocchi `OBJBLK` del pacchetto, letti e riscritti, tornano identici byte per byte.
- Lo scenario mette:
  - ora e data, karma, lingua gargoyle (0x1c4f), flag e bit;
  - oggetti tolti; oggetti nello zaino, impugnati, in una borsa (anche una borsa nuova) o sulla mappa; monete esatte;
  - le otto rune insieme;
  - la compagnia spostata, con il controllo che le caselle siano praticabili e libere, come `Map::is_passable` di Nuvie;
  - PNG al posto e col lavoro della voce d'agenda in vigore (con la regola del giorno dell'originale) o accanto alla compagnia;
  - un compagno caduto col corpo in una borsa;
  - personaggi nuovi nella compagnia.
- Un attore spostato porta con sé l'inventario nel blocco della casella nuova. Il posto è quello dell'originale, e la regola rifà 33 inventari su 34 del pacchetto.
- **Beh Lem e Sherry nella compagnia: sì** (scenario `behlem_sherry`). Il generatore scrive le stesse cose che scrive l'originale con un `JOIN` vero: elenco, nome, stato 0xc0, lavoro 1, combattimento 3. Nel gioco sono membri veri: Sherry risponde col ramo «in compagnia» del suo listato (`src/converse/A009_Sherry.u6s:7-8`), Beh Lem col suo, e tutti e due seguono l'Avatar.
- Il compagno caduto è vero. Il generatore lo scrive come lo scrive l'originale quando un compagno muore davvero: fuori dall'elenco, stato 0xd0, oggetto 339, corpo con qualità uguale al numero dell'attore. Tiberius lo vede, e la resurrezione riesce (`prova_resurrezione`).
- Sotto terra scrive il vento calmo (0xff), come lo salva l'originale. Così ScummVM mostra «Vento:C».
- Un verificatore ha rifatto 12 scenari e due suoi; i cinque difetti che ha trovato sono corretti e riprovati.
- In ScummVM i salvataggi del banco si caricano dallo slot «Salvataggio Originale», con la parte S della F6.0b.

**Che cosa non sa fare.**
- Non costruisce listati. Le prove con un listato apposta si fanno con una build `--out` in scratch, che cambia solo gli elementi toccati.
- Non ha un collaudo automatico: in ScummVM si prova a mano.
- **I PNG non restano dove li mette il salvataggio**, salvo chi ha in vigore la prima voce dell'agenda: al caricamento Nuvie rimette il lavoro dell'agenda e li fa camminare (§3.8). La posizione più sicura è il posto dell'agenda, che è quella di serie.
- `pronto` non controlla le mani libere, e il peso del corpo non è controllato.
- Gli oggetti «unici» sono tolti dal loro posto del pacchetto. Per esempio con `lb_otto_rune` il corpo di Beyvin non ha più la Runa dell'Onestà.
- Gli array 0x18f1 e 0x19f1 non li tocca.

### 4.5 Le prove della F6.1 (8 ottobre, sera e notte)

Tutte su copie in scratch, ciascun lavoro sul suo Xvfb: una copia del binario `scummvm-it/scummvm` (build «Oct 8 2026 13:51:01») con configurazione, salvataggi e XDG in scratch, e i salvataggi del banco (§4.4) dallo slot «Salvataggio Originale». Il cronista vero su copie del sito. Processi chiusi per PID, copie cancellate. Il materiale resta in `f6/prove/f61/`, privato come il resto di `prove/` (schermate e conversazioni hanno testo di Origin); hanno un `LEGGIMI.txt` le cartelle `col-scummvm/`, `cronista/`, `rif-manuale/`, `rif-motore/` e le tre `fix-*/`; le altre hanno solo strumenti ed esiti, descritti in quei `LEGGIMI.txt`.

| Lavoro | Motore | Che cosa | Esito |
|---|---|---|---|
| Dialoghi (`dialoghi/`) | ScummVM | i sei listati e le 61 voci, provati con l'interprete e nel gioco (scenari `f61_catena`, `f61_dopo_scena`, `f61_arrivo` e quelli del banco) | fatti; build vera rifatta, `SAVEGAME` e `CONFIG.U6` conservati |
| Sito e cronista (`cronista/`) | browser e cronista | `dati_f61.py` (catalogo e indizi con le fonti cercate nei listati), il banco del cronista (`banco_cronista.py`), due partite ScummVM (`matt_scena`, `rune_borsa`) col cronista vero | fatti |
| Rifiniture: interprete, manuale, motore, documenti (`rif-*`) | ScummVM | l'interprete con gli esiti della F6.0b (69 prove); `GIVE` con la qualità (sg1 due volte, sg2); Pridgarm e l'uovo di Shubin in una borsa; i messaggi d'errore del menu di caricamento (§3.10); le note datate nei documenti di studio | fatti |
| Collaudo ScummVM (`col-scummvm/`) | ScummVM | la catena (con il clic su «Ariana» evidenziata, «papà» digitato con l'accento, un salvataggio e un ricaricamento a metà); la scena in 12 pagine, karma 81→86→91 e la torta; dopo la scena; le rune dalle borse; lo slot guasto da riga di comando e dai due menu; Ariana che va alla taverna | tutto come atteso, salvo due difetti |
| Collaudo sito e cronista (`col-sito/`) | `php -S`, chromium senza testa, cronista vero | i percorsi della catena e delle rune, ai tre livelli di spoiler, e il banco del cronista | quattro difetti: due sostanziali (le rune fra due letture dell'inventario, la sintesi di `rune_restituite`) e due di documentazione |
| Collaudo rifiniture (`col-rifiniture/`) | ScummVM | le prove di `GIVE`, la patch | tre difetti |
| Correzioni (`fix-dialoghi/`, `fix-sito/`, `fix-rifiniture/`) | ScummVM, browser | ogni difetto riprodotto prima di correggerlo, poi riprovato | corretti; build vera rifatta di nuovo |

**I difetti principali trovati dai collaudi**, e dove sono corretti:

1. Tre battute nuove di Ariana finivano con una domanda e tornavano a un ciclo libero: un «sì» cadeva su «Cosa volete dire?». Ora non chiedono nulla (§3.1; `fix-dialoghi/`).
2. Dopo la scena Tiberius e Kenneth rimandavano ancora dai bardi o da Ariana: ora una riga sola (`L110`, §3.1; `fix-dialoghi/`).
3. Una runa presa e riportata senza che il cronista ne leggesse l'inventario non contava fra le possedute: `RUNE_DAI_FLAG` nel cronista (§3.2; `fix-sito/`, prova `svm_D`).
4. La sintesi di `rune_restituite` anticipava dove e da chi sta la Runa dell'Onore: riscritta, con l'indizio vago (§3.2; `fix-sito/`).
5. La fonte del traguardo `conservatorio` citava righe vecchie dei listati di Kenneth e Ariana: la scrive `dati_f61.py` (`fix-sito/`).
6. In ScummVM Ariana non arriva alla taverna se il suo posto resta sullo schermo: è Nuvie (`L:actor.lua:2022-2032`), quindi la correzione nella F6.7 (§3.1; `fix-rifiniture/`, punto 1).
7. Il `GIVE` dell'originale con la qualità non era provato nell'ordine inverso: provato (g2) (`fix-rifiniture/`, punto 2).

**Riprovato alla chiusura** (8/10/2026, notte, in sola lettura sul progetto): `build/ul6` è identica, file per file, a una `u6it.py build --out` fatta in scratch dai listati e dal `.po` di oggi, e il suo `SAVEGAME` e `CONFIG.U6` sono quelli di prima della build (md5 di `fix-dialoghi/savegame_build_prima.md5`); `qa.py traduzione/dialoghi.po` dà 0 errori e 13 avvisi; `roundtrip.py` 200 listati, 0 falliti; `test_build.py` «TUTTO OK»; `test_u6interp.py` 69 prove su 69, e tutti i 227 listati (200 di `src/`, 27 di `mod/`) girano; `genera_album.py`, rifatto in una copia, dà 300 coppie e un `album.json` identico a quello del sito; `dati_f61.py` senza `--scrivi` risponde «già così» per catalogo e indizi; il banco del cronista dà 8 prove storiche su 8 e 14 della F6.1 su 14 (345 controlli).

### 4.6 Le prove della F6.2 (9 ottobre, notte e mattina)

Come per la F6.1 (§4.5): copie in scratch, ciascun lavoro sul suo Xvfb; una copia del binario `scummvm-it/scummvm` (sha1 `4d4fd3d31c1a`, «Oct 8 2026 13:51:01») e i salvataggi del banco dallo slot «Salvataggio Originale»; il cronista vero su copie del sito. Processi chiusi per PID, copie cancellate. Il materiale resta in `f6/prove/f62/`, privato come il resto di `prove/`; ogni cartella ha un `LEGGIMI.txt`, tranne `col-rifiniture/`, `col-sito/` e `fix-rifiniture/`, che hanno solo script ed esiti. Scenari nuovi del banco: `f62_corte`, `f62_lb_prima`, `f62_lb_chiave`, `f62_soglie_29`, `_30` e `_50`, `f62_citta_a`, `f62_citta_b` (`dialoghi/scenari/`), `f62_lb_lingua_karma` (`sito/scenari/`), i quattro `f62col_*` del collaudo ScummVM (`col-scummvm/scenari/`) e `fx_citta1` della correzione dei dialoghi (`fix-dialoghi/scenari/`).

| Lavoro | Motore | Che cosa | Esito |
|---|---|---|---|
| Dialoghi (`dialoghi/`) | interprete e ScummVM | i 14 listati con `u6interp.py` (ogni reazione la prima volta e non la seconda, una per conversazione con la priorità giusta, le condizioni false, il karma a 49 e 50, a 29 e 30, Nystul ogni volta, Anya dopo Matt, le rune nelle borse); in ScummVM la corte, le città e la bugia ad Anya | fatti; build vera rifatta (`SAVEGAME` e `CONFIG.U6` identici) |
| Sito e cronista (`sito/`) | browser, cronista, ScummVM | `dati_f62.py`; `col_f62.py`, il sito su `php -S` con chromium senza testa ai tre livelli di spoiler (120 controlli su 120, poi 163 su 163 dopo la correzione); una partita ScummVM, `svm_lb_lingua_karma`: la chiave smarrita, R02 con la riga «Lord British sa che parli la lingua dei gargoyle.», R03 con «Le malelingue», poi niente; le righe nel diario in gioco (J) | fatti |
| Rifiniture (nessuna cartella) | documenti | le note datate in `f6/motore.md`, `f6/missioni.md`, `f6/prove/f61/dialoghi/po_f61.py`, `f6/prove/interprete/confronta.py`, la docstring di `genera_album.py` (300 coppie), `mappa/studio/traguardi_verificati.md:11` (150 traguardi, 32 missioni, 167 passi, alla F6.1) | fatte |
| Collaudo ScummVM (`col-scummvm/`) | ScummVM | le stesse reazioni una volta sola, con i `CONV-*.json` e il registro: corte, città A e B, Anya col permesso e con la bugia, R09 dopo la scena di Matt, R01 con le tre rune in custodia, le soglie, il karma che risale e ricade dopo un caricamento (nessuna seconda riga), quattordici voci già sentite al caricamento e R02 dal vivo; le regressioni di Matt, delle rune e di Shubin; i siti di prova nel browser (312 controlli su 312) | nessun difetto |
| Collaudo sito (`col-sito/`) | `php -S`, chromium senza testa, cronista vero | `reazioni.json` contro i listati, il banco con `--radice` e `--prima-f62`, le partite già avviate (§5.1), i tre livelli di spoiler, le fonti del catalogo e dell'indizio (`fonti_f62.py`) | sei difetti: uno medio, cinque bassi |
| Collaudo rifiniture | documenti e prove | ogni nota rifatta sui file e sulle prove citate | due difetti, bassi |
| Correzioni (`fix-dialoghi/`, `fix-sito/`, `fix-rifiniture/`) | ScummVM, browser | ogni difetto riprodotto prima di correggerlo, poi riprovato con la stessa prova | corretti tutti tranne due (sotto, 6 e 7): `app.js`, che nessun lavoro aveva fra i suoi file, e le fonti di `dati_f62.py`, arrivate alla correzione delle rifiniture, che non poteva toccare un file del sito |

**I difetti trovati dai collaudi**, e dove sono corretti:

1. Dopo R12, R13, R14 e R17 la risposta a «runa» (con Nomaan anche «tana») diceva ancora la runa perduta, subito dopo che il personaggio l'aveva riconosciuta. Corretto con le cinque varianti del §3.3, provate con l'interprete e in ScummVM; build vera rifatta (`fix-dialoghi/`).
2. La nota in fondo a «Ti ha parlato di…» parlava del karma anche a chi non aveva sentito nessuna reazione al karma, con lo spoiler a «Nessuno» e «Prudente» (collaudo sito, medio). Ora guarda solo le voci mostrate (`fix-sito/`).
3. La stessa nota diceva «una volta sola» anche per R07 di Nystul, che si ripete a ogni visita (`fix-sito/`).
4. Con «Tutto», la scheda di Anya mostrava i codici R09 e R10; ora la seconda voce dice «in alternativa alla voce sopra: ne sentirai una sola», anche negli Annali (`fix-sito/`).
5. «Ti ha parlato di… / Della lingua dei gargoyle»: la voce ora perde la preposizione e tiene l'articolo, e `dati_f62.py` controlla la forma degli argomenti (`fix-sito/`).
6. La Mappa non ha il tipo `reazione` in `TIPI_EVENTO` (`W:assets/app.js:1799-1805`): i segni della «via percorsa» prendono la tessera 691 e i popup dicono «Reazione» invece di «Voci». **Non corretto**: `app.js` non era un file del lavoro sul sito. Basta aggiungere `reazione: ['Voci', 403]`, come in `W:assets/diario.js:36`.
7. Le fonti di due voci scritte da `dati_f62.py` non tornano col verificatore del collaudo (`col-sito/fonti_f62.py`): «Sulla bocca di tutti» cita per R09 e R10 la sola riga `A015_Anya.u6s:50`, mentre il `SETF` di R10 è a `:45`; l'indizio di `otto_rune` cita `A005_Lord_British.u6s:113`, mentre i bit di custodia sono nel secondo `IF`, a `:116`. **Non corretto**: il difetto è arrivato alla correzione delle rifiniture, che non poteva toccare un file del sito; la correzione proposta è in coda a questo paragrafo. Le fonti non si vedono nel sito.
8. `mappa/studio/traguardi_verificati.md:11` citava per numero righe di `mappa/cronista.py` che la F6.2 ha spostato: ora cita il punto per nome (`fix-rifiniture/`, collaudo rifiniture).
9. `f6/missioni.md:439` diceva ancora «non provato» per `DELETE` da una borsa: ha la nota datata a `:440` (`fix-rifiniture/`).

Per il difetto 7 la correzione delle rifiniture propone: in `f6/prove/f62/sito/dati_f62.py`, funzione `traguardi()` (`:440`), una fonte per ogni riga di `SETF` («`A015_Anya.u6s:50` (R09: SETF 6); `A015_Anya.u6s:45` (R10: SETF 6)»); in `indizi()` (`:486`), l'intervallo dall'`IF` al `SETF` («`A005_Lord_British.u6s:113-118`»); poi la regex del banco del cronista, che oggi legge un numero solo, deve accettare un intervallo.

**Riprovato alla chiusura** (9/10/2026, mattina, in sola lettura sul progetto): `build/ul6` è identica, file per file, a una `u6it.py build --out` fatta in scratch dai listati e dal `.po` di oggi; `qa.py traduzione/dialoghi.po` dà 0 errori e 13 avvisi (10914 voci, 9820 tradotte); le voci nuove rispetto a prima della F6.2 sono 27, nessuna tolta o cambiata; `roundtrip.py` 200 listati, 0 falliti; `test_build.py` «TUTTO OK»; `test_u6interp.py` 69 prove su 69, e tutti i 239 listati (200 di `src/`, 39 di `mod/`) girano; `genera_album.py`, rifatto in una copia, dà 300 coppie e un `album.json` identico a quello del sito; `controlla_traguardi.py` «tutto torna»; `dati_f62.py` senza `--scrivi` risponde «già così» per `reazioni.json`, catalogo e indizi (con l'avviso voluto su R01, diversa dalla bozza); il banco del cronista dà 8 prove storiche su 8, 14 della F6.1 su 14 e 12 della F6.2 su 12 (654 controlli). Due cose non tornano, tutte e due nelle fonti, che il sito non mostra: `dati_f61.py` senza `--scrivi` dice «indizi.json: da scrivere», perché le voci nuove del `.po` hanno spostato di 20 righe la citazione dell'indizio `rune_restituite/onore` (`traduzione/dialoghi.po:20427`, `20432` → `20447`, `20452`); e il difetto 7. *Aggiornato il 9/10/2026, prima della F6.3:* tutte e due corrette (§5.0, «Che cosa resta dopo la F6.2»).

### 4.7 Le prove della F6.3 (9 ottobre, mattina)

Come per la F6.2 (§4.6): copie in scratch, ciascun lavoro sul suo Xvfb; una copia del binario `scummvm-it/scummvm` (sha1 `4d4fd3d31c1a`) e i salvataggi del banco dallo slot «Salvataggio Originale»; il cronista vero su copie del sito. Processi chiusi per PID, copie cancellate. Il materiale resta in `f6/prove/f63/`, privato come il resto di `prove/`. Hanno un `LEGGIMI.txt` `dialoghi/`, `sito/`, `cronista/`, `fix-dialoghi/` e `fix-cronista/`. Come chiedeva il lavoro, tre collaudi hanno lasciato i loro script in `f6/prove/f62/`: `col-scummvm/f63/` (con `LEGGIMI.txt`), `col-sito/f63/` e `col-eseguibili-cronista/`, questi ultimi due con soli script ed esiti.

Scenari nuovi del banco:
- in `f63/dialoghi/scenari/`: `f63_fuoco_fatuo`, `f63_skara_vicini` e `_vicini2`, `f63_skara_michael`, `f63_compagni`, `f63_compagni_chuckles` e `f63_karma_49`, `_50`, `_15`;
- in `f63/sito/scenari/`: `f63_sito_skara`, `f63_sito_marney`;
- i tre `f63col_*` del collaudo ScummVM, in `f62/col-scummvm/f63/scenari/`.

| Lavoro | Motore | Che cosa | Esito |
|---|---|---|---|
| Dialoghi (`dialoghi/`) | interprete e ScummVM | i 10 listati con `u6interp.py` (`interp/percorsi.txt`): ogni reazione la prima volta e non la seconda; R17 prima di R18; Michael affrontato senza Quenton in pace, cioè R21-R23 sì e R18-R20 no; le varianti solo col bit acceso; il karma a 49, 50 e 39 per i compagni e a 29, 30 e 19 per Chuckles. I rapporti completi danno nessun avviso. In ScummVM: `f63_skara_vicini` e `_vicini2`, `f63_compagni_chuckles`, `f63_karma_50`, `f63_karma_15`, e R26 dopo un incontro vero (§4.2) | fatti; build vera rifatta (`SAVEGAME` e `CONFIG.U6` identici, `md5_prima_build.txt` e `md5_dopo_build.txt`) |
| Sito (`sito/`) | browser, cronista, ScummVM | `dati_f62.py` esteso; prima dei listati veri, `finto_f63.py` con listati finti dalle bozze, per provare generatore, banco e pagine; `col_f63.py`, il sito su `php -S` con chromium senza testa ai tre livelli di spoiler (315 controlli su 315); due partite ScummVM col cronista vero (`svm_skara_compagni`, `svm_marney`) | fatti |
| Cronista (`cronista/`) | banco | «Comincia il viaggio» per la partita appena creata; il nome del sotterraneo nell'indice dei salvataggi (§5.0, F6.3) | fatti |
| Collaudo ScummVM (`f62/col-scummvm/f63/`) | ScummVM | **skara**, **comp**, **corte** (la F6.2 con R24 e R27), **mich**, **wisp**, **rune**. In **wisp** un incontro vero col fuoco fatuo, che in ScummVM è l'attore temporaneo 204: il byte 201 passa a 0x01, poi R26. `testi.py`: le 14 reazioni e le 15 varianti nel registro delle conversazioni uguali a `dialoghi.po`. I siti di prova: 224 controlli su 224 e 109 su 109. Una build dello stato di prima confrontata voce per voce: in `CONVERSE.A` cambiano solo le voci 2, 3, 4, 10, 82-86 e 89, `CONVERSE.B` è identico, e `u6it_cut.tab` cambia solo nel congedo della zingara | nessun difetto |
| Collaudo sito (`f62/col-sito/f63/`) | `php -S`, chromium senza testa, cronista vero | `reazioni.json` contro i listati; i generatori «già così»; il verificatore del sito (388 controlli su 388); le fonti del catalogo (`fonti_f63.py`, e `fonti_f62.py` della F6.2) | un difetto, basso |
| Collaudo cronista (`f62/col-eseguibili-cronista/`) | banco | il banco con la macchina carica | un difetto |
| Correzioni (`fix-dialoghi/`, `fix-cronista/`) | ScummVM, banco | ogni difetto riprodotto prima di correggerlo, poi riprovato con la stessa prova | corretti tutti; build vera rifatta |

**I difetti trovati dai collaudi**, e dove sono corretti:

1. R21 di Yorl apriva con «Stringe il gancio», che dopo il saluto del ritorno non torna. Ora «Stringe i pugni» (§3.3); provato al ritorno e al primo incontro, con «stivius» subito dopo. Build vera rifatta (`fix-dialoghi/`). **Va approvato**: la battuta era nell'elenco deciso.
2. La prova `sotterranei_come_ingressi` del banco diventava rossa a caso con la macchina carica. Ora il tempo si misura in CPU (`fix-cronista/esito_tempo_sotterranei.txt`).
3. La frase del congedo della zingara, in ScummVM, stava in `scummvm_extra.po`, che vince su `scummvm.po` (`tools/u6it.py:754-756`). Corrette tutte e due: «si apre ai vostri piedi, nobile » (`traduzione/scummvm_extra.po:78`, `scummvm.po:2421`). Provato in ScummVM fino al congedo (`fix-cronista/esiti_scummvm/`).
4. `f62/col-sito/fonti_f62.py`, il verificatore delle fonti della F6.2, si fermava con IndexError sulle fonti che dicono la fase (collaudo sito). Ora riconosce le tre forme: 33 controlli, nessuna fonte che non torna (`fix-cronista/esito_fonti_f62.txt`).

**Riprovato alla chiusura** (9/10/2026, tarda mattina, in sola lettura sul progetto). Dopo l'ultima build vera (09:21:28) non è cambiato nulla che entri nel gioco: listati, `.po` e `tools/u6it.py` sono tutti più vecchi. Quindi la build vera non è stata rifatta.
- `build/ul6` è identica, file per file, a una `u6it.py build --out` fatta in scratch; il suo `SAVEGAME` e il `CONFIG.U6` hanno gli md5 di `f63/fix-dialoghi/md5_prima_build.txt`.
- `qa.py traduzione/dialoghi.po`: 0 errori e 13 avvisi, su 10943 voci di cui 9849 tradotte. Rispetto a prima della F6.3 le voci nuove sono 29, nessuna tolta o cambiata.
- `roundtrip.py`: 200 listati, 0 falliti. `test_build.py`: «TUTTO OK», 36 controlli. `test_u6interp.py`: 69 prove su 69, e tutti i 248 listati girano (200 di `src/`, 48 di `mod/`).
- `genera_album.py`, rifatto in una copia: 300 coppie e un `album.json` identico a quello del sito. `controlla_traguardi.py`: «tutto torna».
- `dati_f61.py` e `dati_f62.py` senza `--scrivi`: «già così» per tutti i loro file, con l'avviso voluto su R01.
- Il banco del cronista: storiche 8 su 8, F6.1 14 su 14, F6.2 12 su 12, F6.3 6 su 6.
- Le misure di `misura.py` (§2.4).
- Il sito, confrontato in sola lettura con la cartella del sito (`U6_SITO`, di serie `sito/`): differiscono solo `dati/catalogo.json`, `dati/indizi.json` e `dati/reazioni.json`.

### 4.8 Le prove della F6.4 (9 ottobre, mattina e pomeriggio)

Come per la F6.3 (§4.7): copie in scratch, ciascun lavoro sul suo Xvfb (`:71`, `:72`, `:81`, `:82`, `:91`, `:92`); una copia del binario `scummvm-it/scummvm` (sha1 `4d4fd3d31c1a`) e i salvataggi del banco dallo slot «Salvataggio Originale»; il cronista vero su copie del sito. Processi chiusi per PID, copie cancellate. Il materiale resta in `f6/prove/f64/`, privato come il resto di `prove/`: hanno un `LEGGIMI.txt` `dialoghi-a/`, `dialoghi-b/`, `sito/`, `documenti/`, `fix-dialoghi/` e `fix-sito/`; `chiusura/` ha le misure e il banco della chiusura. Due collaudi hanno lasciato i loro script in `f6/prove/f62/`: `col-scummvm/f64/` (con `LEGGIMI.txt`) e `col-sito/f64/`; il collaudo dei documenti è in `f6/prove/f62/col-documenti/`. Questi ultimi due hanno solo script ed esiti.

Scenari nuovi del banco:
- in `f64/dialoghi-a/scenari/`: `f64a_cove`, `f64a_lazeena` (dal salvataggio di dopo `f64a_cove`), `f64a_gargoyle`, `f64a_gargoyle_due`, `f64a_heftimus`;
- in `f64/dialoghi-b/scenari/`: `f64b_a_runa`, `f64b_b_fiori`, `f64b_c_tesoro`, `f64b_c2_homer`, `f64b_d_giustizia`;
- i tre `f64col_*` del collaudo ScummVM, in `f62/col-scummvm/f64/scenari/`;
- `fix_sylaina_rc`, `fix_sylaina_rc2` e `fix_penumbra` della correzione dei dialoghi, in `f64/fix-dialoghi/scenari/`.

| Lavoro | Motore | Che cosa | Esito |
|---|---|---|---|
| Dialoghi, prima metà (`dialoghi-a/`) | interprete e ScummVM | gli otto listati con `u6interp.py` (`interp/percorsi.txt`): Artegal la prima volta e poi il mormorio; Lazeena senza e con il messaggio; il Fabbricante senza statue, con due e con tre; il contorno; Heftimus con 9, 10 e 50 monete. In ScummVM: `f64a_cove`, `f64a_lazeena`, `f64a_gargoyle`, `f64a_gargoyle_due`, `f64a_heftimus` | fatti; nessun avviso dell'interprete |
| Dialoghi, seconda metà (`dialoghi-b/`) | interprete e ScummVM | gli otto listati con `u6interp.py` (33 percorsi): Manrel con la runa addosso e in una borsa, coi fiori addosso e in borsa, «lo spero»; Penumbra; Karina col saluto, la risposta di sempre e le bugie; Sylaina con la tavola, col bit 4 di Homer, col solo mantello, il dono con troppo oro e con 0; de Hugh, Koranada, Lenora, Boskin. In ScummVM le partite A-D (`f64b_*`) | fatti; nessun avviso dell'interprete |
| Sito (`sito/`) | browser, cronista | `dati_f64.py`; `agenda_node.js` (le agende del sito con node: 59136 confronti su 176 PNG, nessuna differenza); 19 ricette degli indizi espliciti con l'interprete; il sito su `php -S` con chromium senza testa ai tre livelli di spoiler (189 controlli su 189) | fatti |
| Documenti rimasti dalla F6.3 (`documenti/`) | documenti, banco | le note datate in `mappa/studio/TELEMETRIA.md` §5 e §6, `f6/fili.md:264`, `mappa/ricerca/revisione.md:237`, `f6/prove/f62/sito/LEGGIMI.txt`, `f6/prove/f63/dialoghi/LEGGIMI.txt`; `mappa/telemetria.py:420`, `migra()` che apre una sessione anche su «Comincia il viaggio» | fatti |
| Collaudo ScummVM (`f62/col-scummvm/f64/`) | ScummVM | le partite `heft`, `cove`, `laz`, `garg` e `g2`, `ra`, `rb`, `rc`, `rc2`, `rd`, `fili` (4/6 al caricamento, poi «Fili ricuciti» dal vivo, una volta; un salvataggio e un caricamento senza karma né righe doppie), `orig` (i rami dell'originale dei listati toccati), `snome`. Le 62 battute nuove nei registri delle conversazioni, uguali al `.po`; `CONVERSE.A/B` contro `build/ul6`: cambiano solo le 16 voci della F6.4. I siti di prova nel browser ai tre livelli | tre difetti |
| Collaudo sito (`f62/col-sito/f64/`) | `php -S`, chromium senza testa, banco | il banco intero e con `--prima-f64`; i generatori «già così»; l'album rifatto; il verificatore completo del sito rifatto, le sonde (`sonde_f64.py`), le fonti (`fonti_f64.py`) e le parole degli indizi (`parole_f64.py`) | quattro difetti: uno medio, tre bassi |
| Collaudo documenti (`f62/col-documenti/`) | documenti, banco | ogni nota contro i file e le prove che cita; `migra()` su una cronaca scritta dal cronista vero (col `telemetria.py` di oggi le tre sessioni tornano, con quello di prima mancano le due «Comincia») | un difetto, minore (sotto, 7) |
| Correzioni (`fix-dialoghi/`, `fix-sito/`) | ScummVM, browser | ogni difetto riprodotto prima di correggerlo, poi riprovato con la stessa prova | corretti i primi sei; build vera rifatta (14:17) |

**I difetti trovati dai collaudi**, e dove sono corretti:

1. «La Colomba di Cove» e «Le due sorelle» restavano a 2 passi su 3, aperte, se il filo si chiudeva senza aver chiesto il nome a Lazeena o a Karina: i passi `lazeena` e `karina` volevano il bit 0, che accende solo la parola «nome» (collaudo ScummVM, partita `snome`). Ora valgono col bit 0 oppure col bit 1 (`fix-sito/`). Riprovato col cronista vero: 3/3 e compiute ai tre livelli.
2. La scheda dei Personaggi dell'artigiano gargoyle diceva, a ogni livello di spoiler, la riga di dopo la chiusura di «Troppo tardi?» (collaudi ScummVM e sito; medio): `genera_album.py` prendeva il primo ramo di «job», ora la variante. Ora salta il ramo di un `IF` sul bit del personaggio stesso (§2.2, regola 16; `fix-sito/`). Sui 200 listati l'unico caso è `B073_Goodscrafter.u6s:117`; cambia solo la voce 172, che torna come prima della F6.4.
3. La domanda del dono «Quanto le date? » occupa 16 delle 17 colonne della pergamena, e una somma di due cifre si spezzava su due righe, «3» e sotto «0» (collaudo ScummVM; basso). Vale anche per Penumbra, con la stessa traduzione (`mod/converse/A041_Penumbra.u6s:126-226`). Il motore manda a capo a riga piena mentre si scrive (`N:gui/widgets/msg_scroll.cpp`, `input_buf_add_char()` e `parse_token()`). Ora «Quanto oro le date? », che va a capo prima di «date?» e lascia 11 cifre sulla seconda riga, come l'inglese (`traduzione/dialoghi.po:10645`, `41150`; nessun listato). `fix-dialoghi/verifica_prompt.py` rifà l'a capo su ogni domanda seguita da `INPUT`: prima due si spezzavano, ora nessuna. Riprovato.
4. Il chiaro dell'indizio di Artegal non dice il nome, ma la riga «Dove» diceva «Da Artegal», perché il Diario nomina il personaggio del posto (collaudo sito; basso). Ora il posto è la casella di Cove senza il personaggio (`fix-sito/`).
5. Il luogo di «Le due sorelle» diceva Moonglow, dove sta la sorella, cioè il passo nascosto (collaudo sito; basso). Ora «Fra gli zingari» (`fix-sito/`).
6. `dati_f64.py` avvisava a torto che il bit 40/7 non era nel piano del sito (collaudo sito; basso): è il bit originale dei fiori affidati, che la condizione di `fiori_per_beyvin/fiori` legge. Ora il confronto con gli elenchi dei dialoghi conosce anche i bit che le condizioni leggono, e confronta lo stato del §2.3 (`fix-sito/`).
7. Il collaudo dei documenti ha trovato un difetto minore, ma il suo testo non è arrivato né alla correzione né alla chiusura: **non è corretto**, e va riletto nel resoconto di quel collaudo. Tutto il resto dei documenti torna, con le righe citate.

**Riprovato alla chiusura** (9/10/2026, pomeriggio, in sola lettura sul progetto). Dopo l'ultima build vera (14:17:48, rifatta da `fix-dialoghi/`) non è cambiato nulla che entri nel gioco: listati, `.po`, narrazione e `tools/u6it.py` sono tutti più vecchi. Quindi la build vera non è stata rifatta.
- `build/ul6` è identica, file per file, a una `u6it.py build --out` fatta in scratch (sotto il lucchetto del `.po`); `SAVEGAME` e `CONFIG.U6` hanno gli md5 di `f6/prove/f64/fix-dialoghi/prima/md5_savegame_config.txt` (71 file). La build delle 14:17 ha preso anche `traduzione/scummvm.po` e `scummvm_extra.po` delle 14:09, con la seconda parte del congedo della zingara riallineata (decisione del 9/10, §7): «sorriso arcano» in `u6it_cut.tab`.
- `qa.py traduzione/dialoghi.po`: 0 errori e 13 avvisi, gli stessi di prima della F6.4, su 11011 voci di cui 9917 tradotte. Rispetto a prima della F6.4 le voci nuove sono 68, nessuna tolta; una traduzione cambiata (Penumbra, difetto 3) e quattro commenti.
- `roundtrip.py`: 200 listati, 0 falliti. `reloc_test.py`: 400 prove, 0 divergenti. `test_build.py`: «TUTTO OK», 36 controlli. `test_u6interp.py`: 69 prove su 69, e tutti i 261 listati girano (200 di `src/`, 61 di `mod/`).
- `dati_f61.py`, `dati_f62.py` e `dati_f64.py` senza `--scrivi`: «già così» per tutti i loro file, con l'avviso voluto su R01 e nessun altro. `genera_album.py`, rifatto in una copia: 310 coppie e un `album.json` identico a quello del sito. `controlla_traguardi.py`: «tutto torna».
- Il banco del cronista: storiche 8 su 8, F6.1 14 su 14, F6.2 12 su 12, F6.3 6 su 6, F6.4 11 su 11 (`f6/prove/f64/chiusura/esito_banco_cronista.txt`). Con `--prima-f64` la F6.4 passa 2 prove su 11, come atteso.
- Le misure di `misura.py` (§2.4).
- Il sito, confrontato in sola lettura con la cartella del sito (`U6_SITO`, di serie `sito/`): differiscono solo `dati/album.json`, `dati/catalogo.json`, `dati/indizi.json`, `dati/manuale.json` e `dati/reazioni.json`.

### 4.9 Le prove della F6.5 (9 ottobre, pomeriggio e sera)

Come per la F6.4 (§4.8): copie in scratch, ciascun lavoro sul suo Xvfb (`:71`, `:72`, `:73`, `:74`, `:81`, `:82`, `:83`, `:92`, `:93`). Una copia del binario `scummvm-it/scummvm` della F6.5 (sha1 `f23e99d4b769`) e, per confronto, quello della F6.4 (`4d4fd3d31c1a`), con i salvataggi del banco dallo slot «Salvataggio Originale»; esiti dal `vivo.json`, dalle conversazioni registrate e dall'autosalvataggio. Il cronista vero su copie del sito. Processi chiusi per PID, copie cancellate. Il lavoro è stato interrotto dal riavvio della sessione, alle 18:37 circa: i collaudi rimasti hanno rifatto la build di prova in scratch e ripreso. La build rifatta ha dato gli stessi `CONVERSE` di prima del riavvio, e i file del progetto non erano a metà.

Il materiale resta in `f6/prove/f65/`, privato come il resto di `prove/`: hanno un `LEGGIMI.txt` `dialoghi-a/`, `dialoghi-b/`, `motore/`, `registri/` (con la correzione in coda e in `fix/`) e `fix-motore/`; `chiusura/` ha le misure, il banco, gli md5 e gli esiti degli strumenti della chiusura. Tre collaudi hanno lasciato il loro materiale in `f6/prove/f62/`: `col-scummvm/f65/` (con `LEGGIMI.txt`), `col-motore/` e `col-registri/` (solo script ed esiti; l'albero pulito in `col-motore/esiti/albero_pulito.txt`).

| Lavoro | Motore | Che cosa | Esito |
|---|---|---|---|
| Consegne, Charlotte, Mortude (`dialoghi-a/`) | interprete e ScummVM | i sette listati con `u6interp.py` (`interp/percorsi.txt`); 32 scenari `f65a_*`, con la borsa nella borsa fatta da `prepara_f65a.py --annida`. In ScummVM 34 prove: le cinque consegne con l'oggetto nello zaino, in una borsa, in una borsa nella borsa, il mantello indossato e lo scudo impugnato, e senza l'oggetto; Pridgarm con la 64/13 nella compagnia; il seguito di Ephemerides con la spada di vetro; Charlotte con la lana a un compagno, a due, in una borsa; Mortude; le domande di Anya e Nomaan. Pridgarm anche col binario della F6.4 | fatti; nessun difetto |
| La resurrezione pagata (`dialoghi-b/`) | interprete e ScummVM | i sei listati con `u6interp.py`, 11 percorsi per guaritore; gli scenari r1 nei sei guaritori (il corpo con 65 monete nella borsa di Dupre, il prezzo sciolto), r2 (il corpo nello zaino, le 400 nella borsa), r3 (le 400 dentro il corpo), r4 (la colletta), r5 (la compagnia povera) | fatti |
| Il motore (`motore/`) | ScummVM e interprete | la D52 (a), `match_quality`: compilata senza avvisi, la patch provata su un albero pulito. Nel gioco coi due binari: Pridgarm (le due chiavi nei due ordini, dentro e fuori dalle borse; la lettera 152/121), Lord British, Dr Cat, il fuoco fatuo (a mano), Quenton, Manrel e Papà, e Cullen e Shubin che non devono cambiare; i quattro casi `d31_*` col listato nuovo di Pridgarm. `u6interp.py` con le regole nuove (79 prove) | fatti |
| I registri (`registri/`) | documenti, sito, ScummVM | le fonti di 25 voci del catalogo e degli indizi (`dati_f65.py`); il gruppo F6.5 del banco del cronista; Pridgarm in ScummVM col binario nuovo (sg1-sg3) | fatti |
| Collaudo ScummVM (`f62/col-scummvm/f65/`) | ScummVM | 60 partite: le stesse consegne e resurrezioni, più r6 (due corpi) e r7 (due corpi e 414 monete in tutto); Pridgarm, anche il giro intero della lettera e della chiave; i dialoghi della D52 e Fentrissa; le regressioni (la scena di Matt, le rune dalle borse, R09, l'obolo, Tiberius «matt», la comodità «reagenti dai compagni»); il cronista e un sito servito con php | nessun difetto |
| Collaudo del motore (`f62/col-motore/`) | codice, ScummVM e interprete | la correzione riletta riga per riga (i 21 numeri che si impilano sono gli stessi dell'interprete); la patch su un albero pulito (`git archive v2.9.0`, `git apply`, 860 file compilati, nessun avviso in `engines/`); Peer coi binari di prima, di dopo e dell'albero pulito | due difetti |
| Collaudo dei registri (`f62/col-registri/`) | documenti, banco, ScummVM | catalogo e indizi contro i listati e le prove; il banco; `controlla_traguardi.py`; i generatori; la r4 in ScummVM | fatto |
| Correzioni (`fix-motore/`, `registri/fix/`) | interprete, ScummVM, documenti | ogni difetto riprodotto, corretto e riprovato con la stessa prova | corretti tutti |

**I difetti trovati dai collaudi**, tutti fuori dal gioco: il motore e i listati sono risultati giusti.

1. **L'interprete sbagliava le vendite dei maestri d'ascia** (collaudo del motore). Prendeva la scorta del personaggio da `personaggi.json`, che non ha la qualità, e ne faceva una voce sola, buona per qualunque qualità: Peer, con tre «skif», vendeva tre volte l'atto 149/130. Nel gioco vende la 149/130, poi la 149/131, poi «vi ho venduto la mia ultima scialuppa». Ora `tools/u6interp.py` legge la scorta da `ul6/SAVEGAME`, con la qualità di ogni pezzo e nell'ordine dell'inventario (`inventari_pacchetto()`, `:259`; `scorta_png()`, `:302`), e con `--salva-mondo` la passa alla conversazione dopo con lo stesso personaggio. `test_u6interp.py`: 84 prove su 84. Dei 48 listati di chi porta oggetti cambiano solo i rapporti dei quattro maestri d'ascia (`fix-motore/`).
2. **I quattro maestri d'ascia mancavano fra i dialoghi della D52** nei documenti (collaudo del motore). Arty, Peer, Trebor e Fentrissa vendono gli atti con `GIVE 149` e la qualità presa da una tabella `DATA` (`src/converse/A028_Arty.u6s:205`, `mod/converse/A053_Peer.u6s:180`, `mod/converse/A072_Trebor.u6s:183`, `src/converse/B022_Fentrissa.u6s:153`). Col motore di prima, chi comprava una scialuppa faceva perdere al maestro d'ascia l'atto di una nave, e la stessa scialuppa si poteva ricomprare. Ora lo dice `traduzione/bug_originali.md`. Una ricerca su tutti i listati non ha trovato altri dialoghi che passano una qualità.

**Riprovato alla chiusura** (9/10/2026, sera). Dopo l'ultima build vera (14:17, della F6.4) sono cambiati 13 listati di `mod/converse` (15:06 e 16:32) e `traduzione/dialoghi.po` (16:33). Quindi la build vera è rifatta, sotto il lucchetto del `.po` (20:05).
- `SAVEGAME` e `CONFIG.U6` di `build/ul6` hanno gli stessi md5 di prima, 71 file (`f6/prove/f65/chiusura/md5_savegame_config_prima.txt` e `_dopo.txt`). Rispetto alla build della F6.4 cambiano solo `CONVERSE.A` (md5 `c37088684caf3e89dfb30a95e4d68ed4`) e `CONVERSE.B` (`278419a5a365654befde52632e59d102`), uguali a quelli delle build di prova di tutti i lavori e collaudi (sha1 `0bcf2f3b7840` e `e42923028f50` per il collaudo ScummVM). Le tabelle di ScummVM sono identiche.
- `qa.py traduzione/dialoghi.po`: 0 errori e i 13 avvisi di prima, su 11012 voci di cui 9918 tradotte: una voce nuova (Ephemerides), due traduzioni cambiate (Anya, Nomaan). `u6it.py check`: ok.
- `roundtrip.py`: 200 listati, 0 falliti. `reloc_test.py`: 400 prove, 0 divergenti. `test_build.py`: «TUTTO OK», 36 controlli. `test_u6interp.py`: 84 prove su 84, e tutti i 270 listati girano (200 di `src/`, 70 di `mod/`).
- `dati_f61.py`, `dati_f62.py`, `dati_f64.py` e `dati_f65.py` senza `--scrivi`: «già così», con l'avviso voluto su R01 e nessun altro. Non serviva rigenerare: i listati non sono cambiati dopo l'ultimo giro dei generatori, fatto dai registri dopo le 16:33. `genera_album.py`, rifatto in una copia: 311 coppie, `album.json` identico a quello del sito. `controlla_traguardi.py`: «tutto torna».
- Il banco del cronista, dopo la build: storiche 8 su 8, F6.1 14 su 14, F6.2 12 su 12, F6.3 6 su 6, F6.4 11 su 11, F6.5 6 su 6 (`f6/prove/f65/chiusura/esito_banco_cronista.txt`).
- La patch: `tools/scummvm-it.patch` (sha1 `de9433634ac7`, 91 file) è uguale byte per byte a `git diff v2.9.0` di `scummvm-it/`. Il binario `scummvm-it/scummvm` (sha1 `f23e99d4b769`) è aggiornato: nessun sorgente è più recente, e `make -n` non ricompila nulla. `scummvm-it/dati/ultima.dat` è più recente di tutti i Lua (la F6.5 non ne ha toccati).
- Le misure di `misura.py` (§2.4).
- Il sito, confrontato in sola lettura con la cartella del sito (`U6_SITO`, di serie `sito/`): differiscono solo `dati/album.json`, `dati/catalogo.json`, `dati/indizi.json` e `dati/manuale.json`.

### 4.10 Le prove della F6.6 (9 ottobre, sera; 14 ottobre)

Il passo tocca solo il sito e gli strumenti: nessun listato, nessuna build. Le pagine si sono provate su copie del sito in scratch, servite da `php -S` con un router e la CSP di Apache, in chromium senza testa; il cronista era copiato accanto, perché la F6.7 lo tocca in parallelo. Nel gioco solo P-B3 e i casi dubbi del listino: copie del binario della F6.7 in corso (sha1 `edd16ab97de5`, delle 21:06, e `c783fcb1518a`, delle 22:26; il `converse_interpret.cpp` della prima differiva da quello della F6.5 solo in un commento), coi salvataggi del banco dallo slot «Salvataggio Originale». Processi chiusi per PID. Il lavoro si è fermato per il limite d'uso la sera del 9/10, durante le correzioni, ed è ripreso il 14/10. Ogni correzione ha confrontato i suoi file con la copia di prima del suo tentativo (`fix-pagine/prima_fix/`, `fix-traguardi/prima/`; per il generatore una copia nello scratch, descritta in `fix-generatore/LEGGIMI.txt`). Il materiale resta in `f6/prove/f66/`, privato come il resto di `prove/`: hanno un `LEGGIMI.txt` `generatore/`, `pagine/`, `traguardi/`, `col-listino/`, `col-traguardi/`, `fix-generatore/`, `fix-pagine/` e `fix-traguardi/`; `col-pagine/` ha solo gli strumenti; `chiusura/` gli esiti della chiusura.

| Lavoro | Motore | Che cosa | Esito |
|---|---|---|---|
| Il listino (`generatore/`) | interprete e ScummVM | `mappa/strumenti/genera_botteghe.py`, `mappa/manuale/botteghe_correzioni.json`, `W:dati/botteghe.json`; 32 botteghe rilette sul listato; `--controlla` su una radice finta in scratch con tre listati ritoccati (`prova_controlla.py`: segnalati, esce con 1); P-B3 con quattro carichi | fatti |
| Le pagine (`pagine/`) | sito | `U6.Botteghe`, il libro, lo strato, la sezione; il collaudo delle pagine (una partita ScummVM, tre livelli di spoiler, computer e telefono, console e avvisi di PHP): 71 controlli su 71 coi dati di prova, 59 su 59 col file vero; `botteghe_node.js`, la regola in node sui dati veri, 18 su 18 | fatte |
| I traguardi (`traguardi/`) | sito, cronista, interprete | le nove voci di `W:dati/traguardi_nuovi.json`, `controlla_traguardi.py`, `traguardi_verificati.md`, il gruppo F6.6 del banco del cronista; `verifica_condizioni.py` (ogni PNG delle condizioni eseguito con l'interprete, gli eventi passati ad `aggregati.contributi()`): 33 su 33, poi 32 su 32 dopo la correzione, perché Budo non ha più una metrica; `col_traguardi_f66.py`, la pagina Traguardi: 140 su 140 | fatti |
| Collaudo del listino (`col-listino/`) | interprete | Dr Cat, i sette guaritori, i quattro maestri d'ascia, le sei locande e 25 botteghe a caso (seme 20261009), voce per voce contro i listati; le ore al banco di tutte le 83; nessun dialogo prende oro per un passaggio; `--controlla` su una copia del progetto con sei listati ritoccati | sei difetti |
| Collaudo delle pagine (`col-pagine/`) | sito | `cv.py`, `spoiler_libro.py`, `popup.py`: il DOM intero del libro ai tre livelli, una partita ScummVM, i popup della Mappa | dieci difetti: uno alto, tre medi, sei bassi |
| Collaudo dei traguardi (`col-traguardi/`) | sito, cronista | la pagina Traguardi ai tre livelli, a 1280 e a 375 pixel; il banco; `verifica_condizioni.py` rifatto | due difetti |
| Correzioni (`fix-generatore/`, `fix-pagine/`, `fix-traguardi/`) | interprete, ScummVM, sito | ogni difetto riverificato sui file di oggi, corretto e riprovato con la prova di chi l'aveva trovato | corretti tutti |

**I difetti trovati dai collaudi**, tutti nei dati e nelle pagine: i listati non sono cambiati.

- **Il listino**, sei (`col-listino/LEGGIMI.txt`), corretti (`fix-generatore/LEGGIMI.txt`, punti 1-6):
  1. le cure gratis valgono per chi ha addosso meno del prezzo, non solo per chi non ha monete: Tiberius cura gratis l'Avatar con 29 monete (`cl_tib_29`). Ora `gratis_se` ha `sotto`, il prezzo, e `gratis_sotto()` lo conferma con quattro conversazioni;
  2. il gioco delle perle di Dr Cat c'è da subito: col bit 2 spento, «sfida» porta al Nim (`cl_drcat_sfida`);
  3. la colletta di Fentrissa che non basta lascia senza monete l'ultimo della compagnia (`cl_fentrissa`): è un difetto dell'originale, ora nel listino (§3.8) e in `traduzione/bug_originali.md`;
  4. la sosta nel carro di Wanda e di Andreas si paga una volta per conversazione, non una volta sola: due soste con un «ciao» in mezzo, da 100 a 70 monete (`cl_wanda`);
  5. chi non dà nulla al cane di Kador perde 5 di karma, e la ciotola torna (`cl_kador`: karma da 81 a 76);
  6. mancava la regola delle poste di Dr Cat, con la sua trappola: ora la regola sta nella voce e la trappola in una nota di «Tutto».
- **Le pagine**, dieci. Il più grave: «Che cosa non c'è» diceva da dove viene Armageddon (il traguardo segreto «Il campione gratuito») anche con «Nessuno» e «Prudente», e con «Nessuno» faceva i nomi dei guaritori mai incontrati. Ora ogni voce di quella sezione si legge intera dal suo livello (campo `spoiler`, di serie 2, o il passo di `scopre` o `missione` compiuto), sotto in breve (il testo senza le parentesi), e con «Nessuno» senza i nomi di chi non si è incontrato (`W:assets/manuale.js`). I tre medi: la prova P-B3 svelava il libro di Snilwit a ogni livello (ora si vede quando si vedono intere le voci che la citano); la nota di Le'nard faceva calcolare il minimo della contrattazione (ora con «Prudente» «Si contratta.»); il collegamento «sulla Mappa» del libro apriva il momento sbagliato per Mandrake e gli zingari (ora la prima ora della settimana in cui la bottega apre, col giorno). Dei sei bassi, due stavano nei dati e li ha corretti il generatore (`fix-generatore/LEGGIMI.txt`, punti 7 e 8): le descrizioni delle insegne nel cartiglio dicevano troppo a ogni livello, e nel testo c'era gergo di lavoro («F6.5», «bit»). Gli altri sono corretti nelle pagine (`fix-pagine/`, i `.diff` accanto al `LEGGIMI.txt`).
- **I traguardi**, due (`fix-traguardi/LEGGIMI.txt`):
  1. «Lo sconto dei soci», nella prima stesura `tutte[flag 115/7, acquisti/115]`, scattava anche per una torcia comprata a prezzo pieno prima di entrare nella gilda, perché `tutte` non guarda l'ordine e `acquisti` non guarda il prezzo. Ora è come nella proposta e nella D41 (a): il solo bit 7 di Budo, gruppo 1, spoiler 1. Il bit lo accende solo Budo, quando accoglie nella gilda (`src/converse/B016_Budo.u6s:92`, dopo la promessa dello sconto a `:89`), e con quel bit i prezzi sono quelli scontati (`:196-213`). La voce ripete «Collega di gilda» del catalogo (`W:dati/catalogo.json:4684`), come la D41 (a) accetta;
  2. il 246 dei traguardi era rimasto in tre testi: `mappa/LEGGIMI.md` è corretto; restano due commenti, in `W:assets/traguardi.js:2` e `mappa/strumenti/estrai_grafica.py:963`.

**La prova P-B3** (9/10/2026). Dr Cat compra il libro di Snilwit (151, qualità 70) per 10 × ((`CANCARRY` + `WEIGHT(151, 1)`) / `WEIGHT(88, 10)`), al più 200, e sotto 50 lo rifiuta (`src/converse/B011_Dr__Cat.u6s:592-620`). In ScummVM `CANCARRY` e `WEIGHT` sono una ricostruzione, con un FIXME (`N:core/converse_interpret.cpp:969-983`). Quattro salvataggi del banco: l'Avatar, forza 23 e portata 46 pietre, accanto a Dr Cat al banco alle 13 del 4 luglio (4º giorno: Taynith è a Trinsic), col libro nello zaino e un carico diverso. In tutti i casi il libro passa e il bit 2 di Dr Cat si accende.

| Carico | Originale | ScummVM | Interprete (pesi veri) |
|---|---|---|---|
| solo il libro (libere 43,4 pietre) | 200 | 200 | 200 |
| il libro e altri 43 libri (libere 0,4) | 140 | 140 | 140 |
| il libro e 4295 monete (libere 0,45 in ScummVM) | 150 | 140 | 140 |
| il libro e 4335 monete (libere 0,05 in ScummVM) | 110 | 100 | 100 |

La formula è la stessa: senza monete addosso ScummVM paga come l'originale. Con molte monete l'originale paga 10 monete in più: torna con tutti e quattro i carichi che l'originale conti il peso dell'oro a decimi di pietra interi, per difetto (4295 monete = 42,9 pietre), e ScummVM coi decimali (42,95). Se l'originale arrotondi ogni pila o il peso totale, questi carichi non lo distinguono. Nel gioco conta poco: il prezzo è 200 finché chi vende ha più di una pietra libera, e il libro si vende una volta sola. Nel listino lo dicono la voce del libro e la sezione delle prove (`prove` di `W:dati/botteghe.json`).

**Riprovato alla chiusura** (14/10/2026; `f6/prove/f66/chiusura/`).
- `genera_botteghe.py`, con la cache e senza (161 secondi): il file rifatto è identico al byte a quello della correzione, e la rigenerazione vera l'ha lasciato uguale (`rigenera_senza_cache.log`). `--controlla`: «tutto torna (83 botteghe, 450 voci)», esce con 0 (`esito_controlla.txt`).
- `controlla_traguardi.py`: «tutto torna»; 255 traguardi, 56 segreti, 12 di carriera, 4 sospesi; per gruppo 97, 67, 5, 2, 84; economia 21 (`esito_controlla_traguardi.txt`).
- `test_u6interp.py`: 84 prove su 84, e i 270 listati girano (`test_u6interp.log`). `tools/u6interp.py` è identico a quello di prima della F6.6.
- Il banco del cronista (`esito_banco_cronista.txt`): tornano le prove storiche e i gruppi dalla F6.1 alla F6.7 (F6.6 4 su 4, 131 controlli su 131; F6.7 12 su 12).
- Le pagine, su due copie del sito in scratch (php su 127.0.0.1:8897 e 8993, chromium senza testa con CDP 9497 e 9593, chiusi per PID). Il collaudo delle pagine: 59 controlli su 59 col file vero e 71 su 71 coi dati di prova, con la regola delle agende della copia (col giorno, come la mette la F6.7). `botteghe_node.js`: 18 su 18. `verifica_pagine.py` della correzione del generatore, ai tre livelli: tutto torna. I popup dello strato: Anya alle 3 «chiusa, apre alle 8», alle 10 «aperta, chiude all'una»; Dr Cat alle 13 del 4º giorno «aperta, chiude alle 20»; console pulita, niente scorrimento orizzontale. `spoiler_libro.py` del collaudatore, con una partita ScummVM: Snilwit non compare più; la sua lista segnala ancora due parole, che non sono difetti. «Armageddon» compare nella frase breve «Nessun mago vende Aiuto né Armageddon», che è la forma proposta dallo stesso collaudo (il nome sta nell'elenco degli incantesimi del manuale originale). «Nim», con «Nessuno», compare nel nome del gioco delle perle di Dr Cat, che c'è da subito e che Dr Cat chiama così alla prima «sfida» (`src/converse/B011_Dr__Cat.u6s:435`). La lista era stata scritta quando il gioco sembrava legato al libro.
- Il sito, confrontato in sola lettura con la cartella del sito (`U6_SITO`, di serie `sito/`): oltre ai file della F6.6 (§5.0) differiscono `dati/catalogo.json` (Mortude in «Di casa a Paws», deciso il 9/10 dopo la F6.5, §7) e `assets/diario.js` (il canto della F6.7).

### 4.11 Le prove della F6.7 (9 e 14 ottobre)

Tutte su copie in scratch, ciascun lavoro sul suo Xvfb, coi processi chiusi per PID: una copia del binario `scummvm-it/scummvm` del momento, con configurazione, salvataggi e XDG in scratch; il gioco da `python3 tools/u6it.py build --out` in scratch, con le tabelle nuove prima della build vera; i salvataggi del banco (§4.4) dallo slot «Salvataggio Originale»; per le agende una copia di `ultima.dat` che a ogni minuto scrive nel registro le posizioni e i lavori dei personaggi seguiti (`dat_traccia.py`); il cronista su copie del sito. Il lavoro si è fermato per il limite d'uso la sera del 9/10 ed è ripreso il 14/10; la carta è ripartita dal tentativo interrotto. Il materiale resta in `f6/prove/f67/`, privato come il resto di `prove/`: hanno un `LEGGIMI.txt` `canto-cronista/`, `m1/`, `m2/`, `m3/`, `fix-cronista/` e `fix-motore/`; i collaudi hanno strumenti ed esiti (`col-scummvm/`, `col-codice/`); `chiusura/` ha gli esiti della chiusura.

| Lavoro | Motore | Che cosa | Esito |
|---|---|---|---|
| Il canto nel cronista (`canto-cronista/`, 9/10) | cronista | `CantoBivacco`, il file, la riga della Cronaca, il tipo `canto` del Diario, il gruppo F6.7 del banco | fatto: 12 prove, 181 controlli |
| Agende e rifiniture (`m1/`, 9/10) | ScummVM | D40, D46, D47, il vento sotto terra, D51, il commento di `match_quality`; la costante del sito | fatte: sette giorni 196 casi su 196, caricamento 28 su 28, Ariana alla taverna, Taynith a Paws, strumenti, finestra di testo, aiuto dei tasti, vento, D51 in cinque casi, il sito 196 su 196 |
| La carta (`m2/`, 14/10) | ScummVM | il tasto W, la sfera, sotto terra e nella Terra dei Gargoyle, gli stili, il colore del mirino, D51, il menu, i tasti non rubati | fatta |
| Il canto nel motore (`m3/`, 14/10) | ScummVM, cronista | la lettura e i controlli del file, il canto dopo la guardia, compagnie di 4 e di 8, il bardo, D51, il menu, lo stile nuovo, il cronista vero | fatto |
| Collaudo ScummVM (`col-scummvm/`) | ScummVM | tutta la F6.7 rifatta col binario del lavoro 3; i 16 casi automatici della F6.5 (stesso dialogo, karma, flag, inventari e registro) | tre difetti |
| Collaudo del cronista | cronista, sito | 785 imprese coi nomi veri per tutti i modelli; il Diario in chromium senza finestra | cinque difetti del canto |
| Collaudo del codice (`col-codice/`) | ScummVM, codice | tutto il diff della F6.7; la patch su un albero pulito; l'arrivo con la compagnia una casella più in là; i modificatori; Martian Dreams e Savage Empire dal codice | quattro difetti |
| Correzioni (`fix-cronista/`, `fix-motore/`) | cronista, ScummVM | ogni difetto riprodotto col binario o col cronista di prima, corretto e riprovato con la prova di chi l'aveva trovato | corretti tutti quelli arrivati alle correzioni; uno non è arrivato (sotto) |

**I difetti trovati dai collaudi.**
- **Nel cronista**, cinque, corretti in `mappa/cronista.py` (`fix-cronista/LEGGIMI.txt`): la stessa impresa due volte nella strofa (il primo arrivo a un luogo e il traguardo dello stesso luogo, la discesa e «Nel buio», il livello e «Fama crescente», la nave e «Capitano»); la minuscola dopo il punto; la rima sulla stessa parola («vento» / «vento»); il trattino fuori sillaba («"Disinfestazione-» e «":» da soli); il bardo che canta di sé. Col cronista corretto `strofe_tutte.py` compone 1383 imprese vere e 9564 strofe di due imprese senza difetti; col cronista di prima, 2547 minuscole dopo il punto e 82 rime sulla stessa parola.
- **Nel motore**, sei, corretti (`fix-motore/LEGGIMI.txt`): Ariana non arrivava dopo un caricamento nella stessa sessione, perché la memoria dei tentativi non si svuotava; negli stili con la finestra grande il personaggio fatto entrare oltre la fascia in cui `actor_update_all` muove i personaggi restava fermo fino all'ora dopo (Taynith a 399,609); due personaggi faccia a faccia nella porta di Paws, Ubermon e Taynith, restavano fermi per sempre (nell'originale, con la stessa partenza, Taynith è al suo posto alle 20:21; ora alle 20:14); Maiuscole, Ctrl o Alt premuti da soli chiudevano lo strumento (l'hanno trovato due collaudi); e un tasto tenuto premuto apriva e richiudeva la finestra di testo. Trovato dalla correzione: anche Maiuscole da sola dava «cosa?» e interrompeva «Guarda-».
- **Uno non è corretto**, il quarto del collaudo del codice: le correzioni della D47 (l'aiuto dei tasti, Invio e il blocco della finestra di testo) non guardano il gioco, quindi cambiano anche Martian Dreams e Savage Empire, mentre il compito voleva quei due giochi com'erano. È mostrato dal codice, perché qui non ci sono i loro dati. Il testo dei difetti mandato alla correzione del motore era troncato, e questo non c'era. Valgono per tutti e tre i giochi anche i due cambi aggiunti dalla correzione (le ripetizioni nella finestra di testo, i modificatori da soli). La correzione proposta è metterli sotto `get_game_type() == NUVIE_GAME_U6` (§5.0).

**Riprovato alla chiusura** (14/10/2026; `f6/prove/f67/chiusura/`).
- **Il motore**: `git diff v2.9.0` è uguale a `tools/scummvm-it.patch` (md5 `abb2b1bf85e8`, 101 file; la correzione del motore l'ha applicata su un `git archive v2.9.0` e compilata senza avvisi in `engines/`); `make -n` non ricompila nulla; il binario ha lo sha1 `8f9d19113ad2`; `ultima.dat` (md5 `9a0dfb4b0ea6`) è più recente dei Lua, e i suoi 114 script sono uguali ai sorgenti.
- **La build vera**: `python3 tools/u6it.py build`, sotto lo stesso lucchetto di `gioca.sh`. Rispetto a prima cambiano solo `u6it_msg.tab` e `u6it_gui.tab`; `SAVEGAME` (70 file) e `CONFIG.U6` hanno gli md5 di prima, e la build vera è identica a una `--out` in scratch fatta subito prima. `u6it.py check`: 829 messaggi, 529 testi delle scene, 211 voci dei menu. `qa.py traduzione/dialoghi.po`: 0 errori e i 13 avvisi di prima. `roundtrip.py`: 200 listati, nessuno fallito. `test_build.py`: tutto ok. `msgfmt --check-format` su `scummvm_extra.po` e `scummvm.po` (che la F6.7 non ha toccato): ok.
- **Il Manuale**: prima di rigenerare con `genera_manuale.py`, un confronto senza scrivere ha dato `W:dati/manuale.json` uguale a ciò che il generatore produce, quindi la F6.6 non aveva lasciato altro in sospeso; `incantesimi.json` è identico.
- **Il banco del cronista**: storiche 8 su 8, F6.1 14 su 14, F6.2 12 su 12, F6.3 6 su 6, F6.4 11 su 11, F6.5 6 su 6, F6.6 4 su 4, F6.7 15 su 15; esce con 0.
- Nessuna partita rifatta alla chiusura: le prove nel gioco sono quelle dei lavori, dei collaudi e delle correzioni; quelle della correzione del motore sono fatte col binario finale.

### 4.12 Le prove della F6.8 (14 e 15 ottobre)

Tutte su copie in scratch, ciascun lavoro sul suo Xvfb, coi processi chiusi per PID: una copia del binario del momento, con configurazione, salvataggi e XDG in scratch, `--extrapath scummvm-it/dati`; il gioco da `python3 tools/u6it.py build --out` in scratch, con la colletta corretta prima della build vera; i salvataggi del banco (§4.4) dallo slot «Salvataggio Originale»; il cronista vero su copie del sito. Il lavoro è ripartito dopo un riavvio della macchina: alla ripresa nessun lavoro aveva modifiche a metà. Il materiale resta in `f6/prove/f68/`, privato come il resto di `prove/`: hanno un `LEGGIMI.txt` `fentrissa/`, `sito/`, `motore-a/`, `motore-b/`, `col-scummvm/`, `col-sito/` e `fix-motore/`; `col-codice/` ha strumenti ed esiti; `chiusura/` gli esiti della chiusura.

| Lavoro | Motore | Che cosa | Esito |
|---|---|---|---|
| La colletta di Fentrissa (`fentrissa/`, 14/10) | interprete, ScummVM | `mod/converse/B022_Fentrissa.u6s` (la condizione `LE` a `:231`); 165 conversazioni dell'interprete (compagnie da 1 a 8, l'oro che basta e che non basta, nelle borse, nave e scialuppa); quattro salvataggi del banco; il listino rifatto | fatta: la mod rende a tutti, l'originale sbaglia in 82, proprio le collette che non bastano con almeno due membri e l'ultimo con monete; nel gioco 150 resta 150 (col listato originale 90), 205 resta 205 con le borse (originale 130) |
| Le rifiniture del sito e degli strumenti (`sito/`, 14/10) | sito, interprete | i commenti e il testo della regola vecchia in `W:assets/comune.js`; la tessera 697 in `ICONE['diario']` (`mappa/strumenti/estrai_grafica.py`, `AGGIUNTE`); il libro mastro coi collegamenti alle botteghe (`W:assets/statistiche.js`); i 255 traguardi nei commenti; `mappa/studio/COMPONENTI.md`; `f6/botteghe.md` §8, §10, §15 | fatte: 36 prove su 36 su una copia del sito in chromium; `test_u6interp.py` 86 su 86; `icone.png` rifatto in scratch identico al byte (il sito non è rigenerato: 51 tessere cambierebbero posto, per i traguardi nuovi) |
| Le rifiniture del motore (`motore-a/`, 14/10) | ScummVM | le correzioni della F6.7 sotto Ultima VI; il commento di `canto_bardo`; la pergamena dello stile nuovo; `NEW` di 0; il primo tasto dopo il saluto | fatte; il tasto «perso» è quello che chiude la pausa di pagina, anche nell'originale: non è un difetto |
| Lo slot «Salvataggio Originale» (`motore-b/`, 14/10) | ScummVM, cronista | lo slot protetto (con un vecchio salvataggio nello slot, il gioco inglese, il launcher) | fatto (§3.10) |
| Collaudo ScummVM (`col-scummvm/`, 15/10) | ScummVM | tutto rifatto col binario dei due lavori sul motore: Fentrissa, lo slot da ogni strada (tasto s, Esc, Ctrl+F5, griglia, scorciatoie, autosalvataggio), lo stile nuovo e l'originale, le regressioni F6.1-F6.7 (agende 35 casi su 35, carta, canto, comodità) | un difetto |
| Collaudo del sito (`col-sito/`, 15/10) | sito | 45 prove su una copia del sito con il cronista di oggi: agende, libro mastro ai tre livelli, Fentrissa nel Manuale, il Diario con un canto vero; `genera_botteghe.py --controlla`, `controlla_traguardi.py`, il banco | tre difetti |
| Collaudo del codice (`col-codice/`, 15/10) | codice, ScummVM | il diff della sola F6.8 (16 file, su un `git archive v2.9.0`); la patch su un albero pulito; i vecchi salvataggi e gli altri slot | nessun difetto |
| Correzioni (`fix-motore/`, `fix-sito/`, 15/10) | cronista, ScummVM, documenti | ogni difetto rifatto con la prova di chi l'aveva trovato | corretti tutti e quattro |

**I difetti trovati dai collaudi**, quattro, tutti corretti:
- **il salvataggio rapido sullo slot 1 senza messaggio** (collaudo ScummVM): ora la pergamena dice «Autorizzazione di scrittura negata (Salvataggio Originale)» (`N:nuvie.cpp:426-434`; `fix-motore/LEGGIMI.txt`, punto 2);
- **il «limite noto» di `NEW` di 0** in `tools/README.md` era superato (collaudo del sito): riscritto, con `traduzione/bug_originali.md` (`fix-motore/LEGGIMI.txt`, punto 3);
- **il commento di `TIPI.canto`** in `W:assets/diario.js:41-43` diceva ancora che la tessera 697 sta nel foglio solo per un traguardo (collaudo del sito; `fix-sito/`);
- **due classi della sezione «Botteghe»** di `mappa/studio/COMPONENTI.md` (`.con-compra`, `.sezione-bottega`) erano fra quelle con regole, ma regole non ne hanno (collaudo del sito; `fix-sito/classi_componenti.txt`).

**Riprovato alla chiusura** (15/10/2026; `f6/prove/f68/chiusura/`).
- **La build vera**: `python3 tools/u6it.py build`, alle 10:37. Rispetto a prima cambiano solo `CONVERSE.B` (la colletta; sha1 `d0a2b80189c5`, come la build di prova dei collaudi) e `u6it_gui.tab` (la voce dello slot protetto); `SAVEGAME` (70 file) e `CONFIG.U6` hanno gli md5 di prima (`md5_savegame_prima.txt`, `md5_savegame_dopo.txt`). `u6it.py check`: 829 messaggi, 529 testi delle scene, 212 voci dei menu. `qa.py traduzione/dialoghi.po`: 0 errori e i 13 avvisi di prima. `roundtrip.py`: 200 listati, nessuno fallito. `test_build.py`: tutto ok. `test_u6interp.py`: 86 prove, 0 fallite. `msgfmt --check-format` su `scummvm_extra.po` e `scummvm.po`: ok. La misura dei dialoghi non cambia (563670 byte; il più lungo resta Gideon, 8648).
- **Il motore**: `git diff v2.9.0` è uguale a `tools/scummvm-it.patch` (md5 `9e9aa0199f25`, 102 file); `make -n` non ricompila nulla; il binario ha lo sha1 `28bee249a35a`; `ultima.dat` è più recente dei Lua, che la F6.8 non ha toccato (md5 `9a0dfb4b0ea6`, come alla F6.7). La patch è provata su un albero pulito dalla correzione del motore (nessun avviso in `engines/`).
- **Il Manuale**: rigenerato con `genera_manuale.py`; `incantesimi.json` è identico.
- **I dati del sito**: la voce `fentrissa_colletta` di `mappa/manuale/botteghe_correzioni.json` non dice più che in ScummVM chi non aveva monete se ne ritrova una; `genera_botteghe.py` ha riscritto `W:dati/botteghe.json` (cambia solo quel testo) e `--controlla` dice «tutto torna» (83 botteghe, 450 voci). `controlla_traguardi.py`: tutto torna.
- **Il banco del cronista**: storiche 8 su 8, F6.1 14 su 14, F6.2 12 su 12, F6.3 6 su 6, F6.4 11 su 11, F6.5 6 su 6, F6.6 4 su 4, F6.7 15 su 15; esce con 0.
- Nessuna partita rifatta alla chiusura: le prove nel gioco sono quelle dei lavori, dei collaudi e delle correzioni, col binario finale per quelle della correzione del motore.

---

## 5. Roadmap

Ogni passo si pubblica da solo e lascia il sito in ordine. Prima di aprire un passo si rileggono i file di `mappa/` e i listati di `mod/` usciti dal passo prima.

Ogni passo che tocca i dialoghi chiude allo stesso modo, come la F5.7:

- `python3 tools/u6it.py build`, che ricrea `build/ul6` conservando `SAVEGAME` e `CONFIG.U6` (`tools/u6it.py:717`, `728`);
- `python3 tools/qa.py traduzione/dialoghi.po`;
- `tools/roundtrip.py`, lanciato dentro `tools/`;
- `mappa/strumenti/genera_album.py`;
- da F6.0 in poi, `tools/u6interp.py` sui listati toccati (pagamenti, oggetti presi, bit accesi, rami irraggiungibili);
- il collaudo in ScummVM su copie, dai salvataggi del banco, con il cronista su una copia del sito.

**Prima di tutto, oggi** (D49). Il materiale delle ricerche sta solo in scratch, nella `/tmp`, che è un tmpfs (`df -h /tmp`) e si svuota a ogni riavvio. È già successo due volte: il primo prototipo delle botteghe è andato perso (`f6/botteghe.md:7`), e la ricerca sul motore ha dovuto rifare tutte le prove del giorno prima (`f6/motore.md:11-12`). Lì stanno l'interprete dei listati (`scratch/f6/botteghe/`), i 23 listati modificati delle reazioni con `reazioni.py` (`scratch/f6/reazioni/`; `f6/reazioni.md:485-486`), gli script dei salvataggi di prova (`scenario.py`, `rune_salvate.py`, `prova_cronista.py` in `scratch/f6/missioni/`), le bozze intere dei listati di Matt e delle rune (`scratch/f6/missioni/bozze/`, `json/`) e gli script dei fili (`scratch/f6/fili/`). Le bozze di Matt e delle rune sono al sicuro nell'appendice A di `f6/missioni.md`; quelle delle reazioni no: gli `IF` composti, i salti e le etichette andrebbero riscritti. Si copiano script, listati, bozze e JSON in `mappa/studio/_lavoro/f6/prove/`, privata come i `.po` perché i listati contengono testo di Origin; **non** le copie del gioco, le cache e le schermate grandi. Mezz'ora di lavoro.

| Passo | Contenuto | Tocca | Dipende da | Impegno | Alla fine si vede |
|---|---|---|---|---|---|
| **F6.0 Lotto zero** · **fatto l'8/10/2026** e pubblicato (§5.0) | l'interprete in `tools/u6interp.py`, con una voce in `tools/README.md` (D37); le righe dei registri del §3.7, con Finn «voluto»; il testo di `kal_lor` in `traguardi_nuovi.json` **e** in `traguardi_verificati.md:209`; i riferimenti vecchi dei documenti di studio (§3.10); **le agende del sito col giorno della settimana** (le tre funzioni del §3.8, con la regola dell'originale) | `tools/u6interp.py`, `tools/README.md`, `traduzione/bug_originali.md`, `W:dati/traguardi_nuovi.json`, `mappa/studio/traguardi_verificati.md`, `W:assets/app.js`, `diario.js`, `personaggi.js`, documenti di studio | D49 | M, 2-4 sessioni | l'interprete pronto per i collaudi; il sito che mette gli zingari al posto giusto nel giorno giusto |
| **F6.0b Banco di prova** (D50) · **fatto l'8/10/2026** (§5.0) | un generatore di salvataggi di prova, nato da `scenario.py`, che da `ul6/SAVEGAME` scrive cartelle `SAVEGAME` con rune nello zaino o nelle borse, le otto rune insieme, la lingua gargoyle a 0x1c4f, il karma a 15, 30 e 50, i bit di Quenton e Michael, personaggi spostati accanto alla compagnia, e, se riesce scrivendo l'elenco della compagnia in OBJLIST, Beh Lem e Sherry nella compagnia; la parte S della F6.8 (percorso dei file, errore vero, lingua gargoyle) con `scummvm-it.patch` rigenerata, così i salvataggi di prova si caricano in ScummVM; le due prove del §4.2 che decidono una forma: `DELETE` con un oggetto non impilabile in una borsa, e P-B5 | `scratch` → `mappa/studio/_lavoro/f6/prove/` (il generatore), `scummvm-it/` (`save/save_game.cpp`, `nuvie.cpp`), `tools/scummvm-it.patch` | F6.0 | M, 2-4 sessioni | gli stati di prova senza il menu di Iolo; la forma delle consegne decisa |
| **F6.1 Matt e le rune** · **fatta l'8/10/2026** e pubblicata il 9/10 (§5.0) | i sei listati, con i ritocchi della revisione (§3.1, §3.2) e la forma delle consegne decisa nella F6.0b (`DELETE`, controllo, `NEW`: le bozze delle rune vanno riscritte); le 61 voci; catalogo (due missioni, `otto_rune`, quattro traguardi, «In buone mani» segreto), otto indizi più due ritocchi; cronista (`posseduti_n`, `raccogli_condizioni`, `g_rune_4`, `g_rune_8`, `--scrivi-generali`); album; Selganor se D11 (b) | `mod/converse/` (A011, A013, A014, A015, A026, A076; A064), `traduzione/dialoghi.po`, `W:dati/`, `mappa/cronista.py` | F6.0b | M, 2-4 | Matt sente la musica della figlia; le rune dell'Onore e della Compassione si riportano e si riavono; «le otto rune» non si perdono più |
| **F6.2 Il mondo si accorge di te: le imprese** · **fatta il 9/10/2026** e pubblicata lo stesso giorno (§5.0) | lotto R1 con le battute corrette (§3.3), Lord British collaudato in tutti i rami; il sito delle reazioni: `reazioni.json` (con «di chi è lo stato»), righe di diario e il tipo `reazione` nel Diario, album corretto, «Ti ha parlato di», quattro traguardi (tre nella F6.2, il quarto con la F6.3), conteggio negli Annali | `mod/converse/` (A005, A006, A007, A015, A025, A033, A039, A044, A059, A066, A089, A094; A060 e B025, le facoltative, comprese), `.po`, `mappa/cronista.py`, `genera_album.py`, `W:` (`api.php`, `diario.js`, `personaggi.js`, `statistiche.js`, `dati/`) | F6.1 (Anya; il bit 4 di Whitsaber per R01); per R01 con le rune vere e R05 con Beh Lem, i salvataggi del banco | M-L, 3-6 | Lord British, la corte e le città delle rune notano le imprese; nel sito le voci su di te |
| **F6.3 Skara Brae, i compagni e il karma basso** · **fatta il 9/10/2026**; il sito aspetta la pubblicazione (§5.0) | lotti R2 e R3, con R26 e il bit del karma che si rispegne a 50 e 30; la prova di R26. *Fatti in più*: il congedo della zingara e due difetti del cronista | `mod/converse/` (A082-A086, A089; A002, A003, A004, A010), `.po`, `reazioni.json`, `catalogo.json`, `indizi.json`; in più `tools/u6it.py`, `tools/test_build.py`, `narrazione.po`, `scummvm.po`, `scummvm_extra.po`, `cronista.py`, `salvataggi.py` | F6.2 (Marney è già aperto) | S-M, 1-3 | Skara Brae sa chi ha ucciso Quenton; i compagni commentano, se interrogati |
| **F6.4 Le piccole missioni nuove e il gesto** · **fatta il 9/10/2026**; il sito aspetta la pubblicazione (§5.0). *Fatti in più*: i rami di Lenora e Boskin e i documenti rimasti dalla F6.3. *Toccati davvero*: `mod/converse/` (A019, B024, B027, B073-B076, A047, A040, B048, B058, B060, B035, A041, A059, A060; non A025: niente carità), `.po`, `W:dati/` (`catalogo.json`, `indizi.json`, `album.json`, `reazioni.json`, `manuale.json`), `genera_album.py`, `telemetria.py` | i sei fili con le correzioni della revisione (Manrel senza penalità, Artegal senza febbre, de Hugh); Sasha, i tre gargoyle del contorno e Koranada, facoltativi; l'obolo di Heftimus senza la mappa regalata, e la carità di Cullen se D28 (b); catalogo e indizi delle sei missioni (Karina con i giorni, Manrel senza nominare la runa), «Fili ricuciti», «Un cuore grande» | `mod/converse/` (A019, B024, B027, B073-B076, A040, B048, B058, B060, B035, A041, A047; A025 se carità; A059 e A060, i rami di Lenora e Boskin decisi il 9/10/2026, §7), `.po`, `W:dati/` | F6.0 (le agende del sito); F6.2 per Cullen; Penumbra parte dal `mod` della F5.7 | L, 5-8 | sei storie chiuse; l'elemosina vale, una volta |
| **F6.5 I difetti dell'originale** · **fatta il 9/10/2026**; il sito aspetta la pubblicazione (§5.0). *Fatte in più*: le domande di Anya e Nomaan col nome prima. *Toccati davvero*: `mod/converse/` (A075, A035, A061, B017, B057, A095, B002; A026, A037, A065, A081, A087, B049), `.po` (una voce nuova, due traduzioni), `scummvm-it/` (`core/converse_interpret.cpp`, `converse_interpret.h`, `actors/actor.cpp`, `actor.h`) e il binario, `tools/scummvm-it.patch`, `tools/u6interp.py`, `tools/test_u6interp.py`, `W:dati/` (`catalogo.json`, `indizi.json`, solo fonti; `album.json`; `manuale.json`), il banco del cronista | le consegne in borsa, nella forma decisa dalla F6.0b (D31; le prove dei cinque casi sono fatte); per Pridgarm la correzione del motore per la qualità (D52 a); la resurrezione pagata da chi porta il corpo prima di `RESURRECT` (D32, D53 a; P-B5 l'ha confermata nell'originale); Charlotte (D33); il nome di Mortude (D34); `bug_originali.md` aggiornato | `mod/converse/` (A075, A035, A061, B017, B057; A026, A037, A065, A081, A087, B049; A095; B002; non B054 né B044, già giusti), `.po`; per la D52 (a) anche `scummvm-it/` (`core/converse_interpret.cpp`, il confronto della qualità) e `tools/scummvm-it.patch` | F6.0b; F6.1 (Tiberius) | S-M, 2-3 | consegne e resurrezioni che fanno ciò che dicono |
| **F6.6 Le botteghe** · **fatta il 9/10/2026**, con le correzioni e la chiusura il 14/10; il sito aspetta la pubblicazione (§5.0). *Toccati davvero*: `mappa/strumenti/genera_botteghe.py`, `mappa/manuale/botteghe_correzioni.json` e `W:dati/botteghe.json` (nuovi); `W:manuale.php`, `W:assets/comune.js`, `manuale.js`, `app.js`, `personaggi.js`, `W:assets/css/pagine/manuale.css`, `mappa.css`, `personaggi.css`; `W:dati/traguardi_nuovi.json`, `mappa/strumenti/controlla_traguardi.py`, `mappa/studio/traguardi_verificati.md`, il banco del cronista; `mappa/LEGGIMI.md`, `tools/README.md`, `traduzione/bug_originali.md`. Non toccati: i listati, `tools/u6interp.py`, `W:api.php` | `genera_botteghe.py` con correzioni e `--controlla`, sull'interprete già in `tools/`; la revisione a mano; il libro del Manuale; lo strato della Mappa; la sezione nella scheda dei Personaggi; i traguardi, con i conteggi del controllore (`:41`, `:44`, `:47-49`, `:337`, `:587`), il 246 di `LEGGIMI.md` e `traguardi_verificati.md`; P-B3 | `mappa/strumenti/`, `W:`, `mappa/LEGGIMI.md`, `mappa/studio/traguardi_verificati.md` | F6.0; il listino finale dopo F6.4 e F6.5, oppure rifatto con `--controlla` | L, 8-12 | dove si comprano le frecce, a che prezzo, e se la bottega è aperta adesso |
| **F6.7 Il motore: la carta, il canto, le agende, le rifiniture** · **fatta il 14/10/2026** (il canto nel cronista e le agende con le rifiniture il 9/10); il sito aspetta la pubblicazione (§5.0). *Toccati davvero*: `scummvm-it/` (33 file, quattro nuovi: `gui/widgets/world_map.h` e `.cpp`, `misc/bard_song.h` e `.cpp`; la patch ne ha ora 101) e il binario, `scummvm-it/dati/ultima.dat` (`u6/actor.lua`, `u6/init.lua`), `tools/scummvm-it.patch`, `traduzione/scummvm_extra.po` (21 voci: 12 `gui/tasto`, 7 della carta, 2 del canto), `mappa/cronista.py`, `W:assets/diario.js`, `W:assets/comune.js` (una riga), `W:dati/manuale.json`, `build/ul6` (due tabelle), il banco del cronista (gruppo F6.7), `mappa/studio/COMODITA.md`, `TELEMETRIA.md`, `traduzione/bug_originali.md`, `mappa/LEGGIMI.md`, `tools/README.md`. Non toccati: `traduzione/scummvm.po`, i listati | la carta di Britannia (tasto W e sfera) con la comodità `mappa_mondo`; il canto (cronista: scelta delle imprese, modelli corretti, `canto_bivacco.txt`, Cronaca, il tipo `canto` nel Diario; motore: lettura, stampa, comodità `canto_bardo`); le comodità nuove che rispettano la purista (D51); le agende col giorno scritte nuove sulla regola dell'originale, e il collaudo dei sette giorni (D40); gli strumenti come l'originale; la finestra di testo; l'aiuto dei tasti; patch e `ultima.dat` rigenerati | `scummvm-it/`, `tools/scummvm-it.patch`, `traduzione/scummvm_extra.po`, `traduzione/scummvm.po`, `mappa/cronista.py`, `W:assets/diario.js`, `mappa/studio/COMODITA.md`, `mappa/studio/TELEMETRIA.md` | F6.0; il canto conviene dopo F6.2, perché le righe delle reazioni sono gesta da cantare | L, 9-14 | la carta di Britannia, gli zingari che viaggiano e Iolo che canta le imprese; nel Diario la strofa |
| **F6.8 Lo slot «Salvataggio Originale»** · **fatta il 14 e 15/10/2026**, con la colletta di Fentrissa e le rifiniture della F6.6 e della F6.7; il sito aspetta la pubblicazione (§5.0). *Toccati davvero*: `scummvm-it/` (16 file: `metaengine.cpp` e `.h`, `nuvie.cpp`, `save/save_game.cpp`, `misc/translation.cpp` e `.h`, `core/converse_interpret.cpp`, `gui/widgets/msg_scroll.cpp`, `.h` e `msg_scroll_new_ui.cpp`, `keybinding/keys.cpp`, `views/view_manager.cpp`, `scroll_widget_gump.cpp`, `scroll_view_gump.cpp`, `sign_view_gump.cpp`, `misc/comforts.cpp`; la patch ne ha ora 102) e il binario, `tools/scummvm-it.patch`, `traduzione/scummvm_extra.po` (una voce), `mod/converse/B022_Fentrissa.u6s` (nuovo, 71 listati in `mod/`), `build/ul6` (`CONVERSE.B`, `u6it_gui.tab`), `mappa/registro.py`, `tools/u6interp.py` e `test_u6interp.py`, `mappa/strumenti/estrai_grafica.py`, `W:assets/comune.js`, `diario.js`, `statistiche.js`, `traguardi.js`, `mappa/manuale/botteghe_correzioni.json`, `W:dati/botteghe.json`, `W:dati/manuale.json`, il banco del cronista (gruppo F6.8), `mappa/LEGGIMI.md`, `tools/README.md`, `traduzione/bug_originali.md`, `mappa/studio/COMPONENTI.md`, `COMODITA.md`, `TELEMETRIA.md`, `f6/botteghe.md`. Non toccati: i Lua e `ultima.dat`, `traduzione/dialoghi.po` | lo slot «Salvataggio Originale» protetto; `LEGGIMI.md` e il Manuale | `scummvm-it/` (`metaengine.cpp`, `save/save_game.cpp`), `mappa/LEGGIMI.md`, `mappa/manuale/` | F6.0b (la parte S) | M, 2-3 | il salvataggio del pacchetto originale si carica da uno slot che non si può sovrascrivere |

**Totale: da 36 a 61 sessioni**, contando ogni S come una sessione intera.

| Gruppo | Passi | Sessioni |
|---|---|---|
| Preparazione | F6.0, F6.0b | da 4 a 8 |
| Dialoghi | F6.1-F6.5 | da 13 a 24 |
| Botteghe | F6.6 | da 8 a 12 |
| Motore | F6.7, F6.8 | da 11 a 17 |

La seconda stesura scriveva solo «L», e alcune stime dei passi erano basse rispetto alla scala delle Note per la lettura: la F6.2 sommava M e S-M, la F6.4 sei S più l'obolo, la F6.6 più di dieci sessioni (`f6/critica_fattibilita.md:377-391`). Dove più S stanno nello stesso passo e condividono una build e un collaudo (F6.4, F6.7) si può risparmiare forse una sessione per passo, non di più: le cifre qui sopra non lo danno per scontato. Botteghe e motore valgono quasi metà del totale e dipendono solo dalla F6.0: se si vuole una F6 più corta, si possono rinviare senza danno ai dialoghi (D2 d).

**Che cosa si può fare in parallelo.**

- I passi dei dialoghi (F6.1-F6.5) vanno **in fila**, perché si passano i listati: Anya (F6.1, F6.2), Tiberius (F6.1, F6.5), Marney (F6.2, F6.3), Cullen (F6.2, F6.4), Penumbra (già `mod`, F6.4), Kenneth (F6.1, e il «mu» se si sceglie fra le minori), Nystul (F6.2, e la D4 c).
- **Le botteghe** (F6.6) toccano solo il sito e gli strumenti, e possono partire subito dopo F6.0: l'interprete è già in `tools/`. Il `--controlla` segnala i listini cambiati dalle build successive.
- **Il motore** (F6.7, F6.8) tocca `scummvm-it/` e può procedere accanto ai dialoghi, dopo la parte S della F6.8 fatta nella F6.0b. Il cronista però si tocca in più passi (F6.1, F6.2, F6.7; la F6.4 cambia solo i dati del catalogo): le modifiche vanno in quest'ordine, rifacendo ogni volta i banchi delle fasi precedenti (`f6/missioni.md:587-589`).

**Dipendenze nuove dalla revisione**: la forma delle consegne (rune, D31, Shubin e Papà) dipende dalla prova di `DELETE` della F6.0b; la D32 da P-B5; la D40 dalle prove T1-T5, già fatte, e dal collaudo dei sette giorni; gli indizi di Karina e lo strato delle botteghe dalle agende del sito della F6.0. *Aggiornato l'8/10/2026, sera:* le prove di `DELETE` e P-B5 sono fatte (§4.2). La F6.1 può partire; la F6.5 aspetta anche D52 e D53. *Aggiornato la notte stessa:* la F6.1 è fatta, e D52 e D53 sono decise con la (a); la F6.2 può partire dai `mod/` usciti dalla F6.1 (Anya, e il bit 4 di Whitsaber per R01). *Aggiornato il 9/10/2026, mattina:* la F6.2 è fatta; la F6.3 parte dai `mod/` che ne escono (Marney, `A089_Marney.u6s`, con R17 e la variante a «runa»; il bit 2 di Marney resta per R18) e, per il quarto traguardo, rilancia `f6/prove/f62/sito/dati_f62.py`. Prima, conviene chiudere le due domande aperte della F6.2 (§5.0), perché la F6.3 farà le stesse scelte per Skara Brae e i compagni. *Aggiornato il 9/10/2026, tarda mattina:* le domande sono state chieste e decise prima della F6.3 (§7), e la F6.3 è fatta. La F6.4 parte dai `mod/` che ne escono. Dei suoi listati, la F6.3 non ne ha toccato nessuno; Cullen e Penumbra restano quelli della F6.2 e della F5.7. In più tocca Boskin (A060) e Lenora (A059), per le varianti decise il 9/10. *Aggiornato il 9/10/2026, pomeriggio:* la F6.4 è fatta (§5.0). La F6.5 parte dai `mod/` che ne escono: dei suoi listati la F6.4 non ne ha toccato nessuno, e Tiberius resta quello della F6.1. Manrel (A040), che passa una qualità ed è fra i dialoghi della prova della D52, ora è in `mod/`: le sue consegne nuove cercano i fiori e la runa con qualità 0. *Aggiornato il 9/10/2026, sera:* la F6.5 è fatta (§5.0), e con lei i passi dei dialoghi. Le botteghe (F6.6) partono dai listati di oggi: i sei guaritori ora tolgono le 400 monete (350 da Stephanie) anche a chi le ha, Charlotte compra la lana da tutta la compagnia, e i maestri d'ascia cedono l'atto con la qualità giusta; l'interprete legge la scorta dei personaggi con la qualità (§4.9, difetto 1), e il `--controlla` segnala i listini cambiati. Il motore (F6.7, F6.8) parte dalla patch della F6.5. *Aggiornato il 14/10/2026:* la F6.6 è fatta (§5.0), accanto alla F6.7 ancora in corso; non ha toccato listati né il motore. Dopo ogni build che cambia un dialogo, `genera_botteghe.py --controlla` dice se il listino va rifatto. *Aggiornato alla chiusura della F6.7 (14/10/2026):* la F6.7 è fatta (§5.0). La F6.8 parte dalla patch della F6.7 (101 file); la colletta di Fentrissa, decisa il 14/10, è un listato e una build, e non dipende dal motore. *Aggiornato alla chiusura della F6.8 (15/10/2026):* la F6.8 è fatta, e con lei la F6 (§5.0). La F7 parte dalla patch della F6.8 (102 file), dai 71 listati di `mod/` e dalla build vera del 15/10.

### 5.0 Stato al 15 ottobre 2026: F6.0, F6.0b, F6.1, F6.2, F6.3, F6.4, F6.5, F6.6, F6.7 e F6.8 (la F6 è chiusa)

Il lavoro è stato fatto in parallelo da sette agenti, ciascuno sui suoi file. Poi cinque verificatori l'hanno rifatto e cercato di romperlo, e le correzioni sono state riprovate con le stesse prove. Un primo tentativo, interrotto dal limite d'uso, è stato ripreso. Nessuno ha riscritto `build/ul6`, i salvataggi veri, il sito pubblicato o la configurazione di ScummVM. Niente commit.

**F6.0, il lotto zero: fatto.**

| Parte | Dove | Prove |
|---|---|---|
| L'interprete dei listati (D37) | `tools/u6interp.py` (2720 righe), `tools/test_u6interp.py`; `tools/README.md`, «L'interprete dei listati» | la misura della ricerca rifatta con l'interprete nuovo (`f6/prove/interprete/`); i listati della F5.7 e della F6 confrontati coi loro commenti. Il verificatore degli strumenti ha trovato otto difetti: sette sono corretti, quasi tutti nell'interprete, e l'ottavo non è arrivato alla correzione (sotto) |
| I registri del §3.7 | `traduzione/bug_originali.md`: Horance, Finn «voluto», Mortude, Charlotte, Anya, la sezione «Segnalati dalle ricerche della F6» | — |
| `kal_lor` | `W:dati/traguardi_nuovi.json` **e** `mappa/studio/traguardi_verificati.md:209` | `controlla_traguardi.py`: tutto torna; sulle tabelle dei quattro maghi mancano solo Aiuto e Armageddon (`f6/prove/registri/incantesimi.py`) |
| I riferimenti vecchi dei documenti di studio (§3.10) | note datate in `PROGETTO_F5.md`, `critica_meccaniche.md`, `meccaniche.md`, `COMODITA.md`, `TELEMETRIA.md`, `mappa/LEGGIMI.md` | — |
| Le agende del sito col giorno (D40, parte sito) | `U6.Agenda` in `W:assets/comune.js:142-381`, usata da `app.js`, `diario.js`, `personaggi.js` (§3.8) | il verificatore ha confrontato la regola con una simulazione ora per ora, scritta a parte: 84480 confronti per 176 PNG, nessuna differenza. L'unico difetto trovato (Taynith e Dr Cat trattati in due modi) è corretto |

**F6.0b, il banco di prova: fatto.**

| Parte | Dove | Esito |
|---|---|---|
| Il generatore dei salvataggi di prova | `banco.py` | 25 scenari; Beh Lem e Sherry nella compagnia sì (§4.4) |
| La parte S dello slot «Salvataggio Originale» di ScummVM (D48 a) | `scummvm-it/engines/ultima/nuvie/save/save_game.cpp`, `save_game.h`, `obj_list.h`, `nuvie.cpp`; il binario; `tools/scummvm-it.patch` rigenerata | carica il salvataggio del pacchetto, quelli ritoccati e quelli del banco; errore vero; lingua gargoyle (§3.10) |
| Le due prove che decidono una forma, più le cinque consegne | — | fatte, con le conseguenze per D31 e D32 (§4.2) |

**Che cosa restava, prima della F6.1 o accanto**, e com'è andata (aggiornato alla chiusura della F6.1, la notte dell'8 ottobre):
- **Decidere D52 e D53** (§7, gruppo F): **decise**, tutte e due con la (a). Servono alla F6.5.
- **Pubblicare il sito della F6.0**: **fatto**. I sei file (`W:assets/comune.js`, `app.js`, `diario.js`, `personaggi.js`, `W:dati/manuale.json` della F6.0 e `W:dati/traguardi_nuovi.json`) sono uguali a quelli del cartella del sito (`U6_SITO`, di serie `sito/`) (confronto in sola lettura). Quelli della F6.1 aspettano: vedi sotto.
- **Un difetto della verifica degli strumenti non è stato visto da nessuno**: il verificatore della F6.0 ne aveva trovati otto, e alla correzione ne sono arrivati sette. La rifinitura dell'interprete della F6.1 l'ha aggiornato e ne ha portato le prove da 44 a 69, ma non risulta una verifica mirata che cerchi l'ottavo: **resta da fare**.
- **L'interprete non sapeva gli esiti della F6.0b**: **fatto nella F6.1**. `DELETE` dalle borse, anche annidate, non dà più l'avviso; `DELETE`, `OBJINPARTY` e `GIVE` confrontano la qualità quando non è 0; `RESURRECT` toglie il corpo anche da una borsa (`tools/README.md`, «L'interprete dei listati»; `tools/test_u6interp.py`, 69 prove).
- **Documenti di altri da allineare**: **fatti tutti e sette** nella F6.1, con note brevi e datate in coda alla riga, senza cambiare i numeri di riga (`f6/botteghe.md:404`, `f6/missioni.md:251`, `mappa/studio/PROGETTO_F5.md:430`, `critica_telemetria.md:284`, `f6/critica_fattibilita.md:278` e `579`, `f6/reazioni.md:320`, `mappa/studio/TELEMETRIA.md:244`, `mappa/studio/COMPONENTI.md:11`).
- **Facoltativo, nel motore**: i messaggi d'errore tradotti nel menu di caricamento sono **fatti nella F6.1** (§3.10). Resta, da decidere, il vento calmo sotto terra al caricamento di un salvataggio originale (`N:core/weather.cpp:58-68`).

**F6.1, il silenzio di Matt e le rune restituite: fatta** (8/10/2026, sera e notte). Il lavoro è stato fatto in parallelo da sei agenti, ciascuno sui suoi file: i dialoghi, il sito col cronista, e quattro rifiniture (interprete, manuale, motore, documenti). Poi tre collaudi (ScummVM, sito, rifiniture) li hanno rifatti e cercato di romperli, e tre correzioni hanno riprodotto e corretto i difetti (§4.5). Un primo tentativo, interrotto, è stato ripreso. Nessuno ha toccato i salvataggi veri, il sito pubblicato o la configurazione di ScummVM; la build vera l'ha rifatta solo l'agente dei dialoghi, alla fine. Niente commit.

| Parte | Dove | Prove |
|---|---|---|
| I dialoghi di Matt e delle rune (D4-D11, tutte a; niente Selganor) | `mod/converse/A011_Kenneth.u6s`, `A013_Ariana.u6s`, `A014_Matt.u6s`, `A015_Anya.u6s`, `A026_Tiberius.u6s`, `A076_Whitsaber.u6s` (da 22 a 27 listati in `mod/`); 61 voci nuove in `traduzione/dialoghi.po`; `build/ul6` | §3.1, §3.2, §4.5: collaudati; `qa.py` 0 errori; misure al §2.4 |
| Il catalogo | `W:dati/catalogo.json`: `silenzio_matt` (113, sei passi) e `rune_restituite` (114, due passi) dopo `fuochi_fatui`; `otto_rune` e `runa_onore/runa` «posseduti»; i traguardi `musica_nelle_mani`, `promessa_mantenuta`, `parola_d_onore`, `in_buone_mani` (segreti tutti salvo `parola_d_onore`). Da 30 a 32 missioni, da 159 a 167 passi, da 116 a 120 traguardi del catalogo | il banco del cronista e il collaudo del sito |
| Gli indizi | `W:dati/indizi.json`: otto voci nuove, e i ritocchi di `missione_avatar/otto_rune` e `runa_onore/runa`; «Una moglie e madre vorrà ringraziarvi»; niente «fuori dalle borse» | come sopra |
| Il cronista | `mappa/cronista.py`: `posseduti_n()`, `raccogli_condizioni()`, `RUNE_DAI_FLAG` e `oggetti_chiave_di()`, `g_runa_1`, `g_rune_4` e `g_rune_8` «posseduti»; `W:dati/traguardi_generali.json` riscritto con `--scrivi-generali` | il banco: 8 prove storiche su 8 e 14 della F6.1 su 14; col cronista di prima della F6.1 le prove della F6.1 non tornano |
| L'album | `W:dati/album.json`: da 291 a 300 coppie (Ariana, Matt, Anya, Whitsaber) | rifatto alla chiusura in una copia: identico |
| Il Manuale | `mappa/manuale/manuale_uso.json`, `W:dati/manuale.json` rigenerato | ricontrollato dal collaudo delle rifiniture |
| L'interprete | `tools/u6interp.py`, `tools/test_u6interp.py`, `tools/README.md` | 69 prove su 69; i 227 listati girano |
| Il motore | `scummvm-it/engines/engine.cpp` (i messaggi d'errore del menu di caricamento), il binario, `tools/scummvm-it.patch` | §3.10; la patch è uguale a `git diff v2.9.0` e si applica su v2.9.0 pulita |
| I registri | `traduzione/bug_originali.md` (la missione di Anya «corretta», la sezione «Corretti in F6.1» con le rune; la qualità anche in `GIVE`), `mappa/LEGGIMI.md`, `tools/README.md` | — |

**Che cosa resta dopo la F6.1** (scritto alla chiusura della F6.1; com'è andata, aggiornato alla chiusura della F6.2).
- **Pubblicare il sito** (`mappa/pubblica.sh`, lo lancia l'utente). Aspettano cinque file di `W:dati/`: `catalogo.json`, `indizi.json`, `album.json`, `traguardi_generali.json` e `manuale.json`. Il cronista nuovo non si pubblica: lo usa `gioca.sh` da `mappa/`, e vale dalla prossima partita. **Fatto** il 9/10/2026 alle 00:13, prima della F6.2 (confronto in sola lettura con la cartella del sito (`U6_SITO`, di serie `sito/`)).
- **Ritocchi a file di altri, piccoli** (chi li fa rilanci poi il generatore che li legge). **Fatti tutti**: i primi due prima della F6.2, insieme alla pubblicazione; gli altri nella F6.2, dalle rifiniture, con note datate in coda alle righe (§4.6).
  - `W:dati/indizi.json`, passo `silenzio_matt/musica`: dire che, aspettando Ariana in taverna da prima delle 19 con l'angolo del clavicembalo sotto gli occhi, lei non arriva, e che bastano tre passi verso est. Va scritto in `f6/prove/f61/cronista/dati_f61.py`, poi `--scrivi` e il banco;
  - `f6/missioni.md`, appendici A e B: sono ancora le bozze con `GIVE` e `HASOBJ` e le battute di prima; valgono i listati e il `.po` (lo dice già la nota a `:254`). Le righe `:13`, `:54`, `:140` parlano ancora della forma `HASOBJ`;
  - `f6/prove/f61/dialoghi/po_f61.py` ha ancora le tre voci vecchie di Ariana: rilanciato con `--progetto` si rifiuta di scrivere; per quelle voci vale `f6/prove/f61/fix-dialoghi/po_fix.py`.
- **Da decidere, piccoli**: il campo luogo «Trinsic e Britain» di `rune_restituite` si vede a ogni livello di spoiler, come per tutte le missioni aperte (con la sola Compassione restituita nomina Trinsic, ma non il piedistallo né Whitsaber); nel ciclo delle domande di Ariana un «sì» scritto senza una domanda cade su «Cosa volete dire?», come nell'originale, e una risposta propria chiederebbe una chiave in più.
- **Da fare nei passi dopo**: la frase «Lord British vorrà vederle» nell'indizio di `otto_rune` (F6.2, con R01: **fatta**); Ariana che non arriva in ScummVM (F6.7, D40); il `GIVE` di Pridgarm e gli altri controlli con la qualità in ScummVM (F6.5, D52 a: **fatti**, §4.9).

**F6.2, il mondo si accorge di te, le imprese: fatta** (9/10/2026, notte e mattina). Il lavoro è stato fatto in parallelo da tre agenti, ciascuno sui suoi file: i dialoghi, il sito col cronista e le rifiniture rimaste dalla F6.1. Poi tre collaudi (ScummVM, sito, rifiniture) li hanno rifatti e cercato di romperli, e tre correzioni hanno riprodotto e corretto i difetti (§4.6). I lavori interrotti dal limite d'uso sono ripartiti senza trovare modifiche a metà. Nessuno ha toccato i salvataggi veri (`SAVEGAME` e `CONFIG.U6` di `build/ul6` hanno gli md5 di prima, `fix-dialoghi/md5_savegame_prima.txt`), il sito pubblicato o la configurazione di ScummVM; la build vera l'hanno rifatta solo i dialoghi e la loro correzione, alla fine. Niente commit.

| Parte | Dove | Prove |
|---|---|---|
| I dialoghi del lotto R1 (D12-D19, tutte a; con R14 e R32) | 14 listati in `mod/converse` (§3.3; da 27 a 39 listati in `mod/`); 27 voci nuove in `traduzione/dialoghi.po`; `build/ul6` | §3.3, §4.6: collaudati, Lord British in tutti i rami; `qa.py` 0 errori; misure al §2.4 (Lord British 8442) |
| I dati delle reazioni | `W:dati/reazioni.json` (nuovo, 19 reazioni in 18 voci), scritto da `f6/prove/f62/sito/dati_f62.py` | il banco del cronista; il collaudo del sito |
| Il catalogo e gli indizi | `W:dati/catalogo.json`: «Sulla bocca di tutti», «Le malelingue» e «Un gargoyle a corte» (segreti gli ultimi due), da 120 a 123 traguardi; `W:dati/indizi.json`: «Lord British, però, vorrà vederle…» in `otto_rune`; le fonti della F6.1 con le righe nuove di Anya (`dati_f61.py`) | `controlla_traguardi.py` «tutto torna»; il banco |
| Il cronista | `mappa/cronista.py`: le reazioni dai bit «già detto», la riga `reazione`, la memoria `reazioni` (§3.3) | il banco: 8 prove storiche su 8, 14 della F6.1 su 14, 12 della F6.2 su 12; con il cronista e i dati di prima della F6.2 (`--prima-f62`) le prove della F6.2 non tornano |
| Le pagine | `W:api.php` (`azione=reazioni`, le statistiche), `W:assets/diario.js` (il tipo `reazione`), `personaggi.js` («Ti ha parlato di…»), `statistiche.js` («Voci su di te») | `col_f62.py`, 163 controlli su 163; i siti di prova del collaudo ScummVM, 312 su 312 |
| L'album | `mappa/strumenti/genera_album.py` (`bit_delle_reazioni()`, `--uscita`); `W:dati/album.json` rigenerato, identico (300 coppie) | rifatto alla chiusura in una copia: identico |
| Le rifiniture della F6.1 | note datate in `f6/motore.md`, `f6/missioni.md`, `mappa/studio/traguardi_verificati.md:11`; `f6/prove/f61/dialoghi/po_f61.py`, `f6/prove/interprete/confronta.py` | il collaudo delle rifiniture: due difetti, corretti |

**Che cosa resta dopo la F6.2** (scritto alla chiusura della F6.2; com'è andata, aggiornato alla chiusura della F6.3).
- **Pubblicare il sito** (`mappa/pubblica.sh`, lo lancia l'utente). Aspettano sette file: `W:dati/reazioni.json` (nuovo), `W:dati/catalogo.json`, `W:dati/indizi.json`, `W:api.php`, `W:assets/diario.js`, `personaggi.js` e `statistiche.js` (confronto in sola lettura con la cartella del sito (`U6_SITO`, di serie `sito/`); `album.json` è già uguale). Conviene pubblicare **dopo** le tre piccole cose qui sotto, che toccano `indizi.json`, `catalogo.json` e `app.js`; nessuna però blocca: le prime due cambiano solo fonti, che il sito non mostra. Il cronista nuovo non si pubblica: vale dalla prossima partita lanciata con `gioca.sh`. **Fatto** il 9/10/2026, dopo le tre piccole cose: prima della F6.3 la cartella del sito (`U6_SITO`, di serie `sito/`) differiva da `W:` solo per i file che la F6.3 ha poi cambiato (confronto in sola lettura alla chiusura della F6.3).
- **Tre piccole cose del sito**, rimaste fuori dalle correzioni (§4.6: i difetti 6 e 7, e ciò che non torna nel «Riprovato alla chiusura»):
  - `W:assets/app.js`, `TIPI_EVENTO` (`:1799-1805`): aggiungere `reazione: ['Voci', 403]`, come in `W:assets/diario.js:36`. Finché manca, sulla Mappa i segni delle reazioni nella «via percorsa» hanno la tessera 691 e i popup dicono «Reazione»;
  - `python3 f6/prove/f61/cronista/dati_f61.py --scrivi`: l'indizio `rune_restituite/onore` cita `traduzione/dialoghi.po:20427`, `20432`, che dopo le voci nuove della F6.2 sono `20447`, `20452`;
  - le fonti di `dati_f62.py` (R10 a `A015_Anya.u6s:45`; l'indizio di `otto_rune` fino a `A005_Lord_British.u6s:118`), poi `--scrivi` e la regex del banco (§4.6, in coda ai difetti).

  **Fatte tutte e tre** il 9/10/2026, prima della F6.3: `reazione: ['Voci', 403]` è in `W:assets/app.js:1805`; `dati_f61.py` senza `--scrivi` risponde «già così»; la fonte di «Sulla bocca di tutti» cita per R10 `A015_Anya.u6s:45 (R10: SETF 6)`, l'indizio di `otto_rune` un intervallo (oggi `A005_Lord_British.u6s:114-119`), e la regex del banco accetta un intervallo (`banco_cronista.py:1386`).

  L'ordine per rilanciare, dopo ogni ritocco ai listati, al `.po` o ai generatori: `dati_f61.py --scrivi`, `dati_f62.py --scrivi`, `mappa/strumenti/genera_album.py`, poi il banco del cronista. Il banco controlla le righe dei listati (prove `dati_delle_reazioni` e `bit_accesi_dai_listati`), non quelle del `.po`: lo spostamento qui sopra l'ha visto solo `dati_f61.py`.
- **Due domande per l'utente**, piccole, da chiudere prima della F6.3, che farà le stesse scelte:
  - **le otto varianti dopo la reazione** (§3.3): Aganar che parla di Beyvin al passato dopo R31, e Nomaan, Lenora, Boskin e Marney che dopo la loro reazione sanno la runa ritrovata. Sono già nei listati e collaudate, ma non erano nell'elenco deciso: la D18 (a) parlava della sola R31. Consiglio di tenerle: senza, il personaggio si contraddice da una battuta all'altra;
  - **la D17 per altri saluti con una domanda** (§3.3): Aganar al ritorno, Lenora e Conor al primo incontro, Gwenno nella compagnia. Oggi la reazione viene dopo il saluto, e nelle prove si legge bene. Consiglio di lasciarli così.

  **Decise** il 9/10/2026, prima della F6.3, con le consigliate: le varianti restano, la D17 non si estende (§7).
- **Proposte nuove, da decidere** (`f6/prove/f62/fix-dialoghi/LEGGIMI.txt`, «Aperti»; non le ha segnalate un collaudo): restano rami dell'originale in cui Boskin parla della runa come se non l'aveste, anche dopo R14 («andare» e poi «sì» o «no», `A060_Boskin.u6s:93-96` e `L003`, `:136-159`; «bugia», `:81-92`, e `L002`, `:118-135`), e Lenora a «liberare» chiude con «Meglio che resti perduta» (`A059_Lenora.u6s:79-85`). Chi trovava la runa prima di patteggiare li sentiva già nell'originale (`traduzione/bug_originali.md`, «Corretti in F6.2»). **Decise** il 9/10/2026: si correggono come le altre varianti, nella F6.4 (§7). **Fatte nella F6.4** (§3.4, «Lenora e Boskin»).
- **Un commento impreciso**: in testa a `mod/converse/A005_Lord_British.u6s` (`:6-9`) la Compassione e il Sacrificio sono detti contati «col bit 6» del custode, ma la condizione (`:116`) accetta anche la runa nella compagnia. Vale la condizione, che è quella del §3.3 e di `reazioni.json`; il commento si ritocca con il prossimo passaggio su quel listato. **Ritoccato** il 9/10/2026, prima della F6.3: il commento dice che contano anche 243 e 246 nella compagnia (`A005_Lord_British.u6s:6-10`); le righe di Lord British si sono spostate di una (§2.3).

**F6.3, Skara Brae, i compagni e il karma basso: fatta** (9/10/2026, mattina). Il lavoro è stato fatto in parallelo da tre agenti, ciascuno sui suoi file: i dialoghi (con la prova di R26 per prima), il sito delle reazioni e il cronista (due difetti). Poi tre collaudi (ScummVM, sito, cronista) li hanno rifatti e cercato di romperli, e le correzioni hanno riprodotto e corretto i difetti trovati (§4.7). Alla chiusura non c'erano modifiche a metà. Nessuno ha toccato i salvataggi veri (`SAVEGAME` e `CONFIG.U6` di `build/ul6` hanno gli md5 di prima), il sito pubblicato o la configurazione di ScummVM. La build vera l'hanno rifatta solo i dialoghi e le correzioni, alla fine; l'ultima, delle 09:21, è quella ricontrollata alla chiusura. Niente commit.

| Parte | Dove | Prove |
|---|---|---|
| I dialoghi dei lotti R2 e R3 (D12-D19, tutte a; con la facoltativa R23) | 10 listati in `mod/converse` (§3.3; da 39 a 48 listati in `mod/`); 29 voci nuove in `traduzione/dialoghi.po`; `build/ul6` | §3.3, §4.7: collaudati; `qa.py` 0 errori; misure al §2.4 (dalla F6.3 il più lungo è Gideon, 8648 byte) |
| La prova di R26 | scenario `f63_fuoco_fatuo` | §4.2: il bit resta dopo l'incontro, il salvataggio e il caricamento |
| I dati delle reazioni | `W:dati/reazioni.json` (33 reazioni in 32 voci), scritto da `f6/prove/f62/sito/dati_f62.py`, esteso ai tre lotti | il banco del cronista; il collaudo del sito |
| Il catalogo e gli indizi | `W:dati/catalogo.json`: «Skara Brae ricorda Quenton» entra; «Le malelingue» e «Un gargoyle a corte» coi bit dei compagni; da 123 a 124 traguardi. `W:dati/indizi.json`: solo fonti | `controlla_traguardi.py` «tutto torna»; il banco |
| Il congedo della zingara | `traduzione/narrazione.po:544`; `traduzione/scummvm.po:2421` e `scummvm_extra.po:78` | provato in ScummVM fino al congedo |
| Il cronista e l'indice dei salvataggi | `mappa/cronista.py` (`da_capo()`, `inizio_del_viaggio()`, «Comincia il viaggio»); `mappa/salvataggi.py` (la classe `Sotterranei`) | il banco |
| Il banco del cronista e i verificatori | il banco (gruppo F6.3, `--prima-f63`); `f6/prove/f62/col-sito/fonti_f62.py` | alla chiusura tutti verdi (§4.7) |

**Il congedo della zingara.** Nella creazione del personaggio il congedo dice ora «si apre ai vostri piedi» invece di «si apre sotto i vostri passi», in `narrazione.po` e nelle due voci della scena di ScummVM.

**La partita appena creata.** Il diario la cominciava con «Riprendi il viaggio». Ora il cronista apre la sessione con «Comincia il viaggio» quando il mondo viene da capo (`"nuova":1` in `vivo.json`), il tempo di gioco è nei primi minuti dall'avvio e l'ultimo stato della partita non è dello stesso mondo. La scelta della partita non cambia, e il registro degli eventi nemmeno.

**I salvataggi nei sotterranei.** Nell'indice dei salvataggi quelli sotto terra non avevano luogo. Ora `mappa/salvataggi.py` (classe `Sotterranei`) dà loro il nome dell'ingresso di `dati/ingressi.json` da cui si arriva a piedi con meno passi, sul terreno del gioco, con scale a pioli e buche; se a piedi non si arriva, con l'acqua; se no niente nome. Per esempio «Fogne di Britain». Su 2000 caselle praticabili prese a caso nei livelli 1-4, 1713 hanno un nome e 287 no: sono zone che nessun ingresso della tabella raggiunge.

**Che cosa resta dopo la F6.3** (scritto alla chiusura della F6.3; com'è andata, aggiornato alla chiusura della F6.4).
- **Pubblicare il sito** (`mappa/pubblica.sh`, lo lancia l'utente). Aspettano tre file: `W:dati/reazioni.json`, `W:dati/catalogo.json` e `W:dati/indizi.json` (confronto in sola lettura con la cartella del sito (`U6_SITO`, di serie `sito/`); le pagine e l'album sono già uguali). Il cronista e `salvataggi.py` nuovi non si pubblicano: valgono dalla prossima partita lanciata con `gioca.sh`. **Fatto** prima della F6.4 (confronto in sola lettura).
- **Da far approvare all'utente** (i testi sono già nei listati e collaudati). **Decise** il 9/10/2026 con le consigliate (§7): i pugni, le 15 varianti tenute, le due piccolezze lasciate così.
  - **la battuta di R21** (§3.3): «Stringe i pugni» invece di «Stringe il gancio». Consiglio i pugni. Se si preferisce il gancio, la forma «Tira fuori il gancio dalla tasca del grembiule e lo stringe…» chiede di ritoccare anche la variante a «stivius», dove Yorl tira fuori il gancio di tasca: nella stessa conversazione lo farebbe due volte;
  - **le 15 varianti dopo la reazione** del lotto R2 (§3.3). Come le otto della F6.2, approvate il 9/10, non erano nell'elenco deciso. Consiglio di tenerle;
  - **piccole, facoltative**: Stivius che con R23 dice «Sì. Ok. Sì.» tre volte di fila al primo incontro (si può accorciare); Marney che a «michael» parla ancora come nell'originale finché il fantasma non trova pace (lo vuole l'elenco deciso). Consiglio di lasciarle così.
- **Una frase di ScummVM, da decidere**: la seconda parte del congedo della zingara (`traduzione/scummvm_extra.po:83`) dice ancora «Con un sorriso misterioso, ti porge la fiasca dai liquidi scintillanti. "Bevete di queste acque...». La voce di `narrazione.po` dice «Con un sorriso arcano, ti porge la fiasca di liquidi scintillanti. "Bevete queste acque...». Allinearla è solo coerenza, come per la prima parte. Consiglio di allinearla. **Decisa** il 9/10/2026: allineata in `traduzione/scummvm.po:2559` e `scummvm_extra.po:83` (§7); entra nel gioco con la build vera delle 14:17 della F6.4 (`u6it_cut.tab`, «sorriso arcano»).
- **Documenti di altri da allineare**, con note brevi e datate. **Fatti tutti** nella F6.4, dal lavoro dei documenti (`f6/prove/f64/documenti/LEGGIMI.txt`), compreso il facoltativo di `telemetria.py:420`; la nota di R21 in `f6/reazioni.md:584` dice la battuta approvata:
  - `f6/reazioni.md:582-583`: la battuta di R21, inglese e italiana, è ancora col gancio (se il cambio viene approvato);
  - `f6/fili.md:264` e `mappa/ricerca/revisione.md:236-237`: la prova di R26 è fatta (§4.2);
  - `f6/prove/f62/sito/LEGGIMI.txt`: dice ancora che «Skara Brae ricorda Quenton» entrerà rilanciando `dati_f62.py`; è entrato;
  - `f6/prove/f63/dialoghi/LEGGIMI.txt`, «Misure»: Stivius ha 4771 byte, non 4758 (la somma di +5169 torna con 4771);
  - facoltativo, `mappa/telemetria.py:420`: `migra()` apre una sessione solo sulle righe «Riprendi». Riempie la tabella delle sessioni solo per una cronaca di prima della F5.2, che non può avere righe «Comincia il viaggio», quindi oggi non cambia nulla. Per coerenza può accettare anche quelle.

**F6.4, le piccole missioni nuove e il gesto: fatta** (9/10/2026, mattina e pomeriggio). Il lavoro è stato fatto in parallelo da quattro agenti, ciascuno sui suoi file: i dialoghi in due metà, che hanno scritto lo stesso `traduzione/dialoghi.po` ciascuno col suo script sotto lo stesso lucchetto, il sito dei fili e i documenti rimasti dalla F6.3. Poi tre collaudi (ScummVM, sito, documenti) li hanno rifatti e cercato di romperli, e due correzioni hanno riprodotto e corretto sei dei sette difetti trovati (§4.8). Alla partenza non c'erano lavori lasciati a metà. Nessuno ha toccato i salvataggi veri (`SAVEGAME` e `CONFIG.U6` di `build/ul6` hanno gli md5 di prima), il sito pubblicato o la configurazione di ScummVM. La build vera l'ha rifatta solo la correzione dei dialoghi, alla fine (14:17), ed è quella ricontrollata alla chiusura. Niente commit.

| Parte | Dove | Prove |
|---|---|---|
| I sei fili (D20-D27, tutte a) e i rami di Lenora e Boskin (decisione del 9/10) | 15 listati in `mod/converse` (§3.4; da 48 a 61 listati in `mod/`); `traduzione/dialoghi.po`; `build/ul6` | §3.4, §4.8: collaudati; `qa.py` 0 errori; misure al §2.4 (dei toccati il più lungo è l'Armaiolo, 5152 byte; il più lungo resta Gideon) |
| L'obolo (D28 a) | `mod/converse/A047_Heftimus.u6s` | §3.5, §4.8 |
| Il `.po` | 68 voci nuove; «Quanto oro le date?» di Penumbra e Sylaina dopo il collaudo | `qa.py` 0 errori e i 13 avvisi di prima; `po_f64a.py`, `po_f64b.py`, `fix-dialoghi/po_fix_dono.py`, tutti sotto `flock` |
| Il catalogo e gli indizi | `W:dati/catalogo.json`: sei missioni (115-120), 17 passi, «Fili ricuciti» e «Un cuore grande»; da 32 a 38 missioni, da 167 a 184 passi, da 124 a 126 traguardi. `W:dati/indizi.json`: 17 indizi. Li scrive `f6/prove/f64/sito/dati_f64.py` | il banco; `controlla_traguardi.py` «tutto torna»; il collaudo del sito 189 su 189 |
| Le reazioni | `W:dati/reazioni.json`: le fonti di R13 e R14, spostate dalle varianti | `dati_f62.py` «già così» |
| L'album | `W:dati/album.json`: 310 coppie; `mappa/strumenti/genera_album.py` (`presentazione()`, `SE_STESSO_IF`) | rifatto alla chiusura in una copia: identico |
| Il banco del cronista | il gruppo F6.4, 11 prove, e `--prima-f64`; due ritocchi alle prove della F6.2 e della F6.3 perché contino a parte i bit e i traguardi della F6.4 | alla chiusura tutti verdi (§4.8) |
| I documenti rimasti dalla F6.3 | note datate in `mappa/studio/TELEMETRIA.md`, `f6/fili.md:264`, `mappa/ricerca/revisione.md:237`, `f6/prove/f62/sito/LEGGIMI.txt`, `f6/prove/f63/dialoghi/LEGGIMI.txt`; `mappa/telemetria.py:420` | il collaudo dei documenti |
| La chiusura | `f6/prove/f64/chiusura/`: le misure (`misura_dopo_f64.txt`) e il banco (`esito_banco_cronista.txt`) | §4.8, «Riprovato alla chiusura» |

**Che cosa resta dopo la F6.4** (scritto alla chiusura della F6.4; com'è andata, aggiornato alla chiusura della F6.5).
- **Pubblicare il sito** (`mappa/pubblica.sh`, lo lancia l'utente). Aspettano cinque file di `W:dati/`: `catalogo.json`, `indizi.json`, `album.json`, `reazioni.json` e `manuale.json` (confronto in sola lettura con la cartella del sito (`U6_SITO`, di serie `sito/`); le pagine e gli altri dati sono già uguali). Il cronista non è cambiato; `telemetria.py` sì, ma non si pubblica: vale dalla prossima partita. **Fatto** prima della F6.5 (confronto in sola lettura).
- **Da far approvare all'utente** (i testi sono già nei listati e collaudati). Consiglio di tenerli tutti. **Approvati tutti** il 9/10/2026, con il luogo «Britain e Cove» (§7, nota in testa):
  - **Sylaina e il mantello di tempesta** (§3.4): il mantello 81 nella compagnia non conta come tesoro trovato, diversamente dalla scheda, perché altri due mantelli del mondo farebbero svelare il tesoro e dare +5 a chi non l'ha trovato. Per rimetterlo basta una condizione in più, scritta al §3.4;
  - **Artegal dice il proprio nome** («Ditele che Artegal è vivo»; la bozza diceva «Tell her I live»), così il nome che compare sullo schermo ha una ragione nel testo;
  - **Sasha risponde anche ad «arta»**, perché nella canzone inglese il nome è Artagel;
  - **la riga di Lazeena dopo la strofa è in rima**, come tutto ciò che dice;
  - **le nove varianti dopo la chiusura** di «Troppo tardi?» (sei del Fabbricante, due dell'Armaiolo, una del Guaritore), che non erano nell'elenco deciso, come quelle delle reazioni approvate il 9/10;
  - **testo nostro**: le due battute di Heftimus e la riga «dopo» del Fabbricante;
  - **la domanda di Penumbra** «Quanto oro le date?», una traduzione di prima della F6.4 cambiata come quella di Sylaina (§4.8, difetto 3). Per lasciarla com'era basta rimettere «\n\nQuanto le date? » alla riga 10645 del `.po`, ma con due cifre la somma torna a spezzarsi.
- **Da decidere, piccole**: il luogo di «La Colomba di Cove» dice «Britain e Cove» (Cove la dicono già la sintesi e Lazeena nel gioco; per toglierla basta cambiare il luogo in `dati_f64.py` e rilanciare); de Hugh racconta che Sin'Vraal non sa volare ed era schiavo anche a chi gli ha solo chiesto il nome (la condizione decisa è il solo bit 0; §3.4). Il luogo è **deciso**: resta «Britain e Cove». Per de Hugh non risulta una decisione: resta aperta (sotto, dopo la F6.5).
- **Da rileggere**: il difetto minore trovato dal collaudo dei documenti (§4.8, difetto 7), il cui testo non è arrivato né alla correzione né alla chiusura. *Ancora da rileggere alla chiusura della F6.5.*
- **Da sapere, fuori dalla F6.4**: in altre domande seguite da un numero la somma può spezzarsi come quella di Sylaina, quando la domanda segue il testo sulla stessa riga e contiene il nome del giocatore (Anya, Nomaan: dipende dalla lunghezza del nome; `f6/prove/f64/fix-dialoghi/verifica_prompt.txt`). Nessuna oggi si spezza con certezza. **Corrette nella F6.5**: il nome viene prima della domanda (§3.7, «Fatto in più»).

**F6.5, i difetti dell'originale: fatta** (9/10/2026, pomeriggio e sera). Il lavoro è stato fatto in parallelo da quattro agenti, ciascuno sui suoi file: i dialoghi in due metà (le consegne con Charlotte e Mortude; la resurrezione), il motore (la D52) e i registri. Il `.po` l'ha scritto un solo agente, con il suo script sotto il lucchetto comune. Poi tre collaudi (ScummVM, motore, registri) li hanno rifatti e cercato di romperli, e due correzioni hanno riprodotto e corretto i difetti trovati (§4.9). Il lavoro è stato interrotto dal riavvio della sessione e ripreso, e alla chiusura non c'erano modifiche a metà. Nessuno ha toccato i salvataggi veri (`SAVEGAME` e `CONFIG.U6` di `build/ul6` hanno gli md5 di prima), il sito pubblicato o la configurazione di ScummVM. La build vera l'ha rifatta solo la chiusura (20:05). Niente commit.

| Parte | Dove | Prove |
|---|---|---|
| Le cinque consegne (D31 a) | `mod/converse/A075_Sandy.u6s`, `A035_Ephemerides.u6s` (sui mod della F3), `A061_Pridgarm.u6s`, `B017_Homer.u6s`, `B057_Morchella.u6s` (nuovi in `mod/`): `DELETE` dal portatore, un controllo, `NEW` al personaggio, il premio solo dopo (§3.7) | §4.9: con l'oggetto nello zaino, in una borsa, in una borsa nella borsa, indossato o impugnato, e senza; il cronista segna i passi della torta, delle lenti, del mantello e del pezzo di mappa |
| La resurrezione pagata (D32 a, D53 a) | `mod/converse/A026_Tiberius.u6s` (sul mod della F6.1), `A081_Tobatha.u6s` (sul mod della F5.7), `A037_Dargoth.u6s`, `A065_Tara.u6s`, `A087_Dezana.u6s`, `B049_Stephanie.u6s` (nuovi): `DELETE` delle monete dal portatore prima di `RESURRECT` | §4.9: nei sei guaritori; la colletta come prima |
| Charlotte (D33 a) e Mortude (D34 a) | `mod/converse/A095_Charlotte.u6s`, `B002_Mortude.u6s` (nuovi): il ciclo della lana; il bit 0 al nome | §4.9 |
| Il `.po` | `traduzione/dialoghi.po`: una voce nuova (Ephemerides) e due traduzioni (Anya e Nomaan, col nome prima della domanda); `f6/prove/f65/dialoghi-a/po_f65a.py`, sotto `flock` | `qa.py` 0 errori e i 13 avvisi di prima |
| La qualità in ScummVM (D52 a) | `scummvm-it/engines/ultima/nuvie/core/converse_interpret.cpp` (`match_quality`, `:1639-1656`; `DELETE` `:699`, `GIVE` `:712`, `OBJINPARTY` `:1076-1082`), `converse_interpret.h:267`, `actors/actor.cpp:839-846`, `actor.h:654`; il binario (sha1 `f23e99d4b769`); `tools/scummvm-it.patch` | §4.9: coi due binari su tutti i dialoghi che passano una qualità; la patch uguale a `git diff v2.9.0`, provata su un albero pulito |
| L'interprete | `tools/u6interp.py`: le regole della D52; la scorta dei personaggi da `ul6/SAVEGAME`, con la qualità (correzione); `tools/test_u6interp.py` | 84 prove su 84; i 270 listati girano |
| Catalogo, indizi, album | `W:dati/catalogo.json` e `indizi.json`: le fonti di 25 voci, che citavano il `GIVE` dell'originale o righe spostate, e la nota tecnica di una condizione, da `f6/prove/f65/registri/dati_f65.py`; i testi per il giocatore non cambiano. In più `dati_f61.py` e `dati_f64.py` hanno riscritto le righe spostate dal commento di Tiberius e dalla voce nuova del `.po`. `W:dati/album.json`: il bit 0 di Mortude (311 coppie) | `dati_f65.py` «già così»; `controlla_traguardi.py` «tutto torna»; l'album rifatto in una copia: identico |
| Il banco del cronista | il gruppo F6.5, 6 prove; `dati_f65.py` fra i generatori in qualunque ordine; il bit di Mortude contato a parte | alla chiusura tutti verdi (§4.9) |
| Le prove in più | l'originale prende con `DELETE` anche gli oggetti indossati o impugnati; `HASOBJ` dell'originale trova un oggetto in una borsa; un oggetto dato da un dialogo va in testa all'inventario (§4.2, «Com'è andata nella F6.5») | §4.9 |
| La chiusura | `f6/prove/f65/chiusura/`: le misure, il banco, gli md5 e gli esiti degli strumenti | §4.9, «Riprovato alla chiusura» |

**Che cosa resta dopo la F6.5.**
- **Pubblicare il sito** (`mappa/pubblica.sh`, lo lancia l'utente). Aspettano quattro file di `W:dati/`: `catalogo.json` e `indizi.json` (solo le fonti e la nota tecnica della condizione di `runa_giustizia/chiave_resa`, che il sito non mostra), `album.json` (il nome di Mortude conta per «che cosa sai di…») e `manuale.json`. Confronto in sola lettura con la cartella del sito (`U6_SITO`, di serie `sito/`): le pagine e gli altri dati sono già uguali. Il cronista non è cambiato. **Fatto** prima della F6.6 (confronto in sola lettura, 14/10/2026). Dopo, `catalogo.json` è cambiato per Mortude (sotto) e aspetta di nuovo.
- **Da decidere, piccole**:
  - **«Di casa a Paws»**: il traguardo del catalogo chiede di conoscere gli abitanti di Paws, ma non conta Mortude, perché il suo nome non si accendeva mai. Dalla F6.5 si accende. Consiglio di aggiungerlo: è un abitante di Paws come gli altri, e costa una condizione in `W:dati/catalogo.json` (`di_casa_a_paws`), che è scritto a mano;
  - **de Hugh e Sin'Vraal**, rimasta dalla F6.4 (sopra): consiglio di lasciarla com'è.

  **Decise** il 9/10/2026, con le consigliate (§7, nota in testa): Mortude entra in «Di casa a Paws» (lo scrive `f6/prove/f65/registri/dati_f65.py`, `paws_con_mortude`; `W:dati/catalogo.json` aspetta la pubblicazione), de Hugh resta com'è.
- **Da fare, piccole, in file di altri**:
  - `tools/u6interp.py`: `HASOBJ` che trova un oggetto in una borsa non è più «non provato» (prova `char_borsa`); `DELETE` prende anche gli oggetti indossati o impugnati; gli oggetti creati da `NEW` e `GIVE` vanno in testa all'inventario (oggi l'interprete li mette in fondo). E, come proponeva il lavoro della resurrezione, prove in `verifica()` sul ramo nuovo dei guaritori (chi porta il corpo e ha le monete paga): oggi le prove di Tiberius usano il listato originale e quelle di Tara passano dalla colletta;
  - il commento di `match_quality` (`N:core/converse_interpret.cpp:1639-1649`) e `f6/prove/f65/motore/LEGGIMI.txt` §3 non nominano i maestri d'ascia. Toccare il commento vuol dire ricompilare e rifare la patch: conviene farlo con la F6.7, che tocca comunque il motore. *Il commento è fatto nella F6.7 (lavoro motore 1), nelle stesse 11 righe.*
- **Da sapere**:
  - in ScummVM `GIVE` crea ancora l'oggetto per chi riceve anche se chi lo dà non l'ha, o l'ha con un'altra qualità: è la regola di Nuvie, fuori dalla D52 (§4.2);
  - il fuoco fatuo che va dritto allo scambio dei mantra saluta con «Arrivederci, ''», perché il nome lo chiede solo il saluto (`src/converse/B102_Wisp.u6s:15-16`, `67`): è dell'originale, visto nei due binari di ScummVM. È registrato in `traduzione/bug_originali.md`, «Corretti in F6.5», fra le note;
  - nelle partite cominciate prima della F6.5, una lente consegnata a Ephemerides da una borsa è rimasta al giocatore col bit 7 acceso. Alla visita con la spada di vetro il `GIVE` di Ephemerides ne crea un'altra, e il giocatore ne ha due (§5.1).

**F6.6, le botteghe: fatta** (9/10/2026, sera; le correzioni e la chiusura il 14/10/2026). Il lavoro è stato fatto in parallelo da tre agenti, ciascuno sui suoi file: il listino (il generatore, le correzioni a mano, P-B3), le pagine e i traguardi. Accanto, sui suoi file, lavorava la F6.7. Poi tre collaudi (listino, pagine, traguardi) li hanno rifatti e cercato di romperli, e tre correzioni hanno riprodotto e corretto i diciotto difetti che dipendevano dalla F6.6 (§4.10). Le correzioni, fermate dal limite d'uso la sera del 9/10, sono state riprese il 14/10: ognuna ha confrontato i suoi file con la copia di prima del suo tentativo e l'ha completato. Nessuno ha toccato i listati, `build/ul6`, i salvataggi veri, il sito pubblicato, la configurazione di ScummVM o i file della F6.7. Niente commit.

| Parte | Dove | Prove |
|---|---|---|
| Il generatore del listino (D36 a, D37 a) | `mappa/strumenti/genera_botteghe.py`, col formato del file e l'uso nel docstring; `mappa/manuale/botteghe_correzioni.json` (32 botteghe, i difetti, «che cosa non c'è», P-B3); usa `tools/u6interp.py` come modulo, senza cambiarlo | `--controlla` provato su due radici finte, con listati ritoccati; il file rifatto con e senza cache è identico al byte (§4.10) |
| Il listino | `W:dati/botteghe.json`, versione 2: 83 botteghe, 450 voci, 23 insegne, 6 giri, 6 difetti, 4 «che cosa non c'è», P-B3 | il collaudo del listino: 43 botteghe voce per voce contro i listati, le ore di tutte le 83 |
| P-B3 (§4.2) | la voce del libro di Dr Cat e `prove` nel listino; `traduzione/bug_originali.md` | quattro carichi (§4.10) |
| La regola comune | `U6.Botteghe`, `W:assets/comune.js:384-866`, accanto a `U6.Agenda`, che non cambia | `botteghe_node.js`: 18 su 18, e la settimana in un giro uguale a `U6.Agenda.voce` in tutte le 168 ore di ogni bottega |
| Il libro «Botteghe» (D35 a, D38 a, D39 a) | `W:manuale.php` (il sesto libro, tessera 608, pelle viola; la navigazione non cambia), `W:assets/manuale.js`, `W:assets/css/pagine/manuale.css` | il collaudo delle pagine: 71 su 71 coi dati di prova, 59 su 59 col file vero; `spoiler_libro.py` e `verifica_pagine.py` ai tre livelli |
| Lo strato della Mappa | `W:assets/app.js` (il rotolo «Mostra», spento di serie), `W:assets/css/pagine/mappa.css` | i popup alle 3, alle 10 e alle 13 |
| La sezione «Bottega» dei Personaggi | `W:assets/personaggi.js`, `W:assets/css/pagine/personaggi.css` | il collaudo delle pagine |
| I traguardi (D41 a) | `W:dati/traguardi_nuovi.json` (nove voci dopo `mantello_di_tempesta`), `mappa/strumenti/controlla_traguardi.py`, `mappa/studio/traguardi_verificati.md` §7.1, `mappa/LEGGIMI.md`; il gruppo F6.6 del banco del cronista. Il cronista non cambia | `controlla_traguardi.py` «tutto torna» (255, 56 segreti); il banco F6.6 131 su 131; la pagina Traguardi 706 su 706 |
| I registri | `traduzione/bug_originali.md` («Le botteghe (F6.6)», Terri, la riga di P-B3), `tools/README.md` («Come modulo, per il listino delle botteghe», un limite noto), `mappa/LEGGIMI.md` (le botteghe, l'ordine di rigenerazione, i limiti) | — |
| La chiusura | `f6/prove/f66/chiusura/`: gli esiti del generatore, del controllore, dell'interprete, del banco e delle pagine | §4.10, «Riprovato alla chiusura» |

**Che cosa resta dopo la F6.6.**
- **Pubblicare il sito** (`mappa/pubblica.sh`, lo lancia l'utente o chi coordina). Della F6.6 aspettano dieci file: `W:dati/botteghe.json` (nuovo), `W:dati/traguardi_nuovi.json`, `W:manuale.php`, `W:assets/comune.js`, `manuale.js`, `app.js`, `personaggi.js` e `W:assets/css/pagine/manuale.css`, `mappa.css`, `personaggi.css`. Aspetta anche `W:dati/catalogo.json`, per Mortude in «Di casa a Paws» (sopra). Confronto in sola lettura con la cartella del sito (`U6_SITO`, di serie `sito/`), il 14/10/2026: gli altri file sono uguali, salvo `W:assets/diario.js`, che è della F6.7 e si pubblica con lei. Il cronista non cambia.
  - **Attenzione a `comune.js`**: oltre a `U6.Botteghe` ha la riga della F6.7 `AGENDA_SCUMMVM_COL_GIORNO = true` (`:164`). Pubblicato così, il sito dà alle partite le agende col giorno della settimana, come l'originale. I sorgenti e il binario di `scummvm-it/` lo fanno già (D40, `f6/prove/f67/m1/LEGGIMI.txt`), ma la F6.7 non è chiusa. Se si pubblica la F6.6 prima, conviene pubblicare `comune.js` con quella riga a `false`, com'è oggi sul sito, oppure aspettare la F6.7. Le pagine delle botteghe vanno bene nei due casi: il collaudo le ha provate con le due regole (`f6/prove/f66/fix-pagine/`, `col_regola_vecchia.py`).
- **Da decidere, piccola: la colletta di Fentrissa** (§3.8). *Decisa il 14/10 e fatta nella F6.8 (sotto), con la moneta di ScummVM.* Si può correggere nella mod con una condizione, `IF 8 VAR 23 VAR LE` a `src/converse/B022_Fentrissa.u6s:219`: un listato nuovo in `mod/`, una build, la prova nel gioco, poi `genera_botteghe.py` (il difetto passa a «corretto nella versione italiana»). Oppure si lascia com'è, registrata. Consiglio di correggerla: fa perdere monete senza dirlo, e nessun testo cambia. La moneta in più di ScummVM (`NEW` di 0 monete) resterebbe: è del motore, e va con la F6.7 o dopo.
- **Da fare, piccole, in file di altri** (chi le fa rilanci poi ciò che legge quei file):
  - `mappa/strumenti/genera_botteghe.py` e `botteghe_correzioni.json`: un livello di spoiler per le voci di «che cosa non c'è» (i campi `spoiler`, `breve`, `scopre`, che le pagine sanno già leggere, da documentare nel docstring). Oggi valgono tutte 2: con «Prudente» addestratori e prezzi legati al karma si leggono in breve, senza le parentesi. La proposta delle pagine: addestratori, traghetti e karma col livello 0 (con «Nessuno» le pagine tolgono da sé i nomi di chi non si è incontrato), Aiuto e Armageddon com'è oggi, o con lo `scopre` di un passo dei fuochi fatui;
  - `tools/u6interp.py`: `NEW` di 0 monete non deve creare nulla (`tools/README.md`, il limite noto). *Fatto nella F6.9;*
  - `mappa/studio/COMPONENTI.md`: nella tabella «Livello di spoiler» le righe del libro «Botteghe» e dello strato della Mappa; al §5 bis le classi nuove (`bottega`, `testa-bottega`, `listino`, `note-voce`, `segno-bottega` con `.chiusa`, i pallini `bottega` e `bottega-chiusa`, `sezione-bottega`, `foglio-listino` e `foglio-listino-scheda`);
  - `W:assets/statistiche.js`: nel libro mastro i nomi dei bottegai potrebbero portare a `manuale.php#nN` (`f6/botteghe.md` §10);
  - due commenti dicono ancora 246 traguardi: `W:assets/traguardi.js:2` e `mappa/strumenti/estrai_grafica.py:963`;
  - `f6/botteghe.md` §8 e §15: P-B3 non è più «da provare»; e il commento di `W:assets/comune.js:387` rimanda per il formato a `botteghe.md` §9, mentre il formato vero è nel docstring del generatore.

  *Fatti nella F6.8 (lavoro del sito, §4.12) gli ultimi quattro; resta il livello di spoiler di «che cosa non c'è» (sotto, «Che cosa resta per la F7»).*
- **Da sapere**:
  - la F6.6 non cambia nulla nel gioco: i listati sono quelli della F6.5;
  - nel listino la tabella del libro di Dr Cat ha i prezzi di ScummVM; nell'originale, con molte monete addosso, 10 di più (P-B3);
  - «Lo sconto dei soci» ripete «Collega di gilda» del catalogo, come la D41 (a) accetta. Se il doppione non va, l'alternativa scritta dalla correzione (`f6/prove/f66/fix-traguardi/LEGGIMI.txt`, punto 1) è tenere un acquisto da Budo e cambiare il titolo, sapendo che la condizione non guarda né l'ordine né il prezzo;
  - lo strumento del collaudatore `spoiler_libro.py` segnala ancora «Armageddon» e «Nim»: non sono difetti (§4.10).

**F6.7, il motore: fatta** (9/10/2026, sera: il canto nel cronista, le agende e le rifiniture; 14/10/2026: la carta, il canto nel motore, i collaudi, le correzioni e la chiusura). Il lavoro è stato fatto da quattro agenti: il canto nel cronista in parallelo, e tre lavori sul motore in fila sullo stesso albero (le agende con le rifiniture, la carta, il canto). Poi tre collaudi (ScummVM, il cronista, il codice) li hanno rifatti e cercato di romperli, e due correzioni, del cronista e del motore, hanno riprodotto e corretto i difetti (§4.11). Accanto, sui suoi file, lavorava la F6.6. Il lavoro, fermato dal limite d'uso la sera del 9/10, è ripreso il 14/10; la carta è ripartita dal tentativo interrotto. Nessuno ha toccato i salvataggi veri, il sito pubblicato o la configurazione di ScummVM; la build vera l'ha rifatta solo la chiusura. Niente commit.

| Parte | Dove | Prove |
|---|---|---|
| Le agende col giorno (D40 a) | `N:actors/actor.cpp` (`getScheduleDayPos`, `:1298-1332`, chiamata da `getSchedulePos`, `:1279`) | sette giorni, 196 casi su 196; al caricamento 28 su 28 (§4.11) |
| L'arrivo come l'originale (D40 a) | `L:actor.lua:1988-2030`, `2066-2080`; `L:init.lua:490-491`; `N:script/script_actor.cpp:1226-1242`; `N:actors/actor.cpp:2010-2186` (`WalkInPathFinder`, `walk_in_to_schedule`), `actor.h` | Ariana alla taverna, anche dopo un caricamento; Taynith a Paws negli stili con la finestra grande e nella porta stretta |
| Gli strumenti (D46 a) | `N:usecode/u6_usecode.cpp` (`play_instrument`), `N:keybinding/keys.cpp` e `keys.h` (`is_modifier_key`) | lettera, freccia, Invio, Esc, il tastierino, i modificatori |
| La finestra di testo e l'aiuto dei tasti (D47 a) | `N:views/view_manager.cpp`, `scroll_widget_gump.cpp`, `scroll_view_gump.cpp` e `.h`, `sign_view_gump.cpp` e `.h`; `N:keybinding/keys.cpp` (`buildKeyHelp`, e Maiuscole da sola); 12 voci `gui/tasto` in `traduzione/scummvm_extra.po` | un libro lungo e il diario con «Testi in finestra», il cartello, il tasto tenuto premuto; H |
| Il vento sotto terra | `N:core/weather.cpp` (`Weather::load`) | «Vento:C» col byte a 0 e a 2 |
| Le comodità nuove nella purista (D51 a) | `N:misc/comforts.cpp` (`purist_for_new_comforts`); `mappa/studio/COMODITA.md`, «Le comodità nuove e la modalità purista» | cinque casi, più quelli della carta e del canto e un file purista di un motore di prima |
| La carta (D42 a, D43 a) | `N:gui/widgets/world_map.h` e `.cpp` (nuovi), `N:keybinding/key_actions.cpp` e `.h`, `keys.cpp`, `N:metaengine.cpp`, `N:usecode/u6_usecode.cpp` e `.h`, `N:misc/comforts.cpp` e `.h`, `engines/ultima/module.mk`; 7 voci in `scummvm_extra.po` | superficie, sotterraneo, Terra dei Gargoyle, purista, D51, menu, stili, mirino, sfera con e senza ferita |
| Il canto nel motore (D29 a, D30 a) | `N:misc/bard_song.h` e `.cpp` (nuovi), `N:core/timed_event.cpp` e `.h`, `N:misc/journal.cpp` e `.h`, `N:misc/live_state.cpp`, `N:script/script.cpp`, le comodità; 2 voci in `scummvm_extra.po` | compagnie di 4 e di 8, i nomi più lunghi, undici file che non tornano, il bardo, il cronista vero |
| Il canto nel cronista (D29 a, D30 a) | `mappa/cronista.py` (`CantoBivacco`), `W:assets/diario.js` (il tipo `canto`), `mappa/studio/TELEMETRIA.md` §10; il gruppo F6.7 del banco del cronista, 15 prove | 241 controlli; 9564 strofe di prova |
| Il sito | `W:assets/comune.js:164` (`AGENDA_SCUMMVM_COL_GIORNO = true`), `W:assets/diario.js` | il sito come il gioco in 196 casi su 196; il Diario in chromium, console pulita |
| Il binario, `ultima.dat`, la patch | `scummvm-it/scummvm` (sha1 `8f9d19113ad2`), `scummvm-it/dati/ultima.dat` (md5 `9a0dfb4b0ea6`), `tools/scummvm-it.patch` (md5 `abb2b1bf85e8`, 101 file, uguale a `git diff v2.9.0`) | su un albero pulito, nessun avviso nuovo in `engines/`; `make -n` non ricompila nulla |
| La build vera | `build/ul6`: cambiano solo `u6it_msg.tab` e `u6it_gui.tab` | `SAVEGAME` e `CONFIG.U6` con gli md5 di prima; `u6it.py check`, `qa.py`, `roundtrip.py`, `test_build.py` |
| I registri | `mappa/studio/COMODITA.md` (la D51, la finestra di testo, le note della carta e del canto), `mappa/studio/TELEMETRIA.md` (§5, §10.3, §10.5, §10.6, §10.7), `traduzione/bug_originali.md` («Bug del motore»: strumenti e finestra di testo corretti, cinque righe nuove), `mappa/LEGGIMI.md` (agende, canto, carta, limiti), `tools/README.md` (che cosa fa la patch) | — |
| La chiusura | `f6/prove/f67/chiusura/`: gli esiti, le copie di prima dei file toccati | §4.11, «Riprovato alla chiusura» |

**Che cosa resta dopo la F6.7.**
- **Pubblicare il sito** (`mappa/pubblica.sh`, lo lancia l'utente). Della F6.7 aspettano tre file: `W:assets/diario.js` (il tipo `canto`, col filtro «Canti»), `W:assets/comune.js` (`AGENDA_SCUMMVM_COL_GIORNO = true`; è lo stesso file delle botteghe della F6.6) e `W:dati/manuale.json`. Con loro i dieci file della F6.6 e `W:dati/catalogo.json` (Mortude): ora si possono pubblicare tutti insieme, e l'avvertenza della F6.6 su `comune.js` cade. Il cronista non sta nel sito: `mappa/cronista.py` col canto vale già alla prossima partita lanciata con `gioca.sh`, e scrive la riga `canto` anche prima che `diario.js` sia pubblicato.
- **Nel gioco** non c'è niente da fare: `gioca.sh` usa già il binario, `ultima.dat` e la build vera di oggi.
- **Aperto, nel motore** (un giro piccolo: sorgenti, compilazione, patch, una prova):
  - le correzioni della D47 e dei modificatori valgono anche per Martian Dreams e Savage Empire (`buildKeyHelp`, il `DO_ACTION_KEY` di `ScrollWidgetGump::KeyDown`, il `lock_input` di `ViewManager::open_scroll_gump` e, per simmetria, di `open_sign_gump`, `ScrollViewGump::HandleEvent`, `is_modifier_key` in `KeyBinder::HandleEvent`): vanno messe sotto `get_game_type() == NUVIE_GAME_U6`. Nel nostro progetto non si vede, perché giochiamo solo Ultima VI, ma conta per una proposta a ScummVM;
  - il commento della comodità `canto_bardo` (`N:misc/comforts.cpp:71`) dice ancora «before the sleep»;
  - nello stile nuovo la pergamena dei messaggi resta in inglese («Read the map:», «Use-», «Done»): `MsgScrollNewUI::display_string` (§3.9);
  - nel dialogo il primo tasto dopo il saluto si perde, anche con una «a»: visto dal lavoro della carta, non indagato; *chiuso nella F6.8: è il tasto che chiude la pausa di pagina, come nell'originale (`COMODITA.md`, «Il primo tasto dopo il saluto»)*;
  - in ScummVM `NEW` di 0 monete ne crea una (la colletta di Fentrissa, §5.0 della F6.6): la F6.7 non l'ha toccato;
  - da sapere, uguali a prima della F6.7: Patrick (99) nella prova della porta di Paws resta fermo, perché ha la strada di Nuvie, che bloccata non si ricalcola; nello stile di serie J tenuto a lungo sfoglia il diario fino in fondo e a volte lascia un «cosa?»; le tabelle della traduzione restano in memoria per tutta la sessione, quindi anche se dal launcher si avvia un altro gioco di Nuvie (c'era dalla F5).
- **Aperto, nel sito e negli strumenti, in file della F6.6**: i commenti di `W:assets/comune.js:151-153` e il testo di `agendaSpiega` per la regola vecchia, che non esce più; la tessera 697 (il liuto) in `ICONE['diario']` di `mappa/strumenti/estrai_grafica.py`.
- **Da sapere**:
  - chi va al lavoro vicino alla compagnia arriva più tardi che nell'originale (Ariana verso le 19:25 invece che alle 19:14) e da lontano arriva sempre; al caricamento i personaggi vanno al posto dell'agenda, mentre l'originale li lascia dov'erano. Il giro attorno a chi blocca e lo scambio di posto sono scelte nostre, provate solo a Paws e a Britain (§3.8);
  - una strofa può scadere nelle 24 ore proprio durante il sonno, e allora quel bivacco non canta;
  - nel cronista il canto ripete a volte la parola del titolo («Di "La Runa del Valore" / canto il valore.»), e «Uomo di mondo» e l'arrivo alla terza città restano due imprese: visti, lasciati.
- **Facoltativo**: un gruppo F6.7 del banco che controlli la costante del sito; il campo `canto` dell'evento `riposo`.
- **Dopo**: la colletta di Fentrissa (decisa il 14/10), poi la F6.8.

*Com'è andata* (alla chiusura della F6.8): il sito della F6.6 e della F6.7 è pubblicato (alla chiusura della F6.8 la cartella del sito (`U6_SITO`, di serie `sito/`) differisce da `W:` solo per i sei file della F6.8, confronto in sola lettura). Nel motore sono fatti tutti e cinque gli aperti: le correzioni sotto Ultima VI, il commento di `canto_bardo` («when the party lies down to sleep», `N:misc/comforts.cpp:71-72`), la pergamena dello stile nuovo, `NEW` di 0; il tasto «perso» dopo il saluto non è un difetto (§4.12). Nel sito e negli strumenti, fatti tutti e due. I due facoltativi restano (sotto).

**F6.8, lo slot «Salvataggio Originale»: fatta** (14 e 15/10/2026), con la colletta di Fentrissa e le rifiniture rimaste dalla F6.6 e dalla F6.7. Il lavoro è stato fatto da quattro agenti: la colletta e le rifiniture del sito in parallelo, e due lavori sul motore in fila sullo stesso albero (le rifiniture, poi lo slot). Poi tre collaudi (ScummVM, sito, codice) li hanno rifatti e cercato di romperli, e due correzioni hanno riprodotto e corretto i quattro difetti (§4.12). Il lavoro è ripartito dopo un riavvio della macchina, e alla ripresa nessuno aveva modifiche a metà. Nessuno ha toccato i salvataggi veri, il sito pubblicato o la configurazione di ScummVM; la build vera l'ha rifatta solo la chiusura. Niente commit.

| Parte | Dove | Prove |
|---|---|---|
| Lo slot «Salvataggio Originale», protetto (D48 a) | `N:metaengine.cpp` (`originalSaveDescription`, `listSaves`), `metaengine.h`, `N:nuvie.cpp` (`saveGameState`, `quickSave`), `N:misc/translation.cpp` e `.h` (`read_table`, `translate_in_folder`), `N:save/save_game.cpp` (i messaggi); una voce `gui` in `traduzione/scummvm_extra.po` | §3.10, §4.12: ogni strada per salvare nello slot 1, il vecchio salvataggio, il gioco inglese, il launcher, l'albero pulito |
| La colletta di Fentrissa (decisione del 14/10) | `mod/converse/B022_Fentrissa.u6s` (nuovo: la condizione `LE` a `:231`); `build/ul6/CONVERSE.B`; `mappa/manuale/botteghe_correzioni.json` e `W:dati/botteghe.json` («corretto nella versione italiana») | interprete e ScummVM (§4.12) |
| `NEW` di 0 come l'originale | `N:core/converse_interpret.cpp` (`stacks`, `:502-509`; `op_create_new`, `:526-531`) | Shamino senza monete resta senza, senza evento nel registro |
| Le correzioni della F6.7 solo per Ultima VI | `N:views/view_manager.cpp`, `scroll_widget_gump.cpp`, `scroll_view_gump.cpp`, `sign_view_gump.cpp`, `N:keybinding/keys.cpp` | §3.10; letto dal codice per gli altri due giochi |
| La pergamena dello stile nuovo | `N:gui/widgets/msg_scroll_new_ui.cpp`, `msg_scroll.cpp` e `.h` | in italiano; lo stile originale identico pixel per pixel |
| Il sito | `W:assets/comune.js` (i commenti delle agende, il testo della regola vecchia), `diario.js` (un commento), `statistiche.js` (il libro mastro porta alle botteghe), `traguardi.js` (un commento); `mappa/strumenti/estrai_grafica.py` (la 697, `AGGIUNTE`); `mappa/studio/COMPONENTI.md`; `f6/botteghe.md` | 36 prove del lavoro e 45 del collaudo su copie del sito, console pulita |
| Il binario e la patch | `scummvm-it/scummvm` (sha1 `28bee249a35a`), `tools/scummvm-it.patch` (md5 `9e9aa0199f25`, 102 file, uguale a `git diff v2.9.0`); `ultima.dat` non cambia | su un albero pulito, nessun avviso nuovo in `engines/`; `make -n` non ricompila nulla |
| La build vera | `build/ul6`: cambiano solo `CONVERSE.B` e `u6it_gui.tab` | `SAVEGAME` e `CONFIG.U6` con gli md5 di prima; `u6it.py check`, `qa.py`, `roundtrip.py`, `test_build.py`, `test_u6interp.py` |
| I registri | `mappa/LEGGIMI.md` (lo slot, il banco), `tools/README.md` (la sezione «ScummVM»: lo slot, `NEW` di 0, lo stile nuovo, 102 file; «Correzioni»: la colletta), `traduzione/bug_originali.md` (lo slot, la finestra di testo e l'aiuto dei tasti solo in Ultima VI, la pergamena dello stile nuovo; la colletta e `NEW` di 0 corretti), `mappa/studio/COMODITA.md` (lo stile nuovo, il tasto dopo il saluto), `TELEMETRIA.md` (lo slot nei campi di `salvataggio` e `caricamento`) | — |
| La chiusura | `f6/prove/f68/chiusura/`: gli md5, gli esiti degli strumenti, del banco e dei generatori, `citazioni_ferme.py`, il diff della sola F6.8, le copie di prima dei file toccati | §4.12, «Riprovato alla chiusura» |

Le righe dei sorgenti citate nelle parti delle fasi di prima sono quelle del loro momento: la F6.8 ha spostato quelle di `N:core/converse_interpret.cpp` dopo la riga 500 (di 14), quasi tutte quelle di `N:metaengine.cpp` (di 34), alcune di `N:nuvie.cpp`, di `N:save/save_game.cpp` e delle viste. Le righe di oggi stanno in `tools/README.md`, in `traduzione/bug_originali.md` e nelle parti della F6.8 di questo documento; il controllo usato alla chiusura è `f6/prove/f68/chiusura/citazioni_ferme.py` (e `citazioni_ferme_brevi.py` per le citazioni brevi).

**Che cosa resta dopo la F6.8.**
- **Pubblicare il sito** (`mappa/pubblica.sh`, lo lancia l'utente). Aspettano sei file: `W:assets/comune.js` (commenti e il testo della regola vecchia, che non esce), `W:assets/diario.js` (un commento), `W:assets/statistiche.js` (il libro mastro porta alle botteghe del Manuale), `W:assets/traguardi.js` (un commento), `W:dati/botteghe.json` (Fentrissa: il difetto «corretto nella versione italiana», senza la frase sulla moneta di ScummVM) e `W:dati/manuale.json`. Confronto in sola lettura con la cartella del sito (`U6_SITO`, di serie `sito/`) alla chiusura: gli altri file sono uguali. `icone.png` e `icone.json` non sono rigenerati, apposta (§4.12). Il cronista e `registro.py` non stanno nel sito: valgono dalla prossima partita lanciata con `gioca.sh`.
- **Nel gioco** non c'è niente da fare: `gioca.sh` usa già il binario e la build vera di oggi, e lo slot «Salvataggio Originale» è protetto da questa build.

**La F6 è chiusa** (15/10/2026). In breve, che cosa ha fatto:
- **dialoghi** (F6.1-F6.5): il silenzio di Matt e le rune restituite; 33 reazioni del mondo, una volta sola; sei piccole missioni dai fili lasciati da Origin e l'obolo; i difetti dell'originale corretti (le consegne in borsa, la resurrezione gratis, Charlotte, Mortude) e, nella F6.8, la colletta di Fentrissa. In `mod/converse` i listati sono 71, tutti collaudati;
- **le botteghe** (F6.6): 83 botteghe e 450 voci generate eseguendo i listati, nel Manuale, sulla Mappa e nei Personaggi, con nove traguardi;
- **il motore** (F6.7, F6.8): le agende col giorno e l'arrivo al lavoro come nell'originale, la qualità degli oggetti nei dialoghi, gli strumenti, la finestra di testo, l'aiuto dei tasti, il vento sotto terra, `NEW` di 0; la carta di Britannia e il canto del bardo, come comodità rispettose della purista; lo slot «Salvataggio Originale» protetto;
- **gli strumenti**: l'interprete dei listati, il banco dei salvataggi di prova, il banco del cronista (gruppi da F6.1 a F6.8).

**Che cosa resta per la F7** (nessuna cosa blocca).
- **`tools/u6interp.py`**: `NEW` di 0 crea ancora una moneta, come Nuvie v2.9.0, mentre la nostra ScummVM dalla F6.8 non la crea; da allineare, e dopo ritoccare `tools/README.md` («L'interprete dei listati») e `traduzione/bug_originali.md` (la riga di `NEW` di 0). *Fatto nella F6.9 (15/10).*
- **Nel motore, piccole**: il pulsante Salva acceso su un vecchio salvataggio di ScummVM nello slot 1 (`UltimaMetaEngine::querySaveMetaInfos`, fuori da `nuvie/`; *fatto nella F6.9*); da sapere, le tabelle della traduzione che restano in memoria se dal launcher si avvia un altro gioco di Nuvie (dalla F5).
- **Nel sito e nei dati, piccole**: il livello di spoiler delle voci di «che cosa non c'è» (proposta al §5.0, F6.6; *fatto il 1/12/2026 come proposto: addestratori, traghetti e karma a livello 0, Aiuto e Armageddon a 2 con lo `scopre` di `fuochi_fatui/campione`*); da sapere, `icone.png` e `icone.json` del sito non sono rigenerati: rifatti oggi, 51 tessere sotto le righe fisse cambierebbero posto, perché dal 6/10 i traguardi ne usano tre in più (`f6/prove/f68/sito/esito_icone.txt`); se un giorno si rigenerano, vanno pubblicati insieme e riprovate le pagine.
- **Facoltativi rimasti dalla F6.7**: un gruppo del banco che controlli la costante del sito (*caduto: con un solo motore la costante non c'è più*); il campo `canto` dell'evento `riposo` (*scritto il 1/12/2026, `TELEMETRIA.md` §10.5; compilato, non ancora visto in partita*).
- **Rimasti dalle fasi prima**, piccoli: l'ottavo difetto della verifica degli strumenti della F6.0, mai arrivato alla correzione; le note di `tools/u6interp.py` della F6.5 (`HASOBJ` in una borsa provato, `DELETE` degli oggetti indossati, gli oggetti di `NEW` e `GIVE` in testa all'inventario, prove sul ramo nuovo dei guaritori).
- *Fatti nella F6.9 (15/10):* il backup notturno (`tools/backup.py`), `NEW` di 0 nell'interprete dei listati, il pulsante Salva dello slot protetto, e la discesa nei sotterranei, che il cronista riconosce anche con molti passi fra due letture.
### 5.1 Le partite già avviate

Oggi non c'è nessuna partita avanzata da proteggere: il `SAVEGAME` è quello del pacchetto, l'unico salvataggio ScummVM è all'inizio, la cronaca del sito pubblicato ha zero partite (§3.10). Per una partita cominciata prima di un passo della F6 (`f6/critica_fattibilita.md:497-519`):

- **i salvataggi non si rompono**: i dialoghi stanno nei file del gioco, i bit nella partita; chiavi e bit nuovi partono spenti, e nessun bit già acceso cambia significato (i bit 5 e 6 di Ariana restano com'erano);
- **le reazioni scattano anche per imprese fatte prima**, alla prima visita: è voluto;
- **il «sì» detto ad Anya prima della F6 non conta**: basta richiederle «desiderio»;
- **`otto_rune`, `g_rune_4` e `g_rune_8`** possono scattare al primo giro del cronista nuovo, con la riga del diario datata quel momento;
- **l'album**: le barre «Che cosa sai di…» dei personaggi toccati si allungano, e la percentuale nota scende; nessun traguardo dipende dall'album;
- **nel motore**: le agende cambiano all'ora successiva (D40), i tasti degli strumenti cambiano (D46), e senza la D51 la modalità purista si perderebbe. *Con la F6.7 le agende col giorno valgono già al caricamento, e la D51 c'è: le comodità nuove nascono spente per chi gioca nella purista;*
- **nei dialoghi**: la resurrezione costa (D32) e Charlotte compra la lana da tutti (D33).
- *Dopo la F6.5, in più*: un oggetto consegnato da una borsa prima della F6.5 (l'uovo, la lente, la chiave, il mantello, lo scudo) è rimasto al giocatore, e il premio già dato non si ripete, perché il bit è acceso. Per la lente c'è un effetto: alla visita con la spada di vetro Ephemerides ridà la lente col `GIVE` dal proprio zaino, dove non c'è. Il `GIVE` la crea, e il giocatore ne ha due. Il nome di Mortude compare dal primo colloquio in cui gli si chiede il nome.

---

## 6. Che cosa prepara la F7 (il multigiocatore)

- **Lo stato nuovo sta nei flag di dialogo.** Passi delle missioni, bit «già detto» e karma una tantum stanno nei flag, che il salvataggio conserva, come già nella F5 (`mappa/studio/PROGETTO_F5.md:1141-1143`). Nella F6 i flag sono della partita, come in Ultima VI. Per un mondo condiviso la F7 dovrà decidere se un flag è del giocatore o del mondo: se Matt ha sentito la musica per uno, l'ha sentita per tutti? La F6 non lo pregiudica, e lo prepara: la tabella del §2.3 dice per ogni bit nuovo se è stato del mondo o del giocatore, e lo stesso campo va in `reazioni.json` e nelle missioni nuove del catalogo (fatto nella F6.1 per i passi di Matt e delle rune, nella F6.2 e nella F6.3 per tutte le 33 reazioni, tutte del giocatore, nella F6.4 per i 17 passi delle sei missioni, quattro del mondo: Artegal ha mandato il messaggio, Lazeena sa, il Fabbricante lavora, de Hugh ha rinunciato). Costa poco adesso e risparmia una rilettura di tutti i listati nella F7. Nello stesso byte si mescolano già bit del mondo e bit del giocatore (Matt che ha sentito, accanto al karma dato una volta).
- **Dati del mondo riusabili.** `botteghe.json`, `reazioni.json` e le missioni nuove del catalogo descrivono il mondo, e una Britannia a più giocatori li riusa così come sono (`f6/reazioni.md:809-810`).
- **L'interprete dei listati** (D37) sa dire che cosa fa un dialogo senza il gioco acceso. Per la F7 è un pezzo da valutare, non una promessa.
- **I bit per personaggio si esauriscono.** Dopo la F6 restano liberi il solo bit 7 di Anya, il solo 3 di Ariana, il 4 e il 6 di Lord British, il 4, 5 e 6 di Geoffrey, il 5, 6 e 7 di Penumbra, e da 1 a 4 di Selganor secondo l'aeronauta e la D11 (`f6/critica_fattibilita.md:528-539`). Se la F7 vorrà stato per giocatore nei flag di dialogo, su Anya e Ariana non c'è più spazio: andrà tenuto altrove.
- **Niente ostacoli.** Carta e canto sono comodità per giocatore.

---

## 7. Le decisioni che servono

> **Decisioni prese l'8 ottobre 2026:** l'utente ha scelto **tutte le opzioni consigliate**, la (a) di ogni domanda da D2 a D51 («Vanno bene tutte, grazie: procedi»). D49 era già stata applicata. Si comincia da F6.0 e F6.0b (D2 a).
>
> **D52 e D53, nate dalle prove della F6.0b, decise l'8 ottobre 2026:** l'utente ha scelto le consigliate, la (a) di entrambe («Sì, vanno bene le consigliate anche per D52 e D53»): nella F6.5 si corregge ScummVM perché `DELETE`, `GIVE` e `OBJINPARTY` confrontino la qualità come l'originale, e la resurrezione toglie le 400 monete al portatore prima di `RESURRECT`, anche se paga per primo l'oro del morto.
>
> **Tre domande nate dalla F6.2, decise il 9 ottobre 2026** («Sì, vanno bene le consigliate per tutte e tre»): (1) le otto varianti dopo la reazione restano (Aganar al passato dopo R31; Nomaan, Lenora, Boskin e Marney che sanno la runa ritrovata); (2) la D17 non si estende: per Aganar al ritorno, Lenora e Conor al primo incontro e Gwenno nella compagnia la reazione resta dopo il saluto; (3) i rami originali di Boskin («andare», «bugia») e di Lenora («liberare») che parlano della runa come ancora nascosta dopo R14 e R13 si correggono come le altre varianti, nella F6.4.
>
> **Quattro domande nate dalla F6.3, decise il 9 ottobre 2026** («Le consigliate vanno bene»): (1) R21 di Yorl stringe i pugni, non il gancio; (2) le 15 varianti di Skara Brae dopo R18-R23 restano; (3) Stivius con il suo «Sì. Ok. Sì.» e Marney che a «michael» parla come nell'originale finché il fantasma non trova pace restano così; (4) la seconda parte del congedo della zingara in ScummVM è allineata al testo della narrazione («Con un sorriso arcano, ti porge la fiasca di liquidi scintillanti. "Bevete queste acque…»), in `traduzione/scummvm.po` e `scummvm_extra.po` (9/10; le tabelle entrano con la prossima build vera).
>
> **Scelte di testo della F6.4, approvate dall'utente** («Seguo il tuo consiglio di tenerle tutte»): (1) Artegal dice il proprio nome («Ditele che Artegal è vivo»), Sasha risponde anche ad «arta» (Artagel della canzone), la riga di Lazeena dopo la strofa è in rima; (2) le nove varianti dopo «Troppo tardi?» (6 del Fabbricante, 2 dell'Armaiolo, 1 del Guaritore) e i testi nostri (le battute di Heftimus, la riga «dopo» del Fabbricante) restano; (3) Penumbra e Sylaina chiedono «Quanto oro le date?»; (4) per Sylaina il tesoro conta con la tavola d'argento 389 o il bit 4 di Homer, non con il mantello 81 (nel mondo ce ne sono altri due); (5) il luogo di «La Colomba di Cove» resta «Britain e Cove».
>
> **Due domande nate dalla F6.5, decise il 9 ottobre 2026** («Accetto i tuoi due consigli»): (1) Mortude (PNG 101, bit 0) entra nel traguardo «Di casa a Paws», ora che il suo nome si accende (D34 a): lo scrive `f6/prove/f65/registri/dati_f65.py` (funzione `paws_con_mortude`), cosi' i generatori lo rifanno in qualunque ordine; (2) de Hugh racconta di Sin'Vraal anche a chi gli ha solo chiesto il nome (condizione del solo bit 0): resta cosi'.
>
> **Una domanda nata dalla F6.6, decisa il 14 ottobre 2026** («Va bene: correggere la colletta di Fentrissa»): la colletta di Fentrissa, che quando l'oro della compagnia non basta fa perdere le monete all'ultimo compagno (`src/converse/B022_Fentrissa.u6s:182-222`; `traduzione/bug_originali.md`, «Le botteghe (F6.6)»), si corregge nella mod (la condizione di :219 diventa `8 VAR 23 VAR LE`), con build e prova, subito dopo la F6.7. *Fatta nella F6.8* (`mod/converse/B022_Fentrissa.u6s:231`, §4.12).
>
> D52 e D53 (gruppo F) sono nate dalle prove della F6.0b, la sera dell'8 ottobre, e servono alla F6.5. Fino alla decisione erano aperte; non bloccavano la F6.1.
>
> **Già deciso il 7 ottobre 2026.**
>
> - L'uovo di Shubin dà karma una volta sola, la soluzione «più bilanciata» chiesta dall'utente; è fatto e collaudato (`traduzione/bug_originali.md:199`).
>
> La stessa regola, «una volta sola», è applicata qui a tutto il karma nuovo.

Per ogni domanda la prima opzione è quella che consiglio. Le consigliate stanno insieme: se vanno bene tutte, basta dirlo. Fra parentesi la sigla della domanda nella ricerca d'origine. Le decisioni da D2 a D48 tengono il numero della seconda stesura, anche dove la revisione ne ha cambiato il testo (lo dice «rivista»); le tre nate dalla revisione sono D49, D50 e D51, messe nel gruppo a cui appartengono. D52 e D53 sono nate dalle prove della F6.0b e stanno nel gruppo F.

### A. Prima di cominciare

**D2. L'ordine dei lavori** (rivista).

- (a) Prima il materiale al sicuro (D49), il lotto zero (F6.0) e il banco di prova (F6.0b). Poi i dialoghi in fila: Matt e le rune, le reazioni delle imprese, Skara Brae e i compagni, i fili e il gesto, i difetti dell'originale. Accanto, le botteghe e il motore. In tutto da 36 a 61 sessioni. **Consigliata**: le missioni sono già provate, le reazioni si appoggiano ai loro listati, e i collaudi partono dagli stessi salvataggi.
- (b) Prima il motore (carta, canto, «Salvataggio Originale»), poi i dialoghi.
- (c) Tutti i dialoghi in una build sola: un collaudo solo, ma lungo, con una cinquantina di listati aperti insieme.
- (d) Come (a), ma solo il nucleo nella F6: F6.0, F6.0b, i dialoghi F6.1-F6.5 e la F6.8, da 19 a 35 sessioni; botteghe e motore (F6.6, F6.7) in una fase dopo. Si perde per ora il listino nel sito, la carta, il canto e le agende di ScummVM.

**D3. Dove vanno i traguardi nuovi** (`missioni.md`, D8; rivista). Sono diciassette-diciannove: quattro di Matt e delle rune, quattro delle reazioni, «Fili ricuciti», «Un cuore grande», sette-nove delle botteghe.

- (a) Quelli fatti di bit di dialogo (missioni, reazioni, fili, gesto) in `catalogo.json`, accanto a quelli di Ariana: il controllore non cambia. Quelli delle botteghe, che contano gli acquisti, in `traguardi_nuovi.json`, aggiornando tutti i conteggi fissi di `mappa/strumenti/controlla_traguardi.py` (gruppi a `:41`, `:44`; categorie e segreti a `:47-49`; le 246 righe a `:337-338` e `:587-588`), il 246 di `mappa/LEGGIMI.md` e l'allegato `traguardi_verificati.md`. **Consigliata.**
- (b) Tutti in `traguardi_nuovi.json`, con tessera e gruppo: controllore e allegato da aggiornare per tutti.
- (c) Nessun traguardo nuovo: solo missioni e diario.

**D49. Il materiale delle ricerche, che oggi sta solo nella `/tmp`** (nuova, dalla revisione; `f6/critica_fattibilita.md:103-144`).

> **Fatto l'8 ottobre, con l'opzione (a)**, perché il rischio era immediato e la copia non cambia nulla: in `mappa/studio/_lavoro/f6/prove/` ci sono 107 file (1,6 MB): script, listati, bozze, JSON e note delle ricerche e delle critiche. Restano fuori le copie del gioco, i salvataggi, le cache dell'interprete e le schermate. I percorsi `scratch/f6/...` di questo documento corrispondono a `_lavoro/f6/prove/...`. Se l'utente preferisce (b) o (c), basta spostare o cancellare la cartella.

- (a) Copiarlo oggi, prima di ogni altro lavoro, in `mappa/studio/_lavoro/f6/prove/`: script, listati modificati, bozze e JSON delle cinque ricerche e delle critiche; non le copie del gioco, le cache e le schermate grandi. La cartella è privata come i `.po`, perché i listati contengono testo di Origin. **Consigliata**: costa mezz'ora, e un riavvio farebbe perdere l'interprete, il lotto R1 già provato e gli strumenti dei salvataggi di prova, almeno una sessione per rifarli.
- (b) Copiarlo in una cartella fuori dal progetto, da buttare a fine F6.
- (c) Lasciarlo dov'è e rifare ciò che serve quando serve.

**D50. Il banco di prova** (nuova, dalla revisione; `f6/critica_fattibilita.md:146-191`). Oggi non esiste un salvataggio con le imprese della F6: il `SAVEGAME` è quello del pacchetto, il sito non ha archiviato partite, e i bit si mettono col menu di Iolo, che segna la partita «con aiuti».

- (a) Un passo apposta, F6.0b: un generatore di salvataggi di prova dal salvataggio del pacchetto (rune, lingua gargoyle, karma, bit di Quenton, personaggi vicini, se possibile Beh Lem e Sherry nella compagnia); la parte piccola della riparazione dello slot «Salvataggio Originale» di ScummVM, perché quei salvataggi si carichino. **Consigliata** (M): ogni collaudo della F6 riparte dagli stessi stati.
- (b) Solo il generatore, senza riparare lo slot: in ScummVM il menu di Iolo, accettando il segno «con aiuti» sulle partite di prova.
- (c) Come nella seconda stesura: ogni collaudo prepara i suoi stati a mano.

> **Fatto l'8 ottobre, con (a)**:
> - il generatore, con Beh Lem e Sherry nella compagnia (§4.4);
> - la parte S dello slot (§3.10).

### B. Il silenzio di Matt e le rune restituite

**D4. La catena di Matt** (`missioni.md`, D1).

- (a) Cinque voci, tutte a Britain: Anya, Tiberius, Kenneth, Ariana, la scena; poi i grazie di Matt e di Anya. Ognuno aggiunge qualcosa: la magia non basta, il segreto del bardo, il coraggio. **Consigliata**: è già provata.
- (b) Senza Kenneth: Tiberius spiega anche le mani sul legno. Un listato e un passo in meno, ma il maestro di Ariana resta fuori.
- (c) Come (a), più Nystul, il mago di corte, come seconda porta del secondo passo. Tocca la stessa riga della reazione R07 (`src/converse/A006_Nystul.u6s:64-66`): le due cose vanno scritte insieme.

**D5. Il karma di Matt** (`missioni.md`, D2).

- (a) +5 alla scena e +5 al ringraziamento di Anya, una volta ciascuno: 10 in tutto, come Quenton e come la promessa ad Ariana. **Consigliata.**
- (b) Solo +5 alla scena.
- (c) +10 alla scena e nulla da Anya.

**D6. La musica nella scena** (`missioni.md`, D3).

- (a) Raccontata. Il giocatore può suonare 'Pietre' da sé sullo stesso clavicembalo. **Consigliata.**
- (b) Il clavicembalo suona davvero le 13 note di 'Pietre' mentre si legge. Impegno S.

**D7. Matt «conosciuto» dopo la scena** (`missioni.md`, D4; scelta minore).

- (a) La scena accende anche il bit 0 di Matt: il diario scrive «Conosci Matt», e il traguardo «Volti di Britain» non chiede più di avere Dupre in compagnia per parlargli. **Consigliata.**
- (b) Il bit 0 lo accende solo Dupre, come nell'originale.

**D8. Il karma delle rune riportate** (`missioni.md`, D5).

- (a) +5 alla prima restituzione riuscita di ciascuna runa, poi mai più, come l'uovo di Shubin. **Consigliata.**
- (b) Nessun karma: il gesto vale il traguardo.
- (c) +10 per l'Onore e +5 per la Compassione.

**D9. Le rune nel portale** (`missioni.md`, D6).

- (a) Una missione secondaria nuova, «Le rune restituite», con due passi; compare alla prima restituzione e suggerisce l'altra. Più i due traguardi, con «In buone mani» segreto, perché direbbe chi custodisce la Runa della Compassione (§3.2). **Consigliata.**
- (b) Solo i due traguardi.
- (c) Un passo «restituita» nelle missioni delle due rune. Sconsigliata: le riaprirebbe per tutti finché la runa serve.

**D10. I traguardi delle otto rune** (`missioni.md`, D7).

- (a) «Metà del cammino» e «Le otto rune» diventano «possedute almeno una volta», e contano anche le partite di prima, grazie alla memoria degli oggetti chiave. **Consigliata.**
- (b) Come (a), più un traguardo segreto «Tutte insieme» per chi le porta tutte e otto nello stesso momento.
- (c) Solo «Le otto rune»; «Metà del cammino» resta «portane quattro con te».

**D11. Selganor e la Runa del Sacrificio** (`missioni.md`, D10, nuova). Selganor dice di «prestare» la runa, come Ariana (`src/converse/A064_Selganor.u6s:49-55`).

- (a) No: restano le due rune approvate. **Consigliata**: la proposta 22 nasce dalle parole di Whitsaber e dal prestito di Ariana, e una terza restituzione aggiunge poco.
- (b) Sì, con lo stesso schema: il bit 2 di Selganor, un passo in più in «Le rune restituite», un traguardo. S.

> **D4-D11 fatte nella F6.1** (8/10/2026), tutte con la (a): la catena di cinque voci (D4), +5 alla scena e +5 da Anya (D5), la musica raccontata (D6), Matt «conosciuto» dopo la scena (D7), +5 alla prima restituzione di ciascuna runa (D8), la missione `rune_restituite` con «In buone mani» segreto (D9), «possedute almeno una volta» (D10), Selganor non toccato (D11). Il dettaglio, con ciò che il collaudo ha cambiato, è al §3.1, al §3.2 e al §4.5.

### C. Il mondo si accorge di te

**D12. Quante reazioni** (`reazioni.md`, D-R1 e D-R8).

- (a) Le 30 dell'elenco più le 3 facoltative (Stivius, che chiude il «lo giurò» della F3; Boskin, nella prigione di Yew; Gertan, la voce dei feriti di Cove), in tre lotti: le imprese, Skara Brae, i compagni e il karma basso. **Consigliata.**
- (b) Le 30, senza facoltative.
- (c) Solo le imprese e Skara Brae, senza facoltative: 22 battute, circa 4,7 KB. Compagni e karma basso rinviati.

**D13. Una volta sola o sempre** (`reazioni.md`, D-R2).

- (a) Una volta sola, con un bit «già detto» per reazione, che il sito legge. Nystul fa eccezione e lo dice sempre, perché la sua battuta sostituisce un sollecito ormai superato. **Consigliata.**
- (b) Sempre, finché vale la condizione: ripetitivo (Lord British loderebbe le rune a ogni visita) e invisibile al sito.
- (c) A caso, una volta su tre, come Boskin: niente bit, ma il sito non le vede.

**D14. Il karma basso** (`reazioni.md`, D-R3; rivista).

- (a) Sotto 40 per Lord British e i tre compagni, sotto 20 per Geoffrey e Chuckles. Il 40 è la soglia di Origin; il 20 è una nostra scelta, presa dalla barra del karma di ScummVM, e nell'originale non corrisponde a nulla di visibile. Il bit si rispegne quando il karma risale di dieci punti oltre la soglia, a 50 e a 30, così una nuova caduta vera si nota e un'oscillazione attorno alla soglia no; le battute non nominano una causa. **Consigliata.**
- (b) Come (a), ma il bit si rispegne alla soglia stessa, come nella seconda stesura: chi gioca attorno a 40 sente la stessa ramanzina a ogni oscillazione.
- (c) Le stesse, ma una volta per partita: il bit non si rispegne.
- (d) Niente karma nei dialoghi: basta Penumbra, che legge l'aura a pagamento.

**D15. Lord British** (`reazioni.md`, D-R4).

- (a) Tre reazioni: le otto rune, la lingua gargoyle, il karma sotto 40. Il dialogo passa da 7837 a circa 8420 byte, e lo si collauda in tutti i rami. **Consigliata.**
- (b) Solo le otto rune.
- (c) Nessuna: le notizie di corte le danno Geoffrey e Nystul.

**D16. Le otto rune e la custodia** (`reazioni.md`, D-R5).

- (a) Lord British conta come «ritrovate» anche le rune date in custodia ad Ariana, a Selganor e a Whitsaber. La battuta dice «ritrovate», non «me le mostrate». Chi ha posato una runa altrove dopo averla usata vede nel sito il passo «le otto rune» e non sente la battuta: lo si accetta, e l'indizio dirà «Lord British vorrà vederle». **Consigliata.**
- (b) Solo le otto rune nella compagnia insieme: chi ne affida una prima di avere le altre non sente mai la battuta.
- (c) Lord British parla già alla quarta runa: prima, ma meno solenne.

**D17. Dove va la reazione quando il saluto finisce con una domanda** (`reazioni.md`, D-R9, nuova): Lord British, Anya, Mariah.

- (a) Prima della riga di saluto, come fanno Dr Cat e Draxinusom: la domanda resta l'ultima cosa prima di «dite:», e con Anya non serve altro lavoro per i blocchi di Matt. Provata. **Consigliata.**
- (b) Dopo il saluto: il personaggio chiede «di che cosa desiderate parlare?» e poi continua a parlare.
- (c) Spezzare la riga del saluto in due e mettere la reazione in mezzo: più naturale, ma cambia due voci tradotte di Origin per personaggio.

*Nella F6.2* (§3.3): fatto così per Lord British, Anya e Mariah. Anche Aganar al ritorno, Lenora e Conor al primo incontro e Gwenno nella compagnia salutano con una domanda; la D17 non li nomina, e la reazione viene dopo il saluto. Se estenderla a loro era una domanda aperta: decisa il 9/10/2026, non si estende (nota in testa a questo §7). *Nella F6.3* vale lo stesso per Iolo, Marta e Stivius al primo incontro: salutano con una domanda, e la reazione viene dopo (§3.3).

**D18. Aganar e la morte di Beyvin** (`reazioni.md`, D-R10, nuova).

- (a) Sì: Aganar, vedendo la Runa dell'Onestà, capisce che Beyvin è morto. Chiude l'incoerenza dell'originale, in cui lo crede vivo mentre Penumbra lo sa sepolto. **Consigliata.**
- (b) Sì, ma senza la morte: «la runa di Beyvin è in buone mani», e l'incoerenza resta.
- (c) No: la Runa dell'Onestà resta senza reazione nella sua città.

*Nella F6.2* (§3.3): fatto, e allargato. Dopo R31 Aganar risponde al passato anche a «runa», «penumbra» e «beyvin»; con lo stesso schema, dopo R12, R13, R14 e R17, Nomaan, Lenora, Boskin e Marney rispondono a «runa» sapendo la runa ritrovata. Queste otto varianti non erano nell'elenco deciso: l'utente le ha approvate il 9/10/2026 (nota in testa a questo §7). *Nella F6.3* lo stesso schema ha dato 15 varianti per Skara Brae, dopo R18-R23: anche queste vanno approvate (§3.3, §5.0).

**D19. Le reazioni sul sito** (`reazioni.md`, D-R6).

- (a) `reazioni.json`, una riga di diario per ogni reazione sentita, l'album corretto con «Ti ha parlato di», quattro traguardi, il conteggio negli Annali. **Consigliata** (S-M).
- (b) Solo il diario e la correzione dell'album (S).
- (c) Niente. Anche così `genera_album.py` va corretto, o le barre «Che cosa sai di…» cambiano.

### D. Le piccole missioni nuove

**D20. Quali fili entrano nella F6** (`fili.md`, D-F1).

- (a) I sei: Lazeena e Artegal, il Fabbricante, Manrel, Sylaina, il demone del deserto, le due sorelle. **Consigliata**: sono tutti S, tutti con prove scritte da Origin, e insieme fanno un impegno M.
- (b) I sei più l'aeronauta di Minoc.
- (c) Solo i due di valore alto, Lazeena e il Fabbricante.

**D21. Il demone del deserto** (`fili.md`, D-F8, nuova), se entra con la D20 (a) o (b).

- (a) de Hugh rinuncia alla caccia e Koranada lo nota: due listati, S. **Consigliata**: chiude la lezione che Koranada assegna all'Avatar.
- (b) Solo de Hugh.
- (c) Lasciarlo com'è.

**D22. La prova dei fiori di Manrel** (`fili.md`, D-F2; rivista).

- (a) Con dei fiori nella compagnia, Manrel non chiede e non punisce: «Vedo che avete ancora dei fiori con voi. Lasciateli sulla sua tomba quando potete.» Senza fiori, grazie e +2 solo se nella compagnia c'è la Runa dell'Onestà; senza runa, un «lo spero» neutro. **Consigliata**: la runa prova che nella tomba si è stati, e nessuno è chiamato bugiardo per un mazzo qualunque, uno dei 29 uguali del mondo.
- (b) Come nella seconda stesura: con dei fiori nella compagnia, il «sì» è una bugia e costa −5 ogni volta. Sconsigliata: punisce chi ha posato i fiori e ne ha raccolto un altro mazzo, magari quello davanti alla cripta.
- (c) Basta non avere i fiori: vale la parola dell'Avatar.
- (d) Solo la domanda, senza karma né penalità.

**D23. Il karma dei fili** (`fili.md`, D-F3; rivista).

- (a) +5 una volta per Lazeena, il Fabbricante e Sylaina; +2 per Manrel, de Hugh e Karina; −2 a ogni bugia a Karina, dove la prova è affidabile; nessuna penalità a Manrel (D22). 21 punti in tutto. **Consigliata**: in scala con Ariana, Quenton e Boskin.
- (b) Nessun karma, solo testo.
- (c) +10 per Lazeena e per il Fabbricante, come Quenton.

**D24. Sylaina e l'oro** (`fili.md`, D-F4).

- (a) Karma solo per la verità detta; il dono d'oro è libero e senza karma, come l'obolo dopo la prima volta. **Consigliata.**
- (b) Solo la notizia, senza dono.
- (c) Il dono vale come gesto della virtù e dà karma oltre una soglia, per esempio 50 monete.

**D25. Le minori** (`fili.md`, D-F5): il secondo scudo, le «verità» su Captain John, i guanti di Nan, il «mu» di Kenneth, la paperella, i flippits, la torta di Dorin.

- (a) Lasciarle tutte: sono colore o scelte di Origin. **Consigliata.**
- (b) Solo le tre più fedeli e a basso rischio: secondo scudo, Captain John, Nan (S ciascuna).
- (c) Farle tutte.

**D26. Il fuoco fatuo** (`fili.md`, D-F6).

- (a) Lasciarlo com'è: non è un filo sciolto. **Consigliata.**
- (b) Un tetto alle pepite, per esempio 50 per membro.
- (c) Anche la pergamena di Armageddon una volta sola.

**D27. I fili sul sito** (`fili.md`, D-F7).

- (a) Ogni filo scelto diventa una piccola missione secondaria del catalogo, con gli indizi, più un traguardo «Fili ricuciti» per chi li chiude tutti. **Consigliata.**
- (b) Solo righe di diario, senza traguardo.
- (c) Niente.

### E. Le due proposte rimaste dalla F5

Il 24 settembre 2026 erano rimaste da confermare all'arrivo della F6, e per il gesto mancava anche una raccomandazione (`mappa/studio/PROGETTO_F5.md:1182`, `1317`). Ora le ricerche la danno.

**D28. Il gesto della virtù** (`motore.md`, DM6; rivista).

- (a) L'obolo: la prima volta che si danno almeno 10 monete a Heftimus, una battuta nuova e +2 di karma, senza nulla in cambio, come l'elemosina di Ultima IV. Il «sotto 20» resta nelle reazioni (D14). **Consigliata** (S).
- (b) Come (a), più la carità del fornaio: Cullen regala una volta una pagnotta a chi non ha di che pagare, se il karma è almeno 40, come i guaritori. Usa il bit 2 di Cullen (S in più).
- (c) Nessun gesto: la proposta 31 si chiude.
- (d) Come (a), più la notizia del pezzo di mappa in regalo, come proponeva la ricerca. Sconsigliata: la notizia costa 10 monete contrattando, quindi l'elemosina diventerebbe un acquisto con +2 di karma in omaggio.

**D29. Iolo canta le gesta al bivacco** (`motore.md`, DM4).

- (a) Il cronista compone la strofa e il motore la fa cantare al primo musicista della compagnia, Iolo, Gwenno o Leodon, dopo i pasti e prima del sonno. Comodità `canto_bardo`, spenta nella purista. La strofa va anche nella Cronaca. I modelli seguono il glossario («Runa dell'Onore», «Città dell'Onore») e non fissano il genere dell'Avatar. **Consigliata** (M).
- (b) Il motore compone da sé, con ciò che sa: battaglie, portali, karma; niente luoghi né missioni.
- (c) No: resta «suona una melodia».

**D30. Le regole del canto** (`motore.md`, DM5), se D29 è (a) o (b).

- (a) Una strofa per bivacco, da 2 a 4 versi, al più due imprese dall'ultimo bivacco, scelte per importanza e mai ripetute; senza imprese nuove, la riga di sempre. **Consigliata.**
- (b) Una strofa per giorno di gioco, con ritornelli fissi quando non c'è niente di nuovo.
- (c) Una strofa per ogni impresa.

### F. I difetti dell'originale

**D31. Le consegne che nell'originale lasciano l'oggetto in una borsa** (`missioni.md`, D9; rivista): Sandy, Ephemerides, Pridgarm, Homer, Morchella, e Shubin e Papà se `DELETE` non prende dalle borse (§3.7).

- (a) Registrarle subito (`bug_originali.md`) e correggerle nella F6, nella forma decisa dalla prova di `DELETE` del banco di prova: `DELETE`, controllo e `NEW` se `DELETE` toglie dalle borse anche gli oggetti che non si impilano; altrimenti `GIVE`, `HASOBJ` e una battuta «tiratelo fuori», come per le rune. **Consigliata**: è un difetto vero, piccolo, e tutte e due le forme si possono provare in una sessione (S-M).
- (b) Solo registrarle; la correzione in un'altra fase.
- (c) Niente: è il comportamento dell'originale.

> **Esito delle prove della F6.0b (8 ottobre)** (§3.7, punto 1; §4.2):
> - nell'originale i cinque casi sono difettosi, tutti e cinque;
> - `DELETE` toglie anche dalle borse gli oggetti che non si impilano. Quindi la forma è `DELETE`, controllo e `NEW`, per Sandy, Ephemerides, Homer e Morchella;
> - Shubin e Papà non entrano;
> - Pridgarm, che consegna una chiave con qualità 11, ha questa forma solo con la correzione del motore della D52.
>
> **Fatta nella F6.5** (9/10/2026): le cinque consegne, Pridgarm compreso, con `DELETE`, controllo e `NEW`, collaudate (§3.7, §4.9). Papà col pesce in una borsa è provato.

**D32. La resurrezione gratis a chi ha l'oro** (`botteghe.md`, D-B8; rivista).

- (a) Correggerla nella mod: chi porta il corpo e ha le 400 monete (350 da Stephanie) le paga prima della resurrezione, nei sei guaritori. Una build, un collaudo. **Consigliata**: oggi pagano solo i poveri, al contrario di quello che il guaritore chiede.
- (b) Lasciarla, e scriverla nel libro delle Botteghe (con lo spoiler «Tutto») e in `bug_originali.md`.

> **Esito di P-B5 (8 ottobre)** (§3.7, punto 2; §4.2):
> - `RESURRECT` non tocca l'oro, nell'originale come in ScummVM, quindi la correzione serve;
> - togliere le 400 monete al portatore prima di `RESURRECT`, come dice la (a), nel caso normale fa pagare per primo il morto, con l'oro che ha nel corpo;
> - la colletta dell'originale fa già lo stesso.
>
> Se va bene così, o se si paga dopo la resurrezione, lo chiedeva la D53: decisa con la (a), va bene così.
>
> **Fatta nella F6.5** (9/10/2026): nei sei guaritori, collaudata (§3.7, §4.9).

**D33. Charlotte, che compra la lana solo dall'Avatar** (`botteghe.md`, D-B5).

- (a) Correggerla nella mod insieme agli altri dialoghi della F6: il ciclo torna indietro e guarda tutti i membri. **Consigliata**: è un difetto vero, piccolo.
- (b) Lasciarla e scriverla nel libro e in `bug_originali.md`.

> **Fatta nella F6.5** (9/10/2026), con la (a): `mod/converse/A095_Charlotte.u6s`, collaudata (§3.7, §4.9).

**D34. Il nome di Mortude, che non compare mai** (proposta di questo documento, da `fili.md` §10; rivista).

- (a) Accendere il bit 0 di Mortude alla chiave del nome, dove si presenta, nella stessa build degli altri difetti; **Finn no**, perché al nome risponde «Sono Lord British», e mostrare «Finn» guasterebbe la battuta: in `bug_originali.md:144` diventa «voluto». **Consigliata**: costa una riga.
- (b) Tutti e due, come nella seconda stesura.
- (c) Lasciarli: è innocuo.

> **Fatta nella F6.5** (9/10/2026), con la (a): il bit 0 di Mortude alla chiave del nome (`mod/converse/B002_Mortude.u6s:22`); Finn resta com'è.

**D52. La qualità degli oggetti nei dialoghi di ScummVM** (nuova, dalle prove della F6.0b).

Nell'originale `DELETE` e `OBJINPARTY` confrontano la qualità dell'oggetto. In ScummVM no: `DELETE` toglie il primo oggetto di quel numero, `OBJINPARTY` trova qualunque copia, e lo stesso fa `GIVE` con chi dà. *Provato nella F6.1 anche per `GIVE`, col listato vero di Pridgarm*: l'originale riprende la 64/11, ScummVM la prima chiave 64 (sg1, sg2; §2.2, regola 2). Solo `HASOBJ` guarda la qualità quando non è 0 (`N:core/converse_interpret.cpp:690-720`, `991-996`, `1073-1087`; `N:actors/actor.cpp:846`). Fra le consegne della D31 conta solo per Pridgarm: con un'altra chiave 64 nella compagnia, in ScummVM si perderebbe la chiave sbagliata e la consegna fallirebbe. Una correzione dentro il listato non c'è, perché `DELETE` prende comunque la prima chiave 64. La stessa differenza tocca altri dialoghi che passano una qualità:
- Lord British: 64/1 e 151/75;
- Dr Cat: il libro 151/70;
- il Wisp: 151/77;
- Quenton, listato nostro della F3: il Seance 58/72. In ScummVM, dal codice, basta un incantesimo qualunque;
- Manrel, Papà e la lettera di permesso che Pridgarm ritira (la pergamena 152/121, `src/converse/A061_Pridgarm.u6s:108`, `115`; le prove la chiamavano «il libro»).

- (a) Correggere ScummVM nella F6.5. `DELETE`, `GIVE` e `OBJINPARTY` confrontano la qualità quando non è 0, come fanno già `HASOBJ` e l'originale; gli oggetti che si impilano restano fuori, perché in Nuvie il loro byte di qualità è la parte alta della quantità (`N:core/obj_manager.cpp:1535-1538`). Pridgarm poi prende la forma della D31. Il collaudo in ScummVM comprende gli altri dialoghi elencati. **Consigliata** (S): l'originale è il riferimento per le regole (§2.2, regola 12), e oggi in ScummVM una chiave di porta qualunque vale per quella della cella.
- (b) Pridgarm resta com'è, fuori dalla D31: in ScummVM prende la prima chiave 64.
- (c) Correggere Pridgarm con la forma `DELETE` senza toccare il motore: con un'altra chiave 64 la consegna fallisce e si perde una chiave che non c'entra. Sconsigliata.

> **Decisa l'8 ottobre, sera, con la (a)** (nota in testa al §7). Si fa nella F6.5.
>
> **Fatta nella F6.5** (9/10/2026): `ConverseInterpret::match_quality` (`N:core/converse_interpret.cpp:1639-1656`), usata da `DELETE`, `GIVE` e `OBJINPARTY`; provata coi due binari su tutti i dialoghi elencati e sui quattro maestri d'ascia, che vendono gli atti delle navi con la qualità presa da una tabella (§2.2, regola 2; §4.9).

**D53. Chi paga la resurrezione** (nuova, dalle prove della F6.0b). La D32 (a) fa togliere le 400 monete al portatore del corpo prima di `RESURRECT`. `DELETE` prende le pile d'oro nell'ordine dell'inventario, e il corpo raccolto sta in testa. Così nel caso normale paga per primo il morto, con l'oro che ha nel corpo, e dopo la resurrezione il risorto ha meno monete e il portatore di più. La compagnia paga comunque 400 monete in tutto (350 da Stephanie).
- (a) Va bene così: si tolgono le 400 monete al portatore prima di `RESURRECT`, come già decide la D32 (a). La colletta dell'originale resta com'è, e anche lei fa pagare il morto se nel corpo c'è oro. Il comportamento è provato (sd1, sd5). **Consigliata**: è il più semplice, è uguale nei due rami, e il conto della compagnia è sempre giusto.
- (b) Pagare dopo `RESURRECT`, quando il contenuto del corpo è tornato al risorto: si riconta l'oro del portatore e, se non basta, si fa la colletta. Due avvertenze. Il controllo «ha 400 monete?» oggi viene prima e conta anche l'oro del corpo: chi arriva a 400 solo con quello lo supera, ma dopo non le ha più. E dopo `RESURRECT` il risorto torna nell'elenco, quindi la colletta deve saltarlo. Più righe e più casi da collaudare, nei sei listati.

> **Decisa l'8 ottobre, sera, con la (a)** (nota in testa al §7): le 400 monete si tolgono al portatore prima di `RESURRECT`, nella F6.5, insieme alla D32.
>
> **Fatta nella F6.5** (9/10/2026), insieme alla D32: paga per primo l'oro del corpo quando il corpo viene prima nell'inventario, e la compagnia paga sempre il prezzo esatto (§3.7, §4.9).

### G. Le botteghe

**D35. Dove si mostrano** (`botteghe.md`, D-B1).

- (a) Un libro «Botteghe» nel Manuale, uno strato della Mappa, una sezione nella scheda dei Personaggi. **Consigliata**: niente decima voce nella navigazione, e ogni pezzo sta dove lo si cerca.
- (b) Una pagina nuova «Botteghe» nella navigazione, come decima voce.
- (c) Solo lo strato della Mappa, con il listino nel riquadro.

**D36. Come si tiene il listino** (`botteghe.md`, D-B2).

- (a) Un generatore che esegue i listati, più le correzioni a mano con la fonte, rigenerabile, con il controllo che segnala i listati cambiati. **Consigliata.**
- (b) Estrazione una volta sola e JSON ritoccato a mano, come il catalogo.
- (c) Solo automatico, con le voci incerte segnate «da verificare».

**D37. Dove vive l'interprete dei listati** (`botteghe.md`, D-B9, nuova).

- (a) In `tools/u6interp.py`, già nel lotto zero (F6.0), usato dai collaudi dei dialoghi della mod dalla F6.1 e poi dal generatore delle botteghe. **Consigliata**: è l'uso più utile fuori dalle botteghe, ed è la stessa logica di `u6conv.py`, che sta lì; portato in `tools/` solo nella F6.6, come nella seconda stesura, non servirebbe ai dialoghi.
- (b) In `mappa/strumenti/`, solo per il sito.
- (c) Nessun interprete nel progetto: il listino si fa una volta e poi si tiene a mano.

> **Fatto l'8 ottobre, con (a)**: `tools/u6interp.py`, con l'auto-verifica `tools/test_u6interp.py` e la voce in `tools/README.md` (§5.0).

**D38. Lo spoiler delle botteghe** (`botteghe.md`, D-B3).

- (a) Per bottega e per voce, sul livello unico del sito; con «Nessuno» solo le botteghe dei personaggi già incontrati; le voci legate a una missione si scoprono con il passo. **Consigliata.**
- (b) Tutto visibile, salvo giri e difetti, che compaiono con «Tutto».
- (c) Tutto visibile sempre.

**D39. I giri di denaro** (`botteghe.md`, D-B4): lana, filo, stoffa, grano, farina, vasetti.

- (a) Il gioco resta com'è; il sito li mostra solo con «Tutto». **Consigliata**: sono l'economia di Ultima VI così com'è.
- (b) Chiuderli nella mod alzando i prezzi di vendita: sette listati, una build, un collaudo.
- (c) Non mostrarli nemmeno con «Tutto».

**D40. Le agende col giorno della settimana** (`botteghe.md`, D-B6; rivista): gli zingari, Mandrake, Thindle. L'originale segue il giorno, ScummVM no.

- (a) Correggere ScummVM perché faccia come l'originale, come per i portali lunari, con una regola **scritta nuova** in `Actor::getSchedulePos`: a ogni cambio d'ora valgono solo le voci di quell'ora con giorno 0 o con il giorno di oggi, e senza una voce il personaggio resta dov'è; la stessa regola al caricamento. Il collaudo: i giorni da 1 a 7 alle ore 0, 12, 19 e 20 per i sette personaggi, il cambio di giorno, un caricamento. Il sito ha già la regola dell'originale dalla F6.0. **Consigliata** (M): la differenza si vede, con gli zingari che non viaggiano e il bancone di Dr Cat chiuso ogni notte. La versione commentata di Nuvie non basta: ce lo lascerebbe chiuso ogni notte (§3.8).
- (b) Riattivare la versione commentata di Nuvie (S-M). Sconsigliata: non è l'originale, e Taynith e Thindle resterebbero come oggi.
- (c) Lasciare ScummVM com'è; il sito mostra le tappe come le fa ScummVM.
- (d) Niente: il sito mostra le tappe senza giorni.

**D41. I traguardi delle botteghe** (`botteghe.md`, D-B7).

- (a) I sette-nove proposti. «Lo sconto dei soci» ripete il passo `gilda_ladri/membro` del catalogo: va bene, come altri traguardi che ripetono un passo. **Consigliata.**
- (b) Solo quelli che non contano gli acquisti: conoscere i bottegai di Britain, il socio della gilda, possedere quattro navi.
- (c) Nessuno: il libro mastro basta.

> **Fatte nella F6.6** (9/10/2026; correzioni e chiusura il 14/10), D35, D36, D38, D39 e D41 con la (a) (§3.8, §4.10, §5.0). Per la D41 i traguardi sono nove; «Lo sconto dei soci» è il solo bit 7 di Budo e ripete «Collega di gilda», come la (a) accetta. La D40 è della F6.7.

### H. La carta di Britannia e il motore

**D42. La carta di Britannia in ScummVM: da dove si apre** (`motore.md`, DM1).

- (a) Un tasto nuovo, W, e la sfera di cristallo che fa scegliere il punto sulla carta invece di chiedere i gradi. Comodità `mappa_mondo`, spenta nella purista e spenta anche per chi era già in purista (D51), in C++. **Consigliata** (M).
- (b) Solo la sfera di cristallo (S-M).
- (c) Solo un oggetto «Carta di Britannia» dato da un personaggio (S-M, più il dialogo).

**D43. L'immagine della carta** (`motore.md`, DM2).

- (a) `WORLDMAP.BMP` di Origin, un pixel per grado del sestante, con la posizione della compagnia. **Consigliata**: è già provata nel gioco col prototipo.
- (b) Come (a), più un ingrandimento della zona fatto dalle tessere (S-M in più).
- (c) La mappa di stoffa del pacchetto in una finestra di ScummVM; non c'è in ogni installazione.

**D46. Gli strumenti: i tasti** (`motore.md`, DM7).

- (a) Come l'originale: ogni tasto che non è una cifra smette di suonare e non fa altro. **Consigliata** (S).
- (b) Come oggi (lettere e frecce non contano, Invio passa al gioco).
- (c) Una comodità.

**D47. La finestra di testo e l'aiuto dei tasti** (`motore.md`, DM8).

- (a) Correggere tutti e due: nella finestra di testo frecce, pagine, Inizio, Fine e Invio la fanno scorrere; nell'aiuto «Giu'», «Inizio», «Fine» e tutti i tasti di ogni comando. **Consigliata** (S più S).
- (b) Solo l'aiuto dei tasti: la finestra di testo non è lo stile di serie (S).
- (c) Lasciarli come sono, scritti in `bug_originali.md`.

**D48. Il «Salvataggio Originale»** (`motore.md`, DM9; rivista).

- (a) Ripararlo nella F6 in due tempi: percorso, errore vero quando non carica e lingua gargoyle a 0x1c4f subito, nel banco di prova (F6.0b), perché i salvataggi di prova si carichino; slot 1 protetto alla fine (F6.8). **Consigliata** (S nella F6.0b, M nella F6.8): toglie un limite di oggi, serve ai collaudi e prepara la F7.
- (b) Solo percorso ed errore nella F6; la verifica completa nella F7.
- (c) Tutto nella F7.

> **Parte S fatta l'8 ottobre** (F6.0b): percorso, errore vero, lingua gargoyle, patch rigenerata (§3.10). Resta per la F6.8 lo slot protetto. **Fatto nella F6.8** (14 e 15 ottobre, §3.10 e §4.12).

**D51. Le comodità nuove e la modalità purista** (nuova, dalla revisione; `f6/critica_fattibilita.md:309-327`). Oggi la purista non si salva: si deduce dalle comodità, e una chiave che manca nel file `preferenze` vale «accesa» (`N:misc/comforts.cpp:108-120`, `156-162`, `246-270`). Dopo la F6.7, chi giocava in purista si troverebbe accese la carta e il canto.

- (a) Alla lettura del file: se tutte le chiavi che il file conosce sono al valore purista, le chiavi nuove prendono anch'esse il valore purista. Una riga in `mappa/studio/COMODITA.md`. **Consigliata** (S, nella F6.7): non cambia il formato del file, e vale per ogni comodità futura.
- (b) Una chiave `purista=si` nel file `preferenze`, scritta quando si sceglie la purista.
- (c) Lasciarlo: chi gioca in purista spegne a mano le due comodità nuove.

### Corrispondenze

Per chi legge le ricerche o la stesura del 7 ottobre. «—» vuol dire che la decisione è nuova.

| Qui | Ricerca | 7 ottobre |
|---|---|---|
| D2 | — (progetto) | D2 |
| D3 | `missioni.md` D8 | D3 |
| D4-D10 | `missioni.md` D1-D7 | D4-D10 |
| D11 | `missioni.md` D10 | — |
| D12 | `reazioni.md` D-R1, D-R8 | D11 |
| D13-D16 | `reazioni.md` D-R2-D-R5 | D13-D16 |
| D17, D18 | `reazioni.md` D-R9, D-R10 | — |
| D19 | `reazioni.md` D-R6 | D17 |
| D20 | `fili.md` D-F1 | D18 |
| D21, D22 | `fili.md` D-F8, D-F2 | — (la vecchia D12, l'epilogo di Skara Brae, è ora il lotto R2 delle reazioni) |
| D23-D27 | `fili.md` D-F3-D-F7 | D19-D23 |
| D28, D29, D30 | `motore.md` DM6, DM4, DM5 | D24, D25, D26 |
| D31 | `missioni.md` D9 | — |
| D32 | `botteghe.md` D-B8 | — |
| D33 | `botteghe.md` D-B5 | D31 |
| D34 | `fili.md` §10 | — |
| D35, D36 | `botteghe.md` D-B1, D-B2 | D27, D28 |
| D37 | `botteghe.md` D-B9 | — |
| D38, D39 | `botteghe.md` D-B3, D-B4 | D29, D30 |
| D40, D41 | `botteghe.md` D-B6, D-B7 | D32, D33 |
| D42, D43 | `motore.md` DM1, DM2 | D34, D35 |
| D46, D47 | `motore.md` DM7, DM8 | D37 |
| D48 | `motore.md` DM9 | D38 |
| D49, D50 | `critica_fattibilita.md` G1, G2 | — (revisione) |
| D51 | `critica_fattibilita.md` M2 | — (revisione) |
| D52, D53 | — | — (prove della F6.0b) |

---

## 8. Revisione dell'8 ottobre

Due critiche hanno letto la seconda stesura: `f6/critica_fedelta.md` (22 rilievi: 4 gravi, 6 medi, 12 lievi, più una nota sugli indizi di Manrel) e `f6/critica_fattibilita.md` (18 rilievi: 4 gravi, 6 medi, 8 minori, più le note sulla F7). Due rilievi coincidono (Manrel; il fuoco fatuo), quindi i rilievi distinti sono 38. Li ho verificati tutti sui file citati, in sola lettura, senza prove nel gioco: nessuna serviva a decidere. **Esito: 35 accolti come proposti, 3 accolti con una modifica, nessuno respinto.** Le correzioni sono già nel testo, nel punto indicato.

### 8.1 Fedeltà e italiano

| Rilievo | Verificato su | Esito | Dove |
|---|---|---|---|
| G1 Manrel punisce chi dice la verità | `src/converse/A040_Manrel.u6s:111` (fiori 139, qualità 0); 29 mazzi sulla mappa, uno a 220,151,2 davanti alla porta della cripta (`W:dati/oggetti_0.json`, `oggetti_2.json`-`oggetti_4.json`); `N:core/converse_interpret.cpp:1077` | accolto | §2.2 r. 5; §3.4; D22, D23 |
| G2 R01, «la prima impresa» | `src/converse/B090_Mondain.u6s:14`; `A008_Tholden.u6s:28`; `traduzione/dialoghi.po:1696` | accolto | §3.3 |
| G3 R04 e R32, «pregato» | `src/converse/B094_Compassion.u6s:7`, `21`, `85`; `traduzione/dialoghi.po:51553` | accolto, con la battuta nuova di Gertan | §3.3 |
| G4 R26, Shamino e Spiritwood | `src/converse/A003_Shamino.u6s:24`, `28`, `71`; `B102_Wisp.u6s:11-12` | accolto | §2.2 r. 17; §3.3 |
| M1 le «fasce del gioco» | `tools/scummvm-it.patch:2696-2700` (file nuovo); `N:gui/widgets/karma_bar.cpp:36-38`; nei listati il karma si confronta solo con 40 (22 volte) e 80 (10) | accolto | §3.3; D14 |
| M2 Artegal senza febbre; «È» e «…» | `src/converse/B024_Artegal.u6s:3`, `5`, `18`; `B023_Gilron.u6s:3`; `tools/qa.py:14`, `56-58`; `traduzione/glossario.md:17-19` | accolto | §2.2 r. 10; §3.4 |
| M3 l'obolo diventa uno sconto | `src/converse/A047_Heftimus.u6s:25-27`, `63`, `101` | accolto | §3.5; D28 |
| M4 `in_buone_mani` visibile | `permesso_onesto` e `bugia_ariana` sono segreti in `W:dati/catalogo.json`; nessuno dei 116 traguardi del catalogo ha il campo `spoiler`; `W:assets/traguardi.js:164-175` | accolto | §3.2; D9 |
| M5 R15, Gwenno presente | `src/converse/A066_Gwenno.u6s:6-10`, `115` | accolto; si corregge nella F6.2, perché R15 è del lotto R1 | §3.3 |
| M6 la ramanzina a ogni oscillazione | `src/converse/A015_Anya.u6s:157-162`; il blocco di `f6/reazioni.md:227-229` | accolto: il bit si rispegne a 50 e a 30 | §3.3; D14 |
| L1 Nomaan | `src/converse/A044_Nomaan.u6s:3`, `85` | accolto | §3.3 |
| L2 Lenora | `src/converse/A059_Lenora.u6s:3`, `38`, `42` | accolto | §3.3 |
| L3 Boskin | `src/converse/A060_Boskin.u6s:15-21`, `36`, `120`, `123-144` | accolto | §3.3 |
| L4 la fiera inventata | nessun listato nomina una fiera; `src/converse/B080_Sionnach.u6s:3` | accolto | §2.2 r. 18; §3.1 |
| L5 Whitsaber e i gargoyle | `src/converse/A076_Whitsaber.u6s:65`, `116` | **accolto con un'altra battuta**: quella della critica («dove posso tenerlo d'occhio») è ancora una sorveglianza; la nuova spiega il riprestito | §3.2 |
| L6 ciò che l'Avatar sa di Sin'Vraal | `src/converse/B042_Sin_Vraal.u6s:10-13`, `89-93` | accolto | §3.4 |
| L7 rune «viste» nelle borse | le battute di `f6/reazioni.md:537`, `540`, `555`, `559` | accolto | §3.3 |
| L8 troppi «mi dicono» | le 33 battute | **accolto in parte**: con G3, M5 e la R06 nuova le aperture scendono a dieci; le altre restano, perché chi parla non era presente | §3.3 |
| L9 il canto fuori glossario | `traduzione/glossario.md:73`; `traduzione/dialoghi.po:20193` | accolto | §2.2 r. 10; §3.6; D29 |
| L10 cinque ritocchi d'italiano | `src/converse/A015_Anya.u6s:48`; `traduzione/glossario.md:10` | accolto | §3.1; §3.2 |
| L11 lo slot 201 | `mappa/ricerca/revisione.md:236-237`; `f6/fili.md:264`; a favore `src/converse/A036_Xiao.u6s:243` | accolto (= m4 della fattibilità) | §4.2; F6.3 |
| L12 il karma a 99 | `N:core/player.cpp:240-248`, solo Nuvie | accolto | §2.2 r. 4 |
| Nota: gli indizi di Manrel | `f6/fili.md:137`, `351` | accolta | §3.4 |

### 8.2 Fattibilità, collaudo e ordine

| Rilievo | Verificato su | Esito | Dove |
|---|---|---|---|
| G1 il materiale solo in un tmpfs | `df -h /tmp` (tmpfs); il contenuto di `scratch/f6/`; `f6/botteghe.md:7`; `f6/motore.md:11-12` | accolto | §5; D49; D37 nella F6.0 |
| G2 i salvataggi di prova che non esistono | `build/ul6/SAVEGAME` identico a `ul6/SAVEGAME`; nessun `privato/salvataggi/` nel sito; zero righe nella tabella `partite` di `cronaca.sqlite`; un solo salvataggio ScummVM, del 24/9; `N:core/converse_interpret.cpp:597-600` | **accolto con una modifica**: il generatore prova anche a mettere Beh Lem e Sherry nella compagnia scrivendo l'elenco in OBJLIST; la Terra dei Gargoyle non è una tappa obbligata | §3.10; §5 (F6.0b); D50; D48 |
| G3 Manrel | come G1 della fedeltà | accolto, con la battuta neutra della critica di fedeltà | §3.4 |
| G4 le agende commentate non sono l'originale | `N:actors/actor.cpp:1234-1246`, `1271-1288` (attivo), `1290-1350` (commentato, due funzioni); `W:dati/personaggi.json`, voci 136 e 100 | accolto | §3.8; §4.3; D40 (M) |
| M1 il sito senza il giorno | `W:assets/app.js:387-393`; `diario.js:685-691`; `personaggi.js:506-519` | accolto, nella F6.0 | §3.8; §5 |
| M2 le comodità nuove e la purista | `N:misc/comforts.cpp:108-120`, `156-162`, `246-270` | accolto | §2.2 r. 11; D51 |
| M3 `DELETE` prende l'oro dalle borse | `f6/botteghe.md:369`, `393-397`; `src/converse/A015_Anya.u6s:226`; in ScummVM `N:actors/actor.cpp:841-859` | accolto; per le rune resta la forma provata finché la prova della F6.0b non decide | §2.2 r. 2; §3.2; §3.7; D31 |
| M4 il controllore dei traguardi | `mappa/strumenti/controlla_traguardi.py:41-49`, `337-349`, `587-588`; `mappa/studio/traguardi_verificati.md:209` | accolto | §3.7; §3.8; D3 |
| M5 le stime | la scala delle Note per la lettura e le stime delle ricerche | accolto; con le agende ora M, il totale fa da 36 a 61 sessioni, più della trentina della critica, che sommava i minimi | §5 |
| M6 la resurrezione | `src/converse/A026_Tiberius.u6s:321-325`; `N:core/converse_interpret.cpp:744-760` | accolto: P-B5 obbligatoria | §3.7; §4.2; D32 |
| m1 Finn | `src/converse/B064_Finn.u6s:14-17`; `B002_Mortude.u6s:14-16` | accolto | §3.7; D34 |
| m2 i tipi nuovi del Diario | `W:assets/diario.js:20-31`, `203`, `319`, `504` | accolto | §3.3; §3.6 |
| m3 la F6.8 e il cronista | `mappa/cronista.py:130`; `mappa/LEGGIMI.md:165-166` | accolto | §3.10; F6.8 |
| m4 R26 | come L11 della fedeltà | accolto | §4.2 |
| m6 «l'unico segnale» | `src/converse/B096_Justice.u6s:10-18`; `mod/converse/A041_Penumbra.u6s:262-291` | accolto | §3.3 |
| m7 le cifre di Anya | `f6/missioni.md:200`; `f6/reazioni.md:726`, `746` | accolto | §2.4 |
| m8 il menu di Iolo | `mappa/cronista.py:2033-2060` | accolto | §2.2 r. 13; §4.3 |
| m9 R01 e `otto_rune` | `f6/reazioni.md:392-400` | accolto, scrivendolo nell'indizio | §3.2; D16 |
| Note sulla F7: bit esauriti, stato del mondo o del giocatore | la tabella del §2.3; `mappa/studio/PROGETTO_F5.md:1141-1143` | accolte | §2.3; §6 |

### 8.3 Che cosa resta da fare fuori da questo documento

- **D49, oggi**: copiare il materiale di scratch nel progetto. Questa revisione non l'ha fatto, perché poteva scrivere solo questo file. *Fatto l'8 ottobre* (D49, nota al §7).
- Le ricerche di `f6/` restano come sono: le battute e le decisioni che valgono sono quelle di questo documento. Chi apre un passo legge prima la scheda qui, poi la bozza nella ricerca, e applica le correzioni del §3 e di questo §8.


---

## Fonti

- **Le ricerche della F6**, seconde stesure dell'8 ottobre, lette per intero: `mappa/studio/_lavoro/f6/missioni.md` (corpo e indice delle appendici), `reazioni.md`, `fili.md`, `botteghe.md`, `motore.md`.
- **Studio e regole**:
  - `mappa/studio/PROGETTO_F5.md`: §1, §2.9 (prove), §6.1-§6.3, §7 con lo «Stato» e «Dopo la F5», §8 con D20 e le decisioni prese;
  - `mappa/studio/meccaniche.md`: schede 15, 17, 22, 30, 31, 32 (righe di testa);
  - `mappa/studio/critica_meccaniche.md`: 15, 17, 22, 31, lacune L2, L7, L10;
  - `mappa/studio/COMODITA.md:140-146`, `398-404`, `452-462`; `mappa/studio/TELEMETRIA.md` §9.3;
  - la stesura del 7 ottobre di questo documento, per intero.
- **Rilette l'8 ottobre sulle fonti**:
  - registri: `traduzione/bug_originali.md` (righe 61, 73, 128, 136-145, 180, 183-192); `traduzione/scummvm.po:1508-1509`; `mappa/LEGGIMI.md:1-12`, `84-90`, `152-173`;
  - listati: `src/converse/A015_Anya.u6s:9-15`, `155-162`; `A013_Ariana.u6s:25-28`, `73-78`; `A047_Heftimus.u6s:1-28`; `A095_Charlotte.u6s:130-153`; `A026_Tiberius.u6s:315-326`, `384-395`; `A019_Lazeena.u6s:33-47`; `B024_Artegal.u6s:1-6`; `B073_Goodscrafter.u6s:45-47`; `A040_Manrel.u6s:79-83`, `108-113`; `B058_de_Hugh.u6s:40-48`; `B060_Koranada.u6s:54-58`; `B035_Karina.u6s:88-101`; `A064_Selganor.u6s:49-55`; `B048_Sylaina.u6s` (il medaglione); i `GIVE` di `A061_Pridgarm`, `B017_Homer`, `B057_Morchella`, `mod/converse/A075_Sandy`, `mod/converse/A035_Ephemerides`; `mod/converse/B054_Shubin.u6s:1-20`; `mod/converse/A025_Cullen.u6s` (riga del «non potete permettervi»); l'elenco dei 22 listati di `mod/converse/`;
  - motore: `N:core/timed_event.cpp:922-935` (`bard_play`); `N:actors/actor.cpp:1268-1296` (`getSchedulePos`); `N:save/save_game.cpp:59-63`, `154-158`; `N:nuvie.cpp:289-308` (`loadGameState`); `N:core/converse_interpret.cpp:703-720` (`GIVE`); `N:usecode/u6_usecode.cpp:1669-1687` (`play_instrument`), e le righe d'inizio della sfera, del sestante e della gemma; `N:core/player.cpp:236-248`; `N:misc/comforts.h:23-90`; `N:metaengine.h:32`, `N:metaengine.cpp:34-60`;
  - strumenti e dati: `tools/u6it.py:444-480`, `692`; `mappa/cronista.py:218`, `2245`, `2256`, `3698-3699`; `mappa/strumenti/genera_album.py:66-69`, `214-224` (dopo la F6.2 `68-71` e `231-257`); `mappa/strumenti/controlla_traguardi.py:40-45`; `W:dati/catalogo.json:23-30`, `2106`, `2206`, `3432`; `W:dati/traguardi_nuovi.json:2652-2658`.
- **Le due critiche dell'8 ottobre**, lette per intero: `mappa/studio/_lavoro/f6/critica_fedelta.md`, `critica_fattibilita.md`.
- **Verificate per la revisione**, in sola lettura:
  - listati: `src/converse/A040_Manrel.u6s:75-113`; `B090_Mondain.u6s:12-16`; `A008_Tholden.u6s:26-30`; `B094_Compassion.u6s:1-25`, `78-90`; `A003_Shamino.u6s:20-30`, `69-73`; `B102_Wisp.u6s:1-15`; `B024_Artegal.u6s:1-20`; `B023_Gilron.u6s:1-4`; `A047_Heftimus.u6s:1-30`, `55-70`, `95-105`; `A066_Gwenno.u6s:4-12`, `113-117`; `A059_Lenora.u6s:1-4`, `36-42`; `A044_Nomaan.u6s:3`, `85`; `A060_Boskin.u6s:13-37`, `80-84`, `116-146`; `B080_Sionnach.u6s:3`; `A076_Whitsaber.u6s:8`, `51`, `63-65`, `116`; `B042_Sin_Vraal.u6s:8-14`, `86-94`; `B058_de_Hugh.u6s:44`; `A015_Anya.u6s:48`, `220-228`; `B064_Finn.u6s:1-20`; `B002_Mortude.u6s:12-17`; `A036_Xiao.u6s:243`; `B096_Justice.u6s:8-19`; `mod/converse/A041_Penumbra.u6s:16-20`; i confronti del karma in tutti i listati di `src/`; la ricerca di «fair» in tutti i listati;
  - dati e sito: gli oggetti 139 in `W:dati/oggetti_0.json`-`oggetti_5.json`; le agende di `W:dati/personaggi.json` (voci 100 e 133-137); i traguardi segreti e il campo `spoiler` di `W:dati/catalogo.json`; `W:assets/traguardi.js:160-178`; `W:assets/app.js:384-395`; `W:assets/diario.js:18-33`, `201-204`, `318-320`, `502-506`, `683-692`; `W:assets/personaggi.js:504-520`;
  - motore e patch: `N:actors/actor.cpp:841-859`, `1225-1352`; `N:core/converse_interpret.cpp:595-602`, `684-760`, `1073-1079`; `N:core/player.cpp:236-248`; `N:misc/comforts.cpp:100-125`, `150-165`, `240-275`; `N:gui/widgets/karma_bar.cpp:30-42`; `tools/scummvm-it.patch:2696-2700`;
  - strumenti e registri: `tools/qa.py:10-20`, `50-62`; `tools/u6it.py:444-480`; `tools/u6conv.py:283-315`; `tools/test_build.py:50-70`; `mappa/strumenti/controlla_traguardi.py:38-50`, `333-350`, `583-590`; `mappa/studio/traguardi_verificati.md:209`; `mappa/cronista.py:130`, `145-156`; `mappa/LEGGIMI.md:160-168`; `traduzione/glossario.md:15-20`, `70-76`; `traduzione/bug_originali.md:140-144`, `183-192`; `traduzione/dialoghi.po:1690-1700`, `20193`, `51533`, `51553`;
  - lo stato delle partite: `ul6/SAVEGAME` e `build/ul6/SAVEGAME` (identici); la tabella `partite` di `privato/cronaca.sqlite` nella cartella del sito (`U6_SITO`, di serie `sito/`), aperta in sola lettura; l'elenco di `~/.local/share/scummvm/saves/`; `df -h /tmp` e il contenuto di `scratch/f6/`.
- **Per la chiusura di F6.0 e F6.0b** (8 ottobre, sera). I resoconti dei sette lavori, delle cinque verifiche e delle quattro correzioni, controllati sui file:
  - prove: `f6/prove/slot/LEGGIMI.txt`; `f6/prove/registri/LEGGIMI.txt`;
  - strumenti: `tools/u6it.py:444-500`, `717`, `728`; `tools/test_build.py:54`, `66-135`; `tools/README.md` per intero; la lunghezza di `tools/u6interp.py`;
  - motore: `N:save/save_game.cpp:61-73`, `156-206`, `262-266`; `N:save/save_game.h:73`; `N:save/obj_list.h:46-50`; `N:nuvie.cpp:292-312`, `338-382`; `N:core/converse_interpret.cpp:684-772`, `990-997`, `1073-1088`; `N:actors/actor.cpp:60-63`, `841-850`, `1236-1250`; `N:actors/actor_manager.cpp:98-114`, `329-332`, `625-633`; `N:core/obj_manager.cpp:1535-1538`, `1918-1926`; `N:core/obj_manager.h:191`; `N:core/game_clock.cpp:326-329`; `N:core/weather.cpp:55-68`; `scummvm-it/engines/engine.cpp:750-760`, `960-970`; nessun 0x10f1 in `N:`; `tools/scummvm-it.patch` confrontata con `git diff v2.9.0`, ed è uguale;
  - sito: `W:assets/comune.js:142-381`; gli usi di `U6.Agenda` in `app.js`, `diario.js`, `personaggi.js`; i sei file che differiscono dalla cartella del sito (`U6_SITO`, di serie `sito/`; confronto in sola lettura); `W:dati/traguardi_nuovi.json:2655-2657`; `mappa/studio/traguardi_verificati.md:209`;
  - listati: `src/converse/A005_Lord_British.u6s:91`, `248`; `B011_Dr__Cat.u6s:593`; `B102_Wisp.u6s:8`; `A009_Sherry.u6s:5-9`; `mod/converse/B044_Papa.u6s:119-124`; `mod/converse/A091_Quenton.u6s:2-4`, `72-74`; `L:actor.lua:1159`.
- **Per la chiusura della F6.1** (8 ottobre, notte). I resoconti dei sei lavori, dei quattro collaudi e delle tre correzioni, controllati sui file:
  - listati e traduzione: i sei listati di `mod/converse` della F6.1, per intero (commenti in testa, etichette, ogni `SETF`, `ADDKARMA`, `DELETE`, `NEW`, `GIVE`, `CANCARRY`); `traduzione/dialoghi.po`, le parole chiave nuove (`:2408`, `2852`, `2857`, `6285`, `20352`) e le traduzioni dei ritocchi; le 61 voci nuove contate contro la copia di prima;
  - sito e cronista: `W:dati/catalogo.json` (le due missioni, i passi, `otto_rune`, `runa_onore/runa`, i quattro traguardi), `W:dati/indizi.json` (le otto voci e i due ritocchi), `W:dati/traguardi_generali.json`; `mappa/cronista.py:221-244`, `2270-2300`, `3740-3747`; il confronto in sola lettura con la cartella del sito (cinque file diversi, tutti in `dati/`);
  - motore: `scummvm-it/engines/engine.cpp:752-763`, `967-973`, `1000-1006`; `L:actor.lua:2022-2032` (dal collaudo);
  - prove: i `LEGGIMI.txt` di `f6/prove/f61/` (`col-scummvm`, `cronista`, `fix-dialoghi`, `fix-rifiniture`, `fix-sito`, `rif-manuale`, `rif-motore`); `src/converse/A061_Pridgarm.u6s:104-118` e `W:dati/nomi_oggetti.json` (152 è una pergamena);
  - rifatti alla chiusura: la build in scratch confrontata con `build/ul6`, `qa.py`, `roundtrip.py`, `test_build.py`, `test_u6interp.py`, `genera_album.py` in una copia, `dati_f61.py` senza `--scrivi`, il banco del cronista, le misure di `misura.py` (§4.5).
- **Per la chiusura della F6.2** (9 ottobre, mattina). I resoconti dei tre lavori, dei quattro collaudi e delle tre correzioni, controllati sui file:
  - listati e traduzione: i 14 listati della F6.2 in `mod/converse`, confrontati con `src/converse` e, per Anya e Cullen, con la copia di prima (commenti in testa, ogni `SETF` e `CLEARF` dei bit nuovi, la condizione di R01 a `A005_Lord_British.u6s:110-120`, Geoffrey `A007_Geoffrey.u6s:1-70`, Nystul `A006_Nystul.u6s:1-20`, `64-74`, Aganar `A039_Aganar.u6s:1-30`, Lenora `A059_Lenora.u6s:1-32`, `79-85`, Boskin `A060_Boskin.u6s:1-159`); `src/converse/B094_Compassion.u6s:70-100`; `src/converse/B017_Homer.u6s:8`; `mod/converse/A013_Ariana.u6s:70-80`, `119-126`, e i salti verso `L230`; le 27 voci nuove di `traduzione/dialoghi.po`, contate contro la copia di prima; `traduzione/dialoghi.po:1579`, `20445-20453`;
  - prove: i `LEGGIMI.txt` di `f6/prove/f62/` (`dialoghi`, `sito`, `col-scummvm`, `fix-dialoghi`, `fix-sito`), `f6/prove/f62/dialoghi/elenco.json`, `bit_prima.txt` e `bit_dopo.txt`, `f6/prove/f62/col-sito/esito_col_sito.txt` e `fonti_f62.py`, rilanciato;
  - sito e cronista: `W:dati/reazioni.json`; i tre traguardi nuovi di `W:dati/catalogo.json`; l'indizio di `otto_rune` in `W:dati/indizi.json`; `mappa/cronista.py:170-183`, `2824-2843`; `W:assets/app.js:1797-1808`; `W:assets/diario.js:36`; `mappa/strumenti/genera_album.py:60-90`, `231-257`; `mappa/strumenti/genera_manuale.py:13`; il confronto in sola lettura con la cartella del sito (sette file diversi, nessuno pubblicato dopo le 00:13 del 9/10);
  - rifatti alla chiusura: la build in scratch confrontata con `build/ul6`, e una seconda build in scratch dai file di prima per misurare il prima; `qa.py`; `roundtrip.py`; `test_build.py`; `test_u6interp.py`; `genera_album.py` in una copia; `controlla_traguardi.py`; `dati_f61.py` e `dati_f62.py` senza `--scrivi`; il banco del cronista; le misure di `misura.py` (§2.4, §4.6); gli md5 di `SAVEGAME/OBJLIST` e `CONFIG.U6`.
- **Per la chiusura della F6.3** (9 ottobre, tarda mattina). I resoconti dei quattro lavori, dei quattro collaudi e delle tre correzioni, controllati sui file:
  - listati e traduzione: i 10 listati della F6.3 in `mod/converse`, confrontati con la copia di prima (Marney, l'unico che c'era già) e per gli altri nuovi in `mod/` (commenti in testa, ogni `SETF` e `CLEARF` dei bit nuovi, le condizioni; `A089_Marney.u6s:1-45`, `A004_Iolo.u6s:1-32`); `mod/converse/A005_Lord_British.u6s:1-12`, `108-133`; `traduzione/dialoghi.po` contro la copia di prima (29 voci nuove, nessuna tolta o cambiata) e le parole chiave delle varianti; `traduzione/narrazione.po` contro la copia di prima (una voce, `:544`); `traduzione/scummvm.po:2421`, `scummvm_extra.po:78-83`;
  - strumenti: `tools/u6it.py:277-398` (`NARR_PH`, `split_group`, `_mostra`), `680-710` (la narrazione nella build), `754-756` e `810-830` (le tabelle di ScummVM); `tools/test_build.py:134-210`;
  - prove: i `LEGGIMI.txt` di `f6/prove/f63/` (`dialoghi`, `sito`, `cronista`, `fix-dialoghi`, `fix-cronista`) e di `f6/prove/f62/col-scummvm/f63/`; `f6/prove/f63/dialoghi/elenco.json`, `bit_prima.txt` e `bit_dopo.txt`; `f6/prove/f62/col-sito/f63/esito_verifica.txt`;
  - sito e cronista: `W:dati/reazioni.json` (le 14 voci nuove, `stato_di`), i quattro traguardi delle reazioni in `W:dati/catalogo.json`; `W:assets/app.js:1799-1805`; `mappa/cronista.py:25-52`, `300-310`, `686-710`; `mappa/telemetria.py:390-430`; il confronto in sola lettura di `W:` con la cartella del sito e dei file pubblicati con `f6/prove/f63/sito/prima/`;
  - rifatti alla chiusura: la build in scratch confrontata con `build/ul6`, e una seconda col builder e la narrazione di prima; gli md5 di `SAVEGAME` e `CONFIG.U6`; `qa.py`; `roundtrip.py`; `test_build.py`; `test_u6interp.py`; `genera_album.py` in una copia; `controlla_traguardi.py`; `dati_f61.py` e `dati_f62.py` senza `--scrivi`; il banco del cronista; le misure di `misura.py` (§2.4, §4.7).
