#!/usr/bin/env python3
"""Aggregati di Britannia (F5.6, contratto F5.6A): dal registro degli eventi al cubo dei conteggi, alle battaglie e ai
record del motore. Il contratto, con le metriche, le loro chiavi e le regole, e' studio/METRICHE.md: qui c'e' il codice
che lo realizza, e ogni cambiamento di una regola va scritto li' (e fa crescere VERSIONE, che all'avvio fa rifare tutto).

Il cronista (cronista.py) crea un Aggregati e lo chiama:
  - giro(): a ogni giro, subito dopo l'assorbimento della coda (registro.giro()), in una transazione sua. Rifa' le
    partite segnate «sporche» (tabella aggregati, chiave 'sporche': le segna registro.py quando l'albero dei rami cambia
    i segni di abbandono, 'storia', o quando gli eventi cambiano partita, 'tutto'), poi somma gli eventi nuovi di
    'telemetria' (id oltre 'hw'), chiude le battaglie ferme da PAUSA secondi e ricorda fin dove e' arrivato. Un errore
    disfa il passo (i suoi segni restano: si riprova al giro dopo) e non ferma il diario; una partita che non si rifa'
    (archivio illeggibile) resta com'era e segnata, senza fermare le altre ne' perdere i suoi eventi nuovi;
  - stima() e caricato(): dal confronto di due stati, le uccisioni riconosciute dall'esperienza (solo dove il registro
    non le da' gia': una ScummVM con il registro spento), che vanno nella tabella stime_uccisioni e subito nel
    cubo, e il loro abbandono quando un caricamento riporta la partita indietro;
  - campione(): a ogni stato, il record «Hic! Hic! Hic!» (dal contatore 'hic' di vivo.json), cio' che serve a dire se
    il registro ha seguito la partita per intero (memoria 'registro', registro_parziale()) e i cambi della compagnia
    (aggregati 'compagnia:S': l'oro passato in un dialogo con un membro della compagnia non e' ne' speso ne' incassato);
  - conteggio(): il valore di una condizione 'conteggio' sulla storia della partita, da una copia in memoria del cubo
    (mai una query al secondo);
  - ricalcola_tutto(): il comando --ricalcola-statistiche.
Il cronista crea anche un Resoconto (F5.6b, PROGETTO_F5.md §6.2, «Extra nati dalla telemetria») e lo chiama alla chiusura
di ogni sessione (Cronista.chiudi_sessione(), chiudi_sospesa()): il resoconto della sessione e i bollettini delle sue
battaglie, nella tabella 'resoconti' (sessione INTEGER PRIMARY KEY, partita, testo, dati JSON, reale), dal diario della
sessione, dalla sua riga di 'sessioni', dal cubo (ambito 'sessione'), dalle battaglie e dalle conversazioni; la riga di
diario 'resoconto' (rif 'sessione:ID') la scrive il cronista. I campi di 'dati' sono descritti in Resoconto.componi().

Prestazioni: gli eventi di un giro si sommano prima in memoria (un dizionario per chiave del cubo), e il cubo riceve una
scrittura per chiave; i record si confrontano con una copia in memoria dei migliori. Una battaglia lunga (centinaia di
eventi in un giro) sta sotto i 50 ms.
"""
import calendar
import json
import math
import os
import sys
import time
import traceback

import registro
import telemetria
from telemetria import gioco_da_minuti, intero, minuti_di_gioco

VERSIONE = 3                 # la versione delle regole (METRICHE.md): cambiandola, all'avvio si rifa' tutto
# 2 (6 ottobre, correzioni F5.6A): l'oro conta solo con un PNG fuori dalla compagnia e dalla parte della compagnia; le
# battaglie si allungano solo con eventi di combattimento; le serie dei record ripartono a ogni caricamento; i record
# di sessione e di partita stanno sull'evento che li ha fatti; gli id delle battaglie restano nei rifacimenti
# 3 (onda 3, 23/12/2026): la metrica 'pacifici' e l'esito 'aggressione' (chi non era un nemico, METRICHE.md §3.1 e §6)
SCHEMA = """
CREATE TABLE IF NOT EXISTS conteggi (partita INTEGER NOT NULL, ambito TEXT NOT NULL, sessione INTEGER NOT NULL DEFAULT 0,
    lettura TEXT NOT NULL, metrica TEXT NOT NULL, k1 TEXT NOT NULL DEFAULT '', k2 TEXT NOT NULL DEFAULT '',
    n INTEGER NOT NULL, somma REAL NOT NULL DEFAULT 0, massimo REAL, stima INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (partita, ambito, sessione, lettura, metrica, k1, k2));
CREATE TABLE IF NOT EXISTS battaglie (id INTEGER PRIMARY KEY AUTOINCREMENT, partita INTEGER NOT NULL, sessione INTEGER,
    ramo TEXT, abbandonata INTEGER NOT NULL DEFAULT 0, reale_inizio TEXT, reale_fine TEXT, gm_inizio INTEGER,
    gm_fine INTEGER, x INTEGER, y INTEGER, z INTEGER, luogo TEXT, nemici TEXT NOT NULL DEFAULT '{}',
    uccisi TEXT NOT NULL DEFAULT '{}', danni_fatti INTEGER NOT NULL DEFAULT 0, danni_subiti INTEGER NOT NULL DEFAULT 0,
    cadute INTEGER NOT NULL DEFAULT 0, esito TEXT, stima INTEGER NOT NULL DEFAULT 0, s TEXT, r INTEGER, n_primo INTEGER,
    n_ultimo INTEGER, eventi INTEGER NOT NULL DEFAULT 0, dettaglio TEXT NOT NULL DEFAULT '{}');
CREATE INDEX IF NOT EXISTS battaglie_partita ON battaglie (partita, reale_inizio);
CREATE TABLE IF NOT EXISTS stime_uccisioni (id INTEGER PRIMARY KEY AUTOINCREMENT, partita INTEGER NOT NULL,
    sessione INTEGER, reale TEXT NOT NULL, gm INTEGER, x INTEGER, y INTEGER, z INTEGER, attore INTEGER, specie INTEGER,
    esp INTEGER, abbandonato INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS stime_partita ON stime_uccisioni (partita, gm);
CREATE TABLE IF NOT EXISTS aggregati (chiave TEXT PRIMARY KEY, valore TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS resoconti (sessione INTEGER PRIMARY KEY, partita INTEGER, testo TEXT NOT NULL DEFAULT '',
    dati TEXT NOT NULL DEFAULT '{}', reale TEXT);
CREATE INDEX IF NOT EXISTS resoconti_partita ON resoconti (partita, sessione);
"""
LETTURE = ('storia', 'vissuto')
PAUSA = 30                   # secondi reali fra due eventi di combattimento oltre i quali la battaglia e' finita
ORA_DI_GIOCO = 60            # minuti: chi ha colpito la compagnia da meno di tanto non e' un pacifico
RAGGIO = 48                  # caselle dal punto d'inizio entro cui un combattimento e' la stessa battaglia
VICINO = 3                   # progressivi al piu' fra il pagamento e la merce (acquisti, vendite)
MAX_EVENTI = 50000           # eventi sommati in un giro (una coda arretrata si smaltisce in piu' giri)
ERRORI_PRIMA_DI_ISOLARE = 3  # giri di fila con lo stesso errore dopo i quali si cerca l'evento che lo causa
MAX_SCARTATI_AGG = 1000      # eventi messi da parte ricordati (aggregati 'scartati')
MAX_SESSIONI_REGISTRO = 500  # sessioni del motore ricordate nella memoria 'registro' di una partita
LETTURA_CARRIERA = 60        # secondi di validita' dei conteggi di carriera letti dal cubo
ORO = 88
SPADA_DI_VETRO = 48
# i bit di 'reag' e 'prestati' (Magic::cast, N:core/magic.cpp, obj_n_reagent): mandragora, belladonna, perla nera,
# muschio sanguigno, seta di ragno, aglio, ginseng, cenere sulfurea
REAGENTI = (69, 70, 65, 66, 71, 67, 68, 72)
CANZONE = (6, 7, 8, 9, 8, 7, 8, 7, 6, 7, 6, 5, 3)      # «Pietre», la canzone di Selganor (A064_Selganor.u6s:150-157)
OTTAVO_CERCHIO = range(112, 128)
AVVIO = minuti_di_gioco({'data': '7-04-0161', 'ora': '08:00'})
# le condizioni contano n, salvo queste (le monete); e queste contano solo la compagnia (k2 di sole cifre)
SOMMA_CONDIZIONE = frozenset({'oro_speso', 'oro_ricevuto'})
SOLO_COMPAGNIA = frozenset({'uccisioni', 'incantesimi'})
COMBATTIMENTO = frozenset({'attacco', 'danno', 'uccisione', 'morte', 'nave_perduta', 'veleno', 'incantesimo',
                           'stima_uccisione'})
# la compagnia quando non si sa (eventi di una sessione del motore di cui il cronista non ha visto uno stato prima):
# l'Avatar, Dupre, Shamino e Iolo, la compagnia dell'inizio (Iolo non la lascia mai: A004_Iolo.u6s, 'leav')
COMPAGNIA_DI_SERIE = frozenset({1, 2, 3, 4})
MAX_COMPAGNIA = 1000         # cambi della compagnia ricordati per sessione del motore (aggregati 'compagnia:S')
RIPROVA_ARCHIVIO = 300       # secondi fra due tentativi di rifare una partita il cui archivio non si legge
COLONNE = registro.COLONNE_EVENTO
UPSERT = ('INSERT INTO conteggi (partita, ambito, sessione, lettura, metrica, k1, k2, n, somma, massimo, stima) '
          'VALUES (?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT (partita, ambito, sessione, lettura, metrica, k1, k2) DO UPDATE '
          'SET n = n + excluded.n, somma = somma + excluded.somma, massimo = CASE WHEN excluded.massimo IS NULL THEN '
          'massimo WHEN massimo IS NULL OR excluded.massimo > massimo THEN excluded.massimo ELSE massimo END, '
          'stima = MAX(stima, excluded.stima)')


def migra(db):
    """Le tabelle della F5.6 e la colonna 'aiuti' dei traguardi (METRICHE.md §8)."""
    db.executescript(SCHEMA)
    if 'aiuti' not in {r[1] for r in db.execute('PRAGMA table_info(traguardi)')}:
        db.execute('ALTER TABLE traguardi ADD COLUMN aiuti INTEGER NOT NULL DEFAULT 0')
    db.commit()


# ----- chiavi -----------------------------------------------------------------------------------------------------------
def k(v):
    """Una chiave del cubo: i numeri in decimale, le sigle come sono, il resto ''."""
    if isinstance(v, bool):
        return '1' if v else '0'
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str) and len(v) <= 64:
        return v
    return ''


def cifre(t):
    """t e' un testo di sole cifre ASCII: str.isdigit() da sola accetta anche '²', su cui int() fallisce (un evento cosi'
    fermava il passo degli aggregati: rilievo 14 dell'audit del 15/12/2026)."""
    return isinstance(t, str) and t.isascii() and t.isdigit()


def della_compagnia(chiave):
    """La chiave e' un membro della compagnia (o la sua nave, '0'): solo cifre (METRICHE.md §2)."""
    return cifre(chiave)


def chi(d):
    """L'autore dell'evento (METRICHE.md §2)."""
    da = intero(d.get('da'))
    if da is None:
        return ''
    if d.get('compagnia') in (1, True):
        return str(da)
    das = intero(d.get('das'))
    return 'specie:%d' % das if das is not None else 'attore:%d' % da


def origine(d):
    c = chi(d)
    return c if c else 'causa:' + k(d.get('causa'))


def mezzo(d):
    arma, inc = intero(d.get('arma')), intero(d.get('inc'))
    if inc is not None and (d.get('causa') == 'incantesimo' or arma is None):
        return 'inc:%d' % inc
    if arma is not None:
        return 'arma:%d' % arma
    return 'causa:' + k(d.get('causa'))


_ISTANTI = {}


def secondi(reale):
    """telemetria.secondi() senza strptime (l'istante e' sempre 'AAAA-MM-GGTHH:MM:SSZ'), con una piccola memoria: gli
    eventi di un secondo ne hanno uno solo."""
    v = _ISTANTI.get(reale)
    if v is None and reale not in _ISTANTI:
        try:
            if not (isinstance(reale, str) and len(reale) == 20 and reale[4] == '-' and reale[10] == 'T' and reale[19] == 'Z'):
                raise ValueError
            v = float(calendar.timegm((int(reale[0:4]), int(reale[5:7]), int(reale[8:10]), int(reale[11:13]),
                                       int(reale[14:16]), int(reale[17:19]))))
        except (ValueError, TypeError):
            v = telemetria.secondi(reale)
        if len(_ISTANTI) > 4096:
            _ISTANTI.clear()
        _ISTANTI[reale] = v
    return v


def morte_avatar(e, d):
    """Una 'morte' dell'Avatar: con "avatar":1, o dell'attore 1 (l'Avatar e' sempre l'attore 1)."""
    return d.get('avatar') in (1, True) or intero(d.get('a')) == 1


def morte_compagno(e, d):
    """Una 'morte' di un compagno: con "compagno":1, o stimata (le stime ci sono solo per la compagnia)."""
    return d.get('compagno') in (1, True) or bool(e.get('stima'))


def di_combattimento(e):
    """L'evento e' di combattimento (METRICHE.md §6): un attacco contro un attore (non un oggetto), un danno,
    un'uccisione, una morte, una nave perduta, un avvelenamento (non una cura), un incantesimo con un bersaglio attore o
    lanciato da fuori della compagnia, un'uccisione stimata. Solo questi aprono e allungano una battaglia."""
    t, d = e['tipo'], e['d']
    if t == 'attacco':
        return d.get('oggetto') not in (1, True)
    if t == 'veleno':
        return d.get('on') in (1, True)
    if t == 'incantesimo':
        return intero(d.get('a')) is not None or ('compagnia' in d and d['compagnia'] not in (1, True))
    return t in COMBATTIMENTO


def verso(op, a, da, png):
    """Da che parte va un oggetto che cambia di mano in un dialogo, per la compagnia: 1 entra (un 'nuovo' o un
    'passato' a un attore che non e' il PNG), -1 esce (un 'tolto' da un attore che non e' il PNG, un 'passato' al PNG),
    0 resta dov'era (il PNG con le sue cose: Blaine, Heftimus e gli altri che si mettono in tasca le monete pagate, con
    un 'nuovo' a se stessi; un 'passato' fra due membri)."""
    if op == 'tolto':
        return -1 if a != png else 0
    if op == 'nuovo':
        return 1 if a != png else 0
    if op == 'passato':
        if da is None:
            return 1 if a != png else 0
        if a == png and da != png:
            return -1
        if a != png and da == png:
            return 1
    return 0


def positivo(v):
    v = intero(v)
    return v if v is not None and v > 0 else 0


def plurale(n, uno, molti):
    return '%d %s' % (n, uno if n == 1 else molti)


# ----- i record del motore (METRICHE.md §7): si aggiungono a quelli di F5.2 --------------------------------------------
def _durata(v, _d):
    return telemetria.durata_it(int(v))


RECORD_MOTORE = {
    'colpo_forte': dict(sessione=True, degno=20, testo=lambda v, d: 'il colpo più forte, %s in un colpo solo'
                        % plurale(int(v), 'punto ferita', 'punti ferita')),
    'spada_di_vetro': dict(sessione=True, degno=1, testo=lambda v, d: "la spada di vetro, una creatura da %s abbattuta "
                           "con la lama più fragile" % plurale(int(v), "punto d'esperienza", "punti d'esperienza")),
    'battaglia_lunga': dict(sessione=True, degno=120, testo=lambda v, d: 'la battaglia più lunga, %s di scontro'
                            % _durata(v, d)),
    'strage': dict(sessione=True, degno=5, testo=lambda v, d: 'strage, %s in una battaglia'
                   % plurale(int(v), 'nemico abbattuto', 'nemici abbattuti')),
    'nemico_temibile': dict(sessione=True, degno=30, testo=lambda v, d: 'il nemico più temibile, una creatura da %s'
                            % plurale(int(v), "punto d'esperienza", "punti d'esperienza")),
    'mano_ferma': dict(sessione=True, degno=8, testo=lambda v, d: 'mano ferma, %s di fila'
                       % plurale(int(v), 'colpo a segno', 'colpi a segno')),
    'notte_di_magia': dict(sessione=True, degno=10, testo=lambda v, d: 'notte di magia, %s in una sessione'
                           % plurale(int(v), 'incantesimo', 'incantesimi')),
    'cerchio_alto': dict(sessione=False, minimo=True, testo=lambda v, d: "il cerchio più alto, il primo incantesimo "
                         "dell'ottavo cerchio dopo %s di Britannia" % telemetria.tempo_di_gioco_it(int(v))),
    'grande_acquisto': dict(sessione=True, degno=200, testo=lambda v, d: "grande acquisto, %s in un colpo solo"
                            % plurale(int(v), "moneta d'oro", "monete d'oro")),
    'cliente_affezionato': dict(sessione=False, degno=500, testo=lambda v, d: "cliente affezionato, %s spese con lo "
                                "stesso mercante" % plurale(int(v), "moneta d'oro", "monete d'oro")),
    'gran_chiacchierone': dict(sessione=True, degno=300, testo=lambda v, d: 'gran chiacchierone, una conversazione di %s'
                               % _durata(v, d)),
    'bibliotecario': dict(sessione=True, degno=3, testo=lambda v, d: 'bibliotecario, %s in una sessione'
                          % plurale(int(v), 'testo letto', 'testi letti')),
    'hic': dict(sessione=True, degno=5, testo=lambda v, d: 'Hic! Hic! Hic!, %s in una sola sbornia'
                % plurale(int(v), 'inciampo', 'inciampi')),
    'banchetto': dict(sessione=False, degno=8, testo=lambda v, d: 'banchetto, %s in un giorno di Britannia'
                      % plurale(int(v), 'pasto', 'pasti')),
    'pesca_miracolosa': dict(sessione=True, degno=5, testo=lambda v, d: 'pesca miracolosa, %s in una sessione'
                             % plurale(int(v), 'pesce', 'pesci')),
    'tocco_leggero': dict(sessione=True, degno=3, testo=lambda v, d: 'il tocco leggero, %s di fila senza farsi cogliere'
                          % plurale(int(v), 'furto', 'furti')),
    'sul_filo': dict(sessione=True, minimo=True, testo=lambda v, d: "sul filo della spada, l'Avatar ancora in piedi con %s"
                     % plurale(int(v), 'punto ferita', 'punti ferita')),
}
DAGLI_STATI = frozenset({'hic'})          # record che non vengono dagli eventi: il ricalcolo li lascia come sono
DAGLI_EVENTI = frozenset(RECORD_MOTORE) - DAGLI_STATI


def registra_record():
    """I record del motore entrano in telemetria.RECORD (frase del diario, soglie, minimi): cosi' i meccanismi di F5.2
    (annunci alla chiusura della sessione, unione e divisione delle partite) valgono anche per loro."""
    for nome, r in RECORD_MOTORE.items():
        telemetria.RECORD.setdefault(nome, dict(r, motore=True))
        if r.get('minimo'):
            telemetria.MINIMI.add(nome)


registra_record()


# ----- che cosa porta un evento al cubo (METRICHE.md §3) -----------------------------------------------------------------
class Contesto:
    """Cio' che serve ricordare degli eventi recenti di una sessione del motore: l'ultima uccisione (per l'autore della
    morte che la segue), il pagamento e l'oggetto dato in attesa della loro contropartita, le note suonate, chi ha
    attaccato la compagnia (per i 'pacifici')."""
    __slots__ = ('uccisione', 'oro', 'oggetto', 'note', 'strumento', 'ostili')

    def __init__(self):
        self.uccisione = None    # (n, a, chi)
        self.oro = None          # (n, png, qta, reale) del pagamento
        self.oggetto = None      # (n, png, obj)
        self.note = []
        self.strumento = None
        self.ostili = {}         # attore -> il minuto di gioco dell'ultimo colpo dato alla compagnia


def senza_esperienza(d):
    """La vittima di un'uccisione della compagnia non era un nemico per il gioco: l'esperienza del colpo e' 0, che
    actor_hit() da' solo per chi non e' ne' malvagio ne' caotico (actor.lua, alignment_is_evil()). Senza il campo non lo si
    sa. L'originale non tocca il karma per questo: lo tolgono solo le guardie, chiamate da chi grida aiuto."""
    return d.get('compagno') not in (1, True) and intero(d.get('esp')) == 0 and della_compagnia(chi(d))


def contributi(e, ctx, out):
    """Le righe del cubo di un evento: tuple (metrica, k1, k2, n, somma, massimo) aggiunte a out. ctx e' il Contesto
    della sua sessione del motore. Restituisce le cose notevoli per i record (acquisti appaiati, canzoni)."""
    t, d = e['tipo'], e['d']
    n_ev = intero(e.get('n'))
    out.append(('eventi', t, '', 1, 0, None))
    if ctx is not None:
        if t == 'caricamento':
            ctx.ostili.clear()
        elif t in ('attacco', 'danno', 'incantesimo'):
            _, nemico, aggressore = ostilita(e)
            if aggressore and nemico:
                ctx.ostili[nemico[0]] = intero(e.get('gm')) or 0
    if t == 'attacco':
        de = positivo(d.get('de'))
        c = chi(d)
        if d.get('oggetto') in (1, True):
            out.append(('colpi_oggetti', k(d.get('as')), c, 1, de, de))
        else:
            esito = k(d.get('esito'))
            d255 = d.get('d255') in (1, True)
            out.append(('colpi', esito, c, 1, de, None if d255 else de))
            if della_compagnia(c):
                out.append(('colpi_arma', k(d.get('arma')), esito, 1, de, None if d255 else de))
            if d255:
                out.append(('colpi_255', k(d.get('arma')), c, 1, de, de))
    elif t == 'danno':
        dan = positivo(d.get('dan'))
        if d.get('compagno') in (1, True):
            out.append(('danni_subiti', origine(d), k(d.get('a')), 1, dan, dan))
        else:
            out.append(('danni_fatti', mezzo(d), chi(d), 1, dan, dan))
    elif t == 'uccisione':
        c = chi(d)
        if ctx is not None:
            ctx.uccisione = (n_ev, intero(d.get('a')), c)
        if d.get('compagno') not in (1, True):
            esp = positivo(d.get('esp'))
            out.append(('uccisioni', k(d.get('as')), c, 1, esp, esp))
            a = intero(d.get('a'))
            if a is not None and 1 <= a <= 202:
                out.append(('png_uccisi', str(a), c, 1, 0, None))
            # onda 3: chi non era un nemico e non aveva attaccato la compagnia nell'ultima ora di gioco
            if senza_esperienza(d) and not (ctx is not None and a in ctx.ostili and
                                            (intero(e.get('gm')) or 0) - ctx.ostili[a] <= ORA_DI_GIOCO):
                out.append(('pacifici', k(d.get('as')), c, 1, 0, None))
    elif t == 'stima_uccisione':
        esp = positivo(d.get('esp'))
        out.append(('uccisioni', k(d.get('as')), chi(d), 1, esp, esp))
    elif t == 'nave_perduta':
        out.append(('navi_perdute', origine(d), '', 1, 0, None))
    elif t == 'morte':
        a = intero(d.get('a'))
        prima = ctx.uccisione if ctx is not None else None
        da_prima = prima is not None and n_ev is not None and prima[0] is not None and prima[0] == n_ev - 1 \
            and prima[1] == a
        autore = prima[2] if da_prima else chi(d)
        if morte_avatar(e, d):
            out.append(('morti', k(d.get('causa')), autore, 1, 0, None))
        elif morte_compagno(e, d):
            out.append(('cadute', k(a), autore, 1, 0, None))
        elif not da_prima:
            out.append(('morti_altre', k(d.get('as')), autore, 1, 0, None))
    elif t == 'resurrezione':
        out.append(('resurrezioni', k(d.get('causa')), k(d.get('a')), 1, 0, None))
    elif t == 'incantesimo':
        c, inc = chi(d), k(d.get('inc'))
        pm = positivo(d.get('pm'))
        out.append(('incantesimi', inc, c, 1, pm, pm if 'pm' in d else None))
        out.append(('esiti_incantesimi', k(d.get('esito')), inc, 1, 0, None))
        for campo, metrica in (('reag', 'reagenti'), ('prestati', 'reagenti_prestati')):
            m = intero(d.get(campo))
            if m:
                for i, obj in enumerate(REAGENTI):
                    if m & (1 << i):
                        out.append((metrica, str(obj), c, 1, 0, None))
        if 'pm' in d and intero(d.get('pm')) is not None:
            out.append(('pm', inc, c, 1, pm, pm))
    elif t == 'lancio_negato':
        out.append(('lanci_negati', k(d.get('motivo')), k(d.get('inc')), 1, 0, None))
    elif t == 'scambio':
        return scambio(e, d, ctx, out)
    elif t == 'dialogo_fine':
        sec, dom = positivo(d.get('sec')), positivo(d.get('domande'))
        png = k(d.get('png'))
        out.append(('dialoghi', png, '', 1, sec, sec))
        if dom:
            out.append(('domande', png, '', dom, dom, dom))
    elif t == 'parola':
        out.append(('parole', k(d.get('png')), k(d.get('pos')), 1, 0, None))
    elif t == 'lettura':
        out.append(('letture', k(d.get('obj')), k(d.get('testo')), 1, 0, None))
    elif t == 'cibo':
        out.append(('pasti', k(d.get('obj')), k(d.get('a')), 1, 0, None))
    elif t == 'bevanda':
        out.append(('bevute', k(d.get('obj')), k(d.get('a')), 1, 0, None))
    elif t == 'pozione':
        out.append(('pozioni', k(d.get('col')), k(d.get('a')), 1, 0, None))
    elif t == 'veleno':
        out.append(('veleni' if d.get('on') in (1, True) else 'cure', k(d.get('causa')), k(d.get('a')), 1, 0, None))
    elif t == 'riposo':
        m = positivo(d.get('min'))
        out.append(('riposi', k(d.get('esito')), k(d.get('motivo')) if d.get('esito') != 'ok' else '', 1, m,
                    m if 'min' in d else None))
    elif t == 'locanda':
        out.append(('locande', k(d.get('png')), '', 1, 0, None))
    elif t == 'furto':
        q = positivo(d.get('qta')) or 1
        out.append(('furti', 'colto' if d.get('colto') in (1, True) else 'riuscito', k(d.get('obj')), 1, q, q))
    elif t == 'arresto':
        out.append(('arresti', 'resa' if d.get('resa') in (1, True) else 'resistenza', k(d.get('png')), 1, 0, None))
    elif t == 'guardie':
        q = positivo(d.get('qta'))
        out.append(('guardie', k(d.get('causa')), '', 1, q, q))
    elif t in ('porta', 'chiave', 'forziere', 'leva'):
        metrica = {'porta': 'porte', 'chiave': 'chiavi', 'forziere': 'forzieri', 'leva': 'leve'}[t]
        out.append((metrica, k(d.get('azione')), k(d.get('obj')), 1, 0, None))
    elif t == 'trappola':
        out.append(('trappole', k(d.get('tipo')), k(d.get('su')), 1, 0, None))
    elif t == 'veicolo':
        out.append(('veicoli', k(d.get('obj')), k(d.get('azione')), 1, 0, None))
    elif t == 'cavallo':
        out.append(('cavalli', k(d.get('azione')), k(d.get('a')), 1, 0, None))
    elif t == 'portale':
        p = [intero(d.get(c)) for c in ('px', 'py', 'pz')]
        out.append(('portali', k(d.get('tipo')), ','.join(str(v) for v in p) if None not in p else '', 1, 0, None))
    elif t == 'sfera':
        out.append(('sfere', k(d.get('q')), '', 1, 0, None))
    elif t == 'uso':
        return uso(d, ctx, out)
    elif t == 'karma':
        dk = intero(d.get('d')) or 0
        out.append(('karma', k(d.get('causa')), k(d.get('png')), 1, dk, dk))
    elif t == 'salvataggio':
        out.append(('salvataggi', 'auto' if d.get('auto') in (1, True) else 'manuale', k(d.get('slot')), 1, 0, None))
    elif t == 'caricamento':
        tipo = 'nuova' if d.get('nuova') in (1, True) else 'originale' if d.get('originale') in (1, True) \
            else 'primo' if d.get('primo') in (1, True) else 'slot' if 'slot' in d else 'ritorno'
        out.append(('caricamenti', tipo, k(d.get('slot')), 1, 0, None))
    elif t == 'trucco':
        out.append(('trucchi', k(d.get('cosa')), '1' if d.get('aiuto', 1) in (1, True) else '0', 1, 0, None))
    elif t == 'combattimento':
        out.append(('modo_combattimento', k(d.get('v')), '', 1, 0, None))
    elif t == 'comparsa':
        q = positivo(d.get('qta'))
        out.append(('comparse', k(d.get('obj')), e.get('_luogo_en') or '', 1, q, q))
    return None


def scambio(e, d, ctx, out):
    """Oro e oggetti che cambiano di mano in un dialogo, dalla parte della compagnia (verso()); acquisti e vendite
    appaiando il pagamento e la merce. L'oro conta solo con un PNG fuori dalla compagnia (e['_membri'], la compagnia di
    quel momento: Aggregati.membri_a()): Iolo che raccoglie o divide l'oro dei compagni non spende e non incassa nulla."""
    op, obj, png, a = d.get('op'), intero(d.get('obj')), k(d.get('png')), k(d.get('a'))
    qta = positivo(d.get('qta'))
    n = intero(e.get('n'))
    pn = intero(d.get('png'))
    v = verso(op, intero(d.get('a')), intero(d.get('da')), pn)
    notevole = None
    if obj == ORO:
        if pn is not None and pn in (e.get('_membri') or COMPAGNIA_DI_SERIE):
            return None              # l'oro resta nella compagnia
        # chi paga o riceve: 'a', o per un 'passato' al PNG chi lo da'
        chi_c = k(d.get('da')) if op == 'passato' and v < 0 else a
        if v < 0:
            out.append(('oro_speso', png, chi_c, 1, qta, qta))
            if ctx is not None:
                ctx.oro = (n, png, qta, e.get('reale'))
            notevole = ('pagamento', png, qta)
        elif v > 0:
            out.append(('oro_ricevuto', png, chi_c, 1, qta, qta))
            o = ctx.oggetto if ctx is not None else None
            if o and n is not None and o[0] is not None and 0 < n - o[0] <= VICINO and o[1] == png:
                out.append(('vendite', png, k(o[2]), 1, qta, qta))
                ctx.oggetto = None
    elif obj is not None:
        if v > 0:
            out.append(('oggetti_ricevuti', png, str(obj), 1, qta, qta))
            o = ctx.oro if ctx is not None else None
            if o and n is not None and o[0] is not None and 0 < n - o[0] <= VICINO and o[1] == png:
                out.append(('acquisti', png, str(obj), 1, o[2], o[2]))
                notevole = ('acquisto', png, o[2], obj, o[3])
                ctx.oro = None
        elif v < 0:
            out.append(('oggetti_dati', png, str(obj), 1, qta, qta))
            if ctx is not None:
                ctx.oggetto = (n, png, obj)
    return notevole


def uso(d, ctx, out):
    """Un uso curioso; le note che chiudono la canzone di Selganor danno «Pietre»."""
    cosa = k(d.get('cosa'))
    dettaglio = {'strumento': 'obj', 'nota': 'nota', 'campo_runa': 'runa', 'desiderio': 'ok'}.get(cosa)
    out.append(('usi', cosa, k(d.get(dettaglio)) if dettaglio else '', 1, 0, None))
    if ctx is None:
        return None
    if cosa == 'strumento':
        ctx.note, ctx.strumento = [], intero(d.get('obj'))
    elif cosa == 'nota':
        nota = intero(d.get('nota'))
        if nota is None:
            return None
        if ctx.strumento is None:
            ctx.strumento = intero(d.get('obj'))
        ctx.note = (ctx.note + [nota])[-len(CANZONE):]
        if tuple(ctx.note) == CANZONE:
            out.append(('usi', 'pietre', k(ctx.strumento), 1, 0, None))
            ctx.note = []
            return ('pietre',)
    return None


# ----- la somma in memoria --------------------------------------------------------------------------------------------
class Somme:
    """Le righe del cubo da scrivere: (partita, ambito, sessione, lettura, metrica, k1, k2) -> [n, somma, massimo, stima]."""

    def __init__(self):
        self.d = {}

    def aggiungi(self, e, righe, letture):
        p, ses = e['partita'], e['sessione']
        abb = e['abbandonato'] in (1, True)
        stima = 1 if e['stima'] else 0
        ambiti = (('partita', 0), ('sessione', ses)) if intero(ses) is not None else (('partita', 0),)
        for lettura in letture:
            if lettura == 'storia' and abb:
                continue
            for ambito, s in ambiti:
                for metrica, k1, k2, n, somma, massimo in righe:
                    if not n and not somma:
                        continue
                    chiave = (p, ambito, s, lettura, metrica, k1, k2)
                    v = self.d.get(chiave)
                    if v is None:
                        self.d[chiave] = [n, somma, massimo, stima]
                    else:
                        v[0] += n
                        v[1] += somma
                        if massimo is not None and (v[2] is None or massimo > v[2]):
                            v[2] = massimo
                        if stima:
                            v[3] = 1

    def scrivi(self, db, nuove=False):
        if not self.d:
            return
        sql = UPSERT if not nuove else UPSERT.split(' ON CONFLICT')[0]
        db.executemany(sql, [c + (v[0], v[1], v[2], v[3]) for c, v in self.d.items()])


# ----- battaglie (METRICHE.md §6) ------------------------------------------------------------------------------------------
def lato(d, campo_comp, campo_n, campo_obj):
    """(numero, obj, della compagnia) di un lato dell'evento, o None se non si sa chi e'."""
    n = intero(d.get(campo_n))
    if n is None:
        return None
    return n, intero(d.get(campo_obj)), d.get(campo_comp) in (1, True)


def ostilita(e):
    """(ostile, nemico, aggressore): se l'evento e' fra la compagnia e qualcuno fuori, quel qualcuno (numero, obj), e se
    e' lui ad agire contro la compagnia (un nemico che attacca, non solo uno colpito: un dardo che devia su una guardia
    ne fa un «nemico» della battaglia, ma non uno da vincere)."""
    t, d = e['tipo'], e['d']
    if t == 'stima_uccisione':
        return True, (('stima', e.get('id')), intero(d.get('as'))), False
    if t == 'incantesimo':
        autore = lato(d, 'compagnia', 'da', 'das')
        if autore and autore[2]:
            bers = lato(d, 'compagno', 'a', 'as')
            if bers and not bers[2] and 'compagno' in d:
                return True, bers[:2], False
            return False, None, False
        if autore and 'compagnia' in d:
            return True, autore[:2], True
        return False, None, False
    if t not in ('attacco', 'danno', 'uccisione') or d.get('oggetto') in (1, True):
        return False, None, False
    autore, bers = lato(d, 'compagnia', 'da', 'das'), lato(d, 'compagno', 'a', 'as')
    if not autore or not bers or 'compagnia' not in d or 'compagno' not in d or autore[2] == bers[2]:
        return False, None, False
    return True, (bers[:2] if autore[2] else autore[:2]), not autore[2]


class Battaglia:
    def __init__(self, e, stima, chiave):
        self.id, self.chiave, self.stima = None, chiave, stima
        self.partita, self.sessione = e['partita'], e['sessione']
        self.s, self.r = (None, None) if stima else (e['s'], e['ramo'])
        self.ramo = None
        self.n0 = self.n1 = e.get('n') if not stima else e.get('id')
        self.t0 = self.t1 = secondi(e['reale'])
        self.ms1 = e.get('ms')
        self.gm0 = self.gm1 = e.get('gm')
        self.x, self.y, self.z = e.get('x'), e.get('y'), e.get('z')
        self.reale0 = self.reale1 = e['reale']
        self.luogo = None
        self.nemici, self.morti, self.ostili = {}, set(), set()
        self.uccisi, self.pacifici = {}, {}
        self.danni_fatti = self.danni_subiti = self.cadute = 0
        self.avatar_morto = False
        self.membri = {}
        self.eventi = 0
        self.tutti_abbandonati = True
        self.cambiata = True
        self.esito = None

    def continua(self, e):
        """L'evento e' della stessa battaglia (stessa chiave gia' controllata): pausa, livello, distanza."""
        if not self.stima and self.ms1 is not None and e.get('ms') is not None:
            dt = (e['ms'] - self.ms1) / 1000.0
        else:
            t = secondi(e['reale'])
            dt = (t - self.t1) if t is not None and self.t1 is not None else 0
        if abs(dt) > PAUSA:
            return False
        if None not in (self.x, self.y, self.z) and None not in (e.get('x'), e.get('y'), e.get('z')):
            if e['z'] != self.z or math.hypot(e['x'] - self.x, e['y'] - self.y) > RAGGIO:
                return False
        return True

    def membro(self, c):
        return self.membri.setdefault(c, {'colpi': 0, 'a_segno': 0, 'danni': 0, 'uccisioni': 0})

    def aggiungi(self, e, nemico, aggressore=False):
        d, t = e['d'], e['tipo']
        self.eventi += 1
        self.cambiata = True
        n = e.get('n') if not self.stima else e.get('id')
        if n is not None:
            self.n0 = n if self.n0 is None else min(self.n0, n)
            self.n1 = n if self.n1 is None else max(self.n1, n)
        tt = secondi(e['reale'])
        if tt is not None:
            if self.t1 is None or tt >= self.t1:
                self.t1, self.reale1 = tt, e['reale']
            if self.t0 is None or tt < self.t0:
                self.t0, self.reale0 = tt, e['reale']
        if e.get('ms') is not None and (self.ms1 is None or e['ms'] > self.ms1):
            self.ms1 = e['ms']
        if e.get('gm') is not None:
            self.gm0 = e['gm'] if self.gm0 is None else min(self.gm0, e['gm'])
            self.gm1 = e['gm'] if self.gm1 is None else max(self.gm1, e['gm'])
        if e['abbandonato'] not in (1, True):
            self.tutti_abbandonati = False
        if nemico is not None and nemico[0] is not None:
            self.nemici.setdefault(nemico[0], nemico[1])
            if aggressore:
                self.ostili.add(nemico[0])
        c = chi(d)
        if t == 'attacco' and della_compagnia(c) and d.get('oggetto') not in (1, True):
            m = self.membro(c)
            m['colpi'] += 1
            if d.get('esito') == 'colpito':
                m['a_segno'] += 1
        elif t == 'danno':
            dan = positivo(d.get('dan'))
            if d.get('compagno') in (1, True):
                self.danni_subiti += dan
            elif della_compagnia(c):
                self.danni_fatti += dan
                self.membro(c)['danni'] += dan
        elif t == 'uccisione':
            if d.get('compagno') not in (1, True):
                a = intero(d.get('a'))
                if a is not None:
                    self.morti.add(a)
                if della_compagnia(c):
                    sp = k(d.get('as'))
                    self.uccisi[sp] = self.uccisi.get(sp, 0) + 1
                    self.membro(c)['uccisioni'] += 1
                    if senza_esperienza(d) and a not in self.ostili:
                        self.pacifici[sp] = self.pacifici.get(sp, 0) + 1
                        self.membro(c)['pacifici'] = self.membro(c).get('pacifici', 0) + 1
        elif t == 'stima_uccisione':
            sp = k(d.get('as'))
            self.uccisi[sp] = self.uccisi.get(sp, 0) + 1
            self.morti.add(('stima', e.get('id')))
            self.membro(c)['uccisioni'] += 1
        elif t == 'morte':
            if morte_avatar(e, d):
                self.cadute += 1
                self.avatar_morto = True
            elif morte_compagno(e, d):
                self.cadute += 1
            else:
                a = intero(d.get('a'))
                if a is not None:
                    self.morti.add(a)

    def calcola_esito(self):
        if self.avatar_morto:
            return 'sconfitta'
        if self.stima:
            return 'vittoria' if self.uccisi else None
        # onda 3 (campo.md 12): nessuno ha attaccato la compagnia, e tutti quelli che ha ucciso non erano nemici
        if not self.ostili and self.pacifici and self.pacifici == self.uccisi:
            return 'aggressione'
        # i nemici da vincere sono quelli che hanno attaccato la compagnia; se nessuno l'ha fatto (la compagnia ha
        # attaccato qualcuno che non reagisce), quelli colpiti dalla compagnia
        da_vincere = self.ostili or set(self.nemici)
        if da_vincere and not (da_vincere - self.morti):
            return 'vittoria'
        return 'ritirata'

    def nemici_per_specie(self):
        out = {}
        for obj in self.nemici.values():
            sp = k(obj)
            out[sp] = out.get(sp, 0) + 1
        return out

    def secondi(self):
        return int(self.t1 - self.t0) if self.t0 is not None and self.t1 is not None and self.t1 >= self.t0 else 0

    def valori(self):
        dett = {'secondi': self.secondi(),
                'minuti': (self.gm1 - self.gm0) if self.gm0 is not None and self.gm1 is not None else None,
                'membri': self.membri, 'avatar_morto': self.avatar_morto}
        if self.pacifici:
            dett['pacifici'] = self.pacifici
        return (self.partita, self.sessione, self.ramo, 1 if self.tutti_abbandonati else 0, self.reale0, self.reale1,
                self.gm0, self.gm1, self.x, self.y, self.z, self.luogo,
                json.dumps(self.nemici_per_specie(), sort_keys=True), json.dumps(self.uccisi, sort_keys=True),
                self.danni_fatti, self.danni_subiti, self.cadute, self.esito, 1 if self.stima else 0, self.s, self.r,
                self.n0, self.n1, self.eventi, json.dumps(dett, sort_keys=True, ensure_ascii=False))


COLONNE_BATTAGLIA = ('partita', 'sessione', 'ramo', 'abbandonata', 'reale_inizio', 'reale_fine', 'gm_inizio', 'gm_fine',
                     'x', 'y', 'z', 'luogo', 'nemici', 'uccisi', 'danni_fatti', 'danni_subiti', 'cadute', 'esito', 'stima',
                     's', 'r', 'n_primo', 'n_ultimo', 'eventi', 'dettaglio')


# ----- l'aggregatore -------------------------------------------------------------------------------------------------------
class Passo:
    """Lo stato di un passo di elaborazione (incrementale o ricalcolo): le somme del cubo, le battaglie aperte, i
    contesti per sessione del motore, le serie dei record, le sessioni toccate (per i record che vengono dal cubo)."""

    def __init__(self, contesti, aperte, serie, silenzioso=False, sempre=True):
        self.somme = Somme()
        self.contesti = contesti
        self.aperte = aperte
        self.serie = serie
        self.toccate = {}            # (partita, sessione) -> {metrica: ultimo evento}
        self.partite = {}            # partita -> {metrica: ultimo evento}
        self.silenzioso = silenzioso
        self.sempre = sempre


class Aggregati:
    def __init__(self, cr):
        self.cr = cr
        self.db = cr.db
        migra(self.db)
        self.dati = os.path.join(cr.sito, 'dati') if getattr(cr, 'sito', None) else None
        self.esperienza, self.esperienza_letta = {}, (None, 0)
        self.luoghi = {}
        self.ultimo_errore = None
        self.errori_di_fila = 0      # giri di fila falliti con lo stesso errore (giro(), isola_avvelenato())
        self.illeggibili = {}        # partita -> (firma dei file dell'archivio, quando) : rifacimento non riuscito
        self.detti = set()           # gli archivi illeggibili gia' detti (una volta per file e per errore)
        self.riuso = None            # (stima, s, r, n_primo) -> id delle battaglie di un rifacimento 'tutto'
        self.dimentica()

    def dimentica(self):
        """Dopo un rollback: tutto cio' che e' in memoria si rilegge dal database."""
        self.contesti = {}           # s -> Contesto (passo incrementale)
        self.aperte = {}             # chiave -> Battaglia aperta
        self.serie = {}              # partita -> stato dei record a serie (aggregati 'serie:P')
        self.serie_cambiate = set()
        self.migliori = {}           # (ambito, partita, sessione, record) -> valore
        self.vista, self.vista_di = None, None
        self.carriera_cache, self.carriera_letta = {}, 0
        self.aiuti_cache = {}
        self.parziale_cache = (None, 0, None)
        self.attivi = {}             # sessione del motore -> il registro l'ha mandata (registro_attivo())
        self.spento_letto = (-1, False)      # (firma del file 'interruttore', spento?): interruttore_spento()
        self.battaglie_lette = False
        self.compagnie = {}          # sessione del motore -> [[istante, [membri]], ...] (aggregati 'compagnia:S')

    # ----- la tabella interna -----------------------------------------------------------------------------------------
    def leggi(self, chiave, default):
        """Il valore (JSON) di una chiave della tabella interna; default se manca, non si legge o e' di un altro tipo."""
        r = self.db.execute('SELECT valore FROM aggregati WHERE chiave=?', (chiave,)).fetchone()
        try:
            v = json.loads(r[0]) if r and isinstance(r[0], str) else default
        except ValueError:
            return default
        return v if default is None or isinstance(v, type(default)) else default

    def scrivi(self, chiave, valore):
        self.db.execute('INSERT OR REPLACE INTO aggregati (chiave, valore) VALUES (?,?)',
                        (chiave, json.dumps(valore, separators=(',', ':'))))

    def di(self, messaggio):
        print('cronista: aggregati: %s' % messaggio, file=sys.stderr)

    # ----- il giro ------------------------------------------------------------------------------------------------------
    def giro(self, ultimo=False):
        """Un passo (vedi l'intestazione), nella sua transazione. Restituisce quanti eventi ha sommato."""
        db = self.db
        if db.in_transaction:
            db.commit()
        try:
            db.execute('BEGIN')
            n = self.passo(ultimo)
            db.commit()
            self.ultimo_errore, self.errori_di_fila = None, 0
            return n
        except Exception as e:
            db.rollback()
            self.dimentica()
            motivo = '%s: %s' % (type(e).__name__, e)
            if 'locked' in str(e) or 'busy' in str(e):
                self.di('cronaca occupata, si riprova al prossimo giro')
                return 0
            if motivo != self.ultimo_errore:     # lo stesso errore a ogni giro si dice una volta
                traceback.print_exc()
                self.di('errore (%s): si riprova al prossimo giro' % motivo)
                self.errori_di_fila = 0
            self.ultimo_errore = motivo
            self.errori_di_fila += 1
            # lo stesso passo fallisce giro dopo giro: un evento che non si lascia sommare (un file rovinato) fermerebbe per
            # sempre cubo, battaglie e conteggi. Lo si cerca e lo si mette da parte (rilievo 14 dell'audit del 15/12/2026)
            if self.errori_di_fila == ERRORI_PRIMA_DI_ISOLARE:
                self.isola_avvelenato()
            return 0

    def scartati(self):
        """Gli id di 'telemetria' degli eventi messi da parte (isola_avvelenato()): il passo e i ricalcoli li saltano."""
        return {x for x in self.leggi('scartati', []) if intero(x) is not None}

    def isola_avvelenato(self):
        """Il passo fallisce sempre allo stesso modo: si cerca, per bisezione sugli eventi del passo (ogni prova in un
        SAVEPOINT disfatto subito), il primo evento senza il quale il passo va, e lo si mette fra gli 'scartati' della
        tabella interna (con il motivo nel registro del cronista). Se il passo con i soli eventi non fallisce (l'errore e'
        altrove) non si scarta niente. Restituisce l'id scartato, o None."""
        db = self.db
        if db.in_transaction:
            db.commit()
        scartato = None
        try:
            db.execute('BEGIN')
            hw = intero(self.leggi('hw', 0)) or 0
            via = self.scartati()
            righe = [r for r in db.execute('SELECT %s FROM telemetria WHERE id>? ORDER BY id LIMIT ?'
                                           % ', '.join(COLONNE), (hw, MAX_EVENTI)).fetchall() if r[0] not in via]

            def prova(k):
                db.execute('SAVEPOINT avvelenato')
                try:
                    if not self.battaglie_lette:
                        self.riprendi_aperte()
                    passo = Passo(self.contesti, self.aperte, self.serie, silenzioso=True)
                    eventi = []
                    for r in righe[:k]:
                        e = dict(zip(COLONNE, r))
                        if e['partita'] is None:
                            continue
                        e['d'] = registro.carica(e['dati'], {})
                        eventi.append(e)
                    self.elabora(passo, eventi, lambda _e: LETTURE)
                    self.concludi(passo)
                    return True
                except Exception as e:
                    if 'locked' in str(e) or 'busy' in str(e):
                        raise
                    return False
                finally:
                    db.execute('ROLLBACK TO avvelenato')
                    db.execute('RELEASE avvelenato')
                    self.dimentica()
            if righe and not prova(len(righe)):
                lo, hi = 1, len(righe)       # il prefisso piu' corto che fallisce: fallisce con hi, va con lo - 1
                while lo < hi:
                    m = (lo + hi) // 2
                    if prova(m):
                        lo = m + 1
                    else:
                        hi = m
                scartato = righe[hi - 1][0]
                self.scrivi('scartati', sorted(via | {scartato})[-MAX_SCARTATI_AGG:])
            db.commit()
        except Exception:
            db.rollback()
            self.dimentica()
            traceback.print_exc()
            return None
        if scartato is not None:
            self.di('l\'evento %d del registro non si lascia sommare (%s): messo da parte, il passo continua senza'
                    % (scartato, self.ultimo_errore))
            self.ultimo_errore, self.errori_di_fila = None, 0
        else:
            self.di('l\'errore non viene da un evento solo: nessun evento messo da parte')
        return scartato

    def passo(self, ultimo):
        db = self.db
        hw = intero(self.leggi('hw', 0)) or 0
        if self.leggi('versione', None) != VERSIONE:
            self.ricalcola_tutto(transazione=False)
            return 0
        if not self.battaglie_lette:
            self.riprendi_aperte()
        righe = db.execute('SELECT %s FROM telemetria WHERE id>? ORDER BY id LIMIT ?' % ', '.join(COLONNE),
                           (hw, MAX_EVENTI)).fetchall()
        M = righe[-1][0] if righe else hw
        sporche = self.leggi('sporche', {})
        rifatte, restano = self.rifai_sporche(sporche, M)
        passo = Passo(self.contesti, self.aperte, self.serie)
        eventi = []
        via = self.scartati() if righe else set()
        for r in righe:
            e = dict(zip(COLONNE, r))
            if e['partita'] is None or rifatte.get(e['partita']) == 'tutto' or e['id'] in via:
                continue
            e['d'] = registro.carica(e['dati'], {})
            eventi.append(e)
        # gli eventi di una partita rifatta fino a M sono gia' nella sua storia (rifatta 'storia') o in tutto (saltati
        # qui sopra); quelli di una partita che non si e' potuta rifare (archivio illeggibile) entrano come sempre
        self.elabora(passo, eventi, lambda e: ('vissuto',) if e['partita'] in rifatte else LETTURE)
        # una battaglia si chiude per il tempo che passa solo se non ci sono altri eventi da leggere: con la coda del
        # registro arretrata, o la tabella oltre MAX_EVENTI, i suoi eventi seguenti possono essere ancora da sommare, e
        # la battaglia a cavallo di due giri si spezzerebbe (rilievo 7 dell'audit del 15/12/2026). Gli eventi di una
        # battaglia nuova la separano comunque da quella prima (Battaglia.continua())
        arretrato = len(righe) >= MAX_EVENTI or getattr(getattr(self.cr, 'registro', None), 'arretrato', False)
        if ultimo or not arretrato:
            self.chiudi_scadute(passo, time.time(), tutte=ultimo)
        self.concludi(passo)
        if M != hw:
            self.scrivi('hw', M)
        if sporche != restano:
            self.scrivi('sporche', restano)
        return len(eventi)

    def rifai_sporche(self, sporche, fino):
        """Le partite segnate da rifare (registro.sporca()), fino all'evento 'fino': ({partita: tipo} rifatte, {chiave:
        tipo} da lasciare in 'sporche'). Una partita che non si rifa' (un file dell'archivio illeggibile, o un errore)
        resta com'era e resta segnata: si riprova quando l'archivio cambia o dopo RIPROVA_ARCHIVIO secondi, e intanto i
        suoi eventi nuovi entrano nel cubo come quelli delle altre. Ogni partita in un SAVEPOINT: un errore non ferma le
        altre ne' il passo."""
        db = self.db
        rifatte, restano, da_fare = {}, {}, []
        for p, tipo in sorted(sporche.items(), key=lambda x: str(x[0])):
            pid = intero(int(p)) if cifre(str(p).lstrip('-')) else None
            if pid is None:
                continue
            if self.rinvia(pid):
                restano[p] = tipo
            else:
                da_fare.append((p, pid, tipo))
        # le battaglie delle partite da rifare tutte: i loro id passano alle battaglie rifatte (METRICHE.md §6)
        self.riuso = self.battaglie_da_riusare([pid for _p, pid, tipo in da_fare if tipo != 'storia'])
        try:
            for p, pid, tipo in da_fare:
                db.execute('SAVEPOINT rifai_partita')
                try:
                    ok = self.ricalcola_partita(pid, tipo, fino=fino)
                    db.execute('RELEASE rifai_partita')
                except Exception as e:
                    db.execute('ROLLBACK TO rifai_partita')
                    db.execute('RELEASE rifai_partita')
                    if 'locked' in str(e) or 'busy' in str(e):
                        raise
                    motivo = 'partita %d: %s: %s' % (pid, type(e).__name__, e)
                    if motivo not in self.detti:
                        self.detti.add(motivo)
                        traceback.print_exc()
                        self.di('la partita %d non si rifa\' per ora (%s): resta com\'era, si riprova' % (pid, motivo))
                    # la memoria (battaglie aperte, serie, migliori) torna quella del database
                    self.dimentica()
                    self.riprendi_aperte()
                    ok = False
                if ok:
                    rifatte[pid] = tipo
                    self.illeggibili.pop(pid, None)
                else:
                    restano[p] = tipo
                    self.illeggibili[pid] = (self.firma_archivio(pid), time.monotonic())
        finally:
            self.riuso = None
        return rifatte, restano

    def rinvia(self, pid):
        """La partita non si e' potuta rifare poco fa e il suo archivio non e' cambiato: si aspetta."""
        x = self.illeggibili.get(pid)
        if x is None or time.monotonic() - x[1] >= RIPROVA_ARCHIVIO:
            return False
        return self.firma_archivio(pid) == x[0]

    def firma_archivio(self, pid):
        """I file dell'archivio della partita con dimensione e ora di modifica (None se mancano)."""
        out = []
        cartella = os.path.join(self.cr.privato, registro.ARCHIVIO)
        for aid, nome in self.db.execute('SELECT id, file FROM archivi_telemetria WHERE partita=? ORDER BY id', (pid,)):
            try:
                st = os.stat(os.path.join(cartella, str(nome)))
                out.append((aid, nome, st.st_size, st.st_mtime_ns))
            except (OSError, ValueError):
                out.append((aid, nome, None, None))
        return tuple(out)

    def battaglie_da_riusare(self, partite):
        """(stima, s, r, n_primo) -> id delle battaglie delle partite che si rifanno tutte."""
        pool = {}
        for pid in partite:
            for bid, stima, s, r, n0 in self.db.execute('SELECT id, stima, s, r, n_primo FROM battaglie WHERE partita=? '
                                                        'ORDER BY id', (pid,)):
                pool.setdefault((1 if stima else 0, s, intero(r), intero(n0)), bid)
        return pool

    # ----- l'elaborazione degli eventi ----------------------------------------------------------------------------------
    def contesto(self, passo, e):
        s = e.get('s')
        if s is None:
            return None
        c = passo.contesti.get(s)
        if c is None:
            c = passo.contesti[s] = Contesto()
            if passo is not None and not passo.silenzioso and e.get('n') is not None:
                self.innesca(c, s, e['n'])
            if len(passo.contesti) > 200:
                for vecchia in list(passo.contesti)[:100]:
                    del passo.contesti[vecchia]
        return c

    def innesca(self, c, s, n):
        """Un contesto nuovo nel passo incrementale (il cronista e' ripartito): gli eventi della sessione del motore subito
        prima, che il passo di prima aveva gia' visto."""
        prima = self.db.execute("SELECT n, tipo, dati, reale FROM telemetria WHERE s=? AND n<? AND n>=? AND tipo IN "
                                "('uccisione', 'scambio', 'uso') ORDER BY n", (s, n, n - 60)).fetchall()
        for nn, tipo, dati, reale in prima:
            e = {'tipo': tipo, 'd': registro.carica(dati, {}), 'n': nn, 's': s, 'reale': reale}
            if tipo == 'scambio':
                e['_membri'] = self.membri_a(e)
            contributi(e, c, [])

    def prepara(self, e):
        """Cio' che un evento chiede al cronista prima di entrare nel cubo: il luogo dell'uovo di una comparsa, la
        compagnia del momento di uno scambio."""
        if e['tipo'] == 'comparsa':
            e['_luogo_en'] = self.luogo_en(e['d'])
        elif e['tipo'] == 'scambio':
            e['_membri'] = self.membri_a(e)

    def elabora(self, passo, eventi, letture_di):
        """Gli eventi (gia' con 'd') nel cubo, nelle battaglie e nei record."""
        out = []
        for e in eventi:
            ctx = self.contesto(passo, e)
            out.clear()
            self.prepara(e)
            notevole = contributi(e, ctx, out)
            ses = intero(e['sessione'])
            nuova_lettura = e['tipo'] == 'lettura' and ses is not None and out and out[-1][0] == 'letture' \
                and self.lettura_nuova(passo, e['partita'], ses, out[-1][1], out[-1][2])
            passo.somme.aggiungi(e, out, letture_di(e))
            # i record che vengono dal cubo (primati_sessione(), primati_partita()) prendono il luogo e il momento
            # dall'ultimo evento che ne ha fatto crescere il valore
            for metrica, k1, k2, *_ in out:
                chiave = None
                if metrica == 'incantesimi' and della_compagnia(k2):
                    chiave = 'incantesimi'
                elif metrica == 'usi' and k1 == 'pesce':
                    chiave = 'usi'
                elif metrica == 'letture' and nuova_lettura:
                    chiave = 'letture'
                elif metrica == 'oro_speso':
                    per_png = passo.partite.setdefault(e['partita'], {})
                    per_png.pop(k1, None)
                    per_png[k1] = e          # in fondo: l'ordine e' quello dell'ultimo pagamento
                if chiave and ses is not None:
                    t = passo.toccate.pop((e['partita'], ses), None) or {}
                    t[chiave] = e
                    passo.toccate[(e['partita'], ses)] = t
            if di_combattimento(e):
                self.battaglia(passo, e)
            elif e['tipo'] == 'caricamento' and e.get('s') is not None:
                for chiave in [c for c, b in passo.aperte.items() if not b.stima and b.s == e['s']
                               and b.partita == e['partita']]:
                    self.chiudi(passo, passo.aperte.pop(chiave))
            self.primati(passo, e, notevole, ctx)

    def lettura_nuova(self, passo, partita, ses, k1, k2):
        """Il testo (k1, k2) non e' ancora stato letto nella sessione (bibliotecario conta i testi diversi)."""
        chiave = (partita, 'sessione', ses, 'vissuto', 'letture', k1, k2)
        if chiave in passo.somme.d:
            return False
        return self.db.execute("SELECT 1 FROM conteggi WHERE partita=? AND ambito='sessione' AND sessione=? AND "
                               "lettura='vissuto' AND metrica='letture' AND k1=? AND k2=?",
                               (partita, ses, k1, k2)).fetchone() is None

    # ----- la compagnia del momento (METRICHE.md §3.3) --------------------------------------------------------------------
    def compagnia_di(self, s):
        """I cambi della compagnia visti negli stati della sessione del motore s: [[istante, [membri]], ...]."""
        v = self.compagnie.get(s)
        if v is None:
            v = [x for x in self.leggi('compagnia:%s' % s, []) if isinstance(x, list) and len(x) == 2
                 and isinstance(x[0], str) and isinstance(x[1], list)]
            if len(self.compagnie) > 500:
                self.compagnie = {}
            self.compagnie[s] = v
        return v

    def membri_a(self, e):
        """La compagnia al momento dell'evento: quella dell'ultimo cambio visto in uno stato della sua sessione del
        motore prima del suo istante (strettamente: lo stato dello stesso secondo puo' essere arrivato dopo
        l'evento), o COMPAGNIA_DI_SERIE se non se ne e' visto nessuno. Dipende solo da cio' che e' scritto: il passo
        incrementale e i rifacimenti decidono allo stesso modo."""
        s, t = e.get('s'), e.get('reale')
        if not isinstance(s, str) or not isinstance(t, str):
            return COMPAGNIA_DI_SERIE
        membri = None
        for istante, m in self.compagnia_di(s):
            if istante < t:
                membri = m
            else:
                break
        return frozenset(x for x in membri if isinstance(x, int)) if membri else COMPAGNIA_DI_SERIE

    # ----- battaglie -------------------------------------------------------------------------------------------------------
    def battaglia(self, passo, e):
        ostile, nemico, aggressore = ostilita(e)
        stima = bool(e['stima'])
        chiave = ('stime', e['partita']) if stima else (e['partita'], e['s'], e['ramo'])
        b = passo.aperte.get(chiave)
        if b is not None and not b.continua(e):
            self.chiudi(passo, passo.aperte.pop(chiave))
            b = None
        if b is None:
            if not ostile:
                return
            b = passo.aperte[chiave] = Battaglia(e, stima, chiave)
            if None not in (b.x, b.y, b.z):
                b.luogo = self.luogo(b.x, b.y, b.z)
            if not stima and e.get('n') is not None:
                r = self.db.execute('SELECT id FROM rami WHERE partita=? AND s=? AND r=? AND (n_primo IS NULL OR '
                                    'n_primo<=?) ORDER BY COALESCE(n_primo, -1) DESC, id DESC LIMIT 1',
                                    (e['partita'], e['s'], e['ramo'], e['n'])).fetchone()
                b.ramo = str(r[0]) if r else None
        b.aggiungi(e, nemico, aggressore)

    def scrivi_battaglia(self, b):
        valori = b.valori()
        if b.id is None:
            # in un rifacimento la battaglia riprende l'id che aveva (stessa sessione del motore, ramo e primo evento):
            # i record e il sito che la nominano continuano a trovarla
            vecchio = self.riuso.pop((1 if b.stima else 0, b.s, intero(b.r), intero(b.n0)), None) if self.riuso else None
            if vecchio is not None:
                self.db.execute('DELETE FROM battaglie WHERE id=?', (vecchio,))   # la riga di un'altra partita rifatta
                self.db.execute('INSERT INTO battaglie (id, %s) VALUES (?, %s)' % (
                    ', '.join(COLONNE_BATTAGLIA), ','.join('?' * len(COLONNE_BATTAGLIA))), (vecchio,) + valori)
                b.id = vecchio
            else:
                b.id = self.db.execute('INSERT INTO battaglie (%s) VALUES (%s)' % (
                    ', '.join(COLONNE_BATTAGLIA), ','.join('?' * len(COLONNE_BATTAGLIA))), valori).lastrowid
        else:
            self.db.execute('UPDATE battaglie SET %s WHERE id=?' % ', '.join('%s=?' % c for c in COLONNE_BATTAGLIA),
                            valori + (b.id,))
        b.cambiata = False

    def chiudi(self, passo, b):
        b.esito = b.calcola_esito()
        b.cambiata = True
        self.scrivi_battaglia(b)
        self.primati_battaglia(passo, b)

    def chiudi_scadute(self, passo, ora, tutte=False):
        for chiave, b in list(passo.aperte.items()):
            if tutte or b.t1 is None or not -5 <= ora - b.t1 <= PAUSA:
                self.chiudi(passo, passo.aperte.pop(chiave))

    def riprendi_aperte(self):
        """All'avvio: le battaglie rimaste aperte (esito NULL) si ricostruiscono dai loro eventi; quelle stimate, o i cui
        eventi non ci sono piu', si chiudono con quello che dicono."""
        self.battaglie_lette = True
        passo = Passo(self.contesti, self.aperte, self.serie, silenzioso=True)
        for bid, partita, s, r, n0, n1, stima in self.db.execute(
                'SELECT id, partita, s, r, n_primo, n_ultimo, stima FROM battaglie WHERE esito IS NULL').fetchall():
            eventi = []
            if not stima and s is not None and n0 is not None and n1 is not None:
                eventi = [dict(zip(COLONNE, x)) for x in self.db.execute(
                    'SELECT %s FROM telemetria WHERE s=? AND ramo=? AND n BETWEEN ? AND ? AND partita=? ORDER BY n'
                    % ', '.join(COLONNE), (s, r, n0, n1, partita))]
            b = None
            for e in eventi:
                e['d'] = registro.carica(e['dati'], {})
                if not di_combattimento(e):
                    continue
                ostile, nemico, aggressore = ostilita(e)
                if b is None:
                    b = Battaglia(e, False, (partita, s, r))
                b.aggiungi(e, nemico, aggressore)
            if b is None:
                uccisi, dett = self.db.execute('SELECT uccisi, dettaglio FROM battaglie WHERE id=?', (bid,)).fetchone()
                esito = 'sconfitta' if registro.carica(dett, {}).get('avatar_morto') else \
                    'vittoria' if registro.carica(uccisi, {}) else 'ritirata'
                self.db.execute('UPDATE battaglie SET esito=? WHERE id=?', (esito, bid))
                continue
            vecchia = self.db.execute('SELECT ramo, luogo, x, y, z FROM battaglie WHERE id=?', (bid,)).fetchone()
            b.id, b.ramo, b.luogo = bid, vecchia[0], vecchia[1]
            b.x, b.y, b.z = vecchia[2], vecchia[3], vecchia[4]
            b.cambiata = False
            self.aperte[b.chiave] = b
        del passo

    # ----- record ------------------------------------------------------------------------------------------------------------
    def valore(self, ambito, partita, sessione, nome):
        chiave = (ambito, partita, sessione, nome)
        if chiave not in self.migliori:
            r = self.db.execute('SELECT valore FROM record WHERE ambito=? AND partita=? AND sessione=? AND record=?',
                                chiave).fetchone()
            self.migliori[chiave] = r[0] if r else None
        return self.migliori[chiave]

    def con_aiuti(self, partita, reale=None):
        """La partita era «con aiuti» all'istante reale (D6a): l'impronta ha 'aiuti' e il primo istante visto non e' dopo."""
        if partita is None:
            return False
        if partita == self.cr.partita and self.cr.impronta is not None:
            imp = self.cr.impronta           # la corrente si rilegge sempre: il segno puo' comparire adesso
        elif partita in self.aiuti_cache:
            imp = self.aiuti_cache[partita]
        else:
            r = self.db.execute('SELECT impronta FROM partite WHERE id=?', (partita,)).fetchone()
            imp = self.aiuti_cache[partita] = registro.carica(r[0], {}) if r else {}
        if not imp.get('aiuti'):
            return False
        istanti = sorted(x for x in imp.get('aiuti_reale') or [] if isinstance(x, str))
        return reale is None or not istanti or istanti[0] <= reale

    def segna(self, passo, nome, valore, e, dettaglio=None):
        """Un valore del record 'nome' raggiunto con l'evento e (o la battaglia, o lo stato: un dizionario con partita,
        sessione, x, y, z, gm, reale): entra nelle righe della sessione, della partita e di sempre dove le batte."""
        partita = e.get('partita')
        if valore is None or partita is None:
            return
        r = telemetria.RECORD[nome]
        sessione = intero(e.get('sessione'))
        reale = e.get('reale') or telemetria.adesso()
        righe = []
        if r.get('sessione') and sessione:
            righe.append(('sessione', partita, sessione))
        righe.append(('partita', partita, 0))
        if passo.sempre and not self.con_aiuti(partita, reale):
            righe.append(('sempre', 0, 0))
        righe = [x for x in righe if telemetria.meglio(nome, valore, self.valore(x[0], x[1], x[2], nome))]
        if not righe:
            return
        # il dettaglio (e il luogo, che costa) solo se una riga si scrive davvero
        d = dict(dettaglio or {})
        x, y, z = e.get('x'), e.get('y'), e.get('z')
        if 'luogo' not in d and None not in (x, y, z):
            l = self.luogo(x, y, z)
            if l:
                d['luogo'] = l
        if sessione:
            d['sessione'] = sessione
        if e.get('stima'):
            d['stima'] = 1
        gioco = gioco_da_minuti(e['gm']) if intero(e.get('gm')) is not None and e['gm'] >= 0 else None
        for ambito, p, s in righe:
            dd = d
            if ambito == 'sempre':
                dd = dict(d, partita=partita, sessione=sessione or 0, avatar=self.avatar_di(partita))
            self.db.execute('INSERT OR REPLACE INTO record (ambito, partita, sessione, record, valore, dettaglio, reale, '
                            'gioco, x, y, z) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                            (ambito, p, s, nome, valore, dettaglio_json(dd), reale, gioco, x, y, z))
            self.migliori[(ambito, p, s, nome)] = valore

    def luogo(self, x, y, z):
        """Il nome del luogo della cui zona e' il punto (telemetria.luogo(), la regola del diario), con una memoria per
        blocchi di 4x4 caselle: il diario lo chiede a ogni record e a ogni battaglia."""
        chiave = (x // 4, y // 4, z) if all(isinstance(v, int) for v in (x, y, z)) else None
        if chiave is not None and chiave in self.luoghi:
            return self.luoghi[chiave]
        try:
            l = self.cr.tel.luogo({'x': x, 'y': y, 'z': z})
        except (KeyError, TypeError):
            l = None
        if chiave is not None:
            if len(self.luoghi) > 5000:
                self.luoghi = {}
            self.luoghi[chiave] = l
        return l

    def avatar_di(self, partita):
        if partita == self.cr.partita and self.cr.avatar:
            return self.cr.avatar
        r = self.db.execute('SELECT avatar FROM partite WHERE id=?', (partita,)).fetchone()
        return r[0] if r else None

    def serie_di(self, passo, partita):
        s = passo.serie.get(partita)
        if s is None:
            s = passo.serie[partita] = self.leggi('serie:%d' % partita, {}) if not passo.silenzioso else {}
            for chiave in ('mano', 'banchetto'):
                if not isinstance(s.get(chiave), dict):
                    s[chiave] = {}
            if intero(s.get('tocco')) is None:
                s['tocco'] = 0
        if not passo.silenzioso:
            self.serie_cambiate.add(partita)
        return s

    def primati(self, passo, e, notevole, ctx):
        """I record che si misurano evento per evento (METRICHE.md §7)."""
        t, d, p = e['tipo'], e['d'], e['partita']
        if t == 'attacco' and d.get('oggetto') not in (1, True):
            c = chi(d)
            if not della_compagnia(c):
                return
            serie = self.serie_di(passo, p)
            if d.get('esito') == 'colpito':
                de = positivo(d.get('de'))
                if de and d.get('d255') not in (1, True):
                    self.segna(passo, 'colpo_forte', de, e, {'chi': c, 'arma': intero(d.get('arma')),
                                                            'contro': intero(d.get('as'))})
                serie['mano'][c] = serie['mano'].get(c, 0) + 1
                self.segna(passo, 'mano_ferma', serie['mano'][c], e, {'chi': c})
            else:
                serie['mano'][c] = 0
        elif t in ('uccisione', 'stima_uccisione') and d.get('compagno') not in (1, True):
            c = chi(d)
            if not della_compagnia(c):
                return
            sp = intero(d.get('as'))
            esp = self.esperienza_di(sp, d)
            if esp:
                dett = {'specie': sp, 'chi': c}
                for campo in ('arma', 'inc'):
                    if intero(d.get(campo)) is not None:
                        dett[campo] = d[campo]
                self.segna(passo, 'nemico_temibile', esp, e, dett)
                if intero(d.get('arma')) == SPADA_DI_VETRO:
                    self.segna(passo, 'spada_di_vetro', esp, e, {'specie': sp, 'chi': c})
        elif t == 'incantesimo':
            inc, c = intero(d.get('inc')), chi(d)
            if inc in OTTAVO_CERCHIO and della_compagnia(c) and intero(e.get('gm')) is not None and e['gm'] >= AVVIO:
                self.segna(passo, 'cerchio_alto', e['gm'] - AVVIO, e, {'inc': inc, 'chi': c})
        elif t == 'scambio' and notevole:
            png = int(notevole[1]) if cifre(notevole[1]) else None
            if notevole[0] == 'pagamento':
                self.segna(passo, 'grande_acquisto', notevole[2], e, {'png': png})
            elif notevole[0] == 'acquisto':
                # il pagamento era gia' segnato: se e' un record, la riga dice anche che cosa si e' comprato
                for ambito, rp, rs, dett in self.db.execute(
                        "SELECT ambito, partita, sessione, dettaglio FROM record WHERE record='grande_acquisto' AND valore=? "
                        "AND reale IS ?", (notevole[2], notevole[4])).fetchall():
                    dd = registro.carica(dett, {})
                    if dd.get('png') == png:
                        dd['obj'] = notevole[3]
                        self.db.execute("UPDATE record SET dettaglio=? WHERE ambito=? AND partita=? AND sessione=? AND "
                                        "record='grande_acquisto'", (dettaglio_json(dd), ambito, rp, rs))
        elif t == 'caricamento':
            # un caricamento torna a un salvataggio: le serie del ramo lasciato non continuano in quello nuovo (come l'Hic)
            serie = self.serie_di(passo, p)
            serie['mano'], serie['tocco'], serie['banchetto'] = {}, 0, {}
        elif t == 'dialogo_fine':
            sec = positivo(d.get('sec'))
            if sec:
                self.segna(passo, 'gran_chiacchierone', sec, e, {'png': intero(d.get('png'))})
        elif t == 'danno':
            if intero(d.get('a')) == 1 and d.get('compagno') in (1, True) and positivo(d.get('pf')):
                self.segna(passo, 'sul_filo', d['pf'], e, {'origine': origine(d)})
        elif t == 'furto':
            serie = self.serie_di(passo, p)
            if d.get('colto') in (1, True):
                serie['tocco'] = 0
            else:
                serie['tocco'] += 1
                self.segna(passo, 'tocco_leggero', serie['tocco'], e)
        elif t == 'arresto' or (t == 'guardie' and d.get('causa') == 'furto'):
            self.serie_di(passo, p)['tocco'] = 0
        elif t == 'cibo' and intero(e.get('gm')) is not None:
            serie = self.serie_di(passo, p)
            b = serie['banchetto']
            g = e['gm'] // 1440
            if b.get('giorno') == g:
                b['n'] = b.get('n', 0) + 1
            else:
                b['giorno'], b['n'] = g, 1
            self.segna(passo, 'banchetto', b['n'], e, {'giorno': gioco_da_minuti(g * 1440).split(' ')[0]})

    def primati_battaglia(self, passo, b):
        e = {'partita': b.partita, 'sessione': b.sessione, 'x': b.x, 'y': b.y, 'z': b.z, 'gm': b.gm0,
             'reale': b.reale0, 'stima': b.stima}
        sec = b.secondi()
        if sec > 0:
            self.segna(passo, 'battaglia_lunga', sec, e, {'battaglia': b.id, 'minuti': (b.gm1 - b.gm0) if None not in (
                b.gm0, b.gm1) else None, 'nemici': b.nemici_per_specie()})
        tot = sum(b.uccisi.values())
        if tot > 0:
            self.segna(passo, 'strage', tot, e, {'battaglia': b.id, 'uccisi': dict(b.uccisi)})

    def esperienza_di(self, specie, d):
        """L'esperienza della specie (bestiario.json, se c'e'; se no quella del colpo)."""
        self.leggi_bestiario()
        v = self.esperienza.get(specie)
        return v if v else positivo(d.get('esp'))

    def leggi_bestiario(self):
        if not self.dati:
            return
        ora = time.monotonic()
        mt_prima, letto = self.esperienza_letta
        if ora - letto < 60 and letto:
            return
        p = os.path.join(self.dati, 'bestiario.json')
        try:
            mt = os.stat(p).st_mtime
        except OSError:
            self.esperienza_letta = (None, ora)
            return
        if mt == mt_prima:
            self.esperienza_letta = (mt, ora)
            return
        esp = {}
        for v in telemetria_lista(p):
            o = intero(v.get('obj')) if isinstance(v, dict) else None
            e = intero((v.get('valori') or {}).get('esperienza')) if o is not None and isinstance(v.get('valori'), dict) \
                else None
            if o is not None and e is not None and e > 0:
                esp[o] = e
        self.esperienza, self.esperienza_letta = esp, (mt, ora)

    def concludi(self, passo):
        """Fine di un passo: il cubo, le battaglie aperte cambiate, i record che vengono dal cubo, le serie, la copia in
        memoria della storia della partita corrente."""
        passo.somme.scrivi(self.db)
        for b in passo.aperte.values():
            if b.cambiata:
                self.scrivi_battaglia(b)
                self.primati_battaglia(passo, b)
        self.primati_dal_cubo(passo)
        for p in self.serie_cambiate:
            if p in passo.serie:
                self.scrivi('serie:%d' % p, passo.serie[p])
        self.serie_cambiate = set()
        if self.vista is not None:
            for (p, ambito, _s, lettura, metrica, k1, k2), v in passo.somme.d.items():
                if p == self.vista_di and ambito == 'partita' and lettura == 'storia':
                    riga = self.vista.setdefault(metrica, {}).setdefault((k1, k2), [0, 0])
                    riga[0] += v[0]
                    riga[1] += v[1]
        self.carriera_cache = {}

    def primati_dal_cubo(self, passo):
        """I record che si leggono dal cubo gia' scritto, nell'ordine in cui il loro valore e' cresciuto (a parita' vince
        chi ci e' arrivato prima, come nel passo incrementale)."""
        for (p, ses), metriche in passo.toccate.items():
            self.primati_sessione(passo, p, ses, metriche)
        for p, per_png in passo.partite.items():
            self.primati_partita(passo, p, per_png)

    def primati_sessione(self, passo, p, ses, metriche):
        """Notte di magia, bibliotecario e pesca miracolosa: dalle righe della sessione nel cubo (tutto il vissuto). Il
        luogo e il momento sono quelli dell'ultimo evento che ha fatto crescere il valore (elabora())."""
        base = "SELECT %s FROM conteggi WHERE partita=? AND ambito='sessione' AND sessione=? AND lettura='vissuto' " \
               "AND metrica=?"
        if 'incantesimi' in metriche:
            v = self.db.execute(base % 'SUM(n)' + " AND k2 GLOB '[0-9]*'", (p, ses, 'incantesimi')).fetchone()[0]
            if v:
                self.segna(passo, 'notte_di_magia', int(v), metriche['incantesimi'])
        if 'letture' in metriche:
            v = self.db.execute(base % 'COUNT(*)', (p, ses, 'letture')).fetchone()[0]
            if v:
                self.segna(passo, 'bibliotecario', int(v), metriche['letture'])
        if 'usi' in metriche:
            v = self.db.execute(base % 'SUM(n)' + " AND k1='pesce'", (p, ses, 'usi')).fetchone()[0]
            if v:
                self.segna(passo, 'pesca_miracolosa', int(v), metriche['usi'])

    def primati_partita(self, passo, p, per_png):
        """Cliente affezionato: le monete spese in tutto con ciascun PNG pagato nel passo (per_png: {png: l'ultimo
        pagamento}, nell'ordine dei pagamenti), con il luogo e il momento di quel pagamento."""
        if not per_png:
            return
        chiavi = list(per_png)
        tot = {}
        for i in range(0, len(chiavi), 400):
            pezzo = chiavi[i:i + 400]
            tot.update(self.db.execute(
                "SELECT k1, SUM(somma) FROM conteggi WHERE partita=? AND ambito='partita' AND lettura='vissuto' AND "
                "metrica='oro_speso' AND k1 IN (%s) GROUP BY k1" % ','.join('?' * len(pezzo)), [p] + pezzo).fetchall())
        for png, e in per_png.items():
            v = tot.get(png)
            if v:
                self.segna(passo, 'cliente_affezionato', int(v), e, {'png': int(png) if cifre(str(png)) else None})

    # ----- le stime (METRICHE.md §5) --------------------------------------------------------------------------------------
    def registro_attivo(self, s):
        """Lo stato e' di una ScummVM che scrive il registro (allora le uccisioni vere le da' lui): una ScummVM che dice il
        suo mondo (la sessione del registro, TELEMETRIA.md §5) e il cui interruttore non e' spento, o di cui il registro ha
        gia' mandato segmenti. Il primo segmento di una sessione puo' arrivare qualche secondo dopo lo stato (aspetta lo
        stato che conferma il ramo): per questo conta l'interruttore, non solo i segmenti visti."""
        w = registro.mondo(s)
        if w is None:
            return False
        # spento dalle Opzioni a meta' sessione: i segmenti gia' arrivati non dicono che il registro scrive ancora
        # (rilievo 8 dell'audit del 15/12/2026)
        if self.interruttore_spento():
            return False
        if self.attivi.get(w[0]):
            return True
        if self.db.execute('SELECT 1 FROM registri WHERE s=?', (w[0],)).fetchone() is not None:
            self.attivi[w[0]] = True
            return True
        return not self.interruttore_spento()

    def interruttore_spento(self):
        """Il file 'interruttore' della coda (TELEMETRIA.md §1) dice 'spento': il giocatore ha spento il registro."""
        # si rilegge quando il file cambia (una stat per volta: il registro spento a meta' sessione si vede subito,
        # rilievo 8 dell'audit del 15/12/2026)
        percorso = os.path.join(self.cr.privato, registro.CODA, 'interruttore')
        try:
            st = os.stat(percorso)
            firma = (st.st_ino, st.st_size, st.st_mtime_ns)
        except OSError:
            firma = None
        if self.spento_letto[0] == firma:
            return self.spento_letto[1]
        v = False
        try:
            with open(percorso, 'rb') as f:
                v = f.read(16).strip().startswith(b'spento')
        except OSError:
            pass
        self.spento_letto = (firma, v)
        return v

    def stima(self, s, attore, specie, esp):
        """Un'uccisione riconosciuta dall'esperienza nello stato s (confronta() del cronista): nella tabella delle stime e,
        subito, nel cubo, nelle battaglie stimate e nei record. Non se il registro da' gia' le uccisioni vere."""
        cr = self.cr
        if cr.partita is None or self.registro_attivo(s):
            return
        reale = telemetria.adesso()
        gm = minuti_di_gioco(s) or None
        ses = cr.sessione_id if cr.in_sessione else None
        sid = self.db.execute('INSERT INTO stime_uccisioni (partita, sessione, reale, gm, x, y, z, attore, specie, esp) '
                              'VALUES (?,?,?,?,?,?,?,?,?,?)', (cr.partita, ses, reale, gm, s.get('x'), s.get('y'), s.get('z'),
                                                              attore, specie, esp)).lastrowid
        e = evento_stima((sid, cr.partita, ses, reale, gm, s.get('x'), s.get('y'), s.get('z'), attore, specie, esp, 0))
        passo = Passo(self.contesti, self.aperte, self.serie)
        if not self.battaglie_lette:
            self.riprendi_aperte()
        self.elabora(passo, [e], lambda _e: LETTURE)
        self.concludi(passo)

    def caricato(self, s):
        """Un caricamento visto dal cronista nella partita corrente: le stime oltre il punto caricato sono abbandonate."""
        gm = minuti_di_gioco(s)
        if self.cr.partita is None or not gm:
            return
        n = self.db.execute('UPDATE stime_uccisioni SET abbandonato=1 WHERE partita=? AND abbandonato=0 AND gm>?',
                            (self.cr.partita, gm)).rowcount
        if n:
            registro.sporca(self.db, self.cr.partita, 'storia')

    # ----- gli stati -------------------------------------------------------------------------------------------------------
    def campione(self, s, caricato):
        """A ogni stato della partita corrente: la memoria 'registro' (chi ha seguito la partita) e il record dell'«Hic!»."""
        cr = self.cr
        mem = cr.mem
        reg = mem.get('registro')
        if not isinstance(reg, dict):
            # una partita gia' vista prima della F5.6 (ha uno stato precedente): il registro non l'ha seguita da sempre
            reg = mem['registro'] = {'sessioni': [], 'senza': 1 if cr.prec else 0}
        w = registro.mondo(s)
        if w is None:
            if not reg.get('senza'):
                reg['senza'] = 1
        else:
            if w[0] not in reg.setdefault('sessioni', []) and len(reg['sessioni']) < MAX_SESSIONI_REGISTRO:
                reg['sessioni'].append(w[0])
            self.compagnia_vista(w[0], s)
            # il registro spento mentre si gioca questa partita: da li' non l'ha seguita (registro_parziale())
            if not reg.get('spento') and self.interruttore_spento():
                reg['spento'] = 1
        # l'«Hic!» in una sbornia: il contatore della partita (stat 'hic') finche' l'alcol non torna a 0
        if 'hic' not in s:
            return
        ag = mem.get('aggregati')
        if not isinstance(ag, dict):
            ag = mem['aggregati'] = {}
        tot = intero((mem.get('stat') or {}).get('hic')) or 0
        prima, episodio = ag.get('hic_prec'), ag.get('hic')
        alcol = intero(s.get('alcol'))
        if caricato or not alcol:
            episodio = None
        else:
            episodio = (episodio or 0) + max(0, tot - prima) if prima is not None else (episodio or 0)
            if episodio:
                e = {'partita': cr.partita, 'sessione': cr.sessione_id if cr.in_sessione else None, 'x': s.get('x'),
                     'y': s.get('y'), 'z': s.get('z'), 'gm': minuti_di_gioco(s) or None, 'reale': telemetria.adesso()}
                self.segna(Passo(self.contesti, self.aperte, self.serie), 'hic', episodio, e)
        ag['hic_prec'], ag['hic'] = tot, episodio

    def compagnia_vista(self, ses, s):
        """La compagnia dello stato s della sessione del motore ses: se e' cambiata, un cambio in piu' (con l'istante di
        adesso) in aggregati 'compagnia:SES', che membri_a() usa per gli scambi (METRICHE.md §3.3)."""
        membri = sorted({m['n'] for m in s.get('compagnia') or [] if isinstance(m, dict) and isinstance(m.get('n'), int)
                         and not isinstance(m.get('n'), bool) and 0 <= m['n'] < 256})
        if not membri:
            return
        storia = self.compagnia_di(ses)
        if storia and storia[-1][1] == membri:
            return
        if len(storia) >= MAX_COMPAGNIA:
            return
        ora = telemetria.adesso()
        if storia and storia[-1][0] >= ora:
            storia[-1] = [storia[-1][0], membri]     # due cambi nello stesso secondo: vale l'ultimo
        else:
            storia.append([ora, membri])
        self.scrivi('compagnia:%s' % ses, storia)

    def registro_parziale(self):
        """La partita corrente ha tratti che il registro non ha seguito (METRICHE.md §4): stati di una ScummVM
        senza il registro, o sessioni del motore che non hanno mai mandato un segmento."""
        reg = self.cr.mem.get('registro')
        if not isinstance(reg, dict):
            return bool(self.cr.prec)
        if reg.get('senza') or reg.get('spento'):
            return True
        sess = [x for x in reg.get('sessioni') or [] if isinstance(x, str)]
        if not sess:
            return False
        chiave = (self.cr.partita, len(sess))
        ora = time.monotonic()
        if self.parziale_cache[0] == chiave and ora - self.parziale_cache[1] < LETTURA_CARRIERA:
            return self.parziale_cache[2]
        noti = set()
        for i in range(0, len(sess), 400):
            pezzo = sess[i:i + 400]
            noti |= {r[0] for r in self.db.execute('SELECT s FROM registri WHERE s IN (%s)' % ','.join('?' * len(pezzo)),
                                                   pezzo)}
        v = any(x not in noti for x in sess)
        self.parziale_cache = (chiave, ora, v)
        return v

    # ----- le condizioni (METRICHE.md §4) ----------------------------------------------------------------------------------
    def carica_vista(self, partita):
        self.vista, self.vista_di = {}, partita
        for metrica, k1, k2, n, somma in self.db.execute(
                "SELECT metrica, k1, k2, n, somma FROM conteggi WHERE partita=? AND ambito='partita' AND lettura='storia'",
                (partita,)):
            self.vista.setdefault(metrica, {})[(k1, k2)] = [n, somma]

    def righe_condizione(self, metrica, carriera):
        if carriera:
            ora = time.monotonic()
            if ora - self.carriera_letta > LETTURA_CARRIERA:
                self.carriera_cache, self.carriera_letta = {}, ora
            if metrica not in self.carriera_cache:
                d = {}
                for k1, k2, n, somma in self.db.execute(
                        "SELECT k1, k2, SUM(n), SUM(somma) FROM conteggi WHERE partita IN (SELECT id FROM partite WHERE "
                        "unita_in IS NULL) AND ambito='partita' AND lettura='storia' AND metrica=? GROUP BY k1, k2",
                        (metrica,)):
                    d[(k1, k2)] = [n, somma]
                self.carriera_cache[metrica] = d
            return self.carriera_cache[metrica]
        partita = self.cr.partita
        if partita is None:
            return {}
        if self.vista is None or self.vista_di != partita:
            self.carica_vista(partita)
        return self.vista.get(metrica) or {}

    def conteggio(self, c, carriera=False):
        """Il valore della condizione 'conteggio' c."""
        metriche = [c.get('metrica')] if 'metrica' in c else c.get('metriche')
        if not isinstance(metriche, list):
            return 0
        k1 = c.get('k1')
        scelte = None if k1 is None else {str(x) for x in (k1 if isinstance(k1, list) else [k1])}
        # k2: la seconda chiave della riga (per gli scambi l'oggetto, per le uccisioni l'autore...), come k1
        k2 = c.get('k2')
        scelte2 = None if k2 is None else {str(x) for x in (k2 if isinstance(k2, list) else [k2])}
        distinte = c.get('distinte') is True
        tot, chiavi = 0, set()
        for m in metriche:
            if not isinstance(m, str):
                continue
            misura = 1 if m in SOMMA_CONDIZIONE else 0
            solo = m in SOLO_COMPAGNIA
            for (a, b), v in self.righe_condizione(m, carriera).items():
                if scelte is not None and a not in scelte:
                    continue
                if scelte2 is not None and b not in scelte2:
                    continue
                if solo and not della_compagnia(b):
                    continue
                val = v[misura]
                if not val or val <= 0:
                    continue
                if distinte:
                    chiavi.add((m, b) if scelte is not None else (m, a))
                else:
                    tot += val
        return len(chiavi) if distinte else tot

    # ----- i ricalcoli -----------------------------------------------------------------------------------------------------
    def eventi_della_partita(self, partita, fino=None, solo_storia=False):
        """Tutti gli eventi della partita: quelli della tabella (fino all'id 'fino'), quelli dell'archivio (registro.py,
        senza quelli tornati nella tabella, con il segno di abbandono di oggi) e le stime. None se un file dell'archivio
        non si legge (la partita resta com'era). solo_storia: solo quelli non abbandonati (la lettura 'storia')."""
        q = 'SELECT %s FROM telemetria WHERE partita=?' % ', '.join(COLONNE)
        par = [partita]
        if fino is not None:
            q += ' AND id<=?'
            par.append(fino)
        eventi = []
        visti = set()
        via = self.scartati()
        for r in self.db.execute(q, par):
            e = dict(zip(COLONNE, r))
            visti.add((e['s'], e['n']))
            if solo_storia and e['abbandonato'] or e['id'] in via:
                continue
            e['d'] = registro.carica(e['dati'], {})
            eventi.append(e)
        file = self.db.execute('SELECT file, righe FROM archivi_telemetria WHERE partita=? ORDER BY id', (partita,)).fetchall()
        if file:
            cartella = os.path.join(self.cr.privato, registro.ARCHIVIO)
            rami = registro.rami_per_ramo(self.db, partita)
            for nome, attese in file:
                try:
                    # tutte o nessuna: un file troncato, rovinato o con meno eventi di quelli archiviati non da' «meno
                    # eventi», da' un errore (registro.righe_archivio())
                    righe = registro.righe_archivio(cartella, nome, intero(attese))
                except (OSError, ValueError) as e:
                    motivo = 'archivio %s della partita %d illeggibile (%s)' % (nome, partita, e)
                    if motivo not in self.detti:
                        self.detti.add(motivo)
                        self.di(motivo + ': la partita resta com\'era, si riprova quando il file cambia')
                    return None
                for d in righe:
                    chiave = (d.get('s'), d.get('n'))
                    if chiave in visti or not isinstance(d.get('tipo'), str):
                        continue
                    visti.add(chiave)
                    e = {c: d.get(c) for c in COLONNE}
                    e['partita'] = partita
                    e['abbandonato'] = registro.segno_di_oggi(rami, d)
                    if solo_storia and e['abbandonato']:
                        continue
                    e['d'] = d.get('dati') if isinstance(d.get('dati'), dict) else {}
                    eventi.append(e)
        # nell'ordine in cui il passo incrementale li ha visti: gli eventi del registro per id (l'ordine d'arrivo; l'istante
        # reale non va bene, perche' si stima per segmento), le stime per id, intercalate secondo l'istante reale
        eventi.sort(key=lambda e: e.get('id') if intero(e.get('id')) is not None else -1)
        stime = [evento_stima(r) for r in self.db.execute(
            'SELECT id, partita, sessione, reale, gm, x, y, z, attore, specie, esp, abbandonato FROM stime_uccisioni '
            'WHERE partita=?%s ORDER BY id' % (' AND abbandonato=0' if solo_storia else ''), (partita,))]
        if not stime:
            return eventi
        fusi, i = [], 0
        for e in eventi:
            while i < len(stime) and (stime[i]['reale'] or '') < (e.get('reale') or ''):
                fusi.append(stime[i])
                i += 1
            fusi.append(e)
        return fusi + stime[i:]

    def ricalcola_partita(self, partita, tipo, fino=None, chiudi_tutte=False):
        """La partita da capo: con 'storia' solo quella lettura del cubo (e i segni di abbandono delle battaglie), con
        'tutto' tutto il cubo, le battaglie e i record del motore (non quelli che vengono dagli stati). Le battaglie
        restano aperte solo se il loro ultimo evento e' di meno di PAUSA secondi fa (chiudi_tutte: nessuna, per il ricalcolo
        a cronista fermo). Senza transazione: e' quella di chi chiama."""
        eventi = self.eventi_della_partita(partita, fino, solo_storia=tipo == 'storia')
        if eventi is None:
            return False
        letture = ('storia',) if tipo == 'storia' else LETTURE
        self.db.execute('DELETE FROM conteggi WHERE partita=? AND lettura IN (%s)' % ','.join('?' * len(letture)),
                        (partita,) + letture)
        if tipo == 'storia':
            somme = Somme()
            out = []
            contesti = {}
            for e in eventi:
                out.clear()
                self.prepara(e)
                s = e.get('s')
                ctx = None
                if s is not None:
                    ctx = contesti.get(s)
                    if ctx is None:
                        ctx = contesti[s] = Contesto()
                contributi(e, ctx, out)
                somme.aggiungi(e, out, ('storia',))
            somme.scrivi(self.db, nuove=True)
            self.segni_battaglie(partita)
        else:
            for chiave in [c for c, b in self.aperte.items() if b.partita == partita]:
                del self.aperte[chiave]
            proprio = self.riuso is None     # a cronista fermo (ricalcola_tutto()) gli id si riprendono partita per partita
            if proprio:
                self.riuso = self.battaglie_da_riusare([partita])
            try:
                self.db.execute('DELETE FROM battaglie WHERE partita=?', (partita,))
                nomi = sorted(DAGLI_EVENTI)
                self.db.execute("DELETE FROM record WHERE ambito IN ('sessione', 'partita') AND partita=? AND record IN "
                                "(%s)" % ','.join('?' * len(nomi)), [partita] + nomi)
                self.migliori = {}
                passo = Passo({}, {}, {}, silenzioso=True, sempre=False)
                self.elabora(passo, eventi, lambda _e: LETTURE)
                ora = time.time()
                for chiave, b in list(passo.aperte.items()):
                    if chiudi_tutte or b.t1 is None or not -5 <= ora - b.t1 <= PAUSA:
                        self.chiudi(passo, passo.aperte.pop(chiave))
                passo.somme.scrivi(self.db, nuove=True)
                for b in passo.aperte.values():
                    self.scrivi_battaglia(b)
                    self.primati_battaglia(passo, b)
                    self.aperte[b.chiave] = b
            finally:
                if proprio:
                    self.riuso = None
            # i record dal cubo, con gli eventi che ne hanno fatto crescere il valore, come nel passo incrementale
            self.primati_dal_cubo(passo)
            serie = passo.serie.get(partita)
            if serie is not None:
                self.serie[partita] = serie
                self.scrivi('serie:%d' % partita, serie)
            self.ricalcola_sempre()
        if partita == self.vista_di:
            self.vista, self.vista_di = None, None
        self.carriera_cache = {}
        return True

    def segni_battaglie(self, partita):
        """Il segno di abbandono delle battaglie della partita, dai loro eventi ancora nella tabella o dalle stime."""
        self.db.execute('UPDATE battaglie SET abbandonata = CASE WHEN EXISTS (SELECT 1 FROM telemetria t WHERE t.partita='
                        'battaglie.partita AND t.s=battaglie.s AND t.ramo=battaglie.r AND t.n BETWEEN battaglie.n_primo AND '
                        'battaglie.n_ultimo AND t.abbandonato=0) THEN 0 ELSE 1 END WHERE partita=? AND stima=0 AND s IS NOT '
                        'NULL AND EXISTS (SELECT 1 FROM telemetria t2 WHERE t2.partita=battaglie.partita AND t2.s=battaglie.s '
                        'AND t2.n BETWEEN battaglie.n_primo AND battaglie.n_ultimo)', (partita,))
        self.db.execute('UPDATE battaglie SET abbandonata = CASE WHEN EXISTS (SELECT 1 FROM stime_uccisioni u WHERE '
                        'u.partita=battaglie.partita AND u.id BETWEEN battaglie.n_primo AND battaglie.n_ultimo AND '
                        'u.abbandonato=0) THEN 0 ELSE 1 END WHERE partita=? AND stima=1 AND n_primo IS NOT NULL', (partita,))
        for b in self.aperte.values():
            if b.partita == partita:
                r = self.db.execute('SELECT abbandonata FROM battaglie WHERE id=?', (b.id,)).fetchone() if b.id else None
                if r:
                    b.tutti_abbandonati = bool(r[0])

    def ricalcola_sempre(self):
        """I record di sempre del motore: il migliore fra le righe di partita delle partite vive senza aiuti, salvo un
        record preso da una partita viva prima dei suoi aiuti, che resta suo finche' nessuno lo batte."""
        vive = {}
        for pid, avatar, imp in self.db.execute('SELECT id, avatar, impronta FROM partite WHERE unita_in IS NULL'):
            vive[pid] = (avatar, bool(registro.carica(imp, {}).get('aiuti')))
        for nome in sorted(DAGLI_EVENTI):
            migliore = None
            for pid, valore, dettaglio, reale, gioco, x, y, z in self.db.execute(
                    "SELECT partita, valore, dettaglio, reale, gioco, x, y, z FROM record WHERE ambito='partita' AND record=?",
                    (nome,)):
                if pid not in vive or vive[pid][1]:
                    continue
                if migliore is None or telemetria.meglio(nome, valore, migliore[1]):
                    migliore = (pid, valore, dettaglio, reale, gioco, x, y, z)
            ora = self.db.execute("SELECT valore, dettaglio, reale FROM record WHERE ambito='sempre' AND record=?",
                                  (nome,)).fetchone()
            if ora:
                d = registro.carica(ora[1], {})
                tiene = d.get('partita') in vive and vive[d['partita']][1]
                if tiene and (migliore is None or not telemetria.meglio(nome, migliore[1], ora[0])):
                    self.ritrova_battaglia(nome, d, ora[2])
                    continue
            self.db.execute("DELETE FROM record WHERE ambito='sempre' AND record=?", (nome,))
            self.migliori.pop(('sempre', 0, 0, nome), None)
            if migliore is None:
                continue
            pid, valore, dettaglio, reale, gioco, x, y, z = migliore
            d = registro.carica(dettaglio, {})
            d.update(partita=pid, sessione=intero(d.get('sessione')) or 0, avatar=vive[pid][0])
            self.db.execute("INSERT INTO record (ambito, partita, sessione, record, valore, dettaglio, reale, gioco, x, y, z) "
                            "VALUES ('sempre', 0, 0, ?,?,?,?,?,?,?,?)",
                            (nome, valore, dettaglio_json(d), reale, gioco, x, y, z))

    def ritrova_battaglia(self, nome, d, reale):
        """Un record di sempre che resta (preso da una partita prima dei suoi aiuti) e nomina una battaglia: se un
        rifacimento non ne ha tenuto l'id (la battaglia e' cambiata), la battaglia della stessa partita cominciata nello
        stesso istante; se non c'e' piu', il record non ne nomina nessuna."""
        bid, pid = intero(d.get('battaglia')), intero(d.get('partita'))
        if bid is None or self.db.execute('SELECT 1 FROM battaglie WHERE id=? AND partita IS ?', (bid, pid)).fetchone():
            return
        r = self.db.execute('SELECT id FROM battaglie WHERE partita IS ? AND reale_inizio IS ? ORDER BY id LIMIT 1',
                            (pid, reale)).fetchone()
        if r:
            d['battaglia'] = r[0]
        else:
            d.pop('battaglia', None)
        self.db.execute("UPDATE record SET dettaglio=? WHERE ambito='sempre' AND partita=0 AND sessione=0 AND record=?",
                        (dettaglio_json(d), nome))

    def ricalcola_tutto(self, transazione=True):
        """--ricalcola-statistiche (e il cambio di VERSIONE): ogni partita da capo, nella sua transazione (o in quella di
        chi chiama), poi i record di sempre. Restituisce (rifatte, saltate)."""
        db = self.db
        if transazione and db.in_transaction:
            db.commit()
        hw = intero(self.leggi('hw', 0)) or 0
        massimo = db.execute('SELECT MAX(id) FROM telemetria').fetchone()[0] or 0
        partite = [r[0] for r in db.execute('SELECT DISTINCT partita FROM (SELECT partita FROM telemetria UNION SELECT '
                                            'partita FROM archivi_telemetria UNION SELECT partita FROM stime_uccisioni UNION '
                                            'SELECT partita FROM conteggi UNION SELECT partita FROM battaglie) WHERE partita '
                                            'IS NOT NULL ORDER BY partita')]
        fatte, saltate = [], []
        self.aperte = {}
        for p in partite:
            if transazione:
                db.execute('BEGIN')
            try:
                ok = self.ricalcola_partita(p, 'tutto', fino=massimo, chiudi_tutte=transazione)
                if transazione:
                    db.commit()
            except Exception:
                if transazione:
                    db.rollback()
                raise
            (fatte if ok else saltate).append(p)
        if transazione:
            db.execute('BEGIN')
        if saltate and hw < massimo:
            # le partite rimaste com'erano (archivio illeggibile): i loro eventi non ancora sommati entrano come nel passo
            self.somma_eventi(saltate, hw, massimo, chiudi_tutte=transazione)
        self.ricalcola_sempre()
        self.scrivi('hw', massimo)
        # e restano da rifare: il cronista riprova quando l'archivio cambia (rifai_sporche())
        self.scrivi('sporche', {str(p): 'tutto' for p in saltate})
        self.scrivi('versione', VERSIONE)
        if transazione:
            db.commit()
        self.dimentica()
        return fatte, saltate

    def somma_eventi(self, partite, da, a, chiudi_tutte=False):
        """Gli eventi delle partite con id in (da, a] nel cubo, nelle battaglie e nei record, come fa il passo."""
        self.dimentica()
        self.riprendi_aperte()
        passo = Passo(self.contesti, self.aperte, self.serie)
        for i in range(0, len(partite), 400):
            pezzo = list(partite[i:i + 400])
            eventi = []
            for r in self.db.execute('SELECT %s FROM telemetria WHERE id>? AND id<=? AND partita IN (%s) ORDER BY id'
                                     % (', '.join(COLONNE), ','.join('?' * len(pezzo))), [da, a] + pezzo).fetchall():
                e = dict(zip(COLONNE, r))
                e['d'] = registro.carica(e['dati'], {})
                eventi.append(e)
            self.elabora(passo, eventi, lambda _e: LETTURE)
        self.chiudi_scadute(passo, time.time(), tutte=chiudi_tutte)
        self.concludi(passo)

    def luogo_en(self, d):
        p = [intero(d.get(c)) for c in ('px', 'py', 'pz')]
        if None in p:
            return ''
        try:
            l = self.cr.zona({'x': p[0], 'y': p[1], 'z': p[2]})
        except (KeyError, TypeError):
            return ''
        return l.get('en') or '' if l else ''


# ----- il resoconto della sessione e i bollettini delle battaglie (F5.6b) -------------------------------------------------
MESI = ('gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre',
        'novembre', 'dicembre')
# come in cronista.py: le fasce del karma e le righe del diario che il resoconto riconosce
FASCE_KARMA = ("Via dell'ombra", 'Cammino incerto', 'Viandante onesto', 'Sentiero della Virtù', 'Esemplare di Virtù')
LIVELLI_IT = ('in superficie', 'nei sotterranei (livello 1)', 'nei sotterranei (livello 2)', 'nei sotterranei (livello 3)',
              'nei sotterranei (livello 4)', 'nella Terra dei Gargoyle')
T_CADE, T_CADUTO = "L'Avatar cade.", ' cade in battaglia.'
GIA = ' (già compiuto prima del diario)'
PRIMA_VOLTA = ('Arrivate per la prima volta', 'Arrivi per la prima volta')     # al «voi» (onda 3) e, di prima, al «tu»
NUOVO_RECORD = 'Nuovo record: '
MAX_BOLLETTINI = 30          # bollettini nel testo del resoconto (in 'dati' al piu' MAX_BATTAGLIE)
MAX_BATTAGLIE = 200
MAX_NOMI = 6                 # nomi in un elenco del testo, poi «e altri N»
ESITI_IT = {'vittoria': 'Vittoria.', 'ritirata': 'Ritirata: qualche nemico resta in vita.',
            'sconfitta': "Sconfitta: l'Avatar cade.",
            'aggressione': 'Nessuna vittoria: chi è caduto non era un nemico e non aveva attaccato nessuno.'}
ESITO_UNA = {'vittoria': 'vinta', 'sconfitta': 'persa', 'ritirata': 'con una ritirata',
             'aggressione': 'contro chi non aveva attaccato nessuno'}    # 'Una battaglia, vinta.'
NOMI_ESITI = (('vittoria', 'vittoria', 'vittorie'), ('ritirata', 'ritirata', 'ritirate'),
              ('sconfitta', 'sconfitta', 'sconfitte'), ('aggressione', 'aggressione', 'aggressioni'), ('aperta', 'aperta', 'aperte'))


def esiti_it(battaglie):
    """'2 vittorie e 1 ritirata': gli esiti dei bollettini (esito None: aperta)."""
    conta = {}
    for v in battaglie:
        conta[v.get('esito') or 'aperta'] = conta.get(v.get('esito') or 'aperta', 0) + 1
    return elenco_it([numero_it(conta[e], uno, molti) for e, uno, molti in NOMI_ESITI if conta.get(e)])


def elenco_it(voci, massimo=None, altri=('altro', 'altri')):
    """'a', 'a e b', 'a, b e c'; con massimo, i primi e «e altri N»."""
    voci = [v for v in voci if v]
    if massimo is not None and len(voci) > massimo + 1:
        resto = len(voci) - massimo
        voci = voci[:massimo] + ['%s %d' % (altri[1], resto)]
    if len(voci) <= 1:
        return ''.join(voci)
    return '%s e %s' % (', '.join(voci[:-1]), voci[-1])


def numero_it(n, uno, molti):
    return '%d %s' % (n, uno if n == 1 else molti)


def giorno_it(g, prep):
    """Il giorno del mese con la preposizione: 'il 4', 'l'8', 'dal 1°', 'dall'11', 'al 7'."""
    elisa = {'il': "l'", 'dal': "dall'", 'al': "all'"}
    if g in (8, 11):
        return '%s%d' % (elisa.get(prep, prep + ' '), g)
    return '%s %s' % (prep, '1°' if g == 1 else str(g))


def ora_it(ora, prep='alle'):
    """'alle 8:00', 'all'1:30', 'dalle 14:05', 'dall'1:00' ('' se l'ora non si legge)."""
    try:
        h, m = (int(v) for v in ora.split(':'))
    except (ValueError, AttributeError):
        return ''
    return ('%s %d:%02d' % (prep, h, m)) if h != 1 else ("%s'1:%02d" % (prep[:-1], m))


def data_it(gioco, prep='il', anno=True):
    """'M-GG-AAAA HH:MM' -> 'il 4 luglio 161 alle 8:00' (con la preposizione; senza l'anno se anno e' falso)."""
    data, _, ora = (gioco or '').partition(' ')
    try:
        m, g, a = (int(v) for v in data.split('-'))
    except ValueError:
        return ''
    testo = '%s %s' % (giorno_it(g, prep), MESI[m - 1] if 1 <= m <= 12 else 'mese %d' % m)
    if anno:
        testo += ' %d' % a
    if ora_it(ora):
        testo += ' ' + ora_it(ora)
    return testo


def periodo_it(g0, g1):
    """Il tratto di tempo di gioco: 'il 4 luglio 161, dalle 8:00 alle 9:30', 'dal 4 luglio alle 8:00 al 7 luglio 161
    alle 14:20' (l'anno una volta sola, se e' lo stesso) o 'il 4 luglio 161 alle 8:00' se e' un istante."""
    if not g0 or not g1 or g0 == g1:
        return data_it(g0 or g1)
    d0, _, o0 = g0.partition(' ')
    d1, _, o1 = g1.partition(' ')
    if d0 == d1 and ora_it(o0) and ora_it(o1):
        return '%s, %s %s' % (data_it(d0), ora_it(o0, 'dalle'), ora_it(o1))
    return '%s %s' % (data_it(g0, 'dal', anno=d0.rsplit('-', 1)[-1] != d1.rsplit('-', 1)[-1]), data_it(g1, 'al'))


def secondi_it(sec):
    """Una durata breve: '45 secondi', '1 secondo', o come telemetria.durata_it()."""
    sec = int(sec or 0)
    if sec < 60:
        return numero_it(sec, 'secondo', 'secondi')
    return telemetria.durata_it(sec)


class Resoconto:
    """Il resoconto di una sessione e i bollettini delle sue battaglie (vedi l'intestazione del modulo), per il cronista
    cr (cr.db, cr.luoghi, cr.png, cr.nomi_ogg, cr.catalogo, cr.traguardi, cr.oro()...)."""

    def __init__(self, cr):
        self.cr = cr
        self.db = cr.db
        self.nomi_bestiario = None
        self.voci_album = None
        self.titoli = None

    # ----- nomi ---------------------------------------------------------------------------------------------------------
    def specie_it(self, obj, n):
        """'3 gargoyle alati', '1 drago', 'insetti' (un nome collettivo senza numero quando e' uno)."""
        uno, molti = self.nomi_specie(obj)
        if n == 1 and uno == molti and uno.split()[0].endswith('i'):
            return uno               # insetti, vermi putridi: uno sciame
        return '%d %s' % (n, uno if n == 1 else molti)

    def nomi_specie(self, obj):
        """(singolare, plurale) di una specie (obj_n, anche come testo): dal bestiario, se no da nomi_oggetti.json."""
        if self.nomi_bestiario is None:
            self.nomi_bestiario = {}
            dati = os.path.join(self.cr.sito, 'dati', 'bestiario.json') if getattr(self.cr, 'sito', None) else None
            for v in telemetria_lista(dati) if dati else []:
                if isinstance(v, dict) and intero(v.get('obj')) is not None and isinstance(v.get('nome'), str):
                    self.nomi_bestiario[v['obj']] = (v['nome'], v.get('nome_plurale') or v['nome'])
        o = intero(obj) if not isinstance(obj, str) else (int(obj) if cifre(obj) else None)
        nomi = self.nomi_bestiario.get(o)
        if nomi is None:
            x = (getattr(self.cr, 'nomi_ogg', None) or {}).get(str(o))
            nomi = (x[0], x[1] if len(x) > 1 and x[1] else x[0]) if isinstance(x, list) and x and x[0] else \
                ('creatura %s' % obj, 'creature %s' % obj)
        return nomi

    def membro_it(self, n, nomi, avatar):
        """Il nome di un membro della compagnia (n come numero o come chiave del cubo): l'Avatar con il suo nome, '0' la
        nave. Le figure che personaggi.json non ha e album.json si' (statue, altari, la Singolarita', il fuoco fatuo
        201 e la guardia 202) hanno il nome di interlocutore_it(); un attore temporaneo (oltre 202) resta 'PNG n'."""
        n = int(n) if cifre(n) else n
        if n == 0:
            return 'la nave'
        if n == 1:
            return avatar or nomi.get(1) or "l'Avatar"
        if nomi.get(n):
            return nomi[n]
        if intero(n) is not None and n not in (getattr(self.cr, 'png', None) or {}) and n in self.album():
            return self.interlocutore_it(n)
        try:
            return self.cr.nome_png(n)
        except (AttributeError, TypeError):
            return 'PNG %s' % n

    def album(self):
        """id -> voce di dati/album.json (i PNG con i nomi, anche le figure che personaggi.json non ha: le statue
        189-191, gli altari 192-199, la Singolarita' 200, i fuochi fatui 201 e le guardie 202); {} se non si legge."""
        if self.voci_album is None:
            self.voci_album = {}
            dati = os.path.join(self.cr.sito, 'dati', 'album.json') if getattr(self.cr, 'sito', None) else None
            for v in telemetria_lista(dati) if dati else []:
                if isinstance(v, dict) and intero(v.get('id')) is not None and isinstance(v.get('nome'), str) and v['nome']:
                    self.voci_album[v['id']] = v
        return self.voci_album

    def interlocutore_it(self, n, attori=1):
        """Il nome di chi parla in una conversazione, per il resoconto: n e' l'interlocutore (registro.interlocutore(),
        lo script per gli attori temporanei), attori quanti attori diversi sono stati (per le guardie e i fuochi fatui:
        'una guardia', 'le guardie'). I nomi da personaggi.json e da album.json: 'Iolo', 'la statua di Mondain',
        "l'altare della Compassione", "l'altare della Singolarità"; 'PNG n' se nessuno dei due lo conosce."""
        n = intero(n)
        if n is None:
            return 'qualcuno'
        if n == 201:
            return 'un fuoco fatuo' if attori <= 1 else 'i fuochi fatui'
        if n == 202:
            return 'una guardia' if attori <= 1 else 'le guardie'
        if n > 202:
            # un attore temporaneo senza lo script (una cronaca di prima della colonna 'script'): parla solo se e' una
            # guardia o un fuoco fatuo (Converse::get_script_num())
            return 'una guardia o un fuoco fatuo' if attori <= 1 else 'guardie o fuochi fatui'
        p = (getattr(self.cr, 'png', None) or {}).get(n)
        if p and p.get('nome'):
            return p['nome']
        a = self.album().get(n)
        if a is None:
            return 'PNG %d' % n
        if 189 <= n <= 191:
            return 'la statua di %s' % a['nome']
        if 192 <= n <= 200:
            aspetto = (a.get('aspetto') or '').strip().rstrip('.')
            return aspetto if aspetto.startswith("l'altare ") else "l'altare della %s" % a['nome']
        return a['nome']

    def dove_it(self, luogo, z):
        """'a Britain', 'alla Biblioteca' (il campo 'arrivo' di luoghi.json) o il livello."""
        for l in getattr(self.cr, 'luoghi', None) or []:
            if luogo and (l.get('nome') == luogo or l.get('en') == luogo):
                return l.get('arrivo') or 'a ' + l['nome']
        if luogo:
            return 'a ' + luogo
        return LIVELLI_IT[z] if intero(z) is not None and 0 <= z < len(LIVELLI_IT) else ''

    def titolo(self, tid):
        if self.titoli is None:
            cr = self.cr
            self.titoli = {t['id']: t.get('titolo') for t in (getattr(cr, 'traguardi', None) or [])
                           + (getattr(cr, 'traguardi_carriera', None) or []) if isinstance(t, dict) and 'id' in t}
            self.titoli.update({'quest:' + q['id']: q.get('titolo') for q in (getattr(cr, 'catalogo', None) or {}).get(
                'quest', []) if isinstance(q, dict) and 'id' in q})
        return self.titoli.get(tid)

    # ----- dati -----------------------------------------------------------------------------------------------------------
    def cubo(self, pid, sid, metrica, lettura):
        return self.db.execute("SELECT k1, k2, SUM(n), SUM(somma), MAX(stima) FROM conteggi WHERE partita=? AND "
                               "ambito='sessione' AND sessione=? AND lettura=? AND metrica=? GROUP BY k1, k2",
                               (pid, sid, lettura, metrica)).fetchall()

    def serie_a(self, pid, metrica, reale):
        """L'ultimo valore della serie della partita fino all'istante reale (None se non c'e')."""
        r = self.db.execute('SELECT valore FROM serie WHERE partita=? AND metrica=? AND chiave=? AND reale<=? '
                            'ORDER BY reale DESC, rowid DESC LIMIT 1', (pid, metrica, '', reale)).fetchone()
        return r[0] if r else None

    def scrivi(self, pid, sid, sess, prec, giorni=None):
        """Compone il resoconto della sessione sid della partita pid (sess: lo stato della sessione che telemetria.py
        teneva in memoria, con l'oro e il karma all'inizio; prec: l'ultimo stato) e lo scrive in 'resoconti'.
        Restituisce la riga breve per il diario, o None se la sessione non c'e'."""
        r = self.componi(pid, sid, sess or {}, prec or {}, giorni)
        if r is None:
            return None
        testo, dati, breve = r
        self.db.execute('INSERT OR REPLACE INTO resoconti (sessione, partita, testo, dati, reale) VALUES (?,?,?,?,?)',
                        (sid, pid, testo, json.dumps(dati, ensure_ascii=False, sort_keys=True), telemetria.adesso()))
        return breve

    def componi(self, pid, sid, sess, prec, giorni=None):
        """(testo, dati, riga breve). 'dati' (JSON nella tabella): sessione, partita, avatar, motore, reale_inizio,
        reale_fine, secondi, gioco_inizio, gioco_fine, minuti_gioco (senza i salti dei caricamenti), giorni (dall'arrivo
        in Britannia, alla fine), luoghi_nuovi [{en, nome}], incontri [{png, nome}], uccisioni {totale, stima,
        abbandonate (quelle dei tratti poi cancellati da un caricamento), per_membro [{attore, nome, n}], per_specie
        [{specie, nome, n}]}, cadute [{attore, nome, n}], livelli [{attore, nome, livello}], traguardi [{id, titolo}],
        passi [{quest, passo, titolo}], capitoli [titolo] (onda 4: i capitoli della storia chiusi, storia.py), record [{record, testo}], oro {inizio, fine, speso, pagamenti, ricevuto}, karma
        {inizio, fine, fascia}, conversazioni {n, png (gli interlocutori: registro.interlocutore(), le guardie e i fuochi
        fatui per script), con (i loro nomi, interlocutore_it(): 'Iolo', "l'altare della Compassione e una guardia")},
        compagno {attore, nome, uccisioni, danni} (onda 2: il compagno della sessione, o null),
        battaglie [{id, testo, esito, luogo, x, y, z, gioco, reale_inizio, secondi, minuti, nemici, uccisi, danni_fatti,
        danni_subiti, cadute, abbandonata, stima}] (tutte, con il bollettino), esiti {esito: quante} (solo le battaglie
        della storia), esiti_cancellate {esito: quante} (le battaglie abbandonate: un caricamento le ha cancellate),
        finale (1 se nella sessione il Codex e' tornato nel Vortice)."""
        db = self.db
        r = db.execute('SELECT inizio, fine, secondi, motore, gioco_inizio, gioco_fine, minuti_gioco FROM sessioni WHERE id=?',
                       (sid,)).fetchone()
        if r is None:
            return None
        inizio, fine, sec, motore, g0, g1, mg = r
        fine = fine or telemetria.adesso()
        x = db.execute('SELECT avatar FROM partite WHERE id=?', (pid,)).fetchone()
        avatar = x[0] if x else None
        nomi = {m['n']: m['nome'] for m in prec.get('compagnia') or [] if isinstance(m, dict)
                and intero(m.get('n')) is not None and isinstance(m.get('nome'), str) and m['nome']}
        dati = {'sessione': sid, 'partita': pid, 'avatar': avatar, 'motore': motore, 'reale_inizio': inizio,
                'reale_fine': fine, 'secondi': int(sec or 0), 'gioco_inizio': g0, 'gioco_fine': g1,
                'minuti_gioco': int(mg or 0), 'giorni': giorni}
        # ----- il diario della sessione
        luoghi, incontri, cadute, livelli, traguardi, passi, record, capitoli = [], [], {}, {}, [], [], [], []
        finale = 0
        per_en = {l['en']: l for l in getattr(self.cr, 'luoghi', None) or [] if isinstance(l, dict) and 'en' in l}
        # onda 3: non le righe annullate da un caricamento (Cronista.rivedi_annullate()): una persona conosciuta solo in un
        # tratto cancellato non e' una conoscenza nuova
        vive = ' AND annullata=0' if 'annullata' in {c[1] for c in db.execute('PRAGMA table_info(eventi)')} else ''
        for tipo, testo, rif in db.execute('SELECT tipo, testo, rif FROM eventi WHERE partita=? AND reale>=? AND reale<=?%s '
                                           'ORDER BY id' % vive, (pid, inizio, fine)).fetchall():
            testo = testo or ''
            if tipo == 'luogo' and testo.startswith(PRIMA_VOLTA) and rif and rif not in [v['en'] for v in luoghi]:
                luoghi.append({'en': rif, 'nome': (per_en.get(rif) or {}).get('nome') or rif})
            elif tipo == 'incontro' and cifre(str(rif)) and int(rif) not in [v['png'] for v in incontri]:
                incontri.append({'png': int(rif), 'nome': self.membro_it(int(rif), {}, avatar)})
            elif tipo == 'morte' and testo == T_CADE:
                cadute[1] = cadute.get(1, 0) + 1
            elif tipo == 'morte' and testo.endswith(T_CADUTO) and cifre(str(rif)):
                cadute[int(rif)] = cadute.get(int(rif), 0) + 1
            elif tipo == 'livello_personaggio' and cifre(str(rif)) and cifre(testo.rstrip('.').split()[-1]):
                livelli[int(rif)] = max(livelli.get(int(rif), 0), int(testo.rstrip('.').split()[-1]))
            elif tipo == 'traguardo' and GIA not in testo and rif and rif not in [v['id'] for v in traguardi]:
                t = self.titolo(rif) or testo.split(': ', 1)[-1].rstrip('.')
                traguardi.append({'id': rif, 'titolo': t})
            elif tipo == 'quest' and GIA not in testo and rif and '/' in rif:
                q, p = rif.split('/', 1)
                passi.append({'quest': q, 'passo': p, 'titolo': self.titolo('quest:' + q) or testo.split(':', 1)[0]})
            elif tipo == 'capitolo' and GIA not in testo and ': ' in testo:
                capitoli.append(testo.split(': ', 1)[1].rstrip('.'))
            elif tipo == 'record' and testo.startswith(NUOVO_RECORD):
                record.append({'record': rif, 'testo': testo[len(NUOVO_RECORD):].rstrip('.')})
            elif tipo == 'finale':
                finale = 1
        # le cadute: le righe del diario o, se dice di piu', il registro (morti dell'Avatar e compagni
        # caduti, tutto il vissuto della sessione: anche il diario le racconta prima di un caricamento)
        dal_cubo = {}
        for _k1, _k2, n, _s, _st in self.cubo(pid, sid, 'morti', 'vissuto'):
            dal_cubo[1] = dal_cubo.get(1, 0) + n
        for k1, _k2, n, _s, _st in self.cubo(pid, sid, 'cadute', 'vissuto'):
            if cifre(k1):
                dal_cubo[int(k1)] = dal_cubo.get(int(k1), 0) + n
        for a, n in dal_cubo.items():
            cadute[a] = max(cadute.get(a, 0), n)
        dati.update(luoghi_nuovi=luoghi, incontri=incontri, traguardi=traguardi, passi=passi, capitoli=capitoli, record=record, finale=finale,
                    cadute=[{'attore': n, 'nome': self.membro_it(n, nomi, avatar), 'n': v} for n, v in sorted(
                        cadute.items(), key=lambda x: (x[0] != 1, x[0])) if v],
                    livelli=[{'attore': n, 'nome': self.membro_it(n, nomi, avatar), 'livello': v}
                             for n, v in sorted(livelli.items())])
        # ----- il cubo della sessione: le uccisioni della compagnia (la storia; quelle dei tratti abbandonati a parte)
        storia = [(k1, k2, n, st) for k1, k2, n, _s, st in self.cubo(pid, sid, 'uccisioni', 'storia') if della_compagnia(k2)]
        vissuto = sum(n for _k1, k2, n, _s, _st in self.cubo(pid, sid, 'uccisioni', 'vissuto') if della_compagnia(k2))
        # onda 3 (campo.md 12): chi non era un nemico ('pacifici', un sottoinsieme delle uccisioni) non e' fra i nemici
        # abbattuti: si dice a parte
        pacifici = {}
        for k1, k2, n, _s, _st in self.cubo(pid, sid, 'pacifici', 'storia'):
            if della_compagnia(k2):
                pacifici[(k1, k2)] = pacifici.get((k1, k2), 0) + n
        vissuto -= sum(n for _k1, k2, n, _s, _st in self.cubo(pid, sid, 'pacifici', 'vissuto') if della_compagnia(k2))
        storia = [(k1, k2, n - pacifici.get((k1, k2), 0), st) for k1, k2, n, st in storia if n > pacifici.get((k1, k2), 0)]
        per_membro, per_specie, stima = {}, {}, 0
        for k1, k2, n, st in storia:
            per_membro[k2] = per_membro.get(k2, 0) + n
            per_specie[k1] = per_specie.get(k1, 0) + n
            stima = max(stima, st or 0)
        tot = sum(per_membro.values())
        dati['uccisioni'] = {
            'totale': tot, 'stima': stima, 'abbandonate': max(0, vissuto - tot),
            'per_membro': [{'attore': int(m) if cifre(m) else m, 'nome': self.membro_it(m, nomi, avatar), 'n': n}
                           for m, n in sorted(per_membro.items(), key=lambda x: (-x[1], x[0]))],
            'per_specie': [{'specie': int(k) if cifre(k) else k, 'nome': self.nomi_specie(k)[0 if n == 1 else 1], 'n': n}
                           for k, n in sorted(per_specie.items(), key=lambda x: (-x[1], x[0]))]}
        senza_motivo = {}
        for (k1, _k2), n in pacifici.items():
            senza_motivo[k1] = senza_motivo.get(k1, 0) + n
        dati['pacifici'] = {'totale': sum(senza_motivo.values()), 'per_specie': [
            {'specie': int(k) if cifre(k) else k, 'nome': self.nomi_specie(k)[0 if n == 1 else 1], 'n': n}
            for k, n in sorted(senza_motivo.items(), key=lambda x: (-x[1], x[0]))]}
        # ----- il compagno della sessione (onda 2): fra i compagni (non l'Avatar, non la nave) chi ha abbattuto piu'
        # nemici nella storia della sessione e, a pari merito, chi ha inflitto piu' danni (poi il numero d'attore piu'
        # basso); nessuno se nessun compagno ha colpito
        danni = {}
        for _k1, k2, _n, somma, _st in self.cubo(pid, sid, 'danni_fatti', 'storia'):
            if della_compagnia(k2):
                danni[k2] = danni.get(k2, 0) + int(somma or 0)
        compagni = [m for m in set(per_membro) | set(danni) if cifre(m) and int(m) > 1
                    and (per_membro.get(m, 0) or danni.get(m, 0))]
        dati['compagno'] = None
        if compagni:
            m = min(compagni, key=lambda m: (-per_membro.get(m, 0), -danni.get(m, 0), int(m)))
            dati['compagno'] = {'attore': int(m), 'nome': self.membro_it(m, nomi, avatar), 'uccisioni': per_membro.get(m, 0),
                                'danni': danni.get(m, 0)}
        # ----- oro e karma all'inizio (lo stato di sessione) e alla fine (l'ultimo stato), o dalle serie
        oro0 = sess.get('oro') if intero(sess.get('oro')) is not None else self.serie_a(pid, 'oro', inizio)
        oro1 = None
        if prec.get('inventario') is not None:
            try:
                oro1 = self.cr.oro(prec)
            except (AttributeError, TypeError, KeyError):
                oro1 = None
        if oro1 is None:
            oro1 = self.serie_a(pid, 'oro', fine)
        speso = self.cubo(pid, sid, 'oro_speso', 'storia')
        ricevuto = self.cubo(pid, sid, 'oro_ricevuto', 'storia')
        dati['oro'] = {'inizio': oro0, 'fine': oro1, 'speso': int(sum(x[3] or 0 for x in speso)),
                       'pagamenti': int(sum(x[2] or 0 for x in speso)), 'ricevuto': int(sum(x[3] or 0 for x in ricevuto))}
        k0 = sess.get('karma') if intero(sess.get('karma')) is not None else self.serie_a(pid, 'karma', inizio)
        k1 = intero(prec.get('karma'))
        if k1 is None:
            k1 = self.serie_a(pid, 'karma', fine)
        dati['karma'] = {'inizio': k0, 'fine': k1,
                         'fascia': FASCE_KARMA[min(max(k1, 0) // 20, 4)] if intero(k1) is not None else None}
        # ----- conversazioni (le righe del registro delle conversazioni, o i dialoghi del cubo)
        conv = None
        if registro.con_conversazioni(db):
            # per interlocutore (registro.interlocutore(): le guardie e i fuochi fatui con il loro script, non con
            # l'attore temporaneo), nell'ordine della prima conversazione; 'con' li nomina (interlocutore_it())
            per_chi = db.execute('SELECT %s AS chi, COUNT(*), COUNT(DISTINCT npc) FROM conversazioni WHERE partita=? AND '
                                 'sessione=? GROUP BY chi ORDER BY MIN(reale_inizio), MIN(id)'
                                 % registro.sql_interlocutore(db), (pid, sid)).fetchall()
            if per_chi:
                conv = {'n': sum(x[1] for x in per_chi), 'png': len(per_chi),
                        'con': elenco_it([self.interlocutore_it(chi, attori) for chi, _n, attori in per_chi], MAX_NOMI)}
        if conv is None:
            d = self.cubo(pid, sid, 'dialoghi', 'vissuto')
            if d:
                conv = {'n': int(sum(x[2] for x in d)), 'png': len({x[0] for x in d})}
        dati['conversazioni'] = conv
        # ----- le battaglie
        bollettini, esiti, cancellate = [], {}, {}
        for b in db.execute('SELECT id, reale_inizio, reale_fine, gm_inizio, gm_fine, x, y, z, luogo, nemici, uccisi, '
                            'danni_fatti, danni_subiti, cadute, esito, stima, abbandonata, s, r, n_primo, n_ultimo, '
                            'dettaglio FROM battaglie WHERE partita=? AND sessione=? ORDER BY reale_inizio, id LIMIT ?',
                            (pid, sid, MAX_BATTAGLIE)).fetchall():
            v = self.bollettino(b, nomi, avatar)
            bollettini.append(v)
            # la storia conta solo le battaglie rimaste; quelle dei tratti poi cancellati da un caricamento a parte, come
            # le uccisioni
            quali = cancellate if v['abbandonata'] else esiti
            quali[v['esito'] or 'aperta'] = quali.get(v['esito'] or 'aperta', 0) + 1
        dati['battaglie'], dati['esiti'], dati['esiti_cancellate'] = bollettini, esiti, cancellate
        testo = self.testo(dati)
        if bollettini:
            testo += '\n\n' + '\n\n'.join(v['testo'] for v in bollettini[:MAX_BOLLETTINI])
            if len(bollettini) > MAX_BOLLETTINI:
                testo += '\n\n' + 'E altre %d battaglie.' % (len(bollettini) - MAX_BOLLETTINI)
        return testo, dati, self.breve(dati)

    def bollettino(self, b, nomi, avatar):
        """Il bollettino di una battaglia: il suo testo e i suoi numeri."""
        (bid, r0, r1, gm0, gm1, x, y, z, luogo, nemici, uccisi, df, ds, cad, esito, stima, abb, s, r, n0, n1, dett) = b
        nemici, uccisi, dett = (registro.carica(v, {}) for v in (nemici, uccisi, dett))
        gioco = gioco_da_minuti(gm0) if intero(gm0) is not None and gm0 >= 0 else None
        frasi = []
        testa = ('%s %s' % ('Aggressione' if esito == 'aggressione' else 'Battaglia', self.dove_it(luogo, z))).strip()
        if gioco:
            testa += ', %s' % data_it(gioco)
        ordine = lambda d: sorted(((k, n) for k, n in d.items() if intero(n)), key=lambda kv: (-kv[1], kv[0]))
        if nemici:
            testa += ', contro %s' % elenco_it([self.specie_it(k, n) for k, n in ordine(nemici)], MAX_NOMI)
        frasi.append(testa + '.')
        sec, minuti = intero(dett.get('secondi')) or 0, intero(dett.get('minuti'))
        if sec or minuti:
            frasi.append('Dura %s%s.' % (secondi_it(sec), ' (%s di gioco)' % telemetria.tempo_di_gioco_it(minuti)
                                          if minuti else ''))
        # onda 3: chi non era un nemico si dice a parte, non fra i nemici abbattuti
        pacifici = dett.get('pacifici') if isinstance(dett.get('pacifici'), dict) else {}
        abbattuti = sum(n for _k, n in ordine(uccisi)) - sum(n for _k, n in ordine(pacifici))
        membri = sorted(((m, n) for m, n in ((m, (v.get('uccisioni') or 0) - (v.get('pacifici') or 0))
                                             for m, v in (dett.get('membri') or {}).items() if isinstance(v, dict)) if n > 0),
                        key=lambda kv: (-kv[1], kv[0]))
        verbi = []
        if abbattuti:
            v = 'abbatte %s' % ('un nemico' if abbattuti == 1 else '%d nemici' % abbattuti)
            if abbattuti == 1 and len(membri) == 1:
                v += ' (%s)' % self.membro_it(membri[0][0], nomi, avatar)
            elif membri:
                v += ' (%s)' % ', '.join('%s %d' % (self.membro_it(m, nomi, avatar), n) for m, n in membri)
            verbi.append(v)
        if pacifici:
            autori = [self.membro_it(m, nomi, avatar) for m, v in sorted((dett.get('membri') or {}).items())
                      if isinstance(v, dict) and v.get('pacifici')]
            verbi.append('uccide senza motivo %s%s' % (elenco_it([self.specie_it(k, n) for k, n in ordine(pacifici)]),
                                                       ' (%s)' % ', '.join(autori) if autori else ''))
        if df:
            verbi.append('infligge %s' % numero_it(df, 'danno', 'danni'))
        if ds:
            verbi.append(('ne subisce %d' % ds) if df else 'subisce %s' % numero_it(ds, 'danno', 'danni'))
        if verbi:
            frasi.append('La compagnia %s.' % elenco_it(verbi))
        caduti = self.caduti(s, r, n0, n1) if not stima and s is not None else []
        if caduti:
            caduti = [self.membro_it(n, nomi, avatar) for n in caduti]
            frasi.append('%s %s.' % ('Cade' if len(caduti) == 1 else 'Cadono', elenco_it(caduti)))
        elif cad:
            frasi.append('%s in battaglia.' % numero_it(cad, 'caduta', 'cadute').capitalize())
        if esito is None:
            # aperta nella tabella: se e' ferma da PAUSA secondi l'esito e' gia' deciso (il passo degli aggregati la chiude
            # al prossimo giro), se no e' ancora in corso (la compagnia ha cambiato partita a meta' battaglia)
            aperta = next((x for x in getattr(getattr(self.cr, 'agg', None), 'aperte', {}).values() if x.id == bid), None)
            if aperta is not None and aperta.t1 is not None and time.time() - aperta.t1 > PAUSA:
                esito = aperta.calcola_esito()
        frasi.append(ESITI_IT.get(esito) or 'Ancora aperta alla chiusura della sessione.')
        if abb:
            frasi.append('Poi cancellata da un caricamento: resta nel vissuto, non nella storia.')
        if stima:
            frasi.append("(Stima dall'esperienza: il registro non dice di più.)")
        return {'id': bid, 'testo': ' '.join(frasi), 'esito': esito, 'luogo': luogo, 'x': x, 'y': y, 'z': z,
                'gioco': gioco, 'reale_inizio': r0, 'secondi': sec, 'minuti': minuti, 'nemici': nemici, 'uccisi': uccisi,
                'danni_fatti': df, 'danni_subiti': ds, 'cadute': cad, 'abbandonata': abb, 'stima': stima}

    def caduti(self, s, r, n0, n1):
        """I membri della compagnia morti nella battaglia (gli eventi 'morte' del registro), in ordine."""
        if None in (n0, n1):
            return []
        out = []
        for (d,) in self.db.execute("SELECT dati FROM telemetria WHERE s=? AND ramo=? AND n BETWEEN ? AND ? AND "
                                    "tipo='morte' ORDER BY n", (s, r, n0, n1)):
            d = registro.carica(d, {})
            a = intero(d.get('a'))
            if a is not None and (d.get('avatar') in (1, True) or d.get('compagno') in (1, True)) and a not in out:
                out.append(a)
        return out

    def testo(self, d):
        """Il testo del resoconto (senza i bollettini), dai dati."""
        frasi = []
        testa = 'Sessione di %s' % telemetria.durata_it(d['secondi'])
        if d.get('motore'):
            testa += ' con %s' % d['motore']
        if d.get('gioco_inizio') or d.get('gioco_fine'):
            testa += ', %s' % periodo_it(d.get('gioco_inizio'), d.get('gioco_fine'))
        if d.get('minuti_gioco'):
            testa += ': %s in Britannia' % telemetria.tempo_di_gioco_it(d['minuti_gioco'])
        if intero(d.get('giorni')) is not None and d['giorni'] > 0:
            testa += " (%s dall'arrivo)" % numero_it(d['giorni'], 'giorno', 'giorni')
        frasi.append(testa + '.')
        resto = len(frasi)
        if d['luoghi_nuovi']:
            nomi = [v['nome'] for v in d['luoghi_nuovi']]
            frasi.append(('Un luogo nuovo: %s.' if len(nomi) == 1 else 'Luoghi nuovi: %s.') % elenco_it(nomi, MAX_NOMI))
        if d['incontri']:
            nomi = [v['nome'] for v in d['incontri']]
            frasi.append(('Una nuova conoscenza: %s.' if len(nomi) == 1 else 'Nuove conoscenze: %s.')
                         % elenco_it(nomi, MAX_NOMI))
        u = d['uccisioni']
        if u['totale']:
            # 'Nemici abbattuti: 8 gargoyle alati e 6 ratti giganti; Dupre 9, Iolo 5.' o '…: 3 ratti giganti, da Dupre.'
            specie = [self.specie_it(v['specie'], v['n']) for v in u['per_specie']]
            if len(specie) > MAX_NOMI + 1:
                altri = sum(v['n'] for v in u['per_specie'][MAX_NOMI:])
                specie = specie[:MAX_NOMI] + [numero_it(altri, 'altro', 'altri')]
            f = "Nemici abbattuti%s: %s" % (" (stima dall'esperienza)" if u['stima'] else '', elenco_it(specie))
            if len(u['per_membro']) == 1:
                f += ', da %s' % u['per_membro'][0]['nome']
            elif u['per_membro']:
                f += '; %s' % ', '.join('%s %d' % (v['nome'], v['n']) for v in u['per_membro'])
            frasi.append(f + '.')
        if (d.get('pacifici') or {}).get('totale'):
            frasi.append('Uccisi senza motivo: %s.' % elenco_it([self.specie_it(v['specie'], v['n'])
                                                                  for v in d['pacifici']['per_specie']], MAX_NOMI))
        if u['abbandonate']:
            if u['totale']:
                frasi.append(('Un altro nemico abbattuto' if u['abbandonate'] == 1 else 'Altri %d nemici abbattuti'
                              % u['abbandonate']) + ' in un tratto poi cancellato da un caricamento.')
            else:                # nessuno nella storia: «altri» non ha a chi riferirsi
                frasi.append('Un nemico abbattuto in un tratto poi cancellato da un caricamento.' if u['abbandonate'] == 1
                             else 'Nemici abbattuti in un tratto poi cancellato da un caricamento: %d.' % u['abbandonate'])
        if d.get('compagno'):
            # 'Compagno della sessione: Iolo (2 nemici abbattuti, 35 danni).'
            v = d['compagno']
            perche = [numero_it(v['uccisioni'], 'nemico abbattuto', 'nemici abbattuti') if v['uccisioni'] else '',
                      numero_it(v['danni'], 'danno', 'danni') if v['danni'] else '']
            frasi.append('Compagno della sessione: %s (%s).' % (v['nome'], ', '.join(x for x in perche if x)))
        if d['cadute']:
            frasi.append('Cadute: %s.' % elenco_it(['%s%s' % (v['nome'], ' (%d volte)' % v['n'] if v['n'] > 1 else '')
                                                    for v in d['cadute']]))
        if d['livelli']:
            frasi.append('%s di livello: %s.' % ('Sale' if len(d['livelli']) == 1 else 'Salgono', elenco_it(
                ['%s (%d)' % (v['nome'], v['livello']) for v in d['livelli']])))
        if d['traguardi']:
            nomi = ['«%s»' % v['titolo'] for v in d['traguardi']]
            frasi.append(('Un traguardo: %s.' if len(nomi) == 1 else 'Traguardi: %s.')
                         % elenco_it(nomi, MAX_NOMI, ('altro', 'altri')))
        if d.get('capitoli'):
            frasi.append('%s della storia: %s.' % ('Si chiude un capitolo' if len(d['capitoli']) == 1 else
                                                   'Si chiudono %d capitoli' % len(d['capitoli']),
                                                   elenco_it(['«%s»' % c for c in d['capitoli']])))
        if d['passi']:
            quest = []
            for v in d['passi']:
                if v['titolo'] and '«%s»' % v['titolo'] not in quest:
                    quest.append('«%s»' % v['titolo'])
            frasi.append('Missioni: %s avanti%s.' % ('un passo' if len(d['passi']) == 1 else '%d passi' % len(d['passi']),
                                                   ', in %s' % elenco_it(quest, MAX_NOMI) if quest else ''))
        if d['record']:
            frasi.append('%s: %s.' % ('Nuovo record' if len(d['record']) == 1 else 'Nuovi record',
                                      '; '.join(v['testo'] for v in d['record'])))
        # l'oro e il karma solo se sono cambiati (o se si e' pagato o incassato in un dialogo)
        o = d['oro']
        pezzi = []
        if o['speso']:
            pezzi.append('spes%s %s in %s' % ('a' if o['speso'] == 1 else 'e', numero_it(o['speso'], 'moneta', 'monete'),
                                             'un pagamento' if o['pagamenti'] == 1 else '%d pagamenti' % o['pagamenti']))
        if o['ricevuto']:
            pezzi.append('incassat%s %s' % ('a' if o['ricevuto'] == 1 else 'e', numero_it(o['ricevuto'], 'moneta', 'monete')))
        if intero(o['inizio']) is not None and intero(o['fine']) is not None and (o['inizio'] != o['fine'] or pezzi):
            if o['inizio'] == o['fine']:
                f = "Oro: %s, come all'inizio" % numero_it(o['fine'], 'moneta', 'monete')
            else:
                f = 'Oro: da %d a %s (%+d)' % (o['inizio'], numero_it(o['fine'], 'moneta', 'monete'), o['fine'] - o['inizio'])
            frasi.append(f + ('; nei dialoghi %s' % elenco_it(pezzi) if pezzi else '') + '.')
        elif pezzi:
            frasi.append('Oro nei dialoghi: %s.' % elenco_it(pezzi))
        k = d['karma']
        if intero(k['inizio']) is not None and intero(k['fine']) is not None and k['inizio'] != k['fine']:
            frasi.append('Karma: da %d a %d (%s).' % (k['inizio'], k['fine'], k['fascia']))
        c = d['conversazioni']
        if c and c['n']:
            if c['n'] == 1 and c.get('con'):
                frasi.append('Una conversazione, con %s.' % c['con'])
            else:
                frasi.append('Conversazioni: %d, con %s.' % (c['n'], c.get('con') or ('un personaggio' if c['png'] == 1
                                                                                     else '%d personaggi' % c['png'])))
        # le battaglie della storia; quelle che un caricamento ha poi cancellato (abbandonate) a parte, come le uccisioni
        storia = [v for v in d['battaglie'] if not v.get('abbandonata')]
        cancellate = [v for v in d['battaglie'] if v.get('abbandonata')]
        if len(storia) == 1:
            frasi.append('Una battaglia, %s.' % ESITO_UNA.get(storia[0]['esito'], 'ancora aperta'))
        elif storia:
            frasi.append('Battaglie: %d (%s).' % (len(storia), esiti_it(storia)))
        if len(cancellate) == 1:
            frasi.append('%s, %s, poi cancellata da un caricamento.' % (
                "Un'altra battaglia" if storia else 'Una battaglia', ESITO_UNA.get(cancellate[0]['esito'], 'rimasta aperta')))
        elif cancellate:
            frasi.append(('Altre %d battaglie (%s), poi cancellate ricaricando un salvataggio.' if storia else
                          'Battaglie: %d (%s), poi cancellate ricaricando un salvataggio.')
                         % (len(cancellate), esiti_it(cancellate)))
        if d.get('finale'):
            frasi.append('Il Codex torna nel Vortice: la missione in Britannia è compiuta.')
        if len(frasi) == resto:
            frasi.append('Nessun fatto di rilievo.')
        return ' '.join(frasi)

    def breve(self, d):
        """La riga del diario: 'Resoconto della sessione: 2 h 10 min, 3 giorni e 6 ore in Britannia, 14 nemici abbattuti,
        3 battaglie.'"""
        pezzi = [telemetria.durata_it(d['secondi'])]
        if d.get('minuti_gioco'):
            pezzi.append('%s in Britannia' % telemetria.tempo_di_gioco_it(d['minuti_gioco']))
        if d['luoghi_nuovi']:
            pezzi.append(numero_it(len(d['luoghi_nuovi']), 'luogo nuovo', 'luoghi nuovi'))
        if d['uccisioni']['totale']:
            pezzi.append(numero_it(d['uccisioni']['totale'], 'nemico abbattuto', 'nemici abbattuti'))
        storia = sum(1 for v in d['battaglie'] if not v.get('abbandonata'))     # come le uccisioni: solo la storia
        if storia:
            pezzi.append(numero_it(storia, 'battaglia', 'battaglie'))
        if d['traguardi']:
            pezzi.append(numero_it(len(d['traguardi']), 'traguardo', 'traguardi'))
        return telemetria.frase('Resoconto della sessione: %s' % ', '.join(pezzi))

    # ----- unione e divisione (nella transazione del cronista) ---------------------------------------------------------
    def unisci(self, A, B):
        """I resoconti di A sono di B (seguono le loro sessioni)."""
        self.db.execute('UPDATE resoconti SET partita=? WHERE partita=?', (B, A))

    def dividi(self, A, A2):
        """Ogni resoconto di A segue la sua sessione (quelle da E in poi sono di A2)."""
        self.db.execute('UPDATE resoconti SET partita=(SELECT s.partita FROM sessioni s WHERE s.id=resoconti.sessione) '
                        'WHERE partita=? AND EXISTS (SELECT 1 FROM sessioni s WHERE s.id=resoconti.sessione AND '
                        's.partita=?)', (A, A2))


def dettaglio_json(d):
    """Il dettaglio di un record del motore come si scrive nella tabella record: chiavi in ordine, cosi' il passo
    incrementale e i rifacimenti scrivono la stessa riga."""
    return json.dumps(d, ensure_ascii=False, sort_keys=True)


def evento_stima(r):
    """Una riga di stime_uccisioni come evento (tipo 'stima_uccisione', stimato)."""
    sid, partita, ses, reale, gm, x, y, z, attore, specie, esp, abb = r
    return {'id': sid, 'partita': partita, 'sessione': ses, 's': None, 'n': None, 'ms': None, 'gm': gm, 'x': x, 'y': y,
            'z': z, 'ramo': None, 'tipo': 'stima_uccisione', 'dati': None, 'stima': 1, 'reale': reale, 'abbandonato': abb,
            'd': {'as': specie, 'da': attore, 'compagnia': 1, 'esp': esp, 'compagno': 0}}


def telemetria_lista(percorso):
    """Una lista JSON (o un oggetto con una lista dentro), [] se non si legge."""
    try:
        with open(percorso, encoding='utf-8') as f:
            v = json.load(f)
    except (OSError, ValueError):
        return []
    if isinstance(v, dict):
        v = next((x for x in v.values() if isinstance(x, list)), [])
    return v if isinstance(v, list) else []
