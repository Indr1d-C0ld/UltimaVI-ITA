import re, glob, json, os
NPC = {11:'Kenneth',13:'Ariana',14:'Matt',15:'Anya',26:'Tiberius',76:'Whitsaber'}
SELF = {11:'A011',13:'A013',14:'A014',15:'A015',26:'A026',76:'A076'}
uso = {n:{} for n in NPC}
files = sorted(glob.glob('src/converse/*.u6s')) + sorted(glob.glob('mod/converse/*.u6s'))
# expressions: "d3:N d3:B FLAG" or "d3:N 0 FLAG"; SETF d3:N EVAL d3:B EVAL ; CLEARF
num = r'(?:d[34]:)?(\d+)'
pat_flag = re.compile(r'\b(?:d[34]:)?(\d+)\s+(?:d[34]:)?(\d+)\s+FLAG\b')
pat_set = re.compile(r'\b(SETF|CLEARF)\s+(?:d[34]:)?(\d+)\s+EVAL\s+(?:d[34]:)?(\d+)\s+EVAL')
var_flag = re.compile(r'(\d+\s+VAR[^\n]*FLAG|SETF\s+\d+\s+VAR|CLEARF\s+\d+\s+VAR)')
for f in files:
    base = os.path.basename(f)
    me = int(base[1:4]) if base[0]=='A' else None
    sid = None
    for ln, line in enumerate(open(f, encoding='latin-1'), 1):
        m = re.search(r'SIDENT\s+(\d+)', line)
        if m: sid = int(m.group(1))
        for m in pat_flag.finditer(line):
            n, b = int(m.group(1)), int(m.group(2))
            if n == 235: n = sid
            if n in NPC: uso[n].setdefault(b, []).append(f'{f}:{ln} FLAG')
        for m in pat_set.finditer(line):
            n, b = int(m.group(2)), int(m.group(3))
            if n == 235: n = sid
            if n in NPC: uso[n].setdefault(b, []).append(f'{f}:{ln} {m.group(1)}')
        if var_flag.search(line) and 'FLAG' in line or re.search(r'(SETF|CLEARF)\s+\d+\s+VAR', line):
            print('VARIABILE', f, ln, line.strip()[:100])
for n in NPC:
    print(n, NPC[n])
    for b in sorted(uso[n]):
        print('   bit', b, '<-', '; '.join(sorted(set(uso[n][b])))[:400])
# portal data
def walk(o, path, out):
    if isinstance(o, dict):
        if o.get('tipo') == 'flag' and o.get('npc') in NPC:
            out.append((path, o['npc'], o.get('bit')))
        for k,v in o.items(): walk(v, path+'/'+str(o.get('id',k)) if k in ('passi','traguardi','quest') else path, out)
    elif isinstance(o, list):
        for x in o: walk(x, path+'/'+str(x.get('id','')) if isinstance(x, dict) else path, out)
for jf in ['mappa/web/dati/catalogo.json','mappa/web/dati/traguardi_nuovi.json','mappa/web/dati/traguardi_generali.json','mappa/web/dati/indizi.json']:
    out=[]; walk(json.load(open(jf)), '', out)
    print(jf, sorted(set((n,b) for _,n,b in out)), [p for p,_,_ in out][:12])
