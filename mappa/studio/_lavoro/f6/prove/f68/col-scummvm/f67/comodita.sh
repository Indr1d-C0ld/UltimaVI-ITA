#!/bin/bash
# [collaudo ScummVM F6.8, 15/10/2026: copia di f67/col-scummvm/comodita.sh con scratch .../f68/col-scummvm/f67 e display :82]
# comodita.sh: le comodita' nuove e la modalita' purista (D51 a, F6.7, lavoro motore 1). Oggi non ci sono comodita'
# nuove (mappa_mondo e canto_bardo arrivano coi lavori dopo): fa da comodita' nuova diario_gioco, tolta dalle scelte
# salvate, come le scriverebbe una versione che non la conosce. Si guarda il tasto J: accesa, legge il diario;
# spenta, il gioco risponde «cosa?» (ActionJournal, keybinding/key_actions.cpp).
#   a  file preferenze tutto purista, senza diario_gioco         -> spenta
#   b  file preferenze con portachiavi=si, senza diario_gioco      -> accesa (non era la purista)
#   c  niente file (SENZA_U6=1), impostazioni del dominio tutte puriste, senza diario_gioco -> spenta
#   d  niente file e niente impostazioni                           -> accesa (tutte accese di serie)
#   e  file preferenze con le sole voci che restano in purista (dispensa, parole) e la posizione -> accesa
# In ogni caso il file preferenze non si riscrive (md5 prima e dopo).
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/col-scummvm/f67
PURISTA="dispensa_sicura=si
portachiavi=no
reagenti_mancanti=no
reagenti_compagnia=no
parole_accentate=si
ora_lune=no
portali_combattimento=no
posizione_mappa_web=si"
for c in ${*:-a b c d e}; do
  N=com_$c
  ./svm.sh prepara $N "$PWD/scenari/base.json" > /dev/null 2>&1 || exit 1
  P=$S/sito_$N/privato/telemetria/preferenze
  mkdir -p $S/svm_$N
  rm -f $S/svm_$N/extra.ini
  case $c in
    a) echo "$PURISTA" > $P ;;
    b) echo "$PURISTA" | sed 's/portachiavi=no/portachiavi=si/' > $P ;;
    c) echo "$PURISTA" | grep -v posizione | sed 's#^\([a-z_]*\)=si#ultima6/comodita/\1=yes#; s#^\([a-z_]*\)=no#ultima6/comodita/\1=no#' > $S/svm_$N/extra.ini ;;
    d) ;;
    e) printf 'dispensa_sicura=si\nparole_accentate=si\nposizione_mappa_web=si\n' > $P ;;
  esac
  M0=$([ -f $P ] && md5sum < $P)
  if [ $c = c ] || [ $c = d ]; then SENZA_U6=1 ./svm.sh avvia $N; else ./svm.sh avvia $N; fi
  sleep 8
  ./svm.sh k j sleep:1.2 shot:$N
  ./svm.sh ferma $N > /dev/null
  M1=$([ -f $P ] && md5sum < $P)
  convert $S/foto/$N.png -crop 300x180+535+400 +repage $S/foto/c_$N.png
  echo "caso $c: file preferenze $( [ -z "$M0" ] && echo assente || { [ "$M0" = "$M1" ] && echo invariato || echo RISCRITTO; } ); schermata foto/c_$N.png"
done
