#!/bin/bash
# Tutti i collaudi del progetto con un comando solo; esce con 0 solo se tutti tornano.
#
#   tools/collauda.sh                 tutto: controlli dei file, cataloghi, build, interprete, listati, banco
#   tools/collauda.sh --senza-banco   salta il banco del cronista (il pezzo più lungo)
#   tools/collauda.sh --statici       solo ciò che non vuole il gioco: sintassi dei .py, .json, script di shell,
#                                     lettura dei .po, QA dei dialoghi (va bene anche senza ul6/, per esempio in CI)
#
# Su un clone appena fatto mancano i listati di src/converse/: se mancano li scrive «u6it.py extract» (che non
# cambia i cataloghi, li riscrive uguali). Non tocca build/ul6, il sito né la configurazione di ScummVM.
set -uo pipefail
QUI="$(cd "$(dirname "$0")/.." && pwd -P)"
cd "$QUI" || exit 1
export PYTHONDONTWRITEBYTECODE=1

BANCO=si
STATICI=no
for a in "$@"; do
    case "$a" in
        --senza-banco) BANCO=no ;;
        --statici) STATICI=si; BANCO=no ;;
        -h|--help) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "collauda.sh: opzione sconosciuta: $a (vedi --help)" >&2; exit 2 ;;
    esac
done

FALLITI=()
prova() {   # prova NOME COMANDO...: lancia, riassume l'esito, ricorda i falliti
    local nome="$1"; shift
    local reg
    reg="$(mktemp)"
    if "$@" >"$reg" 2>&1; then
        printf 'ok      %-28s %s\n' "$nome" "$(grep -v '^\s*$' "$reg" | tail -n 1 | cut -c1-90)"
    else
        printf 'FALLITO %-28s (uscita %d)\n' "$nome" "$?"
        tail -n 15 "$reg" | sed 's/^/        | /'
        FALLITI+=("$nome")
    fi
    rm -f "$reg"
}

# --- controlli che non vogliono il gioco -----------------------------------------------------------------------
if command -v git >/dev/null && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    elenco() { git ls-files -z -- "$@"; }
else
    elenco() { local p; for p in "$@"; do find . -path ./scummvm-it -prune -o -path ./mappa/studio -prune \
        -o -name "$p" -type f -print0; done; }
fi

sintassi_py() {
    elenco '*.py' | python3 -c '
import ast, sys
nomi = [n for n in sys.stdin.read().split("\0") if n]
cattivi = 0
for n in nomi:
    try:
        ast.parse(open(n, "rb").read(), n)
    except SyntaxError as e:
        cattivi += 1
        print("%s:%s: %s" % (n, e.lineno, e.msg))
print("%d file .py, %d con errori di sintassi" % (len(nomi), cattivi))
sys.exit(1 if cattivi else 0)'
}
json_validi() {
    elenco '*.json' | python3 -c '
import json, sys
nomi = [n for n in sys.stdin.read().split("\0") if n]
cattivi = 0
for n in nomi:
    try:
        json.load(open(n, encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as e:
        cattivi += 1
        print("%s: %s" % (n, e))
print("%d file .json, %d non validi" % (len(nomi), cattivi))
sys.exit(1 if cattivi else 0)'
}
shell_validi() {
    local f n=0 cattivi=0
    while IFS= read -r -d '' f; do
        n=$((n + 1))
        bash -n "$f" || cattivi=$((cattivi + 1))
        if command -v shellcheck >/dev/null; then shellcheck -S warning "$f" || cattivi=$((cattivi + 1)); fi
    done < <(elenco '*.sh')
    echo "$n script di shell, $cattivi con errori$(command -v shellcheck >/dev/null || echo ' (shellcheck assente: solo bash -n)')"
    [ "$cattivi" -eq 0 ]
}
po_leggibili() {
    python3 -c '
import glob, os, sys
sys.path.insert(0, "tools")
import u6po
n = 0
for p in sorted(glob.glob("traduzione/*.po")):
    n += len(u6po.read(p))
print("%d voci nei cataloghi, tutte leggibili e senza doppioni" % n)'
}

prova "sintassi dei .py" sintassi_py
prova "file .json" json_validi
prova "script di shell" shell_validi
prova "cataloghi .po" po_leggibili
prova "QA dei dialoghi" python3 tools/qa.py traduzione/dialoghi.po

# --- collaudi che vogliono il gioco (ul6/) ----------------------------------------------------------------------
if [ "$STATICI" = no ]; then
    prima=${#FALLITI[@]}
    prova "u6it.py check" python3 tools/u6it.py check
    if [ ${#FALLITI[@]} -gt "$prima" ]; then
        echo "collauda.sh: senza il gioco giusto in ul6/ e cataloghi validi gli altri collaudi non si fanno" >&2
    else
        if ! ls src/converse/*.u6s >/dev/null 2>&1; then
            echo "collauda.sh: mancano i listati in src/converse/: li scrive «python3 tools/u6it.py extract»"
            prova "u6it.py extract" python3 tools/u6it.py extract
        fi
        prova "build finta (test_build)" python3 tools/test_build.py
        prova "interprete (test_u6interp)" python3 tools/test_u6interp.py
        prova "listati (roundtrip)" python3 tools/roundtrip.py
        prova "rilocazione (reloc_test)" python3 tools/reloc_test.py
        prova "traguardi e ingressi" python3 mappa/strumenti/controlla_traguardi.py
        prova "botteghe" python3 mappa/strumenti/genera_botteghe.py --controlla
        prova "biblioteca (dati)" python3 mappa/strumenti/genera_biblioteca.py --controlla
        prova "biblioteca (prove)" python3 mappa/strumenti/prova_biblioteca.py
        prova "virtù ed epilogo" python3 mappa/strumenti/controlla_virtu.py
        if [ "$BANCO" = si ] && [ ! -d scummvm-it/engines/ultima/nuvie ]; then
            echo "salto   banco del cronista           vuole i sorgenti di scummvm-it/ (README, «Come si prepara», passo 2)"
            FALLITI+=("banco del cronista (manca scummvm-it/)")
        elif [ "$BANCO" = si ]; then
            prova "banco del cronista" python3 mappa/strumenti/banco_cronista.py
        fi
    fi
fi

if [ -d scummvm-it/.git ] && [ -f tools/scummvm-it.patch ]; then
    # la patch deve essere il diff di scummvm-it/ (i file nuovi aggiunti con «git add -N»): solo un avviso
    if ! git -C scummvm-it diff 2>/dev/null | cmp -s - tools/scummvm-it.patch; then
        echo "AVVISO  la patch tools/scummvm-it.patch non è il diff di scummvm-it/: se il motore è cambiato rifalla" \
             "(tools/README.md, «ScummVM»)"
    fi
fi

if [ ${#FALLITI[@]} -gt 0 ]; then
    echo "collauda.sh: ${#FALLITI[@]} collaudi falliti: ${FALLITI[*]}" >&2
    exit 1
fi
echo "collauda.sh: tutto ok"
