#!/usr/bin/env python3
"""Le prove del leggio sulla rete di casa (onda 4): il portiere mappa/rete.py visto da chi vuole entrare.

    python3 mappa/strumenti/prova_rete.py               tutte (esce con 0 solo se passano; un mezzo minuto)
    python3 mappa/strumenti/prova_rete.py --racconta    con una riga per prova (per il resoconto della revisione)

Tutto gira su questo computer e niente ascolta fuori dal loopback: la «rete di casa» qui e' 127.0.0.2, i dispositivi sono
127.0.0.3, .4, .5... (gli indirizzi da cui partono i collegamenti), le porte stanno fra 8432 e 8439. Il sito e' una copia
temporanea con una partita finta e, negli appunti e in privato/, parole segrete che dalla rete non devono uscire mai.

1. Il codice QR: un lettore scritto qui, che non usa niente di quello che disegna (formato, maschera, byte di correzione,
   testo), rilegge tutte le lunghezze possibili.
2. Le due liste chiuse (rete.py e inc/sicurezza.php) sono la stessa; i lavori delle agende del leggio quelli di app.js; le
   persone vicine stanno dove le mette U6.Agenda di comune.js (con Node, se c'e').
3. La chiave con un orologio finto: attesa dopo cinque sbagli (la giusta entra lo stesso), raddoppio, tetto, scadenza,
   dispositivi al massimo.
4. Il portiere davanti a un sito finto, che racconta che cosa gli arriva: nessuna intestazione del dispositivo passa; senza
   la conferma del sito non si inoltra niente.
5. servi.sh, senza e con --rete, sul sito di prova: che cosa ascolta; senza chiave, con una sbagliata o di prima, col
   cookie di un altro dispositivo; Host falsi (DNS rebinding); altre origini; percorsi strani; metodi di scrittura;
   X-Forwarded-*; richieste lente, enormi, attaccate; due dispositivi insieme; che cosa risponde l'API ai tre livelli di
   spoiler; che cosa esce (niente appunti, niente privato/); chiave mai negli argomenti o nei registri; tutto chiuso alla
   fine, anche se il lanciatore muore di colpo.
6. avvia.sh --rete con un gioco finto.
7. Le chiusure difficili: tanti segnali insieme (il terminale chiuso ne manda due), il portiere ucciso o che non parte (il
   sito non resta orfano), il lanciatore morto prima che il portiere ascolti.
"""
import http.client
import importlib.util
import itertools
import json
import os
import re
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer

QUI = os.path.dirname(os.path.abspath(__file__))
MAPPA = os.path.dirname(QUI)
PROGETTO = os.path.dirname(MAPPA)
WEB = os.path.join(MAPPA, 'web')
CASA = '127.0.0.2'                       # l'«indirizzo di casa» delle prove
TELEFONO, TABLET, ESTRANEO = '127.0.0.3', '127.0.0.4', '127.0.0.5'
SEGRETO = 'SEGRETOdaNONleggere'          # negli appunti e in privato/

spec = importlib.util.spec_from_file_location('rete', os.path.join(MAPPA, 'rete.py'))
rete = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(rete)

FALLITE = []
PROVE = 0
RACCONTA = '--racconta' in sys.argv[1:]
LUCCHETTO = threading.Lock()


def prova(cond, nome):
    global PROVE
    with LUCCHETTO:
        PROVE += 1
        if not cond:
            FALLITE.append(nome)
            print('FALLITA:', nome)
        elif RACCONTA:
            print('  si  ', nome)


def leggi(*p):
    with open(os.path.join(*p), encoding='utf-8') as f:
        return f.read()


# --- 1. il codice QR ------------------------------------------------------------------------------------------------
def leggi_qr(m):
    """Il testo di un codice QR a byte, correzione M, versioni 1-6, dalle regole della ISO/IEC 18004; ValueError se non torna."""
    n = len(m)
    versione = (n - 17) // 4
    # le quindici cifre del formato, lette nei due posti
    uno = [m[8][c] for c in (0, 1, 2, 3, 4, 5, 7, 8)] + [m[r][8] for r in (7, 5, 4, 3, 2, 1, 0)]
    due = [m[n - 1 - i][8] for i in range(7)] + [m[8][n - 8 + i] for i in range(8)]
    if uno != due or not m[n - 8][8]:
        raise ValueError('formato')
    f = int(''.join(map(str, uno)), 2) ^ 0b101010000010010
    v = f
    for i in range(14, 9, -1):
        if v >> i & 1:
            v ^= 0b10100110111 << (i - 10)
    if v or f >> 13 != 0:
        raise ValueError('correzione del formato, o livello diverso da M')
    k = f >> 10 & 7
    regola = [lambda i, j: (i + j) % 2, lambda i, j: i % 2, lambda i, j: j % 3, lambda i, j: (i + j) % 3, lambda i, j: (i // 2 + j // 3) % 2,
              lambda i, j: (i * j) % 2 + (i * j) % 3, lambda i, j: ((i * j) % 2 + (i * j) % 3) % 2, lambda i, j: ((i + j) % 2 + (i * j) % 3) % 2][k]

    def fisso(r, c):
        return (r < 9 and (c < 9 or c >= n - 8)) or (r >= n - 8 and c < 9) or r == 6 or c == 6 or \
            (versione > 1 and n - 9 <= r <= n - 5 and n - 9 <= c <= n - 5)
    for r0, c0 in ((3, 3), (3, n - 4), (n - 4, 3)):         # i mirini
        for r in range(-3, 4):
            for c in range(-3, 4):
                if m[r0 + r][c0 + c] != (max(abs(r), abs(c)) != 2):
                    raise ValueError('mirino')
    bit, colonne = [], [c for c in range(n - 1, 0, -2) if c > 6] + [5, 3, 1]
    for i, c in enumerate(colonne):
        for r in (range(n) if i % 2 else range(n - 1, -1, -1)):
            for j in (c, c - 1):
                if not fisso(r, j):
                    bit.append(m[r][j] ^ (regola(r, j) == 0))
    parole = [int(''.join(map(str, bit[i:i + 8])), 2) for i in range(0, len(bit) // 8 * 8, 8)]
    blocchi, dati, corr = {1: (1, 16, 10), 2: (1, 28, 16), 3: (1, 44, 26), 4: (2, 32, 18), 5: (2, 43, 24), 6: (4, 27, 16)}[versione]
    if len(parole) != blocchi * (dati + corr):
        raise ValueError('lunghezza')

    def per(a, b):                                          # il prodotto in GF(256), senza tavole
        t = 0
        while b:
            t ^= a if b & 1 else 0
            a = a << 1 ^ (0x11d if a & 128 else 0)
            b >>= 1
        return t
    testo = []
    for b in range(blocchi):
        parola = parole[b:blocchi * dati:blocchi] + parole[blocchi * dati + b::blocchi]
        alfa = 1
        for _ in range(corr):                               # le sindromi: tutte zero se la correzione e' giusta
            s = 0
            for x in parola:
                s = per(s, alfa) ^ x
            if s:
                raise ValueError('byte di correzione')
            alfa = per(alfa, 2)
        testo += parola[:dati]
    bit = ''.join(format(x, '08b') for x in testo)
    if bit[:4] != '0100':
        raise ValueError('modo')
    quanti = int(bit[4:12], 2)
    return bytes(int(bit[12 + 8 * i:20 + 8 * i], 2) for i in range(quanti)).decode('utf-8')


def prove_qr():
    guasti, maschere = [], set()
    for n in range(1, 107):
        t = ('http://192.168.100.200:8090/?chiave=' + rete.ALFABETO * 4)[:n] if n % 3 else 'è' * (n // 2) + 'x' * (n % 2)
        try:
            m = rete.qr(t)
            maschere.add(tuple(m[8][2:5]))
            if leggi_qr(m) != t:
                guasti.append((n, 'testo diverso'))
        except (ValueError, KeyError, IndexError) as e:
            guasti.append((n, str(e)))
    prova(not guasti, 'QR: le 106 lunghezze si rileggono con un lettore indipendente: %s' % guasti[:4])
    prova(len(maschere) >= 4, 'QR: le maschere cambiano col contenuto')
    storto = rete.qr('http://192.168.1.10:8090/')
    storto[12][12] ^= 1
    try:
        leggi_qr(storto)
        prova(False, 'QR: il lettore si accorge di un quadretto sbagliato')
    except ValueError:
        prova(True, 'QR: il lettore si accorge di un quadretto sbagliato')
    try:
        rete.qr('x' * 107)
        prova(False, 'QR: un testo troppo lungo e\' un errore')
    except ValueError:
        prova(True, 'QR: un testo troppo lungo e\' un errore')


# --- 2. le copie che non devono divergere -----------------------------------------------------------------------------
def prove_copie():
    php = leggi(WEB, 'inc', 'sicurezza.php')
    m = re.search(r"preg_match\('~\^/\(\?:'(.*?)\)\(\?:\\\?v=\[0-9a-z\]\{1,16\}\)\?\$~D'", php, re.S)
    lista = ''.join(re.findall(r"'([^']*)(?:'|\Z)", m[1])) if m else ''
    prova(lista and '/(?:' + lista + ')' == rete.STATICI.pattern, 'le due liste chiuse (rete.py e sicurezza.php) sono la stessa')
    prova("$uri === '%s' || $uri === '%s?%s'" % (rete.PAGINA, rete.DATI, rete.RICHIESTA) in php, 'la pagina e la richiesta dei dati sono le stesse')
    coppie = r"(0x[0-9a-f]+|\d+)\s*(?:=>|:)\s*'([^']*)'"
    js = re.search(r'var LAVORI = \{(.*?)\n  \};', leggi(WEB, 'assets', 'app.js'), re.S)
    mio = re.search(r'const LEGGIO_LAVORI = \[(.*?)\];', leggi(WEB, 'inc', 'api_leggio.php'), re.S)
    uno, due = ({int(k, 0): v for k, v in re.findall(coppie, t[1])} if t else {} for t in (js, mio))
    prova(len(uno) > 15 and uno == due, 'i lavori delle agende sono quelli di app.js')


# --- 3. la chiave, con un orologio finto --------------------------------------------------------------------------------
def prove_chiave():
    adesso = [1000.0]
    c = rete.Chiave(lambda: adesso[0])
    prova(len(c.chiave) == 16 and set(c.chiave) <= set(rete.ALFABETO) and len(rete.ALFABETO) == 32, 'la chiave ha 80 bit a caso')
    prova(len({rete.Chiave().chiave for _ in range(200)}) == 200, 'e ogni avvio ne ha una sua')
    g, _ = c.presenta('a', c.a_gruppi().upper())
    prova(g and c.valido('a', g) and not c.valido('b', g), 'la chiave si puo\' scrivere coi trattini e maiuscola; il gettone vale per un dispositivo solo')
    esiti = [c.presenta('x', 'sbagliata')[1] for _ in range(5)]
    prova(esiti == [0, 0, 0, 0, 60], 'cinque chiavi sbagliate: un minuto d\'attesa %s' % esiti)
    prova(c.presenta('x', 'sbagliata') == (None, 60 + 1), 'e intanto le sbagliate non si contano nemmeno')
    prova(c.presenta('y', c.chiave)[0] is not None, 'gli altri dispositivi entrano')
    attese = []
    for _ in range(7):
        adesso[0] += 901
        attese.append(c.presenta('x', 'ancora')[1])
    prova(attese == [120, 240, 480, 900, 900, 900, 900], 'l\'attesa raddoppia fino a un quarto d\'ora %s' % attese)
    adesso[0] += 901
    c.presenta('x', 'ancora')
    prova(c.presenta('x', 'ancora')[1] > 0 and c.presenta('x', c.chiave)[0] is not None, 'durante l\'attesa la chiave giusta entra lo stesso')
    prova(c.presenta('x', 'sbagliata') == (None, 0), '...e il conto degli sbagli ricomincia')
    vecchio = c.presenta('z', c.chiave)[0]
    adesso[0] += rete.DURATA + 1
    prova(not c.valido('z', vecchio) and 'z' not in c.noti(), 'il gettone scade, e con lui i posti di chi ha la chiave')
    tanti = []
    for i in range(rete.GETTONI + 1):
        adesso[0] += 1
        tanti.append(c.presenta('d%d' % i, c.chiave)[0])
    prova(not c.valido('d0', tanti[0]) and c.valido('d%d' % rete.GETTONI, tanti[-1]) and len(c._gettoni) == rete.GETTONI,
          'al diciassettesimo dispositivo esce quello che non si vede da piu\' tempo')
    for i in range(600):
        c.presenta('n%d' % i, 'x')
    prova(len(c._sbagli) <= 512, 'chi prova da mille indirizzi non riempie la memoria')


# --- arnesi per la rete ---------------------------------------------------------------------------------------------------
def porte_libere(quante):
    """Porte fra 8432 e 8439 libere su 127.0.0.1 e su CASA; se le sta usando un'altra corsa di queste prove, la si aspetta."""
    trovate = aspetta(lambda: (lambda t: t if len(t) >= quante else None)(porte_adesso()), 40) or []
    if len(trovate) < quante:
        raise SystemExit('prova_rete: servono %d porte libere fra 8432 e 8439' % quante)
    return trovate[:quante]


def porte_adesso():
    trovate = []
    for p in range(8432, 8440):
        try:
            with socket.socket() as a, socket.socket() as b:
                for s in (a, b):                            # i collegamenti appena chiusi non contano
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                a.bind(('127.0.0.1', p))
                b.bind((CASA, p))
            trovate.append(p)
        except OSError:
            continue
    return trovate


def in_ascolto():
    """{(indirizzo, porta)} dei TCP in ascolto su questo computer, IPv4 e IPv6 (da /proc)."""
    trovati = set()
    for file in ('/proc/net/tcp', '/proc/net/tcp6'):
        try:
            righe = leggi(file).splitlines()[1:]
        except OSError:
            continue
        for r in righe:
            p = r.split()
            if p[3] == '0A':
                ind, porta = p[1].split(':')
                nome = '.'.join(str(b) for b in bytes.fromhex(ind)[::-1]) if len(ind) == 8 else ind
                trovati.add((nome, int(porta, 16)))
    return trovati


def crudo(porta, byte, da=TELEFONO, tempo=8.0, a=CASA):
    """Manda quei byte cosi' come sono; (stato, intestazioni, corpo), con stato 0 se chiude senza rispondere."""
    dati = b''
    try:
        with socket.create_connection((a, porta), timeout=tempo, source_address=(da, 0)) as s:
            s.sendall(byte)
            while True:
                p = s.recv(65536)
                if not p:
                    break
                dati += p
    except OSError:
        pass
    testa, _, corpo = dati.partition(b'\r\n\r\n')
    righe = testa.decode('latin-1').split('\r\n')
    m = re.match(r'HTTP/1\.1 (\d{3})', righe[0])
    return int(m[1]) if m else 0, [tuple(x.split(': ', 1)) for x in righe[1:] if ': ' in x], corpo


def valore(intestazioni, nome):
    return next((v for k, v in intestazioni if k.lower() == nome.lower()), '')


def chiedi(porta, percorso, metodo='GET', da=TELEFONO, host=None, biscotto='', corpo=b'', a=CASA, **altre):
    righe = ['%s %s HTTP/1.1' % (metodo, percorso)]
    if host != '':
        righe.append('Host: ' + (host or '%s:%d' % (a, porta)))
    if biscotto:
        righe.append('Cookie: %s=%s' % (rete.BISCOTTO, biscotto))
    righe += ['%s: %s' % (k.replace('_', '-'), v) for k, v in altre.items()]
    return crudo(porta, '\r\n'.join(righe).encode('latin-1') + b'\r\n\r\n' + corpo, da, a=a)


# --- 4. il portiere davanti a un sito finto -----------------------------------------------------------------------------
def prove_inoltro(porta_sito, porta):
    arrivate, conferma = [], [True]

    class Finto(BaseHTTPRequestHandler):
        def do_GET(self):
            arrivate.append((self.command, self.path, dict(self.headers.items())))
            self.send_response(200)
            if conferma[0]:
                self.send_header('X-U6-Rete', 'sola-lettura')
            self.send_header('Content-Type', 'text/plain')
            self.send_header('Set-Cookie', 'spia=1')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('X-Powered-By', 'finto')
            self.end_headers()
            if self.command == 'GET':
                self.wfile.write(b'ciao')
        do_HEAD = do_GET

        def log_message(self, *a):
            pass
    finto = HTTPServer(('127.0.0.1', porta_sito), Finto)
    threading.Thread(target=finto.serve_forever, daemon=True).start()
    p = rete.Portiere(CASA, porta, rete.PROVE, porta_sito, rete.Chiave(), lambda t: None)
    ascolto = p.ascolta()
    ferma = threading.Event()
    filo = threading.Thread(target=p.servi, args=(ascolto, lambda: not ferma.is_set()), daemon=True)
    filo.start()
    try:
        g = p.chiave.presenta(TELEFONO, p.chiave.chiave)[0]
        st, inte, corpo = chiedi(porta, '/assets/comune.js?v=12', biscotto=g, X_Forwarded_For='127.0.0.1', X_Forwarded_Host='127.0.0.1',
                                 X_Forwarded_Proto='https', Forwarded='for=127.0.0.1', X_Real_IP='127.0.0.1', X_U6_Rete='0', X_Richiesta='u6mappa',
                                 X_HTTP_Method_Override='POST', X_Original_URL='/index.php', Authorization='Basic eA==', Accept_Encoding='gzip, br',
                                 Range='bytes=0-1', Referer='http://altrove/', User_Agent='spia')
        prova(st == 200 and corpo == b'ciao' and len(arrivate) == 1, 'la richiesta buona passa')
        metodo, percorso, sue = arrivate[-1]
        prova(sue == {'Host': '127.0.0.1:%d' % porta_sito, 'X-U6-Rete': '1', 'Accept-Encoding': 'gzip', 'Connection': 'close'},
              'al sito arrivano solo quattro intestazioni scritte dal portiere, nessuna del dispositivo (X-Forwarded-*, cookie...): %s' % sorted(sue))
        nomi = {k.lower() for k, _ in inte}
        prova(not nomi & {'set-cookie', 'access-control-allow-origin', 'x-powered-by', 'x-u6-rete', 'server'}, 'e al dispositivo solo quelle scelte')
        prova(valore(inte, 'X-Frame-Options') == 'DENY' and valore(inte, 'Cross-Origin-Resource-Policy') == 'same-origin' and
              valore(inte, 'X-Content-Type-Options') == 'nosniff' and valore(inte, 'Referrer-Policy') == 'no-referrer', 'con le intestazioni di sicurezza')
        prima = len(arrivate)
        for percorso, st_ in (('/index.php', 403), ('/api.php?azione=stato', 403), ('/leggio.php?x=1', 303)):
            prova(chiedi(porta, percorso, biscotto=g)[0] == st_, 'il portiere ferma da solo %s' % percorso)
        prova(len(arrivate) == prima, 'e al sito non arriva niente')
        conferma[0] = False
        st, _, corpo = chiedi(porta, '/leggio.php', biscotto=g)
        prova(st == 502 and b'ciao' not in corpo, 'un sito che non conferma la sola lettura (pubblicato prima) non si inoltra')
        prova(rete.pronto(porta_sito)[0] == 4, 'e servi.sh e avvia.sh lo sanno prima di aprire')
        finto.shutdown()
        finto.server_close()
        prova(chiedi(porta, '/leggio.php', biscotto=g)[0] == 502, 'a sito spento: 502')
        prova(rete.pronto(porta_sito)[0] == 3, '...e --controlla dice che e\' spento')
    finally:
        ferma.set()
        filo.join(3)
        ascolto.close()


# --- 5. il sito vero, con servi.sh ------------------------------------------------------------------------------------------
def sito(radice):
    """Una copia del sito con una partita finta e i segreti dove non si deve arrivare."""
    os.makedirs(radice)
    for nome in os.listdir(WEB):
        if nome == 'privato':
            continue
        da, a = os.path.join(WEB, nome), os.path.join(radice, nome)
        if nome == 'inc':
            shutil.copytree(da, a)
        elif nome.endswith('.php'):
            shutil.copy2(da, a)
        else:
            os.symlink(da, a)
    privato = os.path.join(radice, 'privato')
    os.makedirs(os.path.join(privato, 'appunti'))
    with open(os.path.join(privato, 'segreto.txt'), 'w', encoding='utf-8') as f:
        f.write(SEGRETO)
    db = sqlite3.connect(os.path.join(privato, 'appunti', 'appunti.sqlite'))
    db.execute('CREATE TABLE impostazioni (chiave TEXT PRIMARY KEY, valore TEXT NOT NULL)')
    db.execute("INSERT INTO impostazioni VALUES ('spoiler', '1'), ('altro', ?)", (SEGRETO,))
    db.commit()
    db.close()
    vivo(radice)


def vivo(radice, **cambi):
    """Lo stato dal vivo: «Banco» davanti al castello di Britain (vivo.json, come lo scrive il gioco)."""
    v = {'motore': 'ScummVM', 'x': 307, 'y': 365, 'z': 0, 'data': '7-06-0161', 'ora': '10:20', 'karma': 75, 'ritratto': 3, 'flag': '00' * 256,
         'dialogo': 0, 'spia': SEGRETO, 'compagnia': [
             {'n': 1, 'nome': 'Banco', 'pf': 60, 'pfmax': 90, 'liv': 5, 'esp': 313, 'x': 307, 'y': 365, 'z': 0, 'obj': 410, 'stato': 0},
             {'n': 2, 'nome': 'Dupre', 'pf': 7, 'pfmax': 90, 'liv': 5, 'esp': 313, 'x': 308, 'y': 365, 'z': 0, 'obj': 377, 'stato': 1}]}
    v.update(cambi)
    f = os.path.join(radice, 'privato', 'vivo.json')
    with open(f + '.n', 'w', encoding='utf-8') as g:
        json.dump(v, g)
    os.replace(f + '.n', f)


def spoiler(radice, livello):
    db = sqlite3.connect(os.path.join(radice, 'privato', 'appunti', 'appunti.sqlite'))
    db.execute("INSERT OR REPLACE INTO impostazioni VALUES ('spoiler', ?)", (str(livello),))
    db.commit()
    db.close()


def lancia(comando, radice, registro, **ambiente):
    with open(registro, 'wb') as f:
        return subprocess.Popen(comando, env=dict(os.environ, U6_SITO=radice, **ambiente), stdin=subprocess.DEVNULL, stdout=f,
                                stderr=subprocess.STDOUT, start_new_session=True)


def spegni(proc):
    """Alla fine di una prova: tutto il gruppo di processi avviato da lancia()."""
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    proc.wait()


def aspetta(cosa, secondi=15.0):
    fine = time.monotonic() + secondi
    while time.monotonic() < fine:
        r = cosa()
        if r:
            return r
        time.sleep(0.05)
    return cosa()


def chiave_da(registro):
    """La chiave come la leggerebbe chi guarda il terminale."""
    m = re.search(r'e poi la chiave\s+([0-9a-z-]{19})\n', leggi(registro))
    return m and m[1]


def entra(porta, chiave, da):
    st, inte, _ = chiedi(porta, '/?chiave=' + chiave, da=da)
    m = re.match(re.escape(rete.BISCOTTO) + r'=([^;]+);', valore(inte, 'Set-Cookie'))
    return st, inte, m[1] if m else ''


def prove_vive(porta, tmp):
    radice, registro = os.path.join(tmp, 'sito'), os.path.join(tmp, 'terminale.txt')
    sito(radice)
    servi = os.path.join(MAPPA, 'servi.sh')

    # di serie: solo 127.0.0.1, e nessun portiere
    proc = lancia([servi, str(porta)], radice, os.path.join(tmp, 'di_serie.txt'))
    try:
        prova(aspetta(lambda: ('127.0.0.1', porta) in in_ascolto()), 'senza --rete il sito si accende')
        prova({a for a, p in in_ascolto() if p == porta} == {'127.0.0.1'}, 'senza --rete ascolta soltanto 127.0.0.1')
        prova(crudo(porta, b'GET / HTTP/1.1\r\n\r\n')[0] == 0, '...e dalla rete non risponde nessuno')
        prova(chiedi(porta, '/index.php', a='127.0.0.1', da='127.0.0.1')[0] == 200, '...e dal computer il sito e\' quello di sempre')
        # --rete a sito gia' acceso: apre solo la rete, e chiudendola il sito resta
        secondo = lancia([servi, str(porta), '--rete=' + CASA], radice, registro)
        prova(aspetta(lambda: chiave_da(registro)) and (CASA, porta) in in_ascolto(), 'a sito acceso --rete apre soltanto la rete')
        vecchia = chiave_da(registro)
        prova(entra(porta, vecchia, TELEFONO)[0] == 303, '...e la chiave entra')
        secondo.terminate()
        prova(aspetta(lambda: {a for a, p in in_ascolto() if p == porta} == {'127.0.0.1'}, 5), '...e chiudendola il sito resta acceso, solo su 127.0.0.1')
        spegni(secondo)
    finally:
        spegni(proc)
    aspetta(lambda: ('127.0.0.1', porta) not in in_ascolto(), 5)

    proc = lancia([servi, str(porta), '--rete=' + CASA], radice, registro)
    try:
        chiave = aspetta(lambda: chiave_da(registro))
        prova(bool(chiave), 'con --rete il terminale mostra indirizzo, chiave e codice')
        if not chiave:
            print(leggi(registro))
            return
        prova({a for a, p in in_ascolto() if p == porta} == {'127.0.0.1', CASA}, 'con --rete ascoltano 127.0.0.1 (il sito) e l\'indirizzo scelto, mai 0.0.0.0')
        terminale = leggi(registro)
        prova('IN CHIARO' in terminale, 'il terminale dice che il collegamento e\' in chiaro')
        disegno = [r[2:] for r in terminale.splitlines() if re.fullmatch(r'  [ ▄▀█]{30,}', r)]
        quadretti = [[int(ch in s) for ch in r] for r in disegno for s in ('▀█', '▄█')]
        lato = len(quadretti[0]) - 8 if quadretti else 0
        prova(lato > 0 and leggi_qr([r[4:4 + lato] for r in quadretti[4:4 + lato]]) == 'http://%s:%d/?chiave=%s' % (CASA, porta, chiave.replace('-', '')),
              'il codice QR del terminale porta l\'indirizzo e la chiave')
        prove_senza_chiave(porta, chiave, vecchia)
        st, inte, g = entra(porta, chiave.replace('-', ''), TELEFONO)
        b = valore(inte, 'Set-Cookie')
        prova(st == 303 and valore(inte, 'Location') == '/leggio.php' and 'HttpOnly' in b and 'SameSite=Strict' in b and chiave.replace('-', '') not in b,
              'con la chiave: cookie HttpOnly e SameSite=Strict (con un gettone, non la chiave) e la pagina senza chiave nell\'indirizzo')
        g2 = entra(porta, chiave, TABLET)[2]
        prova(g and g2 and g != g2, 'ogni dispositivo ha il suo gettone')
        prove_con_chiave(porta, radice, g, g2, chiave)
        prove_strane(porta, g)
        prove_api(porta, radice, g)
        prove_lente(porta, g, g2)
        prove_tentativi(porta, chiave, registro)
        prove_sito_diretto(porta)
        # la chiave: soltanto nel terminale
        nuda = chiave.replace('-', '')
        argomenti = b''
        for pid in filter(str.isdigit, os.listdir('/proc')):
            try:
                with open('/proc/%s/cmdline' % pid, 'rb') as f:
                    argomenti += f.read()
                if os.getpgid(int(pid)) == proc.pid:
                    with open('/proc/%s/environ' % pid, 'rb') as f:
                        argomenti += f.read()
            except OSError:
                pass
        prova(nuda.encode() not in argomenti and chiave.encode() not in argomenti, 'la chiave non e\' negli argomenti ne\' nell\'ambiente dei programmi')
        testo = leggi(registro)
        prova(len(testo.splitlines()) < 90 and '[200]' not in testo, 'le richieste riuscite non fanno scorrere via il codice (%d righe)' % len(testo.splitlines()))
        prova(testo.count(nuda) + testo.count(chiave) == 1 and g not in testo, 'nel terminale la chiave esce una volta sola, e i gettoni mai')
        prova(not any(nuda in leggi(c, f) for c, _, ff in os.walk(os.path.join(radice, 'privato')) for f in ff if f.endswith(('.log', '.txt', '.json'))),
              'e in privato/ non resta')
        # morire di colpo: ne' la porta sulla rete ne' il sito devono sopravvivere
        os.kill(proc.pid, signal.SIGKILL)
        prova(aspetta(lambda: (CASA, porta) not in in_ascolto(), 5), 'se servi.sh muore di colpo la rete si chiude da sola')
        prova(aspetta(lambda: ('127.0.0.1', porta) not in in_ascolto(), 5), '...e anche il sito')
    finally:
        spegni(proc)
    aspetta(lambda: ('127.0.0.1', porta) not in in_ascolto(), 5)
    proc = lancia([servi, str(porta), '--rete=' + CASA], radice, registro)
    try:
        prova(aspetta(lambda: chiave_da(registro)) and chiave_da(registro) not in (chiave, vecchia), 'al nuovo avvio la chiave e\' un\'altra')
        prova(chiedi(porta, '/leggio.php', biscotto=g)[0] == 403, 'e i cookie di prima non valgono piu\'')
        proc.terminate()
        prova(aspetta(lambda: not [a for a, p in in_ascolto() if p == porta], 5), 'spegnendo servi.sh si chiude tutto')
    finally:
        spegni(proc)


def prove_senza_chiave(porta, chiave, vecchia):
    for p in ('/', '/leggio.php'):
        st, inte, corpo = chiedi(porta, p)
        prova(st == 403 and b'Il leggio vuole la chiave' in corpo and b'comune.js' not in corpo and "default-src 'none'" in valore(inte, 'Content-Security-Policy'),
              'senza chiave %s mostra solo la richiesta della chiave' % p)
    for p in ('/api.php?azione=leggio', '/assets/comune.js', '/tessere/0/6/19/24.png', '/index.php', '/privato/segreto.txt', '/non-esiste'):
        st, _, corpo = chiedi(porta, p)
        prova(st == 403 and corpo == b'Serve la chiave\n', 'senza chiave %s: 403, uguale per cio\' che c\'e\' e cio\' che non c\'e\'' % p)
    prova(chiedi(porta, '/?chiave=' + vecchia)[0] == 403, 'la chiave dell\'avvio di prima non vale')
    prova(chiedi(porta, '/?chiave=' + chiave[:-1])[0] == 403 and chiedi(porta, '/?chiave=')[0] == 403, 'una chiave monca o vuota nemmeno')
    prova(chiedi(porta, '/leggio.php', biscotto='x' * 43)[0] == 403 and chiedi(porta, '/leggio.php', biscotto=chiave)[0] == 403,
          'un cookie inventato, o la chiave messa nel cookie, nemmeno')
    prova(chiedi(porta, '/api.php?azione=leggio&chiave=' + chiave)[0] == 403, 'la chiave si presenta solo alla pagina, non all\'API')
    prova(chiedi(porta, '/?chiave=' + chiave, Sec_Fetch_Site='cross-site')[0] == 403, 'un\'altra pagina non puo\' presentarla al posto vostro')


def prove_con_chiave(porta, radice, g, g2, chiave):
    st, inte, pagina = chiedi(porta, '/leggio.php', biscotto=g)
    testo = pagina.decode('utf-8')
    prova(st == 200 and 'id="carta"' in testo and './avvia.sh' not in testo and 'index.php' not in testo, 'col cookie la pagina c\'e\', senza i rimandi al resto del sito')
    prova(chiave.replace('-', '') not in testo and chiave not in testo and SEGRETO not in testo and 'privato' not in testo, 'e non porta ne\' chiave ne\' privato/')
    prova("connect-src 'self'" in valore(inte, 'Content-Security-Policy') and "frame-ancestors 'none'" in valore(inte, 'Content-Security-Policy') and
          not valore(inte, 'X-Powered-By') and not valore(inte, 'Access-Control-Allow-Origin'), 'con la CSP del sito e senza CORS')
    prova(chiedi(porta, '/leggio.php', metodo='HEAD', biscotto=g)[::2] == (200, b''), 'HEAD risponde senza corpo')
    prova(chiedi(porta, '/', biscotto=g)[0] == 303 and chiedi(porta, '/leggio.php?x=1', biscotto=g)[0] == 303, '/ porta alla pagina, che si apre sempre senza domanda')
    # ogni file che la pagina nomina passa dal portiere: script, fogli, caratteri, immagini, e quelli nei fogli
    # anche quelli che gli script si prendono da se' (lune.js mette il foglio del suo pannello)
    script = ''.join(leggi(WEB, 'assets', n + '.js') for n in ('cielo', 'lune', 'leggio'))
    nomi = set(re.findall(r"'((?:assets|dati)/[\w./-]+\.\w+)'", script)) | set(re.findall(r'(?:src|href)="((?:assets|dati)/[^"]+)"', testo)) | set(re.findall(r'assets/u6/[\w./?=-]+', testo.replace('\\/', '/')))
    for foglio in [n for n in nomi if '.css' in n]:
        cartella = os.path.dirname(foglio.split('?')[0])
        css = chiedi(porta, '/' + foglio, biscotto=g)[2].decode('utf-8')
        nomi |= {os.path.normpath(os.path.join(cartella, u)) for u in re.findall(r'url\(["\']?([\w./-]+)["\']?\)', css)}
    with ThreadPoolExecutor(6) as ex:
        esiti = dict(zip(sorted(nomi), ex.map(lambda n: chiedi(porta, '/' + n, biscotto=g)[0], sorted(nomi))))
    prova(len(esiti) > 20 and set(esiti.values()) == {200}, 'i %d file nominati dalla pagina e dai suoi fogli passano tutti: %s' % (
        len(esiti), {k: v for k, v in esiti.items() if v != 200}))
    prova(chiedi(porta, '/tessere/0/6/19/24.png', biscotto=g)[0] in (200, 404), 'e i quadri della carta (404 se non sono disegnati)')
    # il cookie e' di un dispositivo solo
    prova(chiedi(porta, '/leggio.php', da=ESTRANEO, biscotto=g)[0] == 403, 'il cookie rubato non vale da un altro dispositivo')
    # due dispositivi insieme, dieci richieste ciascuno
    inizio = time.monotonic()
    with ThreadPoolExecutor(20) as ex:
        stati = list(ex.map(lambda i: chiedi(porta, '/api.php?azione=leggio', da=(TELEFONO, TABLET)[i % 2], biscotto=(g, g2)[i % 2])[0], range(20)))
    prova(stati == [200] * 20, 'due dispositivi insieme, venti richieste: tutte servite in %.1f s' % (time.monotonic() - inizio))
    prova(crudo(porta, b'GET / HTTP/1.1\r\nHost: x\r\n\r\n', da='127.0.0.1')[0] == 421, 'e il computer stesso segue le regole di tutti')


def prove_strane(porta, g):
    casa = '%s:%d' % (CASA, porta)
    # Host falsi (DNS rebinding): il nome dell'attaccante che punta all'indirizzo di casa
    for host in ('attaccante.example:%d' % porta, 'localhost:%d' % porta, '127.0.0.1:%d' % porta, CASA, CASA + ':80', casa + '.attaccante.example', casa + '@x', '[::1]:%d' % porta):
        prova(chiedi(porta, '/leggio.php', host=host, biscotto=g)[0] == 421, 'Host %s: 421' % host.replace(str(porta), 'PORTA'))
    prova(chiedi(porta, '/leggio.php', host='', biscotto=g)[0] == 421, 'senza Host: 421')
    prova(crudo(porta, ('GET /leggio.php HTTP/1.1\r\nHost: %s\r\nHost: x\r\n\r\n' % casa).encode())[0] == 400, 'con due Host: 400')
    prova(chiedi(porta, 'http://%s/leggio.php' % casa, biscotto=g)[0] == 403 and chiedi(porta, 'http://attaccante.example/', biscotto=g)[0] == 403,
          'un indirizzo intero nella richiesta (come a un proxy): 403')
    # un'altra origine
    for origine in ('http://attaccante.example', 'null', 'https://' + casa, 'http://127.0.0.1:%d' % porta):
        st, inte, _ = chiedi(porta, '/api.php?azione=leggio', biscotto=g, Origin=origine)
        prova(st == 403 and not valore(inte, 'Access-Control-Allow-Origin'), 'Origin %s: 403 e niente CORS' % origine.replace(str(porta), 'PORTA'))
    prova(chiedi(porta, '/api.php?azione=leggio', biscotto=g, Origin='http://' + casa)[0] == 200, 'dalla sua stessa origine: 200')
    prova(chiedi(porta, '/api.php?azione=leggio', biscotto=g, Sec_Fetch_Site='cross-site')[0] == 403 and
          chiedi(porta, '/assets/comune.js', biscotto=g, Sec_Fetch_Site='same-site')[0] == 403, 'Sec-Fetch-Site di un\'altra pagina: 403')
    # percorsi
    percorsi = ['/privato/segreto.txt', '/privato/appunti/appunti.sqlite', '/privato/vivo.json', '/privato/', '/inc/sicurezza.php', '/index.php', '/diario.php',
                '/dati/quest.json', '/dati/catalogo.json', '/.htaccess', '/assets/', '/assets/app.js', '/tessere/', '/tessere/0/6/019/24.png', '/api.php',
                '/api.php?azione=appunti', '/api.php?azione=stato', '/api.php?azione=impostazioni', '/api.php?azione=vivo', '/api.php?azione=leggio&azione=appunti',
                '/api.php?azione=appunti&azione=leggio', '/api.php?azione=leggio&spoiler=2', '/api.php?azione%3Dleggio', '/api.php?azione=leggio%00',
                '/api.php/x?azione=leggio', '/leggio.php/', '/leggio.php/../index.php', '/leggio.php%00', '/LEGGIO.PHP', '/leggio.php;x', '//leggio.php',
                '/./leggio.php', '/assets/../privato/segreto.txt', '/assets/%2e%2e/privato/segreto.txt', '/assets/..%2fprivato%2fsegreto.txt',
                '/assets/u6/../../privato/segreto.txt', '/assets/%252e%252e/privato/segreto.txt', '/assets\\..\\privato\\segreto.txt',
                '/assets/comune.js/../../privato/segreto.txt', '/assets/comune.js?v=1&x=2', '/assets/comune.js?../privato', '/assets/comune.js%0d%0aX:1',
                '/assets/u6/ritratti/../../../privato/segreto.txt', '/?azione=leggio', '*', 'leggio.php', '/' + 'a' * 1900]
    fuori = {}
    for p in percorsi:
        st, _, corpo = chiedi(porta, p, biscotto=g)
        if st not in (403, 400) or SEGRETO.encode() in corpo:
            fuori[p[:60]] = st
    prova(not fuori, '%d percorsi strani, col cookie buono: tutti 403 o 400 %s' % (len(percorsi), fuori or ''))
    prova(chiedi(porta, '/' + 'a' * 3000, biscotto=g)[0] == 400, 'un indirizzo smisurato: 400')
    # metodi
    for m in ('POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS', 'TRACE', 'PROPFIND', 'get'):
        st, inte, _ = chiedi(porta, '/api.php?azione=leggio', metodo=m, biscotto=g, X_Richiesta='u6mappa')
        prova(st == 405 and valore(inte, 'Allow') == 'GET, HEAD', 'metodo %s: 405' % m)
    prova(chiedi(porta, 'x:443', metodo='CONNECT', biscotto=g)[0] == 405, 'metodo CONNECT: 405')
    prova(chiedi(porta, '/api.php?azione=impostazioni', metodo='GET', biscotto=g, X_HTTP_Method_Override='POST', X_Richiesta='u6mappa')[0] == 403,
          'X-HTTP-Method-Override non fa scrivere')
    # corpi e richieste attaccate (request smuggling)
    prova(chiedi(porta, '/leggio.php', biscotto=g, Content_Length='4', corpo=b'ciao')[0] == 400, 'GET con un corpo: 400')
    prova(chiedi(porta, '/leggio.php', biscotto=g, Transfer_Encoding='chunked', corpo=b'0\r\n\r\n')[0] == 400, 'GET a pezzi (chunked): 400')
    prova(chiedi(porta, '/leggio.php', biscotto=g, corpo=b'GET /index.php HTTP/1.1\r\nHost: %s\r\n\r\n' % casa.encode())[0] == 400, 'due richieste attaccate: 400')
    prova(chiedi(porta, '/leggio.php', biscotto=g, Upgrade='h2c')[0] == 400 and chiedi(porta, '/leggio.php', biscotto=g, Expect='100-continue')[0] == 400,
          'Upgrade ed Expect: 400')
    for nome, byte in (('riga senza versione', b'GET /leggio.php\r\n\r\n'), ('spazio prima dei due punti', b'GET / HTTP/1.1\r\nHost : x\r\n\r\n'),
                       ('intestazione continuata', b'GET / HTTP/1.1\r\nHost: x\r\n y\r\n\r\n'), ('a capo nudo', b'GET / HTTP/1.1\nHost: x\r\n\r\n'),
                       ('byte a caso', bytes(range(256)) + b'\r\n\r\n'), ('un inizio di TLS', b'\x16\x03\x01\x02\x00\x01\x00\r\n\r\n')):
        prova(crudo(porta, byte)[0] == 400, '%s: 400' % nome)
    prova(chiedi(porta, '/leggio.php', biscotto=g, X_Grande='a' * 9000)[0] == 431, 'intestazioni enormi: 431')
    # il corpo smisurato che fa cadere php -S (Content-Length: 1000000000000), piu' volte
    for _ in range(6):
        st = chiedi(porta, '/api.php?azione=impostazioni', metodo='POST', biscotto=g, X_Richiesta='u6mappa', Content_Length='1000000000000')[0]
    prova(st == 405 and chiedi(porta, '/api.php?azione=leggio', biscotto=g)[0] == 200, 'un corpo dichiarato di mille gigabyte non arriva a PHP, che resta in piedi')
    # intestazioni di chi finge un proxy
    finte = {'X_Forwarded_For': '127.0.0.1', 'X_Real_IP': '127.0.0.1', 'X_Forwarded_Host': '127.0.0.1:%d' % porta, 'Forwarded': 'for=127.0.0.1;host=localhost',
             'X_U6_Rete': '0', 'X_Original_URL': '/index.php', 'X_Rewrite_URL': '/index.php'}
    prova(chiedi(porta, '/leggio.php', da=ESTRANEO, **finte)[0] == 403, 'X-Forwarded-* e simili non fanno entrare senza chiave')
    prova(chiedi(porta, '/index.php', biscotto=g, **finte)[0] == 403 and chiedi(porta, '/leggio.php', host='x', biscotto=g, **finte)[0] == 421,
          'e con la chiave non aprono altro')


def prove_api(porta, radice, g):
    def api():
        st, inte, corpo = chiedi(porta, '/api.php?azione=leggio', biscotto=g)
        prova(st == 200 and SEGRETO.encode() not in corpo and valore(inte, 'Cache-Control').startswith('no-store'), 'l\'API risponde, senza segreti e senza cache')
        return json.loads(corpo), corpo.decode('utf-8')
    prova(chiedi(porta, '/leggio.php', biscotto=g)[2].count(SEGRETO.encode()) == 0, 'la pagina non porta le altre impostazioni degli appunti')
    persone = {p['id']: p for p in json.loads(leggi(WEB, 'dati', 'personaggi.json'))}
    catalogo = json.loads(leggi(WEB, 'dati', 'catalogo.json'))['quest']
    passi = [p['testo'] for q in catalogo for p in q['passi'] if len(p.get('testo') or '') > 25]
    chiavi = {'attivo', 'eta', 'spoiler', 'stato', 'compagnia', 'carta', 'fare', 'vicini', 'parlando', 'novita'}
    for livello in (0, 1, 2):
        spoiler(radice, livello)
        vivo(radice, dialogo=5)
        r, grezzo = api()
        prova(set(r) == chiavi and r['spoiler'] == livello and r['attivo'], 'spoiler %d: le chiavi attese, e nient\'altro' % livello)
        prova(r['stato']['luogo'] and [c['nome'] for c in r['compagnia']] == ['Banco', 'Dupre'] and r['compagnia'][1]['veleno'] and r['compagnia'][1]['critica'],
              'spoiler %d: dove siete e la compagnia coi suoi guai' % livello)
        # chi non si e' mai incontrato: contato, e il suo nome non sta da nessuna parte (con «Tutto» si')
        if livello < 2:
            # Shamino e Iolo, che aspettano davanti al trono, si conoscono da prima (Dupre e' in compagnia)
            noti = {v['n'] for v in r['vicini']['noti']} | {f['n'] for f in r['carta']['figure'] if f['chi'] == 'vicino'}
            altri = [p['nome'] for p in persone.values() if p.get('nome') and p['id'] not in (1, 2, 3, 4, 202) and '"nome":"%s"' % p['nome'] in grezzo]
            prova(noti <= {3, 4} and r['vicini']['ignoti'] > 0 and not altri, 'spoiler %d: chi non conoscete si conta soltanto %s' % (livello, altri[:3]))
            prova(not r['parlando']['noto'] and r['parlando']['nome'] != persone[5]['nome'], 'spoiler %d: chi vi parla e non conoscete resta senza nome' % livello)
            fuori = [t for t in passi if t in grezzo]
            prova(not fuori, 'spoiler %d: i passi non compiuti non si raccontano %s' % (livello, fuori[:2]))
        else:
            prova(r['vicini']['noti'] and r['vicini']['ignoti'] == 0 and r['parlando']['nome'] == persone[5]['nome'], 'spoiler 2: coi nomi')
        prova((r['carta']['velo'] is not None) == (livello == 0), 'spoiler %d: il velo solo con «Nessuno»' % livello)
        if livello == 0:
            prova(all(not m['indizi'] and m['qui'] is None for m in r['fare']), 'spoiler 0: ne\' indizi ne\' «siete vicini»')
    # le agende: le stesse di comune.js
    if shutil.which('node'):
        codice = r'''
const fs = require('fs'), vm = require('vm'), [web, data, x, y] = process.argv.slice(1);
const nulla = () => null, finta = { readyState: 'loading', addEventListener: nulla, getElementById: nulla, querySelector: nulla, querySelectorAll: () => [],
  documentElement: { setAttribute: nulla, removeAttribute: nulla, style: { setProperty: nulla } } };
const w = { document: finta, localStorage: { getItem: nulla, setItem: nulla }, addEventListener: nulla, navigator: {}, console, fetch: () => new Promise(() => {}), getComputedStyle: () => ({ getPropertyValue: () => '2' }) };
w.window = w; vm.createContext(w); vm.runInContext(fs.readFileSync(web + '/assets/comune.js', 'utf8'), w);
const pp = JSON.parse(fs.readFileSync(web + '/dati/personaggi.json', 'utf8')), s = w.U6.Agenda.settimana(data), r = {};
for (let ora = 0; ora < 24; ora++) for (const p of pp) { const v = w.U6.Agenda.voce(p.agenda, ora, s); if (v) (r[ora] = r[ora] || {})[p.id] = [v[3], v[4], v[5]]; }
console.log(JSON.stringify(r));'''
        e = subprocess.run(['node', '-e', codice, WEB, '7-06-0161', '307', '365'], capture_output=True, text=True)
        attese = json.loads(e.stdout) if e.returncode == 0 else {}
        spoiler(radice, 2)
        prova(len(attese) == 24, 'le agende di comune.js si leggono con Node %s' % e.stderr[:300])
        diverse, viste = [], 0
        for ora in range(0, 24, 3):
            vivo(radice, ora='%d:30' % ora)
            r, _ = api()
            for f in r['carta']['figure']:
                a = attese.get(str(ora), {}).get(str(f['n'])) if f['chi'] == 'vicino' else None
                if a:
                    viste += 1
                    if a[:2] != [f['x'], f['y']]:
                        diverse.append((ora, f['nome'], a, [f['x'], f['y']]))
        prova(viste > 20 and not diverse, 'le persone vicine stanno dove dice U6.Agenda (%d confronti) %s' % (viste, diverse[:3]))
    else:
        print('prova_rete: manca Node, salto il confronto delle agende')
    # il gioco spento, uno stato a meta', nessuno stato
    f = os.path.join(radice, 'privato', 'vivo.json')
    os.utime(f, (time.time() - 3600,) * 2)
    r, _ = api()
    prova(not r['attivo'] and r['stato'] and r['parlando'] is None, 'a gioco chiuso resta l\'ultimo stato, senza conversazione')
    with open(f, 'w', encoding='utf-8') as h:
        h.write('{"x": 30')
    prova(chiedi(porta, '/api.php?azione=leggio', biscotto=g)[0] == 503, 'uno stato scritto a meta\': 503, da richiedere')
    os.remove(f)
    r, _ = api()
    prova(r['stato'] is None and r['compagnia'] == [] and r['fare'], 'senza stato: la pagina ha comunque da dove cominciare')
    # gli appunti che non si leggono: mai il livello di serie al posto di quello scelto
    a = os.path.join(radice, 'privato', 'appunti', 'appunti.sqlite')
    os.rename(a, a + '.via')
    with open(a, 'wb') as h:
        h.write(b'non un database' * 100)
    prova(chiedi(porta, '/api.php?azione=leggio', biscotto=g)[0] == 503, 'appunti illeggibili: 503, non un livello di spoiler inventato')
    os.replace(a + '.via', a)
    vivo(radice)
    spoiler(radice, 1)


def tieni(porta, da, quanti):
    """Collegamenti cominciati e lasciati li'."""
    fermi = []
    for _ in range(quanti):
        s = socket.create_connection((CASA, porta), timeout=3, source_address=(da, 0))
        try:
            s.sendall(b'GET /leggio.php HTTP/1.1\r\nX: ')
        except OSError:
            pass                                            # gia' chiuso dal portiere: lo conta ancora_aperti
        fermi.append(s)
    return fermi


def ancora_aperti(fermi):
    vivi = []
    for s in fermi:
        try:
            s.settimeout(0.02)
            s.recv(10)                                      # b'': chiuso; dati: una risposta, quindi finito
        except socket.timeout:
            vivi.append(s)
        except OSError:
            pass
    return vivi


def prove_lente(porta, g, g2):
    """Chi apre collegamenti e li tiene li' (slowloris), anche da tanti indirizzi: chi ha la chiave legge lo stesso, e dopo
    cinque secondi si chiudono."""
    inizio = time.monotonic()
    fermi = tieni(porta, ESTRANEO, rete.PER_SCONOSCIUTO + 5)
    time.sleep(0.2)
    vivi = ancora_aperti(fermi)
    prova(len(vivi) == rete.PER_SCONOSCIUTO, 'chi non ha la chiave ha quattro collegamenti, gli altri si chiudono subito (%d)' % len(vivi))
    # dieci indirizzi senza chiave: insieme basterebbero a prendere tutti i posti, due volte e mezza
    folla = [s for i in range(20, 30) for s in tieni(porta, '127.0.0.%d' % i, 10)]
    tempi, letti = [], 0
    for _ in range(12):
        t = time.monotonic()
        letti += chiedi(porta, '/api.php?azione=leggio', da=TABLET, biscotto=g2)[0] == 200
        tempi.append(time.monotonic() - t)
    presi = len(ancora_aperti(folla)) + len(ancora_aperti(vivi))
    prova(letti == 12, 'mentre undici indirizzi senza chiave tengono occupato tutto cio\' che possono il tablet legge (%d su 12)' % letti)
    prova(max(tempi) < 1.5, '...e senza aspettare (al piu\' %.2f s)' % max(tempi))
    prova(0 < presi <= rete.SCONOSCIUTI, '...perche\' senza chiave i posti sono sedici in tutto (%d)' % presi)
    for s in folla:
        s.close()
    risposte = 0
    while vivi and time.monotonic() - inizio < 12:
        for s in list(vivi):
            try:
                s.sendall(b'a')
                s.settimeout(0.02)
                p = s.recv(200)
                risposte += p.startswith(b'HTTP/1.1 408')
                vivi.remove(s)
            except socket.timeout:
                pass
            except OSError:
                vivi.remove(s)
        time.sleep(0.2)
    durata = time.monotonic() - inizio
    prova(not vivi and durata < 8 and risposte > 0, 'una richiesta a goccia a goccia si chiude in cinque secondi (%.1f)' % durata)
    for s in fermi:
        s.close()
    fermi = tieni(porta, TELEFONO, rete.PER_DISPOSITIVO + 6)
    time.sleep(0.2)
    vivi = ancora_aperti(fermi)
    prova(len(vivi) == rete.PER_DISPOSITIVO and chiedi(porta, '/leggio.php', da=TABLET, biscotto=g2)[0] == 200,
          'anche chi ha la chiave ne ha dodici al piu\' (%d), e il tablet legge' % len(vivi))
    for s in fermi:
        s.close()
    t = time.monotonic()
    st = crudo(porta, b'\x16\x03\x01\x02\x00\x01\x00\x01\xfc\x03\x03' + b'x' * 64)[0]
    prova(st == 400 and time.monotonic() - t < 3, 'a chi prova https:// si dice subito di no, non dopo cinque secondi (%.1f)' % (time.monotonic() - t))
    # chi chiede e non legge la risposta non ferma gli altri
    sordi = [socket.create_connection((CASA, porta), timeout=3, source_address=(TELEFONO, 0)) for _ in range(6)]
    for s in sordi:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 2048)
        s.sendall(('GET /assets/comune.js HTTP/1.1\r\nHost: %s:%d\r\nCookie: %s=%s\r\n\r\n' % (CASA, porta, rete.BISCOTTO, g)).encode())
    t = time.monotonic()
    prova(chiedi(porta, '/leggio.php', da=TABLET, biscotto=g2)[0] == 200 and time.monotonic() - t < 2, 'chi non legge le risposte non ferma gli altri')
    for s in sordi:
        s.close()


def prove_tentativi(porta, chiave, registro):
    da = '127.0.0.9'
    stati = [chiedi(porta, '/?chiave=prova%d' % i, da=da) for i in range(6)]
    prova([s[0] for s in stati] == [403] * 4 + [429] * 2 and int(valore(stati[4][1], 'Retry-After') or 0) == 60, 'alla quinta chiave sbagliata si aspetta: 429')
    prova(entra(porta, chiave, '127.0.0.10')[0] == 303, 'un altro dispositivo intanto entra')
    st, inte, g = entra(porta, chiave, da)
    prova(st == 303 and valore(inte, 'Location') == '/leggio.php' and chiedi(porta, '/leggio.php', da=da, biscotto=g)[0] == 200,
          'e durante l\'attesa la chiave giusta entra lo stesso, e lascia l\'indirizzo: una pagina ostile non puo\' chiudere fuori il telefono')
    # da tanti indirizzi: poche righe, se no il codice QR scorre via
    prima = len(leggi(registro).splitlines())
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda i: chiedi(porta, '/?chiave=x', da='127.0.1.%d' % i), range(1, 61)))
    righe = leggi(registro).splitlines()
    prova(len(righe) - prima <= 2 and sum('sbagliat' in r for r in righe) == rete.RIGHE_OSTILI,
          'sessanta indirizzi che sbagliano non fanno scorrere via il codice (%d righe)' % (len(righe) - prima))


def prove_sito_diretto(porta):
    """La seconda difesa: PHP, interrogato con X-U6-Rete come farebbe un portiere guasto, nega da se' tutto il resto."""
    def php(percorso, metodo='GET', corpo=b'', **k):
        return chiedi(porta, percorso, metodo, a='127.0.0.1', da='127.0.0.1', corpo=corpo, **k)
    for p in ('/index.php', '/', '/diario.php', '/dati/quest.json', '/privato/segreto.txt', '/api.php?azione=appunti', '/api.php?azione=stato', '/assets/app.js',
              '/api.php?azione=leggio&azione=appunti', '/leggio.php?x=1', '/leggio.php/x'):
        st, inte, _ = php(p, X_U6_Rete='1')
        prova(st == 403 and valore(inte, 'X-U6-Rete') == 'sola-lettura', 'il sito stesso nega alla rete %s' % p)
    st = php('/api.php?azione=impostazioni', 'POST', b'{"spoiler":2}', X_U6_Rete='1', X_Richiesta='u6mappa', Content_Type='application/json', Content_Length='13')[0]
    prova(st == 403 and php('/api.php?azione=leggio', 'POST', X_U6_Rete='1', X_Richiesta='u6mappa', Content_Length='0')[0] == 403, '...e ogni scrittura')
    st, inte, _ = php('/leggio.php', X_U6_Rete='1')
    prova(st == 200 and valore(inte, 'X-U6-Rete') == 'sola-lettura', '...ma il leggio lo da\', con la conferma')
    st, inte, corpo = php('/leggio.php')
    prova(st == 200 and not valore(inte, 'X-U6-Rete') and b'./avvia.sh --rete' in corpo, 'dal computer la pagina spiega come aprirla dal telefono')
    prova(php('/index.php')[0] == 200 and php('/api.php?azione=impostazioni')[0] == 200 and b'leggio.php' in php('/index.php')[2],
          'e il resto del sito, dal computer, e\' quello di sempre, con la voce del leggio')


def prove_indirizzi(porta):
    """Gli indirizzi su cui non si apre: tutte le interfacce, Internet, quelli che non sono di questo computer."""
    casi = {'0.0.0.0': 'non è un indirizzo di casa', '8.8.8.8': 'non è un indirizzo di casa', '169.254.1.1': 'non è un indirizzo di casa', '100.64.0.1': 'non è un indirizzo di casa',
            '10.255.255.253': 'non ha l\'indirizzo', '::': 'non è un indirizzo IPv4', 'casa.example': 'non è un indirizzo IPv4', '192.168.1.1; id': 'non è un indirizzo IPv4'}
    for ind, frase in casi.items():
        e = subprocess.run([sys.executable, os.path.join(MAPPA, 'rete.py'), '--sito', str(porta), '--indirizzo', ind], capture_output=True, text=True, timeout=20)
        prova(e.returncode == 1 and frase in e.stderr, '--rete=%s: rifiutato (%s)' % (ind, frase))
    e = subprocess.run([os.path.join(MAPPA, 'servi.sh'), str(porta), '--rete=0.0.0.0'], capture_output=True, text=True, timeout=20, env=dict(os.environ, U6_SITO=WEB))
    prova(e.returncode == 1 and not [1 for _, p in in_ascolto() if p == porta], 'servi.sh --rete=0.0.0.0 non accende niente')
    finte = [('192.168.7.2', 'wlan0', None, True, False), ('10.0.0.5', 'eth0', None, True, False), ('172.17.0.1', 'docker0', None, False, False)]
    vera = rete.indirizzi
    try:
        def scegli(elenco):
            rete.indirizzi = lambda: elenco
            try:
                return rete.scegli('', lambda t: None)[0]
            except SystemExit as e:
                return str(e)
        prova('scegliete con --rete=INDIRIZZO' in scegli(finte), 'con due reti di casa e nessuna predefinita chiede quale')
        prova(scegli([finte[1][:4] + (True,), finte[0]]) == '10.0.0.5', 'con due reti prende quella predefinita')
        prova('non ha un indirizzo di casa' in scegli(finte[2:]), 'una rete virtuale o una VPN da sola non basta')
    finally:
        rete.indirizzi = vera
    for nome in ('wwan0', 'wwp0s20f0u4', 'ipsec0', 'vpn0', 'ham0', 'tun0', 'wg0', 'docker0', 'ppp0', 'lo'):
        prova(not rete.di_casa(nome), '%s non e\' la rete di casa' % nome)
    # e quando il nome non dice niente, quello che dice il sistema
    sys_vero, rete.SCHEDE = rete.SCHEDE, tempfile.mkdtemp(prefix='prova_rete.sys.')
    try:
        def scheda(nome, tipo, uevent='', tunnel=False):
            os.makedirs(os.path.join(rete.SCHEDE, nome))
            for f, t in [('type', tipo), ('uevent', uevent)] + ([('tun_flags', '0x1002')] if tunnel else []):
                with open(os.path.join(rete.SCHEDE, nome, f), 'w', encoding='ascii') as x:
                    x.write(t + '\n')
            return rete.di_casa(nome)
        prova(scheda('enp3s0', '1', 'INTERFACE=enp3s0') and scheda('wlp2s0', '1', 'DEVTYPE=wlan') and scheda('br0', '1', 'DEVTYPE=bridge') and rete.di_casa('eth7'),
              'Ethernet, Wi-Fi e un ponte di casa si\', e senza /sys decide il nome')
        prova(not scheda('modem0', '1', 'DEVTYPE=wwan') and not scheda('modem1', '65534') and not scheda('ufficio', '1', '', True) and not scheda('casa', '65534', 'DEVTYPE=wireguard'),
              'un modem o un tunnel con un altro nome no')
    finally:
        shutil.rmtree(rete.SCHEDE, ignore_errors=True)
        rete.SCHEDE = sys_vero


# --- 6. avvia.sh -----------------------------------------------------------------------------------------------------------
def prove_avvia(porta, tmp):
    """avvia.sh in una cartella finta, con un gioco finto che dura finche' non glielo si dice."""
    qui, radice, registro = os.path.join(tmp, 'progetto'), os.path.join(tmp, 'sito_avvia'), os.path.join(tmp, 'avvia.txt')
    os.makedirs(qui)
    sito(radice)
    servi = os.path.join(radice, 'privato', 'servi.log')
    with open(servi, 'w', encoding='utf-8') as f:
        f.write('riga di un registro di prima\n' * 40000)
    shutil.copy2(os.path.join(PROGETTO, 'avvia.sh'), qui)
    os.symlink(MAPPA, os.path.join(qui, 'mappa'))
    if os.path.isdir(os.path.join(PROGETTO, 'scummvm-dipendenze')):
        os.symlink(os.path.join(PROGETTO, 'scummvm-dipendenze'), os.path.join(qui, 'scummvm-dipendenze'))
    fine = os.path.join(tmp, 'fine')
    with open(os.path.join(qui, 'gioca.sh'), 'w', encoding='utf-8') as f:
        f.write('#!/bin/bash\necho "gioco finto: $*"\nwhile [ ! -e "%s" ]; do sleep 0.1; done\n' % fine)
    os.chmod(os.path.join(qui, 'gioca.sh'), 0o755)
    proc = lancia([os.path.join(qui, 'avvia.sh'), '--rete=' + CASA, '--', '--prova'], radice, registro, U6_PORTA=str(porta), U6_BROWSER='no')
    try:
        chiave = aspetta(lambda: 'gioco finto' in leggi(registro) and chiave_da(registro))
        prova(chiave and 'gioco finto: --prova' in leggi(registro), 'avvia.sh --rete: chiave nel terminale, e gli argomenti dopo -- al gioco')
        prova({a for a, p in in_ascolto() if p == porta} == {'127.0.0.1', CASA}, 'avvia.sh --rete: ascoltano solo il sito e il leggio')
        prova(chiave and entra(porta, chiave, TELEFONO)[0] == 303, 'avvia.sh --rete: il telefono entra')
        prova(os.path.getsize(servi) < 100000 and os.path.getsize(servi + '.1') > 1000000, 'un servi.log oltre 1 MB ricomincia, e quello di prima resta da parte')
        chiedi(porta, '/index.php', a='127.0.0.1', da='127.0.0.1')
        chiedi(porta, '/api.php?azione=non-esiste', a='127.0.0.1', da='127.0.0.1')
        prova(aspetta(lambda: '[404]' in leggi(servi), 5) and '[200]' not in leggi(servi) and 'Accepted' not in leggi(servi),
              'servi.log tiene gli errori, non le richieste riuscite')
        prova(chiave and os.path.isfile(servi) and chiave.replace('-', '') not in leggi(servi) and chiave not in leggi(servi), 'la chiave non finisce in servi.log')
        open(fine, 'w').close()
        prova(aspetta(lambda: 'leggio aperto alla rete' in leggi(registro)), 'a gioco chiuso lo dice, e il sito resta')
        proc.terminate()
        prova(aspetta(lambda: not [a for a, p in in_ascolto() if p == porta], 6), 'chiudendo avvia.sh si chiudono sito e rete')
    finally:
        spegni(proc)
    # di serie, niente rete
    proc = lancia([os.path.join(qui, 'avvia.sh')], radice, registro, U6_PORTA=str(porta), U6_BROWSER='no')
    try:
        aspetta(lambda: 'gioco e\' chiuso' in leggi(registro))
        prova({a for a, p in in_ascolto() if p == porta} == {'127.0.0.1'} and 'LEGGIO' not in leggi(registro), 'avvia.sh senza --rete: solo 127.0.0.1')
        proc.terminate()
        aspetta(lambda: not [a for a, p in in_ascolto() if p == porta], 6)
    finally:
        spegni(proc)
    # ucciso di colpo mentre si gioca: sito e rete si chiudono, il gioco resta (la partita non si perde)
    os.remove(fine)
    proc = lancia([os.path.join(qui, 'avvia.sh'), '--rete=' + CASA], radice, registro, U6_PORTA=str(porta), U6_BROWSER='no')
    try:
        aspetta(lambda: 'gioco finto' in leggi(registro) and chiave_da(registro))
        prova({a for a, p in in_ascolto() if p == porta} == {'127.0.0.1', CASA}, 'avvia.sh --rete, di nuovo acceso')
        os.kill(proc.pid, signal.SIGKILL)
        prova(aspetta(lambda: not [a for a, p in in_ascolto() if p == porta], 6), 'se avvia.sh muore di colpo si chiudono sito e rete')
        prova(any(b'gioca.sh' in c for c in gruppo(proc.pid)), '...e il gioco resta acceso')
    finally:
        spegni(proc)


# --- 7. le chiusure difficili --------------------------------------------------------------------------------------------
def gruppo(pgid):
    """Le righe di comando dei processi di quel gruppo."""
    trovati = []
    for pid in filter(str.isdigit, os.listdir('/proc')):
        try:
            if os.getpgid(int(pid)) == pgid:
                with open('/proc/%s/cmdline' % pid, 'rb') as f:
                    trovati.append(f.read())
        except OSError:
            pass
    return trovati


def prove_chiusure(porta_sito, porta):
    programma, lento = os.path.join(MAPPA, 'rete.py'), [0.0]

    class Finto(BaseHTTPRequestHandler):
        def do_HEAD(self):
            time.sleep(lento[0])
            self.send_response(200)
            self.send_header('X-U6-Rete', 'sola-lettura')
            self.end_headers()

        def log_message(self, *_):
            pass

    class Sito(ThreadingHTTPServer):
        request_queue_size = 64
        daemon_threads = True

        def handle_error(self, *_):
            pass                                            # il portiere ucciso mentre aspettava
    finto = Sito(('127.0.0.1', porta_sito), Finto)
    threading.Thread(target=finto.serve_forever, daemon=True).start()

    def aperti():
        return {a for a, p in in_ascolto() if p == porta}
    try:
        # chiudendo il terminale arrivano SIGHUP e SIGTERM insieme, e un gestore che prende un lucchetto si blocca quando il
        # secondo interrompe il primo li' dentro. Con due segnali soli succede di rado; con uno ogni 10 microsecondi per 30
        # millisecondi, sul difetto di prima (un threading.Event), a 13-20 portieri su 24
        pp = [subprocess.Popen([sys.executable, programma, '--sito', str(porta_sito), '--porta', str(porta), '--indirizzo', '127.0.2.%d' % (i + 1)],
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(24)]
        try:
            prova(aspetta(lambda: len(aperti()) == len(pp), 40), 'ventiquattro portieri accesi (%d)' % len(aperti()))
            time.sleep(0.5)                                 # il gestore dei segnali viene subito dopo l'ascolto
            for p in pp:
                limite, k = time.perf_counter() + 0.03, 0
                while time.perf_counter() < limite and p.poll() is None:
                    p.send_signal(signal.SIGTERM if k % 2 else signal.SIGHUP)
                    k, dopo = k + 1, time.perf_counter() + 1e-5
                    while time.perf_counter() < dopo:
                        pass
            fine = time.monotonic() + 10
            while time.monotonic() < fine and any(p.poll() is None for p in pp):
                time.sleep(0.05)
            bloccati = sum(p.poll() is None for p in pp)
            prova(not bloccati and not aperti(), 'tanti segnali insieme: si chiudono tutti (bloccati: %d)' % bloccati)
        finally:
            for p in pp:
                if p.poll() is None:
                    p.kill()
                p.wait()
        # il lanciatore muore mentre il portiere aspetta un sito lento: non deve mettersi in ascolto e restarci
        lento[0] = 2.0
        comando = '"$0" "$1" --sito %d --porta %d --indirizzo %s %%s >/dev/null 2>&1 & wait' % (porta_sito, porta, CASA)
        for nome, opzione in (('con --padre', '--padre $$'), ('anche senza', '')):
            lanciatore = subprocess.Popen(['/bin/bash', '-c', comando % opzione, sys.executable, programma], start_new_session=True)
            try:
                prova(aspetta(lambda: any(b'rete.py' in c and b'bash' not in c for c in gruppo(lanciatore.pid))), 'il portiere sta partendo')
                time.sleep(1.0)
                lanciatore.kill()
                lanciatore.wait()
                visto, limite = False, time.monotonic() + 15
                while gruppo(lanciatore.pid) and time.monotonic() < limite:
                    visto = visto or bool(aperti())
                    time.sleep(0.02)
                prova(not visto and not gruppo(lanciatore.pid) and not aperti(), 'se il lanciatore muore durante l\'avvio la rete non si apre (%s)' % nome)
            finally:
                spegni(lanciatore)
        lento[0] = 0.0
        try:
            e = subprocess.run([sys.executable, programma, '--sito', str(porta_sito), '--porta', str(porta), '--indirizzo', CASA, '--padre', '1'],
                               capture_output=True, text=True, timeout=10)
            bene = e.returncode == 1 and 'chiave' not in e.stdout
        except subprocess.TimeoutExpired:
            bene = False
        prova(bene, 'e nemmeno se e\' morto prima ancora che il portiere partisse')
    finally:
        finto.shutdown()
        finto.server_close()


def prove_orfani(porta, tmp):
    """Se il portiere muore, o non puo' ascoltare, servi.sh spegne anche il sito. Qui setpriv non c'e' (uno finto, che fallisce):
    spegnerebbe lui il sito, e un guasto nella chiusura di servi.sh non si vedrebbe."""
    radice, registro, servi = os.path.join(tmp, 'sito_orfani'), os.path.join(tmp, 'orfani.txt'), os.path.join(MAPPA, 'servi.sh')
    sito(radice)
    finti = os.path.join(tmp, 'senza_setpriv')
    os.makedirs(finti)
    with open(os.path.join(finti, 'setpriv'), 'w', encoding='ascii') as f:
        f.write('#!/bin/sh\nexit 1\n')
    os.chmod(os.path.join(finti, 'setpriv'), 0o755)
    strada = finti + os.pathsep + os.environ.get('PATH', '/usr/bin:/bin')

    def spento(proc, nome):
        prova(aspetta(lambda: proc.poll() is not None, 10) and proc.returncode != 0, '%s: servi.sh finisce, e non con 0' % nome)
        prova(aspetta(lambda: not [c for c in gruppo(proc.pid) if c.startswith(b'php')] and ('127.0.0.1', porta) not in in_ascolto(), 5), '%s: il sito non resta orfano' % nome)
    proc = lancia([servi, str(porta), '--rete=' + CASA], radice, registro, PATH=strada)
    try:
        prova(aspetta(lambda: chiave_da(registro)), 'servi.sh --rete acceso')
        for pid in filter(str.isdigit, os.listdir('/proc')):
            try:
                if os.getpgid(int(pid)) == proc.pid:
                    with open('/proc/%s/cmdline' % pid, 'rb') as f:
                        if b'rete.py' in f.read():
                            os.kill(int(pid), signal.SIGKILL)
            except OSError:
                pass
        spento(proc, 'portiere ucciso')
    finally:
        spegni(proc)
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((CASA, porta))
        s.listen()
        proc = lancia([servi, str(porta), '--rete=' + CASA], radice, registro, PATH=strada)
        try:
            spento(proc, 'porta gia\' presa')
            prova('non posso ascoltare' in leggi(registro), '...e dice perche\'')
        finally:
            spegni(proc)


def main():
    prove_copie()
    prove_chiave()
    if not sys.platform.startswith('linux'):
        print('prova_rete: le prove dal vivo vogliono Linux (127.0.0.2, /proc)')
    elif not shutil.which('php'):
        print('prova_rete: manca PHP, salto le prove dal vivo')
        FALLITE.append('prove dal vivo (manca PHP)')
    tmp = tempfile.mkdtemp(prefix='prova_rete.')
    try:
        a, b, c, d, e, f, g = porte_libere(7)
        # ognuna ha le sue porte e la sua copia: vanno insieme
        with ThreadPoolExecutor(6) as ex:
            lavori = [ex.submit(prove_qr), ex.submit(prove_inoltro, a, b)]
            if sys.platform.startswith('linux'):
                lavori.append(ex.submit(prove_chiusure, e, f))
            if shutil.which('php'):
                lavori += [ex.submit(prove_vive, c, tmp), ex.submit(prove_avvia, d, tmp), ex.submit(prove_orfani, g, tmp)]
            for x in lavori:
                x.result()
        prove_indirizzi(a)
        fuori = {(i, p) for i, p in in_ascolto() if p in (a, b, c, d, e, f, g)}
        prova(not fuori, 'alla fine non ascolta piu\' niente %s' % (fuori or ''))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('prova_rete: %d prove, %d fallite' % (PROVE, len(FALLITE)))
    sys.exit(1 if FALLITE else 0)


if __name__ == '__main__':
    main()
