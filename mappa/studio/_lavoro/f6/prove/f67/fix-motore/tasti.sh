#!/bin/bash
# tasti.sh: copia di ../col-scummvm/collaudo.sh per le correzioni del motore F6.7 (fix-motore, 14/10/2026): i casi
# dei tasti (strumenti e modificatori, finestra di testo e tasti tenuti), col binario scelto (BIN=..., di serie
# SCRATCH/scummvm) e svm.sh di questa cartella (display :92, tutto in SCRATCH). Scenari in ../m1/scenari, ../m2/scenari, ../m3; schermate in SCRATCH/foto.
# Sulla riga di comando i casi (di serie tutti):
#   d51pre   un file preferenze tutto purista COME LO SCRIVEVA IL MOTORE DI PRIMA DELLA F6.7 (otto comodita' e la posizione,
#            senza mappa_mondo ne' canto_bardo), una strofa valida nel privato: le due comodita' nuove nascono spente
#            (vivo.json), W «cosa?», al bivacco nessun canto, il menu Comodita' le mostra a «no»; il file non si riscrive
#   strum2   gli strumenti: cifre del tastierino, W e J mentre si suona, un clic
#   libro_w  use_text_gumps: con un libro aperto W e J non aprono la carta ne' il diario (la finestra li prende)
#   carta_j  la carta aperta, poi J, H, Ctrl+S: la carta si chiude e il tasto non fa altro
#   shift    gli strumenti e un tasto modificatore da solo (Maiuscole, Ctrl, Alt): nell'originale un modificatore da solo non da'
#            nessun tasto al gioco, quindi non dovrebbe smettere di suonare
#   ripeti   use_text_gumps: un tasto tenuto premuto (1,5 s; la ripetizione di X parte dopo 660 ms) che apre la finestra
#            di testo: J per il diario, Invio per il libro lungo (0,25 s e 1,5 s); la carta con W tenuto, per confronto
#   ripeti_pergamena  lo stile di serie: J tenuto, il diario nella pergamena dei messaggi
#   modificatori  come shift, ma ogni tasto da capo: Ctrl da solo, Alt da solo
#   ripeti2  (fix-motore) come ripeti, con Esc dopo ogni prova: la carta, il libro e il diario restano aperti
#   cartello (fix-motore) la finestra del cartello: Invio tenuto, Maiuscole e Alt da soli, poi un tasto
#   maiuscole (fix-motore) Maiuscole da sola nel modo normale e dentro Guarda (cartello sopra l'Avatar)
#   libro_tasti   (fix-motore) il libro lungo con use_text_gumps: Maiuscole, Ctrl, Alt da soli, Giu' e PagGiu' tenuti,
#            Invio tenuto, Esc
cd "$(dirname "$0")"
QUI=$PWD
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f67/fix-motore
F=$S/foto
M1=$QUI/../m1/scenari
M2=$QUI/../m2/scenari
M3=$QUI/../m3
mkdir -p $F
export DISPLAY=:92
k() { ./svm.sh k "$@" 2>&1 | grep -v -e XGetInputFocus -e 'X Error' -e 'Major opcode' -e 'Resource id' -e 'Serial number' -e 'Current serial'; }
vivo() { python3 -c "
import json;v=json.load(open('$S/sito_$1/privato/vivo.json'));c=v.get('comodita',{})
print('ora',v.get('ora'),'pos',v.get('x'),v.get('y'),v.get('z'),'canto',v.get('canto'),'cantore',v.get('cantore'),'mappa_mondo',c.get('mappa_mondo'),'canto_bardo',c.get('canto_bardo'),'diario_gioco',c.get('diario_gioco'),'purista',c.get('purista'))"; }
campo_vivo() { python3 -c "import json;print(json.load(open('$S/sito_$1/privato/vivo.json')).get('$2'))"; }
minuti() { python3 -c "import json;h,m=json.load(open('$S/sito_$1/privato/vivo.json'))['ora'].split(':');print(int(h)*60+int(m))"; }
rit() { for f in "$@"; do convert $F/$f.png -crop 300x190+535+395 +repage $F/c_$f.png; done; }   # la pergamena
ritw() { for f in "$@"; do convert $F/$f.png -crop 640x400+192+184 +repage $F/w_$f.png; done; } # la finestra del gioco
prepara() { # NOME SCENARIO [extra.ini] [preferenze]
  ./svm.sh prepara $1 "$2" > /dev/null 2>&1 || { echo "prepara $1 fallita"; exit 1; }
  mkdir -p $S/svm_$1; rm -f $S/svm_$1/extra.ini $S/svm_$1/cfg.ini $S/svm_$1/log.txt
  [ -n "$3" ] && printf '%s\n' "$3" > $S/svm_$1/extra.ini
  [ -n "$4" ] && printf '%s\n' "$4" > $S/sito_$1/privato/telemetria/preferenze
  return 0
}
avvia() { ./svm.sh avvia $1 --save-slot=1 -d1 > /dev/null; sleep 9
  [ "$(campo_vivo $1 combattimento)" = 1 ] && k b sleep:1.2; return 0; }
ferma() { ./svm.sh ferma $1 > /dev/null; }
bivacco() { # NOME ORE GUARDIA [AZIONI]
  local N=$1 ORE=$2 G=$3 T0
  T0=$(minuti $N)
  k r sleep:0.6 type:$ORE sleep:0.6 type:$G
  [ $# -gt 3 ] && k "${@:4}"
  for i in $(seq 1 60); do
    [ $(( ($(minuti $N) - T0 + 1440) % 1440 )) -ge $(( ORE * 60 )) ] && break
    sleep 0.5
  done
  sleep 2
}
PURISTA_PRIMA="dispensa_sicura=si
portachiavi=no
reagenti_mancanti=no
reagenti_compagnia=no
parole_accentate=si
ora_lune=no
portali_combattimento=no
diario_gioco=no
posizione_mappa_web=si"

caso_d51pre() {
  local N=d51pre
  prepara $N $M3/scenari/canto_quattro.json "" "$PURISTA_PRIMA"
  local P=$S/sito_$N/privato/telemetria/preferenze M0
  M0=$(md5sum < $P)
  avvia $N
  echo "d51pre: $(vivo $N)"
  k w sleep:1 shot:d51pre_w; rit d51pre_w
  python3 $M3/scrivi_canto.py $S/sito_$N/privato 701 5 > /dev/null
  bivacco $N 8 2 sleep:4.5 shot:d51pre_bivacco; rit d51pre_bivacco
  echo "d51pre: dopo il bivacco $(vivo $N); log del motore: $(grep -a 'Nuvie: .*song\|Nuvie: .* sang\|comfort .*purist' $S/svm_$N/log.txt | sed 's/^\[[^]]*\] //' | tr '\n' ' ')"
  k Escape sleep:1 click:318,277 sleep:1 shot:d51pre_menu; ritw d51pre_menu
  k Escape sleep:0.8 Escape sleep:0.5
  ferma $N
  echo "d51pre: file preferenze $([ "$M0" = "$(md5sum < $P)" ] && echo invariato || echo RISCRITTO)"
  echo "d51pre: chiavi delle comodita' nel cfg.ini di ScummVM dopo l'uscita: $(grep -c 'comodita' $S/svm_$N/cfg.ini) ($(grep 'comodita' $S/svm_$N/cfg.ini | tr '\n' ' '))"
}

caso_strum2() {
  local N=strum2
  prepara $N $M1/strumento.json
  avvia $N
  local note0
  nota() { grep -h -o '"cosa":"nota","nota":[0-9]' $S/sito_$N/privato/telemetria/SEG-* 2>/dev/null | sed 's/.*://' | tr '\n' ' '; }
  k u sleep:0.4 Right sleep:0.6 1 KP_2 sleep:0.5 shot:strum2_kp; rit strum2_kp
  echo "strum2: dopo 1 e KP2: note $(nota); $(vivo $N)"
  k u sleep:0.4 Right sleep:0.6 3 w sleep:1 shot:strum2_w; rit strum2_w
  echo "strum2: dopo 3 e W: note $(nota)"
  k u sleep:0.4 Right sleep:0.6 4 j sleep:1 shot:strum2_j; rit strum2_j
  echo "strum2: dopo 4 e J: note $(nota)"
  k u sleep:0.4 Right sleep:0.6 5 click:400,200 sleep:1 6 sleep:0.6 shot:strum2_clic; rit strum2_clic
  echo "strum2: dopo 5, un clic sulla mappa e 6: note $(nota); $(vivo $N)"
  ferma $N
}

caso_libro_w() {
  local N=libro_w
  prepara $N $M1/strumento.json "general/use_text_gumps=yes"
  avvia $N
  k l sleep:0.4 Up Return sleep:1.2 shot:libro_w_aperto w sleep:1 shot:libro_w_w; ritw libro_w_aperto libro_w_w
  k l sleep:0.4 Up Return sleep:1.2 j sleep:1.2 shot:libro_w_j; ritw libro_w_j
  k Escape sleep:0.6 w sleep:1 shot:libro_w_dopo Escape sleep:0.6; ritw libro_w_dopo
  echo "libro_w: $(vivo $N)"
  ferma $N
}

caso_carta_j() {
  local N=carta_j
  prepara $N $M2/carta_superficie.json
  avvia $N
  k w sleep:1 j sleep:1 shot:carta_j_j; ritw carta_j_j
  k w sleep:1 h sleep:1.5 shot:carta_j_h; ritw carta_j_h
  k w sleep:1 ctrl+s sleep:1.5 shot:carta_j_s; ritw carta_j_s
  echo "carta_j: $(vivo $N); salvataggi: $(ls $S/svm_$N/saves | tr '\n' ' ')"
  k Escape sleep:0.5
  ferma $N
}

tieni() { # TASTO SECONDI: il tasto tenuto premuto
  local W
  W=$(xdotool search --onlyvisible --class scummvm | tail -1)
  xdotool windowfocus --sync $W 2>/dev/null
  xdotool keydown --window $W $1; sleep $2; xdotool keyup --window $W $1; sleep 0.4
}

caso_shift() {
  local N=shift
  prepara $N $M1/strumento.json
  avvia $N
  nota() { grep -h -o '"cosa":"nota","nota":[0-9]' $S/sito_$N/privato/telemetria/SEG-* 2>/dev/null | sed 's/.*://' | tr '\n' ' '; }
  k u sleep:0.4 Right sleep:0.6 1 Shift_L 2 sleep:0.5 shot:shift_shift; rit shift_shift
  echo "shift: 1, Maiuscole da sola, 2: note $(nota)"
  k Escape sleep:0.5 u sleep:0.4 Right sleep:0.6 3 Control_L 4 sleep:0.5 shot:shift_ctrl; rit shift_ctrl
  echo "shift: 3, Ctrl da solo, 4: note $(nota)"
  k Escape sleep:0.5 u sleep:0.4 Right sleep:0.6 5 Alt_L 6 sleep:0.5 shot:shift_alt; rit shift_alt
  echo "shift: 5, Alt da solo, 6: note $(nota)"
  k Escape sleep:0.5
  ferma $N
}

caso_ripeti() { # la sequenza pulita: ogni finestra si chiude prima della prova dopo (Esc solo se e' aperta)
  local N=ripeti
  prepara $N $M1/strumento.json "general/use_text_gumps=yes"
  python3 - $S/sito_$N/privato/diario_gioco.txt <<'PY'
import sys
open(sys.argv[1], 'w', encoding='latin-1').write('\n'.join('Riga %02d del diario di prova.' % i for i in range(1, 47)) + '\n')
PY
  avvia $N
  tieni w 1.5; sleep 0.5; k shot:ripeti_w_150; ritw ripeti_w_150     # la carta: resta aperta (world_map.cpp scarta le ripetizioni)
  k Escape sleep:0.8
  k l sleep:0.4 Up sleep:0.4; tieni Return 0.25; sleep 0.5; k shot:ripeti_libro_025; ritw ripeti_libro_025
  k Escape sleep:0.8
  k l sleep:0.4 Up sleep:0.4; tieni Return 1.5; sleep 0.5; k shot:ripeti_libro_150; ritw ripeti_libro_150
  tieni j 0.3; sleep 0.5; k shot:ripeti_j_030; ritw ripeti_j_030
  k Escape sleep:0.8
  tieni j 1.5; sleep 0.5; k shot:ripeti_j_150; ritw ripeti_j_150
  echo "ripeti: $(vivo $N)"
  ferma $N
}

caso_ripeti_pergamena() { # lo stile di serie (senza finestre di testo): il diario nella pergamena, J tenuto
  local N=ripeti_perg
  prepara $N $M1/strumento.json
  python3 - $S/sito_$N/privato/diario_gioco.txt <<'PY'
import sys
open(sys.argv[1], 'w', encoding='latin-1').write('\n'.join('Riga %02d del diario.' % i for i in range(1, 47)) + '\n')
PY
  avvia $N
  tieni j 1.5; sleep 0.5; k shot:ripeti_perg_j_150; rit ripeti_perg_j_150
  k Return sleep:0.6 shot:ripeti_perg_j_pag2; rit ripeti_perg_j_pag2
  echo "ripeti_pergamena: $(vivo $N)"
  ferma $N
}

caso_modificatori() { # ognuno da capo: Usa-liuto, 1, il modificatore, 2 (nell'originale: seconda nota), poi a
  local N m
  for m in Control_L Alt_L; do
    N=mod_$m
    prepara $N $M1/strumento.json
    avvia $N
    k u sleep:0.4 Right sleep:0.6 1 sleep:0.5 $m sleep:0.8 2 sleep:0.8 shot:${N}_2; rit ${N}_2
    echo "modificatori, $m: note $(grep -h -o '"cosa":"nota","nota":[0-9]' $S/sito_$N/privato/telemetria/SEG-* 2>/dev/null | sed 's/.*://' | tr '\n' ' '); $(vivo $N); solitario $(campo_vivo $N solitario)"
    k Escape sleep:0.5
    ferma $N
  done
}

caso_ripeti2() { # fix-motore: come ripeti, ma ogni finestra rimasta aperta si chiude con Esc prima della prova dopo (con la
  # correzione restano aperte; la sequenza di ripeti contava sul difetto); alla fine nessuna finestra aperta
  local N=ripeti2
  prepara $N $M1/strumento.json "general/use_text_gumps=yes"
  python3 - $S/sito_$N/privato/diario_gioco.txt <<'PY'
import sys
open(sys.argv[1], 'w', encoding='latin-1').write('\n'.join('Riga %02d del diario di prova.' % i for i in range(1, 47)) + '\n')
PY
  avvia $N
  tieni w 1.5; sleep 0.5; k shot:r2_w_150 Escape sleep:0.8; ritw r2_w_150
  k l sleep:0.4 Up sleep:0.4; tieni Return 0.25; sleep 0.5; k shot:r2_libro_025 Escape sleep:0.8; ritw r2_libro_025
  k l sleep:0.4 Up sleep:0.4; tieni Return 1.5; sleep 0.5; k shot:r2_libro_150 Escape sleep:0.8; ritw r2_libro_150
  tieni j 0.3; sleep 0.5; k shot:r2_j_030 Escape sleep:0.8; ritw r2_j_030
  tieni j 1.5; sleep 0.5; k shot:r2_j_150 Escape sleep:0.8; ritw r2_j_150
  k shot:r2_fine; ritw r2_fine
  echo "ripeti2: $(vivo $N)"
  ferma $N
}

caso_cartello() { # fix-motore: la finestra del cartello (use_text_gumps): Maiuscole da sola non la chiude, Invio tenuto 1,5 s
  # (quello di Guarda) la lascia aperta, un tasto la chiude
  local N=cartello
  prepara $N $QUI/scenari/cartello.json "general/use_text_gumps=yes"
  avvia $N
  k l sleep:0.4 Up sleep:0.4; tieni Return 1.5; sleep 0.5; k shot:ca_invio; ritw ca_invio
  k Shift_L sleep:0.5 Alt_L sleep:0.8 shot:ca_mod; ritw ca_mod
  k a sleep:0.8 shot:ca_chiuso; ritw ca_chiuso
  echo "cartello: $(vivo $N)"
  ferma $N
}

caso_maiuscole() { # fix-motore: Maiuscole da sola nel modo normale (prima: «cosa?») e dentro Guarda (prima: Guarda interrotto)
  local N=maiuscole
  prepara $N $QUI/scenari/cartello.json
  avvia $N
  k Shift_L sleep:0.6 shot:ma_mod; rit ma_mod
  k l sleep:0.4 Shift_L sleep:0.4 Up sleep:0.4 Return sleep:1 shot:ma_guarda; rit ma_guarda
  echo "maiuscole: $(vivo $N)"
  ferma $N
}

caso_libro_tasti() { # fix-motore: nel libro lungo (use_text_gumps) un modificatore da solo non chiude; Giu' e PagGiu' tenuti
  # scorrono ancora (le ripetizioni dei tasti che scorrono passano); Invio tenuto gira una pagina sola
  local N=libro_tasti
  prepara $N $M1/strumento.json "general/use_text_gumps=yes"
  avvia $N
  k l sleep:0.4 Up Return sleep:1.2 shot:lt_aperto; ritw lt_aperto
  k Shift_L sleep:0.5 Control_L sleep:0.5 Alt_L sleep:0.8 shot:lt_mod; ritw lt_mod
  tieni Down 1.5; sleep 0.5; k shot:lt_giu; ritw lt_giu
  k Home sleep:0.5; tieni Next 1.5; sleep 0.5; k shot:lt_paggiu; ritw lt_paggiu
  k Home sleep:0.5; tieni Return 1.5; sleep 0.5; k shot:lt_invio; ritw lt_invio
  k Escape sleep:0.8 shot:lt_chiuso; ritw lt_chiuso
  echo "libro_tasti: $(vivo $N)"
  ferma $N
}

for c in ${*:-d51pre strum2 libro_w carta_j shift ripeti ripeti_pergamena modificatori}; do
  caso_$c
done
