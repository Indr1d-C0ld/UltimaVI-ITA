import json, sys
d = json.load(open('proto.json'))
AB = {'base':'B','oggetti':'O','solo':'S','colletta':'C','povero':'P','povero_karma10':'K','flag_propri':'F','flag_altri':'A','poco_peso':'W'}
sel = sys.argv[1:]
for b in d['botteghe']:
    if sel and not any(s in b['dialogo'] for s in sel): continue
    ore = ', '.join('%s-%s' % (f['da'], f.get('a','?')) + ('g%d' % f['giorno'] if f.get('giorno') else '') for f in b['banco'])
    print('== %s %s [%s] %s | %s %s | %s' % (b['png'], b['nome'], b['dialogo'] + (' MOD' if b['mod'] else ''), b['citta'], b['regola'], b['lavori_nel_dialogo'], ore))
    for v in b['voci']:
        det = [k for k in ('al_pezzo','per_persona','offerta','colletta','contrattazione') if v.get(k)] + (['bit:%s' % v['prezzo_con_bit']] if 'prezzo_con_bit' in v else []) + (['p:%s' % v['prezzi']] if v.get('prezzi') else [])
        if v.get('per'): det.append('per%d' % v['per'])
        m = ''.join(AB.get(x,'?') for x in v['mondi'])
        print('   %-11s %-40s %-22s %-6s %-22s %-8s %-10s %s %s %s' % (v['tipo'], '; '.join(v['nomi'])[:40], ('<' + '; '.join(v['nomi_porta']) + '>' if v['nomi_porta'] else ','.join(v['servizi']))[:22],
              v.get('prezzo',''), ','.join(det)[:22], v.get('paga',''), m, v['righe'][:4], (v.get('menu') or '')[:20], ('NOTA ' + '; '.join(v['nota'])) if v['nota'] else ''))
