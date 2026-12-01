#!/usr/bin/env python3
"""prova_scheda_artigiano.py SCRATCH_SVM NOME: la scheda dei Personaggi dell'artigiano (172) nel sito di prova della
partita NOME, a «Nessuno» (livello 0), con la schermata in schermate/sito/NOME_scheda_172_0.png e il testo della
presentazione (la risposta a «job» che genera_album.py mette in album.json). Per il difetto della presentazione
dopo la F6.4 (resoconto del collaudo ScummVM)."""
import asyncio, json, os, subprocess, sys, time
sys.argv = [sys.argv[0], sys.argv[1]] + sys.argv[2:]
import col_svm_f64 as c

async def main(nome):
    sito = os.path.join(c.S, 'sito_' + nome)
    router = os.path.join(c.S, 'router_col_f64.php')
    open(router, 'w').write(c.ROUTER)
    php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % c.PORTA, '-t', sito, router], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    chromium = None
    try:
        time.sleep(1)
        c.imposta_spoiler(0)
        chromium, ws_url = await c.avvia_browser()
        async with c.websockets.connect(ws_url, max_size=2 ** 26) as ws:
            pg = c.Pagina(ws)
            await pg.avvia()
            await pg.vai(c.BASE + '/personaggi.php#png=172')
            r = await pg.aspetta(c.SCHEDA_JS % json.dumps('Artigiano'), 25)
            await asyncio.sleep(1)
            os.makedirs(os.path.join(c.QUI, 'schermate', 'sito'), exist_ok=True)
            await pg.foto(os.path.join(c.QUI, 'schermate', 'sito', '%s_scheda_172_0.png' % nome))
            print(json.dumps(r, ensure_ascii=False)[:600])
        c.imposta_spoiler(1)
    finally:
        for p in (php, chromium):
            if p:
                p.terminate()
                p.wait(10)

asyncio.run(main(sys.argv[2]))
