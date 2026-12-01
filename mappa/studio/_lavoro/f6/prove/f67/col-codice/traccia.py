#!/usr/bin/env python3
"""traccia.py CARTELLA_TELEMETRIA [ATTORI...] [--cambi]: le righe «traccia» del registro (dat_traccia.py), una per
minuto: «g hh:mm n:x,y,z,lavoro ...». Con --cambi solo le righe in cui uno degli attori chiesti si e' spostato."""
import glob
import json
import os
import sys

args = [a for a in sys.argv[2:] if not a.startswith('--')]
cambi = '--cambi' in sys.argv
righe = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], 'SEG-*.jsonl'))):
    for line in open(f, encoding='utf-8'):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get('t') == 'uso' and e.get('cosa') == 'traccia':
            righe.append(e)
prima = None
for e in righe:
    att = args or sorted({k[1:] for k in e if k[0] == 'x' and k[1:].isdigit()}, key=int)
    pos = {n: (e.get('x' + n), e.get('y' + n), e.get('z' + n), e.get('w' + n)) for n in att}
    if cambi and prima is not None and all(pos[n][:3] == prima[n][:3] for n in att):
        continue
    prima = pos
    o = int(e.get('o', 0))
    print('%s %02d:%02d %s' % (e.get('g'), o // 100, o % 100,
          ' '.join('%s:%s,%s,%s,%02x' % (n, p[0], p[1], p[2], int(p[3] or 0)) for n, p in pos.items())))
