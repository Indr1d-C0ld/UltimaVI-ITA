"""Che cosa cambierebbe genera_manuale.py in web/dati/manuale.json e incantesimi.json, senza scrivere nulla."""
import json, os, sys
sys.path.insert(0, '/data/claude/ultima6/mappa/strumenti')
import genera_manuale as G
uso, c1, c2 = G.carica('manuale_uso.json'), G.carica('compendio_1.json'), G.carica('compendio_2.json')
pagine = []
for p in sorted(c1['pagine'] + c2['pagine'], key=lambda p: p['pagina']):
    nome = 'p-%02d.jpg' % p['pagina']
    pagine.append({'pagina': p['pagina'], 'pagine_libretto': p.get('pagine_libretto'),
                   'sezioni': p['sezioni'], 'illustrazioni': p.get('illustrazioni', ''), 'immagine': 'manuale/' + nome})
nuovo = {'uso': {'titolo': "Manuale d'uso", 'sezioni': uso['pagine'][0]['sezioni']},
         'compendio': {'titolo': 'Il Compendio', 'pagine': pagine},
         'quiz': G.quiz(open(os.path.join(G.MAN, 'quiz_compendio.md'), encoding='utf-8').read()),
         'motori': G.motori(c1, c2)}
vecchio = json.load(open(os.path.join(G.WEB, 'dati', 'manuale.json'), encoding='utf-8'))
for k in sorted(set(nuovo) | set(vecchio)):
    print(k, 'uguale' if nuovo.get(k) == vecchio.get(k) else 'DIVERSO')
ric = {'incantesimi': sorted(c2['incantesimi'], key=lambda s: (s['cerchio'], s['nome'])),
       'sillabe': G.unici(c1['sillabe'], c2['sillabe'], chiave='sillaba'),
       'reagenti': G.unici(c2['reagenti'], c1['reagenti'], chiave='nome_en'),
       'creature': sorted(G.unici(c2['creature'], c1['creature'], chiave='nome_en'), key=lambda c: c['nome'])}
print('incantesimi.json', 'uguale' if ric == json.load(open(os.path.join(G.WEB, 'dati', 'incantesimi.json'), encoding='utf-8')) else 'DIVERSO')
byte = json.dumps(nuovo, ensure_ascii=False, separators=(',', ':')).encode()
print('manuale.json byte identico:', byte == open(os.path.join(G.WEB, 'dati', 'manuale.json'), 'rb').read())
