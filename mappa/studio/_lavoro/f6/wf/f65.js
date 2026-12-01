export const meta = {
  name: 'f65-difetti-originale',
  description: 'F6.5: i difetti dell originale (consegne in borsa, resurrezione pagata, Charlotte, Mortude) e la qualita degli oggetti nei dialoghi di ScummVM (D52); registri; collaudo in ScummVM, correzioni, chiusura con la build finale',
  phases: [
    { title: 'Lavoro', detail: 'due agenti dei dialoghi, motore, registri' },
    { title: 'Collaudo', detail: 'ScummVM, motore, registri' },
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
const SCR = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f65'

const REGOLE = `
REGOLE (vincolanti):
- Progetto: ${ROOT} (Ultima VI in italiano, mod per la nostra ScummVM ${SVM}). Progetto della fase: ${PRJ} (decisioni D1-D53 prese: TUTTE le consigliate, la (a)). Fatte e pubblicate: F6.0, F6.0b, F6.1, F6.2, F6.3, F6.4 (la F6.4: i sei fili e l'obolo, con i rami di Boskin e Lenora, dati in ${PROVE}/f64/sito/dati_f64.py; la F6.3: lotti R2 e R3 delle reazioni in A002, A003, A004, A010, A082-A086, A089, elenco in ${PROVE}/f63/dialoghi/elenco.json, la regola dei segnaposti della narrazione nel builder, i sotterranei nell'indice; stato in ${PRJ} §5.0; la F6.1 ha toccato A011, A013, A014, A015, A026, A076; la F6.2 il lotto R1 delle reazioni in A005, A006, A007, A015, A025, A033, A039, A044, A059, A060, A066, A089, A094, B025, con le varianti dopo la reazione; elenco in ${PROVE}/f62/dialoghi/elenco.json, strumenti in ${PROVE}/f62/dialoghi/ e ${PROVE}/f62/sito/: reazioni_f62.py, po_f62.py, bit_f62.py, dati_f62.py; il cronista legge web/dati/reazioni.json e scrive le righe 'reazione'). Banco di prova: Interprete dei listati: tools/u6interp.py (tools/README.md), da usare su ogni listato toccato prima del gioco. Lord British e' il piu' a rischio. Banco permanente del cronista: ${PROVE}/f61/cronista/banco_cronista.py (gruppi storiche, F6.1, F6.2: rilancialo prima e dopo ogni modifica del cronista o dei dati; aggiungi le prove nuove della F6.3). Ordine per rigenerare i dati del sito: dati_f61.py --scrivi, dati_f62.py --scrivi, mappa/strumenti/genera_album.py, poi il banco (mappa/LEGGIMI.md).
- Il lavoro della F6.5 e' in ${PRJ} §3.7 (i difetti dell'originale), §2.2 regola 2 (la forma delle consegne decisa dalla F6.0b: P-B5: la resurrezione e' gratis anche nell'originale; l'ordine delle pile d'oro) e le decisioni D31 (a), D32 (a), D33 (a), D34 (a: solo Mortude, Finn e' voluto), D52 (a: ScummVM confronta la qualita' in DELETE, GIVE e OBJINPARTY quando non e' 0, fuori gli oggetti che si impilano), D53 (a: le 400 monete, 350 da Stephanie, si tolgono al portatore del corpo PRIMA di RESURRECT, anche se paga per primo l'oro del morto; la colletta dell'originale resta). Si innesta sui listati di OGGI (mod/converse se c'e': Tiberius A026 della F6.1, Tobatha A081 della F5.7; altrimenti src/converse). Shubin e Papa' sono gia' giusti. Modifica di dialoghi.po in comune fra DUE agenti: SOLO con uno script tuo sul modello di ${PROVE}/f64/dialoghi-a/po_f64a.py lanciato SEMPRE sotto «flock ${ROOT}/traduzione/.dialoghi.lock python3 tuo_script.py»; scrivi i listati per intero e corretti prima di lanciare una build; se la build fallisce per un listato dell'altro, aspetta e riprova.
- Strumenti: ${ROOT}/tools/README.md. Per provare: «python3 tools/u6it.py build --out <cartella in scratch>»; la build vera in build/ul6 (conserva SAVEGAME e CONFIG.U6) la rifanno SOLO chi corregge i dialoghi, alla fine della correzione, e chi chiude: i due agenti dei dialoghi lavorano in parallelo e NON la toccano. Testi nuovi in inglese nei listati, tradotti al «voi» in traduzione/dialoghi.po (glossario traduzione/glossario.md; tools/qa.py traduzione/dialoghi.po; parole chiave nuove di al piu' 4 lettere). Chi accende un bit nuovo rilancia mappa/strumenti/genera_album.py (vedi tools/README.md).
- Cita le fonti con percorso:riga verificate. Nessuna reazione deve rivelare spoiler a chi non ha ancora fatto l'impresa.
- Prove nel gioco: Xvfb tuo sul display indicato, copie in ${SCR}/<tua cartella> (ScummVM: copia del binario ${SVM}/scummvm, config/savepath/XDG in scratch, --extrapath ${SVM}/dati). Mai ~/.local/share/scummvm in scrittura, mai ~/.config/scummvm, mai build/ul6/SAVEGAME, mai /data/html/u6mappa ne' pubblica.sh; il cronista solo con --sito <copia>. Processi solo tuoi, chiusi alla fine (kill per PID, mai pkill -f). /tmp e' un tmpfs che si svuota a ogni riavvio: strumenti e prove che devono restare vanno in ${PROVE}/f65/<tua cartella>; in scratch solo copie usa e getta, da cancellare. Niente commit.
- Scrivi SOLO i file assegnati; per gli altri riporta cosa andrebbe cambiato. Italiano chiaro. Resoconto: fatto, prove con esiti reali, aperti.
`

const IMPL = { type: 'object', properties: { resoconto: { type: 'string' }, file_modificati: { type: 'array', items: { type: 'string' } }, prove_superate: { type: 'boolean' }, aperti: { type: 'array', items: { type: 'string' } } }, required: ['resoconto', 'file_modificati', 'prove_superate', 'aperti'] }
const REV = { type: 'object', properties: { difetti: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, gravita: { type: 'string', enum: ['alta', 'media', 'bassa'] }, titolo: { type: 'string' }, scenario: { type: 'string' }, prova: { type: 'string' }, riprodotto: { type: 'boolean' }, correzione: { type: 'string' } }, required: ['file', 'gravita', 'titolo', 'scenario', 'prova', 'riprodotto', 'correzione'] } }, note: { type: 'string' } }, required: ['difetti', 'note'] }

const LAVORI = [
  { k: 'dialoghi-a', d: ':71', p: `LAVORO «CONSEGNE, CHARLOTTE, MORTUDE» (F6.5; ${PRJ} §3.7 punti 1, 3, 4). (1) Le cinque consegne che nell'originale danno il premio e lasciano l'oggetto in borsa: Sandy (A075, uovo di drago), Ephemerides (A035, la lente), Pridgarm (A061, la chiave della cella 64/11: la forma DELETE funziona in ScummVM solo con la correzione del motore della D52, che un altro agente fa in parallelo: scrivi il listato nella forma giusta; in ScummVM provalo col binario nuovo quando c'e'), Homer (B017, il mantello di tempesta), Morchella (B057, lo scudo del Serpente): forma DELETE dal portatore, controllo, NEW, premio solo se la consegna e' riuscita; testi originali dove si puo', battute nuove solo se servono (EN nel listato, IT al «voi»). (2) Charlotte (A095) compra la lana anche da un compagno: il ciclo che cerca la lana nella compagnia (src/converse/A095_Charlotte.u6s:132-152). (3) Mortude (B002): il bit 0 alla chiave del nome, dove si presenta. (4) Facoltativo: le domande di Anya (A015) e Nomaan (A044) che finiscono col nome del giocatore ($Y) e possono spezzare la somma a capo secondo la lunghezza del nome (${PROVE}/f64/fix-dialoghi/verifica_prompt.txt; regola in tools/README.md): riordina la traduzione perche' la risposta non vada mai a capo. Commento in testa, bit riverificati, interprete, qa.py, build --out, roundtrip.py; prove nel gioco in ScummVM con salvataggi del banco (l'oggetto nello zaino, in una borsa, in una borsa dentro una borsa; senza l'oggetto). NON rifare la build vera. File tuoi: mod/converse A075, A035, A061, B017, B057, A095, B002 (e A015, A044 se fai il facoltativo); le loro voci di traduzione/dialoghi.po (sotto flock); ${PROVE}/f65/dialoghi-a/.` },
  { k: 'dialoghi-b', d: ':72', p: `LAVORO «LA RESURREZIONE PAGATA» (F6.5; ${PRJ} §3.7 punto 2, D32 (a), D53 (a); prove P-B5 e B1-B5 in la colletta dell'originale per chi non le ha resta com'e'. Attenzione: dopo la correzione il controllo «ha le monete?» deve restare coerente con quel che si toglie (P-B5: l'oro del corpo conta e paga per primo, D53 a, accettato). NON rifare la build vera. File tuoi: mod/converse A026, A037, A065, A081, A087, B049; le loro voci di traduzione/dialoghi.po (sotto flock, se servono testi nuovi); ${PROVE}/f65/dialoghi-b/.` },
  { k: 'motore', d: ':73', p: `LAVORO «LA QUALITA' DEGLI OGGETTI NEI DIALOGHI DI SCUMMVM». Nell'originale DELETE, GIVE e OBJINPARTY confrontano la qualita'; in ScummVM no (${N}/core/converse_interpret.cpp:690-720, 991-996, 1073-1087; ${N}/actors/actor.cpp:846; solo HASOBJ la guarda). Correggi perche' confrontino la qualita' quando non e' 0, come l'originale, lasciando fuori gli oggetti che si impilano (in Nuvie il loro byte di qualita' e' la parte alta della quantita': ${N}/core/obj_manager.cpp:1535-1538), con commenti nello stile della patch (fan fix, F6.5, D52). Compila (make -j8, nessun avviso nuovo), rigenera ${ROOT}/tools/scummvm-it.patch (git diff v2.9.0) e provala su un albero pulito. Prova nel gioco in ScummVM (copia del binario, slot «Salvataggio Originale» con salvataggi del banco) TUTTI i dialoghi che passano una qualita': Pridgarm (la chiave 64/11 con un'altra chiave 64 nella compagnia, nei due ordini; e la lettera 152/121), Lord British (64/1 e 151/75), Dr Cat (151/70), il fuoco fatuo (151/77), Quenton (il Seance 58/72: con un altro incantesimo non deve bastare), Manrel, Papa'; e che gli scambi senza qualita' (oro, cibo, uova) e il registro degli eventi non cambino. Aggiorna anche ${ROOT}/tools/u6interp.py perche' con --motore scummvm faccia come il motore nuovo (test_u6interp.py verde). File tuoi: i file di ${N} che servono, ${SVM}/scummvm (binario), ${ROOT}/tools/scummvm-it.patch, tools/u6interp.py, tools/test_u6interp.py, ${PROVE}/f65/motore/.` },
  { k: 'registri', d: ':74', p: `LAVORO «REGISTRI DELLA F6.5». ${ROOT}/mappa/manuale/motori.json: riscrivi le righe «consegne-borsa» (corrette nella F6.5), «qualita-oggetti» (ScummVM ora fa come l'originale) e aggiungi o riscrivi la riga della resurrezione (ora si paga; l'oro del corpo paga per primo); poi python3 mappa/strumenti/genera_manuale.py (cambia solo «motori»). Leggi i resoconti degli altri agenti solo dai file (i listati di mod/converse e la patch) quando ci sono: scrivi le righe sui fatti, e se un lavoro non e' ancora finito scrivi la riga come «in corso» e dillo nel resoconto. Controlla nel catalogo e negli indizi (mappa/web/dati/) se qualcosa dice ancora che una consegna «lascia l'oggetto in borsa» o che la resurrezione e' gratis, o se un passo dipende dalla forma della consegna (Sandy e la torta, Ephemerides e la lente, Homer e il mantello, Morchella e il pezzo di mappa): correggi i testi nei generatori o nei file (cerca chi li scrive: dati_f6x.py o a mano) e rilancia nell'ordine dati_f61, dati_f62, dati_f64, genera_album.py e il banco del cronista (verde). File tuoi: motori.json, manuale.json (rigenerato), catalogo.json e indizi.json solo per queste frasi (con i generatori se sono loro), il banco solo se serve, ${PROVE}/f65/registri/.` },
]

phase('Lavoro')
const lavori = await parallel(LAVORI.map(x => () => agent(`${REGOLE}

${x.p}

Display tuo: ${x.d}; cartella di scratch ${SCR}/${x.k}.`, { label: `lavoro:${x.k}`, phase: 'Lavoro', schema: IMPL })))

const res = (i) => lavori[i] ? JSON.stringify(lavori[i]).slice(0, 7000) : 'FALLITO: controlla lo stato dei file'

phase('Collaudo')
const COLLAUDI = [
  { k: 'scummvm', d: ':82', aree: [0, 1, 2], p: `COLLAUDATORE SCUMMVM DELLA F6.5. Con il binario nuovo (copia) e gli stessi salvataggi del banco: le stesse consegne e resurrezioni dell'originale, ora con la qualita' confrontata (Pridgarm con due chiavi 64 nei due ordini, Lord British, Dr Cat, il fuoco fatuo, Quenton e il Seance, Manrel, Papa'), il registro degli eventi (scambi d'oro e oggetti giusti), il cronista su una copia del sito, e che nulla di prima sia rotto (F6.1-F6.4, comodita', registro).` },
  { k: 'motore', d: ':83', aree: [2], p: `VERIFICATORE DEL MOTORE. La correzione della qualita' in ${N}/core/converse_interpret.cpp (e dove serve): legge il codice, cerca casi limite (qualita' 0, oggetti impilabili, oggetti in contenitori, GIVE a chi non ha l'oggetto, i 32769, gli altri giochi del motore Nuvie se la funzione e' comune: Martian Dreams e Savage Empire non devono cambiare), la patch su un albero pulito v2.9.0 (si applica, compila, nessun avviso nuovo), e tools/u6interp.py coerente con il motore nuovo (test_u6interp.py verde).` },
  { k: 'registri', d: ':84', aree: [3, 0, 1, 2], p: `VERIFICATORE DEI REGISTRI. Le righe di motori.json vere sui listati e sulla patch finali (non sulle intenzioni), manuale.json rigenerato con i soli cambi attesi, catalogo e indizi coerenti con le consegne nuove, il banco del cronista verde, controlla_traguardi «tutto torna».` },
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
  { k: 'motore', i: [2], d: ':92', tocca: f => /scummvm-it|\.cpp|\.h$|patch|u6interp/.test(f) },
  { k: 'registri', i: [3], d: ':93', tocca: f => true },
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

CHIUSURA F6.5. PRIMA di tutto: se dopo l'ultima build vera e' cambiato qualcosa che entra nel gioco (listati, .po, narrazione, tools/u6it.py), rifai la build vera (python3 tools/u6it.py build; SAVEGAME e CONFIG.U6 conservati, confronta gli md5) e controlla qa.py, roundtrip.py, test_build.py. Poi rigenera i dati del sito nell'ordine (dati_f61, dati_f62, dati_f64 --scrivi, genera_album.py) se i listati sono cambiati dopo l'ultima rigenerazione, rilancia il banco del cronista, controlla che la patch di ScummVM coincida con git diff v2.9.0 e che il binario sia aggiornato, e aggiorna ${PRJ} (§5.0 stato, roadmap: F6.5 fatta o cosa manca; §3.7 e §3.11 con cio' che e' cambiato davvero; §2.3 bit; §2.4 misure; §4 prove), ${ROOT}/traduzione/bug_originali.md (le consegne, la resurrezione, Charlotte, Mortude: corretti in F6.5; la qualita' in ScummVM), ${ROOT}/mappa/LEGGIMI.md, ${ROOT}/tools/README.md (sezione Correzioni: la F6.5; sezione ScummVM: la qualita' nei dialoghi). Controlla che PROGETTO_F6.md resti coerente con i file veri. Resoconti:
${LAVORI.map((x, i) => `--- lavoro ${x.k}: ${lavori[i] ? (lavori[i].resoconto || '').slice(0, 1600) + ' APERTI: ' + (lavori[i].aperti || []).join(' | ').slice(0, 900) : 'FALLITO'}`).join('\n')}
${COLLAUDI.map((v, i) => `--- collaudo ${v.k}: ${collaudi[i] ? (collaudi[i].difetti || []).length + ' difetti; ' + String(collaudi[i].note).slice(0, 900) : 'FALLITO'}`).join('\n')}
${perArea.map((x, i) => `--- correzione ${x.a.k}: ${correzioni[i] ? (correzioni[i].resoconto || '').slice(0, 1500) + ' APERTI: ' + (correzioni[i].aperti || []).join(' | ').slice(0, 700) : 'FALLITA'}`).join('\n')}
File tuoi: Restituisci un resoconto per l'utente: cosa e' fatto, cosa resta, cosa va pubblicato sul sito.`, { label: 'chiusura', phase: 'Chiusura', schema: IMPL })

return { lavori, collaudi, correzioni, chiusura }
