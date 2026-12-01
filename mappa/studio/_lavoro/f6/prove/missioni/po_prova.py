import sys, os, re, glob
sys.path.insert(0, '/data/claude/ultima6/tools')
import u6conv, u6po, u6it
S = os.path.dirname(os.path.abspath(__file__))
md = open('/data/claude/ultima6/mappa/studio/_lavoro/f6/missioni.md', encoding='utf-8').read()
app = md[md.index('## Appendice B'):md.index('## Appendice C')]
pairs, kw = {}, {}
cur = None
lines = app.split('\n')
i = 0
def unq(s): return s.replace('\\n', '\n')
while i < len(lines):
    l = lines[i]
    if l.startswith('#### '): cur = l[5:].strip()
    m = re.match(r'\[parole\] (\S+)\s+->\s+(\S+)', l)
    if m: kw[(cur, m.group(1))] = m.group(2)
    if l.startswith('EN ') and i + 1 < len(lines) and lines[i+1].startswith('IT '):
        pairs[(cur, unq(l[3:]))] = unq(lines[i+1][3:])
        i += 1
    i += 1
# righe ritoccate in questa revisione (8/10/2026)
extra = {
 ('A015_Anya', '\n\n"And I\'ve baked thee a cake."'): '\n\n"E vi ho preparato una torta."',
 ('A015_Anya', ' "But thou canst carry no more! Come back for it when thy pack is lighter."'): ' "Ma non riuscireste a portarla! Tornate a prenderla quando lo zaino sarà meno pieno."',
}
extra_kw = {}
if os.path.exists(os.path.join(S, 'extra.py')):
    exec(open(os.path.join(S, 'extra.py'), encoding='utf-8').read())
pairs.update(extra); kw.update(extra_kw)
po_path = os.path.join(S, 'prj', 'traduzione', 'dialoghi.po')
orig = u6po.read('/data/claude/ultima6/traduzione/dialoghi.po')
ents = dict(orig)
nuove, mancano = [], []
for f in sorted(glob.glob(os.path.join(S, 'bozze', '*.u6s'))):
    sid = os.path.basename(f)[:-4]
    sc = u6conv.from_listing(open(f, encoding='latin-1').read())
    for ctxt, data, com in u6it.converse_units(sid, sc):
        msgid = u6it.dec(data)
        if (ctxt, msgid) in ents: continue
        if ctxt.endswith('|parole'):
            tr = kw.get((sid, msgid))
        else:
            tr = pairs.get((sid, msgid))
        e = u6po.Entry(ctxt, msgid, comments=[com] if com else [])
        if tr is None:
            if msgid.strip() == '' : tr = ''
            else: mancano.append((ctxt, msgid))
        e.msgstr = tr or ''
        ents[(ctxt, msgid)] = e
        nuove.append(e)
u6po.write(po_path, list(ents.values()), 'CONVERSE.A CONVERSE.B')
print('voci nuove:', len(nuove), ' senza traduzione:', len(mancano))
for m in mancano: print('  MANCA', m)
import json
json.dump([[e.ctxt, e.msgid, e.msgstr] for e in nuove], open(os.path.join(S, 'voci_nuove.json'), 'w'), ensure_ascii=False, indent=0)
