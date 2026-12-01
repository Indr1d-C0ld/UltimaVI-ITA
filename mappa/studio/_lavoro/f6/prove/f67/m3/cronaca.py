#!/usr/bin/env python3
"""cronaca.py SITO: le righe del diario (eventi) della Cronaca di una copia del sito, con tipo e rif, e la memoria
'canto' della partita (per le prove della F6.7, lavoro motore 3; legge una copia del database, non lo tocca)."""
import json
import os
import shutil
import sqlite3
import sys
import tempfile

sito = sys.argv[1]
d = tempfile.mkdtemp()
src = os.path.join(sito, 'privato', 'cronaca.sqlite')
for ext in ('', '-wal', '-shm'):
    if os.path.exists(src + ext):
        shutil.copy(src + ext, os.path.join(d, 'c.sqlite' + ext))
db = sqlite3.connect(os.path.join(d, 'c.sqlite'))
cols = [r[1] for r in db.execute('PRAGMA table_info(eventi)')]
for r in db.execute('SELECT * FROM eventi ORDER BY id'):
    e = dict(zip(cols, r))
    print('%4s p%s %-10s %-9s rif=%-5s %s' % (e.get('id'), e.get('partita'), e.get('ora') or e.get('gioco') or '', e.get('tipo'),
                                         e.get('rif'), e.get('testo')))
try:
    for r in db.execute("SELECT partita, chiave, valore FROM memoria WHERE chiave IN ('canto','canto_seq')"):
        print('memoria', r[0], r[1], r[2][:600])
except sqlite3.Error as ex:
    print('memoria:', ex)
shutil.rmtree(d)
