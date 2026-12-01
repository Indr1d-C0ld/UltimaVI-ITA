#!/usr/bin/env python3
"""Lettura in sola lettura di COPIE dei salvataggi originali: anatomia e differenze (F7, ricerca «stato»)."""
import sys, os, collections, struct
sys.path.insert(0, '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/banco')
import banco
from banco import Salvataggio, NOMI_FILE, MAPPA, CONTENUTO, INVENTARIO, PRONTO

S = os.path.dirname(os.path.abspath(__file__))
UNICI = {59: 'Codex', 60: 'Libro delle Profezie', 62: 'Cubo del Vortice', 87: 'Sfera delle Lune',
         97: 'vocabolario gargoyle', 76: 'amuleto di sottomissione', 149: 'atto della nave', 270: 'progetti mongolfiera',
         394: 'lente britannica', 395: 'lente gargoyle rotta', 396: 'lente gargoyle', 412: 'nave', 420: 'mongolfiera', 51: 'campo di forza',
         73: 'pietra lunare', 335: 'uovo'}
for r in range(242, 250): UNICI[r] = 'runa %d' % r
for p in range(400, 408): UNICI[p] = 'pezzo di mappa %d' % p

def carica(c):
    s = Salvataggio(c)
    ogg = []
    for b in s.tutti_i_blocchi():
        def giu(nd, prof, radice):
            ogg.append((b.nome, nd, prof, radice))
            for f in nd.figli:
                giu(f, prof + 1, radice)
        for r in b.radici:
            giu(r, 0, r)
    return s, ogg

def anatomia(nome, c):
    s, ogg = carica(c)
    elenco = s.elenco() if hasattr(s, 'elenco') else []
    loc = collections.Counter()
    inv_attori = collections.Counter()
    for bn, nd, prof, radice in ogg:
        l = radice.loc
        if prof:
            loc['dentro un contenitore'] += 1
        elif l == MAPPA:
            loc['sulla mappa'] += 1
        else:
            loc['inventario o indossato'] += 1
        if radice.loc in (INVENTARIO, PRONTO):
            inv_attori[radice.x] += 1
    uova = sum(1 for _, nd, _, _ in ogg if nd.obj == 335)
    print('==', nome, ': oggetti', len(ogg), dict(loc), 'uova', uova)
    print('   attori con inventario', len(inv_attori), '; oggetti negli inventari della compagnia',
          sum(v for a, v in inv_attori.items() if a in elenco), 'elenco', elenco)
    flag = s.ol[0x17f1:0x17f1 + 256]
    print('   byte di flag non nulli', sum(1 for x in flag if x), '; bit accesi', sum(bin(x).count('1') for x in flag))
    for o, n in sorted(UNICI.items()):
        dove = [(bn, nd.x, nd.y, nd.z, nd.loc, prof, nd.qualita) for bn, nd, prof, r in ogg if nd.obj == o]
        if o in (335, 51, 73):
            print('   %-28s %d copie' % (n, len(dove)))
        elif dove:
            print('   %-28s %s' % (n, dove[:3]))
    return s, ogg

def chiavi(ogg):
    """multiinsieme degli oggetti per (obj, fotogramma, qualita, quantita, posizione o portatore)"""
    c = collections.Counter()
    for bn, nd, prof, r in ogg:
        if prof == 0 and nd.loc == MAPPA:
            dove = ('mappa', nd.x, nd.y, nd.z)
        elif prof == 0:
            dove = ('attore', nd.x)
        else:
            dove = ('in', r.obj, r.x if r.loc != MAPPA else (r.x, r.y, r.z))
        c[(nd.obj, nd.fotogramma, nd.qualita, nd.quantita, nd.r[0] & 0xe7) + dove] += 1
    return c

REGIONI = [(0x000, 0x100, 'bit degli oggetti degli attori'), (0x100, 0x400, 'posizioni'), (0x400, 0x600, 'oggetto e fotogramma'),
           (0x600, 0x800, '0x600-0x7ff'), (0x800, 0x900, 'stato'), (0x900, 0xa00, 'forza'), (0xa00, 0xb00, 'destrezza'),
           (0xb00, 0xc00, 'intelligenza'), (0xc00, 0xe00, 'esperienza'), (0xe00, 0xf00, 'PF'), (0xf00, 0xfe0, 'nomi della compagnia'),
           (0xfe0, 0xff1, 'elenco e numero'), (0xff1, 0x10f1, 'livello'), (0x10f1, 0x11f1, '0x10f1'), (0x11f1, 0x12f1, 'lavoro'),
           (0x12f1, 0x13f1, 'modo di combattimento'), (0x13f1, 0x14f1, 'PM'), (0x14f1, 0x15f1, 'mosse'), (0x15f1, 0x17f1, 'oggetto di base'),
           (0x17f1, 0x18f1, 'flag di dialogo'), (0x18f1, 0x19f1, '0x18f1'), (0x19f1, 0x1af1, 'movimento'), (0x1af1, 0x1bf1, '0x1af1'),
           (0x1bf1, 0x1c73, 'coda (missione, ora, karma, vento, timer, alcol, pietre lunari, lingua, modi, ritratto)')]

def diff(a, b, na, nb):
    sa, oa = carica(a)
    sb, ob = carica(b)
    print('== differenze', na, '->', nb)
    for i, j, n in REGIONI:
        d = [k for k in range(i, j) if k < len(sa.ol) and sa.ol[k] != sb.ol[k]]
        if d:
            att = sorted({(k - i) // max(1, {0x100: 3, 0x400: 2, 0xc00: 2, 0x15f1: 2}.get(i, 1)) for k in d}) if i < 0x1bf1 else [hex(k) for k in d]
            print('   %-40s %3d byte; %s' % (n, len(d), att[:40]))
    ka, kb = chiavi(oa), chiavi(ob)
    tolti = ka - kb
    messi = kb - ka
    print('   oggetti: prima %d, dopo %d; voci sparite %d, voci nuove %d' % (len(oa), len(ob), sum(tolti.values()), sum(messi.values())))
    cat = collections.Counter()
    for k, v in list(tolti.items()):
        cat[('tolto', k[5])] += v
    for k, v in list(messi.items()):
        cat[('messo', k[5])] += v
    print('   per collocazione', dict(cat))
    blocchi = [n for n in NOMI_FILE if open(os.path.join(a, n), 'rb').read() != open(os.path.join(b, n), 'rb').read()]
    print('   blocchi cambiati', blocchi)
    return tolti, messi

if __name__ == '__main__':
    P = os.path.join(S, 'pacchetto_SAVEGAME')
    anatomia('pacchetto', P)
    for d in ['01-castello', '04-castello-fine-puntata-1']:
        anatomia(d, os.path.join(S, d, 'SAVEGAME'))
    t, m = diff(P, os.path.join(S, '01-castello/SAVEGAME'), 'pacchetto', '01')
    t, m = diff(os.path.join(S, '01-castello/SAVEGAME'), os.path.join(S, '04-castello-fine-puntata-1/SAVEGAME'), '01', '04')
    print('   esempi tolti', list(t.items())[:12])
    print('   esempi messi', list(m.items())[:12])
