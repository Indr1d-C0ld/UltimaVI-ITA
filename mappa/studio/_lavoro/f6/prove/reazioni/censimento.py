import glob, re, collections
c = collections.Counter(); chi = collections.defaultdict(set)
for f in sorted(glob.glob('/data/claude/ultima6/src/converse/*.u6s')):
    r = open(f, encoding='latin-1').read().split('\n')
    try:
        i = next(k for k, l in enumerate(r) if l.strip() == 'SCONVERSE')
    except StopIteration:
        continue
    j = next((k for k in range(i, len(r)) if r[k].strip().startswith('ASK')), len(r))
    for l in r[i:j]:
        l = l.strip()
        if not l.startswith('IF '):
            continue
        n = f.split('/')[-1][:4]
        for nome, pat in [('flag', r' FLAG'), ('lavoro(32)', r'\b32 VAR'), ('karma(20)', r'\b20 VAR'), ('gargoyle(21)', r'\b21 VAR'),
                          ('compagni(23)', r'\b23 VAR'), ('INPARTY', r' INPARTY'), ('OBJINPARTY/HASOBJ', r'OBJINPARTY|HASOBJ'),
                          ('NPCNEARBY', 'NPCNEARBY'), ('RAND', 'RAND'), ('sesso(16)', r'\b16 VAR')]:
            if re.search(pat, l):
                c[nome] += len(re.findall(pat, l)) if nome == 'flag' else 1
                chi[nome].add(n)
for k, v in c.most_common():
    print(k, v, 'in', len(chi[k]), 'listati')
