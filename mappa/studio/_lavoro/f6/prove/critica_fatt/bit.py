import re, glob, os, json, sys
from collections import defaultdict
ROOT='/data/claude/ultima6'
def num(t, me):
    t=t.strip()
    m=re.fullmatch(r'd[34]:(\d+)',t)
    if m: v=int(m.group(1))
    elif re.fullmatch(r'\d+',t): v=int(t)
    else: return None
    if v==235: return me
    return v
uses=defaultdict(set)  # (npc,bit)->set of (file,line,kind)
other=[]
files=sorted(glob.glob(ROOT+'/src/converse/*.u6s'))
modfiles={os.path.basename(f):f for f in glob.glob(ROOT+'/mod/converse/*.u6s')}
for src in ['src','mod']:
    fl = files if src=='src' else sorted(modfiles.values())
    for f in fl:
        me=None
        for i,l in enumerate(open(f,encoding='latin-1'),1):
            s=l.split(';')[0] if not '"' in l else l
            m=re.search(r'SIDENT (\d+)',l)
            if m: me=int(m.group(1))
            # remove strings
            s=re.sub(r'"(\\.|[^"\\])*"','""',l)
            if s.strip().startswith(';'): continue
            toks=s.split()
            for j,t in enumerate(toks):
                if t=='FLAG' and j>=2:
                    n=num(toks[j-2],me); b=num(toks[j-1],me) if toks[j-1]!='d3:235' else None
                    b=num(toks[j-1],None) if toks[j-1] not in('d3:235',) else 235
                    if n is None or b is None: other.append((f,i,'FLAG',s.strip()))
                    else: uses[(n,b)].add((src,os.path.basename(f),i,'FLAG'))
            if toks and toks[0] in ('SETF','CLEARF'):
                # SETF npc EVAL bit EVAL
                try:
                    k=toks.index('EVAL')
                    npc=toks[1:k]; rest=toks[k+1:]; k2=rest.index('EVAL'); bit=rest[:k2]
                except ValueError:
                    other.append((f,i,toks[0],s.strip())); continue
                if len(npc)==1 and len(bit)==1:
                    n=num(npc[0],me); b=num(bit[0],None)
                    if n is None or b is None: other.append((f,i,toks[0],s.strip()))
                    else: uses[(n,b)].add((src,os.path.basename(f),i,toks[0]))
                else: other.append((f,i,toks[0],s.strip()))
json.dump({'%d/%d'%k:sorted(v) for k,v in uses.items()},open(os.path.dirname(__file__)+'/uses.json','w'),indent=0)
print('non risolti:')
for o in other: print(o)
q=[(int(a),int(b)) for a,b in (x.split('/') for x in sys.argv[1:])]
for k in q:
    print(k, sorted(uses.get(k,[])))
