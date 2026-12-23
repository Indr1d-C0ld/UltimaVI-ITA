# Richieste aggiunte dall'utente durante lo studio (da integrare in PROGETTO_F5.md)

## Archivio delle schermate
Richiesta: "archivio, per salvare screens del gioco a comando e conservarle con annotazione,
rendendole catalogabili e cercabili e condivisibili".

Verifiche fatte sul codice:
- ScummVM salva le schermate con Alt+S in `screenshotpath` (backends/graphics/sdl/sdl-graphics.cpp:380,
  `SdlGraphicsManager::saveScreenshot`, nome `scummvm-<target>-NNNNN.png`); il percorso si imposta da riga
  di comando: `--screenshotpath=PATH` (verificato con `scummvm --help`). -> gioca.sh la punta a una cartella
  sorvegliata dal cronista.
- Il cronista gira insieme al gioco: vede il file nuovo, lo sposta in privato/schermate/, fa la miniatura
  (PIL), aggancia data reale, data e ora di gioco, luogo, livello e posizione dall'ultimo vivo.json,
  e registra la schermata in cronaca.sqlite (+ evento del diario "Schermata: <luogo>").
- Annotazioni, tag e ricerca: stesso sistema degli appunti (tipo "schermata", rif "schermata:ID").
- Condivisione: il sito e' privato. Proposta: link pubblico per singola schermata scelta dall'utente,
  con gettone casuale non indovinabile, revocabile (tabella condivisioni in appunti.sqlite, pagina pubblica
  minima fuori dalla Basic Auth che serve solo l'immagine e, se scelto, la didascalia); piu' "copia per il
  forum" (BBCode per phpBB della Loggia Nera) e scaricamento.

## Ritratti sostitutivi (opzionali, "sensibile")
- ScummVM: `PortraitU6::get_portrait_data` (engines/ultima/nuvie/portraits/portrait_u6.cpp:127) restituisce
  56x64 a 8 bit nella tavolozza del gioco (portrait.h:33-34). Aggancio: se l'opzione e' attiva e c'e' un file
  personale per quell'attore, usarlo al posto della voce LZW di PORTRAIT.A/B/Z.
- Portale: carica immagine -> anteprima gia' ridotta a 56x64 nella tavolozza U6 (conversione nel browser con
  canvas: ridimensionamento + colore piu' vicino o dithering) -> conferma. L'upload lo scrive www-data in
  privato/appunti/ritratti/; il cronista (l'utente che gioca) lo valida (PNG 56x64, apertura con O_NOFOLLOW) e lo copia
  in privato/ritratti/ da cui legge il gioco. Sempre facoltativo e reversibile (ripristina originale).
- Attenzione da dire all'utente: foto di persone reali restano private, mai condivise in automatico.

## Album dei personaggi (sezione "Personaggi")
- Figurine: ritratto originale (web/assets/u6/ritratti/NNN.png, 194 estratti), nome, descrizione (LOOK),
  mestiere, dove e quando trovarli (agende da personaggi.json), prima conversazione (data reale e di gioco,
  dall'evento 'incontro' del cronista), missioni collegate (catalogo), bit di dialogo scoperti, numero di
  conversazioni (quando ci sara' la telemetria), appunti collegati.
- Non ancora incontrati: sagoma grigia e "???" (livello di spoiler).
- Barre di completamento: totale, per citta', compagni storici, gargoyle, personaggi dei santuari, cameo.
- Collegamenti: dalla figurina alla mappa (posizione all'ora scelta) e al diario.
