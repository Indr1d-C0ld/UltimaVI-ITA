import sys
sys.path.insert(0, '/data/claude/ultima6/tools')
def leggi(p):
    # parser minimo: msgctxt/msgid/msgstr
    voci = {}
    cur = {}
    key = None
    def chiudi():
        if 'msgid' in cur:
            voci[(cur.get('msgctxt'), cur['msgid'])] = cur.get('msgstr', '')
    import ast
    for riga in open(p, encoding='utf-8'):
        r = riga.rstrip('\n')
        if not r.strip():
            chiudi(); cur.clear(); key = None; continue
        if r.startswith('#'):
            continue
        for k in ('msgctxt', 'msgid', 'msgstr'):
            if r.startswith(k + ' '):
                if k == 'msgctxt' or (k == 'msgid' and 'msgid' in cur):
                    pass
                key = k
                cur[k] = ast.literal_eval(r[len(k) + 1:])
                break
        else:
            if r.startswith('"'):
                cur[key] += ast.literal_eval(r)
    chiudi()
    return voci
a = leggi(sys.argv[1]); b = leggi(sys.argv[2])
nuove = [k for k in b if k not in a]
tolte = [k for k in a if k not in b]
cambiate = [k for k in b if k in a and a[k] != b[k]]
print('voci', len(a), '->', len(b), 'nuove', len(nuove), 'tolte', len(tolte), 'msgstr cambiati', len(cambiate))
if len(sys.argv) > 3:
    for k in nuove: print('N', k[0], repr(k[1])[:100], '=>', repr(b[k])[:100])
    for k in tolte: print('T', k[0], repr(k[1])[:100])
    for k in cambiate: print('C', k[0], repr(k[1])[:80], repr(a[k])[:60], '=>', repr(b[k])[:80])
