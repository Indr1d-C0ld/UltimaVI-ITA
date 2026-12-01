#!/bin/bash
# shot.sh NOME : schermata di :76 in SCRATCH/NOME.png
S=${SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f60/slot}
DISPLAY=:76 import -window root "$S/$1.png"
