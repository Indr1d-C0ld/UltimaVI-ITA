#!/usr/bin/env python3
"""testi.py CARTELLA_REGISTRO [CONVERSAZIONI.jsonl]: le battute delle reazioni e delle varianti (elenco.json della F6.3,
campo 'it') cercate nel registro delle conversazioni scritto dalla ScummVM (CONV-*.json copiati, o la tabella delle
conversazioni esportata in .jsonl). Per ogni conversazione: quali reazioni/varianti del suo PNG compaiono, testo uguale
al .po (a meno di @, *, a capo e segnaposto $G/$T/$N)."""
import glob
import json
import os
import re
import sys

ELENCO = '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f63/dialoghi/elenco.json'


def norm(t):
    t = t.replace('@', '').replace('*', '').replace('`', '').replace('\t', ' ')
    return ' '.join(t.split())


def regex(t):
    parti = re.split(r'(\$[A-Z0-9])', norm(t))
    return ''.join('.+?' if re.fullmatch(r'\$[A-Z0-9]', p) else re.escape(p) for p in parti)


e = json.load(open(ELENCO, encoding='utf-8'))
per_png = {}
for r in e['reazioni']:
    per_png.setdefault(r['npc'], []).append((r['id'], r['it']))
for v in e['dopo_la_reazione']:
    npc = int(re.search(r'/[AB](\d{3})_', v['listato']).group(1))
    lett = re.search(r'/([AB])\d{3}_', v['listato']).group(1)
    if lett == 'B':
        continue
    per_png.setdefault(npc, []).append(('%s/%s' % (v['reazione'], v['parole']), v['it']))

conv = []
for a in sys.argv[1:]:
    if os.path.isdir(a):
        for f in sorted(glob.glob(os.path.join(a, 'CONV-*.json'))):
            conv.append((os.path.basename(f), json.load(open(f, encoding='utf-8'))))
    else:
        for i, riga in enumerate(open(a, encoding='utf-8')):
            conv.append(('%s:%d' % (os.path.basename(a), i + 1), json.loads(riga)))
for nome, c in conv:
    testo = ' '.join(norm(r['testo']) for r in c['righe'] if r['chi'] != 'avatar')
    trovate = [k for k, it in per_png.get(c['npc'], []) if re.search(regex(it), testo)]
    print('%s npc %s: %s' % (nome, c['npc'], trovate or '-'))
