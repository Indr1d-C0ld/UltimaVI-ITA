#!/bin/bash
# Serve in locale il sito della Mappa (la cartella U6_SITO, di serie sito/ nel progetto: la prepara
# mappa/pubblica.sh) con il server integrato di PHP, su http://127.0.0.1:8080 (o la porta data: servi.sh 8090).
# I moduli di PHP che al sistema mancano (mbstring, pdo_sqlite, gd) si prendono dai pacchetti di Debian,
# scaricati con «apt-get download» ed estratti in scummvm-dipendenze/php/: niente si installa nel sistema.
set -e
QUI="$(cd "$(dirname "$0")/.." && pwd)"
SITO="${U6_SITO:-$QUI/sito}"
DIP="$QUI/scummvm-dipendenze/php"
VER="$(php -r 'echo PHP_MAJOR_VERSION.".".PHP_MINOR_VERSION;')"
EST="$(php -r 'echo ini_get("extension_dir");')"
[ -d "$SITO" ] || { echo "servi.sh: manca $SITO (prima mappa/pubblica.sh)" >&2; exit 1; }
ARG=()
for m in mbstring pdo_sqlite gd; do
    php -m | grep -qix "$m" && continue
    if [ ! -f "$DIP$EST/$m.so" ]; then
        mkdir -p "$DIP"
        (cd "$DIP" && apt-get download "php$VER-mbstring" "php$VER-sqlite3" "php$VER-gd" libonig5 \
            && for f in *.deb; do dpkg -x "$f" .; done)
    fi
    ARG+=(-d "extension=$DIP$EST/$m.so")
done
exec php "${ARG[@]}" -S "127.0.0.1:${1:-8080}" -t "$SITO"
