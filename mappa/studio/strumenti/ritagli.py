#!/usr/bin/env python3
"""Immagini derivate per il portale, dalla grafica gia' estratta (proposta: da unire a
mappa/strumenti/estrai_grafica.py). Legge soltanto il progetto, scrive in USCITA_DIR.

  cornice.png   320x200  la cornice di fiamme di PAPER.BMP senza la finestra dei messaggi:
                         il lato destro in basso e' il lato destro in alto capovolto, il bordo
                         in basso a destra e' quello in basso a sinistra specchiato. Per
                         border-image con taglio 16 (angoli e lati tutti puliti).
  rotolo.png    149x90   la finestra dei messaggi di PAPER.BMP (x 171-319, y 106-195): smusso
                         grigio, filo di fiamma e rullo a destra. Per border-image 13 8 11 5.
  libro.png     144x82   NEWMAGIC.BMP, il fondo del libro degli incantesimi (spell_view.cpp).
  cursore.png   32x32    tessera 365 (mirino) raddoppiata, per il cursore del disegno.
"""
import os
import struct
import sys

from PIL import Image, ImageOps

RADICE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
U6 = os.path.join(RADICE, 'mappa/web/assets/u6')
sys.path.insert(0, os.path.join(RADICE, 'tools'))
import u6lzw  # noqa: E402

PERGAMENA = (0xff, 0xf7, 0xc3, 255)   # U6PAL 0x31


def tavolozza():
    d = open(os.path.join(RADICE, 'ul6/U6PAL'), 'rb').read()
    return [(d[i * 3] * 4 + d[i * 3] // 16, d[i * 3 + 1] * 4 + d[i * 3 + 1] // 16,
             d[i * 3 + 2] * 4 + d[i * 3 + 2] // 16) for i in range(256)]


def cornice(uscita):
    carta = Image.open(os.path.join(U6, 'carta.png')).convert('RGBA')
    c = carta.copy()
    # lato destro, meta' bassa: capovolgo la meta' alta (pulita)
    c.paste(ImageOps.flip(carta.crop((304, 0, 320, 100))), (304, 100))
    # bordo in basso, meta' destra: specchio la meta' sinistra (pulita)
    c.paste(ImageOps.mirror(carta.crop((0, 184, 160, 200))), (160, 184))
    # interno: solo pergamena
    c.paste(Image.new('RGBA', (320 - 32, 200 - 32), PERGAMENA), (16, 16))
    c.save(os.path.join(uscita, 'cornice.png'), optimize=True)


def rotolo(uscita):
    carta = Image.open(os.path.join(U6, 'carta.png')).convert('RGBA')
    r = carta.crop((171, 106, 320, 196))
    # fuori dallo smusso (angoli in alto e in basso a sinistra) c'e' la pergamena dello
    # schermo: la rendo trasparente, cosi' il riquadro si posa su qualunque fondo
    px = r.load()
    for y in range(r.height):
        for x in range(8):
            if px[x, y] == PERGAMENA and (y < 7 or y > r.height - 6):
                px[x, y] = (0, 0, 0, 0)
    r.save(os.path.join(uscita, 'rotolo.png'), optimize=True)


def libro(uscita):
    pal = tavolozza()
    d = u6lzw.decompress(open(os.path.join(RADICE, 'ul6/NEWMAGIC.BMP'), 'rb').read())
    w, h = struct.unpack_from('<2H', d, 0)
    img = Image.new('RGBA', (w, h))
    img.putdata([(0, 0, 0, 0) if p == 0xff else pal[p] + (255,) for p in d[4:4 + w * h]])
    img.save(os.path.join(uscita, 'libro.png'), optimize=True)


def cursore(uscita):
    t = Image.open(os.path.join(U6, 'tessere.png'))
    n = 365
    m = t.crop(((n % 64) * 16, (n // 64) * 16, (n % 64) * 16 + 16, (n // 64) * 16 + 16))
    m.resize((32, 32), Image.NEAREST).save(os.path.join(uscita, 'cursore.png'), optimize=True)


def main():
    uscita = sys.argv[1] if len(sys.argv) > 1 else 'img'
    os.makedirs(uscita, exist_ok=True)
    for f in (cornice, rotolo, libro, cursore):
        f(uscita)
    for f in sorted(os.listdir(uscita)):
        im = Image.open(os.path.join(uscita, f))
        print('  %-14s %dx%d' % (f, im.width, im.height))


if __name__ == '__main__':
    main()
