#!/usr/bin/env python3
"""F6.6, correzione delle pagine (14/10/2026): ../pagine/col_pagine.py tale e quale, ma sulla copia del sito in SCRATCH
con AGENDA_SCUMMVM_COL_GIORNO = false in assets/comune.js, cioe' con la regola di ScummVM di prima della F6.7 (D40).

Perche': col_pagine.py e' stato scritto quando la costante era false (ScummVM senza il giorno della settimana: Dr Cat
che in ScummVM apre a mezzogiorno, Taynith ogni sera, le ore di Mandrake secondo l'altro motore); la F6.7 l'ha messa a
true in mappa/web/assets/comune.js:164 (f6/prove/f67/m1/LEGGIMI.txt:37), e da allora quei controlli non possono
tornare. Questa copia prova che il ramo 'scummvm' delle pagine funziona ancora, per quando servisse. Il file vero non
si tocca: si cambia solo la copia che banco_pagine.Banco.prepara fa in SCRATCH/sito.

    python3 col_regola_vecchia.py SCRATCH [--dati spoiler|reale|FILE] [--esiti FILE]
"""
import os
import runpy
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PAGINE = os.path.join(QUI, '..', 'pagine')
sys.path.insert(0, os.path.abspath(PAGINE))
import banco_pagine as bp  # noqa: E402

VERA, VECCHIA = 'var AGENDA_SCUMMVM_COL_GIORNO = true;', 'var AGENDA_SCUMMVM_COL_GIORNO = false;'
_prepara = bp.Banco.prepara


def prepara(self):
    d = _prepara(self)
    p = os.path.join(d, 'assets', 'comune.js')
    t = open(p, encoding='utf-8').read()
    if VERA not in t:
        raise SystemExit('comune.js: la riga «%s» non c\'e\' piu\'' % VERA)
    open(p, 'w', encoding='utf-8').write(t.replace(VERA, VECCHIA))
    print('copia del sito con la regola di ScummVM senza il giorno (%s)' % VECCHIA, flush=True)
    return d


bp.Banco.prepara = prepara
sys.argv = [os.path.join(PAGINE, 'col_pagine.py')] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
