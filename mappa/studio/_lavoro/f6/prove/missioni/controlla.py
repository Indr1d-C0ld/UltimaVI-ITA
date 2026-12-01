import sys, os, glob
sys.path.insert(0, '/data/claude/ultima6/tools')
import u6conv
for f in sorted(glob.glob(sys.argv[1] + '/*.u6s')):
    txt = open(f, encoding='latin-1').read()
    sc = u6conv.from_listing(txt)
    b = u6conv.assemble(sc)
    ok = u6conv.structure(u6conv.parse(b)) == u6conv.structure(sc)
    # IF annidati: un IF aperto prima che il precedente sia chiuso da ENDIF o da JUMP (che chiude tutto)
    depth, nested, ln_n = 0, [], 0
    for ln, line in enumerate(txt.split('\n'), 1):
        w = line.split()
        if not w: continue
        if w[0] == 'IF':
            if depth: nested.append(ln)
            depth += 1
        elif w[0] == 'ENDIF':
            depth = max(0, depth - 1)
        elif w[0] == 'JUMP' or w[0] == 'BYE':
            pass
        if w[0].endswith(':') and depth: nested.append(('etichetta dentro IF', ln))
    print(os.path.basename(f), 'rilettura uguale' if ok else 'DIVERSA', 'byte(en)=%d' % len(b), 'IF annidati:', nested or 'nessuno')
