#!/bin/bash
# t.sh azione... : tasti e clic alla finestra di ScummVM su :76 (variante di f6/prove/slot/k.sh con la
# finestra visibile e i clic). Azioni: sleep:N, type:TESTO, click:X,Y (coordinate dello schermo),
# shot:NOME (schermata in $SCRATCH/NOME.png), altrimenti un tasto di xdotool (Return, Escape, ctrl+F5...)
export DISPLAY=:76
S=${SCRATCH:?SCRATCH non impostata}
W=$(xdotool search --onlyvisible --class scummvm | tail -1)
for t in "$@"; do
  case "$t" in
    sleep:*) sleep ${t#sleep:} ;;
    type:*) xdotool type --delay 120 --window $W "${t#type:}" ;;
    click:*) c=${t#click:}; xdotool mousemove ${c%,*} ${c#*,}; sleep 0.2; xdotool click 1; sleep 0.5 ;;
    shot:*) import -window root "$S/${t#shot:}.png" ;;
    *) xdotool key --window $W $t; sleep 0.4 ;;
  esac
done
