import json, collections, sys
d = json.load(open('proto.json'))
B = [b for b in d['botteghe'] if b['png'] != 4]   # Iolo non e' una bottega
def stato(v):
    if v['tipo'] == 'scambio_oro':
        return 'scarto'
    if v['tipo'] == 'gratis':
        return 'nota'          # servizio gratuito: si scrive come nota della voce a pagamento
    if v['nota']:
        return 'mano'
    if v['tipo'] in ('consulto', 'paga') or v.get('offerta'):
        return 'descrizione'   # prezzo giusto, manca la riga che dice che cosa si paga
    if 'prezzo' in v or v.get('prezzi'):
        return 'auto'
    return 'mano'
c = collections.Counter()
per_png = collections.Counter()
tipi = collections.defaultdict(collections.Counter)
for b in B:
    st = [stato(v) for v in b['voci']]
    for s, v in zip(st, b['voci']):
        c[s] += 1
        tipi[v['tipo']][s] += 1
    if not b['voci']:
        per_png['vuoto'] += 1
    elif all(s == 'auto' or s == 'nota' for s in st):
        per_png['intero'] += 1
    elif all(s in ('auto', 'nota', 'descrizione') for s in st):
        per_png['solo descrizioni'] += 1
    else:
        per_png['da correggere'] += 1
print('botteghe', len(B), 'voci', sum(c.values()), dict(c))
print('per png', dict(per_png))
for t, cc in sorted(tipi.items()): print('  ', t, dict(cc))
inc = sum(1 for b in B for v in b['voci'] if v['merce'] and v['merce'][0][0] == 58)
print('incantesimi', inc, 'oggetti diversi in vendita', len(set(tuple(v['merce'][0]) if v['merce'][0][0]==58 else v['merce'][0][0] for b in B for v in b['voci'] if v['tipo']=='vende' and v['merce'])))
if '-v' in sys.argv:
    for b in B:
        for v in b['voci']:
            if stato(v) in ('mano', 'scarto'):
                print(b['nome'], v['tipo'], v['nomi'], v['nomi_porta'], v['servizi'], v.get('prezzo'), v['nota'], v['righe'][:4])
