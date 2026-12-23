#!/usr/bin/env python3
"""La percorribilita' di Britannia per «Come ci arrivo» (web/dati/strade.json e porte.json, onda 4).

Ricava dai file del gioco, casella per casella e con la regola del motore, dove si passa a piedi: la carta (MAP, CHUNKS),
i flag delle tessere (TILEFLAG), gli oggetti della partita nuova (LZOBJBLK, LZDNGBLK, BASETILE). In piu' elenca cio' che
si apre (porte, saracinesche, ponti levatoi), i passaggi fra i livelli (scale a pioli, grotte, buche), le porte
d'ingresso degli edifici e delle botteghe, e le stanze che il gioco nomina (mappa/manuale/stanze.json, scritte a mano,
ognuna con la battuta da cui viene). Il calcolo della strada lo fa il browser (web/assets/strade_calcolo.js).

    python3 mappa/strumenti/genera_strade.py                scrive web/dati/strade.json e porte.json
    python3 mappa/strumenti/genera_strade.py --controlla    non scrive: dice che cosa e' cambiato, anche in guida.json (esce con 1)
    python3 mappa/strumenti/genera_strade.py --mostra X0,Y0,X1,Y1,Z    una zona della griglia, a caratteri

La regola del motore (Map::is_passable, core/map.cpp; ObjManager::is_passable, core/obj_manager.cpp)
====================================================================================================
Una casella e' chiusa se la copre un pezzo qualunque di un oggetto con la tessera che blocca (flags1 & 0x2; una tessera
larga copre anche la casella a ovest con t-1, una alta quella a nord, una larga e alta tutte e quattro). Se no, e' aperta
quando ci poggia un oggetto «forced passable» (flags3 & 0x4: ponti, passerelle, gradini). Se no vale la tessera della
carta (flags1 & 0x2). Il costo di un passo e' 5 piu' l'impedenza (flags1 >> 4) della carta e degli oggetti
(Player::moveRelative, PLAYER_BASE_MOVEMENT_COST; Map::get_impedance): le strade costano meno del bosco, percio' la strada
piu' breve segue le strade. In diagonale non si passa solo se sono chiuse tutte e due le caselle ai lati.

Il file (web/dati/strade.json)
==============================
  versione   1
  lati       [1024, 256, 256, 256, 256, 256]
  griglie    una stringa per livello, riga per riga: ogni corsa e' la lettera della classe (A-Q, sotto) seguita da
             quante caselle (in base 36, minuscole; niente se e' una sola)
  porte      [x, y, z, tipo, verso, q, ingresso]: la casella da cui si passa; tipo 7-10 (le classi sotto) o 0 se
             all'inizio e' aperta (o e' un vano senza battente); verso 0 si attraversa da nord a sud, 1 da ovest a est;
             q e' il numero della chiave; ingresso: 0 fra due stanze, 1 se l'aperto e' a nord (o a ovest), 2 se e' a
             sud (o a est)
  saracinesche  [x, y, z, q, abbassata]: il vano e la leva che lo comanda (q)
  leve       [x, y, z, q, interruttore]
  ponti      [x0, y0, x1, y1, z]: le caselle percorribili di un ponte levatoio calato
  argani     [x, y, z, ponte]
  campi      [x, y, z, q]: q 0 un campo protettivo (lo toglie la magia «Dissolvi campo», circle_03/dispel_field.lua), se no
             un campo elettrico, che quella magia non toglie: lo spegne l'interruttore di numero q (U6UseCode::use_switch)
  portali    [x, y, z]: dove portano i portali rossi della Sfera delle Lune (red_moongate_tbl; cronista.py, PORTALI_ROSSI)
  passaggi   [x, y, z, ax, ay, az, tipo]: 0 scala a pioli in giu', 1 in su, 2 grotta, 3 buca
  passerelle [x0, y0, x1, y1, z]: i ponticelli (oggetto 286) sull'acqua

Il file piccolo (web/dati/porte.json), che la Mappa legge quando si ingrandisce, senza la griglia
=================================================================================================
  porte      [x, y, z, verso, ingresso]: le sole porte d'ingresso (non quelle segrete), come sopra
  stanze     [{id, nome, a, in, edificio, punto, riquadro, spoiler}]: dalla curatela (mappa/manuale/stanze.json)
  botteghe   {png: [[x, y, z], ...]}: le porte d'ingresso dell'edificio dov'e' il banco, dalla piu' vicina

Le classi: A chiusa; B, C, D, E libera (impedenza 0, 1-3, 4-7, 8-15 e oltre); F palude (avvelena); G lava, fuoco, spuntoni;
H porta chiusa ma non a chiave; I porta chiusa a chiave; J porta sigillata per magia; K porta segreta o passaggio
scorrevole; L saracinesca abbassata; M ponte levatoio alzato (la casella com'e' col ponte calato); N acqua navigabile;
O campo di energia; P un oggetto che si sposta (blocca, ma ha un peso); Q riva: ci si cammina, e ci passano scialuppe e
zattere ma non le navi (U6Actor::check_move, MOVETYPE_U6_WATER_LOW e HIGH).
L'acqua navigabile e' quella dove una barca serve: il mare, i fiumi, i laghi (la scialuppa si sposta, la zattera si porta in
spalla) e gli specchi d'acqua che ne hanno gia' una; fontane, vasche, pozze e il fossato del castello sono chiusi.

L'uscita e' identica a ogni esecuzione. I dati vengono dalla carta originale: il file resta nel sito, come oggetti_N.json.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]

import cronista           # noqa: E402
import genera_dati as g   # noqa: E402
import u6lzw              # noqa: E402

DATI = g.OUT
USCITE = {'strade.json': os.path.join(DATI, 'strade.json'), 'porte.json': os.path.join(DATI, 'porte.json')}
STANZE = os.path.join(os.path.dirname(HERE), 'manuale', 'stanze.json')
LATI = (1024, 256, 256, 256, 256, 256)

(CHIUSA, LIBERA0, LIBERA1, LIBERA2, LIBERA3, PALUDE, FUOCO, PORTA, A_CHIAVE, MAGICA, SEGRETA, SARACINESCA, PONTE, ACQUA,
 CAMPO, SPOSTABILE, RIVA) = range(17)

# gli oggetti che contano, coi numeri di core/u6_objects.h
PORTE = (297, 298, 299, 300)
VANO, SEGRETA_OBJ, SARACINESCA_OBJ = 301, 334, 310
SCORREVOLI = (278, 280)                   # OBJ_U6_V_PASSTHROUGH, OBJ_U6_H_PASSTHROUGH
LEVA, INTERRUTTORE, ARGANO, PONTE_OBJ = 268, 174, 288, 269
CAMPO_ELETTRICO, CAMPO_PROTETTO = 175, 319
SCALA, GROTTA, BUCA = 305, 326, 308
PASSERELLA, BARCHE = 286, (412, 414, 415)
BLOCCA, ACQUA_F, DANNO = 0x2, 0x1, 0x8
PALUDI = (2, 3, 4, 5)                     # le tessere che avvelenano (le altre che fanno danno sono lava: 221-223)
SPECCHIO = 40                             # uno specchio d'acqua piu' piccolo di cosi' e' una vasca o una pozza


class Gioco:
    """La carta, le tessere e gli oggetti della partita nuova."""

    def __init__(self):
        t = g.rd('TILEFLAG')
        self.f1, self.f2, self.f3 = t[:2048], t[2048:4096], t[0x1400:0x1400 + 2048]
        self.base = g.basetile()
        self.pesi = t[0x1000:0x1000 + 1024]               # ObjManager::loadWeightTable: i pesi, da 0x1000
        self.carta = self._carta()
        self.oggetti = self._oggetti()

    @staticmethod
    def _carta():
        m, ch = g.rd('MAP'), g.rd('CHUNKS')

        def c12(o, i):
            p = o + (i // 2) * 3
            return m[p] | ((m[p + 1] & 15) << 8) if i % 2 == 0 else (m[p + 1] >> 4) | (m[p + 2] << 4)

        livelli = []
        s = bytearray(1024 * 1024)
        for sc in range(64):
            wx, wy = sc % 8 * 128, sc // 8 * 128
            for i in range(256):
                c, x, y = c12(sc * 384, i) * 64, wx + i % 16 * 8, wy + i // 16 * 8
                for r in range(8):
                    s[(y + r) * 1024 + x:(y + r) * 1024 + x + 8] = ch[c + r * 8:c + r * 8 + 8]
        livelli.append(s)
        for z in range(5):
            d = bytearray(65536)
            for i in range(1024):
                c, x, y = c12(64 * 384 + z * 1536, i) * 64, i % 32 * 8, i // 32 * 8
                for r in range(8):
                    d[(y + r) * 256 + x:(y + r) * 256 + x + 8] = ch[c + r * 8:c + r * 8 + 8]
            livelli.append(d)
        return livelli

    @staticmethod
    def _oggetti():
        tutti = []
        for nome, quanti in (('LZOBJBLK', 64), ('LZDNGBLK', 5)):
            buf, p = u6lzw.decompress(g.rd(nome)), 0
            for _ in range(quanti):
                o, p = g.leggi_oggetti(buf, p)
                tutti += [v for v in o if v['st'] == 0]   # solo quelli posati sulla carta
        return tutti

    def tessera(self, o):
        return self.base[o['obj']] + o['frame']

    def pezzi(self, o, t=None):
        """Le caselle coperte dalla tessera: [(x, y, tessera)], la prima e' quella dell'oggetto. Per la percorribilita' vale
        la regola del motore (ObjManager::is_passable): di una figura 2x2 il pezzo in alto lo cerca un numero indietro,
        come quello a sinistra, e non due come quando la disegna."""
        t = self.tessera(o) if t is None else t
        x, y, lato = o['x'], o['y'], LATI[o['z']]
        larga, alta = self.f2[t] & 0x80, self.f2[t] & 0x40
        fuori = [(x, y, t)]
        if larga and alta:
            fuori += [(x - 1, y, t - 1), (x, y - 1, t - 1), (x - 1, y - 1, t - 3)]
        elif larga:
            fuori.append((x - 1, y, t - 1))
        elif alta:
            fuori.append((x, y - 1, t - 1))
        return [(a % lato, b % lato, c) for a, b, c in fuori]


def griglie(gi):
    """[bytearray di classi per livello] e gli elenchi di cio' che si apre, si scende e si comanda."""
    f1, f3 = gi.f1, gi.f3
    qui = [dict() for _ in LATI]                          # casella -> [(oggetto, tessera, e' la sua base)]
    for o in gi.oggetti:
        for i, (x, y, t) in enumerate(gi.pezzi(o)):
            qui[o['z']].setdefault((x, y), []).append((o, t, i == 0))

    porte, saracinesche, leve, ponti, argani, passaggi = [], [], [], [], [], []
    speciali = [dict() for _ in LATI]                     # casella -> classe imposta da un oggetto che si apre

    vani = {(o['x'], o['y'], o['z']): o for o in gi.oggetti if o['obj'] == VANO}
    for o in gi.oggetti:
        x, y, z, n, f, q = (o[k] for k in ('x', 'y', 'z', 'obj', 'frame', 'qual'))
        s = speciali[z]
        if n in PORTE:
            tipo = 0 if f <= 3 else PORTA if f <= 7 else A_CHIAVE if f <= 11 else MAGICA
            porte.append([x, y, z, tipo, 0 if f % 4 == 1 else 1, q if tipo == A_CHIAVE else 0])
            if tipo:
                s[x, y] = tipo
        elif n == SEGRETA_OBJ:
            porte.append([x, y, z, SEGRETA if f % 2 == 0 else 0, 0 if f < 2 else 1, 0])
            if f % 2 == 0:
                s[x, y] = SEGRETA
        elif n in SCORREVOLI and f < 2:
            porte.append([x, y, z, SEGRETA, 1 if n == SCORREVOLI[0] else 0, 0])
            s[x, y] = SEGRETA
        elif n == SARACINESCA_OBJ:
            s[x, y] = SARACINESCA
        elif n in (CAMPO_ELETTRICO, CAMPO_PROTETTO):
            s[x, y] = CAMPO
        elif n in (LEVA, INTERRUTTORE):
            leve.append([x, y, z, q, int(n == INTERRUTTORE)])
        elif n in (SCALA, GROTTA, BUCA):
            passaggi.append([x, y, z, *arrivo(o), {SCALA: 0 if f == 0 else 1, GROTTA: 2, BUCA: 3}[n]])
    for (x, y, z), o in vani.items():
        if o['qual'] and any(v[2] == z and v[3] == o['qual'] and not v[4] for v in leve):
            saracinesche.append([x, y, z, o['qual'], int(speciali[z].get((x, y)) == SARACINESCA)])

    campi = []
    for o in gi.oggetti:
        if o['obj'] in (CAMPO_ELETTRICO, CAMPO_PROTETTO):
            p = o['x'], o['y'], o['z']
            q = 0
            if o['obj'] == CAMPO_ELETTRICO:
                # il motore da' al vano di Covetous il numero del suo interruttore solo quando lo si usa (use_switch, «hack»)
                q = 113 if p == (160, 3, 1) else vani[p]['qual']
                if not any(v[2] == o['z'] and v[3] == q and v[4] for v in leve):
                    raise SystemExit('genera_strade: il campo elettrico in %d, %d (livello %d) non ha un interruttore' % p)
            campi.append([*p, q])

    def aperta(x, y, z):
        """La regola del motore, coi ponti e le porte come sono all'inizio."""
        cose = qui[z].get((x, y), ())
        if any(f1[t] & BLOCCA for _, t, _ in cose):
            return False
        if any(b and f3[t] & 4 for _, t, b in cose):
            return True
        return not f1[gi.carta[z][y * LATI[z] + x]] & BLOCCA

    # il ponte levatoio (U6UseCode::drawbridge_open): da alzato e' una riga sola, i fotogrammi 6, 7... 8; calato scende
    # verso sud finche' non tocca terra. I due bordi (catene) bloccano, le caselle di mezzo no
    for o in sorted((o for o in gi.oggetti if o['obj'] == PONTE_OBJ and o['frame'] == 6), key=lambda o: (o['z'], o['y'], o['x'])):
        x, y, z = o['x'], o['y'], o['z']
        largo = 1
        while any(v['obj'] == PONTE_OBJ for v, _, _ in qui[z].get((x + largo, y), ())):
            largo += 1
        fine = y + 1
        while not aperta(x, fine + 1, z):
            fine += 1
        fine += 1
        ponti.append([x + 1, y, x + largo - 2, fine, z])
        for b in range(y, fine + 1):
            for a in range(x + 1, x + largo - 1):
                speciali[z][a, b] = PONTE
        for a in gi.oggetti:
            if a['obj'] == ARGANO and a['z'] == z and abs(a['y'] - y) <= 2 and x - 2 <= a['x'] <= x + largo + 1:
                argani.append([a['x'], a['y'], z, len(ponti) - 1])

    uscita = []
    for z, lato in enumerate(LATI):
        d, carta = bytearray(lato * lato), gi.carta[z]
        nuda = bytes(PALUDE if t in PALUDI else classe_tessera(f1[t], 0) for t in range(256))
        d[:] = carta.translate(nuda)                      # prima la carta nuda, poi le caselle con oggetti
        for (x, y), cose in qui[z].items():
            i = y * lato + x
            t = carta[i]
            chiudono = [(o, tt) for o, tt, _ in cose if f1[tt] & BLOCCA]
            if (x, y) in speciali[z]:
                # chiusa da cio' che si apre; se la chiude anche altro, resta chiusa
                altri = [o for o, _ in chiudono if o['obj'] not in PORTE + SCORREVOLI
                         + (SEGRETA_OBJ, SARACINESCA_OBJ, CAMPO_ELETTRICO, CAMPO_PROTETTO, PONTE_OBJ)]
                d[i] = CHIUSA if altri else speciali[z][x, y]
                continue
            if chiudono:
                # un oggetto che si sposta ha un peso (0: non si muove; 255: si sposta ma non si prende,
                # ObjManager::can_get_obj)
                mobili = all(gi.pesi[o['obj']] for o, _ in chiudono)
                sotto = not f1[t] & BLOCCA
                d[i] = SPOSTABILE if mobili and sotto else CHIUSA
                continue
            imp = sum(f1[tt] >> 4 for _, tt, _ in cose)
            danno = any(f1[tt] & DANNO and b for _, tt, b in cose)
            forzata = any(b and f3[tt] & 4 for _, tt, b in cose)
            if forzata:
                d[i] = FUOCO if danno else classe_libera(imp + (0 if f1[t] & BLOCCA else f1[t] >> 4))
            elif danno and not f1[t] & BLOCCA:
                d[i] = FUOCO
            else:
                d[i] = nuda[t] if t in PALUDI else classe_tessera(f1[t], imp)
        for (x, y), c in speciali[z].items():             # le caselle del ponte calato: sull'acqua del fossato
            if c == PONTE:
                d[y * lato + x] = PONTE
        acque(d, lato, [(o['x'], o['y']) for o in gi.oggetti if o['z'] == z and o['obj'] in BARCHE])
        uscita.append(d)
    return uscita, dict(porte=porte, saracinesche=saracinesche, leve=leve, ponti=ponti, argani=argani, passaggi=passaggi, campi=sorted(campi, key=lambda c: (c[2], c[1], c[0])))


def acque(d, lato, barche):
    """Lascia navigabile (N) il mare, i fiumi, i laghi e l'acqua che ha una barca; fontane, vasche, pozze e fossati tornano chiusi."""
    visto, buone = bytearray(len(d)), set()
    vicine = {(y + b) * lato + x + a for x, y in barche for a in range(-2, 3) for b in range(-2, 3)
              if 0 <= x + a < lato and 0 <= y + b < lato}
    for s in range(len(d)):
        if d[s] != ACQUA or visto[s]:
            continue
        zona, coda = [], [s]                              # le barche vanno in otto direzioni e passano dalle rive
        visto[s] = 1
        while coda:
            i = coda.pop()
            zona.append(i)
            x, y = i % lato, i // lato
            for a, b in ((x + u, y + v) for u in (-1, 0, 1) for v in (-1, 0, 1) if u or v):
                j = b * lato + a
                if 0 <= a < lato and 0 <= b < lato and d[j] in (ACQUA, RIVA) and not visto[j]:
                    visto[j] = 1
                    coda.append(j)
        fossato = len(zona) < 5000 and any(d[j] == PONTE for i in zona if d[i] == ACQUA for j in (i - 1, i + 1))
        if fossato or (sum(d[i] == ACQUA for i in zona) < SPECCHIO and not any(i in vicine for i in zona)):
            for i in zona:
                if d[i] == ACQUA:
                    d[i] = CHIUSA


def ponticelli(gi):
    """I riquadri delle passerelle sull'acqua (grappoli contigui)."""
    out = []
    for z, lato in enumerate(LATI):
        c = {(o['x'], o['y']) for o in gi.oggetti if o['z'] == z and o['obj'] == PASSERELLA
             and gi.f1[gi.carta[z][o['y'] * lato + o['x']]] & ACQUA_F}
        while c:
            coda = [min(c, key=lambda k: (k[1], k[0]))]
            c.discard(coda[0])
            tutte = []
            while coda:
                x, y = coda.pop()
                tutte.append((x, y))
                for k in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if k in c:
                        c.discard(k)
                        coda.append(k)
            xs, ys = [k[0] for k in tutte], [k[1] for k in tutte]
            out.append([min(xs), min(ys), max(xs), max(ys), z])
    return sorted(out, key=lambda r: (r[4], r[1], r[0]))


def classe_libera(imp):
    return LIBERA0 if imp == 0 else LIBERA1 if imp <= 3 else LIBERA2 if imp <= 7 else LIBERA3


def classe_tessera(f, imp):
    if f & BLOCCA:
        return ACQUA if f & ACQUA_F and not f & 0x4 else CHIUSA
    if f & ACQUA_F:
        return RIVA
    if f & DANNO:
        return FUOCO                                      # le paludi le mette griglie(), dalla tessera
    return classe_libera((f >> 4) + imp)


def arrivo(o):
    """Dove porta una scala, una grotta o una buca (U6UseCode::use_ladder, enter_dungeon)."""
    x, y, z, q = o['x'], o['y'], o['z'], o['qual']
    if o['obj'] == SCALA and o['frame'] != 0:             # in su
        if z == 1:
            return (x // 8 * 32 + (q & 3) * 8 + x % 8, y // 8 * 32 + (q >> 2 & 3) * 8 + y % 8, 0)
        return (x, y, z - 1)
    if z == 0:
        return ((x & 7) | (x >> 2 & 0xF8), (y & 7) | (y >> 2 & 0xF8), 1)
    return (x, y, z + 1 if z < 5 else z - 1)


# --- le porte d'ingresso e le stanze ---------------------------------------------------------------------------

def zone(d, lato, chiuse, partenza, massimo=None):
    """Riempimento a quattro direzioni delle caselle percorribili, senza passare da «chiuse»."""
    visto, coda = {partenza}, [partenza]
    while coda:
        i = coda.pop()
        x, y = i % lato, i // lato
        for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            j = b * lato + a
            if 0 <= a < lato and 0 <= b < lato and j not in visto and j not in chiuse and d[j] in APERTE:
                visto.add(j)
                coda.append(j)
        if massimo and len(visto) > massimo:
            return None
    return visto


APERTE = {LIBERA0, LIBERA1, LIBERA2, LIBERA3, RIVA, PALUDE, FUOCO, PONTE, SPOSTABILE, CAMPO}
FUORI_DA = 250                           # piu' caselle di cosi', con tutte le porte chiuse: e' l'aperto (gli
                                         # interni arrivano a 154, l'aperto piu' piccolo, un isolotto, e' di 437)


class Edifici:
    """Interni ed esterno del livello 0, con tutte le porte chiuse."""

    def __init__(self, d, porte, vani, lato=1024):
        self.d, self.lato = d, lato
        self.chiuse = {p[1] * lato + p[0] for p in porte if p[2] == 0} | {y * lato + x for x, y in vani}
        self.zona = {}
        self.quante = []

    def di(self, x, y):
        """Il numero della zona della casella (None se e' chiusa), 0 = l'aperto."""
        i = y * self.lato + x
        if i in self.zona:
            return self.zona[i]
        if self.d[i] not in APERTE or i in self.chiuse:
            return None
        z = zone(self.d, self.lato, self.chiuse, i, FUORI_DA)
        if z is None:
            self.zona[i] = 0
            return 0
        n = len(self.quante) + 1
        self.quante.append(z)
        for j in z:
            self.zona[j] = n
        return n

    def lati(self, p):
        """Le due zone ai lati di una porta [x, y, z, tipo, verso...]."""
        x, y = p[0], p[1]
        return (self.di(x, y - 1), self.di(x, y + 1)) if p[4] == 0 else (self.di(x - 1, y), self.di(x + 1, y))


def corse(d):
    """La griglia come testo: lettera della classe e quante caselle (base 36)."""
    out, i, n = [], 0, len(d)
    cifre = '0123456789abcdefghijklmnopqrstuvwxyz'
    while i < n:
        j, c = i, d[i]
        while j < n and d[j] == c:
            j += 1
        q, s = j - i, ''
        if q > 1:
            while q:
                q, r = divmod(q, 36)
                s = cifre[r] + s
        out.append(chr(65 + c) + s)
        i = j
    return ''.join(out)


def mostra(d, lato, x0, y0, x1, y1):
    segni = '#.,:;pfDLM?G=~*o-'
    print('      ' + ''.join(str(x // 10 % 10) if x % 10 == 0 else ' ' for x in range(x0, x1)))
    for y in range(y0, y1):
        print('%4d  %s' % (y, ''.join(segni[d[y * lato + x]] for x in range(x0, x1))))


def ingressi(gi, d, e):
    """Segna le porte d'ingresso (settimo campo di ogni porta) e trova quelle di ogni bottega."""
    con_porta = {(p[0], p[1], p[2]) for p in e['porte']} | {(s[0], s[1], s[2]) for s in e['saracinesche'] if s[4]}
    vani = [[o['x'], o['y'], o['z'], 0, 1 if o['frame'] % 4 == 3 else 0, 0] for o in gi.oggetti
            if o['obj'] == VANO and o['z'] == 0 and (o['x'], o['y'], 0) not in con_porta]
    ed = Edifici(d[0], e['porte'], [(o['x'], o['y']) for o in gi.oggetti if o['obj'] == VANO and o['z'] == 0])
    da_zona = {}                                          # zona -> [(porta, la zona dall'altra parte)]
    tutte = []
    for p in sorted(e['porte'], key=lambda p: (p[2], p[1], p[0])) + sorted(vani, key=lambda p: (p[1], p[0])):
        dentro = 0
        if p[2] == 0:
            a, b = ed.lati(p)
            dentro = 0 if None in (a, b) or (a == 0) == (b == 0) else 1 if a == 0 else 2
            for u, v in ((a, b), (b, a)):
                if u is not None and v is not None and u != v:
                    da_zona.setdefault(u, []).append((p, v))
        if p[3] or dentro or p[:3] in [q[:3] for q in e['porte']]:
            tutte.append(p + [dentro])
    e['porte'] = sorted(tutte, key=lambda p: (p[2], p[1], p[0]))

    dati = json.load(open(os.path.join(DATI, 'botteghe.json'), encoding='utf-8'))
    botteghe = {}
    for b in dati['botteghe']:
        for k in b.get('banco') or ():
            if k['z'] != 0:
                continue
            z = ed.di(k['x'], k['y'])
            for a, c in ((0, 1), (0, -1), (1, 0), (-1, 0)):     # il banco puo' essere su una sedia che blocca
                if z is None:
                    z = ed.di(k['x'] + a, k['y'] + c)
            if not z:
                continue                                  # all'aperto, o in un'area aperta: nessuna porta da mostrare
            fatte, giro, trovate = {z}, [z], []
            while giro and not trovate:                   # la porta sulla strada, o quella della stanza piu' esterna
                poi = []
                for u in giro:
                    for p, v in da_zona.get(u, ()):
                        if p[3] in (A_CHIAVE, MAGICA, SEGRETA):
                            continue
                        if v == 0:
                            trovate.append(p[:3])
                        elif v not in fatte:
                            fatte.add(v)
                            poi.append(v)
                giro = poi
            if trovate:
                trovate = sorted({tuple(p) for p in trovate},
                                 key=lambda p: (max(abs(p[0] - k['x']), abs(p[1] - k['y'])), p[1], p[0]))
                vecchie = botteghe.setdefault(str(b['png']), [])
                vecchie += [list(p) for p in trovate[:3] if list(p) not in vecchie]
                break
    return botteghe


def stanze(gi, d):
    """La curatela delle stanze, controllata sui testi e sulla griglia."""
    import u6po
    cur = json.load(open(STANZE, encoding='utf-8'))['stanze']
    testi = ' '.join(re.sub(r'\s+', ' ', v.msgstr or '')
                     for v in u6po.read(os.path.join(g.TRAD, 'dialoghi.po')).values())
    fuori, guai = [], []
    for s in cur:
        x, y, z = s['punto']
        x0, y0, x1, y1 = s['riquadro']
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            guai.append('%s: il punto non sta nel riquadro' % s['id'])
        if d[z][y * LATI[z] + x] not in APERTE:
            guai.append('%s: al punto %d,%d,%d non si passa' % (s['id'], x, y, z))
        if 'cita' in s and s['cita'] not in testi:
            guai.append('%s: la battuta citata non e\' piu\' nei dialoghi: %s' % (s['id'], s['cita']))
        if 'cita' not in s and not any(o['obj'] == s.get('oggetto') and o['z'] == z and x0 <= o['x'] <= x1
                                       and y0 <= o['y'] <= y1 for o in gi.oggetti):
            guai.append('%s: ne\' battuta ne\' oggetto' % s['id'])
        fuori.append({k: s[k] for k in ('id', 'nome', 'a', 'in', 'edificio', 'punto', 'riquadro', 'spoiler', 'nota') if k in s})
    if guai:
        sys.exit('stanze.json da rivedere:\n  ' + '\n  '.join(guai))
    return fuori


def genera():
    gi = Gioco()
    d, e = griglie(gi)
    genera.gioco = gi                                     # per controlla_guida()
    botteghe = ingressi(gi, d, e)
    visibili = [[p[0], p[1], p[2], p[4], p[6]] for p in e['porte'] if p[6] and p[3] != SEGRETA]
    return d, {'strade.json': {'versione': 1, 'lati': list(LATI), 'griglie': [corse(x) for x in d], **e, 'passerelle': ponticelli(gi),
                               'portali': [list(p) for p in cronista.PORTALI_ROSSI]},
               'porte.json': {'versione': 1, 'porte': visibili, 'stanze': stanze(gi, d), 'botteghe': botteghe}}


def controlla_guida(gi, stanze_note, d):
    """dati/guida.json (la guida del pellegrino) dice dove stanno certe cose, e a che ora aprono certe botteghe: che cosa
    non torna piu' coi dati del gioco. Le voci portano le prove con se': _cose [obj, x, y, z] posati sulla carta, _orari
    [personaggio, dalle, alle, ...] di dati/botteghe.json, punto (dove apre la Mappa) e meta di «Come ci arrivo»: una stanza,
    una bottega o un punto in cui si cammina; non una persona, che chi comincia non conosce ancora."""
    guida = json.load(open(os.path.join(DATI, 'guida.json'), encoding='utf-8'))
    botteghe = {b['png']: b for b in json.load(open(os.path.join(DATI, 'botteghe.json'), encoding='utf-8'))['botteghe']}
    posati = {(o['obj'], o['x'], o['y'], o['z']) for o in gi.oggetti}
    guai, viste = [], set()
    for v in guida['voci']:
        chi = 'guida.json, «%s»: ' % v['id']
        if v['id'] in viste:
            guai.append(chi + 'c\'e\' due volte')
        viste.add(v['id'])
        for cosa in v.get('_cose', []):
            if tuple(cosa) not in posati:
                guai.append(chi + 'l\'oggetto %d non e\' in %d, %d (livello %d)' % tuple(cosa))
        for png, *ore in v.get('_orari', []):
            banco = [h for t in botteghe.get(png, {}).get('banco', []) for h in (t['da'], t['a'])]
            if banco != ore:
                guai.append(chi + 'il banco di %d e\' aperto %s, non %s' % (png, banco, ore))
        q = v.get('punto')
        if q and not (0 <= q['z'] < 6 and 0 <= q['x'] < LATI[q['z']] and 0 <= q['y'] < LATI[q['z']]):
            guai.append(chi + 'il punto e\' fuori dalla carta')
        tipo, _, quale = (v.get('meta') or '').partition(':')
        if tipo == 'punto':
            x, y, z = map(int, quale.split(','))
            buona = d[z][y * LATI[z] + x] in (LIBERA0, LIBERA1, LIBERA2, LIBERA3)
        else:
            buona = {'stanza': quale in stanze_note, 'bottega': quale.isdigit() and int(quale) in botteghe}.get(tipo, not tipo)
        if not buona:
            guai.append(chi + 'la meta «%s» non va bene' % v['meta'])
    return guai


def testo(dati):
    """Una riga per elenco: si legge a occhio e le differenze si vedono."""
    righe = []
    for k, v in dati.items():
        if k in ('griglie', 'stanze'):
            corpo = '[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in v) + ']'
        else:
            corpo = json.dumps(v, ensure_ascii=False, separators=(',', ':'))
        righe.append('"%s":%s' % (k, corpo))
    return '{' + ',\n'.join(righe) + '}\n'


def main():
    a = sys.argv[1:]
    if '-h' in a or '--help' in a:
        print(__doc__)
        return 0
    d, dati = genera()
    if '--mostra' in a:
        x0, y0, x1, y1, z = map(int, a[a.index('--mostra') + 1].split(','))
        mostra(d[z], LATI[z], x0, y0, x1, y1)
        return 0
    s, p = dati['strade.json'], dati['porte.json']
    conto = '%d porte (%d d\'ingresso), %d passaggi, %d stanze, %d botteghe con la porta' % (
        len(s['porte']), len(p['porte']), len(s['passaggi']), len(p['stanze']), len(p['botteghe']))
    diversi = 0
    for nome, uscita in USCITE.items():
        nuovo = testo(dati[nome])
        vecchio = open(uscita, encoding='utf-8').read() if os.path.exists(uscita) else ''
        if '--controlla' in a:
            if nuovo != vecchio:
                v = json.loads(vecchio) if vecchio else {}
                print('%s non e\' piu\' quello che danno i dati: cambia %s (rifarlo con genera_strade.py)' % (nome, ', '.join(
                    k for k in dati[nome] if json.loads(json.dumps(dati[nome][k])) != v.get(k))))
                diversi += 1
            continue
        with open(uscita + '.nuovo', 'w', encoding='utf-8') as f:
            f.write(nuovo)
        os.replace(uscita + '.nuovo', uscita)
        print('scritto %s: %d KB' % (os.path.relpath(uscita, g.ROOT), len(nuovo.encode()) // 1024))
    if '--controlla' in a:
        guai = controlla_guida(genera.gioco, {s['id'] for s in p['stanze']}, d)
        print(*guai, sep='\n', end='\n' if guai else '')
        diversi += len(guai)
    if not diversi:
        print(('strade.json, porte.json e guida.json a posto: ' if '--controlla' in a else '') + conto)
    return 1 if diversi else 0


if __name__ == '__main__':
    sys.exit(main())
