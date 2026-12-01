#!/bin/bash
# interp_fix.sh: i percorsi della correzione dei dialoghi F6.2 (fix-dialoghi) con tools/u6interp.py. Dopo R12, R13, R14
# e R17 le risposte a "rune" (Nomaan anche "hole") sanno che la runa e' ritrovata; senza il bit, quelle originali.
# Uscita in interp/percorsi.txt, i rapporti completi in interp/<listato>.txt.
cd /data/claude/ultima6
D=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f62/fix-dialoghi
W=${SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f62/fix-dialoghi}/mondi
mkdir -p $W $D/interp
I="python3 tools/u6interp.py"
t() { echo; echo "### $*"; }
{
t "NO1 Nomaan al ritorno con la Runa del Valore: R12, poi rune, tale, rat, hole: la runa ritrovata"
$I A044_Nomaan --mondo base --bit 44:0 --oggetti 1:244 --lavoro 144 --risposte rune,tale,rat,hole,bye --salva-mondo $W/no1.json
t "NO2 la visita dopo: niente reazione, rune e hole sanno la runa ritrovata"
$I A044_Nomaan --mondo $W/no1.json --oggetti 1:64.1 --lavoro 144 --risposte rune,hole,bye
t "NO3 il primo incontro con la runa: R12 dopo il saluto, poi rune"
$I A044_Nomaan --mondo base --oggetti 1:244 --lavoro 144 --risposte Avatar,rune,hole,bye
t "NO4 senza la runa (bit 1 spento): le risposte originali"
$I A044_Nomaan --mondo base --bit 44:0 --lavoro 144 --risposte rune,hole,bye
t "NO5 la bottega dopo R12: buy, arm (il ramo del negozio intatto)"
$I A044_Nomaan --mondo $W/no1.json --lavoro 144 --risposte buy,arm,0,bye

t "LE1 Lenora con la Runa della Giustizia: R13, poi rune, thief"
$I A059_Lenora --mondo base --bit 59:0 --oggetti 1:245 --risposte rune,thie,just,rune,bye --salva-mondo $W/le1.json
t "LE2 la visita dopo: niente reazione, rune sa la runa ritrovata"
$I A059_Lenora --mondo $W/le1.json --risposte rune,bye
t "LE3 Lenora offesa (bit 1) con la runa: niente R13, rune originale"
$I A059_Lenora --mondo base --bit 59:0,59:1 --oggetti 1:245 --risposte rune,bye
t "LE4 senza la runa: rune originale"
$I A059_Lenora --mondo base --bit 59:0 --risposte rune,bye
t "LE5 primo incontro con la runa: saluto, R13, rune"
$I A059_Lenora --mondo base --oggetti 1:245 --risposte rune,bye

t "BO1 Boskin con la Runa della Giustizia (ha gia' parlato): R14, poi rune"
$I A060_Boskin --mondo base --bit 60:0 --oggetti 1:245 --risposte rune,bye --salva-mondo $W/bo1.json
t "BO2 la visita dopo: niente reazione, rune sa la runa ritrovata"
$I A060_Boskin --mondo $W/bo1.json --risposte rune,bye
t "BO3 senza la runa: rune originale"
$I A060_Boskin --mondo base --bit 60:0 --risposte rune,bye
t "BO4 primo incontro con la runa: Who's there, R14, rune"
$I A060_Boskin --mondo base --oggetti 1:245 --risposte Avatar,rune,bye

t "MA1 Marney al ritorno con la Runa della Spiritualita': R17, poi rune"
$I A089_Marney --mondo base --bit 89:0 --oggetti 1:248 --risposte rune,bye --salva-mondo $W/ma1.json
t "MA2 la visita dopo: niente reazione, rune sa la runa ritrovata"
$I A089_Marney --mondo $W/ma1.json --risposte rune,bye
t "MA3 primo incontro con la runa: R17, rune"
$I A089_Marney --mondo base --oggetti 1:248 --risposte rune,bye
t "MA4 senza la runa: rune originale"
$I A089_Marney --mondo base --risposte rune,bye
} > $D/interp/percorsi.txt 2>&1
grep -c . $D/interp/percorsi.txt
for L in A044_Nomaan A059_Lenora A060_Boskin A089_Marney A039_Aganar; do
  $I $L > $D/interp/$L.txt 2>&1
done
