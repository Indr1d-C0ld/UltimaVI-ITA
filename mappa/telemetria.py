#!/usr/bin/env python3
"""Telemetria di Britannia: le tabelle delle statistiche nella cronaca e gli attrezzi comuni del
cronista per le misure nuove (F5.2; PROGETTO_F5.md 2.7-2.8, 3.5, 3.8).

cronista.py la importa (anche le funzioni del tempo, che stanno qui per servire a tutti e due) e le
passa se stesso: qui stanno le cinque tabelle di privato/cronaca.sqlite che la pagina Statistiche e la
Mappa leggono in sola lettura (api.php), scritte solo dal cronista:

  sessioni  una riga per sessione (aperta: fine NULL): secondi reali, motore, date di gioco agli
            estremi e minuti di gioco coperti senza i salti dei caricamenti (i riposi contano: il
            tempo passa davvero). Si aggiorna ogni SCARICO secondi, cosi' la pagina vede anche quella
            in corso. Le sessioni di prima si ricostruiscono una volta dalle righe 'sessione' del
            diario, quando la tabella nasce (migra()), spezzando come dividi() quelle a cavallo di una
            divisione gia' fatta.
  serie     i valori che cambiano nel tempo, una riga solo quando cambiano: karma, oro, livello ed
            esperienza per attore (chiave = numero dell'attore), alcol, membri della compagnia; dalla F5.5,
            dove lo stato li ha, modo combattimento, modalita' solitaria, vento (0-7, 255 calma), incantesimi
            nel libro (quanti), oggetto e stato di ogni membro ('obj' e 'stato', chiave = attore; lo stato come
            maschera di STATI: 1 avvelenato, 2 addormentato, 4 paralizzato, 8 protetto, 16 invisibile,
            32 ammaliato). Anche al campione di un caricamento: e' il valore da li' in poi.
  calore    per blocchi di 8x8 caselle (cx = x // 8, cy = y // 8) e livello: 'presenza' (secondi),
            'cadute' (morti dell'Avatar e compagni caduti, dove sono caduti), 'mare' e 'cielo'
            (secondi in nave, scialuppa o zattera, e in mongolfiera). Si accumula in memoria e si
            somma alla tabella ogni SCARICO secondi, a fine sessione e prima di unire o dividere.
  record    i primati di RECORD per sessione, per partita (sessione 0) e di sempre (partita 0,
            sessione 0, con partita viva, sessione e Avatar che lo detengono nel dettaglio). x, y, z e
            il 'luogo' del dettaglio (il nome, con la regola delle zone del diario) dicono dove si e'
            fatto; la traversata e il volo hanno anche 'da' e 'a', i luoghi di partenza e d'arrivo (se
            sono in una zona), la fedelta' nessuna posizione (vale per giorni interi). Un record di sempre
            battuto (ce n'era gia' uno e il nuovo arriva almeno alla soglia 'degno' della voce)
            scrive nel diario «Nuovo record: ...» (tipo 'record', rif = id del record), una volta per
            sessione: subito quelli che nascono finiti (discesa rapida, corsa alle rune, risalita),
            gli altri alla chiusura della sessione, con il valore finale. Le partite «con aiuti» non
            entrano nei record di sempre (con_aiuti(): il segno 'aiuti' dell'impronta, che il cronista
            mette dalla F5.5 quando vivo.json o il registro mostrano un trucco vero, D6a).
            Dalla F5.6 RECORD comprende anche i record del motore, che aggregati.py vi aggiunge (aggregati.RECORD_MOTORE,
            studio/METRICHE.md §7) e scrive da se', dagli eventi del registro: gli annunci alla chiusura, l'unione
            e la divisione delle partite qui sotto valgono anche per loro.
            Discesa rapida e corsa alle rune contano il tempo dall'inizio della partita: solo per una
            partita che il diario ha visto cominciare e senza tempo di gioco che non ha visto (traguardo();
            la memoria 'tempo_non_visto' e' descritta nell'intestazione del cronista).
  tracce    la via percorsa: un punto ogni PASSO_TRACCIA secondi di gioco attivo se ci si e' mossi,
            e a ogni cambio di livello; salto = 1 sul primo punto dopo un caricamento o un
            teletrasporto, dove la linea s'interrompe.
Tutti gli istanti reali (sessioni, serie, record, tracce, come gli eventi del cronista) sono in UTC nella
forma ISO 'AAAA-MM-GGTHH:MM:SSZ' di istante().

Lo stato che serve fra un campione e l'altro sta nella memoria della partita (chiave 'telemetria'):
gli ultimi valori delle serie, il viaggio per mare o in cielo in corso, la striscia del karma a 99,
l'ultima volta nella fascia piu' bassa, gli incontri del giorno di gioco e, sotto 'sess', cio' che
vale per la sessione aperta (passi e luoghi all'inizio, minuti di gioco, i record di sempre com'erano
all'inizio, quelli gia' annunciati; dalla F5.6b l'oro e il karma all'inizio, per il resoconto della sessione).

Unire e dividere (unisci(), dividi()). Unendo A in B tutte le righe di A passano a B; il calore si
somma per cella; i record di sessione seguono la loro sessione, quelli di partita si ricalcolano (il
migliore fra le sessioni, o fra le due partite per discesa rapida e corsa alle rune; la fedelta' dalle
sessioni unite) e quelli di sempre di A passano a B. Dividendo A dall'istante E: le sessioni cominciate
da E in poi passano ad A' con le loro righe, e cosi' la sessione in corso se A e' la partita corrente
(continua su A', come nel cronista); una sessione chiusa a cavallo di E si spezza in due righe
all'istante di E, e le serie e le tracce dopo E vanno con la seconda; le serie e le tracce senza
sessione vanno per istante. Non si ricostruiscono e restano ad A: il calore (non dice quando), i record
di quella sessione spezzata, discesa rapida e corsa alle rune (misurate dall'inizio di A).
Le schermate dell'archivio (tabella 'schermate' di archivio.py, F5.3) seguono la partita come le serie: unendo
passano a B; dividendo seguono la loro riga di diario ('schermata:ID', che il cronista ha gia' spostato per id), e
quelle senza riga l'istante dello scatto; una schermata della sessione spezzata passa alla riga nuova se e' di dopo E.
Alla fine la sessione di ogni schermata e' della sua partita: se no quella della sua partita che comprende lo scatto,
o nessuna.
"""
import datetime
import json
import math
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessioni (id INTEGER PRIMARY KEY AUTOINCREMENT, partita INTEGER NOT NULL,
    inizio TEXT NOT NULL, fine TEXT, motore TEXT, secondi INTEGER NOT NULL DEFAULT 0, gioco_inizio TEXT,
    gioco_fine TEXT, minuti_gioco INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS serie (partita INTEGER NOT NULL, sessione INTEGER, reale TEXT NOT NULL, gioco TEXT,
    metrica TEXT NOT NULL, chiave TEXT NOT NULL DEFAULT '', valore INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS calore (partita INTEGER NOT NULL, z INTEGER NOT NULL, cx INTEGER NOT NULL,
    cy INTEGER NOT NULL, metrica TEXT NOT NULL, valore INTEGER NOT NULL, PRIMARY KEY (partita, z, cx, cy, metrica));
CREATE TABLE IF NOT EXISTS record (ambito TEXT NOT NULL, partita INTEGER NOT NULL, sessione INTEGER NOT NULL DEFAULT 0,
    record TEXT NOT NULL, valore REAL NOT NULL, dettaglio TEXT NOT NULL DEFAULT '{}', reale TEXT NOT NULL, gioco TEXT,
    x INTEGER, y INTEGER, z INTEGER, PRIMARY KEY (ambito, partita, sessione, record));
CREATE TABLE IF NOT EXISTS tracce (partita INTEGER NOT NULL, sessione INTEGER, reale TEXT NOT NULL, gioco TEXT,
    x INTEGER NOT NULL, y INTEGER NOT NULL, z INTEGER NOT NULL, veicolo INTEGER NOT NULL DEFAULT 0,
    salto INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS sessioni_partita ON sessioni (partita, inizio);
CREATE INDEX IF NOT EXISTS serie_partita ON serie (partita, metrica, reale);
CREATE INDEX IF NOT EXISTS tracce_sessione ON tracce (partita, sessione, reale);
"""
TABELLE = ('sessioni', 'serie', 'calore', 'record', 'tracce')

SCARICO = 30           # secondi fra due scritture del calore, dell'avanzamento della sessione e dei record che crescono
PASSO_TRACCIA = 10     # secondi di gioco attivo fra due punti della via percorsa
MAX_DT = 10            # un campione pesa al piu' tanti secondi nel calore (una pausa della scrittura non si accumula)
BLOCCO = 8             # lato dei blocchi del calore, la maglia della mappa originale
SALTO = 20             # caselle sullo stesso livello oltre le quali c'e' un teletrasporto (come portale() del cronista)
MARE = (412, 414, 415)  # nave, scialuppa, zattera
CIELO = (423,)          # mongolfiera
ORO = 88
# oggetti impilabili di Nuvie (ObjManager::is_stackable, N:core/obj_manager.cpp:562-600, il caso U6): nei file
# del gioco la quantita' vera e' (qualita' << 8) + quantita', che Nuvie ricompone al caricamento
# (obj_manager.cpp:1536-1538). Vale finche' dati/impilabili.json non ne da' un elenco
IMPILABILI = frozenset({55, 56, 63, 65, 66, 67, 68, 69, 70, 71, 72, 77, 83, 88, 89, 90, 91, 92, 128, 129})
# uccisioni riconosciute dall'esperienza (PROGETTO_F5.md 2.6; critica_traguardi.md 2.10): esperienza guadagnata
# in un colpo -> specie, solo dove il valore e' di una specie sola (floor((for+des+int+pf+danno+esp)/4) di
# actor_tbl, L:actor.lua:1077). Il 27 lo ha anche l'Avatar (410), che non si uccide; il serpente marino (36)
# ucciso dal cannone non si vede, perche' l'esperienza va all'attore 0, la nave, che non e' nella compagnia
SPECIE_ESPERIENZA = {73: 411, 55: 367, 27: 347, 91: 413, 19: 429, 28: 372, 22: 98, 35: 362, 36: 346}


# come cominciano le righe 'sessione' del diario che aprono e chiudono una sessione: al «voi» (onda 3) e, nelle righe di
# prima, al «tu» (cronista.py: T_RIPRENDI, T_COMINCIA, T_CHIUDE)
APRE_SESSIONE = ('Riprendete il viaggio', 'Cominciate il viaggio', 'Riprendi', 'Comincia il viaggio')
CHIUDE_SESSIONE = ('Chiudete', 'Chiudi')


# ----- tempo e numeri (li usa anche il cronista) -----------------------------------------------
def istante(t):
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def adesso():
    return istante(time.time())


def secondi(reale):
    """L'inverso di istante(): '2026-09-24T10:00:00Z' -> secondi dall'epoca (None se illeggibile)."""
    try:
        return datetime.datetime.strptime(reale, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).timestamp()
    except (TypeError, ValueError):
        return None


def minuti_di_gioco(s):
    """data 'M-GG-AAAA' e ora 'HH:MM' -> minuti dall'anno 0 (mesi di 28 giorni, 12 mesi)."""
    try:
        m, g, a = (int(v) for v in s['data'].split('-'))
        h, mi = (int(v) for v in s['ora'].split(':'))
    except (KeyError, ValueError, AttributeError, TypeError):
        return 0
    return (((a * 12 + (m - 1)) * 28 + (g - 1)) * 24 + h) * 60 + mi


def minuti_del_gioco(gioco):
    """Come minuti_di_gioco() per la colonna 'gioco' ('M-GG-AAAA HH:MM')."""
    data, _, ora = (gioco if isinstance(gioco, str) else '').partition(' ')
    return minuti_di_gioco({'data': data, 'ora': ora})


def gioco_da_minuti(m):
    """L'inverso di minuti_di_gioco(), nella forma della colonna 'gioco': 'M-GG-AAAA HH:MM'."""
    giorni, resto = divmod(int(m), 24 * 60)
    anno, giorno = divmod(giorni, 12 * 28)
    return '%d-%02d-%04d %02d:%02d' % (giorno // 28 + 1, giorno % 28 + 1, anno, resto // 60, resto % 60)


def gioco_di(s):
    """Data e ora di gioco di uno stato, come nella colonna 'gioco' degli eventi."""
    return '%s %s' % (s.get('data', ''), s.get('ora', '')) if s else None


def frase(testo):
    """Una riga del diario con il punto finale, se non finisce gia' con un segno che chiude la frase: un titolo o un
    nome alla fine della riga («Traguardo sbloccato: Hic!») porta il suo."""
    return testo if testo.endswith(('.', '!', '?', '…')) else testo + '.'


def intero(v):
    """v se e' un intero vero (non un booleano), altrimenti None: i campi nuovi possono mancare."""
    return v if isinstance(v, int) and not isinstance(v, bool) else None


# lo stato di un membro in vivo.json (PROGETTO_F5.md 2.5): una maschera di bit, la stessa che ne tiene la serie 'stato'
STATI = ('avvelenato', 'addormentato', 'paralizzato', 'protetto', 'invisibile', 'ammaliato')


def maschera_stato(v):
    """Lo stato di un membro come maschera di STATI (bit 0 avvelenato ... bit 5 ammaliato); None se non si legge."""
    return v if intero(v) is not None and v >= 0 else None


def durata_it(secondi):
    h, m = secondi // 3600, (secondi % 3600) // 60
    if h:
        return '%d h %02d min' % (h, m)
    return '%d min' % max(m, 1)


def tempo_di_gioco_it(minuti):
    """Minuti di gioco in parole: '3 giorni e 4 ore', '5 ore e 10 minuti', '40 minuti'."""
    g, h, m = minuti // 1440, (minuti % 1440) // 60, minuti % 60
    parti = [(g, 'giorno', 'giorni'), (h, 'ora', 'ore'), (m, 'minuto', 'minuti')]
    parti = ['%d %s' % (n, uno if n == 1 else molti) for n, uno, molti in parti if n][:2]
    return ' e '.join(parti) or '0 minuti'


def traduci(v):
    """Coordinata di superficie -> sotterranea, come use_ladder ed enter_dungeon (N:usecode/u6_usecode.cpp,
    'x = (x & 0x07) | (x >> 2 & 0xF8)')."""
    return (v & 7) | (v >> 2 & 0xF8)


def distanza(a, b):
    return math.hypot(a['x'] - b['x'], a['y'] - b['y'])


def quantita_di(o, impilabili=IMPILABILI):
    """La quantita' di una terna [obj, qualita', quantita'] dell'inventario: 1 per un oggetto che non si
    impila; per uno impilabile la quantita'."""
    obj = o[0]
    if obj not in impilabili:
        return 1
    n = o[2] if len(o) > 2 else 0
    if not isinstance(n, int):
        return 1
    return max(n, 1)


def quantita(inventario, obj, impilabili=IMPILABILI):
    """Quanti oggetti obj porta la compagnia (None se lo stato non ha l'inventario)."""
    if inventario is None:
        return None
    return sum(quantita_di(o, impilabili) for o in inventario if o and o[0] == obj)


# ----- ingressi dei sotterranei ------------------------------------------------------------
R_ARRIVO = 3            # caselle fra il punto d'arrivo (o l'apertura, risalendo) e il primo stato dopo il passaggio
R_PRIMA = 6             # caselle fra l'apertura (o l'arrivo, risalendo) e l'ultimo stato prima del passaggio
R_SCALA = 8             # un cambio di livello di al piu' tante caselle e' una scala (sotto terra x e y restano)


class Ingressi:
    """La tabella degli ingressi (web/dati/ingressi.json, dell'agente dei dati; il formato e' nella sua
    '_nota'): per ogni ingresso un id (quello delle condizioni), un nome, 'sotterraneo' (vero per i sette
    grandi sotterranei) e 'passaggi', le aperture (x, y, z della grotta, della buca o della scala; z 0 in
    Britannia, 5 per le grotte della Terra dei Gargoyle) con il punto d'arrivo ax, ay, az. Senza
    'passaggi' vale la voce stessa, con l'arrivo calcolato come fa il gioco (traduci() e livello 1; dalla
    Terra dei Gargoyle stesse x e y e livello 4). Una discesa si riconosce dal primo stato entro R_ARRIVO
    caselle da un arrivo, con l'ultimo di prima (se c'e': le righe del diario non l'hanno) entro R_PRIMA
    dalla sua apertura; una risalita dal primo stato entro R_ARRIVO da un'apertura, con l'ultimo di prima
    entro R_PRIMA dal suo arrivo (la scala in salita del livello 1 sta li' e riporta sull'apertura). Voci
    illeggibili si scartano."""

    def __init__(self, voci):
        self.voci = []
        for v in voci or []:
            if not isinstance(v, dict) or not isinstance(v.get('id'), str):
                continue
            passaggi = v.get('passaggi') if isinstance(v.get('passaggi'), list) and v.get('passaggi') else [v]
            grande = v.get('sotterraneo') if isinstance(v.get('sotterraneo'), bool) else None
            for a in passaggi:
                if not isinstance(a, dict):
                    continue
                x, y, z = (intero(a.get(k)) for k in ('x', 'y', 'z'))
                if None in (x, y, z) or z not in (0, 5):
                    continue
                arrivo = tuple(intero(a.get(k)) for k in ('ax', 'ay', 'az'))
                if None in arrivo:
                    arrivo = (traduci(x), traduci(y), 1) if z == 0 else (x, y, 4)
                self.voci.append({'id': v['id'], 'nome': v.get('nome') or v['id'], 'x': x, 'y': y, 'z': z,
                                  'arrivo': {'x': arrivo[0], 'y': arrivo[1], 'z': arrivo[2]}, 'grande': grande})

    def discesa(self, p, s):
        """L'apertura da cui si e' scesi fra p (None per le righe del diario) e s, o None."""
        migliore, dist = None, R_ARRIVO + 0.5
        for v in self.voci:
            a = v['arrivo']
            if s.get('z') != a['z'] or (p is not None and (p.get('z') != v['z'] or distanza(p, v) > R_PRIMA + 0.5)):
                continue
            d = distanza(s, a)
            if d < dist:
                migliore, dist = v, d
        return migliore

    def risalita(self, p, s):
        """L'apertura da cui si e' risaliti fra p (o None) e s, o None."""
        migliore, dist = None, R_ARRIVO + 0.5
        for v in self.voci:
            a = v['arrivo']
            if s.get('z') != v['z'] or (p is not None and (p.get('z') != a['z'] or distanza(p, a) > R_PRIMA + 0.5)):
                continue
            d = distanza(s, v)
            if d < dist:
                migliore, dist = v, d
        return migliore


def scala(p, s):
    """Un cambio di livello fra due campioni che non e' un teletrasporto: sotto terra (e fra il livello 4
    e la Terra dei Gargoyle) una scala tiene x e y; fra la superficie e il livello 1 le coordinate si
    traducono come in traduci()."""
    z, zp = s.get('z'), p.get('z')
    if not isinstance(z, int) or not isinstance(zp, int) or abs(z - zp) != 1:
        return False
    if min(z, zp) >= 1:
        return distanza(p, s) <= R_SCALA
    su, giu = (p, s) if zp == 0 else (s, p)
    return math.hypot(traduci(su['x']) - giu['x'], traduci(su['y']) - giu['y']) <= R_SCALA


# ----- i record ------------------------------------------------------------------------------
def _ore(v, _d):
    return durata_it(int(v))


# per ogni record: minimo (vince il valore piu' basso), sessione (ha anche le righe di sessione), degno (per i
# record in cui vince il piu' alto, la soglia sotto cui un record di sempre battuto non si annuncia nel diario:
# una sessione di due minuti piu' lunga della prima non e' una notizia), puntuale (nasce finito: si annuncia
# subito) e la frase dell'annuncio
RECORD = {
    'maratona': dict(sessione=True, degno=1800, testo=lambda v, d: 'la sessione più lunga, %s' % durata_it(int(v))),
    'fedelta': dict(sessione=False, degno=3, testo=lambda v, d: 'fedeltà, %d giorni di fila in Britannia' % v),
    'sbornia': dict(sessione=True, degno=4, testo=lambda v, d: 'la sbornia più solenne, con %d bicchieri in corpo' % v),
    'forziere': dict(sessione=True, degno=500, testo=lambda v, d: "il forziere più pieno, %d monete d'oro" % v),
    'traversata': dict(sessione=True, degno=100, testo=lambda v, d: 'la traversata più lunga, %d caselle per mare' % v),
    'volo': dict(sessione=True, degno=50, testo=lambda v, d: 'il volo più lungo, %d caselle in mongolfiera' % v),
    'discesa_rapida': dict(sessione=False, minimo=True, puntuale=True,
                           testo=lambda v, d: 'discesa rapida, il quarto livello dei sotterranei dopo %s di gioco'
                           % durata_it(int(v))),
    'corsa_rune': dict(sessione=False, minimo=True, puntuale=True,
                       testo=lambda v, d: 'corsa alle rune, le otto rune dopo %s di gioco' % durata_it(int(v))),
    'luce_costante': dict(sessione=True, degno=120,
                          testo=lambda v, d: 'luce costante, il karma al massimo per %s di Britannia'
                          % tempo_di_gioco_it(int(v))),
    'risalita': dict(sessione=True, minimo=True, puntuale=True,
                     testo=lambda v, d: "risalita, dalla Via dell'ombra all'Esemplare di Virtù in %s di Britannia"
                     % tempo_di_gioco_it(int(v))),
    'giornata_incontri': dict(sessione=True, degno=5,
                              testo=lambda v, d: 'giornata di incontri, %d abitanti conosciuti in un giorno' % v),
    'instancabile': dict(sessione=True, degno=1000, testo=lambda v, d: 'instancabile, %d passi in una sessione' % v),
    'esploratore_lampo': dict(sessione=True, degno=3,
                              testo=lambda v, d: 'esploratore lampo, %d luoghi nuovi in una sessione' % v),
}
MINIMI = {k for k, r in RECORD.items() if r.get('minimo')}
# dal quarto livello o dalle otto rune «dall'inizio»: valgono solo per una partita vista cominciare dal primo giorno
# (dal_principio()) e senza tempo di gioco che il diario non ha visto (la memoria 'tempo_non_visto' del cronista)
DALL_INIZIO = minuti_di_gioco({'data': '7-04-0161', 'ora': '10:00'})
INIZIO_GIOCO = minuti_di_gioco({'data': '7-04-0161', 'ora': '00:00'})
# minuti di gioco in avanti, fra quelli gia' visti e uno stato, oltre i quali c'e' del tempo che il diario non ha visto
# (un salvataggio giocato senza cronista): un giorno. Il gioco da solo non salta tanto fra due stati (il riposo piu'
# lungo e l'attesa di Lord British sul trono dopo una morte sono ore), mentre i minuti di un riavvio del cronista o di
# una sessione chiusa per inattivita' non cambiano i traguardi a ore
SALTO_NON_VISTO = 24 * 60


def dal_principio(gioco):
    """La data di gioco 'M-GG-AAAA HH:MM' e' dell'inizio del gioco (il primo giorno, entro le 10): una partita il cui
    primo stato e' questo il diario l'ha vista cominciare."""
    return INIZIO_GIOCO <= minuti_del_gioco(gioco) <= DALL_INIZIO


def meglio(nome, nuovo, vecchio):
    if vecchio is None:
        return True
    return nuovo < vecchio if nome in MINIMI else nuovo > vecchio


def giorni_di_fila(righe, ora):
    """La serie piu' lunga di giorni consecutivi (ora locale) con almeno una sessione: righe (inizio, fine),
    con fine None per quella in corso, che arriva a 'ora'."""
    giorni = set()
    for inizio, fine in righe:
        t0 = secondi(inizio)
        if t0 is None:
            continue
        t1 = secondi(fine) if fine else ora
        d, d1 = datetime.date.fromtimestamp(t0), datetime.date.fromtimestamp(max(t0, t1 or t0))
        for _ in range(400):            # una riga assurda non fa girare a vuoto
            giorni.add(d)
            if d >= d1:
                break
            d += datetime.timedelta(days=1)
    migliore, fila, prima = 0, 0, None
    for d in sorted(giorni):
        fila = fila + 1 if prima is not None and (d - prima).days == 1 else 1
        migliore, prima = max(migliore, fila), d
    return migliore


def notturni(m0, m1):
    """Quanti dei minuti di gioco trascorsi da m0 a m1 cominciano fra le 20:00 e le 5:59."""
    return sum(1 for m in range(m0, m1) if (m // 60) % 24 >= 20 or (m // 60) % 24 < 6)


# ----- migrazione -----------------------------------------------------------------------------
def migra(db):
    """Crea le tabelle nuove; se la tabella delle sessioni non c'era, la riempie una volta dalle righe
    'sessione' del diario. Le riprese e le chiusure si accoppiano in ordine di tempo reale su tutte le
    partite (le sessioni non si sovrappongono mai: un cronista alla volta, e cambiare partita chiude la
    sessione): la riga va alla partita della chiusura, dove e' finito il tempo, o della ripresa se la
    chiusura manca. Una sessione ripresa in una partita e chiusa in un'altra ha una divisione in mezzo:
    si tratta come Telemetria.dividi() (a_cavallo()). Una ripresa senza chiusura finisce all'ultima riga
    della sua partita prima della ripresa dopo, salvo l'ultima di una partita che ha in memoria una
    sessione aperta: quella resta aperta (fine NULL) e la memoria ne riceve l'id. I minuti di gioco sono
    la differenza delle date di gioco agli estremi (i caricamenti in mezzo non si vedono). Restituisce
    quante sessioni ha ricostruito."""
    c = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='sessioni'").fetchone()
    db.executescript(SCHEMA)
    if c:
        return 0
    righe = db.execute("SELECT id, partita, reale, gioco, testo FROM eventi WHERE tipo='sessione' "
                       "ORDER BY reale, id").fetchall()
    aperte = {}
    for pid, v in db.execute("SELECT partita, valore FROM memoria WHERE chiave='sessione'"):
        try:
            v = json.loads(v)
        except ValueError:
            v = None
        if isinstance(v, dict):
            aperte[pid] = v
    divisioni = divisioni_fatte(db)
    sessioni, aperta = [], None
    for eid, pid, reale, gioco, testo in righe:
        if testo.startswith(APRE_SESSIONE):
            if aperta:
                sessioni.append(aperta)
            m = testo[testo.rfind('(') + 1:].rstrip('.)') if '(' in testo else ''
            aperta = {'id_evento': eid, 'partita': pid, 'inizio': reale, 'gioco_inizio': gioco,
                      'motore': m if m and m != '?' else None, 'fine': None, 'gioco_fine': None}
        elif testo.startswith(CHIUDE_SESSIONE) and aperta:
            da = aperta['partita']
            aperta.update(fine=reale, gioco_fine=gioco, partita=pid)
            sessioni.extend(a_cavallo(db, aperta, da, divisioni) if pid != da else [aperta])
            aperta = None
    if aperta:
        sessioni.append(aperta)
    ultima = {}
    for s in sessioni:
        ultima[s['partita']] = s
    n = 0
    for s in sessioni:
        if s['fine'] is None:
            if ultima.get(s['partita']) is s and s['partita'] in aperte:
                pass                     # la sessione ancora aperta in memoria: la chiudera' il cronista
            else:
                dopo = [x for x in sessioni if x['partita'] == s['partita'] and x['inizio'] > s['inizio']]
                limite = min((x['inizio'] for x in dopo), default=None)
                q = 'SELECT reale, gioco FROM eventi WHERE partita=? AND id>=?' + (' AND reale<?' if limite else '') \
                    + ' ORDER BY reale DESC, id DESC LIMIT 1'
                r = db.execute(q, (s['partita'], s['id_evento']) + ((limite,) if limite else ())).fetchone()
                s['fine'], s['gioco_fine'] = (r[0], r[1]) if r else (s['inizio'], s['gioco_inizio'])
        t0, t1 = secondi(s['inizio']), secondi(s['fine']) if s['fine'] else None
        durata = int(t1 - t0) if t0 is not None and t1 is not None and t1 >= t0 else 0
        mg = minuti_del_gioco(s['gioco_fine']) - minuti_del_gioco(s['gioco_inizio']) if s['gioco_fine'] else 0
        sid = db.execute('INSERT INTO sessioni (partita, inizio, fine, motore, secondi, gioco_inizio, gioco_fine, '
                         'minuti_gioco) VALUES (?,?,?,?,?,?,?,?)',
                         (s['partita'], s['inizio'], s['fine'], s['motore'], durata, s['gioco_inizio'],
                          s['gioco_fine'], max(0, mg))).lastrowid
        n += 1
        if s['fine'] is None:
            v = dict(aperte[s['partita']], id=sid)
            db.execute("UPDATE memoria SET valore=? WHERE partita=? AND chiave='sessione'",
                       (json.dumps(v, ensure_ascii=False), s['partita']))
    db.commit()
    return n


def con_schermate(db):
    """('schermate',) se la cronaca ha la tabella dell'archivio (archivio.py la crea all'avvio del cronista), se no ()."""
    return ('schermate',) if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='schermate'").fetchone() \
        else ()


def divisioni_fatte(db):
    """{istante reale di E: quando la divisione e' stata fatta} delle divisioni riuscite: la partita nata ha
    nell'impronta origine 'divisione' e 'reale' = l'istante dell'evento E, e la richiesta eseguita la nomina."""
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='richieste_eseguite'").fetchone():
        return {}
    fatte = dict(db.execute("SELECT partita_nuova, eseguita FROM richieste_eseguite "
                            "WHERE esito='fatta' AND partita_nuova IS NOT NULL"))
    divisioni = {}
    for pid, imp in db.execute('SELECT id, impronta FROM partite'):
        try:
            imp = json.loads(imp) if isinstance(imp, str) else None
        except ValueError:
            imp = None
        if isinstance(imp, dict) and imp.get('origine') == 'divisione' and isinstance(imp.get('reale'), str) and pid in fatte:
            divisioni[imp['reale']] = min(fatte[pid], divisioni.get(imp['reale'], fatte[pid]))
    return divisioni


def a_cavallo(db, s, da, divisioni):
    """Una sessione ripresa nella partita 'da' e chiusa in un'altra, s['partita']: una divisione ha portato la
    seconda parte da E in poi (E e' la prima riga di quella partita dopo la ripresa). Come Telemetria.dividi():
    se la divisione e' stata fatta a sessione chiusa (e cosi' se non si sa quando), i contatori l'hanno spezzata
    all'istante di E (contatori_dagli_eventi() del cronista), e si spezza in due righe anche qui; se la sessione
    era in corso, e' continuata tutta sulla partita nuova, e resta una riga sola della partita della chiusura."""
    e = db.execute('SELECT reale, gioco FROM eventi WHERE partita=? AND id>? AND reale>=? ORDER BY id LIMIT 1',
                   (s['partita'], s['id_evento'], s['inizio'])).fetchone()
    t0, t1, te = secondi(s['inizio']), secondi(s['fine']), secondi(e[0]) if e else None
    fatta = divisioni.get(e[0]) if e else None
    if None in (t0, t1, te) or te <= t0 or (fatta is not None and fatta < s['fine']):
        return [s]
    if te >= t1:
        return [dict(s, partita=da)]
    return [dict(s, partita=da, fine=e[0], gioco_fine=e[1]), dict(s, inizio=e[0], gioco_inizio=e[1])]


# ----- la telemetria di un cronista -------------------------------------------------------------
class Telemetria:
    """Le scritture delle tabelle per il cronista cr (cr.db, cr.partita, cr.mem, cr.evento...)."""

    def __init__(self, cr):
        self.cr = cr
        self.db = cr.db
        self.calore = {}            # (partita, z, cx, cy, metrica) -> valore ancora da sommare alla tabella
        self.scaricato = time.time()
        self.migliori = {}          # (ambito, partita, sessione, record) -> valore gia' nella tabella
        self.ultimo_punto = None    # (ora, x, y, z, veicolo) dell'ultimo punto della via percorsa
        self.salto = False          # il prossimo punto apre un tratto nuovo

    def ricomincia(self):
        """Dopo un errore a meta' giro (il cronista ha scartato il giro): le copie in memoria di cio' che
        la tabella contiene non valgono piu'."""
        self.calore, self.migliori, self.ultimo_punto, self.salto = {}, {}, None, False

    # ----- stato in memoria ------------------------------------------------------------------
    def stato(self):
        t = self.cr.mem.get('telemetria')
        if not isinstance(t, dict):
            t = self.cr.mem['telemetria'] = {}
        t.setdefault('ultimi', {})
        return t

    def sess(self):
        return self.stato().get('sess') or {}

    def con_aiuti(self):
        """Una partita «con aiuti» (trucchi di Iolo, modalita' dio: D6) non entra nei record di sempre. Il segno e'
        'aiuti' nell'impronta, che il cronista mette (segna_aiuti()) quando lo stato o il registro mostrano un trucco
        vero; da li' in poi (i record gia' presi prima restano)."""
        imp = self.cr.impronta or {}
        return bool(imp.get('aiuti')) or bool((self.cr.mem.get('stat') or {}).get('aiuti'))

    # ----- sessioni ---------------------------------------------------------------------------
    def apri(self, s, inizio):
        """La riga della sessione che si apre, e lo stato di sessione in memoria; l'id della riga."""
        cr = self.cr
        sid = self.db.execute('INSERT INTO sessioni (partita, inizio, motore, gioco_inizio, gioco_fine) VALUES (?,?,?,?,?)',
                              (cr.partita, istante(inizio), s.get('motore') if isinstance(s.get('motore'), str) else None,
                               gioco_di(s), gioco_di(s))).lastrowid
        st = cr.mem.get('stat') or {}
        sempre = {r[0]: r[1] for r in self.db.execute("SELECT record, valore FROM record WHERE ambito='sempre'")}
        # F5.6b: l'oro e il karma all'inizio, per il resoconto della sessione (aggregati.Resoconto)
        self.stato()['sess'] = {'id': sid, 'passi': st.get('passi', 0), 'luoghi': st.get('luoghi_visitati', 0),
                                'minuti': 0, 'sempre0': sempre, 'annunciati': [], 'giorno': None,
                                'oro': cr.oro(s) if s.get('inventario') is not None else None,
                                'karma': intero(s.get('karma'))}
        self.salto, self.ultimo_punto = True, None
        return sid

    def assicura(self, inizio, s):
        """Una sessione aperta in memoria senza la sua riga (aperta da un cronista di prima di F5.2 e
        ripresa adesso): la riga nasce ora, con l'inizio vero."""
        return self.apri(s or {}, inizio)

    def chiudi(self, sid, durata, fine, prec):
        """La sessione si chiude: calore, record che crescono, annunci dei record di sempre battuti
        (prima della riga 'Chiudi il gioco', che scrive il cronista), riga della sessione."""
        cr = self.cr
        t = self.stato()
        if prec:
            self.fine_viaggio(prec)
            self.fine_luce(prec)
            self.primati_periodici(prec, durata, fine)
        self.scarica()
        if prec:
            self.annunci(sid, prec, fine)
        self.aggiorna_riga(sid, durata, gioco_di(prec) if prec else None, fine=fine)
        t['sess'] = None
        self.salto, self.ultimo_punto = True, None
        cr.mem['telemetria'] = t

    def aggiorna_riga(self, sid, durata, gioco_fine, fine=None, minuti=None):
        if not sid:
            return
        if minuti is None:
            minuti = self.sess().get('minuti', 0)
        self.db.execute('UPDATE sessioni SET secondi=?, gioco_fine=COALESCE(?, gioco_fine), minuti_gioco=?, fine=? '
                        'WHERE id=?', (max(0, int(durata)), gioco_fine, int(minuti), istante(fine) if fine else None, sid))

    def chiudi_sospesa(self, sid, mem, durata, fine):
        """La riga di una sessione rimasta aperta in memoria di una partita che non e' la corrente."""
        t = mem.get('telemetria') if isinstance(mem.get('telemetria'), dict) else {}
        minuti = (t.get('sess') or {}).get('minuti', 0)
        self.aggiorna_riga(sid, durata, gioco_di(mem.get('prec')), fine=fine, minuti=minuti)
        if isinstance(mem.get('telemetria'), dict):
            mem['telemetria']['sess'] = None

    # ----- ogni campione ------------------------------------------------------------------------
    def campione(self, s, p, caricato, salto, dt, mossa, incontri, ora):
        """Uno stato elaborato: serie, calore, via percorsa, record. p e' lo stato precedente della
        partita ({} se non c'e'); salto dice se fra p e s c'e' un teletrasporto; dt i secondi reali dal
        campione precedente della sessione; mossa ('mare' o 'cielo', caselle) il tratto in un mezzo;
        incontri gli abitanti conosciuti in questo campione (senza i caricamenti)."""
        cr = self.cr
        reale, gioco = istante(ora), gioco_di(s)
        sid = cr.sessione_id
        t = self.stato()
        sess = t.get('sess') or {}
        if p and not caricato:
            dm = minuti_di_gioco(s) - minuti_di_gioco(p)
            if dm > 0 and sess:
                sess['minuti'] = sess.get('minuti', 0) + dm
        self.serie(s, sid, reale, gioco)
        self.presenza(s, dt)
        self.traccia(s, caricato or salto, ora, reale, gioco, sid)
        self.primati(s, p, caricato, mossa, incontri)
        if ora - self.scaricato >= SCARICO:
            self.periodico(s, ora)

    def periodico(self, s, ora):
        """Ogni SCARICO secondi: il calore alla tabella, la riga della sessione, i record che crescono."""
        cr = self.cr
        durata = cr.ultimo_segnale - cr.inizio_sessione if cr.in_sessione else 0
        if cr.in_sessione:
            self.primati_periodici(s, durata, None)
            self.aggiorna_riga(cr.sessione_id, durata, gioco_di(s))
        self.scarica()

    def scarica(self):
        """Il calore accumulato in memoria si somma alla tabella."""
        self.scaricato = time.time()
        if not self.calore:
            return
        self.db.executemany('INSERT INTO calore (partita, z, cx, cy, metrica, valore) VALUES (?,?,?,?,?,?) '
                            'ON CONFLICT (partita, z, cx, cy, metrica) DO UPDATE SET valore = valore + excluded.valore',
                            [k + (int(round(v)),) for k, v in self.calore.items() if round(v) > 0])
        self.calore = {}

    # ----- serie ----------------------------------------------------------------------------------
    def valori(self, s):
        """Le serie dello stato: {(metrica, chiave): valore} (l'oro solo se lo stato ha l'inventario)."""
        v = {}
        for k in ('karma', 'alcol'):
            if intero(s.get(k)) is not None:
                v[(k, '')] = s[k]
        membri = [m for m in s.get('compagnia') or [] if isinstance(m, dict) and intero(m.get('n')) is not None]
        v[('compagnia', '')] = len(membri)
        for m in membri:
            for k, nome in (('liv', 'livello'), ('esp', 'esperienza')):
                if intero(m.get(k)) is not None:
                    v[(nome, str(m['n']))] = m[k]
        oro = self.cr.oro(s)
        if oro is not None:
            v[('oro', '')] = oro
        # F5.5: i campi dello stato arricchito (PROGETTO_F5.md 2.5), dove ci sono
        for k in ('combattimento', 'solitario', 'vento'):
            if intero(s.get(k)) is not None:
                v[(k, '')] = s[k]
        if isinstance(s.get('libro'), list):
            v[('libro', '')] = len({q for q in s['libro'] if intero(q) is not None})
        for m in membri:
            if intero(m.get('obj')) is not None:
                v[('obj', str(m['n']))] = m['obj']
            st = maschera_stato(m.get('stato'))
            if st is not None:
                v[('stato', str(m['n']))] = st
        return v

    def serie(self, s, sid, reale, gioco):
        ultimi = self.stato()['ultimi']
        righe = []
        for (metrica, chiave), valore in self.valori(s).items():
            k = metrica + ('/' + chiave if chiave else '')
            if ultimi.get(k) != valore:
                ultimi[k] = valore
                righe.append((self.cr.partita, sid, reale, gioco, metrica, chiave, valore))
        if righe:
            self.db.executemany('INSERT INTO serie (partita, sessione, reale, gioco, metrica, chiave, valore) '
                                'VALUES (?,?,?,?,?,?,?)', righe)

    # ----- calore ---------------------------------------------------------------------------------
    def somma(self, z, x, y, metrica, v, partita=None):
        if not all(isinstance(n, int) for n in (x, y, z)):
            return
        k = (self.cr.partita if partita is None else partita, z, x // BLOCCO, y // BLOCCO, metrica)
        self.calore[k] = self.calore.get(k, 0) + v

    def presenza(self, s, dt):
        dt = min(max(dt, 0), MAX_DT)
        if not dt:
            return
        self.somma(s['z'], s['x'], s['y'], 'presenza', dt)
        v = s.get('veicolo')
        if v in MARE:
            self.somma(s['z'], s['x'], s['y'], 'mare', dt)
        elif v in CIELO:
            self.somma(s['z'], s['x'], s['y'], 'cielo', dt)

    def caduta(self, luogo):
        """Una morte dell'Avatar o un compagno caduto, dove e' successo ({x, y, z})."""
        if luogo:
            self.somma(luogo.get('z'), luogo.get('x'), luogo.get('y'), 'cadute', 1)

    # ----- via percorsa -----------------------------------------------------------------------------
    def traccia(self, s, salto, ora, reale, gioco, sid):
        if salto:
            self.salto = True
        v = s.get('veicolo') if intero(s.get('veicolo')) is not None else 0
        u = self.ultimo_punto
        punto = (s['x'], s['y'], s['z'], v)
        if not (self.salto or u is None or s['z'] != u[3] or (ora - u[0] >= PASSO_TRACCIA and punto != u[1:])):
            return
        self.db.execute('INSERT INTO tracce (partita, sessione, reale, gioco, x, y, z, veicolo, salto) VALUES (?,?,?,?,?,?,?,?,?)',
                        (self.cr.partita, sid, reale, gioco, s['x'], s['y'], s['z'], v, 1 if self.salto else 0))
        self.ultimo_punto, self.salto = (ora,) + punto, False

    # ----- record --------------------------------------------------------------------------------
    def valore(self, ambito, partita, sessione, nome):
        k = (ambito, partita, sessione, nome)
        if k not in self.migliori:
            r = self.db.execute('SELECT valore FROM record WHERE ambito=? AND partita=? AND sessione=? AND record=?', k).fetchone()
            self.migliori[k] = r[0] if r else None
        return self.migliori[k]

    def scrivi(self, ambito, partita, sessione, nome, valore, dettaglio, s, pos=True):
        """Una riga della tabella dei record; x, y, z sono dove si e' fatto il record (NULL senza pos)."""
        x, y, z = (s.get('x'), s.get('y'), s.get('z')) if pos else (None, None, None)
        self.db.execute('INSERT OR REPLACE INTO record (ambito, partita, sessione, record, valore, dettaglio, reale, gioco, x, y, z) '
                        'VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                        (ambito, partita, sessione, nome, valore, json.dumps(dettaglio or {}, ensure_ascii=False), adesso(),
                         gioco_di(s), x, y, z))
        self.migliori[(ambito, partita, sessione, nome)] = valore

    def luogo(self, s):
        """Il nome del luogo nella cui zona si trova lo stato, con la regola del diario (Cronista.zona(): 80
        caselle per le citta', 20 per il resto, vince la piu' vicina in proporzione), o None."""
        if not s or not all(intero(s.get(k)) is not None for k in ('x', 'y', 'z')):
            return None
        l = self.cr.zona(s)
        return l.get('nome') or l.get('en') if l else None

    def segna(self, nome, valore, s, dettaglio=None):
        """Un valore del record 'nome' raggiunto adesso (nello stato s): entra nelle righe della sessione,
        della partita e di sempre dove le batte. Un record puntuale di sempre battuto si annuncia subito.
        Nel dettaglio, oltre a quello che dice chi chiama, 'luogo' (il nome del luogo della cui zona si e',
        se c'e') e, nella riga di sempre, la partita (viva: la corrente), la sessione e l'Avatar."""
        cr = self.cr
        if valore is None or cr.partita is None:
            return
        r = RECORD[nome]
        sid = cr.sessione_id if cr.in_sessione else None
        pronto = []

        def dett():                      # calcolato solo se una riga si scrive davvero
            if not pronto:
                d = dict(dettaglio or {})
                if 'luogo' not in d:
                    l = self.luogo(s)
                    if l:
                        d['luogo'] = l
                pronto.append(d)
            return pronto[0]
        if r.get('sessione') and sid:
            if meglio(nome, valore, self.valore('sessione', cr.partita, sid, nome)):
                self.scrivi('sessione', cr.partita, sid, nome, valore, dett(), s)
        if meglio(nome, valore, self.valore('partita', cr.partita, 0, nome)):
            self.scrivi('partita', cr.partita, 0, nome, valore, dett(), s)
        if self.con_aiuti():
            return
        vecchio = self.valore('sempre', 0, 0, nome)
        if meglio(nome, valore, vecchio):
            self.scrivi('sempre', 0, 0, nome, valore, dict(dett(), partita=cr.partita, sessione=sid or 0, avatar=cr.avatar), s)
            sess = self.sess()
            if r.get('puntuale') and vecchio is not None and sess and nome not in sess.get('annunciati', []):
                self.annuncia(nome, valore, dettaglio, s)

    def annuncia(self, nome, valore, dettaglio, s, reale=None, pos=True):
        sess = self.sess()
        if sess:
            sess.setdefault('annunciati', []).append(nome)
        degno = RECORD[nome].get('degno')
        if degno is not None and valore < degno:
            return                       # battuto, ma troppo poco per il diario
        self.cr.evento(s, 'record', frase('Nuovo record: %s' % RECORD[nome]['testo'](valore, dettaglio or {})), nome,
                       pos=pos, reale=reale)

    def annunci(self, sid, prec, fine):
        """Alla chiusura: i record di sempre che questa sessione ha preso a un altro (c'erano all'inizio
        della sessione) e non ha ancora annunciato, con il valore finale."""
        sess = self.sess()
        if not sess or not sid:
            return
        prima = sess.get('sempre0') or {}
        for nome, valore, dettaglio in self.db.execute("SELECT record, valore, dettaglio FROM record WHERE ambito='sempre' "
                                                       'ORDER BY record').fetchall():
            try:
                d = json.loads(dettaglio)
            except ValueError:
                continue
            if not isinstance(d, dict) or d.get('sessione') != sid or d.get('partita') != self.cr.partita:
                continue
            if nome in RECORD and nome in prima and nome not in sess.get('annunciati', []) and meglio(nome, valore, prima[nome]):
                self.annuncia(nome, int(valore) if valore == int(valore) else valore, d, prec, reale=istante(fine), pos=False)

    def primati(self, s, p, caricato, mossa, incontri):
        """I record che si misurano campione per campione."""
        cr = self.cr
        t = self.stato()
        alcol = intero(s.get('alcol'))
        if alcol:
            self.segna('sbornia', alcol, s)
        oro = cr.oro(s)
        if oro:
            self.segna('forziere', oro, s)
        # viaggio per mare o in cielo: le caselle di fila nello stesso genere di mezzo, dal luogo di partenza (lo
        # stato prima del primo tratto) a quello d'arrivo (il primo stato fuori dal mezzo, o l'ultimo prima di un
        # caricamento, che interrompe il viaggio altrove)
        v = t.get('viaggio')
        if mossa and not caricato:
            genere, d = mossa
            if v and v.get('genere') != genere:
                self.fine_viaggio(s)
                v = None
            if not v:
                v = t['viaggio'] = {'genere': genere, 'caselle': 0.0, 'veicolo': s.get('veicolo'), 'da': self.luogo(p or s)}
            v['caselle'] += d
        elif v and (caricato or s.get('veicolo') not in (MARE if v.get('genere') == 'mare' else CIELO)):
            self.fine_viaggio(p if caricato and p else s)
        # karma: la striscia a 99 (minuti di gioco) e la risalita dalla fascia piu' bassa alla piu' alta
        k, m = intero(s.get('karma')), minuti_di_gioco(s)
        if k is not None and m:
            if caricato:
                self.fine_luce(p or s)
                t['ombra'] = m if k < 20 else None
            if k >= 99:
                if t.get('luce') is None:
                    t['luce'] = m
            elif t.get('luce') is not None:
                self.fine_luce(s)
            if k < 20:
                t['ombra'] = m
            elif k >= 80 and t.get('ombra') is not None:
                if not caricato and m >= t['ombra']:
                    self.segna('risalita', m - t['ombra'], s)
                t['ombra'] = None
        # abitanti conosciuti in un giorno di gioco
        g = m // 1440 if m else None
        inc = t.get('incontri') or {}
        if g is not None and inc.get('giorno') != g:
            inc = t['incontri'] = {'giorno': g, 'n': 0}
        if incontri and g is not None:
            inc['n'] += incontri
            self.segna('giornata_incontri', inc['n'], s)

    def tratta(self, v, s):
        """Il dettaglio di un record di viaggio: il mezzo e, se sono in una zona, i luoghi di partenza ('da') e
        d'arrivo ('a', dove si e' in s)."""
        d = {'veicolo': v.get('veicolo')}
        a = self.luogo(s)
        if v.get('da'):
            d['da'] = v['da']
        if a:
            d['a'] = a
        return d

    def fine_viaggio(self, s):
        t = self.stato()
        v = t.get('viaggio')
        t['viaggio'] = None
        if v and int(v.get('caselle', 0)) > 0:
            self.segna('traversata' if v.get('genere') == 'mare' else 'volo', int(v['caselle']), s, self.tratta(v, s))

    def fine_luce(self, s):
        t = self.stato()
        inizio = t.get('luce')
        t['luce'] = None
        if inizio is not None:
            m = minuti_di_gioco(s)
            if m > inizio:
                self.segna('luce_costante', m - inizio, s)

    def primati_periodici(self, s, durata, fine):
        """I record che crescono con la sessione (ogni SCARICO secondi e alla chiusura)."""
        cr = self.cr
        t = self.stato()
        sess = t.get('sess') or {}
        st = cr.mem.get('stat') or {}
        if durata > 0:
            self.segna('maratona', int(durata), s, {'motore': s.get('motore')})
        if sess:
            passi = int(st.get('passi', 0) - sess.get('passi', 0))
            if passi > 0:
                self.segna('instancabile', passi, s)
            luoghi = st.get('luoghi_visitati', 0) - sess.get('luoghi', 0)
            if luoghi > 0:
                self.segna('esploratore_lampo', luoghi, s)
        # il viaggio e la striscia di karma in corso valgono gia' per quel che sono
        v = t.get('viaggio')
        if v and int(v.get('caselle', 0)) > 0 and fine is None:
            self.segna('traversata' if v.get('genere') == 'mare' else 'volo', int(v['caselle']), s, self.tratta(v, s))
        if t.get('luce') is not None and fine is None and minuti_di_gioco(s) > t['luce']:
            self.segna('luce_costante', minuti_di_gioco(s) - t['luce'], s)
        # fedelta': ricalcolata una volta al giorno (locale) e alla chiusura
        oggi = datetime.date.fromtimestamp(cr.ultimo_segnale or time.time()).isoformat()
        if sess and (sess.get('giorno') != oggi or fine is not None):
            sess['giorno'] = oggi
            self.fedelta(s)

    def fedelta(self, s):
        """Giorni reali di fila con almeno una sessione, nella partita e su tutte le partite vive. Non ha un luogo
        (vale per giorni interi): la riga non ha posizione."""
        cr = self.cr
        ora = cr.ultimo_segnale or time.time()
        n = giorni_di_fila(self.db.execute('SELECT inizio, fine FROM sessioni WHERE partita=?', (cr.partita,)).fetchall(), ora)
        if n and meglio('fedelta', n, self.valore('partita', cr.partita, 0, 'fedelta')):
            self.scrivi('partita', cr.partita, 0, 'fedelta', n, {}, s, pos=False)
        if self.con_aiuti():
            return
        vive = [r[0] for r in self.db.execute('SELECT id FROM partite WHERE unita_in IS NULL')]
        if not vive:
            return
        n = giorni_di_fila(self.db.execute('SELECT inizio, fine FROM sessioni WHERE partita IN (%s)'
                                           % ','.join('?' * len(vive)), vive).fetchall(), ora)
        if n and meglio('fedelta', n, self.valore('sempre', 0, 0, 'fedelta')):
            self.scrivi('sempre', 0, 0, 'fedelta', n, {'partita': cr.partita, 'sessione': cr.sessione_id or 0,
                                                       'avatar': cr.avatar}, s, pos=False)

    def traguardo(self, tid, s, gia):
        """Un traguardo appena sbloccato (non 'gia' compiuto'): discesa rapida e corsa alle rune, in
        secondi di gioco reale dall'inizio della partita, se il diario l'ha vista cominciare e non c'e' tempo
        di gioco che non ha visto (un salvataggio piu' avanti giocato senza cronista: i secondi sarebbero pochi)."""
        nome = {'g_profondo': 'discesa_rapida', 'g_rune_8': 'corsa_rune'}.get(tid)
        if not nome or gia or not self.dall_inizio() or self.cr.mem.get('tempo_non_visto'):
            return
        st = self.cr.mem.get('stat') or {}
        self.segna(nome, int(st.get('secondi_totali', st.get('secondi_di_gioco', 0))), s,
                   {'giorni': st.get('giorni', 0)})

    def dall_inizio(self):
        """La partita e' cominciata sotto gli occhi del cronista: il suo primo stato e' del primo giorno di
        gioco, entro le 10."""
        return dal_principio((self.cr.impronta or {}).get('gioco'))

    # ----- unire e dividere -------------------------------------------------------------------------
    def ricalcola_partita(self, pid):
        """I record di partita che hanno righe di sessione: il migliore fra le sessioni della partita."""
        for nome, r in RECORD.items():
            if not r.get('sessione'):
                continue
            righe = self.db.execute("SELECT valore, dettaglio, reale, gioco, x, y, z FROM record WHERE ambito='sessione' "
                                    'AND partita=? AND record=?', (pid, nome)).fetchall()
            self.db.execute("DELETE FROM record WHERE ambito='partita' AND partita=? AND record=?", (pid, nome))
            if not righe:
                continue
            b = min(righe, key=lambda x: x[0]) if nome in MINIMI else max(righe, key=lambda x: x[0])
            self.db.execute("INSERT INTO record (ambito, partita, sessione, record, valore, dettaglio, reale, gioco, x, y, z) "
                            "VALUES ('partita',?,0,?,?,?,?,?,?,?,?)", (pid, nome) + tuple(b))

    def ricalcola_fedelta(self, pid):
        n = giorni_di_fila(self.db.execute('SELECT inizio, fine FROM sessioni WHERE partita=?', (pid,)).fetchall(), time.time())
        self.db.execute("DELETE FROM record WHERE ambito='partita' AND partita=? AND record='fedelta'", (pid,))
        if n:
            self.db.execute("INSERT INTO record (ambito, partita, sessione, record, valore, dettaglio, reale) "
                            "VALUES ('partita',?,0,'fedelta',?,'{}',?)", (pid, n, adesso()))

    def unisci(self, a, b):
        """A confluisce in B (vedi l'intestazione)."""
        self.scarica()
        for t in ('sessioni', 'serie', 'tracce') + con_schermate(self.db):
            self.db.execute('UPDATE %s SET partita=? WHERE partita=?' % t, (b, a))
        self.db.execute('INSERT INTO calore (partita, z, cx, cy, metrica, valore) SELECT ?, z, cx, cy, metrica, valore '
                        'FROM calore WHERE partita=? ON CONFLICT (partita, z, cx, cy, metrica) '
                        'DO UPDATE SET valore = valore + excluded.valore', (b, a))
        self.db.execute('DELETE FROM calore WHERE partita=?', (a,))
        self.db.execute("UPDATE record SET partita=? WHERE ambito='sessione' AND partita=?", (b, a))
        # discesa rapida e corsa alle rune: il migliore delle due partite
        for nome in RECORD:
            if RECORD[nome].get('sessione') or nome == 'fedelta':
                continue
            ra = self.db.execute("SELECT valore FROM record WHERE ambito='partita' AND partita=? AND record=?", (a, nome)).fetchone()
            rb = self.db.execute("SELECT valore FROM record WHERE ambito='partita' AND partita=? AND record=?", (b, nome)).fetchone()
            if ra and meglio(nome, ra[0], rb[0] if rb else None):
                self.db.execute("DELETE FROM record WHERE ambito='partita' AND partita=? AND record=?", (b, nome))
                self.db.execute("UPDATE record SET partita=? WHERE ambito='partita' AND partita=? AND record=?", (b, a, nome))
        self.db.execute("DELETE FROM record WHERE ambito='partita' AND partita=?", (a,))
        self.ricalcola_partita(b)
        self.ricalcola_fedelta(b)
        self.db.execute("UPDATE record SET dettaglio=json_set(dettaglio, '$.partita', ?) WHERE ambito='sempre' "
                        "AND json_valid(dettaglio) AND json_extract(dettaglio, '$.partita')=?", (b, a))
        self.migliori = {}

    def dividi(self, a, a2, e_reale, e_gioco, sid_corrente):
        """Da E (istante e_reale, data di gioco e_gioco) la partita A e' A' (vedi l'intestazione);
        sid_corrente e' la sessione in corso di A se A e' la partita corrente."""
        self.scarica()
        t_e = secondi(e_reale)
        spostate = [r[0] for r in self.db.execute('SELECT id FROM sessioni WHERE partita=? AND (inizio>=? OR id=?)',
                                                  (a, e_reale, sid_corrente or -1))]
        # una sessione chiusa a cavallo di E si spezza: la seconda meta' e' una riga nuova di A'
        for sid, inizio, fine, motore, g0, g1, mg in self.db.execute(
                'SELECT id, inizio, fine, motore, gioco_inizio, gioco_fine, minuti_gioco FROM sessioni '
                'WHERE partita=? AND inizio<? AND fine>? AND id!=?', (a, e_reale, e_reale, sid_corrente or -1)).fetchall():
            t0, t1 = secondi(inizio), secondi(fine)
            if t0 is None or t1 is None or t_e is None or t1 <= t0:
                continue
            quota = (t_e - t0) / (t1 - t0)
            m1 = minuti_del_gioco(e_gioco) - minuti_del_gioco(g0) if e_gioco and g0 else int(mg * quota)
            m1 = min(max(0, m1), mg)
            nuovo = self.db.execute('INSERT INTO sessioni (partita, inizio, fine, motore, secondi, gioco_inizio, gioco_fine, '
                                    'minuti_gioco) VALUES (?,?,?,?,?,?,?,?)',
                                    (a2, e_reale, fine, motore, int(t1 - t_e), e_gioco, g1, mg - m1)).lastrowid
            self.db.execute('UPDATE sessioni SET fine=?, secondi=?, gioco_fine=?, minuti_gioco=? WHERE id=?',
                            (e_reale, int(t_e - t0), e_gioco or g1, m1, sid))
            for tab in ('serie', 'tracce'):
                self.db.execute('UPDATE %s SET partita=?, sessione=? WHERE partita=? AND sessione=? AND reale>=?' % tab,
                                (a2, nuovo, a, sid, e_reale))
            for tab in con_schermate(self.db):
                self.db.execute('UPDATE %s SET sessione=? WHERE partita=? AND sessione=? AND reale>=?' % tab,
                                (nuovo, a, sid, e_reale))
        if spostate:
            dentro = ','.join('?' * len(spostate))
            self.db.execute('UPDATE sessioni SET partita=? WHERE id IN (%s)' % dentro, [a2] + spostate)
            for tab in ('serie', 'tracce'):
                self.db.execute('UPDATE %s SET partita=? WHERE partita=? AND sessione IN (%s)' % (tab, dentro), [a2, a] + spostate)
            self.db.execute("UPDATE record SET partita=? WHERE ambito='sessione' AND partita=? AND sessione IN (%s)" % dentro,
                            [a2, a] + spostate)
            self.db.execute("UPDATE record SET dettaglio=json_set(dettaglio, '$.partita', ?) WHERE ambito='sempre' "
                            "AND json_valid(dettaglio) AND json_extract(dettaglio, '$.partita')=? "
                            "AND json_extract(dettaglio, '$.sessione') IN (%s)" % dentro, [a2, a] + spostate)
        for tab in ('serie', 'tracce'):
            self.db.execute('UPDATE %s SET partita=? WHERE partita=? AND sessione IS NULL AND reale>=?' % tab, (a2, a, e_reale))
        # le schermate seguono la loro riga di diario (il cronista ha gia' spostato gli eventi da E in poi), quelle
        # senza riga l'istante dello scatto
        for tab in con_schermate(self.db):
            self.db.execute("UPDATE %s SET partita=? WHERE partita=? AND ('schermata:' || id IN (SELECT rif FROM eventi "
                            "WHERE partita=? AND tipo='schermata') OR (reale>=? AND 'schermata:' || id NOT IN "
                            "(SELECT rif FROM eventi WHERE tipo='schermata' AND rif IS NOT NULL)))" % tab,
                            (a2, a, a2, e_reale))
            # la riga di diario decide la partita, l'istante la sessione spezzata: una schermata la cui sessione non e'
            # della sua partita (archiviata dopo l'uscita, con la riga dopo «Chiudi il gioco» ma lo scatto dentro la
            # sessione; o E proprio alla fine di una sessione) prende la sessione della sua partita che comprende lo
            # scatto, o nessuna
            self.db.execute('UPDATE {t} SET sessione=(SELECT s.id FROM sessioni s WHERE s.partita={t}.partita AND '
                            's.inizio<={t}.reale AND (s.fine IS NULL OR s.fine>={t}.reale) ORDER BY s.inizio DESC, s.id DESC '
                            'LIMIT 1) WHERE partita IN (?, ?) AND sessione IS NOT NULL AND NOT EXISTS (SELECT 1 FROM sessioni '
                            's2 WHERE s2.id={t}.sessione AND s2.partita={t}.partita)'.format(t=tab), (a, a2))
        for pid in (a, a2):
            self.ricalcola_partita(pid)
            self.ricalcola_fedelta(pid)
        self.migliori = {}
