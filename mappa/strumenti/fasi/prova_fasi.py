#!/usr/bin/env python3
"""Prove dei generatori delle fasi (tutti.py, comune.py) su una copia usa e getta dei dati del sito: i dati veri non si
toccano. Esce con 0 solo se tutto torna. Vuole i listati di src/converse/ (python3 tools/u6it.py extract)."""
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile

import comune

NOMI = ('catalogo.json', 'indizi.json', 'reazioni.json')
esiti = []


def prova(cosa, ok, dettaglio=''):
    esiti.append(bool(ok))
    print('%s %s%s' % ('ok  ' if ok else 'MALE', cosa, '' if ok else ': ' + str(dettaglio)[:600]))


def lancia(web, *args, script='tutti.py'):
    q = subprocess.run([sys.executable, '-B', os.path.join(comune.FASI, script), '--web', web] + list(args),
                       capture_output=True, text=True)
    return q.returncode, q.stdout + q.stderr


def leggi(web):
    return {n: comune.carica(n, web) for n in NOMI}


def scrivi(web, d):
    for n in NOMI:
        with open(os.path.join(web, 'dati', n), 'w', encoding='utf-8') as f:
            f.write(comune.in_testo(n, d[n]))


def senza_derivati(x):
    if isinstance(x, dict):
        return {k: senza_derivati(v) for k, v in x.items() if k not in comune.DERIVATI}
    return [senza_derivati(v) for v in x] if isinstance(x, list) else x


def passo(d, q, p):
    return next(x for m in d['catalogo.json']['quest'] if m['id'] == q for x in m['passi'] if x['id'] == p)


# --- i casi: ognuno su una sua copia dei dati gia' aggiornati, quindi girano insieme --------------------------------
def citazioni_vecchie(web, base):
    d = json.loads(json.dumps(base))
    passo(d, 'silenzio_matt', 'musica')['fonte'] = 'mod/converse/A013_Ariana.u6s:1'
    passo(d, 'silenzio_matt', 'musica')['testo'] = 'Un testo corretto a mano.'
    d['indizi.json']['rune_restituite/onore']['fonte'] = 'vecchia'
    r = {x['id']: x for x in d['reazioni.json']['reazioni']}
    r['R29']['battuta'], r['R35']['fonte'] = '"Vecchia."', 'vecchia'
    scrivi(web, d)
    e, t = lancia(web)
    yield 'una citazione vecchia si vede (esce con 1)', e == 1 and 'R35' in t and 'R29' in t, t
    e, t = lancia(web, '--scrivi')
    atteso = json.loads(json.dumps(base))
    passo(atteso, 'silenzio_matt', 'musica')['testo'] = 'Un testo corretto a mano.'
    yield '--scrivi la ripara, e il testo corretto a mano resta', e == 0 and leggi(web) == atteso, t


def nota_esclusione(web, base):
    d = json.loads(json.dumps(base))
    p = passo(d, 'silenzio_matt', 'grazie')
    giusta, p['fonte'] = p['fonte'], 'vecchia; esclusione: una nota a mano'
    scrivi(web, d)
    lancia(web, '--scrivi', script='dati_f61.py')
    dopo = passo(leggi(web), 'silenzio_matt', 'grazie')['fonte']
    yield 'la nota sull\'esclusione resta in fondo alla fonte nuova', dopo == giusta + '; esclusione: una nota a mano', dopo


def condizione_a_mano(web, base):
    d = json.loads(json.dumps(base))
    passo(d, 'silenzio_matt', 'musica')['condizione'] = {'tipo': 'flag', 'npc': 14, 'bit': 7}
    scrivi(web, d)
    e, t = lancia(web, '--scrivi', script='dati_f61.py')
    yield ('una condizione diversa dai listati: avviso, e resta quella del sito',
           e == 0 and 'silenzio_matt/musica, condizione' in t and leggi(web) == d, t)


def voce_mancante(web, base):
    d = json.loads(json.dumps(base))
    d['reazioni.json']['reazioni'] = [x for x in d['reazioni.json']['reazioni'] if x['id'] != 'R40']
    next(x for x in d['reazioni.json']['reazioni'] if x['id'] == 'R35')['fonte'] = 'vecchia'
    scrivi(web, d)
    e, t = lancia(web, '--scrivi', script='dati_r4.py')
    yield ('una voce che manca dal sito ferma il generatore senza scrivere',
           e == 1 and 'R40' in t and leggi(web) == d, t)


def gia_cosi(web, base):
    def byte():
        return [open(os.path.join(web, 'dati', n), 'rb').read() for n in NOMI]
    prima = byte()
    e, t = lancia(web)
    yield 'sui dati aggiornati risponde «gia\' cosi\'» e non scrive', e == 0 and byte() == prima, t


CASI = (gia_cosi, citazioni_vecchie, nota_esclusione, condizione_a_mano, voce_mancante)


def main():
    comune.servono_i_listati()
    cartella = tempfile.mkdtemp(prefix='u6-fasi-')
    try:
        web = os.path.join(cartella, 'web')
        shutil.copytree(os.path.join(comune.WEB, 'dati'), os.path.join(web, 'dati'))
        oggi = leggi(web)
        e, t = lancia(web, '--scrivi')
        prova('--scrivi riesce sui dati di oggi', e == 0, t)
        base = leggi(web)
        prova('cambiano solo fonte e battuta', senza_derivati(base) == senza_derivati(oggi))

        def caso(f):
            suo = os.path.join(cartella, f.__name__)
            shutil.copytree(web, suo)
            return list(f(suo, base))
        with concurrent.futures.ThreadPoolExecutor(len(CASI)) as gruppo:
            for righe in gruppo.map(caso, CASI):
                for r in righe:
                    prova(*r)
    finally:
        shutil.rmtree(cartella)
    print('prove dei generatori: %d su %d' % (sum(esiti), len(esiti)))
    return 0 if all(esiti) else 1


if __name__ == '__main__':
    sys.exit(main())
