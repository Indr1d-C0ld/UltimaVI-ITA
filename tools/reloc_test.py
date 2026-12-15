"""Collaudo rilocazione: testi allungati/accorciati, poi rilettura e confronto strutturale.

  python3 tools/reloc_test.py   (legge ul6/; esce con 1 se una prova diverge)
"""
import copy
import sys

import u6conv
from roundtrip import scripts


def shape(sc):
    out = []
    for t in sc.toks:
        if t.kind == 'jump':
            out.append(('jump', t.target))
        elif t.kind == 'stmt':
            out.append(('stmt', t.op, tuple((v.kind if v.loc is None else 'loc', v.value if v.loc is None else v.loc) for v in t.vals)))
        elif t.kind == 'text':
            out.append(('text',))
        else:
            out.append((t.kind, t.data if t.kind != 'data' else len(t.data)))
    return out


def mutate(sc, how):
    sc = copy.deepcopy(sc)
    for t in sc.toks:
        if t.kind == 'text':
            t.data = t.data + b' e poi ancora un bel po\' di testo in italiano' * 3 if how == 'long' else t.data[:1]
    return sc


bad = 0
n = 0
grown = 0
for name, k, s in scripts():
    sc = u6conv.parse(s)
    for how in ('long', 'short'):
        m = mutate(sc, how)
        b = u6conv.assemble(m)
        grown += sum(1 for t in m.toks if t.kind == 'stmt' for v in t.vals if v.loc is not None and v.kind == 'd2')
        r = u6conv.parse(b)
        n += 1
        if shape(r) != shape(m):
            bad += 1
            if bad < 5:
                a, c = shape(r), shape(m)
                i = next(i for i in range(min(len(a), len(c))) if a[i] != c[i]) if len(a) == len(c) else 'len %d/%d' % (len(a), len(c))
                print(name, k, how, 'diverge a', i)
print(n, 'prove,', bad, 'divergenti')
sys.exit(1 if bad or n == 0 else 0)
