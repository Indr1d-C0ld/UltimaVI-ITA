#!/usr/bin/env python3
"""Piramide di tessere 256x256 dalle mappe in alta risoluzione di Ultima VI.

Tutti i livelli hanno la stessa scala: allo zoom 6 un tile di gioco e' 16 pixel.
La superficie (1024 tile, 16384 px) va dallo zoom 0 al 6; i livelli sotterranei
(256 tile, 4096 px) dal 2 al 6. Oltre il 6 ingrandisce il browser, a pixel netti.

  genera_tessere.py CARTELLA_MAPPE CARTELLA_USCITA

CARTELLA_MAPPE deve avere u6-map-level-0.png ... u6-map-level-5.png, le mappe intere di ogni livello a un
pixel per pixel di gioco (palette di U6PAL). Nessuno strumento del progetto le produce e le copie usate per le
tessere di oggi non ci sono piu': per questo le tessere (mappa/web/tessere/) sono tracciate nel repository e
questo strumento serve solo a chi ha quelle immagini. Le tessere tracciate restano la fonte da usare.
"""
import os
import sys

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
TILE = 256
MAX_ZOOM = 6


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, optimize=True)


def pyramid(src, out, level):
    full = Image.open(src)
    pal = full.getpalette()
    size = full.size[0]
    zoom, img = MAX_ZOOM, full
    count = 0
    while img.size[0] >= TILE:
        n = img.size[0] // TILE
        for tx in range(n):
            for ty in range(n):
                t = img.crop((tx * TILE, ty * TILE, (tx + 1) * TILE, (ty + 1) * TILE))
                save(t, os.path.join(out, str(level), str(zoom), str(tx), '%d.png' % ty))
                count += 1
        # livello successivo: riduzione di meta' in RGB, poi di nuovo in palette
        half = img.convert('RGB').resize((img.size[0] // 2, img.size[1] // 2), Image.LANCZOS)
        img = half.quantize(palette=_palette_image(pal), dither=Image.Dither.NONE) if pal else half
        zoom -= 1
    print('livello %d: %d px, %d tessere, zoom %d-%d' % (level, size, count, zoom + 1, MAX_ZOOM))


def _palette_image(pal):
    p = Image.new('P', (1, 1))
    p.putpalette(pal)
    return p


def main():
    if len(sys.argv) != 3 or sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    src, out = sys.argv[1], sys.argv[2]
    mancano = [n for n in ('u6-map-level-%d.png' % lv for lv in range(6)) if not os.path.isfile(os.path.join(src, n))]
    if mancano:
        sys.exit('genera_tessere.py: in %s mancano %s (vedi l\'uso: genera_tessere.py --help)' % (src, ', '.join(mancano)))
    for level in range(6):
        pyramid(os.path.join(src, 'u6-map-level-%d.png' % level), out, level)


if __name__ == '__main__':
    main()
