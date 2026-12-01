#!/usr/bin/env python3
"""F6.4, dialoghi seconda meta': le voci nuove di traduzione/dialoghi.po per i listati di questo lavoro.

Sul modello di f6/prove/f62/dialoghi/po_f62.py e f6/prove/f63/dialoghi/po_f63.py: rifa' per il solo dialoghi.po cio'
che fa `u6it.py extract` (le voci in ordine di listato, dai listati di mod/converse dove ci sono) e scrive la
traduzione al "voi" delle voci nuove, prese da testi_f64b.py. Ma dialoghi.po nella F6.4 e' in comune fra DUE agenti,
quindi lo script tocca SOLO le voci dei suoi otto listati (MIEI) e lascia com'e' ogni altra voce, anche quelle dei
listati dell'altro agente che il catalogo non ha ancora (le aggiungera' il suo script) o che non sono piu' nei suoi
listati (le togliera' lui):
  - le voci dei listati MIEI sono quelle dell'estrazione, con le traduzioni gia' presenti (e le note manuali, come
    po_merge) e, per le nuove, quelle di testi_f64b.py; una voce nuova va dopo la voce che la precede nell'estrazione;
  - una voce dei MIEI che non e' piu' in nessun listato sparisce, ma solo se e' nata in questo lavoro: una voce che
    c'era prima della F6.4 (f6/prima_f64/traduzione/dialoghi.po) e sparisce ferma tutto.

Va lanciato SEMPRE sotto il lucchetto comune:
  flock /data/claude/ultima6/traduzione/.dialoghi.lock python3 po_f64b.py --progetto

  python3 po_f64b.py USCITA.po      scrive il catalogo in USCITA.po (non tocca traduzione/)
  python3 po_f64b.py --progetto     scrive traduzione/dialoghi.po, solo se il confronto e' pulito
  python3 po_f64b.py --controlla    dice soltanto che cosa cambierebbe

Non chiama `u6it.py extract`, che riscriverebbe anche src/ e gli altri cataloghi.
"""
import os
import re
import sys

ROOT = '/data/claude/ultima6'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u6conv  # noqa: E402
import u6it  # noqa: E402
import u6lib  # noqa: E402
import u6po  # noqa: E402
import testi_f64b  # noqa: E402

PO = os.path.join(ROOT, 'traduzione', 'dialoghi.po')
PRIMA = os.path.join(ROOT, 'mappa/studio/_lavoro/f6/prima_f64/traduzione/dialoghi.po')   # il catalogo prima della F6.4
MIEI = ('A040_Manrel', 'A041_Penumbra', 'A059_Lenora', 'A060_Boskin',
        'B035_Karina', 'B048_Sylaina', 'B058_de_Hugh', 'B060_Koranada')
T = testi_f64b.traduzioni()


def sid_di(k):
    return k[0].split('|')[0]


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
    controlla = '--controlla' in sys.argv
    out = PO if progetto else (None if controlla else (sys.argv[1] if len(sys.argv) > 1 else None))
    if not out and not controlla:
        sys.exit(__doc__)
    assert all(l in MIEI for l in testi_f64b.LISTATI), testi_f64b.LISTATI
    old = u6po.read(PO)
    prima = u6po.read(PRIMA)
    entries = estrai()
    chiavi = [(e.ctxt, e.msgid) for e in entries]
    mie = {(e.ctxt, e.msgid): e for e in entries if e.ctxt.split('|')[0] in MIEI}

    nuove, mancano, ritoccate, ritradotte, altrui = [], [], [], [], []
    for k, e in mie.items():
        o = old.get(k)
        if o:                                    # come po_merge: la traduzione presente resta
            e.msgstr, e.flags = o.msgstr, o.flags
            e.comments += [c for c in o.comments if c not in e.comments and c.startswith(u6it.MANUAL_NOTES)]
            if k in T and o.msgstr != T[k]:
                if k in prima:
                    ritradotte.append(e)         # una voce di prima della F6.4: non la tocco
                else:
                    e.msgstr = T[k]              # una voce della F6.4 ritoccata: vale testi_f64b.py
                    ritoccate.append(e)
            continue
        nuove.append(e)
        if k in T:
            e.msgstr = T[k]
        elif re.search(r'[A-Za-z]{2}', e.msgid):
            mancano.append(e)
    for e in entries:
        if e.ctxt.split('|')[0] not in MIEI and (e.ctxt, e.msgid) not in old:
            altrui.append(e)
    via = [k for k in old if sid_di(k) in MIEI and k not in mie]
    tolte = [k for k in via if k in prima]            # una voce di prima della F6.4 sparita: ferma tutto
    sostituite = [k for k in via if k not in prima]   # una voce della F6.4 riscritta in testi_f64b.py
    inutili = [k for k in T if k not in mie]

    # il catalogo nuovo: quello di oggi, con il blocco di ciascuno dei MIEI rifatto nell'ordine dell'estrazione
    usc = [(k, o) for k, o in old.items()]
    for sid in MIEI:
        blocco = [(k, mie[k]) for k in chiavi if sid_di(k) == sid]
        idx = [i for i, (k, _) in enumerate(usc) if sid_di(k) == sid]
        if idx:
            if idx != list(range(idx[0], idx[0] + len(idx))):
                sys.exit('le voci di %s non sono contigue nel catalogo di oggi: non so dove metterle' % sid)
            usc[idx[0]:idx[0] + len(idx)] = blocco
        else:                                     # un listato nuovo nel catalogo: dopo quello che lo precede
            i = chiavi.index(blocco[0][0])
            pos = {k: n for n, (k, _) in enumerate(usc)}
            j = i - 1
            while j >= 0 and chiavi[j] not in pos:
                j -= 1
            at = pos[chiavi[j]] + 1 if j >= 0 else 0
            usc[at:at] = blocco

    print('voci nel catalogo: %d (oggi %d, prima della F6.4 %d)' % (len(usc), len(old), len(prima)))
    print('voci nuove dei miei listati: %d' % len(nuove))
    for e in nuove:
        print('  +', e.ctxt, repr(e.msgid[:80]), '->', repr(e.msgstr[:60]))
    for e in ritoccate:
        print('  RITOCCATA (F6.4)', e.ctxt, repr(e.msgid[:70]))
    for k in sostituite:
        print('  SOSTITUITA (voce della F6.4 riscritta in testi_f64b.py)', k[0], repr(k[1][:70]))
    for e in mancano:
        print('  SENZA TRADUZIONE', e.ctxt, repr(e.msgid[:70]))
    for k in tolte:
        print('  TOLTA (era prima della F6.4, non e\' piu\' nei listati)', k[0], repr(k[1][:70]))
    for k in inutili:
        print('  TRADUZIONE SENZA VOCE', k[0], repr(k[1][:70]))
    for e in ritradotte:
        print('  GIA\' PRESENTE CON UN\'ALTRA TRADUZIONE', e.ctxt, repr(e.msgid[:70]))
    if altrui:
        print('voci dei listati dell\'altro agente non ancora nel catalogo (le lascio a lui): %d' % len(altrui))
        for e in altrui[:40]:
            print('  ~', e.ctxt, repr(e.msgid[:70]))
    if controlla:
        return
    if progetto and (tolte or inutili or ritradotte or mancano):
        sys.exit('non scrivo traduzione/dialoghi.po: il confronto non e\' pulito')
    u6po.write(out, [e for _, e in usc], 'CONVERSE.A CONVERSE.B')
    print('scritto', out)


if __name__ == '__main__':
    main()
