export const meta = {
  name: 'f62-reazioni-imprese',
  description: 'F6.2: il mondo si accorge di te, lotto R1 (le imprese): listati e traduzioni, Lord British in tutti i rami, il sito delle reazioni (reazioni.json, diario, album, traguardi, Annali); piu le rifiniture rimaste dalla F6.1; collaudo in ScummVM, correzioni, chiusura',
  phases: [
    { title: 'Lavoro', detail: 'dialoghi R1, sito delle reazioni, rifiniture' },
    { title: 'Collaudo', detail: 'ScummVM, sito' },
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
const SCR = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f62'

const REGOLE = `
REGOLE (vincolanti):
- Progetto: ${ROOT} (Ultima VI in italiano, mod per la nostra ScummVM ${SVM}). Progetto della fase: ${PRJ} (decisioni D1-D53 prese: TUTTE le consigliate, la (a)). Fatte: F6.0, F6.0b, F6.1 (stato in ${PRJ} §5.0; la F6.1 ha toccato A011, A013, A014, A015, A026, A076 in mod/converse e il cronista: RUNE_DAI_FLAG, posseduti). Banco di prova: Interprete dei listati: tools/u6interp.py (tools/README.md), da usare su ogni listato toccato prima del gioco. Lord British e' il piu' a rischio. Banco permanente del cronista: ${PROVE}/f61/cronista/banco_cronista.py (rilancialo prima e dopo ogni modifica del cronista; aggiungi le prove nuove della F6.2). Strumenti di prova della F6.1 riusabili in ${PROVE}/f61/ (dialoghi/dosctl.py, svm_*.sh, bit_f61.py, po_f61.py; col-*/).
- Ricerca e bozze delle reazioni: ${LAV}/reazioni.md e ${PROVE}/reazioni/ (reazioni.py, listati/ con 23 listati in bozza, reazioni.json, bit.py, censimento.py). ATTENZIONE: quelle bozze sono state scritte su versioni dei listati PRECEDENTI alla F5.7 e alla F6.1 (Anya, Cullen e altri sono cambiati in mod/converse): le reazioni vanno innestate sui listati di OGGI (mod/converse se c'e', altrimenti src/converse), con le correzioni della revisione (${PRJ} §3.3, §8.1 «Fedelta' e italiano», D12-D19).
- Strumenti: ${ROOT}/tools/README.md. Per provare: «python3 tools/u6it.py build --out <cartella in scratch>»; SOLO l'agente DIALOGHI (e poi chi corregge i dialoghi), alla fine, rifa' la build vera in build/ul6 (conserva SAVEGAME e CONFIG.U6). Testi nuovi in inglese nei listati, tradotti al «voi» in traduzione/dialoghi.po (glossario traduzione/glossario.md; tools/qa.py traduzione/dialoghi.po; parole chiave nuove di al piu' 4 lettere). Chi accende un bit nuovo rilancia mappa/strumenti/genera_album.py (vedi tools/README.md).
- Cita le fonti con percorso:riga verificate. Nessuna reazione deve rivelare spoiler a chi non ha ancora fatto l'impresa.
- Prove nel gioco: Xvfb tuo sul display indicato, copie in ${SCR}/<tua cartella> (ScummVM: copia del binario ${SVM}/scummvm, config/savepath/XDG in scratch, --extrapath ${SVM}/dati). Mai ~/.local/share/scummvm in scrittura, mai ~/.config/scummvm, mai build/ul6/SAVEGAME, mai /data/html/u6mappa ne' pubblica.sh; il cronista solo con --sito <copia>. Processi solo tuoi, chiusi alla fine (kill per PID, mai pkill -f). /tmp e' un tmpfs che si svuota a ogni riavvio: strumenti e prove che devono restare vanno in ${PROVE}/f62/<tua cartella>; in scratch solo copie usa e getta, da cancellare. Niente commit.
- Scrivi SOLO i file assegnati; per gli altri riporta cosa andrebbe cambiato. Italiano chiaro. Resoconto: fatto, prove con esiti reali, aperti.
`

const IMPL = { type: 'object', properties: { resoconto: { type: 'string' }, file_modificati: { type: 'array', items: { type: 'string' } }, prove_superate: { type: 'boolean' }, aperti: { type: 'array', items: { type: 'string' } } }, required: ['resoconto', 'file_modificati', 'prove_superate', 'aperti'] }
const REV = { type: 'object', properties: { difetti: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, gravita: { type: 'string', enum: ['alta', 'media', 'bassa'] }, titolo: { type: 'string' }, scenario: { type: 'string' }, prova: { type: 'string' }, riprodotto: { type: 'boolean' }, correzione: { type: 'string' } }, required: ['file', 'gravita', 'titolo', 'scenario', 'prova', 'riprodotto', 'correzione'] } }, note: { type: 'string' } }, required: ['difetti', 'note'] }

const LAVORI = [
  { k: 'dialoghi', d: ':71', p: `LAVORO «DIALOGHI DEL LOTTO R1» (F6.2; ${PRJ} §3.3 e roadmap F6.2; D12 (a) 30 reazioni piu' 3 facoltative in tutto, di cui qui il lotto R1 delle imprese; D13 (a) un bit «gia' detto» per reazione; D15 (a) Lord British con tre reazioni, circa 8420 byte, collaudato in tutti i rami; D16 (a) contano anche le rune in custodia; D17 (a) reazione prima del saluto se il saluto finisce con una domanda; D18 (a) Aganar con la morte di Beyvin). I listati del lotto R1: A005, A006, A007, A015, A025, A033, A039, A044, A059, A066, A089, A094, e A060 e B025 se facoltative (leggi in ${PRJ} quali sono dentro e con quali battute corrette, §8.1). Innesta ogni reazione sul listato di OGGI (mod/converse se esiste: per esempio A015 Anya della F6.1 e A025 Cullen della F5.7; altrimenti copia da src/converse), con il commento in testa, i bit di §2.3 verificati di nuovo (tutti i listati, catalogo, traguardi, Lua; bit_f61.py o reazioni/bit.py), le condizioni esatte (FLAG, KARMA, OBJINPARTY, la lingua gargoyle che nell'originale e' a 0x1c4f), senza spoiler. R01 (Lord British e le rune) usa le rune possedute o in custodia (bit 4 di Whitsaber, bit 2 di Ariana della F6.1): e con R01 l'indizio di otto_rune guadagna «Lord British vorra' vederle» (dillo all'agente SITO tramite il resoconto). Traduzioni al «voi» in dialoghi.po (rifai le voci con lo stesso metodo di ${PROVE}/f61/dialoghi/po_f61.py: extract solo per dialoghi.po), qa.py senza errori nuovi, build --out, roundtrip.py, u6interp.py su ogni listato (ogni reazione scatta una volta sola, le condizioni giuste, nessun ramo rotto). Poi prova nel gioco i casi principali in ScummVM con salvataggi del banco (generane di nuovi: rune in custodia, Beh Lem in compagnia per R05, Quenton/Michael, ecc.). Alla fine rifai la build vera. Scrivi in ${PROVE}/f62/dialoghi/elenco.json l'elenco definitivo delle reazioni (id, PNG, listato, condizione, bit «gia' detto», battuta inglese e italiana, fonte) per l'agente SITO e per i collaudi. File tuoi: i listati di mod/converse del lotto R1, traduzione/dialoghi.po (solo le voci della F6.2), build/ul6 tramite la build, ${PROVE}/f62/dialoghi/.` },
  { k: 'sito', d: ':72', p: `LAVORO «IL SITO DELLE REAZIONI» (F6.2; ${PRJ} §3.3 parte sito e D19 (a): reazioni.json con «di chi e' lo stato» (campo stato_di come nei passi della F6.1), righe di diario e il tipo «reazione» nel Diario, album corretto, «Ti ha parlato di» nella scheda dei Personaggi, quattro traguardi (nel catalogo, D3 a), conteggio negli Annali/Statistiche). L'elenco delle reazioni lo scrive l'agente DIALOGHI in ${PROVE}/f62/dialoghi/elenco.json mentre tu lavori: parti dal disegno di ${PRJ} §3.3 e da ${PROVE}/reazioni/reazioni.json, costruisci tutto in modo che i dati vengano da un generatore rilanciabile (sul modello di ${PROVE}/f61/cronista/dati_f61.py: legge i listati veri e controlla le fonti) e, quando elenco.json c'e', allineati a quello (bit e battute veri dei listati di mod/converse). Il cronista riconosce una reazione dal suo bit «gia' detto» acceso (come i passi: stato del PNG letto da ScummVM) e scrive la riga del diario; la pagina Diario mostra il tipo «reazione»; Personaggi mostra «Ti ha parlato di»; gli Annali contano le reazioni sentite. Spoiler: una reazione non sentita non si mostra prima del suo momento (livelli di spoiler come il resto del sito). L'indizio di otto_rune con «Lord British vorra' vederle» se R01 c'e'. Aggiorna il banco ${PROVE}/f61/cronista/banco_cronista.py con le prove della F6.2 (o un banco_f62 accanto) e rilancialo: storiche e F6.1 devono restare tutte verdi. Rigenera album.json, controlla_traguardi «tutto torna». Prove nel browser su una copia del sito (php -S) senza errori in console. File tuoi: mappa/web/dati/reazioni.json (nuovo), catalogo.json, indizi.json, album.json (rigenerato), mappa/cronista.py, mappa/web/assets/diario.js, personaggi.js, statistiche.js (o i file della pagina Annali), mappa/strumenti/genera_album.py se serve, mappa/web/api.php se serve, ${PROVE}/f62/sito/ e il banco del cronista. NON pubblicare.` },
  { k: 'rifiniture', d: ':73', p: `RIFINITURE RIMASTE DALLA F6.1 (solo documenti e commenti; verifica ogni frase sul file): «il libro di Pridgarm» e' la lettera 152/121); ${LAV}/motore.md:27 (la P4 e' fatta: PROGETTO_F5.md:430); ${LAV}/missioni.md :13, :54, :140 e le appendici A e B (una nota in testa: bozze superate, valgono i listati di mod/converse e il .po della F6.1, con le correzioni del collaudo: tre battute di Ariana senza domanda finale, le righe L110 di Tiberius e Kenneth); ${PROVE}/f61/dialoghi/po_f61.py (le tre voci vecchie di Ariana: allinealo a ${PROVE}/f61/fix-dialoghi/po_fix.py o scrivi in testa quale usare); ${PROVE}/interprete/confronta.py (i numeri di riga e il flag mod non sono differenze di sostanza); ${ROOT}/mappa/strumenti/genera_album.py docstring di bit_accesi() (le coppie sui byte fissi ora sono 300, dopo la F6.1: verifica col generatore); ${ST}/traguardi_verificati.md:11 (traguardi del catalogo e missioni: conta quelli veri). File tuoi: solo quelli nominati qui.` },
]

phase('Lavoro')
const lavori = await parallel(LAVORI.map(x => () => agent(`${REGOLE}

${x.p}

Display tuo: ${x.d}; cartella di scratch ${SCR}/${x.k}.`, { label: `lavoro:${x.k}`, phase: 'Lavoro', schema: IMPL })))

const res = (i) => lavori[i] ? JSON.stringify(lavori[i]).slice(0, 7000) : 'FALLITO: controlla lo stato dei file'

phase('Collaudo')
const COLLAUDI = [
  { k: 'scummvm', d: ':82', aree: [0, 1], p: `COLLAUDATORE SCUMMVM DELLA F6.2 (P-R5, il meccanismo in ScummVM). Con una copia del binario e GLI STESSI salvataggi del banco (slot «Salvataggio Originale»): le stesse reazioni del lotto R1, una volta sola, con il registro degli eventi e delle conversazioni (CONV-*.json con la battuta della reazione e le evidenziate giuste), il cronista su una copia del sito (diario, Personaggi «Ti ha parlato di», traguardi, Annali), il diario in gioco (J) con le righe nuove; e che nulla di prima sia rotto (Matt e rune della F6.1, Shubin, comodita', registro).` },
  { k: 'sito', d: ':83', aree: [1, 0], p: `VERIFICATORE DEL SITO DELLE REAZIONI. Su una copia del sito in scratch (php -S) e con il banco del cronista: reazioni.json coerente con i listati veri di mod/converse (bit, condizioni, battute, fonti), stato_di giusto, Diario con il tipo «reazione», Personaggi «Ti ha parlato di», traguardi (catalogo) e Annali, spoiler ai tre livelli (nessuna reazione non sentita rivelata), nessun errore in console, album e controlla_traguardi, il banco del cronista tutto verde (storiche, F6.1, F6.2), e le partite gia' avviate (§5.1) non perdono nulla.` },
  { k: 'rifiniture', d: ':84', aree: [2], p: `VERIFICATORE DELLE RIFINITURE. Ogni nota e commento cambiato vero sui file e sulle prove citate; il numero di coppie dell'album verificato col generatore; traguardi_verificati.md coerente con catalogo.json.` },
]
const collaudi = await parallel(COLLAUDI.map(v => () => agent(`${REGOLE}

${v.p}
Resoconti dei lavori da collaudare:
${v.aree.map(i => `--- ${LAVORI[i].k}:\n${res(i)}`).join('\n')}

Display tuo: ${v.d}; cartella di scratch ${SCR}/col-${v.k}. NON modificare file del progetto (puoi lasciare script di prova utili in ${PROVE}/f62/col-${v.k}/). Riporta solo difetti veri e riprodotti, con la prova e la correzione proposta.`, { label: `collaudo:${v.k}`, phase: 'Collaudo', schema: REV })))

phase('Correzione')
const tutti = collaudi.flatMap((c, i) => (c && c.difetti ? c.difetti.map(d => ({ ...d, da: COLLAUDI[i].k })) : []))
const AREE = [
  { k: 'dialoghi', i: [0], d: ':91', tocca: f => /mod\/converse|dialoghi\.po|build\/ul6|\.u6s/.test(f) },
  { k: 'sito', i: [1], d: ':92', tocca: f => /web\/|cronista|album|controlla_traguardi|reazioni/.test(f) },
  { k: 'rifiniture', i: [2], d: ':93', tocca: f => true },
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

CHIUSURA F6.2. Aggiorna ${PRJ} (§5.0 stato, roadmap: F6.2 fatta o cosa manca; §3.3 con cio' che e' cambiato davvero; §2.3 bit; §2.4 misure dei dialoghi, Lord British; §4 prove), ${ROOT}/traduzione/bug_originali.md se serve, ${ROOT}/mappa/LEGGIMI.md (le reazioni nel sito e nel cronista; il generatore dei dati), ${ROOT}/tools/README.md (sezione Correzioni: i dialoghi della F6.2). Controlla che PROGETTO_F6.md resti coerente con i file veri. Resoconti:
${LAVORI.map((x, i) => `--- lavoro ${x.k}: ${lavori[i] ? (lavori[i].resoconto || '').slice(0, 1600) + ' APERTI: ' + (lavori[i].aperti || []).join(' | ').slice(0, 900) : 'FALLITO'}`).join('\n')}
${COLLAUDI.map((v, i) => `--- collaudo ${v.k}: ${collaudi[i] ? (collaudi[i].difetti || []).length + ' difetti; ' + String(collaudi[i].note).slice(0, 900) : 'FALLITO'}`).join('\n')}
${perArea.map((x, i) => `--- correzione ${x.a.k}: ${correzioni[i] ? (correzioni[i].resoconto || '').slice(0, 1500) + ' APERTI: ' + (correzioni[i].aperti || []).join(' | ').slice(0, 700) : 'FALLITA'}`).join('\n')}
File tuoi: ${PRJ}, ${ROOT}/traduzione/bug_originali.md, ${ROOT}/mappa/LEGGIMI.md, ${ROOT}/tools/README.md. Restituisci un resoconto per l'utente: cosa e' fatto, cosa resta, cosa va pubblicato sul sito.`, { label: 'chiusura', phase: 'Chiusura', schema: IMPL })

return { lavori, collaudi, correzioni, chiusura }
