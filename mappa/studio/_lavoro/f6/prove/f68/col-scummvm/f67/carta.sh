#!/bin/bash
# [collaudo ScummVM F6.8, 15/10/2026: copia di f67/col-scummvm/carta.sh con scratch .../f68/col-scummvm/f67 e display :82]
# carta.sh: copia di ../m2/carta.sh per il collaudo ScummVM della F6.7 (col-scummvm: display :82, SCRATCH .../f67/col-scummvm, scenari di ../m2).
# Originale: la carta di Britannia (comodita' mappa_mondo, D42-D45 a, F6.7 lavoro motore 2), provata nel gioco con svm.sh
# (display :72, tutto in SCRATCH). Scenari del banco in scenari/; schermate in SCRATCH/foto (c_*.png: ritagli della
# finestra del gioco, 640x400). Sulla riga di comando i casi da fare (di serie tutti):
#   sup     stile originale, in superficie (carta_superficie.json): W, il lampeggio, frecce, Invio (i gradi nella
#           pergamena come il sestante), Esc, W due volte, due clic, clic fuori, tasto destro, il tempo fermo;
#           la sfera di cristallo (INT dell'Avatar a 45 nella copia: il tiro che ferisce non scatta) con la carta, le
#           frecce, Invio, l'occhio del mago, Esc e «Fatto»; la sfera e poi Esc sulla carta
#   sot     sotterraneo (carta_sotterraneo.json, livello 1): W una riga sola; la sfera chiede i gradi, «10n» e «5w»
#   garg    Terra dei Gargoyle (carta_gargoyle.json, livello 5): W una riga sola; la sfera chiede i gradi
#   pur     superficie, file preferenze della modalita' purista con mappa_mondo=no: W «cosa?», la sfera chiede i gradi
#   d51a    superficie, file preferenze tutto purista ma senza mappa_mondo (come lo scriveva il motore di prima):
#           la comodita' nasce spenta, W «cosa?»; il file non si riscrive
#   d51b    come d51a ma con portachiavi=si: non e' la purista, la comodita' nasce accesa, W apre la carta
#   nuovo   stile nuovo (video/game_style=new) a 640x400: W, frecce, Invio; la sfera con la carta
#   grande  stile original+_full_map a 640x400: W; la sfera con la carta
#   tasti   nessun tasto rubato: aiuto dei tasti (H); W in un dialogo con Dupre («wow»: il primo tasto dopo il saluto
#           va perso anche se e' una «a», quindi prima una «a»); W durante Guarda- (annulla, come
#           J); W nel lancio di un incantesimo (carta_magia.json: la sillaba Wis); W dopo dialogo e incantesimo
#   mirino, mirino_nuovo  il colore del mirino (§4.2), nello stile originale e nel nuovo: castello, pixel bianco, palude, mare
#   menu    il menu Comodita': la nona riga, la modalita' purista la spegne, W «cosa?»
#   ferita  la sfera con l'INT vera dell'Avatar (16): il tiro che puo' ferire viene prima della carta, come prima
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/col-scummvm/f67
F=$S/foto
SC=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f67/m2/scenari
vivo() { python3 -c "import json;v=json.load(open('$S/sito_$1/privato/vivo.json'));print('ora',v.get('ora'),'pos',v.get('x'),v.get('y'),v.get('z'),'mappa_mondo',v.get('comodita',{}).get('mappa_mondo'),'purista',v.get('comodita',{}).get('purista'))"; }
rit() { for f in "$@"; do convert $F/$f.png -crop 640x400+192+184 +repage $F/c_$f.png; done; }
int45() { python3 -c "
p='$S/g_$1/SAVEGAME/OBJLIST'; d=bytearray(open(p,'rb').read()); d[0xb00+1]=45; open(p,'wb').write(d)"; }
k() { ./svm.sh k "$@" 2>&1 | grep -v -e XGetInputFocus -e 'X Error' -e 'Major opcode' -e 'Resource id' -e 'Serial number' -e 'Current serial'; }
PURISTA="dispensa_sicura=si
portachiavi=no
reagenti_mancanti=no
reagenti_compagnia=no
parole_accentate=si
ora_lune=no
portali_combattimento=no
diario_gioco=no
posizione_mappa_web=si"
# un caso: NOME SCENARIO [extra.ini] [preferenze]
prepara() {
  ./svm.sh prepara $1 "$SC/$2.json" > /dev/null 2>&1 || { echo "prepara $1 fallita"; exit 1; }
  mkdir -p $S/svm_$1; rm -f $S/svm_$1/extra.ini $S/svm_$1/cfg.ini
  [ -n "$3" ] && printf '%s\n' "$3" > $S/svm_$1/extra.ini
  [ -n "$4" ] && printf '%s\n' "$4" > $S/sito_$1/privato/telemetria/preferenze
  return 0
}
avvia() { ./svm.sh avvia $1 > /dev/null; sleep 9; }
ferma() { ./svm.sh ferma $1 > /dev/null; }

caso_sup() {
  prepara sup carta_superficie; int45 sup; avvia sup
  echo "sup: prima $(vivo sup)"
  k w sleep:1 shot:sup_w sleep:0.2 shot:sup_w_b sleep:0.2 shot:sup_w_c sleep:12
  echo "sup: con la carta aperta da 12 s $(vivo sup)"
  k Right Right Right Right Right Down Down sleep:0.4 shot:sup_mossa Return sleep:0.8 shot:sup_invio
  k w sleep:0.6 Escape sleep:0.8 shot:sup_esc w sleep:0.6 w sleep:0.8 shot:sup_ww
  k w sleep:0.6 click:169,229 sleep:0.3 shot:sup_clic1 click:169,229 sleep:0.8 shot:sup_clic2
  k w sleep:0.6 click:600,300 sleep:0.8 shot:sup_clic_fuori
  export DISPLAY=:82; W=$(xdotool search --onlyvisible --class scummvm | tail -1)
  k w sleep:0.6; xdotool mousemove --window $W 169 229; sleep 0.3; xdotool click 3; sleep 0.8; k shot:sup_destro
  echo "sup: dopo i tasti $(vivo sup)"
  k u sleep:0.4 Right sleep:1 shot:sup_sfera Left Left Up Up Up sleep:0.4 shot:sup_sfera_mossa Return sleep:1.5 shot:sup_occhio Escape sleep:1.2 shot:sup_fatto
  k u sleep:0.4 Right sleep:1 Escape sleep:0.8 shot:sup_sfera_esc
  echo "sup: alla fine $(vivo sup); eventi uso della sfera: $(grep -h -o '"cosa":"sfera[a-z_]*"' $S/sito_sup/privato/telemetria/SEG-* | sort | uniq -c | tr '\n' ' ')"
  ferma sup
  rit sup_w sup_mossa sup_invio sup_esc sup_ww sup_clic1 sup_clic2 sup_clic_fuori sup_destro sup_sfera sup_sfera_mossa sup_occhio sup_fatto sup_sfera_esc
  for f in sup_w sup_w_b sup_w_c; do convert $F/$f.png -crop 60x60+290+290 +repage -filter point -resize 400% $F/z_$f.png; done
  convert $F/z_sup_w.png $F/z_sup_w_b.png $F/z_sup_w_c.png +append $F/z_sup_lampeggio.png
}

caso_sot() {
  prepara sot carta_sotterraneo; int45 sot; avvia sot
  k w sleep:0.8 shot:sot_w u sleep:0.4 Right sleep:1 shot:sot_sfera 1 0 n Return sleep:0.4 5 w sleep:0.5 shot:sot_gradi Return sleep:1.5 shot:sot_occhio Escape sleep:1 shot:sot_fatto
  echo "sot: $(vivo sot)"
  ferma sot; rit sot_w sot_sfera sot_gradi sot_occhio sot_fatto
}

caso_garg() {
  prepara garg carta_gargoyle; int45 garg; avvia garg
  k w sleep:0.8 shot:garg_w u sleep:0.4 Right sleep:1 shot:garg_sfera Escape sleep:0.8
  echo "garg: $(vivo garg)"
  ferma garg; rit garg_w garg_sfera
}

caso_pur() {
  prepara pur carta_superficie "" "$PURISTA
mappa_mondo=no"; int45 pur; avvia pur
  k w sleep:0.8 shot:pur_w u sleep:0.4 Right sleep:1 shot:pur_sfera Escape sleep:0.8
  echo "pur: $(vivo pur)"
  ferma pur; rit pur_w pur_sfera
}

caso_d51() { # d51a, d51b
  local N=$1 P="$PURISTA"
  [ $N = d51b ] && P=$(echo "$PURISTA" | sed 's/portachiavi=no/portachiavi=si/')
  prepara $N carta_superficie "" "$P"
  local M0=$(md5sum < $S/sito_$N/privato/telemetria/preferenze)
  avvia $N; k w sleep:0.8 shot:${N}_w Escape sleep:0.5
  echo "$N: $(vivo $N)"
  ferma $N
  local M1=$(md5sum < $S/sito_$N/privato/telemetria/preferenze)
  echo "$N: file preferenze $([ "$M0" = "$M1" ] && echo invariato || echo RISCRITTO)"
  rit ${N}_w
}

caso_stile() { # nuovo, grande
  local N=$1 STILE=new
  [ $N = grande ] && STILE=original+_full_map
  prepara $N carta_superficie "video/screen_width=640
video/screen_height=400
video/game_width=640
video/game_height=400
video/game_style=$STILE"; int45 $N; avvia $N
  k shot:${N}_0 w sleep:1 shot:${N}_w Right Right Down sleep:0.4 shot:${N}_mossa Return sleep:0.8 shot:${N}_invio
  k u sleep:0.4 Right sleep:1 shot:${N}_sfera Return sleep:1.5 shot:${N}_occhio Escape sleep:1.2 shot:${N}_fatto
  echo "$N: $(vivo $N)"
  ferma $N; rit ${N}_0 ${N}_w ${N}_mossa ${N}_invio ${N}_sfera ${N}_occhio ${N}_fatto
}

caso_tasti() {
  prepara tasti carta_magia; avvia tasti
  k h sleep:1.5 shot:tasti_aiuto
  export DISPLAY=:82; W=$(xdotool search --onlyvisible --class scummvm | tail -1)
  xdotool mousemove --window $W 300 200; sleep 0.3; for i in $(seq 1 7); do xdotool click 5; sleep 0.1; done; sleep 0.6
  k shot:tasti_aiuto2 Escape sleep:0.6
  k l sleep:0.5 w sleep:0.8 shot:tasti_guarda
  k t sleep:0.4 Down sleep:1 shot:tasti_parla Return sleep:4 a sleep:0.5 shot:tasti_saluto w o w sleep:0.5 shot:tasti_wow Return sleep:2 shot:tasti_wow_risposta b y e Return sleep:2 Return sleep:1
  k c sleep:1 w sleep:0.6 shot:tasti_magia Escape sleep:1 shot:tasti_magia_esc
  k w sleep:0.8 shot:tasti_w_dopo Escape sleep:0.6
  ferma tasti; rit tasti_guarda tasti_parla tasti_saluto tasti_wow tasti_wow_risposta tasti_magia tasti_magia_esc tasti_w_dopo
  for f in tasti_aiuto tasti_aiuto2; do convert $F/$f.png -crop 640x480+192+144 +repage $F/c_$f.png; done
}

# il colore del mirino (PROGETTO_F6.md §4.2): il mirino nero sul castello (grigio e blu), su un pixel bianco (43,27,
# uno dei 19 con l'indice 255), sulla palude viola (46,7) e sul mare; nei due stili. Ritagli ingranditi in z_mirino_*.png
caso_mirino() { # mirino (stile originale), mirino_nuovo (stile nuovo a 640x400)
  local N=$1 EXTRA="" OX=240 OY=232 MX=189 MY=209
  if [ $N = mirino_nuovo ]; then
    EXTRA="video/screen_width=640
video/screen_height=400
video/game_width=640
video/game_height=400
video/game_style=new"; OX=384; OY=256; MX=333; MY=233
  fi
  prepara $N carta_superficie "$EXTRA"; avvia $N
  local R6="Right Right Right Right Right Right" U17="Up Up Up Up Up Up Up Up Up Up Up Up Up Up Up Up Up"
  k w sleep:1 shot:${N}_castello $R6 $U17 sleep:0.5 shot:${N}_bianco Right Right Right Up Up Up Up Up Up Up Up Up Up Up Up Up Up Up Up Up Up Up Up sleep:0.5 shot:${N}_palude
  k click:$MX,$MY sleep:0.5 shot:${N}_mare Escape sleep:0.5 # un clic sposta il mirino sul mare (70,60)
  ferma $N
  # il mirino: (37,44) (43,27) (46,7) (70,60); un ritaglio di 21x21 gradi attorno, ingrandito
  local i=0
  for c in 37,44,castello 43,27,bianco 46,7,palude 70,60,mare; do
    IFS=, read cx cy nome <<< "$c"
    local x=$((OX + 2 * cx - 20)) y=$((OY + 2 * cy - 20))
    convert $F/${N}_$nome.png -crop 42x42+$x+$y +repage -filter point -resize 800% $F/z_${N}_$nome.png
  done
  convert $F/z_${N}_castello.png $F/z_${N}_bianco.png $F/z_${N}_palude.png $F/z_${N}_mare.png +append $F/z_${N}.png
  rit ${N}_castello ${N}_bianco ${N}_palude ${N}_mare
}

# il menu Comodita' (Esc, «Comodita'»): la nona riga; «Modalita' purista» e Salva la spengono, il file preferenze e
# vivo.json lo dicono, W risponde «cosa?»
caso_menu() {
  prepara menu carta_superficie; avvia menu
  k Escape sleep:1 click:318,277 sleep:1 shot:menu_comodita click:205,340 sleep:0.6 shot:menu_purista click:405,383 sleep:1 click:318,329 sleep:0.8 w sleep:0.8 shot:menu_w
  echo "menu: $(vivo menu); preferenze: $(grep -v '^#' $S/sito_menu/privato/telemetria/preferenze | tr '\n' ' ')"
  ferma menu; rit menu_comodita menu_purista menu_w
}

caso_ferita() {
  prepara ferita carta_superficie; avvia ferita
  for i in 1 2 3 4 5 6; do k u sleep:0.4 Right sleep:1 shot:ferita_$i space sleep:0.8; done
  echo "ferita: eventi della sfera: $(grep -h -o '"cosa":"sfera[a-z_]*"' $S/sito_ferita/privato/telemetria/SEG-* | tr '\n' ' ')"
  ferma ferita; rit ferita_1 ferita_2 ferita_3 ferita_4 ferita_5 ferita_6
}

for c in ${*:-sup sot garg pur d51a d51b nuovo grande mirino mirino_nuovo tasti menu ferita}; do
  case $c in
    d51a|d51b) caso_d51 $c ;;
    nuovo|grande) caso_stile $c ;;
    mirino|mirino_nuovo) caso_mirino $c ;;
    *) caso_$c ;;
  esac
done
