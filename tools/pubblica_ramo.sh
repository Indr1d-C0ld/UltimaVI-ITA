#!/bin/bash
# Pubblica su GitHub lo stato registrato di «main»: un commit nuovo sul ramo «pubblico», con lo stesso contenuto e
# la firma noreply, controllato e poi spinto su origin/main. La storia di «main» (locale) non esce mai.
#
#   tools/pubblica_ramo.sh --prova        prepara il commit e lo controlla, senza cambiare rami e senza push
#   tools/pubblica_ramo.sh                lo stesso, poi chiede conferma, aggiorna «pubblico» e spinge
#   tools/pubblica_ramo.sh -m MESSAGGIO   il messaggio del commit (di serie quello dell'ultimo commit di «main»)
#   tools/pubblica_ramo.sh --rilascio     in piu' il tag vVERSIONE (file VERSIONE) e la release su GitHub, con le note
#                                         di NOVITA.md, la patch di ScummVM e SHA256SUMS
#   tools/pubblica_ramo.sh --si           senza chiedere conferma
#
# Si ferma prima del push se: ci sono modifiche non registrate; su GitHub c'e' un commit che qui manca (una proposta
# accettata la': va portata prima in «main», se no questa pubblicazione la annullerebbe); i collaudi statici o
# tools/prima_di_pubblicare.sh non passano; per un rilascio, il tag c'e' gia' o NOVITA.md non e' pronto.
set -uo pipefail
QUI="$(cd "$(dirname "$0")/.." && pwd -P)"
cd "$QUI" || exit 1
NOME='Indr1d-C0ld'
EMAIL='102763446+Indr1d-C0ld@users.noreply.github.com'
export GIT_AUTHOR_NAME="$NOME" GIT_AUTHOR_EMAIL="$EMAIL" GIT_COMMITTER_NAME="$NOME" GIT_COMMITTER_EMAIL="$EMAIL"

errore() { echo "pubblica_ramo.sh: $*" >&2; exit 1; }
PROVA=no RILASCIO=no CONFERMA=si MESSAGGIO=''
while [ $# -gt 0 ]; do
    case "$1" in
        --prova) PROVA=si ;;
        --rilascio) RILASCIO=si ;;
        --si) CONFERMA=no ;;
        -m) [ $# -ge 2 ] && [ -n "$2" ] || { echo "pubblica_ramo.sh: -m vuole il messaggio" >&2; exit 2; }
            MESSAGGIO="$2"; shift ;;
        -h|--help) sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "pubblica_ramo.sh: opzione sconosciuta: $1 (vedi --help)" >&2; exit 2 ;;
    esac
    shift
done

LAVORO="$(mktemp -d "${TMPDIR:-/tmp}/u6-pubblica-XXXXXX")" || errore "non posso creare una cartella provvisoria"
trap 'rm -rf "$LAVORO"' EXIT

# --- 1. da dove si parte ----------------------------------------------------------------------------------------
[ "$(git symbolic-ref --short -q HEAD)" = main ] || errore "si pubblica da «main», e questo ramo non lo e'"
if [ -n "$(git status --porcelain)" ]; then
    git status --short | head -n 10 | sed 's/^/    /' >&2
    errore "ci sono modifiche non registrate o file nuovi (sopra): non verrebbero pubblicati. Prima un commit su «main»"
fi
VECCHIO="$(git rev-parse -q --verify 'refs/heads/pubblico^{commit}')" || errore "manca il ramo «pubblico»"
git fetch -q origin main || errore "non raggiungo origin"
REMOTO="$(git rev-parse -q --verify 'refs/remotes/origin/main^{commit}')" || errore "origin non ha il ramo main"
git merge-base --is-ancestor "$REMOTO" "$VECCHIO" \
    || errore "su GitHub ci sono commit che «pubblico» non ha (git log pubblico..origin/main): portane le modifiche in" \
              "«main» e riallinea «pubblico», poi rilancia"

if [ "$RILASCIO" = si ]; then
    VERSIONE="$(python3 tools/versione.py)" || errore "VERSIONE non va bene"
    TAG="v$VERSIONE"
    python3 tools/versione.py --note > "$LAVORO/note.md" || errore "NOVITA.md non e' pronto per la $VERSIONE"
    git rev-parse -q --verify "refs/tags/$TAG" >/dev/null && errore "il tag $TAG c'e' gia': alza il numero in VERSIONE"
    [ -z "$(git ls-remote --tags origin "refs/tags/$TAG")" ] || errore "il tag $TAG c'e' gia' su GitHub"
    command -v gh >/dev/null || errore "per il rilascio serve gh"
    gh auth status >/dev/null 2>&1 || errore "gh non e' autenticato (gh auth login)"
fi

# --- 2. il commit (nessun ramo cambia finche' i controlli non passano) ------------------------------------------
if [ "$(git rev-parse 'main^{tree}')" = "$(git rev-parse "$VECCHIO^{tree}")" ]; then
    NUOVO="$VECCHIO"
    echo "«pubblico» ha gia' il contenuto di «main»"
else
    if [ -n "$MESSAGGIO" ]; then printf '%s\n' "$MESSAGGIO"; else git log -1 --format=%B main; fi > "$LAVORO/messaggio"
    NUOVO="$(git commit-tree 'main^{tree}' -p "$VECCHIO" -F "$LAVORO/messaggio")" || errore "commit non riuscito"
    echo "commit ${NUOVO:0:10}: $(git log -1 --format=%s "$NUOVO")"
    git diff --shortstat "$VECCHIO" "$NUOVO"
fi

# --- 3. i controlli ---------------------------------------------------------------------------------------------
tools/prima_di_pubblicare.sh "$REMOTO..$NUOVO" || errore "fermo: niente e' stato pubblicato"
tools/collauda.sh --statici || errore "collaudi falliti: niente e' stato pubblicato"

if [ "$NUOVO" = "$REMOTO" ] && [ "$RILASCIO" = no ]; then
    echo "pubblica_ramo.sh: GitHub e' gia' aggiornato"
    exit 0
fi
if [ "$PROVA" = si ]; then
    echo "pubblica_ramo.sh: prova riuscita: niente e' cambiato, ne' qui ne' su GitHub"
    exit 0
fi
if [ "$CONFERMA" = si ]; then
    COSA="spingo «pubblico» su $(git remote get-url origin)"
    [ "$RILASCIO" = si ] && COSA="$COSA, col tag $TAG e la release"
    read -r -p "$COSA. Confermi? [s/N] " RISPOSTA || RISPOSTA=''
    case "$RISPOSTA" in s|S|si|SI|sì) ;; *) errore "annullato: niente e' cambiato" ;; esac
fi

# --- 4. fuori ---------------------------------------------------------------------------------------------------
if [ "$NUOVO" != "$VECCHIO" ]; then
    git update-ref -m "pubblica_ramo.sh" refs/heads/pubblico "$NUOVO" "$VECCHIO" || errore "«pubblico» non aggiornato"
fi
git push origin refs/heads/pubblico:refs/heads/main \
    || errore "push non riuscito: «pubblico» e' pronto qui; rilancia quando e' risolto"
if [ "$RILASCIO" = si ]; then
    git tag -a "$TAG" -m "Ultima VI in italiano $VERSIONE" "$NUOVO" || errore "tag non creato"
    git push origin "refs/tags/$TAG" || errore "tag $TAG creato qui ma non spinto: git push origin refs/tags/$TAG"
    git show "$NUOVO:tools/scummvm-it.patch" > "$LAVORO/scummvm-it.patch" || errore "patch non trovata nel commit"
    (cd "$LAVORO" && sha256sum scummvm-it.patch > SHA256SUMS) || errore "SHA256SUMS non scritto"
    PRE=()
    [[ "$VERSIONE" == 0.* ]] && PRE=(--prerelease)
    gh release create "$TAG" --verify-tag --title "$TAG" --notes-file "$LAVORO/note.md" "${PRE[@]}" \
        "$LAVORO/scummvm-it.patch" "$LAVORO/SHA256SUMS" \
        || errore "il tag $TAG e' su GitHub ma la release no: rifalla con «gh release create $TAG»"
fi
echo "pubblica_ramo.sh: fatto (${NUOVO:0:10} su origin/main$([ "$RILASCIO" = si ] && echo ", release $TAG"))"
