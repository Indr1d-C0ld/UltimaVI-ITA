#!/usr/bin/env python3
"""Cronista di Britannia: dallo stato del gioco al diario, alle quest, ai traguardi e alle statistiche.

Ogni secondo legge lo stato che scrive la ScummVM di scummvm-it
(privato/vivo.json), lo confronta con il precedente e registra in
privato/cronaca.sqlite:
  - gli eventi del diario, con data e ora reali e data e ora di gioco;
  - i passi di quest compiuti e i traguardi sbloccati, valutando le condizioni del
    catalogo (web/dati/catalogo.json), dei traguardi nuovi (web/dati/traguardi_nuovi.json)
    e dei traguardi generali definiti qui;
  - le statistiche della partita (memoria) e, con telemetria.py, sessioni, serie, calore,
    record e tracce.
Un passo o un traguardo, una volta registrato, resta, salvo che un caricamento annulli il tratto di gioco in cui e'
successo (onda 3: «I rami nella cronaca», sotto).

Quale partita. Ogni partita e' di un Avatar (l'attore 1 della compagnia) e ha un'impronta: nome,
motori e ritratti visti, attributi e data di gioco del primo stato, origine (colonna 'impronta'
di 'partite'). Uno stato va a una partita viva (non unita in un'altra) con lo stesso nome e, se
lo stato dice il ritratto (l'indice 0-11 di get_avatar_portrait_num()),
con quel ritratto fra i suoi, o con nessun ritratto ancora noto. Fra queste decidono gli abitanti
conosciuti (bit 0 dei flag di dialogo, solo i PNG con un nome): M quelli dello stato, K quelli
che la partita ricorda. La partita e' compatibile se M e K differiscono al piu' di due nomi in
almeno una direzione (M quasi dentro K: un salvataggio di prima; K quasi dentro M: la stessa
storia andata avanti, anche senza cronista), e la distanza e' la differenza simmetrica. Resta la
corrente se e' compatibile a distanza al massimo 2; altrimenti vince la compatibile piu' vicina (la
corrente a parita' o entro 2 dalla migliore, poi quella giocata piu' di recente). Nessuna
compatibile: una partita nuova; e ne apre una nuova anche il nuovo inizio (la data di partenza del
gioco con la partita gia' avanti piu' di un'ora: dal solo stato non si distingue la partita nuova
da un salvataggio dei primi minuti). Cambiare partita chiude la sessione su quella uscente, cosi'
tempo e morti non passano da un Avatar all'altro. Uno stato senza flag non si confronta: resta la
corrente, o va alla piu' recente con quel nome.
La partita nuova del motore (la partita nuova dal menu di ScummVM, «Riprendi il viaggio» senza
salvataggi, Ctrl+L senza un ultimo salvataggio) e' l'inizio di una campagna nuova, e non serve l'ora
di vantaggio: il primo stato della campagna apre una partita nuova (origine 'nuovo_inizio'), a meno
che la partita che le regole qui sopra gli danno sia vuota (partita_vuota(): mai uscita dall'avvio
del gioco, il 4 luglio 161 dalle 8:00 alle 8:10, SOGLIA_VUOTA minuti di gioco), che allora resta sua.
ScummVM lo dice nello stato stesso: "nuova":1 con il mondo, cioe' "sessione" e "ramo" del registro
(registro.mondo(); TELEMETRIA.md §5). Decide il primo stato di un mondo cosi' che il cronista vede
(uno che non e' gia' quello dell'ultimo stato della partita scelta, ne' di un'altra partita:
partita_del_mondo()), anche se il segmento del suo 'caricamento' non e' ancora arrivato, e la partita
che si lascia non ne riceve nulla (ne' il prec ne' una sessione). Gli stati che seguono, dello stesso
mondo, non riaprono niente, e la riga dei rami della partita nuova va dove e' andato lo stato
(registro.lega_mondo()), che il segmento arrivi prima o dopo. Uno stato che non dice il mondo (una
ScummVM di prima) la sa solo dal registro, se e' scritto dopo il 'caricamento' con "nuova":1
(registro.nuove_per(), lega()). Cosi' una campagna rifatta da capo non finisce dentro quella di
prima, che altrimenti la radice della partita nuova abbandonerebbe tutta.
Ogni sessione si apre con una riga 'sessione': «Riprendete il viaggio (motore).», o «Cominciate il viaggio (motore).» se il
suo primo stato e' l'avvio di una partita nuova del motore (inizio_del_viaggio(): "nuova":1 nello stato, nei primi
SOGLIA_VUOTA minuti dall'AVVIO, e non nello stesso mondo dell'ultimo stato della partita, cioe' la sessione e il ramo:
una sessione riaperta sulla stessa partita nuova si riprende).
Limiti: all'inizio del gioco due campagne con lo stesso nome e lo stesso ritratto conoscono le
stesse persone e non si distinguono (un salvataggio iniziale dell'una puo' finire nell'altra, e
una seconda campagna mai vista dal suo inizio entra nella prima); una volta mescolate, K le
contiene entrambe e il cronista da solo non le separa piu'.
Per questo il sito offre tre comandi, che scrive in privato/appunti/appunti.sqlite (tabella
richieste_partite; qui la si legge da una copia in memoria, vedi sotto): "nuova" (da adesso e' un'altra partita),
"unisci" (una partita confluisce in un'altra) e "dividi" (da un evento in poi e' un'altra
partita). Il cronista li applica in ordine, una volta sola, ciascuno nella stessa transazione
in cui ne registra l'esito (tabella richieste_eseguite); che cosa succede a eventi, passi,
traguardi, memoria e contatori e' scritto in nuova(), unisci() e dividi().

Un caricamento (il primo stato di una sessione, il tempo di gioco che torna indietro, il contatore
'caricamenti' di ScummVM che cambia, compare o sparisce) non si racconta: niente
differenze, niente righe di compagnia, arrivi, incontri, oggetti; cio' che porta entra in memoria in
silenzio, e i passi e i traguardi che rende veri sono 'gia' compiuti prima del diario', come al primo
stato di una partita. Lo stato che c'e' gia' quando il cronista parte si ignora finche' il gioco non
ne scrive uno nuovo. I compagni che cadono si riconoscono dal campo 'caduti' (morti ma ancora legati
alla compagnia). Senza il campo (ScummVM vecchie) un compagno che sparisce mentre il karma cala di 5
e' caduto (actor.lua).

Statistiche e traguardi di F5.2 (PROGETTO_F5.md 2.7-2.8, 3.5, 4; traguardi_verificati.md). Oltre al catalogo
e ai traguardi generali (qui sotto) il cronista valuta i traguardi nuovi di web/dati/traguardi_nuovi.json, i gruppi
1-5 non sospesi (i gruppi 4 e 5, 'cavalca' e 'conteggio', dalla F5.6: vedi sotto), con i tipi di condizione nuovi di vero():
profondita, traversata, punti, quantita, collezione, posseduti, traguardo, traguardi, sito e carriera, tutti
sulla memoria della partita e su insiemi tenuti in memoria (passi e traguardi gia' registrati), mai con una
query a ogni giro; gli appunti del sito si leggono al piu' una volta al minuto. Il file dei traguardi nuovi, la
tabella degli ingressi (web/dati/ingressi.json) e l'elenco degli impilabili (web/dati/impilabili.json) possono
mancare. I traguardi con 'carriera' valgono su tutte le partite vive (le statistiche si sommano o prendono il
massimo, stat_carriera()) e si registrano con partita = 0. Dei traguardi a soglia non ancora sbloccati la
memoria tiene 'avanzamento' {id: [n, soglia]}, riscritto solo quando cambia (quelli di carriera nella memoria
della partita 0). Le statistiche nuove (statistiche_nuove(), segui_livelli(), aggiorna_tempo(), tutte con le
regole di traguardi_verificati.md 1.2) e le uccisioni stimate dall'esperienza (finche' non
c'e' la telemetria: 'stimate' e' il segno della stima) vanno in 'stat' e in chiavi nuove della memoria:
profondita {ingresso: z}, traversate [[da, a]], discesa (quella in corso), punti {chiave: [indici]},
posseduti {obj, coppie} (per gli oggetti chiave conta anche la memoria 'oggetti' del diario, che dalla F6.1 prende
le rune dei dialoghi anche dai flag: posseduti_n(), RUNE_DAI_FLAG),
incantesimi [qualita'], uccisioni_stimate {specie: n}, compagni, meditati, rossi,
lunari, discese_shamino, finale_motore, notte_reale e telemetria. I contatori (CONTATORI) ci sono da subito, a
0, in ogni partita. La memoria si riscrive solo nelle chiavi cambiate. Due chiavi dicono che cosa il cronista
ha visto: 'valutati' {traguardi, passi, capitoli}, cio' che la partita ha gia' valutato (un traguardo nuovo del catalogo,
gia' vero la prima volta, e' 'gia' compiuto prima del diario': valuta_catalogo()), e 'contatori_dal', solo per
le partite nate prima di F5.2, l'istante da cui contano i contatori nuovi (completa_partite(), all'avvio, che
per loro ricostruisce anche dal diario profondita', traversate, portali e compagni). Una partita e' arrivata al
finale se ha la riga del finale nel diario (ha_finale(): e' cosi' che la carriera conta i finali). Le tabelle
sessioni, serie, calore, record e tracce le scrive telemetria.py (vedi la sua intestazione), che tiene anche le
funzioni del tempo usate qui.

Tempo non visto. Il diario conta il tempo e i fatti che vede. Una partita di cui non ha visto tutto ha nella memoria
'tempo_non_visto', l'elenco dei tratti di tempo di gioco che gli mancano, {da, a, reale, perche} (da e a date di gioco
'M-GG-AAAA HH:MM', da None per l'inizio del gioco; reale e' quando il cronista se n'e' accorto):
  - 'inizio': il primo stato della partita non e' dell'inizio del gioco (telemetria.dal_principio(): il primo giorno,
    entro le 10). E' una partita presa a meta', o nata da «nuova» o da «dividi», i cui contatori partono da li';
  - 'salto': uno stato piu' avanti di un giorno di gioco (telemetria.SALTO_NON_VISTO) rispetto a tutto cio' che la
    partita ha gia' visto ('visto_fino': i minuti di gioco piu' avanti che ha visto; segui_tempo()), cioe' un
    salvataggio giocato senza cronista, caricato o no. Non conta tornare a un salvataggio vecchio e poi a uno gia' visto.
Unendo due partite un tratto resta solo se le sessioni dell'altra non lo coprono (visto_da()). Dividendo, ciascuna
parte tiene i suoi tratti (per istante) e quella nuova ha il suo 'inizio'. Le partite di prima ricostruiscono la chiave
all'avvio dall'impronta e dalle sessioni (completa_partite()). Che cosa cambia (vero(), incerta()): con del tempo non
visto una condizione sulla storia vista dal diario vale solo come limite inferiore. Sono i contatori di 'stat', tranne
quelli letti dallo stato (STAT_DELLO_STATO), e i tipi di STORIA (traguardi registrati, cose possedute o toccate,
profondita', traversate). Una condizione cosi' e' vera se il diario l'ha vista, ma sotto un 'non' non si puo' dare per
falsa, quindi il traguardo non scatta. Riguarda i traguardi «in meno di» e «senza mai»: un_fine_settimana (il finale in
meno di venti ore), nessun_sonno_eterno, nessuna_ombra, senza_magia. Riguarda anche i record discesa rapida e corsa
alle rune (telemetria.traguardo()). Non cambiano i traguardi «almeno» sulla durata (ore, sessioni, sessione piu' lunga,
minuti sotto terra o di notte), che il tempo non visto puo' solo ritardare, ne' quelli sui giorni di gioco ('giorni',
dalla data dello stato: una settimana, una stagione, la profezia entro l'anno), perche' la data e' quella vera anche
dopo un salto.
'giorni_iniziali' e' il numero di giorni in Britannia al primo stato della partita (per una nata da «nuova» o
«dividi», quelli dello stato o dell'evento da cui nasce; per le partite di prima, dalla data della loro impronta).
'giorni' resta il conto dalla data, come nel finale e nei traguardi, e i giorni vissuti nella partita sono giorni meno
giorni_iniziali: li somma la carriera del sito (api.php), che cosi' non conta due volte una storia ereditata. Le
meditazioni ereditate non contano come nuove: la carriera del cronista prende il massimo di 'meditazioni'
(STAT_DERIVATE), quella del sito l'unione dei 'meditati'.

Archivio delle schermate (F5.3, archivio.py). A ogni giro, anche a gioco fermo e prima dello stato, il cronista passa
le schermate arrivate in privato/schermate/arrivo/ (ScummVM con Alt+S) ad archivio.Archivio:
normalizzate, spostate in privato/schermate/AAAA/ con la miniatura, registrate nella tabella 'schermate' con partita,
sessione, data di gioco, luogo e compagnia di quel momento, e scritte nel diario (tipo 'schermata', rif 'schermata:ID').
Un errore dell'archivio non ferma il diario: la schermata resta nell'arrivo. Fermato dal lanciatore (SIGTERM, a gioco
chiuso), il cronista fa un ultimo giro dell'archivio, che prende subito le schermate rimaste, poi chiude la sessione.

Registro degli eventi (F5.5, registro.py; PROGETTO_F5.md 2.4-2.7). La ScummVM di scummvm-it scrive
gli eventi discreti (colpi, incantesimi, dialoghi, scambi, salvataggi, caricamenti, trucchi...) in segmenti nella coda
privato/telemetria/. A ogni giro, prima di leggere lo stato (quindi prima di ogni confronto) e anche a gioco fermo, il
cronista li assorbe con registro.Registro: tabelle 'telemetria' (un evento per riga, chiave unica sessione del motore e
progressivo), 'rami' (i tratti di storia fra due caricamenti, con i rami abbandonati: «la storia» e «tutto il vissuto»,
D2a) e 'registri'; i segmenti se ne vanno solo dopo il commit, quelli rotti in privato/telemetria/scartati/. La partita di
un ramo la dice la testata del segmento (l'Avatar) con lo stato che il cronista ha scelto (vedi registro.py); unisci,
dividi e nuova portano con se' anche queste righe. A partita finita e non in gioco il grezzo si archivia in
privato/archivio/partita-N.jsonl.gz (D4a; registro.archivia()). Dello stato arricchito (PROGETTO_F5.md 2.5) il cronista
conserva: 'aiuti' (un trucco vero, D6a) nell'impronta della partita ('aiuti' 1 e 'aiuti_reale', gli istanti in cui l'ha
visto; anche dagli eventi 'trucco' della coda con "aiuto":1), che esclude la partita dai record di sempre
(telemetria.con_aiuti()); i contatori cumulativi del motore ('passi_mezzo', 'hic', 'secondi_combattimento',
dall'avvio del motore come 'caricamenti') come differenze in 'stat' (CONTATORI_MOTORE: nascono solo dove si misurano); gli
incantesimi del libro ('libro') nella memoria, come unione; combattimento, solitario, vento, oggetto e stato dei membri e
incantesimi nel libro nelle serie (telemetria.valori()); il resto dello stato (inventario a cinque valori, dialogo...) resta
nel 'prec' della memoria.

Aggregati (F5.6, aggregati.py; il contratto, con le metriche e le regole, e' studio/METRICHE.md). Subito dopo la coda del
registro (giro_registro()), in una transazione sua, il cronista somma gli eventi nuovi nel «cubo» (tabella 'conteggi':
metrica e due chiavi, per partita e per sessione, nelle due letture «la storia» e «tutto il vissuto», D2a), ricostruisce
le battaglie (tabella 'battaglie') e tiene i record del motore (tabella 'record', con quelli di F5.2); rifa' da capo solo
la partita il cui albero dei rami cambia (registro.sporca()). Le condizioni 'conteggio' dei traguardi del gruppo 5 si
valutano sulla storia della partita tenuta in memoria (aggregati.conteggio()), 'cavalca' sullo stato (obj 431 dei membri);
sotto un 'non' un conteggio e' incerto anche quando il registro non ha seguito tutta la partita (il registro
spento: aggregati.registro_parziale(), memoria 'registro'). Le uccisioni riconosciute dall'esperienza entrano nel cubo con
il segno della stima (D3a) dove il registro non da' quelle vere (tabella 'stime_uccisioni', aggregati.stima()), e un
caricamento visto qui le abbandona (aggregati.caricato()). Un traguardo sbloccato quando la partita e' gia' «con aiuti»
(D6a) ha traguardi.aiuti = 1. --ricalcola-statistiche rifa' cubo, battaglie e record del motore dagli eventi grezzi (la
tabella, l'archivio, le stime).

Conversazioni e resoconti (F5.6b; PROGETTO_F5.md §6.2, proposta 21 e «Extra nati dalla telemetria»). Subito dopo la coda
del registro, nella loro transazione, il cronista assorbe le conversazioni che la ScummVM scrive alla fine di ogni dialogo
in privato/conversazioni/ (registro.Conversazioni: tabelle 'conversazioni' e 'parole_png'; la partita e l'abbandono sono
quelli del loro ramo, i file se ne vanno dopo il commit, quelli rotti in privato/conversazioni/scartati/). Alla chiusura di
ogni sessione (chiudi_sessione(), e chiudi_sospesa() per una sessione rimasta aperta) scrive il resoconto
(aggregati.Resoconto: tabella 'resoconti', con i bollettini delle battaglie della sessione) e, dopo «Chiudi il gioco», la
riga di diario 'resoconto' con rif 'sessione:ID'. Unisci e dividi portano anche conversazioni e resoconti (le
conversazioni per istante di fine, come il loro 'dialogo_fine'; i resoconti con la loro sessione) e rifanno le parole;
--ricalcola-statistiche rifa' anche le parole e i segni delle conversazioni.

Diario in gioco (F5.7; PROGETTO_F5.md §6.2, proposta 28; il formato, che il motore legge, in studio/TELEMETRIA.md §9). A
ogni giro, dopo lo stato e anche a gioco fermo, il cronista tiene aggiornato privato/diario_gioco.txt (DiarioGioco): per
la partita in corso, in testo ISO-8859-1 a righe di al piu' 17 caratteri (la larghezza della pergamena dei messaggi), le
ultime 30 righe significative della cronaca (senza quelle di sessione, resoconti, record, schermate e «gia' compiuto»)
e le missioni aperte con il prossimo passo al livello di spoiler scelto nel sito (gli appunti, letti come le richieste,
con le spunte dei passi) e l'indizio di livello 1 di dati/indizi.json. Ricompone il testo solo quando cambia cio' da cui
dipende e lo riscrive (in modo atomico, 640) solo quando e' diverso; un suo errore si dice una volta e non ferma la
cronaca. La ScummVM di scummvm-it lo mostra nella pergamena dei messaggi, pagina per pagina come i libri. Dall'onda 2
dell'audit del 15/12/2026 (diario_extra.py) in cima ci sono anche la voce di taverna del giorno (memoria 'voci', una
voce per giorno di gioco e livello di spoiler, composta al primo stato del giorno da Voci.giorno()) e i traguardi
quasi fatti; nelle missioni aperte i giorni da cui sono ferme e le parole mai chieste alla persona del passo dopo.

Reazioni (F6.2; PROGETTO_F6.md §3.3, D13 e D19 a). Il mondo si accorge di te: un personaggio che dice una reazione accende
il suo bit «già detto», e confronta() la riconosce dai flag dello stato, con l'elenco di
web/dati/reazioni.json (leggi_reazioni(); il file puo' mancare). La riga di diario e' di tipo 'reazione', con rif l'id
(«R02») e il testo del file, al «voi»; la memoria 'reazioni' ricorda quelle sentite, cosi' un bit del karma che il dialogo
spegne e riaccende non scrive una seconda riga, e di due reazioni sullo stesso bit (R09 e R10 di Anya, distinte dal bit 5
di Ariana: 'solo_se') vale la prima. Dopo un caricamento entrano in memoria senza riga (annota_senza_riga()), come gli
abitanti; unisci e dividi le portano come gli incontri. I traguardi delle reazioni sono nel catalogo, di tipo 'flag'.

Canto al bivacco (F6.7; PROGETTO_F6.md §3.6, D29 a, D30 a; il formato, che il motore legge, in studio/TELEMETRIA.md
§10). Il bardo della compagnia (Iolo se c'e', se no Gwenno o Leodon) canta le imprese al bivacco: a ogni giro, dopo
lo stato, il cronista sceglie al piu' due imprese fra le righe del diario dopo l'ultimo canto (missioni, traguardi,
oggetti chiave, luoghi visti per la prima volta, reazioni, compagni, portali, crescita, discese, la lingua gargoyle) e
le battaglie vinte, delle ultime 24 ore di gioco e mai gia' cantate (due imprese che parlano della stessa cosa sono
una: il Relitto e «Il relitto», la prima discesa e «Nel buio»; il bardo non canta di se'), e compone una strofa di tre o
quattro versi coi modelli scritti qui (MODELLI_CANTO, RITORNELLI_CANTO: testo nostro); la scrive in
privato/canto_bivacco.txt come il diario in gioco (atomico, 640, ISO-8859-1, righe di 17), o toglie il file se non
c'e' niente da cantare (CantoBivacco). La ScummVM di scummvm-it la canta prima del sonno e scrive in vivo.json il
numero della strofa ('canto'); il cronista, vedendolo, o al bivacco (il contatore del riposo che riparte, anche senza la
comodita' del canto, quando il gioco dice soltanto «fa musica»), scrive la strofa nella Cronaca: riga 'canto', «Al bivacco Iolo canta:
«...»», rif il numero del cantore (CantoBivacco.al_bivacco()).

I rami nella cronaca (onda 3, 23/12/2026; campo.md 4). Caricato un salvataggio piu' vecchio, cio' che era venuto dopo non e'
piu' accaduto. confronta() lo racconta con una riga 'ramo' («Tornate al salvataggio delle 9:04 del 4 luglio 161.», rif
'gm:MINUTI'); quando il registro rifa' l'albero dei rami, rivedi_annullate() segna con annullata = 1 le righe del diario del
tratto abbandonato, sposta in passi_annullati e traguardi_annullati i passi e i traguardi che nel mondo di adesso non sono
piu' veri, e scorda i «ricordi» nati solo li' (luoghi, incontri, oggetti, reazioni, posseduti, punti...: memoria 'nascite',
ricordi()), cosi' la seconda volta si racconta come la prima. Se il tratto torna nella storia (si ricarica un suo
salvataggio) torna tutto. Per saperlo, righe, passi, traguardi e nascite tengono il 'mondo' dello stato ('sessione:ramo',
mondo_di()). Restano i contatori di 'stat' (tutto il vissuto), i traguardi sui contatori del diario, e tutto cio' che
precede il finale di una partita compiuta. Senza registro non si annulla niente. Un'esclusione ('escluso_se') vale solo per
una missione cominciata (cominciata()). La memoria 'finale_stato' (fotografia_del_finale()) e' lo stato del finale, per
l'epilogo del sito: flag, membri, karma e, dalla 0.11.0, chi era a terra ('caduti') e chi aveva viaggiato con l'Avatar
('compagni'), che un caricamento dopo il finale cambierebbe. Le condizioni 'chiesto' e 'detto' guardano le conversazioni (conversato()).

I capitoli della storia (onda 4, storia.py, web/dati/capitoli.json): a ogni stato, dopo i passi e prima dei traguardi,
Capitoli.valuta() scrive la riga 'capitolo' («Si chiude un capitolo: Le otto rune.», rif 'id/strade prese') di ogni capitolo
della trama che si chiude; quelli di una partita di prima li scrive all'avvio dal_passato(). La sezione STORIA del diario in gioco, il canto e la condizione 'capitoli' li leggono da li'. Dopo
il diario in gioco si scrivono altri due file per il motore, «L'ultima volta...» e il taccuino delle parole (storia.py).

La voce (onda 3): a chi gioca il cronista da' del «voi». Le righe di prima, al «tu», si riconoscono ancora; --rivoce le
riscrive (rivoce()).

Gli appunti del sito si leggono senza fidarsi di nulla: appunti.sqlite e il suo schema sono di Apache (vedi MAX_APPUNTI
e leggi_appunti()): mai aperti come database sul disco, ma copiati sotto il lucchetto condiviso di SQLite e aperti in
memoria, in sola lettura, con lo schema controllato (niente viste ne' trigger, tabelle vere con le colonne note), un
tempo massimo e limiti di misura. Uno schema strano o un file rovinato si segnalano una volta e si ignorano finche' il
file non cambia.

Una sola istanza alla volta (lucchetto su privato/cronista.lock, con dentro il pid di chi lo tiene): il secondo lo
dice ed esce (con 3 quando girerebbe col gioco). Lanciato da gioca.sh (--da-gioca, --gioco CARTELLA: audit del
15/12/2026, rilievi 1, 2, 4, 11, 12) aspetta che il cronista della partita di prima lasci il lucchetto (al piu'
ATTESA_LUCCHETTO secondi), non si ferma per SIGINT ne' per SIGHUP (lo ferma gioca.sh con SIGTERM, a gioco chiuso), se
gioca.sh sparisce si ferma da se' quando il gioco lascia il lucchetto della sua cartella, e prima di chiudere elabora
l'ultimo stato scritto. Mentre gira tiene il battito in privato/cronista.stato (Battito) e scrive cio' che dice anche
in privato/cronista.log (RegistroCronista): il formato e' in LEGGIMI.md.

uso: cronista.py [--sito CARTELLA_WEB] [--una-volta | --richieste | --ricalcola-statistiche | --rivoce] [--gioco DIR]
                 [--da-gioca]
"""
import argparse
import difflib
import fcntl
import json
import math
import os
import re
import signal
import sqlite3
import stat
import sys
import time
import traceback
import unicodedata
import zlib

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)          # telemetria.py sta accanto, anche quando le prove caricano questo file da un percorso
import telemetria  # noqa: E402
import archivio  # noqa: E402
import registro  # noqa: E402
import aggregati  # noqa: E402
import diario_extra  # noqa: E402
import storia  # noqa: E402
from telemetria import adesso, durata_it, frase, gioco_da_minuti, gioco_di, intero, istante, minuti_del_gioco, \
    minuti_di_gioco, secondi  # noqa: E402,F401
FASCE = ["Via dell'ombra", 'Cammino incerto', 'Viandante onesto', 'Sentiero della Virtù', 'Esemplare di Virtù']
LIVELLI = ['in superficie', 'nei sotterranei (livello 1)', 'nei sotterranei (livello 2)',
           'nei sotterranei (livello 3)', 'nei sotterranei (livello 4)', 'nella Terra dei Gargoyle']
# valori 'en' di luoghi.json (i nomi del menu di teletrasporto di events.cpp)
CITTA = {'Britain', 'Trinsic', 'Yew', 'Minoc', 'Moonglow', 'Jhelom', 'Skara Brae', 'New Magincia',
         "Buc's Den", 'Cove', 'Paws', "Serpent's Hold"}
DUNGEON = {'Deceit', 'Despise', 'Destard', 'Wrong', 'Covetous', 'Shame', 'Hythloth'}
VEICOLI = {412: 'sulla nave', 414: 'sulla scialuppa', 415: 'sulla zattera', 423: 'sulla mongolfiera'}
# oggetti che meritano una riga di diario la prima volta che entrano nella compagnia
OGGETTI_CHIAVE = set(range(242, 250)) | {57, 59, 62, 73, 74, 87, 394, 396} | set(range(400, 409))
# F6.1: le rune che un dialogo puo' togliere alla compagnia (PROGETTO_F6.md §3.2), con i bit che provano che ci sono
# passate: la Compassione (243) se Ariana l'ha data (bit 6: src/converse/A013_Ariana.u6s:120, e nella mod L004) o se
# l'ha ripresa (bit 2: mod/converse/A013_Ariana.u6s, L230), l'Onore (247) se Whitsaber l'ha ripresa (bit 4:
# mod/converse/A076_Whitsaber.u6s, L200; il bit 2 e il 4 l'originale non li usa). Una runa presa e riportata fra due
# letture dello stato nessun inventario la mostra, e senza questi bit non conterebbe fra le rune possedute almeno una
# volta (oggetti_chiave_di())
RUNE_DAI_FLAG = {243: ((13, 6), (13, 2)), 247: ((76, 4),)}


def oggetti_chiave_di(s):
    """Gli oggetti chiave che lo stato mostra passati dalla compagnia: quelli dell'inventario (None se lo stato non ha
    l'inventario e nessun flag di RUNE_DAI_FLAG e' acceso) e le rune che i flag dicono avute."""
    flag = s.get('_flag')
    if not isinstance(flag, list):
        try:
            flag = list(bytes.fromhex(s['flag'])) if isinstance(s.get('flag'), str) else []
        except ValueError:
            flag = []
    dai_flag = {o for o, prove in RUNE_DAI_FLAG.items()
                if any(n < len(flag) and flag[n] & (1 << b) for n, b in prove)}
    inv = s.get('inventario')
    if inv is None and not dai_flag:
        return None
    return ({o[0] for o in inv or [] if o} & OGGETTI_CHIAVE) | dai_flag


# F6.2: le reazioni (il mondo si accorge di te, PROGETTO_F6.md §3.3), da web/dati/reazioni.json (leggi_reazioni()). Una
# reazione e' sentita quando il bit «già detto» del personaggio che parla si accende; due reazioni sullo stesso bit
# (R09 e R10 di Anya: il permesso o la bugia, col bit 5 di Ariana) si distinguono con 'solo_se'
def flag_di(s):
    """I byte dei flag di dialogo dello stato (la lista '_flag' gia' elaborata, o il testo esadecimale 'flag'); [] se lo
    stato non li ha."""
    flag = s.get('_flag') if s else None
    if isinstance(flag, list):
        return flag
    try:
        return list(bytes.fromhex(s['flag'])) if s and isinstance(s.get('flag'), str) else []
    except ValueError:
        return []


def testo_del_passo(q, pa, testo):
    """Quale testo del catalogo racconta una riga 'quest' del passo pa: 'testo' (compiuto) o 'escluso_testo' (la strada
    diversa). La riga puo' essere di un catalogo di prima (al «tu», prima dell'onda 3): se nessuno dei due e' quello
    scritto, vale il piu' somigliante."""
    escluso, compiuto = pa.get('escluso_testo'), pa.get('testo')
    if not isinstance(escluso, str) or not escluso:
        return 'testo'
    coda = testo.replace(GIA, '')
    titolo = '%s: ' % q.get('titolo')
    coda = coda[len(titolo):] if coda.startswith(titolo) else coda.split(': ', 1)[-1]
    if coda == compiuto:
        return 'testo'
    if coda == escluso:
        return 'escluso_testo'

    def somiglia(x):
        return difflib.SequenceMatcher(None, coda, x, autojunk=False).ratio()
    return 'escluso_testo' if somiglia(escluso) > somiglia(compiuto or '') else 'testo'


def fotografia_del_finale(s, mem):
    """La memoria 'finale_stato': i flag di dialogo (esadecimale, come in vivo.json), i membri della compagnia, il karma, la
    data e l'ora di gioco e l'istante reale dello stato in cui il Codex torna nel Vortice; e dalla memoria di allora chi era
    a terra ('caduti') e chi aveva viaggiato con l'Avatar ('compagni'), che un salvataggio caricato dopo cambierebbe (dalla
    0.11.0: una fotografia di prima non li ha)."""
    membri = [m['n'] for m in s.get('compagnia') or [] if 'n' in m]
    return {'flag': bytes(flag_di(s)).hex(), 'membri': membri, 'karma': intero(s.get('karma')), 'data': s.get('data'),
            'ora': s.get('ora'), 'reale': adesso(), 'caduti': sorted(mem.get('caduti') or []),
            'compagni': sorted(set(mem.get('compagni') or []) | set(membri) - {1})}


def mondo_di(s):
    """Il mondo del motore di uno stato come lo tengono righe, passi e traguardi ('sessione:ramo', registro.mondo()), o
    None se lo stato non lo dice (una ScummVM di prima): onda 3, per sapere quali righe un caricamento annulla."""
    m = registro.mondo(s) if s else None
    return '%s:%d' % m if m else None


def bit_acceso(flag, n, b):
    return 0 <= n < len(flag) and bool(flag[n] & (1 << b))


def reazioni_di(reazioni, flag):
    """Le reazioni che i flag danno per sentite: il bit «già detto» acceso, e i bit di 'solo_se' come li vuole ciascuna."""
    return [r for r in reazioni if bit_acceso(flag, r['npc'], r['bit'])
            and all(bit_acceso(flag, x['npc'], x['bit']) == x['acceso'] for x in r['solo_se'])]
# pietre lunari al loro santuario all'inizio del gioco (SAVEGAME/OBJLIST originale, 0x1c1b)
PIETRE_INIZIALI = [(935, 262, 0), (503, 358, 0), (159, 942, 0), (295, 38, 0), (831, 166, 0), (327, 822, 0),
                   (23, 22, 1), (919, 934, 0)]
# dove l'Avatar risorge (player_move(0x133, 0x160, 0) in actor_avatar_death(), actor.lua) e dove porta l'incantesimo Aiuto
RESURREZIONE = (307, 352, 0)
# destinazioni dei portali rossi della Sfera delle Lune (usecode/u6_usecode.cpp, red_moongate_tbl)
PORTALI_ROSSI = [(0x383, 0x1f3, 0), (0x3a7, 0x106, 0), (0x1b3, 0x18b, 0), (0x1f7, 0x166, 0), (0x93, 0x373, 0),
                 (0x397, 0x3a6, 0), (0x44, 0x2d, 5), (0x133, 0x160, 0), (0xbc, 0x2d, 5), (0x9f, 0x3ae, 0),
                 (0x2e3, 0x2bb, 0), (0xe3, 0x83, 0), (0x17, 0x16, 1), (0x80, 0x56, 5), (0x6c, 0xdd, 5),
                 (0x39b, 0x36c, 0), (0x127, 0x26, 0), (0x4b, 0x1fb, 0), (0x147, 0x336, 0), (0x183, 0x313, 0),
                 (0x33f, 0xa6, 0), (0x29b, 0x43, 0)]
# si arriva in un luogo entrando nel suo disco (28 caselle per le citta', 8 per il resto) e lo si
# lascia uscendo dalla sua zona: le citta' sono molto piu' larghe del disco (il castello di Britain
# sta a 71 caselle dal centro), e due citta' distano almeno 126 caselle
ZONA_CITTA, ZONA_LUOGO = 80, 20
# i luoghi in cui si arriva solo scendendoci (onda 3, campo.md 6): il punto di luoghi.json e' in cima alla scala, dentro
# un'altra citta', e passarci accanto non e' arrivarci. Le Fogne: la scala a pioli del torrione del castello di Lord British,
# a sette passi dal bancone delle pozioni. {'en' di luoghi.json: id dell'ingresso (ingressi.json)}
LUOGHI_DI_SOTTO = {'Sewers': 'fogne'}
FINE_SESSIONE = 120       # secondi senza stato nuovo: la sessione e' finita
# ... ma se il gioco e' ancora aperto (tiene il lucchetto della sua cartella: Cronista.gioco_aperto()) il motore puo' tacere
# a lungo senza che si smetta di giocare: il menu di ScummVM (Ctrl+F5), i dialoghi avviati dagli script, certi effetti
# fermano il ciclo che scrive vivo.json. Allora la sessione si chiude solo dopo tanti secondi senza stato
FINE_SESSIONE_GIOCO_APERTO = 1800
ATTESA_PASSO = 1.0
ATTESA_LUCCHETTO = 150    # secondi che un cronista lanciato da gioca.sh aspetta che quello di prima lasci il lucchetto
BATTITO = 5               # secondi fra due scritture del battito (privato/cronista.stato) quando nulla cambia
MAX_REGISTRO = 512 << 10  # byte di privato/cronista.log oltre i quali lo si ruota in cronista.log.1
MAX_MORTI_CAMPIONE = 20   # morti dell'Avatar al piu' fra due stati (un contatore rovinato non scrive un milione di righe)
SALTO_PORTALE = 3.0       # secondi reali al piu' fra due stati per riconoscere un portale lunare dal salto (portale())
TOLLERANZA = 2            # abitanti conosciuti di scarto fra uno stato e la sua partita
RITRATTI = 12             # ritratti dell'Avatar: 'ritratto' e' l'indice 0-11 (assets/u6/ritratti/avatar-N.png)
AZIONI = ('nuova', 'unisci', 'dividi')
# La voce (onda 3, contenuti.md 4 e 5): a chi gioca il cronista da' del «voi», come il gioco e il resto del sito. Le righe
# scritte prima sono al «tu» e restano nel database finche' non si lancia --rivoce (Cronista.rivoce()): chi riconosce una
# riga dal suo testo accetta le due forme, la nuova per prima. Le righe 'sessione' che aprono una sessione
# (apri_sessione()): «Riprendete il viaggio (motore).», e «Cominciate il viaggio (motore).» se il primo stato della
# sessione e' l'avvio di una partita nuova del motore (inizio_del_viaggio()). Chi conta o accoppia le sessioni dal diario
# (dividi(), migra(), telemetria.migra()) le riconosce dall'inizio (APRE_SESSIONE, CHIUDE_SESSIONE)
T_RIPRENDI, T_COMINCIA = 'Riprendete il viaggio (%s).', 'Cominciate il viaggio (%s).'
T_CHIUDE = 'Chiudete il gioco dopo %s.'
APRE_SESSIONE, CHIUDE_SESSIONE = telemetria.APRE_SESSIONE, telemetria.CHIUDE_SESSIONE
# righe del diario da cui dividi() ricostruisce i contatori: quella che si scrive, e tutte quelle che si riconoscono
T_CADE, T_RISORGE = "L'Avatar cade.", 'Lord British vi riporta in vita.'
T_ROSSO, T_LUNARE = 'Un portale rosso vi porta lontano.', 'Attraversate un portale lunare.'
RISORGE = (T_RISORGE, 'Lord British ti riporta in vita.')
ROSSO, LUNARE = (T_ROSSO, 'Un portale rosso ti porta lontano.'), (T_LUNARE, 'Attraversi un portale lunare.')
PRIMA_VOLTA = aggregati.PRIMA_VOLTA           # «Arrivate per la prima volta», «Arrivi per la prima volta»
KARMA_SALE = ('Il vostro karma sale', 'Il tuo karma sale')
SCENDE, SALE = ('Scendete ', 'Scendi '), ('Salite ', 'Sali ')
# --rivoce: per tipo di riga, l'inizio di prima e quello di adesso (il resto della riga non cambia)
VOCE_DI_PRIMA = {
    'sessione': (('Riprendi il viaggio', 'Riprendete il viaggio'), ('Comincia il viaggio', 'Cominciate il viaggio'),
                 ('Chiudi il gioco', 'Chiudete il gioco')),
    'morte': ((RISORGE[1], T_RISORGE),),
    'viaggio': ((ROSSO[1], T_ROSSO), (LUNARE[1], T_LUNARE)),
    'livello': (('Scendi ', 'Scendete '), ('Risali ', 'Risalite ')),
    'luogo': (('Arrivi ', 'Arrivate '),),
    'karma': (('Il tuo karma ', 'Il vostro karma '),),
    'incontro': (('Conosci ', 'Conoscete '),),
    'gargoyle': (('Ora comprendi ', 'Ora comprendete '),),
    'veicolo': (('Sali ', 'Salite '), ('Torni a terra', 'Tornate a terra')),
    'oggetto': (('Ottieni: ', 'Ottenete: '),),
}
T_CADUTO = ' cade in battaglia.'
# contatori della memoria ('stat'). Unendo due partite quelli di STAT_SOMMA si sommano, quelli di
# STAT_DERIVATE si ricalcolano e tutti gli altri (compagni_max, livello_max, karma_max, giorni,
# finale, livelli_N, karma_calo_max, sessione_max e i contatori futuri) prendono il massimo, che non
# conta mai due volte. Anche la carriera (stat_carriera()) somma quelli di STAT_SOMMA e prende il
# massimo degli altri. STAT_DAGLI_EVENTI sono quelli che dividi() sa ricostruire dal diario; gli altri
# di STAT_SOMMA restano alla parte prima del taglio, e tutto il resto dividi() lo ricostruisce o lo azzera
STAT_SOMMA = {'passi', 'esperienza_guadagnata', 'secondi_di_gioco', 'sessioni', 'morti', 'resurrezioni', 'riposi',
              'portali_rossi', 'portali_lunari', 'compagni_caduti', 'caricamenti',
              # F5.2
              'miglia_mare', 'miglia_cielo', 'minuti_sotto', 'minuti_notte', 'karma_perso', 'naufragi', 'quasi_morto',
              'notti_reali', 'bordo_mondo', 'giro_mondo', 'secondi_totali',
              # F5.5, dai contatori cumulativi del motore (CONTATORI_MOTORE)
              'passi_piedi', 'passi_cavallo', 'passi_nave', 'passi_scialuppa', 'passi_zattera', 'passi_mongolfiera', 'hic',
              'secondi_combattimento'}
STAT_DERIVATE = {'luoghi_visitati', 'citta_visitate', 'dungeon_visitati', 'livelli_visti', 'png_conosciuti',
                 # F5.2, dalle chiavi della memoria (derivate_nuove())
                 'compagni_diversi', 'meditazioni', 'portali_rossi_distinti', 'portali_blu_distinti',
                 'discese_con_shamino', 'uccisioni_stimate', 'specie_abbattute'}
STAT_DAGLI_EVENTI = ('sessioni', 'secondi_di_gioco', 'morti', 'resurrezioni', 'compagni_caduti',
                     'portali_rossi', 'portali_lunari')
# contatori che crescono proprio al campione di un caricamento: la ripresa di una sessione ne conta
# una, il contatore di ScummVM conta il caricamento stesso, e il tempo di una sessione si somma alla
# sua chiusura, quindi si valuta al primo stato della sessione dopo. Un traguardo che dipende da uno
# di loro e' un fatto del diario, mai 'gia' compiuto prima del diario' (come 'Il ritorno')
STAT_DEL_DIARIO = ('sessioni', 'caricamenti', 'secondi_di_gioco', 'secondi_totali', 'sessione_max', 'notti_reali')
# i contatori che ogni partita ha dal principio, a 0 finche' non succede niente (completa_memoria(), completa_partite()):
# per la pagina Statistiche una chiave che manca e' una misura che il cronista non fa. Resta fuori 'caricamenti', che
# nasce col primo stato che lo dice; i massimi e i segni che valgono dal primo stato (compagni_max, livello_max,
# karma_max, giorni, finale, livelli_N) e le derivate (ricalcola_derivate()) nascono con il primo stato
# F5.5: i contatori cumulativi dello stato (dall'avvio del motore) -> la statistica in cui se ne sommano le
# differenze: nascono dove si misurano
MEZZI = ('piedi', 'cavallo', 'nave', 'scialuppa', 'zattera', 'mongolfiera')
CONTATORI_MOTORE = tuple('passi_' + m for m in MEZZI) + ('hic', 'secondi_combattimento')
CONTATORI = (STAT_SOMMA - {'caricamenti'} - set(CONTATORI_MOTORE)) | {'karma_calo_max', 'sessione_max'}
MAX_AIUTI = 50               # istanti ricordati in cui una partita ha mostrato un trucco vero (impronta 'aiuti_reale')
GIA = ' (già compiuto prima del diario)'      # api.php riconosce il testo: non va cambiato
# onda 3 (campo.md 4, proposta d5): le righe che un caricamento non annulla mai (rivedi_annullate()): quelle del
# giocare (sessioni, resoconti, record, schermate, la nascita della partita) e la riga 'ramo' che racconta il caricamento
NON_ANNULLABILI = ('sessione', 'resoconto', 'record', 'schermata', 'partita', 'ramo', 'finale')
VICINO_REALE = 2          # secondi: la riga di un passo o di un traguardo e' scritta con lui; e fra uno stato e la sua riga
# Traguardi nuovi (web/dati/traguardi_nuovi.json): si valutano i gruppi 1-5 non sospesi (dalla F5.6 anche il 4, 'cavalca',
# e il 5, 'conteggio' sul cubo degli aggregati); quelli con 'carriera' valgono su tutte le partite e si registrano con
# partita = 0
GRUPPI_VALUTATI = (1, 2, 3, 4, 5)
CAVALLO = 431                # l'obj di un membro a cavallo (vivo.json, compagnia[].obj)
SANTUARI = range(192, 200)   # i PNG dei santuari: il bit 0 si accende meditando (l'ottavo altare li spegne tutti)
SHAMINO = 3
INCANTESIMO = 58             # l'oggetto incantesimo: la qualita' e' (cerchio - 1) * 16 + (n - 1) (magic.lua:81)
# i conteggi che vengono dagli appunti del sito (tipo 'sito', solo per traguardi di carriera: le tabelle non
# hanno la partita), letti in sola lettura al piu' una volta ogni LETTURA_SITO secondi: conteggio -> (tabella, query)
SITO_TABELLE = {'quaderno': ('appunti', "SELECT COUNT(*) FROM appunti WHERE tipo='quaderno'"),
                'note_mappa': ('appunti', "SELECT COUNT(*) FROM appunti WHERE tipo='mappa'"),
                'annotazioni': ('appunti', "SELECT COUNT(*) FROM appunti WHERE tipo='diario'"),
                'disegni': ('disegni', 'SELECT COUNT(*) FROM disegni'), 'spunte': ('spunte', 'SELECT COUNT(*) FROM spunte')}
LETTURA_SITO = 60
# Gli appunti del sito (privato/appunti/appunti.sqlite) sono di Apache, e con loro lo SCHEMA: il cronista non li apre
# mai come database sul disco (leggi_appunti()). Li apre senza seguire link e senza bloccarsi su una FIFO, ne copia i
# byte tenendo il lucchetto condiviso di SQLite (quello che prende chi legge: nessuno puo' scrivere a meta' della
# copia), apre la copia in memoria in sola lettura (query_only, trusted_schema spento, modo difensivo) e, prima di ogni
# query, controlla che lo schema sia quello che scrive api.php: niente viste ne' trigger (il sito non ne crea), e le
# tabelle lette tabelle vere (CREATE TABLE, non virtuali) con le colonne che si usano e senza colonne calcolate. Ogni
# lettura ha un tempo massimo (set_progress_handler) e dei limiti di misura: il file, un valore, le righe
MAX_APPUNTI = 64 << 20           # oltre, appunti.sqlite non e' quello del sito
ATTESA_APPUNTI = 2.0             # secondi di attesa di una scrittura del sito in corso (il suo busy_timeout e' 3)
TEMPO_APPUNTI = 2.0              # secondi al piu' per aprire, controllare e leggere una copia
RIPROVA_OCCUPATI = 10            # appunti occupati: il file uguale si riprova dopo tanti secondi (il giro non aspetta)
LUNGO_APPUNTI = 1 << 20          # SQLITE_LIMIT_LENGTH: un valore piu' lungo e' un errore, non un giro lento
MAX_RICHIESTE = 100000
# le tabelle degli appunti che il cronista legge, e le colonne che usa col tipo dichiarato in api.php (db()): lo schema
# atteso, confrontato colonna per colonna (PRAGMA table_xinfo) invece che sul testo della CREATE, che cambia con gli
# spazi e con chi l'ha scritta (le prove la scrivono su una riga). 'id' delle richieste e' la chiave intera (rowid)
COLONNE_APPUNTI = {'richieste_partite': {'id': 'INTEGER', 'azione': 'TEXT', 'partita': 'INTEGER', 'altra': 'INTEGER',
                                         'evento': 'INTEGER'},
                   'appunti': {'tipo': 'TEXT'}, 'disegni': {}, 'spunte': {}}
CHIAVE_APPUNTI = {'richieste_partite': 'id'}
# i byte che la VFS unix di SQLite blocca (os_unix.c): PENDING_BYTE, e da PENDING_BYTE+2 i 510 byte del lucchetto
# condiviso. Chi legge li blocca in lettura; chi scrive, per portare le pagine nel file, in scrittura
SQLITE_PENDING = 0x40000000
SQLITE_CONDIVISO, SQLITE_CONDIVISO_LUNGO = SQLITE_PENDING + 2, 510
# le condizioni che dentro un 'tutte' si possono contare per la barra di avanzamento ('2 su 3'): quelle che si
# accumulano; le altre (luogo, compagnia, veicolo, karma, 'non'...) valgono per un momento e la barra ballerebbe
CUMULABILI = {'flag', 'oggetto', 'oggetti', 'quantita', 'collezione', 'posseduti', 'profondita', 'stat',
              'livello_personaggio', 'traguardo', 'punti', 'traversata', 'conteggio', 'chiesto', 'detto', 'passo'}
# con del tempo di gioco che il diario non ha visto (memoria 'tempo_non_visto', vedi l'intestazione) le condizioni sulla
# storia vista dal diario sono solo un limite inferiore (incerta()): i tipi qui sotto e le statistiche di 'stat' tranne
# quelle che si leggono dallo stato (i giorni dalla data, il finale, gli abitanti conosciuti dai flag di dialogo)
STORIA = {'traguardo', 'traguardi', 'posseduti', 'punti', 'profondita', 'traversata', 'conteggio', 'chiesto', 'detto', 'passo',
          'capitoli'}
STAT_DELLO_STATO = {'giorni', 'finale', 'png_conosciuti'}
MAX_NON_VISTO = 20        # tratti di tempo non visto che la memoria ricorda (ne basta uno a cambiare le cose)
# Il diario in gioco (F5.7, proposta 28 di PROGETTO_F5.md; il formato, per il motore, in studio/TELEMETRIA.md §9): un
# file di testo in privato/, riscritto quando cambia, che la ScummVM di scummvm-it mostra nella pergamena dei messaggi,
# pagina per pagina come i libri (DiarioGioco)
DIARIO_GIOCO = 'diario_gioco.txt'
LARGHEZZA_DIARIO = 17     # colonne della pergamena dei messaggi nello stile originale (MSGSCROLL_U6_WIDTH, glifi 8x8)
RIGHE_CRONACA = 30        # le ultime righe significative della cronaca
# le righe della cronaca che il diario in gioco salta: quelle di sessione con i loro conti (il resoconto, i record, che il
# cronista annuncia di solito alla chiusura e che misurano il giocatore piu' che la storia), le schermate e l'apertura
# della partita; e le righe 'gia' compiuto prima del diario' (GIA), il riepilogo di cio' che la partita portava con se'
NON_NEL_DIARIO = ('sessione', 'resoconto', 'schermata', 'partita', 'record')
MAX_VOCE_DIARIO = 320     # caratteri al piu' di una riga della cronaca, di un titolo, di un passo o di un indizio
MAX_RIGHE_DIARIO = 3000   # righe al piu' del file (con le voci tagliate a MAX_VOCE_DIARIO non ci si arriva)
MAX_DIARIO = 1 << 20      # il diario che c'e' sul disco si rilegge (per non riscriverlo uguale) solo sotto questa misura
MAX_INDIZI = 4 << 20      # dati/indizi.json oltre questa misura non si legge
MAX_SPUNTE = 100000       # spunte dei passi lette al piu' dagli appunti
SPOILER_DI_SERIE = 1      # «Prudente», come il sito (api.php) quando nessuno ha scelto
CHIAVE_PASSO = re.compile(r'^[a-z0-9_]+/[a-z0-9_]+$')   # 'missione/passo', come le spunte che il sito accetta
# I caratteri che la pergamena dei messaggi stampa come sono: l'ASCII stampabile tranne i segni che lei, il font o il
# disegno usano per altro (* l'attesa di un tasto, < > le rune, ` la maiuscola, @ la parola evidenziata, \t; nel font
# italiano [ ] | { _ = sono le lettere accentate, traduzione/charset.tsv) e qualche segno da evitare (} ~ ^ \, e % per un
# motore che passasse il testo da un printf); piu' le sei accentate, che il file porta in ISO-8859-1 e il motore riporta
# ai byte del font. Tutto il resto si traslittera (SOSTITUZIONI_DIARIO, poi la lettera senza segni) o si toglie
VIETATI_DIARIO = '*<>`@[]|{}_=\\^~%'
CARATTERI_DIARIO = frozenset(chr(c) for c in range(0x20, 0x7f) if chr(c) not in VIETATI_DIARIO) | frozenset('àèéìòù')
SOSTITUZIONI_DIARIO = {
    # niente È maiuscola nel font: E', come si faceva sui computer dell'epoca (traduzione/glossario.md)
    'À': "A'", 'È': "E'", 'É': "E'", 'Ì': "I'", 'Ò': "O'", 'Ù': "U'", 'Á': "A'", 'Í': "I'", 'Ó': "O'", 'Ú': "U'",
    'á': 'à', 'í': 'ì', 'ó': 'ò', 'ú': 'ù', 'ß': 'ss', 'æ': 'ae', 'Æ': 'Ae', 'œ': 'oe', 'Œ': 'Oe', 'ø': 'o', 'Ø': 'O',
    '«': '"', '»': '"', '“': '"', '”': '"', '„': '"', '″': '"', '‹': "'", '›': "'", '‘': "'", '’': "'", '‚': "'",
    '`': "'", '´': "'", '′': "'", '…': '...', '–': '-', '—': '-', '−': '-', '‐': '-', '‑': '-', '·': '-', '•': '-',
    '[': '(', ']': ')', '{': '(', '}': ')', '<': '(', '>': ')', '|': '/', '\\': '/', '_': ' ', '=': '-', '~': '-',
    '^': ' ', '*': ' ', '@': ' ', '%': ' per cento', '°': 'o', '×': 'x', '€': ' euro',
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS partite (id INTEGER PRIMARY KEY AUTOINCREMENT, avatar TEXT NOT NULL,
    motore TEXT, inizio TEXT NOT NULL, ultimo TEXT NOT NULL, impronta TEXT, unita_in INTEGER);
CREATE TABLE IF NOT EXISTS eventi (id INTEGER PRIMARY KEY AUTOINCREMENT, partita INTEGER NOT NULL,
    reale TEXT NOT NULL, gioco TEXT, tipo TEXT NOT NULL, testo TEXT NOT NULL, x INTEGER, y INTEGER, z INTEGER, rif TEXT,
    mondo TEXT, annullata INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS traguardi (partita INTEGER NOT NULL, traguardo TEXT NOT NULL, reale TEXT NOT NULL,
    gioco TEXT, mondo TEXT, PRIMARY KEY (partita, traguardo));
CREATE TABLE IF NOT EXISTS passi (partita INTEGER NOT NULL, quest TEXT NOT NULL, passo TEXT NOT NULL,
    reale TEXT NOT NULL, gioco TEXT, escluso INTEGER NOT NULL DEFAULT 0, mondo TEXT, PRIMARY KEY (partita, quest, passo));
CREATE TABLE IF NOT EXISTS passi_annullati (partita INTEGER NOT NULL, quest TEXT NOT NULL, passo TEXT NOT NULL,
    reale TEXT NOT NULL, gioco TEXT, escluso INTEGER NOT NULL DEFAULT 0, mondo TEXT, annullato_reale TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS passi_annullati_partita ON passi_annullati (partita, quest, passo);
CREATE TABLE IF NOT EXISTS traguardi_annullati (partita INTEGER NOT NULL, traguardo TEXT NOT NULL, reale TEXT NOT NULL,
    gioco TEXT, aiuti INTEGER NOT NULL DEFAULT 0, mondo TEXT, annullato_reale TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS traguardi_annullati_partita ON traguardi_annullati (partita, traguardo);
CREATE TABLE IF NOT EXISTS memoria (partita INTEGER NOT NULL, chiave TEXT NOT NULL, valore TEXT NOT NULL,
    PRIMARY KEY (partita, chiave));
CREATE TABLE IF NOT EXISTS richieste_eseguite (id INTEGER PRIMARY KEY, eseguita TEXT NOT NULL, esito TEXT NOT NULL,
    dettaglio TEXT NOT NULL DEFAULT '', partita_nuova INTEGER);
CREATE INDEX IF NOT EXISTS eventi_partita ON eventi (partita, id);
"""


class Rifiuto(Exception):
    """Una richiesta del sito che non si puo' applicare: il messaggio e' il motivo, per chi gioca."""


class AppuntiIlleggibili(Exception):
    """appunti.sqlite non si legge: rovinato, troppo grande, non un file regolare, uno schema che non e' quello del sito.
    Si riprova solo quando il file cambia."""


class AppuntiOccupati(AppuntiIlleggibili):
    """Una scrittura del sito in corso (o interrotta, e la sistemera' il prossimo accesso del sito): si riprova presto."""


# ----- appunti del sito, in sola lettura e senza fidarsi (vedi MAX_APPUNTI) --------------------------------------------
def apri_appunti(privato):
    """(cartella privato/appunti, appunti.sqlite) come descrittori aperti senza seguire link simbolici e senza bloccarsi
    su una FIFO; (None, None) se manca l'una o l'altro. AppuntiIlleggibili se non sono una cartella e un file regolare."""
    try:
        dfd = os.open(os.path.join(privato, 'appunti'), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    except FileNotFoundError:
        return None, None
    except OSError as e:
        raise AppuntiIlleggibili('la cartella degli appunti non si apre (%s)' % (e.strerror or e))
    try:
        fd = os.open('appunti.sqlite', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, dir_fd=dfd)
    except FileNotFoundError:
        os.close(dfd)
        return None, None
    except OSError as e:
        os.close(dfd)
        raise AppuntiIlleggibili('appunti.sqlite non si apre (%s)' % (e.strerror or e))
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        os.close(dfd)
        raise AppuntiIlleggibili('appunti.sqlite non e\' un file regolare')
    return dfd, fd


def lucchetto_condiviso(fd):
    """Il lucchetto SHARED di SQLite (unixLock di os_unix.c): PENDING in lettura, poi i byte condivisi, poi via PENDING.
    False se chi scrive ha PENDING o EXCLUSIVE."""
    try:
        fcntl.lockf(fd, fcntl.LOCK_SH | fcntl.LOCK_NB, 1, SQLITE_PENDING)
    except OSError:
        return False
    try:
        fcntl.lockf(fd, fcntl.LOCK_SH | fcntl.LOCK_NB, SQLITE_CONDIVISO_LUNGO, SQLITE_CONDIVISO)
        return True
    except OSError:
        return False
    finally:
        fcntl.lockf(fd, fcntl.LOCK_UN, 1, SQLITE_PENDING)


def giornale_presente(dfd):
    """Un -journal non vuoto (o che non e' un file regolare): una scrittura in corso o interrotta."""
    try:
        st = os.stat('appunti.sqlite-journal', dir_fd=dfd, follow_symlinks=False)
    except FileNotFoundError:
        return False
    return not stat.S_ISREG(st.st_mode) or st.st_size > 0


def copia_appunti(dfd, fd):
    """I byte di appunti.sqlite presi in modo coerente: col lucchetto condiviso e senza un giornale da applicare."""
    fine = time.monotonic() + ATTESA_APPUNTI
    while True:
        if os.fstat(fd).st_size > MAX_APPUNTI:
            raise AppuntiIlleggibili('appunti.sqlite supera %d MB' % (MAX_APPUNTI >> 20))
        if lucchetto_condiviso(fd):
            try:
                if not giornale_presente(dfd):
                    pezzi, pos = [], 0
                    while True:
                        b = os.pread(fd, 1 << 20, pos)
                        if not b:
                            return b''.join(pezzi)
                        pos += len(b)
                        if pos > MAX_APPUNTI:
                            raise AppuntiIlleggibili('appunti.sqlite supera %d MB' % (MAX_APPUNTI >> 20))
                        pezzi.append(b)
            finally:
                fcntl.lockf(fd, fcntl.LOCK_UN, SQLITE_CONDIVISO_LUNGO, SQLITE_CONDIVISO)
        if time.monotonic() > fine:
            raise AppuntiOccupati('appunti.sqlite occupato da una scrittura del sito')
        time.sleep(0.05)


def apri_copia(dati):
    """La copia di appunti.sqlite aperta in memoria, in sola lettura e con un tempo massimo per ogni cosa che le si
    chiede; lo schema e' gia' controllato (controlla_schema()). Un file vuoto e' un database senza tabelle."""
    if dati and dati[:16] != b'SQLite format 3\x00':
        raise AppuntiIlleggibili('appunti.sqlite non e\' un database SQLite')
    if dati and (dati[18] == 2 or dati[19] == 2):
        raise AppuntiIlleggibili('appunti.sqlite e\' in modalita\' WAL (il sito non la usa): la copia del solo file non basta')
    db = sqlite3.connect(':memory:')
    try:
        for nome, valore in (('SQLITE_DBCONFIG_DEFENSIVE', True), ('SQLITE_DBCONFIG_TRUSTED_SCHEMA', False)):
            if hasattr(sqlite3, nome) and hasattr(db, 'setconfig'):
                db.setconfig(getattr(sqlite3, nome), valore)
        if hasattr(db, 'setlimit'):
            db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, LUNGO_APPUNTI)
        fine = time.monotonic() + TEMPO_APPUNTI
        db.set_progress_handler(lambda: time.monotonic() > fine, 1000)
        if dati:
            db.deserialize(dati)
        for pragma in ('query_only = ON', 'trusted_schema = OFF', 'temp_store = MEMORY', 'cell_size_check = ON'):
            db.execute('PRAGMA ' + pragma)
        if dati:
            esito = db.execute('PRAGMA quick_check(1)').fetchone()
            if not esito or esito[0] != 'ok':
                raise AppuntiIlleggibili('appunti.sqlite rovinato (%s)' % (esito[0] if esito else '?'))
        controlla_schema(db)
        return db
    except sqlite3.Error as e:
        db.close()
        raise AppuntiIlleggibili('appunti.sqlite illeggibile (%s)' % e)
    except BaseException:
        db.close()
        raise


def controlla_schema(db):
    """Lo schema della copia e' quello che scrive il sito? Niente viste ne' trigger, e le tabelle che il cronista legge
    (COLONNE_APPUNTI) sono tabelle vere, con le colonne che si usano, senza colonne calcolate o nascoste.
    AppuntiIlleggibili altrimenti. Una tabella che manca va bene: vuol dire nessuna riga."""
    oggetti = db.execute('SELECT type, name, sql FROM sqlite_master').fetchall()
    for tipo, nome, _ in oggetti:
        if tipo not in ('table', 'index'):
            raise AppuntiIlleggibili('lo schema degli appunti ha %s «%s», che il sito non crea' % (tipo, str(nome)[:60]))
    for t, usate in COLONNE_APPUNTI.items():
        difetto = difetto_tabella(db, t, usate, CHIAVE_APPUNTI.get(t))
        if difetto:
            raise AppuntiIlleggibili(difetto)


def difetto_tabella(db, t, usate, chiave=None):
    """Che cosa non va nella tabella t della copia degli appunti, per chi ne usa le colonne usate ({nome: tipo}) e, se
    data, vuole quella chiave primaria: None se va bene o se la tabella non c'e' (nessuna riga). Una tabella vera
    (CREATE TABLE, non virtuale), con le colonne usate del tipo dichiarato in api.php e senza colonne calcolate o
    nascoste. Le viste e i trigger li esclude controlla_schema(), per tutto il file."""
    tabelle = [r[0] for r in db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (t,))]
    if not tabelle:
        return None
    sql = ' '.join(str(tabelle[0] or '').split()).upper()
    if len(tabelle) != 1 or not sql.startswith('CREATE TABLE '):
        return '«%s» degli appunti non e\' una tabella come quelle del sito' % t
    colonne = {r[1]: (str(r[2] or '').upper(), r[5], r[6]) for r in
               db.execute('SELECT cid, name, type, "notnull", dflt_value, pk, hidden FROM pragma_table_xinfo(?)', (t,))}
    if any(c[2] for c in colonne.values()):
        return '«%s» degli appunti ha colonne calcolate o nascoste' % t
    strane = [c for c, tipo in usate.items() if c not in colonne or colonne[c][0] != tipo]
    if strane:
        return 'in «%s» degli appunti mancano o sono diverse le colonne %s' % (t, ', '.join(strane))
    if chiave and [c for c, v in colonne.items() if v[1]] != [chiave]:
        return 'in «%s» degli appunti la chiave non e\' «%s»' % (t, chiave)
    return None


def ha_tabella(db, nome):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (nome,)).fetchone() is not None


# il gioco comincia il 4 luglio 161 alle 8: i giorni in Britannia si contano per data da quel
# giorno, come fa il finale (ending.lua), e non dalla prima riga del diario
GIORNO_INIZIO = minuti_di_gioco({'data': '7-04-0161', 'ora': '00:00'}) // (24 * 60)


def giorni_di(gioco):
    """I giorni in Britannia a una data di gioco 'M-GG-AAAA HH:MM' (la colonna 'gioco' degli eventi),
    contati come in confronta(); None se la data e' illeggibile o anteriore all'inizio del gioco."""
    data, _, ora = (gioco if isinstance(gioco, str) else '').partition(' ')
    giorno = minuti_di_gioco({'data': data, 'ora': ora}) // (24 * 60)
    return giorno - GIORNO_INIZIO if giorno >= GIORNO_INIZIO else None


def nascita(mem, gioco, reale):
    """Le chiavi del primo stato di una partita, alla data di gioco 'gioco' (vedi l'intestazione): 'giorni_iniziali',
    'visto_fino' (che non torna indietro) e, se il diario non l'ha vista cominciare, il tratto 'inizio' di
    'tempo_non_visto' (al posto di quello che c'era). Restituisce mem."""
    mem['giorni_iniziali'] = giorni_di(gioco) or 0
    m = minuti_del_gioco(gioco)
    visto = intero(mem.get('visto_fino'))
    mem['visto_fino'] = max(m, visto or 0) or None
    voci = [x for x in mem.get('tempo_non_visto') or [] if isinstance(x, dict) and x.get('perche') != 'inizio']
    if not telemetria.dal_principio(gioco):
        voci.insert(0, {'da': None, 'a': gioco, 'reale': reale, 'perche': 'inizio'})
    mem['tempo_non_visto'] = voci
    return mem


def copre(intervalli, da, a):
    """Gli intervalli [m0, m1] di minuti di gioco coprono il tratto da 'da' ad 'a' senza buchi di SALTO_NON_VISTO o piu'."""
    punto = da
    for m0, m1 in sorted(intervalli):
        if m1 <= punto:
            continue
        if m0 - punto >= telemetria.SALTO_NON_VISTO:
            return False
        punto = m1
        if punto >= a:
            break
    return a - punto < telemetria.SALTO_NON_VISTO


def visto_da(voce, intervalli, mem):
    """Il tratto di tempo non visto 'voce' di una partita e' coperto dagli intervalli di gioco che un'altra (con la
    memoria mem) ha visto nelle sue sessioni: unendole, non manca piu'. Il tratto 'inizio' lo copre solo una partita
    che ha visto cominciare il gioco."""
    a = minuti_del_gioco(voce.get('a'))
    if voce.get('da') is None:
        nv = mem.get('tempo_non_visto')
        if not isinstance(nv, list) or any(isinstance(x, dict) and x.get('perche') == 'inizio' for x in nv):
            return False
        da = telemetria.INIZIO_GIOCO
    else:
        da = minuti_del_gioco(voce.get('da'))
    return bool(a and da and intervalli) and copre(intervalli, da, a)


def nuovo_inizio(s, p):
    """La data torna a quella di partenza del gioco, con la partita gia' avanti (piu' di un'ora: lo stato da solo non
    distingue una partita nuova da un salvataggio dei primi minuti)."""
    return (minuti_di_gioco(s) < minuti_di_gioco(p) - 60 and s.get('data') == '7-04-0161'
            and s.get('ora', '99') < '08:10')


# l'avvio del gioco: la partita comincia il 4 luglio 161 alle 8:00 (SaveGame::load_new()), e i primi SOGLIA_VUOTA minuti
# di gioco sono la stessa finestra di nuovo_inizio() (prima delle 8:10). Una partita che non ne e' mai uscita e' vuota
# (Cronista.partita_vuota()): una partita nuova del motore la riprende invece di aprirne un'altra
AVVIO = minuti_di_gioco({'data': '7-04-0161', 'ora': '08:00'})
SOGLIA_VUOTA = 10


def da_capo(s):
    """Il mondo in memoria viene da una partita nuova del motore: "nuova":1 (SaveGame::load_new(), TELEMETRIA.md
    §5), che vale in ogni stato di quel mondo, fino al caricamento seguente."""
    return isinstance(s, dict) and intero(s.get('nuova')) == 1


def inizio_del_viaggio(s, prec=None):
    """Lo stato apre una sessione all'avvio di una partita nuova del motore: il suo mondo viene da capo (da_capo()), il
    tempo di gioco e' ancora nei primi SOGLIA_VUOTA minuti dall'AVVIO (un cronista riavviato piu' avanti non fa
    ricominciare niente) e prec, l'ultimo stato della partita, non e' dello stesso mondo (da capo anche
    lui, stesso mondo, registro.mondo(), e non piu' avanti nel tempo di gioco): una sessione riaperta sulla
    stessa partita nuova la riprende. Decide solo la riga che apre la sessione,
    «Comincia il viaggio» invece di «Riprendi il viaggio» (apri_sessione()): la partita la scelgono le regole di sempre
    (scegli_partita())."""
    if not da_capo(s) or not AVVIO <= minuti_di_gioco(s) < AVVIO + SOGLIA_VUOTA:
        return False
    return not (da_capo(prec) and registro.mondo(prec) == registro.mondo(s)
                and minuti_di_gioco(prec) <= minuti_di_gioco(s))


def nome_avatar(s):
    """Il nome dell'Avatar, cioe' dell'attore 1: le ScummVM piu' vecchie scrivevano in 'nome' quello
    del personaggio controllato (modalita' solo, sonno, paralisi)."""
    return next((m['nome'] for m in s.get('compagnia') or [] if m.get('n') == 1 and m.get('nome')), None) \
        or s.get('nome') or '?'


def arrivo(l):
    """'a Britain', 'al Codex', 'alla Grotta dei Ragni'... (campo 'arrivo' di luoghi.json)."""
    return l.get('arrivo') or 'a ' + l['nome']


def ritratto_di(s):
    """Il ritratto dell'Avatar nello stato, come Portrait::get_avatar_portrait_num() (il byte 0x1c72
    di OBJLIST meno 1 se non e' 0): None se manca o se non e' uno dei
    dodici, cosi' un valore strano non apre partite e non entra nell'impronta."""
    r = intero((s or {}).get('ritratto'))
    return r if r is not None and 0 <= r < RITRATTI else None


def numero(v):
    """Un numero di partita o di evento letto dagli appunti: intero, o testo di sole cifre."""
    if isinstance(v, str) and v.strip().isascii() and v.strip().isdigit():
        return int(v)
    return intero(v)


def leggi_json(v):
    try:
        v = json.loads(v) if isinstance(v, str) else None
    except ValueError:
        return None
    return v if isinstance(v, dict) else None


def scrivi_json(v):
    return json.dumps(v, ensure_ascii=False)


def attributi(s):
    """Forza, destrezza e intelligenza dell'Avatar nello stato, se ci sono tutte e tre."""
    a = next((m for m in s.get('compagnia') or [] if isinstance(m, dict) and m.get('n') == 1), None)
    if a and all(intero(a.get(k)) is not None for k in ('for', 'des', 'int')):
        return {k: a[k] for k in ('for', 'des', 'int')}
    return None


def ammette(impronta, ritratto):
    """Una partita accetta uno stato se non ne conosce ancora i ritratti o se fra i suoi c'e' quello
    dello stato (gli attributi non si usano: si registrano soltanto)."""
    noti = (impronta or {}).get('ritratti') or []
    return ritratto is None or not noti or ritratto in noti


def unione(a, b):
    """Gli elementi di a, poi quelli di b che mancano, nell'ordine e senza doppioni."""
    tutti = []
    for x in list(a or []) + list(b or []):
        if x not in tutti:
            tutti.append(x)
    return tutti


# onda 3: i ricordi, cio' che la partita ha fatto o visto almeno una volta (la memoria che dice «per la prima volta»), uno
# per uno: ('luoghi', 'Britain'), ('conosciuti', 5), ('coppie', 151, 0), ('profondita', 'deceit', 2)... Di ognuno la
# memoria 'nascite' tiene quando e' nato (il mondo del motore, il tempo di gioco e quello reale), cosi' un caricamento
# che annulla quel tratto lo fa scordare (Cronista.rivedi_ricordi()) e la seconda volta torna a essere la prima
ELENCHI_RICORDI = ('luoghi', 'conosciuti', 'oggetti', 'reazioni', 'incantesimi', 'compagni', 'meditati', 'rossi', 'lunari',
                   'discese_shamino', 'libro')
MAX_NASCITE = 6           # nascite ricordate per ricordo (una per tratto in cui e' nato, le ultime)
# le righe del diario che dicono quando e' nato un ricordo, per le partite di prima dell'onda 3 (semina_nascite())
RIGHE_DEI_RICORDI = {'luogo': ('luoghi',), 'incontro': ('conosciuti',), 'oggetto': ('oggetti', 'obj'), 'reazione': ('reazioni',)}


def ricordi(mem):
    """I ricordi della memoria di una partita, come insieme di tuple."""
    r = {(k, v) for k in ELENCHI_RICORDI for v in mem.get(k) or [] if isinstance(v, (int, str))}
    r |= {('traversate', x[0], x[1]) for x in mem.get('traversate') or [] if isinstance(x, list) and len(x) == 2}
    pos = mem.get('posseduti') or {}
    r |= {('obj', o) for o in pos.get('obj') or []}
    r |= {('coppie', x[0], x[1]) for x in pos.get('coppie') or [] if isinstance(x, list) and len(x) == 2}
    r |= {('punti', k, i) for k, v in (mem.get('punti') or {}).items() for i in v}
    r |= {('profondita', k, z) for k, v in (mem.get('profondita') or {}).items() if intero(v) for z in range(1, v + 1)}
    return r


def ricordo_di(k):
    """Il ricordo di una chiave di 'nascite' (la sua tupla in JSON), o None se la chiave non si legge."""
    try:
        r = json.loads(k)
    except ValueError:
        return None
    return tuple(r) if isinstance(r, list) and len(r) >= 2 and all(isinstance(x, (int, str)) for x in r) else None


def ricorda(mem, r):
    """Il ricordo r torna nella memoria."""
    k = r[0]
    if k == 'profondita':
        mem[k][r[1]] = max(mem[k].get(r[1], 0), r[2])
        return
    if k == 'punti':
        mem[k][r[1]] = sorted(set(mem[k].get(r[1], [])) | {r[2]})
        return
    lista = mem['posseduti'][k] if k in ('obj', 'coppie') else mem.setdefault(k, [])
    v = r[1] if len(r) == 2 else [r[1], r[2]]
    if v not in lista:
        lista.append(v)


def scorda(mem, r):
    """Il ricordo r esce dalla memoria."""
    k = r[0]
    if k == 'profondita':
        if mem[k].get(r[1], 0) >= r[2]:
            mem[k][r[1]] = r[2] - 1
            if r[2] <= 1:
                del mem[k][r[1]]
        return
    if k == 'punti':
        mem[k][r[1]] = [i for i in mem[k].get(r[1], []) if i != r[2]]
        if not mem[k][r[1]]:
            del mem[k][r[1]]
        return
    lista = mem['posseduti'][k] if k in ('obj', 'coppie') else mem.get(k) or []
    v = r[1] if len(r) == 2 else [r[1], r[2]]
    while v in lista:
        lista.remove(v)


def conosciuti_vissuti(conosciuti, nascite):
    """Gli abitanti che la partita ha conosciuto in tutto il vissuto, anche nei tratti annullati: e' con questi che si
    riconosce a quale partita va uno stato (un salvataggio di un tratto annullato e' sempre suo)."""
    tutti = {n for n in conosciuti or [] if isinstance(n, int)}
    for k in nascite or {}:
        r = ricordo_di(k)
        if r and r[0] == 'conosciuti' and intero(r[1]) is not None:
            tutti.add(r[1])
    return tutti


def fondi_nascite(ma, mb):
    """Le nascite di due partite che si uniscono: insieme quelle dello stesso ricordo; un ricordo che una delle due ha senza
    sapere da quando resta senza nascite (non si scorda mai)."""
    na, nb = ma.get('nascite') or {}, mb.get('nascite') or {}
    senza = {scrivi_json(list(r)) for m, n in ((ma, na), (mb, nb)) for r in ricordi(m) if scrivi_json(list(r)) not in n}
    return {k: ((na.get(k) or []) + (nb.get(k) or []))[-MAX_NASCITE:] for k in set(na) | set(nb) if k not in senza}


def ricalcola_derivate(mem, abitanti):
    """Le statistiche che discendono dalla memoria (luoghi, livelli visti, abitanti conosciuti)."""
    st, luoghi = mem.setdefault('stat', {}), set(mem.get('luoghi') or [])
    st['luoghi_visitati'] = len(mem.get('luoghi') or [])
    st['citta_visitate'] = len(CITTA & luoghi)
    st['dungeon_visitati'] = len(DUNGEON & luoghi)
    st['livelli_visti'] = sum(1 for z in range(6) if st.get('livelli_' + str(z)))
    st['png_conosciuti'] = sum(1 for n in mem.get('conosciuti') or [] if n in abitanti)
    derivate_nuove(mem)


def derivate_nuove(mem):
    """Le statistiche di F5.2 che discendono dalle chiavi della memoria: compagni diversi, santuari dove
    si e' meditato, destinazioni diverse dei portali rossi e lunari, grandi sotterranei in cui si e' scesi
    con Shamino, uccisioni stimate dall'esperienza (in tutto, e specie con almeno un caso)."""
    st = mem.setdefault('stat', {})
    st['compagni_diversi'] = len(mem.get('compagni') or [])
    st['meditazioni'] = len(mem.get('meditati') or [])
    st['portali_rossi_distinti'] = len(mem.get('rossi') or [])
    st['portali_blu_distinti'] = len(mem.get('lunari') or [])
    st['discese_con_shamino'] = len(mem.get('discese_shamino') or [])
    u = [v for v in (mem.get('uccisioni_stimate') or {}).values() if isinstance(v, int)]
    st['uccisioni_stimate'] = sum(u)
    st['specie_abbattute'] = sum(1 for v in u if v > 0)


def fondi_memorie(ma, mb, prec_da_a, abitanti):
    """La memoria di B dopo che A vi confluisce: luoghi, conosciuti, oggetti e cio' che vi e' entrato
    senza riga per unione; livello ed esperienza gia' contata per attore, il massimo; le statistiche
    come dicono STAT_SOMMA e STAT_DERIVATE; lo stato precedente (e i caduti, che lo accompagnano) della
    partita giocata piu' di recente; la sessione e' quella di B (quella di A e' gia' chiusa). Le chiavi
    che non conosciamo restano quelle di B."""
    f = dict(ma)
    f.update(mb)
    for k in ('luoghi', 'conosciuti', 'oggetti', 'senza_riga', 'traversate', 'incantesimi', 'compagni', 'meditati',
              'rossi', 'lunari', 'discese_shamino', 'reazioni') + (('libro',) if 'libro' in ma or 'libro' in mb else ()):
        f[k] = unione(mb.get(k), ma.get(k))
    for k in ('liv', 'esp', 'profondita'):
        f[k] = dict(ma.get(k) or {})
        for n, v in (mb.get(k) or {}).items():
            f[k][n] = max(v, f[k].get(n, v))
    # uccisioni stimate: si sommano, come i contatori; punti toccati e oggetti posseduti: l'unione
    f['uccisioni_stimate'] = dict(ma.get('uccisioni_stimate') or {})
    for n, v in (mb.get('uccisioni_stimate') or {}).items():
        f['uccisioni_stimate'][n] = f['uccisioni_stimate'].get(n, 0) + v
    f['punti'] = {c: sorted(set((ma.get('punti') or {}).get(c, [])) | set((mb.get('punti') or {}).get(c, [])))
                  for c in set(ma.get('punti') or {}) | set(mb.get('punti') or {})}
    pa, pb = ma.get('posseduti') or {}, mb.get('posseduti') or {}
    f['posseduti'] = {'obj': unione(pb.get('obj'), pa.get('obj')), 'coppie': unione(pb.get('coppie'), pa.get('coppie'))}
    f['avanzamento'] = {}            # si ricalcola (avanzamento_di())
    f['nascite'] = fondi_nascite(ma, mb)                                 # onda 3: i ricordi e i caricamenti
    f['finale_stato'] = mb.get('finale_stato') or ma.get('finale_stato')     # onda 3: la fotografia del finale
    if isinstance((f['finale_stato'] or {}).get('compagni'), list):
        # chi ha viaggiato nell'altra parte della storia ha viaggiato con lo stesso Avatar (chi si e' unito solo dopo il finale lo
        # toglie il sito, dalla sua prima riga)
        altra = ma if mb.get('finale_stato') else mb
        f['finale_stato'] = dict(f['finale_stato'], compagni=sorted(set(f['finale_stato']['compagni']) | set(altra.get('compagni') or [])))
    if 'voci' in ma or 'voci' in mb:     # onda 2: le voci di taverna dei due, un giorno una volta (vale B)
        f['voci'] = diario_extra.fondi_voci(ma.get('voci'), mb.get('voci'))
    f['notte_reale'] = max(ma.get('notte_reale') or '', mb.get('notte_reale') or '') or None
    f['finale_motore'] = mb.get('finale_motore') or ma.get('finale_motore')
    # F5.6: chi ha seguito la partita (aggregati.registro_parziale()): le sessioni del motore delle due, e il segno di un
    # tratto senza registro se l'aveva una delle due (una partita senza la chiave e' di prima della F5.6)
    if 'registro' in ma or 'registro' in mb:
        ra, rb = ma.get('registro'), mb.get('registro')
        f['registro'] = {'sessioni': unione((rb or {}).get('sessioni'), (ra or {}).get('sessioni')),
                         'senza': 1 if any(not isinstance(r, dict) or r.get('senza') for r in (ra, rb)) else 0}
    # tempo non visto: i tratti delle due (unisci() toglie quelli che le sessioni dell'altra coprono); i giorni al primo
    # stato sono quelli della partita cominciata prima, i minuti di gioco visti il piu' avanti dei due
    f['tempo_non_visto'] = [x for x in (ma.get('tempo_non_visto') or []) + (mb.get('tempo_non_visto') or [])
                            if isinstance(x, dict)]
    iniziali = [v for v in (intero(ma.get('giorni_iniziali')), intero(mb.get('giorni_iniziali'))) if v is not None]
    f.pop('giorni_iniziali', None)
    if iniziali:
        f['giorni_iniziali'] = min(iniziali)
    f['visto_fino'] = max(intero(ma.get('visto_fino')) or 0, intero(mb.get('visto_fino')) or 0) or None
    # valutati: cio' che l'una o l'altra ha gia' valutato (vedi valuta_catalogo()); i contatori nuovi contano per la
    # partita fusa dal piu' tardi dei due istanti (se una delle due non li ha avuti da sempre)
    va, vb = ma.get('valutati'), mb.get('valutati')
    if isinstance(va, dict) or isinstance(vb, dict):
        va, vb = va if isinstance(va, dict) else {}, vb if isinstance(vb, dict) else {}
        f['valutati'] = {k: sorted(set(va.get(k) or []) | set(vb.get(k) or [])) for k in VALUTATI}
    dal = max(ma.get('contatori_dal') or '', mb.get('contatori_dal') or '')
    f.pop('contatori_dal', None)
    if dal:
        f['contatori_dal'] = dal
    sa, sb = ma.get('stat') or {}, mb.get('stat') or {}
    st = {}
    for k in set(sa) | set(sb):
        va, vb = sa.get(k, 0), sb.get(k, 0)
        if not all(isinstance(v, (int, float)) for v in (va, vb)):
            st[k] = sb[k] if k in sb else sa[k]
        else:
            st[k] = va + vb if k in STAT_SOMMA else max(va, vb)
    f['stat'] = st
    da, altra = (ma, mb) if prec_da_a else (mb, ma)
    if not da.get('prec'):
        da, altra = altra, da
    f['prec'] = da.get('prec')
    f['caduti'] = list(da.get('caduti') or [])
    f['discesa'] = da.get('discesa')     # la discesa in corso e' dello stato precedente
    f['sessione'] = mb.get('sessione')
    f['telemetria'] = mb.get('telemetria') or {}     # stato della sessione di B (quella di A e' chiusa)
    completa_memoria(f)
    ricalcola_derivate(f, abitanti)
    return f


def contatori_dagli_eventi(eventi, taglio, reale_taglio):
    """I contatori che il diario permette di ricostruire, per le due parti di una divisione: prima
    dell'evento 'taglio' e da li' in poi. Le sessioni sono le riprese; il tempo di gioco va dalla
    ripresa alla chiusura, e una sessione a cavallo del taglio lo divide all'istante dell'evento;
    una ripresa senza chiusura (la sessione in corso, o una mai chiusa) non ne da'. Ogni evento sta
    dalla parte del suo id, ma riprese e chiusure si accoppiano in ordine di tempo reale: una
    sessione chiusa in ritardo (chiudi_sospesa, carica_memoria) ha un id piu' alto delle sessioni
    venute dopo, e dopo un'unione quelle delle due partite si alternano, mai sovrapposte nel tempo."""
    parti = ({k: 0 for k in STAT_DAGLI_EVENTI}, {k: 0 for k in STAT_DAGLI_EVENTI})
    t_taglio = secondi(reale_taglio)
    aperta = None                 # (id, istante) dell'ultima ripresa senza chiusura
    for eid, reale, tipo, testo, *_ in sorted(eventi, key=lambda e: (e[1] or '', e[0])):
        p = parti[eid >= taglio]
        if tipo == 'sessione' and testo.startswith(APRE_SESSIONE):
            p['sessioni'] += 1
            aperta = (eid, secondi(reale))
        elif tipo == 'sessione' and testo.startswith(CHIUDE_SESSIONE) and aperta:
            (id0, t0), t1 = aperta, secondi(reale)
            aperta = None
            if t0 is None or t1 is None or t1 < t0:
                continue
            if id0 < taglio <= eid and t_taglio is not None:
                m = min(max(t_taglio, t0), t1)
                parti[0]['secondi_di_gioco'] += int(m - t0)
                parti[1]['secondi_di_gioco'] += int(t1 - m)
            else:
                p['secondi_di_gioco'] += int(t1 - t0)
        elif tipo == 'morte':
            if testo == T_CADE:
                p['morti'] += 1
            elif testo in RISORGE:
                p['resurrezioni'] += 1
            elif testo.endswith(T_CADUTO):
                p['compagni_caduti'] += 1
        elif tipo == 'viaggio':
            if testo in ROSSO:
                p['portali_rossi'] += 1
            elif testo in LUNARE:
                p['portali_lunari'] += 1
    return parti


class Cronista:
    def __init__(self, sito):
        self.sito = sito
        privato = os.path.join(sito, 'privato')
        self.privato = privato
        self.vivo = os.path.join(privato, 'vivo.json')
        self.appunti = os.path.join(privato, 'appunti', 'appunti.sqlite')
        self.db = sqlite3.connect(os.path.join(privato, 'cronaca.sqlite'), timeout=10)
        self.db.executescript(SCHEMA)
        self.migra()
        telemetria.migra(self.db)     # le tabelle delle statistiche (e, la prima volta, le sessioni dal diario)
        archivio.migra(self.db)       # la tabella delle schermate (F5.3)
        registro.migra(self.db)       # le tabelle del registro degli eventi (F5.5)
        aggregati.migra(self.db)      # il cubo, le battaglie, le stime e il segno degli aiuti sui traguardi (F5.6)
        self.tel = telemetria.Telemetria(self)
        dati = os.path.join(sito, 'dati')
        self.luoghi = json.load(open(os.path.join(dati, 'luoghi.json'), encoding='utf-8'))
        self.per_en = {l['en']: l for l in self.luoghi}
        mancanti = (CITTA | DUNGEON) - set(self.per_en)
        if mancanti:
            print('cronista: luoghi.json non ha %s: i traguardi di citta\' e dungeon non si possono completare'
                  % ', '.join(sorted(mancanti)), file=sys.stderr)
        self.png = {p['id']: p for p in json.load(open(os.path.join(dati, 'personaggi.json'), encoding='utf-8'))}
        # gli abitanti che contano come conosciuti: santuari, statue, Singolarita' e simili si
        # accendono il bit da soli e non hanno un nome
        self.abitanti = {n for n, p in self.png.items() if p.get('nome')}
        self.nomi_ogg = json.load(open(os.path.join(dati, 'nomi_oggetti.json'), encoding='utf-8'))
        catalogo = os.path.join(dati, 'catalogo.json')
        # la forma del catalogo si controlla qui, una volta: una voce senza id o condizione si dice e si salta
        self.catalogo = pulisci_catalogo(json.load(open(catalogo, encoding='utf-8'))) if os.path.exists(catalogo) \
            else {'quest': [], 'traguardi': []}
        ids = {t['id'] for t in self.catalogo.get('traguardi', [])}
        self.traguardi = self.catalogo.get('traguardi', []) + [t for t in TRAGUARDI_GENERALI if t['id'] not in ids]
        # i passi di ogni missione, per la condizione 'missione'
        self.missioni = {q['id']: [pa['id'] for pa in q.get('passi', [])] for q in self.catalogo.get('quest', [])}
        # i traguardi nuovi di F5.2 (li scrive l'agente dei dati: il file puo' mancare) e la tabella degli ingressi
        ids |= {t['id'] for t in self.traguardi}
        nuovi, di_carriera = leggi_nuovi(os.path.join(dati, 'traguardi_nuovi.json'))
        self.ids_nuovi = {t['id'] for t in nuovi if t['id'] not in ids}     # quelli che il cronista di prima non valutava
        self.traguardi += [t for t in nuovi if t['id'] not in ids]
        self.traguardi_carriera = [t for t in di_carriera if t['id'] not in ids]
        # che cosa si valuta, per partita e per la carriera: la memoria 'valutati' ne tiene l'elenco (vedi valuta_catalogo())
        self.valutabili = {'traguardi': sorted(t['id'] for t in self.traguardi),
                           'passi': sorted('%s/%s' % (q['id'], pa['id']) for q in self.catalogo.get('quest', [])
                                           for pa in q.get('passi', []))}
        # onda 4: i capitoli della storia (storia.py, dati/capitoli.json); il file puo' mancare
        self.capitoli = storia.Capitoli(self, storia.leggi_capitoli(os.path.join(dati, 'capitoli.json'), difetto_condizione),
                                        GIA, testo_del_passo)
        self.valutabili['capitoli'] = sorted(self.capitoli.per_id)
        self.valutabili_carriera = {'traguardi': sorted(t['id'] for t in self.traguardi_carriera)}
        self.ingressi = telemetria.Ingressi(leggi_lista(os.path.join(dati, 'ingressi.json'), 'ingressi'))
        impilabili = [o for o in leggi_lista(os.path.join(dati, 'impilabili.json'), 'impilabili') if intero(o) is not None]
        self.impilabili = frozenset(impilabili) or telemetria.IMPILABILI
        # F6.2: le reazioni (il mondo si accorge di te): il file puo' mancare
        self.reazioni = leggi_reazioni(os.path.join(dati, 'reazioni.json'))
        self.raccogli_condizioni()
        # traguardi (per id) e passi ('passo:missione/passo') con una condizione che non si lascia valutare: segnalati
        # una volta (all'avvio, condizioni_guaste(), o al primo errore, valuta() e valuta_passo()) e poi saltati
        self.guasti = self.condizioni_guaste()
        self.sbloccati, self.fatti = set(), set()   # traguardi e passi della partita corrente (in memoria)
        self.esclusi = set()      # i passi della partita corrente registrati «esclusi» (escluso_se), anche in self.fatti
        self.mai_valutati, self.valutati_ok = mai_valutati(None, {}), True     # della partita corrente (carica_memoria())
        self.carriera_cache, self.carriera_letta = None, 0
        self.sito_cache, self.sito_letto = None, 0
        self.ind_di, self.ind = None, (set(), set())
        self.partita = None
        self.finita = False       # la partita corrente ha la riga del finale nel diario (ha_finale())
        self.avatar = None        # nome e impronta della partita corrente
        self.impronta = None
        self.candidate = {}       # per nome dell'Avatar: le partite vive, lette solo quando la via rapida non basta
        self.prec = None          # stato precedente (dizionario gia' elaborato)
        # lo stato che c'e' gia' all'avvio si ignora finche' il gioco non ne scrive uno nuovo: un gioco
        # acceso lo riscrive ogni secondo, mentre quello di un gioco chiuso da
        # poco aprirebbe una sessione fantasma, chiusa dopo FINE_SESSIONE senza che nessuno giochi
        try:
            self.mtime = os.stat(self.vivo).st_mtime
        except OSError:
            self.mtime = 0
        self.ultimo_segnale = 0
        self.in_sessione = False
        self.inizio_sessione = 0
        self.sessione_id = None   # la riga della sessione aperta nella tabella sessioni
        self.mem = {}
        self.scritti = {}         # chiave -> JSON gia' nella memoria salvata della partita corrente
        self.incontri_nuovi = 0   # del campione: abitanti conosciuti adesso (non per un caricamento)
        self.salto = False        # del campione: fra il precedente e questo c'e' un caricamento o un teletrasporto
        self.mossa = None         # del campione: ('mare' o 'cielo', caselle) percorse in un mezzo
        self.caricamenti = None   # il contatore dei caricamenti nell'ultimo stato visto, di qualunque partita
        self.contatori_visti = {}  # (motore, contatore di CONTATORI_MOTORE) -> nell'ultimo stato visto, di qualunque partita
        self.motore_seminato = False  # contatori_visti e caricamenti presi dai cronisti di prima (semina_motore())
        self.secondi_dal_prec = None  # del campione: secondi reali dallo stato precedente elaborato (portale())
        self.gioco = None         # la cartella del gioco, per sapere se e' aperto (gioco_aperto(); --gioco di main())
        self.aiuti_visto = None   # 'aiuti' nell'ultimo stato visto (None: lo stato non l'aveva)
        self.stato_mt = None      # la data dell'ultimo stato elaborato: il registro la usa per dare la partita ai rami nuovi
        self.da_legare = []       # (chiave, partita) delle partite nuove del motore scelte nel giro: al registro a commit fatto
        self.mondi_da_legare = []    # (mondo, avatar, partita) degli stati di una partita nuova del motore, come da_legare
        self.mondo_nuovo = None   # il mondo (registro.mondo()) dell'ultimo stato elaborato, se nato da una partita nuova
        self.da_archiviare = set()   # partite finite la cui sessione si e' chiusa: il grezzo va in archivio (registro.py)
        self.firma_appunti = None
        self.errore_appunti = None   # l'ultimo motivo per cui gli appunti non si leggevano (detto una volta)
        self.occupati = (None, 0)    # la firma degli appunti trovati occupati e fino a quando non riprovare
        self.eseguite = {r[0] for r in self.db.execute('SELECT id FROM richieste_eseguite')}
        # onda 3: le partite il cui albero dei rami e' cambiato (registro.ricalcola_rami()) e quelle i cui passi e
        # traguardi aspettano di essere la corrente (rivedi_annullate()); all'avvio tutte, una volta. annullate_gen cresce
        # a ogni riga che cambia segno (il diario in gioco si ricompone)
        self.da_rivedere = {r[0] for r in self.db.execute('SELECT id FROM partite WHERE unita_in IS NULL')}
        self.passi_da_rivedere = set()
        self.annullate_gen = 0
        self.dette = None         # (partita, quando, {npc: (parole chiave, testo)}): le conversazioni lette (conversato())
        self.nascite, self.ricordati = {}, set()     # della partita corrente (carica_memoria(), segui_ricordi())
        self.completa_partite()
        self.carica_carriera()
        self.archivio = archivio.Archivio(self)    # le schermate dell'arrivo (archivio.py): dopo luoghi e partite
        self.registro = registro.Registro(self)    # la coda del registro degli eventi (registro.py)
        self.conv = registro.Conversazioni(self)   # le conversazioni del motore (registro.py, F5.6b)
        self.agg = aggregati.Aggregati(self)       # il cubo, le battaglie e i record del motore (aggregati.py)
        self.resoconto = aggregati.Resoconto(self)  # il resoconto di ogni sessione e i bollettini (aggregati.py, F5.6b)
        self.diario = DiarioGioco(self)            # il diario in gioco, privato/diario_gioco.txt (F5.7)
        # onda 4: «L'ultima volta…» e il taccuino delle parole, altri due file che il motore legge (storia.py)
        self.per_il_motore = (storia.UltimaVolta(self, per_pergamena, a_capo, luogo_cantato, LUOGHI_DI_SOTTO),
                              storia.Taccuino(self, per_pergamena))
        self.canto = CantoBivacco(self)            # il canto al bivacco, privato/canto_bivacco.txt (F6.7)
        self.voci = diario_extra.Voci(self)        # onda 2: la voce di taverna di ogni giorno di gioco (memoria 'voci')
        self.archivia_finite()

    def migra(self):
        """Un cronaca.sqlite di prima dell'impronta: le colonne nuove di 'partite' e, per le partite che
        ci sono gia', un'impronta 'migrata' fatta di cio' che si sa (avatar, motori delle sessioni,
        inizio, data di gioco del primo evento, ritratto dell'ultimo stato se c'e')."""
        colonne = {r[1] for r in self.db.execute('PRAGMA table_info(partite)')}
        if 'impronta' not in colonne:
            self.db.execute('ALTER TABLE partite ADD COLUMN impronta TEXT')
        if 'unita_in' not in colonne:
            self.db.execute('ALTER TABLE partite ADD COLUMN unita_in INTEGER')
        # i passi «esclusi» (escluso_se del catalogo: valuta_catalogo())
        if 'escluso' not in {r[1] for r in self.db.execute('PRAGMA table_info(passi)')}:
            self.db.execute('ALTER TABLE passi ADD COLUMN escluso INTEGER NOT NULL DEFAULT 0')
        # onda 3: il mondo del motore ('sessione:ramo') di righe, passi e traguardi, e le righe annullate da un caricamento
        # (rivedi_annullate())
        for tabella, nuove in (('eventi', (('mondo', 'TEXT'), ('annullata', 'INTEGER NOT NULL DEFAULT 0'))),
                               ('passi', (('mondo', 'TEXT'),)), ('traguardi', (('mondo', 'TEXT'),))):
            ci_sono = {r[1] for r in self.db.execute('PRAGMA table_info(%s)' % tabella)}
            for nome, tipo in nuove:
                if nome not in ci_sono:
                    self.db.execute('ALTER TABLE %s ADD COLUMN %s %s' % (tabella, nome, tipo))
        self.ritira_esclusioni_orfane()
        for pid, avatar, motore, inizio in self.db.execute(
                'SELECT id, avatar, motore, inizio FROM partite WHERE impronta IS NULL').fetchall():
            motori = [motore] if motore else []
            for (testo,) in self.db.execute("SELECT testo FROM eventi WHERE partita=? AND tipo='sessione' "
                                            "ORDER BY id", (pid,)):
                if not testo.startswith(APRE_SESSIONE):
                    continue
                m = testo[testo.rfind('(') + 1:].rstrip('.)') if '(' in testo else ''
                if m and m != '?' and m not in motori:
                    motori.append(m)
            primo = self.db.execute('SELECT gioco FROM eventi WHERE partita=? ORDER BY id LIMIT 1', (pid,)).fetchone()
            rit = ritratto_di(self.memoria_di(pid, 'prec'))
            imp = {'nome': avatar, 'motori': motori, 'ritratti': [] if rit is None else [rit], 'attributi': None,
                   'gioco': primo[0] if primo else None, 'reale': inizio, 'origine': 'migrata'}
            self.db.execute('UPDATE partite SET impronta=? WHERE id=?', (scrivi_json(imp), pid))
        self.db.commit()

    def completa_partite(self):
        """All'avvio, per ogni partita viva (una volta: poi non c'e' piu' niente da fare), cio' che le partite nate prima
        di questo cronista non hanno, scrivendo solo le chiavi che cambiano:
          - i contatori a 0 (completa_memoria()), 'secondi_totali' dai secondi di gioco e 'sessione_max' dalla piu' lunga
            delle sue sessioni chiuse (anche ricostruite da telemetria.migra()): cosi' la carriera conta anche le
            partite che non si giocano piu';
          - se il cronista di F5.2 non l'ha mai vista (la memoria non ha 'telemetria'), le chiavi nuove che il suo diario
            e il suo ultimo stato dimostrano (chiavi_dal_passato()), e 'contatori_dal', l'istante da cui contano i
            contatori che prima non si misuravano (miglia, minuti sotto terra e di notte, karma perso, naufragi...): per
            questa partita dicono cio' che e' successo da li' in poi;
          - 'valutati', i traguardi e i passi gia' valutati (vedi valuta_catalogo()): per una partita mai vista da F5.2 il
            catalogo e i traguardi generali ma non i traguardi nuovi, per le altre tutto cio' che si valuta adesso; per la
            carriera (memoria della partita 0) nessuno se non e' mai stata valutata (non ha 'avanzamento'), se no tutti;
          - 'giorni_iniziali', 'tempo_non_visto' e 'visto_fino' (vedi l'intestazione), da impronta e sessioni
            (tempo_dal_passato());
          - i capitoli della storia (onda 4) che i suoi passi hanno gia' chiuso (storia.Capitoli.dal_passato()), se
            'valutati' non li elenca: anche una partita finita, che non si gioca piu', ha la sua storia."""
        vecchi = {'traguardi': sorted(set(self.valutabili['traguardi']) - self.ids_nuovi), 'passi': self.valutabili['passi']}
        # nessuna partita senza 'valutati' ha gia' guardato i capitoli della storia (onda 4): quelli chiusi da prima lo dicono
        tutti = {k: v for k, v in self.valutabili.items() if k != 'capitoli'}
        for (pid,) in self.db.execute('SELECT id FROM partite WHERE unita_in IS NULL').fetchall():
            mem = self.memoria_di(pid)
            if not mem:
                continue
            nuove = {}
            if 'telemetria' not in mem:
                nuove = self.chiavi_dal_passato(pid, mem)
                nuove.update(telemetria={}, contatori_dal=adesso())
            if not all(k in mem for k in ('giorni_iniziali', 'tempo_non_visto', 'visto_fino')):
                nuove.update(self.tempo_dal_passato(pid, mem))
            if not isinstance(mem.get('valutati'), dict):
                nuove['valutati'] = tutti if 'telemetria' in mem else vecchi
            m = dict(mem, **nuove)
            m['stat'] = st = dict(mem.get('stat') or {})
            completa_memoria(m)
            if 'sessione_max' not in (mem.get('stat') or {}):
                st['sessione_max'] = self.db.execute('SELECT MAX(secondi) FROM sessioni WHERE partita=? AND fine IS NOT NULL',
                                                     (pid,)).fetchone()[0] or 0
            ricalcola_derivate(m, self.abitanti)
            if scrivi_json(st) != scrivi_json(mem.get('stat')):
                nuove['stat'] = st
            valutati = nuove.get('valutati') or mem['valutati']
            if self.capitoli.dal_passato(pid, dict(mem, valutati=valutati)):
                nuove['valutati'] = dict(valutati, capitoli=self.valutabili['capitoli'])
            if nuove:
                self.scrivi_memoria(pid, nuove)
        if not isinstance(self.memoria_di(0, 'valutati'), dict):
            valutata = self.memoria_di(0, 'avanzamento') is not None
            self.scrivi_memoria(0, {'valutati': self.valutabili_carriera if valutata else {'traguardi': []}})
        self.db.commit()

    def chiavi_dal_passato(self, pid, mem):
        """Per una partita che il cronista di F5.2 non ha mai visto: le chiavi nuove che il suo diario dimostra (profondita',
        traversate, destinazioni dei portali, compagni: dal_diario_f52()) e che il suo ultimo stato mostra (f52_da_stato()),
        solo quelle che la memoria non ha gia'. Le altre (uccisioni stimate, punti, discese con Shamino) partono vuote."""
        prec = mem.get('prec') if isinstance(mem.get('prec'), dict) else None
        eventi = self.db.execute('SELECT id, reale, tipo, testo, rif, z, x, y, gioco FROM eventi WHERE partita=? ORDER BY id',
                                 (pid,)).fetchall()
        prof, trav, rossi, lunari, compagni = self.dal_diario_f52(eventi, (prec or {}).get('pietre'))
        ds = self.f52_da_stato(prec) if prec else {}
        nuove = {'profondita': prof, 'traversate': trav, 'rossi': rossi, 'lunari': lunari,
                 'compagni': sorted(compagni | set(ds.get('compagni') or [])), 'meditati': ds.get('meditati') or [],
                 'posseduti': ds.get('posseduti') or {'obj': [], 'coppie': []}, 'incantesimi': ds.get('incantesimi') or []}
        return {k: v for k, v in nuove.items() if not mem.get(k)}

    def tempo_dal_passato(self, pid, mem):
        """Per una partita di prima, le chiavi del tempo visto che la memoria non ha (vedi l'intestazione):
        'giorni_iniziali' e il tratto 'inizio' dalla data di gioco dell'impronta (il primo stato), i tratti 'salto' dalle
        sessioni (una che comincia piu' avanti di SALTO_NON_VISTO di tutto cio' che le sessioni di prima hanno visto; i
        salti a meta' sessione non si ricostruiscono) e 'visto_fino', fino all'ultimo stato."""
        r = self.db.execute('SELECT impronta, inizio FROM partite WHERE id=?', (pid,)).fetchone()
        imp = (leggi_json(r[0]) if r else None) or {}
        m = nascita({}, imp.get('gioco'), imp.get('reale') or (r[1] if r else None))
        visto = m['visto_fino']
        for inizio, g0, g1 in self.db.execute('SELECT inizio, gioco_inizio, gioco_fine FROM sessioni WHERE partita=? '
                                              'ORDER BY inizio, id', (pid,)).fetchall():
            m0, m1 = minuti_del_gioco(g0), minuti_del_gioco(g1)
            if m0 and visto and m0 - visto >= telemetria.SALTO_NON_VISTO and len(m['tempo_non_visto']) < MAX_NON_VISTO:
                m['tempo_non_visto'].append({'da': gioco_da_minuti(visto), 'a': g0, 'reale': inizio, 'perche': 'salto'})
            visto = max(visto or 0, m0, m1) or None
        prec = mem.get('prec') if isinstance(mem.get('prec'), dict) else None
        m['visto_fino'] = max(visto or 0, minuti_di_gioco(prec) if prec else 0) or None
        return {k: v for k, v in m.items() if k not in mem}

    def intervalli_visti(self, pid):
        """I minuti di gioco che le sessioni di una partita hanno visto, [m0, m1] per sessione (fra la data d'inizio e
        quella di fine: un caricamento a meta' sessione resta dentro)."""
        out = []
        for g0, g1 in self.db.execute('SELECT gioco_inizio, gioco_fine FROM sessioni WHERE partita=?', (pid,)).fetchall():
            m = [v for v in (minuti_del_gioco(g0), minuti_del_gioco(g1)) if v]
            if m:
                out.append((min(m), max(m)))
        return out

    def f52_da_stato(self, s):
        """Cio' che uno stato mostra delle chiavi di F5.2: i compagni (l'Avatar escluso), i santuari dove si e' meditato,
        gli oggetti e le coppie da possedere che la compagnia porta, gli incantesimi che ha."""
        membri = [m for m in s.get('compagnia') or [] if isinstance(m, dict) and intero(m.get('n')) is not None]
        inv = [o for o in s.get('inventario') or [] if o]
        flag = s.get('_flag') or []
        return {'compagni': sorted(m['n'] for m in membri if m['n'] != 1),
                'meditati': [n for n in SANTUARI if n < len(flag) and flag[n] & 1],
                'posseduti': {'obj': sorted({o[0] for o in inv} & self.da_possedere),
                              'coppie': sorted([o[0], o[1]] for o in {(o[0], o[1]) for o in inv if len(o) > 1}
                                               if o in self.coppie_da_possedere)},
                'incantesimi': sorted({o[1] for o in inv if o[0] == INCANTESIMO and len(o) > 1})}

    def ha_finale(self, pid):
        """La partita e' arrivata al finale: ha nel diario la riga del finale (che confronta() scrive una volta, e che
        unisci() e dividi() portano con le altre). Il contatore 'finale' non basta: una partita nata da uno stato del
        finale (nuova, dividi) lo eredita, e il finale e' di quella da cui e' nata."""
        return pid is not None and self.db.execute("SELECT 1 FROM eventi WHERE partita=? AND tipo='finale' LIMIT 1",
                                                   (pid,)).fetchone() is not None

    # ----- memoria persistente della partita ------------------------------------------------
    def rivoce(self):
        """--rivoce (onda 3): le righe del diario scritte al «tu» diventano quelle che il cronista scriverebbe oggi, al
        «voi». Le righe fisse cambiano l'inizio (VOCE_DI_PRIMA); quelle di un passo, di una reazione e di un traguardo si
        ricompongono dal catalogo di oggi con il loro rif (un rif che il catalogo non ha piu' resta com'e'). Cambia solo il
        testo: id, date, luoghi, rif e segni restano, e una seconda volta non trova niente. Il bardo non si tocca (canta
        in «noi»). Restituisce {tipo: righe cambiate}."""
        passi = {'%s/%s' % (q['id'], pa['id']): (q, pa) for q in self.catalogo.get('quest', []) for pa in q.get('passi', [])}
        titoli = {t['id']: t['titolo'] for t in self.traguardi + self.traguardi_carriera}
        reazioni = {r['id']: r['diario'] for r in self.reazioni}
        cambiate, quale = {}, {}
        for eid, tipo, testo, rif in self.db.execute('SELECT id, tipo, testo, rif FROM eventi ORDER BY id').fetchall():
            nuovo, segno = testo, GIA if GIA in testo else ''
            if tipo in VOCE_DI_PRIMA:
                prima, adesso_ = next((c for c in VOCE_DI_PRIMA[tipo] if testo.startswith(c[0])), ('', ''))
                nuovo = adesso_ + testo[len(prima):]
            elif tipo == 'quest' and rif in passi:
                q, pa = passi[rif]
                if (rif, testo) not in quale:
                    quale[(rif, testo)] = testo_del_passo(q, pa, testo)
                nuovo = '%s: %s%s' % (q['titolo'], pa[quale[(rif, testo)]], segno)
            elif tipo == 'traguardo' and rif in titoli:
                nuovo = frase('Traguardo sbloccato: %s%s' % (titoli[rif], segno))
            elif tipo == 'reazione' and rif in reazioni:
                nuovo = reazioni[rif]
            if nuovo != testo:
                self.db.execute('UPDATE eventi SET testo=? WHERE id=?', (nuovo, eid))
                cambiate[tipo] = cambiate.get(tipo, 0) + 1
        return cambiate

    def memoria_di(self, pid, chiave=None):
        """La memoria salvata di una partita qualsiasi (tutta, o una sola chiave)."""
        if chiave is not None:
            r = self.db.execute('SELECT valore FROM memoria WHERE partita=? AND chiave=?', (pid, chiave)).fetchone()
            return json.loads(r[0]) if r else None
        return {k: json.loads(v) for k, v in self.db.execute('SELECT chiave, valore FROM memoria WHERE partita=?', (pid,))}

    def scrivi_memoria(self, pid, mem):
        righe = [(pid, k, scrivi_json(v)) for k, v in mem.items()]
        self.db.executemany('INSERT OR REPLACE INTO memoria (partita, chiave, valore) VALUES (?,?,?)', righe)
        if pid == self.partita and pid is not None:
            self.scritti.update({k: j for _, k, j in righe})

    def carica_memoria(self):
        self.scritti = dict(self.db.execute('SELECT chiave, valore FROM memoria WHERE partita=?', (self.partita,)))
        self.mem = {k: json.loads(v) for k, v in self.scritti.items()}
        # 'valutati' sta fuori da self.mem (salva_memoria() non lo riserializza a ogni giro): valuta_catalogo() lo
        # riscrive da se', quando cambia
        v = self.mem.pop('valutati', None)
        self.mai_valutati, self.valutati_ok = mai_valutati(v, self.valutabili), v == self.valutabili
        nascite = self.mem.pop('nascite', None)      # onda 3, come 'valutati': la riscrive segui_ricordi(), quando cambia
        completa_memoria(self.mem)
        self.nascite = nascite if isinstance(nascite, dict) else self.semina_nascite()
        self.ricordati = ricordi(self.mem)
        self.mem['stat'].pop('inizio_minuti', None)     # vecchia origine dei giorni, non serve piu'
        self.leggi_fatti()
        self.dette = None
        if self.partita in getattr(self, 'passi_da_rivedere', ()):
            self.da_rivedere.add(self.partita)      # onda 3: i suoi passi aspettavano che fosse la corrente
        self.finita = self.ha_finale(self.partita)
        self.carriera_cache = None
        self.prec = self.mem['prec']
        sess = self.mem['sessione']
        self.sessione_id = None
        if sess:
            self.in_sessione, self.inizio_sessione, self.ultimo_segnale = True, sess['inizio'], sess['ultimo']
            # la riga della sessione; una sessione aperta da un cronista di prima di F5.2 non ce l'ha
            self.sessione_id = intero(sess.get('id')) or self.tel.assicura(sess['inizio'], self.prec)
            # una sessione ancora fresca continua anche se il cronista e' stato riavviato; una scaduta
            # e' rimasta aperta perche' il cronista e' morto senza chiuderla (SIGHUP, kill -9, errore,
            # corrente): la si chiude adesso, all'istante dell'ultimo stato visto
            if time.time() - sess['ultimo'] > FINE_SESSIONE:
                self.chiudi_sessione()

    def leggi_fatti(self):
        """Traguardi, passi (con gli esclusi) e capitoli chiusi della partita corrente, dal database."""
        self.sbloccati = {r[0] for r in self.db.execute('SELECT traguardo FROM traguardi WHERE partita=?', (self.partita,))}
        self.fatti = set(self.db.execute('SELECT quest, passo FROM passi WHERE partita=?', (self.partita,)))
        self.esclusi = set(self.db.execute('SELECT quest, passo FROM passi WHERE partita=? AND escluso=1', (self.partita,)))
        self.capitoli.leggi()

    def carica_impronta(self):
        r = self.db.execute('SELECT avatar, impronta FROM partite WHERE id=?', (self.partita,)).fetchone()
        self.avatar = r[0] if r else None
        self.impronta = (leggi_json(r[1]) if r else None) or {'nome': self.avatar, 'motori': [], 'ritratti': [],
                                                              'attributi': None, 'gioco': None, 'reale': None,
                                                              'origine': 'migrata'}

    def salva_memoria(self):
        """La memoria della partita corrente: si riscrivono solo le chiavi cambiate dall'ultima volta."""
        self.mem['prec'] = self.prec
        self.mem['sessione'] = ({'inizio': self.inizio_sessione, 'ultimo': self.ultimo_segnale, 'id': self.sessione_id}
                                if self.in_sessione else None)
        righe = []
        for k, v in self.mem.items():
            j = scrivi_json(v)
            if self.scritti.get(k) != j:
                self.scritti[k] = j
                righe.append((self.partita, k, j))
        if righe:
            self.db.executemany('INSERT OR REPLACE INTO memoria (partita, chiave, valore) VALUES (?,?,?)', righe)

    def stat(self, nome, valore=None, somma=None, massimo=None):
        st = self.mem['stat']
        if valore is not None:
            st[nome] = valore
        if somma is not None:
            st[nome] = st.get(nome, 0) + somma
        if massimo is not None:
            st[nome] = max(st.get(nome, 0), massimo)
        return st.get(nome, 0)

    # ----- partite e sessioni ------------------------------------------------------------
    def conosciuti_in(self, s):
        """M: gli abitanti con un nome che lo stato da' per conosciuti (bit 0 dei flag di dialogo);
        None se lo stato non ha i flag."""
        f = s.get('_flag') if s else None
        if not f:
            return None
        return {n for n in range(1, min(len(f), 256)) if f[n] & 1 and n in self.abitanti}

    def K(self):
        """K della partita corrente: gli abitanti che ricorda come conosciuti."""
        return conosciuti_vissuti(self.mem['conosciuti'], self.nascite) & self.abitanti

    def scegli_partita(self, s, mt=None):
        """La partita dello stato, scritto a mt (le regole sono nell'intestazione del modulo)."""
        avatar = nome_avatar(s)
        M = self.conosciuti_in(s)
        rit = ritratto_di(s)
        scelta, origine = None, None
        # via rapida: la partita corrente, se lo stato e' quasi uguale a quello che ricorda
        if self.partita is not None and avatar == self.avatar and ammette(self.impronta, rit):
            if M is None:
                scelta = self.partita
            else:
                K = self.K()
                if len(M - K) + len(K - M) <= TOLLERANZA:
                    scelta = self.partita
        if scelta is None:
            scelta, origine = self.cerca_partita(avatar, M, rit)
        # nuovo inizio: la data di partenza del gioco con la partita scelta gia' avanti (il prec delle
        # altre partite si legge solo se la data dello stato e' quella)
        if scelta is not None and s.get('data') == '7-04-0161' and s.get('ora', '99') < '08:10':
            prec = self.prec if scelta == self.partita else self.memoria_di(scelta, 'prec')
            if prec and nuovo_inizio(s, prec):
                scelta, origine = None, 'nuovo_inizio'
        # una partita nuova del motore: una campagna nuova, che apre una partita nuova anche senza l'ora di vantaggio,
        # salvo che la partita scelta sia vuota. ScummVM lo dice nello stato stesso ("nuova":1, con il mondo: sessione e
        # ramo del registro), e allora decide gia' il primo stato del mondo, anche se il segmento del suo 'caricamento'
        # non e' ancora arrivato; uno stato che non dice il mondo (una ScummVM di prima) lo sa solo dal registro, se e'
        # scritto dopo il segmento (registro.nuove_per())
        mondo, nuove = registro.mondo(s), []
        if mondo is None:
            nuove = self.registro.nuove_per(registro.normale(avatar), mt, minuti_di_gioco(s))
            if nuove and scelta is not None and not self.partita_vuota(scelta):
                scelta, origine = None, 'nuovo_inizio'
        elif registro.da_nuova(s) and mondo != self.mondo_nuovo:
            # il primo stato di questo mondo che il cronista vede (o il primo dopo che e' ripartito): il mondo continua
            # se e' gia' quello dell'ultimo stato della partita scelta, o di un'altra partita (stati o righe dei rami);
            # se no e' la campagna nuova
            prec = None if scelta is None else self.prec if scelta == self.partita else self.memoria_di(scelta, 'prec')
            if registro.mondo(prec) != mondo:
                dove = self.partita_del_mondo(avatar, mondo)
                if dove is not None:
                    scelta, origine = dove, None
                elif scelta is not None and not self.partita_vuota(scelta):
                    scelta, origine = None, 'nuovo_inizio'
        if scelta is None:
            self.apri_partita(s, avatar, origine)
        elif scelta != self.partita:
            self.cambia_partita(scelta)
        # la riga dei rami della partita nuova va a questa partita: lo si dice al registro a commit fatto (giro()), che
        # il suo segmento sia gia' in coda o arrivi dopo
        self.da_legare += [(k, self.partita) for k in nuove]
        if registro.da_nuova(s):
            self.mondi_da_legare.append((mondo, registro.normale(avatar), self.partita))

    def partita_del_mondo(self, avatar, mondo):
        """La partita viva dell'Avatar che ha gia' il mondo 'mondo' di ScummVM (registro.mondo(): sessione e ramo del
        registro): quella il cui ultimo stato e' di quel mondo, o a cui il registro ha dato le righe del suo ramo; fra piu'
        d'una, la giocata piu' di recente. None se nessuna: il mondo e' nuovo per il cronista."""
        cand = {}
        for pid, ultimo, valore in self.db.execute(
                "SELECT p.id, p.ultimo, m.valore FROM partite p JOIN memoria m ON m.partita=p.id AND m.chiave='prec' "
                "WHERE p.unita_in IS NULL AND p.avatar=? AND instr(m.valore, ?) > 0", (avatar, mondo[0])):
            if registro.mondo(leggi_json(valore)) == mondo:
                cand[pid] = ultimo
        for pid, ultimo in self.db.execute('SELECT DISTINCT p.id, p.ultimo FROM rami r JOIN partite p ON p.id=r.partita '
                                           'WHERE r.s=? AND r.r=? AND p.unita_in IS NULL AND p.avatar=?',
                                           (mondo[0], mondo[1], avatar)):
            cand[pid] = ultimo
        return max(cand, key=lambda p: (cand[p] or '', p)) if cand else None

    def partita_vuota(self, pid):
        """La partita non e' mai uscita dall'avvio del gioco: tutti i minuti di gioco che se ne sanno (il primo stato
        dell'impronta, il piu' avanti visto 'visto_fino', gli estremi dei suoi rami nel registro) stanno fra le 8:00 e le
        8:10 del 4 luglio 161 (AVVIO, SOGLIA_VUOTA). Cio' che ha (il diario e il registro di quei minuti) e' l'avvio che
        una partita nuova del motore rifa': la riprende, invece di aprirne un'altra (scegli_partita()); e solo una partita
        cosi' adotta la riga orfana di una partita nuova (registro.py). Senza nessun minuto noto non e' vuota."""
        if pid is None:
            return False
        if pid == self.partita:
            imp, visto = self.impronta, self.mem.get('visto_fino')
        else:
            r = self.db.execute('SELECT impronta FROM partite WHERE id=?', (pid,)).fetchone()
            imp, visto = (leggi_json(r[0]) if r else None), self.memoria_di(pid, 'visto_fino')
        minuti = [minuti_del_gioco((imp or {}).get('gioco')) or None, intero(visto)]
        minuti += self.db.execute('SELECT MIN(gm_inizio), MAX(gm_fine) FROM rami WHERE partita=?', (pid,)).fetchone()
        minuti = [m for m in minuti if intero(m) is not None]
        return bool(minuti) and all(AVVIO <= m < AVVIO + SOGLIA_VUOTA for m in minuti)

    def cerca_partita(self, avatar, M, rit):
        """La scelta completa fra le partite vive dell'Avatar: (id, None), oppure (None, origine) se ne
        serve una nuova. La memoria delle altre partite si legge una volta e resta in self.candidate
        finche' la partita corrente non cambia (solo la corrente impara qualcosa a ogni stato)."""
        if avatar not in self.candidate:
            self.candidate[avatar] = [{'id': i, 'ultimo': u, 'impronta': leggi_json(imp), 'K': None} for i, u, imp in
                                      self.db.execute('SELECT id, ultimo, impronta FROM partite '
                                                      'WHERE avatar=? AND unita_in IS NULL', (avatar,))]
        cand = [c for c in self.candidate[avatar]
                if ammette(self.impronta if c['id'] == self.partita else c['impronta'], rit)]
        if not cand:
            esiste = self.db.execute('SELECT 1 FROM partite WHERE avatar=? LIMIT 1', (avatar,)).fetchone()
            return None, 'incompatibile' if esiste else 'prima'
        recente = lambda c: (c['ultimo'], c['id'])
        if M is None:                # senza flag non si confronta: la corrente, se e' fra loro, o la piu' recente
            if any(c['id'] == self.partita for c in cand):
                return self.partita, None
            return max(cand, key=recente)['id'], None
        valutate = []
        for c in cand:
            if c['id'] == self.partita:
                K = self.K()
            else:
                if c['K'] is None:
                    c['K'] = conosciuti_vissuti(self.memoria_di(c['id'], 'conosciuti'),
                                                self.memoria_di(c['id'], 'nascite')) & self.abitanti
                K = c['K']
            a, b = len(M - K), len(K - M)
            if min(a, b) <= TOLLERANZA:
                valutate.append((a + b, c))
        if not valutate:
            return None, 'incompatibile'
        migliore = min(d for d, _ in valutate)
        if any(c['id'] == self.partita and d <= migliore + TOLLERANZA for d, c in valutate):
            return self.partita, None
        return max((c for d, c in valutate if d == migliore), key=recente)['id'], None

    def apri_partita(self, s, avatar, origine):
        """Una partita nuova per lo stato, con la sua impronta."""
        ora = adesso()
        rit = ritratto_di(s)
        imp = {'nome': avatar, 'motori': [s['motore']] if isinstance(s.get('motore'), str) else [],
               'ritratti': [] if rit is None else [rit], 'attributi': attributi(s), 'gioco': gioco_di(s),
               'reale': ora, 'origine': origine}
        cur = self.db.execute('INSERT INTO partite (avatar, motore, inizio, ultimo, impronta) VALUES (?,?,?,?,?)',
                              (avatar, s.get('motore'), ora, ora, scrivi_json(imp)))
        self.cambia_partita(cur.lastrowid)
        nascita(self.mem, gioco_di(s), ora)
        self.evento(s, 'partita', frase('Comincia il diario di %s' % avatar))

    def aggiorna_impronta(self, s):
        """Motori e ritratti si accumulano; gli attributi restano quelli del primo stato che li ha.
        True se l'impronta e' cambiata (e va riscritta)."""
        imp, cambiata = self.impronta, False
        m, rit = s.get('motore'), ritratto_di(s)
        if isinstance(m, str) and m not in imp.setdefault('motori', []):
            imp['motori'].append(m)
            cambiata = True
        if rit is not None and rit not in imp.setdefault('ritratti', []):
            imp['ritratti'].append(rit)
            cambiata = True
        if imp.get('attributi') is None:
            a = attributi(s)
            if a:
                imp['attributi'] = a
                cambiata = True
        return cambiata

    def cambia_partita(self, nuova):
        """La sessione aperta si chiude sulla partita uscente; la nuova ne apre una sua al giro
        (o riprende la propria, se in memoria ce n'e' una ancora fresca)."""
        if self.partita is not None:
            self.chiudi_sessione()
            self.salva_memoria()
        self.partita = nuova
        self.in_sessione = False
        self.candidate = {}
        self.carica_memoria()
        self.carica_impronta()

    def ricarica(self):
        """Rilegge dal database la partita corrente, dopo una richiesta che l'ha cambiata: la sessione
        riprende da come salva_memoria() l'ha lasciata."""
        self.in_sessione = False
        self.candidate = {}
        self.carica_memoria()
        self.carica_impronta()

    def apri_sessione(self, s, inizio):
        self.in_sessione = True
        self.inizio_sessione = self.ultimo_segnale = inizio
        self.sessione_id = self.telemetria_sicura(self.tel.apri, s, inizio)
        self.stat('sessioni', somma=1)
        testo = T_COMINCIA if inizio_del_viaggio(s, self.prec) else T_RIPRENDI
        self.evento(s, 'sessione', testo % s.get('motore', '?'))

    def chiudi_sessione(self, ultimo=None):
        """Chiude la sessione aperta all'istante dell'ultimo stato visto (o a 'ultimo'): riga di diario,
        tempo di gioco, memoria. Il commit spetta a chi chiama."""
        if not self.in_sessione:
            return
        ultimo = self.ultimo_segnale if ultimo is None else ultimo
        durata = max(0, int(ultimo - self.inizio_sessione))
        sid = self.sessione_id
        sess = dict(self.tel.sess())     # oro e karma all'inizio, per il resoconto: tel.chiudi() li toglie
        # riga della sessione, calore e record (gli annunci dei record battuti vengono prima della chiusura)
        self.telemetria_sicura(self.tel.chiudi, self.sessione_id, durata, ultimo, self.prec)
        if self.prec:
            self.evento(self.prec, 'sessione', T_CHIUDE % durata_it(durata), pos=False,
                        reale=istante(ultimo))
        self.stat('secondi_di_gioco', somma=durata)
        self.stat('secondi_totali', valore=self.stat('secondi_di_gioco'))
        self.stat('sessione_max', massimo=durata)
        # F5.6b: il resoconto della sessione, dopo «Chiudi il gioco»
        self.scrivi_resoconto(self.partita, sid, sess, self.prec, ultimo, self.mem['stat'].get('giorni'))
        self.in_sessione = False
        self.sessione_id = None
        self.salva_memoria()
        if self.finita:
            self.da_archiviare.add(self.partita)     # il grezzo del registro, a giro finito (archivia_finite())

    def chiudi_sospesa(self, pid, mem):
        """Come chiudi_sessione() per una partita che non e' la corrente e che ha in memoria una
        sessione rimasta aperta (cronista morto senza chiuderla): prima di unirla o dividerla."""
        sess = mem.get('sessione')
        if not sess:
            return
        durata = max(0, int(sess['ultimo'] - sess['inizio']))
        if mem.get('prec'):
            self.evento(mem['prec'], 'sessione', T_CHIUDE % durata_it(durata), pos=False,
                        reale=istante(sess['ultimo']), partita=pid)
        st = mem.setdefault('stat', {})
        st['secondi_di_gioco'] = st.get('secondi_di_gioco', 0) + durata
        st['secondi_totali'] = st['secondi_di_gioco']
        st['sessione_max'] = max(st.get('sessione_max', 0), durata)
        t = mem.get('telemetria') if isinstance(mem.get('telemetria'), dict) else {}
        stato_sess = dict(t.get('sess') or {})      # per il resoconto: chiudi_sospesa() lo toglie
        self.tel.chiudi_sospesa(intero(sess.get('id')), mem, durata, sess['ultimo'])
        mem['sessione'] = None
        self.scrivi_resoconto(pid, intero(sess.get('id')), stato_sess, mem.get('prec'), sess['ultimo'], st.get('giorni'))

    def scrivi_resoconto(self, pid, sid, sess, prec, ultimo, giorni):
        """Il resoconto della sessione sid (aggregati.Resoconto, F5.6b) e la sua riga di diario 'resoconto' (rif
        'sessione:ID'), all'istante della chiusura. Un errore non ferma il diario (telemetria_sicura())."""
        if pid is None or sid is None:
            return
        breve = self.telemetria_sicura(self.resoconto.scrivi, pid, sid, sess, prec, giorni)
        if breve:
            self.evento(prec, 'resoconto', breve, 'sessione:%d' % sid, pos=False, reale=istante(ultimo), partita=pid)

    def ricomincia(self):
        """Dopo un errore a meta' giro: si scarta tutto il giro e si riparte dalla memoria salvata."""
        self.db.rollback()
        self.partita, self.prec, self.mem, self.in_sessione = None, None, {}, False
        self.avatar, self.impronta, self.candidate = None, None, {}
        self.caricamenti, self.firma_appunti = None, None
        self.sessione_id, self.scritti = None, {}
        self.da_legare = []          # la partita che il giro scartato aveva aperto non c'e' piu'
        self.mondi_da_legare, self.mondo_nuovo = [], None
        self.tel.ricomincia()
        self.registro.dimentica()
        self.conv.dimentica()
        self.agg.dimentica()
        self.diario.dimentica()
        self.canto.dimentica()
        for f in self.per_il_motore:
            f.dimentica()
        self.capitoli.chiusi = set()
        self.contatori_visti, self.aiuti_visto, self.motore_seminato = {}, None, False
        self.sbloccati, self.fatti, self.carriera_cache, self.esclusi = set(), set(), None, set()
        self.mai_valutati, self.valutati_ok = mai_valutati(None, {}), True
        self.carica_carriera()

    def carica_carriera(self):
        """Dalla memoria della partita 0: i traguardi di carriera gia' registrati, il loro avanzamento e quelli mai
        valutati (vedi valuta_catalogo())."""
        self.sbloccati_carriera = {r[0] for r in self.db.execute('SELECT traguardo FROM traguardi WHERE partita=0')}
        self.avanz_carriera = self.memoria_di(0, 'avanzamento') or {}
        v = self.memoria_di(0, 'valutati')
        self.mai_carriera = mai_valutati(v, self.valutabili_carriera)[0]
        self.carriera_ok = v == self.valutabili_carriera

    # ----- richieste dal sito ------------------------------------------------------------
    def firma_di_appunti(self):
        """Che cosa identifica il contenuto di appunti.sqlite senza aprirlo come database: file,
        dimensione, data e contatore dei cambiamenti dell'intestazione (byte 24-27, cresce a ogni
        transazione), piu' il file -wal se c'e'. None se il file non c'e'. Nessun link si segue e
        nessuna FIFO blocca: un file che non e' regolare ha una firma sua (lo segnala leggi_appunti())."""
        try:
            dfd, fd = apri_appunti(self.privato)
        except AppuntiIlleggibili:
            try:
                st = os.lstat(self.appunti)
            except OSError:
                return None
            return ('strano', st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns)
        if fd is None:
            return None
        try:
            st = os.fstat(fd)
            testa = os.pread(fd, 4, 24)
            try:
                w = os.stat('appunti.sqlite-wal', dir_fd=dfd, follow_symlinks=False)
                wal = (w.st_mtime_ns, w.st_size)
            except OSError:
                wal = None
        except OSError:
            return None
        finally:
            os.close(fd)
            os.close(dfd)
        return (st.st_ino, st.st_size, st.st_mtime_ns, testa, wal)

    def leggi_appunti(self, leggi):
        """leggi(db) su una copia di appunti.sqlite in memoria, gia' controllata (vedi MAX_APPUNTI): il suo risultato,
        o None se il file non c'e'. AppuntiOccupati se il sito sta scrivendo, AppuntiIlleggibili per il resto (anche
        una query che supera il tempo o un valore troppo lungo)."""
        dfd, fd = apri_appunti(self.privato)
        if fd is None:
            return None
        try:
            dati = copia_appunti(dfd, fd)
        finally:
            os.close(fd)
            os.close(dfd)
        db = apri_copia(dati)
        try:
            return leggi(db)
        except sqlite3.Error as e:
            raise AppuntiIlleggibili('appunti.sqlite illeggibile (%s)' % e)
        finally:
            db.close()

    def leggi_richieste(self):
        """Le richieste del sito, in ordine (se manca il file o la tabella non ce ne sono): solo quelle con un id intero,
        al piu' MAX_RICHIESTE, con l'azione come testo corto (il resto lo controlla esegui())."""
        def leggi(db):
            if not ha_tabella(db, 'richieste_partite'):
                return []
            return db.execute('SELECT id, azione, partita, altra, evento FROM richieste_partite ORDER BY id LIMIT %d'
                              % MAX_RICHIESTE).fetchall()
        righe = []
        for rid, azione, partita, altra, evento in self.leggi_appunti(leggi) or []:
            if type(rid) is int and 0 < rid < 1 << 62:
                righe.append((rid, azione if isinstance(azione, str) and len(azione) <= 20 else '?', partita, altra, evento))
        righe.sort(key=lambda r: r[0])
        return righe

    def applica_richieste(self):
        """Applica le richieste del sito non ancora eseguite, in ordine di id: ciascuna nella stessa
        transazione in cui si registra il suo esito, quindi una volta sola. Gli appunti si rileggono
        solo quando il file cambia (occupati, al giro dopo). Restituisce quante ne ha registrate."""
        firma = self.firma_di_appunti()
        if firma is None or firma == self.firma_appunti:
            return 0
        if firma == self.occupati[0] and time.monotonic() < self.occupati[1]:
            return 0                 # occupati poco fa (una scrittura interrotta resta finche' il sito non la sistema)
        try:
            righe = self.leggi_richieste()
        except AppuntiIlleggibili as e:
            if isinstance(e, AppuntiOccupati):
                self.occupati = (firma, time.monotonic() + RIPROVA_OCCUPATI)
            else:
                self.firma_appunti = firma   # rovinati o con uno schema strano: di nuovo solo quando cambiano
            if str(e) != self.errore_appunti:
                print('cronista: richieste del sito illeggibili per ora (%s)' % e, file=sys.stderr)
            self.errore_appunti = str(e)
            return 0
        self.errore_appunti = None
        fatte = 0
        for r in righe:
            if r[0] in self.eseguite:
                continue
            if not self.esegui_richiesta(*r):
                return fatte         # database occupato: si riprova al prossimo giro
            fatte += 1
        self.firma_appunti = firma
        return fatte

    def esegui_richiesta(self, rid, azione, partita, altra, evento):
        """Una richiesta e il suo esito, in una transazione. False se va ritentata."""
        try:
            nuova, dettaglio = self.esegui(azione, numero(partita), numero(altra), numero(evento))
            esito = 'fatta'
        except Rifiuto as e:
            nuova, dettaglio, esito = None, str(e), 'rifiutata'
            self.db.rollback()       # le verifiche vengono prima di ogni scrittura: qui non c'e' niente da perdere
        except registro.ArchivioRovinato as e:
            # le righe archiviate della partita non si rimettono tutte nella tabella (registro.ripristina()): unendo o
            # dividendo andrebbero perse. Niente cambia, finche' il file non torna leggibile
            self.ricomincia()
            nuova, esito = None, 'rifiutata'
            dettaglio = ("L'archivio degli eventi della partita non si legge per intero (%s): unione e divisione non si "
                         "fanno, per non perderne una parte. Non e' cambiato nulla." % e)
        except Exception as e:
            traceback.print_exc()
            self.ricomincia()
            if isinstance(e, sqlite3.OperationalError) and ('locked' in str(e) or 'busy' in str(e)):
                return False         # cronaca occupata (il sito la sta leggendo): al prossimo giro
            # un errore del cronista: non si ritenta all'infinito, si rifiuta
            nuova, esito = None, 'rifiutata'
            dettaglio = 'Il cronista ha incontrato un errore (%s) e non ha cambiato nulla.' % type(e).__name__
        self.db.execute('INSERT INTO richieste_eseguite (id, eseguita, esito, dettaglio, partita_nuova) VALUES (?,?,?,?,?)',
                        (rid, adesso(), esito, dettaglio, nuova))
        self.db.commit()
        self.eseguite.add(rid)
        self.candidate = {}
        self.carriera_cache, self.scritti = None, {}      # partite e memorie possono essere cambiate
        if self.partita is not None:
            self.scritti = dict(self.db.execute('SELECT chiave, valore FROM memoria WHERE partita=?', (self.partita,)))
        print('cronista: richiesta %d (%s) %s: %s' % (rid, azione, esito, dettaglio), file=sys.stderr)
        return True

    def partita_viva(self, pid, ruolo='partita'):
        if pid is None:
            raise Rifiuto('Manca il numero della %s.' % ruolo)
        r = self.db.execute('SELECT id, avatar, motore, inizio, ultimo, impronta, unita_in FROM partite WHERE id=?',
                            (pid,)).fetchone()
        if r is None:
            raise Rifiuto('La partita %d non esiste.' % pid)
        if r[6] is not None:
            raise Rifiuto('La partita %d è già stata unita alla partita %d.' % (pid, r[6]))
        return dict(zip(('id', 'avatar', 'motore', 'inizio', 'ultimo', 'impronta', 'unita_in'), r))

    def esegui(self, azione, partita, altra, evento):
        """Verifica la richiesta (Rifiuto se non torna) e la applica: (partita nuova o None, dettaglio)."""
        if azione not in AZIONI:
            raise Rifiuto('Azione sconosciuta: «%s».' % azione)
        a = self.partita_viva(partita)
        if azione == 'nuova':
            return self.nuova(a)
        if azione == 'unisci':
            if altra is None:
                raise Rifiuto('Manca la partita in cui unire la %d.' % a['id'])
            if altra == a['id']:
                raise Rifiuto('Una partita non si può unire a sé stessa.')
            return self.unisci(a, self.partita_viva(altra, 'partita in cui unire'))
        if evento is None:
            raise Rifiuto("Manca l'evento da cui dividere la partita %d." % a['id'])
        e = self.db.execute('SELECT id, partita, reale, gioco FROM eventi WHERE id=?', (evento,)).fetchone()
        if e is None:
            raise Rifiuto("L'evento %d non esiste." % evento)
        if e[1] != a['id']:
            raise Rifiuto("L'evento %d non è della partita %d ma della %d." % (evento, a['id'], e[1]))
        primo = self.db.execute('SELECT MIN(id) FROM eventi WHERE partita=?', (a['id'],)).fetchone()[0]
        if e[0] == primo:
            raise Rifiuto("L'evento %d è il primo della partita %d: non c'è niente da dividere." % (evento, a['id']))
        return self.dividi(a, e[0], e[2], e[3])

    def memoria_da_stato(self, s):
        """La memoria di una partita che nasce da uno stato gia' visto (nuova, dividi): cio' che lo
        stato mostra conta come gia' noto, perche' il primo confronto non ne scriva righe (i luoghi in
        cui si trova, gli abitanti conosciuti, gli oggetti chiave che porta, livello ed esperienza), e
        i massimi partono dai suoi valori. Lo stato e' segnato '_ereditato': alla prima valutazione
        del catalogo cio' che e' gia' vero e' 'gia' compiuto prima del diario'. I giorni e le meditazioni dello stato
        sono della storia da cui la partita nasce: 'giorni_iniziali' dice da dove partono i suoi, e il tempo prima di
        lui e' 'tempo non visto' (nascita(); vedi l'intestazione)."""
        membri = [m for m in s.get('compagnia') or [] if isinstance(m, dict) and intero(m.get('n')) is not None]
        mem = {'luoghi': list(s.get('_dentro') or []),
               'conosciuti': sorted(self.conosciuti_in(s) or ()),
               'oggetti': sorted(oggetti_chiave_di(s) or ()),
               'reazioni': [r['id'] for r in reazioni_di(self.reazioni, flag_di(s))],     # F6.2
               'liv': {str(m['n']): intero(m.get('liv')) or 0 for m in membri},
               'esp': {str(m['n']): intero(m.get('esp')) or 0 for m in membri},
               'prec': dict(s, _ereditato=True), 'sessione': None, 'caduti': [], 'stat': {}}
        # F5.2: i compagni e le meditazioni che lo stato mostra, e cio' che la compagnia porta
        mem.update(self.f52_da_stato(s))
        if isinstance(s.get('libro'), list):
            mem['libro'] = sorted({q for q in s['libro'] if intero(q) is not None})
        completa_memoria(mem)
        st = mem['stat']
        st['compagni_max'] = len(membri)
        st['livello_max'] = max((intero(m.get('liv')) or 0 for m in membri), default=0)
        if intero(s.get('karma')) is not None:
            st['karma_max'] = s['karma']
        giorno = minuti_di_gioco(s) // (24 * 60)
        if giorno >= GIORNO_INIZIO:
            st['giorni'] = giorno - GIORNO_INIZIO
        if s.get('finale'):
            st['finale'] = 1
        if intero(s.get('z')) is not None:
            st['livelli_' + str(s['z'])] = 1
        return nascita(mem, gioco_di(s), adesso())

    def nuova(self, a):
        """"Da adesso e' una partita nuova". P' nasce dallo stato piu' recente di P (il suo prec; K di
        P' e' M di quello stato), con 'ultimo' adesso: a parita' di distanza gli stati che seguono
        scelgono P', che e' la piu' recente. P non cambia. Se P e' la corrente, la sessione si chiude su
        P e continua su P' senza vuoti (si riapre all'istante dell'ultimo stato visto), e il prossimo
        stato si confronta con quello di prima; se non lo e', una sua sessione rimasta aperta si
        chiude. P' eredita i caduti di P; i contatori ripartono da zero, i massimi dallo stato; i giorni dello stato non
        sono vissuti in P' ('giorni_iniziali'), e il tempo di prima e' tempo non visto (nascita(), vedi l'intestazione)."""
        P = a['id']
        corrente = P == self.partita
        prec = self.prec if corrente else self.memoria_di(P, 'prec')
        if not prec:
            raise Rifiuto('La partita %d non ha ancora uno stato del gioco da cui ripartire.' % P)
        in_sessione, ultimo = corrente and self.in_sessione, self.ultimo_segnale
        if corrente:
            self.chiudi_sessione()
        else:
            # una sessione rimasta aperta in memoria di P (cronista morto) finisce qui: gli stati
            # che seguono vanno a P'
            mp = self.memoria_di(P)
            if mp.get('sessione'):
                self.chiudi_sospesa(P, mp)
                self.scrivi_memoria(P, mp)
        if self.partita is not None:
            self.salva_memoria()
        ora = adesso()
        rit = ritratto_di(prec)
        imp = {'nome': a['avatar'], 'motori': [prec['motore']] if isinstance(prec.get('motore'), str) else [],
               'ritratti': [] if rit is None else [rit], 'attributi': attributi(prec), 'gioco': gioco_di(prec),
               'reale': ora, 'origine': 'richiesta'}
        P2 = self.db.execute('INSERT INTO partite (avatar, motore, inizio, ultimo, impronta) VALUES (?,?,?,?,?)',
                             (a['avatar'], prec.get('motore'), ora, ora, scrivi_json(imp))).lastrowid
        self.registro.nuova(P, P2, corrente)     # i rami in corso di P continuano in P' (registro.py)
        mem = self.memoria_da_stato(prec)
        mem['caduti'] = list(self.memoria_di(P, 'caduti') or [])
        if prec.get('inventario') is None:       # uno stato senza inventario: gli oggetti noti a P
            mem['oggetti'] = sorted(set(mem['oggetti']) | set(self.memoria_di(P, 'oggetti') or []))
        ricalcola_derivate(mem, self.abitanti)
        self.scrivi_memoria(P2, mem)
        self.evento(prec, 'partita', frase('Comincia il diario di %s' % a['avatar']), partita=P2)
        if corrente:
            self.partita = None      # la sessione di P e' gia' chiusa
            self.cambia_partita(P2)
            if in_sessione:
                self.apri_sessione(self.prec, ultimo)
            self.salva_memoria()
        else:
            self.avanzamento_di(P2)
        return P2, ('Dalla partita %d di %s nasce la partita %d: gli stati da adesso vanno lì '
                    '(ultimo stato visto: %s).' % (P, a['avatar'], P2, gioco_di(prec)))

    def sposta_fondendo(self, tabella, chiavi, da, a):
        """Passi o traguardi di 'da' passano ad 'a'; quelli che 'a' ha gia' restano suoi, con la data
        piu' vecchia fra le due."""
        cond = ' AND '.join('%s=?' % k for k in chiavi)
        righe = self.db.execute('SELECT %s, reale, gioco, mondo FROM %s WHERE partita=?' % (', '.join(chiavi), tabella),
                                (da,)).fetchall()
        for r in righe:
            k, reale, gioco, mondo = tuple(r[:-3]), r[-3], r[-2], r[-1]
            gia = self.db.execute('SELECT reale FROM %s WHERE partita=? AND %s' % (tabella, cond), (a,) + k).fetchone()
            if gia is None:
                self.db.execute('UPDATE %s SET partita=? WHERE partita=? AND %s' % (tabella, cond), (a, da) + k)
                continue
            if reale < gia[0]:
                self.db.execute('UPDATE %s SET reale=?, gioco=?, mondo=? WHERE partita=? AND %s' % (tabella, cond),
                                (reale, gioco, mondo, a) + k)
                if tabella == 'traguardi':       # F5.6: il segno degli aiuti e' quello del traguardo piu' vecchio
                    self.db.execute('UPDATE traguardi SET aiuti=(SELECT aiuti FROM traguardi WHERE partita=? AND %s) '
                                    'WHERE partita=? AND %s' % (cond, cond), (da,) + k + (a,) + k)
            if tabella == 'passi':               # compiuto in una delle due: compiuto (non «escluso») nell'unione
                self.db.execute('UPDATE passi SET escluso=0 WHERE partita=? AND %s AND (SELECT escluso FROM passi '
                                'WHERE partita=? AND %s)=0' % (cond, cond), (a,) + k + (da,) + k)
            self.db.execute('DELETE FROM %s WHERE partita=? AND %s' % (tabella, cond), (da,) + k)
        return len(righe)

    def unisci(self, a, b):
        """A confluisce in B: eventi, passi e traguardi di A passano a B (per passi e traguardi che B ha
        gia' vale la data piu' vecchia; le righe del diario restano tutte, anche doppie); la memoria si
        fonde come dice fondi_memorie(); l'impronta di B unisce motori e ritratti e prende data di gioco,
        ora reale e attributi del primo stato, cioe' della partita cominciata prima; B va dal primo inizio
        all'ultimo stato delle due e A resta come riga con unita_in = B, senza memoria. Se A e' la
        corrente, la sessione si chiude su A prima della fusione (tempo e sessioni di A entrano una
        volta nei totali di B) e il giro dopo riparte su B; se B e' la corrente, continua. Una
        sessione rimasta aperta in memoria dell'altra partita si chiude prima di fondere. Le righe delle
        tabelle della telemetria passano a B (telemetria.unisci()); l'avanzamento di B si ricalcola. Del tempo non
        visto dall'una resta solo cio' che le sessioni dell'altra non hanno visto (visto_da())."""
        A, B = a['id'], b['id']
        if self.partita == A:
            self.chiudi_sessione()
        if self.partita is not None:
            self.salva_memoria()
        ma, mb = self.memoria_di(A), self.memoria_di(B)
        for pid, m in ((A, ma), (B, mb)):
            if pid != self.partita:
                self.chiudi_sospesa(pid, m)
        visti = {A: self.intervalli_visti(A), B: self.intervalli_visti(B)}      # prima che le sessioni passino a B
        n_ev = self.db.execute('UPDATE eventi SET partita=? WHERE partita=?', (B, A)).rowcount
        self.tel.unisci(A, B)
        self.registro.unisci(A, B)       # eventi e rami del registro (anche quelli archiviati)
        self.conv.unisci(A, B)           # F5.6b: le conversazioni e le parole
        self.resoconto.unisci(A, B)      # e i resoconti delle sessioni
        n_pa = self.sposta_fondendo('passi', ('quest', 'passo'), A, B)
        n_tr = self.sposta_fondendo('traguardi', ('traguardo',), A, B)
        for tabella in ('passi_annullati', 'traguardi_annullati'):     # onda 3: e quelli annullati da un caricamento
            self.db.execute('UPDATE %s SET partita=? WHERE partita=?' % tabella, (B, A))
        fusa = fondi_memorie(ma, mb, (a['ultimo'], A) > (b['ultimo'], B), self.abitanti)
        fusa['tempo_non_visto'] = [x for m, altra, ma_altra in ((ma, B, mb), (mb, A, ma))
                                   for x in m.get('tempo_non_visto') or []
                                   if isinstance(x, dict) and not visto_da(x, visti[altra], ma_altra)]
        self.db.execute('DELETE FROM memoria WHERE partita IN (?,?)', (A, B))
        self.scrivi_memoria(B, fusa)
        ia, ib = leggi_json(a['impronta']) or {}, leggi_json(b['impronta']) or {}
        imp = dict(ib)
        imp['motori'] = unione(ib.get('motori'), ia.get('motori'))
        imp['ritratti'] = unione(ib.get('ritratti'), ia.get('ritratti'))
        # il primo stato della partita fusa e' quello della partita cominciata prima: sue la data di
        # gioco e l'ora reale, e suoi gli attributi se li ha (se no, quelli dell'altra)
        inizio = min(a['inizio'], b['inizio'])
        prima, altra = (ia, ib) if (a['inizio'], A) < (b['inizio'], B) else (ib, ia)
        imp['gioco'], imp['reale'] = prima.get('gioco'), prima.get('reale') or inizio
        imp['attributi'] = prima.get('attributi') or altra.get('attributi')
        # gli aiuti (D6a): la partita fusa li ha se li aveva una delle due
        if ia.get('aiuti') or ib.get('aiuti'):
            imp['aiuti'] = 1
            imp['aiuti_reale'] = sorted({x for x in (ia.get('aiuti_reale') or []) + (ib.get('aiuti_reale') or [])
                                         if isinstance(x, str)})[-MAX_AIUTI:]
        self.db.execute('UPDATE partite SET inizio=?, ultimo=?, impronta=? WHERE id=?',
                        (inizio, max(a['ultimo'], b['ultimo']), scrivi_json(imp), B))
        self.db.execute('UPDATE partite SET unita_in=? WHERE id=?', (B, A))
        if self.partita == A:
            self.partita = None      # la sessione di A e' gia' chiusa
            self.cambia_partita(B)
        elif self.partita == B:
            self.ricarica()
        else:
            self.avanzamento_di(B)
        return None, ('La partita %d di %s è unita alla partita %d di %s: %s, %s e %s.'
                      % (A, a['avatar'], B, b['avatar'], conta_it(n_ev, 'evento', 'eventi'), conta_it(n_pa, 'passo', 'passi'),
                         conta_it(n_tr, 'traguardo', 'traguardi')))

    def dal_diario(self, eventi):
        """Cio' che una parte del diario dimostra, per dividi(): (luoghi, livelli, finale, giorni). I
        luoghi sono quelli delle righe 'luogo' e quelli nel cui disco e' scritta una riga qualsiasi
        (come la ripresa di una sessione caricata li', che vi entra senza riga di arrivo); i livelli
        sono le z delle righe; finale dice se c'e' la riga del finale; i giorni in Britannia sono
        quelli dell'ultima riga con una data di gioco o, dopo il finale, dell'ultima riga del finale
        (come in confronta()). Le righe sono quelle di dividi(), in ordine di id."""
        luoghi, livelli, finale, giorni = [], set(), False, None
        for _id, _reale, tipo, _testo, rif, z, x, y, gioco in eventi:
            posti = [rif] if tipo == 'luogo' and rif else []
            if all(intero(v) is not None for v in (x, y, z)) and 0 <= z < len(LIVELLI):
                livelli.add(z)
                l = self.luogo_vicino({'x': x, 'y': y, 'z': z})
                if l:
                    posti.append(l['en'])
            for en in posti:
                if en not in luoghi:
                    luoghi.append(en)
            g = giorni_di(gioco)
            if g is not None and (tipo == 'finale' or not finale):
                giorni = g
            finale = finale or tipo == 'finale'
        return luoghi, livelli, finale, giorni

    def dal_diario_f52(self, eventi, pietre):
        """Cio' che una parte del diario dimostra delle chiavi di F5.2, per dividi(): (profondita', traversate,
        portali rossi e lunari distinti, compagni). Discese e risalite si riconoscono come in segui_livelli()
        dalle righe con una posizione, una dopo l'altra (la prima riga su un livello nuovo e' scritta dove si
        arriva); una ripresa di sessione (un caricamento) o un portale interrompono la discesa. Le destinazioni
        dei portali sono dove sono scritte le loro righe (le pietre lunari dove le dice 'pietre', se c'e');
        i compagni sono quelli delle righe 'si unisce'. Le righe sono quelle di dividi(), in ordine di id."""
        prof, trav, rossi, lunari, compagni = {}, [], [], [], set()
        disc = prima = None
        for _id, _reale, tipo, testo, rif, z, x, y, _gioco in eventi:
            if tipo == 'sessione' and testo.startswith(APRE_SESSIONE):
                disc = prima = None
                continue
            if tipo == 'compagnia' and testo.endswith('si unisce alla compagnia.') and str(rif).isdigit():
                compagni.add(int(rif))
            if not all(intero(v) is not None for v in (x, y, z)):
                continue
            s = {'x': x, 'y': y, 'z': z}
            if tipo == 'viaggio' and testo in ROSSO + LUNARE:
                i, lista = (indice_rosso(s), rossi) if testo in ROSSO else (indice_pietra(s, pietre), lunari)
                if i is not None and i not in lista:
                    lista.append(i)
                disc = None
            elif prima is not None and z != prima['z']:
                ing = self.ingressi.discesa(None, s)
                if ing and prima['z'] == ing['z']:
                    disc = {'ingresso': ing['id'], 'base': ing['z']}
                    if 1 <= z <= 4:
                        prof[ing['id']] = max(prof.get(ing['id'], 0), z)
                else:
                    ing = self.ingressi.risalita(None, s)
                    if ing and disc:
                        coppia = [disc['ingresso'], ing['id']]
                        if disc['base'] == ing['z'] == 0 and coppia[0] != coppia[1] and coppia not in trav:
                            trav.append(coppia)
                        disc = None
                    elif disc and z in (0, 5):
                        disc = None
                    elif disc and 1 <= z <= 4:
                        prof[disc['ingresso']] = max(prof.get(disc['ingresso'], 0), z)
            prima = s
        return prof, trav, rossi, lunari, compagni

    def avanzamento_di(self, pid):
        """L'avanzamento dei traguardi di una partita che non e' la corrente (dopo nuova, unisci o dividi),
        valutato sulla sua memoria e sul suo ultimo stato ({} se non ne ha)."""
        salvati = (self.partita, self.mem, self.sbloccati)
        try:
            self.partita = pid
            self.mem = completa_memoria(self.memoria_di(pid))
            self.sbloccati = {r[0] for r in self.db.execute('SELECT traguardo FROM traguardi WHERE partita=?', (pid,))}
            av = self.calcola_avanzamento(self.mem.get('prec') or {})
        finally:
            self.partita, self.mem, self.sbloccati = salvati
        self.scrivi_memoria(pid, {'avanzamento': av})

    def dividi(self, a, eid, e_reale, e_gioco):
        """Dall'evento E in poi la partita A e' un'altra, A' (origine 'divisione', con il nome e i
        ritratti di A): passano ad A' gli eventi di A con id >= E, e i passi e i traguardi di A
        registrati dall'istante di E in poi. Se A e' la corrente, la sessione in corso continua su A'
        (e il suo tempo, alla chiusura, va tutto ad A'). I contatori che il diario sa ricostruire
        (STAT_DAGLI_EVENTI) si ricalcolano per tutte e due.
        A' riceve il prec di A (lo stato piu' recente e' della parte finale) e ne ricava conosciuti,
        luoghi, oggetti, livello ed esperienza per attore e massimi come memoria_da_stato(), piu'
        incontri, oggetti, luoghi, livelli e finale dei suoi eventi; passi, esperienza guadagnata,
        riposi e caricamenti partono da zero.
        Ad A resta solo cio' che il diario prima di E dimostra: luoghi, livelli, finale e giorni come
        li legge dal_diario(), conosciuti e oggetti meno quelli incontrati o presi dopo E (le righe dopo
        E, e cio' che un caricamento ha portato in memoria senza riga subito prima di E o dopo). Si azzerano
        i massimi (livello, compagnia, karma) e livello ed esperienza per attore: A perde il prec, e il
        suo prossimo stato, trattato come un caricamento, li rifa' senza righe ne' esperienza
        guadagnata. Passi, esperienza guadagnata, riposi e caricamenti non si sanno dividere e restano
        ad A (anche la parte dopo E), ma sotto la soglia di ogni traguardo passato ad A' che ne
        dipende: registrato dopo E, dice che a E la soglia non era raggiunta. Cosi' al primo stato di A
        tornano, 'gia' compiuti prima del diario', solo i traguardi che lo stato o il diario di A
        dimostrano, e non quelli della parte passata ad A'.
        F5.2: profondita', traversate, destinazioni dei portali e compagni si ricostruiscono per tutte e
        due dal loro diario (dal_diario_f52()), e A' aggiunge cio' che il suo stato mostra (compagni,
        meditazioni, oggetti posseduti, incantesimi); ad A si azzera cio' che il diario non dice. Le uccisioni
        stimate e gli altri contatori nuovi restano ad A come i passi; secondi totali e sessione piu' lunga
        si ricalcolano. Le tabelle della telemetria le divide telemetria.dividi() (per istante dove si
        puo'; calore e alcuni record restano ad A: vedi la sua intestazione). L'avanzamento dei traguardi si
        ricalcola. Tempo non visto e giorni iniziali (vedi l'intestazione): A' parte da E ('giorni_iniziali' a E, e il
        tratto 'inizio'); i tratti 'salto' vanno alla parte in cui il cronista li ha scoperti."""
        A = a['id']
        corrente = self.partita == A
        if self.partita is not None:
            self.salva_memoria()
        ma = self.memoria_di(A)
        if not corrente:
            self.chiudi_sospesa(A, ma)
        eventi = self.db.execute('SELECT id, reale, tipo, testo, rif, z, x, y, gioco FROM eventi WHERE partita=? ORDER BY id',
                                 (A,)).fetchall()
        ia = leggi_json(a['impronta']) or {}
        imp = {'nome': a['avatar'], 'motori': list(ia.get('motori') or []), 'ritratti': list(ia.get('ritratti') or []),
               'attributi': None, 'gioco': e_gioco, 'reale': e_reale, 'origine': 'divisione'}
        if ia.get('aiuti'):          # A' ha gli aiuti visti da E in poi (dividi_aiuti())
            istanti = [x for x in ia.get('aiuti_reale') or [] if isinstance(x, str) and x >= e_reale]
            if istanti:
                imp['aiuti'], imp['aiuti_reale'] = 1, istanti
        A2 = self.db.execute('INSERT INTO partite (avatar, motore, inizio, ultimo, impronta) VALUES (?,?,?,?,?)',
                             (a['avatar'], a['motore'], e_reale, a['ultimo'], scrivi_json(imp))).lastrowid
        # gli eventi cambiano partita e basta (UPDATE): gli id restano, e con loro le annotazioni del
        # sito ('evento:ID'). A' va dall'istante di E all'ultimo stato di A; A finisce al suo ultimo evento
        n_ev = self.db.execute('UPDATE eventi SET partita=? WHERE partita=? AND id>=?', (A2, A, eid)).rowcount
        n_pa = self.db.execute('UPDATE passi SET partita=? WHERE partita=? AND reale>=?', (A2, A, e_reale)).rowcount
        n_tr = self.db.execute('UPDATE traguardi SET partita=? WHERE partita=? AND reale>=?', (A2, A, e_reale)).rowcount
        for tabella in ('passi_annullati', 'traguardi_annullati'):     # onda 3: e quelli annullati da un caricamento
            self.db.execute('UPDATE %s SET partita=? WHERE partita=? AND reale>=?' % tabella, (A2, A, e_reale))
        self.tel.dividi(A, A2, e_reale, e_gioco, intero((ma.get('sessione') or {}).get('id')) if corrente else None)
        self.registro.dividi(A, A2, e_reale, corrente)      # eventi e rami del registro, per istante
        self.conv.dividi(A, A2, e_reale)                    # F5.6b: le conversazioni, per istante di fine
        self.resoconto.dividi(A, A2)                        # i resoconti seguono la loro sessione
        self.dividi_aiuti(A, A2, ia, imp, e_reale)
        fine2 = self.db.execute('SELECT MAX(reale) FROM eventi WHERE partita=?', (A2,)).fetchone()[0]
        self.db.execute('UPDATE partite SET inizio=?, ultimo=? WHERE id=?', (e_reale, max(a['ultimo'], fine2 or e_reale), A2))
        resto = self.db.execute('SELECT MAX(reale) FROM eventi WHERE partita=?', (A,)).fetchone()[0]
        self.db.execute('UPDATE partite SET ultimo=? WHERE id=?', (resto or a['inizio'], A))
        conta_a, conta_b = contatori_dagli_eventi(eventi, eid, e_reale)
        prima = [x for x in eventi if x[0] < eid]
        dopo = [x for x in eventi if x[0] >= eid]
        rif = lambda tipo: [x[4] for x in dopo if x[2] == tipo and x[4] is not None]
        # cio' che un caricamento ha portato in memoria senza riga sta con la prima riga di A scritta
        # dopo (annota_senza_riga()): dopo il taglio se quella riga e' E o una successiva, o se non
        # ce n'e' nessuna
        silenti = [x for x in ma.get('senza_riga') or []
                   if isinstance(x, list) and len(x) == 3 and intero(x[2]) is not None]
        riga_dopo = lambda ultimo: next((x[0] for x in eventi if x[0] > ultimo), eid)
        silenti_dopo = [x for x in silenti if riga_dopo(x[2]) >= eid]
        incontri = {int(r) for r in rif('incontro') if str(r).isdigit()} \
            | {r for t, r, _ in silenti_dopo if t == 'incontro'}
        oggetti = {int(r) for r in rif('oggetto') if str(r).isdigit()} | {r for t, r, _ in silenti_dopo if t == 'oggetto'}
        # F6.2: le reazioni sentite da E in poi (righe 'reazione', rif l'id), e quelle che un caricamento ha portato
        reazioni = set(rif('reazione')) | {r for t, r, _ in silenti_dopo if t == 'reazione'}
        # A'
        prec = ma.get('prec')
        mb = self.memoria_da_stato(prec) if prec else completa_memoria({})
        luoghi, livelli, finale, giorni = self.dal_diario(dopo)
        mb['luoghi'] = unione(luoghi, mb['luoghi'])
        mb['conosciuti'] = sorted(set(mb['conosciuti']) | incontri)
        mb['oggetti'] = sorted(set(mb['oggetti']) | oggetti
                               | (set(ma.get('oggetti') or []) if (prec or {}).get('inventario') is None else set()))
        mb['caduti'] = list(ma.get('caduti') or [])
        # onda 3: la fotografia del finale va con la riga del finale; le nascite dei ricordi si riseminano dal diario
        finale_dopo = any(x[2] == 'finale' for x in dopo)
        mb['finale_stato'] = ma.get('finale_stato') if finale_dopo else None
        ma['finale_stato'] = None if finale_dopo else ma.get('finale_stato')
        ma['nascite'] = mb['nascite'] = None
        mb['reazioni'] = unione(mb['reazioni'], [r for r in unione(ma.get('reazioni'), sorted(reazioni)) if r in reazioni])
        mb['senza_riga'] = silenti_dopo
        if isinstance(ma.get('registro'), dict):         # F5.6: A' e' storia di A, seguita dal registro come lei
            mb['registro'] = json.loads(scrivi_json(ma['registro']))
        mb['sessione'] = ma.get('sessione') if corrente else None
        # F5.2: profondita', traversate, portali e compagni che il diario dopo E dimostra; la discesa in corso
        # e lo stato della sessione (che continua su A') se A e' la corrente
        pietre = (prec or {}).get('pietre')
        prof, trav, rossi, lunari, compagni = self.dal_diario_f52(dopo, pietre)
        for k, z in prof.items():
            mb['profondita'][k] = max(mb['profondita'].get(k, 0), z)
        mb['traversate'] = unione(mb['traversate'], trav)
        mb['rossi'], mb['lunari'] = unione(mb['rossi'], rossi), unione(mb['lunari'], lunari)
        mb['compagni'] = sorted(set(mb['compagni']) | compagni)
        # tempo non visto (vedi l'intestazione): ad A' i tratti 'salto' scoperti da E in poi e il suo 'inizio' a E, da cui
        # partono anche i suoi giorni; visto fin dove sono arrivati il suo diario e il suo stato
        g_e = e_gioco if minuti_del_gioco(e_gioco) else next((x[8] for x in dopo if minuti_del_gioco(x[8])), e_gioco)
        mb['tempo_non_visto'] = [x for x in ma.get('tempo_non_visto') or [] if isinstance(x, dict)
                                 and x.get('perche') != 'inizio' and (x.get('reale') or '') >= e_reale]
        mb['visto_fino'] = max([minuti_di_gioco(prec) if prec else 0] + [minuti_del_gioco(x[8]) for x in dopo]) or None
        nascita(mb, g_e, e_reale)
        if corrente:
            mb['discesa'], mb['telemetria'] = ma.get('discesa'), ma.get('telemetria') or {}
        if ma.get('contatori_dal'):
            mb['contatori_dal'] = ma['contatori_dal']      # A' e' storia di A: i contatori nuovi non l'hanno vista tutta
        st = mb['stat']
        st.update(conta_b)
        st['secondi_totali'] = st.get('secondi_di_gioco', 0)
        st.update({'livelli_%d' % z: 1 for z in livelli})
        if finale and not st.get('finale'):          # il prec e' un salvataggio di prima del finale
            st['finale'] = 1
            if giorni is not None:
                st['giorni'] = giorni
        # A: solo cio' che il diario prima di E dimostra (vedi sopra)
        luoghi, livelli, finale, giorni = self.dal_diario(prima)
        spostati = {r[0] for r in self.db.execute('SELECT traguardo FROM traguardi WHERE partita=?', (A2,))}
        st = {k: v for k, v in (ma.get('stat') or {}).items() if k in STAT_SOMMA}
        for t in self.traguardi:
            c, k = t['condizione'], t['condizione'].get('nome')
            if t['id'] in spostati and c.get('tipo') == 'stat' and k in st and k not in STAT_DAGLI_EVENTI \
                    and isinstance(st[k], (int, float)) and isinstance(c.get('min'), (int, float)) and st[k] >= c['min'] > 0:
                st[k] = c['min'] - 1
        st.update(conta_a)
        st.update({'livelli_%d' % z: 1 for z in livelli})
        if finale:
            st['finale'] = 1
        if giorni is not None:
            st['giorni'] = giorni
        ma['stat'], ma['luoghi'] = st, luoghi
        ma['prec'], ma['sessione'], ma['caduti'], ma['liv'], ma['esp'] = None, None, [], {}, {}
        ma['conosciuti'] = [n for n in ma.get('conosciuti') or [] if n not in incontri]
        ma['oggetti'] = [o for o in ma.get('oggetti') or [] if o not in oggetti]
        ma['reazioni'] = [r for r in ma.get('reazioni') or [] if r not in reazioni]
        ma['senza_riga'] = [x for x in silenti if x not in silenti_dopo]
        # F5.2: ad A restano profondita', traversate, portali e compagni del diario prima di E; cio' che il
        # diario non dice (meditazioni, oggetti posseduti, incantesimi, punti, discese con Shamino) si azzera,
        # e il prossimo stato di A lo rifa' da se' (le uccisioni stimate restano, come i passi)
        prof, trav, rossi, lunari, compagni = self.dal_diario_f52(prima, pietre)
        ma['profondita'], ma['traversate'], ma['rossi'], ma['lunari'] = prof, trav, rossi, lunari
        ma['compagni'] = sorted(compagni)
        ma['meditati'], ma['incantesimi'], ma['punti'], ma['discese_shamino'] = [], [], {}, []
        if 'libro' in ma:
            ma['libro'] = []
        ma['posseduti'] = {'obj': [], 'coppie': []}
        # ad A il suo 'inizio' e i tratti scoperti prima di E; visto fin dove arriva il suo diario (i giorni iniziali restano)
        ma['tempo_non_visto'] = [x for x in ma.get('tempo_non_visto') or [] if isinstance(x, dict)
                                 and (x.get('perche') == 'inizio' or (x.get('reale') or '') < e_reale)]
        ma['visto_fino'] = max([minuti_del_gioco(ia.get('gioco'))] + [minuti_del_gioco(x[8]) for x in prima]) or None
        ma['discesa'], ma['telemetria'], ma['avanzamento'] = None, {}, {}
        ma['stat']['secondi_totali'] = ma['stat'].get('secondi_di_gioco', 0)
        for m, pid in ((ma, A), (mb, A2)):
            m['stat']['sessione_max'] = self.db.execute('SELECT MAX(secondi) FROM sessioni WHERE partita=? AND fine IS NOT NULL',
                                                        (pid,)).fetchone()[0] or 0
        completa_memoria(ma)             # i contatori che A non tiene (karma_calo_max) ripartono da 0
        ricalcola_derivate(ma, self.abitanti)
        ricalcola_derivate(mb, self.abitanti)
        self.scrivi_memoria(A, ma)
        self.scrivi_memoria(A2, mb)
        # onda 4: le righe «gia' compiuto» dei capitoli stanno in fondo al diario e vanno ad A'; ad A tornano quelli che i
        # suoi passi chiudono
        self.capitoli.dal_passato(A, dict(ma, valutati=None))
        if corrente:
            self.partita = A2        # la sessione in corso passa ad A' cosi' com'e'
            self.ricarica()
        else:
            self.avanzamento_di(A2)
        self.avanzamento_di(A)
        return A2, ("La partita %d di %s è divisa: dall'evento %d in poi è la partita %d (%s, %s e %s)."
                    % (A, a['avatar'], eid, A2, conta_it(n_ev, 'evento', 'eventi'), conta_it(n_pa, 'passo', 'passi'),
                       conta_it(n_tr, 'traguardo', 'traguardi')))

    # ----- F5.5: registro degli eventi, aiuti, archivio del grezzo ----------------------------------------------------
    def giro_registro(self, ultimo=False):
        """La coda del registro (registro.py), nella sua transazione: un suo errore si stampa (una volta per motivo) e il
        giro continua con lo stato; i segmenti restano nella coda e si riprovano al giro dopo."""
        impronta = json.loads(scrivi_json(self.impronta)) if self.impronta is not None else None
        try:
            nuovi = self.registro.giro(ultimo)
        except Exception as e:
            self.db.rollback()
            self.registro.dimentica()
            self.impronta = impronta     # segna_aiuti() puo' averla cambiata in memoria, e il rollback l'ha tolta dal database
            motivo = '%s: %s' % (type(e).__name__, e)
            if isinstance(e, sqlite3.OperationalError) and ('locked' in str(e) or 'busy' in str(e)):
                self.registro.di('cronaca occupata, la coda si riprova al prossimo giro')
            elif motivo not in self.registro.detti:
                traceback.print_exc()
                self.registro.di('errore (%s): la coda resta dov\'e\'' % motivo)
            nuovi = 0
        # F5.6b: le conversazioni arrivate, nella loro transazione, dopo la coda (le righe di rami dei loro rami ci sono
        # gia'); un errore lascia i file dove sono, e si riprova al giro dopo
        try:
            if self.conv.giro(ultimo) or self.da_rivedere:
                self.dette = None            # onda 3: una conversazione nuova, o un caricamento che ne abbandona (conversato())
        except Exception as e:
            self.db.rollback()
            self.conv.dimentica()
            self.registro.dimentica()
            motivo = '%s: %s' % (type(e).__name__, e)
            if isinstance(e, sqlite3.OperationalError) and ('locked' in str(e) or 'busy' in str(e)):
                self.conv.di('cronaca occupata, si riprova al prossimo giro')
            elif motivo not in self.conv.detti:
                traceback.print_exc()
                self.conv.di('errore (%s): i file restano dove sono' % motivo)
        # F5.6: gli eventi nuovi nel cubo, nelle battaglie e nei record (aggregati.py), nella loro transazione: un errore
        # disfa solo il loro passo, che si riprova al giro dopo
        self.agg.giro(ultimo)
        return nuovi

    def archivia_finite(self):
        """Il grezzo del registro delle partite finite e non in gioco in privato/archivio/ (D4a, registro.archivia()): a
        ogni avvio (tutte) e quando si chiude la sessione di una partita finita. Ogni partita nella sua transazione."""
        try:
            if self.db.in_transaction:
                self.db.commit()
            if self.da_archiviare:
                for pid in sorted(self.da_archiviare):
                    if not (pid == self.partita and self.in_sessione):
                        self.registro.archivia_finite(solo=pid)
                        self.da_archiviare.discard(pid)
            else:
                self.registro.archivia_finite()
        except Exception:
            traceback.print_exc()
            self.db.rollback()
            self.da_archiviare = set()

    def segna_aiuti(self, pid, reale, fonte):
        """La partita pid e' «con aiuti» (D6a: modalita' dio, lancio illimitato, le voci del menu di Iolo che creano o
        cambiano): nell'impronta 'aiuti' 1 e, in 'aiuti_reale', gli istanti in cui lo si e' visto (al piu' MAX_AIUTI, uno
        ogni dieci secondi). Esclude la partita dai record di sempre (telemetria.con_aiuti()). fonte: 'stato' (il campo
        'aiuti' di vivo.json che si accende) o 'registro' (un evento 'trucco' con "aiuto":1)."""
        if pid is None:
            return
        if pid == self.partita and self.impronta is not None:
            imp = self.impronta
        else:
            r = self.db.execute('SELECT impronta FROM partite WHERE id=?', (pid,)).fetchone()
            if not r:
                return
            imp = leggi_json(r[0]) or {}
        istanti = sorted(x for x in imp.get('aiuti_reale') or [] if isinstance(x, str))
        nuova = not imp.get('aiuti')
        t = secondi(reale)
        vicino = any(t is not None and secondi(x) is not None and abs(secondi(x) - t) < 10 for x in istanti)
        if not nuova and (vicino or len(istanti) >= MAX_AIUTI):
            return
        imp['aiuti'] = 1
        if not vicino and len(istanti) < MAX_AIUTI:
            istanti = sorted(istanti + [reale])
        imp['aiuti_reale'] = istanti
        self.db.execute('UPDATE partite SET impronta=? WHERE id=?', (scrivi_json(imp), pid))
        self.agg.aiuti_cache.pop(pid, None)
        if nuova:
            print('cronista: la partita %d e\' «con aiuti» (%s, %s)' % (pid, fonte, reale), file=sys.stderr)

    def aiuti_dallo_stato(self, s, nuova_sessione):
        """Il campo 'aiuti' di vivo.json (1 da quando nella sessione del motore si e' usato un trucco vero) che si accende:
        la partita dello stato e' «con aiuti». Come 'caricamenti', e' del motore, non della partita: lo si confronta con
        l'ultimo stato visto, di qualunque partita (un'altra partita caricata dopo il trucco non lo eredita)."""
        if 'aiuti' not in s:
            self.aiuti_visto = None
            return
        a = s['aiuti'] in (1, True)
        base = self.aiuti_visto
        if base is None and not nuova_sessione:
            base = (self.prec or {}).get('aiuti') in (1, True)
        self.aiuti_visto = a
        # senza un confronto (cronista appena partito) una partita gia' segnata non riceve un istante in piu'
        if a and not base and not (base is None and (self.impronta or {}).get('aiuti')):
            self.segna_aiuti(self.partita, adesso(), 'stato')

    def dividi_aiuti(self, A, A2, ia, imp2, e_reale):
        """Dopo una divisione ad A restano gli aiuti visti prima di E (ad A' quelli da E in poi sono gia' nella sua
        impronta); un segno senza istanti resta ad A."""
        if not ia.get('aiuti'):
            return
        istanti = [x for x in ia.get('aiuti_reale') or [] if isinstance(x, str)]
        prima = [x for x in istanti if x < e_reale]
        if not istanti or prima == istanti:
            return
        r = self.db.execute('SELECT impronta FROM partite WHERE id=?', (A,)).fetchone()
        imp = (leggi_json(r[0]) if r else None) or dict(ia)
        if prima:
            imp['aiuti'], imp['aiuti_reale'] = 1, prima
        else:
            imp.pop('aiuti', None)
            imp.pop('aiuti_reale', None)
        self.db.execute('UPDATE partite SET impronta=? WHERE id=?', (scrivi_json(imp), A))

    def semina_motore(self, s):
        """Al primo stato che questo cronista elabora (appena partito, o dopo un giro scartato: ricomincia()): se un
        cronista di prima ha gia' visto questa sessione del motore (il campo 'sessione' di vivo.json, che cambia a ogni
        avvio del motore), i contatori del motore (caricamenti e CONTATORI_MOTORE, che contano dall'avvio del motore)
        ripartono dall'ultimo stato visto di quella sessione, di qualunque partita, e non da zero: un cronista
        riavviato a gioco acceso non li risomma (rilievo 5 dell'audit del 15/12/2026)."""
        self.motore_seminato = True
        ses, motore = s.get('sessione'), s.get('motore')
        if not isinstance(ses, str) or not ses:
            return
        visto = None
        for _, valore in self.db.execute("SELECT m.partita, m.valore FROM memoria m JOIN partite p ON p.id = m.partita "
                                         "WHERE m.chiave = 'prec' AND instr(m.valore, ?) > 0 ORDER BY p.ultimo DESC, p.id DESC",
                                         (json.dumps(ses),)):
            p = leggi_json(valore)
            if isinstance(p, dict) and p.get('sessione') == ses and p.get('motore') == motore:
                visto = p
                break
        if visto is None:
            return
        for k, v in contatori_dello_stato(visto).items():
            self.contatori_visti.setdefault((motore, k), v)
        if self.caricamenti is None:
            self.caricamenti = intero(visto.get('caricamenti'))

    def gioco_aperto(self):
        """True se il gioco e' aperto: la cartella del gioco (--gioco, quella di gioca.sh) ha il lucchetto che gioca.sh
        prende e ScummVM eredita; False se il lucchetto e' libero; None se non lo si sa (nessuna cartella data, o non
        si apre)."""
        if not self.gioco:
            return None
        try:
            fd = os.open(self.gioco, os.O_RDONLY | os.O_DIRECTORY)
        except OSError:
            return None
        try:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        except OSError:
            return None
        else:
            fcntl.flock(fd, fcntl.LOCK_UN)
            return False
        finally:
            os.close(fd)

    def gioco_trattiene(self, fermo):
        """Dopo 'fermo' secondi senza stati nuovi la sessione resta aperta perche' il gioco e' ancora aperto (il menu
        di ScummVM, un dialogo avviato da uno script: rilievo 12 dell'audit del 15/12/2026)? Al piu' per
        FINE_SESSIONE_GIOCO_APERTO secondi."""
        return fermo <= FINE_SESSIONE_GIOCO_APERTO and self.gioco_aperto() is True

    def contatori_del_motore(self, s, p, nuova_sessione):
        """I contatori cumulativi dello stato (CONTATORI_MOTORE, dall'avvio del motore): come 'caricamenti',
        la differenza con l'ultimo stato visto dello stesso motore, di qualunque partita (o, se il cronista e' appena
        ripartito a sessione aperta, con lo stato precedente della partita); un calo e' un motore ripartito, che conta
        da zero. La statistica nasce al primo stato che ha il contatore."""
        motore = s.get('motore')
        for k, v in contatori_dello_stato(s).items():
            base = self.contatori_visti.get((motore, k))
            if base is None and not nuova_sessione and p.get('motore') == motore:
                base = contatori_dello_stato(p).get(k)
            self.stat(k, somma=v - base if base is not None and v >= base else v)
            self.contatori_visti[(motore, k)] = v

    # ----- scrittura -------------------------------------------------------------------
    def evento(self, s, tipo, testo, rif=None, pos=True, reale=None, partita=None):
        gioco = gioco_di(s)
        x, y, z = (s.get('x'), s.get('y'), s.get('z')) if (s and pos) else (None, None, None)
        self.db.execute('INSERT INTO eventi (partita, reale, gioco, tipo, testo, x, y, z, rif, mondo) '
                        'VALUES (?,?,?,?,?,?,?,?,?,?)', (self.partita if partita is None else partita, reale or adesso(),
                                                       gioco, tipo, testo, x, y, z, rif, mondo_di(s)))

    def registra_passo(self, quest, passo, gioco, s, escluso=0):
        """Un passo nella tabella passi, con il mondo dello stato (onda 3: rivedi_annullate())."""
        self.db.execute('INSERT INTO passi (partita, quest, passo, reale, gioco, escluso, mondo) VALUES (?,?,?,?,?,?,?)',
                        (self.partita, quest, passo, adesso(), gioco, escluso, mondo_di(s)))

    def cominciata(self, q):
        """La missione q della partita corrente ha almeno un passo compiuto che non e' escluso (onda 3): solo allora le
        sue esclusioni ('escluso_se') valgono, e solo allora e' aperta."""
        return any((q['id'], pa['id']) in self.fatti and (q['id'], pa['id']) not in self.esclusi
                   for pa in q.get('passi', []))

    def ritira_esclusioni_orfane(self, pid=None):
        """Onda 3 (codice-onda2.md, rilievo 1): le esclusioni di una missione che non ha nessun passo compiuto non valgono.
        Quelle registrate prima della correzione (una «strada diversa» che apriva e raccontava una missione mai
        cominciata: Michael ucciso senza aver visto lo spettro) si tolgono, con le loro righe del diario: si
        registreranno, con una riga nuova, se e quando la missione comincia. Di tutte le partite (all'avvio, da migra())
        o di una sola. Restituisce quanti passi ha tolto."""
        cond, arg = ('partita=?', (pid,)) if pid is not None else ('1=1', ())
        orfane = self.db.execute('SELECT partita, quest FROM passi WHERE %s GROUP BY partita, quest HAVING MIN(escluso)=1'
                                 % cond, arg).fetchall()
        tolti = 0
        for partita, quest in orfane:
            for (passo,) in self.db.execute('SELECT passo FROM passi WHERE partita=? AND quest=? AND escluso=1',
                                            (partita, quest)).fetchall():
                self.db.execute("DELETE FROM eventi WHERE partita=? AND tipo='quest' AND rif=?",
                                (partita, '%s/%s' % (quest, passo)))
                tolti += 1
            self.db.execute('DELETE FROM passi WHERE partita=? AND quest=? AND escluso=1', (partita, quest))
            if partita == getattr(self, 'partita', None):
                self.fatti = {f for f in self.fatti if f[0] != quest or f not in self.esclusi}
                self.esclusi = {f for f in self.esclusi if f[0] != quest}
        return tolti

    def annota_senza_riga(self, tipo, rif):
        """Un abitante ('incontro') o un oggetto chiave ('oggetto') che un caricamento porta in memoria
        senza riga di diario, con l'id dell'ultimo evento gia' scritto (gli id crescono per tutte le
        partite). Per dividi() sta con la prima riga della partita scritta dopo (un passo o un traguardo
        'gia' compiuto' dello stesso campione, o la riga che segue): passa ad A' con lei, al posto della
        riga che manca. Al primo stato di una partita non serve: non c'e' niente prima."""
        ultimo = self.db.execute('SELECT MAX(id) FROM eventi').fetchone()[0] or 0
        self.mem['senza_riga'].append([tipo, rif, ultimo])

    # ----- condizioni --------------------------------------------------------------------
    def indice(self, s):
        """Gli oggetti e le coppie (oggetto, qualita') dell'inventario dello stato, calcolati una volta per stato."""
        if self.ind_di is not s:
            inv = [o for o in s.get('inventario') or [] if o]
            self.ind_di, self.ind = s, ({o[0] for o in inv}, {(o[0], o[1]) for o in inv if len(o) > 1})
        return self.ind

    def quantita(self, s, obj):
        return telemetria.quantita(s.get('inventario'), obj, self.impilabili)

    def incerta(self, c, carriera):
        """La condizione c riguarda la storia vista dal diario (STORIA, o una statistica che non si legge dallo stato) e
        la partita ha del tempo di gioco che il diario non ha visto: vale solo come limite inferiore (vedi l'intestazione)."""
        if carriera:
            return False
        t = c.get('tipo')
        # un conteggio del registro e' anche un limite inferiore se il registro non ha seguito tutta la partita
        # (una ScummVM senza registro o con il registro spento: aggregati.registro_parziale(), METRICHE.md §4)
        if t in ('conteggio', 'chiesto', 'detto') and self.agg.registro_parziale():
            return True
        if not self.mem.get('tempo_non_visto'):
            return False
        return t in STORIA or t == 'stat' and c.get('nome') not in STAT_DELLO_STATO

    def vero(self, c, s, carriera=False, neg=False):
        """La condizione c e' vera nello stato s (e nella memoria della partita)? Con carriera le statistiche
        sono quelle di tutte le partite vive (stat_carriera()). neg dice che c sta sotto un numero dispari di 'non':
        li' una condizione incerta() si da' per vera, perche' non si puo' escludere che il tempo non visto la renda tale
        (il finale «in meno di venti ore» o «senza mai cadere» non si da' se il diario non ha visto tutto)."""
        if neg and self.incerta(c, carriera):
            return True
        t = c.get('tipo')
        if t == 'flag':
            f = s.get('_flag') or []
            return c['npc'] < len(f) and bool(f[c['npc']] & (1 << c['bit']))
        if t == 'oggetto':
            oggetti, coppie = self.indice(s)
            if 'qual' not in c or c['qual'] is None:
                return c['obj'] in oggetti
            return (c['obj'], c['qual']) in coppie
        if t == 'oggetti':          # quanti oggetti diversi di un elenco (es. rune, pietre lunari)
            presenti = self.indice(s)[0] & set(c['obj'])
            return len(presenti) >= c.get('min', len(c['obj']))
        if t == 'luogo':
            return s.get('z') == c['z'] and math.hypot(s['x'] - c['x'], s['y'] - c['y']) <= c.get('r', 3)
        if t == 'karma_min':
            return s.get('karma', 0) >= c['valore']
        if t == 'karma_max':
            return s.get('karma', 99) <= c['valore']
        if t == 'compagnia':
            return c['npc'] in s.get('_membri', [])
        if t == 'livello':
            return s.get('z') == c['z']
        if t == 'veicolo':
            return s.get('veicolo') == c['obj']
        if t == 'gargoyle':
            return bool(s.get('gargoyle'))
        if t == 'missione':         # tutti i passi di una missione del catalogo registrati (in momenti anche diversi)
            q = self.missioni.get(c.get('id'))
            return bool(q) and all((c['id'], pa) in self.fatti for pa in q)
        if t == 'quest':            # byte OBJLIST 0x1bf1 (Lord British ha affidato la missione, ecc.)
            return s.get('quest', 0) >= c.get('valore', 1)
        if t == 'livello_personaggio':
            return any(m.get('liv', 0) >= c['min'] and ('npc' not in c or m.get('n') == c['npc'])
                       for m in s.get('compagnia', []))
        if t == 'pietra_raccolta':
            pietre = s.get('pietre')
            return bool(pietre) and tuple(pietre[c['i']]) == (0, 0, 0)
        if t == 'pietra_posata':
            pietre = s.get('pietre')
            return bool(pietre) and tuple(pietre[c['i']]) not in ((0, 0, 0), PIETRE_INIZIALI[c['i']])
        if t == 'timer':
            timer = s.get('timer') or []
            return c['i'] < len(timer) and timer[c['i']] >= c.get('min', 1)
        if t == 'alcol':
            return s.get('alcol', 0) >= c.get('min', 1)
        if t == 'stat':
            return (self.stat_carriera(c['nome']) if carriera else self.stat(c['nome'])) >= c['min']
        if t == 'non':
            return not self.vero(c['di'], s, carriera, not neg)
        if t == 'tutte':
            return all(self.vero(x, s, carriera, neg) for x in c['di'])
        if t == 'una':
            return any(self.vero(x, s, carriera, neg) for x in c['di'])
        # i tipi di F5.2 (traguardi_verificati.md 1.2), tutti in memoria, senza query
        if t == 'profondita':       # dopo una discesa riconosciuta da quell'ingresso (segui_livelli())
            return self.mem['profondita'].get(c.get('ingresso'), 0) >= c.get('min', 1)
        if t == 'traversata':       # giu' da un ingresso e su da un altro, senza caricamenti ne' teletrasporti
            da, a = lista_di(c.get('da')), lista_di(c.get('a'))
            coppie = [[x, y] for x in da for y in a] + ([[y, x] for x in da for y in a] if c.get('anche_inverso') else [])
            return any(k in self.mem['traversate'] for k in coppie)
        if t == 'punti':            # punti toccati in momenti diversi (tocca_punti())
            chiave = c.get('_chiave')
            return len(self.mem['punti'].get(chiave, [])) >= c.get('min', len(self.punti.get(chiave, [])) or 1)
        if t == 'quantita':
            return (self.quantita(s, c.get('obj')) or 0) >= c.get('min', 1)
        if t == 'collezione':       # qualita' diverse dello stesso oggetto (i libri sono tutti l'oggetto 151)
            qual = set(c.get('qual') or [])
            trovate = {q for o, q in self.indice(s)[1] if o == c.get('obj') and q in qual}
            return len(trovate) >= c.get('min', len(qual))
        if t == 'posseduti':        # posseduti almeno una volta nella partita
            n, tot = self.posseduti_n(c)
            return n >= c.get('min', tot)
        if t == 'traguardo':
            return c.get('id') in self.sbloccati or c.get('id') in self.sbloccati_carriera
        if t == 'traguardi':        # quanti nella partita, carriera esclusa
            return len(self.sbloccati) >= c.get('min', 1)
        if t == 'sito':
            n = self.conta_sito(c.get('tabella'))
            return n is not None and n >= c.get('min', 1)
        if t == 'carriera':
            n = self.fatto_carriera(c.get('fatto'))
            return n is not None and n >= c.get('min', 1)
        # F5.6: i conteggi degli eventi del registro, sulla storia della partita (aggregati.py, METRICHE.md §4), e i membri a
        # cavallo nello stato
        if t == 'conteggio':
            return self.agg.conteggio(c, carriera) >= c.get('min', 1)
        if t == 'cavalca':
            return cavalieri(s) >= c.get('min', 1)
        # onda 3 (contenuti.md 8 e proposta 4): le conversazioni registrate (conversato()), per le battute senza un bit:
        # 'chiesto', una domanda a cui ha risposto quella parola chiave del copione; 'detto', una frase che il gioco ha
        # scritto (il PNG o il narratore, mai cio' che ha scritto il giocatore)
        if t == 'chiesto':
            chieste = self.conversato(c['npc'])[0]
            return any(registro.per_cercare(k) in chieste for k in (c['chiavi'] if isinstance(c['chiavi'], list) else [c['chiavi']]))
        if t == 'detto':
            return registro.per_cercare(c['testo']) in self.conversato(c['npc'])[1]
        # onda 4: un passo del catalogo, compiuto davvero o (con 'escluso') registrato «per un'altra strada»; e i capitoli
        # della storia chiusi (storia.py)
        if t == 'passo':
            k = tuple(c['id'].split('/', 1))
            return k in self.fatti and (k in self.esclusi) == bool(c.get('escluso'))
        if t == 'capitoli':
            return len(self.capitoli.chiusi) >= c.get('min', len(self.capitoli.capitoli) or 1)
        # 'altro' (non verificabile dallo stato)
        return False

    def conversato(self, npc):
        """Le conversazioni della partita corrente con un interlocutore (registro.interlocutore(): le guardie sono lo
        script 202, i fuochi fatui il 201) nella storia, cioe' non in un tratto abbandonato: (le parole chiave dei copioni
        che hanno risposto a una domanda, il testo del gioco, tutti e due come li cerca registro.per_cercare()). Si leggono
        dalla tabella solo quando arriva una conversazione, cambia l'albero dei rami o cambia la partita (giro_registro(),
        carica_memoria()) e al piu' tardi dopo LETTURA_SITO secondi; mai a ogni stato."""
        if self.dette is None or self.dette[0] != self.partita or time.monotonic() - self.dette[1] > LETTURA_SITO:
            self.dette = (self.partita, time.monotonic(), {})
        per_png = self.dette[2]
        if npc not in per_png:
            chiavi, testi = set(), []
            for kk, righe in self.db.execute('SELECT chiavi, righe FROM conversazioni WHERE partita=? AND abbandonata=0 AND '
                                             'COALESCE(script, npc)=? ORDER BY id', (self.partita, npc)):
                for lista in registro.carica(kk, []):
                    chiavi |= {registro.per_cercare(k.strip()) for k in lista.split(',')} if isinstance(lista, str) else set()
                testi += [r['testo'] for r in registro.carica(righe, []) if isinstance(r, dict) and r.get('chi') != 'avatar'
                          and isinstance(r.get('testo'), str)]
            per_png[npc] = (chiavi - {''}, registro.per_cercare('\n'.join(testi)))
        return per_png[npc]

    def posseduti_n(self, c):
        """(quanti dell'elenco della condizione 'posseduti' la partita ha avuto, quanti sono in tutto). Degli oggetti
        valgono la memoria 'posseduti' (solo quelli che una condizione chiede, raccogli_condizioni()) e, per gli oggetti
        chiave, la memoria 'oggetti', che il diario tiene da sempre (confronta()): cosi' le rune avute prima della F6.1,
        quando nessuna condizione 'posseduti' le chiedeva, contano per otto_rune, g_runa_1, g_rune_4 e g_rune_8
        (PROGETTO_F6.md §3.2, D10 a). Nella memoria 'oggetti' entrano anche le rune che i flag dicono passate dalla
        compagnia (RUNE_DAI_FLAG): una runa presa e riportata fra due letture dello stato. Le due memorie si fondono e si
        dividono con le partite (fondi_memorie(), dividi())."""
        pos = self.mem['posseduti']
        if c.get('coppie'):
            lista = {(x[0], x[1]) for x in c['coppie'] if isinstance(x, list) and len(x) >= 2}
            avute = {tuple(x) for x in pos.get('coppie') or [] if isinstance(x, list) and len(x) == 2}
        else:
            lista = {o for o in c.get('obj') or [] if intero(o) is not None}
            avute = set(pos.get('obj') or []) | (set(self.mem.get('oggetti') or []) & OGGETTI_CHIAVE)
        return len(lista & avute), len(lista)

    def raccogli_condizioni(self):
        """Cio' che le condizioni chiedono di ricordare: i punti da toccare (per chiave: quella della
        condizione o l'id del traguardo), gli oggetti e le coppie da tenere fra i 'posseduti' (anche quelli che
        chiedono i passi delle missioni del catalogo, dalla F6.1: missione_avatar/otto_rune), e i traguardi
        che dipendono da altri traguardi (da rivalutare nello stesso campione)."""
        self.punti, self.da_possedere, self.coppie_da_possedere, self.dipendenti = {}, set(), set(), []

        def ricorda(c):
            obj, coppie = c.get('obj'), c.get('coppie')
            self.da_possedere |= {o for o in obj if intero(o) is not None} if isinstance(obj, list) else set()
            self.coppie_da_possedere |= {(x[0], x[1]) for x in coppie if isinstance(x, list) and len(x) >= 2} \
                if isinstance(coppie, list) else set()
        for t in self.traguardi + self.traguardi_carriera:
            dipende = False
            for c in nodi(t['condizione']):
                tipo = c.get('tipo')
                if tipo == 'punti':
                    punti = leggi_punti(c.get('punti'))
                    chiave = c.get('chiave') if isinstance(c.get('chiave'), str) else t['id']
                    if chiave in self.punti and self.punti[chiave] != punti:
                        chiave = '%s#%s' % (chiave, t['id'])
                    c['_chiave'], self.punti[chiave] = chiave, punti
                elif tipo == 'posseduti':
                    ricorda(c)
                elif tipo in ('traguardo', 'traguardi'):
                    dipende = True
            if dipende and not t.get('carriera'):
                self.dipendenti.append(t)
        # i passi delle missioni valuta_catalogo() li valuta con vero(), come i traguardi: anche i loro 'posseduti'
        # (della condizione e della 'escluso_se')
        for q in self.catalogo.get('quest', []):
            for pa in (q.get('passi') or []) if isinstance(q, dict) else []:
                for chiave in ('condizione', 'escluso_se'):
                    for c in nodi(pa.get(chiave) if isinstance(pa, dict) else None):
                        if c.get('tipo') == 'posseduti':
                            ricorda(c)

    # ----- carriera: tutte le partite vive ---------------------------------------------------------
    def carriera(self):
        """Cio' che serve delle altre partite vive (lette al piu' una volta ogni LETTURA_SITO secondi, e di
        nuovo quando la partita corrente cambia): le loro statistiche, i finali (le partite con la riga del
        finale nel diario: ha_finale()) e i motori dei finali, quante sono le partite e le righe del diario."""
        ora = time.time()
        if self.carriera_cache is not None and ora - self.carriera_letta < LETTURA_SITO:
            return self.carriera_cache
        self.carriera_letta = ora
        altre = [r[0] for r in self.db.execute('SELECT id FROM partite WHERE unita_in IS NULL AND id!=?', (self.partita or 0,))]
        stat, finali, motori = [], 0, set()
        for pid in altre:
            st = self.memoria_di(pid, 'stat') or {}
            stat.append(st)
            if st.get('finale') and self.ha_finale(pid):
                finali += 1
                m = self.memoria_di(pid, 'finale_motore') or self.motore_al_finale(pid)
                if m:
                    motori.add(m)
        self.carriera_cache = {'partite': len(altre) + (self.partita is not None), 'stat': stat, 'finali': finali,
                               'motori': motori, 'eventi': self.db.execute('SELECT COUNT(*) FROM eventi').fetchone()[0]}
        return self.carriera_cache

    def motore_al_finale(self, pid):
        """Il motore della sessione in cui la partita e' arrivata al finale (per le partite finite prima che
        il cronista lo ricordasse): quello dell'ultima sessione cominciata prima della riga del finale."""
        r = self.db.execute("SELECT reale FROM eventi WHERE partita=? AND tipo='finale' ORDER BY id LIMIT 1", (pid,)).fetchone()
        if not r:
            return None
        m = self.db.execute('SELECT motore FROM sessioni WHERE partita=? AND inizio<=? AND motore IS NOT NULL '
                            'ORDER BY inizio DESC LIMIT 1', (pid, r[0])).fetchone()
        return m[0] if m else None

    def stat_carriera(self, nome):
        """Una statistica su tutte le partite vive: somma per i contatori (STAT_SOMMA), massimo per il resto."""
        altre = [st.get(nome, 0) for st in self.carriera()['stat'] if isinstance(st.get(nome, 0), (int, float))]
        v = self.stat(nome) if self.partita is not None else 0
        return v + sum(altre) if nome in STAT_SOMMA else max([v] + altre)

    def fatto_carriera(self, fatto):
        """I fatti della condizione 'carriera': partite, finali (partite arrivate al finale, con la sua riga nel
        diario), ore di gioco (secondi_totali di
        tutte le partite vive, in ore: la soglia della condizione e' in ore, e cosi' l'avanzamento, per esempio
        [8, 10]), e le righe del diario ('eventi')."""
        b = self.carriera()
        finale = self.partita is not None and self.finita
        if fatto == 'partite':
            return b['partite']
        if fatto == 'finali':
            return b['finali'] + finale
        if fatto == 'ore':
            return self.stat_carriera('secondi_totali') / 3600
        if fatto == 'eventi':
            return b['eventi']
        return None

    def conta_sito(self, tabella):
        """Le righe di una tabella degli appunti (SITO_TABELLE), o del diario e delle partite ('eventi',
        'partite'), per i traguardi di carriera. None se la tabella non e' fra quelle note."""
        if tabella in ('eventi', 'partite'):
            return self.carriera()[tabella]
        if tabella not in SITO_TABELLE:
            return None
        ora = time.time()
        if self.sito_cache is None or ora - self.sito_letto >= LETTURA_SITO:
            self.sito_letto = ora
            self.sito_cache = self.leggi_sito(self.sito_cache)
        return self.sito_cache.get(tabella)

    def leggi_sito(self, prima):
        """I conteggi degli appunti, in sola lettura e senza mai creare il file (come leggi_richieste()):
        un file o una tabella che mancano valgono 0; un file occupato o illeggibile lascia i conteggi di prima."""
        def leggi(db):
            return {k: db.execute(q).fetchone()[0] if ha_tabella(db, t) else 0 for k, (t, q) in SITO_TABELLE.items()}
        try:
            conti = self.leggi_appunti(leggi)
        except AppuntiIlleggibili as e:
            print('cronista: appunti del sito illeggibili per ora (%s)' % e, file=sys.stderr)
            return prima or {}
        return {k: int(v) if type(v) is int else 0 for k, v in conti.items()} if conti is not None \
            else {k: 0 for k in SITO_TABELLE}

    # ----- avanzamento dei traguardi a soglia ---------------------------------------------------
    def progresso(self, c, s, carriera=False):
        """[n, soglia] di una condizione a soglia, per la barra della carta del traguardo; None se la
        condizione non ha una soglia di almeno 2. Un 'tutte' di condizioni che si accumulano conta quelle
        vere ('2 su 3')."""
        t = c.get('tipo')
        n = soglia = None
        if t == 'stat':
            n, soglia = self.stat_carriera(c['nome']) if carriera else self.stat(c['nome']), c.get('min')
        elif t == 'oggetti':
            lista = set(c.get('obj') or [])
            n, soglia = len(self.indice(s)[0] & lista), c.get('min', len(lista))
        elif t == 'quantita':
            n, soglia = self.quantita(s, c.get('obj')) or 0, c.get('min')
        elif t == 'collezione':
            qual = set(c.get('qual') or [])
            n, soglia = len({q for o, q in self.indice(s)[1] if o == c.get('obj') and q in qual}), c.get('min', len(qual))
        elif t == 'posseduti':
            n, tot = self.posseduti_n(c)
            soglia = c.get('min', tot)
        elif t == 'punti':
            chiave = c.get('_chiave')
            n, soglia = len(self.mem['punti'].get(chiave, [])), c.get('min', len(self.punti.get(chiave, [])))
        elif t == 'profondita':
            n, soglia = self.mem['profondita'].get(c.get('ingresso'), 0), c.get('min')
        elif t == 'traguardi':
            n, soglia = len(self.sbloccati), c.get('min')
        elif t == 'capitoli':
            n, soglia = len(self.capitoli.chiusi), c.get('min', len(self.capitoli.capitoli))
        elif t == 'sito':
            n, soglia = self.conta_sito(c.get('tabella')) or 0, c.get('min')
        elif t == 'carriera':
            n, soglia = self.fatto_carriera(c.get('fatto')) or 0, c.get('min')
        elif t == 'conteggio':
            n, soglia = self.agg.conteggio(c, carriera), c.get('min')
        elif t == 'cavalca':
            n, soglia = cavalieri(s), c.get('min')
        elif t == 'livello_personaggio':
            liv = [v for v in self.mem['liv'].values() if isinstance(v, int)]
            n = self.mem['liv'].get(str(c['npc']), 0) if 'npc' in c else max(liv, default=0)
            soglia = c.get('min')
        elif t == 'tutte':
            di = c.get('di') or []
            if len(di) >= 2 and all(isinstance(x, dict) and x.get('tipo') in CUMULABILI for x in di):
                n, soglia = sum(1 for x in di if self.vero(x, s, carriera)), len(di)
        if not isinstance(n, (int, float)) or not isinstance(soglia, (int, float)) or soglia < 2:
            return None
        return [min(int(n), int(soglia)), int(soglia)]

    def calcola_avanzamento(self, s):
        av = {}
        for t in self.traguardi:
            if t['id'] not in self.sbloccati:
                p = self.valuta(t, s, soglia=True)
                if p:
                    av[t['id']] = p
        return av

    def aggiorna_avanzamento(self, s):
        """'avanzamento' {id: [n, soglia]} dei traguardi a soglia non ancora sbloccati, nella memoria della
        partita (salva_memoria() la riscrive solo se cambia) e, per quelli di carriera, della partita 0."""
        self.mem['avanzamento'] = self.calcola_avanzamento(s)
        ac = {}
        for t in self.traguardi_carriera:
            if t['id'] not in self.sbloccati_carriera:
                p = self.valuta(t, s, carriera=True, soglia=True)
                if p:
                    ac[t['id']] = p
        if ac != self.avanz_carriera:
            self.avanz_carriera = ac
            self.scrivi_memoria(0, {'avanzamento': ac})

    # ----- confronto fra due stati --------------------------------------------------------
    def luogo_vicino(self, s):
        """Il luogo nel cui disco si trova lo stato: e' li' che si 'arriva' (salvo i LUOGHI_DI_SOTTO: luogo_di_sotto())."""
        migliore, dist = None, 1e9
        for l in self.luoghi:
            if l['z'] != s['z'] or l['en'] in LUOGHI_DI_SOTTO:
                continue
            r = 28 if l['en'] in CITTA else 8
            d = math.hypot(l['x'] - s['x'], l['y'] - s['y'])
            if d <= r and d < dist:
                migliore, dist = l, d
        return migliore

    def luogo_di_sotto(self, s):
        """Il luogo dei LUOGHI_DI_SOTTO in cui la discesa in corso ha portato (segui_livelli()), o None."""
        disc = self.mem.get('discesa') if self.mem else None
        if not isinstance(disc, dict) or not 1 <= s['z'] <= 4:
            return None
        return next((self.per_en[en] for en, ing in LUOGHI_DI_SOTTO.items() if ing == disc.get('ingresso')
                     and en in self.per_en), None)

    def zona(self, s, en=None):
        """Il luogo nella cui zona si trova lo stato (solo quello di nome 'en', se c'e'). Fra piu'
        zone vince quella di cui si e' piu' vicini al centro in proporzione alla sua ampiezza: a 15
        caselle dall'ingresso delle Fogne e a 30 dal centro di Britain si e' a Britain, a 10 dalla
        Capanna di Iolo e a 70 da Yew si e' alla Capanna."""
        migliore, dist = None, 1e9
        for l in self.luoghi:
            if l['z'] != s['z'] or (en and l['en'] != en) or (not en and l['en'] in LUOGHI_DI_SOTTO):
                continue
            d = math.hypot(l['x'] - s['x'], l['y'] - s['y']) / (ZONA_CITTA if l['en'] in CITTA else ZONA_LUOGO)
            if d <= 1 and d < dist:
                migliore, dist = l, d
        return migliore

    def oro(self, s):
        """Le monete d'oro della compagnia (None se lo stato non ha l'inventario)."""
        return telemetria.quantita(s.get('inventario'), telemetria.ORO, self.impilabili)

    def nome_png(self, n):
        p = self.png.get(n)
        return (p.get('nome') or p.get('tipo', '')) if p else 'PNG %d' % n

    def nome_oggetto(self, o):
        n = self.nomi_ogg.get(str(o))
        return n[0] if n and n[0] else 'oggetto %d' % o

    def portale(self, s, p):
        """Un salto che finisce su una pietra lunare o su una destinazione della Sfera e' un viaggio nei
        portali. Il portale blu si apre sopra una pietra posata, quindi si parte da una pietra e si
        arriva su un'altra; il rosso si apre accanto a chi usa la Sfera, ovunque sia (e la Sfera e'
        nello zaino dall'inizio, mentre fra le sue destinazioni ci sono anche i santuari, dove
        stanno le pietre). Casi dubbi: la Sfera usata a tre passi dalla pietra di un santuario e
        puntata su un altro santuario conta come portale blu; l'incantesimo Gate Travel (da un
        punto qualsiasi a una pietra) come rosso."""
        if not 0 <= minuti_di_gioco(s) - minuti_di_gioco(p) <= 60:
            return                   # troppo tempo per un portale: e' un caricamento
        if self.secondi_dal_prec is not None and self.secondi_dal_prec > SALTO_PORTALE:
            return                   # fra i due stati il cronista ne ha persi altri: il salto puo' essere una cavalcata

        def vicine(q, lista, r=2):
            return {t for t in lista if t[2] == q['z'] and abs(t[0] - q['x']) <= r and abs(t[1] - q['y']) <= r}
        pietre = [tuple(q) for q in s.get('pietre') or [] if tuple(q) != (0, 0, 0)] or PIETRE_INIZIALI
        a_pietra, da_pietra = vicine(s, pietre), vicine(p, pietre, 3)
        sfera = any(o[0] == 87 for o in s.get('inventario') or [[87]])
        # (307,352,0) e' anche dove si risorge e dove porta l'incantesimo Aiuto: non conta
        if a_pietra and da_pietra and not a_pietra & da_pietra:
            rosso = False
        elif sfera and vicine(s, [d for d in PORTALI_ROSSI if d != (307, 352, 0)]):
            rosso = True
        elif a_pietra:
            rosso = False
        else:
            return
        if rosso:
            self.stat('portali_rossi', somma=1)
            self.evento(s, 'viaggio', T_ROSSO)
            i = indice_rosso(s)
            if i is not None and i not in self.mem['rossi']:
                self.mem['rossi'].append(i)
        else:
            self.stat('portali_lunari', somma=1)
            self.evento(s, 'viaggio', T_LUNARE)
            i = indice_pietra(s, s.get('pietre'))
            if i is not None and i not in self.mem['lunari']:
                self.mem['lunari'].append(i)

    def caduti_dal_karma(self, s, p, usciti, ultimi_p):
        """Senza il campo 'caduti' (le build vecchie): chi sparisce dalla compagnia mentre
        il karma cala e' caduto, uno ogni 5 punti (actor.lua, "allowing your party to die is bad
        karma"), tolti i 5 di ogni morte dell'Avatar nello stesso campione; il karma non scende sotto
        0, quindi un calo che arriva a 0 basta per tutti. Se spariscono piu' membri di quanti il calo
        ne spiega, cadono i piu' malconci. Euristica: un compagno congedato mentre il karma cala per
        altro (un furto, le guardie) sembra caduto."""
        k, kp = intero(s.get('karma')), intero(p.get('karma'))
        if not usciti or k is None or kp is None or k >= kp:
            return set()
        ms, ms_p = intero(s.get('morti_sessione')), intero(p.get('morti_sessione'))
        morti = ms - ms_p if ms is not None and ms_p is not None and ms > ms_p else 0
        # piu' morti dell'Avatar che cali di 5 (il calo di una morte arrivato in un altro campione):
        # nessun compagno caduto, non uno slicing con un numero negativo
        quanti = len(usciti) if k == 0 else max(0, (kp - k) // 5 - morti)
        return set(sorted(usciti, key=lambda n: (intero(ultimi_p.get(n, {}).get('pf')) or 0, n))[:quanti])

    def confronta(self, s, nuova_sessione=False):
        """Le differenze fra lo stato e il precedente, nel diario e nella memoria. Restituisce se fra i
        due c'e' un caricamento (per valuta_catalogo()). Le righe di uno stesso campione (il diario le mostra
        in ordine di id) vanno in ordine di causa: il portale, poi il livello; i compagni che lasciano la
        compagnia o cadono; i livelli dei personaggi; la morte e la resurrezione dell'Avatar; i compagni che
        entrano o tornano (la resurrezione dell'Avatar riporta anche i caduti: party_resurrect_dead_members()
        in actor_avatar_death(), actor.lua); l'arrivo in un luogo, dove quei fatti hanno portato; il resto."""
        p = self.prec or {}
        # fra il primo stato di una sessione (o uno con il tempo di gioco tornato indietro, o con il
        # contatore dei caricamenti di ScummVM cambiato, comparso o sparito) e il precedente c'e' un caricamento: posizione, esperienza e contatori possono
        # saltare, quindi niente differenze (passi, portali, riposi, morti) ne' racconto dei
        # cambiamenti (compagnia, arrivi, incontri, oggetti, lingua). Cio' che il caricamento porta
        # entra in memoria senza riga: c'era gia' nel salvataggio
        car, car_p = intero(s.get('caricamenti')), intero(p.get('caricamenti'))
        caricato = not p or nuova_sessione or 0 < minuti_di_gioco(s) < minuti_di_gioco(p) \
            or car != car_p
        if caricato and p:
            # F5.6: le uccisioni stimate oltre il punto caricato escono dalla storia (aggregati.caricato())
            self.telemetria_sicura(self.agg.caricato, s)
            # onda 3 (campo.md 4, proposta d5): il caricamento si racconta con una riga 'ramo' (rif 'gm:MINUTI', il punto
            # caricato): a meta' sessione sempre, all'inizio di una sessione solo se il tempo di gioco torna indietro
            # rispetto all'ultimo stato visto (si riprende da un salvataggio piu' vecchio). Le righe del futuro
            # abbandonato le segna poi rivedi_annullate(), quando il registro ha l'albero dei rami. Non per la partita
            # nuova del motore, che non viene da un salvataggio
            m, mp = minuti_di_gioco(s), minuti_di_gioco(p)
            indietro = 0 < m < mp
            if m and not registro.da_nuova(s) and (indietro or not nuova_sessione and car is not None
                                                   and car_p is not None and car != car_p):
                data, ora = giorno_e_ora(gioco_di(s))
                if data and ora:
                    self.evento(s, 'ramo', 'Tornate al salvataggio %s del %s.'
                                % (("dell'" if ora.startswith('1:') else 'delle ') + ora, data), 'gm:%d' % m)
        # la compagnia com'e' nello stato: ci sono tutti i membri, anche
        # quelli lontani o su un altro livello, quindi chi manca l'ha lasciata davvero
        s['_membri'] = [m['n'] for m in s['compagnia'] if 'n' in m]
        self.segui_tempo(s, p)
        # morte e resurrezione dell'Avatar nel campione (le righe vengono dopo i compagni che escono o cadono).
        # ScummVM conta le morti dall'avvio del motore: la resurrezione avviene prima della scrittura dello
        # stato, che non mostra mai i pf a 0 (un calo e' un riavvio del motore)
        morti = 0
        ms, ms_p = s.get('morti_sessione'), p.get('morti_sessione')
        if not nuova_sessione and isinstance(ms, int) and isinstance(ms_p, int) and ms > ms_p:
            morti = min(ms - ms_p, MAX_MORTI_CAMPIONE)
        # distanza percorsa (a piedi, sullo stesso livello, senza teletrasporti) e portali (un portale che porta
        # su un altro livello viene prima della riga del livello: ne e' la causa)
        if not caricato:
            d = math.hypot(s['x'] - p['x'], s['y'] - p['y'])
            if s['z'] == p.get('z') and d < 12 and not s.get('veicolo') and not p.get('veicolo'):
                self.stat('passi', somma=d)
            if d > 20 or s['z'] != p.get('z'):
                self.portale(s, p)
        # livello. La resurrezione porta al castello di Lord British da qualunque livello: non e' una risalita,
        # e la riga non si scrive se nel campione l'Avatar muore, o se arriva al punto della resurrezione
        # (dove porta anche l'incantesimo Aiuto) da un altro livello senza un ingresso ne' una scala
        castello = not caricato and self.al_castello(s, p)
        if not caricato and s['z'] != p.get('z') and not (morti or castello):
            if s['z'] == 0:
                self.evento(s, 'livello', 'Risalite in superficie.')
            elif s['z'] > p['z'] or s['z'] == 5:
                self.evento(s, 'livello', 'Scendete %s.' % LIVELLI[s['z']])
            else:
                self.evento(s, 'livello', 'Risalite al livello %d dei sotterranei.' % s['z'])
        self.salto = self.segui_livelli(s, p, caricato)
        # compagnia. Chi sparisce dall'elenco e' caduto se lo stato lo mette fra i 'caduti' (morti
        # ma ancora legati alla compagnia, la resurrezione li riporta) o, senza quel
        # campo, se il karma lo dice (caduti_dal_karma); chi rientra dopo essere
        # caduto torna in vita. Dopo un caricamento la compagnia si aggiorna in silenzio: e' cambiata
        # fra due salvataggi. Chi esce si scrive qui, chi entra dopo la morte dell'Avatar
        prima, ora = set(p.get('_membri', [])), set(s['_membri'])
        nomi = {m['n']: m.get('nome') for m in s['compagnia'] if 'n' in m}
        ultimi_p = {m['n']: m for m in p.get('compagnia', []) if 'n' in m}
        caduti = self.mem['caduti']
        campo = s.get('caduti')
        campo = {n for n in campo if intero(n) is not None} if isinstance(campo, list) else None
        racconta = bool(p) and not caricato
        tornano = [n for n in sorted(ora - prima) if n in caduti]     # caduti prima di questo campione
        if racconta:
            usciti = sorted(prima - ora)
            if campo is not None:
                cadono = {n for n in usciti if n in campo}
            else:
                cadono = self.caduti_dal_karma(s, p, usciti, ultimi_p)
            for n in usciti:
                nome = ultimi_p.get(n, {}).get('nome') or self.nome_png(n)
                if n in cadono:
                    self.evento(s, 'morte', '%s%s' % (nome, T_CADUTO), str(n))
                    self.stat('compagni_caduti', somma=1)
                    u = ultimi_p.get(n, {})
                    self.tel.caduta(u if all(intero(u.get(k)) is not None for k in ('x', 'y', 'z')) else p)
                    if n not in caduti:
                        caduti.append(n)
                else:
                    self.evento(s, 'compagnia', '%s lascia la compagnia.' % nome, str(n))
        # livelli ed esperienza, ricordati per attore: contano anche i guadagni fatti mentre un
        # compagno era fuori dalla compagnia, e l'esperienza conta solo quando supera la piu' alta
        # gia' contata. Cosi' caricare un salvataggio o rigiocare una battaglia non la conta mai due
        # volte, e nemmeno l'esperienza persa morendo (la resurrezione la riduce se il karma e'
        # basso) quando la si riguadagna
        liv, esp = self.mem['liv'], self.mem['esp']
        for m in s['compagnia']:
            if 'n' not in m:
                continue
            k, u = str(m['n']), ultimi_p.get(m['n'], {})
            lv, ex = m.get('liv', 0), m.get('esp', 0)
            noto = liv.get(k, u.get('liv'))
            if noto is not None and lv > noto and not caricato:
                self.evento(s, 'livello_personaggio', '%s sale al livello %d.' % (m.get('nome') or self.nome_png(m['n']), lv),
                            str(m['n']))
            liv[k] = max(lv, noto or 0)
            self.stat('livello_max', massimo=lv)
            # uccisioni stimate: un salto d'esperienza che vale una specie sola (telemetria.SPECIE_ESPERIENZA)
            if not caricato and intero(u.get('esp')) is not None and intero(ex) is not None:
                specie = telemetria.SPECIE_ESPERIENZA.get(ex - u['esp'])
                if specie:
                    uc = self.mem['uccisioni_stimate']
                    uc[str(specie)] = uc.get(str(specie), 0) + 1
                    # F5.6: nel cubo, con il segno della stima, dove il registro non da' le uccisioni vere
                    self.telemetria_sicura(self.agg.stima, s, m['n'], specie, ex - u['esp'])
            contata = esp.get(k, u.get('esp', ex))
            if ex > contata:
                self.stat('esperienza_guadagnata', somma=ex - contata)
                contata = ex
            esp[k] = contata
        # morti dell'Avatar. Lo stato e' gia' dopo la resurrezione: si cade dov'era il precedente, e
        # la riga ne ha il posto e l'ora di gioco
        for _ in range(morti):
            self.tel.caduta(p or s)
            self.stat('morti', somma=1)
            self.evento(p or s, 'morte', T_CADE)
            self.stat('resurrezioni', somma=1)
            self.evento(s, 'morte', T_RISORGE)
        # chi entra nella compagnia, o torna in vita e riprende il suo posto
        if racconta:
            for n in sorted(ora - prima):
                nome = nomi.get(n) or self.nome_png(n)
                if n in tornano:
                    self.evento(s, 'compagnia', '%s torna in vita e riprende il suo posto nella compagnia.' % nome, str(n))
                else:
                    self.evento(s, 'compagnia', '%s si unisce alla compagnia.' % nome, str(n))
        # chi e' nella compagnia non e' caduto; dove lo stato ha il campo, i caduti sono quelli
        caduti[:] = sorted(campo - ora) if campo is not None else [n for n in caduti if n not in ora]
        self.stat('compagni_max', massimo=len(ora))
        # luogo: ci si arriva entrando nel suo disco e lo si lascia uscendo dalla sua zona. In
        # '_dentro' i luoghi raggiunti e non ancora lasciati: dall'ingresso delle Fogne si torna in
        # centro senza "arrivare" di nuovo a Britain, dalla Biblioteca al Lycaeum idem. Dopo un
        # caricamento il luogo entra in memoria senza riga: ci si e', non ci si e' arrivati. La riga
        # viene dopo livello, portale e resurrezione, che portano li'
        # onda 3: in un luogo di sotto (le Fogne) si arriva scendendoci, e ci si resta finche' si e' sotto o vicino alla scala
        l = sotto = self.luogo_di_sotto(s)
        l = l or self.luogo_vicino(s)
        dentro = p.get('_dentro')
        if dentro is None:           # stato precedente scritto da una versione che ricordava un luogo solo
            dentro = [p['_luogo']] if p.get('_luogo') else []
        if l and l['en'] not in dentro:
            nuovo = l['en'] not in self.mem['luoghi']
            if nuovo:
                self.mem['luoghi'].append(l['en'])
            if not caricato:
                self.evento(s, 'luogo', frase(('Arrivate per la prima volta %s' if nuovo else 'Arrivate %s') % arrivo(l)),
                            l['en'])
        elif not l and caricato:
            # al primo stato della partita, o dopo un caricamento, si e' gia' nel luogo della cui zona si e' (il gioco
            # comincia nel castello di Lord British, nella zona di Britain ma fuori dal suo disco): conta fra i luoghi
            # visitati, senza riga, e senza entrare in '_dentro': arrivando nel disco il diario dira' «Arrivi a
            # Britain» (rilievo D2 dell'audit del 15/12/2026)
            z = self.zona(s)
            if z and z['en'] not in self.mem['luoghi']:
                self.mem['luoghi'].append(z['en'])
        s['_dentro'] = [en for en in dentro if (not l or en != l['en']) and (self.zona(s, en) or sotto)] + ([l['en']] if l else [])
        # caricamenti: il contatore e' del motore, uno solo per tutte le partite, quindi
        # lo si confronta con l'ultimo stato visto da questo cronista, di qualunque partita. Un calo e'
        # un motore ripartito, e cosi' il primo stato di una sessione nuova con il cronista appena
        # avviato (il lanciatore li avvia insieme): contano tutti i caricamenti dal suo avvio. Se il
        # cronista riparte a sessione aperta vale lo stato precedente della partita
        if car is not None:
            base = self.caricamenti
            if base is None and not nuova_sessione:
                base = car_p
            self.stat('caricamenti', somma=car - base if base is not None and car >= base else car)
        self.caricamenti = car
        self.contatori_del_motore(s, p, nuova_sessione)
        # riposo: il contatore riparte da capo quando un accampamento si conclude
        bivacco = not caricato and s.get('riposo', 0) > p.get('riposo', 0) + 4
        if bivacco:
            self.stat('riposi', somma=1)
        # F6.7: il canto al bivacco (CantoBivacco.al_bivacco(), PROGETTO_F6.md §3.6): la strofa che il motore dice
        # di aver cantato ('canto' di vivo.json) o, a un bivacco, quella in attesa, va nella Cronaca
        self.canto.al_bivacco(s, bivacco)
        if s.get('finale') and not self.stat('finale'):
            self.stat('finale', valore=1)
            self.mem['finale_motore'] = s.get('motore')
            self.evento(s, 'finale', 'Il Codex torna nel Vortice: la missione in Britannia è compiuta.')
            self.finita = True
            # onda 3 (contenuti.md 11): la fotografia del finale, per l'epilogo del sito (inc/api_epilogo.php): un
            # salvataggio caricato dopo cambia 'prec', non questa
            self.mem['finale_stato'] = fotografia_del_finale(s, self.mem)
        # karma a fasce
        f, fp = min(s.get('karma', 0) // 20, 4), min(p.get('karma', 0) // 20, 4) if p else None
        if not caricato and f != fp:
            self.evento(s, 'karma', ('Il vostro karma sale: %s.' if f > fp else 'Il vostro karma scende: %s.') % FASCE[f])
        # abitanti conosciuti (bit 0 dei flag di dialogo): contano solo i personaggi con un nome;
        # santuari, statue, Singolarita' e simili si accendono il bit da soli. Dopo un caricamento
        # entrano in memoria senza riga: il salvataggio li conosceva gia'
        flag, flag_p = s.get('_flag', []), p.get('_flag', [])
        for n in range(1, min(len(flag), 256)):
            if flag[n] & 1 and n in self.abitanti and n not in self.mem['conosciuti']:
                self.mem['conosciuti'].append(n)
                if caricato:
                    if p:
                        self.annota_senza_riga('incontro', n)
                elif n < len(flag_p) and not flag_p[n] & 1:
                    # onda 3 (campo.md 30): un compagno di viaggio non si «conosce»: Dupre, Shamino e Iolo sono con
                    # l'Avatar dall'inizio, e il loro bit si accende alla prima parola. Contano fra i conosciuti, senza riga
                    if n in s['_membri'] or n in self.mem['compagni']:
                        self.annota_senza_riga('incontro', n)
                        self.incontri_nuovi += 1
                        continue
                    # il luogo della cui zona si e' dentro, non l'ultimo visitato
                    posto = self.luogo_di_sotto(s) or self.zona(s)
                    dove = ' ' + arrivo(posto) if posto else ''
                    self.evento(s, 'incontro', frase('Conoscete %s%s' % (self.nome_png(n), dove)), str(n))
                    self.incontri_nuovi += 1
        self.stat('png_conosciuti', valore=sum(1 for n in self.mem['conosciuti'] if n in self.abitanti))
        # F6.2: le reazioni (il mondo si accorge di te, dati/reazioni.json; PROGETTO_F6.md §3.3). Il bit «già detto» di
        # chi parla, acceso adesso, dice una reazione sentita: la riga di diario e' quella del file, al «voi», col posto
        # dell'Avatar. Una riga sola per reazione (la memoria 'reazioni'), anche quando il bit si spegne e si riaccende
        # (il karma basso, che il dialogo rispegne a 50 e a 30) e quando un'altra reazione sullo stesso bit e' gia' stata
        # sentita (R09 e R10). Dopo un caricamento, o con il bit gia' acceso nello stato precedente (un cronista di prima
        # della F6.2), entra in memoria senza riga, come gli abitanti
        if self.reazioni:
            sentite = set(self.mem['reazioni'])
            sul_bit = {(r['npc'], r['bit']) for r in self.reazioni if r['id'] in sentite}
            for r in reazioni_di(self.reazioni, flag):
                if r['id'] in sentite or (r['npc'], r['bit']) in sul_bit:
                    continue
                self.mem['reazioni'].append(r['id'])
                sentite.add(r['id'])
                sul_bit.add((r['npc'], r['bit']))
                if caricato:
                    if p:
                        self.annota_senza_riga('reazione', r['id'])
                elif r['npc'] < len(flag_p) and not bit_acceso(flag_p, r['npc'], r['bit']):
                    self.evento(s, 'reazione', r['diario'], r['id'])
        # lingua gargoyle
        if not caricato and s.get('gargoyle') and not p.get('gargoyle'):
            self.evento(s, 'gargoyle', 'Ora comprendete la lingua dei gargoyle.')
        # veicoli
        if not caricato and s.get('veicolo', 0) != p.get('veicolo', 0):
            if s.get('veicolo'):
                self.evento(s, 'veicolo', 'Salite %s.' % VEICOLI.get(s['veicolo'], 'su un mezzo'))
            else:
                self.evento(s, 'veicolo', 'Tornate a terra.')
        # oggetti chiave (dopo un caricamento, in memoria senza riga); le rune dei dialoghi della F6.1 anche dai flag
        # (RUNE_DAI_FLAG)
        chiave = oggetti_chiave_di(s)
        if chiave is not None:
            for o in sorted(chiave):
                if o not in self.mem['oggetti']:
                    self.mem['oggetti'].append(o)
                    if not caricato:
                        self.evento(s, 'oggetto', frase('Ottenete: %s' % self.nome_oggetto(o)), str(o))
                    elif p:
                        self.annota_senza_riga('oggetto', o)
        # giorni trascorsi dall'inizio del gioco (una data illeggibile o anteriore non tocca il conto).
        # Dopo il finale restano quelli del finale, come li misura ending.lua, anche se poi si carica
        # un salvataggio piu' vecchio (solo un nuovo finale li riaggiorna)
        giorno = minuti_di_gioco(s) // (24 * 60)
        if giorno >= GIORNO_INIZIO and (s.get('finale') or not self.stat('finale')):
            self.stat('giorni', valore=giorno - GIORNO_INIZIO)
        self.stat('karma_max', massimo=s.get('karma', 0))
        self.stat('luoghi_visitati', valore=len(self.mem['luoghi']))
        self.stat('citta_visitate', valore=len(CITTA & set(self.mem['luoghi'])))
        self.stat('dungeon_visitati', valore=len(DUNGEON & set(self.mem['luoghi'])))
        self.stat('livelli_' + str(s['z']), valore=1)
        self.stat('livelli_visti', valore=sum(1 for z in range(6) if self.stat('livelli_' + str(z))))
        self.statistiche_nuove(s, p, caricato)
        self.segui_ricordi(s)
        return caricato

    # ----- F5.2: livelli, statistiche nuove, tempo ---------------------------------------------
    def telemetria_sicura(self, f, *a):
        """Le tabelle delle statistiche non fermano mai il diario: un errore si stampa e il giro continua
        (salvo il database occupato, che fa scartare il giro come sempre)."""
        try:
            return f(*a)
        except sqlite3.OperationalError:
            raise
        except Exception:
            traceback.print_exc()
            return None

    def al_castello(self, s, p):
        """Lo stato e' al punto della resurrezione (RESURREZIONE, dove porta anche l'incantesimo Aiuto), arrivato da
        un altro livello senza un ingresso ne' una scala: nessuno e' risalito."""
        x, y, z = RESURREZIONE
        if not p or s['z'] != z or p.get('z') == z or abs(s['x'] - x) > 2 or abs(s['y'] - y) > 2:
            return False
        return not (self.ingressi.discesa(p, s) or self.ingressi.risalita(p, s) or telemetria.scala(p, s))

    def segui_tempo(self, s, p):
        """'visto_fino' e 'tempo_non_visto' (vedi l'intestazione): uno stato piu' avanti di SALTO_NON_VISTO minuti di
        gioco di tutto cio' che la partita ha gia' visto e' un tratto 'salto', dopo un caricamento o no."""
        m = minuti_di_gioco(s)
        if not m:
            return
        visto = intero(self.mem.get('visto_fino'))
        if visto is None:
            visto = minuti_di_gioco(p) or None
        if visto is not None and m - visto >= telemetria.SALTO_NON_VISTO:
            voci = self.mem['tempo_non_visto']
            if len(voci) < MAX_NON_VISTO:
                voci.append({'da': gioco_da_minuti(visto), 'a': gioco_di(s), 'reale': adesso(), 'perche': 'salto'})
        self.mem['visto_fino'] = m if visto is None else max(m, visto)

    def segui_livelli(self, s, p, caricato):
        """Discese, profondita', traversate e discese con Shamino, dai cambi di livello riconosciuti con la
        tabella degli ingressi (telemetria.Ingressi). Una discesa comincia passando dall'apertura di un
        ingresso al suo arrivo (da z 0 a 1, o da 5 a 4 per i santuari gargoyle) e finisce tornando fuori, a z 0
        o 5 (la _nota di ingressi.json), a un caricamento o a un teletrasporto; finche' dura, lo z piu' alto
        (1-4) toccato e' la profondita' raggiunta da quell'ingresso (memoria 'profondita', {id: z}).
        Risalendo in superficie dall'apertura di un altro ingresso si compie una traversata ('traversate',
        [da, a]); la discesa in corso sta in 'discesa'. Restituisce se fra p e s c'e' un salto per la via percorsa: un caricamento,
        o un teletrasporto (piu' di telemetria.SALTO caselle sullo stesso livello, o un cambio di livello
        che non e' ne' un ingresso ne' una scala)."""
        mem = self.mem
        if caricato or not p:
            mem['discesa'] = None
            return True
        z, zp = s['z'], p.get('z')
        if z == zp:
            if math.hypot(s['x'] - p['x'], s['y'] - p['y']) > telemetria.SALTO:
                mem['discesa'] = None
                return True
            return False
        disc = mem['discesa']
        ing = self.ingressi.discesa(p, s)
        if not ing and zp in (0, 5) and telemetria.scala(p, s):
            # F6.9: fra due letture di vivo.json si fanno piu' passi di R_PRIMA: basta l'arrivo, se il cambio di
            # livello tiene le coordinate come una scala
            ing = self.ingressi.discesa(None, s)
        if ing:
            mem['discesa'] = {'ingresso': ing['id'], 'base': ing['z']}
            self.profondo(ing['id'], z)
            grande = ing['grande'] if ing['grande'] is not None else ing['nome'] in DUNGEON
            if grande and SHAMINO in s['_membri'] and ing['id'] not in mem['discese_shamino']:
                mem['discese_shamino'].append(ing['id'])
            return False
        ing = self.ingressi.risalita(p, s)
        if ing:
            # fuori, in Britannia o nella Terra dei Gargoyle: la discesa e' finita, ed e' una traversata se si e'
            # risaliti in superficie da un altro ingresso
            if disc and disc.get('base') == ing['z'] == 0 and disc.get('ingresso') != ing['id'] \
                    and [disc['ingresso'], ing['id']] not in mem['traversate']:
                mem['traversate'].append([disc['ingresso'], ing['id']])
            mem['discesa'] = None
            return False
        if telemetria.scala(p, s):
            if disc:
                if z in (0, 5):
                    mem['discesa'] = None    # fuori (a z 0 o 5) da un passaggio fuori tabella
                else:
                    self.profondo(disc['ingresso'], z)
            return False
        mem['discesa'] = None
        return True

    def profondo(self, ingresso, z):
        if 1 <= z <= 4:
            prof = self.mem['profondita']
            prof[ingresso] = max(prof.get(ingresso, 0), z)

    def statistiche_nuove(self, s, p, caricato):
        """Le statistiche nuove di F5.2 (traguardi_verificati.md 1.2) e le chiavi della memoria che le
        condizioni nuove leggono. Quelle che confrontano due campioni saltano i caricamenti e, dove serve, i
        salti di oltre 60 minuti di gioco e i teletrasporti; cio' che la compagnia ha avuto o visto (compagni,
        meditazioni, oggetti posseduti e incantesimi, punti toccati) conta anche al campione di un
        caricamento, come i luoghi e gli abitanti conosciuti."""
        mem, mossa = self.mem, None
        for n in s['_membri']:
            if n != 1 and n not in mem['compagni']:
                mem['compagni'].append(n)
        flag = s.get('_flag') or []
        for n in SANTUARI:
            if n < len(flag) and flag[n] & 1 and n not in mem['meditati']:
                mem['meditati'].append(n)
        if s.get('inventario') is not None:
            oggetti, coppie = self.indice(s)
            pos = mem['posseduti']
            for o in sorted(oggetti & self.da_possedere):
                if o not in pos['obj']:
                    pos['obj'].append(o)
            for c in sorted(coppie & self.coppie_da_possedere):
                if list(c) not in pos['coppie']:
                    pos['coppie'].append(list(c))
            for q in sorted(q for o, q in coppie if o == INCANTESIMO):
                if q not in mem['incantesimi']:
                    mem['incantesimi'].append(q)
        # F5.5: gli incantesimi stati davvero nel libro
        if isinstance(s.get('libro'), list):
            libro = mem.setdefault('libro', [])
            for q in sorted({q for q in s['libro'] if intero(q) is not None} - set(libro)):
                libro.append(q)
        for chiave, punti in self.punti.items():
            toccati = mem['punti'].get(chiave, [])
            nuovi = [i for i, (x, y, z, r) in enumerate(punti) if i not in toccati and s['z'] == z
                     and math.hypot(s['x'] - x, s['y'] - y) <= r]
            if nuovi:
                mem['punti'][chiave] = sorted(toccati + nuovi)
        if p and not caricato:
            dm = minuti_di_gioco(s) - minuti_di_gioco(p)
            d = math.hypot(s['x'] - p['x'], s['y'] - p['y'])
            v, vp = s.get('veicolo') or 0, p.get('veicolo') or 0
            # caselle per mare e in cielo: stesso livello, niente teletrasporti ne' salti di tempo
            if s['z'] == p.get('z') and 0 < d <= telemetria.SALTO and 0 <= dm <= 60:
                if v in telemetria.MARE and vp in telemetria.MARE:
                    self.stat('miglia_mare', somma=d)
                    mossa = ('mare', d)
                elif v in telemetria.CIELO and vp in telemetria.CIELO:
                    self.stat('miglia_cielo', somma=d)
                    mossa = ('cielo', d)
            # minuti sotto terra e di notte in superficie, senza riposi (il contatore cambia) ne' salti
            if 0 < dm <= 60 and s.get('riposo', 0) == p.get('riposo', 0):
                if 1 <= s['z'] <= 4 and 1 <= (p.get('z') or 0) <= 4:
                    self.stat('minuti_sotto', somma=dm)
                if s['z'] == 0 and p.get('z') == 0:
                    self.stat('minuti_notte', somma=telemetria.notturni(minuti_di_gioco(p), minuti_di_gioco(s)))
            # karma perso: i cali fra due campioni, senza teletrasporti ne' salti di tempo
            k, kp = intero(s.get('karma')), intero(p.get('karma'))
            if k is not None and kp is not None and k < kp and 0 <= dm <= 60 and not self.salto:
                self.stat('karma_perso', somma=kp - k)
                self.stat('karma_calo_max', massimo=kp - k)
            if vp == 412 and v == 415:       # la nave diventa zattera senza passare da terra
                self.stat('naufragi', somma=1)
            # la mongolfiera oltre un bordo della mappa ricompare dal lato opposto (coordinate che si avvolgono)
            if v in telemetria.CIELO and vp in telemetria.CIELO and s['z'] == p.get('z') == 0 \
                    and (abs(s['x'] - p['x']) > 900 or abs(s['y'] - p['y']) > 900):
                self.stat('giro_mondo', somma=1)
            if quasi_morto(s) and not quasi_morto(p):
                self.stat('quasi_morto', somma=1)
        # il bordo del mondo: arrivarci; al campione di un caricamento conta solo se non c'e' mai stato
        if al_bordo(s) and (p and not caricato and not al_bordo(p) or caricato and not self.stat('bordo_mondo')):
            self.stat('bordo_mondo', somma=1)
        derivate_nuove(mem)
        self.mossa = mossa

    def aggiorna_tempo(self, ora):
        """A ogni stato: secondi_totali (secondi_di_gioco piu' la sessione in corso), sessione_max e
        notti_reali (una per notte in cui una sessione e' attiva fra le 3 e le 4, ora locale)."""
        durata = max(0, int(self.ultimo_segnale - self.inizio_sessione)) if self.in_sessione else 0
        self.stat('secondi_totali', valore=self.stat('secondi_di_gioco') + durata)
        self.stat('sessione_max', massimo=durata)
        locale = time.localtime(ora)
        if locale.tm_hour == 3 and self.in_sessione:
            notte = time.strftime('%Y-%m-%d', locale)
            if self.mem.get('notte_reale') != notte:
                self.mem['notte_reale'] = notte
                self.stat('notti_reali', somma=1)

    def valuta_catalogo(self, s, caricato=False):
        gioco = '%s %s' % (s.get('data', ''), s.get('ora', ''))
        # al primo stato di una partita gia' avviata, cio' che e' vero era gia' compiuto prima del diario;
        # cosi' anche al primo stato di una partita nata da una richiesta (nuova, dividi), che eredita
        # lo stato precedente ma non i passi e i traguardi di prima, e allo stato di un caricamento
        # ('caricato', da confronta()), che porta cio' che il salvataggio aveva gia'. Solo in quel
        # campione: cio' che diventa vero nei successivi succede davvero. I traguardi sui contatori del
        # diario (del_diario()) non hanno quel segno.
        # Un traguardo o un passo che la partita non ha mai valutato (la memoria 'valutati' non lo elenca: e'
        # arrivato con un catalogo nuovo, per esempio i traguardi di F5.2 su una partita di prima) e che e' gia'
        # vero la prima volta che si valuta e' anche lui 'gia' compiuto', in qualunque campione: anche quando
        # il cronista nuovo riprende una sessione aperta, il cui stato non e' un caricamento. Una partita senza
        # 'valutati' (nuova, o nata da una richiesta) segue le regole di sopra; dopo il primo giro li ha tutti
        gia = GIA if caricato or not self.prec or self.prec.get('_ereditato') else ''
        mai_p = self.mai_valutati[1]
        # passi e traguardi gia' registrati sono in memoria (self.fatti, self.sbloccati): nessuna query per giro
        # Un passo che non puo' piu' accadere (una scelta, una scorciatoia: la sua 'escluso_se' e' vera) si registra
        # «escluso» (passi.escluso = 1): conta come fatto per la missione, e la sua riga e' 'escluso_testo', se c'e'. Se
        # poi la sua condizione diventa vera, il passo passa a compiuto con la riga di sempre (sessione MISSIONI,
        # onda 1 dell'audit del 15/12/2026). Onda 3 (codice-onda2.md, rilievo 1): un'esclusione vale solo per una
        # missione gia' cominciata, cioe' con almeno un passo compiuto che non e' escluso (cominciata()), contando anche
        # i passi compiuti in questo stesso campione: prima si guardano le condizioni di tutti i passi della missione,
        # poi le esclusioni. Uccidere Michael senza aver mai visto lo spettro di Quenton non apre «Uno spettro senza
        # voce» e non ne racconta nulla; se poi la missione comincia, l'esclusione si registra in quel momento
        for q in self.catalogo.get('quest', []):
            da_escludere = []
            for pa in q.get('passi', []):
                chiave = (q['id'], pa['id'])
                escluso = chiave in self.esclusi
                if chiave in self.fatti and not escluso:
                    continue
                segno = GIA if mai_p and '%s/%s' % chiave in mai_p else gia
                if self.valuta_passo(q, pa, s):
                    if escluso:
                        self.db.execute('UPDATE passi SET escluso=0, reale=?, gioco=?, mondo=? WHERE partita=? AND quest=? '
                                        'AND passo=?', (adesso(), gioco, mondo_di(s), self.partita) + chiave)
                        self.esclusi.discard(chiave)
                    else:
                        self.registra_passo(q['id'], pa['id'], gioco, s)
                        self.fatti.add(chiave)
                    self.evento(s, 'quest', '%s: %s%s' % (q['titolo'], pa['testo'], segno), q['id'] + '/' + pa['id'])
                elif not escluso and 'escluso_se' in pa:
                    da_escludere.append((pa, chiave, segno))
            if not da_escludere or not self.cominciata(q):
                continue
            for pa, chiave, segno in da_escludere:
                if not self.valuta_escluso(q, pa, s):
                    continue
                self.registra_passo(q['id'], pa['id'], gioco, s, escluso=1)
                self.fatti.add(chiave)
                self.esclusi.add(chiave)
                if pa.get('escluso_testo'):
                    self.evento(s, 'quest', '%s: %s%s' % (q['titolo'], pa['escluso_testo'], segno),
                                q['id'] + '/' + pa['id'])
        # onda 4: i capitoli della storia, fatti di passi e missioni (storia.py), prima dei traguardi che li contano
        self.capitoli.valuta(s, gia, self.mai_valutati[2])
        # chi dipende da altri traguardi ('traguardo', 'traguardi') si rivaluta finche' ne sbloccano di nuovi,
        # cosi' scatta nello stesso campione di cio' che lo rende vero (e con lo stesso segno)
        nuovi = self.valuta_traguardi(self.traguardi, s, gia, gioco)
        while nuovi and self.dipendenti:
            nuovi = self.valuta_traguardi(self.dipendenti, s, gia, gioco)
        # di norma il ramo di un caricamento aspetta nella coda questo stato (registro.decidi()) e i rami si rivedono dopo.
        # Se lo stato ha tardato piu' di registro.ATTESA secondi (il gioco o il computer fermi subito dopo il
        # caricamento), il ramo c'e' gia' e si e' rivisto tutto col mondo di prima: si ripassa in questo giro, col mondo
        # caricato e con i «gia' compiuto» appena scritti (rivedi_annullate(), unisci_ripetuti())
        mondo = registro.mondo(s) if gia else None
        if mondo and self.registro.righe_di(*mondo):
            self.da_rivedere.add(self.partita)
        if not self.valutati_ok:
            self.scrivi_memoria(self.partita, {'valutati': self.valutabili})
            self.mai_valutati, self.valutati_ok = mai_valutati(None, {}), True
        # i traguardi di carriera valgono su tutte le partite (partita = 0); la riga va nel diario della
        # partita in cui succede, senza il segno 'gia' compiuto': i loro fatti li ha registrati il diario.
        # Salvo, come sopra, quelli che la carriera non ha mai valutato, gia' veri la prima volta
        for t in self.traguardi_carriera:
            if t['id'] in self.sbloccati_carriera or not self.valuta(t, s, carriera=True):
                continue
            self.db.execute('INSERT INTO traguardi (partita, traguardo, reale, gioco, aiuti, mondo) VALUES (0,?,?,?,?,?)',
                            (t['id'], adesso(), gioco, self.aiuti_ora(), mondo_di(s)))
            self.sbloccati_carriera.add(t['id'])
            self.evento(s, 'traguardo', frase('Traguardo sbloccato: %s%s' % (t['titolo'], GIA if t['id'] in self.mai_carriera
                                                                             else '')), t['id'])
        if not self.carriera_ok:
            self.scrivi_memoria(0, {'valutati': self.valutabili_carriera})
            self.mai_carriera, self.carriera_ok = set(), True
        self.aggiorna_avanzamento(s)

    def condizioni_guaste(self):
        """Le chiavi (come in self.guasti) dei traguardi e dei passi la cui condizione ha una forma che vero() non sa
        leggere (difetto_condizione()): si dicono qui, una volta, e non si valutano."""
        guasti = set()
        voci = [(t['id'], 'il traguardo %s' % t['id'], t['condizione']) for t in self.traguardi + self.traguardi_carriera]
        voci += [('passo:%s/%s' % (q['id'], pa['id']), 'il passo %s/%s' % (q['id'], pa['id']), pa['condizione'])
                 for q in self.catalogo.get('quest', []) for pa in q.get('passi', [])]
        voci += [('escluso:%s/%s' % (q['id'], pa['id']), "l'esclusione (escluso_se) del passo %s/%s" % (q['id'], pa['id']),
                  pa['escluso_se']) for q in self.catalogo.get('quest', []) for pa in q.get('passi', []) if 'escluso_se' in pa]
        for chiave, nome, c in voci:
            d = difetto_condizione(c)
            if d:
                guasti.add(chiave)
                print('cronista: catalogo: %s ha una condizione che non si lascia valutare (%s): lo salto' % (nome, d),
                      file=sys.stderr)
        return guasti

    def valuta_passo(self, q, pa, s):
        """vero() della condizione di un passo del catalogo, con la stessa protezione di valuta() per i traguardi: una
        condizione che solleva un errore si segnala una volta e il passo non si valuta piu', invece di far scartare ogni
        giro (rilievo 3 dell'audit del 15/12/2026)."""
        chiave = 'passo:%s/%s' % (q['id'], pa['id'])
        if chiave in self.guasti:
            return False
        try:
            return self.vero(pa['condizione'], s)
        except Exception as e:
            self.guasti.add(chiave)
            print('cronista: la condizione del passo %s/%s non si valuta (%s: %s): lo salto'
                  % (q['id'], pa['id'], type(e).__name__, e), file=sys.stderr)
            return False

    def valuta_escluso(self, q, pa, s):
        """vero() della 'escluso_se' di un passo del catalogo, protetta come valuta_passo()."""
        chiave = 'escluso:%s/%s' % (q['id'], pa['id'])
        if chiave in self.guasti:
            return False
        try:
            return self.vero(pa['escluso_se'], s)
        except Exception as e:
            self.guasti.add(chiave)
            print('cronista: la condizione di esclusione del passo %s/%s non si valuta (%s: %s): la salto'
                  % (q['id'], pa['id'], type(e).__name__, e), file=sys.stderr)
            return False

    def valuta(self, t, s, carriera=False, soglia=False):
        """vero() (o progresso(), con soglia) della condizione di un traguardo. Una condizione malformata (un
        dato sbagliato in un file che scrive un altro) si segnala una volta e da li' in poi il traguardo non
        si valuta piu', invece di far scartare ogni giro e fermare il diario."""
        if t['id'] in self.guasti:
            return None if soglia else False
        try:
            return self.progresso(t['condizione'], s, carriera) if soglia else self.vero(t['condizione'], s, carriera)
        except Exception as e:
            self.guasti.add(t['id'])
            print('cronista: la condizione del traguardo %s non si valuta (%s: %s): lo salto' % (t['id'], type(e).__name__, e),
                  file=sys.stderr)
            return None if soglia else False

    def aiuti_ora(self):
        """1 se la partita corrente e' gia' «con aiuti» (D6a): il segno della colonna traguardi.aiuti (METRICHE.md §8)."""
        return 1 if (self.impronta or {}).get('aiuti') else 0

    def valuta_traguardi(self, lista, s, gia, gioco):
        n = 0
        for t in lista:
            if t['id'] in self.sbloccati or not self.valuta(t, s):
                continue
            self.db.execute('INSERT INTO traguardi (partita, traguardo, reale, gioco, aiuti, mondo) VALUES (?,?,?,?,?,?)',
                            (self.partita, t['id'], adesso(), gioco, self.aiuti_ora(), mondo_di(s)))
            self.sbloccati.add(t['id'])
            segno = GIA if t['id'] in self.mai_valutati[0] else '' if del_diario(t['condizione']) else gia
            self.evento(s, 'traguardo', frase('Traguardo sbloccato: %s%s' % (t['titolo'], segno)), t['id'])
            self.tel.traguardo(t['id'], s, bool(segno))
            n += 1
        return n

    # ----- onda 3: i ricordi e quando sono nati ------------------------------------------------------------------------
    def semina_nascite(self):
        """Le nascite di una partita che non le ha (di prima dell'onda 3, o appena divisa), da cio' che il suo diario
        dice: la riga della prima volta di un luogo, di un incontro, di un oggetto chiave, di una reazione. I ricordi
        senza una riga restano senza nascita: non si scordano."""
        ci_sono, nascite = ricordi(self.mem), {}
        segni = ','.join('?' * len(RIGHE_DEI_RICORDI))
        for tipo, testo, rif, gioco, reale, mondo in self.db.execute(
                'SELECT tipo, testo, rif, gioco, reale, mondo FROM eventi WHERE partita=? AND rif IS NOT NULL AND tipo IN (%s) '
                'ORDER BY id' % segni, (self.partita,) + tuple(RIGHE_DEI_RICORDI)):
            if tipo == 'luogo' and not testo.startswith(PRIMA_VOLTA):
                continue
            for k in RIGHE_DEI_RICORDI[tipo]:
                r = (k, int(rif) if tipo in ('incontro', 'oggetto') and str(rif).isdigit() else rif)
                if r in ci_sono:
                    nascite.setdefault(scrivi_json(list(r)), []).append([mondo, gioco, reale])
        return {k: v[-MAX_NASCITE:] for k, v in nascite.items()}

    def segui_ricordi(self, s):
        """Dopo il confronto: i ricordi nati in questo stato, con il loro mondo, nella memoria 'nascite'."""
        adesso_ci_sono = ricordi(self.mem)
        nuovi = adesso_ci_sono - self.ricordati
        self.ricordati = adesso_ci_sono
        if nuovi or 'nascite' not in self.scritti:
            ora, gioco, mondo = adesso(), gioco_di(s), mondo_di(s)
            for r in nuovi:
                k = scrivi_json(list(r))
                self.nascite[k] = (self.nascite.get(k) or [])[1 - MAX_NASCITE:] + [[mondo or '', gioco, ora]]
            self.scrivi_memoria(self.partita, {'nascite': self.nascite})

    def rivedi_ricordi(self, pid, segno, mondo_da_reale, s, congelato):
        """I ricordi della partita corrente (rivedi_annullate()): quelli nati solo in tratti abbandonati, e che lo stato di
        adesso non mostra, si scordano (la seconda volta il diario li raccontera' come la prima); quelli di un tratto che
        torna nella storia tornano. Quelli che lo stato mostra rinascono nel suo mondo: il salvataggio li aveva."""
        ci_sono, mostra = ricordi(self.mem), ricordi(self.memoria_da_stato(s))
        cambiati = False
        for k, nascite in list(self.nascite.items()):
            r = ricordo_di(k)
            if r is None or not isinstance(nascite, list):
                continue
            for n in nascite:
                if n[0] is None:
                    n[0] = mondo_da_reale(n[2], n[1])
            c_e = r in ci_sono
            valido = any(not segno(m, g, x) for m, g, x in nascite) or \
                c_e and congelato is not None and any(x <= congelato for _, _, x in nascite)
            if not valido and r in mostra:
                self.nascite[k] = nascite[1 - MAX_NASCITE:] + [[mondo_di(s) or '', gioco_di(s), adesso()]]
                valido = True
            if valido != c_e:
                (ricorda if valido else scorda)(self.mem, r)
                cambiati = True
        if cambiati:
            ricalcola_derivate(self.mem, self.abitanti)
            self.salva_memoria()
        self.ricordati = ricordi(self.mem)
        self.scrivi_memoria(pid, {'nascite': self.nascite})

    # ----- onda 3: i rami nella cronaca (campo.md 4 e proposta d5) -----------------------------------------------------
    def rivedi_annullate_tutte(self):
        """Le partite il cui albero dei rami e' cambiato (registro.ricalcola_rami() le mette in self.da_rivedere; all'avvio
        tutte): ciascuna si rivede nella sua transazione (rivedi_annullate()). Un errore disfa solo quella e si riprova al
        giro dopo, senza fermare il diario (salvo il database occupato, che fa scartare il giro come sempre)."""
        for pid in sorted(self.da_rivedere):
            try:
                if self.db.in_transaction:
                    self.db.commit()
                self.rivedi_annullate(pid)
                self.db.commit()
                self.da_rivedere.discard(pid)
            except sqlite3.OperationalError:
                self.db.rollback()
                self.leggi_fatti() if self.partita is not None else None
                raise
            except Exception:
                traceback.print_exc()
                self.db.rollback()
                if self.partita is not None:
                    self.leggi_fatti()
                self.da_rivedere.discard(pid)    # lo stesso errore tornerebbe a ogni giro: si riprova al prossimo avvio

    def segni_dei_rami(self, pid):
        """Una funzione (mondo, gioco, reale) -> 1 se cio' che e' stato scritto in quel punto e' in un tratto
        abbandonato della partita (l'albero dei rami del registro: registro.tagli_della_storia()), 0 se e' nella storia o non lo si sa; e
        una funzione (reale, gm) -> il mondo ('s:r') della riga di rami in cui cade un istante (per le righe scritte
        prima dell'onda 3, senza mondo), None se non lo si sa ancora, '' se non lo si sapra' mai; e una funzione
        (mondo, reale) -> il punto caricato (minuti di gioco) da cui e' nato quel tratto, None se non lo si sa."""
        rami = registro.rami_per_ramo(self.db, pid)
        ordine = sorted((x for v in rami.values() for x in v), key=lambda x: (x['reale_inizio'] or '', x['id']))
        storia = registro.tagli_della_storia(ordine)
        fine = max((x['reale_fine'] or '' for x in ordine), default='')
        inizio = ordine[0]['reale_inizio'] if ordine else None
        salvataggi, per_mondo = {}, {}
        limiti = [(secondi(x['reale_inizio']), secondi(x['reale_fine']) or 0, x) for x in ordine]

        def reale_evento(s, n):
            if (s, n) not in salvataggi:
                r = self.db.execute('SELECT reale FROM telemetria WHERE s=? AND n=?', (s, n)).fetchone()
                salvataggi[(s, n)] = r[0] if r else None
            return salvataggi[(s, n)]

        def riga(mondo, reale):
            if mondo not in per_mondo:
                s, _, r = mondo.rpartition(':') if isinstance(mondo, str) else ('', '', '')
                per_mondo[mondo] = s, rami.get((s, int(r))) if r.isdigit() else None
            s, righe = per_mondo[mondo]
            if not righe:
                return s, None
            x = righe[0]
            for y in righe[1:]:          # un ramo spezzato fra due righe (nuova, dividi): quella cominciata prima
                if (y['reale_inizio'] or '') <= (reale or '') and (y['reale_inizio'] or '') >= (x['reale_inizio'] or ''):
                    x = y
            return s, x

        def punto(mondo, reale):
            x = riga(mondo, reale)[1]
            return x['gm_caricato'] if x else None

        def segno(mondo, gioco, reale):
            s, x = riga(mondo, reale)
            if x is None:
                return 0
            if x['id'] not in storia:
                return 1
            if storia[x['id']] is None:
                return 0
            tipo, v = storia[x['id']]
            gm = minuti_del_gioco(gioco) or None
            if tipo == 'gm':
                return 1 if gm is not None and gm > v else 0
            if tipo == 'n':
                # abbandonato dal salvataggio caricato in poi: dopo il suo minuto di gioco, o nello stesso minuto dopo il
                # suo istante
                sv = next((y for y in x['salvataggi'] if isinstance(y, list) and y and y[0] == v - 1), None)
                G = sv[1] if sv and len(sv) > 1 and intero(sv[1]) is not None else None
                if G is not None and gm is not None and gm != G:
                    return 1 if gm > G else 0
                rs = reale_evento(s, v - 1)
                if secondi(rs) is not None and secondi(reale) is not None:     # con lo scarto fra lo stato e la sua riga
                    return 1 if secondi(reale) > secondi(rs) + VICINO_REALE else 0
            return 0

        def mondo_da_reale(reale, gioco):
            if not ordine or not isinstance(reale, str) or reale < (inizio or ''):
                return ''
            if reale > fine:
                return None              # il registro non e' ancora arrivato fin qui
            t = secondi(reale)
            gm = minuti_del_gioco(gioco) or None
            prima = [(b, x) for a, b, x in limiti if a is not None and a <= t + 2]
            for b, x in reversed(prima[-2:]):
                g0, g1 = x['gm_inizio'], x['gm_fine'] if x['gm_fine'] is not None else x['gm_inizio']
                dentro = gm is None or g0 is None or g0 - 1 <= gm <= (g1 if g1 is not None else g0) + 1
                if dentro and (x is prima[-1][1] or b + 10 >= t):
                    return '%s:%d' % (x['s'], x['r'])
            return ''
        return segno, mondo_da_reale, punto

    def completa_mondi(self, pid, mondo_da_reale):
        """Il mondo delle righe, dei passi e dei traguardi della partita scritti prima dell'onda 3 (dal tempo reale e dal
        tempo di gioco: mondo_da_reale()), una volta: '' dove non lo si sapra' mai."""
        for tabella, chiave in (('eventi', 'id'), ('passi', 'rowid'), ('traguardi', 'rowid'),
                                ('passi_annullati', 'rowid'), ('traguardi_annullati', 'rowid')):
            for k, reale, gioco in self.db.execute('SELECT %s, reale, gioco FROM %s WHERE partita=? AND mondo IS NULL'
                                                   % (chiave, tabella), (pid,)).fetchall():
                m = mondo_da_reale(reale, gioco)
                if m is not None:
                    self.db.execute('UPDATE %s SET mondo=? WHERE %s=?' % (tabella, chiave), (m, k))

    def rivedi_annullate(self, pid):
        """Onda 3 (campo.md, rilievo 4): dopo il caricamento di un salvataggio piu' vecchio cio' che era venuto dopo non e'
        piu' accaduto. Dall'albero dei rami del registro (registro.py, «I rami e la storia»):
          - i passi e i traguardi registrati in un tratto abbandonato che nel mondo di adesso non sono piu' veri (lo stato
            della partita corrente) passano in passi_annullati e traguardi_annullati: non contano piu' per missioni e
            traguardi, e tornano veri quando ridiventano veri. Restano quelli ancora veri (una statistica, un flag che il
            salvataggio ha gia'), quelli sui contatori del diario (sessioni, caricamenti: del_diario()) e quelli di
            carriera. Un passo escluso resta solo se la sua missione e' ancora cominciata;
          - quelli annullati il cui tratto torna nella storia (si ricarica un salvataggio di quel tratto) tornano com'erano,
            al posto di una registrazione fatta nel frattempo al campione del caricamento (la sua riga «gia' compiuto»
            se ne va). Anche quando il salvataggio e' nato prima del diario e il registro non sa di che tratto e'
            (unisci_ripetuti());
          - le righe del diario di un tratto abbandonato hanno annullata = 1 (tranne NON_ANNULLABILI, e la riga di un passo
            o di un traguardo che resta), e 0 quando il tratto torna nella storia: il sito le mostra in grigio, il diario in
            gioco le salta;
          - un capitolo della storia (onda 4) si riapre con i passi che lo chiudevano (storia.Capitoli.rivedi()).
        Prima di passi e traguardi si rivedono i ricordi (rivedi_ricordi()): un incontro, un luogo, un oggetto del tratto
        annullato si possono raccontare di nuovo come la prima volta. Una partita arrivata al finale e' compiuta: cio' che
        e' stato scritto fino alla riga del finale non cambia piu', qualunque salvataggio si carichi dopo.
        Ricordi, passi e traguardi si rivedono solo per la partita corrente con uno stato (serve il mondo di adesso); per
        le altre le sole righe, e il resto quando diventano la corrente (passi_da_rivedere)."""
        segno, mondo_da_reale, punto = self.segni_dei_rami(pid)
        self.completa_mondi(pid, mondo_da_reale)
        ora = adesso()
        congelato = self.db.execute("SELECT MAX(reale) FROM eventi WHERE partita=? AND tipo='finale'", (pid,)).fetchone()[0]
        if pid == self.partita and isinstance(self.prec, dict):
            self.passi_da_rivedere.discard(pid)
            self.rivedi_ricordi(pid, segno, mondo_da_reale, self.prec, congelato)
            self.rivedi_passi(pid, segno, self.prec, ora, congelato)
            self.leggi_fatti()
            capitoli = self.capitoli.rivedi(pid, segno, self.prec, congelato)     # onda 4: guardano i passi di adesso
            self.capitoli.leggi()
            self.rivedi_traguardi(pid, segno, self.prec, ora, congelato)
            self.leggi_fatti()
        else:
            self.passi_da_rivedere.add(pid)
            capitoli = self.capitoli.rivedi(pid, segno, None, congelato)
        self.unisci_ripetuti(pid, punto, congelato)      # di ogni partita: non serve il mondo di adesso
        # le righe: la riga che registra un passo o un traguardo che resta non si annulla
        restano = {}
        for tabella, campi, tipo in (('passi', "quest || '/' || passo", 'quest'), ('traguardi', 'traguardo', 'traguardo')):
            for rif, reale, gioco in self.db.execute('SELECT %s, reale, gioco FROM %s WHERE partita=?' % (campi, tabella),
                                                     (pid,)):
                restano.setdefault((tipo, rif), []).append((secondi(reale), gioco))
        cambiate = capitoli
        ferme = NON_ANNULLABILI + (storia.TIPO,)          # le righe dei capitoli le ha gia' riviste Capitoli.rivedi()
        segni = ','.join('?' * len(ferme))
        for eid, tipo, rif, reale, gioco, mondo, ann in self.db.execute(
                'SELECT id, tipo, rif, reale, gioco, mondo, annullata FROM eventi WHERE partita=? AND tipo NOT IN (%s)'
                % segni, (pid,) + ferme).fetchall():
            if congelato is not None and reale <= congelato:
                continue
            nuovo = segno(mondo, gioco, reale)
            if nuovo and (tipo, rif) in restano:
                t = secondi(reale)
                if any(g == gioco and r is not None and t is not None and abs(r - t) <= VICINO_REALE
                       for r, g in restano[(tipo, rif)]):
                    nuovo = 0
            if nuovo != ann:
                self.db.execute('UPDATE eventi SET annullata=? WHERE id=?', (nuovo, eid))
                cambiate += 1
        if cambiate:
            self.annullate_gen += 1
        return cambiate

    def rivedi_passi(self, pid, segno, s, ora, congelato):
        """I passi della partita corrente (rivedi_annullate()): prima i compiuti, poi gli esclusi (che valgono solo per una
        missione ancora cominciata), poi quelli annullati che tornano nella storia."""
        indice = {(q['id'], pa['id']): (q, pa) for q in self.catalogo.get('quest', []) for pa in q.get('passi', [])}
        colonne = 'quest, passo, reale, gioco, escluso, mondo'
        for escluso in (0, 1):
            self.leggi_fatti()
            for quest, passo, reale, gioco, esc, mondo in self.db.execute(
                    'SELECT %s FROM passi WHERE partita=? AND escluso=?' % colonne, (pid, escluso)).fetchall():
                if not segno(mondo, gioco, reale) or congelato is not None and reale <= congelato:
                    continue
                q, pa = indice.get((quest, passo), (None, None))
                if q is not None:
                    if not escluso and self.valuta_passo(q, pa, s):
                        continue             # ancora vero nel mondo caricato
                    if escluso and self.cominciata(q) and self.valuta_escluso(q, pa, s):
                        continue
                self.db.execute('INSERT INTO passi_annullati (partita, %s, annullato_reale) VALUES (?,?,?,?,?,?,?,?)'
                                % colonne, (pid, quest, passo, reale, gioco, esc, mondo, ora))
                self.db.execute('DELETE FROM passi WHERE partita=? AND quest=? AND passo=?', (pid, quest, passo))
                self.fatti.discard((quest, passo))
                self.esclusi.discard((quest, passo))
        for rid, quest, passo, reale, gioco, esc, mondo in self.db.execute(
                'SELECT rowid, %s FROM passi_annullati WHERE partita=? ORDER BY reale, rowid' % colonne, (pid,)).fetchall():
            if segno(mondo, gioco, reale):
                continue
            ora_c = self.db.execute('SELECT reale, gioco, mondo FROM passi WHERE partita=? AND quest=? AND passo=?',
                                    (pid, quest, passo)).fetchone()
            if ora_c is not None and not self.sostituibile('quest', '%s/%s' % (quest, passo), ora_c, segno, pid):
                self.db.execute('DELETE FROM passi_annullati WHERE rowid=?', (rid,))
                continue
            self.db.execute('DELETE FROM passi WHERE partita=? AND quest=? AND passo=?', (pid, quest, passo))
            self.db.execute('INSERT INTO passi (partita, %s) VALUES (?,?,?,?,?,?,?)' % colonne,
                            (pid, quest, passo, reale, gioco, esc, mondo))
            self.db.execute('DELETE FROM passi_annullati WHERE rowid=?', (rid,))

    def sostituibile(self, tipo, rif, ora_c, segno, pid):
        """La registrazione di adesso (reale, gioco, mondo) di un passo o di un traguardo puo' lasciare il posto a quella
        annullata che torna nella storia: se e' anche lei in un tratto abbandonato, o se e' quella «gia' compiuto»
        scritta al campione del caricamento, di cui allora si toglie la riga (era un doppione della riga che torna)."""
        reale, gioco, mondo = ora_c
        if segno(mondo, gioco, reale):
            return True
        t = secondi(reale)
        doppioni = [eid for eid, testo, r in self.db.execute('SELECT id, testo, reale FROM eventi WHERE partita=? AND '
                                                             'tipo=? AND rif=? AND gioco IS ?', (pid, tipo, rif, gioco))
                    if GIA in testo and t is not None and secondi(r) is not None and abs(secondi(r) - t) <= VICINO_REALE]
        for eid in doppioni:
            self.db.execute('DELETE FROM eventi WHERE id=?', (eid,))
        return bool(doppioni)

    def rivedi_traguardi(self, pid, segno, s, ora, congelato):
        """I traguardi della partita corrente (rivedi_annullate()), come i passi; quelli sui contatori del diario
        (del_diario(): sessioni, caricamenti, tempo) sono del giocatore e restano."""
        per_id = {t['id']: t for t in self.traguardi}
        colonne = 'traguardo, reale, gioco, aiuti, mondo'
        ancora = True
        while ancora:                # chi dipende da un altro traguardo ('traguardo', 'traguardi') si rivede dopo di lui
            ancora = False
            for traguardo, reale, gioco, aiuti, mondo in self.db.execute(
                    'SELECT %s FROM traguardi WHERE partita=?' % colonne, (pid,)).fetchall():
                if not segno(mondo, gioco, reale) or congelato is not None and reale <= congelato:
                    continue
                t = per_id.get(traguardo)
                if t is None or del_diario(t.get('condizione') or {}) or self.valuta(t, s):
                    continue
                self.db.execute('INSERT INTO traguardi_annullati (partita, %s, annullato_reale) VALUES (?,?,?,?,?,?,?)'
                                % colonne, (pid, traguardo, reale, gioco, aiuti, mondo, ora))
                self.db.execute('DELETE FROM traguardi WHERE partita=? AND traguardo=?', (pid, traguardo))
                self.sbloccati.discard(traguardo)
                ancora = True
        for rid, traguardo, reale, gioco, aiuti, mondo in self.db.execute(
                'SELECT rowid, %s FROM traguardi_annullati WHERE partita=? ORDER BY reale, rowid' % colonne,
                (pid,)).fetchall():
            if segno(mondo, gioco, reale):
                continue
            ora_c = self.db.execute('SELECT reale, gioco, mondo FROM traguardi WHERE partita=? AND traguardo=?',
                                    (pid, traguardo)).fetchone()
            if ora_c is not None and not self.sostituibile('traguardo', traguardo, ora_c, segno, pid):
                self.db.execute('DELETE FROM traguardi_annullati WHERE rowid=?', (rid,))
                continue
            self.db.execute('DELETE FROM traguardi WHERE partita=? AND traguardo=?', (pid, traguardo))
            self.db.execute('INSERT INTO traguardi (partita, %s) VALUES (?,?,?,?,?,?)' % colonne,
                            (pid, traguardo, reale, gioco, aiuti, mondo))
            self.db.execute('DELETE FROM traguardi_annullati WHERE rowid=?', (rid,))

    def unisci_ripetuti(self, pid, punto, congelato):
        """Un salvataggio nato prima del diario (una partita importata, il sito aggiunto dopo) non ha nel registro l'evento
        che lo ha scritto: ogni suo caricamento e' un ramo a se', senza un padre comune, e cio' che portava gia' con se' si
        registrava da capo ogni volta, lasciando un doppione fra gli annullati (23/12/2026). Due registrazioni «gia'
        compiuto» dello stesso passo o traguardo in due tratti nati caricando lo stesso punto della storia sono la stessa:
        resta la prima, con la sua data e la sua riga, valida se lo e' una delle due; le altre se ne vanno, con le loro
        righe (non quelle che il giocatore ha annotato: 'evento:ID'). Un passo escluso senza riga si riconosce dal minuto di
        gioco. Cio' che e' successo davvero in un tratto abbandonato (una riga senza GIA) non si tocca."""
        gruppi = {}
        for tab, chiave, altra, tipo in (('passi', "quest || '/' || passo", 'escluso', 'quest'),
                                         ('traguardi', 'traguardo', 'aiuti', 'traguardo')):
            for fonte in (tab + '_annullati', tab):
                for rid, rif, reale, gioco, mondo, x in self.db.execute(
                        'SELECT rowid, %s, reale, gioco, mondo, %s FROM %s WHERE partita=? ORDER BY reale, rowid'
                        % (chiave, altra, fonte), (pid,)).fetchall():
                    if (tipo, rif) in gruppi or fonte != tab:     # le valide contano solo accanto a un'annullata
                        if congelato is None or reale > congelato:
                            gruppi.setdefault((tipo, rif), []).append((fonte, rid, reale, gioco, mondo, x))
        gruppi = {k: v for k, v in gruppi.items() if len(v) > 1}
        if not gruppi:
            return
        righe = {}
        for eid, tipo, rif, testo, reale, gioco, mondo in self.db.execute(
                "SELECT id, tipo, rif, testo, reale, gioco, mondo FROM eventi WHERE partita=? AND tipo IN ('quest', "
                "'traguardo')", (pid,)):
            if (tipo, rif) in gruppi:
                righe.setdefault((tipo, rif), []).append((eid, testo, secondi(reale), gioco, mondo))
        unioni, via = [], []             # (la registrazione che resta, le ripetute); le righe del diario delle ripetute
        for (tipo, rif), voci in gruppi.items():
            uguali = {}
            for v in voci:
                fonte, rid, reale, gioco, mondo, x = v
                t = secondi(reale)
                sue = [(eid, testo) for eid, testo, r, g, m in righe.get((tipo, rif), ())
                       if (g, m) == (gioco, mondo) and r is not None and t is not None and abs(r - t) <= VICINO_REALE]
                if sue and all(GIA in testo for _, testo in sue):
                    G = punto(mondo, reale)
                    da = ('punto', G) if G is not None else ('gioco', gioco)
                elif not sue and tipo == 'quest' and x:
                    da = ('gioco', gioco)
                else:
                    continue
                uguali.setdefault((da, x if tipo == 'quest' else None), []).append((v, [eid for eid, _ in sue]))
            for doppie in uguali.values():
                if len(doppie) > 1:
                    resta = min(doppie, key=lambda d: (minuti_del_gioco(d[0][3]) or 0, d[0][2], d[1]))
                    unioni.append((resta[0], [d[0] for d in doppie if d is not resta]))
                    via += [eid for d in doppie if d is not resta for eid in d[1] if eid not in resta[1]]
        if not unioni:
            return
        try:
            annotate = self.righe_annotate() if via else set()
        except AppuntiIlleggibili as e:          # non si sa quali righe sono annotate: si riprova alla prossima revisione
            print('cronista: appunti del sito illeggibili per ora (%s): i doppioni del diario restano' % e, file=sys.stderr)
            return
        for resta, ripetute in unioni:
            for fonte, rid, *_ in ripetute:
                self.db.execute('DELETE FROM %s WHERE rowid=?' % fonte, (rid,))
            fonte, rid = resta[:2]
            if fonte.endswith('_annullati') and any(not d[0].endswith('_annullati') for d in ripetute):
                tab = fonte[:-len('_annullati')]
                colonne = 'partita, quest, passo, reale, gioco, escluso, mondo' if tab == 'passi' else \
                    'partita, traguardo, reale, gioco, aiuti, mondo'
                self.db.execute('INSERT INTO %s (%s) SELECT %s FROM %s WHERE rowid=?' % (tab, colonne, colonne, fonte), (rid,))
                self.db.execute('DELETE FROM %s WHERE rowid=?' % fonte, (rid,))
        self.db.executemany('DELETE FROM eventi WHERE id=?', [(eid,) for eid in via if eid not in annotate])
        self.annullate_gen += 1

    def righe_annotate(self):
        """Gli id delle righe del diario che il giocatore ha annotato dal sito (appunti con rif 'evento:ID').
        AppuntiIlleggibili se non si possono leggere adesso."""
        def leggi(db):
            if not ha_tabella(db, 'appunti'):
                return set()
            return {int(r[7:]) for r, in db.execute("SELECT rif FROM appunti WHERE rif LIKE 'evento:%'")
                    if isinstance(r, str) and r[7:].isdigit()}
        return self.leggi_appunti(leggi) or set()

    # ----- ciclo -----------------------------------------------------------------------
    def giro(self):
        """Un giro: richieste, schermate, coda del registro e lo stato (giro_dello_stato()); poi, se e' andato a buon
        fine, il canto al bivacco (CantoBivacco, F6.7) e il diario in gioco (DiarioGioco), anche a gioco fermo."""
        self.giro_dello_stato()
        self.rivedi_annullate_tutte()      # onda 3: i rami nella cronaca, dopo lo stato (il mondo caricato e' gia' qui)
        self.canto.giro()
        self.diario.giro()
        for f in self.per_il_motore:       # onda 4, dopo il diario: ne usano le missioni e il livello di spoiler
            f.giro()

    def giro_dello_stato(self):
        try:
            mt = os.stat(self.vivo).st_mtime
        except OSError:
            mt = 0
        ora = time.time()
        if self.in_sessione and ora - max(mt, self.ultimo_segnale) > FINE_SESSIONE \
                and not self.gioco_trattiene(ora - max(mt, self.ultimo_segnale)):
            # F5.6b: prima il passo degli aggregati (nella sua transazione), che chiude le battaglie ferme: il resoconto
            # della sessione ne dice l'esito
            self.agg.giro()
            self.chiudi_sessione(max(mt, self.ultimo_segnale))
            self.db.commit()
        # le richieste del sito si applicano a ogni giro, anche a gioco fermo, e prima dello stato:
        # "nuova" vale gia' per lo stato di questo giro
        self.applica_richieste()
        # le schermate arrivate (archivio.py): anche a gioco fermo, con lo stato visto fin qui. Qui non c'e' niente di
        # non salvato, e l'archivio registra ogni schermata nella sua transazione; i suoi errori non escono di li'
        self.archivio.giro()
        # la coda del registro degli eventi (registro.py): prima dello stato, anche a gioco fermo, nella sua transazione;
        # poi il grezzo delle partite finite la cui sessione si e' chiusa
        self.giro_registro()
        if self.da_archiviare:
            self.archivia_finite()
        if not mt or mt == self.mtime or ora - mt > FINE_SESSIONE:
            return
        self.mtime = mt
        try:
            s = json.load(open(self.vivo, encoding='utf-8'))
        except (OSError, ValueError):
            return                   # scrittura a meta': al prossimo giro
        # i campi del tipo atteso (normalizza_stato()): un campo strano si toglie, non fa cadere il giro
        s = normalizza_stato(s)
        if s is None:
            return                   # stato incompleto o non ancora valido
        s['_flag'] = list(bytes.fromhex(s['flag'])) if isinstance(s.get('flag'), str) else []
        # una tabella delle pietre lunari tutta a zero senza pietre nello zaino e' una lettura
        # non ancora valida (per esempio durante un caricamento): la si ignora
        if s.get('pietre') and all(tuple(q) == (0, 0, 0) for q in s['pietre']) \
                and not any(o[0] == 73 for o in s.get('inventario') or []):
            s['pietre'] = None
        self.da_legare, self.mondi_da_legare = [], []
        self.scegli_partita(s, mt)
        # i contatori del motore dall'ultimo stato che i cronisti di prima hanno visto di questa sessione del motore
        if not self.motore_seminato:
            self.semina_motore(s)
        # i secondi reali fra questo stato e il precedente elaborato (None se non lo si sa): un salto di posizione dopo
        # un ritardo del cronista non e' un portale (portale())
        self.secondi_dal_prec = mt - self.stato_mt if self.stato_mt else None
        dt = ora - self.ultimo_segnale if self.in_sessione else 0
        self.ultimo_segnale = ora
        nuova_sessione = not self.in_sessione
        if nuova_sessione:
            self.apri_sessione(s, ora)
        self.aiuti_dallo_stato(s, nuova_sessione)
        self.incontri_nuovi, self.salto, self.mossa = 0, False, None
        caricato = self.confronta(s, nuova_sessione)
        self.telemetria_sicura(self.agg.campione, s, caricato)     # F5.6: memoria 'registro' e «Hic! Hic! Hic!»
        self.aggiorna_tempo(ora)
        self.telemetria_sicura(self.tel.campione, s, self.prec or {}, caricato, self.salto, dt, self.mossa,
                               self.incontri_nuovi, ora)
        self.valuta_catalogo(s, caricato)
        self.voci.giorno(s)          # onda 2: la voce di taverna del giorno, se non c'e' ancora
        s.pop('inventario', None) if s.get('inventario') is None else None
        self.prec = {k: v for k, v in s.items() if k not in ('flag',)}
        if self.aggiorna_impronta(s):
            self.db.execute('UPDATE partite SET ultimo=?, motore=?, impronta=? WHERE id=?',
                            (adesso(), s.get('motore'), scrivi_json(self.impronta), self.partita))
        else:
            self.db.execute('UPDATE partite SET ultimo=?, motore=? WHERE id=?', (adesso(), s.get('motore'), self.partita))
        self.salva_memoria()
        self.db.commit()
        self.stato_mt = mt           # lo stato di questa partita e' stato scritto a mt (registro.decidi())
        self.mondo_nuovo = registro.mondo(s) if registro.da_nuova(s) else None
        # le partite nuove del motore che questo stato ha confermato: la loro riga va alla partita scelta (gia' scritta)
        for chiave, pid in self.da_legare:
            self.registro.lega(chiave, pid)
        for mondo, avatar, pid in self.mondi_da_legare:
            self.registro.lega_mondo(mondo, avatar, pid)
        self.da_legare, self.mondi_da_legare = [], []


# ----- il diario in gioco (F5.7, proposta 28; il formato in studio/TELEMETRIA.md §9) ------------------------------------
def per_pergamena(testo):
    """Il testo con i soli caratteri che la pergamena dei messaggi stampa (CARATTERI_DIARIO): i segni noti traslitterati
    (SOSTITUZIONI_DIARIO: «» in ", È in E'...), le altre lettere senza i loro segni (ä in a), il resto tolto; gli spazi
    (anche gli a capo e le tabulazioni) ridotti a uno."""
    fuori = []
    for ch in testo if isinstance(testo, str) else str(testo):
        if ch in CARATTERI_DIARIO:
            fuori.append(ch)
        elif ch in SOSTITUZIONI_DIARIO:
            fuori.append(SOSTITUZIONI_DIARIO[ch])
        elif ch.isspace():
            fuori.append(' ')
        else:
            fuori.append(''.join(c for c in unicodedata.normalize('NFKD', ch) if c.isalnum() and c in CARATTERI_DIARIO))
    return ' '.join(''.join(fuori).split())


def tronca_voce(testo, massimo=MAX_VOCE_DIARIO):
    """Al piu' massimo caratteri: oltre, si taglia all'ultima parola intera e si chiude con «...»."""
    if len(testo) <= massimo:
        return testo
    taglio = testo[:massimo - 3]
    if ' ' in taglio[massimo // 2:]:
        taglio = taglio[:taglio.rindex(' ')]
    return taglio.rstrip(' ,;:-') + '...'


VOCALI_IT = frozenset('aeiouàèéìòù')


def taglio_in_sillaba(parola, massimo):
    """Dove spezzare col trattino una parola troppo lunga (segni compresi) perche' il primo pezzo, trattino compreso,
    stia in massimo caratteri: il taglio piu' lungo fra due sillabe, con almeno due lettere da una parte e dall'altra
    (le regole di scuola, semplificate: «Seimilaquattro-cento», «Disinfesta-zione», «quat-tro», «cen-to»; mai dentro
    «qu», «gn», «gl», «ch», «sc», «st», «tr», «pl», mai fra due vocali). None se non c'e'."""
    lettere = [i for i, ch in enumerate(parola) if ch.isalpha()]
    if len(lettere) < 4:
        return None
    w = parola.lower()

    def vocale(i):
        return w[i] in VOCALI_IT

    def attacco(i):
        """w[i:] comincia con un gruppo di consonanti che apre una sillaba (s impura, muta e liquida, gn, ch, gh)."""
        a, b = w[i], w[i + 1] if i + 1 < len(w) else ''
        return (a == 's' and b.isalpha() and b not in VOCALI_IT and b != 's') or (b in 'lr' and a in 'bcdfgptv' and b) \
            or (a + b) in ('gn', 'ch', 'gh')
    for k in range(min(massimo - 1, lettere[-2]), lettere[1], -1):
        if not (w[k - 1].isalpha() and w[k].isalpha()) or sum(1 for i in lettere if i >= k) < 2:
            continue
        if vocale(k):
            continue                              # mai prima di una vocale (C|V, V|V)
        if vocale(k - 1):
            # V|CV, oppure V|CC... se le consonanti aprono una sillaba («fe-sta», «la-tro»)
            if k + 1 < len(w) and (vocale(k + 1) or attacco(k)):
                return k
            continue
        # C|C: le doppie e l, m, n, r davanti a consonante si spezzano («quat-tro», «cen-to»), la s e i gruppi che
        # aprono una sillaba no («Disinfe-sta», «in-tro»), la h nemmeno
        if w[k] == 'h' or w[k - 1] == 's' or (w[k - 1] + w[k]) in ('gn', 'gl') \
                or (w[k] in 'lr' and w[k - 1] in 'bcdfgptv'):
            continue
        if w[k] == w[k - 1] or w[k - 1] in 'lmnr' or not attacco(k):
            return k
    return None


def a_capo(testo, larghezza=LARGHEZZA_DIARIO, sillabe=False):
    """Il testo (gia' per_pergamena()) in righe di al piu' larghezza caratteri, andando a capo fra le parole come fa la
    pergamena (MsgScroll::can_fit_token_on_msgline: una parola che non ci sta va alla riga dopo); una parola piu' lunga di
    una riga si spezza con il trattino. Nessuna riga vuota. Con sillabe (il canto al bivacco) il trattino cade fra due
    sillabe (taglio_in_sillaba()) e mai prima dei soli segni: «"Seimilaquattro-» «cento"», non «"Seimilaquattroc-»
    «ento"»."""
    pezzi = []
    for p in testo.split():
        while len(p) > larghezza:
            k = taglio_in_sillaba(p, larghezza) if sillabe else None
            if k is None:
                k = larghezza - 1
                if sillabe:
                    while k > 1 and not any(ch.isalpha() for ch in p[k:]):
                        k -= 1                    # almeno una lettera dopo il trattino
            pezzi.append(p[:k] + '-')
            p = p[k:]
        pezzi.append(p)
    righe, riga = [], ''
    for p in pezzi:
        if riga and len(riga) + 1 + len(p) <= larghezza:
            riga += ' ' + p
        else:
            if riga:
                righe.append(riga)
            riga = p
    if riga:
        righe.append(riga)
    return righe


def giorno_e_ora(gioco):
    """La colonna 'gioco' ('M-GG-AAAA HH:MM') come ('4 luglio 161', '8:40'); (None, None) se non si legge."""
    m = re.match(r'^(\d{1,2})-(\d{1,2})-(\d{1,4})(?: (\d{1,2}):(\d{2}))?$', gioco if isinstance(gioco, str) else '')
    if not m:
        return None, None
    mese, giorno, anno = int(m.group(1)), int(m.group(2)), int(m.group(3))
    data = '%d %s %d' % (giorno, archivio.MESI[mese - 1] if 1 <= mese <= 12 else 'mese %d' % mese, anno)
    return data, ('%d:%s' % (int(m.group(4)), m.group(5)) if m.group(4) is not None else None)


def ordine_missione(q):
    """Prima le principali, poi le secondarie, nell'ordine del catalogo (come ordineMissioni() del diario del sito)."""
    o = q.get('ordine')
    return (0 if q.get('tipo') == 'principale' else 1,
            o if isinstance(o, (int, float)) and not isinstance(o, bool) and o else 999)


def impostazioni_e_spunte(db):
    """Dalla copia degli appunti, gia' controllata (Cronista.leggi_appunti()): (livello di spoiler, spunte dei passi). Il
    livello e' la riga 'spoiler' della tabella impostazioni, come la legge api.php: solo il testo '0', '1' o '2', se no
    quello di serie; le spunte sono (partita, 'missione/passo') della tabella spunte con tipo 'passo'. Una tabella che
    manca o che non e' come quelle del sito (difetto_tabella()) vale il suo valore di serie, e il difetto torna in fondo
    (per dirlo una volta): (livello, spunte, difetti)."""
    livello, spunte, difetti = SPOILER_DI_SERIE, [], []
    difetto = difetto_tabella(db, 'impostazioni', {'chiave': 'TEXT', 'valore': 'TEXT'})
    if difetto:
        difetti.append(difetto)
    elif ha_tabella(db, 'impostazioni'):
        r = db.execute("SELECT valore FROM impostazioni WHERE chiave = 'spoiler' LIMIT 1").fetchone()
        if r and isinstance(r[0], str) and r[0] in ('0', '1', '2'):
            livello = int(r[0])
    difetto = difetto_tabella(db, 'spunte', {'tipo': 'TEXT', 'partita': 'INTEGER', 'chiave': 'TEXT'})
    if difetto:
        difetti.append(difetto)
    elif ha_tabella(db, 'spunte'):
        for partita, chiave in db.execute("SELECT partita, chiave FROM spunte WHERE tipo = 'passo' LIMIT %d" % MAX_SPUNTE):
            if type(partita) is int and isinstance(chiave, str) and len(chiave) <= 120 and CHIAVE_PASSO.match(chiave):
                spunte.append((partita, chiave))
    return livello, tuple(spunte), difetti


class DiarioGioco:
    """Il diario in gioco (proposta 28): privato/diario_gioco.txt, per la partita in corso, in testo semplice ISO-8859-1 a
    righe di al piu' LARGHEZZA_DIARIO caratteri, che la ScummVM mostra nella pergamena dei messaggi. Dentro: il titolo,
    le ultime RIGHE_CRONACA righe significative della cronaca (NON_NEL_DIARIO), poi le missioni aperte con il prossimo
    passo al livello di spoiler scelto nel sito (gli appunti, letti senza fidarsi come le richieste) e l'indizio di
    livello 1 di dati/indizi.json. Il formato, che il motore legge, e' in studio/TELEMETRIA.md §9.
    A ogni giro guarda se e' cambiato qualcosa da cui il testo dipende (la partita, le sue righe e i suoi passi, gli
    appunti, gli indizi) o se il file sul disco non e' piu' quello scritto; solo allora ricompone il testo, e lo scrive
    solo se e' diverso da quello che c'e' (scrittura atomica: un file provvisorio rinominato, 640). Non ferma mai la
    cronaca: un errore si dice una volta e si riprova al giro dopo."""

    def __init__(self, cr):
        self.cr = cr
        self.indizi_path = os.path.join(cr.sito, 'dati', 'indizi.json')
        self.chiave = None         # cio' da cui dipendeva il testo all'ultima composizione
        self.scritto = None        # i byte del diario sul disco, letti all'avvio o scritti da qui
        self.firma = None          # (inode, misura, data) del file quando lo si e' letto o scritto
        self.letto = False         # il diario che c'era all'avvio e' gia' stato riletto
        self.firma_appunti = False     # la firma degli appunti letti (None: non ci sono; False: mai letti)
        self.occupati = (None, 0)
        self.spoiler, self.spunte = SPOILER_DI_SERIE, ()
        self.firma_indizi, self.indizi, self.indizi_letti = False, {}, False
        self.detti = set()         # i messaggi gia' detti (una volta sola)

    def dimentica(self):
        """Dopo un giro scartato (Cronista.ricomincia()): il testo si ricompone al prossimo giro."""
        self.chiave = None

    def di(self, messaggio):
        if messaggio not in self.detti:
            self.detti.add(messaggio)
            print('cronista: %s' % messaggio, file=sys.stderr)

    def giro(self):
        try:
            self.aggiorna()
        except sqlite3.OperationalError as e:
            if 'locked' in str(e) or 'busy' in str(e):
                self.di('diario in gioco: cronaca occupata, si riprova al prossimo giro')
            else:
                self.di('diario in gioco non aggiornato per ora (%s: %s)' % (type(e).__name__, e))
        except Exception as e:     # il diario in gioco non ferma la cronaca: si riprova al giro dopo
            self.di('diario in gioco non aggiornato per ora (%s: %s)' % (type(e).__name__, e))

    def aggiorna(self):
        pid = self.partita()
        if pid is None:
            return                 # nessuna partita ancora: niente diario
        self.leggi_appunti()
        self.leggi_indizi()
        # a ogni giro solo l'ultima riga del diario della partita (l'indice partita, id) e il suo nome: i passi della
        # partita corrente il cronista li tiene in memoria (self.fatti, come valuta_catalogo(): nessuna lettura di passi
        # e traguardi per giro); quelli di un'altra partita (prima del primo stato) cambiano solo con una richiesta del
        # sito (nuova, unisci, dividi), che la chiave vede da 'eseguite', e si leggono solo per comporre
        avatar, ultimo = self.cr.db.execute('SELECT avatar, (SELECT MAX(id) FROM eventi WHERE partita=?) FROM partite '
                                            'WHERE id=?', (pid, pid)).fetchone() or (None, None)
        passi = frozenset('%s/%s' % f for f in self.cr.fatti) if pid == self.cr.partita else None
        esclusi = frozenset('%s/%s' % f for f in self.cr.esclusi) if pid == self.cr.partita else None
        # onda 3: le righe annullate da un caricamento (rivedi_annullate()) cambiano senza righe nuove
        chiave = (pid, avatar, ultimo, len(self.cr.eseguite), passi, esclusi, self.cr.annullate_gen, self.firma_appunti,
                  self.spoiler, self.firma_indizi,
                  diario_extra.firma(self.cr, pid, self.spoiler))     # onda 2: voce di oggi, quasi fatti, parole
        firma = self.firma_file()
        if chiave == self.chiave and firma is not None and firma == self.firma:
            return
        if passi is None:
            righe = self.cr.db.execute('SELECT quest, passo, escluso FROM passi WHERE partita=?', (pid,)).fetchall()
            passi = frozenset('%s/%s' % r[:2] for r in righe)
            esclusi = frozenset('%s/%s' % r[:2] for r in righe if r[2])
        dati = self.componi(pid, avatar, passi, esclusi).encode('latin-1')
        if not self.letto:
            self.letto = True
            self.scritto = self.leggi_file()
            self.firma = firma if self.scritto is not None else None
        if dati != self.scritto or firma is None or firma != self.firma:
            self.scrivi(dati)
        self.chiave = chiave

    # ----- che cosa si mostra ----------------------------------------------------------------------------------------
    def partita(self):
        """La partita in corso del cronista (la viva, se nel frattempo e' stata unita in un'altra); prima del primo stato,
        quella giocata piu' di recente, come la mostra il sito. None se non ce n'e'."""
        db = self.cr.db
        pid = self.cr.partita
        if pid is None:
            r = db.execute('SELECT id FROM partite WHERE unita_in IS NULL ORDER BY ultimo DESC, id DESC LIMIT 1').fetchone()
            return r[0] if r else None
        for _ in range(1000):
            r = db.execute('SELECT unita_in FROM partite WHERE id=?', (pid,)).fetchone()
            if r is None:
                return None
            if r[0] is None:
                return pid
            pid = r[0]
        return None

    def gruppo(self, pid):
        """pid e le partite unite in lei, anche a catena: le spunte del sito valgono per tutte (api.php, 'spunte')."""
        unite = list(self.cr.db.execute('SELECT id, unita_in FROM partite WHERE unita_in IS NOT NULL'))
        gruppo, cresce = {pid}, True
        while cresce:
            cresce = False
            for a, b in unite:
                if b in gruppo and a not in gruppo:
                    gruppo.add(a)
                    cresce = True
        return gruppo

    def cronaca(self, pid):
        """Le ultime RIGHE_CRONACA righe significative della partita, dalla piu' vecchia: [(gioco, testo)]. Onda 3: senza
        le righe annullate da un caricamento (annullata = 1: la pergamena non sa scriverle in grigio); la riga 'ramo'
        («Tornate al salvataggio delle 9:04…») dice che cosa e' successo."""
        segni = ','.join('?' * len(NON_NEL_DIARIO))
        righe = self.cr.db.execute(
            'SELECT gioco, testo FROM eventi WHERE partita=? AND tipo NOT IN (%s) AND instr(testo, ?) = 0 AND annullata=0 '
            'ORDER BY id DESC LIMIT ?' % segni, (pid,) + NON_NEL_DIARIO + (GIA.strip(), RIGHE_CRONACA)).fetchall()
        return righe[::-1]

    def indizio(self, chiave):
        """L'indizio di livello 1 (il vago) di un passo, da dati/indizi.json come lo legge il sito; None se non c'e'."""
        x = self.indizi.get(chiave)
        testi = x.get('indizi') if isinstance(x, dict) else None
        if isinstance(testi, list) and testi and isinstance(testi[0], str) and testi[0].strip():
            return testi[0].strip()
        return None

    def missioni(self, pid, passi, esclusi=frozenset()):
        """Le missioni aperte con il loro prossimo passo, come «Cosa fare adesso» del sito (missioniAperte() di
        diario.js): fatti i passi del cronista e le spunte del sito; aperte quelle cominciate e non compiute, piu' la prima
        missione principale, aperta dall'inizio. Onda 3: cominciata vuol dire con almeno un passo fatto che non e' solo
        escluso (esclusi: i passi «per un'altra strada», 'missione/passo'): una missione con soli passi esclusi non e'
        aperta (codice-onda2.md, rilievo 1). ([(missione, passo, fatti, tutti)], quante non ancora cominciate)."""
        gruppo = self.gruppo(pid)
        spuntati = {k for p, k in self.spunte if p in gruppo}
        fatti = set(passi) | spuntati
        veri = (set(passi) - set(esclusi)) | spuntati
        catalogo = [q for q in self.cr.catalogo.get('quest', []) if isinstance(q, dict) and isinstance(q.get('passi'), list)
                    and q['passi'] and all(isinstance(p, dict) for p in q['passi'])]
        catalogo.sort(key=ordine_missione)
        prima = next((q for q in catalogo if q.get('tipo') == 'principale'), None)
        aperte, nuove = [], 0
        for q in catalogo:
            fatto = [('%s/%s' % (q.get('id'), p.get('id'))) in fatti for p in q['passi']]
            if all(fatto):
                continue           # compiuta
            prossimo = q['passi'][fatto.index(False)]
            if any(('%s/%s' % (q.get('id'), p.get('id'))) in veri for p in q['passi']) or q is prima:
                aperte.append((q, prossimo, sum(fatto), len(fatto)))
            else:
                nuove += 1
        return aperte, nuove

    def componi(self, pid, avatar, passi, esclusi=frozenset()):
        """Il testo del diario (TELEMETRIA.md §9): righe di al piu' LARGHEZZA_DIARIO caratteri, con \\n in fondo."""
        righe = []

        def paragrafo(testo):
            righe.extend(a_capo(tronca_voce(per_pergamena(testo))))

        paragrafo('Diario di %s' % avatar if isinstance(avatar, str) and per_pergamena(avatar) else 'Diario di viaggio')
        # onda 2 (diario_extra.py): la voce di taverna di oggi e i traguardi quasi fatti, prima della cronaca
        for titolo, testi in diario_extra.in_cima(self.cr, pid, self.spoiler):
            righe += ['', titolo]
            for t in testi:
                paragrafo(t)
        # onda 4 (storia.py): i capitoli della storia gia' chiusi, coi loro titoli; di quelli che restano solo quanti sono,
        # e a «Nessuno» nemmeno quello
        capitoli = storia.capitoli_chiusi(self.cr, pid)
        if self.cr.capitoli.capitoli:
            righe += ['', 'STORIA']
            for n, c in enumerate(capitoli, 1):
                paragrafo('%s. %s' % (storia.romano(n), self.cr.capitoli.per_id[c]['titolo']))
            restano = len(self.cr.capitoli.capitoli) - len(capitoli)
            if restano:
                paragrafo('Il resto è ancora da scrivere.' if capitoli and self.spoiler == 0 else
                          'La storia è ancora tutta da scrivere.' if self.spoiler == 0 else
                          'Un capitolo è ancora da scrivere.' if restano == 1 else
                          '%d capitoli sono ancora da scrivere.' % restano)
        righe += ['', 'CRONACA']
        cronaca = self.cronaca(pid)
        if not cronaca:
            paragrafo('Nessuna riga ancora.')
        giorno = None
        for gioco, testo in cronaca:
            data, ora = giorno_e_ora(gioco)
            if data and data != giorno:
                righe.extend(a_capo(per_pergamena(data)))
                giorno = data
            testo = tronca_voce(per_pergamena(testo))
            righe.extend(a_capo('%s %s' % (ora, testo) if ora else testo))
        righe += ['', 'MISSIONI APERTE']
        livello = self.spoiler
        if livello == 0:
            paragrafo('Con lo spoiler «Nessuno» il diario non dice dove andare né chi cercare.')
        aperte, nuove = self.missioni(pid, passi, esclusi)
        note = diario_extra.NoteMissioni(self.cr, pid, livello, self.indizi)   # onda 2: missioni ferme, parole mai chieste
        if not aperte:
            paragrafo('Nessuna missione aperta: le avete compiute tutte.' if self.cr.catalogo.get('quest') else
                      'Il catalogo delle missioni è in preparazione.')
        for q, passo, fatti, tutti in aperte:
            if righe[-1] != 'MISSIONI APERTE':
                righe.append('')       # una riga vuota fra una missione e l'altra
            paragrafo(q.get('titolo') if isinstance(q.get('titolo'), str) else str(q.get('id')))
            righe.append(('(%d %s su %d)' % (fatti, 'passo' if fatti == 1 else 'passi', tutti)) if fatti else
                         '(da cominciare)')
            for t in note.ferma(q, fatti):
                paragrafo(t)
            # onda 3 (contenuti.md, rilievo 3): non il testo del passo, al passato («Hai parlato con…»), ma che cosa
            # fare, all'imperativo e al voi, dal campo 'da_fare' del catalogo; senza, la riga non c'e'
            da_fare = passo.get('da_fare')
            if livello == 2 and isinstance(da_fare, str) and da_fare.strip():
                paragrafo('Che cosa fare: %s' % da_fare.strip())
            if livello >= 1:
                indizio = (self.indizio('%s/%s' % (q.get('id'), passo.get('id'))) or
                           'Per questo passo il diario non ha ancora un indizio.')
                paragrafo('Indizio: ' + indizio if livello == 2 else indizio)
            for t in note.persone(q, passo):
                paragrafo(t)
        if livello == 2 and nuove:
            righe.append('')
            paragrafo('Un\'altra missione non ancora cominciata.' if nuove == 1 else
                      'Altre %d missioni non ancora cominciate.' % nuove)
        if livello >= 1 and aperte and not self.indizi_letti:
            righe.append('')
            paragrafo('Gli indizi non si sono potuti leggere.')
        if len(righe) > MAX_RIGHE_DIARIO:
            righe = righe[:MAX_RIGHE_DIARIO - 1] + ['...']
        return '\n'.join(righe) + '\n'

    # ----- da dove lo prende ------------------------------------------------------------------------------------------
    def leggi_appunti(self):
        """Livello di spoiler e spunte dagli appunti del sito, riletti solo quando il file cambia (come le richieste:
        Cronista.leggi_appunti(), senza fidarsi). Senza file valgono quelli di serie; illeggibili o occupati, restano
        quelli di prima (occupati, si riprova dopo RIPROVA_OCCUPATI secondi)."""
        firma = self.cr.firma_di_appunti()
        if firma == self.firma_appunti:
            return
        if firma is None:
            self.spoiler, self.spunte, self.firma_appunti = SPOILER_DI_SERIE, (), None
            return
        if firma == self.occupati[0] and time.monotonic() < self.occupati[1]:
            return
        try:
            letti = self.cr.leggi_appunti(impostazioni_e_spunte)
        except AppuntiOccupati:
            self.occupati = (firma, time.monotonic() + RIPROVA_OCCUPATI)
            return
        except AppuntiIlleggibili as e:
            self.di('appunti del sito illeggibili per il diario in gioco (%s): restano il livello di spoiler e le '
                    'spunte di prima' % e)
            self.firma_appunti = firma
            return
        if letti is None:          # il file e' sparito fra la firma e la lettura
            self.spoiler, self.spunte, self.firma_appunti = SPOILER_DI_SERIE, (), None
            return
        self.spoiler, self.spunte, difetti = letti
        for d in difetti:
            self.di('appunti del sito per il diario in gioco: %s (vale come vuota)' % d)
        self.firma_appunti = firma

    def leggi_indizi(self):
        """dati/indizi.json, riletto quando cambia; se manca o non si legge, nessun indizio."""
        try:
            st = os.stat(self.indizi_path)
            firma = (st.st_ino, st.st_size, st.st_mtime_ns)
        except OSError:
            firma = None
        if firma == self.firma_indizi:
            return
        self.firma_indizi, self.indizi, self.indizi_letti = firma, {}, False
        if firma is None:
            return
        try:
            if st.st_size > MAX_INDIZI:
                raise ValueError('supera %d MB' % (MAX_INDIZI >> 20))
            with open(self.indizi_path, 'rb') as f:
                dati = json.loads(f.read(MAX_INDIZI + 1).decode('utf-8'))
            if not isinstance(dati, dict):
                raise ValueError('non e\' un oggetto')
            self.indizi, self.indizi_letti = dati, True
        except Exception as e:
            self.di('dati/indizi.json illeggibile per il diario in gioco (%s)' % e)

    # ----- il file ----------------------------------------------------------------------------------------------------
    def firma_file(self):
        """(inode, misura, data) del diario sul disco, senza seguire link; None se non c'e' o non e' un file regolare."""
        try:
            st = os.lstat(os.path.join(self.cr.privato, DIARIO_GIOCO))
        except OSError:
            return None
        return (st.st_ino, st.st_size, st.st_mtime_ns) if stat.S_ISREG(st.st_mode) else None

    def leggi_file(self):
        """I byte del diario che c'e' gia' (di un cronista di prima), per non riscriverlo uguale; None se non c'e', non
        e' un file regolare o e' troppo grande."""
        try:
            fd = os.open(os.path.join(self.cr.privato, DIARIO_GIOCO), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK |
                         os.O_CLOEXEC)
        except OSError:
            return None
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_DIARIO:
                return None
            with os.fdopen(os.dup(fd), 'rb') as f:
                return f.read(MAX_DIARIO + 1)
        except OSError:
            return None
        finally:
            os.close(fd)

    def scrivi(self, dati):
        """Scrittura atomica: un file provvisorio di questo processo (O_EXCL, senza seguire link, 640) rinominato sul
        diario, nella stessa cartella. Chi legge trova sempre il file intero, il vecchio o il nuovo."""
        dfd = os.open(self.cr.privato, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            tmp = '.%s.%d.tmp' % (DIARIO_GIOCO, os.getpid())
            try:
                os.unlink(tmp, dir_fd=dfd)     # avanzo di un processo morto con lo stesso PID
            except FileNotFoundError:
                pass
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o640, dir_fd=dfd)
            try:
                with os.fdopen(fd, 'wb') as f:
                    os.fchmod(f.fileno(), 0o640)   # 640 qualunque sia l'umask di chi ha lanciato il cronista
                    f.write(dati)
                os.rename(tmp, DIARIO_GIOCO, src_dir_fd=dfd, dst_dir_fd=dfd)
            except BaseException:
                try:
                    os.unlink(tmp, dir_fd=dfd)
                except OSError:
                    pass
                raise
            st = os.stat(DIARIO_GIOCO, dir_fd=dfd, follow_symlinks=False)
        finally:
            os.close(dfd)
        self.scritto, self.firma = dati, (st.st_ino, st.st_size, st.st_mtime_ns)


# ----- il canto al bivacco (F6.7, D29 a, D30 a; il formato, che il motore legge, in studio/TELEMETRIA.md §10) ---------
# Il cronista compone la strofa, il motore la canta (PROGETTO_F6.md §3.6; f6/motore.md §2). La strofa sta in
# privato/canto_bivacco.txt, accanto al diario in gioco e con le sue regole di scrittura e di codifica (§9.2-9.3)
CANTO_BIVACCO = 'canto_bivacco.txt'
FINESTRA_CANTO = 24 * 60     # minuti di gioco: le imprese delle ultime 24 ore di gioco dall'ultimo canto (D30 a)
MAX_IMPRESE = 2              # imprese al piu' in una strofa (D30 a)
MAX_RIGHE_CANTO = 8          # righe al piu' della strofa: la pergamena ne ha 10, con «Iolo canta:» e la guardia
MAX_VERSIONI_CANTO = 4       # strofe composte ricordate: il motore puo' aver letto quella appena sostituita
MAX_RIGHE_FINESTRA = 500     # righe di diario lette al piu' per comporre (le ultime della partita dopo l'ultimo canto)
MAX_MODELLI_RECENTI = 8      # modelli cantati di recente, che si evitano finche' ce n'e' un altro
MAX_CANTATE = 2000           # chiavi delle imprese gia' cantate ricordate (le piu' recenti)
MAX_CANTO = 4096             # byte al piu' del file sul disco che si rilegge (per non riscriverlo uguale)
QUARTO_D_ORA = 15            # la finestra delle imprese si ricontrolla quando il tempo di gioco passa un quarto d'ora
# i musicisti che possono stare nella compagnia, tutti con la figura del musicista (f6/motore.md §2.1): canta Iolo se
# c'e', se no il primo degli altri nell'ordine della compagnia (al bivacco nessuno e' a cavallo: Party::can_rest())
IOLO, MUSICISTI = 4, (4, 66, 113)
# i soggetti di un'impresa che valgono anche fra un canto e l'altro: un oggetto, un passo di missione, un luogo cantati
# una volta non tornano in un'altra forma (la runa, e poi il passo della missione che la chiede). Quelli dei personaggi
# ('png:') valgono solo dentro la stessa strofa: Lord British torna in molte imprese diverse
SOGGETTI_DUREVOLI = ('obj:', 'passo:', 'luogo:', 'traguardo:')
REAZIONI_CANTATE = ('impresa', 'lingua')     # i tipi di reazione che sono gesta; 'karma' e 'compagnia' no
REAZIONI_TACIUTE = {'R10'}   # la bugia ad Ariana: le colpe si tacciono come le sconfitte
# i traguardi del giocatore piu' che dell'Avatar (ore giocate, tre del mattino...): quelli di carriera, e quelli sui
# contatori del diario (del_diario(): sessioni, caricamenti, tempo giocato, come «Il ritorno»)
CATEGORIE_TACIUTE = {'carriera'}
CATEGORIE_MINORI = {'curiosita', 'vita', 'economia'}
# i traguardi delle sconfitte, che si tacciono come le righe di morte: il karma basso ('karma_max'), le morti, le
# cadute, il karma perso, le resurrezioni (sconfitta() guarda la condizione, fuori dai 'non')
STAT_SCONFITTE = {'morti', 'karma_calo_max', 'karma_perso', 'compagni_caduti', 'resurrezioni'}
CONTEGGI_SCONFITTE = {'cadute', 'resurrezioni', 'morti'}
SPECIE_TACIUTE = {362, 363}  # i gargoyle: Ultima VI insegna che non sono mostri, e il bardo non ne fa vanto
SPECIE_FEMMINILI = {'formica gigante', 'lumaca acida', 'idra', 'melma', 'mucca', 'pecora', 'guardia', 'donna'}
TEMIBILE = 25                # esperienza (bestiario.json) da cui un nemico solo merita il canto
PUNTO_DEL_LUOGO = 3          # caselle: una condizione 'luogo' cosi' vicina al centro di un luogo parla di quel luogo
#                              (il raggio di serie delle condizioni 'luogo', Cronista.vero())
NUMERI_IT = ('zero', 'uno', 'due', 'tre', 'quattro', 'cinque', 'sei', 'sette', 'otto', 'nove', 'dieci', 'undici',
             'dodici', 'tredici', 'quattordici', 'quindici', 'sedici', 'diciassette', 'diciotto', 'diciannove', 'venti')
# gli oggetti chiave col loro articolo (i nomi sono quelli di nomi_oggetti.json): le rune, il Codex, le lenti e il cubo
# valgono di piu', il libro di magia e l'amuleto meno (li si ha quasi dall'inizio)
OGGETTI_CANTO = dict([(o, ('la', 85)) for o in range(242, 250)] + [(o, ('un', 50)) for o in range(400, 409)] +
                     [(57, ('il', 40)), (59, ('il', 85)), (62, ('il', 85)), (73, ('una', 70)), (74, ("l'", 40)),
                      (87, ('la', 70)), (394, ('la', 85)), (396, ('la', 85))])
# importanza dei tipi d'impresa (la regola 3 di f6/motore.md §2.5); a parita', la piu' recente
PRIORITA_CANTO = {'finale': 100, 'capitolo': 95, 'missione': 80, 'oggetto': 70, 'gargoyle': 75, 'luogo': 55, 'traguardo': 65,
                  'reazione': 60, 'compagnia': 55, 'portale': 50, 'battaglia': 45, 'karma': 45, 'crescita': 40,
                  'discesa': 35, 'incontro': 30, 'veicolo': 20}      # 'capitolo': un capitolo della storia (onda 4)
# I modelli: testo nostro, non di Origin (PROGETTO_F6.md §3.6). Ogni modello e' un distico: il primo verso col posto
# per il nome (che puo' andare a capo), il secondo fisso, di al piu' LARGHEZZA_DIARIO caratteri, con la sua rima. Due
# imprese fanno una quartina con la rima al secondo e al quarto verso (ABCB, come le ballate); un'impresa sola un
# distico e un ritornello che rima col secondo verso. Le regole del glossario: «voi» e nessun aggettivo ne' participio
# che fissi il genere dell'Avatar (si dice «l'Avatar», la compagnia, «noi»); i nomi non si accorciano (si spezza il
# verso, non il nome); niente È maiuscola. Le chiuse di una stessa rima finiscono con parole diverse da un tipo
# all'altro (vento, momento, spavento, ardimento; valore, vigore), cosi' due tipi che hanno in comune una rima fanno
# davvero una quartina che rima, mai con la stessa parola (collaudo del 14/10/2026). I posti: {nome} {arrivo}
# {accoglie} {titolo} {oggetto} {nemici} {cadono} {livello} {mezzo}
MODELLI_CANTO = {
    'luogo': (('L1', 'Ecco {nome}!', 'Ride ogni cuore.', 'ore'),
              ('L2', '{arrivo} si arriva:', 'in compagnia!', 'ia'),
              ('L3', 'Il passo ci porta {arrivo}', 'cuore contento.', 'ento'),
              ('L4', 'Si va {arrivo}:', 'lunga camminata!', 'ata'),
              ('L5', '{nome} ci {accoglie}', 'e su, avanti!', 'anti')),
    'missione': (('M1', 'Per "{titolo}"', 'un passo avanti!', 'anti'),
                 ('M2', 'Di "{titolo}"', 'canto il valore.', 'ore'),
                 ('M3', '"{titolo}":', 'si apre la via.', 'ia'),
                 ('M4', '"{titolo}",', 'gran giornata!', 'ata')),
    'capitolo': (('CA1', 'Si chiude "{titolo}"', 'fra mille canti!', 'anti'),
                 ('CA2', 'Cantiamo "{titolo}"', 'con gran fervore!', 'ore'),
                 ('CA3', 'Arriva "{titolo}"', 'a compimento!', 'ento'),
                 ('CA4', '"{titolo}" è storia,', 'è già poesia!', 'ia')),
    'traguardo': (('T1', 'Per "{titolo}"', 'su il bicchiere!', 'ere'),
                  ('T2', '"{titolo}":', 'lode al valore!', 'ore'),
                  ('T3', 'Ecco "{titolo}"', 'per tutti quanti!', 'anti'),
                  ('T4', 'Si canta "{titolo}"', 'con gran piacere!', 'ere')),
    'oggetto': (('O1', "All'Avatar ora sorride {oggetto}", 'e batte il cuore.', 'ore'),
                ('O2', 'Ecco {oggetto}:', 'che gran magia!', 'ia'),
                ('O3', 'Brilla {oggetto}', 'come argento.', 'ento'),
                ('O4', 'Con {oggetto}', 'si va avanti!', 'anti')),
    'reazione': (('R1', 'Di noi parla {nome}', 'con tanto calore.', 'ore'),
                 ('R2', '{nome} ci saluta:', 'bella giornata!', 'ata'),
                 ('R3', 'Lo sa anche {nome}:', 'lo dice il vento.', 'ento'),
                 ('R4', 'Anche {nome} lo sa:', 'e così sia!', 'ia')),
    'battaglia': (('B1', 'Contro {nemici}', 'vince il valore!', 'ore'),
                  ('B2', '{cadono} {nemici}:', 'e via, avanti!', 'anti'),
                  ('B3', 'Di {nemici}', 'rimane il vento.', 'ento'),
                  ('B4', 'Con {nemici}', 'ardua giornata!', 'ata'),
                  ('B5', '{cadono} {nemici}', 'che gran follia!', 'ia'),
                  ('B6', 'Le spade su {nemici}', 'e forte il cuore!', 'ore')),
    'portale': (('P1', 'Dentro il portale', 'che gran magia!', 'ia'),
                ('P2', 'Porta di luce,', 'in un momento!', 'ento'),
                ('P3', 'Un passo nel portale', 'e oltre, avanti!', 'anti')),
    'compagnia': (('C1', "Con noi c'è {nome}:", 'bella brigata!', 'ata'),
                  ('C2', '{nome} è dei nostri:', 'che compagnia!', 'ia'),
                  ('C3', 'Un posto al fuoco per {nome}', 'e più calore!', 'ore')),
    'crescita': (('K1', '{nome} sale di grado:', 'cresce il vigore!', 'ore'),
                 ('K2', 'Livello {livello} per {nome}:', 'che passo avanti!', 'anti'),
                 ('K3', '{nome} si fa più forte', 'con ardimento.', 'ento')),
    'discesa': (('D1', 'Giù nel buio', 'senza spavento!', 'ento'),
                ('D2', 'Giù nelle segrete', 'ma che allegria!', 'ia'),
                ('D3', 'Sotto la terra', 'ci si fa avanti!', 'anti')),
    'karma': (('KA1', 'Cresce la virtù', 'e lo splendore.', 'ore'),
              ('KA2', 'Splende la virtù:', 'lieta giornata!', 'ata')),
    'gargoyle': (('G1', "L'Avatar ora parla gargoyle", 'che gran sapere!', 'ere'),
                 ('G2', 'La lingua dei gargoyle', 'che bel sapere!', 'ere')),
    'incontro': (('I1', 'Stretta di mano con {nome}', 'che gran piacere!', 'ere'),
                 ('I2', 'Salute a {nome},', 'e cortesia!', 'ia')),
    'finale': (('F1', 'Torna il Codex nel Vortice', 'e pace al cuore.', 'ore'),
               ('F2', 'Il Codex è al sicuro', 'e festa sia!', 'ia')),
    'veicolo': (('V1', 'Si sale {mezzo}:', 'e su, nel vento!', 'ento'),
                ('V2', 'Tutti {mezzo}!', 'che traversata!', 'ata')),
}
# il terzo verso della strofa di un'impresa sola: rima col secondo, con un'altra parola in fondo; comincia con la
# maiuscola, perche' il secondo verso chiude la frase (strofa())
RITORNELLI_CANTO = {
    'ore': ('evviva il valore!', 'e canta il cuore.', 'con grande onore!'),
    'ia': ('festa e allegria!', 'e via, compagnia!'),
    'ata': ('che bella serata!', 'bella cavalcata!'),
    'ento': ('che portento!', 'cuore contento.', 'e canta il vento.'),
    'anti': ('avanti, avanti!', 'viva i viandanti!'),
    'ere': ('e giù a bere!', 'che gran piacere!'),
}
# «al Santuario dell'Onestà» -> «il Santuario dell'Onestà»: il nome con l'articolo, dalla colonna 'arrivo'
# di luoghi.json
PREPOSIZIONI_ARRIVO = (("all'", "l'"), ('allo ', 'lo '), ('alla ', 'la '), ('alle ', 'le '), ('al ', 'il '),
                       ('agli ', 'gli '), ('ai ', 'i '), ("sull'", "l'"), ('sulla ', 'la '), ('sul ', 'il '),
                       ('tra i ', 'i '), ('tra le ', 'le '), ('a casa ', 'la casa '), ('a ', ''))


def ultima_parola(verso):
    """L'ultima parola di un verso, senza segni e in minuscolo: due versi che rimano non finiscono con la stessa."""
    parole = re.findall(r"[a-zàèéìòù]+", verso.lower())
    return parole[-1] if parole else ''


def maiuscola(testo):
    """La prima lettera in maiuscolo (dopo virgolette e apostrofi), il resto com'e'."""
    for i, ch in enumerate(testo):
        if ch.isalpha():
            return testo[:i] + ch.upper() + testo[i + 1:]
    return testo


def numero_it(n):
    return NUMERI_IT[n] if 0 <= n < len(NUMERI_IT) else 'tanti'


def articolo_indeterminativo(nome, femminile):
    if femminile:
        return "un'" if nome[:1].lower() in 'aeiouàèéìòù' else 'una '
    return 'uno ' if re.match(r'^(s[^aeiou]|z|gn|ps|x|y|pn)', nome.lower()) else 'un '


def luogo_cantato(l):
    """(nome con l'articolo, arrivo, plurale) di una voce di luoghi.json, senza le parentesi che distinguono due luoghi
    («Taglialegna (Yew)»): «il Santuario dell'Onestà», «al Santuario dell'Onestà», False."""
    arrivo = re.sub(r'\s*\([^)]*\)', '', str(l.get('arrivo') or 'a ' + str(l.get('nome') or l.get('en')))).strip()
    nome = arrivo
    for prep, art in PREPOSIZIONI_ARRIVO:
        if arrivo.startswith(prep):
            nome = art + arrivo[len(prep):]
            break
    return nome, arrivo, nome.startswith(('i ', 'gli ', 'le '))


def cantore_di(s):
    """Il musicista della compagnia che canta: Iolo se c'e', se no il primo di MUSICISTI nell'ordine della compagnia.
    (numero, nome) o (None, None)."""
    membri = [m for m in (s or {}).get('compagnia') or [] if isinstance(m, dict) and intero(m.get('n')) in MUSICISTI]
    m = next((m for m in membri if m['n'] == IOLO), membri[0] if membri else None)
    return (m['n'], m.get('nome')) if m else (None, None)


def soggetti_della_condizione(c, fuori=None, luogo=None, insieme=False):
    """Di che cosa parla una condizione del catalogo (passi e traguardi), per non cantare due volte la stessa impresa:
    'png:N' (flag e compagnia di un personaggio), 'obj:N' (un oggetto solo: 'oggetto', o un elenco di un oggetto),
    'gargoyle', 'stat:nome'; 'luogo:EN' (una condizione 'luogo' che e' un luogo di luoghi.json: luogo(x, y, z, r) da'
    il suo 'en' o None; «Il relitto» e' l'arrivo al Relitto), 'livello:N' (il livello z e il contatore livelli_N: «Nel
    buio» e' la prima discesa), 'grado:N' (il livello dei personaggi: livello_max e livello_personaggio di chiunque,
    «Fama crescente»), 'grado:NPC:N' (livello_personaggio di un personaggio), 'veicolo:OBJ' («Capitano» e' la nave).
    Cio' che sta sotto un 'non' non conta; gli elenchi di piu' oggetti (le otto rune) nemmeno: «La prima runa» non e' la
    Runa dell'Onore. Un luogo dentro una 'tutte' con altre parti (insieme) nemmeno: il luogo vale fra un canto e l'altro
    (SOGGETTI_DUREVOLI), e «L'ambasciatore» (un gargoyle nella compagnia al castello) o Sherry portata a Jhelom non sono
    l'arrivo li'."""
    fuori = set() if fuori is None else fuori
    if isinstance(c, list):
        for x in c:
            soggetti_della_condizione(x, fuori, luogo, insieme)
    elif isinstance(c, dict) and c.get('tipo') != 'non':
        t = c.get('tipo')
        if t in ('flag', 'compagnia', 'chiesto', 'detto') and intero(c.get('npc')) is not None:
            fuori.add('png:%d' % c['npc'])
        elif t in ('oggetto', 'posseduti', 'oggetti'):
            o = c.get('obj')
            o = o[0] if isinstance(o, list) and len(o) == 1 else o
            if intero(o) is not None:
                fuori.add('obj:%d' % o)
        elif t == 'gargoyle':
            fuori.add('gargoyle')
        elif t == 'passo' and isinstance(c.get('id'), str) and not c.get('escluso'):
            fuori.add('passo:' + c['id'])
        elif t == 'stat' and isinstance(c.get('nome'), str):
            fuori.add('stat:' + c['nome'])
            mm = re.match(r'^livelli_(\d)$', c['nome'])
            if mm:
                fuori.add('livello:' + mm.group(1))
            elif c['nome'] == 'livello_max' and intero(c.get('min')) is not None:
                fuori.add('grado:%d' % c['min'])
        elif t == 'livello' and intero(c.get('z')) is not None:
            fuori.add('livello:%d' % c['z'])
        elif t == 'livello_personaggio' and intero(c.get('min')) is not None:
            npc = intero(c.get('npc'))
            fuori.add('grado:%d:%d' % (npc, c['min']) if npc is not None else 'grado:%d' % c['min'])
        elif t == 'veicolo' and intero(c.get('obj')) is not None:
            fuori.add('veicolo:%d' % c['obj'])
        elif t == 'luogo' and luogo and not insieme and all(intero(c.get(k)) is not None for k in ('x', 'y', 'z')):
            en = luogo(c['x'], c['y'], c['z'], intero(c.get('r')))
            if en:
                fuori.add('luogo:' + en)
        parti = c.get('di') if t == 'tutte' and isinstance(c.get('di'), list) else None
        dentro = insieme or bool(parti and sum(1 for x in parti if isinstance(x, dict) and x.get('tipo') != 'non') > 1)
        for k in ('di', 'condizione'):
            if k in c:
                soggetti_della_condizione(c[k], fuori, luogo, dentro)
    return fuori


def sconfitta(c):
    """La condizione di un traguardo parla di una sconfitta o di una colpa (STAT_SCONFITTE, CONTEGGI_SCONFITTE, il karma
    sotto una soglia), fuori da un 'non': «Non è che un sonno», «Sulla via dell'ombra», «Mai più»."""
    if isinstance(c, list):
        return any(sconfitta(x) for x in c)
    if not isinstance(c, dict) or c.get('tipo') == 'non':
        return False
    t = c.get('tipo')
    if t == 'karma_max' or (t == 'stat' and c.get('nome') in STAT_SCONFITTE) \
            or (t == 'conteggio' and c.get('metrica') in CONTEGGI_SCONFITTE):
        return True
    return any(sconfitta(c[k]) for k in ('di', 'condizione') if k in c)


def contenuto_canto(n, gm, righe):
    """I byte del file (TELEMETRIA.md §10.3): la testata e le righe della strofa, ISO-8859-1, \\n dopo ogni riga."""
    return ('\n'.join(['CANTO %d %d' % (n, gm)] + list(righe)) + '\n').encode('latin-1')


class CantoBivacco:
    """Il canto al bivacco (PROGETTO_F6.md §3.6, D29 a, D30 a): il cronista sceglie le imprese da cantare, compone la
    strofa e la scrive in privato/canto_bivacco.txt per la ScummVM di scummvm-it, che la fa cantare al bardo della
    compagnia prima del sonno; quando il bivacco c'e' stato la scrive nella Cronaca (riga 'canto'), anche per chi
    gioca senza la comodita' del canto. Il formato e il contratto col motore sono in studio/TELEMETRIA.md §10.
    Le imprese sono le righe di diario della partita dopo l'ultima riga 'canto' (al piu' le ultime
    MAX_RIGHE_FINESTRA), delle ultime FINESTRA_CANTO ore di gioco e non piu' avanti dello stato (un caricamento le
    lascia nel futuro), e le battaglie vinte finite dopo quella riga; mai le righe «già compiuto prima del diario»
    (niente spoiler: si canta solo cio' che la Cronaca racconta), mai le sconfitte. Le sceglie imprese(), le compone
    componi().
    La memoria 'canto' della partita tiene le strofe composte e non ancora cantate ('attesa', le ultime
    MAX_VERSIONI_CANTO, ciascuna col suo numero 'n'), quella nel file ('attiva'), l'ultima cantata ('cantata'), le
    chiavi delle imprese gia' cantate ('cantate') e i modelli usati di recente ('modelli'). Il numero viene da un
    contatore di tutto il sito (memoria 'canto_seq' della partita 0): uno nuovo per ogni testo nuovo, cosi' il motore,
    che scrive in vivo.json il numero che ha cantato ('canto'), non si confonde fra due partite.
    A ogni giro, dopo lo stato, giro() guarda se e' cambiato qualcosa da cui la strofa dipende (la partita, la sua
    ultima riga di diario, la sua ultima battaglia, il quarto d'ora di gioco, il cantore, la memoria) o se il file non
    e' piu' quello scritto; solo allora ricompone, e scrive il file (atomico, 640) solo se e' diverso, o lo toglie se
    non c'e' niente da cantare. Il bivacco lo vede confronta(), nella transazione dello stato: al_bivacco()."""

    def __init__(self, cr):
        self.cr = cr
        self.chiave = None
        self.scritto, self.firma, self.letto = None, None, False
        self.detti = set()
        self.bestiario = None

    def dimentica(self):
        self.chiave = None

    def di(self, messaggio):
        if messaggio not in self.detti:
            self.detti.add(messaggio)
            print('cronista: %s' % messaggio, file=sys.stderr)

    def giro(self):
        try:
            self.aggiorna()
        except sqlite3.OperationalError as e:
            self.cr.db.rollback()
            if 'locked' in str(e) or 'busy' in str(e):
                self.di('canto al bivacco: cronaca occupata, si riprova al prossimo giro')
            else:
                self.di('canto al bivacco non aggiornato per ora (%s: %s)' % (type(e).__name__, e))
            self.chiave = None
        except Exception as e:     # il canto non ferma la cronaca: si riprova al giro dopo
            try:
                self.cr.db.rollback()
            except sqlite3.Error:
                pass
            self.di('canto al bivacco non aggiornato per ora (%s: %s)' % (type(e).__name__, e))
            self.chiave = None

    # ----- la memoria ------------------------------------------------------------------------------------------------
    def memoria(self, pid):
        """La memoria 'canto' della partita (una copia da cambiare), con le sue chiavi."""
        v = self.cr.mem.get('canto') if pid == self.cr.partita and self.cr.mem else self.cr.memoria_di(pid, 'canto')
        m = json.loads(json.dumps(v)) if isinstance(v, dict) else {}
        m['attesa'] = [x for x in m.get('attesa') or [] if isinstance(x, dict) and intero(x.get('n'))
                       and isinstance(x.get('righe'), list) and isinstance(x.get('versi'), list)]
        for k in ('cantate', 'modelli'):
            m[k] = [x for x in m.get(k) or [] if isinstance(x, str)]
        m['attiva'], m['cantata'] = intero(m.get('attiva')), intero(m.get('cantata'))
        return m

    def salva(self, pid, m):
        if pid == self.cr.partita and pid is not None:
            self.cr.mem['canto'] = m
        self.cr.scrivi_memoria(pid, {'canto': m})

    # ----- il bivacco (dalla transazione dello stato: confronta()) ---------------------------------------------------
    def al_bivacco(self, s, bivacco):
        """Lo stato s della partita corrente. Se il motore dice di aver cantato una strofa di questa partita non ancora
        scritta ('canto' di vivo.json: ScummVM con la comodita' canto_bardo), o se c'e' stato un bivacco (bivacco: il
        contatore del riposo che riparte, confronta()) con un musicista nella compagnia e una strofa
        in attesa, la strofa va nella Cronaca: riga 'canto', «Al bivacco Iolo canta: «...»», rif il numero del cantore.
        Dopo, la finestra delle imprese riparte da quella riga e il file si ricompone (giro())."""
        if self.cr.partita is None:
            return
        m = self.cr.mem.get('canto')
        if not isinstance(m, dict) or not m.get('attesa'):
            return
        m = self.memoria(self.cr.partita)
        cantato = intero(s.get('canto'))
        strofa, chi = None, None
        if cantato and cantato > 0 and cantato != m['cantata']:
            strofa = next((x for x in m['attesa'] if x['n'] == cantato), None)
            if strofa:
                chi = intero(s.get('cantore'))
                if chi is None or chi <= 0 or chi > 255:
                    chi = cantore_di(s)[0]
        if strofa is None and bivacco and m['attiva']:
            chi = cantore_di(s)[0]
            if chi is not None:
                strofa = next((x for x in m['attesa'] if x['n'] == m['attiva']), None)
        if strofa is None:
            return
        nome = next((x.get('nome') for x in s.get('compagnia') or [] if isinstance(x, dict) and x.get('n') == chi
                     and isinstance(x.get('nome'), str) and x['nome'].strip()), None) \
            or (self.cr.nome_png(chi) if chi else 'Il bardo')
        self.cr.evento(s, 'canto', 'Al bivacco %s canta: «%s»' % (nome, ' / '.join(strofa['versi'])),
                       str(chi) if chi else None)
        m['cantata'], m['attiva'], m['attesa'] = strofa['n'], None, []
        nuove = [c for c in (strofa.get('chiavi') or []) + (strofa.get('soggetti') or []) if isinstance(c, str)]
        m['cantate'] = list(dict.fromkeys([c for c in m['cantate'] if c not in nuove] + nuove))[-MAX_CANTATE:]
        m['modelli'] = (m['modelli'] + [x for x in strofa.get('modelli') or []
                                        if isinstance(x, str)])[-MAX_MODELLI_RECENTI:]
        self.cr.mem['canto'] = m
        self.chiave = None

    # ----- a ogni giro ------------------------------------------------------------------------------------------------
    def aggiorna(self):
        cr = self.cr
        pid = cr.diario.partita()
        if pid is None:
            return
        prec = cr.prec if pid == cr.partita else cr.memoria_di(pid, 'prec')
        ora = minuti_di_gioco(prec) if isinstance(prec, dict) else 0
        if not ora:
            return                 # nessuno stato della partita: nessuna strofa (il file che c'e' resta)
        ultimo = cr.db.execute('SELECT MAX(id) FROM eventi WHERE partita=?', (pid,)).fetchone()[0]
        batt = cr.db.execute('SELECT id, esito FROM battaglie WHERE partita=? ORDER BY id DESC LIMIT 1',
                             (pid,)).fetchone()
        cantore = cantore_di(prec)[0]
        m = self.memoria(pid)
        chiave = (pid, ultimo, batt, ora // QUARTO_D_ORA, cantore, scrivi_json(m), len(cr.eseguite))
        firma = self.firma_file()
        if chiave == self.chiave and firma == self.firma:
            return
        imprese = self.imprese(pid, ora, cantore, m)
        strofa = self.componi(pid, imprese, m) if imprese else None
        attiva = next((x for x in m['attesa'] if x['n'] == m['attiva']), None) if m['attiva'] else None
        if strofa is None:
            if m['attiva'] is not None:
                m['attiva'] = None
                self.salva(pid, m)
                cr.db.commit()
        elif attiva is None or attiva['chiavi'] != strofa['chiavi'] or attiva['versi'] != strofa['versi']:
            n = (intero(cr.memoria_di(0, 'canto_seq')) or 0) + 1
            if m['cantata'] and n <= m['cantata']:
                n = m['cantata'] + 1
            strofa['n'] = n
            m['attesa'] = (m['attesa'] + [strofa])[-MAX_VERSIONI_CANTO:]
            m['attiva'] = n
            cr.scrivi_memoria(0, {'canto_seq': n})
            self.salva(pid, m)
            cr.db.commit()     # prima la memoria, poi il file: il motore non canta mai un numero che il cronista non sa
            attiva = strofa
        dati = contenuto_canto(attiva['n'], attiva['gm'], attiva['righe']) if strofa is not None else None
        if not self.letto:
            self.letto = True
            self.scritto = self.leggi_file()
            self.firma = firma if self.scritto is not None else None
        if dati is None:
            if firma is not None or self.esiste():
                self.togli()
        elif dati != self.scritto or firma is None or firma != self.firma:
            self.scrivi(dati)
        self.chiave = (pid, ultimo, batt, ora // QUARTO_D_ORA, cantore, scrivi_json(self.memoria(pid)),
                       len(cr.eseguite))

    # ----- le imprese -------------------------------------------------------------------------------------------------
    def imprese(self, pid, ora, cantore, m):
        """Le imprese da cantare, in ordine d'importanza: [{chiave, tipo, prio, gm, ordine, posti, passo}]."""
        cr = self.cr
        r = cr.db.execute("SELECT id, reale FROM eventi WHERE partita=? AND tipo='canto' ORDER BY id DESC LIMIT 1",
                          (pid,)).fetchone()
        dal, reale_dal = (r[0], r[1]) if r else (0, '')
        righe = cr.db.execute('SELECT id, tipo, testo, rif, gioco, x, y, z FROM eventi WHERE partita=? AND id>? AND annullata=0 '
                              'ORDER BY id DESC LIMIT ?', (pid, dal, MAX_RIGHE_FINESTRA)).fetchall()
        cantate = set(m['cantate'])
        fuori = []
        for eid, tipo, testo, rif, gioco, x, y, z in righe:
            if not isinstance(testo, str) or GIA.strip() in testo:
                continue
            gm = minuti_del_gioco(gioco)
            if not gm or gm > ora or ora - gm > FINESTRA_CANTO:
                continue
            imp = self.impresa(tipo, testo, rif, x, y, z, cantore)
            # un capitolo (onda 4) si canta anche se di qualcuno dei suoi passi si e' gia' cantato
            if imp and imp['chiave'] not in cantate and (tipo == storia.TIPO or not cantate.intersection(imp['soggetti'])):
                imp.update(gm=gm, ordine=eid)
                fuori.append(imp)
        fuori += self.battaglie(pid, ora, reale_dal, cantate)
        fuori.sort(key=lambda i: (-i['prio'], -i['gm'], -i['ordine']))
        return fuori

    def impresa(self, tipo, testo, rif, x, y, z, cantore):
        """Una riga di diario come impresa da cantare, o None se non e' una gesta (sessioni, sconfitte, il karma che
        scende, chi lascia la compagnia, le risalite...)."""
        cr = self.cr
        rif = '' if rif is None else str(rif)

        def fatta(genere, chiave, posti=None, prio=0, soggetti=()):
            return {'tipo': genere, 'chiave': chiave, 'prio': PRIORITA_CANTO[genere] + prio, 'posti': posti or {},
                    'soggetti': sorted(set(soggetti))}
        if tipo == 'finale':
            return fatta('finale', 'finale', soggetti=['stat:finale'])
        if tipo == 'quest' and '/' in rif:
            q = next((q for q in cr.catalogo.get('quest', []) if q.get('id') == rif.split('/')[0]), None)
            pa = next((pa for pa in (q or {}).get('passi') or [] if isinstance(pa, dict)
                       and '%s/%s' % (q.get('id'), pa.get('id')) == rif), None)
            # un passo «escluso» (la strada diversa: valuta_catalogo()) non e' una gesta
            if pa and q and isinstance(q.get('titolo'), str) and testo_del_passo(q, pa, testo) == 'escluso_testo':
                return None
            if q and isinstance(q.get('titolo'), str):
                return fatta('missione', 'quest:' + rif, {'titolo': q['titolo']},
                             10 if q.get('tipo') == 'principale' else 0,
                             soggetti_della_condizione((pa or {}).get('condizione'), luogo=self.luogo_della_condizione)
                             | {'passo:' + rif})
            return None
        if tipo == 'traguardo' and rif:
            t = self.traguardi().get(rif)
            if t is None or t.get('categoria') in CATEGORIE_TACIUTE or t.get('carriera') \
                    or not isinstance(t.get('titolo'), str) or sconfitta(t.get('condizione')) \
                    or del_diario(t.get('condizione') or {}):
                return None
            return fatta('traguardo', 'traguardo:' + rif, {'titolo': t['titolo']},
                         -15 if t.get('categoria') in CATEGORIE_MINORI else 0,
                         soggetti_della_condizione(t.get('condizione'), luogo=self.luogo_della_condizione)
                         | {'traguardo:' + rif})
        if tipo == storia.TIPO:
            c = cr.capitoli.per_id.get(storia.capitolo_del_rif(rif))
            return fatta('capitolo', 'capitolo:' + c['id'], {'titolo': c['titolo']},
                         soggetti=self.soggetti_del_capitolo(c)) if c else None
        if tipo == 'oggetto' and rif.isdigit() and int(rif) in OGGETTI_CANTO:
            art, valore = OGGETTI_CANTO[int(rif)]
            nome = cr.nome_oggetto(int(rif))
            return fatta('oggetto', 'oggetto:' + rif, {'oggetto': art + ('' if art.endswith("'") else ' ') + nome},
                         valore - PRIORITA_CANTO['oggetto'], ['obj:' + rif])
        if tipo == 'luogo' and testo.startswith(PRIMA_VOLTA) and rif in cr.per_en:
            l = cr.per_en[rif]
            nome, arrivo, plurale = luogo_cantato(l)
            prio = 20 if str(l.get('nome', '')).startswith('Santuario') else 15 if rif in CITTA else \
                10 if rif in DUNGEON else 0
            return fatta('luogo', 'luogo:' + rif, {'nome': nome, 'arrivo': arrivo,
                                                   'accoglie': 'accolgono' if plurale else 'accoglie'}, prio,
                         ['luogo:' + rif])
        if tipo == 'reazione' and rif:
            r = next((r for r in cr.reazioni if r['id'] == rif), None)
            if r is None or r.get('tipo') not in REAZIONI_CANTATE or rif in REAZIONI_TACIUTE or r['npc'] == cantore:
                return None
            return fatta('reazione', 'reazione:' + rif, {'nome': r.get('nome') or cr.nome_png(r['npc'])},
                         soggetti=['png:%d' % r['npc']] + (['passo:' + r['passo']] if r.get('passo') else []))
        if tipo == 'compagnia' and rif.isdigit() and testo.endswith(' si unisce alla compagnia.'):
            if int(rif) == cantore:
                return None
            return fatta('compagnia', 'compagnia:' + rif, {'nome': testo[:-len(' si unisce alla compagnia.')]},
                         soggetti=['png:' + rif])
        if tipo == 'viaggio' and None not in (x, y, z):
            return fatta('portale', 'portale:%d,%d,%d' % (x, y, z))
        if tipo == 'karma' and testo.startswith(KARMA_SALE):
            return fatta('karma', 'karma:' + testo.split(':')[-1].strip(' .'))
        if tipo == 'livello_personaggio':
            # il bardo non canta di se': i suoi livelli no (come le sue reazioni, il suo arrivo, l'incontro con lui)
            mm = re.match(r'^(.+) sale al livello (\d+)\.$', testo)
            if mm and rif and not (rif.isdigit() and int(rif) == cantore):
                lv = int(mm.group(2))
                return fatta('crescita', 'crescita:%s:%d' % (rif, lv), {'nome': mm.group(1), 'livello': numero_it(lv)},
                             soggetti=['grado:%d' % lv, 'grado:%s:%d' % (rif, lv)])
            return None
        if tipo == 'livello' and testo.startswith(SCENDE) and None not in (x, y, z):
            return fatta('discesa', 'discesa:%d:%d:%d' % (z, x // 32, y // 32), soggetti=['livello:%d' % z])
        if tipo == 'gargoyle':
            return fatta('gargoyle', 'gargoyle', soggetti=['gargoyle'])
        if tipo == 'incontro' and rif.isdigit():
            if int(rif) == cantore:
                return None
            return fatta('incontro', 'incontro:' + rif, {'nome': cr.nome_png(int(rif))}, soggetti=['png:' + rif])
        if tipo == 'veicolo' and testo.startswith(SALE) and testo.endswith('.'):
            mezzo = testo.split(' ', 1)[1][:-1]
            obj = next((o for o, v in VEICOLI.items() if v == mezzo), None)
            # la chiave resta quella delle righe al «tu»: la memoria delle imprese cantate la ricorda cosi'
            return fatta('veicolo', 'veicolo:Sali %s.' % mezzo, {'mezzo': mezzo},
                         soggetti=['veicolo:%d' % obj] if obj else ())
        return None

    def soggetti_del_capitolo(self, c):
        """Di che cosa parla un capitolo della storia: i passi che lo chiudono, cio' di cui parlano le loro condizioni e il suo
        traguardo, perche' la stessa strofa non dica due volte che le otto rune ci sono tutte."""
        fuori = {'traguardo:' + c['traguardo']} if c['traguardo'] else set()
        for n in nodi(c['chiude']):
            if n.get('tipo') == 'missione':
                fuori |= {'passo:%s/%s' % (n['id'], p) for p in self.cr.missioni.get(n['id'], [])}
            elif n.get('tipo') == 'passo':
                quest, passo = n['id'].split('/', 1)
                pa = next((pa for q in self.cr.catalogo.get('quest', []) if q['id'] == quest for pa in q['passi']
                           if pa['id'] == passo), None)
                fuori |= soggetti_della_condizione((pa or {}).get('condizione'), luogo=self.luogo_della_condizione)
                fuori.add('passo:' + n['id'])
        return fuori

    def luogo_della_condizione(self, x, y, z, r):
        """Il luogo di luoghi.json (il suo 'en') di cui parla una condizione 'luogo' del catalogo: quello nel cui disco
        cade il suo punto (Cronista.luogo_vicino(), dove si «arriva»), se il punto e' il luogo stesso, cioe' il suo
        centro e' entro il raggio della condizione (almeno PUNTO_DEL_LUOGO caselle): «Il relitto» (426,934, r 4) e' il
        Relitto, il piedistallo al centro di Trinsic e' Trinsic; «Dietro le sbarre», una cella a venti caselle dal
        centro di Yew, non e' l'arrivo a Yew. None se nessuno."""
        l = self.cr.luogo_vicino({'x': x, 'y': y, 'z': z})
        if l and math.hypot(l['x'] - x, l['y'] - y) <= max(r or 0, PUNTO_DEL_LUOGO):
            return l['en']
        return None

    def traguardi(self):
        """id -> traguardo, di partita e di carriera (quelli che il cronista valuta)."""
        if not hasattr(self, '_traguardi'):
            self._traguardi = {t['id']: dict(t, carriera=False) for t in self.cr.traguardi if isinstance(t, dict)}
            self._traguardi.update({t['id']: dict(t, carriera=True) for t in self.cr.traguardi_carriera
                                    if isinstance(t, dict)})
        return self._traguardi

    def specie(self):
        """obj -> voce di dati/bestiario.json (letto una volta; senza file, nessuna battaglia si canta)."""
        if self.bestiario is None:
            self.bestiario = {}
            try:
                with open(os.path.join(self.cr.sito, 'dati', 'bestiario.json'), encoding='utf-8') as f:
                    for b in json.load(f):
                        if isinstance(b, dict) and intero(b.get('obj')) is not None and isinstance(b.get('nome'), str):
                            self.bestiario[b['obj']] = b
            except (OSError, ValueError, TypeError) as e:
                self.di('dati/bestiario.json illeggibile per il canto (%s): le battaglie non si cantano' % e)
        return self.bestiario

    def battaglie(self, pid, ora, reale_dal, cantate):
        """Le battaglie vinte (tabella battaglie, aggregati.py: del registro, o stimate dove manca) finite dopo
        l'ultimo canto, nella finestra, non abbandonate da un caricamento: un'impresa per battaglia, coi nemici uccisi
        dalla compagnia della specie piu' numerosa. Si tacciono i gargoyle, le persone e gli animali che non attaccano
        (bestiario: 'persona', allineamento neutrale o buono); un nemico solo si canta se e' temibile."""
        fuori = []
        bestie = self.specie()
        for bid, gm, uccisi in self.cr.db.execute(
                "SELECT id, gm_fine, uccisi FROM battaglie WHERE partita=? AND abbandonata=0 AND esito='vittoria' "
                "AND reale_fine>? ORDER BY id DESC LIMIT 50", (pid, reale_dal or '')).fetchall():
            if intero(gm) is None or gm > ora or ora - gm > FINESTRA_CANTO or 'battaglia:%d' % bid in cantate:
                continue
            conta = {}
            for sp, n in (leggi_json(uccisi) or {}).items():
                b = bestie.get(int(sp)) if str(sp).isdigit() else None
                if not b or intero(n) is None or n <= 0 or b['obj'] in SPECIE_TACIUTE or b.get('persona') \
                        or b.get('allineamento') not in ('malvagio', 'caotico'):
                    continue
                conta[b['obj']] = conta.get(b['obj'], 0) + n
            if not conta:
                continue
            tot = sum(conta.values())
            esp = lambda o: intero((bestie[o].get('valori') or {}).get('esperienza')) or 0
            sp = max(conta, key=lambda o: (conta[o], esp(o), -o))
            b, n = bestie[sp], conta[sp]
            if n == 1 and esp(sp) < TEMIBILE and tot < 2:
                continue
            nome, plurale = b['nome'], b.get('nome_plurale') or b['nome']
            if nome == plurale and nome.endswith('i'):            # gli sciami: «insetti», «vermi putridi»
                nemici, cadono = 'un nugolo di ' + plurale, 'Cade'
            elif n == 1:
                nemici, cadono = articolo_indeterminativo(nome, nome in SPECIE_FEMMINILI) + nome, 'Cade'
            else:
                nemici, cadono = numero_it(n) + ' ' + plurale, 'Cadono'
            prio = 17 if esp(sp) >= TEMIBILE else 13 if tot >= 5 else 0
            fuori.append({'tipo': 'battaglia', 'chiave': 'battaglia:%d' % bid,
                          'prio': PRIORITA_CANTO['battaglia'] + prio,
                          'posti': {'nemici': nemici, 'cadono': cadono}, 'soggetti': [], 'gm': gm,
                          'ordine': 1 << 40 | bid})
        return fuori

    # ----- la strofa --------------------------------------------------------------------------------------------------
    def componi(self, pid, imprese, m):
        """Al piu' MAX_IMPRESE imprese, le piu' importanti, di tipi diversi se si puo' e mai la stessa due volte: due
        imprese con un soggetto in comune (la runa e il passo che la chiede, Ariana conosciuta e la promessa ad Ariana)
        sono una sola, e resta la piu' importante; in ordine di tempo. I modelli si scelgono per rotazione dalla chiave
        dell'impresa (sempre la stessa strofa per le stesse imprese), saltando quelli cantati di recente.
        {chiavi, soggetti, modelli, versi, righe, gm}; None se nessun modello va."""
        scelte = []
        for diverse in (True, False):
            for i in imprese:
                if len(scelte) == MAX_IMPRESE:
                    break
                if i in scelte or (diverse and any(x['tipo'] == i['tipo'] for x in scelte)) \
                        or any(set(i['soggetti']) & set(x['soggetti']) for x in scelte):
                    continue
                scelte.append(i)
        while scelte:
            scelte.sort(key=lambda i: (i['gm'], i['ordine']))
            strofa = self.strofa(pid, scelte, m)
            if strofa and len(strofa['righe']) <= MAX_RIGHE_CANTO:
                return strofa
            # troppe righe (nomi lunghi): resta l'impresa piu' importante
            scelte = sorted(scelte, key=lambda i: (-i['prio'], -i['gm'], -i['ordine']))[:len(scelte) - 1]
        return None

    def strofa(self, pid, scelte, m):
        """La strofa di scelte (una o due imprese, in ordine di tempo). Le preferenze, dalla piu' forte: la rima (due
        imprese: la coppia di distici con la stessa rima e un'altra parola in fondo; se nessuna coppia rima, due distici
        che non finiscono con la stessa parola), il nome che va a capo solo fra le parole (sta()), i modelli non cantati
        di recente, l'ordine di rotazione. Dopo un verso che chiude la frase («.», «!», «?») il verso dopo comincia con
        la maiuscola; una parola piu' lunga di una riga si spezza in sillaba (a_capo(sillabe=True))."""
        recenti = set(m['modelli'])

        def giro_di(chiave, lista):
            k = zlib.crc32(('%s|%s' % (pid, chiave)).encode('utf-8')) % len(lista)
            return list(lista[k:]) + list(lista[:k])

        def nuovo(x):
            """Un modello, o una coppia di modelli, non cantato di recente."""
            return not recenti & {y[0] for y in (x if isinstance(x[0], tuple) else (x,))}

        def scegli(lista, *preferenze):
            """Il primo di lista per la preferenza piu' forte che si puo' avere, prima fra i non cantati di recente."""
            for pref in preferenze + (lambda x: True,):
                for fresco in (True, False):
                    for x in lista:
                        if (not fresco or nuovo(x)) and pref(x):
                            return x
            return None

        def sta(modello, impresa):
            """Il primo verso col nome va a capo solo fra le parole: nessuna parola, segni compresi, piu' lunga di una
            riga («"Disinfestazione":» no, «Per "Disinfestazione"» si')."""
            return all(len(p) <= LARGHEZZA_DIARIO for p in per_pergamena(self.riempi(modello[1], impresa)).split())
        lista = giro_di(scelte[0]['chiave'], MODELLI_CANTO[scelte[0]['tipo']])
        if len(scelte) > 1:
            altra = giro_di(scelte[1]['chiave'], MODELLI_CANTO[scelte[1]['tipo']])
            coppie = [(a, b) for a in lista for b in altra if a[0] != b[0] and a[3] == b[3]
                      and ultima_parola(a[2]) != ultima_parola(b[2])]
            coppia = scegli(coppie, lambda x: sta(x[0], scelte[0]) and sta(x[1], scelte[1]))
            if coppia:
                primo, secondo = coppia
            else:
                primo = scegli(lista, lambda x: sta(x, scelte[0]))
                diversa = lambda x: x[0] != primo[0] and ultima_parola(x[2]) != ultima_parola(primo[2])  # noqa: E731
                secondo = scegli(altra, lambda x: diversa(x) and sta(x, scelte[1]), diversa,
                                 lambda x: x[0] != primo[0] and x[2] != primo[2])
            modelli = [primo, secondo]
            versi = [self.riempi(primo[1], scelte[0]), primo[2], self.riempi(secondo[1], scelte[1]), secondo[2]]
        else:
            primo = scegli(lista, lambda x: sta(x, scelte[0]))
            modelli, versi = [primo], [self.riempi(primo[1], scelte[0]), primo[2]]
            fine = ultima_parola(primo[2])
            rit = [x for x in giro_di(scelte[0]['chiave'], RITORNELLI_CANTO[primo[3]]) if ultima_parola(x) != fine]
            if rit:
                versi.append(rit[0])
        for i in range(1, len(versi)):
            if versi[i - 1].rstrip()[-1:] in ('.', '!', '?'):
                versi[i] = maiuscola(versi[i])
        righe = []
        for v in versi:
            righe.extend(a_capo(per_pergamena(v), sillabe=True))
        return {'chiavi': [i['chiave'] for i in scelte],
                'soggetti': sorted({x for i in scelte for x in i['soggetti'] if x.startswith(SOGGETTI_DUREVOLI)}),
                'modelli': [x[0] for x in modelli], 'versi': versi, 'righe': righe, 'gm': max(i['gm'] for i in scelte)}

    @staticmethod
    def riempi(modello, impresa):
        posti = dict(impresa['posti'])
        try:
            return maiuscola(modello.format(**posti))
        except (KeyError, IndexError, ValueError):
            return maiuscola(re.sub(r'\{[a-z]+\}', '', modello).strip())

    # ----- il file ----------------------------------------------------------------------------------------------------
    def percorso(self):
        return os.path.join(self.cr.privato, CANTO_BIVACCO)

    def firma_file(self):
        try:
            st = os.lstat(self.percorso())
        except OSError:
            return None
        return (st.st_ino, st.st_size, st.st_mtime_ns) if stat.S_ISREG(st.st_mode) else None

    def esiste(self):
        return os.path.lexists(self.percorso())

    def leggi_file(self):
        try:
            fd = os.open(self.percorso(), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
        except OSError:
            return None
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_CANTO:
                return None
            with os.fdopen(os.dup(fd), 'rb') as f:
                return f.read(MAX_CANTO + 1)
        except OSError:
            return None
        finally:
            os.close(fd)

    def togli(self):
        """Niente da cantare: il file se ne va (il motore fa come oggi, «suona una melodia»). Un link o un file messo da
        altri si toglie lo stesso (unlink non segue i link); una cartella al posto del file no, e lo si dice."""
        dfd = os.open(self.cr.privato, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            try:
                os.unlink(CANTO_BIVACCO, dir_fd=dfd)
            except FileNotFoundError:
                pass
            except IsADirectoryError:
                self.di('canto al bivacco: %s e\' una cartella, non lo tocco' % self.percorso())
        finally:
            os.close(dfd)
        self.scritto, self.firma = None, None

    def scrivi(self, dati):
        """Scrittura atomica come quella del diario in gioco (DiarioGioco.scrivi()): un provvisorio di questo processo,
        640, rinominato sul file."""
        dfd = os.open(self.cr.privato, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            tmp = '.%s.%d.tmp' % (CANTO_BIVACCO, os.getpid())
            try:
                os.unlink(tmp, dir_fd=dfd)
            except FileNotFoundError:
                pass
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o640, dir_fd=dfd)
            try:
                with os.fdopen(fd, 'wb') as f:
                    os.fchmod(f.fileno(), 0o640)
                    f.write(dati)
                os.rename(tmp, CANTO_BIVACCO, src_dir_fd=dfd, dst_dir_fd=dfd)
            except BaseException:
                try:
                    os.unlink(tmp, dir_fd=dfd)
                except OSError:
                    pass
                raise
            st = os.stat(CANTO_BIVACCO, dir_fd=dfd, follow_symlinks=False)
        finally:
            os.close(dfd)
        self.scritto, self.firma = dati, (st.st_ino, st.st_size, st.st_mtime_ns)


def contatori_dello_stato(s):
    """I contatori cumulativi di uno stato (CONTATORI_MOTORE): {statistica: valore}, solo quelli interi e non negativi."""
    out = {}
    pm = (s or {}).get('passi_mezzo')
    if isinstance(pm, dict):
        for m in MEZZI:
            if intero(pm.get(m)) is not None and pm[m] >= 0:
                out['passi_' + m] = pm[m]
    for k in ('hic', 'secondi_combattimento'):
        v = (s or {}).get(k)
        if intero(v) is not None and v >= 0:
            out[k] = v
    return out


# ----- lo stato letto da vivo.json, ripulito (rilievo 23 dell'audit del 15/12/2026) ------------------------------------
# I campi interi dello stato e dei membri della compagnia: un valore di un altro tipo, o fuori dagli interi a 32 bit,
# si toglie (il cronista legge ogni campo con un valore di serie: s.get('karma', 0) e simili), invece di far cadere
# il giro con un TypeError a ogni stato (una ScummVM diversa, un file scritto a mano)
INTERI_STATO = ('karma', 'caricamenti', 'morti_sessione', 'ritratto', 'riposo', 'quest', 'alcol', 'veicolo', 'ramo',
                'nuova', 'aiuti', 'canto', 'cantore', 'hic', 'secondi_combattimento', 'combattimento', 'solitario',
                'vento', 'dialogo', 'finale', 'gargoyle')
INTERI_MEMBRO = ('n', 'pf', 'pfmax', 'liv', 'esp', 'x', 'y', 'z', 'obj', 'stato')
TESTI_STATO = ('motore', 'data', 'ora', 'sessione', 'flag', 'nome')
LIMITE_INTERO = 1 << 31


def intero_buono(v):
    return intero(v) is not None and -LIMITE_INTERO < v < LIMITE_INTERO


def lista_di_interi(v, lunghezza=None):
    return isinstance(v, list) and (lunghezza is None or len(v) == lunghezza) and all(intero_buono(x) for x in v)


def normalizza_stato(s):
    """Lo stato di vivo.json con i campi del tipo atteso (quelli di un altro tipo si tolgono, o si scartano gli
    elementi che non tornano); None se mancano i campi senza i quali non c'e' uno stato (x, y, z, la compagnia).
    Lavora sul dizionario stesso e lo restituisce. Il booleano vero vale 1 nei campi che sono bandierine."""
    if not isinstance(s, dict):
        return None
    if not all(intero_buono(s.get(k)) for k in ('x', 'y', 'z')) or not 0 <= s['z'] < len(LIVELLI):
        return None
    compagnia = s.get('compagnia')
    if not isinstance(compagnia, list):
        return None
    buoni = []
    for m in compagnia:
        if not isinstance(m, dict) or not intero_buono(m.get('n')):
            continue
        for k in INTERI_MEMBRO:
            if k in m and not intero_buono(m[k]):
                del m[k]
        if 'nome' in m and not isinstance(m['nome'], str):
            del m['nome']
        buoni.append(m)
    if not buoni:
        return None
    s['compagnia'] = buoni
    for k in ('gargoyle', 'finale', 'aiuti', 'nuova', 'combattimento', 'solitario'):
        if isinstance(s.get(k), bool):
            s[k] = int(s[k])
    for k in INTERI_STATO:
        if k in s and not intero_buono(s[k]):
            del s[k]
    for k in TESTI_STATO:
        if k in s and not (isinstance(s[k], str) and len(s[k]) <= (1024 if k == 'flag' else 64)):
            del s[k]
    if 'flag' in s:
        try:
            bytes.fromhex(s['flag'])
        except ValueError:
            del s['flag']
    inv = s.get('inventario')
    if inv is not None:
        s['inventario'] = [o for o in inv if lista_di_interi(o) and len(o) >= 3] if isinstance(inv, list) else None
    if 'pietre' in s and s['pietre'] is not None and not (isinstance(s['pietre'], list) and len(s['pietre']) == 8
                                                         and all(lista_di_interi(q, 3) for q in s['pietre'])):
        del s['pietre']
    for k in ('timer', 'caduti', 'libro'):
        if k in s and s[k] is not None and not lista_di_interi(s[k]):
            del s[k]
    pm = s.get('passi_mezzo')
    if pm is not None and not (isinstance(pm, dict) and all(intero_buono(v) for v in pm.values())):
        del s['passi_mezzo']
    if 'comodita' in s and not isinstance(s['comodita'], dict):
        del s['comodita']
    return s


# ----- le condizioni del catalogo e dei traguardi, controllate all'avvio (rilievo 3 dell'audit del 15/12/2026) ---------
def _int(v):
    return intero(v) is not None


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _testo(v):
    return isinstance(v, str) and v != ''


# per tipo: le chiavi che vero() legge senza un valore di serie, con il controllo del tipo; e quelle facoltative che, se
# ci sono, devono avere quel tipo. Un tipo che non e' qui il cronista non lo sa valutare
REQUISITI = {
    'flag': ({'npc': _int, 'bit': lambda v: _int(v) and 0 <= v < 8}, {}),
    'oggetto': ({'obj': _int}, {'qual': lambda v: v is None or _int(v)}),
    'oggetti': ({'obj': lambda v: isinstance(v, list) and all(_int(x) for x in v)}, {'min': _num}),
    'luogo': ({'x': _num, 'y': _num, 'z': _int}, {'r': _num}),
    'karma_min': ({'valore': _num}, {}),
    'karma_max': ({'valore': _num}, {}),
    'compagnia': ({'npc': _int}, {}),
    'livello': ({'z': _int}, {}),
    'veicolo': ({'obj': _int}, {}),
    'gargoyle': ({}, {}),
    'missione': ({'id': _testo}, {}),
    'quest': ({}, {'valore': _num}),
    'livello_personaggio': ({'min': _num}, {'npc': _int}),
    'pietra_raccolta': ({'i': lambda v: _int(v) and 0 <= v < 8}, {}),
    'pietra_posata': ({'i': lambda v: _int(v) and 0 <= v < 8}, {}),
    'timer': ({'i': lambda v: _int(v) and v >= 0}, {'min': _num}),
    'alcol': ({}, {'min': _num}),
    'stat': ({'nome': _testo, 'min': _num}, {}),
    'non': ({'di': lambda v: isinstance(v, dict)}, {}),
    'tutte': ({'di': lambda v: isinstance(v, list)}, {}),
    'una': ({'di': lambda v: isinstance(v, list)}, {}),
    'profondita': ({}, {'min': _num}),
    'traversata': ({}, {}),
    'punti': ({}, {'min': _num}),
    'quantita': ({}, {'min': _num}),
    'collezione': ({}, {'min': _num, 'qual': lambda v: v is None or isinstance(v, list)}),
    'posseduti': ({}, {'min': _num}),
    'traguardo': ({'id': _testo}, {}),
    'traguardi': ({}, {'min': _num}),
    'sito': ({}, {'min': _num}),
    'carriera': ({}, {'min': _num}),
    'conteggio': ({}, {'min': _num}),
    'cavalca': ({}, {'min': _num}),
    'chiesto': ({'npc': _int, 'chiavi': lambda v: _testo(v) or isinstance(v, list) and bool(v) and all(_testo(x) for x in v)}, {}),
    'detto': ({'npc': _int, 'testo': lambda v: _testo(v) and len(v.strip()) >= 4}, {}),
    'passo': ({'id': lambda v: _testo(v) and v.count('/') == 1 and all(v.split('/'))}, {'escluso': lambda v: isinstance(v, bool)}),
    'capitoli': ({}, {'min': _num}),
    'altro': ({}, {}),
}


def difetto_condizione(c, profondita=0):
    """Che cosa non va nella condizione c (anche nelle sue sotto-condizioni), o None se si lascia valutare."""
    if profondita > 30:
        return 'condizioni annidate troppo a fondo'
    if not isinstance(c, dict):
        return 'non e\' un oggetto JSON'
    t = c.get('tipo')
    if t not in REQUISITI:
        return 'tipo sconosciuto %r' % (t,)
    obbligo, facoltativi = REQUISITI[t]
    for k, va in obbligo.items():
        if k not in c:
            return '%s senza %r' % (t, k)
        if not va(c[k]):
            return '%s con %r non valido: %r' % (t, k, c[k])
    for k, va in facoltativi.items():
        if k in c and not va(c[k]):
            return '%s con %r non valido: %r' % (t, k, c[k])
    if t in ('tutte', 'una', 'non'):
        for x in c['di'] if isinstance(c['di'], list) else [c['di']]:
            d = difetto_condizione(x, profondita + 1)
            if d:
                return d
    return None


def pulisci_catalogo(catalogo, dove='catalogo.json'):
    """Il catalogo con le sole missioni, i soli passi e i soli traguardi che hanno la forma che il cronista legge (un
    id, un testo o un titolo, una condizione che e' un oggetto); gli altri si dicono e si tolgono. I difetti dentro le
    condizioni li cerca condizioni_guaste()."""
    fuori = {'quest': [], 'traguardi': []}
    if not isinstance(catalogo, dict):
        print('cronista: %s non e\' un oggetto JSON: niente missioni ne\' traguardi dal catalogo' % dove, file=sys.stderr)
        return fuori
    ids = set()
    for q in catalogo.get('quest') if isinstance(catalogo.get('quest'), list) else []:
        if not isinstance(q, dict) or not _testo(q.get('id')) or q['id'] in ids:
            print('cronista: %s: una missione senza id (o con un id ripetuto) si salta: %.80r' % (dove, q), file=sys.stderr)
            continue
        ids.add(q['id'])
        passi, pids = [], set()
        for pa in q.get('passi') if isinstance(q.get('passi'), list) else []:
            if not isinstance(pa, dict) or not _testo(pa.get('id')) or pa['id'] in pids \
                    or not isinstance(pa.get('condizione'), dict) or not isinstance(pa.get('testo'), str):
                print('cronista: %s: un passo della missione %s senza id, testo o condizione si salta: %.80r'
                      % (dove, q['id'], pa), file=sys.stderr)
                continue
            pids.add(pa['id'])
            if 'escluso_se' in pa and not isinstance(pa['escluso_se'], dict) \
                    or 'escluso_testo' in pa and not isinstance(pa['escluso_testo'], str):
                print('cronista: %s: il passo %s/%s ha escluso_se o escluso_testo di un tipo sbagliato: senza esclusione'
                      % (dove, q['id'], pa['id']), file=sys.stderr)
                pa = {k: v for k, v in pa.items() if k not in ('escluso_se', 'escluso_testo')}
            passi.append(pa)
        q = dict(q, passi=passi)
        if not isinstance(q.get('titolo'), str):
            q['titolo'] = q['id']
        fuori['quest'].append(q)
    tids = set()
    for t in catalogo.get('traguardi') if isinstance(catalogo.get('traguardi'), list) else []:
        if not isinstance(t, dict) or not _testo(t.get('id')) or t['id'] in tids \
                or not isinstance(t.get('condizione'), dict):
            print('cronista: %s: un traguardo senza id o condizione (o con un id ripetuto) si salta: %.80r' % (dove, t),
                  file=sys.stderr)
            continue
        tids.add(t['id'])
        if not isinstance(t.get('titolo'), str):
            t = dict(t, titolo=t['id'])
        fuori['traguardi'].append(t)
    for k, v in catalogo.items():
        if k not in fuori:
            fuori[k] = v
    return fuori


# ----- il battito e il registro del cronista (rilievo 4 dell'audit del 15/12/2026) -------------------------------------
class RegistroCronista:
    """privato/cronista.log: cio' che il cronista dice su stderr e stdout, con la data in testa a ogni riga, anche
    quando nessun terminale lo legge (lanciato da un'icona, terminale chiuso). Oltre MAX_REGISTRO byte il file diventa
    cronista.log.1 (quello di prima si perde) e se ne apre uno nuovo. Si scrive anche sull'uscita di prima ('eco'),
    se c'e' ancora: un errore di scrittura li' (terminale chiuso) non si propaga."""

    def __init__(self, percorso, eco):
        self.percorso, self.eco, self.fd, self.a_capo = percorso, eco, None, True
        self.apri()

    def apri(self):
        try:
            self.fd = os.open(self.percorso, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o640)
        except OSError:
            self.fd = None

    def write(self, t):
        if not t:
            return 0
        n = len(t)
        # niente byte di controllo sul terminale ne' nel file: i messaggi possono portare testo scritto da altri (gli
        # appunti del sito, un nome di file)
        t = ''.join(c if c in '\n\t' or not (ord(c) < 0x20 or 0x7f <= ord(c) < 0xa0) else '\\x%02x' % ord(c) for c in t)
        if self.eco is not None:
            try:
                self.eco.write(t)
                self.eco.flush()
            except (OSError, ValueError):
                self.eco = None      # il terminale non c'e' piu': si continua sul solo file
        if self.fd is not None:
            data = time.strftime('%Y-%m-%d %H:%M:%S ')
            righe = t.split('\n')
            fuori = []
            for i, r in enumerate(righe):
                if i:
                    fuori.append('\n')
                    self.a_capo = True
                if r:
                    if self.a_capo:
                        fuori.append(data)
                    fuori.append(r)
                    self.a_capo = False
            try:
                if os.fstat(self.fd).st_size > MAX_REGISTRO:
                    os.close(self.fd)
                    self.fd = None
                    os.replace(self.percorso, self.percorso + '.1')
                    self.apri()
                if self.fd is not None:
                    os.write(self.fd, ''.join(fuori).encode('utf-8', 'backslashreplace'))
            except OSError:
                pass
        return n

    def flush(self):
        pass

    def isatty(self):
        return False


class Battito:
    """privato/cronista.stato: un JSON che dice se il cronista e' vivo e come va, per il sito e per chi guarda
    (formato in LEGGIMI.md, «Il cronista e' vivo?»). Si riscrive (in modo atomico, 640) quando cambia lo stato o un
    errore, e comunque ogni BATTITO secondi: un 'battito' vecchio di minuti con 'stato' «al lavoro» vuol dire un
    cronista morto senza poterlo dire (SIGKILL, corrente)."""

    def __init__(self, privato):
        self.percorso = os.path.join(privato, 'cronista.stato')
        self.dati = {'versione': 1, 'pid': os.getpid(), 'avvio': int(time.time()), 'battito': None,
                     'battito_ogni': BATTITO, 'stato': 'avvio', 'giri': 0, 'ultimo_ok': None, 'errore': None,
                     'errori_di_fila': 0, 'gioco': None, 'sessione': False, 'partita': None, 'stato_letto': None,
                     'fine': None, 'motivo': None}
        self.scritto = 0
        self.guasto = False

    def scrivi(self, forza=False, **campi):
        cambia = any(self.dati.get(k) != v for k, v in campi.items())
        self.dati.update(campi)
        ora = time.time()
        if not (forza or cambia or ora - self.scritto >= BATTITO):
            return
        self.dati['battito'] = int(ora)
        tmp = '%s.%d.tmp' % (self.percorso, os.getpid())
        try:
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o640)
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump(self.dati, f, ensure_ascii=False)
                f.write('\n')
            os.replace(tmp, self.percorso)
            self.scritto = ora
        except OSError as e:
            if not self.guasto:
                print('cronista: non posso scrivere %s (%s): il sito non sapra\' come sto' % (self.percorso, e),
                      file=sys.stderr)
                self.guasto = True

    def errore(self, testo, di_fila):
        self.scrivi(errore={'quando': int(time.time()), 'testo': testo[:500]}, errori_di_fila=di_fila)


def chi_tiene(percorso):
    """Il pid scritto nel lucchetto da chi lo tiene ('?' se non si legge)."""
    try:
        fd = os.open(percorso, os.O_RDONLY | os.O_NOFOLLOW)
        try:
            t = os.read(fd, 32).decode('ascii', 'replace').strip()
        finally:
            os.close(fd)
        return t if t.isdigit() else '?'
    except OSError:
        return '?'


def cavalieri(s):
    """Quanti membri della compagnia sono a cavallo nello stato (obj 431 in vivo.json, F5.5)."""
    return sum(1 for m in (s or {}).get('compagnia') or [] if isinstance(m, dict) and m.get('obj') == CAVALLO)


def conta_it(n, uno, molti):
    """Il numero con il nome al singolare o al plurale: '1 passo', '0 passi', '3 passi'."""
    return '%d %s' % (n, uno if n == 1 else molti)


VALUTATI = ('traguardi', 'passi', 'capitoli')      # le liste della memoria 'valutati' (i capitoli dall'onda 4)


def mai_valutati(v, tutti):
    """(traguardi, passi, capitoli) di 'tutti' (valutabili, come in Cronista.__init__) che la memoria 'valutati' v non
    elenca. Senza v (una partita che non ha ancora mai valutato niente) nessuno: valgono le regole di sempre."""
    if not isinstance(v, dict):
        return tuple(set() for _ in VALUTATI)
    return tuple(set(tutti.get(k) or []) - set(v.get(k) or []) for k in VALUTATI)


def del_diario(c):
    """Una condizione su uno dei contatori che crescono proprio al campione di un caricamento
    (STAT_DEL_DIARIO): cio' che la rende vera e' un fatto del diario, non del salvataggio."""
    return c.get('tipo') == 'stat' and c.get('nome') in STAT_DEL_DIARIO


def indice_rosso(s):
    """La destinazione dei portali rossi (indice in PORTALI_ROSSI) a cui e' arrivato lo stato, o None."""
    vicine = [(math.hypot(d[0] - s['x'], d[1] - s['y']), i) for i, d in enumerate(PORTALI_ROSSI)
              if d != (307, 352, 0) and d[2] == s.get('z') and abs(d[0] - s['x']) <= 2 and abs(d[1] - s['y']) <= 2]
    return min(vicine)[1] if vicine else None


def indice_pietra(s, pietre):
    """La pietra lunare (0-7, la virtu') accanto a cui e' arrivato lo stato, con le pietre dove sono (o
    dove stanno all'inizio del gioco), o None."""
    pietre = pietre if isinstance(pietre, list) and len(pietre) == 8 else PIETRE_INIZIALI
    vicine = [(math.hypot(q[0] - s['x'], q[1] - s['y']), i) for i, q in enumerate(pietre)
              if isinstance(q, (list, tuple)) and len(q) == 3 and tuple(q) != (0, 0, 0) and q[2] == s.get('z')
              and abs(q[0] - s['x']) <= 2 and abs(q[1] - s['y']) <= 2]
    return min(vicine)[1] if vicine else None


def quasi_morto(s):
    """L'Avatar vivo con al piu' max(3, PF massimi / 20) punti ferita (nell'originale i massimi sono livello x 30)."""
    a = next((m for m in s.get('compagnia') or [] if isinstance(m, dict) and m.get('n') == 1), None)
    pf = intero(a.get('pf')) if a else None
    if pf is None:
        return False
    pfmax = intero(a.get('pfmax')) or (intero(a.get('liv')) or 1) * 30
    return 0 < pf <= max(3, pfmax // 20)


def al_bordo(s):
    """Al margine estremo della mappa di superficie (x <= 7, x >= 1009, y <= 6 o y >= 1017)."""
    return s.get('z') == 0 and (s['x'] <= 7 or s['x'] >= 1009 or s['y'] <= 6 or s['y'] >= 1017)


def nodi(c):
    """La condizione e tutte le sue sotto-condizioni ('di' di 'non', 'tutte', 'una')."""
    if not isinstance(c, dict):
        return
    yield c
    di = c.get('di')
    for x in di if isinstance(di, list) else [di] if isinstance(di, dict) else []:
        yield from nodi(x)


def lista_di(v):
    return v if isinstance(v, list) else [v]


def leggi_punti(v):
    """I punti della condizione 'punti': [{x, y, z, r}] (contratto) o [[x, y, z, r]] (traguardi_verificati.md)."""
    punti = []
    for p in v or []:
        if isinstance(p, dict):
            p = [p.get('x'), p.get('y'), p.get('z'), p.get('r', 3)]
        if isinstance(p, list) and len(p) >= 3 and all(intero(n) is not None for n in p[:3]):
            punti.append((p[0], p[1], p[2], p[3] if len(p) > 3 and isinstance(p[3], (int, float)) else 3))
    return punti


def leggi_lista(percorso, chiave):
    """Un file di dati che e' una lista, o un oggetto con la lista sotto 'chiave' (e magari una '_nota'):
    [] se manca (lo scrivono altri, e puo' non esserci ancora) o se non si legge."""
    try:
        with open(percorso, encoding='utf-8') as f:
            v = json.load(f)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as e:
        print('cronista: %s illeggibile (%s): lo ignoro' % (os.path.basename(percorso), e), file=sys.stderr)
        return []
    if isinstance(v, dict):
        v = v.get(chiave) if isinstance(v.get(chiave), list) else next((x for x in v.values() if isinstance(x, list)), [])
    return [x for x in v if not (isinstance(x, dict) and set(x) <= {'_nota'})] if isinstance(v, list) else []


def leggi_nuovi(percorso):
    """I traguardi nuovi da valutare: (per partita, di carriera). I gruppi di GRUPPI_VALUTATI (1-5) non sospesi, con un
    id e una condizione; una voce senza gruppo si valuta (i tipi che non conosce, vero() li da' falsi)."""
    partita, carriera = [], []
    for t in leggi_lista(percorso, 'traguardi'):
        if not isinstance(t, dict) or not isinstance(t.get('id'), str) or not isinstance(t.get('condizione'), dict) \
                or not isinstance(t.get('titolo'), str) or t.get('sospeso'):
            continue
        if 'gruppo' in t and intero(t['gruppo']) not in GRUPPI_VALUTATI:
            continue
        (carriera if t.get('carriera') else partita).append(t)
    return partita, carriera


def leggi_reazioni(percorso):
    """F6.2: le reazioni di web/dati/reazioni.json (PROGETTO_F6.md §3.3; lo scrive dati_f62.py dai listati), ciascuna
    {id, npc, bit, diario, solo_se}, e per il canto della F6.7 tipo, passo e nome: [] se il file manca (un sito di
    prima della F6.2) o non si legge; le voci senza un id, un PNG, un bit o una riga di diario si saltano."""
    fuori, ids = [], set()
    for r in leggi_lista(percorso, 'reazioni'):
        if not isinstance(r, dict) or not isinstance(r.get('id'), str) or r['id'] in ids \
                or intero(r.get('npc')) is None or not 0 < r['npc'] < 256 or intero(r.get('bit')) is None \
                or not 0 <= r['bit'] < 8 or not isinstance(r.get('diario'), str) or not r['diario'].strip():
            continue
        solo = r.get('solo_se') if isinstance(r.get('solo_se'), list) else []
        solo = [{'npc': x['npc'], 'bit': x['bit'], 'acceso': x['acceso']} for x in solo if isinstance(x, dict)
                and intero(x.get('npc')) is not None and 0 < x['npc'] < 256 and intero(x.get('bit')) is not None
                and 0 <= x['bit'] < 8 and isinstance(x.get('acceso'), bool)]
        ids.add(r['id'])
        fuori.append({'id': r['id'], 'npc': r['npc'], 'bit': r['bit'], 'diario': tronca_voce(r['diario'].strip()),
                      'solo_se': solo,
                      # F6.7: per il canto al bivacco (CantoBivacco.impresa()): che reazione e', di che passo, chi parla
                      'tipo': r.get('tipo') if isinstance(r.get('tipo'), str) else None,
                      'passo': r.get('passo') if isinstance(r.get('passo'), str) else None,
                      'nome': r.get('nome') if isinstance(r.get('nome'), str) and r['nome'].strip() else None})
    return fuori


def completa_memoria(mem):
    """Le chiavi della memoria di una partita che mancano (partite di prima, o nate da una richiesta),
    con il loro tipo: 'liv' ed 'esp' per attore (ultimo livello, esperienza gia' contata), 'caduti' (compagni
    caduti e non ancora tornati), 'senza_riga' ([tipo, rif, id]: vedi annota_senza_riga()) e quelle di F5.2
    (le descrive l'intestazione del modulo); e i contatori di 'stat' che mancano, a 0 (CONTATORI)."""
    for k, tipo in (('luoghi', list), ('conosciuti', list), ('oggetti', list), ('stat', dict), ('liv', dict),
                    ('esp', dict), ('caduti', list), ('senza_riga', list), ('profondita', dict), ('traversate', list),
                    ('punti', dict), ('posseduti', dict), ('incantesimi', list), ('uccisioni_stimate', dict),
                    ('compagni', list), ('meditati', list), ('rossi', list), ('lunari', list),
                    ('discese_shamino', list), ('avanzamento', dict), ('telemetria', dict), ('tempo_non_visto', list),
                    ('reazioni', list)):
        if not isinstance(mem.get(k), tipo):
            mem[k] = tipo()
    for k in ('prec', 'sessione', 'discesa'):
        mem.setdefault(k, None)
    mem['posseduti'].setdefault('obj', [])
    mem['posseduti'].setdefault('coppie', [])
    # i contatori a 0 (CONTATORI); il tempo totale vale almeno quello delle sessioni chiuse
    st = mem['stat']
    st.setdefault('secondi_totali', st.get('secondi_di_gioco', 0))
    for k in CONTATORI:
        st.setdefault(k, 0)
    return mem


def T(id_, titolo, descrizione, condizione, segreto=False, categoria='viaggio', spoiler=0):
    # onda 3 (sessione CONTENUTI, contenuti.md 16 e 24): il livello di spoiler della carta, come nel catalogo e nei
    # traguardi nuovi, subito dopo 'segreto'; testi al voi e senza un genere per l'Avatar
    return {'id': id_, 'titolo': titolo, 'descrizione': descrizione, 'condizione': condizione,
            'segreto': segreto, 'spoiler': spoiler, 'categoria': categoria, 'fonte': 'cronista.py'}


RUNE = list(range(242, 250))
# traguardi che non dipendono dai dialoghi: viaggi, crescita, virtu', meccaniche
# (il karma al massimo e' karma_99 del catalogo)
TRAGUARDI_GENERALI = [
    T('g_primi_passi', 'Il ritorno', 'Rimettete piede in Britannia.', {'tipo': 'stat', 'nome': 'sessioni', 'min': 1}),
    T('g_camminatore', 'Viandante', 'Percorrete mille passi.', {'tipo': 'stat', 'nome': 'passi', 'min': 1000}),
    T('g_pellegrino', 'Pellegrino instancabile', 'Percorrete diecimila passi.', {'tipo': 'stat', 'nome': 'passi', 'min': 10000}),
    T('g_citta_3', 'Giramondo', 'Visitate tre città.', {'tipo': 'stat', 'nome': 'citta_visitate', 'min': 3}),
    T('g_citta_tutte', 'Tutte le strade di Britannia', 'Visitate tutte e dodici le città.', {'tipo': 'stat', 'nome': 'citta_visitate', 'min': 12}),
    T('g_dungeon_1', 'Nel buio', 'Scendete per la prima volta sotto terra.', {'tipo': 'stat', 'nome': 'livelli_1', 'min': 1}),
    T('g_profondo', 'Il cuore della terra', 'Raggiungete il quarto livello dei sotterranei.', {'tipo': 'livello', 'z': 4}),
    T('g_dungeon_tutti', 'Esploratore delle profondità', 'Entrate in tutti e sette i grandi sotterranei.', {'tipo': 'stat', 'nome': 'dungeon_visitati', 'min': 7}),
    T('g_gargoyle', "Dall'altra parte del mondo", 'Mettete piede nella Terra dei Gargoyle.', {'tipo': 'livello', 'z': 5},
      spoiler=1),
    T('g_lingua', 'Parlare con il nemico', 'Imparate la lingua dei gargoyle.', {'tipo': 'gargoyle'}, categoria='virtù', spoiler=1),
    T('g_nave', 'Capitano', 'Salite a bordo di una nave.', {'tipo': 'veicolo', 'obj': 412}),
    T('g_mongolfiera', 'Più in alto dei gabbiani', 'Volate in mongolfiera.', {'tipo': 'veicolo', 'obj': 423}),
    T('g_zattera', 'Alla deriva', 'Navigate su una zattera.', {'tipo': 'veicolo', 'obj': 415}, segreto=True),
    T('g_png_10', 'Volti nuovi', 'Conoscete dieci abitanti di Britannia.', {'tipo': 'stat', 'nome': 'png_conosciuti', 'min': 10}, categoria='incontri'),
    T('g_png_50', 'Tutti vi conoscono', 'Conoscete cinquanta abitanti di Britannia.', {'tipo': 'stat', 'nome': 'png_conosciuti', 'min': 50}, categoria='incontri'),
    T('g_png_100', 'Di casa in tutta Britannia', 'Conoscete cento abitanti di Britannia.', {'tipo': 'stat', 'nome': 'png_conosciuti', 'min': 100}, categoria='incontri'),
    # compagni_max conta i membri della compagnia, Avatar compreso (al massimo otto)
    T('g_compagnia_6', 'Una piccola armata', "Viaggiate in una compagnia di sei: l'Avatar e cinque compagni.", {'tipo': 'stat', 'nome': 'compagni_max', 'min': 6}, categoria='incontri'),
    T('g_compagnia_8', 'La compagnia al completo', "Riempite la compagnia: l'Avatar e sette compagni, il massimo possibile.", {'tipo': 'stat', 'nome': 'compagni_max', 'min': 8}, categoria='incontri'),
    T('g_livello_4', 'Fama crescente', 'Portate un membro della compagnia al quarto livello.', {'tipo': 'stat', 'nome': 'livello_max', 'min': 4}, categoria='crescita'),
    T('g_livello_8', 'Leggenda vivente', "Portate un membro della compagnia all'ottavo livello.", {'tipo': 'stat', 'nome': 'livello_max', 'min': 8}, categoria='crescita'),
    T('g_karma_basso', "Sulla via dell'ombra", 'Lasciate precipitare il karma nella fascia più bassa.', {'tipo': 'karma_max', 'valore': 19}, segreto=True, categoria='virtù'),
    T('g_morte', 'Non è che un sonno', 'Cadete in battaglia e tornate in vita.', {'tipo': 'stat', 'nome': 'morti', 'min': 1}, segreto=True, categoria='crescita'),
    T('g_morte_5', 'Cliente abituale di Lord British', 'Tornate dalla morte cinque volte.', {'tipo': 'stat', 'nome': 'morti', 'min': 5}, segreto=True, categoria='crescita'),
    T('g_giorni_7', 'Una settimana in Britannia', 'Restate in Britannia sette giorni di gioco.', {'tipo': 'stat', 'nome': 'giorni', 'min': 7}),
    T('g_giorni_28', 'Un mese di viaggio', 'Restate in Britannia ventotto giorni di gioco.', {'tipo': 'stat', 'nome': 'giorni', 'min': 28}),
    # F6.1 (PROGETTO_F6.md §3.2, D10 a): le rune possedute almeno una volta, perche' quelle dell'Onore e della
    # Compassione si restituiscono; gli id restano, e chi li aveva li tiene. Anche la prima: chi prende l'Onore e
    # la riporta fra due letture dello stato la conta dai flag (RUNE_DAI_FLAG), e «Metà del cammino» a 1/4 con «La prima runa»
    # ancora da sbloccare non tornerebbe (collaudo dell'8/10)
    T('g_runa_1', 'La prima runa', 'Ottenete una delle otto rune delle virtù.', {'tipo': 'posseduti', 'obj': RUNE, 'min': 1}, categoria='virtù'),
    T('g_rune_4', 'Metà del cammino', 'Ottenete quattro rune delle virtù.', {'tipo': 'posseduti', 'obj': RUNE, 'min': 4}, categoria='virtù'),
    T('g_rune_8', 'Le otto rune', 'Ottenete tutte e otto le rune delle virtù (non serve averle con voi tutte insieme).',
      {'tipo': 'posseduti', 'obj': RUNE, 'min': 8}, categoria='virtù'),
    T('g_libro_magia', 'Apprendista', 'Possedete un libro di magia.', {'tipo': 'oggetto', 'obj': 57}, categoria='crescita'),
    # il Codex pesa 0 e non si raccoglie: il traguardo e' leggerlo (look_sign, qualita' 128: evento «lettura» obj 59, testo
    # 127 di libri.json), non tenerlo (audit del 15/12/2026, sessione MISSIONI)
    T('g_codex', 'Il Codex della Saggezza Suprema', 'Leggete il Codex.', {'tipo': 'conteggio', 'metrica': 'letture', 'k1': [59], 'min': 1}, segreto=True, categoria='virtù',
      spoiler=1),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--sito', default=os.environ.get('U6_SITO') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sito'))
    ap.add_argument('--una-volta', action='store_true', help='un solo giro, per le prove')
    ap.add_argument('--richieste', action='store_true',
                    help='applica le richieste del sito sulle partite ed esce (se il cronista gira gia\', lo fa lui)')
    ap.add_argument('--scrivi-generali', metavar='FILE', help='scrive i traguardi generali in JSON (per il sito) ed esce')
    ap.add_argument('--ricalcola-statistiche', action='store_true',
                    help='rifa\' da capo cubo, battaglie e record del motore dagli eventi grezzi (F5.6) ed esce')
    ap.add_argument('--rivoce', action='store_true',
                    help='riscrive al «voi» le righe del diario scritte al «tu» dai cronisti di prima dell\'onda 3 (prima ne '
                         'fa una copia, privato/cronaca.prima-del-voi.sqlite) ed esce')
    ap.add_argument('--gioco', metavar='CARTELLA',
                    help='la cartella del gioco di cui gioca.sh tiene il lucchetto: dice se il gioco e\' ancora aperto')
    ap.add_argument('--da-gioca', action='store_true',
                    help='lanciato da gioca.sh: non si ferma per SIGINT e SIGHUP (lo ferma il lanciatore con SIGTERM), '
                         'aspetta che il cronista di prima lasci il lucchetto, e se il lanciatore sparisce si ferma da '
                         'se\' a gioco chiuso')
    a = ap.parse_args()
    if a.scrivi_generali:
        with open(a.scrivi_generali, 'w', encoding='utf-8') as f:
            json.dump(TRAGUARDI_GENERALI, f, ensure_ascii=False, indent=1)
        return 0
    os.umask(0o027)                  # il sito (il gruppo di privato/) legge la cronaca, non la scrive
    privato = os.path.join(a.sito, 'privato')
    ciclo = not (a.ricalcola_statistiche or a.richieste or a.una_volta or a.rivoce)
    # il cronista che gira col gioco dice tutto anche in privato/cronista.log (lanciato da un'icona nessuno legge il
    # terminale) e il suo stato in privato/cronista.stato (Battito): il sito li mostra
    if ciclo:
        sys.stderr = RegistroCronista(os.path.join(privato, 'cronista.log'), sys.__stderr__)
        sys.stdout = RegistroCronista(os.path.join(privato, 'cronista.log'), sys.__stdout__)
    # il segnale arriva fra due istruzioni qualsiasi, anche a meta' giro: il gestore lo annota soltanto (niente
    # lucchetti, come quello di threading.Event, che il gestore potrebbe trovare gia' preso dal ciclo stesso), e la
    # sessione si chiude qui sotto, a giro finito. Lanciato da gioca.sh (--da-gioca) lo ferma solo il lanciatore: Ctrl+C
    # nel terminale (SIGINT a tutto il gruppo) e il terminale chiuso (SIGHUP) non lo toccano, perche' il gioco puo'
    # restare aperto (una scena che non da' retta alla richiesta di uscita); lo stesso se SIGINT arriva gia' ignorato
    # (bash lo ignora nei processi in background)
    fermati = []
    signal.signal(signal.SIGTERM, lambda *_: fermati.append('segnale'))
    if a.da_gioca:
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        signal.signal(signal.SIGHUP, signal.SIG_IGN)
    else:
        signal.signal(signal.SIGHUP, lambda *_: fermati.append('segnale'))
        if signal.getsignal(signal.SIGINT) is not signal.SIG_IGN:
            signal.signal(signal.SIGINT, lambda *_: fermati.append('segnale'))
    lanciatore = os.getppid()
    # O_NOFOLLOW: il lucchetto non segue link simbolici messi da altri. Dentro, il pid di chi lo tiene
    percorso_blocco = os.path.join(privato, 'cronista.lock')
    blocco = os.fdopen(os.open(percorso_blocco, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o640), 'w')
    t0, detto = time.monotonic(), False
    while True:
        try:
            fcntl.flock(blocco, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except OSError:
            pass
        if a.ricalcola_statistiche or a.rivoce:
            print('cronista: un altro cronista e\' al lavoro su questo sito: fermalo prima di %s'
                  % ('ricalcolare' if a.ricalcola_statistiche else 'riscrivere le righe'), file=sys.stderr)
            return 1
        if not ciclo:
            print('cronista: un altro cronista (processo %s) e\' al lavoro su questo sito: fa lui' % chi_tiene(percorso_blocco),
                  file=sys.stderr)
            return 0                 # c'e' gia' un cronista al lavoro (e applichera' lui le richieste)
        # col gioco: il cronista della partita di prima puo' stare ancora chiudendo (l'ultimo giro di una partita lunga
        # dura); lo si aspetta, dicendolo, al piu' ATTESA_LUCCHETTO secondi (rilievo 11 dell'audit del 15/12/2026)
        if not a.da_gioca or time.monotonic() - t0 > ATTESA_LUCCHETTO or fermati:
            print('cronista: un altro cronista (processo %s) tiene il lucchetto %s%s: questo esce senza scrivere '
                  'nulla. Se quel processo non c\'e\' piu\', il lucchetto e\' di chi ne ha ereditato il descrittore'
                  % (chi_tiene(percorso_blocco), percorso_blocco,
                     ' da piu\' di %d secondi' % ATTESA_LUCCHETTO if a.da_gioca and not fermati else ''), file=sys.stderr)
            return 3
        if not detto:
            print('cronista: il cronista di prima (processo %s) sta ancora chiudendo: lo aspetto (al piu\' %d secondi)'
                  % (chi_tiene(percorso_blocco), ATTESA_LUCCHETTO), file=sys.stderr)
            detto = True
        time.sleep(0.5)
    if detto:
        print('cronista: il cronista di prima ha finito, comincio', file=sys.stderr)
    try:
        blocco.truncate(0)
        blocco.write('%d\n' % os.getpid())
        blocco.flush()
    except OSError:
        pass
    battito = Battito(privato) if ciclo else None
    if battito:
        battito.scrivi(forza=True)
    try:
        c = Cronista(a.sito)
    except Exception as e:
        # un errore all'avvio (cronaca rovinata, un file dei dati che manca): lo si dice, anche al sito
        traceback.print_exc()
        print('cronista: non riesco a partire (%s: %s): il diario non si scrive' % (type(e).__name__, e), file=sys.stderr)
        if battito:
            battito.scrivi(stato='fermo', errore={'quando': int(time.time()), 'testo': ('%s: %s' % (type(e).__name__, e))[:500]},
                           errori_di_fila=1, fine=int(time.time()), motivo='errore all\'avvio')
        return 2
    c.gioco = os.path.abspath(a.gioco) if a.gioco else None
    if a.ricalcola_statistiche:
        c.giro_registro()            # prima la coda che aspetta (gli eventi arrivano nella tabella), poi tutto da capo
        t0 = time.monotonic()
        fatte, saltate = c.agg.ricalcola_tutto()
        c.conv.ricostruisci()        # F5.6b: segni e parole delle conversazioni
        c.db.commit()
        print('cronista: statistiche ricalcolate per %d partite in %.1f s%s'
              % (len(fatte), time.monotonic() - t0, ('; lasciate com\'erano (archivio illeggibile): %s'
                                                      % ', '.join(map(str, saltate))) if saltate else ''))
        return 0
    if a.rivoce:
        copia = os.path.join(privato, 'cronaca.prima-del-voi.sqlite')
        if not os.path.lexists(copia):       # la prima volta: la cronaca com'era, prima di toccarla
            os.close(os.open(copia, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600))
            altra = sqlite3.connect(copia)
            c.db.backup(altra)
            altra.close()
        cambiate = c.rivoce()
        c.db.commit()
        print('cronista: %s al «voi»%s; la cronaca di prima e\' in %s'
              % (conta_it(sum(cambiate.values()), 'riga riscritta', 'righe riscritte'),
                 ' (%s)' % ', '.join('%s %d' % x for x in sorted(cambiate.items())) if cambiate else '', copia))
        return 0
    if a.richieste:
        c.applica_richieste()
        return 0
    if a.una_volta:
        c.mtime = 0                  # il giro di prova legge lo stato che c'e', anche se non e' nuovo
        c.giro()
        c.giro_registro()            # i rami nuovi che aspettavano lo stato appena letto
        c.rivedi_annullate_tutte()
        c.tel.scarica()              # il calore del giro nella tabella: il prossimo giro e' di un altro processo
        c.db.commit()
        return 0

    battito.scrivi(stato='al lavoro', gioco=c.gioco_aperto())
    ultimo_errore, di_fila, giri, orfano = None, 0, 0, False
    while not fermati:
        giri += 1
        try:
            c.giro()
        except Exception as e:       # uno stato imprevisto non ferma il diario: si scarta il giro
            testo = '%s: %s' % (type(e).__name__, e)
            di_fila += 1
            # la traccia intera la prima volta; lo stesso errore che torna a ogni giro si conta, non si ristampa
            if testo != ultimo_errore:
                traceback.print_exc()
                ultimo_errore = testo
            elif di_fila in (10, 100) or di_fila % 1000 == 0:
                print('cronista: lo stesso errore, %d giri di fila: %s' % (di_fila, testo), file=sys.stderr)
            battito.errore(testo, di_fila)
            try:
                c.ricomincia()
            except Exception:
                traceback.print_exc()
        else:
            if di_fila:
                print('cronista: dopo %d giri scartati il giro torna a buon fine' % di_fila, file=sys.stderr)
            di_fila, ultimo_errore = 0, None
            battito.dati['ultimo_ok'] = int(time.time())
        # il lanciatore non c'e' piu' (ucciso con SIGKILL) e nessuno fermera' il cronista: si ferma da se' quando il
        # gioco non tiene piu' il lucchetto della sua cartella (o subito, se non lo si sa)
        if a.da_gioca and os.getppid() != lanciatore:
            aperto = c.gioco_aperto()
            if aperto is not True:
                fermati.append('lanciatore scomparso')
            elif not orfano:
                print('cronista: il lanciatore non c\'e\' piu\': continuo finche\' il gioco e\' aperto', file=sys.stderr)
                orfano = True
        battito.scrivi(giri=giri, errori_di_fila=di_fila, gioco=c.gioco_aperto() if c.gioco else None,
                       sessione=c.in_sessione, partita=c.partita, stato_letto=int(c.stato_mt) if c.stato_mt else None)
        for _ in range(10):
            if fermati:
                break
            time.sleep(ATTESA_PASSO / 10)
    battito.scrivi(stato='in chiusura', motivo=fermati[0])
    # il lanciatore ferma il cronista a gioco chiuso: prima l'ultimo stato che il gioco ha scritto (un'impresa
    # dell'ultimo secondo e' di questa sessione, non della prossima: rilievo 10 dell'audit del 15/12/2026), poi le
    # schermate dell'ultimo momento, senza aspettare di vederle ferme (chi le scriveva ha finito), con lo stato e la
    # compagnia di quel momento
    try:
        c.giro_dello_stato()
    except Exception:
        traceback.print_exc()
        c.ricomincia()
    esito = 0
    try:
        try:
            c.archivio.giro(ultimo=True)
        except Exception:
            traceback.print_exc()
        # e gli ultimi segmenti del registro: nessuno stato verra' piu' a dire la partita di un ramo nuovo
        c.giro_registro(ultimo=True)
        c.rivedi_annullate_tutte()
        c.chiudi_sessione()
        c.db.commit()
        c.archivia_finite()
        c.canto.giro()               # il canto al bivacco e il diario in gioco con la cronaca di quest'ultimo giro
        c.diario.giro()
    except Exception as e:
        traceback.print_exc()
        battito.errore('%s: %s' % (type(e).__name__, e), di_fila + 1)
        esito = 1
    battito.scrivi(stato='chiuso', fine=int(time.time()), sessione=c.in_sessione)
    return esito


if __name__ == '__main__':
    sys.exit(main())
