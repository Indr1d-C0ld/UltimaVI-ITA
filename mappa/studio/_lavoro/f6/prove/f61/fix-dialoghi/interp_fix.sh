#!/bin/bash
# interp_f61.sh : i percorsi della F6.1 con tools/u6interp.py (parole chiave inglesi del listato), uscita in
# interp/percorsi.txt. I rapporti completi (tutti i mondi) sono in interp/<listato>.txt.
cd /data/claude/ultima6
D=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f61/fix-dialoghi
W=${SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f61/fix-dialoghi}/mondi
mkdir -p $W
I="python3 tools/u6interp.py"
{
echo "### Catena di Matt, una conversazione dopo l'altra (--salva-mondo)"
$I A015_Anya --mondo base --lavoro 144 --risposte wish,y,wish,husb,bye --salva-mondo $W/m1.json
$I A011_Kenneth --mondo $W/m1.json --risposte matt,bye
$I A026_Tiberius --mondo $W/m1.json --risposte hear,bye --salva-mondo $W/m2.json
$I A011_Kenneth --mondo $W/m2.json --risposte deaf,bye --salva-mondo $W/m3.json
$I A013_Ariana --mondo $W/m3.json --lavoro 146 --risposte name,n,bye
$I A013_Ariana --mondo $W/m3.json --lavoro 146 --risposte name,y,papa,bye --salva-mondo $W/m4.json
$I A013_Ariana --mondo $W/m4.json --lavoro 144 --risposte papa,bye --salva-mondo $W/m5.json
$I A015_Anya --mondo $W/m5.json --lavoro 144 --portata 1 --risposte husb,wish,bye --salva-mondo $W/m6.json
$I A015_Anya --mondo $W/m6.json --lavoro 144 --portata 2000 --risposte bye --salva-mondo $W/m7.json
$I A015_Anya --mondo $W/m7.json --lavoro 144 --risposte bye
$I A014_Matt --mondo $W/m7.json --risposte bye
echo "### Rune: restituzione dalla borsa (motore originale), riprestito, seconda restituzione senza karma"
$I A013_Ariana --mondo base --bit 13:0,13:6 --borsa 2:243 --motore dos --lavoro 146 --risposte rune,y,rune,y,rune,y,rune,n,bye
$I A076_Whitsaber --mondo base --borsa 2:247 --motore dos --risposte rune,y,retu,y,rune,y,bye
echo "### Casi limite: permesso in sospeso (M8), runa avuta mentendo (R5), zaino pieno"
$I A013_Ariana --mondo base --bit 13:0,13:5,13:7,15:3 --lavoro 146 --risposte n,y,bye
$I A013_Ariana --mondo base --bit 13:0,13:1,13:5,13:7,15:3 --lavoro 144 --risposte y,bye
$I A013_Ariana --mondo base --bit 13:0,13:5,13:6 --oggetti 2:243 --lavoro 146 --risposte rune,y,bye
$I A013_Ariana --mondo base --bit 13:0,13:2,13:6 --portata 0 --lavoro 146 --risposte rune,y,bye
$I A076_Whitsaber --mondo base --bit 76:0,76:4 --oggetti 76:247 --portata 0 --risposte rune,y,bye
} > $D/interp/percorsi.txt 2>&1
grep -c . $D/interp/percorsi.txt
{
echo "### Correzione del collaudo: Tiberius e Kenneth dopo la scena (bit 1 di Matt) -> L110, nessun bit"
$I A026_Tiberius --mondo base --bit 14:0,14:1,15:0,15:1,15:2,15:3,15:4,15:5,13:0,13:1 --risposte deaf,hear,matt,bye
$I A011_Kenneth --mondo base --bit 14:0,14:1,15:0,15:1,15:2,15:3,15:4,15:5,13:0,13:1 --risposte matt,deaf,hear,bye
echo "### Prima della scena restano L100 (con i bit di Anya) e la riga generica"
$I A026_Tiberius --mondo base --bit 15:0,15:1 --risposte deaf,bye
$I A011_Kenneth --mondo base --bit 15:0,15:1,15:2 --risposte matt,bye
$I A026_Tiberius --mondo base --risposte matt,bye
$I A011_Kenneth --mondo base --bit 15:0,15:1 --risposte matt,bye
echo "### Ariana: l'invito senza domanda (fuori dalla taverna), il ricordo della promessa dopo la scena, il riprestito"
$I A013_Ariana --mondo base --bit 13:0,15:0,15:1,15:2,15:3 --lavoro 146 --risposte y,papa,bye
$I A013_Ariana --mondo base --bit 13:0,13:1,13:4,15:0,15:1,15:2,15:3 --lavoro 144 --risposte papa,bye
$I A013_Ariana --mondo base --bit 13:0,13:2,13:6 --oggetti 13:243 --lavoro 146 --risposte rune,y,bye
} > $D/interp/correzione.txt 2>&1
grep -c . $D/interp/correzione.txt
