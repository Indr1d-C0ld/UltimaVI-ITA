#!/usr/bin/env python3
"""F6.3, lotti R2 e R3 delle reazioni: le voci nuove di traduzione/dialoghi.po.

Lo stesso metodo di f6/prove/f62/dialoghi/po_f62.py (e di f6/prove/f61/dialoghi/po_f61.py): rifa' per il solo dialoghi.po cio' che fa `u6it.py extract`
(le voci in ordine di listato, dai listati di mod/converse dove ci sono; le traduzioni gia' presenti restano), poi
scrive la traduzione al «voi» delle voci nuove della F6.3, prese da reazioni_f63.py (battute di f6/reazioni.md
par. 5 con la correzione di R26 della revisione, PROGETTO_F6.md par. 3.3 e 8.1; le varianti dopo la reazione).

  python3 po_f63.py USCITA.po      scrive il catalogo in USCITA.po (non tocca traduzione/)
  python3 po_f63.py --progetto     scrive traduzione/dialoghi.po, solo se il confronto con il catalogo di oggi
                                   aggiunge le voci della F6.3 e nient'altro

Non chiama `u6it.py extract`, che riscriverebbe anche src/ e gli altri cataloghi.
"""
import os
import sys

ROOT = '/data/claude/ultima6'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u6conv  # noqa: E402
import u6it  # noqa: E402
import u6lib  # noqa: E402
import u6po  # noqa: E402
import reazioni_f63  # noqa: E402

PO = os.path.join(ROOT, 'traduzione', 'dialoghi.po')
PRIMA = os.path.join(ROOT, 'mappa/studio/_lavoro/f6/prima_f63/traduzione/dialoghi.po')   # il catalogo prima della F6.3
F63 = tuple(reazioni_f63.SPEC)
T = reazioni_f63.traduzioni()


def estrai():
    """Le voci dei dialoghi come le scrive `u6it.py extract` (cmd_extract, solo dialoghi.po)."""
    conv = []
    for letter, k, raw in u6it.converse_items():
        if raw is None:
            continue
        s, _ = u6lib.unpack_converse(raw)
        sc = u6conv.parse(s)
        sid = u6it.script_id(letter, k, sc)
        modpath = os.path.join(u6it.MOD, 'converse', sid + '.u6s')
        if os.path.exists(modpath):
            sc = u6conv.from_listing(open(modpath, encoding='latin-1').read())
        for ctxt, text, com in u6it.converse_units(sid, sc):
            conv.append(u6po.Entry(ctxt, u6it.dec(text), comments=[com] if com else []))
    return u6it.dedup(conv)


def main():
    progetto = '--progetto' in sys.argv
    out = PO if progetto else (sys.argv[1] if len(sys.argv) > 1 else None)
    if not out:
        sys.exit(__doc__)
    old = u6po.read(PO)
    prima = u6po.read(PRIMA)
    entries = estrai()
    nuove, mancano, ritradotte = [], [], []
    for e in entries:
        o = old.get((e.ctxt, e.msgid))
        if o:                                   # come po_merge: la traduzione presente resta
            e.msgstr, e.flags = o.msgstr, o.flags
            e.comments += [c for c in o.comments if c not in e.comments and c.startswith(u6it.MANUAL_NOTES)]
            if (e.ctxt, e.msgid) in T and o.msgstr != T[(e.ctxt, e.msgid)]:
                if (e.ctxt, e.msgid) in prima:
                    ritradotte.append(e)            # una voce di prima della F6.3: non la tocco
                else:
                    e.msgstr = T[(e.ctxt, e.msgid)]  # una voce della F6.3 ritoccata: vale reazioni_f63.py
                    print('  RITOCCATA (F6.3)', e.ctxt, repr(e.msgid[:70]))
            continue
        nuove.append(e)
        if (e.ctxt, e.msgid) in T:
            e.msgstr = T[(e.ctxt, e.msgid)]
        else:
            mancano.append(e)
    chiavi = {(e.ctxt, e.msgid) for e in entries}
    tolte = [k for k in old if k not in chiavi and k in prima]     # una voce di prima della F6.3 sparita
    sostituite = [k for k in old if k not in chiavi and k not in prima]   # una voce della F6.3 riscritta
    for k in sostituite:
        print('  SOSTITUITA (voce della F6.3 riscritta in reazioni_f63.py)', k[0], repr(k[1][:70]))
    inutili = [k for k in T if k not in chiavi]
    fuori = [e for e in nuove if e.ctxt.split('|')[0] not in F63]
    print('voci nel catalogo: %d (prima %d)' % (len(entries), len(old)))
    print('voci nuove: %d, di cui fuori dalla F6.3: %d' % (len(nuove), len(fuori)))
    for e in nuove:
        print('  +', e.ctxt, repr(e.msgid[:70]))
    for e in mancano:
        print('  SENZA TRADUZIONE', e.ctxt, repr(e.msgid[:70]))
    for k in tolte:
        print('  TOLTA (non piu\' in nessun listato)', k[0], repr(k[1][:70]))
    for k in inutili:
        print('  TRADUZIONE SENZA VOCE', k[0], repr(k[1][:70]))
    for e in ritradotte:
        print('  GIA\' PRESENTE CON UN\'ALTRA TRADUZIONE', e.ctxt, repr(e.msgid[:70]))
    if progetto and (fuori or tolte or inutili or ritradotte or [e for e in mancano if e.msgid.strip()]):
        sys.exit('non scrivo traduzione/dialoghi.po: il confronto non e\' pulito')
    u6po.write(out, entries, 'CONVERSE.A CONVERSE.B')
    print('scritto', out)


if __name__ == '__main__':
    main()
