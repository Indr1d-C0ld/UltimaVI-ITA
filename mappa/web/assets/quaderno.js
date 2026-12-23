/* Quaderno: catalogo, ricerca per parole e tag, editor con salvataggio automatico.
   L'aspetto (F5.1, PROGETTO_F5.md 5.5): l'elenco e' scritto come le righe della cronaca, con la tessera del tipo e il
   colore della nota (U6.COLORI_NOTE); il foglio sta nel rotolo; i tag sono sigilli di ceralacca.
   F5.6 (proposta 13): oltre al Markdown, la copia di sicurezza in JSON (appunti, disegni con i loro punti, spunte fatte
   a mano di ogni partita, letti di nuovo da api.php) e le note e i disegni della mappa in GeoJSON. */
(function () {
  'use strict';
  var U6 = window.U6, el = U6.el, esc = U6.esc;
  var LIVELLI = ['Superficie', 'Sotterranei 1', 'Sotterranei 2', 'Sotterranei 3', 'Sotterranei 4', 'Terra dei Gargoyle'];
  var NOMI_TIPO = { quaderno: 'quaderno', mappa: 'nota sulla mappa', diario: 'annotazione al diario', disegno: 'disegno sulla mappa',
    schermata: 'annotazione a una schermata' };
  // la tessera di ogni tipo: la scrive quaderno.php sui pulsanti dei filtri (data-tessera). La schermata (appunto
  // scritto dall'Archivio, rif 'schermata:ID') ha di serie il quadro 678 dell'Archivio e della riga del Diario, anche
  // se i filtri non hanno un suo pulsante
  var TESSERA_TIPO = { schermata: 678 };
  document.querySelectorAll('#filtro-tipi [data-tipo]').forEach(function (b) { TESSERA_TIPO[b.dataset.tipo] = +b.dataset.tessera; });
  // l'Archivio c'e' (la sua voce e' nella barra dei comandi): l'annotazione di una schermata vi riporta al visore
  var conArchivio = !!document.querySelector('a[href="archivio.php"]');
  function schermataDi(v) {
    var m = v.tipo === 'schermata' && /^schermata:([1-9]\d{0,17})$/.exec(String(v.rif || ''));
    return m ? m[1] : null;
  }

  var appunti = [], disegni = [], voci = [];
  var filtroTipo = '', tagScelti = [], corrente = null, timer = null, sporco = false, coda = Promise.resolve();
  var inVolo = 0, nonSalvati = [], timerRitenta = null;   // salvataggi in coda o in viaggio; appunti rifiutati o persi per strada

  function carica() {
    return Promise.all([U6.api('appunti'), U6.api('disegni_tutti')]).then(function (r) {
      // l'appunto aperto e quelli con modifiche in viaggio o non salvate restano quelli in memoria,
      // non la copia letta dal server (riaprirla riporterebbe indietro il foglio)
      var locali = {};
      appunti.forEach(function (v) { if (v.bozza || v === corrente) locali[v.id] = v; });
      appunti = (r[0].appunti || []).map(function (a) { return locali[a.id] || a; });
      disegni = (r[1].disegni || []).map(function (d) {
        return { id: 'd' + d.id, tipo: 'disegno', titolo: d.titolo || (d.tipo === 'testo' ? d.testo : 'Disegno ' + d.id),
          testo: d.testo || '', tag: d.tag, livello: d.livello, x: Math.round(d.punti[0][0]), y: Math.round(d.punti[0][1]),
          modificata: d.modificata, colore: d.colore, sola_lettura: true };
      });
      voci = appunti.concat(disegni);
      var tutti = {};
      voci.forEach(function (v) { (v.tag || []).forEach(function (t) { tutti[t] = (tutti[t] || 0) + 1; }); });
      U6.riempiTagNoti(el('tag-noti'), Object.keys(tutti).sort());
      disegnaNuvola(tutti);
      elenca();
    });
  }

  // riscrive il contenuto di un contenitore; se il fuoco da tastiera era su un suo pulsante, lo rimette sul pulsante
  // che ne prende il posto (stesso valore di attributo), invece di perderlo sulla pagina
  function riscrivi(contenitore, html, attributo) {
    var a = document.activeElement, chi = a && contenitore.contains(a) && a.closest('[' + attributo + ']');
    var valore = chi ? chi.getAttribute(attributo) : null;
    contenitore.innerHTML = html;
    if (valore === null) return;
    var nuovo = contenitore.querySelector('[' + attributo + '="' + CSS.escape(valore) + '"]');
    if (nuovo) (nuovo.matches('button') ? nuovo : nuovo.querySelector('button') || nuovo).focus({ preventScroll: true });
  }

  function disegnaNuvola(conteggi) {
    var tags = Object.keys(conteggi).sort(function (a, b) { return conteggi[b] - conteggi[a] || a.localeCompare(b, 'it'); });
    riscrivi(el('nuvola-tag'), tags.length ? tags.map(function (t) {
      var scelto = tagScelti.indexOf(t) >= 0;
      return '<button type="button" class="tag' + (scelto ? ' attivo' : '') + '" aria-pressed="' + scelto + '" data-tag="' + esc(t) + '">#' +
        esc(t) + ' <small>' + conteggi[t] + '</small></button>';
    }).join('') : '<span class="nota-grigia">Ancora nessun tag.</span>', 'data-tag');
  }

  function corrisponde(v, parole) {
    if (filtroTipo && v.tipo !== filtroTipo) return false;
    for (var i = 0; i < tagScelti.length; i++) if ((v.tag || []).indexOf(tagScelti[i]) < 0) return false;
    var fondo = U6.normalizza(v.titolo + ' ' + v.testo + ' ' + (v.tag || []).map(function (t) { return '#' + t; }).join(' '));
    return parole.every(function (p) { return fondo.indexOf(p) >= 0; });
  }

  // il brano che si vede nel catalogo: il testo senza i segni del Markdown
  function brano(testo) {
    return String(testo || '').replace(/\[\[(.+?)\]\]/g, '$1').replace(/^[ \t]*(#{1,3}|[-*]|>)[ \t]+/gm, '')
      .replace(/\*\*(.+?)\*\*/g, '$1').replace(/(^|[^*])\*([^*]+)\*/g, '$1$2')
      .replace(/\s+/g, ' ').trim().slice(0, 110);
  }

  // la data di una riga, "29/09/2026, 17:09": sul telefono il secolo e la virgola si nascondono (quaderno.css), cosi'
  // la data sta in una riga accanto alla tessera ("29/09/26 17:09")
  function dataRiga(iso) {
    var d = U6.dataReale(iso), m = /^(\d\d\/\d\d\/)(\d\d)(\d\d)(,)( .*)$/.exec(d);
    return m ? m[1] + '<span class="secolo">' + m[2] + '</span>' + m[3] + '<span class="virgola">' + m[4] + '</span>' + m[5] : esc(d);
  }

  // una riga del catalogo, come le righe della cronaca: la tessera del tipo (con il colore della nota a fianco), il
  // titolo nel carattere dei messaggi, il brano, sotto la data e i tag. Tutta la riga e' un pulsante.
  function riga(v) {
    var aperto = corrente && String(corrente.id) === String(v.id);
    var colore = U6.COLORI_NOTE[v.colore] ? v.colore : 'oro', b = brano(v.testo);
    // un tipo che la pagina non conosce ancora (api.php ne potra' aggiungere) prende la tessera del quaderno
    var tipo = NOMI_TIPO[v.tipo] || String(v.tipo), tessera = TESSERA_TIPO[v.tipo] || TESSERA_TIPO.quaderno;
    return '<li data-id="' + esc(v.id) + '"' + (aperto ? ' class="attivo"' : '') + '>' +
      '<button type="button" class="voce"' + (aperto ? ' aria-current="true"' : '') + ' style="--colore-nota:' + U6.COLORI_NOTE[colore] + '">' +
      '<span class="segno" title="' + esc(tipo) + ', colore ' + U6.NOMI_NOTE[colore] + '">' +
      U6.tesseraHtml(tessera, 1, tipo) + '</span>' +
      '<span class="voce-titolo">' + esc(v.titolo) + '</span>' +
      (b ? '<span class="voce-brano">' + esc(b) + '</span>' : '') +
      '<span class="voce-piede"><span class="voce-data">' + dataRiga(v.modificata) + '</span>' +
      ((v.tag || []).length ? ' <span class="voce-tag">' + v.tag.map(function (t) { return '#' + esc(t); }).join(' ') + '</span>' : '') +
      '</span></button></li>';
  }

  function elenca() {
    var parole = U6.normalizza(el('cerca-appunti').value).split(/\s+/).filter(Boolean);
    var trovati = voci.filter(function (v) { return corrisponde(v, parole); })
      .sort(function (a, b) { return (b.modificata || '').localeCompare(a.modificata || ''); });
    el('conteggio').textContent = trovati.length + (trovati.length === 1 ? ' appunto' : ' appunti');
    // onda 1: il quaderno vuoto non parla di una ricerca che non c'e'
    riscrivi(el('elenco-appunti'), trovati.map(riga).join('') || '<li class="vuoto">' + (!voci.length ?
      'Ancora nessun appunto: aprite una nuova pagina, o posate una nota sulla Mappa.' : parole.length ?
      'Nessun appunto risponde alla ricerca.' : 'Nessun appunto corrisponde.') + '</li>', 'data-id');
  }

  // lo stato del salvataggio sotto il foglio: 'in-corso' mostra l'ankh che gira, 'errore' lo scrive in rosso
  function stato(testo, tipo) {
    var s = el('stato-salvataggio');
    s.textContent = testo;
    s.classList.toggle('in-corso', tipo === 'in-corso');
    s.classList.toggle('errore', tipo === 'errore');
  }

  // i sei colori delle note (U6.COLORI_NOTE, con i nomi da mostrare di U6.NOMI_NOTE) e il campione accanto
  function riempiColori() {
    f.colore.innerHTML = Object.keys(U6.COLORI_NOTE).map(function (c) {
      return '<option value="' + c + '">' + esc(U6.NOMI_NOTE[c] || c) + '</option>';
    }).join('');
  }
  function campione() {
    f.colore.style.setProperty('--colore-nota', U6.COLORI_NOTE[f.colore.value] || U6.COLORI_NOTE.oro);
  }

  // ----- editor --------------------------------------------------------------------------
  var f = el('foglio');
  riempiColori();
  function apri(v) {
    salvaSubito();
    if (v && v === corrente) return;   // gia' aperto: ricaricare i campi riporterebbe indietro il foglio
    corrente = v;
    sporco = !!(v && v.errore);        // il foglio di un salvataggio fallito va ancora salvato
    el('foglio-vuoto').hidden = !!v;
    f.hidden = !v;
    if (!v) return;
    var mappa = v.tipo === 'mappa';    // gli stessi limiti di api.php per le note sulla mappa
    f.titolo.value = v.titolo === 'Senza titolo' ? '' : v.titolo;
    f.titolo.required = mappa;
    // gli #hashtag stanno nel testo, non nel campo (i disegni, in sola lettura, mostrano i loro tag come sono)
    f.tag.value = (v.sola_lettura ? v.tag || [] : U6.tagDelCampo(v.tag, v.testo)).join(', ');
    f.colore.value = v.colore || 'oro';
    campione();
    f.testo.maxLength = mappa ? 4000 : 50000;
    f.testo.value = v.testo || '';
    [f.titolo, f.tag, f.colore, f.testo].forEach(function (c) { c.disabled = !!v.sola_lettura; });
    el('elimina-appunto').hidden = !!v.sola_lettura || !v.id;
    var info = [];
    if (v.tipo === 'mappa' || v.tipo === 'disegno') {
      var link = 'index.php' + (v.tipo === 'mappa' ? '?nota=' + v.id : '') + '#' + v.livello + '/6/' + v.x + '/' + v.y;
      info.push(LIVELLI[v.livello] + ', ' + v.x + ', ' + v.y + ' · <a href="' + link + '">apri sulla mappa</a>');
    }
    var scatto = schermataDi(v);
    if (scatto && conArchivio) info.push('<a href="archivio.php#schermata=' + scatto + '">apri nell\'archivio</a>');
    if (v.sola_lettura) info.push('i disegni si modificano sulla mappa');
    if (v.creata) info.push('creato il ' + U6.dataReale(v.creata));
    if (v.modificata) info.push('modificato il ' + U6.dataReale(v.modificata));
    el('info-appunto').innerHTML = info.join(' · ');
    stato(v.errore ? avvisoErrore(v) : '', v.errore ? 'errore' : '');
    modo(v.id && v.testo && !v.errore ? 'leggi' : 'scrivi');
    if (!v.id) f.titolo.focus();
    history.replaceState(null, '', v.id ? '#appunto=' + v.id : '#nuovo');
    elenca();
    // la riga dell'appunto aperto si porta in vista nel catalogo se non se ne vede niente (sul telefono il catalogo e'
    // una striscia sopra il foglio); se se ne vede un pezzo resta dov'e', con i comandi del catalogo in vista
    var aperto = el('elenco-appunti').querySelector('li.attivo');
    if (aperto) {
      var r = aperto.getBoundingClientRect(), c = el('catalogo').getBoundingClientRect();
      if (r.bottom <= c.top || r.top >= c.bottom) aperto.scrollIntoView({ block: 'nearest' });
    }
  }

  function modo(m) {
    f.querySelectorAll('[data-modo]').forEach(function (b) {
      b.classList.toggle('attivo', b.dataset.modo === m);
      b.setAttribute('aria-pressed', String(b.dataset.modo === m));
    });
    var leggi = m === 'leggi';
    f.testo.hidden = leggi;
    el('anteprima').hidden = !leggi;
    el('anteprima').classList.remove('per-stampa');
    if (leggi) anteprima();
  }

  // il testo del foglio in Markdown, nell'anteprima: in modo Leggi, e sulla carta quando si stampa
  function anteprima() {
    el('anteprima').innerHTML = U6.markdown(f.testo.value) || '<p class="vuoto">Pagina vuota.</p>';
    // i #tag del testo scelgono il tag nel catalogo: raggiungibili anche da tastiera
    el('anteprima').querySelectorAll('.tag-in-linea').forEach(function (t) {
      t.tabIndex = 0;
      t.setAttribute('role', 'button');
      t.title = 'Mostra gli appunti con ' + t.textContent;
    });
  }

  // i salvataggi passano in coda uno alla volta: una pagina nuova riceve il suo id prima
  // del salvataggio successivo, e ognuno porta l'istantanea del foglio presa quando e' stato chiesto
  function istantanea() {
    var v = corrente;
    var tag = U6.tagConInLinea(f.tag.value, f.testo.value);   // anche gli #hashtag del testo
    var corpo = { tipo: v.tipo || 'quaderno', titolo: f.titolo.value, testo: f.testo.value, colore: f.colore.value,
      tag: tag, rif: v.rif || '' };
    if (v.tipo === 'mappa') { corpo.livello = v.livello; corpo.x = v.x; corpo.y = v.y; }
    return { v: v, corpo: corpo };
  }

  function stessoFoglio(corpo) {
    var c = istantanea().corpo;
    return c.titolo === corpo.titolo && c.testo === corpo.testo && c.colore === corpo.colore &&
      JSON.stringify(c.tag.slice().sort()) === JSON.stringify(corpo.tag.slice().sort());   // l'ordine dei tag non conta
  }

  function accoda(lavoro) {
    var fine = function () { inVolo--; };
    inVolo++;
    coda = coda.then(lavoro).then(fine, fine);
    return coda;
  }

  // v.bozza e' l'ultima versione voluta dell'appunto, finche' il server non la conferma: l'esito di
  // un'istantanea piu' vecchia non conta, perche' quella nuova e' gia' in coda e porta tutto il foglio
  function esegui(snap) {
    var v = snap.v;
    if (v.id) snap.corpo.id = v.id;
    if (v === corrente && !sporco) stato('Salvataggio...', 'in-corso');
    return U6.api('appunto_salva', snap.corpo, null, snap.keepalive ? { keepalive: true } : null).then(function (r) {
      if (r.errore) { if (v.bozza === snap.corpo) nonSalvato(v, r.errore, false); return; }   // rifiutato: va corretto
      aggiornaDopoSalvataggio(v, snap.corpo, r);
      if (v !== corrente || v.bozza) return;
      // riaperto dopo un errore e salvato dal nuovo tentativo: se il foglio e' ancora quello, non resta niente da salvare
      if (sporco && stessoFoglio(snap.corpo)) sporco = false;
      // se il foglio e' cambiato nel frattempo si riparte dal salvataggio automatico (e sparisce un errore vecchio)
      if (sporco) modificato(); else stato('Salvato alle ' + U6.dataReale(r.modificata).split(', ')[1]);
    }).catch(function () {
      if (v.bozza === snap.corpo) nonSalvato(v, 'errore di collegamento', true);
    });
  }

  // chiusura: la pagina sta per sparire (o finire in secondo piano), la richiesta deve sopravviverle
  function salvaSubito(chiusura) {
    clearTimeout(timer);
    if (!sporco || !corrente || corrente.sola_lettura) return coda;
    sporco = false;
    var snap = istantanea(), v = snap.v, c = snap.corpo;
    // l'appunto in memoria segue subito il foglio: riaperto prima della risposta, mostra l'ultimo testo scritto
    v.tipo = c.tipo; v.titolo = c.titolo || 'Senza titolo'; v.testo = c.testo; v.tag = c.tag; v.colore = c.colore;
    v.bozza = c;
    if (c.tipo === 'mappa' && !c.titolo.trim()) {   // api.php la rifiuterebbe
      nonSalvato(v, 'il titolo è obbligatorio per le note sulla mappa', false);
      return coda;
    }
    if (chiusura === true) snap.keepalive = new TextEncoder().encode(JSON.stringify(c)).length < 60000;
    return accoda(function () { return esegui(snap); });
  }

  function aggiornaDopoSalvataggio(v, corpo, r) {
    var nuovo = !v.id;
    // titolo, testo, tag e colore sono gia' quelli dell'istantanea piu' recente (salvaSubito)
    v.id = r.id; v.modificata = r.modificata; v.creata = v.creata || r.modificata;
    if (v.bozza === corpo) {
      delete v.bozza; delete v.errore; delete v.riprova;
      var i = nonSalvati.indexOf(v);
      if (i >= 0) { nonSalvati.splice(i, 1); mostraNonSalvati(); }
    }
    if (nuovo && voci.indexOf(v) < 0) {
      appunti.unshift(v); voci.unshift(v);
      if (v === corrente) history.replaceState(null, '', '#appunto=' + v.id);
    }
    var tutti = {};
    voci.forEach(function (x) { (x.tag || []).forEach(function (t) { tutti[t] = (tutti[t] || 0) + 1; }); });
    disegnaNuvola(tutti);
    U6.riempiTagNoti(el('tag-noti'), Object.keys(tutti).sort());
    if (v === corrente) el('elimina-appunto').hidden = false;
    elenca();
  }

  // ----- salvataggi falliti: restano in memoria, elencati, e bloccano l'uscita dalla pagina -----------
  function avvisoErrore(v) {
    return 'Non salvato: ' + v.errore + (v.riprova ? '. Nuovo tentativo fra poco.' : '.');
  }

  function nonSalvato(v, errore, riprova) {
    v.errore = errore; v.riprova = riprova;
    if (nonSalvati.indexOf(v) < 0) nonSalvati.push(v);
    if (v === corrente) { sporco = true; stato(avvisoErrore(v), 'errore'); }
    mostraNonSalvati();
    if (riprova && !timerRitenta) timerRitenta = setTimeout(ritenta, 5000);
  }

  // dopo un errore di collegamento: l'appunto aperto riparte dal foglio, gli altri dalla loro bozza
  function ritenta() {
    timerRitenta = null;
    nonSalvati.slice().forEach(function (v) {
      if (!v.riprova) return;
      if (v === corrente) salvaSubito();
      else accoda(function () { if (v.errore && v.bozza) return esegui({ v: v, corpo: v.bozza }); });
    });
  }

  function mostraNonSalvati() {
    var box = el('non-salvati');
    box.hidden = !nonSalvati.length;
    box.innerHTML = nonSalvati.length ? '<strong>Modifiche non salvate</strong>' +
      '<br><small>Restano solo in questa scheda finché il salvataggio non riesce.</small><ul>' +
      nonSalvati.map(function (v, i) {
        return '<li><a href="#" data-indice="' + i + '">' + esc(v.titolo.trim() || 'Senza titolo') + '</a>: ' + esc(v.errore) +
          (v.riprova ? ' (nuovo tentativo fra poco)' : '') + '</li>';
      }).join('') + '</ul>' : '';
  }

  function modificato() {
    sporco = true;
    stato('Modifiche non salvate');
    clearTimeout(timer);
    timer = setTimeout(salvaSubito, 1200);
  }

  // ----- eventi --------------------------------------------------------------------------
  f.addEventListener('input', modificato);
  f.addEventListener('input', function (e) { if (e.target === f.colore) campione(); });
  f.addEventListener('submit', function (e) { e.preventDefault(); salvaSubito(); });
  f.addEventListener('click', function (e) {
    var b = e.target.closest('[data-modo]');
    if (b) modo(b.dataset.modo);
    var col = e.target.closest('a.collegamento');
    if (col) {
      e.preventDefault();
      var t = U6.normalizza(col.dataset.titolo);
      var v = voci.filter(function (x) { return U6.normalizza(x.titolo) === t; })[0];
      if (v) apri(v);
      else apri({ tipo: 'quaderno', titolo: col.dataset.titolo, testo: '', tag: [] });
    }
    var tg = e.target.closest('.tag-in-linea');
    if (tg) scegliTag(tg.textContent.slice(1).toLowerCase());
  });
  f.addEventListener('keydown', function (e) {
    var tg = e.target.closest && e.target.closest('.tag-in-linea');
    if (tg && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); scegliTag(tg.textContent.slice(1).toLowerCase()); }
  });
  document.addEventListener('keydown', function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key === 's') { e.preventDefault(); salvaSubito(); }
  });
  window.addEventListener('beforeunload', function (e) {
    salvaSubito(true);
    if (sporco || inVolo > 0 || nonSalvati.length) { e.preventDefault(); e.returnValue = true; }
  });
  // su telefono beforeunload spesso non arriva: si salva quando la pagina va in secondo piano o viene chiusa
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') salvaSubito(true); });
  window.addEventListener('pagehide', function () { salvaSubito(true); });
  // la stampa: base.css toglie dalla carta i campi dei moduli. Il titolo si stampa intero da #titolo-stampa (il campo
  // ne mostrerebbe una riga sola); in modo Scrivi il testo, anche quello non ancora salvato, si stampa dall'anteprima
  // scritta apposta. Sullo schermo l'uno e l'altra restano nascosti (quaderno.css); dopo la stampa torna tutto com'era
  window.addEventListener('beforeprint', function () {
    if (f.hidden) return;                     // nessun foglio aperto
    el('titolo-stampa').textContent = f.titolo.value;
    if (f.testo.hidden) return;               // in modo Leggi l'anteprima c'e' gia'
    anteprima();
    el('anteprima').classList.add('per-stampa');
    el('anteprima').hidden = false;
  });
  window.addEventListener('afterprint', function () {
    if (!el('anteprima').classList.contains('per-stampa')) return;
    el('anteprima').classList.remove('per-stampa');
    el('anteprima').hidden = true;
  });
  el('non-salvati').addEventListener('click', function (e) {
    var a = e.target.closest('[data-indice]');
    if (!a) return;
    e.preventDefault();
    if (nonSalvati[+a.dataset.indice]) apri(nonSalvati[+a.dataset.indice]);
  });

  el('nuova-pagina').addEventListener('click', function () {
    apri({ tipo: 'quaderno', titolo: '', testo: '', tag: tagScelti.slice(), colore: 'oro' });
  });
  el('elimina-appunto').addEventListener('click', function () {
    if (!corrente || !corrente.id || !confirm('Eliminare "' + (f.titolo.value || 'Senza titolo') + '"?')) return;
    var v = corrente, id = v.id, i = nonSalvati.indexOf(v);
    sporco = false;
    delete v.bozza; delete v.errore; delete v.riprova;   // niente piu' da salvare, ne' da ritentare
    if (i >= 0) { nonSalvati.splice(i, 1); mostraNonSalvati(); }
    U6.api('appunto_elimina', { id: id }).then(function () {
      // se intanto si e' aperto un altro appunto, resta aperto (chiuderlo perderebbe le ultime righe scritte)
      if (corrente === v) { corrente = null; apri(null); history.replaceState(null, '', '#'); }
      carica();
    }, function () { alert('"' + v.titolo + '" non è stato eliminato: errore di collegamento.'); });
  });
  el('cerca-appunti').addEventListener('input', elenca);
  el('filtro-tipi').addEventListener('click', function (e) {
    var b = e.target.closest('[data-tipo]');
    if (!b) return;
    filtroTipo = b.dataset.tipo;
    el('filtro-tipi').querySelectorAll('button').forEach(function (x) {
      x.setAttribute('aria-pressed', String(x === b));
      x.toggleAttribute('data-scelto', x === b);   // la riga blu sotto il pulsante, come nella barra dei comandi
    });
    el('tipo-scelto').textContent = b.title;         // il nome del tipo scelto, in testa all'elenco
    elenca();
  });
  function scegliTag(t) {
    var i = tagScelti.indexOf(t);
    if (i >= 0) tagScelti.splice(i, 1); else tagScelti.push(t);
    var tutti = {};
    voci.forEach(function (x) { (x.tag || []).forEach(function (y) { tutti[y] = (tutti[y] || 0) + 1; }); });
    disegnaNuvola(tutti);
    elenca();
  }
  el('nuvola-tag').addEventListener('click', function (e) {
    var b = e.target.closest('[data-tag]');
    if (b) scegliTag(b.dataset.tag);
  });
  el('elenco-appunti').addEventListener('click', function (e) {
    var li = e.target.closest('li[data-id]');
    if (!li) return;
    var v = voci.filter(function (x) { return String(x.id) === li.dataset.id; })[0];
    if (v) apri(v);
  });

  // ----- esportazioni (proposta 13): Markdown, JSON, GeoJSON --------------------------------------------------
  // il giorno locale per il nome del file, come nell'intestazione (toISOString darebbe quello UTC: dopo mezzanotte,
  // il giorno prima)
  function giornoFile(d) {
    var due = function (n) { return String(n).padStart(2, '0'); };
    return d.getFullYear() + '-' + due(d.getMonth() + 1) + '-' + due(d.getDate());
  }
  // un file da scaricare, scritto nel browser
  function scarica(nome, tipo, testo) {
    var blob = new Blob([testo], { type: tipo });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = nome;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  }
  function esitoEsporta(testo) { el('esito-esporta').textContent = testo; }
  // una risposta di api.php che dice errore e' un errore
  function senzaErrore(r) { if (!r || r.errore) throw new Error(r && r.errore || 'risposta vuota'); return r; }
  var LIVELLI_GIOCO = ['superficie', 'sotterranei, livello 1', 'sotterranei, livello 2', 'sotterranei, livello 3',
    'sotterranei, livello 4', 'Terra dei Gargoyle'];
  var esportando = false;
  // prima di esportare si salva il foglio aperto e si aspetta la coda dei salvataggi: la copia porta anche le ultime
  // righe scritte. Poi si leggono dal server appunti e disegni (tutti: il catalogo tiene solo i disegni con titolo o
  // tag, e non i punti), e per ogni partita le spunte fatte a mano
  function leggiTutto(conSpunte) {
    salvaSubito();
    return coda.then(function () {
      var livelli = [0, 1, 2, 3, 4, 5].map(function (l) { return U6.api('disegni', null, { livello: l }).then(senzaErrore); });
      return Promise.all([U6.api('appunti').then(senzaErrore)].concat(livelli));
    }).then(function (r) {
      var tutto = { appunti: r[0].appunti || [], disegni: [] };
      r.slice(1).forEach(function (x) { tutto.disegni = tutto.disegni.concat(x.disegni || []); });
      if (!conSpunte) return tutto;
      // le partite vive (quelle unite portano le loro spunte nella viva) e le loro spunte; senza cronaca, nessuna
      return U6.api('partite').then(senzaErrore).then(function (p) {
        tutto.partite = (p && Array.isArray(p.partite) ? p.partite : []).map(function (x) {
          return { id: x.id, avatar: x.avatar, inizio: x.inizio, ultimo: x.ultimo };
        });
        return Promise.all(tutto.partite.map(function (x) {
          return U6.api('spunte', null, { partita: x.id }).then(senzaErrore).then(function (s) {
            return (s.spunte || []).map(function (v) { return { partita: x.id, avatar: x.avatar, tipo: v.tipo, chiave: v.chiave, reale: v.reale }; });
          });
        }));
      }).then(function (gruppi) {
        tutto.spunte = [].concat.apply([], gruppi);
        return tutto;
      });
    });
  }
  function esporta(come, lavoro) {
    if (esportando) return;
    esportando = true;
    esitoEsporta('Preparo il file…');
    lavoro().then(function (n) { esitoEsporta(come + ': ' + n + '.'); }, function (e) {
      esitoEsporta('Non è stato possibile esportare: ' + (e && e.message ? e.message : 'errore di collegamento') + '. Riprovate.');
    }).then(function () { esportando = false; });
  }

  // la copia di sicurezza: tutto come lo da' api.php, piu' le spunte di ogni partita, in un JSON leggibile
  el('esporta-json').addEventListener('click', function () {
    esporta('Copia in JSON scaricata', function () {
      return leggiTutto(true).then(function (t) {
        var d = new Date();
        var copia = {
          formato: 'britannia-quaderno', versione: 1, esportato: d.toISOString(),
          descrizione: 'Copia di sicurezza del Quaderno di Britannia: gli appunti (quaderno, note sulla mappa, annotazioni ' +
            'al diario e alle schermate), i disegni sulla mappa e le spunte fatte a mano di ogni partita. Coordinate in caselle ' +
            'del gioco (x verso est, y verso sud, 0-1023); livello 0 la superficie, 1-4 i sotterranei, 5 la Terra dei Gargoyle; ' +
            'i punti dei disegni sono [x, y] nella stessa scala, a frazioni di casella. Le date sono in UTC.',
          appunti: t.appunti, disegni: t.disegni, spunte: t.spunte, partite: t.partite
        };
        scarica('quaderno-britannia-' + giornoFile(d) + '.json', 'application/json;charset=utf-8', JSON.stringify(copia, null, 1) + '\n');
        return t.appunti.length + (t.appunti.length === 1 ? ' appunto, ' : ' appunti, ') + t.disegni.length +
          (t.disegni.length === 1 ? ' disegno, ' : ' disegni, ') + t.spunte.length + (t.spunte.length === 1 ? ' spunta' : ' spunte');
      });
    });
  });

  // le note e i disegni della mappa in GeoJSON (RFC 7946): le coordinate sono le caselle del gioco, x verso est e la y
  // cambiata di segno, cosi' il nord sta in alto (come un'immagine della mappa a un pixel per casella aperta senza
  // georeferenziazione, per esempio in QGIS). Un appunto della mappa sta al centro della sua casella (x + 0,5), come
  // sulla Mappa; i punti dei disegni sono gia' nella scala continua. Ogni elemento porta livello, x e y del gioco
  function geojson(t) {
    var p = function (x, y) { return [Math.round(x * 100) / 100, Math.round(-y * 100) / 100]; };
    var base = function (genere, v) {
      return { genere: genere, id: v.id, livello: v.livello, livello_nome: LIVELLI_GIOCO[v.livello] || null, titolo: v.titolo || '',
        testo: v.testo || '', colore: v.colore || null, tag: v.tag || [], modificata: v.modificata || null };
    };
    // l'anello esterno di un poligono gira in senso antiorario (la regola della mano destra di RFC 7946, 3.1.6)
    var antiorario = function (anello) {
      var area = 0;
      for (var i = 0; i < anello.length - 1; i++) area += anello[i][0] * anello[i + 1][1] - anello[i + 1][0] * anello[i][1];
      return area < 0 ? anello.reverse() : anello;
    };
    var elementi = [];
    t.appunti.forEach(function (a) {
      if (a.tipo !== 'mappa' || a.x == null || a.y == null) return;
      var pr = base('nota', a);
      pr.x = a.x; pr.y = a.y; pr.creata = a.creata || null;
      pr.mappa = 'index.php?nota=' + a.id + '#' + a.livello + '/6/' + a.x + '/' + a.y;
      elementi.push({ type: 'Feature', id: 'nota-' + a.id, geometry: { type: 'Point', coordinates: p(a.x + 0.5, a.y + 0.5) }, properties: pr });
    });
    t.disegni.forEach(function (d) {
      var punti = (Array.isArray(d.punti) ? d.punti : []).filter(function (q) { return Array.isArray(q) && q.length === 2 && isFinite(q[0]) && isFinite(q[1]); });
      if (!punti.length) return;
      var a = punti[0], b = punti[punti.length - 1], geo, pr = base('disegno', d);
      pr.forma = d.tipo; pr.spessore = d.spessore || null; pr.x = Math.round(a[0]); pr.y = Math.round(a[1]);
      if (d.tipo === 'testo' || punti.length === 1) geo = { type: 'Point', coordinates: p(a[0], a[1]) };
      else if (d.tipo === 'rettangolo') {
        geo = { type: 'Polygon', coordinates: [antiorario([p(a[0], a[1]), p(a[0], b[1]), p(b[0], b[1]), p(b[0], a[1]), p(a[0], a[1])])] };
      } else if (d.tipo === 'cerchio') {
        // il cerchio come poligono di 32 lati (GeoJSON non ha cerchi); il raggio, in caselle, nelle proprieta'
        var r = Math.max(0.3, Math.hypot(b[0] - a[0], b[1] - a[1])), anello = [];
        for (var i = 0; i <= 32; i++) anello.push(p(a[0] + r * Math.cos(i * Math.PI / 16), a[1] + r * Math.sin(i * Math.PI / 16)));
        anello[32] = anello[0];
        pr.raggio = Math.round(r * 100) / 100;
        geo = { type: 'Polygon', coordinates: [antiorario(anello)] };
      } else if (d.tipo === 'freccia') geo = { type: 'LineString', coordinates: [p(a[0], a[1]), p(b[0], b[1])] };
      else geo = { type: 'LineString', coordinates: punti.map(function (q) { return p(q[0], q[1]); }) };
      elementi.push({ type: 'Feature', id: 'disegno-' + d.id, geometry: geo, properties: pr });
    });
    return { type: 'FeatureCollection', name: 'Britannia: note e disegni della mappa',
      // membri esterni (RFC 7946, 6.1): come leggere le coordinate
      coordinate: 'caselle di Ultima VI: x verso est (0-1023), y del gioco verso sud e qui cambiata di segno (il nord in alto); ' +
        'livello nelle proprieta\': 0 superficie, 1-4 sotterranei, 5 Terra dei Gargoyle (le caselle dei sotterranei e della ' +
        'Terra dei Gargoyle vanno da 0 a 255)',
      esportato: new Date().toISOString(), features: elementi };
  }
  el('esporta-geojson').addEventListener('click', function () {
    esporta('Mappa in GeoJSON scaricata', function () {
      return leggiTutto(false).then(function (t) {
        var g = geojson(t), note = g.features.filter(function (f) { return f.properties.genere === 'nota'; }).length;
        scarica('mappa-britannia-' + giornoFile(new Date()) + '.geojson', 'application/geo+json;charset=utf-8', JSON.stringify(g, null, 1) + '\n');
        var disegni = g.features.length - note;
        return note + (note === 1 ? ' nota' : ' note') + ' e ' + disegni + (disegni === 1 ? ' disegno' : ' disegni');
      });
    });
  });

  el('esporta').addEventListener('click', function () {
    salvaSubito();   // anche le ultime righe scritte nel foglio aperto
    var d = new Date();
    var righe = ['# Quaderno di Britannia', '', 'Esportato il ' + U6.dataReale(d.toISOString()), ''];
    voci.slice().sort(function (a, b) { return (a.creata || a.modificata || '').localeCompare(b.creata || b.modificata || ''); })
      .forEach(function (v) {
        righe.push('## ' + v.titolo, '');
        var meta = ['*' + (NOMI_TIPO[v.tipo] || v.tipo) + '*', U6.dataReale(v.modificata)];
        if (v.livello != null) meta.push(LIVELLI[v.livello] + ' ' + v.x + ',' + v.y);
        if (schermataDi(v)) meta.push('schermata n. ' + schermataDi(v) + ' dell\'Archivio');
        righe.push(meta.join(' · '));
        if ((v.tag || []).length) righe.push(v.tag.map(function (t) { return '#' + t; }).join(' '));
        righe.push('', v.testo || '', '');
      });
    scarica('quaderno-britannia-' + giornoFile(d) + '.md', 'text/markdown;charset=utf-8', righe.join('\n'));
    esitoEsporta('In Markdown scaricato: ' + voci.length + (voci.length === 1 ? ' appunto.' : ' appunti.'));
  });

  // ----- avvio: #appunto=ID, #tag=nome, #nuovo ------------------------------------------------
  carica().then(function () {
    var h = location.hash, m;
    if ((m = /appunto=(\d+)/.exec(h))) {
      var v = appunti.filter(function (x) { return x.id === +m[1]; })[0];
      if (v) apri(v);
    } else if ((m = /tag=([^&]+)/.exec(h))) {
      scegliTag(decodeURIComponent(m[1]));
    } else if (/nuovo/.test(h)) {
      el('nuova-pagina').click();
    }
  });
}());
