#!/usr/bin/env python3
"""Crea scummvm-it/dati/ultima.dat: l'archivio dati del motore Ultima di ScummVM con
gli script Lua di Ultima VI presi da scummvm-it (quelli modificati per la traduzione)
e il font delle conversazioni con le lettere accentate (U6_accents.bmp/.dat, che il
motore usa solo con le tabelle della traduzione). Accanto copia fonts.dat, i caratteri
dei temi di ScummVM, che servono alle sue finestre (salvataggio, aiuto dei tasti) in
italiano: vedi --themepath in tools/README.md.

  python3 tools/ultima_dat.py [ultima.dat di partenza]
"""
import os
import shutil
import struct
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = os.path.join(ROOT, 'scummvm-it', 'devtools', 'create_ultima', 'files')
OUT = os.path.join(ROOT, 'scummvm-it', 'dati', 'ultima.dat')
FONTS_DAT = os.path.join(ROOT, 'scummvm-it', 'dists', 'engine-data', 'fonts.dat')
CONV_FONT = 'ultima6/images/gumps/fonts/U6'

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u6it  # noqa: E402

# Font delle conversazioni (finestra U7/WOU, pergamena dello stile nuovo, scritte sulla
# mappa): celle 8x8 con contorno nero (0), riempimento chiaro (80) e riflesso (15).
# La é di Origin sta gia' a 0x7c: accento come un blocchetto sopra la lettera, che si
# abbassa di una riga. Qui le altre, con il blocchetto spostato a sinistra (accento grave).
ACCENTED = {
    # lettera: (base, righe della base per le righe 2-7, colonna dell'accento, spostamento a destra)
    'à': ('a', (1, 2, 4, 5, 6, 7), 1, 0),
    'è': ('e', None, 0, 0),          # corpo della é (0x7c)
    'ì': ('i', (2, 3, 4, 5, 6, 7), 0, 1),
    'ò': ('o', (7, 2, 4, 5, 6, 7), 0, 0),    # la riga 7 della o fa da contorno superiore
    'ù': ('u', (1, 2, 4, 5, 6, 7), 0, 0),
}
ACCENT = ((0, 0, 0, 0), (0, 80, 15, 0))


def bmp_cells(data):
    off, = struct.unpack_from('<I', data, 10)
    w, h, _, bpp = struct.unpack_from('<iiHH', data, 18)
    assert (w, abs(h), bpp) == (128, 128, 8), 'font delle conversazioni inatteso'
    return off, h > 0


def glyph(data, code):
    off, bottom_up = bmp_cells(data)
    gx, gy = code % 16 * 8, code // 16 * 8
    rows = []
    for y in range(gy, gy + 8):
        r = (127 - y) if bottom_up else y
        rows.append(list(data[off + r * 128 + gx: off + r * 128 + gx + 8]))
    return rows


def put_glyph(data, code, rows):
    off, bottom_up = bmp_cells(data)
    gx, gy = code % 16 * 8, code // 16 * 8
    for i, row in enumerate(rows):
        r = (127 - (gy + i)) if bottom_up else gy + i
        data[off + r * 128 + gx: off + r * 128 + gx + 8] = bytes(row)


def conv_font_with_accents(bmp, widths):
    bmp, widths = bytearray(bmp), bytearray(widths)
    bg = glyph(bmp, 0)[0][0]                 # colore di sfondo: la cella 0 e' vuota
    charset = u6it.load_charset()
    acute = glyph(bmp, 0x7c)
    for ch, (base, keep, col, shift) in ACCENTED.items():
        code = charset.get(ch)
        if code is None:
            continue
        src = glyph(bmp, ord(base))
        body = acute[2:] if keep is None else [src[k] for k in keep]
        body = [[bg] * shift + r[:8 - shift] for r in body]
        rows = [[bg] * 8, [bg] * 8] + body
        for y, arow in enumerate(ACCENT):
            for x, v in enumerate(arow):
                rows[y][col + x] = v
        for x in range(col, col + 4):        # il blocchetto si chiude sulla riga 2
            rows[2][x] = 0
        put_glyph(bmp, code, rows)
        widths[code] = max(widths[ord(base)] + shift, col + 5)
    return bytes(bmp), bytes(widths)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'scummvm-it', 'dists', 'engine-data', 'ultima.dat')
    if not os.path.isfile(src):
        sys.exit('ultima_dat.py: manca %s: servono i sorgenti di scummvm-it/ (README, «Come si prepara», passo 2)' % src)
    if os.path.exists(OUT) and os.path.samefile(src, OUT):
        sys.exit('ultima_dat.py: la partenza dev\'essere l\'ultima.dat di serie, non %s (lo si rifa\' da li\')' % OUT)
    if not os.path.isdir(FILES):
        sys.exit('ultima_dat.py: manca %s: servono i sorgenti di scummvm-it/ con la patch (README, passo 2)' % FILES)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    replaced = []
    # si scrive accanto e si rinomina alla fine: un errore a meta' non lascia un ultima.dat troncato
    nuovo = OUT + '.nuovo'
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(nuovo, 'w', zipfile.ZIP_DEFLATED) as zout:
        bmp, dat = conv_font_with_accents(zin.read(CONV_FONT + '.bmp'), zin.read(CONV_FONT + '.dat'))
        for info in zin.infolist():
            data = zin.read(info.filename)
            local = os.path.join(FILES, info.filename)
            if info.filename.startswith('ultima6/scripts/') and os.path.isfile(local):
                new = open(local, 'rb').read()
                if new != data:
                    replaced.append(info.filename)
                    data = new
            zout.writestr(info, data)
        zout.writestr(CONV_FONT + '_accents.bmp', bmp)
        zout.writestr(CONV_FONT + '_accents.dat', dat)
    os.replace(nuovo, OUT)
    if os.path.exists(FONTS_DAT):
        shutil.copy(FONTS_DAT, os.path.join(os.path.dirname(OUT), 'fonts.dat'))
    else:
        print('ultima_dat.py: manca %s: le finestre di ScummVM (salvataggio, aiuto dei tasti) useranno i caratteri '
              'di serie, senza tutte le lettere accentate' % FONTS_DAT, file=sys.stderr)
    print('%s: %d file sostituiti %s, font delle conversazioni con le accentate' % (OUT, len(replaced), replaced))


if __name__ == '__main__':
    try:
        main()
    except (zipfile.BadZipFile, KeyError, AssertionError) as e:
        if os.path.exists(OUT + '.nuovo'):
            os.remove(OUT + '.nuovo')
        sys.exit('ultima_dat.py: archivio di partenza inatteso (%s): %s' % (sys.argv[1] if len(sys.argv) > 1 else
                                                                         'ultima.dat di serie', e))
