#!/usr/bin/env python3
"""Verificatore (F6.2): le fonti delle voci F6.2 di catalogo.json e indizi.json rilette sui listati di mod/converse.
- sulla_bocca_di_tutti, le_malelingue, un_gargoyle_a_corte: ogni reazione del traguardo ha la riga del suo SETF citata
  (R09 e R10 hanno due SETF diversi sullo stesso bit);
- l'indizio di otto_rune: le righe citate per R01 contengono i bit di custodia che la fonte nomina (13/6, 64/6, 76/4).
Uso: python3 fonti_f62.py   (esce con 1 se una fonte non torna)
"""
import json
import re
import sys

U6 = '/data/claude/ultima6'
cat = json.load(open(U6 + '/mappa/web/dati/catalogo.json', encoding='utf-8'))
ind = json.load(open(U6 + '/mappa/web/dati/indizi.json', encoding='utf-8'))
R = {r['id']: r for r in json.load(open(U6 + '/mappa/web/dati/reazioni.json', encoding='utf-8'))['reazioni']}
male = []


def righe(fn):
    return open(U6 + '/' + fn, encoding='latin-1').read().split('\n')


for t in cat['traguardi']:
    if t['id'] not in ('sulla_bocca_di_tutti', 'le_malelingue', 'un_gargoyle_a_corte'):
        continue
    citate = {(f, int(n)) for f, n in re.findall(r'(mod/converse/\S+?\.u6s):(\d+)', t['fonte'])}
    for k in re.findall(r'\(F6\.2, ([^)]*)\)', t['fonte'])[0].split(', '):
        m = re.search(r'SETF \d+ a :(\d+)', R[k]['fonte'])
        f = re.match(r'(mod/converse/\S+?\.u6s)', R[k]['fonte']).group(1)
        setf = int(m.group(1))
        ok = (f, setf) in citate and 'SETF d3:235 EVAL d3:%d EVAL' % R[k]['bit'] in righe(f)[setf - 1]
        print('%s %s %s: SETF a %s:%d %s' % ('ok ' if ok else 'NO ', t['id'], k, f, setf, 'citato' if ok else 'NON citato'))
        if not ok:
            male.append((t['id'], k))

v = ind['missione_avatar/otto_rune']
m = re.search(r'(mod/converse/A005_Lord_British\.u6s):([\d, -]+) \(F6\.2, R01:', v['fonte'])
f, spec = m.group(1), m.group(2)
nums = set()
for pezzo in spec.split(','):
    a, _, b = pezzo.strip().partition('-')
    nums |= set(range(int(a), int(b or a) + 1))
testo = ' '.join(righe(f)[n - 1] for n in sorted(nums))
for n, b in ((13, 6), (64, 6), (76, 4)):
    ok = 'd3:%d d3:%d FLAG' % (n, b) in testo
    print('%s indizio otto_rune: bit %d/%d nelle righe citate %s:%s' % ('ok ' if ok else 'NO ', n, b, f, spec))
    if not ok:
        male.append(('otto_rune', '%d/%d' % (n, b)))
print('%d fonti che non tornano' % len(male))
sys.exit(1 if male else 0)
