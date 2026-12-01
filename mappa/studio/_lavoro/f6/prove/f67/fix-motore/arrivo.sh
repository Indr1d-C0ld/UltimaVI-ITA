#!/bin/bash
# arrivo.sh: la regola d'arrivo (D40) dopo le correzioni del motore F6.7 (fix-motore). Copia di ../col-codice/arrivo_grande.sh
# (verifica del codice): il caso «trinsic» di ../m1/arrivo.py (12 luglio, 5º giorno, Taynith da Trinsic alla voce
# [20, 5] di Paws, 405,587), con la compagnia ferma dove si vuole e lo stile scelto. Traccia minuto per minuto con
# dat_traccia.py (copia di ultima.dat in DATI_T), TURNI turni con la barra spaziatrice, poi traccia.py.
#   [ORA=19:50] [TURNI=42] [ATTORI="1 136"] [DATI_T=cartella] [BIN=binario] [TPOS=x,y] arrivo.sh NOME X Y STILE
#   (TPOS: Taynith messa li', invece che al posto dell'agenda)
#   STILE: orig (originale, 320x200), grande (original+_full_map 640x400), nuovo (new 640x400)
# Esito sullo stdout. Tutto in SCRATCH (svm.sh di questa cartella), display :92. Il log del motore con -d1 (le righe
# «Nuvie: actor ...» di Actor::walk_in_to_schedule) in SCRATCH/svm_NOME/log.txt.
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f67/fix-motore
N=$1; X=$2; Y=$3; ST=$4
mkdir -p $S/scenari
cat > $S/scenari/$N.json <<EOF
{"descrizione": "correzioni F6.7: arrivo di Taynith, compagnia a $X,$Y, stile $ST", "ora": "${ORA:-19:50}", "giorno": 12, "mese": 7,
 "compagnia": {"pos": [$X, $Y, 0], "formazione": [[0, 0], [1, 0], [2, 0], [3, 0]]},
 "png": [{"attore": "Taynith"${TPOS:+, \"pos\": [$TPOS, 0]}}, {"attore": "Thindle"}, {"attore": 110}]}
EOF
./svm.sh prepara $N $S/scenari/$N.json > /dev/null 2>&1 || { echo "prepara $N fallita"; exit 1; }
mkdir -p $S/svm_$N; rm -f $S/svm_$N/extra.ini $S/svm_$N/cfg.ini $S/svm_$N/log.txt
case $ST in
  grande) printf 'video/screen_width=640\nvideo/screen_height=400\nvideo/game_width=640\nvideo/game_height=400\nvideo/game_style=original+_full_map\n' > $S/svm_$N/extra.ini ;;
  nuovo) printf 'video/screen_width=640\nvideo/screen_height=400\nvideo/game_width=640\nvideo/game_height=400\nvideo/game_style=new\n' > $S/svm_$N/extra.ini ;;
esac
DATI=${DATI_T:-$S/dati_traccia} ./svm.sh avvia $N --save-slot=1 -d1 > /dev/null
# la finestra, poi il caricamento del salvataggio (la riga «Running» nel log e qualche secondo)
for i in $(seq 60); do DISPLAY=:92 xdotool search --onlyvisible --class scummvm > /dev/null 2>&1 && break; sleep 1; done
for i in $(seq 60); do grep -q "Keybinder: unsupported action: QUIT_NO_DIALOG" $S/svm_$N/log.txt 2>/dev/null && break; sleep 1; done
sleep 6
for i in $(seq ${TURNI:-42}); do ./svm.sh k space 2>/dev/null; done
sleep 2
./svm.sh k shot:$N 2>/dev/null
./svm.sh ferma $N > /dev/null
echo "== $N: compagnia a $X,$Y, stile $ST, partenza ${ORA:-19:50} (attori ${ATTORI:-1 136})"
python3 traccia.py $S/sito_$N/privato/telemetria ${ATTORI:-1 136} --cambi
grep -a "Nuvie: actor" $S/svm_$N/log.txt | sed 's/^/   log: /'
