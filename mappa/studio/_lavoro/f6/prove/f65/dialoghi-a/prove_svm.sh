#!/bin/bash
# F6.5, consegne, Charlotte e Mortude (dialoghi-a): le prove in ScummVM, una dopo l'altra, con prova_svm.py sulla build
# di prova (BUILD, di serie SCRATCH/build) e gli scenari di scenari/; il binario e' SVM_BINARIO (di serie
# SCRATCH/scummvm, la copia di scummvm-it/scummvm con la correzione della D52). Esiti in SCRATCH/esiti_svm.
#   prove_svm.sh [NOME...]
Q=$(dirname "$(readlink -f "$0")")
P="python3 $Q/prova_svm.py"
T="t Right Return sleep:2"
declare -A V
# nome: scenario|attori|annida|tasti
V[s_sandy_borsa]="f65a_sandy_borsa|1,2,75||$T avanti:4 s sleep:2 avanti:4 n sleep:1.5 avanti:2 type:ciao Return sleep:2 avanti:2"
V[s_sandy_borsa2]="f65a_sandy_borsa2|1,2,75|417@2|$T avanti:4 s sleep:2 avanti:4 n sleep:1.5 avanti:2 type:ciao Return sleep:2 avanti:2"
V[s_sandy_senza]="f65a_sandy_senza|1,2,75||$T avanti:3 type:torta Return sleep:2 avanti:2 type:ciao Return sleep:2 avanti:2"
V[s_eph_borsa]="f65a_eph_borsa|1,2,35||$T avanti:3 type:lente Return sleep:2 avanti:8 type:ciao Return sleep:2 avanti:2"
V[s_eph_spada]="f65a_eph_spada|1,2,35||$T avanti:3 type:lente Return sleep:2 avanti:8 type:ciao Return sleep:2 avanti:2 $T avanti:10 type:ciao Return sleep:2 avanti:2"
V[s_eph_seguito]="f65a_eph_seguito|1,2,35||$T avanti:10 type:ciao Return sleep:2 avanti:2"
V[s_prid_borsa]="f65a_prid_borsa|1,2,61||$T avanti:2 s sleep:2 avanti:3"
V[s_prid_borsa2]="f65a_prid_borsa2|1,2,61|64@2|$T avanti:2 s sleep:2 avanti:3"
V[s_prid_due]="f65a_prid_due|1,2,61||$T avanti:2 s sleep:2 avanti:3"
V[s_prid_senza]="f65a_prid_senza|1,2,61||$T avanti:2 s sleep:2 avanti:1 type:boh Return sleep:2 avanti:4"
V[s_homer_borsa]="f65a_homer_borsa|1,2,116||$T avanti:2 s sleep:2 avanti:2 s sleep:2 avanti:3"
V[s_homer_pronto]="f65a_homer_pronto|1,2,116||$T avanti:2 s sleep:2 avanti:2 s sleep:2 avanti:3"
V[s_homer_senza]="f65a_homer_senza|1,2,116||$T avanti:2 s sleep:2 avanti:2 s sleep:2 avanti:3"
V[s_morch_borsa]="f65a_morch_borsa|1,2,156||t Right Right Return sleep:2 avanti:2 type:scudo Return sleep:2 avanti:1 s sleep:2 avanti:4"
V[s_morch_pronto]="f65a_morch_pronto|1,2,156||t Right Right Return sleep:2 avanti:2 type:scudo Return sleep:2 avanti:1 s sleep:2 avanti:4"
V[s_morch_senza]="f65a_morch_senza|1,2,156||t Right Right Return sleep:2 avanti:2 type:scudo Return sleep:2 avanti:2 type:ciao Return sleep:2 avanti:2"
V[s_char_compagno]="f65a_char_compagno|1,2,95||$T avanti:2 type:lana Return sleep:2 avanti:1 s sleep:2 avanti:2 s sleep:2 avanti:2 type:ciao Return sleep:2 avanti:2"
V[s_char_due]="f65a_char_due|1,2,95||$T avanti:2 type:lana Return sleep:2 avanti:1 s sleep:3 type:2 Return sleep:2 avanti:1 s sleep:2 avanti:2 type:ciao Return sleep:2 avanti:2"
V[s_char_borsa]="f65a_char_borsa|1,2,95||$T avanti:2 type:lana Return sleep:2 avanti:1 s sleep:2 avanti:2 s sleep:2 avanti:2 type:ciao Return sleep:2 avanti:2"
V[s_mortude]="f65a_mortude|1,101||$T avanti:2 type:nome Return sleep:2 avanti:1 type:ciao Return sleep:2 avanti:2 $T avanti:2 type:ciao Return sleep:2 avanti:2"
V[s_anya]="f65a_anya|1,2,15||t Left Left Return sleep:2 avanti:3 type:razioni Return sleep:3 type:1 sleep:3 shot:domanda type:12 sleep:1 shot:risposta Return sleep:2 avanti:3 type:ciao Return sleep:2 avanti:3"
V[s_nomaan]="f65a_nomaan|1,2,44||$T avanti:3 type:Thomas Return sleep:2 avanti:2 type:munizioni Return sleep:3 type:1 sleep:3 type:1 sleep:2 avanti:1 sleep:1 shot:domanda type:12 sleep:1 shot:risposta Return sleep:2 avanti:3 type:ciao Return sleep:2 avanti:3"
V[s_sandy_zaino]="f65a_sandy_zaino|1,2,75||$T avanti:4 s sleep:2 avanti:4 n sleep:1.5 avanti:2 type:ciao Return sleep:2 avanti:2"
V[s_eph_zaino]="f65a_eph_zaino|1,2,35||$T avanti:3 type:lente Return sleep:2 avanti:8 type:ciao Return sleep:2 avanti:2"
V[s_eph_borsa2]="f65a_eph_borsa2|1,2,35|396@2|$T avanti:3 type:lente Return sleep:2 avanti:8 type:ciao Return sleep:2 avanti:2"
V[s_eph_senza]="f65a_eph_senza|1,2,35||$T avanti:3 type:lente Return sleep:2 avanti:2 type:ciao Return sleep:2 avanti:2"
V[s_prid_zaino]="f65a_prid_zaino|1,2,61||$T avanti:2 s sleep:2 avanti:3"
V[s_homer_zaino]="f65a_homer_zaino|1,2,116||$T avanti:2 s sleep:2 avanti:2 s sleep:2 avanti:3"
V[s_homer_borsa2]="f65a_homer_borsa2|1,2,116|81@2|$T avanti:2 s sleep:2 avanti:2 s sleep:2 avanti:3"
V[s_morch_zaino]="f65a_morch_zaino|1,2,156||t Right Right Return sleep:2 avanti:2 type:scudo Return sleep:2 avanti:1 s sleep:2 avanti:4"
V[s_morch_borsa2]="f65a_morch_borsa2|1,2,156|16@2|t Right Right Return sleep:2 avanti:2 type:scudo Return sleep:2 avanti:1 s sleep:2 avanti:4"
V[s_char_senza]="f65a_char_senza|1,2,95||$T avanti:2 type:lana Return sleep:2 avanti:1 s sleep:2 avanti:2 type:ciao Return sleep:2 avanti:2"
ORDINE="s_sandy_zaino s_sandy_borsa s_sandy_borsa2 s_sandy_senza s_eph_zaino s_eph_borsa s_eph_borsa2 s_eph_senza s_eph_spada s_eph_seguito s_prid_zaino s_prid_borsa s_prid_borsa2 s_prid_due s_prid_senza s_homer_zaino s_homer_borsa s_homer_borsa2 s_homer_pronto s_homer_senza s_morch_zaino s_morch_borsa s_morch_borsa2 s_morch_pronto s_morch_senza s_char_compagno s_char_due s_char_borsa s_char_senza s_mortude s_anya s_nomaan"
[ $# -gt 0 ] && ORDINE="$*"
for n in $ORDINE; do
  IFS='|' read -r sc att ann seq <<< "${V[$n]}"
  [ -n "$sc" ] || { echo "prova sconosciuta: $n"; continue; }
  extra=""; [ -n "$ann" ] && extra="--annida $ann"
  echo "=== $n ($sc) $(date +%H:%M:%S) ${SVM_NOME:-}"
  timeout 900 $P $n$SVM_SUFFISSO $sc --attori $att $extra -- $seq 2>&1 | grep -E "^(karma|flag|compagnia|errore|binario)" | sed 's/^/  /'
done
