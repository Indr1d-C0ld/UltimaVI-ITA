import re,glob,os,collections,json
used=collections.defaultdict(set); per_file=collections.defaultdict(set)
files={}
for f in glob.glob('/data/claude/ultima6/src/converse/*.u6s'): files[os.path.basename(f)]=f
for f in glob.glob('/data/claude/ultima6/mod/converse/*.u6s'): files[os.path.basename(f)]=f
def npc_of(b):
    m=re.match(r'([AB])(\d{3})_',b); n=int(m.group(2)); return n if m.group(1)=='A' else n+99
def num(s, me):
    v=int(s.split(':')[-1]); return me if v==235 else v
for b,f in files.items():
    me=npc_of(b); t=open(f,encoding='latin-1').read()
    for m in re.finditer(r'(SETF|CLEARF)\s+(\S+)\s+EVAL\s+(\S+)\s+EVAL',t):
        try: n=num(m.group(2),me); k=int(m.group(3).split(':')[-1])
        except ValueError: continue
        used[n].add(k)
    for m in re.finditer(r'(\S+)\s+(\S+)\s+FLAG\b',t):
        try: n=num(m.group(1),me); k=int(m.group(2).split(':')[-1])
        except ValueError: continue
        used[n].add(k)
# anche il sito: catalogo, traguardi, indizi, reazioni
for fn in ['catalogo.json','traguardi_nuovi.json','traguardi_generali.json','indizi.json','reazioni.json']:
    d=json.load(open('/data/claude/ultima6/mappa/web/dati/'+fn))
    def walk(x):
        if isinstance(x,dict):
            if x.get('tipo')=='flag' and 'npc' in x and 'bit' in x: used[x['npc']].add(x['bit'])
            if 'npc' in x and 'bit' in x and isinstance(x['bit'],int): used[x['npc']].add(x['bit'])
            for v in x.values(): walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    walk(d)
tot=sum(len(v) for v in used.values())
print('listati',len(files),'attori con almeno un bit',len(used),'bit usati',tot,'su 2048')
print('bit 0 soltanto', sum(1 for v in used.values() if v=={0}))
print('byte pieni',[ (n,sorted(v)) for n,v in used.items() if len(v)==8])
print('liberi <=1', sorted([(n,8-len(v)) for n,v in used.items() if len(v)>=7]))
hist=collections.Counter(len(v) for v in used.values()); print('istogramma bit usati per attore',sorted(hist.items()))
for n in (5,7,13,15,41,64,192,200,235): print(n, sorted(used.get(n,[])))
