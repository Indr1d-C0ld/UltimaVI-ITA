#!/bin/sh
# F6.6, correzione del generatore dopo il collaudo: le prove con l'interprete (tools/u6interp.py, regole della nostra
# ScummVM) dei difetti del listino. Scrive su stdout; l'esito del 14/10/2026 e' in prove_interprete.log.
#   sh prove_interprete.sh > prove_interprete.log 2>&1
cd /data/claude/ultima6 || exit 1
T=$(mktemp -d)
I="timeout 120 python3 tools/u6interp.py"
riga() { echo; echo "== $*"; }

riga "1. Tiberius, cura: chi si cura ha meno del prezzo (29), karma 81, risposta si'"
$I A026_Tiberius --mondo base --karma 81 --lavoro 144 --oro 1:29,2:0 --feriti 1 --risposte heal,y | grep -E "HEAL|perde|without payment"
riga "1. Tiberius, cura: lo stesso rispondendo no, Dupre con 5000"
$I A026_Tiberius --mondo base --karma 81 --lavoro 144 --oro 1:29,2:5000 --feriti 1 --risposte heal,n | grep -E "HEAL|perde|without payment"
riga "1. Tiberius, cura: si cura Dupre con 12, l'Avatar ne ha 5000"
$I A026_Tiberius --mondo base --karma 81 --lavoro 144 --oro 1:5000,2:12 --feriti 2 --risposte heal,y | grep -E "HEAL|perde|without payment"
riga "1. Tiberius, cura: col prezzo giusto (30) si paga"
$I A026_Tiberius --mondo base --karma 81 --lavoro 144 --oro 1:30,2:0 --feriti 1 --risposte heal,y | grep -E "HEAL|perde|without payment"
riga "1. Tiberius, cura: 29 monete ma karma 39"
$I A026_Tiberius --mondo base --karma 39 --lavoro 144 --oro 1:29,2:0 --feriti 1 --risposte heal,y | grep -E "HEAL|perde|without payment|sorry"
riga "1. Tiberius, veleno: 9 monete (gratis) e 10 (si paga)"
$I A026_Tiberius --mondo base --karma 81 --lavoro 144 --oro 1:9,2:5000 --avvelenati 1 --feriti nessuno --risposte cure,y | grep -E "CURE|perde|without payment"
$I A026_Tiberius --mondo base --karma 81 --lavoro 144 --oro 1:10,2:5000 --avvelenati 1 --feriti nessuno --risposte cure,y | grep -E "CURE|perde|without payment"

riga "2. Dr Cat: «chal» senza nessun bit (il libro mai venduto) porta al gioco delle perle"
$I B011_Dr__Cat --lavoro 144 --oro 1:100 --risposte chal,y,30,2,1,1,1 | grep -E "Nim|Excellent|SETF|perde|riceve|In tutto"

riga "6. Dr Cat: bit 5, 6 e 7 accesi, posta di 100: comincia lui, ne prende 2, vince (comando del collaudo)"
$I B011_Dr__Cat --lavoro 144 --oro 1:500 --bit 110:5,110:6,110:7 --risposte chal,y,100,1,1 | grep -E "reckless|play first|take|won|perde"

riga "3. Wanda: paga, «di nuovo cosi' presto?» nella stessa conversazione, «ciao», e alla conversazione dopo paga ancora"
$I B041_Wanda --mondo base --oro 1:100,2:0 --lavoro 144 --caso min --risposte y,make,y,make,bye --salva-mondo $T/wanda.json | grep -E "perde|SETF|CLEARF|soon"
$I B041_Wanda --mondo $T/wanda.json --lavoro 144 --caso min --risposte y,make,y,bye | grep -E "perde|SETF|CLEARF|inventari"

riga "3. Andreas: lo stesso (Avatar donna)"
$I B040_Andreas --mondo base --sesso f --oro 1:100,2:0 --lavoro 144 --caso min --risposte make,y,make,bye --salva-mondo $T/andreas.json | grep -E "perde|SETF Andreas \(139\) bit 7|CLEARF"
$I B040_Andreas --mondo $T/andreas.json --lavoro 144 --caso min --risposte make,y,bye | grep -E "perde|SETF Andreas \(139\) bit 7|CLEARF|inventari"

riga "4. Fentrissa: nave da 350, Avatar 100, Dupre 100, Shamino 0, Iolo 50 (l'interprete fa come ScummVM anche con --motore dos)"
$I B022_Fentrissa --compagnia 1,2,3,4 --oro 1:100,2:100,3:0,4:50 --lavoro 137 --risposte ship,1,y | grep -E "perde|riceve|short|inventari"

riga "5. Kador: «seduto», «ciao», «no»: -5 di karma e il bit 7 resta; alla conversazione dopo la ciotola torna subito"
$I B036_Kador --mondo base --oro 1:100,2:0 --karma 81 --lavoro 144 --caso min --risposte sit,bye,n --salva-mondo $T/kador.json | grep -E "karma|bowl|In tutto"
$I B036_Kador --mondo $T/kador.json --lavoro 144 --caso min --risposte y,5 | grep -E "bowl|perde|CLEARF|In tutto"
rm -rf "$T"
