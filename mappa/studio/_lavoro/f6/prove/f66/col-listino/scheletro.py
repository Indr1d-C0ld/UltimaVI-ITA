#!/usr/bin/env python3
"""Lo scheletro commerciale di un listato: le righe che contano per il listino (numeri nel testo, oro, oggetti,
lavoro, bit, tabelle). Uso: scheletro.py NOME [NOME...]  (A017_Peyton o Peyton). Legge mod/converse prima di src/."""
import os, re, sys, glob
R = '/data/claude/ultima6'
PAT = re.compile(r'd3:88|d4:|OBJCOUNT|DELETE|NEW |GIVE|32 VAR|FLAG|SETF|CLEARF|CANCARRY|WEIGHT|INPUT|ASKC|DATA|BYTE|WORD|'
                 r'INDEXOF|HEAL|CURE|RESURRECT|SLEEP|HORSE|20 VAR|"[^"]*\d[^"]*"|gold|JUMP L\d+$|^L\d+:|KEYWORDS')
for n in sys.argv[1:]:
    c = glob.glob(os.path.join(R, 'mod/converse', '*%s*.u6s' % n)) or glob.glob(os.path.join(R, 'src/converse', '*%s*.u6s' % n))
    for p in c:
        print('=====', p)
        for i, l in enumerate(open(p, encoding='latin-1'), 1):
            if PAT.search(l):
                print('%4d %s' % (i, l.rstrip()[:200]))
