#!/bin/bash
# prima.sh SCRATCH : scrive SCRATCH/scummvm_prima, il binario di scummvm-it con engines/engine.cpp com'e'
# in v2.9.0 (tutto il resto uguale), per vedere i messaggi di prima accanto a quelli di adesso.
# Non tocca l'albero: compila il vecchio engine.cpp in SCRATCH (senza i file .d delle dipendenze),
# copia libengines.a in SCRATCH, ci rimette dentro il vecchio engine.o e rilinka con il comando di make.
set -e
S=${1:?uso: prima.sh SCRATCH}
mkdir -p "$S/arprima"
cd /data/claude/ultima6/scummvm-it
git show v2.9.0:engines/engine.cpp > "$S/engine_v290.cpp"
CC=$(make -n -W engines/engine.cpp engines/engine.o | grep -o 'g++ .* -c engines/engine.cpp -o engines/engine.o')
CC=$(echo "$CC" | sed 's/-MMD -MF "[^"]*" -MQ "[^"]*" -MP //; s# -c engines/engine.cpp -o engines/engine.o##')
eval "$CC -c \"$S/engine_v290.cpp\" -o \"$S/arprima/engine.o\""
cp engines/libengines.a "$S/arprima/libengines.a"
(cd "$S/arprima" && ar r libengines.a engine.o)
# ATTENZIONE: la regola del link comincia con «+» (Makefile.common:132), che make esegue anche con -n:
# senza LD="echo g++" questa riga rilinkerebbe scummvm-it/scummvm. Cosi' make stampa il comando e basta
LINK=$(make -n -W engines/engine.cpp LD="echo g++" | grep '^g++ .* -o scummvm$')
LINK=$(echo "$LINK" | sed "s# engines/libengines.a # $S/arprima/libengines.a #; s# -o scummvm# -o $S/scummvm_prima#")
eval "$LINK"
cmp -s "$S/scummvm_prima" scummvm && { echo "ERRORE: uguale al binario di adesso"; exit 1; }
echo "scritto $S/scummvm_prima"
