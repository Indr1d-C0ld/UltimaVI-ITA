"""Misura i dialoghi: byte decompressi oggi (build in memoria: mod/ + dialoghi.po), e confronto con build/ul6."""
import os, sys, json
sys.path.insert(0, '/data/claude/ultima6/tools')
import u6it, u6conv, u6lib

def costruisci(over=None, extra_tr=None, solo=None):
    """over: {sid: testo del listato}; extra_tr: {(ctxt,msgid): msgstr}. Restituisce {sid: (byte_it, byte_en)}"""
    charset = u6it.load_charset()
    tr = u6it.load_po('dialoghi.po')
    if extra_tr:
        import u6po
        for (c, m), s in extra_tr.items():
            tr[(c, m)] = u6po.Entry(c, m, s)
    out = {}
    for letter in 'AB':
        items = u6lib.read(u6it.rd('CONVERSE.' + letter), 4)
        for k, raw in enumerate(items):
            if raw is None:
                continue
            s, comp = u6lib.unpack_converse(raw)
            sc = u6conv.parse(s)
            sid = u6it.script_id(letter, k, sc)
            if solo and sid not in solo:
                continue
            modpath = os.path.join(u6it.MOD, 'converse', sid + '.u6s')
            txt = None
            if over and sid in over:
                txt = over[sid]
            elif os.path.exists(modpath):
                txt = open(modpath, encoding='latin-1').read()
            if txt is not None:
                sc = u6conv.from_listing(txt)
                if u6conv.structure(u6conv.parse(u6conv.assemble(sc))) != u6conv.structure(sc):
                    raise SystemExit('%s: non si rilegge uguale' % sid)
            en = len(u6conv.assemble(sc))
            u6it.apply_converse(sid, sc, tr, charset, set())
            b = u6conv.assemble(sc)
            out[sid] = (len(b), en, b, comp)
    return out

if __name__ == '__main__':
    oggi = costruisci()
    # build/ul6
    bu = {}
    for letter in 'AB':
        items = u6lib.read(open('/data/claude/ultima6/build/ul6/CONVERSE.' + letter, 'rb').read(), 4)
        for k, raw in enumerate(items):
            if raw is None: continue
            s, comp = u6lib.unpack_converse(raw)
            sc = u6conv.parse(s)
            bu[u6it.script_id(letter, k, sc).split('_')[0]] = len(s)
    diff = [(sid, v[0], bu.get(sid.split('_')[0])) for sid, v in oggi.items() if v[0] != bu.get(sid.split('_')[0])]
    print('diversi da build/ul6:', diff[:10])
    top = sorted(oggi.items(), key=lambda x: -x[1][0])[:12]
    for sid, v in top:
        print(sid, v[0], 'en', v[1])
    json.dump({sid: [v[0], v[1]] for sid, v in oggi.items()}, open('oggi.json', 'w'), indent=0)
