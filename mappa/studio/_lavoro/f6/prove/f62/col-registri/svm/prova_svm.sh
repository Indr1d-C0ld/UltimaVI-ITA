#!/bin/bash
# COPIA del verificatore dei registri (F6.5), da f65/dialoghi-b/prova_svm.sh: uscite in $COL_ESITI (scratch).
# F6.5, la resurrezione pagata (dialoghi-b): una prova in ScummVM, dall'inizio alla fine, con svm.sh e svm_chiedi.py.
#   prova_svm.sh SCENARIO [RISPOSTA]     (RISPOSTA di serie y)
# svm.sh prepara (banco.py genera lo scenario, copia della build di prova col SAVEGAME generato, un sito di prova),
# svm.sh avvia (la COPIA del binario, slot 1 «Salvataggio Originale», configurazione e XDG in scratch), aspetta il
# vivo.json, parla col guaritore a est (t, Right, Return), risponde, chiude il colloquio, rilegge il vivo.json e chiude ScummVM
# per PID. Qui restano le pagine (schermate/scummvm/SCENARIO_*), i due vivo.json (salvataggi/SCENARIO_svm/) e
# l'oro membro per membro prima e dopo (oro.txt, da svm_oro.py). Il salvataggio dell'originale non c'entra: ScummVM non
# salva niente (nessun Ctrl+S).
Q=$(cd "$(dirname "$0")" && pwd)
S=${COL_SCRATCH:?serve COL_SCRATCH}
O=${COL_ESITI:-$S/esiti}
N=$1; R=${2:-y}
D=$O/salvataggi/${N}_svm
V=$S/sito_$N/privato/vivo.json
mkdir -p "$D" "$O/schermate/scummvm"
rm -f "$S/foto/${N}_"*
bash "$Q/svm.sh" prepara "$N" "$Q/scenari/$N.json" > "$D/prepara.txt" 2>&1 || { echo "prepara fallito"; exit 1; }
bash "$Q/svm.sh" avvia "$N" > "$D/avvia.txt" 2>&1
for i in $(seq 1 60); do [ -s "$V" ] && break; sleep 1; done
sleep 6
cp "$V" "$D/vivo_prima.json"
bash "$Q/svm.sh" k "shot:${N}_00_caricata" > /dev/null
python3 "$Q/svm_chiedi.py" "${N}_a_parla" 'k:t,Right,Return' "k:$R" > /dev/null
# il congedo: finche' il vivo.json dice che il colloquio e' aperto («dialogo», il numero del PNG; N:misc/live_state.cpp:
# 254-257) si preme Return, che porta avanti una pausa oppure, al «dite:», manda la riga vuota che Nuvie legge come
# «bye» (N:core/converse.cpp:550-551); Tobatha puo' rispondere «Eh?» e si ripete. Al piu' 12 volte, con una schermata
for i in $(seq 1 12); do
  d=$(python3 -c "import json; print(json.load(open('$V')).get('dialogo', 0))" 2>/dev/null)
  [ "$d" = 0 ] && break
  bash "$Q/svm.sh" k Return sleep:2.5 "shot:${N}_b_congedo_$i" > /dev/null
done
echo "dialogo alla fine: $(python3 -c "import json; print(json.load(open('$V')).get('dialogo', 0))")" > "$D/congedo.txt"
sleep 3
bash "$Q/svm.sh" k "shot:${N}_90_dopo" > /dev/null
cp "$V" "$D/vivo_dopo.json"
bash "$Q/svm.sh" ferma "$N" > /dev/null
for f in "$S/foto/${N}_"*.png; do
  case "$f" in
    *.full.png) ;;
    *_b_congedo_*|*_00_caricata*|*_90_dopo*) convert "$f" -crop 640x400+192+184 +repage "$O/schermate/scummvm/$(basename "$f")" ;;
    *) cp "$f" "$O/schermate/scummvm/" ;;
  esac
done
python3 "$Q/svm_oro.py" "$D/vivo_prima.json" "$D/vivo_dopo.json" > "$D/oro.txt" 2>&1
rm -rf "$S/g_$N" "$S/sg_$N" "$S/svm_$N" "$S/sito_$N"
echo "== $N (ScummVM)"
cat "$D/oro.txt"
