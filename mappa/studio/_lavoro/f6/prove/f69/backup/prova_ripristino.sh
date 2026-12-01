#!/bin/bash
# F6.9, backup: la prova del ripristino di un'istantanea vera di ~/backup-u6.
#   1. rilettura dell'istantanea contro il suo MANIFESTO.md5 (backup.py --verifica)
#   2. ripristino in una cartella NUOVA dello scratch (backup_ripristina.py --in), riletto contro il manifesto
#   3. confronto del ripristino con gli originali di oggi (backup_ripristina.py --confronta)
#   4. la build --out dal ripristino, confrontata al byte con la build --out dal progetto
#   5. la patch di ScummVM del ripristino su un albero pulito: i file che tocca estratti da v2.9.0 (git archive
#      del repository ripristinato), git apply, e il risultato confrontato coi sorgenti ripristinati
#   6. git fsck del repository ripristinato
# Uso: prova_ripristino.sh [SCRATCH] [ISTANTANEA]   (di serie lo scratch della sessione e l'ultima)
# Lo scratch si svuota alla fine (tranne il registro, che va in questa cartella: prova_ripristino.log).
set -u
QUI="$(cd "$(dirname "$0")" && pwd)"
PROG=/data/claude/ultima6
SCR="${1:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f69/backup/ripristino}"
IST="${2:-ultima}"
LOG="$QUI/prova_ripristino.log"
exec > >(tee "$LOG") 2>&1
fallite=0
esito() { if [ "$1" -eq 0 ]; then echo "ok    $2"; else echo "NO    $2 (uscita $1)"; fallite=$((fallite + 1)); fi; }

echo "== $(date '+%F %T') prova del ripristino, istantanea $IST, in $SCR"
[ -e "$SCR" ] && { echo "$SCR esiste gia': la tolgo"; rm -rf --one-file-system "$SCR"; }
mkdir -p "$SCR"

if [ "$IST" = ultima ]; then
    python3 "$PROG/tools/backup.py" --verifica; esito $? "1 l'istantanea riletta contro il suo MANIFESTO.md5"
else
    python3 "$PROG/tools/backup.py" --verifica "$IST"; esito $? "1 l'istantanea riletta contro il suo MANIFESTO.md5"
fi

python3 "$PROG/tools/backup_ripristina.py" --istantanea "$IST" --in "$PROG/ripristino-no"; r=$?
[ $r -eq 2 ] && [ ! -e "$PROG/ripristino-no" ]; esito $? "2 il ripristino dentro il progetto si rifiuta"
python3 "$PROG/tools/backup_ripristina.py" --istantanea "$IST" --in "$SCR/r"; r=$?
esito $r "2 ripristino in una cartella nuova, riletto contro il manifesto"
[ -d "$SCR/r/progetto" ] || { echo "== il ripristino non c'e': mi fermo"; rm -rf --one-file-system "$SCR"; exit 1; }
R="$SCR/r/progetto"

python3 "$PROG/tools/backup_ripristina.py" --confronta "$SCR/r"; esito $? "3 il ripristino confrontato con gli originali"

python3 "$R/tools/u6it.py" build --out "$SCR/build-ripristino" | tail -1; a=${PIPESTATUS[0]}
python3 "$PROG/tools/u6it.py" build --out "$SCR/build-progetto" | tail -1
diff -r "$SCR/build-ripristino" "$SCR/build-progetto" && [ $a -eq 0 ]
esito $? "4 la build --out dal ripristino riesce ed e' uguale al byte a quella dal progetto"
diff -r "$R/build/ul6/SAVEGAME" "$PROG/build/ul6/SAVEGAME" && cmp -s "$R/build/ul6/CONFIG.U6" "$PROG/build/ul6/CONFIG.U6"; esito $? "4 la partita originale (build/ul6/SAVEGAME) e' nel ripristino"

PATCH="$R/tools/scummvm-it.patch"
PUL="$SCR/albero-pulito"
mkdir -p "$PUL"
git -C "$R/scummvm-it" apply --numstat "$PATCH" | cut -f3 > "$SCR/file-patch.txt"
esistenti=$(while read -r f; do git -C "$R/scummvm-it" cat-file -e "v2.9.0:$f" 2>/dev/null && echo "$f"; done < "$SCR/file-patch.txt")
# shellcheck disable=SC2086
git -C "$R/scummvm-it" archive v2.9.0 -- $esistenti | tar -x -C "$PUL"
echo "patch: $(wc -l < "$SCR/file-patch.txt") file, $(echo "$esistenti" | wc -w) presi da v2.9.0, gli altri nuovi"
(cd "$PUL" && git apply --check "$PATCH" && git apply "$PATCH"); esito $? "5 la patch del ripristino si applica a v2.9.0 pulita"
diversi=0
while read -r f; do
    if ! cmp -s "$PUL/$f" "$R/scummvm-it/$f"; then
        diversi=$((diversi + 1))
        if cmp -s "$R/scummvm-it/$f" "$PROG/scummvm-it/$f"; then
            echo "   $f: la patch non e' aggiornata a questo file (uguale nel progetto: la patch e' indietro anche li')"
        else
            echo "   $f: diverso"
        fi
    fi
done < "$SCR/file-patch.txt"
[ $diversi -eq 0 ] && [ -s "$SCR/file-patch.txt" ]; esito $? "5 v2.9.0 piu' la patch da' i sorgenti ripristinati ($diversi file diversi)"

git -C "$R/scummvm-it" fsck --no-progress --connectivity-only >/dev/null; esito $? "6 git fsck del repository di scummvm-it ripristinato"

echo "== $(date '+%F %T') fine: $fallite prove fallite"
du -sh "$SCR/r" | sed 's/^/ripristino: /'
rm -rf --one-file-system "$SCR"
exit $((fallite > 0))
