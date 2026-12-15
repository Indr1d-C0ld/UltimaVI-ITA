#!/bin/bash
# Crea il collegamento «Ultima VI in italiano» sul desktop e nel menu delle applicazioni: lancia avvia.sh (sito,
# browser e gioco) in un terminale, che resta aperto finché il sito è acceso (Ctrl+C lo spegne).
#
#   tools/crea_collegamento.sh            desktop e menu
#   tools/crea_collegamento.sh --togli    toglie collegamento, voce del menu e icona
#
# L'icona è tools/collegamento/ultima6-ita-*.png (l'ankh d'oro sulla pergamena, col tricolore). Niente sudo: tutto
# in ~/.local/share e nella cartella del desktop (xdg-user-dir DESKTOP). Su XFCE il collegamento viene segnato come
# fidato (metadata::xfce-exe-checksum), così si apre col doppio clic senza la domanda «avviatore non fidato».
set -e
QUI="$(cd "$(dirname "$0")/.." && pwd -P)"
NOME=ultima6-ita
# senza una cartella del desktop configurata xdg-user-dir risponde con la casa: li' niente collegamento, solo il menu
DESK="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
[ "$DESK" = "$HOME" ] && DESK=
APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
ICONE="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor"

if [ "${1:-}" = --togli ]; then
    [ -n "$DESK" ] && rm -f "$DESK/$NOME.desktop"
    rm -f "$APPS/$NOME.desktop"
    for s in 48 64 128 256; do rm -f "$ICONE/${s}x${s}/apps/$NOME.png"; done
    gtk-update-icon-cache -q -t "$ICONE" 2>/dev/null || true
    echo "crea_collegamento.sh: tolto"
    exit 0
fi

case "$QUI" in
    *$'\n'*) echo "crea_collegamento.sh: il percorso del progetto contiene un a capo: non si puo' scrivere nel collegamento" >&2; exit 1 ;;
esac
# Exec secondo la specifica dei .desktop: dentro le virgolette si proteggono " ` $ \ con una barra, poi (valore di
# tipo stringa) ogni barra si raddoppia, e % diventa %%; in Path basta raddoppiare le barre
esegui="$(printf '%s' "$QUI/avvia.sh" | sed -e 's/[\\"`$]/\\&/g' -e 's/\\/\\\\/g' -e 's/%/%%/g')"
cartella="$(printf '%s' "$QUI" | sed -e 's/\\/\\\\/g')"
# Terminal=true: il collegamento si apre nel terminale del desktop; se non se ne trova nessuno lo si dice
TERMINALE=no
for t in x-terminal-emulator xdg-terminal-exec gnome-terminal konsole xfce4-terminal mate-terminal lxterminal \
         qterminal tilix terminator kitty alacritty foot wezterm xterm; do
    command -v "$t" >/dev/null && TERMINALE=si && break
done
[ "$TERMINALE" = si ] || echo "crea_collegamento.sh: non trovo un terminale: il collegamento potrebbe non aprirsi" \
    "(avvia.sh va lanciato in un terminale)" >&2

for s in 48 64 128 256; do
    install -D -m 644 "$QUI/tools/collegamento/$NOME-$s.png" "$ICONE/${s}x${s}/apps/$NOME.png"
done
gtk-update-icon-cache -q -t "$ICONE" 2>/dev/null || true

VOCE="[Desktop Entry]
Version=1.0
Type=Application
Name=Ultima VI in italiano
GenericName=Gioco di ruolo
Comment=Ultima VI in italiano con il sito «Britannia, compagno di viaggio»
Exec=\"$esegui\"
Path=$cartella
Icon=$NOME
Terminal=true
Categories=Game;RolePlaying;
Keywords=Ultima;ScummVM;Britannia;RPG;
StartupNotify=false"

mkdir -p "$APPS"
printf '%s\n' "$VOCE" > "$APPS/$NOME.desktop"
chmod 755 "$APPS/$NOME.desktop"
if [ -z "$DESK" ]; then
    echo "crea_collegamento.sh: nessuna cartella del desktop configurata (xdg-user-dirs): solo la voce nel menu (Giochi)"
    exit 0
fi
mkdir -p "$DESK"
printf '%s\n' "$VOCE" > "$DESK/$NOME.desktop"
chmod 755 "$DESK/$NOME.desktop"
# XFCE apre col doppio clic solo i collegamenti fidati: la firma è lo SHA-256 del file
if command -v gio >/dev/null; then
    gio set -t string "$DESK/$NOME.desktop" metadata::xfce-exe-checksum \
        "$(sha256sum "$DESK/$NOME.desktop" | cut -d' ' -f1)" 2>/dev/null || true
fi
echo "crea_collegamento.sh: collegamento in $DESK/$NOME.desktop e nel menu (Giochi)"
