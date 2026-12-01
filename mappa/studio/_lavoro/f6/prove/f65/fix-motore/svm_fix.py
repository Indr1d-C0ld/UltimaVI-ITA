#!/usr/bin/env python3
"""La prova del collaudatore (caso peer_tre_scialuppe di ../../f62/col-motore/casi.json, scenario
../../f62/col-motore/scenari/peer_scialuppa.json) rifatta nella ScummVM della F6.5, dopo la correzione «motore»
dell'interprete (la scorta del PNG con le qualita' vere): lo stesso banco di ../motore/svm.py, col display :92 e la
scratch .../scratchpad/f65/fix-motore. Il binario «dopo» e' una COPIA di scummvm-it/scummvm messa in SCRATCH a mano.

    cp /data/claude/ultima6/scummvm-it/scummvm SCRATCH/scummvm_dopo
    python3 svm_fix.py prova peer_tre_scialuppe --binari dopo

Esiti in esiti/peer_tre_scialuppe_dopo_N/ (esito.json, schermate, conversazione, registro degli eventi).
"""
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
COLLAUDO = '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f62/col-motore'
sys.path.insert(0, '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f65/motore')
import svm  # noqa: E402

svm.QUI = COLLAUDO                      # casi.json e scenari/ del collaudatore, letti e basta
svm.SCRATCH = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f65/fix-motore'
svm.DISPLAY = ':92'
svm.BINARI = {'dopo': os.path.join(svm.SCRATCH, 'scummvm_dopo')}
svm.ESITI = os.path.join(QUI, 'esiti')
svm.INTERESSANTI = svm.INTERESSANTI + (149,)

if __name__ == '__main__':
    sys.exit(svm.main())
