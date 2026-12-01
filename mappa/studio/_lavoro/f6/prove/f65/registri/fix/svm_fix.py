#!/usr/bin/env python3
"""Correzione «registri» della F6.5 (9/10/2026, sera): rifaccio in ScummVM le prove dei maestri d'ascia del collaudo del
motore (f6/prove/f62/col-motore: casi.json e scenari/ di la', letti e basta), col banco di f6/prove/f65/motore/svm.py,
sul mio display :93 e nella mia scratch. Esiti qui, in esiti/. Binario: la COPIA di scummvm-it/scummvm di oggi
(«dopo», sha1 f23e99d4b769), da mettere in SCRATCH/scummvm_dopo prima di lanciare.

    python3 svm_fix.py prova peer_scialuppa peer_tre_scialuppe --binari dopo
"""
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PROVE = os.path.abspath(os.path.join(QUI, '..', '..', '..'))          # f6/prove
sys.path.insert(0, os.path.join(PROVE, 'f65', 'motore'))
import svm  # noqa: E402

svm.QUI = os.path.join(PROVE, 'f62', 'col-motore')                     # casi.json e scenari/ del collaudatore
svm.SCRATCH = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f65/fix-registri/motore'
svm.DISPLAY = ':93'
svm.BINARI = {'dopo': os.path.join(svm.SCRATCH, 'scummvm_dopo')}
svm.ESITI = os.path.join(QUI, 'esiti')
svm.INTERESSANTI = svm.INTERESSANTI + (149,)

if __name__ == '__main__':
    sys.exit(svm.main())
