#!/usr/bin/env python3
"""Collaudo indipendente di tools/backup.py (F6.9) su sorgenti finte in una cartella di lavoro (scratch).
Non legge ne' scrive i dati veri ne' ~/backup-u6. Ogni lancio e' come lo farebbe cron: env -i, cwd=/.

    python3 collaudo_backup.py LAVORO [scenario ...]
scenari: base lucchetto spazio enospc link illeggibile tmp rotazione
"""
import json
import os
import shutil
import sqlite3
import stat
import subprocess
import sys
import time

TOOLS = '/data/claude/ultima6/tools'
ENV = {'HOME': os.path.expanduser('~'), 'LOGNAME': 'randolph', 'USER': 'randolph', 'PATH': '/usr/bin:/bin',
       'SHELL': '/bin/sh'}
esiti = []


def prova(nome, cond, det=''):
    esiti.append((nome, bool(cond)))
    print('%s %s%s' % ('ok ' if cond else 'NO ', nome, ('   [%s]' % det) if det else ''), flush=True)


def scrivi(p, t='x', modo=None):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w') as f:
        f.write(t)
    if modo is not None:
        os.chmod(p, modo)


def db(p, n=3):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    c = sqlite3.connect(p)
    c.execute('CREATE TABLE IF NOT EXISTS t(a)')
    c.executemany('INSERT INTO t VALUES (?)', [(i,) for i in range(n)])
    c.commit()
    c.close()


def fixture(lav, molti=0):
    if os.path.exists(lav):
        subprocess.run(['chmod', '-R', 'u+rwX', lav])
        shutil.rmtree(lav)
    src = os.path.join(lav, 'src')
    pr = os.path.join(src, 'progetto')
    scrivi(pr + '/tools/u6it.py', 'print(1)\n')
    scrivi(pr + '/build/ul6/GAME.EXE', 'exe')
    scrivi(pr + '/build/ul6/CONFIG.U6', 'cfg')
    scrivi(pr + '/build/ul6/SAVEGAME/OBJLIST', 'save')
    scrivi(pr + '/scummvm-it/engines/a.cpp', 'src')
    scrivi(pr + '/scummvm-it/engines/a.o', 'obj')
    scrivi(pr + '/scummvm-it/scummvm', 'bin')
    db(pr + '/mappa/studio/_lavoro/f6/prove/campagna/sito/privato/cronaca.sqlite')
    os.symlink('/data/claude/ultima6/mappa/web', pr + '/mappa/studio/_lavoro/f6/prove/campagna/sito/web')
    for i in range(molti):
        scrivi(pr + '/molti/%03d/%05d.txt' % (i // 1000, i), 'riga %d\n' % i * 20)
    pv = os.path.join(src, 'privato')
    db(pv + '/cronaca.sqlite')
    scrivi(pv + '/.htaccess', 'Require all denied\n')
    db(pv + '/appunti/appunti.sqlite')
    os.makedirs(os.path.join(src, 'svs'))
    scrivi(src + '/svs/ultima6-it.000', 'salvataggio')
    os.makedirs(os.path.join(src, 'svc'))
    scrivi(src + '/svc/scummvm.ini', '[scummvm]\n')
    fuori = os.path.join(lav, 'fuori')
    scrivi(fuori + '/SEGRETO.txt', 'SEGRETO-DA-NON-COPIARE-7c1f\n')
    return src


def cmd(lav, *extra):
    s = os.path.join(lav, 'src')
    return ['/usr/bin/python3', os.path.join(TOOLS, 'backup.py'), '--silenzioso', '--dest', os.path.join(lav, 'dest'),
            '--sorgente', 'progetto=' + s + '/progetto', '--sorgente', 'privato=' + s + '/privato',
            '--sorgente', 'scummvm-salvataggi=' + s + '/svs', '--sorgente', 'scummvm-config=' + s + '/svc'] + list(extra)


def lancia(lav, *extra, pre=None, wrapper=None):
    c = cmd(lav, *extra)
    if wrapper:
        c = ['/usr/bin/python3', wrapper] + c[2:]
    t = time.time()
    r = subprocess.run(c, cwd='/', env=ENV, capture_output=True, text=True, preexec_fn=pre)
    r.durata = time.time() - t
    return r


def snaps(lav, tutte=False):
    d = os.path.join(lav, 'dest', 'istantanee')
    if not os.path.isdir(d):
        return []
    return sorted(n for n in os.listdir(d) if tutte or ('.' not in n))


def esito(lav):
    try:
        return open(os.path.join(lav, 'dest', 'ULTIMO_ESITO')).read().strip()
    except OSError:
        return '(nessuno)'


# ------------------------------------------------------------------ scenari

def s_base(lav):
    fixture(lav, molti=3000)
    r1 = lancia(lav)
    prova('base: primo backup esce 0', r1.returncode == 0, 'rc=%d %s' % (r1.returncode, r1.stderr[-300:]))
    time.sleep(1.1)
    r2 = lancia(lav)
    prova('base: secondo backup esce 0', r2.returncode == 0, 'rc=%d' % r2.returncode)
    a, b = snaps(lav)[-2:]
    d = os.path.join(lav, 'dest', 'istantanee')
    f1 = os.path.join(d, a, 'progetto/molti/000/00010.txt')
    f2 = os.path.join(d, b, 'progetto/molti/000/00010.txt')
    prova('base: file invariato = stesso inode (collegamento fisico)', os.stat(f1).st_ino == os.stat(f2).st_ino)
    q1 = os.path.join(d, a, 'privato/appunti/appunti.sqlite')
    q2 = os.path.join(d, b, 'privato/appunti/appunti.sqlite')
    prova('base: appunti invariato collegato', os.stat(q1).st_ino == os.stat(q2).st_ino)
    prova('base: tempi', True, 'primo %.1f s, secondo %.1f s' % (r1.durata, r2.durata))
    # esclusioni
    p = os.path.join(d, b, 'progetto')
    prova('base: escluso a.o, scummvm, GAME.EXE; tenuti SAVEGAME, CONFIG.U6, a.cpp',
          not os.path.exists(p + '/scummvm-it/engines/a.o') and not os.path.exists(p + '/scummvm-it/scummvm')
          and not os.path.exists(p + '/build/ul6/GAME.EXE') and os.path.exists(p + '/build/ul6/SAVEGAME/OBJLIST')
          and os.path.exists(p + '/build/ul6/CONFIG.U6') and os.path.exists(p + '/scummvm-it/engines/a.cpp'))
    prova('base: collegamento simbolico della campagna resta collegamento',
          os.path.islink(p + '/mappa/studio/_lavoro/f6/prove/campagna/sito/web'))
    # permessi
    dd = os.path.join(lav, 'dest')
    modi = {n: oct(stat.S_IMODE(os.lstat(os.path.join(dd, n)).st_mode)) for n in os.listdir(dd)}
    modi['istantanee/' + b] = oct(stat.S_IMODE(os.lstat(os.path.join(d, b)).st_mode))
    prova('base: permessi', stat.S_IMODE(os.lstat(dd).st_mode) == 0o700, 'dest=%s %s' % (
        oct(stat.S_IMODE(os.lstat(dd).st_mode)), modi))
    v = subprocess.run(['/usr/bin/python3', TOOLS + '/backup.py', '--dest', dd, '--verifica'], cwd='/', env=ENV,
                       capture_output=True, text=True)
    prova('base: --verifica 0 differenze', v.returncode == 0, v.stdout.strip()[-200:])


def s_lucchetto(lav):
    fixture(lav, molti=30000)
    lancia(lav)  # prima istantanea: le seguenti sono piu' lente per il manifesto? no: tanti file
    shutil.rmtree(os.path.join(lav, 'dest'))
    c = cmd(lav)
    pa = subprocess.Popen(c, cwd='/', env=ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    cart = os.path.join(lav, 'dest', 'istantanee')
    for _ in range(400):
        if os.path.isdir(cart) and any(n.startswith('.in-corso-') for n in os.listdir(cart)):
            break
        time.sleep(0.05)
    t = time.time()
    rb = subprocess.run(c, cwd='/', env=ENV, capture_output=True, text=True)
    tb = time.time() - t
    oa, ea = pa.communicate()
    prova('lucchetto: il secondo esce 3 subito', rb.returncode == 3 and tb < 5,
          'rc=%d in %.2f s, stderr=%s' % (rb.returncode, tb, rb.stderr.strip()[-160:]))
    prova('lucchetto: il primo finisce 0', pa.returncode == 0, 'rc=%s' % pa.returncode)
    prova('lucchetto: una sola istantanea, nessuna incompleta', len(snaps(lav, True)) == 1, str(snaps(lav, True)))
    prova('lucchetto: ULTIMO_ESITO e\' quello del primo', 'ok' in esito(lav), esito(lav))


SPAZIO = '''import os, sys, runpy
vero = os.statvfs
class F:
    def __init__(s, v): s.v = v
    def __getattr__(s, k):
        if k == 'f_bavail': return 10
        return getattr(s.v, k)
os.statvfs = lambda p: F(vero(p))
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
'''


def s_spazio(lav):
    fixture(lav)
    r0 = lancia(lav)
    w = os.path.join(lav, 'spazio.py')
    scrivi(w, SPAZIO)
    time.sleep(1.1)
    r = subprocess.run(['/usr/bin/python3', w] + cmd(lav)[1:], cwd='/', env=ENV, capture_output=True, text=True)
    prova('spazio: esce 4', r.returncode == 4, 'rc=%d %s' % (r.returncode, r.stderr.strip()[-200:]))
    prova('spazio: nessuna istantanea nuova o in corso', snaps(lav, True) == snaps(lav) and len(snaps(lav)) == 1,
          str(snaps(lav, True)))
    prova('spazio: ULTIMO_ESITO dice errore', 'spazio insufficiente' in esito(lav), esito(lav))


def _limite(byte):
    import resource

    def f():
        resource.setrlimit(resource.RLIMIT_FSIZE, (byte, byte))
    return f


def s_enospc(lav):
    """Lo spazio che finisce a meta' (simulato con RLIMIT_FSIZE: ogni file oltre 64 KB non si scrive)."""
    fixture(lav)
    lancia(lav)
    scrivi(os.path.join(lav, 'src/progetto/grande.bin'), 'G' * 300000)
    time.sleep(1.1)
    r = lancia(lav, pre=_limite(65536))
    prova('enospc: esce 1', r.returncode == 1, 'rc=%d %s' % (r.returncode, r.stderr.strip()[-300:]))
    prova('enospc: resta una .incompleta', any(n.endswith('.incompleta') for n in snaps(lav, True)),
          str(snaps(lav, True)))
    prova('enospc: ULTIMO_ESITO dice errore', 'ERRORE' in esito(lav), esito(lav))
    time.sleep(1.1)
    r = lancia(lav)
    prova('enospc: il backup dopo esce 0 e toglie la incompleta', r.returncode == 0 and not any(
        n.endswith('.incompleta') for n in snaps(lav, True)), str(snaps(lav, True)))
    ultima = os.path.join(lav, 'dest/istantanee', snaps(lav)[-1], 'progetto/grande.bin')
    prova('enospc: grande.bin intero nell\'ultima', os.path.getsize(ultima) == 300000)


def s_link(lav):
    src = fixture(lav)
    ap = src + '/privato/appunti'
    fuori = os.path.join(lav, 'fuori')
    os.symlink(fuori + '/SEGRETO.txt', ap + '/finto.txt')
    os.symlink(fuori, ap + '/cartella')
    os.symlink(fuori + '/SEGRETO.txt', ap + '/appunti.sqlite-journal')
    os.makedirs(ap + '/sotto')
    os.symlink('../../../../fuori/SEGRETO.txt', ap + '/sotto/relativo')
    os.symlink('/etc/passwd', ap + '/sotto/passwd.sqlite')
    os.mkfifo(ap + '/tubo')
    r = lancia(lav)
    prova('link: esce 0 con avvisi', r.returncode == 0, 'rc=%d' % r.returncode)
    snap = os.path.join(lav, 'dest/istantanee', snaps(lav)[-1])
    g = subprocess.run(['grep', '-r', '-l', 'SEGRETO-DA-NON-COPIARE', snap], capture_output=True, text=True)
    g2 = subprocess.run(['grep', '-r', '-l', 'root:x:0:0', snap], capture_output=True, text=True)
    prova('link: nessun byte di SEGRETO.txt o /etc/passwd nell\'istantanea', not g.stdout and not g2.stdout,
          g.stdout + g2.stdout)
    voci = []
    for c, ds, fs in os.walk(snap + '/privato/appunti'):
        for n in ds + fs:
            voci.append(os.path.relpath(os.path.join(c, n), snap + '/privato/appunti'))
    prova('link: in appunti/ copiati solo i file regolari', sorted(voci) == ['appunti.sqlite', 'sotto'],
          str(sorted(voci)))
    avv = [l for l in r.stderr.splitlines() if 'AVVISO' in l]
    prova('link: un avviso per ogni collegamento e per il FIFO', len(avv) == 6, '%d avvisi' % len(avv))


def s_illeggibile(lav):
    src = fixture(lav)
    lancia(lav)
    scrivi(src + '/progetto/mappa/chiuso.txt', 'non leggibile', 0)
    nonleggibile_appunti = src + '/privato/appunti/di_www.txt'
    scrivi(nonleggibile_appunti, 'x', 0)
    rc = []
    for i in range(3):
        time.sleep(1.1)
        scrivi(src + '/progetto/mappa/lavoro_notte%d.md' % i, 'lavoro nuovo della notte %d\n' % i)
        r = lancia(lav)
        rc.append(r.returncode)
    print('   stderr ultimo:', r.stderr.strip().splitlines()[-3:])
    tutte = snaps(lav, True)
    inc = [n for n in tutte if n.endswith('.incompleta')]
    prova('illeggibile: le tre notti escono', True, 'uscite %s' % rc)
    prova('illeggibile: istantanee buone ripristinabili', True, 'buone=%s incomplete=%s' % (snaps(lav), inc))
    rr = subprocess.run(['/usr/bin/python3', TOOLS + '/backup_ripristina.py', '--dest', os.path.join(lav, 'dest'),
                         '--elenca'], cwd='/', env=ENV, capture_output=True, text=True)
    prova('illeggibile: cio\' che offre il ripristino', True, rr.stdout.strip().replace('\n', ' '))
    ult = os.path.join(lav, 'dest/istantanee', snaps(lav)[-1], 'progetto/mappa/lavoro_notte2.md')
    prova('illeggibile: il lavoro dell\'ultima notte e\' in un\'istantanea ripristinabile', os.path.exists(ult))
    os.chmod(src + '/progetto/mappa/chiuso.txt', 0o644)
    os.chmod(nonleggibile_appunti, 0o644)


def s_tmp(lav):
    """Un nome «.X.tmp» accanto a X in appunti/ (i nomi li sceglie www-data)."""
    src = fixture(lav)
    ap = src + '/privato/appunti'
    scrivi(ap + '/nota', 'CONTENUTO-DI-NOTA\n')
    scrivi(ap + '/.nota.tmp', 'CONTENUTO-DI-PUNTO-NOTA-TMP\n')
    r1 = lancia(lav)
    s1 = os.path.join(lav, 'dest/istantanee', snaps(lav)[-1])
    c1 = sorted(os.listdir(s1 + '/privato/appunti'))
    prova('tmp: prima notte, .nota.tmp nell\'istantanea', '.nota.tmp' in c1, 'rc=%d appunti=%s' % (r1.returncode, c1))
    # forza il caso: la notte prima aveva .nota.tmp (lo facciamo con un'istantanea in cui c'e')
    time.sleep(1.1)
    r2 = lancia(lav)
    s2 = os.path.join(lav, 'dest/istantanee', snaps(lav)[-1])
    c2 = sorted(os.listdir(s2 + '/privato/appunti'))
    v1 = subprocess.run(['/usr/bin/python3', TOOLS + '/backup.py', '--dest', os.path.join(lav, 'dest'), '--verifica',
                         os.path.basename(s1)], cwd='/', env=ENV, capture_output=True, text=True)
    prova('tmp: seconda notte, .nota.tmp nell\'istantanea', '.nota.tmp' in c2, 'rc=%d appunti=%s' % (r2.returncode, c2))
    prova('tmp: la prima istantanea non e\' stata toccata', v1.returncode == 0, v1.stdout.strip()[-300:])


ROT = '''import sys, os, time, json, runpy
stato = sys.argv[1]
t = json.load(open(stato))['t']
t0 = [t]
def finto():
    t0[0] += 0.001
    return t0[0]
time.time = finto
time.sleep = lambda s: t0.__setitem__(0, t0[0] + s)
sys.argv = sys.argv[2:]
try:
    runpy.run_path(sys.argv[0], run_name='__main__')
finally:
    json.dump({'t': t0[0]}, open(stato, 'w'))
'''


def s_rotazione(lav):
    import datetime
    import random
    fixture(lav)
    w = os.path.join(lav, 'rot.py')
    scrivi(w, ROT)
    stato = os.path.join(lav, 'stato.json')
    random.seed(15)
    giorno = datetime.datetime(2026, 10, 16, 4, 47, 0)
    sbagli = []
    fatti = []
    for g in range(150):
        quando = giorno + datetime.timedelta(days=g)
        if 60 <= g < 72:          # macchina spenta per 12 giorni
            continue
        lanci = [quando]
        if random.random() < 0.25:
            lanci.append(quando + datetime.timedelta(hours=random.randint(5, 18)))
        for q in lanci:
            json.dump({'t': q.timestamp()}, open(stato, 'w'))
            scrivi(os.path.join(lav, 'src/progetto/mappa/diario.md'), 'giorno %d %s\n' % (g, q))
            r = subprocess.run(['/usr/bin/python3', w, stato] + cmd(lav)[1:], cwd='/', env=ENV,
                               capture_output=True, text=True)
            if r.returncode:
                sbagli.append((q, r.returncode, r.stderr[-200:]))
            fatti.append(q.strftime('%Y-%m-%d_%H%M%S'))
        ora = snaps(lav)
        # attese: prima di ognuno degli ultimi 14 giorni con istantanea
        giorni = sorted({f[:10] for f in fatti})
        attese = {min(f for f in fatti if f[:10] == d) for d in giorni[-14:]}
        manca = attese - set(ora)
        if manca or len(ora) > 23 or ora[-1] != max(fatti):
            sbagli.append((quando, 'manca %s, %d istantanee' % (sorted(manca), len(ora))))
        # mai tolta e poi tornata
    ora = snaps(lav)
    sett = sorted({datetime.date.fromisoformat(n[:10]).isocalendar()[:2] for n in ora})
    prova('rotazione: 150 giorni senza errori', not sbagli, str(sbagli[:3]))
    prova('rotazione: alla fine', len(ora) <= 23, '%d istantanee, dalla %s alla %s, %d settimane ISO' % (
        len(ora), ora[0], ora[-1], len(sett)))
    dd = subprocess.run(['du', '-sh', os.path.join(lav, 'dest')], capture_output=True, text=True).stdout.split()[0]
    prova('rotazione: spazio', True, dd)
    print('   tenute:', ' '.join(n[:10] for n in ora))


SCENARI = {'base': s_base, 'lucchetto': s_lucchetto, 'spazio': s_spazio, 'enospc': s_enospc, 'link': s_link,
           'illeggibile': s_illeggibile, 'tmp': s_tmp, 'rotazione': s_rotazione}

def s_tmp2(lav):
    """La notte A appunti/ ha solo «.nota.tmp»; la notte B arriva anche «nota»: la copia di «nota» riscrive sul posto
    il file collegato all'istantanea A."""
    src = fixture(lav)
    ap = src + '/privato/appunti'
    scrivi(ap + '/.nota.tmp', 'CONTENUTO-DI-PUNTO-NOTA-TMP\n')
    os.chmod(ap + '/.nota.tmp', 0o644)
    r1 = lancia(lav)
    a = snaps(lav)[-1]
    time.sleep(1.1)
    scrivi(ap + '/nota', 'CONTENUTO-DI-NOTA\n')
    r2 = lancia(lav)
    b = snaps(lav)[-1]
    d = os.path.join(lav, 'dest/istantanee')
    va = subprocess.run(['/usr/bin/python3', TOOLS + '/backup.py', '--dest', os.path.join(lav, 'dest'), '--verifica',
                         a], cwd='/', env=ENV, capture_output=True, text=True)
    prova('tmp2: le due notti escono 0', r1.returncode == 0 and r2.returncode == 0, '%d %d' % (r1.returncode, r2.returncode))
    prova('tmp2: l\'istantanea A (notte prima) e\' intatta', va.returncode == 0, va.stdout.strip().replace('\n', ' | '))
    print('   A/.nota.tmp contiene:', open(d + '/' + a + '/privato/appunti/.nota.tmp').read().strip())
    print('   B/appunti:', sorted(os.listdir(d + '/' + b + '/privato/appunti')))


SCENARI['tmp2'] = s_tmp2


if __name__ == '__main__':
    radice = sys.argv[1]
    scelti = sys.argv[2:] or list(SCENARI)
    for s in scelti:
        print('== %s' % s, flush=True)
        try:
            SCENARI[s](os.path.join(radice, s))
        except Exception as e:  # noqa
            import traceback
            traceback.print_exc()
            prova('%s: eccezione nel banco' % s, False, repr(e))
    print('%d/%d ok' % (sum(1 for _, x in esiti if x), len(esiti)))

