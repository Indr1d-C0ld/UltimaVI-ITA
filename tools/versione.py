#!/usr/bin/env python3
"""La versione di Ultima VI in italiano, dal file VERSIONE in cima al progetto.

    python3 tools/versione.py              il numero (per esempio 0.10.0)
    python3 tools/versione.py --json       il numero, il commit e l'ora, per il sito (mappa/pubblica.sh)
    python3 tools/versione.py --controlla  VERSIONE ben fatta e uguale alla prima versione di NOVITA.md; avvisa se
                                           la build (build/ul6/U6IT.VER) e' di un'altra versione
    python3 tools/versione.py --note       il capitolo di NOVITA.md di questa versione (il testo della release); si
                                           rifiuta se contiene ancora un commento HTML, cioe' una nota da togliere

Il numero va nella build come U6IT.VER (tools/u6it.py build), accanto a U6IT.TXT, che non cambia mai: il suo md5 e'
la chiave con cui la ScummVM italiana riconosce la versione italiana del gioco.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(ROOT, 'VERSIONE')
NOVITA = os.path.join(ROOT, 'NOVITA.md')
BUILD_VER = os.path.join(ROOT, 'build', 'ul6', 'U6IT.VER')
FORMA = re.compile(r'^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$')
# i titoli delle versioni in NOVITA.md: «## 0.10.0 — ...»
TITOLO = re.compile(r'^## +([0-9][0-9A-Za-z.\-]*)')


class ErroreVersione(Exception):
    pass


def leggi(percorso=FILE):
    """Il numero di VERSIONE, controllato: tre numeri separati da punti."""
    try:
        with open(percorso, encoding='ascii') as f:
            testo = f.read()
    except FileNotFoundError:
        raise ErroreVersione('manca %s' % percorso)
    except UnicodeDecodeError:
        raise ErroreVersione('%s non e\' in ASCII' % percorso)
    righe = testo.splitlines()
    if len(righe) != 1 or not testo.endswith('\n'):
        raise ErroreVersione('%s deve avere una riga sola, col numero e l\'a capo' % percorso)
    numero = righe[0].strip()
    if numero != righe[0] or not FORMA.match(numero):
        raise ErroreVersione('%s dice %r: serve MAGGIORE.MINORE.CORREZIONE, per esempio 1.0.0' % (percorso, righe[0]))
    return numero


def commit():
    """L'abbreviazione del commit del progetto, o None senza git."""
    try:
        r = subprocess.run(['git', '-C', ROOT, 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True,
                           timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    h = r.stdout.strip()
    return h if r.returncode == 0 and re.fullmatch(r'[0-9a-f]{4,40}', h) else None


def versioni_novita(percorso=NOVITA):
    with open(percorso, encoding='utf-8') as f:
        return [m.group(1) for m in (TITOLO.match(r) for r in f) if m]


def controlla():
    numero = leggi()
    problemi = []
    try:
        titoli = versioni_novita()
    except FileNotFoundError:
        titoli = None
        problemi.append('manca NOVITA.md')
    if titoli is not None:
        if not titoli:
            problemi.append('NOVITA.md non ha titoli di versione («## %s — ...»)' % numero)
        elif titoli[0] != numero:
            problemi.append('VERSIONE dice %s, ma la prima versione di NOVITA.md e\' %s' % (numero, titoli[0]))
        if len(set(titoli)) != len(titoli):
            problemi.append('NOVITA.md ha due volte la stessa versione')
    for p in problemi:
        print('versione.py: ' + p, file=sys.stderr)
    if problemi:
        return 1
    try:
        with open(BUILD_VER, encoding='ascii') as f:
            nella_build = f.read().strip()
        if nella_build != numero:
            print('AVVISO: la build in build/ul6 e\' della %s, il progetto della %s: «python3 tools/u6it.py build»'
                  % (nella_build, numero))
    except (OSError, UnicodeDecodeError):
        pass
    print('versione %s, uguale in VERSIONE e NOVITA.md' % numero)
    return 0


def note(numero, percorso=NOVITA):
    """Il capitolo di NOVITA.md della versione, senza il titolo."""
    righe, dentro = [], False
    with open(percorso, encoding='utf-8') as f:
        for r in f:
            if r.startswith('## '):
                m = TITOLO.match(r)
                dentro = bool(m) and m.group(1) == numero
            elif dentro:
                righe.append(r)
    testo = ''.join(righe).strip()
    if not testo:
        raise ErroreVersione('NOVITA.md non ha un capitolo per la %s' % numero)
    if '<!--' in testo:
        raise ErroreVersione('il capitolo della %s in NOVITA.md ha ancora un commento da togliere (<!-- ... -->): '
                             'va riletto prima del rilascio' % numero)
    return testo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--json', action='store_true', help='numero, commit e ora, in JSON')
    g.add_argument('--controlla', action='store_true', help='VERSIONE contro NOVITA.md e la build')
    g.add_argument('--note', action='store_true', help='il capitolo di NOVITA.md di questa versione')
    args = ap.parse_args()
    try:
        if args.controlla:
            return controlla()
        numero = leggi()
        if args.note:
            print(note(numero))
            return 0
    except (ErroreVersione, OSError) as e:
        print('versione.py: %s' % e, file=sys.stderr)
        return 1
    if args.json:
        ora = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
        print(json.dumps({'versione': numero, 'commit': commit(), 'pubblicato': ora}, ensure_ascii=True))
    else:
        print(numero)
    return 0


if __name__ == '__main__':
    sys.exit(main())
