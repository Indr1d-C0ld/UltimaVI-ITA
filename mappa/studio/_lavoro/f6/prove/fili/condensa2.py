import os,sys,re
src='/data/claude/ultima6/src/converse'; mod='/data/claude/ultima6/mod/converse'
skip={'WAIT','JUMP','ANSWER','ENDANSWER','ENDIF','ASK','SCONVERSE','PORTRAIT','SPREFIX','SETNAME','INPUTNUM','INPUT','ELSE','DPRINT','JUNK'}
keepif=re.compile(r'FLAG|INPARTY|OBJINPARTY|HASOBJ|NPCNEARBY|\b(16|20|21|26|32) VAR|WOUNDED|POISONED|RAND')
boiler=re.compile(r'Which of you|Which item|\$Y|#\d|enough gold|room to carry|carry it|afford|Changed your mind|changed your|Perhaps some other|Perhaps something else|o.erburdened|which a you|Awhich',re.I)
out=open(sys.argv[1],'w')
for f in sorted(os.listdir(src)):
    path=os.path.join(mod,f) if os.path.exists(os.path.join(mod,f)) else os.path.join(src,f)
    tag='MOD' if path.startswith(mod) else 'SRC'
    out.write(f'\n=== {f} [{tag}]\n')
    prevdecl=None
    for i,l in enumerate(open(path,encoding='latin-1'),1):
        s=l.strip()
        if not s: continue
        op=s.split()[0]
        if op=='DECL':
            prevdecl=s; continue
        if op=='ASSIGN':
            if prevdecl and re.search(r'DECL (20|21|26) VAR',prevdecl): out.write(f'{i}: {prevdecl} -> {s}\n')
            prevdecl=None; continue
        prevdecl=None
        if op in skip: continue
        if op=='IF' and not keepif.search(s): continue
        if op=='TEXT':
            t=s[5:].strip('"')
            tt=re.sub(r'\\n|\\"|\*','',t).strip()
            if len(tt)<4: continue
            if boiler.search(t) and len(tt)<80: continue
        if op=='DATA':
            if not re.search(r'[A-Za-z]{4}',s): continue
            if len(s)>400: s=s[:400]+'...'
        if op==';' and i>1 and tag=='SRC': continue
        if re.match(r'L\d+:$',s): continue
        out.write(f'{i}: {s}\n')
