#!/usr/bin/env python3
"""confronta_f65.py [CASO...]: i casi della F6.5 rifatti col binario finale della F6.7 (esiti/CASO_f67_1, da svm.py
qui accanto) accanto a quelli della F6.5 (../../../f65/motore/esiti/CASO_dopo_1, il binario con la correzione della D52).
Per ogni caso confronta: le righe dette nei dialoghi (CONV-*.json), il karma e gli oggetti cambiati nella compagnia
(vivo.json prima e dopo), karma, flag e inventari dei PNG nel salvataggio, e il registro degli eventi senza i campi
del tempo e della sessione (svm.eventi_normalizzati). Collaudo ScummVM della F6.7 (col-scummvm), 14/10/2026."""
import glob
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import svm  # noqa: E402

PRIMA = os.path.join(QUI, '../../../f65/motore/esiti')
ORA = os.path.join(QUI, 'esiti')
# campi che cambiano con la sessione o con l'ora del muro, e il registro degli oggetti mossi dall'autosalvataggio
VIA = set(svm.TEMPO) | {'x', 'y', 'z', 'r'}


def carica(d):
    p = os.path.join(d, 'esito.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def eventi(e):
    out = []
    for ev in svm.eventi_normalizzati(e):
        ev = {k: v for k, v in ev.items() if k not in VIA}
        if ev.get('t') == 'stato':      # lo stato periodico porta l'ora del muro
            continue
        out.append(ev)
    return out


def main():
    casi = json.load(open(os.path.join(QUI, 'casi.json'), encoding='utf-8'))
    scelti = sys.argv[1:]
    uguali = diversi = mancanti = 0
    for c in casi:
        n = c['nome']
        if scelti and n not in scelti:
            continue
        a = carica(os.path.join(PRIMA, n + '_dopo_1'))
        b = carica(os.path.join(ORA, n + '_f67_1'))
        if not a or not b:
            print('%-26s manca un esito (F6.5 %s, F6.7 %s)' % (n, bool(a), bool(b)))
            mancanti += 1
            continue
        diff = []
        ca, cb = svm.conversazioni(os.path.join(PRIMA, n + '_dopo_1')), svm.conversazioni(os.path.join(ORA, n + '_f67_1'))
        if ca != cb:
            diff.append('dialogo: %d righe contro %d' % (len(ca), len(cb)))
            for x, y in zip(ca, cb):
                if x != y:
                    diff.append('   F6.5 %s\n   F6.7 %s' % (x[:150], y[:150]))
                    break
        for k in ('karma_salvato', 'flag_salvati', 'inventari'):
            if a.get(k) != b.get(k):
                diff.append('%s: %s contro %s' % (k, str(a.get(k))[:200], str(b.get(k))[:200]))
        if 'vivo_prima' in a and 'vivo_prima' in b:
            da = svm.differenze(a['vivo_prima'], a['vivo_dopo'])
            db = svm.differenze(b['vivo_prima'], b['vivo_dopo'])
            if da != db:
                diff.append('oggetti della compagnia: %s contro %s' % (da, db))
            if (a['vivo_prima'].get('karma'), a['vivo_dopo'].get('karma')) != (b['vivo_prima'].get('karma'), b['vivo_dopo'].get('karma')):
                diff.append('karma in vivo.json diverso')
        ea, eb = eventi(a), eventi(b)
        tipi_a = [x.get('t') for x in ea]
        tipi_b = [x.get('t') for x in eb]
        if [x for x in ea if x.get('t') in ('scambio', 'karma', 'dialogo', 'flag')] != \
                [x for x in eb if x.get('t') in ('scambio', 'karma', 'dialogo', 'flag')]:
            diff.append('registro (scambio, karma, dialogo, flag) diverso')
            for x, y in zip([x for x in ea if x.get('t') in ('scambio', 'karma', 'dialogo', 'flag')],
                            [x for x in eb if x.get('t') in ('scambio', 'karma', 'dialogo', 'flag')]):
                if x != y:
                    diff.append('   F6.5 %s\n   F6.7 %s' % (json.dumps(x, ensure_ascii=False)[:200], json.dumps(y, ensure_ascii=False)[:200]))
                    break
        extra = sorted(set(tipi_b) - set(tipi_a))
        if diff:
            diversi += 1
            print('%-26s DIVERSO' % n)
            for d in diff:
                print('   ' + d)
        else:
            uguali += 1
            print('%-26s uguale: %d righe di dialogo, karma %s, %d eventi%s' % (
                n, len(cb), b.get('karma_salvato'), len(eb), (' (tipi nuovi: %s)' % extra) if extra else ''))
    print('\nESITO: %d uguali, %d diversi, %d senza esito' % (uguali, diversi, mancanti))


if __name__ == '__main__':
    main()
