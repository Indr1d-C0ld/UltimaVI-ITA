#!/usr/bin/env python3
"""Collaudo F6.8 (col-sito): le classi della sezione «Botteghe» di COMPONENTI.md (§5 bis) contro il codice vero:
ogni classe nominata deve comparire in un .js delle pagine (dove si genera l'HTML) e, salvo quelle dette «senza regole»,
in un foglio .css; quelle dette senza regole non devono avere regole nei fogli. Dice anche in che foglio sta ognuna."""
import os, re, sys, glob
U6 = '/data/claude/ultima6/mappa'
testo = open(U6 + '/studio/COMPONENTI.md', encoding='utf-8').read()
i = testo.index('### Botteghe: il libro del Manuale')
j = testo.index('\n### ', i + 5)
sez = testo[i:j]
js = {p: open(p, encoding='utf-8').read() for p in glob.glob(U6 + '/web/assets/*.js')}
css = {p: open(p, encoding='utf-8').read() for p in glob.glob(U6 + '/web/assets/css/**/*.css', recursive=True)}
def classi(s):
    out = []
    for cod in re.findall(r'`([^`]+)`', s):
        out += re.findall(r'\.([a-z][a-z0-9-]*)', cod)
    return out
tab, coda = sez.split('Nel libro altre classi', 1)
nominate = sorted(set(classi(tab)))
senza = sorted(set(classi(coda.split('\n\n')[0])))
NON_CLASSI = {'js', 'json', 'py', 'css', 'png', 'php'}
ok = True
for c in nominate:
    if c in NON_CLASSI: continue
    rx = re.compile(r'(?<![\w-])' + re.escape(c) + r'(?![\w-])')
    in_js = sorted(os.path.basename(p) for p, t in js.items() if rx.search(t))
    in_css = sorted(os.path.relpath(p, U6 + '/web/assets/css') for p, t in css.items() if re.search(r'\.' + re.escape(c) + r'(?![\w-])', t))
    st = 'ok' if in_js and in_css else 'NO'
    if st == 'NO': ok = False
    print('%-3s %-26s js=%s css=%s' % (st, c, in_js, in_css))
print('-- dette senza regole:')
for c in senza:
    in_js = sorted(os.path.basename(p) for p, t in js.items() if re.search(r'(?<![\w-])' + re.escape(c) + r'(?![\w-])', t))
    in_css = sorted(os.path.relpath(p, U6 + '/web/assets/css') for p, t in css.items() if re.search(r'\.' + re.escape(c) + r'(?![\w-])', t))
    st = 'ok' if in_js and not in_css else 'NO'
    if st == 'NO': ok = False
    print('%-3s %-26s js=%s css=%s' % (st, c, in_js, in_css))
# le classi che i js delle botteghe generano e che la sezione non nomina
gen = set()
for p in ('manuale.js', 'app.js', 'personaggi.js', 'comune.js'):
    t = js[U6 + '/web/assets/' + p]
    for m in re.finditer(r"class=\"([^\"']+)\"|class=\\'([^']+)|className\s*=\s*'([^']+)'", t):
        for c in (m.group(1) or m.group(2) or m.group(3) or '').split():
            if 'bottega' in c or 'botteghe' in c or 'listino' in c: gen.add(c)
print('-- classi «bottega/listino» nei js non nominate:', sorted(gen - set(nominate) - set(senza)))
print('esito:', 'tutto torna' if ok else 'qualcosa non torna')
