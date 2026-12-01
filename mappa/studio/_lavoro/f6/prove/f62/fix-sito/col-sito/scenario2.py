#!/usr/bin/env python3
"""Secondo scenario del verificatore (F6.2): rifa' da capo il sito di prova SCRATCH/sito (dati e cronista di oggi) e ci
fa girare il cronista su pochi stati. Con --vuoto si ferma prima del primo stato (un sito senza cronaca).
  stati: Lord British, Anya, Ariana, Geoffrey conosciuti, nessuna reazione; poi soltanto R02 (Lord British, la lingua).
Uso: python3 scenario2.py SCRATCH [--vuoto]   poi sonda.py sulle pagine.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import col_sito_f62 as C      # noqa: E402

sito, _ = C.prepara()
cronista = os.path.join(C.MAPPA, 'cronista.py')
if '--vuoto' not in sys.argv:
    F = {5: 0x01, 2: 0x01, 3: 0x01, 4: 0x01, 15: 0x01, 13: 0x01, 7: 0x01}
    C.scrivi_vivo(sito, cronista, C.stato(F, ora='09:00'))
    C.scrivi_vivo(sito, cronista, C.stato(F, ora='09:30'))
    F[5] |= 1 << 2
    C.scrivi_vivo(sito, cronista, C.stato(F, ora='10:00', gargoyle=1))
print('fatto: %d controlli, %d non tornano' % (len(C.CONTROLLI), sum(1 for ok, _ in C.CONTROLLI if not ok)))
