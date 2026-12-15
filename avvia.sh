#!/bin/bash
# Avvia tutto con un comando: il sito «Britannia, compagno di viaggio» (mappa/servi.sh), il browser sulla sua
# pagina e il gioco col cronista (gioca.sh).
#
#   ./avvia.sh                  sito su http://127.0.0.1:8090/, browser, gioco
#   ./avvia.sh -- ARGOMENTI     gli ARGOMENTI vanno a gioca.sh (e quindi a ScummVM)
#
# Variabili: U6_PORTA (di serie 8090; la 8080 su alcune macchine e' gia' presa), U6_BROWSER=no per non aprire il
# browser, U6_SITO come per gioca.sh e servi.sh.
#
# Se sulla porta risponde gia' il nostro sito (un servi.sh lanciato prima) lo si usa e lo si lascia com'e'.
# Altrimenti il sito parte qui e resta acceso anche dopo che il gioco si chiude, per rileggere il diario: si spegne
# con Ctrl+C in questo terminale, o chiudendolo.
set -u
QUI="$(cd "$(dirname "$0")" && pwd)"
PORTA="${U6_PORTA:-8090}"
URL="http://127.0.0.1:$PORTA/"
[ "${1:-}" = "--" ] && shift

# risponde il nostro sito? (il titolo di ogni pagina finisce con «· Britannia»)
nostro() { curl -s --max-time 2 "$URL" 2>/dev/null | grep -q "<title>[^<]*Britannia"; }
occupata() { (exec 3<>"/dev/tcp/127.0.0.1/$PORTA") 2>/dev/null; }

SERVER=
if nostro; then
    echo "avvia.sh: il sito risponde gia' su $URL"
elif occupata; then
    echo "avvia.sh: sulla porta $PORTA risponde un altro programma; scegline un'altra, per esempio: U6_PORTA=$((PORTA + 1)) ./avvia.sh" >&2
    exit 1
else
    "$QUI/mappa/servi.sh" "$PORTA" >"${TMPDIR:-/tmp}/u6-sito-$PORTA.log" 2>&1 &
    SERVER=$!
    for _ in $(seq 100); do
        nostro && break
        kill -0 "$SERVER" 2>/dev/null || break
        sleep 0.1
    done
    if ! nostro; then
        echo "avvia.sh: il sito non parte (registro: ${TMPDIR:-/tmp}/u6-sito-$PORTA.log); si gioca lo stesso" >&2
        kill "$SERVER" 2>/dev/null
        SERVER=
    else
        echo "avvia.sh: sito acceso su $URL"
        trap '[ -n "$SERVER" ] && kill "$SERVER" 2>/dev/null' EXIT
    fi
fi

if [ "${U6_BROWSER:-si}" != no ] && command -v xdg-open >/dev/null && nostro; then
    xdg-open "$URL" >/dev/null 2>&1 &
fi

"$QUI/gioca.sh" "$@"
ESITO=$?

if [ -n "$SERVER" ]; then
    echo "avvia.sh: il gioco e' chiuso; il sito resta acceso su $URL. Ctrl+C per spegnerlo."
    trap 'echo; exit "$ESITO"' INT TERM
    wait "$SERVER"
fi
exit "$ESITO"
