#!/usr/bin/env python3
"""F6.3, collaudo ScummVM (copia di f62/col-scummvm/col_svm.py con le partite della F6.3; prima: F6.2, collaudo ScummVM (P-R5)): il sito di prova di ogni partita giocata in ScummVM, nel browser senza testa.

Le partite sono quelle di svm.sh (SCRATCH/sito_NOME, copie intere di mappa/web col privato/ scritto dal cronista vero
durante il gioco). Per ogni sito: php -S (router come il .htaccess, CSP di Apache, come f62/sito/col_f62.py) e chromium
senza testa via CDP; ai tre livelli di spoiler (0, 1, 2) il Diario (le righe 'reazione' dalla piu' recente, la battuta, la
tessera «Voci», il filtro, il nome di chi parla che porta alla Mappa), la scheda di ogni personaggio che ha parlato
(«Ti ha parlato di…» con le battute; con «Tutto» le altre col riassunto), gli Annali («Voci su di te N/18» e l'elenco)
e i Traguardi (i quattro della F6.2); la console di ogni pagina, gli avvisi di PHP, api.php?azione=reazioni e statistiche.
Le reazioni attese di ogni sito si leggono dalla cronaca (memoria 'reazioni') e si confrontano con ATTESE.

Uso: python3 col_svm.py SCRATCH_SVM [NOME...]   (di serie tutti quelli di ATTESE che ci sono; php su 127.0.0.1:8882,
CDP 9482; processi chiusi alla fine). Scrive esiti_col_svm.json accanto a questo file; esce con 1 se un controllo non torna.
"""
import asyncio
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import urllib.request

import websockets

QUI = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(sys.argv[1])
PORTA, CDP = 8892, 9492
BASE = 'http://127.0.0.1:%d' % PORTA
ATTESE = {
    'skara': ['R18', 'R19', 'R20', 'R21', 'R22', 'R23'],
    'comp': ['R24', 'R26', 'R25', 'R33', 'R27', 'R29', 'R28', 'R30'],
    'corte': ['R01', 'R02', 'R03', 'R04', 'R05', 'R06', 'R24', 'R27'],
    'mich': ['R21', 'R22', 'R23'],
    'wisp': ['R26'],
}
TRAGUARDI_F62 = {'skara': {'skara_brae_ricorda'}, 'comp': {'le_malelingue', 'un_gargoyle_a_corte'},
                 'corte': {'le_malelingue', 'un_gargoyle_a_corte'}}
CSP = "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'"
ROUTER = r"""<?php
$u = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
if (preg_match('#^/(privato|inc)(/|$)#', $u)) { http_response_code(403); echo 'vietato'; return true; }
header("Content-Security-Policy: %s");
return false;
""" % CSP
CONTROLLI = []


def controlla(ok, testo):
    CONTROLLI.append((bool(ok), testo))
    print('%s %s' % ('ok ' if ok else 'NO ', testo), flush=True)
    return bool(ok)


def piatto(t):
    return ' '.join(str(t or '').split())


def cronaca(sito):
    db = sqlite3.connect('file:%s/privato/cronaca.sqlite?mode=ro' % sito, uri=True)
    pid = db.execute('SELECT MAX(id) FROM partite WHERE unita_in IS NULL').fetchone()[0]
    out = {'partita': pid,
           'traguardi': sorted(r[0] for r in db.execute('SELECT traguardo FROM traguardi WHERE partita=?', (pid,))),
           'righe': [list(r) for r in db.execute('SELECT tipo, testo, rif FROM eventi WHERE partita=? ORDER BY id', (pid,))]}
    m = db.execute("SELECT valore FROM memoria WHERE partita=? AND chiave='reazioni'", (pid,)).fetchone()
    out['reazioni'] = json.loads(m[0]) if m else None
    db.close()
    return out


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
                self.errori.append('eccezione: ' + json.dumps(p.get('exceptionDetails', {}))[:800])
            elif metodo == 'Runtime.consoleAPICalled' and p.get('type') in ('error', 'assert', 'warning'):
                self.errori.append('console.%s: %s' % (p['type'], ' '.join(str(a.get('value', a.get('description', ''))) for a in p.get('args', []))[:800]))
            elif metodo == 'Log.entryAdded' and p.get('entry', {}).get('level') in ('error', 'warning'):
                e = p['entry']
                self.errori.append('log %s: %s %s' % (e.get('level'), e.get('text', ''), e.get('url', ''))[:800])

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

    async def foto(self, file):
        import base64
        r = await self.chiama('Page.captureScreenshot', format='png')
        open(file, 'wb').write(base64.b64decode(r['data']))


CRONACA_JS = ("(function(){var c=document.getElementById('cronaca'),f=document.getElementById('filtro-eventi');"
              "if(!c||!c.querySelector('li.evento')||!f||!f.querySelector('[data-tipo]'))return null;"
              "var r=[].map.call(c.querySelectorAll('li.evento-reazione'),function(x){return {testo:x.querySelector('.testo-evento').innerText,"
              "battuta:(x.querySelector('blockquote.battuta-reazione')||{}).innerText||'',"
              "chiave:[].map.call(x.querySelectorAll('a.parola-chiave'),function(a){return a.textContent+' '+a.getAttribute('href');}),"
              "icona:(x.querySelector('.icona-evento')||{}).title||''};});"
              "var filtri=[].map.call((f||document).querySelectorAll('[data-tipo]'),function(b){return b.dataset.tipo+':'+b.innerText.replace(/\\s+/g,' ');});"
              "return {reazioni:r, filtri:filtri};})()")
SCHEDA_JS = ("(function(){var n=document.getElementById('scheda-nome'),c=document.getElementById('scheda-corpo');"
             "if(!n||!c||n.textContent!==%s||!c.innerText.trim())return null;"
             "var s=[].filter.call(c.querySelectorAll('section'),function(x){var h=x.querySelector('h3');return h&&/^Ti ha parlato di/.test(h.textContent);})[0];"
             "var sa=[].filter.call(c.querySelectorAll('section'),function(x){var h=x.querySelector('h3');return h&&/^Che cosa sai di/.test(h.textContent);})[0];"
             "return {nome:n.textContent, parlato:s?s.innerText:null, sapere:sa?sa.innerText:null};})()")
SAPERE_JS = ("(function(){var d=document.getElementById('riquadro-sapere');if(!d)return null;var c=d.querySelector('.riquadro-corpo');"
             "if(!c||!/Abitanti conosciuti/.test(c.innerText))return null;return c.innerText;})()")
TRAGUARDI_JS = ("(function(){var g=document.getElementById('griglia');if(!g||!(g.querySelector('article.traguardo')||g.querySelector('p.vuoto'))||g.getAttribute('aria-busy')==='true')return null;"
                "return [].map.call(g.querySelectorAll('article.traguardo'),function(x){return x.className+' | '+x.innerText.replace(/\\s+/g,' ');});})()")


def imposta_spoiler(livello):
    req = urllib.request.Request(BASE + '/api.php?azione=impostazioni', data=json.dumps({'spoiler': livello}).encode(),
                                 headers={'Content-Type': 'application/json', 'X-Richiesta': 'u6mappa'})
    return json.loads(urllib.request.urlopen(req, timeout=10).read())


def api(azione, **par):
    q = '&'.join('%s=%s' % kv for kv in par.items())
    return json.loads(urllib.request.urlopen(BASE + '/api.php?azione=' + azione + ('&' + q if q else ''), timeout=20).read())


async def avvia_browser():
    profilo = os.path.join(S, 'profilo_col')
    shutil.rmtree(profilo, ignore_errors=True)
    log = open(os.path.join(S, 'chromium_col.log'), 'a')
    p = subprocess.Popen(['chromium', '--headless=new', '--remote-debugging-port=%d' % CDP, '--user-data-dir=' + profilo,
                          '--no-first-run', '--no-default-browser-check', '--disable-gpu', '--window-size=1280,900',
                          'about:blank'], stdout=log, stderr=log)
    for _ in range(100):
        try:
            lista = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % CDP, timeout=1))
            pagine = [x for x in lista if x.get('type') == 'page']
            if pagine:
                return p, pagine[0]['webSocketDebuggerUrl']
        except OSError:
            pass
        time.sleep(0.2)
    raise RuntimeError('chromium non risponde')


async def guarda(pg, nome, livello, reazioni, nomi, sentite, foto):
    imposta_spoiler(livello)
    esito = {}
    tag = '%s, livello %d' % (nome, livello)
    # Diario
    await pg.vai(BASE + '/diario.php')
    d = await pg.aspetta(CRONACA_JS, 25) or {}
    await asyncio.sleep(0.8)
    esito['diario'] = d
    controlla(not pg.errori, '%s, Diario: console pulita %s' % (tag, pg.errori))
    righe = d.get('reazioni', [])
    controlla([r['testo'] for r in righe] == [reazioni[k]['diario'] for k in reversed(sentite)],
              '%s, Diario: le righe delle reazioni, dalla piu\' recente (%d)' % (tag, len(righe)))
    controlla(all(piatto(r['battuta']) == piatto(reazioni[k]['battuta']) for r, k in zip(righe, reversed(sentite))),
              '%s, Diario: ogni riga ha la sua battuta' % tag)
    controlla(all(r['icona'] == 'Voci' for r in righe), '%s, Diario: tessera «Voci»' % tag)
    controlla(any(f.startswith('reazione:') and 'Voci' in f for f in d.get('filtri', [])), '%s, Diario: il filtro «Voci»' % tag)
    controlla(all(r['chiave'] and r['chiave'][0].startswith(reazioni[k]['nome'] + ' index.php?png=%d' % reazioni[k]['npc'])
                  for r, k in zip(righe, reversed(sentite))), '%s, Diario: il nome di chi parla porta alla Mappa' % tag)
    if foto:
        await pg.valuta("(function(){var e=document.querySelector('li.evento-reazione');if(e)e.scrollIntoView({block:'start'});return 1;})()")
        await asyncio.sleep(0.5)
        await pg.foto(os.path.join(foto, '%s_diario_%d.png' % (nome, livello)))
    # Personaggi
    esito['schede'] = {}
    for n in sorted({reazioni[k]['npc'] for k in sentite}):
        await pg.vai(BASE + '/personaggi.php#png=%d' % n)
        r = await pg.aspetta(SCHEDA_JS % json.dumps(nomi[n]), 25) or {'errore': 'scheda non aperta'}
        await asyncio.sleep(0.5)
        esito['schede'][n] = r
        controlla(not pg.errori and 'errore' not in r, '%s, scheda %s: aperta, console pulita %s' % (tag, nomi[n], pg.errori))
        sue = [k for k in reazioni if reazioni[k]['npc'] == n]
        dette = [k for k in sue if k in sentite]
        testo = piatto(r.get('parlato'))
        controlla(testo and all(piatto(reazioni[k]['battuta']) in testo for k in dette),
                  '%s, %s: «Ti ha parlato di…» con le battute di %s' % (tag, nomi[n], dette))
        altre = [k for k in sue if k not in sentite and reazioni[k].get('alternativa') not in sentite]
        if livello < 2:
            controlla(all(reazioni[k]['riassunto'] not in testo for k in altre), '%s, %s: niente reazioni non sentite (%s)' % (tag, nomi[n], altre))
        elif altre:
            controlla(all(reazioni[k]['riassunto'] in testo for k in altre) and all(piatto(reazioni[k]['battuta'])[:40] not in testo for k in altre),
                      '%s, %s: le non sentite col riassunto, senza battuta (%s)' % (tag, nomi[n], altre))
        if foto and livello == 1:
            await pg.valuta("(function(){var s=[].filter.call(document.querySelectorAll('#scheda-corpo section'),function(x){"
                            "var h=x.querySelector('h3');return h&&/^Ti ha parlato/.test(h.textContent);});"
                            "if(s.length)s[0].scrollIntoView({block:'center'});return 1;})()")
            await asyncio.sleep(0.5)
            await pg.foto(os.path.join(foto, '%s_scheda_%d_%d.png' % (nome, n, livello)))
    # Annali
    await pg.vai(BASE + '/statistiche.php#riquadro-sapere')
    t = await pg.aspetta(SAPERE_JS, 30) or ''
    await asyncio.sleep(1.0)
    esito['annali'] = t
    controlla(not pg.errori, '%s, Annali: console pulita %s' % (tag, pg.errori))
    voci = len({(reazioni[k]['npc'], reazioni[k]['bit']) for k in reazioni})
    controlla(re.search(r'Voci su di te\s*%d/%d' % (len(sentite), voci), t), '%s, Annali: «Voci su di te %d/%d»' % (tag, len(sentite), voci))
    controlla(all(reazioni[k]['argomento'] in t for k in sentite), '%s, Annali: le voci sentite elencate' % tag)
    non = [k for k in reazioni if k not in sentite and reazioni[k].get('alternativa') not in sentite]
    if livello < 2:
        controlla(not any(reazioni[k]['riassunto'] in t for k in non), '%s, Annali: nessun riassunto delle non sentite' % tag)
    else:
        controlla(all(reazioni[k]['riassunto'] in t for k in non), '%s, Annali: le non sentite col riassunto' % tag)
    if foto:
        await pg.valuta("(function(){var e=document.getElementById('riquadro-sapere');if(e)e.scrollIntoView({block:'start'});return 1;})()")
        await asyncio.sleep(0.5)
        await pg.foto(os.path.join(foto, '%s_annali_%d.png' % (nome, livello)))
    # Traguardi
    await pg.vai(BASE + '/traguardi.php')
    g = await pg.aspetta(TRAGUARDI_JS, 25) or []
    await asyncio.sleep(0.8)
    esito['traguardi'] = [x for x in g if any(k in x for k in ('Sulla bocca', 'malelingue', 'gargoyle a corte', 'Skara Brae ricorda'))]
    controlla(not pg.errori, '%s, Traguardi: console pulita %s' % (tag, pg.errori))
    return esito


async def principale():
    nomi_siti = [a for a in sys.argv[2:] if not a.startswith('--')] or [n for n in ATTESE if os.path.isdir(os.path.join(S, 'sito_' + n))]
    foto = os.path.join(QUI, 'schermate', 'sito') if '--foto' in sys.argv else None
    if foto:
        os.makedirs(foto, exist_ok=True)
    router = os.path.join(S, 'router_col.php')
    open(router, 'w').write(ROUTER)
    esiti = {}
    for nome in nomi_siti:
        sito = os.path.join(S, 'sito_' + nome)
        reazioni = {r['id']: r for r in json.load(open(os.path.join(sito, 'dati', 'reazioni.json'), encoding='utf-8'))['reazioni']}
        album = json.load(open(os.path.join(sito, 'dati', 'album.json'), encoding='utf-8'))
        nomi = {p['id']: p.get('nome') for p in album}
        cr = cronaca(sito)
        sentite = ATTESE[nome]
        esiti[nome] = {'cronaca': cr}
        controlla([r for t, _, r in cr['righe'] if t == 'reazione'] == sentite, '%s: cronaca, una riga per reazione, in ordine %s' % (nome, sentite))
        controlla(cr['reazioni'] == sentite, '%s: memoria reazioni %s' % (nome, cr['reazioni']))
        for t in TRAGUARDI_F62.get(nome, set()):
            controlla(t in cr['traguardi'], '%s: traguardo %s' % (nome, t))
        phplog = os.path.join(S, 'php_col_%s.log' % nome)
        php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % PORTA, '-t', sito, router], stdout=open(phplog, 'w'),
                               stderr=subprocess.STDOUT, env=dict(os.environ, PHP_CLI_SERVER_WORKERS='4'))
        chromium = None
        try:
            time.sleep(1)
            a = api('reazioni', partita=cr['partita'])
            esiti[nome]['api_reazioni'] = a
            controlla([x['id'] for x in a.get('reazioni', [])] == sentite and all(x.get('gioco') for x in a['reazioni']),
                      '%s: api reazioni, con quando' % nome)
            s = api('statistiche', partita=cr['partita'])
            controlla(s.get('reazioni') == sentite, '%s: api statistiche, reazioni della partita' % nome)
            chromium, ws_url = await avvia_browser()
            async with websockets.connect(ws_url, max_size=2 ** 26) as ws:
                pg = Pagina(ws)
                await pg.avvia()
                for livello in (0, 1, 2):
                    esiti[nome]['livello_%d' % livello] = await guarda(pg, nome, livello, reazioni, nomi, sentite, foto)
            imposta_spoiler(1)
        finally:
            for p in (php, chromium):
                if p:
                    p.terminate()
                    try:
                        p.wait(10)
                    except subprocess.TimeoutExpired:
                        p.kill()
        avvisi = [r for r in open(phplog, encoding='utf-8', errors='replace') if re.search(r'PHP (Warning|Notice|Fatal|Deprecated)|Uncaught', r)]
        esiti[nome]['php'] = avvisi
        controlla(not avvisi, '%s: nessun avviso di PHP (%d)' % (nome, len(avvisi)))
    json.dump(esiti, open(os.path.join(QUI, 'esiti_col_svm_f63%s.json' % ('_' + '_'.join(nomi_siti) if len(nomi_siti) < 3 else '')), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    falliti = [t for ok, t in CONTROLLI if not ok]
    print('\n%d controlli, %d non tornano' % (len(CONTROLLI), len(falliti)))
    for t in falliti:
        print('  NO', t)
    return 1 if falliti else 0


if __name__ == '__main__':
    sys.exit(asyncio.get_event_loop().run_until_complete(principale()))
