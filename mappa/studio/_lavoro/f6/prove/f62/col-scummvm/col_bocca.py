#!/usr/bin/env python3
"""col_bocca.py SCRATCH_SVM: il sito della partita «bocca» (scenari/f62col_bocca.json: quattordici reazioni gia' sentite al
caricamento, R02 dal vivo) nel browser: Annali, Traguardi, Diario e le schede di chi ha parlato prima del diario. Usa le
funzioni di col_svm.py (stesse porte)."""
import asyncio, json, os, subprocess, sys, time
sys.argv = [sys.argv[0], sys.argv[1]]
import col_svm as C
import websockets


async def main():
    sito = os.path.join(C.S, 'sito_bocca')
    router = os.path.join(C.S, 'router_col.php')
    open(router, 'w').write(C.ROUTER)
    reazioni = {r['id']: r for r in json.load(open(os.path.join(sito, 'dati', 'reazioni.json'), encoding='utf-8'))['reazioni']}
    album = json.load(open(os.path.join(sito, 'dati', 'album.json'), encoding='utf-8'))
    nomi = {p['id']: p.get('nome') for p in album}
    cr = C.cronaca(sito)
    php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % C.PORTA, '-t', sito, router], stdout=open(os.path.join(C.S, 'php_bocca.log'), 'w'),
                           stderr=subprocess.STDOUT)
    chromium = None
    esito = {'cronaca': cr}
    try:
        time.sleep(1)
        esito['api_reazioni'] = C.api('reazioni', partita=cr['partita'])
        esito['api_stat_reazioni'] = C.api('statistiche', partita=cr['partita']).get('reazioni')
        chromium, ws_url = await C.avvia_browser()
        async with websockets.connect(ws_url, max_size=2 ** 26) as ws:
            pg = C.Pagina(ws)
            await pg.avvia()
            for livello in (0, 2):
                C.imposta_spoiler(livello)
                await pg.vai(C.BASE + '/statistiche.php#riquadro-sapere')
                t = await pg.aspetta(C.SAPERE_JS, 30) or ''
                await asyncio.sleep(1)
                esito['annali_%d' % livello] = t
                esito['console_annali_%d' % livello] = pg.errori
                await pg.vai(C.BASE + '/traguardi.php')
                g = await pg.aspetta(C.TRAGUARDI_JS, 25) or []
                await asyncio.sleep(0.8)
                esito['traguardi_%d' % livello] = [x for x in g if 'Sulla bocca' in x]
                await pg.vai(C.BASE + '/diario.php')
                d = await pg.aspetta(C.CRONACA_JS, 25) or {}
                esito['diario_%d' % livello] = d.get('reazioni')
                for n in (39, 124, 15, 5):
                    await pg.vai(C.BASE + '/personaggi.php#png=%d' % n)
                    r = await pg.aspetta(C.SCHEDA_JS % json.dumps(nomi[n]), 25) or {}
                    await asyncio.sleep(0.5)
                    esito['scheda_%d_%d' % (n, livello)] = r.get('parlato')
                    esito['console_scheda_%d_%d' % (n, livello)] = pg.errori
        C.imposta_spoiler(1)
    finally:
        for p in (php, chromium):
            if p:
                p.terminate()
                p.wait(10)
    json.dump(esito, open(os.path.join(C.QUI, 'esiti_col_bocca.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(esito, ensure_ascii=False, indent=1)[:9000])

asyncio.get_event_loop().run_until_complete(main())
