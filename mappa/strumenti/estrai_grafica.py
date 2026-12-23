#!/usr/bin/env python3
"""Grafica originale di Ultima VI per il sito, dai file del gioco (sola lettura su ul6/ e build/ul6/).

  PAPER.BMP                    -> web/assets/u6/carta.png      schermo di gioco: cornice di fiamme e pergamena
  NEWMAGIC.BMP                 -> web/assets/u6/newmagic.png   il fondo del libro degli incantesimi (144x82)
  WORLDMAP.BMP                 -> web/assets/u6/mondo.png      Britannia in 128x128, un pixel per chunk di 8x8 caselle
  MAPTILES/OBJTILES/TILEINDX   -> web/assets/u6/tessere.png    le 2048 tessere 16x16 (64 per riga), trasparenza vera
  PORTRAIT.A/B/Z               -> web/assets/u6/ritratti/NNN.png   ritratti 56x64 (NNN = numero dell'attore)
  TITLES.SHP, MAINMENU.SHP, INTRO*.SHP, MONTAGE.SHP, GYPSY.SHP, END.SHP, BLOCKS.SHP, VELLUM1.SHP, WOODS.SHP
                               -> web/assets/u6/forme/NOME-II.png  illustrazioni, cartigli, vellum e pulsanti, con U6PAL
                               -> web/assets/u6/scene/NOME-II.png  le stesse con la tavolozza della loro scena, per
                                  le librerie in cui cambia almeno un colore: sono queste le illustrazioni da usare
  le stesse forme di build/ul6, dove la traduzione le ha cambiate (MAINMENU.SHP, pulsanti di VELLUM1.SHP)
                               -> web/assets/u6/forme/NOME-it-II.png  solo le voci diverse dall'originale (e scene/)
  U6MCGA.PTR                   -> web/assets/u6/puntatori/NN.png e NN-2x.png, puntatori.json (punti caldi)

Pezzi pronti per il foglio di stile (a 1x; il disegno e' spiegato sopra le funzioni):
  cornice.png, rotolo.png, cartiglio.png, vellum.png, cornici.json   cornici per border-image (repeat); nel JSON
                               fette, misure e parita' richiesta, la regola CSS della cornice e quella del fondo, le
                               prove su tutte le fasi del repeat e da dove viene ogni lato
  icone.png, icone.json        le sole tessere usate come icone, per le pagine senza mappa, le figure della pagina
                               Personaggi (album.json) e quelle del bestiario degli Annali (bestiario.json); le
                               posizioni delle tessere fisse non cambiano quando il catalogo, l'album o il bestiario
                               ne aggiungono. Le tessere dell'interfaccia (384-415) vi hanno la pergamena di fondo
                               trasparente
  tavolozza.json               i 256 colori e i ruoli, con il riscontro dei colori e dei contrasti di PROGETTO_F5.md 5.3
Due esecuzioni danno file identici byte per byte; le immagini che c'erano prima di F5 (carta, tessere, ritratti,
forme di ul6/) non cambiano.

Tutto con la tavolozza U6PAL, i colori dello schermo di gioco e del sito, tranne scene/: nelle scene (introduzione,
creazione del personaggio, finale) il motore carica un'altra tavolozza, e con U6PAL molte illustrazioni escono coi
colori sbagliati (il lago di gypsy-199 marrone, il cielo di intro_2-01 rosso-oro invece che blu-viola). forme/ resta
com'era, per non cambiare le immagini di prima. Le immagini restano pixel: il sito le ingrandisce con
image-rendering: pixelated.
Uso: estrai_grafica.py [cartella di uscita]   (di serie web/assets/u6; un'altra cartella serve per i confronti)
"""
import bisect
import collections
import itertools
import json
import os
import re
import struct
import sys

from PIL import Image

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', '..', 'tools'))
import u6lib    # noqa: E402
import u6lzw    # noqa: E402
import u6shp    # noqa: E402

GIOCO = os.path.join(QUI, '..', '..', 'ul6')
BUILD = os.path.join(QUI, '..', '..', 'build', 'ul6')
DATI = os.path.join(QUI, '..', 'web', 'dati')
USCITA = os.path.join(QUI, '..', 'web', 'assets', 'u6')
TRASPARENTE = 0xff
TILE_PLAIN, TILE_TRANS, TILE_PBLCK = 0x0, 0x5, 0xA
FORME = ('TITLES.SHP', 'MAINMENU.SHP', 'INTRO.SHP', 'INTRO_1.SHP', 'INTRO_2.SHP', 'INTRO_3.SHP',
         'MONTAGE.SHP', 'GYPSY.SHP', 'END.SHP', 'BLOCKS.SHP', 'VELLUM1.SHP', 'WOODS.SHP')


def rd(nome, cartella=GIOCO):
    return open(os.path.join(cartella, nome), 'rb').read()


def tavolozza():
    d = rd('U6PAL')
    return [(d[i * 3] * 4 + d[i * 3] // 16, d[i * 3 + 1] * 4 + d[i * 3 + 1] // 16, d[i * 3 + 2] * 4 + d[i * 3 + 2] // 16)
            for i in range(256)]


def tavolozza_scena(k):
    """La tavolozza k delle scene, come ScriptCutscene::load_palette (script/script_cutscene.cpp): k = 'ENDPAL.LBM'
    e' un file Deluxe Paint con 256 colori a 8 bit a 0x30; un numero e' la tavolozza k di PALETTES.INT, 0x240 byte
    con tre valori da 6 bit impacchettati per colore, convertiti come U6PAL."""
    if k == 'ENDPAL.LBM':
        d = rd(k)[0x30:0x330]
        return [tuple(d[i * 3:i * 3 + 3]) for i in range(256)]
    d = rd('PALETTES.INT')[k * 0x240:(k + 1) * 0x240] + b'\0'

    def v(i):
        bit = i * 6
        v6 = ((d[bit // 8] | d[bit // 8 + 1] << 8) >> (bit % 8)) & 0x3f
        return v6 * 4 + v6 // 16

    return [(v(i * 3), v(i * 3 + 1), v(i * 3 + 2)) for i in range(256)]


def immagine(larghezza, altezza, pixel, pal, trasparente=None):
    img = Image.new('RGBA', (larghezza, altezza))
    img.putdata([(0, 0, 0, 0) if p == trasparente else pal[p] + (255,) for p in pixel[:larghezza * altezza]])
    return img


def salva_json(nome, dati):
    with open(os.path.join(USCITA, nome), 'w', encoding='utf-8') as f:
        json.dump(dati, f, ensure_ascii=False, indent=1)
        f.write('\n')


def bmp(nome):
    """PAPER.BMP, NEWMAGIC.BMP, WORLDMAP.BMP: LZW, poi larghezza e altezza a 16 bit e un byte per pixel
    (files/u6_bmp.cpp:56-57). Nessun indice e' trasparente."""
    d = u6lzw.decompress(rd(nome))
    w, h = struct.unpack_from('<2H', d, 0)
    return w, h, d[4:4 + w * h]


def bitmap(pal, nome, uscita):
    w, h, pix = bmp(nome)
    immagine(w, h, pix, pal).save(os.path.join(USCITA, uscita), optimize=True)
    return w, h


def carta(pal):
    return bitmap(pal, 'PAPER.BMP', 'carta.png')


def tessere(pal):
    dati = bytearray(u6lzw.decompress(rd('MAPTILES.VGA'))) + rd('OBJTILES.VGA')
    maschere = u6lzw.decompress(rd('MASKTYPE.VGA'))
    indice = rd('TILEINDX.VGA')
    foglio = Image.new('RGBA', (64 * 16, 32 * 16), (0, 0, 0, 0))
    indici = []
    for i in range(2048):
        off = struct.unpack_from('<H', indice, 2 * i)[0] * 16
        if maschere[i] == TILE_PBLCK:
            # blocchi di pixel (tile_manager.cpp, decodePixelBlockTile): spostamenti su righe da 160
            pix, p, pos = bytearray([TRASPARENTE] * 256), off + 1, 0
            while True:
                disp = dati[p] + (dati[p + 1] << 8)
                n = dati[p + 2]
                if n == 0:
                    break
                pos += disp % 160 + (160 if disp >= 1760 else 0)
                pix[pos:pos + n] = dati[p + 3:p + 3 + n]
                pos += n
                p += 3 + n
            pix = bytes(pix[:256])
        else:
            pix = bytes(dati[off:off + 256])
        trasp = TRASPARENTE if maschere[i] in (TILE_TRANS, TILE_PBLCK) else None
        foglio.paste(immagine(16, 16, pix, pal, trasp), ((i % 64) * 16, (i // 64) * 16))
        indici.append((pix, trasp))
    foglio.save(os.path.join(USCITA, 'tessere.png'), optimize=True)
    return foglio, indici


def ritratti(pal):
    cartella = os.path.join(USCITA, 'ritratti')
    os.makedirs(cartella, exist_ok=True)
    n = 0
    for nome, primo in (('PORTRAIT.A', 1), ('PORTRAIT.B', 99)):
        for k, voce in enumerate(u6lib.read(rd(nome), 4)):
            if not voce:
                continue
            pix = u6lzw.decompress(voce)
            if len(pix) < 56 * 64:
                continue
            immagine(56, 64, pix, pal).save(os.path.join(cartella, '%03d.png' % (primo + k)), optimize=True)
            n += 1
    # PORTRAIT.Z: i ritratti tra cui si sceglie l'Avatar
    for k, voce in enumerate(u6lib.read(rd('PORTRAIT.Z'), 4)):
        if voce:
            pix = u6lzw.decompress(voce)
            if len(pix) >= 56 * 64:
                immagine(56, 64, pix, pal).save(os.path.join(cartella, 'avatar-%d.png' % k), optimize=True)
    return n


# La tavolozza con cui il gioco mostra ogni libreria (canvas_set_palette in scripts/u6/intro.lua e ending.lua di
# ScummVM): il menu, la creazione del personaggio e i riconoscimenti la 0 (intro.lua:2995, 3036, 3048), la sala della
# televisione la 1 (384; i due marchi d'apertura, INTRO_1 69-70, la 0 di riga 1063), il temporale la 2 (655), il
# cerchio di pietre la 3 (819), il bosco la 4 (1970), la zingara la 5 (2022; le ultime due, GYPSY 198-199, la 6 di
# riga 2146, che su quelle forme da' gli stessi colori), l'introduzione breve la 7 (2373), il finale ENDPAL.LBM
# (ending.lua:63). I cartigli di BLOCKS.SHP compaiono in quasi tutte: 0-2 hanno gli stessi colori con ogni tavolozza,
# il 3 (quello col fuori in 1f) si vede solo con la zingara. Si ignorano i colori che le scene cambiano mentre girano
# (lampi, fuoco, il menu che si illumina).
SCENE = {'TITLES.SHP': 0, 'MAINMENU.SHP': 0, 'MONTAGE.SHP': 0, 'VELLUM1.SHP': 0, 'INTRO_1.SHP': 1, 'INTRO_2.SHP': 2,
         'INTRO_3.SHP': 3, 'WOODS.SHP': 4, 'GYPSY.SHP': 5, 'BLOCKS.SHP': 5, 'INTRO.SHP': 7, 'END.SHP': 'ENDPAL.LBM'}
SCENE_VOCI = {('INTRO_1.SHP', 69): 0, ('INTRO_1.SHP', 70): 0, ('GYPSY.SHP', 198): 6, ('GYPSY.SHP', 199): 6}
_tavolozze = {}


def pal_scena(nome, k):
    t = SCENE_VOCI.get((nome, k), SCENE[nome])
    if t not in _tavolozze:
        _tavolozze[t] = tavolozza_scena(t)
    return _tavolozze[t]


def salva_forme(pal, nome, voci, prefisso, di_scena):
    """voci: [(k, w, h, pixel)]. In forme/ con U6PAL; in scene/ con la tavolozza della scena, se di_scena."""
    base = nome.split('.')[0].lower() + prefisso
    fatti = []
    for k, w, h, pix in voci:
        file = '%s-%02d.png' % (base, k)
        immagine(w, h, pix, pal, TRASPARENTE).save(os.path.join(USCITA, 'forme', file), optimize=True)
        if di_scena:
            immagine(w, h, pix, pal_scena(nome, k), TRASPARENTE).save(os.path.join(USCITA, 'scene', file),
                                                                      optimize=True)
        fatti.append(file)
    return fatti


def forme(pal):
    """Restituisce quante forme ha estratto e le librerie finite anche in scene/: quelle in cui la tavolozza della
    scena cambia almeno un colore usato. Le altre hanno in forme/ gia' i colori giusti."""
    for cartella in ('forme', 'scene'):
        os.makedirs(os.path.join(USCITA, cartella), exist_ok=True)
    fatte, di_scena = 0, []
    for nome in FORME:
        try:
            voci = u6shp.read_lib(os.path.join(GIOCO, nome))
        except Exception as e:          # alcune librerie hanno un formato diverso: si salta
            print('  %s: %s' % (nome, e))
            continue
        buone = []
        for k, voce in enumerate(voci):
            try:
                w, h, _, _, pix = u6shp.decode(voce)
            except Exception:
                continue
            if w * h >= 64:
                buone.append((k, w, h, pix))
        cambia = any(pal_scena(nome, k)[p] != pal[p]
                     for k, w, h, pix in buone for p in set(pix[:w * h]) - {TRASPARENTE})
        if cambia:
            di_scena.append(nome)
        fatte += len(salva_forme(pal, nome, buone, '', cambia))
    return fatte, di_scena


def forme_tradotte(pal, di_scena):
    """Le forme che la build ha cambiato traducendole: oggi MAINMENU.SHP (il menu principale) e sei pulsanti con
    scritta di VELLUM1.SHP (tools/pulsanti.py). Si estraggono solo le voci che, decodificate, differiscono
    dall'originale; in scene/ se la loro libreria ci va. La build si rifa' da capo a ogni giro (tools/u6it.py): se in
    quel momento manca, non si tocca nulla e restano le immagini del giro prima."""
    if not os.path.isdir(BUILD):
        print('  build/ul6 assente: forme tradotte non rigenerate')
        return []
    fatte = []
    for nome in FORME:
        if not os.path.exists(os.path.join(BUILD, nome)) or rd(nome, BUILD) == rd(nome):
            continue
        originali = [u6shp.decode(v) for v in u6shp.read_lib(os.path.join(GIOCO, nome))]
        cambiate = []
        for k, voce in enumerate(u6shp.read_lib(os.path.join(BUILD, nome))):
            forma = u6shp.decode(voce)
            if k >= len(originali) or forma != originali[k]:
                cambiate.append((k, forma[0], forma[1], forma[4]))
        fatte += salva_forme(pal, nome, cambiate, '-it', nome in di_scena)
    return fatte


# --- puntatori del mouse ---------------------------------------------------------------------------------------
# U6MCGA.PTR e' LZW, dentro una libreria con la dimensione in testa e dieci forme U6Shape (core/cursor.cpp:86-120,
# la stessa lettura di u6shp.read_lib). Il punto caldo e' quello della forma (U6Shape::get_hot_point): il motore
# disegna il puntatore in modo che quel pixel cada sotto il mouse (Cursor::fix_position). 0xff e' trasparente.
# A 2x il punto caldo raddoppia: e' il valore da scrivere dopo l'url nella proprieta' CSS cursor.

NOMI_PUNTATORI = ('freccia', 'mirino', 'nord', 'nord-est', 'est', 'sud-est', 'sud', 'sud-ovest', 'ovest', 'nord-ovest')


def puntatori(pal):
    cartella = os.path.join(USCITA, 'puntatori')
    os.makedirs(cartella, exist_ok=True)
    elenco = {}
    for k, voce in enumerate(u6shp.read_lib(os.path.join(GIOCO, 'U6MCGA.PTR'))):
        w, h, cx, cy, pix = u6shp.decode(voce)
        img = immagine(w, h, pix, pal, TRASPARENTE)
        img.save(os.path.join(cartella, '%02d.png' % k), optimize=True)
        img.resize((w * 2, h * 2), Image.NEAREST).save(os.path.join(cartella, '%02d-2x.png' % k), optimize=True)
        elenco['%02d' % k] = {'nome': NOMI_PUNTATORI[k], 'larghezza': w, 'altezza': h, 'caldo': [cx, cy],
                              'file': 'puntatori/%02d.png' % k, 'file_2x': 'puntatori/%02d-2x.png' % k,
                              'caldo_2x': [2 * cx, 2 * cy]}
    salva_json('puntatori.json', {
        'fonte': 'ul6/U6MCGA.PTR (core/cursor.cpp); caldo = pixel che sta sotto il mouse',
        'uso': 'cursor: url(u6/puntatori/00-2x.png) 2 2, default;  per il disegno: url(u6/puntatori/01-2x.png) 8 8, '
               'crosshair  (percorsi relativi a assets/)',
        'puntatori': elenco})
    return len(elenco)


# --- cornici a nove fette --------------------------------------------------------------------------------------
# Una cornice per border-image e' fatta di quattro angoli, quattro lati e il centro. Nel CSS i lati si ripetono con
# border-image-repeat: repeat. Mai round, che riscala le fette di un fattore non intero; nemmeno space, che fra una
# fetta e l'altra lascerebbe buchi nella fiamma.
#
# Perche' la ripetizione non mostri cuciture, un lato non si prende intero: se ne prende un tratto [a, b] scelto in
# modo che la fetta che nell'originale segue b sia uguale (o quasi) alla fetta a. Ripetuto, dopo b torna a, e quel
# giunto e' identico a quello che nell'originale sta fra b e b+1 (taglio ciclico). Una «fetta» e' una colonna di un
# lato orizzontale o una riga di un lato verticale. I due lati opposti di una cornice, nell'immagine, occupano le
# stesse colonne (o righe): devono avere la stessa lunghezza, e si sceglie la piu' lunga con entrambi i giunti entro
# SOGLIA. Restano soltanto i tagli dove un lato incontra gli angoli, che con repeat cadono in un punto qualsiasi:
# sulle fiamme non si notano (critica_estetica.md, 5).
#
# Le misure. Con repeat le tessere di un lato sono centrate: se fra i due angoli il lato dell'elemento e' lungo A
# pixel di gioco e la tessera n, la prima tessera comincia a (A - n) / 2. Cade a pixel interi solo se A - n e' pari,
# cioe' se l'elemento (il riquadro del bordo) misura in pixel di gioco un numero con la stessa parita' dell'immagine
# su quell'asse, e se misura un multiplo intero di --px. Con la parita' sbagliata, e --px 2 o piu', a ogni giunto fra
# angolo e lato una colonna (o riga) di gioco resta larga mezzo pixel di gioco. Nessuna regola sul numero di px:
# con --px 2 una cornice di 297 pixel di gioco vuole 594 px, una di 290 ne vuole 580 o 584, non 582. cornici.json da'
# per ogni cornice la parita' dei due assi e una larghezza CSS che la rispetta.
#
# La pergamena 31 diventa trasparente, dentro e fuori: la carta e' il fondo dell'elemento, e lo mette il CSS
# (31, oppure 8f «a lume di candela»). Per questo le immagini non vogliono la parola chiave fill. Fa eccezione la
# pergamena chiusa dentro la fiamma (puntini 31 fra le lingue, CARTA_PIENA): resta opaca, se no a lume di candela
# la fiamma si riempirebbe di buchi scuri. Per lo stesso motivo il fondo dell'elemento non va dipinto sotto il fuori
# della sagoma (i lati del rullo, le rientranze della fiamma): per ogni cornice «fondo» da' il rettangolo giusto.
#
# Le fasi. Con la parita' giusta la colonna della tessera che tocca l'angolo sinistro e' c = (n - A) / 2 modulo n,
# quella che tocca il destro n - 1 - c, e al variare della misura c prende tutti i valori da 0 a n - 1: ogni misura
# accosta all'angolo una colonna che nell'originale non gli stava accanto. Puo' chiudere nella fiamma un pixel di
# pergamena (a lume di candela un buco scuro) o aprire un varco dal fuori al dentro, da cui la pagina entra nella
# fiamma fino al fondo. tutte_le_fasi() prova ogni fase dei due assi (per ognuna la misura piu' corta che la da' e,
# se in quella i due giunti di un lato sono piu' vicini di una tessera, anche una lunga) e le loro combinazioni.
# I varchi non si chiudono, perche' non cambiano quello che si vede: ogni pixel trasparente mostra la pagina fuori dal
# rettangolo del fondo e il fondo dentro, in qualunque misura, e il rettangolo e' quello della misura naturale. Il
# varco del vellum che si vede in chromium (la pagina in 8,0-3 e 7,3-4) e' una rientranza del fuori accanto alla punta
# di un canale di pergamena sopra il rettangolo, che mostra la pagina anche nelle altre misure («dentro_scoperti»).
# Chiuderlo renderebbe opachi pixel di canale aperti quasi sempre: puntini in ogni misura (vedi sotto).
# Per i buchi il conto e' diverso ma non sempre conviene: un pixel di pergamena chiuso in una misura e' aperto nelle
# altre, e reso opaco (CARTA_PIENA) diventa li' un «puntino», pergamena opaca che tocca il dentro o il fuori: a lume
# di candela un canale scuro della fiamma che finisce un pixel prima. Un pixel del lato e' chiuso solo quando cade
# contro l'angolo, e opaco farebbe un puntino a ogni ripetizione della tessera, in tutte le misure; reso opaco il
# tratto interno di un angolo, a lume di candela l'angolo mostrerebbe sempre una macchia chiara. Percio' ripara()
# rende opaco un pixel solo se, sulle combinazioni di fase provate, sarebbe un buco piu' spesso che un puntino,
# contando il buco il doppio (PESO_BUCO: e' un punto scuro isolato nella fiamma, il puntino accorcia di un pixel un
# canale che c'e' gia'). Col fondo 31 buchi e puntini non si vedono; cornici.json («fasi») dice quanti ne restano.

CARTA, NERO = 0x31, 0x00
CARTA_PIENA = 0x100 | CARTA     # non e' un indice: pergamena che resta opaca
SOGLIA = 0.5
PESO_BUCO = 2


def matrice(w, h, pix, trasparenti=()):
    """Righe di indici; None dove l'immagine e' trasparente."""
    return [[None if pix[y * w + x] in trasparenti else pix[y * w + x] for x in range(w)] for y in range(h)]


def vuoto(p):
    """I pixel che nel pezzo finito sono trasparenti."""
    return p is None or p == CARTA


def raggiunti(m, semi):
    """I pixel trasparenti collegati (per lato, non per spigolo) ai semi."""
    h, w = len(m), len(m[0])
    visti, coda = set(), list(semi)
    while coda:
        x, y = coda.pop()
        if 0 <= x < w and 0 <= y < h and (x, y) not in visti and vuoto(m[y][x]):
            visti.add((x, y))
            coda += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return visti


def bordo_di(m):
    h, w = len(m), len(m[0])
    return [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(1, h - 1) for x in (0, w - 1)]


def macchie(m):
    """Segna CARTA_PIENA la pergamena che non tocca ne' l'interno (il centro dell'immagine) ne' il fuori: sono i
    puntini chiari della fiamma. Si fa sulla sorgente intera, prima di tagliare i lati: conta la vicinanza vera."""
    h, w = len(m), len(m[0])
    assert m[h // 2][w // 2] == CARTA, 'il centro non e\' pergamena'
    aperti = raggiunti(m, [(w // 2, h // 2)] + bordo_di(m))
    for y in range(h):
        for x in range(w):
            if m[y][x] == CARTA and (x, y) not in aperti:
                m[y][x] = CARTA_PIENA
    return m


def classe(p):
    if p is None:
        return 'vuoto'
    if p in (CARTA, CARTA_PIENA):
        return 'carta'
    if p == NERO:
        return 'nero'
    if 0x12 <= p <= 0x16:
        return 'grigio'
    return 'fiamma'


def giunto(f1, f2):
    """Quanto differiscono due fette: infinito se un pixel cambia classe (carta, nero, grigio, fiamma, vuoto),
    altrimenti la somma dei gradini di rampa diviso 4. Con SOGLIA 0,5 al piu' due pixel di fiamma differiscono di
    un gradino, cosa che a 2x non si vede."""
    s = 0
    for u, v in zip(f1, f2):
        c = classe(u)
        if c != classe(v):
            return float('inf')
        if c in ('fiamma', 'grigio'):
            s += abs(u - v)
    return s / 4


def tratti(fonti, minimo=8):
    """Tratti ripetibili per un lato. fonti: [(nome, fette)], in ordine fisso. Per ogni lunghezza tiene il tratto
    con il giunto migliore: un pezzo solo di una fonte (taglio ciclico) oppure, con piu' fonti, due pezzi di due fonti
    diverse che si ricuciono in entrambi i sensi. Restituisce {lunghezza: (costo, [(nome, primo, ultimo), ...])}."""
    esiti = {}

    def proponi(n, costo, pezzi):
        if costo <= SOGLIA and (n not in esiti or costo < esiti[n][0]):
            esiti[n] = (costo, pezzi)

    for nome, f in fonti:
        for a in range(len(f)):
            for dopo in range(a + minimo, len(f)):
                proponi(dopo - a, giunto(f[dopo], f[a]), [(nome, a, dopo - 1)])
    for i, (n1, f1) in enumerate(fonti):
        for n2, f2 in fonti[i + 1:]:
            avanti = [(b1, a2, c) for b1 in range(len(f1) - 1) for a2 in range(len(f2))
                      for c in (giunto(f1[b1 + 1], f2[a2]),) if c <= SOGLIA]
            indietro = [(b2, a1, c) for b2 in range(len(f2) - 1) for a1 in range(len(f1))
                        for c in (giunto(f2[b2 + 1], f1[a1]),) if c <= SOGLIA]
            for b1, a2, c1 in avanti:
                for b2, a1, c2 in indietro:
                    if b1 - a1 + 1 >= minimo and b2 - a2 + 1 >= minimo:
                        proponi(b1 - a1 + b2 - a2 + 2, max(c1, c2), [(n1, a1, b1), (n2, a2, b2)])
    return esiti


def coppia(t1, t2):
    """La lunghezza comune piu' lunga di due lati opposti."""
    n = max(set(t1) & set(t2))
    return n, t1[n], t2[n]


def monta(fonti, pezzi):
    return [fetta for nome, a, b in pezzi for fetta in fonti[nome][1][a:b + 1]]


def dove(fonti, pezzi, costo):
    """I pezzi di un tratto in coordinate dell'immagine sorgente (primo e ultimo pixel), per cornici.json."""
    return ', '.join('%s %d-%d' % (nome, fonti[nome][0] + a, fonti[nome][0] + b) for nome, a, b in pezzi) + \
        ' (giunto %.2f)' % costo


def lati(m, fette):
    """Angoli (no, ne, so, se) e lati (alto e basso come colonne, sinistra e destra come righe) di una matrice,
    con le fette nell'ordine del CSS: alto, destra, basso, sinistra. Controlla che il centro sia solo carta."""
    t, r, b, s = fette
    h, w = len(m), len(m[0])
    assert all(p == CARTA for riga in m[t:h - b] for p in riga[s:w - r]), 'centro non tutto pergamena'
    angoli = ([x[:s] for x in m[:t]], [x[w - r:] for x in m[:t]], [x[:s] for x in m[h - b:]], [x[w - r:] for x in m[h - b:]])
    alto = [[m[y][x] for y in range(t)] for x in range(s, w - r)]
    basso = [[m[y][x] for y in range(h - b, h)] for x in range(s, w - r)]
    return angoli, alto, basso, [x[:s] for x in m[t:h - b]], [x[w - r:] for x in m[t:h - b]]


def nove_fette(angoli, alto, basso, sinistra, destra):
    no, ne, so, se = angoli
    t, b, s, r = len(no), len(so), len(no[0]), len(ne[0])
    w, h = s + len(alto) + r, t + len(sinistra) + b
    m = [[None] * w for _ in range(h)]
    for blocco, x0, y0 in ((no, 0, 0), (ne, w - r, 0), (so, 0, h - b), (se, w - r, h - b)):
        for y, riga in enumerate(blocco):
            m[y0 + y][x0:x0 + len(riga)] = riga
    for i, (c1, c2) in enumerate(zip(alto, basso)):
        for y in range(t):
            m[y][s + i] = c1[y]
        for y in range(b):
            m[h - b + y][s + i] = c2[y]
    for i, (r1, r2) in enumerate(zip(sinistra, destra)):
        m[t + i][:s] = r1
        m[t + i][w - r:] = r2
    return m


# Le prove sulle fasi (vedi sopra). Un elemento con la fase c su un asse e l'altro asse alla misura naturale basta,
# purche' le fasi dei due assi non si combinino. Si combinano solo attraverso un angolo, e solo se l'angolo ha un tratto
# trasparente chiuso dentro di se' che tocca sia la colonna del giunto col lato orizzontale sia la riga del giunto col
# verticale (di solito la pergamena interna dell'angolo): il suo destino dipende da entrambe. Per questo ogni asse si
# prova con l'angolo staccato dall'altro lato (una riga opaca, il «sigillo»), e per quei tratti si annota solo cosa
# raggiungono da quel lato, in ogni fase (le «firme»); poi le firme dei due assi si combinano a coppie. Le componenti
# trasparenti si trovano per corse di pixel, riga per riga.

def corse_di(righe):
    """Le corse di pixel trasparenti (byte 1) di ogni riga, unite per lato con quelle della riga prima: [(y, x0, x1)]
    e, per ogni corsa, la componente."""
    corse, padre, prima = [], [], []

    def radice(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i

    for y, riga in enumerate(righe):
        ora, j = [], 0
        for mo in re.finditer(b'\x01+', riga):
            x0, x1 = mo.span()
            i = len(corse)
            corse.append((y, x0, x1))
            padre.append(i)
            ora.append(i)
            while j < len(prima) and corse[prima[j]][2] <= x0:
                j += 1
            k = j
            while k < len(prima) and corse[prima[k]][1] < x1:
                a, b = radice(i), radice(prima[k])
                if a != b:
                    padre[a] = b
                k += 1
        prima = ora
    return corse, [radice(i) for i in range(len(corse))]


def trasposta(m):
    return [list(riga) for riga in zip(*m)]


def angoli_chiusi(m, fette):
    """I tratti trasparenti degli angoli chiusi dentro l'angolo che toccano sia la colonna del giunto col lato
    orizzontale sia la riga del giunto col verticale: [insieme di pixel]."""
    t, r, b, s = fette
    h, w = len(m), len(m[0])
    trovati = []
    for ys, xs, gx, gy, bx, by in ((range(t), range(s), s - 1, t - 1, 0, 0),
                                    (range(t), range(w - r, w), w - r, t - 1, w - 1, 0),
                                    (range(h - b, h), range(s), s - 1, h - b, 0, h - 1),
                                    (range(h - b, h), range(w - r, w), w - r, h - b, w - 1, h - 1)):
        celle = {(x, y) for y in ys for x in xs if vuoto(m[y][x])}
        while celle:
            coda, comp = [celle.pop()], set()
            while coda:
                x, y = coda.pop()
                comp.add((x, y))
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q in celle:
                        celle.discard(q)
                        coda.append(q)
            if any(x == gx for x, _ in comp) and any(y == gy for _, y in comp) and \
                    not any(x == bx or y == by for x, y in comp):
                trovati.append(comp)
    return trovati


def configurazioni(n):
    """Le misure provate su un asse con la tessera n: per ogni fase c la piu' corta e, se e' piu' corta di una
    tessera, anche quella con due tessere in piu'. Con almeno una tessera intera fra i due giunti basta la prima: una
    componente che li toccasse entrambi coprirebbe un periodo intero, e sarebbe la stessa a ogni lunghezza."""
    for c in range(n):
        corta = n - 2 * c if 2 * c <= n else 3 * n - 2 * c
        yield c, corta
        if corta < n:
            yield c, corta + 2 * n


def passata(m, fette, n, chiusi):
    """Le fasi dell'asse orizzontale di m, con l'altro asse alla misura naturale e gli angoli sigillati verso i lati
    verticali. Guarda solo le componenti che toccano il lato orizzontale o la colonna di giunto di un angolo: le altre
    non dipendono da questa fase. Restituisce, in coordinate di m:
      buco, tutti  per ogni pixel di pergamena, in quante misure e' chiuso almeno una volta e in quante tutte le volte
      varchi       quante misure hanno un varco
      firme        per i tratti chiusi degli angoli: {firma: [quante misure, {gruppo: Counter dei pixel},
                   {gruppo: puntini se il gruppo si apre}]}
      puntini      la pergamena opaca che tocca un trasparente aperto"""
    t, r, b, s = fette
    h, w = len(m), len(m[0])
    tr = [bytes(vuoto(p) for p in riga) for riga in m]
    piene = [(x, y) for y in list(range(t)) + list(range(h - b, h)) for x in range(w) if m[y][x] == CARTA_PIENA]
    degli_angoli = set().union(*chiusi)
    esito = {'misure': 0, 'buco': collections.Counter(), 'tutti': collections.Counter(), 'varchi': 0, 'firme': {},
             'puntini': set()}
    for c, L in configurazioni(n):
        esito['misure'] += 1
        W = s + L + r
        giri = (c + L) // n + 1
        righe = [riga[:s] + (riga[s:w - r] * giri)[c:c + L] + riga[w - r:] for riga in tr]
        for y in (t, h - b - 1):
            righe[y] = bytes(s) + righe[y][s:W - r] + bytes(r)

        def da(x):
            return x if x < s else s + (c + x - s) % n if x < s + L else x - s - L + w - r

        def a(sx):
            if sx < s:
                return [sx]
            return [sx - w + r + s + L] if sx >= w - r else range(s + (sx - s - c) % n, s + L, n)

        corse, rad = corse_di(righe)
        per_riga = [[] for _ in range(h)]
        for i, (y, x0, x1) in enumerate(corse):
            per_riga[y].append((x0, x1, rad[i]))
        inizi = [[x0 for x0, _, _ in cc] for cc in per_riga]

        def radice_di(x, y):
            k = bisect.bisect_right(inizi[y], x) - 1
            return per_riga[y][k][2] if k >= 0 and per_riga[y][k][1] > x else None

        dx0, dx1 = (s, W - r) if L else (s - 1, s + 1)
        bordo, dentro, guardate = set(), set(), set()
        for i, (y, x0, x1) in enumerate(corse):
            if y in (0, h - 1) or x0 == 0 or x1 == W:
                bordo.add(rad[i])
            if t <= y < h - b and x0 < dx1 and x1 > dx0:
                dentro.add(rad[i])
            if (y < t or y >= h - b) and x0 <= W - r and x1 >= s:
                guardate.add(rad[i])
        gruppo_di = {}
        for j, k in enumerate(chiusi):
            sx, sy = min(k)
            gruppo_di.setdefault(radice_di(a(sx)[0], sy), set()).add(j)
        gruppo_di = {q: frozenset(js) for q, js in gruppo_di.items()}
        esito['varchi'] += any(q in bordo and q in dentro for q in guardate | set(gruppo_di))
        # i pixel servono solo delle componenti chiuse da questo lato
        pixel_di = {q: set() for q in gruppo_di}
        chiusi_qui = collections.Counter()
        for i, (y, x0, x1) in enumerate(corse):
            q = rad[i]
            if q in dentro or q in bordo or (q not in guardate and q not in gruppo_di):
                continue
            pix = [(da(x), y) for x in range(x0, x1)]
            if q in gruppo_di:
                pixel_di[q].update(pix)
            else:
                chiusi_qui.update(p for p in pix if m[p[1]][p[0]] == CARTA)
        for p, k in chiusi_qui.items():
            esito['buco'][p] += 1
            esito['tutti'][p] += k == len(a(p[0]))
        candidati = {g: set() for g in gruppo_di.values()}
        for sx, sy in piene:
            for x in a(sx):
                for nx, ny in ((x - 1, sy), (x + 1, sy), (x, sy - 1), (x, sy + 1)):
                    if 0 <= nx < W and 0 <= ny < h and righe[ny][nx]:
                        q = radice_di(nx, ny)
                        if q in bordo or q in dentro:
                            esito['puntini'].add((sx, sy))
                        elif q in gruppo_di:
                            candidati[gruppo_di[q]].add((sx, sy))
        firma = frozenset((g, q in bordo, q in dentro) for q, g in gruppo_di.items())
        voce = esito['firme'].setdefault(firma, [0, {}, {}])
        voce[0] += 1
        for q, g in gruppo_di.items():
            voce[1].setdefault(g, collections.Counter()).update(pixel_di[q] - degli_angoli)
            voce[2].setdefault(g, set()).update(candidati[g])
    return esito


def presenze(n):
    """Per ogni colonna della tessera, in quante delle misure provate compare."""
    quante = [0] * n
    for c, L in configurazioni(n):
        for i in range(min(L, n)):
            quante[(c + i) % n] += 1
    return quante


def tutte_le_fasi(m, fette, nx, ny):
    """Tutte le fasi dei due assi, combinate negli angoli. Conta in unita' di combinazione (una misura orizzontale
    con una verticale). Restituisce, in coordinate di m: misure provate, buco e tutti (vedi passata), presente (in
    quante combinazioni compare un pixel), varchi (in quante combinazioni, al piu') e puntini."""
    t, r, b, s = fette
    h, w = len(m), len(m[0])
    chiusi = angoli_chiusi(m, fette)
    o = passata(m, fette, nx, chiusi)
    v = passata(trasposta(m), (s, b, r, t), ny, [{(y, x) for x, y in k} for k in chiusi])
    no, nv = o['misure'], v['misure']

    def su(pixel):
        return {(x, y) for y, x in pixel}

    firme_v = {f: (quante, {g: collections.Counter({(x, y): k for (y, x), k in cp.items()}) for g, cp in pix.items()},
                   {g: su(p) for g, p in cand.items()})
               for f, (quante, pix, cand) in v['firme'].items()}
    buco, tutti = collections.Counter(), collections.Counter()
    for conta, fattore, gira in ((o, nv, False), (v, no, True)):
        for chiave in ('buco', 'tutti'):
            for (x, y), k in conta[chiave].items():
                (buco if chiave == 'buco' else tutti)[(y, x) if gira else (x, y)] += k * fattore
    puntini = o['puntini'] | su(v['puntini'])
    varchi = o['varchi'] * nv + v['varchi'] * no
    for fo, (mo, pix_o, cand_o) in o['firme'].items():
        for fv, (mv, pix_v, cand_v) in firme_v.items():
            padre = list(range(len(chiusi)))

            def radice(i):
                while padre[i] != i:
                    i = padre[i]
                return i

            for firma in (fo, fv):
                for gruppo, _, _ in firma:
                    for j in gruppo:
                        padre[radice(j)] = radice(min(gruppo))
            insieme = {}
            for firma, pix, cand, peso in ((fo, pix_o, cand_o, mv), (fv, pix_v, cand_v, mo)):
                for gruppo, al_bordo, al_dentro in firma:
                    e = insieme.setdefault(radice(min(gruppo)), [False, False, False, collections.Counter(), set(),
                                                                 set()])
                    e[0] |= al_bordo
                    e[1] |= al_dentro
                    e[2] |= al_bordo and al_dentro
                    e[3].update({p: k * peso for p, k in pix[gruppo].items()})
                    e[4] |= cand[gruppo]
                    e[5] |= gruppo
            for al_bordo, al_dentro, da_un_lato, pix, cand, gruppo in insieme.values():
                if not al_bordo and not al_dentro:
                    pix.update({p: mo * mv for j in gruppo for p in chiusi[j]})
                    for p, k in pix.items():
                        if m[p[1]][p[0]] == CARTA:
                            buco[p] += k
                            tutti[p] += k
                else:
                    puntini |= cand
                if al_bordo and al_dentro and not da_un_lato:
                    varchi += mo * mv
    quante_o, quante_v = presenze(nx), presenze(ny)

    def presente(p):
        x, y = p
        if s <= x < w - r:
            return quante_o[x - s] * nv
        if t <= y < h - b:
            return quante_v[y - t] * no
        return no * nv

    return {'misure': no * nv, 'buco': buco, 'tutti': tutti, 'presente': presente, 'puntini': puntini,
            'varchi': varchi}


def ripara(m, fette, nx, ny):
    """Rende opaca (CARTA_PIENA) la pergamena che sarebbe un buco piu' spesso che un puntino (col peso PESO_BUCO),
    finche' non ce n'e' piu'. Restituisce l'ultima prova, fatta su m finito, con quanti pixel ha reso opachi e quanti
    restano buchi in qualche misura."""
    opachi = 0
    while True:
        prova = tutte_le_fasi(m, fette, nx, ny)
        nuovi = {p for p, k in prova['buco'].items() if PESO_BUCO * k > prova['presente'](p) - prova['tutti'][p]}
        if not nuovi:
            prova['opachi'] = opachi
            prova['buchi_rimasti'] = len(prova['buco'])
            return prova
        for x, y in nuovi:
            m[y][x] = CARTA_PIENA
        opachi += len(nuovi)


def salva_quadro(m, pal, nome):
    img = Image.new('RGBA', (len(m[0]), len(m)))
    img.putdata([(0, 0, 0, 0) if vuoto(p) else pal[p & 0xff] + (255,) for riga in m for p in riga])
    img.save(os.path.join(USCITA, nome), optimize=True)
    return img.size


def fondo(m, fette):
    """Dove dipingere il fondo dell'elemento: il rettangolo piu' grande, rientrato di al piu' una fetta per lato, che
    non contiene nessun pixel del fuori (trasparente e collegato al bordo dell'immagine) e lascia scoperti meno pixel
    di dentro possibile. Restituisce (rientri alto, destra, basso, sinistra; pixel del fuori; dentro scoperti).
    Il rettangolo si misura dai bordi dell'elemento, e un pixel ci cade dentro in ogni misura se ci cade alla misura
    naturale: vale per tutte le fasi. Il fuori e' quello della misura naturale: a un giunto un canale di pergamena
    puo' toccare una rientranza del fuori, ma resta dentro la sagoma e deve mostrare il fondo (vedi sopra)."""
    h, w = len(m), len(m[0])
    fuori = raggiunti(m, bordo_di(m))

    def cumulata(vale):
        s = [[0] * (w + 1) for _ in range(h + 1)]
        for y in range(h):
            for x in range(w):
                s[y + 1][x + 1] = s[y][x + 1] + s[y + 1][x] - s[y][x] + vale(x, y)
        return s

    f = cumulata(lambda x, y: (x, y) in fuori)
    d = cumulata(lambda x, y: vuoto(m[y][x]) and (x, y) not in fuori)

    def dentro_al(s, t, r, b, sx):
        return s[h - b][w - r] - s[t][w - r] - s[h - b][sx] + s[t][sx]

    scoperti, _, rientri = min((d[h][w] - dentro_al(d, *q), sum(q), q)
                               for q in itertools.product(*(range(v + 1) for v in fette)) if dentro_al(f, *q) == 0)
    return list(rientri), len(fuori), scoperti


def css_fondo(rientri):
    t, r, b, s = rientri
    if not any(rientri):
        return 'background: var(--fondo);'

    def px(n, base=''):
        return ('calc(%s%d * var(--px))' % (base and base + ' - ', n)) if n else (base or '0')

    return 'background: linear-gradient(var(--fondo), var(--fondo)) %s %s / %s %s no-repeat border-box;' % (
        px(s), px(t), px(s + r, '100%'), px(t + b, '100%'))


def cornice_da(pal, nome, fonti_oriz, fonti_vert, angoli, fette, origine):
    """Sceglie i tratti dei quattro lati, monta l'immagine e ne restituisce la voce per cornici.json.
    fonti_oriz: ({nome: (x della prima colonna, colonne alte)}, {nome: (x, colonne basse)}); fonti_vert: lo stesso
    con la y della prima riga e le righe del lato sinistro e del destro."""
    scelte = {}
    lunghezze = []
    for (lato1, lato2), fonti in ((('alto', 'basso'), fonti_oriz), (('sinistra', 'destra'), fonti_vert)):
        n, (c1, p1), (c2, p2) = coppia(*[tratti([(k, v[1]) for k, v in f.items()]) for f in fonti])
        scelte[lato1], scelte[lato2] = monta(fonti[0], p1), monta(fonti[1], p2)
        origine[lato1], origine[lato2] = dove(fonti[0], p1, c1), dove(fonti[1], p2, c2)
        lunghezze.append(n)
    m = nove_fette(angoli, scelte['alto'], scelte['basso'], scelte['sinistra'], scelte['destra'])
    prova = ripara(m, fette, *lunghezze)
    w, h = salva_quadro(m, pal, nome)
    t, r, b, s = fette
    rientri, n_fuori, scoperti = fondo(m, fette)
    return {'file': nome, 'larghezza': w, 'altezza': h, 'fette': list(fette),
            'lato_orizzontale': lunghezze[0], 'lato_verticale': lunghezze[1], 'ripetizione': 'repeat',
            'parita': {'larghezza': 'dispari' if w % 2 else 'pari', 'altezza': 'dispari' if h % 2 else 'pari'},
            'css_larghezza': 'box-sizing: border-box; width: %s;' % (
                'calc(var(--px) + round(down, 100% - var(--px), 2 * var(--px)))' if w % 2 else
                'round(down, 100%, 2 * var(--px))'),
            'css': 'border-style: solid; border-color: transparent; border-width: %s; border-image: url(u6/%s) %d %d %d %d '
                   '/ %s repeat; image-rendering: pixelated;'
                   % (' '.join('calc(%d * var(--px))' % v for v in fette), nome, t, r, b, s,
                      ' '.join('calc(%d * var(--px))' % v for v in fette)),
            'fondo': {'rientri': rientri, 'pixel_fuori': n_fuori, 'dentro_scoperti': scoperti,
                      'css': css_fondo(rientri)},
            'pergamena_opaca': sum(p == CARTA_PIENA for riga in m for p in riga),
            'fasi': {'combinazioni_provate': prova['misure'], 'con_varco': prova['varchi'],
                     'resa_opaca': prova['opachi'], 'buchi_rimasti': prova['buchi_rimasti'],
                     'puntini': len(prova['puntini'])},
            'origine': origine}


def cornice(pal):
    """La cornice di fiamme dello schermo, da PAPER.BMP, 16 pixel per lato. Come studio/strumenti/ritagli.py
    (funzione cornice, verificata pixel per pixel dalla critica): la finestra dei messaggi occupa l'angolo in basso a
    destra, quindi la meta' bassa del lato destro e' la meta' alta capovolta, e la meta' destra del bordo basso e' la
    meta' sinistra specchiata; l'angolo in basso a destra e' quello in basso a sinistra specchiato. Da questa base
    si prendono gli angoli e, con il taglio ciclico, i quattro lati."""
    w, h, pix = bmp('PAPER.BMP')
    m = matrice(w, h, pix)
    for y in range(100, 200):
        m[y][304:320] = m[199 - y][304:320]
    for y in range(184, 200):
        m[y][160:320] = m[y][159::-1]
    for y in range(16, 184):
        m[y][16:304] = [CARTA] * 288          # l'interno: via la finestra dei messaggi
    macchie(m)
    fette = (16, 16, 16, 16)
    angoli, alto, basso, sinistra, destra = lati(m, fette)
    return cornice_da(pal, 'cornice.png', ({'PAPER.BMP': (16, alto)}, {'PAPER.BMP': (16, basso)}),
                      ({'PAPER.BMP': (16, sinistra)}, {'PAPER.BMP': (16, destra)}), angoli, fette,
                      {'fonte': 'ul6/PAPER.BMP, con la meta\' bassa del lato destro capovolta e la meta\' destra del '
                                'bordo basso specchiata (ritagli.py); x e y dei tratti su questa base'})


def rotolo(pal):
    """Il rotolo, da NEWMAGIC.BMP (144x82): smusso grigio 14 a sinistra e in alto, filo nero, due colonne di fiamma,
    pergamena, e a destra il rullo con i due cappucci. Fra i cappucci (righe 13-65) ogni riga ha la stessa struttura,
    colonna per colonna; cambiano solo i gradini delle due colonne di fiamma, quindi la fascia si ripete in verticale.
    Fette: in alto 13 righe (il cappuccio alto finisce alla riga 12), in basso 12 (il cappuccio basso comincia alla
    riga 66; le righe 78-81 sono lo schermo sotto il rotolo e si tolgono), a sinistra 9 colonne e a destra 11 (x 133-143:
    gli angoli in basso cominciano a curvare alla colonna 133 e 7-8)."""
    w, h, pix = bmp('NEWMAGIC.BMP')
    m = macchie(matrice(w, h, pix)[:78])
    fette = (13, 11, 12, 9)
    angoli, alto, basso, sinistra, destra = lati(m, fette)
    voce = cornice_da(pal, 'rotolo.png', ({'NEWMAGIC.BMP': (9, alto)}, {'NEWMAGIC.BMP': (9, basso)}),
                      ({'NEWMAGIC.BMP': (13, sinistra)}, {'NEWMAGIC.BMP': (13, destra)}), angoli, fette,
                      {'fonte': 'ul6/NEWMAGIC.BMP, righe 0-77'})
    voce.update({'cappuccio_alto': 13, 'fascia': voce['lato_verticale'], 'cappuccio_basso': 12})
    return voce


def forma(nome, k, trasparenti=(TRASPARENTE,)):
    w, h, _, _, pix = u6shp.decode(u6shp.read_lib(os.path.join(GIOCO, nome))[k])
    return macchie(matrice(w, h, pix, trasparenti))


def righe_di_lato(m, s, r):
    """Le righe in cui fra la fetta sinistra e la destra c'e' solo pergamena: li' il bordo e' solo lato."""
    buone = [y for y, riga in enumerate(m) if all(p == CARTA for p in riga[s:len(riga) - r])]
    return buone[0], buone[-1] + 1


def cartiglio(pal):
    """Il cartiglio di fiamma del finale, forme/end-10.png (END.SHP 10, 318x65). Angoli e lati orizzontali vengono
    da li'. I lati verticali di un cartiglio basso sono corti: con un taglio solo si ripeterebbero ogni 32 righe.
    Per allungarli, ogni lato verticale e' fatto di due tratti presi da due cartigli della stessa famiglia (end-10 e
    i quattro di BLOCKS.SHP; END.SHP 11 e 12 sono BLOCKS.SHP 1 e 2 rifilati), cuciti dove una riga dell'uno e' uguale
    alla riga che segue nell'altro. BLOCKS.SHP 3 ha il fuori nell'indice 1f invece che trasparente: si toglie.
    Fette: 7 in alto e 5 in basso (lo spessore della fiamma di end-10), 7 a sinistra e 8 a destra (la fiamma piu'
    spessa dei cinque cartigli)."""
    fette = (7, 8, 5, 7)
    t, r, b, s = fette
    m = forma('END.SHP', 10)
    angoli, alto, basso, _, _ = lati(m, fette)
    sinistre, destre = {}, {}
    for nome, sorgente in (('END.SHP 10', m), ('BLOCKS.SHP 0', forma('BLOCKS.SHP', 0)),
                           ('BLOCKS.SHP 1', forma('BLOCKS.SHP', 1)), ('BLOCKS.SHP 2', forma('BLOCKS.SHP', 2)),
                           ('BLOCKS.SHP 3', forma('BLOCKS.SHP', 3, (TRASPARENTE, 0x1f)))):
        y0, y1 = righe_di_lato(sorgente, s, r)
        sinistre[nome] = (y0, [riga[:s] for riga in sorgente[y0:y1]])
        destre[nome] = (y0, [riga[len(riga) - r:] for riga in sorgente[y0:y1]])
    return cornice_da(pal, 'cartiglio.png', ({'END.SHP 10': (s, alto)}, {'END.SHP 10': (s, basso)}),
                      (sinistre, destre), angoli, fette,
                      {'fonte': 'angoli e lati orizzontali da ul6/END.SHP 10 (forme/end-10.png), lati verticali da '
                                'due cartigli ciascuno (forme/blocks-NN.png, end-10.png)'})


def vellum(pal):
    """Il vellum di fiamme di VELLUM1.SHP 0 (284x118: creazione del personaggio, riconoscimenti), per le schede e i
    dialoghi alti (PROGETTO_F5.md 5.2). Fette 7 in alto, 7 a destra, 8 in basso e a sinistra."""
    fette = (7, 7, 8, 8)
    angoli, alto, basso, sinistra, destra = lati(forma('VELLUM1.SHP', 0), fette)
    return cornice_da(pal, 'vellum.png', ({'VELLUM1.SHP 0': (8, alto)}, {'VELLUM1.SHP 0': (8, basso)}),
                      ({'VELLUM1.SHP 0': (7, sinistra)}, {'VELLUM1.SHP 0': (7, destra)}), angoli, fette,
                      {'fonte': 'ul6/VELLUM1.SHP 0 (forme/vellum1-00.png)'})


def cornici(pal):
    voci = {'nota': 'Fette nell\'ordine del CSS (alto, destra, basso, sinistra), in pixel di gioco. La pergamena 31'
                    ' e\' trasparente: il fondo lo mette l\'elemento (31, o 8f a lume di candela), senza fill; '
                    'restano opachi solo i puntini di pergamena chiusi nella fiamma («pergamena_opaca» ne conta i '
                    'pixel). Solo border-image-repeat: repeat. «css» e\' la cornice, «fondo.css» il fondo: dipinto '
                    'nel rettangolo rientrato di «fondo.rientri», non esce dalla sagoma (serve quando l\'elemento '
                    'posa su un fondo diverso dal suo, come il rotolo sulla mappa; su pergamena uguale basta '
                    'background-color). «fondo.dentro_scoperti» sono i pixel di dentro fuori dal rettangolo: li\' '
                    'si vede la pagina. Le variabili: --px, il pixel di gioco; --fondo, il colore dell\'elemento. '
                    'Le misure: le tessere dei lati sono centrate e cadono a pixel interi solo se larghezza e '
                    'altezza dell\'elemento (il riquadro del bordo) sono multipli interi di --px e, divise per '
                    '--px, hanno la parita\' dell\'immagine su quell\'asse, scritta in «parita\'»; se no, con --px 2 o'
                    ' piu\', a ogni giunto fra angolo e lato una colonna (o riga) resta larga mezzo pixel di gioco.'
                    ' Non conta la parita\' dei px: con --px 2 la cornice (297, dispari) vuole 594 px, il cartiglio'
                    ' (290, pari) 580 o 584 ma non 582. «css_larghezza» da\' la larghezza piu\' grande che sta nel '
                    'contenitore e rispetta la regola (round() di CSS); per l\'altezza, se e\' fissata, la stessa '
                    'formula con la misura al posto di 100%; se la decide il contenuto, va portata alla parita\' '
                    'giusta per costruzione o dallo script. «fasi»: la cornice e\' provata a tutte le misure con la'
                    ' parita\' giusta: per ogni asse tutte le fasi del repeat, combinate negli angoli '
                    '(«combinazioni_provate»). A un giunto un pixel di pergamena puo\' restare chiuso nella fiamma '
                    '(un buco: a lume di candela un punto scuro), o la pergamena opaca toccare un canale aperto '
                    '(un puntino: un punto chiaro). «resa_opaca» e\' la pergamena resa opaca perche\' sarebbe un '
                    'buco piu\' spesso che un puntino, contando il buco il doppio; «buchi_rimasti» sono i pixel che'
                    ' restano buchi in qualche misura, «puntini» quelli di pergamena opaca che in qualche misura '
                    'toccano il dentro o il fuori; col fondo 31 non si vedono. «con_varco» conta (al piu\') le '
                    'combinazioni in cui una rientranza del fuori tocca un canale del dentro: non cambia quello '
                    'che si vede, e il rettangolo del fondo resta fuori dal fuori della sagoma in ogni misura. Il '
                    'tratto di ogni lato e\' scelto perche\' ripetuto si ricucia come nell\'originale (vedi '
                    'estrai_grafica.py); in «origine» il primo e l\'ultimo pixel di ogni tratto (x per i lati '
                    'orizzontali, y per i verticali) nell\'immagine sorgente.'}
    for f in (cornice, rotolo, cartiglio, vellum):
        voce = f(pal)
        voci[voce['file'].split('.')[0]] = voce
    salva_json('cornici.json', voci)
    return voci


# --- icone -----------------------------------------------------------------------------------------------------
# Le pagine senza mappa non devono caricare tessere.png intero (1024x512, quasi 300 KB) per poche icone: un foglio
# ridotto con le sole tessere nominate come icone, 16 per riga, con la stessa trasparenza (in piu', trasparente la
# pergamena di fondo delle tessere dell'interfaccia: fondo_di_carta, sotto). icone.json dice dove sta ogni tessera
# (in pixel, a 1x). Le posizioni non si muovono quando cresce il catalogo: nelle prime righe le tessere di ICONE, in
# ordine di numero (cambiano solo se si cambia ICONE, e il foglio di stile puo' scriverle a mano); poi, da una riga
# nuova, quelle che solo il catalogo dei traguardi assegna ai singoli traguardi (campo «tessera», PROGETTO_F5.md
# 4.2: catalogo.json, traguardi_generali.json e i 255 traguardi nuovi di traguardi_nuovi.json, tutti, anche quelli
# dei gruppi che le pagine non mostrano ancora, perche' le loro tessere non spostino le altre quando arriveranno);
# poi, da un'altra riga nuova, le figure della pagina Personaggi (campo «sprite» di album.json, scritto da
# genera_album.py: la tessera rivolta in basso di ogni abitante) che non stanno gia' sopra, in ordine di numero;
# infine (F5.6), da un'altra riga ancora, le tessere del bestiario degli Annali che non stanno gia' sopra
# (dati/bestiario.json, scritto da genera_bestiario.py: la tessera di ogni specie e quelle dei pezzi delle figure di
# piu' tessere, il drago, l'idra, il gargoyle alato...), che statistiche.js disegna da questo foglio invece di caricare
# tessere.png intero. Quattro sezioni in quest'ordine, ognuna a righe intere: ogni sezione nuova viene per ultima
# perche' aggiungerla non spostasse nessuna tessera che c'era gia'. Traguardi, figure e bestiario si aggiungono da
# soli, basta rigenerare; si leggono da icone.json, e allungano il foglio solo in basso: per questo background-size va
# dato con la sola larghezza, l'altezza auto. (Un traguardo nuovo puo' far scendere di una riga le figure e il
# bestiario: le pagine le leggono comunque da icone.json, mai a mano.)
# Le righe fisse sono piene (96 tessere in 6 righe, dalla F5.6): una tessera entrata in ICONE dopo, se andasse fra le
# fisse in ordine di numero, sposterebbe quelle che vengono dopo di lei e aprirebbe una settima riga. Per questo le
# tessere di AGGIUNTE stanno nel loro gruppo di icone.json ma non nelle righe fisse: restano dove le mette gia' una delle
# altre sezioni e, solo se nessuna le ha, vanno per ultime in una riga propria («righe_aggiunte», di solito 0).

ICONE = {
    # PROGETTO_F5.md 5.3, eventi del diario (il karma prende una runa, il traguardo l'ankh del font); F6.7: il canto al
    # bivacco, il liuto 697 (TIPI.canto di diario.js; sta gia' fra i traguardi, per «Piu' alto, piu' bello, piu'
    # rumoroso», mandrake di traguardi_nuovi.json)
    'diario': [890, 614, 630, 402, 384, 527, 623, 691, 892, 570, 688, 605, 603, 409, 678, 697],
    # 4.2, le quattordici categorie dei traguardi (Virtu': una delle rune)
    'categorie': [571, 614, 1134, 402, 527, 554, 596, 608, 656, 694, 575, 559, 409] + list(range(872, 880)),
    # 5.4, la navigazione a nove voci e «altro» (388); 384-388 sono le viste della compagnia
    'navigazione': [693, 691, 689, 385, 592, 861, 570, 568, 678, 388] + list(range(384, 389)),
    # 5.3 e 5.5: pulsanti del gioco (409 salva, 410 casella vuota, 412-413 frecce del libro, 414-415 combattimento),
    # con tutta la barra dei comandi per le famiglie (estetica.md 1.4: viste 384-388, formazione 391, comandi 400-415;
    # 411 e' una tessera di sola pergamena e non entra), la casella bloccata 389 e le scintille 380-383 degli avvisi
    # (estetica.md 3.5-3.6)
    'pulsanti': list(range(380, 390)) + [391] + list(range(400, 411)) + list(range(412, 416)),
    'reagenti': list(range(576, 584)),
    'rune': list(range(872, 880)),
    # la striscia del cielo in testata: terra 352-360, sole 361-363, volta della caverna 372-374, lune 584-591
    'cielo': list(range(352, 364)) + [372, 373, 374] + list(range(584, 592)),
    # estetica.md 4.7, le statistiche (1240, l'insegna delle citta', e' da sostituire e non entra)
    'statistiche': [1785, 603, 605, 384, 527, 892, 592, 704, 408, 890, 402, 362, 614, 630, 373, 861],
    # l'Avatar (segnaposto, 5.5), il libro rosso del Manuale (estetica.md 4.5), i cursori di direzione e bersaglio
    'altre': [1785, 690, 364, 365],
    # onda 4 (analisi del 22/12/2026), le caselle delle collezioni della Biblioteca (genera_biblioteca.py, COLLEZIONI):
    # la lapide, il quadro, l'insegna in rune (1240: cripte e vie) e il libro
    'collezioni': [892, 678, 1240, 690],
}
# le tessere di ICONE fuori dalle righe fisse (sopra), nell'ordine in cui sono arrivate
AGGIUNTE = [697,    # F6.7, il canto del Diario
            1240]   # onda 4, l'insegna delle collezioni


# La pergamena di fondo delle tessere dell'interfaccia. Nel gioco le tessere 384-415 stanno sempre sulla pergamena
# e sono opache (maschera 0): il loro fondo e' pergamena 31 dipinta. Nel foglio ridotto, che le pagine mettono anche
# sul fondo 8f «a lume di candela», si vedrebbe come un quadratino chiaro: diventa trasparente, come nelle cornici
# (il fondo lo mette l'elemento). Solo il fondo, e tessere.png resta com'e'. Guardate pixel per pixel (dump degli
# indici da MAPTILES.VGA), le tessere del foglio sono di due tipi:
# - i pulsanti della barra dei comandi (384-388, 391, 400-409, 412-415): il fondo sono i due angoli (0,0) e (15,15),
#   fuori dallo smusso (estetica.md 1.4), gli unici pixel 31 collegati al bordo. Resta la pergamena chiusa dentro il
#   disegno: la luce della lama di 400 (6,6 e 9,9) e i denti di 402 (7-9,6 e 7-9,8);
# - le caselle dell'inventario 389 (bloccata) e 410 (vuota) (TILE_U6_BLOCKED_EQUIP e TILE_U6_EQUIP,
#   doll_widget.cpp:118-119, inventory_widget.cpp:82): un anello 34/37, in 389 con la sbarra 0c, su pergamena, dentro
#   e fuori. Diventa trasparente tutta: in 410 i 136 pixel fuori dall'anello e gli 80 dentro, in 389 i 136 fuori e i
#   58 delle due meta' divise dalla sbarra. La pergamena di dentro non disegna la casella: nel gioco e' la carta
#   dell'inventario, la stessa di fuori (una casella occupata mostra al posto della tessera l'oggetto, col fondo
#   trasparente, sulla stessa carta: doll_widget.cpp:320-327, inventory_widget.cpp:203-210), e a lume di candela una
#   casella vuota deve restare vuota come la pagina, non diventare un disco chiaro.
# Sulla pergamena si vede come prima. Le altre tessere del foglio (e quelle 384-415 con la trasparenza vera) non
# cambiano.
CASELLE = (389, 410)


def fondo_di_carta(n, pix, trasp):
    """I pixel (x, y) della pergamena di fondo della tessera n (pix i suoi indici, trasp l'indice trasparente o None
    se e' opaca), che nel foglio ridotto diventano trasparenti."""
    if not 384 <= n <= 415 or trasp is not None:
        return set()
    m = matrice(16, 16, pix)
    if n in CASELLE:
        return {(x, y) for y in range(16) for x in range(16) if m[y][x] == CARTA}
    return raggiunti(m, bordo_di(m))


def tessere_dei_traguardi():
    trovate = set()

    def cerca(x):
        if isinstance(x, dict):
            n = x.get('tessera')
            if isinstance(n, int) and not isinstance(n, bool) and 0 <= n < 2048:
                trovate.add(n)
            for v in x.values():
                cerca(v)
        elif isinstance(x, list):
            for v in x:
                cerca(v)

    for nome in ('catalogo.json', 'traguardi_generali.json', 'traguardi_nuovi.json'):
        try:
            with open(os.path.join(DATI, nome), encoding='utf-8') as f:
                cerca(json.load(f))
        except (OSError, ValueError) as e:
            print('  %s: %s' % (nome, e))
    return sorted(trovate)


def tessere_dei_personaggi():
    """Le figure della pagina Personaggi: il campo «sprite» di ogni voce di album.json (la figura dell'Avatar, 1785,
    e' gia' nel gruppo fisso 'altre')."""
    try:
        with open(os.path.join(DATI, 'album.json'), encoding='utf-8') as f:
            album = json.load(f)
    except (OSError, ValueError) as e:
        print('  album.json: %s' % e)
        return []
    trovate = set()
    for v in album if isinstance(album, list) else []:
        n = v.get('sprite') if isinstance(v, dict) else None
        if isinstance(n, int) and not isinstance(n, bool) and 0 <= n < 2048:
            trovate.add(n)
    return sorted(trovate)


def tessere_del_bestiario():
    """Le figure del bestiario degli Annali: il campo «tessera» di ogni voce di bestiario.json e le tessere dei suoi
    «pezzi» ([tessera, dx, dy], le figure di piu' tessere)."""
    try:
        with open(os.path.join(DATI, 'bestiario.json'), encoding='utf-8') as f:
            bestiario = json.load(f)
    except (OSError, ValueError) as e:
        print('  bestiario.json: %s' % e)
        return []
    trovate = set()
    for v in bestiario if isinstance(bestiario, list) else []:
        if not isinstance(v, dict):
            continue
        pezzi = v.get('pezzi') if isinstance(v.get('pezzi'), list) else []
        for n in [v.get('tessera')] + [p[0] for p in pezzi if isinstance(p, list) and p]:
            if isinstance(n, int) and not isinstance(n, bool) and 0 <= n < 2048:
                trovate.add(n)
    return sorted(trovate)


def icone(foglio, indici):
    gruppi = {k: sorted(set(v)) for k, v in ICONE.items()}
    fisse = sorted(set(n for v in ICONE.values() for n in v) - set(AGGIUNTE))
    dal_catalogo = tessere_dei_traguardi()
    if dal_catalogo:
        gruppi['traguardi'] = dal_catalogo
    dall_album = tessere_dei_personaggi()
    if dall_album:
        gruppi['personaggi'] = dall_album
    dal_bestiario = tessere_del_bestiario()
    if dal_bestiario:
        gruppi['bestiario'] = dal_bestiario
    per_riga = 16

    def a_capo(posti):   # la sezione dopo comincia da una riga nuova
        return posti + [None] * (-len(posti) % per_riga)

    righe_fisse = (len(fisse) + per_riga - 1) // per_riga
    posti = a_capo(list(fisse)) + [n for n in dal_catalogo if n not in fisse]
    righe_traguardi = (len(posti) + per_riga - 1) // per_riga - righe_fisse
    presenti = set(posti)
    posti = a_capo(posti) + [n for n in dall_album if n not in presenti]
    righe_personaggi = (len(posti) + per_riga - 1) // per_riga - righe_fisse - righe_traguardi
    presenti = set(posti)
    nuove_bestiario = [n for n in dal_bestiario if n not in presenti]
    if nuove_bestiario:
        posti = a_capo(posti) + nuove_bestiario
    righe_bestiario = (len(posti) + per_riga - 1) // per_riga - righe_fisse - righe_traguardi - righe_personaggi
    presenti = set(posti)
    nuove_aggiunte = [n for n in AGGIUNTE if n not in presenti]
    if nuove_aggiunte:
        posti = a_capo(posti) + nuove_aggiunte
    righe_aggiunte = (len(posti) + per_riga - 1) // per_riga - righe_fisse - righe_traguardi - righe_personaggi - \
        righe_bestiario
    ridotto = Image.new('RGBA', (per_riga * 16, (len(posti) + per_riga - 1) // per_riga * 16), (0, 0, 0, 0))
    posizioni, senza_fondo = {}, {}
    for i, n in enumerate(posti):
        if n is None:
            continue
        x, y = (i % per_riga) * 16, (i // per_riga) * 16
        tessera = foglio.crop(((n % 64) * 16, (n // 64) * 16, (n % 64) * 16 + 16, (n // 64) * 16 + 16))
        fondo = fondo_di_carta(n, *indici[n])
        for p in fondo:
            tessera.putpixel(p, (0, 0, 0, 0))
        if fondo:
            senza_fondo[n] = len(fondo)
        ridotto.paste(tessera, (x, y))
        posizioni[str(n)] = [x, y]
    ridotto.save(os.path.join(USCITA, 'icone.png'), optimize=True)
    salva_json('icone.json', {
        'file': 'icone.png', 'lato': 16, 'larghezza': ridotto.width, 'altezza': ridotto.height,
        'righe_fisse': righe_fisse, 'righe_traguardi': righe_traguardi, 'righe_personaggi': righe_personaggi,
        'righe_bestiario': righe_bestiario, 'righe_aggiunte': righe_aggiunte,
        'nota': 'posizione in pixel a 1x di ogni tessera (numero come in tessere.png). Le prime «righe_fisse» righe '
                'hanno le tessere dei gruppi fissi e non cambiano col catalogo ne\' con l\'album; sotto, in righe '
                'proprie («righe_traguardi»), quelle che assegna solo il catalogo dei traguardi, poi '
                '(«righe_personaggi») le figure della pagina Personaggi (album.json), poi («righe_bestiario») '
                'le tessere del bestiario degli Annali (bestiario.json) e per ultime («righe_aggiunte») quelle dei '
                'gruppi fissi venute dopo le righe fisse (estrai_grafica.py, AGGIUNTE), ognuna se non sta gia\' sopra: '
                'queste quattro sezioni si leggono da qui. A scala s: background-size larghezza*s auto (l\'altezza '
                'cresce col catalogo, con l\'album e col bestiario), background-position -x*s -y*s',
        'tessere': posizioni, 'gruppi': gruppi})
    figure = len([n for n in dall_album if n not in set(dal_catalogo) | set(fisse)])
    return len(posizioni), len(dal_catalogo), figure, len(nuove_bestiario), senza_fondo


# --- tavolozza -------------------------------------------------------------------------------------------------
# I colori del foglio di stile vengono solo da qui (PROGETTO_F5.md 5.1, regola 1). ATTESI sono i valori scritti in
# PROGETTO_F5.md 5.3 e, dove la tabella da' solo l'indice, in estetica.md 1.3-1.4: lo strumento li riscontra e dice
# se uno non torna. Nel JSON va sempre il colore vero. CONTRASTI sono i rapporti citati nel progetto.

ATTESI = {'31': '#fff7c3', '48': '#820000', '3e': '#690800', '04': '#aa0000', '32': '#ffef86', '09': '#5555ff',
          '06': '#aa5500', '40': '#eb925d', '0d': '#ff55ff', '07': '#aaaaaa', '8f': '#28200c', '36': '#ffcb14',
          '80': '#ffcb7d', '47': '#920000', '39': '#d37100', '0c': '#ff5555',
          'e0': '#ff0000', 'e7': '#ffdf00', 'e8': '#0010ff', 'ef': '#61aaff'}
CONTRASTI = (('48', '31', 9.92), ('3e', '31', 11.83), ('0c', '31', 2.89), ('36', '31', 1.40), ('31', '8f', 14.86),
             ('3e', '40', 5.38), ('36', '40', 1.57))
RUOLI = {
    'pergamena': '31', 'inchiostro': '48', 'inchiostro_scene': '3e', 'parola_chiave': '04',
    'fiamma': ['%02x' % i for i in range(0x32, 0x3f)], 'selezione': '09', 'ombra_pulsanti': '06',
    'famiglie': {'salmone': '40', 'blu': '09', 'rosso': '04', 'magenta': '0d', 'grigio': '07'},
    'moduli': {'faccia': '40', 'luce': '80', 'buio': '47', 'ombra': '39', 'testo': '3e'},
    'fuoco': ['%02x' % i for i in range(0xe0, 0xe8)], 'magia': ['%02x' % i for i in range(0xe8, 0xf0)],
    'lume_di_candela': '8f', 'oro': '36', 'barra_karma': ['04', '06', '0e', '02', '0b'], 'contorno_karma': '00',
}


def luminanza(c):
    v = [x / 255 for x in c]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrasto(a, b):
    la, lb = sorted((luminanza(a), luminanza(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def tavolozza_json(pal):
    esadecimale = ['#%02x%02x%02x' % c for c in pal]
    sbagliati = []
    for i, atteso in ATTESI.items():
        if esadecimale[int(i, 16)] != atteso:
            sbagliati.append('%s: il documento dice %s, la tavolozza %s' % (i, atteso, esadecimale[int(i, 16)]))
    for a, b, atteso in CONTRASTI:
        vero = contrasto(pal[int(a, 16)], pal[int(b, 16)])
        if abs(vero - atteso) >= 0.005:
            sbagliati.append('contrasto %s su %s: il documento dice %.2f, vale %.2f' % (a, b, atteso, vero))
    rampa = [luminanza(pal[i]) for i in range(0x32, 0x3f)]
    if any(x <= y for x, y in zip(rampa, rampa[1:])):
        sbagliati.append('la rampa 32-3e non scurisce a ogni gradino')
    salva_json('tavolozza.json', {
        'fonte': 'ul6/U6PAL, conversione v*4 + v//16 (63 -> 255), la stessa delle immagini estratte',
        'colori': {'%02x' % i: c for i, c in enumerate(esadecimale)}, 'ruoli': RUOLI,
        'riscontro': {'fonte': 'PROGETTO_F5.md 5.3 (e estetica.md 1.3-1.4 per i colori dati solo per indice)',
                      'colori_controllati': sorted(ATTESI),
                      'contrasti': {'%s su %s' % (a, b): round(contrasto(pal[int(a, 16)], pal[int(b, 16)]), 2)
                                    for a, b, _ in CONTRASTI},
                      'differenze': sbagliati}})
    return len(ATTESI), len(CONTRASTI), sbagliati


def main():
    global USCITA
    if len(sys.argv) > 2 or sys.argv[1:2] in (['-h'], ['--help']):
        sys.exit(__doc__)
    if len(sys.argv) > 1:
        USCITA = sys.argv[1]
    if not os.path.isfile(os.path.join(GIOCO, 'MAPTILES.VGA')):
        sys.exit('estrai_grafica.py: manca il gioco originale in %s (README, «Come si prepara», passo 1)'
                 % os.path.normpath(GIOCO))
    if not os.path.isdir(BUILD):
        print('estrai_grafica.py: manca %s: le forme tradotte (menu, pulsanti) non si fanno; prima '
              '«python3 tools/u6it.py build»' % os.path.normpath(BUILD), file=sys.stderr)
    os.makedirs(USCITA, exist_ok=True)
    pal = tavolozza()
    print('carta:', carta(pal))
    print('newmagic:', bitmap(pal, 'NEWMAGIC.BMP', 'newmagic.png'))
    print('mondo:', bitmap(pal, 'WORLDMAP.BMP', 'mondo.png'))
    foglio, indici = tessere(pal)
    print('tessere: 2048')
    print('ritratti:', ritratti(pal))
    n, di_scena = forme(pal)
    print('forme:', n, '; anche in scene/:', ' '.join(di_scena))
    print('forme tradotte:', ' '.join(forme_tradotte(pal, di_scena)) or 'nessuna')
    print('puntatori:', puntatori(pal))
    for nome, v in cornici(pal).items():
        if nome != 'nota':
            print('%s: %dx%d, fette %s, lati %d e %d' % (v['file'], v['larghezza'], v['altezza'],
                                                        ' '.join(map(str, v['fette'])), v['lato_orizzontale'],
                                                        v['lato_verticale']))
            for lato in ('alto', 'basso', 'sinistra', 'destra'):
                print('    %-8s %s' % (lato, v['origine'][lato]))
            print('    fondo rientrato di %s (fuori %d pixel, dentro scoperti %d); pergamena opaca %d pixel'
                  % (' '.join(map(str, v['fondo']['rientri'])), v['fondo']['pixel_fuori'],
                     v['fondo']['dentro_scoperti'], v['pergamena_opaca']))
            print('    fasi: %(combinazioni_provate)d combinazioni; pergamena resa opaca %(resa_opaca)d, buchi rimasti '
                  '%(buchi_rimasti)d, puntini %(puntini)d; con un varco (al piu\') %(con_varco)d' % v['fasi'])
    n, dal_catalogo, figure, bestiario, senza_fondo = icone(foglio, indici)
    print('icone: %d tessere (%d dal catalogo dei traguardi, %d figure dei personaggi e %d tessere del bestiario in '
          'righe proprie)' % (n, dal_catalogo, figure, bestiario))
    print('    pergamena di fondo resa trasparente: %d pixel in %d tessere (%s)'
          % (sum(senza_fondo.values()), len(senza_fondo),
             ', '.join('%d: %d' % (k, v) for k, v in sorted(senza_fondo.items()))))
    colori, contrasti, sbagliati = tavolozza_json(pal)
    if sbagliati:
        print('tavolozza: NON TORNA')
        for s in sbagliati:
            print('    ' + s)
    else:
        print('tavolozza: 256 colori; i %d colori e i %d contrasti del progetto tornano' % (colori, contrasti))


if __name__ == '__main__':
    main()
