"""Da dove vengono le differenze con la ricerca: u6interp con due regole del prototipo rimesse al loro posto.

1. La risposta a ASK e ASKC non riscrive la variabile chiesta prima con INPUT (il prototipo); Nuvie invece la
   riscrive a ogni risposta finche' non arriva un DECL o un ASSIGN (assign_input, core/converse_interpret.cpp:1305-1312,
   chiamata da core/converse.cpp:604-605).
2. La chiave degli stati contiene anche la variabile che la prossima risposta riscrive (u6interp la toglie: e'
   morta, quindi due stati che differiscono solo li' si comportano allo stesso modo).

Con le due regole rimesse le 960 esplorazioni hanno gli stessi stati del prototipo, una per una, e le voci
coincidono anche nel numero di osservazioni: restano solo due «esempio» di Dr Cat a pari lunghezza, scelti in un
altro ordine perche' u6interp prova i RAND uno per uno (il prototipo dava a tutti i RAND di un tratto lo stesso
esito).

    python3 variante_ricerca.py      # scrive in $VARIANTE (scratch) e confronta con ../botteghe/proto.json
"""
import os
import shutil
import subprocess
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
FUORI = os.environ.get('VARIANTE', '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f60/interprete/variante')
os.makedirs(FUORI, exist_ok=True)
shutil.copy(os.path.join(QUI, 'interp.py'), os.path.join(FUORI, 'interp.py'))
sys.path.insert(0, QUI)
sys.path.insert(1, os.path.join(os.path.dirname(QUI), 'botteghe'))
import interp  # noqa: E402,F401  (interp.py di questa cartella mette tools/ nel percorso)
import u6interp as U  # noqa: E402

_give_input = U.give_input


def give_input(st, kind, value, run=None):
    if kind in ('ask', 'askc'):
        d = st.decl
        st.decl = (0, 0)
        _give_input(st, kind, value)
        st.decl = d
    else:
        _give_input(st, kind, value)


_key = U.State.key


def key(self):
    dv, dt = self.decl
    return _key(self) + (self.vars.get(dv) if dt == 0xb2 else None, self.svars.get(dv) if dt == 0xb3 else None)


U.give_input = give_input
U.State.key = key
import estrai  # noqa: E402

estrai.QUI = FUORI
estrai.CACHE = os.path.join(FUORI, 'cache')
shutil.rmtree(estrai.CACHE, ignore_errors=True)

if __name__ == '__main__':
    estrai.main()
    subprocess.run([sys.executable, os.path.join(QUI, 'confronta.py'), os.path.join(FUORI, 'proto.json')])
