#!/usr/bin/env python3
"""Indice dei salvataggi di Ultima VI per il sito.

'indicizza' scrive privato/salvataggi/indice.json: i salvataggi di ScummVM, letti in sola lettura dalla cartella in cui
li cerca ScummVM avviato da gioca.sh
(cartella_scummvm(): la trova da se' come la trova ScummVM, dalla riga di comando scritta in gioca.sh, da
SCUMMVM_SAVEPATH e dalla configurazione di ScummVM di chi gioca; gioca.sh le passa i propri argomenti dopo
'--', e --scummvm-savepath la impone). Data e ora di gioco, luogo, karma, compagnia e oro vengono dall'OBJLIST (che
Nuvie salva intero dentro il suo file, non compresso: N:save/save_game.cpp:389-392,
N:files/nuvie_io_file.cpp:169) e dai blocchi di oggetti; un campo che non si legge si omette. Il luogo e' la zona di un
luogo di dati/luoghi.json, come nel diario; sotto terra (z da 1 a 4), fuori da quelle zone, e' il sotterraneo: l'ingresso
di dati/ingressi.json che si raggiunge a piedi con meno passi, sul terreno e con le scale del gioco di --gioco
(Sotterranei; F6.3: prima i salvataggi nelle Fogne non avevano luogo).

Permessi: tutto nasce 640 (le cartelle 750, col gruppo ereditato da privato/); nessun file
si apre seguendo un link simbolico e nessuna cartella si attraversa se e' un link simbolico.

uso: salvataggi.py indicizza [--sito SITO] [--gioco CARTELLA] [--scummvm-savepath CARTELLA] [--scummvm-config FILE]
                               [-- ARGOMENTI DI SCUMMVM...]   (quelli che chi gioca da' a gioca.sh: "$@")
"""
import argparse
import collections
import datetime
import errno
import json
import math
import os
import re
import shlex
import stat
import struct
import sys
import time
import zlib

QUI = os.path.dirname(os.path.abspath(__file__))
SITO = os.environ.get('U6_SITO') or os.path.normpath(os.path.join(QUI, '..', 'sito'))
GIOCO = os.path.normpath(os.path.join(QUI, '..', 'build', 'ul6'))

# 64 blocchi della superficie (8x8 superchunk) e 5 dei sotterranei: ci sono sempre tutti
BLOCCHI = frozenset(['OBJBLK%s%s' % (a, b) for a in 'ABCDEFGH' for b in 'ABCDEFGH'] + ['OBJBLK%sI' % a for a in 'ABCDE'])
MAX_FILE = 1 << 20             # il blocco piu' grande di una partita nuova e' di 14 KB
MAX_SCUMMVM = 16 << 20         # un salvataggio di ScummVM e' di circa 175 KB

# OBJLIST (gli stessi indirizzi nel gioco originale e in Nuvie, N:save/obj_list.h)
POSIZIONI = 0x100              # 3 byte per attore
OGGETTI = 0x400                # 2 byte per attore: oggetto corrente (a bordo l'attore 0 e' il veicolo)
NOMI, NOME = 0xf00, 14         # nomi della compagnia, 14 byte per nome
ELENCO = 0xfe0                 # numeri degli attori nella compagnia
NUMERO = 0xff0                 # quanti sono
LIVELLI = 0xff1
TEMPO = 0x1bf3                 # minuto, ora, giorno, mese, anno (2 byte)
KARMA = 0x1bf9
SOLO = 0x1c6a                  # modalita' solo: indice nell'elenco del membro guidato, 0xff = compagnia
RITRATTO = 0x1c72              # ritratto dell'Avatar, +1 (come in get_avatar_portrait_num())
OBJLIST_MIN = RITRATTO + 1     # l'originale scrive 0x1c73 byte (la partita della build ne ha 0x1d73)
MAX_MEMBRI = 8
VEICOLI = (412, 414, 415, 423)  # nave, scialuppa, zattera, mongolfiera
ORO = 88
# salvataggio di Nuvie: versione 1.0 e 'U6' (N:save/save_game.cpp:25-27, 61-63, 374-375); poi i blocchi
# degli inventari, delle uova, dei 64 superchunk della superficie e dei 5 sotterranei (382-387)
NUVIE_VERSIONE, NUVIE_U6 = 0x0100, 0x5536
NUVIE_BLOCCHI = 2 + 64 + 5
NOME_SCUMMVM = re.compile(r'ultima6(-\d+)?\.(\d{3})\Z')

# come nel cronista (zona()): se il cronista non si lascia importare valgono questi
CITTA = {'Britain', 'Trinsic', 'Yew', 'Minoc', 'Moonglow', 'Jhelom', 'Skara Brae', 'New Magincia',
         "Buc's Den", 'Cove', 'Paws', "Serpent's Hold"}
ZONA_CITTA, ZONA_LUOGO = 80, 20


class Errore(Exception):
    """Un errore da spiegare a chi usa il comando (senza traccia)."""


def istante(t):
    try:
        return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    except (ValueError, OverflowError, OSError):
        return None                  # un istante fuori dal calendario (rilievo 13 dell'audit del 15/12/2026)


def testi_validi(v):
    """v con i testi che si possono scrivere in UTF-8: un nome di file o di cartella con byte non UTF-8 (che Python
    tiene come surrogati) diventa leggibile, con il carattere di sostituzione al posto dei byte strani, invece di far
    fallire la scrittura dell'indice intero (rilievo 13 dell'audit del 15/12/2026)."""
    if isinstance(v, str):
        try:
            v.encode('utf-8')
            return v
        except UnicodeEncodeError:
            return v.encode('utf-8', 'surrogateescape').decode('utf-8', 'replace')
    if isinstance(v, list):
        return [testi_validi(x) for x in v]
    if isinstance(v, dict):
        return {testi_validi(k): testi_validi(x) for k, x in v.items()}
    return v


def adesso():
    return istante(time.time())


# ----- file senza link simbolici -------------------------------------------------------------------
def leggi(percorso, massimo=MAX_FILE):
    """(contenuto, stat) di un file regolare, aperto senza seguire link simbolici."""
    fd = os.open(percorso, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise OSError(errno.EINVAL, "non e' un file regolare", percorso)
        parti, letti = [], 0
        while True:
            b = os.read(fd, 1 << 16)
            if not b:
                break
            letti += len(b)
            if letti > massimo:
                raise OSError(errno.EFBIG, 'file troppo grande', percorso)
            parti.append(b)
        return b''.join(parti), st
    finally:
        os.close(fd)


def cartella_vera(p):
    """Vero se p e' una cartella e non un link simbolico."""
    try:
        return stat.S_ISDIR(os.lstat(p).st_mode)
    except OSError:
        return False


def crea_cartella(p):
    try:
        os.mkdir(p, 0o750)
    except FileExistsError:
        pass
    if not cartella_vera(p):
        raise Errore("%s non e' una cartella (o e' un link simbolico)" % p)


def scrivi_json(percorso, dati, rientro=None):
    """Sostituisce percorso in un colpo solo (file temporaneo e rename), senza seguire link simbolici. Il file
    temporaneo e' di questo processo (O_EXCL, col PID nel nome): due scrittori insieme che rifanno
    l'indice non si mescolano, vince l'ultimo rename."""
    tmp = '%s.%d.tmp' % (percorso, os.getpid())
    try:
        os.unlink(tmp)                  # avanzo di un processo morto con lo stesso PID
    except FileNotFoundError:
        pass
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o640)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(dati, f, ensure_ascii=False, indent=rientro, separators=(',', ': ') if rientro else (',', ':'))
        os.replace(tmp, percorso)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


# ----- la cartella dell'indice ----------------------------------------------------------------------
def cartella_salvataggi(sito):
    """privato/salvataggi: la crea se manca; privato/ deve esserci."""
    privato = os.path.join(sito, 'privato')
    if not cartella_vera(privato):
        raise Errore("%s non c'e' (o e' un link simbolico): il sito non e' quello giusto?" % privato)
    sal = os.path.join(privato, 'salvataggi')
    crea_cartella(sal)
    return sal


# ----- che cosa c'e' in un salvataggio -------------------------------------------------------------
def posizione(b):
    return b[0] + ((b[1] & 3) << 8), ((b[1] & 0xfc) >> 2) + ((b[2] & 0xf) << 6), (b[2] & 0xf0) >> 4


def a_bordo(pos0, ogg0):
    """Il veicolo della compagnia (0 a piedi): l'oggetto corrente dell'attore 0."""
    obj = ogg0[0] + ((ogg0[1] & 3) << 8)
    return obj if obj in VEICOLI and posizione(pos0)[2] <= 5 else 0


def oro(blocchi, membri):
    """Le monete d'oro portate dai membri, anche dentro borse e zaini: blocchi sono blocchi di oggetti
    (2 byte di numero, 8 byte per oggetto), ciascuno con i contenitori che rimandano al suo interno.
    Per gli impilabili la quantita' vera e' (qualita' << 8) +
    quantita', nel gioco originale e nei salvataggi di Nuvie (N:core/obj_manager.cpp:325-328, 1535-1538)."""
    tot = 0
    for d in blocchi:
        n = struct.unpack_from('<H', d, 0)[0] if len(d) >= 2 else 0
        n = min(n, (len(d) - 2) // 8)
        radice = []
        for i in range(n):
            st, b0, b1, b2, o1, o2, qty, qual = d[2 + 8 * i:10 + 8 * i]
            x, y = b0 + ((b1 & 3) << 8), ((b1 & 0xfc) >> 2) + ((b2 & 0xf) << 6)
            obj = o1 + ((o2 & 3) << 8)
            if st & 0x18 in (0x10, 0x18):          # nell'inventario dell'attore x (o impugnato)
                chi = x
            elif st & 0x18 == 0x08:                  # dentro un contenitore dello stesso blocco
                genitore = ((y & 0x3f) << 10) + x
                chi = radice[genitore] if genitore < len(radice) else None
            else:
                chi = None
            radice.append(chi)
            if obj == ORO and chi in membri:
                tot += max((qual << 8) + qty, 1)
    return tot


def riassunto(ol, blocchi=None):
    """Data e ora di gioco, Avatar, posizione, karma, ritratto, compagnia e oro di un OBJLIST (e dei suoi
    blocchi, per l'oro): i campi che non tornano si omettono."""
    r = {}
    if len(ol) < OBJLIST_MIN:
        return r
    mi, ora, g, me = ol[TEMPO:TEMPO + 4]
    anno = ol[TEMPO + 4] + (ol[TEMPO + 5] << 8)
    if mi < 60 and ora < 24 and 1 <= g <= 28 and 1 <= me <= 13 and 161 <= anno < 400:
        r['gioco'] = '%d-%02d-%04d %02d:%02d' % (me, g, anno, ora, mi)
    n = ol[NUMERO]
    elenco = list(ol[ELENCO:ELENCO + n]) if 1 <= n <= MAX_MEMBRI else []

    def nome(i):
        return ol[NOMI + i * NOME:NOMI + (i + 1) * NOME].split(b'\0')[0].decode('latin-1')
    if nome(0):
        r['avatar'] = nome(0)             # lo slot 0 e' sempre l'Avatar
    # il personaggio comandato (o il veicolo, a bordo)
    veicolo = a_bordo(ol[POSIZIONI:POSIZIONI + 3], ol[OGGETTI:OGGETTI + 2])
    solo = ol[SOLO]
    chi = 0 if veicolo else (elenco[solo] if solo < len(elenco) else (elenco[0] if elenco else 1))
    x, y, z = posizione(ol[POSIZIONI + 3 * chi:POSIZIONI + 3 * chi + 3])
    if z <= 5 and (x < 1024 if z == 0 else x < 256) and y < (1024 if z == 0 else 256):
        r.update(x=x, y=y, z=z)
    if veicolo:
        r['veicolo'] = veicolo
    if ol[KARMA] <= 99:
        r['karma'] = ol[KARMA]
    r['ritratto'] = ol[RITRATTO] - 1 if ol[RITRATTO] > 0 else 0
    if ol[RITRATTO] > 12:
        del r['ritratto']
    if elenco:
        r['compagnia'] = [{'n': a, 'nome': nome(i), 'liv': ol[LIVELLI + a]} for i, a in enumerate(elenco) if a]
        if blocchi is not None:
            r['oro'] = oro(blocchi, set(elenco) - {0})
    return r


def carica_luoghi(sito):
    """I luoghi del sito (dati/luoghi.json) e le costanti della zona del cronista; ([], ...) se mancano."""
    citta, zc, zl = CITTA, ZONA_CITTA, ZONA_LUOGO
    try:
        if QUI not in sys.path:
            sys.path.insert(0, QUI)
        import cronista                      # noqa: E402 (solo per zona(): le stesse soglie del diario)
        citta, zc, zl = cronista.CITTA, cronista.ZONA_CITTA, cronista.ZONA_LUOGO
    except Exception:
        pass
    try:
        luoghi = json.loads(leggi(os.path.join(sito, 'dati', 'luoghi.json'), 4 << 20)[0])
        luoghi = [l for l in luoghi if isinstance(l, dict) and {'en', 'x', 'y', 'z'} <= set(l)]
    except (OSError, ValueError):
        luoghi = []
    return luoghi, citta, zc, zl


def zona(luoghi, x, y, z):
    """Il luogo nella cui zona si trova il punto, come zona() del cronista (il luogo del diario)."""
    elenco, citta, zc, zl = luoghi
    migliore, dist = None, 1e9
    for l in elenco:
        if l['z'] != z:
            continue
        d = math.hypot(l['x'] - x, l['y'] - y) / (zc if l['en'] in citta else zl)
        if d <= 1 and d < dist:
            migliore, dist = l, d
    return migliore


def con_luogo(voce, luoghi, sotto=None):
    """Il luogo del salvataggio: la zona di un luogo di luoghi.json, come il diario; nei sotterranei, fuori dalle zone dei
    pochi luoghi che ci stanno, il sotterraneo (Sotterranei, se c'e'): 'luogo' e 'sotterraneo' l'id del suo ingresso in
    ingressi.json, 'luogo_nome' il suo nome."""
    if 'z' in voce:
        l = zona(luoghi, voce['x'], voce['y'], voce['z'])
        if l:
            voce['luogo'] = l['en']
            voce['luogo_nome'] = l.get('nome') or l['en']
        elif sotto is not None:
            ing = sotto.di(voce['x'], voce['y'], voce['z'])
            if ing:
                voce['luogo'] = voce['sotterraneo'] = ing[0]
                voce['luogo_nome'] = ing[1]
    return voce


# ----- i sotterranei ---------------------------------------------------------------------------------
# Un salvataggio sotto terra (z da 1 a 4) che non sta nella zona di un luogo (luoghi.json ne ha tre: il Santuario della
# Spiritualita', la Tomba dei Re, la casa di Phoenix) prende il nome del sotterraneo: quello dell'ingresso di
# dati/ingressi.json il cui arrivo (ax, ay, az: dove si posa chi scende) si raggiunge a piedi con meno passi. Il terreno e'
# quello del gioco (MAP, CHUNKS; una casella e' praticabile se la sua tessera non ha TILEFLAG_BLOCKING 0x02 nel primo
# blocco di TILEFLAG, N:core/tile_manager.h:50); da un livello all'altro si passa per le scale a pioli (oggetto 305,
# fotogramma 0 in discesa e 1 in salita, alle stesse x e y: U6UseCode::use_ladder, N:usecode/u6_usecode.cpp:575-598) e per
# le buche (308) dei blocchi sotterranei di SAVEGAME (OBJBLKAI-DI), nei due versi. E' il riempimento con cui sono stati
# misurati 'fondo' e 'rete' di ingressi.json: rifatto il 9/10/2026 sui file di build/ul6 e di ul6, torna uguale per tutti
# e 24 gli ingressi (studio/_lavoro/f6/prove/f63/cronista/). Se a piedi non si arriva a nessun arrivo (la compagnia in
# scialuppa sull'acqua delle Fogne) si riprova con l'acqua (TILEFLAG_WATER 0x01) praticabile; se no, niente nome. Gli
# arrivi che ingressi.json non scrive si calcolano come in telemetria.Ingressi (il cronista: discese e risalite).
SOTTO_LIVELLI = 4               # i livelli sotterranei con gli ingressi (il 5 e' la Terra dei Gargoyle, coi suoi luoghi)
SCALA, BUCA = 305, 308          # N:core/u6_objects.h:288, 290
MAX_CASELLE = 4 * 256 * 256     # al piu' tutte le caselle dei quattro livelli
LATO = 256


class Sotterranei:
    """Il sotterraneo di un punto sotto terra, coi file del gioco 'gioco' (MAP, CHUNKS, TILEFLAG, SAVEGAME/OBJBLKAI-DI) e
    gli ingressi del sito; si carica alla prima domanda, e se un file manca o non torna risponde sempre None."""

    def __init__(self, gioco, sito):
        self.gioco, self.sito = gioco, sito
        self.pronto = None              # None: da caricare; poi True o False
        self.trovati = {}               # (x, y, z) -> (id, nome) o None

    def carica(self):
        try:
            self.leggi_terreno()
            self.leggi_passaggi()
            self.leggi_ingressi()
            self.pronto = bool(self.arrivi)
        except (OSError, ValueError, KeyError, TypeError, IndexError, struct.error) as e:
            print('salvataggi: i nomi dei sotterranei non si sanno (%s)' % e, file=sys.stderr)
            self.pronto = False

    def leggi_terreno(self):
        """Per i livelli 1-4, una casella per byte (indice (z-1) * 65536 + y * 256 + x): 1 se praticabile a piedi
        (self.piedi) o anche in barca (self.barca). MAP: 64 superchunk della superficie da 384 byte, poi i 5 livelli
        sotterranei da 1536 byte, 32 x 32 chunk con l'indice a 12 bit, due ogni tre byte; CHUNKS: 8 x 8 tessere per
        chunk (come Mappa di studio/_lavoro/f6/prove/banco/banco.py)."""
        m = leggi(os.path.join(self.gioco, 'MAP'), 1 << 16)[0]
        ch = leggi(os.path.join(self.gioco, 'CHUNKS'), 1 << 17)[0]
        f1 = leggi(os.path.join(self.gioco, 'TILEFLAG'), 1 << 14)[0][:256]
        if len(m) < 64 * 384 + SOTTO_LIVELLI * 1536 or len(ch) < 1024 * 64 or len(f1) < 256:
            raise ValueError('MAP, CHUNKS o TILEFLAG troppo corti')
        tessere = bytearray(SOTTO_LIVELLI * LATO * LATO)
        for z in range(SOTTO_LIVELLI):
            sc, base, k = m[64 * 384 + z * 1536:64 * 384 + (z + 1) * 1536], z * LATO * LATO, 0
            for i in range(32):
                for j in range(0, 32, 2):
                    c1 = ((sc[k + 1] & 0xf) << 8) | sc[k]
                    c2 = (sc[k + 2] << 4) | (sc[k + 1] >> 4)
                    for c, jj in ((c1, j), (c2, j + 1)):
                        if c * 64 + 64 > len(ch):
                            raise ValueError('MAP rimanda al chunk %d, che CHUNKS non ha' % c)
                        for r in range(8):
                            o = base + (i * 8 + r) * LATO + jj * 8
                            tessere[o:o + 8] = ch[c * 64 + r * 8:c * 64 + r * 8 + 8]
                    k += 3
        self.piedi = tessere.translate(bytes(0 if f & 0x02 else 1 for f in f1))
        self.barca = tessere.translate(bytes(0 if f & 0x02 and not f & 0x01 else 1 for f in f1))

    def leggi_passaggi(self):
        """Scale a pioli e buche sulla mappa dei livelli 1-4 (i blocchi OBJBLKAI-DI di SAVEGAME, letti come oro()): da
        ognuna si va al livello di sotto (in discesa) o di sopra (in salita), e la ricerca va nei due versi."""
        self.passaggi = {}

        def lega(a, b):
            self.passaggi.setdefault(a, []).append(b)
            self.passaggi.setdefault(b, []).append(a)
        for z in range(1, SOTTO_LIVELLI + 1):
            d = leggi(os.path.join(self.gioco, 'SAVEGAME', 'OBJBLK%sI' % chr(64 + z)))[0]
            n = struct.unpack_from('<H', d, 0)[0] if len(d) >= 2 else 0
            for i in range(min(n, (len(d) - 2) // 8)):
                st, b0, b1, b2, o1, o2 = d[2 + 8 * i:8 + 8 * i]
                if st & 0x18:
                    continue                          # in un inventario o in un contenitore
                x, y, zz = b0 + ((b1 & 3) << 8), ((b1 & 0xfc) >> 2) + ((b2 & 0xf) << 6), (b2 & 0xf0) >> 4
                obj, fot = o1 + ((o2 & 3) << 8), o2 >> 2
                if not (1 <= zz <= SOTTO_LIVELLI and x < LATO and y < LATO):
                    continue
                qui = (zz - 1) * LATO * LATO + y * LATO + x
                if (obj == SCALA and fot == 0 or obj == BUCA) and zz < SOTTO_LIVELLI:
                    lega(qui, qui + LATO * LATO)
                elif obj == SCALA and fot == 1 and zz > 1:
                    lega(qui, qui - LATO * LATO)

    def leggi_ingressi(self):
        """Gli arrivi degli ingressi nei livelli 1-4: casella -> (id, nome)."""
        voci = json.loads(leggi(os.path.join(self.sito, 'dati', 'ingressi.json'), 4 << 20)[0]).get('ingressi')
        self.arrivi = {}
        for v in voci if isinstance(voci, list) else []:
            if not isinstance(v, dict) or not isinstance(v.get('id'), str):
                continue
            nome = v.get('nome') if isinstance(v.get('nome'), str) else v['id']
            passaggi = v.get('passaggi') if isinstance(v.get('passaggi'), list) and v.get('passaggi') else [v]
            for a in passaggi:
                if not isinstance(a, dict):
                    continue
                arr = [a.get(k) for k in ('ax', 'ay', 'az')]
                if not all(isinstance(c, int) for c in arr):
                    x, y, z = (a.get(k) for k in ('x', 'y', 'z'))
                    if not all(isinstance(c, int) for c in (x, y, z)) or z not in (0, 5):
                        continue
                    t = lambda c: (c & 7) | (c >> 2 & 0xf8)      # telemetria.traduci()
                    arr = [t(x), t(y), 1] if z == 0 else [x, y, 4]
                ax, ay, az = arr
                if 1 <= az <= SOTTO_LIVELLI and 0 <= ax < LATO and 0 <= ay < LATO:
                    self.arrivi.setdefault((az - 1) * LATO * LATO + ay * LATO + ax, (v['id'], nome))

    def di(self, x, y, z):
        """(id, nome) del sotterraneo del punto, o None."""
        if not (isinstance(x, int) and isinstance(y, int) and isinstance(z, int)) or not 1 <= z <= SOTTO_LIVELLI \
                or not (0 <= x < LATO and 0 <= y < LATO):
            return None
        if self.pronto is None:
            self.carica()
        if not self.pronto:
            return None
        if (x, y, z) not in self.trovati:
            da = (z - 1) * LATO * LATO + y * LATO + x
            self.trovati[(x, y, z)] = self.cerca(da, self.piedi) or self.cerca(da, self.barca)
        return self.trovati[(x, y, z)]

    def cerca(self, da, pratica):
        """L'arrivo piu' vicino a passi dalla casella da (la ricerca in ampiezza su pratica, coi passaggi fra i
        livelli): la casella di partenza vale anche se non e' praticabile (un ponte, una porta, una barca), e un arrivo
        vale appena lo si tocca."""
        if da in self.arrivi:
            return self.arrivi[da]
        visti, coda = {da}, collections.deque([da])
        while coda and len(visti) < MAX_CASELLE:
            k = coda.popleft()
            x, livello = k % LATO, k // (LATO * LATO)
            vicini = []
            if x > 0:
                vicini.append(k - 1)
            if x < LATO - 1:
                vicini.append(k + 1)
            if k - LATO >= livello * LATO * LATO:
                vicini.append(k - LATO)
            if k + LATO < (livello + 1) * LATO * LATO:
                vicini.append(k + LATO)
            for j in vicini + self.passaggi.get(k, []):
                if j in visti:
                    continue
                if j in self.arrivi:
                    return self.arrivi[j]
                visti.add(j)
                if pratica[j]:
                    coda.append(j)
        return None


# ----- ScummVM (sola lettura) ----------------------------------------------------------------------
# La cartella dei salvataggi della ScummVM di gioca.sh, con le regole della scummvm-it compilata (2.9.0),
# lette nei sorgenti e riprovate con strace il 30/09/2026 facendo caricare lo slot 0 (-x0):
#   1. --savepath=CARTELLA sulla riga di comando (va nel dominio di sessione: base/commandLine.cpp:2086-2143);
#   2. SCUMMVM_SAVEPATH, solo se esiste ed e' scrivibile e se la riga di comando non ha --savepath
#      (hasKey(..., kTransientDomain) guarda anche la sessione: common/config-manager.cpp:466-479,
#      backends/saves/posix/posix-saves.cpp:103-122);
#   3. savepath di [scummvm] nella configurazione: quella di [ultima6] no, perche' 'ultima:ultima6' crea un
#      bersaglio temporaneo nuovo, 'ultima6' o 'ultima6-N' se [ultima6] c'e' gia' (commandLine.cpp:465-477,
#      2069-2078; base/plugins.cpp:728-735);
#   4. ~/.scummvm se e' una cartella, se no $XDG_DATA_HOME/scummvm/saves, di serie ~/.local/share/scummvm/saves
#      (posix-saves.cpp:45-100).
# La configurazione e' --config=FILE (o -c FILE), se no ~/.scummvmrc se c'e', se no
# $XDG_CONFIG_HOME/scummvm/scummvm.ini (backends/platform/sdl/posix/posix.cpp:114-160); se manca vale
# --initial-cfg (config-manager.cpp:80-131). Un '~' iniziale vale la casa (backends/fs/posix/posix-fs.cpp:80-91).
# Si legge soltanto: nessuna cartella si crea (ScummVM crea da se' quella di serie).
MAX_INI = 1 << 20
SEZIONE_INI = re.compile(r'\[([A-Za-z0-9_-]*)\]')
OPZIONI_BREVI_CON_VALORE = set('cilbdegmpqsrx')   # le opzioni corte che prendono l'argomento dopo (commandLine.cpp:714-930)


def espandi(p):
    """Un percorso come lo apre ScummVM: '~' e '~/...' nella casa ($HOME), il resto dalla cartella corrente."""
    casa = os.environ.get('HOME')
    if casa and (p == '~' or p.startswith('~/')):
        p = casa + p[1:]
    return os.path.normpath(os.path.abspath(p))


def da_config(valore):
    """Un percorso scritto da ScummVM nella configurazione (Common::Path::toConfig): '/' fra le parti, e le parti
    con caratteri speciali o non ASCII in punycode 'xn--...', coi byte del nome letti come Latin-1 e i simboli
    speciali preceduti da 0x81 (common/path.cpp:1133-1166, common/punycode.cpp:376-417)."""
    parti = []
    for parte in valore.split('/'):
        if parte.startswith('xn--'):
            try:
                s = parte[4:].encode('ascii').decode('punycode')
                fuori, i = [], 0
                while i < len(s):
                    if s[i] == '\x81' and i + 1 < len(s):
                        fuori.append('\x81' if s[i + 1] == '\x79' else chr(ord(s[i + 1]) - 0x80))
                        i += 2
                    else:
                        fuori.append(s[i])
                        i += 1
                parte = os.fsdecode(''.join(fuori).encode('latin-1'))
            except (UnicodeError, ValueError):
                pass                           # come ScummVM: una parte che non si decodifica resta com'e'
        parti.append(parte)
    return '/'.join(parti)


def leggi_ini(percorso):
    """{dominio: {chiave minuscola: valore}} di un file di configurazione di ScummVM, letto come
    ConfigManager::loadFromStream (common/config-manager.cpp:173-282): commento solo con '#' in prima colonna,
    chiavi senza maiuscole, spazi tolti attorno a chiave e valore, un dominio ripetuto vale l'ultimo; alla prima
    riga guasta (senza '=', fuori da un dominio, nome di dominio non valido) ScummVM smette di leggere e perde il
    dominio in corso. {} se il file non si legge."""
    r = {}
    try:
        # la configurazione e' di chi gioca: la si legge anche se e' un collegamento simbolico (i file di
        # configurazione tenuti con stow e simili; rilievo 13 dell'audit del 15/12/2026), purche' porti a un file vero
        testo = leggi(os.path.realpath(percorso), MAX_INI)[0]
    except OSError:
        return r
    if testo.startswith(b'\xef\xbb\xbf'):
        testo = testo[3:]
    nome, dominio = None, {}
    for riga in testo.decode('utf-8', 'surrogateescape').split('\n'):
        riga = riga.rstrip('\r')
        if not riga or riga[0] == '#':
            continue
        if riga[0] == '[':
            if nome:
                r[nome] = dominio
            m = SEZIONE_INI.match(riga)
            if not m:
                return r
            nome, dominio = m.group(1), {}
            continue
        t = riga.lstrip()
        if not t:
            continue
        if not nome or '=' not in t:
            return r
        k, v = t.split('=', 1)
        dominio[k.strip().lower()] = v.strip()
    if nome:
        r[nome] = dominio
    return r


def argomenti_gioca(progetto, sito):
    """Gli argomenti che gioca.sh scrive nel comando di ScummVM (le righe continuate con la barra rovescia si
    uniscono), con $QUI, $SITO e $HOME sostituiti; quelli con altre variabili, "$@" compreso, si tralasciano:
    gli argomenti di chi lancia gioca.sh li passa gioca.sh stesso (indicizza ... -- "$@")."""
    try:
        testo = leggi(os.path.join(progetto, 'gioca.sh'))[0].decode('utf-8', 'surrogateescape')
    except OSError:
        return []
    valori = {'QUI': progetto, 'SITO': sito, 'HOME': os.environ.get('HOME', '')}
    for riga in re.sub(r'\\\r?\n', ' ', testo).split('\n'):
        if riga.lstrip().startswith('#') or 'scummvm' not in riga:
            continue
        try:
            parole = shlex.split(riga, comments=True)
        except ValueError:
            continue
        for i, p in enumerate(parole):
            if os.path.basename(p) == 'scummvm':
                r = []
                for a in parole[i + 1:]:
                    a = re.sub(r'\$\{(QUI|SITO|HOME)\}|\$(QUI|SITO|HOME)\b', lambda m: valori[m.group(1) or m.group(2)], a)
                    if '$' not in a and '`' not in a:
                        r.append(a)
                return r
    return []


def opzioni_scummvm(argomenti):
    """{'savepath', 'config', 'initial-cfg'} da una riga di comando di ScummVM, letta come parseCommandLine
    (base/commandLine.cpp:521-620): le opzioni lunghe col valore solo nella forma --nome=VALORE, le corte anche
    con il valore nell'argomento dopo (-c FILE); se un'opzione si ripete vale l'ultima."""
    r = {}
    i = 0
    while i < len(argomenti):
        s = argomenti[i]
        if s.startswith('--'):
            nome, uguale, valore = s[2:].partition('=')
            if uguale and valore and nome in ('savepath', 'config', 'initial-cfg'):
                r[nome] = valore
        elif s.startswith('-') and len(s) > 1:
            c, valore = s[1].lower(), s[2:]
            if c in OPZIONI_BREVI_CON_VALORE and not valore:
                valore = argomenti[i + 1] if i + 1 < len(argomenti) else ''
                i += 1
            if valore and c in 'ci':
                r['config' if c == 'c' else 'initial-cfg'] = valore
        i += 1
    return r


def configurazione_scummvm(op, config=None):
    """I domini della configurazione che userebbe ScummVM con le opzioni op (config: quella data da chi chiama)."""
    casa = os.environ.get('HOME')
    ini = config or op.get('config')
    if ini:
        ini = espandi(ini)
    elif casa and os.path.exists(os.path.join(casa, '.scummvmrc')):
        ini = os.path.join(casa, '.scummvmrc')
    else:
        xdg = os.environ.get('XDG_CONFIG_HOME') or (os.path.join(casa, '.config') if casa else '')
        ini = os.path.join(xdg, 'scummvm', 'scummvm.ini')
    if not os.path.isfile(ini) and op.get('initial-cfg'):
        ini = espandi(op['initial-cfg'])
    return leggi_ini(ini)


def cartella_scummvm(progetto=None, sito=SITO, argomenti=(), savepath=None, config=None):
    """La cartella dei salvataggi della ScummVM di gioca.sh (le regole sono qui sopra).
    argomenti: quelli che chi gioca ha dato a gioca.sh ("$@", valgono piu' di quelli scritti in gioca.sh);
    savepath e config: la cartella o la configurazione date da chi chiama (--scummvm-savepath, --scummvm-config);
    la cartella data vale su tutto."""
    if savepath:
        return espandi(savepath)
    progetto = progetto or os.path.normpath(os.path.join(QUI, '..'))
    op = opzioni_scummvm(argomenti_gioca(progetto, sito) + list(argomenti or ()))
    if op.get('savepath'):
        return espandi(op['savepath'])
    env = os.environ.get('SCUMMVM_SAVEPATH')
    if env:
        p = espandi(env)
        if os.path.exists(p) and os.access(p, os.W_OK):
            return p
    sp = configurazione_scummvm(op, config).get('scummvm', {}).get('savepath')
    if sp:
        return espandi(da_config(sp))
    casa = os.environ.get('HOME') or os.path.expanduser('~')
    if os.path.isdir(os.path.join(casa, '.scummvm')):
        return os.path.join(casa, '.scummvm')
    return os.path.join(os.environ.get('XDG_DATA_HOME') or os.path.join(casa, '.local', 'share'), 'scummvm', 'saves')


def intestazione_scummvm(d):
    """L'intestazione estesa che ScummVM mette in fondo al salvataggio (engines/metaengine.cpp:201-236,
    285-340): {'quando': (anno, mese, giorno, ora, minuto), 'descrizione', 'auto', 'durata_ms'}; {} se manca."""
    if len(d) < 4:
        return {}
    pos = struct.unpack_from('<I', d, len(d) - 4)[0]
    if pos == 0 or pos + 17 > len(d) - 4 or d[pos:pos + 6] != b'SVMCR\0':
        return {}
    versione = d[pos + 6]
    data, ora, durata = struct.unpack_from('<IHI', d, pos + 7)
    r = {'quando': (data & 0xffff, (data >> 16) & 0xff, data >> 24, ora >> 8, ora & 0xff), 'durata_ms': durata}
    p = pos + 17
    if versione > 1:
        n = d[p]
        r['descrizione'] = d[p + 1:p + 1 + n].decode('utf-8', 'replace')
        p += 1 + n
    if versione >= 4 and p < len(d):
        r['auto'] = bool(d[p])
    return r


def leggi_scummvm(percorso):
    """(OBJLIST, [blocco degli inventari], intestazione, stat) di un salvataggio di Nuvie; None se il
    file non e' un salvataggio di Ultima VI che si sa leggere."""
    d, st = leggi(percorso, MAX_SCUMMVM)
    if d[:2] == b'\x1f\x8b':                 # i salvataggi compressi di ScummVM (Nuvie non comprime)
        try:                                  # al piu' MAX_SCUMMVM byte decompressi: niente bombe
            z = zlib.decompressobj(16 + zlib.MAX_WBITS)
            d = z.decompress(d, MAX_SCUMMVM + 1)
        except zlib.error:
            return None
        if len(d) > MAX_SCUMMVM or not z.eof:        # troppo grande, o troncato
            return None
    if len(d) < 8 or struct.unpack_from('<HH', d, 0) != (NUVIE_VERSIONE, NUVIE_U6):
        return None
    p, inventari = 4, None
    for i in range(NUVIE_BLOCCHI):
        if p + 2 > len(d):
            return None
        fine = p + 2 + 8 * struct.unpack_from('<H', d, p)[0]
        if fine > len(d):
            return None
        if i == 0:
            inventari = d[p:fine]
        p = fine
    if p + 4 > len(d):
        return None
    n = struct.unpack_from('<I', d, p)[0]
    if n < OBJLIST_MIN or p + 4 + n > len(d):
        return None
    return d[p + 4:p + 4 + n], [inventari], intestazione_scummvm(d), st


def voce_scummvm(percorso, luoghi, sotto=None):
    nome = os.path.basename(percorso)
    try:
        letto = leggi_scummvm(percorso)
    except OSError as e:
        print('salvataggi: %s illeggibile (%s)' % (percorso, e), file=sys.stderr)
        return None
    if letto is None:
        return None
    ol, blocchi, testa, st = letto
    reale = st.st_mtime
    if 'quando' in testa:
        try:
            t = time.mktime(datetime.datetime(*testa['quando']).timetuple())
            # l'intestazione ha i minuti, il file i secondi: la data del file se e' dello stesso minuto; una data
            # d'intestazione fuori dal calendario (1/1/0001, un orologio a zero) non vale, vale quella del file
            if istante(t) is not None and t > 0:
                reale = st.st_mtime if 0 <= st.st_mtime - t < 60 else t
        except (ValueError, OverflowError, OSError):
            pass
    v = {'id': 'scummvm-' + nome, 'motore': 'ScummVM', 'nome': testa.get('descrizione') or nome,
         'reale': istante(reale) or istante(st.st_mtime)}
    v.update(riassunto(ol, blocchi))
    v['percorso'] = percorso
    v['slot'] = int(NOME_SCUMMVM.match(nome).group(2))
    if 'auto' in testa:
        v['autosalvataggio'] = testa['auto']
    return con_luogo(v, luoghi, sotto)


def salvataggi_scummvm(cartella):
    try:
        voci = sorted(os.scandir(cartella), key=lambda v: v.name)
    except OSError:
        return []
    return [v.path for v in voci if NOME_SCUMMVM.match(v.name) and v.is_file(follow_symlinks=False)]


# ----- l'indice per il sito ------------------------------------------------------------------------
def voci(sito, gioco=GIOCO, scummvm=None, argomenti=(), config=None):
    """(privato/salvataggi, voci dal piu' recente, cartella di ScummVM letta). scummvm, argomenti, config: come
    savepath, argomenti e config di cartella_scummvm() (il progetto di gioca.sh e' quello di questo file)."""
    sal = cartella_salvataggi(sito)
    luoghi = carica_luoghi(sito)
    sotto = Sotterranei(gioco, sito) if gioco else None      # i nomi dei sotterranei: si carica solo se servono
    cartella = cartella_scummvm(None, sito, argomenti, scummvm, config)
    r = []
    for p in salvataggi_scummvm(cartella):
        try:
            v = voce_scummvm(p, luoghi, sotto)
        except Exception as e:       # un salvataggio strano non toglie l'indice agli altri
            print('salvataggi: %s saltato (%s: %s)' % (testi_validi(p), type(e).__name__, e), file=sys.stderr)
            continue
        if v:
            r.append(v)
    r.sort(key=lambda v: (v.get('reale') or '', v['id']), reverse=True)
    return sal, r, cartella


def indicizza(sito, gioco=GIOCO, scummvm=None, argomenti=(), config=None):
    """Scrive privato/salvataggi/indice.json: i salvataggi di ScummVM, dal piu' recente."""
    sal, elenco, cartella = voci(sito, gioco, scummvm, argomenti=argomenti, config=config)
    indice = {'aggiornato': adesso(), 'salvataggi': elenco}
    if cartella:
        indice['scummvm'] = cartella
    indice = testi_validi(indice)
    scrivi_json(os.path.join(sal, 'indice.json'), indice)
    return indice


# ----- riga di comando -----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='comando', required=True)
    p = sub.add_parser('indicizza', help='scrive privato/salvataggi/indice.json')
    p.add_argument('--sito', default=SITO)
    p.add_argument('--gioco', default=GIOCO)
    p.add_argument('--scummvm-savepath', '--scummvm', dest='scummvm', metavar='CARTELLA',
                   help='cartella dei salvataggi di ScummVM (di serie: quella che usa gioca.sh)')
    p.add_argument('--scummvm-config', metavar='FILE',
                   help='configurazione di ScummVM da leggere (di serie: quella che usa gioca.sh)')
    p.add_argument('scummvm_argomenti', nargs='*', metavar='-- ARGOMENTI',
                   help='dopo --, gli argomenti dati a gioca.sh (--savepath=, --config=, -c)')
    a = ap.parse_args()
    try:
        indice = indicizza(a.sito, a.gioco, a.scummvm, a.scummvm_argomenti, a.scummvm_config)
        print('salvataggi: indice con %d salvataggi (ScummVM: %s)' % (len(indice['salvataggi']), indice.get('scummvm')),
              file=sys.stderr)
    except (Errore, OSError) as e:
        print('salvataggi: %s' % e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
