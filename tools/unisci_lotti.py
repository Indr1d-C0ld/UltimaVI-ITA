#!/usr/bin/env python3
"""Riporta le traduzioni dei lotti (traduzione/lotti/*.po) in traduzione/dialoghi.po.

  unisci_lotti.py            unisce e stampa il rapporto
  unisci_lotti.py --prova    solo rapporto, non scrive

Il rapporto elenca le frasi inglesi identiche tradotte in modo diverso da NPC
diversi: non sono errori (il contesto cambia), ma vanno guardate.
"""
import collections
import glob
import os
import sys

import qa
import u6po

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAD = os.path.join(ROOT, 'traduzione')


def main():
    dry = '--prova' in sys.argv
    main_path = os.path.join(TRAD, 'dialoghi.po')
    po = u6po.read(main_path)
    updated = 0
    for path in sorted(glob.glob(os.path.join(TRAD, 'lotti', 'lotto_*.po'))):
        lot = u6po.read(path)
        for key, e in lot.items():
            if key not in po:
                print('ATTENZIONE: %s: voce sconosciuta %r' % (os.path.basename(path), key))
                continue
            dst = po[key]
            if e.msgstr and (dst.msgstr != e.msgstr or dst.flags != e.flags):
                dst.msgstr, dst.flags = e.msgstr, e.flags
                updated += 1

    # frasi uguali tradotte in modo diverso (solo battute lunghe, non chiavi o nomi)
    variants = collections.defaultdict(set)
    for (ctxt, msgid), e in po.items():
        if e.msgstr and '|' not in ctxt and len(msgid) > 25:
            variants[msgid].add(e.msgstr)
    diverse = {m: v for m, v in variants.items() if len(v) > 1}

    err, warn = qa.check(po)
    done = sum(1 for e in po.values() if e.msgstr)
    print('%d voci aggiornate; %d/%d tradotte; QA: %d errori, %d avvisi; %d frasi con traduzioni diverse'
          % (updated, done, len(po), len(err), len(warn), len(diverse)))
    for e in err[:30]:
        print('ERRORE', e)
    if not dry:
        u6po.write(main_path, list(po.values()), 'CONVERSE.A CONVERSE.B')
    return diverse


if __name__ == '__main__':
    main()
