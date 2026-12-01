"""Collaudo dell'interprete dei listati (u6interp.py): regole del motore, listati della F5.7 e della F6, tutti i listati.

Le prove stanno in u6interp.verifica() (le stesse di «u6interp.py --verifica»). Dalla rifinitura della F6.1 ci sono
anche gli esiti delle prove DOS della F6.0b (mappa/studio/_lavoro/f6/prove_dos_f60.md) e delle prove GIVE della
rifinitura (mappa/studio/_lavoro/f6/prove/f61/rif-interprete/), con --motore dos e con le regole di Nuvie:
DELETE dalle borse senza avvisi (A1-A5), la qualita' in DELETE, OBJINPARTY e GIVE (A bis, d1, d2, g1, g2),
l'oro dentro il corpo pagato per primo (d2, d3, d4, d5, sd5), RESURRECT da una borsa e il morto che rientra
col contenuto del corpo (B1, B5), rifatti sui listati veri di Shubin, Papa', Pridgarm e Tiberius (le prove di
Tiberius col listato originale, con cui sono state fatte).

Dalla F6.5 (D52 a) la nostra ScummVM confronta la qualita' come l'originale: sd1, sd2, sg1 e sg2 danno l'esito di d1,
d2, g1 e g2, e ci sono le prove dei dialoghi che passano una qualita' (la lettera di Pridgarm, Lord British,
Dr Cat, il fuoco fatuo, Quenton), nei due motori.

    cd tools; python3 test_u6interp.py
"""
import sys

import u6interp

if __name__ == '__main__':
    sys.exit(0 if u6interp.verifica() else 1)
