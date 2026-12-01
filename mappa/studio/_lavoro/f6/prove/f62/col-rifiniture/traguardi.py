"""Collaudo delle rifiniture (F6.2): conta traguardi e missioni di una cartella dati (catalogo.json e
traguardi_generali.json) e cerca id o titoli dei 248 di traguardi_nuovi.json uguali ad altri. Non scrive nulla.
    python3 traguardi.py [CARTELLA_DATI ...]   (di serie prima_f62/mappa/web/dati e mappa/web/dati)
Esito del 9/10/2026: F6.1 120+30 = 150 traguardi, 32 missioni (18 principali, 14 secondarie), 167 passi, nessun
doppione; oggi (F6.2 in corso) 123+30 = 153, missioni uguali."""
import collections, json, sys
R = '/data/claude/ultima6'
cartelle = sys.argv[1:] or [R + '/mappa/studio/_lavoro/f6/prima_f62/mappa/web/dati', R + '/mappa/web/dati']
N = json.load(open(R + '/mappa/web/dati/traguardi_nuovi.json'))
N = N.get('traguardi', N) if isinstance(N, dict) else N
for d in cartelle:
    c = json.load(open(d + '/catalogo.json')); g = json.load(open(d + '/traguardi_generali.json'))
    g = g if isinstance(g, list) else g.get('traguardi', [])
    T = c['traguardi'] + g
    ids = {t['id'] for t in T}; tit = {t['titolo'].casefold() for t in T}
    qid = {q['id'] for q in c['quest']}; qt = {q['titolo'].casefold() for q in c['quest']}
    tipi = collections.Counter(q['tipo'] for q in c['quest'])
    print(d)
    print('  traguardi %d (catalogo %d, generali %d), missioni %d %s, passi %d' % (
        len(T), len(c['traguardi']), len(g), len(c['quest']), dict(tipi), sum(len(q['passi']) for q in c['quest'])))
    print('  nuovi %d: id uguali %s, titoli uguali %s, uguali a missioni %s' % (
        len(N), [x['id'] for x in N if x['id'] in ids | qid],
        [x['titolo'] for x in N if x['titolo'].casefold() in tit], [x['titolo'] for x in N if x['titolo'].casefold() in qt]))
