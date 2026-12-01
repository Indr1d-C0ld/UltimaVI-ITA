#!/usr/bin/env python3
"""I rapporti dell'interprete (tools/u6interp.py) sui listati dei personaggi che portano oggetti, per confrontare due
versioni dell'interprete (correzione «motore» della F6.5: le qualita' della scorta del PNG).

    python3 confronta.py INTERPRETE CARTELLA_USCITA      # scrive un rapporto per listato e motore
    diff -r prima/rapporti dopo/rapporti

I listati sono quelli dei personaggi con qualcosa in «porta» di mappa/web/dati/personaggi.json, quello di mod/ (se
c'e') e l'originale di src/; ogni rapporto e' la visita completa (senza --risposte), nei due motori.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

PROGETTO = '/data/claude/ultima6'
SRC = os.path.join(PROGETTO, 'src', 'converse')
MOD = os.path.join(PROGETTO, 'mod', 'converse')


def listati():
    ids = {p['id'] for p in json.load(open(os.path.join(PROGETTO, 'mappa/web/dati/personaggi.json'), encoding='utf-8'))
           if p.get('porta')}
    out = []
    for cart, tag in ((MOD, 'mod'), (SRC, 'src')):
        for f in sorted(os.listdir(cart)):
            if not f.endswith('.u6s'):
                continue
            with open(os.path.join(cart, f), encoding='latin-1') as fh:
                for riga in fh:
                    if riga.strip().startswith('SIDENT'):
                        npc = int(riga.split()[1])
                        if npc in ids:
                            out.append((tag, os.path.join(cart, f)))
                        break
    return out


def uno(interp, uscita, tag, percorso, motore):
    nome = '%s_%s_%s.txt' % (tag, os.path.basename(percorso)[:-4], motore)
    r = subprocess.run([sys.executable, interp, os.path.relpath(percorso, PROGETTO), '--motore', motore], capture_output=True, text=True,
                       cwd=PROGETTO, timeout=1800)
    with open(os.path.join(uscita, nome), 'w', encoding='utf-8') as f:
        f.write(r.stdout)
        if r.returncode or r.stderr:
            f.write('\n--- uscita %d\n%s' % (r.returncode, r.stderr))
    return nome


def main():
    interp, uscita = sys.argv[1], sys.argv[2]
    os.makedirs(uscita, exist_ok=True)
    lavori = [(t, p, m) for t, p in listati() for m in ('scummvm', 'dos')]
    with ThreadPoolExecutor(6) as ex:
        for n in ex.map(lambda x: uno(interp, uscita, *x), lavori):
            print(n, flush=True)


if __name__ == '__main__':
    main()
