"""Immagini .SHP di Ultima VI: libreria LZW di forme con codifica a righe (U6Shape di Nuvie)."""
import struct

import u6lzw


def read_lib(path):
    d = u6lzw.decompress(open(path, 'rb').read())
    first = struct.unpack_from('<I', d, 4)[0]
    offs = [struct.unpack_from('<I', d, 4 + 4 * i)[0] for i in range((first - 4) // 4)]
    ends = offs[1:] + [len(d)]
    return [d[o:e] for o, e in zip(offs, ends)]


def decode(buf):
    """Restituisce (larghezza, altezza, hotx, hoty, pixel) con 255 = trasparente."""
    w, hotx, hoty, h2 = struct.unpack_from('<4H', buf, 0)
    width, height = w + hotx + 1, hoty + h2 + 1
    raw = bytearray([255] * (width * height))
    p = 8
    while True:
        n = struct.unpack_from('<H', buf, p)[0]
        if n == 0:
            break
        x, y = struct.unpack_from('<2h', buf, p + 2)
        p += 6
        base = (hotx + x) + (hoty + y) * width
        if not n & 1:
            n >>= 1
            raw[base:base + n] = buf[p:p + n]
            p += n
            continue
        n >>= 1
        j = 0
        while j < n:
            m = buf[p]
            p += 1
            cnt = m >> 1
            if m & 1:
                raw[base + j:base + j + cnt] = bytes([buf[p]]) * cnt
                p += 1
            else:
                raw[base + j:base + j + cnt] = buf[p:p + cnt]
                p += cnt
            j += cnt
    return width, height, hotx, hoty, bytes(raw)


def encode(width, height, hotx, hoty, raw):
    """Codifica semplice: una corsa non compressa per ogni tratto opaco di ogni riga."""
    out = bytearray(struct.pack('<4H', width - 1 - hotx, hotx, hoty, height - 1 - hoty))
    for y in range(height):
        x = 0
        while x < width:
            if raw[y * width + x] == 255:
                x += 1
                continue
            start = x
            while x < width and raw[y * width + x] != 255 and x - start < 0x7fff:
                x += 1
            run = raw[y * width + start:y * width + x]
            out += struct.pack('<H2h', len(run) << 1, start - hotx, y - hoty) + run
    out += b'\0\0'
    return bytes(out)


def write_lib(items):
    offs, body, pos = [], bytearray(), 4 + 4 * len(items)
    for it in items:
        offs.append(pos + len(body))
        body += it
    data = struct.pack('<I', 4 + 4 * len(items) + len(body)) + b''.join(struct.pack('<I', o) for o in offs) + body
    return u6lzw.compress(data)


def palette(path, index=0):
    d = open(path, 'rb').read()[index * 768:(index + 1) * 768]
    return [min(255, c * 4) for c in d]
