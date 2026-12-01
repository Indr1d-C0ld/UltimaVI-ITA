#!/bin/bash
# prove.sh: le prove nel gioco del lavoro motore A della F6.8 (rifiniture del motore, 14/10/2026), con svm.sh di
# questa cartella (display :73, tutto in SCRATCH). Ogni caso gira col binario scelto: VER=prima (la ScummVM di
# prima, copiata in SCRATCH/scummvm_prima, sha1 8f9d19113ad2), VER=dopo (scummvm-it/scummvm di questo lavoro) o
# VER=pulito (SCRATCH/scummvm_albero_pulito, compilato da git archive v2.9.0 piu' tools/scummvm-it.patch).
# Schermate in SCRATCH/foto/<caso>_<VER>_*.png; gli esiti a video (vivo.json, telemetria).
# Sulla riga di comando i casi (di serie tutti), ognuno coi due binari se VER non e' dato:
#   fentrissa      (punto 4) la colletta di Fentrissa per una nave da 350 che non basta: Avatar 100, Dupre 100,
#                  Shamino 0, Iolo 50 (scenari/fentrissa.json = f66/col-listino/scenari/cl_fentrissa.json), col
#                  listato originale (una copia di build/ul6, che ha CONVERSE.B di prima del listato della mod)
#   fentrissa_mod  lo stesso con SCRATCH/ul6 (u6it.py build --out), cioe' col listato mod/converse/B022 di oggi
#   nuovo          (punto 3) stile nuovo (video/game_style=new, 640x400): W, Esc; la sfera (Usa-), Invio, Esc (Fatto)
#   originale      (punto 3) gli stessi tasti nello stile originale: la pergamena dev'essere uguale coi due binari
#   libro          (punto 1) use_text_gumps: il libro lungo; Maiuscole, Ctrl, Alt da soli; Giu' e PagGiu' tenuti;
#                  Invio tenuto; Esc (come f67/fix-motore/tasti.sh, caso libro_tasti)
#   cartello       (punto 1) use_text_gumps: il cartello con Invio tenuto, Maiuscole e Alt da soli, poi «a»
#   maiuscole      (punto 1) Maiuscole da sola nel modo normale e dentro Guarda
#   aiuto          (punto 1) l'aiuto dei tasti (H), in cima e scorso
cd "$(dirname "$0")"
QUI=$PWD
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/motore-a
F=$S/foto
mkdir -p $F
export DISPLAY=:73
k() { ./svm.sh k "$@" 2>&1 | grep -v -e XGetInputFocus -e 'X Error' -e 'Major opcode' -e 'Resource id' -e 'Serial number' -e 'Current serial'; }
avanti() { local a=(); for i in $(seq 1 $1); do a+=(space sleep:0.6); done; for i in $(seq 1 $1); do a+=(BackSpace); done; k "${a[@]}"; }
campo_vivo() { python3 -c "import json;print(json.load(open('$S/sito_$1/privato/vivo.json')).get('$2'))"; }
monete() { python3 - "$S/sito_$1/privato/vivo.json" <<'PY'
import json, sys
v = json.load(open(sys.argv[1]))
oro = {}
for o in v.get('inventario', []):
    if o[0] == 88:
        oro[o[3]] = oro.get(o[3], 0) + o[2]
nomi = {1: 'Avatar', 2: 'Dupre', 3: 'Shamino', 4: 'Iolo'}
print(' '.join('%s=%s' % (nomi[a], oro.get(a, 'nessuna')) for a in (1, 2, 3, 4)), '| ora', v.get('ora'))
PY
}
scambi() { cat $S/sito_$1/privato/telemetria/SEG-*.jsonl 2>/dev/null | grep '"scambio"' | sed 's/"s":"[^"]*",//; s/"gm":[0-9]*,//'; }
rit() { for f in "$@"; do convert $F/$f.png -crop 640x400+192+184 +repage $F/w_$f.png; done; }  # la finestra del gioco
pergamena() { for f in "$@"; do convert $F/$f.png -crop 300x190+535+395 +repage $F/c_$f.png; done; }
int45() { python3 -c "
p='$S/g_$1/SAVEGAME/OBJLIST'; d=bytearray(open(p,'rb').read()); d[0xb00+1]=45; open(p,'wb').write(d)"; }
binario() {
  case $1 in
    prima) BIN=$S/scummvm_prima ./svm.sh binario > /dev/null ;;
    dopo) BIN=/data/claude/ultima6/scummvm-it/scummvm ./svm.sh binario > /dev/null ;;
    pulito) BIN=$S/scummvm_albero_pulito ./svm.sh binario > /dev/null ;;
  esac
  sha1sum $S/scummvm | cut -c1-12
}
prepara() { # NOME SCENARIO [extra.ini] [GIOCO]
  GIOCO=$4 ./svm.sh prepara $1 "$2" > /dev/null 2>&1 || { echo "prepara $1 fallita"; exit 1; }
  mkdir -p $S/svm_$1; rm -f $S/svm_$1/extra.ini $S/svm_$1/cfg.ini $S/svm_$1/log.txt
  [ -n "$3" ] && printf '%s\n' "$3" > $S/svm_$1/extra.ini
  return 0
}
avvia() { ./svm.sh avvia $1 > /dev/null
  for i in $(seq 1 60); do grep -q QUIT_NO_DIALOG $S/svm_$1/out.txt 2>/dev/null && break; sleep 1; done; sleep 3
  [ "$(campo_vivo $1 combattimento)" = 1 ] && k b sleep:1.2; return 0; }
ferma() { ./svm.sh ferma $1 > /dev/null; }
tieni() { # TASTO SECONDI: il tasto tenuto premuto
  local W
  W=$(xdotool search --onlyvisible --class scummvm | tail -1)
  xdotool windowfocus --sync $W 2>/dev/null
  xdotool keydown --window $W $1; sleep $2; xdotool keyup --window $W $1; sleep 0.4
}

fentrissa_con() { # CASO GIOCO
  local N=$1_$V
  prepara $N $QUI/scenari/fentrissa.json "" "$2"
  avvia $N
  echo "$N ($(sha1sum $S/scummvm | cut -c1-12), CONVERSE.B $(md5sum $S/g_$N/CONVERSE.B | cut -c1-12)) prima: $(monete $N)"
  k t Right Return sleep:2 shot:${N}_1_parla space sleep:1.5; avanti 2
  k shot:${N}_2_saluto type:nave Return sleep:2 shot:${N}_3_chi 1 sleep:2 shot:${N}_4_prezzo s sleep:2 shot:${N}_5_colletta
  avanti 3; k sleep:1 shot:${N}_6 type:ciao Return sleep:2 shot:${N}_7_fine space sleep:3
  echo "$N dopo:  $(monete $N)"
  echo "$N scambi nel registro:"; scambi $N | sed 's/^/    /'
  rit ${N}_5_colletta ${N}_6 ${N}_7_fine
  ferma $N
}
caso_fentrissa() { fentrissa_con fentrissa /data/claude/ultima6/build/ul6; }
caso_fentrissa_mod() { fentrissa_con fentrissa_mod ""; }

stile_con() { # CASO game_style
  local N=$1_$V
  prepara $N $QUI/scenari/sfera.json "video/screen_width=640
video/screen_height=400
video/game_width=640
video/game_height=400
video/game_style=$2"; int45 $N
  avvia $N
  k w sleep:0.7 shot:${N}_w Escape sleep:0.6 shot:${N}_w_esc
  k u sleep:0.5 shot:${N}_usa Right sleep:1 shot:${N}_sfera Return sleep:1.5 shot:${N}_occhio Escape sleep:0.6 shot:${N}_fatto
  k l sleep:0.5 shot:${N}_guarda Escape sleep:0.6 shot:${N}_guarda_esc
  rit ${N}_w ${N}_w_esc ${N}_usa ${N}_sfera ${N}_occhio ${N}_fatto ${N}_guarda ${N}_guarda_esc
  ferma $N
}
caso_nuovo() { stile_con nuovo new; }
caso_originale() { stile_con originale original; }

caso_libro() {
  local N=libro_$V
  prepara $N $QUI/scenari/libro.json "general/use_text_gumps=yes"
  avvia $N
  k l sleep:0.4 Up Return sleep:1.2 shot:${N}_aperto
  k Shift_L sleep:0.5 Control_L sleep:0.5 Alt_L sleep:0.8 shot:${N}_mod
  tieni Down 1.5; sleep 0.5; k shot:${N}_giu
  k Home sleep:0.5; tieni Next 1.5; sleep 0.5; k shot:${N}_paggiu
  k Home sleep:0.5; tieni Return 1.5; sleep 0.5; k shot:${N}_invio
  k Return sleep:0.6 shot:${N}_invio2
  k Escape sleep:0.8 shot:${N}_chiuso
  rit ${N}_aperto ${N}_mod ${N}_giu ${N}_paggiu ${N}_invio ${N}_invio2 ${N}_chiuso
  echo "$N: ora $(campo_vivo $N ora), posizione $(campo_vivo $N x),$(campo_vivo $N y)"
  ferma $N
}

caso_cartello() {
  local N=cartello_$V
  prepara $N $QUI/scenari/cartello.json "general/use_text_gumps=yes"
  avvia $N
  k l sleep:0.4 Up sleep:0.4; tieni Return 1.5; sleep 0.5; k shot:${N}_invio
  k Shift_L sleep:0.5 Alt_L sleep:0.8 shot:${N}_mod
  k a sleep:0.8 shot:${N}_chiuso
  rit ${N}_invio ${N}_mod ${N}_chiuso
  ferma $N
}

caso_maiuscole() {
  local N=maiuscole_$V
  prepara $N $QUI/scenari/cartello.json
  avvia $N
  k Shift_L sleep:0.6 shot:${N}_mod
  k l sleep:0.4 Shift_L sleep:0.4 Up sleep:0.4 Return sleep:1 shot:${N}_guarda
  pergamena ${N}_mod ${N}_guarda
  ferma $N
}

caso_aiuto() {
  local N=aiuto_$V W
  prepara $N $QUI/scenari/cartello.json
  avvia $N
  k h sleep:1.5 shot:${N}_1
  W=$(xdotool search --onlyvisible --class scummvm | tail -1)
  xdotool mousemove --window $W 300 200; sleep 0.3; for i in $(seq 1 7); do xdotool click 5; sleep 0.1; done; sleep 0.6
  k shot:${N}_2 Escape sleep:0.6
  for f in ${N}_1 ${N}_2; do convert $F/$f.png -crop 640x480+192+144 +repage $F/w_$f.png; done
  ferma $N
}

for c in ${CASI:-${*:-fentrissa fentrissa_mod nuovo originale libro cartello maiuscole aiuto}}; do
  for V in ${VER:-prima dopo}; do
    echo "== $c $V: binario $(binario $V)"
    caso_$c
  done
done
