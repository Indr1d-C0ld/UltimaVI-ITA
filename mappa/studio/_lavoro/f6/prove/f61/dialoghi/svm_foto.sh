#!/bin/bash
# svm_foto.sh NOME : schermata di :71 in SCRATCH/svm/foto/NOME.png
S=${SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f61/dialoghi}
mkdir -p $S/svm/foto
DISPLAY=${DISPLAY_F61:-:71} import -window root "$S/svm/foto/$1.png"
echo $S/svm/foto/$1.png
