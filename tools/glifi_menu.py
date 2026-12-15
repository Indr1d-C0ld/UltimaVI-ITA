"""Lettere gotiche del menu principale (MAINMENU.SHP), ritagliate dalle scritte originali.

Ogni glifo e' una maschera di riempimento piu' il contorno originale, riferita alla
linea di base. Le scritte italiane si ricompongono da questi pezzi.
"""
import u6shp

MENU = '../ul6/MAINMENU.SHP'
# riga: (indice di riempimento, prima riga, ultima riga)
LINES = {0: (14, 5, 21), 1: (33, 26, 42), 2: (34, 46, 62), 3: (35, 67, 85), 4: (36, 87, 109)}
OUTLINE = (24, 18)
# lettera: (riga, x iniziale, x finale)
SOURCE = {
    'I': (0, 59, 71), 'n': (0, 72, 80), 't': (0, 81, 86), 'r': (0, 88, 94), 'o': (0, 96, 102),
    'd': (0, 104, 112), 'u': (0, 113, 120), 'c': (0, 122, 128), 'i': (0, 138, 141),
    'C': (1, 32, 49), 'e': (2, 82, 87), 'T': (2, 17, 39), 'a': (2, 47, 54), 's': (2, 65, 73),
    'f': (2, 75, 81), 'A': (3, 33, 50), 'l': (3, 102, 104), 'g': (3, 122, 130), 'w': (3, 87, 100),
}


def load():
    w, h, hx, hy, raw = u6shp.decode(u6shp.read_lib(MENU)[0])
    return w, h, raw


def baseline(raw, w, line):
    """Ultima riga del riempimento della 'n' (o della 'o') della riga: la linea di base."""
    idx, y0, y1 = LINES[line]
    ref = {0: (72, 80), 1: (58, 64), 2: (55, 63), 3: (79, 85), 4: (78, 86)}[line]
    return max(y for y in range(y0, y1 + 1) for x in range(ref[0], ref[1] + 1) if raw[y * w + x] == idx)


def glyph(raw, w, h, ch):
    """{(dx, dy): 'F' riempimento | indice del contorno}, dy relativo alla linea di base."""
    line, x0, x1 = SOURCE[ch]
    idx, y0, y1 = LINES[line]
    base = baseline(raw, w, line)
    fill = {(x, y) for y in range(max(0, y0 - 3), min(h, y1 + 4)) for x in range(x0, x1 + 1) if raw[y * w + x] == idx}
    g = {}
    for (x, y) in fill:
        g[(x - x0, y - base)] = 'F'
    for (x, y) in fill:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                p = (x + dx, y + dy)
                if p in fill or not (0 <= p[0] < w and 0 <= p[1] < h):
                    continue
                v = raw[p[1] * w + p[0]]
                if v in OUTLINE:
                    g.setdefault((p[0] - x0, p[1] - base), v)
    return g


def show(g):
    xs = [p[0] for p in g]
    ys = [p[1] for p in g]
    rows = []
    for y in range(min(ys), max(ys) + 1):
        rows.append('%3d ' % y + ''.join('#' if g.get((x, y)) == 'F' else ('o' if (x, y) in g else '.')
                                        for x in range(min(xs), max(xs) + 1)))
    return '\n'.join(rows)


def clean(g):
    """Tiene solo le componenti del riempimento collegate alla riga di base (via i
    pezzi delle lettere vicine) e il contorno che le tocca."""
    fill = {p for p, v in g.items() if v == 'F'}
    seen, keep = set(), set()
    for start in fill:
        if start in seen:
            continue
        comp, stack = set(), [start]
        while stack:
            p = stack.pop()
            if p in comp or p not in fill:
                continue
            comp.add(p)
            stack += [(p[0] + dx, p[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        seen |= comp
        if max(y for _, y in comp) >= -4:        # arriva vicino alla linea di base
            keep |= comp
    out = {p: 'F' for p in keep}
    for (x, y) in keep:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if q not in keep and q in g and g[q] != 'F':
                    out[q] = g[q]
    return out


def from_art(art, bottom=0):
    """Glifo disegnato a mano: '#' riempimento, contorno generato (indice 24)."""
    rows = art.strip('\n').split('\n')
    top = bottom - len(rows) + 1
    fill = {(x, top + i) for i, r in enumerate(rows) for x, c in enumerate(r) if c == '#'}
    g = {p: 'F' for p in fill}
    for (x, y) in fill:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if q not in fill:
                    g.setdefault(q, 24)
    return g


def rotate180(g, body_top=-9):
    """La 'd' ruotata di 180 gradi diventa una 'p': il corpo resta sulle stesse righe."""
    xs = [x for x, _ in g]
    w = max(xs) + min(xs)
    return {(w - x, body_top - y): v for (x, y), v in g.items()}


ART = {
    'v': '''
##....##
##....##
##....##
##....##
.##..##.
.##..##.
.##..##.
..####..
..####..
...##...
''',
    'R': '''
.########...
###....###..
##......##..
.#......##..
.##.....##..
.##....##...
.##..###....
.######.....
.##.###.....
.##..###....
.##...##....
.##...###...
.##....##...
.##....###..
####....###.
###......##.
''',
}


def glyphs():
    w, h, raw = load()
    g = {ch: clean(glyph(raw, w, h, ch)) for ch in SOURCE}
    g['p'] = rotate180(g['d'])
    for ch, art in ART.items():
        g[ch] = from_art(art)
    return g


def compose(text, gl, spacing=1, space=6):
    """Posiziona i glifi uno dopo l'altro: {(x, y): valore} con x da 0."""
    out, x = {}, 0
    for ch in text:
        if ch == ' ':
            x += space
            continue
        g = gl[ch]
        fx = [p[0] for p, v in g.items() if v == 'F']
        left = min(fx)
        for (gx, gy), v in g.items():
            p = (x + gx - left, gy)
            if v == 'F' or p not in out:
                out[p] = v
        x += max(fx) - left + 1 + spacing
    return out


def text_mask(raw, w, h, radius=2):
    """Tutti i pixel delle scritte originali: riempimenti, piu' contorni e ombre entro
    `radius` pixel (solo se hanno un indice da contorno)."""
    fills = {idx for idx, _, _ in LINES.values()}
    fill = {(x, y) for y in range(h) for x in range(w) if raw[y * w + x] in fills}
    mask = set(fill)
    for (x, y) in fill:
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                X, Y = x + dx, y + dy
                if 0 <= X < w and 0 <= Y < h and raw[Y * w + X] in OUTLINE:
                    mask.add((X, Y))
    return mask


def erase_all(raw, w, h):
    """Toglie tutte le scritte ricopiando la pietra da punti fuori dalla maschera."""
    mask = text_mask(raw, w, h)
    out = bytearray(raw)
    for (x, y) in sorted(mask):
        for k in (29, -29, 58, -58, 87, -87, 116, -116, 145, -145):
            for dy in (0, 21, -21, 42, -42):
                sx, sy = x + k, y + dy
                if 0 <= sx < w and 0 <= sy < h and (sx, sy) not in mask and raw[sy * w + sx] != 255:
                    out[y * w + x] = raw[sy * w + sx]
                    break
            else:
                continue
            break
    return out


def render_menu(lines_text, gl):
    """Nuova immagine del menu con le scritte date (una per riga)."""
    w, h, raw = load()
    out = erase_all(raw, w, h)
    placed = set()
    for line, text in lines_text.items():
        idx = LINES[line][0]
        base = baseline(raw, w, line)
        comp = compose(text, gl)
        width = max(x for x, _ in comp) + 1
        x0 = (w - width) // 2
        for (x, y), v in comp.items():
            X, Y = x0 + x, base + y
            if 0 <= X < w and 0 <= Y < h and raw[Y * w + X] != 255:
                out[Y * w + X] = idx if v == 'F' else v
                placed.add((X, Y))
    # nessun pixel con un indice di riempimento fuori dalle scritte nuove: lampeggerebbe
    # insieme alla voce evidenziata
    fills = {i for i, _, _ in LINES.values()}
    for y in range(h):
        for x in range(w):
            if out[y * w + x] in fills and (x, y) not in placed:
                out[y * w + x] = out[y * w + x - 1] if x and out[y * w + x - 1] not in fills else 21
    return w, h, bytes(out)


MENU_IT = {0: 'Intro', 1: 'Crea un eroe', 2: 'Trasferisci un eroe', 3: 'Autori', 4: 'Riprendi il viaggio'}


def mainmenu_shp():
    """MAINMENU.SHP con il menu in italiano."""
    w, h, out = render_menu(MENU_IT, glyphs())
    return u6shp.write_lib([u6shp.encode(w, h, 0, 0, out)])
