#!/usr/bin/env python3
"""prova_presentazione.py: la correzione proposta per presentazione() di mappa/strumenti/genera_album.py (collaudo
ScummVM della F6.4), provata senza toccare il progetto. Oggi presentazione() prende il primo ramo dopo KEYWORDS "job"
e non salta gli IF: nel listato F6.4 dell'artigiano (mod/converse/B073_Goodscrafter.u6s, risposta "job") il primo
ramo e' la variante dopo la chiusura di «Troppo tardi?», quindi album.json (e la scheda dei Personaggi, a ogni livello
di spoiler) dice «E avere di nuovo un motivo per fabbricare manufatti.» mentre il gioco dice «Ma non avere piu'
motivo, ormai, di fabbricare manufatti.». La correzione salta i rami IF sui bit del PNG stesso (d3:235 ... FLAG): la
presentazione e' quella della partita nuova. Stampa i listati (src + mod, come genera_album.py) la cui presentazione
cambierebbe: deve essere il solo B073_Goodscrafter, che torna all'originale."""
import glob
import os
import re
import sys
sys.path.insert(0, '/data/claude/ultima6/mappa/strumenti')
import genera_album as g  # noqa: E402


def presentazione2(righe, ctx, po):
    for i, r in enumerate(righe):
        m = re.match(r'\s*KEYWORDS "(.*)"', r)
        if not m or 'job' not in m.group(1).split(','):
            continue
        pezzi = []
        salta = 0
        for r2 in righe[i + 1:]:
            if salta:
                if re.match(r'\s*IF\b', r2):
                    salta += 1
                elif re.match(r'\s*ENDIF\b', r2):
                    salta -= 1
                continue
            if re.match(r'\s*IF d3:235 .*\bFLAG\b', r2):   # un ramo sui bit del PNG stesso: non e' la partita nuova
                salta = 1
                continue
            if re.match(r'\s*(KEYWORDS|JUMP|BYE|ENDANSWER|ASK|ELSE|L\d+:)', r2):
                break
            t = g.TESTO.match(r2)
            if t:
                en = t.group(1).encode('latin-1').decode('unicode_escape')
                e = po.get((ctx, en))
                pezzi.append(e.msgstr if e and e.msgstr else en)
        testo = g.pulisci(' '.join(pezzi))
        if testo:
            return testo
    return ''


po = g.u6po.read(os.path.join(g.RADICE, 'traduzione', 'dialoghi.po'))
listati = {os.path.basename(f): f for f in glob.glob(os.path.join(g.RADICE, 'src', 'converse', '*.u6s'))}
listati.update({os.path.basename(f): f for f in glob.glob(os.path.join(g.RADICE, 'mod', 'converse', '*.u6s'))})
cambia = 0
for b, f in sorted(listati.items()):
    righe = open(f, encoding='latin-1').read().split('\n')
    a, n = g.presentazione(righe, b[:-4], po), presentazione2(righe, b[:-4], po)
    if a != n:
        cambia += 1
        print(b, '\n  oggi:             ', a, '\n  con la correzione:', n)
print('listati con la presentazione diversa: %d su %d' % (cambia, len(listati)))
