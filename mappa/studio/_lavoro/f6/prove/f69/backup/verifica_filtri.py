#!/usr/bin/env python3
"""F6.9, backup: i filtri di rsync (FILTRI_PROGETTO + FILTRI_SQLITE di tools/backup.py) e la regola in Python
(backup.escluso, che usa il ripristino per il confronto) devono dire la stessa cosa sul progetto vero.
Fa un rsync --dry-run (non scrive niente: la destinazione e' una cartella vuota dello scratch) e confronta gli elenchi.

    python3 mappa/studio/_lavoro/f6/prove/f69/backup/verifica_filtri.py
"""
import os
import subprocess
import sys
import tempfile

PROGETTO = os.path.abspath(os.path.join(os.path.dirname(__file__), *(['..'] * 7)))
sys.path.insert(0, os.path.join(PROGETTO, 'tools'))
import backup  # noqa: E402

with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as vuota:
    filtri = ['--filter=' + f for f in backup.FILTRI_PROGETTO + backup.FILTRI_SQLITE]
    out = subprocess.run(['rsync', '-a', '-n', '--out-format=%n'] + filtri + [PROGETTO + '/', vuota + '/'],
                         capture_output=True, text=True, check=True).stdout
rs = {l.rstrip('/') for l in out.splitlines() if l and l != './'}
py = set()
for cart, dirs, files in os.walk(PROGETTO):
    rc = os.path.relpath(cart, PROGETTO)
    rc = '' if rc == '.' else rc
    tieni = []
    for d in dirs:
        r = (rc + '/' + d).lstrip('/')
        if backup.escluso('progetto', r):
            continue
        py.add(r)
        if not os.path.islink(os.path.join(cart, d)):
            tieni.append(d)
    dirs[:] = tieni
    for f in files:
        r = (rc + '/' + f).lstrip('/')
        if not backup.escluso('progetto', r) and not f.endswith('.sqlite'):
            py.add(r)
solo_rs, solo_py = sorted(rs - py), sorted(py - rs)
print('rsync %d voci, Python %d voci' % (len(rs), len(py)))
for x in solo_rs[:20]:
    print('solo rsync:', x)
for x in solo_py[:20]:
    print('solo Python:', x)
esclusi = [l for l in rs if l.endswith(('.o', '.a', '.pyc')) or '/.deps' in l or l == 'scummvm-it/scummvm'
           or (l.startswith('build/ul6/') and l.split('/')[2] not in ('SAVEGAME', 'CONFIG.U6'))]
print('voci che dovevano restare fuori e rsync copierebbe: %d' % len(esclusi))
sys.exit(1 if solo_rs or solo_py or esclusi else 0)
