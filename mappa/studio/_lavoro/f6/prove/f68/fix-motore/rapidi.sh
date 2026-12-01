#!/bin/bash
# rapidi.sh (fix-motore, 15/10/2026): copia di ../col-scummvm/slot_col.sh con display :93 e SCRATCH .../f68/fix-motore
# (svm.sh di col-scummvm con COL_SCRATCH e COL_DISPLAY); in piu' il caso rapidi3 (F11 quick_save 3, il controllo).
# slot_col.sh: collaudo ScummVM della F6.8 (15/10/2026), lo slot 1 «Salvataggio Originale». Con svm.sh di questa cartella (display
# :82, tutto in SCRATCH), sul punto 4 della campagna (copia), finestre a elenco (CHOOSER=list) o a griglia. Schermate in
# SCRATCH/foto/sl_<caso>_*.png; coordinate dello schermo di Xvfb (la finestra di ScummVM a 192,144). Dopo ogni caso: i
# file dei salvataggi (svm_NOME/saves) e l'impronta della cartella SAVEGAME della copia del gioco.
# Casi (di serie tutti):
#   nuvie     il tasto «s» di Nuvie (SAVE_MENU), il menu di Esc («Salva partita») e Ctrl+F5 (ScummVM): sullo slot 1 clic, Salva, Invio,
#             un nome scritto e Invio, doppio clic, Canc e Backspace
#   salva2    tre passi a sud, poi un salvataggio vero nello slot 2 (tasto «s», slot 2, Invio, nome, Invio)
#   carica    dal menu Carica: lo slot 2 (il salvataggio di «nuvie»), Canc sullo slot 1, poi lo slot 1 (il Salvataggio Originale),
#             poi Elimina dello slot 2
#   griglia   la finestra a griglia: clic sulil Salvataggio Originale, «Nuovo salvataggio» (dove va)
#   rapidi    scorciatoie: patchkeys.txt nella copia del gioco con F11 quick_save 1, F12 quick_load 1 (F9 e F10 no: la
#             mappa dei tasti di ScummVM le da' a inventario e compagnia prima di Nuvie), e Ctrl+L (load_latest_save)
#   auto      l'autosalvataggio (autosave_period=5): va nello slot 0, mai nell'1
cd "$(dirname "$0")"; SVM=$(pwd)/../col-scummvm/svm.sh
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/fix-motore
export COL_SCRATCH=$S COL_DISPLAY=:93
PUNTO=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/campagna/punti/04-castello-fine-puntata-1
export DISPLAY=:93
k() { $SVM k "$@" 2>&1 | grep -v -e XGetInputFocus -e 'X Error' -e 'Major opcode' -e 'Resource id' -e 'Serial number' -e 'Current serial' -e 'Failed request'; }
clic() { xdotool mousemove "$1" "$2" click 1; sleep "${3:-1}"; }
doppio() { xdotool mousemove "$1" "$2" click --repeat 2 --delay 80 1; sleep "${3:-1.5}"; }
tasto() { xdotool key "$@"; sleep 0.8; }
scrivi() { xdotool type --delay 120 "$1"; sleep 0.5; }
su() { xdotool mousemove 400 300 click --repeat 6 4; sleep 0.5; }
shot() { k shot:sl_$1; }
salvataggi() { echo "  [$1] saves: $(cd $S/svm_$N/saves && ls -1 2>/dev/null | tr '\n' ' ') | SAVEGAME $(cd $S/g_$N/SAVEGAME && cat * | md5sum | cut -c1-12)"; }
vivo() { python3 -c "import json;v=json.load(open('$S/sito_$N/privato/vivo.json'));print('  vivo: ora',v.get('ora'),'pos',v.get('x'),v.get('y'),v.get('z'))"; }
avvia() { # NOME [extra.ini]
  N=$1
  $SVM prepara $N $PUNTO > /dev/null
  rm -rf $S/svm_$N; mkdir -p $S/svm_$N/saves
  [ -n "$2" ] && printf '%s\n' "$2" > $S/svm_$N/extra.ini
  [ -n "$SAVES" ] && cp $SAVES/* $S/svm_$N/saves/   # prima dell'avvio: ScummVM tiene in memoria l'elenco dei file
  CHOOSER=${CHOOSER:-list} $SVM avvia $N > /dev/null
  for i in $(seq 1 60); do grep -q QUIT_NO_DIALOG $S/svm_$N/out.txt 2>/dev/null && break; sleep 1; done; sleep 3
  echo "== $N: binario $(sha1sum $S/scummvm | cut -c1-12)"; vivo; salvataggi avvio
}
ferma() { $SVM ferma $N > /dev/null; }

caso_nuvie() {
  # ogni prova riapre la finestra e la chiude con Annulla (un Esc di troppo chiuderebbe la finestra e i tasti dopo
  # andrebbero al gioco)
  avvia sl_nuvie
  k s sleep:2; su; shot nuvie_s_dialogo
  clic 300 212; shot nuvie_s_slot1
  clic 761 593 1.5; shot nuvie_s_salva; salvataggi "tasto s: clic su Salva"
  tasto Return; shot nuvie_s_invio; scrivi prova; tasto Return; sleep 1; shot nuvie_s_nome_invio
  salvataggi "tasto s: Invio, nome, Invio"; clic 649 593 1.5
  k s sleep:2; su; doppio 300 212; shot nuvie_s_doppio; salvataggi "tasto s: doppio clic"; clic 649 593 1.5
  k s sleep:2; su; clic 300 212; tasto Delete; shot nuvie_s_canc; tasto BackSpace; shot nuvie_s_backspace
  salvataggi "tasto s: Canc e Backspace"; clic 649 593 1.5
  k Escape sleep:1.5 click:320,121 sleep:2; su; shot nuvie_menu_dialogo
  clic 300 212; clic 761 593 1.5; tasto Return; scrivi menu; tasto Return; sleep 1; shot nuvie_menu_slot1
  salvataggi "menu di Esc, Salva partita, slot 1"; clic 649 593 1.5
  k ctrl+F5 sleep:1.5 shot:sl_nuvie_gmm; clic 512 366 2; su; shot nuvie_gmm_dialogo
  clic 300 212; clic 761 593 1.5; tasto Return; scrivi gmm; tasto Return; sleep 1; shot nuvie_gmm_slot1
  salvataggi "Ctrl+F5, Salva, slot 1"; clic 649 593 1.5; k Escape sleep:1 shot:sl_nuvie_fine
  ferma
}

caso_salva2() {
  avvia sl_salva2; k Down sleep:0.5 Down sleep:0.5 Down sleep:2; vivo
  k s sleep:2; su; clic 300 229; shot salva2_scelto; tasto Return; scrivi slot_due; tasto Return; sleep 2; shot salva2_fatto
  salvataggi "slot 2"
  ferma
}

caso_carica() {
  # riusa i salvataggi di sl_salva2 (lo slot 2)
  SAVES=$S/svm_sl_salva2/saves avvia sl_carica
  k Escape sleep:1.5 click:320,147 sleep:2; su; shot carica_dialogo
  clic 300 229; clic 761 593 3; shot carica_slot2; vivo
  k Escape sleep:1.5 click:320,147 sleep:2; su; clic 300 212; shot carica_slot1_scelto
  tasto Delete; shot carica_slot1_canc; tasto BackSpace; shot carica_slot1_bs; salvataggi "Canc sullo slot 1"
  clic 761 593 3; shot carica_slot1; vivo
  k Escape sleep:1.5 click:320,147 sleep:2; su; clic 300 229; clic 501 593 1.5; shot carica_elimina2_conferma
  xdotool key Return; sleep 1.5; shot carica_dopo_elimina2; salvataggi "Elimina dello slot 2"
  tasto Escape; clic 649 593 1.5
  ferma
}

caso_griglia() {
  CHOOSER=grid avvia sl_griglia
  k Escape sleep:1.5 click:320,121 sleep:2; shot griglia_dialogo
  clic 722 250 1.5; shot griglia_clic_slot1; salvataggi "clic sulil Salvataggio Originale"
  tasto Escape; sleep 0.5
  k Escape sleep:1.5 click:320,121 sleep:2; clic 298 250 1.5; shot griglia_nuovo; scrivi nuovo; tasto Return; sleep 2
  shot griglia_nuovo_fatto; salvataggi "Nuovo salvataggio"
  ferma
}

caso_rapidi() {
  N=sl_rapidi${QS:-1}
  $SVM prepara $N $PUNTO > /dev/null
  printf 'F11\tquick_save %s\nF12\tquick_load 1\n' ${QS:-1} > $S/g_$N/patchkeys.txt
  rm -rf $S/svm_$N; mkdir -p $S/svm_$N/saves
  printf 'ultima6/patch_keys=patchkeys.txt\n' > $S/svm_$N/extra.ini
  CHOOSER=list $SVM avvia $N --save-slot=1 -d1 > /dev/null
  for i in $(seq 1 60); do grep -q QUIT_NO_DIALOG $S/svm_$N/out.txt 2>/dev/null && break; sleep 1; done; sleep 3
  echo "== $N: binario $(sha1sum $S/scummvm | cut -c1-12)"; vivo; salvataggi avvio
  grep -a -i "patch\|keybind" $S/svm_$N/log.txt | head -3
  k F11 sleep:2 shot:sl_rapidi${QS:-1}_f11; salvataggi "F11 (quick_save ${QS:-1})"
  k Down sleep:0.5 Down sleep:0.5 Down sleep:2; vivo
  k F12 sleep:4 shot:sl_rapidi${QS:-1}_f12; vivo; salvataggi "F12 (quick_load 1)"
  k Down sleep:0.5 Down sleep:1; vivo
  k ctrl+l sleep:3 shot:sl_rapidi${QS:-1}_ctrl_l; vivo; salvataggi "Ctrl+L"
  grep -a "latest_save" $S/svm_$N/cfg.ini
  ferma
}

caso_rapidi3() { QS=3 caso_rapidi; }

caso_auto() {
  avvia sl_auto "autosave_period=5"
  sleep 12; salvataggi "dopo 12 s"
  k Down sleep:0.5 Down sleep:8; salvataggi "dopo due passi e 8 s"
  python3 - $S/svm_$N/saves <<'PY'
import os, sys
for f in sorted(os.listdir(sys.argv[1])):
    d = open(os.path.join(sys.argv[1], f), 'rb').read(64)
    print('   ', f, len(open(os.path.join(sys.argv[1], f), 'rb').read()), d[:40])
PY
  ferma
}

[ $# -eq 0 ] && set -- nuvie salva2 carica griglia rapidi auto
for c in "$@"; do caso_$c; done
