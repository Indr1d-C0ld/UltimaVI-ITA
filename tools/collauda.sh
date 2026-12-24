#!/bin/bash
# Tutti i collaudi del progetto con un comando solo; esce con 0 solo se tutti tornano.
#
#   tools/collauda.sh                 tutto: controlli dei file, cataloghi, build, interprete, listati, banco
#   tools/collauda.sh --senza-banco   salta il banco del cronista (il pezzo più lungo)
#   tools/collauda.sh --statici       solo ciò che non vuole il gioco: versione, sintassi dei .py, .php, .json,
#                                     script di shell, lettura dei .po, QA dei dialoghi, regole del trasferimento
#                                     di un eroe (va bene anche senza ul6/: è ciò che fa la CI,
#                                     .github/workflows/collaudi.yml)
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
        -h|--help) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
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
php_validi() {
    command -v php >/dev/null || { echo "PHP assente: file .php non controllati"; return 0; }
    # un processo per file, otto alla volta
    local n
    n="$(elenco '*.php' | tr -cd '\0' | wc -c)"
    elenco '*.php' | xargs -0 -r -n 1 -P 8 php -d display_errors=1 -l | grep -v '^No syntax errors' | grep -v '^$'
    [ "${PIPESTATUS[1]}" -eq 0 ] || return 1
    echo "$n file .php, sintassi giusta"
}
shell_validi() {
    local f n=0 cattivi=0
    while IFS= read -r -d '' f; do
        n=$((n + 1))
        bash -n "$f" || cattivi=$((cattivi + 1))
        if command -v shellcheck >/dev/null; then shellcheck -S warning "$f" || cattivi=$((cattivi + 1)); fi
    done < <(elenco '*.sh' 'tools/hooks/*')
    echo "$n script di shell, $cattivi con errori$(command -v shellcheck >/dev/null || echo ' (shellcheck assente: solo bash -n)')"
    [ "$cattivi" -eq 0 ]
}
eseguibili() {
    # uno script con «#!» si deve poter lanciare da solo
    local f n=0 cattivi=0
    while IFS= read -r -d '' f; do
        [ -f "$f" ] && [ "$(head -c 2 "$f" | tr -d '\0')" = '#!' ] || continue
        n=$((n + 1))
        [ -x "$f" ] || { echo "$f: manca il bit di esecuzione (chmod +x)"; cattivi=$((cattivi + 1)); }
    done < <(elenco '*.py' '*.sh' 'tools/hooks/*')
    echo "$n script con «#!», $cattivi senza il bit di esecuzione"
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

prova "versione" python3 tools/versione.py --controlla
prova "sintassi dei .py" sintassi_py
prova "sintassi dei .php" php_validi
prova "file .json" json_validi
prova "script di shell" shell_validi
prova "bit di esecuzione" eseguibili
prova "cataloghi .po" po_leggibili
prova "QA dei dialoghi" python3 tools/qa.py traduzione/dialoghi.po
prova "eroe trasferito" python3 tools/test_trasferimento.py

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
        prova "copie della partita" python3 tools/test_partita.py
        prova "fonti dei dati (fasi)" python3 mappa/strumenti/fasi/tutti.py
        prova "generatori delle fasi" python3 mappa/strumenti/fasi/prova_fasi.py
        prova "traguardi e ingressi" python3 mappa/strumenti/controlla_traguardi.py
        prova "capitoli della storia" python3 mappa/strumenti/controlla_capitoli.py
        prova "botteghe" python3 mappa/strumenti/genera_botteghe.py --controlla
        prova "strade e guida (dati)" python3 mappa/strumenti/genera_strade.py --controlla
        prova "coperture della Mappa" python3 mappa/strumenti/genera_coperture.py --controlla
        prova "guida e Mappa (prove)" python3 mappa/strumenti/prova_guida.py
        if command -v node >/dev/null 2>&1; then
            prova "strade (prove)" node mappa/strumenti/prova_strade.mjs
        else
            echo "salto   strade (prove)               vuole Node.js (mappa/strumenti/prova_strade.mjs)"
        fi
        prova "biblioteca (dati)" python3 mappa/strumenti/genera_biblioteca.py --controlla
        prova "biblioteca (prove)" python3 mappa/strumenti/prova_biblioteca.py
        prova "rete di casa" python3 mappa/strumenti/prova_rete.py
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
    # i sorgenti di scummvm-it/ devono essere v2.9.0 più la patch: solo un avviso. Sulla macchina di chi sviluppa
    # basta il diff (i file nuovi sono «add -N»); se non torna, il confronto vero (una decina di secondi)
    if ! git -C scummvm-it diff 2>/dev/null | cmp -s - tools/scummvm-it.patch; then
        SORGENTI="$(tools/stato_scummvm.sh sorgenti 2>&1)"
        case $? in
            0) ;;
            10|11) echo "AVVISO  $SORGENTI: serve tools/aggiorna.sh" ;;
            *) echo "AVVISO  $SORGENTI"
               echo "        se il motore è cambiato rifai la patch (tools/README.md, «ScummVM»)" ;;
        esac
    fi
fi

if [ ${#FALLITI[@]} -gt 0 ]; then
    echo "collauda.sh: ${#FALLITI[@]} collaudi falliti: ${FALLITI[*]}" >&2
    exit 1
fi
echo "collauda.sh: tutto ok"
