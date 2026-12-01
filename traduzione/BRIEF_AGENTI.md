# Brief per la traduzione dei dialoghi di Ultima VI

Traduci in italiano i dialoghi degli NPC del tuo lotto. Il lavoro finisce in un
gioco vero, che gira in ScummVM: ogni regola
qui sotto viene da un collaudo e rompe qualcosa se non la rispetti.

## Cosa leggere prima di cominciare

1. `traduzione/glossario.md`: registro, nomi, virtù, regole per le parole chiave.
2. `traduzione/oggetti.po`: i nomi italiani degli oggetti. Quando un NPC nomina
   un oggetto, usa lo stesso nome (senza l'articolo, se la frase non lo vuole).
3. L'esempio già tradotto: le voci `A005_Lord_British` e `A007_Geoffrey` in
   `traduzione/dialoghi.po`. È il tono da seguire.
4. Per ogni NPC del lotto, il listato `src/converse/<ID>.u6s`: mostra l'ordine
   delle battute, le parole chiave a cui rispondono (`KEYWORDS`), le pause
   (`WAIT`) e la logica. Serve a capire il contesto: le battute di un NPC sono
   spezzate in tanti pezzi e ogni pezzo deve legarsi al successivo.

## Cosa consegnare

Il file del tuo lotto, `traduzione/lotti/lotto_NN.po`, con **tutte** le `msgstr`
compilate. Non toccare nessun altro file. Non cambiare `msgctxt` né `msgid`.
Lascia vuote solo le voci che non contengono parole (solo `\n`, solo
punteggiatura) e i nomi propri di persona che restano uguali.

Controlla il tuo lavoro con:

    cd tools && python3 qa.py ../traduzione/lotti/lotto_NN.po

e correggi finché non ci sono **errori**. Gli avvisi vanno letti uno per uno:
correggi quelli fondati. Quando hai finito, rileggi le traduzioni una seconda
volta di seguito, NPC per NPC, come le leggerebbe il giocatore.

## Tipi di voce (dal `msgctxt`)

| msgctxt | Cos'è | Regole |
|---|---|---|
| `B011_Dr__Cat` | una battuta o un pezzo di battuta | vedi sotto |
| `...|nome` | nome dell'NPC (sotto il ritratto) | nomi di persona invariati (lascia vuoto); traduci i nomi descrittivi (*Healer* → *Guaritore*, *Snake_Charmer* → *Incantatore di serpenti*); `_` non è ammesso: usa lo spazio (*Dr_ Cat* → *Dr Cat*) |
| `...|aspetto` | descrizione vista con "Guarda" | frase nominale con articolo indeterminativo, minuscola: *"un uomo alto e di bell'aspetto."*; mantieni `\n` e `*` finali |
| `...|parole` | parole chiave a cui l'NPC risponde | vedi la sezione apposita |
| `...|tasti` | tasti ammessi come risposta | `yn` diventa `sny` |
| `...|tabella` | voce di una tabella (merci di un negozio, nomi) | vedi la sezione apposita |

## Battute

- **Registro**: l'NPC dà del **voi** al giocatore (*thou/thee/thy* e anche il
  *you* moderno). Lessico appena arcaico, mai caricaturale. I personaggi popolani,
  i pirati, i bambini, i gargoyle hanno ciascuno la loro voce: rendila.
- **Genere dell'Avatar**: può essere uomo o donna. Evita aggettivi e participi
  riferiti all'Avatar che ne fissino il genere; riformula (*"siete il benvenuto"*
  → *"vi do il benvenuto"*). `$G` produce *milord/milady*.
- **Segnaposto**: `$P` nome del giocatore, `$G` titolo, `$N` nome dell'NPC,
  `$Y` `$Z` `$0`..`$9` testi, `#0`..`#9` numeri. Vanno mantenuti tutti, lo
  stesso numero di volte. `$T` (mattina/sera) resta in inglese in ScummVM: se
  puoi, riformula senza. Un `` ` `` davanti a un segnaposto mette la maiuscola
  al valore: mantienilo.
- **Plurali legati ai numeri**: dopo `#n`, `/x` compare solo al singolare e `\x`
  solo al plurale: *"#1 monet/a\e d'oro"*. Nel testo del `.po` il backslash è
  scritto `\\`.
- **Struttura**: mantieni esattamente gli a capo (`\n`), gli spazi e gli
  asterischi **all'inizio e alla fine** di ogni voce (il QA lo verifica). `*` fa
  attendere un tasto: tienili nello stesso numero. Le virgolette `"` delimitano
  il parlato: tienile come nell'originale.
- **Pezzi spezzati**: se una frase inglese è divisa in due voci consecutive
  (lo vedi nel listato: `TEXT`, `WAIT`, `TEXT`), la traduzione deve spezzarsi
  nello stesso punto in modo che le due metà, lette di seguito, siano una frase
  italiana corretta.
- **`@parola`**: evidenzia una parola chiave che il giocatore può chiedere. La
  parola italiana evidenziata deve **cominciare con una delle parole chiave**
  dello stesso NPC (se evidenzi *@santuari*, tra le chiavi ci dev'essere
  `sant`). Scegli la parola italiana e la chiave insieme.
- **Stesso testo in più NPC**: ogni NPC è un contesto separato; se la stessa
  frase ricorre, traducila allo stesso modo.
- **Refusi e incoerenze dell'originale**: correggili in silenzio nella
  traduzione. Se correggi un difetto che cambia la struttura (virgolette
  mancanti, un pezzo che manca), aggiungi alla voce la riga `#, u6-fix`.

## Parole chiave (`|parole`)

- Il gioco taglia ciò che scrive il giocatore **alla lunghezza di ogni chiave** (di
  solito 4 lettere) e confronta senza badare alle maiuscole; vince la prima chiave
  che torna, nell'ordine del listato.
- Scrivi **prima le chiavi italiane, poi tutte quelle inglesi originali**,
  separate da virgole, senza spazi: `name` → `nome,name`; `job` →
  `lavo,mest,job`; `bye` → `addi,arri,ciao,bye`; `join` → `unis,segu,join`;
  `leave` → `lasc,vatt,leave`; `buy` → `comp,buy`; `sell` → `vend,sell`.
- Solo lettere minuscole non accentate e cifre (il giocatore non può digitare
  accenti): *virtù* → `virt`.
- Scegli chiavi di 4 lettere che il giocatore italiano scriverebbe davvero, e
  aggiungi i sinonimi ovvi. Attenzione alle collisioni: due argomenti diversi
  dello stesso NPC non devono avere chiavi che iniziano uguali (vince il primo).
- `*` (qualsiasi risposta) resta `*`. Una chiave a una lettera (`y`, `n`)
  diventa `s,y` e `n`.

## Tabelle (`|tabella`)

Sono le merci di un negozio o altri elenchi. La stessa voce viene **stampata**
nelle frasi e **confrontata sulle prime 4 lettere** con ciò che scrive il
giocatore per comprare: scegli nomi italiani con le prime 4 lettere diverse fra
loro nella stessa tabella e senza accenti nelle prime 4 lettere. Maiuscola
iniziale come l'originale. Controlla nel listato come vengono usate: se una
battuta aggiunge una `s` inglese dopo la voce (*"`$0s cost..."*), riformula la
battuta perché funzioni con il nome italiano invariato (*"Il prezzo di $0..."*).

## Caratteri

- Lettere accentate disponibili: **à è é ì ò ù**. Nessun'altra lettera non
  ASCII. **Non esiste la È maiuscola**: riformula (*"Egli è..."*, *"Questo è..."*)
  o, solo se inevitabile, scrivi `E'`.
- Vietati nel testo: `[ ] _ { | =` (nel font sono diventati lettere
  accentate) e `% ^ &` (comandi del motore originale). Niente virgolette tipografiche,
  trattini lunghi o puntini di sospensione come carattere unico: usa `"`, `-`,
  `...`.

## Nomi

Segui il glossario. In breve: nomi di persona e di città invariati (*Britain,
Yew, Minoc, Trinsic, Jhelom, Moonglow, Skara Brae, New Magincia, Cove, Paws,
Serpent's Hold, Buccaneer's Den, Empath Abbey, Lycaeum, Hythloth*); titoli
tradotti (*Capitano, Sindaco, Studioso, Imperatore*; *Lord, Lady, Sir*
restano); nomi descrittivi tradotti (*Hall of Knowledge* → *Sala della
Conoscenza*, *Blue Boar Tavern* → *Taverna del Cinghiale Blu*). Mantra
(*AHM, MU...*), sillabe degli incantesimi (*An Nox, Vas Flam...*) e parole in
lingua gargoyle restano invariati.
