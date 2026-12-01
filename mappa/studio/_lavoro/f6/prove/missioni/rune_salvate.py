import sys, struct, glob, os
G = sys.argv[1]
oggetti = [int(x) for x in sys.argv[2:]] or [243, 247]
for f in sorted(glob.glob(G + '/SAVEGAME/OBJBLK??')):
    d = open(f, 'rb').read(); n = struct.unpack_from('<H', d, 0)[0]
    radice = []
    for i in range(n):
        st, b0, b1, b2, o1, o2, qty, q = d[2+8*i:10+8*i]
        x = b0 + ((b1 & 3) << 8); y = ((b1 & 0xfc) >> 2) + ((b2 & 0xf) << 6); obj = o1 + ((o2 & 3) << 8)
        if st & 0x18 in (0x10, 0x18): chi = 'inventario di %d' % x; radice.append(x)
        elif st & 0x18 == 0x08:
            par = ((y & 0x3f) << 10) + x; r = radice[par] if par < len(radice) else None
            chi = 'nel contenitore %d (di %s)' % (par, r); radice.append(r)
        else: chi = 'sulla mappa a %d,%d' % (x, y); radice.append(None)
        if obj in oggetti: print(os.path.basename(f), i, obj, hex(st), chi)
d = open(G + '/SAVEGAME/OBJLIST', 'rb').read()
print('karma', d[0x1bf9], ' '.join('%d=%s' % (a, hex(d[0x17f1 + a])) for a in (13, 14, 15, 76)))
