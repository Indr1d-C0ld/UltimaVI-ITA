#!/usr/bin/env python3
"""Backup di Ultima VI in italiano (F6.9). Era notturno, col crontab; dal 25/11/2026 il backup automatico e'
spento: si lancia a mano quando serve (tools/README.md, «Backup»).

Fa una copia di tutto cio' che non si rifa' da solo in ~/backup-u6 (cartella 0700):

  progetto/            la cartella del progetto, tranne cio' che si rifa' (file oggetto, librerie .a e binario di
                       scummvm-it, il gioco ricostruito in build/ul6, il sito pubblicato in sito/, __pycache__)
  privato/             la cartella privato/ del sito (U6_SITO, di serie sito/ nel progetto): cronaca, stato dal
                       vivo, schermate, salvataggi, ritratti, e appunti/ (scritta dal server web)
  scummvm-salvataggi/  ~/.local/share/scummvm (i salvataggi della ScummVM di serie)
  scummvm-config/      ~/.config/scummvm (scummvm.ini)

Ogni notte un'istantanea nuova, istantanee/AAAA-MM-GG_HHMMSS/, fatta con rsync --link-dest sull'ultima riuscita:
i file che non sono cambiati sono collegamenti fisici (hard link) a quelli della notte prima e non occupano spazio.
Restano la prima istantanea di ognuno degli ultimi 14 giorni e, per le ultime 8 settimane, l'ultima di queste di
ogni settimana, piu' sempre la piu' recente (vedi tools/README.md, «Backup»).

Regole:
- non si segue mai un collegamento simbolico: rsync li copia come collegamenti, e i file di appunti/ si aprono uno per uno con O_NOFOLLOW, cartella per cartella;
- i .sqlite di chi gioca (cronaca.sqlite) si copiano con l'API di backup di SQLite, che da' una copia coerente anche
  a database aperto; quelli di altri utenti (www-data) e tutto appunti/ si copiano come byte, senza aprirli con
  SQLite (lo schema non e' fidato), tenendo il lucchetto di lettura di SQLite mentre si copia;
- un lucchetto (flock su ~/backup-u6/.lucchetto) tiene fuori una seconda copia;
- prima di cominciare si controlla lo spazio libero;
- il registro e' ~/backup-u6/registro.log, l'esito dell'ultima notte ~/backup-u6/ULTIMO_ESITO.

Uscite: 0 tutto bene (anche con avvisi), 1 qualcosa e' andato storto (l'istantanea resta come
AAAA-MM-GG_HHMMSS.incompleta e non si usa), 2 argomenti sbagliati, 3 un altro backup e' in corso,
4 spazio insufficiente.

    python3 tools/backup.py                 # un backup (a mano; il crontab notturno e' spento)
    python3 tools/backup.py --elenca        # le istantanee
    python3 tools/backup.py --verifica      # rilegge l'ultima istantanea e la confronta col suo MANIFESTO.md5
Il ripristino: tools/backup_ripristina.py.
"""
import argparse
import datetime
import errno
import fcntl
import hashlib
import json
import os
import re
import shutil
import signal
import sqlite3
import stat
import subprocess
import sys
import time
import urllib.parse

QUI = os.path.dirname(os.path.abspath(__file__))
PROGETTO = os.path.dirname(QUI)
SITO = os.environ.get('U6_SITO') or os.path.join(PROGETTO, 'sito')
CASA = os.path.expanduser('~')
DEST_SERIE = os.path.join(CASA, 'backup-u6')

# (nome nell'istantanea, percorso di serie, obbligatoria)
SORGENTI = [
    ('progetto', PROGETTO, True),
    ('privato', os.path.join(SITO, 'privato'), True),
    ('scummvm-salvataggi', os.path.join(CASA, '.local/share/scummvm'), False),
    ('scummvm-config', os.path.join(CASA, '.config/scummvm'), False),
]
# la sola cartella scritta da un altro utente (Apache): si copia a mano, mai con rsync
NON_FIDATA = {'privato': 'appunti'}

# cio' che si rifa' e non si copia (solo in progetto/). Le stesse regole, in Python, sono in escluso().
FILTRI_PROGETTO = [
    '- __pycache__/',
    '- *.pyc',
    '- /scummvm-it/scummvm',          # il binario: lo rifa' make
    '- /scummvm-it/**.o',             # file oggetto
    '- /scummvm-it/**.a',             # librerie intermedie
    '- /scummvm-it/**/.deps/',        # dipendenze di make
    '- /build/ul6/',                  # lo rifa' «python3 tools/u6it.py build»
    '- /sito/',                       # lo rifa' mappa/pubblica.sh; privato/ si copia a parte
    '- /scummvm-dipendenze/',         # la rifa' tools/compila_scummvm.sh
]
# i database: rsync li salta, li copia copia_sqlite() (API di backup se fidati, byte se no)
FILTRI_SQLITE = ['- *.sqlite', '- *.sqlite-journal', '- *.sqlite-wal', '- *.sqlite-shm']

RE_ISTANTANEA = re.compile(r'^\d{4}-\d\d-\d\d_\d{6}$')
MARGINE = 1 << 30          # 1 GiB oltre la dimensione delle sorgenti
MAX_NON_FIDATI = 2 << 30   # appunti/ oltre 2 GiB non e' il sito a scriverlo: ci si ferma

# il lucchetto di lettura di SQLite (os_unix.c): byte PENDING, poi l'intervallo SHARED
SQLITE_PENDING = 0x40000000
SQLITE_SHARED_PRIMO = SQLITE_PENDING + 2
SQLITE_SHARED_LUNG = 510


class Interrotto(Exception):
    """SIGTERM o SIGHUP (timeout, spegnimento): si ferma rsync e l'istantanea diventa .incompleta."""


def _segnale(signum, _frame):
    raise Interrotto('interrotto dal segnale %s' % signal.Signals(signum).name)


class Registro:
    def __init__(self, percorso, silenzioso=False):
        self.percorso = percorso
        self.silenzioso = silenzioso
        self.avvisi = []
        self.errori = []
        if percorso and os.path.exists(percorso) and os.path.getsize(percorso) > (1 << 20):
            os.replace(percorso, percorso + '.1')

    def _scrivi(self, livello, testo):
        riga = '%s %s %s' % (datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), livello, testo)
        if self.percorso:
            with open(self.percorso, 'a', encoding='utf-8') as f:
                f.write(riga + '\n')
        if not self.silenzioso or livello != 'INFO':
            print(riga, file=sys.stderr if livello != 'INFO' else sys.stdout, flush=True)

    def info(self, testo):
        self._scrivi('INFO', testo)

    def avviso(self, testo):
        self.avvisi.append(testo)
        self._scrivi('AVVISO', testo)

    def errore(self, testo):
        self.errori.append(testo)
        self._scrivi('ERRORE', testo)


# ---------------------------------------------------------------- regole condivise col ripristino

def escluso(parte, rel):
    """True se rel (relativo alla sorgente, con '/') non va nell'istantanea perche' si rifa'.
    Rispecchia FILTRI_PROGETTO; i .sqlite-journal/-wal/-shm accanto a un database fidato non servono (la copia
    dell'API di backup e' completa)."""
    p = rel.split('/')
    nome = p[-1]
    if parte == 'progetto':
        if '__pycache__' in p or nome.endswith('.pyc'):
            return True
        if p[0] == 'scummvm-it':
            if rel == 'scummvm-it/scummvm' or nome.endswith('.o') or nome.endswith('.a') or '.deps' in p[1:]:
                return True
        if (len(p) >= 2 and p[0] == 'build' and p[1] == 'ul6') or p[0] in ('sito', 'scummvm-dipendenze'):
            return True
    if NON_FIDATA.get(parte) and p[0] == NON_FIDATA[parte]:
        return False
    return nome.endswith(('.sqlite-journal', '.sqlite-wal', '.sqlite-shm'))


def apri_senza_link(radice, rel, cartella=False):
    """Apre radice/rel una cartella per volta, con O_NOFOLLOW a ogni passo: nessun collegamento simbolico viene
    seguito, nemmeno in mezzo al percorso. Torna un descrittore (da chiudere)."""
    fd = os.open(radice, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        parti = [x for x in rel.split('/') if x] if rel else []
        for i, nome in enumerate(parti):
            ultima = i == len(parti) - 1
            flag = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC
            if not ultima or cartella:
                flag |= os.O_DIRECTORY
            else:
                flag |= os.O_NONBLOCK          # un FIFO non deve bloccare
            nuovo = os.open(nome, flag, dir_fd=fd)
            os.close(fd)
            fd = nuovo
        return fd
    except BaseException:
        os.close(fd)
        raise


def md5_fd(fd):
    h = hashlib.md5()
    while True:
        b = os.read(fd, 1 << 20)
        if not b:
            break
        h.update(b)
    return h.hexdigest()


def md5_file(percorso):
    fd = os.open(percorso, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        return md5_fd(fd)
    finally:
        os.close(fd)


def riga_manifesto(md5, rel):
    if '\\' in rel or '\n' in rel:
        return '\\%s  %s' % (md5, rel.replace('\\', '\\\\').replace('\n', '\\n'))
    return '%s  %s' % (md5, rel)


def leggi_manifesto(percorso):
    voci = {}
    with open(percorso, encoding='utf-8', errors='surrogateescape') as f:
        for riga in f:
            riga = riga.rstrip('\n')
            if not riga:
                continue
            if riga.startswith('\\'):
                md5, rel = riga[1:].split('  ', 1)
                rel = re.sub(r'\\(.)', lambda m: '\n' if m.group(1) == 'n' else m.group(1), rel)
            else:
                md5, rel = riga.split('  ', 1)
            voci[rel] = md5
    return voci


def istantanee(dest):
    cart = os.path.join(dest, 'istantanee')
    if not os.path.isdir(cart):
        return []
    return sorted(n for n in os.listdir(cart) if RE_ISTANTANEA.match(n)
                  and os.path.isdir(os.path.join(cart, n)) and not os.path.islink(os.path.join(cart, n)))


def da_tenere(nomi, giornaliere=14, settimanali=8):
    """Le istantanee che restano: la prima di ognuno degli ultimi `giornaliere` giorni che ne hanno una (quella
    della notte: un backup lanciato a mano piu' tardi, magari dopo un guaio, non la scaccia), l'ultima di queste per
    ognuna delle ultime `settimanali` settimane ISO, e sempre la piu' recente."""
    if not nomi:
        return set()
    per_giorno, per_sett = {}, {}
    for n in sorted(nomi, reverse=True):
        per_giorno[n[:10]] = n
    for g in sorted(per_giorno):
        a, s, _ = datetime.date.fromisoformat(g).isocalendar()
        per_sett[(a, s)] = per_giorno[g]
    tieni = {per_giorno[g] for g in sorted(per_giorno, reverse=True)[:giornaliere]}
    tieni |= {per_sett[k] for k in sorted(per_sett, reverse=True)[:settimanali]}
    tieni.add(max(nomi))
    return tieni


def rimuovi_albero(percorso):
    """rmtree di una nostra istantanea: niente collegamenti seguiti; le cartelle senza scrittura si sbloccano."""
    if os.path.islink(percorso) or not os.path.isdir(percorso):
        raise RuntimeError('non e\' una cartella: %s' % percorso)

    def sblocca(funz, p, _exc):
        genitore = os.path.dirname(p)
        os.chmod(genitore, os.lstat(genitore).st_mode | stat.S_IRWXU)
        if os.path.isdir(p) and not os.path.islink(p):
            os.chmod(p, os.lstat(p).st_mode | stat.S_IRWXU)
        funz(p)
    shutil.rmtree(percorso, onexc=sblocca)


# ---------------------------------------------------------------- copie

def stessi_byte(a, b):
    try:
        sa, sb = os.lstat(a), os.lstat(b)
    except FileNotFoundError:
        return False
    if not (stat.S_ISREG(sa.st_mode) and stat.S_ISREG(sb.st_mode)) or sa.st_size != sb.st_size:
        return False
    with open(a, 'rb') as fa, open(b, 'rb') as fb:
        while True:
            x, y = fa.read(1 << 20), fb.read(1 << 20)
            if x != y:
                return False
            if not x:
                return True


def deposita(tmp, finale, precedente, modo, mtime_ns):
    """Mette al suo posto un file copiato a mano: se e' uguale al byte a quello della notte prima (stessi permessi),
    lo si collega a quello (come fa rsync --link-dest), se no resta la copia nuova."""
    os.chmod(tmp, modo)
    os.utime(tmp, ns=(mtime_ns, mtime_ns))
    if precedente and stessi_byte(tmp, precedente) and stat.S_IMODE(os.lstat(precedente).st_mode) == modo:
        os.unlink(tmp)
        os.link(precedente, finale)
        return 'collegato'
    os.replace(tmp, finale)
    return 'copiato'


def lucchetto_sqlite(fd, attesa=20):
    """Il lucchetto SHARED di SQLite (lo stesso che prende chi legge): finche' lo si tiene nessuno scrive il file.
    Torna True se preso; False se dopo `attesa` secondi qualcuno scrive ancora."""
    fine = time.monotonic() + attesa
    while True:
        try:
            fcntl.lockf(fd, fcntl.LOCK_SH | fcntl.LOCK_NB, 1, SQLITE_PENDING)
            try:
                fcntl.lockf(fd, fcntl.LOCK_SH | fcntl.LOCK_NB, SQLITE_SHARED_LUNG, SQLITE_SHARED_PRIMO)
            finally:
                fcntl.lockf(fd, fcntl.LOCK_UN, 1, SQLITE_PENDING)
            return True
        except OSError as e:
            if e.errno not in (errno.EACCES, errno.EAGAIN):
                raise
        if time.monotonic() > fine:
            return False
        time.sleep(0.5)


def copia_byte(dirfd, nome, cart_dest, prec_dest, reg, rel_log):
    """Copia come byte un file non fidato: aperto con O_NOFOLLOW (relativo alla sua cartella, gia' aperta senza
    seguire collegamenti), deve essere un file regolare. Un .sqlite si copia col lucchetto di lettura di SQLite
    preso; se il file cambia durante la copia si riprova. Torna (byte, esito) o None se saltato."""
    for tentativo in range(4):
        try:
            fd = os.open(nome, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, dir_fd=dirfd)
        except FileNotFoundError:
            return None                       # sparito nel frattempo (il giornale di una scrittura finita)
        except OSError as e:
            if e.errno == errno.ELOOP:
                reg.avviso('%s: e\' un collegamento simbolico, non lo seguo e non lo copio' % rel_log)
                return None
            raise
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode):
                reg.avviso('%s: non e\' un file regolare, saltato' % rel_log)
                return None
            bloccato = True
            if nome.endswith('.sqlite'):
                bloccato = lucchetto_sqlite(fd)
                if not bloccato:
                    reg.avviso('%s: qualcuno lo scrive da 20 secondi, copiato senza lucchetto' % rel_log)
            tmp = os.path.join(cart_dest, '.%s.tmp' % nome)
            letti = 0
            with open(tmp, 'wb') as out:
                os.lseek(fd, 0, os.SEEK_SET)
                while True:
                    b = os.read(fd, 1 << 20)
                    if not b:
                        break
                    letti += len(b)
                    out.write(b)
            st2 = os.fstat(fd)
            if (st.st_size, st.st_mtime_ns) != (st2.st_size, st2.st_mtime_ns) or letti != st2.st_size:
                os.unlink(tmp)
                time.sleep(1)
                continue
            esito = deposita(tmp, os.path.join(cart_dest, nome), prec_dest, 0o600, st.st_mtime_ns)
            return letti, esito, st
        finally:
            os.close(fd)        # chiude anche il lucchetto
    reg.avviso('%s: e\' cambiato durante ogni copia (4 tentativi): resta l\'ultima' % rel_log)
    return None


def copia_non_fidata(radice, sotto, dest_parte, prec_parte, reg, elenco):
    """Copia radice/sotto (appunti/, scritta da www-data) senza mai seguire un collegamento: ogni cartella si apre
    con O_NOFOLLOW|O_DIRECTORY relativa alla precedente. Le cartelle copiate sono 0700, i file 0600; proprietario e
    permessi veri finiscono in `elenco` (ISTANTANEA.json)."""
    totale = [0]

    def giro(dirfd, rel):
        cart_dest = os.path.join(dest_parte, rel)
        os.makedirs(cart_dest, mode=0o700, exist_ok=True)
        prec_cart = os.path.join(prec_parte, rel) if prec_parte else None
        with os.scandir(dirfd) as it:
            voci = sorted(e.name for e in it)
        for nome in voci:
            r = rel + '/' + nome
            try:
                st = os.stat(nome, dir_fd=dirfd, follow_symlinks=False)
            except FileNotFoundError:
                continue                      # sparito nel frattempo
            if stat.S_ISLNK(st.st_mode):
                reg.avviso('%s: e\' un collegamento simbolico in una cartella di www-data, non lo seguo e non '
                           'lo copio' % r)
                continue
            if stat.S_ISDIR(st.st_mode):
                try:
                    sub = os.open(nome, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=dirfd)
                except OSError as e:
                    reg.errore('%s: non si apre (%s)' % (r, e.strerror))
                    continue
                try:
                    elenco.append({'file': r + '/', 'utente': st.st_uid, 'gruppo': st.st_gid,
                                   'modo': oct(stat.S_IMODE(st.st_mode))})
                    giro(sub, r)
                finally:
                    os.close(sub)
                continue
            if not stat.S_ISREG(st.st_mode):
                reg.avviso('%s: non e\' un file regolare, saltato' % r)
                continue
            try:
                ris = copia_byte(dirfd, nome, cart_dest, os.path.join(prec_cart, nome) if prec_cart else None,
                                 reg, r)
            except OSError as e:
                reg.errore('%s: non si copia (%s)' % (r, e.strerror))
                continue
            if ris:
                totale[0] += ris[0]
                if totale[0] > MAX_NON_FIDATI:
                    raise RuntimeError('%s supera %d GiB: non e\' il sito a scriverlo' % (sotto, MAX_NON_FIDATI >> 30))
                elenco.append({'file': r, 'utente': ris[2].st_uid, 'gruppo': ris[2].st_gid,
                               'modo': oct(stat.S_IMODE(ris[2].st_mode)), 'byte': ris[0]})

    fd = os.open(os.path.join(radice, sotto), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        giro(fd, sotto)
    finally:
        os.close(fd)
    return totale[0]


def copia_sqlite_api(src, tmp):
    """L'API di backup di SQLite: una copia coerente anche se il cronista sta scrivendo. Solo per file fidati."""
    uri = 'file:%s?mode=ro' % urllib.parse.quote(src)
    s = sqlite3.connect(uri, uri=True, timeout=30)
    try:
        d = sqlite3.connect(tmp)
        try:
            s.backup(d)
            ok = d.execute('PRAGMA quick_check').fetchone()[0]
        finally:
            d.close()
    finally:
        s.close()
    if ok != 'ok':
        raise RuntimeError('la copia non passa quick_check: %s' % ok)


def copia_sqlite(parte, radice, dest_parte, prec_parte, reg, elenco, inizio):
    """I .sqlite che rsync ha saltato. Di chi gioca: API di backup. Di altri: byte, con O_NOFOLLOW. Un
    collegamento simbolico che si chiama *.sqlite si copia come collegamento."""
    mio = os.getuid()
    non_fidata = NON_FIDATA.get(parte)
    for cart, dirs, files in os.walk(radice):
        relc = os.path.relpath(cart, radice)
        relc = '' if relc == '.' else relc
        # niente cartelle escluse, ne' quella non fidata (la copia copia_non_fidata), ne' collegamenti
        dirs[:] = sorted(d for d in dirs
                         if not os.path.islink(os.path.join(cart, d))
                         and not escluso(parte, (relc + '/' + d).lstrip('/'))
                         and not (non_fidata and (relc + '/' + d).lstrip('/') == non_fidata))
        for nome in sorted(files):
            if not nome.endswith('.sqlite'):
                continue
            rel = (relc + '/' + nome).lstrip('/')
            src = os.path.join(cart, nome)
            finale = os.path.join(dest_parte, rel)
            prec = os.path.join(prec_parte, rel) if prec_parte else None
            os.makedirs(os.path.dirname(finale), exist_ok=True)
            st = os.lstat(src)
            if stat.S_ISLNK(st.st_mode):
                os.symlink(os.readlink(src), finale)
                continue
            if not stat.S_ISREG(st.st_mode):
                continue
            if st.st_uid == mio:
                tmp = os.path.join(os.path.dirname(finale), '.%s.tmp' % nome)
                try:
                    copia_sqlite_api(src, tmp)
                    deposita(tmp, finale, prec, stat.S_IMODE(st.st_mode), st.st_mtime_ns)
                    elenco.append({'file': rel, 'come': 'api'})
                except (sqlite3.Error, RuntimeError, OSError) as e:
                    if os.path.exists(tmp):
                        os.unlink(tmp)
                    # i database di lavoro delle prove (studio/_lavoro) possono essere rotti apposta: si copiano
                    # come byte; quelli veri (privato/) no
                    if parte == 'progetto' and '/prove/' in '/' + rel:
                        shutil.copy2(src, finale, follow_symlinks=False)
                        reg.avviso('%s: l\'API di backup non riesce (%s), copiato come byte' % (rel, e))
                        elenco.append({'file': rel, 'come': 'byte (API non riuscita)'})
                    else:
                        reg.errore('%s: l\'API di backup non riesce (%s)' % (rel, e))
            else:
                # non e' nostro (il vecchio privato/appunti.sqlite di www-data): byte, mai aperto con SQLite;
                # con il suo giornale, se c'e' (una scrittura interrotta)
                dfd = apri_senza_link(radice, relc, cartella=True)
                try:
                    for n in (nome, nome + '-journal', nome + '-wal'):
                        try:
                            os.stat(n, dir_fd=dfd, follow_symlinks=False)
                        except FileNotFoundError:
                            continue
                        ris = copia_byte(dfd, n, os.path.dirname(finale),
                                         os.path.join(os.path.dirname(prec), n) if prec else None, reg,
                                         (relc + '/' + n).lstrip('/'))
                        if ris:
                            elenco.append({'file': (relc + '/' + n).lstrip('/'), 'come': 'byte',
                                           'utente': ris[2].st_uid, 'gruppo': ris[2].st_gid,
                                           'modo': oct(stat.S_IMODE(ris[2].st_mode))})
                finally:
                    os.close(dfd)


def rsync(parte, src, dest_parte, prec_parte, reg, aiuto=None):
    """aiuto: la stessa parte dell'ultima istantanea incompleta, seconda base di --link-dest. E' sicura: rsync
    scrive ogni file sotto un nome provvisorio e lo rinomina solo finito, e collega solo un file con stessa
    dimensione, data e permessi."""
    filtri = (FILTRI_PROGETTO if parte == 'progetto' else []) + FILTRI_SQLITE
    if NON_FIDATA.get(parte):
        filtri = ['- /%s/' % NON_FIDATA[parte]] + filtri
    cmd = ['rsync', '-a', '-H', '-x', '--numeric-ids', '--stats']
    # -a copia i collegamenti simbolici come collegamenti (-l) e non li segue mai: niente -L, -k, -K
    if prec_parte and os.path.isdir(prec_parte):
        cmd.append('--link-dest=' + prec_parte)
    if aiuto and os.path.isdir(aiuto):
        cmd.append('--link-dest=' + aiuto)
    cmd += ['--filter=' + f for f in filtri]
    cmd += [src.rstrip('/') + '/', dest_parte + '/']
    if shutil.which('ionice'):
        cmd = ['ionice', '-c2', '-n7'] + cmd
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors='replace')
    try:
        out, err = p.communicate()
    except BaseException:
        p.terminate()
        try:
            p.wait(30)
        except subprocess.TimeoutExpired:
            p.kill()
        raise
    p.stdout, p.stderr = out, err
    stats = {}
    for riga in p.stdout.splitlines():
        if ':' in riga:
            k, v = riga.split(':', 1)
            stats[k.strip()] = v.strip()
    if p.returncode == 24:
        reg.avviso('%s: alcuni file sono spariti mentre si copiava (rsync 24): normale se si sta lavorando' % parte)
    elif p.returncode != 0:
        reg.errore('%s: rsync esce con %d: %s' % (parte, p.returncode, p.stderr.strip()[-2000:]))
    elif p.stderr.strip():
        reg.avviso('%s: rsync dice: %s' % (parte, p.stderr.strip()[-2000:]))
    reg.info('%s: %s file, %s nuovi o cambiati (%s byte copiati)' % (
        parte, stats.get('Number of regular files', stats.get('Number of files', '?')),
        stats.get('Number of regular files transferred', '?'), stats.get('Total transferred file size', '?')))


def dimensione(radice):
    """Byte e voci di un albero, senza seguire collegamenti (stima per lo spazio: per difetto conta tutto)."""
    byte = voci = 0
    for cart, dirs, files in os.walk(radice):
        voci += len(dirs) + len(files)
        for n in files:
            try:
                byte += os.lstat(os.path.join(cart, n)).st_size
            except OSError:
                pass
    return byte, voci


def manifesto(snap, prec, reg):
    """MANIFESTO.md5 dell'istantanea (formato di md5sum: «cd ISTANTANEA && md5sum -c MANIFESTO.md5»). Un file
    collegato a quello della notte prima ha lo stesso inode: il suo md5 si riprende da .indice.json senza
    rileggerlo."""
    vecchio = {}
    if prec and os.path.exists(os.path.join(prec, '.indice.json')):
        try:
            with open(os.path.join(prec, '.indice.json')) as f:
                vecchio = json.load(f)
        except (OSError, ValueError):
            vecchio = {}
    indice, righe, letti = {}, [], 0
    for cart, dirs, files in os.walk(snap):
        dirs.sort()
        for n in sorted(files):
            p = os.path.join(cart, n)
            rel = os.path.relpath(p, snap)
            if '/' not in rel:            # MANIFESTO, ISTANTANEA.json, .indice.json
                continue
            st = os.lstat(p)
            if not stat.S_ISREG(st.st_mode):
                continue
            k = str(st.st_ino)
            v = vecchio.get(k)
            if v and v[0] == st.st_size and v[1] == st.st_mtime_ns:
                md5 = v[2]
            else:
                md5 = md5_file(p)
                letti += st.st_size
            indice[k] = [st.st_size, st.st_mtime_ns, md5]
            righe.append(riga_manifesto(md5, rel))
    with open(os.path.join(snap, 'MANIFESTO.md5'), 'w', encoding='utf-8', errors='surrogateescape') as f:
        f.write('\n'.join(righe) + '\n')
    with open(os.path.join(snap, '.indice.json'), 'w') as f:
        json.dump(indice, f)
    reg.info('manifesto: %d file (%d MB riletti, il resto ripreso dalla notte prima)' % (len(righe), letti >> 20))
    return len(righe)


def verifica(snap):
    """Rilegge i file dell'istantanea e li confronta col MANIFESTO.md5. Torna l'elenco delle differenze."""
    diff = []
    voci = leggi_manifesto(os.path.join(snap, 'MANIFESTO.md5'))
    for rel, md5 in voci.items():
        try:
            fd = apri_senza_link(snap, rel)
        except OSError as e:
            diff.append('%s: %s' % (rel, e.strerror))
            continue
        try:
            if md5_fd(fd) != md5:
                diff.append('%s: md5 diverso' % rel)
        finally:
            os.close(fd)
    return voci, diff


# ---------------------------------------------------------------- il backup

def prepara_dest(dest):
    if os.path.islink(dest):
        raise RuntimeError('%s e\' un collegamento simbolico: mi fermo' % dest)
    os.makedirs(dest, mode=0o700, exist_ok=True)
    st = os.lstat(dest)
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid():
        raise RuntimeError('%s non e\' una cartella mia' % dest)
    os.chmod(dest, 0o700)
    os.makedirs(os.path.join(dest, 'istantanee'), mode=0o700, exist_ok=True)


def backup(args, sorgenti):
    dest = args.dest
    os.umask(0o077)          # registro, lucchetto e copie a mano solo per chi fa il backup
    try:
        prepara_dest(dest)
    except (OSError, RuntimeError) as e:
        print('ERRORE %s' % e, file=sys.stderr)
        return 1
    reg = Registro(os.path.join(dest, 'registro.log'), args.silenzioso)
    lucchetto = open(os.path.join(dest, '.lucchetto'), 'a')
    try:
        fcntl.flock(lucchetto, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        reg.errore('un altro backup e\' in corso (lucchetto %s): esco' % os.path.join(dest, '.lucchetto'))
        return 3
    try:
        os.nice(10)
    except OSError:
        pass
    cart = os.path.join(dest, 'istantanee')
    inizio = time.time()
    nome = datetime.datetime.fromtimestamp(inizio).strftime('%Y-%m-%d_%H%M%S')
    while os.path.exists(os.path.join(cart, nome)):
        time.sleep(1)
        inizio = time.time()
        nome = datetime.datetime.fromtimestamp(inizio).strftime('%Y-%m-%d_%H%M%S')
    reg.info('--- backup %s in %s' % (nome, dest))

    # un backup interrotto (macchina spenta, processo ucciso) lascia .in-corso-*: diventa .incompleta
    for n in os.listdir(cart):
        if n.startswith('.in-corso-'):
            os.replace(os.path.join(cart, n), os.path.join(cart, n[len('.in-corso-'):] + '.incompleta'))
            reg.avviso('istantanea %s interrotta: rinominata %s.incompleta' % (n[len('.in-corso-'):],
                                                                              n[len('.in-corso-'):]))
    fatte = istantanee(dest)
    prec = os.path.join(cart, fatte[-1]) if fatte else None
    incomplete = sorted(n for n in os.listdir(cart) if n.endswith('.incompleta'))
    aiuto = os.path.join(cart, incomplete[-1]) if incomplete else None

    # spazio: se nulla fosse collegato alla notte prima, servirebbero tutte le sorgenti
    serve = MARGINE
    voci = 0
    for parte, src, obbl in sorgenti:
        if os.path.isdir(src):
            b, v = dimensione(src)
            serve += b
            voci += v
    sv = os.statvfs(cart)
    libero = sv.f_bavail * sv.f_frsize
    if libero < serve or sv.f_favail < voci + 10000:
        reg.errore('spazio insufficiente in %s: liberi %d MB e %d inode, ne servono fino a %d MB e %d inode' % (
            dest, libero >> 20, sv.f_favail, serve >> 20, voci))
        scrivi_esito(dest, nome, 'ERRORE: spazio insufficiente')
        return 4
    reg.info('spazio: liberi %d MB, al massimo ne servono %d (sorgenti piu\' 1 GiB)' % (libero >> 20, serve >> 20))

    snap = os.path.join(cart, '.in-corso-' + nome)
    os.mkdir(snap, 0o700)
    info = {'nome': nome, 'inizio': inizio, 'inizio_leggibile': datetime.datetime.fromtimestamp(inizio).isoformat(),
            'precedente': os.path.basename(prec) if prec else None, 'sorgenti': {}, 'database': [],
            'non_fidati': [], 'escluso_progetto': FILTRI_PROGETTO}
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, _segnale)
    try:
        for parte, src, obbl in sorgenti:
            dest_parte = os.path.join(snap, parte)
            prec_parte = os.path.join(prec, parte) if prec else None
            if not os.path.isdir(src) or os.path.islink(src):
                (reg.errore if obbl else reg.avviso)('%s: manca la cartella %s' % (parte, src))
                continue
            info['sorgenti'][parte] = src
            os.mkdir(dest_parte, 0o700)
            try:
                rsync(parte, src, dest_parte, prec_parte, reg, os.path.join(aiuto, parte) if aiuto else None)
                copia_sqlite(parte, src, dest_parte, prec_parte, reg, info['database'], inizio)
                if NON_FIDATA.get(parte) and os.path.lexists(os.path.join(src, NON_FIDATA[parte])):
                    byte = copia_non_fidata(src, NON_FIDATA[parte], dest_parte, prec_parte, reg,
                                            info['non_fidati'])
                    reg.info('%s/%s: %d byte copiati come byte, senza seguire collegamenti' % (
                        parte, NON_FIDATA[parte], byte))
            except (OSError, RuntimeError, subprocess.SubprocessError) as e:
                reg.errore('%s: %s' % (parte, e))
        info['file'] = manifesto(snap, prec, reg)
    except (Interrotto, KeyboardInterrupt) as e:
        reg.errore(str(e) or 'interrotto da Ctrl+C')
    except OSError as e:
        reg.errore('manifesto: %s' % e)
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, signal.SIG_DFL)
    info['fine'] = time.time()
    info['avvisi'] = reg.avvisi
    info['errori'] = reg.errori
    with open(os.path.join(snap, 'ISTANTANEA.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=1)

    if reg.errori:
        os.replace(snap, os.path.join(cart, nome + '.incompleta'))
        reg.errore('backup NON riuscito (%d errori): l\'istantanea resta come %s.incompleta e non si usa' % (
            len(reg.errori), nome))
        scrivi_esito(dest, nome, 'ERRORE: %d errori, vedi registro.log' % len(reg.errori))
        return 1
    os.replace(snap, os.path.join(cart, nome))

    # rotazione: solo dopo un backup riuscito
    fatte = istantanee(dest)
    tieni = da_tenere(fatte, args.giornaliere, args.settimanali)
    for n in fatte:
        if n not in tieni:
            rimuovi_albero(os.path.join(cart, n))
            reg.info('rotazione: tolta %s' % n)
    for n in sorted(os.listdir(cart)):
        if n.endswith('.incompleta'):
            rimuovi_albero(os.path.join(cart, n))
            reg.info('tolta l\'istantanea incompleta %s (questa e\' riuscita)' % n)
    sv = os.statvfs(cart)
    reg.info('fatto in %.0f s: %s (%d avvisi); restano %d istantanee; liberi %d MB' % (
        time.time() - inizio, nome, len(reg.avvisi), len(tieni), (sv.f_bavail * sv.f_frsize) >> 20))
    scrivi_esito(dest, nome, 'ok' + (' (%d avvisi)' % len(reg.avvisi) if reg.avvisi else ''))
    return 0


def scrivi_esito(dest, nome, esito):
    with open(os.path.join(dest, 'ULTIMO_ESITO'), 'w') as f:
        f.write('%s %s %s\n' % (datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), nome, esito))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dest', default=os.environ.get('U6_BACKUP_DEST', DEST_SERIE),
                    help='dove vanno le istantanee (di serie ~/backup-u6)')
    ap.add_argument('--giornaliere', type=int, default=14)
    ap.add_argument('--settimanali', type=int, default=8)
    ap.add_argument('--silenzioso', action='store_true', help='a video solo avvisi ed errori (per il crontab)')
    ap.add_argument('--elenca', action='store_true', help='elenca le istantanee e l\'ultimo esito')
    ap.add_argument('--verifica', nargs='?', const='ultima', metavar='NOME',
                    help='rilegge un\'istantanea (di serie l\'ultima) e la confronta col suo MANIFESTO.md5')
    ap.add_argument('--sorgente', action='append', default=[], metavar='NOME=CARTELLA',
                    help='per le prove: sostituisce una sorgente (progetto, privato, scummvm-salvataggi, '
                         'scummvm-config); NOME= la toglie')
    args = ap.parse_args()
    args.dest = os.path.abspath(os.path.expanduser(args.dest))

    sorgenti = list(SORGENTI)
    for s in args.sorgente:
        if '=' not in s:
            ap.error('--sorgente vuole NOME=CARTELLA')
        n, p = s.split('=', 1)
        if n not in [x[0] for x in SORGENTI]:
            ap.error('sorgente sconosciuta: %s' % n)
        sorgenti = [(x[0], os.path.abspath(p) if x[0] == n else x[1], x[2]) for x in sorgenti if x[0] != n or p]

    if args.elenca:
        for n in istantanee(args.dest):
            try:
                with open(os.path.join(args.dest, 'istantanee', n, 'ISTANTANEA.json')) as f:
                    i = json.load(f)
                print('%s  %6d file  %d avvisi' % (n, i.get('file', 0), len(i.get('avvisi', []))))
            except (OSError, ValueError):
                print('%s  (senza ISTANTANEA.json)' % n)
        for n in sorted(os.listdir(os.path.join(args.dest, 'istantanee'))) if os.path.isdir(
                os.path.join(args.dest, 'istantanee')) else []:
            if n.endswith('.incompleta'):
                print('%s  INCOMPLETA' % n)
        if os.path.exists(os.path.join(args.dest, 'ULTIMO_ESITO')):
            print('ultimo esito:', open(os.path.join(args.dest, 'ULTIMO_ESITO')).read().strip())
        return 0
    if args.verifica:
        fatte = istantanee(args.dest)
        if not fatte:
            print('nessuna istantanea in %s' % args.dest, file=sys.stderr)
            return 1
        n = fatte[-1] if args.verifica == 'ultima' else args.verifica
        if n not in fatte:
            print('istantanea sconosciuta: %s' % n, file=sys.stderr)
            return 2
        voci, diff = verifica(os.path.join(args.dest, 'istantanee', n))
        for d in diff:
            print('DIVERSO', d)
        print('%s: %d file riletti, %d differenze' % (n, len(voci), len(diff)))
        return 1 if diff else 0
    return backup(args, sorgenti)


if __name__ == '__main__':
    sys.exit(main())
