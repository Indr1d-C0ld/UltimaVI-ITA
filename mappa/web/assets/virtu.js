/* Virtù (virtu.php; onda 2 dell'audit del 15/12/2026): il cammino delle virtù e l'epilogo «Che ne è stato di Britannia».
   Dati: api.php?azione=epilogo (inc/api_epilogo.php: i fatti della partita per il cammino, e l'epilogo quando si apre),
   dati/virtu.json (che cosa appartiene a ogni virtù), catalogo.json e i traguardi (titoli e testi), personaggi.json (i
   nomi nel karma). Disegna due cerchi come il Libro dei Cerchi dei gargoyle: tre principi che si sovrappongono e le otto
   virtù nelle sette parti e nell'anello di fuori; ogni parte si accende (colore pieno) quanto la virtù è compiuta.
   Sotto, una scheda per virtù con le rune, i santuari, il mantra, le missioni, i passi, i traguardi, le ombre e il karma.
   Livello di spoiler (D19; COMPONENTI.md §5, riga «Virtù»):
   - Nessuno: di ogni virtù solo ciò che è accaduto; ciò che manca si conta senza nominarlo (missioni, passi, traguardi:
     anche quelli non segreti); il mantra solo dopo il santuario; il cerchio dei gargoyle non c'è finché la partita non
     arriva fra loro (svela di virtu.json);
   - Prudente: come Nessuno, più i titoli dei traguardi non segreti con spoiler 0 o 1 non ancora sbloccati; il cerchio
     dei gargoyle c'è, coperto, con il solo invito;
   - Tutto: ogni missione, passo, traguardo, mantra e ombra, e il cerchio dei gargoyle intero.
   Un passo «escluso» (una strada diversa, catalogo escluso_se) non conta: né fra i compiuti né fra quelli da fare
   (onda 3; codice-onda2.md 2). Si vede solo in una missione cominciata davvero (un passo compiuto non escluso) e non con
   «Nessuno»: barrato, col ricordo di ciò che è successo (escluso_testo), come nel Diario.
   I cerchi sono pixel art (onda 3, S1): una tela a pixel di gioco ingrandita di un fattore intero, i colori della
   tavolozza, la parte compiuta col retino ordinato del gioco (un quarto, metà, tre quarti, pieno) invece delle
   trasparenze; i nomi sono testo vero sopra la tela, nei caratteri del gioco, a pixel interi.
   L'epilogo: api.php lo manda a finale visto; prima, solo con «Tutto» e dopo il pulsante «anteprima» (che lo chiede
   con anteprima=1). Lo disegna U6.Epilogo (assets/epilogo.js). */
(function () {
  'use strict';
  var U6 = window.U6, el = U6.el, esc = U6.esc;
  var parametri = new URLSearchParams(location.search);
  var partitaChiesta = parametri.has('partita') ? parseInt(parametri.get('partita'), 10) : null;
  // l'anteprima dell'epilogo, chiesta col pulsante (o con ?anteprima=1): il server la da' solo con lo spoiler «Tutto»
  var anteprima = parametri.get('anteprima') === '1';
  var stato = { r: null, virtu: null, catalogo: null, traguardi: {}, nomi: {} };
  var FASCE = ["Via dell'ombra", 'Cammino incerto', 'Viandante onesto', 'Sentiero della Virtù', 'Esemplare di Virtù'];
  var CAUSE = { furto: 'oggetti presi che non erano vostri', borseggio: 'incantesimi di Borseggio', guardie: 'guardie in allarme',
    caduto: 'compagni caduti in battaglia', specchio: 'specchi rotti', dialogo: 'parole e gesti nei dialoghi', altro: 'altro' };
  var SANTUARIO_PNG = { 192: 'Santuario dell\'Onestà', 193: 'Santuario della Compassione', 194: 'Santuario del Valore',
    195: 'Santuario della Giustizia', 196: 'Santuario del Sacrificio', 197: 'Santuario dell\'Onore', 198: 'Santuario della Spiritualità',
    199: 'Santuario dell\'Umiltà', 200: 'Altare della Singolarità' };
  // la geometria dei cerchi (viewBox 340×340): i tre principi, l'anello di fuori, e dove scrivere i nomi
  var G = { c: [170, 172], r: 80, fuori: 162, centri: [[170, 128], [128, 200], [212, 200]],
    // i nomi dei principi nell'anello (la linea di base): in alto e nei due angoli bassi, fuori dai cerchi
    nomiPrincipi: [[170, 26], [52, 270], [288, 270]],
    // le parti per insieme di principi (indici dei tre cerchi, in ordine): dove va il nome della virtù (la linea di base,
    // nella parte; onda 3: scelti perché i nomi a 8 pixel non si tocchino né a 150 né a 280 pixel di lato)
    parti: { '0': [170, 92], '1': [88, 232], '2': [252, 232], '0,1': [108, 146], '0,2': [232, 146], '1,2': [170, 256], '0,1,2': [170, 196], '': [170, 318] } };

  function api(azione, p) {
    return U6.api(azione, null, p).then(function (d) { if (!d || d.errore) throw d || { errore: 'risposta vuota' }; return d; });
  }
  function plurale(n, uno, tanti) { return n + ' ' + (n === 1 ? uno : tanti); }
  function segno(n) { return (n > 0 ? '+' : n < 0 ? '−' : '') + Math.abs(n); }

  // --- i fatti della partita ---
  function statoPasso(k) {
    var p = stato.r.cammino.passi || {};
    return p[k] === 0 ? 'fatto' : p[k] === 1 ? 'escluso' : 'manca';
  }
  function vero(c) {
    if (!c) return false;
    if (c.tipo === 'passo') return statoPasso(c.id) !== 'manca';
    if (c.tipo === 'una') return (c.di || []).some(vero);
    if (c.tipo === 'tutte') return (c.di || []).every(vero);
    return false;
  }
  function missione(id) { return (stato.catalogo.quest || []).filter(function (q) { return q.id === id; })[0]; }
  // cominciata davvero: almeno un passo compiuto che non sia escluso (un'uccisione non apre una missione mai vista)
  function cominciata(q) { return !!q && q.passi.some(function (p) { return statoPasso(q.id + '/' + p.id) === 'fatto'; }); }
  // un passo escluso si mostra (barrato, col ricordo) solo in una missione cominciata e non con «Nessuno»
  function esclusoVisibile(q, liv) { return liv >= 1 && (liv >= 2 || cominciata(q)); }
  function haTraguardo(id) { return (stato.r.cammino.traguardi || []).indexOf(id) >= 0; }

  /* Ciò che una virtù (o un principio, o il centro) ha e che le manca, già filtrato dallo spoiler: le missioni con i loro
     passi, i passi sciolti, i traguardi e le ombre, il karma, e il conto per accenderla (fatti / totale). */
  function bilancio(v) {
    var liv = U6.spoiler(), tutto = liv >= 2;
    // onda 4: perche' una voce sta in questo nodo (virtu.json 'legami', il cerchio dei gargoyle): e' una battuta di chi
    // s'incontra piu' avanti, quindi solo accanto a cio' che e' compiuto, o con «Tutto»
    var legame = function (k, compiuto) { var l = (v.legami || {})[k]; return l && (compiuto || tutto) ? l.testo : null; };
    var visti = {}, fatti = 0, totale = 0, coperti = { missioni: 0, passi: 0, traguardi: 0 };
    var missioni = (v.missioni || []).map(function (id) {
      var q = missione(id);
      if (!q) return null;
      var passi = q.passi.map(function (p) { var k = q.id + '/' + p.id; visti[k] = true;
        return { k: k, testo: p.testo, fare: p.da_fare || p.testo, ricordo: p.escluso_testo || '', stato: statoPasso(k) }; });
      // il conto: i passi compiuti su quelli che si possono ancora compiere (un passo escluso non e' ne' fatto ne' da fare)
      var n = passi.filter(function (p) { return p.stato === 'fatto'; }).length;
      var esclusi = passi.filter(function (p) { return p.stato === 'escluso'; }).length;
      fatti += n;
      totale += passi.length - esclusi;
      if (!cominciata(q) && !tutto) { coperti.missioni++; return null; }
      var vediEsclusi = esclusoVisibile(q, liv);
      var mostrati = passi.filter(function (p) { return p.stato === 'fatto' || (p.stato === 'escluso' ? vediEsclusi : tutto); });
      var nascosti = passi.filter(function (p) { return p.stato === 'manca' && !tutto; }).length;
      return { legame: legame(id, n > 0 && n === passi.length - esclusi), titolo: q.titolo, n: n, di: passi.length - esclusi, esclusi: vediEsclusi ? esclusi : 0, passi: mostrati, coperti: nascosti };
    }).filter(Boolean);
    var sciolti = [];
    (v.passi || []).forEach(function (k) {
      if (visti[k]) return;
      visti[k] = true;
      var qid = k.split('/')[0], pid = k.split('/')[1], q = missione(qid);
      var p = q && q.passi.filter(function (x) { return x.id === pid; })[0];
      if (!p) return;
      var s = statoPasso(k);
      if (s === 'escluso') {
        if (esclusoVisibile(q, liv)) sciolti.push({ k: k, testo: p.testo, ricordo: p.escluso_testo || '', stato: s });
        return;
      }
      totale++;
      if (s === 'fatto') fatti++;
      if (s === 'fatto' || tutto) sciolti.push({ k: k, testo: p.testo, fare: p.da_fare || p.testo, stato: s,
        legame: legame(k, s === 'fatto') }); else coperti.passi++;
    });
    var traguardi = [];
    (v.traguardi || []).forEach(function (id) {
      var t = stato.traguardi[id];
      if (!t) return;
      totale++;
      var preso = haTraguardo(id);
      if (preso) fatti++;
      var sp = typeof t.spoiler === 'number' ? t.spoiler : 0;
      var titoloVisibile = preso || tutto || (liv === 1 && !t.segreto && sp <= 1);
      var descr = preso || tutto || (!t.segreto && sp === 0);
      if (titoloVisibile) traguardi.push({ id: id, titolo: t.titolo, descrizione: descr ? t.descrizione : null, preso: preso,
        legame: legame(id, preso) });
      else coperti.traguardi++;
    });
    // le ombre: i traguardi che offendono la virtù, solo quelli sbloccati (con «Tutto» anche le ombre evitate)
    var ombre = (v.ombre || []).map(function (id) {
      var t = stato.traguardi[id];
      if (!t) return null;
      var presa = haTraguardo(id);
      return presa || tutto ? { titolo: t.titolo, descrizione: t.descrizione, presa: presa } : null;
    }).filter(Boolean);
    // la runa e il santuario (solo le virtù di Britannia)
    var runa = typeof v.runa === 'number' ? (stato.r.cammino.oggetti || []).indexOf(v.runa) >= 0 : null;
    if (runa !== null) { totale++; if (runa) fatti++; }
    var meditato = typeof v.santuario === 'number' ? (stato.r.cammino.meditati || []).indexOf(192 + v.santuario) >= 0 : null;
    var mantraNoto = !!v.mantra && (tutto || v.mantraNoto || (typeof v.santuario === 'number' ?
      statoPasso('santuari/santuario_' + v.santuario) !== 'manca' || statoPasso('santuari/liberazione_' + v.santuario) !== 'manca' :
      statoPasso('sacra_missione/mantra') !== 'manca'));
    // il karma: le cause del registro e i dialoghi dei personaggi della virtù
    var karma = [], somma = 0, kc = stato.r.cammino.karma_cause || {}, kp = stato.r.cammino.karma_png || {};
    ((v.karma || {}).cause || []).forEach(function (c) {
      var x = kc[c];
      if (x && x.n) { karma.push({ voce: CAUSE[c] || c, n: x.n, somma: x.somma }); somma += x.somma; }
    });
    ((v.karma || {}).png || []).forEach(function (n) {
      var s = kp[String(n)];
      if (typeof s === 'number' && s) { karma.push({ voce: SANTUARIO_PNG[n] || stato.nomi[n] || 'n. ' + n, somma: s }); somma += s; }
    });
    return { missioni: missioni, sciolti: sciolti, traguardi: traguardi, ombre: ombre, runa: runa, meditato: meditato,
      mantra: mantraNoto ? v.mantra : null, karma: karma, sommaKarma: somma, fatti: fatti, totale: totale, coperti: coperti,
      parte: totale ? fatti / totale : 0 };
  }

  // --- il disegno dei cerchi, a pixel di gioco (onda 3, S1) ---
  /* Un cerchio delle virtù è una tela di n×n pixel di gioco (n secondo la larghezza: 150-280), ingrandita del pixel di
     gioco (--px) con image-rendering: pixelated. Ogni pixel dentro l'anello prende il colore della parte in cui cade
     (l'insieme dei principi che lo contengono) secondo il retino ordinato 4×4 (Bayer): un quarto, metà o tre quarti dei
     pixel per una virtù cominciata, tutti per una compiuta, nessuno per una mai toccata; gli altri hanno il fondo
     (--carta-2). I bordi dei cerchi sono un pixel di --orlo. Solo colori della tavolozza (virtu.json e i ruoli di
     base.css), niente trasparenze. I nomi delle virtù sono pulsanti sopra la tela, nel carattere del gioco a 8 pixel,
     messi a pixel interi dopo averne misurato la larghezza (centrati dal browser cadrebbero a mezzo pixel). */
  var BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
  var ruote = [];
  function quarti(parte) { return parte <= 0 ? 0 : parte >= 1 ? 4 : Math.max(1, Math.min(3, Math.round(parte * 4))); }
  function rgb(c) {
    var m = /^#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(String(c || '').trim());
    return m ? [parseInt(m[1], 16), parseInt(m[2], 16), parseInt(m[3], 16)] : [0, 0, 0];
  }
  function ruolo(nome) { return rgb(getComputedStyle(document.documentElement).getPropertyValue(nome)); }

  // la tela: n pixel di gioco di lato
  function pittura(tela, ce, coperto, n, parti) {
    var s = n / 340, ctx = tela.getContext('2d');
    tela.width = n; tela.height = n;
    var img = ctx.createImageData(n, n), d = img.data, fondo = ruolo('--carta-2'), orlo = ruolo('--orlo');
    var cx = G.c[0] * s, cy = G.c[1] * s, R = G.fuori * s, r = G.r * s;
    var centri = G.centri.map(function (c) { return [c[0] * s, c[1] * s]; });
    var dentro = function (x, y, X, Y, raggio) { var dx = x + 0.5 - X, dy = y + 0.5 - Y; return dx * dx + dy * dy <= raggio * raggio; };
    var nell = function (x, y, i) { return i < 0 ? dentro(x, y, cx, cy, R) : dentro(x, y, centri[i][0], centri[i][1], r); };
    // sul bordo di un cerchio: dentro, con un vicino fuori
    var bordo = function (x, y, i) { return nell(x, y, i) && (!nell(x - 1, y, i) || !nell(x + 1, y, i) || !nell(x, y - 1, i) || !nell(x, y + 1, i)); };
    for (var y = 0; y < n; y++) {
      for (var x = 0; x < n; x++) {
        if (!nell(x, y, -1)) continue;                         // fuori: trasparente, la pagina sotto
        var c = fondo;
        if (bordo(x, y, -1) || bordo(x, y, 0) || bordo(x, y, 1) || bordo(x, y, 2)) c = orlo;
        else if (!coperto) {
          var k = [0, 1, 2].filter(function (i) { return nell(x, y, i); }).join(','), p = parti[k];
          if (p && BAYER[(y % 4) * 4 + (x % 4)] < p.livello * 4) c = p.colore;
        }
        var o = (y * n + x) * 4;
        d[o] = c[0]; d[o + 1] = c[1]; d[o + 2] = c[2]; d[o + 3] = 255;
      }
    }
    ctx.putImageData(img, 0, 0);
  }

  // un'etichetta a pixel interi: centrata su x (pixel di gioco), dentro la tela
  function piazza(e, x, y, n, px) {
    var w = Math.ceil(e.getBoundingClientRect().width / px - 1e-3);
    e.style.left = Math.max(0, Math.min(n - w, Math.round(x - w / 2))) * px + 'px';
    e.style.top = Math.max(0, y) * px + 'px';
  }

  function disegnaRuota(ru) {
    var px = U6.pixel(), largo = ru.figura.clientWidth;
    var n = Math.max(150, Math.min(280, Math.floor(largo / px)));
    ru.n = n;
    var s = n / 340, box = ru.box, ce = ru.ce;
    box.style.setProperty('--lato', n);
    var parti = {}, principi = ce.principi.map(function (p) { return p.id; });
    box.querySelectorAll('.nome-virtu, .nome-principio').forEach(function (e) { e.remove(); });
    ce.virtu.forEach(function (v) {
      var dentro = v.principi.map(function (p) { return principi.indexOf(p); }).sort().join(',');
      var b = ru.coperto ? null : bilancio(v);
      if (b) parti[dentro] = { colore: rgb(v.colore), livello: quarti(b.parte) };
      if (!b) return;
      var pos = G.parti[dentro];
      var e = document.createElement('button');
      e.type = 'button';
      e.className = 'come-link nome-virtu' + (b.parte >= 1 ? ' compiuta' : '');
      e.setAttribute('data-virtu', v.id);
      e.setAttribute('aria-label', v.nome + ': ' + (b.totale ? b.fatti + ' su ' + b.totale : 'niente ancora'));
      // il conto sotto il nome solo dove c'e' posto (da 220 pixel di lato); sul telefono e' nelle schede qui sotto
      e.innerHTML = '<span class="riga-nome">' + esc(v.nome) + '</span>' + (b.totale && n >= 220 ? '<span class="riga-conto">' + b.fatti + '/' + b.totale + '</span>' : '');
      box.appendChild(e);
      // righe di 10 pixel di gioco: il nome finisce sulla linea di base della parte
      piazza(e, pos[0] * s, Math.round(pos[1] * s) - 9, n, px);
      // la riga piu' corta, centrata sotto la piu' lunga a pixel interi
      var righe = e.querySelectorAll('span'), W = e.getBoundingClientRect().width;
      righe.forEach(function (r) {
        var w = r.getBoundingClientRect().width;
        r.style.marginLeft = Math.round((W - w) / 2 / px) * px + 'px';
      });
    });
    // i nomi dei principi nell'anello, solo a cerchio svelato
    if (!ru.coperto) {
      ce.principi.forEach(function (p, i) {
        var t = document.createElement('span');
        t.className = 'nome-principio';
        t.setAttribute('aria-hidden', 'true');
        t.textContent = p.nome;
        box.appendChild(t);
        piazza(t, G.nomiPrincipi[i][0] * s, Math.round(G.nomiPrincipi[i][1] * s) - 8, n, px);
      });
    }
    pittura(ru.tela, ce, ru.coperto, n, parti);
  }

  function cerchio(ce, idCerchio, coperto, figura) {
    var box = document.createElement('div');
    box.className = 'ruota-virtu';
    box.id = idCerchio;
    box.setAttribute('role', 'group');
    // coperto (Prudente, prima dei gargoyle): niente nomi, ne' sulla tela ne' per i lettori di schermo
    box.setAttribute('aria-label', coperto ? 'Un altro cerchio' : ce.nome);
    var tela = document.createElement('canvas');
    tela.className = 'tela-ruota';
    tela.setAttribute('aria-hidden', 'true');
    box.appendChild(tela);
    ruote.push({ ce: ce, coperto: coperto, figura: figura, box: box, tela: tela, n: 0 });
    return box;
  }
  function ridisegnaRuote(soloSeCambia) {
    var px = U6.pixel();
    ruote = ruote.filter(function (ru) { return ru.box.isConnected; });
    ruote.forEach(function (ru) {
      var n = Math.max(150, Math.min(280, Math.floor(ru.figura.clientWidth / px)));
      if (!soloSeCambia || n !== ru.n) disegnaRuota(ru);
    });
  }
  if (window.ResizeObserver) {
    var attesaRuote = 0;
    new ResizeObserver(function () {
      cancelAnimationFrame(attesaRuote);
      attesaRuote = requestAnimationFrame(function () { ridisegnaRuote(true); });
    }).observe(el('cammino'));
  }
  // tema (i colori dei ruoli) e scala dei pixel
  document.addEventListener('u6:preferenze', function () { ridisegnaRuote(false); });

  // --- le schede ---
  function voceStato(s) { return s === 'fatto' ? 'compiuto' : s === 'escluso' ? 'un\'altra strada' : 'da fare'; }
  // un passo da fare all'imperativo (da_fare del catalogo), uno fatto al passato; un passo escluso (onda 3): barrato, poi «Un'altra strada:» e il ricordo di cio' che e' successo, come nel Diario; la
  // dicitura si legge una volta sola (codice-onda2.md 18)
  function rigaLegame(t) { return t ? '<span class="legame-virtu">' + esc(t) + '</span>' : ''; }
  function elencoPassi(passi) {
    return '<ul class="passi-virtu">' + passi.map(function (p) {
      if (p.stato === 'escluso') {
        return '<li class="passo-escluso"><span class="segno-passo" aria-hidden="true">↷</span> <s>' + esc(p.testo) + '</s> ' +
          '<span class="etichetta-strada">Un\'altra strada' + (p.ricordo ? ':</span> ' + esc(p.ricordo) : '.</span>') + '</li>';
      }
      return '<li class="passo-' + p.stato + '"><span class="segno-passo" aria-hidden="true">' + (p.stato === 'manca' ? '○' : '●') +
        '</span> ' + esc(p.stato === 'manca' ? p.fare : p.testo) + ' <span class="nascosto">(' + voceStato(p.stato) + ')</span>' + rigaLegame(p.legame) + '</li>';
    }).join('') + '</ul>';
  }
  function coperti(c) {
    var v = [];
    if (c.missioni) v.push(plurale(c.missioni, 'missione', 'missioni'));
    if (c.passi) v.push(plurale(c.passi, 'passo', 'passi'));
    if (c.traguardi) v.push(plurale(c.traguardi, 'traguardo', 'traguardi'));
    return v.length ? '<p class="nota-grigia coperti-virtu">Ancora da scoprire: ' + esc(v.join(', ')) + '.</p>' : '';
  }
  function scheda(v, ce) {
    var b = bilancio(v), tutto = U6.spoiler() >= 2;
    var principi = v.principi.map(function (p) { return ce.principi.filter(function (x) { return x.id === p; })[0].nome; });
    var testa = '<summary>' + (typeof v.tessera === 'number' ? '<span class="' + (b.runa ? 'runa-accesa' : 'runa-spenta') + '">' + U6.tesseraHtml(v.tessera) + '</span>' : '<span class="tassello-virtu" style="--colore:' + esc(v.colore) + '" aria-hidden="true"></span>') +
      '<span class="titolo-virtu"><strong>' + esc(v.nome) + '</strong> <span class="nota-grigia">' +
      esc(v.sotto !== undefined ? v.sotto : principi.length ? principi.join(' · ') : 'nessun principio') + '</span></span>' +
      '<span class="barra-avanzamento piccola barra-virtu" role="img" aria-label="' + Math.round(b.parte * 100) + ' per cento"><span style="width:' + (b.parte * 100).toFixed(1) + '%"></span></span>' +
      '<span class="numero conto-scheda">' + b.fatti + '/' + b.totale + '</span></summary>';
    var c = '<div class="corpo-virtu">';
    // il perche' del cerchio dei gargoyle e' una citazione: il libro da cui viene ('perche_da', onda 4)
    if (v.perche) c += '<p class="perche-virtu">' + esc(v.perche) + (v.perche_da ? ' <cite>' + esc(v.perche_da) + '</cite>' : '') + '</p>';
    var fatti = [];
    if (v.citta) fatti.push('<dt>Città</dt><dd>' + esc(v.citta) + '</dd>');
    if (b.runa !== null) fatti.push('<dt>Runa</dt><dd>' + (b.runa ? 'avuta' : 'non ancora') + '</dd>');
    if (b.meditato !== null) fatti.push('<dt>Santuario</dt><dd>' + (b.meditato ? 'avete meditato all\'altare' : 'non ancora') + '</dd>');
    if (v.mantra) fatti.push('<dt>' + (v.etichettaMantra || 'Mantra') + '</dt><dd>' + (b.mantra ? '<span class="mantra">' + esc(b.mantra) + '</span>' : 'non ancora pronunciato') + '</dd>');
    if (v.sotterraneo && (tutto || b.traguardi.some(function (t) { return t.preso && /_1$/.test(t.id); }))) fatti.push('<dt>Sotterraneo</dt><dd>' + esc(v.sotterraneo) + '</dd>');
    if (v.statua) fatti.push('<dt>Statua</dt><dd>' + esc(v.statua) + '</dd>');
    if (fatti.length) c += '<dl class="fatti-virtu">' + fatti.join('') + '</dl>';
    b.missioni.forEach(function (m) {
      c += '<h4>' + esc(m.titolo) + ' <span class="nota-grigia">' + m.n + '/' + m.di +
        (m.esclusi ? ' · ' + esc(plurale(m.esclusi, 'passo', 'passi')) + ' per un\'altra strada' : '') + '</span></h4>' + (m.legame ? '<p class="legame-missione">' + rigaLegame(m.legame) + '</p>' : '') + elencoPassi(m.passi) +
        (m.coperti ? '<p class="nota-grigia">' + esc(plurale(m.coperti, 'passo ancora coperto', 'passi ancora coperti')) + '.</p>' : '');
    });
    if (b.sciolti.length) c += '<h4>Sul cammino</h4>' + elencoPassi(b.sciolti);
    if (b.traguardi.length) {
      c += '<h4>Traguardi</h4><ul class="traguardi-virtu">' + b.traguardi.map(function (t) {
        return '<li class="' + (t.preso ? 'preso' : 'da-prendere') + '"' + (t.descrizione ? ' title="' + esc(t.descrizione) + '"' : '') + '>' +
          '<span aria-hidden="true">' + (t.preso ? '☥' : '○') + '</span> ' + esc(t.titolo) + (t.preso ? '' : ' <span class="nascosto">(da sbloccare)</span>') + rigaLegame(t.legame) + '</li>';
      }).join('') + '</ul>';
    }
    if (b.ombre.length) {
      c += '<h4>Ombre</h4><ul class="ombre-virtu">' + b.ombre.map(function (o) {
        return '<li class="' + (o.presa ? 'presa' : 'evitata') + '" title="' + esc(o.descrizione || '') + '">' + esc(o.titolo) +
          (o.presa ? '' : ' <span class="nota-grigia">(evitata finora)</span>') + '</li>';
      }).join('') + '</ul>';
    }
    if (b.karma.length) {
      c += '<h4>Karma <span class="nota-grigia">' + esc(segno(b.sommaKarma)) + '</span></h4><ul class="karma-virtu">' + b.karma.map(function (k) {
        return '<li>' + esc(k.voce) + ': <span class="numero">' + esc(segno(k.somma)) + '</span>' + (k.n ? ' <span class="nota-grigia">(' + esc(plurale(k.n, 'volta', 'volte')) + ')</span>' : '') + '</li>';
      }).join('') + '</ul>';
    }
    c += coperti(b.coperti) + '</div>';
    return '<details class="scheda virtu-scheda" id="virtu-' + esc(v.id) + '">' + testa + c + '</details>';
  }

  function disegnaCammino() {
    var box = el('cammino'), liv = U6.spoiler(), r = stato.r;
    box.removeAttribute('aria-busy');
    box.innerHTML = '<h2 id="titolo-cammino" class="nascosto">I cerchi delle virtù</h2>';
    if (!r.partita) {
      box.insertAdjacentHTML('beforeend', '<p class="nota-grigia">Il diario non ha ancora nessuna partita: il cammino comincia con il viaggio.</p>');
      return;
    }
    // il karma di adesso, in cima
    if (typeof r.cammino.karma === 'number') {
      var k = r.cammino.karma;
      box.insertAdjacentHTML('beforeend', '<p class="karma-cammino">Karma <strong class="numero">' + k + '</strong> · ' +
        esc(FASCE[Math.max(0, Math.min(4, Math.floor(k / 20)))]) + '</p>');
    }
    stato.virtu.cerchi.forEach(function (ce) {
      var svelato = !ce.svela || vero(ce.svela) || liv >= 2;
      if (!svelato && liv === 0) return;
      var fig = document.createElement('section');
      fig.className = 'cerchio-virtu cerchio-' + ce.id;
      fig.setAttribute('aria-labelledby', 'titolo-' + ce.id);
      fig.innerHTML = '<h3 id="titolo-' + esc(ce.id) + '">' + esc(svelato ? ce.nome : 'Un altro cerchio') + '</h3>' +
        '<p class="nota-grigia">' + esc(svelato ? ce.sottotitolo : 'Si rivelerà quando il viaggio vi porterà dove lo si conosce.') + '</p>';
      var figura = document.createElement('figure');
      figura.className = 'figura-ruota';
      figura.appendChild(cerchio(ce, 'r-' + ce.id, !svelato, figura));
      if (svelato) figura.insertAdjacentHTML('beforeend', '<figcaption class="nota-grigia">' + esc(ce.spiega) + '</figcaption>');
      fig.appendChild(figura);
      if (svelato) {
        var schede = ce.virtu.map(function (v) { return scheda(v, ce); }).join('');
        var principi = ce.principi.filter(function (p) { return (p.missioni || []).length || (p.passi || []).length || (p.traguardi || []).length; })
          .map(function (p) { return scheda({ id: p.id, nome: p.nome, principi: [p.id], colore: p.colore, missioni: p.missioni, passi: p.passi,
            traguardi: p.traguardi, ombre: [], perche: p.perche, perche_da: p.perche_da, legami: p.legami,
            // la statua e la sillaba di un principio gargoyle: a passo compiuto (l'avete ascoltata) o con «Tutto»
            statua: p.statua && (liv >= 2 || statoPasso('sacra_missione/' + p.id) !== 'manca') ? p.statua : null,
            mantra: p.sillaba && (liv >= 2 || statoPasso('sacra_missione/' + p.id) !== 'manca') ? p.sillaba : null, mantraNoto: true, etichettaMantra: 'Sillaba',
            sotto: p.fiamma || '' }, ce); }).join('');
        var centro = ce.centro ? scheda({ id: ce.id + '-centro', nome: ce.centro.nome, principi: [], colore: '#868686', missioni: ce.centro.missioni,
          passi: [], traguardi: ce.centro.traguardi, ombre: ce.centro.ombre, perche: ce.centro.perche, perche_da: ce.centro.perche_da,
          legami: ce.centro.legami, sotto: '' }, ce) : '';
        fig.insertAdjacentHTML('beforeend', '<div class="schede-virtu">' + schede + '</div>' +
          (principi ? '<h4 class="sotto-cerchio">I principi</h4><div class="schede-virtu">' + principi + '</div>' : '') +
          (centro ? '<h4 class="sotto-cerchio">Al centro</h4><div class="schede-virtu">' + centro + '</div>' : ''));
      }
      box.appendChild(fig);
    });
    // la tela e i nomi, a figura nella pagina (si misurano); di nuovo a caratteri caricati (cambiano le larghezze)
    ridisegnaRuote(false);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { ridisegnaRuote(false); });
  }
  // un nome nel cerchio apre la sua scheda (sono pulsanti: Invio e spazio li premono da se')
  el('cammino').addEventListener('click', function (e) {
    var n = e.target.closest('.nome-virtu');
    var d = n && el('virtu-' + n.getAttribute('data-virtu'));
    if (!d) return;
    d.open = true;
    d.scrollIntoView({ behavior: 'smooth', block: 'center' });
    d.querySelector('summary').focus({ preventScroll: true });
  });

  function disegnaEpilogo() {
    var box = el('corpo-epilogo'), r = stato.r, liv = U6.spoiler(), invito = el('invito-epilogo');
    invito.hidden = true;
    if (!r.partita) { box.innerHTML = '<p class="nota-grigia">Nessuna partita, ancora.</p>'; return; }
    if (r.aperto && r.epilogo) {
      // un'anteprima vale solo finché resta «Tutto»: scendendo di livello si richiude
      if (r.anteprima && liv < 2) { anteprima = false; carica(); return; }
      box.innerHTML = (r.anteprima ? '<p class="avviso-anteprima" role="note"><strong>Anteprima.</strong> Il diario non ha ancora visto la fine del viaggio: ' +
        'è ciò che si racconterebbe se finisse oggi. <button type="button" class="come-link" id="chiudi-anteprima">Richiudila</button></p>' : '') +
        U6.Epilogo.html(r.epilogo);
      if (!r.anteprima) {
        invito.innerHTML = 'Il viaggio è compiuto. <a href="#epilogo">Leggete che ne è stato di Britannia</a>.';
        invito.hidden = false;
      }
      var chiudi = el('chiudi-anteprima');
      if (chiudi) chiudi.addEventListener('click', function () { anteprima = false; carica(); });
      return;
    }
    var html = '<div class="epilogo-chiuso"><p>Questa pagina si scriverà alla fine del viaggio, quando il diario ne avrà visto il finale: ' +
      'una scheda per ogni storia che avrete chiuso, o lasciato a metà, lungo la strada.</p>';
    if (liv >= 2) {
      html += '<p><button type="button" id="apri-anteprima">Mostra un\'anteprima</button> <span class="nota-grigia">Con lo spoiler «Tutto»: ' +
        'come andrebbe a finire se il viaggio finisse oggi, e anche le strade non ancora prese.</span></p>';
    }
    box.innerHTML = html + '</div>';
    var b = el('apri-anteprima');
    if (b) b.addEventListener('click', function () { anteprima = true; carica(); });
  }

  function scriviLivello() {
    var t = ['Spoiler «Nessuno»: si vede solo ciò che avete fatto; il resto si conta senza nominarlo.',
      'Spoiler «Prudente»: si vede ciò che avete fatto e il titolo dei traguardi non segreti; il resto resta coperto.',
      'Spoiler «Tutto»: ogni missione, passo e traguardo di ogni virtù, e l\'anteprima dell\'epilogo.'][U6.spoiler()];
    el('livello-spoiler').textContent = t;
  }

  function partite() {
    var r = stato.r, box = el('scelta-partita'), sel = el('partita');
    if (!r.partite || r.partite.length < 2) { box.hidden = true; return; }
    sel.innerHTML = r.partite.map(function (p) {
      return '<option value="' + p.id + '"' + (+p.id === +r.partita ? ' selected' : '') + '>' + esc((p.avatar || 'Avatar') + ' · n. ' + p.id) + '</option>';
    }).join('');
    box.hidden = false;
  }

  function disegna() {
    if (!stato.r) return;
    scriviLivello();
    partite();
    disegnaCammino();
    disegnaEpilogo();
  }

  function carica() {
    var p = {};
    if (partitaChiesta !== null && !isNaN(partitaChiesta)) p.partita = partitaChiesta;
    if (anteprima) p.anteprima = 1;
    return api('epilogo', p).then(function (r) { stato.r = r; disegna(); }).catch(function (e) {
      var box = el('cammino');
      box.removeAttribute('aria-busy');
      box.innerHTML = '<p class="errore-modulo" role="alert">Il cammino non si è potuto leggere' + (e && e.riprova ? ': riprovate fra poco.' : '.') + '</p>';
    });
  }

  el('partita').addEventListener('change', function () {
    partitaChiesta = parseInt(this.value, 10);
    anteprima = false;
    var u = new URL(location.href);
    u.searchParams.set('partita', String(partitaChiesta));
    history.replaceState(null, '', u);
    carica();
  });

  Promise.all([U6.dati('virtu'), U6.dati('catalogo'), U6.dati('traguardi_generali').catch(function () { return []; }),
    U6.dati('traguardi_nuovi').catch(function () { return []; }), U6.dati('personaggi').catch(function () { return []; }), U6.spoilerPronto()])
    .then(function (t) {
      stato.virtu = t[0];
      stato.catalogo = t[1] || {};
      var lista = function (x) { return Array.isArray(x) ? x : (x && x.traguardi) || []; };
      (stato.catalogo.traguardi || []).concat(lista(t[2]), lista(t[3])).forEach(function (x) { if (x && x.id) stato.traguardi[x.id] = x; });
      (t[4] || []).forEach(function (x) { if (x && x.id != null) stato.nomi[x.id] = x.nome; });
      return carica();
    }).catch(function () {
      var box = el('cammino');
      box.removeAttribute('aria-busy');
      box.innerHTML = '<p class="errore-modulo" role="alert">I dati del sito non si sono potuti leggere.</p>';
    });
  // lo spoiler cambia: si ridisegna; l'anteprima la decide il server, quindi tornando sotto «Tutto» si richiede
  // (l'epilogo e le strade non prese li filtra il server col livello salvato: si ridisegna subito e si richiede quando il
  // salvataggio delle Preferenze ha avuto il tempo di arrivare)
  var rilettura = null;
  document.addEventListener('u6:spoiler', function () {
    if (U6.spoiler() < 2) anteprima = false;
    disegna();
    clearTimeout(rilettura);
    rilettura = setTimeout(carica, 800);
  });
}());
