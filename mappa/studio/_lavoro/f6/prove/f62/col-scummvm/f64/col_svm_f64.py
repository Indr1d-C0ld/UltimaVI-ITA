#!/usr/bin/env python3
"""F6.4, collaudo ScummVM: i siti di prova delle partite giocate in ScummVM (svm.sh: SCRATCH/sito_NOME, copie intere di
mappa/web col privato/ scritto dal cronista vero durante il gioco), nel browser senza testa. Struttura da
../f63/col_svm.py (php -S col router come il .htaccess e la CSP di Apache, chromium via CDP).

Per ogni sito, ai tre livelli di spoiler (0, 1, 2):
  - Diario, «Missioni»: ognuna delle sei missioni dei fili che la cronaca ha cominciato c'e', con i passi fatti k/N
    letti dalla tabella passi del cronista, «completa» solo con tutti i passi; nessuna di queste fra «Cosa fare adesso»
    se completa; console pulita;
  - Traguardi: «Fili ricuciti» sbloccato se la cronaca lo ha, altrimenti visibile a k/6 (k = fili chiusi nella
    cronaca); «Un cuore grande» sbloccato se e solo se la cronaca lo ha; console pulita;
  - le schede dei PNG dei fili toccati nella partita (Personaggi; sotto «Tutto» solo chi si e' incontrato, bit 0 nel
    vivo.json): aperte, console pulita, le missioni loro nella scheda;
al livello 2 gli Annali (statistiche.php) e la Mappa (index.php) con la console pulita; e gli avvisi di PHP. Le attese vengono dalla cronaca e da dati/catalogo.json del sito, non da questo file.

Uso: python3 col_svm_f64.py SCRATCH_SVM NOME... [--foto]   (php su 127.0.0.1:8894, CDP 9494; processi chiusi alla
fine). Scrive esiti/col_svm_f64.json; esce con 1 se un controllo non torna.
"""
import asyncio
import base64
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
PORTA, CDP = 8894, 9494
BASE = 'http://127.0.0.1:%d' % PORTA
MISSIONI = ['colomba_di_cove', 'troppo_tardi', 'fiori_per_beyvin', 'carta_di_nathaniel', 'demone_del_deserto', 'due_sorelle']
CHIUSURE = {'colomba_di_cove': 'sollievo', 'troppo_tardi': 'al_lavoro', 'fiori_per_beyvin': 'grazie',
            'carta_di_nathaniel': 'verita', 'demone_del_deserto': 'rinuncia', 'due_sorelle': 'saluto'}
PNG_DEI_FILI = {'colomba_di_cove': [19, 123], 'troppo_tardi': [172], 'fiori_per_beyvin': [40],
                'carta_di_nathaniel': [147], 'demone_del_deserto': [157], 'due_sorelle': [134, 41]}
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
           'passi': sorted('%s/%s' % r for r in db.execute('SELECT quest, passo FROM passi WHERE partita=?', (pid,)))}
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
        r = await self.chiama('Page.captureScreenshot', format='png')
        open(file, 'wb').write(base64.b64decode(r['data']))


DIARIO_JS = ("(function(){var m=document.getElementById('missioni'),a=document.getElementById('adesso');"
             "if(!m||!a||!m.innerHTML.trim()||!a.innerHTML.trim()||a.getAttribute('aria-busy')==='true')return null;"
             "var d=a.querySelector('details.non-cominciate');if(d)d.open=true;"
             "var voci={};[].forEach.call(a.querySelectorAll('li.prossimo'),function(x){voci[x.id.replace('prossimo-','')]="
             "{testo:x.innerText,nuova:!!x.closest('details.non-cominciate')};});"
             "var miss={};[].forEach.call(m.querySelectorAll('article.missione'),function(x){miss[x.querySelector('h3').textContent.trim()]="
             "{testo:x.innerText,completa:x.classList.contains('completa')};});"
             "return {voci:voci, missioni:miss};})()")
TRAGUARDI_JS = ("(function(){var g=document.getElementById('griglia');if(!g||!(g.querySelector('article.traguardo')||g.querySelector('p.vuoto'))||g.getAttribute('aria-busy')==='true')return null;"
                "return [].map.call(g.querySelectorAll('article.traguardo'),function(x){return x.innerText.replace(/\\s+/g,' ');});})()")
SCHEDA_JS = ("(function(){var n=document.getElementById('scheda-nome'),c=document.getElementById('scheda-corpo');"
             "if(!n||!c||n.textContent!==%s||!c.innerText.trim())return null;"
             "return {nome:n.textContent, testo:c.innerText};})()")


def imposta_spoiler(livello):
    req = urllib.request.Request(BASE + '/api.php?azione=impostazioni', data=json.dumps({'spoiler': livello}).encode(),
                                 headers={'Content-Type': 'application/json', 'X-Richiesta': 'u6mappa'})
    return json.loads(urllib.request.urlopen(req, timeout=10).read())


async def avvia_browser():
    profilo = os.path.join(S, 'profilo_col_f64')
    shutil.rmtree(profilo, ignore_errors=True)
    log = open(os.path.join(S, 'chromium_col_f64.log'), 'a')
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


async def guarda(pg, nome, livello, cat, album, cr, foto):
    imposta_spoiler(livello)
    tag = '%s, livello %d' % (nome, livello)
    esito = {}
    quest = {q['id']: q for q in cat['quest']}
    trag = {t['id']: t for t in cat['traguardi']}
    fatti = set(cr['passi'])
    toccate = [m for m in MISSIONI if any(p.startswith(m + '/') for p in fatti)]
    # Diario
    await pg.vai(BASE + '/diario.php')
    d = await pg.aspetta(DIARIO_JS, 25) or {}
    await asyncio.sleep(0.6)
    esito['diario'] = d
    controlla(d and not pg.errori, '%s, Diario: aperto, console pulita %s' % (tag, pg.errori))
    mi = d.get('missioni', {})
    for m in toccate:
        q = quest[m]
        k = len([p for p in q['passi'] if '%s/%s' % (m, p['id']) in fatti])
        x = mi.get(q['titolo'])
        tutti = k == len(q['passi'])
        controlla(x and ('%d/%d' % (k, len(q['passi']))) in x['testo'] and x['completa'] == tutti,
                  '%s, Missioni: «%s» %d/%d%s' % (tag, q['titolo'], k, len(q['passi']), ', compiuta' if tutti else ''))
        if tutti:
            controlla(m not in d.get('voci', {}), '%s, «%s» non e\' fra le cose da fare' % (tag, q['titolo']))
    if foto:
        await pg.foto(os.path.join(foto, '%s_diario_%d.png' % (nome, livello)))
    # Traguardi
    await pg.vai(BASE + '/traguardi.php')
    g = await pg.aspetta(TRAGUARDI_JS, 25) or []
    await asyncio.sleep(0.8)
    esito['traguardi'] = [x for x in g if x.startswith('Fili ricuciti') or x.startswith('Un cuore grande')]
    controlla(g and not pg.errori, '%s, Traguardi: aperti, console pulita %s' % (tag, pg.errori))
    chiusi = len([m for m in MISSIONI if '%s/%s' % (m, CHIUSURE[m]) in fatti])
    fr = [x for x in g if x.startswith(trag['fili_ricuciti']['titolo'] + ' ' + trag['fili_ricuciti']['descrizione'])]
    if 'fili_ricuciti' in cr['traguardi']:
        controlla(fr and 'Sbloccato' in fr[0], '%s: «Fili ricuciti» sbloccato (%s)' % (tag, fr[:1]))
    else:
        controlla(fr and 'Sbloccato' not in fr[0] and (' %d/6 ' % chiusi) in fr[0] + ' ',
                  '%s: «Fili ricuciti» a %d/6, non sbloccato (%s)' % (tag, chiusi, fr[:1]))
    cg = [x for x in g if x.startswith(trag['un_cuore_grande']['titolo'] + ' ' + trag['un_cuore_grande']['descrizione'])]
    controlla(cg and (('Sbloccato' in cg[0]) == ('un_cuore_grande' in cr['traguardi'])),
              '%s: «Un cuore grande» %s (%s)' % (tag, 'sbloccato' if 'un_cuore_grande' in cr['traguardi'] else 'non sbloccato', cg[:1]))
    if foto:
        await pg.valuta("(function(){var e=[].filter.call(document.querySelectorAll('article.traguardo'),function(x){return /Fili ricuciti/.test(x.innerText);})[0];"
                        "if(e)e.scrollIntoView({block:'center'});return 1;})()")
        await asyncio.sleep(0.5)
        await pg.foto(os.path.join(foto, '%s_traguardi_%d.png' % (nome, livello)))
    # Personaggi
    nomi = {p['id']: p.get('nome') for p in album}
    vivo = json.load(open(os.path.join(S, 'sito_' + nome, 'privato', 'vivo.json'), encoding='utf-8'))
    noti = {n: int(vivo['flag'][2 * n:2 * n + 2], 16) & 1 for n in nomi if isinstance(n, int) and 2 * n + 2 <= len(vivo['flag'])}
    for m in toccate:
        for n in PNG_DEI_FILI[m]:
            if n not in nomi:
                continue
            if livello < 2 and not noti.get(n):
                continue   # chi non si e' incontrato (bit 0 spento) ha la scheda solo con «Tutto»
            await pg.vai(BASE + '/personaggi.php#png=%d' % n)
            r = await pg.aspetta(SCHEDA_JS % json.dumps(nomi[n]), 25) or {'errore': 'scheda non aperta'}
            await asyncio.sleep(0.4)
            esito.setdefault('schede', {})[n] = r
            controlla('errore' not in r and not pg.errori, '%s, scheda %s: aperta, console pulita %s' % (tag, nomi[n], pg.errori))
            if n in (19, 172, 40, 147, 157, 134):
                controlla(quest[m]['titolo'] in (r.get('testo') or ''), '%s, scheda %s: la missione «%s»' % (tag, nomi[n], quest[m]['titolo']))
    # Annali (statistiche, coi karma e l'oro dei dialoghi nuovi) e Mappa: la console
    if livello == 2:
        for u in ('statistiche.php', 'index.php'):
            await pg.vai(BASE + '/' + u)
            await asyncio.sleep(3)
            controlla(not pg.errori, '%s, %s: console pulita %s' % (tag, u, pg.errori))
            if foto and u == 'statistiche.php':
                await pg.foto(os.path.join(foto, '%s_annali_%d.png' % (nome, livello)))
    return esito


async def principale():
    nomi_siti = [a for a in sys.argv[2:] if not a.startswith('--')]
    foto = os.path.join(QUI, 'schermate', 'sito') if '--foto' in sys.argv else None
    if foto:
        os.makedirs(foto, exist_ok=True)
    router = os.path.join(S, 'router_col_f64.php')
    open(router, 'w').write(ROUTER)
    esiti = {}
    for nome in nomi_siti:
        sito = os.path.join(S, 'sito_' + nome)
        cat = json.load(open(os.path.join(sito, 'dati', 'catalogo.json'), encoding='utf-8'))
        album = json.load(open(os.path.join(sito, 'dati', 'album.json'), encoding='utf-8'))
        cr = cronaca(sito)
        esiti[nome] = {'cronaca': cr}
        phplog = os.path.join(S, 'php_col_f64_%s.log' % nome)
        php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % PORTA, '-t', sito, router], stdout=open(phplog, 'w'),
                               stderr=subprocess.STDOUT, env=dict(os.environ, PHP_CLI_SERVER_WORKERS='4'))
        chromium = None
        try:
            time.sleep(1)
            chromium, ws_url = await avvia_browser()
            async with websockets.connect(ws_url, max_size=2 ** 26) as ws:
                pg = Pagina(ws)
                await pg.avvia()
                for livello in (0, 1, 2):
                    esiti[nome]['livello_%d' % livello] = await guarda(pg, nome, livello, cat, album, cr, foto)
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
    os.makedirs(os.path.join(QUI, 'esiti'), exist_ok=True)
    json.dump(esiti, open(os.path.join(QUI, 'esiti', 'col_svm_f64.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    falliti = [t for ok, t in CONTROLLI if not ok]
    print('\n%d controlli, %d non tornano' % (len(CONTROLLI), len(falliti)))
    for t in falliti:
        print('  NO', t)
    return 1 if falliti else 0


if __name__ == '__main__':
    sys.exit(asyncio.run(principale()))
