#!/usr/bin/env python3
"""F6.6, le pagine delle botteghe: il banco comune alle prove (9/10/2026; nato da f6/prove/f64/sito/col_f64.py).

Una copia usa e getta di mappa/web in SCRATCH (tessere collegate, privato/ vuota, dati/botteghe.json quello dato), servita
con php -S e un router che nega privato/ e inc/ come il .htaccess e aggiunge la CSP di Apache; il cronista e i suoi
moduli copiati in SCRATCH/cronista (cosi' un ritocco a meta' di mappa/cronista.py, che la F6.7 tocca in parallelo, non
ferma le prove: si copia la versione di prima_f66_f67/ se quella di mappa/ e' diversa), lanciato con --sito <copia>
--una-volta su stati scritti in privato/vivo.json; chromium senza testa via CDP.
"""
import asyncio
import base64
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
import urllib.request

import websockets

U6 = '/data/claude/ultima6'
MAPPA = U6 + '/mappa'
WEB = MAPPA + '/web'
PRIMA = MAPPA + '/studio/_lavoro/f6/prima_f66_f67/mappa'
MODULI = ['cronista.py', 'telemetria.py', 'archivio.py', 'registro.py', 'aggregati.py', 'ritratti.py', 'salvataggi.py']
CSP = "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'"
ROUTER = r"""<?php
$u = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
if (preg_match('#^/(privato|inc)(/|$)#', $u)) { http_response_code(403); echo 'vietato'; return true; }
header("Content-Security-Policy: %s");
return false;
""" % CSP
PIETRE = [(935, 262, 0), (503, 358, 0), (159, 942, 0), (295, 38, 0), (831, 166, 0), (327, 822, 0), (175, 488, 0),
          (649, 594, 0)]


class Banco:
    def __init__(self, scratch, porta, cdp, botteghe=None, web=WEB):
        self.s = os.path.abspath(scratch)
        self.porta, self.cdp = porta, cdp
        self.base = 'http://127.0.0.1:%d' % porta
        self.botteghe = botteghe
        self.web = web
        self.sito = os.path.join(self.s, 'sito')
        self.php = self.chromium = None
        self.t0 = time.time()
        self.cronista = os.path.join(self.s, 'cronista', 'cronista.py')

    # ----- sito, php, cronista ------------------------------------------------------------------------------------
    def prepara(self):
        d = self.sito
        shutil.rmtree(d, ignore_errors=True)
        shutil.copytree(self.web, d, ignore=shutil.ignore_patterns('tessere'), symlinks=True)
        os.symlink(WEB + '/tessere', d + '/tessere')
        for x in os.listdir(d + '/privato'):
            if x != '.htaccess':
                p = os.path.join(d, 'privato', x)
                shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
        os.makedirs(d + '/privato/appunti', exist_ok=True)
        if self.botteghe:
            shutil.copy(self.botteghe, os.path.join(d, 'dati', 'botteghe.json'))
        c = os.path.join(self.s, 'cronista')
        shutil.rmtree(c, ignore_errors=True)
        os.makedirs(c)
        for m in MODULI:
            sorgente = os.path.join(MAPPA, m)
            if m == 'cronista.py' and os.path.exists(os.path.join(PRIMA, m)):
                sorgente = os.path.join(PRIMA, m)
            shutil.copy(sorgente, os.path.join(c, m))
        return d

    def avvia_php(self):
        router = os.path.join(self.s, 'router.php')
        open(router, 'w').write(ROUTER)
        self.phplog = os.path.join(self.s, 'php.log')
        open(self.phplog, 'w').close()
        self.php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % self.porta, '-t', self.sito, router],
                                    stdout=open(self.phplog, 'a'), stderr=subprocess.STDOUT,
                                    env=dict(os.environ, PHP_CLI_SERVER_WORKERS='4'))
        time.sleep(1)

    def avvisi_php(self):
        import re
        return [r for r in open(self.phplog, encoding='utf-8', errors='replace')
                if re.search(r'PHP (Warning|Notice|Fatal|Deprecated)|Uncaught', r)]

    def giro(self):
        r = subprocess.run([sys.executable, self.cronista, '--sito', self.sito, '--una-volta'], capture_output=True, text=True,
                           timeout=120)
        if r.returncode != 0 or 'Traceback' in r.stderr:
            raise RuntimeError('cronista: rc %d %s' % (r.returncode, r.stderr[-800:]))
        return r

    def scrivi_vivo(self, s):
        tmp = os.path.join(self.sito, 'privato', 'vivo.json.tmp')
        json.dump(s, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False)
        p = os.path.join(self.sito, 'privato', 'vivo.json')
        os.replace(tmp, p)
        self.t0 = max(self.t0 + 1, time.time())
        os.utime(p, (self.t0, self.t0))
        return self.giro()

    def db(self):
        return sqlite3.connect(os.path.join(self.sito, 'privato', 'cronaca.sqlite'))

    def partita(self):
        db = self.db()
        pid = db.execute('SELECT MAX(id) FROM partite WHERE unita_in IS NULL').fetchone()[0]
        db.close()
        return pid

    def spesa(self, partita, per_png):
        """Righe del libro mastro (cubo, metrica oro_speso, k1 il PNG) come le scriverebbe il cronista dagli scambi
        del registro di ScummVM: per le prove della pagina, non del cronista."""
        db = self.db()
        for png, monete in per_png.items():
            for lettura in ('storia', 'vissuto'):
                db.execute("INSERT OR REPLACE INTO conteggi (partita, ambito, sessione, lettura, metrica, k1, k2, n, somma) "
                           "VALUES (?, 'partita', 0, ?, 'oro_speso', ?, '1', 1, ?)", (partita, lettura, str(png), monete))
        db.commit()
        db.close()

    def imposta_spoiler(self, livello):
        req = urllib.request.Request(self.base + '/api.php?azione=impostazioni', data=json.dumps({'spoiler': livello}).encode(),
                                     headers={'Content-Type': 'application/json', 'X-Richiesta': 'u6mappa'})
        return json.loads(urllib.request.urlopen(req, timeout=10).read())

    def api(self, azione, **par):
        q = '&'.join('%s=%s' % kv for kv in par.items())
        return json.loads(urllib.request.urlopen(self.base + '/api.php?azione=' + azione + ('&' + q if q else ''), timeout=20).read())

    # ----- chromium --------------------------------------------------------------------------------------------------
    async def avvia_browser(self, larghezza=1280, altezza=900):
        profilo = os.path.join(self.s, 'profilo')
        shutil.rmtree(profilo, ignore_errors=True)
        log = open(os.path.join(self.s, 'chromium.log'), 'a')
        self.chromium = subprocess.Popen(['chromium', '--headless=new', '--remote-debugging-port=%d' % self.cdp,
                                          '--user-data-dir=' + profilo, '--no-first-run', '--no-default-browser-check',
                                          '--disable-gpu', '--window-size=%d,%d' % (larghezza, altezza), 'about:blank'],
                                         stdout=log, stderr=log)
        for _ in range(100):
            try:
                lista = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % self.cdp, timeout=1))
                pagine = [x for x in lista if x.get('type') == 'page']
                if pagine:
                    return pagine[0]['webSocketDebuggerUrl']
            except OSError:
                pass
            time.sleep(0.2)
        raise RuntimeError('chromium non risponde')

    def chiudi(self):
        for p in (self.php, self.chromium):
            if p:
                p.terminate()
                try:
                    p.wait(10)
                except subprocess.TimeoutExpired:
                    p.kill()


def flag_hex(bit):
    b = bytearray(256)
    for n, v in (bit or {}).items():
        b[n] |= v
    return b.hex()


def stato(flag=None, ora='10:00', data='7-04-0161', karma=81, x=380, y=405, z=0, motore='ScummVM'):
    """Uno stato di vivo.json come lo scrivono il ponte e ScummVM; flag {png: byte} si somma a Lord British e ai tre
    compagni (bit 0)."""
    bit = {5: 0x01, 2: 0x01, 3: 0x01, 4: 0x01}
    for n, v in (flag or {}).items():
        bit[n] = bit.get(n, 0) | v
    comp = [{'n': 1, 'nome': 'Prova', 'x': x, 'y': y, 'z': z, 'liv': 3, 'pf': 90, 'pfmax': 90, 'esp': 370, 'for': 23,
             'des': 17, 'int': 16, 'pm': 32, 'pmmax': 32, 'stato': 0, 'obj': 410}]
    for n, nm in ((2, 'Dupre'), (3, 'Shamino'), (4, 'Iolo')):
        comp.append({'n': n, 'nome': nm, 'x': x, 'y': y, 'z': z, 'liv': 3, 'pf': 80, 'pfmax': 80, 'esp': 300,
                     'for': 20, 'des': 20, 'int': 15, 'pm': 0, 'pmmax': 0, 'stato': 0, 'obj': 410})
    s = {'motore': motore, 'x': x, 'y': y, 'z': z, 'ora': ora, 'data': data, 'karma': karma, 'nome': 'Prova', 'quest': 0,
         'gargoyle': 0, 'veicolo': 0, 'alcol': 0, 'riposo': 0, 'finale': 0, 'ritratto': 6, 'compagnia': comp,
         'caduti': [], 'flag': flag_hex(bit), 'timer': [0] * 16, 'pietre': [list(p) for p in PIETRE], 'inventario': []}
    if motore == 'ScummVM':
        s.update({'morti_sessione': 0, 'caricamenti': 1, 'nuova': 0, 'libro': []})
    return s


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
        # prima una pagina vuota: un indirizzo che cambia solo nell'ancora (#n15, #png=110) non ricaricherebbe la pagina
        await self.chiama('Page.navigate', url='about:blank')
        await self.aspetta("location.href === 'about:blank' && document.readyState === 'complete'", 5)
        self.errori = []
        await self.chiama('Page.navigate', url=url)
        await self.aspetta("document.readyState === 'complete'")

    async def misura(self, larghezza, altezza, telefono=False, densita=1):
        await self.chiama('Emulation.setDeviceMetricsOverride', width=larghezza, height=altezza, deviceScaleFactor=densita,
                          mobile=telefono)

    async def scatta(self, file, intera=False):
        par = {'format': 'png'}
        if intera:
            par['captureBeyondViewport'] = True
        r = await self.chiama('Page.captureScreenshot', **par)
        os.makedirs(os.path.dirname(file), exist_ok=True)
        open(file, 'wb').write(base64.b64decode(r['data']))
