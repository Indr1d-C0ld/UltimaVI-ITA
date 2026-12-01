#!/usr/bin/env python3
"""Verificatore del sito dei fili (F6.4), sonde mirate nel browser senza testa, sopra col_f64_rifatto.py (copia di
f6/prove/f64/sito/col_f64.py con le porte 8893/9493):
  1  la scheda dei Personaggi dell'artigiano gargoyle (172) appena conosciuto (solo bit 0), ai tre livelli: la
     presentazione («lavoro» di album.json) dice gia' che e' tornato al lavoro?
  2  il Diario con la sola Lazeena conosciuta (19/0), a «Prudente» col chiaro di colomba_di_cove/artegal chiesto: la
     riga «Dove» nomina Artegal?
  3  il Diario con la sola Karina conosciuta (134/0), a «Nessuno» e «Prudente»: che cosa dice la scheda della missione
     «Le due sorelle» (luogo e sintesi) e il vago del passo di Penumbra
Uso: python3 sonde_f64.py SCRATCH [--dati DIR]"""
import asyncio, json, os, subprocess, sys, time
SCRATCH = os.path.abspath(sys.argv[1])
sys.argv = [sys.argv[0], SCRATCH] + sys.argv[2:]   # --dati DIR: i .json di DIR sopra dati/
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import col_f64_rifatto as C
import websockets

PRESENTAZIONE_JS = ("(function(){var n=document.getElementById('scheda-nome'),c=document.getElementById('scheda-corpo');"
                    "if(!n||!c||!c.innerText.trim())return null;var b=c.querySelector('blockquote.presentazione');"
                    "return {nome:n.textContent, presentazione:b?b.innerText:null};})()")


async def sonde(pg, sito, esiti):
    # 1: l'artigiano appena conosciuto (lingua e amuleto non contano per il sito: il bit 0 lo accende il saluto)
    C.scrivi_vivo(sito, C.stato(flag=C.flag_di((172, 0)), x=112, y=134, z=5))
    for livello in (0, 1, 2):
        C.imposta_spoiler(livello)
        C.giro(sito)
        await pg.vai(C.BASE + '/personaggi.php#png=172')
        r = await pg.aspetta(PRESENTAZIONE_JS, 25) or {}
        await asyncio.sleep(0.5)
        r['console'] = list(pg.errori)
        esiti['artigiano_%d' % livello] = r
        print('livello', livello, json.dumps(r, ensure_ascii=False))
    # 2: Lazeena conosciuta, a «Prudente» il chiaro del passo di Artegal
    C.scrivi_vivo(sito, C.stato(flag=C.flag_di((19, 0)), x=380, y=405, z=0))
    C.imposta_spoiler(1)
    C.giro(sito)
    d = await C.leggi_diario(pg, chiarisci='colomba_di_cove/artegal')
    v = (d.get('voci_chiarite') or {}).get('colomba_di_cove')
    esiti['artegal_chiaro'] = {'voce': v, 'console': d.get('console'), 'chiarito': d.get('chiarito')}
    print('artegal, chiaro:', json.dumps(esiti['artegal_chiaro'], ensure_ascii=False))
    # 3: Karina conosciuta: la scheda della missione delle due sorelle
    C.scrivi_vivo(sito, C.stato(flag=C.flag_di((134, 0)), x=380, y=405, z=0))
    for livello in (0, 1):
        C.imposta_spoiler(livello)
        C.giro(sito)
        d = await C.leggi_diario(pg)
        esiti['sorelle_%d' % livello] = {'missione': (d.get('missioni') or {}).get('Le due sorelle'),
                                         'voce': (d.get('voci') or {}).get('due_sorelle'), 'console': d.get('console')}
        print('sorelle, livello', livello, json.dumps(esiti['sorelle_%d' % livello], ensure_ascii=False))


async def principale():
    sito = C.prepara()
    open(os.path.join(SCRATCH, 'router.php'), 'w').write(C.ROUTER)
    phplog = os.path.join(SCRATCH, 'php_sonde.log')
    php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % C.PORTA, '-t', sito, os.path.join(SCRATCH, 'router.php')],
                           stdout=open(phplog, 'a'), stderr=subprocess.STDOUT, env=dict(os.environ, PHP_CLI_SERVER_WORKERS='4'))
    chromium, esiti = None, {}
    try:
        time.sleep(1)
        C.imposta_spoiler(1)
        C.scrivi_vivo(sito, C.stato())
        chromium, ws_url = await C.avvia_browser()
        async with websockets.connect(ws_url, max_size=2 ** 26) as ws:
            pg = C.Pagina(ws)
            await pg.avvia()
            await sonde(pg, sito, esiti)
    finally:
        for p in (php, chromium):
            if p:
                p.terminate()
                try:
                    p.wait(10)
                except subprocess.TimeoutExpired:
                    p.kill()
    json.dump(esiti, open(os.path.join(SCRATCH, 'esiti_sonde.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    asyncio.run(principale())
