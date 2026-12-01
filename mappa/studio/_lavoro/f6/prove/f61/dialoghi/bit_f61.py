#!/usr/bin/env python3
"""F6.1: ogni lettura e scrittura dei bit di dialogo dei sei PNG di Matt e delle rune.

Cerca FLAG, SETF e CLEARF (con d3:235 risolto nel SIDENT del listato) in tutti i listati di
src/converse e mod/converse; le condizioni "flag" dei JSON del sito (catalogo, traguardi nuovi e
generali, indizi) e i bit di album.json; le chiamate ai talk flag nel Lua di Ultima VI e nel C++
di Nuvie. Segnala ogni accesso con il numero del PNG in una variabile.

    python3 bit_f61.py
"""
import glob, json, os, re

R = '/data/claude/ultima6'
NPC = {11: 'Kenneth', 13: 'Ariana', 14: 'Matt', 15: 'Anya', 26: 'Tiberius', 76: 'Whitsaber'}
N = r'(?:d[34]:)?(\d+)'
P_FLAG = re.compile(r'(?<![\w:])' + N + r'\s+' + N + r'\s+FLAG\b')
P_SET = re.compile(r'\b(SETF|CLEARF)\s+' + N + r'\s+EVAL\s+' + N + r'\s+EVAL')
P_VAR = re.compile(r'\d+\s+S?VAR\s+(?:d[34]:)?\d+\s+FLAG|(?:SETF|CLEARF)\s+\d+\s+S?VAR')

def listati():
    uso = {n: {} for n in NPC}
    var = []
    for cart in ('src', 'mod'):
        for f in sorted(glob.glob(os.path.join(R, cart, 'converse', '*.u6s'))):
            rel = os.path.relpath(f, R)
            sid = None
            for ln, riga in enumerate(open(f, encoding='latin-1'), 1):
                if riga.lstrip().startswith(';'):
                    continue
                m = re.search(r'SIDENT\s+(\d+)', riga)
                if m:
                    sid = int(m.group(1))
                for m in P_FLAG.finditer(riga):
                    n, b = int(m.group(1)), int(m.group(2))
                    n = sid if n == 235 else n
                    if n in NPC:
                        uso[n].setdefault(b, []).append('%s:%d FLAG' % (rel, ln))
                for m in P_SET.finditer(riga):
                    n, b = int(m.group(2)), int(m.group(3))
                    n = sid if n == 235 else n
                    if n in NPC:
                        uso[n].setdefault(b, []).append('%s:%d %s' % (rel, ln, m.group(1)))
                if P_VAR.search(riga):
                    var.append('%s:%d %s' % (rel, ln, riga.strip()[:90]))
    return uso, var

def json_flag():
    out = []
    def giro(o, dove):
        if isinstance(o, dict):
            if o.get('tipo') == 'flag' and o.get('npc') in NPC:
                out.append((dove, o['npc'], o.get('bit')))
            for k, v in o.items():
                giro(v, dove + '/' + str(o.get('id', k)) if isinstance(v, (list, dict)) else dove)
        elif isinstance(o, list):
            for x in o:
                giro(x, dove)
    for jf in ('catalogo.json', 'traguardi_nuovi.json', 'traguardi_generali.json', 'indizi.json'):
        out.clear()
        giro(json.load(open(os.path.join(R, 'mappa/web/dati', jf))), jf)
        per = {}
        for dove, n, b in out:
            per.setdefault((n, b), set()).add(dove.split('/')[0] + ':' + '/'.join(dove.split('/')[1:4]))
        print('%s:' % jf)
        for (n, b) in sorted(per):
            print('   %s bit %s <- %s' % (NPC[n], b, '; '.join(sorted(per[(n, b)]))[:300]))
    album = json.load(open(os.path.join(R, 'mappa/web/dati/album.json')))
    print('album.json:', {NPC[a['id']]: a.get('bit') for a in album if a['id'] in NPC})

def motore():
    lua = glob.glob(os.path.join(R, 'scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/**/*.lua'), recursive=True)
    lua += glob.glob(os.path.join(R, 'scummvm-it/devtools/create_ultima/files/ultima6/scripts/common/*.lua'))
    for f in sorted(lua):
        for ln, riga in enumerate(open(f, encoding='latin-1'), 1):
            if 'talk_flag' in riga:
                print('   Lua %s:%d %s' % (os.path.relpath(f, R), ln, riga.strip()[:100]))
    for f in sorted(glob.glob(os.path.join(R, 'scummvm-it/engines/ultima/nuvie/**/*.cpp'), recursive=True)):
        for ln, riga in enumerate(open(f, encoding='latin-1'), 1):
            if re.search(r'talk_flags|get_flag\(|set_flag\(|clear_flag\(', riga) and 'tile' not in riga.lower():
                print('   C++ %s:%d %s' % (os.path.relpath(f, R), ln, riga.strip()[:100]))

uso, var = listati()
for n in NPC:
    print('%d %s' % (n, NPC[n]))
    for b in sorted(uso[n]):
        print('   bit %d <- %s' % (b, '; '.join(uso[n][b])))
print('accessi con il PNG in una variabile:')
for v in var:
    print('  ', v)
json_flag()
print('motore:')
motore()
