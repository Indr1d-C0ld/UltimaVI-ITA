#!/usr/bin/env python3
"""F6.6, correzione del generatore (fix-generatore): copia di f66/col-pagine/cv.py con porte 8996/9596 e lo scratch di
fix-generatore/pagine. In origine: collaudo delle pagine delle botteghe (verificatore, 9/10/2026): un banco a comandi, che resta acceso fra un
comando e l'altro, per le prove a mano e per gli script di questa cartella.

Riusa banco_pagine.py di ../pagine (la copia del sito, il router con la CSP di Apache, il cronista copiato, gli stati di
vivo.json) ma tiene php e chromium accesi in sottofondo (i PID in SCRATCH/pid.json, chiusi da «chiudi»).

    python3 cv.py avvia                      # copia di mappa/web in SCRATCH/sito, php -S 127.0.0.1:8982, chromium CDP 9582
    python3 cv.py stato MOTORE HH:MM D-MM-YYYY NOME [x y [flag-json]]   # uno stato in vivo.json e un giro del cronista
    python3 cv.py spoiler 0|1|2
    python3 cv.py spesa '{"15": 45}'          # righe oro_speso nella partita piu' recente
    python3 cv.py vai URL [--w W --h H --tel] [--attendi JS] [--js JS] [--foto FILE] [--pausa S]
    python3 cv.py chiudi

SCRATCH: la variabile CV_SCRATCH, di serie la cartella di scratch del verificatore.
"""
import asyncio
import json
import os
import signal
import subprocess
import sys
import time

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f66/pagine')
import banco_pagine as bp  # noqa: E402
import websockets  # noqa: E402

S = os.environ.get('CV_SCRATCH', '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f66/fix-generatore/pagine')
PORTA, CDP = 8996, 9596
PID = os.path.join(S, 'pid.json')


def banco():
    b = bp.Banco(S, PORTA, CDP)
    return b


def avvia():
    os.makedirs(S, exist_ok=True)
    b = banco()
    b.prepara()
    router = os.path.join(S, 'router.php')
    open(router, 'w').write(bp.ROUTER)
    log = open(os.path.join(S, 'php.log'), 'w')
    php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % PORTA, '-t', b.sito, router], stdout=log, stderr=subprocess.STDOUT,
                           env=dict(os.environ, PHP_CLI_SERVER_WORKERS='4'), start_new_session=True)
    profilo = os.path.join(S, 'profilo')
    subprocess.run(['rm', '-rf', profilo])
    clog = open(os.path.join(S, 'chromium.log'), 'w')
    ch = subprocess.Popen(['chromium', '--headless=new', '--remote-debugging-port=%d' % CDP, '--user-data-dir=' + profilo,
                           '--no-first-run', '--no-default-browser-check', '--disable-gpu', '--window-size=1280,900',
                           'about:blank'], stdout=clog, stderr=clog, start_new_session=True)
    json.dump({'php': php.pid, 'chromium': ch.pid}, open(PID, 'w'))
    time.sleep(2)
    print('php', php.pid, 'chromium', ch.pid)


def chiudi():
    try:
        p = json.load(open(PID))
    except OSError:
        return
    for k, pid in p.items():
        try:
            os.killpg(pid, signal.SIGTERM)
            print('chiuso', k, pid)
        except ProcessLookupError:
            pass
    os.remove(PID)


def ws_pagina():
    import urllib.request
    lista = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % CDP, timeout=3))
    pagine = [x for x in lista if x.get('type') == 'page']
    return pagine[0]['webSocketDebuggerUrl']


async def vai(url, w=1280, h=900, tel=False, attendi=None, js=None, foto=None, pausa=1.0, densita=1, intera=False):
    async with websockets.connect(ws_pagina(), max_size=2 ** 27) as ws:
        pg = bp.Pagina(ws)
        await pg.avvia()
        await pg.misura(w, h, tel, densita if not tel else 3 if densita == 1 else densita)
        if url:
            if not url.startswith('http'):
                url = 'http://127.0.0.1:%d/%s' % (PORTA, url)
            await pg.vai(url)
        if attendi:
            await pg.aspetta(attendi, 25)
        await asyncio.sleep(pausa)
        out = {}
        if js:
            out['js'] = await pg.valuta(js)
            await asyncio.sleep(0.3)
        if foto:
            await pg.scatta(foto, intera)
        out['console'] = list(pg.errori)
        pg.compito.cancel()
        return out


def main():
    a = sys.argv[1:]
    c = a[0]
    if c == 'avvia':
        avvia()
    elif c == 'chiudi':
        chiudi()
    elif c == 'stato':
        b = banco()
        s = bp.stato(motore=a[1], ora=a[2], data=a[3], flag={int(k): v for k, v in json.loads(a[7]).items()} if len(a) > 7 else {15: 1, 26: 1, 55: 1, 110: 1},
                     x=int(a[5]) if len(a) > 5 else 380, y=int(a[6]) if len(a) > 6 else 405)
        s['flag'] = s['flag']
        s['nome'] = a[4]
        s['compagnia'][0]['nome'] = a[4]
        r = b.scrivi_vivo(s)
        print('partita', b.partita())
    elif c == 'spoiler':
        print(banco().imposta_spoiler(int(a[1])))
    elif c == 'spesa':
        b = banco()
        b.spesa(b.partita(), {int(k): v for k, v in json.loads(a[1]).items()})
    elif c == 'vai':
        def opz(n, d=None):
            return a[a.index(n) + 1] if n in a else d
        r = asyncio.run(vai(a[1] if len(a) > 1 and not a[1].startswith('--') else None, int(opz('--w', 1280)), int(opz('--h', 900)),
                            '--tel' in a, opz('--attendi'), opz('--js'), opz('--foto'), float(opz('--pausa', 1.0)),
                            intera='--intera' in a))
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
