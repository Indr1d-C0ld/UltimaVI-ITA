#!/usr/bin/env python3
"""Collaudo F6.3: tempi di Sotterranei.di() (salvataggi.py) a parete e in CPU, anche per i punti senza nome.
Uso: tempi_sotterranei.py GIOCO SITO   (GIOCO con MAP, CHUNKS, TILEFLAG, SAVEGAME/OBJBLKAI-DI; SITO con dati/ingressi.json)"""
import random, sys, time
sys.path.insert(0, '/data/claude/ultima6/mappa')
import salvataggi as S
so = S.Sotterranei(sys.argv[1], sys.argv[2])
so.di(99, 99, 1)
random.seed(1)
L = 256 * 256
pr = [k for k in range(4 * L) if so.piedi[k]]
peg = {'nome': [0, 0], 'senza': [0, 0]}
n = {'nome': 0, 'senza': 0}
for k in random.sample(pr, 600):
    so.trovati.clear()
    t0, c0 = time.perf_counter(), time.process_time()
    r = so.di(k % 256, (k % L) // 256, k // L + 1)
    t, c = time.perf_counter() - t0, time.process_time() - c0
    q = 'nome' if r else 'senza'
    n[q] += 1
    peg[q] = [max(peg[q][0], t), max(peg[q][1], c)]
for q in peg:
    print('%-5s %3d punti: peggiore %.0f ms a parete, %.0f ms di CPU' % (q, n[q], 1000 * peg[q][0], 1000 * peg[q][1]))
