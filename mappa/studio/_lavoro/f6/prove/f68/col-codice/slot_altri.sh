#!/bin/bash
# slot_altri.sh (collaudo del codice F6.8, 15/10/2026): lo slot 1 protetto non blocca gli altri. Binario nuovo sul punto 4
# della campagna: autosalvataggio (slot 0, autosave_period=15), Salva nello slot 2 dalla finestra a elenco, poi lo slot 1
# scelto nella finestra Salva (schermata). Coordinate di ../motore-b/slot.sh (Xvfb 1024x768, finestra a 192,144).
export COL_SCRATCH=${COL_SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/col-codice/r2}
export COL_DISPLAY=${COL_DISPLAY:-:83} DISPLAY=${COL_DISPLAY:-:83}
S=$COL_SCRATCH; V=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f68/motore-b/svm.sh
PUNTO=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/campagna/punti/04-castello-fine-puntata-1
N=${1:-altri}; B=${2:-$S/bin_nuovo}
clic() { xdotool mousemove "$1" "$2" click 1; sleep "${3:-1}"; }
su() { xdotool mousemove 400 300 click --repeat 6 4; sleep 0.5; }
BIN=$B $V binario > /dev/null
$V prepara $N $PUNTO > /dev/null
mkdir -p $S/svm_$N; echo autosave_period=15 > $S/svm_$N/extra.ini
CHOOSER=list $V avvia $N > /dev/null
for i in $(seq 1 60); do grep -q QUIT_NO_DIALOG $S/svm_$N/out.txt 2>/dev/null && break; sleep 1; done; sleep 3
$V k Right Right sleep:25 > /dev/null 2>&1
echo "dopo 25 s: $(ls $S/svm_$N/saves)"
$V k Escape sleep:1.5 click:320,121 sleep:2 > /dev/null 2>&1; su
clic 300 229; $V k shot:${N}_slot2_scelto > /dev/null 2>&1
xdotool type --delay 100 "prova2"; xdotool key Return; sleep 3
echo "dopo Salva nello slot 2: $(ls $S/svm_$N/saves)"
$V k Escape sleep:1.5 click:320,121 sleep:2 > /dev/null 2>&1; su
clic 300 212; $V k shot:${N}_slot1_scelto > /dev/null 2>&1
xdotool key Return; sleep 2; $V k shot:${N}_slot1_invio > /dev/null 2>&1
echo "dopo Invio sullo slot 1: $(ls $S/svm_$N/saves)"
$V ferma $N > /dev/null
grep -i -E 'save|salv|error' $S/svm_$N/log.txt | tail -5
