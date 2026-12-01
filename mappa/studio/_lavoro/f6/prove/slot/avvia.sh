#!/bin/bash
# avvia.sh VARIANTE [argomenti di scummvm...] : la ScummVM di scummvm-it su Xvfb :76, sulla copia
# SCRATCH/gioco_VARIANTE fatta da prepara.py, con configurazione, salvataggi, registro, vivo.json e
# registro degli eventi tutti in SCRATCH (anche le cartelle XDG, perche' ScummVM non scriva in ~).
# Scrive il PID in SCRATCH/scummvm.pid e l'uscita (codice) in SCRATCH/uscita_VARIANTE.txt
S=${SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f60/slot}
SVM=${SVM:-/data/claude/ultima6/scummvm-it/scummvm}
V=$1; shift
mkdir -p "$S/saves_$V" "$S/sito_$V/telemetria" "$S/sito_$V/conversazioni" "$S/xdg/data" "$S/xdg/cache" "$S/xdg/config"
CFG="$S/cfg_$V.ini"
[ -f "$CFG" ] || cat > "$CFG" <<EOT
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
savepath=$S/saves_$V
screenshotpath=$S
themepath=/data/claude/ultima6/scummvm-it/gui/themes
versioninfo=2.9.0

[ultima6]
description=Ultima VI prova slot
engineid=ultima
gameid=ultima6
path=$S/gioco_$V
extrapath=/data/claude/ultima6/scummvm-it/dati
guioptions=lang_Italian
skip_intro=true
EOT
export DISPLAY=:76 SDL_AUDIODRIVER=dummy
export XDG_DATA_HOME="$S/xdg/data" XDG_CACHE_HOME="$S/xdg/cache" XDG_CONFIG_HOME="$S/xdg/config"
export U6_LIVE_STATE="$S/sito_$V/vivo.json" U6_TELEMETRIA="$S/sito_$V/telemetria"
export U6_CONVERSAZIONI="$S/sito_$V/conversazioni" U6_PREFERENZE="$S/sito_$V/telemetria"
( "$SVM" -c "$CFG" --logfile="$S/log_$V.txt" "$@" ultima6 > "$S/out_$V.txt" 2>&1; echo $? > "$S/uscita_$V.txt" ) &
sleep 0.5
pgrep -n -f -- "--logfile=$S/log_$V.txt" > "$S/scummvm.pid"
cat "$S/scummvm.pid"
