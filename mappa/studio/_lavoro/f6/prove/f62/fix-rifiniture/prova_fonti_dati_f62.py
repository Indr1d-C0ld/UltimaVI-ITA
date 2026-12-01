#!/usr/bin/env python3
r"""Correzione «rifiniture» della F6.2 (9/10/2026): prova, SOLO su una copia del sito, della correzione proposta per
le due fonti scritte da f62/sito/dati_f62.py (file del sito, non delle rifiniture: qui non si cambia).

  1. catalogo, sulla_bocca_di_tutti: R09 e R10 hanno lo stesso bit 6 di Anya ma due SETF (mod/converse/A015_Anya.u6s:50
     e :45); traguardi() di dati_f62.py (riga 444 nella versione delle 00:49) cita solo fonti_setf[ids[0]].
     Proposta: una citazione per ogni riga di SETF.
  2. indizio di otto_rune: R01 e' divisa in due IF (A005_Lord_British.u6s:113, le cinque rune; :116, i bit 13/6, 64/6,
     76/4; SETF a :118); indizi() di dati_f62.py (righe 497-498 alle 00:49) cita solo b['se']. Proposta:
     «:%d-%d» % (b['se'], b['setf']).

Esegue il sorgente vero di dati_f62.py con le due sostituzioni (e __file__ uguale all'originale, cosi' i percorsi
relativi restano giusti) con --web COPIA --scrivi, poi il verificatore del collaudo (f62/col-sito/fonti_f62.py) letto
sulla copia, poi il banco del cronista (f6/prove/f61/cronista/banco_cronista.py) con --sovrapponi i due file corretti e
--radice nella cartella. Il banco va ritoccato anche lui: nella prova dati_dei_traguardi_e_dell_indizio il controllo
«otto_rune: la fonte cita l'IF di R01» (banco_cronista.py:1368) cerca «:(\d+) (F6.2, R01» e con l'intervallo non trova
la fonte; qui lo si fa girare con «:(\d+)(?:-\d+)? (F6.2, R01» (stessa sostituzione al volo).
Uso: python3 prova_fonti_dati_f62.py CARTELLA_IN_SCRATCH   (la crea; non scrive altrove)
Se il sito ha gia' corretto dati_f62.py o il banco, lo script si ferma con «e' cambiato»: allora vale la prova vera,
cioe' dati_f62.py --scrivi, f62/col-sito/fonti_f62.py e il banco.
"""
import os
import shutil
import subprocess
import sys

U6 = '/data/claude/ultima6'
ORIG = U6 + '/mappa/studio/_lavoro/f6/prove/f62/sito/dati_f62.py'
FONTI = U6 + '/mappa/studio/_lavoro/f6/prove/f62/col-sito/fonti_f62.py'
BANCO = U6 + '/mappa/studio/_lavoro/f6/prove/f61/cronista/banco_cronista.py'
VB = "m = re.search(r'(mod/converse/A005_Lord_British\\.u6s):(\\d+) \\(F6\\.2, R01', ind['fonte'])"
NB = "m = re.search(r'(mod/converse/A005_Lord_British\\.u6s):(\\d+)(?:-\\d+)? \\(F6\\.2, R01', ind['fonte'])"

V1 = "        fonte = '; '.join('%s (%s: SETF %d)' % (fonti_setf[ids[0]], '/'.join(ids), b) for (n, b), ids in gruppi.items())\n"
N1 = ("        righe_setf = {}       # una citazione per ogni riga di SETF (R09 e R10: stesso bit, due SETF)\n"
      "        for (n, b), ids in gruppi.items():\n"
      "            for i in ids:\n"
      "                righe_setf.setdefault((fonti_setf[i], b), []).append(i)\n"
      "        fonte = '; '.join('%s (%s: SETF %d)' % (f, '/'.join(ids), b) for (f, b), ids in righe_setf.items())\n")
V2 = "'Whitsaber)' % (l.rel, b['se'], SEGNO_FONTE)"
N2 = "'Whitsaber)' % (l.rel, '%d-%d' % (b['se'], b['setf']), SEGNO_FONTE)"
V3 = "v['fonte'] += '; %s:%d %s le rune"
N3 = "v['fonte'] += '; %s:%s %s le rune"


def main():
    if len(sys.argv) != 2 or not sys.argv[1].startswith('/tmp/'):
        sys.exit('uso: prova_fonti_dati_f62.py /tmp/.../cartella  (solo in scratch)')
    dove = sys.argv[1]
    dati = os.path.join(dove, 'web', 'dati')
    os.makedirs(dati, exist_ok=True)
    for nome in ('album.json', 'catalogo.json', 'indizi.json', 'reazioni.json'):
        shutil.copy(os.path.join(U6, 'mappa', 'web', 'dati', nome), dati)
    src = open(ORIG, encoding='utf-8').read()
    for v, n in ((V1, N1), (V2, N2), (V3, N3)):
        if src.count(v) != 1:
            sys.exit('dati_f62.py e\' cambiato: non trovo %r' % v[:60])
        src = src.replace(v, n)
    corretto = os.path.join(dove, 'dati_f62_corretto.py')
    open(corretto, 'w', encoding='utf-8').write(
        'import sys\nsrc = open(%r, encoding="utf-8").read()\n' % (corretto + '.src') +
        'g = {"__name__": "__main__", "__file__": %r}\nsys.argv[0] = %r\n' % (ORIG, ORIG) +
        'exec(compile(src, %r, "exec"), g)\n' % ORIG)
    open(corretto + '.src', 'w', encoding='utf-8').write(src)
    for giro in (1, 2):         # il secondo giro deve dire «gia' cosi'» per tutti e tre
        r = subprocess.run([sys.executable, corretto, '--web', os.path.join(dove, 'web'), '--scrivi'],
                           capture_output=True, text=True)
        print('giro %d: %s' % (giro, ' | '.join(x for x in r.stdout.splitlines() if x.endswith(('cosi\'', 'scritto')))))
    fonti = open(FONTI, encoding='utf-8').read().replace("U6 + '/mappa/web/dati/", repr(dati + '/')[:-1] + "' + '")
    open(os.path.join(dove, 'fonti_copia.py'), 'w', encoding='utf-8').write(fonti)
    r = subprocess.run([sys.executable, os.path.join(dove, 'fonti_copia.py')], capture_output=True, text=True)
    print('\n'.join(x for x in r.stdout.splitlines() if not x.startswith('ok ')) + '\nverificatore: uscita %d' % r.returncode)
    esito = r.returncode
    b = open(BANCO, encoding='utf-8').read()
    if b.count(VB) != 1:
        sys.exit('banco_cronista.py e\' cambiato: non trovo la riga della fonte di R01')
    banco = os.path.join(dove, 'banco_corretto.py')
    open(banco + '.src', 'w', encoding='utf-8').write(b.replace(VB, NB))
    open(banco, 'w', encoding='utf-8').write(
        'import sys\nsrc = open(%r, encoding="utf-8").read()\n' % (banco + '.src') +
        'g = {"__name__": "__main__", "__file__": %r}\nsys.argv[0] = %r\n' % (BANCO, BANCO) +
        'exec(compile(src, %r, "exec"), g)\n' % BANCO)
    radice = os.path.join(dove, 'banco')
    os.makedirs(radice, exist_ok=True)
    r = subprocess.run([sys.executable, banco, '--radice', radice, '--sovrapponi',
                        os.path.join(dati, 'catalogo.json'), os.path.join(dati, 'indizi.json')],
                       capture_output=True, text=True, timeout=1200)
    righe = [x for x in r.stdout.splitlines() if ' prove su ' in x or 'NON TORNA' in x or x.startswith('    NO')]
    print('\n'.join(righe) + '\nbanco: uscita %d' % r.returncode)
    return esito or r.returncode


if __name__ == '__main__':
    sys.exit(main())
