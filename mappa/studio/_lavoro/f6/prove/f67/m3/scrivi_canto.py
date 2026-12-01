#!/usr/bin/env python3
"""scrivi_canto.py PRIVATO N SCARTO [RIGA...]: scrive PRIVATO/canto_bivacco.txt come lo scrive il cronista
(TELEMETRIA.md §10.3: «CANTO n gm», poi le righe; ISO-8859-1, '\\n' anche in fondo, 640, scritto a parte e
rinominato), con gm = i minuti di gioco di PRIVATO/vivo.json meno SCARTO (negativo: dal futuro). Senza righe, la
strofa di prova di 5 righe qui sotto. --crudo TESTO scrive il TESTO cosi' com'e' (per i file che non tornano), con
\\n per gli a capo e {GM} per i minuti. --via toglie il file. Per le prove della F6.7, lavoro motore 3."""
import json
import os
import sys

STROFA = ['Ecco Britain!', 'Ride ogni cuore.', 'Di "La missione', "dell'Avatar\"", 'canto il valore.']


def minuti(v):
    h, m = (int(x) for x in v['ora'].split(':'))
    mese, giorno, anno = (int(x) for x in v['data'].split('-'))
    return ((((anno * 12 + mese - 1) * 28 + giorno - 1) * 24 + h) * 60) + m


def scrivi(priv, dati):
    dest = os.path.join(priv, 'canto_bivacco.txt')
    tmp = os.path.join(priv, '.canto_bivacco.txt.%d.tmp' % os.getpid())
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o640)
    os.write(fd, dati)
    os.close(fd)
    os.chmod(tmp, 0o640)
    os.replace(tmp, dest)
    return dest


a = sys.argv[1:]
priv = a.pop(0)
if a and a[0] == '--via':
    p = os.path.join(priv, 'canto_bivacco.txt')
    if os.path.exists(p):
        os.unlink(p)
    print('tolto', p)
    sys.exit(0)
ora = minuti(json.load(open(os.path.join(priv, 'vivo.json'))))
if a and a[0] == '--crudo':
    testo = a[1].replace('\\n', '\n').replace('{GM}', str(ora))
    print(scrivi(priv, testo.encode('latin-1')), repr(testo))
    sys.exit(0)
n, scarto = int(a[0]), int(a[1])
righe = a[2:] or STROFA
testo = 'CANTO %d %d\n' % (n, ora - scarto) + ''.join(r + '\n' for r in righe)
print(scrivi(priv, testo.encode('latin-1')), 'ora %d, gm %d' % (ora, ora - scarto))
print(testo, end='')
