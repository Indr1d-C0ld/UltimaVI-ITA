#!/usr/bin/env python3
"""F6.5, consegne (dialoghi-a): genera il SAVEGAME di uno scenario con f6/prove/banco/banco.py e, con --annida, sposta
un oggetto dalla prima borsa di un attore in una borsa nuova (188) messa dentro quella: la borsa dentro la borsa, che il
banco non sa fare da se' (prepara.py della F6.0b la faceva con borsa2:). Scrive OUT/SAVEGAME e, con --annida, rilegge
il risultato con banco.leggi per mostrare l'albero.

    python3 prepara_f65a.py SCENARIO OUT [--annida OBJ@ATTORE]
"""
import os
import shutil
import sys

BANCO = '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/banco'
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BANCO)
import banco  # noqa: E402


def annida(cartella, obj, a):
    s = banco.Salvataggio(cartella)
    b, borsa = s.contenitore_di(a, 188, crea=False)
    if borsa is None:
        sys.exit('nessuna borsa (188) nell\'inventario principale di %d' % a)
    o = next((f for f in borsa.figli if f.obj == obj), None)
    if o is None:
        sys.exit('oggetto %d non nella prima borsa di %d' % (obj, a))
    borsa.figli.remove(o)
    interna = banco.Nodo.nuovo(188)
    interna.r[0] = (interna.r[0] & ~0x18 & 0xff) | banco.CONTENUTO
    interna.figli.append(o)
    borsa.figli.append(interna)
    s.tocca(b)
    tmp = cartella + '.nuovo'
    s.scrivi(tmp)
    shutil.rmtree(cartella)
    os.rename(tmp, cartella)


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    sc, out = argv[0], argv[1]
    if not os.path.isfile(sc) and not sc.endswith('.json'):
        p = os.path.join(QUI, 'scenari', sc + '.json')
        if os.path.isfile(p):
            sc = p
    ap = banco.genera(banco.leggi_scenario(sc), out)
    for n in ap.note:
        print('nota:', n)
    if '--annida' in argv:
        obj, a = argv[argv.index('--annida') + 1].split('@')
        annida(os.path.join(out, 'SAVEGAME'), int(obj), banco.Anagrafe().numero(a) if not a.isdigit() else int(a))
        banco.leggi(os.path.join(out, 'SAVEGAME'), [int(a) if a.isdigit() else banco.Anagrafe().numero(a)])
    print('scritto', os.path.join(out, 'SAVEGAME'))


if __name__ == '__main__':
    main(sys.argv[1:])
