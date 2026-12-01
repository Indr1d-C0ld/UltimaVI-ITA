#!/bin/bash
# svm_pagine.sh PREFISSO AZIONE... : per ogni azione (tasti di svm.sh k, separati da spazi) i tasti, una pausa e il
# ritaglio della pergamena dei messaggi; alla fine le pergamene in fila in SCRATCH/svm/foto/PREFISSO.png
F=${SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f62/fix-dialoghi}/svm/foto
D=$(dirname "$0")
p=$1; shift; i=0
for a in "$@"; do
  "$D/svm.sh" k $a sleep:1.3 shot:${p}_$i >/dev/null
  convert $F/${p}_$i.png -crop 300x185+535+395 +repage $F/${p}_$i.c.png
  i=$((i+1))
done
convert $(ls $F/${p}_*.c.png | sort -V) +append $F/${p}.png
echo $F/${p}.png
