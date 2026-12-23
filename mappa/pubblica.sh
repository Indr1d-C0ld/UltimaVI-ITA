#!/bin/bash
# Pubblica la Mappa di Britannia nella cartella del sito: $U6_SITO se c'e', altrimenti sito/ accanto a mappa/
# (la stessa che usano gioca.sh e il cronista). La cartella si crea da se', senza sudo. Appunti e disegni
# (privato/appunti/appunti.sqlite), la cronaca (privato/cronaca.sqlite) e lo stato dal vivo (privato/vivo.json)
# non vengono mai toccati.
#
# Permessi. Chi gioca e' il padrone di tutto. Se il sito lo serve un server web con un utente suo (Apache:
# www-data), la cartella va data al suo gruppo: lo fa questo script quando il gruppo $U6_GRUPPO (di serie
# www-data) esiste e chi lo lancia ne fa parte; altrimenti la prepara una volta sola root:
#   install -d -o "$USER" -g www-data -m 2755 CARTELLA
# Col setgid le cartelle nuove ereditano il gruppo: il server legge tutto ma scrive solo in privato/appunti/.
# I processi del gioco (ScummVM, cronista) scrivono solo in privato/, che il server non puo' modificare: cosi'
# un server compromesso da un'altra webapp non puo' piazzare link simbolici che facciano sovrascrivere a chi
# gioca i suoi file. Senza quel gruppo (il sito servito da chi gioca, per esempio con php -S) resta il gruppo
# di chi lancia, e gli stessi modi.
#
# Prudenza. La cartella di destinazione dev'essere vuota o gia' un sito nostro (ha api.php o il segno .sito-u6,
# che questo script lascia): rsync --delete toglierebbe tutto il resto, quindi su una cartella qualunque (U6_SITO
# sbagliata) lo script si ferma. Se mappa/web/ non ha tutte le tessere della mappa (TESSERE, quelle del repository),
# quelle del sito non si cancellano: le mancanti restano, le altre si aggiornano.
# Un privato/ o un tessere/ che e' un collegamento simbolico (per esempio verso un altro disco) resta tale.
set -euo pipefail
QUI="$(cd "$(dirname "$0")" && pwd -P)"
DEST="${U6_SITO:-$QUI/../sito}"
GRUPPO="${U6_GRUPPO:-www-data}"

command -v rsync >/dev/null || { echo "pubblica.sh: manca rsync (sudo apt install rsync)" >&2; exit 1; }
DEST="$(realpath -m "$DEST")"
case "$QUI/web/" in
    "$DEST"/*) echo "pubblica.sh: $DEST contiene la sorgente mappa/web/: scegli un'altra cartella (U6_SITO)" >&2; exit 1 ;;
esac
case "$DEST/" in
    "$QUI/web/"*) echo "pubblica.sh: $DEST sta dentro la sorgente mappa/web/: scegli un'altra cartella (U6_SITO)" >&2; exit 1 ;;
esac
mkdir -p "$DEST"
if [ ! -w "$DEST" ]; then
    echo "pubblica.sh: $DEST non e' scrivibile" >&2
    exit 1
fi
# solo privato/ e tessere/ (magari collegamenti preparati prima) vanno bene come cartella vuota
ALTRO=no
for f in "$DEST"/* "$DEST"/.[!.]* "$DEST"/..?*; do
    { [ -e "$f" ] || [ -L "$f" ]; } && [ "$f" != "$DEST/privato" ] && [ "$f" != "$DEST/tessere" ] && ALTRO=si
done
if [ "$ALTRO" = si ] && [ ! -f "$DEST/api.php" ] && [ ! -f "$DEST/.sito-u6" ]; then
    echo "pubblica.sh: $DEST non e' vuota e non sembra il sito (mancano api.php e .sito-u6): non la tocco," \
         "perche' la pubblicazione cancella cio' che non viene da mappa/web/. Controlla U6_SITO, o usa una cartella vuota" >&2
    exit 1
fi
# senza tessere (o con una parte sola) in mappa/web/ quelle gia' pubblicate non si cancellano
TESSERE=7166
# senza la cartella find fallisce, e con pipefail lo script morirebbe qui senza dire niente: vale come zero tessere
N_TESSERE="$({ find "$QUI/web/tessere/" -name '*.png' 2>/dev/null || true; } | wc -l)"
PROTEGGI=()
TESSERE_SENZA_CANCELLARE=no
if [ "$N_TESSERE" -lt "$TESSERE" ]; then
    echo "pubblica.sh: in mappa/web/tessere/ ci sono $N_TESSERE tessere della mappa su $TESSERE (sono nel repository:" \
         "«git checkout -- mappa/web/tessere»): quelle gia' nel sito restano, ma dove mancano la Mappa resta senza carta" >&2
    PROTEGGI=(--exclude='/tessere/')
    [ "$N_TESSERE" -gt 0 ] && TESSERE_SENZA_CANCELLARE=si
fi
# il gruppo del server web, se c'e' e se si puo' dare (prima di rsync: le cartelle nuove lo ereditano)
if getent group "$GRUPPO" >/dev/null 2>&1 && id -nG | tr ' ' '\n' | grep -qx "$GRUPPO"; then
    chgrp "$GRUPPO" "$DEST" 2>/dev/null || true
fi
chmod 2755 "$DEST"

# di privato/ si pubblica solo il .htaccess: tutto il resto (appunti, cronaca, stato dal vivo, schermate, ritratti,
# salvataggi e qualunque cosa vi aggiungano i prossimi strumenti) e' dei giocatori e --delete non deve toccarlo
# privato/ e tessere/ che sono collegamenti a una cartella restano collegamenti: rsync (dalla 3.4) non scrive
# attraverso un collegamento e lo sostituirebbe con una cartella, quindi li si esclude e si riempiono a parte
COLLEGATE=()
for c in privato tessere; do
    if [ -L "$DEST/$c" ]; then
        [ -d "$DEST/$c/" ] || { echo "pubblica.sh: $DEST/$c e' un collegamento a qualcosa che non e' una cartella" >&2; exit 1; }
        COLLEGATE+=("$c")
        PROTEGGI+=(--exclude="/$c")
    fi
done
rsync -rltp --delete --chmod=D2755,F644 "${PROTEGGI[@]}" \
    --include='/privato/.htaccess' --exclude='/privato/*' --exclude='/.htaccess.locale' --exclude='/.sito-u6' \
    --exclude='/dati/versione.json' \
    "$QUI/web/" "$DEST/"
for c in "${COLLEGATE[@]}"; do
    if [ "$c" = privato ]; then
        install -m 644 "$QUI/web/privato/.htaccess" "$DEST/privato/.htaccess"
    elif [ "$N_TESSERE" -ge "$TESSERE" ]; then
        rsync -rltp --delete --chmod=D2755,F644 "$QUI/web/tessere/" "$DEST/tessere/"
    fi
done
# tessere incomplete: si copiano quelle che ci sono, senza cancellare le altre
if [ "$TESSERE_SENZA_CANCELLARE" = si ]; then
    mkdir -p "$DEST/tessere"
    rsync -rltp --chmod=D2755,F644 "$QUI/web/tessere/" "$DEST/tessere/"
fi
echo "sito di Ultima VI in italiano: pubblicato da mappa/pubblica.sh (non togliere: e' il segno che la cartella e' nostra)" \
    > "$DEST/.sito-u6"
chmod 644 "$DEST/.sito-u6"
# il numero della versione per il piede delle pagine: {"versione", "commit", "pubblicato"} da tools/versione.py (VERSIONE
# in cima al progetto). Non viene da mappa/web/: si riscrive a ogni pubblicazione, e rsync non lo cancella
if VERSIONE_JSON="$(python3 "$QUI/../tools/versione.py" --json)"; then
    mkdir -p "$DEST/dati"
    printf '%s\n' "$VERSIONE_JSON" > "$DEST/dati/.versione.json.nuovo"
    chmod 644 "$DEST/dati/.versione.json.nuovo"
    mv -f "$DEST/dati/.versione.json.nuovo" "$DEST/dati/versione.json"
else
    rm -f "$DEST/dati/versione.json"    # meglio nessun numero che quello di prima
    echo "pubblica.sh: non so il numero della versione (file VERSIONE): il sito non lo mostrera'" >&2
fi
# le regole del server di chi pubblica (password, percorsi): non tracciate, prendono il posto del .htaccess neutro
if [ -f "$QUI/web/.htaccess.locale" ]; then
    install -m 644 "$QUI/web/.htaccess.locale" "$DEST/.htaccess"
fi
chmod 2755 "$DEST"
mkdir -p "$DEST/privato/appunti"
chmod 2750 "$DEST/privato"
chmod 2770 "$DEST/privato/appunti"
echo "pubblicata in $DEST ($({ find "$DEST/tessere/" -name '*.png' 2>/dev/null || true; } | wc -l) tessere)"
