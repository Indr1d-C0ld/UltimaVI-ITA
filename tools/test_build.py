"""Collaudo di build: traduzioni e modifiche finte in una cartella temporanea.

Vuole ul6/ (il gioco originale) e src/converse/ (i listati, li scrive «python3 tools/u6it.py extract»).
Si lancia da dove si vuole; esce con 0 solo se tutti i controlli tornano.
"""
import os
import re
import shutil
import sys
import tempfile

import u6conv
import u6it
import u6lib
import u6lzw
import u6po

try:
    u6it.controlla_originale()
except u6it.BuildError as e:
    sys.exit('test_build.py: %s' % e)
if not os.path.isfile(os.path.join(u6it.SRC, 'converse', 'A007_Geoffrey.u6s')):
    sys.exit('test_build.py: mancano i listati in %s: prima «python3 tools/u6it.py extract»'
             % os.path.join(u6it.SRC, 'converse'))

tmp = tempfile.mkdtemp()
u6it.TRAD = os.path.join(tmp, 'traduzione')
u6it.MOD = os.path.join(tmp, 'mod')
os.makedirs(u6it.TRAD)
os.makedirs(os.path.join(u6it.MOD, 'converse'))

E = u6po.Entry
u6po.write(os.path.join(u6it.TRAD, 'dialoghi.po'), [
    E('A007_Geoffrey', '"Thou hadst best speak to Lord British before aught else."\n',
      '"Fareste meglio a parlare con Lord British, prima di ogni altra cosa. E\' cosi\' che si fa, credetemi."\n'),
    E('A007_Geoffrey|aspetto', 'a tall, handsome man.', 'un uomo alto e di bell\'aspetto.'),
    E('A005_Lord_British|parole', 'name', 'nome'),
])
u6po.write(os.path.join(u6it.TRAD, 'oggetti.po'), [E('oggetto', 'arrow\\s', 'frecci/a\\e')])
u6po.write(os.path.join(u6it.TRAD, 'libri.po'), [E('libro 002', 'A monolith.', 'Un monolito, lungo e misterioso.')])

# modifica di logica: Geoffrey dice una riga in piu' all'inizio
lst = open(os.path.join(u6it.SRC, 'converse', 'A007_Geoffrey.u6s'), encoding='latin-1').read()
lst = lst.replace('    SCONVERSE\n', '    SCONVERSE\n    TEXT "Riga aggiunta dal mod.\\n"\n', 1)
open(os.path.join(u6it.MOD, 'converse', 'A007_Geoffrey.u6s'), 'w', encoding='latin-1').write(lst)

files, warn = u6it.build_all({})
assert not warn, warn

ok = []
items = u6lib.read(files['CONVERSE.A'], 4)
geo = u6conv.parse(u6lib.unpack_converse(items[7])[0])
texts = [t.data for t in geo.toks if t.kind in ('text', 'textstmt')]
ok.append(b'un uomo alto e di bell\'aspetto.' in texts)
ok.append(any(b'Fareste meglio' in t for t in texts))
ok.append(texts.count(b'Riga aggiunta dal mod.\n') == 1)
lb = u6conv.parse(u6lib.unpack_converse(items[5])[0])
ok.append(any(t.kind == 'textstmt' and t.op == 0xef and t.data == b'nome' for t in lb.toks))
# tutti gli altri script invariati
orig = u6lib.read(u6it.rd('CONVERSE.A'), 4)
ok.append(all(a == b for k, (a, b) in enumerate(zip(orig, items)) if k not in (5, 7)))
ok.append(b'frecci/a\\e' in u6lzw.decompress(files['LOOK.LZD']))
ok.append(u6lib.read(files['BOOK.DAT'], 2)[2] == b'Un monolito, lungo e misterioso.\0')
# i programmi dell'originale non si ricostruiscono
ok.append(not any(n.endswith('.EXE') for n in files))

# i vincoli devono scattare
u6po.write(os.path.join(u6it.TRAD, 'libri.po'), [E('libro 002', 'A monolith.', 'Un monolito più alto.')])
try:
    u6it.build_all({})
    ok.append(False)
except u6it.BuildError:
    ok.append(True)
ok.append(u6it.build_all({'ù': 0x5b})[0]['BOOK.DAT'].find(b'Un monolito pi[ alto.') > 0)

u6po.write(os.path.join(u6it.TRAD, 'libri.po'), [])
# le accentate della mappa reale arrivano nei dialoghi come byte stampabili
u6po.write(os.path.join(u6it.TRAD, 'dialoghi.po'), [E('A007_Geoffrey|aspetto', 'a tall, handsome man.', 'città è perché così però più')])
real = {'à': 0x5b, 'è': 0x5d, 'é': 0x7c, 'ì': 0x7b, 'ò': 0x5f, 'ù': 0x3d}
files, _ = u6it.build_all(real)
geo = u6conv.parse(u6lib.unpack_converse(u6lib.read(files['CONVERSE.A'], 4)[7])[0])
ok.append(any(t.kind == 'textstmt' and t.data == b'citt[ ] perch| cos{ per_ pi=' for t in geo.toks))

# scene: la traduzione di un passaggio di narrazione.po arriva nella tabella u6it_cut.tab, intera
# e sul primo frammento (gli altri vuoti), anche con \x7f al posto di %c; i segnaposto devono essere quelli
# dell'originale, nello stesso ordine.
u6po.write(os.path.join(u6it.TRAD, 'dialoghi.po'), [])
NARR = os.path.join(u6it.TRAD, 'narrazione.po')


def gruppo(name, off0):
    g = next(g for g in u6it.narrative_groups(name) if g[0][0] == off0)
    return g, u6it.group_ctxt(name, g), u6it.dec(b''.join(t for _, t in g))


DRAGO = ('"Il vostro Signore crede a torto d\'aver ucciso un drago: avete la prova che fu la vostra '
         'lancia. Voi A) con Onestà reclamate la preda; o B) con Umiltà gli lasciate il vanto?%c')
gd, cd, md = gruppo('U.EXE', 0x18537)
u6po.write(NARR, [E(cd, md, DRAGO)])
_, scene = u6it.scummvm_tables({})
atteso = u6it.encode(DRAGO, u6it.NARR_CHARSET, 'drago').replace(b'%c', b'\x7f')
ok.append(scene.get(md.encode('latin-1').replace(b'%c', b'\x7f')) == atteso)
ok.append(scene.get(gd[0][1]) == u6it.encode(DRAGO, u6it.NARR_CHARSET, 'drago')
          and all(scene.get(t.replace(b'%c', b'\x7f')) == b'' for _, t in gd[1:]))
for sbagliato in (DRAGO.replace('vanto?%c', 'vanto?'), DRAGO.replace('vanto?', 'vanto al 100% sicuro?')):
    u6po.write(NARR, [E(cd, md, sbagliato)])
    try:
        u6it.scummvm_tables({})
        ok.append(False)
    except u6it.BuildError as e:
        ok.append('segnaposto' in str(e))
u6po.write(NARR, [])

shutil.rmtree(tmp)  # /tmp e' un tmpfs piccolo: niente cartelle lasciate a ogni collaudo
print('controlli:', ok)
print('TUTTO OK' if all(ok) else 'FALLITO')
sys.exit(0 if all(ok) else 1)
