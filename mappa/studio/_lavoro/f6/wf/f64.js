export const meta = {
  name: 'f64-fili-gesto',
  description: 'F6.4: le sei piccole missioni nuove dai fili sciolti (Lazeena e Artegal, il Fabbricante gargoyle, i fiori di Manrel, Sylaina, il demone del deserto, le due sorelle), l obolo a Heftimus, i rami di Boskin e Lenora; catalogo, indizi e traguardi; documenti rimasti; collaudo in ScummVM, correzioni, chiusura con la build finale',
  phases: [
    { title: 'Lavoro', detail: 'due agenti dei dialoghi, sito, documenti' },
    { title: 'Collaudo', detail: 'ScummVM, sito, documenti' },
    { title: 'Correzione', detail: 'solo dove ci sono difetti veri' },
    { title: 'Chiusura', detail: 'progetto e documenti allineati' },
  ],
}

const ROOT = '/data/claude/ultima6'
const ST = `${ROOT}/mappa/studio`
const PRJ = `${ST}/PROGETTO_F6.md`
const LAV = `${ST}/_lavoro/f6`
const PROVE = `${LAV}/prove`
const SVM = `${ROOT}/scummvm-it`
const N = `${SVM}/engines/ultima/nuvie`
const SCR = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f64'

const REGOLE = `
REGOLE (vincolanti):
- Progetto: ${ROOT} (Ultima VI in italiano, mod per la nostra ScummVM ${SVM}). Progetto della fase: ${PRJ} (decisioni D1-D53 prese: TUTTE le consigliate, la (a)). Fatte e pubblicate: F6.0, F6.0b, F6.1, F6.2, F6.3 (la F6.3: lotti R2 e R3 delle reazioni in A002, A003, A004, A010, A082-A086, A089, elenco in ${PROVE}/f63/dialoghi/elenco.json, la regola dei segnaposti della narrazione nel builder, i sotterranei nell'indice; stato in ${PRJ} §5.0; la F6.1 ha toccato A011, A013, A014, A015, A026, A076; la F6.2 il lotto R1 delle reazioni in A005, A006, A007, A015, A025, A033, A039, A044, A059, A060, A066, A089, A094, B025, con le varianti dopo la reazione; elenco in ${PROVE}/f62/dialoghi/elenco.json, strumenti in ${PROVE}/f62/dialoghi/ e ${PROVE}/f62/sito/: reazioni_f62.py, po_f62.py, bit_f62.py, dati_f62.py; il cronista legge web/dati/reazioni.json e scrive le righe 'reazione'). Banco di prova: Interprete dei listati: tools/u6interp.py (tools/README.md), da usare su ogni listato toccato prima del gioco. Lord British e' il piu' a rischio. Banco permanente del cronista: ${PROVE}/f61/cronista/banco_cronista.py (gruppi storiche, F6.1, F6.2: rilancialo prima e dopo ogni modifica del cronista o dei dati; aggiungi le prove nuove della F6.3). Ordine per rigenerare i dati del sito: dati_f61.py --scrivi, dati_f62.py --scrivi, mappa/strumenti/genera_album.py, poi il banco (mappa/LEGGIMI.md).
- Ricerca e bozze dei fili: ${LAV}/fili.md (schede 75-239, bozze in ${PROVE}/fili/) e ${LAV}/motore.md (l'obolo, 409-459). ATTENZIONE: le bozze precedono la revisione e le fasi F5.7-F6.3: si innesta sui listati di OGGI (mod/converse se c'e': Penumbra A041 della F5.7, Lenora A059 e Boskin A060 della F6.2; altrimenti src/converse), con le correzioni di ${PRJ} §3.4, §3.5 e §8, e le decisioni D20-D28 tutte (a): i sei fili; de Hugh e Koranada; i fiori di Manrel senza domanda e senza penalita' se ci sono fiori nella compagnia, +2 solo con la Runa dell'Onesta'; 21 punti di karma una volta in tutto, unica penalita' -2 a ogni bugia a Karina; Sylaina: karma per la verita', il dono d'oro senza karma; le sette minori lasciate; il fuoco fatuo com'e'; nel sito missioni, indizi e «Fili ricuciti»; l'obolo a Heftimus +2 una volta, senza la mappa in regalo. In piu' la decisione dell'utente del 9/10 (${PRJ} §7): i rami di Boskin («andare», «bugia») e di Lenora («liberare») che parlano della runa come ancora nascosta dopo R14 e R13 si correggono con varianti dietro il bit «gia' detto», come le altre (tools/README.md voce F6.2). Modifica di dialoghi.po in comune fra DUE agenti: SOLO con uno script tuo sul modello di ${PROVE}/f62/dialoghi/po_f62.py (extract solo per dialoghi.po, che conserva le traduzioni esistenti e aggiunge le tue) lanciato SEMPRE sotto «flock ${ROOT}/traduzione/.dialoghi.lock python3 tuo_script.py»; scrivi i listati per intero e corretti prima di lanciare una build (l'altro agente fa build --out su tutti i listati: se la build fallisce per un listato dell'altro, aspetta qualche minuto e riprova).
- Strumenti: ${ROOT}/tools/README.md. Per provare: «python3 tools/u6it.py build --out <cartella in scratch>»; la build vera in build/ul6 (conserva SAVEGAME e CONFIG.U6) la rifanno SOLO chi corregge i dialoghi, alla fine della correzione, e chi chiude: i due agenti dei dialoghi lavorano in parallelo e NON la toccano. Testi nuovi in inglese nei listati, tradotti al «voi» in traduzione/dialoghi.po (glossario traduzione/glossario.md; tools/qa.py traduzione/dialoghi.po; parole chiave nuove di al piu' 4 lettere). Chi accende un bit nuovo rilancia mappa/strumenti/genera_album.py (vedi tools/README.md).
- Cita le fonti con percorso:riga verificate. Nessuna reazione deve rivelare spoiler a chi non ha ancora fatto l'impresa.
- Prove nel gioco: Xvfb tuo sul display indicato, copie in ${SCR}/<tua cartella> (ScummVM: copia del binario ${SVM}/scummvm, config/savepath/XDG in scratch, --extrapath ${SVM}/dati). Mai ~/.local/share/scummvm in scrittura, mai ~/.config/scummvm, mai build/ul6/SAVEGAME, mai /data/html/u6mappa ne' pubblica.sh; il cronista solo con --sito <copia>. Processi solo tuoi, chiusi alla fine (kill per PID, mai pkill -f). /tmp e' un tmpfs che si svuota a ogni riavvio: strumenti e prove che devono restare vanno in ${PROVE}/f64/<tua cartella>; in scratch solo copie usa e getta, da cancellare. Niente commit.
- Scrivi SOLO i file assegnati; per gli altri riporta cosa andrebbe cambiato. Italiano chiaro. Resoconto: fatto, prove con esiti reali, aperti.
`

const IMPL = { type: 'object', properties: { resoconto: { type: 'string' }, file_modificati: { type: 'array', items: { type: 'string' } }, prove_superate: { type: 'boolean' }, aperti: { type: 'array', items: { type: 'string' } } }, required: ['resoconto', 'file_modificati', 'prove_superate', 'aperti'] }
const REV = { type: 'object', properties: { difetti: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, gravita: { type: 'string', enum: ['alta', 'media', 'bassa'] }, titolo: { type: 'string' }, scenario: { type: 'string' }, prova: { type: 'string' }, riprodotto: { type: 'boolean' }, correzione: { type: 'string' } }, required: ['file', 'gravita', 'titolo', 'scenario', 'prova', 'riprodotto', 'correzione'] } }, note: { type: 'string' } }, required: ['difetti', 'note'] }

const LAVORI = [
  { k: 'dialoghi-a', d: ':71', p: `LAVORO «DIALOGHI, PRIMA META'» (F6.4; ${PRJ} §3.4, §3.5; ${LAV}/fili.md e motore.md). Tre lavori: (1) LA COLOMBA DI COVE: Lazeena (A019) e Artegal (B024; il bit 0 per il nome, niente febbre: e' Gilron il febbricitante), Sasha (B027) facoltativa che indica il letto; strofa di sollievo di Lazeena che rima; +5 una volta; la prova P-F1 dice che nell'originale Artegal parla. (2) TROPPO TARDI? il Fabbricante gargoyle (B073) e le tre righe facoltative degli altri gargoyle (B074, B075, B076): dopo le tre statue l'Avatar gli porta cio' che hanno insegnato; +5 una volta; l'Armaiolo e' il listato piu' lungo (circa 5100 byte). (3) L'OBOLO a Heftimus (A047, bit 1): la prima volta che si danno almeno 10 monete, una battuta nuova e +2 di karma; poi un gesto senza karma; niente notizia della mappa in regalo. Commento in testa a ogni listato, bit riverificati (bit_f63.py come modello), parole chiave nuove al piu' 4 lettere, oggetti dal portatore, oro dall'Avatar, nessuno spoiler. Traduzioni con il tuo po_f64a.py sotto flock. qa.py, build --out, roundtrip.py, u6interp.py su ogni listato; prove nel gioco in ScummVM con salvataggi del banco (generane: statue fatte, Lazeena e Artegal, Heftimus con oro). Scrivi ${PROVE}/f64/dialoghi-a/elenco.json (per ogni filo: listati, bit, karma, chiavi, battute EN/IT, condizioni, fonti) per l'agente SITO. NON rifare la build vera (la fa chi chiude). File tuoi: mod/converse A019, B024, B027, B073, B074, B075, B076, A047; le loro voci di traduzione/dialoghi.po (sotto flock); ${PROVE}/f64/dialoghi-a/.` },
  { k: 'dialoghi-b', d: ':72', p: `LAVORO «DIALOGHI, SECONDA META'» (F6.4; ${PRJ} §3.4; ${LAV}/fili.md). (1) I FIORI PER BEYVIN: Manrel (A040), D22 (a): con dei fiori (oggetto 139, qualunque) nella compagnia nessuna domanda e nessuna penalita'; senza fiori, +2 solo con la Runa dell'Onesta' come prova, altrimenti «lo spero» senza karma; non nominare la runa negli indizi (lo fa il sito). (2) LA CARTA DI NATHANIEL: Sylaina (B048), tesoro riconosciuto come nel catalogo (tavola d'argento 389, mantello 81 o bit 4 di Homer), +5 per la verita', dono d'oro pagato dall'Avatar senza karma; il corteggiatore Sionnach. (3) IL DEMONE DEL DESERTO: de Hugh (B058) con la condizione del solo bit 0 di Sin'Vraal (B042), +2, e Koranada (B060) che lo nota. (4) LE DUE SORELLE: Karina (B035) e Penumbra (A041 della F5.7: innesta sul mod di oggi), +2 per la verita', -2 a ogni bugia (il bit 0 di Penumbra come prova). (5) I RAMI DI BOSKIN (A060: «andare», «bugia») E DI LENORA (A059: «liberare») dopo R14 e R13: varianti dietro il bit «gia' detto», nessun karma tolto per una runa che l'Avatar ha gia'. Commento in testa a ogni listato, bit riverificati, chiavi al piu' 4 lettere, oggetti dal portatore, oro dall'Avatar. Traduzioni con il tuo po_f64b.py sotto flock. qa.py, build --out, roundtrip.py, u6interp.py; prove nel gioco in ScummVM con salvataggi del banco (fiori e runa, tesoro, Sin'Vraal conosciuto, Penumbra incontrata o no, R13/R14 sentite). Scrivi ${PROVE}/f64/dialoghi-b/elenco.json per l'agente SITO. NON rifare la build vera. File tuoi: mod/converse A040, B048, B058, B060, B035, A041, A059, A060; le loro voci di traduzione/dialoghi.po (sotto flock); ${PROVE}/f64/dialoghi-b/.` },
  { k: 'sito', d: ':73', p: `LAVORO «SITO DEI FILI E DELL'OBOLO» (F6.4; ${PRJ} §3.4 «Nel portale», §3.5 «Nel sito», D27 a, D28 a). Un generatore rilanciabile sul modello di ${PROVE}/f61/cronista/dati_f61.py (dati_f64.py in ${PROVE}/f64/sito/, che si possa rilanciare con dati_f61 e dati_f62 in qualunque ordine): le sei missioni secondarie del catalogo dall'ordine 115, due o tre passi ciascuna con condizioni sui bit veri dei listati (leggili da mod/converse e dagli elenchi che scrivono gli agenti dei dialoghi in ${PROVE}/f64/dialoghi-a/elenco.json e dialoghi-b/elenco.json; finche' non ci sono, parti dal disegno di ${LAV}/fili.md:349-352), gli indizi a tre livelli (Karina con i giorni della settimana: usa la regola delle agende del sito, U6.Agenda in web/assets/comune.js; Manrel senza nominare la runa), il traguardo «Fili ricuciti» (tutti e sei) e «Un cuore grande» (bit 1 di Heftimus, PNG 47). Cronista: non dovrebbe servire nulla di nuovo (condizioni gia' note): se serve, dillo. Rigenera nell'ordine dati_f61, dati_f62, dati_f64, genera_album.py, poi il banco del cronista con un gruppo F6.4 nuovo (storiche, F6.1, F6.2, F6.3 verdi); controlla_traguardi «tutto torna» (aggiorna i conteggi del controllore e ${ST}/traguardi_verificati.md se servono). Prova su una copia del sito (php -S) senza errori in console. File tuoi: il generatore, catalogo.json, indizi.json, album.json (rigenerato), controlla_traguardi.py e traguardi_verificati.md se i conteggi lo chiedono, il banco (solo il gruppo F6.4), ${PROVE}/f64/sito/. NON pubblicare.` },
  { k: 'documenti', d: ':74', p: `LAVORO «DOCUMENTI RIMASTI DALLA F6.3» (solo documenti e un piccolo ritocco; verifica ogni frase sul file): ${PROVE}/f62/sito/LEGGIMI.txt («Skara Brae ricorda Quenton» e' entrato con la F6.3); ${PROVE}/f63/dialoghi/LEGGIMI.txt (Stivius 4771 byte); ${ROOT}/mappa/telemetria.py:420 (migra() riconosca anche le righe «Comincia il viaggio», per coerenza: una riga, con il banco del cronista che resta verde); la riga nuova in ${ROOT}/mappa/manuale/motori.json sugli attori temporanei (nell'originale dallo slot 224, in Nuvie dal 203; senza effetti visti) e poi python3 mappa/strumenti/genera_manuale.py (cambia solo «motori»). File tuoi: solo quelli nominati qui.` },
]

phase('Lavoro')
const lavori = await parallel(LAVORI.map(x => () => agent(`${REGOLE}

${x.p}

Display tuo: ${x.d}; cartella di scratch ${SCR}/${x.k}.`, { label: `lavoro:${x.k}`, phase: 'Lavoro', schema: IMPL })))

const res = (i) => lavori[i] ? JSON.stringify(lavori[i]).slice(0, 7000) : 'FALLITO: controlla lo stato dei file'

phase('Collaudo')
const COLLAUDI = [
  { k: 'scummvm', d: ':82', aree: [0, 1], p: `COLLAUDATORE SCUMMVM DELLA F6.4. Con una copia del binario e gli stessi salvataggi del banco (slot «Salvataggio Originale»), su una build --out tua: gli stessi fili e l'obolo, con il registro degli eventi e delle conversazioni (scambi d'oro e karma giusti, una volta sola), il cronista su una copia del sito (missioni, passi, traguardi «Fili ricuciti» e «Un cuore grande»), e che nulla di prima sia rotto.` },
  { k: 'sito', d: ':83', aree: [2, 0, 1], p: `VERIFICATORE DEL SITO DEI FILI. Su una copia del sito (php -S) e con il banco del cronista: le sei missioni e i traguardi coerenti con i listati veri di mod/converse (bit, condizioni, parole chiave degli indizi che esistono davvero nel .po, «dove» e ore dalle agende; Karina con i giorni secondo U6.Agenda), spoiler ai tre livelli, nessun errore in console, album e controlla_traguardi, il banco tutto verde (storiche, F6.1, F6.2, F6.3, F6.4).` },
  { k: 'documenti', d: ':84', aree: [3], p: `VERIFICATORE DEI DOCUMENTI. Ogni nota cambiata vera sui file e sulle prove citate; telemetria.py: la modifica di migra() non rompe nulla (banco del cronista verde); motori.json e manuale.json rigenerato con i soli cambi attesi.` },
]
const collaudi = await parallel(COLLAUDI.map(v => () => agent(`${REGOLE}

${v.p}
Resoconti dei lavori da collaudare:
${v.aree.map(i => `--- ${LAVORI[i].k}:\n${res(i)}`).join('\n')}

Display tuo: ${v.d}; cartella di scratch ${SCR}/col-${v.k}. NON modificare file del progetto (puoi lasciare script di prova utili in ${PROVE}/f62/col-${v.k}/). Riporta solo difetti veri e riprodotti, con la prova e la correzione proposta.`, { label: `collaudo:${v.k}`, phase: 'Collaudo', schema: REV })))

phase('Correzione')
const tutti = collaudi.flatMap((c, i) => (c && c.difetti ? c.difetti.map(d => ({ ...d, da: COLLAUDI[i].k })) : []))
const AREE = [
  { k: 'dialoghi', i: [0, 1], d: ':91', tocca: f => /mod\/converse|dialoghi\.po|build\/ul6|\.u6s/.test(f) },
  { k: 'sito', i: [2], d: ':92', tocca: f => /web\/|album|controlla_traguardi|traguardi_verificati|dati_f6|banco/.test(f) },
  { k: 'documenti', i: [3], d: ':93', tocca: f => true },
]
const assegnati = new Set()
const perArea = AREE.map(a => {
  const ds = tutti.filter((d, j) => !assegnati.has(j) && a.tocca(d.file || '') && (assegnati.add(j), true))
  return { a, ds }
}).filter(x => x.ds.length)
const correzioni = await parallel(perArea.map(x => () => agent(`${REGOLE}

CORREZIONE «${x.a.k}». I collaudatori hanno trovato questi difetti nei file della tua area:
${JSON.stringify(x.ds).slice(0, 14000)}
Resoconti dei lavori di quest'area:
${x.a.i.map(i => `--- ${LAVORI[i].k}:\n${res(i)}`).join('\n')}

Per ogni difetto: verificalo tu; se e' vero correggilo (nei file assegnati ai lavori di quest'area) e riprova con la stessa prova del collaudatore, nel motore dove e' stato visto; se non e' vero spiega perche'. Se correggi un listato o il .po, rifai alla fine la build vera (python3 tools/u6it.py build, SAVEGAME conservato), rilancia genera_album.py se cambiano i bit, e controlla che reazioni.json e il catalogo restino coerenti (rilancia il generatore del sito e il banco del cronista). Display tuo: ${x.a.d}; cartella di scratch ${SCR}/fix-${x.a.k}.`, { label: `correzione:${x.a.k}`, phase: 'Correzione', schema: IMPL })))

phase('Chiusura')
const chiusura = await agent(`${REGOLE}

CHIUSURA F6.4. PRIMA di tutto: se dopo l'ultima build vera e' cambiato qualcosa che entra nel gioco (listati, .po, narrazione, tools/u6it.py), rifai la build vera (python3 tools/u6it.py build; SAVEGAME e CONFIG.U6 conservati, confronta gli md5) e controlla qa.py, roundtrip.py, test_build.py. Poi rigenera i dati del sito nell'ordine (dati_f61, dati_f62, dati_f64 --scrivi, genera_album.py) se i listati sono cambiati dopo l'ultima rigenerazione, rilancia il banco del cronista, e aggiorna ${PRJ} (§5.0 stato, roadmap: F6.4 fatta o cosa manca; §3.4 e §3.5 con cio' che e' cambiato davvero; §2.3 bit; §2.4 misure; §4 prove), ${ROOT}/traduzione/bug_originali.md (i fili chiusi; Boskin e Lenora), ${ROOT}/mappa/LEGGIMI.md, ${ROOT}/tools/README.md (sezione Correzioni: i dialoghi della F6.4). Controlla che PROGETTO_F6.md resti coerente con i file veri. Resoconti:
${LAVORI.map((x, i) => `--- lavoro ${x.k}: ${lavori[i] ? (lavori[i].resoconto || '').slice(0, 1600) + ' APERTI: ' + (lavori[i].aperti || []).join(' | ').slice(0, 900) : 'FALLITO'}`).join('\n')}
${COLLAUDI.map((v, i) => `--- collaudo ${v.k}: ${collaudi[i] ? (collaudi[i].difetti || []).length + ' difetti; ' + String(collaudi[i].note).slice(0, 900) : 'FALLITO'}`).join('\n')}
${perArea.map((x, i) => `--- correzione ${x.a.k}: ${correzioni[i] ? (correzioni[i].resoconto || '').slice(0, 1500) + ' APERTI: ' + (correzioni[i].aperti || []).join(' | ').slice(0, 700) : 'FALLITA'}`).join('\n')}
File tuoi: Restituisci un resoconto per l'utente: cosa e' fatto, cosa resta, cosa va pubblicato sul sito.`, { label: 'chiusura', phase: 'Chiusura', schema: IMPL })

return { lavori, collaudi, correzioni, chiusura }
