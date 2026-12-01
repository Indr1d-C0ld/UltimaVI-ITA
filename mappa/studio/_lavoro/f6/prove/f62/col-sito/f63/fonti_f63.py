#!/usr/bin/env python3
"""Verificatore F6.3 (sito delle reazioni R2 e R3): le fonti di reazioni.json, dei traguardi delle reazioni e le citazioni
di traduzione/dialoghi.po in catalogo.json e indizi.json, rilette sui file veri.
- ogni reazione: l'IF citato (o l'IF di guardia per R01) e' un IF con la guardia del bit, il SETF citato accende quel bit,
  l'ultima riga citata e' un ENDIF, il CLEARF citato del karma spegne quel bit dopo un IF 20 VAR d3:N GE con N = si_rispegne;
- ogni traguardo delle reazioni: ogni SETF citato accende un bit della sua condizione, e ogni bit della condizione ha
  un SETF citato;
- ogni citazione «traduzione/dialoghi.po:N[, M] («parola», ...)»: alla riga N c'e' la parola chiave citata.
Uso: python3 fonti_f63.py   (esce con 1 se una fonte non torna)
"""
import json, re, sys
U6 = '/data/claude/ultima6'
D = U6 + '/mappa/web/dati/'
cat = json.load(open(D + 'catalogo.json', encoding='utf-8'))
ind = json.load(open(D + 'indizi.json', encoding='utf-8'))
RR = json.load(open(D + 'reazioni.json', encoding='utf-8'))['reazioni']
male = []
cache = {}
def righe(fn):
    if fn not in cache:
        cache[fn] = open(U6 + '/' + fn, encoding='latin-1' if fn.endswith('.u6s') else 'utf-8').read().split('\n')
    return cache[fn]
def ok(c, t):
    print(('ok  ' if c else 'NO  ') + t)
    if not c: male.append(t)
for r in RR:
    m = re.match(r'(mod/converse/\S+?\.u6s):(\d+)-(\d+) \(.*?SETF (\d+) a :(\d+)', r['fonte'])
    f, a, b, bit, s = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))
    L = righe(f)
    ok(bit == r['bit'], '%s bit della fonte %d = %d' % (r['id'], bit, r['bit']))
    ok(L[a-1].strip().startswith('IF ') and ('d3:235 d3:%d FLAG' % bit in L[a-1] or r.get('sempre')), '%s %s:%d IF con la guardia: %s' % (r['id'], f, a, L[a-1].strip()[:90]))
    ok(L[s-1].strip() == 'SETF d3:235 EVAL d3:%d EVAL' % bit, '%s %s:%d SETF %d' % (r['id'], f, s, bit))
    ok(L[b-1].strip() == 'ENDIF', '%s %s:%d ENDIF' % (r['id'], f, b))
    if r['tipo'] == 'karma':
        m2 = re.search(r':(\d+)-(\d+) CLEARF (\d+) col karma a (\d+)', r['fonte'])
        i1, i2, cb, k = map(int, m2.groups())
        ok(L[i1-1].strip() == 'IF 20 VAR d3:%d GE EVAL' % r['si_rispegne'] and k == r['si_rispegne'], '%s %s:%d IF karma %d' % (r['id'], f, i1, k))
        ok(L[i2-1].strip() == 'CLEARF d3:235 EVAL d3:%d EVAL' % bit and cb == bit, '%s %s:%d CLEARF %d' % (r['id'], f, i2, cb))
        ok('20 VAR d3:%d LT' % r['soglia'] in L[a-1], '%s %s:%d soglia %d' % (r['id'], f, a, r['soglia']))
PER = {}
for r in RR: PER.setdefault((r['npc'], r['bit']), []).append(r)
for t in cat['traguardi']:
    if t['id'] not in ('sulla_bocca_di_tutti', 'skara_brae_ricorda', 'le_malelingue', 'un_gargoyle_a_corte'): continue
    c = t['condizione']; flag = c.get('di', [c])
    bits = {(x['npc'], x['bit']) for x in flag}
    citati = re.findall(r'(mod/converse/\S+?\.u6s):(\d+) \((R\d\d): SETF (\d+)\)', t['fonte'])
    visti = set()
    for f, n, rid, bit in citati:
        n, bit = int(n), int(bit)
        r = next(x for x in RR if x['id'] == rid)
        ok(righe(f)[n-1].strip() == 'SETF d3:235 EVAL d3:%d EVAL' % bit and (r['npc'], r['bit']) in bits,
           '%s %s %s:%d SETF %d' % (t['id'], rid, f, n, bit))
        visti.add((r['npc'], r['bit']))
    ok(visti == bits, '%s: tutti i bit della condizione citati (%d/%d)' % (t['id'], len(visti), len(bits)))
# citazioni del .po
po = righe('traduzione/dialoghi.po')
def cita(chi, testo):
    for m in re.finditer(r'traduzione/dialoghi\.po:([\d, ]+?)\s*\(([^)]*)\)', testo):
        nums = [int(x) for x in re.findall(r'\d+', m.group(1))]
        parole = re.findall(r'«([^»]+)»', m.group(2))
        for n in nums:
            riga = po[n-1].lower()
            trov = [p for p in parole if p.lower() in riga or p.lower()[:3] in riga]   # le parole chiave: prefissi di 3-4 lettere
            ok(bool(trov) or not parole, '%s dialoghi.po:%d contiene una di %s: %s' % (chi, n, parole, po[n-1][:100]))
for k, v in ind.items():
    if isinstance(v, dict): cita('indizi ' + k, v.get('fonte', ''))
for q in cat['quest']:
    for p in q['passi']: cita('passo %s/%s' % (q['id'], p['id']), p.get('fonte', ''))
for t in cat['traguardi']: cita('traguardo ' + t['id'], t.get('fonte', ''))
print('\n%d fonti che non tornano' % len(male))
sys.exit(1 if male else 0)
