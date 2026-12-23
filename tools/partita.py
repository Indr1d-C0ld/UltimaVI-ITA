#!/usr/bin/env python3
"""La propria partita in un archivio solo: per tenerne una copia, o per portarla su un altro computer.

    python3 tools/partita.py esporta [DOVE]        la mette in ~/.local/share/ultima6-ita/copie/, col giorno e l'ora nel nome
                                                   (DOVE: un altro file .tar.gz, o una cartella)
    python3 tools/partita.py esporta --senza-schermate
    python3 tools/partita.py elenca                le copie che ci sono
    python3 tools/partita.py elenca ARCHIVIO       che cosa c'e' dentro, e se e' intero
    python3 tools/partita.py importa ARCHIVIO      la rimette nel sito e fra i salvataggi: solo se qui non c'e' ancora
                                                   una partita
    python3 tools/partita.py importa ARCHIVIO --sostituisci
                                                   al posto di quella che c'e', che prima finisce da se' fra le copie

Che cosa contiene: la cronaca (diario, missioni, traguardi), gli appunti e i disegni della Mappa, le preferenze, i
ritratti personali, le schermate, i salvataggi della ScummVM italiana e le sue impostazioni (senza i percorsi della
macchina). Non contiene il gioco, ne' cio' che si rifa' da se' (stato dal vivo, registri, indice dei salvataggi).
Dentro ci sono i nomi, gli appunti e le schermate di chi gioca: e' una cosa privata.

A gioco aperto si rifiuta. Un archivio non si crede sulla parola: si accettano solo file normali, con i nomi che il
sito usa e uguali al manifesto (misura e SHA-256), i database devono essere interi e con le tabelle del sito, e un
archivio fatto da una versione piu' nuova di questa si rifiuta (prima tools/aggiorna.sh). Se qualcosa non torna non si
tocca niente. Uscite: 0 fatto, 1 errore o rifiuto, 2 argomenti sbagliati.

Il sito e' U6_SITO (di serie sito/ nel progetto), o --sito. I salvataggi e le impostazioni stanno dove li mette gioca.sh:
la cartella propria della ScummVM italiana, U6_DATI (di serie ~/.local/share/ultima6-ita), con dentro salvataggi/ e
scummvm.ini. Se il gioco non e' ancora partito da quando c'e' quella cartella, i salvataggi si leggono da quella comune
di prima, che non si tocca mai. --salvataggi (o SCUMMVM_SAVEPATH) ne da' un'altra.
"""
import argparse
import contextlib
import datetime
import fcntl
import hashlib
import itertools
import json
import os
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
import tarfile
import tempfile
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'mappa'))
sys.dont_write_bytecode = True
import versione      # noqa: E402
import salvataggi    # noqa: E402

# la cartella propria della ScummVM italiana, come la calcola gioca.sh. Anche le copie stanno li', fuori dal progetto:
# restano se lo si cancella, e non possono finire in un commit
DATI = os.path.abspath(os.environ.get('U6_DATI') or os.path.join(
    os.environ.get('XDG_DATA_HOME') or os.path.expanduser('~/.local/share'), 'ultima6-ita'))
COPIE = os.path.join(DATI, 'copie')
FORMATO = 1
MANIFESTO = 'MANIFESTO.json'
MAX_MANIFESTO = 64 << 20
MAX_FILE = 2 << 30
MAX_TOTALE = 16 << 30
MAX_VOCI = 200000

# di privato/ non si esporta cio' che si rifa' da se' o che vale solo per questa macchina
ESCLUSI = re.compile(r'(\.htaccess|vivo\.json|cronista\.(stato|lock|log.*)|servi\.log.*|salvataggi(/.*)?|ritratti/stato\.json'
                     r'|(.*/)?\.[^/]*|.*\.(tmp|nuovo|lock)|.*\.sqlite-(wal|shm|journal))\Z')
# importando, di privato/ restano al loro posto solo questi: lo stato dal vivo della partita di prima, se restasse, il
# cronista lo prenderebbe per una partita nuova
RESTANO = re.compile(r'(\.htaccess|cronista\.(lock|log.*)|servi\.log.*|\.importa-.*)\Z')
# e questi sono i nomi che un archivio puo' portare: niente che un server web eseguirebbe, niente file nascosti
AMMESSI = [re.compile(x + r'\Z') for x in (
    r'privato/[a-z_]+\.(sqlite|json|txt)',
    r'privato/(appunti|ritratti|schermate|conversazioni|telemetria|archivio)(/[A-Za-z0-9][A-Za-z0-9_.-]*)*/'
    r'[A-Za-z0-9][A-Za-z0-9_-]*(\.[A-Za-z0-9_-]+)*\.(sqlite|json|jsonl|gz|png|jpg|webp|txt)',
    r'privato/telemetria/(interruttore|preferenze)',
    r'scummvm/ultima6(-[0-9]+)?\.[0-9]{3}',
    r'scummvm/scummvm\.ini')]
DATABASE = ('cronaca.sqlite', 'appunti/appunti.sqlite')
IMMAGINI = {'.png': b'\x89PNG\r\n\x1a\n', '.jpg': b'\xff\xd8\xff', '.webp': b'RIFF'}
# le tabelle che la cronaca deve avere per essere quella del cronista
TABELLE_CRONACA = {'partite': {'id', 'avatar'}, 'eventi': {'id', 'partita', 'tipo'}}


class Errore(Exception):
    pass


# ----- dove stanno le cose ------------------------------------------------------------------------------------------
class Luoghi:
    def __init__(self, sito=None, cartella=None):
        self.sito = os.path.abspath(sito or os.environ.get('U6_SITO') or os.path.join(ROOT, 'sito'))
        self.privato = os.path.join(self.sito, 'privato')
        sua = cartella or os.environ.get('SCUMMVM_SAVEPATH')
        self.salvataggi = salvataggi.espandi(sua) if sua else os.path.join(DATI, 'salvataggi')
        self.ini = os.path.join(DATI, 'scummvm.ini')
        # gioca.sh, al primo avvio con la cartella propria, vi copia i salvataggi di quella comune e lascia .copiati
        self.segno = None if sua else os.path.join(self.salvataggi, '.copiati')
        self.di_prima = None
        if self.segno and not os.path.exists(self.segno):
            self.di_prima = salvataggi.cartella_scummvm('/nessun-progetto', self.sito)

    def file_salvataggi(self):
        """I salvataggi di chi gioca: {nome: percorso}. Quelli della cartella comune di prima, se gioca.sh deve ancora
        copiarli, col nome che darebbe lui (ultima6-1.003 diventa ultima6.003); vincono quelli della cartella propria."""
        fuori = {}
        for cartella in (self.di_prima, self.salvataggi):
            for p in salvataggi.salvataggi_scummvm(cartella) if cartella else ():
                nome = os.path.basename(p)
                fuori[('ultima6.' + nome.rsplit('.', 1)[1]) if cartella == self.di_prima else nome] = p
        return fuori

    def c_e_una_partita(self):
        """Che cosa andrebbe perso importando qui, a parole (lista vuota: niente)."""
        fuori = []
        n = partite_in(os.path.join(self.privato, 'cronaca.sqlite'))
        if n < 0:
            fuori.append('una cronaca che non si legge')
        elif n:
            fuori.append('una cronaca con %d partit%s' % (n, 'a' if n == 1 else 'e'))
        if os.path.lexists(os.path.join(self.privato, 'appunti', 'appunti.sqlite')):
            fuori.append('degli appunti')
        k = len(self.file_salvataggi())
        if k:
            fuori.append('%d salvatagg%s' % (k, 'io' if k == 1 else 'i'))
        return fuori


def partite_in(percorso):
    """Quante partite ha una cronaca; 0 se non c'e' o e' vuota; -1 (cioe' «qualcosa c'e'») se non si legge."""
    if not os.path.isfile(percorso) or os.path.getsize(percorso) == 0:
        return 0
    try:
        with contextlib.closing(sqlite3.connect('file:%s?mode=ro' % urllib.parse.quote(percorso), uri=True)) as db:
            return db.execute('SELECT count(*) FROM partite').fetchone()[0]
    except sqlite3.Error:
        return -1


@contextlib.contextmanager
def fermo(luoghi):
    """Il gioco e il cronista devono essere chiusi, e restarlo finche' si copia: gli stessi lucchetti di gioca.sh (la
    cartella della build) e del cronista (privato/cronista.lock)."""
    presi = []
    try:
        for p, chi in ((os.path.join(ROOT, 'build', 'ul6'), 'Ultima VI e\' aperto (gioca.sh o avvia.sh): chiudi il gioco'),
                       (os.path.join(luoghi.privato, 'cronista.lock'), 'il cronista sta ancora scrivendo: aspetta che finisca')):
            if not os.path.exists(p):
                continue
            fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
            presi.append(fd)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                raise Errore('%s, e rilancia' % chi)
        yield
    finally:
        for fd in presi:
            os.close(fd)


def sha256(percorso):
    h = hashlib.sha256()
    with open(percorso, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def peso(n):
    return '%d KB' % max(1, n >> 10) if n < 1 << 20 else '%.1f MB' % (n / (1 << 20))


# ----- esporta --------------------------------------------------------------------------------------------------------
def copia_file(sorgente, dest):
    """Un file normale, senza seguire collegamenti ne' bloccarsi su una FIFO; False se non e' un file normale."""
    try:
        fd = os.open(sorgente, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    except OSError:
        return False
    with os.fdopen(fd, 'rb') as f:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return False
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, 'wb') as g:
            shutil.copyfileobj(f, g, 1 << 20)
        t = os.fstat(fd).st_mtime_ns        # la data resta: l'Archivio ordina anche per quella
        os.utime(dest, ns=(t, t))
    return True


def copia_cronaca(sorgente, dest):
    """L'API di backup di SQLite: una copia coerente e senza giornali accanto."""
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with contextlib.closing(sqlite3.connect('file:%s?mode=ro' % urllib.parse.quote(sorgente), uri=True, timeout=30)) as s, \
            contextlib.closing(sqlite3.connect(dest)) as d:
        s.backup(d)
        ok = d.execute('PRAGMA quick_check(1)').fetchone()[0]
    if ok != 'ok':
        raise Errore('la cronaca e\' rovinata (%s): non la esporto' % ok)


def copia_appunti(privato, dest):
    """Gli appunti li scrive il server web: si copiano come byte, coi lucchetti di SQLite, come fa il cronista."""
    import cronista
    try:
        dfd, fd = cronista.apri_appunti(privato)
        if fd is None:
            return
        try:
            dati = cronista.copia_appunti(dfd, fd)
        finally:
            os.close(fd)
            os.close(dfd)
        cronista.apri_copia(dati).close()
    except cronista.AppuntiIlleggibili as e:
        raise Errore('appunti: %s' % e)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, 'wb') as f:
        f.write(dati)


def ini_senza_percorsi(testo):
    """La configurazione di ScummVM senza cio' che vale per una macchina sola: i percorsi (savepath, themepath, ultime
    cartelle aperte...) e la misura della finestra (last_window_*). Un valore relativo resta, anche con una barra: lo
    shader e' «interpolation/sharp-bilinear-simple.glslp», dentro i dati di ScummVM."""
    fuori = []
    for r in testo.splitlines():
        k, uguale, v = r.partition('=')
        k, v = k.strip().lower(), v.strip()
        if uguale and not r.startswith(('#', '[')) and (
                'path' in k or k.startswith('last_window') or v.startswith(('/', '~')) or '\\' in v or '://' in v):
            continue
        fuori.append(r)
    return '\n'.join(fuori) + '\n'


SLOT = re.compile(r'^u6it_journey_slot=(\d{1,3})[ \t]*\n?', re.M)
EROE_NUOVO = re.compile(r'^newgame=.*\n?', re.M)
BERSAGLIO = re.compile(r'^\[ultima6\][ \t]*\n(?:(?!\[).*(?:\n|\Z))*', re.M)      # la sezione [ultima6], fino alla prossima


def ini_per_riprendere(testo, archivio, salvataggi_nuovi):
    """La configurazione che c'e', perche' «Riprendi il viaggio» apra la partita importata e non quella sostituita. In
    [ultima6]: lo slot da cui riparte (u6it_journey_slot) e' quello dell'archivio, o nessuno se l'archivio non ce l'ha o
    quel salvataggio non c'e' (il motore va per data); via newgame=true, l'eroe creato qui e mai salvato, che il motore
    farebbe cominciare prima di guardare i salvataggi."""
    m = SLOT.search(archivio)

    def sezione(s):
        s = EROE_NUOVO.sub('', SLOT.sub('', s.group(0)))
        if m and 'ultima6.%03d' % int(m.group(1)) in salvataggi_nuovi:
            s = s.replace('\n', '\nu6it_journey_slot=%d\n' % int(m.group(1)), 1)
        return s
    return BERSAGLIO.sub(sezione, testo, count=1)


def prepara(luoghi, cartella, schermate=True):
    """Copia la partita in cartella e rende il manifesto."""
    saltati = []
    for base, dirs, files in os.walk(luoghi.privato):
        rel = os.path.relpath(base, luoghi.privato)
        rel = '' if rel == '.' else rel + '/'
        for d in list(dirs):
            if os.path.islink(os.path.join(base, d)):
                saltati.append(rel + d)
        dirs[:] = sorted(d for d in dirs if not os.path.islink(os.path.join(base, d)) and not ESCLUSI.match(rel + d)
                         and (schermate or rel + d != 'schermate'))
        for f in sorted(files):
            r = rel + f
            if ESCLUSI.match(r):
                continue
            if not ammesso('privato/' + r) or (r.endswith('.sqlite') and r not in DATABASE):
                saltati.append(r)
                continue
            dest = os.path.join(cartella, 'privato', r)
            if r == 'cronaca.sqlite':
                if os.path.getsize(os.path.join(base, f)):
                    copia_cronaca(os.path.join(base, f), dest)
            elif r == 'appunti/appunti.sqlite':
                copia_appunti(luoghi.privato, dest)
            elif not copia_file(os.path.join(base, f), dest):
                saltati.append(r)
    for nome, p in luoghi.file_salvataggi().items():
        if not copia_file(p, os.path.join(cartella, 'scummvm', nome)):
            saltati.append(p)
    if os.path.isfile(luoghi.ini):
        with open(luoghi.ini, encoding='utf-8', errors='surrogateescape') as f:
            testo = ini_senza_percorsi(f.read())
        os.makedirs(os.path.join(cartella, 'scummvm'), exist_ok=True)
        with open(os.path.join(cartella, 'scummvm', 'scummvm.ini'), 'w', encoding='utf-8', errors='surrogateescape') as f:
            f.write(testo)
    file = {}
    for base, _, files in os.walk(cartella):
        for f in files:
            p = os.path.join(base, f)
            file[os.path.relpath(p, cartella)] = {'byte': os.path.getsize(p), 'sha256': sha256(p)}
    file = dict(sorted(file.items()))
    m = {'programma': 'ultima6-ita', 'formato': FORMATO, 'versione': versione.leggi(),
         'creata': datetime.datetime.now().astimezone().replace(microsecond=0).isoformat(),
         'schermate': schermate, 'riassunto': riassunto(cartella, file), 'file': file}
    return m, saltati


def riassunto(cartella, file):
    r = {'partite': [], 'salvataggi': sum(1 for k in file if k.startswith('scummvm/ultima6')),
         'schermate': sum(1 for k in file if k.startswith('privato/schermate/') and '/miniature/' not in k),
         'appunti': 'privato/appunti/appunti.sqlite' in file, 'byte': sum(v['byte'] for v in file.values())}
    p = os.path.join(cartella, 'privato', 'cronaca.sqlite')
    if os.path.exists(p):
        with contextlib.closing(sqlite3.connect('file:%s?mode=ro' % urllib.parse.quote(p), uri=True)) as db:
            for i, nome in db.execute('SELECT id, avatar FROM partite ORDER BY id'):
                n = db.execute('SELECT count(*) FROM eventi WHERE partita=?', (i,)).fetchone()[0]
                r['partite'].append({'avatar': str(nome)[:40], 'eventi': n})
    return r


def a_parole(m):
    r = m['riassunto']
    pezzi = ['%s (%d righe di diario)' % (p['avatar'], p['eventi']) for p in r['partite']] or ['nessuna partita nella cronaca']
    return '%s; %d salvatagg%s, %d schermat%s%s; %s' % (
        ', '.join(pezzi), r['salvataggi'], 'io' if r['salvataggi'] == 1 else 'i', r['schermate'],
        'a' if r['schermate'] == 1 else 'e', ', appunti' if r['appunti'] else '', peso(r['byte']))


def nome_nuovo(cartella):
    base = 'u6-partita-' + datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')
    n, p = 1, os.path.join(cartella, base + '.tar.gz')
    while os.path.lexists(p):
        n += 1
        p = os.path.join(cartella, '%s_%d.tar.gz' % (base, n))
    return p


def esporta(luoghi, dove=None, schermate=True):
    """Scrive l'archivio e rende il suo percorso (None se non c'e' niente da esportare). Vuole fermo()."""
    if not dove:
        os.makedirs(COPIE, mode=0o700, exist_ok=True)
        dove = nome_nuovo(COPIE)
    elif os.path.isdir(dove):
        dove = nome_nuovo(dove)
    elif not dove.endswith(('.tar.gz', '.tgz')):
        raise Errore('%s: serve una cartella che esiste, o un nome che finisce con .tar.gz' % dove)
    elif os.path.lexists(dove):
        raise Errore('%s c\'e\' gia\': non lo sovrascrivo' % dove)
    dove = os.path.abspath(dove)
    if not os.path.isdir(os.path.dirname(dove)):
        raise Errore('la cartella %s non esiste' % os.path.dirname(dove))
    with tempfile.TemporaryDirectory(prefix='.u6-esporta-', dir=os.path.dirname(dove)) as t:
        cartella = os.path.join(t, 'partita')
        os.mkdir(cartella)
        m, saltati = prepara(luoghi, cartella, schermate)
        if not m['riassunto']['partite'] and not m['riassunto']['salvataggi'] and not m['riassunto']['appunti']:
            return None, m, saltati
        with open(os.path.join(cartella, MANIFESTO), 'w', encoding='utf-8') as f:
            json.dump(m, f, ensure_ascii=False, indent=1)

        def anonimo(i):
            i.uid = i.gid = 0
            i.uname = i.gname = ''
            i.mode = 0o600
            return i
        tmp = os.path.join(t, 'archivio')
        with tarfile.open(tmp, 'w:gz', format=tarfile.PAX_FORMAT) as tar:
            for nome in [MANIFESTO] + list(m['file']):
                tar.add(os.path.join(cartella, nome), nome, recursive=False, filter=anonimo)
        with contextlib.suppress(OSError):      # una chiavetta FAT non ha permessi
            os.chmod(tmp, 0o600)
        # riletto da capo, come lo rileggera' chi importa
        with tempfile.TemporaryDirectory(prefix='.u6-rilegge-', dir=os.path.dirname(dove)) as v:
            apri_archivio(tmp, v)
        if os.path.lexists(dove):
            raise Errore('%s c\'e\' gia\': non lo sovrascrivo' % dove)
        os.rename(tmp, dove)
    return dove, m, saltati


# ----- un archivio, senza fidarsi ----------------------------------------------------------------------------------------
def ammesso(nome):
    return len(nome) < 400 and '..' not in nome and any(x.match(nome) for x in AMMESSI)


def leggi_manifesto(tar):
    """La prima voce dell'archivio dev'essere il manifesto."""
    i = tar.next()
    if i is None or i.name != MANIFESTO or not i.isreg() or i.size > MAX_MANIFESTO:
        raise Errore('non e\' un archivio di partita.py (manca il manifesto)')
    try:
        m = json.loads(tar.extractfile(i).read().decode('utf-8'))
        if m['programma'] != 'ultima6-ita':
            raise Errore('non e\' un archivio di partita.py')
        if not isinstance(m['formato'], int) or m['formato'] > FORMATO \
                or numeri(m['versione']) > numeri(versione.leggi()):
            raise Errore('l\'archivio e\' della versione %s, piu\' nuova di questa (%s): prima aggiorna il progetto '
                         '(tools/aggiorna.sh --pull)' % (str(m['versione'])[:20], versione.leggi()))
        for nome, v in m['file'].items():
            if not ammesso(nome):
                raise Errore('l\'archivio porta un file che una partita non ha: %r' % nome[:100])
            if not (isinstance(v['byte'], int) and 0 <= v['byte'] <= MAX_FILE
                    and re.fullmatch(r'[0-9a-f]{64}', v['sha256'])):
                raise ValueError(nome)
        if len(m['file']) > MAX_VOCI or sum(v['byte'] for v in m['file'].values()) > MAX_TOTALE:
            raise Errore('l\'archivio e\' troppo grande per essere una partita')
        r = m['riassunto']
        a_parole({'riassunto': {'partite': [{'avatar': str(p['avatar']), 'eventi': int(p['eventi'])} for p in r['partite']],
                                'salvataggi': int(r['salvataggi']), 'schermate': int(r['schermate']),
                                'appunti': bool(r['appunti']), 'byte': int(r['byte'])}})
        str(m['creata'])
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        raise Errore('il manifesto dell\'archivio e\' guasto (%s)' % type(e).__name__)
    return m


def numeri(v):
    if not versione.FORMA.match(str(v)):
        raise ValueError(v)
    return tuple(int(x) for x in v.split('.'))


def apri_archivio(percorso, cartella):
    """Estrae l'archivio in cartella, controllando ogni voce contro il manifesto e ogni contenuto; rende il manifesto."""
    try:
        with tarfile.open(percorso, 'r:gz') as tar:
            m = leggi_manifesto(tar)
            mancano = dict(m['file'])
            for i in itertools.islice(tar, 1, None):      # il giro ricomincia dal manifesto, gia' letto
                v = mancano.pop(i.name, None)
                if v is None:
                    raise Errore('l\'archivio ha una voce che non e\' nel manifesto, o doppia: %r' % i.name[:100])
                if not i.isreg() or i.size != v['byte']:
                    raise Errore('%s: non e\' il file che dice il manifesto' % i.name)
                dest = os.path.join(cartella, i.name)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                h = hashlib.sha256()
                s = tar.extractfile(i)
                with open(dest, 'xb') as f:
                    for b in iter(lambda: s.read(1 << 20), b''):
                        h.update(b)
                        f.write(b)
                with contextlib.suppress(OSError, OverflowError, ValueError):
                    os.utime(dest, (i.mtime, i.mtime))
                if h.hexdigest() != v['sha256']:
                    raise Errore('%s: e\' rovinato (lo SHA-256 non e\' quello del manifesto)' % i.name)
            if mancano:
                raise Errore('all\'archivio mancano %d file (il primo: %s)' % (len(mancano), sorted(mancano)[0]))
    except (tarfile.TarError, EOFError, OSError, sqlite3.Error) as e:
        raise Errore('%s non si legge: %s' % (percorso, e))
    controlla_contenuti(cartella, m)
    return m


def controlla_contenuti(cartella, m):
    for nome in m['file']:
        p = os.path.join(cartella, nome)
        est = os.path.splitext(nome)[1]
        if est in IMMAGINI:
            with open(p, 'rb') as f:
                if not f.read(16).startswith(IMMAGINI[est]):
                    raise Errore('%s: non e\' un\'immagine' % nome)
        elif est == '.json' and not nome.startswith(('privato/conversazioni/', 'privato/telemetria/')):
            try:
                with open(p, encoding='utf-8') as f:
                    json.load(f)
            except (ValueError, RecursionError):
                raise Errore('%s: non e\' JSON' % nome)
        elif est == '.sqlite' and nome[len('privato/'):] not in DATABASE:
            raise Errore('l\'archivio porta un database che il sito non ha: %s' % nome)
    p = os.path.join(cartella, 'privato', 'appunti', 'appunti.sqlite')
    if os.path.exists(p):
        import cronista
        try:
            with open(p, 'rb') as f:
                cronista.apri_copia(f.read(cronista.MAX_APPUNTI + 1)).close()
        except cronista.AppuntiIlleggibili as e:
            raise Errore('gli appunti dell\'archivio non vanno bene: %s' % e)
    p = os.path.join(cartella, 'privato', 'cronaca.sqlite')
    if os.path.exists(p):
        controlla_cronaca(p)


def controlla_cronaca(p):
    """Intera, con le tabelle del cronista, e senza viste, trigger o tabelle virtuali (il cronista non ne crea)."""
    with open(p, 'rb') as f:
        testa = f.read(20)
    if testa[:16] != b'SQLite format 3\x00':
        raise Errore('la cronaca dell\'archivio non e\' un database SQLite')
    try:
        with contextlib.closing(sqlite3.connect('file:%s?mode=ro&immutable=1' % urllib.parse.quote(p), uri=True)) as db:
            db.execute('PRAGMA trusted_schema = OFF')
            for tipo, nome, sql in db.execute('SELECT type, name, sql FROM sqlite_master').fetchall():
                if tipo not in ('table', 'index') or ' '.join(str(sql or '').split()).upper().startswith('CREATE VIRTUAL'):
                    raise Errore('la cronaca dell\'archivio ha %s «%s», che il cronista non crea' % (tipo, str(nome)[:60]))
            for t, colonne in TABELLE_CRONACA.items():
                if not colonne <= {r[1] for r in db.execute('PRAGMA table_info(%s)' % t)}:
                    raise Errore('la cronaca dell\'archivio non ha la tabella «%s» del cronista' % t)
            ok = db.execute('PRAGMA quick_check(1)').fetchone()[0]
            if ok != 'ok':
                raise Errore('la cronaca dell\'archivio e\' rovinata (%s)' % ok)
    except sqlite3.Error as e:
        raise Errore('la cronaca dell\'archivio non si legge (%s)' % e)


# ----- importa --------------------------------------------------------------------------------------------------------
def permessi(privato):
    """Come li mette mappa/pubblica.sh: chi gioca scrive, il gruppo del server web legge, e scrive solo in appunti/."""
    for base, dirs, files in os.walk(privato):
        rel = os.path.relpath(base, privato)
        suoi = rel.split(os.sep)[0] == 'appunti'
        for d in dirs:
            p = os.path.join(base, d)
            if not os.path.islink(p):
                os.chmod(p, 0o2770 if suoi or (rel == '.' and d == 'appunti') else 0o2750)
        for f in files:
            p = os.path.join(base, f)
            if not os.path.islink(p) and os.stat(p).st_uid == os.getuid() and f != '.htaccess':
                os.chmod(p, 0o660 if suoi else 0o640)


def importa(luoghi, archivio, sostituisci=False):
    if not os.path.isfile(archivio):
        raise Errore('%s non c\'e\'' % archivio)
    if not os.path.isdir(luoghi.privato):
        raise Errore('manca %s: prima mappa/pubblica.sh' % luoghi.privato)
    os.makedirs(luoghi.salvataggi, mode=0o700, exist_ok=True)
    with fermo(luoghi), tempfile.TemporaryDirectory(prefix='.importa-', dir=luoghi.privato) as t, \
            tempfile.TemporaryDirectory(prefix='.importa-', dir=luoghi.salvataggi) as ts:
        nuova, vecchia, vecchi_salvataggi = (os.path.join(t, 'nuova'), os.path.join(t, 'vecchia'), os.path.join(ts, 'vecchi'))
        for d in (nuova, vecchia, vecchi_salvataggi):
            os.mkdir(d)
        m = apri_archivio(archivio, nuova)
        c_e = luoghi.c_e_una_partita()
        if c_e and not sostituisci:
            raise Errore('qui c\'e\' gia\' una partita (%s): non sovrascrivo niente. Per mettere al suo posto quella dell\'archivio: '
                         '--sostituisci (quella di adesso finisce prima fra le copie)' % ' e '.join(
                             [', '.join(c_e[:-1])] + c_e[-1:] if len(c_e) > 1 else c_e))
        if c_e:
            dove, vm, _ = esporta(luoghi)
            print('la partita di prima e\' in %s: %s' % (dove, a_parole(vm)))
        # si scambiano le cartelle con rename: o tutto, o si rimette com'era
        fatti = []      # (da, a) gia' spostati
        try:
            def sposta(da, a):
                os.rename(da, a)
                fatti.append((da, a))
            for v in sorted(os.listdir(luoghi.privato)):
                if not RESTANO.match(v):
                    sposta(os.path.join(luoghi.privato, v), os.path.join(vecchia, v))
            # solo dalla cartella propria: quella comune non si tocca
            for p in salvataggi.salvataggi_scummvm(luoghi.salvataggi):
                sposta(p, os.path.join(vecchi_salvataggi, os.path.basename(p)))
            np = os.path.join(nuova, 'privato')
            os.makedirs(os.path.join(np, 'appunti'), exist_ok=True)
            for v in sorted(os.listdir(np)):
                sposta(os.path.join(np, v), os.path.join(luoghi.privato, v))
            ns = os.path.join(nuova, 'scummvm')
            for v in sorted(os.listdir(ns)) if os.path.isdir(ns) else ():
                if v == 'scummvm.ini':
                    continue
                # su un altro disco, forse: si copia, e la copia e' tutta nostra
                dest = os.path.join(luoghi.salvataggi, v)
                fatti.append((os.path.join(ts, v), dest))
                copia_file(os.path.join(ns, v), dest)
            permessi(luoghi.privato)
            if luoghi.segno and not os.path.exists(luoghi.segno):
                # se no gioca.sh, al primo avvio, aggiungerebbe a questi i salvataggi della cartella comune
                with open(luoghi.segno, 'x', encoding='utf-8') as f:
                    f.write('da: un archivio di tools/partita.py\ncopiati: 0\nnon copiati: 0\n')
        except BaseException:
            for da, a in reversed(fatti):
                if os.path.lexists(a):
                    os.rename(a, da)
            raise
        # le impostazioni della ScummVM italiana solo se non ce ne sono ancora: i percorsi li da' gioca.sh
        ini = os.path.join(nuova, 'scummvm', 'scummvm.ini')
        impostazioni = os.path.isfile(ini) and not os.path.lexists(luoghi.ini)
        if impostazioni:
            os.makedirs(os.path.dirname(luoghi.ini), mode=0o700, exist_ok=True)
            with open(ini, encoding='utf-8', errors='surrogateescape') as f, \
                    open(luoghi.ini, 'x', encoding='utf-8', errors='surrogateescape') as g:
                # il percorso del gioco di questa macchina, come lo scrive gioca.sh
                g.write(ini_senza_percorsi(f.read()).replace(
                    '[ultima6]\n', '[ultima6]\npath=%s\n' % os.path.join(ROOT, 'build', 'ul6'), 1))
        elif os.path.isfile(luoghi.ini) and not os.path.islink(luoghi.ini):
            # le impostazioni di qui restano; cambia solo cio' che decide da dove riprendere
            archivio_ini = ''
            if os.path.isfile(ini):
                with open(ini, encoding='utf-8', errors='surrogateescape') as f:
                    archivio_ini = f.read()
            with open(luoghi.ini, encoding='utf-8', errors='surrogateescape') as f:
                prima = f.read()
            dopo = ini_per_riprendere(prima, archivio_ini, {os.path.basename(n) for n in m['file']})
            if dopo != prima:
                with open(luoghi.ini + '.nuovo', 'w', encoding='utf-8', errors='surrogateescape') as g:
                    g.write(dopo)
                os.replace(luoghi.ini + '.nuovo', luoghi.ini)
    # l'indice dei salvataggi per la pagina Archivio, se il gioco e' gia' costruito
    if os.path.isdir(os.path.join(ROOT, 'build', 'ul6')):
        subprocess.run([sys.executable, os.path.join(ROOT, 'mappa', 'salvataggi.py'), 'indicizza', '--sito', luoghi.sito,
                        '--scummvm-savepath', luoghi.salvataggi], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       timeout=120, check=False)
    return m, impostazioni


# ----- comandi -----------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--sito', help='la cartella del sito (di serie U6_SITO, o sito/ nel progetto)')
    ap.add_argument('--salvataggi', metavar='CARTELLA', help='i salvataggi della ScummVM italiana')
    sub = ap.add_subparsers(dest='cmd', required=True)
    e = sub.add_parser('esporta', help='la partita in un archivio')
    e.add_argument('dove', nargs='?', help='un file .tar.gz nuovo, o una cartella')
    e.add_argument('--senza-schermate', action='store_true')
    i = sub.add_parser('importa', help='una partita da un archivio')
    i.add_argument('archivio')
    i.add_argument('--sostituisci', action='store_true', help='al posto di quella che c\'e\' (che finisce prima fra le copie)')
    x = sub.add_parser('elenca', help='le copie che ci sono, o che cosa c\'e\' in una')
    x.add_argument('archivio', nargs='?')
    a = ap.parse_args()
    os.umask(0o027)
    try:
        if a.cmd == 'esporta':
            luoghi = Luoghi(a.sito, a.salvataggi)
            with fermo(luoghi):
                dove, m, saltati = esporta(luoghi, a.dove, not a.senza_schermate)
            for s in saltati:
                print('AVVISO: saltato %s (un collegamento, o un nome che il sito non usa)' % s)
            if dove is None:
                print('niente da esportare: in %s non c\'e\' ancora una partita' % luoghi.sito)
                return 0
            print('%s\n  %s' % (dove, a_parole(m)))
            print('Contiene la tua partita, gli appunti e le schermate: tienila per te. Per stare al sicuro da un guasto '
                  'del disco, copiala su un altro.')
        elif a.cmd == 'importa':
            luoghi = Luoghi(a.sito, a.salvataggi)
            m, impostazioni = importa(luoghi, a.archivio, a.sostituisci)
            print('importata la partita del %s: %s' % (str(m['creata'])[:16].replace('T', ' '), a_parole(m)))
            print('  nel sito %s, salvataggi in %s%s' % (luoghi.sito, luoghi.salvataggi,
                                                        ', con le impostazioni di ScummVM' if impostazioni else ''))
        elif a.archivio:
            with tempfile.TemporaryDirectory(prefix='u6-elenca-') as t:
                m = apri_archivio(a.archivio, t)
            print('%s: intero, versione %s, del %s' % (a.archivio, m['versione'], str(m['creata'])[:16].replace('T', ' ')))
            print('  ' + a_parole(m))
            for nome, v in m['file'].items():
                print('  %9s  %s' % (peso(v['byte']), nome))
        else:
            nomi = sorted(f for f in (os.listdir(COPIE) if os.path.isdir(COPIE) else ()) if f.endswith('.tar.gz'))
            for f in nomi:
                try:
                    with tarfile.open(os.path.join(COPIE, f), 'r:gz') as tar:
                        m = leggi_manifesto(tar)
                    print('%s  (versione %s)  %s' % (f, m['versione'], a_parole(m)))
                except (Errore, tarfile.TarError, OSError, EOFError) as x:
                    print('%s  NON SI LEGGE: %s' % (f, x))
            if not nomi:
                print('nessuna copia in %s (python3 tools/partita.py esporta)' % COPIE)
    except (Errore, versione.ErroreVersione, OSError, sqlite3.Error) as x:
        print('partita.py: %s' % x, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
