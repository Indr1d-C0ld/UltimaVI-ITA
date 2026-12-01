/* Disegno sulla mappa: mano libera, linea, freccia, rettangolo, cerchio, scritta.
   Coordinate in tile di gioco ([x, y], decimali); i disegni stanno in api.php (tabella disegni).
   F5.4 (decisione 3): niente piu' barra sulla carta. Il comando «Disegna» della colonna (app.js) apre la tavolozza in
   un contenitore della pagina (opzioni.contenitore) e sceglie l'ultimo strumento usato: si disegna subito; «Disegna»
   di nuovo, o Esc, la chiude. Con la tavolozza aperta e nessuno strumento scelto la carta si sposta come sempre. */
(function () {
  'use strict';
  var U6 = window.U6;

  // i sei colori comuni di note e disegni (comune.js): i disegni salvano il nome, quindi vale anche per quelli vecchi
  var COLORI = U6.COLORI_NOTE, NOMI = U6.NOMI_NOTE;
  var SPESSORI = { 1: 2, 2: 4, 3: 7 };
  // le icone degli strumenti sono disegni a pixel in mappa.css (--icona-<strumento>), non simboli Unicode
  var STRUMENTI = [
    ['mano', 'Mano libera'], ['linea', 'Linea'], ['freccia', 'Freccia'],
    ['rettangolo', 'Rettangolo'], ['cerchio', 'Cerchio'], ['testo', 'Scritta']
  ];

  var mappa, livello = 0, strato, renderer, strumento = null, aperta = false;
  var colore = U6.leggi('disegno.colore', 'rosso'), spessore = U6.leggi('disegno.spessore', 2);
  var preferito = U6.leggi('disegno.strumento', 'mano');   // l'ultimo strumento scelto: lo riprende l'apertura
  var disegni = [], ultimi = [], inCorso = null, puntatore = null, barra;   // puntatore: il pointerId del tratto in corso
  var visibile = true, dopoModifica = function () {}, cambia = function () {};

  function ll(p) { return L.latLng(p[1], p[0]); }
  function punto(e) { var q = mappa.mouseEventToLatLng(e); return [Math.round(q.lng * 100) / 100, Math.round(q.lat * 100) / 100]; }

  // tratti a colori pieni, senza trasparenza; rettangoli e cerchi si riempiono con un retino rado nel colore del
  // disegno (un pixel di gioco ogni quattro, come la velatura leggera di prima), che resta nella tavolozza e lascia
  // leggere la mappa sotto meglio del retino a scacchi dei dialoghi
  function stile(d) {
    var c = COLORI[d.colore] ? d.colore : 'rosso';
    return { color: COLORI[c], weight: SPESSORI[d.spessore] || 4, opacity: 1,
      lineCap: 'round', lineJoin: 'round', fill: d.tipo === 'rettangolo' || d.tipo === 'cerchio',
      fillColor: 'url(#retino-' + c + ')', fillOpacity: 1, renderer: renderer, bubblingMouseEvents: false };
  }

  // i retini dei sei colori: motivi SVG in un <svg> vuoto della pagina (gli url(#...) valgono in tutto il documento),
  // un quadrato di un pixel di gioco in ogni 2x2, misurati sul pixel di gioco e rifatti quando la scala cambia
  function retini() {
    var px = U6.pixel(), svg = document.getElementById('retini-disegno');
    if (!svg) {
      svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      svg.id = 'retini-disegno';
      svg.setAttribute('width', '0');
      svg.setAttribute('height', '0');
      svg.setAttribute('aria-hidden', 'true');
      svg.style.position = 'absolute';
      document.body.appendChild(svg);
    }
    svg.innerHTML = '<defs>' + Object.keys(COLORI).map(function (k) {
      return '<pattern id="retino-' + k + '" patternUnits="userSpaceOnUse" width="' + 2 * px + '" height="' + 2 * px + '">' +
        '<rect width="' + px + '" height="' + px + '" fill="' + COLORI[k] + '" shape-rendering="crispEdges"/></pattern>';
    }).join('') + '</defs>';
  }

  function punta(a, b, sp) {
    // punta della freccia nello spazio dei tile: lunga 1,2 tile o l'8% della freccia, se piu' lunga
    var dx = b[0] - a[0], dy = b[1] - a[1], lung = Math.sqrt(dx * dx + dy * dy) || 1;
    var l = Math.max(1.2 + sp * 0.3, lung * 0.08), ux = dx / lung, uy = dy / lung;
    var base = [b[0] - ux * l, b[1] - uy * l], px = -uy * l * 0.5, py = ux * l * 0.5;
    return [ll(b), ll([base[0] + px, base[1] + py]), ll([base[0] - px, base[1] - py])];
  }

  function forma(d) {
    var p = d.punti, s = stile(d), f;
    if (d.tipo === 'testo') {
      f = L.marker(ll(p[0]), { icon: L.divIcon({ className: 'disegno-testo', iconSize: null,
        html: '<span style="color:' + (COLORI[d.colore] || COLORI.rosso) + ';font-size:' + (10 + d.spessore * 4) + 'px">' +
          U6.esc(d.testo) + '</span>' }), bubblingMouseEvents: false });
    } else if (d.tipo === 'rettangolo') {
      f = L.rectangle(L.latLngBounds(ll(p[0]), ll(p[p.length - 1])), s);
    } else if (d.tipo === 'cerchio') {
      var a = p[0], b = p[p.length - 1];
      f = L.circle(ll(a), L.extend({ radius: Math.max(0.3, Math.sqrt(Math.pow(b[0] - a[0], 2) + Math.pow(b[1] - a[1], 2))) }, s));
    } else if (d.tipo === 'freccia') {
      var ini = p[0], fin = p[p.length - 1];
      f = L.featureGroup([L.polyline([ll(ini), ll(fin)], s),
        L.polygon(punta(ini, fin, d.spessore), L.extend({}, s, { fill: true, fillColor: s.color }))]);
    } else {
      f = L.polyline(p.map(ll), s);
    }
    if (d.titolo) f.bindTooltip(U6.esc(d.titolo) + (d.tag && d.tag.length ? ' <small>#' + d.tag.map(U6.esc).join(' #') + '</small>' : ''));
    return f;
  }

  function ridisegna() {
    strato.clearLayers();
    if (!visibile) return;
    disegni.forEach(function (d) {
      var f = forma(d);
      f.on('click', function (e) { if (!strumento) { L.DomEvent.stop(e); apri(d); } });
      f.addTo(strato);
    });
  }

  var richiesta = 0;
  function carica() {
    var n = ++richiesta;
    return U6.api('disegni', null, { livello: livello }).then(function (r) {
      if (n !== richiesta) return;   // superata da un carica() piu' recente (magari di un altro livello)
      disegni = r.disegni || []; ridisegna();
    });
  }

  function salva(d) {
    return U6.api('disegno_salva', d).then(function (r) {
      if (r.errore) { alert(r.errore); return null; }
      return carica().then(function () { dopoModifica(); return r.id; });
    });
  }

  // ----- modulo di modifica ---------------------------------------------------------
  var modulo = U6.el('modulo-disegno'), form = U6.el('form-disegno'), aperto = null;
  function apri(d) {
    aperto = d;
    form.titolo.value = d.titolo || '';
    form.tag.value = (d.tag || []).join(', ');
    form.colore.value = d.colore;
    form.testo.value = d.testo || '';
    U6.el('campo-scritta').hidden = d.tipo !== 'testo';
    form.testo.required = d.tipo === 'testo';
    form.querySelector('[value="elimina"]').hidden = !d.id;
    modulo.returnValue = '';   // Esc non deve ereditare il 'salva' dell'apertura precedente
    modulo.showModal();
    if (d.tipo === 'testo' && !d.id) form.testo.focus();
  }
  // Annulla ed Elimina non sono pulsanti d'invio (Invio in un campo preme Salva); Elimina chiede conferma
  form.querySelector('[value="annulla"]').addEventListener('click', function () { modulo.close('annulla'); });
  form.querySelector('[value="elimina"]').addEventListener('click', function () {
    var t = aperto && aperto.titolo;
    if (confirm(t ? 'Eliminare il disegno "' + t + '"?' : 'Eliminare il disegno?')) modulo.close('elimina');
  });
  modulo.addEventListener('close', function () {
    var d = aperto, esito = modulo.returnValue;
    aperto = null;
    if (!d) return;
    if (esito === 'elimina' && d.id) {
      U6.api('disegno_elimina', { id: d.id }).then(function () { carica().then(dopoModifica); });
    } else if (esito === 'salva') {
      if (d.tipo === 'testo' && !form.testo.value.trim()) return;
      salva(L.extend({}, d, { titolo: form.titolo.value, tag: U6.tagDaTesto(form.tag.value), colore: form.colore.value,
        testo: form.testo.value })).then(function (id) { if (id && !d.id) ultimi.push(id); });
    }
  });

  // ----- strumenti --------------------------------------------------------------------
  function scegli(s) {
    scarta();
    strumento = strumento === s ? null : s;
    if (strumento) { preferito = strumento; U6.scrivi('disegno.strumento', strumento); }
    var attivo = !!strumento;
    mappa.getContainer().classList.toggle('disegno-attivo', attivo);
    if (attivo) { mappa.dragging.disable(); mappa.doubleClickZoom.disable(); mappa.boxZoom.disable(); }
    else { mappa.dragging.enable(); mappa.doubleClickZoom.enable(); mappa.boxZoom.enable(); }
    aggiornaBarra();
    cambia({ aperta: aperta, strumento: strumento });
  }

  // apre o chiude la tavolozza: aperta, lo strumento di prima (si disegna subito); chiusa, nessuno strumento
  function tavolozza(si) {
    si = !!si;
    if (!barra) return;
    aperta = si;
    barra.hidden = !si;
    if (si) { if (strumento !== preferito) scegli(preferito); else cambia({ aperta: aperta, strumento: strumento }); }
    else if (strumento) scegli(null);
    else cambia({ aperta: aperta, strumento: strumento });
  }

  function aggiornaBarra() {
    if (!barra) return;
    // la scelta si vede (attivo) e si legge (aria-pressed)
    var segna = function (b, si) { b.classList.toggle('attivo', si); b.setAttribute('aria-pressed', String(si)); };
    barra.querySelectorAll('[data-strumento]').forEach(function (b) { segna(b, b.dataset.strumento === strumento); });
    barra.querySelectorAll('[data-colore]').forEach(function (b) { segna(b, b.dataset.colore === colore); });
    barra.querySelectorAll('[data-spessore]').forEach(function (b) { segna(b, +b.dataset.spessore === spessore); });
  }

  // toglie il tratto in corso senza salvarlo
  function scarta() {
    if (!inCorso) return;
    mappa.removeLayer(inCorso.forma);
    inCorso = null;
    puntatore = null;
  }

  function inizio(e) {
    if (!strumento || e.button > 0 || e.target.closest('.leaflet-control')) return;
    // un secondo dito (pizzico per lo zoom, palmo) annulla il tratto in corso invece di mescolarvi i suoi punti
    if (e.isPrimary === false || (inCorso && e.pointerId !== puntatore)) { scarta(); return; }
    scarta();   // un tratto rimasto a meta' dallo stesso puntatore (rilascio perso) non resta orfano sulla mappa
    e.preventDefault();
    var p = punto(e);
    if (strumento === 'testo') {
      apri({ livello: livello, tipo: 'testo', colore: colore, spessore: spessore, punti: [p], testo: '', titolo: '', tag: [] });
      scegli(null);
      return;
    }
    inCorso = { livello: livello, tipo: strumento, colore: colore, spessore: spessore, punti: strumento === 'mano' ? [p] : [p, p],
      titolo: '', tag: [], testo: '' };
    puntatore = e.pointerId;
    inCorso.forma = forma(inCorso).addTo(mappa);
    mappa.getContainer().setPointerCapture && mappa.getContainer().setPointerCapture(e.pointerId);
  }

  function movimento(e) {
    if (!inCorso || e.pointerId !== puntatore) return;
    var p = punto(e), pp = inCorso.punti;
    if (inCorso.tipo === 'mano') {
      var u = pp[pp.length - 1];
      // un punto ogni quarto di tile basta e tiene leggero il salvataggio
      if (Math.abs(p[0] - u[0]) + Math.abs(p[1] - u[1]) < 0.25) return;
      pp.push(p);
    } else {
      pp[1] = p;
    }
    mappa.removeLayer(inCorso.forma);
    inCorso.forma = forma(inCorso).addTo(mappa);
  }

  function fine(e) {
    if (!inCorso || e.pointerId !== puntatore) return;
    var d = inCorso;
    inCorso = null;
    puntatore = null;
    mappa.removeLayer(d.forma);
    delete d.forma;
    var a = d.punti[0], b = d.punti[d.punti.length - 1];
    if (d.tipo !== 'mano' && Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) < 0.3) return; // un clic, non un tratto
    if (d.tipo === 'mano' && d.punti.length < 2) return;
    salva(d).then(function (id) { if (id) ultimi.push(id); });
  }

  function annulla() {
    var id = ultimi.pop();
    if (id) U6.api('disegno_elimina', { id: id }).then(function () { carica().then(dopoModifica); });
  }

  // la tavolozza nel contenitore della pagina (nella colonna delle viste): tre gruppi, strumenti con «annulla»,
  // colori, tratti
  function creaBarra(d) {
    if (!d) return;
    d.classList.add('barra-disegno');
    d.innerHTML = '<div class="gruppo-tavolozza" role="group" aria-label="Strumento">' + STRUMENTI.map(function (s) {
      return '<button type="button" data-strumento="' + s[0] + '" title="' + s[1] + '" aria-label="' + s[1] + '">' +
        '<span class="icona" aria-hidden="true"></span></button>';
    }).join('') + '<button type="button" data-azione="annulla" title="Annulla l\'ultimo disegno (Ctrl+Z)"' +
      ' aria-label="Annulla l\'ultimo disegno"><span class="icona" aria-hidden="true"></span></button></div>' +
      '<div class="gruppo-tavolozza" role="group" aria-label="Colore">' + Object.keys(COLORI).map(function (c) {
        return '<button type="button" class="campione" data-colore="' + c + '" title="' + NOMI[c] + '" aria-label="colore ' + NOMI[c] +
          '"><span style="--colore:' + COLORI[c] + '"></span></button>';
      }).join('') + '</div>' +
      '<div class="gruppo-tavolozza" role="group" aria-label="Tratto">' + [1, 2, 3].map(function (n) {
        var nome = 'tratto ' + ['sottile', 'medio', 'spesso'][n - 1];
        return '<button type="button" data-spessore="' + n + '" title="' + nome + '" aria-label="' + nome + '">' +
          '<span class="tratto" style="--spessore:' + n + '" aria-hidden="true"></span></button>';
      }).join('') + '</div>';
    d.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      if (b.dataset.strumento) scegli(b.dataset.strumento);
      if (b.dataset.colore) { colore = b.dataset.colore; U6.scrivi('disegno.colore', colore); aggiornaBarra(); }
      if (b.dataset.spessore) { spessore = +b.dataset.spessore; U6.scrivi('disegno.spessore', spessore); aggiornaBarra(); }
      if (b.dataset.azione === 'annulla') annulla();
    });
    barra = d;
    barra.hidden = true;
    aggiornaBarra();
  }

  window.U6.Disegno = {
    avvia: function (m, opzioni) {
      mappa = m;
      renderer = L.svg({ padding: 0.5 });
      strato = L.layerGroup().addTo(mappa);
      retini();
      document.addEventListener('u6:preferenze', retini);
      dopoModifica = opzioni.dopoModifica || dopoModifica;
      cambia = opzioni.cambia || cambia;
      creaBarra(opzioni.contenitore);
      var c = mappa.getContainer();
      c.addEventListener('pointerdown', inizio);
      c.addEventListener('pointermove', movimento);
      c.addEventListener('pointerup', fine);
      // un gesto interrotto dal browser o dal sistema non e' un tratto finito: si scarta, non si salva
      c.addEventListener('pointercancel', function (e) { if (e.pointerId === puntatore) scarta(); });
      // Esc chiude la tavolozza (e riporta il fuoco su «Disegna», se era nella tavolozza: lo fa chi ascolta cambia)
      document.addEventListener('keydown', function (e) {
        if (e.target.closest('input, textarea, select, dialog')) return;
        if (e.key === 'Escape' && aperta) { e.preventDefault(); tavolozza(false); }
        if ((e.ctrlKey || e.metaKey) && e.key === 'z') { e.preventDefault(); annulla(); }
      });
    },
    livello: function (lv) { livello = lv; ultimi = []; return carica(); },
    visibile: function (v) { visibile = v; ridisegna(); },
    tavolozza: tavolozza,
    aperta: function () { return aperta; },
    strumento: function () { return strumento; }
  };
}());
