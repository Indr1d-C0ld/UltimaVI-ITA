#!/bin/bash
# F6.5, la resurrezione pagata (dialoghi-b): i sei guaritori con tools/u6interp.py, nei due motori.
#   interp/percorsi_<motore>.txt   le conversazioni scelte (una riga di intestazione per percorso, poi la conversazione)
#   interp/<listato>_<motore>.txt   i rapporti completi
#   interp/originale_<motore>.txt  gli stessi percorsi principali sui listati originali (src/converse), per confronto
# Uso: bash interp_f65b.sh [rapporti]   (con "rapporti" fa anche i rapporti completi, piu' lenti)
P=/data/claude/ultima6
Q=$(cd "$(dirname "$0")" && pwd)
O=$Q/interp
mkdir -p "$O"
cd "$P" || exit 1
I="python3 tools/u6interp.py"
L="A026_Tiberius A037_Dargoth A065_Tara A081_Tobatha A087_Dezana B049_Stephanie"

percorsi() {   # $1 = motore, $2 = --originale o vuoto
  local mot=$1 orig=$2
  for n in $L; do
    pr=400; [ "$n" = B049_Stephanie ] && pr=350
    C="--compagnia 1,2,4 --lavoro 144 --motore $mot $orig"
    echo "######## $n ($mot${orig:+, originale}) P1 corpo nella borsa di Dupre, $pr monete sciolte a Dupre e 30 in borsa: si'"
    $I $n $C --oro 1:0,2:$pr,4:0 --borsa 2:339.3,2:88x30 --risposte y
    echo "######## $n ($mot${orig:+, originale}) P2 corpo nello zaino di Dupre (in testa) con le 65 monete di Shamino, $pr sciolte a Dupre: si'"
    $I $n $C --oro 1:0,2:$pr,4:0 --oggetti 2:339.3 --nel-corpo 2:88x65 --risposte y
    echo "######## $n ($mot${orig:+, originale}) P3 oro dentro il corpo: Dupre 30 in borsa, $pr nel corpo (in borsa), Iolo 15: si'"
    $I $n $C --oro 1:0,2:0,4:15 --borsa 2:339.3,2:88x30 --nel-corpo 2:88x$pr --risposte y
    [ -n "$orig" ] && continue
    echo "######## $n ($mot) P4 meno di $pr al portatore: Avatar 100, Dupre 30 in borsa, Iolo 300: si' (la colletta)"
    $I $n $C --oro 1:100,2:0,4:300 --borsa 2:339.3,2:88x30 --risposte y
    echo "######## $n ($mot) P5 compagnia povera: Dupre 30 in borsa, Iolo 15: si'"
    $I $n $C --oro 1:0,2:0,4:15 --borsa 2:339.3,2:88x30 --risposte y
    echo "######## $n ($mot) P6 come P1, ma no"
    $I $n $C --oro 1:0,2:$pr,4:0 --borsa 2:339.3,2:88x30 --risposte n
    echo "######## $n ($mot) P7 mondo colletta_corpo (prova d3): si'"
    $I $n --mondo colletta_corpo --lavoro 144 --motore $mot --risposte y
    echo "######## $n ($mot) P8 mondo corpo_oro (prova d5: l'Avatar con 400 e in testa il corpo con 65): si'"
    $I $n --mondo corpo_oro --lavoro 144 --motore $mot --risposte y
    echo "######## $n ($mot) P9 due corpi (qualita' 0) nello zaino di Dupre, $((2*pr)) monete a Dupre: si', si'"
    $I $n --compagnia 1,2 --lavoro 144 --motore $mot --oro 1:0,2:$((2*pr)) --oggetti 2:339x2 --risposte y,y
    echo "######## $n ($mot) P10 due corpi, $((2*pr-1)) monete a Dupre: la prima pagata da lui, la seconda dalla colletta che non basta"
    $I $n --compagnia 1,2 --lavoro 144 --motore $mot --oro 1:0,2:$((2*pr-1)) --oggetti 2:339x2 --risposte y,y
    echo "######## $n ($mot) P11 no, poi la parola resu, poi si' (RAND al minimo: Tobatha non dice «Eh?»)"
    $I $n $C --oro 1:0,2:$pr,4:0 --borsa 2:339.3 --caso min --risposte n,resu,y
  done
}

for mot in dos scummvm; do
  percorsi $mot "" > "$O/percorsi_$mot.txt" 2>&1
  percorsi $mot --originale > "$O/originale_$mot.txt" 2>&1
  echo "percorsi $mot: $(grep -c '^########' "$O/percorsi_$mot.txt") (originale: $(grep -c '^########' "$O/originale_$mot.txt"))"
done
if [ "$1" = rapporti ]; then
  for n in $L; do
    for mot in dos scummvm; do
      $I $n --motore $mot > "$O/${n}_$mot.txt" 2>&1
      echo "$n $mot: $(wc -l < "$O/${n}_$mot.txt") righe"
    done
  done
fi
