"""Build di prova: i dialoghi con le bozze di scratch, in una copia del gioco. Non tocca il progetto."""
import sys, os, shutil
sys.path.insert(0, '/data/claude/ultima6/tools')
import u6it, u6lib, u6conv
S = os.path.dirname(os.path.abspath(__file__))
u6it.MOD = os.path.join(S, 'prj', 'mod')
u6it.TRAD = os.path.join(S, 'prj', 'traduzione')
# le bozze entrano come listati modificati
for f in os.listdir(os.path.join(S, 'bozze')):
    shutil.copy(os.path.join(S, 'bozze', f), os.path.join(u6it.MOD, 'converse', f))
charset = u6it.load_charset()
files, warn = u6it.build_all(charset)
print('avvisi:', warn)
dest = sys.argv[1] if len(sys.argv) > 1 else None
def misure(data, label):
    items = u6lib.read(data, 4)
    out = {}
    for k, raw in enumerate(items):
        if raw is None: continue
        s, _ = u6lib.unpack_converse(raw)
        sc = u6conv.parse(s)
        out[sc.npc[0]] = (sc.npc[1], len(s))
    return out
old = {}
for L in 'AB':
    old.update(misure(open('/data/claude/ultima6/build/ul6/CONVERSE.' + L, 'rb').read(), L))
new = {}
for L in 'AB':
    new.update(misure(files['CONVERSE.' + L], L))
for n in (15, 13, 26, 76, 11, 14, 5, 83):
    print('%3d %-12s oggi %5d  bozze %5d' % (n, new[n][0], old[n][1], new[n][1]))
print('piu lungo:', max(new.items(), key=lambda kv: kv[1][1]))
print('CONVERSE.A', os.path.getsize('/data/claude/ultima6/build/ul6/CONVERSE.A'), '->', len(files['CONVERSE.A']))
if dest:
    for L in 'AB':
        open(os.path.join(dest, 'CONVERSE.' + L), 'wb').write(files['CONVERSE.' + L])
    print('scritti in', dest)
