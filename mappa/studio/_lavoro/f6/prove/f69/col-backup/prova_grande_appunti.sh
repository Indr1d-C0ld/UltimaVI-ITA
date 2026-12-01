#!/bin/sh
# Un file grande (rado) messo da www-data in appunti/: il tetto MAX_NON_FIDATI si guarda solo dopo la copia.
# Per non riempire lo scratch il tetto si abbassa a 1 MiB (stesso codice, costante cambiata solo nel processo).
set -u
L=${1:?cartella di lavoro}
rm -rf "$L"; mkdir -p "$L/src/progetto" "$L/src/privato/appunti" "$L/svs" "$L/svc"
echo x > "$L/src/progetto/a.txt"
truncate -s 200M "$L/src/privato/appunti/grande.bin"     # rado: 200 MB apparenti, 0 occupati
du -k --apparent-size "$L/src/privato/appunti/grande.bin"; du -k "$L/src/privato/appunti/grande.bin"
cat > "$L/tetto.py" <<'PY'
import sys, runpy
sys.path.insert(0, '/data/claude/ultima6/tools')
import backup
backup.MAX_NON_FIDATI = 1 << 20
sys.argv = ['backup.py'] + sys.argv[1:]
sys.exit(backup.main())
PY
cd /
env -i HOME="$HOME" PATH=/usr/bin:/bin /usr/bin/python3 "$L/tetto.py" --silenzioso --dest "$L/dest" \
  --sorgente progetto="$L/src/progetto" --sorgente privato="$L/src/privato" \
  --sorgente scummvm-salvataggi="$L/svs" --sorgente scummvm-config="$L/svc"
echo "uscita=$?"
ls "$L/dest/istantanee"
find "$L/dest/istantanee" -name grande.bin -exec du -k {} \;
