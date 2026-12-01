#!/bin/bash
# svm.sh: le correzioni del motore F6.7 dopo i collaudi (fix-motore, 14/10/2026), nella ScummVM di scummvm-it. Copia di
# ../col-codice/svm.sh (a sua volta da ../m1/svm.sh), con display :92 e SCRATCH .../f67/fix-motore; il gioco da SCRATCH/ul6 (python3 tools/u6it.py build --out SCRATCH/ul6,
# che ha le tabelle u6it_*.tab nuove) invece di build/ul6; nel dominio [ultima6] le righe di
# SCRATCH/svm_NOME/extra.ini, se c'e'; "avvia" senza le variabili U6_* se SENZA_U6=1; con DATI=cartella
# l'extrapath e' quella (per esempio la copia con la traccia di dat_traccia.py), alla prima "avvia" di NOME.
# Tutto in SCRATCH (di serie .../scratchpad/f67/fix-motore), display $COL_DISPLAY (di serie :92).
# Usa una COPIA del binario (SCRATCH/scummvm) e COPIE di build/ul6 col SAVEGAME del banco: mai build/ul6/SAVEGAME,
# mai ~/.config/scummvm ne' ~/.local/share/scummvm (configurazione, salvataggi e XDG in SCRATCH).
#
#   svm.sh xvfb                         avvia Xvfb sul display (PID in SCRATCH/xvfb.pid)
#   svm.sh binario                      copia scummvm-it/scummvm in SCRATCH/scummvm
#   svm.sh prepara NOME SCENARIO        banco.py genera SCENARIO; copia build/ul6 in SCRATCH/g_NOME col SAVEGAME
#                                       generato; un sito di prova in SCRATCH/sito_NOME (dati/ copiati, privato/ vuota)
#   [BIN=binario] svm.sh avvia NOME [arg...]  ScummVM (di serie SCRATCH/scummvm) sulla copia g_NOME (arg di serie: --save-slot=1, lo slot
#                                       «Salvataggio Originale»); vivo.json, telemetria, conversazioni, preferenze e
#                                       diario nel privato/ del sito di prova, come gioca.sh
#   svm.sh cron NOME                    il cronista vero con --sito SCRATCH/sito_NOME, in sottofondo, e una copia
#                                       continua dei SEG-*.jsonl e CONV-*.json in SCRATCH/registro_NOME (il cronista
#                                       li assorbe e cancella)
#   svm.sh cronstop NOME                ferma cronista (SIGTERM: l'ultimo giro) e copia
#   svm.sh ferma NOME                   chiude ScummVM per PID
#   svm.sh k AZIONE...                  tasti alla finestra: sleep:N, type:TESTO, click:X,Y (coordinate nella
#                                       finestra di 640x480), shot:NOME (SCRATCH/foto/NOME.png), o un tasto xdotool
#   svm.sh vivo NOME [PNG...] [--obj 243,247]   karma, ora, flag dei PNG e oggetti della compagnia dal vivo.json
#   svm.sh chiudi                       chiude Xvfb
S=${COL_SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f67/fix-motore}
D=${COL_DISPLAY:-:92}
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
    cp "$P/scummvm-it/scummvm" "$S/scummvm" && sha1sum "$S/scummvm" "$P/scummvm-it/scummvm" ;;
  prepara)
    N=$1; SC=$2
    rm -rf "$S/sg_$N" "$S/g_$N" "$S/sito_$N" "$S/svm_$N" "$S/registro_$N"
    (cd "$BANCO" && python3 banco.py genera "$SC" --out "$S/sg_$N") || exit 1
    mkdir -p "$S/g_$N"
    for f in "$S/ul6"/*; do [ "$(basename "$f")" = SAVEGAME ] || cp -a "$f" "$S/g_$N/"; done
    cp -a "$S/sg_$N/SAVEGAME" "$S/g_$N/SAVEGAME"
    mkdir -p "$S/sito_$N/privato/telemetria" "$S/sito_$N/privato/conversazioni"
    cp -a "$P/mappa/web/dati" "$S/sito_$N/dati"
    echo "pronto: $S/g_$N, $S/sito_$N" ;;
  avvia)
    N=$1; shift
    C=$S/svm_$N; G=$S/g_$N; W=$S/sito_$N/privato
    B=${BIN:-$S/scummvm}; [ -d "$G" ] && [ -x "$B" ] || { echo "manca $G o $B"; exit 1; }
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
savepath=$C/saves
screenshotpath=$C
themepath=$P/scummvm-it/gui/themes
versioninfo=2.9.0

[ultima6]
description=Ultima VI correzioni F6.7 fix-motore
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
    nohup "$B" -c "$C/cfg.ini" --logfile="$C/log.txt" "$@" ultima6 > "$C/out.txt" 2>&1 &
    echo $! > "$S/scummvm_$N.pid"
    echo "ScummVM $(cat "$S/scummvm_$N.pid") su $G ($*)" ;;
  cron)
    N=$1; R=$S/registro_$N; W=$S/sito_$N/privato
    mkdir -p "$R"
    nohup python3 "$P/mappa/cronista.py" --sito "$S/sito_$N" > "$S/cronista_$N.log" 2>&1 &
    echo $! > "$S/cronista_$N.pid"
    nohup bash -c "while :; do cp -n $W/telemetria/SEG-*.jsonl $W/conversazioni/CONV-*.json '$R/' 2>/dev/null; sleep 0.05; done" > /dev/null 2>&1 &
    echo $! > "$S/copia_$N.pid"
    echo "cronista $(cat "$S/cronista_$N.pid"), copia $(cat "$S/copia_$N.pid")" ;;
  cronstop)
    N=$1
    for f in cronista copia; do p=$(cat "$S/${f}_$N.pid" 2>/dev/null); [ -n "$p" ] && kill "$p" 2>/dev/null; rm -f "$S/${f}_$N.pid"; done
    sleep 3; echo "fermati" ;;
  ferma)
    N=$1; p=$(cat "$S/scummvm_$N.pid" 2>/dev/null)
    [ -n "$p" ] && kill "$p" 2>/dev/null; rm -f "$S/scummvm_$N.pid"; sleep 1
    # fermo in un dialogo o nel menu del gioco ScummVM non sente SIGTERM: allora SIGKILL, sempre per PID
    [ -n "$p" ] && kill -0 "$p" 2>/dev/null && { sleep 2; kill -0 "$p" 2>/dev/null && kill -9 "$p" 2>/dev/null; }
    echo "ScummVM $p chiuso" ;;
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
  vivo)
    N=$1; shift
    python3 - "$S/sito_$N/privato/vivo.json" "$@" <<'EOF'
import json, sys
a = sys.argv[2:]
obj = []
if '--obj' in a:
    i = a.index('--obj'); obj = [int(x) for x in a[i + 1].split(',')]; del a[i:i + 2]
v = json.load(open(sys.argv[1]))
f = v['flag']
print('ora %s karma %s compagnia %s' % (v.get('ora'), v.get('karma'),
      [c.get('nome', c) if isinstance(c, dict) else c for c in v.get('compagnia', [])]))
for n in a:
    n = int(n); print('  %3d flag 0x%s' % (n, f[2 * n:2 * n + 2]))
for o in obj:
    r = [x for x in v.get('inventario', []) if x[0] == o]
    print('  obj %d: %s' % (o, r or 'nessuno nella compagnia'))
EOF
    ;;
  chiudi)
    p=$(cat "$S/xvfb.pid" 2>/dev/null); [ -n "$p" ] && kill "$p" 2>/dev/null; rm -f "$S/xvfb.pid"; echo "Xvfb $p chiuso" ;;
  *) sed -n 2,25p "$0"; exit 1 ;;
esac
