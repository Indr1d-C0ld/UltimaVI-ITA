/* Archivio (archivio.php; PROGETTO_F5.md 5 bis.2, proposte 16 e 27): le schermate e i salvataggi.
   Schermate: i filtri chiedono ad api.php (azione schermate) una pagina della galleria, che si disegna a pellicola per
   partita e giorno; un fotogramma apre il visore (azione schermata) con l'immagine a scala intera, la scheda, la
   compagnia e il diario di quel minuto; sotto, l'annotazione (un appunto di tipo 'schermata', salvato da solo come nel
   Quaderno) e la condivisione (azioni condividi e revoca: un collegamento pubblico a condivisa.php, il BBCode per il
   forum, lo scarico). Salvataggi: le carte di privato/salvataggi/indice.json (azione salvataggi), il confronto fra
   due.
   Indirizzi: archivio.php#schermata=ID apre il visore su una schermata, archivio.php#salvataggi la seconda scheda. */
(function () {
  'use strict';
  var U6 = window.U6, el = U6.el, esc = U6.esc;
  var LIVELLI = ['in superficie', 'sotterranei, livello 1', 'sotterranei, livello 2', 'sotterranei, livello 3',
    'sotterranei, livello 4', 'Terra dei Gargoyle'];
  var GIORNI = ['domenica', 'lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato'];
  var MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre',
    'novembre', 'dicembre'];
  // le cinque fasce del karma (cronista.py FASCE, karma_bar.cpp: 20 punti ciascuna), come negli Annali
  var FASCE = [[0, "Via dell'ombra"], [20, 'Cammino incerto'], [40, 'Viandante onesto'], [60, 'Sentiero della Virtù'],
    [80, 'Esemplare di Virtù']];
  // il multiplo piu' grande con cui si ingrandisce una schermata nel visore, in pixel dello schermo per pixel del gioco
  // a densita' 1 (4: 1280x800); il visore sceglie il piu' grande che entra
  var SCALA_MASSIMA = 4;
  var ATTESA_NOTA = 1200, ATTESA_CERCA = 400;

  var dati = null;            // l'ultima risposta dell'azione schermate
  var ordine = [];            // gli id della pagina nell'ordine in cui si vedono nella galleria
  var pagina = 1;
  var tagScelto = '';
  var scelta = null;          // la schermata aperta nel visore (risposta dell'azione schermata)
  var richiesta = 0;          // numero dell'ultima richiesta della galleria: le risposte vecchie non contano
  var aperta = 0;             // numero dell'ultima richiesta del visore
  var timerCerca = 0;

  // ---------------------------------------------------------------------------------------------- piccoli attrezzi
  function due(n) { return String(n).padStart(2, '0'); }
  function giornoLocale(iso) {
    var d = new Date(iso);
    return isNaN(d) ? '' : d.getFullYear() + '-' + due(d.getMonth() + 1) + '-' + due(d.getDate());
  }
  function nomeGiorno(iso) {
    var d = new Date(iso);
    return isNaN(d) ? '' : GIORNI[d.getDay()] + ' ' + d.getDate() + ' ' + MESI[d.getMonth()] + ' ' + d.getFullYear();
  }
  function ora(iso) { return (U6.dataReale(iso).split(', ')[1]) || ''; }
  // 'M-GG-AAAA HH:MM' della cronaca -> '4 luglio 161, ore 8:01'
  function inBritannia(gioco) {
    var g = String(gioco || '').split(' ');
    return g[0] ? U6.dataGioco(g[0], g[1]) : '';
  }
  // i minuti di gioco (mesi di 28 giorni, come il cronista), per le differenze fra due salvataggi
  function minutiGioco(gioco) {
    var m = /^(\d+)-(\d+)-(\d+)(?: (\d+):(\d+))?$/.exec(gioco || '');
    return m ? (((+m[3] * 12 + (+m[1] - 1)) * 28 + (+m[2] - 1)) * 24 + (+m[4] || 0)) * 60 + (+m[5] || 0) : null;
  }
  function numero(n) { return typeof n === 'number' ? n.toLocaleString('it-IT') : '—'; }
  function fascia(k) { var f = FASCE[0][1]; FASCE.forEach(function (x) { if (k >= x[0]) f = x[1]; }); return f; }
  function livello(z) { return LIVELLI[z] || ('livello ' + z); }
  function dove(s) {
    var p = [];
    if (s.luogo_nome) p.push(s.luogo_nome);
    if (s.z !== null && s.z !== undefined) p.push(s.x + ', ' + s.y + ', ' + livello(s.z));
    return p.join(' · ');
  }
  function titolo(s) {
    var p = [s.luogo_nome || (s.z ? livello(s.z) : ''), inBritannia(s.gioco)].filter(Boolean);
    return 'Schermata' + (p.length ? ': ' + p.join(', ') : ' del ' + U6.dataReale(s.reale));
  }
  function urlImmagine(id, tipo, scarica) {
    return 'api.php?azione=immagine&id=' + encodeURIComponent(id) + (tipo ? '&tipo=' + tipo : '') + (scarica ? '&scarica=1' : '');
  }

  // un avviso in basso a destra; tutto il testo entra come testo
  function avviso(titoloAvviso, testo) {
    var d = document.createElement('div'), t = document.createElement('strong');
    d.className = 'avviso';
    t.textContent = titoloAvviso;
    d.appendChild(t);
    if (testo) { d.appendChild(document.createElement('br')); d.appendChild(document.createTextNode(testo)); }
    el('avvisi').appendChild(d);
    setTimeout(function () { d.classList.add('via'); }, 6000);
    setTimeout(function () { d.remove(); }, 7000);
  }

  // copia negli appunti del sistema (serve la connessione cifrata, che il sito impone); se il browser non lo concede
  // si prova col vecchio execCommand su un campo nascosto
  function copia(testo) {
    function vecchia() {
      var t = document.createElement('textarea');
      t.value = testo;
      t.setAttribute('readonly', '');
      t.className = 'nascosto';
      document.body.appendChild(t);
      t.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      t.remove();
      return ok ? Promise.resolve() : Promise.reject(new Error('copia non concessa'));
    }
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(testo).catch(vecchia);
    return vecchia();
  }

  // --------------------------------------------------------------------------------------------------------- schede
  var schede = [el('scheda-schermate'), el('scheda-salvataggi')];
  function mostraScheda(quale, fuoco) {
    schede.forEach(function (b) {
      var sua = b === quale;
      b.setAttribute('aria-selected', String(sua));
      b.tabIndex = sua ? 0 : -1;
      el(b.getAttribute('aria-controls')).hidden = !sua;
    });
    if (fuoco) quale.focus();
    if (quale === schede[1]) {
      salvaNotaSubito();
      if (!salvataggi) caricaSalvataggi(); else requestAnimationFrame(colonneIntere);
      history.replaceState(null, '', '#salvataggi');
    } else {
      history.replaceState(null, '', scelta ? '#schermata=' + scelta.id : location.pathname + location.search);
    }
  }
  schede.forEach(function (b, i) {
    b.addEventListener('click', function () { mostraScheda(b); });
    b.addEventListener('keydown', function (e) {
      var d = { ArrowRight: 1, ArrowLeft: -1, Home: -i, End: schede.length - 1 - i }[e.key];
      if (d === undefined) return;
      e.preventDefault();         // il keydown del visore (sotto) lo vede e lascia stare
      mostraScheda(schede[(i + d + schede.length) % schede.length], true);
    });
  });

  // -------------------------------------------------------------------------------------------------------- filtri
  var f = el('filtri');
  // «22/12/2026» -> «2026-12-22»; null se non e' un giorno del calendario
  function giornoReale(v) {
    var m = /^(\d{1,2})[\/.-](\d{1,2})[\/.-](\d{4}|\d{2})$/.exec(v);
    if (!m) return null;
    var a = +m[3] < 100 ? 2000 + +m[3] : +m[3], d = new Date(a, +m[2] - 1, +m[1]);
    if (d.getFullYear() !== a || d.getMonth() !== +m[2] - 1 || d.getDate() !== +m[1]) return null;
    return a + '-' + String(+m[2]).padStart(2, '0') + '-' + String(+m[1]).padStart(2, '0');
  }
  function parametri() {
    var p = { pagina: pagina };
    ['q', 'partita', 'luogo', 'z', 'compagno'].forEach(function (k) { if (f[k].value) p[k] = f[k].value.trim(); });
    // i giorni scelti sono quelli di chi guarda: si mandano come istanti (da mezzanotte a mezzanotte, ora locale)
    // Si scrivono giorno/mese/anno (anche con - o ., e l'anno in due cifre); uno scritto male non si manda
    ['da', 'a'].forEach(function (k) {
      var v = f[k].value.trim(), d = giornoReale(v);
      f[k].setAttribute('aria-invalid', String(!!v && !d));
      if (d) p[k] = new Date(d + (k === 'da' ? 'T00:00:00' : 'T23:59:59')).toISOString();
    });
    // i giorni di Britannia come la riga di data del gioco (mese-giorno-anno); uno scritto male non si manda
    ['gioco_da', 'gioco_a'].forEach(function (k) {
      var v = f[k].value.trim(), ok = !v || /^\d{1,2}-\d{1,2}-\d{1,4}$/.test(v);
      f[k].setAttribute('aria-invalid', String(!ok));
      if (v && ok) p[k] = v;
    });
    if (tagScelto) p.tag = tagScelto;
    return p;
  }
  var CAMPI_FILTRO = ['q', 'partita', 'luogo', 'z', 'compagno', 'da', 'a', 'gioco_da', 'gioco_a'];
  function filtriAttivi() {
    return !!(tagScelto || CAMPI_FILTRO.some(function (k) { return f[k].value; }));
  }

  // le tendine si riempiono con cio' che c'e' nell'archivio; la scelta fatta resta anche se non c'e' piu'
  function riempi(sel, voci) {
    var val = sel.value, prima = sel.options[0].outerHTML;
    var html = voci.map(function (v) {
      return '<option value="' + esc(v[0]) + '">' + esc(v[1]) + '</option>';
    }).join('');
    if (val && !voci.some(function (v) { return String(v[0]) === val; })) html += '<option value="' + esc(val) + '">' + esc(val) + '</option>';
    sel.innerHTML = prima + html;
    sel.value = val;
  }
  function riempiFiltri(sc) {
    riempi(f.partita, sc.partite.filter(function (p) { return p.id !== null; }).map(function (p) {
      return [p.id, (p.avatar || 'Avatar') + ', partita n. ' + p.id + ' (' + p.quante + ')'];
    }));
    riempi(f.luogo, sc.luoghi.map(function (l) { return [l.en, l.nome + ' (' + l.quante + ')']; }));
    riempi(f.compagno, sc.compagni.map(function (c) { return [c.n, c.nome + ' (' + c.quante + ')']; }));
    Array.prototype.forEach.call(f.z.options, function (o) {
      if (o.value !== '') o.hidden = !(o.value in sc.livelli) && o.value !== f.z.value;
    });
    var tags = Object.keys(sc.tag).sort(function (a, b) { return sc.tag[b] - sc.tag[a] || a.localeCompare(b, 'it'); });
    if (tagScelto && tags.indexOf(tagScelto) < 0) tags.unshift(tagScelto);
    el('nuvola-tag').hidden = !tags.length;
    el('nuvola-tag').innerHTML = tags.map(function (t) {
      var sua = t === tagScelto;
      return '<button type="button" class="tag' + (sua ? ' attivo' : '') + '" aria-pressed="' + sua + '" data-tag="' + esc(t) + '">#' +
        esc(t) + ' <small>' + (sc.tag[t] || 0) + '</small></button>';
    }).join('');
    U6.riempiTagNoti(el('tag-noti'), Object.keys(sc.tag).sort());
  }

  // sul telefono i filtri partono chiusi (la ricerca resta sempre in vista): occuperebbero tutto lo schermo
  if (window.matchMedia && window.matchMedia('(max-width: 700px)').matches) el('piu-filtri').open = false;

  f.addEventListener('submit', function (e) { e.preventDefault(); pagina = 1; caricaGalleria(); });
  f.addEventListener('change', function (e) {
    if (e.target === f.q) return;
    if ([f.da, f.a, f.gioco_da, f.gioco_a].indexOf(e.target) >= 0 && !parametri()[e.target.name] && e.target.value.trim()) return;
    pagina = 1;
    caricaGalleria();
  });
  f.q.addEventListener('input', function () {
    clearTimeout(timerCerca);
    timerCerca = setTimeout(function () { pagina = 1; caricaGalleria(); }, ATTESA_CERCA);
  });
  el('nuvola-tag').addEventListener('click', function (e) {
    var b = e.target.closest('button[data-tag]');
    if (!b) return;
    tagScelto = tagScelto === b.dataset.tag ? '' : b.dataset.tag;
    pagina = 1;
    caricaGalleria().then(function () {
      var nuovo = el('nuvola-tag').querySelector('[data-tag="' + CSS.escape(b.dataset.tag) + '"]');
      if (nuovo) nuovo.focus({ preventScroll: true });
    });
  });
  el('azzera').addEventListener('click', function () {
    f.reset();
    tagScelto = '';
    pagina = 1;
    caricaGalleria().then(function () { f.q.focus(); });
  });

  // ------------------------------------------------------------------------------------------------------ galleria
  function segni(s) {
    var p = [];
    if (s.annotazione) p.push(U6.tesseraHtml(689, 0.5, 'annotata'));
    if (s.condivisa) p.push(U6.tesseraHtml(688, 0.5, 'condivisa con un collegamento pubblico'));
    if (s.ritratto_personale) p.push(U6.tesseraHtml(385, 0.5, 'con un ritratto personale'));
    return p.length ? '<span class="segni">' + p.join('') + '</span>' : '';
  }

  function fotogramma(s) {
    var etichetta = titolo(s) + '; ' + U6.dataReale(s.reale) + (s.annotazione ? '; annotata' : '') +
      (s.condivisa ? '; condivisa' : '') + (s.ritratto_personale ? '; con un ritratto personale' : '');
    var corrente = scelta && scelta.id === s.id;
    return '<li class="fotogramma' + (corrente ? ' corrente' : '') + '">' +
      '<button type="button" class="apri-schermata" data-id="' + s.id + '" aria-label="' + esc(etichetta) + '"' +
      (corrente ? ' aria-current="true"' : '') + ' title="' + esc(etichetta) + '">' +
      '<img src="' + urlImmagine(s.id, 'miniatura') + '" width="160" height="100" alt="" loading="lazy" decoding="async"></button>' +
      '<p class="didascalia-fotogramma"><span class="luogo-fotogramma">' + esc(s.luogo_nome || (s.z ? livello(s.z) : '—')) +
      '</span> <span class="ora-fotogramma">' + esc(s.gioco ? String(s.gioco).split(' ')[1] || '' : ora(s.reale)) + '</span>' +
      segni(s) + '</p></li>';
  }

  // sotto il giorno reale, i giorni di Britannia di quelle schermate ("In Britannia: 4 luglio 161", o dal primo
  // all'ultimo); niente se non si sanno
  function giorniDiGioco(voci) {
    var giorni = voci.map(function (s) { return String(s.gioco || '').split(' ')[0]; }).filter(function (g) { return minutiGioco(g) !== null; })
      .sort(function (a, b) { return minutiGioco(a) - minutiGioco(b); });
    if (!giorni.length) return '';
    var primo = U6.dataGioco(giorni[0]), ultimo = U6.dataGioco(giorni[giorni.length - 1]);
    return '<p class="nota-grigia giorni-gioco">In Britannia: ' + esc(primo === ultimo ? primo : 'dal ' + primo + ' al ' + ultimo) + '</p>';
  }

  // la pagina, per partita (nell'ordine della risposta: la piu' recente prima) e per giorno reale (dal piu' recente);
  // dentro il giorno la pellicola va da sinistra a destra nel tempo
  function disegnaGalleria() {
    var g = el('galleria'), lista = dati.schermate;
    g.setAttribute('aria-busy', 'false');
    el('conteggio').textContent = dati.archivio ? dati.totale + (dati.totale === 1 ? ' schermata' : ' schermate') : '';
    el('azzera').hidden = !filtriAttivi();
    // un archivio ancora vuoto non ha niente da filtrare
    f.hidden = !dati.archivio || (!dati.scelte.partite.length && !filtriAttivi());
    if (!dati.archivio || (!lista.length && !filtriAttivi())) {
      g.innerHTML = '<div class="vuoto-archivio cartiglio"><p>Ancora nessuna schermata. Giocando (<code>./avvia.sh</code>), premete <kbd>Alt+S</kbd>: ' +
        'il cronista le porta qui da sole, ' +
        'con il luogo, l\'ora di Britannia e la compagnia di quel momento.</p></div>';
      ordine = [];
      el('pagine').hidden = true;
      return;
    }
    if (!lista.length) {
      g.innerHTML = '<p class="vuoto">Nessuna schermata risponde alla ricerca o ai filtri scelti.</p>';
      ordine = [];
      el('pagine').hidden = true;
      return;
    }
    var gruppi = [], perPartita = {};
    lista.forEach(function (s) {
      var k = s.partita === null ? 'nessuna' : String(s.partita);
      if (!perPartita[k]) { perPartita[k] = { s: s, giorni: [], perGiorno: {} }; gruppi.push(perPartita[k]); }
      var p = perPartita[k], gg = giornoLocale(s.reale);
      if (!p.perGiorno[gg]) { p.perGiorno[gg] = []; p.giorni.push(gg); }
      p.perGiorno[gg].push(s);
    });
    var html = '';
    ordine = [];
    gruppi.forEach(function (p) {
      var s0 = p.s;
      html += '<section class="gruppo-partita"><h2>' + (s0.partita === null ? 'Fuori da ogni partita' :
        'Partita di ' + esc(s0.avatar || 'Avatar') + ' <span class="numero-partita">n. ' + s0.partita + '</span>') + '</h2>';
      p.giorni.forEach(function (gg) {
        var voci = p.perGiorno[gg].slice().reverse();
        voci.forEach(function (s) { ordine.push(s.id); });
        html += '<section class="giorno"><h3>' + esc(nomeGiorno(voci[0].reale)) + '</h3>' + giorniDiGioco(voci) +
          '<ol class="pellicola">' + voci.map(fotogramma).join('') + '</ol></section>';
      });
      html += '</section>';
    });
    var fuoco = document.activeElement && g.contains(document.activeElement) && document.activeElement.dataset.id;
    g.innerHTML = html;
    if (fuoco) { var b = g.querySelector('[data-id="' + CSS.escape(fuoco) + '"]'); if (b) b.focus({ preventScroll: true }); }
    disegnaPagine();
  }

  function disegnaPagine() {
    var n = dati.pagine, nav = el('pagine');
    nav.hidden = n <= 1;
    if (n <= 1) { nav.innerHTML = ''; return; }
    var b = [];
    for (var i = 1; i <= n; i++) {
      // la prima, l'ultima e quelle vicino alla scelta; al posto delle altre i puntini
      if (i === 1 || i === n || Math.abs(i - pagina) <= 2) {
        b.push('<button type="button" data-pagina="' + i + '"' + (i === pagina ? ' aria-current="page" class="attivo"' : '') +
          ' aria-label="Pagina ' + i + '">' + i + '</button>');
      } else if (b[b.length - 1] !== '…') b.push('…');
    }
    nav.innerHTML = '<div class="scelte">' + b.map(function (x) { return x === '…' ? '<span class="puntini" aria-hidden="true">…</span>' : x; }).join('') + '</div>';
  }
  el('pagine').addEventListener('click', function (e) {
    var b = e.target.closest('button[data-pagina]');
    if (!b) return;
    pagina = +b.dataset.pagina;
    caricaGalleria().then(function () {
      el('galleria').scrollIntoView({ block: 'start' });
      var nuovo = el('pagine').querySelector('[data-pagina="' + pagina + '"]');
      if (nuovo) nuovo.focus({ preventScroll: true });
    });
  });

  // con: l'id di una schermata, per avere la pagina della galleria che la contiene (se passa i filtri)
  function caricaGalleria(con) {
    var n = ++richiesta, p = parametri();
    if (con) p.con = con;
    el('galleria').setAttribute('aria-busy', 'true');
    return U6.api('schermate', null, p).then(function (d) {
      if (n !== richiesta) return;
      if (d.errore) throw new Error(d.errore);
      dati = d;
      if (con && d.contiene) pagina = d.pagina;
      if (d.pagine && pagina > d.pagine) { pagina = d.pagine; return caricaGalleria(); }
      riempiFiltri(d.scelte);
      disegnaGalleria();
      frecce();
    }).catch(function (e) {
      if (n !== richiesta) return;
      el('galleria').setAttribute('aria-busy', 'false');
      el('galleria').innerHTML = '<p class="errore-modulo" role="alert">L\'archivio non risponde (' + esc(e.message) +
        '). <button type="button" class="come-link" id="riprova">Riprova</button></p>';
      el('riprova').addEventListener('click', caricaGalleria);
    });
  }

  el('galleria').addEventListener('click', function (e) {
    var b = e.target.closest('button.apri-schermata');
    if (b) apri(+b.dataset.id, true);
  });

  // ---------------------------------------------------------------------------------------------------------- visore
  // il multiplo intero piu' grande con cui la schermata entra nel monitor, in pixel dello schermo: 320x200 a 2x o 3x
  // come sul monitor, sempre a pixel netti. Un'immagine tenuta com'era, piu' larga del posto, si riduce (solo li')
  function scala() {
    if (!scelta) return;
    var img = el('immagine'), dpr = window.devicePixelRatio || 1;
    var stile = getComputedStyle(el('monitor').firstElementChild);
    var posto = el('monitor').clientWidth - parseFloat(stile.paddingLeft) - parseFloat(stile.paddingRight);
    var w = scelta.larghezza, h = scelta.altezza;
    var k = Math.min(Math.floor(posto * dpr / w), Math.max(1, Math.round(SCALA_MASSIMA * dpr * 320 / Math.max(w, 320))));
    if (k >= 1) {
      img.style.width = (w * k / dpr) + 'px';
      img.style.height = (h * k / dpr) + 'px';
      img.classList.remove('ridotta');
      el('scala').textContent = String(Math.round(k / dpr * 100) / 100).replace('.', ',') + '×';
    } else {
      img.style.width = Math.floor(posto) + 'px';
      img.style.height = 'auto';
      img.classList.add('ridotta');
      el('scala').textContent = 'ridotta';
    }
  }
  if (window.ResizeObserver) new ResizeObserver(function () { requestAnimationFrame(scala); }).observe(el('monitor'));
  window.addEventListener('resize', function () { requestAnimationFrame(scala); });
  document.addEventListener('u6:preferenze', function () { requestAnimationFrame(scala); });

  function riga(dt, dd) { return dd ? '<dt>' + esc(dt) + '</dt><dd>' + dd + '</dd>' : ''; }

  // le righe del diario vicine allo scatto: l'ora reale e il testo
  function rigaDiario(e) {
    return '<li><span class="ora-diario numero">' + esc(ora(e.reale)) + '</span> ' + esc(e.testo) + '</li>';
  }

  function disegnaVisore(s) {
    scelta = s;
    el('visore').hidden = false;
    el('titolo-visore').textContent = titolo(s);
    var img = el('immagine');
    img.alt = titolo(s);
    img.src = urlImmagine(s.id);
    scala();
    el('dati-schermata').innerHTML =
      riga('Dove', esc(dove(s)) || '<span class="spento">non si sa</span>') +
      riga('In Britannia', esc(inBritannia(s.gioco)) || '<span class="spento">non si sa</span>') +
      riga('Scattata il', esc(U6.dataReale(s.reale, true))) +
      riga('Partita', s.partita === null ? '<span class="spento">nessuna</span>' : esc((s.avatar || 'Avatar') + ', n. ' + s.partita)) +
      riga('Immagine', esc(s.larghezza + '×' + s.altezza) + (s.normalizzata ? ', lo schermo del gioco' :
        ', la finestra com\'era (con un filtro non si riporta a 320×200)'));
    var m = el('sulla-mappa');
    m.hidden = s.z === null || s.z === undefined;
    m.innerHTML = m.hidden ? '' : '<a href="index.php#' + s.z + '/6/' + s.x + '/' + s.y + '">' + U6.tesseraHtml(693, 0.5) +
      ' Mostra il punto sulla Mappa</a>';
    el('compagnia').innerHTML = s.compagnia.length ? s.compagnia.map(function (c) {
      return '<li>' + esc(c.nome) + '</li>';
    }).join('') : '<li class="vuoto">Non si sa (la schermata non è di un momento che il cronista ha visto dal vivo).</li>';
    el('diario-minuto').innerHTML = s.diario.length ? s.diario.map(rigaDiario).join('') :
      '<li class="vuoto">Nessun\'altra riga.</li>';
    // l'annotazione
    nota = s.annotazione ? { id: s.annotazione.id } : { id: null };
    var testo = s.annotazione ? s.annotazione.testo : '', tag = s.annotazione ? U6.tagDelCampo(s.annotazione.tag, testo) : [];
    el('nota-testo').value = testo;
    el('nota-tag').value = tag.join(', ');
    notaSporca = false;
    statoNota(s.annotazione ? 'Modificata il ' + U6.dataReale(s.annotazione.modificata) : '');
    quaderno();
    // la condivisione
    disegnaCondivisione();
    // la galleria segna il fotogramma aperto
    el('galleria').querySelectorAll('.fotogramma').forEach(function (li) {
      var b = li.querySelector('button'), sua = +b.dataset.id === s.id;
      li.classList.toggle('corrente', sua);
      if (sua) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
    });
    frecce();
  }

  // precedente e successiva seguono la galleria mostrata: una schermata che non c'e' (aperta dall'indirizzo, e fuori
  // dai filtri scelti) non ha ne' l'una ne' l'altra
  function frecce() {
    var i = scelta ? ordine.indexOf(scelta.id) : -1;
    el('precedente').disabled = i < 0 || (i === 0 && pagina <= 1);
    el('successiva').disabled = i < 0 || (i === ordine.length - 1 && (!dati || pagina >= dati.pagine));
  }

  function apri(id, fuoco) {
    salvaNotaSubito();
    var n = ++aperta;
    return U6.api('schermata', null, { id: id }).then(function (r) {
      if (n !== aperta) return;
      if (!r.schermata) { avviso('Schermata non trovata', r.errore || ''); return; }
      disegnaVisore(r.schermata);
      history.replaceState(null, '', '#schermata=' + id);
      if (fuoco) {
        el('visore').scrollIntoView({ block: 'start' });
        el('titolo-visore').focus({ preventScroll: true });
      }
      // aperta dall'indirizzo (Personaggi, il Diario) e non nella pagina mostrata: si carica la pagina della galleria
      // che la contiene, cosi' «Precedente» e «Successiva» partono da lei
      if (ordine.indexOf(id) < 0 && dati && dati.archivio) return caricaGalleria(id);
    }).catch(function () { if (n === aperta) avviso('Il visore non risponde', 'riprovate fra poco'); });
  }

  function chiudi() {
    salvaNotaSubito();
    var id = scelta && scelta.id;
    scelta = null;
    aperta++;
    el('visore').hidden = true;
    el('immagine').removeAttribute('src');
    history.replaceState(null, '', location.pathname + location.search);
    el('galleria').querySelectorAll('.fotogramma.corrente').forEach(function (li) {
      li.classList.remove('corrente');
      li.querySelector('button').removeAttribute('aria-current');
    });
    var b = id && el('galleria').querySelector('[data-id="' + id + '"]');
    if (b) b.focus();
  }

  // precedente e successiva seguono la galleria, anche oltre la pagina
  function vai(passo) {
    if (!scelta) return;
    var i = ordine.indexOf(scelta.id);
    if (i < 0) return;
    if (ordine[i + passo] !== undefined) { apri(ordine[i + passo]); return; }
    var altra = pagina + passo;
    if (!dati || altra < 1 || altra > dati.pagine) return;
    pagina = altra;
    caricaGalleria().then(function () {
      if (ordine.length) apri(passo > 0 ? ordine[0] : ordine[ordine.length - 1]);
    });
  }
  el('precedente').addEventListener('click', function () { vai(-1); });
  el('successiva').addEventListener('click', function () { vai(1); });
  el('chiudi-visore').addEventListener('click', chiudi);
  document.addEventListener('keydown', function (e) {
    if (!scelta || el('visore').hidden || el('pannello-schermate').hidden || e.defaultPrevented ||
      e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.target.closest && e.target.closest('input, textarea, select, [contenteditable], dialog, [role="tab"]')) return;
    if (e.key === 'ArrowLeft') { e.preventDefault(); vai(-1); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); vai(1); }
    else if (e.key === 'Escape') { e.preventDefault(); chiudi(); }
  });

  // ----------------------------------------------------------------------------------------------------- annotazione
  // un appunto di tipo 'schermata' (rif 'schermata:ID'), una per schermata, che si salva da solo mentre si scrive; i
  // tag sono quelli del campo e gli #hashtag del testo, come nel Quaderno. Svuotata, l'annotazione si cancella
  var nota = { id: null }, notaSporca = false, timerNota = 0, codaNota = Promise.resolve();

  function statoNota(testo, tipo) {
    var s = el('stato-nota');
    s.textContent = testo;
    s.classList.toggle('errore', tipo === 'errore');
  }
  function quaderno() {
    var a = el('nel-quaderno');
    a.hidden = !nota.id;
    if (nota.id) a.href = 'quaderno.php#appunto=' + nota.id;
  }
  function modificata() {
    notaSporca = true;
    statoNota('');
    clearTimeout(timerNota);
    timerNota = setTimeout(salvaNotaSubito, ATTESA_NOTA);
  }
  el('nota-testo').addEventListener('input', modificata);
  el('nota-tag').addEventListener('input', modificata);
  el('nota-testo').addEventListener('blur', function () { if (notaSporca) salvaNotaSubito(); });
  el('nota-tag').addEventListener('blur', function () { if (notaSporca) salvaNotaSubito(); });

  // chiusura: la pagina sta per sparire, la richiesta deve sopravviverle (keepalive)
  function salvaNotaSubito(chiusura) {
    clearTimeout(timerNota);
    if (!notaSporca || !scelta) return codaNota;
    notaSporca = false;
    var s = scelta, n = nota, testo = el('nota-testo').value, tag = U6.tagConInLinea(el('nota-tag').value, testo);
    var opz = chiusura === true ? { keepalive: true } : null;
    var corpo = { tipo: 'schermata', rif: 'schermata:' + s.id, titolo: titolo(s).slice(0, 120), testo: testo, tag: tag, colore: 'oro' };
    var vuota = !testo.trim() && !tag.length;
    codaNota = codaNota.then(function () {
      if (s === scelta) statoNota('Salvataggio…');
      if (vuota) {
        if (!n.id) { if (s === scelta) statoNota(''); return; }
        return U6.api('appunto_elimina', { id: n.id }, null, opz).then(function (r) {
          if (r.errore) throw new Error(r.errore);
          n.id = null;
          if (s === scelta) { statoNota('Annotazione tolta.'); quaderno(); }
          aggiornaFotogramma(s.id, null);
        });
      }
      if (n.id) corpo.id = n.id;
      return U6.api('appunto_salva', corpo, null, opz).then(function (r) {
        if (r.errore) throw new Error(r.errore);
        n.id = r.id;
        // un'altra scheda l'aveva gia' scritta: si riscrive col testo di qui
        if (r.esisteva) { corpo.id = r.id; return U6.api('appunto_salva', corpo, null, opz); }
        return r;
      }).then(function (r) {
        if (r.errore) throw new Error(r.errore);
        if (s === scelta) { statoNota('Salvata alle ' + (U6.dataReale(r.modificata).split(', ')[1] || '')); quaderno(); }
        aggiornaFotogramma(s.id, { id: n.id, testo: testo, tag: tag });
      });
    }).catch(function (e) {
      if (s === scelta) { notaSporca = true; statoNota('Non salvata: ' + e.message + '. Si riprova quando scrivete ancora.', 'errore'); }
    });
    return codaNota;
  }
  window.addEventListener('pagehide', function () { salvaNotaSubito(true); });
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') salvaNotaSubito(true); });

  // dopo un salvataggio la galleria si rilegge (i segni dei fotogrammi, la nuvola dei tag), senza toccare il visore
  var timerGalleria = 0;
  function aggiornaFotogramma() {
    clearTimeout(timerGalleria);
    timerGalleria = setTimeout(caricaGalleria, 600);
  }

  // ---------------------------------------------------------------------------------------------------- condivisione
  function bbcode(c) {
    return '[url=' + c.url + '][img]' + c.url_immagine + '[/img][/url]' + (c.con_didascalia && c.didascalia ? '\n' + c.didascalia : '');
  }
  function statoCondivisione(testo, tipo) {
    var p = el('stato-condivisione');
    p.textContent = testo;
    p.classList.toggle('errore', tipo === 'errore');
  }
  // la conferma esplicita prima di un collegamento pubblico: per un ritratto personale (trovato o possibile) e per ogni
  // schermata che il cronista non ha potuto controllare (api.php, serve_conferma())
  function daConfermare(s) {
    return typeof s.serve_conferma === 'boolean' ? s.serve_conferma : !!s.ritratto_personale || !s.normalizzata;
  }
  // il collegamento che funziona (non sospeso), o null
  function attiva(s) {
    return s.condivisione && !s.condivisione.sospesa ? s.condivisione : null;
  }
  // una condivisione sospesa (api.php, sospesa(): nata senza la conferma che adesso la schermata chiede) si mostra come
  // da creare, con la sua didascalia: confermando torna a funzionare, con lo stesso indirizzo
  function disegnaCondivisione() {
    var s = scelta, c = attiva(s), sospesa = !!s.condivisione && !c;
    var conferma = daConfermare(s);
    el('avviso-ritratto').hidden = !conferma;
    // su una schermata normalizzata il cronista l'ha trovato pixel per pixel (o l'ha messo per prudenza, quando non si
    // sa quali ritratti c'erano allo scatto); su una tenuta com'era non puo' guardare
    el('titolo-ritratto').textContent = !s.normalizzata ? (s.ritratto_personale ? 'Qui potrebbe esserci un vostro ritratto personale.' :
      'Il cronista non ha potuto controllare questa schermata.') : 'Qui c\'è (o potrebbe esserci) un vostro ritratto personale.';
    el('spiega-ritratto').textContent = s.normalizzata ? '' : 'È la finestra com\'era, con un filtro: non si può confrontare pixel ' +
      'per pixel con i vostri ritratti personali. Guardatela prima di condividerla.';
    el('testo-conferma').textContent = s.ritratto_personale ? 'Lo so: contiene (o può contenere) un mio ritratto personale e ' +
      'voglio condividerla lo stesso' : 'L\'ho guardata: non mostra niente che non voglio condividere';
    el('senza-collegamento').hidden = !!c;
    el('con-collegamento').hidden = !c;
    el('riga-conferma').hidden = !conferma;
    el('conferma-ritratto').checked = false;
    el('crea-collegamento').disabled = conferma;
    revocaArmata(false);
    el('crea-collegamento').textContent = sospesa ? 'Riattiva il collegamento' : 'Crea il collegamento';
    statoCondivisione(sospesa ? 'Il collegamento creato prima che il cronista segnasse questa schermata è sospeso: risponde ' +
      '«non trovata». Se volete che torni a funzionare, con lo stesso indirizzo, confermate qui sopra.' : '');
    if (c) {
      el('collegamento').value = c.url;
      el('didascalia-attiva').value = c.didascalia;
      el('con-didascalia-attiva').checked = c.con_didascalia;
    } else {
      el('didascalia').value = sospesa ? s.condivisione.didascalia : '';
      el('con-didascalia').checked = sospesa ? s.condivisione.con_didascalia : false;
    }
  }
  el('conferma-ritratto').addEventListener('change', function () { el('crea-collegamento').disabled = !this.checked; });
  el('didascalia').addEventListener('input', function () { if (this.value.trim()) el('con-didascalia').checked = true; });

  // il pulsante che manda la richiesta resta spento finche' non risponde: se aveva il fuoco (dalla tastiera), il fuoco
  // gli torna dopo, invece di cadere sul body
  function condividi(didascalia, conDidascalia, pulsante) {
    var s = scelta, fuoco = document.activeElement === pulsante;
    pulsante.disabled = true;
    statoCondivisione('Un momento…');
    return U6.api('condividi', { schermata: s.id, didascalia: didascalia, con_didascalia: conDidascalia,
      confermo_ritratto: daConfermare(s) ? el('conferma-ritratto').checked || !!attiva(s) : false })
      .then(function (r) {
        if (s !== scelta) return;
        if (r.errore) throw new Error(r.errore);
        s.condivisione = r;
        disegnaCondivisione();
        statoCondivisione(conDidascalia && didascalia ? 'Il collegamento mostra l\'immagine e la didascalia.' :
          'Il collegamento mostra solo l\'immagine.');
        aggiornaFotogramma();
      }).catch(function (e) {
        if (s === scelta) statoCondivisione('Non condivisa: ' + e.message, 'errore');
      }).then(function () {
        pulsante.disabled = s === scelta && !attiva(s) && daConfermare(s) && !el('conferma-ritratto').checked;
        if (fuoco && s === scelta && !pulsante.disabled && pulsante.offsetParent &&
          (!document.activeElement || document.activeElement === document.body)) pulsante.focus();
      });
  }
  el('crea-collegamento').addEventListener('click', function () {
    if (daConfermare(scelta) && !el('conferma-ritratto').checked) { el('conferma-ritratto').focus(); return; }
    condividi(el('didascalia').value.trim(), el('con-didascalia').checked, this).then(function () {
      if (scelta && attiva(scelta)) el('collegamento').focus();
    });
  });
  el('aggiorna-didascalia').addEventListener('click', function () {
    var b = this;
    condividi(el('didascalia-attiva').value.trim(), el('con-didascalia-attiva').checked, b).then(function () { b.disabled = false; });
  });
  el('collegamento').addEventListener('focus', function () { this.select(); });
  el('copia-collegamento').addEventListener('click', function () {
    copia(scelta.condivisione.url).then(function () { avviso('Collegamento copiato', 'Incollalo dove vuoi.'); }, function () {
      el('collegamento').focus();
      statoCondivisione('Il browser non lascia copiare: il collegamento è selezionato, copialo con Ctrl+C.', 'errore');
    });
  });
  el('copia-forum').addEventListener('click', function () {
    var testo = bbcode(scelta.condivisione);
    copia(testo).then(function () { avviso('BBCode copiato', 'Incollalo nel messaggio del forum.'); }, function () {
      statoCondivisione('Il browser non lascia copiare. Il BBCode per il forum: ' + testo, 'errore');
    });
  });
  // la revoca chiede un secondo clic: il collegamento smette subito di funzionare, e un collegamento nuovo e' un altro
  var timerRevoca = 0;
  function revocaArmata(si) {
    clearTimeout(timerRevoca);
    var b = el('revoca');
    b.dataset.armata = si ? '1' : '';
    b.textContent = si ? 'Revoca davvero' : 'Revoca';
    if (si) timerRevoca = setTimeout(function () { revocaArmata(false); }, 5000);
  }
  // dopo la revoca il riquadro del collegamento sparisce, e con lui il pulsante che aveva il fuoco: il fuoco va dove si
  // crea un collegamento nuovo (la casella della conferma, se serve), non sul body
  el('revoca').addEventListener('click', function () {
    var b = this, s = scelta, fuoco = document.activeElement === b;
    if (!b.dataset.armata) {
      revocaArmata(true);
      statoCondivisione('Premete ancora per revocare: chi ha il collegamento non vedrà più niente.');
      return;
    }
    revocaArmata(false);
    b.disabled = true;
    U6.api('revoca', { id: s.condivisione.id }).then(function (r) {
      if (r.errore) throw new Error(r.errore);
      if (s !== scelta) return;
      s.condivisione = null;
      disegnaCondivisione();
      statoCondivisione('Collegamento revocato: adesso risponde «non trovata».');
      aggiornaFotogramma();
      if (fuoco) (el('crea-collegamento').disabled ? el('conferma-ritratto') : el('crea-collegamento')).focus();
    }).catch(function (e) {
      if (s === scelta) statoCondivisione('Non revocato: ' + e.message, 'errore');
    }).then(function () {
      b.disabled = false;
      if (fuoco && s === scelta && b.offsetParent && (!document.activeElement || document.activeElement === document.body)) b.focus();
    });
  });
  el('scarica').addEventListener('click', function () {
    var a = document.createElement('a');
    a.href = urlImmagine(scelta.id, null, true);
    a.download = '';
    document.body.appendChild(a);
    a.click();
    a.remove();
  });

  // ------------------------------------------------------------------------------------------------------ salvataggi
  var salvataggi = null, confronto = [];

  function bolli(sv) {
    var b = [];
    if (sv.attuale) b.push('<span class="bollo">quello di adesso</span>');
    if (sv.conserva) b.push('<span class="bollo">da conservare</span>');
    if (sv.autosalvataggio) b.push('<span class="bollo">automatico</span>');
    return b.join(' ');
  }
  function doveSalvataggio(sv) {
    var p = [];
    if (sv.luogo_nome || sv.luogo) p.push(sv.luogo_nome || sv.luogo);
    if (typeof sv.z === 'number') p.push(sv.x + ', ' + sv.y + ', ' + livello(sv.z));
    return p.join(' · ');
  }
  function compagniaHtml(sv) {
    var c = sv.compagnia || [];
    return c.length ? '<ul class="compagnia-salvataggio">' + c.map(function (m) {
      return '<li>' + esc(m.nome || ('n. ' + m.n)) + (typeof m.liv === 'number' ? ' <span class="spento">liv. ' + m.liv + '</span>' : '') + '</li>';
    }).join('') + '</ul>' : '<p class="vuoto">Non si legge.</p>';
  }
  function carta(sv) {
    var dl = riga('Salvato il', esc(U6.dataReale(sv.reale))) +
      riga('In Britannia', esc(inBritannia(sv.gioco))) +
      riga('Avatar', esc(sv.avatar || '')) +
      riga('Dove', esc(doveSalvataggio(sv))) +
      riga('Karma', typeof sv.karma === 'number' ? '<span class="numero">' + sv.karma + '</span> ' + esc(fascia(sv.karma)) : '') +
      riga('Oro', typeof sv.oro === 'number' ? '<span class="numero">' + numero(sv.oro) + '</span>' : '');
    var comando = '<p class="nota-grigia">Si carica dal gioco' + (typeof sv.slot === 'number' ? ' (posto ' + sv.slot + ')' : '') + '.</p>';
    var id = 'confronta-' + String(sv.id).replace(/[^\w-]/g, '_');
    return '<article class="salvataggio scheda" data-id="' + esc(sv.id) + '">' +
      '<h3>' + esc(sv.nome || sv.id) + '</h3><p class="bolli">' + bolli(sv) + '</p>' +
      '<dl class="dati-salvataggio">' + dl + '</dl>' +
      '<h4>Compagnia</h4>' + compagniaHtml(sv) + comando +
      '<label class="interruttore confronta"><input type="checkbox" id="' + id + '" data-confronta="' + esc(sv.id) + '"' +
      (confronto.indexOf(sv.id) >= 0 ? ' checked' : '') + '> Confronta</label></article>';
  }

  function disegnaSalvataggi() {
    var box = el('salvataggi');
    box.setAttribute('aria-busy', 'false');
    if (!salvataggi.indice) {
      box.innerHTML = '<div class="cartiglio"><p>Ancora nessun indice dei salvataggi. Lo scrive <code>mappa/salvataggi.py indicizza</code>, ' +
        'che <code>gioca.sh</code> chiama prima e dopo il gioco; per farlo subito: <code>python3 mappa/salvataggi.py indicizza</code>.</p></div>';
      el('stato-salvataggi').textContent = '';
      return;
    }
    var voci = salvataggi.salvataggi.slice()
      .sort(function (a, b) { return String(b.reale || '').localeCompare(String(a.reale || '')); });
    el('stato-salvataggi').textContent = voci.length + (voci.length === 1 ? ' salvataggio' : ' salvataggi') +
      (salvataggi.aggiornato ? ', indice aggiornato il ' + U6.dataReale(salvataggi.aggiornato) : '') + '.';
    box.innerHTML = voci.map(carta).join('') || '<p class="vuoto">Nessun salvataggio.</p>';
    disegnaConfronto();
  }

  function caricaSalvataggi() {
    salvataggi = salvataggi || { indice: false, salvataggi: [] };
    el('salvataggi').setAttribute('aria-busy', 'true');
    return U6.api('salvataggi').then(function (d) {
      if (d.errore) throw new Error(d.errore);
      salvataggi = d;
      confronto = confronto.filter(function (id) { return d.salvataggi.some(function (sv) { return sv.id === id; }); });
      disegnaSalvataggi();
    }).catch(function (e) {
      salvataggi = null;
      el('salvataggi').setAttribute('aria-busy', 'false');
      el('salvataggi').innerHTML = '<p class="errore-modulo" role="alert">I salvataggi non rispondono (' + esc(e.message) + '). ' +
        '<button type="button" class="come-link" id="riprova-salvataggi">Riprova</button></p>';
      el('riprova-salvataggi').addEventListener('click', caricaSalvataggi);
    });
  }

  el('salvataggi').addEventListener('change', function (e) {
    var c = e.target.closest('input[data-confronta]');
    if (!c) return;
    var id = c.dataset.confronta;
    confronto = confronto.filter(function (x) { return x !== id; });
    if (c.checked) confronto.push(id);
    // al piu' due: il terzo scelto prende il posto del primo
    while (confronto.length > 2) {
      var via = confronto.shift(), altra = el('salvataggi').querySelector('input[data-confronta="' + CSS.escape(via) + '"]');
      if (altra) altra.checked = false;
    }
    disegnaConfronto();
  });
  el('chiudi-confronto').addEventListener('click', function () {
    confronto = [];
    el('salvataggi').querySelectorAll('input[data-confronta]').forEach(function (c) { c.checked = false; });
    disegnaConfronto();
  });

  function differenza(a, b) {
    if (typeof a !== 'number' || typeof b !== 'number') return '';
    var d = b - a;
    return d === 0 ? 'uguale' : (d > 0 ? '+' : '−') + numero(Math.abs(d));
  }
  function tempoDiGioco(minuti) {
    var m = Math.abs(minuti), g = Math.floor(m / 1440), o = Math.floor((m % 1440) / 60), r = m % 60, p = [];
    if (g) p.push(g + (g === 1 ? ' giorno' : ' giorni'));
    if (o) p.push(o + (o === 1 ? ' ora' : ' ore'));
    if (r && !g) p.push(r + (r === 1 ? ' minuto' : ' minuti'));
    return p.join(' e ') || 'lo stesso momento';
  }
  function disegnaConfronto() {
    var box = el('confronto');
    var sv = confronto.map(function (id) { return (salvataggi && salvataggi.salvataggi || []).filter(function (x) { return x.id === id; })[0]; })
      .filter(Boolean);
    box.hidden = sv.length !== 2;
    if (sv.length !== 2) return;
    // dal piu' vecchio al piu' recente, nel tempo di Britannia se lo si sa
    sv.sort(function (x, y) { return (minutiGioco(x.gioco) || 0) - (minutiGioco(y.gioco) || 0) || String(x.reale).localeCompare(String(y.reale)); });
    var a = sv[0], b = sv[1], mg = minutiGioco(b.gioco) !== null && minutiGioco(a.gioco) !== null ? minutiGioco(b.gioco) - minutiGioco(a.gioco) : null;
    function tr(voce, va, vb, d) {
      return '<tr><th scope="row">' + esc(voce) + '</th><td>' + va + '</td><td>' + vb + '</td><td>' + (d || '') + '</td></tr>';
    }
    var membriA = {}, membriB = {};
    (a.compagnia || []).forEach(function (m) { membriA[m.n] = m; });
    (b.compagnia || []).forEach(function (m) { membriB[m.n] = m; });
    var righe = tr('Salvato il', esc(U6.dataReale(a.reale)), esc(U6.dataReale(b.reale)), '') +
      tr('In Britannia', esc(inBritannia(a.gioco)), esc(inBritannia(b.gioco)), mg === null ? '' : esc((mg < 0 ? '−' : '+') + tempoDiGioco(mg))) +
      tr('Dove', esc(doveSalvataggio(a)), esc(doveSalvataggio(b)), (a.luogo || '') === (b.luogo || '') && a.z === b.z ? 'stesso luogo' : '') +
      tr('Karma', typeof a.karma === 'number' ? a.karma + ' ' + esc(fascia(a.karma)) : '—',
        typeof b.karma === 'number' ? b.karma + ' ' + esc(fascia(b.karma)) : '—', differenza(a.karma, b.karma)) +
      tr('Oro', numero(a.oro), numero(b.oro), differenza(a.oro, b.oro));
    var tutti = Object.keys(membriA).concat(Object.keys(membriB).filter(function (n) { return !(n in membriA); }));
    tutti.forEach(function (n) {
      var ma = membriA[n], mb = membriB[n], nome = (ma || mb).nome || ('n. ' + n);
      righe += tr(nome, ma ? 'liv. ' + ma.liv : '<span class="spento">non c\'è</span>', mb ? 'liv. ' + mb.liv : '<span class="spento">non c\'è</span>',
        ma && mb ? differenza(ma.liv, mb.liv) : (ma ? 'lascia la compagnia' : 'entra nella compagnia'));
    });
    el('tabella-confronto').innerHTML = '<div class="scorre"><table class="tabella-scheda tabella-confronto"><caption class="nascosto">Due salvataggi a confronto</caption>' +
      '<colgroup><col><col><col><col></colgroup>' +
      '<thead><tr><th scope="col">Voce</th><th scope="col">' + esc(a.nome || a.id) + '</th><th scope="col">' + esc(b.nome || b.id) +
      '</th><th scope="col">Differenza</th></tr></thead><tbody>' + righe + '</tbody></table></div>';
    colonneIntere();
  }

  // le colonne del confronto larghe pixel di gioco interi (COMPONENTI.md, regola 2: il testo nel carattere del gioco
  // parte da un pixel intero): la tabella si impagina da sola, a colonne automatiche come chiede il testo, poi ogni
  // colonna si arrotonda per difetto al pixel di gioco, l'avanzo va alla piu' larga e la tabella passa a colonne fisse.
  // Con le colonne automatiche le celle partivano a frazioni di pixel e il testo sfumava
  function colonneIntere() {
    var t = el('tabella-confronto').querySelector('table');
    if (!t || el('confronto').hidden || !t.rows.length) return;
    var col = t.querySelectorAll('col');
    t.style.tableLayout = '';
    t.style.width = '';
    col.forEach(function (c) { c.style.width = ''; });
    var px = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--px')) || 1;
    var celle = t.rows[0].cells, larghe = [], somma = 0, tutta = t.getBoundingClientRect().width;
    if (!tutta || celle.length !== col.length) return;
    for (var i = 0; i < celle.length; i++) {
      larghe.push(Math.floor(celle[i].getBoundingClientRect().width / px + 1e-6) * px);
      somma += larghe[i];
    }
    var avanzo = Math.floor((tutta - somma) / px + 1e-6) * px, piu = larghe.indexOf(Math.max.apply(null, larghe));
    larghe[piu] += avanzo;
    col.forEach(function (c, k) { c.style.width = larghe[k] + 'px'; });
    t.style.width = (somma + avanzo) + 'px';
    t.style.tableLayout = 'fixed';
  }
  window.addEventListener('resize', function () { requestAnimationFrame(colonneIntere); });
  document.addEventListener('u6:preferenze', function () { requestAnimationFrame(colonneIntere); });

  // ------------------------------------------------------------------------------------------------------------ avvio
  function daIndirizzo() {
    var h = location.hash;
    if (h === '#salvataggi') { mostraScheda(schede[1]); return; }
    var m = /^#schermata=(\d+)$/.exec(h);
    if (m) { mostraScheda(schede[0]); apri(+m[1], true); }
  }
  window.addEventListener('hashchange', daIndirizzo);
  caricaGalleria().then(daIndirizzo);
}());
