/* Funzioni comuni alle pagine del sito (window.U6).
   Si carica nella testa della pagina (inc/comune.php): applica subito le preferenze del visitatore, prima del
   disegno; il resto (testata, cornici, pannello delle preferenze) parte quando il documento e' pronto.
   La guida dei componenti grafici e di queste funzioni e' in mappa/studio/COMPONENTI.md. */
(function () {
  'use strict';

  var MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto',
    'settembre', 'ottobre', 'novembre', 'dicembre'];

  function el(id) { return document.getElementById(id); }

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function normalizza(s) {
    return String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  }

  function maiuscola(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }

  function leggi(k, def) {
    try { var v = localStorage.getItem('u6mappa.' + k); return v === null ? def : JSON.parse(v); } catch (e) { return def; }
  }
  function scrivi(k, v) {
    try { localStorage.setItem('u6mappa.' + k, JSON.stringify(v)); } catch (e) { /* niente */ }
  }

  // opzioni.keepalive: la richiesta sopravvive alla chiusura della pagina (corpo sotto i 64 KB)
  function api(azione, corpo, parametri, opzioni) {
    var url = 'api.php?azione=' + encodeURIComponent(azione);
    Object.keys(parametri || {}).forEach(function (k) { url += '&' + k + '=' + encodeURIComponent(parametri[k]); });
    var opz = { credentials: 'same-origin', headers: {} };
    if (opzioni && opzioni.keepalive) opz.keepalive = true;
    if (corpo) {
      opz.method = 'POST';
      opz.headers['Content-Type'] = 'application/json';
      opz.headers['X-Richiesta'] = 'u6mappa';
      opz.body = JSON.stringify(corpo);
    }
    return fetch(url, opz).then(function (r) { return r.json(); });
  }

  function dati(nome) {
    return fetch('dati/' + nome + '.json', { credentials: 'same-origin' }).then(function (r) {
      if (!r.ok) throw new Error(nome + ': ' + r.status);
      return r.json();
    });
  }

  // "2026-09-24T04:12:00Z" -> "24/09/2026, 06:12" (ora locale del browser)
  function dataReale(iso, conSecondi) {
    var d = new Date(iso);
    if (isNaN(d)) return '';
    var due = function (n) { return String(n).padStart(2, '0'); };
    return due(d.getDate()) + '/' + due(d.getMonth() + 1) + '/' + d.getFullYear() + ', ' +
      due(d.getHours()) + ':' + due(d.getMinutes()) + (conSecondi ? ':' + due(d.getSeconds()) : '');
  }

  // data di gioco "M-GG-AAAA" + ora "HH:MM" -> "4 luglio 161, ore 8:00"
  // (il calendario di Britannia ha i nostri dodici mesi, l'anno conta dalla fondazione)
  function dataGioco(data, ora) {
    var m = /^(\d+)-(\d+)-(\d+)$/.exec(data || '');
    var t = ora ? ', ore ' + String(ora).replace(/^0(\d)/, '$1') : '';
    if (!m) return (data || '') + t;
    return (+m[2]) + ' ' + (MESI[+m[1] - 1] || ('mese ' + m[1])) + ' ' + (+m[3]) + t;
  }

  // --- conti e barre (onda 3, sito.md proposta 4 e difetto 8) --------------------------------------------------------
  // Un conto «n/soglia» si scrive in un modo solo su tutto il sito: misuraConto() da' la forma breve e quella per
  // esteso (in ore per le condizioni a tempo, come i Traguardi), contoBarra() la barra con il conto accanto. Il conto ha
  // una larghezza fissa, --cifre caratteri di 8 pixel di gioco (il carattere dei numeri e' monospazio): chi fa un elenco
  // la mette sull'elenco (cifre(brevi): i caratteri del conto piu' lungo), cosi' le barre finiscono tutte allo stesso
  // punto e il conto e' allineato a destra a pixel interi
  var ORE_STAT = { secondi_totali: 3600, sessione_max: 3600, secondi_di_gioco: 3600, minuti_sotto: 60, minuti_notte: 60 };
  function misuraConto(c, n, max) {
    c = c || {};
    var min = +c.min, u = c.tipo === 'stat' ? ORE_STAT[c.nome] || 0 :
      c.tipo === 'carriera' && c.fatto === 'ore' ? (!(min > 0) ? 0 : max === min * 3600 ? 3600 : max === min * 60 ? 60 : 1) : 0;
    if (!u) return [n + '/' + max, n + ' su ' + max];
    var a = Math.floor(n / u), b = Math.round(max / u);
    return [a + '/' + b + ' ore', a + (a === 1 ? ' ora' : ' ore') + ' su ' + b];
  }
  function contoBarra(n, max, etichetta, misura) {
    var m = misura || misuraConto(null, n, max), pc = max ? Math.min(100, 100 * n / max) : 0;
    return '<span class="riga-barra"><span class="barra-conto" role="progressbar" aria-valuemin="0" aria-valuemax="' + max +
      '" aria-valuenow="' + n + '" aria-valuetext="' + esc(m[1]) + '" aria-label="' + esc(etichetta) + '"><span style="--parte:' +
      (Math.round(pc * 100) / 100) + '"></span></span><span class="numero conto-riga" aria-hidden="true">' + esc(m[0]) + '</span></span>';
  }
  // Onda 3 (campo.md 12): i nemici abbattuti sono le uccisioni della compagnia meno quelle di chi non era un nemico (la
  // metrica 'pacifici' del cubo, stesse chiavi: specie e chi). Un cronista di prima non la scrive, e non si toglie niente
  function senzaPacifici(uccisioni, pacifici) {
    var via = {};
    (pacifici || []).forEach(function (x) { var k = x.k1 + '|' + x.k2; via[k] = (via[k] || 0) + (+x.n || 0); });
    return (uccisioni || []).map(function (x) {
      var k = x.k1 + '|' + x.k2, meno = Math.min(+x.n || 0, via[k] || 0), y = {};
      if (!meno) return x;
      via[k] -= meno;
      Object.keys(x).forEach(function (c) { y[c] = x[c]; });
      y.n = x.n - meno;
      return y;
    }).filter(function (x) { return x.n > 0; });
  }
  function cifre(brevi) { return (brevi || []).reduce(function (x, b) { return Math.max(x, String(b).length); }, 1); }

  function tagDaTesto(s) {
    var visti = {};
    return String(s || '').split(',').map(function (t) { return t.trim().toLowerCase().replace(/^#/, ''); })
      .filter(function (t) { if (!t || visti[t]) return false; visti[t] = true; return true; });
  }

  // gli #hashtag scritti nel testo, in minuscolo e senza doppioni; quelli dentro un [[collegamento]]
  // fanno parte del titolo collegato e non contano (come in markdown(), che non li evidenzia)
  function tagInLinea(testo) {
    var tag = [], m, re = /(^|\s)#([\p{L}\d_-]+)/gu;
    var s = String(testo || '').replace(/\[\[(.+?)\]\]/g, '\u0001');   // come il segnaposto di inLinea()
    while ((m = re.exec(s))) if (tag.indexOf(m[2].toLowerCase()) < 0) tag.push(m[2].toLowerCase());
    return tag;
  }

  // tag del campo piu' gli #hashtag scritti nel testo
  function tagConInLinea(campo, testo) {
    var tag = tagDaTesto(campo);
    tagInLinea(testo).forEach(function (t) { if (tag.indexOf(t) < 0) tag.push(t); });
    return tag;
  }

  // i tag da mostrare nel campo: quelli salvati che non vengono da un #hashtag del testo
  // (gli altri si tolgono o si correggono nel testo, e il salvataggio li ricalcola)
  function tagDelCampo(tag, testo) {
    var inLinea = tagInLinea(testo);
    return (tag || []).filter(function (t) { return inLinea.indexOf(t) < 0; });
  }

  // grassetto, corsivo, #tag e collegamenti [[...]] dentro una riga gia' passata per esc().
  // I collegamenti si mettono da parte prima e si rimettono alla fine: il loro testo va tale e quale
  // nell'attributo data-titolo, senza markup dentro (che ne romperebbe le virgolette).
  function inLinea(s) {
    var link = [];
    return s.replace(/\[\[(.+?)\]\]/g, function (_, t) { link.push(t); return '\u0001' + (link.length - 1) + '\u0002'; })
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/(^|[^*])\*([^*]+)\*/g, '$1<em>$2</em>')
      .replace(/(^|\s)#([\p{L}\d_-]+)/gu, '$1<span class="tag-in-linea">#$2</span>')
      .replace(/\u0001(\d+)\u0002/g, function (_, i) {
        var t = link[+i];
        return t == null ? '' : '<a href="#" class="collegamento" data-titolo="' + t + '">' + t + '</a>';
      });
  }

  // Markdown minimo e sicuro: prima si fa l'escape, poi titoli, grassetto, corsivo, elenchi, link interni [[...]].
  // I caratteri \u0001 e \u0002 fanno da segnaposto in inLinea(): se arrivano dal testo si tolgono.
  function markdown(testo) {
    var righe = esc(testo).replace(/[\u0001\u0002]/g, '').split('\n'), html = [], inLista = false;
    righe.forEach(function (r) {
      var lista = /^\s*[-*]\s+(.*)$/.exec(r);
      if (lista && !inLista) { html.push('<ul>'); inLista = true; }
      if (!lista && inLista) { html.push('</ul>'); inLista = false; }
      var riga = inLinea(lista ? lista[1] : r);
      var titolo = /^(#{1,3})\s+(.*)$/.exec(r);
      var citazione = /^&gt;\s?(.*)$/.exec(riga);
      if (lista) html.push('<li>' + riga + '</li>');
      else if (citazione) html.push('<blockquote>' + citazione[1] + '</blockquote>');
      else if (titolo) html.push('<h' + (titolo[1].length + 2) + '>' + inLinea(titolo[2]) + '</h' + (titolo[1].length + 2) + '>');
      else if (riga.trim() === '') html.push('<br>');
      else html.push('<p>' + riga + '</p>');
    });
    if (inLista) html.push('</ul>');
    return html.join('');
  }

  // elenco dei tag gia' usati, per i suggerimenti dei campi
  function riempiTagNoti(lista, tags) {
    if (!lista) return;
    lista.innerHTML = tags.map(function (t) { return '<option value="' + esc(t) + '">'; }).join('');
  }

  // --- le agende dei personaggi, col giorno della settimana (F6.0, D40) -----------------------------------------
  // Dove sta un personaggio a un'ora di un giorno: una sola regola per la Mappa (app.js), il Diario (diario.js) e i
  // Personaggi (personaggi.js). Una voce d'agenda di dati/personaggi.json e' [ora, giorno della settimana (0 = ogni
  // giorno, 1-7), lavoro, x, y, z], nell'ordine del file del gioco (per ora, poi per giorno). La regola e' quella del
  // gioco originale, che la nostra ScummVM segue (mappa/studio/PROGETTO_F6.md §3.8 e D40; getScheduleDayPos,
  // N:actors/actor.cpp:1298-1332): a ogni cambio d'ora valgono solo le voci di quell'ora con giorno 0 o con il giorno
  // di oggi; se non ce n'e' nessuna, il personaggio resta dove si trova. A un'ora data sta quindi dove lo ha mandato
  // l'ultima voce che valeva, andando indietro ora per ora e giorno per giorno: al piu' una settimana, in cui ogni
  // voce vale.
  // Il giorno della settimana e' quello del gioco, GameClock::update_day_of_week (N:core/game_clock.cpp:326-329): il
  // giorno del mese modulo 7, con 7 al posto di 0. I mesi hanno 28 giorni (inc_day, :221-232) e l'anno dodici mesi
  // (inc_month, :237-246): la settimana corre senza salti, il 1º di ogni mese e' il 1º giorno e il 4 luglio della
  // partita nuova il 4º: le voci del giorno 2 valgono il 2 luglio, quelle del 4 il 4 luglio, quella del 5 il 5 e non
  // il 3; e dopo la prima settimana l'11 luglio e' il 4º giorno (zingari a Trinsic, Mandrake a Paws) e il 13 il 6º
  // (Kador a Britain, Mandrake a Trinsic). Nessuno script Lua del gioco usa il giorno della settimana.
  var AGENDA_GIORNO_NUOVA = 4;   // senza la data: il 4 luglio 161 della partita nuova, 4º giorno della settimana
  // Chi tiene chiusa una bottega stando li': il bancone di Dr Cat (110) e' chiuso se Taynith (136) gli e' vicina
  // (src/converse/B011_Dr__Cat.u6s:6-9, NPCNEARBY; in Nuvie «vicino» a chi parla vuol dire entro 5 caselle in x e in
  // y sullo stesso livello: N:core/converse_interpret.cpp:1115-1118, Actor::is_nearby, N:actors/actor.cpp:125-136 e
  // actor.h:329). Le pagine lo dicono «secondo l'agenda».
  // anonimo: come chiamarla dove il nome non si dice (lo spoiler dei Personaggi; il Diario senza nomi dice «a
  // quest'ora non e' solo»)
  var AGENDA_COMPAGNIE = [{ png: 110, con: 136, raggio: 5, luogo: 'a Paws', chiude: 'il bancone è chiuso', anonimo: 'una zingara' }];

  // il giorno della settimana (1-7) da "M-GG-AAAA" (anche seguita dall'ora: "7-04-0161 08:10"), da { giorno } o dal
  // giorno del mese (un numero); null se non si legge
  function agendaSettimana(data) {
    var g = typeof data === 'number' ? data : data && typeof data === 'object' ? +data.giorno :
      +((/^\s*\d{1,2}-(\d{1,2})-\d+/.exec(String(data || '')) || [])[1]);
    return g >= 1 && g <= 28 && g === Math.floor(g) ? (g - 1) % 7 + 1 : null;
  }
  // le voci valide, in ordine di ora (a parita' d'ora, nell'ordine del file, come le legge il motore)
  function agendaVoci(agenda) {
    return (Array.isArray(agenda) ? agenda : []).filter(function (v) {
      return Array.isArray(v) && v.length >= 6 && v[0] >= 0 && v[0] < 24;
    }).map(function (v, i) { return [v, i]; }).sort(function (a, b) { return a[0][0] - b[0][0] || a[1] - b[1]; })
      .map(function (x) { return x[0]; });
  }
  // l'agenda ha voci legate a un giorno della settimana?
  function agendaConGiorno(agenda) { return agendaVoci(agenda).some(function (v) { return v[1] > 0; }); }
  // la voce che vale all'ora 'ora' (0-23) del giorno 'settimana' (1-7); null senza voci
  function agendaVoce(agenda, ora, settimana) {
    var voci = agendaVoci(agenda), scelta = null, i;
    if (!voci.length || !(ora >= 0 && ora < 24)) return null;
    ora = Math.floor(ora);
    var g = settimana >= 1 && settimana <= 7 ? Math.floor(settimana) : AGENDA_GIORNO_NUOVA, h = ora;
    for (var n = 0; n < 7 * 24; n++) {
      for (i = 0; i < voci.length; i++) if (voci[i][0] === h && (!voci[i][1] || voci[i][1] === g)) scelta = voci[i];
      if (scelta) return scelta;
      if (--h < 0) { h = 23; g = g === 1 ? 7 : g - 1; }
    }
    return null;
  }
  // il momento per cui chiedere le agende, da uno stato ({ data, ora }: vivo.json, la memoria della cronaca, una
  // schermata) e dalle scelte della pagina ({ ora, settimana } scelte a mano):
  // { ora (0-23, o null se non si sa), settimana (1-7), settimanaNota, senzaStato }
  function agendaQuando(stato, scelte) {
    var s = stato && typeof stato === 'object' ? stato : {}, c = scelte || {};
    var o = /(?:^|\s)(\d{1,2}):\d{2}/.exec(String(s.ora || '')), ora = o && +o[1] < 24 ? +o[1] : null;
    if (typeof c.ora === 'number' && c.ora >= 0 && c.ora < 24) ora = Math.floor(c.ora);
    var settimana = c.settimana >= 1 && c.settimana <= 7 ? Math.floor(c.settimana) : agendaSettimana(s.data);
    return { ora: ora, settimana: settimana || AGENDA_GIORNO_NUOVA, settimanaNota: !!settimana, senzaStato: !stato };
  }
  // dove sta il personaggio p (una voce di dati/personaggi.json) nel momento q: { x, y, z, voce }; senza agenda o
  // senza l'ora, dove lo mette il file, con voce null
  function agendaDove(p, q) {
    var v = p && q && q.ora !== null ? agendaVoce(p.agenda, q.ora, q.settimana) : null;
    return v ? { x: v[3], y: v[4], z: v[5], voce: v } : { x: p ? p.x : null, y: p ? p.y : null, z: p ? p.z : null, voce: null };
  }
  // chi, secondo l'agenda, sta col personaggio id nel momento q e gli tiene chiusa la bottega:
  // { con (il numero), nome, anonimo, luogo, chiude } o null; trova(n) da' la voce n di dati/personaggi.json
  function agendaCompagnia(id, q, trova) {
    if (!q || q.ora === null || typeof trova !== 'function') return null;
    for (var i = 0; i < AGENDA_COMPAGNIE.length; i++) {
      var c = AGENDA_COMPAGNIE[i], a = c.png === +id ? trova(c.png) : null, b = a ? trova(c.con) : null;
      if (!b || !a.agenda || !b.agenda) continue;
      var pa = agendaDove(a, q), pb = agendaDove(b, q);
      if (pa.z === pb.z && Math.abs(pa.x - pb.x) <= c.raggio && Math.abs(pa.y - pb.y) <= c.raggio) {
        return { con: c.con, nome: b.nome || c.anonimo, anonimo: c.anonimo, luogo: c.luogo, chiude: c.chiude };
      }
    }
    return null;
  }
  // «il 4º giorno della settimana»
  function agendaGiorno(settimana) { return 'il ' + settimana + 'º giorno della settimana'; }
  // la regola delle agende, a parole (per chi ha voci legate a un giorno), col giorno del momento q se non si sa
  function agendaSpiega(q) {
    return 'Le voci con un giorno della settimana valgono solo quel giorno, e a un\'ora senza voce si resta dove si è.' +
      (q.settimanaNota ? '' : ' Il giorno non si sa: vale il ' + q.settimana + 'º, quello del 4 luglio della partita nuova.');
  }
  // «secondo l'agenda Taynith è con lui, e il bancone è chiuso» (c di agendaCompagnia; anonimo: senza il nome, per lo
  // spoiler: «a quest'ora non è solo»)
  function agendaTestoCompagnia(c, anonimo) {
    return anonimo ? 'secondo l\'agenda a quest\'ora non è solo, e ' + c.chiude :
      'secondo l\'agenda ' + c.nome + ' è con lui, e ' + c.chiude;
  }
  // le ore della settimana in cui, secondo l'agenda, il personaggio id ha compagnia (agendaCompagnia):
  // { c (la prima), ore: 168 vero/falso, (giorno - 1) * 24 + ora } o null se mai
  function agendaSettimanaCompagnia(id, trova) {
    var ore = [], c = null, g, h, x;
    for (g = 1; g <= 7; g++) {
      for (h = 0; h < 24; h++) {
        x = agendaCompagnia(id, { ora: h, settimana: g }, trova);
        if (x && !c) c = x;
        ore.push(!!x);
      }
    }
    return c ? { c: c, ore: ore } : null;
  }
  // le ore di agendaSettimanaCompagnia a parole: «ogni giorno dalle 20 all'una e dalle 11 a mezzogiorno», «dalle 20 del
  // 5º giorno della settimana all'una del 6º e dalle 11 a mezzogiorno del 6º»
  function agendaTestoOre(ore) {
    var da = function (h) { return h === 0 ? 'da mezzanotte' : h === 1 ? 'dall\'una' : h === 12 ? 'da mezzogiorno' : 'dalle ' + h; };
    var a = function (h) { return h === 0 ? 'a mezzanotte' : h === 1 ? 'all\'una' : h === 12 ? 'a mezzogiorno' : 'alle ' + h; };
    // i tratti [inizio, fine) di un giro di n ore (fine puo' passare n: il tratto gira)
    var tratti = function (v) {
      var n = v.length, r = [], i, j;
      if (v.every(Boolean)) return null;
      for (i = 0; i < n; i++) {
        if (!v[i] || v[(i + n - 1) % n]) continue;
        for (j = i; v[j % n]; j++) { /* fino alla prima ora senza */ }
        r.push([i, j]);
      }
      return r;
    };
    var ognuno = true, h, g;
    for (h = 0; h < 24; h++) for (g = 1; g < 7; g++) if (ore[g * 24 + h] !== ore[h]) ognuno = false;
    var unisci = function (parti) { return parti.length > 1 ? parti.slice(0, -1).join(', ') + ' e ' + parti[parti.length - 1] : parti[0] || ''; };
    if (ognuno) {
      var t = tratti(ore.slice(0, 24));
      return t === null ? 'sempre' : 'ogni giorno ' + unisci(t.map(function (x) { return da(x[0]) + ' ' + a(x[1] % 24); }));
    }
    var w = tratti(ore);
    if (w === null) return 'sempre';
    return unisci(w.map(function (x) {
      var g1 = Math.floor(x[0] / 24) % 7 + 1, h1 = x[0] % 24, f = x[1] % 168, g2 = Math.floor(f / 24) + 1, h2 = f % 24;
      // la fine a mezzanotte e' ancora del giorno dell'inizio («dalle 20 a mezzanotte del 5º»)
      if (h2 === 0 && x[1] - x[0] <= 24) return da(h1) + ' ' + a(0) + ' del ' + g1 + 'º';
      return g1 === g2 && x[1] - x[0] < 24 ? da(h1) + ' ' + a(h2) + ' del ' + g1 + 'º' : da(h1) + ' del ' + g1 + 'º ' + a(h2) + ' del ' + g2 + 'º';
    })).replace(/º/, 'º giorno della settimana');
  }
  var Agenda = { settimana: agendaSettimana, voci: agendaVoci, conGiorno: agendaConGiorno,
    voce: agendaVoce, quando: agendaQuando, dove: agendaDove, compagnia: agendaCompagnia, giorno: agendaGiorno,
    spiega: agendaSpiega, testoCompagnia: agendaTestoCompagnia,
    settimanaCompagnia: agendaSettimanaCompagnia, testoOre: agendaTestoOre };

  // --- le botteghe (F6.6: PROGETTO_F6.md §3.8, D35-D39) ----------------------------------------------------------------
  // Una regola sola per il libro «Botteghe» del Manuale (manuale.js), lo strato «Botteghe» della Mappa (app.js) e la
  // sezione «Bottega» della scheda dei Personaggi (personaggi.js), sui dati di dati/botteghe.json (lo scrive
  // mappa/strumenti/genera_botteghe.py, che ne dice il formato nel docstring, «Il file», righe 31-130):
  // - quando una bottega e' aperta. Si compra solo da chi fa il lavoro giusto (la variabile 32 dei dialoghi,
  //   U6TALK_VAR_WORKTYPE, core/converse.h:72: botteghe.md §2.5, righe 160-176), e a letto non si parla
  //   (core/events.cpp:603-609): 'lavora' apre coi soli lavori delle fasce di 'banco'; 'sveglio' quando non dorme
  //   (0x91); 'non_durante' quando non dorme e non fa uno dei 'lavori_vietati'. Il lavoro e' quello della voce d'agenda
  //   che vale nel momento (U6.Agenda, qui sopra, col giorno della settimana). Dr Cat ha in piu' Taynith
  //   (AGENDA_COMPAGNIE): quando gli sta vicina il bancone e' chiuso «secondo l'agenda». Senza agenda il bottegaio sta
  //   sempre al suo posto, e apre sempre;
  // - come si scrivono un prezzo, una voce e le sue note;
  // - che cosa lascia vedere il livello di spoiler (D38 a, botteghe.md §11, righe 504-518): con «Nessuno» solo le
  //   botteghe dei PNG gia' incontrati (delle altre l'insegna e la citta', «???» al posto del nome, niente listino) e
  //   nessuna voce di livello 1 o 2; con «Prudente» le botteghe ordinarie, le voci di livello 1 col solo nome e quelle di
  //   livello 2 nascoste e contate; con «Tutto» ogni cosa, anche i giri di denaro (D39 a). Una voce (o una bottega) con
  //   il suo passo, 'scopre' o 'missione' ('quest/passo' del catalogo, o 'quest': basta un suo passo), si scopre a ogni
  //   livello, come nel Diario, appena uno dei due e' compiuto ('missione' non viene mai prima di 'scopre'). Una voce
  //   che non dice il livello ha quello della bottega (che genera_botteghe.py scrive solo quando e' il piu' basso delle
  //   sue voci).
  // Il formato dei dati e' nell'intestazione di mappa/strumenti/genera_botteghe.py («Il file»).
  var BOTTEGA_DORME = 0x91;
  // i servizi e gli altri tipi di voce, a parole
  var BOTTEGA_SERVIZI = { cura: 'Cura delle ferite', antidoto: 'Cura del veleno', resurrezione: 'Resurrezione',
    letto: 'Un letto per la notte', cavallo: 'Un cavallo' };
  var BOTTEGA_TIPI = { consulto: 'Consulto', offerta: 'Un\'offerta', paga: 'Una ricompensa', gioco: 'Un gioco',
    furto: 'Un furto', lavorazione: 'Lavorazione', atto: 'Atto', servizio: 'Servizio' };
  // le insegne che il foglio ridotto icone.png ha di sicuro, per chiave o nome dell'insegna (la tessera dell'oggetto
  // dell'insegna, se icone.png o sprite.png la hanno, viene prima): la birra 642, l'amuleto ankh 592, la spada 554,
  // l'arco 552, il libro di magia 568, la pagnotta 656, il letto 704, il cavallo 2021, la scialuppa 1874, lo zaino 623,
  // la pala 628, la pergamena 691, la sfera di cristallo 694, le monete d'oro 608 per ultime
  var BOTTEGA_INSEGNE = [[/tavern|osteri|locand.*bir|birr/, 642], [/guarit|guarig|cura|tempi/, 592],
    [/armi|armat|armaiol|fabbr|spad/, 554], [/arc|frecc/, 552], [/mag|incant|reagent|alchim/, 568],
    [/forn|pane|panett|cibo|aliment|provvist|macell|drogh/, 656], [/locand|letto|ostell|allogg/, 704],
    [/stall|cavall|scuder/, 2021], [/cantier|nav|ascia|scialupp/, 1874], [/empori|bazar|merci|negozi/, 623],
    [/scav|miner|pala|attrezz|artigian/, 628], [/indovin|veggent|sfera/, 694], [/notizi|scrib|carta|consult/, 691]];
  // la voce che scatta all'ora h del giorno g (l'ultima di quell'ora con giorno 0 o g), o null
  function agendaScatta(voci, h, g) {
    var s = null;
    for (var i = 0; i < voci.length; i++) if (voci[i][0] === h && (!voci[i][1] || voci[i][1] === g)) s = voci[i];
    return s;
  }
  // l'agenda della settimana in un giro solo: le voci delle 168 ore (indice (giorno - 1) * 24 + ora), come agendaVoce
  // ora per ora; null senza voci
  function agendaOreVoci(agenda) {
    var voci = agendaVoci(agenda), out = [], g, h;
    if (!voci.length) return null;
    // la voce di fine settimana vale all'inizio, finche' a un'ora non ne scatta un'altra
    var v = agendaVoce(voci, 23, 7);
    for (g = 1; g <= 7; g++) for (h = 0; h < 24; h++) { v = agendaScatta(voci, h, g) || v; out.push(v); }
    return out;
  }
  // i lavori con cui una bottega 'lavora' vende: 'lavori' (i lavori che il dialogo controlla), o quelli delle fasce di
  // 'banco'
  function bottegaLavori(b) {
    var l = [];
    if (b && Array.isArray(b.lavori) && b.lavori.length) return b.lavori.map(Number);
    (b && Array.isArray(b.banco) ? b.banco : []).forEach(function (f) {
      [].concat(f && f.lavoro != null ? f.lavoro : []).forEach(function (x) { if (l.indexOf(+x) < 0) l.push(+x); });
    });
    return l;
  }
  // la bottega apre col lavoro dato (null: senza agenda)?
  function bottegaApreCol(b, lavoro) {
    if (lavoro === null || lavoro === undefined) return true;
    var r = b && b.regola, n = +lavoro;
    if (r === 'lavora') {
      var l = bottegaLavori(b);
      return l.length ? l.indexOf(n) >= 0 : n !== BOTTEGA_DORME;
    }
    if (n === BOTTEGA_DORME) return false;
    if (r === 'non_durante') return (b.lavori_vietati || []).map(Number).indexOf(n) < 0;
    return true;
  }
  // La settimana della bottega b: p e' il bottegaio (la voce di dati/personaggi.json, o null), trova(n) la
  // voce n di personaggi.json (per la compagnia di Dr Cat). { lavoro: 168 vero/falso (apre col lavoro dell'agenda),
  // aperta: 168 vero/falso (e nessuno gli tiene chiuso il bancone), compagnia: 168 (la compagnia o null), voci: 168 voci
  // d'agenda (o null senza agenda) }
  function bottegaSettimana(b, p, trova) {
    var voci = p && Array.isArray(p.agenda) ? agendaOreVoci(p.agenda) : null, lav = [], ap = [], comp = [];
    var conCompagnia = typeof trova === 'function' && AGENDA_COMPAGNIE.some(function (c) { return c.png === +b.png; });
    for (var i = 0; i < 168; i++) {
      var v = voci ? voci[i] : null, si = bottegaApreCol(b, v ? v[2] : null);
      var c = conCompagnia ? agendaCompagnia(b.png, { ora: i % 24, settimana: Math.floor(i / 24) + 1 }, trova) : null;
      lav.push(si);
      comp.push(c);
      ap.push(si && !c);
    }
    return { lavoro: lav, aperta: ap, compagnia: comp, voci: voci };
  }
  // il posto del banco: quello della voce v, o del bottegaio senza agenda, o della prima fascia di 'banco'
  function bottegaPosto(b, p, v) {
    if (v) return { x: v[3], y: v[4], z: v[5] };
    if (p && typeof p.x === 'number') return { x: p.x, y: p.y, z: p.z };
    var f = b && Array.isArray(b.banco) ? b.banco[0] : null;
    return f && typeof f.x === 'number' ? { x: f.x, y: f.y, z: f.z || 0 } : null;
  }
  // La bottega nel momento q (U6.Agenda.quando): { aperta, compagnia (chi gli tiene chiuso il bancone), voce, dove
  // ({ x, y, z }: aperta, dove sta; chiusa, il posto del banco in cui riapre), cambia ({ ora, settimana, tra (ore) }:
  // quando chiude o apre, o null se mai), settimana }; null se l'ora non si sa
  function bottegaAdesso(b, p, q, trova) {
    if (!b || !q || q.ora === null || q.ora === undefined) return null;
    var s = bottegaSettimana(b, p, trova), i = ((q.settimana || AGENDA_GIORNO_NUOVA) - 1) * 24 + Math.floor(q.ora), n;
    var r = { aperta: s.aperta[i], compagnia: s.compagnia[i], voce: s.voci ? s.voci[i] : null, cambia: null, settimana: s };
    for (n = 1; n <= 168; n++) {
      var j = (i + n) % 168;
      if (s.aperta[j] !== r.aperta) { r.cambia = { ora: j % 24, settimana: Math.floor(j / 24) + 1, tra: n }; break; }
    }
    if (r.aperta || r.compagnia || !r.cambia || !s.voci) r.dove = bottegaPosto(b, p, r.voce);
    else r.dove = bottegaPosto(b, p, s.voci[(i + r.cambia.tra) % 168]);
    return r;
  }
  function bottegaOra(h) { return h === 0 ? 'a mezzanotte' : h === 1 ? 'all\'una' : h === 12 ? 'a mezzogiorno' : 'alle ' + h; }
  // «chiude all'una», «apre alle 8», «apre alle 12 del 4º giorno della settimana» (r di bottegaAdesso): il giorno si
  // dice quando il cambio e' fra 24 ore o piu' (fra 24 ore esatte l'ora e' la stessa di adesso: Mandrake alle
  // 00:00 del 1º giorno «chiude a mezzanotte del 2º»)
  function bottegaTestoCambio(r) {
    if (!r) return '';
    if (!r.cambia) return r.aperta ? 'non chiude mai' : 'in questa settimana non apre';
    var c = r.cambia;
    return (r.aperta ? 'chiude ' : 'apre ') + bottegaOra(c.ora) + (c.tra >= 24 ? ' del ' + c.settimana + 'º giorno della settimana' : '');
  }
  // lo stato a parole (r di bottegaAdesso): «aperta, chiude all'una», «chiusa, apre alle 8», e per Dr Cat
  // «chiusa secondo l'agenda: Taynith è con lui; apre a mezzogiorno» (anonimo: «a quest'ora non è solo», per lo spoiler)
  function bottegaTestoStato(r, anonimo) {
    if (!r) return '';
    var c = r.compagnia, t;
    if (r.aperta) t = 'aperta, ' + bottegaTestoCambio(r);
    else if (c) {
      t = 'chiusa secondo l\'agenda: ' + (anonimo ? 'a quest\'ora non è solo' : c.nome + ' è con lui') + '; ' + bottegaTestoCambio(r);
    } else t = 'chiusa, ' + bottegaTestoCambio(r);
    return t;
  }
  // lo stato della bottega dipende dal giorno della settimana? Si', se l'agenda del bottegaio p ha voci legate a un giorno,
  // o se le ha chi gli tiene chiuso il bancone (Taynith per Dr Cat); trova(n) la voce n di dati/personaggi.json
  function bottegaColGiorno(b, p, trova) {
    if (p && agendaConGiorno(p.agenda)) return true;
    return typeof trova === 'function' && AGENDA_COMPAGNIE.some(function (c) {
      var x = c.png === +b.png ? trova(c.con) : null;
      return !!x && agendaConGiorno(x.agenda);
    });
  }
  // i tratti [inizio, fine) delle ore vere di un giro di n ore (la fine puo' passare n: il tratto gira); null se tutte
  // vere (come in agendaTestoOre, che resta com'e' per chi la usa)
  function bottegaTratti(v) {
    var n = v.length, r = [], i, j;
    if (v.every(Boolean)) return null;
    for (i = 0; i < n; i++) {
      if (!v[i] || v[(i + n - 1) % n]) continue;
      for (j = i; v[j % n]; j++) { /* fino alla prima ora falsa */ }
      r.push([i, j]);
    }
    return r;
  }
  function bottegaUnisci(parti) { return parti.length > 1 ? parti.slice(0, -1).join(', ') + ' e ' + parti[parti.length - 1] : parti[0] || ''; }
  function bottegaDa(h) { return h === 0 ? 'da mezzanotte' : h === 1 ? 'dall\'una' : h === 12 ? 'da mezzogiorno' : 'dalle ' + h; }
  // le ore di un giorno (24 vero/falso, girando la mezzanotte) a parole: «dalle 8 alle 11 e dalle 13 alle 20», «a ogni
  // ora», «mai»
  function bottegaTestoGiorno(v) {
    var t = bottegaTratti(v);
    if (t === null) return 'a ogni ora';
    if (!t.length) return 'mai';
    return bottegaUnisci(t.map(function (x) { return bottegaDa(x[0]) + ' ' + bottegaOra(x[1] % 24); }));
  }
  // «il 7º giorno», «il 2º, il 4º e il 6º giorno» (giorni 1-7)
  function bottegaGiorni(lista) {
    return bottegaUnisci(lista.map(function (g) { return 'il ' + g + 'º'; })) + ' giorno';
  }
  // chiusa al piu' tante ore al giorno, le ore si dicono al contrario: «sempre, tranne dalle 22 alle 23» (Arturos), non
  // «ogni giorno dalle 23 alle 22»
  var BOTTEGA_CHIUSA_BREVE = 4;
  // Le ore al banco a parole, dal lavoro dell'agenda (s di bottegaSettimana):
  // - uguali ogni giorno: «ogni giorno dalle 8 all'una», «sempre, tranne dalle 22 alle 23»;
  // - diverse da un giorno all'altro, ma senza tratti che passano la mezzanotte fra due giorni e con al piu' tre modi di
  //   aprire: il modo dei piu' giorni e gli altri fra parentesi, «ogni giorno dalle 8 alle 11 e dalle 13 alle 20 (il 7º
  //   giorno della settimana dalle 8 alle 11 e dalle 13 alle 19)» (Thindle, che il 7º giorno alle 19 va a cena);
  // - se no la settimana di fila (agendaTestoOre): «da mezzogiorno del 2º giorno della settimana a mezzanotte del 4º, …»
  //   (Mandrake: tre tratti lunghi, che si leggono meglio cosi').
  function bottegaTestoOre(s) {
    var v = s.lavoro, n = v.filter(Boolean).length, giorni = [], uguali = true, g, h;
    if (!n) return 'mai, secondo l\'agenda';
    if (n === 168) return 'a ogni ora';
    for (g = 0; g < 7; g++) giorni.push(v.slice(g * 24, g * 24 + 24));
    for (g = 1; g < 7; g++) for (h = 0; h < 24; h++) if (giorni[g][h] !== giorni[0][h]) uguali = false;
    if (uguali) {
      var chiuse = giorni[0].map(function (x) { return !x; });
      if (chiuse.filter(Boolean).length <= BOTTEGA_CHIUSA_BREVE) return 'sempre, tranne ' + bottegaTestoGiorno(chiuse);
      return 'ogni giorno ' + bottegaTestoGiorno(giorni[0]);
    }
    var modi = {}, ordine = [], attraversa = false;
    for (g = 0; g < 7; g++) {
      var t = bottegaTestoGiorno(giorni[g]);
      if (!modi[t]) { modi[t] = []; ordine.push(t); }
      modi[t].push(g + 1);
      // un tratto che passa la mezzanotte fra questo giorno e il seguente: per giorni non si dice bene
      if (v[g * 24 + 23] && v[(g * 24 + 24) % 168]) attraversa = true;
    }
    if (attraversa || ordine.length > 3) return agendaTestoOre(v);
    ordine.sort(function (a, b) { return modi[b].length - modi[a].length || modi[a][0] - modi[b][0]; });
    var altri = ordine.slice(1).map(function (k) {
      return k === 'mai' ? 'non ' + bottegaGiorni(modi[k]) : bottegaGiorni(modi[k]) + ' ' + k;
    });
    var primo = ordine[0], testa = primo === 'mai' ? 'solo ' : primo === 'a ogni ora' ? 'a ogni ora' : 'ogni giorno ' + primo;
    if (primo === 'mai') return (testa + altri.join('; ')).replace(/º giorno/, 'º giorno della settimana');
    return testa + ' (' + altri.join('; ').replace(/º giorno/, 'º giorno della settimana') + ')';
  }
  // le ore della compagnia a parole («secondo l'agenda Taynith gli sta vicino dalle 20 del 5º giorno …, e allora il
  // bancone è chiuso»); anonimo: senza il nome (lo spoiler), vero o falso o una funzione del numero di chi gli sta vicino;
  // '' se nessuno
  function bottegaTestoCompagnia(b, trova, anonimo) {
    var s = typeof trova === 'function' ? agendaSettimanaCompagnia(b.png, trova) : null;
    if (!s) return '';
    var senza = typeof anonimo === 'function' ? !!anonimo(s.c.con) : !!anonimo;
    return 'secondo l\'agenda ' + (senza ? s.c.anonimo : s.c.nome) + ' gli sta vicino ' + agendaTestoOre(s.ore) + ', e allora ' + s.c.chiude;
  }
  // --- dove: chi viaggia ---
  // Il luogo in cui cade una casella, con la regola dell'album (genera_album.py, zona(): la stessa del cronista e della
  // pagina Personaggi): il recinto del castello di Lord British prima di tutto, poi la zona di un luogo di
  // dati/luoghi.json, un disco di 80 caselle per le dodici citta' e di 20 per gli altri luoghi, la piu' vicina in
  // proporzione. soloCitta: solo le dodici citta' (niente castello, niente luoghi minori: il giro e la citta' di chi
  // viaggia, che non deve cambiare fra la Gilda dei Ladri e Buccaneer's Den). { nome, arrivo («a Trinsic») } o null
  // fuori da ogni zona
  var BOTTEGA_CITTA_EN = ['Britain', 'Trinsic', 'Yew', 'Minoc', 'Moonglow', 'Jhelom', 'Skara Brae', 'New Magincia',
    "Buc's Den", 'Cove', 'Paws', "Serpent's Hold"];
  var BOTTEGA_CASTELLO = { nome: 'Castello di Lord British', arrivo: 'nel Castello di Lord British', x0: 281, y0: 336, x1: 333, y1: 391, z: 0 };
  function bottegaLuogoDi(d, luoghi, soloCitta) {
    if (!d || typeof d.x !== 'number') return null;
    var c = BOTTEGA_CASTELLO, z = d.z || 0, migliore = null, dist = Infinity;
    if (!soloCitta && z === c.z && d.x >= c.x0 && d.x <= c.x1 && d.y >= c.y0 && d.y <= c.y1) return { nome: c.nome, arrivo: c.arrivo };
    (Array.isArray(luoghi) ? luoghi : []).forEach(function (l) {
      var citta = l && BOTTEGA_CITTA_EN.indexOf(l.en) >= 0;
      if (!l || l.z !== z || (soloCitta && !citta)) return;
      var r = Math.hypot(l.x - d.x, l.y - d.y) / (citta ? 80 : 20);
      if (r <= 1 && r < dist) { migliore = l; dist = r; }
    });
    return migliore ? { nome: String(migliore.nome), arrivo: String(migliore.arrivo || 'a ' + migliore.nome) } : null;
  }
  // In quale citta' sta il banco nella settimana (s di bottegaSettimana, o null: la calcola): le tappe
  // [{ nome, arrivo, i (l'ora della settimana in cui ci arriva, (giorno - 1) * 24 + ora) }], in ordine dal 1º giorno,
  // contando solo le ore al banco; una sola tappa con i null se il banco resta sempre nella stessa citta'; [] senza
  // agenda o senza ore al banco. Le citta' sono le dodici (bottegaLuogoDi con soloCitta); fuori da ogni citta' vale quella
  // della bottega. Gli zingari: Yew dal 2º giorno, Trinsic dal 4º, Britain dal 6º (le voci [12, 2], [12, 4],
  // [12, 6] delle agende)
  function bottegaGiro(b, p, trova, luoghi, s) {
    s = s || bottegaSettimana(b, p, trova);
    if (!s.voci) return [];
    var dove = function (i) {
      var x = bottegaLuogoDi(bottegaPosto(b, p, s.voci[i]), luoghi, true);
      return x || { nome: String(b.citta || ''), arrivo: b.citta ? 'a ' + b.citta : 'fuori città' };
    };
    var k = 167, tappe = [], ultima, i;
    while (k >= 0 && !s.lavoro[k]) k--;
    if (k < 0) return [];
    ultima = dove(k).nome;
    for (i = 0; i < 168; i++) {
      if (!s.lavoro[i]) continue;
      var x = dove(i);
      if (x.nome !== ultima) { tappe.push({ nome: x.nome, arrivo: x.arrivo, i: i }); ultima = x.nome; }
    }
    if (!tappe.length) { var f = dove(k); return [{ nome: f.nome, arrivo: f.arrivo, i: null }]; }
    return tappe;
  }
  // il giro a parole: «a Yew da mezzogiorno del 2º giorno della settimana, a Trinsic da mezzogiorno del 4º e a Britain
  // da mezzogiorno del 6º»; uguale ogni giorno, «ogni giorno a Britain da mezzogiorno e a Paws dalle 20»; una tappa
  // sola, «sempre a Britain»; '' senza tappe
  function bottegaTestoGiro(giro) {
    if (!giro || !giro.length) return '';
    if (giro.length === 1 && giro[0].i === null) return 'sempre ' + giro[0].arrivo;
    var m = giro.length / 7, ognuno = giro.length % 7 === 0;
    for (var k = m; ognuno && k < giro.length; k++) {
      ognuno = giro[k].nome === giro[k % m].nome && giro[k].i === giro[k % m].i + 24 * Math.floor(k / m);
    }
    if (ognuno) {
      return 'ogni giorno ' + bottegaUnisci(giro.slice(0, m).map(function (t) { return t.arrivo + ' ' + bottegaDa(t.i % 24); }));
    }
    return bottegaUnisci(giro.map(function (t) {
      return t.arrivo + ' ' + bottegaDa(t.i % 24) + ' del ' + (Math.floor(t.i / 24) + 1) + 'º';
    })).replace(/º/, 'º giorno della settimana');
  }
  // i luoghi del giro (nomi, senza ripetizioni), o senza giro la sola citta' della bottega (con una tappa sola e' la sua
  // citta')
  function bottegaCitta(b, giro) {
    var n = [];
    (giro || []).forEach(function (t) { if (t.nome && n.indexOf(t.nome) < 0) n.push(t.nome); });
    return n.length ? n : [String(b.citta || '')];
  }
  // la bottega viaggia, cioe' il suo banco cambia luogo con l'agenda (il giro ha piu' di una tappa)?
  function bottegaViaggia(giro) { return !!giro && giro.length > 1; }

  // --- le voci ---
  function bottegaMonete(n) { return +n === 1 ? '1 moneta' : n + ' monete'; }
  function bottegaMinimo(v) { return Array.isArray(v.prezzi) && v.prezzi.length ? Math.min.apply(null, v.prezzi) : null; }
  // il prezzo da scrivere nella colonna: «3», il primo della contrattazione, «100-200» per un prezzo in parole
  // (formula) fra prezzo_min e prezzo_max, «gratis», «offerta»; «—» senza un numero
  function bottegaCifra(v) {
    if (v.prezzo === 0) return 'gratis';
    if (Array.isArray(v.prezzi) && v.prezzi.length) return String(v.prezzi[0]);
    if (typeof v.prezzo === 'number') return String(v.prezzo);
    if (typeof v.prezzo_min === 'number' && typeof v.prezzo_max === 'number') return v.prezzo_min + '-' + v.prezzo_max;
    if (v.tipo === 'offerta' || v.offerta) return 'offerta';
    return '—';
  }
  // il prezzo al pezzo, per mettere in fila le botteghe («dove compro le frecce?»): il primo prezzo (con «Tutto», o se i
  // prezzi della contrattazione non sono nascosti, il minimo) diviso per il lotto; null senza un numero
  function bottegaUnitario(v, tutto) {
    if (v.prezzo === 0) return 0;
    var p = Array.isArray(v.prezzi) && v.prezzi.length ? (tutto || !(+v.spoiler_prezzi >= 2) ? bottegaMinimo(v) : v.prezzi[0]) :
      typeof v.prezzo === 'number' ? v.prezzo : typeof v.prezzo_min === 'number' ? v.prezzo_min : null;
    return p === null ? null : p / (+v.per > 1 ? +v.per : 1);
  }
  // la voce a parole: la merce, cio' che si porta, il servizio (la descrizione, se c'e', e' una nota)
  function bottegaCosa(v) {
    var porta = Array.isArray(v.porta) && v.porta[0] && v.porta[0].nome || '';
    if (v.tipo === 'compra') return maiuscola(v.nome || v.nome_porta || porta || v.menu || 'merce');
    if (v.tipo === 'lavorazione') {
      return maiuscola(v.nome || v.menu || 'lavorazione') + (porta || v.nome_porta ? ', da ' + (v.nome_porta || porta) : '');
    }
    if (v.nome) return maiuscola(v.nome);
    if (v.tipo === 'servizio' && BOTTEGA_SERVIZI[v.servizio]) return BOTTEGA_SERVIZI[v.servizio];
    if (v.menu) return maiuscola(v.menu);
    if (v.servizio) return maiuscola(v.servizio);
    return BOTTEGA_TIPI[v.tipo] || maiuscola(v.tipo || 'voce');
  }
  function bottegaTesto(x) {
    if (x === null || x === undefined) return '';
    if (typeof x === 'object') return String(x.testo || x.nome || '');
    return String(x);
  }
  // Le note di una voce, a parole (un elenco), col livello l (0, 1, 2) e fatto(m) (il passo m e' compiuto):
  // la descrizione, il lotto, la contrattazione (i prezzi, se spoiler_prezzi non li nasconde fino a «Tutto»), il prezzo
  // in parole (il libro di Dr Cat: la formula dice anche il peso), il prezzo dei soci con la sua condizione
  // (spoiler_soci e scopre_soci: con «Prudente» se ne dice solo che c'e', con «Nessuno» niente, finche' il passo non e'
  // compiuto), chi paga, la colletta, la scorta, l'omaggio, la nota
  // La contrattazione (prezzi, dal primo all'ultimo) a parole: «si contratta: cala di 3 monete alla volta, fino a 21 (30,
  // 27, 24, 21)», o solo «si contratta» se spoiler_prezzi la nasconde fino a «Tutto» (Le'nard con «Prudente»: si vede il
  // primo prezzo e che si contratta, il minimo solo con «Tutto»: botteghe.md:510-516)
  function bottegaContratta(v, tutto) {
    var p = v.prezzi, passo = p[0] - p[1], uguale = p.length > 2 && passo > 0;
    if (!(tutto || !(+v.spoiler_prezzi >= 2))) return 'si contratta';
    for (var i = 2; i < p.length && uguale; i++) if (p[i - 1] - p[i] !== passo) uguale = false;
    return 'si contratta' + (uguale ? ': cala di ' + bottegaMonete(passo) + ' alla volta,' : ',') + ' fino a ' + bottegaMinimo(v) +
      ' (' + p.join(', ') + ')';
  }
  function bottegaNote(v, l, fatto) {
    var t = [], tutto = l >= 2, contratta = Array.isArray(v.prezzi) && v.prezzi.length > 1;
    if (v.descrizione) t.push(String(v.descrizione).replace(/\.\s*$/, ''));
    if (+v.per > 1) t.push(+v.per === 12 ? 'la dozzina' : 'ogni ' + v.per);
    // al_pezzo: si sceglie quanti (pezzi, o lotti)
    if (v.al_pezzo) t.push(+v.per === 12 ? 'quante dozzine si vuole' : +v.per > 1 ? 'quanti lotti si vuole' : 'quanti pezzi si vuole');
    if (v.per_persona) t.push('a persona');
    if (contratta) t.push(bottegaContratta(v, tutto));
    if (v.formula) t.push(String(v.formula));
    if (typeof v.prezzo_min === 'number' && typeof v.prezzo === 'number') t.push('sotto ' + v.prezzo_min + ' rifiuta');
    var soci = typeof v.prezzo_soci === 'number', sSoci = soci ? +(v.spoiler_soci || 0) : 0;
    if (soci && (tutto || !sSoci || bottegaScoperta(v.scopre_soci, fatto) || bottegaScoperta(v.missione, fatto))) {
      t.push('per i soci ' + v.prezzo_soci + (v.condizione ? ': ' + String(v.condizione).replace(/^prezzo dei soci:\s*/i, '') : ''));
    } else if (soci && l === 1 && sSoci === 1) {
      t.push('c\'è un prezzo più basso, che si scopre più avanti');
    }
    if (v.gratis_se) {
      var g = bottegaTesto(v.gratis_se).trim();
      if (g) t.push(/^gratis\b/i.test(g) ? g : 'gratis ' + (/^(se|per|a|con|quando|chi)\b/.test(g) ? '' : 'se ') + g);
    }
    if (v.condizione && !soci) t.push(String(v.condizione));
    if (v.una_volta) t.push('una volta sola');
    if (typeof v.scorta === 'number') t.push(v.scorta === 1 ? 'ne ha uno solo' : 'ne ha ' + v.scorta);
    if (Array.isArray(v.porta) && v.porta[0] && +v.porta[0].qta > 1 && !v.al_pezzo && v.porta[0].qta < 100) {
      t.push(v.porta[0].qta + ' alla volta');
    }
    if (v.paga === 'avatar') t.push('paga l\'Avatar');
    else if (v.paga === 'portatore') t.push('paga chi porta l\'oggetto');
    if (v.colletta) t.push('se non basta, la compagnia fa la colletta');
    if (v.omaggio) t.push('in omaggio ' + bottegaTesto(v.omaggio));
    // la nota di una contrattazione: se la racconta («Contrattabile: a ogni no cala di 3 monete, fino a 9 in meno») la
    // pagina la dice gia' da se' (e con «Prudente» ne darebbe il minimo); se i prezzi sono nascosti fino a «Tutto», la
    // nota resta nascosta con loro
    if (v.nota && !(contratta && (/contratt/i.test(String(v.nota)) || (!tutto && +v.spoiler_prezzi >= 2)))) {
      t.push(String(v.nota).replace(/\.\s*$/, ''));
    }
    return t;
  }
  // --- lo spoiler ---
  // la missione e' compiuta? m: 'quest/passo' o 'quest' (basta un suo passo); fatto(m) lo dice la pagina
  function bottegaScoperta(m, fatto) { return !!m && typeof fatto === 'function' && !!fatto(String(m)); }
  // una voce o una bottega x si scopre col passo di 'scopre' o con quello di 'missione': basta uno dei due compiuto
  function bottegaSiScopre(x, fatto) { return !!x && (bottegaScoperta(x.scopre, fatto) || bottegaScoperta(x.missione, fatto)); }
  // Che cosa si vede di una bottega col livello l (0, 1, 2): 'piena', 'anonima' (con «Nessuno», di chi non si e'
  // incontrato: insegna e citta', «???», niente listino) o 'nascosta'. Lo 'spoiler' di una bottega e' il piu' basso delle
  // sue voci (genera_botteghe.py): con 2 (Wanda) si vede solo con «Tutto»; con 1 e «Nessuno» solo se l'hai incontrato
  // (le sue voci restano nascoste). noto(png) e fatto(passo) li dice la pagina
  function bottegaVista(b, l, noto, fatto) {
    var s = +b.spoiler || 0;
    if (s && bottegaSiScopre(b, fatto)) s = 0;
    if (l >= 2) return 'piena';
    var conosciuto = typeof noto === 'function' ? !!noto(+b.png) : true;
    if (s >= 2) return 'nascosta';
    if (l === 0 && !conosciuto) return s ? 'nascosta' : 'anonima';
    return 'piena';
  }
  // Le voci che si vedono di una bottega 'piena': { voci: [{ v, modo: 'piena' | 'nome' }], nascoste: quante no }
  function bottegaVoci(b, l, fatto) {
    var sb = +b.spoiler || 0, out = [], nascoste = 0;
    if (sb && bottegaSiScopre(b, fatto)) sb = 0;
    (Array.isArray(b.voci) ? b.voci : []).forEach(function (v) {
      var s = v.spoiler === undefined || v.spoiler === null ? sb : +v.spoiler || 0;
      if (s && bottegaSiScopre(v, fatto)) s = 0;
      if (l >= 2 || !s) out.push({ v: v, modo: 'piena' });
      else if (s === 1 && l === 1) out.push({ v: v, modo: 'nome' });
      else nascoste++;
    });
    return { voci: out, nascoste: nascoste };
  }
  // Che cosa la pagina sa della partita, dalla risposta di api.php?azione=personaggi (inc/api_personaggi.php): chi si e'
  // incontrato come la pagina Personaggi (Dupre, Shamino, Iolo, la guardia, i conosciuti, i compagni, gli altari, il
  // bit 0 dei flag) e i passi compiuti (o spuntati a mano). { noto(n), fatto(m), stato, partita, avatar }
  function bottegaContesto(r) {
    var noti = { 1: true, 2: true, 3: true, 4: true, 202: true }, fatti = {}, quest = {};
    var ok = r && typeof r === 'object';
    if (ok) {
      (r.conosciuti || []).concat(r.compagni || [], r.meditati || []).forEach(function (n) { noti[n] = true; });
      (Array.isArray(r.flag) ? r.flag : []).forEach(function (x, n) { if (x & 1) noti[n] = true; });
      // un passo escluso (chiuso da un'altra strada) non e' compiuto e non apre la sua missione
      (r.passi || []).forEach(function (p) { if (+p.escluso) return; fatti[p.quest + '/' + p.passo] = true; quest[p.quest] = true; });
      (r.spunte || []).forEach(function (s) { fatti[s.chiave] = true; quest[String(s.chiave).split('/')[0]] = true; });
    }
    var partita = ok ? (r.partite || []).filter(function (x) { return x.id === r.partita; })[0] : null;

    return { noto: function (n) { return !!noti[n]; },
      fatto: function (m) { m = String(m || ''); return m.indexOf('/') >= 0 ? !!fatti[m] : !!quest[m]; },
      stato: ok && r.stato || null, partita: ok && r.partita || null, avatar: partita ? partita.avatar : null };
  }
  // --- l'insegna ---
  // { chiave, nome, descrizione } dell'insegna della bottega (dati: botteghe.json intero)
  function bottegaInsegna(b, dati) {
    var k = b && b.insegna, i = dati && dati.insegne && k ? dati.insegne[k] : null;
    return { chiave: k || '', nome: i && i.nome ? String(i.nome) : k ? maiuscola(String(k).replace(/_/g, ' ')) : 'Bottega',
      descrizione: i && i.descrizione ? String(i.descrizione) : '' };
  }
  // le tessere possibili per l'insegna, nell'ordine: quella scritta nei dati, quella del suo oggetto (sprite: dati/
  // sprite.json, se la pagina lo ha), quelle sicure per chiave o nome, le monete d'oro
  function bottegaTessere(b, dati, sprite) {
    var k = b && b.insegna, i = dati && dati.insegne && k ? dati.insegne[k] || {} : {}, t = [];
    if (typeof i.tessera === 'number') t.push(i.tessera);
    if (typeof i.obj === 'number' && sprite && sprite.tessera && sprite.tessera[i.obj] != null) t.push(+sprite.tessera[i.obj]);
    var testo = normalizza(String(k || '') + ' ' + String(i.nome || ''));
    BOTTEGA_INSEGNE.forEach(function (x) { if (x[0].test(testo)) t.push(x[1]); });
    t.push(608);
    return t;
  }
  // l'insegna come tessera (testo HTML): la prima delle tessere possibili che sta in icone.png, o in sprite.png se la
  // pagina ne passa i dati (sprite: { foglio, lato, largo }: la tessera ha allora la classe dal-foglio-sprite, che il
  // foglio della pagina disegna da --img-sprite); titolo: come U6.tesseraHtml
  function bottegaTesseraHtml(b, dati, scala, sprite, titolo) {
    var t = bottegaTessere(b, dati, sprite), ic = icone();
    for (var i = 0; i < t.length; i++) {
      if (ic[t[i]]) return tesseraHtml(t[i], scala, titolo);
      var f = sprite && sprite.foglio ? sprite.foglio[t[i]] : null;
      if (f) {
        var lato = +sprite.lato || 16;
        return '<span class="tessera dal-foglio-sprite' + (+scala === 0.5 ? ' mezza' : '') + '" data-tessera="' + t[i] +
          '" style="--x:' + f[0] * lato + ';--y:' + f[1] * lato + ';--largo-foglio:' + (+sprite.largo || 256) +
          (scala && +scala !== 1 && +scala !== 0.5 ? ';--s:' + (+scala) : '') + '"' +
          (titolo ? ' role="img" aria-label="' + esc(titolo) + '"' : ' aria-hidden="true"') + '></span>';
      }
    }
    return tesseraHtml(608, scala, titolo);
  }
  var Botteghe = { lavori: bottegaLavori, apreCol: bottegaApreCol, settimana: bottegaSettimana, adesso: bottegaAdesso,
    posto: bottegaPosto, ora: bottegaOra, colGiorno: bottegaColGiorno, testoCambio: bottegaTestoCambio,
    testoStato: bottegaTestoStato, testoOre: bottegaTestoOre, testoCompagnia: bottegaTestoCompagnia, monete: bottegaMonete, cifra: bottegaCifra, unitario: bottegaUnitario,
    cosa: bottegaCosa, note: bottegaNote, scoperta: bottegaScoperta, siScopre: bottegaSiScopre, vista: bottegaVista, voci: bottegaVoci,
    luogoDi: bottegaLuogoDi, giro: bottegaGiro, testoGiro: bottegaTestoGiro, citta: bottegaCitta, viaggia: bottegaViaggia,
    contesto: bottegaContesto, insegna: bottegaInsegna, tessere: bottegaTessere, tesseraHtml: bottegaTesseraHtml };

  // --- preferenze del visitatore (PROGETTO_F5.md 5.6) ----------------------------------------------------
  // tema: 'pergamena' (di serie) o 'candela' (fondo 8f, testo pergamena); scala: 'auto', '1', '2', '3' (quanti px CSS
  // vale un pixel di gioco); leggibile: i messaggi in carattere di lettura invece che nel font a 8 pixel.
  // Si applicano come attributi di <html> (data-tema, data-scala, data-leggibile) e come variabile --px.
  var PREFERENZE_DI_SERIE = { tema: 'pergamena', scala: 'auto', leggibile: false };

  function preferenze() {
    var p = leggi('preferenze', null) || {};
    return {
      tema: p.tema === 'candela' ? 'candela' : PREFERENZE_DI_SERIE.tema,
      scala: ['1', '2', '3'].indexOf(String(p.scala)) >= 0 ? String(p.scala) : PREFERENZE_DI_SERIE.scala,
      leggibile: p.leggibile === true
    };
  }

  // pixel dello schermo per px CSS: la densita' dello schermo per lo zoom del browser (1,25 con Windows al 125%,
  // 2,625 sui telefoni della famiglia Pixel)
  function densita() { return window.devicePixelRatio || 1; }

  // il pixel di gioco in px CSS; con la scala automatica e' un numero intero di pixel dello schermo, il piu' vicino
  // a 2 px CSS (3 pixel a densita' 1,25 e 1,5, 5 a 2,625): con lo zoom del browser o una densita' frazionaria i
  // caratteri del gioco restano nitidi. Sugli schermi veri Chromium impagina in pixel dello schermo e 3/1,25 px sono
  // esattamente 3 pixel; l'emulazione della densita' di DevTools no (arrotonda a 1/64 di px CSS) e li sfuma
  function pixelDiGioco(scala) {
    if (scala !== 'auto') return +scala;
    var d = densita();
    return Math.max(1, Math.round(2 * d)) / d;
  }

  // Oltre a --px: --pixel-schermo, il pixel dello schermo in px CSS, a cui base.css arrotonda le misure che non sono
  // multipli di --px; --s-mezza, la scala della mezza tessera in linea col testo, perche' un pixel della tessera sia
  // il numero intero di pixel dello schermo piu' vicino a 1 px CSS (16 px circa a ogni scala; con --px 2 e' 0,5)
  function applicaPreferenze(p) {
    var r = document.documentElement, d = densita(), px = pixelDiGioco(p.scala);
    r.setAttribute('data-tema', p.tema);
    r.setAttribute('data-scala', p.scala);
    if (p.leggibile) r.setAttribute('data-leggibile', ''); else r.removeAttribute('data-leggibile');
    r.style.setProperty('--px', px + 'px');
    r.style.setProperty('--pixel-schermo', 1 / d + 'px');
    r.style.setProperty('--s-mezza', String(Math.max(1, Math.round(d)) / (px * d)));
  }

  // cambia una o piu' preferenze, le salva e le applica; le pagine possono ascoltare l'evento 'u6:preferenze'
  function impostaPreferenze(nuove) {
    var p = preferenze();
    Object.keys(nuove || {}).forEach(function (k) { if (k in p) p[k] = nuove[k]; });
    scrivi('preferenze', p);
    p = preferenze();
    applicaPreferenze(p);
    document.dispatchEvent(new CustomEvent('u6:preferenze', { detail: p }));
    return p;
  }

  // il pixel di gioco in uso, in px CSS (per chi disegna su canvas)
  function pixel() {
    return parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--px')) || 2;
  }

  // la densita' dello schermo cambia con lo zoom o spostando la finestra: cambiano --pixel-schermo e, con la scala
  // automatica, --px
  function seguiDensita() {
    if (!window.matchMedia) return;
    var mq = window.matchMedia('(resolution: ' + densita() + 'dppx)');
    var cambia = function () {
      if (mq.removeEventListener) mq.removeEventListener('change', cambia);
      applicaPreferenze(preferenze());
      document.dispatchEvent(new CustomEvent('u6:preferenze', { detail: preferenze() }));
      seguiDensita();
    };
    if (mq.addEventListener) mq.addEventListener('change', cambia);
  }

  applicaPreferenze(preferenze());   // subito, prima che la pagina si disegni
  seguiDensita();

  // --- livello di spoiler (D19) -------------------------------------------------------------------------------
  // 0 Nessuno, 1 Prudente (di serie), 2 Tutto. Si salva sul server (api.php?azione=impostazioni), quindi vale su ogni
  // dispositivo. La pagina lo porta gia' con se' (inc/comune.php, script application/json #u6-impostazioni, prima di
  // questo script); se non c'e' lo si chiede ad api.php, e se anche li' manca (404, o una risposta senza livello)
  // vale 1. U6.spoiler() da' il valore corrente; quando cambia (dal pannello Preferenze, o da un'altra scheda o un
  // altro dispositivo: lo si rilegge quando la pagina torna visibile) parte l'evento 'u6:spoiler' su document, con
  // detail { spoiler: n }. Chi non vuole mostrare niente prima di conoscerlo aspetta U6.spoilerPronto().
  var SPOILER_DI_SERIE = 1, spoilerCorrente = SPOILER_DI_SERIE, spoilerInCorso = null, spoilerLetto = null, sceltePrese = 0;

  function livelloSpoiler(v) {
    v = typeof v === 'string' && v.trim() !== '' ? +v : v;
    return v === 0 || v === 1 || v === 2 ? v : null;
  }

  function spoiler() { return spoilerCorrente; }

  function cambiaSpoiler(v) {
    if (v === null || v === spoilerCorrente) return;
    spoilerCorrente = v;
    document.dispatchEvent(new CustomEvent('u6:spoiler', { detail: { spoiler: v } }));
  }

  // lo chiede ad api.php; una risposta senza un livello valido non cambia niente (resta quello noto, o quello di
  // serie), e nemmeno una che arriva dopo una scelta fatta qui nel frattempo (sarebbe il livello di prima)
  function chiediSpoiler() {
    if (!spoilerInCorso) {
      var scelte = sceltePrese;
      spoilerInCorso = api('impostazioni').then(function (d) { return livelloSpoiler(d && d.spoiler); }, function () { return null; })
        .then(function (v) {
          spoilerInCorso = null;
          if (scelte === sceltePrese) cambiaSpoiler(v);
          return spoilerCorrente;
        });
    }
    return spoilerInCorso;
  }

  // cambia il livello e lo salva sul server. La promessa dice se il server l'ha salvato: se no (false) il livello
  // vale lo stesso, ma solo qui e per ora (tornando sulla pagina si rilegge quello del server)
  function impostaSpoiler(n) {
    var v = livelloSpoiler(n);
    if (v === null) return Promise.resolve(false);
    sceltePrese++;
    cambiaSpoiler(v);
    return api('impostazioni', { spoiler: v }).then(function (d) { return !!(d && d.ok); }, function () { return false; });
  }

  // il livello che la pagina porta con se'; se manca lo si chiede. Tornando sulla pagina (da un'altra scheda, dalla
  // cache del browser) lo si rilegge: puo' essere cambiato altrove. Anche una pagina riaperta con Indietro o Avanti
  // puo' venire dalla cache del browser, con il livello di allora: si usa quello e intanto lo si chiede
  function seguiSpoiler() {
    var d = el('u6-impostazioni'), v = null, nav = null;
    try { v = d ? livelloSpoiler(JSON.parse(d.textContent).spoiler) : null; } catch (e) { v = null; }
    try { nav = performance.getEntriesByType('navigation')[0] || null; } catch (e) { nav = null; }
    if (v !== null) {
      spoilerCorrente = v;
      spoilerLetto = Promise.resolve(v);
      if (nav && nav.type === 'back_forward') chiediSpoiler();
    } else spoilerLetto = chiediSpoiler();
    document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') chiediSpoiler(); });
    window.addEventListener('pageshow', function (e) { if (e.persisted) chiediSpoiler(); });
  }

  // la promessa del livello conosciuto: quello della pagina, o la prima risposta di api.php (o, senza, quello di serie)
  function spoilerPronto() { return spoilerLetto.then(function () { return spoilerCorrente; }); }

  seguiSpoiler();

  // --- immagini dell'interfaccia con la versione --------------------------------------------------------------
  // inc/comune.php scrive gli url con la versione (la data di modifica: il .htaccess da' ai PNG un mese di cache)
  // nello script application/json #u6-immagini; per i fogli sono le variabili --img-<nome>. Nomi: icone, cornice,
  // rotolo, cartiglio, vellum, puntatore, mirino, rune, mondo, sprite (il foglio degli sprite della Mappa, F5.4), coperture
  // (le caselle senza gli oggetti raccolti).
  // Senza i dati (una pagina fuori da comune.php) l'url semplice.
  var IMMAGINI_DI_SERIE = { icone: 'u6/icone.png', cornice: 'u6/cornice.png', rotolo: 'u6/rotolo.png',
    cartiglio: 'u6/cartiglio.png', vellum: 'u6/vellum.png', puntatore: 'u6/puntatori/00-2x.png', mirino: 'u6/puntatori/01-2x.png',
    rune: 'rune.png', mondo: 'u6/mondo.png', sprite: 'u6/sprite.png',
    coperture: 'u6/coperture.png' };
  var IMMAGINI = null;

  function immagine(nome) {
    if (!IMMAGINI) {
      try { IMMAGINI = JSON.parse(el('u6-immagini').textContent) || {}; } catch (e) { IMMAGINI = {}; }
    }
    return IMMAGINI[nome] || (IMMAGINI_DI_SERIE[nome] ? 'assets/' + IMMAGINI_DI_SERIE[nome] : '');
  }

  // --- tessere del gioco come icone -------------------------------------------------------------------------
  // Le posizioni nel foglio ridotto assets/u6/icone.png le scrive inc/comune.php nella pagina (script
  // application/json #u6-icone, da assets/u6/icone.json): numero della tessera -> [x, y] in pixel a 1x.
  var ICONE = null, mancantiSegnalate = {};

  function icone() {
    if (ICONE) return ICONE;
    try {
      var d = document.getElementById('u6-icone');
      ICONE = d ? JSON.parse(d.textContent) : null;
    } catch (e) { ICONE = null; }
    return ICONE || {};
  }

  // gli attributi comuni a tessera() e tesseraHtml(); scala: multipli del pixel di gioco (1 = 16 pixel di gioco,
  // 32 px con --px 2; 0.5 solo per le piccole icone in linea col testo, 2 per le grandi). La 0.5 e' la classe
  // .mezza: 16 px circa a ogni scala e a ogni densita' (--s-mezza)
  function datiTessera(n, scala, titolo) {
    n = +n;
    var pos = icone()[n], classi = ['tessera'], stile = [];
    if (n >= 384 && n <= 415) classi.push('gia-pulsante');      // pulsanti del gioco: in un .pulsante solo la faccia
    if (+scala === 0.5) { classi.push('mezza'); scala = 1; }
    if (pos) { stile.push('--x:' + pos[0], '--y:' + pos[1]); } else {
      classi.push('mancante');
      if (!mancantiSegnalate[n]) {
        mancantiSegnalate[n] = true;
        if (window.console) console.warn('tessera ' + n + ' assente dal foglio ridotto icone.png: va aggiunta in estrai_grafica.py');
      }
    }
    if (scala && +scala !== 1) stile.push('--s:' + (+scala));
    return { n: n, pos: pos, classe: classi.join(' '), stile: stile.join(';'), titolo: titolo ? String(titolo) : '' };
  }

  // un elemento <span class="tessera">; con il titolo e' un'immagine per i lettori di schermo, senza e' decorativa
  function tessera(n, scala, titolo) {
    var d = datiTessera(n, scala, titolo), s = document.createElement('span');
    s.className = d.classe;
    s.setAttribute('data-tessera', d.n);
    if (d.stile) s.setAttribute('style', d.stile);
    if (d.titolo) { s.setAttribute('role', 'img'); s.setAttribute('aria-label', d.titolo); } else s.setAttribute('aria-hidden', 'true');
    if (!d.pos) s.title = 'tessera ' + d.n + ' non disponibile';
    return s;
  }

  // la stessa tessera come testo HTML, per chi compone le pagine con innerHTML
  function tesseraHtml(n, scala, titolo) {
    var d = datiTessera(n, scala, titolo);
    return '<span class="' + d.classe + '" data-tessera="' + d.n + '"' + (d.stile ? ' style="' + d.stile + '"' : '') +
      (d.titolo ? ' role="img" aria-label="' + esc(d.titolo) + '"' : ' aria-hidden="true"') +
      (d.pos ? '' : ' title="tessera ' + d.n + ' non disponibile"') + '></span>';
  }

  // --- testo in rune ------------------------------------------------------------------------------------------
  // U6 Rune disegna le maiuscole come rune e le minuscole come alfabeto gargoyle, e conosce solo l'ASCII
  // stampabile: il testo va in maiuscolo, senza accenti, senza caratteri fuori da 0x20-0x7e. Da mettere in un
  // elemento .testo-rune con accanto (o in aria-label) il testo in chiaro.
  function rune(testo) {
    return String(testo == null ? '' : testo).normalize('NFD').replace(/[̀-ͯ]/g, '')
      .replace(/[‘’]/g, "'").replace(/[“”«»]/g, '"').replace(/[–—]/g, '-')
      .toUpperCase().replace(/[^\x20-\x7e]/g, '');
  }

  // --- i sei colori delle note e dei disegni ------------------------------------------------------------------
  // Le note li salvano per nome (api.php, COLORI). Ogni colore e' un indice della tavolozza del gioco con almeno
  // 3:1 sia sulla pergamena 31 sia a lume di candela 8f (e resta vivo sulla mappa). Il bianco sulla pergamena non
  // si vedrebbe: il nome resta 'bianco', il colore e' il grigio argento 17.
  var COLORI_NOTE = { oro: '#d37100', rosso: '#df0000', verde: '#049e00', blu: '#0071ff', viola: '#e300e7', bianco: '#868686' };
  var INDICI_NOTE = { oro: '39', rosso: '27', verde: '6b', blu: '77', viola: '98', bianco: '17' };
  var NOMI_NOTE = { oro: 'oro', rosso: 'rosso', verde: 'verde', blu: 'blu', viola: 'viola', bianco: 'argento' };

  // --- cornici a pixel interi ---------------------------------------------------------------------------------
  // .rotolo, .cartiglio, .vellum, gli .avviso e i dialog disegnano la cornice su ::before. Le tessere dei lati cadono
  // a pixel interi solo se la cornice, in pixel di gioco, ha la parita' dell'immagine su ogni asse
  // (assets/u6/cornici.json): qui si misura l'elemento e si accorcia la cornice di quel che serve (al piu' un pixel di
  // gioco per lato) con --agg-largo e --agg-alto. Cambiarle non cambia la misura dell'elemento, quindi non c'e' ciclo.
  var PARITA = { rotolo: [1, 1], cartiglio: [0, 1], vellum: [0, 0] };   // [larghezza, altezza]: 1 dispari, 0 pari
  var SELETTORE_CORNICI = '.rotolo, .cartiglio, .vellum, .avviso, dialog';
  var osservatoreCornici = window.ResizeObserver ? new ResizeObserver(function (voci) {
    voci.forEach(function (v) { misuraCornice(v.target); });
  }) : null;

  // gli avvisi e i dialog sono rotoli
  function tipoCornice(e) {
    for (var k in PARITA) if (e.classList.contains(k)) return k;
    return e.tagName === 'DIALOG' || e.classList.contains('avviso') ? 'rotolo' : null;
  }

  function misuraCornice(e) {
    var t = tipoCornice(e);
    if (!t) return;
    var px = parseFloat(getComputedStyle(e).getPropertyValue('--px')) || 2, r = e.getBoundingClientRect(), d = densita();
    // l'avanzo arrotondato al pixel dello schermo (al centesimo di px, a densita' 2,625, 1,9048 diventava 1,9)
    var avanzo = function (misura, dispari) {
      var n = Math.floor(misura / px + 1e-3);
      if ((n % 2 === 1) !== (dispari === 1)) n -= 1;
      return n > 0 ? Math.round((misura - n * px) * d) / d : 0;
    };
    e.style.setProperty('--agg-largo', avanzo(r.width, PARITA[t][0]) + 'px');
    e.style.setProperty('--agg-alto', avanzo(r.height, PARITA[t][1]) + 'px');
    if (e.tagName === 'DIALOG') agganciaDialogo(e);
  }

  // Un dialogo modale lo centra il browser (margin: auto): con un avanzo dispari cade a mezzo pixel dello schermo e il
  // testo del gioco sfuma. Lo si riporta indietro della frazione con --sposta-x e --sposta-y (translate in base.css).
  // Si rifa' quando il dialogo cambia misura (l'osservatore delle cornici) o la finestra cambia larghezza
  function agganciaDialogo(e) {
    if (!e.open) return;
    var d = densita(), r = e.getBoundingClientRect(), s = e.style;
    var frazione = function (v) { var f = v - Math.floor(v + 0.01); return f < 0.01 ? 0 : f; };
    var x = r.left - (parseFloat(s.getPropertyValue('--sposta-x')) || 0);
    var y = r.top - (parseFloat(s.getPropertyValue('--sposta-y')) || 0);
    s.setProperty('--sposta-x', -frazione(x * d) / d + 'px');
    s.setProperty('--sposta-y', -frazione(y * d) / d + 'px');
  }

  // da chiamare su un contenitore dopo averci messo dei riquadri con cornice (lo fa gia' da solo per quelli che
  // entrano nella pagina dopo l'avvio: e' solo per chi li crea fuori dal documento e li misura prima)
  function cornici(radice) {
    var r = radice || document, voci = [];
    if (r.matches && r.matches(SELETTORE_CORNICI)) voci.push(r);
    if (r.querySelectorAll) voci = voci.concat(Array.prototype.slice.call(r.querySelectorAll(SELETTORE_CORNICI)));
    voci.forEach(function (e) {
      if (e.__u6cornice) return;
      e.__u6cornice = true;
      if (osservatoreCornici) osservatoreCornici.observe(e); else misuraCornice(e);
    });
  }

  // --- l'iniziale rossa dei pulsanti dei moduli ---------------------------------------------------------------
  // base.css colora la prima lettera dei pulsanti dei moduli (::first-letter, il decoro di "Continue"), ma
  // ::first-letter prende anche una cifra o un simbolo ("1º cerchio"): i pulsanti il cui testo non comincia con una
  // lettera ricevono la classe senza-iniziale. Vale per quelli che ci sono e per quelli che le pagine aggiungono o
  // riscrivono (l'osservatore in avvia())
  var LETTERA = /^\p{L}/u, PULSANTI_MODULO = 'button:not(.comando, .pulsante, .come-link, .tag, .sigillo)';

  function segnaIniziale(b) {
    if (!b.matches(PULSANTI_MODULO)) return;
    b.classList.toggle('senza-iniziale', !LETTERA.test(b.textContent.trim()));
    seguiACapo(b);
  }

  // --- i pulsanti dei moduli che vanno a capo -----------------------------------------------------------------
  // base.css centra il testo dei pulsanti dei moduli (serve a quelli piu' larghi del testo, come i numeri dei
  // filtri). Ma un pulsante il cui testo va a capo prende tutta la larghezza che ha, e le sue righe, centrate con un
  // avanzo qualunque, cadrebbero a mezzo pixel e sfumerebbero: quello riceve la classe a-capo, col testo a sinistra.
  // Lo si guarda con un osservatore delle misure: andare a capo cambia l'altezza del pulsante, e la classe no (niente
  // ciclo). I pulsanti flex o grid (le barre di strumenti) allineano da se' e restano fuori
  var osservatorePulsanti = window.ResizeObserver ? new ResizeObserver(function (voci) {
    voci.forEach(function (v) { misuraACapo(v.target); });
  }) : null;

  function misuraACapo(b) {
    var s = getComputedStyle(b), riga = parseFloat(s.lineHeight);
    if (!riga || /flex|grid/.test(s.display)) return;
    var alto = b.clientHeight - parseFloat(s.paddingTop) - parseFloat(s.paddingBottom);
    b.classList.toggle('a-capo', alto > 1.5 * riga);
  }

  function seguiACapo(b) {
    if (b.__u6aCapo || !osservatorePulsanti) return;
    b.__u6aCapo = true;
    osservatorePulsanti.observe(b);
  }

  function iniziali(radice) {
    if (radice.matches && radice.matches('button')) segnaIniziale(radice);
    if (radice.querySelectorAll) radice.querySelectorAll('button').forEach(segnaIniziale);
  }

  // --- i giri periodici delle pagine ------------------------------------------------------------------------------
  // Onda 1, D4: U6.giro(fn, ms) chiama fn ogni ms millisecondi (una volta finita la precedente, se fn rende una promessa);
  // a scheda nascosta si ferma e, tornando visibile, riparte subito; a gioco spento (lo dice cielo.js con l'evento
  // u6:gioco, ogni 20 s) aspetta almeno 15 s fra un giro e l'altro. Il primo giro lo fa chi chiama.
  var giocoSpento = false;
  document.addEventListener('u6:gioco', function (e) { giocoSpento = !(e.detail && e.detail.attivo); });
  function giro(fn, ms) {
    var t = 0, ultimo = Date.now();
    var fai = function () { ultimo = Date.now(); Promise.resolve().then(fn).catch(function () {}).then(prossimo); };
    function prossimo() {
      clearTimeout(t);
      if (!document.hidden) t = setTimeout(fai, giocoSpento ? Math.max(ms, 15000) : ms);
    }
    document.addEventListener('visibilitychange', function () {
      clearTimeout(t);
      if (document.hidden) return;
      if (Date.now() - ultimo >= ms) fai(); else prossimo();
    });
    prossimo();
  }

  // --- testata: posto per le voci, "altro" del telefono, pannello delle preferenze ----------------------------
  var TELEFONO = '(max-width: 700px)';

  // Se la barra dei comandi non entra nella larghezza, toglie nell'ordine il cielo, l'etichetta del pulsante delle
  // preferenze, le etichette sotto i pulsanti delle sezioni (restano nel suggerimento e per i lettori di schermo),
  // stringe gli stacchi fra colonne, gruppi e pulsanti (barra-stretta) e toglie la riga di data; sul telefono, dove le
  // sezioni stanno nella barra in basso, il cielo e poi la data (con la scala 3x non entrano entrambi). Le misure della testata per ogni caso sono in base.css (--alto-testata). Va
  // richiamata quando qualcosa nella barra compare o cambia misura (lo fa cielo.js per la riga di data e il cielo).
  // Nella fascia nera, se il motto accanto al logo non entra (fra 701 e 880 px circa con la scala 3x), va via il
  // motto (classe senza-motto): la fascia lo taglierebbe a meta'.
  // Onda 1 (D3, D10): le etichette sono la cosa piu' utile della barra (la pistola e' la Mappa, la piuma il Quaderno), quindi
  // prima del loro si sacrificano il cielo e gli stacchi; e, tolte le etichette, il cielo torna se adesso c'e' posto (a
  // 1280 la riga di data restava orfana con 600 px vuoti). Nella testata compatta (la Mappa) le etichette ci sono quando
  // entrano (classe con-etichette, che alza la barra: base.css). Quando le classi cambiano, l'evento u6:testata dice
  // alle pagine che l'altezza della testata puo' essere cambiata (la Mappa ridimensiona la carta).
  // Onda 3 (sito.md proposta 1): sopra i pulsanti ci sono i nomi delle famiglie e la sezione aperta ha sempre il suo
  // nome, quindi le etichette delle altre si tolgono prima del cielo: l'ordine e' l'etichetta delle Preferenze, le
  // etichette delle sezioni, il cielo, gli stacchi, la data. Sul telefono i nomi della barra in basso (nomiTelefono).
  function adattaTestata() {
    var r = document.documentElement, prima = r.className, barra = document.querySelector('.barra-comandi'), fascia = document.querySelector('.fascia');
    var passi = ['senza-etichetta-preferenze', 'senza-etichette', 'senza-cielo', 'barra-stretta', 'senza-data'];
    var trabocca = function () { return barra.scrollWidth > barra.clientWidth + 1; };
    passi.concat('senza-motto', 'con-etichette').forEach(function (c) { r.classList.remove(c); });
    if (fascia && fascia.scrollWidth > fascia.clientWidth + 1) r.classList.add('senza-motto');
    if (barra) {
      var telefono = window.matchMedia(TELEFONO).matches;
      if (r.classList.contains('testata-compatta')) {
        // sulla Mappa: con le etichette se entrano, se no come prima (solo le tessere)
        if (!telefono) { r.classList.add('con-etichette'); if (trabocca()) r.classList.remove('con-etichette'); }
      } else {
        if (telefono) passi = ['senza-cielo', 'senza-data'];
        for (var i = 0; i < passi.length && trabocca(); i++) r.classList.add(passi[i]);
        // quel che si e' tolto per primo torna, se adesso c'e' posto (stretti gli stacchi, il cielo puo' rientrare)
        ['senza-cielo', 'barra-stretta'].forEach(function (c) {
          if (!r.classList.contains(c) || r.classList.contains('senza-data')) return;
          r.classList.remove(c);
          if (trabocca()) r.classList.add(c);
        });
      }
    }
    nomiTelefono();
    if (r.className !== prima) document.dispatchEvent(new CustomEvent('u6:testata'));
  }

  // I nomi sotto i pulsanti della barra del telefono, a pixel interi: ciascuno centrato sotto il suo pulsante e, se due si
  // toccano, allargati il minimo che serve (i nomi che si toccherebbero diventano un gruppo, messo dove i suoi nomi
  // starebbero in media, dentro la barra), con almeno quattro pixel di gioco fra l'uno e l'altro. Se in una riga non
  // entrano (390 px con la scala 2x: «Personaggi» e' largo 68 pixel di gioco), su due righe sfalsate (classe
  // nomi-sfalsati, la barra si alza di una riga); se nemmeno cosi', resta il nome della sezione aperta (nomi-stretti)
  function disponi(v, largo, stacco) {
    var gruppi = [];
    v.forEach(function (x) {
      gruppi.push({ voci: [x] });
      for (;;) {
        var g = gruppi[gruppi.length - 1], p = gruppi[gruppi.length - 2], off = 0, somma = 0;
        g.voci.forEach(function (y) { somma += y.x - off; off += y.w + stacco; });
        g.largo = off - stacco;
        g.pos = Math.max(0, Math.min(largo - g.largo, somma / g.voci.length));
        if (p && p.pos + p.largo + stacco > g.pos) { p.voci = p.voci.concat(g.voci); gruppi.pop(); continue; }
        break;
      }
    });
    if (gruppi.some(function (g) { return g.largo > largo; })) return false;
    gruppi.forEach(function (g) { var off = 0; g.voci.forEach(function (y) { y.pos = g.pos + off; off += y.w + stacco; }); });
    return true;
  }
  function nomiTelefono() {
    var r = document.documentElement, barra = document.querySelector('.barra-telefono > .gruppo');
    var voci = barra ? barra.querySelectorAll('.comando') : [];
    r.classList.remove('nomi-stretti', 'nomi-sfalsati');
    if (!voci.length || !window.matchMedia(TELEFONO).matches) return;
    var px = pixel(), d = densita(), stacco = 4 * px, br = barra.getBoundingClientRect(), v = [];
    voci.forEach(function (c) {
      var e = c.querySelector('.etichetta'), p = c.querySelector('.pulsante');
      if (!e || !p) return;
      e.style.marginLeft = '0px';
      var pr = p.getBoundingClientRect(), w = e.getBoundingClientRect().width;
      v.push({ e: e, c: c, w: w, x: pr.left - br.left + 10 * px - w / 2 });
    });
    var largo = br.width;
    if (!disponi(v, largo, stacco)) {
      var pari = v.filter(function (x, i) { return i % 2 === 0; }), dispari = v.filter(function (x, i) { return i % 2 === 1; });
      if (disponi(pari, largo, stacco) && disponi(dispari, largo, stacco)) r.classList.add('nomi-sfalsati');
      else { r.classList.add('nomi-stretti'); v.forEach(function (x) { x.pos = x.x; }); }
    }
    v.forEach(function (x) {
      var dentro = x.pos - (x.c.getBoundingClientRect().left - br.left);
      x.e.style.marginLeft = Math.round(dentro * d) / d + 'px';
    });
  }

  // La riga di stato della testata (onda 3, sito.md proposta 1): col puntatore o il fuoco su un pulsante delle sezioni
  // dice il suo nome e che cosa contiene (data-stato di inc/comune.php), con un fatto vivo dove c'e' (i traguardi
  // sbloccati, da api.php?azione=vivo); intanto i nomi delle famiglie si nascondono. aria-hidden: per i lettori di
  // schermo il nome c'e' gia' nel collegamento
  var fattiVivi = {};
  document.addEventListener('u6:vivo', function (e) {
    var c = e.detail && e.detail.cronaca;
    if (c && typeof c.traguardi === 'number') fattiVivi.traguardi = c.traguardi === 1 ? '1 sbloccato' : c.traguardi + ' sbloccati';
  });
  function avviaStato() {
    var riga = el('riga-stato'), barra = document.querySelector('.barra-comandi');
    if (!riga || !barra) return;
    var sopra = null, fuoco = null;
    var scrivi = function () {
      var c = sopra || fuoco;
      if (!c) { riga.textContent = ''; barra.classList.remove('con-stato'); return; }
      var nome = (c.querySelector('.etichetta') || {}).textContent || c.title || '';
      var stato = c.getAttribute('data-stato') || '', vivo = fattiVivi[c.getAttribute('data-sezione')];
      riga.textContent = nome + (stato ? ' · ' + stato : '') + (vivo ? ' · ' + vivo : '');
      barra.classList.add('con-stato');
    };
    var comando = function (t) { var c = t && t.closest ? t.closest('.sezioni .comando, .comando-preferenze') : null; return c && barra.contains(c) ? c : null; };
    barra.addEventListener('mouseover', function (e) { sopra = comando(e.target); scrivi(); });
    barra.addEventListener('mouseleave', function () { sopra = null; scrivi(); });
    barra.addEventListener('focusin', function (e) { fuoco = comando(e.target); scrivi(); });
    barra.addEventListener('focusout', function () { fuoco = null; scrivi(); });
  }

  // Onda 1, D9: il cartiglio «Il primo viaggio», per il sito senza partita (Mappa e Diario): che cosa fara' il sito, come
  // si parte e le pagine che servono gia' adesso. Restituisce il contenuto (HTML): il riquadro lo mette la pagina
  function primoViaggio() {
    return '<h2 id="titolo-primo-viaggio" class="titolo-primo-viaggio">Il primo viaggio</h2>' +
      '<p>Questo sito accompagna la vostra partita di Ultima VI. Mentre giocate, il cronista annota luoghi, incontri, ' +
      'missioni e traguardi nel Diario, e la Mappa mostra dov\'è la compagnia, dal vivo.</p>' +
      '<p>Per partire avviate il gioco con <code>./avvia.sh</code> nella cartella del progetto, o con il collegamento ' +
      '«Ultima VI in italiano» sul desktop: sito, gioco e cronista partono insieme.</p>' +
      '<p>Se è la prima volta che andate a Britannia, <a href="guida.php">la guida del pellegrino</a> vi accompagna nel primo ' +
      'giorno, senza svelare niente: i comandi, la vostra stanza, l\'uscita dal castello, le botteghe.</p>' +
      '<p>Intanto si possono già aprire il <a href="manuale.php">Manuale</a> (il Compendio e i comandi), gli ' +
      '<a href="incantesimi.php">Incantesimi</a> con i loro reagenti e i <a href="personaggi.php">Personaggi</a>, ' +
      'ancora in sagoma finché non li incontrerete. Sulla Mappa ci sono già luoghi e botteghe.</p>';
  }

  // Onda 3 (sito.md difetto 6 e proposta 8): nelle pagine lunghe (oltre tre schermate) il pulsante «Vai a…» in basso a
  // destra apre l'indice dei titoli che si vedono (h2, i capitoli del Diario, le citta' dei Personaggi, i giorni
  // dell'Archivio) con «Torna su» in cima. L'indice si fa all'apertura: la pagina puo' essere cambiata
  var TITOLI_INDICE = '.pagina h2, .pagina .titolo-gruppo, .pagina .titolo-capitolo, .pagina .giorno > h3';
  function avviaIndice() {
    var p = document.querySelector('.pagina');
    if (!p || document.documentElement.classList.contains('testata-compatta')) return;
    var b = document.createElement('button'), m = document.createElement('div'), titoli = [];
    b.type = 'button'; b.className = 'vai-a'; b.textContent = 'Vai a…'; b.hidden = true;
    b.setAttribute('aria-haspopup', 'menu'); b.setAttribute('aria-expanded', 'false');
    m.className = 'menu-tendina'; m.id = 'indice-pagina'; m.hidden = true; m.setAttribute('role', 'menu'); m.setAttribute('aria-label', 'Indice della pagina');
    document.body.appendChild(b);
    document.body.appendChild(m);
    // sugli schermi stretti coprirebbe il testo: compare dopo mezza schermata di scorrimento
    var misura = function () {
      var alto = window.innerHeight || 600, sceso = Math.max(p.scrollTop, window.scrollY || 0);
      var no = Math.max(p.scrollHeight, document.documentElement.scrollHeight) < 3 * alto || (window.innerWidth < 1400 && sceso < alto / 2);
      if (no !== b.hidden) { b.hidden = no; if (no) chiudi(false); }
    };
    var chiudi = function (rimetti) {
      if (m.hidden) return;
      m.hidden = true; b.setAttribute('aria-expanded', 'false');
      if (rimetti) b.focus();
    };
    var apri = function () {
      titoli = Array.prototype.filter.call(document.querySelectorAll(TITOLI_INDICE), function (h) {
        return h.getClientRects().length && !h.classList.contains('nascosto') && h.textContent.trim();
      });
      m.innerHTML = '<button type="button" role="menuitem" data-i="-1">Torna su</button>' + titoli.map(function (h, i) {
        return '<button type="button" role="menuitem" data-i="' + i + '"' + (h.tagName === 'H2' ? '' : ' class="sotto"') + '>' + esc(h.textContent.trim().replace(/\s+/g, ' ')) + '</button>';
      }).join('');
      m.hidden = false; b.setAttribute('aria-expanded', 'true');
      var r = b.getBoundingClientRect(), q = m.getBoundingClientRect(), d = densita();
      m.style.left = Math.round(Math.max(4, r.right - q.width) * d) / d + 'px';
      m.style.top = Math.round(Math.max(4, r.top - q.height - 4) * d) / d + 'px';
      m.querySelector('button').focus();
    };
    b.addEventListener('click', function () { if (m.hidden) apri(); else chiudi(true); });
    m.addEventListener('click', function (e) {
      var v = e.target.closest('button'), i = v ? +v.dataset.i : null, h = titoli[i];
      if (!v) return;
      chiudi(false);
      if (i < 0) { p.scrollTo ? p.scrollTo(0, 0) : (p.scrollTop = 0); window.scrollTo(0, 0); h = p.querySelector('h1'); }
      if (!h) return;
      if (i >= 0) h.scrollIntoView({ block: 'start' });
      if (!h.hasAttribute('tabindex')) h.setAttribute('tabindex', '-1');
      h.focus({ preventScroll: true });
    });
    m.addEventListener('keydown', function (e) {
      var v = Array.prototype.slice.call(m.querySelectorAll('button')), i = v.indexOf(document.activeElement);
      if (e.key === 'Escape') { e.preventDefault(); chiudi(true); }
      else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); v[(i + (e.key === 'ArrowDown' ? 1 : v.length - 1)) % v.length].focus(); }
      else if (e.key === 'Tab') chiudi(false);
    });
    document.addEventListener('click', function (e) { if (!m.hidden && !m.contains(e.target) && e.target !== b) chiudi(false); });
    var dentro = p.querySelector('.pagina-interna') || p;
    if (window.ResizeObserver) new ResizeObserver(function () { requestAnimationFrame(misura); }).observe(dentro);
    window.addEventListener('resize', misura);
    p.addEventListener('scroll', misura, { passive: true });
    window.addEventListener('scroll', misura, { passive: true });
    misura();
    // il piede (inc/comune.php lo scrive in fondo al documento) va in fondo alla pagina che scorre; dove a scorrere e' un
    // riquadro interno (il Manuale, il Quaderno, la Biblioteca) toglierebbe posto: li' la versione resta nelle Preferenze
    var piede = el('piede-sito'), interna = p.querySelector('.pagina-interna');
    if (piede && interna) { p.appendChild(piede); piede.hidden = false; }
  }

  function avviaAltro() {
    var b = el('apri-altro'), rotolo = el('altro');
    if (!b || !rotolo) return;
    var chiudi = function (rimetti) {
      if (rotolo.hidden) return;
      rotolo.hidden = true;
      b.setAttribute('aria-expanded', 'false');
      if (rimetti) b.focus();
    };
    b.addEventListener('click', function () {
      if (!rotolo.hidden) { chiudi(false); return; }
      rotolo.hidden = false;
      b.setAttribute('aria-expanded', 'true');
      var primo = rotolo.querySelector('a, button');
      if (primo) primo.focus();
    });
    rotolo.addEventListener('keydown', function (e) { if (e.key === 'Escape') { e.preventDefault(); chiudi(true); } });
    document.addEventListener('click', function (e) {
      if (!rotolo.hidden && !rotolo.contains(e.target) && !b.contains(e.target)) chiudi(false);
    });
    rotolo.addEventListener('click', function (e) { if (e.target.closest('[data-apri-preferenze]')) chiudi(false); });
    // tornando al computer il rotolo non ha piu' senso
    if (window.matchMedia) {
      var mq = window.matchMedia(TELEFONO);
      var fuori = function () { if (!mq.matches) chiudi(false); };
      if (mq.addEventListener) mq.addEventListener('change', fuori);
    }
  }

  // Il dialogo rimette il fuoco su chi l'ha aperto. Se era il pulsante nel rotolo "altro" del telefono, che si chiude
  // aprendo il dialogo, il fuoco torna su "Altro" (se no finirebbe sul body e il Tab ripartirebbe da capo)
  function avviaPreferenze() {
    var d = el('preferenze'), apritore = null;
    if (!d || !d.showModal) return;
    var f = d.querySelector('form'), esito = el('esito-spoiler');
    var riempiSpoiler = function () {
      f.querySelectorAll('input[name="spoiler"]').forEach(function (i) { i.checked = +i.value === spoiler(); });
    };
    var riempi = function () {
      var p = preferenze();
      f.querySelectorAll('input[name="tema"]').forEach(function (i) { i.checked = i.value === p.tema; });
      f.querySelectorAll('input[name="scala"]').forEach(function (i) { i.checked = i.value === p.scala; });
      f.leggibile.checked = p.leggibile;
      riempiSpoiler();
      if (esito) esito.textContent = '';
    };
    f.addEventListener('change', function (e) {
      var i = e.target;
      if (i.name === 'tema' || i.name === 'scala') impostaPreferenze(i.name === 'tema' ? { tema: i.value } : { scala: i.value });
      else if (i.name === 'leggibile') impostaPreferenze({ leggibile: i.checked });
      else if (i.name === 'spoiler') {
        if (esito) esito.textContent = '';
        impostaSpoiler(+i.value).then(function (salvato) {
          if (!esito || +i.value !== spoiler()) return;   // intanto se n'e' scelto un altro
          esito.textContent = salvato ? 'Salvato: vale su ogni dispositivo.' :
            'Il server non ha risposto: il livello vale qui e per ora, ma non è salvato.';
        });
      }
    });
    // cambiato altrove mentre il pannello e' aperto
    document.addEventListener('u6:spoiler', riempiSpoiler);
    document.addEventListener('click', function (e) {
      var b = e.target.closest('[data-apri-preferenze]');
      if (!b) return;
      riempi();
      if (d.open) return;
      apritore = b.closest('#altro') ? el('apri-altro') : b;
      d.showModal();
    });
    d.addEventListener('close', function () {
      var a = apritore;
      apritore = null;
      if (a && a.isConnected && a.getClientRects().length) a.focus();
    });
  }

  // il collegamento "Vai al contenuto" porta al primo contenuto della pagina
  function avviaSalto() {
    var a = document.querySelector('a.salta');
    if (!a) return;
    var c = document.getElementById('contenuto') || document.querySelector('main, .pagina, [role="main"]');
    if (!c) { a.remove(); return; }
    if (!c.id) c.id = 'contenuto';
    if (!c.hasAttribute('tabindex')) c.setAttribute('tabindex', '-1');
    a.setAttribute('href', '#' + c.id);
    avviaTastiera();
  }

  // Onda 1, D5: la pagina scorre dentro .pagina (fissa), e col fuoco sul body (all'apertura, dopo un dialogo chiuso o un
  // elemento tolto) PagGiu', le frecce, lo spazio, Inizio e Fine non facevano nulla finche' non si cliccava. Adesso, col
  // fuoco sul body, quei tasti scorrono la pagina. Il fuoco resta dov'e': il primo Tab porta ancora a «Vai al contenuto»
  // e alla testata (mettere il fuoco sulla pagina li avrebbe saltati). La Mappa (testata compatta) no: li' c'e' la carta.
  function scorrevole() {
    if (document.documentElement.classList.contains('testata-compatta')) return null;
    var p = document.querySelector('.pagina');
    if (!p) return null;
    if (!p.hasAttribute('tabindex')) p.setAttribute('tabindex', '-1');
    return p;
  }
  function avviaTastiera() {
    var p = scorrevole();
    if (!p) return;
    var PASSI = { PageDown: 1, PageUp: -1, ' ': 1, ArrowDown: 0.1, ArrowUp: -0.1, Home: -1e9, End: 1e9 };
    document.addEventListener('keydown', function (e) {
      if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || !(e.key in PASSI)) return;
      if (document.activeElement && document.activeElement !== document.body) return;
      if (p.scrollHeight <= p.clientHeight + 1) return;   // scorre il documento (zoom forte: base.css): ci pensa il browser
      e.preventDefault();
      var passo = PASSI[e.key] * (e.key === ' ' && e.shiftKey ? -1 : 1);
      var dy = Math.abs(passo) < 1 ? Math.sign(passo) * 40 : Math.abs(passo) === 1 ? passo * p.clientHeight * 0.875 : passo;
      p.scrollBy({ top: dy, behavior: 'auto' });
    });
  }

  function avvia() {
    avviaSalto();
    avviaAltro();
    avviaPreferenze();
    avviaStato();
    avviaIndice();
    adattaTestata();
    var attesa = 0;
    window.addEventListener('resize', function () {
      cancelAnimationFrame(attesa);
      attesa = requestAnimationFrame(function () {
        adattaTestata();
        document.querySelectorAll('dialog[open]').forEach(agganciaDialogo);
      });
    });
    document.addEventListener('u6:preferenze', function () { requestAnimationFrame(adattaTestata); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(adattaTestata);
    // i riquadri con cornice e i pulsanti dei moduli: quelli che ci sono e quelli che le pagine aggiungeranno (o di
    // cui cambieranno il testo)
    cornici(document);
    iniziali(document);
    if (window.MutationObserver) {
      new MutationObserver(function (cambi) {
        cambi.forEach(function (c) {
          var t = c.target.nodeType === 1 ? c.target : c.target.parentElement, b = t && t.closest('button');
          if (b) segnaIniziale(b);
          c.addedNodes.forEach(function (n) { if (n.nodeType === 1) { cornici(n); iniziali(n); } });
        });
      }).observe(document.body, { childList: true, subtree: true, characterData: true });
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', avvia); else avvia();

  window.U6 = { el: el, esc: esc, normalizza: normalizza, maiuscola: maiuscola, leggi: leggi, scrivi: scrivi,
    api: api, dati: dati, dataReale: dataReale, dataGioco: dataGioco, tagDaTesto: tagDaTesto, tagInLinea: tagInLinea,
    tagConInLinea: tagConInLinea, tagDelCampo: tagDelCampo, markdown: markdown, riempiTagNoti: riempiTagNoti,
    // F5.1: sistema grafico
    preferenze: preferenze, impostaPreferenze: impostaPreferenze, pixel: pixel, icone: icone,
    tessera: tessera, tesseraHtml: tesseraHtml, rune: rune, COLORI_NOTE: COLORI_NOTE, INDICI_NOTE: INDICI_NOTE,
    NOMI_NOTE: NOMI_NOTE, cornici: cornici, giro: giro, adattaTestata: adattaTestata, primoViaggio: primoViaggio,
    // F5.2: livello di spoiler, immagini con la versione
    spoiler: spoiler, impostaSpoiler: impostaSpoiler, spoilerPronto: spoilerPronto, immagine: immagine,
    // F6.0: le agende col giorno della settimana (D40); F6.6: le botteghe (D35-D39)
    Agenda: Agenda, Botteghe: Botteghe,
    // onda 3: conti e barre in un solo modo
    misuraConto: misuraConto, contoBarra: contoBarra, cifre: cifre, senzaPacifici: senzaPacifici };
}());
