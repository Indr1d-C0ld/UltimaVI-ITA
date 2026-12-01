#!/bin/bash
# carica_vecchi.sh (collaudo del codice F6.8, 15/10/2026): salvataggi ScummVM fatti con binari di prima (F6.1) caricati col
# binario di prima della F6.8 (8f9d19113ad2) e con quello nuovo; confronto dei vivo.json. Usa ../motore-b/svm.sh con
# COL_SCRATCH/COL_DISPLAY, tutto in scratch.
export COL_SCRATCH=${COL_SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/col-codice/r2}
export COL_DISPLAY=${COL_DISPLAY:-:83}
S=$COL_SCRATCH; V=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f68/motore-b/svm.sh
PUNTO=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/campagna/punti/04-castello-fine-puntata-1
PR=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove
for sav in $PR/f61/col-scummvm/salvataggi_arrivo/ultima6.00{2,3,4} $PR/f61/fix-rifiniture/svm_salvataggi/ultima6.00{2,3}; do
  slot=${sav##*.}; slot=$((10#$slot)); tag=$(basename $(dirname $sav))_$slot
  for b in prima nuovo; do
    N=v_${tag}_$b
    BIN=$S/bin_$b $V binario > /dev/null
    $V prepara $N $PUNTO > /dev/null
    mkdir -p $S/svm_$N/saves; cp $sav $S/svm_$N/saves/
    $V avvia $N --save-slot=$slot > /dev/null
    W=$S/sito_$N/privato/vivo.json
    for i in $(seq 1 60); do [ -s $W ] && break; sleep 1; done; sleep 4
    $V ferma $N > /dev/null
    echo "$N: vivo $( [ -s $W ] && echo si || echo NO ), errori: $(grep -i -c -E 'error|fail' $S/svm_$N/log.txt 2>/dev/null)"
  done
done
