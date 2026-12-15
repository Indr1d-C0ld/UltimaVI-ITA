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
- [ ] Nei titoli dell'introduzione restano in inglese le intestazioni («Program», «Conversation»…)?
      E la classe «Ranger»? Nel catalogo sono vuote: va deciso se tradurle.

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

## 6. Sito e cronista

- [ ] Sulla Mappa del sito c'è la carta a ogni ingrandimento (le tessere vengono dal repository) e la posizione
      segue la compagnia.
- [ ] Il Diario racconta ciò che fai: un dialogo, un oggetto preso, un bivacco.
- [ ] Scendendo in un sotterraneo di corsa (fogne del castello, Despise) il Diario dice quale, e il
      traguardo del sotterraneo scatta: è la correzione della F6.9.
- [ ] Statistiche, Traguardi, Personaggi e Archivio (le schermate di Alt+S, i salvataggi) si riempiono.
- [ ] Il Manuale: il libro «La ScummVM italiana» e «Botteghe» si leggono.

## Poi

    tools/collauda.sh     # tutti i collaudi, banco del cronista compreso (90 prove): deve dire «tutto ok»
