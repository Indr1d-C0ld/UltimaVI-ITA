#!/bin/bash
# svm_k.sh tasto... : tasti alla finestra di ScummVM su :71 (sleep:N aspetta, type:TESTO scrive)
export DISPLAY=${DISPLAY_F61:-:71}
W=$(xdotool search --class scummvm | head -1)
xdotool windowfocus --sync $W 2>/dev/null
for t in "$@"; do
  case "$t" in
    sleep:*) sleep ${t#sleep:} ;;
    type:*) xdotool type --delay 120 --window $W "${t#type:}" ;;
    *) xdotool keydown --window $W $t; sleep 0.08; xdotool keyup --window $W $t; sleep 0.3 ;;
  esac
done
