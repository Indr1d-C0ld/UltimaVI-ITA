#!/usr/bin/env python3
"""F6.4, correzione «dialoghi»: dove una somma digitata dopo una domanda andrebbe a capo a meta'.

La pergamena dei dialoghi e' larga 17 colonne, in ScummVM (MSGSCROLL_U6_WIDTH) come nell'originale. Le cifre digitate dopo
INPUT (0xfb, un numero) e INPUTSTR (0xf9, una stringa) entrano una alla volta sull'ultima riga della domanda
(scummvm-it/engines/ultima/nuvie/gui/widgets/msg_scroll.cpp: input_buf_add_char() -> parse_token(), e in
parse_token() la riga nuova quando una riga piena raggiunge scroll_width mentre si parla). Se l'ultima riga della
domanda finisce alla colonna L, con 0 < L < 17, ci stanno 17-L cifre: la cifra in piu' va sulla riga sotto, e la somma
si spezza (Sylaina: «Quanto le date? 3» e sotto «0»). Con L = 17 il motore apre subito una riga nuova e la somma ci
sta intera.

Lo strumento rifa' l'a capo di parse_token() (parole separate da " \\t\\n*<>`", lo spazio a inizio riga si scarta, «@»
delle parole chiave tolta) sulla traduzione di ogni TEXT seguito subito da INPUT o INPUTSTR, nei listati di oggi
(mod/converse se c'e', altrimenti i dialoghi del pacchetto), e dice quante cifre stanno sulla riga della domanda.
Un TEXT senza «\\n» continua la riga del testo di prima: lo strumento lo segnala come «segue» e non lo misura.

  python3 verifica_prompt.py [--po FILE] [--tutti]     solo le domande dove 2, 3 o 4 cifre si spezzano (o tutte)
"""
import os
import sys

ROOT = '/data/claude/ultima6'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import u6conv  # noqa: E402
import u6it  # noqa: E402
import u6lib  # noqa: E402
import u6po  # noqa: E402

LARGHEZZA = 17
OP = {0xfb: 'INPUT', 0xf9: 'INPUTSTR'}
SEPARATORI = ' \t\n*<>`'


def colonna_finale(testo):
    """La colonna dove finisce l'ultima riga, come parse_token() di msg_scroll.cpp; None se il testo non va a capo."""
    if '\n' not in testo:
        return None
    s = testo.replace('@', '')
    col = 0
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] not in SEPARATORI:
            j += 1
        tok = s[i:j] if j > i else s[i]
        i = j if j > i else i + 1
        if tok == '\n':
            col = 0
            continue
        if tok in ('\t', '`', '<', '>', '*'):
            continue
        if col + len(tok) > LARGHEZZA:
            col = 0
        if col == 0 and tok == ' ':
            continue
        col += len(tok)
        if col == LARGHEZZA:          # riga piena mentre si parla: il motore ne apre un'altra per il cursore
            col = 0
    return col


def domande(po):
    tr = u6po.read(po)
    for letter, k, raw in u6it.converse_items():
        if raw is None:
            continue
        s, _ = u6lib.unpack_converse(raw)
        sc = u6conv.parse(s)
        sid = u6it.script_id(letter, k, sc)
        modpath = os.path.join(u6it.MOD, 'converse', sid + '.u6s')
        if os.path.exists(modpath):
            sc = u6conv.from_listing(open(modpath, encoding='latin-1').read())
        toks = sc.toks
        visti = set()
        for n, t in enumerate(toks[:-1]):
            u = toks[n + 1]
            if t.kind == 'text' and u.kind == 'stmt' and u.op in OP:
                msgid = u6it.dec(t.data)
                if msgid in visti:
                    continue
                visti.add(msgid)
                e = tr.get((sid, msgid))
                msgstr = e.msgstr if e is not None and e.msgstr else msgid
                yield sid, OP[u.op], msgid, msgstr


def main():
    po = os.path.join(ROOT, 'traduzione', 'dialoghi.po')
    if '--po' in sys.argv:
        po = sys.argv[sys.argv.index('--po') + 1]
    tutti = '--tutti' in sys.argv
    n = 0
    for sid, op, msgid, msgstr in domande(po):
        col = colonna_finale(msgstr)
        if col is None:
            stato, cifre = 'segue', None
        else:
            cifre = LARGHEZZA if col == 0 else LARGHEZZA - col
            stato = 'SI SPEZZA' if cifre < 4 else 'ok'
        if tutti or stato == 'SI SPEZZA':
            n += stato == 'SI SPEZZA'
            print('%-9s %-18s %-8s col=%-4s cifre=%-4s %r -> %r' % (stato, sid, op, col, cifre, msgid, msgstr))
    if not tutti:
        print('domande dove una somma di 2-4 cifre si spezza: %d' % n)


if __name__ == '__main__':
    main()
