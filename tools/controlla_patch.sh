#!/bin/bash
# La patch tools/scummvm-it.patch si applica a ScummVM v2.9.0? Non tocca scummvm-it/ e non compila niente.
#
#   tools/controlla_patch.sh           con gli oggetti di git di scummvm-it/, se c'e' (niente rete); altrimenti --clona
#   tools/controlla_patch.sh --clona   con un clone parziale da GitHub, delle sole cartelle che la patch tocca (una
#                                      quindicina di secondi): e' cio' che fa la CI, che scummvm-it/ non ce l'ha
#
# Un'altra patch: U6_PATCH=file tools/controlla_patch.sh. Esce con 0 se la patch si applica, con 1 altrimenti.
set -uo pipefail
QUI="$(cd "$(dirname "$0")/.." && pwd -P)"
PATCH="$(realpath -e "${U6_PATCH:-$QUI/tools/scummvm-it.patch}")" || exit 1
BASE_TAG=v2.9.0
SCUMMVM_GIT="${U6_SCUMMVM_GIT:-https://github.com/scummvm/scummvm.git}"

errore() { echo "controlla_patch.sh: $*" >&2; exit 1; }
case "${1:-}" in
    ''|--clona) ;;
    -h|--help) sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "controlla_patch.sh: opzione sconosciuta: $1 (vedi --help)" >&2; exit 2 ;;
esac
N="$(grep -c '^diff --git ' "$PATCH")"
[ "$N" -gt 0 ] || errore "in $PATCH non c'e' nessun file"
LAVORO="$(mktemp -d "${TMPDIR:-/tmp}/u6-patch-XXXXXX")" || errore "non posso creare una cartella provvisoria"
trap 'rm -rf "$LAVORO"' EXIT

if [ "${1:-}" != --clona ] && git -C "$QUI/scummvm-it" rev-parse -q --verify "$BASE_TAG^{commit}" >/dev/null 2>&1; then
    # in un indice provvisorio: ne' i sorgenti ne' l'indice vero di scummvm-it/ cambiano
    export GIT_INDEX_FILE="$LAVORO/indice"
    git -C "$QUI/scummvm-it" read-tree "$BASE_TAG" || errore "non leggo $BASE_TAG in scummvm-it/"
    git -C "$QUI/scummvm-it" apply --cached --check --whitespace=nowarn "$PATCH" \
        || errore "la patch non si applica a ScummVM $BASE_TAG"
    echo "la patch si applica a ScummVM $BASE_TAG ($N file; oggetti di scummvm-it/)"
    exit 0
fi

git -c advice.detachedHead=false clone -q --depth 1 --branch "$BASE_TAG" --filter=blob:none --sparse \
    "$SCUMMVM_GIT" "$LAVORO/scummvm" || errore "non riesco a scaricare ScummVM $BASE_TAG (serve la rete)"
sed -n 's|^diff --git a/\([^ ]*\)/[^/ ]* b/.*|\1|p' "$PATCH" | sort -u \
    | git -C "$LAVORO/scummvm" sparse-checkout set --stdin || errore "clone parziale non riuscito"
git -C "$LAVORO/scummvm" apply --check --whitespace=nowarn "$PATCH" \
    || errore "la patch non si applica a ScummVM $BASE_TAG"
echo "la patch si applica a ScummVM $BASE_TAG ($N file; clone parziale)"
