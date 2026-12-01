#!/usr/bin/env python3
"""Verificatore dei registri F6.5. Per ogni citazione percorso:riga nei JSON del sito e del manuale, verso i file che la
F6.5 ha cambiato (mod/converse, traduzione/dialoghi.po, tools/u6interp.py, tools/test_u6interp.py, scummvm-it), confronta
il contenuto (finestra di 3 righe) della riga citata oggi con quello della riga citata nello stesso campo prima della F6.5
(mappa/studio/_lavoro/f6/prima_f65). Uso: citazioni.py [--prima-scummvm DIR] [file JSON ...]"""
import json, os, re, sys
P = '/data/claude/ultima6'
PRIMA = P + '/mappa/studio/_lavoro/f6/prima_f65'
args = sys.argv[1:]
PS = None
if args and args[0] == '--prima-scummvm':
    PS = args[1]; args = args[2:]
FILES = args or ['mappa/web/dati/catalogo.json', 'mappa/web/dati/indizi.json', 'mappa/web/dati/manuale.json',
                 'mappa/manuale/motori.json', 'mappa/web/dati/reazioni.json', 'mappa/web/dati/album.json']
rx = re.compile(r'((?:mod/converse/|src/converse/|traduzione/|tools/|scummvm-it/[\w/.-]*?/)?[A-Za-z0-9_./-]+\.(?:u6s|po|py|cpp|h)):'
                r'((?:\d+(?:-\d+)?)(?:,\s*\d+(?:-\d+)?)*)')
_cache = {}
def leggi(path, prima):
    k = (path, prima)
    if k in _cache: return _cache[k]
    cand = []
    if prima:
        if path.startswith('scummvm-it/'):
            if PS: cand.append(os.path.join(PS, path[len('scummvm-it/'):]))
            cand.append(os.path.join(P, path))   # file non toccati dalla F6.5: uguali
        else:
            cand.append(os.path.join(PRIMA, path))
            if path.startswith(('src/', 'tools/README')) or not path.startswith(('mod/', 'traduzione/', 'tools/')):
                cand.append(os.path.join(P, path))
    else:
        cand.append(os.path.join(P, path))
    for c in cand:
        if os.path.exists(c):
            _cache[k] = open(c, encoding='utf-8', errors='replace').read().split('\n'); return _cache[k]
    _cache[k] = None; return None
def walk(o, path):
    if isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, path + (str(k),))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from walk(v, path + (str(v['id']) if isinstance(v, dict) and 'id' in v else str(i),))
    elif isinstance(o, str): yield path, o
def citazioni(s):
    out = []; base = None
    for m in rx.finditer(s):
        p = m.group(1)
        if '/' in p: base = p.rsplit('/', 1)[0]
        elif base: p = base + '/' + p
        else: continue
        nums = []
        for part in re.split(r',\s*', m.group(2)):
            a, _, b = part.partition('-'); nums.append(int(a))
            if b: nums.append(int(b))
        out.append((p, nums))
    return out
def fin(L, n):
    if L is None or n < 1 or n > len(L): return None
    return tuple(x.strip() for x in L[max(0, n - 2):n + 1])
CAMBIATI = ('mod/converse/', 'traduzione/dialoghi.po', 'tools/u6interp.py', 'tools/test_u6interp.py', 'scummvm-it/')
tot = male = 0
for f in FILES:
    cur = dict(walk(json.load(open(os.path.join(P, f))), ()))
    pf = os.path.join(PRIMA, f)
    old = dict(walk(json.load(open(pf)), ())) if os.path.exists(pf) else {}
    for path, s in cur.items():
        c1 = [c for c in citazioni(s) if c[0].startswith(CAMBIATI)]
        if not c1: continue
        c0 = [c for c in citazioni(old.get(path, '')) if c[0].startswith(CAMBIATI)]
        d0 = {}
        for p, ns in c0: d0.setdefault(p, []).append(ns)
        for p, ns in c1:
            L1 = leggi(p, False)
            for n in ns:
                tot += 1
                w1 = fin(L1, n)
                if w1 is None:
                    male += 1; print('FUORI', f, '/'.join(path), '%s:%d' % (p, n)); continue
                # la stessa citazione nel campo di prima?
                trovata = False
                for q in [p] + ([p.replace('mod/converse/', 'src/converse/')] if p.startswith('mod/') else []):
                    L0 = leggi(q, True)
                    for ns0 in d0.get(q, []) + ([ns] if q == p and s == old.get(path) else []):
                        if any(fin(L0, n0) == w1 for n0 in ns0): trovata = True
                if not trovata and s == old.get(path):
                    male += 1
                    L0 = leggi(p, True)
                    print('CAMPO IDENTICO, RIGA SPOSTATA', f, '/'.join(path), '%s:%d' % (p, n))
                    print('    oggi :', (L1[n-1] if L1 else '')[:110]); print('    prima:', (L0[n-1] if L0 and n <= len(L0) else '')[:110])
                elif not trovata and path in old:
                    print('NUOVA o CAMBIATA (da guardare a mano)', f, '/'.join(path), '%s:%d' % (p, n), '|', L1[n-1].strip()[:90])
print('citazioni verso file cambiati', tot, 'da correggere', male)
