#!/bin/bash
# strumento_maiuscole.sh: verifica del codice F6.7 (col-codice), D46 (gli strumenti come l'originale). Nella ScummVM di
# scummvm-it: Usa-liuto (scenario ../m1/scenari/strumento.json: liuto a est dell'Avatar), la nota 1, poi un tasto
# modificatore da solo (Maiuscole sinistro, poi Ctrl, poi Alt nelle tre prove), poi la nota 2 e la lettera l. Se il
# modificatore chiude lo strumento, la 2 non suona (nel registro le note sono 1 sola) e la l apre «Guarda-».
# Schermate in SCRATCH/foto (sm_*.png). Display :83, tutto in SCRATCH.
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f67/col-codice
SC=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f67/m1/scenari/strumento.json
for MOD in Shift_L Control_L Alt_L; do
  N=sm_$MOD
  ./svm.sh prepara $N $SC > /dev/null 2>&1 || { echo "prepara $N fallita"; exit 1; }
  mkdir -p $S/svm_$N; rm -f $S/svm_$N/extra.ini $S/svm_$N/cfg.ini
  ./svm.sh avvia $N > /dev/null
  for i in $(seq 60); do DISPLAY=:83 xdotool search --onlyvisible --class scummvm > /dev/null 2>&1 && break; sleep 1; done
  for i in $(seq 60); do grep -q "Keybinder: unsupported action: QUIT_NO_DIALOG" $S/svm_$N/log.txt 2>/dev/null && break; sleep 1; done
  sleep 6
  ./svm.sh k u sleep:0.5 Right sleep:0.8 1 sleep:0.6 shot:${N}_nota1 $MOD sleep:0.8 shot:${N}_mod 2 sleep:0.8 l sleep:0.8 shot:${N}_l 2>/dev/null
  echo "$MOD: note nel registro: $(grep -h -o '"cosa":"nota","nota":[0-9]' $S/sito_$N/privato/telemetria/SEG-* | sed 's/.*://' | tr '\n' ' ')"
  ./svm.sh k Escape sleep:0.5 2>/dev/null
  ./svm.sh ferma $N > /dev/null
  for f in ${N}_nota1 ${N}_mod ${N}_l; do convert $S/foto/$f.png -crop 300x180+535+400 +repage $S/foto/c_$f.png; done
done
