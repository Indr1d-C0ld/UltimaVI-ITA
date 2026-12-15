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
set -euo pipefail
QUI="$(cd "$(dirname "$0")" && pwd)"
DEST="${U6_SITO:-$QUI/../sito}"
GRUPPO="${U6_GRUPPO:-www-data}"

mkdir -p "$DEST"
DEST="$(cd "$DEST" && pwd)"
if [ ! -w "$DEST" ]; then
    echo "$DEST non e' scrivibile" >&2
    exit 1
fi
# il gruppo del server web, se c'e' e se si puo' dare (prima di rsync: le cartelle nuove lo ereditano)
if getent group "$GRUPPO" >/dev/null 2>&1 && id -nG | tr ' ' '\n' | grep -qx "$GRUPPO"; then
    chgrp "$GRUPPO" "$DEST" 2>/dev/null || true
fi
chmod 2755 "$DEST"

# di privato/ si pubblica solo il .htaccess: tutto il resto (appunti, cronaca, stato dal vivo, schermate, ritratti,
# salvataggi e qualunque cosa vi aggiungano i prossimi strumenti) e' dei giocatori e --delete non deve toccarlo
rsync -rltp --delete --chmod=D2755,F644 \
    --include='/privato/.htaccess' --exclude='/privato/*' --exclude='/.htaccess.locale' \
    "$QUI/web/" "$DEST/"
# le regole del server di chi pubblica (password, percorsi): non tracciate, prendono il posto del .htaccess neutro
if [ -f "$QUI/web/.htaccess.locale" ]; then
    install -m 644 "$QUI/web/.htaccess.locale" "$DEST/.htaccess"
fi
chmod 2755 "$DEST"
mkdir -p "$DEST/privato/appunti"
chmod 2750 "$DEST/privato"
chmod 2770 "$DEST/privato/appunti"
echo "pubblicata in $DEST ($(find "$DEST/tessere" -name '*.png' 2>/dev/null | wc -l) tessere)"
