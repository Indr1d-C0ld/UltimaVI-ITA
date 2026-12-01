#!/bin/bash
# Copia per il collaudo del codice e del motore della F6.9 (display :82, scratch .../f69/col-codice).
# svm.sh: le prove della F6.9, lavoro «il pulsante Salva dello slot Salvataggio Originale» (15/10/2026). Copia di
# f68/motore-b/svm.sh con display :72 e SCRATCH .../f69/motore; il resto come la F6.8 (sotto).
# Testo della F6.8: la partita originale in ScummVM, nella ScummVM di scummvm-it (14/10/2026).
# Copia di ../motore-a/svm.sh con: display :74, SCRATCH .../f68/motore-b; "prepara" prende un SAVEGAME (la cartella di
# un punto della campagna, o un SAVEGAME qualsiasi) invece di uno scenario del banco; il gioco da SCRATCH/ul6
# (python3 tools/u6it.py build --out SCRATCH/ul6). Nel dominio [ultima6] le righe di SCRATCH/svm_NOME/extra.ini, se
# c'e' (per esempio autosave_period=2); con BIN=file il binario copiato da "binario" e' quello (di serie
# scummvm-it/scummvm); con GIOCO=cartella "prepara" copia il gioco da li' (SAVEGAME escluso); con SITO=cartella "avvia"
# e "cron" usano quel sito (di serie SCRATCH/sito_NOME); con CHOOSER=list le finestre Salva e Carica partono a elenco (di
# serie a griglia; vale alla prima "avvia" di NOME, quando si scrive la configurazione).
# Usa una COPIA del binario (SCRATCH/scummvm) e COPIE del gioco col SAVEGAME del punto: mai build/ul6/SAVEGAME, mai
# gioco/SAVEGAME della campagna (solo copiato), mai ~/.config/scummvm ne' ~/.local/share/scummvm (configurazione,
# salvataggi e XDG in SCRATCH).
#
#   svm.sh xvfb                         avvia Xvfb sul display (PID in SCRATCH/xvfb.pid)
#   svm.sh binario                      copia scummvm-it/scummvm in SCRATCH/scummvm
#   svm.sh prepara NOME SAVEGAME        copia il gioco in SCRATCH/g_NOME con quel SAVEGAME (la cartella SAVEGAME, o la
#                                       cartella che la contiene, per esempio .../campagna/punti/01-castello); un sito
#                                       di prova in SCRATCH/sito_NOME (dati/ copiati, privato/ vuota)
#   svm.sh avvia NOME [arg...]          ScummVM sulla copia g_NOME (arg di serie: --save-slot=1, lo slot della
#                                       partita originale); vivo.json, telemetria, conversazioni, preferenze e diario nel
#                                       privato/ del sito di prova, come gioca.sh
#   svm.sh cron NOME                    il cronista vero con --sito sul sito di prova, in sottofondo
#   svm.sh cronstop NOME                ferma il cronista (SIGTERM: l'ultimo giro)
#   svm.sh ferma NOME                   chiude ScummVM per PID
#   svm.sh k AZIONE...                  tasti alla finestra: sleep:N, type:TESTO, click:X,Y (coordinate nella
#                                       finestra), shot:NOME (SCRATCH/foto/NOME.png), o un tasto xdotool
#   svm.sh chiudi                       chiude Xvfb
S=${COL_SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f69/col-codice}
D=${COL_DISPLAY:-:82}
P=/data/claude/ultima6
BANCO=$P/mappa/studio/_lavoro/f6/prove/banco
export DISPLAY=$D
mkdir -p "$S"
cmd=$1; shift
case $cmd in
  xvfb)
    if [ -f "$S/xvfb.pid" ] && kill -0 "$(cat "$S/xvfb.pid")" 2>/dev/null; then echo "Xvfb gia' su $D"; exit 0; fi
    nohup Xvfb $D -screen 0 1024x768x24 -nolisten tcp > "$S/xvfb.log" 2>&1 &
    echo $! > "$S/xvfb.pid"; sleep 1; echo "Xvfb $(cat "$S/xvfb.pid") su $D" ;;
  binario)
    B=${BIN:-$P/scummvm-it/scummvm}; cp "$B" "$S/scummvm" && sha1sum "$S/scummvm" "$B" ;;
  prepara)
    N=$1; SG=$2
    [ -d "$SG/SAVEGAME" ] && SG=$SG/SAVEGAME
    [ -f "$SG/OBJLIST" ] || { echo "manca $SG/OBJLIST"; exit 1; }
    rm -rf "$S/g_$N" "$S/sito_$N" "$S/svm_$N"
    mkdir -p "$S/g_$N"
    for f in "${GIOCO:-$S/ul6}"/*; do [ "$(basename "$f")" = SAVEGAME ] || cp -a "$f" "$S/g_$N/"; done
    cp -a "$SG" "$S/g_$N/SAVEGAME"
    mkdir -p "$S/sito_$N/privato/telemetria" "$S/sito_$N/privato/conversazioni"
    cp -a "$P/mappa/web/dati" "$S/sito_$N/dati"
    echo "pronto: $S/g_$N ($(md5sum < "$S/g_$N/SAVEGAME/OBJLIST" | cut -c1-12)), $S/sito_$N" ;;
  avvia)
    N=$1; shift
    C=$S/svm_$N; G=$S/g_$N; W=${SITO:-$S/sito_$N}/privato
    [ -d "$G" ] && [ -x "$S/scummvm" ] || { echo "manca $G o $S/scummvm"; exit 1; }
    mkdir -p "$C/saves" "$C/xdg/data" "$C/xdg/cache" "$C/xdg/config" "$W/telemetria" "$W/conversazioni"
    [ -f "$C/cfg.ini" ] || cat > "$C/cfg.ini" <<EOT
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
gui_saveload_chooser=${CHOOSER:-grid}
savepath=$C/saves
screenshotpath=$C
themepath=$P/scummvm-it/gui/themes
versioninfo=2.9.0

[ultima6]
description=Ultima VI prove F6.9 collaudo
engineid=ultima
gameid=ultima6
path=$G
extrapath=${DATI:-$P/scummvm-it/dati}
guioptions=lang_Italian
skip_intro=true
EOT
    [ -f "$C/extra.ini" ] && ! grep -q '^# extra' "$C/cfg.ini" && { echo '# extra'; cat "$C/extra.ini"; } >> "$C/cfg.ini"
    [ $# -eq 0 ] && set -- --save-slot=1
    export SDL_AUDIODRIVER=dummy XDG_DATA_HOME=$C/xdg/data XDG_CACHE_HOME=$C/xdg/cache XDG_CONFIG_HOME=$C/xdg/config
    if [ "$SENZA_U6" != 1 ]; then
      export U6_LIVE_STATE=$W/vivo.json U6_TELEMETRIA=$W/telemetria U6_CONVERSAZIONI=$W/conversazioni U6_PREFERENZE=$W/telemetria
    else
      unset U6_LIVE_STATE U6_TELEMETRIA U6_CONVERSAZIONI U6_PREFERENZE
    fi
    nohup "$S/scummvm" -c "$C/cfg.ini" --logfile="$C/log.txt" "$@" ultima6 > "$C/out.txt" 2>&1 &
    echo $! > "$S/scummvm_$N.pid"
    echo "ScummVM $(cat "$S/scummvm_$N.pid") su $G ($*)" ;;
  cron)
    N=$1
    nohup python3 "$P/mappa/cronista.py" --sito "${SITO:-$S/sito_$N}" > "$S/cronista_$N.log" 2>&1 &
    echo $! > "$S/cronista_$N.pid"
    echo "cronista $(cat "$S/cronista_$N.pid")" ;;
  cronstop)
    N=$1; p=$(cat "$S/cronista_$N.pid" 2>/dev/null)
    [ -n "$p" ] && kill "$p" 2>/dev/null
    for i in $(seq 600); do kill -0 "$p" 2>/dev/null || break; sleep 0.1; done
    rm -f "$S/cronista_$N.pid"; echo "cronista $p fermato" ;;
  ferma)
    N=$1; p=$(cat "$S/scummvm_$N.pid" 2>/dev/null)
    [ -n "$p" ] && kill "$p" 2>/dev/null; rm -f "$S/scummvm_$N.pid"
    # F6.9: si aspetta che il processo sia uscito (macchina carica: il binario restava occupato)
    for i in $(seq 300); do [ -n "$p" ] && kill -0 "$p" 2>/dev/null || break; sleep 0.1; done; echo "ScummVM $p chiuso" ;;
  k)
    W=$(xdotool search --onlyvisible --class scummvm | tail -1)
    [ -n "$W" ] || { echo "nessuna finestra"; exit 1; }
    xdotool windowfocus --sync $W 2>/dev/null
    for t in "$@"; do
      case "$t" in
        sleep:*) sleep ${t#sleep:} ;;
        type:*) xdotool type --delay 120 --window $W "${t#type:}"; sleep 0.2 ;;
        click:*) c=${t#click:}; xdotool mousemove --window $W ${c%,*} ${c#*,}; sleep 0.25; xdotool click 1; sleep 0.5 ;;
        shot:*) mkdir -p "$S/foto"; import -window root "$S/foto/${t#shot:}.png" ;;
        *) xdotool keydown --window $W $t; sleep 0.08; xdotool keyup --window $W $t; sleep 0.3 ;;
      esac
    done ;;
  chiudi)
    p=$(cat "$S/xvfb.pid" 2>/dev/null); [ -n "$p" ] && kill "$p" 2>/dev/null; rm -f "$S/xvfb.pid"; echo "Xvfb $p chiuso" ;;
  *) sed -n 2,30p "$0"; exit 1 ;;
esac
