#!/bin/bash
# interp_f62.sh : i percorsi delle reazioni del lotto R1 (F6.2) con tools/u6interp.py, una conversazione dopo
# l'altra (--salva-mondo), con le parole chiave inglesi del listato. Uscita in interp/percorsi.txt; i rapporti
# completi (tutti i mondi) in interp/<listato>.txt. Nato da f6/prove/f61/dialoghi/interp_f61.sh.
cd /data/claude/ultima6
D=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f62/dialoghi
W=${SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f62/dialoghi}/mondi
mkdir -p $W $D/interp
I="python3 tools/u6interp.py"
RUNE="1:64.1,1:242,1:244,1:245,1:247,1:248,1:249"
t() { echo; echo "### $*"; }
{
t "LB1 Lord British: le otto rune, il gargoyle e karma 30 insieme: esce solo R01 (priorita')"
$I A005_Lord_British --mondo base --bit 5:7,13:6,64:6 --oggetti $RUNE --gargoyle --karma 30 --risposte bye --salva-mondo $W/lb1.json
t "LB0 le otto rune nello zaino, senza i bit di Ariana e Selganor (come lo scenario lb_otto_rune): R01"
$I A005_Lord_British --mondo base --bit 5:7 --oggetti $RUNE,1:243,1:246 --risposte bye
t "LB2 la visita dopo: R02"
$I A005_Lord_British --mondo $W/lb1.json --risposte bye --salva-mondo $W/lb2.json
t "LB3 la visita dopo: R03"
$I A005_Lord_British --mondo $W/lb2.json --risposte bye --salva-mondo $W/lb3.json
t "LB4 la visita dopo: niente"
$I A005_Lord_British --mondo $W/lb3.json --risposte bye
t "LB5 karma risalito a 49: niente, il bit 3 resta"
$I A005_Lord_British --mondo $W/lb3.json --karma 49 --risposte bye --salva-mondo $W/lb5.json
t "LB6 karma a 50: CLEARF del bit 3, niente reazione"
$I A005_Lord_British --mondo $W/lb5.json --karma 50 --risposte bye --salva-mondo $W/lb6.json
t "LB7 karma di nuovo a 39: R03 di nuovo"
$I A005_Lord_British --mondo $W/lb6.json --karma 39 --risposte bye
t "LB8 l'Onore in custodia da Whitsaber (bit 4), senza la 247: R01"
$I A005_Lord_British --mondo base --bit 5:7,13:6,64:6,76:4 --oggetti 1:64.1,1:242,1:244,1:245,1:248,1:249 --risposte bye
t "LB9 la Compassione riportata ad Ariana (bit 6 e 2), senza la 243 nella compagnia: R01"
$I A005_Lord_British --mondo base --bit 5:7,13:6,13:2,64:6 --oggetti $RUNE --risposte bye
t "LB10 manca l'Umilta' (249): niente"
$I A005_Lord_British --mondo base --bit 5:7,13:6,64:6 --oggetti 1:64.1,1:242,1:244,1:245,1:247,1:248 --risposte bye
t "LB11 manca la Compassione (ne' 243 ne' bit 6 di Ariana): niente"
$I A005_Lord_British --mondo base --bit 5:7,64:6 --oggetti $RUNE --risposte bye
t "LB12 manca il Sacrificio (ne' 246 ne' bit 6 di Selganor): niente"
$I A005_Lord_British --mondo base --bit 5:7,13:6 --oggetti $RUNE --risposte bye
t "LB13 manca l'Onore (ne' 247 ne' bit 4 di Whitsaber): niente"
$I A005_Lord_British --mondo base --bit 5:7,13:6,64:6 --oggetti 1:64.1,1:242,1:244,1:245,1:248,1:249 --risposte bye
t "LB14 le rune nelle borse di Dupre, motore originale: R01"
$I A005_Lord_British --mondo base --bit 5:7,13:6,64:6 --oggetti 1:64.1 --borsa 2:242,2:244,2:245,2:247,2:248,2:249 --motore dos --risposte bye
t "LB14b le otto rune ma R01 gia' detta (bit 1), karma 75: niente, nessuna reazione"
$I A005_Lord_British --mondo base --bit 5:1,5:7 --oggetti $RUNE,1:243,1:246 --risposte bye
t "LB15 la chiave smarrita, col gargoyle: la chiave nuova e nessuna reazione (bit 2 spento)"
$I A005_Lord_British --mondo base --bit 5:7 --gargoyle --risposte bye
t "LB16 la prima visita, col gargoyle e karma 10: il Compendio, nessuna reazione"
$I A005_Lord_British --mondo base --gargoyle --karma 10 --caso min --risposte bye
t "LB17 dopo R02, «rep» e «name» e il ciclo: la reazione non si ripete"
$I A005_Lord_British --mondo base --bit 5:7 --oggetti 1:64.1 --gargoyle --risposte name,job,bye

t "GE1 Geoffrey: altare, Beh Lem e karma 15 insieme: R04 e BYE"
$I A007_Geoffrey --mondo base --bit 5:7,7:7,193:0 --compagnia 1,2,164 --karma 15 --risposte bye --salva-mondo $W/ge1.json
t "GE2 la visita dopo: R05 e BYE"
$I A007_Geoffrey --mondo $W/ge1.json --risposte bye --salva-mondo $W/ge2.json
t "GE3 la visita dopo: R06 e BYE"
$I A007_Geoffrey --mondo $W/ge2.json --risposte bye --salva-mondo $W/ge3.json
t "GE4 la visita dopo: la frase di sempre"
$I A007_Geoffrey --mondo $W/ge3.json --risposte bye
t "GE5 karma 29: la frase di sempre, il bit 3 resta"
$I A007_Geoffrey --mondo $W/ge3.json --karma 29 --risposte bye --salva-mondo $W/ge5.json
t "GE6 karma 30: CLEARF del bit 3 e la frase di sempre"
$I A007_Geoffrey --mondo $W/ge5.json --karma 30 --risposte bye --salva-mondo $W/ge6.json
t "GE7 karma 19: R06 di nuovo"
$I A007_Geoffrey --mondo $W/ge6.json --karma 19 --risposte bye
t "GE8 il primo incontro con l'altare gia' meditato: l'introduzione originale, nessuna reazione"
$I A007_Geoffrey --mondo base --bit 5:7,193:0 --risposte bye
t "GE9 prima di Lord British: «parla prima con Lord British»"
$I A007_Geoffrey --mondo base --bit 193:0 --risposte bye

t "NY1 Nystul, Mariah ha esaminato il libro: R07 e BYE"
$I A006_Nystul --mondo base --bit 6:7,33:7 --risposte bye --salva-mondo $W/ny1.json
t "NY2 la visita dopo: R07 di nuovo (D13 a, l'eccezione)"
$I A006_Nystul --mondo $W/ny1.json --risposte bye
t "NY3 senza il libro esaminato: il sollecito originale"
$I A006_Nystul --mondo base --bit 6:7 --risposte bye
t "NY4 il primo incontro, col libro gia' esaminato: l'introduzione originale"
$I A006_Nystul --mondo base --bit 33:7 --risposte y

t "MR1 Mariah col gargoyle, dopo la prova di magia: R08 prima del saluto"
$I A033_Mariah --mondo base --bit 33:5 --gargoyle --risposte bye --salva-mondo $W/mr1.json
t "MR2 la visita dopo: niente"
$I A033_Mariah --mondo $W/mr1.json --risposte bye
t "MR3 prima della prova di magia: la domanda, nessuna reazione"
$I A033_Mariah --mondo base --gargoyle --caso min --risposte bye

t "AN1 Anya alla taverna, runa data col permesso: R09, poi il saluto"
$I A015_Anya --mondo base --lavoro 144 --bit 13:6 --risposte bye --salva-mondo $W/an1.json
t "AN2 la visita dopo: niente"
$I A015_Anya --mondo $W/an1.json --lavoro 144 --risposte bye
t "AN3 runa avuta mentendo (bit 5 e 6 di Ariana): R10, niente benvenuto"
$I A015_Anya --mondo base --lavoro 144 --bit 13:5,13:6 --risposte bye --salva-mondo $W/an3.json
t "AN4 la visita dopo: niente (ne' R09 ne' R10)"
$I A015_Anya --mondo $W/an3.json --lavoro 144 --risposte bye
t "AN5 fuori dalla taverna: l'ora per se', BYE"
$I A015_Anya --mondo base --lavoro 145 --bit 13:6 --risposte bye
t "AN6 Matt ha sentito la musica (bit 1 di Matt) e la runa data: prima i grazie di Matt (L230), R09 dopo"
$I A015_Anya --mondo base --lavoro 144 --bit 13:6,14:1 --portata 2000 --risposte bye --salva-mondo $W/an6.json
$I A015_Anya --mondo $W/an6.json --lavoro 144 --risposte bye --salva-mondo $W/an7.json
$I A015_Anya --mondo $W/an7.json --lavoro 144 --risposte bye
t "AN8 la torta non portata (bit 4 senza 5): prima la torta (L235), R09 dopo"
$I A015_Anya --mondo base --lavoro 144 --bit 13:6,14:1,15:1,15:2,15:3,15:4 --portata 2000 --risposte bye --salva-mondo $W/an8.json
$I A015_Anya --mondo $W/an8.json --lavoro 144 --risposte bye

t "CU1 Cullen con Sherry: R11"
$I A025_Cullen --mondo base --compagnia 1,2,9 --risposte bye --salva-mondo $W/cu1.json
t "CU2 la visita dopo: niente"
$I A025_Cullen --mondo $W/cu1.json --risposte bye
t "CU3 senza Sherry: niente"
$I A025_Cullen --mondo base --risposte bye

t "AG1 Aganar, la Runa dell'Onesta' nella compagnia: R31; poi le tre risposte al passato"
$I A039_Aganar --mondo base --bit 39:0 --oggetti 1:242 --risposte rune,penu,beyv,bye --salva-mondo $W/ag1.json
t "AG2 la visita dopo, anche senza la runa: niente reazione, le risposte al passato"
$I A039_Aganar --mondo base --bit 39:0,39:1 --risposte beyv,care,bye
t "AG3 la runa nella borsa di Dupre, motore originale, primo incontro: R31 dopo il saluto"
$I A039_Aganar --mondo base --borsa 2:242 --motore dos --risposte bye
t "AG4 senza la runa: niente, e le risposte originali"
$I A039_Aganar --mondo base --bit 39:0 --risposte rune,penu,beyv,bye

t "NO1 Nomaan, la Runa del Valore, al ritorno: R12"
$I A044_Nomaan --mondo base --bit 44:0 --oggetti 1:244 --lavoro 144 --risposte bye --salva-mondo $W/no1.json
t "NO2 la visita dopo: niente"
$I A044_Nomaan --mondo $W/no1.json --lavoro 144 --risposte bye
t "NO3 il primo incontro (chiede il nome), con la runa: R12 dopo il saluto"
$I A044_Nomaan --mondo base --oggetti 1:244 --lavoro 144 --risposte Avatar,bye
t "NO4 durante la rissa (lavoro 153): BYE"
$I A044_Nomaan --mondo base --bit 44:0 --oggetti 1:244 --lavoro 153 --risposte bye

t "LE1 Lenora, la Runa della Giustizia: R13"
$I A059_Lenora --mondo base --bit 59:0 --oggetti 1:245 --risposte bye --salva-mondo $W/le1.json
t "LE2 la visita dopo: niente"
$I A059_Lenora --mondo $W/le1.json --risposte bye
t "LE3 Lenora offesa (bit 1): niente, il bit 2 resta spento"
$I A059_Lenora --mondo base --bit 59:0,59:1 --oggetti 1:245 --risposte bye

t "BO1 Boskin (facoltativa), la Runa della Giustizia: R14"
$I A060_Boskin --mondo base --bit 60:0 --oggetti 1:245 --risposte bye --salva-mondo $W/bo1.json
t "BO2 la visita dopo: niente"
$I A060_Boskin --mondo $W/bo1.json --risposte bye
t "BO3 il primo incontro («Who's there?»): R14 dopo"
$I A060_Boskin --mondo base --oggetti 1:245 --risposte Avatar,bye
t "BO4 Boskin non ha ancora parlato (bit 1): chiude prima, niente R14"
$I A060_Boskin --mondo base --bit 60:0,60:1 --oggetti 1:245 --caso min --risposte bye
$I A060_Boskin --mondo base --bit 60:0,60:1 --oggetti 1:245 --caso max --risposte bye

t "GW1 Gwenno, nella gilda di Selganor: R15"
$I A066_Gwenno --mondo base --bit 64:6 --risposte bye --salva-mondo $W/gw1.json
t "GW2 la visita dopo: niente"
$I A066_Gwenno --mondo $W/gw1.json --risposte bye
t "GW3 Gwenno nella compagnia: R15 dopo il suo saluto da compagna"
$I A066_Gwenno --mondo base --bit 64:6 --compagnia 1,2,66 --risposte bye
t "GW4 senza la gilda: niente"
$I A066_Gwenno --mondo base --risposte bye

t "MA1 Marney, la Runa della Spiritualita', al ritorno: R17"
$I A089_Marney --mondo base --bit 89:0 --oggetti 1:248 --risposte bye --salva-mondo $W/ma1.json
t "MA2 la visita dopo: niente"
$I A089_Marney --mondo $W/ma1.json --risposte bye
t "MA3 il primo incontro: R17 dopo il benvenuto"
$I A089_Marney --mondo base --oggetti 1:248 --risposte bye

t "CO1 Conor, la Runa dell'Umilta', al ritorno: R16"
$I A094_Conor --mondo base --bit 94:0 --oggetti 1:249 --risposte bye --salva-mondo $W/co1.json
t "CO2 la visita dopo: niente"
$I A094_Conor --mondo $W/co1.json --risposte bye
t "CO3 il primo incontro con Iolo: lo sguardo, il saluto, R16"
$I A094_Conor --mondo base --compagnia 1,2,4 --oggetti 1:249 --risposte bye

t "GT1 Gertan (facoltativa), l'altare meditato, al ritorno: R32"
$I B025_Gertan --mondo base --bit 124:0,193:0 --risposte bye --salva-mondo $W/gt1.json
t "GT2 la visita dopo: niente"
$I B025_Gertan --mondo $W/gt1.json --risposte bye
t "GT3 il primo incontro (chiede il nome): R32 dopo"
$I B025_Gertan --mondo base --bit 193:0 --risposte Avatar,bye
} > $D/interp/percorsi.txt 2>&1
grep -c . $D/interp/percorsi.txt
for L in A005_Lord_British A006_Nystul A007_Geoffrey A015_Anya A025_Cullen A033_Mariah A039_Aganar A044_Nomaan \
         A059_Lenora A060_Boskin A066_Gwenno A089_Marney A094_Conor B025_Gertan; do
  $I $L > $D/interp/$L.txt 2>&1
done
