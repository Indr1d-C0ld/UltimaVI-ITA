#!/usr/bin/env python3
"""Il portiere del leggio: apre alla rete di casa, in sola lettura, la sola pagina leggio.php del sito.

    ./avvia.sh --rete            (o mappa/servi.sh --rete: lo lanciano loro)
    mappa/rete.py --sito 8090 [--indirizzo 192.168.x.y] [--porta 8090]
    mappa/rete.py --indirizzi    gli indirizzi di casa di questo computer, ed esce

Perché un programma in mezzo. Il sito lo serve «php -S», fatto per lo sviluppo: legge il corpo di una richiesta prima
che PHP possa rifiutarla (basta un Content-Length enorme a farlo cadere) e quattro collegamenti lenti lo fermano. Sulla
rete non ci va mai: resta su 127.0.0.1, com'è sempre stato, e alla rete risponde questo portiere, che
- ascolta su un solo indirizzo, quello di casa (mai 0.0.0.0), e solo se è privato (10/8, 172.16/12, 192.168/16; 127/8
  per le prove); accetta solo chi sta nella stessa sottorete. Non tocca né il router né il firewall;
- vuole la chiave: 80 bit a caso, nuovi a ogni avvio, mostrati nel terminale con l'indirizzo e con un codice QR
  disegnato qui. La chiave si presenta una volta (/?chiave=...), diventa un cookie HttpOnly e SameSite=Strict con un
  gettone suo, legato all'indirizzo del dispositivo, e sparisce dall'indirizzo della pagina. Dopo cinque chiavi
  sbagliate, da quel dispositivo per un po' entra soltanto quella giusta;
- è di sola lettura: passano GET e HEAD, senza corpo, e soltanto i percorsi della lista chiusa qui sotto (la pagina, la
  sua richiesta api.php?azione=leggio, i suoi script, fogli, caratteri e immagini, le tessere della carta). Niente altre
  pagine, niente dati/, niente privato/, nessuna azione che scrive;
- riscrive da capo la richiesta per PHP (nessuna intestazione del dispositivo arriva di là, X-Forwarded-* compresa) con
  X-U6-Rete: 1, con cui anche il sito rifiuta tutto ciò che non è del leggio (inc/sicurezza.php); se la risposta non
  porta la conferma X-U6-Rete: sola-lettura (un sito pubblicato prima di queste regole) non la inoltra;
- ha limiti a tutto: 8 KB di intestazioni in 5 secondi, 12 collegamenti per dispositivo e 40 in tutto (4 e 16 per chi
  non ha dato la chiave, che così non prende i posti degli altri), 2 richieste per volta verso PHP;
- si chiude con chi l'ha lanciato (--padre), comunque muoia.

Il collegamento è HTTP in chiaro: chi è nella stessa rete e sa intercettare il traffico può leggere ciò che passa,
chiave compresa. Per questo si apre solo a richiesta, solo in sola lettura e solo sulla rete di casa.

Solo libreria standard di Python (3.9 o più recente).
"""
import argparse
import hashlib
import hmac
import html
import http.client
import ipaddress
import os
import re
import secrets
import select
import signal
import socket
import struct
import sys
import threading
import time

# --- i limiti -----------------------------------------------------------------------------------------------------
TESTA_MASSIMA = 8192            # byte di riga di richiesta e intestazioni
TESTA_SECONDI = 5.0             # per mandarle tutte
SCRITTURA_SECONDI = 20.0        # per ricevere la risposta
COLLEGAMENTI = 40               # in tutto
PER_DISPOSITIVO = 12            # per indirizzo (un browser ne apre sei)
SCONOSCIUTI = 16                # in tutto, per chi non ha dato la chiave: gli altri posti restano a chi l'ha data
PER_SCONOSCIUTO = 4
VERSO_PHP = 2                   # richieste contemporanee al sito, che di processi ne ha quattro
PHP_SECONDI = 15.0
RISPOSTA_MASSIMA = 8 << 20
TENTATIVI = 5                   # chiavi sbagliate prima dell'attesa
ATTESA = 60.0                   # la prima attesa, che poi raddoppia
ATTESA_MASSIMA = 900.0
GETTONI = 16                    # dispositivi collegati insieme
RIGHE_OSTILI = 6                # righe nel terminale per chi sbaglia, in tutto: il codice QR non deve scorrere via
DURATA = 24 * 3600              # secondi di vita del cookie
BISCOTTO = 'u6_leggio'

# --- la lista chiusa ------------------------------------------------------------------------------------------------
# la stessa in inc/sicurezza.php (u6_rete_ammesso): mappa/strumenti/prova_rete.py controlla che non divergano
PAGINA = '/leggio.php'
STATICI = re.compile(r'/(?:'
                     r'assets/(?:comune|cielo|lune|leggio)\.js|'
                     r'assets/css/(?:base|pagine/(?:leggio|astronomo))\.css|'
                     r'assets/(?:icona|rune)\.png|'
                     r'assets/u6/[a-z0-9]{1,20}\.png|'
                     r'assets/u6/font/[a-z0-9-]{1,40}\.woff2|'
                     r'assets/u6/puntatori/[0-9]{2}(?:-2x)?\.png|'
                     r'assets/u6/ritratti/(?:[0-9]{3}|avatar-[0-9]{1,2})\.png|'
                     r'tessere/[0-5]/[0-6]/[0-9]{1,2}/[0-9]{1,2}\.png)')
VERSIONE = re.compile(r'v=[0-9a-z]{1,16}')     # ?v=..., la versione dei file del sito
DATI = '/api.php'
RICHIESTA = 'azione=leggio'

# un alfabeto senza lettere che si confondono (i l o u): 16 segni da 5 bit
ALFABETO = '0123456789abcdefghjkmnpqrstvwxyz'
SEGNI = 16

TOKEN = re.compile(rb'[!#$%&\'*+.^_`|~0-9A-Za-z-]+')


# --- il codice QR ---------------------------------------------------------------------------------------------------
# Modello 2, testo a byte, correzione M, versioni da 1 a 6 (106 byte: un indirizzo con la chiave ne ha una cinquantina).
QR = {1: (1, 16, 10), 2: (1, 28, 16), 3: (1, 44, 26), 4: (2, 32, 18), 5: (2, 43, 24), 6: (4, 27, 16)}   # blocchi, dati, ec


def qr_campo():
    esp, log, x = [0] * 512, [0] * 256, 1
    for i in range(255):
        esp[i], log[x] = x, i
        x <<= 1
        if x & 256:
            x ^= 0x11d
    for i in range(255, 512):
        esp[i] = esp[i - 255]
    return esp, log


def qr_correzione(dati, n):
    """Gli n byte di Reed-Solomon di un blocco."""
    esp, log = qr_campo()
    gen = [1]
    for i in range(n):
        nuovo = [0] * (len(gen) + 1)
        for j, g in enumerate(gen):
            nuovo[j] ^= g
            if g:
                nuovo[j + 1] ^= esp[log[g] + i]
        gen = nuovo
    resto = [0] * n
    for b in dati:
        f = b ^ resto[0]
        resto = resto[1:] + [0]
        if f:
            for j in range(n):
                if gen[j + 1]:
                    resto[j] ^= esp[log[gen[j + 1]] + log[f]]
    return resto


QR_MASCHERE = (lambda r, c: (r + c) % 2 == 0, lambda r, c: r % 2 == 0, lambda r, c: c % 3 == 0, lambda r, c: (r + c) % 3 == 0,
               lambda r, c: (r // 2 + c // 3) % 2 == 0, lambda r, c: r * c % 2 + r * c % 3 == 0,
               lambda r, c: (r * c % 2 + r * c % 3) % 2 == 0, lambda r, c: ((r + c) % 2 + r * c % 3) % 2 == 0)


def qr_penalita(m):
    """La regola del modello 2: strisce, quadrati, falsi mirini, squilibrio fra scuri e chiari."""
    n, p = len(m), 0
    for righe in (m, [list(c) for c in zip(*m)]):
        for r in righe:
            lung = 1
            for i in range(1, n + 1):
                if i < n and r[i] == r[i - 1]:
                    lung += 1
                    continue
                if lung >= 5:
                    p += lung - 2
                lung = 1
            t = ''.join('1' if v else '0' for v in r)
            for falso in ('10111010000', '00001011101'):
                i = t.find(falso)
                while i >= 0:
                    p += 40
                    i = t.find(falso, i + 1)
    for r in range(n - 1):
        for c in range(n - 1):
            if m[r][c] == m[r][c + 1] == m[r + 1][c] == m[r + 1][c + 1]:
                p += 3
    scuri = sum(map(sum, m)) * 100 / (n * n)
    return p + int(abs(scuri - 50) / 5) * 10


def qr(testo):
    """La matrice (righe di 0 e 1, senza margine) del codice QR di un testo."""
    byte = testo.encode('utf-8')
    versione = next((v for v, (b, d, _) in QR.items() if b * d >= len(byte) + 2), None)
    if versione is None:
        raise ValueError('testo troppo lungo per il codice QR')
    blocchi, per_blocco, ec = QR[versione]
    bit = '0100' + format(len(byte), '08b') + ''.join(format(b, '08b') for b in byte)
    posto = blocchi * per_blocco * 8
    bit += '0' * min(4, posto - len(bit))
    bit += '0' * (-len(bit) % 8)
    dati = [int(bit[i:i + 8], 2) for i in range(0, len(bit), 8)]
    dati += [(0xec, 0x11)[i % 2] for i in range(posto // 8 - len(dati))]
    parti = [dati[i * per_blocco:(i + 1) * per_blocco] for i in range(blocchi)]
    corr = [qr_correzione(p, ec) for p in parti]
    flusso = [p[i] for i in range(per_blocco) for p in parti] + [c[i] for i in range(ec) for c in corr]
    bit = ''.join(format(b, '08b') for b in flusso)

    n = 17 + 4 * versione
    m = [[None] * n for _ in range(n)]
    for r0, c0 in ((0, 0), (0, n - 7), (n - 7, 0)):                    # i tre mirini col loro bordo chiaro
        for r in range(-1, 8):
            for c in range(-1, 8):
                if 0 <= r0 + r < n and 0 <= c0 + c < n:
                    m[r0 + r][c0 + c] = int(max(abs(r - 3), abs(c - 3)) in (0, 1, 3))
    if versione > 1:                                                    # il quadratino di allineamento
        for r in range(-2, 3):
            for c in range(-2, 3):
                m[n - 7 + r][n - 7 + c] = int(max(abs(r), abs(c)) != 1)
    for i in range(8, n - 8):                                           # le due righe tratteggiate
        m[6][i] = m[i][6] = int(i % 2 == 0)
    formato = [(8, i) for i in range(6)] + [(8, 7), (8, 8), (7, 8)] + [(i, 8) for i in range(5, -1, -1)]
    formato2 = [(n - 1 - i, 8) for i in range(7)] + [(8, n - 8 + i) for i in range(8)]
    for r, c in formato + formato2:
        m[r][c] = 0
    m[n - 8][8] = 1
    liberi, su, c = [], True, n - 1
    while c > 0:                                                        # a zig zag, a coppie di colonne, da destra
        if c == 6:
            c -= 1
        for r in (range(n - 1, -1, -1) if su else range(n)):
            liberi += [(r, k) for k in (c, c - 1) if m[r][k] is None]
        su = not su
        c -= 2
    migliore = None
    for k, maschera in enumerate(QR_MASCHERE):
        prova = [list(r) for r in m]
        for i, (r, c) in enumerate(liberi):
            prova[r][c] = (int(bit[i]) if i < len(bit) else 0) ^ int(maschera(r, c))
        resto = k << 10                                                 # correzione M (00) e maschera, BCH(15,5)
        for i in range(4, -1, -1):
            if resto >> (i + 10) & 1:
                resto ^= 0x537 << i
        f = ((k << 10) | resto) ^ 0x5412
        for posti in (formato, formato2):
            for i, (r, c) in enumerate(posti):
                prova[r][c] = f >> (14 - i) & 1
        p = qr_penalita(prova)
        if migliore is None or p < migliore[0]:
            migliore = (p, prova)
    return migliore[1]


def qr_testo(m, colori):
    """Il codice per il terminale, due righe di quadretti per riga di testo. Coi colori: nero 16 su bianco 231, gli
    stessi con ogni tema; senza (uscita su file) i quadretti scuri sono pieni."""
    largo = len(m) + 8
    righe = [[0] * largo] * 4 + [[0] * 4 + r + [0] * 4 for r in m] + [[0] * largo] * 4
    if len(righe) % 2:
        righe.append([0] * largo)
    uscita = []
    for su, giu in zip(righe[::2], righe[1::2]):
        t = ''.join(' ▄▀█'[a * 2 + b] for a, b in zip(su, giu))
        uscita.append('  ' + ('\x1b[38;5;16;48;5;231m%s\x1b[0m' % t if colori else t))
    return '\n'.join(uscita)


# --- gli indirizzi di casa ---------------------------------------------------------------------------------------------
PRIVATE = [ipaddress.ip_network(r) for r in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')]
PROVE = ipaddress.ip_network('127.0.0.0/8')
# interfacce che non sono la rete di casa: macchine virtuali, contenitori, VPN, il modem del cellulare (ww...)
VIRTUALI = re.compile(r'(?:lo|docker|br-|veth|virbr|vbox|vmnet|vnet|lxc|lxd|podman|cni|flannel|tun|tap|wg|ww|rmnet|ipsec|vpn|ham|ppp|tailscale|zt|'
                      r'nordlynx|proton|mullvad)')
SCHEDE = '/sys/class/net'


def di_casa(nome):
    """L'interfaccia può essere la rete di casa? Dal nome e, dove il sistema lo dice, da che cos'è: una scheda Ethernet o Wi-Fi
    (tipo 1), non un tunnel (tun_flags) né un modem o una rete virtuale (DEVTYPE)."""
    if VIRTUALI.match(nome):
        return False
    try:
        with open(os.path.join(SCHEDE, nome, 'type'), encoding='ascii') as f:
            tipo = f.read().strip()
        with open(os.path.join(SCHEDE, nome, 'uevent'), encoding='ascii', errors='replace') as f:
            genere = re.search(r'^DEVTYPE=(\S+)$', f.read(), re.M)
    except OSError:
        return True                                 # niente /sys: decide il nome
    return tipo == '1' and not (genere and genere[1] in ('wwan', 'wireguard', 'vxlan')) and not os.path.exists(os.path.join(SCHEDE, nome, 'tun_flags'))


def indirizzi():
    """Gli indirizzi IPv4 privati di questo computer: [(ip, interfaccia, rete, di casa?, via predefinita?)], prima quello
    della via predefinita."""
    import fcntl
    predefinite = set()
    try:
        with open('/proc/net/route', encoding='ascii') as f:
            for riga in list(f)[1:]:
                p = riga.split()
                if p[1] == '00000000' and int(p[3], 16) & 1:
                    predefinite.add(p[0])
    except (OSError, ValueError, IndexError):
        pass
    trovati = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        def chiedi(cosa, nome):
            return fcntl.ioctl(s.fileno(), cosa, struct.pack('256s', nome.encode()[:15]))
        for _, nome in socket.if_nameindex():
            try:
                ip = ipaddress.ip_address(chiedi(0x8915, nome)[20:24])           # SIOCGIFADDR
                maschera = ipaddress.ip_address(chiedi(0x891b, nome)[20:24])     # SIOCGIFNETMASK
                punto = struct.unpack('H', chiedi(0x8913, nome)[16:18])[0] & 0x10   # SIOCGIFFLAGS, IFF_POINTOPOINT
            except OSError:
                continue
            if any(ip in r for r in PRIVATE):
                rete = ipaddress.ip_network('%s/%s' % (ip, maschera), strict=False)
                trovati.append((str(ip), nome, rete, not punto and di_casa(nome), nome in predefinite))
    return sorted(trovati, key=lambda t: (not t[3], not t[4]))


def scegli(chiesto, avviso=print):
    """(ip, rete) su cui ascoltare, o SystemExit con la spiegazione."""
    tutti = indirizzi()
    if chiesto:
        try:
            ip = ipaddress.IPv4Address(chiesto)
        except ValueError:
            raise SystemExit('rete.py: «%s» non è un indirizzo IPv4 (per esempio 192.168.1.10)' % chiesto[:60])
        if ip in PROVE:
            return str(ip), PROVE
        if not any(ip in r for r in PRIVATE):
            raise SystemExit('rete.py: %s non è un indirizzo di casa: il leggio si apre solo su 10.x.x.x, 172.16-31.x.x o '
                             '192.168.x.x, mai su Internet né su tutte le interfacce' % ip)
        for t in tutti:
            if t[0] == str(ip):
                return t[0], t[2]
        raise SystemExit('rete.py: questo computer non ha l\'indirizzo %s%s' % (
            ip, ('; ha ' + ', '.join('%s (%s)' % t[:2] for t in tutti)) if tutti else ''))
    casa = [t for t in tutti if t[3]]
    if not casa:
        raise SystemExit('rete.py: questo computer non ha un indirizzo di casa (non è collegato a una rete, o ha solo reti '
                         'virtuali, VPN o del cellulare)%s' % ('. Per sceglierne uno lo stesso: --rete=INDIRIZZO, con ' + ', '.join('%s (%s)' % t[:2] for t in tutti)
                                               if tutti else ''))
    if len(casa) > 1:
        if not casa[0][4]:
            raise SystemExit('rete.py: questo computer ha più indirizzi di casa: scegliete con --rete=INDIRIZZO fra ' +
                             ', '.join('%s (%s)' % t[:2] for t in casa))
        avviso('  Questo computer ha più indirizzi di casa: uso %s (%s). Per un altro: --rete=INDIRIZZO, con %s' % (
            casa[0][0], casa[0][1], ', '.join('%s (%s)' % t[:2] for t in casa[1:])))
    return casa[0][0], casa[0][2]


# --- la chiave e i dispositivi ------------------------------------------------------------------------------------------
class Chiave:
    """La chiave di questo avvio, i gettoni dei dispositivi e i tentativi sbagliati."""

    def __init__(self, orologio=time.monotonic):
        self.ora = orologio
        self.chiave = ''.join(secrets.choice(ALFABETO) for _ in range(SEGNI))
        self._impronta = hashlib.sha256(self.chiave.encode()).digest()
        self._gettoni = {}          # impronta del gettone -> [ip, fino a quando, ultimo uso]
        self._sbagli = {}           # ip -> [sbagli di seguito, fino a quando aspetta, ultimo sbaglio]
        self._lucchetto = threading.Lock()

    def a_gruppi(self):
        return '-'.join(self.chiave[i:i + 4] for i in range(0, SEGNI, 4))

    def presenta(self, ip, data):
        """(gettone, 0) con la chiave giusta; (None, 0) con una sbagliata; (None, secondi) con una sbagliata
        quando gli sbagli sono troppi. Quella giusta entra sempre: 80 bit non si indovinano, e un'attesa che valesse anche per lei
        la potrebbe provocare una pagina ostile aperta sul telefono."""
        pulita = re.sub(r'[\s-]', '', data[:80]).lower().translate(str.maketrans('ilo', '110'))
        giusta = hmac.compare_digest(hashlib.sha256(pulita.encode('utf-8', 'replace')).digest(), self._impronta)
        with self._lucchetto:
            adesso = self.ora()
            for k in [k for k, v in self._sbagli.items() if adesso - v[2] > 3600]:
                del self._sbagli[k]
            s = self._sbagli.get(ip)
            if s and s[1] > adesso and not giusta:
                return None, int(s[1] - adesso) + 1
            if giusta:
                self._sbagli.pop(ip, None)
                gettone = secrets.token_urlsafe(32)
                if len(self._gettoni) >= GETTONI:
                    del self._gettoni[min(self._gettoni, key=lambda g: self._gettoni[g][2])]
                self._gettoni[self._chiudi(gettone)] = [ip, adesso + DURATA, adesso]
                return gettone, 0
            if s is None:
                if len(self._sbagli) >= 512:
                    del self._sbagli[min(self._sbagli, key=lambda k: self._sbagli[k][2])]
                s = self._sbagli[ip] = [0, 0.0, adesso]
            s[0] += 1
            s[2] = adesso
            if s[0] >= TENTATIVI:
                attesa = min(ATTESA * 2 ** (s[0] - TENTATIVI), ATTESA_MASSIMA)
                s[1] = adesso + attesa
                return None, int(attesa)
            return None, 0

    def noti(self):
        """Gli indirizzi dei dispositivi che hanno dato la chiave."""
        with self._lucchetto:
            adesso = self.ora()
            return {g[0] for g in self._gettoni.values() if g[1] >= adesso}

    @staticmethod
    def _chiudi(gettone):
        return hashlib.sha256(gettone.encode('utf-8', 'replace')).digest()

    def valido(self, ip, gettone):
        """Il cookie è di questo avvio, non è scaduto e viene dal dispositivo a cui è stato dato?"""
        if not gettone or len(gettone) > 100:
            return False
        with self._lucchetto:
            g = self._gettoni.get(self._chiudi(gettone))
            adesso = self.ora()
            if g is None or g[0] != ip or g[1] < adesso:
                return False
            g[2] = adesso
            return True


# --- HTTP ---------------------------------------------------------------------------------------------------------------
class Rifiuto(Exception):
    def __init__(self, codice, testo, **intestazioni):
        super().__init__(testo)
        self.codice, self.testo = codice, testo
        self.intestazioni = {k.replace('_', '-'): v for k, v in intestazioni.items()}


FRASI = {200: 'OK', 303: 'See Other', 304: 'Not Modified', 400: 'Bad Request', 403: 'Forbidden', 404: 'Not Found',
         405: 'Method Not Allowed', 408: 'Request Timeout', 413: 'Content Too Large', 421: 'Misdirected Request',
         429: 'Too Many Requests', 431: 'Request Header Fields Too Large', 502: 'Bad Gateway', 503: 'Service Unavailable'}

# i colori della tavolozza del gioco (base.css: pergamena, inchiostro, oro, bruno)
SOGLIA = '''<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>La chiave del leggio · Britannia</title>
<style>
html{background:#6d0000;font:20px/1.45 Georgia,"Times New Roman",serif;color:#000}
body{margin:0 auto;padding:16px;max-width:520px}
main{margin-top:8vh;padding:20px;background:#fff6c6;border:4px solid #000;outline:4px solid #ffb600}
h1{font-size:28px;margin:0 0 12px;color:#6d0000}
p{margin:0 0 14px}
input,button{display:block;width:100%%;box-sizing:border-box;min-height:56px;margin:0 0 12px;padding:8px 12px;font:inherit;
border:4px solid #6d0000;border-radius:0;background:#fff;color:#000}
input{font:22px/1.4 monospace}
button{background:#ffb600;font-weight:bold}
</style></head><body><main><h1>Il leggio vuole la chiave</h1>
%s
<form method="get" action="/"><label for="c">La chiave (i trattini non servono)</label>
<input id="c" name="chiave" maxlength="24" autocomplete="off" autocapitalize="none" autocorrect="off" spellcheck="false" required>
<button type="submit">Aprite il leggio</button></form></main></body></html>
'''


def soglia(motivo):
    testo = {
        '': '<p>Inquadrate il codice QR nel terminale del computer in cui avete lanciato <b>./avvia.sh --rete</b>, o scrivete '
            'qui la chiave che vi mostra. È nuova a ogni avvio.</p>',
        'sbagliata': '<p><b>Questa non è la chiave di adesso.</b> È nuova a ogni avvio: guardate il terminale del computer.</p>',
    }.get(motivo)
    if testo is None:
        testo = ('<p><b>Troppe chiavi sbagliate da questo dispositivo.</b> Per %s entra soltanto quella giusta: copiatela dal '
                 'terminale del computer, o inquadrate il codice.</p>' % html.escape(motivo))
    return (SOGLIA % testo).encode()


class Richiesta:
    """Una richiesta letta con rigore: riga e intestazioni ben fatte, GET o HEAD, niente corpo."""

    def __init__(self, testa):
        righe = testa.split(b'\r\n')
        m = re.fullmatch(rb'([!-~]{1,20}) ([!-~]{1,2000}) HTTP/1\.[01]', righe[0])
        if not m or not TOKEN.fullmatch(m[1]):
            raise Rifiuto(400, 'Richiesta non valida')
        self.metodo, self.bersaglio = m[1].decode('ascii'), m[2].decode('ascii')
        self.intestazioni = {}
        if len(righe) > 65:
            raise Rifiuto(431, 'Troppe intestazioni')
        for r in righe[1:]:
            nome, due, valore = r.partition(b':')
            # niente righe continuate, spazi prima dei due punti, a capo o caratteri di controllo
            if not due or not TOKEN.fullmatch(nome) or re.search(rb'[\x00-\x08\x0a-\x1f\x7f]', valore):
                raise Rifiuto(400, 'Richiesta non valida')
            nome = nome.decode('ascii').lower()
            if nome in self.intestazioni and nome in ('host', 'content-length', 'transfer-encoding', 'cookie', 'origin'):
                raise Rifiuto(400, 'Richiesta non valida')
            self.intestazioni[nome] = valore.strip(b' \t').decode('latin-1')

    def __getitem__(self, nome):
        return self.intestazioni.get(nome, '')


class Portiere:
    def __init__(self, ip, porta, rete, sito, chiave, avviso=print):
        self.ip, self.porta, self.rete, self.sito, self.chiave = ip, porta, rete, sito, chiave
        self.avviso = avviso
        self.nome = '%s:%d' % (ip, porta)
        self.php = threading.BoundedSemaphore(VERSO_PHP)
        self.aperti = {}
        self.lucchetto = threading.Lock()
        self.entrati = set()        # chi si è già collegato: una riga sola per dispositivo
        self.ostili = 0

    # --- l'ascolto ---
    def ascolta(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((self.ip, self.porta))
        s.listen(32)
        self.porta = s.getsockname()[1]
        self.nome = '%s:%d' % (self.ip, self.porta)
        return s

    def servi(self, ascolto, continua):
        """Accetta finché continua() dice di sì (lo si richiede almeno ogni secondo)."""
        while continua():
            if not select.select([ascolto], [], [], 1.0)[0]:
                continue
            try:
                s, (ip, _) = ascolto.accept()
            except OSError:
                time.sleep(0.05)
                continue
            if ipaddress.ip_address(ip) not in self.rete or not self.entra(ip):
                s.close()
                continue
            try:
                threading.Thread(target=self.cliente, args=(s, ip), daemon=True).start()
            except RuntimeError:
                self.esce(ip)
                s.close()

    def entra(self, ip):
        with self.lucchetto:
            noti = self.chiave.noti()
            if sum(self.aperti.values()) >= COLLEGAMENTI or self.aperti.get(ip, 0) >= (PER_DISPOSITIVO if ip in noti else PER_SCONOSCIUTO):
                return False
            # chi non ha dato la chiave, da quanti indirizzi vuole, non prende i posti di chi l'ha data
            if ip not in noti and sum(n for i, n in self.aperti.items() if i not in noti) >= SCONOSCIUTI:
                return False
            self.aperti[ip] = self.aperti.get(ip, 0) + 1
            return True

    def esce(self, ip):
        with self.lucchetto:
            self.aperti[ip] -= 1
            if not self.aperti[ip]:
                del self.aperti[ip]

    def ostile(self, testo):
        """Una riga per chi sbaglia: le prime RIGHE_OSTILI, poi si contano soltanto."""
        with self.lucchetto:
            self.ostili += 1
            n = self.ostili
        if n <= RIGHE_OSTILI:
            self.avviso(testo)
        if n == RIGHE_OSTILI:
            self.avviso('  [rete] altri avvisi così li conto soltanto, per non far scorrere via il codice')

    # --- un collegamento: una richiesta, una risposta, chiuso ---
    def cliente(self, s, ip):
        try:
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            solo_testa = False
            try:
                testa = self.leggi_testa(s)
                if testa is None:
                    return
                r = Richiesta(testa)
                solo_testa = r.metodo == 'HEAD'
                codice, intestazioni, corpo = self.rispondi(r, ip)
            except Rifiuto as e:
                codice, corpo = e.codice, (e.testo + '\n').encode()
                intestazioni = {'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store', **e.intestazioni}
            self.manda(s, codice, intestazioni, corpo, solo_testa)
        except OSError:
            pass                                    # il dispositivo se n'è andato, o è troppo lento
        except Exception as e:                      # un difetto nostro non deve fermare il portiere
            self.ostile('  [rete] errore interno: %s' % type(e).__name__)
        finally:
            try:
                s.close()
            finally:
                self.esce(ip)

    @staticmethod
    def leggi_testa(s):
        """I byte fino alla riga vuota, entro TESTA_SECONDI in tutto (una richiesta a goccia a goccia si chiude)."""
        fine, dati = time.monotonic() + TESTA_SECONDI, b''
        while True:
            resta = fine - time.monotonic()
            if resta <= 0:
                raise Rifiuto(408, 'Richiesta troppo lenta')
            s.settimeout(resta)
            try:
                pezzo = s.recv(4096)
            except socket.timeout:
                if not dati:
                    return None                     # un collegamento aperto in anticipo dal browser e mai usato
                raise Rifiuto(408, 'Richiesta troppo lenta') from None
            if not pezzo:
                return None
            dati += pezzo
            if dati[0] == 0x16:                     # l'inizio di TLS: un browser che prova https://. Subito, non dopo 5 s
                raise Rifiuto(400, 'Richiesta non valida')
            i = dati.find(b'\r\n\r\n')
            if i > TESTA_MASSIMA or (i < 0 and len(dati) > TESTA_MASSIMA):
                raise Rifiuto(431, 'Intestazioni troppo grandi')
            if i >= 0:
                if len(dati) > i + 4:
                    raise Rifiuto(400, 'Richiesta non valida')      # un corpo, o un'altra richiesta attaccata
                return dati[:i]

    def manda(self, s, codice, intestazioni, corpo, solo_testa):
        tutte = {'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'; base-uri 'none'", **intestazioni,
                 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer', 'X-Frame-Options': 'DENY',
                 'Cross-Origin-Resource-Policy': 'same-origin', 'X-Robots-Tag': 'noindex', 'Connection': 'close'}
        if codice != 304:
            tutte['Content-Length'] = str(len(corpo))
        testa = 'HTTP/1.1 %d %s\r\n' % (codice, FRASI.get(codice, 'Status'))
        testa += ''.join('%s: %s\r\n' % kv for kv in tutte.items()) + '\r\n'
        s.settimeout(SCRITTURA_SECONDI)             # per tutta la risposta, non per ogni pezzo
        s.sendall(testa.encode('latin-1') + (b'' if solo_testa or codice == 304 else corpo))
        # chiudere con byte ancora da leggere manderebbe un RST, e il dispositivo perderebbe la risposta
        s.shutdown(socket.SHUT_WR)
        fine, letti = time.monotonic() + 1.0, 0
        while letti < 65536 and time.monotonic() < fine:
            s.settimeout(max(0.01, fine - time.monotonic()))
            pezzo = s.recv(8192)
            if not pezzo:
                break
            letti += len(pezzo)

    # --- le regole ---
    def rispondi(self, r, ip):
        if r['host'].lower() != self.nome:          # DNS rebinding, nomi, altri indirizzi
            raise Rifiuto(421, 'Nome del server non ammesso: aprite l\'indirizzo mostrato nel terminale')
        if r.metodo not in ('GET', 'HEAD'):
            raise Rifiuto(405, 'Il leggio si legge soltanto', Allow='GET, HEAD')
        if r['transfer-encoding'] or r['content-length'] not in ('', '0') or r['expect'] or r['upgrade']:
            raise Rifiuto(400, 'Richiesta non valida')
        if r['origin'] and r['origin'].lower() != 'http://' + self.nome:
            raise Rifiuto(403, 'Richiesta da un\'altra pagina')
        percorso, _, domanda = r.bersaglio.partition('?')
        # la chiave: solo da / o dalla pagina, e solo da un gesto di chi usa il dispositivo (Sec-Fetch-Site, se c'è)
        m = re.fullmatch(r'(?:.*&)?chiave=([^&]*)(?:&.*)?', domanda)
        if m and percorso in ('/', PAGINA):
            if r['sec-fetch-site'] in ('cross-site', 'same-site'):
                raise Rifiuto(403, 'Richiesta da un\'altra pagina')
            return self.presenta(ip, m[1], r)
        if not self.chiave.valido(ip, self.biscotto(r)):
            if percorso in ('/', PAGINA):
                return 403, self.pagina_soglia(), soglia('')
            raise Rifiuto(403, 'Serve la chiave')
        if percorso == '/' and not domanda:
            return 303, {'Location': PAGINA, 'Cache-Control': 'no-store'}, b''
        if r['sec-fetch-site'] in ('cross-site', 'same-site') and percorso != PAGINA:
            raise Rifiuto(403, 'Richiesta da un\'altra pagina')
        if percorso == DATI:
            if domanda != RICHIESTA:
                raise Rifiuto(403, 'Dalla rete si legge soltanto il leggio')
        elif percorso == PAGINA:
            if domanda:
                return 303, {'Location': PAGINA, 'Cache-Control': 'no-store'}, b''
        elif not STATICI.fullmatch(percorso) or (domanda and not VERSIONE.fullmatch(domanda)):
            raise Rifiuto(403, 'Dalla rete si legge soltanto il leggio')
        return self.chiedi(r, r.bersaglio)

    @staticmethod
    def pagina_soglia():
        return {'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store',
                'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; "
                                           "frame-ancestors 'none'; base-uri 'none'"}

    @staticmethod
    def biscotto(r):
        for p in r['cookie'].split(';'):
            nome, _, valore = p.strip().partition('=')
            if nome == BISCOTTO:
                return valore
        return ''

    def presenta(self, ip, data, r):
        data = re.sub(r'%([0-9A-Fa-f]{2})', lambda m: chr(int(m[1], 16)), data.replace('+', ' '))
        gettone, attesa = self.chiave.presenta(ip, data)
        if gettone:
            with self.lucchetto:
                nuovo = ip not in self.entrati
                self.entrati.add(ip)
            if nuovo:
                self.avviso('  [rete] %s si collega al leggio (%s)' % (self.chi(r), ip))
            return 303, {'Location': PAGINA, 'Cache-Control': 'no-store', 'Set-Cookie':
                         '%s=%s; Path=/; Max-Age=%d; HttpOnly; SameSite=Strict' % (BISCOTTO, gettone, DURATA)}, b''
        if attesa:
            quanto = '%d secondi' % attesa if attesa < 120 else '%d minuti' % -(-attesa // 60)
            self.ostile('  [rete] troppe chiavi sbagliate da %s: per %s entra solo quella giusta' % (ip, quanto))
            return 429, {**self.pagina_soglia(), 'Retry-After': str(attesa)}, soglia(quanto)
        self.ostile('  [rete] chiave sbagliata da %s' % ip)
        return 403, self.pagina_soglia(), soglia('sbagliata')

    @staticmethod
    def chi(r):
        """Che dispositivo dice di essere: una parola nostra, mai il testo che ha mandato."""
        ua = r['user-agent']
        for segno, nome in (('iPhone', 'Un iPhone'), ('iPad', 'Un iPad'), ('Android', 'Un dispositivo Android'),
                            ('Windows', 'Un computer Windows'), ('Macintosh', 'Un Mac o un iPad'), ('Linux', 'Un computer Linux')):
            if segno in ua:
                return nome
        return 'Un dispositivo'

    # --- la richiesta al sito, scritta da capo ---
    def chiedi(self, r, bersaglio):
        if not self.php.acquire(timeout=PHP_SECONDI):
            raise Rifiuto(503, 'Il sito è occupato: riprovate', Retry_After='2')
        try:
            c = http.client.HTTPConnection('127.0.0.1', self.sito, timeout=PHP_SECONDI)
            try:
                c.putrequest(r.metodo, bersaglio, skip_host=True, skip_accept_encoding=True)
                c.putheader('Host', '127.0.0.1:%d' % self.sito)
                c.putheader('X-U6-Rete', '1')
                if re.search(r'(?:^|[\s,])gzip(?:$|[\s,])', r['accept-encoding']):
                    c.putheader('Accept-Encoding', 'gzip')
                if re.fullmatch(r'[A-Za-z]{3}, [0-9A-Za-z: ]{20,24} GMT', r['if-modified-since']):
                    c.putheader('If-Modified-Since', r['if-modified-since'])
                c.putheader('Connection', 'close')
                c.endheaders()
                p = c.getresponse()
                corpo = p.read(RISPOSTA_MASSIMA + 1)
            finally:
                c.close()
        except (OSError, http.client.HTTPException):
            raise Rifiuto(502, 'Il sito non risponde: è ancora acceso sul computer?') from None
        finally:
            self.php.release()
        if p.getheader('X-U6-Rete') != 'sola-lettura':
            raise Rifiuto(502, 'Il sito pubblicato è di prima del leggio: sul computer lanciate mappa/pubblica.sh')
        if len(corpo) > RISPOSTA_MASSIMA or p.status not in (200, 304, 403, 404, 503):
            raise Rifiuto(502, 'Il sito ha dato una risposta inattesa')
        intestazioni = {}
        for nome in ('Content-Type', 'Content-Encoding', 'Content-Security-Policy', 'Cache-Control', 'Last-Modified', 'Vary'):
            v = p.getheader(nome)
            if v:
                intestazioni[nome] = re.sub(r'[\r\n]', ' ', v)
        return p.status, intestazioni, corpo


def pronto(sito):
    """Sulla porta 127.0.0.1:SITO c'è il nostro sito, con le regole della rete? (0, '') se sì, o (uscita, che cosa non va):
    3 se non risponde nessuno, 4 se risponde qualcos'altro o un sito pubblicato prima."""
    try:
        c = http.client.HTTPConnection('127.0.0.1', sito, timeout=10)
        c.request('HEAD', PAGINA, headers={'X-U6-Rete': '1', 'Host': '127.0.0.1:%d' % sito})
        p = c.getresponse()
        c.close()
    except (OSError, http.client.HTTPException):
        return 3, 'il sito non risponde su 127.0.0.1:%d' % sito
    if p.getheader('X-U6-Rete') != 'sola-lettura' or p.status != 200:
        return 4, 'su 127.0.0.1:%d non risponde il sito col leggio (se è il vostro, è stato pubblicato prima: rilanciate mappa/pubblica.sh)' % sito
    return 0, ''


def presentazione(url, chiave, colori):
    return '\n'.join([
        '',
        '  IL LEGGIO È APERTO ALLA RETE DI CASA',
        '',
        '  Inquadrate il codice col telefono o col tablet, collegato alla stessa rete:',
        '',
        qr_testo(qr('%s?chiave=%s' % (url, chiave.chiave)), colori),
        '',
        '  oppure scrivete nel browser   %s' % url,
        '  e poi la chiave               %s' % chiave.a_gruppi(),
        '',
        '  - Il collegamento è HTTP IN CHIARO: chi è nella stessa rete e sa intercettare',
        '    il traffico può leggere ciò che passa, chiave compresa. Usatelo a casa vostra,',
        '    non sulla rete di un bar, di un albergo o di altri.',
        '  - Dal telefono si legge soltanto: né appunti, né ritratti, né spoiler da',
        '    cambiare, né richieste alla partita.',
        '  - La chiave vale finché non chiudete; la prossima volta sarà un\'altra.',
        '  - Router e firewall non si toccano: se il telefono non si collega, forse è il',
        '    firewall di questo computer a fermare la porta.',
        ''])


def main():
    ap = argparse.ArgumentParser(prog='rete.py', description='Apre il leggio alla rete di casa, in sola lettura.')
    ap.add_argument('--sito', type=int, metavar='PORTA', help='la porta del sito su 127.0.0.1')
    ap.add_argument('--indirizzo', default='', help='l\'indirizzo di casa su cui ascoltare (di serie lo trova da sé)')
    ap.add_argument('--porta', type=int, default=0, help='la porta sulla rete (di serie la stessa del sito)')
    ap.add_argument('--indirizzi', action='store_true', help='elenca gli indirizzi di casa di questo computer ed esce')
    ap.add_argument('--padre', type=int, default=0, metavar='PID', help='chi lo lancia: se muore, anche durante l\'avvio, il portiere si chiude')
    ap.add_argument('--controlla', action='store_true',
                    help='guarda soltanto se l\'indirizzo va bene (se no esce con 1) e se il sito è pronto (3: spento; 4: non è il nostro)')
    a = ap.parse_args()
    # se chi ci ha lanciati muore senza dircelo (un kill -9) la porta sulla rete non deve restare aperta. Il suo numero lo dà
    # --padre: letto qui sarebbe già un altro, se è morto mentre Python partiva
    padre = a.padre or os.getppid()
    if a.indirizzi:
        for ip, nome, _, casa, via in indirizzi():
            print('%-16s %s%s%s' % (ip, nome, '' if casa else ' (rete virtuale, VPN o del cellulare)', ' (via predefinita)' if via else ''))
        return 0
    if a.sito is None or not 1 <= a.sito <= 65535 or not 0 <= a.porta <= 65535:
        ap.error('serve --sito PORTA, la porta del sito su 127.0.0.1')
    ip, rete = scegli(a.indirizzo, (lambda t: None) if a.controlla else print)
    esito, guasto = pronto(a.sito)
    if esito and not (a.controlla and esito == 3):
        print('rete.py: ' + guasto, file=sys.stderr)
    if esito or a.controlla:
        return esito
    if ip == '127.0.0.1' and (a.porta or a.sito) == a.sito:
        print('rete.py: 127.0.0.1:%d è già del sito' % a.sito, file=sys.stderr)
        return 2

    chiave = Chiave()

    def avviso(testo):
        try:
            print(testo, flush=True)
        except OSError:
            pass                                    # il terminale non c'è più
    portiere = Portiere(ip, a.porta or a.sito, rete, a.sito, chiave, avviso)
    if os.getppid() != padre:                       # morto mentre si aspettava il sito
        return 1
    try:
        ascolto = portiere.ascolta()
    except OSError as e:
        print('rete.py: non posso ascoltare su %s: %s' % (portiere.nome, e.strerror), file=sys.stderr)
        return 1
    # una lista, non un Event: chiudendo il terminale arrivano insieme SIGHUP e SIGTERM, e il secondo gestore si fermerebbe
    # per sempre sul lucchetto dell'Event che il primo sta usando, con la porta ancora aperta
    ferma = []
    for segnale in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        # avvia.sh e servi.sh lo lanciano in background: Ctrl+C arriva a loro, che poi lo fermano
        if signal.getsignal(segnale) != signal.SIG_IGN:
            signal.signal(segnale, lambda *_: ferma.append(1))
    avviso(presentazione('http://%s/' % portiere.nome, chiave, sys.stdout.isatty()))
    try:
        portiere.servi(ascolto, lambda: not ferma and os.getppid() == padre)
    finally:
        ascolto.close()
    if portiere.ostili > RIGHE_OSTILI:
        avviso('  [rete] avvisi non mostrati: %d' % (portiere.ostili - RIGHE_OSTILI))
    avviso('  [rete] il leggio è chiuso: dalla rete non si legge più niente')
    return 0


if __name__ == '__main__':
    sys.exit(main())
