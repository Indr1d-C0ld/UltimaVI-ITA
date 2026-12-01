#!/usr/bin/env python3
"""Verificatore del sito dei fili (F6.4): stampa le righe citate dalle fonti delle sei missioni, dei due traguardi e
dei 17 indizi (percorso:riga[, riga, a-b]) per controllarle a occhio; segnala le righe vuote o fuori dal file."""
import json, os, re, sys
R = '/data/claude/ultima6'
W = R + '/mappa/web/dati'
MISS = ['colomba_di_cove', 'troppo_tardi', 'fiori_per_beyvin', 'carta_di_nathaniel', 'demone_del_deserto', 'due_sorelle']
cat = json.load(open(W + '/catalogo.json'))
ind = json.load(open(W + '/indizi.json'))
fonti = []
for q in cat['quest']:
    if q['id'] in MISS:
        for p in q['passi']:
            fonti.append((q['id'] + '/' + p['id'] + ' [passo]', p['fonte']))
for t in cat['traguardi']:
    if t['id'] in ('fili_ricuciti', 'un_cuore_grande'):
        fonti.append((t['id'] + ' [traguardo]', t['fonte']))
for k, v in ind.items():
    if k.split('/')[0] in MISS:
        fonti.append((k + ' [indizio]', v['fonte']))
RIF = re.compile(r'((?:mod|src)/converse/[\w\']+\.u6s|traduzione/dialoghi\.po|mappa/web/assets/comune\.js):([\d ,\-]+)')
male = 0
for nome, f in fonti:
    print('=' * 100)
    print(nome, '::', f)
    for m in RIF.finditer(f):
        path = os.path.join(R, m.group(1))
        righe = open(path, encoding='latin-1' if path.endswith('.u6s') else 'utf-8').read().split('\n')
        for pezzo in m.group(2).split(','):
            pezzo = pezzo.strip()
            if not pezzo:
                continue
            a, _, b = pezzo.partition('-')
            a = int(a); b = int(b) if b else a
            for n in (a, b) if b != a else (a,):
                if n > len(righe) or not righe[n - 1].strip():
                    print('  !!', m.group(1), n, 'vuota o fuori')
                    male += 1
                else:
                    print('  %s:%d  %s' % (m.group(1), n, righe[n - 1].strip()[:110]))
print('righe vuote o fuori:', male)
