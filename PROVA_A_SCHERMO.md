# Prova a schermo

Il gioco, il cronista e il sito sono stati provati su questa macchina solo senza finestra. Questa è la
lista di ciò che resta da guardare con gli occhi; basta mezz'ora. Per ogni punto che non torna, annota
che cosa hai visto (Alt+S salva una schermata, che finisce nell'Archivio del sito).

    ./avvia.sh              # il sito su http://127.0.0.1:8090/, il browser e il gioco col cronista

## 1. Avvio e scene

- [ ] Il menu principale è in italiano, con le lettere gotiche; R riprende il viaggio.
- [ ] L'introduzione scorre in italiano, con le accentate (à è é ì ò ù) disegnate bene.
- [ ] La creazione del personaggio: i pulsanti, le domande della zingara, le virgolette al posto giusto,
      il congedo col nome del personaggio.
- [ ] «Trasferisci un eroe» con una partita **vera** di Ultima IV (anche fatta con ScummVM) o di Ultima V: nome, sesso, classe
      e numeri della prima colonna sono quelli della vecchia partita. (Provato solo con salvataggi finti.)

## 2. Salvataggi

- [ ] Nella finestra Carica il primo posto si chiama «Salvataggio Originale» e si carica.
- [ ] Nella finestra Salva quel posto non ha Salva né Elimina; un salvataggio rapido sopra risponde
      «Autorizzazione di scrittura negata (Salvataggio Originale)».
- [ ] Un salvataggio normale in un altro posto si fa e si ricarica.

## 3. Interfaccia

- [ ] La scheda del personaggio (FOR/DES/INT, Magia, Salute, Liv/Esp), i modi di combattimento
      nell'inventario e l'intestazione dei cerchi nel libro di magia sono in italiano e non tronchi.
      Le note del Manuale su questi punti sono scritte dai cataloghi, non dallo schermo: se qualcosa
      è diverso, va corretto il Manuale (o la traduzione).
- [ ] I verbi nella pergamena («Guarda-», «Usa-», «Parla-»…) e «Vento:» sono in italiano.
- [ ] Shamino davanti a un sotterraneo dice «Questo è il sotterraneo di Despise.» (corretto oggi:
      prima diceva «il dungeon Despise»).
- [ ] Il menu di gioco (Esc): Comodità, Opzioni di gioco, l'aiuto dei tasti (H).
- [ ] In un dialogo, se la pergamena finisce con la freccia in giù, il primo tasto la chiude e non si scrive:
      è la pausa di pagina, come nell'originale (chiarito nella F6.8, `mappa/studio/COMODITA.md`, «Il primo
      tasto dopo il saluto»). Senza freccia, il primo tasto si scrive.
- [ ] Con Kenneth (Britain), «composizione» porta alla risposta sull'arte dei bardi e «compassione» a quella
      sulla runa (corretto il 1/12/2026).

## 4. Suono

- [ ] La musica parte e cambia fra menu, gioco e sotterranei.
- [ ] Uno strumento (il flauto di Pan di Iolo, il clavicembalo di Lord British) suona con i tasti 0-9
      e smette con un altro tasto.

## 5. Comodità

- [ ] W apre la carta di Britannia; J apre il diario; la sfera di cristallo fa scegliere il punto.
- [ ] Al bivacco il bardo canta la strofa (dopo almeno un'impresa nel Diario).
- [ ] I traguardi nuovi scattano da soli: per esempio «Il menu dei bari» (a Iolo tre volte «spam», poi «humbug»).

## 6. Le aggiunte di dicembre 2026

- [ ] Carta W: una pietra lunare dissotterrata e lasciata lontano dal suo santuario compare come punto magenta;
      con le lune accese, la pietra a cui portano ora i portali blu come punto blu.
- [ ] Diario J: in fondo, dopo le missioni aperte, «ULTIMO CANTO» con la strofa del bardo dell'ultimo bivacco.
- [ ] Libro di magia: scegliendo un incantesimo a 0 il gioco dice quali reagenti mancano, senza perdere il turno;
      i reagenti dei compagni accanto contano.
- [ ] Bivacco con la dispensa sicura: «… mangia una porzione di … dallo zaino di Dupre».
- [ ] Un clic sul ritratto dell'Avatar o sulla barra del karma: «Il vostro karma: …».
- [ ] Chiudere la finestra (o Ctrl+Q) durante l'introduzione o la scena della zingara: il gioco esce subito.
- [ ] Reazioni nuove, se la partita ci arriva: dopo che Mariah ha letto la profezia, Lord British, Nystul, Geoffrey,
      Iolo, Shamino e Dupre ne parlano una volta; Valkadesh nota Beh Lem in compagnia.
- [ ] Nel sito: Diario a capitoli con la strofa del bardo, «Quasi fatti», voci di taverna; Virtù (i due cerchi);
      Biblioteca (i testi letti in gioco compaiono qui); sulla Mappa «Vicini» e il velo della notte.

## 7. Sito e cronista

- [ ] Sulla Mappa del sito c'è la carta a ogni ingrandimento (le tessere vengono dal repository) e la posizione
      segue la compagnia.
- [ ] Il Diario racconta ciò che fai: un dialogo, un oggetto preso, un bivacco.
- [ ] Scendendo in un sotterraneo di corsa (fogne del castello, Despise) il Diario dice quale, e il
      traguardo del sotterraneo scatta: è la correzione della F6.9.
- [ ] Statistiche, Traguardi, Personaggi e Archivio (le schermate di Alt+S, i salvataggi) si riempiono.
- [ ] Il Manuale: il libro «La ScummVM italiana» e «Botteghe» si leggono.

## 8. Il leggio sul telefono

Provato in Chromium alle misure di un telefono e di un tablet, e attraverso la rete solo da questo computer: con un telefono
vero mai. Serve un telefono (o un tablet) sulla stessa rete di casa.

    ./avvia.sh --rete       # come ./avvia.sh, e in più il codice QR nel terminale

- [ ] Il terminale mostra il codice QR intero, l'indirizzo e la chiave, e avverte che il collegamento è in chiaro.
- [ ] La fotocamera del telefono legge il codice e apre il Leggio; nell'indirizzo la chiave non c'è più. Se il codice non si
      legge (temi del terminale, caratteri con le righe staccate), si entra scrivendo indirizzo e chiave.
- [ ] Se non si collega: è il firewall? Annotare che cosa dice il telefono.
- [ ] Muovendo la compagnia, la carta del telefono la segue entro due o tre secondi; l'ora, il cielo e i punti vita cambiano.
- [ ] Parlando con qualcuno il telefono passa da solo a «Parole», col ritratto e le parole mai chieste; chiusa la
      conversazione torna dov'era. Se hai appena toccato lo schermo non si sposta.
- [ ] Un traguardo o un passo nuovo compare in alto sul telefono, e nella voce «Novità».
- [ ] I pannelli si scorrono di lato col pollice e in su e in giù; i pulsanti si prendono bene; si legge a un metro di distanza,
      anche con «Più grande» e «A lume di candela».
- [ ] **Lo schermo resta acceso** per dieci minuti senza toccarlo, dopo averlo toccato una volta? Annotare telefono e browser:
      su Android con Chrome dovrebbe, su iPhone no (la pagina lo dice).
- [ ] Girando il telefono, la carta e la compagnia vanno a sinistra e i pannelli a destra.
- [ ] Un secondo dispositivo entra con lo stesso codice, e tutti e due si aggiornano.
- [ ] Chiusi il gioco e `avvia.sh` (Ctrl+C), il telefono dice che il computer non risponde. Al nuovo avvio il telefono di prima
      vuole la chiave nuova.
- [ ] Lo stesso chiudendo la finestra del terminale con la X: il telefono dice che il computer non risponde, e un nuovo
      `./avvia.sh --rete` parte senza dire che la porta è occupata.

## 9. Il gioco, dicembre 2026 (carta, diario, salvataggi, gamepad)

- [ ] Dopo aver giocato con `./gioca.sh`, salvare, chiudere e riprendere: la pergamena dice «L'ultima volta…» con il posto e i
      fatti giusti. (Provato in una partita di pochi minuti, mai in una lunga.)
- [ ] W, e di nuovo W in una città: i nomi si leggono, le botteghe sono al loro posto, nessuna stanza segreta scoperta.
- [ ] Parlare con qualcuno e premere Tab: le parole da chiedere e quelle già chieste. Poi J, parti «Colloquio» e «Parole».
- [ ] Le stesse cose col mouse: un libro aperto con un clic resta aperto; nel foglio di Tab un clic su una parola la chiede.
- [ ] F11, qualche passo, F12: si torna indietro. S: il nome proposto è quello del posto.
- [ ] **Un gamepad vero** (provato solo uno finto): la croce cammina, X usa, Y parla, il dorsale sinistro guarda, il grilletto
      destro comincia e finisce il combattimento, Start apre il menu. Annotare il modello.
- [ ] Avvio a schermo intero e ritorno alla finestra con Alt+Invio: la finestra ha la misura di prima.

## Poi

    tools/collauda.sh     # tutti i collaudi, banco del cronista compreso (153 prove): deve dire «tutto ok»
