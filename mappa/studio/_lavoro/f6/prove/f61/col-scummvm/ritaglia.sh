#!/bin/bash
# ritaglia.sh USCITA NOME... : mette in fila (3 per riga) la pergamena dei messaggi delle schermate SCRATCH/foto/NOME.png
# (finestra di ScummVM a 192,144 su Xvfb 1024x768, gioco a 640x400 da 192,184) in SCRATCH/foto/USCITA.png
S=${COL_SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f61/col-scummvm}
cd "$S/foto" || exit 1
U=$1; shift
i=0; righe=()
for n in "$@"; do convert "$n.png" -crop 300x188+535+396 +repage "_t_$n.png"; done
set -- "${@/#/_t_}"; set -- "${@/%/.png}"
while [ $# -gt 0 ]; do
  r=("$1" "${2:-}" "${3:-}"); r=(${r[@]}); convert "${r[@]}" -bordercolor gray -border 2 +append "_r_$i.png"; righe+=("_r_$i.png"); i=$((i+1)); shift 3 2>/dev/null || shift $#
done
convert "${righe[@]}" -append "$U.png"; rm -f _t_*.png _r_*.png; echo "$S/foto/$U.png"
