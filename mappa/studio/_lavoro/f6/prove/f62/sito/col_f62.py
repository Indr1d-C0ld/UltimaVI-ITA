#!/usr/bin/env python3
"""F6.2, il sito delle reazioni nel browser senza testa (9/10/2026; nato da f6/prove/f61/col-sito/col_sito.py).

Una copia usa e getta di mappa/web in SCRATCH (tessere collegate, privato/ vuota), servita con php -S e un router che
nega privato/ e inc/ come il .htaccess e aggiunge la CSP di Apache; il cronista vero (mappa/cronista.py --sito <copia>
--una-volta) su stati scritti in privato/vivo.json, uno per giro; chromium senza testa via CDP. Il percorso: una partita
che sente R02 (la lingua gargoyle, Lord British), R10 (la bugia ad Ariana, Anya), R03 (il karma sotto 40, poi risalito
e ricaduto: una riga sola), R31 (Aganar e Beyvin) e R05 (Beh Lem davanti a Geoffrey). A ogni livello di spoiler (0, 1,
2): il Diario (le righe 'reazione', il filtro «Voci», la battuta, la parola chiave di chi parla), le schede dei
Personaggi di Lord British, Anya, Aganar, Geoffrey, Mariah e Nystul («Ti ha parlato di…»), gli Annali (riquadro del
sapere, «Voci su di te») e i Traguardi; gli errori della console di ogni pagina, gli avvisi di PHP, il diario in gioco e
le risposte di api.php (reazioni, statistiche).

Uso: python3 col_f62.py SCRATCH [--foto]   (con --foto anche le schermate in schermate/; php su 127.0.0.1:8862, CDP 9462; processi chiusi alla fine). Scrive esiti_col.json
accanto a questo file e stampa i controlli; esce con 1 se uno non torna.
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
U6 = '/data/claude/ultima6'
MAPPA = U6 + '/mappa'
WEB = MAPPA + '/web'
CRONISTA = MAPPA + '/cronista.py'
S = os.path.abspath(sys.argv[1])
PORTA, CDP = 8862, 9462
BASE = 'http://127.0.0.1:%d' % PORTA
SCHEDE = [5, 15, 39, 7, 33, 6]
PIETRE = [(935, 262, 0), (503, 358, 0), (159, 942, 0), (295, 38, 0), (831, 166, 0), (327, 822, 0), (175, 488, 0),
          (649, 594, 0)]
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


# la voce della scheda sotto «Ti ha parlato di…»: l'argomento senza la preposizione (come temaDi di personaggi.js)
DI_ARTICOLATA = {"dell'": "l'", 'della ': 'la ', 'delle ': 'le ', 'dello ': 'lo ', 'degli ': 'gli ', 'dei ': 'i ',
                 'del ': 'il ', 'di ': '', "d'": ''}


def tema(argomento):
    m = re.match(r"^(dell'|della |delle |dello |degli |dei |del |di |d')", argomento)
    s = DI_ARTICOLATA[m.group(1)] + argomento[len(m.group(1)):] if m else argomento
    return s[:1].upper() + s[1:]


# ----- sito e cronista -------------------------------------------------------------------------------------------------
def prepara():
    d = os.path.join(S, 'sito_f62')
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(WEB, d, ignore=shutil.ignore_patterns('tessere'), symlinks=True)
    os.symlink(WEB + '/tessere', d + '/tessere')
    for x in os.listdir(d + '/privato'):
        if x != '.htaccess':
            p = os.path.join(d, 'privato', x)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(d + '/privato/appunti', exist_ok=True)
    return d


T0 = [time.time()]


def scrivi_vivo(sito, s):
    tmp = os.path.join(sito, 'privato', 'vivo.json.tmp')
    json.dump(s, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False)
    p = os.path.join(sito, 'privato', 'vivo.json')
    os.replace(tmp, p)
    T0[0] = max(T0[0] + 1, time.time())
    os.utime(p, (T0[0], T0[0]))
    return giro(sito)


def giro(sito):
    r = subprocess.run([sys.executable, CRONISTA, '--sito', sito, '--una-volta'], capture_output=True, text=True, timeout=120)
    controlla(r.returncode == 0 and 'Traceback' not in r.stderr, 'cronista --una-volta (rc %d%s)' % (
        r.returncode, ', ' + r.stderr.strip()[-300:] if r.stderr.strip() else ''))
    return r


def flag_hex(bit):
    b = bytearray(256)
    for n, v in (bit or {}).items():
        b[n] |= v
    return b.hex()


def stato(flag=None, ora='10:00', data='7-05-0161', karma=81, x=307, y=352, z=0, gargoyle=0, membri=()):
    bit = {5: 0x01, 2: 0x01, 3: 0x01, 4: 0x01}
    for n, v in (flag or {}).items():
        bit[n] = bit.get(n, 0) | v
    comp = [{'n': 1, 'nome': 'Prova', 'x': x, 'y': y, 'z': z, 'liv': 3, 'pf': 90, 'pfmax': 90, 'esp': 370, 'for': 23,
             'des': 17, 'int': 16, 'pm': 32, 'pmmax': 32, 'stato': 0, 'obj': 410}]
    for n, nm in ((2, 'Dupre'), (3, 'Shamino'), (4, 'Iolo')) + tuple(membri):
        comp.append({'n': n, 'nome': nm, 'x': x, 'y': y, 'z': z, 'liv': 3, 'pf': 80, 'pfmax': 80, 'esp': 300,
                     'for': 20, 'des': 20, 'int': 15, 'pm': 0, 'pmmax': 0, 'stato': 0, 'obj': 410})
    return {'motore': 'ScummVM', 'x': x, 'y': y, 'z': z, 'ora': ora, 'data': data, 'karma': karma, 'nome': 'Prova',
            'quest': 0, 'gargoyle': gargoyle, 'veicolo': 0, 'alcol': 0, 'riposo': 0, 'finale': 0, 'ritratto': 6,
            'compagnia': comp, 'caduti': [], 'flag': flag_hex(bit), 'timer': [0] * 16,
            'pietre': [list(p) for p in PIETRE], 'inventario': [], 'morti_sessione': 0, 'caricamenti': 1, 'nuova': 0,
            'libro': []}


def cronaca(sito):
    db = sqlite3.connect(os.path.join(sito, 'privato', 'cronaca.sqlite'))
    pid = db.execute('SELECT MAX(id) FROM partite WHERE unita_in IS NULL').fetchone()[0]
    out = {'partita': pid,
           'traguardi': sorted(r[0] for r in db.execute('SELECT traguardo FROM traguardi WHERE partita=?', (pid,))),
           'righe': [list(r) for r in db.execute('SELECT tipo, testo, rif FROM eventi WHERE partita=? ORDER BY id', (pid,))]}
    m = db.execute("SELECT valore FROM memoria WHERE partita=? AND chiave='reazioni'", (pid,)).fetchone()
    out['reazioni'] = json.loads(m[0]) if m else None
    db.close()
    return out


# ----- browser -------------------------------------------------------------------------------------------------------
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
                "return [].map.call(g.querySelectorAll('article.traguardo'),function(x){return x.innerText.replace(/\\s+/g,' ');});})()")


async def scatta(pg, nome, selettore):
    """Una schermata della pagina con l'elemento selettore in vista (schermate/ accanto a questo file)."""
    import base64
    await pg.valuta("(function(){var e=document.querySelector(%s);if(e)e.scrollIntoView({block:'start'});return 1;})()"
                    % json.dumps(selettore))
    await asyncio.sleep(0.6)
    r = await pg.chiama('Page.captureScreenshot', format='png')
    os.makedirs(os.path.join(QUI, 'schermate'), exist_ok=True)
    open(os.path.join(QUI, 'schermate', nome + '.png'), 'wb').write(base64.b64decode(r['data']))


async def foto(pg):
    """--foto: col livello «Tutto» il Diario (le righe delle reazioni), la scheda di Lord British e di Geoffrey, gli
    Annali; con «Prudente» la scheda di Mariah (nessuna sezione) e gli Annali."""
    for livello in (2, 1):
        imposta_spoiler(livello)
        await pg.vai(BASE + '/diario.php')
        await pg.aspetta(CRONACA_JS, 25)
        await scatta(pg, 'diario_%d' % livello, 'li.evento-reazione')
        for n in (5, 7, 33):
            await pg.vai(BASE + '/personaggi.php#png=%d' % n)
            await pg.aspetta("document.getElementById('scheda-corpo')&&document.getElementById('scheda-corpo').innerText.length>50", 25)
            await asyncio.sleep(0.8)
            await pg.valuta("(function(){var s=[].filter.call(document.querySelectorAll('#scheda-corpo section'),function(x){"
                            "return /^(Ti ha parlato|Che cosa sai)/.test(x.querySelector('h3').textContent);});"
                            "if(s.length)s[s.length-1].scrollIntoView({block:'center'});return 1;})()")
            await asyncio.sleep(0.5)
            import base64
            r = await pg.chiama('Page.captureScreenshot', format='png')
            open(os.path.join(QUI, 'schermate', 'scheda_%d_%d.png' % (n, livello)), 'wb').write(base64.b64decode(r['data']))
        await pg.vai(BASE + '/statistiche.php#riquadro-sapere')
        await pg.aspetta(SAPERE_JS, 30)
        await asyncio.sleep(1)
        await scatta(pg, 'annali_%d' % livello, '#riquadro-sapere')


def imposta_spoiler(livello):
    req = urllib.request.Request(BASE + '/api.php?azione=impostazioni', data=json.dumps({'spoiler': livello}).encode(),
                                 headers={'Content-Type': 'application/json', 'X-Richiesta': 'u6mappa'})
    return json.loads(urllib.request.urlopen(req, timeout=10).read())


def api(azione, **par):
    q = '&'.join('%s=%s' % kv for kv in par.items())
    return json.loads(urllib.request.urlopen(BASE + '/api.php?azione=' + azione + ('&' + q if q else ''), timeout=20).read())


async def avvia_browser():
    profilo = os.path.join(S, 'profilo')
    shutil.rmtree(profilo, ignore_errors=True)
    log = open(os.path.join(S, 'chromium.log'), 'a')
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


async def fotografa(pg, sito, livello, reazioni, nomi, sentite, bitalbum):
    imposta_spoiler(livello)
    giro(sito)
    esito = {}
    # Diario
    await pg.vai(BASE + '/diario.php')
    d = await pg.aspetta(CRONACA_JS, 25) or {}
    await asyncio.sleep(0.8)
    esito['diario'] = d
    esito['console_diario'] = list(pg.errori)
    controlla(not pg.errori, 'livello %d, Diario: console pulita %s' % (livello, pg.errori))
    righe = d.get('reazioni', [])
    controlla([r['testo'] for r in righe] == [reazioni[k]['diario'] for k in reversed(sentite)],
              'livello %d, Diario: le righe delle reazioni, dalla piu\' recente (%d)' % (livello, len(righe)))
    controlla(all(r['battuta'] for r in righe), 'livello %d, Diario: ogni riga ha la battuta' % livello)
    controlla(all(r['icona'] == 'Voci' for r in righe), 'livello %d, Diario: tessera col titolo «Voci»' % livello)
    controlla(any(f.startswith('reazione:') and 'Voci' in f for f in d.get('filtri', [])), 'livello %d, Diario: il filtro «Voci»' % livello)
    controlla(all(r['chiave'] and r['chiave'][0].startswith(reazioni[k]['nome'] + ' index.php?png=%d' % reazioni[k]['npc'])
                  for r, k in zip(righe, reversed(sentite))), 'livello %d, Diario: il nome di chi parla porta alla Mappa' % livello)
    # Personaggi
    esito['schede'] = {}
    for n in SCHEDE:
        await pg.vai(BASE + '/personaggi.php#png=%d' % n)
        r = await pg.aspetta(SCHEDA_JS % json.dumps(nomi[n]), 25) or {'errore': 'scheda non aperta'}
        await asyncio.sleep(0.5)
        r['console'] = list(pg.errori)
        esito['schede'][n] = r
        controlla(not pg.errori and 'errore' not in r, 'livello %d, scheda %s: aperta, console pulita %s' % (livello, nomi[n], pg.errori))
        sue = [k for k in reazioni if reazioni[k]['npc'] == n]
        dette = [k for k in sue if k in sentite]
        testo = r.get('parlato')
        if dette:
            controlla(testo and all(reazioni[k]['battuta'] in testo.replace('\n', ' ') or reazioni[k]['battuta'][:60] in testo
                                    for k in dette), 'livello %d, %s: «Ti ha parlato di…» con le battute di %s' % (livello, nomi[n], dette))
        altre = [k for k in sue if k not in sentite and not (reazioni[k].get('alternativa') in sentite)]
        if livello < 2:
            controlla(not testo if not dette else all(reazioni[k]['riassunto'] not in testo for k in altre),
                      'livello %d, %s: niente reazioni non sentite (%s)' % (livello, nomi[n], altre))
        elif altre:
            controlla(testo and all(reazioni[k]['riassunto'] in testo for k in altre) and
                      all(reazioni[k]['battuta'][:40] not in testo for k in altre),
                      'livello 2, %s: le non sentite col riassunto, senza battuta (%s)' % (nomi[n], altre))
        if n == 15:
            controlla(testo and reazioni['R09']['riassunto'] not in testo,
                      'livello %d, Anya: R09 non si mostra, sentita R10 sullo stesso bit' % livello)
        # correzioni del collaudo del sito (9/10, f62/fix-sito): la voce senza la preposizione sotto «Ti ha parlato
        # di…»; la nota non nomina il karma prima di una reazione al karma sentita (con «Nessuno» e «Prudente») e non
        # dice «una volta sola» a chi la ripete a ogni visita (R07); niente codici R.. nel testo
        if testo:
            controlla(all(tema(reazioni[k]['argomento']) in testo for k in dette) and
                      not re.search(r"^(Della |Delle |Del |Dei |Degli |Dello |Dell'|Di |D')", testo, re.M),
                      'livello %d, %s: le voci senza la preposizione ripetuta (%s)' % (livello, nomi[n],
                                                                                      [tema(reazioni[k]['argomento']) for k in dette]))
            mostrate = dette + (altre if livello == 2 else [])
            if any(reazioni[k].get('tipo') == 'karma' for k in mostrate):
                controlla('karma risalito' in testo, 'livello %d, %s: la nota dice quando torna il richiamo per il karma'
                          % (livello, nomi[n]))
            else:
                controlla('karma' not in testo.split('Ciò che il mondo')[-1],
                          'livello %d, %s: la nota non nomina il karma' % (livello, nomi[n]))
            if mostrate and all(reazioni[k].get('sempre') for k in mostrate):
                controlla('a ogni visita' in testo and 'una volta sola' not in testo,
                          'livello %d, %s: la nota dice «a ogni visita», non «una volta sola»' % (livello, nomi[n]))
            controlla(not re.search(r'\bR\d\d\b', testo), 'livello %d, %s: nessun codice R.. nel testo' % (livello, nomi[n]))
        tot = len(bitalbum.get(n, []))
        controlla(r.get('sapere') and (' su %d:' % tot) in r['sapere'],
                  'livello %d, %s: «Che cosa sai di…» su %d segni, senza i bit «già detto»' % (livello, nomi[n], tot))
    # Annali
    await pg.vai(BASE + '/statistiche.php#riquadro-sapere')
    t = await pg.aspetta(SAPERE_JS, 30) or ''
    await asyncio.sleep(1.0)
    esito['annali'] = t
    esito['console_annali'] = list(pg.errori)
    controlla(not pg.errori, 'livello %d, Annali: console pulita %s' % (livello, pg.errori))
    voci = len({(reazioni[k]['npc'], reazioni[k]['bit']) for k in reazioni})
    controlla(re.search(r'Voci su di te\s*%d/%d' % (len(sentite), voci), t), 'livello %d, Annali: «Voci su di te %d/%d»' % (livello, len(sentite), voci))
    controlla(all(reazioni[k]['argomento'] in t for k in sentite), 'livello %d, Annali: le voci sentite elencate' % livello)
    non = [k for k in reazioni if k not in sentite and reazioni[k].get('alternativa') not in sentite]
    if livello < 2:
        controlla(not any(reazioni[k]['riassunto'] in t for k in non), 'livello %d, Annali: nessun riassunto delle non sentite' % livello)
    else:
        controlla(all(reazioni[k]['riassunto'] in t for k in non), 'livello 2, Annali: le non sentite col riassunto')
    # Traguardi
    await pg.vai(BASE + '/traguardi.php')
    g = await pg.aspetta(TRAGUARDI_JS, 25) or []
    await asyncio.sleep(0.8)
    esito['traguardi'] = [x for x in g if any(k in x for k in ('Sulla bocca', 'malelingue', 'gargoyle a corte', 'Skara Brae ricorda'))]
    esito['console_traguardi'] = list(pg.errori)
    controlla(not pg.errori, 'livello %d, Traguardi: console pulita %s' % (livello, pg.errori))
    return esito


async def principale():
    sito = prepara()
    reazioni = {r['id']: r for r in json.load(open(os.path.join(sito, 'dati', 'reazioni.json'), encoding='utf-8'))['reazioni']}
    album = json.load(open(os.path.join(sito, 'dati', 'album.json'), encoding='utf-8'))
    nomi = {p['id']: p.get('nome') for p in album}
    bitalbum = {p['id']: p.get('bit') or [] for p in album}
    router = os.path.join(S, 'router.php')
    open(router, 'w').write(ROUTER)
    phplog = os.path.join(S, 'php_f62.log')
    php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % PORTA, '-t', sito, router], stdout=open(phplog, 'a'),
                           stderr=subprocess.STDOUT, env=dict(os.environ, PHP_CLI_SERVER_WORKERS='4'))
    chromium = None
    esiti = {}
    try:
        time.sleep(1)
        imposta_spoiler(1)
        F = {15: 0x01, 13: 0x61, 39: 0x01, 7: 0x01, 33: 0x01, 6: 0x01}      # Anya, Ariana (runa avuta mentendo), ...
        scrivi_vivo(sito, stato(flag=F, ora='10:00'))
        # R02: la lingua gargoyle, Lord British (bit 2)
        F[5] = 0x01 | 1 << reazioni['R02']['bit']
        scrivi_vivo(sito, stato(flag=F, ora='10:05', gargoyle=1))
        # R10: Anya, la bugia ad Ariana (bit 6 di Anya, bit 5 e 6 di Ariana)
        F[15] |= 1 << reazioni['R10']['bit']
        scrivi_vivo(sito, stato(flag=F, ora='10:30', gargoyle=1, x=379, y=407))
        # R03: il karma sotto 40 (bit 3 di Lord British), poi risalito a 55 (bit spento) e ricaduto (acceso): una riga
        F[5] |= 1 << reazioni['R03']['bit']
        scrivi_vivo(sito, stato(flag=F, ora='11:00', karma=35, gargoyle=1))
        F[5] &= ~(1 << reazioni['R03']['bit'])
        scrivi_vivo(sito, stato(flag=F, ora='11:30', karma=55, gargoyle=1))
        F[5] |= 1 << reazioni['R03']['bit']
        scrivi_vivo(sito, stato(flag=F, ora='12:00', karma=35, gargoyle=1))
        # R31: Aganar e Beyvin (bit 1 di Aganar), a Moonglow
        F[39] |= 1 << reazioni['R31']['bit']
        scrivi_vivo(sito, stato(flag=F, ora='13:00', data='7-08-0161', karma=35, gargoyle=1, x=930, y=270))
        # R05: Beh Lem nella compagnia davanti a Geoffrey (bit 2 di Geoffrey)
        F[7] |= 1 << reazioni['R05']['bit']
        scrivi_vivo(sito, stato(flag=F, ora='14:00', data='7-09-0161', karma=35, gargoyle=1, membri=((164, 'Beh Lem'),)))
        sentite = ['R02', 'R10', 'R03', 'R31', 'R05']
        cr = cronaca(sito)
        esiti['cronaca'] = cr
        controlla([(t, r) for t, _, r in cr['righe'] if t == 'reazione'] == [('reazione', k) for k in sentite],
                  'cronaca: una riga per reazione, in ordine (R03 una volta sola)')
        controlla(cr['reazioni'] == sentite, 'memoria reazioni %s' % cr['reazioni'])
        controlla({'le_malelingue', 'un_gargoyle_a_corte'} <= set(cr['traguardi']), 'traguardi Le malelingue e Un gargoyle a corte')
        dg = open(os.path.join(sito, 'privato', 'diario_gioco.txt'), encoding='latin-1').read()
        esiti['diario_gioco'] = dg
        piatto = ' '.join(dg.split())
        controlla(all(' '.join(reazioni[k]['diario'].replace('à', 'a\'').split())[:20].lower() in piatto.lower() or
                      reazioni[k]['diario'][:12] in piatto for k in sentite), 'diario in gioco: le righe delle reazioni')
        # api
        a = api('reazioni', partita=cr['partita'])
        esiti['api_reazioni'] = a
        controlla([x['id'] for x in a['reazioni']] == sentite and all(x['gioco'] for x in a['reazioni']),
                  'api reazioni: le cinque, con quando')
        s = api('statistiche', partita=cr['partita'])
        controlla(s.get('reazioni') == sentite, 'api statistiche: reazioni della partita')
        s0 = api('statistiche', partita=0)
        controlla(sorted(s0.get('reazioni') or []) == sorted(sentite), 'api statistiche, carriera: reazioni')
        controlla(api('reazioni', partita=999).get('reazioni') == [], 'api reazioni di una partita che non c\'e\': vuota')
        chromium, ws_url = await avvia_browser()
        async with websockets.connect(ws_url, max_size=2 ** 26) as ws:
            pg = Pagina(ws)
            await pg.avvia()
            for livello in (0, 1, 2):
                esiti['livello_%d' % livello] = await fotografa(pg, sito, livello, reazioni, nomi, sentite, bitalbum)
            if '--foto' in sys.argv:
                await foto(pg)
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
    esiti['php'] = avvisi
    controlla(not avvisi, 'nessun avviso di PHP (%d)' % len(avvisi))
    json.dump(esiti, open(os.path.join(QUI, 'esiti_col.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    falliti = [t for ok, t in CONTROLLI if not ok]
    print('\n%d controlli, %d non tornano' % (len(CONTROLLI), len(falliti)))
    return 1 if falliti else 0


if __name__ == '__main__':
    sys.exit(asyncio.get_event_loop().run_until_complete(principale()))
