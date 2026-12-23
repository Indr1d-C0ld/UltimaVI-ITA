#!/usr/bin/env python3
"""Webfont del portale Britannia dai font di gioco di Ultima VI (proposta: da spostare in
mappa/strumenti/ quando lo studio estetico viene approvato). Legge soltanto.

  ul6/U6.CH  + build/ul6/U6.CH   -> u6-carattere.woff2   8x8 a passo fisso (finestra dei messaggi)
  build/ul6/U6.SET               -> u6-racconto.woff2    proporzionale delle scene (intro, finale)
  ul6/U6.CH (meta' alta)         -> u6-rune.woff2        maiuscole = rune, minuscole = gargoyle
  URW Bookman (fonts-urw-base35) -> lettura-*.woff2      carattere di lettura per i testi lunghi

Un pixel del font di gioco = 128 unita', em = 8 pixel = 1024 unita': a 16px ogni pixel
diventa 2 px CSS, a 24px 3 px, a 32px 4 px. Solo multipli di 8 px restano nitidi.
Linea di base sotto la riga 6 (righe 0-6 sopra, riga 7 = discendenti), misurata su A, g, p, y.

Uso: python3 genera_webfont.py USCITA_DIR
"""
import os
import sys

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools import subset

RADICE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, os.path.join(RADICE, 'tools'))
import u6lzw  # noqa: E402

PX = 128            # unita' per pixel
ASC, DESC = 7, 1    # pixel sopra e sotto la linea di base

# lettere accentate della build italiana (traduzione/charset.tsv e tools/u6it.py NARR_CHARSET)
ACCENTI_CH = {'à': 0x5b, 'è': 0x5d, 'é': 0x7c, 'ì': 0x7b, 'ò': 0x5f, 'ù': 0x3d}
ACCENTI_SET = {'à': 0x80, 'è': 0x81, 'é': 0x82, 'ì': 0x83, 'ò': 0x84, 'ù': 0x85}

# accenti delle maiuscole (il gioco non le ha: si disegnano sopra la cella, righe -2 e -1)
GRAVE = [(-2, 0), (-1, 1)]      # (riga, colonna relativa al centro) \
ACUTO = [(-2, 1), (-1, 0)]      # /
MAIUSCOLE = {'À': ('A', GRAVE), 'È': ('E', GRAVE), 'É': ('E', ACUTO), 'Ì': ('I', GRAVE),
             'Ò': ('O', GRAVE), 'Ù': ('U', GRAVE)}

# glifi aggiunti a mano (8 colonne, righe 0-7): tipografia italiana che il font non ha
DISEGNI = {
    '«': ['........', '........', '..#..#..', '.#..#...', '#..#....', '.#..#...', '..#..#..', '........'],
    '»': ['........', '........', '#..#....', '.#..#...', '..#..#..', '.#..#...', '#..#....', '........'],
    '·': ['........', '........', '........', '...##...', '...##...', '........', '........', '........'],
    '…': ['........', '........', '........', '........', '........', '#..#..#.', '#..#..#.', '........'],
    '—': ['........', '........', '........', '........', '########', '........', '........', '........'],
}
# segni con un glifo equivalente gia' presente
ALIAS = {'’': "'", '‘': "'", '“': '"', '”': '"', '–': '-', ' ': ' '}


def contorni(pen, pixel, larghezza_px):
    """pixel = insieme di (x, riga): un rettangolo per ogni tratto orizzontale continuo.
    I rettangoli combaciano sui bordi: a dimensioni multiple di 8 px non si vedono giunture."""
    per_riga = {}
    for x, r in pixel:
        per_riga.setdefault(r, []).append(x)
    for r, xs in per_riga.items():
        xs.sort()
        inizio = prec = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == prec + 1:
                prec = x
                continue
            y0 = (ASC - 1 - r) * PX
            x0, x1 = inizio * PX, (prec + 1) * PX
            pen.moveTo((x0, y0))
            pen.lineTo((x0, y0 + PX))
            pen.lineTo((x1, y0 + PX))
            pen.lineTo((x1, y0))
            pen.closePath()
            if x is not None:
                inizio = prec = x


def costruisci(nome_famiglia, glifi, percorso, stile='Regular'):
    """glifi: {codepoint: (larghezza_px, insieme di pixel)}"""
    ordine = ['.notdef'] + ['u%04X' % cp for cp in sorted(glifi)]
    fb = FontBuilder(8 * PX, isTTF=True)
    fb.setupGlyphOrder(ordine)
    fb.setupCharacterMap({cp: 'u%04X' % cp for cp in glifi})
    disegnati, metriche = {}, {}
    pen = TTGlyphPen(None)
    disegnati['.notdef'] = pen.glyph()
    metriche['.notdef'] = (8 * PX, 0)
    for cp, (w, pixel) in glifi.items():
        pen = TTGlyphPen(None)
        contorni(pen, pixel, w)
        disegnati['u%04X' % cp] = pen.glyph()
        xs = [x for x, _ in pixel]
        metriche['u%04X' % cp] = (w * PX, min(xs) * PX if xs else 0)
    fb.setupGlyf(disegnati)
    fb.setupHorizontalMetrics(metriche)
    fb.setupHorizontalHeader(ascent=ASC * PX, descent=-DESC * PX)
    fb.setupNameTable({'familyName': nome_famiglia, 'styleName': stile})
    # usWin* piu' larghi: gli accenti delle maiuscole escono di due pixel sopra la cella
    fb.setupOS2(sTypoAscender=ASC * PX, sTypoDescender=-DESC * PX, sTypoLineGap=0,
                usWinAscent=(ASC + 2) * PX, usWinDescent=DESC * PX, fsType=0)
    fb.setupPost(isFixedPitch=0)
    fb.font.flavor = 'woff2'
    fb.save(percorso)
    return len(glifi)


def pixel_ch(dati, c):
    g = dati[c * 8:c * 8 + 8]
    return {(x, r) for r in range(8) for x in range(8) if g[r] & (0x80 >> x)}


def pixel_disegno(righe):
    return {(x, r) for r, riga in enumerate(righe) for x, ch in enumerate(riga) if ch == '#'}


def con_accento(base_px, segni):
    xs = [x for x, _ in base_px]
    centro = (min(xs) + max(xs)) // 2
    return set(base_px) | {(centro + dx, r) for r, dx in segni}


def carattere(uscita):
    orig = open(os.path.join(RADICE, 'ul6/U6.CH'), 'rb').read()
    ital = open(os.path.join(RADICE, 'build/ul6/U6.CH'), 'rb').read()
    glifi = {}
    for c in range(0x20, 0x7f):
        if chr(c) in '[]|{_=':          # glifi sacrificati alle accentate: altrove i loro originali
            continue
        glifi[c] = (8, pixel_ch(orig, c))
    for c in '[]_=':                    # nell'originale questi byte hanno ancora il loro segno
        glifi[ord(c)] = (8, pixel_ch(orig, ord(c)))
    glifi[0xb0] = (8, pixel_ch(orig, 0x7b))     # "{" originale = segno di grado
    for ch, b in ACCENTI_CH.items():
        glifi[ord(ch)] = (8, pixel_ch(ital, b))
    for ch, (base, segni) in MAIUSCOLE.items():
        glifi[ord(ch)] = (8, con_accento(pixel_ch(orig, ord(base)), segni))
    for ch, righe in DISEGNI.items():
        glifi[ord(ch)] = (8, pixel_disegno(righe))
    for ch, base in ALIAS.items():
        glifi[ord(ch)] = glifi[ord(base)]
    # simboli dell'interfaccia (0x00-0x1f, 0x7d-0x9f del font) nell'area privata U+E000+byte:
    # U+E001 freccia "continua", U+E005..U+E008 ankh che ruota (msg_scroll.cpp drawCursor)
    for c in list(range(0x00, 0x20)) + list(range(0x7d, 0xa0)):
        glifi[0xE000 + c] = (8, pixel_ch(orig, c))
    return costruisci('U6 Carattere', glifi, os.path.join(uscita, 'u6-carattere.woff2'))


def racconto(uscita):
    d = u6lzw.decompress(open(os.path.join(RADICE, 'build/ul6/U6.SET'), 'rb').read())
    altezza, acceso = d[0], d[2]

    def px(c):
        w = d[4 + c]
        off = d[0x204 + c] * 256 + d[0x104 + c]
        p = d[off:off + w * altezza]
        return w, {(i % w, i // w) for i in range(w * altezza) if p[i] == acceso}

    glifi = {c: px(c) for c in range(0x20, 0x7f)}
    for ch, b in ACCENTI_SET.items():
        glifi[ord(ch)] = px(b)
    for ch, (base, segni) in MAIUSCOLE.items():
        w, p = px(ord(base))
        glifi[ord(ch)] = (w, con_accento(p, segni))
    for ch, righe in DISEGNI.items():
        p = pixel_disegno(righe)
        glifi[ord(ch)] = (max(x for x, _ in p) + 2, p)
    for ch, base in ALIAS.items():
        glifi[ord(ch)] = glifi[ord(base)]
    return costruisci('U6 Racconto', glifi, os.path.join(uscita, 'u6-racconto.woff2'))


def rune(uscita):
    """Come mappa/strumenti/genera_rune.py: il carattere c si scrive col glifo 128+c."""
    orig = open(os.path.join(RADICE, 'ul6/U6.CH'), 'rb').read()
    glifi = {c: (8, pixel_ch(orig, 128 + c)) for c in range(0x21, 0x7f)}
    glifi[0x20] = (8, set())
    return costruisci('U6 Rune', glifi, os.path.join(uscita, 'u6-rune.woff2'))


def lettura(uscita):
    """URW Bookman (Light, LightItalic, Demi) ridotto al latino dell'Europa occidentale."""
    fatti = []
    for sorgente, nome in (('URWBookman-Light.otf', 'lettura.woff2'),
                           ('URWBookman-LightItalic.otf', 'lettura-corsivo.woff2'),
                           ('URWBookman-Demi.otf', 'lettura-nero.woff2')):
        opz = subset.Options()
        opz.flavor = 'woff2'
        opz.layout_features = ['kern', 'liga']
        f = subset.load_font('/usr/share/fonts/opentype/urw-base35/' + sorgente, opz)
        s = subset.Subsetter(opz)
        s.populate(unicodes=list(range(0x20, 0x7f)) + list(range(0xa0, 0x100)) +
                   [0x2013, 0x2014, 0x2018, 0x2019, 0x201c, 0x201d, 0x2026, 0x20ac])
        s.subset(f)
        subset.save_font(f, os.path.join(uscita, nome), opz)
        fatti.append(nome)
    return fatti


def main():
    uscita = sys.argv[1] if len(sys.argv) > 1 else 'font'
    os.makedirs(uscita, exist_ok=True)
    print('U6 Carattere:', carattere(uscita), 'glifi')
    print('U6 Racconto:', racconto(uscita), 'glifi')
    print('U6 Rune:', rune(uscita), 'glifi')
    print('lettura:', ', '.join(lettura(uscita)))
    for f in sorted(os.listdir(uscita)):
        print('  %-26s %6d byte' % (f, os.path.getsize(os.path.join(uscita, f))))


if __name__ == '__main__':
    main()
