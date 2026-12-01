"""Confronta i rapporti dell'interprete di prima della rifinitura (prima_f61/tools/u6interp.py) con quelli di
tools/u6interp.py, listato per listato, senza i tempi. Serve a vedere che la rifinitura cambia solo cio' che deve.

    python3 confronta.py                 # i listati di mod/, motori scummvm e dos
    python3 confronta.py --src           # i 200 listati di src/, solo scummvm (piu' corto: --profondita 3)

La copia vecchia si carica da una cartella temporanea (con RADICE fissata alla radice del progetto), che poi si
cancella. Esito dell'8/10/2026: 10 rapporti diversi su 27 della mod (5 listati x 2 motori), 12 su 200 di src; tutte
differenze attese: i mondi corpo_oro e colletta_corpo per chi guarda un corpo (i guaritori, Glen, Mole), gli avvisi
sulla qualita' (Lord British, Pridgarm, Dr Cat) e Papa', dove la chiave del PNG ora ha qualita' ignota e, data una
volta, non c'e' piu' (prima ne restava una «fantasma» con la qualita' chiesta da HASOBJ: le righe 73-76 risultavano
mai eseguite).
"""
import json
import os
import shutil
import sys
import tempfile

RADICE = '/data/claude/ultima6'
VECCHIO = os.path.join(RADICE, 'mappa/studio/_lavoro/f6/prima_f61/tools/u6interp.py')


def pulisci(x):
    if isinstance(x, dict):
        return {k: pulisci(v) for k, v in x.items() if k not in ('secondi', 'descrizione')}
    if isinstance(x, (list, tuple)):
        return [pulisci(v) for v in x]
    return x


def main():
    src = '--src' in sys.argv
    tmp = tempfile.mkdtemp(prefix='confronta-u6interp-')
    try:
        testo = open(VECCHIO, encoding='utf-8').read().replace(
            'RADICE = os.path.dirname(QUI)', 'RADICE = %r' % RADICE, 1)
        open(os.path.join(tmp, 'u6interp_vecchio.py'), 'w', encoding='utf-8').write(testo)
        sys.path.insert(0, os.path.join(RADICE, 'tools'))
        sys.path.insert(0, tmp)
        import u6interp as nuovo
        import u6interp_vecchio as vecchio
        cartella = nuovo.SRC if src else nuovo.MOD
        nomi = sorted(f[:-4] for f in os.listdir(cartella) if f.endswith('.u6s'))
        motori = ('scummvm',) if src else ('scummvm', 'dos')
        limiti = dict(max_input=3, max_domande=1, passate=1, max_stati=3000) if src else \
            dict(max_input=4, max_domande=2, passate=1)
        diversi = []
        for mot in motori:
            for nome in nomi:
                out = []
                for mod in (vecchio, nuovo):
                    l = mod.Listato(mod.trova_listato(nome, src))
                    mondi = mod.mondi_di_prova(l)
                    for m in mondi:
                        m.motore, m.dos = mot, mot == 'dos'
                    r = mod.rapporto(l, mondi, **limiti)
                    out.append(json.loads(json.dumps(pulisci(r), default=str)))
                if out[0] != out[1]:
                    diversi.append((mot, nome, [k for k in out[0] if out[0][k] != out[1].get(k)]))
        print('%d listati di %s; %d rapporti diversi' % (len(nomi), 'src' if src else 'mod', len(diversi)))
        for d in diversi:
            print('  %s %s: %s' % (d[0], d[1], ', '.join(d[2])))
    finally:
        shutil.rmtree(tmp)


if __name__ == '__main__':
    main()
