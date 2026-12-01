#!/bin/bash
# scenario.sh: uno scenario del banco nella ScummVM di prova, con la traccia minuto per minuto (correzioni del motore F6.7,
# fix-motore). Come arrivo.sh, ma con uno scenario qualsiasi.
#   [TURNI=40] [ATTORI="1 13"] [DATI_T=cartella] [BIN=binario] [TASTI="space"] [CHIUDI_DIALOGHI=1] scenario.sh NOME SCENARIO.json STILE
#   [CHIUDI_DIALOGHI=1]: un dialogo che un PNG apre da se' (Finn che chiede l'elemosina) si chiude con «bye» (vivo.json, dialogo)
#   STILE: orig (originale, 320x200), grande (original+_full_map 640x400), nuovo (new 640x400)
# Esito sullo stdout: le righe della traccia in cui uno degli attori si sposta, e le righe «Nuvie: actor» del log.
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f67/fix-motore
N=$1; SC=$2; ST=$3
./svm.sh prepara $N $SC > /dev/null 2>&1 || { echo "prepara $N fallita"; exit 1; }
mkdir -p $S/svm_$N; rm -f $S/svm_$N/extra.ini $S/svm_$N/cfg.ini $S/svm_$N/log.txt
case $ST in
  grande) printf 'video/screen_width=640\nvideo/screen_height=400\nvideo/game_width=640\nvideo/game_height=400\nvideo/game_style=original+_full_map\n' > $S/svm_$N/extra.ini ;;
  nuovo) printf 'video/screen_width=640\nvideo/screen_height=400\nvideo/game_width=640\nvideo/game_height=400\nvideo/game_style=new\n' > $S/svm_$N/extra.ini ;;
esac
DATI=${DATI_T:-$S/dati_traccia} ./svm.sh avvia $N --save-slot=1 -d1 > /dev/null
for i in $(seq 60); do DISPLAY=:92 xdotool search --onlyvisible --class scummvm > /dev/null 2>&1 && break; sleep 1; done
for i in $(seq 60); do grep -q "Keybinder: unsupported action: QUIT_NO_DIALOG" $S/svm_$N/log.txt 2>/dev/null && break; sleep 1; done
sleep 6
dialogo() { python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('dialogo') or 0)" $S/sito_$N/privato/vivo.json 2>/dev/null || echo 0; }
for i in $(seq ${TURNI:-40}); do
  if [ "$CHIUDI_DIALOGHI" = 1 ] && [ "$(dialogo)" != 0 ]; then ./svm.sh k type:bye Return sleep:1 2>/dev/null; fi
  ./svm.sh k ${TASTI:-space} 2>/dev/null
done
sleep 2
./svm.sh k shot:$N 2>/dev/null
./svm.sh ferma $N > /dev/null
echo "== $N: $(basename $SC), stile $ST (attori ${ATTORI:-1 13})"
python3 traccia.py $S/sito_$N/privato/telemetria ${ATTORI:-1 13} --cambi
grep -a "Nuvie: actor" $S/svm_$N/log.txt | sed 's/^/   log: /'
