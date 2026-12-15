"""LZW di Ultima VI: codici 9-12 bit, 0x100 = reset, 0x101 = fine.

Il compressore riproduce al byte quello di Origin (verificato su LOOK.LZD,
LZMAP, LZOBJBLK, LZDNGBLK e sulle 199 conversazioni compresse).
"""
import struct


def decompress(data):
    """Restituisce i byte decompressi; i primi 4 byte sono la lunghezza attesa."""
    usize = struct.unpack_from('<I', data, 0)[0]
    src = data[4:] + b'\0\0'
    total_bits = (len(data) - 4) * 8
    bitpos, nbits = 0, 9
    table = [bytes([i]) for i in range(256)] + [b'', b'']
    out = bytearray()
    prev = None
    while bitpos + nbits <= total_bits:
        b = bitpos >> 3
        chunk = src[b] | (src[b + 1] << 8) | (src[b + 2] << 16)
        code = (chunk >> (bitpos & 7)) & ((1 << nbits) - 1)
        bitpos += nbits
        if code == 0x100:
            del table[258:]
            nbits, prev = 9, None
            continue
        if code == 0x101:
            break
        if prev is None:
            entry = table[code]
        elif code < len(table):
            entry = table[code]
            table.append(prev + entry[:1])
        elif code == len(table):
            entry = prev + prev[:1]
            table.append(entry)
        else:
            raise ValueError('codice LZW non valido %#x' % code)
        out += entry
        prev = entry
        if len(table) >= (1 << nbits) and nbits < 12:
            nbits += 1
    if len(out) != usize:
        raise ValueError('lunghezza %d, attesa %d' % (len(out), usize))
    return bytes(out)


def compress(data):
    codes = []
    nbits = 9

    def fresh():
        return {bytes([i]): i for i in range(256)}

    codes.append((0x100, nbits))
    table, nxt, w = fresh(), 0x102, b''
    for i in range(len(data)):
        c = data[i:i + 1]
        if w + c in table:
            w += c
            continue
        codes.append((table[w], nbits))
        if nxt >= 0x1000:
            # dizionario pieno: Origin azzera PRIMA di inserire la nuova voce
            codes.append((0x100, nbits))
            nbits, table, nxt, w = 9, fresh(), 0x102, c
            continue
        table[w + c] = nxt
        nxt += 1
        w = c
        if nxt - 1 >= (1 << nbits) and nbits < 12:
            nbits += 1
    if w:
        codes.append((table[w], nbits))
    codes.append((0x101, nbits))
    acc = n = 0
    out = bytearray(struct.pack('<I', len(data)))
    for code, width in codes:
        acc |= code << n
        n += width
        while n >= 8:
            out.append(acc & 0xff)
            acc >>= 8
            n -= 8
    if n:
        out.append(acc & 0xff)
    return bytes(out)
