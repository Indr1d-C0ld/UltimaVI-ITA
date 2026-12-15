"""Collaudo F0: ogni script deve tornare identico al byte, anche passando dal listato."""
import collections
import sys

import u6conv
import u6lib

ORIG = sys.argv[1] if len(sys.argv) > 1 else '../ul6'


def scripts():
    for name in ('CONVERSE.A', 'CONVERSE.B'):
        for k, raw in enumerate(u6lib.read(open('%s/%s' % (ORIG, name), 'rb').read(), 4)):
            if raw is not None:
                yield name, k, u6lib.unpack_converse(raw)[0]


if __name__ == '__main__':
    kinds = collections.Counter()
    fails = []
    n = 0
    for name, k, s in scripts():
        n += 1
        try:
            sc = u6conv.parse(s)
            a = u6conv.assemble(sc)
            b = u6conv.assemble(u6conv.from_listing(u6conv.to_listing(sc)))
            if a != s or b != s:
                fails.append((name, k, 'diverso', a == s, b == s))
            kinds.update(t.kind for t in sc.toks)
        except u6conv.ParseError as e:
            fails.append((name, k, str(e)))
    print(n, 'script,', len(fails), 'falliti')
    for f in fails[:20]:
        print('  ', f)
    print(dict(kinds))
