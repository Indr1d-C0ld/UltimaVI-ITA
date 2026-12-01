#!/bin/bash
# F6.4, dialoghi seconda meta': i percorsi dei listati toccati con tools/u6interp.py (interp/percorsi.txt) e i rapporti
# completi (interp/<listato>.txt). Si lancia da qualunque cartella.
R=/data/claude/ultima6
Q=$(cd "$(dirname "$0")" && pwd)/interp
mkdir -p "$Q"
I="python3 $R/tools/u6interp.py"
P="$Q/percorsi.txt"
: > "$P"
p() {   # p ETICHETTA DESCRIZIONE argomenti...
    local e="$1" d="$2"; shift 2
    printf '\n==================== %s: %s\n$ u6interp.py %s\n' "$e" "$d" "$*" >> "$P"
    (cd "$R" && $I "$@") >> "$P" 2>&1
}

# --- Manrel (A040): i fiori per Beyvin
p M1 "bit 7, runa 242 addosso, niente fiori: si' -> +2 e bit 1; poi il grazie" A040_Manrel --mondo base --bit 40:7 --oggetti 1:242 --risposte flow,y,flow,cryp,bye
p M1d "lo stesso nell'originale, con la runa in una borsa di Dupre" A040_Manrel --mondo base --bit 40:7 --borsa 2:242 --motore dos --risposte flow,y,bye
p M2 "bit 7, fiori addosso (anche con la runa): nessuna domanda, nessun karma" A040_Manrel --mondo base --bit 40:7 --oggetti 1:139,1:242 --risposte flow,beyv,bye
p M2d "bit 7, fiori in una borsa di Dupre, nell'originale: nessuna domanda" A040_Manrel --mondo base --bit 40:7 --borsa 2:139 --motore dos --risposte flow,bye
p M3 "bit 7, niente fiori ne' runa: si' -> lo spero, senza karma; la domanda torna" A040_Manrel --mondo base --bit 40:7 --risposte flow,y,cryp,y,bye
p M4 "bit 7, niente fiori: no -> la consegna ripetuta" A040_Manrel --mondo base --bit 40:7 --risposte cryp,n,bye
p M5 "senza bit 7: fiori e cripta come nell'originale; prende la chiave e i fiori, poi flow" A040_Manrel --mondo base --risposte flow,beyv,y,y,flow,bye
p M6 "bit 1 (gia' consegnati) e fiori addosso: solo il grazie, niente karma" A040_Manrel --mondo base --bit 40:7,40:1 --oggetti 1:139,1:242 --risposte flow,beyv,bye

# --- Penumbra (A041): il saluto per Karina
p P1 "primo incontro, poi kari: bit 0 e bit 4" A041_Penumbra --mondo base --risposte kari,bye
p P2 "nell'originale, 'sister' (prime 4 lettere), dopo una lettura dell'aura: i bit 1-3 non cambiano il 4" A041_Penumbra --mondo base --bit 41:0 --motore dos --risposte aura,y,sister,bye

# --- Karina (B035): le due sorelle
p K1 "saluto di Penumbra (41:0, 41:4): si' -> il saluto, +2, bit 1; la seconda volta la risposta di sempre" B035_Karina --mondo base --bit 41:0,41:4 --risposte sist,y,penu,y,bye
p K2 "Penumbra incontrata, senza saluto (41:0): la risposta di sempre, niente karma" B035_Karina --mondo base --bit 41:0 --risposte sist,y,bye
p K3 "Penumbra mai incontrata: si' -> -2, a ogni bugia" B035_Karina --mondo base --risposte sist,y,penu,y,bye
p K4 "no: la risposta di sempre" B035_Karina --mondo base --risposte sist,n,bye
p K5 "saluto gia' riferito (134:1) e Penumbra 41:4: la risposta di sempre, nessun karma" B035_Karina --mondo base --bit 41:0,41:4,134:1 --risposte penu,y,bye

# --- Sylaina (B048): la carta di Nathaniel
p S1 "tavola d'argento 389 addosso: pira -> la verita', +5, bit 1; dono di 100 monete dall'Avatar" B048_Sylaina --mondo base --oggetti 1:389 --risposte pira,y,100,pira,bye
p S2 "bit 4 di Homer: teso -> 'quale tesoro?' e la verita'; nessun dono" B048_Sylaina --mondo base --bit 116:4 --risposte teso,n,bye
p S3 "solo il mantello 81: nessuna verita' (pira e teso come senza tesoro)" B048_Sylaina --mondo base --oggetti 1:81 --risposte pira,teso,bye
p S4 "bit 1 gia' acceso: pira -> variante; teso -> variante e il dono; troppo oro, poi 0" B048_Sylaina --mondo base --bit 147:1,147:0 --oggetti 1:389 --oro 1:50,2:5000 --risposte pira,teso,y,60,0,bye
p S5 "Sionnach vicino: lei congeda" B048_Sylaina --mondo base --oggetti 1:389 --vicini 179 --risposte pira
p S6 "nell'originale: la tavola in una borsa di Dupre; dono con l'oro dell'Avatar in una borsa" B048_Sylaina --mondo base --borsa 2:389,1:88x40 --oro 1:0,2:0 --motore dos --risposte map,y,30,bye

# --- de Hugh (B058): il demone del deserto
p D1 "primo incontro, Sin'Vraal conosciuto (141:0): sin -> la rinuncia, +2, bit 1; poi esercito e demone" B058_de_Hugh --mondo base --bit 141:0 --risposte y,sin,army,demo,bye
p D2 "Sin'Vraal non conosciuto: la risposta di sempre" B058_de_Hugh --mondo base --bit 157:0 --risposte army,sin,bye
p D3 "bit 1 gia' acceso: niente karma" B058_de_Hugh --mondo base --bit 157:0,157:1,141:0 --risposte kill,warr,bye

# --- Koranada (B060)
p O1 "de Hugh ha rinunciato (157:1)" B060_Koranada --mondo base --bit 159:0,157:1 --risposte cour,bye
p O2 "senza: la risposta di sempre" B060_Koranada --mondo base --bit 159:0 --risposte brav,bye

# --- Lenora (A059): «liberare» dopo R13
p L1 "runa 245 addosso, prima visita: R13, poi free -> variante" A059_Lenora --mondo base --oggetti 1:245 --risposte free,rune,bye
p L2 "bit 2 gia' acceso, senza runa: free -> variante" A059_Lenora --mondo base --bit 59:0,59:2 --risposte deal,bye
p L3 "senza bit 2: free -> l'originale" A059_Lenora --mondo base --bit 59:0 --risposte free,bye

# --- Boskin (A060): «andare» e «bugia» dopo R14
p B1 "runa 245 addosso, primo incontro: R14, poi go e lie -> varianti, nessun karma ne' bit 1" A060_Boskin --mondo base --oggetti 1:245 --risposte x,go,lie,rune,bye
p B2 "bit 2 gia' acceso, senza runa: let, fool -> varianti" A060_Boskin --mondo base --bit 60:0,60:2 --risposte let,fool,bye
p B3 "senza bit 2: go, y -> l'originale col -5" A060_Boskin --mondo base --bit 60:0 --risposte go,y
p B4 "senza bit 2: lie, n -> l'originale col bit 1" A060_Boskin --mondo base --bit 60:0 --risposte lie,n

# --- i rapporti completi
for L in A040_Manrel A041_Penumbra A059_Lenora A060_Boskin B035_Karina B048_Sylaina B058_de_Hugh B060_Koranada; do
    (cd "$R" && $I "$L") > "$Q/$L.txt" 2>&1
done
echo "fatto: $P e i rapporti in $Q"
