#!/usr/bin/env python3
"""F6.6, prova di --controlla di mappa/strumenti/genera_botteghe.py senza toccare i listati veri.

Una radice finta in scratch: src/ e mappa/ sono collegamenti ai veri (si leggono e basta), mod/converse e' una copia, e
in quella copia si cambiano dei listati come farebbe una build della mod. Poi il generatore gira con RADICE, SRC e MOD
spostati sulla radice finta, scrive in scratch e confronta con il botteghe.json vero:

  1. un prezzo cambiato in un listato (Anya: la torta da 8 a 9) -> «listato cambiato» e la voce che cambia;
  2. una riga in piu' in testa a un listato corretto a mano (Heftimus, mod) -> «listato cambiato», le correzioni che
     non trovano piu' la voce (le righe sono scese di una) e le impronte delle righe citate che non tornano;
  3. un listato di src/ copiato in mod/ e ritoccato (Dr Cat) -> «listato cambiato di cartella».

    python3 prova_controlla.py            # stampa gli esiti; esce con 0 se ogni caso segnala quel che deve
"""
import contextlib
import io
import json
import os
import shutil
import sys

PROGETTO = '/data/claude/ultima6'
SCRATCH = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f66/generatore/controlla'
sys.path.insert(0, os.path.join(PROGETTO, 'mappa', 'strumenti'))
import genera_botteghe as g  # noqa: E402


def radice_finta():
    if os.path.exists(SCRATCH):
        shutil.rmtree(SCRATCH)
    os.makedirs(os.path.join(SCRATCH, 'mod'))
    os.symlink(os.path.join(PROGETTO, 'src'), os.path.join(SCRATCH, 'src'))
    os.symlink(os.path.join(PROGETTO, 'mappa'), os.path.join(SCRATCH, 'mappa'))
    os.symlink(os.path.join(PROGETTO, 'tools'), os.path.join(SCRATCH, 'tools'))
    shutil.copytree(os.path.join(PROGETTO, 'mod', 'converse'), os.path.join(SCRATCH, 'mod', 'converse'))
    g.RADICE = SCRATCH
    g.SRC = os.path.join(SCRATCH, 'src', 'converse')
    g.MOD = os.path.join(SCRATCH, 'mod', 'converse')


def cambia(nome, da, a, cartella='mod'):
    p = os.path.join(SCRATCH, cartella, 'converse', nome + '.u6s')
    t = open(p, encoding='latin-1').read()
    assert da in t, (nome, da)
    open(p, 'w', encoding='latin-1').write(t.replace(da, a, 1))


def controlla():
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        e = g.main(['--controlla', '--uscita', os.path.join(PROGETTO, 'mappa', 'web', 'dati', 'botteghe.json')])
    return e, out.getvalue()


def main():
    radice_finta()
    ok = True
    # 1. Anya: la torta da 8 a 9 monete (il prezzo e' nel codice: mod/converse/A015_Anya.u6s, il DELETE prima del NEW
    #    della torta 131); stesse righe, prezzo nuovo
    cambia('A015_Anya', 'DELETE 9 VAR EVAL d3:88 EVAL d3:0 EVAL d3:8 EVAL', 'DELETE 9 VAR EVAL d3:88 EVAL d3:0 EVAL d3:9 EVAL')
    # 2. Heftimus: una riga di commento in testa sposta tutte le righe di una
    cambia('A047_Heftimus', '; Heftimus - CONVERSE.A elemento 47, NPC 47\n',
           '; Heftimus - CONVERSE.A elemento 47, NPC 47\n; riga in piu\' (prova di --controlla)\n')
    # 3. Dr Cat in mod/, con un commento in testa
    shutil.copy(os.path.join(PROGETTO, 'src', 'converse', 'B011_Dr__Cat.u6s'),
                os.path.join(SCRATCH, 'mod', 'converse', 'B011_Dr__Cat.u6s'))
    cambia('B011_Dr__Cat', '; Dr_ Cat - CONVERSE.B elemento 11, NPC 110\n',
           '; Dr_ Cat - CONVERSE.B elemento 11, NPC 110\n; prova di --controlla\n')
    e, testo = controlla()
    print(testo)
    attese = ['listato cambiato: A015_Anya', '"prezzo": 9', 'listato cambiato: A047_Heftimus', 'listato cambiato di cartella: B011_Dr__Cat',
              'A047_Heftimus, voce', 'nessuna voce con']
    for a in attese:
        trovato = a in testo
        ok &= trovato
        print('%-55s %s' % (a, 'segnalato' if trovato else 'NON SEGNALATO'))
    ok &= e != 0
    print('esito di --controlla: %d (deve essere diverso da 0)' % e)
    print('PROVA', 'RIUSCITA' if ok else 'FALLITA')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
