#!/usr/bin/env python3
"""F6.6, le pagine delle botteghe: un botteghe.json DI PROVA, per provare le pagine prima che ci sia quello del
generatore (mappa/strumenti/genera_botteghe.py). Non e' il listino: e' il prototipo della ricerca
(f6/prove/botteghe/proto.json) messo nella forma di f6/botteghe.md §9 (righe 410-498), con le insegne indovinate dalle
merci e qualche campo di spoiler messo a mano come lo propone il §11 (righe 504-518), perche' le pagine abbiano tutti i
casi da mostrare: voci di livello 1 con la missione che le scopre, voci di livello 2, una bottega di livello 1, i giri.

    python3 prova_botteghe.py USCITA.json
    python3 prova_botteghe.py --da mappa/web/dati/botteghe.json USCITA.json   (quello del generatore, coi campi di spoiler)

Le pagine (manuale.js, app.js, personaggi.js, U6.Botteghe in comune.js) leggono soltanto i campi del §9.
"""
import json
import sys

PROTO = '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/botteghe/proto.json'
SERV = {'heal': 'cura', 'cure': 'antidoto', 'resurrect': 'resurrezione', 'sleep': 'letto', 'horse': 'cavallo'}
INSEGNE = {
    'taverna': {'nome': 'Taverna', 'obj': 117},
    'locanda': {'nome': 'Locanda', 'obj': 163},
    'guaritore': {'nome': 'Guaritore', 'obj': 74},
    'armaiolo': {'nome': 'Armaiolo', 'obj': 43},
    'arciere': {'nome': 'Arciere', 'obj': 41},
    'sarto': {'nome': 'Sartoria', 'obj': 124},
    'mago': {'nome': 'Bottega di magia', 'obj': 57},
    'stalla': {'nome': 'Stalla', 'obj': 430},
    'cantiere': {'nome': 'Cantiere navale', 'obj': 149},
    'emporio': {'nome': 'Emporio', 'obj': 99},
    'forno': {'nome': 'Forno', 'obj': 128},
    'indovino': {'nome': 'Indovino', 'obj': 184},
    'artigiano': {'nome': 'Artigiano', 'obj': 104},
}


def insegna(b):
    v = b['voci']
    nomi = ' '.join((x['nomi'] or x['nomi_porta'] or [''])[0] for x in v)
    serv = [s for x in v for s in x['servizi']]
    tipi = {x['tipo'] for x in v}
    if 'heal' in serv or 'resurrect' in serv:
        return 'guaritore'
    if 'sleep' in serv:
        return 'locanda'
    if 'horse' in serv:
        return 'stalla'
    if 'atto' in tipi and 'mappa' not in nomi:
        return 'cantiere'
    if 'birra' in nomi or 'idromele' in nomi or 'vino' in nomi:
        return 'taverna'
    if 'libro di magia' in nomi or 'incantesimo' in nomi or 'perla nera' in nomi:
        return 'mago'
    if 'spada' in nomi or 'pugnale' in nomi or 'cotta' in nomi or 'mazza' in nomi:
        return 'armaiolo'
    if 'arco' in nomi or 'freccia' in nomi:
        return 'arciere'
    if 'stoffa' in nomi or 'tunica' in nomi or 'calzoni' in nomi:
        return 'sarto'
    if 'pagnotta' in nomi or 'farina' in nomi or 'torta' in nomi:
        return 'forno'
    if 'torcia' in nomi or 'zaino' in nomi:
        return 'emporio'
    if tipi <= {'consulto', 'paga', 'scambio_oro'}:
        return 'indovino'
    return 'artigiano'


def citta(c):
    return c.split(' (')[0]


def voce(b, v):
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
    for k in ('prezzo', 'prezzi', 'per', 'al_pezzo', 'per_persona', 'contrattazione', 'offerta', 'colletta', 'paga'):
        if k in v:
            x[k] = v[k]
    if v.get('condizione'):
        x['condizione'] = v['condizione']
    x['fonte'] = '%s.u6s:%s' % (b['dialogo'], ','.join(map(str, v['righe'][:2])))
    return x


def principale(uscita):
    d = json.load(open(PROTO, encoding='utf-8'))
    out = []
    for b in d['botteghe']:
        if b['png'] == 4:          # Iolo divide l'oro della compagnia: non e' una bottega
            continue
        voci = [voce(b, v) for v in b['voci']]
        banco = []
        for f in b['banco']:
            g = dict(f)
            if not isinstance(g.get('lavoro'), list):
                g['lavoro'] = [g['lavoro']]
            banco.append(g)
        nb = {'png': b['png'], 'nome': b['nome'], 'citta': citta(b['citta']), 'insegna': insegna(b), 'dialogo': b['dialogo'],
              'mod': b['mod'], 'regola': b['regola'], 'lavori_vietati': b.get('lavori_vietati', []), 'banco': banco, 'voci': voci}
        # a mano, come il §11: le voci legate a una missione
        for x in voci:
            if b['nome'] == 'Budo' and 'prezzo' in x:
                x['prezzo_soci'] = max(1, x['prezzo'] * 3 // 5)
                x['missione'] = 'gilda_ladri/membro'
                x['spoiler'] = 1
                x['nota'] = 'ai soci della gilda dei ladri fa lo sconto'
            if b['nome'] == 'Xiao' and 'cerchio' in x.get('nome', '') and '8°' in x.get('nome', ''):
                x['spoiler'] = 1
                x['missione'] = 'fuochi_fatui/incantesimo_ottavo'
                x['condizione'] = 'dopo il fuoco fatuo'
            if b['nome'] == 'Arturos' and x['tipo'] == 'atto':
                x['spoiler'] = 1
                x['missione'] = 'mappa_strappata'
            if b['nome'] == 'Glen':
                x['spoiler'] = 1
                x['missione'] = 'becchini'
            if x['tipo'] == 'gratis' and x.get('servizio') == 'resurrezione':
                x['spoiler'] = 2
                x['nota'] = 'gratis se chi porta il corpo ha 400 monete'
                x['mano'] = True
            if x['tipo'] == 'gratis' and x.get('servizio') in ('cura', 'antidoto'):
                x['gratis_se'] = 'chi non ha l\'oro, con il karma da 40 in su'
            if b['nome'] == "Le'nard" and x.get('contrattazione'):
                x['spoiler'] = 0
        if b['nome'] == 'Dr Cat':
            nb['spoiler'] = 1
            nb['missione'] = 'libro_snilwit'
        out.append(nb)
    giri = [
        {'id': 'lana_new_magincia', 'obj': 190, 'nome': 'balla di lana', 'compra': {'png': 98, 'prezzo': 5},
         'vende': {'png': 95, 'prezzo': 10}, 'spoiler': 2, 'fonti': ['A098_Aurendir.u6s:152', 'A095_Charlotte.u6s:197']},
        {'id': 'filo_yew', 'obj': 225, 'nome': 'rocchetto di filo', 'compra': {'png': 20, 'prezzo': 5},
         'vende': {'png': 55, 'prezzo': 8}, 'spoiler': 2, 'fonti': ['A020_Fyodor.u6s:1', 'A055_Le_nard.u6s:200']},
    ]
    json.dump({'versione': 1, 'prova': True, 'insegne': INSEGNE, 'botteghe': out, 'giri': giri},
              open(uscita, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%d botteghe, %d voci' % (len(out), sum(len(b['voci']) for b in out)))


def con_spoiler(reale, uscita):
    """Il botteghe.json del generatore con i campi di spoiler del §11 messi a mano dove ancora non ci sono (per provare i
    tre livelli finche' botteghe_correzioni.json non li scrive): lo sconto di Budo, l'ottavo cerchio di Xiao, il pezzo di
    mappa di Arturos, la cremazione di Glen, il libro di Dr Cat (voce di livello 1 con la missione); Dr Cat bottega di
    livello 1 non la si prova qui (resta 0), ma Elad (il mantra) si'."""
    d = json.load(open(reale, encoding='utf-8'))
    for b in d['botteghe']:
        for x in b['voci']:
            if 'spoiler' in x:
                continue
            if b['nome'] == 'Budo' and 'prezzo_soci' in x:
                x['missione'] = 'gilda_ladri/membro'
            if b['nome'] == 'Xiao' and '8° cerchio' in x.get('nome', ''):
                x['spoiler'], x['missione'] = 1, 'fuochi_fatui/incantesimo_ottavo'
            if b['nome'] == 'Arturos' and x['tipo'] == 'atto':
                x['spoiler'], x['missione'] = 1, 'mappa_strappata'
            if b['nome'] == 'Glen':
                x['spoiler'], x['missione'] = 1, 'becchini'
            if b['nome'] == 'Dr Cat' and x['tipo'] == 'compra' and x.get('obj') != 117:
                x['spoiler'], x['missione'] = 1, 'libro_snilwit/libro'
            if (b['nome'], x.get('prezzo')) in (('Andreas', 25), ('Arturos', 75)):
                x['spoiler'] = 2          # la «lezione» di Andreas, l'abbraccio di Arturos (§11, livello 2)
        if b['nome'] == 'Elad' and 'spoiler' not in b:
            b['spoiler'], b['missione'] = 1, 'mantra_elad'
    d['prova_spoiler'] = True
    json.dump(d, open(uscita, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%d botteghe, %d voci col livello di spoiler' % (len(d['botteghe']), sum(1 for b in d['botteghe'] for v in b['voci'] if 'spoiler' in v)))


if __name__ == '__main__':
    if sys.argv[1] == '--da':
        con_spoiler(sys.argv[2], sys.argv[3])
    else:
        principale(sys.argv[1])
