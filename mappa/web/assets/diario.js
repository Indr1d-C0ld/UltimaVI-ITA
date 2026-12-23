/* Diario: cronaca in tempo reale (api.php?azione=cronaca), missioni con avanzamento, statistiche,
   pannello delle partite (api.php?azione=partite) con le richieste "nuova", "unisci", "dividi da qui"
   (api.php?azione=partita_richiesta) che il cronista applica al suo giro. Quanto si vede delle missioni lo decide il
   livello di spoiler globale (D19, U6.spoiler() di comune.js, scelto nelle Preferenze).
   L'aspetto (PROGETTO_F5.md 5.5): la cronaca e' la finestra dei messaggi del gioco, una riga per evento con la
   tessera del suo tipo (tabella del 5.3) e i nomi di luoghi e persone come parole chiave collegate alla Mappa;
   le missioni stanno nei cartigli, i filtri sono pulsanti del gioco.
   F5.6: «Cosa fare adesso» (proposta 18) con gli indizi di dati/indizi.json e lo stato dal vivo (evento u6:vivo di
   cielo.js), e le carte dei resoconti di sessione con i bollettini delle battaglie (api.php?azione=resoconto).
   F6.2: le righe 'reazione' (il mondo si accorge di te, PROGETTO_F6.md §3.3): il cronista le scrive quando un
   personaggio ti dice una reazione (rif l'id di dati/reazioni.json); qui hanno il loro filtro «Voci», il nome di chi
   parla come parola chiave e, sotto, la sua battuta.
   F6.7: le righe 'canto' (il canto al bivacco, PROGETTO_F6.md §3.6, studio/TELEMETRIA.md §10): il cronista le scrive
   quando il bardo della compagnia canta le imprese al bivacco («Al bivacco Iolo canta: «v1 /
   v2 / v3»», rif il numero del bardo); qui hanno il loro filtro «Canti», il bardo come parola chiave e, sotto, i versi
   uno per riga. */
(function () {
  'use strict';
  var U6 = window.U6, el = U6.el, esc = U6.esc;

  // tipo -> [nome del filtro, tessera, famiglia del pulsante] (PROGETTO_F5.md 5.3, eventi del diario). La tessera 0
  // vuol dire un segno che non e' una tessera: il sigillo d'oro con l'ankh per i traguardi (l'oro 36 come testo
  // sulla pergamena non si legge, 5.3), un glifo gargoyle di U6 Rune per la lingua. Il karma prende la runa
  // dell'Onesta' (872): nel gioco cala soprattutto rubando e mentendo; l'ankh e' gia' dei Traguardi.
  // Le famiglie seguono la barra dei comandi: salmone i verbi del gioco, magenta la compagnia, blu la magia e il
  // libro, rosso il combattimento, grigio il salvataggio.
  var TIPI = {
    sessione: ['Sessioni', 890, 'salmone'], luogo: ['Arrivi', 614, 'salmone'], livello: ['Profondità', 630, 'salmone'],
    incontro: ['Incontri', 402, 'salmone'], compagnia: ['Compagnia', 384, 'magenta'],
    livello_personaggio: ['Crescita', 527, 'magenta'], karma: ['Karma', 872, 'magenta'], oggetto: ['Oggetti', 623, 'salmone'],
    quest: ['Missioni', 691, 'salmone'], traguardo: ['Traguardi', 0, 'magenta'], morte: ['Cadute', 892, 'rosso'],
    finale: ['Finale', 570, 'blu'], veicolo: ['Viaggi', 688, 'salmone'], viaggio: ['Portali', 605, 'blu'],
    gargoyle: ['Lingue', 0, 'blu'], partita: ['Partita', 409, 'grigio'],
    // le righe nuove della F5 (5.5): compaiono da sole quando il cronista comincia a scriverle
    record: ['Record', 527, 'magenta'], schermata: ['Schermate', 678, 'blu'],
    // F5.6: il resoconto di una sessione (rif 'sessione:ID'), una pagina di diario: il libro rosso 690
    resoconto: ['Resoconti', 690, 'blu'],
    // F6.2: una reazione (rif l'id di dati/reazioni.json): il mondo si accorge di te. «Guarda», l'occhio della barra dei
    // comandi (403, gia' nel foglio ridotto con i pulsanti): un verbo del gioco, come «Parla» per gli incontri
    reazione: ['Voci', 403, 'salmone'],
    // F6.7: il canto al bivacco (rif il numero del bardo): il liuto (697), lo strumento di Iolo; magenta come la
    // compagnia, perche' canta un compagno. La tessera e' in ICONE['diario'] di strumenti/estrai_grafica.py (fra le
    // AGGIUNTE, F6.8): sta nel foglio ridotto icone.png anche senza il traguardo che la usa
    canto: ['Canti', 697, 'magenta'],
    // onda 3 (dal cronista, campo.md 4): «Tornate al salvataggio delle 9:04 del 4 luglio 161.», a ogni caricamento che
    // riporta indietro; la tessera dei «Tratti annullati» degli Annali (879)
    ramo: ['Rami', 879, 'grigio'],
    // onda 4 (mappa/storia.py): «Si chiude un capitolo: Le otto rune.», rif 'capitolo/strade'; il libro nero col segnalibro
    capitolo: ['Capitoli', 568, 'blu']
  };
  var TESSERA_IGNOTA = 691;       // un tipo che il diario non conosce ancora: la pergamena
  var PORTALE_ROSSO = 603;        // il portale rosso della Sfera (il lunare, blu, e' la 605 di TIPI)
  // il glifo gargoyle: in U6 Rune le minuscole sono l'alfabeto gargoyle (qui voluto: non passa per U6.rune())
  var GLIFO_GARGOYLE = 'g';
  var PAGINA = 2000;       // eventi per richiesta: una cronaca lunga arriva a pezzi ('limite' di api.php)
  var catalogo = { quest: [], traguardi: [] };
  // i livelli di spoiler globali (D19), con i nomi del pannello Preferenze; spoilerScritto: quello gia' spiegato
  // sopra le missioni (-1: nessuno)
  var NOMI_SPOILER = ['Nessuno', 'Prudente', 'Tutto'], spoilerScritto = -1;
  // la pagina Statistiche c'e' (la sua voce e' nella barra dei comandi): le righe dei record vi rimandano all'albo
  var conStatistiche = !!document.querySelector('a[href="statistiche.php"]');
  // e l'Archivio: le righe delle schermate (tipo 'schermata', rif 'schermata:ID' scritto da archivio.py) vi aprono il
  // visore della loro schermata (archivio.php#schermata=ID)
  var conArchivio = !!document.querySelector('a[href="archivio.php"]');
  // luoghi.json e personaggi.json per le parole chiave: luoghi per nome inglese ('rif' dell'evento 'luogo'),
  // persone per numero ('rif' di incontri, compagnia, cadute e livelli)
  var luoghi = [], perEn = {}, persone = {};
  // F6.2: le reazioni di dati/reazioni.json per id ('rif' delle righe 'reazione'): chi parla e la battuta
  var reazioni = {};
  var partita = null, partite = [], eventi = [], passi = [], traguardi = [], spunte = [], rivelati = {}, ultimoId = 0,
    filtri = U6.leggi('diario.filtri', {}), annotati = {}, inVolo = {};
  // onda 3: gli eventi per id (il menu delle azioni, le annotazioni); le righe annullate dai caricamenti (api.php,
  // 'annullate': il cronista puo' annullarne di vecchie, o riprenderle, quando l'albero dei rami cambia), e se nasconderle
  var perId = {}, annullateNote = {}, nascondiAnnullate = U6.leggi('diario.annullate', false) === true;
  // onda 3 (codice-onda2.md 9): la cronaca si disegna a pagine di MOSTRA righe, dalla piu' recente; «Mostra le righe
  // precedenti» ne aggiunge altre. Con 60.000 righe disegnarle tutte chiedeva minuti
  var MOSTRA = 300, mostrate = MOSTRA;
  // i traguardi di carriera (le righe con partita 0 della cronaca, 'traguardi_carriera' di api.php): valgono per tutte
  // le partite, ma la riga «Traguardo sbloccato» sta nel diario della partita in cui sono scattati, con rif = id
  var diCarriera = {};
  // senza una scelta dal selettore il diario segue la partita giocata per ultima (nuovo Avatar, nuovo inizio)
  var sceltaManuale = false, opzioni = '';
  // un cambio di partita apre una generazione nuova; dentro una generazione vale solo la risposta
  // alla richiesta piu' recente fra quelle arrivate (le risposte possono arrivare in ordine sparso).
  // inCorso: quando e' partito il giro ancora in volo (0 se nessuno)
  var generazione = 0, chieste = 0, applicata = 0, inCorso = 0;
  var APPESA = 30000;      // un giro senza risposta da tanto non blocca piu' i successivi
  // firme delle sezioni gia' disegnate: il giro periodico ridisegna solo quello che e' cambiato,
  // cosi' una selezione nel testo o il fuoco da tastiera non spariscono ogni 5 secondi
  var firme = {};
  // onda 2: capitoli, voci di taverna, quasi fatti, missioni ferme e strade diverse (assets/diario_extra.js, che si
  // crea in fondo con U6.DiarioExtra; senza quel file il diario resta com'era)
  var extra = null;

  // --- «Cosa fare adesso» (proposta 18) e resoconti (F5.6) -------------------------------------------------------
  // indizi: dati/indizi.json, { "quest/passo": { dove: { luogo, x, y, z, png, ore }, indizi: [vago, chiaro,
  // esplicito], fonte } } (lo scrivono gli agenti degli indizi). statoIndizi: 'attesa', 'pronti' o 'assenti' (il file
  // non c'e' o non si legge: il pannello lo dice e mostra lo stesso le missioni aperte)
  var indizi = {}, statoIndizi = 'attesa';
  // l'ultima risposta di api.php?azione=vivo: la chiede il diario all'apertura, poi arriva ogni 20 secondi con
  // l'evento u6:vivo di cielo.js
  var vivo = null;
  // con «Prudente» il secondo indizio di un passo si chiede col pulsante: il browser ricorda quelli chiesti
  var chiariti = U6.leggi('diario.indizi', {});
  if (!chiariti || typeof chiariti !== 'object') chiariti = {};
  var VICINO = 32;          // passi (caselle, anche in diagonale): «qui vicino», circa tre schermate del gioco
  var QUI = 5;              // passi: «qui», dentro la finestra del gioco (11x11 caselle intorno all'Avatar)
  var AL_POSTO = 8;         // passi: una persona a quest'ora e' «al suo posto» se la sua agenda la mette cosi' vicino
  var DORME = 0x91;         // il lavoro «dorme» delle agende (u6_actor.cpp, get_worktype_string)
  // come personaggi.js (e il cronista): il recinto del fossato del castello, che vale prima delle zone, e le zone dei
  // luoghi di luoghi.json, 80 caselle per le dodici citta' e 20 per gli altri luoghi
  var CASTELLO = 'Castello di Lord British', RECINTO = { x0: 281, y0: 336, x1: 333, y1: 391, z: 0 };
  var CITTA_EN = ['Britain', 'Trinsic', 'Yew', 'Minoc', 'Moonglow', 'Jhelom', 'Skara Brae', 'New Magincia',
    "Buc's Den", 'Cove', 'Paws', "Serpent's Hold"];
  var ZONA_CITTA = 80, ZONA_LUOGO = 20;
  var LIVELLI = ['in superficie', 'nei sotterranei, livello 1', 'nei sotterranei, livello 2', 'nei sotterranei, livello 3',
    'nei sotterranei, livello 4', 'nella Terra dei Gargoyle'];
  // le otto direzioni da est in senso orario (la y del gioco cresce verso sud)
  var DIREZIONI = ['est', 'sud-est', 'sud', 'sud-ovest', 'ovest', 'nord-ovest', 'nord', 'nord-est'];
  // le tessere del pannello: «Parla» per chi e' al suo posto, il sestante per i luoghi vicini, la pergamena delle
  // missioni per i prossimi passi (tutte nel foglio ridotto: gruppo 'diario' di estrai_grafica.py)
  var T_PERSONA = 402, T_LUOGO = 614, T_PASSO = 691;
  // resoconti: il contenuto gia' letto (sessione -> html) e quali carte sono aperte (sessione -> true/false; senza
  // voce, aperta solo la piu' recente)
  var resoconti = {}, apertiResoconti = {}, inLettura = {};
  // «Non ancora cominciate» (con «Tutto») aperta o chiusa: resta com'e' quando il pannello si ridisegna
  var nuoveAperte = U6.leggi('diario.non_cominciate', false) === true;
  var T_BATTAGLIA = 400;    // «Attacca», per i bollettini delle battaglie

  // --- partite: stato del pannello
  // da dove viene una partita (campo 'origine' dell'impronta che scrive il cronista)
  var ORIGINI = {
    prima: 'riconosciuta dal cronista alla prima vista',
    nuovo_inizio: 'nuovo inizio: il gioco è ripartito dal 4 luglio 161',
    incompatibile: 'separata automaticamente: stesso nome, ma ritratto diverso o persone conosciute troppo diverse da quelle delle altre partite con quel nome',
    richiesta: 'creata da voi («da adesso è una partita nuova»)',
    divisione: 'divisa da un\'altra partita («dividi da qui»)',
    migrata: 'registrata prima delle impronte: ricostruita da nome e data d\'inizio'
  };
  // i ritratti fra cui si sceglie l'Avatar (PORTRAIT.Z): assets/u6/ritratti/avatar-0.png ... avatar-11.png,
  // estratti da strumenti/estrai_grafica.py; il numero e' quello di Portrait::get_avatar_portrait_num()
  var RITRATTI_AVATAR = 12;
  var CONTROLLO = 3000;    // con una richiesta in attesa, ogni quanto si guarda se il cronista l'ha applicata
  var RINFRESCO = 30000;   // a pannello aperto, ogni quanto si aggiornano i conteggi delle partite
  var elenco = { partite: [], unite: [], richieste: [] }, inAttesa = {};
  // come per la cronaca: vale la risposta alla richiesta piu' recente fra quelle arrivate
  var chiesteElenco = 0, applicataElenco = 0, lettoElenco = 0, controllo = 0, firmaElenco = '', chiaveElenco = null;
  var modulo = null;       // la richiesta che il modulo di conferma sta per mandare

  function cambiato(k, v) {
    v = JSON.stringify(v);
    if (firme[k] === v) return false;
    firme[k] = v;
    return true;
  }

  // riscrive un contenitore e rimette il fuoco sul controllo equivalente, se il fuoco era li' dentro
  function riscrivi(id, html) {
    var box = el(id), a = document.activeElement, cerca = '';
    if (a && a !== box && box.contains(a)) {
      ['chiave', 'id', 'tipo'].some(function (k) {
        var v = a.getAttribute('data-' + k);
        if (v === null) return false;
        v = '[data-' + k + '="' + CSS.escape(v) + '"]';
        cerca = 'a' + v + ', button' + v + ', input' + v;
        return true;
      });
    }
    box.innerHTML = html;
    var b = cerca && box.querySelector(cerca);
    if (b) b.focus();
  }

  function giorno(iso) {
    var d = new Date(iso);
    return d.toLocaleDateString('it-IT', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  }

  function visibile(e, q) {
    if (ancoraEvento && e.id === ancoraEvento.id) return true;      // la riga dell'ancora si vede anche se filtri o ricerca la nasconderebbero
    if (nascondiAnnullate && annullateNote[e.id]) return false;
    return filtri[e.tipo] !== false && (!q || U6.normalizza(e.testo).indexOf(q) >= 0);
  }

  // --- l'ancora #evento=ID ----------------------------------------------------------------------------
  // Gli Annali (statistiche.php: i segni del karma) portano a diario.php#evento=ID, la riga del diario di quel momento.
  // Il diario si apre sulla partita di quella riga (api.php cronaca con 'evento': la partita la sceglie l'evento, e il
  // diario resta li' come dopo una scelta a mano), la riga si disegna anche se i filtri o la ricerca la nasconderebbero
  // e, disegnata, torna in vista al centro, segnata col filo della voce scelta (--fuoco, 09) sul fondo delle righe
  // evidenziate (--carta-2), e col fuoco. L'ancora si legge all'apertura e a ogni cambio dell'indirizzo; una riga che
  // non c'e' piu' lascia il diario com'e'.
  var ancoraEvento = null;      // { id, cercata: la partita della riga e' gia' stata chiesta, mostrata }
  function leggiAncora() {
    var m = /^#evento=([1-9]\d{0,17})$/.exec(location.hash || '');
    ancoraEvento = m ? { id: +m[1], cercata: false, mostrata: false } : null;
    return ancoraEvento;
  }
  function mostraAncora() {
    if (!ancoraEvento || ancoraEvento.mostrata) return;
    var li = el('cronaca').querySelector('li.evento[data-id="' + ancoraEvento.id + '"]');
    if (!li) return;
    ancoraEvento.mostrata = true;
    li.setAttribute('tabindex', '-1');
    li.style.boxShadow = 'inset calc(2 * var(--px)) 0 0 var(--fuoco)';
    li.style.backgroundColor = 'var(--carta-2)';
    li.scrollIntoView({ block: 'center' });
    li.focus({ preventScroll: true });
  }
  // un'ancora nuova: la riga e' gia' fra quelle caricate, o il diario passa alla sua partita
  function vaiAllAncora() {
    if (!leggiAncora()) return Promise.resolve();
    if (eventi.some(function (e) { return e.id === ancoraEvento.id; })) {
      ancoraEvento.cercata = true;
      disegnaCronaca();
      mostraAncora();
      return Promise.resolve();
    }
    generazione++;
    partita = null;
    ultimoId = 0;
    eventi = [];
    firme = {};
    return aggiorna(true);
  }

  function ricerca() { return U6.normalizza(el('cerca-eventi').value.trim()); }

  // --- il segno di un tipo di evento ------------------------------------------------------------------
  // una tessera del foglio ridotto, o il sigillo dei traguardi, o il glifo gargoyle; e (facoltativo) l'evento, per
  // il portale rosso. Sempre decorativo: il nome del tipo lo dice il titolo di chi lo contiene
  function segnoTipo(tipo, e) {
    if (tipo === 'traguardo') return '<span class="sigillo-ankh" aria-hidden="true"></span>';
    if (tipo === 'gargoyle') return '<span class="glifo-gargoyle" aria-hidden="true">' + GLIFO_GARGOYLE + '</span>';
    var n = TIPI[tipo] ? TIPI[tipo][1] : TESSERA_IGNOTA;
    if (tipo === 'viaggio' && e && /rosso/i.test(e.testo)) n = PORTALE_ROSSO;   // T_ROSSO del cronista
    // il record e' lo scudo della crescita con il sigillo d'oro in un angolo (5.3)
    if (tipo === 'record') return '<span class="con-sigillo" aria-hidden="true">' + U6.tesseraHtml(n) + '</span>';
    return U6.tesseraHtml(n);
  }

  // --- parole chiave: i nomi di luoghi e persone di una riga, collegati alla Mappa -----------------------
  // Il testo delle righe lo scrive il cronista; 'rif' dice quale luogo o persona e' (cronista.py, evento()).
  // La Mappa oggi legge solo le coordinate nell'ancora (#livello/zoom/x/y); ?luogo= e ?png= dicono chi e',
  // per quando la Mappa sapra' aprirne la scheda.

  // la prima occorrenza di 'nome' in 't' (da 'da' in poi) come parola intera: 'Ed' non si trova dentro 'Credi'
  function trova(t, nome, da) {
    if (!nome) return -1;
    var i = t.indexOf(nome, da || 0), lettera = /[\p{L}\d]/u;
    while (i >= 0) {
      if (!(i > 0 && lettera.test(t.charAt(i - 1))) && !lettera.test(t.charAt(i + nome.length))) return i;
      i = t.indexOf(nome, i + 1);
    }
    return -1;
  }

  function ancora(z, zoom, x, y) { return '#' + z + '/' + zoom + '/' + x + '/' + y; }

  function hrefLuogo(l) {
    return 'index.php?luogo=' + encodeURIComponent(l.en) + ancora(l.z, 5, l.x, l.y);
  }

  // dove stava la persona: con l'Avatar, se la riga ha la posizione (l'ha conosciuta li', o e' della compagnia);
  // se no dove la mette la sua agenda all'ora e al giorno di gioco dell'evento
  // (U6.Agenda di comune.js, come la Mappa e i Personaggi), se no a casa
  function hrefPersona(n, p, e) {
    var pos = { x: p.x, y: p.y, z: p.z };
    if (e.z != null) pos = { x: e.x, y: e.y, z: e.z };
    else if (p.agenda && p.agenda.length) {
      var d = U6.Agenda.dove(p, U6.Agenda.quando({ data: e.gioco, ora: e.gioco }));
      pos = { x: d.x, y: d.y, z: d.z };
    }
    return 'index.php?png=' + n + ancora(pos.z, 6, pos.x, pos.y);
  }

  // il nome del luogo dentro la frase: "a Britain", "al Codex" (il nome e' "Il Codex": si cerca anche senza articolo)
  function nomeLuogo(t, l, da) {
    var nomi = [l.nome, String(l.nome).replace(/^(Il|Lo|La|I|Gli|Le) |^L'/, '')];
    for (var i = 0; i < nomi.length; i++) {
      var j = trova(t, nomi[i], da);
      if (j >= 0) return [j, j + nomi[i].length];
    }
    return null;
  }

  // [inizio, fine, href, titolo] per ogni parola chiave di una riga
  function paroleChiave(e) {
    var t = String(e.testo), voci = [], r;
    var metti = function (da, a, href, nome) { voci.push([da, a, href, nome + ' sulla Mappa']); };
    if (e.tipo === 'luogo' && e.rif != null && perEn[e.rif]) {
      r = nomeLuogo(t, perEn[e.rif]);
      if (r) metti(r[0], r[1], hrefLuogo(perEn[e.rif]), t.slice(r[0], r[1]));
    }
    var chi = ['incontro', 'compagnia', 'morte', 'livello_personaggio'].indexOf(e.tipo) >= 0 && /^\d+$/.test(String(e.rif)) ?
      +e.rif : null;
    // F6.2: la reazione dice chi parla in dati/reazioni.json (la riga comincia col suo nome)
    if (e.tipo === 'reazione' && e.rif != null && reazioni[e.rif] && typeof reazioni[e.rif].npc === 'number') chi = reazioni[e.rif].npc;
    // F6.7: il canto dice il bardo nel rif («Al bivacco Iolo canta:»: il nome e' nella testa della riga)
    if (e.tipo === 'canto' && /^\d+$/.test(String(e.rif))) chi = +e.rif;
    if (chi !== null && persone[chi]) {
      var p = persone[chi], nome = p.nome || p.tipo, i = trova(t, nome, e.tipo === 'incontro' ? t.indexOf(' ') : 0);
      // compagnia, cadute e livelli usano il nome che ha nel gioco (l'Avatar ha quello del giocatore): e' in testa
      var m = /^(.+?) (?:si unisce alla|lascia la|torna in vita|cade in battaglia|sale al livello)/.exec(t);
      if (i < 0 && m && e.tipo !== 'incontro') { i = 0; nome = m[1]; }
      if (i >= 0) metti(i, i + nome.length, hrefPersona(chi, p, e), nome);
    }
    // "Conosci Nystul a Britain.": anche il luogo in coda (la zona in cui l'Avatar si trovava)
    // onda 4: il titolo del capitolo porta al suo racconto, nel pannello «La storia» in cima
    if (e.tipo === 'capitolo' && !annullateNote[e.id]) {
      r = /^Si chiude un capitolo: (.+?)(?: \(già compiuto prima del diario\))?\.?$/.exec(t);
      if (r) voci.push([t.indexOf(r[1]), t.indexOf(r[1]) + r[1].length, '#storia-' + String(e.rif).split('/')[0], 'Il racconto di questo capitolo']);
    }
    if (e.tipo === 'incontro') {
      luoghi.some(function (l) {
        var coda = ' ' + (l.arrivo || 'a ' + l.nome) + '.';
        if (t.length <= coda.length || t.slice(-coda.length) !== coda) return false;
        r = nomeLuogo(t, l, t.length - coda.length);
        if (r) metti(r[0], r[1], hrefLuogo(l), t.slice(r[0], r[1]));
        return true;
      });
    }
    voci.sort(function (a, b) { return a[0] - b[0]; });
    return voci;
  }

  // il testo della riga con le parole chiave come collegamenti (tutto il resto passa per esc())
  function testoEvento(e) {
    var t = String(e.testo), html = '', da = 0;
    paroleChiave(e).forEach(function (v, k) {
      if (v[0] < da) return;                                   // sovrapposta alla precedente
      html += esc(t.slice(da, v[0])) + '<a class="parola-chiave" href="' + esc(v[2]) + '" title="' + esc(v[3]) +
        '" data-chiave="parola:' + e.id + ':' + k + '">' + esc(t.slice(v[0], v[1])) + '</a>';
      da = v[1];
    });
    return html + esc(t.slice(da));
  }

  // la data di Britannia come la riga di data del gioco ("7-04-0161 08:19") con l'etichetta «in Britannia» (onda 3,
  // sito.md difetto 9: accanto all'ora reale, ognuna dice che cos'e'), per esteso nel suggerimento e per chi legge con
  // la sintesi vocale (D16, come la testata)
  function dataBritannia(gioco) {
    var d = gioco ? String(gioco).split(' ') : [];
    if (d.length !== 2) return '';
    var esteso = U6.dataGioco(d[0], d[1]);
    return '<span class="data-gioco" title="' + esc('In Britannia: ' + esteso) + '"><span class="etichetta-data">in Britannia</span> ' +
      '<span aria-hidden="true">' + esc(d[0] + ' ' + d[1]) + '</span><span class="nascosto">' + esc(esteso) + '</span></span>';
  }
  function dataRealeEvento(e) {
    var ora = U6.dataReale(e.reale).split(', ')[1] || '';
    return ora ? '<span class="data-reale" title="' + esc('Ora reale: ' + U6.dataReale(e.reale)) + '"><span class="etichetta-data">reale</span> ' +
      esc(ora) + '</span>' : '';
  }

  // la riga di un traguardo di carriera lo dice dopo le date, come un terzo blocco che va a capo intero: il traguardo
  // non e' di questa partita sola, e non si sposta con «dividi da qui» (si sposta solo la riga)
  function carrieraEvento(e) {
    if (e.tipo !== 'traguardo' || e.rif == null || !diCarriera[e.rif]) return '';
    return ' <span class="di-carriera" title="Traguardo di carriera: vale una volta sola, per tutte le partite">per tutte le partite' +
      '<span class="nascosto"> (traguardo di carriera: vale una volta sola)</span></span>';
  }

  // Onda 3 (sito.md difetto 2, proposta 3): sotto il testo una sola riga grigia, con la data in Britannia e l'ora reale
  // (ognuna con la sua etichetta), «per tutte le partite» o «un'altra strada» dove servono, la nota se c'e', e il
  // pulsante delle azioni in alto a destra (tre punti disegnati a pixel, diario.css), che apre il menu della riga
  // (azioniEvento: sulla mappa, fra i traguardi, nell'archivio, annota, dividi da qui). Prima i comandi erano una seconda riga, grande quanto il testo, su ogni evento. Una riga annullata
  // (eventi.annullata del cronista: un tratto di gioco cancellato da un caricamento) e' grigia, con il suo bollo
  function rigaEvento(e) {
    var t = TIPI[e.tipo] || ['Altro'], canto = partiCanto(e), annullata = !!annullateNote[e.id];
    var nota = annotati[e.id] ? ' <a class="nota-evento" href="quaderno.php#appunto=' + esc(String(annotati[e.id])) + '" data-chiave="nota:' +
      e.id + '">la nota</a>' : '';
    var date = '<div class="date-evento"><span class="quando-evento">' + dataBritannia(e.gioco) + (e.gioco ? ' · ' : '') + dataRealeEvento(e) +
      '</span>' + carrieraEvento(e) + (extra ? extra.segnoEvento(e) : '') +
      (annullata ? ' <span class="bollo" title="Un tratto di gioco che un caricamento ha annullato">annullata</span>' : '') + nota + '</div>' +
      '<button type="button" class="come-link apri-azioni" aria-haspopup="menu" aria-expanded="false" data-evento="' + e.id +
      '" data-chiave="azioni:' + e.id + '" title="Azioni" aria-label="' + esc('Azioni: «' + e.testo + '»') + '"></button>';
    return '<li class="evento evento-' + esc(e.tipo) + (extra ? extra.classeEvento(e) : '') + (annullata ? ' evento-annullato' : '') +
      '" data-id="' + e.id + '">' +
      '<span class="icona-evento" title="' + esc(t[0]) + '" aria-hidden="true">' + segnoTipo(e.tipo, e) + '</span>' +
      '<div class="corpo-evento">' + (e.tipo === 'resoconto' ? cartaResoconto(e) :
        '<div class="testo-evento messaggi">' + testoEvento(canto ? testaCanto(e, canto) : e) + '</div>' + battutaReazione(e) +
        strofaCanto(canto)) + date + '</div></li>';
  }
  // le voci del menu di una riga: [html] di collegamenti e pulsanti (role menuitem)
  function azioniEvento(e) {
    var v = [], voce = function (href, testo, chiave) {
      return '<a role="menuitem" href="' + esc(href) + '" data-chiave="' + esc(chiave) + '">' + esc(testo) + '</a>';
    };
    if (e.z != null) v.push(voce('index.php#' + e.z + '/6/' + e.x + '/' + e.y, 'Sulla Mappa', 'mappa:' + e.id));
    // un record di sempre battuto (riga 'record', rif = il record): l'albo dei record e' il riquadro 'record' degli Annali
    if (e.tipo === 'record' && conStatistiche) v.push(voce('statistiche.php#riquadro-record', 'Fra i record degli Annali', 'albo:' + e.id));
    // un traguardo sbloccato (rif = l'id): la sua carta nella pagina Traguardi (onda 1, D13)
    if (e.tipo === 'traguardo' && e.rif != null && /^[A-Za-z0-9_.:-]+$/.test(String(e.rif))) {
      v.push(voce('traguardi.php#t=' + encodeURIComponent(String(e.rif)), 'Fra i Traguardi', 'traguardo:' + e.id));
    }
    var scatto = e.tipo === 'schermata' && conArchivio && /^schermata:([1-9]\d{0,17})$/.exec(String(e.rif));
    if (scatto) v.push(voce('archivio.php#schermata=' + scatto[1], 'Nell\'Archivio', 'archivio:' + e.id));
    v.push('<button type="button" role="menuitem" class="annota" data-id="' + e.id + '" data-chiave="annota:' + e.id + '">' +
      (annotati[e.id] ? 'Apri la nota nel Quaderno' : 'Annota nel Quaderno') + '</button>');
    // dal primo evento non si divide: la partita resterebbe vuota (lo rifiuterebbe anche api.php)
    if (eventi.length && e.id !== eventi[0].id) {
      v.push('<button type="button" role="menuitem" class="dividi stacco" data-evento="' + e.id + '" data-chiave="dividi:' + e.id +
        '">Dividi la partita…</button>');
    }
    return v;
  }
  // il menu (uno solo, per tutte le righe): si apre sotto il pulsante «azioni», a pixel interi; Esc o un clic fuori lo
  // chiudono e il fuoco torna al pulsante; le frecce passano da una voce all'altra
  var menuAperto = null;
  function menuAzioni() {
    var m = el('menu-azioni');
    if (m) return m;
    m = document.createElement('div');
    m.id = 'menu-azioni';
    m.className = 'menu-tendina';
    m.setAttribute('role', 'menu');
    m.hidden = true;
    document.body.appendChild(m);
    m.addEventListener('keydown', function (e) {
      var voci = Array.prototype.slice.call(m.querySelectorAll('[role="menuitem"]')), i = voci.indexOf(document.activeElement);
      if (e.key === 'Escape') { e.preventDefault(); chiudiMenu(true); }
      else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        voci[(i + (e.key === 'ArrowDown' ? 1 : voci.length - 1)) % voci.length].focus();
      } else if (e.key === 'Tab') chiudiMenu(false);
    });
    m.addEventListener('click', function (e) {
      var d = e.target.closest('button.dividi'), a = e.target.closest('button.annota');
      if (d) { chiudiMenu(false); if (partita) apriModulo({ azione: 'dividi', partita: partita, evento: +d.dataset.evento }); }
      else if (a) { chiudiMenu(false); annota(a.dataset.id); }
      else if (e.target.closest('a')) chiudiMenu(false);
    });
    document.addEventListener('click', function (e) {
      if (menuAperto && !m.contains(e.target) && e.target !== menuAperto) chiudiMenu(false);
    });
    window.addEventListener('resize', function () { chiudiMenu(false); });
    return m;
  }
  function chiudiMenu(rimetti) {
    var m = el('menu-azioni'), b = menuAperto;
    if (!m || !b) return;
    menuAperto = null;
    m.hidden = true;
    b.setAttribute('aria-expanded', 'false');
    if (rimetti && b.isConnected) b.focus();
  }
  function apriMenu(b) {
    var id = +b.dataset.evento, ev = perId[id];
    if (!ev) return;
    if (menuAperto === b) { chiudiMenu(true); return; }
    chiudiMenu(false);
    var m = menuAzioni(), px = U6.pixel(), d = window.devicePixelRatio || 1;
    m.innerHTML = azioniEvento(ev).join('');
    m.hidden = false;
    var r = b.getBoundingClientRect(), mr = m.getBoundingClientRect();
    var x = Math.min(r.left, window.innerWidth - mr.width - 2 * px), y = r.bottom + px;
    if (y + mr.height > window.innerHeight - 2 * px) y = r.top - mr.height - px;
    m.style.left = Math.round(Math.max(0, x) * d) / d + 'px';
    m.style.top = Math.round(Math.max(0, y) * d) / d + 'px';
    menuAperto = b;
    b.setAttribute('aria-expanded', 'true');
    var primo = m.querySelector('[role="menuitem"]');
    if (primo) primo.focus();
  }

  // F6.7: la riga di un canto al bivacco, «Al bivacco Iolo canta: «v1 / v2 / v3»», divisa nella testa e nei versi;
  // null per le altre righe (e per un testo che non ha quella forma, che si mostra com'e')
  function partiCanto(e) {
    var t = String(e.testo), i = t.indexOf(': «');
    if (e.tipo !== 'canto' || i < 0 || t.slice(-1) !== '»') return null;
    return { testa: t.slice(0, i + 1), versi: t.slice(i + 3, -1).split(' / ') };
  }
  // la testa come una riga a se' (le parole chiave si cercano solo li': il bardo)
  function testaCanto(e, canto) {
    return { id: e.id, tipo: e.tipo, rif: e.rif, testo: canto.testa };
  }
  // sotto la testa i versi, uno per riga, come li canta il bardo (nel gioco vanno a capo a 17 colonne)
  function strofaCanto(canto) {
    if (!canto) return '';
    return '<blockquote class="strofa-canto">' + canto.versi.map(esc).join('<br>') + '</blockquote>';
  }
  // F6.2: sotto la riga di una reazione, cio' che il personaggio ha detto (la battuta di dati/reazioni.json: la riga
  // c'e' solo se l'hai sentita, quindi non anticipa nulla)
  function battutaReazione(e) {
    var r = e.tipo === 'reazione' && e.rif != null ? reazioni[e.rif] : null;
    if (!r || typeof r.battuta !== 'string' || !r.battuta) return '';
    return '<blockquote class="battuta-reazione">' + esc(r.battuta) + '</blockquote>';
  }

  // --- le carte dei resoconti (F5.6) -------------------------------------------------------------------------------
  // La riga 'resoconto' la scrive il cronista alla chiusura di una sessione (rif 'sessione:ID'); il resoconto intero,
  // con i bollettini delle battaglie, lo da' api.php?azione=resoconto&sessione=ID. La carta della riga piu' recente
  // si apre da sola, le altre col pulsante: il contenuto si chiede una volta e resta qui.
  function sessioneDi(e) {
    var m = /^sessione:([1-9]\d{0,17})$/.exec(String(e.rif == null ? '' : e.rif));
    return m ? m[1] : null;
  }
  function ultimoResoconto() {
    for (var i = eventi.length - 1; i >= 0; i--) if (eventi[i].tipo === 'resoconto' && sessioneDi(eventi[i])) return eventi[i].id;
    return null;
  }
  // la carta piu' recente si apre da sola, e resta aperta anche quando ne arriva una nuova
  function resocontoAperto(e) {
    var s = sessioneDi(e);
    if (!s) return false;
    if (apertiResoconti[s] === undefined && e.id === ultimoResoconto()) apertiResoconti[s] = true;
    return apertiResoconti[s] === true;
  }
  function cartaResoconto(e) {
    var s = sessioneDi(e), aperta = resocontoAperto(e), id = 'resoconto-' + e.id;
    var corpo = s && aperta ? (resoconti[s] || '<p class="caricamento"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>') : '';
    if (s && aperta && !resoconti[s]) setTimeout(function () { leggiResoconto(s); }, 0);
    // la riga del cronista comincia con «Resoconto della sessione:», che e' gia' il titolo della carta
    var riga = String(e.testo).replace(/^Resoconto della sessione:\s*/, '');
    return '<article class="scheda carta-resoconto" aria-label="' + esc('Resoconto della sessione: ' + riga) + '">' +
      '<h3 class="titolo-resoconto">Resoconto della sessione</h3>' +
      '<div class="testo-evento messaggi">' + esc(U6.maiuscola(riga)) + '</div>' +
      (s ? '<p class="apri-resoconto-riga"><button type="button" class="come-link apri-resoconto" data-sessione="' + s +
        '" data-chiave="resoconto:' + e.id + '" aria-expanded="' + aperta + '" aria-controls="' + id + '">' +
        (aperta ? 'chiudi il resoconto' : 'leggi il resoconto e i bollettini') + '</button></p>' +
        '<div id="' + id + '" class="dentro-resoconto" data-sessione="' + s + '"' + (aperta ? '' : ' hidden') + '>' + corpo + '</div>' : '') +
      '</article>';
  }

  // il testo del cronista, in paragrafi (una riga vuota li separa; un a capo singolo resta un a capo)
  function paragrafi(t) {
    return String(t || '').trim().split(/\n\s*\n/).filter(Boolean).map(function (p) {
      return '<p>' + esc(p.trim()).replace(/\n/g, '<br>') + '</p>';
    }).join('');
  }

  // un bollettino di dati.battaglie (aggregati.py, Resoconto.bollettino: id, testo, esito, luogo, x, y, z, gioco, …):
  // il racconto del cronista, che dice gia' dove, quando, contro chi e com'e' finita, e il posto sulla Mappa
  function htmlBollettino(b) {
    var testo = b && typeof b === 'object' ? b.testo : b;
    if (typeof testo !== 'string' || !testo.trim()) return '';
    var mappa = b && typeof b === 'object' && numero(b.x) && numero(b.y) ?
      ' <a href="' + esc(aMappa(numero(b.z) ? b.z : 0, 6, b.x, b.y)) + '">sulla Mappa</a>' : '';
    return '<li class="bollettino">' + U6.tesseraHtml(T_BATTAGLIA) + '<div class="testo-bollettino"><p>' + esc(testo.trim()) + mappa +
      '</p></div></li>';
  }

  // MAX_BOLLETTINI di aggregati.py: i bollettini che il testo del resoconto riporta (gli altri: «E altre N battaglie.»)
  var MAX_BOLLETTINI = 30;
  // la risposta di api.php?azione=resoconto: { resoconto: { sessione, partita, testo, dati } | null, tabella }. Il testo
  // del cronista e' il resoconto in un paragrafo e poi, un paragrafo ciascuno, i bollettini delle battaglie; i
  // bollettini sono anche in dati.battaglie, con il posto: con quelli si scrivono a parte, e dal testo si tolgono
  function htmlResoconto(x) {
    var dati = x.dati;
    if (typeof dati === 'string') { try { dati = JSON.parse(dati); } catch (err) { dati = null; } }
    if (!dati || typeof dati !== 'object') dati = {};
    var boll = Array.isArray(dati.battaglie) ? dati.battaglie : [];
    var doppi = {};
    boll.forEach(function (b) { if (b && typeof b.testo === 'string') doppi[b.testo.trim()] = true; });
    var racconto = String(x.testo || '').split(/\n\s*\n/).map(function (p) { return p.trim(); }).filter(function (p) {
      return p && !(boll.length && (doppi[p] || /^E altre \d+ battaglie\.$/.test(p)));
    }).join('\n\n');
    var html = racconto ? '<div class="racconto-resoconto">' + paragrafi(racconto) + '</div>' : '';
    var voci = boll.slice(0, MAX_BOLLETTINI).map(htmlBollettino).filter(Boolean);
    if (voci.length) {
      html += '<h4 class="titolo-bollettini">' + (boll.length === 1 ? 'Il bollettino della battaglia' : 'I bollettini delle battaglie') +
        '</h4><ol class="bollettini">' + voci.join('') + '</ol>' + (boll.length > MAX_BOLLETTINI ?
        '<p class="nota-grigia altre-battaglie">' + (boll.length - MAX_BOLLETTINI === 1 ? 'E un\'altra battaglia.' :
          'E altre ' + (boll.length - MAX_BOLLETTINI) + ' battaglie.') + '</p>' : '');
    }
    return html || '<p class="vuoto">Il resoconto di questa sessione è vuoto.</p>';
  }

  function leggiResoconto(s) {
    if (inLettura[s] || resoconti[s]) return;
    inLettura[s] = true;
    U6.api('resoconto', null, { sessione: s }).then(function (r) {
      if (!r || r.errore) throw new Error(r && r.errore || 'risposta vuota');
      var x = r.resoconto;
      // non ancora scritto (o una cronaca senza la tabella): non si ricorda, alla prossima apertura si riprova
      if (!x || typeof x !== 'object') {
        mostraResoconto(s, '<p class="vuoto">' + (r.tabella === false ? 'La cronaca non ha ancora i resoconti delle sessioni: li scrive un cronista più recente (<code>./avvia.sh</code> aggiornato).' :
          'Il cronista non ha ancora scritto il resoconto di questa sessione.') + '</p>');
        return;
      }
      resoconti[s] = htmlResoconto(x);
    }).catch(function (err) {
      // non si ricorda: alla prossima apertura si riprova
      mostraResoconto(s, '<p class="vuoto">Il resoconto non si è potuto leggere' + (err && err.message ? ': ' + esc(err.message) : '') +
        '. Riprovate chiudendo e riaprendo la carta.</p>');
    }).then(function () {
      delete inLettura[s];
      if (resoconti[s]) mostraResoconto(s, resoconti[s]);
    });
  }
  function mostraResoconto(s, html) {
    el('cronaca').querySelectorAll('.dentro-resoconto[data-sessione="' + s + '"]').forEach(function (d) {
      if (!d.hidden) d.innerHTML = html;
    });
  }
  function apriResoconto(b) {
    var s = b.dataset.sessione, d = el(b.getAttribute('aria-controls')), apri = b.getAttribute('aria-expanded') !== 'true';
    if (!d) return;
    apertiResoconti[s] = apri;
    b.setAttribute('aria-expanded', String(apri));
    b.textContent = apri ? 'chiudi il resoconto' : 'leggi il resoconto e i bollettini';
    d.hidden = !apri;
    if (!apri) return;
    if (resoconti[s]) d.innerHTML = resoconti[s];
    else { d.innerHTML = '<p class="caricamento"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>'; leggiResoconto(s); }
  }

  // eventi dal piu' recente, ognuno sotto l'intestazione del suo giorno reale
  function htmlEventi(lista) {
    if (extra && extra.conCapitoli()) return extra.htmlCapitoli(lista, rigaEvento, giorno);   // onda 2: i capitoli
    var html = [], ultimoGiorno = '';
    lista.forEach(function (e) {
      var g = giorno(e.reale);
      if (g !== ultimoGiorno) { html.push('<li class="giorno-reale">' + esc(g) + '</li>'); ultimoGiorno = g; }
      html.push(rigaEvento(e));
    });
    return html.join('');
  }

  var attesaConta = 0, contaDetta = '';
  function disegnaCronaca() {
    var q = ricerca(), vis = eventi.filter(function (e) { return visibile(e, q); });
    // a pagine: le MOSTRA (o piu') righe piu' recenti; la riga dell'ancora, se e' piu' indietro, allarga la pagina
    if (ancoraEvento && !ancoraEvento.mostrata) {
      for (var i = 0; i < vis.length; i++) if (vis[i].id === ancoraEvento.id) { mostrate = Math.max(mostrate, vis.length - i + 20); break; }
    }
    var parte = vis.length > mostrate ? vis.slice(vis.length - mostrate) : vis, resto = vis.length - parte.length;
    var altre = resto ? '<li class="altre-righe"><button type="button" class="mostra-altre" data-chiave="altre-righe">' +
      'Mostra le righe precedenti</button> <span class="nota-grigia">' + (resto === 1 ? 'ne resta 1' : 'ne restano ' + resto) + '</span></li>' : '';
    // la cronaca vuota perche' niente risponde alla ricerca (o ai filtri) lo dice, invece di dire che non c'e' niente
    riscrivi('cronaca', (htmlEventi(parte.slice().reverse()) + altre) ||
      (eventi.length ? '<li class="vuoto">Nessun evento risponde alla ricerca o ai filtri scelti.</li>' :
      '<li class="vuoto">Ancora nessun evento. Avviate il gioco con <code>./avvia.sh</code>: il cronista annota tutto da solo.</li>'));
    // onda 1, D18: con una ricerca, quanti eventi rispondono, detto una volta quando la scrittura si ferma
    clearTimeout(attesaConta);
    var testo = q ? (vis.length === 1 ? '1 evento' : vis.length + ' eventi') + ' su ' + eventi.length : '';
    attesaConta = setTimeout(function () {
      if (testo === contaDetta) return;
      contaDetta = testo;
      el('conta-ricerca').textContent = testo;
    }, 700);
  }

  // eventi arrivati col giro periodico: vanno in cima senza riscrivere le righe gia' presenti
  function aggiungiEventi(nuovi) {
    var q = ricerca(), lista = el('cronaca');
    var vis = nuovi.filter(function (e) { return visibile(e, q); }).reverse();
    if (!vis.length) return;
    mostrate += vis.length;                          // la pagina cresce con le righe nuove: le vecchie restano dove sono
    // onda 2: un capitolo nuovo o un titolo che cambia; onda 3 (codice-onda2.md 9): si rifa' solo la testa del capitolo
    // in cima e si aggiungono le righe che mancano, senza riscrivere la cronaca (e perdere selezione e posizione)
    if (extra && extra.conCapitoli()) { if (!extra.aggiungi(lista, vis, rigaEvento, giorno)) disegnaCronaca(); return; }
    var cima = lista.firstElementChild;
    if (!cima || !cima.classList.contains('giorno-reale')) { disegnaCronaca(); return; }   // lista vuota o avviso
    // il piu' vecchio dei nuovi e' dello stesso giorno della cima: l'intestazione si rifa' sopra di lui
    if (cima.textContent === giorno(vis[vis.length - 1].reale)) cima.remove();
    lista.insertAdjacentHTML('afterbegin', htmlEventi(vis));
  }

  // i filtri sono pulsanti del gioco, uno per tipo presente: premuto (riga blu sotto) il tipo si vede
  function statoFiltro(b, k) {
    var acceso = filtri[k] !== false;
    b.classList.toggle('attivo', acceso);
    b.setAttribute('aria-pressed', String(acceso));
  }

  // Onda 1, D1: il filtro «Sessioni» conta le sessioni come la scheda in cima, cioe' le righe che le aprono (come
  // cronista.py, APRE_SESSIONE), non anche quelle che le chiudono
  // onda 3: le righe del cronista al «voi» («Riprendete il viaggio», «Cominciate il viaggio») e quelle di prima
  var APRE_SESSIONE = /^(Comincia(te)?|Riprend(i|ete)) il viaggio/;
  function disegnaFiltri() {
    var presenti = {}, conta = {};
    eventi.forEach(function (e) {
      presenti[e.tipo] = (presenti[e.tipo] || 0) + 1;
      if (e.tipo !== 'sessione' || APRE_SESSIONE.test(String(e.testo))) conta[e.tipo] = (conta[e.tipo] || 0) + 1;
    });
    var tipi = Object.keys(TIPI).filter(function (k) { return presenti[k]; });
    var bottoni = el('filtro-eventi').querySelectorAll('button[data-tipo]');
    // stessi tipi di prima: si aggiornano solo i conteggi e i bottoni restano quelli (fuoco compreso)
    if (bottoni.length === tipi.length && tipi.every(function (k, i) { return bottoni[i].dataset.tipo === k; })) {
      tipi.forEach(function (k, i) {
        statoFiltro(bottoni[i], k);
        bottoni[i].querySelector('.conta').textContent = conta[k] || 0;
      });
      return;
    }
    riscrivi('filtro-eventi', tipi.map(function (k) {
      var acceso = filtri[k] !== false;
      return '<button type="button" class="comando filtro' + (acceso ? ' attivo' : '') + '" data-tipo="' + k + '" aria-pressed="' +
        acceso + '" title="' + esc(TIPI[k][0]) + '"><span class="pulsante" data-famiglia="' + TIPI[k][2] + '">' + segnoTipo(k) +
        '</span><span class="etichetta"><span class="nome-filtro">' + esc(TIPI[k][0]) + '</span> <span class="conta">' + (conta[k] || 0) +
        '</span></span></button>';
    }).join(''));
  }

  // --- spoiler -----------------------------------------------------------------------------------
  // il livello globale (D19): 0 Nessuno, 1 Prudente (di serie), 2 Tutto. Nelle missioni:
  // - Nessuno: delle missioni cominciate solo i passi compiuti; i passi che il diario non vede da solo e non ancora
  //   spuntati restano coperti anche loro (contati fra i nascosti);
  // - Prudente: come Nessuno, ma i passi da spuntare a mano si scoprono uno alla volta («scopritelo per spuntarlo»);
  // - Tutto: tutte le missioni, anche quelle non cominciate, con ogni passo
  function livelloSpoiler() {
    var v = typeof U6.spoiler === 'function' ? +U6.spoiler() : 1;
    return v === 0 || v === 2 ? v : 1;
  }

  // la riga sopra le missioni: che cosa mostra il livello. Il pulsante accanto, che apre le Preferenze, sta in
  // diario.php e non si riscrive: chiuso il pannello, il fuoco torna su di lui
  function scriviSpoiler() {
    var livello = livelloSpoiler();
    if (livello === spoilerScritto) return;
    spoilerScritto = livello;
    el('livello-spoiler').innerHTML = 'Livello di spoiler: <strong>' + NOMI_SPOILER[livello] + '</strong>. ' + [
      'Delle missioni cominciate si vedono solo i passi compiuti, e nessun indizio; per spuntare a mano un passo che il diario non vede serve almeno «Prudente».',
      'Delle missioni cominciate si vedono i passi compiuti e, del prossimo, un indizio vago (quello chiaro a richiesta); i passi che il diario non vede da solo si scoprono uno alla volta.',
      'Si vedono tutte le missioni, anche quelle non cominciate, con ogni passo e tutti gli indizi.'][livello];
  }

  // --- missioni -----------------------------------------------------------------------------------
  // i passi fatti hanno l'ankh del font del gioco, quelli da fare la casella vuota del gioco (diario.css: la tessera
  // 410 sulla pergamena non si vedeva); la parola per chi non vede
  var SEGNO_FATTO = '<span class="segno segno-fatto" aria-hidden="true">☥</span><span class="nascosto">Compiuto: </span>';
  var SEGNO_DA_FARE = '<span class="segno segno-da-fare" aria-hidden="true"><span class="casella-vuota"></span></span>' +
    '<span class="nascosto">Da fare: </span>';

  // i passi compiuti: quelli che ha visto il cronista e quelli spuntati a mano (api.php?azione=spunte), per chiave
  // "quest/passo"
  function passiFatti() {
    var fatti = {};
    passi.forEach(function (p) { fatti[p.quest + '/' + p.passo] = p; });
    // i passi che il cronista non vede li spunta il giocatore
    spunte.forEach(function (x) { if (x.tipo === 'passo' && !fatti[x.chiave]) fatti[x.chiave] = { reale: x.reale, manuale: true }; });
    return fatti;
  }
  // Onda 3 (codice-onda2.md 1 e 19): il conto di una missione e' uno solo, qui, in «Cosa fare adesso» e in Virtù. I
  // passi compiuti su quelli che si possono compiere: un passo escluso (chiuso da un'altra strada) non e' ne' fatto ne'
  // da fare, e si dice a parte. Una missione e' cominciata se ha un passo compiuto davvero: un'uccisione che ne esclude
  // uno non apre (e non svela) una missione mai vista
  function contoMissione(q, fatti) {
    var c = { fatti: 0, esclusi: 0, tutti: q.passi.length, prossimo: null };
    q.passi.forEach(function (p) {
      var f = fatti[q.id + '/' + p.id];
      if (f && +f.escluso) c.esclusi++; else if (f) c.fatti++; else if (!c.prossimo) c.prossimo = p;
    });
    c.di = c.tutti - c.esclusi;
    c.compiuta = !c.prossimo && c.fatti > 0;
    c.testo = (c.fatti === 1 ? '1 passo compiuto su ' : c.fatti + ' passi compiuti su ') + c.di +
      (c.esclusi ? ', ' + (c.esclusi === 1 ? 'uno' : c.esclusi) + ' per un\'altra strada' : '');
    return c;
  }
  // luogo e sintesi a strati (onda 3, catalogo.json): con «Nessuno» e «Prudente» la versione prudente, a cui ogni strato
  // aggiunge la sua frase (o cambia il luogo) quando il suo passo «dopo» e' fatto; con «Tutto» quella intera
  function strati(q, fatti, livello) {
    if (livello === 2) return { luogo: q.luogo_tutto || q.luogo, sintesi: q.sintesi_tutto || q.sintesi };
    var r = { luogo: q.luogo, sintesi: q.sintesi };
    (Array.isArray(q.strati) ? q.strati : []).forEach(function (s) {
      if (!s || !fatti[s.dopo]) return;
      if (s.luogo) r.luogo = s.luogo;
      if (s.sintesi) r.sintesi = (r.sintesi ? r.sintesi + ' ' : '') + s.sintesi;
    });
    return r;
  }
  // un passo ancora da fare si dice all'imperativo (da_fare); il testo racconta il passo fatto, al passato
  function daFare(p) { return typeof p.da_fare === 'string' && p.da_fare ? p.da_fare : p.testo; }
  // prima le principali, poi le secondarie, nell'ordine del catalogo
  function ordineMissioni(a, b) {
    return (a.tipo === 'principale' ? 0 : 1) - (b.tipo === 'principale' ? 0 : 1) || (a.ordine || 999) - (b.ordine || 999);
  }

  function disegnaMissioni() {
    var fatti = passiFatti();
    var livello = livelloSpoiler(), spoiler = livello === 2;
    var iniziate = catalogo.quest.filter(function (q) {
      return spoiler || contoMissione(q, fatti).fatti > 0;
    });
    if (!iniziate.length) {
      riscrivi('missioni', '<p class="vuoto">' + (catalogo.quest.length ? 'Nessuna missione ancora iniziata.' :
        'Il catalogo delle missioni è in preparazione.') + '</p>');
      return;
    }
    iniziate.sort(ordineMissioni);
    // prima che esista una partita una spunta non avrebbe dove essere salvata
    var bloccata = partita ? '' : ' disabled title="Si potrà segnare quando il cronista avrà aperto la prima partita"';
    riscrivi('missioni', iniziate.map(function (q) {
      var conto = contoMissione(q, fatti), testi = strati(q, fatti, livello);
      var pc = conto.compiuta ? 100 : conto.di ? Math.min(99, Math.round(100 * conto.fatti / conto.di)) : 0;
      var righe = q.passi.map(function (p) {
        var k = q.id + '/' + p.id, f = fatti[k];
        if (f && +f.escluso && extra) return extra.passoEscluso(q, p, f, livello);     // onda 2: un'altra strada
        if (p.manuale && (!f || f.manuale)) {
          if (!f && livello === 0) return '';                  // coperto, e contato fra i nascosti
          if (!f && !spoiler && !rivelati[k]) {
            return '<li class="da-fare">' + SEGNO_DA_FARE + '<span class="testo-passo"><button type="button" class="rivela come-link" data-chiave="' +
              esc(k) + '">Un passo che il diario non vede da solo: scopritelo per spuntarlo</button></span></li>';
          }
          // la casella del gioco: vuota da fare, con l'ankh fatta (base.css)
          return '<li class="' + (f ? 'fatto' : 'da-fare') + ' manuale"><label class="interruttore"><input type="checkbox" class="spunta" data-chiave="' +
            esc(k) + '"' + (f ? ' checked' : '') + bloccata + '><span class="testo-passo">' + esc(f ? p.testo : daFare(p)) + '</span></label>' +
            (f ? '<small class="quando">segnato a mano il ' + esc(U6.dataReale(f.reale)) + '</small>' : '') + '</li>';
        }
        if (!f && !spoiler) return '';
        return '<li class="' + (f ? 'fatto' : 'da-fare') + '">' + (f ? SEGNO_FATTO : SEGNO_DA_FARE) + '<span class="testo-passo">' +
          esc(f ? p.testo : daFare(p)) + (f ? ' <small class="quando">' + esc(U6.dataReale(f.reale)) + '</small>' : '') + '</span></li>';
      }).join('');
      // i passi coperti: quelli da fare, salvo (con «Prudente») quelli da spuntare a mano, che hanno il loro pulsante
      var mancanti = q.passi.filter(function (p) { return !fatti[q.id + '/' + p.id] && (!p.manuale || livello === 0); }).length;
      var quanti = conto.testo;
      return '<article class="cartiglio missione' + (pc === 100 ? ' completa' : '') + '">' +
        '<h3>' + esc(q.titolo) + (pc === 100 ? ' <span class="sigillo-ankh" role="img" aria-label="Missione compiuta" title="Missione compiuta"></span>' : '') +
        '</h3><p class="tipo-missione">' + (q.tipo === 'principale' ? 'principale' : 'secondaria') + (testi.luogo ? ' · ' + esc(testi.luogo) : '') + '</p>' +
        (testi.sintesi ? '<p class="nota-grigia sintesi">' + esc(testi.sintesi) + '</p>' : '') +
        '<div class="avanzamento"><div class="barra-fiamma" role="progressbar" aria-valuenow="' + pc + '" aria-valuemin="0" aria-valuemax="100"' +
        ' aria-valuetext="' + esc(quanti) + '" aria-label="' + esc('Avanzamento: ' + q.titolo) + '"><span style="--pieno:' + pc + '"></span></div>' +
        '<span class="numero" title="' + esc(quanti) + '" aria-hidden="true">' + conto.fatti + '/' + conto.di + '</span></div>' +
        (conto.esclusi ? '<p class="nota-grigia">' + (conto.esclusi === 1 ? 'Un passo' : conto.esclusi + ' passi') + ' per un\'altra strada</p>' : '') +
        '<ol class="passi">' + righe + '</ol>' +
        (!spoiler && mancanti ? '<p class="nota-grigia">' + mancanti + (mancanti === 1 ? ' passo ancora nascosto' : ' passi ancora nascosti') + '</p>' : '') +
        '</article>';
    }).join(''));
  }

  // --- «Cosa fare adesso» (proposta 18) ----------------------------------------------------------------------------
  // Per ogni missione aperta il prossimo passo (il primo del catalogo non ancora compiuto) con l'indizio al livello di
  // spoiler; in cima, dallo stato dal vivo, cio' che si puo' fare adesso: un passo il cui posto (le coordinate, il
  // luogo o la persona dove la mette la sua agenda a quest'ora) e' vicino all'Avatar, o la cui persona a quest'ora e'
  // al suo posto quando l'indizio dice un orario. Le missioni aperte sono quelle cominciate e non compiute, piu' la
  // missione dell'Avatar, aperta dall'inizio; con «Tutto» anche quelle non cominciate. I gradi dell'indizio:
  // 0 nessuno («c'e' ancora qualcosa da fare»), 1 il vago, 2 anche il chiaro (con «Prudente», a richiesta) con il
  // posto e la persona, 3 tutti e tre con che cosa fare (con «Tutto»; la fonte di indizi.json, i listati del gioco, serve a chi
  // lavora al progetto e non si mostra).
  function numero(v) { return typeof v === 'number' && isFinite(v); }
  function missioniAperte(fatti) {
    var ordinate = catalogo.quest.filter(function (q) { return Array.isArray(q.passi) && q.passi.length; }).sort(ordineMissioni);
    var prima = ordinate.filter(function (q) { return q.tipo === 'principale'; })[0];
    var aperte = [], nuove = [];
    ordinate.forEach(function (q) {
      var c = contoMissione(q, fatti);
      if (!c.prossimo) return;                                 // compiuta
      var v = { q: q, p: c.prossimo, chiave: q.id + '/' + c.prossimo.id, fatti: c.fatti, conto: c };
      (c.fatti || q === prima ? aperte : nuove).push(v);
    });
    return { aperte: aperte, nuove: nuove };
  }
  function gradoIndizio(chiave, livello) {
    if (livello === 0) return 0;
    if (livello === 2) return 3;
    return chiariti[chiave] ? 2 : 1;
  }
  // la voce di indizi.json di un passo, controllata: dove (un oggetto o null) e i tre indizi (testi; quelli che
  // mancano restano vuoti)
  function indizioDi(chiave) {
    var x = indizi[chiave];
    if (!x || typeof x !== 'object') return null;
    var testi = (Array.isArray(x.indizi) ? x.indizi : []).slice(0, 3).map(function (t) { return typeof t === 'string' ? t.trim() : ''; });
    return { dove: x.dove && typeof x.dove === 'object' ? x.dove : null, indizi: testi, fonte: typeof x.fonte === 'string' ? x.fonte : '' };
  }

  // passi fra due caselle (anche in diagonale, come cammina la compagnia) e la direzione
  function passiFra(a, b) { return Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y)); }
  function direzione(da, a) {
    var dx = a.x - da.x, dy = a.y - da.y;
    if (!dx && !dy) return '';
    var i = Math.round(Math.atan2(dy, dx) / (Math.PI / 4));
    return DIREZIONI[((i % 8) + 8) % 8];
  }
  function nelCastello(p) { return p.z === RECINTO.z && p.x >= RECINTO.x0 && p.x <= RECINTO.x1 && p.y >= RECINTO.y0 && p.y <= RECINTO.y1; }
  function raggio(l) { return CITTA_EN.indexOf(l.en) >= 0 ? ZONA_CITTA : ZONA_LUOGO; }
  // il luogo di luoghi.json in cui cade una casella (il piu' vicino in proporzione alla sua zona), o null
  function zona(p) {
    var migliore = null, dist = Infinity;
    luoghi.forEach(function (l) {
      if (!l || l.z !== p.z) return;
      var d = Math.hypot(l.x - p.x, l.y - p.y) / raggio(l);
      if (d <= 1 && d < dist) { migliore = l; dist = d; }
    });
    return migliore;
  }
  // "nel Castello di Lord British", "a Britain", o '' fuori dai luoghi noti
  function nomeZona(p) {
    if (nelCastello(p)) return 'nel ' + CASTELLO;
    var l = zona(p);
    return l ? l.arrivo || 'a ' + l.nome : '';
  }
  // come nomeZona, e fuori dai luoghi le coordinate con il livello
  function doveSta(p) {
    return nomeZona(p) || 'a ' + p.x + ', ' + p.y + (p.z ? ' (' + (LIVELLI[p.z] || 'livello ' + p.z) + ')' : '');
  }
  function oraDi(t) { var m = /^\s*(\d{1,2}):(\d{2})/.exec(String(t || '')); return m ? { h: +m[1] % 24, m: +m[2] } : null; }

  // il momento dello stato dal vivo per le agende (U6.Agenda di comune.js, come la Mappa e i Personaggi): l'ora e il
  // giorno della settimana dello stato; null se lo stato non dice l'ora
  function quandoVivo(st) {
    var q = st ? U6.Agenda.quando(st) : null;
    return q && q.ora !== null ? q : null;
  }
  // le fasce orarie scritte nell'indizio («dalle 9 alle 18», «dalle 21 all'una», «dalle 9 a mezzanotte», «da mezzogiorno a
  // mezzanotte», anche piu' d'una), [da, a) in ore di gioco; quelle dopo «tranne» sono le ore in cui non c'e' («a ogni ora,
  // tranne dalle 22 alle 23»). Un orario scritto altrimenti («di notte») non si legge, e vale l'agenda
  function fasceOrarie(t) {
    var testo = String(t || ''), f = { si: [], no: [] }, m, tranne = testo.search(/\btranne\b/i);
    var re = /\b(?:dalle\s+|dall['’]\s*|da\s+)(?:ore\s+)?(\d{1,2}|una|mezzogiorno|mezzanotte)(?:[:.]\d{2})?\s+(?:alle\s+|all['’]\s*|a\s+)(?:ore\s+)?(\d{1,2}|una|mezzogiorno|mezzanotte)(?:[:.](\d{2}))?/gi;
    var ora = function (x) {
      x = x.toLowerCase();
      return x === 'una' ? 1 : x === 'mezzogiorno' ? 12 : x === 'mezzanotte' ? 0 : +x % 24;
    };
    // «alle 17:30»: l'ora delle 17 conta ancora
    while ((m = re.exec(testo))) (tranne >= 0 && m.index > tranne ? f.no : f.si).push([ora(m[1]), (ora(m[2]) + (m[3] && +m[3] > 0 ? 1 : 0)) % 24]);
    f.letto = f.si.length + f.no.length > 0;
    return f;
  }
  function inFasce(f, h) {
    var dentro = function (x) { return inFascia(x, h); };
    return (f.si.length ? f.si.some(dentro) : true) && !f.no.some(dentro);
  }
  function inFascia(f, h) { return f[0] === f[1] || (f[0] < f[1] ? h >= f[0] && h < f[1] : h >= f[0] || h < f[1]); }
  // dove sta adesso la persona di un passo e se e' al suo posto: con l'orario dell'indizio, se c'e'; se no con le
  // coordinate del passo (l'agenda la mette li' vicino), se no se non dorme. Chi non ha agenda sta sempre al suo posto.
  // q: il momento (quandoVivo), o null senza l'ora. compagnia:
  // chi, secondo l'agenda, gli tiene chiusa la bottega (Taynith da Dr Cat, U6.Agenda.compagnia); conGiorno: la sua
  // agenda ha voci legate a un giorno della settimana
  function presenza(d, q) {
    var p = persone[d.png];
    if (!p) return null;
    var nome = p.nome || p.tipo || 'qualcuno', dov = U6.Agenda.dove(p, q), v = dov.voce;
    var pos = { x: dov.x, y: dov.y, z: dov.z };
    if (!q) return { pos: pos, presente: null, orario: false, dorme: false, nome: nome, compagnia: null, quando: null, conGiorno: false };
    var f = fasceOrarie(d.ore), presente, h = q.ora;
    if (f.letto) presente = inFasce(f, h);
    else if (!v) presente = true;
    else if (numero(d.x) && numero(d.y)) presente = pos.z === (numero(d.z) ? d.z : 0) && passiFra(pos, d) <= AL_POSTO;
    else presente = v[2] !== DORME;
    return { pos: pos, presente: presente, orario: f.letto, dorme: !!(v && v[2] === DORME), nome: nome,
      compagnia: U6.Agenda.compagnia(d.png, q, function (n) { return persone[n]; }), quando: q, conGiorno: U6.Agenda.conGiorno(p.agenda) };
  }
  // «; secondo l'agenda Taynith è con lui, e il bancone è chiuso» (anonimo: senza nomi, per l'indizio di grado 1)
  function testoCompagnia(p, anonimo) {
    return p && p.compagnia ? '; ' + U6.Agenda.testoCompagnia(p.compagnia, anonimo) : '';
  }

  // la situazione di un passo rispetto all'Avatar: vicino ({ passi, dir, che, dentro, pt } o null) e persona
  // (presenza). Conta prima la persona (un passo con una persona e' quasi sempre parlarle), poi le coordinate; il luogo
  // solo se il passo non ha ne' l'una ne' le altre: dentro la sua zona (il castello prima delle zone, come il
  // cronista) o a meno di VICINO passi dal suo centro. Una citta' intera e' troppo grande per dire «qui vicino» quando
  // il passo ha un posto preciso
  function situazione(v, av, q) {
    var x = indizioDi(v.chiave), d = x && x.dove;
    if (!d) return null;
    var s = { d: d, vicino: null, persona: null, luogo: d.luogo && perEn[d.luogo] || null };
    var vicino = function (pt, che) {
      if (pt.z !== av.z) return null;
      var n = passiFra(av, pt);
      return n <= VICINO ? { passi: n, dir: direzione(av, pt), che: che, dentro: false, pt: pt } : null;
    };
    if (d.png != null) {
      s.persona = presenza(d, q);
      if (s.persona) s.vicino = vicino(s.persona.pos, 'persona');
    }
    if (!s.vicino && numero(d.x) && numero(d.y)) s.vicino = vicino({ x: d.x, y: d.y, z: numero(d.z) ? d.z : 0 }, 'punto');
    if (!s.vicino && s.luogo && !s.persona && !(numero(d.x) && numero(d.y))) {
      var l = s.luogo;
      if (!nelCastello(av) && zona(av) === l) s.vicino = { passi: passiFra(av, l), dir: direzione(av, l), che: 'luogo', dentro: true, pt: l };
      else s.vicino = vicino(l, 'luogo');
    }
    return s;
  }

  function aMappa(z, zoom, x, y) { return 'index.php#' + z + '/' + zoom + '/' + x + '/' + y; }
  // il collegamento alla Mappa del posto del passo: la persona dove sta adesso, se no le coordinate, se no il luogo
  function hrefPasso(s) {
    var d = s.d;
    if (s.persona && d.png != null) return 'index.php?png=' + encodeURIComponent(d.png) + '#' + s.persona.pos.z + '/6/' + s.persona.pos.x + '/' + s.persona.pos.y;
    if (numero(d.x) && numero(d.y)) return aMappa(numero(d.z) ? d.z : 0, 6, d.x, d.y);
    if (s.luogo) return 'index.php?luogo=' + encodeURIComponent(s.luogo.en) + '#' + s.luogo.z + '/5/' + s.luogo.x + '/' + s.luogo.y;
    return '';
  }
  // "a 12 passi verso sud-est", "proprio qui"
  function distanza(n, dir) {
    return n <= 1 || !dir ? 'proprio qui' : 'a ' + n + ' passi verso ' + dir;
  }
  // "(dalle 9 alle 18)" se l'indizio dice l'orario
  function orario(d) { return d.ore ? ' (' + d.ore + ')' : ''; }
  // a quest'ora la persona c'e', dorme o non c'e' (con i nomi)
  function statoPersona(p, d) {
    if (p.presente === null) return '';
    if (p.presente) return (p.orario ? '; a quest\'ora è al suo posto' + orario(d) : '') + testoCompagnia(p);
    return (p.dorme ? '; a quest\'ora dorme' : '; a quest\'ora non è al suo posto') + orario(d) + testoCompagnia(p);
  }

  // la riga di «Adesso» per un passo: [tessera, testo semplice] al grado dell'indizio (1 senza nomi, 2-3 con i nomi)
  function fraseAdesso(s, grado) {
    var p = s.persona, vic = s.vicino, nomi = grado >= 2;
    if (vic && vic.che === 'persona') {
      var verbo = ' è qui vicino';
      if (!nomi) {
        return [T_PERSONA, 'Chi cercate' + verbo + (p.presente === false ? ', ma a quest\'ora non è al suo posto' : '') +
          testoCompagnia(p, true) + '.'];
      }
      return [T_PERSONA, p.nome + verbo + ', ' + distanza(vic.passi, vic.dir) + ' (' + doveSta(p.pos) + ')' + statoPersona(p, s.d) + '.'];
    }
    if (vic) {
      var dentro = vic.che === 'luogo' && vic.dentro;
      if (!nomi) {
        return [T_LUOGO, (dentro ? 'Siete nel posto giusto' : 'Siete vicini al posto giusto') +
          (p && p.orario && p.presente !== null ? (p.presente ? '; a quest\'ora chi cercate c\'è' : '; a quest\'ora chi cercate non c\'è') : '') +
          testoCompagnia(p, true) + '.'];
      }
      var dove = s.luogo ? s.luogo.arrivo || 'a ' + s.luogo.nome : nomeZona(vic.pt);
      // qui vicino c'e' il posto, non la persona: a quest'ora e' li', dorme o e' altrove
      var persona = p ? (p.presente === null ? '' : '; ' + p.nome + (p.presente ? ' a quest\'ora è lì' :
        p.dorme ? ' a quest\'ora dorme' : ' a quest\'ora non è lì') + orario(s.d) + testoCompagnia(p)) : '';
      return [T_LUOGO, (dentro ? 'Siete ' + dove : 'Qui vicino' + (dove ? ', ' + dove : '') + ': ' + distanza(vic.passi, vic.dir)) + persona + '.'];
    }
    // non vicino: la persona di un passo con un orario, che adesso e' al suo posto
    if (!nomi) return [T_PERSONA, 'A quest\'ora chi cercate è al suo posto' + testoCompagnia(p, true) + '.'];
    return [T_PERSONA, 'A quest\'ora ' + p.nome + ' è al suo posto' + orario(s.d) + ', ' + doveSta(p.pos) + testoCompagnia(p) + '.'];
  }

  // «Adesso»: lo stato dal vivo e i passi che si possono fare adesso
  function htmlAdesso(m, livello) {
    var h = '<h3 class="titolo-adesso">Adesso</h3>';
    if (livello === 0) return h + '<p class="nota-grigia">Con lo spoiler «Nessuno» il diario non dice dove andare né chi cercare.</p>';
    var st = vivo && vivo.stato;
    if (!st || !numero(st.x) || !numero(st.y)) {
      return h + '<p class="nota-grigia">Lo stato dal vivo non c\'è ancora: arriva quando il gioco è acceso con <code>./avvia.sh</code>.</p>';
    }
    if (partita && partite.length && partite[0].id !== partita) {
      return h + '<p class="nota-grigia">Il gioco dal vivo è un\'altra partita (n. ' + esc(partite[0].id) + ', ' + esc(partite[0].avatar) +
        '): «Adesso» vale per quella.</p>';
    }
    var av = { x: st.x, y: st.y, z: numero(st.z) ? st.z : 0 }, ora = oraDi(st.ora), q = quandoVivo(st);
    var testa = '<p class="stato-adesso">' + (ora ? 'Alle ' + ora.h + ':' + String(ora.m).padStart(2, '0') + ' in Britannia, ' : 'In Britannia, ') +
      esc(doveSta(av)) + (vivo.attivo ? '.' : ' <span class="spento">(ultimo stato noto: il gioco non è acceso)</span>.') + '</p>';
    // delle missioni non cominciate (con «Tutto») solo cio' che e' vicino: le persone al loro posto chissa' dove, per
    // missioni che non si sono ancora aperte, sarebbero una lista lunga e inutile
    var voci = m.aperte.concat(livello === 2 ? m.nuove : []), cose = [];
    voci.forEach(function (v) {
      var s = situazione(v, av, q);
      if (!s) return;
      var oraGiusta = !!(s.persona && s.persona.orario && s.persona.presente) && m.aperte.indexOf(v) >= 0;
      if (s.vicino || oraGiusta) cose.push({ v: v, s: s, peso: s.vicino ? s.vicino.passi : 10000 });
    });
    cose.sort(function (a, b) { return a.peso - b.peso; });
    if (!cose.length) {
      return h + testa + '<p class="vuoto">' + (statoIndizi === 'pronti' ? 'Qui intorno, a quest\'ora, nessun passo delle missioni aperte.' :
        'Senza gli indizi il diario non sa dove si compiono i passi.') + '</p>';
    }
    return h + testa + '<ul class="cose-adesso">' + cose.map(function (c) {
      var grado = gradoIndizio(c.v.chiave, livello), f = fraseAdesso(c.s, grado), href = grado >= 2 ? hrefPasso(c.s) : '';
      return '<li class="voce-adesso">' + '<span class="icona-cosa" aria-hidden="true">' + U6.tesseraHtml(f[0]) + '</span>' +
        '<div class="corpo-cosa"><h4 class="titolo-cosa"><a href="#prossimo-' + esc(c.v.q.id) + '" class="vai-prossimo" data-quest="' +
        esc(c.v.q.id) + '" data-chiave="adesso:' + esc(c.v.chiave) + '">' + esc(c.v.q.titolo) + '</a></h4>' +
        '<p class="testo-cosa">' + esc(f[1]) + (href ? ' <a href="' + esc(href) + '" data-chiave="mappa-adesso:' + esc(c.v.chiave) +
          '">Sulla Mappa</a>' : '') + '</p></div></li>';
    }).join('') + '</ul>';
  }

  // onda 4: «Come ci arrivo», la strada dalla compagnia al posto del passo (index.php?strada=..., assets/strade.js)
  function stradaPasso(chiave) {
    return ' · <a href="index.php?strada=passo:' + esc(chiave) + '" data-chiave="strada-passo:' + esc(chiave) + '">Come ci arrivo</a>';
  }

  // il posto del passo, a parole (grado 2 e 3): luogo, coordinate, persona con l'orario e dove sta adesso
  function htmlDove(v, x) {
    var d = x && x.dove;
    if (!d) return '';
    var parti = [], l = d.luogo && perEn[d.luogo];
    if (l) parti.push(U6.maiuscola(l.arrivo || 'a ' + l.nome));
    else if (numero(d.x) && numero(d.y)) parti.push(U6.maiuscola(doveSta({ x: d.x, y: d.y, z: numero(d.z) ? d.z : 0 })));
    // l'ora e il giorno di gioco dallo stato dal vivo (se c'e'): dove sta adesso la persona. Per chi ha voci legate a
    // un giorno della settimana si dice il giorno
    var st = vivo && vivo.stato, q = quandoVivo(st);
    var adesso = d.png != null ? presenza(d, q) : null;
    if (adesso) {
      var dove = doveSta(adesso.pos);
      parti.push('Da ' + adesso.nome + (d.ore ? ', ' + d.ore : '') + (q ? ' (alle ' + q.ora + (adesso.conGiorno ? ' del ' + q.settimana +
        'º giorno della settimana' : '') + ' ' + (adesso.dorme ? 'dorme ' + dove :
        adesso.presente === false ? 'non è al suo posto: sta ' + dove : 'sta ' + dove) + ')' : ''));
      if (adesso.compagnia) parti.push(U6.maiuscola(U6.Agenda.testoCompagnia(adesso.compagnia)));
    } else if (d.ore) parti.push(U6.maiuscola(d.ore));
    var href = hrefPasso({ d: d, persona: adesso, luogo: l });
    if (!parti.length && !href) return '';
    return '<p class="dove-cosa nota-grigia"><span class="nascosto">Dove: </span>' + esc(parti.join('. ')) + (parti.length ? '.' : '') +
      (href ? ' <a href="' + esc(href) + '" data-chiave="mappa-passo:' + esc(v.chiave) + '">Sulla Mappa</a>' + stradaPasso(v.chiave) : '') + '</p>';
  }

  // il prossimo passo di una missione, al grado dell'indizio
  function htmlProssimo(v, livello) {
    var grado = gradoIndizio(v.chiave, livello), x = indizioDi(v.chiave), corpo = '';
    var quanti = v.fatti ? v.conto.testo : 'non ancora cominciata';
    if (grado === 0) corpo = '<p class="indizio">C\'è ancora qualcosa da fare.</p>';
    else {
      // onda 3: «Che cosa fare», all'imperativo (da_fare del catalogo), e non il passo raccontato al passato
      if (grado === 3 && v.p.da_fare) corpo += '<p class="passo-cosa"><span class="etichetta-passo">Che cosa fare:</span> ' + esc(v.p.da_fare) + '</p>';
      var testi = x ? x.indizi.slice(0, grado).filter(Boolean) : [];
      if (!testi.length) corpo += '<p class="indizio vuoto">Per questo passo il diario non ha ancora un indizio.</p>';
      else if (testi.length === 1) corpo += '<p class="indizio">' + esc(testi[0]) + '</p>';
      else corpo += '<ol class="indizi">' + testi.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ol>';
      if (grado === 1 && x && x.indizi[1]) {
        corpo += '<p class="azioni-cosa"><button type="button" class="come-link chiarisci" data-chiarisci="' + esc(v.chiave) +
          '" data-chiave="chiarisci:' + esc(v.chiave) + '" aria-label="' + esc('Un indizio più chiaro: ' + v.q.titolo) +
          '">Un indizio più chiaro</button></p>';
      }
      if (grado >= 2) corpo += htmlDove(v, x);
    }
    return '<li class="voce-adesso prossimo" id="prossimo-' + esc(v.q.id) + '">' +
      '<span class="icona-cosa" aria-hidden="true">' + U6.tesseraHtml(T_PASSO) + '</span>' +
      '<div class="corpo-cosa"><h4 class="titolo-cosa" tabindex="-1">' + esc(v.q.titolo) + '</h4>' +
      '<p class="conto-cosa">' + esc(quanti) + '</p>' + corpo + (extra ? extra.noteProssimo(v, grado) : '') + '</div></li>';
  }

  function disegnaAdesso() {
    if (!catalogo.quest.length) {
      riscrivi('adesso', '<p class="vuoto">Il catalogo delle missioni è in preparazione.</p>');
      return;
    }
    var livello = livelloSpoiler(), m = missioniAperte(passiFatti());
    var html = htmlAdesso(m, livello);
    html += '<h3 class="titolo-adesso">' + (m.aperte.length === 1 ? 'La missione aperta' : 'Le missioni aperte') + '</h3>' +
      (m.aperte.length ? '<ol class="cose-adesso prossimi">' + m.aperte.map(function (v) { return htmlProssimo(v, livello); }).join('') + '</ol>' :
        '<p class="vuoto">Nessuna missione aperta: le avete compiute tutte.</p>');
    // con «Tutto» anche le missioni non cominciate, chiuse in una scheda che si apre (sono tante: la lista resta corta)
    if (livello === 2 && m.nuove.length) {
      html += '<details class="non-cominciate"' + (nuoveAperte ? ' open' : '') + '><summary class="titolo-adesso">Non ancora cominciate ' +
        '<span class="conto-nuove">' + m.nuove.length + '</span></summary><ol class="cose-adesso prossimi">' +
        m.nuove.map(function (v) { return htmlProssimo(v, livello); }).join('') + '</ol></details>';
    }
    if (livello > 0 && statoIndizi === 'assenti') {
      html += '<p class="nota-grigia">Gli indizi non si sono potuti leggere (<code>dati/indizi.json</code>): restano i passi, senza indizi.</p>';
    }
    // onda 4: chi non sa piu' che cosa fare trova i tre gradini della guida
    html += '<p class="nota-grigia">Non sapete da che parte cominciare? <a href="guida.php#perdete" data-chiave="perdete">Quando vi perdete</a>, nella guida.</p>';
    riscrivi('adesso', html);
  }

  // ridisegna «Cosa fare adesso» se e' cambiato qualcosa che vede: partita, passi, spunte, livello, indizi chiesti,
  // e dello stato dal vivo la posizione, l'ora e se il gioco e' acceso
  function aggiornaAdesso() {
    var st = vivo && vivo.stato;
    var firma = [partita, passi, spunte, livelloSpoiler(), chiariti, statoIndizi, partite.length ? partite[0].id : 0,
      st ? [st.x, st.y, st.z, st.ora, st.data, !!vivo.attivo] : null];
    if (cambiato('adesso', firma)) disegnaAdesso();
  }

  // la scheda del personaggio: etichetta e valore, come FOR: e DES: nel gioco
  function disegnaStat(stat, p) {
    // onda 1, D9: nessuna partita ancora: il cartiglio della prima visita al posto degli zeri
    var benvenuto = el('primo-viaggio'), primo = !partite.length && typeof U6.primoViaggio === 'function';
    if (benvenuto) {
      if (primo && !benvenuto.innerHTML) benvenuto.innerHTML = U6.primoViaggio();
      benvenuto.hidden = !primo;
      el('statistiche').hidden = primo;
    }
    // onda 3 (campo.md 7): secondi_totali, che il cronista scrive a ogni stato (la sessione in corso compresa);
    // secondi_di_gioco cresce solo alla chiusura di una sessione
    var sec = +(stat.secondi_totali != null ? stat.secondi_totali : stat.secondi_di_gioco) || 0;
    var ore = Math.floor(sec / 3600), min = Math.floor((sec % 3600) / 60);
    var voci = [
      ['Sessioni', stat.sessioni || 0], ['Tempo di gioco', ore + ' h ' + String(min).padStart(2, '0') + ' min'],
      ['Giorni in Britannia', stat.giorni || 0], ['Passi', Math.round(stat.passi || 0).toLocaleString('it-IT')],
      ['Abitanti conosciuti', stat.png_conosciuti || 0], ['Luoghi visitati', stat.luoghi_visitati || 0],
      // solo le cadute dell'Avatar: il filtro «Cadute» e gli Annali contano anche i compagni caduti
      ['Città', (stat.citta_visitate || 0) + ' su 12'], ['Cadute dell\'Avatar', stat.morti || 0]
    ];
    el('statistiche').innerHTML = voci.map(function (v) {
      return '<div class="stat"><dt>' + esc(v[0]) + '</dt><dd class="numero">' + esc(v[1]) + '</dd></div>';
    }).join('');
    colonneStat();
    if (p) {
      el('titolo-diario').textContent = 'Diario di ' + p.avatar;
      el('sottotitolo').textContent = 'Iniziato il ' + U6.dataReale(p.inizio) + ' · ultimo segnale il ' + U6.dataReale(p.ultimo);
    }
  }

  // le colonne della scheda a pixel interi: quante ne entrano larghe almeno --colonna-stat pixel di gioco (diario.css),
  // ognuna di un numero intero di pixel di gioco. Con 1fr cadrebbero a x frazionaria e il testo del gioco sfumerebbe;
  // l'avanzo, meno di un pixel di gioco per colonna, resta a destra. Va in --griglia-stat, che diario.css usa solo
  // sullo schermo: la stampa, piu' stretta, torna alle colonne in fr
  var colonneFatte = '';
  function colonneStat() {
    var dl = el('statistiche'), cs = getComputedStyle(dl), px = U6.pixel();
    var largo = dl.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    if (!(largo > 0)) return;                                  // vuota, quindi nascosta
    var spazio = parseFloat(cs.columnGap) || 0, minimo = (parseFloat(cs.getPropertyValue('--colonna-stat')) || 176) * px;
    var n = Math.max(1, Math.floor((largo + spazio) / (minimo + spazio) + 1e-3));
    var v = 'repeat(' + n + ', ' + Math.floor((largo - (n - 1) * spazio) / n / px + 1e-3) * px + 'px)';
    if (v !== colonneFatte) { colonneFatte = v; dl.style.setProperty('--griglia-stat', v); }
  }

  function disegnaScelta() {
    var ids = partite.map(function (p) { return p.id; }).join(',');
    if (ids !== opzioni) {
      opzioni = ids;
      el('partita').innerHTML = partite.map(function (p) {
        // il numero distingue due partite dello stesso Avatar cominciate lo stesso giorno (una divisa dall'altra)
        return '<option value="' + p.id + '">' + esc(p.avatar) + ' · dal ' + esc(U6.dataReale(p.inizio).split(',')[0]) +
          ' · n. ' + p.id + '</option>';
      }).join('');
      if (partita) el('partita').value = String(partita);
    }
    el('scelta-partita').hidden = partite.length < 2;
  }

  // gli eventi di una partita, a pagine di PAGINA: le pagine seguenti restano sulla stessa partita
  function scarica(par) {
    return U6.api('cronaca', null, par).then(function (r) {
      if (r.errore) throw new Error(r.errore);        // per esempio 'cronaca momentaneamente illeggibile'
      var ev = r.eventi || [];
      if (!r.altri || !ev.length) return r;
      return scarica({ partita: r.partita, dopo: ev[ev.length - 1].id, limite: PAGINA }).then(function (s) {
        s.eventi = ev.concat(s.eventi || []);
        return s;
      });
    });
  }

  // completo: si ricomincia da capo (primo caricamento o cambio di partita); altrimenti solo gli eventi nuovi
  function aggiorna(completo) {
    var n = ++chieste, gen = generazione;
    var par = { dopo: completo ? 0 : ultimoId, limite: PAGINA };
    if (partita) par.partita = partita;
    else if (ancoraEvento && !ancoraEvento.cercata) par.evento = ancoraEvento.id;          // la partita della riga dell'ancora
    return scarica(par).then(function (r) {
      if (!r.partita) { r.spunte = []; return r; }
      return U6.api('spunte', null, { partita: r.partita }).then(function (x) {
        if (x.errore) throw new Error(x.errore);
        r.spunte = x.spunte || [];
        return r;
      });
    }).then(function (r) {
      if (gen !== generazione || n < applicata) return;       // superata da un cambio di partita o da una risposta piu' recente
      if (partita && r.partita && r.partita !== partita) {
        // chiesta la partita mostrata, e' tornata quella viva in cui il cronista l'ha unita: il diario passa
        // a quella, da capo (gli eventi gia' qui erano dell'altra); ogni altra risposta fuori posto si scarta
        if (par.partita !== partita) return;
        partite = r.partite || [];
        return cambiaPartita(r.partita, sceltaManuale);
      }
      applicata = n;
      partite = r.partite || [];
      // l'elenco delle partite e' cambiato (nuova, unita, divisa): si rilegge il pannello; a pannello
      // aperto lo si rinfresca anche ogni tanto, per i conteggi di eventi e traguardi
      var chiave = partite.map(function (x) { return x.id; }).join(',');
      if (chiave !== chiaveElenco || (el('pannello-partite').open && Date.now() - lettoElenco > RINFRESCO)) {
        chiaveElenco = chiave;
        caricaElenco().catch(function () {});
      }
      if (!partita && r.partita) partita = r.partita;          // la prima partita comparsa dopo l'apertura della pagina
      if (par.evento && ancoraEvento && !ancoraEvento.cercata) {
        // la partita dell'ancora: il diario ci resta come dopo una scelta a mano (se non e' la piu' recente)
        ancoraEvento.cercata = true;
        sceltaManuale = !!partita && !(partite.length && partite[0].id === partita);
        if (partita) el('partita').value = String(partita);
        disegnaElenco();                       // nel pannello cambia la partita "del diario qui sotto"
      }
      if (!sceltaManuale && partita && partite.length && partite[0].id !== partita) {
        return cambiaPartita(partite[0].id, false);            // si gioca un'altra partita: il diario la segue
      }
      disegnaScelta();
      var nuovi = (r.eventi || []).filter(function (e) { return e.id > ultimoId; });
      if (completo) { eventi = r.eventi || []; perId = {}; eventi.forEach(function (e) { perId[e.id] = e; }); mostrate = MOSTRA; }
      else { eventi = eventi.concat(nuovi); nuovi.forEach(function (e) { perId[e.id] = e; }); }
      var ramiCambiati = segnaAnnullate(r.annullate);
      if (eventi.length) ultimoId = eventi[eventi.length - 1].id;
      passi = r.passi || [];
      traguardi = r.traguardi || [];                           // per il modulo di «dividi da qui»
      spunte = r.spunte;
      // una cronaca di prima della F5.2 non ha i traguardi di carriera
      diCarriera = {};
      (Array.isArray(r.traguardi_carriera) ? r.traguardi_carriera : []).forEach(function (s) {
        if (s && s.traguardo != null) diCarriera[s.traguardo] = true;
      });
      var p = partite.filter(function (x) { return x.id === partita; })[0];
      if (cambiato('stat', [r.stat, p])) disegnaStat(r.stat || {}, p);
      var daCapo = completo || firme.eventi === undefined;
      // un traguardo di carriera arrivato senza la sua riga (o la riga prima di lui: le due letture di api.php non
      // sono una sola) cambia il segno di righe gia' disegnate: la cronaca si riscrive
      var carriera = cambiato('carriera', Object.keys(diCarriera).sort());
      if (cambiato('eventi', [partita, ultimoId]) || carriera || ramiCambiati) {
        disegnaFiltri();
        if (daCapo || carriera || ramiCambiati) disegnaCronaca(); else aggiungiEventi(nuovi);
      }
      if (cambiato('missioni', [partita, passi, spunte])) disegnaMissioni();
      aggiornaAdesso();
      if (extra) extra.carica(completo);
      mostraAncora();
    });
  }

  function cambiaPartita(id, aMano) {
    generazione++;
    sceltaManuale = aMano && !(partite.length && partite[0].id === id);   // scegliere la piu' recente vuol dire seguirla
    partita = id;
    ultimoId = 0;
    eventi = [];
    firme = {};
    el('partita').value = String(id);
    disegnaElenco();                           // nel pannello cambia la partita "del diario qui sotto"
    return aggiorna(true);
  }

  // il giro periodico: una richiesta per volta (salvo una rimasta appesa: la sua risposta, se mai
  // arriva, viene scartata o filtrata come le altre), e un errore non lo ferma (si riprova al giro dopo)
  function giro() {
    if (inCorso && Date.now() - inCorso < APPESA) return Promise.resolve();
    var mio = inCorso = Date.now();
    return aggiorna(false).catch(function () {
      if (!applicata) {
        el('cronaca').innerHTML = '<li class="vuoto">Il diario non risponde in questo momento: riprovo da solo fra qualche secondo.</li>';
        el('adesso').innerHTML = '<p class="vuoto">Senza la cronaca il diario non sa quali missioni sono aperte: riprovo da solo fra qualche secondo.</p>';
      }
    }).then(function () { if (inCorso === mio) inCorso = 0; });
  }

  // --- pannello delle partite -----------------------------------------------------------------
  // "n. 5 (Shamino)": testo semplice, da passare per esc() prima di metterlo nell'HTML
  function nomePartita(id) {
    var p = elenco.partite.concat(elenco.unite).filter(function (x) { return x.id === id; })[0];
    return 'n. ' + id + (p ? ' (' + p.avatar + ')' : '');
  }

  function soloGiorno(iso) { return U6.dataReale(iso).split(',')[0]; }

  // il segnaposto di un ritratto che non c'e': la sagoma vuota con il punto di domanda
  var SENZA_RITRATTO = '<span class="ritratto-partita senza" aria-hidden="true">?</span>';

  // il primo ritratto valido dell'impronta, se c'e' (se il file manca, l'ascoltatore 'error' mette il segnaposto)
  function ritratto(imp) {
    var n = (imp && Array.isArray(imp.ritratti) ? imp.ritratti : []).filter(function (r) {
      return typeof r === 'number' && r >= 0 && r < RITRATTI_AVATAR && r === Math.floor(r);
    })[0];
    return n === undefined ? SENZA_RITRATTO :
      '<img class="ritratto-partita" src="assets/u6/ritratti/avatar-' + n + '.png" width="56" height="64" alt="Ritratto dell\'Avatar">';
  }

  // le partite unite in quella viva 'id', anche a catena
  function unite(id) {
    var dentro = [id], i, j;
    for (i = 0; i < dentro.length; i++) {
      for (j = 0; j < elenco.unite.length; j++) {
        var u = elenco.unite[j];
        if (u.unita_in === dentro[i] && dentro.indexOf(u.id) < 0) dentro.push(u.id);
      }
    }
    return dentro.slice(1);
  }

  function vocePartita(p, i) {
    var imp = p.impronta || null, righe = [];
    // l'impronta la scrive il cronista: un campo di forma inattesa si ignora invece di rompere il pannello
    righe.push('Giocata dal ' + U6.dataReale(p.inizio) + ' al ' + U6.dataReale(p.ultimo));
    var g = imp && typeof imp.gioco === 'string' ? imp.gioco.split(' ') : [];
    righe.push((g.length === 2 ? 'In Britannia dal ' + U6.dataGioco(g[0], g[1]) + ' · ' : '') +
      p.eventi + (p.eventi === 1 ? ' evento · ' : ' eventi · ') + p.traguardi + (p.traguardi === 1 ? ' traguardo' : ' traguardi'));
    var a = imp && imp.attributi;
    if (a && typeof a === 'object') righe.push('Forza ' + a['for'] + ' · Destrezza ' + a.des + ' · Intelligenza ' + a['int']);
    righe.push('Origine: ' + (!imp ? 'impronta non ancora registrata dal cronista' :
      ORIGINI[imp.origine] || 'sconosciuta (' + imp.origine + ')'));
    var dentro = unite(p.id);
    if (dentro.length) righe.push('Comprende ' + (dentro.length === 1 ? 'la partita unita ' : 'le partite unite ') +
      dentro.map(function (u) { return 'n. ' + u; }).join(', '));
    // i pulsanti ripetuti in ogni voce hanno un nome accessibile con la partita, che fuori dalla voce manca
    var azioni = [], di = esc(': partita ' + nomePartita(p.id));
    if (p.id === partita) azioni.push('<span class="nota-grigia qui-sotto">È quella del diario qui sotto.</span>');
    else azioni.push('<button type="button" data-azione="mostra" data-partita="' + p.id + '" data-chiave="mostra:' + p.id +
      '" aria-label="Apri nel diario' + di + '">Apri nel diario</button>');
    if (elenco.partite.length > 1) {
      azioni.push('<button type="button" data-azione="unisci" data-partita="' + p.id + '" data-chiave="unisci:' + p.id +
        '" aria-label="Unisci a…' + di + '">Unisci a…</button>');
    }
    if (i === 0) {
      azioni.push('<button type="button" data-azione="nuova" data-partita="' + p.id + '" data-chiave="nuova:' + p.id + '">Da adesso è una partita nuova</button>');
    }
    return '<li class="voce-partita' + (p.id === partita ? ' mostrata' : '') + '">' + ritratto(imp) +
      '<div class="dati-partita"><h3>' + esc(p.avatar) + ' <small class="numero-partita">partita n. ' + p.id + (i === 0 ? ' · la più recente' : '') +
      '</small></h3>' + righe.map(function (r) { return '<p class="nota-grigia">' + esc(r) + '</p>'; }).join('') +
      '<p class="azioni-partita">' + azioni.join(' ') + '</p></div></li>';
  }

  // l'evento da cui dividere, con testo e data (come li manda api.php con la richiesta, o dagli eventi qui
  // sotto): il diario non mostra i numeri degli eventi, che restano fra parentesi; il numero da solo se non si trova
  function eventoRichiesta(q) {
    var e = q.evento_testo != null ? { testo: q.evento_testo, reale: q.evento_reale } :
      eventi.filter(function (x) { return x.id === q.evento; })[0];
    return e ? '«' + e.testo + '» del ' + U6.dataReale(e.reale) + ' (n. ' + q.evento + ')' : 'n. ' + q.evento;
  }

  function descriviRichiesta(q) {
    if (q.azione === 'nuova') return 'Da adesso è una partita nuova, chiusa la partita ' + nomePartita(q.partita);
    if (q.azione === 'unisci') return 'Unisci la partita ' + nomePartita(q.partita) + ' alla partita ' + nomePartita(q.altra);
    if (q.azione === 'dividi') return 'Dividi la partita ' + nomePartita(q.partita) + ' dall\'evento ' + eventoRichiesta(q);
    return String(q.azione);
  }

  // l'esito come un bollo: in attesa con l'ankh che gira (il gioco che aspetta), fatta, rifiutata
  function rigaRichiesta(q) {
    var stato;
    if (q.esito == null) {
      stato = '<span class="bollo esito">in attesa<span class="ankh-gira" aria-hidden="true"></span></span>: la applica il cronista al suo ' +
        'prossimo giro, se il gioco è aperto; altrimenti lanciate <code>python3 mappa/cronista.py --richieste</code>';
    } else {
      stato = '<span class="bollo esito">' + (q.esito === 'fatta' ? 'fatta' : 'rifiutata') + '</span> il ' + esc(U6.dataReale(q.eseguita)) +
        (q.dettaglio ? ': ' + esc(q.dettaglio) : '') +
        (q.partita_nuova ? ' (partita nuova: n. ' + esc(q.partita_nuova) + ')' : '');
    }
    return '<li class="richiesta esito-' + (q.esito == null ? 'attesa' : q.esito === 'fatta' ? 'fatta' : 'rifiutata') + '">' +
      '<p class="cosa">' + esc(descriviRichiesta(q)) + ' <small class="nota-grigia">chiesta il ' + esc(U6.dataReale(q.creata)) + '</small></p>' +
      '<p class="nota-grigia">' + stato + '</p></li>';
  }

  function disegnaElenco() {
    var f = JSON.stringify([elenco, partita]);
    if (!applicataElenco || f === firmaElenco) return;      // prima della prima risposta non si sa nulla
    firmaElenco = f;
    var vive = elenco.partite;
    var attese = elenco.richieste.filter(function (q) { return q.esito == null; });
    var fatte = elenco.richieste.filter(function (q) { return q.esito != null; }).slice(0, 5);   // le ultime cinque
    el('riassunto-partite').textContent = vive.length + (vive.length === 1 ? ' partita' : ' partite') +
      (attese.length ? ' · ' + attese.length + (attese.length === 1 ? ' richiesta in attesa' : ' richieste in attesa') : '');
    riscrivi('elenco-partite', vive.map(vocePartita).join('') ||
      '<li class="vuoto">Ancora nessuna partita: il cronista la apre da solo alla prima partita giocata.</li>');
    riscrivi('richieste-partite', attese.concat(fatte).map(rigaRichiesta).join('') ||
      '<li class="vuoto">Nessuna richiesta.</li>');
  }

  // un avviso in basso a destra; tutto il testo entra come testo
  function avviso(titolo, testo) {
    var d = document.createElement('div'), t = document.createElement('strong');
    d.className = 'avviso';
    t.textContent = titolo;
    d.appendChild(t);
    d.appendChild(document.createElement('br'));
    d.appendChild(document.createTextNode(testo));
    el('avvisi').appendChild(d);
    setTimeout(function () { d.classList.add('via'); }, 8000);
    setTimeout(function () { d.remove(); }, 9000);
  }

  function programmaControllo() {
    clearTimeout(controllo);
    controllo = Object.keys(inAttesa).length ? setTimeout(controlla, CONTROLLO) : 0;
  }

  // finche' c'e' una richiesta in attesa si guarda ogni CONTROLLO ms (anche dopo un errore)
  function controlla() {
    caricaElenco().catch(programmaControllo);
  }

  // una richiesta appena applicata puo' aver spostato eventi, traguardi e passi: il diario riparte da capo
  // (se la partita mostrata e' stata unita, aggiorna() passa a quella viva)
  function ricarica() {
    generazione++;
    ultimoId = 0;
    eventi = [];
    firme = {};
    return aggiorna(true);
  }

  function caricaElenco() {
    var n = ++chiesteElenco;
    lettoElenco = Date.now();
    return U6.api('partite').then(function (r) {
      if (r.errore) throw new Error(r.errore);
      if (n < applicataElenco) return;
      applicataElenco = n;
      var prima = inAttesa, chiuse = [];
      elenco = { partite: r.partite || [], unite: r.unite || [], richieste: r.richieste || [] };
      inAttesa = {};
      elenco.richieste.forEach(function (q) {
        if (q.esito == null) inAttesa[q.id] = true;
        else if (prima[q.id]) chiuse.push(q);
      });
      disegnaElenco();
      programmaControllo();
      if (!chiuse.length) return;
      // il dettaglio del cronista dice gia' che cosa ha fatto o perche' no; senza, si ripete la richiesta
      chiuse.forEach(function (q) {
        avviso(q.esito === 'fatta' ? 'Richiesta applicata' : 'Richiesta rifiutata', q.dettaglio || descriviRichiesta(q) + '.');
      });
      return ricarica();
    });
  }

  function erroreModulo(testo) { var p = el('errore-partita'); p.textContent = testo; p.hidden = !testo; }

  // un paragrafo per voce, tutto come testo
  function spiega(paragrafi) {
    var box = el('spiega-modulo-partita');
    box.textContent = '';
    paragrafi.forEach(function (t) { var p = document.createElement('p'); p.textContent = t; box.appendChild(p); });
  }

  function apriModulo(m) {
    var f = el('form-partita'), p = elenco.partite.filter(function (x) { return x.id === m.partita; })[0];
    var nome = nomePartita(m.partita);
    modulo = m;
    el('campo-destinazione').hidden = m.azione !== 'unisci';
    if (m.azione === 'unisci') {
      f.destinazione.textContent = '';
      elenco.partite.forEach(function (x) {
        if (x.id === m.partita) return;
        f.destinazione.appendChild(new Option(nomePartita(x.id) + ' · dal ' + soloGiorno(x.inizio) + ' · ' + x.eventi +
          (x.eventi === 1 ? ' evento' : ' eventi'), String(x.id)));
      });
      el('titolo-modulo-partita').textContent = 'Unisci la partita n. ' + m.partita;
      spiega(['Tutto quello che il diario sa della partita ' + nome + (p ? ', ' + p.eventi + (p.eventi === 1 ? ' evento' : ' eventi') : '') +
        ', passa alla partita che scegliete qui sotto: eventi, traguardi, passi delle missioni, spunte fatte a mano e i conti degli Annali. ' +
        'La partita n. ' + m.partita + ' sparisce dall\'elenco e gli eventi delle due si mescolano in ordine di tempo.',
        'Non si torna indietro: «Dividi da qui» può soltanto separare di nuovo gli eventi da un certo punto in poi.']);
      el('conferma-partita').textContent = 'Unisci';
    } else if (m.azione === 'nuova') {
      el('titolo-modulo-partita').textContent = 'Da adesso è una partita nuova';
      spiega(['Il cronista chiude la partita ' + nome + ' così com\'è e apre una partita nuova, che parte dallo stato attuale del gioco: ' +
        'gli eventi, i passi e i traguardi da adesso in poi vanno lì.',
        'Serve quando avete cominciato un\'altra campagna e il cronista non se n\'è accorto, per esempio perché l\'Avatar ha lo stesso nome. ' +
        'Se vi sbagliate, rimediate con «Unisci a…».']);
      el('conferma-partita').textContent = 'Apri la partita nuova';
    } else {
      var dopo = eventi.filter(function (x) { return x.id >= m.evento; }).length;
      var ev = eventi.filter(function (x) { return x.id === m.evento; })[0];
      // passi e traguardi il cronista li sposta per istante (reale >= quello dell'evento), non per riga
      var conta = function (lista) { return ev ? lista.filter(function (x) { return x.reale >= ev.reale; }).length : 0; };
      var np = conta(passi), nt = conta(traguardi);
      // i traguardi di carriera stanno nella partita 0: la divisione sposta la loro riga (un evento), non loro
      var nc = eventi.filter(function (x) {
        return x.id >= m.evento && x.tipo === 'traguardo' && x.rif != null && diCarriera[x.rif];
      }).length;
      // un'unione fatta prima non si disfa: il cronista, unendo, ha gia' fuso traguardi e persone conosciute
      // nella partita di destinazione, e dividendo sposta soltanto quelli registrati dall'evento in poi
      var assorbite = unite(m.partita);
      el('titolo-modulo-partita').textContent = 'Dividi da qui';
      spiega(['Nasce una partita nuova con questo evento e tutti quelli successivi (' + dopo + (dopo === 1 ? ' evento' : ' eventi') +
        ' in tutto)' + (ev ? ': «' + ev.testo + '», ' + U6.dataReale(ev.reale) : '') + '. Gli eventi precedenti restano alla partita ' + nome + '.',
        'Passano alla partita nuova anche i passi delle missioni e i traguardi registrati da quell\'istante in poi' +
        (ev ? ' (' + np + (np === 1 ? ' passo' : ' passi') + ' e ' + nt + (nt === 1 ? ' traguardo' : ' traguardi') + ')' : '') +
        ': conta l\'ora, non la riga, quindi passano anche quelli di una riga precedente con lo stesso secondo.' +
        (nc === 1 ? ' Fra quegli eventi c\'è la riga di un traguardo di carriera: passa la riga, ma il traguardo non si sposta, perché vale per tutte le partite.' :
          nc ? ' Fra quegli eventi ci sono le righe di ' + nc + ' traguardi di carriera: passano le righe, ma i traguardi non si spostano, perché valgono per tutte le partite.' : ''),
        'Sessioni, tempo di gioco e cadute si ricontano dagli eventi di ciascuna partita. I passi a piedi, l\'esperienza ' +
        'guadagnata e i riposi, che il diario non sa dividere, restano alla partita ' + nome + '; restano lì anche le spunte ' +
        'fatte a mano, che nella partita nuova vanno rifatte.',
        'Una divisione non annulla un\'unione fatta prima' + (assorbite.length ? ' (in questa partita ' +
          (assorbite.length === 1 ? 'è stata unita la partita ' : 'sono state unite le partite ') +
          assorbite.map(function (u) { return 'n. ' + u; }).join(', ') + ')' : '') +
        ': i traguardi e le persone conosciute che l\'unione ha già fuso restano alla partita ' + nome +
        ', anche se gli eventi da cui venivano passano alla partita nuova.',
        'Si torna indietro con «Unisci a…» dal pannello delle partite.']);
      el('conferma-partita').textContent = 'Dividi';
    }
    erroreModulo('');
    el('conferma-partita').disabled = false;
    el('modulo-partita').returnValue = '';
    el('modulo-partita').showModal();
  }

  el('form-partita').querySelector('[value="annulla"]').addEventListener('click', function () { el('modulo-partita').close('annulla'); });
  // la conferma non chiude il modulo finche' la richiesta non e' registrata: un errore resta sotto gli occhi
  el('form-partita').addEventListener('submit', function (e) {
    e.preventDefault();
    var b = el('conferma-partita'), m = modulo;
    if (b.disabled || !m) return;
    var corpo = { azione: m.azione, partita: m.partita };
    if (m.azione === 'unisci') corpo.altra = +el('form-partita').destinazione.value;
    if (m.azione === 'dividi') corpo.evento = m.evento;
    b.disabled = true;                                 // niente doppio invio con due Invio
    erroreModulo('');
    U6.api('partita_richiesta', corpo).then(function (r) {
      if (r.errore || !r.id) return 'La richiesta non è stata registrata: ' + (r.errore || 'risposta inattesa') + '.';
      return '';
    }, function () {
      return 'La richiesta non è stata registrata: errore di collegamento. Riprovate.';
    }).then(function (errore) {
      if (modulo !== m) return;                        // intanto il modulo e' stato riaperto per un'altra richiesta
      b.disabled = false;
      if (errore) {
        if (!el('modulo-partita').open) el('modulo-partita').showModal();
        erroreModulo(errore);
        return;
      }
      modulo = null;
      el('modulo-partita').close('conferma');
      el('pannello-partite').open = true;              // la richiesta in attesa si vede nel pannello
      avviso('Richiesta registrata', descriviRichiesta(corpo) + ': il cronista la applica al suo prossimo giro.');
      caricaElenco().catch(programmaControllo);
    });
  });

  el('pannello-partite').addEventListener('toggle', function () {
    U6.scrivi('diario.partite', this.open);
    if (this.open && Date.now() - lettoElenco > CONTROLLO) caricaElenco().catch(function () {});
  });
  el('elenco-partite').addEventListener('click', function (e) {
    var b = e.target.closest('button[data-azione]');
    if (!b) return;
    var id = +b.dataset.partita;
    if (b.dataset.azione === 'mostra') {
      // il pulsante sparisce (la voce diventa "quella del diario qui sotto"): il fuoco, rimasto sul body, va al
      // titolo del diario, che intanto dice di chi e'
      cambiaPartita(id, true).catch(function () {}).then(function () {
        if (!document.activeElement || document.activeElement === document.body) el('titolo-diario').focus();
      });
    } else apriModulo({ azione: b.dataset.azione, partita: id });
  });
  // un ritratto che manca lascia il posto al segnaposto, non all'icona dell'immagine rotta (e la voce
  // tiene la sua griglia); 'error' non risale: si ascolta in cattura
  el('elenco-partite').addEventListener('error', function (e) {
    if (e.target.tagName !== 'IMG') return;
    e.target.insertAdjacentHTML('afterend', SENZA_RITRATTO);
    e.target.remove();
  }, true);

  function caricaAnnotazioni() {
    return U6.api('appunti', null, { tipo: 'diario' }).then(function (r) {
      annotati = {};
      (r.appunti || []).forEach(function (a) { if (a.rif && a.rif.indexOf('evento:') === 0) annotati[a.rif.slice(7)] = a.id; });
    });
  }

  // luoghi e persone per le parole chiave; se non arrivano, le righe restano testo semplice
  function caricaNomi() {
    // reazioni.json c'e' dalla F6.2: se manca, le righe 'reazione' (che non ci sarebbero) restano senza battuta
    return Promise.all([U6.dati('luoghi'), U6.dati('personaggi'), U6.dati('reazioni').catch(function () { return null; })]).then(function (r) {
      luoghi = Array.isArray(r[0]) ? r[0] : [];
      perEn = {};
      luoghi.forEach(function (l) { if (l && l.en) perEn[l.en] = l; });
      persone = {};
      (Array.isArray(r[1]) ? r[1] : []).forEach(function (p) { if (p && p.id != null) persone[p.id] = p; });
      reazioni = {};
      ((r[2] && Array.isArray(r[2].reazioni)) ? r[2].reazioni : []).forEach(function (x) { if (x && x.id) reazioni[x.id] = x; });
    }).catch(function () { /* niente parole chiave */ });
  }

  el('filtro-eventi').addEventListener('click', function (e) {
    var b = e.target.closest('[data-tipo]');
    if (!b) return;
    filtri[b.dataset.tipo] = filtri[b.dataset.tipo] === false;
    U6.scrivi('diario.filtri', filtri);
    disegnaFiltri();
    disegnaCronaca();
  });
  el('cerca-eventi').addEventListener('input', disegnaCronaca);
  // il prompt non ha la crocetta del campo di ricerca: Esc lo svuota
  el('cerca-eventi').addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' || !this.value) return;
    e.preventDefault();
    this.value = '';
    disegnaCronaca();
  });
  // il livello di spoiler cambiato nelle Preferenze (o in un'altra scheda): si riscrivono la riga e le missioni, se le
  // missioni sono gia' arrivate
  document.addEventListener('u6:spoiler', function () {
    scriviSpoiler();
    if (applicata) { disegnaMissioni(); aggiornaAdesso(); }
    if (applicata && extra) { extra.ridisegna(); if (extra.conCapitoli()) disegnaCronaca(); }
  });
  // lo stato dal vivo, ogni 20 secondi da cielo.js: «Adesso» si ridisegna se cambiano posizione, ora o gioco acceso
  document.addEventListener('u6:vivo', function (e) {
    if (!e.detail || !e.detail.stato) return;
    vivo = e.detail;
    if (applicata) aggiornaAdesso();
  });
  // l'evento 'toggle' non risale: si ascolta in cattura
  el('adesso').addEventListener('toggle', function (e) {
    if (!e.target.classList || !e.target.classList.contains('non-cominciate')) return;
    nuoveAperte = e.target.open;
    U6.scrivi('diario.non_cominciate', nuoveAperte);
  }, true);
  // «Cosa fare adesso»: l'indizio chiaro chiesto (con «Prudente»), e il titolo di una riga di «Adesso» che porta al
  // prossimo passo della sua missione, qui sotto
  el('adesso').addEventListener('click', function (e) {
    var b = e.target.closest('button.chiarisci');
    if (b) {
      chiariti[b.dataset.chiarisci] = true;
      U6.scrivi('diario.indizi', chiariti);
      aggiornaAdesso();
      // il pulsante sparisce: il fuoco va al titolo della sua missione
      var li = b.dataset.chiarisci && el('prossimo-' + b.dataset.chiarisci.split('/')[0]);
      var t = li && li.querySelector('.titolo-cosa');
      if (t && (!document.activeElement || document.activeElement === document.body)) t.focus();
      return;
    }
    var a = e.target.closest('a.vai-prossimo');
    if (a) {
      var meta = el('prossimo-' + a.dataset.quest), titolo = meta && meta.querySelector('.titolo-cosa');
      if (!titolo) return;
      e.preventDefault();
      var chiusa = meta.closest('details.non-cominciate:not([open])');
      if (chiusa) { chiusa.open = true; nuoveAperte = true; U6.scrivi('diario.non_cominciate', true); }
      meta.scrollIntoView({ block: 'nearest' });
      titolo.focus({ preventScroll: true });
    }
  });
  el('missioni').addEventListener('click', function (e) {
    var b = e.target.closest('.rivela');
    if (b) { rivelati[b.dataset.chiave] = true; disegnaMissioni(); }
  });
  el('missioni').addEventListener('change', function (e) {
    if (!e.target.classList.contains('spunta')) return;
    var casella = e.target, valore = casella.checked;
    if (!partita) { casella.checked = !valore; return; }
    U6.api('spunta', { tipo: 'passo', partita: partita, chiave: casella.dataset.chiave, valore: valore })
      .then(function (r) { if (r.errore) throw new Error(r.errore); })
      .catch(function () { casella.checked = !valore; })        // non salvata: la casella torna com'era
      .then(function () { return aggiorna(false); }).catch(function () {});
  });
  el('partita').addEventListener('change', function () { cambiaPartita(+this.value, true).catch(function () {}); });
  el('cronaca').addEventListener('click', function (e) {
    var r = e.target.closest('button.apri-resoconto');
    if (r) { apriResoconto(r); return; }
    var m = e.target.closest('button.apri-azioni');
    if (m) { apriMenu(m); return; }
    var altre = e.target.closest('button.mostra-altre');
    if (altre) {
      // le righe in fondo erano le ultime viste: il fuoco va alla prima di quelle nuove
      var ultima = altre.closest('li').previousElementSibling, ultimaId = null;
      while (ultima && !ultima.classList.contains('evento')) ultima = ultima.previousElementSibling;
      if (ultima) ultimaId = ultima.dataset.id;
      mostrate += MOSTRA;
      disegnaCronaca();
      var dopo = ultimaId && el('cronaca').querySelector('li.evento[data-id="' + ultimaId + '"]');
      for (dopo = dopo && dopo.nextElementSibling; dopo && !dopo.classList.contains('evento'); dopo = dopo.nextElementSibling);
      if (dopo) { dopo.setAttribute('tabindex', '-1'); dopo.focus(); }
    }
  });
  // in stampa la cronaca intera, non la pagina disegnata (fino a 5.000 righe: oltre, la stampa sarebbe di mille fogli)
  window.addEventListener('beforeprint', function () {
    if (eventi.length <= mostrate || eventi.length > 5000) return;
    mostrate = eventi.length;
    disegnaCronaca();
  });
  // annotare una riga: l'annotazione nasce gia' con l'evento citato e il tag "diario"; il resto lo scrive il giocatore
  function annota(id) {
    id = String(id);
    if (annotati[id]) { location.href = 'quaderno.php#appunto=' + annotati[id]; return; }
    if (inVolo[id]) return;                    // doppio clic: l'annotazione e' gia' in arrivo
    var ev = perId[id];
    if (!ev) return;
    var g = ev.gioco ? ev.gioco.split(' ') : [];
    inVolo[id] = true;
    U6.api('appunto_salva', { tipo: 'diario', titolo: ev.testo.slice(0, 110), rif: 'evento:' + id, tag: ['diario'],
      testo: '> ' + ev.testo + '\n> ' + U6.dataReale(ev.reale) + (g.length === 2 ? ' · in Britannia: ' + U6.dataGioco(g[0], g[1]) : '') + '\n\n' })
      .then(function (r) {
        if (!r.id) { delete inVolo[id]; if (r.errore) alert(r.errore); return; }
        annotati[id] = r.id;
        location.href = 'quaderno.php#appunto=' + r.id;
      }).catch(function () { delete inVolo[id]; });
  }
  // le righe annullate dai caricamenti (onda 3): l'elenco arriva a ogni lettura (api.php 'annullate'); true se e' cambiato
  // (succede solo caricando un salvataggio): allora la cronaca si ridisegna, perche' cambiano anche i titoli dei capitoli
  var firmaAnnullate = '';
  function segnaAnnullate(lista) {
    var firma = (Array.isArray(lista) ? lista : []).join(',');
    if (firma === firmaAnnullate) return false;
    firmaAnnullate = firma;
    annullateNote = {};
    (lista || []).forEach(function (id) { annullateNote[id] = true; });
    disegnaSceltaAnnullate();
    return true;
  }
  // l'interruttore delle righe annullate: c'e' solo quando ce n'e' qualcuna
  function disegnaSceltaAnnullate() {
    var box = el('scelta-annullate'), n = Object.keys(annullateNote).length;
    if (!box) return;
    box.hidden = !n;
    if (!n) return;
    box.innerHTML = '<label class="interruttore"><input type="checkbox" id="nascondi-annullate"' + (nascondiAnnullate ? ' checked' : '') +
      '> Nascondi le righe annullate dai caricamenti <span class="nota-grigia">(' + n + ')</span></label>';
  }
  if (el('scelta-annullate')) {
    el('scelta-annullate').addEventListener('change', function (e) {
      if (e.target.id !== 'nascondi-annullate') return;
      nascondiAnnullate = e.target.checked;
      U6.scrivi('diario.annullate', nascondiAnnullate);
      disegnaCronaca();
    });
  }
  // tornando dal Quaderno con "indietro" la pagina puo' riprendere dalla cache com'era: si rileggono le annotazioni
  window.addEventListener('pageshow', function (e) {
    if (!e.persisted) return;
    inVolo = {};
    caricaAnnotazioni().then(disegnaCronaca, function () {});
  });

  // le colonne delle statistiche si rimisurano quando cambia la larghezza o il pixel di gioco (fuori dalla
  // richiamata dell'osservatore: cambiare le colonne cambia l'altezza della scheda, che si osserva)
  if (window.ResizeObserver) new ResizeObserver(function () { requestAnimationFrame(colonneStat); }).observe(el('statistiche'));
  document.addEventListener('u6:preferenze', function () { requestAnimationFrame(colonneStat); });

  if (typeof U6.DiarioExtra === 'function') {
    extra = U6.DiarioExtra({
      partita: function () { return partita; }, ultimoId: function () { return ultimoId; },
      eventi: function () { return eventi; }, passi: function () { return passi; }, persone: function () { return persone; },
      indizi: function () { return indizi; }, catalogo: function () { return catalogo; }, livello: livelloSpoiler,
      missioniAperte: function () { return missioniAperte(passiFatti()); },
      disegnaCronaca: disegnaCronaca, annullate: function () { return annullateNote; },
      ridisegnaAdesso: function () { delete firme.adesso; if (applicata) aggiornaAdesso(); }
    });
  }
  el('pannello-partite').open = U6.leggi('diario.partite', false) === true;
  scriviSpoiler();
  leggiAncora();
  window.addEventListener('hashchange', function () { vaiAllAncora().catch(function () {}); });
  // prima del primo disegno anche il livello di spoiler (comune.js lo conosce gia' se la pagina lo porta con se',
  // altrimenti lo chiede al server): senza, i passi da fare comparirebbero per un attimo
  // gli indizi dei passi (dati/indizi.json): se il file manca, «Cosa fare adesso» mostra i passi senza indizi
  function caricaIndizi() {
    return U6.dati('indizi').then(function (d) {
      indizi = d && typeof d === 'object' && !Array.isArray(d) ? d : {};
      statoIndizi = 'pronti';
    }, function () { indizi = {}; statoIndizi = 'assenti'; });
  }
  // lo stato dal vivo, subito (poi arriva con u6:vivo): non si aspetta, «Adesso» si ridisegna quando c'e'
  U6.api('vivo').then(function (r) {
    if (!r || !r.stato || vivo) return;
    vivo = r;
    if (applicata) aggiornaAdesso();
  }).catch(function () { /* senza stato dal vivo, «Adesso» lo dice */ });

  U6.dati('catalogo').catch(function () { return { quest: [], traguardi: [] }; }).then(function (c) {
    catalogo = c && Array.isArray(c.quest) ? c : { quest: [], traguardi: [] };
    return Promise.all([caricaNomi(), caricaAnnotazioni().catch(function () { /* senza annotazioni i link dicono tutti 'annota' */ }),
      caricaIndizi(), typeof U6.spoilerPronto === 'function' ? U6.spoilerPronto().catch(function () {}) : null]);
  }).then(function () { scriviSpoiler(); return giro(); }).then(function () {
    U6.giro(giro, 5000);   // fermo a scheda nascosta, ogni 15 s a gioco spento (onda 1, D4)
  });
}());
