#!/usr/bin/env python3
"""F6.6, collaudo del listino: la prova di --controlla di mappa/strumenti/genera_botteghe.py su una COPIA del progetto.

Diversa da quella del lavoro (f66/generatore/prova_controlla.py, che sposta RADICE nel modulo e collega src/ e mappa/ ai
veri): qui la radice finta e' fatta di copie (tools/, src/converse, mod/converse, ul6/, il .po, web/dati e
incantesimi.js, lo strumento, le correzioni) e lo strumento gira da li' come programma, quindi RADICE la calcola da
solo. La cache sta in scratch, i .pyc non si scrivono. Il botteghe.json vero si passa con --uscita ed e' solo letto
(--controlla non scrive). Nessun file vero e' toccato.

I casi (diversi da quelli del lavoro):
  1. James (src, senza correzioni): la mazza da 35 a 36 nella tabella DATA (il prezzo non e' nel codice);
  2. Tiberius (mod): la soglia del karma delle cure gratis da 40 a 50 (solo la cura, non l'antidoto);
  3. Dr Cat (src, voce corretta a mano): il minimo del libro da 50 a 60, dentro le righe citate (583-620), senza
     spostare righe: la correzione impone prezzo_min 50 a mano, quindi solo l'impronta puo' accorgersene;
  4. Kador (src, voce corretta a mano): la multa di karma da 5 a 9, riga 92, dentro le righe citate (85-108);
  5. Rufus (src): niente piu' oro (il DELETE delle monete tolto) -> «non muove piu' oro»;
  6. Nan (src, mai bottega): un DELETE di 5 monete al saluto -> «ora muove oro».

    python3 prova_controlla_col.py [SCRATCH]
"""
import os
import shutil
import subprocess
import sys

PROGETTO = '/data/claude/ultima6'
SCRATCH = sys.argv[1] if len(sys.argv) > 1 else \
    '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f66/col-listino/controlla'
R = os.path.join(SCRATCH, 'radice')


def copia(rel, file=False):
    a, b = os.path.join(PROGETTO, rel), os.path.join(R, rel)
    os.makedirs(os.path.dirname(b), exist_ok=True)
    if file:
        shutil.copy2(a, b)
    else:
        shutil.copytree(a, b, ignore=shutil.ignore_patterns('__pycache__'))


def cambia(rel, da, a):
    p = os.path.join(R, rel)
    t = open(p, encoding='latin-1').read()
    assert t.count(da) >= 1, (rel, da)
    n = t.count('\n')
    t = t.replace(da, a, 1)
    assert t.count('\n') == n or '\n' in a, rel
    open(p, 'w', encoding='latin-1').write(t)


def main():
    if os.path.exists(SCRATCH):
        shutil.rmtree(SCRATCH)
    os.makedirs(R)
    for d in ('tools', 'src/converse', 'mod/converse', 'ul6', 'mappa/web/dati'):
        copia(d)
    for f in ('traduzione/dialoghi.po', 'mappa/web/assets/incantesimi.js', 'mappa/strumenti/genera_botteghe.py',
              'mappa/manuale/botteghe_correzioni.json'):
        copia(f, file=True)
    vero = os.path.join(PROGETTO, 'mappa/web/dati/botteghe.json')
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    cmd = [sys.executable, os.path.join(R, 'mappa/strumenti/genera_botteghe.py'), '--controlla', '--uscita', vero,
           '--cache', os.path.join(SCRATCH, 'cache')]
    # 0. la copia intatta: deve tornare tutto (e scalda la cache)
    p0 = subprocess.run(cmd, capture_output=True, text=True, env=env)
    print('--- copia intatta: esce con %d' % p0.returncode)
    print(p0.stdout[-600:], p0.stderr[-600:])
    # 1-6
    cambia('src/converse/A071_James.u6s', 'DATA "\\n\\x00#\\x00\\x14\\x00(', 'DATA "\\n\\x00$\\x00\\x14\\x00(')
    righe = open(os.path.join(R, 'mod/converse/A026_Tiberius.u6s'), encoding='latin-1').read().split('\n')
    assert righe[207].strip() == 'IF 20 VAR d3:40 LT EVAL', righe[207]
    righe[207] = righe[207].replace('d3:40', 'd3:50')
    open(os.path.join(R, 'mod/converse/A026_Tiberius.u6s'), 'w', encoding='latin-1').write('\n'.join(righe))
    cambia('src/converse/B011_Dr__Cat.u6s', 'IF 0 VAR d3:50 LT EVAL', 'IF 0 VAR d3:60 LT EVAL')
    cambia('src/converse/B036_Kador.u6s', 'SUBKARMA d3:5 EVAL', 'SUBKARMA d3:9 EVAL')
    cambia('src/converse/A023_Rufus.u6s', 'DELETE 3 VAR d3:0 NPC EVAL d3:88 EVAL d3:0 EVAL d3:2 EVAL',
           'TEXT "(prova: niente oro)"')
    cambia('src/converse/A012_Nan.u6s',
           '    TEXT "\\"Fare thee well, and watch thy step! The spiders are lurking everywhere.\\"\\n"\n',
           '    TEXT "\\"Fare thee well, and watch thy step! The spiders are lurking everywhere.\\"\\n"\n'
           '    DELETE d3:1 EVAL d3:88 EVAL d3:0 EVAL d3:5 EVAL\n')
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    out = p.stdout + p.stderr
    print('--- copia ritoccata: esce con %d' % p.returncode)
    print(out)
    attese = [
        ('1 James: listato cambiato', 'listato cambiato: A071_James'),
        ('1 James: mazza 36', '"nome": "mazza", "obj": 39, "paga": "membro", "prezzo": 36'),
        ('1 James: ricompra 18', '"prezzo": 18'),
        ('2 Tiberius: listato cambiato', 'listato cambiato: A026_Tiberius'),
        ('2 Tiberius: karma_min 50', '"karma_min": 50'),
        ('3 Dr Cat: listato cambiato', 'listato cambiato: B011_Dr__Cat'),
        ('3 Dr Cat: correzione del libro da rileggere', 'B011_Dr__Cat, voce 1: le righe'),
        ('4 Kador: listato cambiato', 'listato cambiato: B036_Kador'),
        ('4 Kador: correzione da rileggere', 'B036_Kador, voce 1: le righe'),
        ('5 Rufus: non muove piu\' oro', 'non muove piu\' oro: A023_Rufus'),
        ('6 Nan: ora muove oro', 'ora muove oro: A012_Nan'),
    ]
    ok = p.returncode != 0 and p0.returncode == 0
    for nome, a in attese:
        t = a in out
        ok &= t
        print('%-48s %s' % (nome, 'segnalato' if t else 'NON SEGNALATO'))
    print('PROVA', 'RIUSCITA' if ok else 'CON MANCANZE')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
