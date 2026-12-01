#!/bin/bash
# prova.sh: la F6.9, lavoro «il pulsante Salva dello slot Salvataggio Originale» (15/10/2026). Le finestre Salva e Carica di
# ScummVM, a elenco e a griglia, sullo slot 1 di Ultima VI. Con svm.sh di questa cartella (display :72, tutto in
# SCRATCH). Schermate in SCRATCH/foto/<caso>_*.png, registro dei fatti in SCRATCH/prova_<caso>.txt; coordinate dello
# schermo di Xvfb 1024x768 (la finestra di ScummVM a 192,144). La macchina era molto carica (load 50-80): attese lunghe.
# Casi (sulla riga di comando):
#   dos        binario nuovo, punto 4 della campagna, nessun file nello slot 1 (il Salvataggio Originale): Salva a elenco e a
#              griglia, Carica a elenco, caricamento dello slot 1; poi un salvataggio nello slot 2 e la sua eliminazione
#   vecchio    binario nuovo, punto 4, nello slot 1 un salvataggio di ScummVM (SCRATCH/slot_vecchio.sav, fatto sul
#              punto 1 e copiato come ultima6.001: lo slot non e' scritto nel file): Salva a elenco e a griglia, Carica,
#              caricamento dello slot 1, Elimina dello slot 1 e lo slot che torna Salvataggio Originale
#   prima      il caso vecchio, solo le finestre Salva, col binario di prima (SCRATCH/scummvm.prima, 28bee249a35a)
#   pulito     il caso vecchio, solo le finestre Salva, col binario dell'albero pulito (SCRATCH/pulito/scummvm)
#   senza      binario nuovo, nessun SAVEGAME nel gioco, avvio dallo slot 2 (il salvataggio vecchio come ultima6.002):
#              Salva a elenco e a griglia, Carica dello slot 1 (l'errore)
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f69/motore
PUNTO=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/campagna/punti/04-castello-fine-puntata-1
export DISPLAY=:72
W=${ATTESA:-4}
k() { ./svm.sh k "$@" 2>&1 | grep -v -e XGetInputFocus -e 'X Error' -e 'Major opcode' -e 'Resource id' -e 'Serial number' -e 'Current serial'; }
clic() { xdotool mousemove "$1" "$2" click 1; sleep "${3:-2}"; }
su() { xdotool mousemove 400 300 click --repeat 6 4; sleep 1; }       # la lista in cima
shot() { k shot:${CASO}_$1; echo "  schermata ${CASO}_$1" >> $LOG; }
nota() { echo "$*" | tee -a $LOG; }
avvia() { # [binario] [SAVEGAME] [arg...]
  BIN=${1:-/data/claude/ultima6/scummvm-it/scummvm} ./svm.sh binario > /dev/null
  ./svm.sh prepara $CASO "${2:-$PUNTO}" > /dev/null
  rm -rf $S/svm_$CASO; mkdir -p $S/svm_$CASO/saves
  [ -n "$VECCHIO" ] && cp "$VECCHIO" $S/svm_$CASO/saves/ultima6.00${SLOT_VECCHIO:-1}
  [ "$SENZA_SG" = 1 ] && rm -rf $S/g_$CASO/SAVEGAME
  if [ $# -ge 2 ]; then shift 2; else set --; fi
  CHOOSER=list ./svm.sh avvia $CASO "$@" > /dev/null
  for i in $(seq 1 240); do grep -q QUIT_NO_DIALOG $S/svm_$CASO/out.txt 2>/dev/null && break; sleep 1; done; sleep 10
  nota "$CASO: binario $(sha1sum $S/scummvm | cut -c1-12), saves: $(cd $S/svm_$CASO/saves; ls | tr '\n' ' ')"
}
salva_menu() { k Escape sleep:3 click:320,121 sleep:$W; su; }
carica_menu() { k Escape sleep:3 click:320,147 sleep:$W; su; }
annulla() { clic 649 593 3; }                  # Annulla della finestra a elenco
griglia() { clic 242 592 $W; }                 # dall'elenco alla griglia (la finestra si riapre)
elenco() { clic 217 592 $W; }                  # dalla griglia all'elenco
annulla_griglia() { clic 501 593 3; }
md5() { nota "  md5 slot 1: $(md5sum < $S/svm_$CASO/saves/ultima6.001 2>/dev/null | cut -c1-12)"; }
pos() { sleep 6; nota "  vivo.json: $(python3 -c "import json;d=json.load(open('$S/sito_$CASO/privato/vivo.json'));print(d['x'],d['y'],d['z'],d['ora'],'caricamenti',d.get('caricamenti'))")"; }
finestre_salva() { # Salva a elenco (slot 1, slot 2, Salva premuto sullo slot 1) e a griglia (clic sullo slot 1)
  salva_menu; clic 300 212; shot salva_elenco_slot1; clic 300 229; shot salva_elenco_slot2
  # col pulsante acceso (ROTTO=1, il binario di prima) Salva salva con la descrizione di serie, il motore rifiuta e
  # la finestra si chiude con il messaggio d'errore (Invio lo chiude); col pulsante spento non succede nulla
  clic 300 212; clic 761 593 $W; shot salva_elenco_slot1_premuto
  if [ "$ROTTO" = 1 ]; then xdotool key Return; sleep 2; else annulla; fi; md5
  salva_menu; griglia; shot salva_griglia; clic 722 247 3; shot salva_griglia_clic_slot1
  # sulla griglia uno slot acceso apre la finestra del nome (Esc la chiude e si torna alla griglia)
  [ "$ROTTO" = 1 ] && { xdotool key Escape; sleep 2; }; md5; elenco; annulla
}
CASO=$1; LOG=$S/prova_$CASO.txt; : > $LOG
case $CASO in
  dos)
    avvia
    finestre_salva
    carica_menu; clic 300 212; shot carica_elenco_slot1; clic 761 593 $W; shot caricato_slot1; pos
    salva_menu; clic 300 229; clic 761 593 $W; shot salvato_slot2; nota "  saves: $(ls $S/svm_$CASO/saves | tr '\n' ' ')"
    carica_menu; clic 300 229; shot carica_elenco_slot2; clic 501 593 3; shot conferma_elimina_slot2; clic 453 396 3
    shot dopo_elimina_slot2; annulla; nota "  saves: $(ls $S/svm_$CASO/saves | tr '\n' ' ')"
    ./svm.sh ferma $CASO > /dev/null ;;
  vecchio)
    VECCHIO=$S/slot_vecchio.sav avvia; md5
    finestre_salva
    carica_menu; clic 300 212; shot carica_elenco_slot1; clic 761 593 $W; shot caricato_slot1; pos
    carica_menu; clic 300 212; clic 501 593 3; shot conferma_elimina_slot1; clic 453 396 3; clic 300 212
    shot dopo_elimina_slot1; annulla; nota "  saves: $(ls $S/svm_$CASO/saves | tr '\n' ' ')"
    salva_menu; clic 300 212; shot salva_elenco_slot1_dopo_elimina; annulla
    ./svm.sh ferma $CASO > /dev/null ;;
  prima|pulito)
    B=$S/scummvm.prima; [ $CASO = pulito ] && B=$S/pulito/scummvm
    VECCHIO=$S/slot_vecchio.sav avvia $B; md5
    [ $CASO = prima ] && ROTTO=1
    finestre_salva
    ./svm.sh ferma $CASO > /dev/null ;;
  senza)
    VECCHIO=$S/slot_vecchio.sav SLOT_VECCHIO=2 SENZA_SG=1 avvia "" "" --save-slot=2
    nota "  SAVEGAME nel gioco: $(ls -d $S/g_$CASO/SAVEGAME 2>/dev/null || echo nessuno)"; pos
    salva_menu; clic 300 212; shot salva_elenco_slot1; annulla; salva_menu; griglia; shot salva_griglia
    clic 722 247 3; shot salva_griglia_clic_slot1; elenco; annulla
    carica_menu; clic 300 212; shot carica_elenco_slot1; clic 761 593 $W; shot carica_slot1_errore
    xdotool key Return; sleep 2
    ./svm.sh ferma $CASO > /dev/null ;;
  *) sed -n 2,17p "$0"; exit 1 ;;
esac
nota "$CASO: fatto"
