#!/bin/bash
# Prepara tutto, da un clone appena fatto, in un comando: dopo i pacchetti di sistema (README, «Come si prepara»,
# passo 0) controlla i programmi, mette a posto il gioco originale in ul6/, scarica i sorgenti di ScummVM 2.9.0 e li
# compila con la patch, rifa' il gioco tradotto e il sito, e prepara i moduli di PHP per il sito.
#
#   tools/prepara.sh                           con il gioco gia' in ul6/
#   tools/prepara.sh --gioco CARTELLA          prende il gioco da una cartella (quella dove GOG l'ha installato, o
#                                              una qualunque che contenga CONVERSE.A): lo copia in ul6/, coi nomi
#                                              in maiuscolo
#   tools/prepara.sh --gioco INSTALLATORE.exe  lo tira fuori dall'installatore di GOG (serve innoextract)
#   tools/prepara.sh --collegamento            alla fine crea anche il collegamento sul desktop e nel menu
#
# Ogni passo gia' fatto si salta: rilanciarlo non rifa' nulla che non serva. Non riscrive gli altri script, li
# chiama: tools/aggiorna.sh (patch, compilazione, ultima.dat, build, sito), mappa/servi.sh (moduli di PHP),
# tools/crea_collegamento.sh. Al primo errore si ferma e dice il rimedio. Niente sudo: i pacchetti di sistema che
# mancano li dice, e li installa chi ha i permessi.
set -uo pipefail
QUI="$(cd "$(dirname "$0")/.." && pwd -P)"
cd "$QUI" || exit 1
# la versione di ScummVM su cui e' fatta la patch (anche in tools/stato_scummvm.sh)
BASE_TAG=v2.9.0
SCUMMVM_GIT=https://github.com/scummvm/scummvm.git
# l'impronta di CONVERSE.A della versione 4.5 inglese per DOS (la copia di GOG): le altre le controlla u6it.py
MD5_CONVERSE=cf65b2931d1bc89abcd06bce614aa495
PACCHETTI_APT="git build-essential python3 python3-pil php-cli php-mbstring php-sqlite3 php-gd libsdl2-2.0-0 rsync curl"

GIOCO='' COLLEGAMENTO=no
while [ $# -gt 0 ]; do
    case "$1" in
        --gioco) [ $# -ge 2 ] || { echo "prepara.sh: --gioco vuole una cartella o un installatore" >&2; exit 2; }
                 GIOCO="$2"; shift ;;
        --collegamento) COLLEGAMENTO=si ;;
        -h|--help) sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "prepara.sh: opzione sconosciuta: $1 (vedi --help)" >&2; exit 2 ;;
    esac
    shift
done

errore() { echo "prepara.sh: $*" >&2; exit 1; }
passo() { echo; echo "== $*"; }
gia() { echo "gia' fatto: $*"; }

# --- 1. programmi e spazio --------------------------------------------------------------------------------------
passo "programmi"
case "$QUI" in
    *[[:space:]]*) errore "il progetto sta in una cartella con spazi nel nome ($QUI): la compilazione di ScummVM non la" \
                          "regge, spostalo" ;;
esac
MANCANO=()
for c in git g++ make python3 php rsync sha256sum flock md5sum apt-get dpkg; do
    command -v "$c" >/dev/null || MANCANO+=("$c")
done
command -v python3 >/dev/null && ! python3 -c 'import PIL' 2>/dev/null && MANCANO+=("Pillow (python3-pil)")
# le librerie di sistema con cui si collega ScummVM: gli header li scarica tools/compila_scummvm.sh, queste no. SDL2 non la
# porta nessuno degli altri pacchetti: senza, ci si fermava solo alla compilazione, dopo aver scaricato i sorgenti
if command -v dpkg >/dev/null; then
    LIBRERIE="/usr/lib/$(gcc -dumpmachine 2>/dev/null || echo x86_64-linux-gnu)"
    for l in libSDL2-2.0.so.0:libsdl2-2.0-0 libfreetype.so.6:libfreetype6 libpng16.so.16:libpng16-16 libX11.so.6:libx11-6; do
        [ -e "$LIBRERIE/${l%%:*}" ] || MANCANO+=("${l%%:*} (${l#*:})")
    done
fi
if [ ${#MANCANO[@]} -gt 0 ]; then
    echo "prepara.sh: mancano: ${MANCANO[*]}." >&2
    if [[ " ${MANCANO[*]} " == *" apt-get "* ]] || [[ " ${MANCANO[*]} " == *" dpkg "* ]]; then
        echo "  Serve Debian o una derivata (Ubuntu, Mint...): gli script di ScummVM e del sito usano apt-get e dpkg." >&2
    fi
    echo "  Su Debian, con i permessi di amministratore: sudo apt install $PACCHETTI_APT" >&2
    exit 1
fi
echo "ci sono tutti (git, g++, make, Python 3 con Pillow, PHP, SDL2, rsync)"
if [ ! -d scummvm-it ]; then
    LIBERI="$(df -Pk . | awk 'NR == 2 { print int($4 / 1024) }')"
    [ "${LIBERI:-0}" -ge 1500 ] || errore "servono circa 1,5 GB liberi per ScummVM (qui ce ne sono ${LIBERI:-?} MB)"
fi

# --- 2. il gioco originale in ul6/ ------------------------------------------------------------------------------
passo "gioco originale (ul6/)"
maiuscole() {   # i nomi in maiuscolo, come nell'originale (mv -n: non si sovrascrive niente)
    local f nome grande
    while IFS= read -r -d '' f; do
        nome="$(basename "$f")"
        grande="$(printf '%s' "$nome" | tr '[:lower:]' '[:upper:]')"
        [ "$nome" = "$grande" ] || mv -n "$f" "$(dirname "$f")/$grande"
    done < <(find "$1" -mindepth 1 -depth -print0)
}
# la cartella del gioco dentro $1: quella con CONVERSE.A giusto (GOG puo' averne piu' copie)
cartella_del_gioco() {
    local f
    while IFS= read -r -d '' f; do
        if [ "$(md5sum < "$f" | cut -d' ' -f1)" = "$MD5_CONVERSE" ]; then
            dirname "$f"
            return 0
        fi
    done < <(find "$1" -type f -iname converse.a -print0)
    return 1
}
if [ -f ul6/CONVERSE.A ] || [ -f ul6/converse.a ]; then
    [ -n "$GIOCO" ] && echo "ul6/ c'e' gia': --gioco $GIOCO non serve, lo lascio stare"
    if [ -f ul6/converse.a ]; then
        echo "nomi in minuscolo in ul6/: li porto in maiuscolo"
        maiuscole ul6
    fi
elif [ -n "$GIOCO" ]; then
    # i lavori a meta' stanno in build/, che git ignora: se si interrompe non resta niente in giro nel progetto
    PROVV='' NUOVA=build/ul6-originale.nuova
    mkdir -p build && rm -rf "$NUOVA"
    if [ -d "$GIOCO" ]; then
        SORGENTE="$(cartella_del_gioco "$GIOCO")" \
            || errore "in $GIOCO non c'e' un CONVERSE.A della versione 4.5 inglese per DOS (md5 $MD5_CONVERSE)"
    elif [ -f "$GIOCO" ]; then
        command -v innoextract >/dev/null || errore "per tirare fuori il gioco dall'installatore serve innoextract" \
            "(sudo apt install innoextract), oppure dai con --gioco la cartella dove GOG l'ha installato"
        PROVV="$(mktemp -d "$QUI/build/prepara-gioco-XXXXXX")" || errore "non posso creare una cartella provvisoria"
        trap 'rm -rf "$PROVV"' EXIT
        innoextract -s -d "$PROVV" "$GIOCO" || errore "innoextract non riesce a leggere $GIOCO"
        SORGENTE="$(cartella_del_gioco "$PROVV")" \
            || errore "nell'installatore non c'e' un CONVERSE.A della versione 4.5 inglese per DOS: e' quello di Ultima VI?"
    else
        errore "$GIOCO non esiste"
    fi
    echo "copio il gioco da $SORGENTE"
    mkdir "$NUOVA" && cp -R "$SORGENTE"/. "$NUOVA/" && maiuscole "$NUOVA" && mv -T "$NUOVA" ul6 \
        || { rm -rf "$NUOVA"; errore "copia del gioco non riuscita"; }
    [ -n "$PROVV" ] && rm -rf "$PROVV"
else
    errore "manca il gioco originale in ul6/: la versione 4.5 inglese per DOS, quella di GOG. Copia in ul6/ la" \
           "cartella del gioco (quella con GAME.EXE, CONVERSE.A e MAP), o rilancia con --gioco CARTELLA o" \
           "--gioco INSTALLATORE.exe (README, «Come si prepara», passo 1)"
fi
[ "$(md5sum < ul6/CONVERSE.A | cut -d' ' -f1)" = "$MD5_CONVERSE" ] \
    || errore "ul6/CONVERSE.A non e' quello della versione 4.5 inglese per DOS (md5 atteso $MD5_CONVERSE): con un'altra" \
              "versione la traduzione resterebbe in parte inglese (README, «Come si prepara», passo 1)"
echo "c'e', ed e' la versione giusta (gli altri file li controlla la build)"

# --- 3. i sorgenti di ScummVM -----------------------------------------------------------------------------------
passo "sorgenti di ScummVM $BASE_TAG (scummvm-it/)"
if [ -d scummvm-it/.git ]; then
    gia "scummvm-it/ c'e'"
elif [ -e scummvm-it ]; then
    errore "scummvm-it/ c'e' ma non e' un clone di git: spostala o cancellala, e rilancia"
else
    echo "scarico i sorgenti (circa 250 MB)"
    mkdir -p build && rm -rf build/scummvm-it.nuova
    git clone --branch "$BASE_TAG" --depth 1 "$SCUMMVM_GIT" build/scummvm-it.nuova \
        && mv -T build/scummvm-it.nuova scummvm-it || { rm -rf build/scummvm-it.nuova; errore "non riesco a scaricare ScummVM (serve la rete): rilancia"; }
fi

# --- 4. patch, compilazione, ultima.dat, gioco tradotto, sito: come dopo un aggiornamento -------------------------
passo "ScummVM, gioco tradotto e sito (tools/aggiorna.sh)"
tools/aggiorna.sh || errore "fermo (sopra il motivo); risolto, rilancia tools/prepara.sh: i passi gia' fatti si saltano"

# --- 5. i moduli di PHP per il sito -----------------------------------------------------------------------------
passo "moduli di PHP per il sito"
moduli_pronti() {
    local est m
    est="$(php -r 'echo ini_get("extension_dir");')"
    for m in mbstring pdo_sqlite gd; do
        php -m | grep -qix "$m" && continue
        [ -f "$QUI/scummvm-dipendenze/php$est/$m.so" ] && continue
        return 1
    done
}
porta_libera() { ! (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }
if moduli_pronti; then
    gia "ci sono"
else
    # servi.sh li scarica da se' al primo avvio: lo si accende su una porta libera finche' risponde, e lo si spegne
    PORTA=18090
    while ! porta_libera "$PORTA"; do PORTA=$((PORTA + 1)); done
    REG="$(mktemp "${TMPDIR:-/tmp}/u6-prepara-XXXXXX.log")"
    echo "li scarica mappa/servi.sh (serve la rete), acceso per un momento sulla porta $PORTA"
    mappa/servi.sh "$PORTA" >"$REG" 2>&1 &
    SERVI=$!
    for _ in $(seq 1800); do
        porta_libera "$PORTA" || break
        kill -0 "$SERVI" 2>/dev/null || break
        sleep 0.1
    done
    kill "$SERVI" 2>/dev/null
    wait "$SERVI" 2>/dev/null
    if moduli_pronti; then
        echo "pronti"
        rm -f "$REG"
    else
        sed 's/^/    /' "$REG" | tail -n 8 >&2
        errore "mancano moduli di PHP (registro di servi.sh sopra, intero in $REG): installali con" \
               "sudo apt install php-mbstring php-sqlite3 php-gd, poi rilancia"
    fi
fi

# --- 6. il collegamento sul desktop -----------------------------------------------------------------------------
if [ "$COLLEGAMENTO" = si ]; then
    passo "collegamento sul desktop e nel menu"
    tools/crea_collegamento.sh || errore "collegamento non creato (sopra il motivo)"
fi

echo
echo "prepara.sh: pronto. Per giocare: ./avvia.sh (sito su http://127.0.0.1:8090/, browser e gioco)."
[ "$COLLEGAMENTO" = no ] && echo "Per il collegamento sul desktop e nel menu: tools/crea_collegamento.sh"
echo "Dopo un aggiornamento del progetto: tools/aggiorna.sh --pull"
