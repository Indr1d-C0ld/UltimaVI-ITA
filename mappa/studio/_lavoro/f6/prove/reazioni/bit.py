"""Quali bit usa oggi ciascun PNG: listati src/ e mod/, catalogo, traguardi, indizi, album."""
import glob, re, json, collections, os
usati = collections.defaultdict(lambda: collections.defaultdict(set))
def add(n, b, dove):
    usati[n][b].add(dove)
mods = {os.path.basename(p): p for p in glob.glob('/data/claude/ultima6/mod/converse/*.u6s')}
for p in sorted(glob.glob('/data/claude/ultima6/src/converse/*.u6s')) + sorted(mods.values()):
    t = open(p, encoding='latin-1').read()
    m = re.search(r'SIDENT (\d+) ', t); me = int(m.group(1))
    tag = ('mod/' if '/mod/' in p else 'src/') + os.path.basename(p)[:4]
    for ln, l in enumerate(t.split('\n'), 1):
        for mm in re.finditer(r'd3:(\d+) (?:d3:)?(\d+) FLAG', l):
            n, b = int(mm.group(1)), int(mm.group(2)); add(me if n == 235 else n, b, '%s:%d' % (tag, ln))
        mm = re.match(r'\s*(SETF|CLEARF) d3:(\d+) EVAL (?:d3:)?(\d+) EVAL', l)
        if mm:
            n, b = int(mm.group(2)), int(mm.group(3)); add(me if n == 235 else n, b, '%s:%d' % (tag, ln))
def walk(x, dove):
    if isinstance(x, dict):
        if x.get('tipo') == 'flag' and 'npc' in x:
            add(x['npc'], x['bit'], dove)
        for v in x.values(): walk(v, dove)
    elif isinstance(x, list):
        for v in x: walk(v, dove)
D = '/data/claude/ultima6/mappa/web/dati/'
for f in ('catalogo.json', 'traguardi_nuovi.json', 'traguardi_generali.json', 'indizi.json'):
    walk(json.load(open(D + f)), f)
alb = json.load(open(D + 'album.json'))
def walk2(x):
    if isinstance(x, dict):
        if 'id' in x and 'bit' in x and isinstance(x['bit'], list):
            for b in x['bit']: add(x['id'], b, 'album.json')
        for v in x.values(): walk2(v)
    elif isinstance(x, list):
        for v in x: walk2(v)
walk2(alb)
proposti = {5: [1, 2, 3], 7: [1, 2, 3], 6: [1], 33: [1], 15: [6], 25: [1], 44: [1], 59: [2], 60: [2], 66: [1], 94: [1],
            89: [1, 2], 85: [1], 83: [1], 86: [1], 82: [1], 84: [1], 2: [1, 2], 4: [1, 2], 3: [1, 2], 10: [1, 2],
            39: [1], 124: [1]}
for n, bs in sorted(proposti.items()):
    oggi = {b: sorted(v)[:4] for b, v in sorted(usati[n].items())}
    conf = [b for b in bs if b in usati[n]]
    print(n, 'usati:', {b: len(v) for b, v in oggi.items()}, 'proposti', bs, 'CONFLITTO' if conf else 'liberi', conf, [oggi[b] for b in conf])
