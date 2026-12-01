#!/usr/bin/env python3
"""F6.6, i traguardi delle botteghe nella pagina Traguardi (traguardi.php), su una copia usa e getta del sito.

Copia mappa/web in SCRATCH/sito (le tessere per link, privato/ vuota), fa girare il cronista di oggi (mappa/cronista.py,
dentro questo processo, come il banco del cronista) su una partita ScummVM con gli scambi dei dialoghi nel registro:
sei armaioli su sette, i tredici bottegai di Britain, due atti, senza il bit della gilda; serve la copia
con php -S (router con la CSP di Apache) e apre traguardi.php in chromium senza testa (CDP) ai tre livelli di spoiler
(api.php, azione impostazioni). Controlla le nove carte: titolo, descrizione, il bollo «solo ScummVM» sui sei che lo
sono e non sugli altri tre, la barra 6/7 di «Cliente di ogni armaiolo» e 2/4 della flotta, gli sbloccati, cio' che
ogni livello nasconde («Lo sconto dei soci» velato con «Prudente» e assente con «Nessuno», «Mercante di lana» solo con
«Tutto»), la categoria Economia, nessun errore nella console. Dopo il collaudo (9/10/2026, sera) «Lo sconto dei soci» e'
il solo bit 7 di Budo, DOS+SVM (D41 a): la partita qui non accende il bit, perche' la carta resti da velare e da
nascondere; lo sblocco col bit lo provano il banco del cronista e f6/prove/f66/fix-traguardi/col_pagina_fix.py.

Uso: python3 col_traguardi_f66.py SCRATCH   (php 127.0.0.1:8966, CDP 9566; i processi si chiudono alla fine).
Scrive esiti_col.json accanto a questo file. Esce con 1 se un controllo non torna.
"""
import asyncio
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

import websockets

QUI = os.path.dirname(os.path.abspath(__file__))
U6 = os.path.abspath(os.path.join(QUI, *['..'] * 7))
MAPPA = os.path.join(U6, 'mappa')
WEB = os.path.join(MAPPA, 'web')
sys.path.insert(0, MAPPA)
import cronista as C            # noqa: E402

S = os.path.abspath(sys.argv[1])
PORTA, CDP = 8966, 9566
BASE = 'http://127.0.0.1:%d' % PORTA
CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; "
       "connect-src 'self'; frame-ancestors 'none'")
ROUTER = r"""<?php
$u = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
if (preg_match('#^/(privato|inc)(/|$)#', $u)) { http_response_code(403); echo 'vietato'; return true; }
header("Content-Security-Policy: %s");
return false;
""" % CSP
NOVE = json.load(open(os.path.join(WEB, 'dati', 'traguardi_nuovi.json'), encoding='utf-8'))
NOVE = {t['id']: t for t in NOVE if t.get('fonte') == 'traguardi_verificati.md §7.1'}
ARMAIOLI = [18, 44, 57, 71, 79, 120, 152]
BRITAIN = [15, 16, 17, 18, 20, 22, 23, 25, 26, 27, 28, 29, 30]
CONTROLLI = []


def controlla(ok, testo):
    CONTROLLI.append((bool(ok), testo))
    print('%s %s' % ('ok ' if ok else 'NO ', testo), flush=True)
    return bool(ok)


# ----- la copia e la partita -------------------------------------------------------------------------------------------
def prepara():
    d = os.path.join(S, 'sito')
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(WEB, d, ignore=shutil.ignore_patterns('tessere'), symlinks=True)
    os.symlink(os.path.join(WEB, 'tessere'), os.path.join(d, 'tessere'))
    for x in os.listdir(os.path.join(d, 'privato')):
        if x != '.htaccess':
            p = os.path.join(d, 'privato', x)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    for sub in ('appunti', 'telemetria'):
        os.makedirs(os.path.join(d, 'privato', sub), exist_ok=True)
    with open(os.path.join(S, 'router.php'), 'w') as f:
        f.write(ROUTER)
    return d


def stato(flag, ora, inv=()):
    b = bytearray(256)
    for n, v in {5: 1, 2: 1, 3: 1, 4: 1, **flag}.items():
        b[n] |= v
    comp = [{'n': 1, 'nome': 'Collaudo', 'x': 307, 'y': 352, 'z': 0, 'liv': 3, 'pf': 90, 'pfmax': 90, 'esp': 370,
             'for': 23, 'des': 17, 'int': 16, 'pm': 32, 'pmmax': 32, 'stato': 0, 'obj': 410}]
    for n, nm in ((2, 'Dupre'), (3, 'Shamino'), (4, 'Iolo')):
        comp.append({'n': n, 'nome': nm, 'x': 307, 'y': 352, 'z': 0, 'liv': 3, 'pf': 80, 'pfmax': 80, 'esp': 300,
                     'for': 20, 'des': 20, 'int': 15, 'pm': 0, 'pmmax': 0, 'stato': 0, 'obj': 410})
    return {'motore': 'ScummVM', 'x': 307, 'y': 352, 'z': 0, 'ora': ora, 'data': '7-05-0161', 'karma': 81,
            'nome': 'Collaudo', 'quest': 0, 'gargoyle': 0, 'veicolo': 0, 'alcol': 0, 'riposo': 0, 'finale': 0,
            'ritratto': 6, 'compagnia': comp, 'caduti': [], 'flag': b.hex(), 'timer': [0] * 16,
            'pietre': [list(p) for p in C.PIETRE_INIZIALI], 'inventario': [list(o) for o in inv], 'morti_sessione': 0,
            'caricamenti': 1, 'nuova': 0, 'libro': []}


T = [time.time()]


def scrivi(sito, s):
    p = os.path.join(sito, 'privato', 'vivo.json')
    json.dump(s, open(p + '.tmp', 'w', encoding='utf-8'), ensure_ascii=False)
    os.replace(p + '.tmp', p)
    T[0] = max(T[0] + 0.01, time.time())
    os.utime(p, (T[0], T[0]))
    return T[0]


def segmento(sito, eventi, t, ora):
    gm = C.minuti_di_gioco({'data': '7-05-0161', 'ora': ora})
    righe = [{'testata': 1, 'motore': 'ScummVM', 's': 'SCOL66', 'avatar': 'Collaudo', 'gm': gm, 'r': 1}]
    for n, ev in enumerate(eventi, 1):
        righe.append(dict({'n': n, 'ms': 1000 * n, 'gm': gm, 'x': 307, 'y': 352, 'z': 0, 'r': 1}, **ev))
    p = os.path.join(sito, 'privato', 'telemetria', 'SEG-SCOL66-000001.jsonl')
    with open(p, 'w', encoding='utf-8') as f:
        f.write('\n'.join(json.dumps(x) for x in righe) + '\n')
    os.utime(p, (t - 0.5, t - 0.5))


def partita(sito):
    c = C.Cronista(sito)
    scrivi(sito, stato({}, '10:00'))
    c.giro()
    t = scrivi(sito, stato({}, '10:01'))
    c.giro()
    ev = [{'t': 'caricamento', 'slot': 1}]
    for p in ARMAIOLI[:-1]:
        ev += [{'t': 'scambio', 'op': 'tolto', 'png': p, 'a': 1, 'obj': 88, 'q': 0, 'qta': 5},
               {'t': 'scambio', 'op': 'nuovo', 'png': p, 'a': 1, 'obj': 38, 'q': 0, 'qta': 1}]
    segmento(sito, ev, t, '10:01')
    bit = {p: 1 for p in BRITAIN}          # senza il bit 7 di Budo: socio_della_gilda resta da velare e da nascondere
    scrivi(sito, stato(bit, '10:20', inv=[[149, 1, 0, 1, 0], [149, 128, 0, 1, 0]]))
    c.giro()
    sbl = {r[0] for r in c.db.execute('SELECT traguardo FROM traguardi WHERE partita=?', (c.partita,))}
    av = c.mem.get('avanzamento') or {}
    c.db.close()
    return sbl, av


# ----- il browser ------------------------------------------------------------------------------------------------------
class Pagina:
    def __init__(self, ws):
        self.ws, self.n, self.attese, self.errori = ws, 0, {}, []

    async def avvia(self):
        self.compito = asyncio.ensure_future(self.leggi())
        for m in ('Runtime.enable', 'Log.enable', 'Page.enable'):
            await self.chiama(m)

    async def leggi(self):
        async for m in self.ws:
            d = json.loads(m)
            if 'id' in d and d['id'] in self.attese:
                self.attese.pop(d['id']).set_result(d)
                continue
            metodo, p = d.get('method'), d.get('params', {})
            if metodo == 'Runtime.exceptionThrown':
                self.errori.append('eccezione: ' + json.dumps(p.get('exceptionDetails', {}))[:600])
            elif metodo == 'Runtime.consoleAPICalled' and p.get('type') in ('error', 'assert', 'warning'):
                self.errori.append('console.%s: %s' % (p['type'], ' '.join(
                    str(a.get('value', a.get('description', ''))) for a in p.get('args', []))[:600]))
            elif metodo == 'Log.entryAdded' and p.get('entry', {}).get('level') in ('error', 'warning'):
                e = p['entry']
                self.errori.append('log %s: %s %s' % (e.get('level'), e.get('text', ''), e.get('url', ''))[:600])

    async def chiama(self, metodo, **par):
        self.n += 1
        f = asyncio.get_event_loop().create_future()
        self.attese[self.n] = f
        await self.ws.send(json.dumps({'id': self.n, 'method': metodo, 'params': par}))
        r = await asyncio.wait_for(f, 60)
        if 'error' in r:
            raise RuntimeError('%s: %s' % (metodo, r['error']))
        return r.get('result', {})

    async def valuta(self, js):
        r = await self.chiama('Runtime.evaluate', expression=js, returnByValue=True, awaitPromise=True)
        if r.get('exceptionDetails'):
            raise RuntimeError('valuta: ' + json.dumps(r['exceptionDetails'])[:400])
        return r['result'].get('value')

    async def aspetta(self, js, tempo=20.0):
        fine = time.monotonic() + tempo
        while time.monotonic() < fine:
            try:
                v = await self.valuta(js)
            except RuntimeError:
                v = None
            if v:
                return v
            await asyncio.sleep(0.2)
        return None

    async def vai(self, url):
        self.errori = []
        await self.chiama('Page.navigate', url=url)
        await self.aspetta("document.readyState === 'complete'")


CARTE = """(function(){return [].map.call(document.querySelectorAll('#griglia article.traguardo'),function(a){
  var q=function(s){var e=a.querySelector(s);return e?e.textContent.replace(/\\s+/g,' ').trim():'';};
  return {titolo:q('h3'),descrizione:q('p.descrizione'),bolli:[].map.call(a.querySelectorAll('.bollo'),function(b){
    return b.textContent.trim();}),numero:q('.contatore .numero'),categoria:q('.nome-categoria'),
    sbloccato:a.classList.contains('sbloccato'),segreto:a.classList.contains('segreto')};});})()"""


def imposta_spoiler(livello):
    req = urllib.request.Request(BASE + '/api.php?azione=impostazioni', data=json.dumps({'spoiler': livello}).encode(),
                                 headers={'Content-Type': 'application/json', 'X-Richiesta': 'u6mappa'})
    return json.loads(urllib.request.urlopen(req, timeout=10).read())


async def avvia_browser():
    profilo = os.path.join(S, 'profilo')
    shutil.rmtree(profilo, ignore_errors=True)
    log = open(os.path.join(S, 'chromium.log'), 'a')
    p = subprocess.Popen(['chromium', '--headless=new', '--remote-debugging-port=%d' % CDP, '--user-data-dir=' + profilo,
                          '--no-first-run', '--no-default-browser-check', '--disable-gpu', '--window-size=1280,900',
                          'about:blank'], stdout=log, stderr=log)
    for _ in range(600):
        try:
            lista = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % CDP, timeout=1))
            pagine = [x for x in lista if x.get('type') == 'page']
            if pagine:
                return p, pagine[0]['webSocketDebuggerUrl']
        except OSError:
            pass
        time.sleep(0.2)
    p.terminate()
    p.wait(20)
    raise RuntimeError('chromium non risponde')


async def pagina_traguardi(pg, livello):
    r = imposta_spoiler(livello)
    g = json.loads(urllib.request.urlopen(BASE + '/api.php?azione=impostazioni', timeout=10).read())
    controlla(r.get('ok') is True and int(g.get('spoiler', -1)) == livello, 'spoiler %d impostato (%r, %r)' % (livello, r, g))
    await pg.vai(BASE + '/traguardi.php')
    await pg.aspetta("document.querySelectorAll('#griglia article.traguardo').length > 100", 30)
    await asyncio.sleep(1.0)
    carte = await pg.valuta(CARTE) or []
    return {c['titolo']: c for c in carte}, list(pg.errori)


async def nel_browser(sbl):
    php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % PORTA, '-t', os.path.join(S, 'sito'), os.path.join(S, 'router.php')],
                           stdout=open(os.path.join(S, 'php.log'), 'a'), stderr=subprocess.STDOUT)
    chromium = None
    esiti = {}
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(BASE + '/api.php?azione=impostazioni', timeout=1)
                break
            except OSError:
                time.sleep(0.1)
        chromium, ws_url = await avvia_browser()
        async with websockets.connect(ws_url, max_size=2 ** 26) as ws:
            pg = Pagina(ws)
            await pg.avvia()
            for livello in (2, 1, 0):
                carte, errori = await pagina_traguardi(pg, livello)
                esiti[livello] = {'carte': {t['titolo']: carte.get(t['titolo']) for t in NOVE.values()}, 'errori': errori}
                controlla(not errori, 'spoiler %d: nessun errore nella console%s' % (livello, ': %s' % errori[:3] if errori else ''))
                controlla(len(carte) > 100, 'spoiler %d: %d carte nella griglia' % (livello, len(carte)))
                for tid, t in NOVE.items():
                    c = carte.get(t['titolo'])
                    solo = t['motore'] == 'SVM'
                    nascosta = (t['spoiler'] > livello or (livello == 0 and t['segreto'])) and tid not in sbl
                    if nascosta:
                        controlla(c is None and t['descrizione'] not in json.dumps(carte, ensure_ascii=False),
                                  'spoiler %d: %s non si vede' % (livello, tid))
                        continue
                    if not controlla(c, 'spoiler %d: la carta di %s' % (livello, tid)):
                        continue
                    velata = t['spoiler'] > 0 and livello < 2 and tid not in sbl
                    if velata:
                        controlla(t['descrizione'] not in c['descrizione'] and 'Anticipa' in c['descrizione'],
                                  'spoiler %d: %s velata («%s»)' % (livello, tid, c['descrizione'][:60]))
                    else:
                        controlla(c['descrizione'] == t['descrizione'], 'spoiler %d: %s, la descrizione' % (livello, tid))
                    controlla(('solo ScummVM' in c['bolli']) == solo, 'spoiler %d: %s, bolli %s' % (livello, tid, c['bolli']))
                    controlla(c['categoria'] == 'Economia' or 'conom' in c['categoria'],
                              'spoiler %d: %s nella categoria «%s»' % (livello, tid, c['categoria']))
                    controlla(c['sbloccato'] == (tid in sbl), 'spoiler %d: %s sbloccato %s' % (livello, tid, c['sbloccato']))
                    if tid == 'ogni_armaiolo':
                        controlla(c['numero'].replace('​', '') == '6/7', 'spoiler %d: la barra di ogni_armaiolo «%s»'
                                  % (livello, c['numero']))
                    if tid == 'flotta_di_britannia':
                        controlla(c['numero'].replace('​', '') == '2/4', 'spoiler %d: la barra della flotta «%s»'
                                  % (livello, c['numero']))
    finally:
        for p in (php, chromium):
            if p is not None:
                p.terminate()
                try:
                    p.wait(20)
                except subprocess.TimeoutExpired:
                    p.kill()
    return esiti


def main():
    os.makedirs(S, exist_ok=True)
    sito = prepara()
    sbl, av = partita(sito)
    controlla(sbl & set(NOVE) == {'mercato_di_britain'} and 'collega_di_gilda' not in sbl,
              'il cronista ha sbloccato mercato_di_britain, non socio_della_gilda ne\' collega_di_gilda (senza il bit 7): %s'
              % sorted(sbl & set(NOVE)))
    controlla(av.get('ogni_armaiolo') == [6, 7] and av.get('flotta_di_britannia') == [2, 4],
              'avanzamento %s, %s' % (av.get('ogni_armaiolo'), av.get('flotta_di_britannia')))
    esiti = asyncio.get_event_loop().run_until_complete(nel_browser(sbl & set(NOVE)))
    buoni = sum(1 for x, _ in CONTROLLI if x)
    print('\n%d controlli su %d' % (buoni, len(CONTROLLI)))
    json.dump({'controlli': CONTROLLI, 'esiti': esiti}, open(os.path.join(QUI, 'esiti_col.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    return 0 if buoni == len(CONTROLLI) else 1


if __name__ == '__main__':
    sys.exit(main())
