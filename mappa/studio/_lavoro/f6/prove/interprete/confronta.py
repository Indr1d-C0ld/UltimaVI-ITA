"""Confronta proto.json di questa cartella (u6interp) con quello della ricerca (interp.py), voce per voce.

    python3 confronta.py [altro_proto.json]

«n» (quante osservazioni fanno la voce) ed «esempio» (il percorso piu' corto, a pari lunghezza il primo
trovato) dipendono da quanti stati la visita unisce: si contano a parte. Si contano a parte anche «righe»
(i numeri di riga del listato da cui viene la voce) e, per il dialogo, «mod» (se il listato sta in
mod/converse): cambiano quando un listato passa da src/ a mod/ o vi si aggiungono righe, mentre merce, prezzi,
mondi e testi restano gli stessi. Tutto il resto deve coincidere.

Nota del 9/10/2026: con la misura rifatta in scratch sui listati di oggi (rifai_misura.py con QUI e CACHE in
scratch; Anya e Tiberius in mod/converse dalla F6.1), la versione di prima contava 4 «differenze di
sostanza»: il «mod» e i numeri di riga di quei due dialoghi. Con «righe» e «mod» a parte sono 0, come con
proto.json di questa cartella; Anya e Tiberius passano fra i cosmetici (20 dialoghi invece di 19).
"""
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
a = json.load(open(os.path.join(os.path.dirname(QUI), 'botteghe', 'proto.json')))
b = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(QUI, 'proto.json')))
A = {x['dialogo']: x for x in a['botteghe']}
B = {x['dialogo']: x for x in b['botteghe']}
print('dialoghi: ricerca %d, u6interp %d' % (len(A), len(B)))
for d in sorted(set(A) ^ set(B)):
    print('  solo in', 'ricerca' if d in A else 'u6interp', d)
COSMETICI = ('n', 'esempio', 'righe')     # delle voci
COSMETICI_DIALOGO = ('mod',)              # del dialogo


def sostanza(v):
    return json.dumps({k: w for k, w in v.items() if k not in COSMETICI}, sort_keys=True)


diff = 0
cosmetici = []
stati = []
for d in sorted(set(A) & set(B)):
    x, y = A[d], B[d]
    campi = {}
    for k in x:
        if k in ('esplorazione', 'voci'):
            continue
        if x[k] != y.get(k):
            if k in COSMETICI_DIALOGO:
                campi['%s %r -> %r' % (k, x[k], y.get(k))] = 1
                continue
            print('%s: %s diverso: %r -> %r' % (d, k, x[k], y.get(k)))
            diff += 1
    sx, sy = [sostanza(v) for v in x['voci']], [sostanza(v) for v in y['voci']]
    if sorted(sx) != sorted(sy):
        diff += 1
        print('%s: voci %d -> %d' % (d, len(sx), len(sy)))
        for v in sorted(set(sx) - set(sy)):
            print('   - ', v[:400])
        for v in sorted(set(sy) - set(sx)):
            print('   + ', v[:400])
    else:
        # stesse voci, a meno dei campi cosmetici: si appaiano per sostanza, nell'ordine in cui compaiono
        coda = {}
        for s, vy in zip(sy, y['voci']):
            coda.setdefault(s, []).append(vy)
        for s, vx in zip(sx, x['voci']):
            vy = coda[s].pop(0)
            for k in COSMETICI:
                if vx.get(k) != vy.get(k):
                    campi[k] = campi.get(k, 0) + 1
    if campi:
        cosmetici.append('%s (%s)' % (d, ', '.join(
            ('%s in %d voci' % (k, v)) if k in COSMETICI else k for k, v in sorted(campi.items()))))
    ex = {(i['mondo'], i['lavoro']): i for i in x['esplorazione']}
    for i in y['esplorazione']:
        j = ex.get((i['mondo'], i['lavoro']))
        if j:
            stati.append((d, i['mondo'], i['lavoro'], j['stati'], i['stati'], j['troncato'], i['troncato']))
print('voci uguali tranne %s (e dialoghi con %s diverso): %d dialoghi'
      % (', '.join(COSMETICI), ', '.join(COSMETICI_DIALOGO), len(cosmetici)))
for c in cosmetici:
    print('   ', c)
print('differenze di sostanza:', diff)
camb = [s for s in stati if s[3] != s[4] or s[5] != s[6]]
print('esplorazioni: %d, con un numero di stati diverso: %d (ricerca %d stati, u6interp %d)'
      % (len(stati), len(camb), sum(s[3] for s in stati), sum(s[4] for s in stati)))
if '-v' in sys.argv:
    for s in camb:
        print('   %s %s/%s stati %d -> %d troncato %s -> %s' % s)
