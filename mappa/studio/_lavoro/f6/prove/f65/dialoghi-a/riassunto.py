#!/usr/bin/env python3
"""F6.5, consegne (dialoghi-a): una riga per prova DOS, dal SAVEGAME riscritto dall'originale (SCRATCH/esiti/NOME_SAVEGAME):
karma, flag del PNG, e dove sta l'oggetto della consegna (chi lo porta, in borsa o no) e le monete dei membri.

    python3 riassunto.py [DIR_ESITI]
"""
import glob
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import dos  # noqa: E402
banco = dos.banco

OGG = {'sandy': (75, 417, None), 'eph': (35, 396, None), 'prid': (61, 64, 11), 'homer': (116, 81, None),
       'morch': (156, 16, None), 'char': (95, 190, None), 'mortude': (101, None, None), 'anya': (15, None, None),
       'nomaan': (44, None, None)}


def dove(s, obj, ql):
    out = []
    for b, n, padre, chi in s.trova(obj):
        if ql is not None and n.qualita != ql:
            continue
        if chi is None:
            continue
        p = padre
        prof = 0
        r = next((x for x in b.radici if n in list(x.tutti())), None)
        stato = 'in mano' if r is not None and r is n and n.loc == banco.PRONTO else ''
        if padre is not None:
            stato = 'in borsa' if r is not None and r.obj == 188 and r is padre else 'in una borsa nella borsa' \
                if padre.obj == 188 else 'in %d' % padre.obj
        out.append('%d%s' % (chi, (' ' + stato) if stato else ''))
    return out


def oro(s, a):
    return sum(n.quantita for n, dv, c in banco.portati(s, a, nei_corpi=False) if n.obj == banco.ORO)


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(dos.SCRATCH, 'esiti')
    for p in sorted(glob.glob(os.path.join(d, '*_SAVEGAME'))):
        nome = os.path.basename(p)[:-9]
        chi = nome.split('_')[1]
        png, obj, ql = OGG.get(chi, (None, None, None))
        s = banco.Salvataggio(p)
        riga = '%-18s karma %d' % (nome, s.ol[banco.O_KARMA])
        if png:
            riga += ', flag %d = 0x%02x' % (png, s.ol[banco.O_FLAG + png])
        if obj:
            riga += ', %d%s: %s' % (obj, '/%d' % ql if ql else '', '; '.join(dove(s, obj, ql)) or 'nessuno')
            if obj == 64:
                riga += ', 64/13: %s' % ('; '.join(dove(s, 64, 13)) or 'nessuno')
            if obj == 16:
                riga += ', 405: %s' % ('; '.join(dove(s, 405, None)) or 'nessuno')
            if obj == 396:
                riga += ', 394: %s, 48: %s' % ('; '.join(dove(s, 394, None)) or 'nessuno',
                                                '; '.join(dove(s, 48, None)) or 'nessuno')
        if chi in ('char', 'anya', 'nomaan'):
            riga += ', monete Avatar %d Dupre %d' % (oro(s, 1), oro(s, 2))
        print(riga)


if __name__ == '__main__':
    main()
