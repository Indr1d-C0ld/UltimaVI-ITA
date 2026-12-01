#!/usr/bin/env python3
"""F6.4 (dialoghi seconda meta', copia di f6/prove/f63/dialoghi/svm_chiedi.py): «chiedi» di dos.py per la ScummVM di svm.sh: per ogni voce ('type:PAROLA', 'k:TASTI,...' o '=') scrive, poi
legge le pagine della pergamena riconoscendo la freccia dell'attesa (freccia.png, la stessa dell'originale: il riquadro del
testo sta a 532,389 nella schermata del display, misurato) e preme Return da sola; unisce le pagine in
SCRATCH/svm/foto/PREFISSO_tutto.png.

    python3 svm_chiedi.py PREFISSO voci...
"""
import os
import subprocess
import sys
import time

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import dos  # noqa: E402

FOTO = os.path.join(dos.SCRATCH, 'svm', 'foto')
ENV = dict(os.environ, DISPLAY=dos.DISPLAY)


class Svm:
    def tasti(self, *tt):
        subprocess.run([os.path.join(QUI, 'svm.sh'), 'k'] + list(tt), env=ENV, capture_output=True)


def riquadro(d, percorso):
    from PIL import Image
    tmp = percorso + '.full.png'
    subprocess.run(['import', '-window', 'root', tmp], env=ENV, capture_output=True)
    im = Image.open(tmp).convert('RGB').crop((532, 389, 832, 584))
    os.remove(tmp)
    return im


dos.riquadro = riquadro
_campioni = dos.campioni
# la ScummVM scrive il testo piu' adagio dell'originale: piu' campioni, piu' distanti, prima di dire che il testo e' fermo
dos.campioni = lambda d, percorso, n=8, pausa=0.45: _campioni(d, percorso, n, pausa)


def main(prefisso, voci):
    from PIL import Image
    os.makedirs(FOTO, exist_ok=True)
    d = Svm()
    base = os.path.join(FOTO, prefisso)
    n = 0
    righe = []
    for v in voci:
        if v.startswith('type:'):
            d.tasti(v, 'Return')
        elif v.startswith('k:'):
            d.tasti(*v[2:].split(','))
        time.sleep(0.6)
        pagine, n = dos.avanti(d, base, n)
        righe.append(pagine)
    larg = max(len(r) for r in righe) * 300
    tutto = Image.new('RGB', (larg, 195 * len(righe)), 'white')
    for i, r in enumerate(righe):
        for j, p in enumerate(r):
            tutto.paste(Image.open(p), (j * 300, i * 195))
    out = base + '_tutto.png'
    tutto.save(out)
    print(out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
