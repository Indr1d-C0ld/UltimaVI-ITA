"""Dal prototipo (proto.json) alla forma proposta per mappa/web/dati/botteghe.json, per alcune botteghe.

    python3 formato.py A015_Anya A055_Le_nard A026_Tiberius B016_Budo > esempio_botteghe.json
"""
import json
import sys

d = json.load(open('/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f6/botteghe/proto.json'))
SERV = {'heal': 'cura', 'cure': 'antidoto', 'resurrect': 'resurrezione', 'sleep': 'letto', 'horse': 'cavallo'}
out = []
for b in d['botteghe']:
    if not any(a in b['dialogo'] for a in sys.argv[1:]):
        continue
    voci = []
    for v in b['voci']:
        x = {'tipo': v['tipo']}
        if v['merce']:
            x['obj'], x['qual'] = v['merce'][0]
            x['nome'] = v['nomi'][0]
        if v['porta']:
            x['porta'] = [{'obj': o, 'qual': q, 'qta': (v.get('porta_qta') or [1])[0]} for o, q in v['porta']]
            x['nome_porta'] = v['nomi_porta'][0]
        if v['servizi']:
            x['servizio'] = SERV.get(v['servizi'][0], v['servizi'][0])
        if v.get('menu'):
            x['menu'] = v['menu']
        for k in ('prezzo', 'prezzi', 'per', 'al_pezzo', 'per_persona', 'contrattazione', 'offerta', 'colletta',
                  'prezzo_con_bit', 'paga', 'condizione'):
            if k in v:
                x[k] = v[k]
        x['fonte'] = '%s.u6s:%s' % (b['dialogo'], ','.join(map(str, v['righe'][:2])))
        if v['nota']:
            x['nota_estrazione'] = v['nota']
        voci.append(x)
    out.append({'png': b['png'], 'nome': b['nome'], 'citta': b['citta'], 'dialogo': b['dialogo'], 'mod': b['mod'],
                'regola': b['regola'], 'lavori_vietati': b.get('lavori_vietati', []),
                'banco': b['banco'], 'voci': voci})
print(json.dumps({'versione': 1, 'botteghe': out}, ensure_ascii=False, indent=1))
