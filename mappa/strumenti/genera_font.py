#!/usr/bin/env python3
"""Webfont (WOFF2) dai font di Ultima VI, per il sito.

  U6 Pergamena  <- U6.CH, meta' bassa (8x8, il font della pergamena dei messaggi)
  U6 Rune       <- U6.CH, meta' alta: maiuscole = rune di Britannia, minuscole = alfabeto gargoyle
                   (il testo in rune va dato in maiuscolo e senza accenti: U6.normalizza(s) da sola
                   mette in minuscolo, quindi U6.normalizza(s).toUpperCase())
  U6 Narrativa  <- U6.SET (font proporzionale WOU delle scene: introduzione, finale)

I caratteri ASCII vengono dai font originali (ul6/); le lettere accentate minuscole dai font
della nostra build (build/ul6/), dove occupano glifi che il gioco non usa (traduzione/charset.tsv
e NARR_CHARSET in tools/u6it.py). Il resto e' preso dai glifi del gioco o disegnato qui, pixel
per pixel, nello stile di ciascun font:
  - maiuscole accentate A E E I O U (grave; E anche acuta): la maiuscola originale con sopra
    l'accento della minuscola della build, alzato di due righe SOPRA la cella (il gioco non le ha);
  - « » · ... (ellissi) e la lineetta lunga; il segno di grado (in U6.CH e' il glifo 0x7b
    dell'originale, in U6 Narrativa e' ridisegnato uguale); l'ordinale º (il grado con una
    barra sotto) e il segno di moltiplicazione × (la x alzata di una riga, centrata come +);
  - in U6 Pergamena i byte 0x7b-0x7e dell'originale non sono { | } ~ ma il grado, la e' acuta di
    Origin e due pezzi di cornice (e la build riusa 0x7b e 0x7c per i' ed e'): | e' la barra
    verticale del gioco (0x17), { } ~ sono disegnati; in U6 Narrativa 0x7e e' l'apice aperto,
    quindi ~ e' disegnato;
  - apici tipografici, trattino medio e spazio non separabile riusano glifi del font.
Simboli dell'interfaccia (glifi di U6.CH che il motore disegna in N:gui/widgets/msg_scroll.cpp,
MsgScroll::drawCursor), in U6 Pergamena e in U6 Narrativa:
  U+2625          l'ankh (primo fotogramma, glifo 0x05)
  U+E000-U+E003   i quattro fotogrammi dell'ankh che gira (glifi 0x05-0x08: cursor_char + 5),
                  per l'animazione CSS a scatti (steps)
  U+E004          la freccia «continua» di fine pagina (glifo 0x01, «down arrow»)
  U+2642, U+2640  maschio e femmina (glifi 0x0b e 0x0c)
Nelle stesse due famiglie anche le frecce U+2190-U+2193 (0x1b 0x18 0x1a 0x19), i triangoli U+25B2
e U+25BC (0x1e 0x1f) e il pallino U+2022 (0x0f), glifi di U6.CH. U6 Rune copre solo i caratteri
stampabili.

Ogni pixel acceso diventa un quadrato del contorno (un rettangolo per ogni tratto orizzontale):
a corpi multipli dell'altezza nativa (8, 16, 24 px...) il testo resta nitido come nel gioco.
La linea di base e' misurata sulle maiuscole (e controllata sui discendenti g j p q y).
Metriche verticali uguali per le tre famiglie e su tutte le piattaforme (hhea = typo = win, con
USE_TYPO_METRICS): 7 pixel sopra la linea di base, piu' 2 per gli accenti delle maiuscole, e 1
sotto. Con line-height: normal una riga vale 10 pixel di gioco (1,25 em: 20 px a 16 px).
Con line-height: 1 (passo di 8 righe, come la finestra dei messaggi) la scatola della riga copre
le righe -1..6 della cella: gli accenti delle maiuscole (riga -2) sporgono di 1 pixel di gioco
sopra e i discendenti g j p q y (riga 7) di 1 sotto. Nei riquadri con overflow: hidden si usa
line-height: normal, oppure un padding di 0,125 em (1 pixel di gioco) sopra e sotto.
Uscita deterministica (data fissa nella tabella head): rigenerando si ottengono gli stessi byte.

Uso: python3 genera_font.py
"""
import os
import sys

try:
    from fontTools.fontBuilder import FontBuilder
    from fontTools.misc.timeTools import timestampFromString
    from fontTools.pens.ttGlyphPen import TTGlyphPen
except ImportError:
    sys.exit('genera_font.py: manca fontTools (sudo apt install python3-fonttools python3-brotli)')

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..', '..')
sys.path.insert(0, os.path.join(RADICE, 'tools'))
import u6lzw    # noqa: E402

USCITA = os.path.join(QUI, '..', 'web', 'assets', 'u6', 'font')
PIXEL = 128                          # unita' per pixel: em = 8 pixel = 1024 unita'
ALTEZZA = 8                          # altezza delle celle di U6.CH e U6.SET
SOPRA_CELLA = 2                      # righe degli accenti delle maiuscole, sopra la riga 0
DATA = timestampFromString('Thu Sep 24 00:00:00 2026')   # fissa: uscita ripetibile
VERSIONE = 'Version 2.000'

# minuscole accentate della build: byte in U6.CH e in U6.SET
ACCENTI_CH = {'à': 0x5b, 'è': 0x5d, 'é': 0x7c, 'ì': 0x7b, 'ò': 0x5f, 'ù': 0x3d}
ACCENTI_SET = {'à': 0x80, 'è': 0x81, 'é': 0x82, 'ì': 0x83, 'ò': 0x84, 'ù': 0x85}
# maiuscola accentata: (maiuscola di base, minuscola della build da cui prendere l'accento)
MAIUSCOLE = {'À': ('A', 'à'), 'È': ('E', 'è'), 'É': ('E', 'é'), 'Ì': ('I', 'ì'),
             'Ò': ('O', 'ò'), 'Ù': ('U', 'ù')}
# glifi di U6.CH con un codice Unicode (codice: glifo), in Pergamena e Narrativa: simboli
# d'interfaccia, frecce, triangoli, pallino
SIMBOLI = {0x2625: 0x05, 0xE000: 0x05, 0xE001: 0x06, 0xE002: 0x07, 0xE003: 0x08,
           0xE004: 0x01, 0x2642: 0x0b, 0x2640: 0x0c,
           0x2190: 0x1b, 0x2191: 0x18, 0x2192: 0x1a, 0x2193: 0x19,
           0x25B2: 0x1e, 0x25BC: 0x1f, 0x2022: 0x0f}
# byte di U6.CH che nell'originale non sono il loro carattere ASCII (0x7b grado, 0x7c e' acuta,
# 0x7d e 0x7e pezzi di cornice): non si copiano come ASCII
NON_ASCII_CH = '{|}~'
# segni che riusano un glifo gia' nel font (carattere: carattere del font)
ALIAS = {'\u2013': '-', '\u00a0': ' '}      # trattino medio, spazio non separabile

# glifi disegnati a mano, righe 0-7 della cella ('#' acceso); la linea di base e' sotto la riga 6
DISEGNI_CH = {           # U6 Pergamena: 8 colonne, a passo fisso
    '{': ['....###.', '...##...', '...##...', '.###....', '...##...', '...##...', '....###.', '........'],
    '}': ['.###....', '...##...', '...##...', '....###.', '...##...', '...##...', '.###....', '........'],
    '~': ['........', '........', '.###.##.', '##.###..', '........', '........', '........', '........'],
    '«': ['........', '........', '..##.##.', '.##.##..', '##.##...', '.##.##..', '..##.##.', '........'],
    '»': ['........', '........', '.##.##..', '..##.##.', '...##.##', '..##.##.', '.##.##..', '........'],
    '·': ['........', '........', '........', '...##...', '...##...', '........', '........', '........'],
    '…': ['........', '........', '........', '........', '........', '##.##.##', '##.##.##', '........'],
    '—': ['........', '........', '........', '########', '........', '........', '........', '........'],
    '×': ['........', '.##..##.', '..####..', '...##...', '..####..', '.##..##.', '........', '........'],
    'º': ['...##...', '..#..#..', '..#..#..', '...##...', '........', '..####..', '........', '........'],
}
DISEGNI_SET = {          # U6 Narrativa: larghezza propria, colonna 0 vuota come nei glifi di U6.SET
    '~': ['........', '........', '..###.##', '.##.###.', '........', '........', '........', '........'],
    '«': ['........', '........', '...##.##', '..##.##.', '.##.##..', '..##.##.', '...##.##', '........'],
    '»': ['........', '........', '.##.##..', '..##.##.', '...##.##', '..##.##.', '.##.##..', '........'],
    '·': ['...', '...', '...', '.##', '.##', '...', '...', '...'],
    '…': ['.........', '.........', '.........', '.........', '.........', '.##.##.##', '.##.##.##', '.........'],
    '—': ['.........', '.........', '.........', '.########', '.........', '.........', '.........', '.........'],
    '°': ['..##.', '.#..#', '.#..#', '..##.', '.....', '.....', '.....', '.....'],
    '×': ['.......', '.##..##', '..####.', '...##..', '..####.', '.##..##', '.......', '.......'],
    'º': ['..##.', '.#..#', '.#..#', '..##.', '.....', '.####', '.....', '.....'],
}
# apici di U6.SET: 0x22 e' l'apice doppio aperto, 0x7f il chiuso; 0x7e il singolo aperto, 0x27 il chiuso
APICI_SET = {'“': 0x22, '”': 0x7f, '‘': 0x7e, '’': 0x27}


def leggi(*percorso):
    return open(os.path.join(RADICE, *percorso), 'rb').read()


# ---------------------------------------------------------------- glifi come insiemi di pixel
# un glifo e' (larghezza in pixel, frozenset di (colonna, riga)); la riga 0 e' la prima della
# cella, le righe negative stanno sopra la cella (accenti delle maiuscole)

def glifo_ch(dati, codice):
    g = dati[codice * 8:codice * 8 + 8]
    return 8, frozenset((x, r) for r in range(8) for x in range(8) if g[r] & (0x80 >> x))


def glifo_wou(dati, codice):
    altezza, acceso = dati[0], dati[2]
    w = dati[4 + codice]
    p = dati[0x204 + codice] * 256 + dati[0x104 + codice]
    return w, frozenset((x, y) for y in range(altezza) for x in range(w) if dati[p + y * w + x] == acceso)


def da_disegno(righe):
    return len(righe[0]), frozenset((x, r) for r, riga in enumerate(righe) for x, c in enumerate(riga) if c == '#')


def specchio(glifo):
    w, px = glifo
    return w, frozenset((w - 1 - x, r) for x, r in px)


def maiuscola_accentata(maiuscola, minuscola):
    """L'accento e' nelle righe 0-1 della minuscola accentata della build: sulla maiuscola va
    alle righe -2 e -1, nelle stesse colonne, cosi' le due forme restano coerenti."""
    w, px = maiuscola
    accento = {(x, r - SOPRA_CELLA) for x, r in minuscola[1] if r < SOPRA_CELLA}
    assert len(accento) == 2 and not any(r < 0 for _, r in px), 'accento inatteso'
    return w, frozenset(px | accento)


def misura_sotto(glifi, nome):
    """Righe sotto la linea di base: le maiuscole finiscono tutte sulla stessa riga, i
    discendenti (g j p q y) esattamente una riga piu' in basso."""
    fondo = {max(r for _, r in glifi[ord(c)][1]) for c in 'ABCDEFGHIJKLMNOPRSTUVWXYZ'}
    assert len(fondo) == 1, '%s: maiuscole su righe diverse %s' % (nome, fondo)
    ultima = fondo.pop()
    for c in 'gjpqy':
        assert max(r for _, r in glifi[ord(c)][1]) == ultima + 1, '%s: discendente di %s' % (nome, c)
    return ALTEZZA - 1 - ultima


# ---------------------------------------------------------------- costruzione del font
def contorno(px, sopra):
    """Un rettangolo per ogni tratto orizzontale di pixel accesi; sopra = righe sopra la base."""
    pen = TTGlyphPen(None)
    righe = {}
    for x, r in px:
        righe.setdefault(r, []).append(x)
    for r in sorted(righe):
        xs = sorted(righe[r])
        inizio = xs[0]
        for i, x in enumerate(xs):
            if i + 1 < len(xs) and xs[i + 1] == x + 1:
                continue
            alto = (sopra - r) * PIXEL
            pen.moveTo((inizio * PIXEL, alto - PIXEL))
            pen.lineTo((inizio * PIXEL, alto))
            pen.lineTo(((x + 1) * PIXEL, alto))
            pen.lineTo(((x + 1) * PIXEL, alto - PIXEL))
            pen.closePath()
            if i + 1 < len(xs):
                inizio = xs[i + 1]
    return pen.glyph()


def costruisci(nome, glifi, sotto, file, passo_fisso):
    """glifi: {codice Unicode: (larghezza, pixel)}. I codici con lo stesso disegno condividono
    un solo glifo. Restituisce (glifi, codici)."""
    sopra = ALTEZZA - sotto
    per_forma = {}
    for cp in sorted(glifi):
        per_forma.setdefault(glifi[cp], 'uni%04X' % cp)
    cmap = {cp: per_forma[glifi[cp]] for cp in glifi}
    nomi = sorted(set(cmap.values()), key=lambda n: int(n[3:], 16))
    fb = FontBuilder(ALTEZZA * PIXEL, isTTF=True)
    fb.font.recalcTimestamp = False
    fb.setupGlyphOrder(['.notdef'] + nomi)
    fb.setupCharacterMap(cmap)
    tabella = {'.notdef': TTGlyphPen(None).glyph()}
    metriche = {'.notdef': (ALTEZZA * PIXEL // 2, 0)}
    for forma, n in per_forma.items():
        w, px = forma
        tabella[n] = contorno(px, sopra)
        metriche[n] = (w * PIXEL, min(x for x, _ in px) * PIXEL if px else 0)
    fb.setupGlyf(tabella)
    fb.setupHorizontalMetrics(metriche)
    ascesa, discesa = (sopra + SOPRA_CELLA) * PIXEL, sotto * PIXEL
    fb.setupHorizontalHeader(ascent=ascesa, descent=-discesa, lineGap=0)
    ps = nome.replace(' ', '') + '-Regular'
    fb.setupNameTable({'familyName': nome, 'styleName': 'Regular', 'fullName': nome,
                       'psName': ps, 'version': VERSIONE, 'uniqueFontIdentifier': ps + ';' + VERSIONE,
                       'description': 'Glifi dei font di Ultima VI (Origin Systems, 1990) per il sito '
                                      'della mod italiana; generato da mappa/strumenti/genera_font.py'})
    fb.setupOS2(version=4, fsType=0, fsSelection=0x00C0,          # REGULAR + USE_TYPO_METRICS
                sTypoAscender=ascesa, sTypoDescender=-discesa, sTypoLineGap=0,
                usWinAscent=ascesa, usWinDescent=discesa,
                sxHeight=5 * PIXEL, sCapHeight=(sopra) * PIXEL,
                usFirstCharIndex=min(cmap), usLastCharIndex=min(max(cmap), 0xFFFF))
    # sottolineatura: un pixel, la riga subito sotto la linea di base
    fb.setupPost(keepGlyphNames=False, isFixedPitch=int(passo_fisso),
                 underlinePosition=0, underlineThickness=PIXEL)
    fb.font['head'].created = fb.font['head'].modified = DATA
    fb.font.flavor = 'woff2'
    fb.save(os.path.join(USCITA, file))
    return len(nomi), len(cmap)


# ---------------------------------------------------------------- le tre famiglie
def comuni(glifi, disegni, u6ch):
    """Aggiunte uguali per Pergamena e Narrativa: disegni, maiuscole accentate, alias, simboli."""
    for c, righe in disegni.items():
        glifi[ord(c)] = da_disegno(righe)
    for m, (base, minuscola) in MAIUSCOLE.items():
        glifi[ord(m)] = maiuscola_accentata(glifi[ord(base)], glifi[ord(minuscola)])
    for c, base in ALIAS.items():
        glifi[ord(c)] = glifi[ord(base)]
    for cp, b in SIMBOLI.items():
        glifi[cp] = glifo_ch(u6ch, b)


def pergamena_e_rune():
    orig, nostra = leggi('ul6', 'U6.CH'), leggi('build', 'ul6', 'U6.CH')
    testo = {c: glifo_ch(orig, c) for c in range(0x20, 0x7f) if chr(c) not in NON_ASCII_CH}
    testo.update({ord(c): glifo_ch(nostra, b) for c, b in ACCENTI_CH.items()})
    testo[0xb0] = glifo_ch(orig, 0x7b)                  # il segno di grado di Origin
    testo[ord('|')] = glifo_ch(orig, 0x17)              # la barra verticale del gioco
    comuni(testo, DISEGNI_CH, orig)
    testo[0x2019] = testo[ord("'")]                     # ' di U6.CH ha gia' la forma chiusa
    testo[0x2018] = specchio(testo[ord("'")])           # = l'accento grave 0x60
    testo[0x201d] = testo[ord('"')]
    testo[0x201c] = specchio(testo[ord('"')])
    sotto = misura_sotto(testo, 'U6.CH')
    n1 = costruisci('U6 Pergamena', testo, sotto, 'u6-pergamena.woff2', True)
    rune = {c: glifo_ch(orig, 0x80 + c) for c in range(0x20, 0x7f)}
    n2 = costruisci('U6 Rune', rune, sotto, 'u6-rune.woff2', True)
    return n1, n2, sotto


def narrativa():
    orig = u6lzw.decompress(leggi('ul6', 'U6.SET'))
    nostra = u6lzw.decompress(leggi('build', 'ul6', 'U6.SET'))
    assert orig[0] == nostra[0] == ALTEZZA
    glifi = {c: glifo_wou(orig, c) for c in range(0x20, 0x7f) if c != 0x7e}   # 0x7e = apice aperto
    glifi.update({ord(c): glifo_wou(nostra, b) for c, b in ACCENTI_SET.items()})
    for c, b in APICI_SET.items():
        glifi[ord(c)] = glifo_wou(orig, b)
    comuni(glifi, DISEGNI_SET, leggi('ul6', 'U6.CH'))
    sotto = misura_sotto(glifi, 'U6.SET')
    return costruisci('U6 Narrativa', glifi, sotto, 'u6-narrativa.woff2', False), sotto


def main():
    if len(sys.argv) > 1:
        sys.exit(__doc__)
    for parti in (('ul6', 'U6.CH'), ('ul6', 'U6.SET'), ('build', 'ul6', 'U6.CH'), ('build', 'ul6', 'U6.SET')):
        if not os.path.isfile(os.path.join(RADICE, *parti)):
            sys.exit('genera_font.py: manca %s: servono il gioco originale (ul6/) e la build (python3 tools/u6it.py '
                     'build)' % '/'.join(parti))
    os.makedirs(USCITA, exist_ok=True)
    (g1, c1), (g2, c2), s1 = pergamena_e_rune()
    (g3, c3), s3 = narrativa()
    for nome, g, c, s, f in (('U6 Pergamena', g1, c1, s1, 'u6-pergamena.woff2'),
                             ('U6 Rune', g2, c2, s1, 'u6-rune.woff2'),
                             ('U6 Narrativa', g3, c3, s3, 'u6-narrativa.woff2')):
        print('%-13s %3d glifi, %3d caratteri, %d riga sotto la base, %s %5d byte'
              % (nome, g, c, s, f, os.path.getsize(os.path.join(USCITA, f))))


if __name__ == '__main__':
    main()
