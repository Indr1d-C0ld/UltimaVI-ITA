#!/usr/bin/env python3
"""F6.5 (dialoghi-b): l'oro della compagnia in un vivo.json di ScummVM (U6_LIVE_STATE), membro per membro, con la
compagnia, i caduti e i corpi portati; con due file anche la differenza.

L'inventario del vivo.json e' piatto, nell'ordine dell'inventario con il contenuto dei contenitori subito dopo il
contenitore (N:misc/live_state.cpp, add_objects): [obj, qualita', quantita', attore, impugnato]. Per l'oro la
«qualita'» e' il byte alto della quantita' letta dal salvataggio (N:core/obj_manager.cpp:1535-1538) e non cambia
quando la pila cala: 400 monete sono 400/q1, e se ne restano 65 sono 65/q1, mentre le 65 del corpo sono 65/q0. Le
pile si elencano nell'ordine dell'inventario, come QUANTITA'/qQUALITA'.

    python3 svm_oro.py VIVO_PRIMA.json [VIVO_DOPO.json]
"""
import json
import sys


def oro(p):
    v = json.load(open(p))
    comp = [c['n'] for c in v['compagnia']]
    pile = {}
    corpi = []
    for o, q, n, a, r in v['inventario']:
        if o == 88:
            pile.setdefault(a, []).append((n, q))
        if o == 339:
            corpi.append('%d (portato da %d)' % (q, a))
    return comp, v.get('caduti', []), pile, corpi, v.get('ora'), v.get('karma')


def stampa(titolo, dati):
    comp, caduti, pile, corpi, ora, karma = dati
    tot = sum(n for x in pile.values() for n, q in x)
    print('%s: ora %s karma %s compagnia %s, caduti %s, corpi %s; oro in tutto %d' % (
        titolo, ora, karma, comp, caduti, corpi or 'nessuno', tot))
    for a in comp:
        pp = pile.get(a, [])
        print('   %3d  pile %-30s = %4d' % (a, ' '.join('%d/q%d' % x for x in pp) or '-', sum(n for n, q in pp)))
    return tot


if __name__ == '__main__':
    t0 = stampa('prima', oro(sys.argv[1]))
    if len(sys.argv) > 2:
        t1 = stampa('dopo ', oro(sys.argv[2]))
        print('differenza: %+d monete' % (t1 - t0))
