#!/usr/bin/env python3
"""Controlla i capitoli della storia (onda 4): mappa/web/dati/capitoli.json, che il cronista valuta (mappa/storia.py) e il
Diario del sito racconta (web/inc/api_diario.php).

  - ogni epigrafe e' un testo del gioco, parola per parola (senza le @ delle parole chiave), alla riga del catalogo che la
    'fonte' dice: con --scrivi i numeri di riga cambiati si riallineano, le parole mai;
  - le condizioni ('chiude' e i 'se' delle strade) sono quelle che il cronista sa valutare (difetto_condizione()), nominano
    passi e missioni del catalogo, e non chiedono cio' che il cronista raccoglie solo dal catalogo ('posseduti',
    'punti'): un capitolo chiude con passi e missioni che le hanno gia';
  - ogni scelta fra strade: id unici nel capitolo, una strada senza 'se' solo in fondo (dopo di lei niente sarebbe vero), e un
    solo momento da guardare ('quando': un passo del catalogo, 'sempre', o niente: la chiusura del capitolo);
  - il traguardo di ogni capitolo esiste e il traguardo «La storia intera» chiede tutti i capitoli;
  - i testi danno del «voi», e titoli e 'da_fare' ci sono.

Esce con 1 se qualcosa non torna. Uso: controlla_capitoli.py [--scrivi]"""
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
MAPPA = os.path.dirname(QUI)
RADICE = os.path.dirname(MAPPA)
DATI = os.path.join(MAPPA, 'web', 'dati')
FILE = os.path.join(DATI, 'capitoli.json')
sys.dont_write_bytecode = True
sys.path.insert(0, MAPPA)
import cronista  # noqa: E402
import storia    # noqa: E402

FONTE = re.compile(r'^(traduzione/[a-z_]+\.po):(\d+)( \(.+\))$')
TU = re.compile(r"\b(tu|ti|tuo|tua|tuoi|tue|te|sei|hai|puoi|devi|vai)\b", re.I)
RACCOLTE = {'posseduti', 'punti'}
errori = []


def errore(messaggio):
    errori.append(messaggio)


def dati(nome):
    with open(os.path.join(DATI, nome), encoding='utf-8') as f:
        return json.load(f)


def voci_po(percorso):
    """[(riga del msgstr, testo tradotto senza @)] di un catalogo."""
    fuori, riga, pezzi = [], None, []

    def chiudi():
        if riga is not None:
            fuori.append((riga, ''.join(pezzi).replace('@', '')))

    with open(percorso, encoding='utf-8') as f:
        for n, r in enumerate(f, 1):
            r = r.rstrip('\n')
            if r.startswith('msgstr '):
                chiudi()
                riga, pezzi = n, [json.loads(r[7:])]
            elif r.startswith('"') and riga is not None:
                pezzi.append(json.loads(r))
            else:
                chiudi()
                riga, pezzi = None, []
    chiudi()
    return fuori


def liscio(t):
    return re.sub(r'\s+', ' ', t).strip()


def controlla_epigrafi(capitoli):
    """Restituisce le correzioni {fonte vecchia: fonte nuova} delle sole righe spostate."""
    lette, nuove = {}, {}
    for c in capitoli:
        e = c.get('epigrafe')
        m = FONTE.match(e.get('fonte') or '') if isinstance(e, dict) else None
        if not m or not e.get('testo') or not e.get('chi'):
            errore('%s: epigrafe senza testo, chi o fonte «file.po:riga (chi)»' % c['id'])
            continue
        percorso = os.path.join(RADICE, m.group(1))
        if not os.path.isfile(percorso):
            errore('%s: manca %s' % (c['id'], m.group(1)))
            continue
        if percorso not in lette:
            lette[percorso] = voci_po(percorso)
        voci = lette[percorso]
        righe = [n for n, t in voci if liscio(e['testo']) in liscio(t)]
        if int(m.group(2)) in righe:
            continue
        if not righe:
            errore('%s: l\'epigrafe non e\' in %s, parola per parola: «%s»' % (c['id'], m.group(1), e['testo']))
            continue
        giusta = min(righe, key=lambda n: abs(n - int(m.group(2))))
        nuove[e['fonte']] = '%s:%d%s' % (m.group(1), giusta, m.group(3))
    return nuove


def controlla_condizione(dove, cond, passi, missioni):
    guasto = cronista.difetto_condizione(cond)
    if guasto:
        errore('%s: %s' % (dove, guasto))
        return
    for n in storia.nodi(cond):
        if n.get('tipo') in RACCOLTE:
            errore('%s: una condizione «%s» il cronista la raccoglie solo dal catalogo' % (dove, n['tipo']))
        if n.get('tipo') == 'passo' and n.get('id') not in passi:
            errore('%s: il passo %s non e\' nel catalogo' % (dove, n.get('id')))
        if n.get('tipo') == 'missione' and n.get('id') not in missioni:
            errore('%s: la missione %s non e\' nel catalogo' % (dove, n.get('id')))


def main():
    scrivi = '--scrivi' in sys.argv[1:]
    if [a for a in sys.argv[1:] if a != '--scrivi']:
        print(__doc__.split('\n\n')[-1], file=sys.stderr)
        return 2
    capitoli = dati('capitoli.json')['capitoli']
    catalogo = dati('catalogo.json')
    missioni = {q['id'] for q in catalogo['quest']}
    passi = {'%s/%s' % (q['id'], p['id']) for q in catalogo['quest'] for p in q['passi']}
    traguardi = {t['id']: t for t in catalogo['traguardi'] + dati('traguardi_generali.json') + dati('traguardi_nuovi.json')}
    letti = storia.leggi_capitoli(FILE, cronista.difetto_condizione)
    if [c['id'] for c in letti] != [c.get('id') for c in capitoli]:
        errore('il cronista non legge tutti i capitoli: %s' % [c['id'] for c in letti])
    strade = 0
    for c in capitoli:
        cid = c.get('id')
        controlla_condizione('%s: chiude' % cid, c.get('chiude'), passi, missioni)
        testi, ids = [c.get('titolo'), c.get('da_fare')], []
        for pezzo in c.get('racconto') or [None]:
            if isinstance(pezzo, str):
                testi.append(pezzo)
                continue
            if not isinstance(pezzo, list) or not pezzo:
                errore('%s: un pezzo del racconto non e\' ne\' testo ne\' scelta' % cid)
                continue
            for i, v in enumerate(pezzo):
                strade += 1
                if v.get('quando') is not None and v['quando'] != storia.SEMPRE and v['quando'] not in passi:
                    errore('%s, strada %s: \'quando\' vuole un passo o «%s»: %r' % (cid, v.get('id'), storia.SEMPRE, v['quando']))
                if v.get('quando') != pezzo[0].get('quando'):
                    errore('%s, strada %s: guarda un momento diverso dalle altre della sua scelta' % (cid, v.get('id')))
                ids.append(v.get('id'))
                testi.append(v.get('testo'))
                if v.get('se') is not None:
                    controlla_condizione('%s, strada %s' % (cid, v.get('id')), v['se'], passi, missioni)
                elif i < len(pezzo) - 1:
                    errore('%s: la strada %s senza «se» non e\' l\'ultima della sua scelta' % (cid, v.get('id')))
        if len(ids) != len(set(ids)):
            errore('%s: due strade con lo stesso id' % cid)
        for t in testi:
            if not isinstance(t, str) or not t.strip():
                errore('%s: un testo manca' % cid)
            elif TU.search(t):
                errore('%s: da\' del «tu»: «%s»' % (cid, t))
        if c.get('traguardo') not in traguardi:
            errore('%s: il traguardo %s non esiste' % (cid, c.get('traguardo')))
    intera = traguardi.get('storia_intera', {}).get('condizione')
    if intera != {'tipo': 'capitoli', 'min': len(capitoli)}:
        errore('storia_intera non chiede tutti e %d i capitoli: %r' % (len(capitoli), intera))
    nuove = controlla_epigrafi(capitoli)
    if nuove and scrivi:
        with open(FILE, encoding='utf-8') as f:
            testo = f.read()
        for a, b in nuove.items():
            testo = testo.replace(json.dumps(a, ensure_ascii=False), json.dumps(b, ensure_ascii=False))
        with open(FILE, 'w', encoding='utf-8') as f:
            f.write(testo)
        print('riallineate %d citazioni' % len(nuove))
    elif nuove:
        for a, b in nuove.items():
            errore('citazione spostata: %s -> %s (--scrivi la riallinea)' % (a, b))
    for e in errori:
        print('NO  ' + e)
    print('%d capitoli, %d strade, %d epigrafi alla lettera: %s' % (len(capitoli), strade, len(capitoli),
                                                                   '%d errori' % len(errori) if errori else 'tutto torna'))
    return 1 if errori else 0


if __name__ == '__main__':
    sys.exit(main())
