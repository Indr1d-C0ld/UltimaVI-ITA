#!/usr/bin/env python3
"""Riallinea le citazioni «file:riga» dei dati quando un ritocco sposta le righe dei listati o di dialoghi.po.

Le fonti dei dati (mappa/web/dati/*.json, mappa/manuale/*.json) citano traduzione/dialoghi.po e mod/converse/*.u6s per
numero di riga: una voce o un blocco in piu' sposta tutte le citazioni che vengono dopo. Questo strumento confronta ogni
file citato con quello di una revisione di git (di serie HEAD), riga per riga, e porta ogni citazione alla riga dove
quel testo sta adesso.

  riallinea_citazioni.py               dice che cosa cambierebbe (esce con 1 se c'e' qualcosa)
  riallinea_citazioni.py --scrivi      riscrive le citazioni
  riallinea_citazioni.py --da REV      un'altra revisione di partenza

Si puo' rilanciare: una stringa diversa da quella della revisione e' gia' stata riallineata o riscritta a mano e non si
tocca. Le citazioni che la revisione aveva gia' sbagliate restano sbagliate: le trova controlla_virtu.py (le battute
dell'epilogo e i mantra degli indizi). Dopo,
«mappa/strumenti/fasi/tutti.py --scrivi» rifa' le fonti che hanno un generatore.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import unicodedata

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(os.path.dirname(QUI))
DATI = ('mappa/web/dati/*.json', 'mappa/manuale/*.json')
# generati da altri dati (genera_manuale.py, genera_botteghe.py, genera_biblioteca.py): si rigenerano, non si toccano
GENERATI = {'mappa/web/dati/manuale.json', 'mappa/web/dati/incantesimi.json', 'mappa/web/dati/botteghe.json',
            'mappa/web/dati/biblioteca.json'}
RIGHE = r'\d+(?:-\d+)?(?:, ?\d+(?:-\d+)?)*'
# «file:righe», oppure «:righe» da solo, che vale per l'ultimo file citato nella stessa stringa («SETF 1 a :119»)
PEZZO = re.compile(rb'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', re.M)      # l'intestazione dei pezzi di git diff
CITAZIONE = re.compile(r'((?:traduzione/)?dialoghi\.po|mod/converse/\w+\.u6s|[\w./-]+\.(?:u6s|po|py|cpp|h|lua|json|md)):('
                       + RIGHE + r')|(?<=[ (]):(' + RIGHE + r')')


def alla_revisione(rev, percorso):
    q = subprocess.run(['git', '-C', RADICE, 'show', '%s:%s' % (rev, percorso)], capture_output=True)
    return q.stdout if q.returncode == 0 else None


class Righe:
    """Dove stanno adesso le righe che un file aveva alla revisione."""
    def __init__(self, rev):
        self.rev, self.mappe = rev, {}

    def mappa(self, percorso):
        """{riga di allora: riga di adesso}, o None se il file non e' cambiato (o alla revisione non c'era)."""
        if percorso not in self.mappe:
            q = subprocess.run(['git', '-C', RADICE, 'diff', '-U0', '--no-color', '--no-ext-diff', self.rev, '--', percorso],
                               capture_output=True)
            pezzi = [tuple(int(x) if x else 1 for x in m) for m in PEZZO.findall(q.stdout)]
            self.mappe[percorso] = pezzi or None
        return self.mappe[percorso]

    def dove(self, percorso, n):
        """La riga di adesso della riga n di allora; None se la riga e' stata tolta."""
        sposta = 0
        for a1, an, b1, bn in self.mappa(percorso):
            if an == 0:             # solo aggiunte, dopo la riga a1
                if n <= a1:
                    break
            elif n < a1:
                break
            elif n < a1 + an:       # dentro un pezzo cambiato: riga per riga se sono tante quante prima
                return b1 + n - a1 if an == bn else None
            sposta += bn - an
        return n + sposta


def percorso_di(nome):
    if nome.endswith('dialoghi.po'):
        return 'traduzione/dialoghi.po'
    return nome if nome.startswith('mod/converse/') else None


def riallinea(testo, righe, perse):
    ultimo = None

    def nuova(m):
        nonlocal ultimo
        if m.group(1):
            ultimo = percorso_di(m.group(1))
        spec = m.group(2) or m.group(3)
        if not ultimo or not righe.mappa(ultimo):
            return m.group(0)

        def una(n):
            r = righe.dove(ultimo, int(n.group(0)))
            if r is None:
                perse.append('%s:%s' % (ultimo, n.group(0)))
                return n.group(0)
            return str(r)
        return (m.group(1) or '') + ':' + re.sub(r'\d+', una, spec)
    return CITAZIONE.sub(nuova, testo)


def visita(ora, prima, righe, dove, cambi, perse):
    """Riallinea sul posto le stringhe di 'ora' uguali a quelle di 'prima', nello stesso posto (gli id delle liste)."""
    if isinstance(ora, dict):
        for k in ora:
            if isinstance(prima, dict) and k in prima:
                passo(ora, k, prima[k], righe, dove + '/' + str(k), cambi, perse)
    elif isinstance(ora, list) and isinstance(prima, list):
        per_id = {x['id']: x for x in prima if isinstance(x, dict) and 'id' in x}
        for i, x in enumerate(ora):
            p = per_id.get(x['id']) if isinstance(x, dict) and 'id' in x else prima[i] if i < len(prima) else None
            if p is not None:
                passo(ora, i, p, righe, dove + '/' + str(x.get('id', i) if isinstance(x, dict) else i), cambi, perse)


def passo(cont, k, prima, righe, dove, cambi, perse):
    if isinstance(cont[k], str):
        if cont[k] == prima:
            mie = []
            n = riallinea(prima, righe, mie)
            if n != prima:
                cambi.append((dove, prima, n))
                cont[k] = n
            perse.extend('%s: %s' % (dove, p) for p in mie)
    else:
        visita(cont[k], prima, righe, dove, cambi, perse)


# --- il controllo (lo lancia controlla_virtu.py) -----------------------------------------------------------------------
U6_USECODE = os.path.join(RADICE, 'scummvm-it', 'engines', 'ultima', 'nuvie', 'usecode', 'u6_usecode.cpp')
NOME_FUNZIONE = re.compile(r'\b(?:use|look|enter|pass|red|amulet|search)_\w+')


def numeri(spec):
    """I numeri di riga interi di «12-15, 20» (gli intervalli per esteso)."""
    out = set()
    for x in re.findall(r'(\d+)(?:-(\d+))?', spec):
        out |= set(range(int(x[0]), int(x[1] or x[0]) + 1))
    return out


def controlla(errore):
    """Le citazioni di catalogo.json e indizi.json: u6_usecode.cpp per nome di funzione (le righe si spostano a ogni
    ritocco del motore), funzioni che esistono; «dialoghi.po:N (A012_Nan)» sta davvero nello script di Nan, e nei
    santuari dice il mantra dell'indizio; «dialoghi.po:N («nome»)» ha quella parola chiave."""
    righe = open(os.path.join(RADICE, 'traduzione', 'dialoghi.po'), encoding='utf-8').read().split('\n')
    contesto, ctx = {}, None
    for i, r in enumerate(righe, 1):
        if r.startswith('msgctxt "'):
            ctx = r[9:-1].split('|')[0]
        contesto[i] = ctx if r else None
    usecode = open(U6_USECODE, encoding='utf-8').read() if os.path.exists(U6_USECODE) else None
    with open(os.path.join(RADICE, 'mappa', 'web', 'dati', 'indizi.json'), encoding='utf-8') as f:
        indizi = json.load(f)
    with open(os.path.join(RADICE, 'mappa', 'web', 'dati', 'catalogo.json'), encoding='utf-8') as f:
        cat = json.load(f)
    voci = [('indizi ' + k, v['fonte'], ' '.join(v['indizi'])) for k, v in indizi.items()]
    voci += [('catalogo %s/%s' % (q['id'], p['id']), p['fonte'], '') for q in cat['quest'] for p in q['passi']]
    voci += [('catalogo ' + t['id'], t['fonte'], '') for t in cat['traguardi']]
    for dove, fonte, testo in voci:
        if re.search(r'u6_usecode\.cpp:\d', fonte):
            errore('%s: u6_usecode.cpp si cita per nome di funzione, non di riga: %s' % (dove, fonte))
        for m in re.finditer(r'u6_usecode\.cpp \(([^)]*)', fonte):
            for f in NOME_FUNZIONE.findall(m.group(1)) if usecode else []:
                if not re.search(r'\b%s\b' % f, usecode):
                    errore('%s: in u6_usecode.cpp non c\'e\' %s' % (dove, f))
        for m in re.finditer(r'dialoghi\.po:(' + RIGHE + r') \((\w+_\w+)\)', fonte):
            for n in numeri(m.group(1)):
                if n > len(righe) or contesto[n] != m.group(2):
                    errore('%s: dialoghi.po:%d non e\' di %s (e\' di %s)' % (dove, n, m.group(2), contesto.get(n)))
                mantra = re.findall(r'(?:scrivete|mantra[^«]{0,40}) «(\w+)»', testo)
                if dove.startswith('indizi santuari/') and mantra and not any(re.search(r'\b%s\b' % x, righe[n - 1], re.I)
                                                                             for x in mantra):
                    errore('%s: dialoghi.po:%d non dice il mantra %s' % (dove, n, '/'.join(mantra)))
        for m in re.finditer(r'dialoghi\.po:(' + RIGHE + r') \(((?:«[^»]+»(?:, )?)+)\)', fonte):
            radici = []             # le radici delle parole chiave: msgstr, o msgid se la traduzione e' vuota
            for n in numeri(m.group(1)):
                for r in (righe[n - 1], righe[n - 2]) if 1 < n <= len(righe) else ():
                    radici += [semplice(x) for x in r.split('"')[1].split(',')] if r.count('"') == 2 else []
            for k in re.findall(r'«([^»]+)»', m.group(2)):
                if not any(x and semplice(k).startswith(x) for x in radici):
                    errore('%s: la parola «%s» non e\' a dialoghi.po:%s' % (dove, k, m.group(1)))


def semplice(t):
    """Minuscolo, senza accenti ne' segni: «Sin'Vraal» -> sinvraal, «papà» -> papa."""
    return re.sub(r'[^a-z]', '', unicodedata.normalize('NFD', t.lower()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--scrivi', action='store_true')
    ap.add_argument('--da', default='HEAD', metavar='REV')
    a = ap.parse_args()
    righe, tutti, perse = Righe(a.da), 0, []
    for schema in DATI:
        for p in sorted(glob.glob(os.path.join(RADICE, schema))):
            rel = os.path.relpath(p, RADICE)
            prima = alla_revisione(a.da, rel)
            if rel in GENERATI or prima is None:
                continue
            testo = open(p, encoding='utf-8').read()
            dati, vecchi, cambi = json.loads(testo), json.loads(prima.decode('utf-8')), []
            visita(dati, vecchi, righe, os.path.basename(p), cambi, perse)
            if not cambi:
                continue
            tutti += len(cambi)
            for dove, v, n in cambi:
                print('%s\n  - %s\n  + %s' % (dove, v, n))
            if a.scrivi:
                for rientro in (1, 2, None):
                    for capo in ('', '\n'):
                        if json.dumps(json.loads(testo), ensure_ascii=False, indent=rientro) + capo == testo:
                            with open(p, 'w', encoding='utf-8') as f:
                                f.write(json.dumps(dati, ensure_ascii=False, indent=rientro) + capo)
                            break
                    else:
                        continue
                    break
                else:
                    sys.exit('%s: formato del JSON non riproducibile, non scritto' % rel)
    for p in perse:
        print('riga che non c\'e\' piu\' (da rivedere a mano): ' + p)
    print('%d citazioni %s, %d da rivedere' % (tutti, 'riallineate' if a.scrivi else 'da riallineare', len(perse)))
    return 1 if (tutti and not a.scrivi) or perse else 0


if __name__ == '__main__':
    sys.exit(main())
