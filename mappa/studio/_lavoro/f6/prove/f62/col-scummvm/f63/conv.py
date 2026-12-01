#!/usr/bin/env python3
"""conv.py CARTELLA...: le righe di ogni CONV-*.json (npc, chi, testo, evidenziate, parola) in ordine."""
import glob, json, os, sys
for d in sys.argv[1:]:
    for f in sorted(glob.glob(os.path.join(d, 'CONV-*.json'))):
        c = json.load(open(f, encoding='utf-8'))
        print('== %s npc %s r%s domande %s parole %s chieste %s evid_non_chieste %s' % (os.path.basename(f), c['npc'], c.get('r'), c.get('domande'),
              c.get('parole'), c.get('chieste'), c.get('evidenziate_non_chieste')))
        for r in c['righe']:
            extra = ''
            if r.get('parola') is not None or r.get('chiavi'):
                extra = ' [parola %r risposta %s chiavi %s]' % (r.get('parola'), r.get('risposta'), r.get('chiavi'))
            print('  %-9s %s ev=%s%s' % (r['chi'], r['testo'], r.get('evidenziate'), extra))
