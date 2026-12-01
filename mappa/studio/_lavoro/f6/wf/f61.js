export const meta = {
  name: 'f61-matt-rune',
  description: 'F6.1: il silenzio di Matt e le rune restituite (listati, traduzioni, catalogo, indizi, traguardi, cronista, album), con le rifiniture della F6.0 (motori e Manuale, interprete, documenti, messaggi di caricamento di ScummVM); collaudo in ScummVM dal banco di prova, correzioni, chiusura',
  phases: [
    { title: 'Lavoro', detail: 'dialoghi, sito e cronista, quattro rifiniture' },
    { title: 'Collaudo', detail: 'ScummVM, sito, rifiniture' },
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
const L = `${SVM}/devtools/create_ultima/files/ultima6/scripts`
const SCR = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f61'

const REGOLE = `
REGOLE (vincolanti):
- Progetto: ${ROOT} (Ultima VI in italiano, mod per la nostra ScummVM ${SVM}). Progetto della fase: ${PRJ} (decisioni D1-D51 prese l'8/10/2026: TUTTE le consigliate, la (a); D52 e D53 ancora da decidere, servono solo alla F6.5). Ricerche e bozze: ${LAV}/*.md (missioni.md con le Appendici A listati, B traduzioni, C JSON del portale, D cronista) e ${PROVE}/missioni/ (bozze/, json/). ATTENZIONE: le bozze precedono la revisione e la F6.0b: valgono le correzioni di ${PRJ} (§2.2 regole, §2.3 bit, §3.1, §3.2, §4.2-4.3, §8 Revisione).
- Strumenti: ${ROOT}/tools/README.md. Per provare: «python3 tools/u6it.py build --out <cartella in scratch>»; SOLO l'agente DIALOGHI, alla fine e quando tutto e' pronto, rifa' la build vera in build/ul6 (conserva SAVEGAME e CONFIG.U6). Testi nuovi in inglese nei listati di mod/converse, tradotti al «voi» in traduzione/dialoghi.po (glossario traduzione/glossario.md; tools/qa.py traduzione/dialoghi.po; parole chiave nuove di al piu' 4 lettere).
- Cita le fonti con percorso:riga verificate. Una regola di Nuvie va verificata sull'originale prima di farla dire a un dialogo.
- Prove nel gioco: Xvfb tuo sul display indicato, copie in ${SCR}/<tua cartella> (ScummVM: copia del binario ${SVM}/scummvm in scratch, config/savepath/XDG in scratch, --extrapath ${SVM}/dati). Mai ~/.local/share/scummvm in scrittura, mai ~/.config/scummvm, mai build/ul6/SAVEGAME, mai /data/html/u6mappa ne' pubblica.sh; il cronista solo con --sito <copia>. Processi solo tuoi, chiusi alla fine (kill per PID, mai pkill -f). /tmp e' un tmpfs che si svuota a ogni riavvio e ha poco spazio: strumenti e prove che devono restare vanno in ${PROVE}/f61/<tua cartella>; in scratch solo copie usa e getta, da cancellare. Niente commit.
- Scrivi SOLO i file assegnati; per gli altri riporta cosa andrebbe cambiato. Italiano chiaro. Resoconto: fatto, prove con esiti reali, aperti.
`

const IMPL = { type: 'object', properties: { resoconto: { type: 'string' }, file_modificati: { type: 'array', items: { type: 'string' } }, prove_superate: { type: 'boolean' }, aperti: { type: 'array', items: { type: 'string' } } }, required: ['resoconto', 'file_modificati', 'prove_superate', 'aperti'] }
const REV = { type: 'object', properties: { difetti: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, gravita: { type: 'string', enum: ['alta', 'media', 'bassa'] }, titolo: { type: 'string' }, scenario: { type: 'string' }, prova: { type: 'string' }, riprodotto: { type: 'boolean' }, correzione: { type: 'string' } }, required: ['file', 'gravita', 'titolo', 'scenario', 'prova', 'riprodotto', 'correzione'] } }, note: { type: 'string' } }, required: ['difetti', 'note'] }

const LAVORI = [
  { k: 'dialoghi', d: ':71', p: `LAVORO «DIALOGHI DI MATT E DELLE RUNE» (F6.1; ${PRJ} §3.1, §3.2, §2.3, §4.3, roadmap F6.1; D4-D11 tutte (a): catena di Matt a cinque voci Anya, Tiberius, Kenneth, Ariana e la scena; +5 alla scena e +5 al grazie di Anya; musica raccontata; Matt «conosciuto» dopo la scena; +5 alla prima restituzione riuscita della runa; niente Selganor). Scrivi i listati modificati in ${ROOT}/mod/converse/ (A011, A013, A014, A015, A026, A076 e quelli che il progetto aggiornato richiede: controlla i nomi dei file in src/converse) partendo dalle bozze dell'Appendice A di ${LAV}/missioni.md e di ${PROVE}/missioni/bozze/, ma con TUTTE le correzioni della revisione e della F6.0b: le consegne delle rune con la forma DELETE dal portatore, controllo e NEW (non piu' GIVE/HASOBJ ne' la battuta «tiratela fuori»: ${PRJ} §2.2 regola 2 e §3.2), bit come §2.3 (verificali di nuovo su tutti i listati, catalogo, traguardi e Lua), commento in testa a ogni listato. Le 61 voci di traduzione (Appendice B, corrette) in ${ROOT}/traduzione/dialoghi.po. qa.py senza errori nuovi, build --out con la verifica di struttura e il limite di lunghezza, roundtrip.py, e tools/u6interp.py su ogni listato toccato (pagamenti, oggetti, bit, karma una volta sola, rami irraggiungibili). Poi PROVA nel gioco i casi principali in ScummVM (stessi salvataggi). Alla fine, a lavoro finito e provato, rifai la build vera (python3 tools/u6it.py build) e controlla che SAVEGAME sia conservato. File tuoi: i listati di mod/converse della F6.1, traduzione/dialoghi.po (solo le voci della F6.1), build/ul6 tramite la build, ${PROVE}/f61/dialoghi/.` },
  { k: 'sito', d: ':72', p: `LAVORO «SITO E CRONISTA DELLA F6.1» (${PRJ} roadmap F6.1, §3.1-§3.2, D3 (a), D9 (a), D10 (a); bozze nelle Appendici C e D di ${LAV}/missioni.md e in ${PROVE}/missioni/json/). (1) ${ROOT}/mappa/web/dati/catalogo.json: le due missioni nuove (il silenzio di Matt; le rune restituite), il passo otto_rune e i quattro traguardi fatti di bit di dialogo, con «In buone mani» SEGRETO; condizioni sui bit di §2.3 (gli stessi che l'agente DIALOGHI usa nei listati: leggili da ${PRJ} §2.3 e confrontali alla fine con mod/converse). (2) ${ROOT}/mappa/web/dati/indizi.json: otto indizi nuovi a tre livelli, piu' i due ritocchi (con «dove» e «fonte» verificati sui listati e sulle agende). (3) ${ROOT}/mappa/cronista.py: posseduti_n, raccogli_condizioni, g_rune_4 e g_rune_8 come «possedute almeno una volta» (D10 a), --scrivi-generali (vedi Appendice D e i nomi veri nel codice di oggi); nessuna regressione: i banchi delle fasi passate erano in /tmp e sono andati persi, quindi scrivi un banco nuovo e permanente in ${PROVE}/f61/cronista/ che provi le funzioni toccate e le regole storiche piu' importanti (catalogo, passi gia' compiuti, partite unite, rami), con una copia del sito; eseguilo prima e dopo. (4) python3 mappa/strumenti/genera_album.py dopo i bit nuovi (cambiano solo le voci attese?), python3 mappa/strumenti/controlla_traguardi.py «tutto torna» (aggiornando i conteggi dove serve). File tuoi: catalogo.json, indizi.json, album.json (rigenerato), cronista.py, ed eventualmente controlla_traguardi.py e traguardi_verificati.md se i conteggi lo chiedono; ${PROVE}/f61/cronista/. NON pubblicare.` },
  { k: 'rif-manuale', d: ':73', p: `RIFINITURA «MOTORI E MANUALE» (aperti della F6.0). In ${ROOT}/mappa/manuale/motori.json: ritocca la riga «consegne-borsa», la riga «agende-giorno» (la regola d'arrivo misurata: finestra 11x11 caselle attorno all'Avatar; vedi ${PRJ} §3.8 e ${PROVE}/agende/), aggiungi una riga sulla qualita' degli oggetti nei dialoghi (nell'originale conta, in ScummVM no, D52 da decidere) e controlla la riga «lunghezza-dialoghi». In ${ROOT}/mappa/manuale/manuale_uso.json:85 togli il «non collaudato» delle risposte Y/N dell'originale (ora collaudate: ${PROVE}/registri/), dicendo che al «Salvare?» e a «Esci all'originale?» vale solo la Y. Poi rigenera con python3 mappa/strumenti/genera_manuale.py e controlla che in web/dati/manuale.json cambino solo «motori» e la voce d'uso toccata. File tuoi: motori.json, manuale_uso.json, web/dati/manuale.json (rigenerato).` },
  { k: 'rif-interprete', d: ':74', p: `RIFINITURA «INTERPRETE» (aperti della F6.0). RESURRECT nell'originale toglie il corpo anche da una borsa (prova B1); il DELETE dell'oro prende le pile nell'ordine dell'inventario, il corpo raccolto in testa (§3.4-3.5 delle prove). Aggiorna tools/test_u6interp.py (32 prove + le nuove) e la sezione dell'interprete in ${ROOT}/tools/README.md. Verifica su Pridgarm (src/converse/A061_Pridgarm.u6s), Shubin, Papa', Tiberius (resurrezione) con i due motori. File tuoi: tools/u6interp.py, tools/test_u6interp.py, tools/README.md (solo la sezione dell'interprete).` },
  { k: 'rif-documenti', d: ':75', p: `RIFINITURA «DOCUMENTI DI STUDIO» (aperti della F6.0). Allinea, con note brevi e datate (senza riscrivere la storia), i documenti rimasti indietro: ${LAV}/botteghe.md:403-404 (P-B5 fatta: la resurrezione e' gratis anche nell'originale) e :14-25 (l'interprete ora e' in tools/u6interp.py); ${LAV}/missioni.md:247-254 (consegne in borsa provate; forma DELETE); ${ST}/PROGETTO_F5.md:430 (P4 chiusa: nell'originale un compagno caduto non costa karma) e i riferimenti vecchi a kal_lor (PROGETTO_F5.md:680, ${ST}/traguardi.md:423); ${ST}/critica_telemetria.md:284, 343, 345; ${LAV}/critica_fattibilita.md:278, 579 (la T2: la regola d'arrivo misurata); ${LAV}/reazioni.md:317-320 (il builder ora controlla la lunghezza); ${ST}/TELEMETRIA.md:244 e 250 (un caricamento fallito non svuota piu' il mondo ne' cambia caricamenti/nuova/ramo: verifica in ${N}/nuvie.cpp e save/save_game.cpp); ${ST}/COMPONENTI.md:11 (l'oggetto U6.Agenda di comune.js). Verifica ogni frase sul codice prima di scriverla. File tuoi: quelli nominati qui (NON PROGETTO_F6.md, NON tools/README.md, NON i file degli altri lavori).` },
  { k: 'rif-motore', d: ':76', p: `RIFINITURA «MESSAGGI DI CARICAMENTO IN ITALIANO» (aperto del lavoro slot della F6.0b). Il nucleo di ScummVM usa getDesc() invece di getTranslatedDesc() in ${SVM}/engines/engine.cpp:966 (loadGameDialog, il «Carica» del menu di Nuvie) e :755-757 (menu di ScummVM): ne esce «Caricamento salvataggio non riuscito (Path does not exist (Salvataggio Originale: SAVEGAME/OBJLIST))». Correggi perche' il messaggio sia italiano (getTranslatedDesc, o la traduzione nel nostro codice di Nuvie se e' piu' pulito: guarda come la patch traduce gli altri messaggi, misc/translation.cpp e traduzione/scummvm_extra.po), senza rompere gli altri motori. Compila (make -j8, nessun avviso nuovo), rigenera ${ROOT}/tools/scummvm-it.patch (git diff v2.9.0) e provala su un albero pulito (git archive v2.9.0 engines devtools/create_ultima, git apply --check). Prova nel gioco: lo slot «Salvataggio Originale» con un SAVEGAME a cui manca OBJLIST (messaggio italiano, il gioco continua), da riga di comando (--save-slot=1) e dal menu Carica. Aggiorna le tabelle se tocchi scummvm_extra.po (la build --out in scratch le rigenera: copia in build/ul6 solo le tabelle u6it_*.tab, MAI SAVEGAME). File tuoi: ${SVM}/engines/engine.cpp o i file di ${N} che servono, ${SVM}/scummvm (binario), ${ROOT}/tools/scummvm-it.patch, ${ROOT}/traduzione/scummvm_extra.po, le tabelle build/ul6/u6it_*.tab.` },
]

phase('Lavoro')
const lavori = await parallel(LAVORI.map(x => () => agent(`${REGOLE}

${x.p}

Display tuo: ${x.d}; cartella di scratch ${SCR}/${x.k}.`, { label: `lavoro:${x.k}`, phase: 'Lavoro', schema: IMPL })))

const res = (i) => lavori[i] ? JSON.stringify(lavori[i]).slice(0, 7000) : 'FALLITO: controlla lo stato dei file'

phase('Collaudo')
const COLLAUDI = [
  { k: 'scummvm', d: ':82', aree: [0, 1, 5], p: `COLLAUDATORE SCUMMVM DELLA F6.1. Con la ScummVM nuova (copia del binario ${SVM}/scummvm) e GLI STESSI salvataggi del banco caricati dallo slot «Salvataggio Originale» (o salvataggi ScummVM fatti da li'): la catena di Matt e le rune come nell'originale (anche la runa in una borsa, «papa'» con l'accento, il clic su «Ariana» evidenziata), il registro degli eventi e delle conversazioni (scambi, karma, CONV-*.json giusti), il cronista su una copia del sito con lo stato di ScummVM (passi, traguardi, «In buone mani» segreto finche' non scatta), il diario in gioco (J) con le righe nuove. Poi i messaggi di caricamento in italiano (lavoro rif-motore): SAVEGAME senza OBJLIST da slot e da menu, e che il resto (salvataggi ScummVM normali, comodita', registro) non sia rotto. La patch su un albero pulito.` },
  { k: 'sito', d: ':83', aree: [1, 0], p: `VERIFICATORE DEL SITO E DEL CRONISTA DELLA F6.1. Su una copia del sito in scratch (php -S, con un router come le fasi passate) e con il banco del cronista ${PROVE}/f61/cronista/: catalogo e indizi delle due missioni coerenti con i listati veri di mod/converse (bit, parole chiave quotate negli indizi che esistono davvero nel .po, «dove» e ore dalle agende), otto_rune e g_rune_4/g_rune_8 «possedute almeno una volta» anche dopo una consegna, «In buone mani» segreto, spoiler ai tre livelli, Diario/Personaggi/Traguardi senza errori in console, album rigenerato giusto, controlla_traguardi «tutto torna», nessuna regressione nelle regole storiche del cronista (rifai il banco), e le partite gia' avviate (§5.1 del progetto) non perdono nulla.` },
  { k: 'rifiniture', d: ':84', aree: [2, 3, 4], p: `VERIFICATORE DELLE RIFINITURE (motori e Manuale, interprete, documenti). Ogni riga nuova di motori.json e manuale_uso.json vera sul codice e sulle prove, manuale.json rigenerato con i soli cambi attesi; tools/u6interp.py fedele alle prove (qualita', DELETE da borsa, RESURRECT, ordine delle pile d'oro) su Pridgarm, Shubin, Papa', Tiberius, test_u6interp.py tutto ok; le note nei documenti di studio vere e datate.` },
]
const collaudi = await parallel(COLLAUDI.map(v => () => agent(`${REGOLE}

${v.p}
Resoconti dei lavori da collaudare:
${v.aree.map(i => `--- ${LAVORI[i].k}:\n${res(i)}`).join('\n')}

Display tuo: ${v.d}; cartella di scratch ${SCR}/col-${v.k}. NON modificare file del progetto (puoi lasciare script di prova utili in ${PROVE}/f61/col-${v.k}/). Riporta solo difetti veri e riprodotti, con la prova e la correzione proposta.`, { label: `collaudo:${v.k}`, phase: 'Collaudo', schema: REV })))

phase('Correzione')
// i difetti vanno a chi possiede il file: dialoghi (mod/converse, dialoghi.po, build), sito (dati, cronista, album), rifiniture (il resto)
const tutti = collaudi.flatMap((c, i) => (c && c.difetti ? c.difetti.map(d => ({ ...d, da: COLLAUDI[i].k })) : []))
const AREE = [
  { k: 'dialoghi', i: [0], d: ':91', tocca: f => /mod\/converse|dialoghi\.po|build\/ul6|\.u6s/.test(f) },
  { k: 'sito', i: [1], d: ':92', tocca: f => /web\/dati|cronista|album|controlla_traguardi|traguardi_verificati|web\/assets/.test(f) },
  { k: 'rifiniture', i: [2, 3, 4, 5], d: ':93', tocca: f => true },
]
const assegnati = new Set()
const perArea = AREE.map(a => {
  const ds = tutti.filter((d, j) => !assegnati.has(j) && a.tocca(d.file || '') && (assegnati.add(j), true))
  return { a, ds }
}).filter(x => x.ds.length)
const correzioni = await parallel(perArea.map(x => () => agent(`${REGOLE}

CORREZIONE «${x.a.k}». I collaudatori hanno trovato questi difetti nei file della tua area:
${JSON.stringify(x.ds).slice(0, 12000)}
Resoconti dei lavori di quest'area:
${x.a.i.map(i => `--- ${LAVORI[i].k}:\n${res(i)}`).join('\n')}

Per ogni difetto: verificalo tu; se e' vero correggilo (nei file assegnati ai lavori di quest'area) e riprova con la stessa prova del collaudatore, nel motore dove e' stato visto; se non e' vero spiega perche'. Se correggi un listato o il .po, rifai alla fine la build vera (python3 tools/u6it.py build, SAVEGAME conservato) e controlla che le parole chiave e i bit del sito restino coerenti. Display tuo: ${x.a.d}; cartella di scratch ${SCR}/fix-${x.a.k}.`, { label: `correzione:${x.a.k}`, phase: 'Correzione', schema: IMPL })))

phase('Chiusura')
const chiusura = await agent(`${REGOLE}

CHIUSURA F6.1. Aggiorna ${PRJ} (§5.0 stato, roadmap: F6.1 fatta o cosa manca; §3.1-§3.2 con cio' che e' cambiato davvero nell'implementazione; §4 con le prove fatte), ${ROOT}/traduzione/bug_originali.md (la missione incompiuta di Anya «corretta in F6»; le rune), ${ROOT}/mappa/LEGGIMI.md (le missioni nuove, il cronista), ${ROOT}/tools/README.md (sezione Correzioni: i dialoghi della F6.1). Controlla che PROGETTO_F6.md resti coerente con i file veri (bit, nomi dei passi, traguardi). Resoconti:
${LAVORI.map((x, i) => `--- lavoro ${x.k}: ${lavori[i] ? (lavori[i].resoconto || '').slice(0, 1600) + ' APERTI: ' + (lavori[i].aperti || []).join(' | ').slice(0, 900) : 'FALLITO'}`).join('\n')}
${COLLAUDI.map((v, i) => `--- collaudo ${v.k}: ${collaudi[i] ? (collaudi[i].difetti || []).length + ' difetti; ' + String(collaudi[i].note).slice(0, 900) : 'FALLITO'}`).join('\n')}
${perArea.map((x, i) => `--- correzione ${x.a.k}: ${correzioni[i] ? (correzioni[i].resoconto || '').slice(0, 1500) + ' APERTI: ' + (correzioni[i].aperti || []).join(' | ').slice(0, 700) : 'FALLITA'}`).join('\n')}
File tuoi: ${PRJ}, ${ROOT}/traduzione/bug_originali.md, ${ROOT}/mappa/LEGGIMI.md, ${ROOT}/tools/README.md. Restituisci un resoconto per l'utente: cosa e' fatto, cosa resta, cosa va pubblicato sul sito.`, { label: 'chiusura', phase: 'Chiusura', schema: IMPL })

return { lavori, collaudi, correzioni, chiusura }
