#!/usr/bin/env python3
"""svm_vivo.py VARIANTE [PNG...] : karma, ora, flag dei PNG dati e oggetti cercati dal vivo.json che la
ScummVM di prova scrive in SCRATCH/svm/sito_VARIANTE (U6_LIVE_STATE). Con --obj 243,247,131 dice chi
nella compagnia ha quegli oggetti (anche nelle borse)."""
import json, os, sys
S = os.environ.get('SCRATCH', '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f61/dialoghi')
a = sys.argv[1:]
obj = []
if '--obj' in a:
    i = a.index('--obj'); obj = [int(x) for x in a[i + 1].split(',')]; del a[i:i + 2]
v = json.load(open(os.path.join(S, 'svm', 'sito_' + a[0], 'vivo.json')))
f = v['flag']
print('ora %s data %s karma %s compagnia %s' % (v.get('ora'), v.get('data'), v.get('karma'),
      [c.get('nome', c) if isinstance(c, dict) else c for c in v.get('compagnia', [])]))
for n in a[1:]:
    n = int(n)
    print('  %3d flag 0x%s' % (n, f[2 * n:2 * n + 2]))
if obj:
    # inventario della compagnia: [oggetto, qualita', quantita', membro, impugnato], borse comprese
    trovati = [r for r in v.get('inventario', []) if r[0] in obj]
    for r in trovati:
        print('  obj %d (q%d x%d) presso il membro %d' % (r[0], r[1], r[2], r[3]))
    for o in obj:
        if not any(r[0] == o for r in trovati):
            print('  obj %d: nessuno nella compagnia' % o)
