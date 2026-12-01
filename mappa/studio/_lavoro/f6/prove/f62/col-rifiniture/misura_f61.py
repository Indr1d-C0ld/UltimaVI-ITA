"""Collaudo delle rifiniture (F6.2): la misura delle botteghe (../../botteghe/estrai.py con u6interp) sui listati della
F6.1 (prima_f62/mod/converse, copiati da po_f61_prova.sh in SCRATCH/proj) e album.json della F6.1, tutto in SCRATCH:
    SCRATCH=... python3 misura_f61.py    (prima: mkdir SCRATCH/misura/{qui,dati}, interp.py in qui/, i json in dati/)
    python3 ../../interprete/confronta.py SCRATCH/misura/qui/proto.json
Esito del 9/10/2026 (450 s): differenze di sostanza 0, 20 dialoghi cosmetici (Anya e Tiberius con mod e righe)."""
import os, sys, shutil
S = os.environ['SCRATCH']
sys.path.insert(0, S + '/misura/qui')
sys.path.insert(1, '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/botteghe')
import interp  # noqa
import estrai
estrai.QUI = S + '/misura/qui'
estrai.CACHE = S + '/misura/cache'
estrai.MOD = S + '/proj/mod/converse'
estrai.DATI = S + '/misura/dati'
if os.path.isdir(estrai.CACHE):
    shutil.rmtree(estrai.CACHE)
if __name__ == '__main__':
    print('MOD', estrai.MOD, 'SRC', estrai.SRC, 'DATI', estrai.DATI)
    estrai.main()
