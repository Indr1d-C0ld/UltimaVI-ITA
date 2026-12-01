#!/usr/bin/env python3
"""Campi cambiati fra due JSON (prima_f65 e oggi), con il testo intero di prima e di oggi."""
import json, sys
def walk(o, path):
    if isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, path + (str(k),))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from walk(v, path + (str(v['id']) if isinstance(v, dict) and 'id' in v else str(i),))
    else: yield path, o
a = dict(walk(json.load(open(sys.argv[1])), ())); b = dict(walk(json.load(open(sys.argv[2])), ()))
for k in sorted(set(a) | set(b)):
    if a.get(k) != b.get(k):
        print('==', '/'.join(k)); print('  PRIMA:', a.get(k)); print('  OGGI :', b.get(k))
