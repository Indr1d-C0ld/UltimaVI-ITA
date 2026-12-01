#!/usr/bin/env python3
"""Fa girare il gruppo F6.7 del banco del cronista senza toccare il banco, come f67/canto-cronista/prova_gruppo.py:
carica f61/cronista/banco_cronista.py come modulo, ne toglie le prove e ci mette quelle dei file dati (di serie
f67/canto-cronista/gruppo_f67.py), poi le esegue come fa il suo main(). Correzione del 14/10/2026.
uso: prova_gruppo.py [--radice DIR] [--cronista FILE] [--gruppo FILE...] [--solo NOME...] [-v]"""
import argparse
import importlib.util
import os
import shutil
import sys
import tempfile
import time
import traceback
import types

QUI = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(QUI, '..', '..', 'f61', 'cronista', 'banco_cronista.py')
ap = argparse.ArgumentParser()
ap.add_argument('--radice', default=None)
ap.add_argument('--cronista', default='/data/claude/ultima6/mappa/cronista.py')
ap.add_argument('--gruppo', nargs='*', default=[os.path.join(QUI, '..', 'canto-cronista', 'gruppo_f67.py')])
ap.add_argument('--solo', nargs='*', default=None)
ap.add_argument('-v', action='store_true')
a = ap.parse_args()
spec = importlib.util.spec_from_file_location('banco_cronista', BANCO)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
B.PROVE.clear()
for g in a.gruppo:
    exec(compile(open(g, encoding='utf-8').read(), os.path.basename(g), 'exec'), vars(B))
B.ARGS = types.SimpleNamespace(radice=tempfile.mkdtemp(prefix='banco_f67_', dir=a.radice),
                               web='/data/claude/ultima6/mappa/web', sovrapposti=[], togli=[], cronista=a.cronista)
sys.path.append('/data/claude/ultima6/mappa')
spec = importlib.util.spec_from_file_location('cronista', a.cronista)
B.C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B.C)
tot = []
try:
    for gruppo, nome, f in B.PROVE:
        if a.solo and nome not in a.solo:
            continue
        e = B.Esito(gruppo, nome)
        t0 = time.monotonic()
        try:
            f(e)
        except Exception:
            e.fatti.append((False, 'eccezione:\n' + traceback.format_exc()))
        ok = bool(e.fatti) and all(x for x, _ in e.fatti)
        tot.append((ok, len(e.fatti), sum(1 for x, _ in e.fatti if x)))
        print('%-9s %-30s %s  (%d controlli, %.1f s)' % (gruppo, nome, 'OK' if ok else 'NON TORNA', len(e.fatti),
                                                        time.monotonic() - t0))
        for x, t in e.fatti:
            if not x or a.v:
                print('    %s %s' % ('ok ' if x else 'NO ', t.replace('\n', '\n        ')))
finally:
    shutil.rmtree(B.ARGS.radice, ignore_errors=True)
print('\nF6.7      %d prove su %d, %d controlli su %d' % (sum(1 for x in tot if x[0]), len(tot), sum(x[2] for x in tot),
                                                      sum(x[1] for x in tot)))
sys.exit(0 if all(x[0] for x in tot) else 1)
