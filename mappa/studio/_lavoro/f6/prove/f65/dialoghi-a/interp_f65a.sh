#!/bin/bash
# F6.5, consegne, Charlotte e Mortude (dialoghi-a): i percorsi con tools/u6interp.py (interp/percorsi.txt) e i rapporti
# completi (interp/<listato>_<motore>.txt) sui listati di mod/converse di questo lavoro, coi due motori. RADICE (di
# serie il progetto) per una copia di prova in scratch. Mondi salvati in una cartella temporanea, cancellata alla fine.
#   interp_f65a.sh            percorsi e rapporti
#   interp_f65a.sh percorsi   solo i percorsi
P=${RADICE:-/data/claude/ultima6}
Q=$(dirname "$(readlink -f "$0")")
T=$(mktemp -d)
I="python3 $P/tools/u6interp.py"
mkdir -p "$Q/interp"
{
for M in dos scummvm; do
echo "######## motore $M"
echo "### Sandy: l'uovo nello zaino di Dupre, nella borsa, in due posti (prende al portatore che OBJINPARTY trova), senza"
$I A075_Sandy --mondo base --motore $M --oggetti 2:417 --risposte y,n,bye
$I A075_Sandy --mondo base --motore $M --borsa 2:417 --risposte y,n,bye --salva-mondo $T/s1.json
$I A075_Sandy --mondo $T/s1.json --risposte pie,map,bye
$I A075_Sandy --mondo base --motore $M --oggetti 1:417 --borsa 2:417 --risposte y,n,bye
$I A075_Sandy --mondo base --motore $M --risposte pie,bye
echo "### Ephemerides: la lente nella borsa, poi la spada di vetro (L003: la lente torna col GIVE dal suo zaino)"
$I A035_Ephemerides --mondo base --motore $M --lavoro 143 --borsa 2:396 --oggetti 1:48 --risposte lens,bye --salva-mondo $T/e1.json
$I A035_Ephemerides --mondo $T/e1.json --risposte bye
$I A035_Ephemerides --mondo base --motore $M --lavoro 143 --risposte lens,bye
echo "### Pridgarm: la 64/11 nella borsa; con la 64/13 nello zaino prima; senza"
$I A061_Pridgarm --mondo base --motore $M --bit 61:2 --borsa 2:64.11 --risposte y
$I A061_Pridgarm --mondo base --motore $M --bit 61:2 --oggetti 2:64.13 --borsa 2:64.11 --risposte y
$I A061_Pridgarm --mondo base --motore $M --bit 61:2 --risposte y,boh
echo "### Homer: il mantello nella borsa (karma +10 una volta, poi il congedo), senza"
$I B017_Homer --mondo base --motore $M --bit 116:5 --borsa 2:81 --risposte y,y --salva-mondo $T/h1.json
$I B017_Homer --mondo $T/h1.json --risposte bye
$I B017_Homer --mondo base --motore $M --bit 116:5 --risposte y,y
echo "### Morchella: lo scudo nella borsa (il pezzo di mappa a Dupre), poi di nuovo; senza"
$I B057_Morchella --mondo base --motore $M --borsa 2:16 --risposte shie,y --salva-mondo $T/m1.json
$I B057_Morchella --mondo $T/m1.json --risposte shie,bye
$I B057_Morchella --mondo base --motore $M --risposte shie,bye
echo "### Charlotte (lavoro 144): la lana a Dupre; all'Avatar e a Dupre; a Iolo, terzo; a nessuno"
$I A095_Charlotte --mondo base --motore $M --lavoro 144 --oggetti 2:190 --risposte wool,y,y,bye
$I A095_Charlotte --mondo base --motore $M --lavoro 144 --oggetti 1:190,2:190 --risposte wool,y,2,y,bye
$I A095_Charlotte --mondo base --motore $M --lavoro 144 --compagnia 1,2,4 --oggetti 4:190 --risposte wool,y,y,bye
$I A095_Charlotte --mondo base --motore $M --lavoro 144 --risposte wool,y,bye
echo "### Mortude: il nome accende il bit 0, poi il saluto di ritorno"
$I B002_Mortude --mondo base --motore $M --risposte name,bye --salva-mondo $T/r1.json
$I B002_Mortude --mondo $T/r1.json --risposte bye
done
} > "$Q/interp/percorsi.txt" 2>&1
echo "percorsi: $Q/interp/percorsi.txt"
if [ "$1" != percorsi ]; then
  for f in A075_Sandy A035_Ephemerides A061_Pridgarm B017_Homer B057_Morchella A095_Charlotte B002_Mortude; do
    for M in dos scummvm; do
      $I $f --motore $M > "$Q/interp/${f}_$M.txt" 2>&1
      echo "$f $M: $?"
    done
  done
fi
rm -rf "$T"
