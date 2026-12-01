#!/usr/bin/env python3
"""F6.5, il facoltativo (4): le domande con un numero che finiscono col nome del giocatore ($Y), Anya (A015) e Nomaan
(A044). La risposta si scrive sulla riga della domanda, larga 17 colonne (tools/README.md, «Domande con un numero»):
se l'ultima riga finisce alla colonna L, ci stanno 17-L cifre, e con un nome lungo la somma andava a capo a meta'.

Rifa' l'a capo di parse_token() con colonna_finale() di f6/prove/f64/fix-dialoghi/verifica_prompt.py, per ogni colonna
a cui puo' cominciare la domanda (0-17: la TEXT non ha «\\n», continua la riga di prima) e per nomi da 1 a 15 lettere,
anche con uno spazio (Beh Lem): dice quante cifre stanno di sicuro, la traduzione di prima e quella nuova.

    python3 verifica_nomi.py [--po FILE]      di serie traduzione/dialoghi.po
"""
import os
import random
import sys

sys.path.insert(0, '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f64/fix-dialoghi')
sys.path.insert(0, '/data/claude/ultima6/tools')
import u6po  # noqa: E402
import verifica_prompt as v  # noqa: E402

PRIMA = {
    ('A015_Anya', '"My price is 4 gold for each ration. How many do you want, $Y?" '):
        '"Chiedo 4 monete d\'oro per razione. Quante ne volete, $Y?" ',
    ('A044_Nomaan', '"How many dozens do you want, $Y?" '): '"Quante dozzine ne volete, $Y?" ',
}
NOMI_VERI = ['Dupre', 'Iolo', 'Shamino', 'Beh Lem', 'Sherry', 'Sir Thomas', 'Gwenno', 'Jaana', 'Katrina', 'Julia',
             'Tseramed', 'Mariah', 'Seggallion', 'Lord British']


def cifre_minime(testo):
    random.seed(1)
    lettere = 'abcdefghijklmnopqrstuvwxyz'
    nomi = list(NOMI_VERI)
    for n in range(1, 16):
        for sp in (None, 1, 2, 3, 4, 5, 6):
            nm = ''.join(random.choice(lettere) for _ in range(n))
            if sp and sp < n - 1:
                nm = nm[:sp] + ' ' + nm[sp + 1:]
            nomi.append(nm)
    peggio, caso = 99, None
    for c in range(0, 18):
        for nm in nomi:
            for pre in ('\n' + 'x' * c, '\n' + 'x' * max(c - 1, 0) + ' '):
                col = v.colonna_finale(pre + testo.replace('$Y', nm))
                cifre = 17 if col == 0 else 17 - col
                if cifre < peggio:
                    peggio, caso = cifre, (c, nm)
    return peggio, caso


def main():
    po = sys.argv[sys.argv.index('--po') + 1] if '--po' in sys.argv else '/data/claude/ultima6/traduzione/dialoghi.po'
    tr = u6po.read(po)
    for k, prima in PRIMA.items():
        oggi = tr[k].msgstr
        p, cp = cifre_minime(prima)
        o, co = cifre_minime(oggi)
        print('%s\n  prima %r: almeno %d cifre (peggior caso: colonna %d, nome %r)\n  oggi  %r: almeno %d cifre%s'
              % (k[0], prima, p, cp[0], cp[1], oggi, o,
                 '' if oggi != prima else ' (la stessa traduzione)'))


if __name__ == '__main__':
    main()
