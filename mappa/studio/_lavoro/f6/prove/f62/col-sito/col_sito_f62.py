#!/usr/bin/env python3
"""Collaudo del sito delle reazioni (F6.2), 9/10/2026: il verificatore, indipendente da f62/sito/col_f62.py.

Una copia usa e getta di mappa/web in SCRATCH, servita da php -S (router come il .htaccess, CSP di Apache).
Fase A, una partita gia' avviata (PROGETTO_F6.md par. 5.1): il sito di prima della F6.2 (dati di f62/sito/prima, senza
reazioni.json) e il cronista di prima (f62/sito/prima/cronista.py, in una cartella con gli altri moduli di mappa/), su
stati scritti in privato/vivo.json; uno degli stati ha gia' il bit 2 di Lord British (R02 sentita con la build nuova e il
cronista vecchio). Fase B: i dati e il cronista di oggi sulla stessa cronaca; reazioni nuove (R04, R07, R06 e il karma che
si rispegne e si riaccende, R31 portata da un caricamento, R09). Poi: la cronaca di prima intatta, la memoria, le righe,
le api, e nel browser (chromium senza testa, CDP) Diario, Personaggi, Annali, Traguardi e Mappa ai tre livelli di spoiler,
con la ricerca nel testo delle pagine di ogni battuta, riassunto e riga di diario delle reazioni non sentite.

Uso: python3 col_sito_f62.py SCRATCH   (php 127.0.0.1:8883, CDP 9483; processi chiusi alla fine). Scrive esiti.json accanto.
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
PRIMA = U6 + '/mappa/studio/_lavoro/f6/prove/f62/sito/prima'
S = os.path.abspath(sys.argv[1])
PORTA, CDP = 8883, 9483
BASE = 'http://127.0.0.1:%d' % PORTA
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
ESITI = {}


def controlla(ok, testo):
    CONTROLLI.append((bool(ok), testo))
    print('%s %s' % ('ok ' if ok else 'NO ', testo), flush=True)
    return bool(ok)


def prepara():
    d = os.path.join(S, 'sito')
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(WEB, d, ignore=shutil.ignore_patterns('tessere'), symlinks=True)
    os.symlink(WEB + '/tessere', d + '/tessere')
    for x in os.listdir(d + '/privato'):
        if x != '.htaccess':
            p = os.path.join(d, 'privato', x)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(d + '/privato/appunti', exist_ok=True)
    # il cronista di prima, accanto agli altri moduli di oggi (la F6.2 ha cambiato solo cronista.py)
    m = os.path.join(S, 'mappa_prima')
    shutil.rmtree(m, ignore_errors=True)
    os.makedirs(m)
    for f in os.listdir(MAPPA):
        if f.endswith('.py') and f != 'cronista.py':
            os.symlink(os.path.join(MAPPA, f), os.path.join(m, f))
    shutil.copy(os.path.join(PRIMA, 'cronista.py'), os.path.join(m, 'cronista.py'))
    return d, os.path.join(m, 'cronista.py')


def dati_di_prima(sito):
    for f in ('album.json', 'catalogo.json', 'indizi.json', 'traguardi_generali.json'):
        shutil.copy(os.path.join(PRIMA, f), os.path.join(sito, 'dati', f))
    os.remove(os.path.join(sito, 'dati', 'reazioni.json'))


def dati_di_oggi(sito):
    for f in ('album.json', 'catalogo.json', 'indizi.json', 'traguardi_generali.json', 'reazioni.json'):
        shutil.copy(os.path.join(WEB, 'dati', f), os.path.join(sito, 'dati', f))


T0 = [time.time()]


def scrivi_vivo(sito, cronista, s):
    tmp = os.path.join(sito, 'privato', 'vivo.json.tmp')
    json.dump(s, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False)
    p = os.path.join(sito, 'privato', 'vivo.json')
    os.replace(tmp, p)
    T0[0] = max(T0[0] + 1, time.time())
    os.utime(p, (T0[0], T0[0]))
    r = subprocess.run([sys.executable, cronista, '--sito', sito, '--una-volta'], capture_output=True, text=True,
                       timeout=120)
    controlla(r.returncode == 0 and 'Traceback' not in r.stderr, 'cronista %s --una-volta (rc %d%s)' % (
        'prima' if 'mappa_prima' in cronista else 'oggi', r.returncode,
        ', ' + r.stderr.strip()[-300:] if 'Traceback' in r.stderr else ''))
    return r


def flag_hex(bit):
    b = bytearray(256)
    for n, v in (bit or {}).items():
        b[n] |= v
    return b.hex()


def stato(flag, ora='10:00', data='7-05-0161', karma=81, x=307, y=352, z=0, gargoyle=0, membri=(), inv=(),
          caricamenti=1):
    comp = [{'n': 1, 'nome': 'Collaudo', 'x': x, 'y': y, 'z': z, 'liv': 3, 'pf': 90, 'pfmax': 90, 'esp': 370,
             'for': 23, 'des': 17, 'int': 16, 'pm': 32, 'pmmax': 32, 'stato': 0, 'obj': 410}]
    for n, nm in ((2, 'Dupre'), (3, 'Shamino'), (4, 'Iolo')) + tuple(membri):
        comp.append({'n': n, 'nome': nm, 'x': x, 'y': y, 'z': z, 'liv': 3, 'pf': 80, 'pfmax': 80, 'esp': 300,
                     'for': 20, 'des': 20, 'int': 15, 'pm': 0, 'pmmax': 0, 'stato': 0, 'obj': 410})
    return {'motore': 'ScummVM', 'x': x, 'y': y, 'z': z, 'ora': ora, 'data': data, 'karma': karma, 'nome': 'Collaudo',
            'quest': 0, 'gargoyle': gargoyle, 'veicolo': 0, 'alcol': 0, 'riposo': 0, 'finale': 0, 'ritratto': 6,
            'compagnia': comp, 'caduti': [], 'flag': flag_hex(flag), 'timer': [0] * 16,
            'pietre': [list(p) for p in PIETRE], 'inventario': [list(o) for o in inv], 'morti_sessione': 0,
            'caricamenti': caricamenti, 'nuova': 0, 'libro': []}


def istantanea(sito):
    db = sqlite3.connect(os.path.join(sito, 'privato', 'cronaca.sqlite'))
    out = {
        'partite': [list(r) for r in db.execute('SELECT id, unita_in FROM partite ORDER BY id')],
        'eventi': [list(r) for r in db.execute('SELECT id, partita, tipo, testo, rif, gioco FROM eventi ORDER BY id')],
        'passi': sorted([list(r) for r in db.execute('SELECT partita, quest, passo FROM passi')]),
        'traguardi': sorted([list(r) for r in db.execute('SELECT partita, traguardo FROM traguardi')]),
        'memoria': {'%s/%s' % (p, k): json.loads(v) for p, k, v in db.execute('SELECT partita, chiave, valore FROM memoria')},
    }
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

    async def testo(self):
        """Tutto il testo della pagina, anche quello dentro <details> chiusi e nei title/alt (textContent)."""
        return await self.valuta("(function(){var t=document.body.textContent;"
                                 "[].forEach.call(document.querySelectorAll('[title],[alt],[aria-label]'),function(e){"
                                 "t+=' '+(e.getAttribute('title')||'')+' '+(e.getAttribute('alt')||'')+' '+(e.getAttribute('aria-label')||'');});"
                                 "return t.replace(/\\s+/g,' ');})()")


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
    for _ in range(600):
        try:
            lista = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % CDP, timeout=1))
            pagine = [x for x in lista if x.get('type') == 'page']
            if pagine:
                return p, pagine[0]['webSocketDebuggerUrl']
        except OSError:
            pass
        time.sleep(0.2)
    p.terminate()
    p.wait(20)
    raise RuntimeError('chromium non risponde')


def frammenti(r):
    """I pezzi di testo che rivelano una reazione: battuta (senza virgolette, primi 50 caratteri), riassunto, riga di
    diario."""
    b = re.sub(r'["«»]', '', r.get('battuta') or '').strip()
    return [x for x in (b[:50], r.get('riassunto'), r.get('diario')) if x]


SCHEDA_JS = ("(function(){var n=document.getElementById('scheda-nome'),c=document.getElementById('scheda-corpo');"
             "if(!n||!c||n.textContent!==%s||!c.innerText.trim())return null;"
             "var s=[].filter.call(c.querySelectorAll('section'),function(x){var h=x.querySelector('h3');return h&&/^Ti ha parlato di/.test(h.textContent);})[0];"
             "return {nome:n.textContent, parlato:s?s.innerText:null, tutto:c.innerText};})()")


async def pagine(pg, livello, R, sentite, nomi):
    imposta_spoiler(livello)
    non = {k: r for k, r in R.items() if k not in sentite}
    esito = {}
    elenco = [('diario', '/diario.php', "!!document.querySelector('#cronaca li.evento')"),
              ('annali', '/statistiche.php#riquadro-sapere',
               "(function(){var d=document.getElementById('riquadro-sapere');return d&&/Abitanti conosciuti/.test(d.innerText);})()"),
              ('traguardi', '/traguardi.php', "!!document.querySelector('#griglia article.traguardo')"),
              ('mappa', '/index.php', "document.readyState==='complete'"),
              ('personaggi', '/personaggi.php', "document.getElementById('album').getAttribute('aria-busy')==='false'")]
    for nome, url, pronto in elenco:
        await pg.vai(BASE + url)
        ok = await pg.aspetta(pronto, 30)
        await asyncio.sleep(1.5)
        t = await pg.testo()
        esito[nome] = {'pronta': bool(ok), 'console': list(pg.errori)}
        controlla(ok, 'livello %d, %s: la pagina si carica' % (livello, nome))
        controlla(not pg.errori, 'livello %d, %s: console pulita %s' % (livello, nome, pg.errori[:3]))
        if livello < 2:
            trovati = [(k, f) for k, r in non.items() for f in frammenti(r) if f in t]
            esito[nome]['rivelate'] = trovati
            controlla(not trovati, 'livello %d, %s: nessuna reazione non sentita nel testo %s' % (livello, nome, trovati[:4]))
        if nome == 'annali':
            m = re.search(r'Voci su di te\s*(\d+)/(\d+)', t)
            esito[nome]['voci'] = m.group(0) if m else None
            controlla(m and int(m.group(1)) == len({(R[k]['npc'], R[k]['bit']) for k in sentite}) and int(m.group(2)) == 18,
                      'livello %d, Annali: %s' % (livello, m.group(0) if m else 'manca «Voci su di te»'))
        if nome == 'traguardi':
            g = await pg.valuta("[].map.call(document.querySelectorAll('#griglia article.traguardo'),function(x){return x.innerText.replace(/\\s+/g,' ');})")
            esito[nome]['nuovi'] = [x for x in g if re.search(r'Sulla bocca|malelingue|gargoyle a corte', x)]
    # le schede
    esito['schede'] = {}
    for n in (5, 7, 6, 15, 39, 33, 13, 25):
        await pg.vai(BASE + '/personaggi.php#png=%d' % n)
        r = await pg.aspetta(SCHEDA_JS % json.dumps(nomi[n]), 25) or {'errore': 'scheda non aperta'}
        await asyncio.sleep(0.6)
        r['console'] = list(pg.errori)
        esito['schede'][n] = r
        controlla(not pg.errori, 'livello %d, scheda %d %s: console pulita %s' % (livello, n, nomi[n], pg.errori[:3]))
        if livello < 2 and 'tutto' in r:
            trovati = [(k, f) for k, x in non.items() for f in frammenti(x) if f in r['tutto']]
            controlla(not trovati, 'livello %d, scheda %s: nessuna reazione non sentita %s' % (livello, nomi[n], trovati))
        parlato = r.get('parlato') or ''
        # la nota in coda: il karma lo nomina solo se una reazione al karma di quel personaggio e' sentita (o con
        # «Tutto»); «una volta sola» non vale per chi la dice sempre (R07, Nystul, D13 a)
        karma_sentita = any(R[k].get('tipo') == 'karma' and R[k]['npc'] == n for k in sentite)
        if parlato and livello < 2 and not karma_sentita:
            controlla('karma' not in parlato, 'livello %d, scheda %s: la nota non annuncia una reazione al karma non sentita'
                      % (livello, nomi[n]))
        if parlato and any(R[k].get('sempre') and R[k]['npc'] == n for k in sentite):
            controlla('una volta sola.' not in parlato, 'livello %d, scheda %s: la nota non dice «una volta sola» per R07, '
                      'detta a ogni visita' % (livello, nomi[n]))
    return esito


async def principale():
    sito, cronista_prima = prepara()
    cronista_oggi = os.path.join(MAPPA, 'cronista.py')
    R = {r['id']: r for r in json.load(open(os.path.join(WEB, 'dati', 'reazioni.json'), encoding='utf-8'))['reazioni']}
    album = json.load(open(os.path.join(WEB, 'dati', 'album.json'), encoding='utf-8'))
    nomi = {p['id']: p.get('nome') for p in album}
    # ---- fase A: il sito e il cronista di prima della F6.2
    dati_di_prima(sito)
    F = {5: 0x01, 2: 0x01, 3: 0x01, 4: 0x01}
    scrivi_vivo(sito, cronista_prima, stato(F, ora='09:00'))
    F.update({7: 0x01, 6: 0x01, 33: 0x01, 15: 0x01, 13: 0x01})
    scrivi_vivo(sito, cronista_prima, stato(F, ora='09:30'))
    scrivi_vivo(sito, cronista_prima, stato(F, ora='10:00', inv=[(242, 0)]))           # la Runa dell'Onesta'
    F[5] |= 1 << 2                                                                       # R02 con il cronista vecchio
    scrivi_vivo(sito, cronista_prima, stato(F, ora='10:30', inv=[(242, 0)], gargoyle=1))
    prima = istantanea(sito)
    ESITI['prima'] = prima
    # ---- fase B: i dati e il cronista di oggi
    dati_di_oggi(sito)
    F[193] = 0x01                                                                        # meditato a Compassione
    F[7] |= 1 << 1                                                                       # R04
    scrivi_vivo(sito, cronista_oggi, stato(F, ora='11:00', inv=[(242, 0)], gargoyle=1))
    F[33] |= 0x80
    F[6] |= 1 << 1                                                                       # R07 (Nystul)
    scrivi_vivo(sito, cronista_oggi, stato(F, ora='11:30', inv=[(242, 0)], gargoyle=1))
    F[7] |= 1 << 3                                                                       # R06 col karma a 15
    scrivi_vivo(sito, cronista_oggi, stato(F, ora='12:00', inv=[(242, 0)], gargoyle=1, karma=15))
    F[7] &= ~(1 << 3)                                                                    # risale a 35: rispento
    scrivi_vivo(sito, cronista_oggi, stato(F, ora='12:30', inv=[(242, 0)], gargoyle=1, karma=35))
    F[7] |= 1 << 3                                                                       # ricade: niente riga
    scrivi_vivo(sito, cronista_oggi, stato(F, ora='13:00', inv=[(242, 0)], gargoyle=1, karma=15))
    F[39] = 0x03                                                                         # R31 da un caricamento
    scrivi_vivo(sito, cronista_oggi, stato(F, ora='14:00', inv=[(242, 0)], gargoyle=1, karma=15, caricamenti=2,
                                           x=930, y=270))
    F[13] |= 1 << 6
    F[15] |= 1 << 6                                                                      # R09
    scrivi_vivo(sito, cronista_oggi, stato(F, ora='15:00', inv=[(242, 0), (243, 0)], gargoyle=1, karma=15,
                                           caricamenti=2, x=379, y=407))
    dopo = istantanea(sito)
    ESITI['dopo'] = dopo
    pid = max(p[0] for p in dopo['partite'] if p[1] is None)
    # la partita di prima non perde nulla
    ev_prima = [e for e in prima['eventi']]
    controlla(dopo['eventi'][:len(ev_prima)] == ev_prima, 'par. 5.1: le %d righe di prima restano uguali' % len(ev_prima))
    controlla(set(map(tuple, prima['passi'])) <= set(map(tuple, dopo['passi'])), 'par. 5.1: i passi di prima restano')
    controlla(set(map(tuple, prima['traguardi'])) <= set(map(tuple, dopo['traguardi'])), 'par. 5.1: i traguardi di prima restano')
    perse = [k for k in prima['memoria'] if k not in dopo['memoria']]
    controlla(not perse, 'par. 5.1: nessuna chiave di memoria persa %s' % perse)
    for k, v in prima['memoria'].items():
        if isinstance(v, dict) and k in dopo['memoria']:
            sbloccati = {t for _, t in dopo['traguardi']}
            mancano = [c for c in v if c not in dopo['memoria'][k] and not (k.endswith('/avanzamento') and c in sbloccati)]
            controlla(not mancano, 'par. 5.1: memoria %s, nessun campo perso %s' % (k, mancano))
    righe = [(e[2], e[4]) for e in dopo['eventi'] if e[2] == 'reazione']
    controlla(righe == [('reazione', 'R04'), ('reazione', 'R07'), ('reazione', 'R06'), ('reazione', 'R09')],
              'righe reazione %s' % righe)
    mem = dopo['memoria'].get('%d/reazioni' % pid)
    controlla(mem == ['R02', 'R04', 'R07', 'R06', 'R31', 'R09'], 'memoria reazioni %s' % mem)
    tr = [t for p, t in dopo['traguardi'] if p == pid]
    controlla('le_malelingue' in tr and 'un_gargoyle_a_corte' not in tr and 'sulla_bocca_di_tutti' not in tr,
              'traguardi: le_malelingue sì, gli altri no')
    av = (dopo['memoria'].get('%d/avanzamento' % pid) or {}).get('sulla_bocca_di_tutti')
    controlla(av == [5, 15], 'avanzamento di Sulla bocca di tutti %s (atteso [5, 15])' % av)
    ESITI['diario_gioco'] = open(os.path.join(sito, 'privato', 'diario_gioco.txt'), encoding='latin-1').read()
    # ---- php e browser
    router = os.path.join(S, 'router.php')
    open(router, 'w').write(ROUTER)
    phplog = os.path.join(S, 'php.log')
    php = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % PORTA, '-t', sito, router], stdout=open(phplog, 'a'),
                           stderr=subprocess.STDOUT, env=dict(os.environ, PHP_CLI_SERVER_WORKERS='4'))
    chromium = None
    try:
        time.sleep(1)
        a = api('reazioni', partita=pid)
        ESITI['api_reazioni'] = a
        controlla([x['id'] for x in a['reazioni']] == ['R04', 'R07', 'R06', 'R09', 'R02', 'R31'],
                  'api reazioni: prima quelle con la riga, poi quelle senza %s' % [x['id'] for x in a['reazioni']])
        controlla(all(x['gioco'] is None for x in a['reazioni'] if x['id'] in ('R02', 'R31')), 'api reazioni: senza data R02 e R31')
        st = api('statistiche', partita=pid)
        controlla(st.get('reazioni') == mem, 'api statistiche della partita: %s' % st.get('reazioni'))
        st0 = api('statistiche', partita=0)
        controlla(sorted(st0.get('reazioni') or []) == sorted(mem), 'api statistiche, carriera: %s' % st0.get('reazioni'))
        sentite = set(mem)
        chromium, ws_url = await avvia_browser()
        async with websockets.connect(ws_url, max_size=2 ** 26) as ws:
            pg = Pagina(ws)
            await pg.avvia()
            for livello in (0, 1, 2):
                ESITI['livello_%d' % livello] = await pagine(pg, livello, R, sentite, nomi)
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
    ESITI['php'] = avvisi
    controlla(not avvisi, 'nessun avviso di PHP (%d)' % len(avvisi))
    json.dump(ESITI, open(os.path.join(QUI, 'esiti.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    falliti = [t for ok, t in CONTROLLI if not ok]
    print('\n%d controlli, %d non tornano' % (len(CONTROLLI), len(falliti)))
    for t in falliti:
        print('  NO', t)
    return 1 if falliti else 0


if __name__ == '__main__':
    sys.exit(asyncio.run(principale()))
