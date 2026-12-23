#!/bin/bash
# Lo stato della ScummVM italiana (scummvm-it/) rispetto alla patch del repository (tools/scummvm-it.patch).
#
#   tools/stato_scummvm.sh controlla   l'impronta della compilazione contro la patch di oggi: al piu' una riga di
#                                      avviso, esce sempre con 0 e non tocca nulla (lo chiama gioca.sh)
#   tools/stato_scummvm.sh sorgenti    i sorgenti sono v2.9.0 piu' la patch di oggi (esce con 0), v2.9.0 pulita (10),
#                                      v2.9.0 piu' una patch di prima (11), o hanno altre modifiche (12)?
#   tools/stato_scummvm.sh allinea     porta i sorgenti a v2.9.0 piu' la patch di oggi: toglie la patch di prima e
#                                      mette la nuova. Si rifiuta se ci sono modifiche che non sono in una patch nostra
#   tools/stato_scummvm.sh scrivi      dopo una compilazione riuscita (lo fa tools/compila_scummvm.sh): scrive
#                                      l'impronta, cioe' con quale patch e' stato compilato il binario
#
# I due file di stato stanno nella cartella .git di scummvm-it/, dove git non li vede (non entrano nella patch e
# «git clean» non li cancella): u6-impronta (la patch del binario: SHA-256 e com'erano i sorgenti) e
# u6-patch-applicata (una copia della patch messa nei sorgenti, che serve a toglierla quando cambia). Per chi ha
# installato prima che ci fossero, la patch di prima si cerca nella storia di git di tools/scummvm-it.patch.
#
# «Uguali» vuol dire il contenuto dei file: si confrontano i sorgenti con un indice provvisorio fatto da v2.9.0 piu'
# la patch (l'indice vero di scummvm-it/ non si tocca: sulla macchina di chi sviluppa ha i file nuovi «add -N»).
# I file non tracciati che non sono nella patch contano come modifiche, tranne dati/ (ultima.dat e fonts.dat).
set -uo pipefail
QUI="$(cd "$(dirname "$0")/.." && pwd -P)"
SVM="$QUI/scummvm-it"
PATCH="$QUI/tools/scummvm-it.patch"
# la versione di ScummVM su cui e' fatta la patch (anche in tools/compila_scummvm.sh e nel README)
BASE_TAG=v2.9.0

errore() { echo "stato_scummvm.sh: $*" >&2; exit 2; }
sha() { sha256sum "$1" | cut -d' ' -f1; }

COMANDO="${1:-}"
case "$COMANDO" in
    controlla|sorgenti|allinea|scrivi) ;;
    -h|--help) sed -n '2,21p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "uso: tools/stato_scummvm.sh controlla|sorgenti|allinea|scrivi (vedi --help)" >&2; exit 2 ;;
esac

# --- controlla: veloce, niente git, mai un errore -----------------------------------------------------------------
if [ "$COMANDO" = controlla ]; then
    IMPRONTA="$SVM/.git/u6-impronta"
    [ -f "$PATCH" ] && [ -d "$SVM/.git" ] && command -v sha256sum >/dev/null || exit 0
    if [ ! -f "$IMPRONTA" ]; then
        echo "attenzione: non so con quale patch e' stata compilata la ScummVM italiana (compilata prima delle" \
             "impronte): dopo un aggiornamento del progetto serve tools/aggiorna.sh" >&2
        exit 0
    fi
    compilata="$(sed -n 's/^patch=//p' "$IMPRONTA" | head -n 1)"
    sorgenti="$(sed -n 's/^sorgenti=//p' "$IMPRONTA" | head -n 1)"
    if [ "$sorgenti" = altro ]; then
        echo "attenzione: la ScummVM italiana e' compilata da sorgenti con modifiche che non sono nella patch" \
             "(tools/stato_scummvm.sh sorgenti le elenca)" >&2
    elif [ "$compilata" != "$(sha "$PATCH")" ]; then
        echo "attenzione: la ScummVM italiana e' compilata con un'altra patch: tools/scummvm-it.patch e' cambiata" \
             "(per esempio con un git pull). Serve tools/aggiorna.sh, che la ricompila" >&2
    fi
    exit 0
fi

# --- gli altri comandi vogliono git e i sorgenti ------------------------------------------------------------------
command -v git >/dev/null || errore "manca git"
[ -d "$SVM/.git" ] || errore "mancano i sorgenti di ScummVM in scummvm-it/ (tools/prepara.sh li scarica)"
[ -f "$PATCH" ] || errore "manca $PATCH"
GITDIR="$(git -C "$SVM" rev-parse --absolute-git-dir)" || errore "scummvm-it/ non e' un repository git"
IMPRONTA="$GITDIR/u6-impronta"
APPLICATA="$GITDIR/u6-patch-applicata"
BASE="$(git -C "$SVM" rev-parse -q --verify "$BASE_TAG^{commit}")" \
    || errore "in scummvm-it/ manca il tag $BASE_TAG (va clonata con --branch $BASE_TAG: README, «Come si prepara»)"
LAVORO="$(mktemp -d "${TMPDIR:-/tmp}/u6-stato-XXXXXX")" || errore "non posso creare una cartella provvisoria"
trap 'rm -rf "$LAVORO"' EXIT
DIVERSI="$LAVORO/diversi"

# l'indice di BASE, una volta sola. Parte da una copia di quello vero (con la sua data): git ne tiene le date dei file
# non cambiati e non deve rileggere i 21.000 sorgenti; se non ci riesce, dal nulla (una decina di secondi)
INDICE_BASE="$LAVORO/indice.base"
cp -p "$GITDIR/index" "$INDICE_BASE" 2>/dev/null \
    && GIT_INDEX_FILE="$INDICE_BASE" git -C "$SVM" read-tree -m "$BASE" 2>/dev/null \
    || { rm -f "$INDICE_BASE"; GIT_INDEX_FILE="$INDICE_BASE" git -C "$SVM" read-tree "$BASE"; } \
    || errore "non leggo $BASE_TAG in scummvm-it/"
GIT_INDEX_FILE="$INDICE_BASE" git -C "$SVM" update-index -q --refresh >/dev/null 2>&1

# corrisponde [PATCH]: i sorgenti sono esattamente BASE (piu' PATCH)? I file diversi vanno in $DIVERSI
corrisponde() {
    local idx="$LAVORO/indice"
    cp -p "$INDICE_BASE" "$idx" || return 2
    if [ -n "${1:-}" ]; then
        GIT_INDEX_FILE="$idx" git -C "$SVM" apply --cached --whitespace=nowarn "$1" 2>/dev/null || return 1
    fi
    GIT_INDEX_FILE="$idx" git -C "$SVM" update-index -q --refresh >/dev/null 2>&1
    {
        GIT_INDEX_FILE="$idx" git -C "$SVM" diff-files --name-only
        GIT_INDEX_FILE="$idx" git -C "$SVM" ls-files --others --exclude-standard | grep -v '^dati/'
    } > "$DIVERSI"
    [ ! -s "$DIVERSI" ]
}

# la patch di prima: la copia salvata, o una delle versioni nella storia di git del progetto. Si prova prima, con
# «apply -R --check», che sia almeno applicata (veloce), poi l'uguaglianza vera
patch_di_prima() {
    local c candidato="$LAVORO/candidata"
    if [ -f "$APPLICATA" ] && git -C "$SVM" apply -R --check --whitespace=nowarn "$APPLICATA" 2>/dev/null \
            && corrisponde "$APPLICATA"; then
        echo "$APPLICATA"
        return 0
    fi
    git -C "$QUI" rev-parse --is-inside-work-tree >/dev/null 2>&1 || return 1
    while read -r c; do
        git -C "$QUI" show "$c:tools/scummvm-it.patch" > "$candidato" 2>/dev/null || continue
        cmp -s "$candidato" "$PATCH" && continue
        if git -C "$SVM" apply -R --check --whitespace=nowarn "$candidato" 2>/dev/null && corrisponde "$candidato"; then
            cp "$candidato" "$APPLICATA"
            echo "$APPLICATA"
            return 0
        fi
    done < <(git -C "$QUI" log --all --format=%H -- tools/scummvm-it.patch 2>/dev/null)
    return 1
}

# stato: 0 patch di oggi, 10 pulita, 11 patch di prima (in $PRIMA), 12 altro (file in $DIVERSI)
PRIMA=''
stato() {
    corrisponde "$PATCH" && return 0
    cp "$DIVERSI" "$LAVORO/diversi.oggi"
    corrisponde && return 10
    PRIMA="$(patch_di_prima)" && return 11
    cp "$LAVORO/diversi.oggi" "$DIVERSI"
    return 12
}

elenca_diversi() {
    sed 's/^/    /' "$DIVERSI" | head -n 20 >&2
    [ "$(wc -l < "$DIVERSI")" -gt 20 ] && echo "    ... e altri $(( $(wc -l < "$DIVERSI") - 20 ))" >&2
    return 0
}

stato
S=$?
case "$COMANDO" in
    sorgenti)
        case $S in
            0) echo "scummvm-it/: $BASE_TAG piu' la patch di oggi" ;;
            10) echo "scummvm-it/: $BASE_TAG pulita, senza la patch" ;;
            11) echo "scummvm-it/: $BASE_TAG piu' una patch di prima (copia in $PRIMA)" ;;
            12) echo "scummvm-it/: $BASE_TAG con modifiche che non sono in una patch nostra; rispetto alla patch di oggi" \
                     "sono diversi:"; elenca_diversi 2>&1 ;;
        esac
        exit $S ;;
    scrivi)
        case $S in
            0) printf 'patch=%s\nsorgenti=patch\n' "$(sha "$PATCH")" > "$IMPRONTA.nuova"; cp "$PATCH" "$APPLICATA" ;;
            11) printf 'patch=%s\nsorgenti=vecchia\n' "$(sha "$PRIMA")" > "$IMPRONTA.nuova" ;;
            10) printf 'patch=-\nsorgenti=pulita\n' > "$IMPRONTA.nuova" ;;
            *) printf 'patch=-\nsorgenti=altro\n' > "$IMPRONTA.nuova" ;;
        esac
        printf 'compilata=%s\n' "$(date -Iseconds)" >> "$IMPRONTA.nuova"
        mv -f "$IMPRONTA.nuova" "$IMPRONTA"
        case $S in
            0) echo "impronta: compilata con la patch di oggi" ;;
            11) echo "impronta: compilata con una patch di prima (tools/aggiorna.sh mette quella di oggi)" ;;
            10) echo "impronta: compilata senza la patch" ;;
            *) echo "impronta: compilata da sorgenti con modifiche che non sono nella patch" ;;
        esac
        exit 0 ;;
    allinea)
        case $S in
            0) echo "scummvm-it/: c'e' gia' la patch di oggi"
               cp "$PATCH" "$APPLICATA"
               exit 0 ;;
            11) echo "scummvm-it/: tolgo la patch di prima"
                git -C "$SVM" apply -R --whitespace=nowarn "$PRIMA" || errore "non riesco a togliere la patch di prima" ;;
            10) ;;
            12) echo "stato_scummvm.sh: in scummvm-it/ ci sono modifiche che non sono ne' nella patch di oggi ne' in" \
                     "una di prima: non le tocco. Rispetto alla patch di oggi sono diversi:" >&2
                elenca_diversi
                echo "Sulla macchina di chi sviluppa: rifai la patch (CONTRIBUTING.md, «Cambiare il motore»)." \
                     "Altrimenti, per ripartire da $BASE_TAG pulita: git -C scummvm-it checkout -- . e" \
                     "git -C scummvm-it clean -fd -e dati/" >&2
                exit 12 ;;
        esac
        echo "scummvm-it/: metto la patch di oggi"
        if ! git -C "$SVM" apply --whitespace=nowarn "$PATCH"; then
            if [ -n "$PRIMA" ]; then
                git -C "$SVM" apply --whitespace=nowarn "$PRIMA" \
                    && errore "la patch di oggi non si applica a $BASE_TAG: rimessa quella di prima" \
                    || errore "la patch di oggi non si applica, e quella di prima non si rimette: scummvm-it/ e' a meta'"
            fi
            errore "la patch di oggi non si applica a $BASE_TAG"
        fi
        cp "$PATCH" "$APPLICATA"
        exit 0 ;;
esac
