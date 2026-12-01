#!/bin/bash
# slot.sh: la F6.8, lavoro motore B, parte 1 (14/10/2026): lo slot 1, «Salvataggio Originale», protetto. Con svm.sh di questa
# cartella (display :74, tutto in SCRATCH), finestre Salva e Carica a elenco (CHOOSER=list). Schermate in
# SCRATCH/foto/slot_<caso>_*.png; le coordinate sono quelle dello schermo di Xvfb (la finestra di ScummVM a 192,144).
# Casi (sulla riga di comando; di serie tutti):
#   dopo      il binario nuovo (scummvm-it/scummvm) sul punto 4 della campagna: Salva con lo slot 1 e lo slot 2
#             scelti, Carica con lo slot 1 scelto
#   prima     gli stessi passi col binario di prima (SCRATCH/scummvm_prima, sha1 949bbcb90f56)
#   pulito    gli stessi passi col binario dell'albero pulito (SCRATCH/pulito/scummvm: git archive v2.9.0 piu' la patch)
#   vecchio   un salvataggio di ScummVM gia' nello slot 1 (fatto prima della protezione: SCRATCH/slot_vecchio.sav):
#             Salva sullo slot 1 (il rifiuto), poi Carica, Elimina, e lo slot 1 torna «Salvataggio Originale»
#   inglese   il gioco originale inglese (copia di ul6, col suo SAVEGAME): Salva con lo slot 1 scelto
#   launcher  il launcher di ScummVM (senza gioco avviato): Carica... con lo slot 1 scelto
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/motore-b
PUNTO=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/campagna/punti/04-castello-fine-puntata-1
export DISPLAY=:74
k() { ./svm.sh k "$@" 2>&1 | grep -v -e XGetInputFocus -e 'X Error' -e 'Major opcode' -e 'Resource id' -e 'Serial number' -e 'Current serial'; }
clic() { xdotool mousemove "$1" "$2" click 1; sleep "${3:-1}"; }
su() { xdotool mousemove 400 300 click --repeat 6 4; sleep 0.5; }       # la lista in cima
shot() { k shot:slot_$1; }
avvia() { # NOME [GIOCO] [binario]
  BIN=${3:-/data/claude/ultima6/scummvm-it/scummvm} ./svm.sh binario > /dev/null
  GIOCO=$2 ./svm.sh prepara $1 "${4:-$PUNTO}" > /dev/null
  rm -rf $S/svm_$1; mkdir -p $S/svm_$1/saves
  [ -n "$VECCHIO" ] && cp "$VECCHIO" $S/svm_$1/saves/ultima6.001
  CHOOSER=list ./svm.sh avvia $1 > /dev/null
  for i in $(seq 1 60); do grep -q QUIT_NO_DIALOG $S/svm_$1/out.txt 2>/dev/null && break; sleep 1; done; sleep 3
  echo "$1: binario $(sha1sum $S/scummvm | cut -c1-12)"
}
salva_menu() { k Escape sleep:1.5 click:320,121 sleep:2; su; }
carica_menu() { k Escape sleep:1.5 click:320,147 sleep:2; su; }
annulla() { xdotool key Escape; sleep 0.3; clic 649 593 1.5; }

[ $# -eq 0 ] && set -- dopo prima vecchio inglese launcher
for caso in "$@"; do
  case $caso in
    dopo|prima|pulito)
      B=; [ $caso = prima ] && B=$S/scummvm_prima; [ $caso = pulito ] && B=$S/pulito/scummvm
      avvia slot_$caso "" "$B"
      salva_menu; clic 300 212; shot ${caso}_salva_slot1; clic 300 229; shot ${caso}_salva_slot2; annulla
      carica_menu; clic 300 212; shot ${caso}_carica_slot1; annulla
      ./svm.sh ferma slot_$caso > /dev/null ;;
    vecchio)
      VECCHIO=$S/slot_vecchio.sav avvia slot_vecchio "" "" ; md5sum $S/svm_slot_vecchio/saves/ultima6.001
      salva_menu; clic 300 212; shot vecchio_salva_slot1; clic 761 593 2; shot vecchio_rifiuto; xdotool key Return; sleep 1
      md5sum $S/svm_slot_vecchio/saves/ultima6.001
      carica_menu; clic 300 212; shot vecchio_carica_slot1; clic 501 593 1.5; shot vecchio_conferma; clic 453 396 1.5
      clic 300 212; shot vecchio_dopo_elimina; annulla
      ls $S/svm_slot_vecchio/saves/
      ./svm.sh ferma slot_vecchio > /dev/null ;;
    inglese)
      rm -rf $S/ul6_inglese; cp -a /data/claude/ultima6/ul6 $S/ul6_inglese
      avvia slot_inglese $S/ul6_inglese "" $S/ul6_inglese/SAVEGAME
      salva_menu; clic 300 212; shot inglese_salva_slot1; annulla
      ./svm.sh ferma slot_inglese > /dev/null ;;
    launcher)
      C=$S/svm_slot_dopo
      [ -f $C/cfg.ini ] || { echo "launcher: prima il caso dopo"; continue; }
      BIN=/data/claude/ultima6/scummvm-it/scummvm ./svm.sh binario > /dev/null
      SDL_AUDIODRIVER=dummy XDG_DATA_HOME=$C/xdg/data XDG_CACHE_HOME=$C/xdg/cache XDG_CONFIG_HOME=$C/xdg/config \
        nohup $S/scummvm -c $C/cfg.ini --logfile=$C/log_launcher.txt > $C/out_launcher.txt 2>&1 &
      L=$!; sleep 6
      clic 281 558 2; su; clic 260 209; shot launcher_carica_slot1
      kill $L; sleep 1 ;;
  esac
done
