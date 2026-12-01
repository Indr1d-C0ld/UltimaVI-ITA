#!/bin/bash
# F6.4, dialoghi prima meta': i percorsi con tools/u6interp.py (interp/percorsi.txt) e i rapporti completi
# (interp/<listato>.txt) sugli otto listati di mod/converse di questo lavoro. Mondi salvati in una cartella
# temporanea (cancellata alla fine): le conversazioni in fila (Lazeena prima, Sasha, Artegal, Lazeena dopo) passano
# i bit da un listato all'altro con --salva-mondo.
#   interp_f64a.sh            percorsi e rapporti
#   interp_f64a.sh percorsi   solo i percorsi
P=/data/claude/ultima6
Q=$(dirname "$(readlink -f "$0")")
T=$(mktemp -d)
I="python3 $P/tools/u6interp.py"
mkdir -p "$Q/interp"
{
echo "### La colomba di Cove: Lazeena prima del messaggio, Sasha, Artegal due volte, Lazeena dopo (mondi in fila)"
$I A019_Lazeena --mondo base --risposte arta,bye --salva-mondo $T/m1.json
$I B027_Sasha --mondo $T/m1.json --risposte arta,laze,bye --salva-mondo $T/m2.json
$I B024_Artegal --mondo $T/m2.json --risposte xyz,laze,laze,dove,bye --salva-mondo $T/m3.json
$I A019_Lazeena --mondo $T/m3.json --risposte arta,arta,rhym,bye --salva-mondo $T/m4.json
$I A019_Lazeena --mondo $T/m4.json --risposte arta,bye
echo "### Troppo tardi?: senza statue, con due statue, con tre (la chiusura) e la visita dopo"
$I B073_Goodscrafter --mondo base --gargoyle --oggetti 1:76 --risposte help,cont,too,grie,name,job,xyz,bye
$I B073_Goodscrafter --mondo base --gargoyle --oggetti 1:76 --bit 172:0,189:0,190:0 --risposte help,pass,bye
$I B073_Goodscrafter --mondo base --gargoyle --oggetti 1:76 --bit 172:0,189:0,190:0,191:0 --risposte help,bye --salva-mondo $T/f1.json
$I B073_Goodscrafter --mondo $T/f1.json --risposte cont,help,too,grie,name,job,xyz,fami,cata,good,bye
$I B073_Goodscrafter --mondo base --gargoyle --oggetti 1:76 --bit 172:0,189:0,190:0,191:0 --motore dos --risposte prin,dili,bye
echo "### Il contorno: Guaritore, Armaiolo, Cuoco, senza e con il bit 1 del Fabbricante"
for b in "" ",172:1"; do
  $I B074_Healer --mondo base --gargoyle --oggetti 1:76 --bit 173:0$b --risposte good,fami,bye
  $I B075_Weaponsmith --mondo base --gargoyle --oggetti 1:76 --bit 174:0$b --risposte good,dish,appr,bye
  $I B076_Foodmaker --mondo base --gargoyle --oggetti 1:76 --bit 175:0$b --risposte good
done
echo "### L'obolo: 9 monete, poi 10 (con la mappa che costa ancora), poi 50; motore originale"
$I A047_Heftimus --mondo base --oro 1:100,2:0 --motore dos --risposte y,9,bye --salva-mondo $T/h1.json
$I A047_Heftimus --mondo $T/h1.json --risposte y,10,map,n,a,bye --salva-mondo $T/h2.json
$I A047_Heftimus --mondo $T/h2.json --risposte y,50,bye
} > "$Q/interp/percorsi.txt" 2>&1
echo "percorsi: $Q/interp/percorsi.txt"
if [ "$1" != percorsi ]; then
  for f in A019_Lazeena B024_Artegal B027_Sasha B073_Goodscrafter B074_Healer B075_Weaponsmith B076_Foodmaker A047_Heftimus; do
    $I $f > "$Q/interp/$f.txt" 2>&1
    echo "$f: $?"
  done
fi
rm -rf "$T"
