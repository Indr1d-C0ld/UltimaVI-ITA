"""Copie di prova del gioco per lo slot «Salvataggio Originale» di ScummVM (F6.0b, D48a).

uso: prepara.py SCRATCH        crea in SCRATCH/gioco_<variante> una copia di build/ul6 con il SAVEGAME
                                della variante, e SCRATCH/attese.json: che cosa legge del SAVEGAME il
                                lettore dei salvataggi originali (mappa/salvataggi.py, riassunto()) piu' la
                                lingua gargoyle, le posizioni, i flag e gli inventari della compagnia letti qui

Varianti (tutte dal salvataggio del pacchetto, ul6/SAVEGAME, identico a build/ul6/SAVEGAME):
  pacchetto   com'e'
  ritocco     compagnia spostata di DX,DY dentro lo stesso blocco (OBJBLKCC, con gli inventari: valido
              anche per l'originale), ore 15:37 del 9 luglio, karma 42, lingua gargoyle a 1 in 0x1c4f (DOS)
              e 0 in 0x1c5f (Nuvie), runa dell'Onore (247) nell'inventario dell'Avatar, runa della
              Compassione (243) nella borsa di Dupre, Beh Lem (164) accanto all'Avatar, fermo (0x90)
  ritocco0    come ritocco, ma la lingua gargoyle a 0 in 0x1c4f e a 1 in 0x1c5f: con l'originale non la sa
  minuscole   come ritocco, con cartella e file in minuscolo (savegame/objblkaa)
  manca_aa, manca_ei, manca_objlist      ritocco senza OBJBLKAA, OBJBLKEI, OBJLIST
  corto_objlist   ritocco con OBJLIST di 0x1c00 byte; troppi_cc: OBJBLKCC che conta 2000 oggetti
Il formato dei blocchi e il modo di inserire un oggetto vengono da prove/missioni/scenario.py."""
import json, os, shutil, struct, sys

sys.path.insert(0, '/data/claude/ultima6/mappa')
import salvataggi  # noqa: E402

GIOCO = '/data/claude/ultima6/build/ul6'
PACCHETTO = '/data/claude/ultima6/ul6/SAVEGAME'
DX, DY = -1, 2
BEH_LEM = 164
COMPAGNIA = (1, 2, 3, 4)
GARG_DOS, GARG_NUVIE = 0x1c4f, 0x1c5f


class Blocco:
    """Un OBJBLK: 2 byte di numero, 8 byte per oggetto (stato, x/y/z, oggetto/fotogramma, quantita', qualita')."""
    def __init__(self, dati):
        n = struct.unpack_from('<H', dati, 0)[0]
        self.r = [bytearray(dati[2 + 8 * i:10 + 8 * i]) for i in range(n)]
        self.coda = dati[2 + 8 * n:]

    @staticmethod
    def dove(r):
        return r[0] & 0x18          # 0 mappa, 0x08 contenitore, 0x10 inventario, 0x18 impugnato

    @staticmethod
    def x(r):
        return r[1] | ((r[2] & 3) << 8)

    @staticmethod
    def obj(r):
        return r[4] | ((r[5] & 3) << 8)

    @staticmethod
    def padre(r):
        return r[1] | ((r[2] & 3) << 8) | ((r[2] >> 2) << 10)

    @staticmethod
    def metti_padre(r, p):
        r[1] = p & 0xff
        r[2] = ((p >> 8) & 3) | (((p >> 10) & 0x3f) << 2)

    def inserisci(self, i, r):
        for q in self.r:
            if self.dove(q) == 0x08 and self.padre(q) >= i:
                self.metti_padre(q, self.padre(q) + 1)
        self.r.insert(i, r)

    def nuovo(self, modello, obj):
        r = bytearray(modello)
        r[4] = obj & 0xff
        r[5] = (obj >> 8) & 3
        r[6] = r[7] = 0
        return r

    def inv(self, obj, attore):
        """obj nell'inventario dell'attore, dopo il suo ultimo oggetto (e il contenuto di quello)."""
        ultimo = max(i for i, r in enumerate(self.r) if self.dove(r) in (0x10, 0x18) and self.x(r) == attore)
        j = ultimo + 1
        while j < len(self.r) and self.dove(self.r[j]) == 0x08:
            j += 1
        r = self.nuovo(self.r[ultimo], obj)
        r[0] = 0x10
        self.inserisci(j, r)

    def borsa(self, obj, attore, contenitore=188):
        bi = next(i for i, r in enumerate(self.r)
                  if self.dove(r) == 0x10 and self.x(r) == attore and self.obj(r) == contenitore)
        modello = next(r for r in self.r if self.dove(r) == 0x08 and self.padre(r) == bi)
        j = bi + 1
        while j < len(self.r) and self.dove(self.r[j]) == 0x08 and self.padre(self.r[j]) == bi:
            j += 1
        self.inserisci(j, self.nuovo(modello, obj))

    def dati(self):
        return struct.pack('<H', len(self.r)) + b''.join(bytes(r) for r in self.r) + self.coda


def metti_pos(ol, a, x, y, z):
    ol[0x100 + 3 * a:0x103 + 3 * a] = bytes([x & 0xff, ((x >> 8) & 3) | ((y << 2) & 0xfc), ((y >> 6) & 0xf) | (z << 4)])


def ritocco(sg, gargoyle_dos=1, gargoyle_nuvie=0):
    p = os.path.join(sg, 'OBJLIST')
    ol = bytearray(open(p, 'rb').read())
    for a in COMPAGNIA:
        x, y, z = salvataggi.posizione(ol[0x100 + 3 * a:0x103 + 3 * a])
        assert x // 128 == (x + DX) // 128 and y // 128 == (y + DY) // 128, 'fuori dal blocco'
        metti_pos(ol, a, x + DX, y + DY, z)
    ax, ay, az = salvataggi.posizione(ol[0x100 + 3:0x106])
    metti_pos(ol, BEH_LEM, ax, ay - 1, az)        # un passo a nord dell'Avatar
    ol[0x11f1 + BEH_LEM] = 0x90
    ol[0x1bf3], ol[0x1bf4], ol[0x1bf5] = 37, 15, 9   # minuto, ora, giorno
    ol[0x1bf9] = 42
    ol[GARG_DOS] = gargoyle_dos
    ol[GARG_NUVIE] = gargoyle_nuvie
    open(p, 'wb').write(ol)
    b = os.path.join(sg, 'OBJBLKCC')
    cc = Blocco(open(b, 'rb').read())
    cc.inv(247, 1)
    cc.borsa(243, 2)
    open(b, 'wb').write(cc.dati())


def inventari(sg):
    """{attore: [[oggetto, quantita', dentro, impugnato]]} della compagnia, da tutti i blocchi (quantita' a 16 bit,
    (qualita' << 8) + quantita'; dentro: l'oggetto che lo contiene, o 0; impugnato: 1 se e' nelle mani o addosso)."""
    ol = open(os.path.join(sg, 'OBJLIST'), 'rb').read()
    membri = set(ol[0xfe0:0xfe0 + ol[0xff0]])
    out = {}
    for nome in sorted(salvataggi.BLOCCHI):
        d = open(os.path.join(sg, nome), 'rb').read()
        b = Blocco(d)
        radice = []
        for r in b.r:
            dv = b.dove(r)
            if dv in (0x10, 0x18):
                chi, dentro = b.x(r), 0
            elif dv == 0x08 and b.padre(r) < len(radice):
                chi, dentro = radice[b.padre(r)][0], b.obj(b.r[b.padre(r)])
            else:
                chi, dentro = None, 0
            radice.append((chi, dentro))
            if chi in membri:
                out.setdefault(chi, []).append([b.obj(r), r[6] | (r[7] << 8), dentro, 1 if dv == 0x18 else 0])
    return out


def attese(sg):
    ol = open(os.path.join(sg, 'OBJLIST'), 'rb').read()
    r = salvataggi.riassunto(ol)
    r['gargoyle_dos'] = ol[GARG_DOS]
    r['gargoyle_nuvie'] = ol[GARG_NUVIE]
    r['beh_lem'] = salvataggi.posizione(ol[0x100 + 3 * BEH_LEM:0x103 + 3 * BEH_LEM])
    r['posizioni'] = {a: salvataggi.posizione(ol[0x100 + 3 * a:0x103 + 3 * a]) for a in COMPAGNIA}
    r['flag'] = ol[0x17f1:0x17f1 + 256].hex()
    r['inventari'] = inventari(sg)
    return r


def main():
    scratch = sys.argv[1]
    varianti = ['pacchetto', 'ritocco', 'ritocco0', 'minuscole', 'manca_aa', 'manca_ei', 'manca_objlist',
                'corto_objlist', 'troppi_cc']
    tutte = {}
    for v in varianti:
        g = os.path.join(scratch, 'gioco_' + v)
        if os.path.exists(g):
            shutil.rmtree(g)
        shutil.copytree(GIOCO, g)
        sg = os.path.join(g, 'SAVEGAME')
        shutil.rmtree(sg)
        shutil.copytree(PACCHETTO, sg)
        for f in os.listdir(sg):
            os.chmod(os.path.join(sg, f), 0o640)
        if v != 'pacchetto':
            ritocco(sg, *((0, 1) if v == 'ritocco0' else (1, 0)))
        if v in ('pacchetto', 'ritocco', 'ritocco0'):
            tutte[v] = attese(sg)
        if v == 'minuscole':
            for f in os.listdir(sg):
                os.rename(os.path.join(sg, f), os.path.join(sg, f.lower()))
            os.rename(sg, os.path.join(g, 'savegame'))
        elif v.startswith('manca_'):
            os.remove(os.path.join(sg, {'manca_aa': 'OBJBLKAA', 'manca_ei': 'OBJBLKEI', 'manca_objlist': 'OBJLIST'}[v]))
        elif v == 'corto_objlist':
            p = os.path.join(sg, 'OBJLIST')
            open(p, 'r+b').truncate(0x1c00)
        elif v == 'troppi_cc':
            p = os.path.join(sg, 'OBJBLKCC')
            d = bytearray(open(p, 'rb').read())
            d[0:2] = struct.pack('<H', 2000)
            open(p, 'wb').write(d)
        print('pronta', g)
    json.dump(tutte, open(os.path.join(scratch, 'attese.json'), 'w'), indent=1)
    print('attese', os.path.join(scratch, 'attese.json'))


if __name__ == '__main__':
    main()
