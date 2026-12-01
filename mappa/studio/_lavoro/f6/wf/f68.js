export const meta = {
  name: 'f68-chiusura-f6',
  description: 'Ultimo lavoro della F6: la colletta di Fentrissa, le rifiniture rimaste (motore, sito, strumenti) e la F6.8; collaudo, correzioni, chiusura della F6',
  phases: [
    { title: 'Lavoro', detail: 'Fentrissa e sito in parallelo; motore in fila: rifiniture, poi F6.8' },
    { title: 'Collaudo', detail: 'ScummVM, codice e patch, sito' },
    { title: 'Correzione', detail: 'solo dove ci sono difetti veri' },
    { title: 'Chiusura', detail: 'build, Manuale, documenti, F6 chiusa' },
  ],
}

const ROOT = '/data/claude/ultima6'
const ST = `${ROOT}/mappa/studio`
const PRJ = `${ST}/PROGETTO_F6.md`
const LAV = `${ST}/_lavoro/f6`
const PROVE = `${LAV}/prove`
const SVM = `${ROOT}/scummvm-it`
const N = `${SVM}/engines/ultima/nuvie`
const L = `${SVM}/devtools/create_ultima/files/ultima6/scripts`
const SCR = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f68'

const REGOLE = `
REGOLE (vincolanti):
- Progetto: ${ROOT} (Ultima VI in italiano, mod per la nostra ScummVM ${SVM}). Progetto della fase: ${PRJ} (decisioni prese in §7: tutte le consigliate, piu' le scelte successive; il 14/10 l'utente ha deciso di correggere la colletta di Fentrissa). Fatte e pubblicate: F6.0-F6.7 (stato in ${PRJ} §5.0). Questo e' l'ultimo lavoro della F6: le rifiniture rimaste dalle F6.6 e F6.7 (elencate in ${PRJ} §5.0, «Che cosa resta», e negli «aperti» delle chiusure in ${PROVE}/f66/chiusura/ e ${PROVE}/f67/chiusura/) e la F6.8 (${PRJ} §3.10 «Il Salvataggio Originale», D48 (a), la riga F6.8 della roadmap).
- Strumenti: ${ROOT}/tools/README.md (build: per provare SEMPRE «python3 tools/u6it.py build --out <scratch>»; la build vera in build/ul6 la rifa' solo chi chiude; tools/u6interp.py per provare un listato; qa.py; roundtrip.py; test_build.py; test_u6interp.py). Sito: ${ROOT}/mappa/LEGGIMI.md (ordine di rigenerazione dei dati e banco del cronista ${PROVE}/f61/cronista/banco_cronista.py, da tenere verde).
- ScummVM: ${SVM} con la nostra patch; Lua in ${L} impacchettato con python3 tools/ultima_dat.py; testi nuovi in ${ROOT}/traduzione/scummvm_extra.po; compila con make -j8 (nessun avviso nuovo in engines/), rigenera ${ROOT}/tools/scummvm-it.patch (git diff v2.9.0, file nuovi con git add -N) e provala su un albero pulito. I lavori sul motore vanno IN FILA. Le righe dei sorgenti citate in ${ROOT}/mappa/manuale/motori.json le riallineano gli script ${PROVE}/f65/registri/righe_motori_f65.py e ${PROVE}/f67/chiusura/righe_motori_f67.py (--scrivi), poi python3 mappa/strumenti/genera_manuale.py: li lancia chi chiude.
- Prove nel gioco: Xvfb tuo sul display indicato, copie in scratch (ScummVM: copia del binario, config/savepath/XDG in scratch, --extrapath ${SVM}/dati). Processi solo tuoi, chiusi per PID (mai pkill -f). /tmp e' un tmpfs che si svuota a ogni riavvio: strumenti e prove che devono restare vanno in ${PROVE}/f68/<tua cartella>. Niente commit.
- Cita le fonti con percorso:riga verificate. Scrivi SOLO i file assegnati. Italiano chiaro. Resoconto: fatto, prove con esiti reali, aperti.
`

const IMPL = { type: 'object', properties: { resoconto: { type: 'string' }, file_modificati: { type: 'array', items: { type: 'string' } }, prove_superate: { type: 'boolean' }, aperti: { type: 'array', items: { type: 'string' } } }, required: ['resoconto', 'file_modificati', 'prove_superate', 'aperti'] }
const REV = { type: 'object', properties: { difetti: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, gravita: { type: 'string', enum: ['alta', 'media', 'bassa'] }, titolo: { type: 'string' }, scenario: { type: 'string' }, prova: { type: 'string' }, riprodotto: { type: 'boolean' }, correzione: { type: 'string' } }, required: ['file', 'gravita', 'titolo', 'scenario', 'prova', 'riprodotto', 'correzione'] } }, note: { type: 'string' } }, required: ['difetti', 'note'] }

phase('Lavoro')
const fentrissaP = agent(`${REGOLE}

LAVORO «LA COLLETTA DI FENTRISSA» (display :71; scratch ${SCR}/fentrissa). Decisione dell'utente del 14/10/2026 (${PRJ} §7): nella colletta di Fentrissa (${ROOT}/src/converse/B022_Fentrissa.u6s:182-222), quando l'oro della compagnia non basta, l'ultimo compagno perde le sue monete; la correzione proposta e' la condizione di :219 in «8 VAR 23 VAR LE» (verifica che sia giusta e completa: leggi tutto il ciclo, confronta con la colletta corretta di Peer, Trebor e Michelle della F5.7 in mod/converse). Aggiorna ${ROOT}/traduzione/bug_originali.md (sezione «Le botteghe (F6.6)»: la colletta di Fentrissa corretta) e rigenera il listino (python3 mappa/strumenti/genera_botteghe.py, poi --controlla: le correzioni a mano di Fentrissa in mappa/manuale/botteghe_correzioni.json vanno riallineate se servono). NON rifare la build vera. File tuoi: mod/converse/B022_Fentrissa.u6s, traduzione/dialoghi.po solo se serve una voce, bug_originali.md (solo Fentrissa), mappa/web/dati/botteghe.json e mappa/manuale/botteghe_correzioni.json (via generatore), ${PROVE}/f68/fentrissa/.`, { label: 'lavoro:fentrissa', phase: 'Lavoro', schema: IMPL })

const sitoP = agent(`${REGOLE}

LAVORO «RIFINITURE DEL SITO E DEGLI STRUMENTI» (display :72; scratch ${SCR}/sito). Dagli «aperti» delle chiusure F6.6 e F6.7: (1) ${ROOT}/mappa/web/assets/comune.js: i commenti superati delle righe 151-153 e il testo di agendaSpiega per la regola vecchia di ScummVM (ora AGENDA_SCUMMVM_COL_GIORNO e' true), e il commento di :387 che rimanda al formato in botteghe.md invece che al docstring di mappa/strumenti/genera_botteghe.py; (2) la tessera 697 (il liuto) del tipo «canto» in ICONE['diario'] di ${ROOT}/mappa/strumenti/estrai_grafica.py, senza rompere icone.png (rigeneralo solo se lo script lo fa in modo deterministico e controlla che le altre icone restino uguali); (3) ${ROOT}/mappa/web/assets/statistiche.js: i nomi dei PNG del libro mastro portano a manuale.php#nN (botteghe.md §10); (4) i due commenti col vecchio 248 (web/assets/traguardi.js:2, estrai_grafica.py:963) col numero di oggi (controlla_traguardi.py); (5) ${ST}/COMPONENTI.md: la tabella «Livello di spoiler» con il Manuale (Botteghe) e lo strato Botteghe della Mappa, e al §5 bis le classi nuove delle botteghe (bottega, testa-bottega, listino, note-voce, segno-bottega e .chiusa, pallino bottega/bottega-chiusa, sezione-bottega, foglio-listino); (6) ${LAV}/botteghe.md §8 e §15: P-B3 fatta (esiti in ${PROVE}/f66/generatore/pb3/LEGGIMI.txt); Prove: copia del sito con php -S e un browser senza testa per (1) e (3), nessun errore in console; test_u6interp.py verde; il banco del cronista verde. File tuoi: solo quelli nominati qui, ${PROVE}/f68/sito/.`, { label: 'lavoro:sito', phase: 'Lavoro', schema: IMPL })

const ma = await agent(`${REGOLE}

LAVORO MOTORE A «RIFINITURE DEL MOTORE» (display :73; scratch ${SCR}/motore-a). Dagli «aperti» della chiusura F6.7 (${PROVE}/f67/chiusura/): (1) alcune correzioni della F6.7 non controllano il gioco e valgono anche per Martian Dreams e Savage Empire: l'aiuto dei tasti (buildKeyHelp), Invio nella finestra di testo (ScrollWidgetGump::KeyDown), il blocco dei tasti in open_scroll_gump e open_sign_gump, il filtro dei tasti tenuti in ScrollViewGump::HandleEvent, is_modifier_key in KeyBinder::HandleEvent: mettili sotto get_game_type() == NUVIE_GAME_U6; (2) il commento della comodita' canto_bardo (${N}/misc/comforts.cpp:71) dice ancora «before the sleep»; (3) nello stile nuovo la pergamena dei messaggi resta in inglese («Read the map:», «Use-», «Done»): MsgScrollNewUI::display_string (${N}/gui/widgets/msg_scroll_new_ui.cpp:102-133) toglie gli a capo in fondo e li rimette davanti al testo dopo, prima della traduzione, quindi la chiave non coincide: correggi perche' la traduzione avvenga sul testo intero (misc/translation.cpp), senza cambiare cio' che si vede nello stile originale; (4) NEW di 0 monete in ScummVM ne crea una, l'originale non crea nulla (traduzione/bug_originali.md, «Le botteghe (F6.6)», la colletta di Fentrissa): fai come l'originale (${N}/core/converse_interpret.cpp, NEW); (5) facoltativo, se riesci a riprodurlo: nel dialogo il primo tasto dopo il saluto si perde (visto nella F6.7, non indagato): indaga e correggi solo se la causa e' nostra e la correzione e' piccola, altrimenti scrivilo. Compila, patch rigenerata e provata su un albero pulito, prova nel gioco ogni punto (stile originale e nuovo, una prova veloce di Martian Dreams/Savage Empire solo se i file dei giochi ci sono: altrimenti leggi il codice e dillo). File tuoi: i file di ${N} che servono, ${SVM}/scummvm, la patch, scummvm_extra.po se servono voci, ${PROVE}/f68/motore-a/.`, { label: 'lavoro:motore-a-rifiniture', phase: 'Lavoro', schema: IMPL })

const mb = await agent(`${REGOLE}

LAVORO MOTORE B «IL SALVATAGGIO ORIGINALE IN SCUMMVM» (F6.8; display :74; scratch ${SCR}/motore-b). Il lavoro precedente sullo stesso albero:
---
${ma ? JSON.stringify(ma).slice(0, 3500) : 'FALLITO: controlla lo stato dei sorgenti con git diff'}
---
D48 (a) e ${PRJ} §3.10: la parte S (percorso, errore vero, lingua gargoyle) e' fatta nella F6.0b. Ora: (1) lo slot 1 «Salvataggio Originale» diventa «Salvataggio Originale» ed e' PROTETTO; Compila, patch rigenerata e provata su un albero pulito. File tuoi: i file di ${N} che servono, ${SVM}/scummvm, la patch, scummvm_extra.po se servono voci, ${PROVE}/f68/motore-b/ (con un LEGGIMI.txt delle prove e delle differenze trovate).`, { label: 'lavoro:motore-b-f68', phase: 'Lavoro', schema: IMPL })

const fe = await fentrissaP
const si = await sitoP
const lavori = [fe, si, ma, mb]
const NOMI = ['fentrissa', 'sito', 'motore-a-rifiniture', 'motore-b-f68']
const res = (i) => lavori[i] ? JSON.stringify(lavori[i]).slice(0, 6000) : 'FALLITO: controlla lo stato dei file'

phase('Collaudo')
const COLLAUDI = [
  { k: 'scummvm', d: ':82', aree: [0, 2, 3], p: `COLLAUDATORE SCUMMVM. Con una copia del binario nuovo: Fentrissa (con NEW di 0 monete che ora non crea nulla), la pergamena dei messaggi nello stile nuovo in italiano («Leggi la carta:», «Usa-», «Fatto» e gli altri), lo stile originale invariato, la finestra di testo e l'aiuto dei tasti ancora giusti in Ultima VI; lo slot «Salvataggio Originale»: si carica il salvataggio originale, NON si puo' sovrascrivere ne' cancellare (prova dal menu di salvataggio di Nuvie, dal dialogo di ScummVM, con le scorciatoie, con l'autosalvataggio), gli altri slot funzionano; e che nulla di prima sia rotto (F6.1-F6.7: carta, canto, agende, comodita', registro, diario in gioco).` },
  { k: 'codice', d: ':83', aree: [2, 3], p: `VERIFICATORE DEL CODICE E DELLA PATCH. Tutte le modifiche a scummvm-it di questo lavoro: casi limite, Martian Dreams e Savage Empire non cambiano (ora davvero), la traduzione dello stile nuovo non rompe lo stile originale, lo slot protetto non blocca altri slot ne' altri giochi, salvataggi di prima che si caricano; la patch su un albero pulito v2.9.0 (si applica, compila senza avvisi nuovi in engines/), ultima.dat coerente con i Lua.` },
  { k: 'sito', d: ':84', aree: [1, 0], p: `VERIFICATORE DEL SITO. Su una copia del sito (php -S) con un browser senza testa: comune.js (agende, testi della regola), statistiche.js (i link al Manuale), il libro Botteghe con Fentrissa corretta, le icone (il liuto nel Diario), nessun errore in console; COMPONENTI.md coerente con le classi vere; controlla_traguardi «tutto torna»; genera_botteghe --controlla; test_u6interp.py verde; il banco del cronista verde.` },
]
const collaudi = await parallel(COLLAUDI.map(v => () => agent(`${REGOLE}

${v.p}
Resoconti dei lavori da collaudare:
${v.aree.map(i => `--- ${NOMI[i]}:\n${res(i)}`).join('\n')}

Display tuo: ${v.d}; cartella di scratch ${SCR}/col-${v.k}. NON modificare file del progetto (puoi lasciare script di prova utili in ${PROVE}/f68/col-${v.k}/). Riporta solo difetti veri e riprodotti, con la prova e la correzione proposta.
RIPRESA: un tuo tentativo precedente e' stato interrotto (riavvio della sessione, oppure letture con Read andate in timeout "PreToolUse hook did not respond"). La tua cartella di scratch e ${PROVE}/f68/col-${v.k}/ possono contenere prove e note gia' fatte: riusale e completa SOLO cio' che manca, ma il collaudo questa volta va portato a termine. Se Read va in timeout, leggi i file con cat/sed -n da Bash e per le schermate usa Read una volta sola sul PNG (o descrivi con strumenti testuali). Prima di tutto controlla di non avere processi tuoi rimasti accesi.`, { label: `collaudo:${v.k}`, phase: 'Collaudo', schema: REV })))

phase('Correzione')
const tutti = collaudi.flatMap((c, i) => (c && c.difetti ? c.difetti.map(d => ({ ...d, da: COLLAUDI[i].k })) : []))
const AREE = [
  { k: 'fentrissa', i: [0], d: ':91', tocca: f => /Fentrissa|botteghe|dialoghi\.po|bug_originali/.test(f) },
  { k: 'sito', i: [1], d: ':92', tocca: f => /web\/|estrai_grafica|COMPONENTI|u6interp|botteghe\.md/.test(f) },
  { k: 'motore', i: [2, 3], d: ':93', tocca: f => true },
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
${x.a.i.map(i => `--- ${NOMI[i]}:\n${res(i)}`).join('\n')}

Per ogni difetto: verificalo tu sul file di oggi; se e' vero correggilo (nei file dei lavori di quest'area) e riprova con la stessa prova del collaudatore; se non e' vero spiega perche'. Se tocchi il motore: compila, ultima.dat se serve, patch rigenerata e provata su un albero pulito. Display tuo: ${x.a.d}; cartella di scratch ${SCR}/fix-${x.a.k}.`, { label: `correzione:${x.a.k}`, phase: 'Correzione', schema: IMPL })))

phase('Chiusura')
const chiusura = await agent(`${REGOLE}

CHIUSURA DELLA F6. (1) La build vera: rifai python3 tools/u6it.py build (SAVEGAME e CONFIG.U6 conservati, md5 confrontati), poi qa.py, roundtrip.py, test_build.py, test_u6interp.py. (2) ScummVM: la patch coincide con git diff v2.9.0, make -n non ricompila nulla, ultima.dat piu' recente dei Lua. (3) Il Manuale: righe_motori_f65.py --scrivi e righe_motori_f67.py --scrivi (le righe dei sorgenti citate), poi le righe nuove o riscritte di motori.json per questo lavoro, poi genera_manuale.py (controlla che cambi solo «motori»). (4) I dati del sito: genera_botteghe.py --controlla, controlla_traguardi.py, il banco del cronista tutto verde. (5) I documenti: Resoconti:
${NOMI.map((x, i) => `--- lavoro ${x}: ${lavori[i] ? (lavori[i].resoconto || '').slice(0, 1500) + ' APERTI: ' + (lavori[i].aperti || []).join(' | ').slice(0, 800) : 'FALLITO'}`).join('\n')}
${COLLAUDI.map((v, i) => `--- collaudo ${v.k}: ${collaudi[i] ? (collaudi[i].difetti || []).length + ' difetti; ' + String(collaudi[i].note).slice(0, 900) : 'FALLITO'}`).join('\n')}
${perArea.map((x, i) => `--- correzione ${x.a.k}: ${correzioni[i] ? (correzioni[i].resoconto || '').slice(0, 1500) + ' APERTI: ' + (correzioni[i].aperti || []).join(' | ').slice(0, 700) : 'FALLITA'}`).join('\n')}
File tuoi: build/ul6 tramite la build, motori.json, manuale.json (rigenerato), i documenti nominati. Restituisci un resoconto per l'utente: cosa e' fatto in tutta la F6 (in breve) e in questo lavoro, cosa resta, cosa va pubblicato sul sito.`, { label: 'chiusura', phase: 'Chiusura', schema: IMPL })

return { lavori, collaudi, correzioni, chiusura }
