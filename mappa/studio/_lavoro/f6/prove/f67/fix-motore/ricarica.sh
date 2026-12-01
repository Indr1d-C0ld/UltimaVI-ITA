#!/bin/bash
# ricarica.sh: copia di ../col-scummvm/ricarica.sh per le correzioni del motore F6.7 (fix-motore; display :92, BIN=binario). Lo
# scenario della F6.1 (../../f61/dialoghi/scenari/f61_arrivo.json: 18:50, compagnia ferma nella taverna, Ariana al
# Conservatorio), la traccia minuto per minuto (dat_traccia.py in SCRATCH/dati_traccia). Si salva subito con «s»
# (Nuovo salvataggio, «taverna», slot 2), 20 turni (Ariana compare alle 19:01 e cammina), Ctrl+L (l'ultimo
# salvataggio: di nuovo le 18:50), altri 40 turni. Esito in ricarica_traccia.txt: la seconda volta Ariana prende il
# lavoro 0x86 alle 19:01 ma resta a 290,394 fino alle 19:30 (u6/actor.lua, g_walk_in_tried non si azzera al caricamento).
# Con DATI_PROVA=cartella e NOME=nome: un altro ultima.dat (per esempio dat_correzione.py, la correzione proposta) e un
# altro nome per la partita e per il file della traccia.
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f67/fix-motore
k() { ./svm.sh k "$@" 2>&1 | grep -v -e 'X Error' -e opcode -e 'Resource id' -e 'Serial' -e XGetInputFocus; }
[ -d $S/dati_traccia ] || python3 dat_traccia.py $S/dati_traccia 1 13 99 108 136
N=${NOME:-ricarica}
./svm.sh prepara $N /data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f61/dialoghi/scenari/f61_arrivo.json > /dev/null 2>&1
DATI=${DATI_PROVA:-$S/dati_traccia} ./svm.sh avvia $N > /dev/null; sleep 9
k s sleep:2 click:106,103 sleep:1.5 type:taverna Return sleep:2
for i in $(seq 20); do k space; done; sleep 1
k ctrl+l sleep:5
for i in $(seq 40); do k space; done; sleep 1
python3 traccia.py $S/sito_$N/privato/telemetria 1 13 > ${NOME:-ricarica}_traccia.txt
./svm.sh ferma $N > /dev/null
grep -n ' 19:0[0-3] \| 19:30 ' ${NOME:-ricarica}_traccia.txt
