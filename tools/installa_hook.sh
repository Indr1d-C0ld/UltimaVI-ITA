#!/bin/bash
# Installa l'hook di git che controlla ogni push (tools/hooks/pre-push): fa girare tools/prima_di_pubblicare.sh su
# cio' che sta per uscire, e ferma il push se trova dati della macchina o indirizzi email veri.
#
#   tools/installa_hook.sh          lo installa (un collegamento a tools/hooks/pre-push, che resta aggiornato)
#   tools/installa_hook.sh --togli  lo toglie
#
# Vale solo per questa copia del repository. Un pre-push che non e' il nostro non si tocca.
set -euo pipefail
QUI="$(cd "$(dirname "$0")/.." && pwd -P)"
cd "$QUI"
CARTELLA="$(git rev-parse --git-path hooks)"
NOSTRO="$QUI/tools/hooks/pre-push"
mkdir -p "$CARTELLA"
CARTELLA="$(cd "$CARTELLA" && pwd -P)"
HOOK="$CARTELLA/pre-push"
nostro() { [ -L "$HOOK" ] && [ "$(realpath -m "$HOOK")" = "$NOSTRO" ]; }

case "${1:-}" in
    --togli)
        if nostro; then rm "$HOOK"; echo "installa_hook.sh: tolto"; else echo "installa_hook.sh: non c'era"; fi ;;
    '')
        [ "$HOOK" = "$NOSTRO" ] && { echo "installa_hook.sh: git usa gia' tools/hooks/ (core.hooksPath)"; exit 0; }
        if nostro; then echo "installa_hook.sh: c'e' gia'"; exit 0; fi
        if [ -e "$HOOK" ] || [ -L "$HOOK" ]; then
            echo "installa_hook.sh: c'e' gia' un altro $HOOK: non lo tocco" >&2
            exit 1
        fi
        ln -s "$(realpath --relative-to="$CARTELLA" "$NOSTRO")" "$HOOK"
        echo "installa_hook.sh: installato: ogni push passa da tools/prima_di_pubblicare.sh" ;;
    *) sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
