#!/usr/bin/env python3
"""Correzione F6.7 del cronista (14/10/2026): tutte le imprese cantabili del sito (come le enumera
f67/col-cronista-dos/modelli_reali.py) composte da CantoBivacco.strofa(), quella che scrive il file: ogni impresa da sola,
e ogni coppia di tipi diversi (fino a 6 imprese per tipo: i nomi piu' lunghi, i piu' corti e qualcuno in mezzo), in
tutti e due gli ordini e con modelli recenti diversi. Controlla sulle righe del file e sui versi della Cronaca:
  - righe di al piu' 17 caratteri, al piu' 8 righe (o la strofa scartata da componi());
  - il trattino solo fra due sillabe (taglio_in_sillaba()) con lettere da una parte e dall'altra;
  - la maiuscola dopo un verso che chiude la frase («.», «!», «?»);
  - nella quartina il secondo e il quarto verso non finiscono con la stessa parola;
  - niente È.
uso: strofe_tutte.py [--cronista FILE] SCRATCH"""
import argparse
import importlib.util
import itertools
import os
import shutil
import sys
import tempfile
import types

QUI = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(QUI, '..', '..', 'f61', 'cronista', 'banco_cronista.py')
MAPPA = '/data/claude/ultima6/mappa'
ap = argparse.ArgumentParser()
ap.add_argument('--cronista', default=os.path.join(MAPPA, 'cronista.py'))
ap.add_argument('scratch')
a = ap.parse_args()
spec = importlib.util.spec_from_file_location('banco_cronista', BANCO)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
sys.path.append(MAPPA)
spec = importlib.util.spec_from_file_location('cronista', a.cronista)
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
B.C = C
B.ARGS = types.SimpleNamespace(radice=tempfile.mkdtemp(prefix='strofe_', dir=a.scratch), web=os.path.join(MAPPA, 'web'),
                               sovrapposti=[], togli=[], cronista=a.cronista)
sito = B.Sito('enum')
c = sito.cronista()
cb = c.canto
imprese = []


def agg(desc, imp):
    if imp:
        imprese.append((desc, imp))


for q in c.catalogo.get('quest', []):
    for pa in q.get('passi') or []:
        agg('quest %s/%s' % (q['id'], pa['id']), cb.impresa('quest', 'x', '%s/%s' % (q['id'], pa['id']), 0, 0, 0, 4))
for tid in cb.traguardi():
    agg('traguardo %s' % tid, cb.impresa('traguardo', 'x', tid, 0, 0, 0, 4))
for o in C.OGGETTI_CANTO:
    agg('oggetto %d' % o, cb.impresa('oggetto', 'x', str(o), 0, 0, 0, 4))
for en in c.per_en:
    agg('luogo %s' % en, cb.impresa('luogo', 'Arrivi per la prima volta x', en, 0, 0, 0, 4))
for r in c.reazioni:
    agg('reazione %s' % r['id'], cb.impresa('reazione', 'x', r['id'], 0, 0, 0, 4))
for n in range(1, 200):
    nome = c.nome_png(n)
    if not nome or nome.startswith('#'):
        continue
    agg('compagnia %d' % n, cb.impresa('compagnia', '%s si unisce alla compagnia.' % nome, str(n), 0, 0, 0, 4))
    agg('incontro %d' % n, cb.impresa('incontro', 'Conosci %s.' % nome, str(n), 0, 0, 0, 4))
    agg('crescita %d' % n, cb.impresa('livello_personaggio', '%s sale al livello 8.' % nome, str(n), 0, 0, 0, 4))
for v in list(C.VEICOLI.values()) + ['su un mezzo']:
    agg('veicolo %s' % v, cb.impresa('veicolo', 'Sali %s.' % v, None, 0, 0, 0, 4))
for f in C.FASCE:
    agg('karma %s' % f, cb.impresa('karma', 'Il tuo karma sale: %s.' % f, None, 0, 0, 0, 4))
for z in range(1, 6):
    agg('discesa %d' % z, cb.impresa('livello', 'Scendi x.', None, 10 * z, 10, z, 4))
agg('portale', cb.impresa('viaggio', 'x', None, 10, 10, 0, 4))
agg('gargoyle', cb.impresa('gargoyle', 'x', None, 0, 0, 0, 4))
agg('finale', cb.impresa('finale', 'x', None, 0, 0, 0, 4))
for sp, b in cb.specie().items():
    if sp in C.SPECIE_TACIUTE or b.get('persona') or b.get('allineamento') not in ('malvagio', 'caotico'):
        continue
    nome, plurale = b['nome'], b.get('nome_plurale') or b['nome']
    for n in (1, 2, 17):
        if nome == plurale and nome.endswith('i'):
            nemici, cadono = 'un nugolo di ' + plurale, 'Cade'
        elif n == 1:
            nemici, cadono = C.articolo_indeterminativo(nome, nome in C.SPECIE_FEMMINILI) + nome, 'Cade'
        else:
            nemici, cadono = C.numero_it(n) + ' ' + plurale, 'Cadono'
        imprese.append(('battaglia %s x%d' % (nome, n), {'tipo': 'battaglia', 'chiave': 'battaglia:%d:%d' % (sp, n),
                        'prio': 45, 'posti': {'nemici': nemici, 'cadono': cadono}, 'soggetti': []}))
print('imprese cantabili: %d' % len(imprese))
problemi = {}


def nota(tipo, testo):
    problemi.setdefault(tipo, []).append(testo)


def controlla(desc, s):
    v, r = s['versi'], s['righe']
    for x, y in zip(v, v[1:]):
        if x.rstrip()[-1:] in '.!?' and y[:1].islower():
            nota('minuscola dopo il punto', '%s: «%s / %s»' % (desc, x, y))
    if len(v) == 4 and C.ultima_parola(v[1]) == C.ultima_parola(v[3]):
        nota('quartina con la stessa parola in rima', '%s: %r' % (desc, v))
    if any('È' in x for x in v):
        nota('È maiuscola', '%s: %r' % (desc, v))
    if any(len(x) > 17 for x in r):
        nota('riga oltre 17', '%s: %r' % (desc, r))
    for i, x in enumerate(r):
        if x.endswith('-'):
            dopo = r[i + 1] if i + 1 < len(r) else ''
            parola = x.split()[-1][:-1] + (dopo.split()[0] if dopo else '')
            ts = getattr(C, 'taglio_in_sillaba', None)      # il cronista di prima non l'ha
            if not (ts and x[-2:-1].isalpha() and dopo[:1].isalpha()
                    and ts(parola, len(x.split()[-1])) == len(x.split()[-1]) - 1):
                nota('trattino fuori sillaba', '%s: %r' % (desc, r))
            else:
                nota('(spezzate in sillaba)', '%s: %r' % (desc, r[i:i + 2]))


recenti = [{'modelli': []}, {'modelli': [m[0] for l in C.MODELLI_CANTO.values() for m in l][::2]}]
for desc, imp in imprese:
    for m0 in recenti:
        s = cb.strofa(1, [dict(imp, gm=1, ordine=1)], m0)
        if len(s['righe']) > C.MAX_RIGHE_CANTO:
            nota('impresa sola oltre 8 righe', '%s: %d' % (desc, len(s['righe'])))
        controlla(desc, s)
per_tipo = {}
for desc, imp in imprese:
    per_tipo.setdefault(imp['tipo'], []).append((max(len(cb.riempi(v1, imp)) for _, v1, _, _ in C.MODELLI_CANTO[imp['tipo']]),
                                                desc, imp))
campioni = {}
for t, l in per_tipo.items():
    l.sort(key=lambda x: (x[0], x[1]))
    idx = sorted(set([0, len(l) // 3, len(l) // 2, 2 * len(l) // 3, len(l) - 2, len(l) - 1]) & set(range(len(l))))
    campioni[t] = [l[i] for i in idx]
coppie = cadute = 0
for t1, t2 in itertools.permutations(campioni, 2):
    for (_, d1, i1), (_, d2, i2) in itertools.product(campioni[t1], campioni[t2]):
        for m0 in recenti:
            s = cb.strofa(1, [dict(i1, gm=1, ordine=1), dict(i2, gm=2, ordine=2)], m0)
            coppie += 1
            if len(s['righe']) > C.MAX_RIGHE_CANTO:
                cadute += 1
                continue
            controlla('%s + %s' % (d1, d2), s)
print('strofe di due imprese composte: %d (oltre 8 righe, che componi() scarta per l\'impresa piu\' importante: %d)'
      % (coppie, cadute))
for tipo in sorted(problemi):
    lista = problemi[tipo]
    distinti = list(dict.fromkeys(lista))
    print('\n%s: %d (%d distinti)' % (tipo, len(lista), len(distinti)))
    for x in distinti[:12]:
        print('   ', x)
c.db.close()
shutil.rmtree(B.ARGS.radice, ignore_errors=True)
sys.exit(1 if set(problemi) - {'(spezzate in sillaba)'} else 0)
