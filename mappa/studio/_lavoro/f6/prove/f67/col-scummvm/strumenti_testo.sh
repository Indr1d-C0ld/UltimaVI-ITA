#!/bin/bash
# strumenti_testo.sh: gli strumenti come l'originale (D46 a) e la finestra di testo con l'aiuto dei tasti (D47 a), F6.7,
# lavoro motore 1. Scenario scenari/strumento.json (sala del trono, compagnia a 303,352, un liuto a 304,352, un libro
# lungo a 303,351). Schermate in SCRATCH/foto (c_*.png ritagliate), posizioni della compagnia da vivo.json, note suonate
# dal registro degli eventi (uso, cosa nota).
#   strumenti: u+Destra (Usa-liuto), 1 2 3 suonano e si resta; l chiude col prompt senza Guarda; di nuovo, 4 e Giu':
#              chiude, la compagnia non si muove; di nuovo, 5 e Invio: chiude senza «cosa?»; di nuovo, 6 ed Esc: chiude
#              senza menu.
#   testo (use_text_gumps=yes): l, Su, Invio apre il libro; Giu' (una riga), PagGiu', Invio (pagina), PagSu, Fine,
#              Inizio; la compagnia resta dov'e'; Fine e Invio: si chiude; di nuovo e Sinistra: si chiude, la
#              compagnia resta; a finestra chiusa la freccia muove. Rotella col puntatore fuori: scorre; clic fuori:
#              chiude. Poi H, l'aiuto dei tasti.
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f67/col-scummvm
F=$S/foto
pos() { python3 -c "import json;v=json.load(open('$S/sito_$1/privato/vivo.json'));print(v.get('x'),v.get('y'))"; }
rit() { convert $F/$1.png -crop ${2:-300x180+535+400} +repage $F/c_$1.png; }

./svm.sh prepara strum "$PWD/scenari/strumento.json" > /dev/null 2>&1 || exit 1
./svm.sh avvia strum; sleep 8
./svm.sh k u sleep:0.4 Right sleep:0.6 1 2 3 sleep:0.5 shot:s_note l sleep:1 shot:s_lettera
echo "strumenti: dopo la lettera, compagnia a $(pos strum)"
./svm.sh k u sleep:0.4 Right sleep:0.6 4 Down sleep:1 shot:s_freccia
echo "strumenti: dopo la freccia, compagnia a $(pos strum)"
./svm.sh k u sleep:0.4 Right sleep:0.6 5 Return sleep:1 shot:s_invio u sleep:0.4 Right sleep:0.6 6 Escape sleep:1 shot:s_esc
echo "strumenti: alla fine, compagnia a $(pos strum)"
echo "note nel registro: $(grep -h -o '"cosa":"nota","nota":[0-9]' $S/sito_strum/privato/telemetria/SEG-* | sed 's/.*://' | sort | tr '\n' ' ')"
./svm.sh ferma strum > /dev/null
for f in s_note s_lettera s_freccia s_invio s_esc; do rit $f; done

./svm.sh prepara testo "$PWD/scenari/strumento.json" > /dev/null 2>&1 || exit 1
mkdir -p $S/svm_testo; echo 'general/use_text_gumps=yes' > $S/svm_testo/extra.ini
./svm.sh avvia testo; sleep 8
./svm.sh k l sleep:0.4 Up Return sleep:1.2 shot:t_aperta Down sleep:0.6 shot:t_giu Next sleep:0.6 shot:t_pagg Return sleep:0.6 shot:t_invio Prior sleep:0.6 shot:t_pagsu End sleep:0.6 shot:t_fine Home sleep:0.6 shot:t_inizio
echo "testo: con la finestra aperta, compagnia a $(pos testo)"
./svm.sh k End sleep:0.4 Return sleep:0.8 shot:t_chiusa_invio
./svm.sh k l sleep:0.4 Up Return sleep:1.2 Left sleep:0.8 shot:t_chiusa_sinistra
echo "testo: chiusa con Sinistra, compagnia a $(pos testo)"
./svm.sh k l sleep:0.4 Up Return sleep:1.2
export DISPLAY=:81; W=$(xdotool search --onlyvisible --class scummvm | tail -1)
xdotool mousemove --window $W 600 60; sleep 0.3; xdotool click 5; sleep 0.3; xdotool click 5; sleep 0.6
./svm.sh k shot:t_rotella click:600,60 sleep:0.8 shot:t_clic Right sleep:1
sleep 0.5; echo "testo: freccia a finestra chiusa, compagnia a $(pos testo)"
./svm.sh k h sleep:1.5 shot:t_aiuto Escape sleep:0.5
./svm.sh ferma testo > /dev/null
for f in t_aperta t_giu t_pagg t_invio t_pagsu t_fine t_inizio t_rotella; do rit $f 440x240+296+268; done
for f in t_chiusa_invio t_chiusa_sinistra t_clic; do rit $f 640x480+192+144; done
rit t_aiuto 560x340+232+176
