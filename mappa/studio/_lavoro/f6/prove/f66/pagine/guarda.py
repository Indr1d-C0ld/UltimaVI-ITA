#!/usr/bin/env python3
"""F6.6, le pagine delle botteghe: per guardare le pagine mentre si scrivono (non e' il collaudo, che e' col_pagine.py).

  python3 guarda.py prepara SCRATCH BOTTEGHE.json         copia il sito, il cronista; uno stato ScummVM alle 10 del 4 luglio
  python3 guarda.py stato SCRATCH [motore] [ora] [data] [x y]   un altro stato (e il giro del cronista)
  python3 guarda.py spoiler SCRATCH N                    (con php acceso)
  python3 guarda.py sincronizza SCRATCH                  i file di mappa/web di adesso nella copia
  python3 guarda.py spesa SCRATCH PNG=MONETE ...          righe del libro mastro nella partita piu' recente
  python3 guarda.py servi SCRATCH PORTA                  php -S in primo piano (da lanciare in sottofondo)
  python3 guarda.py scatta PORTA CDP URL FILE.png [larghezza altezza [telefono]] [--js ESPR] [--intera]
"""
import asyncio
import json
import os
import subprocess
import sys

import websockets

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import banco_pagine as bp  # noqa: E402

a = sys.argv
if a[1] == 'prepara':
    b = bp.Banco(a[2], 0, 0, botteghe=a[3])
    b.prepara()
    b.scrivi_vivo(bp.stato(flag={15: 1, 26: 1, 55: 1, 110: 1}))
    print('pronto', b.sito, 'partita', b.partita())
elif a[1] == 'stato':
    b = bp.Banco(a[2], 0, 0)
    mot = a[3] if len(a) > 3 else 'ScummVM'
    kw = {'motore': mot, 'flag': {15: 1, 26: 1, 55: 1, 110: 1}}
    if len(a) > 4: kw['ora'] = a[4]
    if len(a) > 5: kw['data'] = a[5]
    if len(a) > 7: kw['x'], kw['y'] = int(a[6]), int(a[7])
    b.scrivi_vivo(bp.stato(**kw))
    print('partita', b.partita())
elif a[1] == 'spesa':
    b = bp.Banco(a[2], 0, 0)
    b.spesa(b.partita(), {int(x.split('=')[0]): int(x.split('=')[1]) for x in a[3:]})
elif a[1] == 'sincronizza':
    # i file del sito di adesso nella copia (privato/, le tessere e dati/botteghe.json restano)
    subprocess.run(['rsync', '-a', '--exclude', 'privato/', '--exclude', 'tessere', '--exclude', 'dati/botteghe.json',
                    bp.WEB + '/', os.path.join(os.path.abspath(a[2]), 'sito') + '/'], check=True)
elif a[1] == 'spoiler':
    b = bp.Banco(a[2], int(a[4]) if len(a) > 4 else 8896, 0)
    print(b.imposta_spoiler(int(a[3])))
elif a[1] == 'servi':
    b = bp.Banco(a[2], int(a[3]), 0)
    router = os.path.join(b.s, 'router.php')
    open(router, 'w').write(bp.ROUTER)
    os.execvp('php', ['php', '-S', '127.0.0.1:%d' % b.porta, '-t', b.sito, router])
elif a[1] == 'scatta':
    porta, cdp, url, file = int(a[2]), int(a[3]), a[4], a[5]
    resto = [x for x in a[6:]]
    js = resto[resto.index('--js') + 1] if '--js' in resto else None
    ls = resto[resto.index('--ls') + 1] if '--ls' in resto else None
    intera = '--intera' in resto
    num = [x for i, x in enumerate(resto) if x.isdigit() and (i == 0 or resto[i - 1] not in ('--js', '--ls'))]
    w, h = (int(num[0]), int(num[1])) if len(num) >= 2 else (1280, 900)
    tel = 'telefono' in resto

    async def via():
        b = bp.Banco('/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f66/pagine/chromium_' + str(cdp), porta, cdp)
        os.makedirs(b.s, exist_ok=True)
        ws = await b.avvia_browser(w, h)
        try:
            async with websockets.connect(ws, max_size=2 ** 26) as w2:
                pg = bp.Pagina(w2)
                await pg.avvia()
                await pg.misura(w, h, tel, 3 if tel else 1)
                if ls:
                    await pg.vai(b.base + '/api.php?azione=impostazioni')
                    await pg.valuta('(function(o){Object.keys(o).forEach(function(k){localStorage.setItem(k, JSON.stringify(o[k]));});return 1;})(' + ls + ')')
                await pg.vai(b.base + '/' + url)
                await asyncio.sleep(2.5)
                if js:
                    print(json.dumps(await pg.valuta(js), ensure_ascii=False)[:3000])
                    await asyncio.sleep(0.8)
                if intera:
                    alto = await pg.valuta("Math.max(document.body.scrollHeight, (document.querySelector('.pagina')||document.body).scrollHeight)")
                    await pg.misura(w, min(int(alto or h), 16000), tel, 3 if tel else 1)
                    await asyncio.sleep(1)
                await pg.scatta(file)
                print('console:', pg.errori)
        finally:
            b.chiudi()
    asyncio.run(via())
