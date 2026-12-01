#!/usr/bin/env python3
"""Correzione F6.1 dei dialoghi dopo il collaudo: le voci cambiate di traduzione/dialoghi.po.

Come po_f61.py (../dialoghi/po_f61.py): rifa' per il solo dialoghi.po cio' che fa `u6it.py
extract` (voci in ordine di listato, dai listati di mod/converse dove ci sono; le traduzioni
presenti restano) e traduce le voci nuove di questa correzione:
  - Ariana: l'invito dopo il "si'", il ricordo della promessa e il riprestito della runa non
    finiscono piu' con una domanda (il ciclo L001 e' un ASK libero, un "si'" cade su "*");
  - Tiberius e Kenneth: la riga di dopo la scena (L110, bit 1 di Matt).

  python3 po_fix.py USCITA.po     scrive il catalogo in USCITA.po (non tocca traduzione/)
  python3 po_fix.py --progetto    scrive traduzione/dialoghi.po, solo se il confronto con il
                                  catalogo di oggi cambia queste voci e nient'altro
"""
import os
import sys

ROOT = '/data/claude/ultima6'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'mappa/studio/_lavoro/f6/prove/f61/dialoghi'))
import u6po  # noqa: E402
from po_f61 import estrai  # noqa: E402

PO = os.path.join(ROOT, 'traduzione', 'dialoghi.po')

T = {
    ('A013_Ariana', '\n*\n"Tonight, when I go to help Mama at the tavern, I\'ll play for Papa. Please come and listen!"'):
        '\n*\n"Stasera, quando vado ad aiutare la mamma alla taverna, suonerò per papà. Venite ad ascoltarmi!"',
    ('A013_Ariana', ' "And you heard me too, like you promised, now that I\'m a little older."'):
        ' "E mi avete sentita anche voi, come avevate promesso, ora che sono un po\' più grande."',
    ('A013_Ariana', '"Here. Don\'t forget to bring it back when you\'re done!"'):
        '"Ecco. Non dimenticate di riportarmela quando avete finito!"',
    ('A026_Tiberius', '"So Matt hath felt his daughter\'s music at last." Tiberius smiles. "No spell in all the Compendium could have done that. The bards knew better than I."'):
        '"Dunque Matt ha sentito finalmente la musica di sua figlia." Tiberius sorride. "Nessun incantesimo del Compendio avrebbe potuto tanto: i bardi ne sapevano più di me."',
    ('A011_Kenneth', '"So Ariana played for her father, and he felt every note!" Kenneth\'s eyes shine. "The bard\'s secret hath stood the test. I always said that child had a gift."'):
        '"Dunque Ariana ha suonato per suo padre, e lui ha sentito ogni nota!" A Kenneth brillano gli occhi. "Il segreto del bardo ha retto alla prova. L\'ho sempre detto, io, che quella bambina ha un dono."',
}

# le voci che devono sparire: i tre testi di Ariana di prima
VIA = {
    ('A013_Ariana', '\n*\n"Tonight, when I go to help Mama at the tavern, I\'ll play for Papa. Will you come and listen?"'),
    ('A013_Ariana', ' "And you heard me too, like you promised. I\'m a little older now, aren\'t I?"'),
    ('A013_Ariana', '"Here. Bring it back when you\'re done, all right?"'),
}


def main():
    progetto = '--progetto' in sys.argv
    out = PO if progetto else (sys.argv[1] if len(sys.argv) > 1 else None)
    if not out:
        sys.exit(__doc__)
    old = u6po.read(PO)
    entries = estrai()
    nuove, mancano = [], []
    for e in entries:
        o = old.get((e.ctxt, e.msgid))
        if o:
            e.msgstr, e.flags = o.msgstr, o.flags
            e.comments += [c for c in o.comments if c not in e.comments and c.startswith(('F3', 'u6-fix', 'nota'))]
            continue
        nuove.append(e)
        if (e.ctxt, e.msgid) in T:
            e.msgstr = T[(e.ctxt, e.msgid)]
        else:
            mancano.append(e)
    chiavi = {(e.ctxt, e.msgid) for e in entries}
    tolte = {k for k in old if k not in chiavi}
    print('voci nel catalogo: %d (prima %d)' % (len(entries), len(old)))
    for e in nuove:
        print('  +', e.ctxt, repr(e.msgid[:80]))
    for k in sorted(tolte):
        print('  -', k[0], repr(k[1][:80]))
    for e in mancano:
        print('  SENZA TRADUZIONE', e.ctxt, repr(e.msgid[:80]))
    pulito = (not mancano and tolte == VIA and {(e.ctxt, e.msgid) for e in nuove} == set(T))
    print('confronto pulito' if pulito else 'CONFRONTO NON PULITO')
    if progetto and not pulito:
        sys.exit('non scrivo traduzione/dialoghi.po')
    u6po.write(out, entries, 'CONVERSE.A CONVERSE.B')
    print('scritto', out)


if __name__ == '__main__':
    main()
