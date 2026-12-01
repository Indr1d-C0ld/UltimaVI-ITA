#!/bin/bash
# prova_qualita_scummvm.sh PROVA [N] : la prova sg1/sg2 della F6.1 (f6/prove/f61/rif-interprete/prova_give_scummvm.sh)
# rifatta col binario della F6.5 (D52 a), per la riga «qualita-oggetti» di mappa/manuale/motori.json. Pridgarm col suo
# listato della build vera di oggi (build/ul6, GIVE 64/11 dal portatore: src/converse/A061_Pridgarm.u6s:26), due chiavi
# 64 a Dupre, qualita' 13 e 11, nei due ordini; il bit 2 di Pridgarm acceso (chiave prestata). Una copia del binario
# di scummvm-it in scratch, il salvataggio originale dallo slot 1, ../../prove_dos/scummvm.sh (Xvfb :74, tutto in scratch:
# niente ~/.config, niente ~/.local/share). L'esito in vivo.json: gli oggetti [obj, qualita', quantita', attore,
# impugnato] nell'ordine dell'inventario. Tiene i vivo.json in salvataggi/PROVA_N/ e le schermate in schermate/.
#   sg1: prima la 64/13, poi la 64/11. Col binario dell'8/10 Pridgarm si prendeva la 64/13 (la prima).
#   sg2: prima la 64/11, poi la 64/13.
#   sg3: solo la 64/13, una chiave qualunque: Pridgarm non deve trovarla («Be', dov'e'?») ne' dare karma.
export PROVE_DOS_DISPLAY=${PROVE_DOS_DISPLAY:-:74}
export PROVE_DOS_SCRATCH=${PROVE_DOS_SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f65/registri/svm}
Q=$(cd "$(dirname "$0")" && pwd)
D=$(cd "$Q/../../prove_dos" && pwd)
S=$PROVE_DOS_SCRATCH
P=$1; N=${2:-1}
case $P in
  sg1) M="inv:64@2@0@13 inv:64@2@0@11";;
  sg2) M="inv:64@2@0@11 inv:64@2@0@13";;
  sg3) M="inv:64@2@0@13";;
  *) echo "prova sconosciuta: $P"; exit 1;;
esac
mkdir -p $S $Q/salvataggi/${P}_$N $Q/schermate
[ -x $S/scummvm ] || cp /data/claude/ultima6/scummvm-it/scummvm $S/scummvm
echo "binario $(sha1sum $S/scummvm | cut -c1-12)"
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
