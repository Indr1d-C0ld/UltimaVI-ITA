#!/usr/bin/env python3
"""Riporta le traduzioni dei lotti (traduzione/lotti/*.po) in traduzione/dialoghi.po.

  unisci_lotti.py            solo rapporto, non scrive nulla (di serie)
  unisci_lotti.py --scrivi   riempie in dialoghi.po le sole voci ancora vuote

I lotti sono gia' stati riuniti: dialoghi.po e' il catalogo vero e contiene correzioni fatte dopo (in
PROVA_A_SCHERMO.md, nei dialoghi delle F6). Per questo una voce che in dialoghi.po e' gia' tradotta non si
tocca mai, anche se il lotto la traduce in un altro modo: il rapporto conta queste differenze (sono quasi
sempre correzioni successive) e ne mostra qualcuna.

Il rapporto elenca anche le frasi inglesi identiche tradotte in modo diverso da NPC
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
    scrivi = '--scrivi' in sys.argv
    main_path = os.path.join(TRAD, 'dialoghi.po')
    po = u6po.read(main_path)
    riempite, diverse_dal_lotto = 0, []
    for path in sorted(glob.glob(os.path.join(TRAD, 'lotti', 'lotto_*.po'))):
        lot = u6po.read(path)
        for key, e in lot.items():
            if key not in po:
                print('ATTENZIONE: %s: voce sconosciuta %r' % (os.path.basename(path), key))
                continue
            dst = po[key]
            if not e.msgstr:
                continue
            if not dst.msgstr:
                dst.msgstr, dst.flags = e.msgstr, e.flags
                riempite += 1
            elif dst.msgstr != e.msgstr:
                diverse_dal_lotto.append((os.path.basename(path), key))

    # frasi uguali tradotte in modo diverso (solo battute lunghe, non chiavi o nomi)
    variants = collections.defaultdict(set)
    for (ctxt, msgid), e in po.items():
        if e.msgstr and '|' not in ctxt and len(msgid) > 25:
            variants[msgid].add(e.msgstr)
    diverse = {m: v for m, v in variants.items() if len(v) > 1}

    err, warn = qa.check(po)
    done = sum(1 for e in po.values() if e.msgstr)
    print('%d voci vuote %s dai lotti; %d voci tradotte in dialoghi.po diversamente dal lotto (non toccate: vale '
          'dialoghi.po); %d/%d tradotte; QA: %d errori, %d avvisi; %d frasi con traduzioni diverse'
          % (riempite, 'riempite' if scrivi else 'da riempire', len(diverse_dal_lotto), done, len(po), len(err),
             len(warn), len(diverse)))
    for lotto, (ctxt, msgid) in diverse_dal_lotto[:5]:
        print('  %s: %s %r' % (lotto, ctxt, msgid[:60]))
    for e in err[:30]:
        print('ERRORE', e)
    if scrivi and riempite:
        u6po.write(main_path, list(po.values()), 'CONVERSE.A CONVERSE.B')
        print('scritto', main_path)
    elif riempite:
        print('niente scritto: con --scrivi le voci vuote si riempiono')
    return diverse


if __name__ == '__main__':
    main()
