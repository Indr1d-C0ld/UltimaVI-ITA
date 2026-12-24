"""Pulsanti della creazione del personaggio (VELLUM1.SHP) in italiano.

Lettere ritagliate dai pulsanti originali: riempimento giallo (54), lettera del tasto
rapido in rosso (12), ombra (61) spostata di un pixel, fondo 64.
"""
import u6shp

VELLUM = '../ul6/VELLUM1.SHP'
FILL, KEY, SHADOW, BG = 54, 12, 61, 64
# pulsante: (testo originale, testo italiano); la prima lettera maiuscola rossa resta il tasto
BUTTONS = {1: ('Transfer', 'Trasferisci'), 2: ('New Name', 'Nome'), 3: ('New Sex', 'Sesso'), 4: ('ESC-Abort', 'ESC-Esci'),
           16: ('Continue', 'Continua'), 17: ('<-Done', '<-Fatto'), 18: ('New Portrait', 'Prossimo')}
# pulsanti allargati, in pixel: «Trasferisci» non entrava nei 66 di «Transfer». Si puo' perche' la scena (u6/intro.lua,
# transfer_portrait) lo allinea a destra con gli altri, qualunque larghezza abbia
WIDTH = {1: 84}
# tasto evidenziato in rosso nella scritta italiana: indici dei caratteri
HOTKEY = {1: [0], 2: [0], 3: [0], 4: [0, 1, 2], 16: [0], 17: [0], 18: [0]}


def load(i):
    return u6shp.decode(u6shp.read_lib(VELLUM)[i])


def columns(w, h, raw):
    """Gruppi di colonne con pixel di testo (riempimento o rosso), separati da colonne vuote."""
    cols = [x for x in range(w) if any(raw[y * w + x] in (FILL, KEY) for y in range(h))]
    groups, cur = [], [cols[0]]
    for x in cols[1:]:
        if x == cur[-1] + 1:
            cur.append(x)
        else:
            groups.append(cur)
            cur = [x]
    groups.append(cur)
    return groups


def letters():
    """{carattere: set di (dx, dy) del riempimento}, dalle scritte originali."""
    src = {1: 'Transfer', 2: 'NewName', 3: 'NewSex', 4: 'ESC-Abort', 16: 'Continue', 17: '<-Done', 18: 'NewPortrait'}
    out = {}
    for i, text in src.items():
        w, h, hx, hy, raw = load(i)
        groups = columns(w, h, raw)
        if len(groups) != len(text):
            continue                                   # lettere attaccate: salta il pulsante
        for ch, g in zip(text, groups):
            px = {(x - g[0], y) for y in range(h) for x in g if raw[y * w + x] in (FILL, KEY)}
            out.setdefault(ch, px)
    return out


def draw_art(art, top=4):
    return {(x, top + r) for r, row in enumerate(art.strip('\n').split('\n')) for x, c in enumerate(row) if c == '#'}


ART = {
    'P': (4, '''
#####.
##..##
##..##
#####.
##....
##....
##....
'''),
    'F': (4, '''
######
##....
##....
#####.
##....
##....
##....
'''),
    'c': (6, '''
.####.
##..##
##....
##..##
.####.
'''),
}


def glyph_set():
    g = letters()
    for ch, (top, art) in ART.items():
        g.setdefault(ch, draw_art(art, top))
    return g


def widen(w, h, raw, nw):
    """Il pulsante gia' senza scritta, largo nw: si ripete la colonna di mezzo."""
    m = w // 2
    return b''.join(raw[y * w:y * w + m] + raw[y * w + m:y * w + m + 1] * (nw - w) + raw[y * w + m:(y + 1) * w]
                    for y in range(h))


def render(i, gl):
    w, h, hx, hy, raw = load(i)
    out = bytearray(raw)
    orig_cols = columns(w, h, raw)
    x0 = orig_cols[0][0]
    for y in range(1, h - 2):
        for x in range(2, w - 2):
            if out[y * w + x] in (FILL, KEY, SHADOW, 55):
                out[y * w + x] = BG
    if i in WIDTH:
        out = bytearray(widen(w, h, bytes(out), WIDTH[i]))
        w = WIDTH[i]
    text = BUTTONS[i][1]
    fill = {}
    x = x0
    for n, ch in enumerate(text):
        px = gl[ch]
        width = max(dx for dx, _ in px) + 1
        for dx, y in px:
            fill[(x + dx, y)] = KEY if n in HOTKEY[i] else FILL
        x += width + 1
    if x - 1 > w - 3:
        raise ValueError('pulsante %d: "%s" non ci sta (%d > %d)' % (i, text, x - 1, w - 3))
    for (px, py) in list(fill):
        s = (px - 1, py + 1)
        if s not in fill and out[s[1] * w + s[0]] == BG:
            out[s[1] * w + s[0]] = SHADOW
    for (px, py), v in fill.items():
        out[py * w + px] = v
    return u6shp.encode(w, h, hx, hy, bytes(out))


def vellum_shp():
    items = u6shp.read_lib(VELLUM)
    gl = glyph_set()
    for i in BUTTONS:
        items[i] = render(i, gl)
    return u6shp.write_lib(items)
