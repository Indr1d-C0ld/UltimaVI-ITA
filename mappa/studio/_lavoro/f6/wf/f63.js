export const meta = {
  name: 'f63-skara-compagni-karma',
  description: 'F6.3: il mondo si accorge di te, lotti R2 (Skara Brae dopo Quenton) e R3 (i compagni, il karma basso); piu un difetto del cronista; collaudo in ScummVM, correzioni, chiusura con la build finale',
  phases: [
    { title: 'Lavoro', detail: 'dialoghi R2 e R3, sito, cronista' },
    { title: 'Collaudo', detail: 'ScummVM, sito, cronista' },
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
const SCR = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f63'

const REGOLE = `
REGOLE (vincolanti):
- Progetto: ${ROOT} (Ultima VI in italiano, mod per la nostra ScummVM ${SVM}). Progetto della fase: ${PRJ} (decisioni D1-D53 prese: TUTTE le consigliate, la (a)). Fatte e pubblicate: F6.0, F6.0b, F6.1, F6.2 (stato in ${PRJ} §5.0; la F6.1 ha toccato A011, A013, A014, A015, A026, A076; la F6.2 il lotto R1 delle reazioni in A005, A006, A007, A015, A025, A033, A039, A044, A059, A060, A066, A089, A094, B025, con le varianti dopo la reazione; elenco in ${PROVE}/f62/dialoghi/elenco.json, strumenti in ${PROVE}/f62/dialoghi/ e ${PROVE}/f62/sito/: reazioni_f62.py, po_f62.py, bit_f62.py, dati_f62.py; il cronista legge web/dati/reazioni.json e scrive le righe 'reazione'). Banco di prova: Interprete dei listati: tools/u6interp.py (tools/README.md), da usare su ogni listato toccato prima del gioco. Lord British e' il piu' a rischio. Banco permanente del cronista: ${PROVE}/f61/cronista/banco_cronista.py (gruppi storiche, F6.1, F6.2: rilancialo prima e dopo ogni modifica del cronista o dei dati; aggiungi le prove nuove della F6.3). Ordine per rigenerare i dati del sito: dati_f61.py --scrivi, dati_f62.py --scrivi, mappa/strumenti/genera_album.py, poi il banco (mappa/LEGGIMI.md).
- Ricerca e bozze delle reazioni: ${LAV}/reazioni.md e ${PROVE}/reazioni/ (listati/ in bozza). ATTENZIONE: quelle bozze precedono F5.7, F6.1 e F6.2 (Marney A089 e' gia' stato toccato dalla F6.2): le reazioni vanno innestate sui listati di OGGI (mod/converse se c'e', altrimenti src/converse), con le correzioni della revisione (${PRJ} §3.3, §8.1, D12-D19) e lo schema della F6.2 (${PRJ} §3.3 «che cosa e' cambiato davvero», tools/README.md voce F6.2: bit «gia' detto», varianti coerenti dietro il bit quando un'altra risposta dello stesso PNG contraddirebbe la reazione).
- Strumenti: ${ROOT}/tools/README.md. Per provare: «python3 tools/u6it.py build --out <cartella in scratch>»; SOLO l'agente DIALOGHI (e poi chi corregge i dialoghi), alla fine, rifa' la build vera in build/ul6 (conserva SAVEGAME e CONFIG.U6). Testi nuovi in inglese nei listati, tradotti al «voi» in traduzione/dialoghi.po (glossario traduzione/glossario.md; tools/qa.py traduzione/dialoghi.po; parole chiave nuove di al piu' 4 lettere). Chi accende un bit nuovo rilancia mappa/strumenti/genera_album.py (vedi tools/README.md).
- Cita le fonti con percorso:riga verificate. Nessuna reazione deve rivelare spoiler a chi non ha ancora fatto l'impresa.
- Prove nel gioco: Xvfb tuo sul display indicato, copie in ${SCR}/<tua cartella> (ScummVM: copia del binario ${SVM}/scummvm, config/savepath/XDG in scratch, --extrapath ${SVM}/dati). Mai ~/.local/share/scummvm in scrittura, mai ~/.config/scummvm, mai build/ul6/SAVEGAME, mai /data/html/u6mappa ne' pubblica.sh; il cronista solo con --sito <copia>. Processi solo tuoi, chiusi alla fine (kill per PID, mai pkill -f). /tmp e' un tmpfs che si svuota a ogni riavvio: strumenti e prove che devono restare vanno in ${PROVE}/f63/<tua cartella>; in scratch solo copie usa e getta, da cancellare. Niente commit.
- Scrivi SOLO i file assegnati; per gli altri riporta cosa andrebbe cambiato. Italiano chiaro. Resoconto: fatto, prove con esiti reali, aperti.
`

const IMPL = { type: 'object', properties: { resoconto: { type: 'string' }, file_modificati: { type: 'array', items: { type: 'string' } }, prove_superate: { type: 'boolean' }, aperti: { type: 'array', items: { type: 'string' } } }, required: ['resoconto', 'file_modificati', 'prove_superate', 'aperti'] }
const REV = { type: 'object', properties: { difetti: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, gravita: { type: 'string', enum: ['alta', 'media', 'bassa'] }, titolo: { type: 'string' }, scenario: { type: 'string' }, prova: { type: 'string' }, riprodotto: { type: 'boolean' }, correzione: { type: 'string' } }, required: ['file', 'gravita', 'titolo', 'scenario', 'prova', 'riprodotto', 'correzione'] } }, note: { type: 'string' } }, required: ['difetti', 'note'] }

const LAVORI = [
  { k: 'dialoghi', d: ':71', p: `LAVORO «DIALOGHI DEI LOTTI R2 E R3» (F6.3; ${PRJ} §3.3 e roadmap F6.3; D12-D19 tutte (a); D14 (a) bit del karma che si rispegne a 50 e a 30). Lotto R2: Skara Brae dopo Quenton (A082-A086, A089 Marney gia' toccato dalla F6.2: innesta sul mod di oggi). Lotto R3: i compagni (A002 Dupre, A003 Shamino, A004 Iolo, A010 Chuckles: parlano solo se interrogati, battute che reggono anche se il compagno era presente, §8.1) e il karma basso; Commento in testa a ogni listato, bit di §2.3 riverificati (bit_f62.py), condizioni esatte e senza spoiler, varianti coerenti dove servono. Traduzioni al «voi» (po_f62.py come metodo), qa.py, build --out (struttura e limite), roundtrip.py, u6interp.py su ogni listato; prove nel gioco in ScummVM con salvataggi del banco (Quenton e Michael, karma 15/30/50, compagni). Aggiorna ${PROVE}/f62/dialoghi/elenco.json (o scrivi ${PROVE}/f63/dialoghi/elenco.json con lo stesso formato e tutte le reazioni R1+R2+R3) per l'agente SITO. Alla fine rifai la build vera. File tuoi: i listati di mod/converse dei lotti R2 e R3, traduzione/dialoghi.po (solo le voci della F6.3), build/ul6 tramite la build, ${PROVE}/f63/dialoghi/.` },
  { k: 'sito', d: ':72', p: `LAVORO «SITO DELLE REAZIONI R2 E R3» (F6.3; ${PRJ} §3.3 parte sito, D19 a). Estendi il generatore ${PROVE}/f62/sito/dati_f62.py (o un dati_f63.py accanto, che i due si possano rilanciare in qualunque ordine) alle reazioni dei lotti R2 e R3, leggendo i listati veri di mod/converse e l'elenco che l'agente DIALOGHI scrive in ${PROVE}/f63/dialoghi/elenco.json (o aggiorna in f62): reazioni.json, il traguardo «Skara Brae ricorda Quenton» (che entra ora), «Le malelingue» e «Un gargoyle a corte» con i bit dei compagni (R24, R27-R30 se ci sono), il conteggio delle voci; decidi l'argomento di R24 («del vostro compagno gargoyle» al «voi» mentre i testi del sito sono al «tu»: uniforma). Il cronista NON lo tocchi tu (legge gia' reazioni.json): se serve qualcosa nel cronista dillo nel resoconto. Diario, Personaggi «Ti ha parlato di», Annali: controlla che le reazioni nuove escano giuste (copia del sito con php -S, nessun errore in console). Aggiorna il banco del cronista con un gruppo F6.3 e rilancialo (storiche, F6.1, F6.2 verdi). Rigenera nell'ordine: dati_f61, dati_f62 (e f63), genera_album.py, banco. File tuoi: il generatore, mappa/web/dati/reazioni.json, catalogo.json, indizi.json, album.json (rigenerato), mappa/web/assets/diario.js, personaggi.js, statistiche.js, app.js se serve, il banco del cronista (solo il gruppo F6.3 e le regex che servono), ${PROVE}/f63/sito/. NON pubblicare.` },
  { k: 'cronista', d: ':74', p: `LAVORO «UN DIFETTO DEL CRONISTA». (2) Nell'indice dei salvataggi (mappa/salvataggi.py:624 e dintorni) i salvataggi fatti nei sotterranei (z da 1 a 5) non hanno il nome del luogo: dai il nome del sotterraneo come fa gia' il cronista per gli ingressi (web/dati/ingressi.json, luoghi.json; cronista.py zona/luogo). Avverti: l'agente SITO lavora in parallelo sui dati e sul banco: le tue modifiche al banco aggiungile in un gruppo tuo.` },
]

phase('Lavoro')
const lavori = await parallel(LAVORI.map(x => () => agent(`${REGOLE}

${x.p}

Display tuo: ${x.d}; cartella di scratch ${SCR}/${x.k}.`, { label: `lavoro:${x.k}`, phase: 'Lavoro', schema: IMPL })))

const res = (i) => lavori[i] ? JSON.stringify(lavori[i]).slice(0, 7000) : 'FALLITO: controlla lo stato dei file'

phase('Collaudo')
const COLLAUDI = [
  { k: 'scummvm', d: ':82', aree: [0, 1], p: `COLLAUDATORE SCUMMVM DELLA F6.3. Con una copia del binario e gli stessi salvataggi del banco: le reazioni R2 e R3 come nell'originale, con il registro delle conversazioni, il cronista su una copia del sito (diario, Personaggi, traguardi nuovi come «Skara Brae ricorda Quenton», Annali), e che nulla di prima sia rotto (F6.1, F6.2, comodita').` },
  { k: 'sito', d: ':83', aree: [1, 0], p: `VERIFICATORE DEL SITO DELLE REAZIONI R2 E R3. Su una copia del sito (php -S) e con il banco del cronista: reazioni.json e catalogo coerenti con i listati veri (bit, condizioni, battute, fonti), i traguardi nuovi o allargati, spoiler ai tre livelli, nessun errore in console, album e controlla_traguardi, il banco tutto verde (storiche, F6.1, F6.2, F6.3 e il gruppo del cronista).` },
  { k: 'cronista', d: ':84', aree: [2], p: `VERIFICATORE «CRONISTA». (2) Il cronista: i salvataggi nei sotterranei con il nome del luogo nell'indice; nessuna regressione (banco del cronista verde; identita' della partita, nuova/unisci/dividi).` },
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
  { k: 'sito', i: [1], d: ':92', tocca: f => /web\/|album|controlla_traguardi|reazioni|dati_f6/.test(f) },
  { k: 'cronista', i: [2], d: ':94', tocca: f => true },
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

CHIUSURA F6.3. PRIMA di tutto: se dopo l'ultima build vera e' cambiato qualcosa che entra nel gioco (listati, .po, narrazione, tools/u6it.py), rifai la build vera (python3 tools/u6it.py build; SAVEGAME e CONFIG.U6 conservati, confronta gli md5) e controlla qa.py, roundtrip.py, test_build.py. Poi aggiorna ${PRJ} (§5.0 stato, roadmap: F6.3 fatta o cosa manca; §3.3 con cio' che e' cambiato davvero; §2.3 bit; §2.4 misure; §4 prove, R26), ${ROOT}/traduzione/bug_originali.md (la virgoletta della zingara; i difetti del cronista), ${ROOT}/mappa/LEGGIMI.md, ${ROOT}/tools/README.md (sezione Correzioni: i dialoghi della F6.3; la regola dei segnaposti nella narrazione). Controlla che PROGETTO_F6.md resti coerente con i file veri. Resoconti:
${LAVORI.map((x, i) => `--- lavoro ${x.k}: ${lavori[i] ? (lavori[i].resoconto || '').slice(0, 1600) + ' APERTI: ' + (lavori[i].aperti || []).join(' | ').slice(0, 900) : 'FALLITO'}`).join('\n')}
${COLLAUDI.map((v, i) => `--- collaudo ${v.k}: ${collaudi[i] ? (collaudi[i].difetti || []).length + ' difetti; ' + String(collaudi[i].note).slice(0, 900) : 'FALLITO'}`).join('\n')}
${perArea.map((x, i) => `--- correzione ${x.a.k}: ${correzioni[i] ? (correzioni[i].resoconto || '').slice(0, 1500) + ' APERTI: ' + (correzioni[i].aperti || []).join(' | ').slice(0, 700) : 'FALLITA'}`).join('\n')}
File tuoi: Restituisci un resoconto per l'utente: cosa e' fatto, cosa resta, cosa va pubblicato sul sito.`, { label: 'chiusura', phase: 'Chiusura', schema: IMPL })

return { lavori, collaudi, correzioni, chiusura }
