#!/bin/bash
# Avvia tutto con un comando: il sito «Britannia, compagno di viaggio» (mappa/servi.sh), il browser sulla sua
# pagina e il gioco col cronista (gioca.sh).
#
#   ./avvia.sh                  sito su http://127.0.0.1:8090/, browser, gioco
#   ./avvia.sh -- ARGOMENTI     gli ARGOMENTI vanno a gioca.sh (e quindi a ScummVM)
#   ./avvia.sh --rete           in piu' apre alla rete di casa, in sola lettura e con una chiave nuova a ogni avvio, la
#                               pagina del leggio, per il telefono o il tablet accanto allo schermo: il terminale mostra
#                               l'indirizzo, la chiave e un codice QR. HTTP in chiaro: solo sulla rete di casa vostra
#   ./avvia.sh --rete=192.168.x.y [-- ARGOMENTI]     lo stesso, scegliendo l'indirizzo di questo computer
#
# Variabili: U6_PORTA (di serie 8090; la 8080 su alcune macchine e' gia' presa), U6_BROWSER=no per non aprire il
# browser, U6_SITO come per gioca.sh e servi.sh.
#
# Se sulla porta risponde gia' il nostro sito (un servi.sh lanciato prima) lo si usa e lo si lascia com'e'.
# Altrimenti il sito parte qui e resta acceso anche dopo che il gioco si chiude, per rileggere il diario: si spegne
# con Ctrl+C in questo terminale, o chiudendolo. Il registro del sito e' in privato/servi.log del sito: avvisi ed errori,
# non le richieste riuscite; oltre 1 MB si ricomincia, e quello di prima resta in servi.log.1.
# Ctrl+C mentre si gioca chiede a ScummVM di uscire (come la chiusura della finestra), come in gioca.sh.
set -u
QUI="$(cd "$(dirname "$0")" && pwd)"
SITO="${U6_SITO:-$QUI/sito}"
PORTA="${U6_PORTA:-8090}"
URL="http://127.0.0.1:$PORTA/"
RETE='' INDIRIZZO=''
while :; do
    case "${1:-}" in
        --rete) RETE=si ;;
        --rete=*) RETE=si; INDIRIZZO="${1#--rete=}" ;;
        *) break ;;
    esac
    shift
done
[ "${1:-}" = "--" ] && shift

# risponde il nostro sito? (il titolo di ogni pagina finisce con «· Britannia»). Con curl, o senza (curl non e' sempre
# installato) con python3, che il cronista vuole comunque
nostro() {
    if command -v curl >/dev/null; then
        curl -s --max-time 2 "$URL" 2>/dev/null | grep -q "<title>[^<]*Britannia"
    else
        python3 - "$URL" <<'FINE' 2>/dev/null
import re, sys, urllib.request
try:
    t = urllib.request.urlopen(sys.argv[1], timeout=2).read(1 << 20).decode('utf-8', 'replace')
except Exception:
    sys.exit(1)
sys.exit(0 if re.search(r'<title>[^<]*Britannia', t) else 1)
FINE
    fi
}
occupata() { (exec 3<>"/dev/tcp/127.0.0.1/$PORTA") 2>/dev/null; }

# il sito che risponde serve la stessa cartella in cui il gioco scrivera'? (un'altra copia del sito, con un'altra
# U6_SITO, leggerebbe un altro privato/: il diario resterebbe vuoto). Si guarda la riga di comando del processo che
# ascolta sulla porta, se e' nostro (ss e /proc); se non lo si sa, niente avviso
altra_cartella() {
    command -v ss >/dev/null || return 1
    local pid riga vero
    pid="$(ss -Hltnp "sport = :$PORTA" 2>/dev/null | grep -o 'pid=[0-9]*' | head -n 1 | cut -d= -f2)"
    [ -n "$pid" ] && [ -r "/proc/$pid/cmdline" ] || return 1
    riga="$(tr '\0' '\n' <"/proc/$pid/cmdline")"
    vero="$(cd "$SITO" 2>/dev/null && pwd -P)" || return 1
    grep -qxF -e "$SITO" -e "$vero" <<<"$riga" && return 1
    grep -qx -- '-t' <<<"$riga" || return 1
    echo "$riga" | grep -A1 -x -- '-t' | tail -n 1
}

# alla fine si spegne cio' che si e' acceso qui: il sito (PHP, su 127.0.0.1) e il portiere della rete (mappa/rete.py)
SERVER='' PORTIERE=''
trap '[ -n "$PORTIERE" ] && kill "$PORTIERE" 2>/dev/null; [ -n "$SERVER" ] && kill "$SERVER" 2>/dev/null' EXIT
if nostro; then
    echo "avvia.sh: il sito risponde gia' su $URL"
    if ALTRA="$(altra_cartella)"; then
        echo "avvia.sh: attenzione: quel sito serve $ALTRA, ma il gioco scrivera' in $SITO (U6_SITO): il diario" \
             "non comparira' li'. Spegni quel sito, o lancia con U6_SITO=$ALTRA" >&2
    fi
elif occupata; then
    echo "avvia.sh: sulla porta $PORTA risponde un altro programma; scegline un'altra, per esempio: U6_PORTA=$((PORTA + 1)) ./avvia.sh" >&2
    exit 1
else
    # il registro del sito accanto al resto del sito (privato/ non si serve), o in un file nuovo di mktemp
    REGISTRO="$SITO/privato/servi.log"
    if ! (umask 027 && mkdir -p "$SITO/privato" && : >>"$REGISTRO") 2>/dev/null; then
        REGISTRO="$(mktemp "${TMPDIR:-/tmp}/u6-sito-XXXXXX.log")" || REGISTRO=/dev/null
    elif [ "$(stat -c %s "$REGISTRO" 2>/dev/null || echo 0)" -gt 1000000 ]; then
        mv -f "$REGISTRO" "$REGISTRO.1" && (umask 027 && : >>"$REGISTRO")
    fi
    # setpriv: il sito si spegne anche se avvia.sh muore di colpo (kill -9); il gioco no, che perderebbe la partita
    COLPO=(env)
    setpriv --pdeathsig TERM true 2>/dev/null && COLPO=(setpriv --pdeathsig TERM)
    "${COLPO[@]}" "$QUI/mappa/servi.sh" "$PORTA" > >(grep --line-buffered -vE ' (Accepted|Closing|\[[23][0-9]{2}\]: .*)$' >>"$REGISTRO") 2>&1 &
    SERVER=$!
    # al primo avvio servi.sh puo' dover scaricare i moduli di PHP: lo si aspetta finche' e' vivo (al piu' due minuti)
    for i in $(seq 1200); do
        nostro && break
        kill -0 "$SERVER" 2>/dev/null || break
        [ "$i" = 50 ] && echo "avvia.sh: il sito si sta preparando (al primo avvio servi.sh puo' scaricare i moduli di PHP)..."
        sleep 0.1
    done
    if ! nostro; then
        echo "avvia.sh: il sito non parte (registro: $REGISTRO); si gioca lo stesso" >&2
        kill "$SERVER" 2>/dev/null
        SERVER=''
    else
        echo "avvia.sh: sito acceso su $URL"
    fi
fi

# il leggio sulla rete di casa, solo se chiesto: indirizzo, chiave e codice QR escono in questo terminale, non nel registro
if [ -n "$RETE" ]; then
    if python3 "$QUI/mappa/rete.py" --controlla --sito "$PORTA" --indirizzo "$INDIRIZZO"; then
        python3 "$QUI/mappa/rete.py" --sito "$PORTA" --indirizzo "$INDIRIZZO" --padre $$ &
        PORTIERE=$!
        sleep 1                                 # il codice QR prima delle righe del gioco
    else
        echo "avvia.sh: il leggio resta chiuso alla rete; si gioca lo stesso" >&2
    fi
fi

if [ "${U6_BROWSER:-si}" != no ] && command -v xdg-open >/dev/null && nostro; then
    xdg-open "$URL" >/dev/null 2>&1 &
fi

# gioca.sh in background, e i segnali glieli passa questo lanciatore: Ctrl+C (che bash non darebbe a un processo in
# background), un kill di avvia.sh o il terminale chiuso diventano un SIGTERM a gioca.sh, che chiede a ScummVM di
# uscire e aspetta, col cronista, che esca davvero. Dopo un kill o il terminale chiuso anche il sito si spegne
GIOCA='' FERMA=''
trap '[ -n "$GIOCA" ] && kill -TERM "$GIOCA" 2>/dev/null' INT
trap 'FERMA=1; [ -n "$GIOCA" ] && kill -TERM "$GIOCA" 2>/dev/null' TERM HUP
"$QUI/gioca.sh" "$@" &
GIOCA=$!
while kill -0 "$GIOCA" 2>/dev/null; do
    wait "$GIOCA"
done
wait "$GIOCA"
ESITO=$?
GIOCA=''
trap - INT TERM HUP

if [ -n "$SERVER" ] && [ -z "$FERMA" ]; then
    echo "avvia.sh: il gioco e' chiuso; il sito resta acceso su $URL${PORTIERE:+, e il leggio aperto alla rete di casa}. Ctrl+C per spegnere."
    trap 'echo; exit "$ESITO"' INT TERM HUP
    wait "$SERVER"
fi
exit "$ESITO"
