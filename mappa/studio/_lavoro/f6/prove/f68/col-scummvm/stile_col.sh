#!/bin/bash
# stile_col.sh: collaudo ScummVM della F6.8 (15/10/2026): la pergamena dello stile nuovo in italiano, lo stile originale
# invariato, la finestra di testo (libro lungo e cartello con use_text_gumps), Maiuscole da sola e l'aiuto dei tasti.
# Scenari di ../motore-a/scenari (punto 3: sfera.json; punto 1: libro.json, cartello.json). Con VER=nuovo (di serie:
# la copia di scummvm-it/scummvm, a9b258e800a7) o VER=f67 (SCRATCH/scummvm_f67, 8f9d19113ad2, la chiusura della F6.7).
# Schermate in SCRATCH/foto/st_<caso>_<VER>_*.png; w_* sono i ritagli della finestra del gioco, c_* della pergamena.
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/col-scummvm
SC=$PWD/../motore-a/scenari
F=$S/foto
export DISPLAY=:82
k() { ./svm.sh k "$@" 2>&1 | grep -v -e XGetInputFocus -e 'X Error' -e 'Major opcode' -e 'Resource id' -e 'Serial number' -e 'Current serial' -e 'Failed request'; }
rit() { for f in "$@"; do convert $F/$f.png -crop 640x400+192+184 +repage $F/w_$f.png; done; }
pergamena() { for f in "$@"; do convert $F/$f.png -crop 300x190+535+395 +repage $F/c_$f.png; done; }
int45() { python3 -c "
p='$S/g_$1/SAVEGAME/OBJLIST'; d=bytearray(open(p,'rb').read()); d[0xb00+1]=45; open(p,'wb').write(d)"; }
campo_vivo() { python3 -c "import json;print(json.load(open('$S/sito_$1/privato/vivo.json')).get('$2'))"; }
binario() { if [ "$V" = f67 ]; then BIN=$S/scummvm_f67 ./svm.sh binario > /dev/null; else ./svm.sh binario > /dev/null; fi; }
prepara() { ./svm.sh prepara_sc $1 "$2" > /dev/null || { echo "prepara $1 fallita"; exit 1; }
  mkdir -p $S/svm_$1; rm -f $S/svm_$1/extra.ini $S/svm_$1/cfg.ini; [ -n "$3" ] && printf '%s\n' "$3" > $S/svm_$1/extra.ini; return 0; }
avvia() { ./svm.sh avvia $1 > /dev/null
  for i in $(seq 1 60); do grep -q QUIT_NO_DIALOG $S/svm_$1/out.txt 2>/dev/null && break; sleep 1; done; sleep 3
  [ "$(campo_vivo $1 combattimento)" = 1 ] && k b sleep:1.2; return 0; }
ferma() { ./svm.sh ferma $1 > /dev/null; }
tieni() { local W; W=$(xdotool search --onlyvisible --class scummvm | tail -1); xdotool windowfocus --sync $W 2>/dev/null
  xdotool keydown --window $W $1; sleep $2; xdotool keyup --window $W $1; sleep 0.4; }
stile() { # NOME game_style
  local N=st_$1_$V
  prepara $N $SC/sfera.json "video/screen_width=640
video/screen_height=400
video/game_width=640
video/game_height=400
video/game_style=$2"; int45 $N
  avvia $N
  k w sleep:0.7 shot:${N}_w Escape sleep:0.6 shot:${N}_w_esc
  k u sleep:0.5 shot:${N}_usa Right sleep:1 shot:${N}_sfera Return sleep:1.5 shot:${N}_occhio Escape sleep:0.6 shot:${N}_fatto
  k l sleep:0.5 shot:${N}_guarda Escape sleep:0.6 shot:${N}_guarda_esc
  k t sleep:0.5 Escape sleep:0.4 g sleep:0.5 Escape sleep:0.4 m sleep:0.5 Escape sleep:0.4 a sleep:0.5 Escape sleep:0.4 d sleep:0.5 Escape sleep:0.6 shot:${N}_altri
  rit ${N}_w ${N}_w_esc ${N}_usa ${N}_sfera ${N}_occhio ${N}_fatto ${N}_guarda ${N}_guarda_esc ${N}_altri
  ferma $N
}
caso_nuovo() { stile nuovo new; }
caso_originale() { stile originale original; }
caso_libro() {
  local N=st_libro_$V
  prepara $N $SC/libro.json "general/use_text_gumps=yes"; avvia $N
  k l sleep:0.4 Up Return sleep:1.2 shot:${N}_aperto Shift_L sleep:0.5 Control_L sleep:0.5 Alt_L sleep:0.8 shot:${N}_mod
  tieni Down 1.5; sleep 0.5; k shot:${N}_giu Home sleep:0.5; tieni Return 1.5; sleep 0.5; k shot:${N}_invio
  k Return sleep:0.6 shot:${N}_invio2 Escape sleep:0.8 shot:${N}_chiuso
  rit ${N}_aperto ${N}_mod ${N}_giu ${N}_invio ${N}_invio2 ${N}_chiuso; ferma $N
}
caso_cartello() {
  local N=st_cartello_$V
  prepara $N $SC/cartello.json "general/use_text_gumps=yes"; avvia $N
  k l sleep:0.4 Up sleep:0.4; tieni Return 1.5; sleep 0.5; k shot:${N}_invio Shift_L sleep:0.5 Alt_L sleep:0.8 shot:${N}_mod a sleep:0.8 shot:${N}_chiuso
  rit ${N}_invio ${N}_mod ${N}_chiuso; ferma $N
}
caso_maiuscole() {
  local N=st_maiuscole_$V
  prepara $N $SC/cartello.json; avvia $N
  k Shift_L sleep:0.6 shot:${N}_mod l sleep:0.4 Shift_L sleep:0.4 Up sleep:0.4 Return sleep:1 shot:${N}_guarda
  pergamena ${N}_mod ${N}_guarda; ferma $N
}
caso_aiuto() {
  local N=st_aiuto_$V W
  prepara $N $SC/cartello.json; avvia $N
  k h sleep:1.5 shot:${N}_1
  W=$(xdotool search --onlyvisible --class scummvm | tail -1)
  xdotool mousemove --window $W 300 200; sleep 0.3; for i in $(seq 1 7); do xdotool click 5; sleep 0.1; done; sleep 0.6
  k shot:${N}_2 Escape sleep:0.6
  for f in ${N}_1 ${N}_2; do convert $F/$f.png -crop 640x480+192+144 +repage $F/w_$f.png; done; ferma $N
}
for c in ${*:-nuovo originale libro cartello maiuscole aiuto}; do
  for V in ${VER:-nuovo f67}; do binario; echo "== $c $V $(sha1sum $S/scummvm | cut -c1-12)"; caso_$c; done
done
./svm.sh binario > /dev/null
