#!/usr/bin/env python3
"""prova_diario_snome.py SCRATCH_SVM NOME: il Diario del sito di prova della partita NOME ai tre livelli di spoiler,
per le due missioni «La Colomba di Cove» e «Le due sorelle»: la voce di «Missioni» (passi, completa) e quella di
«Cosa fare adesso»; schermate in schermate/sito/NOME_diario_N.png. Per il difetto dei passi «conosciuto» di Lazeena e
Karina (resoconto del collaudo ScummVM della F6.4)."""
import asyncio, json, os, subprocess, sys, time
import col_svm_f64 as c

async def main(nome):
    sito = os.path.join(c.S, 'sito_' + nome)
    router = os.path.join(c.S, 'router_col_f64.php')
    open(router, 'w').write(c.ROUTER)
    php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % c.PORTA, '-t', sito, router], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    chromium = None
    out = {}
    try:
        time.sleep(1)
        chromium, ws_url = await c.avvia_browser()
        async with c.websockets.connect(ws_url, max_size=2 ** 26) as ws:
            pg = c.Pagina(ws)
            await pg.avvia()
            for livello in (0, 1, 2):
                c.imposta_spoiler(livello)
                await pg.vai(c.BASE + '/diario.php')
                d = await pg.aspetta(c.DIARIO_JS, 25) or {}
                await asyncio.sleep(0.8)
                out[livello] = {'missioni': {k: v for k, v in d.get('missioni', {}).items() if k in ('La Colomba di Cove', 'Le due sorelle')},
                                'adesso': {k: v for k, v in d.get('voci', {}).items() if k in ('colomba_di_cove', 'due_sorelle')},
                                'console': pg.errori}
                await pg.valuta("(function(){var e=document.getElementById('prossimo-colomba_di_cove');if(e)e.scrollIntoView({block:'start'});return 1;})()")
                await asyncio.sleep(0.5)
                os.makedirs(os.path.join(c.QUI, 'schermate', 'sito'), exist_ok=True)
                await pg.foto(os.path.join(c.QUI, 'schermate', 'sito', '%s_diario_%d.png' % (nome, livello)))
        c.imposta_spoiler(1)
    finally:
        for p in (php, chromium):
            if p:
                p.terminate()
                p.wait(10)
    print(json.dumps(out, ensure_ascii=False, indent=1))

asyncio.run(main(sys.argv[2]))
