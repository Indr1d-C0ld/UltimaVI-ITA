#!/bin/bash
# prova_give_scummvm.sh PROVA [N] : la prova di prova_give.sh in ScummVM (copia del binario di scummvm-it in scratch,
# salvataggio originale dallo slot 1, ../../prove_dos/scummvm.sh). PROVA: sg1 (prima la 64/13, poi la 64/11) o sg2.
# L'esito si legge in vivo.json: gli oggetti della compagnia [obj, qualita', quantita', attore, impugnato] nell'ordine
# dell'inventario (N:misc/live_state.cpp:116-129). Tiene i vivo.json in salvataggi/PROVA_N/ e le schermate.
# ESITO (8/10/2026, binario sha1 4d4fd3d3...): ScummVM non confronta la qualita' in GIVE. sg1 (due volte,
# salvataggi/sg1_1, sg1_2): prima [64,13] e [64,11] a Dupre, dopo resta [64,11], karma 81->88: Pridgarm si e' preso
# la 64/13. sg2 (una volta, sg2_1): resta [64,13], la chiave giusta solo perche' era la prima (N:core/
# converse_interpret.cpp:703-720, N:actors/actor.cpp:846).
export PROVE_DOS_DISPLAY=${PROVE_DOS_DISPLAY:-:74}
export PROVE_DOS_SCRATCH=${PROVE_DOS_SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f61/rif-interprete/dos}
Q=$(cd "$(dirname "$0")" && pwd)
D=$(cd "$Q/../../prove_dos" && pwd)
S=$PROVE_DOS_SCRATCH
P=$1; N=${2:-1}
case $P in
  sg1) M="inv:64@2@0@13 inv:64@2@0@11";;
  sg2) M="inv:64@2@0@11 inv:64@2@0@13";;
  *) echo "prova sconosciuta: $P"; exit 1;;
esac
mkdir -p $S $Q/salvataggi/${P}_$N $Q/schermate
[ -x $S/scummvm ] || cp /data/claude/ultima6/scummvm-it/scummvm $S/scummvm
sha1sum $S/scummvm | cut -c1-12
cd $D
python3 prepara.py $P sav=salvataggi/dopo_gargoyle $M flag:61=0x04 via:64@61 portainv:61 png:61@308,352 stato:61=0 || exit 1
C=$S/svm_$P
./scummvm.sh avvia $P; sleep 12
chiavi() { python3 -c "
import json,sys
d=json.load(open('$C/vivo.json'))
print(sys.argv[1], 'karma', d.get('karma'), 'chiavi 64 della compagnia:', [o for o in d.get('oggetti', d.get('inventario', [])) if o[0]==64])
" "$1"; }
chiavi prima; cp $C/vivo.json $Q/salvataggi/${P}_$N/vivo_prima.json
./scummvm.sh tasti t Right Return sleep:2; ./scummvm.sh shot ${P}_${N}_1 >/dev/null
./scummvm.sh tasti space sleep:1.5 s sleep:2; ./scummvm.sh shot ${P}_${N}_2 >/dev/null
./scummvm.sh tasti space sleep:1.5 space sleep:3
chiavi dopo; cp $C/vivo.json $Q/salvataggi/${P}_$N/vivo_dopo.json
for x in 1 2; do cp $S/shots/${P}_${N}_$x.png $Q/schermate/; done
./scummvm.sh ferma
