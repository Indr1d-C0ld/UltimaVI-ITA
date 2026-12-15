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
   Un passo «escluso» (una strada diversa, catalogo escluso_se) conta come compiuto, come nel Diario.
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
    // i nomi dei principi nell'anello, sulla retta dal centro al loro cerchio
    nomiPrincipi: [[170, 26], [50, 254], [290, 254]],
    // le parti per insieme di principi (indici dei tre cerchi, in ordine): dove va il nome della virtù (vicino al
    // baricentro della parte, misurato sulla griglia del viewBox)
    parti: { '0': [170, 90], '1': [97, 218], '2': [243, 218], '0,1': [121, 146], '0,2': [219, 146], '1,2': [170, 236], '0,1,2': [170, 184], '': [170, 318] } };
  var NS = 'http://www.w3.org/2000/svg';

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
  function haTraguardo(id) { return (stato.r.cammino.traguardi || []).indexOf(id) >= 0; }

  /* Ciò che una virtù (o un principio, o il centro) ha e che le manca, già filtrato dallo spoiler: le missioni con i loro
     passi, i passi sciolti, i traguardi e le ombre, il karma, e il conto per accenderla (fatti / totale). */
  function bilancio(v) {
    var liv = U6.spoiler(), tutto = liv >= 2;
    var visti = {}, fatti = 0, totale = 0, coperti = { missioni: 0, passi: 0, traguardi: 0 };
    var missioni = (v.missioni || []).map(function (id) {
      var q = missione(id);
      if (!q) return null;
      var passi = q.passi.map(function (p) { var k = q.id + '/' + p.id; visti[k] = true; return { k: k, testo: p.testo, stato: statoPasso(k) }; });
      var n = passi.filter(function (p) { return p.stato !== 'manca'; }).length;
      fatti += n;
      totale += passi.length;
      var cominciata = n > 0;
      if (!cominciata && !tutto) { coperti.missioni++; return null; }
      var mostrati = passi.filter(function (p) { return tutto || p.stato !== 'manca'; });
      return { titolo: q.titolo, n: n, di: passi.length, passi: mostrati, coperti: passi.length - mostrati.length };
    }).filter(Boolean);
    var sciolti = [];
    (v.passi || []).forEach(function (k) {
      if (visti[k]) return;
      visti[k] = true;
      var qid = k.split('/')[0], pid = k.split('/')[1], q = missione(qid);
      var p = q && q.passi.filter(function (x) { return x.id === pid; })[0];
      if (!p) return;
      var s = statoPasso(k);
      totale++;
      if (s !== 'manca') fatti++;
      if (s !== 'manca' || tutto) sciolti.push({ k: k, testo: p.testo, stato: s }); else coperti.passi++;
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
      if (titoloVisibile) traguardi.push({ id: id, titolo: t.titolo, descrizione: descr ? t.descrizione : null, preso: preso });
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

  // --- il disegno dei cerchi ---
  function nodo(nome, attr, figli) {
    var n = document.createElementNS(NS, nome);
    Object.keys(attr || {}).forEach(function (k) { n.setAttribute(k, attr[k]); });
    (figli || []).forEach(function (f) { if (f) n.appendChild(f); });
    return n;
  }
  /* Un cerchio delle virtù: la parte di ogni virtù è un rettangolo colorato ritagliato dai cerchi dei suoi principi
     (clipPath annidati) e mascherato dagli altri (mask); l'anello di fuori è la virtù senza principi. */
  function cerchio(ce, idCerchio, coperto) {
    var principi = ce.principi.map(function (p) { return p.id; }), etichette = [];
    var svg = nodo('svg', { viewBox: '0 0 340 340', class: 'ruota-virtu', role: 'group', 'aria-label': ce.nome });
    var defs = nodo('defs');
    svg.appendChild(defs);
    G.centri.forEach(function (c, i) {
      defs.appendChild(nodo('clipPath', { id: idCerchio + '-c' + i }, [nodo('circle', { cx: c[0], cy: c[1], r: G.r })]));
    });
    defs.appendChild(nodo('clipPath', { id: idCerchio + '-fuori' }, [nodo('circle', { cx: G.c[0], cy: G.c[1], r: G.fuori })]));
    // il fondo dell'anello
    svg.appendChild(nodo('circle', { cx: G.c[0], cy: G.c[1], r: G.fuori, class: 'anello-ruota' }));
    ce.virtu.forEach(function (v, vi) {
      var dentro = v.principi.map(function (p) { return principi.indexOf(p); }).sort();
      var fuori = [0, 1, 2].filter(function (i) { return dentro.indexOf(i) < 0; });
      var b = coperto ? { parte: 0, fatti: 0, totale: 0 } : bilancio(v);
      var mid = idCerchio + '-m' + vi;
      defs.appendChild(nodo('mask', { id: mid }, [nodo('rect', { x: 0, y: 0, width: 340, height: 340, fill: 'white' })].concat(fuori.map(function (i) {
        return nodo('circle', { cx: G.centri[i][0], cy: G.centri[i][1], r: G.r, fill: 'black' });
      }))));
      var forma = nodo('rect', { x: 0, y: 0, width: 340, height: 340, mask: 'url(#' + mid + ')', fill: v.colore,
        'fill-opacity': (coperto ? 0.08 : 0.12 + 0.88 * b.parte).toFixed(3), class: 'parte-virtu' });
      var g = forma;
      (dentro.length ? dentro : ['fuori']).forEach(function (i) {
        g = nodo('g', { 'clip-path': 'url(#' + idCerchio + (i === 'fuori' ? '-fuori' : '-c' + i) + ')' }, [g]);
      });
      var pos = G.parti[dentro.join(',')];
      var etichetta = coperto ? null : nodo('g', { class: 'nome-virtu' + (b.parte >= 1 ? ' compiuta' : ''), tabindex: '0', role: 'link',
        'data-virtu': v.id, 'aria-label': v.nome + ': ' + Math.round(b.parte * 100) + ' per cento' }, [
        nodo('text', { x: pos[0], y: pos[1], 'text-anchor': 'middle' }),
        nodo('text', { x: pos[0], y: pos[1] + 11, 'text-anchor': 'middle', class: 'conto-virtu' })]);
      if (etichetta) {
        etichetta.childNodes[0].textContent = v.nome;
        etichetta.childNodes[1].textContent = b.totale ? b.fatti + '/' + b.totale : '';
      }
      // i colori prima, i nomi alla fine (sopra i bordi): un rettangolo mascherato prende i clic anche dove non si vede
      svg.appendChild(nodo('g', { class: 'virtu-' + v.id, 'data-virtu': v.id }, [g]));
      if (etichetta) etichette.push(etichetta);
    });
    // i bordi dei tre cerchi e i nomi dei principi
    G.centri.forEach(function (c, i) {
      svg.appendChild(nodo('circle', { cx: c[0], cy: c[1], r: G.r, class: 'bordo-principio' }));
      var t = nodo('text', { x: G.nomiPrincipi[i][0], y: G.nomiPrincipi[i][1], 'text-anchor': 'middle', class: 'nome-principio' });
      t.textContent = ce.principi[i].nome;
      svg.appendChild(t);
    });
    etichette.forEach(function (e) { svg.appendChild(e); });
    return svg;
  }

  // --- le schede ---
  function voceStato(s) { return s === 'fatto' ? 'compiuto' : s === 'escluso' ? 'un\'altra strada' : 'da fare'; }
  function elencoPassi(passi) {
    return '<ul class="passi-virtu">' + passi.map(function (p) {
      return '<li class="passo-' + p.stato + '"><span class="segno-passo" aria-hidden="true">' + (p.stato === 'manca' ? '○' : p.stato === 'escluso' ? '↷' : '●') +
        '</span> ' + esc(p.testo) + ' <span class="nascosto">(' + voceStato(p.stato) + ')</span></li>';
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
    var testa = '<summary>' + (typeof v.tessera === 'number' ? '<span class="' + (b.runa ? 'runa-accesa' : 'runa-spenta') + '">' + U6.tesseraHtml(v.tessera) + '</span>' : '<span class="pallino-virtu" style="--colore:' + esc(v.colore) + '" aria-hidden="true"></span>') +
      '<span class="titolo-virtu"><strong>' + esc(v.nome) + '</strong> <span class="nota-grigia">' +
      esc(v.sotto !== undefined ? v.sotto : principi.length ? principi.join(' · ') : 'nessun principio') + '</span></span>' +
      '<span class="barra-avanzamento piccola barra-virtu" role="img" aria-label="' + Math.round(b.parte * 100) + ' per cento"><span style="width:' + (b.parte * 100).toFixed(1) + '%"></span></span>' +
      '<span class="numero conto-scheda">' + b.fatti + '/' + b.totale + '</span></summary>';
    var c = '<div class="corpo-virtu">';
    if (v.perche) c += '<p class="perche-virtu">' + esc(v.perche) + '</p>';
    var fatti = [];
    if (v.citta) fatti.push('<dt>Città</dt><dd>' + esc(v.citta) + '</dd>');
    if (b.runa !== null) fatti.push('<dt>Runa</dt><dd>' + (b.runa ? 'avuta' : 'non ancora') + '</dd>');
    if (b.meditato !== null) fatti.push('<dt>Santuario</dt><dd>' + (b.meditato ? 'avete meditato all\'altare' : 'non ancora') + '</dd>');
    if (v.mantra) fatti.push('<dt>' + (v.etichettaMantra || 'Mantra') + '</dt><dd>' + (b.mantra ? '<span class="mantra">' + esc(b.mantra) + '</span>' : 'non ancora pronunciato') + '</dd>');
    if (v.sotterraneo && (tutto || b.traguardi.some(function (t) { return t.preso && /_1$/.test(t.id); }))) fatti.push('<dt>Sotterraneo</dt><dd>' + esc(v.sotterraneo) + '</dd>');
    if (v.statua) fatti.push('<dt>Statua</dt><dd>' + esc(v.statua) + '</dd>');
    if (fatti.length) c += '<dl class="fatti-virtu">' + fatti.join('') + '</dl>';
    b.missioni.forEach(function (m) {
      c += '<h4>' + esc(m.titolo) + ' <span class="nota-grigia">' + m.n + '/' + m.di + '</span></h4>' + elencoPassi(m.passi) +
        (m.coperti ? '<p class="nota-grigia">' + esc(plurale(m.coperti, 'passo ancora coperto', 'passi ancora coperti')) + '.</p>' : '');
    });
    if (b.sciolti.length) c += '<h4>Sul cammino</h4>' + elencoPassi(b.sciolti);
    if (b.traguardi.length) {
      c += '<h4>Traguardi</h4><ul class="traguardi-virtu">' + b.traguardi.map(function (t) {
        return '<li class="' + (t.preso ? 'preso' : 'da-prendere') + '"' + (t.descrizione ? ' title="' + esc(t.descrizione) + '"' : '') + '>' +
          '<span aria-hidden="true">' + (t.preso ? '☥' : '○') + '</span> ' + esc(t.titolo) + (t.preso ? '' : ' <span class="nascosto">(da sbloccare)</span>') + '</li>';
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
      figura.appendChild(cerchio(ce, 'r-' + ce.id, !svelato));
      if (svelato) figura.insertAdjacentHTML('beforeend', '<figcaption class="nota-grigia">' + esc(ce.spiega) + '</figcaption>');
      fig.appendChild(figura);
      if (svelato) {
        var schede = ce.virtu.map(function (v) { return scheda(v, ce); }).join('');
        var principi = ce.principi.filter(function (p) { return (p.missioni || []).length || (p.passi || []).length || (p.traguardi || []).length; })
          .map(function (p) { return scheda({ id: p.id, nome: p.nome, principi: [p.id], colore: p.colore, missioni: p.missioni, passi: p.passi,
            traguardi: p.traguardi, ombre: [], perche: p.perche,
            // la statua e la sillaba di un principio gargoyle: a passo compiuto (l'avete ascoltata) o con «Tutto»
            statua: p.statua && (liv >= 2 || statoPasso('sacra_missione/' + p.id) !== 'manca') ? p.statua : null,
            mantra: p.sillaba && (liv >= 2 || statoPasso('sacra_missione/' + p.id) !== 'manca') ? p.sillaba : null, mantraNoto: true, etichettaMantra: 'Sillaba',
            sotto: p.fiamma || '' }, ce); }).join('');
        var centro = ce.centro ? scheda({ id: ce.id + '-centro', nome: ce.centro.nome, principi: [], colore: '#868686', missioni: ce.centro.missioni,
          passi: [], traguardi: ce.centro.traguardi, ombre: ce.centro.ombre, sotto: '' }, ce) : '';
        fig.insertAdjacentHTML('beforeend', '<div class="schede-virtu">' + schede + '</div>' +
          (principi ? '<h4 class="sotto-cerchio">I principi</h4><div class="schede-virtu">' + principi + '</div>' : '') +
          (centro ? '<h4 class="sotto-cerchio">Al centro</h4><div class="schede-virtu">' + centro + '</div>' : ''));
      }
      box.appendChild(fig);
    });
    // un nome nel cerchio apre la sua scheda
    box.querySelectorAll('.nome-virtu').forEach(function (n) {
      var apri = function () {
        var d = el('virtu-' + n.getAttribute('data-virtu'));
        if (!d) return;
        d.open = true;
        d.scrollIntoView({ behavior: 'smooth', block: 'center' });
        d.querySelector('summary').focus({ preventScroll: true });
      };
      n.addEventListener('click', apri);
      n.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); apri(); } });
    });
  }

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
