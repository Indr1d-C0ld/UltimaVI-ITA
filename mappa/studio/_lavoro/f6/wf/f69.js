export const meta = {
  name: 'f69-rimasti-dopo-f6',
  description: 'Le cose rimaste dopo la F6: backup notturno del progetto e dei dati, NEW di 0 nell interprete, pulsante Salva dello slot Salvataggio Originale; collaudo, correzioni, chiusura',
  phases: [
    { title: 'Lavoro', detail: 'backup, interprete, motore in parallelo' },
    { title: 'Collaudo', detail: 'backup e sicurezza, codice e motore' },
    { title: 'Correzione', detail: 'solo dove ci sono difetti veri' },
    { title: 'Chiusura', detail: 'build se serve, Manuale, documenti' },
  ],
}

const ROOT = '/data/claude/ultima6'
const ST = `${ROOT}/mappa/studio`
const PRJ = `${ST}/PROGETTO_F6.md`
const LAV = `${ST}/_lavoro/f6`
const PROVE = `${LAV}/prove`
const SVM = `${ROOT}/scummvm-it`
const N = `${SVM}/engines/ultima/nuvie`
const SCR = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f69'

const REGOLE = `
REGOLE (vincolanti):
- Progetto: ${ROOT} (Ultima VI in italiano, mod per la nostra ScummVM ${SVM}). F0-F6 fatte e pubblicate; la F6 e' chiusa (${PRJ} §5.0, in fondo l'elenco delle cose rimaste). Questo lavoro fa tre delle cose rimaste, decise dall'utente il 15/10 («procedi pure con tutte»): backup, NEW di 0 nell'interprete, il pulsante Salva dello slot «Salvataggio Originale».
- IL MULTIGIOCATORE E' ACCANTONATO dall'utente (15/10): non scrivere nulla sulla F7 o sul multigiocatore nei documenti, non proporlo, non citarlo. ${ST}/PROGETTO_F7.md e ${ST}/_lavoro/f7/ non si toccano.
- Strumenti: ${ROOT}/tools/README.md (per provare SEMPRE «python3 tools/u6it.py build --out <scratch>»; la build vera in build/ul6 la rifa' solo chi chiude; tools/u6interp.py, qa.py, roundtrip.py, test_build.py, test_u6interp.py). Sito: ${ROOT}/mappa/LEGGIMI.md e il banco del cronista ${PROVE}/f61/cronista/banco_cronista.py (da tenere verde).
- ScummVM: compila con make -j8 in ${SVM} (nessun avviso nuovo), rigenera ${ROOT}/tools/scummvm-it.patch (git diff v2.9.0, file nuovi con git add -N) e provala su un albero pulito. Le righe dei sorgenti citate in ${ROOT}/mappa/manuale/motori.json le riallineano ${PROVE}/f65/registri/righe_motori_f65.py, ${PROVE}/f67/chiusura/righe_motori_f67.py e ${PROVE}/f68/chiusura/righe_motori_f68.py (--scrivi), poi python3 mappa/strumenti/genera_manuale.py: li lancia chi chiude.
- Prove nel gioco: Xvfb tuo sul display indicato, copie in scratch (ScummVM: copia del binario, config/savepath/XDG in scratch, --extrapath ${SVM}/dati). Mai ~/.local/share/scummvm o ~/.config/scummvm in scrittura, mai build/ul6/SAVEGAME, mai /data/html/u6mappa in scrittura ne' pubblica.sh; il cronista solo con --sito <copia>. Processi solo tuoi, chiusi per PID (mai pkill -f). /tmp si svuota a ogni riavvio: cio' che deve restare va in ${PROVE}/f69/<tua cartella>. Niente commit. sudo chiede la password: se serve, scrivi il comando per l'utente, non eseguirlo.
- I file del gioco e i testi Origin (anche i .po) non vanno mai in un luogo pubblico o in un repository. I processi di randolph non si fidano di /data/html/u6mappa/privato/appunti/ (scritta da www-data): niente collegamenti seguiti, O_NOFOLLOW, e un .sqlite scritto da www-data non si apre con sqlite (schema non fidato): si copia come byte.
- Cita le fonti con percorso:riga verificate. Scrivi SOLO i file assegnati. Italiano chiaro e semplice. Resoconto: fatto, prove con esiti reali, aperti.
`

const IMPL = { type: 'object', properties: { resoconto: { type: 'string' }, file_modificati: { type: 'array', items: { type: 'string' } }, prove_superate: { type: 'boolean' }, aperti: { type: 'array', items: { type: 'string' } } }, required: ['resoconto', 'file_modificati', 'prove_superate', 'aperti'] }
const REV = { type: 'object', properties: { difetti: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, gravita: { type: 'string', enum: ['alta', 'media', 'bassa'] }, titolo: { type: 'string' }, scenario: { type: 'string' }, prova: { type: 'string' }, riprodotto: { type: 'boolean' }, correzione: { type: 'string' } }, required: ['file', 'gravita', 'titolo', 'scenario', 'prova', 'riprodotto', 'correzione'] } }, note: { type: 'string' } }, required: ['difetti', 'note'] }

phase('Lavoro')
const backupP = agent(`${REGOLE}
LAVORO «BACKUP NOTTURNO» (scratch ${SCR}/backup; materiale in ${PROVE}/f69/backup/). Oggi NIENTE di questo progetto ha una copia: Fai: uno script ${ROOT}/tools/backup.sh (o .py) che, ogni notte da crontab dell'utente, fa una copia in ~/backup-u6 (0700; e' sullo stesso disco, va detto nei documenti): istantanee giornaliere con rsync --link-dest (o equivalente) con rotazione (es. 14 giornaliere e 8 settimanali; motiva), escludendo cio' che si rifa' (file oggetto e binari di scummvm-it ma tenendo la patch e i sorgenti cambiati; build/ se si rifa' dalla build; cache), MAI seguendo collegamenti simbolici; cronaca.sqlite con l'API di backup di SQLite (e' di randolph, fidato), i .sqlite di www-data copiati come byte con O_NOFOLLOW; un registro e un'uscita diversa da 0 se qualcosa va storto; un lucchetto contro due copie insieme; spazio controllato prima. Poi uno script di ripristino in una cartella NUOVA (mai sopra l'originale) e la prova: un backup vero, il ripristino in scratch, confronto (md5 o diff) col progetto, la build --out dal ripristino che riesce, la patch che si applica. Documenta in ${ROOT}/tools/README.md (sezione nuova «Backup») e in ${ROOT}/mappa/LEGGIMI.md (una riga che rimanda). File tuoi: tools/backup*, il crontab dell'utente, tools/README.md (sezione Backup), mappa/LEGGIMI.md (la riga), ${PROVE}/f69/backup/.`, { label: 'lavoro:backup', phase: 'Lavoro', schema: IMPL })

const interpP = agent(`${REGOLE}
LAVORO «NEW DI 0 NELL'INTERPRETE» (scratch ${SCR}/interprete). Dalla F6.8 la nostra ScummVM non crea una moneta quando un dialogo fa NEW di 0 monete (${N}/core/converse_interpret.cpp, cerca il ramo NEW con la correzione), come l'originale; ${ROOT}/tools/u6interp.py con --motore scummvm la crea ancora (come Nuvie v2.9.0). Allinea l'interprete alla nostra ScummVM (togli la condizione del solo originale nel ramo NEW), aggiorna le prove di verifica() e ${ROOT}/tools/test_u6interp.py (una prova), poi ritocca ${ROOT}/tools/README.md («L'interprete dei listati», il limite noto) e la riga di NEW di 0 in ${ROOT}/traduzione/bug_originali.md. Rifai le prove di Fentrissa con ${PROVE}/f68/fentrissa/prove_interprete.py su una copia (le 27 prove con la moneta in piu' devono tornare esatte) e genera_botteghe.py --controlla (se il listino cambia, NON rigenerarlo: scrivilo negli aperti per chi chiude). File tuoi: tools/u6interp.py, tools/test_u6interp.py, le due righe di README e bug_originali, ${PROVE}/f69/interprete/.`, { label: 'lavoro:interprete', phase: 'Lavoro', schema: IMPL })

const motoreP = agent(`${REGOLE}
LAVORO «IL PULSANTE SALVA DELLO SLOT SALVATAGGIO ORIGINALE» (display :72, scratch ${SCR}/motore). Dalla F6.8 lo slot 1 di Ultima VI in ScummVM, «Salvataggio Originale», e' protetto: nessun salvataggio lo scrive (${N}/nuvie.cpp, saveGameState e quickSave; ${PROVE}/f68/motore-b/LEGGIMI.txt; ${PROVE}/f68/fix-motore/LEGGIMI.txt). Resta un difetto piccolo: se nello slot 1 c'e' un vecchio salvataggio di ScummVM (fatto prima della F6.8), nella finestra a elenco dei salvataggi il pulsante Salva resta acceso (il salvataggio viene comunque rifiutato). La correzione indicata e' in UltimaMetaEngine::querySaveMetaInfos (${SVM}/engines/ultima/metaengine.cpp:231): per Ultima VI, slot 1, marca il descrittore protetto da scrittura e non cancellabile (come fa gia' la F6.8 per lo slot senza file: cerca come), senza toccare gli altri giochi di Ultima (Ultima 8, Martian Dreams, Savage Empire) ne' gli altri slot. Compila, patch rigenerata e provata su un albero pulito; prova nella finestra di salvataggio di ScummVM, a elenco e a griglia, con lo slot 1 vuoto, con un vecchio salvataggio ScummVM e con il SAVEGAME originale; il caricamento dallo slot 1 resta come prima; gli altri slot si salvano e si cancellano. Aggiorna le righe che ne parlano in ${ROOT}/traduzione/bug_originali.md e ${ROOT}/tools/README.md. File tuoi: metaengine.cpp e i file di ${SVM} che servono, ${SVM}/scummvm, la patch, quelle righe, ${PROVE}/f69/motore/ (con LEGGIMI.txt).`, { label: 'lavoro:motore', phase: 'Lavoro', schema: IMPL })

const bk = await backupP
const ip = await interpP
const mo = await motoreP
const lavori = [bk, ip, mo]
const NOMI = ['backup', 'interprete', 'motore']
const res = (i) => lavori[i] ? JSON.stringify(lavori[i]).slice(0, 7000) : 'FALLITO: controlla lo stato dei file'

phase('Collaudo')
const COLLAUDI = [
  { k: 'backup', d: ':81', aree: [0], p: `COLLAUDATORE DEL BACKUP. Su copie in scratch: lancia lo script come lo lancerebbe cron (ambiente minimo, cwd diverso), due volte di seguito (la seconda deve essere veloce e con collegamenti fisici), con lo spazio che manca (simulato), con due copie insieme (lucchetto), con un collegamento simbolico malevolo messo in una COPIA di privato/appunti che punta fuori (non va seguito), con un file non leggibile. Il ripristino in una cartella nuova: completo, uguale, la build --out e la patch funzionano dal ripristino. La rotazione: simula molti giorni con date finte su una cartella di prova (mai su ~/backup-u6 vero). Permessi 0700. Nessun dato del gioco esce dalla macchina.` },
  { k: 'codice', d: ':82', aree: [1, 2], p: `COLLAUDATORE DEL CODICE E DEL MOTORE. (2) Il motore: git diff, casi limite (altri giochi di Ultima, altri slot, slot 1 vuoto/ScummVM/originale), la patch su un albero pulito v2.9.0 (si applica, compila senza avvisi nuovi); nella finestra di ScummVM con una copia del binario: il pulsante Salva spento sullo slot 1 nei due modi di vista, caricamento dallo slot 1, salva e cancella negli altri slot.` },
]
const collaudi = await parallel(COLLAUDI.map(v => () => agent(`${REGOLE}

${v.p}
Resoconti dei lavori da collaudare:
${v.aree.map(i => `--- ${NOMI[i]}:\n${res(i)}`).join('\n')}

Display tuo: ${v.d}; cartella di scratch ${SCR}/col-${v.k}. NON modificare file del progetto (puoi lasciare script di prova utili in ${PROVE}/f69/col-${v.k}/). Riporta solo difetti veri e riprodotti, con la prova e la correzione proposta. Se Read va in timeout, leggi con cat/sed da Bash.`, { label: `collaudo:${v.k}`, phase: 'Collaudo', schema: REV })))

phase('Correzione')
const tutti = collaudi.flatMap((c, i) => (c && c.difetti ? c.difetti.map(d => ({ ...d, da: COLLAUDI[i].k })) : []))
const AREE = [
  { k: 'backup', i: [0], d: ':91', tocca: (f, da) => da === 'backup' || /backup|crontab/.test(f) },
  { k: 'motore', i: [1, 2], d: ':93', tocca: f => true },
]
const assegnati = new Set()
const perArea = AREE.map(a => {
  const ds = tutti.filter((d, j) => !assegnati.has(j) && a.tocca(d.file || '', d.da) && (assegnati.add(j), true))
  return { a, ds }
}).filter(x => x.ds.length)
const correzioni = await parallel(perArea.map(x => () => agent(`${REGOLE}

CORREZIONE «${x.a.k}». I collaudatori hanno trovato questi difetti nei file della tua area:
${JSON.stringify(x.ds).slice(0, 16000)}
Resoconti dei lavori di quest'area:
${x.a.i.map(i => `--- ${NOMI[i]}:\n${res(i)}`).join('\n')}

Per ogni difetto: verificalo tu sul file di oggi; se e' vero correggilo e riprova con la stessa prova del collaudatore; se non e' vero spiega perche'. Motore: compila, patch rigenerata e provata su un albero pulito. Display tuo: ${x.a.d}; cartella di scratch ${SCR}/fix-${x.a.k}.`, { label: `correzione:${x.a.k}`, phase: 'Correzione', schema: IMPL })))

phase('Chiusura')
const chiusura = await agent(`${REGOLE}

CHIUSURA. (2) ScummVM: patch = git diff v2.9.0, make -n non ricompila nulla. (3) Manuale: righe_motori_f65.py, righe_motori_f67.py, righe_motori_f68.py --scrivi, poi genera_manuale.py (cambia solo cio' che deve); controlla_traguardi.py; banco del cronista tutto verde. (4) Il backup: lancia una volta lo script vero e controlla ~/backup-u6 e il registro. (5) Documenti: Resoconti:
${NOMI.map((x, i) => `--- lavoro ${x}: ${lavori[i] ? (lavori[i].resoconto || '').slice(0, 2000) + ' APERTI: ' + (lavori[i].aperti || []).join(' | ').slice(0, 900) : 'FALLITO'}`).join('\n')}
${COLLAUDI.map((v, i) => `--- collaudo ${v.k}: ${collaudi[i] ? (collaudi[i].difetti || []).length + ' difetti; ' + String(collaudi[i].note).slice(0, 1200) : 'FALLITO'}`).join('\n')}
${perArea.map((x, i) => `--- correzione ${x.a.k}: ${correzioni[i] ? (correzioni[i].resoconto || '').slice(0, 2000) + ' APERTI: ' + (correzioni[i].aperti || []).join(' | ').slice(0, 900) : 'FALLITA'}`).join('\n')}
File tuoi: build/ul6 tramite la build, motori.json, manuale.json e i dati del sito rigenerati, i documenti nominati. Restituisci un resoconto per l'utente: che cosa e' fatto, com'e' andata la puntata 2 (in breve, come un racconto), i difetti trovati e corretti, che cosa va pubblicato sul sito (elenco dei file di mappa/web cambiati rispetto a /data/html/u6mappa, confronto in sola lettura), cosa resta.`, { label: 'chiusura', phase: 'Chiusura', schema: IMPL })

return { lavori, collaudi, correzioni, chiusura }
