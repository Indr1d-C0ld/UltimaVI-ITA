#!/usr/bin/env python3
"""cronaca.py SITO [--tutto]: le righe del diario della partita viva (dal cronaca.sqlite, in sola lettura), i traguardi,
la memoria 'reazioni' e 'senza_riga'; con --tutto anche le righe di prima del diario."""
import json, sqlite3, sys
sito = sys.argv[1]
db = sqlite3.connect('file:%s/privato/cronaca.sqlite?mode=ro' % sito, uri=True)
for pid, in db.execute('SELECT id FROM partite WHERE unita_in IS NULL ORDER BY id'):
    print('partita', pid)
    for r in db.execute('SELECT id, gioco, tipo, testo, rif FROM eventi WHERE partita=? ORDER BY id', (pid,)):
        if '--tutto' in sys.argv or 'prima del diario' not in r[3]:
            print('  %4d %s %-10s %s [%s]' % r)
    print('  traguardi:', sorted(x[0] for x in db.execute('SELECT traguardo FROM traguardi WHERE partita=?', (pid,))))
    for k in ('reazioni', 'senza_riga'):
        m = db.execute('SELECT valore FROM memoria WHERE partita=? AND chiave=?', (pid, k)).fetchone()
        print('  memoria %s: %s' % (k, m[0] if m else None))
