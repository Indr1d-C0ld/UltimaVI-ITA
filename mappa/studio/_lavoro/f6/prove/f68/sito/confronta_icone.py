#!/usr/bin/env python3
"""F6.8, rifiniture: la tessera 697 (il liuto del canto) in ICONE['diario'] di mappa/strumenti/estrai_grafica.py, senza
muovere le altre icone. Non scrive nel sito: le uscite vanno in scratch.

  1. estrai_grafica.py di prima (la copia in f6/prima_f68/, con i percorsi del progetto) e quello di oggi, nella stessa
     cartella di dati del sito: icone.png deve uscire identico al byte, icone.json diverso solo nel gruppo 'diario' (con
     697), in 'righe_aggiunte' (0) e nella 'nota';
  2. quello di oggi due volte: uscite identiche (lo script e' deterministico);
  3. il foglio di oggi contro web/assets/u6/icone.png del sito: le righe fisse uguali (posizioni e pixel), ogni tessera
     del sito coi suoi pixel identici; e quante tessere cambierebbero posto se si rigenerasse oggi, con o senza la 697
     (le sezioni traguardi, personaggi e bestiario seguono i dati di web/dati/, cambiati dal 6/10).

    python3 confronta_icone.py | tee esito_icone.txt
"""
import filecmp
import json
import os
import shutil
import subprocess
import sys

from PIL import Image

R = '/data/claude/ultima6'
S = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/sito/icone'
SITO = os.path.join(R, 'mappa', 'web', 'assets', 'u6')


def esegui(percorso, nome, uscita):
    """estrai_grafica.py in un processo suo, con la cartella di uscita; le righe «icone:» del suo resoconto."""
    shutil.rmtree(uscita, ignore_errors=True)
    r = subprocess.run([sys.executable, percorso, uscita], capture_output=True, text=True, timeout=600)
    if r.returncode:
        raise RuntimeError('%s: %s' % (nome, r.stderr[-500:]))
    return [x for x in r.stdout.split('\n') if x.startswith('icone:')]


def specchio():
    """Lo script di prima (f6/prima_f68/) in un albero di scratch che rimanda al progetto con collegamenti simbolici
    (ul6, build, tools, mappa/web): i suoi percorsi relativi trovano i file veri, e l'uscita e' quella data."""
    m = os.path.join(S, 'specchio')
    shutil.rmtree(m, ignore_errors=True)
    os.makedirs(os.path.join(m, 'mappa', 'strumenti'))
    for x in ('ul6', 'build', 'tools'):
        os.symlink(os.path.join(R, x), os.path.join(m, x))
    os.symlink(os.path.join(R, 'mappa', 'web'), os.path.join(m, 'mappa', 'web'))
    shutil.copy(os.path.join(R, 'mappa/studio/_lavoro/f6/prima_f68/mappa/strumenti/estrai_grafica.py'),
                os.path.join(m, 'mappa', 'strumenti', 'estrai_grafica.py'))
    return os.path.join(m, 'mappa', 'strumenti', 'estrai_grafica.py')


def pixel(img, x, y):
    return img.crop((x, y, x + 16, y + 16)).tobytes()


def main():
    ok = True
    prima = esegui(specchio(), 'eg_prima', os.path.join(S, 'prima'))
    d1 = esegui(os.path.join(R, 'mappa/strumenti/estrai_grafica.py'), 'eg_dopo1', os.path.join(S, 'dopo_1'))
    d2 = esegui(os.path.join(R, 'mappa/strumenti/estrai_grafica.py'), 'eg_dopo2', os.path.join(S, 'dopo_2'))
    print('prima:', prima)
    print('oggi: ', d1)
    # 2. deterministico
    cmp = filecmp.dircmp(os.path.join(S, 'dopo_1'), os.path.join(S, 'dopo_2'))
    diversi = []

    def giro(c, base=''):
        diversi.extend(os.path.join(base, f) for f in c.diff_files + c.left_only + c.right_only)
        for k, sub in c.subdirs.items():
            giro(sub, os.path.join(base, k))
    giro(cmp)
    print('due esecuzioni di oggi: %s' % ('identiche' if not diversi else 'DIVERSE: %s' % diversi))
    ok &= not diversi
    # 1. prima e oggi
    png_uguale = filecmp.cmp(os.path.join(S, 'prima', 'icone.png'), os.path.join(S, 'dopo_1', 'icone.png'), shallow=False)
    a = json.load(open(os.path.join(S, 'prima', 'icone.json'), encoding='utf-8'))
    b = json.load(open(os.path.join(S, 'dopo_1', 'icone.json'), encoding='utf-8'))
    chiavi = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    gruppi = {g: sorted(set(b['gruppi'].get(g, [])) ^ set(a['gruppi'].get(g, []))) for g in set(a['gruppi']) | set(b['gruppi'])
              if a['gruppi'].get(g) != b['gruppi'].get(g)}
    print('icone.png, prima e oggi: %s' % ('identico al byte' if png_uguale else 'DIVERSO'))
    print('icone.json, chiavi diverse: %s; gruppi diversi: %s; righe_aggiunte: %s; tessere uguali: %s; la 697 a %s' % (
        chiavi, gruppi, b.get('righe_aggiunte'), a['tessere'] == b['tessere'], b['tessere'].get('697')))
    ok &= png_uguale and chiavi == ['gruppi', 'nota', 'righe_aggiunte'] and gruppi == {'diario': [697]} \
        and a['tessere'] == b['tessere'] and b.get('righe_aggiunte') == 0
    # 3. contro il sito
    s = json.load(open(os.path.join(SITO, 'icone.json'), encoding='utf-8'))
    ps, pb = Image.open(os.path.join(SITO, 'icone.png')).convert('RGBA'), Image.open(os.path.join(S, 'dopo_1', 'icone.png')).convert('RGBA')
    lim = s['righe_fisse'] * s['lato']
    fisse_s = {k: v for k, v in s['tessere'].items() if v[1] < lim}
    fisse_b = {k: v for k, v in b['tessere'].items() if v[1] < lim}
    fisse_ok = fisse_s == fisse_b and ps.crop((0, 0, ps.width, lim)).tobytes() == pb.crop((0, 0, pb.width, lim)).tobytes()
    pix = [k for k, (x, y) in s['tessere'].items() if k not in b['tessere'] or pixel(ps, x, y) != pixel(pb, *b['tessere'][k])]
    spostate = sorted((int(k) for k in s['tessere'] if s['tessere'][k] != b['tessere'].get(k)))
    print('contro il sito (web/assets/u6, %s): righe fisse (%d tessere) uguali, posizioni e pixel: %s' % (
        'righe %d/%d/%d/%d' % (s['righe_fisse'], s['righe_traguardi'], s['righe_personaggi'], s['righe_bestiario']),
        len(fisse_s), fisse_ok))
    print('  tessere del sito coi pixel diversi nel foglio di oggi: %d; tessere in piu\' o in meno: %s' % (
        len(pix), sorted(set(b['tessere']) ^ set(s['tessere']))))
    print('  rigenerando oggi cambierebbero posto %d tessere (le stesse con lo script di prima: %s), nelle sezioni sotto '
          'le righe fisse: %s' % (len(spostate), a['tessere'] == b['tessere'], spostate))
    print('  il gruppo traguardi del sito e di oggi: %s' % (sorted(set(b['gruppi']['traguardi']) ^ set(s['gruppi']['traguardi']))))
    ok &= fisse_ok and not pix
    print('esito: %s' % ('tutto torna' if ok else 'qualcosa non torna'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
