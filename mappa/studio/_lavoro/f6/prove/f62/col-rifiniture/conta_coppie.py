"""Collaudo delle rifiniture (F6.2): le coppie PNG/bit dell'album contate con bit_accesi() del generatore,
quello della F6.1 (prima_f62) e quello di oggi, su quattro stati dei listati. Non scrive nulla.
    PYTHONPATH=/data/claude/ultima6/tools python3 -B conta_coppie.py
Esito del 9/10/2026: solo src 286; prima della F6.1 (prima_f61) 291; F6.1 (prima_f62) 300; oggi 318 col
generatore della F6.1 e 300 con quello di oggi (che toglie i bit «già detto» delle reazioni)."""
import glob, os, sys, importlib.util
sys.dont_write_bytecode = True
R = '/data/claude/ultima6'
P = R + '/mappa/studio/_lavoro/f6'
def carica(path, nome):
    spec = importlib.util.spec_from_file_location(nome, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
GEN = [(carica(P + '/prima_f62/mappa/strumenti/genera_album.py', 'ga_f61'), 'genera_album F6.1'),
       (carica(R + '/mappa/strumenti/genera_album.py', 'ga_oggi'), 'genera_album oggi')]
src = {os.path.basename(f): f for f in glob.glob(R + '/src/converse/*.u6s')}
for nome, moddir in [('solo src', None), ('prima della F6.1', P + '/prima_f61/mod/converse'),
                     ('F6.1 (prima_f62)', P + '/prima_f62/mod/converse'), ('oggi', R + '/mod/converse')]:
    l = dict(src)
    if moddir:
        l.update({os.path.basename(f): f for f in glob.glob(moddir + '/*.u6s')})
    for g, gn in GEN:
        b = g.bit_accesi(l)
        print('%-20s %-18s coppie %d' % (nome, gn, sum(len(v) for v in b.values())))
