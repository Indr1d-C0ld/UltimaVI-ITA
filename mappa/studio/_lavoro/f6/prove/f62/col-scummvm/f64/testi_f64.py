#!/usr/bin/env python3
"""testi_f64.py [--elenco] CARTELLA_O_JSONL...: le battute NUOVE della F6.4 (TEXT dei 16 listati di mod/converse che
non c'erano prima della F6.4: f6/prima_f64/mod/converse se c'e', altrimenti src/converse), tradotte con
traduzione/dialoghi.po (msgctxt = nome del listato), cercate nelle conversazioni scritte dalla ScummVM (CONV-*.json di
una cartella, o la tabella conversazioni esportata in .jsonl). Per ogni conversazione: quali battute nuove del suo PNG
compaiono (numero di riga del listato), testo uguale al .po a meno di @, *, `, a capo e segnaposto $X.
Con --elenco stampa soltanto le battute nuove per PNG (numero di riga, italiano)."""
import glob
import json
import os
import re
import sys

P = '/data/claude/ultima6'
PRIMA = os.path.join(P, 'mappa/studio/_lavoro/f6/prima_f64/mod/converse')
LISTATI = ['A019_Lazeena', 'B024_Artegal', 'B027_Sasha', 'B073_Goodscrafter', 'B074_Healer', 'B075_Weaponsmith',
           'B076_Foodmaker', 'A047_Heftimus', 'A040_Manrel', 'A041_Penumbra', 'A059_Lenora', 'A060_Boskin',
           'B035_Karina', 'B048_Sylaina', 'B058_de_Hugh', 'B060_Koranada']


def npc_di(nome):
    n = int(nome[1:4])
    return n if nome[0] == 'A' else n + 99


def unesc(s):
    return s.encode('latin-1', 'backslashreplace').decode('unicode_escape') if '\\' in s else s


def testi(percorso):
    out = []
    for i, r in enumerate(open(percorso, encoding='latin-1'), 1):
        m = re.match(r'\s*TEXT "(.*)"\s*$', r)
        if m:
            out.append((i, m.group(1).encode('latin-1').decode('unicode_escape')))
    return out


def leggi_po(percorso):
    voci = {}
    ctx = mid = mstr = None
    stato = None
    for r in open(percorso, encoding='utf-8'):
        r = r.rstrip('\n')
        if r.startswith('msgctxt '):
            if ctx is not None and mid is not None:
                voci[(ctx, mid)] = mstr
            ctx, mid, mstr, stato = json.loads(r[8:]), None, None, 'ctx'
        elif r.startswith('msgid '):
            mid, stato = json.loads(r[6:]), 'id'
        elif r.startswith('msgstr '):
            mstr, stato = json.loads(r[7:]), 'str'
        elif r.startswith('"'):
            v = json.loads(r)
            if stato == 'id':
                mid += v
            elif stato == 'str':
                mstr += v
    if ctx is not None and mid is not None:
        voci[(ctx, mid)] = mstr
    return voci


def norm(t):
    t = t.replace('@', '').replace('*', '').replace('`', '').replace('\t', ' ')
    return ' '.join(t.split())


def regex(t):
    parti = re.split(r'(\$[A-Z0-9])', norm(t))
    return ''.join('.+?' if re.fullmatch(r'\$[A-Z0-9]', p) else re.escape(p) for p in parti)


def nuove():
    po = leggi_po(os.path.join(P, 'traduzione/dialoghi.po'))
    per_png = {}
    for nome in LISTATI:
        prima = os.path.join(PRIMA, nome + '.u6s')
        if not os.path.exists(prima):
            prima = os.path.join(P, 'src/converse', nome + '.u6s')
        vecchi = {t for _, t in testi(prima)}
        for riga, t in testi(os.path.join(P, 'mod/converse', nome + '.u6s')):
            if t in vecchi or not norm(t):
                continue
            it = po.get((nome, t))
            per_png.setdefault(npc_di(nome), []).append((nome, riga, it or t, bool(it)))
    return per_png


def main(argv):
    per_png = nuove()
    if '--elenco' in argv:
        for npc, vv in sorted(per_png.items()):
            for nome, riga, it, tradotta in vv:
                print('%3d %s:%d %s%s' % (npc, nome, riga, '' if tradotta else '[NON TRADOTTA] ', norm(it)))
        return
    conv = []
    for a in argv:
        if os.path.isdir(a):
            for f in sorted(glob.glob(os.path.join(a, 'CONV-*.json'))):
                conv.append((os.path.basename(f), json.load(open(f, encoding='utf-8'))))
        else:
            for i, riga in enumerate(open(a, encoding='utf-8')):
                conv.append(('%s:%d' % (os.path.basename(a), i + 1), json.loads(riga)))
    for nome, c in conv:
        testo = ' '.join(norm(r['testo']) for r in c['righe'] if r['chi'] != 'avatar')
        trovate = ['%s:%d' % (n[1:4], riga) for n, riga, it, _ in per_png.get(c['npc'], [])
                   if re.search(regex(it), testo)]
        print('%s npc %s: %s' % (nome, c['npc'], ' '.join(trovate) or '-'))


if __name__ == '__main__':
    main(sys.argv[1:])
