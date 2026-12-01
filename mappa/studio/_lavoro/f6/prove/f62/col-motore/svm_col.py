#!/usr/bin/env python3
"""Verifica della correzione della D52 (a) (F6.5) su dialoghi che il collaudo del motore non copriva: lo stesso
banco in ScummVM di ../../f65/motore/svm.py, con i miei casi (casi.json qui), il display :83 e la scratch
.../scratchpad/f65/col-motore. Binari: prima (v2.9.0 + la patch di prima_f65/scummvm.diff), dopo (scummvm-it/scummvm,
F6.5), pulito (v2.9.0 + tools/scummvm-it.patch, compilato su un albero pulito): vanno messi in SCRATCH a mano.

    python3 svm_col.py prova CASO --binari prima,dopo,pulito
    python3 svm_col.py tabella CASO
"""
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f65/motore')
import svm  # noqa: E402

svm.QUI = QUI
svm.SCRATCH = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f65/col-motore'
svm.DISPLAY = ':83'
svm.BINARI = {b: os.path.join(svm.SCRATCH, 'scummvm_' + b) for b in ('prima', 'dopo', 'pulito')}
svm.ESITI = os.path.join(QUI, 'esiti')
svm.INTERESSANTI = svm.INTERESSANTI + (149,)

if __name__ == '__main__':
    sys.exit(svm.main())
