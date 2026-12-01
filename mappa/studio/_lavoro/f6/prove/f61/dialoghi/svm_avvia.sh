#!/bin/bash
# svm_avvia.sh VARIANTE SAVEGAME [argomenti di scummvm...] : la ScummVM di scummvm-it (una COPIA del
# binario in SCRATCH/svm) su Xvfb :71, su una copia della build di prova SCRATCH/build col SAVEGAME dato;
# configurazione, salvataggi, registro, vivo.json, conversazioni e cartelle XDG tutti in SCRATCH
# (mai ~/.config/scummvm ne' ~/.local/share/scummvm). Nato da f6/prove/slot/avvia.sh della F6.0b.
# Il PID va in SCRATCH/svm/pid_VARIANTE; l'uscita in SCRATCH/svm/uscita_VARIANTE.txt.
# Per caricare il SAVEGAME originale: --save-slot=1 (lo slot «Salvataggio Originale»).
S=${SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f61/dialoghi}
B=${BUILD:-$S/build}
SVM=$S/svm/scummvm
V=$1; SG=$2; shift 2
G=$S/svm/gioco_$V
rm -rf "$G"; mkdir -p "$G"
for f in "$B"/*; do [ "$(basename "$f")" = SAVEGAME ] || cp -r "$f" "$G/"; done
cp -r "$SG" "$G/SAVEGAME"
mkdir -p "$S/svm/saves_$V" "$S/svm/sito_$V/telemetria" "$S/svm/sito_$V/conversazioni" "$S/svm/xdg/data" "$S/svm/xdg/cache" "$S/svm/xdg/config"
CFG="$S/svm/cfg_$V.ini"
cat > "$CFG" <<EOT
[scummvm]
gui_browser_native=false
filtering=false
mute=true
music_driver=null
confirm_exit=false
gfx_mode=opengl
fullscreen=false
aspect_ratio=false
last_window_width=640
last_window_height=480
gui_language=it_IT
savepath=$S/svm/saves_$V
screenshotpath=$S/svm
themepath=/data/claude/ultima6/scummvm-it/gui/themes
versioninfo=2.9.0

[ultima6]
description=Ultima VI prova F6.1
engineid=ultima
gameid=ultima6
path=$G
extrapath=/data/claude/ultima6/scummvm-it/dati
guioptions=lang_Italian
skip_intro=true
EOT
export DISPLAY=${DISPLAY_F61:-:71} SDL_AUDIODRIVER=dummy
export XDG_DATA_HOME="$S/svm/xdg/data" XDG_CACHE_HOME="$S/svm/xdg/cache" XDG_CONFIG_HOME="$S/svm/xdg/config"
export U6_LIVE_STATE="$S/svm/sito_$V/vivo.json" U6_TELEMETRIA="$S/svm/sito_$V/telemetria"
export U6_CONVERSAZIONI="$S/svm/sito_$V/conversazioni" U6_PREFERENZE="$S/svm/sito_$V/telemetria"
setsid bash -c "\"$SVM\" -c \"$CFG\" --logfile=\"$S/svm/log_$V.txt\" $* ultima6 > \"$S/svm/out_$V.txt\" 2>&1; echo \$? > \"$S/svm/uscita_$V.txt\"" &
sleep 1
pgrep -n -f -- "--logfile=$S/svm/log_$V.txt" | head -1 > "$S/svm/pid_$V"
cat "$S/svm/pid_$V"
