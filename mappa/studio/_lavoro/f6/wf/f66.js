export const meta = {
  name: 'f66-botteghe',
  description: 'F6.6: le botteghe (generatore sull interprete con correzioni e --controlla, libro del Manuale, strato della Mappa, sezione nei Personaggi, traguardi, P-B3); collaudo, correzioni, chiusura',
  phases: [
    { title: 'Lavoro', detail: 'generatore, pagine, traguardi' },
    { title: 'Collaudo', detail: 'listino a mano sui listati, pagine nel browser, traguardi e cronista' },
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
const SCR = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f66'

const REGOLE = `
REGOLE (vincolanti):
- Progetto: ${ROOT} (Ultima VI in italiano, mod per la nostra ScummVM ${SVM}). Progetto della fase: ${PRJ} (decisioni prese: TUTTE le consigliate, la (a), D1-D53, piu' le scelte registrate in §7). Fatte e pubblicate: F6.0-F6.5 (stato in ${PRJ} §5.0). Il tuo passo e' la F6.6, LE BOTTEGHE: ${PRJ} §3.8 e la riga F6.6 della roadmap; decisioni D35 (a: un libro «Botteghe» nel Manuale, uno strato della Mappa, una sezione «Bottega» nella scheda dei Personaggi; niente decima voce nella navigazione), D36 (a: generatore che esegue i listati, piu' correzioni a mano con la fonte, rigenerabile, con --controlla che segnala i listati cambiati), D37 (fatta: tools/u6interp.py), D38 (a: spoiler per bottega e per voce), D39 (a: i giri di denaro restano nel gioco, il sito li mostra solo con «Tutto»), D41 (a: i sette-nove traguardi proposti). Ricerca: ${LAV}/botteghe.md (formato dei dati :410-498, spoiler :504-518, traguardi :524-544, eccezioni e difetti), prototipo in ${PROVE}/botteghe/ (estrai.py, formato.py, esempio_botteghe.json) e ${PROVE}/interprete/ (rifai_misura.py). Interprete: ${ROOT}/tools/u6interp.py (tools/README.md; scorta dei PNG da ul6/SAVEGAME con la qualita'). Agende del sito: U6.Agenda in ${ROOT}/mappa/web/assets/comune.js (regola dell'originale per le partite originale; Dr Cat «secondo l'agenda»). Direzione estetica: ${ST}/COMPONENTI.md, ${ST}/estetica.md. Sito: ${ROOT}/mappa/LEGGIMI.md (generatori dei dati e banco del cronista ${PROVE}/f61/cronista/banco_cronista.py, da tenere verde).
- Il sito e' privato; le pagine si provano su una COPIA in scratch servita con php -S (mai /data/html/u6mappa, mai pubblica.sh: pubblica chi coordina). I .po contengono testo Origin: mai in un repository pubblico.
- Cita le fonti con percorso:riga verificate. Cio' che vale solo in ScummVM va detto. Prove nel gioco solo se servono (P-B3 si', in ScummVM): Xvfb tuo sul display indicato, copie in scratch; mai ~/.local/share/scummvm in scrittura, mai ~/.config/scummvm, mai build/ul6/SAVEGAME; processi solo tuoi, chiusi per PID. /tmp e' un tmpfs che si svuota a ogni riavvio: strumenti e prove che devono restare vanno in ${PROVE}/f66/<tua cartella>. Niente commit.
- Un altro lavoro (F6.7, il motore) gira IN PARALLELO: tocca scummvm-it/, tools/scummvm-it.patch, mappa/cronista.py, web/assets/diario.js, COMODITA.md, TELEMETRIA.md, motori.json, scummvm*.po. NON toccare quei file. Se serve qualcosa li', scrivilo nel resoconto.
- Scrivi SOLO i file assegnati. Italiano chiaro. Resoconto: fatto, prove con esiti reali, aperti.
`

const IMPL = { type: 'object', properties: { resoconto: { type: 'string' }, file_modificati: { type: 'array', items: { type: 'string' } }, prove_superate: { type: 'boolean' }, aperti: { type: 'array', items: { type: 'string' } } }, required: ['resoconto', 'file_modificati', 'prove_superate', 'aperti'] }
const REV = { type: 'object', properties: { difetti: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, gravita: { type: 'string', enum: ['alta', 'media', 'bassa'] }, titolo: { type: 'string' }, scenario: { type: 'string' }, prova: { type: 'string' }, riprodotto: { type: 'boolean' }, correzione: { type: 'string' } }, required: ['file', 'gravita', 'titolo', 'scenario', 'prova', 'riprodotto', 'correzione'] } }, note: { type: 'string' } }, required: ['difetti', 'note'] }

const LAVORI = [
  { k: 'generatore', d: ':71', p: `LAVORO «IL LISTINO». Scrivi ${ROOT}/mappa/strumenti/genera_botteghe.py: usa tools/u6interp.py per eseguire i listati di oggi (mod/converse prevale su src/converse) nei mondi che servono e ricava per ogni bottega PNG, luogo, insegna (fabbro, armaiolo, locanda, taverna, guaritore, addestratore, traghetto, maestro d'ascia...), merci vendute e comprate con prezzo (anche calcolato: contrattazione, sconti, karma, peso come il libro di Dr Cat), condizioni (missione, bit, karma), ore al banco dalle agende (mappa/web/dati/personaggi.json, con il giorno della settimana dove c'e'), servizi (cure, resurrezione pagata della F6.5, addestramento), giri di denaro e difetti noti (botteghe.md); nomi italiani degli oggetti da mappa/web/dati (nomi_oggetti.json o simili). Correzioni a mano con la fonte in ${ROOT}/mappa/manuale/botteghe_correzioni.json (o accanto ai dati del Manuale: scegli il posto coerente con motori.json) e --controlla che segnala listati cambiati e correzioni che puntano a righe cambiate. Uscita: ${ROOT}/mappa/web/dati/botteghe.json nel formato di botteghe.md:410-498 (rivisto se serve: documentalo in testa al generatore), con le chiavi per gli spoiler (D38: per bottega e per voce; con «Prudente» le voci legate a una missione col solo nome finche' il passo non e' fatto; i giri e i difetti solo con «Tutto»). Revisione a mano: controlla sul listato almeno 20 botteghe diverse, scrivi le correzioni. Prova P-B3 (il prezzo del libro di Dr Cat con lo stesso carico in ScummVM): falla e scrivi l'esito nel listino e nel resoconto. Scrivi presto (nella prima ora) un botteghe.json provvisorio anche incompleto, perche' l'agente PAGINE lo usa. File tuoi: mappa/strumenti/genera_botteghe.py, il file delle correzioni, mappa/web/dati/botteghe.json, ${PROVE}/f66/generatore/.` },
  { k: 'pagine', d: ':72', p: `LAVORO «LE PAGINE DELLE BOTTEGHE» (D35 a, D38 a, D39 a). (1) Un sesto libro «Botteghe» nel Manuale (guarda come sono fatti gli altri libri: mappa/web/manuale.php, assets/manuale.js, dati/manuale.json; niente decima voce nella navigazione): filtri per insegna e citta', «dove compro le frecce» con il prezzo piu' basso in cima, per ogni bottega le ore al banco e il listino. (2) Uno strato «Botteghe» della Mappa (mappa/web/assets/app.js, come gli altri strati): insegne aperte o chiuse all'ora della carta con U6.Agenda (regola dell'originale per le partite originale, quella di ScummVM per le partite ScummVM finche' la F6.7 non la corregge: guarda AGENDA_SCUMMVM_COL_GIORNO in comune.js), «apre alle 8» nel popup; per Dr Cat «secondo l'agenda». (3) Una sezione «Bottega» nella scheda dei Personaggi (assets/personaggi.js). (4) In ScummVM, dal libro mastro che il sito ha gia' (statistiche, scambi del registro), «avete speso qui N monete» nella sezione della bottega se il dato c'e'. Spoiler per bottega e per voce come botteghe.json li segna; con «Nessuno» solo le botteghe dei PNG gia' incontrati. Stile: ${ST}/COMPONENTI.md (tessere, cornici, tipografia del sito). Leggi il formato da botteghe.md e dal botteghe.json provvisorio che l'agente GENERATORE scrive in mappa/web/dati/ (se non c'e' ancora, usa ${PROVE}/botteghe/esempio_botteghe.json e allineati poi). Prova su una copia del sito con php -S e un browser senza testa (o node per le funzioni): nessun errore in console, telefono e desktop, i tre livelli di spoiler, una partita originale e una ScummVM. File tuoi: mappa/web/manuale.php, assets/manuale.js, assets/app.js, assets/personaggi.js, assets/comune.js (solo se serve una funzione comune), CSS delle pagine in assets/css/, api.php solo se serve un'azione nuova, ${PROVE}/f66/pagine/.` },
  { k: 'traguardi', d: ':73', p: `LAVORO «I TRAGUARDI DELLE BOTTEGHE» (D41 a; botteghe.md:524-544; ${PRJ} §3.8 «Traguardi e controllore»). Aggiungi i sette-nove traguardi proposti in ${ROOT}/mappa/web/dati/traguardi_nuovi.json, con condizioni che il cronista sa gia' valutare (guarda mappa/cronista.py e mappa/aggregati.py, i tipi di condizione esistenti, il libro mastro degli scambi; non cambiare il cronista: se serve un tipo nuovo, scrivilo nel resoconto con la proposta esatta), e aggiorna TUTTI i conteggi fissi: mappa/strumenti/controlla_traguardi.py (:41, :44, :47-49, :337-338, :587-588 o dove sono oggi), il 248 della tabella delle parti di ${ROOT}/mappa/LEGGIMI.md, ${ST}/traguardi_verificati.md (titolo e descrizione uguali al JSON). controlla_traguardi.py deve dire «tutto torna»; il banco del cronista verde; aggiungi al banco un gruppo F6.6 che valuti i traguardi nuovi su stati finti. File tuoi: traguardi_nuovi.json, controlla_traguardi.py, traguardi_verificati.md, la riga dei traguardi in LEGGIMI.md, il banco (solo il gruppo F6.6), ${PROVE}/f66/traguardi/.` },
]

phase('Lavoro')
const lavori = await parallel(LAVORI.map(x => () => agent(`${REGOLE}

${x.p}

Display tuo: ${x.d}; cartella di scratch ${SCR}/${x.k}.`, { label: `lavoro:${x.k}`, phase: 'Lavoro', schema: IMPL })))

const res = (i) => lavori[i] ? JSON.stringify(lavori[i]).slice(0, 7000) : 'FALLITO: controlla lo stato dei file'

phase('Collaudo')
const COLLAUDI = [
  { k: 'listino', d: ':81', aree: [0], p: `VERIFICATORE DEL LISTINO. Prendi 25 botteghe a caso fra quelle di botteghe.json (piu' Dr Cat, i guaritori, i maestri d'ascia, le locande e un traghetto) e confronta ogni voce con il listato vero (mod/converse o src/converse) e, per 5 di esse, con il gioco: merci, prezzi, condizioni, ore. Prova --controlla cambiando un listato in una copia del progetto in scratch. Riporta solo voci sbagliate davvero.` },
  { k: 'pagine', d: ':82', aree: [1, 0], p: `VERIFICATORE DELLE PAGINE. Su una copia del sito (php -S) con un browser senza testa: il libro «Botteghe» del Manuale (filtri, ricerca «dove compro», ore), lo strato della Mappa (aperte/chiuse all'ora della carta, popup, zingari col giorno), la sezione nei Personaggi; spoiler ai tre livelli (nessuna bottega o voce rivelata prima del tempo); nessun errore in console; telefono (larghezza 360) e desktop; le altre pagine non rotte.` },
  { k: 'traguardi', d: ':83', aree: [2], p: `VERIFICATORE DEI TRAGUARDI. I traguardi nuovi: condizioni giuste e raggiungibili, motore detto giusto, conteggi del controllore e dei documenti tutti allineati (controlla_traguardi «tutto torna»), il banco del cronista verde, e sulla copia del sito la pagina Traguardi senza errori.` },
]
const collaudi = await parallel(COLLAUDI.map(v => () => agent(`${REGOLE}

${v.p}
Resoconti dei lavori da collaudare:
${v.aree.map(i => `--- ${LAVORI[i].k}:\n${res(i)}`).join('\n')}

Display tuo: ${v.d}; cartella di scratch ${SCR}/col-${v.k}. NON modificare file del progetto (puoi lasciare script di prova utili in ${PROVE}/f66/col-${v.k}/). Riporta solo difetti veri e riprodotti, con la prova e la correzione proposta.`, { label: `collaudo:${v.k}`, phase: 'Collaudo', schema: REV })))

phase('Correzione')
const tutti = collaudi.flatMap((c, i) => (c && c.difetti ? c.difetti.map(d => ({ ...d, da: COLLAUDI[i].k })) : []))
const AREE = [
  { k: 'generatore', i: [0], d: ':91', tocca: f => /genera_botteghe|botteghe\.json|correzioni/.test(f) },
  { k: 'pagine', i: [1], d: ':92', tocca: f => /assets|\.php|\.css/.test(f) },
  { k: 'traguardi', i: [2], d: ':93', tocca: f => true },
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

RIPRESA (14/10/2026): un primo tentativo di questa correzione e' stato interrotto dal limite d'uso; i file della tua area possono gia' contenere parte delle correzioni: verifica ogni difetto sul file di OGGI prima di toccarlo. Per ogni difetto: verificalo tu; se e' vero correggilo (nei file assegnati ai lavori di quest'area) e riprova con la stessa prova del collaudatore; se non e' vero spiega perche'. Display tuo: ${x.a.d}; cartella di scratch ${SCR}/fix-${x.a.k}.`, { label: `correzione:${x.a.k}`, phase: 'Correzione', schema: IMPL })))

phase('Chiusura')
const chiusura = await agent(`${REGOLE}

CHIUSURA F6.6. Rilancia il generatore (python3 mappa/strumenti/genera_botteghe.py e --controlla), controlla_traguardi, il banco del cronista; prova la copia del sito un'ultima volta. Aggiorna ${PRJ} (§5.0 stato e roadmap: F6.6 fatta o cosa manca; §3.8 con cio' che e' cambiato davvero; §4 prove, P-B3), ${ROOT}/mappa/LEGGIMI.md (le botteghe: generatore, dati, pagine, ordine di rigenerazione), ${ROOT}/tools/README.md (se l'interprete e' usato in modo nuovo), ${ROOT}/traduzione/bug_originali.md (giri e difetti delle botteghe registrati, P-B3). Resoconti:
${LAVORI.map((x, i) => `--- lavoro ${x.k}: ${lavori[i] ? (lavori[i].resoconto || '').slice(0, 1600) + ' APERTI: ' + (lavori[i].aperti || []).join(' | ').slice(0, 900) : 'FALLITO'}`).join('\n')}
${COLLAUDI.map((v, i) => `--- collaudo ${v.k}: ${collaudi[i] ? (collaudi[i].difetti || []).length + ' difetti; ' + String(collaudi[i].note).slice(0, 900) : 'FALLITO'}`).join('\n')}
${perArea.map((x, i) => `--- correzione ${x.a.k}: ${correzioni[i] ? (correzioni[i].resoconto || '').slice(0, 1500) + ' APERTI: ' + (correzioni[i].aperti || []).join(' | ').slice(0, 700) : 'FALLITA'}`).join('\n')}
File tuoi: ${PRJ} (solo le parti della F6.6: la F6.7 gira in parallelo e aggiorna le sue), ${ROOT}/mappa/LEGGIMI.md, ${ROOT}/tools/README.md, ${ROOT}/traduzione/bug_originali.md. Restituisci un resoconto per l'utente: cosa e' fatto, cosa resta, cosa va pubblicato sul sito.`, { label: 'chiusura', phase: 'Chiusura', schema: IMPL })

return { lavori, collaudi, correzioni, chiusura }
