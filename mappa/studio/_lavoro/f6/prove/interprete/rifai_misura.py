"""Rifa' la misura della ricerca sulle botteghe con tools/u6interp.py al posto di interp.py.

Gli script della ricerca (../botteghe/estrai.py, misura.py) restano come sono: qui si carica estrai.py con il
modulo «interp» che punta a u6interp, e si scrivono proto.json e voci.tsv in questa cartella (la cache in
scratch, rifatta ogni volta).

    python3 rifai_misura.py            # tutti gli 83 listati, poi: python3 ../botteghe/misura.py
"""
import os
import shutil
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
RICERCA = os.path.join(os.path.dirname(QUI), 'botteghe')
sys.path.insert(0, QUI)                      # interp.py di questa cartella -> u6interp
sys.path.insert(1, RICERCA)
import interp  # noqa: E402,F401
import estrai  # noqa: E402

estrai.QUI = QUI
estrai.CACHE = os.environ.get('CACHE_MISURA', '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f60/interprete/cache')
if os.path.isdir(estrai.CACHE):
    shutil.rmtree(estrai.CACHE)

if __name__ == '__main__':
    estrai.main()
