#!/usr/bin/env python3
"""Verificatore del sito dei fili (F6.4): prova della correzione proposta a presentazione() di
mappa/strumenti/genera_album.py, senza toccarlo. Carica il modulo vero, sostituisce presentazione() con una che salta
i blocchi IF ... ENDIF sul bit del PNG stesso (d3:235 ... FLAG: le varianti dopo una reazione o un filo, che nella
partita nuova non valgono) e scrive l'album in --uscita; poi lo confronta con web/dati/album.json, voce per voce.
Uso: python3 album_presentazione.py USCITA.json"""
import importlib.util, json, re, sys
G = '/data/claude/ultima6/mappa/strumenti/genera_album.py'
spec = importlib.util.spec_from_file_location('genera_album', G)
ga = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ga)
SE_STESSO_IF = re.compile(r'\s*IF\b.*\bd3:235 (?:d3:)?\d+ FLAG\b')


def presentazione(righe, ctx, po):
    for i, r in enumerate(righe):
        m = re.match(r'\s*KEYWORDS "(.*)"', r)
        if not m or 'job' not in m.group(1).split(','):
            continue
        pezzi, salta = [], 0
        for r2 in righe[i + 1:]:
            if salta:
                if re.match(r'\s*IF\b', r2):
                    salta += 1
                elif re.match(r'\s*ENDIF\b', r2):
                    salta -= 1
                continue
            if SE_STESSO_IF.match(r2):
                salta = 1
                continue
            if re.match(r'\s*(KEYWORDS|JUMP|BYE|ENDANSWER|ASK|ELSE|L\d+:)', r2):
                break
            t = ga.TESTO.match(r2)
            if t:
                en = t.group(1).encode('latin-1').decode('unicode_escape')
                e = po.get((ctx, en))
                pezzi.append(e.msgstr if e and e.msgstr else en)
        testo = ga.pulisci(' '.join(pezzi))
        if testo:
            return testo
    return ''


ga.presentazione = presentazione
uscita = sys.argv[1]
sys.argv = [G, '--uscita', uscita]
ga.main()
nuovo = {x['id']: x for x in json.load(open(uscita, encoding='utf-8'))}
vero = {x['id']: x for x in json.load(open('/data/claude/ultima6/mappa/web/dati/album.json', encoding='utf-8'))}
diff = [(n, k, vero[n].get(k), nuovo[n].get(k)) for n in vero for k in set(vero[n]) | set(nuovo.get(n, {}))
        if vero[n].get(k) != nuovo.get(n, {}).get(k)]
for d in diff:
    print('DIVERSO', *d)
print('voci diverse:', len(diff))
