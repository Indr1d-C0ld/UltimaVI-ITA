#!/usr/bin/env python3
"""F6.3, agente CRONISTA: un riscontro indipendente da salvataggi.Sotterranei. Rifa' con la Mappa del banco di prova
(f6/prove/banco/banco.py: MAP, CHUNKS, TILEFLAG) e con le scale a pioli (305: fotogramma 0 in discesa, 1 in salita) e
le buche (308) dei blocchi sotterranei SAVEGAME/OBJBLKAI-DI il riempimento a piedi da ogni ingresso di
mappa/web/dati/ingressi.json, e confronta il livello piu' profondo raggiunto e gli ingressi raggiunti con 'fondo' e
'rete'. Il 9/10/2026 tornano tutti e 24, coi file di build/ul6 e di ul6 (solo letti).

    python3 fondo_e_rete.py [CARTELLA_DEL_GIOCO]      (di serie /data/claude/ultima6/build/ul6)
    python3 fondo_e_rete.py CARTELLA --acqua          anche l'acqua (TILEFLAG 0x01) praticabile: le Fogne arrivano al
                                                      4 e alla Grotta dei Bucanieri, la Grotta della Palude al 4
"""
import collections
import json
import os
import struct
import sys

sys.path.insert(0, '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/banco')
import banco  # noqa: E402

G = next((a for a in sys.argv[1:] if not a.startswith('--')), '/data/claude/ultima6/build/ul6')
ACQUA = '--acqua' in sys.argv
m = banco.Mappa(G)
ingressi = json.load(open('/data/claude/ultima6/mappa/web/dati/ingressi.json'))['ingressi']
passaggi = collections.defaultdict(list)
for z in range(1, 5):
    d = open(os.path.join(G, 'SAVEGAME', 'OBJBLK%sI' % chr(64 + z)), 'rb').read()
    for i in range(struct.unpack_from('<H', d, 0)[0]):
        st, b0, b1, b2, o1, o2, _q, _l = d[2 + 8 * i:10 + 8 * i]
        if st & 0x18:
            continue
        x, y, zz = b0 + ((b1 & 3) << 8), ((b1 & 0xfc) >> 2) + ((b2 & 0xf) << 6), (b2 & 0xf0) >> 4
        obj, fot = o1 + ((o2 & 3) << 8), o2 >> 2
        if (obj == 305 and fot == 0 or obj == 308) and zz < 4:
            passaggi[(x, y, zz)].append((x, y, zz + 1))
        elif obj == 305 and fot == 1 and zz > 1:
            passaggi[(x, y, zz)].append((x, y, zz - 1))


def pratica(x, y, z):
    if not (0 <= x < 256 and 0 <= y < 256):
        return False
    f = m.f1[m.terreno(x, y, z)]
    return not f & 2 or (ACQUA and f & 1)


arrivi = {(a['ax'], a['ay'], a['az']): v['id'] for v in ingressi for a in v['passaggi']}
uguali = 0
for v in ingressi:
    inizio = [(a['ax'], a['ay'], a['az']) for a in v['passaggi']]
    visti, coda, fondo, rete = set(inizio), collections.deque(inizio), 0, set()
    while coda:
        x, y, z = coda.popleft()
        fondo = max(fondo, z)
        if (x, y, z) in arrivi:
            rete.add(arrivi[(x, y, z)])
        for p in [(x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z)] + passaggi.get((x, y, z), []):
            if p not in visti and 1 <= p[2] <= 4 and pratica(*p):
                visti.add(p)
                coda.append(p)
    ok = fondo == v['fondo'] and sorted(rete) == sorted(v['rete'])
    uguali += ok
    print('%-22s fondo %d (ingressi.json %d)  rete %s  %s' % (v['id'], fondo, v['fondo'], sorted(rete),
                                                              'uguale' if ok else 'DIVERSO'))
print('%d ingressi su %d come in ingressi.json' % (uguali, len(ingressi)))
