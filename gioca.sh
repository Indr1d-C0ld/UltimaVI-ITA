#!/bin/bash
# Avvia Ultima VI in italiano con la ScummVM di scummvm-it, scrivendo lo stato del gioco per
# la Mappa di Britannia (si spegne dal menu Opzioni di gioco) e avviando il cronista
# che ne ricava diario, missioni e traguardi.
# Le schermate (Alt+S) vanno in privato/schermate/arrivo/: il cronista le archivia per la pagina
# Archivio (mappa/archivio.py); quando il gioco si chiude gli si da' il tempo di prendere anche le
# ultime. Prima di avviare il gioco si applicano i ritratti personali scelti nel sito
# (mappa/ritratti.py applica, che riscrive i PORTRAIT.* di build/ul6): se non riesce si gioca lo
# stesso, con i ritratti che ci sono. L'indice dei salvataggi per la pagina Archivio
# (mappa/salvataggi.py indicizza, che trova da solo la cartella dei salvataggi di questa ScummVM,
# anche con gli argomenti dati qui) si rifa' prima di giocare e dopo.
# I salvataggi e la configurazione di questa ScummVM stanno in una cartella loro, U6_DATI (di serie
# ~/.local/share/ultima6-ita): scummvm.ini, con le impostazioni video, e salvataggi/. Vedi piu' sotto.
# Gli argomenti dati qui passano a ScummVM: per esempio ./gioca.sh --fullscreen (a schermo pieno).
# Un gioco per volta: il lanciatore tiene un lucchetto (flock) su build/ul6 e un secondo lancio si rifiuta.
# Il sito e' la cartella U6_SITO, di serie sito/ accanto a questo file (la prepara mappa/pubblica.sh).
# i file nuovi nascono 640 e le cartelle nuove 2750: con un server web di un altro utente (privato/ setgid
# col suo gruppo) il sito legge vivo.json ma non lo puo' riscrivere
umask 027
QUI="$(cd "$(dirname "$0")" && pwd)"
SITO="${U6_SITO:-$QUI/sito}"
GIOCO="$QUI/build/ul6"
export U6_LIVE_STATE="${U6_LIVE_STATE:-$SITO/privato/vivo.json}"
# il registro degli eventi per le Statistiche: ScummVM vi scrive segmenti SEG-*.jsonl, che il cronista assorbe e
# cancella (formato in mappa/studio/TELEMETRIA.md). La variabile si esporta sempre: accenderlo o spegnerlo lo decide
# la voce "Registro degli eventi" delle Opzioni di gioco (accesa di serie). La scelta sta nel file "interruttore" della
# cartella ("acceso" o "spento"), che il motore legge all'avvio e che vince sulla configurazione di ScummVM
export U6_TELEMETRIA="${U6_TELEMETRIA:-$SITO/privato/telemetria}"
# il registro delle conversazioni: alla fine di ogni dialogo ScummVM scrive un file CONV-*.json con le righe lette e le
# parole chieste (testi del gioco: restano in privato/), che il cronista assorbe e cancella. Stesso interruttore del
# registro degli eventi; di serie accanto alla coda (privato/conversazioni/), U6_CONVERSAZIONI= (vuota) lo spegne
# (formato in mappa/studio/TELEMETRIA.md, paragrafo 8)
export U6_CONVERSAZIONI="${U6_CONVERSAZIONI-$(dirname "$U6_TELEMETRIA")/conversazioni}"
# le scelte del menu Comodita' (e la voce "Posizione sulla mappa web" delle Opzioni di gioco) allo stesso modo
# stanno nel file "preferenze" di questa cartella, accanto alla coda: righe chiave=si/no, che il motore legge
# all'avvio e riscrive quando si salvano le Comodita' o le Opzioni di gioco (mappa/studio/COMODITA.md)
export U6_PREFERENZE="${U6_PREFERENZE:-$U6_TELEMETRIA}"

SCUMMVM_IT="$QUI/scummvm-it/scummvm"
[ -d "$GIOCO" ] || { echo "gioca.sh: manca $GIOCO: prima «python3 tools/u6it.py build» (README)" >&2; exit 1; }
[ -x "$SCUMMVM_IT" ] || { echo "gioca.sh: manca la ScummVM italiana ($SCUMMVM_IT): prima «tools/compila_scummvm.sh» (README, passo 2)" >&2; exit 1; }
[ -f "$QUI/scummvm-it/dati/ultima.dat" ] || { echo "gioca.sh: manca scummvm-it/dati/ultima.dat: prima «python3 tools/ultima_dat.py»" >&2; exit 1; }

# ScummVM compilata con la patch di oggi? Dopo un git pull che la cambia serve tools/aggiorna.sh: solo un avviso
[ -x "$QUI/tools/stato_scummvm.sh" ] && "$QUI/tools/stato_scummvm.sh" controlla

# il lucchetto lo eredita ScummVM (descrittore 9): cronista, ritratti.py e salvataggi.py partono senza
exec 9<"$GIOCO" || exit 1
if command -v flock >/dev/null && ! flock -n 9; then
    echo "gioca.sh: Ultima VI e' gia' in corso (un altro gioca.sh)" >&2
    exit 1
fi

ARRIVO="$SITO/privato/schermate/arrivo"
mkdir -p "$ARRIVO" 2>/dev/null || echo "gioca.sh: non posso creare $ARRIVO: le schermate non arriveranno all'Archivio" >&2
mkdir -p "$U6_TELEMETRIA" 2>/dev/null || echo "gioca.sh: non posso creare $U6_TELEMETRIA: il registro degli eventi non si scrivera'" >&2
if [ -n "$U6_CONVERSAZIONI" ]; then
    mkdir -p "$U6_CONVERSAZIONI" 2>/dev/null || echo "gioca.sh: non posso creare $U6_CONVERSAZIONI: le conversazioni non si scriveranno" >&2
fi
if [ "$(head -c 6 "$U6_TELEMETRIA/interruttore" 2>/dev/null)" = spento ]; then
    echo "gioca.sh: il registro degli eventi e' spento (lo si riaccende da Opzioni di gioco, Registro degli eventi)" >&2
fi
if [ -f "$QUI/mappa/ritratti.py" ]; then
    timeout 120 python3 "$QUI/mappa/ritratti.py" applica --sito "$SITO" 9<&- \
        || echo "gioca.sh: ritratti personali non applicati (si gioca con quelli che ci sono)" >&2
fi

# La cartella propria (onda 3). Prima il gioco usava la configurazione e i salvataggi comuni a tutte le ScummVM, e lanciato
# come ultima:ultima6 aveva un bersaglio provvisorio, che ScummVM non salva mai: le Opzioni video scelte nel gioco si
# perdevano. Ora:
#   $U6_DATI/scummvm.ini    la configurazione, con un bersaglio vero [ultima6]; nasce al primo avvio e poi e' del
#                           giocatore (qui non la si riscrive piu')
#   $U6_DATI/salvataggi/    i salvataggi ultima6.NNN; al primo avvio vi si COPIANO quelli di prima, che restano dov'erano
# Chi da' --config= (o -c), --savepath= o SCUMMVM_SAVEPATH vince: con una configurazione sua tutto resta come prima.
export U6_DATI="${U6_DATI:-${XDG_DATA_HOME:-$HOME/.local/share}/ultima6-ita}"
SUA_CONFIG='' SUOI_SALVATAGGI="$SCUMMVM_SAVEPATH"
for a in "$@"; do
    case "$a" in
        --config=*|-c*) SUA_CONFIG=1 ;;
        --savepath=*) SUOI_SALVATAGGI=1 ;;
    esac
done
PROPRI=() BERSAGLIO=ultima:ultima6

# Il gioco e' 320x200 e su un monitor del 1990 riempiva uno schermo 4:3: OpenGL lo porta alla grandezza della finestra
# o dello schermo intero con quelle proporzioni (aspect_ratio, stretch_mode=fit) e bande nere ai lati su un 16:9;
# sharp-bilinear-simple tiene i pixel nitidi e tutti uguali. I pixel che disegna il gioco non cambiano.
crea_configurazione() {
    cat > "$1.nuovo" <<INI && mv "$1.nuovo" "$1"
[scummvm]
gfx_mode=opengl
stretch_mode=fit
aspect_ratio=true
shader=interpolation/sharp-bilinear-simple.glslp
fullscreen=false

[ultima6]
description=Ultima VI in italiano
engineid=ultima
gameid=ultima6
path=$GIOCO
INI
}

# una volta sola (.copiati): i salvataggi che la ScummVM di prima trovava da se' (salvataggi.py ne sa le regole)
copia_salvataggi() {
    local da a="$1" f nome n=0 persi=0
    da="$(python3 -c 'import sys
sys.path.insert(0, sys.argv[1])
import salvataggi
print(salvataggi.cartella_scummvm("/nessun-progetto", sys.argv[2]))' "$QUI/mappa" "$SITO" 2>/dev/null)" || return 1
    if [ -d "$da" ] && ! [ "$da" -ef "$a" ]; then
        for f in "$da"/ultima6.[0-9][0-9][0-9] "$da"/ultima6-[0-9]*.[0-9][0-9][0-9]; do
            [ -f "$f" ] || continue
            nome="ultima6.${f##*.}"
            if [ -e "$a/$nome" ]; then
                cmp -s "$f" "$a/$nome" || { echo "gioca.sh: $f non copiato: c'e' gia' $a/$nome" >&2; persi=$((persi + 1)); }
            elif cp -p "$f" "$a/.$nome.nuovo" && mv "$a/.$nome.nuovo" "$a/$nome"; then
                n=$((n + 1))
            else
                rm -f "$a/.$nome.nuovo"
                echo "gioca.sh: non riesco a copiare $f in $a: ci riprovo al prossimo avvio" >&2
                return 1
            fi
        done
    fi
    [ "$n" -gt 0 ] && echo "gioca.sh: copiati $n salvataggi da $da in $a (quelli di prima restano dov'erano)" >&2
    printf 'da: %s\ncopiati: %s\nnon copiati: %s\n' "$da" "$n" "$persi" > "$a/.copiati"
}

if [ -z "$SUA_CONFIG" ]; then
    if mkdir -p "$U6_DATI" 2>/dev/null \
        && { [ -s "$U6_DATI/scummvm.ini" ] || crea_configurazione "$U6_DATI/scummvm.ini"; }; then
        PROPRI+=(--config="$U6_DATI/scummvm.ini")
        # il bersaglio vero, se c'e' ancora
        grep -q '^\[ultima6\]' "$U6_DATI/scummvm.ini" && BERSAGLIO=ultima6
    else
        echo "gioca.sh: non posso scrivere in $U6_DATI: si gioca con la configurazione comune di ScummVM" >&2
    fi
    if [ -z "$SUOI_SALVATAGGI" ] && mkdir -p "$U6_DATI/salvataggi" 2>/dev/null; then
        [ -e "$U6_DATI/salvataggi/.copiati" ] || copia_salvataggi "$U6_DATI/salvataggi"
        PROPRI+=(--savepath="$U6_DATI/salvataggi")
    fi
fi

# l'indice dei salvataggi: salvataggi.py trova la cartella dei salvataggi di questa ScummVM come la trova
# ScummVM (gli argomenti del comando qui sotto, SCUMMVM_SAVEPATH, la configurazione), e gli argomenti di chi
# lancia (--savepath=, --config=, -c) glieli si passa dopo --, con quelli della cartella propria
indicizza() {
    [ -f "$QUI/mappa/salvataggi.py" ] || return 0
    timeout 60 python3 "$QUI/mappa/salvataggi.py" indicizza --sito "$SITO" --gioco "$GIOCO" -- "${PROPRI[@]}" "$@" 9<&- \
        || echo "gioca.sh: indice dei salvataggi non aggiornato" >&2
}
indicizza "$@"

# Il cronista e ScummVM partono in background e il lanciatore li aspetta: cosi' i segnali li decide lui.
# Ctrl+C nel terminale (SIGINT), un kill del lanciatore (SIGTERM) o il terminale chiuso (SIGHUP) diventano un SIGTERM
# a ScummVM, che per SDL e' una richiesta di uscita come la chiusura della finestra (dall'onda 2 la rispettano anche le
# scene: introduzione, zingara); il lanciatore aspetta che ScummVM esca davvero e solo allora ferma il
# cronista. Il cronista (--da-gioca) non si ferma per SIGINT e SIGHUP: lo ferma il lanciatore; se il lanciatore muore
# senza fermarlo (SIGKILL), il cronista se ne accorge e si ferma da se' quando il gioco non tiene piu' il lucchetto.
# Lo stato del cronista e' in privato/cronista.stato (JSON), il suo registro in privato/cronista.log.
CRONISTA='' SCUMMVM='' SENTINELLA='' ESITO=0 FERMATO='' AVVISI="$(mktemp 2>/dev/null)"
REGISTRO_CRONISTA="$SITO/privato/cronista.log"
trap '[ -n "$SENTINELLA" ] && kill "$SENTINELLA" 2>/dev/null; [ -n "$CRONISTA" ] && kill "$CRONISTA" 2>/dev/null; [ -n "$AVVISI" ] && rm -f "$AVVISI"' EXIT
trap 'FERMATO=1; [ -n "$SCUMMVM" ] && kill -TERM "$SCUMMVM" 2>/dev/null' INT TERM HUP
python3 "$QUI/mappa/cronista.py" --sito "$SITO" --gioco "$GIOCO" --da-gioca 9<&- &
CRONISTA=$!
# se il cronista non parte (errore all'avvio, un altro cronista che non lascia il lucchetto) lo si dice, senza far
# aspettare il gioco: una sentinella guarda dopo qualche secondo
(
    sleep 6
    if ! kill -0 "$CRONISTA" 2>/dev/null; then
        echo "gioca.sh: il cronista non e' partito: si gioca senza diario. Le sue ultime parole (in $REGISTRO_CRONISTA):" >&2
        tail -n 5 "$REGISTRO_CRONISTA" 2>/dev/null | sed 's/^/    /' >&2
    fi
) 9<&- &
SENTINELLA=$!
# --themepath: temi e translations.dat, per le finestre di ScummVM (salvataggio, aiuto dei tasti) in italiano;
# --screenshotpath: la cartella d'arrivo dell'Archivio (prima di "$@", che puo' cambiarla)
# Gli avvisi di ScummVM si vedono qui e restano in un file provvisorio: servono a capire se OpenGL non c'e'
avvia_scummvm() {
    "$SCUMMVM_IT" "${PROPRI[@]}" --extrapath="$QUI/scummvm-it/dati" --themepath="$QUI/scummvm-it/gui/themes" --path="$GIOCO" \
        --screenshotpath="$ARRIVO" "$@" "$BERSAGLIO" 2> >(exec 9<&-; exec tee "${AVVISI:-/dev/null}" >&2) &
    SCUMMVM=$!
    # wait si interrompe a ogni segnale preso dalla trap: si torna ad aspettare finche' ScummVM e' vivo
    while kill -0 "$SCUMMVM" 2>/dev/null; do
        wait "$SCUMMVM"
    done
    wait "$SCUMMVM"
    ESITO=$?
    SCUMMVM=
}
avvia_scummvm "$@"
# Senza OpenGL (una macchina virtuale, un driver che manca) ScummVM esce subito, con esito 0 e questo avviso: si riprova
# una volta col disegno senza OpenGL, che ha le stesse proporzioni ma ingrandisce soltanto per numeri interi
if [ -z "$FERMATO" ] && [ -n "$AVVISI" ] && grep -q 'Could not load any graphics mode' "$AVVISI"; then
    echo "gioca.sh: OpenGL non parte: riprovo senza (--gfx-mode=surfacesdl)" >&2
    avvia_scummvm "$@" --gfx-mode=surfacesdl --scaler=normal --scale-factor=2
fi
kill "$SENTINELLA" 2>/dev/null
SENTINELLA=
# ScummVM chiuso: il cronista elabora l'ultimo stato, archivia le schermate rimaste nell'arrivo, chiude la sessione ed
# esce; poi l'indice dei salvataggi, con quelli appena fatti. Con una partita lunga l'ultimo giro puo' durare: dopo un
# minuto non lo si aspetta piu' (finisce da solo, e il cronista della partita dopo aspetta che abbia finito)
if kill "$CRONISTA" 2>/dev/null; then
    for i in $(seq 600); do
        kill -0 "$CRONISTA" 2>/dev/null || break
        [ "$i" = 50 ] && echo "gioca.sh: il cronista chiude la sessione..." >&2
        sleep 0.1
    done
    if kill -0 "$CRONISTA" 2>/dev/null; then
        echo "gioca.sh: il cronista non ha ancora finito (processo $CRONISTA): finira' da solo" >&2
    else
        wait "$CRONISTA" 2>/dev/null || echo "gioca.sh: il cronista e' uscito con un errore (vedi $REGISTRO_CRONISTA)" >&2
    fi
fi
CRONISTA=
indicizza "$@"
exit "$ESITO"
