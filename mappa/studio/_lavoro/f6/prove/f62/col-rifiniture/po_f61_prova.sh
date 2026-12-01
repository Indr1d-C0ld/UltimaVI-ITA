#!/bin/bash
# Collaudo delle rifiniture (F6.2): po_f61.py rifa' le 61 voci della F6.1? In una copia del progetto in scratch
# (tools copiati, src e ul6 in sola lettura, mod/converse e dialoghi.po della F6.1 da prima_f62), con ROOT cambiato:
#   T1 catalogo della F6.1: 0 voci nuove, uscita identica al byte a prima_f62/traduzione/dialoghi.po
#   T2 catalogo di prima della F6.1 (prima_f61): 61 voci nuove, tutte tradotte, uscita identica a prima_f62
# Esito del 9/10/2026: T1 e T2 identici, nessun avviso.
S=${SCRATCH:?SCRATCH=cartella usa e getta}; P=/data/claude/ultima6/mappa/studio/_lavoro/f6
mkdir -p $S/proj/mod $S/proj/traduzione && cd $S/proj || exit 1
[ -d tools ] || { cp -r /data/claude/ultima6/tools tools; rm -rf tools/__pycache__; }
[ -e ul6 ] || ln -s /data/claude/ultima6/ul6 ul6; [ -e src ] || ln -s /data/claude/ultima6/src src
rm -rf mod/converse; cp -r $P/prima_f62/mod/converse mod/converse; cp /data/claude/ultima6/traduzione/charset.tsv traduzione/
sed "s#^ROOT = '/data/claude/ultima6'#ROOT = '$S/proj'#" $P/prove/f61/dialoghi/po_f61.py > $S/po_f61_copia.py
for t in "T1 prima_f62" "T2 prima_f61"; do set -- $t
  cp $P/$2/traduzione/dialoghi.po traduzione/dialoghi.po
  echo "== $1 (catalogo di $2)"; python3 -B $S/po_f61_copia.py $S/$1.po | grep -v '^  +'
  cmp $S/$1.po $P/prima_f62/traduzione/dialoghi.po && echo "$1: identico al catalogo della F6.1"
done
