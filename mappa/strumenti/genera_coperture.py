#!/usr/bin/env python3
"""Le coperture della Mappa (onda 4): che cosa si vede dove c'era un oggetto che la compagnia ha raccolto.

  genera_coperture.py              scrive web/dati/coperture.json e web/assets/u6/coperture.png
  genera_coperture.py --controlla  rifa' tutto in memoria e lo confronta con i file scritti (esce con 1 se non torna)

Le tessere della Mappa (web/tessere/) hanno gli oggetti gia' dipinti nel posto d'inizio partita. Per toglierne uno senza
inventare niente, ogni casella si ricompone dai file del gioco come la disegna il motore (MapWindow::drawObjs: la carta, gli
oggetti «sotto a tutto», gli altri, le tessere che stanno sopra a chi cammina; caselle dal basso in alto e da destra a
sinistra) e si confronta con la tessera pubblicata allo zoom 6, dove una casella e' 16 pixel. Se la figura dell'oggetto e'
proprio quella e il resto della casella torna, la stessa composizione senza l'oggetto dice che cosa c'e' sotto. Se non
torna (una persona dipinta sopra, una tessera animata) quell'oggetto non si copre: resta disegnato.

La toppa e' la casella intera: i pixel della tessera pubblicata, cambiati solo dove c'era la sagoma tolta (con la casella
intera, rimpicciolendo la carta non resta un alone dell'oggetto). I colori sono quelli delle
tessere pubblicate, che hanno una tavolozza un po' ridotta: si imparano dalle caselle dove la stessa tessera si vede.

coperture.json: {"foglio": [colonne, righe], "livelli": [per ogni livello, [x, y, [i, ...], [t, ...]]]}: i sono gli oggetti
raccoglibili che si vedono in quella casella, col loro posto in oggetti_N.json; t le toppe nel foglio, una per ogni insieme
di oggetti tolti: t[m - 1] per la maschera m (il bit k e' l'oggetto i[k]).
"""
import collections
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import genera_dati as g      # noqa: E402
import genera_strade as gs   # noqa: E402
import u6lzw                 # noqa: E402

WEB = os.path.join(os.path.dirname(HERE), 'web')
JSON = os.path.join(WEB, 'dati', 'coperture.json')
PNG = os.path.join(WEB, 'assets', 'u6', 'coperture.png')
COLONNE = 32
TRASPARENTE, TILE_TRANS, TILE_PBLCK = 0xff, 5, 10
SEMPRE = (209, 210, 211)     # can_get_obj_override() di actor.lua: carne e animali morti
SCARTO = 26                  # un colore pubblicato e' quello di un indice se se ne scosta al piu' di tanto, per canale,
COMUNE = 0.04                # o se gli tocca almeno in questa parte dei casi (la tavolozza delle tessere e' ridotta)
CONCORDI = 3                 # o se nello stesso pixel della stessa tessera lo hanno almeno tante caselle, e piu' di ogni altro
FIGURA, RESTO = 0.9, 0.97    # quanta parte della sagoma, e del resto della casella, deve tornare


POSTI = np.arange(256).reshape(16, 16)


def codice(rgb):
    rgb = rgb.astype(np.int64)
    return rgb[..., 0] << 16 | rgb[..., 1] << 8 | rgb[..., 2]


def piu_comuni(chiavi, colori, quante, minimo):
    """(per ogni chiave il colore piu' frequente, -1 se le occorrenze sono meno di minimo; le coppie chiave-colore che non sono
    un caso: almeno COMUNE delle occorrenze della chiave)."""
    coppie, n = np.unique(chiavi.astype(np.int64) << 24 | colori, return_counts=True)
    chiave = coppie >> 24
    tutte = np.bincount(chiave, weights=n, minlength=quante)
    primo = np.full(quante, -1, np.int64)
    for i in np.argsort(n, kind='stable'):                  # le piu' frequenti per ultime
        if n[i] >= minimo:
            primo[chiave[i]] = coppie[i] & 0xffffff
    return primo, coppie[n >= COMUNE * tutte[chiave]]


def tessere_gioco():
    """I pixel delle 2048 tessere e la loro maschera (tile_manager.cpp, come estrai_grafica.tessere())."""
    dati = bytearray(u6lzw.decompress(g.rd('MAPTILES.VGA'))) + g.rd('OBJTILES.VGA')
    maschere, indice = u6lzw.decompress(g.rd('MASKTYPE.VGA')), g.rd('TILEINDX.VGA')
    pixel, pieni = np.zeros((2048, 16, 16), np.uint8), np.ones((2048, 16, 16), bool)
    for i in range(2048):
        off = struct.unpack_from('<H', indice, 2 * i)[0] * 16
        pix = bytes(dati[off:off + 256])
        if maschere[i] == TILE_PBLCK:
            v, p, pos = bytearray([TRASPARENTE] * 256), off + 1, 0
            while dati[p + 2]:
                disp, n = dati[p] + (dati[p + 1] << 8), dati[p + 2]
                pos += disp % 160 + (160 if disp >= 1760 else 0)
                v[pos:pos + n] = dati[p + 3:p + 3 + n]
                pos += n
                p += 3 + n
            pix = bytes(v[:256])
        pixel[i] = np.frombuffer(pix, np.uint8).reshape(16, 16)
        if maschere[i] in (TILE_TRANS, TILE_PBLCK):
            pieni[i] = pixel[i] != TRASPARENTE
    for i, primo in g.animazioni().items():                 # l'acqua, la lava, i fuochi: nella carta c'e' il primo fotogramma
        pixel[i], pieni[i] = pixel[primo], pieni[primo]
    return pixel, pieni


class Carta:
    """Le caselle ricomposte dai file del gioco e quelle pubblicate."""

    def __init__(self):
        self.gi = gi = gs.Gioco()
        self.pixel, self.pieni = tessere_gioco()
        p = g.rd('U6PAL')
        self.pal = np.array([[p[i * 3 + k] * 4 + p[i * 3 + k] // 16 for k in range(3)] for i in range(256)], np.int16)
        self.sopra = [bool(gi.f2[t] & 0x10) for t in range(2048)]
        self.per = collections.defaultdict(list)            # casella -> i suoi oggetti, nell'ordine in cui si disegnano
        for n, o in enumerate(gi.oggetti):
            self.per[o['x'], o['y'], o['z']].insert(0, n)   # l'ultimo del file sta sotto
        self._file, self._strati = {}, {}

    def pezzi(self, o):
        """[(x, y, tessera)] come le disegna MapWindow::drawTile: in una figura 2x2 quella in alto e' due numeri indietro."""
        gi, t, x, y = self.gi, self.gi.tessera(o), o['x'], o['y']
        larga, alta = gi.f2[t] & 0x80, gi.f2[t] & 0x40
        v = [(x, y, t)]
        if larga:
            v.append((x - 1, y, t - 1))
        if alta:
            v.append((x, y - 1, t - (2 if larga else 1)))
        if larga and alta:
            v.append((x - 1, y - 1, t - 3))
        return v

    def raccoglibile(self, o):
        """ObjManager::can_get_obj(): il peso, e niente tessere che stanno sopra a chi cammina."""
        if o['obj'] in SEMPRE:
            return True
        return self.gi.pesi[o['obj']] not in (0, 255) and not any(self.sopra[t] for _, _, t in self.pezzi(o))

    def strati(self, x, y, z):
        """[(numero dell'oggetto, tessera)] di cio' che si disegna in una casella, dal basso in alto."""
        k = (x, y, z)
        if k not in self._strati:
            basse, medie, alte = [], [], []
            for b in (y + 1, y):
                for a in (x + 1, x):
                    for n in self.per.get((a, b, z), ()):
                        o = self.gi.oggetti[n]
                        forza = self.gi.f3[self.gi.tessera(o)] & 4
                        for px, py, t in self.pezzi(o):
                            if (px, py) == (x, y):
                                (alte if self.sopra[t] else basse if forza else medie).append((n, t))
            self._strati[k] = basse + medie + alte
        return self._strati[k]

    def componi(self, x, y, z, senza=()):
        """(i 16x16 indici di colore, di quale oggetto e' ogni pixel: -1 la carta, di quale tessera)."""
        base = self.gi.carta[z][y * gs.LATI[z] + x]
        q = self.pixel[base].copy()
        chi, quale = np.full((16, 16), -1, np.int32), np.full((16, 16), base, np.int32)
        for n, t in self.strati(x, y, z):
            if n not in senza:
                m = self.pieni[t]
                q[m], chi[m], quale[m] = self.pixel[t][m], n, t
        return q, chi, quale

    def pubblicata(self, x, y, z):
        k = (z, x // 16, y // 16)
        if k not in self._file:
            self._file[k] = np.asarray(Image.open(os.path.join(WEB, 'tessere', str(z), '6', str(k[1]), '%d.png' % k[2])).convert('RGB')).astype(np.int16)
        r, c = y % 16 * 16, x % 16 * 16
        return self._file[k][r:r + 16, c:c + 16]


def genera():
    """(coperture, foglio PNG, conti)"""
    c = Carta()
    prese = [n for n, o in enumerate(c.gi.oggetti) if c.raccoglibile(o)]
    quali = collections.defaultdict(list)                   # casella -> i raccoglibili che si vedono li'
    for n in prese:
        for x, y, _ in c.pezzi(c.gi.oggetti[n]):
            z = c.gi.oggetti[n]['z']
            if 0 <= x < gs.LATI[z] and 0 <= y < gs.LATI[z]:
                quali[x, y, z].append(n)

    # i colori delle tessere pubblicate, imparati nelle caselle vicine: per ogni pixel di ogni tessera, e per ogni indice
    viste = sorted({(a, b, z) for x, y, z in quali
                    for b in range(max(0, y - 1), min(gs.LATI[z], y + 2)) for a in range(max(0, x - 1), min(gs.LATI[z], x + 2))})
    pixel_di, indici, colori = [], [], []
    for x, y, z in viste:
        q, _, quale = c.componi(x, y, z)
        pixel_di.append((quale * 256 + POSTI).ravel())
        indici.append(q.ravel())
        colori.append(codice(c.pubblicata(x, y, z)).ravel())
    pixel_di, indici, colori = (np.concatenate(v) for v in (pixel_di, indici, colori))
    del_pixel, _ = piu_comuni(pixel_di, colori, 2048 * 256, CONCORDI)
    dell_indice, comuni = piu_comuni(indici, colori, 256, 1)
    codici_pal = codice(c.pal)
    dell_indice = np.where(dell_indice < 0, codici_pal, dell_indice)

    def uguali(q, quale, pub):
        """Quali pixel della tessera pubblicata sono quelli della composizione."""
        cod = codice(pub)
        return (np.abs(c.pal[q] - pub).max(axis=2) <= SCARTO) | (cod == del_pixel[quale * 256 + POSTI]) | \
            np.isin(q.astype(np.int64) << 24 | cod, comuni)

    # un oggetto si copre solo se torna in tutte le caselle in cui si vede
    male = {}
    for (x, y, z), gruppo in quali.items():
        q, chi, quale = c.componi(x, y, z)
        bene = uguali(q, quale, c.pubblicata(x, y, z))
        resto = ~np.isin(chi, gruppo)
        torna = not resto.any() or bene[resto].mean() >= RESTO
        for n in gruppo:
            suoi = chi == n
            if not torna or suoi.any() and bene[suoi].mean() < FIGURA:
                male[n] = (x, y, z)

    posto = {}                                              # numero dell'oggetto -> il suo posto in oggetti_N.json
    for z in range(6):
        code = collections.defaultdict(list)
        with open(os.path.join(WEB, 'dati', 'oggetti_%d.json' % z), encoding='utf-8') as f:
            for i, o in enumerate(json.load(f)):
                code[o['x'], o['y'], o['o']].append(i)
        for n in prese:
            o = c.gi.oggetti[n]
            if o['z'] == z and n not in male:
                posto[n] = code[o['x'], o['y'], o['obj']].pop(0)

    toppe, livelli = {}, [[] for _ in range(6)]
    for x, y, z in sorted(quali, key=lambda k: (k[2], k[1], k[0])):
        gruppo = [n for n in quali[x, y, z] if n not in male]
        if not gruppo:
            continue
        intera, numeri = c.componi(x, y, z)[0], []
        for m in range(1, 1 << len(gruppo)):
            q, _, quale = c.componi(x, y, z, {n for k, n in enumerate(gruppo) if m >> k & 1})
            cod = del_pixel[quale * 256 + POSTI]
            cod = np.where(cod < 0, dell_indice[q], cod)
            t = c.pubblicata(x, y, z).astype(np.uint8)
            cambia = q != intera
            t[cambia] = np.stack([cod >> 16, cod >> 8 & 255, cod & 255], axis=2)[cambia]
            numeri.append(toppe.setdefault(t.tobytes(), len(toppe)))
        livelli[z].append([x, y, [posto[n] for n in gruppo], numeri])

    righe = (len(toppe) + COLONNE - 1) // COLONNE
    foglio = np.zeros((righe * 16, COLONNE * 16, 3), np.uint8)
    for t, i in toppe.items():
        r, k = divmod(i, COLONNE)
        foglio[r * 16:r * 16 + 16, k * 16:k * 16 + 16] = np.frombuffer(t, np.uint8).reshape(16, 16, 3)
    restano = [(c.gi.oggetti[n], male[n]) for n in sorted(male)]
    return {'foglio': [COLONNE, righe], 'livelli': livelli}, foglio, (len(prese), len(toppe), restano)


def main():
    if len(sys.argv) > 1 and sys.argv[1:] != ['--controlla']:
        sys.exit(__doc__)
    dati, foglio, (quanti, toppe, restano) = genera()
    testo = json.dumps(dati, separators=(',', ':')) + '\n'
    conto = '%d oggetti raccoglibili, %d coperti con %d toppe' % (quanti, quanti - len(restano), toppe)
    if sys.argv[1:]:
        try:
            with open(JSON, encoding='utf-8') as f:
                uguali = f.read() == testo and np.array_equal(np.asarray(Image.open(PNG).convert('RGB')), foglio)
        except OSError as e:
            sys.exit('genera_coperture.py: %s' % e)
        if not uguali:
            sys.exit('genera_coperture.py: coperture.json o coperture.png non sono quelli di oggi: rilanciate genera_coperture.py')
        print('coperture a posto: ' + conto)
        return
    with open(JSON, 'w', encoding='utf-8') as f:
        f.write(testo)
    b = io.BytesIO()
    Image.fromarray(foglio).save(b, 'PNG', optimize=True)
    with open(PNG, 'wb') as f:
        f.write(b.getvalue())
    print('%s; coperture.json %d KB, coperture.png %d KB' % (conto, len(testo) // 1024, len(b.getvalue()) // 1024))
    for o, dove in restano:
        print('  resta disegnato: oggetto %d in %d, %d (livello %d)' % (o['obj'], *dove))


if __name__ == '__main__':
    main()
