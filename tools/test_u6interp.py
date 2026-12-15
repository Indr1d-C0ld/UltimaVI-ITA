"""Collaudo dell'interprete dei listati (u6interp.py): regole del motore, listati della F5.7 e della F6, tutti i listati.

Le prove stanno in u6interp.verifica() (le stesse di «u6interp.py --verifica»), con le regole della nostra ScummVM:
DELETE dalle borse senza avvisi, la qualita' in DELETE, OBJINPARTY e GIVE, l'oro dentro il corpo pagato per primo,
RESURRECT da una borsa e il morto che rientra col contenuto del corpo, rifatti sui listati veri di Shubin, Papa',
Pridgarm e Tiberius (le prove di Tiberius col listato originale).

Dalla F6.5 (D52 a) la nostra ScummVM confronta la qualita' come il gioco originale, e ci sono le prove dei dialoghi
che passano una qualita' (la lettera di Pridgarm, Lord British, Dr Cat, il fuoco fatuo, Quenton). Dalla correzione
«motore» della F6.5 la scorta del PNG ha le qualita' vere del salvataggio del pacchetto (ul6/SAVEGAME): Peer, «skif»
tre volte, vende la 149/130, poi la 149/131, poi «Sorry, I sold you my last skiff.», col listato di mod/ e con
l'originale, come nel gioco (mappa/studio/_lavoro/f6/prove/f62/col-motore/esiti/peer_tre_scialuppe_dopo_1); una scorta
senza qualita' da' l'avviso; con --salva-mondo la scorta che resta passa alla conversazione dopo.

Dalla F6.8 (14/10/2026) NEW di 0 pezzi di un oggetto che si impila non crea nulla, come nel gioco originale
(scummvm-it/engines/ultima/nuvie/core/converse_interpret.cpp:526-530, «fan fix (F6.8)»): «NEW di 0 monete» (niente,
nemmeno l'evento; la chiave 64/5 con 0, che non si impila, ne da' una) e la colletta per un atto che non basta col
listato originale di Fentrissa: Iolo perde le sue 50 monete e Shamino resta a 0. Nuvie v2.9.0 ne creava una
(Actor::inventory_new_object, actors/actor.cpp:835).

    cd tools; python3 test_u6interp.py
"""
import os
import sys

import u6interp

if __name__ == '__main__':
    if not os.path.isdir(u6interp.SRC) or not any(f.endswith('.u6s') for f in os.listdir(u6interp.SRC)):
        sys.exit('test_u6interp.py: mancano i listati in %s: prima «python3 tools/u6it.py extract»' % u6interp.SRC)
    sys.exit(0 if u6interp.verifica() else 1)
