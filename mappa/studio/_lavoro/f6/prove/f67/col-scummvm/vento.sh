#!/bin/bash
# vento.sh [BYTE]: il vento sotto terra (F6.7, lavoro motore 1). Lo scenario scenari/vento_sotto.json (compagnia a 83,90,1),
# poi il byte del vento di OBJLIST (0x1bfa) riscritto a BYTE (di serie 0, nord: il banco scrive 0xff sotto terra);
# ScummVM, slot «Salvataggio Originale», schermata della riga del vento e del registro.
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f67/col-scummvm
B=${1:-0}
N=vento_$B
./svm.sh prepara $N "$PWD/scenari/vento_sotto.json" > /dev/null 2>&1 || exit 1
python3 - "$S/g_$N/SAVEGAME/OBJLIST" "$B" <<'PY'
import sys
p, b = sys.argv[1], int(sys.argv[2], 0)
d = bytearray(open(p, 'rb').read())
print('OBJLIST 0x1bfa: %d -> %d' % (d[0x1bfa], b))
d[0x1bfa] = b
open(p, 'wb').write(d)
PY
./svm.sh avvia $N
sleep 8
./svm.sh k shot:$N
convert $S/foto/$N.png -crop 320x30+232+512 +repage -resize 200% $S/foto/c_$N.png
./svm.sh ferma $N
