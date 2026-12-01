#!/bin/bash
# interprete_f65.sh : i listati della F6.5 nell'interprete dei listati (tools/u6interp.py), nei due motori, per le righe
# di mappa/manuale/motori.json scritte dall'agente dei registri (righe_motori_f65.py). Scrive interprete.txt qui accanto.
#   - i sei guaritori: 400 monete (350 Stephanie) al portatore, nella borsa; il corpo in testa con 65 monete dentro
#     (mondo corpo_oro, prova d5); il portatore povero e la colletta col corpo che ha oro (colletta_corpo, prova d3);
#   - le cinque consegne, se mod/converse le ha: l'oggetto nella borsa di Dupre (--borsa), e senza l'oggetto; Pridgarm
#     anche con una chiave 64 qualunque prima di quella della cella.
cd /data/claude/ultima6 || exit 1
O=mappa/studio/_lavoro/f6/prove/f65/registri/interprete.txt
r() { echo; echo "=================== $*"; timeout 300 python3 tools/u6interp.py "$@" 2>&1 | sed -n '/^> /,$p' | grep -v '^       *$' | grep -E '^> |perde|riceve|ottiene|RESURRECT|torna|karma|bit|In tutto|inventari|compagnia|!!|non ' ; }
{
echo "interprete_f65.sh, $(date '+%d/%m/%Y %H:%M'); tools/u6interp.py sha1 $(sha1sum tools/u6interp.py | cut -c1-12)"
for m in dos scummvm; do
  for g in A026_Tiberius:400 A037_Dargoth:400 A065_Tara:400 A081_Tobatha:400 A087_Dezana:400 B049_Stephanie:350; do
    n=${g%%:*}; q=${g##*:}
    r $n --motore $m --mondo base --oro 1:0,2:0 --borsa 2:88x$q --oggetti 2:339.3 --risposte y
    r $n --motore $m --mondo corpo_oro --risposte y
    r $n --motore $m --mondo colletta_corpo --risposte y
  done
  # le cinque consegne (solo se mod/converse le ha): l'oggetto nella borsa di Dupre, poi senza l'oggetto
  for c in "A075_Sandy|417|--risposte y" "A035_Ephemerides|396|--risposte lens" "A061_Pridgarm|64.11|--bit 61:2 --risposte y" \
           "B017_Homer|81|--bit 116:5 --risposte y,y" "B057_Morchella|16|--risposte shie,y"; do
    IFS='|' read n o resto <<< "$c"
    [ -f mod/converse/$n.u6s ] || { echo; echo "=================== $n: non ancora in mod/converse"; continue; }
    r $n --motore $m --mondo base --borsa 2:$o $resto
    r $n --motore $m --mondo base $resto
  done
  # Pridgarm con una chiave qualunque prima di quella della cella, nella borsa (la qualita', D52)
  [ -f mod/converse/A061_Pridgarm.u6s ] && r A061_Pridgarm --motore $m --mondo base --borsa 2:64.13,2:64.11 --bit 61:2 --risposte y
done
} > $O
echo "scritto $O ($(grep -c '^===' $O) conversazioni)"
