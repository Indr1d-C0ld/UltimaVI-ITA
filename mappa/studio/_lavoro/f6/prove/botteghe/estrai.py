"""Prototipo di estrazione delle botteghe di Ultima VI dai listati dei dialoghi.

Per ogni dialogo che muove oro (DELETE/NEW/GIVE dell'oggetto 88; mod/converse prevale su src/converse) fa girare
l'interprete (interp.py) in alcuni mondi finti, raccoglie gli scambi e li riduce a voci di listino:
vende, compra, lavorazione, servizio (cura, antidoto, resurrezione, locanda, cavallo), consulto, offerta, paga.
Poi aggiunge nomi italiani, citta' e orari al banco.

    python3 estrai.py                      # tutti, scrive proto.json e voci.tsv
    python3 estrai.py A015_Anya B008_Hendle   # solo questi, stampa le voci
"""
import glob
import json
import os
import re
import sys
import time
from collections import defaultdict
from fractions import Fraction
from multiprocessing import Pool

from interp import Listing, World, explore, GOLD

ROOT = '/data/claude/ultima6'
SRC = ROOT + '/src/converse'
MOD = ROOT + '/mod/converse'
DATI = ROOT + '/mappa/web/dati'
QUI = os.path.dirname(os.path.abspath(__file__))

SERVIZI = ('heal', 'cure', 'resurrect', 'sleep', 'horse')


def dialoghi_con_oro():
    out = []
    for f in sorted(glob.glob(SRC + '/*.u6s')):
        base = os.path.basename(f)
        g = os.path.join(MOD, base)
        path = g if os.path.exists(g) else f
        txt = open(path, encoding='latin-1').read()
        if re.search(r'^\s+(DELETE|NEW)\b.*\bd3:88\b', txt, re.M) or re.search(r'^\s+GIVE d3:88\b', txt, re.M):
            out.append(path)
    return out


def carica_personaggi():
    p = {x['id']: x for x in json.load(open(DATI + '/personaggi.json'))}
    a = {x['id']: x for x in json.load(open(DATI + '/album.json'))}
    return p, a


def mondi(lst, pers):
    stock = [o['o'] for o in pers.get(lst.npc, {}).get('porta', [])]
    wts = sorted(lst.work_consts | {144}) if lst.work_consts else [144]
    if lst.work_consts:
        wts.append(0)  # un lavoro qualunque che il dialogo non nomina
    out = []
    for wt in wts:
        base = dict(npc=lst.npc, worktype=wt, npc_stock=stock, party=(1, 2))
        out.append(('base', wt, World(**base)))
        out.append(('oggetti', wt, World(items_all=True, **base)))
        out.append(('solo', wt, World(**dict(base, party=(1,)))))
        out.append(('colletta', wt, World(gold={1: 5, 2: 200, 3: 200, 4: 200}, items_all=True, **dict(base, party=(1, 2, 3, 4)))))
        out.append(('povero', wt, World(gold=0, items_all=True, **base)))
        if usa_karma(lst):
            out.append(('povero_karma10', wt, World(gold=0, karma=10, **base)))
        out.append(('flag_propri', wt, World(flags_self=0xff, items_all=True, **base)))
        out.append(('flag_altri', wt, World(flags_other=0xff, items_all=True, **base)))
        if usa_portata(lst):
            out.append(('poco_peso', wt, World(carry=15, **base)))
    return out


def usa_karma(lst):
    txt = open(lst.path, encoding='latin-1').read()
    return re.search(r'(^|\s)20 VAR\b', txt) is not None


def usa_portata(lst):
    """CANCARRY dentro un'assegnazione (un prezzo che dipende dal peso), non solo nei controlli."""
    txt = open(lst.path, encoding='latin-1').read()
    return re.search(r'^\s+ASSIGN .*CANCARRY', txt, re.M) is not None


MENU_RE = r'(?:^|\n)\s*\(?%d[.)]\s*([^\n]+)'


def voce_menu(prima, path):
    """La voce di un menu numerato scelta con l'ultimo numero dato (cercata nel testo stampato prima di quell'input)."""
    for i in range(len(path) - 1, max(-1, len(path) - 4), -1):
        x = path[i]
        if not x.isdigit() or x == '0':
            continue
        testo = prima.get(path[:i], '')
        m = re.findall(MENU_RE % int(x), testo)
        m = [v.strip().strip('"') for v in m if '[m' not in v and '$' not in v]
        if m:
            return m[-1]
    return None


def transazioni(lst, world, segments):
    party = set(world.party)
    out = []
    prima = {}
    for path, ev in segments:
        if path not in prima:
            prima[path] = ''.join(e[2] for e in ev if e[0] == 'text')
    for path, ev in segments:
        gold_out = defaultdict(int)
        gold_out_lines = []
        gold_in = 0
        gold_in_lines = []
        g_in, g_out, serv = [], [], []
        last_text = ''
        ctx = ''
        flags = []
        for e in ev:
            k = e[0]
            if k == 'text':
                last_text = e[2]
            elif k == 'flag':
                flags.append((e[2], e[3], e[4], e[1]))
            elif k == 'del':
                _, line, actor, obj, q, qty, have = e
                if actor in party:
                    if obj == GOLD:
                        take = min(qty, have)
                        if take > 0:
                            gold_out[actor] += take
                            gold_out_lines.append(line)
                            ctx = ctx or last_text
                    else:
                        g_out.append((obj, q, qty, line, 'del'))
            elif k == 'new':
                _, line, actor, obj, q, qty = e
                if actor in party:
                    if obj == GOLD:
                        if qty > 0:
                            gold_in += qty
                            gold_in_lines.append(line)
                    else:
                        g_in.append((obj, q, max(qty, 1), line, 'new'))
            elif k == 'give':
                _, line, obj, q, frm, to = e
                if to in party and frm not in party:
                    if obj == GOLD:
                        gold_in += 1
                        gold_in_lines.append(line)
                    else:
                        g_in.append((obj, q, 1, line, 'give'))
                elif frm in party and to not in party:
                    g_out.append((obj, q, 1, line, 'give'))
            elif k in SERVIZI:
                serv.append((k, e[1]))
        tot_out = sum(gold_out.values())
        dstr = [e[2] for e in ev if e[0] == 'dstr' and e[2]]
        dstr = dstr if len(set(dstr)) == 1 else []   # una sola stringa letta: e' il nome della merce
        menu = voce_menu(prima, path)
        if not tot_out and not gold_in:
            if serv:
                out.append(dict(tipo='gratis', path=path, serv=serv, g_in=g_in, g_out=g_out, oro=0,
                                payers=[], lines=[s[1] for s in serv], testo=last_text, flags=flags))
            continue
        out.append(dict(path=path, oro=tot_out, oro_in=gold_in, payers=sorted(gold_out.items()),
                        g_in=g_in, g_out=g_out, serv=serv, lines=sorted(set(gold_out_lines + gold_in_lines)),
                        testo=ctx or last_text, flags=flags, menu=menu, dstr=dstr[-1:] or None))
    return out


def classifica(t):
    if t.get('tipo') == 'gratis':
        return 'gratis'
    oro, oro_in = t['oro'], t.get('oro_in', 0)
    if oro and t['g_in'] and t['g_out']:
        return 'lavorazione'
    if oro and t['g_in']:
        return 'atto' if any(g[4] == 'give' for g in t['g_in']) else 'vende'
    if oro_in and t['g_out'] and not oro:
        return 'compra'
    if oro and t['serv']:
        return 'servizio'
    if oro_in and not oro:
        return 'paga'
    if oro and t['g_out']:
        return 'baratto'
    if oro and oro_in:
        return 'scambio_oro'
    return 'consulto'


CACHE = os.path.join(QUI, 'cache')
VERSIONE = '4'


def lavora_file(path):
    import pickle
    os.makedirs(CACHE, exist_ok=True)
    nome = os.path.basename(path)[:-4] + ('.mod' if path.startswith(MOD) else '') + '.pkl'
    cf = os.path.join(CACHE, nome)
    firma_f = (VERSIONE, os.path.getmtime(path), os.path.getmtime(os.path.join(QUI, 'interp.py')))
    if os.path.exists(cf):
        c = pickle.load(open(cf, 'rb'))
        if c[0] == firma_f:
            return c[1]
    r = _lavora_file(path)
    pickle.dump((firma_f, r), open(cf, 'wb'))
    return r


def _lavora_file(path):
    pers, _ = carica_personaggi()
    lst = Listing(path)
    res = []
    info_tot = []
    for nome, wt, w in mondi(lst, pers):
        t0 = time.time()
        segs, info = explore(lst, w, max_inputs=6, max_states=25000, max_steps_total=3000000)
        info['mondo'] = nome
        info['lavoro'] = wt
        info['secondi'] = round(time.time() - t0, 1)
        info_tot.append(info)
        for t in transazioni(lst, w, segs):
            t['mondo'] = nome
            t['lavoro'] = wt
            t['party'] = len(w.party)
            res.append(t)
    return path, lst.npc, lst.name, sorted(lst.work_consts), res, info_tot


# --- riduzione a voci ------------------------------------------------------------------------------------------

def firma(t, tipo):
    gi = tuple(sorted(set((g[0], g[1]) for g in t['g_in'])))
    go = tuple(sorted(set((g[0], g[1]) for g in t['g_out'])))
    sv = tuple(sorted(set(s[0] for s in t['serv'])))
    # senza merce (consulti, offerte, ricompense) la voce e' il punto del listato in cui si paga
    return (tipo, gi, go, sv, t.get('menu') if gi or go else (None if sv else min(t['lines'] or [0])))


def ultimo_numero(path):
    for x in reversed(path):
        if x.isdigit():
            return int(x)
    return None


def prezzo_di(tipo, ref, gi, go):
    """Il prezzo di una voce da un gruppo di osservazioni: fisso, al pezzo, a lotti, contrattato, offerta."""
    v = {}
    prezzi, qta, unit = [], [], []
    for o in ref:
        oro = o['oro'] if tipo not in ('compra', 'paga') else o['oro_in']
        q = sum(g[2] for g in o['g_in']) if tipo in ('vende', 'atto', 'lavorazione') else (
            sum(g[2] for g in o['g_out']) if tipo == 'compra' else 1)
        q = q or 1
        prezzi.append(oro)
        qta.append(q)
        unit.append(Fraction(oro, q))
    v['prezzi_visti'] = sorted(set(prezzi))
    v['qta_viste'] = sorted(set(qta))
    if not ref:
        return v
    if not gi and not go and len(set(prezzi)) > 2 and all(
            ultimo_numero(o['path']) == (o['oro'] or o.get('oro_in')) for o in ref):
        v['offerta'] = True
        return v
    us = sorted(set(unit))
    if len(set(qta)) > 1 or (max(qta) > 1 and tipo == 'compra'):
        # al pezzo (o a lotti); se c'e' un'eccezione (un pezzo in omaggio) vale il prezzo piu' frequente
        moda = max(set(unit), key=unit.count)
        b = min(qta)
        if moda.denominator == 1:
            v['prezzo'] = int(moda)
        elif (moda * b).denominator == 1:
            v['prezzo'] = int(moda * b)
            v['per'] = b
        if 'prezzo' in v:
            v['al_pezzo'] = True
            if len(us) > 1:
                v['_nota'] = ['a volte piu\' merce per lo stesso prezzo (omaggio): %s' % sorted(
                    set((p, q) for p, q in zip(prezzi, qta) if Fraction(p, q) != moda))[:3]]
        return v
    if len(set(prezzi)) == 1:
        v['prezzo'] = prezzi[0]
        if qta[0] > 1:
            v['per'] = qta[0]
        return v
    # piu' prezzi per la stessa merce: contrattazione se i piu' bassi arrivano dopo piu' «no»
    no = {}
    for p, o in zip(prezzi, ref):
        n = sum(1 for x in o['path'] if x == 'n')
        no[p] = min(no.get(p, 99), n)
    alto, basso = max(no), min(no)
    if no[basso] > no[alto]:
        v['prezzi'] = sorted(set(prezzi), reverse=True)
        v['contrattazione'] = True
    return v


def riduci(npc, trans):
    voci = defaultdict(list)
    for t in trans:
        tipo = classifica(t)
        voci[firma(t, tipo)].append(t)
    out = []
    for (tipo, gi, go, sv, _menu), obs in voci.items():
        v = dict(tipo=tipo, merce=[list(x) for x in gi], porta=[list(x) for x in go], servizi=list(sv))
        nota = []
        gruppi = {'senza': [o for o in obs if o['mondo'] in ('base', 'oggetti')],
                  'flag_propri': [o for o in obs if o['mondo'] == 'flag_propri'],
                  'flag_altri': [o for o in obs if o['mondo'] == 'flag_altri']}
        ref = gruppi['senza'] or gruppi['flag_propri'] or gruppi['flag_altri'] or obs
        pz = prezzo_di(tipo, ref, gi, go)
        v.update(pz)
        # un prezzo diverso quando il PNG ha un suo bit acceso (Budo: lo sconto della gilda)
        if gruppi['senza'] and gruppi['flag_propri']:
            pf = prezzo_di(tipo, gruppi['flag_propri'], gi, go)
            if pf.get('prezzo') is not None and pz.get('prezzo') is not None and pf['prezzo'] != pz['prezzo']:
                v['prezzo_con_bit'] = pf['prezzo']
                bits = sorted(set((f[0], f[1]) for o in obs for f in o.get('flags', []) if f[2]))
                nota.append('con un bit del PNG acceso: %d' % pf['prezzo'])
        # per persona: compagnia di uno contro quattro
        solo = [o for o in obs if o['mondo'] == 'solo']
        if solo and 'prezzo' in v and not v.get('al_pezzo'):
            p1 = set(o['oro'] for o in solo)
            if len(p1) == 1:
                p1 = p1.pop()
                if p1 and v['prezzo'] == 2 * p1:
                    v['prezzo'] = p1
                    v['per_persona'] = True
        # chi paga
        actors = set()
        colletta = False
        for o in obs:
            if len(o['payers']) > 1:
                colletta = True
            elif o['payers']:
                actors.add(o['payers'][0][0])
        if not actors:
            actors = set(a for o in obs for a, _ in o['payers'])
        if tipo not in ('compra', 'paga', 'gratis'):
            v['paga'] = 'avatar' if actors <= {1} else 'membro'
        if colletta:
            v['colletta'] = True
        # condizioni: in quali mondi e lavori compare
        v['mondi'] = sorted(set(o['mondo'] for o in obs))
        m = set(v['mondi'])
        if 'oggetti' in m and 'flag_propri' not in m and tipo != 'gratis':
            v['condizione'] = 'finche\' un bit del PNG e\' spento (una volta sola?)'
        elif m <= {'flag_altri'}:
            v['condizione'] = 'solo con un bit di un altro PNG acceso (un\'impresa)'
        elif 'oggetti' in m and 'base' not in m and tipo not in ('compra', 'gratis', 'lavorazione'):
            v['condizione'] = 'solo con un oggetto nella compagnia'
        porta_q = sorted(set(sum(g[2] for g in o['g_out']) for o in obs if o['g_out']))
        if porta_q:
            v['porta_qta'] = porta_q
        v['lavori'] = sorted(set(o['lavoro'] for o in obs))
        v['righe'] = sorted(set(l for o in obs for l in o['lines']) | set(g[3] for o in obs for g in o['g_in'] + o['g_out']))
        v['esempio'] = list(min((o['path'] for o in ref), key=len))
        v['testo'] = (ref[0]['testo'] or '')[:160]
        menus = [o.get('menu') for o in ref if o.get('menu')] or [o['dstr'][0] for o in ref if o.get('dstr')]
        if menus:
            v['menu'] = max(set(menus), key=menus.count)
        v['n'] = len(obs)
        if 'prezzo' not in v and not v.get('offerta') and not v.get('prezzi'):
            nota.append('prezzi diversi: %s' % v['prezzi_visti'][:8])
        v['nota'] = nota + v.pop('_nota', [])
        out.append(v)
    # una voce di colletta (solo nel mondo con poco oro) si fonde con la voce piena della stessa merce
    piene = {(v['tipo'], tuple(map(tuple, v['merce'])), tuple(v['servizi'])): v for v in out if 'colletta' not in v}
    fuse = []
    for v in out:
        if v.get('colletta'):
            k = (v['tipo'], tuple(map(tuple, v['merce'])), tuple(v['servizi']))
            if k in piene:
                piene[k]['colletta'] = True
                continue
        fuse.append(v)
    return fuse


# --- nomi, citta', orari ---------------------------------------------------------------------------------------

def nomi():
    n = json.load(open(DATI + '/nomi_oggetti.json'))
    inc = json.load(open(DATI + '/incantesimi.json'))['incantesimi']
    per_en = {s['nome_en']: s['nome'] for s in inc}
    # ORDINE_LIBRO di assets/incantesimi.js: qualita' = (cerchio - 1) * 16 + posto
    js = open(ROOT + '/mappa/web/assets/incantesimi.js', encoding='utf-8').read()
    m = re.search(r'var ORDINE_LIBRO = \{(.*?)\};', js, re.S)
    spell = {}
    for c, lista in re.findall(r'(\d): \[(.*?)\]', m.group(1)):
        for i, nm in enumerate(re.findall(r"'([^']*)'", lista)):
            en = {'Magic Lock': 'Lock', 'Mass Invisibility': 'Mass Invis'}.get(nm, nm)
            spell[(int(c) - 1) * 16 + i] = (int(c), per_en.get(nm) or per_en.get(en) or nm)
    return n, spell


def nome_merce(n, spell, obj, q):
    if obj == 58 and q in spell:
        c, nm = spell[q]
        return 'incantesimo «%s» (%d° cerchio)' % (nm, c)
    s = n.get(str(obj), ['?', '?'])[0]
    return s


def fasce(agenda, lavori_ok):
    """Fasce orarie dell'agenda (ora d'inizio, fine, lavoro, x, y, z, giorno). lavori_ok: None = sveglio."""
    voci = sorted(agenda, key=lambda a: (a[0], a[1]))
    if not voci:
        return []
    giorni = any(a[1] for a in voci)
    out = []
    if giorni:
        for a in voci:
            out.append(dict(da=a[0], giorno=a[1], lavoro=a[2], x=a[3], y=a[4], z=a[5]))
        return out
    for i, a in enumerate(voci):
        b = voci[(i + 1) % len(voci)]
        ok = (a[2] != 0x91) if lavori_ok is None else (a[2] in lavori_ok)
        if ok:
            f = dict(da=a[0], a=b[0], lavoro=[a[2]], x=a[3], y=a[4], z=a[5])
            if out and out[-1]['a'] == f['da'] and (out[-1]['x'], out[-1]['y'], out[-1]['z']) == (f['x'], f['y'], f['z']):
                out[-1]['a'] = f['a']
                out[-1]['lavoro'] += f['lavoro']
            else:
                out.append(f)
    # la fascia che finisce dove comincia la prima (attraverso la mezzanotte) si unisce
    if len(out) > 1 and out[-1]['a'] == out[0]['da'] and (out[-1]['x'], out[-1]['y']) == (out[0]['x'], out[0]['y']):
        out[0]['da'] = out[-1]['da']
        out[0]['lavoro'] = out[-1]['lavoro'] + out[0]['lavoro']
        out.pop()
    return out


def citta_di(alb, pers, luoghi, npc, banco):
    c = alb.get(npc, {}).get('citta')
    if c:
        return c, 'album'
    p = banco[0] if banco else pers.get(npc)
    if not p:
        return None, None
    best = min(luoghi, key=lambda l: (l['x'] - p['x']) ** 2 + (l['y'] - p['y']) ** 2 + (0 if l['z'] == p['z'] else 1e9))
    d = ((best['x'] - p['x']) ** 2 + (best['y'] - p['y']) ** 2) ** 0.5
    return '%s (vicino, %d caselle)' % (best['nome'], d), 'vicino'


def main():
    args = sys.argv[1:]
    files = dialoghi_con_oro()
    if args:
        files = [f for f in files if any(a in f for a in args)]
    t0 = time.time()
    risultati = []
    with Pool(int(os.environ.get('PROCESSI', '6'))) as pool:
        for r in pool.imap_unordered(lavora_file, files):
            risultati.append(r)
            print('fatto %s (%d/%d) %ds' % (os.path.basename(r[0]), len(risultati), len(files), time.time() - t0),
                  flush=True)
    risultati.sort(key=lambda r: os.path.basename(r[0]))
    pers, alb = carica_personaggi()
    luoghi = json.load(open(DATI + '/luoghi.json'))
    n, spell = nomi()
    botteghe = []
    for path, npc, name, wc, trans, info in risultati:
        voci = riduci(npc, trans)
        for v in voci:
            v['nomi'] = [nome_merce(n, spell, o, q) for o, q in v['merce']]
            v['nomi_porta'] = [nome_merce(n, spell, o, q) for o, q in v['porta']]
        lav = set()
        for v in voci:
            if v['tipo'] != 'gratis':
                lav |= set(v['lavori'])
        regola = 'sveglio'
        lavori_ok = None
        vietati = set()
        if wc:
            ok = lav - {0}
            if 0 not in lav and ok:
                regola = 'lavora'
                lavori_ok = ok
            else:
                vietati = set(wc) - lav          # lavori nominati dal dialogo in cui non vende
                if vietati:
                    regola = 'non_durante'
        ag = pers.get(npc, {}).get('agenda', [])
        banco = [f for f in fasce(ag, lavori_ok) if not set(f.get('lavoro', []) if isinstance(f.get('lavoro'), list) else [f.get('lavoro')]) & vietati]
        citta, fonte_c = citta_di(alb, pers, luoghi, npc, banco)
        botteghe.append(dict(png=npc, nome=name, dialogo=os.path.basename(path)[:-4],
                             mod=path.startswith(MOD), citta=citta, citta_fonte=fonte_c,
                             lavori_nel_dialogo=wc, regola=regola, lavori_vietati=sorted(vietati), banco=banco, voci=voci,
                             esplorazione=info))
    json.dump(dict(botteghe=botteghe, secondi=round(time.time() - t0)), open(QUI + '/proto.json', 'w'),
              ensure_ascii=False, indent=1)
    with open(QUI + '/voci.tsv', 'w') as f:
        f.write('png\tnome\tdialogo\ttipo\tmerce\tporta\tservizi\tprezzo\tdettaglio\tpaga\tlavori\tmondi\trighe\tnota\n')
        for b in botteghe:
            for v in b['voci']:
                det = []
                for k in ('al_pezzo', 'per_persona', 'offerta', 'colletta'):
                    if v.get(k):
                        det.append(k)
                if v.get('per'):
                    det.append('per %d' % v['per'])
                f.write('\t'.join(str(x) for x in [
                    b['png'], b['nome'], b['dialogo'], v['tipo'], '; '.join(v['nomi']), '; '.join(v['nomi_porta']),
                    ','.join(v['servizi']), v.get('prezzo', ''), ','.join(det), v.get('paga', ''),
                    ','.join(map(str, v['lavori'])), ','.join(v['mondi']),
                    ','.join(map(str, v['righe'][:6])), '; '.join(v['nota'])]) + '\n')
    print('dialoghi: %d, secondi: %d' % (len(botteghe), time.time() - t0))
    if args:
        for b in botteghe:
            print('==', b['png'], b['nome'], b['dialogo'], b['citta'], b['regola'], b['banco'])
            for v in b['voci']:
                print('  ', v['tipo'], v['nomi'], v['nomi_porta'], v['servizi'], 'prezzo', v.get('prezzo'),
                      {k: v[k] for k in ('al_pezzo', 'per', 'per_persona', 'offerta', 'colletta', 'paga') if k in v},
                      'visti', v['prezzi_visti'][:10], 'righe', v['righe'][:8], 'mondi', v['mondi'], v['lavori'],
                      'es', v['esempio'], v['nota'])
            for i in b['esplorazione']:
                if i['troncato'] and i['stati'] > 20000:
                    print('   troncato', i)


if __name__ == '__main__':
    main()
