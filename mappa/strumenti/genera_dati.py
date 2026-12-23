#!/usr/bin/env python3
"""Contenuti della mappa, in italiano, dai file originali di Ultima VI e dai cataloghi
della traduzione.

  genera_dati.py                  scrive web/dati/*.json, poi il foglio degli sprite (sotto)
  genera_dati.py sprite [WEB]     solo il foglio degli sprite, dai dati/*.json gia' scritti; WEB e' la
                                  cartella del sito da cui leggere e in cui scrivere (di serie ../web: un'altra
                                  serve per le prove su una copia)

Fonti: LZOBJBLK e LZDNGBLK (oggetti e attori della partita nuova), BASETILE e LOOK.LZD
(nomi), SCHEDULE (agende), CONVERSE.A/B (nomi degli NPC), BOOK.DAT (testi), il menu di
teletrasporto di Nuvie (luoghi). I testi italiani vengono da traduzione/*.po.

Foglio degli sprite della Mappa (F5.4, PROGETTO_F5.md 5.5 e decisione 12 della critica del prototipo: un foglio
ridotto al posto di tessere.png intero):

  web/assets/u6/sprite.png   le sole tessere che la Mappa disegna sulla carta, 16 per riga, con la trasparenza
                             vera; i pixel sono quelli di tessere.png (estrai_grafica.py), copiati e riscontrati
                             pixel per pixel, tutti colori di U6PAL; per le tessere animate, il loro primo
                             fotogramma (sotto, «animate»)
  web/dati/sprite.json       {"lato": 16, "tessera": {obj: t}, "foglio": {t: [colonna, riga]}, ...}:
    tessera   per ogni numero d'oggetto che la Mappa puo' dover disegnare, la tessera che lo rappresenta. Per un
              tipo d'attore e' quella rivolta in basso al secondo passo, nella casella dell'attore (frame_n di
              U6Actor::set_direction, actors/u6_actor.cpp:776): per tutti i tipi con una tessera per fotogramma
              e' la stessa della regola di Nuvie (U6Actor::get_downward_facing_tile_num, u6_actor.cpp:415-422,
              quella della vista della compagnia e di genera_album.py). Per i due tipi a quattro tessere (gargoyle
              alato 362, ciclope 424) la regola di Nuvie, che va avanti di una tessera sola per il secondo passo,
              cade sul quarto in alto a sinistra (1420, 1908): qui c'e' invece la tessera doppia larga e alta che
              chiude la figura (1423, 1911), cosi' la Mappa la compone intera con «larghe» e «alte» come il motore
              (il valore di Nuvie resta in «regola_nuvie»). Per gli altri oggetti la prima tessera (BASETILE:
              oggetti_*.json non porta il fotogramma), anche per i PNG che nella partita nuova sono un oggetto
              (chi dorme, 146; la gogna, 263), che hanno la loro in «png»
    png       numero del PNG -> la tessera con cui il motore lo disegna, dove non e' «tessera» del suo oggetto: i PNG
              che sono un oggetto e non un tipo d'attore, disegnati con BASETILE + il loro fotogramma della partita
              nuova (Actor::get_tile, actors/actor.cpp; la tabella degli attori di LZDNGBLK): le quattro persone che
              dormono (122-125, 685, sdraiate) e Sinjen alla gogna (181, 903: animata e larga, quindi 314 con 312 a
              ovest; il motore disegna l'attore sopra l'oggetto gogna della stessa casella)
    foglio    tessera -> [colonna, riga] in sprite.png (pixel = colonna * lato, riga * lato, a 1x)
    animate   tessera animata del foglio -> il fotogramma che ci sta al suo posto. Il motore disegna
              tile[tileindex[t]] e per le 29 tessere di ANIMDATA tileindex cambia col contatore (TileManager::update,
              core/tile_manager.cpp): a riposo e' il primo fotogramma, first_anim_frame. In tessere.png le tessere
              segnaposto sono vuote (fontana 860, bandiere 831 846, campana 862, ruota idraulica, argano, sega e
              macina 1008-1011, ingranaggio 1016, catena 1020, fonte di luce 1021, campi 735 e 1166, mantice
              829): nel foglio hanno il fotogramma 300, 292... I flag delle tessere doppie restano quelli della
              tessera dell'oggetto (drawObj usa get_original_tile), come in «larghe» e «alte»
    regola_nuvie   obj -> la tessera di get_downward_facing_tile_num, solo dove e' diversa da «tessera»
    pezzi     obj -> [[t, dx, dy], ...]: la figura intera di un ATTORE, quando e' fatta di piu' tessere, come la
              compone il motore, nell'ordine in cui disegnarle; (0, 0) e' la casella dell'attore, dx verso est,
              dy verso sud. Tre casi (MapWindow::drawObjs e drawTile, gui/widgets/map_window.cpp):
              - tessere doppie (TILEFLAG, secondo blocco: 0x80 larga, 0x40 alta): la tessera nella casella, la
                precedente a ovest, poi a nord, poi a nord-ovest (la mongolfiera, 1884-1887);
              - attori a quattro tessere (ciclope, gargoyle alato): la tessera e' doppia, quindi e' il caso di
                sopra (1420-1423, 1908-1911);
              - attori fatti di piu' oggetti (surrounding objects, u6_actor.cpp): la parte posteriore di cavalli,
                mucche, scorpioni, formiche e alligatori un passo a nord (+8 fotogrammi, init_splitactor e
                twitch_obj), la prua a sud e la poppa a nord della nave (-8 e +8, set_direction_of_surrounding_
                ship_objs), testa, coda e ali del drago (+8, +16, +24, +32). Prima gli oggetti, dal basso a destra,
                poi l'attore, poi i pezzi «sopra» (flag 0x10) degli oggetti, come fa il motore.
              Gli oggetti della carta con lo stesso numero (navi ormeggiate, draghi, cavalli e mucche della partita
              nuova) sono gia' un oggetto per pezzo: per loro vale la sola «tessera»
    larghe, alte   le tessere doppie del foglio (come nel prototipo della Mappa)
    da_icone  le tessere di «tessera» che il foglio non ha perche' stanno nelle righe fisse di icone.png: la
              Mappa le prende da li' (icone.json, «tessere», in pixel)
Che cosa contiene, in tre sezioni a righe intere, ognuna in ordine di numero: 1) fisse, dal solo codice: l'Avatar
(1785), il bersaglio (365), i veicoli di vivo.json con le loro tessere doppie (nave 412 intera, scialuppa 414,
zattera 415, mongolfiera 423), il compagno a cavallo (431) e la Sfera delle Lune (607, oggetto 87: e' sempre in
un inventario, ma serve al comando «Sfera»); 2) le figure dei tipi d'attore di personaggi.json e le tessere di
«png»; 3) le tessere degli oggetti di oggetti_*.json (quelli che la Mappa mostra come tessera agli zoom 4-5),
tranne quelle gia' nelle righe fisse di icone.png (non le animate, che la' sono vuote). Le righe fisse di
icone.png non cambiano col catalogo ne' con l'album; le altre si', quindi il foglio non ne tiene conto: cosi' le
posizioni restano ferme finche' non cambiano i dati del gioco (le tessere della legenda del prototipo ci sono
gia': la Sfera, un guerriero, oggetti della carta). 330 tessere in 256x352 pixel, circa 25 KB contro i 293 KB
di tessere.png.
Due esecuzioni danno file identici byte per byte. Lo strumento si ferma se una tessera del foglio non coincide
pixel per pixel con tessere.png (le animate col loro primo fotogramma), se un pixel non e' opaco o trasparente
del tutto o non e' un colore di U6PAL, se una figura o un PNG usa tessere di un altro oggetto, o se una tessera
di «tessera», «pezzi» o «png» non si trova ne' nel foglio ne' in icone.png.
"""
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))           # la cartella del progetto
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import u6conv   # noqa: E402
import u6it     # noqa: E402
import u6lib    # noqa: E402
import u6lzw    # noqa: E402
import u6po     # noqa: E402

ORIG = os.path.join(ROOT, 'ul6')
TRAD = os.path.join(ROOT, 'traduzione')
OUT = os.path.join(os.path.dirname(HERE), 'web', 'dati')
EVENTS = os.path.join(ROOT, 'scummvm-it', 'engines', 'ultima', 'nuvie', 'core', 'events.cpp')


def rd(name):
    return open(os.path.join(ORIG, name), 'rb').read()


# --- nomi degli oggetti --------------------------------------------------------------

ARTICOLI = re.compile(r"^(un |una |uno |un'|il |lo |la |l'|i |gli |le |dei |degli |delle |del |dello |della |dell')", re.I)


def nomi_tile():
    """tile -> (nome italiano singolare, plurale), dai nomi di LOOK.LZD e da oggetti.po."""
    po = u6po.read(os.path.join(TRAD, 'oggetti.po'))
    look = u6it.parse_look(u6lzw.decompress(rd('LOOK.LZD')))
    table, prev = {}, -1
    for tile, name, _ in look:
        en = u6it.dec(name)
        e = po.get(('oggetto', en))
        it = e.msgstr if e and e.msgstr else en
        for t in range(prev + 1, tile + 1):
            table[t] = forme(it)
        prev = tile
    return table


def forme(testo):
    """'una frecci/a\\e' -> ('freccia', 'frecce'); toglie l'articolo iniziale."""
    base = ARTICOLI.sub('', testo)
    sing = re.sub(r'\\[a-zàèéìòù]*', '', base).replace('/', '')
    plur = re.sub(r'/[a-zàèéìòù]*', '', base).replace('\\', '')
    return sing.strip(), plur.strip()


def basetile():
    d = rd('BASETILE')
    return [struct.unpack_from('<H', d, 2 * i)[0] for i in range(len(d) // 2)]


# --- categorie -------------------------------------------------------------------------

def rng(a, b):
    return set(range(a, b + 1))


CATEGORIE = [
    ('trama', 'Oggetti di trama', {59, 60, 61, 62, 73, 76, 87, 97, 149, 270, 394, 396, 397, 398, 399, 417, 420, 421, 422} | rng(242, 249)),
    ('leggibili', 'Cartelli, libri e lapidi', {332, 333, 151, 152, 143, 255, 254}),
    ('tesori', 'Tesori e contenitori', {77, 82, 88, 89, 98, 99, 176, 186, 188, 191, 192} | rng(256, 258)),
    ('armi', 'Armi e armature', rng(1, 28) | rng(33, 50) | {54, 55, 56, 78, 79, 80, 81}),
    ('magia', 'Magia, reagenti e pozioni', {57, 58, 74, 75, 83, 91, 92, 275} | rng(65, 72)),
    ('luoghi_ogg', 'Punti di interesse', {85, 84, 233, 234, 235, 305, 307, 308, 326, 327, 393, 412, 414, 415, 93, 155}),
    ('cibo', 'Cibo e bevande', {95, 96, 115, 116, 117, 128, 129, 130, 131, 132, 133, 135, 183, 184, 209, 210, 265}),
    ('uova', 'Generatori di mostri (spoiler)', {335}),
]
CAT_DI = {n: k for k, _, s in CATEGORIE for n in s}
NASCOSTI = {29, 30, 31, 32, 51, 53, 334, 336, 337, 338}      # pavimenti, campi, effetti


def categoria(obj_n, nome_en=''):
    if obj_n in CAT_DI:
        return CAT_DI[obj_n]
    if re.search(r'tablet|part of a map|silver fragment', nome_en):
        return 'trama'
    return 'altro'


# --- oggetti ---------------------------------------------------------------------------

def leggi_oggetti(buf, pos):
    n = struct.unpack_from('<H', buf, pos)[0]
    pos += 2
    objs = []
    for _ in range(n):
        st, b0, b1, b2, o1, o2, qty, qual = buf[pos:pos + 8]
        pos += 8
        objs.append(dict(st=st & 0x18, x=b0 + ((b1 & 3) << 8), y=((b1 & 0xfc) >> 2) + ((b2 & 0xf) << 6),
                         z=(b2 & 0xf0) >> 4, obj=o1 + ((o2 & 3) << 8), frame=(o2 & 0xfc) >> 2,
                         qty=qty, qual=qual))
    return objs, pos


def senza_fotogrammi(lista):
    for v in lista:
        v.pop('f', None)
        senza_fotogrammi(v.get('dentro', []))


def solo_i_fotogrammi_che_servono(lista):
    """Il fotogramma (f) resta solo dove, nella stessa casella e nei suoi contenitori, ci sono oggetti dello stesso tipo con
    nomi diversi (le pozioni di un armadietto, ognuna col suo colore): serve alla Mappa per togliere quella raccolta."""
    def tutti(v):
        yield v
        for x in v.get('dentro', []):
            yield from tutti(x)
    per = {}
    for v in lista:
        for x in tutti(v):
            per.setdefault((v['x'], v['y'], x['o']), []).append(x)
    for gruppo in per.values():
        if len({x['n'] for x in gruppo}) == 1:
            for x in gruppo:
                x.pop('f', None)


def stackable(obj_n):
    return obj_n in {55, 56, 63, 88, 89, 90, 77, 83, 128, 129} | rng(65, 72)


def senza_segni(testo):
    """Toglie i segni che il gioco interpreta e non disegna: '@' accende l'evidenziazione
    della parola chiave (fonts/font.cpp), '*' e' un'interruzione di pagina
    (gui/widgets/msg_scroll.cpp), resa sul sito come un capoverso."""
    return re.sub(r'[ \t]*\n?[ \t]*\*[ \t]*\n?[ \t]*', '\n\n', testo).replace('@', '')


# --- foglio degli sprite della Mappa (F5.4; il disegno e' spiegato in cima) --------------------------------------

WEB = os.path.dirname(OUT)
LATO, PER_RIGA = 16, 16
NUVIE_DIR_S = 2                       # core/nuvie_defs.h
BERSAGLIO = 365                       # il bersaglio di «Guarda» sulla carta del gioco
SFERA_DELLE_LUNE = 87                 # OBJ_U6_ORB_OF_THE_MOONS, tessera 607
# le forme della prima sezione: l'Avatar, i veicoli del campo «veicolo» di vivo.json (core/u6_objects.h: nave 412,
# scialuppa 414, zattera 415, mongolfiera gonfia 423), il compagno a cavallo (431, il campo «obj» di un membro)
FORME_FISSE = (410, 412, 414, 415, 423, 431, SFERA_DELLE_LUNE)
# i tipi d'attore fatti di piu' oggetti (U6Actor::init, actors/u6_actor.cpp): i «divisi» hanno la parte posteriore
# un passo dietro (init_splitactor); nave e drago hanno funzioni loro; idra e serpente d'argento non servono alla
# Mappa (nessun PNG li usa) e se ne disegnerebbe solo la tessera
DIVISI = {426, 427, 428, 429, 430, 431}
NAVE, DRAGO = 412, 411
NON_COMPOSTI = {374, 413}


def flag_tessere():
    """I due blocchi di TILEFLAG che servono (TileManager::loadTileFlag, core/tile_manager.cpp): il secondo, da 2048
    (0x80 larga, 0x40 alta, 0x10 «sopra»), e il terzo, da 0x1400 (0x4: oggetto disegnato per primo)."""
    d = rd('TILEFLAG')
    return d[2048:4096], d[0x1400:0x1400 + 2048]


def tessera_di(obj, base, tipi):
    """(tessera, nuvie): la tessera che rappresenta l'oggetto obj e quella che darebbe la funzione di Nuvie
    (U6Actor::get_downward_facing_tile_num, come genera_album.sprite; None se obj non e' un tipo d'attore).
    Per un tipo d'attore la tessera e' quella nella casella della figura rivolta in basso al secondo passo:
    frame_n = tile_start_offset + dir * tiles_per_direction + passo * tiles_per_frame + tiles_per_frame - 1
    (U6Actor::set_direction, u6_actor.cpp:776), cioe' la tessera che il motore disegna sulla carta. Coincide con
    quella di Nuvie per tutti i tipi con una tessera per fotogramma; per i due a quattro (gargoyle alato 362,
    ciclope 424) la funzione di Nuvie, scritta per la vista della compagnia, avanza di una tessera sola e cade sul
    quarto in alto a sinistra della figura (1420, 1908), mentre la tessera nella casella e' la doppia larga e alta
    che lo chiude (1423, 1911), che la Mappa compone intera con «larghe» e «alte». Per gli altri oggetti la prima
    tessera (BASETILE)."""
    import genera_album
    t = tipi.get(obj)
    if t is None:
        # anche l'oggetto 0, che genera_album.sprite scarta: nella partita nuova ce n'e' uno (erba, livello 5)
        return base[obj], None
    fotogrammi, per_direzione, per_fotogramma, primo = t
    passo = 1 if fotogrammi > 1 else 0
    radice = base[obj] + primo + NUVIE_DIR_S * per_direzione + passo * per_fotogramma + per_fotogramma - 1
    return radice, genera_album.sprite(obj, base, tipi)


def animazioni():
    """Tessera animata -> la tessera che il gioco mostra al suo posto a riposo, da ANIMDATA (TileManager::
    loadAnimData e update, core/tile_manager.cpp): il motore disegna tile[tileindex[t]] e per le tessere animate
    tileindex[t] = first_anim_frame + ((game_counter & and_mask) >> shift), che al contatore 0, e per le tre che non
    partono animate (862, 1009, 1020: loop_count 0), e' il primo fotogramma. Le tessere segnaposto (fontana 860,
    bandiere 831 846 847, campana 862, ruote e ingranaggi 1008-1021, campi 735 1166...) in tessere.png sono vuote.
    La meridiana (861, update_timed_tiles) cambia con l'ora e resta la sua, quella della notte."""
    d = rd('ANIMDATA')
    n = struct.unpack_from('<H', d, 0)[0]
    quali = struct.unpack_from('<32H', d, 2)
    primi = struct.unpack_from('<32H', d, 66)
    anim = {quali[i]: primi[i] for i in range(min(n, 32))}
    return {t: anim.get(f, f) for t, f in anim.items()}


def fotogrammi_attori():
    """Numero del PNG -> (oggetto, fotogramma) nella partita nuova: la tabella degli attori che segue i cinque
    blocchi di LZDNGBLK (come in main(), per personaggi.json), 0x400 + 2 * i: obj_n e frame_n."""
    sotto = u6lzw.decompress(rd('LZDNGBLK'))
    pos = 0
    for _ in range(5):
        _, pos = leggi_oggetti(sotto, pos)
    objlist = sotto[pos:]
    fotogrammi = {}
    for i in range(1, 256):
        o1, o2 = objlist[0x400 + 2 * i:0x400 + 2 * i + 2]
        fotogrammi[i] = (o1 + ((o2 & 3) << 8), o2 >> 2)
    return fotogrammi


def tessere_proprie(obj, base):
    """Le tessere dell'oggetto obj: dalla sua prima alla prima di un altro oggetto (esclusa). Contano gli oggetti
    fino a OBJ_U6__LAST_ (431, core/u6_objects.h): BASETILE ne ha 1024, ma oltre il 431 ripete 2032 e 2040."""
    return range(base[obj], min([b for b in base[:432] if b > base[obj]] + [2048]))


def doppia(t, x, y, larga_alta):
    """I pezzi di una tessera doppia nell'ordine di MapWindow::drawTile: la tessera, poi t-1 a ovest, poi a nord,
    poi a nord-ovest."""
    pezzi, n = [(t, x, y)], t
    larga, alta = larga_alta[t] & 0x80, larga_alta[t] & 0x40
    if larga:
        n -= 1
        pezzi.append((n, x - 1, y))
    if alta:
        n -= 1
        pezzi.append((n, x, y - 1))
    if larga and alta:
        n -= 1
        pezzi.append((n, x - 1, y - 1))
    return pezzi


def figura(obj, radice, flag2, flag3):
    """I pezzi [(t, dx, dy)] della figura rivolta in basso dell'attore obj, nell'ordine di MapWindow::drawObjs:
    gli oggetti che lo circondano (prima quelli col flag 0x4 di TILEFLAG, poi gli altri, dal basso a destra come
    drawObjSuperBlock) con i soli pezzi non «sopra», poi l'attore intero (drawActor: prima i pezzi normali, poi
    quelli «sopra»), poi i pezzi «sopra» degli oggetti. Verso sud: set_direction_of_surrounding_*_objs."""
    if obj in DIVISI:
        attorno = [(radice + 8, 0, -1)]
    elif obj == NAVE:
        attorno = [(radice - 8, 0, 1), (radice + 8, 0, -1)]            # prua, poppa
    elif obj == DRAGO:
        attorno = [(radice + 8, 0, 1), (radice + 16, 0, -1), (radice + 24, 1, 0), (radice + 32, -1, 0)]
    else:
        if obj in NON_COMPOSTI:
            print('  sprite: dell\'oggetto %d si disegna solo la tessera %d (gli altri pezzi non sono calcolati)'
                  % (obj, radice))
        attorno = []
    attorno.sort(key=lambda p: (-p[2], -p[1]))

    def sopra(p):
        return bool(flag2[p[0]] & 0x10)

    pezzi = []
    for prima in (True, False):
        for t, x, y in attorno:
            if bool(flag3[t] & 0x4) == prima:
                pezzi += [p for p in doppia(t, x, y, flag2) if not sopra(p)]
    pezzi += [p for p in doppia(radice, 0, 0, flag2) if not sopra(p)]
    pezzi += [p for p in doppia(radice, 0, 0, flag2) if sopra(p)]
    for t, x, y in attorno:
        pezzi += [p for p in doppia(t, x, y, flag2) if sopra(p)]
    return pezzi


def icone_fisse(web, animate=()):
    """Tessera -> [x, y] delle righe fisse di icone.png (estrai_grafica.py), che non cambiano col catalogo ne'
    con l'album, tranne le tessere animate (icone.png ha i pixel di tessere.png, vuoti per le animate). Senza
    icone.json nessuna tessera ne resta fuori."""
    try:
        with open(os.path.join(web, 'assets', 'u6', 'icone.json'), encoding='utf-8') as f:
            icone = json.load(f)
        limite = icone['righe_fisse'] * icone['lato']
        return {int(t): p for t, p in icone['tessere'].items() if p[1] < limite and int(t) not in animate}
    except (OSError, ValueError, KeyError, TypeError) as e:
        print('  sprite: icone.json non letto (%s): il foglio avra\' anche le tessere delle icone' % e)
        return {}


def tavolozza_u6():
    d = rd('U6PAL')
    return {tuple(d[i * 3 + k] * 4 + d[i * 3 + k] // 16 for k in range(3)) for i in range(256)}


def foglio_sprite(personaggi, tipi_oggetti, web=WEB):
    """Scrive web/dati/sprite.json e web/assets/u6/sprite.png. personaggi: le voci di personaggi.json;
    tipi_oggetti: i numeri d'oggetto di oggetti_*.json (tutti i livelli)."""
    from PIL import Image
    import genera_album
    base = basetile()
    tipi = genera_album.tipi_attore()
    flag2, flag3 = flag_tessere()
    animate = animazioni()
    icone = icone_fisse(web, animate)

    tessera, nuvie, pezzi, per_png, sezioni = {}, {}, {}, {}, []
    forme_png = sorted({p['o'] for p in personaggi if p.get('o')})
    for nome, forme in (('fisse', FORME_FISSE), ('personaggi', forme_png)):
        tessere = set()
        for obj in forme:
            if obj in tessera:
                continue
            t, n = tessera_di(obj, base, tipi)
            fig = figura(obj, t, flag2, flag3)
            fuori = [p[0] for p in fig if p[0] not in tessere_proprie(obj, base)]
            if fuori:
                sys.exit('sprite: la figura dell\'oggetto %d usa tessere di altri oggetti: %s' % (obj, fuori))
            if n is not None and n != t:
                if n not in {p[0] for p in fig}:
                    sys.exit('sprite: la tessera di Nuvie %d dell\'oggetto %d non fa parte della sua figura' % (n, obj))
                nuvie[obj] = n
            tessera[obj] = t
            if len(fig) > 1:
                pezzi[obj] = [list(p) for p in fig]
            tessere |= {p[0] for p in fig}
        if nome == 'fisse':
            tessere.add(BERSAGLIO)
        else:
            # i PNG che nella partita nuova sono un oggetto e non un tipo d'attore (le quattro persone che dormono,
            # 146; Sinjen alla gogna, 263): il motore li disegna con la tessera del loro fotogramma, BASETILE +
            # frame_n (Actor::get_tile, actors/actor.cpp), che non e' la prima dell'oggetto: 685 e 903
            fotogrammi = fotogrammi_attori()
            for p in personaggi:
                obj = p.get('o')
                if not obj or obj in tipi:
                    continue
                if fotogrammi.get(p['id'], (None,))[0] != obj:
                    sys.exit('sprite: il PNG %d di personaggi.json non ha l\'oggetto %d della partita nuova'
                             % (p['id'], obj))
                t = base[obj] + fotogrammi[p['id']][1]
                if t not in tessere_proprie(obj, base):
                    sys.exit('sprite: la tessera %d del PNG %d non e\' dell\'oggetto %d' % (t, p['id'], obj))
                if t != tessera[obj]:
                    per_png[p['id']] = t
                    tessere |= {q[0] for q in doppia(t, 0, 0, flag2)}
        sezioni.append((nome, tessere))
    tessere = set()
    for obj in sorted(set(tipi_oggetti)):
        if obj not in tessera:
            tessera[obj] = tessera_di(obj, base, tipi)[0]
            if tessera[obj] not in tessere_proprie(obj, base):
                sys.exit('sprite: la tessera %d non e\' dell\'oggetto %d' % (tessera[obj], obj))
        # la tessera con i pezzi della sua eventuale forma doppia (larghe e alte si compongono nel foglio)
        tutte = {p[0] for p in doppia(tessera[obj], 0, 0, flag2)}
        if not tutte <= set(icone):
            tessere |= tutte
    sezioni.append(('oggetti', tessere))

    # le posizioni: ogni sezione a righe intere, in ordine di numero, senza ripetere cio' che c'e' gia' sopra
    posti, viste, righe = [], set(), {}
    for nome, tessere in sezioni:
        nuove = sorted(tessere - viste)
        viste |= set(nuove)
        prima = len(posti) // PER_RIGA
        posti += nuove
        posti += [None] * (-len(posti) % PER_RIGA)
        righe[nome] = [prima, len(posti) // PER_RIGA - prima]
    foglio = {t: [i % PER_RIGA, i // PER_RIGA] for i, t in enumerate(posti) if t is not None}

    sorgente = Image.open(os.path.join(web, 'assets', 'u6', 'tessere.png')).convert('RGBA')

    def ritaglio(t):
        return sorgente.crop(((t % 64) * LATO, (t // 64) * LATO, (t % 64) * LATO + LATO, (t // 64) * LATO + LATO))

    def mostrata(t):
        """la tessera che il gioco disegna al posto di t: il primo fotogramma se t e' animata, se no t"""
        return animate.get(t, t)

    immagine = Image.new('RGBA', (PER_RIGA * LATO, len(posti) // PER_RIGA * LATO), (0, 0, 0, 0))
    for t, (c, r) in foglio.items():
        immagine.paste(ritaglio(mostrata(t)), (c * LATO, r * LATO))
    # un PNG a colori indicizzati con l'indice trasparente: gli stessi pixel in meno byte (riscontro sotto)
    colori = sorted({p for p in immagine.getdata() if p[3] == 255})
    if len(colori) > 255:
        sys.exit('sprite: %d colori opachi, troppi per un PNG indicizzato' % len(colori))
    indice = {c: i + 1 for i, c in enumerate(colori)}
    indicizzata = Image.new('P', immagine.size, 0)
    indicizzata.putpalette([0, 0, 0] + [v for c in colori for v in c[:3]])
    indicizzata.putdata([indice.get(p, 0) if p[3] == 255 else 0 for p in immagine.getdata()])
    png = os.path.join(web, 'assets', 'u6', 'sprite.png')
    indicizzata.save(png, optimize=True, transparency=0)

    # riscontro: il PNG scritto, riletto, contro tessere.png, pixel per pixel (per le animate contro il primo
    # fotogramma); alfa solo 0 o 255; colori di U6PAL
    riletta = Image.open(png).convert('RGBA')
    tavolozza = tavolozza_u6()
    for t, (c, r) in foglio.items():
        a = list(riletta.crop((c * LATO, r * LATO, c * LATO + LATO, r * LATO + LATO)).getdata())
        b = list(ritaglio(mostrata(t)).getdata())
        diversi = sum(1 for p, q in zip(a, b) if p != q and not (p[3] == 0 and q[3] == 0))
        if diversi:
            sys.exit('sprite: la tessera %d del foglio differisce da tessere.png (%d) in %d pixel'
                     % (t, mostrata(t), diversi))
    for p in riletta.getdata():
        if p[3] not in (0, 255) or (p[3] == 255 and p[:3] not in tavolozza):
            sys.exit('sprite: pixel %r fuori dalla tavolozza o semitrasparente' % (p,))
    vuote = {t for t in foglio if not any(p[3] for p in ritaglio(mostrata(t)).getdata())}
    if vuote:
        # restano vuote solo le tessere di oggetti che nel gioco non si vedono: il santuario (393, il punto dove la
        # Sfera porta) e «niente» (416); le animate hanno il loro primo fotogramma
        print('  sprite: %d tessere trasparenti del tutto, di: %s' % (
            len(vuote), ' '.join(str(o) for o in sorted(tessera) if tessera[o] in vuote)))
    mancanti = sorted({t for t in tessera.values() if t not in foglio and t not in icone} |
                      {p[0] for v in pezzi.values() for p in v if p[0] not in foglio} |
                      {q[0] for t in per_png.values() for q in doppia(t, 0, 0, flag2) if q[0] not in foglio})
    if mancanti:
        sys.exit('sprite: tessere senza posto ne\' nel foglio ne\' in icone.png: %s' % mancanti)
    for obj, t in tessera.items():
        if t in foglio:
            spaiate = [p[0] for p in doppia(t, 0, 0, flag2) if p[0] not in foglio]
            if spaiate:
                sys.exit('sprite: la tessera doppia %d dell\'oggetto %d ha pezzi fuori dal foglio: %s'
                         % (t, obj, spaiate))

    dati = {
        'file': 'sprite.png', 'lato': LATO, 'colonne': PER_RIGA, 'righe': len(posti) // PER_RIGA,
        'sezioni': righe,
        'nota': 'foglio ridotto delle tessere che la Mappa disegna sulla carta (strumenti/genera_dati.py, dove il '
                'disegno e\' spiegato per intero). tessera: numero d\'oggetto -> tessera che lo rappresenta, rivolta '
                'in basso per i tipi d\'attore (regola di Nuvie, come la vista della compagnia); foglio: tessera -> '
                '[colonna, riga] in sprite.png, in unita\' di «lato» pixel a 1x; pezzi: numero d\'oggetto -> la '
                'figura intera di un attore di piu\' tessere, [tessera, dx, dy] nell\'ordine in cui disegnarle, con '
                '(0, 0) la casella dell\'attore (solo per gli attori: gli oggetti della carta sono gia\' un oggetto '
                'per pezzo); larghe e alte: le tessere doppie, che il motore compone con t-1 a ovest, poi a nord, '
                'poi a nord-ovest; da_icone: le tessere di «tessera» che stanno nelle righe fisse di icone.png '
                '(icone.json) e non qui; animate: le tessere animate del foglio, che al loro posto hanno il primo '
                'fotogramma (ANIMDATA), come le mostra il gioco; regola_nuvie: dove la tessera della figura sulla '
                'carta non e\' quella della funzione di Nuvie per la vista della compagnia (i tipi a quattro '
                'tessere); png: numero del PNG -> la sua tessera, dove non e\' «tessera» del suo oggetto (i PNG '
                'che nella partita nuova sono un oggetto: chi dorme, Sinjen alla gogna). Le sezioni (fisse, '
                'personaggi, oggetti) cominciano a riga intera: le posizioni cambiano solo se cambiano i dati del '
                'gioco',
        'tessera': {str(k): tessera[k] for k in sorted(tessera)},
        'foglio': {str(t): foglio[t] for t in sorted(foglio)},
        'pezzi': {str(k): pezzi[k] for k in sorted(pezzi)},
        'larghe': sorted(t for t in foglio if flag2[t] & 0x80),
        'alte': sorted(t for t in foglio if flag2[t] & 0x40),
        'da_icone': sorted({t for t in tessera.values() if t not in foglio}),
        'animate': {str(t): animate[t] for t in sorted(foglio) if t in animate},
        'regola_nuvie': {str(k): nuvie[k] for k in sorted(nuvie)},
        'png': {str(k): per_png[k] for k in sorted(per_png)},
    }
    with open(os.path.join(web, 'dati', 'sprite.json'), 'w', encoding='utf-8') as f:
        json.dump(dati, f, ensure_ascii=False, separators=(',', ':'))
    peso, intero = os.path.getsize(png), os.path.getsize(os.path.join(web, 'assets', 'u6', 'tessere.png'))
    print('sprite: %d tessere in %dx%d (%s), %d numeri d\'oggetto, %d figure composte, %d PNG con la loro '
          'tessera, %d animate, %d dalle icone; sprite.png %d byte, tessere.png %d (%.1f%%)'
          % (len(foglio), immagine.width, immagine.height,
             ', '.join('%s %d righe' % (k, v[1]) for k, v in righe.items()), len(tessera), len(pezzi),
             len(per_png), len(dati['animate']), len(dati['da_icone']), peso, intero, 100.0 * peso / intero))


def sprite_da_file(web=WEB):
    """Il foglio degli sprite dai dati/*.json gia' scritti da main()."""
    with open(os.path.join(web, 'dati', 'personaggi.json'), encoding='utf-8') as f:
        personaggi = json.load(f)
    tipi_oggetti = set()
    for lv in range(6):
        with open(os.path.join(web, 'dati', 'oggetti_%d.json' % lv), encoding='utf-8') as f:
            tipi_oggetti |= {v['o'] for v in json.load(f)}
    foglio_sprite(personaggi, tipi_oggetti, web)


def requisiti():
    """Si ferma con il rimedio se manca qualcosa di cio' che legge."""
    if not os.path.isfile(os.path.join(ORIG, 'LOOK.LZD')):
        sys.exit('genera_dati.py: manca il gioco originale in %s (README, «Come si prepara», passo 1)' % ORIG)
    if not os.path.isfile(EVENTS):
        sys.exit('genera_dati.py: manca %s: servono i sorgenti di scummvm-it/ con la patch (README, passo 2)' % EVENTS)


def main():
    requisiti()
    os.makedirs(OUT, exist_ok=True)
    nomi = nomi_tile()
    base = basetile()
    look_en = {}
    prev = -1
    for tile, name, _ in u6it.parse_look(u6lzw.decompress(rd('LOOK.LZD'))):
        for t in range(prev + 1, tile + 1):
            look_en[t] = u6it.dec(name)
        prev = tile

    def nome(o, qty=1):
        t = base[o['obj']] + o['frame'] if o['obj'] < len(base) else 0
        s, p = nomi.get(t, ('?', '?'))
        return p if qty > 1 else s

    # libri e cartelli: testo italiano da libri.po (indice = qualita' - 1)
    libri_po = u6po.read(os.path.join(TRAD, 'libri.po'))
    libri = {}
    for k, it in enumerate(u6lib.read(rd('BOOK.DAT'), 2)):
        if not it:
            continue
        en = u6it.dec(it.rstrip(b'\0'))
        e = libri_po.get(('libro %03d' % k, en))
        libri[k] = senza_segni(e.msgstr if e and e.msgstr else en)
    with open(os.path.join(OUT, 'libri.json'), 'w', encoding='utf-8') as f:
        json.dump(libri, f, ensure_ascii=False)

    superficie = u6lzw.decompress(rd('LZOBJBLK'))
    sotto = u6lzw.decompress(rd('LZDNGBLK'))
    blocchi, pos = [], 0
    for _ in range(64):
        objs, pos = leggi_oggetti(superficie, pos)
        blocchi.append(objs)
    pos = 0
    for _ in range(5):
        objs, pos = leggi_oggetti(sotto, pos)
        blocchi.append(objs)
    objlist = sotto[pos:]

    oggetti = {lv: [] for lv in range(6)}
    inventari = {}
    for objs in blocchi:
        voci = []
        for i, o in enumerate(objs):
            idx_padre = ((o['y'] & 0x3f) << 10) + o['x'] if o['st'] == 0x08 else None
            padre = voci[idx_padre] if idx_padre is not None and idx_padre < len(voci) else None
            if stackable(o['obj']):
                qty = (o['qual'] << 8) + o['qty']
            elif padre is not None and padre['o'] == 335:
                qty = max(o['qty'], 1)                   # creature di un uovo: quante ne nascono
            else:
                # porte, navi, contenitori, uova: il byte non e' una quantita' (robustezza dello
                # scafo, probabilita' di schiusa...)
                qty = 1
            v = dict(o=o['obj'], n=nome(o, qty), q=qty if qty > 1 else None, f=o['frame'])
            if o['obj'] in {332, 333, 151, 152, 143, 255, 254, 59, 61, 60}:
                # come U6UseCode::look_sign: qualita' 0 e' muta, tranne il libro (151) che apre il 126
                if o['qual']:
                    v['libro'] = o['qual'] - 1
                elif o['obj'] == 151:
                    v['libro'] = 126
            voci.append(v)
            if o['st'] == 0x00:                          # sulla mappa
                v.update(x=o['x'], y=o['y'], z=o['z'],
                         c=categoria(o['obj'], look_en.get(base[o['obj']] + o['frame'], '')))
                if o['obj'] not in NASCOSTI:
                    oggetti[o['z']].append(v)
            elif o['st'] == 0x08:                        # in un contenitore
                if padre is not None:
                    padre.setdefault('dentro', []).append(v)
            else:                                        # inventario di un attore
                inventari.setdefault(o['x'], []).append(v)

    for v in inventari.values():
        senza_fotogrammi(v)                              # quello che le persone hanno addosso non sta sulla carta
    # i contenitori vuoti non sono tesori
    for lv in oggetti:
        solo_i_fotogrammi_che_servono(oggetti[lv])
        for v in oggetti[lv]:
            if v['c'] == 'tesori' and v['o'] in {98, 99, 176, 186, 188, 191, 192} and not v.get('dentro'):
                v['c'] = 'altro'
        compatti = [{k: val for k, val in v.items() if val is not None and k != 'z'} for v in oggetti[lv]]
        with open(os.path.join(OUT, 'oggetti_%d.json' % lv), 'w', encoding='utf-8') as f:
            json.dump(compatti, f, ensure_ascii=False, separators=(',', ':'))

    # --- personaggi -------------------------------------------------------------------
    dial = u6po.read(os.path.join(TRAD, 'dialoghi.po'))
    npc_info = {}
    for letter, k, raw in u6it.converse_items():
        if raw is None:
            continue
        sc = u6conv.parse(u6lib.unpack_converse(raw)[0])
        num, name = sc.npc
        sid = u6it.script_id(letter, k, sc)
        e = dial.get((sid + '|nome', name))
        nome_it = (e.msgstr if e and e.msgstr else name).replace('_', ' ')
        aspetto = ''
        for t in sc.toks:
            if t.kind == 'textstmt' and t.op == 0xf1:
                a = dial.get((sid + '|aspetto', u6it.dec(t.data)))
                aspetto = (a.msgstr if a and a.msgstr else u6it.dec(t.data)).replace('*', '').replace('@', '').strip()
        npc_info.setdefault(num, dict(nome=nome_it, aspetto=aspetto, script=sid))

    sched = rd('SCHEDULE')
    offs = [struct.unpack_from('<H', sched, 2 * i)[0] for i in range(256)]
    total = struct.unpack_from('<H', sched, 512)[0]
    data = sched[514:]
    agende = {}
    for i in range(256):
        if offs[i] >= total:
            continue
        nxt = next((offs[j] for j in range(i + 1, 256) if offs[j] < total), total)
        voci = []
        for s in range(offs[i], nxt):
            b = data[s * 5:s * 5 + 5]
            voci.append([b[0] & 0x1f, b[0] >> 5, b[1], b[2] + ((b[3] & 3) << 8),
                         ((b[3] & 0xfc) >> 2) + ((b[4] & 0xf) << 6), (b[4] & 0xf0) >> 4])
        agende[i] = voci

    personaggi = []
    for i in range(1, 256):
        b1, b2, b3 = objlist[0x100 + 3 * i:0x100 + 3 * i + 3]
        x, y, z = b1 + ((b2 & 3) << 8), ((b2 & 0xfc) >> 2) + ((b3 & 0xf) << 6), (b3 & 0xf0) >> 4
        o1, o2 = objlist[0x400 + 2 * i:0x400 + 2 * i + 2]
        obj_n = o1 + ((o2 & 3) << 8)
        if obj_n == 0 or (x == 0 and y == 0):
            continue
        info = npc_info.get(i)
        tipo = nomi.get(base[obj_n], ('?', '?'))[0] if obj_n < len(base) else '?'
        p = dict(id=i, x=x, y=y, z=z, o=obj_n, tipo=tipo)
        if info:
            p.update(nome=info['nome'], aspetto=info['aspetto'])
        if i in agende:
            p['agenda'] = agende[i]
        if i in inventari:
            p['porta'] = inventari[i]
        personaggi.append(p)
    with open(os.path.join(OUT, 'personaggi.json'), 'w', encoding='utf-8') as f:
        json.dump(personaggi, f, ensure_ascii=False, separators=(',', ':'))

    # --- luoghi ------------------------------------------------------------------------
    luoghi = []
    gruppo = None
    # solo il ramo U6 della scelta finale: la stessa funzione contiene i luoghi di Savage Empire
    sorgente = open(EVENTS, encoding='latin-1').read()
    inizio = sorgente.index('if (alt_code_input_num == 2) { // selected location')
    fine = sorgente.index('NUVIE_GAME_SE', inizio)
    for line in sorgente[inizio:fine].splitlines():
        m = re.search(r'selection == (\d+)\) // (.+)$', line)
        if m:
            if gruppo:               # la destinazione del luogo precedente non e' stata riconosciuta
                sys.exit('luoghi: nessuna destinazione letta per %r in %s' % (gruppo, EVENTS))
            gruppo = m.group(2).strip()
            continue
        # le cifre esadecimali possono essere maiuscole (Despise: "16D 10a 0")
        m = re.search(r'teleport_dest = "([0-9a-fA-F]+) ([0-9a-fA-F]+) ([0-9a-fA-F]+)"', line)
        if m and gruppo:
            x, y, z = (int(v, 16) for v in m.groups())
            nome_it = LUOGHI_IT.get(gruppo, gruppo)
            if gruppo not in LUOGHI_ARRIVO:
                sys.exit('luoghi: manca in LUOGHI_ARRIVO la frase di arrivo per %r' % gruppo)
            luoghi.append(dict(nome=nome_it, en=gruppo, x=x, y=y, z=z, arrivo=LUOGHI_ARRIVO[gruppo]))
            gruppo = None
    if gruppo:
        sys.exit('luoghi: nessuna destinazione letta per %r in %s' % (gruppo, EVENTS))
    visti, unici = set(), []
    for l in luoghi:
        if l['en'] not in visti:
            visti.add(l['en'])
            unici.append(l)
    with open(os.path.join(OUT, 'luoghi.json'), 'w', encoding='utf-8') as f:
        json.dump(unici, f, ensure_ascii=False, separators=(',', ':'))

    # numero oggetto -> nome italiano (singolare, plurale) del primo fotogramma, per il cronista
    with open(os.path.join(OUT, 'nomi_oggetti.json'), 'w', encoding='utf-8') as f:
        json.dump({o: list(nomi.get(t, ('', ''))) for o, t in enumerate(base[:1024])}, f, ensure_ascii=False,
                  separators=(',', ':'))

    with open(os.path.join(OUT, 'categorie.json'), 'w', encoding='utf-8') as f:
        json.dump([[k, t] for k, t, _ in CATEGORIE] + [['altro', 'Altri oggetti']], f, ensure_ascii=False)

    print('oggetti:', {lv: len(v) for lv, v in oggetti.items()}, 'personaggi:', len(personaggi),
          'con nome:', sum(1 for p in personaggi if 'nome' in p), 'luoghi:', len(unici), 'libri:', len(libri))

    # il foglio degli sprite della Mappa, dagli stessi personaggi e oggetti
    tipi_oggetti = {v['o'] for voci in oggetti.values() for v in voci}
    foglio_sprite(personaggi, tipi_oggetti, os.path.dirname(OUT))

    # il cronista riconosce citta' e dungeon dal campo 'en': un nome che qui non c'e' rende
    # irraggiungibili i traguardi "tutte le citta'" e "tutti i dungeon"
    sys.path.insert(0, os.path.dirname(HERE))
    sys.dont_write_bytecode = True       # niente __pycache__ accanto al cronista
    import cronista   # noqa: E402
    mancanti = (cronista.CITTA | cronista.DUNGEON) - {l['en'] for l in unici}
    if mancanti:
        sys.exit('luoghi.json: il cronista cerca luoghi che non ci sono (campo en): %s'
                 % ', '.join(sorted(mancanti)))


LUOGHI_IT = {
    "Buc's Den": "Buccaneer's Den", 'Library': 'Biblioteca', "Sutek's Island": 'Isola di Sutek', 'The Codex': 'Il Codex',
    'Honesty': "Santuario dell'Onestà", 'Compassion': 'Santuario della Compassione', 'Valor': 'Santuario del Valore',
    'Justice': 'Santuario della Giustizia', 'Sacrifice': 'Santuario del Sacrificio', 'Honor': "Santuario dell'Onore",
    'Humility': "Santuario dell'Umiltà", 'Spirituality': 'Santuario della Spiritualità',
    'Hall of Knowledge': 'Sala della Conoscenza', 'Temple of Singularity': 'Tempio della Singolarità',
    'Temple of Kings': 'Tempio dei Re', 'Tomb of Kings': 'Tomba dei Re', 'Hythloth exit': 'Uscita di Hythloth',
    'Shrine of Control': 'Santuario del Controllo', 'Shrine of Passion': 'Santuario della Passione',
    'Shrine of Diligence': 'Santuario della Diligenza', 'Ant Mound': 'Formicaio', "Buc's Cave": 'Grotta dei Bucanieri',
    'Crypts': 'Cripte', 'Cyclops Cave': 'Grotta dei Ciclopi', "Heftimus's": 'Grotta di Heftimus',
    "Hero's Hole": 'Buco degli Eroi', 'Pirate Cave': 'Grotta dei Pirati', 'Sewers': 'Fogne',
    'Spider Cave': 'Grotta dei Ragni', 'Swamp Cave': 'Grotta della Palude', "Iolo's Hut": 'Capanna di Iolo',
    'Lumberjack (Yew)': 'Taglialegna (Yew)', 'Saw Mill (Minoc)': 'Segheria (Minoc)', 'Thieves Guild': 'Gilda dei Ladri',
    'Wisps': 'Fuochi fatui', 'Dagger Island': 'Isola del Pugnale', 'Shipwreck': 'Relitto',
}

# il luogo con la preposizione giusta, per il diario: "Arrivi al Codex", "Conosci Budo alla Gilda
# dei Ladri". Una voce per ogni luogo del menu: un luogo nuovo senza voce ferma la generazione.
LUOGHI_ARRIVO = {
    # citta' e borghi: nomi propri invariati, come nei dialoghi ("a Serpent's Hold", "al Lycaeum")
    'Britain': 'a Britain', 'Trinsic': 'a Trinsic', 'Yew': 'a Yew', 'Minoc': 'a Minoc',
    'Moonglow': 'a Moonglow', 'Jhelom': 'a Jhelom', 'Skara Brae': 'a Skara Brae',
    'New Magincia': 'a New Magincia', "Buc's Den": "a Buccaneer's Den", 'Cove': 'a Cove', 'Paws': 'a Paws',
    "Serpent's Hold": "a Serpent's Hold", 'Empath Abbey': 'a Empath Abbey', 'Lycaeum': 'al Lycaeum',
    'Library': 'alla Biblioteca', "Sutek's Island": "sull'Isola di Sutek", 'Stonegate': 'a Stonegate',
    'The Codex': 'al Codex',
    # santuari delle virtu'
    'Honesty': "al Santuario dell'Onestà", 'Compassion': 'al Santuario della Compassione',
    'Valor': 'al Santuario del Valore', 'Justice': 'al Santuario della Giustizia',
    'Sacrifice': 'al Santuario del Sacrificio', 'Honor': "al Santuario dell'Onore",
    'Humility': "al Santuario dell'Umiltà", 'Spirituality': 'al Santuario della Spiritualità',
    # Terra dei Gargoyle
    'Hall of Knowledge': 'alla Sala della Conoscenza', 'Temple of Singularity': 'al Tempio della Singolarità',
    'Temple of Kings': 'al Tempio dei Re', 'Tomb of Kings': 'alla Tomba dei Re',
    'Hythloth exit': "all'Uscita di Hythloth", 'Shrine of Control': 'al Santuario del Controllo',
    'Shrine of Passion': 'al Santuario della Passione', 'Shrine of Diligence': 'al Santuario della Diligenza',
    # sotterranei e grotte: i sette dungeon restano col loro nome, come nei dialoghi ("a Hythloth")
    'Ant Mound': 'al Formicaio', "Buc's Cave": 'alla Grotta dei Bucanieri', 'Covetous': 'a Covetous',
    'Crypts': 'alle Cripte', 'Cyclops Cave': 'alla Grotta dei Ciclopi', 'Deceit': 'a Deceit',
    'Despise': 'a Despise', 'Destard': 'a Destard', "Heftimus's": 'alla Grotta di Heftimus',
    "Hero's Hole": 'al Buco degli Eroi', 'Hythloth': 'a Hythloth', 'Pirate Cave': 'alla Grotta dei Pirati',
    'Sewers': 'alle Fogne', 'Shame': 'a Shame', 'Spider Cave': 'alla Grotta dei Ragni',
    'Swamp Cave': 'alla Grotta della Palude', 'Wrong': 'a Wrong',
    # altri luoghi
    "Iolo's Hut": 'alla Capanna di Iolo', 'Lumberjack (Yew)': 'a casa del Taglialegna (Yew)',
    'Saw Mill (Minoc)': 'alla Segheria (Minoc)', 'Thieves Guild': 'alla Gilda dei Ladri',
    'Wisps': 'tra i Fuochi fatui', 'Dagger Island': "sull'Isola del Pugnale", 'Shipwreck': 'al Relitto',
    'Phoenix': 'a casa di Phoenix',
}


if __name__ == '__main__':
    if sys.argv[1:2] == ['sprite'] and len(sys.argv) <= 3:
        sprite_da_file(os.path.abspath(sys.argv[2]) if len(sys.argv) == 3 else WEB)
    elif len(sys.argv) == 1:
        main()
    else:
        sys.exit('uso: genera_dati.py            (tutti i dati, poi il foglio degli sprite)\n'
                 '     genera_dati.py sprite [WEB] (solo il foglio degli sprite; WEB di serie ../web)')
