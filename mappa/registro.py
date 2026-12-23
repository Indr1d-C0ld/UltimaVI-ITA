#!/usr/bin/env python3
"""Registro degli eventi di Britannia (F5.5; PROGETTO_F5.md 2.4, 2.6, 2.7): la coda che scrive il motore (la ScummVM di
scummvm-it, misc/telemetry.cpp), assorbita dal cronista in
privato/cronaca.sqlite. I campi di ogni tipo d'evento li descrive studio/TELEMETRIA.md: qui si conservano come arrivano.

La coda. privato/telemetria/ (gioca.sh la passa al motore con U6_TELEMETRIA): al piu' un file al
secondo, SEG-<sessione>-<progressivo>.jsonl, scritto a parte e rinominato. La prima riga e' la testata
{"testata":1,"motore","s","avatar","gm","r"}, poi una riga per evento {"s","n","ms","gm","x","y","z","r","t",...}: 's' e' la
sessione del motore (una per avvio di ScummVM), 'n' il progressivo dell'evento nella sessione, 'ms' i
millisecondi dall'avvio (al piu' MAX_MS: il motore li tiene in 32 bit; un valore fuori vale NULL), 'gm' i minuti di
gioco (come telemetria.minuti_di_gioco()), 'r' il ramo (0 all'avvio, +1 a ogni caricamento riuscito, anche il primo, e a
ogni partita nuova), 't' il tipo, "st":1 un evento stimato (D3a). 'persi' nella testata (se c'e'): gli
eventi persi dopo il segmento precedente (coda piena, scrittura fallita), che per la sessione si sommano.

Il cronista chiama Registro.giro() a ogni giro, prima di leggere lo stato (e quindi prima di ogni confronto), anche quando
vivo.json non e' cambiato, e un'ultima volta quando lo fermano. Le garanzie:
  - niente doppioni: la chiave (s, n) e' unica nella tabella (INSERT OR IGNORE); un segmento letto due volte, due copie
    dello stesso segmento, segmenti fuori ordine non contano due volte;
  - niente perdite: i segmenti si cancellano solo dopo il commit che li ha registrati (un cronista ucciso a meta' li
    rilegge al giro dopo: i doppioni si ignorano); un segmento che non si sa ancora a che partita dare resta nella coda;
  - i segmenti rotti non fermano il diario: un file illeggibile, senza testata valida, troppo grande o di un'altra
    sessione rispetto al nome va in privato/telemetria/scartati/ (al piu' MAX_SCARTATI file, i piu' vecchi se ne vanno),
    e cosi' uno con qualche riga cattiva, dopo averne registrato le righe buone. Ogni segmento si assorbe nel suo
    SAVEPOINT: qualunque errore dovuto ai suoi dati (un valore che il database non prende, un istante fuori dal
    calendario...) disfa solo lui, che va fra gli scartati, e il giro continua con gli altri; solo un errore del database
    (occupato, disco pieno, file rovinato) disfa il giro intero, si stampa e il giro continua con lo stato (la coda si
    riprova al giro dopo);
  - prestazioni: al piu' MAX_FILE_GIRO file, MAX_EVENTI_GIRO eventi e TEMPO_GIRO secondi per giro, una transazione per
    giro, inserimenti a blocchi; una battaglia (migliaia di eventi al minuto) sono un file e qualche decina di righe al
    secondo, una coda arretrata di migliaia di file si smaltisce in pochi giri. L'albero dei rami di una partita si
    ricalcola (una volta per giro) solo quando puo' cambiare: una riga nuova, un caricamento, un salvataggio, estremi che
    cambiano in una riga che non e' la punta; gli eventi della punta, cioe' il gioco in corso, non lo toccano.

Quale partita. Le righe di un ramo (s, r) vanno alla partita del ramo (tabella rami), decisa la prima volta che il ramo
compare, con la testata del suo primo segmento:
  1. la partita corrente del cronista, se ha lo stesso Avatar e lo stato che ha scelto e' stato scritto dopo il segmento
     (al piu' CONFERMA secondi dopo): lo stato riflette gia' il caricamento che ha aperto il ramo, e il cronista ha scelto
     la partita con le sue regole (nome, ritratto, abitanti conosciuti);
  2. finche' uno stato cosi' non c'e' (al piu' ATTESA secondi dal segmento), il segmento aspetta nella coda;
  3. poi (arretrati, cronista fermato) la regola del solo nome, come scegli_partita() senza i flag: fra le partite vive
     con quell'Avatar quelle il cui tempo di gioco comprende 'gm' (se ce ne sono), e fra queste la corrente o la piu'
     recente; nessuna partita con quel nome: il ramo resta «orfano» (partita NULL) e lo adotta la prima partita con quel
     nome che diventa la corrente.
La partita nuova del motore (un 'caricamento' con "nuova":1, SaveGame::load_new(): la partita nuova dal menu, o Ctrl+L
senza un ultimo salvataggio) e' una campagna nuova, e la riga che apre (il primo evento di un ramo nuovo, o un caricamento
dentro una riga) non segue le regole 1-3: la sua partita la sceglie il cronista con uno stato di quella partita nuova
(Cronista.scegli_partita()), ed e' una partita nuova (origine 'nuovo_inizio'), a meno che quella che le regole del
cronista danno allo stato sia vuota (Cronista.partita_vuota(): mai uscita dall'avvio del gioco, il 4 luglio 161 dalle
8:00 alle 8:10), che allora la riprende. Quale stato lo dice ScummVM: vivo.json porta "nuova":1 e il mondo (mondo():
"sessione" e "ramo", la 's' e la 'r' del 'caricamento' che l'ha aperto; TELEMETRIA.md §5), quindi gia' il primo stato
della partita nuova la riconosce, anche se il segmento non e' ancora arrivato, e la riga va dove va lo stato
(lega_mondo(), che il segmento venga prima o dopo). Con una ScummVM che non dice il mondo vale il primo stato scritto
dopo il segmento (nuove_per() e lega()). Il segmento aspetta il cronista al piu' ATTESA_NUOVA secondi (il gioco fermo in
un menu di ScummVM non scrive stati); poi (arretrati, cronista fermato, nessuno stato) la partita vuota piu' recente con
quel nome, se c'e', se no nessuna: la riga resta orfana, e la adotta solo una partita corrente vuota, o quella a cui il
cronista ha dato gli stati del suo mondo (adotta_orfani()). Mai una partita che ha gia' una storia: la radice di una
partita nuova la abbandonerebbe tutta.
Il nome dell'Avatar si confronta come lo scrive vivo.json (solo ASCII stampabile: json_string di live_state.cpp). Un ramo
si divide fra piu' partite solo con le richieste del sito: «nuova» (i rami in corso continuano nella partita nuova: una
riga di rami 'continua' dal prossimo progressivo), «dividi» (le righe dall'istante dell'evento in poi, anche a meta' di
un ramo) e «unisci» (tutto passa all'altra). Ogni riga di rami ha il suo intervallo di progressivi [n_primo, n_ultimo].

I rami e la storia (D2a, PROGETTO_F5.md 2.7). Ogni riga di rami che non e' una continuazione nasce da un caricamento, al
punto caricato G (i minuti di gioco del suo evento 'caricamento', o del primo evento): un ramo nuovo (s, r); un evento
'caricamento' che arriva dentro una riga, dopo il suo primo evento (un motore che non ha cambiato ramo); oppure il
tempo di gioco che dentro un ramo torna indietro rispetto al suo ultimo evento (origine 'ritorno': un caricamento che
chi scrive non ha segnato, come la partita nuova di una ScummVM di prima di "nuova":1; il tempo del gioco non torna mai
indietro da se'). Un 'caricamento' con "nuova":1 (la partita nuova del motore, SaveGame::load_new()) fa una riga di
origine 'nuova': una radice, senza padre, perche' non viene da nessun salvataggio (e di norma la prima riga della sua
partita: vedi sopra). Il ramo padre di un caricamento e',
fra le righe della stessa partita cominciate prima: quella in cui c'e' un salvataggio proprio a G che il motore che
carica sa leggere (il piu' recente), se no la piu' recente che comprende G nel suo tempo di gioco, se no la piu' recente
cominciata prima di G; se nessuna, e' una radice. Chi sa leggere che cosa (legge_salvataggio()): un salvataggio e' un
file di ScummVM, che un caricamento legge se ha lo stesso 'slot', quando tutti e due lo dicono. Un salvataggio che non
ha il suo evento (fatto prima del registro o a registro spento, lo slot 0 dell'inizio, il «Salvataggio Originale» dello
slot 1, che viene dal pacchetto del gioco) si riconosce solo dal tempo di gioco, ma nel
minuto caricato il tempo resta fermo a lungo (in combattimento anche per decine di secondi): per questo una riga che e'
cominciata caricando lo stesso punto G (un tentativo precedente, a qualunque progressivo e in qualunque sessione del
motore) non e' mai il padre, perche' tutto cio' che contiene viene dopo quel salvataggio: e' un fratello, abbandonato
per intero (dal suo primo progressivo, non solo dopo G), e il padre e' il suo, con il taglio che lui imponeva. La storia
della partita e' la catena dall'ultima riga cominciata (la punta) alla radice: di ogni ramo della catena resta cio' che
viene prima del punto da cui e' ripartito il figlio (fino al salvataggio caricato, taglio_n, o fino a G, taglio_gm), il
resto e' abbandonato; le righe fuori dalla catena sono abbandonate per intero. Cosi' caricare un salvataggio vecchio
abbandona cio' che era venuto dopo, e caricare poi un salvataggio «piu' avanti» di un ramo abbandonato lo riporta nella
storia (e abbandona il ramo di mezzo). Colonne: rami.abbandonato 0 (nella storia), 1 (tutto abbandonato), 2 (abbandonato
dal taglio in poi: n >= taglio_n o gm > taglio_gm); telemetria.abbandonato (0/1) e' la stessa cosa riga per riga,
ricalcolata a ogni caricamento, salvataggio, unione o divisione (e, per gli eventi archiviati, da eventi_archiviati()).
«La storia» = abbandonato 0; «tutto il vissuto» = tutte le righe.

Le tabelle (in cronaca.sqlite, scritte solo dal cronista; il sito le legge):
  telemetria  una riga per evento: partita (NULL se orfano), sessione (la riga di 'sessioni' del cronista che comprende
              l'evento, o NULL), s, n, ms, gm, x, y, z, ramo (r), tipo (t), dati (JSON: tutti gli altri campi dell'evento,
              come arrivano), stima (1 per "st":1), reale (ISO UTC, dall'avvio della sessione del motore stimato + ms),
              abbandonato; UNIQUE (s, n), che serve anche le operazioni su un ramo (i suoi progressivi sono contigui), e
              un indice (partita, tipo). Circa 200 byte per evento con gli indici (misurati con eventi d'attacco);
  rami        una riga per ramo e partita: partita, s, r, gm_inizio, gm_fine, abbandonato, reale_inizio, reale_fine, e
              n_primo, n_ultimo, gm_caricato (il punto caricato), origine ('caricamento', 'nuova', 'ritorno' o 'continua'),
              padre (id della riga padre), taglio_n, taglio_gm, avatar, motore, eventi (quanti), salvataggi (JSON
              [[n, gm, slot]]), slot (lo slot del caricamento, dal suo evento: resta anche quando l'evento e' archiviato);
  registri    una riga per sessione del motore: motore, avatar, t0 (l'avvio stimato: il minimo di mtime - ms/1000 dei
              suoi segmenti), primo e ultimo segmento visti, segmenti, eventi, doppi, scartati, persi (la somma dei
              'persi' delle testate dei segmenti che hanno portato eventi nuovi: un segmento riletto non conta due volte);
  archivi_telemetria  i file dell'archivio del grezzo (sotto).

Archivio del grezzo (D4a). A partita finita (la riga del finale nel diario) e non in gioco (senza sessione aperta), le
sue righe di 'telemetria' si scrivono in privato/archivio/partita-N.jsonl.gz (una riga JSON per evento con tutte le
colonne; un file gia' esistente riceve un membro gzip in piu', senza le righe che ha gia') e si cancellano dalla tabella
nella stessa transazione che registra il file in archivi_telemetria. Fino a quel momento il grezzo e' interrogabile in
'telemetria'; dopo restano: le righe di 'rami' (l'albero dei rami, con i tagli: dicono che cosa era abbandonato),
'registri', e tutto cio' che il cronista tiene gia' in aggregato (memoria e statistiche della partita, sessioni, serie,
calore, record, tracce, diario); gli aggregati della F5.6 e il suo ricalcolo (--ricalcola-statistiche) leggono gli
archivi con eventi_archiviati(). La partita di una riga archiviata e' quella della riga di archivi_telemetria, non quella
scritta nel file; e il suo 'abbandonato' e' quello che dicono oggi le righe di rami (un caricamento dopo l'archivio
cambia i tagli), non quello scritto nel file, che vale per il momento dell'archiviazione. Un file che non si legge per
intero (troncato, con il flusso rovinato, o con meno eventi di quelli registrati) non si legge mai «a meta'»: chi rimette
le righe nella tabella o vi aggiunge un membro si ferma con ArchivioRovinato (unione e divisione si rifiutano, le righe
non archiviate restano nella tabella), gli aggregati lasciano la partita com'era (righe_archivio()). Unire o dividere una partita
che ha un archivio lo rimette prima nella tabella (ripristina(), con i segni ricalcolati): il file resta senza la sua
riga e la pulizia all'avvio lo toglie; una partita di nuovo finita si riarchivia, e un file senza la sua riga non si
riprende mai (si riscrive da capo).

Gli aggregati della F5.6 (aggregati.py, studio/METRICHE.md) si fanno dagli eventi di 'telemetria': quando l'albero di una
partita cambia i segni di abbandono (ricalcola_rami()) la partita si segna da rifare nella lettura «la storia»; quando i
suoi eventi cambiano partita o sessione (unisci, dividi, orfani adottati, archivio rimesso nella tabella) da rifare tutta
(sporca(), nella stessa transazione, nella tabella 'aggregati'). Unisci e dividi spostano anche le uccisioni stimate
dall'esperienza (tabella 'stime_uccisioni'), come gli eventi; un archivio che prende eventi che gli aggregati non hanno
ancora sommato segna la partita da rifare (leggendo l'archivio).

Le conversazioni (F5.6b, classe Conversazioni; il formato del file e' in studio/TELEMETRIA.md §8). Alla fine di ogni
dialogo (Converse::stop) la ScummVM di scummvm-it scrive privato/conversazioni/CONV-<sessione>-<n a 6 cifre>.json, a parte
e rinominato, con lo stesso interruttore del registro: {"s","n","npc","avatar","ms_inizio","ms_fine","gm_inizio","gm_fine",
"x","y","z","r","domande","righe":[{"chi","testo","parola","risposta","chiavi","evidenziate"}],"chieste",
"evidenziate_non_chieste", e "script", "interrotta", "troncata", "persi" quando servono}, il testo tradotto
che il giocatore ha visto (resta in privato/, come la cronaca). Il cronista le assorbe a ogni giro, dopo la coda del
registro (le righe di rami del loro ramo ci sono gia'), con le regole dei segmenti: chiave unica (s, n), file cancellati
solo dopo il commit, quelli rotti in privato/conversazioni/scartati/ (quelli con qualche riga cattiva dopo averne
registrato il resto), ogni file nel suo SAVEPOINT. La partita e' quella della riga di rami del ramo (s, r) che comprende
la fine della conversazione, cioe' il suo evento 'dialogo_fine' (il 'dialogo_fine' dello stesso PNG a meno di VICINO_MS
dalla fine: il motore lo scrive subito prima del file, e 'n' del file e' il numero della conversazione nella sessione, non
il progressivo dell'evento; senza, l'ultimo evento del ramo scritto prima della fine): la conversazione segue il
suo ramo anche quando il ramo si divide fra due partite («nuova», «dividi»). Un file il cui evento non e' ancora arrivato
aspetta al piu' ATTESA_EVENTO secondi; uno senza nessuna riga di rami del suo ramo vale per la partita corrente se l'ultimo
stato e' di quel mondo (mondo(): stessa sessione e stesso ramo), se no aspetta al piu' ATTESA_CONV secondi e poi va con
la regola del nome (per_nome()), o resta orfano (partita NULL) finche' il suo ramo non ha una partita o una partita
corrente con quell'Avatar non lo adotta (Conversazioni.completa()). 'abbandonata' e' il segno di abbandono della riga di
rami nel punto della conversazione, e si rifa' con l'albero (segni_conversazioni(), da ricalcola_rami()).
Tabelle (scritte solo dal cronista, lette dal sito):
  conversazioni  una riga per conversazione: partita, sessione (la riga di 'sessioni' che comprende la fine), s, n, npc,
                 script (lo script che parla quando non e' quello di npc, cioe' per gli attori temporanei oltre 200:
                 202 le guardie, 201 i fuochi fatui; NULL se il file non lo dice, e allora parla lo script di npc),
                 reale_inizio, reale_fine (dall'avvio stimato della sessione del motore piu' ms, come gli eventi; senza,
                 dall'ora del file), gm_inizio, gm_fine, x, y, z, ramo (l'id della riga di rami, come testo, come in
                 'battaglie'; NULL finche' il ramo non e' noto), abbandonata, domande (quelle del motore: le volte che il
                 giocatore ha scritto una domanda), righe (JSON: [{"chi": "png"|"avatar"|"narratore", "testo",
                 "parola"?, "risposta"? (1: una parola chiave del copione l'ha presa), "chiavi"? (quella lista di parole
                 chiave), "evidenziate"?}]); in piu' r (il ramo del motore), avatar, n_evento ed esatto (il progressivo
                 del 'dialogo_fine' nel registro, esatto 1, o dell'ultimo evento prima della fine, esatto 0), ms_inizio,
                 ms_fine, chieste ed evidenziate (JSON: le parole chieste, tutte le evidenziate), chiavi (JSON: le liste
                 di parole chiave che hanno risposto), non_chieste (le «evidenziate_non_chieste» del motore), interrotta
                 (1: il motore chiuso, o un caricamento, a meta' conversazione), troncata (1: righe o testo oltre i limiti
                 del motore), testo (le righe una per riga) e cerca (lo stesso testo in minuscolo e senza accenti, per la
                 ricerca: chi cerca normalizza la domanda allo stesso modo);
  parole_png     per partita e PNG, una riga per parola. Il PNG (colonna npc) e' l'interlocutore, COALESCE(script, npc)
                 delle conversazioni (interlocutore(), SQL_INTERLOCUTORE): per le guardie e i fuochi fatui lo script
                 (202, 201), non l'attore temporaneo, che oggi e' una guardia e domani un fuoco fatuo (TELEMETRIA.md
                 §8.3). Le parole evidenziate (vista = in quante conversazioni lo e'
                 stata) e quelle chieste che non lo sono mai state (vista 0); chiesta = in quante conversazioni la si e'
                 chiesta. Una parola evidenziata e' chiesta in una conversazione quando una domanda comincia con le sue
                 prime quattro lettere, o quando una domanda ha avuto risposta da una lista di parole chiave con una
                 parola chiave con cui la parola comincia (chiede(): e' conv_asked() del motore, con le lettere accentate
                 come vocali semplici): check_keywords() taglia cio' che si scrive alla lunghezza della parola chiave, di
                 quattro lettere nei copioni, e cosi' «lavo», «lavoro» e «lavorare» sono la stessa domanda. Le «parole
                 mai chieste» sono vista > 0 e chiesta = 0. prima_reale: la prima conversazione in cui la parola compare.
                 Contano anche le conversazioni abbandonate (il giocatore le ha lette); si rifa' da capo per PNG a ogni
                 conversazione nuova, unione e divisione.

uso (diagnosi, in sola lettura): registro.py stato --sito CARTELLA_WEB
                                 registro.py archivio --sito CARTELLA_WEB --partita N
"""
import argparse
import gzip
import hashlib
import json
import math
import os
import re
import sqlite3
import stat
import sys
import time
import unicodedata
import zlib

from telemetria import adesso, intero, istante, minuti_del_gioco, secondi

SCHEMA = """
CREATE TABLE IF NOT EXISTS telemetria (id INTEGER PRIMARY KEY AUTOINCREMENT, partita INTEGER, sessione INTEGER,
    s TEXT NOT NULL, n INTEGER NOT NULL, ms INTEGER, gm INTEGER, x INTEGER, y INTEGER, z INTEGER, ramo INTEGER,
    tipo TEXT NOT NULL, dati TEXT NOT NULL DEFAULT '{}', stima INTEGER NOT NULL DEFAULT 0, reale TEXT,
    abbandonato INTEGER NOT NULL DEFAULT 0, UNIQUE (s, n));
CREATE INDEX IF NOT EXISTS telemetria_partita ON telemetria (partita, tipo);
CREATE INDEX IF NOT EXISTS telemetria_salvataggi ON telemetria (id) WHERE tipo = 'salvataggio';
CREATE TABLE IF NOT EXISTS rami (id INTEGER PRIMARY KEY AUTOINCREMENT, partita INTEGER, s TEXT NOT NULL, r INTEGER NOT NULL,
    gm_inizio INTEGER, gm_fine INTEGER, abbandonato INTEGER NOT NULL DEFAULT 0, reale_inizio TEXT, reale_fine TEXT,
    n_primo INTEGER, n_ultimo INTEGER, gm_caricato INTEGER, origine TEXT NOT NULL DEFAULT 'caricamento', padre INTEGER,
    taglio_n INTEGER, taglio_gm INTEGER, avatar TEXT, motore TEXT, eventi INTEGER NOT NULL DEFAULT 0,
    salvataggi TEXT NOT NULL DEFAULT '[]', slot);
CREATE INDEX IF NOT EXISTS rami_sr ON rami (s, r);
CREATE INDEX IF NOT EXISTS rami_partita ON rami (partita, reale_inizio);
CREATE TABLE IF NOT EXISTS registri (s TEXT PRIMARY KEY, motore TEXT, avatar TEXT, t0 REAL, primo TEXT, ultimo TEXT,
    segmenti INTEGER NOT NULL DEFAULT 0, eventi INTEGER NOT NULL DEFAULT 0, doppi INTEGER NOT NULL DEFAULT 0,
    scartati INTEGER NOT NULL DEFAULT 0, persi INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS archivi_telemetria (id INTEGER PRIMARY KEY AUTOINCREMENT, partita INTEGER NOT NULL,
    file TEXT NOT NULL, righe INTEGER NOT NULL, ultimo_id INTEGER, reale TEXT NOT NULL, sha256 TEXT);
"""
# le conversazioni (F5.6b, vedi l'intestazione e la classe Conversazioni)
SCHEMA_CONV = """
CREATE TABLE IF NOT EXISTS conversazioni (id INTEGER PRIMARY KEY AUTOINCREMENT, partita INTEGER, sessione INTEGER,
    s TEXT NOT NULL, n INTEGER NOT NULL, npc INTEGER, reale_inizio TEXT, reale_fine TEXT, gm_inizio INTEGER,
    gm_fine INTEGER, x INTEGER, y INTEGER, z INTEGER, ramo TEXT, abbandonata INTEGER NOT NULL DEFAULT 0, domande INTEGER,
    righe TEXT NOT NULL, r INTEGER, avatar TEXT, n_evento INTEGER, esatto INTEGER NOT NULL DEFAULT 0, ms_inizio INTEGER,
    ms_fine INTEGER, chieste TEXT NOT NULL DEFAULT '[]', evidenziate TEXT NOT NULL DEFAULT '[]',
    non_chieste TEXT NOT NULL DEFAULT '[]', testo TEXT NOT NULL DEFAULT '', cerca TEXT NOT NULL DEFAULT '',
    chiavi TEXT NOT NULL DEFAULT '[]', interrotta INTEGER NOT NULL DEFAULT 0, troncata INTEGER NOT NULL DEFAULT 0,
    script INTEGER, UNIQUE (s, n));
CREATE INDEX IF NOT EXISTS conversazioni_partita ON conversazioni (partita, npc, reale_inizio);
CREATE INDEX IF NOT EXISTS conversazioni_sessione ON conversazioni (sessione);
CREATE TABLE IF NOT EXISTS parole_png (partita INTEGER NOT NULL, npc INTEGER NOT NULL, parola TEXT NOT NULL,
    chiesta INTEGER NOT NULL DEFAULT 0, vista INTEGER NOT NULL DEFAULT 0, prima_reale TEXT,
    PRIMARY KEY (partita, npc, parola));
"""

CODA = 'telemetria'              # privato/telemetria/
SCARTATI = 'scartati'            # privato/telemetria/scartati/
ARCHIVIO = 'archivio'            # privato/archivio/
NOME_SEGMENTO = re.compile(r'^SEG-([A-Za-z0-9][A-Za-z0-9_-]{0,63})-(\d{6,12})\.jsonl\Z')
SESSIONE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z')     # 's', come nel nome dei segmenti
TMP_SEGMENTO = re.compile(r'^\.?SEG-[A-Za-z0-9_-]{1,90}\.jsonl\.tmp\Z')   # le scritture a parte (ScummVM: nome + '.tmp')
NOME_ARCHIVIO = re.compile(r'^partita-(\d{1,12})\.jsonl\.gz\Z')
TIPO = re.compile(r'^[a-z][a-z0-9_]{0,31}\Z')
BASE = ('s', 'n', 'ms', 'gm', 'x', 'y', 'z', 'r', 't', 'st')    # i campi comuni: il resto va in 'dati'
MAX_SEGMENTO = 8 << 20           # byte: un secondo di battaglia sta molto sotto
MAX_RIGA = 64 << 10
MAX_EVENTI_SEGMENTO = 200000
MAX_FILE_GIRO = 2000             # per giro, e al piu' tanti eventi e tanti secondi
MAX_EVENTI_GIRO = 300000
TEMPO_GIRO = 1.5                 # secondi: il diario non aspetta di piu' mentre si smaltisce una coda arretrata
ATTESA = 20                      # secondi che un ramo nuovo aspetta uno stato che dica la sua partita
CONFERMA = 30                    # lo stato che conferma e' stato scritto dopo il segmento, al piu' tanti secondi dopo
ATTESA_NUOVA = 120               # secondi che la riga di una partita nuova del motore aspetta che il cronista la scelga
MARGINE_NUOVA = 60               # minuti di gioco al piu' fra la partita nuova e lo stato che il cronista le da'
VIVO = 120                       # un ramo con eventi da meno di tanti secondi e' in corso (nuova, dividi)
MAX_SCARTATI = 1000
VECCHIO_TMP = 3600               # una scrittura a parte abbandonata da tanto si toglie
MAX_SALVATAGGI = 200             # salvataggi ricordati per riga di rami
MARGINE_GM = 24 * 60             # minuti di gioco di tolleranza per dire che una partita comprende 'gm'
MAX_MS = 1 << 32                 # 'ms' del motore: millisecondi in 32 bit (circa 49 giorni); oltre, NULL
MAX_PERSI = 1 << 32              # 'persi' di una testata
FUTURO = 60                      # secondi: un segmento con la data piu' avanti di adesso vale adesso
SALTO_OROLOGIO = 30              # secondi: una stima dell'avvio del motore piu' avanti di tanto e' un risveglio (avvio_di())
MAX_NUMERO = 1 << 53             # un numero dei dati di un evento oltre questo (in valore assoluto) diventa null (numeri_sicuri())
MOTORE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9 ._-]{0,19}\Z')
ATTENDI = object()


class Malformato(Exception):
    """Un segmento che non si puo' registrare: il messaggio e' il motivo."""


def grave(e):
    """Un errore che non dipende dai dati di un segmento ma dal database (occupato, disco pieno, file rovinato, una
    domanda sbagliata): disfa il giro intero invece di scartare il segmento."""
    if isinstance(e, MemoryError):
        return True
    return isinstance(e, sqlite3.DatabaseError) and not isinstance(e, (sqlite3.IntegrityError, sqlite3.DataError))


def migra(db):
    """Le tabelle del registro (una cronaca di prima non le ha); a una cronaca della prima F5.5 manca rami.slot, che si
    riempie dagli eventi 'caricamento' (nella tabella, o nell'archivio della partita)."""
    db.executescript(SCHEMA)
    db.executescript(SCHEMA_CONV)        # le conversazioni (F5.6b)
    colonne = {r[1] for r in db.execute('PRAGMA table_info(conversazioni)')}
    for c, tipo in (('chiavi', "TEXT NOT NULL DEFAULT '[]'"), ('interrotta', 'INTEGER NOT NULL DEFAULT 0'),
                    ('troncata', 'INTEGER NOT NULL DEFAULT 0'), ('script', 'INTEGER')):
        if c not in colonne:             # una cronaca delle prime prove della F5.6b
            db.execute('ALTER TABLE conversazioni ADD COLUMN %s %s' % (c, tipo))
    if 'slot' not in {r[1] for r in db.execute('PRAGMA table_info(rami)')}:
        db.execute('ALTER TABLE rami ADD COLUMN slot')
        completa_caricamenti(db)
    db.commit()


def dati_caricamento(d):
    """(slot, nuova) dai campi di un evento 'caricamento'."""
    slot = d.get('slot') if isinstance(d, dict) else None
    slot = slot if isinstance(slot, (int, str)) and not isinstance(slot, bool) else None
    return slot, 1 if isinstance(d, dict) and d.get('nuova') in (1, True) else 0


def e_nuova(e):
    """L'evento (come lo da' leggi_segmento()) e' il 'caricamento' di una partita nuova del motore ("nuova":1)?"""
    return e['t'] == 'caricamento' and dati_caricamento(carica(e['dati'], {}))[1] == 1


def mondo(s):
    """Il mondo di uno stato di ScummVM (vivo.json, TELEMETRIA.md §5): (sessione, ramo) del registro, cioe' 's' e 'r' del
    'caricamento' che ha aperto il mondo in memoria (anche a registro spento: la sessione e il ramo ci sono sempre).
    None se lo stato non li dice (una ScummVM di prima) o non e' un dizionario."""
    if not isinstance(s, dict):
        return None
    ses, r = s.get('sessione'), s.get('ramo')
    if isinstance(ses, str) and SESSIONE.match(ses) and intero(r) is not None and 0 <= r < 1 << 31:
        return ses, r
    return None


def da_nuova(s):
    """Lo stato e' di un mondo nato da una partita nuova del motore (SaveGame::load_new(), senza caricamenti dopo):
    vivo.json con "nuova":1 e il suo mondo (mondo())."""
    return isinstance(s, dict) and intero(s.get('nuova')) == 1 and mondo(s) is not None


def completa_caricamenti(db):
    """Lo slot (e l'origine 'nuova') delle righe di rami nate da un caricamento, dal loro evento 'caricamento'."""
    righe = db.execute("SELECT id, partita, s, r, n_primo FROM rami WHERE origine='caricamento' AND gm_caricato IS NOT NULL "
                       "AND n_primo IS NOT NULL").fetchall()
    if not righe:
        return
    principale = next((r[2] for r in db.execute('PRAGMA database_list') if r[1] == 'main'), '') or ''
    cartella = os.path.join(os.path.dirname(principale), ARCHIVIO) if principale else None
    archiviati = {}
    for i, pid, s, r, n0 in righe:
        ev = db.execute("SELECT dati FROM telemetria WHERE s=? AND ramo=? AND n=? AND tipo='caricamento'", (s, r, n0)).fetchone()
        d = carica(ev[0], {}) if ev else None
        if d is None and pid is not None and cartella:
            if pid not in archiviati:
                archiviati[pid] = {}
                for (nome,) in db.execute('SELECT file FROM archivi_telemetria WHERE partita=?', (pid,)).fetchall():
                    try:
                        for x in eventi_archiviati_file(cartella, nome):
                            if x.get('tipo') == 'caricamento':
                                archiviati[pid][(x.get('s'), x.get('ramo'), x.get('n'))] = x.get('dati')
                    except OSError:
                        pass
            d = archiviati[pid].get((s, r, n0))
        if not isinstance(d, dict):
            continue
        slot, nuova = dati_caricamento(d)
        db.execute("UPDATE rami SET slot=?, origine=? WHERE id=?", (slot, 'nuova' if nuova else 'caricamento', i))


def normale(nome):
    """Il nome dell'Avatar come lo scrive vivo.json: solo ASCII stampabile (json_string di live_state.cpp scarta il
    resto), cosi' la testata (JSON con i caratteri Latin-1 come \\u00XX) e lo stato si confrontano."""
    return ''.join(c for c in nome if 0x20 <= ord(c) < 0x7f) if isinstance(nome, str) else None


def ms_valido(v):
    return intero(v) is not None and 0 <= v < 1 << 53


def leggi_segmento(dati, nome_s):
    """(testata, eventi, righe cattive, doppi) dai byte di un segmento; Malformato se la testata non va. Gli eventi
    sono dizionari con s, n, ms, gm, x, y, z, r, t, stima e dati (gli altri campi, come arrivano)."""
    righe = dati.split(b'\n')
    while righe and not righe[-1].strip():
        righe.pop()
    if not righe:
        raise Malformato('segmento vuoto')
    try:
        if len(righe[0]) > MAX_RIGA:
            raise ValueError
        t = json.loads(righe[0].decode('utf-8'))
    except (UnicodeDecodeError, ValueError, RecursionError):
        raise Malformato('testata illeggibile')
    if not isinstance(t, dict) or not (t.get('testata') == 1 or t.get('t') == 'testata'):
        raise Malformato('manca la testata')
    if t.get('s') != nome_s:
        raise Malformato('la sessione della testata non e\' quella del nome del file')
    if not isinstance(t.get('motore'), str) or not MOTORE.match(t['motore']):
        raise Malformato('testata senza motore')
    if not isinstance(t.get('avatar'), str) or len(t['avatar']) > 64:
        raise Malformato('testata senza avatar')
    r = t.get('r')
    if intero(r) is None or not 0 <= r < 1 << 31:
        raise Malformato('testata senza ramo')
    testata = {'s': nome_s, 'motore': t['motore'], 'avatar': normale(t['avatar']), 'avatar_json': t['avatar'],
               'gm': t['gm'] if ms_valido(t.get('gm')) else None, 'r': r,
               'persi': t['persi'] if intero(t.get('persi')) is not None and 0 <= t['persi'] < MAX_PERSI else 0}
    eventi, visti, cattive, doppi = [], set(), 0, 0
    for riga in righe[1:]:
        if not riga.strip():
            continue
        try:
            if len(riga) > MAX_RIGA:
                raise ValueError
            e = json.loads(riga.decode('utf-8'))
            e = evento(e, testata)
        except (UnicodeDecodeError, ValueError, RecursionError):
            cattive += 1
            continue
        if e['n'] in visti:
            doppi += 1
            continue
        visti.add(e['n'])
        eventi.append(e)
        if len(eventi) > MAX_EVENTI_SEGMENTO:
            raise Malformato('troppi eventi in un segmento')
    return testata, eventi, cattive, doppi


def numeri_sicuri(v, profondita=0):
    """v con i numeri che non stanno in un double senza perdite (interi oltre 2**53, infiniti e NaN, che JSON non
    sa scrivere) messi a null, anche dentro liste e oggetti: un evento con un numero cosi' faceva fallire il passo degli
    aggregati a ogni giro (rilievo 14 dell'audit del 15/12/2026)."""
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return v
    if isinstance(v, int):
        return v if -MAX_NUMERO < v < MAX_NUMERO else None
    if isinstance(v, float):
        return v if math.isfinite(v) and abs(v) < MAX_NUMERO else None
    if profondita > 20:
        return None
    if isinstance(v, list):
        return [numeri_sicuri(x, profondita + 1) for x in v]
    if isinstance(v, dict):
        return {k: numeri_sicuri(x, profondita + 1) for k, x in v.items()}
    return None


def evento(e, testata):
    """Un evento controllato (ValueError se non va): s e n come la chiave, t un tipo [a-z_], numeri interi dove ci
    vogliono (un numero che manca o non e' intero vale NULL); i campi propri del tipo passano cosi' come sono."""
    if not isinstance(e, dict) or e.get('testata') is not None:
        raise ValueError
    n, t = e.get('n'), e.get('t')
    if not ms_valido(n) or not isinstance(t, str) or not TIPO.match(t):
        raise ValueError
    if e.get('s', testata['s']) != testata['s']:
        raise ValueError
    r = e.get('r', testata['r'])
    if intero(r) is None or not 0 <= r < 1 << 31:
        raise ValueError
    num = {k: e[k] if intero(e.get(k)) is not None and abs(e[k]) < 1 << 53 else None for k in ('ms', 'gm', 'x', 'y', 'z')}
    if num['ms'] is not None and not 0 <= num['ms'] < MAX_MS:
        num['ms'] = None                 # fuori dai 32 bit del motore: l'istante sarebbe fuori dal calendario
    dati = {k: numeri_sicuri(v) for k, v in e.items() if k not in BASE}
    testo = json.dumps(dati, ensure_ascii=False, separators=(',', ':')) if dati else '{}'
    try:
        testo.encode('utf-8')
    except UnicodeEncodeError:           # un surrogato isolato ("\ud800" e' JSON valido): SQLite vuole UTF-8 vero
        testo = json.dumps(dati, ensure_ascii=True, separators=(',', ':'))
    return dict(num, s=testata['s'], n=n, r=r, t=t, stima=1 if e.get('st') in (1, True) else 0, dati=testo)


def sporca(db, partita, tipo):
    """La partita va rifatta negli aggregati della F5.6 (aggregati.py, studio/METRICHE.md §1): 'storia' quando l'albero dei
    rami ha cambiato i segni di abbandono dei suoi eventi, 'tutto' quando i suoi eventi hanno cambiato partita o sessione
    (unisci, dividi, orfani adottati, eventi rimessi dall'archivio). Si scrive nella tabella 'aggregati' (chiave 'sporche')
    nella stessa transazione del cambiamento: il passo degli aggregati che segue la rifa' anche se il cronista si ferma in
    mezzo. Senza la tabella (una cronaca che gli aggregati non hanno ancora visto) non serve: la prima volta rifanno tutto."""
    if partita is None or not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='aggregati'").fetchone():
        return
    r = db.execute("SELECT valore FROM aggregati WHERE chiave='sporche'").fetchone()
    d = carica(r[0], {}) if r else {}
    chiave = str(partita)
    vecchio = d.get(chiave)
    nuovo = 'tutto' if 'tutto' in (tipo, vecchio) else 'storia'
    if vecchio == nuovo:
        return
    d[chiave] = nuovo
    db.execute("INSERT OR REPLACE INTO aggregati (chiave, valore) VALUES ('sporche', ?)", (json.dumps(d),))


def con_stime(db):
    """La cronaca ha la tabella delle uccisioni stimate dall'esperienza (aggregati.py)?"""
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='stime_uccisioni'").fetchone() is not None


def carica(v, default):
    try:
        v = json.loads(v) if isinstance(v, str) else None
    except ValueError:
        return default
    return v if isinstance(v, type(default)) else default


# ----- l'albero dei rami -----------------------------------------------------------------------------------------------
CARICAMENTI = ('caricamento', 'ritorno', 'nuova')     # le origini delle righe che nascono caricando un punto


def legge_salvataggio(b, slot_sv):
    """Il caricamento della riga b sa leggere un salvataggio con lo slot slot_sv? Si', con lo stesso
    slot se tutti e due lo dicono (vedi l'intestazione)."""
    slot_b = b.get('slot')
    return slot_b is None or slot_sv is None or slot_b == slot_sv


def trova_padri(righe):
    """Per le righe di rami di una partita (dizionari con id, s, r, n_primo, n_ultimo, gm_inizio, gm_fine, gm_caricato,
    reale_inizio, origine, salvataggi, slot, motore), secondo le regole dell'intestazione: (le righe in ordine di inizio,
    {id: riga}, {id: id del padre}, {id: taglio che impone al padre, ('n', primo abbandonato) o ('gm', G)}). I salvataggi delle righe gia' viste stanno in un indice per minuto di gioco, e il padre per tempo
    di gioco si cerca a ritroso fermandosi al primo che va bene: il costo cresce di poco con le righe e i salvataggi."""
    ordine = sorted(righe, key=lambda x: (x['reale_inizio'] or '', x['id']))
    per_id = {b['id']: b for b in ordine}
    padre, taglio = {}, {}      # id -> id del padre; id -> ('n', primo abbandonato) o ('gm', G) che impone al padre
    punto = {}                  # id -> il punto G da cui la riga e' cominciata caricando (continua: quello della sua riga)
    salvati = {}                # gm -> [(indice della riga, n, slot, riga)] dei salvataggi delle righe gia' viste
    prima = []
    for i, b in enumerate(ordine):
        p = None
        if b['origine'] == 'continua':
            # la continuazione di un ramo diviso fra due partite: viene dopo la riga dello stesso ramo, senza tagli
            p = next((x for x in reversed(prima) if (x['s'], x['r']) == (b['s'], b['r'])
                      and (x['n_ultimo'] is None or b['n_primo'] is None or x['n_ultimo'] < b['n_primo'])), None)
            if p:
                padre[b['id']] = p['id']
                punto[b['id']] = punto.get(p['id'])
        else:
            G = b['gm_caricato'] if b['gm_caricato'] is not None else b['gm_inizio']
            punto[b['id']] = G
            if b['origine'] == 'nuova':
                pass                                 # una partita nuova non viene da nessun salvataggio: radice
            elif G is None:
                p = prima[-1] if prima else None     # senza tempo di gioco: segue l'ultima, senza tagli
                if p:
                    padre[b['id']] = p['id']
            else:
                migliore = None
                for j, n_sv, slot_sv, x in salvati.get(G, ()):
                    if legge_salvataggio(b, slot_sv):
                        if migliore is None or (j, n_sv) > migliore[0]:
                            migliore = ((j, n_sv), x, n_sv)
                if migliore:
                    p = migliore[1]
                    taglio[b['id']] = ('n', migliore[2] + 1)
                else:
                    # il padre per tempo di gioco: la piu' recente che comprende G, se no la piu' recente cominciata prima
                    dentro, prima_di = None, None
                    for x in reversed(prima):
                        if x['gm_inizio'] is None or x['gm_inizio'] > G:
                            continue
                        if prima_di is None:
                            prima_di = x
                        if G <= (x['gm_fine'] if x['gm_fine'] is not None else x['gm_inizio']):
                            dentro = x
                            break
                    p = dentro or prima_di
                    t = ('gm', G) if p else None
                    # un fratello (una riga cominciata caricando lo stesso punto G): tutto cio' che ha viene dopo il
                    # salvataggio, non puo' esserne l'origine. Il padre e' il suo, con il taglio che lui imponeva
                    visti = set()
                    while p is not None and p['origine'] in CARICAMENTI + ('continua',) and punto.get(p['id']) == G \
                            and p['id'] not in visti:
                        visti.add(p['id'])
                        t = taglio.get(p['id'])
                        p = per_id.get(padre.get(p['id']))
                    if p and t:
                        taglio[b['id']] = t
                if p:
                    padre[b['id']] = p['id']
        prima.append(b)
        for sv in b['salvataggi']:
            n_sv, gm_sv, slot_sv = (list(sv) + [None, None, None])[:3]
            if intero(n_sv) is not None and gm_sv is not None:
                salvati.setdefault(gm_sv, []).append((i, n_sv, slot_sv, b))
    return ordine, per_id, padre, taglio


def tagli_della_storia(righe):
    """Fin dove la storia della partita passa in ogni riga di rami: {id: taglio}, solo per le righe della catena dalla punta
    alla radice (le altre sono abbandonate per intero); il taglio e' None (tutta), ('n', primo progressivo abbandonato) o
    ('gm', ultimo minuto della storia). Come rami.abbandonato, ma anche quando dopo il taglio il registro non ha nessun
    evento: il diario puo' avere righe che il registro non ha (onda 3, Cronista.rivedi_annullate())."""
    ordine, per_id, padre, taglio = trova_padri(righe)
    esito, cur, dal_figlio = {}, (ordine[-1] if ordine else None), None
    while cur is not None and cur['id'] not in esito:
        esito[cur['id']] = dal_figlio
        dal_figlio = taglio.get(cur['id'])
        cur = per_id.get(padre.get(cur['id']))
    return esito


def calcola_albero(righe):
    """Per le righe di rami di una partita: {id: (padre, abbandonato, taglio_n, taglio_gm)} (vedi trova_padri())."""
    ordine, per_id, padre, taglio = trova_padri(righe)
    esito = {b['id']: (padre.get(b['id']), 1, None, None) for b in ordine}
    cur, dal_figlio, visti = (ordine[-1] if ordine else None), None, set()
    while cur is not None and cur['id'] not in visti:
        visti.add(cur['id'])
        ab, tn, tg = 0, None, None
        if dal_figlio:
            tipo, v = dal_figlio
            if tipo == 'n':
                if cur['n_primo'] is not None and v <= cur['n_primo']:
                    ab = 1
                elif cur['n_ultimo'] is None or v <= cur['n_ultimo']:
                    ab, tn = 2, v
            else:
                if cur['gm_inizio'] is not None and cur['gm_inizio'] > v:
                    ab = 1
                elif cur['gm_fine'] is None or cur['gm_fine'] > v:
                    ab, tg = 2, v
        esito[cur['id']] = (padre.get(cur['id']), ab, tn, tg)
        dal_figlio = taglio.get(cur['id'])
        cur = per_id.get(padre.get(cur['id']))
    return esito


def abbandonato(riga, n, gm):
    """L'evento (n, gm) della riga di rami e' abbandonato?"""
    ab = riga['abbandonato']
    if ab == 1:
        return 1
    if ab == 2:
        if riga['taglio_n'] is not None and n >= riga['taglio_n']:
            return 1
        if riga['taglio_gm'] is not None and gm is not None and gm > riga['taglio_gm']:
            return 1
    return 0


COLONNE_RAMI = ('id', 'partita', 's', 'r', 'gm_inizio', 'gm_fine', 'abbandonato', 'reale_inizio', 'reale_fine', 'n_primo',
                'n_ultimo', 'gm_caricato', 'origine', 'padre', 'taglio_n', 'taglio_gm', 'avatar', 'motore', 'eventi',
                'salvataggi', 'slot')
COLONNE_EVENTO = ('id', 'partita', 'sessione', 's', 'n', 'ms', 'gm', 'x', 'y', 'z', 'ramo', 'tipo', 'dati', 'stima', 'reale',
                  'abbandonato')


def riga_rami(r):
    d = dict(zip(COLONNE_RAMI, r))
    d['salvataggi'] = carica(d['salvataggi'], [])
    d['avatar_n'] = normale(d['avatar'])
    d['slot'] = dati_caricamento({'slot': d.get('slot')})[0]
    return d


def riga_che_copre(righe, n):
    """Fra le righe di rami di uno stesso (s, r), quella il cui intervallo [n_primo, n_ultimo] comprende n (la piu'
    avanti, se piu' d'una), o None."""
    scelta = None
    for x in righe:
        if (x['n_primo'] is None or x['n_primo'] <= n) and (x['n_ultimo'] is None or n <= x['n_ultimo']):
            if scelta is None or (x['n_primo'] or 0) > (scelta['n_primo'] or 0):
                scelta = x
    return scelta


class Registro:
    """La coda del registro per il cronista cr (cr.db, cr.privato, cr.partita, cr.avatar, cr.stato_mt...)."""

    def __init__(self, cr):
        self.cr = cr
        self.db = cr.db
        self.coda = os.path.join(cr.privato, CODA)
        self.archivio = os.path.join(cr.privato, ARCHIVIO)
        self.rami_sr = {}        # (s, r) -> righe di rami (dizionari), in ordine di n_primo
        self.t0 = {}             # s -> avvio stimato della sessione del motore (secondi dall'epoca)
        self.punta = {}          # partita -> id della sua ultima riga di rami cominciata (la punta dell'albero)
        self.aiuti = []          # (partita, istante) dei trucchi veri del giro: si segnano a giro riuscito
        self.detti = set()       # messaggi gia' stampati
        self.in_attesa = set()   # segmenti che aspettano uno stato (all'ultimo giro)
        self.arretrato = False   # all'ultimo giro la coda aveva piu' di quanto un giro smaltisce (giro())
        # le partite nuove del motore che aspettano la partita dal cronista: (s, r, n del 'caricamento' "nuova":1) ->
        # {avatar, mt (del segmento), gm, partita (None finche' il cronista non la sceglie: lega()), visto}. Restano in
        # memoria (non sono copie del database: dimentica() non le tocca); un cronista riavviato le ritrova rileggendo i
        # segmenti, che aspettano nella coda
        self.nuove = {}
        # i mondi nati da una partita nuova del motore (mondo(): (s, r)) che il cronista ha gia' dato a una partita con un
        # loro stato (lega_mondo()): -> {avatar, partita, visto}. La riga del loro 'caricamento' "nuova":1 va li', anche
        # se il segmento arriva dopo lo stato. In memoria come self.nuove
        self.mondi = {}
        try:
            os.makedirs(self.coda, mode=0o2750, exist_ok=True)
        except OSError:
            pass
        self.pulisci_archivio()

    def dimentica(self):
        """Dopo un rollback o un'unione, divisione, partita nuova: le copie in memoria delle righe di rami non valgono."""
        self.rami_sr, self.t0, self.punta = {}, {}, {}

    def di(self, messaggio):
        if len(self.detti) > 1000:
            self.detti = set()
        if messaggio not in self.detti:
            self.detti.add(messaggio)
            print('cronista: registro: %s' % messaggio, file=sys.stderr)

    # ----- la coda -----------------------------------------------------------------------------------------------------
    def apri_coda(self):
        try:
            return os.open(self.coda, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        except OSError:
            return None

    def elenco(self, dfd):
        """I segmenti nella coda: [(chiave d'ordine, nome, s, progressivo, mtime, futuro)], in ordine di sessione (il suo
        avvio, o il suo primo segmento) e di progressivo. Toglie le scritture a parte abbandonate da piu' di VECCHIO_TMP."""
        trovati, ora = [], time.time()
        with os.scandir(dfd) as it:
            for d in it:
                m = NOME_SEGMENTO.match(d.name)
                try:
                    st = d.stat(follow_symlinks=False)
                except OSError:
                    continue
                if m and stat.S_ISDIR(st.st_mode):
                    self.di('%s nella coda e\' una cartella: la lascio stare' % d.name)
                elif m:
                    # un file scritto «nel futuro» (un orologio sbagliato, una data impossibile) vale adesso: se no un
                    # ramo nuovo aspetterebbe il suo stato per sempre, e l'istante degli eventi uscirebbe dal calendario
                    futuro = st.st_mtime > ora + FUTURO
                    trovati.append((d.name, m.group(1), int(m.group(2)), ora if futuro else st.st_mtime, futuro))
                elif TMP_SEGMENTO.match(d.name) and stat.S_ISREG(st.st_mode) and ora - st.st_mtime > VECCHIO_TMP:
                    try:
                        os.unlink(d.name, dir_fd=dfd)
                    except OSError:
                        pass
        inizio = {}
        for nome, s, prog, mt, _ in trovati:
            inizio[s] = min(inizio.get(s, mt), self.t0.get(s, mt))
        return sorted(((inizio[s], s, prog), nome, s, prog, mt, futuro) for nome, s, prog, mt, futuro in trovati)

    def leggi(self, dfd, nome, s):
        try:
            fd = os.open(nome, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, dir_fd=dfd)
        except FileNotFoundError:
            return None
        except OSError as e:
            raise Malformato('non si apre (%s)' % (e.strerror or e))
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode):
                raise Malformato('non e\' un file regolare')
            if st.st_size > MAX_SEGMENTO:
                raise Malformato('troppo grande (%d byte)' % st.st_size)
            pezzi, letti = [], 0
            while True:
                b = os.read(fd, 1 << 20)
                if not b:
                    break
                letti += len(b)
                if letti > MAX_SEGMENTO:
                    raise Malformato('troppo grande')
                pezzi.append(b)
        finally:
            os.close(fd)
        return leggi_segmento(b''.join(pezzi), s)

    def scarta(self, dfd, nome, motivo):
        """Il segmento va fra gli scartati (o, se non si puo' spostare, via): il diario non si ferma."""
        self.di('segmento %s scartato: %s (in %s/%s/)' % (nome, motivo, CODA, SCARTATI))
        try:
            os.mkdir(SCARTATI, 0o2750, dir_fd=dfd)
        except FileExistsError:
            pass
        except OSError:
            pass
        try:
            sfd = os.open(SCARTATI, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=dfd)
        except OSError:
            sfd = None
        try:
            if sfd is not None:
                meta = nome
                for i in range(1, 100):
                    try:
                        os.stat(meta, dir_fd=sfd, follow_symlinks=False)
                    except FileNotFoundError:
                        break
                    meta = '%s.%d' % (nome, i)
                os.rename(nome, meta, src_dir_fd=dfd, dst_dir_fd=sfd)
                self.limita_scartati(sfd)
                return
        except OSError:
            pass
        finally:
            if sfd is not None:
                os.close(sfd)
        try:
            os.unlink(nome, dir_fd=dfd)
        except OSError:
            pass

    def limita_scartati(self, sfd):
        """Gli scartati sono al piu' MAX_SCARTATI: i piu' vecchi se ne vanno (un link si toglie, non cio' a cui punta)."""
        voci = []
        with os.scandir(sfd) as it:
            for d in it:
                try:
                    st = d.stat(follow_symlinks=False)
                except OSError:
                    continue
                if not stat.S_ISDIR(st.st_mode):
                    voci.append((st.st_mtime, d.name))
        for _, nome in sorted(voci)[:max(0, len(voci) - MAX_SCARTATI)]:
            try:
                os.unlink(nome, dir_fd=sfd)
            except OSError:
                pass

    # ----- il giro -----------------------------------------------------------------------------------------------------
    def giro(self, ultimo=False):
        """Assorbe la coda (vedi l'intestazione): una transazione, poi via i segmenti registrati. ultimo: il cronista si
        ferma, nessuno stato verra' piu' a dire la partita dei rami nuovi (la regola del nome, subito). Restituisce
        quanti eventi nuovi ha registrato."""
        if self.db.in_transaction:
            self.db.commit()         # il giro del cronista e' fermo fra due unita' gia' complete
        dfd = self.apri_coda()
        if dfd is None:
            return 0
        self.aiuti = []
        try:
            self.db.execute('BEGIN')     # una transazione per il giro; ogni segmento nel suo SAVEPOINT
            self.adotta_orfani()
            elenco = self.elenco(dfd)
            fatti, scartare, nuovi, eventi, toccate = [], [], 0, 0, set()
            limite = time.monotonic() + TEMPO_GIRO
            attesa = set()
            # la coda arretrata (piu' file di quanti un giro ne smaltisce): finche' ne resta, gli aggregati non chiudono
            # le battaglie per il tempo che passa (aggregati.passo(), rilievo 7 dell'audit del 15/12/2026)
            self.arretrato = len(elenco) > MAX_FILE_GIRO
            for _, nome, s, prog, mt, futuro in elenco[:MAX_FILE_GIRO]:
                if time.monotonic() > limite or eventi > MAX_EVENTI_GIRO:
                    self.arretrato = True
                    break
                try:
                    letto = self.leggi(dfd, nome, s)
                except Malformato as e:
                    self.conta(s, scartati=1)
                    scartare.append((nome, str(e)))
                    continue
                except Exception as e:
                    if grave(e):
                        raise
                    self.conta(s, scartati=1)
                    scartare.append((nome, 'illeggibile (%s: %s)' % (type(e).__name__, e)))
                    continue
                if letto is None:
                    continue             # sparito nel frattempo
                testata, evs, cattive, doppi = letto
                # il segmento nel suo SAVEPOINT: un errore dovuto ai suoi dati disfa solo lui, che va fra gli scartati
                self.db.execute('SAVEPOINT segmento')
                n_aiuti = len(self.aiuti)
                try:
                    # (un segmento «dal futuro» non puo' essere confermato da uno stato: la regola del nome, subito)
                    esito = self.assorbi(testata, evs, mt, ultimo or futuro, toccate)
                    if esito is not ATTENDI:
                        # 'persi': le perdite dopo il segmento precedente, da sommare; un segmento riletto (nessun
                        # evento nuovo: il cronista fermato fra il commit e la cancellazione) non le conta di nuovo
                        self.conta(s, segmenti=1, eventi=esito, doppi=doppi + len(evs) - esito,
                                   scartati=1 if cattive else 0, motore=testata['motore'], avatar=testata['avatar'],
                                   reale=istante(mt), persi=testata['persi'] if esito else 0)
                except Exception as e:
                    if grave(e):
                        raise
                    self.db.execute('ROLLBACK TO SAVEPOINT segmento')
                    self.db.execute('RELEASE SAVEPOINT segmento')
                    del self.aiuti[n_aiuti:]
                    self.dimentica()         # le copie in memoria (righe di rami, avvio della sessione) sono da rileggere
                    self.conta(s, scartati=1)
                    scartare.append((nome, 'non si registra (%s: %s)' % (type(e).__name__, e)))
                    continue
                self.db.execute('RELEASE SAVEPOINT segmento')
                if esito is ATTENDI:
                    attesa.add(nome)
                    continue
                eventi += len(evs)
                nuovi += esito
                if cattive:
                    scartare.append((nome, '%d righe illeggibili (le altre %d registrate)' % (cattive, len(evs))))
                else:
                    fatti.append(nome)
            self.in_attesa = attesa
            for p in toccate:
                # anche l'albero di ogni partita nel suo SAVEPOINT: un suo errore che non e' del database lascia i segni
                # di prima (si rifanno al prossimo cambiamento) e non ferma la coda
                self.db.execute('SAVEPOINT albero')
                try:
                    self.ricalcola_rami(p)
                except Exception as e:
                    if grave(e):
                        raise
                    self.db.execute('ROLLBACK TO SAVEPOINT albero')
                    self.dimentica()
                    self.di('albero dei rami della partita %s non ricalcolato (%s: %s)' % (p, type(e).__name__, e))
                self.db.execute('RELEASE SAVEPOINT albero')
            # gli aiuti dalla coda: un trucco vero (D6a) segna la partita
            for pid, reale in self.aiuti:
                self.cr.segna_aiuti(pid, reale, 'registro')
            self.aiuti = []
            self.db.commit()
            # le partite nuove che nessun segmento ha piu' chiesto da un pezzo (segmento scartato, sparito)
            ora = time.time()
            for k in [k for k, v in self.nuove.items()
                      if ora - v['visto'] > (VECCHIO_TMP if v['partita'] is not None else 2 * ATTESA_NUOVA)]:
                del self.nuove[k]
            for w in [w for w, v in self.mondi.items() if ora - v['visto'] > VECCHIO_TMP]:
                del self.mondi[w]
            # solo adesso, a commit fatto, i segmenti se ne vanno
            for nome in fatti:
                try:
                    os.unlink(nome, dir_fd=dfd)
                except OSError:
                    pass
            for nome, motivo in scartare:
                self.scarta(dfd, nome, motivo)
            return nuovi
        except BaseException:
            self.dimentica()
            self.aiuti = []
            raise
        finally:
            os.close(dfd)

    def conta(self, s, segmenti=0, eventi=0, doppi=0, scartati=0, motore=None, avatar=None, reale=None, persi=0):
        """La riga della sessione del motore in 'registri' ('persi': gli eventi che il motore dice di aver perso, a coda
        piena o per una scrittura fallita, dopo il segmento precedente: si sommano, come dice TELEMETRIA.md)."""
        self.db.execute('INSERT INTO registri (s, motore, avatar, t0, primo, ultimo, segmenti, eventi, doppi, scartati, persi) '
                        'VALUES (?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT (s) DO UPDATE SET segmenti=segmenti+excluded.segmenti, '
                        'eventi=eventi+excluded.eventi, doppi=doppi+excluded.doppi, scartati=scartati+excluded.scartati, '
                        'persi=persi+excluded.persi, '
                        'motore=COALESCE(excluded.motore, motore), avatar=COALESCE(excluded.avatar, avatar), '
                        't0=MIN(COALESCE(t0, excluded.t0), COALESCE(excluded.t0, t0)), '
                        'primo=MIN(COALESCE(primo, excluded.primo), COALESCE(excluded.primo, primo)), '
                        'ultimo=MAX(COALESCE(ultimo, excluded.ultimo), COALESCE(excluded.ultimo, ultimo))',
                        (s, motore, avatar, self.t0.get(s), reale, reale, segmenti, eventi, doppi, scartati, persi))

    def avvio_di(self, s, mt, evs):
        """L'avvio stimato della sessione del motore: il minimo, sui segmenti visti, di mtime - ms/1000 (il segmento si
        scrive al piu' un secondo dopo i suoi eventi, quindi ogni stima e' per eccesso). Ma 'ms' e' monotono e sta fermo
        mentre il PC e' sospeso, l'orologio no: una stima che supera l'avvio di piu' di SALTO_OROLOGIO secondi vuol dire
        un risveglio, e da quel segmento in poi l'avvio (per i 'reale' degli eventi) e' la stima nuova (rilievo 6
        dell'audit del 15/12/2026). Nella tabella registri resta il minimo: l'avvio vero."""
        if s not in self.t0:
            r = self.db.execute('SELECT t0 FROM registri WHERE s=?', (s,)).fetchone()
            if r and isinstance(r[0], (int, float)):
                self.t0[s] = r[0]
        ms = max((e['ms'] for e in evs if e['ms'] is not None), default=None)
        if ms is not None:
            stima = mt - ms / 1000.0
            t0 = self.t0.get(s)
            if t0 is None or stima < t0 or stima - t0 > SALTO_OROLOGIO:
                self.t0[s] = stima
        return self.t0.get(s)

    def righe_di(self, s, r):
        k = (s, r)
        if k not in self.rami_sr:
            self.rami_sr[k] = sorted((riga_rami(x) for x in self.db.execute(
                'SELECT %s FROM rami WHERE s=? AND r=?' % ', '.join(COLONNE_RAMI), (s, r))),
                key=lambda x: (x['n_primo'] if x['n_primo'] is not None else -1, x['id']))
        return self.rami_sr[k]

    def riga_per(self, righe, n):
        """La riga di rami a cui va il progressivo n: quella col piu' alto n_primo <= n (o la prima)."""
        scelta = None
        for x in righe:
            if x['n_primo'] is None or x['n_primo'] <= n:
                scelta = x
        return scelta or righe[0]

    def assorbi(self, testata, evs, mt, ultimo, toccate):
        """Gli eventi di un segmento nelle tabelle: quanti nuovi (ATTENDI se un ramo nuovo aspetta uno stato)."""
        s = testata['s']
        gruppi = {}
        for e in evs:
            gruppi.setdefault(e['r'], []).append(e)
        # prima si decide tutto, poi si scrive: un ramo che aspetta lascia il segmento intero nella coda
        piano = []
        nuove = {}               # n del 'caricamento' di una partita nuova che apre una riga -> la partita della riga
        for r in sorted(gruppi):
            ge = sorted(gruppi[r], key=lambda e: e['n'])
            tutte = self.righe_di(s, r)
            righe = tutte
            if r == testata['r']:
                righe = [x for x in righe if x['avatar_n'] == testata['avatar']]
            # le partite nuove del motore che aprono una riga (non ancora vista): la partita la sceglie il cronista
            for e in ge:
                if e_nuova(e) and not any(x['n_primo'] == e['n'] for x in tutte):
                    p = self.decidi_nuova((s, r, e['n']), testata['avatar'], e['gm'], mt, ultimo)
                    if p is ATTENDI:
                        return ATTENDI
                    nuove[e['n']] = p
            if righe:
                piano.append((r, ge, righe, None))
                continue
            if ge[0]['n'] in nuove:
                p = nuove[ge[0]['n']]
            else:
                gm = next((e['gm'] for e in ge if e['gm'] is not None), testata['gm'])
                p = self.decidi(testata['avatar'], gm, mt, ultimo)
                if p is ATTENDI:
                    return ATTENDI
            piano.append((r, ge, None, p))
        t0 = self.avvio_di(s, mt, evs)
        nuovi = 0
        for r, ge, righe, p in piano:
            if righe is None:
                righe = [self.nuova_riga(p, s, r, ge[0]['n'], testata, 'nuova' if ge[0]['n'] in nuove else 'caricamento')]
                self.nuove.pop((s, r, ge[0]['n']), None)
            per_riga, coda = {}, {}      # coda: id della riga -> (n, gm) dell'ultimo evento, registrato o di questo segmento
            for e in ge:
                x = self.riga_per(righe, e['n'])
                if x['id'] not in coda:
                    coda[x['id']] = (x['n_ultimo'], self.gm_ultimo(x))
                n_u, gm_u = coda[x['id']]
                if n_u is not None and e['n'] > n_u and x['n_primo'] is not None and e['n'] > x['n_primo'] \
                        and e['t'] == 'caricamento':
                    # un caricamento dentro una riga, dopo il suo primo evento (un motore che non ha cambiato ramo): da
                    # qui e' una riga a se', con il suo punto caricato; una partita nuova va dove l'ha decisa il cronista
                    if e['n'] in nuove:
                        x = self.nuova_riga(nuove[e['n']], s, r, e['n'], {'avatar': x['avatar'], 'motore': x['motore']},
                                            'nuova')
                        self.nuove.pop((s, r, e['n']), None)
                    else:
                        x = self.nuova_riga(x['partita'], s, r, e['n'], {'avatar': x['avatar'], 'motore': x['motore']},
                                            'caricamento')
                    righe = sorted(righe + [x], key=lambda y: (y['n_primo'] if y['n_primo'] is not None else -1, y['id']))
                elif n_u is not None and e['n'] > n_u and e['gm'] is not None and gm_u is not None and e['gm'] < gm_u:
                    # il tempo di gioco che torna indietro dopo l'ultimo evento del ramo: un caricamento che il motore non
                    # ha segnato (una partita nuova di una ScummVM di prima): un ramo a se'
                    x = self.nuova_riga(x['partita'], s, r, e['n'], {'avatar': x['avatar'], 'motore': x['motore']}, 'ritorno')
                    righe = sorted(righe + [x], key=lambda y: (y['n_primo'] if y['n_primo'] is not None else -1, y['id']))
                if x['n_ultimo'] is None or e['n'] > (coda.get(x['id'], (None,))[0] or -1):
                    coda[x['id']] = (e['n'], e['gm'] if e['gm'] is not None else coda.get(x['id'], (None, None))[1])
                per_riga.setdefault(x['id'], (x, []))[1].append(e)
            for riga, ee in per_riga.values():
                nuovi += self.scrivi(riga, ee, t0, mt, toccate)
        return nuovi

    def gm_ultimo(self, riga):
        """I minuti di gioco dell'ultimo evento registrato della riga (None se non si sa)."""
        if riga['n_ultimo'] is None:
            return None
        if riga.get('_gm_ultimo', (None,))[0] != riga['n_ultimo']:
            r = self.db.execute('SELECT gm FROM telemetria WHERE s=? AND n=?', (riga['s'], riga['n_ultimo'])).fetchone()
            riga['_gm_ultimo'] = (riga['n_ultimo'], r[0] if r else riga['gm_fine'])
        return riga['_gm_ultimo'][1]

    def decidi(self, avatar, gm, mt, ultimo):
        """La partita di un ramo nuovo (vedi l'intestazione): un id, None (orfano) o ATTENDI."""
        cr = self.cr
        st_mt = getattr(cr, 'stato_mt', None)
        if cr.partita is not None and normale(cr.avatar) == avatar and st_mt is not None and 0 <= st_mt - mt <= CONFERMA:
            return cr.partita
        if not ultimo and time.time() - mt < ATTESA:
            return ATTENDI
        return self.per_nome(avatar, gm)

    def decidi_nuova(self, chiave, avatar, gm, mt, ultimo):
        """La partita della riga che apre una partita nuova del motore (chiave (s, r, n) del suo 'caricamento' "nuova":1;
        vedi l'intestazione): quella che il cronista ha scelto, con uno stato dello stesso mondo (s, r) (lega_mondo(),
        anche prima che il segmento arrivasse) o con il primo stato scritto dopo il segmento (lega()); ATTENDI finche'
        non l'ha scelta (al piu' ATTESA_NUOVA secondi dal segmento), poi la partita vuota piu' recente con quel nome o
        None (orfana)."""
        v = self.nuove.get(chiave)
        if v is None:
            v = self.nuove[chiave] = {'avatar': avatar, 'mt': mt, 'gm': gm, 'partita': None}
        v['visto'] = time.time()
        w = self.mondi.get(chiave[:2])
        if v['partita'] is None and w is not None and w['avatar'] == avatar:
            v['partita'] = w['partita']      # il cronista ha gia' dato il suo mondo a una partita, con lo stato (lega_mondo())
        p = v['partita']
        if p is not None:
            if self.db.execute('SELECT 1 FROM partite WHERE id=? AND unita_in IS NULL', (p,)).fetchone():
                return p
            v['partita'] = None      # unita in un'altra nel frattempo: la sceglie di nuovo il cronista
            self.mondi.pop(chiave[:2], None)
        if not ultimo and time.time() - mt < ATTESA_NUOVA:
            return ATTENDI
        p = self.per_nome(avatar, gm, vuota=True)
        if p is None:
            self.di('la partita nuova %s/%d di %s non ha trovato la sua partita: resta orfana finche\' una partita vuota '
                    'di %s non diventa la corrente' % (chiave[0], chiave[1], avatar, avatar))
        return p

    def nuove_per(self, avatar, mt, gm):
        """Le partite nuove del motore (chiavi di self.nuove) che aspettano la partita e che lo stato dell'Avatar 'avatar'
        (come normale()), scritto a mt e a gm minuti di gioco, conferma: scritto dopo il segmento (entro ATTESA_NUOVA
        secondi) e al piu' MARGINE_NUOVA minuti di gioco dopo l'inizio della partita nuova (non un salvataggio caricato
        subito dopo). Le sceglie Cronista.scegli_partita(), che poi le lega(). Solo per gli stati che non dicono il loro
        mondo (mondo(): una ScummVM di prima); quelli che lo dicono vanno con lega_mondo()."""
        if mt is None:
            return []
        return [k for k, v in self.nuove.items() if v['partita'] is None and v['avatar'] == avatar
                and 0 <= mt - v['mt'] <= ATTESA_NUOVA and (v['gm'] is None or not gm or 0 <= gm - v['gm'] <= MARGINE_NUOVA)]

    def lega(self, chiave, partita):
        """La partita che il cronista ha scelto per una partita nuova del motore (a commit fatto: vedi Cronista.giro())."""
        if chiave in self.nuove:
            self.nuove[chiave]['partita'] = partita
            self.nuove[chiave]['visto'] = time.time()

    def lega_mondo(self, w, avatar, partita):
        """La partita che il cronista ha dato a uno stato del mondo w = (s, r) nato da una partita nuova del motore (vivo.json
        con "nuova":1: da_nuova()), per l'Avatar 'avatar' (come normale()): la riga del 'caricamento' "nuova":1 di quel
        ramo va li', che il segmento sia gia' in coda (lo si lega subito) o arrivi dopo lo stato (decidi_nuova()). A commit
        fatto (Cronista.giro()); ogni stato del mondo la rinnova."""
        ora = time.time()
        self.mondi[w] = {'avatar': avatar, 'partita': partita, 'visto': ora}
        for k, v in self.nuove.items():
            if k[:2] == w and v['avatar'] == avatar:
                v['partita'], v['visto'] = partita, ora

    def per_nome(self, avatar, gm, vuota=False):
        """La regola del solo nome (vedi l'intestazione). vuota: solo le partite vuote (Cronista.partita_vuota()), per la
        riga di una partita nuova del motore."""
        cr = self.cr
        cand = [(pid, ultimo, imp) for pid, av, ultimo, imp in
                self.db.execute('SELECT id, avatar, ultimo, impronta FROM partite WHERE unita_in IS NULL')
                if normale(av) == avatar]
        if vuota:
            cand = [c for c in cand if cr.partita_vuota(c[0])]
            gm = None
        if not cand:
            return None
        if gm is not None:
            dentro = [c for c in cand if self.comprende(c[0], carica(c[2], {}), gm)]
            if dentro:
                cand = dentro
        if any(c[0] == cr.partita for c in cand):
            return cr.partita
        return max(cand, key=lambda c: (c[1] or '', c[0]))[0]

    def comprende(self, pid, imp, gm):
        """Il tempo di gioco della partita (dal primo stato al piu' avanti visto) comprende gm, con MARGINE_GM."""
        m0 = minuti_del_gioco(imp.get('gioco')) or None
        r = self.db.execute("SELECT valore FROM memoria WHERE partita=? AND chiave='visto_fino'", (pid,)).fetchone()
        m1 = intero(carica(r[0], 0)) if r else None
        if m0 is None and not m1:
            return False
        return (m0 or m1) - MARGINE_GM <= gm <= (m1 or m0) + MARGINE_GM

    def nuova_riga(self, partita, s, r, n_primo, testata, origine, reale=None):
        riga = {'id': None, 'partita': partita, 's': s, 'r': r, 'gm_inizio': None, 'gm_fine': None, 'abbandonato': 0,
                'reale_inizio': reale, 'reale_fine': reale, 'n_primo': n_primo, 'n_ultimo': None, 'gm_caricato': None,
                'origine': origine, 'padre': None, 'taglio_n': None, 'taglio_gm': None, 'avatar': testata['avatar'],
                'motore': testata['motore'], 'eventi': 0, 'salvataggi': [], 'avatar_n': testata['avatar'], 'slot': None}
        riga['id'] = self.db.execute('INSERT INTO rami (partita, s, r, n_primo, origine, avatar, motore, reale_inizio, '
                                     'reale_fine) VALUES (?,?,?,?,?,?,?,?,?)',
                                     (partita, s, r, n_primo, origine, riga['avatar'], riga['motore'], reale, reale)).lastrowid
        lista = self.righe_di(s, r)
        if riga not in lista:
            lista.append(riga)
            lista.sort(key=lambda x: (x['n_primo'] if x['n_primo'] is not None else -1, x['id']))
        self.punta.pop(partita, None)
        if partita is None and origine != 'nuova':
            self.di('ramo %s/%d di %s senza partita: lo adottera\' la prima partita di %s' % (s, r, riga['avatar'],
                                                                                              riga['avatar']))
        return riga

    def sessione_di(self, partita, t):
        """La riga di 'sessioni' del cronista che comprende l'istante t (secondi) della partita, o None."""
        cr = self.cr
        if partita is None or t is None:
            return None
        if partita == cr.partita and cr.in_sessione and cr.sessione_id and t >= cr.inizio_sessione - 5:
            return cr.sessione_id
        r = self.db.execute('SELECT id FROM sessioni WHERE partita=? AND inizio<=? AND (fine IS NULL OR fine>=?) '
                            'ORDER BY inizio DESC, id DESC LIMIT 1', (partita, istante(t + 5), istante(t - 5))).fetchone()
        return r[0] if r else None

    def scrivi(self, riga, ee, t0, mt, toccate):
        """Gli eventi ee della riga di rami nella tabella, e la riga aggiornata: quanti nuovi."""
        reali = [(t0 + e['ms'] / 1000.0) if (t0 is not None and e['ms'] is not None) else mt for e in ee]
        sess = self.sessione_di(riga['partita'], sorted(reali)[len(reali) // 2])
        valori = [(riga['partita'], sess, e['s'], e['n'], e['ms'], e['gm'], e['x'], e['y'], e['z'], e['r'], e['t'],
                   e['dati'], e['stima'], istante(t), abbandonato(riga, e['n'], e['gm'])) for e, t in zip(ee, reali)]
        cur = self.db.executemany('INSERT OR IGNORE INTO telemetria (partita, sessione, s, n, ms, gm, x, y, z, ramo, tipo, '
                                  'dati, stima, reale, abbandonato) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', valori)
        nuovi = max(cur.rowcount, 0)
        # la riga di rami: estremi (idempotenti anche per un segmento riletto), punto caricato, salvataggi
        estremi = (riga['n_primo'], riga['n_ultimo'], riga['gm_inizio'], riga['gm_fine'])
        struttura = (riga['gm_caricato'], riga['slot'], riga['origine'], riga['reale_inizio'])
        salvataggi = len(riga['salvataggi'])
        prima = estremi + struttura + (riga['reale_fine'],)
        ns = [e['n'] for e in ee]
        gms = [e['gm'] for e in ee if e['gm'] is not None]
        riga['n_primo'] = min([x for x in (riga['n_primo'],) if x is not None] + ns)
        riga['n_ultimo'] = max([x for x in (riga['n_ultimo'],) if x is not None] + ns)
        if gms:
            riga['gm_inizio'] = min([x for x in (riga['gm_inizio'],) if x is not None] + gms)
            riga['gm_fine'] = max([x for x in (riga['gm_fine'],) if x is not None] + gms)
        r0, r1 = istante(min(reali)), istante(max(reali))
        riga['reale_inizio'] = min(x for x in (riga['reale_inizio'], r0) if x)
        riga['reale_fine'] = max(x for x in (riga['reale_fine'], r1) if x)
        if riga['origine'] in CARICAMENTI and riga['gm_caricato'] is None:
            # il punto caricato: l'evento 'caricamento' all'inizio del ramo (prima di ogni altro evento), con il suo slot
            # (conservato nella riga: l'evento puo' finire nell'archivio) e "nuova":1 per una partita nuova
            primo = ee[0] if ee[0]['n'] <= riga['n_primo'] else None
            if primo and primo['gm'] is not None and (primo['t'] == 'caricamento' or riga['origine'] == 'ritorno'):
                riga['gm_caricato'] = primo['gm']
                if primo['t'] == 'caricamento':
                    riga['slot'], nuova = dati_caricamento(carica(primo['dati'], {}))
                    riga['origine'] = 'nuova' if nuova else riga['origine']
        for e in ee:
            if e['t'] == 'salvataggio' and not any(sv[0] == e['n'] for sv in riga['salvataggi']):
                riga['salvataggi'].append([e['n'], e['gm'], dati_caricamento(carica(e['dati'], {}))[0]])
        if len(riga['salvataggi']) > MAX_SALVATAGGI:
            riga['salvataggi'] = sorted(riga['salvataggi'])[-MAX_SALVATAGGI:]
        riga['eventi'] += nuovi
        dopo_estremi = (riga['n_primo'], riga['n_ultimo'], riga['gm_inizio'], riga['gm_fine'])
        dopo_struttura = (riga['gm_caricato'], riga['slot'], riga['origine'], riga['reale_inizio'])
        nuovi_salvataggi = len(riga['salvataggi']) != salvataggi or (salvataggi == MAX_SALVATAGGI and any(
            e['t'] == 'salvataggio' for e in ee))
        if nuovi or nuovi_salvataggi or dopo_estremi + dopo_struttura + (riga['reale_fine'],) != prima:
            self.db.execute('UPDATE rami SET n_primo=?, n_ultimo=?, gm_inizio=?, gm_fine=?, gm_caricato=?, salvataggi=?, '
                            'reale_inizio=?, reale_fine=?, eventi=?, slot=?, origine=? WHERE id=?',
                            (riga['n_primo'], riga['n_ultimo'], riga['gm_inizio'], riga['gm_fine'], riga['gm_caricato'],
                             json.dumps(riga['salvataggi']), riga['reale_inizio'], riga['reale_fine'], riga['eventi'],
                             riga['slot'], riga['origine'], riga['id']))
            # l'albero si ricalcola solo se puo' cambiare: una riga nuova o un caricamento (struttura), un salvataggio,
            # gli estremi di una riga che non e' la punta (una coda arretrata). Gli eventi della punta, il gioco in corso,
            # non cambiano ne' i padri ne' i tagli: i loro segni vengono dalla riga (abbandonato() qui sopra)
            if riga['partita'] is not None and (nuovi_salvataggi or dopo_struttura != struttura or (
                    dopo_estremi != estremi and not self.e_punta(riga))):
                toccate.add(riga['partita'])
        # gli aiuti dalla coda: un trucco vero (D6a) segna la partita, a giro riuscito
        if riga['partita'] is not None and nuovi:
            for e, t in zip(ee, reali):
                if e['t'] == 'trucco' and not e['stima'] and trucco_vero(e):
                    self.aiuti.append((riga['partita'], istante(t)))
        return nuovi

    def e_punta(self, riga):
        """La riga e' la punta della sua partita (l'ultima cominciata, nell'ordine di calcola_albero())?"""
        p = riga['partita']
        if p not in self.punta:
            r = self.db.execute("SELECT id FROM rami WHERE partita=? ORDER BY COALESCE(reale_inizio, '') DESC, id DESC "
                                'LIMIT 1', (p,)).fetchone()
            self.punta[p] = r[0] if r else None
        return self.punta[p] == riga['id']

    # ----- orfani, rami e storia -----------------------------------------------------------------------------------------
    def adotta_orfani(self):
        """I rami senza partita dell'Avatar della partita corrente passano a lei. Una partita nuova del motore (una riga
        'nuova' orfana, e le righe che la seguono nel suo ramo) solo se la corrente e' vuota (Cronista.partita_vuota()):
        in una partita con una storia la sua radice la abbandonerebbe tutta; oppure se e' il mondo dell'ultimo stato che
        il cronista ha dato alla corrente (Cronista.mondo_nuovo: lo stato e la riga sono della stessa partita nuova)."""
        cr = self.cr
        if cr.partita is None or not cr.avatar:
            return
        orfani = [(i, s, r, n0, origine) for i, av, s, r, n0, origine in self.db.execute(
            'SELECT id, avatar, s, r, n_primo, origine FROM rami WHERE partita IS NULL') if normale(av) == normale(cr.avatar)]
        nuove = {}               # (s, r) -> il primo progressivo di una riga 'nuova' orfana
        for _, s, r, n0, origine in orfani:
            if origine == 'nuova' and (s, r) != getattr(cr, 'mondo_nuovo', None):
                nuove[(s, r)] = min(nuove.get((s, r), n0 or 0), n0 or 0)
        if nuove and not cr.partita_vuota(cr.partita):
            orfani = [o for o in orfani if not ((o[1], o[2]) in nuove and (o[3] or 0) >= nuove[(o[1], o[2])])]
        orfani = [(o[0], None) for o in orfani]
        if not orfani:
            return
        for i, _ in orfani:
            for s, r, n0, n1 in self.db.execute('SELECT s, r, n_primo, n_ultimo FROM rami WHERE id=?', (i,)).fetchall():
                self.db.execute('UPDATE telemetria SET partita=? WHERE partita IS NULL AND s=? AND ramo=? AND n BETWEEN ? AND ?',
                                (cr.partita, s, r, n0 if n0 is not None else 0, n1 if n1 is not None else 1 << 62))
            self.db.execute('UPDATE rami SET partita=? WHERE id=?', (cr.partita, i))
        self.dimentica()
        self.ricalcola_rami(cr.partita, forza=True)
        self.di('%d rami senza partita adottati dalla partita %d' % (len(orfani), cr.partita))

    def ricalcola_rami(self, partita, forza=False):
        """L'albero dei rami della partita e la storia (vedi l'intestazione): si riscrivono solo le righe che cambiano,
        con i segni di abbandono dei loro eventi (solo quelli che cambiano davvero). forza: i segni degli eventi si
        rifanno per tutte le righe, anche per quelle il cui albero non cambia (eventi rimessi nella tabella da
        ripristina(), passati da un'altra partita, adottati)."""
        if partita is None:
            return
        righe = [riga_rami(x) for x in self.db.execute('SELECT %s FROM rami WHERE partita=?' % ', '.join(COLONNE_RAMI),
                                                       (partita,))]
        if not righe:
            self.punta[partita] = None
            return
        per_id = {x['id']: x for x in righe}
        self.punta[partita] = max(righe, key=lambda x: (x['reale_inizio'] or '', x['id']))['id']
        cambiati = 0
        albero = forza           # l'albero (padri, segni, tagli) e' cambiato: i segni delle conversazioni si rifanno
        for i, (padre, ab, tn, tg) in calcola_albero(righe).items():
            x = per_id[i]
            uguale = (x['padre'], x['abbandonato'], x['taglio_n'], x['taglio_gm']) == (padre, ab, tn, tg)
            if uguale and not forza:
                continue
            if not uguale:
                albero = True
                self.db.execute('UPDATE rami SET padre=?, abbandonato=?, taglio_n=?, taglio_gm=? WHERE id=?',
                                (padre, ab, tn, tg, i))
            segno = ('CASE WHEN ?1 = 1 THEN 1 WHEN ?1 = 2 AND ((?2 IS NOT NULL AND n >= ?2) OR (?3 IS NOT NULL AND '
                     'gm IS NOT NULL AND gm > ?3)) THEN 1 ELSE 0 END')
            cambiati += max(0, self.db.execute(
                'UPDATE telemetria SET abbandonato = %s WHERE s=?4 AND ramo=?5 AND partita=?6 AND n BETWEEN ?7 '
                'AND ?8 AND abbandonato <> %s' % (segno, segno),
                (ab, tn, tg, x['s'], x['r'], partita, x['n_primo'] if x['n_primo'] is not None else 0,
                 x['n_ultimo'] if x['n_ultimo'] is not None else 1 << 62)).rowcount)
            for c in self.rami_sr.get((x['s'], x['r']), []):
                if c['id'] == i:
                    c.update(padre=padre, abbandonato=ab, taglio_n=tn, taglio_gm=tg)
        # le conversazioni della partita (F5.6b) prendono i segni nuovi, come gli eventi; e (onda 3) il cronista rivede
        # le righe del diario, i passi e i traguardi della partita (Cronista.rivedi_annullate(), dopo il giro)
        if albero:
            segni_conversazioni(self.db, partita)
            da_rivedere = getattr(self.cr, 'da_rivedere', None)
            if isinstance(da_rivedere, set):
                da_rivedere.add(partita)
        # gli aggregati della F5.6: con forza gli eventi sono arrivati da un'altra partita o dall'archivio (tutto da
        # rifare); se no, la storia cambia solo se qualche segno e' cambiato davvero
        if forza:
            sporca(self.db, partita, 'tutto')
        elif cambiati:
            sporca(self.db, partita, 'storia')

    # ----- richieste del sito: nuova, unisci, dividi --------------------------------------------------------------------
    def in_corso(self, partita):
        """Le righe di rami della partita che sono l'ultimo ramo della loro sessione del motore e hanno eventi da meno di
        VIVO secondi: quelle che il gioco sta ancora scrivendo."""
        soglia = istante(time.time() - VIVO)
        out = []
        for x in [riga_rami(r) for r in self.db.execute('SELECT %s FROM rami WHERE partita=?' % ', '.join(COLONNE_RAMI),
                                                         (partita,))]:
            if (x['reale_fine'] or '') < soglia:
                continue
            ultimo_r = self.db.execute('SELECT MAX(r) FROM rami WHERE s=?', (x['s'],)).fetchone()[0]
            ultima = self.db.execute('SELECT MAX(COALESCE(n_primo, -1)) FROM rami WHERE s=? AND r=?',
                                     (x['s'], x['r'])).fetchone()[0]
            if x['r'] == ultimo_r and (x['n_primo'] if x['n_primo'] is not None else -1) == ultima:
                out.append(x)
        return out

    def continua(self, x, partita, reale):
        """Una riga 'continua' del ramo di x per la partita: i progressivi dopo quelli gia' registrati vanno a lei."""
        self.nuova_riga(partita, x['s'], x['r'], (x['n_ultimo'] if x['n_ultimo'] is not None else x['n_primo'] or 0) + 1,
                        {'avatar': x['avatar'], 'motore': x['motore']}, 'continua', reale)

    def nuova(self, P, P2, corrente):
        """«Da adesso e' un'altra partita»: se P e' la corrente, i suoi rami in corso continuano in P2 (gli eventi gia'
        registrati restano a P)."""
        if corrente:
            for x in self.in_corso(P):
                self.continua(x, P2, adesso())
        self.dimentica()
        self.ricalcola_rami(P2)

    def unisci(self, A, B):
        """A confluisce in B: righe ed eventi (anche quelli archiviati, rimessi nella tabella) passano a B."""
        self.ripristina(A)
        self.ripristina(B)
        self.db.execute('UPDATE telemetria SET partita=? WHERE partita=?', (B, A))
        self.db.execute('UPDATE rami SET partita=? WHERE partita=?', (B, A))
        if con_stime(self.db):           # le uccisioni stimate (aggregati.py) seguono le partite come gli eventi
            self.db.execute('UPDATE stime_uccisioni SET partita=? WHERE partita=?', (B, A))
        self.dimentica()
        self.ricalcola_rami(B, forza=True)
        sporca(self.db, A, 'tutto')      # gli aggregati di A se ne vanno, quelli di B si rifanno
        sporca(self.db, B, 'tutto')

    def dividi(self, A, A2, e_reale, corrente):
        """Dall'istante e_reale gli eventi di A sono di A2: le righe di rami tutte dopo passano, quelle a cavallo si
        spezzano al primo evento da e_reale in poi (la seconda parte e' una riga 'continua' di A2); se A e' la corrente,
        i rami in corso continuano in A2 anche se non hanno eventi dopo e_reale. Poi la sessione di ogni evento spostato
        e' una di A2 (tel.dividi() ha gia' spostato e spezzato le sessioni), e i due alberi si ricalcolano."""
        self.ripristina(A)
        vivi = {x['id'] for x in self.in_corso(A)} if corrente else set()
        for x in [riga_rami(r) for r in self.db.execute('SELECT %s FROM rami WHERE partita=?' % ', '.join(COLONNE_RAMI),
                                                         (A,)).fetchall()]:
            n0 = x['n_primo'] if x['n_primo'] is not None else 0
            n1 = x['n_ultimo'] if x['n_ultimo'] is not None else 1 << 62
            k = self.db.execute('SELECT MIN(n) FROM telemetria WHERE partita=? AND s=? AND ramo=? AND n BETWEEN ? AND ? '
                                'AND reale>=?', (A, x['s'], x['r'], n0, n1, e_reale)).fetchone()[0]
            if k is None:
                if (x['reale_inizio'] or '') >= e_reale and x['eventi'] == 0 and x['n_ultimo'] is None:
                    self.db.execute('UPDATE rami SET partita=? WHERE id=?', (A2, x['id']))    # vuota, nata dopo E
                elif x['id'] in vivi:
                    self.continua(x, A2, e_reale)
                continue
            self.db.execute('UPDATE telemetria SET partita=? WHERE partita=? AND s=? AND ramo=? AND n BETWEEN ? AND ?',
                            (A2, A, x['s'], x['r'], k, n1))
            if k <= n0:
                self.db.execute('UPDATE rami SET partita=? WHERE id=?', (A2, x['id']))
                continue
            # a cavallo: A tiene [n0, k-1], A2 ha una riga nuova da k
            self.db.execute('INSERT INTO rami (partita, s, r, n_primo, n_ultimo, origine, avatar, motore, salvataggi) '
                            "VALUES (?,?,?,?,?,'continua',?,?,'[]')", (A2, x['s'], x['r'], k, x['n_ultimo'], x['avatar'],
                                                                       x['motore']))
            self.db.execute('UPDATE rami SET n_ultimo=? WHERE id=?', (k - 1, x['id']))
        for pid in (A, A2):
            self.riassumi(pid)
        # la sessione di ogni evento e' una della sua partita (quella che comprende l'evento), o nessuna
        self.db.execute('UPDATE telemetria SET sessione=(SELECT s2.id FROM sessioni s2 WHERE s2.partita=telemetria.partita '
                        'AND s2.inizio<=telemetria.reale AND (s2.fine IS NULL OR s2.fine>=telemetria.reale) '
                        'ORDER BY s2.inizio DESC, s2.id DESC LIMIT 1) WHERE partita IN (?, ?) AND sessione IS NOT NULL '
                        'AND NOT EXISTS (SELECT 1 FROM sessioni s3 WHERE s3.id=telemetria.sessione '
                        'AND s3.partita=telemetria.partita)', (A, A2))
        if con_stime(self.db):
            # le uccisioni stimate dall'istante E in poi passano ad A2, con la sessione della loro partita
            self.db.execute('UPDATE stime_uccisioni SET partita=? WHERE partita=? AND reale>=?', (A2, A, e_reale))
            self.db.execute('UPDATE stime_uccisioni SET sessione=(SELECT s2.id FROM sessioni s2 WHERE s2.partita='
                            'stime_uccisioni.partita AND s2.inizio<=stime_uccisioni.reale AND (s2.fine IS NULL OR '
                            's2.fine>=stime_uccisioni.reale) ORDER BY s2.inizio DESC, s2.id DESC LIMIT 1) WHERE partita IN '
                            '(?, ?) AND sessione IS NOT NULL AND NOT EXISTS (SELECT 1 FROM sessioni s3 WHERE '
                            's3.id=stime_uccisioni.sessione AND s3.partita=stime_uccisioni.partita)', (A, A2))
        self.dimentica()
        self.ricalcola_rami(A, forza=True)
        self.ricalcola_rami(A2, forza=True)
        sporca(self.db, A, 'tutto')
        sporca(self.db, A2, 'tutto')

    def riassumi(self, partita):
        """Gli estremi, i conteggi e i salvataggi delle righe di rami della partita, dagli eventi nella tabella (dopo una
        divisione); una riga senza eventi nella tabella resta com'e'."""
        for x in [riga_rami(r) for r in self.db.execute('SELECT %s FROM rami WHERE partita=?' % ', '.join(COLONNE_RAMI),
                                                         (partita,)).fetchall()]:
            n0 = x['n_primo'] if x['n_primo'] is not None else 0
            n1 = x['n_ultimo'] if x['n_ultimo'] is not None else 1 << 62
            r = self.db.execute('SELECT COUNT(*), MIN(n), MAX(n), MIN(gm), MAX(gm), MIN(reale), MAX(reale) FROM telemetria '
                                'WHERE partita=? AND s=? AND ramo=? AND n BETWEEN ? AND ?',
                                (partita, x['s'], x['r'], n0, n1)).fetchone()
            if not r[0]:
                continue
            salv = [[n, gm, carica(d, {}).get('slot')] for n, gm, d in self.db.execute(
                "SELECT n, gm, dati FROM telemetria WHERE partita=? AND s=? AND ramo=? AND n BETWEEN ? AND ? "
                "AND tipo='salvataggio' ORDER BY n", (partita, x['s'], x['r'], n0, n1))][-MAX_SALVATAGGI:]
            gc = x['gm_caricato']
            if x['origine'] == 'continua':
                gc = None
            self.db.execute('UPDATE rami SET eventi=?, n_primo=?, n_ultimo=?, gm_inizio=?, gm_fine=?, reale_inizio=?, '
                            'reale_fine=?, salvataggi=?, gm_caricato=? WHERE id=?',
                            (r[0], r[1], r[2], r[3], r[4], r[5], r[6], json.dumps(salv), gc, x['id']))

    # ----- archivio del grezzo (D4a) ------------------------------------------------------------------------------------
    def apri_archivio(self, crea=False):
        if crea:
            try:
                os.makedirs(self.archivio, mode=0o2750, exist_ok=True)
            except OSError:
                return None
        try:
            return os.open(self.archivio, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        except OSError:
            return None

    def archivia_finite(self, solo=None):
        """Archivia il grezzo delle partite finite e non in gioco (solo: una sola partita). Restituisce le partite
        archiviate. Ogni partita in una sua transazione; un errore si dice e non ferma nulla."""
        cr = self.cr
        if solo is not None:
            candidate = [solo]
        else:
            candidate = [r[0] for r in self.db.execute('SELECT DISTINCT partita FROM telemetria WHERE partita IS NOT NULL')]
        fatte = []
        for pid in candidate:
            if pid == cr.partita and cr.in_sessione:
                continue
            if not cr.ha_finale(pid):
                continue
            try:
                if self.archivia(pid):
                    fatte.append(pid)
            except (OSError, sqlite3.Error) as e:
                self.db.rollback()
                self.di('archivio della partita %d non riuscito per ora (%s)' % (pid, e))
        return fatte

    def archivia(self, pid):
        """Il grezzo della partita pid nel suo file (vedi l'intestazione): True se ha scritto qualcosa."""
        if self.db.in_transaction:
            self.db.commit()
        massimo = self.db.execute('SELECT MAX(id), COUNT(*) FROM telemetria WHERE partita=?', (pid,)).fetchone()
        if not massimo[1]:
            return False
        afd = self.apri_archivio(crea=True)
        if afd is None:
            raise OSError('la cartella %s non si apre' % self.archivio)
        nome = 'partita-%d.jsonl.gz' % pid
        tmp = '.%s.%d.tmp' % (nome, os.getpid())
        # il file che c'e' gia' si riprende solo se e' registrato per questa partita: uno senza la sua riga (rimesso nella
        # tabella da ripristina() prima di un'unione o di una divisione, o di un'archiviazione interrotta) ha le sue righe
        # nella tabella, forse passate a un'altra partita, e si riscrive da capo
        registrato = self.db.execute('SELECT righe FROM archivi_telemetria WHERE partita=? AND file=?', (pid, nome)).fetchone()
        try:
            vecchio = b''
            if registrato:
                try:
                    fd = os.open(nome, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=afd)
                    with os.fdopen(fd, 'rb') as f:
                        vecchio = f.read()
                except FileNotFoundError:
                    if intero(registrato[0]):
                        raise ArchivioRovinato("%s: il file registrato con %s eventi non c'e'" % (nome, registrato[0]))
            gia = set()
            if registrato:
                # rigoroso: a un file rovinato (o sparito, o con meno righe di quelle registrate) non si aggiunge un
                # membro: le righe restano nella tabella, archivia_finite() lo dice e riprova alla prossima occasione
                for d in righe_gz(vecchio, rigoroso=True, nome=nome):
                    gia.add((d.get('s'), d.get('n')))
                if len(gia) < (intero(registrato[0]) or 0):
                    raise ArchivioRovinato('%s: %d eventi invece dei %d archiviati' % (nome, len(gia), registrato[0]))
            buf = []
            cur = self.db.execute('SELECT %s FROM telemetria WHERE partita=? AND id<=? ORDER BY id' % ', '.join(COLONNE_EVENTO),
                                  (pid, massimo[0]))
            righe = 0
            while True:
                blocco = cur.fetchmany(5000)
                if not blocco:
                    break
                for r in blocco:
                    d = dict(zip(COLONNE_EVENTO, r))
                    if (d['s'], d['n']) in gia:
                        continue
                    d['dati'] = carica(d['dati'], {})
                    buf.append(json.dumps(d, ensure_ascii=False, separators=(',', ':')))
                    righe += 1
            nuovo = gzip.compress(('\n'.join(buf) + '\n').encode('utf-8'), mtime=0) if buf else b''
            contenuto = vecchio + nuovo
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o640, dir_fd=afd)
            with os.fdopen(fd, 'wb') as f:
                f.write(contenuto)
                f.flush()
                os.fsync(f.fileno())
            os.rename(tmp, nome, src_dir_fd=afd, dst_dir_fd=afd)
            os.fsync(afd)
        except BaseException:
            try:
                os.unlink(tmp, dir_fd=afd)
            except OSError:
                pass
            raise
        finally:
            os.close(afd)
        tot = len(gia) + righe
        # gli aggregati della F5.6 (aggregati.py) non hanno ancora sommato gli eventi oltre il loro segno 'hw' (il cronista
        # fermato fra la coda e il loro passo): la partita si rifa' da capo, leggendo l'archivio
        hw = self.db.execute("SELECT valore FROM aggregati WHERE chiave='hw'").fetchone() \
            if self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='aggregati'").fetchone() else None
        if hw is not None and (intero(carica(hw[0], 0)) or 0) < massimo[0]:
            sporca(self.db, pid, 'tutto')
        self.db.execute('DELETE FROM telemetria WHERE partita=? AND id<=?', (pid, massimo[0]))
        self.db.execute('DELETE FROM archivi_telemetria WHERE partita=? AND file=?', (pid, nome))
        self.db.execute('INSERT INTO archivi_telemetria (partita, file, righe, ultimo_id, reale, sha256) VALUES (?,?,?,?,?,?)',
                        (pid, nome, tot, massimo[0], adesso(), hashlib.sha256(contenuto).hexdigest()))
        self.db.commit()
        self.di('grezzo della partita %d archiviato in %s/%s (%d righe nuove)' % (pid, ARCHIVIO, nome, righe))
        return True

    def ripristina(self, pid):
        """Le righe archiviate della partita di nuovo nella tabella (prima di unirla o dividerla), con i loro id e il
        segno di abbandono di oggi (quello delle righe di rami, non quello scritto nel file); il file resta senza la sua
        riga di archivi_telemetria (la pulizia lo toglie, archivia() non lo riprende). Nella transazione di chi chiama,
        che poi ricalcola l'albero con forza=True."""
        voci = self.db.execute('SELECT id, file, righe FROM archivi_telemetria WHERE partita=?', (pid,)).fetchall()
        rami = rami_per_ramo(self.db, pid) if voci else {}
        for aid, nome, attese in voci:
            valori = []
            # tutte o nessuna: con un file troncato o rovinato le righe che non si leggono andrebbero perse (la riga di
            # archivi_telemetria si cancella e la pulizia toglie il file): l'unione o la divisione si rifiuta
            for d in righe_archivio(self.archivio, nome, attese):
                d['abbandonato'] = segno_di_oggi(rami, d)
                valori.append((d.get('id'), pid, d.get('sessione'), d.get('s'), d.get('n'), d.get('ms'), d.get('gm'), d.get('x'),
                               d.get('y'), d.get('z'), d.get('ramo'), d.get('tipo'),
                               json.dumps(d.get('dati') if isinstance(d.get('dati'), dict) else {}, ensure_ascii=False,
                                          separators=(',', ':')), d.get('stima') or 0, d.get('reale'), d.get('abbandonato') or 0))
            self.db.executemany('INSERT OR IGNORE INTO telemetria (id, partita, sessione, s, n, ms, gm, x, y, z, ramo, tipo, '
                                'dati, stima, reale, abbandonato) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                                [v for v in valori if v[3] is not None and v[4] is not None and v[11]])
            self.db.execute('DELETE FROM archivi_telemetria WHERE id=?', (aid,))

    def pulisci_archivio(self):
        """I file dell'archivio senza la loro riga in archivi_telemetria (un'archiviazione interrotta prima del commit, una
        partita ripristinata) si tolgono: le loro righe sono nella tabella."""
        afd = self.apri_archivio()
        if afd is None:
            return
        try:
            noti = {r[0] for r in self.db.execute('SELECT file FROM archivi_telemetria')}
            with os.scandir(afd) as it:
                nomi = [d.name for d in it]
            for nome in nomi:
                if (NOME_ARCHIVIO.match(nome) and nome not in noti) or (nome.startswith('.partita-') and nome.endswith('.tmp')):
                    try:
                        os.unlink(nome, dir_fd=afd)
                    except OSError:
                        pass
        except (OSError, sqlite3.Error):
            pass
        finally:
            os.close(afd)


def trucco_vero(e):
    """Un evento 'trucco' che fa la partita «con aiuti» (D6a): il motore scrive "aiuto":1 per la modalita' dio, il
    lancio illimitato e le voci del menu di Iolo che creano o cambiano, "aiuto":0 per il resto (aprire il menu di Iolo
    non e' barare); senza il campo vale come vero."""
    d = carica(e['dati'], {})
    return d.get('aiuto', 1) in (1, True)


class ArchivioRovinato(OSError):
    """Un file dell'archivio del grezzo che non si decomprime per intero: troncato (un membro senza la sua fine, per
    esempio scritto con il disco pieno) o con il flusso rovinato (zlib.error, CRC sbagliato)."""


def membri_gz(dati):
    """I testi dei membri gzip sani, uno per uno, e il motivo per cui il file non si legge per intero (None se si
    legge tutto). Un membro rovinato ferma la lettura: dopo, dove cominci il membro seguente non si sa."""
    testi = []
    resto = dati
    while resto:
        if resto[:1] == b'\0':
            resto = resto.lstrip(b'\0')         # zeri dopo l'ultimo membro (gzip li ammette)
            continue
        d = zlib.decompressobj(16 + zlib.MAX_WBITS)
        try:
            testo = d.decompress(resto)
        except zlib.error as e:
            return testi, 'membro %d rovinato (%s)' % (len(testi) + 1, e)
        if not d.eof:
            return testi, 'membro %d troncato' % (len(testi) + 1)
        testi.append(testo)
        resto = d.unused_data
    return testi, None


def righe_gz(dati, rigoroso=False, nome=''):
    """Le righe JSON (dizionari) di un file .jsonl.gz, anche di piu' membri; le righe rotte si saltano. Un file che
    non si decomprime per intero: con rigoroso solleva ArchivioRovinato prima di dare una riga (chi rifa' gli aggregati,
    chi rimette le righe nella tabella o vi aggiunge un membro non deve credere che gli eventi siano di meno); senza, da'
    le righe dei membri sani che vengono prima del guasto."""
    testi, guasto = membri_gz(dati)
    if guasto and rigoroso:
        raise ArchivioRovinato('%s: %s' % (nome or 'archivio', guasto))
    for testo in testi:
        for riga in testo.decode('utf-8', 'replace').split('\n'):
            if riga.strip():
                try:
                    d = json.loads(riga)
                except ValueError:
                    continue
                if isinstance(d, dict):
                    yield d


def eventi_archiviati_file(cartella, nome, rigoroso=False):
    """Le righe del file dell'archivio (righe_gz(); rigoroso: un file rovinato solleva ArchivioRovinato, che e' un
    OSError come il file che manca)."""
    fd = os.open(os.path.join(cartella, nome), os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    with os.fdopen(fd, 'rb') as f:
        dati = f.read()
    yield from righe_gz(dati, rigoroso, nome)


def righe_archivio(cartella, nome, attese=None):
    """Tutte le righe del file dell'archivio, o nessuna: ArchivioRovinato se il file non si decomprime per intero o se
    ha meno eventi diversi (s, n) di quanti l'archivio ne ha registrati (attese: archivi_telemetria.righe; un file
    vuoto o tagliato al confine di un membro si decomprime senza errori)."""
    righe = list(eventi_archiviati_file(cartella, nome, rigoroso=True))
    if attese:
        n = len({(d.get('s'), d.get('n')) for d in righe})
        if n < attese:
            raise ArchivioRovinato('%s: %d eventi invece dei %d archiviati' % (nome, n, attese))
    return righe


def rami_per_ramo(db, partita):
    """Le righe di rami della partita per (s, r)."""
    out = {}
    for r in db.execute('SELECT %s FROM rami WHERE partita=?' % ', '.join(COLONNE_RAMI), (partita,)):
        x = riga_rami(r)
        out.setdefault((x['s'], x['r']), []).append(x)
    return out


def segno_di_oggi(rami, d):
    """Il segno di abbandono di un evento archiviato (dizionario con s, ramo, n, gm) secondo le righe di rami di oggi
    (rami_per_ramo()); senza una riga che lo copra, quello scritto nel file."""
    n = d.get('n')
    x = riga_che_copre(rami.get((d.get('s'), d.get('ramo')), ()), n) if intero(n) is not None else None
    if x is None:
        return 1 if d.get('abbandonato') in (1, True) else 0
    return abbandonato(x, n, d.get('gm') if intero(d.get('gm')) is not None else None)


def eventi_archiviati(db, privato, partita):
    """Gli eventi archiviati della partita (dizionari con le colonne di 'telemetria', 'dati' gia' decodificato), senza
    doppioni (s, n) e senza quelli che sono di nuovo nella tabella: per le aggregazioni della F5.6, insieme a quelli della
    tabella. La partita e' quella della riga di archivi_telemetria; 'abbandonato' e' quello che dicono oggi le righe di
    rami (un caricamento dopo l'archivio puo' aver cambiato i tagli), non quello scritto nel file."""
    cartella = os.path.join(privato, ARCHIVIO)
    visti = set()
    rami = None
    for (nome,) in db.execute('SELECT file FROM archivi_telemetria WHERE partita=? ORDER BY id', (partita,)).fetchall():
        try:
            righe = list(eventi_archiviati_file(cartella, nome, rigoroso=True))
        except ArchivioRovinato as e:
            print('registro: archivio %s: si danno solo le righe dei membri sani' % e, file=sys.stderr)
            try:
                righe = list(eventi_archiviati_file(cartella, nome))
            except OSError:
                continue
        except OSError:
            continue
        if rami is None:
            rami = rami_per_ramo(db, partita)
        for d in righe:
            k = (d.get('s'), d.get('n'))
            if k in visti:
                continue
            visti.add(k)
            if db.execute('SELECT 1 FROM telemetria WHERE s=? AND n=?', k).fetchone():
                continue
            d['partita'] = partita
            d['abbandonato'] = segno_di_oggi(rami, d)
            yield d


# ----- le conversazioni (F5.6b; vedi l'intestazione) ------------------------------------------------------------------------
CONVERSAZIONI = 'conversazioni'          # privato/conversazioni/ (gli scartati in privato/conversazioni/scartati/)
NOME_CONV = re.compile(r'^CONV-([A-Za-z0-9][A-Za-z0-9_-]{0,63})-(\d{6,12})\.json\Z')
TMP_CONV = re.compile(r'^\.?CONV-[A-Za-z0-9_-]{1,90}\.json\.tmp\Z')
MAX_CONV = 4 << 20               # byte di un file: una conversazione lunghissima sta sotto i 200 KB
MAX_RIGHE_CONV = 5000
MAX_TESTO_RIGA = 4000            # caratteri di una riga (il resto si taglia)
MAX_PAROLA = 40
MAX_PAROLE = 500                 # parole di un elenco (chieste, evidenziate di una riga...)
MAX_CONV_GIRO = 500              # file per giro (e al piu' TEMPO_GIRO secondi)
ATTESA_EVENTO = 10               # secondi che una conversazione aspetta il suo 'dialogo_fine' nel registro
ATTESA_CONV = ATTESA_NUOVA + 30  # secondi che aspetta una riga di rami del suo ramo, o uno stato del suo mondo
VICINO_MS = 3000                 # millisecondi al piu' fra la fine della conversazione e il suo 'dialogo_fine'
CHI = ('png', 'avatar', 'narratore')
SEGNI = ' \t\n.,;:!?"\'«»()[]<>*@#'


def pulisci(t, massimo=None):
    """Un testo che SQLite e il sito prendono: niente surrogati isolati ne' caratteri di controllo (tranne a capo e
    tabulazione), al piu' 'massimo' caratteri."""
    if not isinstance(t, str):
        return ''
    if massimo is not None:
        t = t[:massimo]
    return ''.join(c for c in t if c in '\n\t' or (0x20 <= ord(c) and ord(c) != 0x7f and not 0xd800 <= ord(c) <= 0xdfff))


def per_cercare(t):
    """Il testo per la ricerca: minuscolo e senza accenti (NFD senza i segni combinanti). E' anche il confronto del
    motore fra le parole (plain_text() di misc/telemetry.cpp: le lettere accentate come vocali semplici)."""
    return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if not unicodedata.combining(c))


def chiede(forme, chiavi, w):
    """La parola evidenziata w (forma_parola()) e' chiesta in una conversazione con le domande 'forme' (forme piane:
    per_cercare(forma_parola())) e le liste di parole chiave che hanno avuto risposta 'chiavi': una domanda che comincia
    con le sue prime quattro lettere, o una lista con una parola chiave (non «*») con cui la parola comincia (un sinonimo,
    una parola chiave piu' corta: «lun» per «lune»). E' conv_asked() di misc/telemetry.cpp."""
    p = per_cercare(w)
    k = p[:4]
    if any(a.startswith(k) for a in forme):
        return True
    for lista in chiavi:
        for c in lista.split(','):
            c = per_cercare(c.strip())
            if c and c != '*' and p.startswith(c):
                return True
    return False


def forma_parola(w):
    """Una parola come si conta in parole_png: minuscola, senza spazi e segni ai bordi; None se vuota, troppo lunga, un
    numero o una lettera sola (le risposte a un tasto, «s» e «n»)."""
    if not isinstance(w, str):
        return None
    w = ' '.join(pulisci(w, MAX_PAROLA * 2).lower().strip(SEGNI).split())
    if len(w) < 2 or len(w) > MAX_PAROLA or w.isdigit():
        return None
    return w


def parole_di(v):
    """Un elenco di parole del file (testi), senza doppioni, al piu' MAX_PAROLE."""
    out = []
    for w in v if isinstance(v, list) else []:
        if isinstance(w, str):
            w = pulisci(w, MAX_PAROLA * 2).strip()
            if w and len(w) <= MAX_PAROLA and w not in out:
                out.append(w)
                if len(out) >= MAX_PAROLE:
                    break
    return out


def leggi_conversazione(dati, nome_s, nome_n):
    """La conversazione controllata dai byte di un file CONV (Malformato se non va): un dizionario con s, n, r, npc,
    script (None se manca, o se e' npc), avatar (come normale()), avatar_json, i numeri (None se mancano o non sono
    interi), righe pulite, chieste,
    evidenziate, non_chieste e 'cattive' (le righe scartate)."""
    try:
        c = json.loads(dati.decode('utf-8'))
    except (UnicodeDecodeError, ValueError, RecursionError):
        raise Malformato('illeggibile')
    if not isinstance(c, dict):
        raise Malformato('non e\' un oggetto JSON')
    if c.get('s') != nome_s:
        raise Malformato('la sessione non e\' quella del nome del file')
    if intero(c.get('n')) is None or c['n'] != nome_n:
        raise Malformato('il progressivo non e\' quello del nome del file')
    r = c.get('r')
    if intero(r) is None or not 0 <= r < 1 << 31:
        raise Malformato('senza ramo')
    npc = c.get('npc')
    if intero(npc) is None or not 0 <= npc < 1 << 16:
        raise Malformato('senza PNG')
    if not isinstance(c.get('avatar'), str) or len(c['avatar']) > 64:
        raise Malformato('senza avatar')
    if not isinstance(c.get('righe'), list):
        raise Malformato('senza righe')
    if len(c['righe']) > MAX_RIGHE_CONV:
        raise Malformato('troppe righe (%d)' % len(c['righe']))
    # lo script che parla, solo se e' diverso da npc (le guardie e i fuochi fatui, attori temporanei): un valore che non
    # si legge vale come assente (parla lo script di npc), non scarta la conversazione
    script = c.get('script')
    script = script if intero(script) is not None and 0 <= script < 1 << 16 and script != npc else None
    out = {'s': nome_s, 'n': nome_n, 'r': r, 'npc': npc, 'script': script, 'avatar': normale(c['avatar']),
           'avatar_json': pulisci(c['avatar'])}
    for k in ('ms_inizio', 'ms_fine'):
        out[k] = c[k] if intero(c.get(k)) is not None and 0 <= c[k] < MAX_MS else None
    for k in ('gm_inizio', 'gm_fine'):
        out[k] = c[k] if ms_valido(c.get(k)) else None
    for k in ('x', 'y', 'z'):
        out[k] = c[k] if intero(c.get(k)) is not None and abs(c[k]) < 1 << 31 else None
    if out['ms_inizio'] is not None and out['ms_fine'] is not None and out['ms_fine'] < out['ms_inizio']:
        out['ms_inizio'] = out['ms_fine']
    if out['gm_inizio'] is None:
        out['gm_inizio'] = out['gm_fine']
    if out['gm_fine'] is None:
        out['gm_fine'] = out['gm_inizio']
    righe, cattive, chieste, evidenziate, chiavi = [], 0, [], [], []
    for x in c['righe']:
        if not isinstance(x, dict) or x.get('chi') not in CHI or not isinstance(x.get('testo'), str):
            cattive += 1
            continue
        riga = {'chi': x['chi'], 'testo': pulisci(x['testo'], MAX_TESTO_RIGA)}
        p = x.get('parola')
        if isinstance(p, str) and pulisci(p, MAX_PAROLA * 2).strip():
            riga['parola'] = pulisci(p, MAX_PAROLA * 2).strip()[:MAX_PAROLA]
            if riga['parola'] not in chieste and len(chieste) < MAX_PAROLE:
                chieste.append(riga['parola'])
        # la risposta a una domanda (1: una parola chiave del copione l'ha presa) e la lista di parole chiave che
        # l'ha presa ("lavo,occu"), come le scrive il motore
        if x.get('risposta') in (0, 1, True, False) and not isinstance(x.get('risposta'), float):
            riga['risposta'] = 1 if x['risposta'] in (1, True) else 0
        if isinstance(x.get('chiavi'), str) and pulisci(x['chiavi'], 256).strip():
            riga['chiavi'] = pulisci(x['chiavi'], 256).strip()
            if riga.get('risposta') == 1 and riga['chiavi'] not in chiavi and len(chiavi) < MAX_PAROLE:
                chiavi.append(riga['chiavi'])
        ev = parole_di(x.get('evidenziate'))
        if ev:
            riga['evidenziate'] = ev
            for w in ev:
                if w not in evidenziate and len(evidenziate) < MAX_PAROLE:
                    evidenziate.append(w)
        righe.append(riga)
    for w in parole_di(c.get('chieste')):
        if w not in chieste and len(chieste) < MAX_PAROLE:
            chieste.append(w)
    domande = c.get('domande') if intero(c.get('domande')) is not None and 0 <= c['domande'] < 1 << 31 else \
        sum(1 for x in righe if x['chi'] == 'avatar' and 'parola' in x)
    out.update(righe=righe, cattive=cattive, chieste=chieste, evidenziate=evidenziate, chiavi=chiavi, domande=domande,
               non_chieste=parole_di(c.get('evidenziate_non_chieste')),
               interrotta=1 if c.get('interrotta') in (1, True) else 0, troncata=1 if c.get('troncata') in (1, True) else 0,
               persi=c['persi'] if intero(c.get('persi')) is not None and 0 < c['persi'] < 1 << 31 else 0)
    return out


def segno_conversazione(riga, n, gm):
    """Il segno di abbandono (0/1) di una conversazione nella riga di rami 'riga' (come abbandonato()), con n il
    progressivo del suo evento (None se non si sa: conta solo il taglio per minuti di gioco)."""
    if riga is None:
        return 0
    if riga['abbandonato'] == 1:
        return 1
    if riga['abbandonato'] == 2:
        if riga['taglio_n'] is not None and n is not None and n >= riga['taglio_n']:
            return 1
        if riga['taglio_gm'] is not None and gm is not None and gm > riga['taglio_gm']:
            return 1
    return 0


def riga_della_conversazione(righe, n):
    """Fra le righe di rami di un ramo (s, r), quella della conversazione: quella che comprende il progressivo n del suo
    evento, o, senza (n None o fuori da tutte), l'ultima cominciata."""
    if not righe:
        return None
    x = riga_che_copre(righe, n) if n is not None else None
    return x or max(righe, key=lambda y: (y['n_primo'] if y['n_primo'] is not None else -1, y['id']))


def con_conversazioni(db):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='conversazioni'").fetchone() is not None


# l'interlocutore di una conversazione: lo script che parla. E' quello di npc, tranne per gli attori temporanei (oltre
# 200), che parlano con lo script della loro specie (Converse::get_script_num(): 202 le guardie, 201 i fuochi fatui; il
# file CONV lo dice in 'script' solo quando e' diverso da npc). Lo stesso attore temporaneo puo' essere oggi una guardia e
# domani un fuoco fatuo: le parole (parole_png) e i conteggi per PNG vanno per interlocutore (TELEMETRIA.md §8.3)
SQL_INTERLOCUTORE = 'COALESCE(script, npc)'


def interlocutore(npc, script):
    """Lo script che parla in una conversazione con l'attore npc (script None: quello di npc)."""
    return script if script is not None else npc


def sql_interlocutore(db):
    """L'espressione SQL dell'interlocutore per la tabella conversazioni di db: 'npc' in una cronaca senza la colonna
    'script' (letta in sola lettura prima della migrazione)."""
    try:
        colonne = {r[1] for r in db.execute('PRAGMA table_info(conversazioni)')}
    except sqlite3.Error:
        colonne = set()
    return SQL_INTERLOCUTORE if 'script' in colonne else 'npc'


def segni_conversazioni(db, partita):
    """Riga di rami (colonna 'ramo') e segno di abbandono delle conversazioni della partita, dalle righe di rami di oggi
    (dopo un caricamento, un salvataggio che sposta un taglio, un'unione o una divisione): si scrivono solo quelli che
    cambiano. Restituisce quante conversazioni sono cambiate."""
    if partita is None or not con_conversazioni(db):
        return 0
    rami = rami_per_ramo(db, partita)
    cambiate = 0
    for cid, s, r, n_ev, gm, ramo, ab in db.execute(
            'SELECT id, s, r, n_evento, gm_fine, ramo, abbandonata FROM conversazioni WHERE partita=?', (partita,)).fetchall():
        x = riga_della_conversazione(rami.get((s, r)), n_ev)
        if x is None:
            continue
        nuovo = (str(x['id']), segno_conversazione(x, n_ev, gm))
        if nuovo != (ramo, ab):
            db.execute('UPDATE conversazioni SET ramo=?, abbandonata=? WHERE id=?', nuovo + (cid,))
            cambiate += 1
    return cambiate


def ricostruisci_parole(db, partita, npc=None):
    """Le righe di parole_png della partita (di un solo interlocutore, con npc: interlocutore()) da capo, dalle sue
    conversazioni (parole_contate())."""
    if partita is None or not con_conversazioni(db):
        return
    db.execute('DELETE FROM parole_png WHERE partita=?' + (' AND npc=?' if npc is not None else ''),
               (partita,) + ((npc,) if npc is not None else ()))
    db.executemany('INSERT OR REPLACE INTO parole_png (partita, npc, parola, chiesta, vista, prima_reale) '
                   'VALUES (?,?,?,?,?,?)', [(partita, n_png, w) + x for n_png, righe in parole_contate(db, partita, npc).items()
                                            for w, x in righe.items()])


def parole_contate(db, partita, npc=None, vive=False):
    """{interlocutore: {parola: (conversazioni in cui e' chiesta, in cui e' evidenziata, la prima volta)}} delle
    conversazioni della partita (vedi l'intestazione), di un solo interlocutore con npc: le conversazioni con gli attori
    temporanei vanno con il loro script, cosi' le parole delle guardie non si mescolano a quelle dei fuochi fatui. Con vive
    solo quelle che stanno nella storia, senza i tratti abbandonati (onda 4: il taccuino delle parole, storia.py)."""
    chi = sql_interlocutore(db)
    cond_c, par = 'partita=?', [partita]
    if npc is not None:
        cond_c += ' AND %s=?' % chi
        par.append(npc)
    if vive:
        cond_c += ' AND abbandonata=0'
    per_png = {}
    for n_png, reale, ch, ev, kk in db.execute('SELECT %s AS chi, reale_inizio, chieste, evidenziate, chiavi FROM '
                                               'conversazioni WHERE %s ORDER BY chi, reale_inizio, id' % (chi, cond_c),
                                               par):
        if n_png is not None:
            per_png.setdefault(n_png, []).append((reale, carica(ch, []), carica(ev, []),
                                                  [x for x in carica(kk, []) if isinstance(x, str)]))

    def prima_di(*v):
        v = [x for x in v if isinstance(x, str)]
        return min(v) if v else None
    fuori = {}
    for n_png, convs in per_png.items():
        viste = {}           # parola evidenziata -> [conversazioni, prima]
        chieste = []         # per conversazione: (forme chieste, forme piane, liste di parole chiave, reale)
        for reale, ch, ev, kk in convs:
            for w in {forma_parola(x) for x in ev} - {None}:
                v = viste.setdefault(w, [0, None])
                v[0] += 1
                v[1] = prima_di(v[1], reale)
            forme = {forma_parola(x) for x in ch} - {None}
            chieste.append((forme, {per_cercare(a) for a in forme}, kk, reale))
        righe = {}
        for w, (nv, prima) in viste.items():
            dove = [reale for _f, piane, kk, reale in chieste if chiede(piane, kk, w)]
            righe[w] = (len(dove), nv, prima_di(prima, *dove))
        # le parole chieste che nessuna evidenziata comprende: una riga per le prime quattro lettere (senza accenti), con
        # la forma chiesta piu' spesso (a parita', la prima in ordine alfabetico)
        piane_viste = [per_cercare(w)[:4] for w in viste]
        libere = {}          # chiave -> [{forma: volte}, conversazioni, prima]
        for forme, _p, _kk, reale in chieste:
            per_chiave = {}
            for a in sorted(forme):
                pa = per_cercare(a)
                if not any(pa.startswith(k) for k in piane_viste):
                    per_chiave.setdefault(pa[:4], []).append(a)
            for k, aa in per_chiave.items():
                x = libere.setdefault(k, [{}, 0, None])
                for a in aa:
                    x[0][a] = x[0].get(a, 0) + 1
                x[1] += 1
                x[2] = prima_di(x[2], reale)
        for k, (forme, nc, prima) in libere.items():
            w = min(forme, key=lambda a: (-forme[a], a))
            if w not in righe:
                righe[w] = (nc, 0, prima)
        fuori[n_png] = righe
    return fuori


def sposta_fra_scartati(dfd, nome):
    """Il file della cartella dfd va in scartati/ (con un suffisso se il nome c'e' gia'; al piu' MAX_SCARTATI file, i piu'
    vecchi se ne vanno), o, se non si puo' spostare, via."""
    try:
        os.mkdir(SCARTATI, 0o2750, dir_fd=dfd)
    except OSError:
        pass
    try:
        sfd = os.open(SCARTATI, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=dfd)
    except OSError:
        sfd = None
    try:
        if sfd is not None:
            meta = nome
            for i in range(1, 100):
                try:
                    os.stat(meta, dir_fd=sfd, follow_symlinks=False)
                except FileNotFoundError:
                    break
                meta = '%s.%d' % (nome, i)
            os.rename(nome, meta, src_dir_fd=dfd, dst_dir_fd=sfd)
            voci = []
            with os.scandir(sfd) as it:
                for d in it:
                    try:
                        st = d.stat(follow_symlinks=False)
                    except OSError:
                        continue
                    if not stat.S_ISDIR(st.st_mode):
                        voci.append((st.st_mtime, d.name))
            for _, vecchio in sorted(voci)[:max(0, len(voci) - MAX_SCARTATI)]:
                try:
                    os.unlink(vecchio, dir_fd=sfd)
                except OSError:
                    pass
            return
    except OSError:
        pass
    finally:
        if sfd is not None:
            os.close(sfd)
    try:
        os.unlink(nome, dir_fd=dfd)
    except OSError:
        pass


class Conversazioni:
    """La cartella delle conversazioni per il cronista cr (cr.db, cr.privato, cr.registro, cr.partita, cr.avatar,
    cr.prec): vedi l'intestazione."""

    def __init__(self, cr):
        self.cr = cr
        self.db = cr.db
        self.cartella = os.path.join(cr.privato, CONVERSAZIONI)
        self.detti = set()
        self.in_attesa = set()       # file che aspettano (all'ultimo giro)
        self.incompleti = None       # id delle conversazioni senza partita o senza riga di rami (None: da rileggere)
        try:
            os.makedirs(self.cartella, mode=0o2750, exist_ok=True)
        except OSError:
            pass

    def dimentica(self):
        """Dopo un rollback: l'elenco delle conversazioni da completare si rilegge."""
        self.incompleti = None

    def di(self, messaggio):
        if len(self.detti) > 1000:
            self.detti = set()
        if messaggio not in self.detti:
            self.detti.add(messaggio)
            print('cronista: conversazioni: %s' % messaggio, file=sys.stderr)

    def elenco(self, dfd):
        """[(chiave d'ordine, nome, s, n, mtime, futuro)] in ordine di sessione (il suo primo file) e di progressivo; via le
        scritture a parte abbandonate da piu' di VECCHIO_TMP."""
        trovati, ora = [], time.time()
        with os.scandir(dfd) as it:
            for d in it:
                m = NOME_CONV.match(d.name)
                try:
                    st = d.stat(follow_symlinks=False)
                except OSError:
                    continue
                if m and not stat.S_ISDIR(st.st_mode):
                    futuro = st.st_mtime > ora + FUTURO
                    trovati.append((d.name, m.group(1), int(m.group(2)), ora if futuro else st.st_mtime, futuro))
                elif TMP_CONV.match(d.name) and stat.S_ISREG(st.st_mode) and ora - st.st_mtime > VECCHIO_TMP:
                    try:
                        os.unlink(d.name, dir_fd=dfd)
                    except OSError:
                        pass
        inizio = {}
        for nome, s, n, mt, _ in trovati:
            inizio[s] = min(inizio.get(s, mt), mt)
        return sorted(((inizio[s], s, n), nome, s, n, mt, futuro) for nome, s, n, mt, futuro in trovati)

    def leggi(self, dfd, nome):
        try:
            fd = os.open(nome, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, dir_fd=dfd)
        except FileNotFoundError:
            return None
        except OSError as e:
            raise Malformato('non si apre (%s)' % (e.strerror or e))
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode):
                raise Malformato('non e\' un file regolare')
            if st.st_size > MAX_CONV:
                raise Malformato('troppo grande (%d byte)' % st.st_size)
            pezzi, letti = [], 0
            while True:
                b = os.read(fd, 1 << 20)
                if not b:
                    break
                letti += len(b)
                if letti > MAX_CONV:
                    raise Malformato('troppo grande')
                pezzi.append(b)
        finally:
            os.close(fd)
        return b''.join(pezzi)

    def giro(self, ultimo=False):
        """Le conversazioni arrivate nelle tabelle, in una transazione (ogni file nel suo SAVEPOINT); poi via i file
        registrati. ultimo: il cronista si ferma, nessuno stato e nessun segmento verranno piu' (nessuna attesa).
        Restituisce quante conversazioni nuove ha registrato."""
        if self.db.in_transaction:
            self.db.commit()
        try:
            dfd = os.open(self.cartella, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        except OSError:
            dfd = None
        try:
            self.db.execute('BEGIN')
            fatti, scartare, attesa, nuove, toccate = [], [], set(), 0, set()
            if dfd is not None:
                limite = time.monotonic() + TEMPO_GIRO
                for _, nome, s, n, mt, futuro in self.elenco(dfd)[:MAX_CONV_GIRO]:
                    if time.monotonic() > limite:
                        break
                    try:
                        dati = self.leggi(dfd, nome)
                        if dati is None:
                            continue         # sparito nel frattempo
                        c = leggi_conversazione(dati, s, n)
                    except Malformato as e:
                        scartare.append((nome, str(e)))
                        continue
                    except Exception as e:
                        if grave(e):
                            raise
                        scartare.append((nome, 'illeggibile (%s: %s)' % (type(e).__name__, e)))
                        continue
                    self.db.execute('SAVEPOINT conversazione')
                    try:
                        esito = self.assorbi(c, mt, ultimo or futuro, toccate)
                    except Exception as e:
                        if grave(e):
                            raise
                        self.db.execute('ROLLBACK TO SAVEPOINT conversazione')
                        self.db.execute('RELEASE SAVEPOINT conversazione')
                        self.dimentica()
                        scartare.append((nome, 'non si registra (%s: %s)' % (type(e).__name__, e)))
                        continue
                    self.db.execute('RELEASE SAVEPOINT conversazione')
                    if esito is ATTENDI:
                        attesa.add(nome)
                        continue
                    nuove += esito
                    if c['cattive']:
                        scartare.append((nome, '%d righe illeggibili (le altre %d registrate)' % (c['cattive'],
                                                                                                 len(c['righe']))))
                    else:
                        fatti.append(nome)
            self.in_attesa = attesa
            self.completa(toccate)
            for p, npc in sorted(toccate, key=lambda x: (x[0], x[1] if x[1] is not None else -1)):
                ricostruisci_parole(self.db, p, npc)
            self.db.commit()
            # solo adesso, a commit fatto, i file se ne vanno
            if dfd is not None:
                for nome in fatti:
                    try:
                        os.unlink(nome, dir_fd=dfd)
                    except OSError:
                        pass
                for nome, motivo in scartare:
                    self.di('%s scartata: %s (in %s/%s/)' % (nome, motivo, CONVERSAZIONI, SCARTATI))
                    sposta_fra_scartati(dfd, nome)
            return nuove
        except BaseException:
            self.dimentica()
            raise
        finally:
            if dfd is not None:
                os.close(dfd)

    def assorbi(self, c, mt, ultimo, toccate):
        """La conversazione nella tabella: 1 se nuova, 0 se c'era gia', ATTENDI se aspetta il suo ramo o il suo evento."""
        if self.db.execute('SELECT 1 FROM conversazioni WHERE s=? AND n=?', (c['s'], c['n'])).fetchone():
            return 0                 # gia' registrata: un file riletto (il cronista fermato fra il commit e il via), una copia
        d = self.decidi(c, mt, ultimo)
        if d is ATTENDI:
            return ATTENDI
        partita, riga, n_ev, esatto = d
        r0, r1 = self.reali(c, mt)
        sess = self.cr.registro.sessione_di(partita, secondi(r1))
        testo = '\n'.join(x['testo'] for x in c['righe'])
        j = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
        cid = self.db.execute(
            'INSERT INTO conversazioni (partita, sessione, s, n, npc, reale_inizio, reale_fine, gm_inizio, gm_fine, x, y, z, '
            'ramo, abbandonata, domande, righe, r, avatar, n_evento, esatto, ms_inizio, ms_fine, chieste, evidenziate, '
            'non_chieste, testo, cerca, chiavi, interrotta, troncata, script) '
            'VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
            (partita, sess, c['s'], c['n'], c['npc'], r0, r1, c['gm_inizio'], c['gm_fine'], c['x'], c['y'], c['z'],
             str(riga['id']) if riga else None, segno_conversazione(riga, n_ev, c['gm_fine']), c['domande'],
             j(c['righe']), c['r'], c['avatar_json'], n_ev, 1 if esatto else 0, c['ms_inizio'], c['ms_fine'],
             j(c['chieste']), j(c['evidenziate']), j(c['non_chieste']), testo, per_cercare(testo), j(c['chiavi']),
             c['interrotta'], c['troncata'], c.get('script'))).lastrowid
        if c['persi']:
            self.di('la sessione %s del motore ha perso %d conversazioni prima della %d (cartella piena o scrittura '
                    'fallita)' % (c['s'], c['persi'], c['n']))
        if partita is not None:
            toccate.add((partita, interlocutore(c['npc'], c.get('script'))))
        if (partita is None or riga is None) and self.incompleti is not None:
            self.incompleti.add(cid)
        return 1

    def decidi(self, c, mt, ultimo):
        """(partita, riga di rami o None, n dell'evento o None, esatto) della conversazione, o ATTENDI (vedi
        l'intestazione)."""
        s, r = c['s'], c['r']
        reg = self.cr.registro
        eta = time.time() - mt
        righe = reg.righe_di(s, r)
        if righe:
            n_ev, esatto = self.evento_fine(c, righe)
            if not esatto and not ultimo and eta < ATTESA_EVENTO:
                return ATTENDI       # il segmento con il 'dialogo_fine' arriva al piu' un secondo dopo
            x = riga_della_conversazione(righe, n_ev)
            return x['partita'], x, n_ev, esatto
        cr = self.cr
        if cr.partita is not None and mondo(cr.prec) == (s, r) and normale(cr.avatar) == c['avatar']:
            return cr.partita, None, None, False     # l'ultimo stato e' di quel mondo: la sua partita
        if not ultimo and eta < ATTESA_CONV:
            return ATTENDI
        return reg.per_nome(c['avatar'], c['gm_fine']), None, None, False

    def evento_fine(self, c, righe):
        """(n, esatto): il progressivo del 'dialogo_fine' della conversazione nel registro (esatto True: lo stesso PNG a
        meno di VICINO_MS dalla fine), o quello dell'ultimo evento del ramo scritto prima della
        fine (esatto False), o None. Una ricerca per bisezione sui progressivi del ramo (ms cresce con n): poche letture
        anche in un ramo di centomila eventi."""
        s, r, npc = c['s'], c['r'], c['npc']
        ms = c['ms_fine']
        if ms is None:
            return None, False
        lo = min((x['n_primo'] for x in righe if x['n_primo'] is not None), default=None)
        hi = max((x['n_ultimo'] for x in righe if x['n_ultimo'] is not None), default=None)
        if lo is None or hi is None:
            return None, False
        # l'ultimo progressivo del ramo con ms <= ms + VICINO_MS
        a, b, cima = lo, hi, None
        while a <= b:
            m = (a + b) // 2
            x = self.db.execute('SELECT n, ms FROM telemetria WHERE s=? AND n>=? AND n<=? AND ramo=? AND ms IS NOT NULL '
                                'ORDER BY n LIMIT 1', (s, m, b, r)).fetchone()
            if x is None:
                b = m - 1
            elif x[1] <= ms + VICINO_MS:
                cima, a = x[0], x[0] + 1
            else:
                b = m - 1
        if cima is None:
            return None, False
        stima = None
        for n, ms_e, tipo, dati in self.db.execute(
                'SELECT n, ms, tipo, dati FROM telemetria WHERE s=? AND n BETWEEN ? AND ? AND ramo=? AND ms IS NOT NULL '
                'ORDER BY n DESC LIMIT 400', (s, lo, cima, r)):
            if tipo == 'dialogo_fine' and abs(ms_e - ms) <= VICINO_MS and intero(carica(dati, {}).get('png')) == npc:
                return n, True
            if stima is None and ms_e <= ms:
                stima = n
            if ms_e < ms - VICINO_MS and stima is not None:
                break
        return stima, False

    def reali(self, c, mt):
        """Gli istanti reali d'inizio e di fine: dall'avvio stimato della sessione del motore piu' ms, come gli eventi del
        registro (registri.t0); senza, la fine e' l'ora del file, scritto alla chiusura della conversazione."""
        reg = self.cr.registro
        t0 = reg.t0.get(c['s'])
        if t0 is None:
            x = self.db.execute('SELECT t0 FROM registri WHERE s=?', (c['s'],)).fetchone()
            t0 = x[0] if x and isinstance(x[0], (int, float)) else None
        fine = t0 + c['ms_fine'] / 1000.0 if t0 is not None and c['ms_fine'] is not None else mt
        if not -1e10 < fine < 1e11:
            fine = mt
        dur = (c['ms_fine'] - c['ms_inizio']) / 1000.0 if None not in (c['ms_inizio'], c['ms_fine']) else 0
        return istante(fine - max(0, dur)), istante(fine)

    def completa(self, toccate):
        """Le conversazioni senza partita o senza riga di rami (arrivate prima del loro ramo, o orfane): la riga e la
        partita del loro ramo, appena ci sono; un'orfana senza nessun ramo la adotta la partita corrente dello stesso
        Avatar. Quelle che hanno la partita e da un'ora aspettano ancora il ramo (il registro le ha perse) escono
        dall'elenco."""
        if self.incompleti is None:
            self.incompleti = {r[0] for r in self.db.execute(
                'SELECT id FROM conversazioni WHERE partita IS NULL OR ramo IS NULL')}
        if not self.incompleti:
            return
        cr = self.cr
        ora = time.time()
        chi = sql_interlocutore(self.db)
        for cid in sorted(self.incompleti):
            x = self.db.execute('SELECT partita, s, r, n_evento, gm_fine, ramo, %s, avatar, reale_fine FROM conversazioni '
                                'WHERE id=?' % chi, (cid,)).fetchone()
            if x is None:
                self.incompleti.discard(cid)
                continue
            partita, s, r, n_ev, gm, ramo, npc, avatar, reale = x      # npc: l'interlocutore, come in parole_png
            riga = riga_della_conversazione(cr.registro.righe_di(s, r), n_ev)
            nuova = partita
            if riga is not None and riga['partita'] is not None:
                nuova = riga['partita']
            elif riga is None and partita is None and cr.partita is not None and cr.avatar \
                    and normale(cr.avatar) == normale(avatar):
                nuova = cr.partita
            if nuova != partita:
                self.db.execute('UPDATE conversazioni SET partita=?, sessione=? WHERE id=?',
                                (nuova, cr.registro.sessione_di(nuova, secondi(reale)), cid))
                toccate.update({(p, npc) for p in (partita, nuova) if p is not None})
            if riga is not None and str(riga['id']) != ramo:
                self.db.execute('UPDATE conversazioni SET ramo=?, abbandonata=? WHERE id=?',
                                (str(riga['id']), segno_conversazione(riga, n_ev, gm), cid))
            t = secondi(reale)
            if nuova is not None and (riga is not None or t is None or ora - t > VECCHIO_TMP):
                self.incompleti.discard(cid)

    # ----- unione e divisione delle partite (il cronista, nella sua transazione) -------------------------------------
    def unisci(self, A, B):
        """Le conversazioni di A passano a B, con i loro segni e le parole di B rifatte."""
        if not con_conversazioni(self.db):
            return
        self.db.execute('UPDATE conversazioni SET partita=? WHERE partita=?', (B, A))
        self.db.execute('DELETE FROM parole_png WHERE partita=?', (A,))
        segni_conversazioni(self.db, B)
        ricostruisci_parole(self.db, B)

    def dividi(self, A, A2, e_reale):
        """Dall'istante e_reale le conversazioni di A (quelle finite da li' in poi, come il loro 'dialogo_fine') sono di A2;
        la sessione di ognuna e' una della sua partita (quella che comprende la fine, o nessuna); segni e parole delle due
        si rifanno."""
        if not con_conversazioni(self.db):
            return
        self.db.execute('UPDATE conversazioni SET partita=? WHERE partita=? AND reale_fine>=?', (A2, A, e_reale))
        # quelle legate al loro 'dialogo_fine' vanno dove e' andato lui (i due istanti sono stime che possono stare ai due
        # lati di E per un secondo)
        self.db.execute('UPDATE conversazioni SET partita=(SELECT t.partita FROM telemetria t WHERE t.s=conversazioni.s '
                        'AND t.n=conversazioni.n_evento) WHERE partita IN (?, ?) AND esatto=1 AND EXISTS (SELECT 1 FROM '
                        'telemetria t WHERE t.s=conversazioni.s AND t.n=conversazioni.n_evento AND t.partita IN (?, ?) '
                        'AND t.partita<>conversazioni.partita)', (A, A2, A, A2))
        self.db.execute('UPDATE conversazioni SET sessione=(SELECT s2.id FROM sessioni s2 WHERE '
                        's2.partita=conversazioni.partita AND s2.inizio<=conversazioni.reale_fine AND (s2.fine IS NULL OR '
                        's2.fine>=conversazioni.reale_fine) ORDER BY s2.inizio DESC, s2.id DESC LIMIT 1) WHERE partita IN '
                        '(?, ?) AND sessione IS NOT NULL AND NOT EXISTS (SELECT 1 FROM sessioni s3 WHERE '
                        's3.id=conversazioni.sessione AND s3.partita=conversazioni.partita)', (A, A2))
        for p in (A, A2):
            segni_conversazioni(self.db, p)
            ricostruisci_parole(self.db, p)

    def ricostruisci(self):
        """Le parole di tutte le partite da capo (--ricalcola-statistiche)."""
        if not con_conversazioni(self.db):
            return
        for (p,) in self.db.execute('SELECT DISTINCT partita FROM conversazioni WHERE partita IS NOT NULL').fetchall():
            segni_conversazioni(self.db, p)
            ricostruisci_parole(self.db, p)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('azione', choices=('stato', 'archivio'))
    ap.add_argument('--sito', default=os.environ.get('U6_SITO') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sito'))
    ap.add_argument('--partita', type=int)
    a = ap.parse_args()
    privato = os.path.join(a.sito, 'privato')
    db = sqlite3.connect('file:%s?mode=ro' % os.path.join(privato, 'cronaca.sqlite'), uri=True, timeout=10)
    if a.azione == 'archivio':
        if a.partita is None:
            ap.error('serve --partita')
        for d in eventi_archiviati(db, privato, a.partita):
            print(json.dumps(d, ensure_ascii=False))
        return 0
    coda = os.path.join(privato, CODA)
    try:
        nomi = os.listdir(coda)
    except OSError:
        nomi = []
    seg = [n for n in nomi if NOME_SEGMENTO.match(n)]
    try:
        scartati = len(os.listdir(os.path.join(coda, SCARTATI)))
    except OSError:
        scartati = 0
    print('coda: %d segmenti in attesa, %d scartati' % (len(seg), scartati))
    try:
        for pid, n, ab, st in db.execute('SELECT partita, COUNT(*), SUM(abbandonato), SUM(stima) FROM telemetria '
                                         'GROUP BY partita ORDER BY partita'):
            print('partita %s: %d eventi (%d abbandonati, %d stimati)' % (pid if pid is not None else 'orfana', n, ab or 0,
                                                                          st or 0))
        for pid, s, r, ab, ev, g0, g1 in db.execute('SELECT partita, s, r, abbandonato, eventi, gm_inizio, gm_fine FROM rami '
                                                    'ORDER BY partita, reale_inizio, id'):
            print('  ramo %s/%d partita %s: %d eventi, gm %s-%s, abbandonato %d' % (s, r, pid, ev, g0, g1, ab))
        for pid, nome, righe in db.execute('SELECT partita, file, righe FROM archivi_telemetria ORDER BY id'):
            print('archivio: partita %d in %s (%d righe)' % (pid, nome, righe))
    except sqlite3.Error as e:
        print('cronaca senza registro (%s)' % e)
    try:
        nomi = os.listdir(os.path.join(privato, CONVERSAZIONI))
    except OSError:
        nomi = []
    try:
        scartate = len(os.listdir(os.path.join(privato, CONVERSAZIONI, SCARTATI)))
    except OSError:
        scartate = 0
    print('conversazioni: %d in attesa, %d scartate' % (len([n for n in nomi if NOME_CONV.match(n)]), scartate))
    try:
        for pid, n, ab, png in db.execute('SELECT partita, COUNT(*), SUM(abbandonata), COUNT(DISTINCT %s) FROM '
                                          'conversazioni GROUP BY partita ORDER BY partita' % sql_interlocutore(db)):
            print('partita %s: %d conversazioni con %d PNG (%d abbandonate)' % (
                pid if pid is not None else 'orfana', n, png, ab or 0))
    except sqlite3.Error:
        pass
    return 0


if __name__ == '__main__':
    sys.exit(main())
