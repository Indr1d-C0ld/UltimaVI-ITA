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
# la voce "Registro degli eventi" delle Opzioni di gioco (accesa di serie). ScummVM lanciata come ultima:ultima6 ha
# un dominio di configurazione provvisorio che non si salva, quindi la scelta resta nel file "interruttore" della
# cartella ("acceso" o "spento"), che il motore legge all'avvio
export U6_TELEMETRIA="${U6_TELEMETRIA:-$SITO/privato/telemetria}"
# il registro delle conversazioni: alla fine di ogni dialogo ScummVM scrive un file CONV-*.json con le righe lette e le
# parole chieste (testi del gioco: restano in privato/), che il cronista assorbe e cancella. Stesso interruttore del
# registro degli eventi; di serie accanto alla coda (privato/conversazioni/), U6_CONVERSAZIONI= (vuota) lo spegne
# (formato in mappa/studio/TELEMETRIA.md, paragrafo 8)
export U6_CONVERSAZIONI="${U6_CONVERSAZIONI-$(dirname "$U6_TELEMETRIA")/conversazioni}"
# le scelte del menu Comodita' (e la voce "Posizione sulla mappa web" delle Opzioni di gioco) per lo stesso motivo
# stanno nel file "preferenze" di questa cartella, accanto alla coda: righe chiave=si/no, che il motore legge
# all'avvio e riscrive quando si salvano le Comodita' o le Opzioni di gioco (mappa/studio/COMODITA.md)
export U6_PREFERENZE="${U6_PREFERENZE:-$U6_TELEMETRIA}"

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

# l'indice dei salvataggi: salvataggi.py trova la cartella dei salvataggi di questa ScummVM come la trova
# ScummVM (gli argomenti del comando qui sotto, SCUMMVM_SAVEPATH, la configurazione), e gli argomenti di chi
# lancia (--savepath=, --config=, -c) glieli si passa dopo --
indicizza() {
    [ -f "$QUI/mappa/salvataggi.py" ] || return 0
    timeout 60 python3 "$QUI/mappa/salvataggi.py" indicizza --sito "$SITO" --gioco "$GIOCO" -- "$@" 9<&- \
        || echo "gioca.sh: indice dei salvataggi non aggiornato" >&2
}
indicizza "$@"

CRONISTA=
# anche se il lanciatore finisce male (un segnale), il cronista si ferma: SIGTERM, a cui fa l'ultimo giro
trap '[ -n "$CRONISTA" ] && kill "$CRONISTA" 2>/dev/null' EXIT
python3 "$QUI/mappa/cronista.py" --sito "$SITO" 9<&- &
CRONISTA=$!
# --themepath: temi e translations.dat, per le finestre di ScummVM (salvataggio, aiuto dei tasti) in italiano;
# --screenshotpath: la cartella d'arrivo dell'Archivio (prima di "$@", che puo' cambiarla)
"$QUI/scummvm-it/scummvm" --extrapath="$QUI/scummvm-it/dati" --themepath="$QUI/scummvm-it/gui/themes" --path="$GIOCO" \
    --screenshotpath="$ARRIVO" "$@" ultima:ultima6
# ScummVM chiuso: il cronista archivia le schermate rimaste nell'arrivo, chiude la sessione ed esce
# (al piu' un minuto); poi l'indice dei salvataggi, con quelli appena fatti
kill "$CRONISTA" 2>/dev/null
for _ in $(seq 600); do
    kill -0 "$CRONISTA" 2>/dev/null || break
    sleep 0.1
done
CRONISTA=
indicizza "$@"
