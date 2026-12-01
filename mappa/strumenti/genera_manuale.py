#!/usr/bin/env python3
"""Manuale e ricettario per il sito: dalle traduzioni in mappa/manuale/ a web/dati/.

  manuale_uso.json, compendio_1.json, compendio_2.json  ->  web/dati/manuale.json
                                                         ->  web/dati/incantesimi.json
  quiz_compendio.md                                      ->  web/dati/manuale.json, "quiz"
  scummvm.json                                           ->  web/dati/manuale.json, "scummvm"
  manuale/scansioni/p-NN.png (200 dpi)                   ->  web/manuale/p-NN.jpg

Le liste strutturate (incantesimi, sillabe, reagenti, creature) vengono unite senza
doppioni; le note di lavoro dei traduttori (`dubbi`) restano fuori dal sito.
Il libro «La ScummVM italiana» (scummvm.json: come si avvia, e che cosa aggiunge e corregge
rispetto al gioco originale) e' scritto a mano, con la fonte di ogni riga in "_fonte": si
copia com'e' (le chiavi che cominciano con _ il sito non le mostra), dopo aver controllato
che ogni riga abbia la fonte e che le ricette tornino col Compendio.
"""
import glob
import json
import os
import re

from PIL import Image

QUI = os.path.dirname(os.path.abspath(__file__))
MAN = os.path.join(QUI, '..', 'manuale')
WEB = os.path.join(QUI, '..', 'web')
LARGHEZZA = 1100      # pixel delle scansioni sul sito


def carica(nome):
    return json.load(open(os.path.join(MAN, nome), encoding='utf-8'))


def unici(*liste, chiave):
    visti, out = set(), []
    for lista in liste:
        for x in lista:
            k = x[chiave]
            if k in visti:
                continue
            visti.add(k)
            out.append(x)
    return out


def quiz(testo_md):
    """Domande del quiz anti-copia, dalla tabella preparata per i traduttori."""
    righe, chi = [], 'Lord British'
    voce = re.compile(r'^- \*\*(.+?)\*\* — (.+?)\s*$\n\s*risposta: `.*?` → italiano accettato: `(.*?)`', re.M)
    for n, parte in enumerate(re.split(r'^## ', testo_md, flags=re.M)):
        if n:                        # "## Mariah (Lycaeum): ..." -> Mariah
            chi = parte.split()[0]
        for m in voce.finditer(parte):
            righe.append({'chi': chi, 'domanda_en': m.group(1).strip('"'), 'domanda': m.group(2).strip('"'),
                          'prefissi': [r for r in m.group(3).split(',') if r]})
    return righe


def scummvm(c1, c2):
    """Il libro sulla ScummVM italiana, scritto a mano: «avvio» sono capoversi; ogni riga della tabella deve dire da
    dove viene (_fonte), e le ricette citate devono essere quelle del Compendio (ScummVM chiede i reagenti scritti
    li')."""
    tabella = carica('scummvm.json')
    if not isinstance(tabella.get('avvio'), list) or not all(isinstance(t, str) and t for t in tabella['avvio']):
        raise SystemExit('scummvm.json: «avvio» deve essere una lista di capoversi')
    incantesimi = {s['nome']: s for s in c2['incantesimi']}
    reagenti = {r['nome'] for r in c1['reagenti'] + c2['reagenti']}
    for r in tabella['righe']:
        manca = [k for k in ('id', 'voce', 'originale', 'scummvm', '_fonte') if not r.get(k)]
        if manca:
            raise SystemExit('scummvm.json, riga %s: manca %s' % (r.get('id', '?'), ', '.join(manca)))
        for s in r.get('incantesimi', []):
            c = incantesimi.get(s['nome'])
            if not c or (c['formula'], c['cerchio']) != (s['formula'], s['cerchio']) \
                    or sorted(c['reagenti']) != sorted(s['scummvm']) or not set(s['originale']) <= reagenti:
                raise SystemExit('scummvm.json, riga %s: la ricetta di %s non torna col Compendio' % (r['id'], s['nome']))
    return tabella


def main():
    uso, c1, c2 = carica('manuale_uso.json'), carica('compendio_1.json'), carica('compendio_2.json')

    os.makedirs(os.path.join(WEB, 'manuale'), exist_ok=True)
    pagine = []
    for p in sorted(c1['pagine'] + c2['pagine'], key=lambda p: p['pagina']):
        nome = 'p-%02d.jpg' % p['pagina']
        sorgente = os.path.join(MAN, 'scansioni', 'p-%02d.png' % p['pagina'])
        destinazione = os.path.join(WEB, 'manuale', nome)
        if not os.path.exists(destinazione) or os.path.getmtime(destinazione) < os.path.getmtime(sorgente):
            img = Image.open(sorgente).convert('RGB')
            img = img.resize((LARGHEZZA, round(img.height * LARGHEZZA / img.width)), Image.LANCZOS)
            img.save(destinazione, quality=80, optimize=True, progressive=True)
        pagine.append({'pagina': p['pagina'], 'pagine_libretto': p.get('pagine_libretto'),
                       'sezioni': p['sezioni'], 'illustrazioni': p.get('illustrazioni', ''), 'immagine': 'manuale/' + nome})

    manuale = {
        'uso': {'titolo': "Manuale d'uso", 'sezioni': uso['pagine'][0]['sezioni']},
        'compendio': {'titolo': 'Il Compendio', 'pagine': pagine},
        'quiz': quiz(open(os.path.join(MAN, 'quiz_compendio.md'), encoding='utf-8').read()),
        'scummvm': scummvm(c1, c2),
    }
    with open(os.path.join(WEB, 'dati', 'manuale.json'), 'w', encoding='utf-8') as f:
        json.dump(manuale, f, ensure_ascii=False, separators=(',', ':'))

    ricettario = {
        'incantesimi': sorted(c2['incantesimi'], key=lambda s: (s['cerchio'], s['nome'])),
        'sillabe': unici(c1['sillabe'], c2['sillabe'], chiave='sillaba'),
        'reagenti': unici(c2['reagenti'], c1['reagenti'], chiave='nome_en'),
        'creature': sorted(unici(c2['creature'], c1['creature'], chiave='nome_en'), key=lambda c: c['nome']),
    }
    with open(os.path.join(WEB, 'dati', 'incantesimi.json'), 'w', encoding='utf-8') as f:
        json.dump(ricettario, f, ensure_ascii=False, separators=(',', ':'))

    peso = sum(os.path.getsize(x) for x in glob.glob(os.path.join(WEB, 'manuale', '*.jpg')))
    print('manuale: %d sezioni d\'uso, %d pagine del Compendio (%.1f MB di scansioni), %d domande del quiz, '
          '%d righe sulla ScummVM italiana'
          % (len(manuale['uso']['sezioni']), len(pagine), peso / 1e6, len(manuale['quiz']), len(manuale['scummvm']['righe'])))
    print('ricettario: %d incantesimi, %d sillabe, %d reagenti, %d creature'
          % tuple(len(ricettario[k]) for k in ('incantesimi', 'sillabe', 'reagenti', 'creature')))


if __name__ == '__main__':
    main()
