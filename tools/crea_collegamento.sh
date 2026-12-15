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
QUI="$(cd "$(dirname "$0")/.." && pwd)"
NOME=ultima6-ita
DESK="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
ICONE="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor"

if [ "${1:-}" = --togli ]; then
    rm -f "$DESK/$NOME.desktop" "$APPS/$NOME.desktop"
    for s in 48 64 128 256; do rm -f "$ICONE/${s}x${s}/apps/$NOME.png"; done
    gtk-update-icon-cache -q -t "$ICONE" 2>/dev/null || true
    echo "crea_collegamento.sh: tolto"
    exit 0
fi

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
Exec=\"$QUI/avvia.sh\"
Path=$QUI
Icon=$NOME
Terminal=true
Categories=Game;RolePlaying;
Keywords=Ultima;ScummVM;Britannia;RPG;
StartupNotify=false"

mkdir -p "$APPS" "$DESK"
printf '%s\n' "$VOCE" > "$APPS/$NOME.desktop"
printf '%s\n' "$VOCE" > "$DESK/$NOME.desktop"
chmod 755 "$APPS/$NOME.desktop" "$DESK/$NOME.desktop"
# XFCE apre col doppio clic solo i collegamenti fidati: la firma è lo SHA-256 del file
if command -v gio >/dev/null; then
    gio set -t string "$DESK/$NOME.desktop" metadata::xfce-exe-checksum \
        "$(sha256sum "$DESK/$NOME.desktop" | cut -d' ' -f1)" 2>/dev/null || true
fi
echo "crea_collegamento.sh: collegamento in $DESK/$NOME.desktop e nel menu (Giochi)"
