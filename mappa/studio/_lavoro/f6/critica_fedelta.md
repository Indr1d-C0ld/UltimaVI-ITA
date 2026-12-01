# Critica «fedeltà e italiano» della F6

*8 ottobre 2026. Lettura critica di `mappa/studio/PROGETTO_F6.md` (seconda stesura) e delle cinque ricerche di `mappa/studio/_lavoro/f6/` (`missioni.md`, `reazioni.md`, `fili.md`, `botteghe.md`, `motore.md`).*

Domanda: le battute e le missioni nuove sono fedeli allo stile e al mondo di Ultima VI? Ci sono spoiler, reazioni ripetitive, italiano fuori registro, parole chiave sbagliate, oggetti presi alla persona sbagliata, regole di Nuvie date per vere nell'originale?

**Metodo.** Ogni rilievo l'ho verificato oggi sul file citato, riga per riga: i listati originali (`src/converse/`), quelli modificati (`mod/converse/`), `traduzione/dialoghi.po`, `traduzione/glossario.md`, `tools/qa.py`, i dati del sito (`mappa/web/dati/`), il motore (`scummvm-it/`) e la nostra patch (`tools/scummvm-it.patch`). Le chiavi nuove le ho confrontate con quelle italiane di ogni personaggio toccato, lette dal `.po` con uno script. Riporto solo rilievi veri. Dove una ricerca è giusta non lo ripeto: il §7 dice che cosa ho controllato senza trovare nulla.

**Gravità.** **Grave**: tradisce il mondo o il personaggio, oppure punisce un giocatore onesto, e va corretto prima di scrivere il listato. **Medio**: da correggere nel passo. **Lieve**: ritocco di testo.

Le righe dei documenti di studio sono quelle di oggi (8 ottobre): il progetto si muove, quindi vanno rilette prima di correggere.

---

## 0. In sintesi

| # | Gravità | Dove | Rilievo |
|---|---|---|---|
| G1 | **grave** | Manrel (`fili.md:136`; `PROGETTO_F6.md:352`) | chi ha consegnato i fiori ma porta un altro mazzo viene chiamato bugiardo e perde 5 di karma: nel mondo ci sono altri 29 mazzi, indistinguibili da quello di Manrel |
| G2 | **grave** | R01, Lord British (`reazioni.md:490-491`) | «dalla vostra prima impresa»: per Ultima VI la prima impresa è Mondain, le rune sono la quarta |
| G3 | **grave** | R04 e R32 (`reazioni.md:499-500`, `567-568`; `PROGETTO_F6.md:306`, `326`) | all'altare «si prega»: in Ultima si **medita**. In più le due battute si aprono con le stesse parole e parlano della stessa impresa |
| G4 | **grave** | R26, Shamino (`reazioni.md:599-600`) | «ho percorso Spiritwood per metà della vita» contraddice Shamino, che preferisce la Foresta Profonda; la domanda non regge se Shamino era presente al colloquio |
| M1 | medio | fasce del karma (`PROGETTO_F6.md:324`; `reazioni.md:156-168`) | le cinque fasce da 20 punti sono della nostra barra del karma, non «del gioco»: Origin usa solo le soglie 40 e 80 |
| M2 | medio | Artegal e Lazeena (`fili.md:87-89`) | la «febbre» è di Gilron, non di Artegal; nelle bozze italiane una «È» maiuscola e i «…» che `qa.py` rifiuta |
| M3 | medio | l'obolo di Heftimus (`motore.md:411-415`; `PROGETTO_F6.md:390`) | la notizia della mappa regalata fa dell'elemosina un acquisto a prezzo pieno, con +2 di karma in omaggio |
| M4 | medio | traguardo `in_buone_mani` (`missioni.md:499`, `1740-1750`) | non è segreto, e a ogni livello di spoiler rivela che la Runa della Compassione ce l'ha Ariana; i traguardi già esistenti su quella runa sono segreti |
| M5 | medio | R15, Gwenno (`reazioni.md:547-548`) | «Selganor mi ha detto…» anche quando Gwenno è nella compagnia ed era presente |
| M6 | medio | reazioni al karma basso (`reazioni.md:227-229`, `494-495`, `504-505`, `601-606`) | il bit si rispegne a 40: con il karma che oscilla attorno a 40, la stessa battuta torna a ogni discesa |
| L1-L12 | lieve | vari | tono di Nomaan, Lenora e Boskin; rune «viste» dentro le borse; ripetizioni del «mi dicono»; fiera inventata; custodia di Whitsaber; Sin'Vraal; italiano e glossario (§5); slot 201 e karma 99 nell'originale |

---

## 1. Lore e personaggi

### G2 — Lord British e la «prima impresa» (grave)

**Dove.** `mappa/studio/_lavoro/f6/reazioni.md:490-491`, R01:

> EN «All eight runes of virtue, found again! Not since thy first quest have they answered to a single hand. Britannia hath not forgotten.»
> IT «Tutte e otto le rune delle virtù, ritrovate! Dalla vostra prima impresa non avevano più risposto a una sola mano. Britannia non ha dimenticato.»

**Perché è sbagliato.** Per Ultima VI la prima impresa dell'Avatar è la sconfitta di Mondain: «You remember as if it were yesterday how you defeated Mondain in your first visit to Brittania» (`src/converse/B090_Mondain.u6s:14`). Minax è la seconda e Exodus la terza (`src/converse/B091_Minax.u6s:13`, `src/converse/B092_Exodus.u6s:13`). Le otto rune riunite in una sola mano sono la ricerca del Codex, e Tholden lo dice con queste parole: «they are no longer together, as they were when the @Codex was recovered» (`src/converse/A008_Tholden.u6s:28`), tradotto «come quando fu recuperato il @Codex» (`traduzione/dialoghi.po:1696`). È la battuta che tutti sentono per prima, nel dialogo che ogni partita apre.

**Correzione.** Si riprende Tholden:

> EN «All eight runes of virtue, found again! Not since the Codex was recovered have they answered to a single hand. Britannia hath not forgotten.»
> IT «Tutte e otto le rune delle virtù, ritrovate! Da quando fu recuperato il Codex non avevano più risposto a una sola mano. Britannia non ha dimenticato.»

Costa circa 10 byte in più. Lord British resta lontano dal limite: 8409 byte con le reazioni (`reazioni.md:721`).

### G3 — All'altare non si prega: si medita (grave)

**Dove.** R04 di Geoffrey: «Word hath come that thou hast prayed at the altar of Compassion…» / «Mi giunge notizia che avete pregato all'altare della Compassione…» (`reazioni.md:499-500`). R32 di Gertan: «Word hath come that thou hast prayed at the altar of Compassion, where my men fell…» / «Mi dicono che avete pregato all'altare della Compassione…» (`reazioni.md:567-568`). Il progetto riprende la parola: «la preghiera all'altare della Compassione» (`PROGETTO_F6.md:306`) e «R04 e R32 dicono «avete pregato all'altare»» (`PROGETTO_F6.md:326`).

**Perché è sbagliato.**

1. **La parola.** Il bit che le due reazioni leggono si accende solo dopo il mantra giusto (`src/converse/B094_Compassion.u6s:59-81` il mantra, `:82-85` il `SETF`). L'altare dice «As you kneel before the altar…» e «Do you wish to meditate at this altar?» (`B094_Compassion.u6s:7`, `:20`), tradotti «Mentre vi inginocchiate davanti all'altare…» e «Desiderate meditare presso questo altare?» (`traduzione/dialoghi.po:51532-51533`, `51552-51553`). Le virtù di Ultima si meditano con il mantra, non si pregano: la parola è del lessico centrale della serie.
2. **La ripetizione.** Due personaggi commentano la stessa impresa e si aprono con la stessa formula, «Word hath come that thou hast prayed at the altar of Compassion». Geoffrey e i feriti di Cove sono legati dalla stessa spedizione (`src/converse/A007_Geoffrey.u6s:19-23`), quindi chi fa l'impresa sente facilmente tutte e due le battute.

**Correzione.**

> R04 EN «$P! Word hath come that thou hast meditated at the altar of Compassion, under the very noses of the gargoyles. Ten of my best men could not do as much.»*… (il resto com'è)
> R04 IT «$P! Mi giunge notizia che avete meditato presso l'altare della Compassione, sotto il naso dei gargoyle. Dieci dei miei uomini migliori non ci sono riusciti.»…
>
> R32 EN He raises himself painfully on one elbow.*\n\n«Thou hast spoken the mantra at the very altar where my men fell? Then they did not fall for nothing.»
> R32 IT Si solleva a fatica su un gomito.*\n\n«Avete recitato il mantra proprio all'altare dove caddero i miei uomini? Allora non sono caduti invano.»

Così Gertan parla della sua battaglia (`src/converse/B025_Gertan.u6s:38`) e non di ciò che ha sentito dire, e nessuna delle due forme fissa il genere dell'Avatar. Vanno corretti anche `PROGETTO_F6.md:306`, `326`, la riga di diario di R04 e R32 e il riassunto in `reazioni.json`: «meditazione», non «preghiera».

### G4 — Shamino e i fuochi fatui (grave)

**Dove.** `reazioni.md:599-600`, R26:

> EN «You've spoken with a wisp? I've walked Spiritwood half my life and never heard one say a word. What do they sound like?»

**Perché è sbagliato.**

1. **Contraddice Shamino.** Lui dice: «I prefer the Deep @Forest. Spiritwood isn't as dense, and it has those strange @wisps everywhere» (`src/converse/A003_Shamino.u6s:24`). E la Foresta Profonda è la sua casa: «It is @home to me» (`:28`). Mettergli in bocca «metà della vita a Spiritwood» rovescia il personaggio.
2. **Non regge se Shamino era presente.** Shamino è un compagno, «I'll follow you wherever you might choose to lead» (`A003_Shamino.u6s:71`), e la reazione si sente solo parlando con lui, di solito quando è nella compagnia. La condizione è il bit 0 del fuoco fatuo, che si accende a ogni colloquio (`src/converse/B102_Wisp.u6s:11-12`). Se Shamino era accanto all'Avatar, «Avete parlato con un fuoco fatuo? … Che voce hanno?» è assurdo. Il dialogo non sa se c'era: la battuta deve valere nei due casi.

**Correzione.**

> EN «So the wisps can speak! All my years in the woods, and I never heard one say a word. I'll not pass through Spiritwood the same way again.»
> IT «Dunque i fuochi fatui parlano! Tanti anni nei boschi, e non ne avevo mai sentito uno dire una parola. Non attraverserò più Spiritwood con gli stessi occhi.»

### M5 — Gwenno nella compagnia (medio)

**Dove.** `reazioni.md:547-548`, R15: «Selganor tells me you're a full member of the guild now!»

**Perché.** Gwenno può unirsi alla compagnia (`src/converse/A066_Gwenno.u6s:115`) e ha già un saluto apposta per quando ne fa parte (`:6-10`). Il blocco va subito dopo quel saluto (`reazioni.md:380`), quindi esce anche se Gwenno era con l'Avatar quando Selganor lo ha ammesso. In quel caso il «me l'ha detto Selganor» non regge.

**Correzione.** Si toglie la fonte, e la battuta vale nei due casi: EN «A full member of the guild now! So you learned 'Stones' after all. Iolo will be unbearable about it.» / IT «Ora fate parte della gilda a pieno titolo! Allora l'avete imparata, 'Pietre'. Iolo non la smetterà più di vantarsene.»

### M2 — Artegal non ha la febbre (medio; la parte italiana al §5)

**Dove.** `fili.md:87` («Then the fever takes him again» / «Poi la febbre se lo riprende»), `:88` (la strofa di Lazeena «by the fever torn» / «dalla febbre consumato»; «When the fever breaks…»), `:89` (Sasha: «In his fever he calls a woman's name»).

**Perché.** Artegal è «a heavily scarred man with a look of agony on his face» e ripete «The pain, the pain…», «My head is pounding like a drum…» (`src/converse/B024_Artegal.u6s:3`, `:5`, `:18`). Il ferito febbricitante è un altro, Gilron: «a feverish looking warrior» (`src/converse/B023_Gilron.u6s:3`). Con la febbre i due feriti si confondono.

**Correzione.** Dolore e ferite al posto della febbre: «Then the pain takes him again» / «Poi il dolore se lo riprende»; «When his wounds have healed, he'll come home…»; Sasha: «In his pain he calls a woman's name…». La strofa di Lazeena è al §5.

### L1 — Nomaan che s'inventa le storie (lieve)

**Dove.** `reazioni.md:537-538`, R12: «How didst thou… no, say nothing. I'll make up a finer tale myself.»

**Perché.** Nomaan è «a blond man with broad shoulders and a stern, unsmiling face» (`src/converse/A044_Nomaan.u6s:3`), e racconta la storia del ratto come un ricordo vero, «I remember it as if it were yesterday…» (`:85`). Un uomo che non sorride e che giura sui suoi ricordi non dice che le storie se le inventa: la battuta lo fa diventare il cantastorie bugiardo che non è.

**Correzione.** EN «How didst thou… nay, I'll not ask. Keep it, $G: 'tis in worthier hands than mine.» / IT «Come avete fatto… no, non ve lo chiedo. Tenetela, $G: è in mani più degne delle mie.» Nel `.po` i puntini vanno scritti «...», come nell'originale.

### L2 — Lenora che chiude un occhio (lieve)

**Dove.** `reazioni.md:540-541`, R13: «Some things the Hall of Justice is better off not knowing.»

**Perché.** Lenora è «a tall, stern woman… with a perpetual scowl» (`src/converse/A059_Lenora.u6s:3`) e dice «In Yew we take pride in our system of @justice» (`:38`). La sindaca della città della Giustizia che preferisce non sapere è una strizzata d'occhio fuori personaggio. La runa, poi, era stata mandata a Yew perché la custodissero (`:42`).

**Correzione.** EN «I see the Rune of Justice is found at last. Bear it justly, Avatar; and when thy quest is done, remember it was sent here for safekeeping.» / IT «Vedo che la Runa della Giustizia è stata ritrovata, finalmente. Portatela con giustizia, Avatar; e a impresa compiuta, ricordate che fu mandata qui perché la custodissimo.»

### L3 — Lo sputo di Boskin (lieve, R14 facoltativa)

**Dove.** `reazioni.md:544-545`: «Did ya spit on 'Er Ladyship for me?»

**Perché.** Boskin chiede di sputare su Sua Signoria solo in un ramo, quello in cui l'Avatar accetta di portare via la runa (`src/converse/A060_Boskin.u6s:120`). Chi ha avuto la runa con la falsa promessa di liberarlo (`:82`, `:123-144`), o quando Boskin cede da solo (`:15-21`), non ha mai sentito la richiesta. La reazione esce invece con la sola runa nella compagnia.

**Correzione.** Si aggancia a ciò che Boskin dice a tutti, «You've got to get me @out of 'ere» (`A060_Boskin.u6s:36`): EN «So you found it under the plant! Now, about gettin' me out of 'ere…» / IT «Allora l'avete trovata, sotto la pianta! E adesso, per farmi uscire di qui…».

### L4 — La «fiera di mezza estate» (lieve)

**Dove.** `missioni.md:960` e `:1398-1399`, Tiberius: «At the midsummer fair I saw Matt tap his foot when the drummers played.»

**Perché.** Nessun listato parla di una fiera: è un pezzo di mondo inventato. Il tamburo c'è già, ed è di Origin: Sionnach, «a troubadour with a drum» (`src/converse/B080_Sionnach.u6s:3`). E Tiberius cena proprio alla taverna dove lavora Matt (`missioni.md:83`).

**Correzione.** EN «One evening at the tavern, when a troubadour beat his drum, I saw Matt tap his foot in time.» / IT «Una sera alla taverna, mentre un trovatore suonava il tamburo, ho visto Matt battere il piede a tempo.» Il passo del catalogo (`missioni.md:1581`) resta vero.

### L5 — Whitsaber e «i gargoyle in giro» (lieve)

**Dove.** `missioni.md:1312`, `1536-1537`; `PROGETTO_F6.md:258`: «A pedestal in the open square, with gargoyles abroad… well.»

**Perché.** La fierezza di Whitsaber è proprio non sorvegliare la runa: «we do not guard it!» (`src/converse/A076_Whitsaber.u6s:65`), «None here would be dishonorable enough to steal it» (`:116`). I gargoyle c'erano anche quando la runa stava sul piedistallo, quindi la scusa è debole. Se si vuole far ridere, il personaggio di Origin offre di meglio: è un ex pirata che finge di non esserlo (`:8`, `:51`).

**Correzione**, che sfrutta l'ex pirata: EN «In my house it shall stay for now: the honor of Trinsic is safest where I can keep an eye on it. Shouldst thou need it again, thou hast but to ask.» / IT «Per ora resta in casa mia: l'onore di Trinsic è più al sicuro dove posso tenerlo d'occhio. Se vi servisse di nuovo, basta chiedere.»

### L6 — Che cosa sa l'Avatar di Sin'Vraal (lieve)

**Dove.** `fili.md:186`, la narrazione a de Hugh: «…and of the last man who came hunting him, dragged off by the ants.»

**Perché.** La condizione è il solo bit 0 di Sin'Vraal, che si accende chiedendogli il nome (`src/converse/B042_Sin_Vraal.u6s:10-13`). Del pirata trascinato via dalle formiche Sin'Vraal parla solo alla parola «pira» (`:89-93`), quindi l'Avatar può non saperne nulla.

**Correzione.** Si toglie quell'inciso. Le formiche le nomina già de Hugh («servants who crawl about the desert», `src/converse/B058_de_Hugh.u6s:44`), e la sua risposta, «alone among the anthills», resta vera.

---

## 2. Missioni e gesti che tradiscono le regole del gioco

### G1 — Manrel accusa di mentire chi ha detto la verità (grave)

**Dove.** `fili.md:136`: con i fiori nella compagnia, al «sì» Manrel risponde «Then what are those I see in thy pack?» e toglie 5 di karma, a ogni risposta. Lo riprendono `PROGETTO_F6.md:352` e la D23 (`PROGETTO_F6.md:805`).

**Perché.**

1. **I mazzi sono tutti uguali.** Manrel crea un mazzo qualunque, l'oggetto 139 di qualità 0 (`src/converse/A040_Manrel.u6s:110`). Sulla mappa ce ne sono altri 29: 25 in superficie, tutti di qualità 0 (`mappa/web/dati/oggetti_0.json`), e quattro nei sotterranei (`oggetti_2.json`, `oggetti_3.json`, `oggetti_4.json`). Uno sta proprio davanti alla cripta, a 220,151,2 (`mappa/web/dati/oggetti_2.json`; la ricerca lo nota a `fili.md:131`). `OBJINPARTY` non sa distinguere quale sia il mazzo di Manrel: in ScummVM la qualità non conta (`reazioni.md:271`), e nell'originale trova l'oggetto anche dentro le borse (`reazioni.md:873`).
2. **Il giocatore onesto paga.** Chi ha posato i fiori di Manrel e poi ha raccolto un altro mazzo, magari quello davanti alla cripta, dice la verità, si sente chiamare bugiardo e perde 5 punti. Può succedere a ogni domanda, e a Moonglow, la città dell'Onestà. La regola 5 del progetto vieta già alle battute del karma di nominare una causa che il dialogo non conosce (`PROGETTO_F6.md:111`); questo caso è più grave, perché la causa è inventata e in più costa karma.

**Correzione.** Con dei fiori nella compagnia Manrel non fa la domanda e non punisce: EN «I see thou carriest flowers still. Leave them at his tomb when thou canst; 'tis all I ask.» / IT «Vedo che avete ancora dei fiori con voi. Lasciateli sulla sua tomba quando potete: è tutto ciò che vi chiedo.» Gli altri tre rami restano come sono (`fili.md:137-139`). Il karma dei fili scende di poco: niente −5 per Manrel. Vanno aggiornati la D23 (`PROGETTO_F6.md:805`), la tabella di `fili.md:339` e la riga del §3.4 (`PROGETTO_F6.md:352`).

### M3 — L'obolo che fa risparmiare (medio)

**Dove.** `motore.md:411-415`; `PROGETTO_F6.md:390`, `839`. Alla prima elemosina di almeno 10 monete Heftimus dà +2 di karma e «in cambio» la notizia del suo pezzo di mappa, gratis.

**Perché.** Oggi quella notizia costa 20 monete, oppure 10 contrattando (`src/converse/A047_Heftimus.u6s:63`, `:101`). Chi dà 10 monete di elemosina paga dunque quanto avrebbe pagato contrattando, riceve la stessa merce e in più +2 di karma: il gesto della virtù diventa uno sconto. Il modello che la ricerca stessa cita va nel senso opposto: in Ultima IV l'elemosina ai mendicanti era la via della Compassione (`motore.md:401`) e premiava soltanto la virtù. Anche nell'originale di Ultima VI l'elemosina a Heftimus non dà nulla in cambio: lui ringrazia e basta (`A047_Heftimus.u6s:25-27`).

**Correzione.** Si tengono la battuta nuova e i +2, una volta sola, e si toglie la notizia regalata. Lo sconto non esiste più, e il listino delle botteghe e l'indizio del pezzo di Heftimus non cambiano. Si aggiornano `PROGETTO_F6.md:390`, `398`, `839` e `motore.md:413-415`, `425-427`.

### L7 — Le rune «viste» dentro le borse (lieve)

**Dove.** R12 «His eyes widen. "The Rune of Valour!…"» (`reazioni.md:537`), R13 «I see the Rune of Justice…» (`:540`), R17 «She sees the rune…» (`:555`), R31 «His eyes fall upon the Rune of Honesty…» (`:559`).

**Perché.** Nell'originale e in ScummVM `OBJINPARTY` trova la runa anche in fondo a una borsa, e la ricerca lo accetta (`reazioni.md:873`). Nella stessa F6, però, Whitsaber e Ariana dicono proprio che la runa «pare sepolta in fondo a una delle vostre borse» (`missioni.md:1531`, `1495`). Così un personaggio vede la runa sepolta nella borsa e un altro no.

**Correzione.** L'azione passa all'Avatar, e la frase è vera dovunque stia la runa: «You show him the Rune of Valour. His eyes widen…» / «Gli mostrate la Runa del Valore. Spalanca gli occhi…»; «You show her the rune, and her hand flies to her mouth» / «Le mostrate la runa, e lei si porta una mano alla bocca»; «You show him the Rune of Honesty. For a long moment he says nothing» / «Gli mostrate la Runa dell'Onestà. Per un lungo momento non dice nulla»; per Lenora «So the Rune of Justice is found at last» / «Dunque la Runa della Giustizia è stata ritrovata». Costa pochi byte.

---

## 3. Reazioni ripetitive

### M6 — La stessa ramanzina a ogni discesa sotto 40 (medio)

**Dove.** Il blocco che rispegne il bit quando il karma torna a 40 (`reazioni.md:227-229`), per R03, R27, R28 e R29 (soglia 40) e per R06 e R30 (soglia 20).

**Perché.** Il karma si muove a piccoli passi: −5 per un «no» ad Anya, ripetibile (`src/converse/A015_Anya.u6s:157-162`); −1 per un furto (`reazioni.md:48-51`); +1 per ogni pasto dato a Ybarra (`motore.md:395-396`). Chi gioca attorno a 40 rispegne e riaccende il bit a ogni oscillazione, e sente **le stesse parole**, identiche, da Lord British e da tre compagni, ogni volta. È la ripetitività che la D13 voleva evitare (`PROGETTO_F6.md:744`).

**Correzione.** Si rispegne il bit con dieci punti di margine: `IF 20 VAR d3:50 GE EVAL` per le soglie a 40, `d3:30` per quelle a 20. Una caduta vera si nota ancora, l'oscillazione no. Il costo in byte resta quello di oggi.

### L8 — «Mi dicono che…»: troppe notizie per sentito dire (lieve)

**Dove.** Fra le 33 battute, tredici si aprono con una notizia arrivata da altri: R02 «I am told», R03 «tales… have reached this court», R04 e R32 «Word hath come», R06 «reports reach me», R07 «Mariah hath sent word», R09 «Ariana tells me», R10 «Ariana says», R15 «Selganor tells me», R16 «Lord Antonio tells me», R18 «They say», R19 «Have you heard?», R22 «I hear» (`reazioni.md:490-588`). R03 e R06 dicono quasi la stessa cosa nello stesso castello (`:494-495`, `:504-505`).

**Correzione.** Con G3 (Gertan) e M5 (Gwenno) le formule scendono a undici. Per Geoffrey, R06, conviene il punto di vista del capitano invece di un'altra voce di corte: EN «$P, I have served this crown too long to look away. Whatever thou hast been about, mend it.» / IT «$P, servo questa corona da troppo tempo per voltarmi dall'altra parte. Qualunque cosa abbiate fatto, rimediate.» La battuta resta senza causa (regola 5).

---

## 4. Spoiler

### M4 — `in_buone_mani` scopre chi ha la Runa della Compassione (medio)

**Dove.** `missioni.md:499` e `:1740-1750`: «In buone mani. Restituisci ad Ariana la Runa della Compassione.», con `"segreto": false`.

**Perché.** I traguardi del catalogo non hanno un campo `spoiler`: o sono segreti o si vedono a ogni livello (`mappa/web/assets/traguardi.js:171-175`; nessuno dei 116 traguardi di `catalogo.json` ha il campo). I due traguardi che già nominano la runa di Ariana, `permesso_onesto` e `bugia_ariana`, sono **segreti**. Questo, che non lo è, dice anche con lo spoiler a «Nessuno» chi custodisce la runa, cioè la soluzione del passo principale di `runa_compassione`.

**Correzione.** `"segreto": true`, come i due vicini. `parola_d_onore` può restare visibile: che la runa stia a Trinsic lo dice Whitsaber a chiunque (`src/converse/A076_Whitsaber.u6s:63`).

### Nota per gli indizi di Manrel

La prova dei fiori è la Runa dell'Onestà (`fili.md:137`; D22). Gli indizi della piccola missione di Manrel, non ancora scritti (`fili.md:351`), non devono nominare la runa né la cripta prima del passo `runa_onesta/runa`. Altrimenti svelano dove sta la runa a chi ha appena ricevuto i fiori. Si può scrivere «portategli una prova di essere stati nella tomba di Beyvin», e dire il resto solo con lo spoiler a «Tutto».

---

## 5. Italiano e glossario

### M2 (seguito) — Caratteri che l'originale non ha, nelle bozze dei fili

- **La «È» maiuscola.** La strofa di Lazeena comincia con «È vivo!» (`fili.md:88`). Il font non ha la È maiuscola (`traduzione/glossario.md:17-19`) e `tools/qa.py` la rifiuta come errore: «per la È usare "E'"» (`tools/qa.py:56-58`, con `ACCENTED` a `:14`).
- **I puntini «…».** La battuta di Artegal ne ha tre (`fili.md:87`): sono un carattere solo, che non sta in `ACCENTED` ed è quindi un errore per `qa.py`. Nel `.po` vanno i tre punti «...», come fanno le altre bozze.

Proposta per la strofa, in rima, senza È e senza la febbre (M2):

> EN «He lives! In Cove he lies, by his wounds laid low, / yet home to his Dove he'll come, this I know.»
> IT «Vive! A Cove giace, dal dolore piegato, / ma un mattino alla sua Colomba sarà ridato.»

Il «sarà tornato» della bozza è un futuro anteriore senza un dopo a cui riferirsi; «sarà ridato» rima e richiama il «Thou hast given me back my song» che segue.

### L9 — Il canto del bardo fuori glossario (lieve)

**Dove.** `motore.md:351-353` e `PROGETTO_F6.md:426-428`: «la città d'Onore», «La Runa d'Onore»; «Giunti a Trinsic, / … / l'Avatar sorrise.»

**Perché.**

1. **Il glossario.** Vuole «Runa della X» (`traduzione/glossario.md:73`), e la traduzione dice sempre «Città dell'Onore» (`traduzione/dialoghi.po:20018`, `20193`); «d'Onore» non compare mai.
2. **La grammatica.** «Giunti» è plurale e si riferisce alla compagnia, mentre il soggetto della frase è l'Avatar, al singolare. Il singolare «Giunto» fisserebbe però il genere (`glossario.md:11-12`).

I modelli sono testo nostro, che il cronista ripeterà centinaia di volte: conviene sistemarli subito.

**Correzione**, con righe di al più 17 caratteri: «Ecco Trinsic, / Città dell'Onore: / l'Avatar sorride.» e «All'Avatar ora / sorride la Runa / dell'Onore.» Regola per i modelli: i nomi del glossario non si accorciano; se non entrano in una riga, si spezza il verso.

### L10 — Ritocchi alle battute di Matt e delle rune (lieve)

| Dove | Oggi | Perché | Proposta |
|---|---|---|---|
| `missioni.md:1390` (Tiberius) | «Ha perso l'udito da ragazzo.» | Origin dice «as a child» (`src/converse/A015_Anya.u6s:48`), e le altre voci dicono «da bambino» (`missioni.md:1356`, `1396`, `1693`) | «Ha perso l'udito da bambino.» |
| `missioni.md:1359` (Anya) | «I clienti lo guardano strano.» | «strano» usato come avverbio è parlato di oggi, fuori dal registro «appena arcaico» (`glossario.md:10`) | «I clienti lo guardano stupiti.» |
| `missioni.md:1525`; `PROGETTO_F6.md:258` (Whitsaber) | «Avete finito ciò che dovevate farne, Avatar?» | il costrutto è contorto | «Avete finito di servirvene, Avatar?» |
| `missioni.md:1847` (indizio) | «Una madre e una moglie vorrà ringraziarvi.» | due soggetti con il verbo al singolare | «Una moglie e madre vorrà ringraziarvi.» |
| `missioni.md:1380` (Anya) | «E mettete via l'oro. Questa no.» | «Questa no» non si capisce che cosa voglia dire | «E mettete via l'oro: questa non si paga.» |

---

## 6. Regole di Nuvie o di ScummVM date per vere nell'originale

### M1 — Le «fasce del gioco» sono della nostra barra (medio)

**Dove.** `PROGETTO_F6.md:324`: «Le fasce sono quelle del gioco, 0-19, 20-39, 40-59, 60-79, 80-99». `reazioni.md:156-168` le ricava da `N:gui/widgets/karma_bar.cpp:37-39` e `:77-80`.

**Perché.** `karma_bar.cpp` è un file nuovo della nostra patch (`tools/scummvm-it.patch:2696-2700`, «new file mode»; le fasce da 20 punti stanno a `karma_bar.cpp:36-38`). Né Nuvie né l'originale conoscono quelle cinque fasce. Nei listati di Origin le soglie del karma sono solo **40** (22 volte: gli altari, i guaritori, per esempio `src/converse/B094_Compassion.u6s:10`, `src/converse/A081_Tobatha.u6s:190`) e **80** (10 volte). Il 30 compare tre volte, ma solo come divisore nelle statue (`B090_Mondain.u6s:106`). Il nome della soglia di 20 non cambia nulla nelle battute, ma il progetto la presenta come regola del gioco, e nell'originale nessuno la vede.

**Correzione.** Nel testo: «Origin usa le soglie 40 e 80; la soglia di 20 di Geoffrey e Chuckles è una nostra scelta, presa dalla barra del karma di ScummVM, e nell'originale non corrisponde a nulla di visibile». Va detto anche in `reazioni.md:156-168` e nella D14. La soglia può restare: va solo chiamata per quello che è.

### L11 — Il fuoco fatuo nell'originale (lieve)

**Dove.** `reazioni.md:462-463`, R26: il bit 0 del byte 201 «è fisso… i suoi bit restano».

**Perché.** È vero in ScummVM. Per l'originale la stessa F6 dice «Nell'originale non è provato» (`fili.md:264`), e il dubbio è aperto in `mappa/ricerca/revisione.md:236-237`. Se nell'originale lo slot 201 si azzera, R26 non esce mai, oppure esce in modo incoerente.

**Correzione.** La riga va aggiunta al §4.2 di `PROGETTO_F6.md`.

### L12 — «Il karma si ferma a 99» (lieve)

**Dove.** `PROGETTO_F6.md:110`, fonte `N:core/player.cpp:241-243`.

**Perché.** È la regola di Nuvie. Nell'originale il tetto non è provato: il karma è un byte a 0x1bf9 (`PROGETTO_F6.md:119`). Nessuna battuta lo dice, quindi conta solo per il conto dei punti.

**Correzione.** Scrivere «in Nuvie» oppure provarlo. Basta una riga.

---

## 7. Controllato senza trovare difetti

- **Parole chiave.** Tutte le chiavi nuove hanno al più quattro lettere, prima le italiane e poi le inglesi (`glossario.md:45-48`). Le ho confrontate con le chiavi italiane di ciascun personaggio, lette dal `.po`, e non ho trovato collisioni:
  - Tiberius «udit,sord,sent,orec,matt» contro «guar,feri,cura…», «si», «no»;
  - Kenneth contro «mant», «mu», «aria,bamb…»;
  - Ariana «pap,padr,matt» e «rest,ripo,rend,retu» contro «run,rune»;
  - Whitsaber «rest,ripo,rend,retu» contro «runa,rune» e «mapp…casa»;
  - Artegal «laze,colo,dove»;
  - Sasha «arte,laze»;
  - il Fabbricante «cont,pass,dili,prin» contro «manu,merc,comp»: la ricerca evita giustamente «cata», `fili.md:112`;
  - Penumbra «kari,sore,sist»;
  - Sylaina «teso,trea».

  Le reazioni non aggiungono chiavi.
- **Oggetti.** Le rune si prendono dal portatore restituito da `OBJINPARTY`, con il controllo `HASOBJ` dopo il `GIVE` (`missioni.md:1176-1182`, `1303-1309`). Torta e rune riprestate vanno all'Avatar, dopo il controllo del peso con `CANCARRY` (`missioni.md:908-912`, `1199-1203`, `1328-1332`). Nessuna bozza prende un oggetto all'Avatar al posto di chi lo porta.
- **Oro.** Lo paga l'Avatar nel dono a Sylaina (`fili.md:165`) e nell'obolo (`A047_Heftimus.u6s:25`). Nella resurrezione corretta lo paga chi porta il corpo (`PROGETTO_F6.md:453`), coerente con la colletta di Origin (`src/converse/A026_Tiberius.u6s:331-385`).
- **Registro.** Tutte le battute italiane delle missioni e delle reazioni usano il «voi», anche quelle di Ariana e dei compagni, che in inglese dicono «you» (`glossario.md:7-9`). Non ho trovato aggettivi né participi che fissino il genere dell'Avatar. Gli «amico mio» di Shamino ripetono una scelta già fatta nella traduzione (`traduzione/dialoghi.po:166-167`). I passi del catalogo e il diario usano il «tu», come quelli esistenti («ti ha ringraziato», «ti ha accolto» stanno già in `catalogo.json`).
- **Fedeltà verificata.** Tengono, contro i listati:
  - le lezioni delle tre statue portate al Fabbricante (`B090_Mondain.u6s:35-55`, `B091_Minax.u6s:34-52`, `B092_Exodus.u6s:34-50`);
  - il «noble one» dei gargoyle (`B074_Healer.u6s:34`, `B075_Weaponsmith.u6s:21`);
  - Sylaina che chiama Nathaniel «scoundrel» (`B048_Sylaina.u6s:37`);
  - le lanterne e la sala da pranzo di Marta (`A083_Gideon.u6s:84-86`);
  - il gancio di Yorl (`A086_Yorl.u6s:115-119`);
  - Trenton che cercava i gargoyle (`A089_Marney.u6s:138-142`);
  - Conor che non si crede il più umile (`A094_Conor.u6s:57`);
  - Beyvin sepolto con la runa (`mod/converse/A041_Penumbra.u6s:46-56`, `68`);
  - 'Pietre' fra apici (`dialoghi.po:434`);
  - «Compendio» (`glossario.md:31`).
- **Altri spoiler.** Le reazioni escono solo dopo l'impresa, e i traguardi di Matt sono segreti.

---

## 8. Che cosa toccare, in ordine

| Passo | Rilievi | File |
|---|---|---|
| prima di F6.1 | L4, L5, L10, M4 | `missioni.md` (bozze e Appendici B e C), `PROGETTO_F6.md:258` |
| prima di F6.2 | G2, G3, L1, L2, L7, L8, M1, M6 | `reazioni.md` §3, §4.2, §5; `PROGETTO_F6.md:306`, `324`, `326`, D14 |
| prima di F6.3 | G4, M5 (R15 è del lotto R1), L3, L11 | `reazioni.md` §5, §12; `PROGETTO_F6.md` §4.2 |
| prima di F6.4 | G1, M2, M3, L6 e la nota sugli indizi di Manrel | `fili.md` §4.1, §4.3, §4.5, §9; `motore.md` §3.2; `PROGETTO_F6.md:352`, `390`, `398`, `805`, `839` |
| prima di F6.7 | L9 | `motore.md` §2.5; `PROGETTO_F6.md:426-428` |
| quando capita | L12 | `PROGETTO_F6.md:110` |
