#!/usr/bin/env python3
"""Ricava dal font di gioco U6.CH i glifi runici e gargoyle (seconda meta', 128 caratteri)
in web/assets/rune.png: griglia 16x8 di glifi 8x8, oro su trasparente.
Nei libri il testo tra < > usa questo font: maiuscole = rune, minuscole = gargoyle."""
import os
import sys

from PIL import Image

QUI = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(QUI, '..', '..', 'ul6', 'U6.CH')
USCITA = os.path.join(QUI, '..', 'web', 'assets', 'rune.png')
ORO = (224, 178, 74, 255)


def main():
    dati = open(sys.argv[1] if len(sys.argv) > 1 else FONT, 'rb').read()
    img = Image.new('RGBA', (16 * 8, 8 * 8), (0, 0, 0, 0))
    for c in range(128):
        glifo = dati[(128 + c) * 8:(129 + c) * 8]
        for y in range(8):
            for x in range(8):
                if glifo[y] & (0x80 >> x):
                    img.putpixel(((c % 16) * 8 + x, (c // 16) * 8 + y), ORO)
    img.save(USCITA, optimize=True)
    print('scritto', os.path.relpath(USCITA))


if __name__ == '__main__':
    main()
