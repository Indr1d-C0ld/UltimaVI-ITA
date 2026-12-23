#!/usr/bin/env python3
"""I sei generatori delle fasi, uno dopo l'altro (dati_f61.py, dati_f62.py, dati_f64.py, dati_f65.py, dati_r4.py,
dati_r5.py): le fonti e le battute che i dati del sito (mappa/web/dati/) prendono dai listati dei dialoghi e da
dialoghi.po.

  tutti.py               controlla: esce con 1 se una citazione non e' piu' quella di oggi (lo lancia collauda.sh)
  tutti.py --scrivi      aggiorna catalogo.json, indizi.json e reazioni.json
  tutti.py --web DIR     un'altra copia del sito

Va rilanciato dopo ogni ritocco a mod/converse o a traduzione/dialoghi.po, che spostano le righe. I testi del sito non
li tocca (comune.py).
"""
import argparse
import os
import subprocess
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
GENERATORI = ('dati_f61.py', 'dati_f62.py', 'dati_f64.py', 'dati_f65.py', 'dati_r4.py', 'dati_r5.py')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--scrivi', action='store_true')
    ap.add_argument('--web')
    a = ap.parse_args()
    args = (['--scrivi'] if a.scrivi else []) + (['--web', a.web] if a.web else [])
    falliti = []
    # in fila, non insieme: con --scrivi toccano gli stessi file
    for g in GENERATORI:
        q = subprocess.run([sys.executable, '-B', os.path.join(QUI, g)] + args, capture_output=True, text=True)
        righe = (q.stdout + q.stderr).strip()
        if q.returncode:
            falliti.append(g)
        if q.returncode or a.scrivi or 'AVVISO' in righe:
            print('--- %s (esce con %d)\n%s' % (g, q.returncode, righe))
    if falliti:
        print('fonti non aggiornate, o voci da rivedere: %s («python3 mappa/strumenti/fasi/tutti.py --scrivi»)'
              % ', '.join(falliti))
        return 1
    print('%d generatori: %s' % (len(GENERATORI), 'fatto' if a.scrivi else 'fonti e battute gia\' cosi\''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
