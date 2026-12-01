#!/usr/bin/env python3
"""F6.6, correzione «traguardi» (9/10/2026, sera): «Lo sconto dei soci» torna al solo bit 7 di Budo (D41 a). Il titolo
promette lo sconto: e' vero che, con quel bit, Budo vende scontato e, senza, a prezzo pieno?

Fa girare il listato di Budo (src/converse/B016_Budo.u6s) con l'interprete del progetto (tools/u6interp.py,
esplora()) in due mondi uguali, Avatar e Dupre con 5000 monete, uno senza bit e uno col bit 7 di Budo (115), e per
ogni merce comprata raccoglie il prezzo pagato per pezzo (le monete tolte dal DELETE diviso i pezzi del NEW che segue).
Atteso: senza bit i prezzi di L013 (5, 5, 7, 15, 10, 5, 20, 40), col bit quelli di L014 (3, 3, 5, 9, 6, 3, 12, 24),
per tutte e otto le merci. Vale nei due motori: e' il dialogo, uguale nell'originale e in ScummVM.

Uso: python3 prova_sconto.py     Esce con 1 se qualcosa non torna.
"""
import collections
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PROGETTO = os.path.abspath(os.path.join(QUI, *['..'] * 7))
sys.path.insert(0, os.path.join(PROGETTO, 'tools'))
import u6interp as U       # noqa: E402

BUDO = 115
ORO = 88
# L015 (gli oggetti) e i prezzi di L013 e L014, nell'ordine di L016 (Torch, Oil, Lockpick, Gem, Backpack, Bag, Shovel,
# Powder Keg): src/converse/B016_Budo.u6s:328-335
MERCI = [90, 83, 63, 77, 99, 188, 104, 223]
PIENO = [5, 5, 7, 15, 10, 5, 20, 40]
SCONTO = [3, 3, 5, 9, 6, 3, 12, 24]


def prezzi(lst, bit):
    m = U.Mondo(npc=BUDO, compagnia=(1, 2), oro=5000, bit={BUDO: bit}, bit_propri=0, bit_altri=0,
                nome='bit %#04x' % bit)
    segs, info = U.esplora(lst, m, max_input=6, max_domande=2, pota_dopo_oro=True, max_stati=20000)
    visti = collections.defaultdict(set)
    righe = set()
    for s in segs:
        ev = s.events
        for i, e in enumerate(ev):
            if e[0] != 'tolti' or (e[3] & 0x3ff) != ORO or not e[4]:
                continue
            dopo = [x for x in ev[i + 1:i + 4] if x[0] == 'new']
            if dopo:
                n = dopo[0]
                pezzi = n[5] if n[5] > 1 else 1
                visti[n[3] & 0x3ff].add(e[4] / pezzi)
                righe.add((e[1], n[1]))
    return visti, righe


def main():
    lst = U.Listato(U.trova_listato(str(BUDO)))
    rel = os.path.relpath(lst.path, PROGETTO)
    male = 0
    for bit, attesi, nome in ((0, PIENO, 'senza il bit 7 (non socio)'), (0x80, SCONTO, 'col bit 7 (socio)')):
        visti, righe = prezzi(lst, bit)
        print('%s, %s: pagamento e merce alle righe %s' % (rel, nome, ', '.join('%d/%d' % r for r in sorted(righe))))
        for obj, p in zip(MERCI, attesi):
            v = sorted(visti.get(obj, ()))
            ok = v == [float(p)]
            male += not ok
            print('  %-4s %-28s %s  (atteso %d)' % ('OK' if ok else 'NO', U.nome_oggetto(obj),
                                                    ', '.join('%g' % x for x in v) or 'mai comprato', p))
    print('\n%s' % ('lo sconto dei soci c\'e\' col bit 7, e solo col bit 7' if not male else '%d problemi' % male))
    return 1 if male else 0


if __name__ == '__main__':
    sys.exit(main())
