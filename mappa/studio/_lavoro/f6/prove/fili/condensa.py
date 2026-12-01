import os,sys,re,glob
src='/data/claude/ultima6/src/converse'; mod='/data/claude/ultima6/mod/converse'
skip={'WAIT','JUMP','ANSWER','ENDANSWER','ENDIF','DECL','ASK','SCONVERSE','PORTRAIT','SPREFIX'}
out=open(sys.argv[1],'w')
for f in sorted(os.listdir(src)):
    path=os.path.join(mod,f) if os.path.exists(os.path.join(mod,f)) else os.path.join(src,f)
    tag='MOD' if path.startswith(mod) else 'SRC'
    out.write(f'\n=== {f} [{tag}]\n')
    for i,l in enumerate(open(path,encoding='latin-1'),1):
        s=l.strip()
        if not s: continue
        op=s.split()[0]
        if op in skip: continue
        if s=='TEXT "\\n"': continue
        if op=='DATA' and len(s)>300: s=s[:300]+'...'
        if op==';' and i>1 and tag=='SRC': continue
        out.write(f'{i}: {s}\n')
