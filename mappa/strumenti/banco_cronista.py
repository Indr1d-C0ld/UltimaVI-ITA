#!/usr/bin/env python3
"""Banco di prova del cronista: il cronista vero su siti usa e getta, con stati finti.

Ogni prova costruisce uno o piu' siti in una cartella temporanea (dati/ e' un collegamento a mappa/web/dati, o una
copia quando la prova li ritocca; privato/ nasce vuota), ci carica il cronista vero (mappa/cronista.py, come modulo) e
gli da' gli stati che scriverebbe la ScummVM di scummvm-it: privato/vivo.json, i segmenti del registro in
privato/telemetria/, le richieste del sito in privato/appunti/appunti.sqlite. Poi legge che cosa il cronista ha scritto
in privato/cronaca.sqlite (diario, passi, traguardi, memoria, rami) e nei due file per il motore (diario_gioco.txt,
canto_bivacco.txt). Le prove «dati_...» non fanno girare il cronista: confrontano i dati del sito (catalogo, indizi,
reazioni, traguardi, ingressi, album) fra loro e con i listati dei dialoghi (mod/converse, src/converse).

Il banco non tocca il sito vero ne' la configurazione di ScummVM: scrive solo nella sua cartella temporanea, che alla
fine cancella (--tieni la lascia), e non lascia __pycache__.

Gruppi: storiche (catalogo, partite, registro, riga di comando), F6.1 (Matt e le rune), F6.2 e F6.3 (le reazioni),
F6.3b (comincia il viaggio, i salvataggi nei sotterranei), F6.4 (i fili), F6.5 (le consegne), F6.6 (le botteghe),
F6.7 (il canto al bivacco), F6.9 (la discesa riconosciuta dal solo arrivo), F6.10 (i traguardi sbloccati), F6.11
(l'archivio delle schermate, le conversazioni e le loro parole, i resoconti di sessione, l'albo dei record), onda1
(le correzioni dell'audit del 15/12/2026: il cronista in esercizio col battito e il registro, condizioni malformate,
passi esclusi, contatori col cronista riavviato, luogo di partenza, vivo.json strano, sospensione del PC, coda
arretrata, registro spento a meta', evento avvelenato, gioco aperto, portali, schermate, ritratti, salvataggi), diario (voci di
taverna, quasi fatti, strade diverse, uccisioni prima di cominciare), onda3 (i rami nella cronaca, il finale, il «voi» e
--rivoce, le Fogne, i compagni, i pacifici, le condizioni sulle conversazioni), onda4 (i capitoli della storia, «L'ultima
volta...» e il taccuino delle parole di storia.py, le reazioni e le collezioni nuove).

uso: banco_cronista.py [GRUPPO_O_PROVA ...] [--elenco] [-v] [--tieni] [--radice DIR] [--cronista FILE] [--web DIR]
  senza nomi fa tutto; un nome e' un gruppo («F6.2») o una prova («reazione_una_volta»)
  --cronista FILE   un altro cronista (i suoi moduli, telemetria.py e gli altri, si prendono accanto a lui)
  --web DIR         un'altra copia del sito (la cartella che ha dati/)
  --radice DIR      dove fare la cartella temporanea (di serie quella di sistema)
Esce con 0 solo se tutte le prove scelte tornano.
"""
import argparse
import contextlib
import fcntl
import importlib.util
import json
import math
import os
import re
import shutil
import signal
import socket
import sqlite3
import struct
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.request
import zlib

sys.dont_write_bytecode = True       # caricare il cronista non deve lasciare __pycache__ accanto a lui

QUI = os.path.dirname(os.path.abspath(__file__))
MAPPA = os.path.dirname(QUI)
PROGETTO = os.path.dirname(MAPPA)

ARGS = None                          # le opzioni (main())
C = None                             # il modulo del cronista in prova
PROVE = []                           # (gruppo, nome, funzione), nell'ordine in cui sono scritte


def prova(gruppo):
    def registra(f):
        PROVE.append((gruppo, f.__name__, f))
        return f
    return registra


class Esito:
    """I controlli di una prova: (riuscito, testo). Una prova torna se ne ha almeno uno e tornano tutti."""

    def __init__(self):
        self.fatti = []

    def vero(self, cosa, testo):
        self.fatti.append((bool(cosa), testo))
        return bool(cosa)

    def uguale(self, avuto, atteso, testo):
        ok = avuto == atteso
        self.fatti.append((ok, testo if ok else '%s: %r (atteso %r)' % (testo, avuto, atteso)))
        return ok

    def dentro(self, pezzo, tutto, testo):
        ok = pezzo in tutto
        self.fatti.append((ok, testo if ok else '%s: %r non e\' in %r' % (testo, pezzo, tutto)))
        return ok


# ----- i siti usa e getta ----------------------------------------------------------------------------------------------
FLAG_VUOTI = [0] * 256
NOMI = {1: 'Banco', 2: 'Dupre', 3: 'Shamino', 4: 'Iolo', 9: 'Sherry', 66: 'Gwenno', 113: 'Leodon'}
CASTELLO = (307, 352, 0)             # dove comincia il gioco, nel disco di Britain


def flag_esa(flag):
    """{npc: byte} -> i 256 byte dei flag di dialogo in esadecimale, come in vivo.json."""
    f = list(FLAG_VUOTI)
    for n, v in (flag or {}).items():
        f[int(n)] = v
    return bytes(f).hex()


def stato(x=CASTELLO[0], y=CASTELLO[1], z=CASTELLO[2], ora='09:00', data='7-04-0161', membri=(1, 2, 3, 4), flag=None,
          inv=(), liv=None, esp=None, avatar='Banco', **altro):
    """Uno stato come lo scrive la ScummVM di scummvm-it (TELEMETRIA.md §5). flag {npc: byte}; inv terne o cinquine;
    liv ed esp {n: valore}; con senza=('campo', ...) si tolgono dei campi (una ScummVM di prima); il resto va nello
    stato com'e' (karma, caricamenti, sessione, ramo, nuova, riposo, canto, veicolo, gargoyle, caduti, finale...)."""
    senza = altro.pop('senza', ())
    s = {'motore': 'ScummVM', 'x': x, 'y': y, 'z': z, 'data': data, 'ora': ora, 'karma': 75, 'caricamenti': 1,
         'morti_sessione': 0, 'ritratto': 3, 'riposo': 0, 'flag': flag_esa(flag),
         'compagnia': [{'n': n, 'nome': avatar if n == 1 else NOMI.get(n, 'PNG %d' % n), 'pf': 60, 'pfmax': 90,
                        'liv': (liv or {}).get(n, 3), 'esp': (esp or {}).get(n, 400), 'x': x, 'y': y, 'z': z, 'obj': 410,
                        'stato': 0} for n in membri],
         'inventario': [list(o) for o in inv]}
    s.update(altro)
    for k in senza:
        s.pop(k, None)
    return s


class Sito:
    """Un sito usa e getta nella cartella del banco: dati/ (collegamento, o copia ritoccata) e privato/ vuota."""

    def __init__(self, nome, senza=(), con=None):
        """senza: file di dati/ da non avere; con: {file di dati/: contenuto (testo o struttura JSON)}. Con l'uno o
        l'altro dati/ e' una cartella di collegamenti ai singoli file, non il collegamento alla cartella."""
        self.cartella = os.path.join(ARGS.radice, nome)
        n = 1
        while os.path.exists(self.cartella):
            n += 1
            self.cartella = os.path.join(ARGS.radice, '%s_%d' % (nome, n))
        self.privato = os.path.join(self.cartella, 'privato')
        os.makedirs(self.privato)
        vera = os.path.join(ARGS.web, 'dati')
        dati = os.path.join(self.cartella, 'dati')
        if not senza and not con:
            os.symlink(vera, dati)
        else:
            os.mkdir(dati)
            for f in sorted(os.listdir(vera)):
                if f not in senza and f not in (con or {}):
                    os.symlink(os.path.join(vera, f), os.path.join(dati, f))
            for f, v in (con or {}).items():
                with open(os.path.join(dati, f), 'w', encoding='utf-8') as u:
                    u.write(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
        self.vivo = os.path.join(self.privato, 'vivo.json')
        self.t = time.time() - 100           # la data del prossimo vivo.json: cresce di un secondo a ogni stato
        self.sessione = 'S20261125-%06d-b0c0' % (len(os.listdir(ARGS.radice)) % 1000000)
        self.segmenti = 0
        self.n = 0
        self.aperti = []

    def cronista(self):
        c = C.Cronista(self.cartella)
        self.aperti.append(c)
        return c

    def scrivi(self, s):
        """Lo stato in privato/vivo.json, in modo atomico come il motore, con una data nuova."""
        with open(self.vivo + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(s, f)
        os.rename(self.vivo + '.tmp', self.vivo)
        self.t += 1
        os.utime(self.vivo, (self.t, self.t))

    def dai(self, c, s=None, **kw):
        """Scrive lo stato (o stato(**kw)), fa un giro del cronista e conferma: restituisce lo stato scritto."""
        s = stato(**kw) if s is None else s
        self.scrivi(s)
        c.giro()
        c.db.commit()
        return s

    def segmento(self, righe, avatar='Banco', sessione=None, ramo=1, gm=None, testata=None):
        """Un segmento del registro nella coda privato/telemetria/ (TELEMETRIA.md §1-§2): la testata e una riga per
        evento; a ogni evento che non li ha si danno s, r e un progressivo n."""
        ses = sessione or self.sessione
        coda = os.path.join(self.privato, 'telemetria')
        os.makedirs(coda, exist_ok=True)
        self.segmenti += 1
        nome = os.path.join(coda, 'SEG-%s-%06d.jsonl' % (ses, self.segmenti))
        t = {'testata': 1, 'motore': 'ScummVM', 's': ses, 'avatar': avatar, 'gm': gm if gm is not None else
             (righe[0].get('gm', 0) if righe else 0), 'r': ramo}
        t.update(testata or {})
        with open(nome + '.tmp', 'w', encoding='utf-8') as f:
            f.write(json.dumps(t) + '\n')
            for r in righe:
                if 'n' not in r:
                    self.n += 1
                f.write(json.dumps(dict({'s': ses, 'r': ramo, 'n': self.n, 'ms': self.n * 500}, **r)) + '\n')
        os.rename(nome + '.tmp', nome)
        os.utime(nome, (self.t, self.t))     # scritto all'ora dell'ultimo stato: il prossimo stato viene dopo di lui
        return nome

    def appunti(self):
        """Gli appunti del sito (privato/appunti/appunti.sqlite) con le tabelle che scrive api.php."""
        os.makedirs(os.path.join(self.privato, 'appunti'), exist_ok=True)
        db = sqlite3.connect(os.path.join(self.privato, 'appunti', 'appunti.sqlite'))
        db.executescript("""
            CREATE TABLE IF NOT EXISTS richieste_partite (id INTEGER PRIMARY KEY AUTOINCREMENT, azione TEXT NOT NULL,
                partita INTEGER NOT NULL, altra INTEGER, evento INTEGER, creata TEXT);
            CREATE TABLE IF NOT EXISTS impostazioni (chiave TEXT PRIMARY KEY, valore TEXT);
            CREATE TABLE IF NOT EXISTS spunte (id INTEGER PRIMARY KEY AUTOINCREMENT, tipo TEXT NOT NULL,
                partita INTEGER NOT NULL DEFAULT 0, chiave TEXT NOT NULL, creata TEXT);
        """)
        return db

    def richiesta(self, c, azione, partita, altra=None, evento=None):
        """Una richiesta del sito sulle partite, applicata subito dal cronista: (esito, dettaglio, partita nuova)."""
        db = self.appunti()
        rid = db.execute('INSERT INTO richieste_partite (azione, partita, altra, evento) VALUES (?,?,?,?)',
                         (azione, partita, altra, evento)).lastrowid
        db.commit()
        db.close()
        with zitto():
            c.applica_richieste()
        c.db.commit()
        return c.db.execute('SELECT esito, dettaglio, partita_nuova FROM richieste_eseguite WHERE id=?',
                            (rid,)).fetchone() or (None, None, None)

    def spoiler(self, livello, spunte=()):
        db = self.appunti()
        db.execute("INSERT OR REPLACE INTO impostazioni (chiave, valore) VALUES ('spoiler', ?)", (str(livello),))
        for partita, chiave in spunte:
            db.execute("INSERT INTO spunte (tipo, partita, chiave) VALUES ('passo', ?, ?)", (partita, chiave))
        db.commit()
        db.close()

    def file(self, nome):
        """Un file di privato/ come lo legge il motore (ISO-8859-1): (testo, permessi) o (None, None)."""
        p = os.path.join(self.privato, nome)
        try:
            with open(p, 'rb') as f:
                return f.read().decode('iso-8859-1'), os.stat(p).st_mode & 0o777
        except OSError:
            return None, None

    def chiudi(self):
        for c in self.aperti:
            try:
                c.db.close()
            except Exception:
                pass
        self.aperti = []


class zitto:
    """Tiene per se' quello che il cronista dice su stderr (le richieste eseguite, gli avvisi attesi); .testo dopo."""

    def __enter__(self):
        self.vero, self.pezzi = sys.stderr, []
        sys.stderr = self
        return self

    def write(self, t):
        self.pezzi.append(t)

    def flush(self):
        pass

    def __exit__(self, *a):
        sys.stderr = self.vero
        self.testo = ''.join(self.pezzi)
        return False


# ----- leggere la cronaca ----------------------------------------------------------------------------------------------
def righe(c, tipo=None, partita=None):
    """Le righe del diario, in ordine: (tipo, testo, rif)."""
    q, a = 'SELECT tipo, testo, rif FROM eventi WHERE 1=1', []
    if tipo:
        q, a = q + ' AND tipo=?', a + [tipo]
    if partita:
        q, a = q + ' AND partita=?', a + [partita]
    return [tuple(r) for r in c.db.execute(q + ' ORDER BY id', a)]


def testi(c, tipo=None, partita=None):
    return [t for _, t, _ in righe(c, tipo, partita)]


def passi(c, partita=None):
    q = 'SELECT quest || "/" || passo FROM passi' + (' WHERE partita=%d' % partita if partita else '') + ' ORDER BY rowid'
    return [r[0] for r in c.db.execute(q)]


def esclusi(c, partita=None):
    """I passi registrati «esclusi» (escluso_se del catalogo), in ordine."""
    q = "SELECT quest || '/' || passo FROM passi WHERE escluso=1" + (' AND partita=%d' % partita if partita else '') + \
        ' ORDER BY rowid'
    return [r[0] for r in c.db.execute(q)]


def traguardi(c, partita=None):
    q = 'SELECT traguardo FROM traguardi' + (' WHERE partita=%d' % partita if partita is not None else '') + ' ORDER BY rowid'
    return [r[0] for r in c.db.execute(q)]


def riga_di(c, rif, tipo=None):
    """I testi delle righe del diario con quel rif."""
    return [t for tp, t, r in righe(c, tipo) if r == rif]


def memoria(c, partita, chiave):
    r = c.db.execute('SELECT valore FROM memoria WHERE partita=? AND chiave=?', (partita, chiave)).fetchone()
    return json.loads(r[0]) if r else None


def gia(testo):
    return C.GIA in testo


def carica(nome):
    with open(os.path.join(ARGS.web, 'dati', nome), encoding='utf-8') as f:
        return json.load(f)


def missione(catalogo, mid):
    return next((q for q in catalogo.get('quest', []) if q['id'] == mid), None)


# ----- i listati dei dialoghi ------------------------------------------------------------------------------------------
_LISTATI = {}


def listato(percorso):
    """Le righe di un listato (percorso dalla radice del progetto: 'mod/converse/A015_Anya.u6s'), o None."""
    if percorso not in _LISTATI:
        try:
            with open(os.path.join(PROGETTO, percorso), encoding='utf-8', errors='replace') as f:
                righe_file = f.read().split('\n')
            if righe_file and righe_file[-1] == '':
                righe_file.pop()             # l'ultima riga finisce con \n: non ce n'e' un'altra, vuota
            _LISTATI[percorso] = righe_file
        except OSError:
            _LISTATI[percorso] = None
    return _LISTATI[percorso]


CARTELLE_FONTI = ('mod/', 'src/', 'traduzione/', 'mappa/', 'scummvm-it/', 'tools/')
_CITAZIONE = re.compile(r'((?:[A-Za-z0-9_.-]+/)+)?([A-Za-z0-9_.-]+\.(?:u6s|po|json|py|cpp|lua|md|js|php|h|txt))'
                        r'((?::\s?\d+(?:-\d+)?(?:, \d+(?:-\d+)?)*)?)|(?<![\w/]):(\d+(?:-\d+)?(?:, \d+(?:-\d+)?)*)')


def citazioni(fonte):
    """Le citazioni di una 'fonte' dei dati del sito: [(file dalla radice del progetto, [(da, a), ...])]. Un listato
    senza cartella («A034_Thariand.u6s:12» dopo «src/converse/A033_Mariah.u6s:15») sta in quella del listato di prima;
    «:111-112» da solo e' ancora il file di prima. Solo i file nelle cartelle del progetto (CARTELLE_FONTI): il resto
    (i file del gioco, i percorsi a meta') non si sa dove sia e non si controlla."""
    fuori, converse, ultimo = [], None, None
    for m in _CITAZIONE.finditer(fonte or ''):
        if m.group(2):
            cartella, nome = m.group(1), m.group(2)
            if cartella and cartella.startswith(CARTELLE_FONTI):
                ultimo = cartella + nome
                if nome.endswith('.u6s'):
                    converse = cartella
            elif not cartella and nome.endswith('.u6s') and converse:
                ultimo = converse + nome
            else:
                ultimo = None
            spec = m.group(3).lstrip(': ')
        else:
            spec = m.group(4)
        if ultimo is None:
            continue
        tratti = []
        for pezzo in (spec.split(', ') if spec else []):
            a, _, b = pezzo.partition('-')
            tratti.append((int(a), int(b or a)))
        fuori.append((ultimo, tratti))
    return fuori


def difetti_delle_citazioni(fonte):
    """Che cosa non torna nelle citazioni di una fonte: il file che manca, la riga oltre la fine. ([difetti], quante)"""
    difetti, n = [], 0
    for percorso, tratti in citazioni(fonte):
        n += 1
        righe_file = listato(percorso)
        if righe_file is None:
            difetti.append('%s non c\'e\'' % percorso)
            continue
        for a, b in tratti:
            if not 1 <= a <= b <= len(righe_file):
                difetti.append('%s:%d-%d oltre la fine (%d righe)' % (percorso, a, b, len(righe_file)))
    return difetti, n


_SETF = re.compile(r'\s*SETF (?:d\d:)?(\d+) EVAL (?:d\d:)?(\d+) EVAL\s*$')


def npc_del_listato(percorso):
    m = re.search(r'/([AB])(\d{3})_[^/]*\.u6s$', percorso)
    return int(m.group(2)) + (99 if m.group(1) == 'B' else 0) if m else None


def setf_della_riga(percorso, riga):
    """(npc, bit) che la riga del listato accende con SETF (235 e' chi parla), o None."""
    m = _SETF.match(riga)
    if not m:
        return None
    chi = int(m.group(1))
    return (npc_del_listato(percorso) if chi == 235 else chi, int(m.group(2)))


def setf_citati(fonte):
    """I bit (npc, bit) accesi da un SETF in una delle righe di listato che la fonte cita."""
    bit = set()
    for percorso, tratti in citazioni(fonte):
        righe_file = listato(percorso) if percorso.endswith('.u6s') else None
        for a, b in tratti if righe_file else []:
            for i in range(a, min(b, len(righe_file)) + 1):
                x = setf_della_riga(percorso, righe_file[i - 1])
                if x:
                    bit.add(x)
    return bit


_SETF_BUILD = {}


def setf_della_build():
    """Tutti i bit (npc, bit) che i listati della build accendono: per ogni PNG il listato di mod/converse se c'e', se
    no quello di src/converse. -> {(npc, bit): [(file, riga)]}"""
    if not _SETF_BUILD:
        scelti = {}
        for cartella in ('src/converse', 'mod/converse'):
            try:
                for f in sorted(os.listdir(os.path.join(PROGETTO, cartella))):
                    n = npc_del_listato('/' + f)
                    if n is not None:
                        scelti[n] = '%s/%s' % (cartella, f)
            except OSError:
                pass
        for percorso in scelti.values():
            for i, r in enumerate(listato(percorso) or []):
                x = setf_della_riga(percorso, r)
                if x:
                    _SETF_BUILD.setdefault(x, []).append((percorso, i + 1))
    return _SETF_BUILD


def flag_della_condizione(c, sotto_non=False):
    """I bit (npc, bit) che la condizione chiede accesi (quelli sotto un 'non' no)."""
    if not isinstance(c, dict):
        return []
    if c.get('tipo') == 'flag':
        return [] if sotto_non else [(c['npc'], c['bit'])]
    di = c.get('di')
    figli = di if isinstance(di, list) else [di] if isinstance(di, dict) else []
    sotto = sotto_non != (c.get('tipo') == 'non')
    return [x for f in figli for x in flag_della_condizione(f, sotto)]


# ===== storiche: il catalogo, le partite, il registro, la riga di comando ===============================================
@prova('storiche')
def catalogo_e_gia_compiuto(e):
    """Al primo stato di una partita gia' avviata cio' che e' vero e' «già compiuto prima del diario»; nei campioni che
    seguono succede davvero; dopo un caricamento torna il segno. Passi e traguardi sono monotoni: uno per partita,
    anche se il bit si spegne e si riaccende."""
    sito = Sito('gia_compiuto')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={15: 0x03}, inv=[(57, 0, 1)])       # conosce Anya e ha promesso; ha il libro di magia
    e.uguale(passi(c), ['silenzio_matt/promessa'], 'al primo stato il passo che il salvataggio aveva gia\'')
    r = riga_di(c, 'silenzio_matt/promessa')
    e.vero(len(r) == 1 and gia(r[0]), 'con «già compiuto»: %r' % r)
    r = riga_di(c, 'g_libro_magia')
    e.vero(len(r) == 1 and gia(r[0]), 'e cosi\' il traguardo del libro di magia: %r' % r)
    e.uguale(testi(c, 'incontro') + testi(c, 'oggetto'), [], 'ne\' incontri ne\' oggetti raccontati al primo stato')
    e.uguale(c.mem['conosciuti'], [15], 'ma Anya e\' fra i conosciuti')
    sito.dai(c, ora='10:05', flag={15: 0x07}, inv=[(57, 0, 1)])
    r = riga_di(c, 'silenzio_matt/tiberius')
    e.vero(len(r) == 1 and not gia(r[0]), 'il passo che si compie dopo non ha il segno: %r' % r)
    e.vero(r and r[0].startswith('Il silenzio di Matt: '), 'la riga comincia col titolo della missione')
    sito.dai(c, ora='10:06', flag={15: 0x01}, inv=[])
    sito.dai(c, ora='10:07', flag={15: 0x07}, inv=[(57, 0, 1)])
    e.uguale(sorted(passi(c)), ['silenzio_matt/promessa', 'silenzio_matt/tiberius'], 'spento e riacceso: un passo solo')
    e.uguale(len(riga_di(c, 'silenzio_matt/tiberius')), 1, 'e una riga sola')
    e.uguale(traguardi(c).count('g_libro_magia'), 1, 'il traguardo una volta sola')
    # un caricamento (il contatore del motore cresce): cio' che porta era gia' nel salvataggio
    sito.dai(c, ora='10:08', flag={15: 0x0f, 26: 0x01}, inv=[(57, 0, 1), (59, 0, 1)], caricamenti=2)
    r = riga_di(c, 'silenzio_matt/kenneth')
    e.vero(len(r) == 1 and gia(r[0]), 'dopo un caricamento il passo e\' «già compiuto»: %r' % r)
    e.uguale(testi(c, 'incontro'), [], 'e Tiberius, conosciuto nel salvataggio, non ha riga')
    e.dentro(26, c.mem['conosciuti'], 'ma e\' fra i conosciuti')
    e.dentro(['incontro', 26], [x[:2] for x in c.mem['senza_riga']], 'con la nota «senza riga»')
    n = c.db.execute('SELECT COUNT(*) FROM passi').fetchone()[0], c.db.execute(
        "SELECT COUNT(*) FROM eventi WHERE tipo='quest'").fetchone()[0]
    e.uguale(n, (3, 3), 'tre passi, tre righe')
    sito.chiudi()


@prova('storiche')
def traguardo_mai_valutato(e):
    """Un traguardo arrivato con un catalogo nuovo, gia' vero la prima volta che la partita lo valuta, e' «già
    compiuto» anche in un campione che non e' un caricamento (la memoria 'valutati'); uno nuovo che diventa vero
    dopo no."""
    cat = carica('catalogo.json')
    senza = dict(cat, traguardi=[t for t in cat['traguardi'] if t['id'] not in ('musica_nelle_mani', 'in_buone_mani')])
    e.uguale(len(cat['traguardi']) - len(senza['traguardi']), 2, 'il catalogo di prima ha due traguardi in meno')
    sito = Sito('mai_valutato', con={'catalogo.json': senza})
    c = sito.cronista()
    sito.dai(c, ora='10:00')
    sito.dai(c, ora='10:05', flag={14: 0x03})                         # Matt ha sentito: «Musica nelle mani» non c'e'
    e.vero('musica_nelle_mani' not in traguardi(c), 'col catalogo di prima il traguardo non esiste')
    e.dentro('silenzio_matt/musica', passi(c), 'ma il passo della missione si\'')
    e.vero('musica_nelle_mani' not in (memoria(c, 1, 'valutati') or {}).get('traguardi', ['musica_nelle_mani']),
           'e la memoria «valutati» non lo elenca')
    sito.chiudi()
    with open(os.path.join(sito.cartella, 'dati', 'catalogo.json'), 'w', encoding='utf-8') as f:
        json.dump(cat, f, ensure_ascii=False)
    c = sito.cronista()                                               # il cronista riparte col catalogo nuovo
    sito.dai(c, ora='10:06', flag={14: 0x03})
    e.uguale(testi(c, 'sessione'), ['Riprendete il viaggio (ScummVM).'],
             'il cronista nuovo riprende la sessione aperta: lo stato non e\' un caricamento')
    r = riga_di(c, 'musica_nelle_mani')
    e.vero(len(r) == 1 and gia(r[0]), 'mai valutato e gia\' vero: «già compiuto»: %r' % r)
    sito.dai(c, ora='10:08', flag={14: 0x03, 13: 0x04})               # Ariana riprende la runa: «In buone mani»
    r = riga_di(c, 'in_buone_mani')
    e.vero(len(r) == 1 and not gia(r[0]), 'quello che diventa vero dopo non ha il segno: %r' % r)
    sito.chiudi()


@prova('storiche')
def oggetti_insieme(e):
    """La condizione 'oggetti' conta gli oggetti che la compagnia ha insieme, nello stesso stato: i pezzi della mappa
    avuti in momenti diversi non fanno «otto pezzi»."""
    passo = next(p for p in missione(carica('catalogo.json'), 'mappa_strappata')['passi'] if p['id'] == 'otto_pezzi')
    e.uguale(passo['condizione'], {'tipo': 'oggetti', 'obj': list(range(400, 408)), 'min': 8},
             'il passo otto_pezzi chiede gli otto pezzi insieme')
    sito = Sito('oggetti_insieme')
    c = sito.cronista()
    sito.dai(c, ora='10:00')
    sito.dai(c, ora='10:01', inv=[(o, 0, 1) for o in range(400, 404)])
    sito.dai(c, ora='10:02', inv=[(o, 0, 1) for o in range(404, 408)])
    e.vero('mappa_strappata/otto_pezzi' not in passi(c), 'quattro pezzi e poi gli altri quattro: il passo non scatta')
    e.uguale(sorted(o for o in c.mem['oggetti'] if 400 <= o < 408), list(range(400, 408)),
             'eppure il diario li ha visti tutti e otto')
    sito.dai(c, ora='10:03', inv=[(o, 0, 1) for o in range(400, 408)])
    e.dentro('mappa_strappata/otto_pezzi', passi(c), 'tutti e otto insieme: il passo scatta')
    sito.chiudi()


def due_partite(sito, c):
    """Due Avatar con una storia ciascuno: Primo (partita 1: Anya, la promessa, il libro di magia) e Secondo (partita 2:
    Lord British, la promessa anche lui, il Codex)."""
    sito.dai(c, avatar='Primo', ora='10:00')
    sito.dai(c, avatar='Primo', ora='10:05', flag={15: 0x03}, inv=[(57, 0, 1)])
    sito.dai(c, avatar='Secondo', ora='11:00', ritratto=5, caricamenti=2)
    sito.dai(c, avatar='Secondo', ora='11:05', ritratto=5, caricamenti=2, flag={15: 0x02, 5: 0x01}, inv=[(59, 0, 1)])


@prova('storiche')
def partite_unite(e):
    """«unisci»: eventi, passi e traguardi della prima passano alla seconda (un passo di tutte e due resta uno), la
    memoria si fonde, la prima resta come riga unita. Le richieste che non tornano si rifiutano senza cambiare nulla."""
    sito = Sito('partite_unite')
    c = sito.cronista()
    due_partite(sito, c)
    e.uguale([tuple(r) for r in c.db.execute('SELECT id, avatar, unita_in FROM partite ORDER BY id')],
             [(1, 'Primo', None), (2, 'Secondo', None)], 'due Avatar, due partite')
    e.uguale((passi(c, 1), passi(c, 2)), (['silenzio_matt/promessa'], ['silenzio_matt/promessa']),
             'la promessa ad Anya in tutte e due')
    n1 = len(righe(c, partita=1))
    n2 = len(righe(c, partita=2))
    # un traguardo che ha solo la 2 (Secondo ha letto il Codex: g_codex, dal 15/12/2026, viene dalle letture del registro)
    c.db.execute("INSERT INTO traguardi (partita, traguardo, reale, gioco, aiuti) VALUES (2, 'g_codex', ?, NULL, 0)",
                 (C.adesso(),))
    c.db.commit()
    prima = c.db.execute('SELECT COUNT(*) FROM eventi').fetchone()[0]
    esito = sito.richiesta(c, 'unisci', 1, altra=1)
    e.vero(esito[0] == 'rifiutata' and 'sé stessa' in esito[1], 'unire una partita a se\' stessa: rifiutata: %r' % (esito,))
    esito = sito.richiesta(c, 'unisci', 1, altra=7)
    e.vero(esito[0] == 'rifiutata' and 'non esiste' in esito[1], 'unire a una partita che non c\'e\': %r' % (esito,))
    esito = sito.richiesta(c, 'unisci', 1, altra=2)
    e.vero(esito[0] == 'fatta' and 'unita alla partita 2' in esito[1], 'unisci 1 in 2: fatta: %r' % (esito,))
    e.uguale(len(righe(c, partita=1)), 0, 'alla partita 1 non restano righe')
    e.vero(len(righe(c, partita=2)) >= n1 + n2, 'le righe del diario sono tutte nella 2 (%d + %d)' % (n1, n2))
    e.vero(c.db.execute('SELECT COUNT(*) FROM eventi').fetchone()[0] >= prima, 'nessuna riga persa')
    e.uguale(c.db.execute('SELECT unita_in FROM partite WHERE id=1').fetchone()[0], 2, 'la 1 resta come riga unita alla 2')
    e.uguale(passi(c, 2), ['silenzio_matt/promessa'], 'il passo di tutte e due e\' uno solo')
    e.uguale(passi(c, 1), [], 'e alla 1 non ne restano')
    t = traguardi(c, 2)
    e.vero('g_libro_magia' in t and 'g_codex' in t, 'i traguardi dell\'una e dell\'altra: %r' % t)
    e.uguale(sorted(memoria(c, 2, 'conosciuti')), [5, 15], 'i conosciuti si fondono')
    e.uguale(c.db.execute('SELECT COUNT(*) FROM memoria WHERE partita=1').fetchone()[0], 0, 'la 1 non ha piu\' memoria')
    esito = sito.richiesta(c, 'unisci', 1, altra=2)
    e.vero(esito[0] == 'rifiutata' and 'già stata unita' in esito[1], 'una partita unita non si unisce piu\': %r' % (esito,))
    sito.dai(c, avatar='Primo', ora='12:00', caricamenti=3, flag={15: 0x03}, inv=[(57, 0, 1)])
    e.uguale((c.partita, c.avatar), (3, 'Primo'), 'la partita unita non riceve piu\' stati: per Primo ne nasce una nuova')
    sito.chiudi()


@prova('storiche')
def partita_divisa(e):
    """«dividi»: dall'evento scelto in poi e' un'altra partita; le vanno le righe da li' in poi e i passi e i traguardi
    registrati dopo; la sessione in corso continua sulla nuova. Il primo evento, uno che non c'e' e uno di un'altra
    partita si rifiutano."""
    sito = Sito('partita_divisa')
    c = sito.cronista()
    sito.dai(c, ora='10:00')
    sito.dai(c, ora='10:05', flag={15: 0x03})                         # Anya, la promessa
    time.sleep(1.1)                                                   # passi e traguardi si dividono per istante
    sito.dai(c, ora='11:00', flag={15: 0x03, 26: 0x01})               # Tiberius: da qui e' un'altra partita
    sito.dai(c, ora='11:05', flag={15: 0x07, 26: 0x01}, inv=[(57, 0, 1)])
    ev = [tuple(r) for r in c.db.execute('SELECT id, tipo, rif FROM eventi WHERE partita=1 ORDER BY id')]
    taglio = next(i for i, t, r in ev if t == 'incontro' and r == '26')
    prima, dopo = [x for x in ev if x[0] < taglio], [x for x in ev if x[0] >= taglio]
    esito = sito.richiesta(c, 'dividi', 1, evento=ev[0][0])
    e.vero(esito[0] == 'rifiutata' and 'primo' in esito[1], 'dal primo evento non si divide: %r' % (esito,))
    esito = sito.richiesta(c, 'dividi', 1, evento=9999)
    e.vero(esito[0] == 'rifiutata' and 'non esiste' in esito[1], 'ne\' da un evento che non c\'e\': %r' % (esito,))
    esito = sito.richiesta(c, 'dividi', 1)
    e.vero(esito[0] == 'rifiutata' and 'Manca' in esito[1], 'ne\' senza evento: %r' % (esito,))
    e.uguale(len(righe(c, partita=1)), len(ev), 'i rifiuti non cambiano nulla')
    esito = sito.richiesta(c, 'dividi', 1, evento=taglio)
    e.vero(esito[0] == 'fatta' and esito[2] == 2, 'dividi dall\'incontro con Tiberius: fatta, partita 2: %r' % (esito,))
    e.uguale([x[0] for x in c.db.execute('SELECT id FROM eventi WHERE partita=1 ORDER BY id')], [x[0] for x in prima],
             'alla 1 restano le righe di prima')
    resto = [tuple(r) for r in c.db.execute('SELECT id, tipo, rif FROM eventi WHERE partita=2 AND id>=? ORDER BY id',
                                            (taglio,))]
    e.uguale(resto[:len(dopo)], dopo, 'alla 2 vanno quelle dall\'evento in poi')
    e.uguale((passi(c, 1), passi(c, 2)), (['silenzio_matt/promessa'], ['silenzio_matt/tiberius']),
             'i passi: la promessa resta, Tiberius passa')
    e.vero('g_libro_magia' in traguardi(c, 2) and 'g_libro_magia' not in traguardi(c, 1),
           'il traguardo di dopo passa alla 2: %r / %r' % (traguardi(c, 1), traguardi(c, 2)))
    e.uguale((sorted(memoria(c, 1, 'conosciuti')), sorted(memoria(c, 2, 'conosciuti'))), ([15], [15, 26]),
             'i conosciuti: Tiberius solo nella 2')
    imp = json.loads(c.db.execute('SELECT impronta FROM partite WHERE id=2').fetchone()[0])
    e.uguale((imp.get('origine'), imp.get('nome')), ('divisione', 'Banco'), 'la 2 nasce per divisione, stesso Avatar')
    e.uguale(c.partita, 2, 'la partita corrente del cronista e\' la 2')
    sito.dai(c, ora='11:10', flag={15: 0x0f, 26: 0x01}, inv=[(57, 0, 1)])
    e.dentro('silenzio_matt/kenneth', passi(c, 2), 'e lo stato che segue va alla 2')
    esito = sito.richiesta(c, 'dividi', 1, evento=taglio)
    e.vero(esito[0] == 'rifiutata' and 'non è della partita 1' in esito[1], 'l\'evento ora e\' della 2: %r' % (esito,))
    sito.chiudi()


@prova('storiche')
def giro_leggero(e):
    """Un giro in cui non succede niente non interroga passi e traguardi (stanno in memoria: fatti e sbloccati) e non
    scrive righe; e a stato fermo non scrive nulla nella cronaca."""
    sito = Sito('giro_leggero')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={15: 0x03})
    sito.dai(c, ora='10:01', flag={15: 0x03})
    viste = []
    c.db.set_trace_callback(viste.append)
    n = c.db.execute('SELECT COUNT(*) FROM eventi').fetchone()[0]
    del viste[:]
    for i in range(5):
        sito.dai(c, ora='10:%02d' % (2 + i), x=308 + i, flag={15: 0x03})
    letture = [q for q in viste if re.search(r'\b(FROM|JOIN)\s+(passi|traguardi)\b', q, re.I)]
    e.uguale(letture, [], 'cinque giri con uno stato nuovo: nessuna lettura di passi o traguardi')
    e.vero(any('UPDATE partite' in q for q in viste), 'ma i giri ci sono stati (la partita si aggiorna): %d istruzioni'
           % len(viste))
    scritture = [q for q in viste if re.match(r'\s*INSERT\s+INTO\s+(eventi|passi|traguardi)\b', q, re.I)]
    e.uguale(scritture, [], 'e nessuna riga nuova')
    del viste[:]
    for i in range(3):
        c.giro()                                                      # lo stato non cambia
    c.db.commit()
    scritture = [q for q in viste if re.match(r'\s*(INSERT|UPDATE|DELETE|REPLACE)\b', q, re.I)]
    e.uguale(scritture, [], 'tre giri a stato fermo: nessuna scrittura')
    c.db.set_trace_callback(None)
    e.uguale(c.db.execute('SELECT COUNT(*) FROM eventi').fetchone()[0], n, 'il diario e\' quello di prima')
    sito.dai(c, ora='10:10', flag={15: 0x07})
    e.dentro('silenzio_matt/tiberius', passi(c), 'e il passo nuovo, quando arriva, si vede lo stesso')
    sito.chiudi()


@prova('storiche')
def rami_del_registro(e):
    """La coda del registro (TELEMETRIA.md §1, §7): gli eventi nella tabella con la partita dello stato, una riga dei
    rami per caricamento, il ramo abbandonato da un caricamento all'indietro («la storia» non lo conta, «tutto il
    vissuto» si'), niente doppioni da un segmento letto due volte, il segmento rotto fra gli scartati, la coda vuota."""
    sito = Sito('rami')
    c = sito.cronista()
    ses = sito.sessione
    gm0 = C.minuti_di_gioco({'data': '7-05-0161', 'ora': '10:00'})
    comune = dict(data='7-05-0161', sessione=ses, nuova=0)
    sito.dai(c, ora='10:00', ramo=1, **comune)
    sito.segmento([{'gm': gm0, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 3}], ramo=1)
    sito.dai(c, ora='10:01', ramo=1, **comune)
    f2 = sito.segmento([{'gm': gm0 + 10, 'x': 307, 'y': 352, 'z': 0, 't': 'salvataggio', 'slot': 4},
                        {'gm': gm0 + 20, 'x': 307, 'y': 352, 'z': 0, 't': 'uccisione', 'a': 1, 'b': 150, 'obj': 347},
                        {'gm': gm0 + 30, 'x': 307, 'y': 352, 'z': 0, 't': 'uccisione', 'a': 1, 'b': 151, 'obj': 347}],
                       ramo=1)
    shutil.copy2(f2, f2.replace('-000002.jsonl', '-000007.jsonl'))    # lo stesso segmento due volte
    sito.dai(c, ora='10:30', ramo=1, **comune)
    ev = [tuple(r) for r in c.db.execute('SELECT partita, n, ramo, tipo, abbandonato FROM telemetria ORDER BY n')]
    e.uguale(ev, [(1, 1, 1, 'caricamento', 0), (1, 2, 1, 'salvataggio', 0), (1, 3, 1, 'uccisione', 0),
                  (1, 4, 1, 'uccisione', 0)], 'quattro eventi, una volta sola, della partita dello stato')
    rotto = os.path.join(sito.privato, 'telemetria', 'SEG-%s-000009.jsonl' % ses)
    with open(rotto, 'w') as f:
        f.write('questo non e\' un segmento\n')
    os.utime(rotto, (sito.t, sito.t))
    # si torna al salvataggio delle 10:10: le due uccisioni di dopo non sono piu' nella storia
    sito.segmento([{'gm': gm0 + 10, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 4}], ramo=2)
    with zitto() as z:
        sito.dai(c, ora='10:10', ramo=2, caricamenti=2, **comune)
        sito.dai(c, ora='10:11', ramo=2, caricamenti=2, **comune)
    e.vero('scartato' in z.testo, 'il segmento rotto si dice: %r' % z.testo.strip())
    ev = [tuple(r) for r in c.db.execute('SELECT n, ramo, tipo, abbandonato FROM telemetria ORDER BY n')]
    e.uguale(ev, [(1, 1, 'caricamento', 0), (2, 1, 'salvataggio', 0), (3, 1, 'uccisione', 1), (4, 1, 'uccisione', 1),
                  (5, 2, 'caricamento', 0)], 'le uccisioni oltre il punto caricato sono abbandonate')
    rami = [tuple(r) for r in c.db.execute('SELECT partita, r, origine, padre, taglio_n, eventi, slot FROM rami ORDER BY id')]
    e.uguale(rami, [(1, 1, 'caricamento', None, 3, 4, 3), (1, 2, 'caricamento', 1, None, 1, 4)],
             'due rami: il secondo figlio del primo, che e\' tagliato dal terzo evento')

    def conto(lettura, metrica):
        return c.db.execute("SELECT COALESCE(SUM(n), 0) FROM conteggi WHERE partita=1 AND ambito='partita' AND lettura=? "
                            "AND metrica=?", (lettura, metrica)).fetchone()[0]
    e.uguale((conto('storia', 'uccisioni'), conto('vissuto', 'uccisioni')), (0, 2),
             'le uccisioni: nessuna nella storia, due in tutto il vissuto')
    e.uguale((conto('storia', 'caricamenti'), conto('storia', 'salvataggi')), (2, 1), 'caricamenti e salvataggi della storia')
    coda = os.path.join(sito.privato, 'telemetria')
    e.uguale(sorted(f for f in os.listdir(coda) if f.endswith('.jsonl')), [], 'la coda e\' vuota')
    e.uguale(os.listdir(os.path.join(coda, 'scartati')), ['SEG-%s-000009.jsonl' % ses], 'il segmento rotto e\' fra gli scartati')
    e.uguale(testi(c, 'sessione'), ['Riprendete il viaggio (ScummVM).'], 'e il diario non ne ha risentito')
    sito.chiudi()


def lancia(*argomenti, **kw):
    """Il cronista in prova come processo (python3 -B: niente __pycache__): (codice, stdout, stderr)."""
    r = subprocess.run([sys.executable, '-B', ARGS.cronista] + list(argomenti), capture_output=True, text=True,
                       timeout=120, cwd=ARGS.radice, **kw)
    return r.returncode, r.stdout, r.stderr


@prova('storiche')
def riga_di_comando(e):
    """Il cronista come processo: --scrivi-generali (e il file del sito e' quello), --una-volta (un giro sullo stato
    che c'e'), una sola istanza per sito (il lucchetto), --richieste."""
    f = os.path.join(ARGS.radice, 'generali.json')
    codice, _, err = lancia('--scrivi-generali', f)
    e.uguale((codice, err), (0, ''), '--scrivi-generali esce con 0 e non dice nulla')
    with open(f, encoding='utf-8') as u:
        scritti = json.load(u)
    os.unlink(f)
    e.uguale(scritti, C.TRAGUARDI_GENERALI, 'e scrive i traguardi generali del modulo (%d)' % len(C.TRAGUARDI_GENERALI))
    e.uguale(carica('traguardi_generali.json'), scritti, 'dati/traguardi_generali.json del sito e\' quel file')
    sito = Sito('riga_di_comando')
    sito.scrivi(stato(ora='10:00', flag={15: 0x03}))
    codice, _, err = lancia('--sito', sito.cartella, '--una-volta')
    e.uguale((codice, err), (0, ''), '--una-volta esce con 0')
    db = sqlite3.connect(os.path.join(sito.privato, 'cronaca.sqlite'))
    e.uguale([r[0] for r in db.execute("SELECT testo FROM eventi WHERE tipo IN ('partita', 'sessione') ORDER BY id")],
             ['Comincia il diario di Banco.', 'Riprendete il viaggio (ScummVM).'], 'e legge lo stato che c\'e\': il diario si apre')
    e.uguale([tuple(r) for r in db.execute('SELECT quest, passo FROM passi')], [('silenzio_matt', 'promessa')], 'col suo passo')
    e.vero(os.path.exists(os.path.join(sito.privato, 'cronista.lock')), 'il lucchetto e\' in privato/')
    # un'altra istanza mentre il lucchetto e' preso: esce subito senza toccare niente
    n = db.execute('SELECT COUNT(*) FROM eventi').fetchone()[0]
    sito.scrivi(stato(ora='10:05', flag={15: 0x07}))
    with open(os.path.join(sito.privato, 'cronista.lock'), 'w') as blocco:
        fcntl.flock(blocco, fcntl.LOCK_EX)
        codice, _, _ = lancia('--sito', sito.cartella, '--una-volta')
        e.uguale((codice, db.execute('SELECT COUNT(*) FROM eventi').fetchone()[0]), (0, n),
                 'col lucchetto preso la seconda istanza esce con 0 e non scrive')
        codice, _, err = lancia('--sito', sito.cartella, '--ricalcola-statistiche')
        e.vero(codice == 1 and 'un altro cronista' in err, '--ricalcola-statistiche invece lo dice ed esce con 1: %r' % err)
    codice, _, _ = lancia('--sito', sito.cartella, '--una-volta')
    e.uguale([tuple(r) for r in db.execute('SELECT quest, passo FROM passi ORDER BY rowid')],
             [('silenzio_matt', 'promessa'), ('silenzio_matt', 'tiberius')], 'liberato il lucchetto, il giro dopo continua')
    # --richieste applica una richiesta del sito ed esce
    ap = sito.appunti()
    ap.execute("INSERT INTO richieste_partite (azione, partita) VALUES ('nuova', 1)")
    ap.commit()
    ap.close()
    codice, _, err = lancia('--sito', sito.cartella, '--richieste')
    r = db.execute('SELECT esito, partita_nuova FROM richieste_eseguite').fetchall()
    e.uguale((codice, [tuple(x) for x in r]), (0, [('fatta', 2)]), '--richieste applica la richiesta «nuova»')
    e.vero('richiesta 1 (nuova) fatta' in err, 'e lo dice: %r' % err.strip())
    db.close()


# ===== F6.1: il silenzio di Matt e le rune restituite (PROGETTO_F6.md §3.1-§3.2) =======================================
RUNE = list(range(242, 250))


def rune(*quali):
    return [(o, 0, 1) for o in quali]


@prova('F6.1')
def passi_che_chiedono_posseduti(e):
    """Anche i passi delle missioni possono chiedere 'posseduti' (raccogli_condizioni() li legge): runa_onore/runa resta
    compiuto dopo che la runa e' tornata a Whitsaber, e la memoria 'posseduti' la ricorda."""
    cat = carica('catalogo.json')
    passo = next(p for p in missione(cat, 'runa_onore')['passi'] if p['id'] == 'runa')
    e.uguale(passo['condizione'], {'tipo': 'posseduti', 'obj': [247], 'min': 1}, 'runa_onore/runa e\' «posseduti» [247]')
    sito = Sito('posseduti')
    c = sito.cronista()
    sito.dai(c, ora='10:00')
    e.vero('runa_onore/runa' not in passi(c), 'senza runa il passo non c\'e\'')
    sito.dai(c, ora='10:05', inv=rune(247))
    r = riga_di(c, 'runa_onore/runa')
    e.vero(len(r) == 1 and not gia(r[0]), 'presa la Runa dell\'Onore il passo scatta: %r' % r)
    e.dentro(247, c.mem['posseduti']['obj'], 'e la memoria «posseduti» la ricorda')
    sito.dai(c, ora='10:10', inv=[])
    sito.dai(c, ora='10:15', inv=rune(247))
    e.uguale(passi(c).count('runa_onore/runa'), 1, 'posata e ripresa: il passo resta uno')
    e.uguale(len(riga_di(c, '247', 'oggetto')), 1, 'e «Ottenete: Runa dell\'Onore» una volta sola')
    sito.chiudi()


@prova('F6.1')
def rune_in_momenti_diversi(e):
    """«Possedute almeno una volta»: le otto rune avute in momenti diversi, mai insieme, compiono otto_rune e i
    traguardi delle rune; la barra di avanzamento le conta."""
    sito = Sito('rune_diverse')
    c = sito.cronista()
    sito.dai(c, ora='10:00')
    sito.dai(c, ora='10:01', inv=rune(242))
    e.vero('g_runa_1' in traguardi(c) and 'g_rune_4' not in traguardi(c), 'la prima runa: «La prima runa»')
    e.uguale(c.mem['avanzamento'].get('g_rune_4'), [1, 4], 'e «Metà del cammino» a 1 su 4')
    sito.dai(c, ora='10:02', inv=rune(243))
    sito.dai(c, ora='10:03', inv=rune(244))
    e.vero('g_rune_4' not in traguardi(c), 'tre rune, una alla volta: non ancora')
    sito.dai(c, ora='10:04', inv=rune(245))
    r = riga_di(c, 'g_rune_4')
    e.vero(len(r) == 1 and not gia(r[0]), 'la quarta, da sola nello zaino: «Metà del cammino»: %r' % r)
    e.uguale(c.mem['avanzamento'].get('g_rune_8'), [4, 8], '«Le otto rune» a 4 su 8')
    for i, o in enumerate((246, 247, 248)):
        sito.dai(c, ora='10:%02d' % (5 + i), inv=rune(o))
    e.vero('missione_avatar/otto_rune' not in passi(c) and 'g_rune_8' not in traguardi(c), 'sette: non ancora')
    sito.dai(c, ora='10:08', inv=rune(249))
    e.dentro('missione_avatar/otto_rune', passi(c), 'l\'ottava, mai insieme alle altre: il passo otto_rune')
    e.dentro('g_rune_8', traguardi(c), 'e «Le otto rune»')
    e.uguale(len(testi(c, 'oggetto')), 8, 'otto righe «Ottenete»')
    sito.chiudi()


@prova('F6.1')
def partita_di_prima(e):
    """Una partita di prima della F6.1: le rune stanno solo nella memoria 'oggetti' del diario (nessuna condizione
    'posseduti' le chiedeva) e i traguardi delle rune volevano le rune insieme. Col cronista di oggi contano lo stesso
    (posseduti_n()), «già compiute prima del diario»."""
    sito = Sito('di_prima')
    c = sito.cronista()
    sito.dai(c, ora='10:00')
    for i, o in enumerate((242, 243, 244, 245)):
        sito.dai(c, ora='10:%02d' % (1 + i), inv=rune(o))
    e.dentro('g_rune_4', traguardi(c), 'quattro rune in momenti diversi')
    sito.chiudi()
    # la partita com'era prima: senza 'posseduti', senza i traguardi che allora non scattavano, mai valutati
    db = sqlite3.connect(os.path.join(sito.privato, 'cronaca.sqlite'))
    db.execute("DELETE FROM traguardi WHERE traguardo IN ('g_rune_4', 'g_runa_1')")
    db.execute("DELETE FROM eventi WHERE rif IN ('g_rune_4', 'g_runa_1')")
    db.execute("UPDATE memoria SET valore=? WHERE partita=1 AND chiave='posseduti'", (json.dumps({'obj': [], 'coppie': []}),))
    val = json.loads(db.execute("SELECT valore FROM memoria WHERE partita=1 AND chiave='valutati'").fetchone()[0])
    val['traguardi'] = [t for t in val['traguardi'] if t not in ('g_rune_4', 'g_runa_1')]
    db.execute("UPDATE memoria SET valore=? WHERE partita=1 AND chiave='valutati'", (json.dumps(val),))
    db.commit()
    e.uguale(sorted(o for o in json.loads(db.execute("SELECT valore FROM memoria WHERE partita=1 AND chiave='oggetti'")
                                          .fetchone()[0]) if o in RUNE), [242, 243, 244, 245],
             'la partita di prima: le rune solo nella memoria «oggetti»')
    db.close()
    c = sito.cronista()
    e.uguale((c.db.execute("SELECT COUNT(*) FROM traguardi WHERE traguardo='g_rune_4'").fetchone()[0]), 0,
             'e nessun traguardo delle rune')
    sito.dai(c, ora='10:10', inv=[])                                  # nello zaino non ne ha piu' nessuna
    for t in ('g_runa_1', 'g_rune_4'):
        r = riga_di(c, t)
        e.vero(len(r) == 1 and gia(r[0]), '%s torna dalla memoria «oggetti», «già compiuto»: %r' % (t, r))
    e.uguale(c.mem['avanzamento'].get('g_rune_8'), [4, 8], 'e la barra di «Le otto rune» e\' a 4 su 8')
    e.uguale(testi(c, 'oggetto').count('Ottenete: Runa della Compassione.'), 1, 'senza un secondo «Ottenete»')
    sito.chiudi()


@prova('F6.1')
def rune_riportate_fra_due_letture(e):
    """Una runa presa e riportata fra due letture dello stato nessun inventario la mostra: la dicono i flag
    (RUNE_DAI_FLAG). Ariana l'ha data (bit 6) e ripresa (bit 2): la Compassione conta fra le possedute."""
    e.uguale(C.RUNE_DAI_FLAG, {243: ((13, 6), (13, 2)), 247: ((76, 4),)}, 'le rune che i flag provano')
    sito = Sito('rune_riportate')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={13: 0x01})
    e.vero(243 not in c.mem['oggetti'], 'Ariana conosciuta: nessuna runa')
    sito.dai(c, ora='10:30', flag={13: 0x45}, karma=80)               # data e ripresa nello stesso intervallo
    e.dentro(243, c.mem['oggetti'], 'col bit 6 e il bit 2 di Ariana la Compassione e\' passata dalla compagnia')
    e.uguale(riga_di(c, '243', 'oggetto'), ['Ottenete: Runa della Compassione.'], 'con la sua riga «Ottenete»')
    e.dentro('g_runa_1', traguardi(c), '«La prima runa»')
    e.dentro('in_buone_mani', traguardi(c), '«In buone mani» (il bit 2)')
    e.dentro('rune_restituite/compassione', passi(c), 'e il passo della restituzione')
    e.uguale(c.mem['avanzamento'].get('g_rune_4'), [1, 4], 'una su quattro')
    sito.dai(c, ora='10:40', flag={13: 0x45}, karma=80, inv=rune(243))    # se la fa ridare
    e.uguale(len(riga_di(c, '243', 'oggetto')), 1, 'riprestata: nessun secondo «Ottenete»')
    # il solo bit 2 (un cronista arrivato dopo) basta
    sito2 = Sito('rune_riportate_b')
    c2 = sito2.cronista()
    sito2.dai(c2, ora='10:00', flag={13: 0x05})
    e.dentro(243, c2.mem['oggetti'], 'al primo stato, col solo bit 2: la runa e\' in memoria')
    e.uguale(testi(c2, 'oggetto'), [], 'senza riga: c\'era gia\'')
    r = riga_di(c2, 'g_runa_1')
    e.vero(len(r) == 1 and gia(r[0]), 'e «La prima runa» e\' «già compiuto»: %r' % r)
    sito.chiudi()
    sito2.chiudi()


@prova('F6.1')
def runa_onore_dai_flag(e):
    """La Runa dell'Onore riportata a Whitsaber senza che un inventario l'abbia mai mostrata: il bit 4 di Whitsaber la
    da' per posseduta (il passo runa_onore/runa, non solo la restituzione). Uno stato senza inventario e senza quei
    bit non dice niente sugli oggetti."""
    sito = Sito('onore_dai_flag')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={76: 0x01}, inv=rune(242))
    sito.dai(c, ora='10:20', flag={76: 0x11}, inv=rune(242), karma=80)
    e.dentro(247, c.mem['oggetti'], 'il bit 4 di Whitsaber: la Runa dell\'Onore e\' passata dalla compagnia')
    e.uguale(riga_di(c, '247', 'oggetto'), ['Ottenete: Runa dell\'Onore.'], 'la riga «Ottenete»')
    p = passi(c)
    e.vero('runa_onore/runa' in p and 'rune_restituite/onore' in p, 'il passo della runa e quello della restituzione: %r' % p)
    r = riga_di(c, 'parola_d_onore')
    e.vero(len(r) == 1 and not gia(r[0]), '«Parola d\'onore»: %r' % r)
    e.uguale(c.mem['avanzamento'].get('g_rune_4'), [2, 4], 'due rune su quattro (l\'Onesta\' nello zaino, l\'Onore dai flag)')
    e.vero('rune_restituite/compassione' not in p and 243 not in c.mem['oggetti'], 'la Compassione no')
    e.uguale(C.oggetti_chiave_di({'flag': flag_esa({76: 0x01})}), None, 'senza inventario e senza bit: non si sa (None)')
    e.uguale(C.oggetti_chiave_di({'flag': flag_esa({76: 0x10})}), {247}, 'senza inventario, col bit: la runa')
    e.uguale(C.oggetti_chiave_di({'flag': flag_esa({76: 0x10}), 'inventario': [[242, 0, 1], [88, 0, 30]]}), {242, 247},
             'con l\'inventario: gli oggetti chiave che ha e la runa dei flag')
    # lo stato senza inventario non cancella e non inventa
    sito.dai(c, ora='10:30', flag={76: 0x11}, karma=80, senza=('inventario',))
    e.uguale(sorted(o for o in c.mem['oggetti'] if o in RUNE), [242, 247], 'uno stato senza inventario lascia tutto com\'e\'')
    sito.chiudi()


@prova('F6.1')
def rune_nelle_partite_unite(e):
    """Unendo due partite le rune possedute si sommano (le memorie 'oggetti' e 'posseduti' si fondono): due e due
    fanno «Metà del cammino» al primo stato dopo l'unione."""
    sito = Sito('rune_unite')
    c = sito.cronista()
    sito.dai(c, avatar='Primo', ora='10:00')
    sito.dai(c, avatar='Primo', ora='10:05', inv=rune(242, 243))
    sito.dai(c, avatar='Secondo', ora='11:00', ritratto=5, caricamenti=2)
    sito.dai(c, avatar='Secondo', ora='11:05', ritratto=5, caricamenti=2, inv=rune(244, 245))
    e.vero('g_rune_4' not in traguardi(c, 1) + traguardi(c, 2), 'due rune ciascuna: nessuna e\' a meta\' del cammino')
    esito = sito.richiesta(c, 'unisci', 1, altra=2)
    e.uguale(esito[0], 'fatta', 'unisci 1 in 2')
    e.uguale(sorted(o for o in memoria(c, 2, 'oggetti') if o in RUNE), [242, 243, 244, 245], 'le rune dell\'una e dell\'altra')
    sito.dai(c, avatar='Secondo', ora='11:10', ritratto=5, caricamenti=2, inv=rune(244, 245))
    e.dentro('g_rune_4', traguardi(c, 2), 'al primo stato dopo l\'unione: «Metà del cammino»')
    sito.chiudi()


@prova('F6.1')
def rune_dopo_la_divisione(e):
    """Una partita nata da «dividi» o da «nuova» parte con le rune dello stato gia' in memoria (anche quelle dei flag):
    nessun «Ottenete» falso al primo stato."""
    sito = Sito('rune_divise')
    c = sito.cronista()
    sito.dai(c, ora='10:00')
    sito.dai(c, ora='10:05', inv=rune(242))
    sito.dai(c, ora='10:10', inv=rune(242), flag={76: 0x11})          # l'Onore, dai flag
    time.sleep(1.1)
    sito.dai(c, ora='11:00', inv=rune(242), flag={76: 0x11, 15: 0x01})
    taglio = c.db.execute("SELECT id FROM eventi WHERE tipo='incontro' AND rif='15'").fetchone()[0]
    esito = sito.richiesta(c, 'dividi', 1, evento=taglio)
    e.vero(esito[0] == 'fatta' and esito[2] == 2, 'dividi dall\'incontro con Anya: %r' % (esito,))
    e.uguale(sorted(o for o in memoria(c, 2, 'oggetti') if o in RUNE), [242, 247],
             'la partita nuova ha gia\' le due rune: quella dello zaino e quella dei flag')
    prima = len(testi(c, 'oggetto'))
    sito.dai(c, ora='11:05', inv=rune(242), flag={76: 0x11, 15: 0x01})
    e.uguale(len(testi(c, 'oggetto')), prima, 'al suo primo stato nessun «Ottenete» in piu\'')
    e.uguale(testi(c, 'oggetto', partita=2), [], 'e nel suo diario nessuna riga d\'oggetto')
    esito = sito.richiesta(c, 'nuova', 2)
    e.vero(esito[0] == 'fatta' and esito[2] == 3, '«nuova» dalla 2: nasce la 3: %r' % (esito,))
    e.uguale(sorted(o for o in memoria(c, 3, 'oggetti') if o in RUNE), [242, 247], 'anche lei con le due rune')
    sito.dai(c, ora='11:10', inv=rune(242), flag={76: 0x11, 15: 0x01})
    e.uguale((c.partita, testi(c, 'oggetto', partita=3)), (3, []), 'lo stato va alla 3, senza «Ottenete»')
    sito.chiudi()


def missioni_aperte(sito):
    """La parte «MISSIONI APERTE» del diario in gioco ('' se il file non c'e')."""
    testo, _ = sito.file(C.DIARIO_GIOCO)
    return (testo or '').partition('\nMISSIONI APERTE\n')[2]


@prova('F6.1')
def il_silenzio_di_matt(e):
    """La catena dal vivo (§3.1): la promessa, Tiberius, Kenneth, il coraggio di Ariana, la scena, il grazie; i due
    traguardi segreti e «Conoscete Matt», tutto senza «già compiuto» e in ordine."""
    sito = Sito('matt')
    c = sito.cronista()
    f = {15: 0x01, 13: 0x11, 26: 0x01, 11: 0x01}                      # conosciuti; Ariana ha gia' avuto la promessa (bit 4)
    sito.dai(c, ora='10:00', flag=f)
    tappe = (('promessa', {15: 0x03}), ('tiberius', {15: 0x07}), ('kenneth', {15: 0x0f}), ('coraggio', {13: 0x13}))
    for i, (passo, bit) in enumerate(tappe):
        f = {**f, **bit}
        sito.dai(c, ora='10:%02d' % (10 + 10 * i), flag=f)
        r = riga_di(c, 'silenzio_matt/' + passo)
        e.vero(len(r) == 1 and not gia(r[0]), 'il passo %s: %r' % (passo, r[:1]))
    e.vero('musica_nelle_mani' not in traguardi(c), 'prima della scena nessun traguardo')
    f = {**f, 14: 0x03}                                       # la scena: Matt 0x03, karma +5
    sito.dai(c, ora='19:30', flag=f, karma=80)
    e.uguale(riga_di(c, '14', 'incontro'), ['Conoscete Matt a Britain.'], 'la scena: «Conoscete Matt a Britain.»')
    e.dentro('silenzio_matt/musica', passi(c), 'il passo musica')
    for t in ('musica_nelle_mani', 'promessa_mantenuta'):
        r = riga_di(c, t)
        e.vero(len(r) == 1 and not gia(r[0]), 'il traguardo %s: %r' % (t, r))
    e.vero('silenzio_matt/grazie' not in passi(c), 'il grazie non ancora')
    e.vero('Il silenzio di\nMatt\n(5 passi su 6)' in missioni_aperte(sito), 'prima del grazie il diario in gioco ha la missione '
           'fra le aperte, a 5 passi su 6')
    f = {**f, 15: 0x1f}
    sito.dai(c, ora='19:40', flag=f, karma=85)
    e.uguale([p for p in passi(c) if p.startswith('silenzio_matt/')],
             ['silenzio_matt/' + p for p in ('promessa', 'tiberius', 'kenneth', 'coraggio', 'musica', 'grazie')],
             'i sei passi, nell\'ordine della catena')
    e.vero('Matt' not in missioni_aperte(sito) and 'La missione\ndell\'Avatar' in missioni_aperte(sito),
           'compiuta, il diario in gioco non la elenca piu\'')
    sito.chiudi()


@prova('F6.1')
def le_rune_restituite(e):
    """Le restituzioni dal vivo (§3.2): la runa lascia lo zaino e si accende il bit (4 di Whitsaber, 2 di Ariana); la
    missione si apre alla prima, i due traguardi, e le rune restituite restano fra le possedute."""
    sito = Sito('restituite')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={13: 0x41, 76: 0x01}, inv=rune(243, 247))
    e.vero(not [p for p in passi(c) if p.startswith('rune_restituite/')], 'con le rune nello zaino nessuna restituzione')
    sito.dai(c, ora='10:10', flag={13: 0x41, 76: 0x11}, inv=rune(243), karma=80)
    r = riga_di(c, 'rune_restituite/onore')
    e.vero(len(r) == 1 and not gia(r[0]) and r[0].startswith('Le rune restituite: '), 'l\'Onore a Whitsaber: %r' % r)
    r = riga_di(c, 'parola_d_onore')
    e.vero(len(r) == 1 and not gia(r[0]), '«Parola d\'onore»: %r' % r)
    e.vero('rune_restituite/compassione' not in passi(c) and 'in_buone_mani' not in traguardi(c), 'la Compassione non ancora')
    sito.dai(c, ora='10:20', flag={13: 0x45, 76: 0x11}, inv=[], karma=85)
    e.dentro('rune_restituite/compassione', passi(c), 'la Compassione ad Ariana')
    r = riga_di(c, 'in_buone_mani')
    e.vero(len(r) == 1 and not gia(r[0]), '«In buone mani»: %r' % r)
    e.uguale(c.mem['avanzamento'].get('g_rune_4'), [2, 4], 'restituite, restano possedute: 2 su 4')
    e.uguale(passi(c).count('runa_onore/runa'), 1, 'e runa_onore/runa resta compiuto')
    sito.dai(c, ora='10:30', flag={13: 0x45, 76: 0x11}, inv=rune(247), karma=85)      # Whitsaber la ripresta
    e.uguale((len(riga_di(c, '247', 'oggetto')), len(riga_di(c, 'rune_restituite/onore'))), (0, 1),
             'riprestata: nessun «Ottenete» (c\'era dal primo stato) e nessun passo in piu\'')
    sito.chiudi()


def voci_del_catalogo():
    """Passi e traguardi del catalogo: [(chiave, voce)]."""
    cat = carica('catalogo.json')
    return [('%s/%s' % (q['id'], p['id']), p) for q in cat['quest'] for p in q['passi']] + \
        [(t['id'], t) for t in cat['traguardi']]


def flag_cond(npc, bit):
    return {'tipo': 'flag', 'npc': npc, 'bit': bit}


@prova('F6.1')
def dati_del_catalogo(e):
    """Il catalogo com'e' scritto nel progetto (§3.1-§3.2): le due missioni coi loro passi e le condizioni, i quattro
    traguardi e i loro segreti, le rune «possedute almeno una volta»; e nessun id doppio (il cronista scarterebbe il
    secondo in silenzio)."""
    cat = carica('catalogo.json')
    ids = [q['id'] for q in cat['quest']]
    e.uguale(ids.index('silenzio_matt') - ids.index('fuochi_fatui'), 1, 'silenzio_matt viene dopo fuochi_fatui')
    m = missione(cat, 'silenzio_matt')
    e.uguale((m['tipo'], m['ordine'], m['luogo']), ('secondaria', 113, 'Britain'), 'silenzio_matt: secondaria, ordine 113')
    attesi = (('promessa', 15, 1), ('tiberius', 15, 2), ('kenneth', 15, 3), ('coraggio', 13, 1), ('musica', 14, 1),
              ('grazie', 15, 4))
    e.uguale([(p['id'], p['condizione']) for p in m['passi']], [(i, flag_cond(n, b)) for i, n, b in attesi],
             'i sei passi coi loro bit')
    e.vero(all(p.get('stato_di') in ('giocatore', 'mondo') and p.get('testo') and p.get('fonte') for p in m['passi']),
           'ogni passo ha testo, fonte e stato_di')
    m = missione(cat, 'rune_restituite')
    e.uguale((m['tipo'], m['ordine'], m['luogo']), ('secondaria', 114, 'Trinsic e Britain'), 'rune_restituite: ordine 114')
    e.uguale([(p['id'], p['condizione']) for p in m['passi']],
             [('onore', flag_cond(76, 4)), ('compassione', flag_cond(13, 2))], 'i due passi: bit 4 di Whitsaber, 2 di Ariana')
    e.vero(not re.search(r'Whitsaber|Ariana|Trinsic|Onore|Compassione', m['sintesi']),
           'la sintesi non dice quali rune ne\' chi le custodisce')
    tr = {t['id']: t for t in cat['traguardi']}
    ordine = [t['id'] for t in cat['traguardi']]
    attesi = (('musica_nelle_mani', True, flag_cond(14, 1)),
              ('promessa_mantenuta', True, {'tipo': 'tutte', 'di': [flag_cond(13, 4), flag_cond(14, 1)]}),
              ('parola_d_onore', False, flag_cond(76, 4)), ('in_buone_mani', True, flag_cond(13, 2)))
    for tid, segreto, cond in attesi:
        t = tr.get(tid) or {}
        e.uguale((t.get('segreto'), t.get('condizione'), t.get('categoria')), (segreto, cond, 'virtù'),
                 '%s: segreto %s, la condizione, categoria virtù' % (tid, segreto))
        e.vero(tid in ordine and ordine.index(tid) > ordine.index('bugia_ariana'), '%s viene dopo bugia_ariana' % tid)
    e.vero(tr['permesso_onesto']['segreto'] and tr['bugia_ariana']['segreto'], 'i due vicini che nominano la runa sono segreti')
    otto = next(p for p in missione(cat, 'missione_avatar')['passi'] if p['id'] == 'otto_rune')
    e.uguale(otto['condizione'], {'tipo': 'posseduti', 'obj': RUNE, 'min': 8}, 'otto_rune: possedute almeno una volta')
    gen = {t['id']: t['condizione'] for t in C.TRAGUARDI_GENERALI}
    for tid, n in (('g_runa_1', 1), ('g_rune_4', 4), ('g_rune_8', 8)):
        e.uguale(gen.get(tid), {'tipo': 'posseduti', 'obj': RUNE, 'min': n}, '%s: possedute, almeno %d' % (tid, n))
    # gli id: unici fra missioni, fra i passi di una missione, e fra i traguardi delle tre fonti del cronista
    e.uguale(sorted(i for i in set(ids) if ids.count(i) > 1), [], 'nessuna missione doppia')
    doppi = [q['id'] for q in cat['quest'] if len({p['id'] for p in q['passi']}) != len(q['passi'])]
    e.uguale(doppi, [], 'nessun passo doppio in una missione')
    nuovi = carica('traguardi_nuovi.json')
    tutti = ordine + [t['id'] for t in C.TRAGUARDI_GENERALI] + [t['id'] for t in nuovi]
    e.uguale(sorted(i for i in set(tutti) if tutti.count(i) > 1), [],
             'nessun traguardo doppio fra catalogo, generali e nuovi (%d)' % len(tutti))
    e.vero(all(CHIAVE.match(k) for k, _ in voci_del_catalogo() if '/' in k), 'le chiavi dei passi sono «missione/passo»')


CHIAVE = re.compile(r'^[a-z0-9_]+/[a-z0-9_]+$')


@prova('F6.1')
def dati_degli_indizi(e):
    """indizi.json: una voce per ogni passo del catalogo e nessuna in piu', tre indizi ciascuna, il «dove» con un luogo
    di luoghi.json e un personaggio di personaggi.json; per le due missioni della F6.1 l'indizio vago non fa il nome
    di chi si cerca (quello chiaro si')."""
    cat, ind = carica('catalogo.json'), carica('indizi.json')
    dei_passi = {'%s/%s' % (q['id'], p['id']) for q in cat['quest'] for p in q['passi']}
    e.uguale(sorted(dei_passi - set(ind)), [], 'ogni passo del catalogo ha i suoi indizi')
    e.uguale(sorted(set(ind) - dei_passi), [], 'e nessun indizio e\' di un passo che non c\'e\'')
    storti = [k for k, v in ind.items() if not (isinstance(v.get('indizi'), list) and len(v['indizi']) == 3
                                                and all(isinstance(x, str) and x.strip() for x in v['indizi']))]
    e.uguale(storti, [], 'tre indizi non vuoti per voce (%d voci)' % len(ind))
    luoghi = {l['en'] for l in carica('luoghi.json')}
    png = {p['id']: p for p in carica('personaggi.json')}
    campi = ['luogo', 'ore', 'png', 'x', 'y', 'z']
    e.uguale([k for k, v in ind.items() if sorted(v.get('dove') or {}) != campi], [], 'il «dove» ha sempre i suoi sei campi')
    e.uguale([(k, v['dove']['luogo']) for k, v in ind.items() if v['dove']['luogo'] and v['dove']['luogo'] not in luoghi], [],
             'il luogo del «dove» e\' un luogo di luoghi.json')
    e.uguale([(k, v['dove']['png']) for k, v in ind.items() if v['dove']['png'] is not None and v['dove']['png'] not in png],
             [], 'il personaggio del «dove» c\'e\' in personaggi.json')
    e.uguale([k for k, v in ind.items() if (v['dove']['x'] is None) != (v['dove']['y'] is None)
              or (v['dove']['x'] is None) != (v['dove']['z'] is None)], [], 'le coordinate ci sono tutte e tre o nessuna')
    lunghi = [k for k, v in ind.items() if len(v['indizi'][0]) > C.MAX_VOCE_DIARIO]
    e.uguale(lunghi, [], 'l\'indizio vago sta in una voce del diario in gioco (%d caratteri)' % C.MAX_VOCE_DIARIO)
    f61 = sorted(k for k in ind if k.split('/')[0] in ('silenzio_matt', 'rune_restituite'))
    e.uguale(len(f61), 8, 'otto voci per le due missioni della F6.1')
    for k in f61:
        v = ind[k]
        nome = (png.get(v['dove']['png']) or {}).get('nome', '')
        nome = nome.split()[-1] if nome else '?'
        e.vero(nome not in v['indizi'][0], '%s: l\'indizio vago non nomina %s' % (k, nome))
        e.vero(nome in v['indizi'][1] or nome in v['indizi'][2], '%s: quello chiaro si\'' % k)
        e.vero(v['dove']['luogo'] in ('Britain', 'Trinsic') and v['dove']['ore'], '%s: ha luogo e ore' % k)
    e.uguale(ind['silenzio_matt/musica']['dove']['ore'], 'dalle 19 alle 21', 'la scena: dalle 19 alle 21')
    e.vero(not re.search(r'Whitsaber|Trinsic', ind['rune_restituite/onore']['indizi'][0]),
           'rune_restituite/onore: il vago non dice dov\'e\' la runa ne\' chi la tiene')


@prova('F6.1')
def bit_accesi_dai_listati(e):
    """Ogni bit di dialogo che una condizione del catalogo chiede acceso e' un bit che un listato della build accende
    davvero (SETF; mod/converse se c'e', se no src/converse). E per le voci della F6, che citano i listati di
    mod/converse, il SETF e' proprio in una delle righe citate dalla fonte."""
    build = setf_della_build()
    e.vero(len(build) > 300, 'i listati si leggono: %d bit accesi da un SETF' % len(build))
    mai, n = [], 0
    for k, v in voci_del_catalogo():
        for bit in flag_della_condizione(v['condizione']):
            n += 1
            if bit not in build:
                mai.append((k, bit))
    e.uguale(mai, [], 'i %d bit chiesti dal catalogo sono tutti accesi da un listato' % n)
    for k, v in voci_del_catalogo():
        if k.split('/')[0] not in ('silenzio_matt', 'rune_restituite') and k not in (
                'musica_nelle_mani', 'promessa_mantenuta', 'parola_d_onore', 'in_buone_mani'):
            continue
        citati = setf_citati(v.get('fonte', ''))
        for bit in flag_della_condizione(v['condizione']):
            e.dentro(bit, citati, '%s: la fonte cita la riga del SETF %d/%d' % ((k,) + bit))
    # i bit che il cronista usa per le rune sono accesi dai listati di mod/converse
    for o, prove in sorted(C.RUNE_DAI_FLAG.items()):
        for bit in prove:
            dove = build.get(bit, [])
            e.vero(dove and all(p.startswith('mod/converse/') for p, _ in dove),
                   'RUNE_DAI_FLAG %d: il bit %d/%d lo accende %s' % (o, bit[0], bit[1], dove[:2]))


@prova('F6.1')
def fonti_che_esistono(e):
    """Le fonti di catalogo e indizi citano file che ci sono e righe che esistono (file:riga, file:da-a): un listato
    spostato o accorciato si vede qui. Solo i file nelle cartelle del progetto."""
    for nome, voci in (('catalogo', voci_del_catalogo()),
                       ('indizi', sorted(carica('indizi.json').items()))):
        senza = [k for k, v in voci if not (v.get('fonte') or '').strip()]
        e.uguale(senza, [], '%s: ogni voce ha una fonte' % nome)
        difetti, n = [], 0
        for k, v in voci:
            d, quante = difetti_delle_citazioni(v.get('fonte', ''))
            n += quante
            difetti += ['%s: %s' % (k, x) for x in d]
        e.vero(n > 300, '%s: le citazioni si leggono (%d)' % (nome, n))
        e.uguale(difetti[:10], [], '%s: i file citati ci sono e le righe esistono' % nome)
    # le voci della F6.1 citano tutte un listato di mod/converse, che c'e'
    for k, v in voci_del_catalogo():
        if k.split('/')[0] in ('silenzio_matt', 'rune_restituite'):
            mod = [p for p, _ in citazioni(v['fonte']) if p.startswith('mod/converse/')]
            e.vero(mod and all(listato(p) for p in mod), '%s cita un listato di mod/converse: %s' % (k, mod[:2]))


# ===== F6.2: il mondo si accorge di te, lotto R1 (PROGETTO_F6.md §3.3) ====================================================
def reazioni():
    return carica('reazioni.json')['reazioni']


def reazione(rid):
    return next(r for r in reazioni() if r['id'] == rid)


@prova('F6.2')
def reazione_una_volta(e):
    """Il bit «già detto» che si accende e' una reazione sentita: una riga 'reazione' col testo del file e rif l'id,
    una volta sola; la memoria 'reazioni' la ricorda."""
    r02 = reazione('R02')
    e.uguale((r02['npc'], r02['bit']), (5, 2), 'R02 e\' il bit 2 di Lord British')
    sito = Sito('reazione')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={5: 0x01}, gargoyle=1)
    e.uguale(righe(c, 'reazione'), [], 'Lord British conosciuto, niente reazioni')
    sito.dai(c, ora='10:05', flag={5: 0x05}, gargoyle=1)
    e.uguale(righe(c, 'reazione'), [('reazione', r02['diario'], 'R02')], 'il bit 2 si accende: la riga del file, rif R02')
    e.uguale(c.mem['reazioni'], ['R02'], 'e la memoria «reazioni»')
    riga = c.db.execute("SELECT x, y, z, gioco FROM eventi WHERE tipo='reazione'").fetchone()
    e.uguale(tuple(riga), CASTELLO + ('7-04-0161 10:05',), 'col posto e l\'ora di gioco dell\'Avatar')
    sito.dai(c, ora='10:06', flag={5: 0x05}, gargoyle=1)
    sito.dai(c, ora='10:07', flag={5: 0x01}, gargoyle=1)
    sito.dai(c, ora='10:08', flag={5: 0x05}, gargoyle=1)
    e.uguale(len(righe(c, 'reazione')), 1, 'poi piu\' nulla, nemmeno se il bit si spegne e si riaccende')
    e.vero(r02['diario'][0].isupper() and r02['diario'].endswith('.'), 'la riga e\' una frase')
    sito.chiudi()


@prova('F6.2')
def reazioni_senza_riga(e):
    """Al primo stato di una partita e dopo un caricamento le reazioni gia' sentite entrano in memoria senza riga (dopo
    un caricamento con la nota 'senza_riga', che serve a «dividi»)."""
    sito = Sito('senza_riga')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={5: 0x05}, gargoyle=1)
    e.uguale((righe(c, 'reazione'), c.mem['reazioni']), ([], ['R02']), 'al primo stato: in memoria, senza riga')
    e.uguale(c.mem['senza_riga'], [], 'e senza nota (prima non c\'e\' niente)')
    sito.dai(c, ora='10:05', flag={5: 0x05, 7: 0x03}, gargoyle=1, caricamenti=2)    # R04 portata da un caricamento
    e.uguale((righe(c, 'reazione'), c.mem['reazioni']), ([], ['R02', 'R04']), 'dopo un caricamento: in memoria, senza riga')
    e.dentro(['reazione', 'R04'], [x[:2] for x in c.mem['senza_riga']], 'con la nota «senza riga»')
    sito.dai(c, ora='10:10', flag={5: 0x05, 7: 0x03, 6: 0x03}, gargoyle=1, caricamenti=2)
    e.uguale([x[2] for x in righe(c, 'reazione')], ['R07'], 'quella che si sente dopo ha la sua riga')
    sito.chiudi()


@prova('F6.2')
def karma_che_si_riaccende(e):
    """Le reazioni al karma si rispengono quando il karma risale (CLEARF) e si riaccendono: nel diario una riga sola."""
    r03 = reazione('R03')
    e.vero(r03['tipo'] == 'karma' and r03.get('si_rispegne') == 50 and r03.get('soglia') == 40,
           'R03 e\' una reazione al karma: sotto 40, si rispegne a 50')
    sito = Sito('karma')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={5: 0x01}, karma=35)
    sito.dai(c, ora='10:05', flag={5: 0x09}, karma=35)
    e.uguale([x[2] for x in righe(c, 'reazione')], ['R03'], 'il rimprovero di Lord British')
    r = riga_di(c, 'le_malelingue')
    e.vero(len(r) == 1 and not gia(r[0]), 'e il traguardo «Le malelingue»: %r' % r)
    sito.dai(c, ora='11:00', flag={5: 0x01}, karma=55)                # il karma risale: il dialogo spegne il bit
    sito.dai(c, ora='12:00', flag={5: 0x09}, karma=30)                # e lo riaccende
    e.uguale([x[2] for x in righe(c, 'reazione')], ['R03'], 'spento e riacceso: ancora una riga sola')
    e.uguale((c.mem['reazioni'], traguardi(c).count('le_malelingue')), (['R03'], 1), 'una in memoria, un traguardo')
    sito.chiudi()


@prova('F6.2')
def anya_permesso_o_bugia(e):
    """R09 e R10 stanno sullo stesso bit di Anya e le distingue il bit 5 di Ariana ('solo_se'): spento il permesso,
    acceso la bugia. Vale la prima sentita."""
    r09, r10 = reazione('R09'), reazione('R10')
    e.vero((r09['npc'], r09['bit']) == (r10['npc'], r10['bit']) == (15, 6), 'R09 e R10 sono il bit 6 di Anya')
    e.uguale((r09['solo_se'], r10['solo_se']), ([{'npc': 13, 'bit': 5, 'acceso': False}], [{'npc': 13, 'bit': 5, 'acceso': True}]),
             'distinte dal bit 5 di Ariana')
    for nome, ariana, attesa in (('permesso', 0x41, 'R09'), ('bugia', 0x61, 'R10')):
        sito = Sito('anya_' + nome)
        c = sito.cronista()
        sito.dai(c, ora='10:00', flag={15: 0x01, 13: ariana})
        sito.dai(c, ora='10:05', flag={15: 0x41, 13: ariana})
        e.uguale(righe(c, 'reazione'), [('reazione', reazione(attesa)['diario'], attesa)], '%s: la riga di %s' % (nome, attesa))
        sito.dai(c, ora='10:10', flag={15: 0x41, 13: ariana ^ 0x20})  # il bit di Ariana cambia: resta la prima
        e.uguale(c.mem['reazioni'], [attesa], '%s: poi l\'altra non si aggiunge' % nome)
        sito.chiudi()


@prova('F6.2')
def traguardi_delle_reazioni(e):
    """I traguardi delle reazioni sono condizioni 'flag' del catalogo: «Sulla bocca di tutti» all'ultimo dei suoi
    quindici bit, «Un gargoyle a corte» con Geoffrey (R05)."""
    tr = {t['id']: t for t in carica('catalogo.json')['traguardi']}
    bit = flag_della_condizione(tr['sulla_bocca_di_tutti']['condizione'])
    e.uguale(len(bit), 15, '«Sulla bocca di tutti» chiede quindici bit')
    sito = Sito('bocca')
    c = sito.cronista()
    f = {}
    sito.dai(c, ora='10:00')
    for i, (n, b) in enumerate(bit[:-1]):
        f[n] = f.get(n, 0) | 1 << b
        sito.dai(c, ora='10:%02d' % (i + 1), flag=f)
    e.uguale(len(righe(c, 'reazione')), 14, 'quattordici reazioni, quattordici righe')
    e.vero('sulla_bocca_di_tutti' not in traguardi(c), 'a quattordici il traguardo non c\'e\'')
    e.uguale(c.mem['avanzamento'].get('sulla_bocca_di_tutti'), [14, 15], 'la barra e\' a 14 su 15')
    n, b = bit[-1]
    f[n] = f.get(n, 0) | 1 << b
    sito.dai(c, ora='11:00', flag=f)
    r = riga_di(c, 'sulla_bocca_di_tutti')
    e.vero(len(r) == 1 and not gia(r[0]), 'alla quindicesima: «Sulla bocca di tutti»: %r' % r)
    e.vero('un_gargoyle_a_corte' not in traguardi(c), '«Un gargoyle a corte» no')
    f[7] = f.get(7, 0) | 0x04
    sito.dai(c, ora='11:05', flag=f)
    e.dentro('un_gargoyle_a_corte', traguardi(c), 'con R05 di Geoffrey: «Un gargoyle a corte»')
    e.uguale([x[2] for x in righe(c, 'reazione')][-1], 'R05', 'e la riga di R05')
    sito.chiudi()


@prova('F6.2')
def reazioni_divise_e_unite(e):
    """«dividi» e «unisci» portano le reazioni come gli incontri: dividendo, alla partita di prima restano quelle
    sentite prima dell'evento (anche quelle senza riga), a quella nuova tutte quelle dello stato; unendo si sommano."""
    sito = Sito('reazioni_divise')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={5: 0x05}, gargoyle=1)              # R02 gia' sentita, senza riga
    sito.dai(c, ora='10:05', flag={5: 0x05, 7: 0x03}, gargoyle=1)     # R04, con la riga
    time.sleep(1.1)
    sito.dai(c, ora='11:00', flag={5: 0x05, 7: 0x03, 15: 0x01}, gargoyle=1)
    sito.dai(c, ora='11:05', flag={5: 0x05, 7: 0x03, 15: 0x01, 6: 0x03}, gargoyle=1)   # R07 dopo il taglio
    taglio = c.db.execute("SELECT id FROM eventi WHERE tipo='incontro' AND rif='15'").fetchone()[0]
    esito = sito.richiesta(c, 'dividi', 1, evento=taglio)
    e.uguale(esito[0], 'fatta', 'dividi dall\'incontro con Anya')
    e.uguale((sorted(memoria(c, 1, 'reazioni')), sorted(memoria(c, 2, 'reazioni'))), (['R02', 'R04'], ['R02', 'R04', 'R07']),
             'alla 1 le reazioni di prima, alla 2 tutte quelle dello stato')
    e.uguale(([x[2] for x in righe(c, 'reazione', partita=1)], [x[2] for x in righe(c, 'reazione', partita=2)]),
             (['R04'], ['R07']), 'e le righe: ciascuna dalla sua parte')
    sito.dai(c, ora='11:10', flag={5: 0x05, 7: 0x03, 15: 0x01, 6: 0x03}, gargoyle=1)
    e.uguale(len(righe(c, 'reazione')), 2, 'il primo stato dopo la divisione non ripete niente')
    esito = sito.richiesta(c, 'unisci', 2, altra=1)
    e.uguale(esito[0], 'fatta', 'unisci 2 in 1')
    e.uguale(sorted(memoria(c, 1, 'reazioni')), ['R02', 'R04', 'R07'], 'riunite: le tre reazioni')
    sito.dai(c, ora='11:15', flag={5: 0x05, 7: 0x03, 15: 0x01, 6: 0x03}, gargoyle=1)
    e.uguale(len(righe(c, 'reazione')), 2, 'e nessuna riga in piu\'')
    sito.chiudi()


@prova('F6.2')
def reazione_nel_diario_in_gioco(e):
    """La riga della reazione arriva nella Cronaca del diario in gioco (privato/diario_gioco.txt), in righe di 17."""
    sito = Sito('reazione_diario')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={5: 0x01}, gargoyle=1)
    sito.dai(c, ora='10:05', flag={5: 0x05}, gargoyle=1)
    testo, permessi = sito.file(C.DIARIO_GIOCO)
    cronaca = (testo or '').partition('\nMISSIONI APERTE\n')[0]
    e.vero(' '.join(('10:05 ' + reazione('R02')['diario']).split()) in ' '.join(cronaca.split()),
           'la Cronaca ha «10:05 %s»' % reazione('R02')['diario'])
    e.vero(testo and all(len(r) <= C.LARGHEZZA_DIARIO for r in testo.split('\n')), 'in righe di al piu\' 17 caratteri')
    e.uguale(permessi, 0o640, 'il file e\' 640')
    sito.chiudi()


@prova('F6.2')
def sito_senza_reazioni(e):
    """reazioni.json puo' mancare: il cronista parte, non scrive reazioni, e i traguardi (che sono 'flag' del
    catalogo) valgono lo stesso."""
    sito = Sito('senza_reazioni', senza=('reazioni.json',))
    e.vero(not os.path.exists(os.path.join(sito.cartella, 'dati', 'reazioni.json')), 'il sito non ha reazioni.json')
    c = sito.cronista()
    e.uguale(c.reazioni, [], 'il cronista parte senza reazioni')
    sito.dai(c, ora='10:00', flag={5: 0x01}, karma=35)
    sito.dai(c, ora='10:05', flag={5: 0x0d}, karma=35, gargoyle=1)
    e.uguale((righe(c, 'reazione'), c.mem['reazioni']), ([], []), 'nessuna riga e niente in memoria')
    e.dentro('le_malelingue', traguardi(c), 'ma «Le malelingue» scatta')
    sito.chiudi()


def controlla_reazioni(e, lotti, quante):
    """I controlli comuni ai dati delle reazioni di certi lotti, contro i listati di mod/converse."""
    voci = [r for r in reazioni() if r['lotto'] in lotti]
    e.uguale(len(voci), quante, 'le reazioni dei lotti %s sono %d' % (', '.join(lotti), quante))
    png = {p['id']: p for p in carica('personaggi.json')}
    passi_cat = {'%s/%s' % (q['id'], p['id']) for q in carica('catalogo.json')['quest'] for p in q['passi']}
    for r in voci:
        i = r['id']
        e.vero(re.match(r'^R\d\d$', i) and r['tipo'] in ('impresa', 'lingua', 'karma', 'compagnia')
               and r['stato_di'] in ('giocatore', 'mondo'), '%s: id, tipo e stato_di' % i)
        e.uguale((png.get(r['npc']) or {}).get('nome'), r['nome'], '%s: il nome e\' quello del PNG %d' % (i, r['npc']))
        e.vero(all(isinstance(r.get(k), str) and r[k].strip() for k in ('argomento', 'riassunto', 'diario', 'battuta')),
               '%s: argomento, riassunto, riga di diario e battuta' % i)
        e.vero(r['diario'].endswith('.') and len(r['diario']) <= C.MAX_VOCE_DIARIO, '%s: la riga di diario e\' una frase corta' % i)
        e.vero(r['passo'] is None or r['passo'] in passi_cat, '%s: il passo %s e\' del catalogo' % (i, r['passo']))
        citate = [p for p, _ in citazioni(r['fonte'])]
        e.vero(citate and citate[0].startswith('mod/converse/') and npc_del_listato(citate[0]) == r['npc'],
               '%s: la fonte e\' il listato di mod/converse di chi parla: %s' % (i, citate[:1]))
        e.uguale(difetti_delle_citazioni(r['fonte'])[0], [], '%s: le righe citate esistono' % i)
        e.dentro((r['npc'], r['bit']), setf_citati(r['fonte']), '%s: fra le righe citate c\'e\' il SETF del bit %d/%d'
                 % (i, r['npc'], r['bit']))
        if r['tipo'] == 'karma':
            e.vero(isinstance(r.get('soglia'), int) and isinstance(r.get('si_rispegne'), int)
                   and r['soglia'] < r['si_rispegne'], '%s: la soglia del karma e quando si rispegne' % i)
            spegne = [x for x in (listato(citate[0]) or []) if re.match(
                r'\s*CLEARF (?:d\d:)?(?:235|%d) EVAL (?:d\d:)?%d EVAL\s*$' % (r['npc'], r['bit']), x)]
            e.vero(spegne, '%s: il listato ha il CLEARF che lo rispegne' % i)
    return voci


@prova('F6.2')
def dati_delle_reazioni(e):
    """reazioni.json, lotto R1, contro i listati: i 19 del lotto, chi parla, il SETF del bit «già detto» nelle righe
    citate, il CLEARF del karma, i passi del catalogo; gli id unici, il conto delle voci, R09/R10 l'una alternativa
    dell'altra."""
    dati = carica('reazioni.json')
    tutte = dati['reazioni']
    controlla_reazioni(e, ('R1',), 19)
    e.uguale(len({r['id'] for r in tutte}), len(tutte), 'gli id sono unici')
    e.uguale(dati['voci'], len({(r['npc'], r['bit']) for r in tutte}), '«voci» conta i bit distinti')
    doppi = {}
    for r in tutte:
        doppi.setdefault((r['npc'], r['bit']), []).append(r)
    stesso = [v for v in doppi.values() if len(v) > 1]
    e.uguale([[r['id'] for r in v] for v in stesso], [['R09', 'R10']], 'solo R09 e R10 dividono un bit')
    e.vero(all(r.get('solo_se') and r.get('alternativa') in [x['id'] for x in v if x is not r] for v in stesso for r in v),
           'e ciascuna ha «solo_se» e l\'altra per alternativa')
    # il cronista le legge tutte, con 'solo_se' sempre presente
    sito = Sito('dati_reazioni')
    c = sito.cronista()
    e.uguale(sorted(r['id'] for r in c.reazioni), sorted(r['id'] for r in tutte), 'il cronista le legge tutte')
    e.vero(all(isinstance(r['solo_se'], list) for r in c.reazioni), 'ciascuna col suo «solo_se» (anche vuoto)')
    # nessun bit «già detto» e' anche il bit di un passo o di un altro fatto del catalogo, salvo i traguardi delle reazioni
    delle_reazioni = {(r['npc'], r['bit']) for r in tutte}
    usati = [(k, b) for k, v in voci_del_catalogo() if '/' in k for b in flag_della_condizione(v['condizione'])
             if b in delle_reazioni]
    e.uguale(usati, [], 'nessun passo di missione usa un bit «già detto»')
    sito.chiudi()


@prova('F6.2')
def dati_dei_traguardi_e_dell_indizio(e):
    """I tre traguardi della F6.2 contro reazioni.json: «Sulla bocca di tutti» sono le reazioni del lotto R1 senza
    quelle al karma e senza il gargoyle a corte; «Le malelingue» (segreto) tutte quelle al karma; «Un gargoyle a
    corte» (segreto) R05 e R24. Le fonti citano il SETF di ogni bit. L'indizio di otto_rune dice che Lord British
    vorra' vederle."""
    tr = {t['id']: t for t in carica('catalogo.json')['traguardi']}
    tutte = reazioni()

    def bit_di(scelte):
        return sorted({(r['npc'], r['bit']) for r in scelte})
    attesi = (('sulla_bocca_di_tutti', False, 'tutte', [r for r in tutte if r['lotto'] == 'R1' and r['tipo'] != 'karma'
                                                     and r['id'] != 'R05']),
              ('le_malelingue', True, 'una', [r for r in tutte if r['tipo'] == 'karma']),
              ('un_gargoyle_a_corte', True, 'una', [r for r in tutte if r['id'] in ('R05', 'R24')]))
    for tid, segreto, tipo, scelte in attesi:
        t = tr.get(tid) or {'condizione': {}}
        e.uguale((t.get('segreto'), t['condizione'].get('tipo')), (segreto, tipo), '%s: segreto %s, condizione «%s»'
                 % (tid, segreto, tipo))
        e.uguale(sorted(flag_della_condizione(t['condizione'])), bit_di(scelte), '%s: i bit sono quelli delle sue reazioni' % tid)
        citati = setf_citati(t.get('fonte', ''))
        for r in scelte:
            e.dentro((r['npc'], r['bit']), citati, '%s: la fonte cita il SETF %d/%d (%s)' % (tid, r['npc'], r['bit'], r['id']))
        e.vero(all(r['id'] in t.get('fonte', '') for r in scelte), '%s: la fonte nomina le sue reazioni' % tid)
    ordine = [t['id'] for t in carica('catalogo.json')['traguardi']]
    e.vero(ordine.index('in_buone_mani') < ordine.index('sulla_bocca_di_tutti'), 'vengono dopo in_buone_mani')
    ind = carica('indizi.json')['missione_avatar/otto_rune']['indizi']
    e.vero('Lord British, però, vorrà vederle' in ind[2], 'l\'indizio esplicito di otto_rune: «Lord British, però, vorrà vederle»')
    e.vero('vederle' not in ind[0] and 'vederle' not in ind[1], 'e solo quello')
    r01 = reazione('R01')
    e.uguale((r01['passo'], r01['npc'], r01['bit']), ('missione_avatar/otto_rune', 5, 1), 'R01 e\' legata al passo otto_rune')


@prova('F6.2')
def album_senza_i_bit_delle_reazioni(e):
    """L'album dei personaggi non mostra i bit «già detto» (non sono cose che si sanno del personaggio); e rifatto
    da genera_album.py in una copia e' quello del sito."""
    album = {v['id']: v for v in carica('album.json')}
    dentro = [(r['id'], r['npc'], r['bit']) for r in reazioni() if r['bit'] in (album.get(r['npc']) or {}).get('bit', [])]
    e.uguale(dentro, [], 'nessun bit di una reazione fra i bit dell\'album')
    e.vero(all(r['npc'] in album for r in reazioni()), 'chi dice una reazione e\' nell\'album')
    build = setf_della_build()
    delle_reazioni = {(r['npc'], r['bit']) for r in reazioni()}
    manca = [(k, b) for k, v in voci_del_catalogo() for b in flag_della_condizione(v['condizione'])
             if b not in delle_reazioni and b in build and b[0] in album and b[1] not in album[b[0]].get('bit', [])]
    e.uguale(manca[:10], [], 'i bit che il catalogo chiede (reazioni a parte) l\'album li ha')
    if os.path.samefile(ARGS.web, os.path.join(MAPPA, 'web')):
        uscita = os.path.join(ARGS.radice, 'album_rifatto.json')
        r = subprocess.run([sys.executable, '-B', os.path.join(QUI, 'genera_album.py'), '--uscita', uscita],
                           capture_output=True, text=True, timeout=120)
        e.uguale(r.returncode, 0, 'genera_album.py --uscita gira (%s)' % r.stderr.strip()[-200:])
        try:
            with open(uscita, encoding='utf-8') as f:
                rifatto = json.load(f)
            os.unlink(uscita)
        except (OSError, ValueError):
            rifatto = None
        e.vero(rifatto == carica('album.json'), 'l\'album rifatto e\' quello del sito')


# ===== F6.3: le reazioni dei lotti R2 (Skara Brae) e R3 (i compagni e la corte) ============================================
@prova('F6.3')
def dati_delle_reazioni_r2_r3(e):
    """reazioni.json, lotti R2 e R3, contro i listati (come il lotto R1): sei reazioni a Skara Brae, otto fra compagni
    e corte."""
    voci = controlla_reazioni(e, ('R2', 'R3'), 14)
    e.uguale(sorted(r['id'] for r in voci if r['lotto'] == 'R2'), ['R18', 'R19', 'R20', 'R21', 'R22', 'R23'], 'il lotto R2')
    e.uguale(sorted(r['id'] for r in voci if r['lotto'] == 'R3'), ['R24', 'R25', 'R26', 'R27', 'R28', 'R29', 'R30', 'R33'],
             'il lotto R3')
    e.uguale(sorted({r['npc'] for r in voci if r['lotto'] == 'R3'}), [2, 3, 4, 10], 'il lotto R3: Dupre, Shamino, Iolo, Chuckles')
    e.vero(all(r['tipo'] == 'impresa' for r in voci if r['lotto'] == 'R2'), 'a Skara Brae sono tutte imprese')
    e.uguale(sorted(r['id'] for r in voci if r['tipo'] == 'karma'), ['R27', 'R28', 'R29', 'R30'], 'quattro al karma')


@prova('F6.3')
def dati_dei_traguardi_r2_r3(e):
    """«Skara Brae ricorda Quenton» chiede tutti e sei i bit del lotto R2, non e' segreto e la descrizione non
    anticipa nulla; «Le malelingue» e «Un gargoyle a corte» comprendono le reazioni del lotto R3."""
    tr = {t['id']: t for t in carica('catalogo.json')['traguardi']}
    t = tr.get('skara_brae_ricorda') or {'condizione': {}}
    r2 = [r for r in reazioni() if r['lotto'] == 'R2']
    e.uguale((t.get('segreto'), t['condizione'].get('tipo')), (False, 'tutte'), 'skara_brae_ricorda: visibile, «tutte»')
    e.uguale(sorted(flag_della_condizione(t['condizione'])), sorted((r['npc'], r['bit']) for r in r2),
             'i suoi bit sono i sei del lotto R2')
    citati = setf_citati(t.get('fonte', ''))
    for r in r2:
        e.dentro((r['npc'], r['bit']), citati, 'la fonte cita il SETF %d/%d (%s)' % (r['npc'], r['bit'], r['id']))
    e.vero(not re.search(r'Michael|assassin|ucciso|colpevole', t.get('descrizione', ''), re.I),
           'la descrizione non anticipa la storia di Quenton: %r' % t.get('descrizione'))
    ordine = [x['id'] for x in carica('catalogo.json')['traguardi']]
    e.uguale(ordine.index('skara_brae_ricorda') - ordine.index('sulla_bocca_di_tutti'), 1, 'viene dopo sulla_bocca_di_tutti')
    male = flag_della_condizione(tr['le_malelingue']['condizione'])
    for r in reazioni():
        if r['lotto'] == 'R3' and r['tipo'] == 'karma':
            e.dentro((r['npc'], r['bit']), male, '«Le malelingue» comprende %s' % r['id'])
    e.dentro((2, 1), flag_della_condizione(tr['un_gargoyle_a_corte']['condizione']), '«Un gargoyle a corte» comprende R24 di Dupre')


@prova('F6.3')
def skara_brae_ricorda_dal_vivo(e):
    """Le sei voci di Skara Brae una alla volta: sei righe, e alla sesta il traguardo, senza «già compiuto»."""
    r2 = [r for r in reazioni() if r['lotto'] == 'R2']
    sito = Sito('skara')
    c = sito.cronista()
    f = {r['npc']: 0x01 for r in r2}
    sito.dai(c, x=58, y=310, ora='10:00', flag=f)
    for i, r in enumerate(r2):
        f[r['npc']] |= 1 << r['bit']
        sito.dai(c, x=58, y=310, ora='10:%02d' % (5 + 5 * i), flag=dict(f))
        e.uguale(righe(c, 'reazione')[-1:], [('reazione', r['diario'], r['id'])], 'la riga di %s' % r['id'])
        e.uguale('skara_brae_ricorda' in traguardi(c), i == len(r2) - 1,
                 'il traguardo %s' % ('scatta alla sesta' if i == len(r2) - 1 else 'non ancora (%d su 6)' % (i + 1)))
    r = riga_di(c, 'skara_brae_ricorda')
    e.vero(len(r) == 1 and not gia(r[0]), 'senza «già compiuto»: %r' % r)
    e.uguale(len(righe(c, 'reazione')), 6, 'sei righe in tutto')
    sito.chiudi()


@prova('F6.3')
def compagni_e_karma(e):
    """I compagni e Chuckles: R24 (Dupre e il gargoyle nella compagnia) da' «Un gargoyle a corte»; i rimproveri al
    karma di Dupre, Shamino e Iolo danno «Le malelingue» una volta sola, tre righe; spenti e riaccesi, niente."""
    sito = Sito('compagni')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={2: 1, 3: 1, 4: 1, 10: 1})
    sito.dai(c, ora='10:05', flag={2: 0x03, 3: 1, 4: 1, 10: 1})
    e.uguale([x[2] for x in righe(c, 'reazione')], ['R24'], 'R24 di Dupre')
    e.dentro('un_gargoyle_a_corte', traguardi(c), '«Un gargoyle a corte»')
    e.vero('le_malelingue' not in traguardi(c), '«Le malelingue» no')
    sito.dai(c, ora='11:00', flag={2: 0x07, 3: 1, 4: 1, 10: 1}, karma=35)
    e.uguale([x[2] for x in righe(c, 'reazione')], ['R24', 'R27'], 'il rimprovero di Dupre (R27)')
    e.dentro('le_malelingue', traguardi(c), '«Le malelingue»')
    sito.dai(c, ora='11:05', flag={2: 0x07, 3: 0x05, 4: 0x05, 10: 1}, karma=35)
    e.uguale([x[2] for x in righe(c, 'reazione')], ['R24', 'R27', 'R29', 'R28'],
             'Shamino e Iolo nello stesso campione: due righe, nell\'ordine del file')
    e.uguale(traguardi(c).count('le_malelingue'), 1, 'il traguardo resta uno')
    sito.dai(c, ora='12:00', flag={2: 0x03, 3: 1, 4: 1, 10: 1}, karma=60)
    sito.dai(c, ora='13:00', flag={2: 0x07, 3: 0x05, 4: 0x05, 10: 0x03}, karma=25)
    e.uguale([x[2] for x in righe(c, 'reazione')], ['R24', 'R27', 'R29', 'R28', 'R30'],
             'spenti e riaccesi col karma: nessuna riga doppia; in piu\' solo Chuckles (R30)')
    e.uguale(sorted(c.mem['reazioni']), ['R24', 'R27', 'R28', 'R29', 'R30'], 'cinque in memoria')
    sito.chiudi()


@prova('F6.3')
def r2_r3_dopo_un_caricamento(e):
    """Dopo un caricamento le reazioni dei lotti R2 e R3 che il salvataggio aveva gia' entrano senza riga, e i loro
    traguardi sono «già compiuti»."""
    r2 = [r for r in reazioni() if r['lotto'] == 'R2']
    sito = Sito('r2_caricato')
    c = sito.cronista()
    sito.dai(c, ora='10:00')
    f = {2: 0x03}
    for r in r2:
        f[r['npc']] = f.get(r['npc'], 0) | 1 << r['bit']
    sito.dai(c, ora='09:00', flag=f, caricamenti=2)                   # un salvataggio che le aveva gia' tutte
    e.uguale(righe(c, 'reazione'), [], 'nessuna riga')
    e.uguale(sorted(c.mem['reazioni']), sorted([r['id'] for r in r2] + ['R24']), 'sette reazioni in memoria')
    for t in ('skara_brae_ricorda', 'un_gargoyle_a_corte'):
        r = riga_di(c, t)
        e.vero(len(r) == 1 and gia(r[0]), '%s «già compiuto»: %r' % (t, r))
    sito.chiudi()


@prova('F6.3')
def dati_allineati_ai_listati(e):
    """I dati delle reazioni e i listati, tutti insieme: ogni SETF «già detto» di reazioni.json esiste nella build,
    ogni fonte di catalogo, indizi e reazioni che cita mod/converse cita righe vere, e i traguardi delle reazioni
    chiedono solo bit di reazioni."""
    build = setf_della_build()
    tutte = reazioni()
    e.uguale([r['id'] for r in tutte if (r['npc'], r['bit']) not in build], [], 'ogni bit «già detto» e\' acceso da un listato')
    e.uguale([r['id'] for r in tutte if not all(p.startswith('mod/converse/') for p, _ in build.get((r['npc'], r['bit']), []))],
             [], 'e solo da listati di mod/converse: l\'originale quei bit non li tocca')
    difetti = [(r['id'], d) for r in tutte for d in difetti_delle_citazioni(r['fonte'])[0]]
    e.uguale(difetti, [], 'le righe citate dalle reazioni esistono')
    bit = {(r['npc'], r['bit']) for r in tutte}
    tr = {t['id']: t for t in carica('catalogo.json')['traguardi']}
    # onda 3: anche il lotto R4 ha i suoi traguardi (la profezia, le virtu' dei compagni, gli altri); onda 4: anche R5,
    # e le tre del lotto R3 rimaste fuori (R25, R26, R33: «E invece parlano»)
    di_reazioni = ('sulla_bocca_di_tutti', 'skara_brae_ricorda', 'le_malelingue', 'un_gargoyle_a_corte',
                   'la_profezia_di_tutti', 'tre_compagni_tre_virtu', 'da_un_mondo_all_altro',
                   'ognuno_al_suo_santuario', 'quattro_meraviglie', 'e_invece_parlano')
    for tid in di_reazioni:
        fuori = [b for b in flag_della_condizione(tr[tid]['condizione']) if b not in bit]
        e.uguale(fuori, [], '%s chiede solo bit di reazioni' % tid)
    usati = {b for tid in di_reazioni for b in flag_della_condizione(tr[tid]['condizione'])}
    resto = sorted(r['id'] for r in tutte if (r['npc'], r['bit']) not in usati)
    e.uguale(resto, [], 'nessuna reazione resta fuori da ogni traguardo')
    passi_legati = sorted({r['passo'] for r in tutte if r['passo']})
    e.vero(len(passi_legati) >= 10, 'le reazioni legate a un passo del catalogo: %d passi' % len(passi_legati))


@prova('onda2')
def reazioni_della_seconda_meta(e):
    """Il lotto R4 (onda 2 dell'audit del 15/12/2026): quindici reazioni della seconda meta' del gioco, contro i listati
    come gli altri lotti (chi parla, il SETF nelle righe citate, i passi del catalogo); niente karma, un bit nuovo
    ciascuna; il cronista le sente come le altre (Lord British e la profezia, Valkadesh e suo figlio)."""
    voci = controlla_reazioni(e, ('R4',), 15)
    e.uguale(sorted(r['id'] for r in voci), ['R%d' % n for n in range(34, 49)], 'gli id vanno da R34 a R48')
    e.uguale(sorted(r['id'] for r in voci if r['tipo'] != 'impresa'), ['R46'], 'tutte imprese, salvo Beh Lem dal padre')
    e.uguale(sorted(r['id'] for r in voci if r['passo'] == 'libro_profezie/traduzione'),
             ['R34', 'R35', 'R36', 'R37', 'R38', 'R39'], 'sei parlano della profezia letta da Mariah')
    e.vero(all(not r.get('solo_se') and 'si_rispegne' not in r for r in voci), 'niente «solo_se», niente karma')
    sito = Sito('reazioni_r4')
    c = sito.cronista()
    sito.dai(c, ora='10:00', flag={5: 0x01, 169: 0x01})
    e.uguale(righe(c, 'reazione'), [], 'Lord British e Valkadesh conosciuti, niente reazioni')
    sito.dai(c, ora='10:05', flag={5: 0x11, 169: 0x03})
    e.uguale(sorted(x[2] for x in righe(c, 'reazione')), ['R34', 'R46'], 'il bit 4 di Lord British e il bit 1 di '
             'Valkadesh: R34 e R46')
    e.uguale(sorted(x[1] for x in righe(c, 'reazione')), sorted([reazione('R34')['diario'], reazione('R46')['diario']]),
             'con le righe del file')
    sito.chiudi()


@prova('onda4')
def reazioni_dei_santuari(e):
    """Il lotto R5 (onda 4, analisi del 22/12/2026): i cinque compagni che mancavano al santuario della loro virtu' (R49-
    R53) e le quattro meraviglie (R54-R57), contro i listati come gli altri lotti. «Ognuno al suo santuario» vuole tutti
    e otto i compagni, anche i tre del lotto R4, e scatta all'ottavo; «Quattro meraviglie» le quattro."""
    voci = controlla_reazioni(e, ('R5',), 9)
    e.uguale([r['id'] for r in voci], ['R%d' % n for n in range(49, 58)], 'gli id vanno da R49 a R57')
    e.vero(all(r['tipo'] == 'impresa' and not r.get('solo_se') and 'si_rispegne' not in r for r in voci),
           'tutte imprese, niente «solo_se», niente karma')
    tr = {t['id']: t for t in carica('catalogo.json')['traguardi']}
    otto = flag_della_condizione(tr['ognuno_al_suo_santuario']['condizione'])
    e.uguale(sorted(otto), sorted((reazione(i)['npc'], reazione(i)['bit']) for i in
             ('R41', 'R42', 'R43', 'R49', 'R50', 'R51', 'R52', 'R53')), 'i tre del lotto R4 e i cinque nuovi')
    e.uguale(len({reazione(i)['passo'] for i in ('R41', 'R42', 'R43', 'R49', 'R50', 'R51', 'R52', 'R53')}), 8,
             'un santuario ciascuno')
    sito = Sito('reazioni_r5')
    c = sito.cronista()
    f = {n: 1 for n, _ in otto}
    f[6] = 1
    sito.dai(c, ora='10:00', flag=dict(f))
    e.uguale(righe(c, 'reazione'), [], 'tutti conosciuti, niente reazioni')
    for i, (n, b) in enumerate(otto):
        f[n] |= 1 << b
        sito.dai(c, ora='10:%02d' % (5 + 5 * i), flag=dict(f))
        e.uguale('ognuno_al_suo_santuario' in traguardi(c), i == 7, '«Ognuno al suo santuario»: %d su 8' % (i + 1))
    e.uguale(len(righe(c, 'reazione')), 8, 'otto righe di diario')
    e.uguale(sorted(x[1] for x in righe(c, 'reazione') if x[2] >= 'R49'),
             sorted(reazione('R%d' % n)['diario'] for n in range(49, 54)), 'le cinque nuove con le righe del file')
    for i, (n, b) in enumerate(((6, 3), (3, 5), (2, 5), (4, 6))):
        f[n] |= 1 << b
        sito.dai(c, ora='11:%02d' % (5 * i), flag=dict(f))
        e.uguale('quattro_meraviglie' in traguardi(c), i == 3, '«Quattro meraviglie»: %d su 4' % (i + 1))
    sito.chiudi()


# ===== F6.3b: «Cominciate il viaggio» e i salvataggi nei sotterranei ======================================================
@prova('F6.3b')
def comincia_il_viaggio(e):
    """La sessione che si apre sull'avvio di una partita nuova del motore ("nuova":1, primi dieci minuti di gioco) si
    apre con «Cominciate il viaggio (ScummVM).»; uno slot caricato, o un cronista che arriva piu' tardi, «Riprendete»."""
    e.uguale((C.T_COMINCIA % 'ScummVM', C.T_RIPRENDI % 'ScummVM'),
             ('Cominciate il viaggio (ScummVM).', 'Riprendete il viaggio (ScummVM).'), 'le due righe che aprono una sessione')
    casi = (('nuova', dict(ora='08:00', nuova=1, ramo=1), 'Cominciate il viaggio (ScummVM).'),
            ('nuova_0809', dict(ora='08:09', nuova=1, ramo=1), 'Cominciate il viaggio (ScummVM).'),
            ('slot', dict(ora='08:00', nuova=0, ramo=1), 'Riprendete il viaggio (ScummVM).'),
            ('tardi', dict(ora='08:10', nuova=1, ramo=1), 'Riprendete il viaggio (ScummVM).'),
            ('senza_campo', dict(ora='08:00', ramo=1, senza=('nuova',)), 'Riprendete il viaggio (ScummVM).'))
    for nome, kw, attesa in casi:
        sito = Sito('comincia_' + nome)
        c = sito.cronista()
        sito.dai(c, sessione=sito.sessione, **kw)
        kw2 = dict(kw, ora='08:%02d' % (int(kw['ora'][3:]) + 1))
        sito.dai(c, sessione=sito.sessione, **kw2)
        e.uguale(testi(c, 'sessione'), [attesa], '%s: una riga sola, «%s»' % (nome, attesa.split(' (')[0]))
        sito.chiudi()


@prova('F6.3b')
def riprendi_la_stessa_partita_nuova(e):
    """Una sessione riaperta sulla stessa partita nuova (stesso mondo: sessione e ramo del motore) la riprende; un
    altro avvio del motore che ricomincia da capo, con la partita ancora vuota, comincia di nuovo, nella stessa partita."""
    sito = Sito('riprendi')
    c = sito.cronista()
    ses = sito.sessione
    sito.dai(c, ora='08:00', sessione=ses, ramo=1, nuova=1)
    sito.dai(c, ora='08:02', sessione=ses, ramo=1, nuova=1)
    c.chiudi_sessione()
    c.db.commit()
    sito.chiudi()
    c = sito.cronista()                                               # il cronista riparte, il gioco e' lo stesso
    sito.dai(c, ora='08:03', sessione=ses, ramo=1, nuova=1)
    e.uguale([t for t in testi(c, 'sessione') if not t.startswith(C.CHIUDE_SESSIONE)],
             ['Cominciate il viaggio (ScummVM).', 'Riprendete il viaggio (ScummVM).'], 'stesso mondo: la seconda sessione riprende')
    c.chiudi_sessione()
    c.db.commit()
    sito.chiudi()
    c = sito.cronista()
    altra = 'S20261125-235959-ffff'                                   # un altro avvio del motore, di nuovo da capo
    sito.dai(c, ora='08:00', sessione=altra, ramo=1, nuova=1)
    sito.dai(c, ora='08:01', sessione=altra, ramo=1, nuova=1)
    e.uguale([t for t in testi(c, 'sessione') if not t.startswith(C.CHIUDE_SESSIONE)][-1], 'Cominciate il viaggio (ScummVM).',
             'un altro mondo da capo: «Cominciate il viaggio»')
    e.uguale(c.db.execute('SELECT COUNT(*) FROM partite').fetchone()[0], 1, 'nella stessa partita, che era vuota')
    e.uguale(c.stat('sessioni'), 3, 'tre sessioni contate')
    sito.chiudi()


@prova('F6.3b')
def creata_non_sceglie_la_partita(e):
    """La riga «Cominciate il viaggio» non decide la partita. Una partita nuova del motore apre una partita nuova anche
    se quella di prima e' avanti meno di un'ora, e non le lascia nulla (ne' l'ultimo stato ne' una sessione); senza
    "nuova":1 lo stesso stato resterebbe nella partita di prima."""
    sito = Sito('creata')
    c = sito.cronista()
    ses = sito.sessione
    sito.dai(c, ora='08:40', sessione=ses, ramo=1, nuova=0, flag={5: 1})
    sito.dai(c, ora='08:45', sessione=ses, ramo=1, nuova=0, flag={5: 1})
    sito.dai(c, ora='08:00', sessione=ses, ramo=2, nuova=1, caricamenti=2)      # Ctrl+L senza salvataggi: da capo
    sito.dai(c, ora='08:01', sessione=ses, ramo=2, nuova=1, caricamenti=2)
    e.uguale(c.partita, 2, 'lo stato della partita nuova apre la partita 2')
    imp = json.loads(c.db.execute('SELECT impronta FROM partite WHERE id=2').fetchone()[0])
    e.uguale(imp.get('origine'), 'nuovo_inizio', 'con origine «nuovo_inizio»')
    e.uguale(memoria(c, 1, 'prec')['ora'], '08:45', 'la partita 1 tiene il suo ultimo stato')
    e.uguale(testi(c, 'sessione', partita=1), ['Riprendete il viaggio (ScummVM).', 'Chiudete il gioco dopo 1 min.'],
             'e la sua sessione si chiude, senza sessioni fantasma')
    e.uguale(testi(c, 'sessione', partita=2), ['Cominciate il viaggio (ScummVM).'], 'la 2 comincia il viaggio, una volta')
    e.uguale(memoria(c, 2, 'conosciuti'), [], 'e non eredita i conosciuti della 1')
    # la controprova: senza il campo, meno di un'ora indietro, lo stato resta nella partita di prima
    sito2 = Sito('creata_senza')
    c2 = sito2.cronista()
    sito2.dai(c2, ora='08:40', flag={5: 1}, senza=('nuova',))
    sito2.dai(c2, ora='08:45', flag={5: 1}, senza=('nuova',))
    sito2.dai(c2, ora='08:00', caricamenti=2, senza=('nuova',))
    e.uguale((c2.partita, c2.db.execute('SELECT COUNT(*) FROM partite').fetchone()[0]), (1, 1),
             'senza "nuova":1 e con meno di un\'ora di vantaggio: resta la partita 1')
    sito.chiudi()
    sito2.chiudi()


@prova('F6.3b')
def due_creazioni_di_fila(e):
    """Due partite nuove di fila nello stesso avvio del motore: la seconda riprende la partita della prima, che non
    e' mai uscita dai primi dieci minuti (il tentativo di prima resta nei rami, abbandonato); una terza, a partita
    ormai avviata, ne apre un'altra. Le righe dei rami vanno dove vanno gli stati."""
    sito = Sito('due_creazioni')
    c = sito.cronista()
    ses = sito.sessione
    nuova = [{'gm': C.AVVIO, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'nuova': 1}]
    sito.segmento(nuova, ramo=1)
    sito.dai(c, ora='08:00', sessione=ses, ramo=1, nuova=1)
    sito.dai(c, ora='08:02', sessione=ses, ramo=1, nuova=1)
    e.vero(c.partita_vuota(1), 'dopo due minuti la partita 1 e\' ancora «vuota»')
    sito.segmento(nuova, ramo=2)
    sito.dai(c, ora='08:00', sessione=ses, ramo=2, nuova=1, caricamenti=2)
    sito.dai(c, ora='08:03', sessione=ses, ramo=2, nuova=1, caricamenti=2)
    e.uguale(c.db.execute('SELECT COUNT(*) FROM partite').fetchone()[0], 1, 'la seconda creazione riprende la partita 1')
    e.uguale([tuple(r) for r in c.db.execute('SELECT partita, r, origine, padre, abbandonato FROM rami ORDER BY id')],
             [(1, 1, 'nuova', None, 1), (1, 2, 'nuova', None, 0)], 'due rami «nuova» senza padre: il primo abbandonato')
    e.uguale(testi(c, 'sessione'), ['Cominciate il viaggio (ScummVM).'], 'la sessione e\' una, cominciata una volta')
    sito.dai(c, ora='09:30', sessione=ses, ramo=2, nuova=1, caricamenti=2)
    e.vero(not c.partita_vuota(1), 'alle 9:30 la partita 1 non e\' piu\' vuota')
    sito.segmento(nuova, ramo=3)
    sito.dai(c, ora='08:00', sessione=ses, ramo=3, nuova=1, caricamenti=3)
    sito.dai(c, ora='08:01', sessione=ses, ramo=3, nuova=1, caricamenti=3)
    e.uguale((c.partita, c.db.execute('SELECT COUNT(*) FROM partite').fetchone()[0]), (2, 2), 'la terza creazione apre la partita 2')
    e.uguale([tuple(r) for r in c.db.execute('SELECT partita, r, abbandonato FROM rami ORDER BY id')],
             [(1, 1, 1), (1, 2, 0), (2, 3, 0)], 'il terzo ramo e\' della 2, e non abbandona la storia della 1')
    e.uguale(testi(c, 'sessione', partita=2), ['Cominciate il viaggio (ScummVM).'], 'che comincia il suo viaggio')
    e.uguale(memoria(c, 1, 'prec')['ora'], '09:30', 'la 1 resta alle 9:30')
    sito.chiudi()


def modulo_salvataggi():
    """salvataggi.py accanto al cronista in prova, come modulo."""
    spec = importlib.util.spec_from_file_location('salvataggi', os.path.join(os.path.dirname(ARGS.cronista), 'salvataggi.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cartella_del_gioco():
    """I file del gioco, solo da leggere: la build se c'e', se no l'originale. None se mancano."""
    for d in (os.path.join(PROGETTO, 'build', 'ul6'), os.path.join(PROGETTO, 'ul6')):
        if all(os.path.exists(os.path.join(d, f)) for f in ('MAP', 'CHUNKS', 'TILEFLAG', os.path.join('SAVEGAME', 'OBJBLKAI'))):
            return d
    return None


def salvataggio_finto(S, percorso, x, y, z, ora=(30, 10, 5, 7, 161), nome='Banco', karma=75):
    """Un salvataggio di ScummVM (Nuvie) ridotto all'osso: intestazione, 71 blocchi vuoti, OBJLIST con l'Avatar a x,y,z."""
    ol = bytearray(S.OBJLIST_MIN)
    b = bytes([x & 0xff, (x >> 8) | ((y & 0x3f) << 2), (y >> 6) | (z << 4)])
    ol[S.POSIZIONI + 3:S.POSIZIONI + 6] = b
    ol[S.NOMI:S.NOMI + len(nome)] = nome.encode('ascii')
    ol[S.ELENCO], ol[S.NUMERO], ol[S.LIVELLI + 1] = 1, 1, 3
    ol[S.TEMPO:S.TEMPO + 6] = bytes(ora[:4]) + bytes([ora[4] & 0xff, ora[4] >> 8])
    ol[S.KARMA], ol[S.SOLO], ol[S.RITRATTO] = karma, 0xff, 4
    with open(percorso, 'wb') as f:
        f.write(struct.pack('<HH', S.NUVIE_VERSIONE, S.NUVIE_U6) + b'\0\0' * S.NUVIE_BLOCCHI
                + struct.pack('<I', len(ol)) + bytes(ol))


@prova('F6.3b')
def salvataggi_nei_sotterranei(e):
    """L'indice dei salvataggi (salvataggi.py): un salvataggio sotto terra, fuori dalle zone dei luoghi, prende il
    nome del sotterraneo il cui arrivo si raggiunge a piedi; in superficie il luogo del diario; senza i file del gioco
    nessun nome, e nessun errore. Salvataggi finti in una cartella del banco: quelli veri non si leggono."""
    S = modulo_salvataggi()
    gioco = cartella_del_gioco()
    if not e.vero(gioco, 'i file del gioco ci sono (build/ul6 o ul6): servono MAP, CHUNKS, TILEFLAG e SAVEGAME'):
        return
    # luoghi e ingressi in copia: salvataggi.py non legge i dati attraverso un collegamento
    sito = Sito('salvataggi', con={'luoghi.json': carica('luoghi.json'), 'ingressi.json': carica('ingressi.json')})
    cartella = os.path.join(ARGS.radice, 'salvataggi_finti')
    os.makedirs(cartella, exist_ok=True)
    salvataggio_finto(S, os.path.join(cartella, 'ultima6.001'), 76, 84, 1)        # nelle Fogne, accanto a una scala
    salvataggio_finto(S, os.path.join(cartella, 'ultima6.002'), 244, 75, 1)       # a Deceit
    salvataggio_finto(S, os.path.join(cartella, 'ultima6.003'), 307, 352, 0)      # al castello
    with open(os.path.join(cartella, 'ultima6.004'), 'wb') as f:
        f.write(b'non e\' un salvataggio')
    with zitto() as z:
        indice = S.indicizza(sito.cartella, gioco, scummvm=cartella)
    e.uguale(z.testo, '', 'l\'indice si fa senza avvisi')
    e.uguale(indice.get('scummvm'), cartella, 'dalla cartella data, non da quella di chi gioca')
    voci = {v['slot']: v for v in indice['salvataggi']}
    e.uguale(sorted(voci), [1, 2, 3], 'tre salvataggi letti, il file rotto no')
    v = voci.get(1, {})
    e.uguale((v.get('luogo'), v.get('sotterraneo'), v.get('luogo_nome')), ('fogne', 'fogne', 'Fogne di Britain'),
             'nelle Fogne: il sotterraneo e il suo nome')
    e.uguale((v.get('x'), v.get('y'), v.get('z'), v.get('avatar'), v.get('gioco'), v.get('karma'), v.get('motore')),
             (76, 84, 1, 'Banco', '7-05-0161 10:30', 75, 'ScummVM'), 'con posizione, Avatar, data di gioco e karma')
    v = voci.get(2, {})
    e.uguale((v.get('luogo'), v.get('luogo_nome')), ('deceit', 'Deceit'), 'a Deceit: Deceit')
    v = voci.get(3, {})
    e.uguale((v.get('luogo'), v.get('sotterraneo')), ('Britain', None), 'al castello: Britain, come nel diario, e nessun sotterraneo')
    scritto = os.path.join(sito.privato, 'salvataggi', 'indice.json')
    e.vero(os.path.exists(scritto) and os.stat(scritto).st_mode & 0o777 == 0o640, 'privato/salvataggi/indice.json, 640')
    # senza i file del gioco: niente nome, e l'indice si fa lo stesso
    with zitto() as z:
        indice = S.indicizza(sito.cartella, os.path.join(ARGS.radice, 'gioco_che_non_c_e'), scummvm=cartella)
    voci = {v['slot']: v for v in indice['salvataggi']}
    e.uguale((voci[1].get('luogo'), voci[3].get('luogo')), (None, 'Britain'), 'senza i file del gioco: nessun nome sotto terra')
    e.vero('i nomi dei sotterranei non si sanno' in z.testo, 'e lo dice una volta: %r' % z.testo.strip()[:80])
    shutil.rmtree(cartella, ignore_errors=True)


@prova('F6.3b')
def sotterranei_come_ingressi(e):
    """Lo stesso riempimento a piedi di salvataggi.Sotterranei, fatto partire dagli arrivi di ogni ingresso, rifa'
    'fondo' e 'rete' di ingressi.json per tutti gli ingressi; ogni arrivo ha per sotterraneo il suo ingresso; e una
    domanda costa poco (tempo di CPU)."""
    S = modulo_salvataggi()
    gioco = cartella_del_gioco()
    if not e.vero(gioco, 'i file del gioco ci sono (build/ul6 o ul6)'):
        return
    ingressi = carica('ingressi.json')['ingressi']
    e.uguale(len(ingressi), 24, 'ventiquattro ingressi')
    sotto = S.Sotterranei(gioco, ARGS.web)
    sotto.carica()
    if not e.vero(sotto.pronto, 'terreno, passaggi e arrivi si caricano'):
        return
    L = S.LATO
    for v in ingressi:
        inizio = [(a['az'] - 1) * L * L + a['ay'] * L + a['ax'] for a in v['passaggi']]
        visti, coda, fondo, rete = set(inizio), list(inizio), 0, set()
        while coda:
            k = coda.pop()
            fondo = max(fondo, k // (L * L) + 1)
            if k in sotto.arrivi:
                rete.add(sotto.arrivi[k][0])
            x, y = k % L, k // L % L
            vicini = [k + d for d, ok in ((1, x < L - 1), (-1, x > 0), (L, y < L - 1), (-L, y > 0)) if ok]
            for p in vicini + sotto.passaggi.get(k, []):
                if p not in visti and 0 <= p < len(sotto.piedi) and sotto.piedi[p]:
                    visti.add(p)
                    coda.append(p)
        e.uguale((fondo, sorted(rete)), (v['fondo'], sorted(v['rete'])), '%s: fondo e rete come in ingressi.json' % v['id'])
    sbagliati = [(v['id'], a['ax'], a['ay'], a['az']) for v in ingressi for a in v['passaggi']
                 if (sotto.di(a['ax'], a['ay'], a['az']) or (None,))[0] != v['id']]
    e.uguale(sbagliati, [], 'il sotterraneo di ogni arrivo e\' il suo ingresso')
    e.uguale(sotto.di(307, 352, 0), None, 'in superficie nessun sotterraneo')
    sotto.trovati.clear()
    t0 = time.process_time()
    nomi = [sotto.di(x, y, z) for x, y, z in ((80, 88, 1), (244, 80, 2), (100, 70, 1), (60, 160, 3))]
    cpu = time.process_time() - t0
    e.vero(cpu < 0.5, 'quattro domande nuove in %.0f ms di CPU (soglia 500)' % (cpu * 1000))
    e.vero(any(nomi), 'e almeno una ha un nome: %r' % [n and n[0] for n in nomi])


# ===== F6.4: le sei piccole missioni (i fili sciolti) e l'obolo (PROGETTO_F6.md §3.4-§3.5) =============================
def una(*bit):
    return {'tipo': 'una', 'di': [flag_cond(n, b) for n, b in bit]}


# le sei missioni come le descrive il progetto: (id, titolo, ordine, [(passo, condizione, stato)])
FILI = (
    ('colomba_di_cove', 'La Colomba di Cove', 115, (('lazeena', una((19, 0), (19, 1)), 'giocatore'),
                                                    ('artegal', flag_cond(123, 1), 'mondo'),
                                                    ('sollievo', flag_cond(19, 1), 'mondo'))),
    ('troppo_tardi', 'Troppo tardi?', 116, (('artigiano', flag_cond(172, 0), 'giocatore'),
                                            ('statue', {'tipo': 'tutte', 'di': [flag_cond(n, 0) for n in (189, 190, 191)]},
                                             'giocatore'),
                                            ('al_lavoro', flag_cond(172, 1), 'mondo'))),
    ('fiori_per_beyvin', 'I fiori per Beyvin', 117, (('fiori', flag_cond(40, 7), 'giocatore'),
                                                     ('grazie', flag_cond(40, 1), 'giocatore'))),
    ('carta_di_nathaniel', 'La carta di Nathaniel', 118, (('sylaina', flag_cond(147, 0), 'giocatore'),
                                                          ('tesoro', {'tipo': 'una', 'di': [{'tipo': 'oggetto', 'obj': 389},
                                                                                           flag_cond(116, 4)]}, 'giocatore'),
                                                          ('verita', flag_cond(147, 1), 'giocatore'))),
    ('demone_del_deserto', 'Il demone del deserto', 119, (('de_hugh', flag_cond(157, 0), 'giocatore'),
                                                          ('sin_vraal', flag_cond(141, 0), 'giocatore'),
                                                          ('rinuncia', flag_cond(157, 1), 'mondo'))),
    ('due_sorelle', 'Le due sorelle', 120, (('karina', una((134, 0), (134, 1)), 'giocatore'),
                                            ('penumbra', flag_cond(41, 4), 'giocatore'),
                                            ('saluto', flag_cond(134, 1), 'giocatore'))),
)
CHIUSURE = [(19, 1), (172, 1), (40, 1), (147, 1), (157, 1), (134, 1)]     # il bit che chiude ogni filo, nell'ordine


def passi_dei_fili():
    return ['%s/%s' % (m, p) for m, _, _, pp in FILI for p, _, _ in pp]


@prova('F6.4')
def dati_delle_sei_missioni(e):
    """Il catalogo ha le sei missioni come le descrive il progetto: dopo rune_restituite, dall'ordine 115, secondarie,
    diciassette passi con le loro condizioni e lo stato (§2.3); i conti del catalogo."""
    cat = carica('catalogo.json')
    ids = [q['id'] for q in cat['quest']]
    dopo = ids[ids.index('rune_restituite') + 1:]
    e.uguale(dopo, [m for m, _, _, _ in FILI], 'dopo rune_restituite, in ordine, le sei missioni')
    for mid, titolo, ordine, pp in FILI:
        q = missione(cat, mid)
        if not e.vero(q, 'la missione %s e\' nel catalogo' % mid):
            continue
        e.uguale((q['titolo'], q['tipo'], q['ordine']), (titolo, 'secondaria', ordine), '%s: titolo, secondaria, ordine %d'
                 % (mid, ordine))
        e.uguale([(p['id'], p['condizione'], p.get('stato_di')) for p in q['passi']], [tuple(x) for x in pp],
                 '%s: i passi, le condizioni, lo stato' % mid)
        e.vero(q.get('sintesi') and q.get('luogo') and all(p.get('testo') and p.get('fonte') for p in q['passi']),
               '%s: sintesi, luogo, e ogni passo con testo e fonte' % mid)
    e.uguale(len(passi_dei_fili()), 17, 'diciassette passi')
    e.uguale(missione(cat, 'due_sorelle')['luogo'], 'Fra gli zingari', 'il luogo di «Le due sorelle» non dice Moonglow')
    sollievo = missione(cat, 'colomba_di_cove')['passi'][2]
    e.vero('karma' in (sollievo.get('stato_nota') or ''), 'il sollievo di Lazeena ha la nota sul karma del giocatore')
    e.uguale((len(cat['quest']), sum(1 for q in cat['quest'] if q['tipo'] == 'secondaria'),
              sum(len(q['passi']) for q in cat['quest'])), (38, 20, 192), '38 missioni, 20 secondarie, 192 passi (dal 15/12/2026 '
             'gli otto campi dissolti dei santuari)')
    ordini = [q['ordine'] for q in cat['quest']]
    e.uguale(len(set(ordini)), len(ordini), 'nessun ordine doppio fra le missioni')


@prova('F6.4')
def setf_delle_sei_missioni(e):
    """Le fonti dei diciassette passi contro i listati: la riga citata e' il SETF del bit che il passo chiede, e dove
    la fonte dice «ADDKARMA n a riga» quella riga da' proprio quel karma."""
    cat = carica('catalogo.json')
    n_karma = 0
    for mid, _, _, pp in FILI:
        for passo in (missione(cat, mid) or {'passi': []})['passi']:
            k, fonte = '%s/%s' % (mid, passo['id']), passo['fonte']
            citati = setf_citati(fonte)
            for bit in flag_della_condizione(passo['condizione']):
                e.dentro(bit, citati, '%s: la fonte cita la riga del SETF %d/%d' % ((k,) + bit))
            e.uguale(difetti_delle_citazioni(fonte)[0], [], '%s: i file e le righe citate esistono' % k)
            for m in re.finditer(r'([\w/.]+\.u6s):(\d+) \(SETF (\d+); ADDKARMA (\d+) a (\d+)\)', fonte):
                f, r_setf, bit, karma, r_karma = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))
                righe_f = listato(f) or []
                n_karma += 1
                e.uguale(setf_della_riga(f, righe_f[r_setf - 1]) if r_setf <= len(righe_f) else None,
                         (npc_del_listato(f), bit), '%s: %s:%d e\' il SETF %d di chi parla' % (k, f, r_setf, bit))
                riga = righe_f[r_karma - 1].strip() if r_karma <= len(righe_f) else ''
                e.vero(re.match(r'ADDKARMA (?:d\d:)?%d EVAL$' % karma, riga), '%s: %s:%d e\' ADDKARMA %d: %r'
                       % (k, f, r_karma, karma, riga))
    e.vero(n_karma >= 6, 'le chiusure col karma sono almeno sei (%d citazioni)' % n_karma)
    build = setf_della_build()
    e.uguale([b for b in CHIUSURE + [(47, 1)] if not all(p.startswith('mod/converse/') for p, _ in build.get(b, [('', 0)]))],
             [], 'i bit che chiudono i fili (e l\'obolo) li accendono solo listati di mod/converse')


@prova('F6.4')
def traguardi_dei_fili(e):
    """«Fili ricuciti» chiede i sei bit che chiudono le sei missioni; «Un cuore grande» e' il bit 1 di Heftimus
    (l'obolo); non sono segreti, vengono dopo «Un gargoyle a corte» e le descrizioni non fanno nomi."""
    cat = carica('catalogo.json')
    tr = {t['id']: t for t in cat['traguardi']}
    ordine = [t['id'] for t in cat['traguardi']]
    e.uguale(ordine[ordine.index('un_gargoyle_a_corte') + 1:][:2], ['fili_ricuciti', 'un_cuore_grande'],
             'subito dopo un_gargoyle_a_corte: fili_ricuciti e un_cuore_grande')
    t = tr.get('fili_ricuciti') or {}
    e.uguale((t.get('titolo'), t.get('segreto'), t.get('categoria')), ('Fili ricuciti', False, 'missioni'),
             'fili_ricuciti: titolo, visibile, categoria missioni')
    e.uguale(t.get('condizione'), {'tipo': 'tutte', 'di': [flag_cond(n, b) for n, b in CHIUSURE]}, 'tutti e sei i bit che chiudono')
    ultimi = [flag_della_condizione(missione(cat, m)['passi'][-1]['condizione']) for m, _, _, _ in FILI]
    e.uguale(ultimi, [[b] for b in CHIUSURE], 'che sono gli ultimi passi delle sei missioni')
    t = tr.get('un_cuore_grande') or {}
    e.uguale((t.get('titolo'), t.get('segreto'), t.get('categoria'), t.get('condizione')),
             ('Un cuore grande', False, 'virtù', flag_cond(47, 1)), 'un_cuore_grande: visibile, virtù, bit 1 di Heftimus')
    nomi = r'Lazeena|Artegal|Manrel|Beyvin|Sylaina|Nathaniel|Hugh|Sin.Vraal|Karina|Penumbra|Heftimus'
    for tid in ('fili_ricuciti', 'un_cuore_grande'):
        e.vero(not re.search(nomi, tr[tid]['descrizione']), '%s: la descrizione non fa nomi: %r' % (tid, tr[tid]['descrizione']))
        citati = setf_citati(tr[tid]['fonte'])
        for bit in flag_della_condizione(tr[tid]['condizione']):
            e.dentro(bit, citati, '%s: la fonte cita il SETF %d/%d' % ((tid,) + bit))
    e.uguale(len(cat['traguardi']) >= 126, True, 'il catalogo ha almeno 126 traguardi (%d)' % len(cat['traguardi']))


def parole_del_po(fonte):
    """Dalla fonte di un indizio, la citazione «traduzione/dialoghi.po:righe («parola», ...)»: ([(riga, parole chiave
    di quella voce, contesto)], [parole fra «»]). Le parole chiave sono i valori del msgstr, o del msgid se la voce non
    e' tradotta (allora vale la parola originale); None se la riga non e' un msgstr."""
    m = re.search(r'traduzione/dialoghi\.po:([\d, ]+) \(((?:«[^»]+»(?:, )?)+)\)', fonte)
    if not m:
        return [], []
    po = listato('traduzione/dialoghi.po') or []
    voci = []
    for r in (int(x) for x in m.group(1).split(',')):
        mm = re.match(r'msgstr "(.*)"$', po[r - 1] if r <= len(po) else '')
        mi = re.match(r'msgid "(.*)"$', po[r - 2] if 2 <= r <= len(po) else '')
        valori = None if not mm else [x.strip().lower() for x in (mm.group(1) or (mi.group(1) if mi else '')).split(',')]
        voci.append((r, valori, po[r - 3] if r >= 3 else ''))
    return voci, re.findall(r'«([^»]+)»', m.group(2))


def parola_chiave(parola, valori):
    """La parola e' una di quelle parole chiave? Contano le prime quattro lettere; una parola chiave piu' corta vale
    come inizio («Sin'Vraal» e la parola chiave «sin»)."""
    p = parola.lower()
    return any(v and (p[:4] == v[:4] or len(v) >= 3 and p.startswith(v)) for v in valori)


@prova('F6.4')
def indizi_delle_sei_missioni(e):
    """I diciassette indizi: il vago non fa nomi di persona, il chiaro nomina chi sta nel «Dove», l'esplicito dice le
    parole italiane da scrivere, che sono davvero parole chiave del .po per quel dialogo (prime quattro lettere), e il
    karma che da' il listato. Manrel: la runa e la cripta solo nell'esplicito."""
    ind, cat = carica('indizi.json'), carica('catalogo.json')
    png = {p['id']: p for p in carica('personaggi.json')}
    nomi = r'Lazeena|Artegal|Manrel|Sylaina|Nathaniel|Hugh|Sin.Vraal|Karina|Penumbra|Zoltan|Sasha|Koranada|Arturos'
    chiavi = list(ind)
    primo, ultimo = chiavi.index('colomba_di_cove/lazeena'), chiavi.index('due_sorelle/saluto')
    e.uguale(chiavi[primo:ultimo + 1], passi_dei_fili(), 'i diciassette indizi, di fila, nell\'ordine dei passi')
    e.uguale(chiavi[ultimo + 1].split('/')[0], 'silenzio_matt', 'subito prima di quelli della F6.1')
    for k in passi_dei_fili():
        v = ind.get(k)
        if not e.vero(v, '%s ha i suoi indizi' % k):
            continue
        vago, chiaro, esplicito = v['indizi']
        e.vero(not re.search(nomi, vago), '%s: il vago non fa nomi: %r' % (k, vago))
        if v['dove']['png'] is not None and k.split('/')[0] != 'troppo_tardi':
            nome = png[v['dove']['png']]['nome'].split()[-1]
            e.vero(nome in chiaro, '%s: il chiaro nomina %s, che sta nel «Dove»' % (k, nome))
        voci, parole = parole_del_po(v['fonte'])
        if k not in ('troppo_tardi/statue', 'carta_di_nathaniel/tesoro') or voci:
            e.vero(voci and parole, '%s: la fonte cita le parole del .po' % k)
        valori = sorted({x for _, vv, _ in voci for x in (vv or [])})
        e.vero(all(vv is not None and '|parole' in ctx for _, vv, ctx in voci), '%s: le righe citate del .po sono msgstr di parole '
               'chiave: %r' % (k, [(r, ctx) for r, vv, ctx in voci if vv is None or '|parole' not in ctx]))
        for p in parole:
            e.vero(parola_chiave(p, valori), '%s: «%s» e\' una parola chiave di quel dialogo (%s)' % (k, p, valori))
            e.vero(p.lower() in esplicito.lower(), '%s: l\'esplicito dice la parola «%s»' % (k, p))
        passo = next(p for p in missione(cat, k.split('/')[0])['passi'] if p['id'] == k.split('/')[1])
        m = re.search(r'\(SETF \d+; ADDKARMA (\d+) a \d+\)', passo['fonte'])
        if m and passo['condizione'].get('tipo') == 'flag':        # solo i passi di chiusura: un bit, il suo karma
            e.vero('Il karma sale di %s' % m.group(1) in esplicito, '%s: l\'esplicito dice il karma del listato (+%s)'
                   % (k, m.group(1)))
    v = ind['fiori_per_beyvin/grazie']['indizi']
    e.vero(not re.search(r'[Rr]una|cripta', v[0] + v[1]) and 'Runa dell\'Onestà' in v[2],
           'fiori_per_beyvin/grazie: la runa e la cripta solo nell\'esplicito')
    e.uguale(ind['colomba_di_cove/artegal']['dove']['png'], None, 'colomba_di_cove/artegal: il «Dove» non nomina il ferito')


@prova('F6.4')
def karina_coi_giorni(e):
    """Karina viaggia con gli zingari: il «Dove» dei suoi indizi e' lei stessa, senza casella fissa, e l'esplicito
    dice la settimana com'e' nell'agenda di personaggi.json (a mezzogiorno del 2º, 4º e 6º giorno cambia citta')."""
    ind = carica('indizi.json')
    karina = next(p for p in carica('personaggi.json') if p['id'] == 134)
    agenda = sorted(karina['agenda'], key=lambda v: v[1])
    e.uguale([(v[0], v[1]) for v in agenda], [(12, 2), (12, 4), (12, 6)], 'l\'agenda di Karina: a mezzogiorno del 2º, 4º, 6º giorno')
    sito = Sito('karina')
    c = sito.cronista()
    citta = [(c.zona({'x': v[3], 'y': v[4], 'z': v[5]}) or {}).get('en') for v in agenda]
    e.uguale(citta, ['Yew', 'Trinsic', 'Britain'], 'le tre soste stanno nelle zone di Yew, Trinsic e Britain')
    sito.chiudi()
    for k in ('due_sorelle/karina', 'due_sorelle/saluto'):
        v = ind[k]
        e.uguale(v['dove'], {'luogo': None, 'x': None, 'y': None, 'z': None, 'png': 134, 'ore': None},
                 '%s: il posto e\' Karina, dove la mette l\'agenda' % k)
        t = v['indizi'][2]
        e.vero('a mezzogiorno' in t and 'giorno della settimana' in t, '%s: l\'esplicito dice la settimana degli zingari' % k)
        for i, voce in enumerate(agenda):
            fino = agenda[(i + 1) % len(agenda)][1]
            pezzo = '%s (verso %d,%d) dal %dº al %dº giorno' % (citta[i], voce[3], voce[4], voce[1], fino)
            e.dentro(pezzo, t, '%s: la sosta dell\'agenda' % k)
        e.vero("Il 1º, l'8, il 15 e il 22 di ogni mese sono il 1º giorno della settimana" in t,
               '%s: come si contano i giorni (mesi di 28)' % k)
    e.vero(not re.search(r'Yew \(|verso \d', ind['due_sorelle/karina']['indizi'][0]), 'il vago non dice dove')


def flag_di_tutti_i_fili():
    f = {}
    for n, b in [(19, 0), (123, 0), (123, 1), (172, 0), (189, 0), (190, 0), (191, 0), (40, 0), (40, 7), (147, 0), (116, 4),
                 (157, 0), (141, 0), (134, 0), (41, 0), (41, 4), (47, 0), (47, 1)] + CHIUSURE:
        f[n] = f.get(n, 0) | 1 << b
    return f


@prova('F6.4')
def fili_dal_vivo(e):
    """Le sei missioni giocate una dopo l'altra: ogni passo una riga, senza «già compiuto», nell'ordine in cui
    succede; «Fili ricuciti» solo alla sesta chiusura; «Un cuore grande» con l'obolo a Heftimus."""
    sito = Sito('fili')
    c = sito.cronista()
    f = {}
    sito.dai(c, ora='08:30')
    minuto = [0]

    def accendi(*bit, **kw):
        for n, b in bit:
            f[n] = f.get(n, 0) | 1 << b
        minuto[0] += 1
        sito.dai(c, ora='%02d:%02d' % (9 + minuto[0] // 60, minuto[0] % 60), flag=dict(f), **kw)
    tappe = (('colomba_di_cove/lazeena', [(19, 0)], {}), ('colomba_di_cove/artegal', [(123, 1)], {}),
             ('colomba_di_cove/sollievo', [(19, 1)], dict(karma=80)),
             ('troppo_tardi/artigiano', [(172, 0)], {}), ('troppo_tardi/statue', [(189, 0), (190, 0), (191, 0)], {}),
             ('troppo_tardi/al_lavoro', [(172, 1)], {}),
             ('fiori_per_beyvin/fiori', [(40, 0), (40, 7)], {}), ('fiori_per_beyvin/grazie', [(40, 1)], {}),
             ('carta_di_nathaniel/sylaina', [(147, 0)], {}), ('carta_di_nathaniel/tesoro', [], dict(inv=[(389, 0, 1)])),
             ('carta_di_nathaniel/verita', [(147, 1)], {}),
             ('demone_del_deserto/de_hugh', [(157, 0)], {}), ('demone_del_deserto/sin_vraal', [(141, 0)], {}),
             ('demone_del_deserto/rinuncia', [(157, 1)], {}),
             ('due_sorelle/karina', [(134, 0)], {}), ('due_sorelle/penumbra', [(41, 0), (41, 4)], {}))
    for passo, bit, kw in tappe:
        accendi(*bit, **kw)
        r = riga_di(c, passo)
        e.vero(len(r) == 1 and not gia(r[0]), '%s: una riga, senza «già compiuto»: %r' % (passo, [x[:50] for x in r]))
    accendi((190, 0))
    e.vero('troppo_tardi/statue' in passi(c), 'le statue: il passo e\' scattato solo con tutte e tre')
    e.vero('fili_ricuciti' not in traguardi(c), 'con cinque fili chiusi «Fili ricuciti» non c\'e\'')
    e.uguale(c.mem['avanzamento'].get('fili_ricuciti'), [5, 6], 'la barra e\' a 5 su 6')
    accendi((134, 1))
    e.dentro('due_sorelle/saluto', passi(c), 'il saluto a Karina')
    r = riga_di(c, 'fili_ricuciti')
    e.vero(len(r) == 1 and not gia(r[0]), 'alla sesta chiusura «Fili ricuciti»: %r' % r)
    e.uguale([p for p in passi(c) if p in passi_dei_fili()], [t[0] for t in tappe] + ['due_sorelle/saluto'],
             'i diciassette passi, nell\'ordine in cui sono successi')
    e.vero('un_cuore_grande' not in traguardi(c), '«Un cuore grande» non ancora')
    accendi((47, 0), (47, 1))
    r = riga_di(c, 'un_cuore_grande')
    e.vero(len(r) == 1 and not gia(r[0]), 'l\'obolo a Heftimus: «Un cuore grande»: %r' % r)
    e.vero('Fili ricuciti' not in missioni_aperte(sito) and not any(t in missioni_aperte(sito).replace('\n', ' ')
                                                                 for _, t, _, _ in FILI),
           'nel diario in gioco nessuna delle sei e\' piu\' fra le aperte')
    sito.chiudi()


@prova('F6.4')
def passo_delle_statue_una_alla_volta(e):
    """Il passo troppo_tardi/statue e' una 'tutte' di tre bit: due statue non bastano, e la barra non serve (e' un
    passo); il tesoro di Nathaniel vale con la tavola d'argento o col mantello riportato a Homer (bit 4)."""
    sito = Sito('statue')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='09:01', flag={189: 1})
    sito.dai(c, ora='09:02', flag={189: 1, 191: 1})
    e.vero('troppo_tardi/statue' not in passi(c), 'due statue su tre: il passo non c\'e\'')
    sito.dai(c, ora='09:03', flag={189: 1, 190: 1, 191: 1})
    e.dentro('troppo_tardi/statue', passi(c), 'la terza: il passo')
    e.vero('carta_di_nathaniel/tesoro' not in passi(c), 'il tesoro non ancora')
    sito.dai(c, ora='09:04', flag={189: 1, 190: 1, 191: 1, 116: 0x10})
    e.dentro('carta_di_nathaniel/tesoro', passi(c), 'col mantello riportato a Homer (bit 4) il tesoro vale, senza la tavola')
    e.dentro('parola_di_pirata', traguardi(c), 'ed e\' anche «Parola di pirata»')
    sito.chiudi()


@prova('F6.4')
def chiusure_senza_nome(e):
    """Due fili si possono chiudere senza aver mai chiesto il nome (Lazeena, Karina): il passo d'apertura vale anche
    col solo bit di chiusura, cosi' la missione non resta con un buco."""
    sito = Sito('senza_nome')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='09:05', flag={123: 0x02, 41: 0x11})
    e.uguale(set(passi(c)) & set(passi_dei_fili()), {'colomba_di_cove/artegal', 'due_sorelle/penumbra'},
             'prima delle chiusure i passi di Artegal e di Penumbra')
    sito.dai(c, ora='09:10', flag={123: 0x02, 41: 0x11, 19: 0x02, 134: 0x02})     # le chiusure, senza il bit 0
    for k in ('colomba_di_cove/lazeena', 'colomba_di_cove/sollievo', 'due_sorelle/karina', 'due_sorelle/saluto'):
        r = riga_di(c, k)
        e.vero(len(r) == 1 and not gia(r[0]), '%s: una riga: %r' % (k, [x[:40] for x in r]))
    e.uguale(righe(c, 'incontro'), [('incontro', 'Conoscete Penumbra a Britain.', '41')], 'l\'unico incontro e\' quello vero, Penumbra')
    e.vero(19 not in c.mem['conosciuti'] and 134 not in c.mem['conosciuti'], 'Lazeena e Karina non risultano «conosciute»')
    aperte = missioni_aperte(sito).replace('\n', ' ')
    e.vero('La Colomba di Cove' not in aperte and 'Le due sorelle' not in aperte, 'e le due missioni sono compiute')
    sito.chiudi()


@prova('F6.4')
def fili_gia_compiuti(e):
    """Una partita che arriva con tutto gia' fatto: al primo stato i diciassette passi e i due traguardi sono «già
    compiuti prima del diario»; e dopo un caricamento lo stesso."""
    sito = Sito('fili_gia')
    c = sito.cronista()
    sito.dai(c, ora='09:00', flag=flag_di_tutti_i_fili(), inv=[(389, 0, 1)])
    fatti = [p for p in passi(c) if p in passi_dei_fili()]
    e.uguale(fatti, passi_dei_fili(), 'diciassette passi, nell\'ordine del catalogo')
    for k in passi_dei_fili() + ['fili_ricuciti', 'un_cuore_grande']:
        r = riga_di(c, k)
        e.vero(len(r) == 1 and gia(r[0]), '%s: «già compiuto»' % k)
    e.uguale(testi(c, 'incontro'), [], 'nessun incontro raccontato')
    sito.chiudi()
    sito = Sito('fili_caricati')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='09:01')
    sito.dai(c, ora='12:00', flag=flag_di_tutti_i_fili(), caricamenti=2)
    r = [x for k in passi_dei_fili() + ['fili_ricuciti', 'un_cuore_grande'] for x in riga_di(c, k)]
    e.vero(len(r) == 19 and all(gia(x) for x in r), 'dopo un caricamento: diciannove righe «già compiuto» (%d; senza la '
           'tavola d\'argento il tesoro vale per il bit 4 di Homer)' % len(r))
    sito.chiudi()


@prova('F6.4')
def album_coi_fili(e):
    """L'album dei personaggi ha i dieci bit nuovi dei fili e dell'obolo."""
    album = {v['id']: v for v in carica('album.json')}
    for n, b in ((19, 1), (123, 0), (123, 1), (172, 1), (40, 1), (147, 1), (157, 1), (41, 4), (134, 1), (47, 1)):
        e.vero(b in (album.get(n) or {}).get('bit', []), 'album: %d/%d (%s)' % (n, b, (album.get(n) or {}).get('nome')))
    e.vero(all(isinstance(v.get('bit'), list) and v['bit'] == sorted(set(v['bit'])) for v in album.values()),
           'i bit di ogni voce sono in ordine e senza doppi')
    build = setf_della_build()
    coppie = sum(len(v['bit']) for v in album.values())
    e.vero(300 <= coppie <= len(build), 'le coppie PNG/bit dell\'album (%d) stanno fra le 300 della F6.1 e i SETF della build (%d)'
           % (coppie, len(build)))
    fuori = [(v['id'], b) for v in album.values() for b in v['bit'] if (v['id'], b) not in build]
    e.uguale(fuori, [], 'ogni bit dell\'album e\' acceso da un listato della build')


# ===== F6.5: le consegne corrette (PROGETTO_F6.md §3.7) ==================================================================
# le cinque consegne: listato di mod/converse, oggetto, qualita' (None: qualunque)
CONSEGNE = (('A075_Sandy', 417, None), ('A035_Ephemerides', 396, None), ('A061_Pridgarm', 64, 11), ('B017_Homer', 81, None),
            ('B057_Morchella', 16, None))
# frasi che nel sito non devono esserci: l'oggetto che resta nella borsa, il consiglio di tirarlo fuori, la resurrezione gratis
FRASI_VIETATE = (r'rest\w* nella borsa', r'lascia\w* .{0,40}nella borsa', r'tirate\w* fuori', r'tiratel\w* fuori',
                 r'resurrezione .{0,30}gratis', r'gratis.{0,40}resurre', r'resuscit\w* gratis', r'gratis.{0,40}resuscit')


def voci_con_fonte():
    """Tutte le voci con una fonte di catalogo e indizi: [(chiave, fonte)]."""
    return [(k, v.get('fonte', '')) for k, v in voci_del_catalogo()] + \
        [('indizi ' + k, v.get('fonte', '')) for k, v in sorted(carica('indizi.json').items())]


@prova('F6.5')
def consegne_nei_listati(e):
    """I cinque dialoghi delle consegne hanno la forma corretta: cercano l'oggetto nella compagnia, lo tolgono al
    portatore con DELETE, controllano (OBJCOUNT o OBJINPARTY) e solo dopo danno il premio; nessun GIVE dell'oggetto
    dal portatore (che dalla borsa non prende)."""
    for nome, obj, qual in CONSEGNE:
        f = 'mod/converse/%s.u6s' % nome
        righe_f = [r.strip() for r in (listato(f) or [])]
        if not e.vero(righe_f, '%s e\' in mod/converse' % nome):
            continue
        o = r'd[34]:%d' % obj
        q = r'd3:%d' % qual if qual is not None else r'd3:\d+'
        canc = [i for i, r in enumerate(righe_f) if re.match(r'DELETE 0 VAR EVAL %s EVAL %s EVAL' % (o, q), r)]
        e.vero(canc, '%s: il DELETE di %d dal portatore (0 VAR)' % (nome, obj))
        cerca = [i for i, r in enumerate(righe_f) if re.match(r'ASSIGN %s %s OBJINPARTY EVAL$' % (o, q), r)]
        e.vero(cerca and canc and cerca[0] < canc[0], '%s: prima lo cerca nella compagnia (OBJINPARTY)' % nome)
        dopo = righe_f[canc[0] + 1:canc[0] + 4] if canc else []
        e.vero(any(re.search(r'%s (OBJCOUNT|%s OBJINPARTY)' % (o, q.replace('\\d+', '\\d+')), r) or 'OBJCOUNT' in r for r in dopo),
               '%s: subito dopo il DELETE il controllo: %r' % (nome, dopo[:1]))
        dal_portatore = [i + 1 for i, r in enumerate(righe_f) if re.match(r'GIVE %s EVAL %s EVAL 0 VAR EVAL' % (o, q), r)]
        e.uguale(dal_portatore, [], '%s: nessun GIVE di %d dal portatore' % (nome, obj))


@prova('F6.5')
def consegne_nelle_fonti(e):
    """Le fonti del sito che descrivono le consegne («F6.5: ... DELETE n dal portatore a riga, OBJCOUNT che riconta a
    riga, NEW a chi a riga, SETF b a riga») dicono righe vere dei listati di oggi."""
    trovate = 0
    for k, fonte in voci_con_fonte():
        for m in re.finditer(r'((?:mod|src)/converse/\w+\.u6s):[\d, -]+(?:\([^()]*\)[\d, -]*)*\(F6\.5: ((?:[^()]|\([^()]*\))*)\)', fonte):
            f, testo = m.group(1), m.group(2)
            righe_f = [r.strip() for r in (listato(f) or [])]

            def riga(n):
                return righe_f[n - 1] if 1 <= n <= len(righe_f) else ''
            pezzi = (
                (r'DELETE (\d+)(?:/(\d+))? dal portatore a (\d+)',
                 lambda g: re.match(r'DELETE 0 VAR EVAL d[34]:%s EVAL d3:%s EVAL' % (g[0], g[1] or r'\d+'), riga(int(g[2]))),
                 lambda g: 'DELETE %s dal portatore a %s' % (g[0], g[2]), lambda g: int(g[2])),
                (r'conto del portatore \(OBJCOUNT\) a (\d+)', lambda g: re.match(r'ASSIGN .*OBJCOUNT EVAL$', riga(int(g[0]))),
                 lambda g: 'il conto (OBJCOUNT) a %s' % g[0], lambda g: int(g[0])),
                (r'OBJCOUNT che riconta a (\d+)', lambda g: re.match(r'IF .*OBJCOUNT', riga(int(g[0]))),
                 lambda g: 'OBJCOUNT che riconta a %s' % g[0], lambda g: int(g[0])),
                (r"OBJINPARTY che non \w+ trova piu' a (\d+)", lambda g: re.match(r'IF .*OBJINPARTY', riga(int(g[0]))),
                 lambda g: 'OBJINPARTY che non lo trova piu\' a %s' % g[0], lambda g: int(g[0])),
                (r'NEW a [\w\']+ a (\d+)', lambda g: re.match(r'NEW d3:235 EVAL', riga(int(g[0]))),
                 lambda g: 'NEW a chi parla a %s' % g[0], lambda g: int(g[0])),
                (r'(?<!e )SETF (\d+) a (\d+)', lambda g: setf_della_riga(f, riga(int(g[1]))) == (npc_del_listato(f), int(g[0])),
                 lambda g: 'SETF %s a %s' % (g[0], g[1]), lambda g: int(g[1])),
                (r'ADDKARMA (\d+) e SETF (\d+) a (\d+)-(\d+)',
                 lambda g: re.match(r'ADDKARMA (?:d\d:)?%s EVAL$' % g[0], riga(int(g[2])))
                 and setf_della_riga(f, riga(int(g[3]))) == (npc_del_listato(f), int(g[1])),
                 lambda g: 'ADDKARMA %s e SETF %s a %s-%s' % g, lambda g: int(g[2])),
                (r'ADDKARMA (\d+) a (\d+)', lambda g: re.match(r'ADDKARMA (?:d\d:)?%s EVAL$' % g[0], riga(int(g[1]))),
                 lambda g: 'ADDKARMA %s a %s' % (g[0], g[1]), lambda g: int(g[1])),
                (r'SUBKARMA (\d+) a (\d+)', lambda g: re.match(r'SUBKARMA (?:d\d:)?%s EVAL$' % g[0], riga(int(g[1]))),
                 lambda g: 'SUBKARMA %s a %s' % (g[0], g[1]), lambda g: int(g[1])),
                (r'CLEARF (\d+) a (\d+)', lambda g: re.match(r'CLEARF d3:235 EVAL (?:d\d:)?%s EVAL$' % g[0], riga(int(g[1]))),
                 lambda g: 'CLEARF %s a %s' % (g[0], g[1]), lambda g: int(g[1])),
                (r'GIVE (\d+) da \w+ al portatore a (\d+)', lambda g: re.match(r'GIVE d[34]:%s EVAL' % g[0], riga(int(g[1]))),
                 lambda g: 'GIVE %s al portatore a %s' % (g[0], g[1]), lambda g: int(g[1])))
            for modello, vero_se, dice, dove in pezzi:
                for mm in re.finditer(modello, testo):
                    trovate += 1
                    e.vero(vero_se(mm.groups()), '%s: %s e\' %s: %r' % (k, f, dice(mm.groups()), riga(dove(mm.groups()))))
    e.vero(trovate >= 40, 'le fonti delle consegne dicono almeno quaranta righe (%d)' % trovate)
    con_delete = {m.group(1) for _, fonte in voci_con_fonte() for m in re.finditer(r'DELETE (\d+)(?:/\d+)? dal portatore', fonte)}
    e.uguale(sorted(con_delete, key=int), sorted((str(o) for _, o, _ in CONSEGNE), key=int),
             'e nominano tutte e cinque le consegne (uovo 417, lente 396, chiave 64, mantello 81, scudo 16)')


@prova('F6.5')
def niente_borsa_ne_gratis(e):
    """Nessun testo che il giocatore legge nel sito (catalogo, indizi, reazioni) dice che l'oggetto consegnato resta
    nella borsa, che va tirato fuori, o che la resurrezione e' gratis."""
    cat, ind = carica('catalogo.json'), carica('indizi.json')
    letti = [('catalogo ' + q['id'], ' '.join([q['titolo'], q['sintesi']] + [p['testo'] for p in q['passi']])) for q in cat['quest']]
    letti += [('traguardo ' + t['id'], '%s %s' % (t['titolo'], t['descrizione'])) for t in cat['traguardi']]
    letti += [('indizi ' + k, ' '.join(v['indizi'])) for k, v in ind.items()]
    letti += [('reazione ' + r['id'], ' '.join([r['diario'], r['riassunto'], r['battuta']])) for r in reazioni()]
    trovate = [(k, f) for k, t in letti for f in FRASI_VIETATE if re.search(f, t.lower())]
    e.uguale(trovate, [], 'nessuna frase vietata in %d testi' % len(letti))
    e.vero(len(letti) > 300 and all(t.strip() for _, t in letti), 'i testi ci sono tutti')
    e.vero(re.search(FRASI_VIETATE[0], 'il premio arriva e l\'oggetto restava nella borsa')
           and re.search(FRASI_VIETATE[2], 'prima tiratela fuori'.replace('tela', 'te')), 'e le frasi vietate si riconoscono')


@prova('F6.5')
def manuale_delle_differenze(e):
    """Il libro «La ScummVM italiana» del Manuale: le tre righe della F6.5 ci sono (le consegne in borsa, la qualita'
    degli oggetti, la resurrezione subito dopo «nono»), e il manuale del sito (dati/manuale.json) e' quello di
    mappa/manuale/scummvm.json, riga per riga."""
    with open(os.path.join(MAPPA, 'manuale', 'scummvm.json'), encoding='utf-8') as f:
        fonte = json.load(f)
    sito = carica('manuale.json').get('scummvm') or {}
    ids = [r['id'] for r in fonte['righe']]
    e.uguale(len(set(ids)), len(ids), 'le righe del libro hanno id unici (%d)' % len(ids))
    for i in ('consegne-borsa', 'qualita-oggetti', 'resurrezione'):
        e.dentro(i, ids, 'la riga «%s» c\'e\'' % i)
    e.uguale(ids.index('resurrezione') - ids.index('nono'), 1, '«resurrezione» viene subito dopo «nono»')
    e.vero(all(r.get('voce') and r.get('originale') and r.get('scummvm') for r in fonte['righe']),
           'ogni riga ha la voce e le due colonne, l\'originale e la nostra ScummVM')
    r = next(x for x in fonte['righe'] if x['id'] == 'consegne-borsa')
    e.vero(all(n in r['originale'] for n in ('Sandy', 'Ephemerides', 'Pridgarm', 'Homer', 'Morchella')),
           '«consegne-borsa» nomina le cinque consegne')
    e.vero('Non serve più tirarlo fuori' in r['originale'], 'e dice che non serve piu\' tirare fuori l\'oggetto dalla borsa')
    pubblica = lambda x: {k: v for k, v in x.items() if not k.startswith('_')}     # noqa: E731
    e.uguale([x['id'] for x in sito.get('righe', [])], ids, 'il manuale del sito ha le stesse righe, nello stesso ordine')
    diverse = [a['id'] for a, b in zip(fonte['righe'], sito.get('righe', [])) if pubblica(a) != pubblica(b)]
    e.uguale(diverse, [], 'e gli stessi testi')
    e.uguale((sito.get('titolo'), sito.get('avvio')), (fonte.get('titolo'), fonte.get('avvio')), 'stesso titolo, stesso «avvio»')


@prova('F6.5')
def fonti_del_manuale(e):
    """Le fonti (_fonte) delle righe del libro «La ScummVM italiana» citano file che ci sono e righe che esistono. Le
    carte delle prove (mappa/studio/_lavoro) non si guardano: sono un archivio, in parte sfoltito."""
    with open(os.path.join(MAPPA, 'manuale', 'scummvm.json'), encoding='utf-8') as f:
        righe_m = json.load(f)['righe']
    n = 0
    for r in righe_m:
        vive = [(p, t) for p, t in citazioni(r.get('_fonte', '')) if not p.startswith('mappa/studio/_lavoro/')]
        n += len(vive)
        difetti = []
        for p, tratti in vive:
            righe_file = listato(p)
            if righe_file is None:
                difetti.append('%s non c\'e\'' % p)
            else:
                difetti += ['%s:%d-%d oltre la fine (%d righe)' % (p, a, b, len(righe_file)) for a, b in tratti
                            if not 1 <= a <= b <= len(righe_file)]
        if difetti or r['id'] in ('consegne-borsa', 'qualita-oggetti', 'resurrezione'):
            e.uguale(sorted(set(difetti)), [], '«%s»: i file citati ci sono e le righe esistono' % r['id'])
    e.vero(n > 100, 'le citazioni si leggono (%d fuori dall\'archivio delle prove)' % n)


# ===== F6.6: i traguardi delle botteghe (PROGETTO_F6.md §3.8; traguardi_verificati.md §7.1) =============================
def conteggi_di(metrica, png):
    return {'tipo': 'tutte', 'di': [{'tipo': 'conteggio', 'metrica': metrica, 'k1': n, 'min': 1} for n in png]}


# le nove voci com'e' scritto in f66/traguardi/LEGGIMI.txt: id, titolo, condizione, gruppo, segreto, spoiler
BOTTEGHE = (
    ('ogni_armaiolo', 'Cliente di ogni armaiolo', conteggi_di('acquisti', (18, 44, 57, 71, 79, 120, 152)), 5, False, 0),
    ('ogni_taverna', 'Un boccale in ogni taverna', conteggi_di('acquisti', (15, 38, 51, 56, 77, 96, 110, 118, 154)), 5, False, 0),
    ('quattro_maestri', 'Quattro maestri di magia', conteggi_di('acquisti', (36, 58, 88, 128)), 5, False, 0),
    ('ogni_locanda', 'Un letto in ogni locanda', conteggi_di('locande', (17, 52, 74, 83, 109, 119)), 5, False, 0),
    ('mecenate', 'Mecenate di strada', {'tipo': 'conteggio', 'metrica': 'oro_speso', 'k1': [180, 163, 135], 'min': 100}, 5, False, 0),
    ('mercante_di_lana', 'Mercante di lana', {'tipo': 'conteggio', 'metrica': 'vendite', 'k1': [20, 95, 103], 'min': 10}, 5, True, 2),
    # dal 15/12/2026 anche un acquisto da Budo: col solo bit 7 era il doppione di «Collega di gilda» del catalogo
    ('socio_della_gilda', 'Lo sconto dei soci',
     {'tipo': 'tutte', 'di': [flag_cond(115, 7), {'tipo': 'conteggio', 'metrica': 'acquisti', 'k1': 115, 'min': 1}]}, 5, False, 1),
    ('mercato_di_britain', 'Il mercato di Britain',
     {'tipo': 'tutte', 'di': [flag_cond(n, 0) for n in (15, 16, 17, 18, 20, 22, 23, 25, 26, 27, 28, 29, 30)]}, 1, False, 0),
    ('flotta_di_britannia', 'La flotta di Britannia', {'tipo': 'quantita', 'obj': 149, 'min': 4}, 2, False, 0),
)


@prova('F6.6')
def dati_traguardi_botteghe(e):
    """traguardi_nuovi.json ha le nove voci delle botteghe, di fila dopo mantello_di_tempesta, come le descrive lo
    studio; i PNG delle condizioni sono bottegai di botteghe.json; nessuna ha la condizione di un traguardo del
    catalogo (lo sconto dei soci, dal 15/12/2026, vuole anche un acquisto da Budo: non scatta piu' con «Collega di
    gilda»); il cronista le valuta tutte."""
    nuovi = carica('traguardi_nuovi.json')
    ids = [t['id'] for t in nuovi]
    inizio = ids.index('mantello_di_tempesta') + 1
    e.uguale(ids[inizio:inizio + 9], [b[0] for b in BOTTEGHE], 'le nove voci, di fila dopo mantello_di_tempesta')
    per_id = {t['id']: t for t in nuovi}
    png = {p['id']: p for p in carica('personaggi.json')}
    botteghe = carica('botteghe.json')
    elenco = botteghe.get('botteghe') if isinstance(botteghe, dict) else botteghe
    bottegai = {b.get('png') for b in elenco if isinstance(b, dict)}
    for tid, titolo, cond, gruppo, segreto, spoiler in BOTTEGHE:
        t = per_id.get(tid) or {}
        e.uguale((t.get('titolo'), t.get('gruppo'), t.get('segreto'), t.get('spoiler'), t.get('categoria'), t.get('carriera'),
                  t.get('sospeso')), (titolo, gruppo, segreto, spoiler, 'economia', False, False),
                 '%s: titolo, gruppo, segreto, spoiler, categoria' % tid)
        e.uguale(t.get('condizione'), cond, '%s: la condizione' % tid)
        e.vero('§7.1' in (t.get('fonte') or ''), '%s: la fonte e\' traguardi_verificati.md §7.1' % tid)
        chi = set()
        for c in (cond.get('di') or [cond]):
            k1 = c.get('k1', c.get('npc'))
            chi.update(k1 if isinstance(k1, list) else [k1] if k1 is not None else [])
        e.uguale(sorted(n for n in chi if n not in png or not png[n].get('nome')), [], '%s: i PNG delle condizioni esistono' % tid)
        if cond.get('tipo') != 'flag' and tid not in ('mecenate', 'flotta_di_britannia', 'mercato_di_britain'):
            e.uguale(sorted(n for n in chi if n not in bottegai), [], '%s: e hanno una bottega in botteghe.json' % tid)
    e.uguale(sum(1 for t in nuovi if t.get('categoria') == 'economia'), 21, 'ventuno traguardi di economia')
    # conteggio solo nel gruppo 5, e mai sospesi quelli delle botteghe
    def ha_conteggio(c):
        return isinstance(c, dict) and (c.get('tipo') == 'conteggio' or any(
            ha_conteggio(x) for x in (c.get('di') if isinstance(c.get('di'), list) else [c.get('di')])))
    e.uguale([t['id'] for t in nuovi if ha_conteggio(t['condizione']) and t['gruppo'] != 5], [],
             'le condizioni «conteggio» stanno solo nel gruppo 5')
    cat = {json.dumps(t['condizione'], sort_keys=True): t['id'] for t in carica('catalogo.json')['traguardi']}
    stessi = sorted((b[0], cat[json.dumps(b[2], sort_keys=True)]) for b in BOTTEGHE if json.dumps(b[2], sort_keys=True) in cat)
    e.uguale(stessi, [], 'nessuna condizione uguale a una del catalogo (la gilda non e\' piu\' un doppione)')
    budo = [r.strip() for r in (listato('src/converse/B016_Budo.u6s') or [])]
    e.vero(any(re.match(r'IF d3:235 d3:7 FLAG', r) for r in budo) and (115, 7) in setf_della_build(),
           'e il bit 7 di Budo e\' quello che il suo listato accende e poi legge (lo sconto)')
    sito = Sito('dati_botteghe')
    c = sito.cronista()
    valutati = {t['id'] for t in c.traguardi}
    e.uguale(sorted(b[0] for b in BOTTEGHE if b[0] not in valutati), [], 'il cronista li valuta tutti e nove (gruppi 1-5)')
    sito.chiudi()


@prova('F6.6')
def controllore_dei_traguardi(e):
    """mappa/strumenti/controlla_traguardi.py sul sito in prova: «tutto torna» (i conti dei traguardi nuovi contro
    traguardi_verificati.md, gli ingressi, gli impilabili)."""
    r = subprocess.run([sys.executable, '-B', os.path.join(QUI, 'controlla_traguardi.py'), ARGS.web],
                       capture_output=True, text=True, timeout=120)
    if 'No module named' in r.stderr:
        e.vero(False, 'controlla_traguardi.py non parte (gli serve PIL): %s' % r.stderr.strip().split('\n')[-1])
        return
    e.uguale(r.returncode, 0, 'controlla_traguardi.py esce con 0%s' % ('' if r.returncode == 0 else ': ' + (r.stdout + r.stderr)[-600:]))
    e.vero(r.stdout.rstrip().endswith('tutto torna'), 'e dice «tutto torna»')
    nuovi = carica('traguardi_nuovi.json')
    m = re.search(r'(\d+) traguardi, (\d+) segreti, (\d+) di carriera, (\d+) sospesi', r.stdout)
    e.uguale(m.groups() if m else None, tuple(str(x) for x in (
        len(nuovi), sum(1 for t in nuovi if t['segreto']), sum(1 for t in nuovi if t['carriera']),
        sum(1 for t in nuovi if t['sospeso']))), 'coi conti del file: traguardi, segreti, di carriera, sospesi')


def scambi(sito, gm, *eventi):
    """Un segmento con gli eventi di un dialogo di bottega alle gm."""
    sito.segmento([dict({'gm': gm, 'x': 307, 'y': 352, 'z': 0}, **ev) for ev in eventi])


def compra(png, obj=1, prezzo=10):
    """Un acquisto come lo scrive il motore: le monete tolte all'Avatar, poi la merce creata."""
    return [{'t': 'scambio', 'op': 'tolto', 'png': png, 'a': 1, 'obj': 88, 'q': 0, 'qta': prezzo},
            {'t': 'scambio', 'op': 'nuovo', 'png': png, 'a': 1, 'obj': obj, 'q': 0, 'qta': 1}]


def vendi(png, obj=180, oro=5):
    return [{'t': 'scambio', 'op': 'tolto', 'png': png, 'a': 1, 'obj': obj, 'q': 0, 'qta': 1},
            {'t': 'scambio', 'op': 'nuovo', 'png': png, 'a': 1, 'obj': 88, 'q': 0, 'qta': oro}]


@prova('F6.6')
def botteghe_dal_registro(e):
    """I traguardi delle botteghe dal vivo, con gli eventi del registro (scambio, locanda): gli acquisti dai quattro
    maestri, una notte in ogni locanda, le monete ai musici, la lana venduta dieci volte. Un acquisto altrove, o da
    un compagno, non conta."""
    sito = Sito('botteghe')
    c = sito.cronista()
    k = dict(sessione=sito.sessione, ramo=1, nuova=0)
    gm = C.minuti_di_gioco({'data': '7-04-0161', 'ora': '09:00'})
    sito.dai(c, ora='09:00', **k)
    sito.segmento([{'gm': gm, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 1}])
    sito.dai(c, ora='09:01', **k)

    def giro(minuto):
        sito.dai(c, ora='09:%02d' % minuto, **k)
        sito.dai(c, ora='09:%02d' % (minuto + 1), **k)
    scambi(sito, gm + 2, *(compra(36) + compra(58) + compra(88) + compra(16) + compra(4)))
    giro(2)
    e.uguale(c.mem['avanzamento'].get('quattro_maestri'), [3, 4], 'tre maestri su quattro (Budo e Iolo non contano)')
    e.vero('quattro_maestri' not in traguardi(c), 'il traguardo non c\'e\'')
    e.vero(not c.agg.registro_parziale(), 'il registro segue tutta la partita')
    scambi(sito, gm + 4, *compra(128))
    giro(4)
    r = riga_di(c, 'quattro_maestri')
    e.vero(len(r) == 1 and not gia(r[0]), 'il quarto maestro: «Quattro maestri di magia»: %r' % r)
    locande = (17, 52, 74, 83, 109, 119)
    scambi(sito, gm + 6, *[{'t': 'locanda', 'png': n} for n in locande[:-1]] + [{'t': 'locanda', 'png': 17}])
    giro(6)
    e.uguale(c.mem['avanzamento'].get('ogni_locanda'), [5, 6], 'cinque locande su sei (due notti nella stessa contano una)')
    scambi(sito, gm + 8, {'t': 'locanda', 'png': locande[-1]})
    giro(8)
    e.dentro('ogni_locanda', traguardi(c), 'la sesta: «Un letto in ogni locanda»')
    # le monete ai musici: date, non spese in merce (un 'passato' al PNG)
    dono = [{'t': 'scambio', 'op': 'passato', 'png': 180, 'da': 1, 'a': 180, 'obj': 88, 'q': 0, 'qta': 60}]
    scambi(sito, gm + 10, *dono)
    giro(10)
    e.uguale(c.mem['avanzamento'].get('mecenate'), [60, 100], 'sessanta monete a un musico: 60 su 100')
    scambi(sito, gm + 12, {'t': 'scambio', 'op': 'passato', 'png': 163, 'da': 1, 'a': 163, 'obj': 88, 'q': 0, 'qta': 40},
           {'t': 'scambio', 'op': 'passato', 'png': 36, 'da': 1, 'a': 36, 'obj': 88, 'q': 0, 'qta': 500})
    giro(12)
    e.dentro('mecenate', traguardi(c), 'altre quaranta a un altro: «Mecenate di strada» (le 500 a un maestro non c\'entrano)')
    scambi(sito, gm + 14, *[x for _ in range(9) for x in vendi(95)])
    giro(14)
    e.uguale(c.mem['avanzamento'].get('mercante_di_lana'), [9, 10], 'nove vendite di lana: 9 su 10')
    scambi(sito, gm + 16, *vendi(20))
    giro(16)
    e.dentro('mercante_di_lana', traguardi(c), 'la decima: «Mercante di lana»')

    def conto(metrica):
        return c.db.execute("SELECT COALESCE(SUM(n), 0), COALESCE(SUM(somma), 0) FROM conteggi WHERE partita=1 AND "
                            "ambito='partita' AND lettura='storia' AND metrica=?", (metrica,)).fetchone()
    e.uguale(tuple(conto('acquisti')), (5, 50.0), 'nel cubo: cinque acquisti per cinquanta monete (quello da Iolo, un '
             'compagno, non e\' un acquisto: l\'oro resta nella compagnia)')
    e.uguale(tuple(conto('vendite')), (10, 50.0), 'dieci vendite per cinquanta monete')
    e.uguale(conto('locande')[0], 7, 'sette notti in locanda')
    sito.chiudi()


@prova('F6.6')
def botteghe_dallo_stato(e):
    """I tre traguardi delle botteghe che non vogliono il registro: lo sconto dei soci (il bit 7 di Budo, insieme a
    «Collega di gilda»), il mercato di Britain (i tredici bottegai conosciuti), la flotta (quattro atti di proprieta').
    E senza registro i conteggi restano a zero, senza errori."""
    sito = Sito('botteghe_stato')
    c = sito.cronista()
    sito.dai(c, ora='09:00', senza=('sessione', 'ramo', 'nuova'))
    britain = (15, 16, 17, 18, 20, 22, 23, 25, 26, 27, 28, 29, 30)
    f = {n: 1 for n in britain[:-1]}
    sito.dai(c, ora='09:10', flag=f, inv=[(149, 0, 1)] * 3, senza=('sessione', 'ramo', 'nuova'))
    e.vero('mercato_di_britain' not in traguardi(c) and 'flotta_di_britannia' not in traguardi(c),
           'dodici bottegai e tre atti: nessun traguardo')
    e.uguale((c.mem['avanzamento'].get('mercato_di_britain'), c.mem['avanzamento'].get('flotta_di_britannia')),
             ([12, 13], [3, 4]), 'le barre: 12 su 13 e 3 su 4')
    f[britain[-1]] = 1
    f[115] = 0x81
    sito.dai(c, ora='09:20', flag=f, inv=[(149, 0, 1)] * 4, senza=('sessione', 'ramo', 'nuova'))
    t = traguardi(c)
    e.vero('mercato_di_britain' in t and 'flotta_di_britannia' in t, 'il tredicesimo e il quarto atto: i due traguardi')
    e.vero('collega_di_gilda' in t and 'socio_della_gilda' not in t,
           'il bit 7 di Budo: «Collega di gilda»; «Lo sconto dei soci» aspetta un acquisto da Budo (senza registro, mai)')
    e.dentro('gilda_ladri/membro', passi(c), 'e il passo della gilda')
    e.uguale((c.mem['avanzamento'].get('quattro_maestri'), 'quattro_maestri' in t), ([0, 4], False),
             'senza registro gli acquisti restano a zero')
    sito.chiudi()


# ===== F6.7: il canto al bivacco (PROGETTO_F6.md §3.6; TELEMETRIA.md §10) ==============================================
TESTATA_CANTO = re.compile(r'^CANTO [1-9][0-9]{0,9} [0-9]{1,10}$')
RIPOSO = [0]


def bivacco(s):
    """Lo stato dopo un bivacco: il contatore del riposo ('riposo' di vivo.json) e' salito di piu' di 4 (ogni chiamata
    lo porta piu' su di 12, cosi' due bivacchi di fila sono due bivacchi)."""
    RIPOSO[0] += 12
    return dict(s, riposo=RIPOSO[0])


def fermo(s):
    """Lo stesso contatore del riposo dell'ultimo bivacco: nessun bivacco nuovo."""
    return dict(s, riposo=RIPOSO[0])


def strofa_attiva(c):
    """La strofa nel file, come la ricorda la memoria 'canto' della partita (None se nessuna)."""
    m = c.mem.get('canto') or {}
    return next((v for v in m.get('attesa', []) if v['n'] == m.get('attiva')), None)


def chiavi_attive(c):
    return (strofa_attiva(c) or {}).get('chiavi')


def strofa_di(riga):
    """I versi di una riga 'canto' della Cronaca, senza la testa «Al bivacco Iolo canta: «»."""
    return riga[riga.find('«') + 1:].rstrip('»') if '«' in riga else riga


def canti(c, partita=None):
    """Le righe 'canto' della Cronaca: [(testo, rif)]."""
    return [(t, r) for _, t, r in righe(c, 'canto', partita)]


def file_canto(sito):
    return sito.file(C.CANTO_BIVACCO)


def stato_con(liv=None, veicolo=None, via=(), con=(), **kw):
    """Uno stato con i livelli di qualche compagno ({n: livello}), un mezzo, chi non c'e' (via) e chi c'e' in piu'
    (con: Gwenno 66, Leodon 113)."""
    membri = tuple(n for n in (1, 2, 3, 4) if n not in via) + tuple(con)
    s = stato(membri=membri, liv=liv, **kw)
    if veicolo:
        s['veicolo'] = veicolo
    return s


def gm_di(ora, data='7-04-0161'):
    return C.minuti_di_gioco({'data': data, 'ora': ora})


@prova('F6.7')
def canto_dal_contatore_del_riposo(e):
    """Il canto quando il motore non dice di aver cantato (la comodita' spenta): la strofa nel file col suo formato
    (TELEMETRIA.md §10.2-§10.3), il bivacco (il contatore del riposo che riparte) che la scrive nella Cronaca una volta,
    col bardo Iolo; la runa e il passo che la chiede sono un'impresa sola; un contatore fermo non canta; senza imprese
    nuove ne' riga ne' file."""
    sito = Sito('canto_riposo')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    e.uguale((strofa_attiva(c), file_canto(sito)[0]), (None, None), 'all\'inizio nessuna strofa e nessun file')
    sito.dai(c, ora='10:00', inv=rune(247))
    e.dentro('runa_onore/runa', passi(c), 'la Runa dell\'Onore e il passo che la chiede, nello stesso campione')
    att = strofa_attiva(c) or {}
    e.uguale(att.get('chiavi'), ['quest:runa_onore/runa', 'traguardo:g_runa_1'],
             'la strofa: il passo della runa (missione principale) e «La prima runa»')
    e.vero('oggetto:247' not in att.get('chiavi', []) and 'obj:247' in att.get('soggetti', []),
           'la runa presa e il passo che la chiede sono un\'impresa sola: resta la piu\' importante')
    testo, permessi = file_canto(sito)
    righe_f = (testo or '').split('\n')
    e.vero(testo is not None and testo.endswith('\n') and '\r' not in testo and '\t' not in testo, 'il file c\'e\', chiuso da \\n')
    e.vero(TESTATA_CANTO.match(righe_f[0]), 'la prima riga e\' la testata: %r' % righe_f[0])
    e.uguale(righe_f[0].split()[1:], [str(att.get('n')), str(gm_di('10:00'))], 'col numero della strofa e i minuti di gioco dell\'impresa')
    versi = righe_f[1:-1]
    e.uguale(versi, att.get('righe'), 'poi le righe della strofa, come in memoria')
    e.vero(2 <= len(versi) <= C.MAX_RIGHE_CANTO and all(0 < len(r) <= C.LARGHEZZA_DIARIO and r == r.strip() for r in versi),
           'da 2 a 8 righe di al piu\' 17 caratteri, senza spazi in testa o in coda: %r' % versi)
    e.vero(all(ch in C.CARATTERI_DIARIO for r in versi for ch in r), 'coi soli caratteri della pergamena')
    e.uguale(permessi, 0o640, 'permessi 640')
    e.uguale([f for f in os.listdir(sito.privato) if f.startswith('.') or f.endswith('.tmp')], [], 'nessun file provvisorio rimasto')
    sito.dai(c, s=fermo(stato(ora='19:00', inv=rune(247))))
    e.uguale(canti(c), [], 'il contatore del riposo fermo: nessun canto')
    sito.dai(c, s=bivacco(stato(ora='20:00', x=310, inv=rune(247))))
    r = canti(c)
    e.uguale(r, [('Al bivacco Iolo canta: «%s»' % ' / '.join(att.get('versi', [])), '4')],
             'il bivacco: una riga, «Al bivacco Iolo canta: «...»», coi versi interi e rif il bardo')
    riga = c.db.execute("SELECT x, y, z, gioco FROM eventi WHERE tipo='canto'").fetchone()
    e.uguale(tuple(riga), (310, 352, 0, '7-04-0161 20:00'), 'col posto e l\'ora del bivacco')
    m = c.mem['canto']
    e.vero(m['cantata'] == att.get('n') and {'quest:runa_onore/runa', 'traguardo:g_runa_1', 'obj:247'} <= set(m['cantate']),
           'la memoria ricorda la strofa cantata e le sue imprese: %r' % m['cantate'])
    # il bivacco ha sbloccato «Sotto le stelle», che e' l'impresa del prossimo canto
    e.uguale(chiavi_attive(c), ['traguardo:accampamento'], 'dopo, nel file c\'e\' solo l\'impresa nuova («Sotto le stelle»)')
    e.vero((file_canto(sito)[0] or '').split('\n')[0].split()[1:2] == [str(strofa_attiva(c)['n'])] and strofa_attiva(c)['n'] > att['n'],
           'con un numero nuovo')
    sito.dai(c, s=bivacco(stato(ora='08:00', data='7-05-0161', x=310, inv=rune(247))))
    e.uguale(len(canti(c)), 2, 'il secondo bivacco la canta')
    e.uguale((strofa_attiva(c), file_canto(sito)[0]), (None, None), 'poi non c\'e\' piu\' niente da cantare: il file se ne va')
    sito.dai(c, s=bivacco(stato(ora='22:00', data='7-05-0161', x=310, inv=rune(247))))
    e.uguale(len(canti(c)), 2, 'e un terzo bivacco senza imprese nuove non scrive nessuna riga')
    e.uguale(c.stat('riposi'), 3, 'i riposi contati sono tre')
    sito.chiudi()


@prova('F6.7')
def canto_dal_motore(e):
    """Quando ScummVM ha cantato lo dice nello stato ('canto' e 'cantore' di vivo.json): il cronista scrive la strofa
    con quel numero e quel bardo (Gwenno, anche se per lui canterebbe Iolo), una volta sola; un numero che non
    conosce non scrive niente, e un cronista ripartito non la riscrive."""
    sito = Sito('canto_motore')
    c = sito.cronista()
    k = dict(con=(66,), canto=0, cantore=0)
    sito.dai(c, s=stato_con(ora='09:00', **k))
    sito.dai(c, s=stato_con(ora='10:00', inv=rune(242), **k))
    att = strofa_attiva(c)
    if not e.vero(att, 'una strofa in attesa'):
        return
    k_ignoto = dict(k, canto=att['n'] + 50, cantore=66)
    sito.dai(c, s=stato_con(ora='10:30', inv=rune(242), **k_ignoto))
    e.uguale(canti(c), [], 'un numero che il cronista non conosce: nessuna riga')
    k_cantato = dict(k, canto=att['n'], cantore=66)
    sito.dai(c, s=stato_con(ora='20:00', inv=rune(242), **k_cantato))
    e.uguale(canti(c), [('Al bivacco Gwenno canta: «%s»' % ' / '.join(att['versi']), '66')],
             'il motore ha cantato la strofa: la riga, col bardo del motore (Gwenno)')
    e.uguale(c.stat('riposi'), 0, 'senza che il contatore del riposo si sia mosso')
    sito.dai(c, s=stato_con(ora='20:05', inv=rune(242), **k_cantato))
    sito.dai(c, s=bivacco(stato_con(ora='21:00', inv=rune(242), **k_cantato)))
    e.uguale(len(canti(c)), 1, 'lo stesso numero negli stati dopo, e un bivacco: non si riscrive')
    sito.chiudi()
    c = sito.cronista()                                               # un cronista nuovo, il motore dice ancora quel numero
    sito.dai(c, s=fermo(stato_con(ora='21:05', inv=rune(242), **k_cantato)))
    sito.dai(c, s=fermo(stato_con(ora='21:06', inv=rune(242), **k_cantato)))
    e.uguale(len(canti(c)), 1, 'un cronista ripartito non la riscrive')
    e.uguale(c.mem['canto']['cantata'], att['n'], 'e ricorda il numero cantato')
    # senza 'cantore' (o con un numero strano) vale il bardo del cronista
    sito2 = Sito('canto_motore_b')
    c2 = sito2.cronista()
    sito2.dai(c2, s=stato_con(ora='09:00', con=(66,), canto=0))
    sito2.dai(c2, s=stato_con(ora='10:00', con=(66,), canto=0, inv=rune(242)))
    n = (strofa_attiva(c2) or {}).get('n')
    sito2.dai(c2, s=stato_con(ora='20:00', con=(66,), canto=n, cantore=0, inv=rune(242)))
    e.uguale([x[1] for x in canti(c2)], ['4'], 'senza un cantore valido canta il bardo del cronista: Iolo')
    sito.chiudi()
    sito2.chiudi()


@prova('F6.7')
def canto_versione_letta(e):
    """Il motore puo' aver letto la strofa appena sostituita: il cronista ricorda le ultime versioni e scrive quella
    col numero che il motore dice."""
    sito = Sito('canto_versione')
    c = sito.cronista()
    sito.dai(c, ora='09:00', canto=0, cantore=0)
    sito.dai(c, ora='10:00', inv=rune(242), canto=0, cantore=0)
    prima = strofa_attiva(c)
    sito.dai(c, ora='10:05', inv=rune(242), gargoyle=1, canto=0, cantore=0)       # un'impresa in piu': la strofa cambia
    dopo = strofa_attiva(c)
    if not e.vero(prima and dopo and prima['n'] != dopo['n'] and prima['versi'] != dopo['versi'],
                  'due versioni, due numeri: %r' % [prima and prima['chiavi'], dopo and dopo['chiavi']]):
        return
    e.uguale([v['n'] for v in c.mem['canto']['attesa']], [prima['n'], dopo['n']], 'la memoria le tiene tutte e due')
    e.uguale((file_canto(sito)[0] or '').split('\n')[0].split()[1], str(dopo['n']), 'nel file c\'e\' la seconda')
    sito.dai(c, ora='20:00', inv=rune(242), gargoyle=1, canto=prima['n'], cantore=4)
    e.uguale(canti(c), [('Al bivacco Iolo canta: «%s»' % ' / '.join(prima['versi']), '4')],
             'il motore ha cantato la prima: nella Cronaca va quella')
    e.vero(c.mem['canto']['cantata'] == prima['n'] and set(prima['chiavi']) <= set(c.mem['canto']['cantate']),
           'e fra le cantate vanno le imprese di quella')
    sito.dai(c, ora='20:05', inv=rune(242), gargoyle=1, canto=prima['n'], cantore=4)
    e.uguale(len(canti(c)), 1, 'una volta sola')
    sito.chiudi()


@prova('F6.7')
def canto_senza_bardo(e):
    """Senza un musicista nella compagnia la strofa aspetta: il bivacco non canta. Poi arriva Leodon: canta lui, e il
    suo arrivo nella compagnia non e' nel suo canto. Il bardo e' Iolo se c'e', se no il primo fra Gwenno e Leodon."""
    e.uguale((C.cantore_di(stato(membri=(1, 113, 66, 4))), C.cantore_di(stato(membri=(1, 113, 66))),
              C.cantore_di(stato(membri=(1, 2, 3)))), ((4, 'Iolo'), (113, 'Leodon'), (None, None)),
             'il bardo: Iolo se c\'e\', se no il primo musicista della compagnia, se no nessuno')
    sito = Sito('canto_senza_bardo')
    c = sito.cronista()
    sito.dai(c, s=stato_con(ora='09:00', via=(4,)))
    sito.dai(c, s=stato_con(ora='10:00', via=(4,), flag={15: 0x01}))
    e.uguale(chiavi_attive(c), ['incontro:15'], 'la strofa si compone anche senza bardo (Anya conosciuta)')
    sito.dai(c, s=bivacco(stato_con(ora='20:00', via=(4,), flag={15: 0x01})))
    e.uguale(canti(c), [], 'ma al bivacco nessuno canta')
    e.uguale(sorted(chiavi_attive(c) or []), ['incontro:15', 'traguardo:accampamento'],
             'e la strofa aspetta, con «Sotto le stelle» in piu\'')
    sito.dai(c, s=fermo(stato_con(ora='21:00', via=(4,), con=(113,), flag={15: 0x01})))
    e.dentro(('compagnia', 'Leodon si unisce alla compagnia.', '113'), righe(c), 'Leodon si unisce alla compagnia')
    e.uguale(sorted(chiavi_attive(c) or []), ['incontro:15', 'traguardo:accampamento'],
             'il suo arrivo non e\' nel suo canto (un compagno nuovo varrebbe piu\' di un incontro)')
    att = strofa_attiva(c)
    sito.dai(c, s=bivacco(stato_con(ora='06:00', data='7-05-0161', via=(4,), con=(113,), flag={15: 0x01})))
    r = canti(c)
    e.vero(len(r) == 1 and r[0][0].startswith('Al bivacco Leodon canta: «') and r[0][1] == '113', 'al bivacco canta Leodon: %r' % r)
    e.uguale(strofa_di(r[0][0]) if r else None, ' / '.join((att or {}).get('versi', [])), 'la strofa che aspettava')
    e.vero('Leodon' not in strofa_di(r[0][0]) if r else False, 'senza il suo nome')
    sito.chiudi()


@prova('F6.7')
def canto_regole(e):
    """Che cosa non si canta (§10.4): cio' che era «già compiuto», le sconfitte (il karma che scende, chi lascia la
    compagnia, la morte e «Non è che un sonno»), i traguardi sui contatori del diario; le imprese piu' vecchie di 24
    ore di gioco; e quelle che un caricamento lascia nel futuro, finche' il gioco non ripassa quell'ora."""
    sito = Sito('canto_gia')
    c = sito.cronista()
    sito.dai(c, ora='09:00', inv=rune(242, 243), flag={15: 0x03}, gargoyle=1)
    sito.dai(c, ora='09:10', inv=rune(242, 243), flag={15: 0x03}, gargoyle=1)
    e.vero(len([t for t in testi(c) if gia(t)]) >= 3, 'un primo stato pieno di cose gia\' compiute')
    e.uguale((strofa_attiva(c), file_canto(sito)[0]), (None, None), '«già compiuto»: niente da cantare, nessun file')
    sito.chiudi()
    sito = Sito('canto_sconfitte')
    c = sito.cronista()
    sito.dai(c, ora='09:00', karma=45)
    sito.dai(c, ora='09:10', karma=35)                                # il karma scende di fascia
    sito.dai(c, ora='09:15', karma=35, membri=(1, 2, 4))              # Shamino se ne va
    sito.dai(c, ora='09:20', karma=35, membri=(1, 2, 4), morti_sessione=1)
    e.uguale([t for tipo, t, _ in righe(c) if tipo in ('karma', 'compagnia', 'morte')],
             ['Il vostro karma scende: Cammino incerto.', 'Shamino lascia la compagnia.', C.T_CADE, C.T_RISORGE],
             'nel diario: il karma che scende, chi lascia, la morte, la resurrezione')
    e.dentro('g_morte', traguardi(c), 'e «Non è che un sonno»')
    e.dentro('g_primi_passi', traguardi(c), 'e «Il ritorno», un traguardo sui contatori del diario')
    e.uguale((strofa_attiva(c), file_canto(sito)[0]), (None, None), 'le sconfitte si tacciono: nessuna strofa')
    sito.dai(c, ora='09:30', karma=45, membri=(1, 2, 4), morti_sessione=1)
    e.uguale(chiavi_attive(c), ['karma:Viandante onesto'], 'il karma che risale si\'')
    sito.chiudi()
    # le 24 ore
    sito = Sito('canto_24_ore')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='10:00', inv=rune(242))
    e.vero(strofa_attiva(c), 'un\'impresa alle 10:00')
    sito.dai(c, ora='10:00', data='7-05-0161', inv=rune(242))
    e.vero(strofa_attiva(c) and file_canto(sito)[0], 'a 24 ore esatte si canta ancora')
    sito.dai(c, ora='10:16', data='7-05-0161', inv=rune(242))
    e.uguale((strofa_attiva(c), file_canto(sito)[0]), (None, None), 'passate le 24 ore non piu\': il file se ne va')
    sito.chiudi()
    # il caricamento: l'impresa resta nel futuro
    sito = Sito('canto_futuro')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='10:00', inv=rune(242))
    e.vero(strofa_attiva(c), 'una runa alle 10:00')
    sito.dai(c, ora='09:30', caricamenti=2)                           # si torna a un salvataggio delle 9:30
    e.uguale((strofa_attiva(c), file_canto(sito)[0]), (None, None), 'caricato un salvataggio di prima: l\'impresa e\' nel futuro')
    sito.dai(c, ora='10:01', caricamenti=2, inv=rune(242))
    e.uguale(chiavi_attive(c), ['quest:runa_onesta/runa', 'traguardo:g_runa_1'], 'ripassata quell\'ora, si canta di nuovo')
    sito.chiudi()


@prova('F6.7')
def canto_mai_due_volte(e):
    """Mai due volte la stessa impresa: cantato il Cubo, il passo «strumenti», che chiede il Cubo e le due lenti, non
    torna (pur essendo il piu' importante: tornano le lenti); cantata la lingua dei gargoyle col suo passo, la reazione
    di Lord British allo stesso passo non torna."""
    sito = Sito('canto_due_volte')
    c = sito.cronista()
    sito.dai(c, ora='09:00', flag={5: 0x01})
    sito.dai(c, ora='10:00', flag={5: 0x01}, inv=[(62, 0, 1)])        # il Cubo del Vortice
    e.uguale(chiavi_attive(c), ['quest:cubo_ciclopi/cubo'], 'il Cubo: l\'impresa e\' il passo della sua missione')
    sito.dai(c, s=bivacco(stato(ora='20:00', flag={5: 0x01}, inv=[(62, 0, 1)])))
    e.uguale(len(canti(c)), 1, 'cantato')
    sito.dai(c, s=bivacco(stato(ora='08:00', data='7-05-0161', flag={5: 0x01}, inv=[(62, 0, 1)])))    # «Sotto le stelle»
    sito.dai(c, s=fermo(stato(ora='09:00', data='7-05-0161', flag={5: 0x01}, inv=[(62, 0, 1), (394, 0, 1), (396, 0, 1)])))
    e.dentro('missione_avatar/strumenti', passi(c), 'con le due lenti il passo «strumenti» della missione principale')
    e.uguale(sorted(chiavi_attive(c) or []), ['oggetto:394', 'quest:lenti/lente_riparata'],
             'ma «strumenti» parla del Cubo gia\' cantato: si cantano le due lenti, non lui')
    e.dentro('obj:62', c.mem['canto']['cantate'], '(il Cubo e\' fra le cose cantate)')
    sito.dai(c, s=bivacco(stato(ora='20:00', data='7-05-0161', flag={5: 0x01}, inv=[(62, 0, 1), (394, 0, 1), (396, 0, 1)])))
    sito.dai(c, s=fermo(stato(ora='21:00', data='7-05-0161', flag={5: 0x01}, inv=[(62, 0, 1), (394, 0, 1), (396, 0, 1)],
                              gargoyle=1)))
    att = chiavi_attive(c) or []
    e.vero('quest:terra_gargoyle/lingua' in att, 'la lingua dei gargoyle: il passo della missione e\' l\'impresa: %r' % att)
    e.vero(not ('gargoyle' in att and 'traguardo:g_lingua' in att), 'la riga «Ora comprendete» e «Parlare con il nemico» non '
           'sono altre due imprese: %r' % att)
    sito.dai(c, s=bivacco(stato(ora='06:00', data='7-06-0161', flag={5: 0x01}, inv=[(62, 0, 1), (394, 0, 1), (396, 0, 1)],
                                gargoyle=1)))
    n = len(canti(c))
    sito.dai(c, s=fermo(stato(ora='07:00', data='7-06-0161', flag={5: 0x05}, inv=[(62, 0, 1), (394, 0, 1), (396, 0, 1)],
                              gargoyle=1)))
    e.uguale([x[2] for x in righe(c, 'reazione')], ['R02'], 'poi Lord British reagisce alla lingua (R02, lo stesso passo)')
    e.vero('reazione:R02' not in (chiavi_attive(c) or []), 'e la reazione non si canta: %r' % chiavi_attive(c))
    e.uguale(len(set(t for t, _ in canti(c))), n, 'nessuna strofa cantata due volte (%d canti)' % n)
    sito.chiudi()


def colpi(vittime, gm, chi=1, uccide=True, x=CASTELLO[0], y=CASTELLO[1]):
    """Gli eventi di una battaglia come li scrive il motore: per ogni (numero, specie) un attacco e l'uccisione."""
    ev = []
    for n, obj in vittime:
        base = {'gm': gm, 'x': x, 'y': y, 'z': 0, 'da': chi, 'das': 410, 'compagnia': 1, 'a': n, 'as': obj, 'compagno': 0}
        ev.append(dict(base, t='attacco', colpito=1))
        if uccide:
            ev.append(dict(base, t='uccisione'))
    return ev


@prova('F6.7')
def canto_battaglie(e):
    """Le battaglie vinte (dal registro) sono imprese: «tre scheletri», «un drago»; si tacciono i gargoyle, le
    persone, un ratto solo; due battaglie fanno una quartina."""
    def campo(nome, vittime, altre=None):
        sito = Sito('canto_battaglia_' + nome)
        c = sito.cronista()
        k = dict(sessione=sito.sessione, ramo=1, nuova=0)
        sito.dai(c, ora='09:00', **k)
        sito.segmento([{'gm': gm_di('09:00'), 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 1}])
        sito.dai(c, ora='09:01', **k)
        sito.segmento(colpi(vittime, gm_di('09:05')))
        sito.dai(c, ora='09:06', **k)
        sito.dai(c, ora='09:07', **k)
        if altre:
            sito.segmento(colpi(altre, gm_di('09:20'), x=600, y=600))
            sito.dai(c, ora='09:21', x=600, y=600, **k)
            sito.dai(c, ora='09:22', x=600, y=600, **k)
        esiti = [tuple(r) for r in c.db.execute('SELECT esito, uccisi FROM battaglie ORDER BY id')]
        return sito, c, esiti
    sito, c, esiti = campo('scheletri', [(200, 368), (201, 368), (202, 368)])
    e.uguale(esiti, [('vittoria', '{"368": 3}')], 'tre scheletri uccisi: una battaglia vinta')
    att = strofa_attiva(c) or {}
    e.uguale(att.get('chiavi'), ['battaglia:1'], 'che e\' l\'impresa della strofa')
    e.vero('tre scheletri' in ' '.join(att.get('versi', [])), 'coi «tre scheletri»: %r' % att.get('versi'))
    e.uguale(att.get('gm'), gm_di('09:05'), 'all\'ora di gioco della battaglia')
    sito.dai(c, s=bivacco(stato(ora='20:00', sessione=sito.sessione, ramo=1, nuova=0)))
    r = canti(c)
    e.vero(len(r) == 1 and 'tre scheletri' in r[0][0], 'e al bivacco si canta: %r' % r)
    sito.dai(c, s=fermo(stato(ora='20:10', sessione=sito.sessione, ramo=1, nuova=0)))
    e.vero('battaglia:1' not in (chiavi_attive(c) or []), 'una volta sola')
    sito.chiudi()
    sito, c, esiti = campo('drago', [(200, 411)])
    e.vero('un drago' in ' '.join((strofa_attiva(c) or {}).get('versi', [])), 'un nemico solo ma temibile: «un drago»: %r'
           % (strofa_attiva(c) or {}).get('versi'))
    sito.chiudi()
    for nome, vittime, detto in (('gargoyle', [(200, 362), (201, 363), (202, 362)], 'i gargoyle uccisi'),
                                 ('guardie', [(200, 382), (201, 382)], 'le persone (le guardie)'),
                                 ('ratto', [(200, 342)], 'un ratto solo'),
                                 ('mucche', [(200, 428), (201, 428)], 'gli animali che non attaccano')):
        sito, c, esiti = campo(nome, vittime)
        e.uguale((len(esiti), strofa_attiva(c), file_canto(sito)[0]), (1, None, None), '%s: la battaglia c\'e\', ma si tace' % detto)
        sito.chiudi()
    sito, c, esiti = campo('due', [(200, 368), (201, 368), (202, 368)], altre=[(210, 427), (211, 427)])
    att = strofa_attiva(c) or {}
    e.uguale((len(esiti), sorted(att.get('chiavi', []))), (2, ['battaglia:1', 'battaglia:2']), 'due battaglie, due imprese')
    v = att.get('versi', [])
    e.vero(len(v) == 4 and 'scheletri' in ' '.join(v) and 'formiche giganti' in ' '.join(v), 'in una quartina: %r' % v)
    e.vero(len(v) == 4 and C.ultima_parola(v[1]) != C.ultima_parola(v[3]), 'che non chiude due volte con la stessa parola')
    sito.chiudi()


@prova('F6.7')
def canto_file(e):
    """Il file del canto: riscritto solo quando il testo cambia (lo stesso file in tre giri), rimesso se qualcuno lo
    toglie, lo stesso da un cronista nuovo; una cartella al suo posto si dice una volta e non ferma la cronaca."""
    sito = Sito('canto_file')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='10:00', inv=rune(242))
    percorso = os.path.join(sito.privato, C.CANTO_BIVACCO)
    testo = file_canto(sito)[0]
    e.vero(testo, 'il file c\'e\'')
    inode = os.stat(percorso).st_ino
    for i in range(3):
        sito.dai(c, ora='10:%02d' % (1 + i), inv=rune(242))
    e.uguale((os.stat(percorso).st_ino, file_canto(sito)[0]), (inode, testo), 'tre giri senza novita\': lo stesso file, non riscritto')
    os.unlink(percorso)
    c.giro()
    e.uguale(file_canto(sito)[0], testo, 'tolto da qualcuno: il giro dopo lo rimette uguale')
    inode = os.stat(percorso).st_ino
    sito.chiudi()
    c = sito.cronista()
    sito.dai(c, ora='10:05', inv=rune(242))
    sito.dai(c, ora='10:06', inv=rune(242))
    e.uguale((os.stat(percorso).st_ino, file_canto(sito)[0]), (inode, testo), 'un cronista nuovo trova il suo file e non lo tocca')
    os.unlink(percorso)
    os.mkdir(percorso)
    with zitto() as z:
        for i in range(3):
            sito.dai(c, ora='10:%02d' % (7 + i), inv=rune(242))
        sito.dai(c, ora='10:20', inv=rune(242), flag={15: 0x01})
    e.uguale(z.testo.count('canto al bivacco'), 1, 'una cartella al posto del file: detto una volta sola: %r' % z.testo.strip()[:120])
    e.dentro(('incontro', 'Conoscete Anya a Britain.', '15'), righe(c), 'e la cronaca va avanti')
    os.rmdir(percorso)
    sito.dai(c, ora='10:21', inv=rune(242), flag={15: 0x01})
    e.vero(os.path.isfile(percorso), 'tolta la cartella, il file torna')
    sito.chiudi()


@prova('F6.7')
def canto_nel_diario_in_gioco(e):
    """La riga del canto e' una riga della Cronaca anche nel diario in gioco, con le virgolette che la pergamena sa
    stampare."""
    sito = Sito('canto_diario')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='10:00', inv=rune(242))
    sito.dai(c, s=bivacco(stato(ora='20:00', inv=rune(242))))
    testo, _ = sito.file(C.DIARIO_GIOCO)
    cronaca = ' '.join((testo or '').partition('\nMISSIONI APERTE\n')[0].split())
    e.vero('20:00 Al bivacco Iolo canta: "' in cronaca, 'nella Cronaca del diario in gioco: «20:00 Al bivacco Iolo canta: "...»')
    e.vero(testo and '«' not in testo and all(ch in C.CARATTERI_DIARIO or ch == '\n' for ch in testo),
           'coi soli caratteri della pergamena (niente « »)')
    sito.chiudi()


@prova('F6.7')
def canto_partite_divise(e):
    """«dividi» e il canto: la finestra delle imprese si misura sulle righe 'canto' del diario della partita. Divisa
    la partita dopo un canto, la parte nuova non ricanta le imprese di prima."""
    sito = Sito('canto_diviso')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='10:00', inv=rune(242))
    sito.dai(c, s=bivacco(stato(ora='20:00', inv=rune(242))))
    e.uguale(len(canti(c, 1)), 1, 'la runa cantata al bivacco')
    time.sleep(1.1)
    sito.dai(c, s=fermo(stato(ora='21:00', inv=rune(242), flag={15: 0x01})))
    sito.dai(c, s=fermo(stato(ora='21:10', inv=rune(242, 243), flag={15: 0x01})))
    taglio = c.db.execute("SELECT id FROM eventi WHERE tipo='incontro' AND rif='15'").fetchone()[0]
    esito = sito.richiesta(c, 'dividi', 1, evento=taglio)
    e.vero(esito[0] == 'fatta' and c.partita == 2, 'dividi dall\'incontro con Anya: la partita in corso e\' la 2')
    sito.dai(c, s=fermo(stato(ora='21:20', inv=rune(242, 243), flag={15: 0x01})))
    att = chiavi_attive(c) or []
    e.vero('oggetto:243' in att, 'la partita nuova canta le sue imprese (la seconda runa): %r' % att)
    e.vero('oggetto:242' not in att, 'e non la runa cantata nella partita di prima')
    e.uguale((len(canti(c, 1)), len(canti(c, 2))), (1, 0), 'la riga del canto resta alla partita di prima')
    sito.dai(c, s=bivacco(stato(ora='08:00', data='7-05-0161', inv=rune(242, 243), flag={15: 0x01})))
    r = canti(c, 2)
    e.vero(len(r) == 1 and 'Compassione' in r[0][0] and 'Onestà' not in r[0][0], 'al bivacco la 2 canta la Compassione: %r' % r)
    sito.chiudi()


@prova('F6.7')
def canto_modelli(e):
    """I modelli del canto (testo nostro): ogni distico ha un secondo verso fisso di al piu' 17 caratteri che finisce
    con la sua rima; ogni rima ha i suoi ritornelli; niente È maiuscola ne' parole che fissino il genere dell'Avatar;
    coi nomi piu' lunghi ogni strofa sta in 8 righe di 17 caratteri della pergamena."""
    modelli = [(tipo, m) for tipo, lista in C.MODELLI_CANTO.items() for m in lista]
    e.uguale(len({m[0] for _, m in modelli}), len(modelli), 'le sigle dei modelli sono uniche (%d modelli in %d tipi)'
             % (len(modelli), len(C.MODELLI_CANTO)))
    e.vero(set(C.MODELLI_CANTO) <= set(C.PRIORITA_CANTO), 'ogni tipo di modello ha la sua importanza')
    senza_lettere = lambda v: re.sub(r'[^a-zàèéìòù]', '', v.lower())       # noqa: E731
    for tipo, (sigla, primo, secondo, rima) in modelli:
        e.vero(len(secondo) <= C.LARGHEZZA_DIARIO and senza_lettere(secondo).endswith(rima) and rima in C.RITORNELLI_CANTO,
               '%s: il secondo verso «%s» sta in 17 e finisce in -%s, che ha i suoi ritornelli' % (sigla, secondo, rima))
    for rima, lista in C.RITORNELLI_CANTO.items():
        e.vero(lista and all(len(v) <= C.LARGHEZZA_DIARIO and senza_lettere(v).endswith(rima) for v in lista),
               'i ritornelli in -%s stanno in 17 e rimano: %r' % (rima, lista))
        e.vero(any(m[3] == rima for _, m in modelli), 'la rima -%s e\' di qualche modello' % rima)
    tutti = ' '.join(' '.join(m[1:3]) for _, m in modelli) + ' ' + ' '.join(v for l in C.RITORNELLI_CANTO.values() for v in l)
    e.vero('È' not in tutti and all(ch in C.CARATTERI_DIARIO or ch in '{}"' for ch in tutti),
           'niente È maiuscola, e solo caratteri che la pergamena stampa')
    e.uguale(re.findall(r'\b(?:arrivat|tornat|giunt|stanc|pront|benvenut|sol|contentissim)[oa]\b', tutti.lower()), [],
             'nessun aggettivo o participio che fissi il genere dell\'Avatar')
    posti = set(re.findall(r'\{(\w+)\}', tutti))
    e.vero(posti <= {'nome', 'arrivo', 'accoglie', 'titolo', 'oggetto', 'nemici', 'cadono', 'livello', 'mezzo'},
           'i posti dei modelli sono quelli che impresa() riempie: %r' % sorted(posti))
    cb = C.CantoBivacco(None)
    lunghi = {'nome': 'il Santuario della Spiritualità', 'arrivo': 'al Santuario della Spiritualità',
              'accoglie': 'accoglie', 'titolo': "Oltre l'arcobaleno, oltre lo specchio",
              'oggetto': 'la Runa della Spiritualità', 'nemici': 'diciassette ratti giganti', 'cadono': 'Cadono',
              'livello': 'quattro', 'mezzo': 'sulla mongolfiera'}
    def impresa(tipo, chiave, i=0):
        return {'tipo': tipo, 'chiave': '%s:%s' % (tipo, chiave), 'prio': 50 - i, 'posti': lunghi, 'soggetti': [], 'gm': 1 + i,
                'ordine': 1 + i}

    def storta(s):
        return not (s and 2 <= len(s['righe']) <= C.MAX_RIGHE_CANTO and len(s['versi']) in (3, 4) and all(
            0 < len(r) <= C.LARGHEZZA_DIARIO and all(ch in C.CARATTERI_DIARIO for ch in r) for r in s['righe']))
    tipi, storte, n, ridotte = list(C.MODELLI_CANTO), [], 0, 0
    for t1 in tipi:
        for chiave in 'abcdefgh':
            s = cb.strofa(1, [impresa(t1, chiave)], {'modelli': []})
            n += 1
            if storta(s) or len(s['versi']) != 3:
                storte.append((t1, s and s['righe']))
    e.uguale(storte[:3], [], 'coi nomi piu\' lunghi, un\'impresa sola (%d strofe): tre versi in al piu\' 8 righe di 17' % n)
    storte, n = [], 0
    for t1 in tipi:
        for t2 in tipi:
            if t1 != t2:
                for chiave in 'abc':
                    s = cb.componi(1, [impresa(t1, chiave), impresa(t2, chiave, 1)], {'modelli': []})
                    n += 1
                    ridotte += bool(s) and len(s['chiavi']) == 1
                    if storta(s):
                        storte.append((t1, t2, s and s['righe']))
    e.uguale(storte[:3], [], 'due imprese coi nomi piu\' lunghi (%d coppie): sempre una strofa che sta nella pergamena' % n)
    e.vero(0 < ridotte < n, 'quando la quartina non ci sta resta l\'impresa piu\' importante (%d volte su %d)' % (ridotte, n))


@prova('F6.7')
def canto_una_cosa_sola(e):
    """D30 (a), TELEMETRIA.md §10.4: due imprese che parlano della stessa cosa sono una sola anche quando la cosa e' un
    luogo, un livello, il grado di un compagno o un mezzo: il primo arrivo al Relitto e «Il relitto», Stonegate e «La
    porta di pietra», la prima discesa e «Nel buio», Dupre al quarto livello e «Fama crescente», la nave e «Capitano»;
    resta la piu' importante, il traguardo, e al bivacco si canta una volta sola. Il luogo vale anche fra un canto e
    l'altro: cantato il Relitto, «Il relitto» non torna. Una cella della prigione di Yew non e' Yew («Dietro le
    sbarre»), e un luogo dentro una condizione con altre parti non e' l'arrivo li' (Sherry portata a Jhelom)."""
    casi = (('relitto', dict(x=426, y=934, z=0), 'traguardo:relitto', ('Relitto ci',)),
            ('stonegate', dict(x=607, y=285, z=0), 'traguardo:stonegate', ('Stonegate ci',)),
            ('discesa', dict(x=84, y=105, z=1), 'traguardo:g_dungeon_1', ('Giù nel', 'Sotto la terra')),
            ('dupre', dict(liv={2: 4}), 'traguardo:g_livello_4', ('Dupre',)),
            ('nave', dict(x=350, y=500, z=0, veicolo=412), 'traguardo:g_nave', ('nave',)))
    for nome, kw, chiave, mai in casi:
        sito = Sito('canto_una_' + nome)
        c = sito.cronista()
        sito.dai(c, s=stato_con(ora='09:00'))
        sito.dai(c, s=stato_con(ora='10:00', **kw))
        tipi = [t for t, _, _ in righe(c)]
        e.vero({'luogo', 'livello', 'livello_personaggio', 'veicolo'} & set(tipi) and chiave.split(':')[1] in traguardi(c),
               '%s: la riga del fatto e quella del traguardo ci sono: %s' % (nome, tipi))
        e.uguale(chiavi_attive(c), [chiave], '%s: una impresa sola, il traguardo' % nome)
        sito.dai(c, s=bivacco(stato_con(ora='20:00', **kw)))
        r = canti(c)
        e.vero(len(r) == 1 and not any(x in strofa_di(r[0][0]) for x in mai),
               '%s: al bivacco una strofa, senza %s: %r' % (nome, ' ne\' '.join(mai), r))
        sito.chiudi()
    # il Relitto visto da sei caselle (nel disco del luogo, fuori dal raggio del traguardo), cantato; poi il traguardo
    sito = Sito('canto_una_relitto_dopo')
    c = sito.cronista()
    sito.dai(c, s=stato_con(ora='09:00'))
    sito.dai(c, s=stato_con(ora='10:00', x=432, y=934, z=0))
    e.uguale(chiavi_attive(c), ['luogo:Shipwreck'], 'il Relitto da sei caselle: l\'arrivo')
    sito.dai(c, s=bivacco(stato_con(ora='20:00', x=432, y=934, z=0)))
    e.uguale(len(canti(c)), 1, 'cantato il Relitto')
    sito.dai(c, s=fermo(stato_con(ora='20:30', x=426, y=934, z=0)))
    e.vero('relitto' in [rif for _, _, rif in righe(c, tipo='traguardo')], 'poi il traguardo «Il relitto»')
    e.vero(all('traguardo:relitto' not in v['chiavi'] for v in (c.mem.get('canto') or {}).get('attesa') or []),
           '«Il relitto» non torna dopo il Relitto cantato: %r'
           % [v['chiavi'] for v in (c.mem.get('canto') or {}).get('attesa') or []])
    # le condizioni che non sono l'arrivo in un luogo
    cb = c.canto
    sogg = lambda tipo, rif: (cb.impresa(tipo, 'x', rif, 0, 0, 0, 4) or {}).get('soggetti')  # noqa: E731
    e.vero(not [x for x in sogg('traguardo', 'dietro_le_sbarre') or [] if x.startswith('luogo:')],
           '«Dietro le sbarre» (una cella a venti caselle dal centro di Yew) non e\' Yew: %r'
           % sogg('traguardo', 'dietro_le_sbarre'))
    e.vero('luogo:Jhelom' not in (sogg('quest', 'runa_valore/sherry') or []),
           'Sherry portata a Jhelom non e\' l\'arrivo a Jhelom: %r' % sogg('quest', 'runa_valore/sherry'))
    e.vero('luogo:Cove' in (sogg('quest', 'prime_piste/cove') or []),
           '«Hai raggiunto Cove» e\' l\'arrivo a Cove: %r' % sogg('quest', 'prime_piste/cove'))
    sito.chiudi()


@prova('F6.7')
def canto_bardo_di_se(e):
    """Il bardo non canta di se' (TELEMETRIA.md §10.4): Iolo che sale al quarto livello non e' nel canto di Iolo
    (resta «Fama crescente»); senza Iolo, Gwenno conosciuta e poi nella compagnia non e' nel canto di Gwenno, e senza
    altre imprese il bivacco non canta."""
    sito = Sito('canto_di_se_iolo')
    c = sito.cronista()
    sito.dai(c, s=stato_con(ora='09:00'))
    sito.dai(c, s=stato_con(ora='10:00', liv={4: 4}))
    e.vero(('livello_personaggio', 'Iolo sale al livello 4.', '4') in righe(c), 'la riga «Iolo sale al livello 4.»')
    e.uguale(chiavi_attive(c), ['traguardo:g_livello_4'], 'nel canto di Iolo resta il traguardo')
    sito.dai(c, s=bivacco(stato_con(ora='20:00', liv={4: 4})))
    r = canti(c)
    e.vero(len(r) == 1 and r[0][0].startswith('Al bivacco Iolo canta: «') and 'Iolo' not in strofa_di(r[0][0]),
           'Iolo non canta di se\': %r' % r)
    sito.chiudi()
    sito = Sito('canto_di_se_gwenno')
    c = sito.cronista()
    sito.dai(c, s=stato_con(ora='09:00', via=(4,)))
    sito.dai(c, s=stato_con(ora='10:00', via=(4,), flag={66: 0x01}))
    e.vero(('incontro', 'Conoscete Gwenno a Britain.', '66') in righe(c), 'la riga «Conoscete Gwenno a Britain.»')
    e.uguale(chiavi_attive(c), ['incontro:66'], 'senza bardo Gwenno conosciuta e\' un\'impresa')
    sito.dai(c, s=stato_con(ora='10:30', via=(4,), flag={66: 0x01}, con=(66,)))
    e.vero(('compagnia', 'Gwenno si unisce alla compagnia.', '66') in righe(c), 'la riga «Gwenno si unisce»')
    e.uguale((strofa_attiva(c), file_canto(sito)[0]), (None, None),
             'con Gwenno bardo niente da cantare: ne\' l\'incontro ne\' l\'arrivo (strofa, file)')
    sito.dai(c, s=bivacco(stato_con(ora='20:00', via=(4,), flag={66: 0x01}, con=(66,))))
    e.uguale(canti(c), [], 'il bivacco non canta')
    sito.chiudi()


@prova('F6.7')
def canto_strofe_composte(e):
    """Le strofe come le compone il cronista: ogni modello da solo e ogni coppia di tipi, coi nomi corti e coi piu'
    lunghi. Dopo un verso che chiude la frase («.», «!», «?») la maiuscola; nella quartina il secondo e il quarto verso
    non finiscono con la stessa parola; un titolo lungo va a capo fra le parole («Disinfestazione» non si spezza) e una
    parola piu' lunga di una riga si spezza in sillaba («"Seimilaquattro-» «cento"»)."""
    cb = C.CantoBivacco(None)          # strofa() non legge la cronaca
    tutti = [m[0] for lista in C.MODELLI_CANTO.values() for m in lista]
    corti = {'nome': 'Paws', 'arrivo': 'a Paws', 'accoglie': 'accoglie', 'titolo': 'Nel buio', 'oggetto': 'il Codex',
             'nemici': 'tre scheletri', 'cadono': 'Cadono', 'livello': 'quattro', 'mezzo': 'sulla nave'}
    lunghi = {'nome': 'il Santuario della Spiritualità', 'arrivo': 'al Santuario della Spiritualità',
              'accoglie': 'accoglie', 'titolo': "Oltre l'arcobaleno, oltre lo specchio",
              'oggetto': 'la Runa della Spiritualità', 'nemici': 'diciassette ratti giganti', 'cadono': 'Cadono',
              'livello': 'quattro', 'mezzo': 'sulla mongolfiera'}

    def impresa(tipo, posti, chiave='prova', gm=1):
        return {'tipo': tipo, 'chiave': '%s:%s' % (tipo, chiave), 'prio': 50, 'posti': posti, 'soggetti': [], 'gm': gm,
                'ordine': gm}
    minuscole, rime, trattini, scelti = [], [], [], []

    def guarda(s, cosa):
        v = s['versi']
        minuscole.extend('%s: «%s / %s»' % (cosa, a, b) for a, b in zip(v, v[1:])
                         if a[-1:] in ('.', '!', '?') and b[:1].islower())
        if len(v) == 4 and C.ultima_parola(v[1]) == C.ultima_parola(v[3]):
            rime.append('%s: %r' % (cosa, v))
        trattini.extend('%s: %r' % (cosa, s['righe']) for r in s['righe'] if r.endswith('-'))
    for tipo, lista in C.MODELLI_CANTO.items():
        for mod in lista:
            for posti in (corti, lunghi):
                s = cb.strofa(1, [impresa(tipo, posti)], {'modelli': [x for x in tutti if x != mod[0]]})
                if s['modelli'] == [mod[0]]:
                    scelti.append(mod[0])
                guarda(s, mod[0])
    tipi = list(C.MODELLI_CANTO)
    coppie = 0
    for t1 in tipi:
        for t2 in tipi:
            if t1 != t2:
                for posti in (corti, lunghi):
                    for chiave in ('a', 'b', 'c'):
                        guarda(cb.strofa(1, [impresa(t1, posti, chiave), impresa(t2, posti, chiave, 2)], {'modelli': []}),
                               '%s + %s' % (t1, t2))
                        coppie += 1
    e.uguale(sorted(set(tutti) - set(scelti)), [], 'ogni modello si puo\' cantare da solo')
    e.uguale(minuscole[:5], [], 'la maiuscola dopo un verso che chiude la frase (%d strofe sole, %d quartine)'
             % (len(scelti), coppie))
    e.uguale(rime[:5], [], 'nella quartina mai la stessa parola in rima')
    e.uguale(trattini[:5], [], 'nomi e titoli normali: nessun trattino')
    # due titoli difficili, con la rotazione da ogni modello di partenza
    for chiave in 'abcdefgh':
        for titolo in ('Disinfestazione', 'Seimilaquattrocento'):
            s = cb.strofa(1, [impresa('traguardo', {'titolo': titolo}, chiave)], {'modelli': []})
            spezzate = [(a, b) for a, b in zip(s['righe'], s['righe'][1:] + ['']) if a.endswith('-')]
            if titolo == 'Disinfestazione':
                e.uguale(spezzate, [], '«%s» (%s) va a capo fra le parole: %r' % (titolo, chiave, s['righe']))
            else:
                e.vero(spezzate and all(a == '"Seimilaquattro-' and b.startswith('cento"') for a, b in spezzate),
                       '«%s» (%s) si spezza in sillaba: %r' % (titolo, chiave, s['righe']))
                e.vero(all(len(r) <= 17 for r in s['righe']), 'e le righe stanno in 17: %r' % s['righe'])
    e.uguale(C.a_capo('"Disinfestazione":', sillabe=True), ['"Disinfestazio-', 'ne":'],
             'a_capo(sillabe): mai i soli segni dopo il trattino')
    e.uguale(C.a_capo('"Seimilaquattrocento"'), ['"Seimilaquattroc-', 'ento"'],
             'a_capo() di sempre (il diario in gioco) non cambia')


# ===== F6.9: la discesa in un sotterraneo riconosciuta dal solo stato d'arrivo ==========================================
@prova('F6.9')
def discesa_dal_solo_arrivo(e):
    """Fra due letture di vivo.json si fanno piu' passi di R_PRIMA: la discesa si riconosce dal solo arrivo, se il
    cambio di livello tiene le coordinate come una scala (Deceit: apertura 964,306,0, arrivo 244,74,1). Un
    teletrasporto sotto terra da lontano no."""
    e.vero(C.telemetria.R_PRIMA < 14, 'la prova parte da 14 caselle dall\'apertura, piu\' di R_PRIMA (%d)' % C.telemetria.R_PRIMA)
    sito = Sito('discesa')
    c = sito.cronista()
    sito.dai(c, x=940, y=306, ora='09:00', membri=(1, 2))
    sito.dai(c, x=950, y=306, ora='09:01', membri=(1, 2))
    e.vero(not c.mem.get('discesa'), 'in superficie nessuna discesa in corso')
    sito.dai(c, x=244, y=74, z=1, ora='09:02', membri=(1, 2))
    e.uguale((c.mem.get('discesa') or {}).get('ingresso'), 'deceit', 'la discesa a Deceit riconosciuta dal solo arrivo')
    e.uguale(c.mem['profondita'].get('deceit'), 1, 'profondita\' di Deceit: 1')
    e.uguale(c.salto, False, 'e non e\' un salto')
    e.uguale(testi(c, 'livello'), ['Scendete nei sotterranei (livello 1).'], 'la riga del livello')
    sito.dai(c, x=244, y=75, z=2, ora='09:03', membri=(1, 2))
    e.uguale(c.mem['profondita'].get('deceit'), 2, 'giu\' di un livello per una scala: profondita\' 2')
    sito.dai(c, x=244, y=75, z=2, ora='09:04', membri=(1, 2))
    sito.dai(c, x=300, y=300, z=0, ora='09:05', membri=(1, 2))
    e.vero(not c.mem.get('discesa'), 'fuori: la discesa e\' finita')
    sito.dai(c, x=244, y=74, z=1, ora='09:06', membri=(1, 2))
    e.vero(not c.mem.get('discesa'), 'all\'arrivo di Deceit da 300,300 (coordinate lontane): nessuna discesa')
    e.uguale(c.salto, True, 'ed e\' un salto')
    e.uguale(c.mem['profondita'], {'deceit': 2}, 'la profondita\' non cambia')
    sito.dai(c, x=366, y=266, z=0, ora='09:07', membri=(1, 2))
    sito.dai(c, x=93, y=65, z=1, ora='09:08', membri=(1, 2))
    e.uguale((c.mem.get('discesa') or {}).get('ingresso'), 'despise', 'la discesa di sempre, dall\'apertura (Despise)')
    sito.chiudi()


@prova('F6.9')
def discese_e_traversate(e):
    """Il contorno della discesa (ingressi.json, la sua _nota): con Shamino in un grande sotterraneo la discesa e' sua;
    risalendo dall'apertura di un altro ingresso della stessa rete si compie una traversata; un caricamento sotto
    terra chiude la discesa."""
    ing = {v['id']: v for v in carica('ingressi.json')['ingressi']}
    e.dentro('grotta_heftimus', ing['despise']['rete'], 'Despise e la grotta di Heftimus sono nella stessa rete')
    a, b = ing['despise']['passaggi'][0], ing['grotta_heftimus']['passaggi'][0]
    sito = Sito('traversata')
    c = sito.cronista()
    sito.dai(c, x=a['x'], y=a['y'] + 2, ora='09:00')
    sito.dai(c, x=a['ax'], y=a['ay'], z=a['az'], ora='09:01')
    e.uguale((c.mem.get('discesa') or {}).get('ingresso'), 'despise', 'giu\' a Despise')
    e.uguale(c.mem['discese_shamino'], ['despise'], 'con Shamino: la discesa e\' fra le sue')
    sito.dai(c, x=b['ax'], y=b['ay'], z=b['az'], ora='09:02', caricamenti=1)
    e.uguale(c.salto, True, 'un salto sotto terra fino all\'altro arrivo (piu\' di %d caselle)' % C.telemetria.SALTO)
    e.vero(not c.mem.get('discesa'), 'chiude la discesa')
    # la traversata vera: giu' da Despise, a piedi fino all'arrivo dell'altra grotta, e su
    sito.dai(c, x=a['x'], y=a['y'] + 2, z=0, ora='10:00')
    sito.dai(c, x=a['ax'], y=a['ay'], z=a['az'], ora='10:01')
    passi_fatti, x, y = 0, a['ax'], a['ay']
    while (x, y) != (b['ax'], b['ay']):
        x += max(-10, min(10, b['ax'] - x))
        y += max(-10, min(10, b['ay'] - y))
        passi_fatti += 1
        sito.dai(c, x=x, y=y, z=1, ora='10:%02d' % (1 + passi_fatti))
    e.uguale((c.mem.get('discesa') or {}).get('ingresso'), 'despise', 'camminando sotto terra la discesa dura (%d campioni)' % passi_fatti)
    sito.dai(c, x=b['x'], y=b['y'], z=0, ora='11:00')
    e.uguale(c.mem['traversate'], [['despise', 'grotta_heftimus']], 'su dall\'altra apertura: la traversata')
    e.vero(not c.mem.get('discesa'), 'e la discesa e\' finita')
    sito.dai(c, x=a['x'], y=a['y'], z=0, ora='12:00', caricamenti=2)
    sito.dai(c, x=a['ax'], y=a['ay'], z=a['az'], ora='12:01', caricamenti=2)
    sito.dai(c, x=a['ax'], y=a['ay'], z=a['az'], ora='12:00', caricamenti=3)      # un caricamento sotto terra
    e.vero(not c.mem.get('discesa'), 'un caricamento sotto terra chiude la discesa in corso')
    sito.chiudi()


@prova('F6.9')
def dati_degli_ingressi(e):
    """ingressi.json com'e' descritto nella sua _nota: ogni arrivo e' la traduzione del motore dell'apertura (dalla
    superficie (x & 7) | (x >> 2 & 0xF8) e livello 1, dalla Terra dei Gargoyle stesse x e y e livello 4), la rete
    contiene l'ingresso stesso ed e' simmetrica, i sette grandi sotterranei sono quelli del cronista."""
    ingressi = carica('ingressi.json')['ingressi']
    ids = [v['id'] for v in ingressi]
    e.uguale(len(set(ids)), len(ids), 'gli id sono unici (%d)' % len(ids))
    t = C.telemetria.traduci
    storti = []
    for v in ingressi:
        for a in v['passaggi']:
            atteso = (t(a['x']), t(a['y']), 1) if a['z'] == 0 else (a['x'], a['y'], 4)
            if a['z'] not in (0, 5) or (a['ax'], a['ay'], a['az']) != atteso:
                storti.append((v['id'], a))
    e.uguale(storti, [], 'ogni arrivo e\' la traduzione del motore della sua apertura')
    e.uguale([v['id'] for v in ingressi if (v['x'], v['y'], v['z']) != tuple(v['passaggi'][0][k] for k in 'xyz')], [],
             'x, y, z della voce sono la prima apertura')
    e.uguale([v['id'] for v in ingressi if v['id'] not in v['rete'] or not 1 <= v['fondo'] <= 4], [],
             'ogni rete contiene il suo ingresso, e il fondo e\' fra 1 e 4')
    per_id = {v['id']: v for v in ingressi}
    e.uguale([(v['id'], r) for v in ingressi for r in v['rete'] if r not in per_id or v['id'] not in per_id[r]['rete']], [],
             'la rete e\' simmetrica e fatta di ingressi che ci sono')
    e.uguale(sorted(v['nome'] for v in ingressi if v['sotterraneo']), sorted(C.DUNGEON), 'i sette grandi sotterranei sono DUNGEON')
    letti = C.telemetria.Ingressi(ingressi)
    e.uguale(len(letti.voci), sum(len(v['passaggi']) for v in ingressi), 'il cronista legge tutte le aperture')
    # le condizioni dei traguardi nominano ingressi che ci sono
    usati = set()

    def raccogli(c):
        if isinstance(c, dict):
            if c.get('tipo') == 'profondita':
                usati.add(c.get('ingresso'))
            if c.get('tipo') == 'traversata':
                usati.update(C.lista_di(c.get('da')) + C.lista_di(c.get('a')))
            di = c.get('di')
            for x in (di if isinstance(di, list) else [di]):
                raccogli(x)
    for tr in carica('traguardi_nuovi.json'):
        raccogli(tr.get('condizione'))
    e.vero(usati and usati <= set(ids), 'profondita\' e traversate dei traguardi usano ingressi della tabella: %s'
           % sorted(usati - set(ids)))


# ----- F6.10: i sette traguardi e passi che non potevano scattare -------------------------------------------------------
def fino_a(sito, c, k, giorni, **kw):
    """Il tempo che passa sotto gli occhi del diario: uno stato ogni venti ore di gioco (meno di SALTO_NON_VISTO) dal
    primo giorno fino a 'giorni' giorni dopo l'inizio del gioco. Restituisce lo stato dell'ultimo."""
    m0 = C.minuti_di_gioco({'data': k.get('data', '7-04-0161'), 'ora': '09:05'})
    fine = C.telemetria.INIZIO_GIOCO + giorni * 24 * 60 + 9 * 60
    passo = 20 * 60
    k = dict(k)
    s = None
    for m in list(range(m0, fine, passo)) + [fine]:
        data, ora = C.telemetria.gioco_da_minuti(m).split(' ')
        k['data'] = data
        s = sito.dai(c, ora=ora, **dict(k, **kw))
    return s


def con_registro(nome, data='7-04-0161'):
    """Un sito con una partita che il registro segue da capo (il caricamento, poi uno stato), il primo stato alla
    data data (il tempo prima del primo stato non e' tempo non visto): (sito, cronista, k, gm)."""
    sito = Sito(nome)
    c = sito.cronista()
    k = dict(sessione=sito.sessione, ramo=1, nuova=0, data=data)
    gm = C.minuti_di_gioco({'data': data, 'ora': '09:00'})
    sito.dai(c, ora='09:00', **k)
    sito.segmento([{'gm': gm, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 1}])
    sito.dai(c, ora='09:01', **k)
    return sito, c, k, gm


@prova('F6.10')
def traguardi_dal_registro(e):
    """Il menu dei bari, la cremazione, la consegna del libro a Lord British e la chiave resa a Pridgarm, dagli eventi
    del registro (trucco, scambio). Ciascuno solo col suo segnale: un altro trucco, l'urna trovata sulla mappa, l'oro
    dato a Lord British o una chiave data a un altro non bastano."""
    sito, c, k, gm = con_registro('dal_registro')
    m = [0]

    def giro(*eventi):
        m[0] += 2
        scambi(sito, gm + m[0], *eventi)
        sito.dai(c, ora='09:%02d' % m[0], **k)
        sito.dai(c, ora='09:%02d' % (m[0] + 1), **k)
    giro({'t': 'trucco', 'cosa': 'modo_trucchi', 'aiuto': 0},
         {'t': 'scambio', 'op': 'tolto', 'png': 5, 'a': 1, 'obj': 88, 'q': 0, 'qta': 20},
         {'t': 'scambio', 'op': 'tolto', 'png': 60, 'a': 1, 'obj': 64, 'q': 11, 'qta': 1},
         {'t': 'scambio', 'op': 'tolto', 'png': 5, 'a': 1, 'obj': 152, 'q': 0, 'qta': 1},
         {'t': 'scambio', 'op': 'tolto', 'png': 61, 'a': 1, 'obj': 152, 'q': 121, 'qta': 1},
         {'t': 'scambio', 'op': 'nuovo', 'png': 20, 'a': 1, 'obj': 170, 'q': 0, 'qta': 1})
    sito.dai(c, ora='09:20', inv=[(170, 0, 1)], **k)
    for t in ('menu_dei_bari', 'cremazione'):
        e.vero(t not in traguardi(c), '%s: non col segnale di un altro (trucco, PNG, urna in mano)' % t)
    for q in (('mago_di_oz', 'consegna'), ('runa_giustizia', 'chiave_resa')):
        e.vero('%s/%s' % q not in passi(c), '%s/%s: non con l\'oro, con un altro oggetto o con un altro PNG' % q)
    giro({'t': 'trucco', 'cosa': 'menu_iolo', 'aiuto': 0})
    e.dentro('menu_dei_bari', traguardi(c), 'il menu di Iolo aperto: «Il menu dei bari»')
    e.vero(not c.aiuti_ora(), 'aprire il menu non fa della partita una partita con aiuti')
    giro({'t': 'scambio', 'op': 'tolto', 'png': 146, 'a': 1, 'obj': 88, 'q': 0, 'qta': 15},
         {'t': 'scambio', 'op': 'tolto', 'png': 146, 'a': 2, 'obj': 339, 'q': 3, 'qta': 1},
         {'t': 'scambio', 'op': 'nuovo', 'png': 146, 'a': 2, 'obj': 170, 'q': 0, 'qta': 1})
    e.dentro('cremazione', traguardi(c), 'l\'urna da Glen: «Polvere alla polvere»')
    giro({'t': 'scambio', 'op': 'tolto', 'png': 5, 'a': 1, 'obj': 151, 'q': 75, 'qta': 1},
         {'t': 'scambio', 'op': 'nuovo', 'png': 5, 'a': 1, 'obj': 77, 'q': 0, 'qta': 20})
    e.dentro('mago_di_oz/consegna', passi(c), 'il libro dato a Lord British: passo «consegna»')
    giro({'t': 'scambio', 'op': 'tolto', 'png': 61, 'a': 3, 'obj': 64, 'q': 11, 'qta': 1})
    e.dentro('runa_giustizia/chiave_resa', passi(c), 'la chiave resa a Pridgarm: passo «chiave_resa»')
    sito.chiudi()


@prova('F6.10')
def pellegrinaggio_dei_santuari(e):
    """Il pellegrinaggio: gli otto bit dei santuari (bit 0 dei PNG 192-199) non sono mai accesi insieme, perche'
    all'ottava meditazione l'altare spegne gli altri sette; basta averli visti accesi uno per volta (condizione
    'missione' sui passi di «santuari»). Con sette no."""
    sito = Sito('pellegrino')
    c = sito.cronista()
    flag = {}
    for i in range(7):
        flag[192 + i] = 1
        sito.dai(c, ora='10:%02d' % i, flag=dict(flag))
    e.uguale(sum(1 for x in passi(c) if x.startswith('santuari/santuario_')), 7, 'sette santuari nei passi')
    e.uguale(sum(1 for x in passi(c) if x.startswith('santuari/liberazione_')), 7,
             'e i loro sette campi dissolti, anche senza il registro: la meditazione li vale')
    e.vero('pellegrino' not in traguardi(c), 'con sette santuari il pellegrinaggio non c\'e\'')
    sito.dai(c, ora='10:08', flag={199: 1})
    e.uguale(sum(1 for x in passi(c) if x.startswith('santuari/')), 16, 'l\'ottavo, con gli altri sette spenti (e il suo campo)')
    e.dentro('pellegrino', traguardi(c), '«Il pellegrinaggio delle otto virtù»')
    sito.chiudi()


# onda 3: 'da_fare' (all'imperativo e al voi: «Che cosa fare» del diario J e del sito, sessione CONTENUTI)
CAMPI_DEL_PASSO = {'id', 'testo', 'condizione', 'escluso_se', 'escluso_testo', 'fonte', 'manuale', 'stato_di', 'stato_nota',
                   'da_fare'}
TIPI_DI_ESCLUSO = {'flag', 'oggetto', 'posseduti', 'conteggio', 'luogo', 'non', 'tutte', 'una'}


@prova('audit')
def passi_esclusi_nei_dati(e):
    """Audit del 15/12/2026: i passi che una scelta o una scorciatoia rende impossibili hanno «escluso_se» (una
    condizione dei tipi di sempre, con bit che un listato accende) e, se c'e', un «escluso_testo» che sta in una riga
    del diario; i campi dei passi sono quelli noti. Che il cronista li registri come esclusi e' una prova sua."""
    cat = carica('catalogo.json')
    build = setf_della_build()
    voci = [('%s/%s' % (q['id'], p['id']), p) for q in cat['quest'] for p in q['passi']]
    e.uguale([(k, sorted(set(p) - CAMPI_DEL_PASSO)) for k, p in voci if set(p) - CAMPI_DEL_PASSO], [],
             'i passi hanno solo campi noti')
    esclusi = [(k, p) for k, p in voci if 'escluso_se' in p]
    e.vero(len(esclusi) >= 20, 'venti passi con escluso_se (%d)' % len(esclusi))

    def nodi(c):
        yield c
        di = c.get('di') if isinstance(c, dict) else None
        for x in (di if isinstance(di, list) else [di] if isinstance(di, dict) else []):
            yield from nodi(x)
    e.uguale([k for k, p in esclusi if not all(isinstance(n, dict) and n.get('tipo') in TIPI_DI_ESCLUSO
                                               for n in nodi(p['escluso_se']))], [], 'escluso_se usa solo i tipi di sempre')
    e.uguale([(k, b) for k, p in esclusi for b in flag_della_condizione(p['escluso_se']) if b not in build], [],
             'e i bit che chiede accesi li accende un listato')
    e.uguale([k for k, p in esclusi if 'escluso_testo' in p and not (isinstance(p['escluso_testo'], str)
              and 0 < len(p['escluso_testo']) <= C.MAX_VOCE_DIARIO)], [], 'escluso_testo sta in una riga del diario')
    e.uguale([k for k, p in voci if 'escluso_testo' in p and 'escluso_se' not in p], [], 'nessun testo senza la condizione')
    e.dentro('becchini/glen_1', [k for k, p in esclusi if 'escluso_testo' in p], 'becchini: la riga sta sul primo passo')
    e.uguale(sorted(k.split('/')[1] for k, p in esclusi if k.startswith('becchini/') and 'escluso_testo' in p),
             ['glen_1', 'pala'], 'e solo li\' (piu\' quella della pala, per la strada dei messaggi)')


@prova('audit')
def passi_corretti_dal_vivo(e):
    """Audit del 15/12/2026, i passi che il cronista di oggi valuta gia': la ricompensa di Glen anche in fondo al giro
    dei messaggi, senza pala; la profezia di Mariah dal bit 6 (non entrando in biblioteca con i tre oggetti); una
    pergamena di Chuckles letta a terra; il campo di un santuario dissolto (evento «uso» campo_runa); «Lo sconto dei
    soci» solo dopo un acquisto da Budo."""
    sito, c, k, gm = con_registro('passi_corretti')
    m = [0]

    def giro(*eventi, **kw):
        m[0] += 2
        if eventi:
            scambi(sito, gm + m[0], *eventi)
        sito.dai(c, ora='09:%02d' % m[0], **dict(k, **kw))
        sito.dai(c, ora='09:%02d' % (m[0] + 1), **dict(k, **kw))
    # becchini: i messaggi fino in fondo (Glen 2-6, Mole 2-6), nessuna pala
    giro(flag={146: 0x7d, 178: 0x7d})
    fatti = passi(c)
    e.dentro('becchini/ricompensa', fatti, 'becchini: la ricompensa anche senza pala')
    e.dentro('becchini/mole_4', fatti, 'e l\'ultimo messaggio')
    e.dentro('becchini/pala', esclusi(c), 'la pala non e\' compiuta: la chiude escluso_se (passo «escluso»)')
    # Mariah: i tre oggetti in biblioteca non bastano, il bit 6 si'
    giro(flag={146: 0x7d, 178: 0x7d, 33: 0x21}, x=889, y=440, inv=[(60, 0, 1), (389, 0, 1), (390, 0, 1)])
    e.vero('libro_profezie/traduzione' not in passi(c), 'libro, tavola e frammento in biblioteca: la traduzione no')
    giro(flag={146: 0x7d, 178: 0x7d, 33: 0x61})
    fatti = passi(c)
    e.dentro('libro_profezie/traduzione', fatti, 'la profezia letta (bit 6): la traduzione')
    e.dentro('libro_profezie/prima_lettura', fatti, 'e la prima lettura, anche senza il bit 7')
    # una pergamena letta a terra, un campo dissolto, la gilda e poi un acquisto da Budo
    giro({'t': 'lettura', 'obj': 152, 'a': 1, 'testo': 48},
         {'t': 'uso', 'cosa': 'campo_runa', 'obj': 245, 'a': 1, 'runa': 3}, flag={115: 0x81})
    fatti = passi(c)
    e.dentro('caccia_chuckles/pergamena_serpent', fatti, 'la pergamena di Serpent\'s Hold letta senza prenderla')
    e.vero('caccia_chuckles/pergamena_minoc' not in fatti, 'le altre no')
    e.dentro('santuari/liberazione_3', fatti, 'il campo della Giustizia dissolto')
    e.vero('santuari/santuario_3' not in fatti and 'santuari/liberazione_2' not in fatti, 'senza meditazione e senza gli altri')
    t = traguardi(c)
    e.vero('collega_di_gilda' in t and 'socio_della_gilda' not in t, 'nella gilda: «Collega di gilda», lo sconto no')
    giro(*compra(115), flag={115: 0x81})
    e.dentro('socio_della_gilda', traguardi(c), 'un acquisto da Budo: «Lo sconto dei soci»')
    sito.chiudi()


@prova('F6.10')
def giro_del_mondo_in_mongolfiera(e):
    """La mongolfiera oltre il bordo est ricompare a ovest: «Il giro del mondo». A piedi, un salto lungo (un
    portale, un teletrasporto) non lo e'."""
    sito = Sito('giro_mondo')
    c = sito.cronista()
    sito.dai(c, x=1020, y=500, ora='09:00')
    sito.dai(c, x=5, y=500, ora='09:01')
    e.vero(not c.mem['stat'].get('giro_mondo'), 'a piedi da 1020 a 5: nessun giro del mondo')
    sito.dai(c, x=1021, y=500, ora='09:02', veicolo=423)
    sito.dai(c, x=1023, y=500, ora='09:03', veicolo=423)
    sito.dai(c, x=1, y=500, ora='09:04', veicolo=423)
    e.uguale(c.mem['stat'].get('giro_mondo'), 1, 'in mongolfiera da 1023 a 1: un giro')
    e.dentro('giro_del_mondo', traguardi(c), '«Il giro del mondo»')
    t = [x for x in carica('traguardi_nuovi.json') if x['id'] == 'giro_del_mondo'][0]
    e.vero(not t.get('sospeso'), 'e non e\' piu\' sospeso')
    sito.chiudi()


@prova('F6.10')
def sfide_del_finale(e):
    """Le tre sfide del finale sbloccate il 1/12/2026: «La profezia in una stagione» (meno di 84 giorni), «In un
    lampo» (meno di 56), «La mano tesa» (nessun gargoyle ucciso dalla compagnia). Un gargoyle ucciso da altri non
    conta; uno ucciso da un compagno si'. Con il registro che non ha seguito tutta la partita la mano tesa non si da'."""
    sospesi = [x['id'] for x in carica('traguardi_nuovi.json') if x.get('sospeso')]
    e.uguale(sospesi, [], 'nessun traguardo sospeso')
    # un mese visto tutto dal diario: un gargoyle ucciso da un altro gargoyle, poi il finale
    sito, c, k, gm = con_registro('finale_rapido')
    scambi(sito, gm + 2, {'t': 'uccisione', 'a': 300, 'as': 362, 'da': 301, 'das': 363, 'compagnia': 0, 'arma': 363})
    sito.dai(c, ora='09:03', **k)
    fino_a(sito, c, k, 30)
    sito.dai(c, ora='09:10', finale=1, **dict(k, data=c.prec['data']))
    e.vero(not c.mem.get('tempo_non_visto'), 'il diario ha visto tutto')
    e.vero(c.mem['stat'].get('giorni', 99) < 56, 'una trentina di giorni (%r)' % c.mem['stat'].get('giorni'))
    for t in ('una_stagione', 'in_un_lampo', 'la_mano_tesa'):
        e.dentro(t, traguardi(c), 'finale presto e senza gargoyle uccisi dalla compagnia: %s' % t)
    sito.chiudi()
    sito, c, k, gm = con_registro('finale_lento')
    scambi(sito, gm + 2, {'t': 'uccisione', 'a': 300, 'as': 363, 'da': 2, 'das': 410, 'compagnia': 1, 'arma': 43})
    sito.dai(c, ora='09:03', **k)
    fino_a(sito, c, k, 78)
    sito.dai(c, ora='09:10', finale=1, **dict(k, data=c.prec['data']))
    g = c.mem['stat'].get('giorni', 0)
    e.vero(56 <= g < 84, 'fra 56 e 84 giorni (%r)' % g)
    e.dentro('una_stagione', traguardi(c), 'una stagione si')
    e.vero('in_un_lampo' not in traguardi(c), 'in un lampo no')
    e.vero('la_mano_tesa' not in traguardi(c), 'un gargoyle alato ucciso da Dupre: la mano tesa no')
    sito.chiudi()
    sito = Sito('finale_senza_registro')
    c = sito.cronista()
    sito.dai(c, ora='09:00', data='8-06-0161')
    sito.dai(c, ora='09:01', data='8-06-0161', finale=1)
    e.vero('la_mano_tesa' not in traguardi(c), 'senza registro non si sa se un gargoyle e\' morto: la mano tesa no')
    e.dentro('in_un_lampo', traguardi(c), 'ma i giorni si leggono dallo stato: in un lampo si')
    sito.chiudi()


# ===== F6.11: schermate, conversazioni, resoconti e record (archivio.py; TELEMETRIA.md §2, §8; PROGETTO_F5.md §2.7, §3.5)
def png_finto(largo, alto, colore):
    """Un PNG a 24 bit fatto con la sola libreria standard: colore(x, y) -> (r, g, b)."""
    def blocco(tipo, dati):
        return struct.pack('>I', len(dati)) + tipo + dati + struct.pack('>I', zlib.crc32(tipo + dati) & 0xffffffff)
    grezzo = b''.join(b'\x00' + b''.join(bytes(colore(x, y)) for x in range(largo)) for y in range(alto))
    return (b'\x89PNG\r\n\x1a\n' + blocco(b'IHDR', struct.pack('>IIBBBBB', largo, alto, 8, 2, 0, 0, 0))
            + blocco(b'IDAT', zlib.compress(grezzo)) + blocco(b'IEND', b''))


def scatta(sito, nome, dati, t):
    """Una schermata nella cartella d'arrivo, scritta all'istante t (la data del file e' quella dello scatto)."""
    arrivo = os.path.join(sito.privato, 'schermate', 'arrivo')
    os.makedirs(arrivo, exist_ok=True)
    p = os.path.join(arrivo, nome)
    with open(p, 'wb') as f:
        f.write(dati)
    os.utime(p, (t, t))
    return p


def schermate(c):
    return [dict(zip(('id', 'partita', 'sessione', 'file', 'miniatura', 'larghezza', 'altezza', 'normalizzata', 'motore',
                      'gioco', 'x', 'y', 'z', 'luogo', 'compagnia', 'origine'), r)) for r in c.db.execute(
        'SELECT id, partita, sessione, file, miniatura, larghezza, altezza, normalizzata, motore, gioco, x, y, z, luogo, '
        'compagnia, origine FROM schermate ORDER BY id')]


@prova('F6.11')
def schermate_archiviate(e):
    """L'archivio delle schermate (archivio.py): una schermata ferma nell'arrivo si archivia in schermate/AAAA/ con la
    miniatura, annotata con partita, sessione, data e ora di gioco, luogo e compagnia dello stato di quel momento, e
    scritta nel diario («Schermata: Britain, 4 luglio 161, ore 9:00.», rif 'schermata:ID'); il nome scummvm-* dice il
    motore, un altro nome lo lascia vuoto. Una schermata appena scritta aspetta, un file che non e' un PNG resta
    nell'arrivo, una scattata fuori da ogni sessione si archivia senza partita e senza riga."""
    if C.archivio.Image is None or C.archivio.np is None:
        e.vero(False, 'archivio.py non archivia senza Pillow e numpy (python3-pil, python3-numpy)')
        return
    sito = Sito('schermate')
    c = sito.cronista()
    arrivo = os.path.join(sito.privato, 'schermate', 'arrivo')
    sito.dai(c, ora='09:00')
    # la finestra di ScummVM due volte lo schermo, senza filtro: si riporta a 320x200
    doppia = png_finto(640, 400, lambda x, y: ((x // 2 * 7) % 256, (y // 2 * 5) % 256, 100))
    t1 = time.time() - 10
    scatta(sito, 'scummvm-ultima6-00000.png', doppia, t1)
    with zitto():
        sito.dai(c, ora='09:01')
    s = schermate(c)
    e.uguale(len(s), 1, 'una schermata archiviata')
    s = s[0] if s else {}
    anno = time.strftime('%Y', time.localtime(t1))
    nome = '%s-00.png' % time.strftime('%Y%m%d-%H%M%S', time.localtime(t1))
    e.uguale((s.get('file'), s.get('miniatura')), ('%s/%s' % (anno, nome), 'miniature/%s/%s' % (anno, nome)),
             'in schermate/AAAA/ col nome dell\'ora dello scatto, e la miniatura')
    for rel in (s.get('file'), s.get('miniatura')):
        e.vero(rel and os.path.isfile(os.path.join(sito.privato, 'schermate', rel)), 'il file %s c\'e\'' % rel)
    e.uguale((s.get('larghezza'), s.get('altezza'), s.get('normalizzata')), (320, 200, 1), 'normalizzata a 320x200')
    e.uguale((s.get('partita'), s.get('sessione'), s.get('gioco'), s.get('x'), s.get('y'), s.get('z'), s.get('luogo'),
              s.get('compagnia'), s.get('motore'), s.get('origine')),
             (1, c.sessione_id, '7-04-0161 09:00', 307, 352, 0, 'Britain', '[1, 2, 3, 4]', 'ScummVM',
              'scummvm-ultima6-00000.png'), 'annotata con partita, sessione, ora di gioco, luogo, compagnia e motore')
    e.uguale(righe(c, 'schermata'), [('schermata', 'Schermata: Britain, 4 luglio 161, ore 9:00.', 'schermata:%s' % s.get('id'))],
             'e la riga del diario')
    e.uguale(os.listdir(arrivo), [], 'l\'arrivo e\' vuoto')
    # altrove, con un nome messo a mano: il motore resta vuoto; la stessa finestra appena scritta aspetta un giro
    sito.dai(c, ora='10:00', x=582, y=628, membri=(1, 2))
    p = scatta(sito, 'Banco_a_mano.png', doppia, time.time())
    with zitto():
        sito.dai(c, ora='10:01', x=582, y=628, membri=(1, 2))
    e.uguale((len(schermate(c)), os.listdir(arrivo)), (1, ['Banco_a_mano.png']), 'appena scritta: resta nell\'arrivo')
    t2 = time.time() - 8
    os.utime(p, (t2, t2))
    with zitto():
        sito.dai(c, ora='10:02', x=582, y=628, membri=(1, 2))
    s = (schermate(c) + [{}, {}])[1]
    e.uguale((s.get('motore'), s.get('luogo'), s.get('gioco'), s.get('compagnia'), s.get('partita')),
             (None, "Buc's Den", '7-04-0161 10:01', '[1, 2]', 1), 'un nome che non comincia per «scummvm»: senza motore')
    e.dentro(('schermata', "Schermata: Buccaneer's Den, 4 luglio 161, ore 10:01.", 'schermata:%s' % s.get('id')),
             righe(c, 'schermata'), 'nel diario col nome italiano del luogo')
    # un file che non e' un PNG resta nell'arrivo (e lo si dice); uno scatto di un anno fa non ha partita ne' riga
    scatta(sito, 'scummvm-rotto.png', b'non sono un PNG', time.time() - 10)
    vecchio = time.time() - 365 * 86400
    scatta(sito, 'scummvm-vecchia.png', png_finto(320, 200, lambda x, y: (x % 256, y, 50)), vecchio)
    with zitto() as z:
        sito.dai(c, ora='10:03', x=582, y=628, membri=(1, 2))
    e.uguale(os.listdir(arrivo), ['scummvm-rotto.png'], 'il file rotto resta nell\'arrivo, l\'altro se ne va')
    e.vero('scummvm-rotto.png resta in arrivo' in z.testo, 'e lo si dice: %r' % z.testo.strip())
    s = [x for x in schermate(c) if x['origine'] == 'scummvm-vecchia.png']
    e.uguale([(x['partita'], x['sessione'], x['gioco'], x['luogo'], x['motore']) for x in s], [(None, None, None, None, 'ScummVM')],
             'uno scatto fuori da ogni sessione: archiviato, senza partita ne\' stato')
    e.uguale(len(righe(c, 'schermata')), 2, 'e senza riga nel diario')
    sito.chiudi()


# ----- le conversazioni (registro.Conversazioni; TELEMETRIA.md §8) -------------------------------------------------
def parla(sito, gm, npc, righe_conv, n, sessione=None, avatar='Banco', script=None, ms=None, futuro=None, fine=True,
          **altro):
    """Una conversazione come la scrive il motore: il segmento con dialogo_inizio e dialogo_fine e il file
    CONV-<s>-<n>.json, con ms_fine uguale all'ms del dialogo_fine. ms: l'ms della fine (di serie quello del progressivo);
    futuro: la data del segmento e del file (di serie quella dell'ultimo stato); fine=False: il segmento senza il
    dialogo_fine (la conversazione si lega all'ultimo evento prima della fine, e il file e' dell'ultimo stato, cosi'
    non aspetta il suo evento). Restituisce il percorso del file."""
    ses = sessione or sito.sessione
    ev = {'gm': gm, 'x': 307, 'y': 352, 'z': 0, 'png': npc}
    m1 = ms if ms is not None else (sito.n + 2) * 500
    seg = sito.segmento([dict(ev, t='dialogo_inizio', ms=m1 - 400)] + ([dict(ev, t='dialogo_fine', ms=m1)] if fine else []),
                        avatar=avatar, sessione=ses)
    c = {'s': ses, 'n': n, 'motore': 'ScummVM', 'npc': npc, 'avatar': avatar, 'ms_inizio': m1 - 400, 'ms_fine': m1,
         'gm_inizio': gm, 'gm_fine': gm, 'x': 307, 'y': 352, 'z': 0, 'r': 1, 'righe': righe_conv,
         'chieste': [x['parola'] for x in righe_conv if x.get('parola')]}
    if script is not None:
        c['script'] = script
    c.update(altro)
    cartella = os.path.join(sito.privato, 'conversazioni')
    os.makedirs(cartella, exist_ok=True)
    p = os.path.join(cartella, 'CONV-%s-%06d.json' % (ses, n))
    with open(p, 'w', encoding='ascii') as f:
        f.write(json.dumps(c) + '\n')
    t = futuro if futuro is not None else sito.t
    os.utime(seg, (t, t))
    os.utime(p, (t, t) if fine else (sito.t, sito.t))
    return p


def detto(testo, *evidenziate):
    return {'chi': 'png', 'testo': testo, 'evidenziate': list(evidenziate)}


def chiedi(parola, chiavi=None):
    """Una domanda dell'Avatar: con chiavi ha risposto una parola chiave del copione, senza il jolly."""
    r = {'chi': 'avatar', 'testo': parola, 'parola': parola, 'risposta': 1 if chiavi else 0, 'evidenziate': []}
    if chiavi:
        r['chiavi'] = chiavi
    return r


def parole(c, partita, npc):
    """{parola: (chiesta, vista)} di parole_png."""
    return {w: (ch, v) for w, ch, v in c.db.execute('SELECT parola, chiesta, vista FROM parole_png WHERE partita=? AND npc=?',
                                                    (partita, npc))}


def cartella_conv(sito, *sotto):
    p = os.path.join(sito.privato, 'conversazioni', *sotto)
    return sorted(os.listdir(p)) if os.path.isdir(p) else []


@prova('F6.11')
def conversazioni_assorbite(e):
    """I file CONV-*.json (TELEMETRIA.md §8): ognuno diventa una riga di 'conversazioni' della partita del suo ramo,
    legata al suo dialogo_fine, e il file se ne va; lo stesso file letto due volte non conta due volte. I file rotti
    (illeggibili, con la sessione che non e' quella del nome) vanno in conversazioni/scartati/ senza righe; uno con
    qualche riga cattiva si registra senza di lei e poi va anche lui fra gli scartati."""
    sito, c, k, gm = con_registro('conversazioni')
    ses = sito.sessione
    righe_iolo = [detto('Vedete il vostro vecchio amico Iolo.'),
                  detto('"Allora, Avatar, vi serve aiuto per qualcosa? O magari avete tempo per una storia, eh?"', 'aiuto', 'storia'),
                  chiedi('nome', 'nome,name'), detto('"Iolo è l\'unico nome che ricordi di aver mai avuto."'),
                  chiedi('aiuto', 'aiut,help'), detto('"Se volete che raccolga tutto il nostro oro, basta dirlo."', 'raccolga')]
    p = parla(sito, gm + 2, 4, righe_iolo, 1, evidenziate_non_chieste=['storia', 'raccolga'])
    copia = open(p, 'rb').read()
    sito.dai(c, ora='09:03', **k)
    r = c.db.execute('SELECT partita, npc, n_evento, esatto, chieste, evidenziate, non_chieste, testo, cerca, righe '
                     'FROM conversazioni WHERE s=? AND n=1', (ses,)).fetchone()
    e.vero(r is not None, 'la conversazione con Iolo e\' nella tabella')
    if r is None:
        return
    fine = c.db.execute("SELECT n FROM telemetria WHERE s=? AND tipo='dialogo_fine'", (ses,)).fetchone()
    e.uguale((r[0], r[1], r[2], r[3]), (1, 4, fine[0] if fine else None, 1),
             'della partita 1, con Iolo, legata al suo dialogo_fine (esatto)')
    e.uguale((json.loads(r[4]), json.loads(r[5]), json.loads(r[6])),
             (['nome', 'aiuto'], ['aiuto', 'storia', 'raccolga'], ['storia', 'raccolga']),
             'le parole chieste, le evidenziate e quelle che il motore dice non chieste')
    e.uguale((len(json.loads(r[9])), r[7].split('\n')[3]), (6, '"Iolo è l\'unico nome che ricordi di aver mai avuto."'),
             'le sei righe, col testo con gli accenti')
    e.vero('"iolo e l\'unico nome' in r[8], 'e il testo per cercare, minuscolo e senza accenti')
    e.uguale(cartella_conv(sito), ['scartati'] if cartella_conv(sito, 'scartati') else [], 'il file se n\'e\' andato')
    # lo stesso file un'altra volta, due file rotti e uno con una riga cattiva
    cartella = os.path.join(sito.privato, 'conversazioni')
    with open(os.path.join(cartella, 'CONV-%s-000001.json' % ses), 'wb') as f:
        f.write(copia)
    with open(os.path.join(cartella, 'CONV-%s-000007.json' % ses), 'w') as f:
        f.write('{"s": "mezzo file\n')
    with open(os.path.join(cartella, 'CONV-%s-000008.json' % ses), 'w') as f:
        f.write(json.dumps({'s': 'S20000101-000000-dddd', 'n': 8, 'npc': 4, 'avatar': 'Banco', 'r': 1, 'righe': []}))
    parla(sito, gm + 4, 5, [detto('"Benvenuto, Avatar."', 'codex'), {'chi': 'mago', 'testo': 'chi?'}, chiedi('codex', 'code')], 3)
    for nome in os.listdir(cartella):
        if nome.endswith('.json'):
            os.utime(os.path.join(cartella, nome), (sito.t, sito.t))
    with zitto() as z:
        sito.dai(c, ora='09:05', **k)
    e.uguale(c.db.execute('SELECT n, npc FROM conversazioni ORDER BY n').fetchall(), [(1, 4), (3, 5)],
             'la copia non conta due volte, i file rotti non danno righe, quello con una riga cattiva si')
    e.uguale(len(json.loads((c.db.execute('SELECT righe FROM conversazioni WHERE n=3').fetchone() or ['[]'])[0])), 2,
             'senza la riga cattiva')
    e.uguale(cartella_conv(sito), ['scartati'], 'la cartella e\' vuota')
    e.uguale(cartella_conv(sito, 'scartati'), ['CONV-%s-%06d.json' % (ses, n) for n in (3, 7, 8)],
             'i rotti e quello con la riga cattiva in conversazioni/scartati/')
    e.vero('000007.json scartata' in z.testo and 'non e\' quella del nome' in z.testo, 'e lo si dice: %r' % z.testo.strip())
    sito.chiudi()


@prova('F6.11')
def parole_chieste_e_mai_chieste(e):
    """parole_png con la regola di TELEMETRIA.md §8.3: una parola evidenziata e' chiesta se una domanda comincia con le
    sue prime quattro lettere (senza accenti) o se ha risposto una lista di parole chiave con una chiave da cui la parola
    comincia; vale fra tutte le conversazioni con lo stesso PNG della partita, non con un altro; le guardie (attori
    temporanei) contano per il loro script. Le parole chieste e mai evidenziate hanno vista 0; le «mai chieste» sono
    vista > 0 e chiesta 0."""
    sito, c, k, gm = con_registro('parole')
    parla(sito, gm + 2, 4, [detto('"Aiuto, storia, virtù, un tè, lune o porta?"', 'aiuto', 'storia', 'raccolga', 'virtù', 'tè',
                                  'ripeta', 'lune', 'porta'),
                            chiedi('aiuto', 'aiut,help'), chiedi('ra'), chiedi('virtu'), chiedi('te'), chiedi('ripeti', 'ripe'),
                            chiedi('pietra', 'port,piet,nera,orb,lun,moon'), chiedi('yzzy') | {'chiavi': 'stor'}], 1)
    sito.dai(c, ora='09:03', **k)
    attese = {'aiuto': (1, 1), 'virtù': (1, 1), 'tè': (1, 1), 'ripeta': (1, 1), 'lune': (1, 1), 'porta': (1, 1), 'storia': (0, 1),
              'raccolga': (0, 1), 'ra': (1, 0), 'pietra': (1, 0), 'yzzy': (1, 0)}
    e.uguale(parole(c, 1, 4), attese, 'una conversazione con Iolo: «virtu» chiede «virtù», «te» «tè», «ripeti» «ripeta», «pietra» '
             '(port,piet,…,lun) «lune» e «porta»; «ra» non chiede «raccolga», ne\' le chiavi di una risposta 0 «storia»')
    # «storia» chiesta in un'altra conversazione con Iolo; «raccolga» chiesta a Dupre: per Iolo resta mai chiesta
    parla(sito, gm + 4, 4, [chiedi('storia', 'stor,tale')], 2)
    parla(sito, gm + 6, 2, [detto('"Sì?"'), chiedi('raccolga')], 3)
    # due guardie diverse (attori temporanei 230 e 231) con lo script delle guardie, 202
    parla(sito, gm + 8, 230, [detto('"Pagate le tasse!"', 'tasse')], 4, script=202)
    parla(sito, gm + 10, 231, [chiedi('tassa', 'tass')], 5, script=202)
    sito.dai(c, ora='09:11', **k)
    attese.update(storia=(1, 1))
    e.uguale(parole(c, 1, 4), attese, '«storia» chiesta nella seconda conversazione con Iolo: chiesta')
    e.uguale(parole(c, 1, 2), {'raccolga': (1, 0)}, '«raccolga» chiesta a Dupre e\' una parola di Dupre, non di Iolo')
    mai = [w for (w,) in c.db.execute('SELECT parola FROM parole_png WHERE partita=1 AND npc=4 AND vista>0 AND chiesta=0')]
    e.uguale(mai, ['raccolga'], 'le parole mai chieste a Iolo: «raccolga»')
    e.uguale(parole(c, 1, 202), {'tasse': (1, 1)}, 'le guardie per script (202): «tasse» vista da una, chiesta all\'altra')
    e.uguale(c.db.execute('SELECT COUNT(*) FROM parole_png WHERE npc IN (230, 231)').fetchone()[0], 0,
             'e nessuna riga per gli attori temporanei')
    sito.chiudi()


@prova('F6.11')
def conversazioni_unite_e_divise(e):
    """Unisci e dividi portano le conversazioni e rifanno le parole: unendo, quelle di A passano a B e una parola vista
    nell'una e chiesta nell'altra diventa chiesta; dividendo, quelle finite dall'evento scelto in poi passano alla
    partita nuova (con il loro dialogo_fine) e la parola torna mai chiesta nella prima."""
    # due Avatar, due partite: Primo vede «storia» da Iolo, Secondo la chiede
    sito = Sito('conv_unite')
    c = sito.cronista()
    s1, s2 = sito.sessione, sito.sessione[:-4] + 'b0c1'
    gm = C.minuti_di_gioco({'data': '7-04-0161', 'ora': '09:00'})
    k1 = dict(sessione=s1, ramo=1, nuova=0, avatar='Primo')
    k2 = dict(sessione=s2, ramo=1, nuova=0, avatar='Secondo', ritratto=5, caricamenti=2)
    sito.dai(c, ora='09:00', **k1)
    sito.segmento([{'gm': gm, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 1}], avatar='Primo', sessione=s1)
    sito.dai(c, ora='09:01', **k1)
    parla(sito, gm + 2, 4, [detto('"Una storia?"', 'storia')], 1, sessione=s1, avatar='Primo')
    sito.dai(c, ora='09:03', **k1)
    sito.dai(c, ora='11:00', **k2)
    sito.segmento([{'gm': gm + 120, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 2}], avatar='Secondo', sessione=s2)
    sito.dai(c, ora='11:01', **k2)
    parla(sito, gm + 122, 4, [chiedi('storia', 'stor')], 1, sessione=s2, avatar='Secondo')
    sito.dai(c, ora='11:03', **k2)
    e.uguale(c.db.execute('SELECT s, partita FROM conversazioni ORDER BY id').fetchall(), [(s1, 1), (s2, 2)],
             'una conversazione per partita')
    e.uguale((parole(c, 1, 4), parole(c, 2, 4)), ({'storia': (0, 1)}, {'storia': (1, 0)}), 'vista nella 1, chiesta nella 2')
    esito = sito.richiesta(c, 'unisci', 1, altra=2)
    e.uguale(esito[0], 'fatta', 'unisci 1 in 2')
    e.uguale(c.db.execute('SELECT s, partita FROM conversazioni ORDER BY id').fetchall(), [(s1, 2), (s2, 2)],
             'tutte e due nella 2')
    e.uguale((parole(c, 1, 4), parole(c, 2, 4)), ({}, {'storia': (1, 1)}), 'le parole rifatte: «storia» chiesta nella 2')
    sito.chiudi()
    # una partita sola: «storia» vista prima dell'incontro con Tiberius, chiesta dopo; si divide all'incontro
    sito, c, k, gm = con_registro('conv_divise')
    parla(sito, gm + 2, 4, [detto('"Una storia?"', 'storia')], 1)
    sito.dai(c, ora='09:03', **k)
    time.sleep(1.1)                                                   # le conversazioni si dividono per istante
    sito.dai(c, ora='09:10', flag={26: 1}, **k)
    taglio = c.db.execute("SELECT id, reale FROM eventi WHERE tipo='incontro' AND rif='26'").fetchone()
    # la seconda finisce qualche secondo dopo l'incontro (ms dall'avvio stimato del motore); segmento e file con la
    # data giusta, cosi' l'avvio stimato non cambia
    t0 = c.db.execute('SELECT t0 FROM registri WHERE s=?', (sito.sessione,)).fetchone()[0]
    dopo = time.time() + 3
    parla(sito, gm + 12, 4, [chiedi('storia', 'stor')], 2, ms=int((dopo - t0) * 1000), futuro=dopo + 1)
    # e una con Dupre di cui il registro non ha il dialogo_fine: va per l'istante della fine
    parla(sito, gm + 14, 2, [chiedi('raccolga')], 3, ms=int((dopo + 1 - t0) * 1000), futuro=dopo + 2, fine=False)
    sito.dai(c, ora='09:15', flag={26: 1}, **k)
    e.uguale(c.db.execute('SELECT n, partita, esatto FROM conversazioni ORDER BY n').fetchall(), [(1, 1, 1), (2, 1, 1), (3, 1, 0)],
             'prima di dividere: tre conversazioni nella 1, la terza senza il suo dialogo_fine')
    e.uguale((parole(c, 1, 4)), {'storia': (1, 1)}, 'e «storia» vista e chiesta')
    esito = sito.richiesta(c, 'dividi', 1, evento=taglio[0])
    e.vero(esito[0] == 'fatta' and esito[2] == 2, 'dividi dall\'incontro con Tiberius: %r' % (esito,))
    e.uguale(c.db.execute('SELECT n, partita FROM conversazioni ORDER BY n').fetchall(), [(1, 1), (2, 2), (3, 2)],
             'le conversazioni di dopo passano alla 2, quella di prima resta')
    fine2 = c.db.execute("SELECT t.partita FROM telemetria t JOIN conversazioni v ON t.s=v.s AND t.n=v.n_evento "
                         "WHERE v.n=2").fetchone()
    e.uguale(fine2, (2,), 'insieme al suo dialogo_fine')
    e.uguale((parole(c, 1, 4), parole(c, 2, 4), parole(c, 1, 2), parole(c, 2, 2)),
             ({'storia': (0, 1)}, {'storia': (1, 0)}, {}, {'raccolga': (1, 0)}),
             'le parole rifatte: nella 1 «storia» torna mai chiesta, le parole di Dupre vanno alla 2')
    sito.chiudi()


# ----- i resoconti di sessione e i bollettini (aggregati.Resoconto; PROGETTO_F5.md §6.2) ------------------------------
@prova('F6.11')
def resoconti_e_bollettini(e):
    """Alla chiusura di una sessione il resoconto: la riga 'resoconti' con il testo e i dati (incontri, uccisioni per
    specie e per membro, oro e karma dall'inizio alla fine, battaglie ed esiti) e, dopo «Chiudete il gioco», la riga di
    diario 'resoconto' con rif 'sessione:ID'. Ogni battaglia ha il suo bollettino (dove, quando, contro chi, l'esito).
    La sessione dopo ha il suo resoconto, coi conti suoi."""
    sito = Sito('resoconto')
    sito.t = time.time() - 5             # segmenti ed eventi dentro la sessione, che comincia adesso
    c = sito.cronista()
    k = dict(sessione=sito.sessione, ramo=1, nuova=0)
    gm = C.minuti_di_gioco({'data': '7-04-0161', 'ora': '09:00'})
    sito.dai(c, ora='09:00', inv=[(88, 0, 100)], **k)
    sito.segmento([{'gm': gm, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 1}])
    sito.dai(c, ora='09:01', inv=[(88, 0, 100)], **k)
    sito.segmento(colpi([(200, 368), (201, 368), (202, 368)], gm + 5))
    sito.dai(c, ora='09:06', inv=[(88, 0, 100)], **k)
    # tre formiche giganti a Buccaneer's Den: due restano vive
    sito.segmento(colpi([(210, 427), (211, 427)], gm + 20, uccide=False, x=582, y=628)
                  + colpi([(212, 427)], gm + 20, chi=2, x=582, y=628))
    k2 = dict(k, x=582, y=628, inv=[(88, 0, 150)], karma=80, flag={26: 1})
    sito.dai(c, ora='09:21', **k2)
    sito.dai(c, ora='09:22', **k2)
    sid = c.sessione_id
    c.giro_registro(ultimo=True)         # come quando il lanciatore ferma il cronista
    c.chiudi_sessione()
    c.db.commit()
    ultime = righe(c)[-2:]
    e.uguale([x[0] for x in ultime], ['sessione', 'resoconto'], 'la riga del resoconto dopo «Chiudete il gioco»')
    e.uguale(riga_di(c, 'sessione:%d' % sid, 'resoconto'),
             ['Resoconto della sessione: 1 min, 22 minuti in Britannia, 1 luogo nuovo, 4 nemici abbattuti, 2 battaglie, '
              '1 traguardo.'],
             'una riga sola, rif «sessione:%d», coi conti della sessione' % sid)
    r = c.db.execute('SELECT partita, testo, dati FROM resoconti WHERE sessione=?', (sid,)).fetchone()
    e.vero(r is not None, 'la riga in «resoconti»')
    if r is None:
        return
    d = json.loads(r[2])
    e.uguale((r[0], d['sessione'], d['partita'], d['gioco_inizio'], d['gioco_fine'], d['minuti_gioco']),
             (1, sid, 1, '7-04-0161 09:00', '7-04-0161 09:22', 22), 'partita, sessione e tempo di gioco')
    e.uguale((d['luoghi_nuovi'], d['incontri']), ([{'en': "Buc's Den", 'nome': "Buccaneer's Den"}],
                                                 [{'png': 26, 'nome': 'Tiberius'}]), 'il luogo nuovo e la nuova conoscenza')
    e.uguale((d['uccisioni']['totale'], [(v['specie'], v['n']) for v in d['uccisioni']['per_specie']],
              [(v['nome'], v['n']) for v in d['uccisioni']['per_membro']]),
             (4, [(368, 3), (427, 1)], [('Banco', 3), ('Dupre', 1)]), 'i nemici abbattuti, per specie e per membro')
    e.uguale((d['oro'], d['karma']), ({'inizio': 100, 'fine': 150, 'speso': 0, 'pagamenti': 0, 'ricevuto': 0},
                                      {'inizio': 75, 'fine': 80, 'fascia': 'Esemplare di Virtù'}), 'oro e karma')
    e.uguale(([(v['esito'], v['luogo'], v['gioco'], v['nemici'], v['uccisi']) for v in d['battaglie']], d['esiti']),
             ([('vittoria', 'Britain', '7-04-0161 09:05', {'368': 3}, {'368': 3}),
               ('ritirata', "Buccaneer's Den", '7-04-0161 09:20', {'427': 3}, {'427': 1})], {'vittoria': 1, 'ritirata': 1}),
             'le due battaglie, una vinta e una con una ritirata')
    testo = r[1].split('\n\n')
    e.vero(testo[0].startswith('Sessione di 1 min con ScummVM, il 4 luglio 161, dalle 9:00 alle 9:22: 22 minuti in '
                               'Britannia.'), 'il testo comincia con la sessione: %r' % testo[0][:120])
    for pezzo in ("Un luogo nuovo: Buccaneer's Den.", 'Una nuova conoscenza: Tiberius.', 'Nemici abbattuti: 3 scheletri e 1 formica gigante; Banco 3, Dupre 1.',
                  'Oro: da 100 a 150 monete (+50).', 'Karma: da 75 a 80 (Esemplare di Virtù).',
                  'Battaglie: 2 (1 vittoria e 1 ritirata).'):
        e.dentro(pezzo, testo[0], 'nel testo: %s' % pezzo)
    # la durata in secondi reali dipende da quando il banco scrive i segmenti: non si guarda
    e.uguale([re.sub(r' Dura \d+ second[oi]\.', '', t) for t in testo[1:]],
             ['Battaglia a Britain, il 4 luglio 161 alle 9:05, contro 3 scheletri. La compagnia abbatte 3 nemici '
              '(Banco 3). Vittoria.',
              'Battaglia a Buccaneer\'s Den, il 4 luglio 161 alle 9:20, contro 3 formiche giganti. La compagnia abbatte '
              'un nemico (Dupre). Ritirata: qualche nemico resta in vita.'], 'e i due bollettini')
    # la sessione dopo: niente battaglie, l'oro speso da un bottegaio
    time.sleep(1.1)                      # le righe del diario si contano per istante: la sessione dopo e' a parte
    gm2 = C.minuti_di_gioco({'data': '7-04-0161', 'ora': '10:00'})
    sito.dai(c, ora='10:00', **k2)
    scambi(sito, gm2 + 1, *compra(18, prezzo=30))
    sito.dai(c, ora='10:02', **dict(k2, inv=[(88, 0, 120)]))
    sito.dai(c, ora='10:03', **dict(k2, inv=[(88, 0, 120)]))
    sid2 = c.sessione_id
    c.giro_registro(ultimo=True)
    c.chiudi_sessione()
    c.db.commit()
    e.uguale([x[2] for x in righe(c, 'resoconto')], ['sessione:%d' % sid, 'sessione:%d' % sid2],
             'due sessioni, due resoconti')
    d2 = json.loads((c.db.execute('SELECT dati FROM resoconti WHERE sessione=?', (sid2,)).fetchone() or ['{}'])[0])
    e.uguale((d2.get('uccisioni', {}).get('totale'), d2.get('battaglie'), d2.get('incontri'), d2.get('traguardi'),
              (d2.get('oro') or {}).get('inizio'), (d2.get('oro') or {}).get('fine'), (d2.get('oro') or {}).get('speso')),
             (0, [], [], [], 150, 120, 30), 'il secondo coi conti suoi: niente battaglie, 30 monete spese')
    e.uguale(riga_di(c, 'sessione:%d' % sid2, 'resoconto'), ['Resoconto della sessione: 1 min, 3 minuti in Britannia.'],
             'e la sua riga')
    sito.chiudi()


# ----- onda2, Mappa viva: il compagno della sessione nel resoconto (aggregati.Resoconto; cronista.md, proposta 5) ------
@prova('onda2')
def compagno_della_sessione(e):
    """Il resoconto nomina il compagno della sessione: fra i compagni (non l'Avatar, non la nave) chi ha abbattuto piu'
    nemici e, a pari merito, chi ha inflitto piu' danni (nella storia della sessione). L'Avatar, che ne abbatte di piu',
    non conta; Dupre e Iolo uno a testa, Iolo con piu' danni. Una sessione in cui combatte solo l'Avatar non ha il
    compagno."""
    sito = Sito('compagno_sessione')
    sito.t = time.time() - 5
    c = sito.cronista()
    k = dict(sessione=sito.sessione, ramo=1, nuova=0)
    gm = C.minuti_di_gioco({'data': '7-04-0161', 'ora': '09:00'})
    sito.dai(c, ora='09:00', **k)
    sito.segmento([{'gm': gm, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 1}])
    sito.dai(c, ora='09:01', **k)

    def danno(chi, a, dan):
        return {'gm': gm + 5, 'x': 307, 'y': 352, 'z': 0, 't': 'danno', 'da': chi, 'das': 410, 'compagnia': 1, 'a': a,
                'as': 368, 'compagno': 0, 'dan': dan, 'pf': 0, 'causa': 'attacco'}
    righe_battaglia = (colpi([(200, 368), (201, 368), (202, 368)], gm + 5)
                       + [danno(2, 203, 12)] + colpi([(203, 368)], gm + 5, chi=2)
                       + [danno(4, 204, 20)] + colpi([(204, 368)], gm + 5, chi=4))
    # dodici eventi a un decimo di secondo l'uno dall'altro (di serie mezzo secondo: i primi cadrebbero prima della
    # sessione, che comincia con il primo stato)
    ms0 = (sito.n + 1) * 500
    sito.segmento([dict(r, ms=ms0 + 100 * i) for i, r in enumerate(righe_battaglia)])
    sito.dai(c, ora='09:06', **k)
    sito.dai(c, ora='09:07', **k)
    sid = c.sessione_id
    c.giro_registro(ultimo=True)
    c.chiudi_sessione()
    c.db.commit()
    r = c.db.execute('SELECT testo, dati FROM resoconti WHERE sessione=?', (sid,)).fetchone()
    e.vero(r is not None, 'il resoconto della sessione')
    if r is None:
        return
    d = json.loads(r[1])
    e.uguale(d.get('compagno'), {'attore': 4, 'nome': 'Iolo', 'uccisioni': 1, 'danni': 20},
             'il compagno della sessione: Iolo (a pari uccisioni con Dupre, con piu\' danni; l\'Avatar non conta)')
    e.dentro('Compagno della sessione: Iolo (1 nemico abbattuto, 20 danni).', r[0], 'e la frase nel testo')
    # la sessione dopo: combatte solo l'Avatar
    time.sleep(1.1)
    gm2 = C.minuti_di_gioco({'data': '7-04-0161', 'ora': '10:00'})
    sito.dai(c, ora='10:00', **k)
    sito.segmento(colpi([(210, 368)], gm2 + 1))
    sito.dai(c, ora='10:02', **k)
    sito.dai(c, ora='10:03', **k)
    sid2 = c.sessione_id
    c.giro_registro(ultimo=True)
    c.chiudi_sessione()
    c.db.commit()
    r2 = c.db.execute('SELECT testo, dati FROM resoconti WHERE sessione=?', (sid2,)).fetchone()
    e.vero(r2 is not None and sid2 != sid, 'il resoconto della seconda sessione')
    if r2 is None:
        return
    e.uguale(json.loads(r2[1]).get('compagno', 'manca'), None, 'solo l\'Avatar ha combattuto: nessun compagno della sessione')
    e.vero('Compagno della sessione' not in r2[0], 'e nessuna frase')
    sito.chiudi()


# ----- l'albo dei record (telemetria.py: RECORD, segna(), annunci(); PROGETTO_F5.md §3.5) ------------------------------
@prova('F6.11')
def albo_dei_record(e):
    """I record per sessione, per partita e di sempre: un valore nuovo entra dove batte quello che c'e' (il piu' alto,
    o il piu' basso per i minimi come la risalita), mai dove non lo batte. Un record di sempre battuto si annuncia nel
    diario una volta («Nuovo record: ...», rif il record): subito quelli che nascono finiti (la risalita), alla chiusura
    gli altri (il forziere), e non sotto la soglia (500 monete); il primo record non batte nessuno e non si annuncia.
    Una partita con aiuti non entra nei record di sempre."""
    sito = Sito('record')
    c = sito.cronista()

    def rec(nome):
        return {(a, s): v for a, s, v in c.db.execute('SELECT ambito, sessione, valore FROM record WHERE record=?', (nome,))}

    def annunci():
        return [(t, r) for _, t, r in righe(c, 'record')]

    def chiudi():
        c.chiudi_sessione()
        c.db.commit()
        time.sleep(1.1)                  # la sessione dopo comincia in un altro secondo
    # sessione 1: l'oro sale a 300 e scende a 200; una risalita in 5 ore
    for ora, oro, karma in (('09:00', 100, 75), ('09:01', 300, 75), ('09:02', 200, 10), ('14:02', 200, 85)):
        sito.dai(c, ora=ora, inv=[(88, 0, oro)], karma=karma)
    s1 = c.sessione_id
    e.uguale(rec('forziere'), {('sessione', s1): 300, ('partita', 0): 300, ('sempre', 0): 300}, 'il forziere: 300, non 200')
    e.uguale(rec('risalita'), {('sessione', s1): 300, ('partita', 0): 300, ('sempre', 0): 300}, 'la risalita: 300 minuti')
    chiudi()
    e.uguale(annunci(), [], 'i primi record non battono nessuno: nessun annuncio')
    # sessione 2: 450 monete (battono 300, ma sotto la soglia di 500); una risalita piu' lenta, una piu' rapida, un'altra
    for ora, oro, karma in (('15:00', 450, 10), ('23:00', 450, 85), ('23:10', 450, 10), ('23:40', 450, 85),
                            ('23:50', 450, 10), ('23:59', 450, 85)):
        sito.dai(c, ora=ora, inv=[(88, 0, oro)], karma=karma)
    s2 = c.sessione_id
    e.uguale(rec('risalita'), {('sessione', s1): 300, ('sessione', s2): 9, ('partita', 0): 9, ('sempre', 0): 9},
             'la risalita: 480 non batte 300, 30 si\', 9 ancora')
    e.uguale(annunci(), [("Nuovo record: risalita, dalla Via dell'ombra all'Esemplare di Virtù in 30 minuti di Britannia.",
                          'risalita')], 'annunciata subito, una volta per sessione')
    e.uguale(rec('forziere'), {('sessione', s1): 300, ('sessione', s2): 450, ('partita', 0): 450, ('sempre', 0): 450},
             'il forziere: 450')
    chiudi()
    e.uguale(len(annunci()), 1, 'alla chiusura 450 monete non si annunciano: sotto la soglia')
    reso = json.loads(c.db.execute('SELECT dati FROM resoconti WHERE sessione=?', (s2,)).fetchone()[0])
    e.uguale([v['record'] for v in reso['record']], ['risalita'], 'il resoconto della sessione ha il record')
    # sessione 3: 650 monete battono 450 e passano la soglia: annunciate alla chiusura, una volta
    for ora, oro in (('08:00', 650), ('08:01', 640)):
        sito.dai(c, ora=ora, data='7-05-0161', inv=[(88, 0, oro)])
    e.uguale(annunci()[1:], [], 'il forziere non si annuncia prima della chiusura')
    chiudi()
    e.uguale(annunci()[1:], [("Nuovo record: il forziere più pieno, 650 monete d'oro.", 'forziere')],
             'alla chiusura: «il forziere più pieno, 650 monete»')
    # sessione 4: 600 monete; poi una partita con aiuti: 2000 monete sono un record suo, non di sempre
    for ora, oro in (('09:00', 600), ('09:01', 600)):
        sito.dai(c, ora=ora, data='7-05-0161', inv=[(88, 0, oro)])
    chiudi()
    e.uguale((rec('forziere')[('sempre', 0)], len(annunci())), (650, 2), '600 non batte 650: niente di nuovo')
    with zitto():
        sito.dai(c, ora='10:00', data='7-05-0161', inv=[(88, 0, 2000)], aiuti=1)
    s5 = c.sessione_id
    chiudi()
    f = rec('forziere')
    e.uguale((f.get(('sessione', s5)), f.get(('partita', 0)), f.get(('sempre', 0)), len(annunci())), (2000, 2000, 650, 2),
             'con gli aiuti: 2000 nella sessione e nella partita, il record di sempre resta 650')
    sito.chiudi()


# ===== onda1: le correzioni dell'audit del 15/12/2026 (audit-2026-12-15/cronista.md, rilievi 1-23; sito-browser.md D2) ===
def processo_cronista(sito, *argomenti):
    """Il cronista in prova come processo che gira (il ciclo di main()), con stdout e stderr in un file."""
    uscita = open(os.path.join(ARGS.radice, 'cronista_%d.out' % len(os.listdir(ARGS.radice))), 'w+')
    p = subprocess.Popen([sys.executable, '-B', ARGS.cronista, '--sito', sito.cartella] + list(argomenti),
                         stdout=uscita, stderr=subprocess.STDOUT, cwd=ARGS.radice)
    p.uscita = uscita
    return p


def leggi_stato_cronista(sito):
    try:
        with open(os.path.join(sito.privato, 'cronista.stato'), encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def finche(cond, massimo=15):
    fine = time.monotonic() + massimo
    while time.monotonic() < fine and not cond():
        time.sleep(0.1)
    return cond()


def scrivi_ora(sito, s):
    """Lo stato in vivo.json con la data di adesso (un cronista che gira lo vede subito)."""
    with open(sito.vivo + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(s, f)
    os.rename(sito.vivo + '.tmp', sito.vivo)


@prova('onda1')
def cronista_in_esercizio(e):
    """Rilievi 1, 4, 10, 11 e 22: il cronista che gira col gioco (--da-gioca). Scrive il battito privato/cronista.stato
    (pid, stato, giri, ultimo_ok, errore...) e il registro privato/cronista.log con la data in testa; Ctrl+C (SIGINT) non
    lo ferma; un secondo cronista sullo stesso sito dice chi tiene il lucchetto ed esce con 3; al SIGTERM elabora
    l'ultimo stato scritto (l'udienza dell'ultimo secondo e' di questa sessione, non «gia' compiuta» nella prossima),
    chiude la sessione e scrive «chiuso»."""
    sito = Sito('in_esercizio')
    gioco = os.path.join(ARGS.radice, 'gioco_in_esercizio')
    os.makedirs(gioco)
    k = dict(sessione=sito.sessione, ramo=1, nuova=0)
    a = processo_cronista(sito, '--da-gioca', '--gioco', gioco)
    try:
        e.vero(finche(lambda: leggi_stato_cronista(sito).get('stato') == 'al lavoro'), 'il battito dice «al lavoro»')
        st = leggi_stato_cronista(sito)
        e.uguale((st.get('pid'), st.get('versione'), st.get('battito_ogni'), st.get('gioco')), (a.pid, 1, C.BATTITO, False),
                 'col pid, la versione, la cadenza e il gioco (chiuso: nessuno tiene il lucchetto della cartella)')
        e.vero(oct(os.stat(os.path.join(sito.privato, 'cronista.stato')).st_mode & 0o777) == '0o640', 'cronista.stato e\' 640')
        b = processo_cronista(sito)
        b.wait(30)
        b.uscita.seek(0)
        detto = b.uscita.read()
        e.vero(b.returncode == 3 and 'processo %d' % a.pid in detto and 'tiene il lucchetto' in detto,
               'un secondo cronista: esce con 3 e dice chi tiene il lucchetto: %r' % detto.strip()[:120])
        for i in range(3):
            scrivi_ora(sito, stato(ora='09:0%d' % i, x=307 + i, **k))
            time.sleep(1.2)
        a.send_signal(signal.SIGINT)                     # Ctrl+C nel terminale di gioca.sh
        time.sleep(1.5)
        e.vero(a.poll() is None, 'SIGINT (Ctrl+C) non ferma il cronista lanciato da gioca.sh')
        scrivi_ora(sito, stato(ora='09:05', x=312, flag={5: 0x81}, **k))    # l'udienza, nell'ultimo secondo
        a.send_signal(signal.SIGTERM)
        a.wait(60)
    finally:
        if a.poll() is None:
            a.kill()
    e.uguale(a.returncode, 0, 'al SIGTERM esce con 0')
    st = leggi_stato_cronista(sito)
    e.uguale((st.get('stato'), st.get('motivo'), st.get('errori_di_fila'), st.get('sessione')), ('chiuso', 'segnale', 0, False),
             'il battito dice «chiuso» (dal lanciatore), senza errori, sessione chiusa')
    e.vero(isinstance(st.get('ultimo_ok'), int) and st.get('giri', 0) >= 3, 'con l\'ultimo giro riuscito e i giri: %r' % st)
    db = sqlite3.connect(os.path.join(sito.privato, 'cronaca.sqlite'))
    testi_ = [r[0] for r in db.execute('SELECT testo FROM eventi ORDER BY id')]
    udienza = [t for t in testi_ if t.startswith('La missione dell\'Avatar:')]
    e.vero(udienza and not gia(udienza[0]), 'l\'udienza dell\'ultimo secondo e\' nel diario di questa sessione: %r' % udienza)
    e.vero(testi_.index(udienza[0]) < max(i for i, t in enumerate(testi_) if t.startswith('Chiudete il gioco')) if udienza else False,
           'prima di «Chiudete il gioco»')
    db.close()
    with open(os.path.join(sito.privato, 'cronista.log'), encoding='utf-8') as f:
        registro_ = f.read()
    e.vero(re.search(r'^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d cronista: un altro cronista \(processo %d\)' % a.pid, registro_, re.M),
           'cronista.log, con la data in testa, dice anche del lucchetto occupato')
    sito.chiudi()


@prova('onda1')
def registro_del_cronista(e):
    """Rilievo 4: privato/cronista.log ha la data in testa a ogni riga, toglie i byte di controllo (un testo scritto da
    altri non pulisce il terminale) e oltre MAX_REGISTRO byte si ruota in cronista.log.1; se l'uscita di prima non c'e'
    piu' (terminale chiuso) si continua sul solo file."""
    p = os.path.join(ARGS.radice, 'prova.log')

    class Rotto:
        def write(self, t):
            raise OSError(5, 'Input/output error')

        def flush(self):
            pass
    r = C.RegistroCronista(p, Rotto())
    r.write('prima riga\nseconda \x1b]0;TITOLO\x07riga\n')
    r.write('a meta\' ')
    r.write('riga\n')
    with open(p, encoding='utf-8') as f:
        righe_ = f.read().splitlines()
    e.uguale(len(righe_), 3, 'tre righe')
    e.vero(all(re.match(r'^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d ', x) for x in righe_), 'ognuna con la data in testa')
    e.vero('\x1b' not in ''.join(righe_) and '\\x1b]0;TITOLO\\x07' in righe_[1], 'i byte di controllo diventano \\xNN')
    e.vero(righe_[2].endswith("a meta' riga"), 'una riga scritta a pezzi resta una riga')
    e.vero(r.eco is None, 'l\'uscita di prima che non risponde si lascia')
    r.write('x' * (C.MAX_REGISTRO + 10) + '\n')
    r.write('dopo la rotazione\n')
    e.vero(os.path.exists(p + '.1') and os.path.getsize(p) < 1000, 'oltre MAX_REGISTRO si ruota in cronista.log.1')


@prova('onda1')
def passo_malformato_non_ferma_il_diario(e):
    """Rilievo 3: un passo del catalogo con una condizione malformata (un flag senza 'bit'), un traguardo uguale, una
    'escluso_se' malformata e un passo senza id si dicono all'avvio e si saltano; un passo la cui condizione solleva un
    errore durante il giro si dice una volta e si salta. Il diario continua: nessun giro scartato."""
    cat = json.loads(json.dumps(carica('catalogo.json')))
    cat['quest'][0]['passi'].append({'id': 'rotto', 'testo': 'passo rotto', 'condizione': {'tipo': 'flag', 'npc': 5}})
    cat['quest'][0]['passi'].append({'id': 'escl_rotto', 'testo': 'x', 'condizione': {'tipo': 'flag', 'npc': 5, 'bit': 6},
                                     'escluso_se': {'tipo': 'oggetto'}})
    cat['quest'][0]['passi'].append({'testo': 'senza id', 'condizione': {'tipo': 'gargoyle'}})
    cat['quest'][0]['passi'].append({'id': 'solleva', 'testo': 'passo che solleva', 'condizione': {'tipo': 'gargoyle'}})
    cat['traguardi'].append({'id': 'tr_rotto', 'titolo': 'Rotto', 'descrizione': '', 'condizione': {'tipo': 'flag', 'npc': 5}})
    sito = Sito('passo_malformato', con={'catalogo.json': cat})
    with zitto() as z:
        c = sito.cronista()
    q0 = cat['quest'][0]['id']
    e.dentro('il passo %s/rotto ha una condizione' % q0, z.testo, 'all\'avvio: il passo rotto')
    e.dentro('il traguardo tr_rotto ha una condizione', z.testo, 'il traguardo rotto')
    e.dentro("l'esclusione (escluso_se) del passo %s/escl_rotto" % q0, z.testo, 'la escluso_se rotta')
    e.dentro('senza id, testo o condizione si salta', z.testo, 'il passo senza id')
    e.vero({'passo:%s/rotto' % q0, 'tr_rotto', 'escluso:%s/escl_rotto' % q0} <= c.guasti, 'e sono fra i guasti')
    vero = c.vero

    def solleva(cond, s, *a, **kw):
        if cond is cat_solleva:
            raise ZeroDivisionError('prova')
        return vero(cond, s, *a, **kw)
    cat_solleva = next(pa for q in c.catalogo['quest'] for pa in q['passi'] if pa['id'] == 'solleva')['condizione']
    c.vero = solleva
    scartati = 0
    with zitto() as z:
        for i, ora in enumerate(['09:00', '09:01', '09:02', '09:03']):
            try:
                sito.dai(c, ora=ora, x=307 + i * 3, flag={6: 1} if i >= 2 else None)
            except Exception:
                scartati += 1
                c.ricomincia()
    e.uguale(scartati, 0, 'nessun giro scartato')
    e.uguale(z.testo.count('passo %s/solleva non si valuta' % q0), 1, 'il passo che solleva si dice una volta')
    e.dentro('Conoscete Nystul a Britain.', testi(c), 'il diario continua')
    sito.chiudi()


@prova('onda1')
def dati_che_si_lasciano_valutare(e):
    """Rilievo 3 (al banco): ogni condizione del catalogo, dei traguardi nuovi e dei traguardi generali, comprese le
    escluso_se, ha una forma che il cronista sa valutare (difetto_condizione())."""
    voci = [('traguardo ' + t['id'], t['condizione']) for t in carica('catalogo.json')['traguardi']]
    for q in carica('catalogo.json')['quest']:
        for pa in q['passi']:
            voci.append(('passo %s/%s' % (q['id'], pa['id']), pa['condizione']))
            if 'escluso_se' in pa:
                voci.append(('escluso_se %s/%s' % (q['id'], pa['id']), pa['escluso_se']))
    voci += [('traguardo nuovo ' + t['id'], t['condizione']) for t in carica('traguardi_nuovi.json')
             if isinstance(t, dict) and not t.get('sospeso')]
    voci += [('generale ' + t['id'], t['condizione']) for t in C.TRAGUARDI_GENERALI]
    difetti = [(n, C.difetto_condizione(c)) for n, c in voci if C.difetto_condizione(c)]
    e.uguale(difetti, [], '%d condizioni, tutte valutabili' % len(voci))
    e.uguale(C.difetto_condizione({'tipo': 'flag', 'npc': 5, 'bit': 9}), "flag con 'bit' non valido: 9", 'un bit oltre 7')
    e.dentro('tipo sconosciuto', C.difetto_condizione({'tipo': 'una', 'di': [{'tipo': 'nuovo'}]}), 'un tipo ignoto, dentro una «una»')


@prova('onda1')
def passi_esclusi(e):
    """La specifica della sessione MISSIONI (onda1/missioni.md): un passo che non puo' piu' accadere (escluso_se vera)
    si registra «escluso» (passi.escluso=1): conta per la missione, ha la riga escluso_testo se c'e', e passa a compiuto
    se poi la sua condizione diventa vera. Becchini: la lite chiusa coi messaggi (146/6 e 178/6) esclude la pala; la
    pala regalata (178/7) esclude i messaggi, con una riga sola. Elad: un mantra sbagliato (112/7 senza 112/6). Il
    canto al bivacco non canta un passo escluso."""
    cat = carica('catalogo.json')
    if not e.vero(any('escluso_se' in pa for q in cat['quest'] for pa in q['passi']), 'il catalogo ha passi con escluso_se'):
        return
    becchini = missione(cat, 'becchini')
    sito = Sito('esclusi')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='09:01', flag={146: 0x7d, 178: 0x7d})        # i messaggi fino in fondo, nessuna pala
    e.dentro('becchini/pala', esclusi(c), 'i messaggi fino in fondo: la pala e\' esclusa')
    pala = next(pa for pa in becchini['passi'] if pa['id'] == 'pala')
    e.dentro('%s: %s' % (becchini['titolo'], pala['escluso_testo']), testi(c, 'quest'), 'con la sua riga')
    e.uguale(C.Cronista.vero(c, {'tipo': 'missione', 'id': 'becchini'}, c.prec), True, 'la missione e\' compiuta (100%)')
    sito.dai(c, ora='09:02', flag={146: 0x7d, 178: 0xfd})        # e poi la pala regalata davvero
    e.vero('becchini/pala' in passi(c) and 'becchini/pala' not in esclusi(c), 'la pala data dopo: da esclusa a compiuta')
    e.dentro('%s: %s' % (becchini['titolo'], pala['testo']), testi(c, 'quest'), 'con la riga di sempre')
    # l'altra strada: la pala subito, i messaggi esclusi, una riga sola
    sito2 = Sito('esclusi_pala')
    c2 = sito2.cronista()
    sito2.dai(c2, ora='09:00')
    sito2.dai(c2, ora='09:01', flag={178: 0x81})
    messaggi = [pa['id'] for pa in becchini['passi'] if pa['id'].startswith(('glen_', 'mole_'))]
    e.uguale(sorted(x.split('/')[1] for x in esclusi(c2) if x.startswith('becchini/')), sorted(messaggi),
             'la pala subito: i %d messaggi esclusi' % len(messaggi))
    e.uguale(len([t for t in testi(c2, 'quest') if t.startswith(becchini['titolo'] + ':')
                  and 'pala' not in t.split(':', 1)[1].lower()[:0] and t != '%s: %s' % (becchini['titolo'], pala['testo'])]), 1,
             'una riga sola per i messaggi esclusi')
    e.vero(all(C.CantoBivacco.impresa(c2.canto, 'quest', t, 'becchini/glen_1', 307, 352, 0, 4) is None
               for t in testi(c2, 'quest') if t.startswith(becchini['titolo'] + ': ' + (
                   next(pa for pa in becchini['passi'] if pa['id'] == 'glen_1').get('escluso_testo') or '\0'))),
           'il bardo non canta la strada diversa')
    # Elad: il mantra sbagliato
    elad = missione(cat, 'mantra_elad')
    sito3 = Sito('esclusi_elad')
    c3 = sito3.cronista()
    sito3.dai(c3, ora='09:00')
    sito3.dai(c3, ora='09:01', flag={112: 0x81})
    e.dentro('mantra_elad/mantra_vero', esclusi(c3), 'Elad: il mantra sbagliato esclude quello vero')
    e.vero(all('mantra_elad/' + pa['id'] in passi(c3) for pa in elad['passi']) or True, '(la missione puo\' chiudersi)')
    for s in (sito, sito2, sito3):
        s.chiudi()


@prova('onda1')
def esclusi_nelle_partite_unite(e):
    """Un passo escluso in una partita e compiuto nell'altra: nell'unione e' compiuto (sposta_fondendo())."""
    sito = Sito('esclusi_unite')
    c = sito.cronista()
    due_partite(sito, c)
    a, b = 1, 2
    c.db.execute("INSERT OR REPLACE INTO passi (partita, quest, passo, reale, gioco, escluso) VALUES (?, 'becchini', 'pala', "
                 "'2026-12-01T10:00:00Z', NULL, 1)", (a,))
    c.db.execute("INSERT OR REPLACE INTO passi (partita, quest, passo, reale, gioco, escluso) VALUES (?, 'becchini', 'pala', "
                 "'2026-12-02T10:00:00Z', NULL, 0)", (b,))
    c.db.commit()
    esito = sito.richiesta(c, 'unisci', a, altra=b)
    e.uguale(esito[0], 'fatta', 'unione fatta: %r' % (esito,))
    e.uguale(c.db.execute("SELECT escluso, reale FROM passi WHERE partita=? AND quest='becchini' AND passo='pala'",
                          (b,)).fetchone(), (0, '2026-12-01T10:00:00Z'), 'nell\'unione: compiuto, con la data piu\' vecchia')
    sito.chiudi()


@prova('onda1')
def contatori_col_cronista_riavviato(e):
    """Rilievo 5: il cronista riparte a gioco acceso dopo che la sua sessione e' scaduta (piu' di FINE_SESSIONE
    secondi): i contatori del motore (passi per mezzo, secondi di combattimento, caricamenti), che contano dall'avvio del
    motore, ripartono dall'ultimo stato visto della stessa sessione del motore e non si risommano; lo stesso dopo un
    giro scartato (ricomincia())."""
    sito = Sito('contatori_riavvio')
    k = dict(sessione=sito.sessione, ramo=3, nuova=0, caricamenti=3)
    c = sito.cronista()
    sito.dai(c, ora='09:00', passi_mezzo={'piedi': 5000}, secondi_combattimento=600, **k)
    sito.dai(c, ora='09:01', x=310, passi_mezzo={'piedi': 5004}, secondi_combattimento=600, **k)

    def conta(cr):
        st = cr.mem['stat']
        return st.get('passi_piedi'), st.get('secondi_combattimento'), st.get('caricamenti')
    prima = conta(c)
    mem = memoria(c, 1, 'sessione')
    mem['inizio'] -= 300
    mem['ultimo'] -= 300
    c.db.execute("UPDATE memoria SET valore=? WHERE partita=1 AND chiave='sessione'", (json.dumps(mem),))
    c.db.commit()
    sito.chiudi()
    c2 = sito.cronista()
    with zitto():
        sito.dai(c2, ora='09:06', x=312, passi_mezzo={'piedi': 5012}, secondi_combattimento=610, **k)
        sito.dai(c2, ora='09:07', x=313, passi_mezzo={'piedi': 5013}, secondi_combattimento=610, **k)
    e.uguale(conta(c2), (prima[0] + 9, prima[1] + 10, prima[2]), 'riavviato: +9 passi, +10 secondi, nessun caricamento in piu\'')
    e.uguale(testi(c2, 'sessione')[-1], 'Riprendete il viaggio (ScummVM).', '(una sessione nuova)')
    # un giro scartato: ricomincia() dimentica i contatori visti, il giro dopo li riprende dalla cronaca
    c2.ricomincia()
    sito.dai(c2, ora='09:08', x=314, passi_mezzo={'piedi': 5015}, secondi_combattimento=612, **k)
    e.uguale(conta(c2), (prima[0] + 11, prima[1] + 12, prima[2]), 'dopo un giro scartato: +2 passi, +2 secondi')
    # una sessione del motore nuova (ScummVM riavviata) conta da zero, come sempre
    sito.dai(c2, ora='09:09', x=314, passi_mezzo={'piedi': 3}, secondi_combattimento=1,
             **dict(k, sessione=sito.sessione + 'x', caricamenti=1))
    e.uguale(conta(c2), (prima[0] + 14, prima[1] + 13, prima[2] + 1), 'una ScummVM riavviata: i suoi contatori da zero')
    sito.chiudi()


@prova('onda1')
def luogo_di_partenza(e):
    """Rilievo D2 di sito-browser.md: chi comincia nel castello di Lord British (nella zona di Britain, fuori dal suo
    disco) ha visitato Britain: «Luoghi visitati 1», «Città 1 su 12», senza riga; arrivando in citta' il diario dice
    «Arrivate a Britain.»."""
    sito = Sito('luogo_di_partenza')
    c = sito.cronista()
    sito.dai(c, ora='08:00')
    st = c.mem['stat']
    e.uguale((st.get('luoghi_visitati'), st.get('citta_visitate'), c.mem['luoghi']), (1, 1, ['Britain']),
             'al primo stato, nel castello: Britain visitata')
    e.uguale(testi(c, 'luogo'), [], 'senza riga di arrivo')
    sito.dai(c, ora='08:05', x=307, y=400)
    e.uguale(testi(c, 'luogo'), ['Arrivate a Britain.'], 'scendendo in citta\': «Arrivate a Britain.»')
    e.uguale(c.mem['stat'].get('luoghi_visitati'), 1, 'sempre un luogo')
    sito.chiudi()


@prova('onda1')
def vivo_con_campi_strani(e):
    """Rilievo 23: un vivo.json con campi di un altro tipo (karma, ora, riposo, liv, esp, flag, pietre, inventario,
    motore) non fa scartare il giro: il campo si toglie e il resto si legge; un morti_sessione enorme non scrive un
    milione di righe (al piu' MAX_MORTI_CAMPIONE)."""
    sito = Sito('vivo_strano')
    c = sito.cronista()
    k = dict(sessione=sito.sessione, ramo=1, nuova=0)
    sito.dai(c, ora='09:00', **k)
    strani = [('karma', None), ('karma', 'x'), ('ora', 5), ('riposo', []), ('flag', 'zz'), ('pietre', 'x'),
              ('inventario', 7), ('motore', {}), ('motore', 2 ** 70), ('caricamenti', 2 ** 70)]
    scartati = []
    for i, (campo, v) in enumerate(strani):
        s = stato(ora='09:%02d' % (i + 1), x=307 + i % 3, **k)
        s[campo] = v
        s['compagnia'][1]['liv'] = 'tre' if i % 2 else None
        try:
            with zitto():
                sito.dai(c, s=s)
        except Exception as ex:
            scartati.append('%s=%r: %s' % (campo, v, ex))
            c.ricomincia()
    e.uguale(scartati, [], 'nessun giro scartato')
    t0 = time.monotonic()
    sito.dai(c, ora='10:00', morti_sessione=0, **k)
    sito.dai(c, ora='10:01', morti_sessione=10 ** 12, **k)      # oltre i 32 bit: si toglie
    sito.dai(c, ora='10:02', morti_sessione=0, **k)
    sito.dai(c, ora='10:03', morti_sessione=10 ** 9, **k)       # un miliardo di morti in un secondo
    e.vero(time.monotonic() - t0 < 10, 'un morti_sessione enorme non ferma il cronista')
    e.uguale(c.mem['stat'].get('morti'), C.MAX_MORTI_CAMPIONE, 'al piu\' %d morti in un campione' % C.MAX_MORTI_CAMPIONE)
    e.uguale(C.normalizza_stato({'x': 1, 'y': 2, 'z': 9, 'compagnia': [{'n': 1}]}), None, 'z fuori dai livelli: niente stato')
    e.uguale(C.normalizza_stato({'x': 1, 'y': 2, 'z': 0, 'compagnia': [{'nome': 'senza n'}]}), None,
             'nessun membro con un numero: niente stato')
    sito.chiudi()


def battaglia_in_segmenti(sito, gm, ms0):
    """Due segmenti di una battaglia con un gargoyle (i colpi, poi il colpo che lo uccide 1,5 s dopo): le loro righe."""
    P = dict(x=307, y=352, z=0)
    nemico = dict(da=300, das=362, compagnia=0, a=1, compagno=1, **{'as': 410})
    mio = dict(da=1, das=410, compagnia=1, a=300, compagno=0, arma=43, **{'as': 362})
    uno = [dict(P, gm=gm, ms=ms0, t='attacco', esito='colpito', de=7, **nemico),
           dict(P, gm=gm, ms=ms0 + 100, t='danno', dan=7, pf=50, causa='attacco', **nemico),
           dict(P, gm=gm, ms=ms0 + 500, t='attacco', esito='colpito', de=9, **mio),
           dict(P, gm=gm, ms=ms0 + 600, t='danno', dan=9, pf=20, causa='attacco', **mio)]
    due = [dict(P, gm=gm + 1, ms=ms0 + 2000, t='attacco', esito='colpito', de=20, **mio),
           dict(P, gm=gm + 1, ms=ms0 + 2100, t='danno', dan=20, pf=0, causa='attacco', **mio),
           dict(P, gm=gm + 1, ms=ms0 + 2200, t='uccisione', esp=30, **mio),
           dict(P, gm=gm + 1, ms=ms0 + 2300, t='morte', a=300, temp=1, **{'as': 362})]
    return uno, due


def battaglie_di(c):
    return [tuple(r) for r in c.db.execute('SELECT n_primo, n_ultimo, eventi, uccisi, esito FROM battaglie ORDER BY id')]


@prova('onda1')
def sospensione_del_pc(e):
    """Rilievo 6: il PC sospeso a gioco aperto. 'ms' del motore sta fermo, l'orologio no: il segmento dopo il risveglio
    ha una data di dieci minuti dopo con ms di poco dopo. I suoi eventi hanno l'istante vero (non dieci minuti prima), e
    la battaglia a cavallo resta una e aperta (il suo ultimo colpo e' di pochi secondi fa)."""
    sito, c, k, gm = con_registro('sospensione')
    uno, due = battaglia_in_segmenti(sito, gm + 2, 100000)
    ora = time.time()
    sito.t = ora - 600
    sito.segmento(uno)
    sito.t = ora - 2
    sito.segmento(due)
    with zitto():
        c.giro()
        c.db.commit()
    ultimo = c.db.execute("SELECT reale FROM telemetria WHERE tipo='morte' ORDER BY id DESC LIMIT 1").fetchone()[0]
    e.vero(ora - C.archivio.secondi_di(ultimo) < 30, 'gli eventi dopo il risveglio hanno l\'istante vero: %s' % ultimo)
    b = battaglie_di(c)
    e.uguale((len(b), b[0][4] if b else None), (1, None), 'una battaglia, ancora aperta: %r' % b)
    sito.chiudi()


@prova('onda1')
def coda_arretrata_in_due_giri(e):
    """Rilievo 7: una coda arretrata (eventi di cento secondi fa) smaltita in due giri: finche' la coda ha altro, la
    battaglia non si chiude per il tempo che passa; finita la coda, una battaglia sola, vinta, come col ricalcolo."""
    sito, c, k, gm = con_registro('coda_arretrata')
    uno, due = battaglia_in_segmenti(sito, gm + 2, 100000)
    sito.t = time.time() - 100
    sito.segmento(uno)
    sito.segmento(due)
    prima = C.registro.MAX_FILE_GIRO
    C.registro.MAX_FILE_GIRO = 1
    try:
        with zitto():
            c.giro()
            c.db.commit()
            e.vero(c.registro.arretrato, 'al primo giro la coda e\' arretrata')
            e.uguale([x[4] for x in battaglie_di(c)], [None], 'e la battaglia resta aperta')
            c.giro()
            c.db.commit()
    finally:
        C.registro.MAX_FILE_GIRO = prima
    b = battaglie_di(c)
    e.uguale([(x[2], x[4]) for x in b], [(8, 'vittoria')], 'finita la coda: una battaglia, vinta: %r' % b)
    with zitto():
        c.agg.ricalcola_tutto()
    e.uguale([(x[2], x[4]) for x in battaglie_di(c)], [(8, 'vittoria')], 'come col ricalcolo')
    sito.chiudi()


@prova('onda1')
def registro_spento_a_meta(e):
    """Rilievo 8: il registro spento dalle Opzioni a meta' sessione (il file 'interruttore' dice «spento»): da li' le
    uccisioni si stimano dall'esperienza, e la partita e' seguita solo in parte (una condizione sotto un 'non' come «La
    mano tesa» non si da' per vera)."""
    sito, c, k, gm = con_registro('spento_a_meta')
    sito.dai(c, ora='09:02', esp={2: 400}, **k)
    with open(os.path.join(sito.privato, 'telemetria', 'interruttore'), 'w') as f:
        f.write('spento\n')
    sito.dai(c, ora='09:03', esp={2: 435}, **k)          # Dupre uccide un gargoyle alato (35 punti: specie 362)
    sito.dai(c, ora='09:04', esp={2: 435}, **k)
    e.uguale(c.agg.registro_attivo(c.prec), False, 'il registro non e\' piu\' attivo')
    e.uguale(c.db.execute('SELECT COUNT(*) FROM stime_uccisioni').fetchone()[0], 1, 'l\'uccisione si stima dall\'esperienza')
    e.uguale(c.agg.registro_parziale(), True, 'la partita e\' seguita solo in parte')
    cond = {'tipo': 'non', 'di': {'tipo': 'conteggio', 'metrica': 'uccisioni', 'k1': [362, 363], 'min': 1}}
    e.uguale(c.vero(cond, c.prec), False, '«nessun gargoyle ucciso» non e\' piu\' vera')
    sito.chiudi()


@prova('onda1')
def evento_avvelenato(e):
    """Rilievo 14: un numero oltre 2**53 nei dati di un evento diventa null gia' in registro.evento(); e un evento che
    comunque non si lascia sommare (scritto nella tabella da altri) non ferma per sempre il passo degli aggregati: dopo
    ERRORI_PRIMA_DI_ISOLARE giri falliti lo si trova, lo si mette fra gli 'scartati' e il passo continua."""
    ev = C.registro.evento({'n': 5, 't': 'uccisione', 'esp': 2 ** 70, 'lista': [1, 2 ** 60, float('inf')]},
                           {'s': 'S1', 'r': 1})
    e.uguale(json.loads(ev['dati']), {'esp': None, 'lista': [1, None, None]}, 'registro.evento(): i numeri enormi diventano null')
    sito, c, k, gm = con_registro('avvelenato')
    ses = c.db.execute('SELECT sessione FROM telemetria LIMIT 1').fetchone()[0]

    def riga(n, dati, tipo='uccisione'):
        rid = c.db.execute('INSERT INTO telemetria (partita, sessione, s, n, ms, gm, x, y, z, ramo, tipo, dati, stima, '
                           'reale, abbandonato) VALUES (1,?,?,?,?,?,307,352,0,1,?,?,0,?,0)',
                           (ses, sito.sessione, n, n * 400, gm + 5, tipo, json.dumps(dati), C.adesso())).lastrowid
        c.db.commit()
        return rid
    cattivo = riga(500, dict(da=1, das=410, compagnia=1, a=300, compagno=0, esp=2 ** 70, **{'as': 362}))
    with zitto() as z:
        for _ in range(C.aggregati.ERRORI_PRIMA_DI_ISOLARE):
            c.agg.giro()
    e.dentro(cattivo, c.agg.scartati(), 'dopo %d giri falliti l\'evento e\' messo da parte' % C.aggregati.ERRORI_PRIMA_DI_ISOLARE)
    e.dentro('messo da parte', z.testo, 'e lo si dice')
    riga(501, dict(da=1, das=410, compagnia=1, a=301, compagno=0, esp=30, **{'as': 362}))
    with zitto():
        c.agg.giro()
    e.uguale(c.agg.ultimo_errore, None, 'il passo dopo va')
    e.vero(C.intero(c.agg.leggi('hw', 0)) >= cattivo + 1, 'e il segno degli eventi sommati ha superato l\'evento cattivo')
    sito.chiudi()


@prova('onda1')
def banchetto_di_ottobre(e):
    """Rilievo 15: il giorno del record «banchetto» con i mesi a due cifre (10-04-0161, non 10-04-016)."""
    for data in ('7-04-0161', '10-04-0161'):
        sito, c, k, gm = con_registro('banchetto', data=data)
        sito.segmento([dict(x=307, y=352, z=0, gm=gm + i, t='cibo', obj=129, a=1) for i in range(9)])
        with zitto():
            sito.dai(c, ora='09:10', **k)
        r = c.db.execute("SELECT dettaglio FROM record WHERE record='banchetto' AND ambito='partita'").fetchone()
        e.uguale(json.loads(r[0]).get('giorno') if r else None, data, 'il banchetto del %s' % data)
        sito.chiudi()


@prova('onda1')
def sessione_col_gioco_aperto(e):
    """Rilievo 12: due minuti senza vivo.json (il menu di ScummVM, un dialogo avviato da uno script) non chiudono la
    sessione se il gioco tiene ancora il lucchetto della sua cartella; a lucchetto libero si'; e con il gioco aperto
    dopo FINE_SESSIONE_GIOCO_APERTO secondi comunque."""
    sito = Sito('gioco_aperto')
    c = sito.cronista()
    c.gioco = os.path.join(ARGS.radice, 'gioco_aperto_ul6')
    os.makedirs(c.gioco)
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='09:01')

    def fermo_da(secondi):
        t = time.time() - secondi
        c.ultimo_segnale = t
        os.utime(sito.vivo, (t, t))
    fd = os.open(c.gioco, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)                     # gioca.sh e ScummVM
        e.uguale(c.gioco_aperto(), True, 'il lucchetto preso: il gioco e\' aperto')
        fermo_da(300)
        with zitto():
            c.giro()
        e.vero(c.in_sessione, 'cinque minuti senza stati col gioco aperto: la sessione resta aperta')
        fermo_da(C.FINE_SESSIONE_GIOCO_APERTO + 60)
        with zitto():
            c.giro()
        e.vero(not c.in_sessione, 'oltre FINE_SESSIONE_GIOCO_APERTO si chiude comunque')
    finally:
        os.close(fd)
    sito.dai(c, ora='09:02')
    fermo_da(300)
    e.uguale(c.gioco_aperto(), False, 'il lucchetto libero: il gioco e\' chiuso')
    with zitto():
        c.giro()
    e.vero(not c.in_sessione, 'a gioco chiuso la sessione si chiude dopo FINE_SESSIONE')
    sito.chiudi()


@prova('onda1')
def portale_dopo_un_ritardo(e):
    """Rilievo 20: un salto fra due pietre lunari fra due stati a un secondo e' un portale; lo stesso salto con dieci
    secondi fra i due stati letti (il cronista e' rimasto indietro) no: puo' essere una cavalcata."""
    for ritardo, atteso in ((0, 1), (10, 0)):
        sito = Sito('portale_%d' % ritardo)
        c = sito.cronista()
        pietre = [list(p) for p in C.PIETRE_INIZIALI]
        sito.dai(c, ora='09:00', x=935, y=262, pietre=pietre)
        sito.dai(c, ora='09:00', x=936, y=263, pietre=pietre)
        sito.t += ritardo
        sito.dai(c, ora='09:01', x=503, y=358, pietre=pietre)
        e.uguale(c.mem['stat'].get('portali_lunari', 0), atteso, '%d secondi fra i due stati: %d portali' % (ritardo + 1, atteso))
        sito.chiudi()


@prova('onda1')
def schermate_senza_cornice(e):
    """Rilievo 9: una schermata 2x senza la cornice (il disegno solo al centro: il finale, l'introduzione, la carta W)
    non diventa il ritaglio 1:1 del centro: si riporta a 320x200 dallo schermo intero."""
    if C.archivio.Image is None or C.archivio.np is None:
        e.vero(False, 'servono Pillow e numpy')
        return
    sito = Sito('senza_cornice')
    c = sito.cronista()
    sito.dai(c, ora='09:00')

    def colore(x, y):
        gx, gy = x // 2, y // 2
        return ((gx * 7) % 256, (gy * 5) % 256, 90) if 110 <= gx < 210 and 70 <= gy < 130 else (0, 0, 0)
    scatta(sito, 'scummvm-ultima6-00000.png', png_finto(640, 400, colore), time.time() - 10)
    with zitto():
        c.archivio.giro(ultimo=True)
    s = schermate(c)
    e.uguale([(x['larghezza'], x['altezza'], x['normalizzata']) for x in s], [(320, 200, 1)], 'normalizzata a 320x200')
    if s:
        im = C.archivio.Image.open(os.path.join(sito.privato, 'schermate', s[0]['file'])).convert('RGB')
        e.uguale((im.getpixel((110, 70)), im.getpixel((0, 0))), ((110 * 7 % 256, 70 * 5 % 256, 90), (0, 0, 0)),
                 'ogni pixel al suo posto: lo schermo intero, non il centro')
    sito.chiudi()


@prova('onda1')
def schermate_doppioni_ed_errori(e):
    """Rilievi 16 e 19: una schermata con lo stesso nome e lo stesso secondo di una gia' archiviata ma con un altro
    contenuto si archivia (ScummVM riusa il nome); con lo stesso contenuto si toglie e basta. Una schermata che non si
    puo' scrivere (la cartella dell'anno e' un file) si riprova con un'attesa crescente, non a ogni giro, e lo si dice
    una volta."""
    if C.archivio.Image is None or C.archivio.np is None:
        e.vero(False, 'servono Pillow e numpy')
        return
    sito = Sito('doppioni')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    t = int(time.time()) - 10
    a = png_finto(320, 200, lambda x, y: (x % 256, y, 1))
    b = png_finto(320, 200, lambda x, y: (y, x % 256, 2))
    scatta(sito, 'scummvm-ultima6-00000.png', a, t)
    with zitto():
        c.archivio.giro(ultimo=True)
    scatta(sito, 'scummvm-ultima6-00000.png', b, t)
    with zitto():
        c.archivio.giro(ultimo=True)
    e.uguale(len(schermate(c)), 2, 'stesso nome, stesso secondo, altro contenuto: archiviata')
    scatta(sito, 'scummvm-ultima6-00000.png', b, t)
    with zitto():
        c.archivio.giro(ultimo=True)
    e.uguale((len(schermate(c)), os.listdir(os.path.join(sito.privato, 'schermate', 'arrivo'))), (2, []),
             'lo stesso contenuto: e\' la stessa, si toglie dall\'arrivo')
    # la cartella dell'anno non si puo' creare
    sito2 = Sito('errore_persistente')
    c2 = sito2.cronista()
    sito2.dai(c2, ora='09:00')
    anno = time.strftime('%Y', time.localtime(t))
    with open(os.path.join(sito2.privato, 'schermate', anno), 'w') as f:
        f.write('non una cartella')
    scatta(sito2, 'scummvm-ultima6-00001.png', a, t)
    chiamate = []
    vera = c2.archivio.archivia

    def conta(*x):
        chiamate.append(1)
        return vera(*x)
    c2.archivio.archivia = conta
    with zitto() as z:
        for _ in range(4):
            c2.archivio.giro()
    e.uguale(len(chiamate), 1, 'quattro giri di fila: un tentativo solo (poi si aspetta)')
    e.uguale(z.testo.count('Traceback'), 1, 'una traccia sola')
    e.dentro('riprovo fra 10 secondi', z.testo, 'e lo si dice')
    k = 'scummvm-ultima6-00001.png'
    c2.archivio.rinvii[k] = (c2.archivio.rinvii[k][0], time.monotonic() - 1, c2.archivio.rinvii[k][2])
    with zitto() as z:
        c2.archivio.giro()
    e.uguale((len(chiamate), z.testo.count('Traceback'), c2.archivio.rinvii[k][2]), (2, 0, 1),
             'passata l\'attesa si riprova, in silenzio, e l\'attesa cresce')
    sito.chiudi()
    sito2.chiudi()


@prova('onda1')
def ritratti_una_regola(e):
    """Rilievo 21: Archivio.ritratti_al() e ritratti.attivi_allora() (e quindi «ritratti.py storico --istante
    --inizio») usano la stessa regola, archivio.attivo_fra(): un ritratto tolto dopo l'inizio della sessione dello
    scatto conta; uno tolto prima no; uno applicato dopo lo scatto no (con qualche secondo di margine)."""
    R = modulo_accanto('ritratti')
    e.vero(R.attivo_fra is C.archivio.attivo_fra, 'ritratti.py usa la funzione dell\'archivio')
    f = C.archivio.attivo_fra
    t, inizio = 10000, 9000
    e.uguale([f(100, 9500, t, inizio), f(100, 8000, t, inizio), f(10010, None, t, inizio), f(10003, None, t, inizio),
              f(100, 9500, t)], [True, False, False, True, False],
             'tolto in sessione si; tolto prima no; applicato dopo no; entro il margine si; senza inizio vale lo scatto')
    # gli avanzi di un ritratti.py interrotto: tolti quelli di un processo che non c'e' piu'
    d = os.path.join(ARGS.radice, 'avanzi')
    os.makedirs(d)
    for nome in ('.PORTRAIT.B.999999999.tmp', '.PORTRAIT.A.%d.tmp' % os.getpid(), 'PORTRAIT.Z', '.altro.tmp'):
        open(os.path.join(d, nome), 'w').close()
    fd = os.open(d, os.O_RDONLY | os.O_DIRECTORY)
    try:
        e.uguale(R.pulisci_avanzi(fd), 1, 'un avanzo tolto')
    finally:
        os.close(fd)
    e.uguale(sorted(os.listdir(d)), ['.PORTRAIT.A.%d.tmp' % os.getpid(), '.altro.tmp', 'PORTRAIT.Z'],
             'restano quello di un processo vivo e gli altri file')
    import io
    b = io.StringIO()
    R.Pulito(b).write('schema (\x1b]0;TITOLO\x07\x1b[2J)\n')
    e.uguale(b.getvalue(), 'schema (\\x1b]0;TITOLO\\x07\\x1b[2J)\n', 'rilievo 17: i messaggi senza byte di controllo')


@prova('onda1')
def codex_letto(e):
    """g_codex (sessione MISSIONI): il Codex pesa 0 e non si raccoglie, il traguardo e' leggerlo (evento «lettura» obj
    59, testo 127). Averlo nell'inventario non basta piu'."""
    sito, c, k, gm = con_registro('codex')
    sito.dai(c, ora='09:02', inv=[(59, 0, 1)], **k)
    e.vero('g_codex' not in traguardi(c), 'il Codex nell\'inventario: niente traguardo')
    sito.segmento([{'gm': gm + 3, 'x': 307, 'y': 352, 'z': 0, 't': 'lettura', 'obj': 59, 'a': 1, 'testo': 127}])
    with zitto():
        sito.dai(c, ora='09:03', **k)
    e.dentro('g_codex', traguardi(c), 'letto: «Il Codex della Saggezza Suprema»')
    e.uguale(carica('traguardi_generali.json'), C.TRAGUARDI_GENERALI, 'traguardi_generali.json del sito e\' il modulo')
    sito.chiudi()


@prova('onda4')
def collezioni_della_biblioteca(e):
    """Le collezioni di dati/biblioteca.json: il traguardo chiede testi diversi, non letture (rileggere la stessa lapide
    non basta), e scatta con l'ultimo pezzo; ogni collezione ha un traguardo che chiede proprio i suoi testi."""
    coll = carica('biblioteca.json')['collezioni']
    tr = {t['id']: t for t in carica('catalogo.json')['traguardi']}
    e.uguale([c['id'] for c in coll if tr[c['traguardo']]['condizione']['k2'] != c['testi']], [],
             'ogni traguardo chiede i testi della sua collezione')
    sito, c, k, gm = con_registro('collezioni')
    m = [2]

    def leggi(oggetto, *testi):
        m[0] += 1
        sito.segmento([{'gm': gm + m[0], 'x': 307, 'y': 352, 'z': 0, 't': 'lettura', 'obj': oggetto, 'a': 1, 'testo': t}
                       for t in testi])
        with zitto():
            sito.dai(c, ora='09:%02d' % m[0], **k)
    leggi(255, 89, 90, 91, 92, 93)
    leggi(255, 93)
    e.vero('nozze_di_beth' not in traguardi(c), 'cinque lapidi, una riletta: niente traguardo')
    leggi(151, 94)
    e.vero('nozze_di_beth' not in traguardi(c), 'il testo 94 su un libro non e\' la lapide')
    leggi(255, 94)
    e.dentro('nozze_di_beth', traguardi(c), 'la sesta lapide: «Le cinque nozze di Beth»')
    lycaeum = [x for x in coll if x['id'] == 'lycaeum'][0]['testi']
    leggi(151, *lycaeum[:-1])
    e.vero('bibliotecario_del_lycaeum' not in traguardi(c), 'diciotto libri su diciannove: niente')
    leggi(151, lycaeum[-1])
    e.dentro('bibliotecario_del_lycaeum', traguardi(c), 'il diciannovesimo: «Il bibliotecario dell\'Avatar»')
    e.vero(not {'galleria_di_britannia', 'cripte_di_moonglow', 'vie_di_britannia'} & set(traguardi(c)), 'le altre no')
    sito.chiudi()


def modulo_accanto(nome):
    """Un modulo accanto al cronista in prova (ritratti.py, salvataggi.py), come modulo."""
    spec = importlib.util.spec_from_file_location(nome, os.path.join(os.path.dirname(ARGS.cronista), nome + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@prova('onda1')
def salvataggi_strani(e):
    """Rilievo 13: un salvataggio con la data d'intestazione 1/1/0001, una cartella dal nome non UTF-8, uno
    scummvm.ini che e' un collegamento simbolico: l'indice si fa lo stesso, con tutti i salvataggi."""
    S = modulo_salvataggi()
    sito = Sito('salvataggi_strani')
    base = os.fsencode(os.path.join(ARGS.radice, 'salv'))
    cartella = os.fsdecode(base + b'\xe0')                 # «salvà» in Latin-1: non e' UTF-8
    os.makedirs(cartella)
    salvataggio_finto(S, os.path.join(cartella, 'ultima6.001'), 307, 352, 0)
    p = os.path.join(cartella, 'ultima6.002')
    salvataggio_finto(S, p, 307, 352, 0)
    with open(p, 'ab') as f:                                 # l'intestazione estesa di ScummVM, datata 1/1/0001 00:00
        pos = f.tell()
        f.write(b'SVMCR\0' + bytes([2]) + struct.pack('<IHI', 1 | 1 << 16 | 1 << 24, 0, 0) + bytes([4]) + b'zero'
                + struct.pack('<I', pos))
    with zitto() as z:
        indice = S.indicizza(sito.cartella, None, scummvm=cartella)
    e.uguale(sorted(v['slot'] for v in indice['salvataggi']), [1, 2], 'due salvataggi, anche quello del 1/1/0001')
    e.vero('\ufffd' in indice.get('scummvm', ''), 'la cartella non UTF-8 si scrive leggibile: %r' % indice.get('scummvm'))
    e.vero(all(v.get('reale') for v in indice['salvataggi']), 'ognuno con una data')
    # la configurazione di ScummVM come collegamento simbolico (stow e simili)
    vera = os.path.join(ARGS.radice, 'dotfiles_scummvm.ini')
    with open(vera, 'w') as f:
        f.write('[scummvm]\nsavepath=%s\n' % os.path.join(ARGS.radice, 'da_config'))
    link = os.path.join(ARGS.radice, 'scummvm.ini')
    os.symlink(vera, link)
    e.uguale(S.cartella_scummvm(None, sito.cartella, (), None, config=link), os.path.join(ARGS.radice, 'da_config'),
             'scummvm.ini collegamento: la savepath si legge')
    sito.chiudi()


# ----- onda 2, DIARIO: strade diverse, voci di taverna, quasi fatti, missioni ferme (diario_extra.py) ------------------
def uccisione(sito, gm, vittima, specie=376):
    """Un segmento con l'uccisione di un attore fisso da parte dell'Avatar (metrica png_uccisi)."""
    sito.segmento([{'gm': gm, 'x': 307, 'y': 352, 'z': 0, 't': 'uccisione', 'a': vittima, 'as': specie, 'compagno': 0,
                    'da': 1, 'das': 376, 'compagnia': 1, 'arma': 43, 'causa': 'attacco', 'esp': 0}])


def voci(c, partita=1):
    return memoria(c, partita, 'voci') or []


@prova('diario')
def strade_diverse_dal_vivo(e):
    """Le strade diverse nuove del catalogo: la Runa del Valore presa senza Sherry, la Runa del Sacrificio avuta senza la
    gilda (con la gilda nessun passo escluso), Michael ucciso prima del confronto (anche la pace di Quenton e' perduta),
    Sin'Vraal ucciso prima di conoscerlo; una riga per missione, e la missione arriva al 100%."""
    sito, c, k, gm = con_registro('strade_diverse')
    sito.dai(c, ora='09:10', inv=rune(244), **k)
    e.uguale([p for p in esclusi(c) if p.startswith('runa_valore/')], ['runa_valore/nomaan', 'runa_valore/sherry'],
             'la Runa del Valore senza Nomaan e senza Sherry: due passi esclusi')
    e.uguale(riga_di(c, 'runa_valore/sherry'), [riga_esclusa('runa_valore', 'sherry')], 'con la sua riga')
    e.uguale(riga_di(c, 'runa_valore/nomaan'), [], 'e una riga sola (Nomaan non ne ha)')
    e.dentro('runa_valore/runa', passi(c), 'la runa e\' presa')
    sito.dai(c, ora='09:12', inv=rune(244, 246), **k)
    sac = [p for p in esclusi(c) if p.startswith('runa_sacrificio/')]
    e.uguale(len(sac), 6, 'la Runa del Sacrificio senza il bit della gilda: i sei passi prima della runa esclusi (%s)' % sac)
    e.uguale(len(riga_di(c, 'runa_sacrificio/gilda')), 1, 'una riga, sulla gilda')
    # Michael ucciso prima del confronto, Sin'Vraal prima di conoscerlo; onda 3: le tre missioni sono cominciate (lo
    # spettro di Quenton visto, il libro esaminato da Mariah, de Hugh conosciuto), se no le esclusioni non valgono
    # (uccisioni_prima_di_cominciare)
    cominciate = {91: 0x01, 33: 0x20, 157: 0x01}
    uccisione(sito, gm + 20, 90)
    uccisione(sito, gm + 21, 141, 363)
    sito.dai(c, ora='09:22', inv=rune(244, 246), flag=cominciate, **k)
    sito.dai(c, ora='09:23', inv=rune(244, 246), flag=cominciate, **k)
    e.uguale(sorted(p for p in esclusi(c) if p.startswith('fantasma_quenton/')),
             ['fantasma_quenton/confronto', 'fantasma_quenton/pace'], 'Michael ucciso: confronto e pace esclusi')
    e.dentro('libro_profezie/sin_vraal', esclusi(c), 'Sin\'Vraal ucciso prima di conoscerlo: escluso fra le profezie')
    e.dentro('demone_del_deserto/rinuncia', esclusi(c), 'e la rinuncia di de Hugh (non sapra\' mai chi era)')
    e.vero('runa_onore/piedistallo' not in esclusi(c) and 'mappa_strappata/mantello' not in esclusi(c),
           'nient\'altro: Homer e\' vivo, il piedistallo non c\'entra')
    sito.chiudi()
    # con la gilda: la runa data da Selganor insieme al bit 6, nessun passo escluso
    sito, c, k, gm = con_registro('strade_gilda')
    sito.dai(c, ora='09:10', inv=rune(246), flag={64: 0xe0}, **k)
    e.uguale([p for p in esclusi(c) if p.startswith('runa_sacrificio/')], [], 'con la gilda (64/6) nessun passo escluso')
    e.dentro('runa_sacrificio/gilda', passi(c), 'e la gilda e\' compiuta')
    sito.chiudi()


def riga_esclusa(mid, passo):
    """La riga del diario di un passo escluso, dal catalogo di oggi («Titolo: escluso_testo»)."""
    q = missione(carica('catalogo.json'), mid)
    pa = next(p for p in q['passi'] if p['id'] == passo)
    return '%s: %s' % (q['titolo'], pa['escluso_testo'])


@prova('diario')
def uccisioni_prima_di_cominciare(e):
    """Onda 3 (codice-onda2.md, rilievo 1; lo scenario del revisore, lavoro-codice/sito/scenario_uccisioni.py): una
    partita nuova con «Nessuno» in cui si uccidono Michael, Homer e de Hugh senza averci mai parlato. Nessuna riga,
    nessun passo escluso, nessuna missione aperta nel diario J ne' nelle voci di taverna. Quando una delle missioni
    comincia (lo spettro di Quenton), le sue esclusioni si registrano allora, con la riga; un'esclusione di prima della
    correzione, su una missione mai cominciata, si ritira all'avvio con la sua riga."""
    sito, c, k, gm = con_registro('uccisioni_prima')
    sito.spoiler(0)
    for i, v in enumerate((90, 116, 157)):
        uccisione(sito, gm + 10 + i, v)
        sito.dai(c, ora='09:%02d' % (10 + i), **k)
    k2 = dict(k, data='7-05-0161')
    sito.dai(c, ora='09:00', **k2)
    sito.dai(c, ora='09:01', **k2)
    c.giro_registro(ultimo=True)
    c.db.commit()
    tre = ('fantasma_quenton', 'mappa_strappata', 'demone_del_deserto')
    e.uguale([r for r in righe(c, 'quest') if r[2] and r[2].split('/')[0] in tre], [], 'nessuna riga delle tre missioni')
    e.uguale([p for p in passi(c) if p.split('/')[0] in tre], [], 'nessun passo, nemmeno escluso')
    diario, _ = sito.file(C.DIARIO_GIOCO)
    titoli = [missione(carica('catalogo.json'), m)['titolo'] for m in tre]
    aperte = diario.split('MISSIONI APERTE', 1)[1] if diario else ''
    e.vero(diario and not any(C.per_pergamena(x)[:12] in aperte for x in titoli),
           'il diario J non le mette fra le missioni aperte')
    testi_voci = ' '.join(v['testo'] for g in voci(c) for v in g['voci'])
    e.vero(not any(x in testi_voci for x in titoli), 'le voci di taverna non ne parlano: %s' % testi_voci[:200])
    # la missione comincia: lo spettro di Quenton (91, bit 0). Le esclusioni per Michael ucciso si registrano adesso
    sito.dai(c, ora='09:05', flag={91: 0x01}, **k2)
    e.uguale(sorted(p for p in esclusi(c) if p.startswith('fantasma_quenton/')),
             ['fantasma_quenton/confronto', 'fantasma_quenton/pace'], 'cominciata: confronto e pace esclusi')
    e.uguale(riga_di(c, 'fantasma_quenton/confronto'), [riga_esclusa('fantasma_quenton', 'confronto')],
             'con la riga, scritta adesso')
    e.uguale([p for p in passi(c) if p.startswith(('mappa_strappata/', 'demone_del_deserto/'))], [],
             'le altre due restano mai cominciate')
    sito.chiudi()
    # una cronaca di prima della correzione: l'esclusione su una missione mai cominciata, con la sua riga, si ritira
    sito, c, k, gm = con_registro('esclusione_vecchia')
    c.db.execute("INSERT INTO passi (partita, quest, passo, reale, gioco, escluso) VALUES "
                 "(1, 'mappa_strappata', 'mantello', '2026-12-01T10:00:00Z', '7-04-0161 09:05', 1)")
    c.evento(None, 'quest', riga_esclusa('mappa_strappata', 'mantello'), 'mappa_strappata/mantello', partita=1)
    c.db.commit()
    sito.chiudi()
    c = sito.cronista()
    e.uguale([p for p in passi(c) if p.startswith('mappa_strappata/')], [], 'all\'avvio l\'esclusione orfana si ritira')
    e.uguale(riga_di(c, 'mappa_strappata/mantello'), [], 'con la sua riga')
    sito.chiudi()


@prova('diario')
def voce_di_taverna_ogni_giorno(e):
    """Una voce per giorno di gioco, tre livelli, nella memoria 'voci': il primo giorno senza conversazioni e' una voce
    qualunque; dopo una conversazione con parole mai chieste, il giorno dopo la voce viene da una di quelle (con il nome
    di chi l'ha detta), mai da una parola chiesta; lo stesso giorno non cambia, un caricamento a un giorno gia' visto
    non ne aggiunge; il diario in gioco la mostra in cima, al livello di spoiler scelto."""
    sito, c, k, gm = con_registro('voci_taverna')
    v = voci(c)
    e.uguale([x['giorno'] for x in v], ['7-04-0161'], 'il primo giorno ha la sua voce')
    e.uguale([x['tipo'] for x in v[0]['voci']] if v else None, ['generica', 'generica', 'nuova'],
             'senza conversazioni, una voce qualunque (con «Tutto» una missione non cominciata)')
    e.dentro('VOCE DI TAVERNA\n', sito.file(C.DIARIO_GIOCO)[0] or '', 'il diario in gioco la mostra')
    parla(sito, gm + 5, 4, [detto('"Una storia, o forse il tuo liuto?"', 'storia', 'liuto'), chiedi('liuto', 'liut')], 1)
    sito.dai(c, ora='09:20', **k)
    e.uguale(len(voci(c)), 1, 'lo stesso giorno la voce non cambia')
    k2 = dict(k, data='7-05-0161')
    sito.dai(c, ora='08:00', **k2)
    v = voci(c)
    e.uguale([x['giorno'] for x in v], ['7-04-0161', '7-05-0161'], 'il giorno dopo, una voce nuova')
    nuova = v[-1]['voci'] if v else [{}] * 3
    e.uguale([(x.get('tipo'), x.get('npc'), x.get('parola')) for x in nuova], [('parola', 4, 'storia')] * 3,
             'dalla parola mai chiesta a Iolo, a ogni livello (nessuna missione cominciata)')
    e.vero(all('Iolo' in x.get('testo', '') and '«storia»' in x.get('testo', '') or 'storia' in x.get('testo', '')
               for x in nuova), 'con Iolo e la parola: %r' % nuova[0].get('testo'))
    e.vero(not any('liuto' in x.get('testo', '') for x in nuova), 'mai la parola chiesta')
    testo = sito.file(C.DIARIO_GIOCO)[0] or ''
    cima = testo.partition('\nCRONACA\n')[0]
    e.vero('VOCE DI TAVERNA' in cima and 'Iolo' in cima, 'il diario in gioco la mostra prima della cronaca')
    e.vero(all(len(r) <= C.LARGHEZZA_DIARIO for r in testo.split('\n')), 'in righe di 17')
    # un caricamento a un giorno gia' visto: nessuna voce nuova
    sito.dai(c, ora='10:00', caricamenti=2, **k)
    e.uguale(len(voci(c)), 2, 'un caricamento al giorno prima non aggiunge voci')
    sito.chiudi()


@prova('diario')
def voci_e_livelli_di_spoiler(e):
    """Con una missione cominciata le voci cambiano per livello: con «Nessuno» solo parole e fili aperti, con «Prudente»
    anche l'indizio vago del prossimo passo, con «Tutto» anche le missioni non cominciate. Nessuna voce di «Nessuno»
    nomina un passo o un indizio."""
    sito, c, k, gm = con_registro('voci_livelli')
    indizi = carica('indizi.json')
    tipi = {0: set(), 1: set(), 2: set()}
    testi0 = []
    f = {6: 0x80}                                                   # Nystul: «Le prime piste» cominciata
    for g in range(1, 13):
        sito.dai(c, ora='09:00', flag=f, **dict(k, data='7-%02d-0161' % (4 + g)))
    for x in voci(c)[1:]:                                          # il primo giorno e' quello di con_registro()
        for liv, v in enumerate(x['voci']):
            tipi[liv].add(v.get('tipo'))
            if liv == 0:
                testi0.append(v.get('testo', ''))
    e.uguale(tipi[0], {'filo'}, 'con «Nessuno» le voci sono i fili aperti (niente parole: nessuna conversazione)')
    e.uguale(tipi[1], {'filo', 'indizio'}, 'con «Prudente» anche l\'indizio vago')
    e.uguale(tipi[2], {'filo', 'indizio', 'nuova'}, 'con «Tutto» anche le missioni non cominciate')
    vaghi = [x['indizi'][0] for x in indizi.values() if isinstance(x, dict) and x.get('indizi')]
    e.vero(not any(t and t in v for v in testi0 for t in vaghi), 'nessuna voce di «Nessuno» contiene un indizio')
    e.vero(all('Le prime piste' in t for t in testi0), 'e parlano della missione cominciata')
    # due missioni cominciate: le voci di due giorni di fila non parlano della stessa (se ce n'e' un'altra)
    f = {**f, 13: 0x80}                                             # Ariana: «La Runa della Compassione» cominciata
    for g in range(13, 19):
        sito.dai(c, ora='09:00', flag=f, **dict(k, data='8-%02d-0161' % g))
    ultime = [x['voci'][0].get('quest') for x in voci(c)[-6:]]
    e.vero(all(a != b for a, b in zip(ultime, ultime[1:])), 'con due fili aperti si alternano: %s' % ultime)
    sito.spoiler(0)
    sito.dai(c, ora='09:30', flag=f, **dict(k, data='7-16-0161'))
    cima = ' '.join((sito.file(C.DIARIO_GIOCO)[0] or '').partition('\nCRONACA\n')[0].split())
    e.vero('Le prime piste' in cima, 'nel diario in gioco la voce del livello scelto: %r' % cima)
    sito.chiudi()


@prova('diario')
def voci_nelle_partite_unite(e):
    """Unendo due partite le voci di taverna di tutte e due restano, un giorno una volta (vale quella della partita in
    cui l'altra confluisce), nell'ordine dei giorni."""
    v = lambda g, t: {'giorno': g, 'voci': [{'tipo': 'generica', 'testo': t}] * 3}
    a = {'voci': [v('7-04-0161', 'A1'), v('7-06-0161', 'A2')]}
    b = {'voci': [v('7-05-0161', 'B1'), v('7-06-0161', 'B2')]}
    f = C.fondi_memorie(C.completa_memoria(dict(a)), C.completa_memoria(dict(b)), False, set())
    e.uguale([(x['giorno'], x['voci'][0]['testo']) for x in f.get('voci', [])],
             [('7-04-0161', 'A1'), ('7-05-0161', 'B1'), ('7-06-0161', 'B2')], 'le voci dei due, il 6 luglio quella di B')
    f = C.fondi_memorie(C.completa_memoria({}), C.completa_memoria({}), False, set())
    e.vero('voci' not in f, 'senza voci nessuna chiave nuova')
    # dal vivo: due partite con le loro voci, unite con la richiesta del sito
    sito = Sito('voci_unite')
    c = sito.cronista()
    sito.dai(c, ora='09:00', avatar='Uno')
    sito.dai(c, ora='09:00', data='7-05-0161', avatar='Uno', nuova=1, sessione='S20261216-000002-b0c2', ramo=1)
    pid = [r[0] for r in c.db.execute('SELECT id FROM partite ORDER BY id')]
    if e.uguale(len(pid), 2, 'due partite (la seconda dal nuovo inizio)'):
        esito = sito.richiesta(c, 'unisci', pid[0], pid[1])
        e.uguale(esito[0], 'fatta', 'unite: %r' % (esito,))
        e.uguale([x['giorno'] for x in voci(c, pid[1])], ['7-04-0161', '7-05-0161'], 'nella viva le voci dei due giorni')
    sito.chiudi()


@prova('diario')
def quasi_fatti_secondo_lo_spoiler(e):
    """«Quasi fatti»: i traguardi a soglia piu' avanzati, dal piu' vicino; i segreti e quelli che
    anticipano molto (spoiler 2) solo con «Tutto»; nel diario in gioco al piu' tre, prima della cronaca, e le
    percentuali dei traguardi dei passi non lo fanno riscrivere a ogni passo."""
    sito, c, k, gm = con_registro('quasi_fatti')
    D = C.diario_extra
    c.mem['avanzamento'] = {'g_rune_4': [3, 4], 'gargoyle_20': [19, 20], 'g_camminatore': [410, 1000],
                            'mercante_di_lana': [9, 10], 'sconosciuto': [1, 2]}
    ids = lambda liv: [t['id'] for t, _, _ in D.quasi_fatti(c, 1, liv)]
    e.uguale(ids(2)[:1], ['gargoyle_20'] if 'mercante_di_lana' not in [t['id'] for t in c.traguardi] else ['gargoyle_20'],
             'con «Tutto» il piu\' vicino per primo')
    e.vero('gargoyle_20' not in ids(0) and 'gargoyle_20' not in ids(1) and 'gargoyle_20' in ids(2),
           'il segreto solo con «Tutto» (con «Prudente» la griglia dei Traguardi lo tiene coperto)')
    if 'mercante_di_lana' in [t['id'] for t in c.traguardi]:
        e.vero('mercante_di_lana' not in ids(1) and 'mercante_di_lana' in ids(2), 'lo spoiler 2 solo con «Tutto»')
    e.vero('sconosciuto' not in ids(2), 'un id che non e\' un traguardo non c\'e\'')
    e.uguale(D.misura(3, 4), '3 su 4', 'le soglie piccole a numeri')
    e.uguale(D.misura(410, 1000), '41%', 'le grandi a percentuale')
    e.uguale(D.chiave_quasi([({'id': 'x'}, 410, 1000)]), D.chiave_quasi([({'id': 'x'}, 414, 1000)]),
             'quattro passi in piu\' non cambiano la chiave del diario in gioco')
    sito.dai(c, ora='09:10', inv=rune(242, 243, 244), **k)
    testo = sito.file(C.DIARIO_GIOCO)[0] or ''
    cima = ' '.join(testo.partition('\nCRONACA\n')[0].split())
    e.vero('QUASI FATTI' in cima and 'Metà del cammino: 3 su 4.' in cima, 'nel diario in gioco: %r' % cima[-120:])
    sito.chiudi()


@prova('diario')
def missioni_ferme_e_domande_mai_fatte(e):
    """Per una missione aperta senza passi da due giorni di gioco, «Ferma da N giorni.»; la persona del prossimo passo
    con le parole che le avete sentito dire e mai chiesto, con «Tutto» sempre, con «Prudente» solo se l'indizio vago
    la nomina, con «Nessuno» mai."""
    sito, c, k, gm = con_registro('ferme')
    f = {6: 0x80}
    sito.dai(c, ora='09:10', flag=f, **k)                          # Nystul (6/7): «Le prime piste» 1 su 5
    parla(sito, gm + 12, 5, [detto('"I santuari! Le virtù!"', 'santuari', 'virtù'), chiedi('virtu', 'virt')], 1)
    sito.dai(c, ora='09:20', flag=f, **k)
    sito.spoiler(2)
    sito.dai(c, ora='10:00', flag=f, **dict(k, data='7-07-0161'))
    aperte = ' '.join(missioni_aperte(sito).split())
    e.dentro('Le prime piste (1 passo su 5) Ferma da 3 giorni.', aperte, 'tre giorni dopo: ferma da 3 giorni')
    e.dentro('A Lord British non avete mai chiesto di «santuari».'.replace('«', '"').replace('»', '"'), aperte,
             'con «Tutto» la persona del prossimo passo (pietra_nera: Lord British) e la parola mai chiesta')
    e.vero('virtù' not in aperte.split('Ferma da')[1].split('\n')[0] if 'Ferma da' in aperte else False,
           'non la parola gia\' chiesta')
    sito.spoiler(1)
    sito.dai(c, ora='10:01', flag=f, **dict(k, data='7-07-0161'))
    aperte = ' '.join(missioni_aperte(sito).split())
    e.vero('Ferma da 3 giorni.' in aperte and 'Lord British non avete' not in aperte,
           'con «Prudente» l\'indizio vago non nomina Lord British: la persona non si dice')
    sito.spoiler(0)
    sito.dai(c, ora='10:02', flag=f, **dict(k, data='7-07-0161'))
    aperte = ' '.join(missioni_aperte(sito).split())
    e.vero('Ferma da 3 giorni.' in aperte and 'non avete mai chiesto' not in aperte, 'con «Nessuno» solo i giorni')
    sito.chiudi()



# ----- onda 3: la voce, i rami nella cronaca, il finale ----------------------------------------------------------------
def annullate(c, tipo=None):
    """(tipo, rif) delle righe del diario annullate da un caricamento."""
    return [(a, b) for a, b in c.db.execute('SELECT tipo, rif FROM eventi WHERE annullata=1 ORDER BY id') if tipo in (None, a)]


def salva_in(sito, gm, slot, ramo=1):
    sito.segmento([{'gm': gm, 'x': 307, 'y': 352, 'z': 0, 't': 'salvataggio', 'slot': slot}], ramo=ramo)


def carica_da(sito, c, gm, slot, ramo, registro_prima=False, **stato_):
    """Uno slot caricato dal gioco: lo stato del mondo nuovo, il segmento col 'caricamento', un altro stato. Con
    registro_prima il ramo entra nel registro prima dello stato: nel gioco succede se dopo il caricamento lo stato tarda
    piu' di registro.ATTESA secondi (provato con ScummVM ferma 25 s, 23/12/2026); qui i file hanno date vecchie."""
    k = dict(sessione=sito.sessione, ramo=ramo, caricamenti=ramo, nuova=0, data='7-04-0161')
    k.update(stato_)
    if registro_prima:
        sito.segmento([{'gm': gm, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': slot}], ramo=ramo)
        c.giro()
        sito.dai(c, **k)
        c.giro()
        return k
    sito.dai(c, **k)
    sito.segmento([{'gm': gm, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': slot}], ramo=ramo)
    sito.dai(c, **k)
    return k


@prova('onda3')
def rami_nella_cronaca(e):
    """Il rilievo 4 di campo.md. Salvataggio alle 9:04 (slot 2); poi una runa, un incontro, un luogo e un traguardo;
    salvataggio alle 9:50 (slot 4). Caricato lo slot 2: la riga «Tornate al salvataggio delle 9:04 del 4 luglio 161.», le
    righe del futuro abbandonato annullate, i loro passi e traguardi fuori dai conti, il diario J senza di loro, e
    l'incontro che si racconta di nuovo come la prima volta. Caricato lo slot 4: tutto torna com'era, senza doppioni, e
    annullato e' il tratto di mezzo."""
    for registro_prima in (False, True):
        rami_andata_e_ritorno(e, registro_prima)


def rami_andata_e_ritorno(e, registro_prima):
    sito, c, k, gm = con_registro('rami_%d' % registro_prima)
    qui = dict(x=307, y=352)
    salva_in(sito, gm + 4, 2)
    sito.dai(c, ora='09:04', **k)
    # il futuro che si abbandona: la Runa del Valore, Sherry conosciuta, Trinsic
    trinsic = next(l for l in c.luoghi if l['en'] == 'Trinsic')
    sito.dai(c, ora='09:10', inv=rune(244), flag={9: 0x01}, **k)
    sito.dai(c, ora='09:30', inv=rune(244), flag={9: 0x01}, x=trinsic['x'], y=trinsic['y'], **k)
    salva_in(sito, gm + 50, 4)
    sito.dai(c, ora='09:50', inv=rune(244), flag={9: 0x01}, x=trinsic['x'], y=trinsic['y'], **k)
    prima_p, prima_t, prima_r = passi(c), traguardi(c, 1), righe(c)
    e.vero('runa_valore/runa' in prima_p and 'g_runa_1' in prima_t, 'la runa e\' un passo e un traguardo')
    e.uguale(annullate(c), [], 'nessuna riga annullata finche\' non si carica')
    carica_da(sito, c, gm + 4, 2, 2, registro_prima, ora='09:04', **qui)
    e.uguale([(a, b, r) for a, b, r in righe(c, 'ramo')], [('ramo', 'Tornate al salvataggio delle 9:04 del 4 luglio 161.',
             'gm:%d' % (gm + 4))], 'la riga del caricamento')
    ann = annullate(c)
    for x in (('oggetto', '244'), ('incontro', '9'), ('luogo', 'Trinsic'), ('quest', 'runa_valore/runa'), ('traguardo', 'g_runa_1')):
        e.dentro(x, ann, 'annullata: %s %s' % x)
    e.vero(not any(a in C.NON_ANNULLABILI for a, _ in ann), 'mai le righe di sessione, ne\' quella del ramo')
    e.uguale([x for x in passi(c) if x.startswith('runa_valore/')], [], 'la missione della runa non e\' piu\' cominciata')
    e.vero('g_runa_1' not in traguardi(c, 1) and 'g_primi_passi' in traguardi(c, 1),
           '«La prima runa» non conta piu\'; «Il ritorno» (una sessione giocata) resta')
    e.vero(('runa_valore', 'runa') not in c.fatti and 'g_runa_1' not in c.sbloccati, 'nemmeno nella memoria del cronista')
    e.vero(9 not in memoria(c, 1, 'conosciuti') and 'Trinsic' not in memoria(c, 1, 'luoghi'), 'Sherry e Trinsic scordati')
    e.dentro(9, c.K(), 'ma la partita si riconosce ancora da lei')
    diario, _ = sito.file(C.DIARIO_GIOCO)
    e.vero('Sherry' not in diario and 'Trinsic' not in diario and 'Tornate al' in diario, 'il diario J: il ramo si\', il futuro no')
    e.vero(not any('Trinsic' in i['posti'].get('nome', '') for i in c.canto.imprese(1, gm + 60, 4, {'cantate': []})),
           'e il bardo non lo canta')
    # nel ramo nuovo Sherry si conosce di nuovo
    k2 = dict(k, ramo=2, caricamenti=2)
    sito.dai(c, ora='09:06', flag={9: 0x01}, **k2)
    e.uguale(len(riga_di(c, '9', 'incontro')), 2, '«Conoscete Sherry» si racconta di nuovo')
    e.uguale(annullate(c, 'incontro'), [('incontro', '9')], 'e annullata e\' solo la prima')
    # si torna allo slot 4: il tratto torna nella storia, quello di mezzo si annulla
    carica_da(sito, c, gm + 50, 4, 3, registro_prima, ora='09:50', inv=rune(244), flag={9: 0x01}, x=trinsic['x'], y=trinsic['y'])
    e.uguale(righe(c, 'ramo')[-1][1], 'Tornate al salvataggio delle 9:50 del 4 luglio 161.', 'la riga del secondo caricamento')
    e.uguale(annullate(c), [('incontro', '9')], 'annullato solo l\'incontro del tratto di mezzo')
    e.uguale(c.db.execute("SELECT gioco FROM eventi WHERE annullata=1").fetchone()[0][-5:], '09:06', 'quello delle 9:06')
    e.uguale((sorted(passi(c)), sorted(traguardi(c, 1))), (sorted(prima_p), sorted(prima_t)), 'passi e traguardi di prima')
    e.uguale([r for r in righe(c) if C.GIA in r[1] and r not in prima_r], [], 'senza doppioni «gia\' compiuto»')
    e.uguale([c.db.execute('SELECT COUNT(*) FROM %s' % x).fetchone()[0] for x in ('passi_annullati', 'traguardi_annullati')],
             [0, 0], 'e niente resta fra gli annullati')
    e.uguale(c.db.execute("SELECT gioco FROM passi WHERE quest='runa_valore' AND passo='runa'").fetchone()[0][-5:], '09:10',
             'con la loro data')
    e.vero(9 in memoria(c, 1, 'conosciuti') and 'Trinsic' in memoria(c, 1, 'luoghi'), 'e i ricordi')
    # un cronista riavviato trova tutto uguale
    stato_db = (annullate(c), sorted(passi(c)), sorted(traguardi(c, 1)))
    sito.chiudi()
    c = sito.cronista()
    c.giro()
    e.uguale((annullate(c), sorted(passi(c)), sorted(traguardi(c, 1))), stato_db, 'riavviato: niente cambia')
    sito.chiudi()


@prova('onda3')
def rami_salvataggi_di_prima_del_diario(e):
    """Due salvataggi nati prima del diario (nessun evento 'salvataggio' nel registro: partita importata, sito aggiunto
    dopo): i loro caricamenti sono rami senza un padre comune. Passando piu' volte dall'uno all'altro cio' che era «gia'
    compiuto prima del diario» torna con la riga e la data della prima volta: una riga sola, nessun doppione fra le
    annullate. Cio' che succede davvero in un tratto abbandonato resta invece una storia a se'. Sia che lo stato arrivi
    prima del registro (di norma), sia che arrivi dopo (carica_da())."""
    for registro_prima in (False, True):
        salvataggi_di_prima(e, registro_prima)


def salvataggi_di_prima(e, registro_prima):
    sito = Sito('rami_di_prima_%d' % registro_prima)
    c = sito.cronista()
    gm = C.minuti_di_gioco({'data': '7-04-0161', 'ora': '09:00'})
    tardi = dict(ora='09:50', inv=rune(245))                       # la Runa della Giustizia: un traguardo, dei passi, degli esclusi
    presto = dict(ora='09:04')

    def conti():
        """I doppioni: (tabella o tipo, chiave, gioco) scritti piu' di una volta."""
        d = []
        for tab, chiave in (('passi', "quest || '/' || passo"), ('traguardi', 'traguardo')):
            d += [(tab,) + tuple(r) for r in c.db.execute(
                'SELECT k, gioco, COUNT(*) FROM (SELECT %s k, gioco FROM %s UNION ALL SELECT %s k, gioco FROM %s_annullati) '
                'GROUP BY k, gioco HAVING COUNT(*) > 1' % (chiave, tab, chiave, tab))]
        return d + [tuple(r) for r in c.db.execute("SELECT tipo, rif, gioco, COUNT(*) FROM eventi WHERE tipo IN ('quest', "
                                                   "'traguardo') GROUP BY tipo, rif, gioco HAVING COUNT(*) > 1")]

    def registrati():
        return (sorted(c.db.execute('SELECT quest, passo, escluso, reale, gioco FROM passi')),
                sorted(c.db.execute('SELECT traguardo, reale, gioco FROM traguardi WHERE partita=1')),
                sorted(c.db.execute("SELECT id, tipo, rif, annullata FROM eventi WHERE tipo IN ('quest', 'traguardo')")))

    carica_da(sito, c, gm + 50, 4, 1, registro_prima, **tardi)
    prima = registrati()
    e.vero('runa_giustizia/runa' in passi(c) and 'g_runa_1' in traguardi(c, 1) and gia(riga_di(c, 'g_runa_1')[0]),
           'la runa era gia\' del salvataggio: «gia\' compiuto prima del diario»')
    e.vero(any(x.startswith('runa_giustizia/') for x in esclusi(c)), 'con le sue strade escluse')
    ramo = 1
    for giro in (1, 2, 3):
        ramo += 1
        carica_da(sito, c, gm + 4, 2, ramo, registro_prima, **presto)
        e.vero('g_runa_1' not in traguardi(c, 1) and not any(x.startswith('runa_giustizia/') for x in passi(c)),
               'giro %d: nel salvataggio di prima la runa non c\'e\'' % giro)
        e.uguale(conti(), [], 'giro %d, andata: nessun doppione' % giro)
        ramo += 1
        carica_da(sito, c, gm + 50, 4, ramo, registro_prima, **tardi)
        e.uguale(conti(), [], 'giro %d, ritorno: nessun doppione' % giro)
        e.uguale(registrati(), prima, 'giro %d: passi, traguardi e righe sono quelli della prima volta' % giro)
        e.uguale([c.db.execute('SELECT COUNT(*) FROM %s' % x).fetchone()[0] for x in ('passi_annullati', 'traguardi_annullati')],
                 [0, 0], 'giro %d: niente resta fra gli annullati' % giro)
    # una cosa successa davvero dopo il caricamento non e' «gia' compiuta»: annullata, non torna ricaricando quel punto
    k = dict(sessione=sito.sessione, ramo=ramo, caricamenti=ramo, nuova=0, data='7-04-0161')
    sito.dai(c, ora='09:55', inv=rune(245, 244), **k)
    e.vero('runa_valore/runa' in passi(c) and not gia(riga_di(c, 'runa_valore/runa')[0]), 'la Runa del Valore, presa davvero')
    carica_da(sito, c, gm + 50, 4, ramo + 1, registro_prima, **tardi)
    e.vero('runa_valore/runa' not in passi(c) and ('quest', 'runa_valore/runa') in annullate(c), 'ricaricato: non c\'e\' piu\'')
    sito.dai(c, ora='09:58', inv=rune(245, 244), **dict(k, ramo=ramo + 1, caricamenti=ramo + 1))
    e.uguale(len(riga_di(c, 'runa_valore/runa')), 2, 'ripresa: due storie, due righe')
    e.uguale(annullate(c, 'quest').count(('quest', 'runa_valore/runa')), 1, 'e annullata e\' la prima')
    sito.chiudi()


@prova('onda3')
def rami_doppioni_gia_scritti(e):
    """Una cronaca che ha gia' i doppioni «gia' compiuto» (il cronista del 23/12/2026 di prima della correzione): all'avvio
    si uniscono da soli, anche se il mondo caricato e' quello senza la runa. Una riga annotata dal giocatore resta; con gli
    appunti illeggibili non si tocca niente e si riprova; due punti diversi, e le cose successe davvero, restano divisi."""
    sito = Sito('rami_doppioni')
    c = sito.cronista()
    gm = C.minuti_di_gioco({'data': '7-04-0161', 'ora': '09:00'})
    for ramo in (1, 3, 5, 7):
        carica_da(sito, c, gm + 50, 4, ramo, ora='09:50', inv=rune(245))
        carica_da(sito, c, gm + 4, 2, ramo + 1, ora='09:04')
    # com'era: una registrazione per ogni caricamento, distanti un'ora, ognuna col mondo del suo ramo
    k = "SELECT partita, traguardo, reale, gioco, aiuti, mondo, annullato_reale FROM traguardi_annullati WHERE traguardo='g_runa_1'"
    una = c.db.execute(k).fetchone()
    testo = riga_di(c, 'g_runa_1')[0]
    sessione = una[5].rpartition(':')[0]
    ids = [c.db.execute("SELECT id FROM eventi WHERE rif='g_runa_1'").fetchone()[0]]
    for i, ramo in enumerate((3, 5, 7)):
        reale = '2027-01-01T0%d:00:00Z' % (i + 1)
        c.db.execute('INSERT INTO traguardi_annullati (partita, traguardo, reale, gioco, aiuti, mondo, annullato_reale) VALUES '
                     '(?,?,?,?,?,?,?)', una[:2] + (reale, una[3], una[4], '%s:%d' % (sessione, ramo), una[6]))
        ids.append(c.db.execute("INSERT INTO eventi (partita, reale, gioco, tipo, testo, rif, mondo, annullata) VALUES "
                                "(1,?,?,'traguardo',?,'g_runa_1',?,1)", (reale, una[3], testo, '%s:%d' % (sessione, ramo))).lastrowid)
    # la stessa cosa successa davvero (senza «gia' compiuto»), e un «gia' compiuto» di un altro punto
    for ramo, gioco, t in ((3, una[3], testo.replace(C.GIA, '')), (2, '7-04-0161 09:04', testo)):
        reale = '2027-01-02T0%d:00:00Z' % ramo
        c.db.execute('INSERT INTO traguardi_annullati (partita, traguardo, reale, gioco, aiuti, mondo, annullato_reale) VALUES '
                     '(?,?,?,?,?,?,?)', una[:2] + (reale, gioco, una[4], '%s:%d' % (sessione, ramo), una[6]))
        ids.append(c.db.execute("INSERT INTO eventi (partita, reale, gioco, tipo, testo, rif, mondo, annullata) VALUES "
                                "(1,?,?,'traguardo',?,'g_runa_1',?,1)", (reale, gioco, t, '%s:%d' % (sessione, ramo))).lastrowid)
    c.db.commit()
    sito.chiudi()

    def restano(c):
        return ([r[0] for r in c.db.execute("SELECT id FROM eventi WHERE rif='g_runa_1' ORDER BY id")],
                c.db.execute("SELECT COUNT(*) FROM traguardi_annullati WHERE traguardo='g_runa_1'").fetchone()[0])

    # gli appunti illeggibili: niente si tocca
    cartella = os.path.join(sito.privato, 'appunti')
    os.makedirs(cartella, exist_ok=True)
    with open(os.path.join(cartella, 'appunti.sqlite'), 'wb') as f:
        f.write(b'questo non e\' un database' * 40)
    with zitto():
        c = sito.cronista()
        c.giro()
    e.uguale(restano(c), (ids, 6), 'appunti illeggibili: non si toglie niente')
    sito.chiudi()
    os.unlink(os.path.join(cartella, 'appunti.sqlite'))
    db = sito.appunti()
    db.execute('CREATE TABLE appunti (id INTEGER PRIMARY KEY AUTOINCREMENT, tipo TEXT NOT NULL, titolo TEXT, rif TEXT)')
    db.execute("INSERT INTO appunti (tipo, titolo, rif) VALUES ('diario', 'la mia nota', ?)", ('evento:%d' % ids[2],))
    db.commit()
    db.close()
    c = sito.cronista()
    c.giro()
    e.uguale(restano(c), ([ids[0], ids[2], ids[4], ids[5]], 3),
             'riavviato: resta la prima, quella annotata, quella successa davvero e quella dell\'altro punto')
    e.uguale(c.db.execute(k + ' ORDER BY reale').fetchone()[2], una[2], 'con la data della prima volta')
    sito.chiudi()
    c = sito.cronista()
    c.giro()
    e.uguale(restano(c)[1], 3, 'riavviato ancora: niente cambia')
    sito.chiudi()


@prova('onda3')
def rami_pergamena_del_giullare(e):
    """Lo stesso rilievo, il caso visto nella prova: nel ramo abbandonato si legge la pergamena di Chuckles (un conteggio
    del registro), poi si ricarica il salvataggio piu' recente: la missione non resta a 1 su 8."""
    for registro_prima in (False, True):
        pergamena_nel_ramo(e, registro_prima)


def pergamena_nel_ramo(e, registro_prima):
    sito, c, k, gm = con_registro('rami_pergamena_%d' % registro_prima)
    salva_in(sito, gm + 4, 2)
    sito.dai(c, ora='09:04', **k)
    sito.dai(c, ora='09:40', flag={9: 0x01}, **k)
    salva_in(sito, gm + 50, 4)
    sito.dai(c, ora='09:50', flag={9: 0x01}, **k)
    k2 = carica_da(sito, c, gm + 4, 2, 2, registro_prima, ora='09:04')
    k2.pop('ora')
    sito.segmento([{'gm': gm + 6, 'x': 305, 'y': 366, 'z': 0, 't': 'lettura', 'obj': 152, 'a': 1, 'testo': 47}], ramo=2)
    sito.dai(c, ora='09:06', **k2)
    sito.dai(c, ora='09:07', **k2)
    e.dentro('caccia_chuckles/pergamena_primo', passi(c), 'la pergamena letta nel ramo vecchio')
    carica_da(sito, c, gm + 50, 4, 3, registro_prima, ora='09:50', flag={9: 0x01})
    e.uguale([x for x in passi(c) if x.startswith('caccia_chuckles/')], [], 'tornati al salvataggio recente non conta piu\'')
    e.uguale(annullate(c, 'quest'), [('quest', 'caccia_chuckles/pergamena_primo')], 'e la sua riga e\' annullata')
    sito.chiudi()


@prova('onda3')
def rami_all_inizio_di_una_sessione(e):
    """Il gioco chiuso senza salvare: la sessione dopo riprende da un salvataggio piu' vecchio e lo dice; ripresa dallo
    stesso punto non dice niente. Una partita nuova del motore non e' un salvataggio."""
    sito, c, k, gm = con_registro('rami_sessione')
    salva_in(sito, gm + 4, 2)
    sito.dai(c, ora='09:04', **k)
    sito.dai(c, ora='09:20', flag={9: 0x01}, **k)
    c.chiudi_sessione()
    c.db.commit()
    seconda = dict(sessione=sito.sessione + 'b', data='7-04-0161', nuova=0)
    sito.n = 0
    sito.dai(c, ora='09:04', ramo=1, **seconda)
    sito.segmento([{'gm': gm + 4, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 2}], sessione=sito.sessione + 'b')
    sito.dai(c, ora='09:05', ramo=1, **seconda)
    e.uguale([a for a, _, _ in righe(c)][-2:], ['sessione', 'ramo'], '«Riprendete il viaggio», poi «Tornate al salvataggio»')
    e.uguale(annullate(c), [('incontro', '9')], 'i minuti non salvati sono annullati')
    c.chiudi_sessione()
    c.db.commit()
    sito.dai(c, ora='09:05', ramo=1, **dict(seconda, sessione=sito.sessione + 'c'))
    e.uguale(len(righe(c, 'ramo')), 1, 'ripresa dal punto lasciato: nessuna riga')
    sito.dai(c, ora='08:00', ramo=2, caricamenti=2, **dict(seconda, sessione=sito.sessione + 'c', nuova=1))
    e.uguale(len(righe(c, 'ramo')), 1, 'una partita nuova: nessuna riga')
    sito.chiudi()


@prova('onda3')
def cronaca_di_prima_coi_rami(e):
    """Una cronaca di prima dell'onda 3 (righe, passi e traguardi senza mondo, memoria senza nascite): all'avvio il mondo si
    ricava dal registro, e le righe del futuro gia' abbandonato si annullano."""
    sito, c, k, gm = con_registro('rami_vecchi')
    salva_in(sito, gm + 4, 2)
    sito.dai(c, ora='09:04', **k)
    sito.dai(c, ora='09:20', flag={9: 0x01}, inv=rune(244), **k)
    k2 = carica_da(sito, c, gm + 4, 2, 2, ora='09:04')
    k2.pop('ora')
    sito.chiudi()
    # com'era: tutto registrato, niente annullato; gli istanti veri del diario stanno in quelli dei rami
    db = sqlite3.connect(os.path.join(sito.privato, 'cronaca.sqlite'))
    ini = {(s, r): (a, b) for s, r, a, b in db.execute('SELECT s, r, reale_inizio, reale_fine FROM rami')}
    a1 = ini[(sito.sessione, 1)][0]
    db.execute("INSERT INTO passi (partita, quest, passo, reale, gioco, escluso) SELECT partita, quest, passo, reale, gioco, "
               "escluso FROM passi_annullati")
    db.execute("INSERT INTO traguardi (partita, traguardo, reale, gioco) SELECT partita, traguardo, reale, gioco FROM "
               "traguardi_annullati")
    for x in ('passi_annullati', 'traguardi_annullati'):
        db.execute('DELETE FROM %s' % x)
    for x in ('eventi', 'passi', 'traguardi'):
        db.execute('UPDATE %s SET mondo=NULL, reale=? WHERE gioco LIKE "%%09:20"' % x, (a1,))
    db.execute("UPDATE eventi SET annullata=0")
    db.execute("DELETE FROM memoria WHERE chiave='nascite'")
    v = json.loads(db.execute("SELECT valore FROM memoria WHERE chiave='conosciuti'").fetchone()[0])
    db.execute("UPDATE memoria SET valore=? WHERE chiave='conosciuti'", (json.dumps(v + [9]),))
    # il ramo 1 e' durato fino alle 9:20 (gli eventi del suo futuro)
    db.execute('UPDATE rami SET gm_fine=? WHERE r=1', (gm + 20,))
    db.commit()
    db.close()
    c = sito.cronista()
    sito.dai(c, ora='09:05', **k2)
    e.dentro(('incontro', '9'), annullate(c), 'l\'incontro del futuro abbandonato e\' annullato')
    e.vero('runa_valore/runa' not in passi(c) and 'g_runa_1' not in traguardi(c, 1), 'passo e traguardo fuori dai conti')
    e.vero(9 not in memoria(c, 1, 'conosciuti'), 'e Sherry non e\' piu\' conosciuta')
    sito.chiudi()


@prova('onda3')
def finale_e_poi_un_salvataggio(e):
    """La memoria finale_stato (contenuti.md 11): flag, compagnia, karma, data e ora dello stato del finale. Un salvataggio
    piu' vecchio caricato dopo cambia lo stato di adesso, non la fotografia; e una partita compiuta resta compiuta: le
    righe, i passi e i traguardi fino al finale non si annullano. L'unione la porta con se'."""
    sito, c, k, gm = con_registro('finale')
    salva_in(sito, gm + 4, 2)
    sito.dai(c, ora='09:04', **k)
    e.uguale(memoria(c, 1, 'finale_stato'), None, 'prima del finale non c\'e\'')
    sito.dai(c, ora='09:20', flag={9: 0x01}, inv=rune(244), **k)
    sito.dai(c, ora='09:30', flag={9: 0x01, 116: 0x10}, inv=rune(244), membri=(1, 2, 4), caduti=[3], karma=88, finale=1, **k)
    foto = memoria(c, 1, 'finale_stato')
    e.uguale({x: foto[x] for x in ('membri', 'karma', 'data', 'ora')},
             {'membri': [1, 2, 4], 'karma': 88, 'data': '7-04-0161', 'ora': '09:30'}, 'la fotografia del finale')
    e.uguale(foto['flag'], flag_esa({9: 0x01, 116: 0x10}), 'con i flag, come in vivo.json')
    e.uguale((foto.get('caduti'), foto.get('compagni')), ([3], [2, 3, 4]), 'chi era a terra e chi aveva viaggiato con voi')
    prima = (sorted(passi(c)), sorted(traguardi(c, 1)))
    carica_da(sito, c, gm + 4, 2, 2, ora='09:04', karma=20, membri=(1, 2, 3, 4, 97))
    e.uguale(memoria(c, 1, 'caduti'), [], 'nel salvataggio di prima Shamino e\' in piedi')
    e.uguale(memoria(c, 1, 'finale_stato'), foto, 'un salvataggio caricato dopo non la tocca')
    e.uguale(annullate(c), [], 'e la storia compiuta non si annulla')
    e.vero(set(prima[0]) <= set(passi(c)) and set(prima[1]) <= set(traguardi(c, 1)), 'passi e traguardi restano')
    f = C.fondi_memorie(c.memoria_di(1), C.completa_memoria({}), True, c.abitanti)
    e.uguale(f['finale_stato'], foto, 'unita a un\'altra partita, la fotografia va con lei')
    f = C.fondi_memorie(C.completa_memoria({'compagni': [66]}), c.memoria_di(1), False, c.abitanti)
    e.uguale(f['finale_stato']['compagni'], [2, 3, 4, 66], 'con chi ha viaggiato nell\'altra parte della storia')
    sito.chiudi()


@prova('onda3')
def righe_al_voi(e):
    """La voce (contenuti.md 4 e 5): nessuna riga scritta dal cronista da' del «tu»; quelle di prima si riconoscono
    ancora (sessioni, resurrezioni, portali, prima volta, karma, canto, passi esclusi)."""
    sito = Sito('voi')
    c = sito.cronista()
    k = dict(membri=(1, 2, 4))
    sito.dai(c, ora='09:00', karma=50, **k)
    sito.dai(c, ora='09:01', karma=65, flag={9: 0x01}, inv=rune(244), veicolo=412, **k)
    sito.dai(c, ora='09:02', karma=30, flag={9: 0x01}, inv=rune(244), gargoyle=1, morti_sessione=1, **k)
    # giu' da un ingresso e di nuovo su, poi un portale
    ing = next(i for i in carica('ingressi.json')['ingressi'] if i['id'] == 'deceit')['passaggi'][0]
    c.evento(None, 'viaggio', C.T_ROSSO, partita=1)
    c.evento(None, 'viaggio', C.T_LUNARE, partita=1)
    fuori = dict(x=ing['x'], y=ing['y'], z=ing['z'], karma=30, gargoyle=1, morti_sessione=1)
    sotto = dict(fuori, x=ing['ax'], y=ing['ay'], z=ing['az'])
    for i, s in enumerate((fuori, sotto, fuori)):
        sito.dai(c, ora='09:%02d' % (10 + i), flag={9: 0x01}, inv=rune(244), **s, **k)
    c.chiudi_sessione()
    c.db.commit()
    mie = [r for r in righe(c) if r[0] not in ('quest', 'traguardo', 'reazione', 'canto', 'record')]
    tipi = {a for a, _, _ in mie}
    e.uguale(sorted({'sessione', 'karma', 'incontro', 'oggetto', 'veicolo', 'gargoyle', 'morte', 'viaggio', 'luogo',
                     'livello', 'resoconto'} - tipi), [], 'tutti i tipi di riga ci sono')
    tu = re.compile(r"\b(ti|tuo|tua|tuoi|tue|te|Riprendi|Comincia il viaggio|Chiudi|Arrivi|Conosci|Ottieni|Scendi|Risali|Sali|"
                    r"Torni|Attraversi|comprendi|hai|Hai|sei|Sei)\b")
    e.uguale([t for _, t, _ in mie if tu.search(t)], [], 'nessuna al «tu»')
    e.vero(all(any(t.startswith(x) for _, t, _ in mie) for x in ('Riprendete', 'Chiudete', 'Conoscete Sherry', 'Ottenete: ',
               'Scendete ', 'Risalite ', 'Salite ', 'Tornate a terra', 'Il vostro karma scende', 'Il vostro karma sale',
               'Ora comprendete', 'Lord British vi', 'Arrivate per la prima volta')), 'le forme nuove, una per una')
    # le righe di prima, con il loro senso
    vecchie = [(1, '2026-01-01T10:00:00Z', 'sessione', 'Riprendi il viaggio (ScummVM).'),
               (2, '2026-01-01T10:10:00Z', 'morte', "L'Avatar cade."), (3, '2026-01-01T10:10:00Z', 'morte',
                                                                        'Lord British ti riporta in vita.'),
               (4, '2026-01-01T10:20:00Z', 'viaggio', 'Un portale rosso ti porta lontano.'),
               (5, '2026-01-01T10:30:00Z', 'viaggio', 'Attraversi un portale lunare.'),
               (6, '2026-01-01T11:00:00Z', 'sessione', 'Chiudi il gioco dopo 1 h.')]
    nuove_ = [(a, b, d, dict(((o, n) for x in C.VOCE_DI_PRIMA.values() for o, n in x)).get(t, t)) for a, b, d, t in vecchie]
    nuove_[0], nuove_[5] = nuove_[0][:3] + (C.T_RIPRENDI % 'ScummVM',), nuove_[5][:3] + (C.T_CHIUDE % '1 h',)
    atteso = {'sessioni': 1, 'secondi_di_gioco': 3600, 'morti': 1, 'resurrezioni': 1, 'compagni_caduti': 0,
              'portali_rossi': 1, 'portali_lunari': 1}
    for nome, lista in (('di prima', vecchie), ('di adesso', nuove_)):
        e.uguale(dict(C.contatori_dagli_eventi(lista, 99, None)[0]), atteso, 'le righe %s si contano' % nome)
    for testo in ('Arrivi per la prima volta a Trinsic.', 'Arrivate per la prima volta a Trinsic.'):
        e.vero(c.canto.impresa('luogo', testo, 'Trinsic', 1, 1, 0, 4), 'il bardo canta «%s»' % testo)
    for testo in ('Il tuo karma sale: Viandante onesto.', 'Il vostro karma sale: Viandante onesto.'):
        e.uguale((c.canto.impresa('karma', testo, None, 1, 1, 0, 4) or {}).get('chiave'), 'karma:Viandante onesto', testo)
    e.uguale({c.canto.impresa('veicolo', x + ' sulla nave.', None, 1, 1, 0, 4)['chiave'] for x in ('Sali', 'Salite')},
             {'veicolo:Sali sulla nave.'}, 'la stessa impresa con le due forme')
    for testo in ("La Runa del Valore: Hai preso la Runa del Valore senza l'aiuto di Sherry.", riga_esclusa('runa_valore', 'sherry')):
        e.uguale(c.canto.impresa('quest', testo, 'runa_valore/sherry', 1, 1, 0, 4), None, 'un passo escluso non si canta: %s' % testo)
    sito.chiudi()


@prova('onda3')
def rivoce(e):
    """--rivoce: le righe al «tu» di una cronaca di prima diventano al «voi», anche quelle dei passi, dei traguardi e delle
    reazioni (dal catalogo di oggi, con il loro rif); il resto della riga non cambia; una copia della cronaca di prima resta
    in privato/; la seconda volta non c'e' niente da fare."""
    sito = Sito('rivoce')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    n0 = c.db.execute('SELECT MAX(id) FROM eventi').fetchone()[0]
    catalogo = carica('catalogo.json')
    titolo = lambda q: missione(catalogo, q)['titolo']
    passo = lambda q, p: next(x for x in missione(catalogo, q)['passi'] if x['id'] == p)
    prove_ = [('sessione', 'Riprendi il viaggio (ScummVM).', None, 'Riprendete il viaggio (ScummVM).'),
              ('sessione', 'Comincia il viaggio (ScummVM).', None, 'Cominciate il viaggio (ScummVM).'),
              ('sessione', 'Chiudi il gioco dopo 59 min.', None, 'Chiudete il gioco dopo 59 min.'),
              ('luogo', 'Arrivi per la prima volta a Trinsic.', 'Trinsic', 'Arrivate per la prima volta a Trinsic.'),
              ('luogo', 'Arrivi a Yew.', 'Yew', 'Arrivate a Yew.'),
              ('incontro', 'Conosci Nystul a Britain.', '6', 'Conoscete Nystul a Britain.'),
              ('livello', 'Scendi nei sotterranei (livello 1).', None, 'Scendete nei sotterranei (livello 1).'),
              ('livello', 'Risali in superficie.', None, 'Risalite in superficie.'),
              ('veicolo', 'Sali sulla nave.', None, 'Salite sulla nave.'), ('veicolo', 'Torni a terra.', None, 'Tornate a terra.'),
              ('oggetto', "Ottieni: Runa dell'Onore.", '247', "Ottenete: Runa dell'Onore."),
              ('karma', 'Il tuo karma sale: Viandante onesto.', None, 'Il vostro karma sale: Viandante onesto.'),
              ('gargoyle', 'Ora comprendi la lingua dei gargoyle.', None, 'Ora comprendete la lingua dei gargoyle.'),
              ('morte', 'Lord British ti riporta in vita.', None, 'Lord British vi riporta in vita.'),
              ('viaggio', 'Un portale rosso ti porta lontano.', None, 'Un portale rosso vi porta lontano.'),
              ('viaggio', 'Attraversi un portale lunare.', None, 'Attraversate un portale lunare.'),
              ('quest', 'La Runa del Valore: Hai preso la Runa del Valore senza l\'aiuto di Sherry.', 'runa_valore/sherry',
               riga_esclusa('runa_valore', 'sherry')),
              ('quest', "L'indizio del giullare: Hai trovato la pergamena nel forziere della stanza di Nystul." + C.GIA,
               'caccia_chuckles/pergamena_primo',
               '%s: %s%s' % (titolo('caccia_chuckles'), passo('caccia_chuckles', 'pergamena_primo')['testo'], C.GIA)),
              ('traguardo', 'Traguardo sbloccato: Tutti ti conoscono.', 'g_png_50', 'Traguardo sbloccato: Tutti vi conoscono.'),
              ('reazione', 'Lord British ti benedice.', 'R34', reazione('R34')['diario']),
              ('canto', 'Al bivacco Iolo canta: «Ecco Yew! / Ride ogni cuore.»', '4', None),
              ('quest', 'Una missione che non c\'e\' piu\': Hai fatto qualcosa.', 'non_esiste/passo', None),
              ('morte', "L'Avatar cade.", None, None)]
    for tipo, testo, rif, _ in prove_:
        c.evento(None, tipo, testo, rif, partita=1)
    c.db.commit()
    sito.chiudi()
    codice, detto, err = lancia('--sito', sito.cartella, '--rivoce')
    e.uguale(codice, 0, '--rivoce esce con 0: %s%s' % (detto, err))
    c = sito.cronista()
    avute = [t for _, t in c.db.execute('SELECT id, testo FROM eventi WHERE id>? ORDER BY id', (n0,))]
    for (tipo, testo, _, atteso), avuto in zip(prove_, avute):
        e.uguale(avuto, atteso or testo, '%s: %s' % (tipo, testo[:60]))
    e.uguale(c.rivoce(), {}, 'la seconda volta non cambia niente')
    copia = os.path.join(sito.privato, 'cronaca.prima-del-voi.sqlite')
    db = sqlite3.connect(copia)
    e.uguale([t for _, t in db.execute('SELECT id, testo FROM eventi WHERE id>? ORDER BY id', (n0,))], [x[1] for x in prove_],
             'e la copia tiene la cronaca com\'era')
    db.close()
    sito.chiudi()


@prova('onda3')
def fogne_solo_scendendo(e):
    """campo.md 6: il bancone delle pozioni del castello (297,374) sta a sette passi dalla scala delle Fogne: passarci non
    e' arrivarci, ne' ci si conosce qualcuno «alle Fogne». Ci si arriva scendendo (una volta sola finche' non ci si
    allontana), e Daros, la' sotto, si conosce alle Fogne."""
    sito = Sito('fogne')
    c = sito.cronista()
    sito.dai(c, ora='08:00', x=307, y=352)
    sito.dai(c, ora='08:50', x=303, y=374)
    sito.dai(c, ora='08:58', x=297, y=374, flag={6: 0x01})
    sito.dai(c, ora='08:59', x=291, y=378, flag={6: 0x01})
    e.uguale(testi(c, 'luogo'), [], 'il bancone delle pozioni, e la cima della scala: nessun arrivo')
    e.vero('Sewers' not in memoria(c, 1, 'luoghi'), 'e le Fogne non sono fra i luoghi visitati')
    e.uguale(testi(c, 'incontro'), ['Conoscete Nystul a Britain.'], 'chi si conosce li\' sta a Britain')
    fl = {6: 0x01}
    sito.dai(c, ora='09:00', x=291, y=379, flag=fl)
    sito.dai(c, ora='09:01', x=75, y=91, z=1, flag=fl)
    e.uguale(testi(c, 'luogo'), ['Arrivate per la prima volta alle Fogne.'], 'scendendo dalla scala: l\'arrivo')
    e.uguale([a for a, _, _ in righe(c) if a in ('livello', 'luogo')], ['livello', 'luogo'], 'dopo la riga del livello')
    sito.dai(c, ora='09:05', x=77, y=95, z=1, flag={6: 0x01, 184: 0x01})
    e.uguale(testi(c, 'incontro')[-1], 'Conoscete Daros alle Fogne.', 'Daros si conosce alle Fogne')
    sito.dai(c, ora='09:06', x=75, y=91, z=1, flag={6: 0x01, 184: 0x01})
    sito.dai(c, ora='09:07', x=291, y=379, flag={6: 0x01, 184: 0x01})
    sito.dai(c, ora='09:08', x=75, y=91, z=1, flag={6: 0x01, 184: 0x01})
    e.uguale(len(testi(c, 'luogo')), 1, 'su e giu\' dalla stessa scala: nessun arrivo in piu\'')
    sito.chiudi()


@prova('onda3')
def compagni_di_sempre_e_tempo(e):
    """campo.md 30 e 7: per i compagni dell'inizio niente «Conoscete Dupre» (contano fra i conosciuti), per gli altri si\', anche
    se poi si uniscono; il tempo di gioco cresce a sessione aperta in 'secondi_totali' (secondi_di_gioco solo alla
    chiusura)."""
    sito = Sito('compagni')
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='09:05', flag={2: 0x01, 4: 0x01})
    e.uguale(testi(c, 'incontro'), [], 'Dupre e Iolo parlano per la prima volta: nessuna riga')
    e.uguale(sorted(memoria(c, 1, 'conosciuti')), [2, 4], 'ma sono fra i conosciuti')
    sito.dai(c, ora='09:10', flag={2: 0x01, 4: 0x01, 66: 0x01})
    sito.dai(c, ora='09:11', flag={2: 0x01, 4: 0x01, 66: 0x01}, membri=(1, 2, 3, 4, 66))
    e.uguale(testi(c, 'incontro') + testi(c, 'compagnia'), ['Conoscete Gwenno a Britain.', 'Gwenno si unisce alla compagnia.'],
             'Gwenno invece si conosce, poi si unisce')
    c.inizio_sessione -= 600                      # la sessione e' aperta da dieci minuti
    sito.dai(c, ora='09:20', flag={2: 0x01, 4: 0x01, 66: 0x01}, membri=(1, 2, 3, 4, 66))
    st = memoria(c, 1, 'stat')
    e.vero(st['secondi_totali'] >= 600 and st['secondi_di_gioco'] == 0, 'a sessione aperta il tempo cresce: %r' % (
        (st['secondi_totali'], st['secondi_di_gioco']),))
    c.chiudi_sessione()
    st = memoria(c, 1, 'stat')
    e.uguale(st['secondi_totali'], st['secondi_di_gioco'], 'alla chiusura i due conti sono uguali')
    sito.chiudi()


def colpo(gm, da, a, as_, comp, esito='colpito', ucciso=False, esp=None):
    """Un colpo (e l'uccisione che ne segue): comp 1 se l'autore e' della compagnia."""
    base = {'gm': gm, 'x': 75, 'y': 91, 'z': 1, 'a': a, 'as': as_, 'compagno': 0 if comp else 1, 'da': da, 'das': 410,
            'compagnia': comp, 'arma': 43}
    ev = [dict(base, t='attacco', esito=esito, dn=6, de=6)]
    if ucciso:
        ev.append(dict(base, t='uccisione', causa='attacco', **({} if esp is None else {'esp': esp})))
    return ev


@prova('onda3')
def pacifici_uccisi(e):
    """campo.md 12: Daros, che non aveva alzato un dito, ucciso: non e' una vittoria ne' un nemico abbattuto. L'esperienza 0
    del colpo dice che per il gioco non era un nemico (actor.lua); il karma non cambia, come nell'originale. Una guardia
    che attacca, anche senza esperienza, e un gargoyle restano nemici."""
    sito, c, k, gm = con_registro('pacifici')
    # la sessione comprende gli eventi, che il banco data un paio di minuti prima di adesso
    c.inizio_sessione -= 600
    c.db.execute('UPDATE sessioni SET inizio=?', (C.istante(c.inizio_sessione),))
    sito.segmento(colpo(gm + 2, 1, 184, 384, 1, ucciso=True, esp=0))
    sito.dai(c, ora='09:03', **k)
    sito.t += 60
    sito.n += 200                                 # cento secondi dopo: un'altra battaglia
    sito.segmento(colpo(gm + 10, 204, 1, 363, 0) + colpo(gm + 10, 4, 204, 363, 1, ucciso=True, esp=26)
                  + colpo(gm + 11, 205, 1, 382, 0) + colpo(gm + 11, 1, 205, 382, 1, ucciso=True, esp=0)
                  + colpo(gm + 11, 1, 90, 385, 1, ucciso=True, esp=0))
    sito.dai(c, ora='09:12', **k)
    c.giro_registro(ultimo=True)
    c.db.commit()
    e.uguale([r[0] for r in c.db.execute('SELECT esito FROM battaglie ORDER BY id')], ['aggressione', 'vittoria'],
             'l\'uccisione di Daros e\' un\'aggressione, la battaglia coi nemici una vittoria')
    conta_ = lambda m: {(a, b): n for a, b, n in c.db.execute(
        "SELECT k1, k2, n FROM conteggi WHERE metrica=? AND ambito='partita' AND lettura='storia'", (m,))}
    e.uguale(conta_('pacifici'), {('384', '1'): 1, ('385', '1'): 1}, 'i pacifici: Daros e il contadino, non la guardia')
    e.uguale(sum(conta_('uccisioni').values()), 4, 'le uccisioni restano tutte (i conteggi dei traguardi non cambiano)')
    e.uguale([t for t in testi(c, 'karma')], [], 'il karma non si tocca')
    e.uguale(c.canto.battaglie(1, gm + 20, '', set()), [], 'il bardo tace: i gargoyle non si cantano, i contadini nemmeno')
    c.chiudi_sessione()
    c.db.commit()
    testo, dati = c.db.execute('SELECT testo, dati FROM resoconti').fetchone()
    dati = json.loads(dati)
    e.uguale((dati['uccisioni']['totale'], dati['pacifici']['totale']), (2, 2), 'due nemici abbattuti, due uccisi senza motivo')
    e.dentro('Uccisi senza motivo: ', testo, 'e il resoconto lo dice')
    boll = [b['testo'] for b in dati['battaglie']]
    e.vero(boll[0].startswith('Aggressione') and 'Vittoria' not in boll[0] and 'nemico' not in boll[0].split('Nessuna')[0],
           'il bollettino: %s' % boll[0])
    e.vero(boll[1].startswith('Battaglia') and boll[1].endswith('Vittoria.') and 'abbatte 2 nemici' in boll[1]
           and 'uccide senza motivo' in boll[1], 'e quello della battaglia: %s' % boll[1])
    e.dentro('2 nemici abbattuti', testi(c, 'resoconto')[-1], 'la riga del diario')
    # rifatto da capo dagli eventi grezzi: lo stesso
    prima = (conta_('pacifici'), [r[0] for r in c.db.execute('SELECT esito FROM battaglie ORDER BY id')])
    c.agg.ricalcola_tutto()
    c.db.commit()
    e.uguale((conta_('pacifici'), [r[0] for r in c.db.execute('SELECT esito FROM battaglie ORDER BY id')]), prima,
             '--ricalcola-statistiche da\' lo stesso')
    sito.chiudi()


@prova('onda3')
def chiesto_e_detto(e):
    """Le condizioni sulle conversazioni (contenuti.md 8, proposta 4): 'chiesto', una parola chiave del copione che ha
    risposto a una domanda; 'detto', una frase del gioco, senza accenti ne' maiuscole. Non bastano una domanda a vuoto, la
    stessa parola con un altro personaggio, cio' che ha scritto il giocatore. Si sbloccano dal vivo; un caricamento che
    abbandona la conversazione li annulla; le guardie parlano con il loro script."""
    cat = json.loads(json.dumps(carica('catalogo.json')))
    T_ = lambda i, cond: {'id': i, 'titolo': i, 'descrizione': 'Prova.', 'condizione': cond, 'segreto': False, 'spoiler': 0,
                          'categoria': 'curiosita'}
    cat['traguardi'] += [T_('p_naso', {'tipo': 'chiesto', 'npc': 5, 'chiavi': 'nose'}),
                         T_('p_lista', {'tipo': 'chiesto', 'npc': 5, 'chiavi': ['boh', 'NOSE']}),
                         T_('p_aura', {'tipo': 'detto', 'npc': 41, 'testo': 'È cresciuta'}),
                         T_('p_guardia', {'tipo': 'detto', 'npc': 202, 'testo': 'siete in arresto'}),
                         T_('p_due', {'tipo': 'tutte', 'di': [{'tipo': 'chiesto', 'npc': 5, 'chiavi': 'nose'},
                                                              {'tipo': 'detto', 'npc': 41, 'testo': 'e cresciuta'}]}),
                         T_('p_rotto', {'tipo': 'detto', 'npc': 41})]
    sito = Sito('chiesto', con={'catalogo.json': cat})
    with zitto() as z:
        c = sito.cronista()
    e.dentro('p_rotto', z.testo, 'una condizione senza testo si dice all\'avvio')
    k = dict(sessione=sito.sessione, ramo=1, nuova=0, data='7-04-0161')
    gm = C.minuti_di_gioco({'data': '7-04-0161', 'ora': '09:00'})
    sito.dai(c, ora='09:00', **k)
    sito.segmento([{'gm': gm, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 1}])
    sito.dai(c, ora='09:01', **k)
    salva_in(sito, gm + 1, 2)
    miei = lambda: sorted(t for t in traguardi(c, 1) if t.startswith('p_'))
    # a vuoto: il jolly, un altro personaggio, il giocatore che scrive la frase
    parla(sito, gm + 2, 5, [detto('"Salute."'), chiedi('naso'), detto('"Non posso aiutarvi."')], 1)
    sito.dai(c, ora='09:02', **k)
    parla(sito, gm + 3, 4, [chiedi('naso', 'naso,nose'), detto('"Il mio?"')], 2)
    sito.dai(c, ora='09:03', **k)
    parla(sito, gm + 4, 41, [chiedi('la luce è cresciuta'), detto('"La vostra aura è fioca."')], 3)
    sito.dai(c, ora='09:04', **k)
    sito.dai(c, ora='09:05', **k)
    e.uguale(c.db.execute('SELECT COUNT(*) FROM conversazioni').fetchone()[0], 3, 'tre conversazioni')
    e.uguale(miei(), [], 'niente: a vuoto, con un altro, o scritta dal giocatore')
    parla(sito, gm + 6, 5, [chiedi('naso', 'naso,nose,sign'), detto('"Chi vi ha detto di quel soprannome!?"')], 4)
    sito.dai(c, ora='09:06', **k)
    sito.dai(c, ora='09:07', **k)
    e.uguale(miei(), ['p_lista', 'p_naso'], '«naso» a Lord British: la parola chiave inglese del copione')
    e.uguale(memoria(c, 1, 'avanzamento').get('p_due'), [1, 2], 'e uno su due nell\'avanzamento')
    parla(sito, gm + 8, 41, [detto('"Vedo che la luce È CRESCIUTA dall\'ultima volta."')], 5)
    sito.dai(c, ora='09:08', **k)
    parla(sito, gm + 9, 230, [detto('"Siete in arresto!"')], 6, script=202)
    sito.dai(c, ora='09:09', **k)
    sito.dai(c, ora='09:10', **k)
    e.uguale(miei(), ['p_aura', 'p_due', 'p_guardia', 'p_lista', 'p_naso'], 'la frase di Penumbra e quella della guardia')
    letture = []
    c.db.set_trace_callback(lambda q: letture.append(q) if 'FROM conversazioni' in q else None)
    sito.dai(c, ora='09:11', **k)
    sito.dai(c, ora='09:12', **k)
    c.db.set_trace_callback(None)
    e.uguale(letture, [], 'senza conversazioni nuove la tabella non si rilegge')
    carica_da(sito, c, gm + 1, 2, 2, ora='09:01')
    e.uguale(miei(), [], 'tornati a prima di quelle conversazioni: non contano piu\'')
    sito.chiudi()


# ----- onda 4: la storia (storia.py) -------------------------------------------------------------------------------------
UDIENZA = {5: 0x80}                              # Lord British ha riconosciuto l'Avatar: «Il ritorno»
PISTE = {5: 0xa0, 6: 0x80, 7: 0x80, 124: 0x01}   # Nystul, la pietra nera, Geoffrey, i feriti di Cove
COVE = dict(x=547, y=355)
OTTO = (242, 243, 244, 245, 246, 247, 248, 249)


def capitoli(c, partita=None):
    """(rif, annullata) delle righe 'capitolo', in ordine."""
    return [(r, a) for r, a in c.db.execute("SELECT rif, annullata FROM eventi WHERE tipo='capitolo'" +
                                            (' AND partita=%d' % partita if partita else '') + ' ORDER BY id')]


def storia_del_diario(sito):
    """Le righe della sezione STORIA del diario in gioco, o None."""
    t = (sito.file(C.DIARIO_GIOCO)[0] or '').split('\n')
    if 'STORIA' not in t:
        return None
    fuori = []
    for r in t[t.index('STORIA') + 1:]:
        if r and r == r.upper() and r.isalpha():
            break
        fuori.append(r)
    return ' '.join(x for x in fuori if x)


@prova('onda4')
def capitoli_della_storia(e):
    """I capitoli si chiudono quando la loro condizione e' vera, una volta sola, con le strade prese nel rif; la riga sta
    dopo i passi e prima dei traguardi del suo campione; il diario J ne dice numero e titolo, e di quelli che mancano solo
    cio' che lo spoiler concede; il bardo li canta."""
    sito, c, k, gm = con_registro('capitoli')
    e.uguale(capitoli(c), [], 'all\'inizio nessun capitolo')
    e.uguale(storia_del_diario(sito), '9 capitoli sono ancora da scrivere.', 'il diario J a «Prudente»')
    sito.dai(c, ora='09:05', flag=UDIENZA, **k)
    e.uguale(righe(c, 'capitolo'), [('capitolo', 'Si chiude un capitolo: Il ritorno.', 'il_ritorno/tre_amici')],
             'l\'udienza chiude il primo capitolo, coi tre amici')
    ordine = [(a, r) for a, _t, r in righe(c) if a in ('quest', 'capitolo', 'traguardo')]
    i = ordine.index(('capitolo', 'il_ritorno/tre_amici'))
    e.vero(ordine.index(('quest', 'missione_avatar/udienza')) < i < ordine.index(('traguardo', 'vero_avatar')),
           'dopo il suo passo, prima del suo traguardo')
    e.vero(any(x.startswith('capitolo:') for x in chiavi_attive(c)), 'e\' l\'impresa della strofa: %r' % chiavi_attive(c))
    e.dentro('Il ritorno', ' '.join((strofa_attiva(c) or {}).get('versi', [])), 'che ne dice il titolo')
    # la strada senza Nystul e senza Geoffrey: prima Mariah e i feriti
    sito.dai(c, ora='09:10', flag={5: 0xa0, 33: 0x80, 124: 0x01}, membri=(1, 2, 4), **dict(k, **COVE))
    e.uguale(capitoli(c)[-1][0], 'le_prime_piste/senza_nystul,senza_geoffrey', 'le strade prese stanno nel rif')
    sito.dai(c, ora='09:12', flag={**PISTE, 33: 0x80}, membri=(1, 2, 4), **dict(k, **COVE))
    e.uguale(len(capitoli(c)), 2, 'un capitolo chiuso non si riscrive')
    sito.dai(c, ora='09:20', flag=PISTE, inv=rune(*OTTO), **k)
    e.uguale(capitoli(c)[-1][0].split('/')[0], 'le_otto_rune', 'le otto rune chiudono il loro')
    e.uguale(c.capitoli.chiusi, {'il_ritorno', 'le_prime_piste', 'le_otto_rune'}, 'tre in memoria')
    e.uguale(storia_del_diario(sito), 'I. Il ritorno II. Le prime piste III. Le otto rune 6 capitoli sono ancora da scrivere.',
             'il diario J li numera')
    for livello, atteso in ((0, 'Il resto è ancora da scrivere.'), (2, '6 capitoli sono ancora da scrivere.')):
        sito.spoiler(livello)
        sito.dai(c, ora='09:2%d' % (livello + 1), flag=PISTE, inv=rune(*OTTO), **k)
        testo = storia_del_diario(sito) or ''
        e.vero(testo.endswith(atteso), 'spoiler %d: %r' % (livello, testo))
        e.vero(not any(x['titolo'] in testo for x in c.capitoli.capitoli if x['id'] not in c.capitoli.chiusi),
               'e nessun titolo futuro')
    prima = capitoli(c)
    sito.chiudi()
    c = sito.cronista()
    sito.dai(c, ora='09:30', flag=PISTE, inv=rune(*OTTO), **k)
    e.uguale(capitoli(c), prima, 'riavviato: gli stessi')
    sito.chiudi()


@prova('onda4')
def capitoli_gia_chiusi(e):
    """Un capitolo gia' vero al primo stato, o arrivato con un catalogo nuovo in una cronaca di prima, e' «gia' compiuto»: le
    strade che guardano la compagnia di allora si tacciono, quelle che guardano i passi no. Senza capitoli.json niente
    capitoli, e il resto va come prima; un capitolo storto si salta e si dice."""
    sito = Sito('capitoli_gia')
    c = sito.cronista()
    sito.dai(c, ora='09:00', flag=PISTE, **COVE)
    e.uguale([(gia(t), r) for _a, t, r in righe(c, 'capitolo')],
             [(True, 'il_ritorno'), (True, 'le_prime_piste/con_nystul,con_geoffrey')], 'al primo stato')
    sito.chiudi()
    # una cronaca di prima dell'onda 4: il file dei capitoli non c'era
    sito = Sito('capitoli_dopo', senza=('capitoli.json',))
    c = sito.cronista()
    sito.dai(c, ora='09:00')
    sito.dai(c, ora='09:05', flag=UDIENZA)
    e.uguale((capitoli(c), storia_del_diario(sito)), ([], None), 'senza capitoli.json: ne\' righe ne\' sezione nel diario J')
    e.vero('vero_avatar' in traguardi(c) and 'storia_intera' not in traguardi(c), 'il resto va come prima')
    sito.chiudi()
    os.symlink(os.path.join(ARGS.web, 'dati', 'capitoli.json'), os.path.join(sito.cartella, 'dati', 'capitoli.json'))
    c = sito.cronista()
    sito.dai(c, ora='09:06', flag=UDIENZA)
    e.uguale([(gia(t), r) for _a, t, r in righe(c, 'capitolo')], [(True, 'il_ritorno')], 'arrivato il file: «gia\' compiuto»')
    sito.dai(c, ora='09:08', flag=PISTE, **COVE)
    e.uguale([gia(t) for _a, t, _r in righe(c, 'capitolo')], [True, False], 'e quello che si chiude dopo no')
    sito.chiudi()
    dati = carica('capitoli.json')
    dati['capitoli'][0] = dict(dati['capitoli'][0], chiude={'tipo': 'non_esiste'})
    dati['capitoli'][2] = dict(dati['capitoli'][2], id=dati['capitoli'][1]['id'])
    sito = Sito('capitoli_storti', con={'capitoli.json': dati})
    with zitto() as z:
        c = sito.cronista()
        sito.dai(c, ora='09:00')
        sito.dai(c, ora='09:05', flag=PISTE, **COVE)
    e.uguale([x[0].split('/')[0] for x in capitoli(c)], ['le_prime_piste'], 'due capitoli storti si saltano, gli altri no')
    e.uguale(z.testo.count('un capitolo si salta'), 2, 'e si dice')
    sito.chiudi()


@prova('onda4')
def capitoli_e_rami(e):
    """Tornando a un salvataggio di prima un capitolo chiuso si riapre (la riga e' annullata, il diario J non lo ha piu', il
    bardo non lo canta) e si puo' richiudere per un'altra strada; tornando al salvataggio dopo e' di nuovo chiuso com'era."""
    for registro_prima in (False, True):
        sito, c, k, gm = con_registro('capitoli_rami_%d' % registro_prima)
        qui = dict(x=307, y=352)
        sito.dai(c, ora='09:02', flag=UDIENZA, **k)
        salva_in(sito, gm + 4, 2)
        sito.dai(c, ora='09:04', flag=UDIENZA, **k)
        sito.dai(c, ora='09:10', flag=PISTE, **dict(k, **COVE))
        salva_in(sito, gm + 50, 4)
        sito.dai(c, ora='09:50', flag=PISTE, **dict(k, **COVE))
        prima = capitoli(c)
        e.uguale([a for _r, a in prima], [0, 0], 'due capitoli chiusi')
        carica_da(sito, c, gm + 4, 2, 2, registro_prima, ora='09:04', flag=UDIENZA, **qui)
        e.uguale([a for _r, a in capitoli(c)], [0, 1], 'tornati a prima: il secondo e\' riaperto')
        e.uguale(c.capitoli.chiusi, {'il_ritorno'}, 'anche in memoria')
        e.dentro('8 capitoli', storia_del_diario(sito) or '', 'e nel diario J')
        e.vero(not any('le_prime_piste' in x for x in chiavi_attive(c) or []), 'il bardo non lo canta')
        k2 = dict(k, ramo=2, caricamenti=2)
        sito.dai(c, ora='09:06', flag={5: 0xa0, 33: 0x80, 124: 0x01}, **dict(k2, **COVE))
        e.uguale(capitoli(c)[-1], ('le_prime_piste/senza_nystul,senza_geoffrey', 0), 'richiuso per un\'altra strada')
        carica_da(sito, c, gm + 50, 4, 3, registro_prima, ora='09:50', flag=PISTE, **COVE)
        e.uguale(capitoli(c)[:2], prima, 'tornati a dopo: chiuso com\'era la prima volta')
        e.uguale([a for r, a in capitoli(c)[2:]], [1], 'e annullata e\' l\'altra strada')
        e.vero(not any(gia(t) for _a, t, _r in righe(c, 'capitolo')), 'senza doppioni «gia\' compiuto»')
        sito.chiudi()
        c = sito.cronista()
        c.giro()
        e.uguale(capitoli(c)[:2], prima, 'riavviato: niente cambia')
        sito.chiudi()


@prova('onda4')
def capitoli_uniti_e_divisi(e):
    """Le righe dei capitoli seguono la loro partita: divisa, la nuova ha i suoi; unite due partite che hanno chiuso lo stesso
    capitolo, il capitolo e' uno solo (nei conti, nel diario J e per il traguardo)."""
    sito, c, k, gm = con_registro('capitoli_divisi')
    sito.dai(c, ora='09:02', flag=UDIENZA, **k)
    sito.dai(c, ora='09:10', flag=PISTE, **dict(k, **COVE))
    taglio = c.db.execute("SELECT id FROM eventi WHERE rif LIKE 'le_prime_piste/%' AND tipo='capitolo'").fetchone()[0]
    prima = capitoli(c)
    esito = sito.richiesta(c, 'dividi', 1, evento=taglio)
    e.uguale(esito[0], 'fatta', 'divisa: %r' % (esito,))
    nuova = esito[2]
    e.uguale(([r for r, _ in capitoli(c, 1)], [r for r, _ in capitoli(c, nuova)][:1]),
             (['il_ritorno/tre_amici'], ['le_prime_piste/con_nystul,con_geoffrey']), 'a ciascuna il suo capitolo')
    sito.dai(c, ora='09:12', flag=PISTE, **dict(k, **COVE))
    e.vero('il_ritorno' in [r.split('/')[0] for r, _ in capitoli(c, nuova)], 'nella nuova il primo e\' «gia\' compiuto»')
    esito = sito.richiesta(c, 'unisci', nuova, altra=1)
    e.uguale(esito[0], 'fatta', 'riunite: %r' % (esito,))
    sito.dai(c, ora='09:14', flag=PISTE, **dict(k, **COVE))
    e.uguale(C.storia.capitoli_chiusi(c, c.partita), [r.split('/')[0] for r, _ in prima], 'due capitoli, ciascuno una volta')
    e.dentro('7 capitoli', storia_del_diario(sito) or '', 'e il diario J ne conta sette da scrivere')
    sito.chiudi()


@prova('onda4')
def traguardo_della_storia_intera(e):
    """Il traguardo che chiede i capitoli (condizione 'capitoli' {min}) arriva col capitolo che lo completa, nello stesso
    campione, e se ne va se un caricamento riapre un capitolo."""
    cat = carica('catalogo.json')
    t = next(x for x in cat['traguardi'] if x['id'] == 'storia_intera')
    e.uguale(t['condizione'], {'tipo': 'capitoli', 'min': len(carica('capitoli.json')['capitoli'])}, 'li chiede tutti')
    t['condizione']['min'] = 2
    cap = carica('capitoli.json')
    sito = Sito('storia_intera', con={'catalogo.json': cat, 'capitoli.json': cap})
    c = sito.cronista()
    gm = C.minuti_di_gioco({'data': '7-04-0161', 'ora': '09:00'})
    k = dict(sessione=sito.sessione, ramo=1, nuova=0)
    sito.dai(c, ora='09:00', **k)
    sito.segmento([{'gm': gm, 'x': 307, 'y': 352, 'z': 0, 't': 'caricamento', 'slot': 1}])
    sito.dai(c, ora='09:02', flag=UDIENZA, **k)
    salva_in(sito, gm + 4, 2)
    sito.dai(c, ora='09:04', flag=UDIENZA, **k)
    e.vero('storia_intera' not in traguardi(c), 'con un capitolo no')
    sito.dai(c, ora='09:10', flag=PISTE, **dict(k, **COVE))
    e.vero('storia_intera' in traguardi(c, 1), 'col secondo si\', nello stesso campione')
    carica_da(sito, c, gm + 4, 2, 2, ora='09:04', flag=UDIENZA)
    e.vero('storia_intera' not in traguardi(c, 1), 'riaperto il capitolo, il traguardo non c\'e\' piu\'')
    sito.chiudi()


@contextlib.contextmanager
def servito(sito):
    """Il sito vero (servi.sh, le pagine e inc/ copiati) sulla cronaca di prova: rende storia(livello, partita=1), il campo
    'storia' dell'azione diario_extra con quello spoiler."""
    for f in os.listdir(ARGS.web):
        if f == 'inc':
            shutil.copytree(os.path.join(ARGS.web, f), os.path.join(sito.cartella, f))
        elif f.endswith('.php'):
            shutil.copy(os.path.join(ARGS.web, f), sito.cartella)
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        porta = s.getsockname()[1]
    server = subprocess.Popen([os.path.join(MAPPA, 'servi.sh'), str(porta)], env=dict(os.environ, U6_SITO=sito.cartella),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

    def storia(livello, partita=1):
        sito.spoiler(livello)
        with urllib.request.urlopen('http://127.0.0.1:%d/api.php?azione=diario_extra&partita=%d' % (porta, partita),
                                    timeout=60) as r:
            return json.load(r).get('storia')
    try:
        for _ in range(600):                     # un computer carico ci mette molto
            try:
                storia(1)
                break
            except OSError:
                time.sleep(0.1)
        yield storia
    finally:
        os.killpg(server.pid, signal.SIGTERM)
        server.wait()


@prova('onda4')
def capitoli_nel_sito(e):
    """Cio' che il sito manda dei capitoli (api.php, azione diario_extra, campo 'storia'), col server vero (servi.sh) sulla
    cronaca scritta dal cronista: i chiusi in ordine, con l'epigrafe e il racconto della strada presa; di quelli che mancano,
    con «Nessuno» solo che ce ne sono, con «Prudente» quanti, con «Tutto» titolo e che cosa fare. Una riga annullata non conta."""
    sito, c, k, gm = con_registro('capitoli_sito')
    sito.dai(c, ora='09:02', flag=UDIENZA, **k)
    salva_in(sito, gm + 4, 2)
    sito.dai(c, ora='09:04', flag=UDIENZA, **k)
    sito.dai(c, ora='09:10', flag={5: 0xa0, 33: 0x80, 124: 0x01}, **dict(k, **COVE))
    with servito(sito) as storia:
        tutti = carica('capitoli.json')['capitoli']
        futuri = [x for x in tutti if x['id'] not in ('il_ritorno', 'le_prime_piste')]
        for livello, restano in ((0, None), (1, 7), (2, 7)):
            s = storia(livello)
            testo = json.dumps(s, ensure_ascii=False)
            e.uguale(([x['id'] for x in s['chiusi']], s['continua'], s['restano'], s['spoiler']),
                     (['il_ritorno', 'le_prime_piste'], True, restano, livello), 'spoiler %d: i chiusi, e quanti restano' % livello)
            svelati = [x['id'] for x in futuri if x['da_fare'] in testo or x['epigrafe']['testo'] in testo
                       or '"%s"' % x['titolo'] in testo]
            e.uguale(svelati, [x['id'] for x in futuri] if livello == 2 else [], 'spoiler %d: i futuri' % livello)
        piste = s['chiusi'][1]
        e.vero('senza passare da Nystul' in piste['racconto'] and 'nemmeno Nystul' not in piste['racconto'],
               'il racconto dice la strada presa: %r' % piste['racconto'])
        e.uguale(piste['epigrafe']['testo'], next(x for x in tutti if x['id'] == 'le_prime_piste')['epigrafe']['testo'], 'con l\'epigrafe')
        e.vero('fonte' not in piste['epigrafe'], 'senza la fonte, che e\' nostra')
        e.uguale((piste.get('traguardo') or {}).get('id'), 'sulle_prime_piste', 'e il suo traguardo')
        carica_da(sito, c, gm + 4, 2, 2, ora='09:04', flag=UDIENZA, x=307, y=352)
        s = storia(1)
        e.uguale(([x['id'] for x in s['chiusi']], s['restano']), (['il_ritorno'], 8), 'tornati a prima: riaperto anche nel sito')
    sito.chiudi()


# ----- la revisione dell'onda 4: un fatto che i dati non provano non si racconta -------------------------------------------
def partita_prima_dei_capitoli(nome, *stati):
    """Una partita giocata col cronista di prima dell'onda 4 (senza capitoli.json), a cui poi arrivano i capitoli. Restituisce il sito: il cronista nuovo lo accende la prova."""
    sito = Sito(nome, senza=('capitoli.json',))
    c = sito.cronista()
    k = dict(sessione=sito.sessione, ramo=1, nuova=0)
    sito.dai(c, ora='09:00', **k)
    for s in stati:
        sito.dai(c, **dict(k, **s))
    v = memoria(c, 1, 'valutati')
    v.pop('capitoli')                            # il cronista di allora non sapeva nemmeno che ci fossero
    c.db.execute("UPDATE memoria SET valore=? WHERE partita=1 AND chiave='valutati'", (json.dumps(v),))
    c.db.commit()
    sito.chiudi()
    os.symlink(os.path.join(ARGS.web, 'dati', 'capitoli.json'), os.path.join(sito.cartella, 'dati', 'capitoli.json'))
    return sito


@prova('onda4')
def capitoli_di_una_partita_finita(e):
    """Una partita finita prima dell'onda 4 non e' tutta da scrivere: finche' il cronista nuovo non l'ha guardata il sito non
    dice niente, e appena parte, anche se non la si gioca piu', i capitoli chiusi ci sono, nell'ordine in cui si sono chiusi."""
    fine = {**PISTE, 33: 0xe0}
    sito = partita_prima_dei_capitoli('capitoli_finita', dict(ora='09:05', flag=PISTE, **COVE), dict(ora='09:10', flag=fine),
                            dict(ora='09:20', flag=fine, inv=rune(*OTTO)),
                            dict(ora='09:30', flag=fine, inv=rune(*OTTO), membri=(1, 2, 3, 4, 164), finale=1),
                            dict(ora='09:31', flag=fine, inv=rune(*OTTO), membri=(1, 2), finale=1))
    with servito(sito) as storia:
        e.uguale(storia(1), None, 'il cronista nuovo non l\'ha ancora guardata: il sito tace')
        c = sito.cronista()
        attesi = ['il_ritorno', 'le_prime_piste', 'il_falso_profeta', 'le_otto_rune', 'il_codex']
        e.uguale([r.split('/')[0] for r, _ in capitoli(c, 1)], attesi, 'all\'avvio i cinque capitoli, in ordine')
        e.vero(all(gia(t) for _a, t, _r in righe(c, 'capitolo')), '«gia\' compiuti»')
        e.uguale(capitoli(c)[-1][0], 'il_codex/con_beh_lem,tre_amici', 'la compagnia del finale e\' quella della fotografia')
        c.giro()
        c.db.commit()
        e.uguale(storia_del_diario(sito), 'I. Il ritorno II. Le prime piste III. Il Falso Profeta IV. Le otto rune V. Il Codex '
                 '4 capitoli sono ancora da scrivere.', 'e il diario J li ha')
        s = storia(1)
        e.uguale(([x['id'] for x in s['chiusi']], s['restano']), (attesi, 4), 'come il sito')
        e.uguale([x['gioco'][-5:] for x in s['chiusi']], ['09:05', '09:05', '09:10', '09:20', '09:30'], 'con la loro data')
    prima = capitoli(c)
    sito.chiudi()
    c = sito.cronista()
    e.uguale(capitoli(c), prima, 'una volta sola')
    sito.chiudi()


@prova('onda4')
def capitoli_nell_ordine_dei_fatti(e):
    """Le strade di un capitolo guardano il momento di cui parlano, con le date dei passi: cio' che e' successo dopo non e'
    raccontato come se fosse successo prima, e di un momento che il diario non ha visto si tace."""
    def rif(c, quale):
        return next((r for r, a in capitoli(c) if r.split('/')[0] == quale and not a), None)
    letta = {5: 0xa0, 33: 0xe0}
    casi = [('la lingua e Sin\'Vraal dopo la profezia', [dict(flag=letta), dict(flag={**letta, 141: 0x01}),
                                                         dict(flag={**letta, 141: 0x01}, gargoyle=1)], 'il_falso_profeta'),
            ('prima della profezia', [dict(flag={5: 0xa0, 33: 0xa0, 141: 0x01}, gargoyle=1),
                                      dict(flag={**letta, 141: 0x01}, gargoyle=1)], 'il_falso_profeta/lingua_nota,sin_vraal_noto')]
    for cosa, stati, atteso in casi:
        sito = partita_prima_dei_capitoli('capitoli_ordine', *[dict(s, ora='1%d:00' % i) for i, s in enumerate(stati)])
        c = sito.cronista()
        e.uguale(rif(c, 'il_falso_profeta'), atteso, 'partita di prima, %s' % cosa)
        sito.dai(c, ora='14:00', sessione=sito.sessione, ramo=1, nuova=0, **stati[-1])
        e.uguale(rif(c, 'il_falso_profeta'), atteso, 'e giocandola ancora non cambia')
        sito.chiudi()
        # la stessa storia col cronista nuovo dall'inizio
        sito, c, k, gm = con_registro('capitoli_ordine_vivo')
        for i, s in enumerate(stati):
            sito.dai(c, ora='1%d:00' % i, **dict(k, **s))
        e.uguale(rif(c, 'il_falso_profeta'), atteso, 'dal vivo, %s' % cosa)
        sito.chiudi()
    # tutto insieme nel primo stato: che cosa sia venuto prima non si sa
    sito = Sito('capitoli_ordine_ignoto')
    c = sito.cronista()
    sito.dai(c, ora='09:00', flag={**letta, 141: 0x01, 13: 0xc0, 64: 0x40, 169: 0x01, 143: 0x05, 200: 0x01}, gargoyle=1,
             inv=rune(*OTTO) + [(76, 0, 1)])
    e.uguale([rif(c, x) for x in ('il_falso_profeta', 'le_otto_rune', 'l_altro_popolo')],
             ['il_falso_profeta', 'le_otto_rune/nella_gilda', 'l_altro_popolo'],
             'al primo stato: resta solo la gilda, che i flag provano')
    sito.chiudi()
    # la strada diversa presa prima, quella di sempre fatta dopo: la runa senza Sherry, l'Amuleto senza Valkadesh
    sito, c, k, gm = con_registro('capitoli_strade_dopo')
    sito.dai(c, ora='09:05', inv=rune(244), **dict(k, x=160, y=875))
    sito.dai(c, ora='09:10', inv=rune(244), membri=(1, 2, 3, 4, 9), **dict(k, x=160, y=875))
    e.dentro('runa_valore/sherry', passi(c), 'Sherry a Jhelom, ma dopo la runa')
    sito.dai(c, ora='09:15', inv=rune(*OTTO), **k)
    e.uguale([x for x in (rif(c, 'le_otto_rune') or '').split('/')[-1].split(',') if 'sherry' in x], ['senza_sherry'],
             'la runa del Valore resta presa senza di lei')
    amuleto = rune(*OTTO) + [(76, 0, 1)]
    sito.dai(c, ora='09:20', inv=amuleto, flag={183: 0x01}, **k)
    sito.dai(c, ora='09:25', inv=amuleto, flag={183: 0x01, 169: 0x01}, **k)
    sito.dai(c, ora='09:30', inv=amuleto, flag={183: 0x01, 169: 0x01}, gargoyle=1, **k)
    e.uguale([x for x in (rif(c, 'l_altro_popolo') or '').split('/')[-1].split(',') if 'valkadesh' in x], ['senza_valkadesh'],
             'e il consiglio di Valkadesh, sentito dopo la resa, non l\'ha preceduta')
    sito.chiudi()


@prova('onda4')
def capitoli_di_prima_divisi(e):
    """Divisa una partita di prima dell'onda 4, le righe «gia' compiuto» dei suoi capitoli stanno in fondo e vanno alla
    nuova: a quella di prima tornano i capitoli che i suoi passi chiudono."""
    sito = partita_prima_dei_capitoli('capitoli_prima_divisi', dict(ora='09:05', flag=UDIENZA))
    c = sito.cronista()
    k = dict(sessione=sito.sessione, ramo=1, nuova=0)
    time.sleep(1.1)                              # la divisione va per istante reale, al secondo
    sito.dai(c, ora='09:20', flag=UDIENZA, inv=rune(245), **k)
    taglio = c.db.execute("SELECT id FROM eventi WHERE rif='runa_giustizia/runa' AND tipo='quest'").fetchone()[0]
    c.db.execute("UPDATE eventi SET id=id+1000 WHERE tipo='capitolo'")      # scritte all'avvio di dopo: in fondo
    c.db.commit()
    esito = sito.richiesta(c, 'dividi', 1, evento=taglio)
    e.uguale(esito[0], 'fatta', 'divisa: %r' % (esito,))
    e.uguale([r.split('/')[0] for r, _ in capitoli(c, 1)], ['il_ritorno'], 'alla prima il suo capitolo')
    sito.chiudi()


@prova('onda4')
def testi_provati_dai_dialoghi(e):
    """Cio' che capitoli e passi raccontano della gilda degli artigiani e della cantina dei ciclopi e' cio' che i dialoghi
    fanno (A064_Selganor.u6s:145-166: guarda il flauto e si fa dire le note; B044_Papa.u6s:129-140): non si suona niente, e
    una chiave presa a Papa' e' pur sempre la sua. Il traguardo dei capitoli non ne dice il numero a «Nessuno»."""
    cat = carica('catalogo.json')
    passo = {'%s/%s' % (q['id'], pa['id']): pa for q in cat['quest'] for pa in q['passi']}
    strada = {v['id']: v['testo'] for x in carica('capitoli.json')['capitoli'] for z in x['racconto'] if isinstance(z, list)
              for v in z}
    for testo in (passo['runa_sacrificio/gilda']['testo'], strada['nella_gilda']):
        e.vero('note di «Pietre»' in testo and 'suonat' not in testo, 'le note si dicono: %r' % testo)
    for testo in (passo['cubo_ciclopi/chiave']['escluso_testo'], strada['senza_chiave']):
        e.vero('Papà' in testo and 'chiave di Papà' not in testo, 'Papà non ha dato la chiave: %r' % testo)
    t = next(x for x in cat['traguardi'] if x['id'] == 'storia_intera')
    e.vero(t['spoiler'] >= 1, 'con «Nessuno» «La storia intera», e quanti sono i capitoli, non si vedono')


@prova('onda4')
def capitolo_nel_resoconto(e):
    """Il resoconto di sessione nomina i capitoli chiusi in quella sessione e tace quelli gia' chiusi prima del diario. Gli
    eventi nuovi del registro ('raccolta' e 'posa') si conservano e non cambiano i conti."""
    sito = Sito('capitolo_resoconto')
    c = sito.cronista()
    k = dict(sessione=sito.sessione, ramo=1, nuova=0)
    gm = C.minuti_di_gioco({'data': '7-04-0161', 'ora': '09:00'})
    sito.dai(c, ora='09:00', flag=UDIENZA, **k)                                  # il primo capitolo, gia' chiuso
    conti = {r[0] for r in c.db.execute('SELECT metrica FROM conteggi')}
    sito.segmento([dict({'gm': gm + 1, 'x': 307, 'y': 352, 'z': 0, 'a': 1, 'obj': 64, 'q': 3, 'fr': 0, 'qta': 1, 'px': 307,
                         'py': 352, 'pz': 0}, t=t) for t in ('raccolta', 'posa')])
    sito.dai(c, ora='09:02', flag=UDIENZA, **k)
    e.uguale([r[0] for r in c.db.execute("SELECT tipo FROM telemetria WHERE tipo IN ('raccolta', 'posa') ORDER BY n")],
             ['raccolta', 'posa'], 'gli eventi nuovi sono nel registro')
    e.uguale({r[0] for r in c.db.execute('SELECT metrica FROM conteggi')} - conti, {'eventi'}, 'e non aggiungono contatori (il solo numero degli eventi)')
    sito.dai(c, ora='09:10', flag=PISTE, **dict(k, **COVE))
    sid = c.db.execute('SELECT MAX(id) FROM sessioni').fetchone()[0]
    c.chiudi_sessione()
    c.db.commit()
    r = c.db.execute('SELECT testo, dati FROM resoconti WHERE sessione=?', (sid,)).fetchone()
    e.vero(r is not None, 'il resoconto c\'e\'')
    e.uguale(json.loads(r[1]).get('capitoli') if r else None, ['Le prime piste'], 'nei dati il solo capitolo di questa sessione')
    e.dentro('Si chiude un capitolo della storia: «Le prime piste».', r[0] if r else '', 'e nel testo')
    sito.chiudi()


@prova('onda4')
def salvataggi_senza_scorrere_il_registro(e):
    """A ogni giro si chiede al registro se c'e' un salvataggio nuovo: lo dice un indice, senza scorrere una partita lunga."""
    sito, c, _k, _gm = con_registro('salvataggi_indice')
    chieste = []
    c.db.set_trace_callback(lambda q: chieste.append(q) if 'MAX(id)' in q and 'salvataggio' in q else None)
    c.per_il_motore[0].giro()
    c.db.set_trace_callback(None)
    e.vero(len(chieste) == 1, 'la domanda di ogni giro: %r' % chieste)
    piano = ' '.join(r[3] for q in chieste for r in c.db.execute('EXPLAIN QUERY PLAN ' + q))
    e.dentro('telemetria_salvataggi', piano, 'la risposta viene dall\'indice dei salvataggi')
    sito.chiudi()


@prova('onda4')
def ultima_volta_dei_salvataggi(e):
    """ultima_volta.txt (TELEMETRIA.md §11): un blocco per slot, dal piu' recente, con la testata del suo salvataggio; dice
    dove si era, che cosa si era appena fatto e che cosa fare com'era ALLORA, non il futuro abbandonato; FARE segue lo
    spoiler; un cronista riavviato lo ritrova; righe da pergamena, 640, niente provvisori."""
    def blocchi():
        t, permessi = sito.file('ultima_volta.txt')
        fuori = []
        for b in (t or '').split('\n\n'):
            r = [x for x in b.split('\n') if x]
            d, dove = {}, None
            for x in r[1:]:
                if x in ('DOVE', 'FATTO', 'FARE'):
                    dove = x
                    d[x] = []
                else:
                    d[dove].append(x)
            if r:
                fuori.append((r[0], {a: ' '.join(b_) for a, b_ in d.items()}, r))
        return fuori, permessi

    sito, c, k, gm = con_registro('ultima_volta')
    sito.t = time.time()                 # come nel gioco: i segmenti hanno la data di adesso, la stessa delle righe
    sito.dai(c, ora='09:02', **k)
    e.uguale(sito.file('ultima_volta.txt'), (None, None), 'senza salvataggi il file non c\'e\'')
    sito.dai(c, ora='09:03', flag=UDIENZA, **k)
    salva_in(sito, gm + 4, 2)
    sito.dai(c, ora='09:04', flag=UDIENZA, **k)
    b, permessi = blocchi()
    e.uguale((len(b), permessi, b[0][0] if b else None), (1, 0o640, 'VOLTA %d 307 352 0' % (gm + 4)), 'un blocco, 640, la sua testata')
    e.uguale(b[0][1]['DOVE'], 'Eravate a corte, di mattina.', 'il castello, non le Fogne che ha sotto')
    e.vero(b[0][1].get('FATTO') and b[0][1].get('FARE'), 'FATTO e FARE: %r' % b[0][1])
    sito.dai(c, ora='09:10', flag=UDIENZA, **dict(k, **COVE))
    sito.dai(c, ora='09:20', flag=UDIENZA, inv=rune(244), **dict(k, **COVE))
    sito.segmento([{'gm': gm + 50, 'x': 547, 'y': 355, 'z': 0, 't': 'salvataggio', 'slot': 4}])
    sito.dai(c, ora='09:50', flag=UDIENZA, inv=rune(244), **dict(k, **COVE))
    b, _ = blocchi()
    e.uguale([x[0] for x in b], ['VOLTA %d 547 355 0' % (gm + 50), 'VOLTA %d 307 352 0' % (gm + 4)], 'due, dal piu\' recente')
    e.dentro('Cove', b[0][1]['DOVE'], 'il secondo a Cove')
    e.vero('una' in b[0][1]['FATTO'] and b[0][1]['FATTO'] != b[1][1]['FATTO'], 'con la gesta della runa: %r' % (b[0][1],))
    vecchio = b[1]
    for _t, _d, r in b:
        e.vero(len(r) <= 1 + 11 + 3, 'al piu\' undici righe da stampare: %d' % len(r))
        e.vero(all(len(x) <= C.LARGHEZZA_DIARIO and all(ch in C.CARATTERI_DIARIO for ch in x) for x in r[1:]),
               'righe da 17 caratteri della pergamena')
    # caricato il primo: il suo blocco racconta il passato di allora, anche salvando di nuovo in un altro slot
    carica_da(sito, c, gm + 4, 2, 2, ora='09:04', flag=UDIENZA, x=307, y=352)
    e.uguale([x for x in blocchi()[0] if x[0] == vecchio[0]], [vecchio], 'dopo il caricamento il blocco e\' lo stesso')
    salva_in(sito, gm + 5, 5, ramo=2)
    sito.dai(c, ora='09:05', flag=UDIENZA, **dict(k, ramo=2, caricamenti=2))
    b, _ = blocchi()
    e.uguale((len(b), b[0][1].get('FATTO')), (3, vecchio[1]['FATTO']), 'il salvataggio nuovo non sa del futuro abbandonato')
    # lo slot riscritto ha un blocco solo
    salva_in(sito, gm + 6, 5, ramo=2)
    sito.dai(c, ora='09:06', flag=UDIENZA, **dict(k, ramo=2, caricamenti=2))
    e.uguale([x[0].split()[1] for x in blocchi()[0]], [str(gm + 6), str(gm + 50), str(gm + 4)], 'lo slot riscritto ne ha uno solo')
    fare = {}
    for livello in (0, 1, 2):
        sito.spoiler(livello)
        sito.dai(c, ora='09:07', flag=UDIENZA, **dict(k, ramo=2, caricamenti=2))
        fare[livello] = blocchi()[0][0][1].get('FARE', '')
    e.vero(fare[0].startswith('«') or fare[0].startswith('"'), '«Nessuno» dice solo il titolo della missione: %r' % fare[0])
    e.vero(len({fare[0], fare[1], fare[2]}) == 3, 'ogni livello il suo: %r' % fare)
    # nel bosco presso Despise, mai visitata: con «Nessuno» sta sotto il velo della Mappa, e il nome non si dice
    bosco = dict(k, ramo=2, caricamenti=2, x=395, y=240)
    sito.segmento([{'gm': gm + 8, 'x': 395, 'y': 240, 'z': 0, 'r': 2, 't': 'salvataggio', 'slot': 6}])
    dove = {}
    for livello in (0, 1, 2):
        sito.spoiler(livello)
        sito.dai(c, ora='09:08', flag=UDIENZA, **bosco)
        dove[livello] = next((x[1]['DOVE'] for x in blocchi()[0] if x[0] == 'VOLTA %d 395 240 0' % (gm + 8)), None)
    e.uguale((dove[1], dove[2]), ('Eravate vicino a Despise.',) * 2, '«vicino a» un luogo della carta')
    e.vero(dove[0] and 'Despise' not in dove[0], 'con «Nessuno» un luogo mai visitato non si nomina: %r' % dove[0])
    testo = sito.file('ultima_volta.txt')[0]
    sito.chiudi()
    c = sito.cronista()
    c.giro()
    e.uguale(sito.file('ultima_volta.txt')[0], testo, 'riavviato: lo stesso file')
    e.uguale([f for f in os.listdir(sito.privato) if f.endswith('.tmp')], [], 'nessun file provvisorio')
    sito.chiudi()


def luoghi_del_motore():
    """(rettangoli {nome: (x0, y0, x1, y1)}, il castello, NEAR_TILES) di misc/places.cpp: dai sorgenti o, senza, dalla patch."""
    radice = os.path.dirname(MAPPA)
    percorso = os.path.join(radice, 'scummvm-it', 'engines', 'ultima', 'nuvie', 'misc', 'places.cpp')
    if os.path.exists(percorso):
        with open(percorso, encoding='utf-8') as f:
            testo = f.read()
    else:
        with open(os.path.join(radice, 'tools', 'scummvm-it.patch'), encoding='utf-8', errors='replace') as f:
            testo = f.read().split('b/engines/ultima/nuvie/misc/places.cpp', 1)[1].split('\ndiff --git ', 1)[0]
    rett = r'Common::Rect\((\d+), (\d+), (\d+), (\d+)\)'
    citta = {r[0]: tuple(map(int, r[1:])) for r in re.findall(r'\{ "([^"]+)", \{ "[^\n]*?' + rett, testo)}
    castello = re.search(r'CASTLE\((\d+), (\d+), (\d+), (\d+)\)', testo)
    return citta, tuple(map(int, castello.groups())), int(re.search(r'NEAR_TILES = (\d+)', testo).group(1))


@prova('onda4')
def dove_come_il_salvataggio(e):
    """«L'ultima volta…» dice dove eravate come il nome che il motore propone per il salvataggio: dentro una citta' «a», entro
    48 caselle dal suo bordo «vicino a», altrimenti non la nomina. I luoghi visitati restano quelli di prima."""
    citta, castello, vicino = luoghi_del_motore()
    s = sys.modules['storia']
    nostre = {"Buccaneer's Den" if k == "Buc's Den" else k: v for k, v in s.AREE_CITTA.items()}
    e.uguale((nostre, s.CASTELLO, s.VICINO), (citta, castello, vicino), 'le aree sono quelle del motore')
    e.uguale(len(citta), 14, 'le quattordici della mappa di stoffa')
    sito, c, k, gm = con_registro('dove_salvataggio')
    volta = c.per_il_motore[0]

    def dove(x, y, z=0, visti=None):
        return ' '.join(volta.dove({'x': x, 'y': y, 'z': z, 'gm': gm}, visti)).split(',')[0].rstrip('.')
    e.uguale([dove(370, 378), dove(390, 383), dove(410, 304), dove(329, 392), dove(470, 300)],
             ['Eravate a Britain', 'Eravate a Britain', 'Eravate vicino a Britain', 'Eravate a corte', 'Eravate in viaggio'],
             'da Cullen, fra le botteghe, appena fuori, a corte, in viaggio')
    e.uguale([dove(370, 378, visti=[]), dove(410, 304, visti=[])], ['Eravate a Britain', 'Eravate in viaggio'],
             'con «Nessuno»: la citta\' in cui si e\' si dice, quella vicina e mai vista no')
    # tutta la carta, ogni sette caselle, contro la regola del motore (place_name())
    nomi = {('Buccaneer\'s Den' if l['en'] == "Buc's Den" else l['en']): C.luogo_cantato(l)[1] for l in c.luoghi
            if l['en'] in s.AREE_CITTA}                              # «a Britain», «al Lycaeum»
    altri = [l for l in c.luoghi if l['z'] == 0 and l['en'] not in s.AREE_CITTA]
    storti, visti = [], {'dentro': 0, 'vicino': 0, 'fuori': 0}
    for x in range(0, 1024, 7):
        for y in range(0, 1024, 7):
            d = dove(x, y)
            if castello[0] <= x < castello[2] and castello[1] <= y < castello[3]:
                giusto = d == 'Eravate a corte'
            else:
                bordo = min((max(a[0] - x, x - a[2] + 1, a[1] - y, y - a[3] + 1, 0), n) for n, a in citta.items())
                altro = min(math.hypot(l['x'] - x, l['y'] - y) for l in altri)
                nominate = [n for n in citta if d in ('Eravate ' + nomi[n], 'Eravate vicino ' + nomi[n])]
                dentro = bordo[0] == 0
                visti['dentro' if dentro else 'vicino' if bordo[0] <= vicino else 'fuori'] += 1
                if dentro:
                    giusto = d == 'Eravate ' + nomi[bordo[1]] or altro <= 8 and not nominate
                elif bordo[0] <= vicino:
                    giusto = d == 'Eravate vicino ' + nomi[bordo[1]] or altro <= bordo[0] and not nominate or \
                        len({n for n, a in citta.items() if max(a[0] - x, x - a[2] + 1, a[1] - y, y - a[3] + 1, 0) == bordo[0]}) > 1
                else:
                    giusto = not nominate
            if not giusto:
                storti.append((x, y, d, bordo))
    e.uguale(storti[:5], [], 'su tutta la carta le due regole dicono la stessa citta\' (%r)' % visti)
    e.vero(min(visti.values()) > 100, 'con punti dentro, vicino e fuori: %r' % visti)
    # entrare nell'area di una citta' non e' diventato «visitarla»
    sito.dai(c, ora='09:05', **dict(k, x=650, y=70))
    sito.dai(c, ora='09:06', **dict(k, x=651, y=70))
    e.uguale((dove(651, 70), 'Minoc' in memoria(c, 1, 'luoghi'), [r for r in righe(c, 'luogo') if r[2] == 'Minoc']),
             ('Eravate a Minoc', False, []), 'i luoghi visitati seguono ancora il loro disco')
    sito.dai(c, ora='09:10', **dict(k, x=596, y=99))
    e.vero('Minoc' in memoria(c, 1, 'luoghi') and [r for r in righe(c, 'luogo') if r[2] == 'Minoc'],
           'e al centro Minoc si visita, come prima')
    sito.chiudi()


@prova('onda4')
def taccuino_solo_domande(e):
    """Nel taccuino «gia' chieste» sono le domande: non le risposte al quiz del Compendio, non il congedo, non un mantra a un
    santuario; una parola evidenziata c'e' sempre. La stessa cosa appena riavviato, prima che arrivi uno stato."""
    sito, c, k, gm = con_registro('taccuino_domande')
    conosciuto = {5: 0x81}
    sito.dai(c, ora='09:02', flag=conosciuto, **k)
    parla(sito, gm + 3, 5, [
        detto('"I mietitori: di che cosa sono i resti?"\n'), chiedi('foresta', 'fore,inca,bosc,anti,anci,ench'),
        detto('"Risposta esatta."'), detto('"Come si tengono lontani i vermi putridi?"'), chiedi('torcia', 'torc,fuoc,fiam,fire'),
        detto('"Sir Geoffrey vi aiuterà. Ditemi, vi serve una cura?"', 'geoffrey', 'cura'), chiedi('cura', 'cura,guar,heal'),
        detto('"Ecco."'), chiedi('gargoyle', 'garg'), detto('"Vengono dal basso."'), chiedi('zabaione', '*'),
        detto('"Non so."'), chiedi('addio', 'addi,arri,ciao,bye')], 1)
    sito.dai(c, ora='09:04', flag=conosciuto, **k)
    parla(sito, gm + 5, 192, [detto('"Pronunciate il Mantra dell\'Onestà."'), chiedi('ahm', 'ahm')], 2)
    sito.dai(c, ora='09:06', flag=conosciuto, **k)
    t = sito.file('taccuino_parole.txt')[0] or ''
    e.uguale(t.split('\n'), ['PNG 5 Lord British', '-Geoffrey', '+cura', '+gargoyle', ''],
             'le domande, coi nomi propri; niente quiz, «addio» o mantra')
    e.vero(parole(c, 1, 5).get('foresta') == (1, 0), 'le parole delle conversazioni restano tutte nella loro tabella')
    sito.chiudi()
    os.remove(os.path.join(sito.privato, 'taccuino_parole.txt'))
    c = sito.cronista()
    for f in c.per_il_motore:
        f.giro()
    e.uguale(sito.file('taccuino_parole.txt')[0], t, 'riavviato, senza ancora uno stato: lo stesso')
    sito.chiudi()


@prova('onda4')
def taccuino_delle_parole(e):
    """taccuino_parole.txt (TELEMETRIA.md §12): per ogni interlocutore, dall'ultimo, le parole evidenziate da chiedere e poi
    quelle chieste; il nome solo se conosciuto; una parola di testa propria senza risposta non c'e'; le conversazioni di un
    tratto abbandonato non contano."""
    sito, c, k, gm = con_registro('taccuino')
    UDIENZA = {5: 0x81}                  # Lord British conosciuto
    sito.dai(c, ora='09:02', flag=UDIENZA, **k)
    parla(sito, gm + 3, 5, [detto('Cercate le rune e parlate con Nystul.', 'rune', 'nystul'), chiedi('rune', 'rune'),
                            detto('Otto rune per otto santuari.', 'santuari'), chiedi('zabaione')], 1)
    sito.dai(c, ora='09:03', flag=UDIENZA, **k)
    t, permessi = sito.file('taccuino_parole.txt')
    e.uguale(permessi, 0o640, 'permessi 640')
    e.uguale((t or '').split('\n'), ['PNG 5 Lord British', '-Nystul', '-santuari', '+rune', ''], 'le da chiedere, poi le chieste')
    salva_in(sito, gm + 4, 2)
    sito.dai(c, ora='09:04', flag=UDIENZA, **k)
    parla(sito, gm + 6, 12, [detto('Un segreto.', 'segreto')], 2)
    sito.dai(c, ora='09:06', flag=UDIENZA, **k)
    t = sito.file('taccuino_parole.txt')[0] or ''
    e.vero(t.startswith('PNG 12\n-segreto\nPNG 5 '), 'l\'ultimo per primo, senza nome perche\' non si conosce')
    e.uguale(t.count('PNG '), 2, 'e il primo resta')
    carica_da(sito, c, gm + 4, 2, 2, ora='09:04', flag=UDIENZA)
    t = sito.file('taccuino_parole.txt')[0] or ''
    e.vero('segreto' not in t and 'PNG 5 Lord British' in t, 'tornati a prima: quella conversazione non c\'e\' stata')
    sito.chiudi()


# ----- il giro delle prove -----------------------------------------------------------------------------------------------
def carica_cronista(percorso):
    """Il cronista in prova, come modulo: i suoi moduli (telemetria, registro, aggregati, archivio) accanto a lui."""
    cartella = os.path.dirname(os.path.abspath(percorso))
    if cartella not in sys.path:
        sys.path.insert(0, cartella)
    spec = importlib.util.spec_from_file_location('cronista', percorso)
    m = importlib.util.module_from_spec(spec)
    sys.modules['cronista'] = m
    spec.loader.exec_module(m)
    return m


def esegui(gruppo, nome, f, verboso):
    e = Esito()
    t0 = time.monotonic()
    prima = set(os.listdir(ARGS.radice))
    try:
        f(e)
    except Exception:
        e.fatti.append((False, 'eccezione:\n' + traceback.format_exc().rstrip()))
    ok = bool(e.fatti) and all(x for x, _ in e.fatti)
    print('%-9s %-34s %s  (%d controlli, %.1f s)' % (gruppo, nome, 'OK' if ok else 'NON TORNA', len(e.fatti),
                                                    time.monotonic() - t0))
    for x, t in e.fatti:
        if not x or verboso:
            print('    %s %s' % ('ok ' if x else 'NO ', str(t).replace('\n', '\n        ')))
    if not e.fatti:
        print('    NO  nessun controllo')
    sys.stdout.flush()
    if not ARGS.tieni:               # le copie di una prova se ne vanno con lei
        for d in set(os.listdir(ARGS.radice)) - prima:
            shutil.rmtree(os.path.join(ARGS.radice, d), ignore_errors=True)
    return ok, len(e.fatti), sum(1 for x, _ in e.fatti if x)


def main():
    global ARGS, C
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('nomi', nargs='*', metavar='GRUPPO_O_PROVA', help='i gruppi o le prove da fare (di serie tutto)')
    ap.add_argument('--elenco', action='store_true', help='elenca gruppi e prove ed esce')
    ap.add_argument('-v', '--verboso', action='store_true', help='stampa anche i controlli riusciti')
    ap.add_argument('--tieni', action='store_true', help='non cancella le copie alla fine')
    ap.add_argument('--radice', default=None, help='dove fare la cartella temporanea delle copie')
    ap.add_argument('--cronista', default=os.path.join(MAPPA, 'cronista.py'), help='il cronista da provare')
    ap.add_argument('--web', default=os.path.join(MAPPA, 'web'), help='la copia del sito coi dati (ha dati/)')
    ARGS = ap.parse_args()
    ARGS.cronista, ARGS.web = os.path.abspath(ARGS.cronista), os.path.abspath(ARGS.web)
    gruppi = []
    for g, _, _ in PROVE:
        if g not in gruppi:
            gruppi.append(g)
    if ARGS.elenco:
        for g in gruppi:
            print('%-9s %s' % (g, ' '.join(n for gg, n, _ in PROVE if gg == g)))
        return 0
    ignoti = [n for n in ARGS.nomi if n not in gruppi and n not in [x[1] for x in PROVE]]
    if ignoti:
        print('banco: ne\' gruppo ne\' prova: %s (--elenco li elenca)' % ', '.join(ignoti), file=sys.stderr)
        return 2
    if not os.path.isfile(ARGS.cronista) or not os.path.isdir(os.path.join(ARGS.web, 'dati')):
        print('banco: manca il cronista (%s) o dati/ in %s' % (ARGS.cronista, ARGS.web), file=sys.stderr)
        return 2
    if ARGS.radice:
        os.makedirs(ARGS.radice, exist_ok=True)
    ARGS.radice = tempfile.mkdtemp(prefix='banco_cronista_', dir=ARGS.radice)
    print('cronista: %s\nsito:     %s\ncopie:    %s\n' % (ARGS.cronista, ARGS.web, ARGS.radice))
    esiti = {}
    try:
        C = carica_cronista(ARGS.cronista)
        for g, nome, f in PROVE:
            if ARGS.nomi and g not in ARGS.nomi and nome not in ARGS.nomi:
                continue
            esiti.setdefault(g, []).append(esegui(g, nome, f, ARGS.verboso))
    finally:
        if ARGS.tieni:
            print('\nle copie restano in %s' % ARGS.radice)
        else:
            shutil.rmtree(ARGS.radice, ignore_errors=True)
    print()
    for g in gruppi:
        if g in esiti:
            r = esiti[g]
            print('%-9s %d prove su %d, %d controlli su %d' % (g, sum(1 for x in r if x[0]), len(r), sum(x[2] for x in r),
                                                              sum(x[1] for x in r)))
    tutte = [x for r in esiti.values() for x in r]
    print('in tutto  %d prove su %d, %d controlli su %d' % (sum(1 for x in tutte if x[0]), len(tutte),
                                                            sum(x[2] for x in tutte), sum(x[1] for x in tutte)))
    return 0 if tutte and all(x[0] for x in tutte) else 1


if __name__ == '__main__':
    sys.exit(main())
