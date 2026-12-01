#!/bin/bash
# [collaudo ScummVM F6.8, 15/10/2026: copia di f67/col-scummvm/canto.sh con scratch .../f68/col-scummvm/f67 e display :82]
# canto.sh: copia di ../m3/canto.sh per il collaudo ScummVM della F6.7 (col-scummvm: display :82, SCRATCH .../f67/col-scummvm, scenari e
# strumenti di ../m3, esiti del caso cron in cronista/ qui). Originale: il bardo canta al bivacco (comodita' canto_bardo, D29 a e D30 a; F6.7 lavoro motore 3), provato nel gioco con
# svm.sh (display :73, tutto in SCRATCH). Scenari del banco in scenari/; le strofe da scrivi_canto.py e strofe_lunghe.py;
# schermate in SCRATCH/foto (c_*.png: ritagli della pergamena dei messaggi, w_*.png: della finestra del gioco). Il
# motore e' avviato con -d1: le righe «Nuvie: ... song» del suo log dicono perche' canta o non canta. Sulla riga di
# comando i casi da fare (di serie tutti):
#   file     compagnia di 4 con Iolo (canto_quattro.json), un bivacco per caso: senza file; una strofa valida (canta, e
#            vivo.json dice canto e cantore); la stessa di nuovo (gia' cantata); dal futuro; di 24 ore e 1 minuto fa;
#            di 24 ore esatte (canta); i file che non tornano (riga di 18, un '*', «CANTO 0...», 9 righe, una riga
#            vuota, senza l'a capo in fondo, uno spazio in coda, le accentate in UTF-8, piu' di 4096 byte, una cartella);
#            8 righe coi nomi lunghi e due righe di 17 (canta, e le accentate nel font)
#   otto     compagnia di 8 (canto_otto.json): 8 pasti, poi la strofa di 8 righe coi nomi lunghi; una di 5
#   gwenno   Iolo caduto, Gwenno nella compagnia (canto_gwenno.json): canta Gwenno, cantore 66
#   senza    Iolo caduto, nessun musicista (canto_senza.json): ne' melodia ne' canto, anche col file
#   ordine   Gwenno prima di Iolo nella compagnia (canto_ordine.json, ordina.py): suona e canta Iolo
#   ordpur   lo stesso con la purista: suona Gwenno, come Nuvie, e nessun canto
#   pur      file preferenze della purista con canto_bardo=no: nessun canto, la riga di sempre
#   d51a     file preferenze tutto purista ma senza canto_bardo (come lo scriveva il motore di prima): la comodita'
#            nasce spenta, nessun canto; il file non si riscrive
#   d51b     come d51a ma con portachiavi=si: non e' la purista, la comodita' nasce accesa e il bardo canta
#   nuovo    stile nuovo (video/game_style=new) a 640x400: la strofa nella pergamena dello stile nuovo
#   menu     il menu Comodita': la decima riga «Il bardo canta le gesta:»; «Modalita' purista» e Salva la spengono
#   cron     il cronista vero su una copia del sito: la strofa nel file, il canto, la riga della Cronaca (sotto)
cd "$(dirname "$0")"
M3=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f67/m3; QUI=$PWD
S=/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68/col-scummvm/f67
F=$S/foto
SC=/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/f67/m3/scenari
mkdir -p $F
vivo() { python3 -c "
import json;v=json.load(open('$S/sito_$1/privato/vivo.json'));c=v.get('comodita',{})
print('ora',v.get('ora'),'canto',v.get('canto'),'cantore',v.get('cantore'),'canto_bardo',c.get('canto_bardo'),'purista',c.get('purista'),'compagnia',[m['n'] for m in v.get('compagnia',[])])"; }
campo_vivo() { python3 -c "import json;print(json.load(open('$S/sito_$1/privato/vivo.json')).get('$2'))"; }
rit() { for f in "$@"; do convert $F/$f.png -crop 300x190+535+395 +repage $F/c_$f.png; done; }
ritw() { for f in "$@"; do convert $F/$f.png -crop 640x400+192+184 +repage $F/w_$f.png; done; }
k() { ./svm.sh k "$@" 2>&1 | grep -v -e XGetInputFocus -e 'X Error' -e 'Major opcode' -e 'Resource id' -e 'Serial number' -e 'Current serial'; }
log_righe() { grep -a -c 'Nuvie: .*song\|Nuvie: .* sang' $S/svm_$1/log.txt 2>/dev/null || echo 0; }
log_nuove() { grep -a 'Nuvie: .*song\|Nuvie: .* sang' $S/svm_$1/log.txt 2>/dev/null | tail -n +$(( $2 + 1 )) | sed 's/^\[[^]]*\] //'; }
PURISTA="dispensa_sicura=si
portachiavi=no
reagenti_mancanti=no
reagenti_compagnia=no
parole_accentate=si
ora_lune=no
portali_combattimento=no
diario_gioco=no
mappa_mondo=no
posizione_mappa_web=si"
# un caso: NOME SCENARIO [extra.ini] [preferenze]
prepara() {
  ./svm.sh prepara $1 "$SC/$2.json" > /dev/null 2>&1 || { echo "prepara $1 fallita"; exit 1; }
  mkdir -p $S/svm_$1; rm -f $S/svm_$1/extra.ini $S/svm_$1/cfg.ini $S/svm_$1/log.txt
  [ -n "$3" ] && printf '%s\n' "$3" > $S/svm_$1/extra.ini
  [ -n "$4" ] && printf '%s\n' "$4" > $S/sito_$1/privato/telemetria/preferenze
  return 0
}
avvia() {
  ./svm.sh avvia $1 --save-slot=1 -d1 > /dev/null; sleep 9
  [ "$(campo_vivo $1 combattimento)" = 1 ] && k b sleep:1.2   # il salvataggio e' in modo combattimento: si riposa solo fuori
  return 0
}
ferma() { ./svm.sh ferma $1 > /dev/null; }
canto() { python3 $M3/scrivi_canto.py $S/sito_$1/privato "${@:2}" > /dev/null; }
minuti() { python3 -c "import json;h,m=json.load(open('$S/sito_$1/privato/vivo.json'))['ora'].split(':');print(int(h)*60+int(m))"; }
riposi() { cat $S/sito_$1/privato/telemetria/SEG-*.jsonl 2>/dev/null | grep -c '"t":"riposo","esito":"ok"'; }
# un bivacco: NOME ORE GUARDIA [AZIONI di svm.sh k, subito dopo il tasto della guardia]; aspetta che l'ora di gioco sia andata avanti di ORE ore (la
# fine del bivacco, al piu' 30 s), poi scrive le righe nuove del log del motore e lo stato. Prima, se la compagnia e'
# in modalita' solitaria (un tasto di guardia finito al gioco), il tasto 0 la rimette insieme
bivacco() {
  local N=$1 ORE=$2 G=$3
  [ "$(campo_vivo $N solitario)" = 1 ] && k 0 sleep:1.2
  local L0=$(log_righe $N) T0=$(minuti $N) R0=$(riposi $N)
  k r sleep:0.6 type:$ORE sleep:0.6 type:$G
  [ $# -gt 3 ] && k "${@:4}"
  local i
  for i in $(seq 1 60); do
    [ $(( ($(minuti $N) - T0 + 1440) % 1440 )) -ge $(( ORE * 60 )) ] && break
    sleep 0.5
  done
  sleep 2
  echo "    bivacchi riusciti: +$(( $(riposi $N) - R0 )); log: $(log_nuove $N $L0 | tr '\n' ' ')"
  echo "    $(vivo $N)"
}

# i file che non tornano: un bivacco di un'ora ciascuno, ogni volta da capo (ricaricato il salvataggio): dopo sei
# bivacchi nello stesso posto il gioco dice «Non c'e' abbastanza spazio!» (i fuochi spenti attorno all'Avatar)
caso_file_rotto() { # NUMERO DESCRIZIONE [argomenti di scrivi_canto.py | -- COMANDO]
  local N=file n=$1 d=$2; shift 2
  avvia $N
  if [ "$1" = -- ]; then shift; "$@"; else canto $N "$@"; fi
  echo "file $n, $d:"; bivacco $N 1 2
  ferma $N
}
utf8() { python3 -c "
import json
p='$S/sito_file/privato'; v=json.load(open(p+'/vivo.json')); h,m=map(int,v['ora'].split(':')); me,g,a=map(int,v['data'].split('-'))
gm=((((a*12+me-1)*28+g-1)*24+h)*60)+m-5
open(p+'/canto_bivacco.txt','wb').write(('CANTO 212 %d\nCittà della\nVirtù.\n' % gm).encode('utf-8'))"; }
lungo() { python3 -c "
import json
p='$S/sito_file/privato'; v=json.load(open(p+'/vivo.json')); h,m=map(int,v['ora'].split(':')); me,g,a=map(int,v['data'].split('-'))
gm=((((a*12+me-1)*28+g-1)*24+h)*60)+m-5
open(p+'/canto_bivacco.txt','wb').write(('CANTO 213 %d\nEcco Britain!\n' % gm).encode() + b' ' * 5000 + b'\n')"; }
cartella() { rm -f $S/sito_file/privato/canto_bivacco.txt; mkdir $S/sito_file/privato/canto_bivacco.txt; }

caso_file() {
  local N=file
  prepara $N canto_quattro; avvia $N
  echo "file 1, senza file:"; canto $N --via; bivacco $N 8 2 sleep:4.5 shot:file_1; rit file_1
  echo "file 2, strofa valida 201:"; canto $N 201 5; bivacco $N 8 2 sleep:4.5 shot:file_2 sleep:3 shot:file_2b; rit file_2 file_2b
  echo "file 3, la stessa strofa 201 di nuovo:"; bivacco $N 1 2
  echo "file 4, dal futuro (202, un minuto avanti):"; canto $N 202 -1; bivacco $N 1 2
  echo "file 5, di 24 ore e un minuto fa (203):"; canto $N 203 1441; bivacco $N 1 2
  echo "file 6, di 24 ore esatte (204):"; canto $N 204 1440; bivacco $N 1 2
  echo "file: ScummVM ancora vivo? $(kill -0 $(cat $S/scummvm_$N.pid) 2>/dev/null && echo si || echo NO)"
  ferma $N
  caso_file_rotto 7 'una riga di 18 (205)' 205 5 'Ecco Britain!' 'Ride ogni cuore!!!'
  caso_file_rotto 8 'un asterisco (206)' 206 5 'Ecco *Britain!' 'Ride ogni cuore.'
  caso_file_rotto 9 'testata CANTO 0207' --crudo 'CANTO 0207 {GM}\nEcco Britain!\nRide ogni cuore.\n'
  caso_file_rotto 10 '9 righe (208)' 208 5 uno due tre quattro cinque sei sette otto nove
  caso_file_rotto 11 'una riga vuota (209)' --crudo 'CANTO 209 {GM}\nEcco Britain!\n\nRide ogni cuore.\n'
  caso_file_rotto 12 'senza a capo in fondo (210)' --crudo 'CANTO 210 {GM}\nEcco Britain!\nRide ogni cuore.'
  caso_file_rotto 13 'uno spazio in coda (211)' 211 5 'Ecco Britain! ' 'Ride ogni cuore.'
  caso_file_rotto 14 'le accentate in UTF-8 (212)' -- utf8
  caso_file_rotto 15 '5000 byte (213)' -- lungo
  caso_file_rotto 16 'una cartella al posto del file' -- cartella
  rmdir $S/sito_$N/privato/canto_bivacco.txt
  caso_file_rotto 16b 'una sola riga di strofa (215), canta' 215 5 'Ecco Britain!'
  avvia $N
  echo "file 17, 8 righe coi nomi lunghi, due di 17 (214):"; python3 $M3/strofe_lunghe.py --file $S/sito_$N/privato 214 5 3 > /dev/null
  cat $S/sito_$N/privato/canto_bivacco.txt | iconv -f latin1 -t utf8 | sed 's/^/      /'
  bivacco $N 8 2 sleep:4.5 shot:file_17 sleep:3 shot:file_17b; rit file_17 file_17b
  ferma $N
}

caso_otto() {
  local N=otto
  prepara $N canto_otto; avvia $N
  echo "otto: $(vivo $N)"
  python3 $M3/strofe_lunghe.py --file $S/sito_$N/privato 301 5 0 > /dev/null
  echo "otto 1, 8 pasti e la strofa di 8 righe (301):"; bivacco $N 8 2 sleep:2 shot:otto_1a sleep:3 shot:otto_1b sleep:2 shot:otto_1c sleep:2 shot:otto_1d; rit otto_1a otto_1b otto_1c otto_1d
  echo "otto 2, la strofa di 5 righe (302):"; canto $N 302 5; bivacco $N 8 2 sleep:6 shot:otto_2; rit otto_2
  ferma $N
}

caso_semplice() { # NOME SCENARIO [preferenze]: un bivacco di 8 ore con la strofa di 5 righe
  local N=$1
  prepara $N $2 "" "$3"
  [ $N = ordine ] || [ $N = ordpur ] && python3 $M3/ordina.py $S/g_$N/SAVEGAME 1 66 2 3 4 | sed 's/^/    /'
  avvia $N
  echo "$N: $(vivo $N)"
  local M0=$([ -f $S/sito_$N/privato/telemetria/preferenze ] && md5sum < $S/sito_$N/privato/telemetria/preferenze)
  canto $N 401 5; bivacco $N 8 2 sleep:1 shot:${N}_0a sleep:0.7 shot:${N}_0b sleep:2.8 shot:${N}_1; rit ${N}_0a ${N}_0b ${N}_1
  [ -n "$3" ] && echo "    file preferenze $([ "$M0" = "$(md5sum < $S/sito_$N/privato/telemetria/preferenze)" ] && echo invariato || echo RISCRITTO)"
  ferma $N
}

caso_nuovo() {
  local N=nuovo; echo "nuovo, stile nuovo a 640x400, la strofa di 5 righe (501):"
  prepara $N canto_quattro "video/screen_width=640
video/screen_height=400
video/game_width=640
video/game_height=400
video/game_style=new"; avvia $N
  canto $N 501 5; bivacco $N 8 2 sleep:4.5 shot:nuovo_1; ritw nuovo_1
  ferma $N
}

caso_menu() {
  local N=menu
  prepara $N canto_quattro; avvia $N
  k Escape sleep:1 click:318,277 sleep:1 shot:menu_comodita click:205,355 sleep:0.6 shot:menu_purista click:405,397 sleep:1.5 shot:menu_dopo Escape sleep:1
  echo "menu: dopo «Modalita' purista» e «Salva»: $(vivo $N); preferenze: $(grep -v '^#' $S/sito_$N/privato/telemetria/preferenze | tr '\n' ' ')"
  canto $N 601 5; bivacco $N 8 2
  ferma $N; ritw menu_comodita menu_purista
}

# il cronista vero (svm.sh cron: mappa/cronista.py --sito SCRATCH/sito_cron) con la compagnia di 4: il primo bivacco
# (che cura) non ha niente da cantare e da' il traguardo «Sotto le stelle»; il cronista ne fa la strofa 1 nel file; al
# secondo bivacco Iolo la canta, vivo.json dice canto 1 e cantore 4, il cronista scrive la riga 'canto' della Cronaca e
# toglie il file; il terzo bivacco (che cura di nuovo, il contatore del riposo riparte) non canta e non scrive altro
caso_cron() {
  local N=cron
  prepara $N canto_quattro
  ./svm.sh cron $N > /dev/null; sleep 2; avvia $N
  echo "cron 1, il primo bivacco:"; bivacco $N 8 2; sleep 3
  echo "    il file: $(iconv -f latin1 -t utf8 $S/sito_$N/privato/canto_bivacco.txt 2>/dev/null | tr '\n' '|' || echo nessuno)"
  echo "cron 2, il secondo bivacco:"; bivacco $N 8 2 sleep:4.5 shot:cron_2; rit cron_2; sleep 3
  echo "    il file: $(ls $S/sito_$N/privato/canto_bivacco.txt 2>/dev/null || echo tolto)"
  echo "cron 3, il terzo bivacco:"; bivacco $N 8 2; sleep 3
  echo "    riposo $(campo_vivo $N riposo); il file: $(ls $S/sito_$N/privato/canto_bivacco.txt 2>/dev/null || echo nessuno)"
  ferma $N; ./svm.sh cronstop $N > /dev/null
  mkdir -p $QUI/cronista
  python3 $M3/cronaca.py $S/sito_$N > $QUI/cronista/cronaca.txt
  cp $S/sito_$N/privato/diario_gioco.txt $QUI/cronista/diario_gioco.txt
  grep -a 'Nuvie: .*song\|Nuvie: .* sang' $S/svm_$N/log.txt | sed 's/^\[[^]]*\] //' > $QUI/cronista/log_motore.txt
  echo "    la Cronaca:"; sed "s/^/      /" $QUI/cronista/cronaca.txt
}

for c in ${*:-file otto gwenno senza ordine ordpur pur d51a d51b nuovo menu cron}; do
  case $c in
    file) caso_file ;;
    otto) caso_otto ;;
    gwenno) caso_semplice gwenno canto_gwenno ;;
    senza) caso_semplice senza canto_senza ;;
    ordine) caso_semplice ordine canto_ordine ;;
    ordpur) caso_semplice ordpur canto_ordine "$PURISTA
canto_bardo=no" ;;
    pur) caso_semplice pur canto_quattro "$PURISTA
canto_bardo=no" ;;
    d51a) caso_semplice d51a canto_quattro "$PURISTA" ;;
    d51b) caso_semplice d51b canto_quattro "$(echo "$PURISTA" | sed 's/portachiavi=no/portachiavi=si/')" ;;
    nuovo) caso_nuovo ;;
    menu) caso_menu ;;
    cron) caso_cron ;;
    *) echo "caso sconosciuto: $c"; exit 1 ;;
  esac
done
