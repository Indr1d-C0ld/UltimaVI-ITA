#!/usr/bin/env python3
"""Scenario della correzione del sito (F6.2, 9/10/2026), sul modello di scenario2.py del verificatore (stesse funzioni di
col_sito_f62.py): Lord British, Anya, Ariana, Geoffrey, Nystul e Mariah conosciuti; poi R02 (Lord British, la lingua),
R04 (Geoffrey, la meditazione: la sua R06 sul karma no) e R07 (Nystul, il libro portato a Mariah, «sempre»).
Le due di Anya (R09, R10) restano da sentire.
Uso: python3 scenario3.py SCRATCH   poi sonda.py SCRATCH sonde/q3_fix.json.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import col_sito_f62 as C      # noqa: E402

sito, _ = C.prepara()
cronista = os.path.join(C.MAPPA, 'cronista.py')
F = {5: 0x01, 2: 0x01, 3: 0x01, 4: 0x01, 15: 0x01, 13: 0x01, 7: 0x01, 6: 0x01, 33: 0x01}
C.scrivi_vivo(sito, cronista, C.stato(F, ora='09:00'))
C.scrivi_vivo(sito, cronista, C.stato(F, ora='09:30'))
F[5] |= 1 << 2                                    # R02
C.scrivi_vivo(sito, cronista, C.stato(F, ora='10:00', gargoyle=1))
F[193] = 0x01                                     # meditato a Compassione
F[7] |= 1 << 1                                    # R04
C.scrivi_vivo(sito, cronista, C.stato(F, ora='10:30', gargoyle=1))
F[33] |= 0x80
F[6] |= 1 << 1                                    # R07
C.scrivi_vivo(sito, cronista, C.stato(F, ora='11:00', gargoyle=1))
print('fatto: %d controlli, %d non tornano' % (len(C.CONTROLLI), sum(1 for ok, _ in C.CONTROLLI if not ok)))
