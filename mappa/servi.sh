#!/bin/bash
# Serve in locale il sito della Mappa (la cartella U6_SITO, di serie sito/ nel progetto: la prepara
# mappa/pubblica.sh) con il server integrato di PHP, su http://127.0.0.1:8090 (o la porta data: servi.sh 8091;
# oppure U6_PORTA=8091).
# - L'instradatore inc/instrada.php fa le veci dei .htaccess, che php -S non legge: nega privato/, inc/ e i file
#   nascosti (403), risponde 404 agli indirizzi che non esistono, 421 a un nome del server (Host) diverso da
#   localhost, 127.0.0.1 e [::1] (altri nomi: U6_HOST=nome1,nome2), e manda le intestazioni di sicurezza.
# - Quattro processi (PHP_CLI_SERVER_WORKERS, di serie 4): una richiesta lenta non ferma lo stato dal vivo.
# - I moduli di PHP che al sistema mancano (mbstring, pdo_sqlite, gd) si prendono dai pacchetti di Debian,
#   scaricati con «apt-get download» ed estratti in scummvm-dipendenze/php/ con le loro librerie (libonig5, libgd3):
#   niente si installa nel sistema. Prima di partire si controlla che i moduli si carichino davvero.
set -e
QUI="$(cd "$(dirname "$0")/.." && pwd)"
SITO="${U6_SITO:-$QUI/sito}"
PORTA="${1:-${U6_PORTA:-8090}}"
DIP="$QUI/scummvm-dipendenze/php"
command -v php >/dev/null || { echo "servi.sh: manca PHP (sudo apt install php-cli php-mbstring php-sqlite3 php-gd)" >&2; exit 1; }
[[ "$PORTA" =~ ^[0-9]{1,5}$ ]] || { echo "servi.sh: porta non valida: $PORTA" >&2; exit 1; }
[ -d "$SITO" ] || { echo "servi.sh: manca $SITO (prima mappa/pubblica.sh)" >&2; exit 1; }
VER="$(php -r 'echo PHP_MAJOR_VERSION.".".PHP_MINOR_VERSION;')"
EST="$(php -r 'echo ini_get("extension_dir");')"

# l'instradatore: quello del sito pubblicato; se il sito e' di prima (pubblicato senza), quello dei sorgenti
INSTRADA="$SITO/inc/instrada.php"
if [ ! -f "$INSTRADA" ]; then
    INSTRADA="$QUI/mappa/web/inc/instrada.php"
    [ -f "$INSTRADA" ] || { echo "servi.sh: manca inc/instrada.php (ripubblicate il sito: mappa/pubblica.sh)" >&2; exit 1; }
    echo "servi.sh: il sito in $SITO non ha inc/instrada.php: uso quello di mappa/web (ripubblicate con mappa/pubblica.sh)" >&2
fi

# le librerie estratte dai pacchetti (libonig per mbstring, libgd per gd) si trovano solo con LD_LIBRARY_PATH
for d in "$DIP"/usr/lib/*-linux-gnu; do
    [ -d "$d" ] && export LD_LIBRARY_PATH="$d${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
done

ARG=(-d display_errors=0 -d log_errors=1)
for m in mbstring pdo_sqlite gd; do
    php -m | grep -qix "$m" && continue
    if [ ! -f "$DIP$EST/$m.so" ]; then
        mkdir -p "$DIP"
        (cd "$DIP" && apt-get download "php$VER-mbstring" "php$VER-sqlite3" "php$VER-gd" libonig5 libgd3 \
            && for f in *.deb; do dpkg -x "$f" .; done) \
            || echo "servi.sh: non riesco a scaricare i moduli di PHP con apt-get download" >&2
        for d in "$DIP"/usr/lib/*-linux-gnu; do
            [[ ":${LD_LIBRARY_PATH:-}:" == *":$d:"* ]] || { [ -d "$d" ] && export LD_LIBRARY_PATH="$d${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"; }
        done
    fi
    if [ -f "$DIP$EST/$m.so" ]; then ARG+=(-d "extension=$DIP$EST/$m.so"); fi
done

# i moduli si caricano davvero? (una libreria che manca: PHP parte lo stesso, e il sito risponderebbe a meta')
MODULI="$(php "${ARG[@]}" -m 2>/dev/null)"
for m in mbstring:mbstring pdo_sqlite:sqlite3; do
    pacchetto="php$VER-${m#*:}"; m="${m%%:*}"
    grep -qix "$m" <<<"$MODULI" || {
        echo "servi.sh: il modulo PHP $m non si carica: installatelo (sudo apt install $pacchetto)" >&2
        php "${ARG[@]}" -m 2>&1 >/dev/null | grep -i "$m" >&2 || true
        exit 1
    }
done
if ! grep -qix gd <<<"$MODULI"; then
    echo "servi.sh: il modulo PHP gd non si carica (sudo apt install php$VER-gd): il sito va, i ritratti personali no" >&2
    SENZA=()                                 # senza la coppia «-d extension=.../gd.so»: niente avvisi a ogni avvio
    for ((i = 0; i < ${#ARG[@]}; i += 2)); do
        [[ "${ARG[i+1]}" == extension=*/gd.so ]] || SENZA+=("${ARG[i]}" "${ARG[i+1]}")
    done
    ARG=("${SENZA[@]}")
fi

export PHP_CLI_SERVER_WORKERS="${PHP_CLI_SERVER_WORKERS:-4}"
exec php "${ARG[@]}" -S "127.0.0.1:$PORTA" -t "$SITO" "$INSTRADA"
