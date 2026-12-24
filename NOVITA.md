# Novità

Che cosa cambia da una versione all'altra, per chi gioca. Il numero della versione in uso è nel file
[`VERSIONE`](VERSIONE); il sito lo mostra in fondo alle pagine e la build lo scrive in `build/ul6/U6IT.VER`. Le
versioni seguono lo schema `MAGGIORE.MINORE.CORREZIONE`: si alza la correzione per i soli rimedi, la minore per le
aggiunte, la maggiore quando cambia la base (per esempio una ScummVM nuova, con salvataggi da riprovare).

Dopo un aggiornamento basta un comando, che rifà soltanto ciò che serve (README, «Dopo un aggiornamento»):

```bash
tools/aggiorna.sh --pull
```

## Verso la 1.0

La 1.0 è la prima versione da consigliare a chiunque. Esce quando sono vere tutte queste cose:

1. la prova a schermo è fatta da una persona e ogni punto di [`PROVA_A_SCHERMO.md`](PROVA_A_SCHERMO.md) è spuntato,
   o ha la sua correzione;
2. `tools/collauda.sh` intero dice «tutto ok» sulla macchina di chi pubblica, e la CI di GitHub è verde sullo stesso
   commit;
3. `tools/prepara.sh` ha preparato tutto su una Debian 13 pulita, dal clone al primo avvio (provato il 24 dicembre 2026
   con la 0.11.1: si arriva in gioco e il sito risponde);
4. una partita salvata con la 0.10 si carica nella 1.0, e la cronaca della partita resta intera (provato lo stesso giorno
   con la 0.11.0, sia aggiornando con `tools/aggiorna.sh --pull` sia portando la partita su un'altra installazione con
   `tools/partita.py`; si ripete sulla 1.0);
5. i numeri di questo file, del README e di `VERSIONE` dicono la stessa cosa (lo controlla `tools/versione.py
   --controlla`, dentro i collaudi);
6. la release su GitHub ha la patch di ScummVM di quella versione e `SHA256SUMS`, e la vecchia v0.9 è segnata come
   superata (la v0.9 lo è dal 24 dicembre 2026).

Dopo la 1.0: una 1.1 quando una partita sarà stata giocata dall'inizio alla fine; una 2.0 con il passaggio a una
ScummVM più recente (la 2026.x, che sa usare anche SDL3).

## Nella prossima versione

- **«Trasferisci un eroe» funziona**: la voce del menu principale porta in Ultima VI l'eroe di una partita di Ultima IV o di
  Ultima V, come nel gioco del 1990. Trova da sola i salvataggi di Ultima IV fatti con ScummVM; per gli altri si sceglie il
  file, `PARTY.SAV` o `SAVED.GAM`. Una pergamena mette a confronto l'eroe di prima e quello di Ultima VI, a cui si possono
  cambiare nome, sesso e ritratto; poi la partita comincia, senza le domande della zingara. Le regole sono quelle
  dell'originale, che ScummVM non aveva mai ripreso. Provato con salvataggi costruiti apposta: chi ha una partita vera di
  Ultima IV o V ci dica com'è andata.
- **«Ranger» è «ramingo»**: nel Manuale e negli Annali del sito, anche fra le «Voci su di voi», e nel traguardo che ora si
  chiama «La guida del ramingo». Chi l'ha già preso lo conserva.
- Tradotti anche la classe «Ranger», che si legge trasferendo un eroe, e i nomi dei dischetti («Program», «Conversation»…) nel
  catalogo dei testi dell'eseguibile originale: questi la ScummVM non li mostra, servono a non lasciare voci vuote.

## 0.11.1 — l'installazione da zero (dicembre 2026)

Una correzione per chi installa il progetto adesso. Chi lo ha già installato non deve fare niente: il gioco, il sito e la
partita sono gli stessi della 0.11.0.

**Per installare e aggiornare**

- Nell'elenco dei pacchetti da installare mancava `libsdl2-2.0-0`. Su una Debian appena installata `tools/prepara.sh` si
  fermava alla compilazione di ScummVM, dopo averne scaricato i sorgenti. Ora il pacchetto è nell'elenco del README, e lo
  script controlla le librerie prima di scaricare: se ne manca una, lo dice subito.
- L'installazione è stata provata per intero su una Debian 13 pulita, e così il passaggio di una partita dalla 0.10 alla
  0.11: i salvataggi si caricano e la cronaca resta intera.

## 0.11.0 — onda 4 (dicembre 2026)

La versione della profondità: la storia si racconta, il mondo vi risponde anche nella seconda metà del viaggio, e
trovare la strada non è più un'impresa a sé.

**Nel gioco**

- **La carta vi dice dove siete.** W mostra i nomi delle città e una freccina d'oro su di voi; un altro W apre la
  pianta del luogo, con le porte e le insegne delle botteghe. I segreti restano segreti.
- **«L'ultima volta…»** Quando riprendete una partita, la pergamena vi ricorda dove eravate, che cosa avevate fatto e
  che cosa vi aspetta.
- **Il diario ricorda che cosa vi hanno detto.** Il tasto J ha i capitoli della storia, l'ultima conversazione e, per
  ogni personaggio, le parole già chieste e quelle da chiedere. Mentre parlate con qualcuno, Tab mostra le sue, e un clic su una
  parola la chiede.
- **Libri e diario su un foglio largo**, a due colonne (tre sullo schermo largo), invece che a pezzetti nella
  pergamena.
- **I compagni parlano dei loro santuari.** Dopo che avete meditato al santuario della loro virtù, anche Mariah,
  Geoffrey, Jaana, Julia e Katrina hanno qualcosa da dirvi, come già Iolo, Dupre e Shamino. In più, quattro reazioni
  nuove di Nystul, Shamino, Dupre e Iolo davanti alle meraviglie della seconda metà del viaggio.
- **Salvare è più comodo.** Il gioco propone un nome, come «Britain, 4 lug 8:42»; F11 salva subito e F12 ricarica.
- **I comandi si presentano**: passate il mouse su un'icona e ne leggete il nome e il tasto.
- **Chi sta male si vede**: «V» accanto a chi è avvelenato, «!» accanto a chi ha meno di dieci punti vita, oltre al
  colore.
- **Si gioca anche col gamepad**: la croce cammina, i pulsanti danno i comandi più usati.
- Tutte le aggiunte si spengono dalle Comodità, e la modalità purista le toglie. Il gamepad resta: è solo un altro
  modo di dare i comandi.
- **Corretto**: tornando dallo schermo intero la finestra diventava piccola; «Pixel non quadrati» nelle Opzioni video
  non faceva nulla; uno spazio battuto prima di una parola confondeva chi vi rispondeva; scrivendo in fretta, con più
  pagine ancora da voltare, si perdevano le prime lettere; punti e virgolette finivano da soli a capo.

**Nel compagno di viaggio**

- **La storia in nove capitoli.** Il Diario racconta la trama principale dal ritorno al Codex: ogni capitolo si apre
  con una frase del gioco e dice la strada che avete preso voi. Quelli che mancano restano coperti, secondo il livello
  di spoiler. Li trovate anche nel diario del gioco, e il bardo li canta.
- **«Come ci arrivo».** La Mappa vi disegna la strada fino a un luogo, una bottega o una persona che conoscete, e ve la
  racconta tappa per tappa: porte, scale, ponti, e quando serve una barca. Le porte chiuse e i passaggi segreti restano
  segreti finché non li avete trovati.
- **La guida del pellegrino.** Una pagina nuova per il primo giorno a Britannia, senza svelare niente: i comandi, la
  vostra stanza, l'uscita dal castello, le botteghe, il riposo. E «Quando vi perdete»: una domanda, poi un indizio, poi
  la strada; vi fermate al gradino che vi basta.
- **Porte e insegne.** Ingrandendo la Mappa si vedono le porte d'ingresso, i nomi delle botteghe con l'orario e quelli
  delle stanze. Quello che avete già preso sparisce, anche da dentro casse e borse, e al suo posto si vede
  il pavimento: vale per ciò che raccogliete da questa versione in poi.
- **Il telefono accanto al gioco.** Il Leggio è una pagina da tenere aperta sul telefono o sul tablet mentre giocate:
  la carta intorno a voi, l'ora e le lune, i punti vita, che cosa fare, chi è vicino, le parole da chiedere a chi vi
  parla. Si apre con `./avvia.sh --rete` e il codice che compare nel terminale; dal telefono si legge soltanto, e i
  vostri appunti non escono. Il collegamento è in chiaro: usatelo sulla rete di casa vostra. Senza `--rete` il sito
  risponde solo dal vostro computer, come sempre.
- **Che ne è stato di Britannia: quattordici schede nuove.** Chi era con voi davanti al Codex, le due lenti, Mariah, la
  giustizia di Yew, le gilde, i ciclopi di Stonegate e altre storie. Il finale dei due re cambia secondo come ci siete
  arrivati.
- **La Cronologia di Britannia**, un libro nuovo nella Biblioteca: le ere del mondo raccontate dai libri che avete
  letto e da chi se le ricorda ancora, con le note sugli altri Ultima a parte. E **cinque collezioni da completare**.
- **Il cerchio dei gargoyle dice perché**: ogni virtù cita il Libro dei Cerchi, e accanto a ciò che avete fatto c'è la
  battuta di chi quel principio lo vive.
- Undici traguardi nuovi: ora sono 436.

## 0.10.0 — onda 3 (dicembre 2026)

La prima versione con un numero dopo la 0.9. Corregge ciò in cui inciampa chi gioca davvero (la prova sul campo
del 22/12: 66 minuti di partita con un eroe nuovo) e dà alla piattaforma versioni e aggiornamenti guidati.

**Nel gioco**

- «Riprendi il viaggio» riprende davvero: propone l'ultimo salvataggio fatto o caricato, col suo nome, il giorno e
  l'ora. «Scegli...» apre l'elenco degli altri, «Originale» riparte dal Salvataggio Originale, dove prima si finiva
  ogni volta che si riapriva il gioco.
- Alle domande del Compendio la prima lettera della risposta non si perde più.
- Nel libro di magia Invio lancia l'incantesimo, come dice il Manuale, anche con Bloc Num o Bloc Maiusc accesi, e
  Spazio non chiude più il libro. Se il libro è chiuso nello zaino, il gioco dice di metterlo in mano. Di un
  incantesimo che nel libro non c'è non si leggono più i reagenti.
- Lo schermo 4:3 dell'originale ha le proporzioni vere e i pixel nitidi, in finestra e a schermo intero, e le Opzioni
  video scelte nel gioco restano. Se OpenGL non parte, il gioco riprova da solo senza.
- Due Comodità nuove, che la modalità purista spegne: lo **schermo largo** 16:9 (480×270, con la mappa di 20 caselle
  per 17), spento di serie, e una freccina sopra l'eroe in combattimento. La finestra delle Comodità ora è in due
  pagine e spiega ogni voce.
- I salvataggi e le impostazioni stanno in una cartella loro, `~/.local/share/ultima6-ita`, e non si mescolano più con
  quelli di un'altra ScummVM. Al primo avvio i salvataggi di prima vi si copiano, e restano anche dov'erano.
- Una parola scritta quando il personaggio ha già chiuso il dialogo non diventa più una fila di comandi. Dopo un
  incantesimo annullato, il primo «Guarda», «Parla» o «Usa» non va più perso.
- Alt+S salva la schermata anche durante un dialogo, nel diario J e nei menu. Alt o Maiusc da soli non voltano più
  pagina.
- Quando si parla di denaro e non passa una moneta, alla fine una riga dice quale compagno ha più oro dell'Avatar.
- L'«ultimo canto» del diario J non resta più dopo un caricamento.
- Nei testi: l'articolo davanti ai mostri, la virgola nei pesi, le maiuscole a inizio riga, qualche battuta corretta;
  Spiritwood è diventata il «Bosco degli Spiriti».

**Nel compagno di viaggio**

- Il sito e il diario si rivolgono a chi gioca sempre col «voi», come il gioco e i personaggi (il «tu» resta nelle
  citazioni).
- Tutti i traguardi hanno il loro livello di spoiler, e missioni e indizi si svelano a strati: con «Nessuno» il Diario,
  i Traguardi e le Virtù non raccontano più la seconda metà del gioco prima che ci si arrivi.
- Quattordici traguardi nuovi: ora sono 425.
- Quando si torna a un salvataggio vecchio, il Diario lo scrive e segna in grigio ciò che è successo nel tratto
  abbandonato, che non conta più per passi e traguardi. Se si ricarica quel tratto, tutto torna con la sua data.
- Un avviso nel sito quando si sblocca un traguardo o si compie un passo, a gioco acceso (si spegne nelle Preferenze).
- Nel Diario un passo ancora da fare, quando lo si svela, dice che cosa fare. Anche una cronaca lunghissima si apre in
  pochi secondi.
- Le uccisioni non aprono più missioni mai cominciate, e la pagina Virtù non conta i passi esclusi.
- L'epilogo racconta il mondo com'era al momento del finale, anche se dopo si carica un altro salvataggio.
- La testata dice sempre in che pagina si è, e sul telefono i nomi stanno sotto i pulsanti. I cerchi delle Virtù e le
  sagome dei Personaggi sono ridisegnati in pixel art, coi soli colori della tavolozza del gioco.
- Il numero della versione, in fondo alle pagine e nelle Preferenze.

**Per installare e aggiornare**

- `tools/prepara.sh`: l'installazione in un comando, dopo i pacchetti di sistema. Salta i passi già fatti e, se
  qualcosa manca, dice che cosa fare.
- `tools/aggiorna.sh`: dopo un `git pull` (o con `--pull`, che lo fa da sé) ricompila ScummVM solo se la patch è
  cambiata, poi rifà sempre il gioco tradotto e il sito. `gioca.sh` avvisa se ScummVM è stata compilata con una
  patch diversa da quella di oggi.
- `tools/partita.py`: la copia della propria partita in un archivio solo (cronaca, appunti, preferenze, ritratti,
  schermate, salvataggi, impostazioni del gioco), per tenerla da parte o portarla su un altro computer; `importa` non
  sovrascrive niente senza `--sostituisci`, e allora prima mette da parte la partita che c'era.
- Chi ha già una partita: al primo avvio il cronista rivede la cronaca, segna i tratti abbandonati e toglie i passi e i
  traguardi doppi. Le righe già scritte restano al «tu»: per riscriverle, a gioco chiuso,
  `python3 mappa/cronista.py --rivoce`, che prima ne fa una copia.
- La prima pagina scansionata del Compendio senza il bollino del sito da cui viene (il credito è nel README), e la
  licenza di Leaflet accanto alla libreria.
- Per chi traduce: `mappa/strumenti/fasi/` rimette a posto le citazioni nei dati del sito (missioni, indizi, reazioni)
  dopo un ritocco ai dialoghi. Vuole il gioco originale.
- Su GitHub: a ogni push e a ogni proposta girano da soli i collaudi che non vogliono il gioco originale, e ci sono i
  moduli per segnalare un errore di traduzione, un difetto o una proposta.

## Onde 1 e 2 (15-16 dicembre 2026, senza numero)

Pubblicate sul ramo dopo la 0.9, senza un numero proprio: chi ha clonato dopo il 16/12 le ha già.

**Onda 1, le correzioni** (15/12). Nel gioco: i nomi delle cose stampati senza tradurli per sbaglio (Peer non è più
«Sguardo lontano»), il vento da Est e da Sud che si perdeva al salvataggio, l'uscita dal menu iniziale, la barra del
karma diventata una Comodità, il libro di magia che conta anche i reagenti dei compagni; salvataggi e stato scritti in
modo da non restare a metà neppure a disco pieno. Nel compagno di viaggio: il cronista non perde l'ultimo stato
quando il gioco si chiude e non si confonde dopo un riavvio; la prima visita «Il primo viaggio», la Mappa che segue
la compagnia, la ricerca che non bada agli accenti, i Traguardi con filtri e collegamenti, l'avviso quando il cronista
tace; il karma che si disegnava in 21 secondi ora in meno di mezzo. Nei testi: errori e incoerenze dei dialoghi, il
Manuale d'uso e il Compendio; Mariah e Nystul, e le missioni che non arrivavano al 100%. Nella piattaforma: la build
che controlla di avere la copia giusta del gioco e non lascia mai il gioco a metà, i collaudi in un comando, le
tessere della Mappa nel repository.

**Onda 2, la profondità** (16/12). Il Diario racconta le strade diverse e le occasioni perdute, è diviso in capitoli
con sommario ed epigrafe del bardo, e ha «Quasi fatti», le missioni ferme, le parole mai chieste e le voci di
taverna (anche nel diario J del gioco). Il cammino delle virtù, con i cerchi di Britannia e dei gargoyle, e l'epilogo
«Che ne è stato di Britannia» in 19 schede, anche nella Cronaca stampabile. La Biblioteca con i 128 testi letti, il
taccuino dei mantra e delle parole gargoyle, il canzoniere. La Mappa viva: chi è vicino secondo le agende, il velo
della notte, la via dell'ultima sessione. Quindici reazioni nuove nella seconda metà del gioco (la profezia, la sacra
missione, i santuari, le catacombe, le lenti, le pietre lunari). Nel gioco: le pietre lunari sulla carta W, l'ultimo
canto nel diario J, i reagenti mancanti nel libro, di chi è il cibo al bivacco, l'uscita anche durante le scene, il
nome della fascia del karma.

## 0.9 — prima pubblicazione (15 dicembre 2026)

La traduzione completa (dialoghi dei 200 personaggi, oggetti, libri e cartelli, scene, interfaccia) per una
ScummVM 2.9.0 modificata, e il sito «Britannia, compagno di viaggio» che il cronista aggiorna mentre si gioca: Mappa,
Diario, missioni, 411 traguardi, Archivio delle schermate e dei salvataggi, Manuale e Compendio tradotti. La patch
allegata alla release v0.9 vale solo per quella versione: con i cataloghi di oggi serve quella del repository.
