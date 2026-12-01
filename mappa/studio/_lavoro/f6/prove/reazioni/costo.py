import sys, os
sys.path.insert(0, '/data/claude/ultima6/tools'); sys.path.insert(0, '.')
import u6conv, u6it
import reazioni as RZ
cs = u6it.load_charset()
FINE = 'L900:\nL000:\nL001:\nL002:\n    BYE\n'
def misura(txt):
    sc = u6conv.from_listing(txt + FINE)
    return len(u6conv.assemble(sc)) - 1
# come sono usati nella SPEC: (fine, wait, sempre)
USO = {'R01': ('JUMP L900', False, False), 'R02': ('JUMP L900', False, False), 'R03': (None, False, False),
       'R04': ('BYE', False, False), 'R05': ('BYE', False, False), 'R06': ('BYE', False, False), 'R07': ('BYE', False, True),
       'R08': (None, False, False), 'R10': ('JUMP L002', False, False), 'R09': (None, False, False),
       'R17': ('JUMP L900', False, False), 'R18': (None, False, False), 'R19': (None, False, False), 'R21': (None, False, False),
       'R24': ('JUMP L000', True, False), 'R25': ('JUMP L000', True, False), 'R26': ('JUMP L000', True, False), 'R33': ('JUMP L000', True, False)}
tot_it = tot_en = 0
for rid in sorted(RZ.R):
    x = RZ.R[rid]
    fine, wait, sempre = USO.get(rid, (None, True, False))
    blocco = RZ.blk(rid, fine, wait, sempre)
    en = misura(blocco)
    it = en - len(x['en'].encode('latin-1')) + len(u6it.encode(x['it'], cs, rid))
    tot_it += it; tot_en += en
    print(rid, x['sid'], 'involucro', en - len(x['en'].encode('latin-1')), 'totale it', it, 'en', en)
print('spegni', misura(RZ.spegni(40, 2)))
print('totale blocchi it', tot_it, 'en', tot_en)
