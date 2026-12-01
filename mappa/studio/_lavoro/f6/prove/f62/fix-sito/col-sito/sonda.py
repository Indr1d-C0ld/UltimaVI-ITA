#!/usr/bin/env python3
"""Sonda del verificatore (F6.2): serve con php -S il sito di prova SCRATCH/sito (lo prepara col_sito_f62.py), apre
chromium senza testa e valuta delle espressioni JS su delle pagine. Le richieste stanno in un file JSON:
  [{"spoiler": 0, "url": "/personaggi.php#png=5", "attesa": "<js che diventa vero>", "js": "<js da valutare>",
    "foto": "nome.png"}, ...]
Uso: python3 sonda.py SCRATCH RICHIESTE.json [USCITA.json]   (php 127.0.0.1:8884, CDP 9484; processi chiusi alla fine)
"""
import asyncio
import base64
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

import websockets

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
S = os.path.abspath(sys.argv[1])
PORTA, CDP = 8893, 9493
BASE = 'http://127.0.0.1:%d' % PORTA


def imposta_spoiler(livello):
    req = urllib.request.Request(BASE + '/api.php?azione=impostazioni', data=json.dumps({'spoiler': livello}).encode(),
                                 headers={'Content-Type': 'application/json', 'X-Richiesta': 'u6mappa'})
    return json.loads(urllib.request.urlopen(req, timeout=10).read())


async def principale():
    import col_sito_f62 as C          # Pagina e il router
    richieste = json.load(open(sys.argv[2], encoding='utf-8'))
    sito = os.path.join(S, 'sito')
    router = os.path.join(S, 'router.php')
    open(router, 'w').write(C.ROUTER)
    php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % PORTA, '-t', sito, router],
                           stdout=open(os.path.join(S, 'php_sonda.log'), 'a'), stderr=subprocess.STDOUT,
                           env=dict(os.environ, PHP_CLI_SERVER_WORKERS='4'))
    profilo = os.path.join(S, 'profilo_sonda')
    shutil.rmtree(profilo, ignore_errors=True)
    log = open(os.path.join(S, 'chromium_sonda.log'), 'a')
    cr = subprocess.Popen(['chromium', '--headless=new', '--remote-debugging-port=%d' % CDP, '--user-data-dir=' + profilo,
                           '--no-first-run', '--no-default-browser-check', '--disable-gpu', '--window-size=1280,900',
                           'about:blank'], stdout=log, stderr=log)
    uscita = []
    try:
        ws_url = None
        for _ in range(600):
            try:
                lista = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % CDP, timeout=1))
                pagine = [x for x in lista if x.get('type') == 'page']
                if pagine:
                    ws_url = pagine[0]['webSocketDebuggerUrl']
                    break
            except OSError:
                pass
            time.sleep(0.2)
        async with websockets.connect(ws_url, max_size=2 ** 26) as ws:
            pg = C.Pagina(ws)
            await pg.avvia()
            for q in richieste:
                if 'spoiler' in q:
                    imposta_spoiler(q['spoiler'])
                await pg.vai('about:blank')          # una navigazione vera anche quando cambia solo il #
                await pg.vai(BASE + q['url'])
                pronta = await pg.aspetta(q.get('attesa', "document.readyState==='complete'"), q.get('tempo', 30))
                await asyncio.sleep(q.get('pausa', 1.5))
                try:
                    v = await pg.valuta(q['js']) if q.get('js') else None
                except RuntimeError as e:
                    v = 'ERRORE ' + str(e)
                if q.get('foto'):
                    r = await pg.chiama('Page.captureScreenshot', format='png')
                    open(os.path.join(S, q['foto']), 'wb').write(base64.b64decode(r['data']))
                uscita.append({'url': q['url'], 'spoiler': q.get('spoiler'), 'pronta': bool(pronta), 'valore': v,
                               'console': list(pg.errori)})
                print(json.dumps(uscita[-1], ensure_ascii=False)[:3000], flush=True)
    finally:
        for p in (php, cr):
            p.terminate()
            try:
                p.wait(20)
            except subprocess.TimeoutExpired:
                p.kill()
    if len(sys.argv) > 3:
        json.dump(uscita, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    asyncio.run(principale())
