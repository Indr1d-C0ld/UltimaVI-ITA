#!/usr/bin/env python3
"""strofe_lunghe.py: le strofe coi nomi piu' lunghi dei luoghi (PROGETTO_F6.md §4.2), composte con le funzioni del
cronista (mappa/cronista.py: luogo_cantato, per_pergamena, a_capo, i modelli MODELLI_CANTO e RITORNELLI_CANTO) come
le compone CantoBivacco.strofa: una quartina di due imprese (un luogo e un oggetto, la rima ABCB) e un distico col
ritornello. Stampa le righe e quante sono; con --file PRIVATO N SCARTO K scrive la K-esima come canto_bivacco.txt
(via scrivi_canto.py). Per le prove della F6.7, lavoro motore 3."""
import json
import os
import subprocess
import sys
sys.path.insert(0, '/data/claude/ultima6/mappa')
import cronista as c

luoghi = json.load(open('/data/claude/ultima6/mappa/web/dati/luoghi.json'))
luoghi = luoghi.get('luoghi', luoghi) if isinstance(luoghi, dict) else luoghi
nomi = sorted((c.luogo_cantato(l) for l in luoghi if isinstance(l, dict)), key=lambda t: -len(t[1]))
strofe = []
for nome, arrivo, plur in nomi[:3]:
    for luogo_mod in c.MODELLI_CANTO['luogo']:
        for ogg_mod in c.MODELLI_CANTO['oggetto']:
            if luogo_mod[3] != ogg_mod[3]:
                continue
            versi = [c.maiuscola(luogo_mod[1].format(nome=nome, arrivo=arrivo, accoglie='accolgono' if plur else 'accoglie')),
                     luogo_mod[2],
                     c.maiuscola(ogg_mod[1].format(oggetto='la Runa della Spiritualità')), ogg_mod[2]]
            righe = [r for v in versi for r in c.a_capo(c.per_pergamena(v))]
            strofe.append((len(righe), versi, righe))
    for luogo_mod in c.MODELLI_CANTO['luogo']:
        versi = [c.maiuscola(luogo_mod[1].format(nome=nome, arrivo=arrivo, accoglie='accolgono' if plur else 'accoglie')),
                 luogo_mod[2], c.RITORNELLI_CANTO[luogo_mod[3]][0]]
        righe = [r for v in versi for r in c.a_capo(c.per_pergamena(v))]
        strofe.append((len(righe), versi, righe))
strofe = [s for s in strofe if s[0] <= c.MAX_RIGHE_CANTO]
strofe.sort(key=lambda s: -s[0])
if '--file' in sys.argv:
    i = sys.argv.index('--file')
    priv, n, scarto, k = sys.argv[i + 1:i + 5]
    righe = strofe[int(k)][2]
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scrivi_canto.py'),
                    priv, n, scarto] + righe, check=True)
else:
    for k, (n, versi, righe) in enumerate(strofe[:12]):
        print('%d: %d righe, versi %s' % (k, n, ' / '.join(versi)))
        for r in righe:
            print('   |%-17s| %d' % (r, len(r)))
