#!/usr/bin/env python3
"""Banco di prova di tools/backup.py e tools/backup_ripristina.py (F6.9), su sorgenti finte in una cartella di
lavoro (di serie lo scratch di questa sessione, o --lavoro). Non legge e non scrive i dati veri.

    python3 mappa/studio/_lavoro/f6/prove/f69/backup/banco_backup.py [--lavoro CARTELLA]
"""
import argparse
import datetime
import fcntl
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time

PROGETTO = os.path.abspath(os.path.join(os.path.dirname(__file__), *(['..'] * 7)))
TOOLS = os.path.join(PROGETTO, 'tools')
sys.path.insert(0, TOOLS)
import backup  # noqa: E402

esiti = []


def prova(nome, cond, dettaglio=''):
    esiti.append((nome, bool(cond)))
    print('%s  %s%s' % ('ok  ' if cond else 'NO  ', nome, ('  [' + dettaglio + ']') if dettaglio and not cond else ''))


def scrivi(p, testo='x'):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w') as f:
        f.write(testo)


def db(p, righe=3):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    c = sqlite3.connect(p)
    c.execute('CREATE TABLE IF NOT EXISTS t (a)')
    c.executemany('INSERT INTO t VALUES (?)', [(i,) for i in range(righe)])
    c.commit()
    c.close()


def conta(p):
    c = sqlite3.connect(p)
    try:
        return c.execute('SELECT count(*) FROM t').fetchone()[0]
    finally:
        c.close()


def lancia(lav, *extra, env=None):
    return subprocess.run(lancia.cmd(lav, *extra), capture_output=True, text=True, env=env)


def _cmd(lav, *extra):
    return [sys.executable, os.path.join(TOOLS, 'backup.py'), '--dest', os.path.join(lav, 'dest'),
           '--sorgente', 'progetto=' + os.path.join(lav, 'progetto'),
           '--sorgente', 'privato=' + os.path.join(lav, 'privato'),
           '--sorgente', 'scummvm-salvataggi=' + os.path.join(lav, 'svm-share'),
           '--sorgente', 'scummvm-config=' + os.path.join(lav, 'svm-config')] + list(extra)


lancia.cmd = _cmd


def ultima(lav):
    return os.path.join(lav, 'dest', 'istantanee', backup.istantanee(os.path.join(lav, 'dest'))[-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lavoro', default='/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/'
                                        'scratchpad/f69/backup/banco')
    lav = os.path.abspath(ap.parse_args().lavoro)
    if os.path.exists(lav):
        backup.rimuovi_albero(lav)
    os.makedirs(lav)
    P, V = os.path.join(lav, 'progetto'), os.path.join(lav, 'privato')
    fuori = os.path.join(lav, 'fuori-segreto.txt')
    scrivi(fuori, 'NON DEVE ENTRARE NEL BACKUP')
    # progetto finto
    scrivi(P + '/tools/u6it.py', 'print(1)')
    scrivi(P + '/tools/__pycache__/u6it.cpython-313.pyc', 'pyc')
    scrivi(P + '/scummvm-it/engines/a.cpp', 'int a;')
    scrivi(P + '/scummvm-it/engines/a.o', 'OBJ')
    scrivi(P + '/scummvm-it/engines/libx.a', 'AR')
    scrivi(P + '/scummvm-it/engines/.deps/a.d', 'dep')
    scrivi(P + '/scummvm-it/scummvm', 'ELF')
    scrivi(P + '/scummvm-it/dati/ultima.dat', 'dat')
    scrivi(P + '/build/ul6/GAME.EXE', 'exe')
    scrivi(P + '/build/ul6/SAVEGAME/OBJBLKAA', 'save')
    scrivi(P + '/build/ul6/CONFIG.U6', 'cfg')
    scrivi(P + '/build/schermata.png', 'png')
    os.makedirs(P + '/mappa/web/inc')
    scrivi(P + '/mappa/web/inc/comune.php', '<?php')
    os.makedirs(P + '/mappa/studio/_lavoro/f6/prove/campagna/sito')
    os.symlink(P + '/mappa/web/inc', P + '/mappa/studio/_lavoro/f6/prove/campagna/sito/inc')
    os.symlink(fuori, P + '/mappa/link-fuori.txt')
    os.symlink('../tools/u6it.py', P + '/mappa/link-relativo.py')
    db(P + '/mappa/studio/_lavoro/f6/prove/campagna/sito/privato/cronaca.sqlite', 5)
    scrivi(P + '/mappa/studio/_lavoro/f6/prove/f61/rotto.sqlite', 'questo non e\' un database')
    os.symlink('cronaca.sqlite', P + '/mappa/studio/_lavoro/f6/prove/campagna/sito/privato/alias.sqlite')
    # privato finto
    db(V + '/cronaca.sqlite', 7)
    scrivi(V + '/vivo.json', '{}')
    db(V + '/appunti/appunti.sqlite', 4)
    scrivi(V + '/appunti/ritratti/001.png', 'png')
    os.symlink(fuori, V + '/appunti/trappola.txt')
    os.symlink(lav, V + '/appunti/trappola-cartella')
    os.mkfifo(V + '/appunti/tubo')
    scrivi(lav + '/svm-share/saves/ultima6.000', 'svm')
    scrivi(lav + '/svm-config/scummvm.ini', '[scummvm]')

    # 1. il primo backup
    r = lancia(lav)
    prova('1 primo backup: uscita 0', r.returncode == 0, r.stderr[-800:])
    s1 = ultima(lav)
    q = lambda *p: os.path.join(s1, *p)
    prova('1 esclusi: .o .a .deps binario __pycache__ e build/ul6 tranne SAVEGAME e CONFIG.U6',
          not any(os.path.lexists(q('progetto', x)) for x in (
              'scummvm-it/engines/a.o', 'scummvm-it/engines/libx.a', 'scummvm-it/engines/.deps',
              'scummvm-it/scummvm', 'tools/__pycache__', 'build/ul6/GAME.EXE')))
    prova('1 tenuti: sorgenti, dati, SAVEGAME, CONFIG.U6, le schermate di build/',
          all(os.path.isfile(q('progetto', x)) for x in (
              'scummvm-it/engines/a.cpp', 'scummvm-it/dati/ultima.dat', 'build/ul6/SAVEGAME/OBJBLKAA',
              'build/ul6/CONFIG.U6', 'build/schermata.png', 'tools/u6it.py')))
    prova('1 collegamenti simbolici copiati come collegamenti (stesso bersaglio)',
          os.path.islink(q('progetto/mappa/studio/_lavoro/f6/prove/campagna/sito/inc'))
          and os.readlink(q('progetto/mappa/link-fuori.txt')) == fuori
          and os.readlink(q('progetto/mappa/link-relativo.py')) == '../tools/u6it.py'
          and os.path.islink(q('progetto/mappa/studio/_lavoro/f6/prove/campagna/sito/privato/alias.sqlite')))
    segreto = subprocess.run(['grep', '-rl', 'NON DEVE ENTRARE', s1], capture_output=True, text=True).stdout
    prova('1 nessun collegamento seguito: il file fuori non e\' nell\'istantanea', segreto == '', segreto)
    prova('1 cronaca.sqlite (fidato) copiata con l\'API: 7 righe', conta(q('privato/cronaca.sqlite')) == 7)
    prova('1 il .sqlite della campagna copiato con l\'API: 5 righe',
          conta(q('progetto/mappa/studio/_lavoro/f6/prove/campagna/sito/privato/cronaca.sqlite')) == 5)
    prova('1 un .sqlite rotto delle prove copiato come byte, con un avviso',
          open(q('progetto/mappa/studio/_lavoro/f6/prove/f61/rotto.sqlite')).read().startswith('questo')
          and 'rotto.sqlite' in r.stdout + r.stderr)
    prova('1 appunti/: database e ritratto copiati come byte, 0600',
          conta(q('privato/appunti/appunti.sqlite')) == 4
          and oct(os.stat(q('privato/appunti/ritratti/001.png')).st_mode & 0o777) == '0o600')
    prova('1 appunti/: collegamenti e FIFO saltati, con avviso',
          not os.path.lexists(q('privato/appunti/trappola.txt'))
          and not os.path.lexists(q('privato/appunti/trappola-cartella'))
          and not os.path.lexists(q('privato/appunti/tubo'))
          and r.stderr.count('collegamento simbolico') == 2 and 'tubo' in r.stderr)
    prova('1 salvataggi e configurazione di ScummVM', os.path.isfile(q('scummvm-salvataggi/saves/ultima6.000'))
          and os.path.isfile(q('scummvm-config/scummvm.ini')))
    prova('1 cartella del backup 0700', oct(os.stat(os.path.join(lav, 'dest')).st_mode & 0o777) == '0o700')
    voci, diff = backup.verifica(s1)
    prova('1 MANIFESTO.md5 riletto senza differenze', voci and not diff, str(diff))
    md5c = subprocess.run(['md5sum', '-c', '--quiet', 'MANIFESTO.md5'], cwd=s1, capture_output=True, text=True)
    prova('1 il manifesto si controlla anche con md5sum -c', md5c.returncode == 0, md5c.stdout + md5c.stderr)
    esito = open(os.path.join(lav, 'dest', 'ULTIMO_ESITO')).read()
    prova('1 ULTIMO_ESITO dice ok con gli avvisi', ' ok (' in esito, esito)

    # 2. il secondo backup: tutto collegato al primo, anche le copie fatte a mano
    time.sleep(1.1)
    scrivi(P + '/tools/u6it.py', 'print(2)')
    r = lancia(lav, '--silenzioso')
    s2 = ultima(lav)
    prova('2 secondo backup: uscita 0, a video solo gli avvisi', r.returncode == 0 and 'INFO' not in r.stdout,
          r.stdout[-300:])
    ino = lambda s, p: os.lstat(os.path.join(s, p)).st_ino
    prova('2 file uguali collegati alla notte prima (rsync --link-dest)',
          ino(s1, 'progetto/scummvm-it/engines/a.cpp') == ino(s2, 'progetto/scummvm-it/engines/a.cpp'))
    prova('2 un file cambiato ha una copia nuova', ino(s1, 'progetto/tools/u6it.py') != ino(s2, 'progetto/tools/u6it.py')
          and open(os.path.join(s1, 'progetto/tools/u6it.py')).read() == 'print(1)')
    prova('2 database uguali (API e byte) collegati alla notte prima',
          ino(s1, 'privato/cronaca.sqlite') == ino(s2, 'privato/cronaca.sqlite')
          and ino(s1, 'privato/appunti/appunti.sqlite') == ino(s2, 'privato/appunti/appunti.sqlite'))
    m = open(os.path.join(lav, 'dest', 'registro.log')).read()
    prova('2 il manifesto riprende gli md5 dei file collegati', '(0 MB riletti' in m.split('--- backup')[-1], m[-500:])

    # 3. un database scritto durante la copia: si aspetta il lucchetto di SQLite
    db(V + '/cronaca.sqlite', 3)          # 10 righe
    scrittore = subprocess.Popen([sys.executable, '-c', '''
import sqlite3, time, sys
c = sqlite3.connect(sys.argv[1], isolation_level=None)
c.execute("BEGIN EXCLUSIVE"); c.execute("INSERT INTO t VALUES (99)")
print("preso", flush=True); time.sleep(4); c.execute("COMMIT")
''', V + '/appunti/appunti.sqlite'], stdout=subprocess.PIPE, text=True)
    scrittore.stdout.readline()
    t0 = time.time()
    r = lancia(lav)
    scrittore.wait()
    s3 = ultima(lav)
    prova('3 appunti.sqlite bloccato da uno scrittore: si aspetta e si copia dopo il COMMIT (5 righe)',
          r.returncode == 0 and conta(os.path.join(s3, 'privato/appunti/appunti.sqlite')) == 5
          and time.time() - t0 >= 3, r.stderr[-500:])
    prova('3 cronaca.sqlite cambiata: copia nuova con 10 righe', conta(os.path.join(s3, 'privato/cronaca.sqlite')) == 10)

    # 3b. un SIGTERM (il timeout, lo spegnimento) a meta': rsync fermato, istantanea .incompleta, uscita 1
    scrittore = subprocess.Popen([sys.executable, '-c', '''
import sqlite3, time, sys
c = sqlite3.connect(sys.argv[1], isolation_level=None)
c.execute("BEGIN EXCLUSIVE"); c.execute("INSERT INTO t VALUES (98)")
print("preso", flush=True); time.sleep(8); c.execute("ROLLBACK")
''', V + '/appunti/appunti.sqlite'], stdout=subprocess.PIPE, text=True)
    scrittore.stdout.readline()
    b = subprocess.Popen(lancia.cmd(lav), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(3)
    b.terminate()
    out, err = b.communicate()
    scrittore.wait()
    inc = [n for n in os.listdir(os.path.join(lav, 'dest', 'istantanee')) if n.endswith('.incompleta')]
    prova('3b SIGTERM a meta\': uscita 1, istantanea .incompleta, il registro lo dice',
          b.returncode == 1 and len(inc) == 1 and 'SIGTERM' in err, '%s %s %s' % (b.returncode, inc, err[-300:]))
    r = lancia(lav)
    prova('3b il backup dopo riesce e toglie la .incompleta', r.returncode == 0 and not [
        n for n in os.listdir(os.path.join(lav, 'dest', 'istantanee')) if n.endswith('.incompleta')], r.stderr[-300:])

    # 4. lucchetto: un secondo backup insieme esce con 3
    with open(os.path.join(lav, 'dest', '.lucchetto'), 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        r = lancia(lav)
    prova('4 un altro backup in corso: uscita 3', r.returncode == 3, str(r.returncode))

    # 5. spazio: con un margine enorme esce con 4 e non crea niente
    prima = set(os.listdir(os.path.join(lav, 'dest', 'istantanee')))
    codice = ('import sys; sys.path.insert(0, %r); import backup; backup.MARGINE = 1 << 60; sys.argv = %r; '
              'sys.exit(backup.main())' % (TOOLS, ['backup.py'] + [
                  '--dest', os.path.join(lav, 'dest'), '--sorgente', 'progetto=' + P, '--sorgente', 'privato=' + V,
                  '--sorgente', 'scummvm-salvataggi=', '--sorgente', 'scummvm-config=']))
    r = subprocess.run([sys.executable, '-c', codice], capture_output=True, text=True)
    prova('5 spazio insufficiente: uscita 4, nessuna istantanea nuova',
          r.returncode == 4 and set(os.listdir(os.path.join(lav, 'dest', 'istantanee'))) == prima, r.stderr[-300:])

    # 6. una sorgente obbligatoria che manca: uscita 1, istantanea .incompleta, non usata come base
    n_prima = backup.istantanee(os.path.join(lav, 'dest'))
    r = subprocess.run([sys.executable, os.path.join(TOOLS, 'backup.py'), '--dest', os.path.join(lav, 'dest'),
                        '--sorgente', 'progetto=' + P, '--sorgente', 'privato=' + lav + '/non-c-e',
                        '--sorgente', 'scummvm-salvataggi=', '--sorgente', 'scummvm-config='],
                       capture_output=True, text=True)
    inc = [n for n in os.listdir(os.path.join(lav, 'dest', 'istantanee')) if n.endswith('.incompleta')]
    prova('6 sorgente mancante: uscita 1, una .incompleta, ULTIMO_ESITO dice ERRORE',
          r.returncode == 1 and len(inc) == 1 and backup.istantanee(os.path.join(lav, 'dest')) == n_prima
          and 'ERRORE' in open(os.path.join(lav, 'dest', 'ULTIMO_ESITO')).read(), r.stderr[-300:])
    # un backup interrotto a meta' (processo ucciso)
    os.mkdir(os.path.join(lav, 'dest', 'istantanee', '.in-corso-2026-01-01_000000'))
    time.sleep(1.1)
    r = lancia(lav)
    resti = [n for n in os.listdir(os.path.join(lav, 'dest', 'istantanee')) if not backup.RE_ISTANTANEA.match(n)]
    prova('6 il backup riuscito dopo toglie la .incompleta e quella interrotta', r.returncode == 0 and not resti,
          str(resti))

    # 7. rotazione
    nomi = [(datetime.date(2026, 10, 15) - datetime.timedelta(days=i)).isoformat() + '_044700' for i in range(70)]
    nomi += ['2026-10-15_120000', '2026-10-14_120000']
    t = backup.da_tenere(nomi)
    giorni = sorted({n[:10] for n in t})
    prova('7 da_tenere: le 14 giornaliere (la prima di ogni giorno), l\'ultima di 8 settimane, la piu\' recente',
          len([g for g in giorni if g >= '2026-10-02']) == 14 and '2026-10-15_044700' in t
          and '2026-10-15_120000' in t and '2026-10-14_120000' not in t and len(t) == 14 + 5 + 1,
          '%d %s' % (len(t), sorted(t)))
    prova('7 da_tenere: con un giorno solo resta quello', backup.da_tenere(['2026-10-15_044700']) == {'2026-10-15_044700'})
    cart = os.path.join(lav, 'dest', 'istantanee')
    for i in range(1, 40):
        d = os.path.join(cart, (datetime.date(2026, 9, 1) - datetime.timedelta(days=i)).isoformat() + '_044700')
        os.makedirs(d + '/progetto/sola-lettura')
        os.chmod(d + '/progetto/sola-lettura', 0o500)
    time.sleep(1.1)
    r = lancia(lav)
    rimaste = backup.istantanee(os.path.join(lav, 'dest'))
    attese = backup.da_tenere(rimaste)
    prova('7 la rotazione toglie le vecchie (anche con cartelle senza scrittura) e tiene le regole',
          r.returncode == 0 and set(rimaste) == attese and len(rimaste) <= 14 + 8, '%d %s' % (len(rimaste), r.stderr[-300:]))

    # 8. ripristino
    rip = os.path.join(lav, 'ripristino')
    R = lambda *a: subprocess.run([sys.executable, os.path.join(TOOLS, 'backup_ripristina.py'),
                                   '--dest', os.path.join(lav, 'dest')] + list(a), capture_output=True, text=True)
    os.mkdir(rip)
    r = R('--in', rip)
    prova('8 il ripristino rifiuta una cartella che esiste', r.returncode == 2 and 'esiste' in r.stderr, r.stderr)
    os.rmdir(rip)
    r = R('--in', os.path.join(lav, 'dest', 'dentro'))
    prova('8 il ripristino rifiuta una cartella dentro il backup', r.returncode == 2, r.stderr)
    r = R('--in', '/data/claude/ultima6/ripristino-no')
    prova('8 il ripristino rifiuta una cartella dentro il progetto', r.returncode == 2 and not os.path.exists(
        '/data/claude/ultima6/ripristino-no'), r.stderr)
    r = R('--in', rip)
    prova('8 ripristino in una cartella nuova, riletto contro il manifesto', r.returncode == 0 and '0 differenze' in r.stdout,
          r.stdout + r.stderr)
    s = ultima(lav)
    prova('8 il ripristino e\' una copia vera, non collegata all\'istantanea',
          os.lstat(os.path.join(rip, 'privato/cronaca.sqlite')).st_ino != os.lstat(os.path.join(s, 'privato/cronaca.sqlite')).st_ino)
    prova('8 i collegamenti restano collegamenti', os.readlink(os.path.join(rip, 'progetto/mappa/link-fuori.txt')) == fuori)
    r = R('--confronta', rip)
    prova('8 confronto con gli originali: nessun errore', r.returncode == 0, r.stdout[-800:])
    time.sleep(1.1)
    scrivi(P + '/tools/u6it.py', 'print(3)')
    r = R('--confronta', rip)
    prova('8 un originale cambiato dopo il backup non e\' un errore', r.returncode == 0 and '1 cambiati dopo' in r.stdout,
          r.stdout[-400:])
    with open(os.path.join(rip, 'progetto/scummvm-it/engines/a.cpp'), 'w') as f:
        f.write('rovinato')
    r = R('--confronta', rip)
    prova('8 un file del ripristino diverso da un originale fermo e\' un errore', r.returncode == 1 and 'a.cpp' in r.stdout,
          r.stdout[-400:])
    rip2 = os.path.join(lav, 'ripristino2')
    r = R('--in', rip2, '--solo', 'privato')
    prova('8 --solo privato', r.returncode == 0 and sorted(x for x in os.listdir(rip2) if os.path.isdir(os.path.join(rip2, x))) == ['privato'],
          r.stdout + r.stderr)

    ok = sum(1 for _, e in esiti if e)
    print('\n%d prove, %d superate, %d fallite' % (len(esiti), ok, len(esiti) - ok))
    backup.rimuovi_albero(lav)
    return 0 if ok == len(esiti) else 1


if __name__ == '__main__':
    sys.exit(main())
