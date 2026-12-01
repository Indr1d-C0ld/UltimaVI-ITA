import os,re,collections
src='/data/claude/ultima6/src/converse'; mod='/data/claude/ultima6/mod/converse'
W=collections.defaultdict(list); R=collections.defaultdict(list)
def num(t):
    t=t.replace('d3:','')
    return int(t) if t.isdigit() else None
for f in sorted(os.listdir(src)):
    path=os.path.join(mod,f) if os.path.exists(os.path.join(mod,f)) else os.path.join(src,f)
    lines=open(path,encoding='latin-1').read().split('\n')
    m=re.search(r'NPC (\d+)',lines[0]); me=int(m.group(1))
    for i,l in enumerate(lines,1):
        s=l.strip()
        m=re.match(r'(SETF|CLEARF) (\S+) EVAL (\S+) EVAL',s)
        if m:
            n=num(m.group(2)); b=num(m.group(3))
            if n==235: n=me
            W[(n,b)].append(f'{f[:4]}:{i}{"c" if m.group(1)=="CLEARF" else ""}')
        for m in re.finditer(r'(d3:\d+|\d+ VAR) (d3:\d+|\d+|\d+ VAR) FLAG',s):
            n=num(m.group(1)) if 'VAR' not in m.group(1) else None
            b=num(m.group(2)) if 'VAR' not in m.group(2) else None
            if n==235: n=me
            R[(n,b)].append(f'{f[:4]}:{i}')
keys=sorted(set(W)|set(R),key=lambda k:(k[0] if k[0] is not None else -1,k[1] if k[1] is not None else -1))
print('SCRITTI MAI LETTI (bit>0):')
for k in keys:
    if k in W and k not in R and k[1]!=0: print(k,W[k])
print('LETTI MAI SCRITTI:')
for k in keys:
    if k in R and k not in W: print(k,R[k])
print('BIT 0 letti da altri o non scritti:')
import json
json.dump({f'{k[0]}/{k[1]}':{'w':W.get(k,[]),'r':R.get(k,[])} for k in keys},open('/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f6/fili/flags.json','w'),indent=0)
