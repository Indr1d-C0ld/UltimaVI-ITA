#!/bin/bash
# interp_f63.sh : i percorsi delle reazioni dei lotti R2 e R3 (F6.3) con tools/u6interp.py, una conversazione dopo
# l'altra (--salva-mondo), con le parole chiave inglesi del listato. Uscita in interp/percorsi.txt; i rapporti
# completi (tutti i mondi) in interp/<listato>.txt. Nato da f6/prove/f62/dialoghi/interp_f62.sh.
cd /data/claude/ultima6
D=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f63/dialoghi
W=${SCRATCH:-/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f63/dialoghi}/mondi
mkdir -p $W $D/interp
I="python3 tools/u6interp.py"
t() { echo; echo "### $*"; }
{
# ------------------------------------------------------------------------------------------- lotto R2
t "MA1 Marney: Quenton in pace e la Runa della Spiritualita' nella compagnia: esce solo R17 (la runa prima)"
$I A089_Marney --mondo base --bit 89:0,91:5,90:5 --oggetti 1:248 --risposte bye --salva-mondo $W/ma1.json
t "MA2 la visita dopo: R18, poi «murd» e «mich» nella variante, «rune» nella variante della F6.2"
$I A089_Marney --mondo $W/ma1.json --risposte murd,mich,rune,bye --salva-mondo $W/ma2.json
t "MA3 la visita dopo: niente; le varianti restano"
$I A089_Marney --mondo $W/ma2.json --risposte kill,mich,bye
t "MA4 il primo incontro con Quenton in pace, senza la runa: R18 subito dopo il saluto"
$I A089_Marney --mondo base --bit 91:5,90:5 --risposte bye
t "MA5 solo Michael affrontato (Quenton non ancora in pace): niente, «mich» e «murd» originali"
$I A089_Marney --mondo base --bit 89:0,90:5 --risposte mich,murd,bye
t "MA6 nessuna impresa: il dialogo originale"
$I A089_Marney --mondo base --bit 89:0 --risposte mich,bye

t "MT1 Marta: Quenton in pace: R19, poi «haun» e «ghos» nelle varianti"
$I A085_Marta --mondo base --bit 91:5,90:5 --risposte haun,ghos,bye --salva-mondo $W/mt1.json
t "MT2 la visita dopo: niente; le varianti restano"
$I A085_Marta --mondo $W/mt1.json --risposte haun,bye
t "MT3 senza Quenton in pace: originale"
$I A085_Marta --mondo base --bit 90:5 --risposte haun,ghos,bye

t "GI1 Gideon: primo incontro con Quenton in pace: R20 dopo il benvenuto, «ghos» e «scre» nella variante"
$I A083_Gideon --mondo base --bit 91:5,90:5 --risposte ghos,scre,bye --salva-mondo $W/gi1.json
t "GI2 il ritorno: niente; la stanza (y) e il risveglio tornano al ciclo senza ripassare il blocco"
$I A083_Gideon --mondo $W/gi1.json --risposte room,y,ghos,bye
t "GI3 il ritorno con Quenton in pace e R20 non ancora detta: R20 dopo il «bentornato»"
$I A083_Gideon --mondo base --bit 83:0,91:5,90:5 --risposte bye
t "GI4 senza Quenton in pace: originale"
$I A083_Gideon --mondo base --bit 83:0,90:5 --risposte ghos,bye

t "YO1 Yorl: Michael affrontato: R21, poi «tale», «stiv», «mich» nelle varianti, «they» originale"
$I A086_Yorl --mondo base --bit 90:5 --risposte tale,stiv,mich,they,bye --salva-mondo $W/yo1.json
t "YO2 la visita dopo (ritorno): niente"
$I A086_Yorl --mondo $W/yo1.json --risposte stiv,bye
t "YO3 senza Michael affrontato: originale"
$I A086_Yorl --mondo base --bit 86:0 --risposte tale,stiv,mich,bye

t "TR1 Trenton: primo incontro con Michael affrontato: R22, poi «dela», «garg», «mich» nelle varianti"
$I A082_Trenton --mondo base --bit 90:5 --risposte dela,garg,mich,scre,bye --salva-mondo $W/tr1.json
t "TR2 il ritorno: niente"
$I A082_Trenton --mondo $W/tr1.json --risposte garg,bye
t "TR3 il ritorno con R22 non ancora detta: R22 dopo «Eccovi di nuovo qui»"
$I A082_Trenton --mondo base --bit 82:0,90:5 --risposte bye
t "TR4 senza Michael affrontato: originale"
$I A082_Trenton --mondo base --bit 82:0 --risposte dela,garg,mich,bye

t "ST1 Stivius: primo incontro con Michael affrontato: R23, poi le quattro varianti"
$I A084_Stivius --mondo base --bit 90:5 --risposte tale,murd,huge,garg,knee,bye --salva-mondo $W/st1.json
t "ST2 il ritorno: niente"
$I A084_Stivius --mondo $W/st1.json --risposte garg,bye
t "ST3 il ritorno con R23 non ancora detta: R23 (il salto del ritorno va a L900)"
$I A084_Stivius --mondo base --bit 84:0,90:5 --risposte bye --salva-mondo $W/st3.json
t "ST4 primo incontro con R23 e una compera di vino: dopo la compera (JUMP L001) R23 non si ripete"
$I A084_Stivius --mondo base --bit 90:5 --oro 1:200 --risposte buy,1,1,y,0,bye
t "ST5 senza Michael affrontato: originale"
$I A084_Stivius --mondo base --bit 84:0 --risposte tale,murd,huge,garg,bye

# ------------------------------------------------------------------------------------------- lotto R3
t "DU1 Dupre: Beh Lem nella compagnia e karma 30: esce solo R24"
$I A002_Dupre --mondo base --compagnia 1,2,3,4,164 --karma 30 --risposte bye --salva-mondo $W/du1.json
t "DU2 la visita dopo: R27"
$I A002_Dupre --mondo $W/du1.json --risposte bye --salva-mondo $W/du2.json
t "DU3 la visita dopo: niente"
$I A002_Dupre --mondo $W/du2.json --risposte garg,bye
t "DU4 karma 49: niente, il bit 2 resta"
$I A002_Dupre --mondo $W/du2.json --karma 49 --risposte bye --salva-mondo $W/du4.json
t "DU5 karma 50: CLEARF del bit 2, niente"
$I A002_Dupre --mondo $W/du4.json --karma 50 --risposte bye --salva-mondo $W/du5.json
t "DU6 karma 39: R27 di nuovo"
$I A002_Dupre --mondo $W/du5.json --karma 39 --risposte bye
t "DU7 senza Beh Lem, karma 75: niente"
$I A002_Dupre --mondo base --compagnia 1,2,3,4 --risposte bye

t "SH1 Shamino: il fuoco fatuo (bit 0 di 201) e karma 30: esce solo R26"
$I A003_Shamino --mondo base --compagnia 1,2,3,4 --bit 201:0 --karma 30 --risposte wisp,bye --salva-mondo $W/sh1.json
t "SH2 la visita dopo: R29"
$I A003_Shamino --mondo $W/sh1.json --risposte bye --salva-mondo $W/sh2.json
t "SH3 la visita dopo: niente"
$I A003_Shamino --mondo $W/sh2.json --risposte bye
t "SH4 karma 49: niente; 50: CLEARF; 39: R29 di nuovo"
$I A003_Shamino --mondo $W/sh2.json --karma 49 --risposte bye --salva-mondo $W/sh4.json
$I A003_Shamino --mondo $W/sh4.json --karma 50 --risposte bye --salva-mondo $W/sh5.json
$I A003_Shamino --mondo $W/sh5.json --karma 39 --risposte bye
t "SH5 senza fuoco fatuo, karma 75: niente"
$I A003_Shamino --mondo base --compagnia 1,2,3,4 --risposte bye

t "IO1 Iolo: il gargoyle e karma 30: esce solo R25"
$I A004_Iolo --mondo base --compagnia 1,2,3,4 --gargoyle --karma 30 --risposte bye --salva-mondo $W/io1.json
t "IO2 la visita dopo: R28"
$I A004_Iolo --mondo $W/io1.json --risposte bye --salva-mondo $W/io2.json
t "IO3 la visita dopo: niente; «story» e «garg» originali"
$I A004_Iolo --mondo $W/io2.json --risposte story,garg,bye
t "IO4 karma 49: niente; 50: CLEARF; 39: R28 di nuovo"
$I A004_Iolo --mondo $W/io2.json --karma 49 --risposte bye --salva-mondo $W/io4.json
$I A004_Iolo --mondo $W/io4.json --karma 50 --risposte bye --salva-mondo $W/io5.json
$I A004_Iolo --mondo $W/io5.json --karma 39 --risposte bye
t "IO5 nessuna impresa, karma 75: niente"
$I A004_Iolo --mondo base --compagnia 1,2,3,4 --risposte bye

t "CH1 Chuckles: Smith conosciuto (bit 0 di 132) e karma 15: esce solo R33"
$I A010_Chuckles --mondo base --bit 132:0 --karma 15 --risposte name,bye,n --salva-mondo $W/ch1.json
t "CH2 la visita dopo: R30"
$I A010_Chuckles --mondo $W/ch1.json --risposte bye,n --salva-mondo $W/ch2.json
t "CH3 la visita dopo: niente"
$I A010_Chuckles --mondo $W/ch2.json --risposte bye,n
t "CH4 karma 29: niente; 30: CLEARF; 19: R30 di nuovo"
$I A010_Chuckles --mondo $W/ch2.json --karma 29 --risposte bye,n --salva-mondo $W/ch4.json
$I A010_Chuckles --mondo $W/ch4.json --karma 30 --risposte bye,n --salva-mondo $W/ch5.json
$I A010_Chuckles --mondo $W/ch5.json --karma 19 --risposte bye,n
t "CH5 nessuna impresa, karma 75: niente"
$I A010_Chuckles --mondo base --risposte bye,n
} > $D/interp/percorsi.txt 2>&1
for L in A089_Marney A085_Marta A083_Gideon A086_Yorl A082_Trenton A084_Stivius A002_Dupre A003_Shamino A004_Iolo A010_Chuckles; do
  $I $L > $D/interp/$L.txt 2>&1
done
echo fatto
