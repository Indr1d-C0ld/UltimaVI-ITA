#!/bin/bash
# ariana.sh: Ariana che arriva alla taverna con la compagnia che la aspetta (F6.7, lavoro motore 1, D40). Lo scenario della
# F6.1 (../../f61/dialoghi/scenari/f61_arrivo.json: 18:50, compagnia ferma a 381,406 nella Taverna del Cinghiale Blu,
# Ariana al Conservatorio a 290,394, il coraggio gia' detto), la traccia minuto per minuto (dat_traccia.py) per 40 turni,
# poi si parla con Ariana (t, tre volte a sinistra, Invio) per vedere che la scena parte. Schermate in SCRATCH/foto.
cd "$(dirname "$0")"
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f67/col-scummvm
./svm.sh prepara ariana /data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f61/dialoghi/scenari/f61_arrivo.json > /dev/null 2>&1
DATI=$S/dati_traccia ./svm.sh avvia ariana
sleep 8
for i in $(seq 40); do ./svm.sh k space; done
sleep 1
./svm.sh k shot:ariana_1930
python3 traccia.py $S/sito_ariana/privato/telemetria 1 13 15 26 --cambi > ariana_traccia.txt
# per parlarle: ./svm.sh k t Left Left Left Return (poi Invio per le pagine); alla fine ./svm.sh ferma ariana
