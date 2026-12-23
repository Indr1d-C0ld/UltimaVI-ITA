#!/bin/bash
# Controllo da fare prima di ogni push del ramo pubblico: fallisce se ciò che si pubblica contiene dati della
# macchina e del server di casa, indirizzi email veri o file che restano locali.
#
#   tools/prima_di_pubblicare.sh                    controlla il ramo «pubblico» (o HEAD se non c'è)
#   tools/prima_di_pubblicare.sh RAMO               controlla RAMO: l'albero e tutti i suoi commit
#   tools/prima_di_pubblicare.sh origin/main..RAMO  l'albero di RAMO e solo i commit nuovi rispetto a origin/main
#
# Che cosa guarda:
#   - nei file dell'albero e nei messaggi dei commit: le parole vietate (sotto, più quelle del file locale
#     tools/prima_di_pubblicare.locale, una espressione regolare per riga, non tracciato) e ogni indirizzo email
#     che non sia un «noreply»;
#   - autore e committente di ogni commit: devono avere un indirizzo «noreply»;
#   - i percorsi che restano locali (gioco originale, build, sito, appunti di lavoro, regole del server).
# Le parole «sospette» danno solo un avviso. Esce con 0 se tutto è pulito, con 1 altrimenti.
set -uo pipefail
QUI="$(cd "$(dirname "$0")/.." && pwd -P)"
cd "$QUI" || exit 1
QUESTO=tools/prima_di_pubblicare.sh
LOCALE=tools/prima_di_pubblicare.locale

VIETATI='x11vnc|htpasswd|balthasar|/data/html|/home/randolph|/media/randolph'
SOSPETTI='\brandolph\b|/tmp/claude|/data/claude'
EMAIL='[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}'
EMAIL_BREVE="${EMAIL/+@/@}"          # lo stesso, con un solo carattere prima della chiocciola
LOCALI=(ul6/ build/ src/ sito/ post_x/ scummvm-it/ scummvm-dipendenze/ mappa/studio/_lavoro/
        mappa/studio/PROGETTO_F7.md mappa/web/.htaccess.locale "$LOCALE")

if [ -f "$LOCALE" ]; then
    while IFS= read -r riga; do
        [ -n "$riga" ] && [ "${riga#\#}" = "$riga" ] && VIETATI="$VIETATI|$riga"
    done < "$LOCALE"
fi

if [ $# -gt 1 ] || [ "${1:-}" = -h ] || [ "${1:-}" = --help ]; then
    sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'; exit 2
fi
if [ $# -eq 1 ]; then
    INTERVALLO="$1"
elif git rev-parse -q --verify refs/heads/pubblico >/dev/null; then
    INTERVALLO=pubblico
else
    INTERVALLO=HEAD
fi
ALBERO="${INTERVALLO##*..}"
git rev-parse -q --verify "$ALBERO^{commit}" >/dev/null || { echo "prima_di_pubblicare.sh: $ALBERO non è un commit" >&2; exit 2; }
echo "controllo l'albero di $ALBERO e i commit $INTERVALLO"

PROBLEMI=0
problema() { echo "NO   $*"; PROBLEMI=$((PROBLEMI + 1)); }

# 1. parole vietate nei file
trovati="$(git grep -I -n -i -E "$VIETATI" "$ALBERO" -- . ":(exclude)$QUESTO" 2>/dev/null)"
if [ -n "$trovati" ]; then
    problema "parole vietate nei file:"
    printf '%s\n' "$trovati" | cut -c1-200 | head -n 40 | sed 's/^/       /'
fi

# 2. indirizzi email che non sono noreply, nei file
# (prima i file che hanno un carattere, una chiocciola e un dominio: l'espressione intera, che comincia con un «+», su
# una riga lunghissima senza spazi come la griglia di dati/strade.json costa minuti)
trovati=''
mapfile -d '' -t CON_CHIOCCIOLA < <(git grep -I -l -z -E "$EMAIL_BREVE" "$ALBERO" -- . ":(exclude)$QUESTO" 2>/dev/null)
if [ "${#CON_CHIOCCIOLA[@]}" -gt 0 ]; then
    trovati="$(git --literal-pathspecs grep -I -n -o -E "$EMAIL" "$ALBERO" -- "${CON_CHIOCCIOLA[@]#"$ALBERO:"}" 2>/dev/null \
        | grep -v -i 'noreply')"
fi
if [ -n "$trovati" ]; then
    problema "indirizzi email nei file:"
    printf '%s\n' "$trovati" | head -n 40 | sed 's/^/       /'
fi

# 3. percorsi che restano locali
for p in "${LOCALI[@]}"; do
    if [ -n "$(git ls-tree -r --name-only "$ALBERO" -- "$p" | head -n 1)" ]; then
        problema "nell'albero c'è $p, che deve restare locale"
    fi
done

# 4. autori, committenti e messaggi dei commit
while IFS='|' read -r h ae ce; do
    firme=("$ae")
    [ "$ce" != "$ae" ] && firme+=("$ce")
    for e in "${firme[@]}"; do
        case "$e" in
            *noreply*) ;;
            *) problema "il commit ${h:0:10} è firmato con un indirizzo vero: $e (usa l'indirizzo noreply di GitHub)" ;;
        esac
    done
done < <(git log --format='%H|%ae|%ce' "$INTERVALLO")
trovati="$(git log --format='%h %B' "$INTERVALLO" | grep -i -E "$VIETATI")"
[ -n "$trovati" ] && { problema "parole vietate nei messaggi dei commit:"; printf '%s\n' "$trovati" | head -n 20 | sed 's/^/       /'; }
trovati="$(git log --format='%h %B' "$INTERVALLO" | grep -o -E "$EMAIL" | grep -v -i noreply | sort -u)"
[ -n "$trovati" ] && { problema "indirizzi email nei messaggi dei commit:"; printf '%s\n' "$trovati" | sed 's/^/       /'; }

# 5. sospetti: solo un avviso
sospetti="$(git grep -I -n -E "$SOSPETTI" "$ALBERO" -- . ":(exclude)$QUESTO" 2>/dev/null)"
if [ -n "$sospetti" ]; then
    echo "AVVISO parole sospette (nomi e percorsi della macchina; guardale, non fermano la pubblicazione):"
    printf '%s\n' "$sospetti" | cut -c1-200 | head -n 20 | sed 's/^/       /'
fi

if [ "$PROBLEMI" -gt 0 ]; then
    echo "prima_di_pubblicare.sh: $PROBLEMI problemi: non pubblicare $ALBERO così" >&2
    exit 1
fi
echo "prima_di_pubblicare.sh: $ALBERO è pulito"
