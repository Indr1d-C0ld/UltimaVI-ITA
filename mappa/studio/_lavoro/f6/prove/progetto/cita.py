import re, os, sys
R='/data/claude/ultima6/'
PFX={'N:':'scummvm-it/engines/ultima/nuvie/','L:':'scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/','W:':'mappa/web/','f6/':'mappa/studio/_lavoro/f6/'}
txt=re.sub(r'```.*?```','',open(R+'mappa/studio/PROGETTO_F6.md',encoding='utf-8').read(),flags=re.S)
# backtick spans
spans=re.findall(r'`([^`]+)`',txt)
cur=None; out=[]; bad=[]
def resolve(p):
    for k,v in PFX.items():
        if p.startswith(k): return v+p[len(k):]
    cands=[p,'mappa/studio/'+p,'mappa/'+p,'traduzione/'+p,'tools/'+p,'mappa/strumenti/'+p, 'mappa/studio/_lavoro/f6/'+p]
    for c in cands:
        if os.path.isfile(R+c): return c
    return p
seen=set()
for s in spans:
    m=re.match(r'^([A-Za-z0-9_./:\-]+\.(?:md|py|cpp|h|json|u6s|po|conf|lua|sh)):([0-9][0-9\-]*)$',s)
    if m:
        p=resolve(m.group(1)); cur=p; rng=m.group(2)
    elif re.match(r'^[0-9]+(-[0-9]+)?$',s) and cur:
        p=cur; rng=s
    else:
        if not re.match(r'^[0-9]',s): cur=None if not s.endswith(('.md','.py','.cpp','.json','.u6s','.po')) else cur
        continue
    key=(p,rng)
    if key in seen: continue
    seen.add(key)
    a=int(rng.split('-')[0]); b=int(rng.split('-')[-1])
    fp=R+p
    if not os.path.isfile(fp):
        bad.append(('NOFILE',p,rng)); continue
    L=open(fp,encoding='utf-8',errors='replace').read().split('\n')
    if b>len(L) or a<1 or b<a:
        bad.append(('RANGE',p,rng,len(L))); continue
    out.append('%s:%s | %s'%(p.replace('mappa/studio/_lavoro/f6/','f6/'),rng,L[a-1].strip()[:110]))
print('\n'.join(out))
print('BAD',bad)
