"""Librerie a indice di offset (a 16 o 32 bit) usate da Ultima VI."""
import struct

import u6lzw


def read(data, width):
    """Restituisce la lista degli elementi grezzi (None per gli slot vuoti)."""
    fmt = '<I' if width == 4 else '<H'
    i = 0
    while struct.unpack_from(fmt, data, i * width)[0] == 0:
        i += 1
    count = struct.unpack_from(fmt, data, i * width)[0] // width
    offs = [struct.unpack_from(fmt, data, k * width)[0] for k in range(count)]
    items = []
    for k, o in enumerate(offs):
        if o == 0:
            items.append(None)
            continue
        end = next((x for x in offs[k + 1:] if x), len(data))
        items.append(data[o:end])
    return items


def write(items, width):
    fmt = '<I' if width == 4 else '<H'
    pos = len(items) * width
    index, body = [], bytearray()
    for it in items:
        if it is None:
            index.append(0)
            continue
        index.append(pos + len(body))
        body += it
    if pos + len(body) >= 1 << (8 * width):
        raise ValueError('libreria troppo grande per offset a %d bit' % (8 * width))
    return b''.join(struct.pack(fmt, o) for o in index) + bytes(body)


def unpack_converse(raw):
    """Un elemento di CONVERSE.x: 4 byte di lunghezza + LZW, oppure 0 + dati in chiaro."""
    if struct.unpack_from('<I', raw, 0)[0] == 0:
        return raw[4:], False
    return u6lzw.decompress(raw), True


def pack_converse(data, compressed=True):
    return u6lzw.compress(data) if compressed else struct.pack('<I', 0) + data
