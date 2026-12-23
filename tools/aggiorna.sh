#!/bin/bash
# Dopo un aggiornamento del progetto (git pull) rifa' cio' che serve, e solo quello:
#   1. la ScummVM italiana, se la patch (tools/scummvm-it.patch) non e' quella con cui e' stata compilata: toglie dai
#      sorgenti di scummvm-it/ la patch di prima, mette la nuova, ricompila (tools/stato_scummvm.sh allinea, poi
#      tools/compila_scummvm.sh); poi sempre scummvm-it/dati/ultima.dat (tools/ultima_dat.py);
#   2. il gioco tradotto in build/ul6 (python3 tools/u6it.py build);
#   3. il sito (mappa/pubblica.sh).
# I database della partita (cronaca, appunti) non si toccano: il cronista e il sito li portano da se' alla forma
# nuova al primo avvio. Per averne prima una copia: --copia (tools/partita.py esporta).
#
#   tools/aggiorna.sh                  dopo un git pull fatto a mano
#   tools/aggiorna.sh --pull           prima «git pull --ff-only», poi tutto il resto
#   tools/aggiorna.sh --copia          prima una copia della partita (senza le schermate), con tools/partita.py
#   tools/aggiorna.sh --scummvm        ricompila ScummVM anche se l'impronta dice che non serve
#   tools/aggiorna.sh --senza-scummvm  non tocca scummvm-it/ (sulla macchina di chi sviluppa il motore)
#
# Si rifiuta a gioco aperto, e se scummvm-it/ ha modifiche che non sono in una patch nostra (le modifiche di chi
# sviluppa il motore: vanno prima nella patch, CONTRIBUTING.md). Al primo errore si ferma e dice che cosa fare.
set -uo pipefail
QUI="$(cd "$(dirname "$0")/.." && pwd -P)"
cd "$QUI" || exit 1

PULL=no COPIA=no SCUMMVM=se-serve
RESTO=()
for a in "$@"; do
    [ "$a" = --pull ] || RESTO+=("$a")
    case "$a" in
        --pull) PULL=si ;;
        --copia) COPIA=si ;;
        --scummvm) SCUMMVM=sempre ;;
        --senza-scummvm) SCUMMVM=mai ;;
        -h|--help) sed -n '2,19p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "aggiorna.sh: opzione sconosciuta: $a (vedi --help)" >&2; exit 2 ;;
    esac
done

errore() { echo "aggiorna.sh: $*" >&2; exit 1; }
passo() { echo; echo "== $*"; }
sha() { sha256sum "$1" | cut -d' ' -f1; }
FATTO=()

# a gioco aperto non si rifa' niente: lo stesso lucchetto di gioca.sh e della build, preso e lasciato subito
if [ -d build/ul6 ] && command -v flock >/dev/null && ! flock -n build/ul6 true; then
    errore "Ultima VI e' aperto (gioca.sh o avvia.sh): chiudi il gioco e rilancia"
fi

if [ "$PULL" = si ]; then
    passo "git pull"
    git pull --ff-only || errore "git pull non riuscito (modifiche locali, o un ramo che non segue GitHub): risolvi" \
        "e rilancia tools/aggiorna.sh"
    # il pull puo' aver cambiato anche questo script: il resto lo fa la versione nuova
    exec "$QUI/tools/aggiorna.sh" "${RESTO[@]}"
fi

VERSIONE_ORA="$(python3 tools/versione.py 2>/dev/null || echo '?')"
echo "Ultima VI in italiano $VERSIONE_ORA: aggiornamento in $QUI"

if [ "$COPIA" = si ]; then
    passo "copia della partita"
    python3 tools/partita.py esporta --senza-schermate || errore "copia della partita non riuscita: non aggiorno"
fi

# --- 1. ScummVM -----------------------------------------------------------------------------------------------
passo "ScummVM italiana"
if [ "$SCUMMVM" = mai ]; then
    echo "saltata (--senza-scummvm)"
else
    [ -d scummvm-it/.git ] || errore "mancano i sorgenti di ScummVM in scummvm-it/: prima tools/prepara.sh"
    IMPRONTA="$(sed -n 's/^patch=//p' scummvm-it/.git/u6-impronta 2>/dev/null | head -n 1)"
    if [ "$SCUMMVM" = se-serve ] && [ -x scummvm-it/scummvm ] && [ "$IMPRONTA" = "$(sha tools/scummvm-it.patch)" ]; then
        echo "gia' compilata con la patch di oggi: non serve ricompilare"
    else
        if [ ! -x scummvm-it/scummvm ]; then
            echo "il binario non c'e': si compila"
        elif [ -z "$IMPRONTA" ]; then
            echo "non so con quale patch e' stata compilata: si controllano i sorgenti e si ricompila"
        elif [ "$SCUMMVM" = sempre ]; then
            echo "ricompilo (--scummvm)"
        else
            echo "la patch e' cambiata: si rimette e si ricompila (qualche minuto)"
        fi
        tools/stato_scummvm.sh allinea
        case $? in
            0) ;;
            12) errore "scummvm-it/ ha modifiche fuori dalla patch (sopra): non la tocco. Per aggiornare il resto:" \
                       "tools/aggiorna.sh --senza-scummvm" ;;
            *) errore "non riesco a mettere la patch nei sorgenti (sopra il motivo)" ;;
        esac
        tools/compila_scummvm.sh || errore "compilazione non riuscita: il messaggio sopra dice il rimedio" \
            "(README, «Problemi frequenti»); poi rilancia tools/aggiorna.sh"
        FATTO+=("ScummVM ricompilata")
    fi
    python3 tools/ultima_dat.py || errore "ultima.dat non rifatto (python3 tools/ultima_dat.py)"
fi

# --- 2. il gioco tradotto ---------------------------------------------------------------------------------------
passo "gioco tradotto (build/ul6)"
python3 tools/u6it.py build || errore "build non riuscita: il messaggio sopra dice che cosa manca"
FATTO+=("gioco tradotto rifatto")

# --- 3. il sito -------------------------------------------------------------------------------------------------
passo "sito"
mappa/pubblica.sh || errore "pubblicazione del sito non riuscita (sopra il motivo)"
FATTO+=("sito ripubblicato")

echo
RIASSUNTO="$(printf '%s; ' "${FATTO[@]}")"
echo "aggiorna.sh: fatto (${RIASSUNTO%; }). Versione $VERSIONE_ORA; le novita' sono in NOVITA.md."
if [ "$COPIA" = no ] && [ -f "${U6_SITO:-$QUI/sito}/privato/cronaca.sqlite" ]; then
    echo "Al prossimo avvio il cronista e il sito portano i database della partita alla forma nuova; se ne vuoi" \
         "prima una copia: python3 tools/partita.py esporta"
fi
