export const meta = {
  name: 'f67-motore',
  description: 'F6.7: il motore ScummVM (agende col giorno e arrivi come l originale, strumenti, finestra di testo, aiuto dei tasti, vento sotto terra, comodita e purista; la carta di Britannia; il bardo che canta le imprese) con il canto nel cronista; collaudo, correzioni, chiusura',
  phases: [
    { title: 'Lavoro', detail: 'canto nel cronista in parallelo; motore in fila: agende e rifiniture, carta, canto' },
    { title: 'Collaudo', detail: 'ScummVM, cronista, patch e codice' },
    { title: 'Correzione', detail: 'solo dove ci sono difetti veri' },
    { title: 'Chiusura', detail: 'registri, Manuale, documenti, build' },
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
const SCR = '/tmp/claude-1000/-data-claude/0c665520-4fc6-41a0-8f00-409c09282667/scratchpad/f67'

const REGOLE = `
REGOLE (vincolanti):
- Progetto: ${ROOT} (Ultima VI in italiano, mod per la nostra ScummVM ${SVM}). Progetto della fase: ${PRJ} (decisioni prese: TUTTE le consigliate, la (a), D1-D53, piu' le scelte registrate in §7). Fatte e pubblicate: F6.0-F6.5 (stato in ${PRJ} §5.0). Il tuo passo e' la F6.7, IL MOTORE: ${PRJ} §3.6 (il canto), §3.8 (le agende col giorno: regola dell'originale, prove P-B1 e T1-T5, regola d'arrivo misurata: finestra di 11x11 caselle attorno all'Avatar; il caso di Ariana che in ScummVM non arriva alla taverna se il suo posto e' sullo schermo, riga agende-arrivo di motori.json), §3.9 (la carta), §3.10 (i limiti della F5: strumenti, finestra di testo, aiuto dei tasti) e la riga F6.7 della roadmap; decisioni D29 (a), D30 (a), D40 (a), D42 (a), D43 (a), D44 (a: niente carta nell'originale), D45 (a: niente testi del cronista in BOOK.DAT), D46 (a: gli strumenti come l'originale: ogni tasto che non e' una cifra smette di suonare e viene consumato), D47 (a: finestra di testo e aiuto dei tasti corretti), D51 (a: se il file preferenze e' tutto al valore purista, le comodita' nuove nascono spente). Ricerca: ${LAV}/motore.md (carta, canto, gesto, limiti, con le prove P-M5-P-M11), ${LAV}/botteghe.md:370-392 e ${PROVE}/agende/ (dos_arrivo.py, serie 1-7), ${PROVE}/motore/ (prototipi: proto_common.lua).
- ScummVM: ${SVM} e' ScummVM 2.9.0 con la nostra patch (${ROOT}/tools/README.md, sezione ScummVM; comodita' in ${ST}/COMODITA.md, registro e diario in ${ST}/TELEMETRIA.md, il diario in gioco §9). Lua in ${L}, impacchettato in ${SVM}/dati/ultima.dat con python3 tools/ultima_dat.py. Testi nuovi del motore in ${ROOT}/traduzione/scummvm_extra.po (msgctxt motore/gui/scena), tabelle u6it_*.tab scritte dalla build (python3 tools/u6it.py build --out <scratch> per provarle; la build vera in build/ul6 la rifa' solo chi chiude). Compila con make -j8 (nessun avviso nuovo in engines/), rigenera ${ROOT}/tools/scummvm-it.patch (git diff v2.9.0; i file nuovi con git add -N) e provala su un albero pulito. I lavori sul motore vanno IN FILA: lavori sullo stesso albero, uno dopo l'altro; il binario ${SVM}/scummvm lo copi in scratch per provarlo.
- Prove nel gioco: Xvfb tuo sul display indicato, copie in scratch. Mai ~/.local/share/scummvm in scrittura, mai ~/.config/scummvm, mai build/ul6/SAVEGAME, mai /data/html/u6mappa ne' pubblica.sh; il cronista solo con --sito <copia>. Processi solo tuoi, chiusi per PID (mai pkill -f). /tmp e' un tmpfs che si svuota a ogni riavvio: strumenti e prove che devono restare vanno in ${PROVE}/f67/<tua cartella>. Niente commit.
- Un altro lavoro (F6.6, le botteghe) gira IN PARALLELO: tocca mappa/strumenti/genera_botteghe.py, web/dati/botteghe.json e traguardi_nuovi.json, web/manuale.php, assets/manuale.js, assets/app.js, assets/personaggi.js, forse assets/comune.js, controlla_traguardi.py, traguardi_verificati.md, il banco del cronista (gruppo F6.6). NON toccare quei file (salvo la sola costante AGENDA_SCUMMVM_COL_GIORNO di comune.js, indicata sotto). Il banco del cronista ${PROVE}/f61/cronista/banco_cronista.py: aggiungi solo un tuo gruppo F6.7.
- Cita le fonti con percorso:riga verificate. Scrivi SOLO i file assegnati. Italiano chiaro. Resoconto: fatto, prove con esiti reali, aperti.
`

const IMPL = { type: 'object', properties: { resoconto: { type: 'string' }, file_modificati: { type: 'array', items: { type: 'string' } }, prove_superate: { type: 'boolean' }, aperti: { type: 'array', items: { type: 'string' } } }, required: ['resoconto', 'file_modificati', 'prove_superate', 'aperti'] }
const REV = { type: 'object', properties: { difetti: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, gravita: { type: 'string', enum: ['alta', 'media', 'bassa'] }, titolo: { type: 'string' }, scenario: { type: 'string' }, prova: { type: 'string' }, riprodotto: { type: 'boolean' }, correzione: { type: 'string' } }, required: ['file', 'gravita', 'titolo', 'scenario', 'prova', 'riprodotto', 'correzione'] } }, note: { type: 'string' } }, required: ['difetti', 'note'] }

phase('Lavoro')
const cantoCronistaP = agent(`${REGOLE}

LAVORO «IL CANTO NEL CRONISTA». Nel cronista (${ROOT}/mappa/cronista.py): la scelta delle imprese da cantare (le righe del diario di quel giorno di gioco o dall'ultimo canto: missioni, traguardi, reazioni, battaglie, viaggi; le regole: niente spoiler, niente ripetizioni, priorita'), i modelli di strofa in italiano (endecasillabi o versi semplici, rime facili, voce del bardo della compagnia: Iolo se c'e', altrimenti il primo musicista), il file privato/canto_bivacco.txt scritto come diario_gioco.txt (atomico, 640, ISO-8859-1 con le sole accentate che il font sa stampare, righe di al piu' 17 colonne per la pergamena dei messaggi), la riga della Cronaca e il tipo «canto» nel Diario (${ROOT}/mappa/web/assets/diario.js, con il suo filtro). Specifica per il motore in ${ST}/TELEMETRIA.md §10 nuovo (dove, codifica, quando lo si legge, cosa fare se manca: il motore fa come oggi, «suona una melodia»). File tuoi: mappa/cronista.py (solo il canto), mappa/web/assets/diario.js (solo il tipo canto), ${ST}/TELEMETRIA.md (§10), il banco (gruppo F6.7), ${PROVE}/f67/canto-cronista/.`, { label: 'lavoro:canto-cronista', phase: 'Lavoro', schema: IMPL })

const m1 = await agent(`${REGOLE}

LAVORO MOTORE 1 «AGENDE E RIFINITURE» (display :71; scratch ${SCR}/m1). (a) D40: le agende col giorno della settimana in ScummVM con la regola dell'originale (a ogni cambio d'ora valgono solo le voci di quell'ora con giorno 0 o con il giorno di oggi; se non ce n'e' nessuna il personaggio resta dove si trova), scritta NUOVA (non riattivare il codice commentato di ${N}/actors/actor.cpp:1290-1350), anche al caricamento quando ScummVM ricostruisce la posizione dall'agenda; e la regola d'arrivo dell'originale (meta fuori dalla finestra di 11x11: il personaggio ci viene messo poco dopo l'ora; meta dentro: fa la strada; un personaggio lontano con la meta sullo schermo NON deve restare fermo come oggi: ${L}/u6/actor.lua actor_update_all, il caso di Ariana in ${PRJ} §3.1/§3.8). Collaudo dei sette giorni: giorni 1-7 alle ore 0, 12, 19, 20 per i sette PNG con voci legate al giorno (100, 133-137, 180), il cambio a mezzanotte, un caricamento, e Ariana che arriva alla taverna con la compagnia che la aspetta. Poi metti a true la costante AGENDA_SCUMMVM_COL_GIORNO in ${ROOT}/mappa/web/assets/comune.js (unica riga che tocchi nel sito). (b) D46: nel modo strumento ogni tasto che non e' una cifra smette di suonare e viene consumato, come l'originale (${N}/usecode/u6_usecode.cpp play_instrument; ${N}/core/events.cpp handleSDL_KEYDOWN in KEYINPUT_MODE). (c) D47: la finestra di testo (use_text_gumps) blocca l'ingresso mentre e' aperta, come il menu di gioco, e Invio/PagGiu' girano pagina, PagSu indietro, Inizio/Fine (${N}/views/scroll_widget_gump.cpp, scroll_view_gump.cpp, keybinding); l'aiuto dei tasti (buildKeyHelp nella nostra patch) con «Giu'», «Inizio», «Fine» e tutti i tasti di ogni comando. (d) Il vento sotto terra: nell'originale e' calmo; in ScummVM Weather::load (${N}/core/weather.cpp:58-68) metta NUVIE_DIR_NONE quando la compagnia e' in un sotterraneo. (e) D51: le comodita' nuove (mappa_mondo e canto_bardo, che arriveranno nei lavori dopo; preparale nel meccanismo) nascono spente se il file preferenze e' tutto al valore purista (${N}/misc/comforts.cpp:108-120, 156-162, 246-270). (f) Il commento di match_quality in ${N}/core/converse_interpret.cpp nomini anche i quattro maestri d'ascia (Arty, Peer, Trebor, Fentrissa: GIVE 149 con la qualita' da una tabella DATA), senza cambiare il numero di righe se possibile. Compila, ultima.dat se tocchi il Lua, patch rigenerata e provata su un albero pulito; prova tutto nel gioco. File tuoi: i file di ${N} e ${L} che servono, ${SVM}/scummvm e dati/ultima.dat, ${ROOT}/tools/scummvm-it.patch, ${ROOT}/traduzione/scummvm_extra.po (voci nuove), la costante di comune.js, ${PROVE}/f67/m1/.`, { label: 'lavoro:m1-agende-rifiniture', phase: 'Lavoro', schema: IMPL })

const m2 = await agent(`${REGOLE}

LAVORO MOTORE 2 «LA CARTA DI BRITANNIA» (display :72; scratch ${SCR}/m2). RIPRESA (14/10/2026): un tuo primo tentativo e' stato interrotto dal limite d'uso. Il lavoro 1 e' finito e ha rigenerato tools/scummvm-it.patch: le differenze fra «git diff v2.9.0» e quella patch sono il tuo tentativo a meta': guardale, tieni cio' che e' giusto, completa o rifai. Il lavoro precedente sullo stesso albero (agende e rifiniture) ha fatto:
---
${m1 ? JSON.stringify(m1).slice(0, 4000) : 'FALLITO: controlla lo stato dei sorgenti con git diff'}
---
D42 (a): la carta si apre col tasto W (verifica che sia libero e coerente con la mappa dei tasti e l'aiuto) e usando la sfera di cristallo (la sfera oggi mostra coordinate: ${PRJ} §3.9, ${LAV}/motore.md parte sulla carta, il controllo della pergamena in has_usecode ${L}/u6/usecode.lua:68-74), come comodita' «mappa_mondo» che rispetta la purista (D51); D43 (a): l'immagine e' WORLDMAP.BMP del gioco (Origin, mai usata), con la posizione della compagnia (il colore del mirino: prova nello stile nuovo e in quello originale, P del §4.2); D44 (a): niente carta nell'originale; D45 (a): niente BOOK.DAT. Voce nel menu Comodita' e in ${ST}/COMODITA.md (riga, chiave, purista, prove), aiuto dei tasti, testi in scummvm_extra.po. Compila, ultima.dat se tocchi il Lua, patch rigenerata e provata su un albero pulito; prova nel gioco: W e la sfera in superficie e nei sotterranei (che cosa mostra la carta sotto terra? decidi la cosa piu' fedele e dillo), nei due stili, purista spenta e accesa, nessun tasto rubato ad altro. File tuoi: i file di ${N} e ${L} che servono, il binario e ultima.dat, la patch, scummvm_extra.po (voci nuove), ${ST}/COMODITA.md (solo la carta), ${PROVE}/f67/m2/.`, { label: 'lavoro:m2-carta', phase: 'Lavoro', schema: IMPL })

const cc = await cantoCronistaP

const m3 = await agent(`${REGOLE}

LAVORO MOTORE 3 «IL BARDO CANTA» (display :73; scratch ${SCR}/m3). RIPRESA (14/10/2026): un primo tentativo e' stato interrotto dal limite d'uso; se trovi nei sorgenti modifiche che non sono dei lavori 1 e 2, sono tue: tieni cio' che e' giusto, completa o rifai. I lavori precedenti sullo stesso albero:
--- agende e rifiniture:
${m1 ? JSON.stringify(m1).slice(0, 2500) : 'FALLITO'}
--- carta:
${m2 ? JSON.stringify(m2).slice(0, 2500) : 'FALLITO'}
--- il canto nel cronista (il formato del file e' in ${ST}/TELEMETRIA.md §10):
${cc ? JSON.stringify(cc).slice(0, 3500) : 'FALLITO: leggi TELEMETRIA.md §10 se esiste, altrimenti definisci tu il formato e dillo'}
---
D29 (a), D30 (a): al bivacco, al posto di «suona una melodia» (${N}/core/timed_event.cpp vicino a 816, il primo musicista della compagnia; testo in traduzione/scummvm.po), il bardo canta la strofa che il cronista ha scritto in privato/canto_bivacco.txt (stesso percorso del diario in gioco: U6_DIARIO/U6_LIVE_STATE/U6_TELEMETRIA, ${N}/misc/journal.cpp), stampata nella pergamena dei messaggi come i libri; se il file manca o e' vecchio (gia' cantato), fa come oggi. Comodita' «canto_bardo» che rispetta la purista (D51): spenta, come oggi. Voce nel menu Comodita' e in ${ST}/COMODITA.md, testi in scummvm_extra.po. Compila, patch rigenerata e provata su un albero pulito; prova nel gioco: bivacco con Iolo e senza, con compagnie di 4 e di 8, nomi lunghi dei luoghi (§4.2), file mancante, purista; il cronista su una copia del sito che scrive la strofa e la riga della Cronaca. File tuoi: i file di ${N} e ${L} che servono, il binario e ultima.dat, la patch, scummvm_extra.po (voci nuove), ${ST}/COMODITA.md (solo il canto), ${PROVE}/f67/m3/.`, { label: 'lavoro:m3-canto', phase: 'Lavoro', schema: IMPL })

const lavori = [cc, m1, m2, m3]
const NOMI = ['canto-cronista', 'm1-agende-rifiniture', 'm2-carta', 'm3-canto']
const res = (i) => lavori[i] ? JSON.stringify(lavori[i]).slice(0, 6000) : 'FALLITO: controlla lo stato dei file'

phase('Collaudo')
const COLLAUDI = [
  { k: 'scummvm', d: ':81', aree: [1, 2, 3, 0], p: `COLLAUDATORE SCUMMVM DELLA F6.7. Con una copia del binario nuovo e salvataggi del banco: le agende nei sette giorni (zingari, Mandrake, Thindle, Taynith; Ariana che arriva alla taverna con la compagnia che la aspetta; un caricamento), gli strumenti (lettere, frecce, Invio chiudono senza effetti; le cifre suonano), la finestra di testo con use_text_gumps (libro lungo e diario: frecce, PagSu/PagGiu', Invio, Esc, rotella), l'aiuto dei tasti, il vento sotto terra, la carta (W e sfera, due stili, superficie e sotterranei), il canto al bivacco (con e senza Iolo, file mancante), il menu Comodita' (le chiavi nuove, la purista: un file preferenze tutto purista di prima della F6.7 resta purista), e che nulla di prima sia rotto (registro, diario in gioco J, conversazioni, F6.1-F6.5).` },
  { k: 'codice', d: ':83', aree: [1, 2, 3], p: `VERIFICATORE DEL CODICE E DELLA PATCH. Leggi tutte le modifiche della F6.7 a scummvm-it: casi limite, regressioni per gli altri giochi del motore Nuvie (Martian Dreams, Savage Empire non devono cambiare), salvataggi di prima che si caricano, comodita' con file preferenze vecchi; la patch su un albero pulito v2.9.0 (si applica, compila senza avvisi nuovi in engines/), ultima.dat coerente con i Lua.` },
]
const collaudi = await parallel(COLLAUDI.map(v => () => agent(`${REGOLE}

${v.p}
Resoconti dei lavori da collaudare:
${v.aree.map(i => `--- ${NOMI[i]}:\n${res(i)}`).join('\n')}

Display tuo: ${v.d}; cartella di scratch ${SCR}/col-${v.k}. NON modificare file del progetto (puoi lasciare script di prova utili in ${PROVE}/f67/col-${v.k}/). Riporta solo difetti veri e riprodotti, con la prova e la correzione proposta.`, { label: `collaudo:${v.k}`, phase: 'Collaudo', schema: REV })))

phase('Correzione')
const tutti = collaudi.flatMap((c, i) => (c && c.difetti ? c.difetti.map(d => ({ ...d, da: COLLAUDI[i].k })) : []))
const AREE = [
  { k: 'cronista', i: [0], d: ':91', tocca: f => /cronista|diario\.js|TELEMETRIA|banco/.test(f) },
  { k: 'motore', i: [1, 2, 3], d: ':92', tocca: f => true },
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

Per ogni difetto: verificalo tu; se e' vero correggilo (nei file dei lavori di quest'area) e riprova con la stessa prova del collaudatore; se non e' vero spiega perche'. Se tocchi il motore: compila, ultima.dat se serve, patch rigenerata e provata su un albero pulito. Display tuo: ${x.a.d}; cartella di scratch ${SCR}/fix-${x.a.k}.`, { label: `correzione:${x.a.k}`, phase: 'Correzione', schema: IMPL })))

phase('Chiusura')
const chiusura = await agent(`${REGOLE}

CHIUSURA F6.7. Controlla che la patch coincida con git diff v2.9.0, che il binario sia aggiornato (make -n non ricompila nulla) e che ultima.dat sia piu' recente dei Lua; se scummvm_extra.po o scummvm.po sono cambiati, rifai la build vera (python3 tools/u6it.py build; SAVEGAME e CONFIG.U6 conservati, md5 confrontati) perche' le tabelle u6it_*.tab entrino in build/ul6, e controlla qa.py, roundtrip.py, test_build.py, il banco del cronista. Aggiorna ${ROOT}/mappa/manuale/motori.json (righe agende-giorno, agende-arrivo, strumenti, e righe nuove per la finestra di testo, la carta, il canto, il vento sotto terra) e rigenera con python3 mappa/strumenti/genera_manuale.py (cambia solo «motori»: la F6.6 potrebbe aver toccato altro del Manuale, controlla prima con un confronto); ${ST}/COMODITA.md e ${ST}/TELEMETRIA.md se i lavori non li hanno completati; ${PRJ} (solo le parti della F6.7: §3.6, §3.8 parte ScummVM, §3.9, §3.10, §3.11, §4, §5.0 e la riga F6.7 della roadmap: la F6.6 gira in parallelo e aggiorna le sue); ${ROOT}/traduzione/bug_originali.md (strumenti, finestra di testo, vento, agende in ScummVM: corretti); ${ROOT}/mappa/LEGGIMI.md (il canto, la carta, le agende in ScummVM); ${ROOT}/tools/README.md (sezione ScummVM: cosa fa la patch ora). Resoconti:
${NOMI.map((x, i) => `--- lavoro ${x}: ${lavori[i] ? (lavori[i].resoconto || '').slice(0, 1500) + ' APERTI: ' + (lavori[i].aperti || []).join(' | ').slice(0, 800) : 'FALLITO'}`).join('\n')}
${COLLAUDI.map((v, i) => `--- collaudo ${v.k}: ${collaudi[i] ? (collaudi[i].difetti || []).length + ' difetti; ' + String(collaudi[i].note).slice(0, 900) : 'FALLITO'}`).join('\n')}
${perArea.map((x, i) => `--- correzione ${x.a.k}: ${correzioni[i] ? (correzioni[i].resoconto || '').slice(0, 1500) + ' APERTI: ' + (correzioni[i].aperti || []).join(' | ').slice(0, 700) : 'FALLITA'}`).join('\n')}
File tuoi: motori.json, manuale.json (rigenerato), COMODITA.md, TELEMETRIA.md, ${PRJ} (parti della F6.7), bug_originali.md, LEGGIMI.md, tools/README.md, build/ul6 tramite la build. Restituisci un resoconto per l'utente: cosa e' fatto, cosa resta, cosa va pubblicato sul sito.`, { label: 'chiusura', phase: 'Chiusura', schema: IMPL })

return { lavori, collaudi, correzioni, chiusura }
