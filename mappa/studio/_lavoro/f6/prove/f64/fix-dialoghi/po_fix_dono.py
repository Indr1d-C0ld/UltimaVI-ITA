#!/usr/bin/env python3
"""F6.4, correzione «dialoghi» (collaudo ScummVM, difetto 3): la somma del dono non deve spezzarsi su due righe.

«Quanto le date? » ha 16 caratteri su una pergamena di 17 colonne: la prima cifra della somma resta sulla riga della
domanda e le altre vanno a capo («Quanto le date? 3» e sotto «0»), in ScummVM e nell'originale. Con «Quanto oro le date? »
la domanda va a capo prima di «date?» e la somma sta intera sulla seconda riga, accanto a «date? » (verifica_prompt.py
qui accanto: 11 cifre). Due voci, le sole del gioco con questo difetto fra le domande che si possono misurare:
  - B048_Sylaina «\\nHow much do you give her? » (voce della F6.4, testi_f64b.py di dialoghi-b);
  - A041_Penumbra «\\n\\nHow much do you give her? » (voce di prima della F6.4, la stessa traduzione).

Sul modello di f6/prove/f62/dialoghi/po_f62.py e f6/prove/f64/dialoghi-b/po_f64b.py: rifa' l'estrazione di
`u6it.py extract` per il solo dialoghi.po per controllare che le due voci siano nei listati di oggi, poi riscrive il
catalogo di oggi cambiando SOLO le due msgstr (nessuna voce aggiunta, tolta o spostata). Prima di scrivere controlla
che il catalogo di oggi, riletto e riscritto, torni identico byte per byte, e dopo che le righe diverse siano soltanto
le due msgstr.

Va lanciato SEMPRE sotto il lucchetto comune:
  flock /data/claude/ultima6/traduzione/.dialoghi.lock python3 po_fix_dono.py --progetto

  python3 po_fix_dono.py USCITA.po     scrive il catalogo corretto in USCITA.po (non tocca traduzione/)
  python3 po_fix_dono.py --progetto    scrive traduzione/dialoghi.po
  python3 po_fix_dono.py --controlla   dice soltanto che cosa cambierebbe
"""
import difflib
import os
import sys
import tempfile

ROOT = '/data/claude/ultima6'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import u6conv  # noqa: E402
import u6it  # noqa: E402
import u6lib  # noqa: E402
import u6po  # noqa: E402

PO = os.path.join(ROOT, 'traduzione', 'dialoghi.po')
HEADER = 'CONVERSE.A CONVERSE.B'
CORREZIONI = {
    ('B048_Sylaina', '\nHow much do you give her? '): ('\nQuanto le date? ', '\nQuanto oro le date? '),
    ('A041_Penumbra', '\n\nHow much do you give her? '): ('\n\nQuanto le date? ', '\n\nQuanto oro le date? '),
}


def estrai():
    """Le chiavi dei dialoghi come le scrive `u6it.py extract` (cmd_extract, solo dialoghi.po)."""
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
    return {(e.ctxt, e.msgid) for e in u6it.dedup(conv)}


def main():
    progetto = '--progetto' in sys.argv
    controlla = '--controlla' in sys.argv
    out = PO if progetto else (None if controlla else (sys.argv[1] if len(sys.argv) > 1 else None))
    if not out and not controlla:
        sys.exit(__doc__)
    testo_oggi = open(PO, encoding='utf-8').read()
    old = u6po.read(PO)

    # il catalogo di oggi, riletto e riscritto senza cambiare nulla, deve tornare identico
    with tempfile.NamedTemporaryFile('w', suffix='.po', delete=False) as tmp:
        prova = tmp.name
    u6po.write(prova, list(old.values()), HEADER)
    uguale = open(prova, encoding='utf-8').read() == testo_oggi
    os.unlink(prova)
    if not uguale:
        sys.exit('il catalogo di oggi riscritto non torna identico: non tocco nulla')

    chiavi = estrai()
    cambiate, gia = [], []
    for k, (prima, dopo) in CORREZIONI.items():
        if k not in chiavi:
            sys.exit('%s %r non e\' piu\' nei listati di oggi' % k)
        e = old.get(k)
        if e is None:
            sys.exit('%s %r non e\' nel catalogo' % k)
        if e.msgstr == dopo:
            gia.append(k)
        elif e.msgstr == prima:
            e.msgstr = dopo
            cambiate.append(k)
        else:
            sys.exit('%s %r ha una traduzione inattesa: %r' % (k[0], k[1], e.msgstr))
    for k in gia:
        print('gia\' corretta:', k[0], repr(k[1]), '->', repr(old[k].msgstr))
    for k in cambiate:
        print('da correggere:', k[0], repr(k[1]), repr(CORREZIONI[k][0]), '->', repr(CORREZIONI[k][1]))
    if controlla or not cambiate:
        if not cambiate:
            print('niente da scrivere')
        return

    with tempfile.NamedTemporaryFile('w', suffix='.po', delete=False) as tmp:
        nuovo_path = tmp.name
    u6po.write(nuovo_path, list(old.values()), HEADER)
    testo_nuovo = open(nuovo_path, encoding='utf-8').read()
    os.unlink(nuovo_path)
    a, b = testo_oggi.splitlines(True), testo_nuovo.splitlines(True)
    if len(a) != len(b):
        sys.exit('il numero di righe cambierebbe: non scrivo')
    diverse = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
    attese = {u6po._q(CORREZIONI[k][1]) for k in cambiate}
    if len(diverse) != len(cambiate) or {b[i][len('msgstr '):].rstrip('\n') for i in diverse} != attese:
        sys.exit('righe diverse inattese: %s' % diverse)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(testo_nuovo)
    for line in difflib.unified_diff(a, b, 'prima', 'dopo', n=2):
        sys.stdout.write(line)
    print('scritto', out, '(righe cambiate: %s)' % ', '.join(str(i + 1) for i in diverse))


if __name__ == '__main__':
    main()
